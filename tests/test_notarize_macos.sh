#!/usr/bin/env bash
# Offline smoke test. No Apple credentials, tools, keychains or network access.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
mkdir "$root/bin" "$root/scripts"
cp scripts/notarize-macos.sh scripts/apple-keychain.sh scripts/apple_signing_lib.sh \
    scripts/stage-apple-release.sh scripts/merge-macos-universal.sh "$root/scripts/"
cd "$root"
export APPLE_KEYCHAIN="$PWD/mock keychain" APPLE_TEAM_ID=FAKETEAM01
export APPLE_SIGN_ID=AAAA0000BBBB1111CCCC2222DDDD3333EEEE4444
export LOG="$PWD/events" PATH="$PWD/bin:$PATH"
touch "$APPLE_KEYCHAIN"
echo '1.2.3' > VERSION
if ! command -v shasum >/dev/null; then
    printf '#!/usr/bin/env bash\nshift 2\nexec sha256sum "$@"\n' > bin/shasum
    chmod +x bin/shasum
fi

cat > mock <<'SH'
#!/usr/bin/env bash
set -euo pipefail
name=${0##*/}
case $name in
    uname) if [[ $1 == -s ]]; then echo Darwin; else echo "$ARCH"; fi ;;
    git) echo TESTHEAD ;;
    lipo)
        # A stand-in universal file: a header line with both sizes, then the
        # two thin files unchanged, Intel first. -thin returns one of them.
        case $1 in
            -archs)
                read -r kind arch _ < "$2" || true
                if [[ $kind == FAT ]]; then echo 'x86_64 arm64'
                elif [[ $kind == thin ]]; then echo "$arch"
                elif [[ $ARCH == universal ]]; then echo 'x86_64 arm64'
                else echo "$ARCH"; fi ;;
            -create)
                [[ $4 == -output ]]
                { printf 'FAT %s %s\n' "$(wc -c < "$2")" "$(wc -c < "$3")"; cat "$2" "$3"; } > "$5" ;;
            -thin)
                [[ $4 == -output ]]
                read -r _ first second < "$3"
                if [[ $2 == x86_64 ]]; then tail -n +2 "$3" | head -c "$first" > "$5"
                else tail -n +2 "$3" | tail -c "$second" > "$5"; fi
                if [[ ${FAULT:-} == slice ]]; then echo changed >> "$5"; fi ;;
            *) exit 2 ;;
        esac ;;
    codesign)
        path=${!#}
        case $1 in
            --force)
                if [[ $3 == - ]]; then
                    # The merge's ad-hoc signature. It needs no identity or keychain.
                    [[ $* != *--keychain* && $* != *"$APPLE_SIGN_ID"* ]]
                    if [[ -d $path ]]; then
                        cmp "$path/../dnsp-modern" "$path/Contents/Helpers/dnsp-modern"
                        path="$path/Contents/MacOS/DNSProxy"
                    fi
                    echo adhoc >> "$path"
                    exit 0
                fi
                if [[ $path == *.dmg ]]; then
                    [[ $* == *"--sign $APPLE_SIGN_ID --keychain $APPLE_KEYCHAIN --timestamp"* ]]
                else
                    [[ $* == *"--sign $APPLE_SIGN_ID --keychain $APPLE_KEYCHAIN --options runtime --timestamp"* ]]
                fi
                echo "sign ${path##*/}" >> "$LOG"
                if [[ -d $path ]]; then
                    cmp "$path/../dnsp-modern" "$path/Contents/Helpers/dnsp-modern"
                    path="$path/Contents/MacOS/DNSProxy"
                fi
                echo signed >> "$path" ;;
            --display)
                echo 'Authority=Developer ID Application: Mock'
                echo "TeamIdentifier=${TEAM:-$APPLE_TEAM_ID}"
                if [[ $path != *.dmg ]]; then echo 'CodeDirectory flags=0x10000(runtime)'; fi
                if [[ $FAULT != timestamp ]]; then echo 'Timestamp=Jan 1, 2026'; fi ;;
            --verify)
                if [[ $path == *.dmg && $FAULT == image-signature ]]; then echo bad-signature; exit 1; fi
                if [[ -d $path ]]; then path="$path/Contents/MacOS/DNSProxy"; fi
                if [[ $* == *"certificate leaf = H\"$APPLE_SIGN_ID\""* ]]; then
                    grep -q signed "$path"
                else
                    [[ $* == *--strict* ]]
                    grep -q -e signed -e adhoc "$path"
                fi ;;
            *) exit 2 ;;
        esac ;;
    ditto)
        if [[ $1 == -c ]]; then
            [[ -f $4/dnsp-modern && -f $4/dnsp-macos && -d $4/DNSProxy.app ]]
            touch "$5"
        else
            [[ $1 == */check/DNSProxy.app && -f $1/Contents/CodeResources ]]
            cp -R "$1" "$2"
        fi ;;
    hdiutil)
        echo "hdiutil $1" >> "$LOG"
        case "$1" in
            create)
                [[ $* == *"-fs HFS+ -format UDZO"* && $4 == -srcfolder ]]
                [[ -f $5/DNSProxy.app/Contents/CodeResources && -f $5/LICENSE ]]
                [[ -L $5/Applications && $(readlink "$5/Applications") == /Applications ]]
                echo image > "${!#}" ;;
            verify) grep -q ticket "$2" ;;
            attach)
                [[ $* == *"-readonly -nobrowse -noautoopen -mountpoint"* && $7 == *.dmg ]]
                cp -R "${7%/*}/contents" "$6"
                if [[ $FAULT == image-tamper ]]; then echo changed >> "$6/DNSProxy.app/Contents/MacOS/DNSProxy"; fi
                if [[ $FAULT == image-mode ]]; then chmod a-x "$6/DNSProxy.app/Contents/Helpers/dnsp-modern"; fi
                if [[ $FAULT == image-link ]]; then mv "$6/Applications" "$6/unexpected"; fi ;;
            detach)
                [[ ${!#} == */mounted && -d ${!#} ]]
                if [[ $FAULT == image-busy && $2 != -force ]]; then exit 1; fi ;;
            *) exit 2 ;;
        esac ;;
    spctl)
        echo "spctl $3" >> "$LOG"
        [[ $1 == --assess && $2 == --type ]]
        if [[ $3 == open ]]; then
            [[ $* == *"--context context:primary-signature"* && ${!#} == *.dmg ]]
            if [[ $FAULT == image-gate ]]; then echo gate-failed; exit 1; fi
        else
            [[ $3 == execute && ${!#} == */mounted/DNSProxy.app ]]
            if [[ $FAULT == app-gate ]]; then echo gate-failed; exit 1; fi
        fi ;;
    xcrun)
        echo "$1 $2" >> "$LOG"
        case "$1 $2" in
            "notarytool submit")
                [[ -f $3 && $* == *"--keychain-profile dnsproxy-notary --keychain $APPLE_KEYCHAIN --wait"* ]]
                if [[ $3 == *.dmg ]]; then
                    grep -q signed "$3"
                    echo image
                else
                    echo app
                fi ;;
            "notarytool store-credentials") [[ -s ${7} ]] ;;
            "stapler staple")
                if [[ $3 == *.dmg ]]; then echo ticket >> "$3"; else touch "$3/Contents/CodeResources"; fi ;;
            "stapler validate")
                if [[ $3 == *.dmg ]]; then
                    if [[ $FAULT == image-ticket ]]; then echo invalid-ticket; exit 1; fi
                    grep -q ticket "$3"
                else
                    [[ -f $3/Contents/CodeResources ]]
                fi ;;
            *) exit 2 ;;
        esac ;;
    plutil)
        if [[ $1 == -convert ]]; then
            [[ $2 == xml1 && $3 == -o ]]
            cp "$5" "$4"
            exit 0
        fi
        [[ $1 == -extract && -s $6 ]]
        case "$2" in
            id)
                if [[ $(cat "$6") == image && $FAULT != image-id ]]; then
                    echo 12345678-1234-1234-1234-123456789013
                else
                    echo 12345678-1234-1234-1234-123456789012
                fi ;;
            status)
                if [[ $(cat "$6") == image && $FAULT == image-rejected ]]; then
                    echo Invalid
                else
                    echo "${RESULT:-Accepted}"
                fi ;;
            *) exit 2 ;;
        esac ;;
    *) exit 2 ;;
