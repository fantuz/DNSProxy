#!/usr/bin/env bash
# Offline smoke test. No Apple credentials, tools, keychains or network access.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
mkdir "$root/bin" "$root/scripts"
cp scripts/notarize-macos.sh scripts/apple-keychain.sh scripts/stage-apple-release.sh "$root/scripts/"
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
    lipo) echo "$ARCH" ;;
    codesign)
        path=${!#}
        case $1 in
            --force)
                [[ $* == *"--sign $APPLE_SIGN_ID --keychain $APPLE_KEYCHAIN --options runtime --timestamp"* ]]
                echo "sign ${path##*/}" >> "$LOG"
                if [[ -d $path ]]; then
                    cmp "$path/../dnsp-modern" "$path/Contents/Helpers/dnsp-modern"
                    path="$path/Contents/MacOS/DNSProxy"
                fi
                echo signed >> "$path" ;;
            --display)
                echo 'Authority=Developer ID Application: Mock'
                echo "TeamIdentifier=${TEAM:-$APPLE_TEAM_ID}"
                echo 'CodeDirectory flags=0x10000(runtime)'
                if [[ $FAULT != timestamp ]]; then echo 'Timestamp=Jan 1, 2026'; fi ;;
            --verify)
                [[ $* == *--deep* || $* == *"certificate leaf = H\"$APPLE_SIGN_ID\""* ]]
                if [[ -d $path ]]; then path="$path/Contents/MacOS/DNSProxy"; fi
                grep -q signed "$path" ;;
            *) exit 2 ;;
        esac ;;
    ditto)
        [[ -f $4/dnsp-modern && -f $4/dnsp-macos && -d $4/DNSProxy.app ]]
        touch "$5" ;;
    xcrun)
        echo "$1 $2" >> "$LOG"
        case "$1 $2" in
            "notarytool submit")
                [[ -f $3 && $* == *"--keychain-profile dnsproxy-notary --keychain $APPLE_KEYCHAIN --wait"* ]]
                echo 'mock response' ;;
            "notarytool store-credentials") [[ -s ${7} ]] ;;
            "stapler staple") touch "$3/Contents/CodeResources" ;;
            "stapler validate") [[ -f $3/Contents/CodeResources ]] ;;
            *) exit 2 ;;
        esac ;;
    plutil)
        [[ $1 == -extract && -s $6 ]]
        case "$2" in
            id) echo 12345678-1234-1234-1234-123456789012 ;;
            status) echo "${RESULT:-Accepted}" ;;
            *) exit 2 ;;
        esac ;;
    *) exit 2 ;;
esac
SH
chmod +x mock
for cmd in git uname lipo codesign xcrun ditto plutil; do cp mock "bin/$cmd"; done

trial() {
    export ARCH=$1 DNSP_APPLE_MODE=$2 FAULT=$3
    local stage='Mac payload' app='Mac payload/DNSProxy.app/Contents' archive="dnsp-modern-1.2.3-macos-$ARCH.tar.gz"
    : > "$LOG"
    mkdir -p "$app/Helpers" "$app/MacOS"
    for f in dnsp-modern dnsp-macos START-HERE.txt MACOS.md MACOS-GUI.md; do echo mock > "$stage/$f"; done
    cp "$stage/dnsp-modern" "$app/Helpers/"
    echo launcher > "$app/MacOS/DNSProxy"
    printf 'DNSProxy 1.2.3\nSource commit: TESTHEAD\nArchitecture: %s\nCompilation profile: release\nSigning: ad-hoc\n' \
        "$ARCH" > "$stage/BUILD-INFO.txt"
    (cd "$stage" && find . -type f ! -name SHA256SUMS -exec shasum -a 256 {} + | LC_ALL=C sort -k2 > SHA256SUMS)
    case "$FAULT" in
        team) export TEAM=NOTMYTEAM0 ;;
        rejection) export RESULT=Invalid ;;
        tamper) echo change >> "$stage/dnsp-modern" ;;
    esac
    if bash scripts/notarize-macos.sh "$stage" > output 2>&1; then
        [[ $FAULT == ok ]] || { echo "unexpected success for $FAULT"; exit 1; }
        (cd signed && shasum -a 256 -c "$archive.sha256")
        [[ $(head -n3 "$LOG") == $'sign dnsp-modern\nsign dnsp-macos\nsign DNSProxy.app' ]]
        grep -q ad-hoc "$stage/BUILD-INFO.txt"
        tar -xOzf "signed/$archive" ./BUILD-INFO.txt | grep -q 'Developer ID Application'
        if [[ $2 == notarize ]]; then
            grep -q Accepted "signed/notarization-$ARCH.json"
            grep -q "\"arch\":\"$ARCH\"" "signed/notarization-$ARCH.json"
            grep -q "$(cut -d' ' -f1 "signed/$archive.sha256")" "signed/notarization-$ARCH.json"
            [[ $(grep -c 'stapler validate' "$LOG") == 2 ]]
        else
            [[ $(wc -l < "$LOG") -eq 3 ]]
        fi
    else
        case "$FAULT" in
            team) grep -q 'wrong team' output ;;
            rejection) grep -q 'status Invalid' output && ! grep -q stapler "$LOG" || exit 1 ;;
            timestamp) grep -q 'no secure timestamp' output ;;
            tamper) grep -q 'staged checksums' output ;;
            *) cat output; exit 1 ;;
        esac
        [[ ! -e signed/$archive ]]
    fi
    echo "PASS $*"
}
for test in team rejection timestamp tamper ok; do
    (trial arm64 notarize "$test")
done
(trial x86_64 sign ok)

# Stage the same two layouts as the native jobs without any real executables.
mkdir native
for arch in x86_64 arm64; do
    archive="dnsp-modern-1.2.3-macos-$arch.tar.gz"
    sed -e "s/^Architecture: .*/Architecture: $arch/" 'Mac payload/BUILD-INFO.txt' > info
    mv info 'Mac payload/BUILD-INFO.txt'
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
export APPLE_CERTIFICATE_P12=fake APPLE_CERTIFICATE_PASSWORD=dummy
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
export APPLE_API_ISSUER=dummy APPLE_API_KEY_ID=dummy APPLE_API_KEY_P8=dummy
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
[[ $(cat "$LOG") == $'notarytool store-credentials\npassed dist/macos-x86_64\npassed dist/macos-arm64\ncleanup' ]]
echo 'PASS protected release requires notarization, Intel first, then Apple Silicon'
