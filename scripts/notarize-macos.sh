#!/usr/bin/env bash
# Usage: bash scripts/notarize-macos.sh dist/macos-$(uname -m)
# Run only on a trusted native build. The caller owns the temporary keychain.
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
[[ $arch == arm64 || $arch == x86_64 ]] || fail 'unsupported architecture'
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || fail 'invalid version'
archive="dnsp-modern-$version-macos-$arch.tar.gz"
mkdir -p signed
[[ ! -e signed/$archive && ! -e signed/$archive.sha256 ]] || fail 'signed output already exists'

# Copy into private scratch space. The ad-hoc build and its hashes stay untouched.
work=$(mktemp -d "$PWD/signed/.work.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
bundle="$work/DNSProxy"
[[ -z $(find "$stage" ! -type f ! -type d -print) ]] || fail 'unexpected link or special file'
cp -R "$stage" "$bundle"
manifest() { (cd "$1" && find . -type f ! -name SHA256SUMS -exec shasum -a 256 {} + | sort -k2); }
manifest "$bundle" > "$work/input"
cmp "$work/input" "$bundle/SHA256SUMS" || fail 'staged checksums do not match'
info="$bundle/BUILD-INFO.txt"
commit=$(git rev-parse HEAD)
for line in "DNSProxy $version" "Source commit: $commit" "Architecture: $arch" 'Compilation profile: release'; do
    grep -Fxq "$line" "$info" || fail "wrong staged build ($line)"
done
app="$bundle/DNSProxy.app"
nested=DNSProxy.app/Contents/Helpers/dnsp-modern
cmp "$bundle/dnsp-modern" "$bundle/$nested" || fail 'embedded resolver differs'
for item in dnsp-modern dnsp-macos DNSProxy.app/Contents/MacOS/DNSProxy; do
    [[ $(lipo -archs "$bundle/$item") == "$arch" ]] || fail "wrong architecture for $item"
done

verify() {
    local item details
    for item in dnsp-modern dnsp-macos "$nested" DNSProxy.app; do
        codesign --verify --strict -R="anchor apple generic and certificate leaf = H\"$APPLE_SIGN_ID\"" "$1/$item"
        details=$(codesign --display --verbose=4 "$1/$item" 2>&1)
        grep -q '^Authority=Developer ID Application: ' <<< "$details" || fail "wrong certificate for $item"
        grep -Fxq "TeamIdentifier=$APPLE_TEAM_ID" <<< "$details" || fail "wrong team for $item"
        grep -Eq '^Timestamp=.+' <<< "$details" || fail "no secure timestamp for $item"
        grep -Eq 'flags=.*\(.*runtime.*\)' <<< "$details" || fail "no hardened runtime for $item"
    done
    codesign --verify --deep --strict "$1/DNSProxy.app"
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
    xcrun notarytool submit "$work/submission.zip" --keychain-profile dnsproxy-notary \
        --keychain "$APPLE_KEYCHAIN" --wait --timeout 30m --output-format json > "$work/result"
    id=$(plutil -extract id raw -o - "$work/result")
    result=$(plutil -extract status raw -o - "$work/result")
    [[ $id =~ ^[a-fA-F0-9-]{36}$ && $result == Accepted ]] || fail "submission $id status $result"
    echo "Accepted submission $id"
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
COPYFILE_DISABLE=1 tar -czf "$work/$archive" -C "$bundle" .
(cd "$work" && shasum -a 256 "$archive" > "$archive.sha256" && shasum -a 256 -c "$archive.sha256")
mkdir "$work/check"
tar -xzf "$work/$archive" -C "$work/check"
(cd "$work/check" && shasum -a 256 -c SHA256SUMS)
verify "$work/check"
if [[ $DNSP_APPLE_MODE == notarize ]]; then
    xcrun stapler validate "$work/check/DNSProxy.app"
    read -r digest _ < "$work/$archive.sha256"
    printf '{"id":"%s","status":"Accepted","commit":"%s","arch":"%s","sha256":"%s"}\n' \
        "$id" "$commit" "$arch" "$digest" > "signed/notarization-$arch.json"
fi
mv "$work/$archive" "$work/$archive.sha256" signed/