esac
SH
chmod +x mock
for cmd in git uname lipo codesign xcrun ditto plutil hdiutil spctl; do cp mock "bin/$cmd"; done

trial() {
    export ARCH=$1 DNSP_APPLE_MODE=$2 FAULT=$3
    local stage='Mac payload' app='Mac payload/DNSProxy.app/Contents' archive="dnsp-modern-1.2.3-macos-$ARCH.tar.gz"
    local image="dnsp-modern-1.2.3-macos-$ARCH.dmg"
    if [[ ${4:-} == release ]]; then
        export DNSP_APPLE_RELEASE=TESTHEAD
        mkdir "release $ARCH $FAULT"
        cp -R scripts VERSION "release $ARCH $FAULT/"
        cd "release $ARCH $FAULT"
    fi
    : > "$LOG"
    mkdir -p "$app/Helpers" "$app/MacOS" "$app/Resources"
    for f in dnsp-modern dnsp-macos Start-DNSProxy.command Start-DNSProxy-GUI.command START-HERE.txt MACOS.md MACOS-GUI.md LICENSE; do echo mock > "$stage/$f"; done
    cp "$stage/MACOS-GUI.md" "$app/Resources/"
    echo plist > "$app/Info.plist"
    if [[ $FAULT == legacy ]]; then mkdir "$app/Resources/gui"; fi
    cp "$stage/dnsp-modern" "$app/Helpers/"
    echo launcher > "$app/MacOS/DNSProxy"
    printf 'DNSProxy 1.2.3\nSource commit: TESTHEAD\nArchitecture: %s\nCompilation profile: release\nSigning: ad-hoc\n' \
        "$ARCH" > "$stage/BUILD-INFO.txt"
    echo 'Finder monitor: native SwiftUI and Charts, no Homebrew required' >> "$stage/BUILD-INFO.txt"
    (cd "$stage" && find . -type f ! -name SHA256SUMS -exec shasum -a 256 {} + | LC_ALL=C sort -k2 > SHA256SUMS)
    case "$FAULT" in
        team) export TEAM=NOTMYTEAM0 ;;
        rejection) export RESULT=Invalid ;;
        tamper) echo change >> "$stage/dnsp-modern" ;;
    esac
    local target=()
    if [[ $ARCH == universal ]]; then target=(universal); fi
    if (umask 077; bash scripts/notarize-macos.sh "$stage" ${target[@]+"${target[@]}"}) > output 2>&1; then
        [[ $FAULT == ok || $FAULT == image-busy ]] || { echo "unexpected success for $FAULT"; exit 1; }
        (cd signed && shasum -a 256 -c "$archive.sha256")
        [[ $(head -n3 "$LOG") == $'sign dnsp-modern\nsign dnsp-macos\nsign DNSProxy.app' ]]
        grep -q ad-hoc "$stage/BUILD-INFO.txt"
        tar -xOzf "signed/$archive" ./BUILD-INFO.txt | grep -q 'Developer ID Application'
        "${PYTHON:-python3}" - "signed/$archive" <<'PY'
