#!/usr/bin/env bash
# Usage: bash scripts/notarize-macos.sh dist/macos-$(uname -m)
#        bash scripts/notarize-macos.sh dist/macos-universal universal
# Run only on a trusted native build, or on the universal package joined from
# both by merge-macos-universal.sh. The caller owns the temporary keychain.
set -euo pipefail
export LC_ALL=C
fail() { echo "DNSProxy signing: $*" >&2; exit 1; }

[[ ( $# == 1 || $# == 2 ) && -d $1 ]] || fail 'expected a staged macOS directory and optional target architecture'
[[ $(uname -s) == Darwin ]] || fail 'requires a native Mac'
[[ $DNSP_APPLE_MODE == sign || $DNSP_APPLE_MODE == notarize ]] || fail 'expected sign or notarize'
[[ $APPLE_SIGN_ID =~ ^[0-9a-fA-F]{40}$ && $APPLE_TEAM_ID =~ ^[A-Z0-9]{10}$ ]] || fail 'invalid identity or team'
[[ $APPLE_KEYCHAIN == /* && -f $APPLE_KEYCHAIN ]] || fail 'expected an absolute temporary keychain path'
stage=$(cd "$1" && pwd -P)
cd "$(dirname "$0")/.."
arch=${2:-$(uname -m)}
version=$(cat VERSION)
[[ $arch == arm64 || $arch == x86_64 || $arch == universal ]] || fail 'unsupported architecture'
# A release publishes one package for every Mac. Thin packages are for the signing pilot only.
[[ -z ${DNSP_APPLE_RELEASE:-} || $arch == universal ]] || fail 'a release signs the universal package'
slices=$arch
[[ $arch != universal ]] || slices='arm64 x86_64'
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail 'invalid version'
archive="dnsp-modern-$version-macos-$arch.tar.gz"
image="dnsp-modern-$version-macos-$arch.dmg"
mkdir -p signed
for output in "$archive" "$archive.sha256" "$image" "$image.sha256" \
              "notarization-$arch.json" "notarization-$arch-dmg.json"; do
    [[ ! -e signed/$output && ! -L signed/$output ]] || fail 'signed output already exists'
done

# Copy into private scratch space. The ad-hoc build and its hashes stay untouched.
work=$(mktemp -d "$PWD/signed/.work.XXXXXXXX")
mountpoint=
detach() {
    [[ -n $mountpoint ]] || return 0
    hdiutil detach "$mountpoint" || hdiutil detach -force "$mountpoint" || return 1
    mountpoint=
}
cleanup() {
    # Never remove a directory tree if the volume could still be mounted.
    detach || fail 'could not unmount the verification image'
    rm -rf "$work"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
bundle="$work/DNSProxy"
[[ -z $(find "$stage" ! -type f ! -type d -print) ]] || fail 'unexpected link or special file'
cp -R "$stage" "$bundle"
manifest() { (cd "$1" && find . -type f ! -name SHA256SUMS -exec shasum -a 256 {} + | sort -k2); }
manifest "$bundle" > "$work/input"
cmp "$work/input" "$bundle/SHA256SUMS" || fail 'staged checksums do not match'
info="$bundle/BUILD-INFO.txt"
commit=$(git rev-parse HEAD)
if [[ -n ${DNSP_APPLE_RELEASE:-} ]]; then
    [[ $DNSP_APPLE_MODE == notarize && $DNSP_APPLE_RELEASE == "$commit" ]] || fail 'wrong release revision or mode'
fi
for line in "DNSProxy $version" "Source commit: $commit" "Architecture: $arch" 'Compilation profile: release'; do
    grep -Fxq "$line" "$info" || fail "wrong staged build ($line)"
done
grep -Fxq 'Finder monitor: native SwiftUI and Charts, no Homebrew required' "$info" ||
    fail 'expected native SwiftUI build'
app="$bundle/DNSProxy.app"
[[ -s $app/Contents/Info.plist && -s $app/Contents/Resources/MACOS-GUI.md &&
   ! -e $app/Contents/Resources/gui && ! -e $bundle/gui && ! -e $bundle/update-blocklist.py ]] ||
    fail 'unexpected native monitor layout'
nested=DNSProxy.app/Contents/Helpers/dnsp-modern
cmp "$bundle/dnsp-modern" "$bundle/$nested" || fail 'embedded resolver differs'
for item in dnsp-modern dnsp-macos DNSProxy.app/Contents/MacOS/DNSProxy; do
    [[ $(lipo -archs "$bundle/$item" | tr ' ' '\n' | sort | xargs) == "$slices" ]] ||
        fail "wrong architecture for $item"
done

verify_signature() {
    local details
    codesign --verify --strict -R="anchor apple generic and certificate leaf = H\"$APPLE_SIGN_ID\"" "$1"
    details=$(codesign --display --verbose=4 "$1" 2>&1)
    grep -q '^Authority=Developer ID Application: ' <<< "$details" || fail "wrong certificate for $1"
    grep -Fxq "TeamIdentifier=$APPLE_TEAM_ID" <<< "$details" || fail "wrong team for $1"
    grep -Eq '^Timestamp=.+' <<< "$details" || fail "no secure timestamp for $1"
    # Hardened runtime applies to executable code, not to the disk image.
    if [[ $1 != *.dmg ]]; then
        grep -Eq 'flags=.*\(.*runtime.*\)' <<< "$details" || fail "no hardened runtime for $1"
    fi
}

verify() {
    local item
    for item in dnsp-modern dnsp-macos "$nested" DNSProxy.app; do
        verify_signature "$1/$item"
    done
    codesign --verify --deep --strict "$1/DNSProxy.app"
}

submit() {
    local id result
    xcrun notarytool submit "$1" --keychain-profile dnsproxy-notary \
        --keychain "$APPLE_KEYCHAIN" --wait --timeout 30m --output-format json > "$work/result"
    id=$(plutil -extract id raw -o - "$work/result")
    result=$(plutil -extract status raw -o - "$work/result")
    [[ $id =~ ^[a-fA-F0-9-]{36}$ && $result == Accepted ]] || fail "submission $id status $result"
    echo "Accepted submission $id" >&2
    submission_id=$id
}

# Sign leaf code first. Reuse the exact signed resolver inside the Finder app.
sign=(codesign --force --sign "$APPLE_SIGN_ID" --keychain "$APPLE_KEYCHAIN" --options runtime --timestamp)
for item in dnsp-modern dnsp-macos; do
    "${sign[@]}" --identifier "io.github.fantuz.DNSProxy.$item" "$bundle/$item"
done
cp "$bundle/dnsp-modern" "$bundle/$nested"
"${sign[@]}" "$app"
verify "$bundle"

status='Developer ID Application signed. No Apple notarization requested.'
if [[ $DNSP_APPLE_MODE == notarize ]]; then
    # Submit the app and both standalone Mach-O files. Only the app can carry a ticket.
    mkdir "$work/submit"
    cp -R "$app" "$bundle/dnsp-modern" "$bundle/dnsp-macos" "$work/submit/"
    ditto -c -k --keepParent "$work/submit" "$work/submission.zip"
    submit "$work/submission.zip"
    app_id=$submission_id
    xcrun stapler staple "$app"
    xcrun stapler validate "$app"
    status='Developer ID Application signed. Apple notarization accepted. DNSProxy.app has a stapled ticket.'
fi

# Record the result before generating either manifest, including any stapled ticket.
sed "s/^Signing: .*/Signing: $status/" "$info" > "$work/info"
grep -Fxq "Signing: $status" "$work/info" || fail 'missing build signing record'
mv "$work/info" "$info"
for doc in START-HERE.txt MACOS.md MACOS-GUI.md; do
    {
        printf '%s\n' "$status"
        if [[ -n ${DNSP_APPLE_RELEASE:-} ]]; then
            printf 'Verify this archive against the SHA256SUMS file on the release page.\n\n'
        else
            printf 'Signing pilot. Verify this copy against the accompanying .sha256 file.\n\n'
        fi
        cat "$bundle/$doc"
    } > "$work/doc"
    mv "$work/doc" "$bundle/$doc"
done
manifest "$bundle" > "$bundle/SHA256SUMS"
# The signing shell keeps umask 077. Make only the finished public payload
# readable across Mac accounts, including the sealed resources and launchers.
chmod -R a+rX,go-w "$bundle"
chmod 755 "$bundle/dnsp-modern" "$bundle/dnsp-macos" "$app/Contents/MacOS/DNSProxy" \
    "$bundle/$nested" "$bundle/Start-DNSProxy.command" "$bundle/Start-DNSProxy-GUI.command"
COPYFILE_DISABLE=1 tar -czf "$work/$archive" -C "$bundle" .
(cd "$work" && shasum -a 256 "$archive" > "$archive.sha256" && shasum -a 256 -c "$archive.sha256")
mkdir "$work/check"
tar -xzpf "$work/$archive" -C "$work/check"
(cd "$work/check" && shasum -a 256 -c SHA256SUMS)
verify "$work/check"
outputs=("$archive" "$archive.sha256")
if [[ $DNSP_APPLE_MODE == notarize ]]; then
    xcrun stapler validate "$work/check/DNSProxy.app"
    read -r digest _ < "$work/$archive.sha256"
    printf '{"id":"%s","status":"Accepted","commit":"%s","arch":"%s","sha256":"%s"}\n' \
        "$app_id" "$commit" "$arch" "$digest" > "$work/notarization-$arch.json"
    outputs+=("notarization-$arch.json")
fi

# Only protected releases add an image. Use the app extracted from the final
# checked tarball so its nested resolver, signature and ticket stay identical.
if [[ -n ${DNSP_APPLE_RELEASE:-} ]]; then
    dmg="$work/$image"
    mkdir "$work/contents"
    ditto "$work/check/DNSProxy.app" "$work/contents/DNSProxy.app"
    cp -p "$work/check/LICENSE" "$work/contents/LICENSE"
    ln -s /Applications "$work/contents/Applications"
    chmod 755 "$work/contents"
    hdiutil create -volname "DNSProxy $version" -srcfolder "$work/contents" \
        -fs HFS+ -format UDZO "$dmg"
    codesign --force --sign "$APPLE_SIGN_ID" --keychain "$APPLE_KEYCHAIN" --timestamp \
        --identifier "io.github.fantuz.DNSProxy.image.$arch" "$dmg"
    verify_signature "$dmg"
    submit "$dmg"
    [[ $submission_id != "$app_id" ]] || fail 'reused app submission ID for disk image'
    xcrun stapler staple "$dmg"
    xcrun stapler validate "$dmg"
    verify_signature "$dmg"
    hdiutil verify "$dmg"
    spctl --assess --type open --context context:primary-signature --verbose=2 "$dmg"

    mountpoint="$work/mounted"
    hdiutil attach -readonly -nobrowse -noautoopen -mountpoint "$mountpoint" "$dmg"
    mounted_app="$mountpoint/DNSProxy.app"
    [[ -L $mountpoint/Applications && $(readlink "$mountpoint/Applications") == /Applications ]] ||
        fail 'invalid Applications link'
    cmp "$work/check/LICENSE" "$mountpoint/LICENSE"
    [[ -z $(find "$mounted_app" ! -type f ! -type d -print) ]] || fail 'unexpected link in mounted app'
    diff -qr "$work/check/DNSProxy.app" "$mounted_app" || fail 'mounted app differs from tested archive'
    [[ -x $mounted_app/Contents/MacOS/DNSProxy && -x $mountpoint/$nested ]] ||
        fail 'mounted app or resolver is not executable'
    verify_signature "$mountpoint/$nested"
    verify_signature "$mounted_app"
    codesign --verify --deep --strict "$mounted_app"
    xcrun stapler validate "$mounted_app"
    spctl --assess --type execute --verbose=2 "$mounted_app"
    detach || fail 'could not unmount the verification image'

    (cd "$work" && shasum -a 256 "$image" > "$image.sha256" && shasum -a 256 -c "$image.sha256")
    read -r image_digest _ < "$work/$image.sha256"
    printf '{"id":"%s","status":"Accepted","commit":"%s","arch":"%s","sha256":"%s","archive_sha256":"%s"}\n' \
        "$submission_id" "$commit" "$arch" "$image_digest" "$digest" > "$work/notarization-$arch-dmg.json"
    outputs+=("$image" "$image.sha256" "notarization-$arch-dmg.json")
fi
for output in "${outputs[@]}"; do mv "$work/$output" signed/; done
