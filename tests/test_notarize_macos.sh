#!/usr/bin/env bash
# Offline smoke test. No Apple credentials, tools, keychains or network access.
set -euo pipefail
cd "$(dirname "$0")/.."
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
mkdir "$root/bin" "$root/scripts"
cp scripts/notarize-macos.sh "$root/scripts/"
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