import sys, tarfile

with tarfile.open(sys.argv[1], 'r:gz') as archive:
    for name in ('dnsp-modern', 'dnsp-macos', 'Start-DNSProxy.command', 'Start-DNSProxy-GUI.command',
                 'DNSProxy.app/Contents/MacOS/DNSProxy', 'DNSProxy.app/Contents/Helpers/dnsp-modern'):
        assert archive.getmember('./' + name).mode & 0o777 == 0o755, name
    for member in archive:
        required = 0o555 if member.isdir() else 0o444
        assert member.mode & required == required and not member.mode & 0o022, member.name
PY
        if [[ $2 == notarize ]]; then
            grep -q Accepted "signed/notarization-$ARCH.json"
            grep -q "\"arch\":\"$ARCH\"" "signed/notarization-$ARCH.json"
            grep -q "$(cut -d' ' -f1 "signed/$archive.sha256")" "signed/notarization-$ARCH.json"
            if [[ ${4:-} == release ]]; then
                (cd signed && shasum -a 256 -c "$image.sha256")
                grep -q ticket "signed/$image"
                grep -q Accepted "signed/notarization-$ARCH-dmg.json"
                grep -q "$(cut -d' ' -f1 "signed/$image.sha256")" "signed/notarization-$ARCH-dmg.json"
                grep -q "$(cut -d' ' -f1 "signed/$archive.sha256")" "signed/notarization-$ARCH-dmg.json"
                [[ $(grep -c 'notarytool submit' "$LOG") == 2 && $(grep -c 'stapler validate' "$LOG") == 4 ]]
                [[ $(grep '^spctl' "$LOG") == $'spctl open\nspctl execute' ]]
                [[ $(tail -1 "$LOG") == 'hdiutil detach' ]]
                if [[ $FAULT == image-busy ]]; then [[ $(grep -c 'hdiutil detach' "$LOG") == 2 ]]; fi
            else
                [[ $(grep -c 'stapler validate' "$LOG") == 2 && ! -e signed/$image ]]
            fi
        else
            [[ $(wc -l < "$LOG") -eq 3 ]]
        fi
    else
        case "$FAULT" in
            team) grep -q 'wrong team' output ;;
            rejection) grep -q 'status Invalid' output && ! grep -q stapler "$LOG" || exit 1 ;;
            timestamp) grep -q 'no secure timestamp' output ;;
            tamper) grep -q 'staged checksums' output ;;
            legacy) grep -q 'unexpected native monitor layout' output && [[ ! -s $LOG ]] || exit 1 ;;
            image-mode) grep -q 'mounted app or resolver is not executable' output ;;
            image-id) grep -q 'reused app submission' output ;;
            image-signature) grep -q bad-signature output ;;
            image-ticket) grep -q invalid-ticket output ;;
            image-rejected)
                grep -q 'status Invalid' output
                [[ $(grep -c 'stapler staple' "$LOG") == 1 ]] ;;
            image-gate|app-gate) grep -q gate-failed output ;;
            image-tamper) grep -q 'mounted app differs' output ;;
            image-link) grep -q 'invalid Applications link' output ;;
            *) cat output; exit 1 ;;
        esac
        [[ ! -e signed/$archive && ! -e signed/$image ]]
        if grep -q 'hdiutil attach' "$LOG"; then [[ $(tail -1 "$LOG") == 'hdiutil detach' ]]; fi
    fi
    echo "PASS $*"
}
for test in team rejection timestamp tamper ok; do
    (trial arm64 notarize "$test")
done
(trial x86_64 sign ok)
for test in legacy image-signature image-rejected image-id image-ticket image-gate image-link image-tamper image-mode app-gate image-busy ok; do
    (trial universal notarize "$test" release)
done
# A release never signs a thin package: it would publish one download per architecture again.
for arch in x86_64 arm64; do
    if (export ARCH=$arch DNSP_APPLE_MODE=notarize FAULT=ok DNSP_APPLE_RELEASE=TESTHEAD
        bash scripts/notarize-macos.sh 'Mac payload' "$arch") > output 2>&1; then exit 1; fi
    grep -q 'a release signs the universal package' output
done
echo 'PASS a release refuses a thin package'

# Stage the same two layouts as the native jobs without any real executables.
mkdir native
for arch in x86_64 arm64; do
    archive="dnsp-modern-1.2.3-macos-$arch.tar.gz"
    sed -e "s/^Architecture: .*/Architecture: $arch/" 'Mac payload/BUILD-INFO.txt' > info
    mv info 'Mac payload/BUILD-INFO.txt'
    echo "Built on a $arch runner" >> 'Mac payload/BUILD-INFO.txt'
    # One thin stand-in executable for each architecture, as each native job builds.
    for item in dnsp-modern dnsp-macos DNSProxy.app/Contents/MacOS/DNSProxy; do
        echo "thin $arch ${item##*/}" > "Mac payload/$item"
    done
    cp 'Mac payload/dnsp-modern' 'Mac payload/DNSProxy.app/Contents/Helpers/dnsp-modern'
    mkdir -p 'Mac payload/DNSProxy.app/Contents/_CodeSignature'
    echo "seal $arch" > 'Mac payload/DNSProxy.app/Contents/_CodeSignature/CodeResources'
    (cd 'Mac payload' && find . -type f ! -name SHA256SUMS -exec shasum -a 256 {} + | LC_ALL=C sort -k2 > SHA256SUMS)
    tar -czf "native/$archive" -C 'Mac payload' .
    (cd native && shasum -a 256 "$archive" > "$archive.sha256")
done
export GITHUB_SHA=TESTHEAD RELEASE_COMMIT=TESTHEAD ARCH=x86_64
if GITHUB_SHA=other bash scripts/stage-apple-release.sh; then exit 1; fi
bash scripts/stage-apple-release.sh > output
for arch in x86_64 arm64; do
    grep -Fxq "Architecture: $arch" "dist/macos-$arch/BUILD-INFO.txt"
done
echo 'PASS both tested archives staged for signing'

# Join the two staged builds. No credentials, keychain or signing identity are involved.
merge() { bash scripts/merge-macos-universal.sh "$@"; }
refuse() {
    local message=$1
    shift
    if merge "$@" > output 2>&1; then echo "unexpected merge: $message"; exit 1; fi
    grep -q "$message" output || { cat output; exit 1; }
    [[ ! -e dist/rejected ]] || rm -rf dist/rejected
}
resum() { (cd "$1" && find . -type f ! -name SHA256SUMS -exec shasum -a 256 {} + | LC_ALL=C sort -k2 > SHA256SUMS); }
variant() {
    rm -rf dist/variant
    cp -R dist/macos-arm64 dist/variant
}
variant; echo extra > dist/variant/MACOS.md; resum dist/variant
refuse 'differ in MACOS.md' dist/macos-x86_64 dist/variant dist/rejected
variant; echo extra > dist/variant/unexpected.txt; resum dist/variant
refuse 'contain different files' dist/macos-x86_64 dist/variant dist/rejected
variant; echo changed >> dist/variant/dnsp-macos
refuse 'does not match its checksums' dist/macos-x86_64 dist/variant dist/rejected
variant; sed -e 's/^Source commit: .*/Source commit: OTHER/' dist/variant/BUILD-INFO.txt > info
mv info dist/variant/BUILD-INFO.txt; resum dist/variant
refuse 'wrong arm64 build (Source commit: TESTHEAD)' dist/macos-x86_64 dist/variant dist/rejected
variant; echo different > dist/variant/DNSProxy.app/Contents/Helpers/dnsp-modern; resum dist/variant
refuse 'embedded arm64 resolver differs' dist/macos-x86_64 dist/variant dist/rejected
variant; ln -s MACOS.md dist/variant/alias
refuse 'unexpected link' dist/macos-x86_64 dist/variant dist/rejected
rm -rf dist/variant
refuse 'wrong x86_64 build (Architecture: x86_64)' dist/macos-arm64 dist/macos-x86_64 dist/rejected
refuse 'wrong x86_64 build (Architecture: x86_64)' dist/macos-arm64 dist/macos-arm64 dist/rejected
(export FAULT=slice; refuse 'slice of dnsp-modern differs from the tested binary' dist/macos-x86_64 dist/macos-arm64 dist/rejected)
merge dist/macos-x86_64 dist/macos-arm64 dist/macos-universal 2> output
refuse 'output directory already exists' dist/macos-x86_64 dist/macos-arm64 dist/macos-universal
joined=dist/macos-universal
(cd "$joined" && shasum -a 256 -c SHA256SUMS > /dev/null)
for arch in x86_64 arm64; do
    # The tested inputs are left exactly as staged.
    (cd "dist/macos-$arch" && shasum -a 256 -c SHA256SUMS > /dev/null)
    grep -Fxq "[$arch] Architecture: $arch" "$joined/BUILD-INFO.txt"
    grep -Fxq "[$arch] Built on a $arch runner" "$joined/BUILD-INFO.txt"
    # The merge itself compares each slice with its staged file before signing.
    for item in dnsp-modern dnsp-macos DNSProxy.app/Contents/MacOS/DNSProxy; do
        grep -Fxq "thin $arch ${item##*/}" "$joined/$item"
    done
done
[[ $(lipo -archs "$joined/dnsp-modern") == 'x86_64 arm64' ]]
cmp "$joined/dnsp-modern" "$joined/DNSProxy.app/Contents/Helpers/dnsp-modern"
grep -Fxq 'Architecture: universal' "$joined/BUILD-INFO.txt"
grep -Fxq 'Slices: x86_64 arm64' "$joined/BUILD-INFO.txt"
# One field of each kind for the package: a per-build line never doubles it.
for field in 'DNSProxy ' 'Source commit: ' 'Architecture: ' 'Signing: ' 'Compilation profile: ' 'Finder monitor: '; do
    [[ $(grep -c "^$field" "$joined/BUILD-INFO.txt") == 1 ]]
done
[[ ! -e $joined/DNSProxy.app/Contents/_CodeSignature/CodeResources ]]
echo 'PASS two tested builds joined into one universal package; mismatched inputs refused'

# The joined package goes through the same release signing as any staged build.
(export ARCH=universal DNSP_APPLE_MODE=notarize FAULT=ok DNSP_APPLE_RELEASE=TESTHEAD
 : > "$LOG"
 (umask 077; bash scripts/notarize-macos.sh "$joined" universal) > output 2>&1 || { cat output; exit 1; }
 name=dnsp-modern-1.2.3-macos-universal
 (cd signed && shasum -a 256 -c "$name.tar.gz.sha256" "$name.dmg.sha256" > /dev/null)
 grep -q '"arch":"universal"' signed/notarization-universal.json
 grep -q '"arch":"universal"' signed/notarization-universal-dmg.json
 tar -xOzf "signed/$name.tar.gz" ./BUILD-INFO.txt > info
 grep -Fxq 'Architecture: universal' info
 [[ $(grep -c '^Signing: ' info) == 1 ]] && grep -q '^Signing: Developer ID Application signed' info
 grep -Fxq '[arm64] Architecture: arm64' info
 [[ $(grep -c 'notarytool submit' "$LOG") == 2 ]]
 rm -f info)
echo 'PASS the universal package is signed and submitted once, with one image'

# Exercise the keychain wrapper without a real keychain, keys or network.
cat > mock-keychain <<'SH'
#!/usr/bin/env bash
set -eu
case ${0##*/} in
    base64) cat ;;
    curl) touch "${!#}" ;;
    openssl) echo dummy ;;
    shasum) cat >/dev/null ;;
    security)
        case $1 in
            set-keychain-settings)
                [[ $2 == -lut && $3 == 5400 ]] ;;
            find-identity) echo "  1) $LISTED_ID \"$LISTED_KIND: Fixture\"" ;;
            delete-keychain) echo cleanup >> "$LOG" ;;
        esac ;;
    *) exit 2 ;;
esac
SH
chmod +x mock-keychain
for cmd in base64 curl openssl shasum security; do cp mock-keychain "bin/$cmd"; done
cat > scripts/notarize-macos.sh <<'SH'
set -eu
[[ -z ${APPLE_CERTIFICATE_PASSWORD+x} && -z ${APPLE_CERTIFICATE_P12+x} && -z ${APPLE_API_KEY_P8+x} ]]
[[ ! -f ${APPLE_KEYCHAIN%/*}/identity.p12 ]]
echo "passed $1" >> "$LOG"
SH
export ARCH=x86_64 RUNNER_TEMP=$root DNSP_APPLE_MODE=sign
export GITHUB_ACTIONS=true GITHUB_SHA=TESTHEAD GITHUB_REF_PROTECTED=true
export GITHUB_EVENT_NAME=workflow_dispatch GITHUB_REPOSITORY=fantuz/DNSProxy GITHUB_REF=refs/heads/master
# The mock base64 passes its input through, so the fixtures have the decoded
# shape the keychain step checks: a first byte of 0x30 and a PEM key.
export APPLE_CERTIFICATE_P12=0fake APPLE_CERTIFICATE_PASSWORD=dummy
export LISTED_ID=$APPLE_SIGN_ID LISTED_KIND='Developer ID Application'
export APPLE_SIGN_ID=$(echo "$LISTED_ID" | tr 'A-F' 'a-f')
: > "$LOG"
bash scripts/apple-keychain.sh
[[ $(cat "$LOG") == $'passed dist/macos-x86_64\ncleanup' ]]
for fault in fingerprint kind; do
    : > "$LOG"
    if (if [[ $fault == kind ]]; then export LISTED_KIND='Apple Development'; else export LISTED_ID=FFFF; fi
        bash scripts/apple-keychain.sh) > output 2>&1; then exit 1; fi
    grep -q 'No matching Developer ID' output
    [[ $(cat "$LOG") == cleanup ]]
done
echo 'PASS temporary keychain, mixed-case fingerprint, wrong ID and wrong identity type'

export GITHUB_EVENT_NAME=push DNSP_APPLE_MODE=notarize
export APPLE_API_ISSUER=dummy APPLE_API_KEY_ID=dummy
export APPLE_API_KEY_P8=$'-----BEGIN PRIVATE KEY-----\ndummy\n-----END PRIVATE KEY-----'
: > "$LOG"
if bash scripts/apple-keychain.sh; then exit 1; fi
export DNSP_APPLE_RELEASE=wrong
if bash scripts/apple-keychain.sh 2>output; then exit 1; fi
export DNSP_APPLE_RELEASE=TESTHEAD
if GITHUB_REF_PROTECTED=false bash scripts/apple-keychain.sh 2>output; then exit 1; fi
if GITHUB_EVENT_NAME=pull_request bash scripts/apple-keychain.sh 2>output; then exit 1; fi
if DNSP_APPLE_MODE=sign bash scripts/apple-keychain.sh; then exit 1; fi
[[ ! -s $LOG ]]
bash scripts/apple-keychain.sh
[[ $(cat "$LOG") == $'notarytool store-credentials\npassed dist/macos-universal\ncleanup' ]]
echo 'PASS protected release requires notarization and signs only the universal package'
