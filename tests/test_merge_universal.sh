#!/usr/bin/env bash
# Run on a Mac. Join two tiny real builds with Apple's lipo and codesign, the
# way the release joins the two tested packages. Nothing is installed and no
# credentials, keychain or network are used.
set -euo pipefail
export LC_ALL=C
cd "$(dirname "$0")/.."
[[ $(uname -s) == Darwin ]] || { echo 'Run this test on macOS.' >&2; exit 2; }
root=$(mktemp -d "${TMPDIR:-/tmp}/DNSProxy universal test.XXXXXXXX")
trap 'rm -rf "$root"' EXIT
version=$(cat VERSION)
commit=$(git rev-parse HEAD)
sdk=$(xcrun --sdk macosx --show-sdk-path)
executables=(dnsp-modern dnsp-macos DNSProxy.app/Contents/MacOS/DNSProxy)
printf '#include <stdio.h>\nint main(void) { puts(NAME " " ARCH); return 0; }\n' > "$root/probe.c"

resum() { (cd "$1" && find . -type f ! -name SHA256SUMS -exec shasum -a 256 {} + | sort -k2 > SHA256SUMS); }

# The same layout as build-macos.sh, with a one-line program in place of each executable.
for arch in x86_64 arm64; do
    stage="$root/macos-$arch"
    contents="$stage/DNSProxy.app/Contents"
    mkdir -p "$contents/MacOS" "$contents/Helpers" "$contents/Resources"
    for item in "${executables[@]}"; do
        xcrun --sdk macosx clang -arch "$arch" -isysroot "$sdk" -mmacosx-version-min=15.0 \
            -DARCH="\"$arch\"" -DNAME="\"${item##*/}\"" -o "$stage/$item" "$root/probe.c"
        [[ $(lipo -archs "$stage/$item") == "$arch" ]]
    done
    for item in dnsp-modern dnsp-macos; do
        codesign --force --sign - --identifier "io.github.fantuz.DNSProxy.$item" "$stage/$item"
    done
    cp LICENSE packaging/macos/START-HERE.txt docs/MACOS.md docs/MACOS-GUI.md docs/BLOCKLISTS.md \
        packaging/macos/Start-DNSProxy.command packaging/macos/Start-DNSProxy-GUI.command "$stage/"
    cp "$stage/dnsp-modern" "$contents/Helpers/"
    cp docs/MACOS-GUI.md "$contents/Resources/"
    cp packaging/macos/Desktop-Info.plist "$contents/Info.plist"
    plutil -insert CFBundleShortVersionString -string "$version" "$contents/Info.plist"
    plutil -insert CFBundleVersion -string "$version" "$contents/Info.plist"
    # Another macOS release may store the same property list with different bytes.
    if [[ $arch == arm64 ]]; then plutil -convert binary1 "$contents/Info.plist"; fi
    codesign --force --sign - "$stage/DNSProxy.app"
    codesign --verify --deep --strict "$stage/DNSProxy.app"
    printf 'DNSProxy %s\nSource commit: %s\nArchitecture: %s\nMinimum macOS: 15.0\n' "$version" "$commit" "$arch" \
        > "$stage/BUILD-INFO.txt"
    printf 'Compilation profile: release\nSigning: ad-hoc integrity signatures; no Developer ID or Apple notarization\n' \
        >> "$stage/BUILD-INFO.txt"
    printf 'Finder monitor: native SwiftUI and Charts, no Homebrew required\nBuilt for the %s merge test\n' "$arch" \
        >> "$stage/BUILD-INFO.txt"
    resum "$stage"
done
if cmp -s "$root/macos-x86_64/DNSProxy.app/Contents/Info.plist" "$root/macos-arm64/DNSProxy.app/Contents/Info.plist"; then
    echo 'The two property lists should differ in bytes for this test.' >&2
    exit 1
fi

refuse() {
    local message=$1
    shift
    if bash scripts/merge-macos-universal.sh "$@" > "$root/output" 2>&1; then
        echo "The merge accepted: $message" >&2
        exit 1
    fi
    grep -q "$message" "$root/output" || { cat "$root/output" >&2; exit 1; }
    rm -rf "$root/rejected"
}
variant() {
    rm -rf "$root/variant"
    cp -R "$root/macos-arm64" "$root/variant"
}
refuse 'wrong x86_64 build' "$root/macos-arm64" "$root/macos-x86_64" "$root/rejected"
refuse 'wrong x86_64 build' "$root/macos-arm64" "$root/macos-arm64" "$root/rejected"
variant
echo 'changed after the build' >> "$root/variant/MACOS.md"
resum "$root/variant"
refuse 'differ in MACOS.md' "$root/macos-x86_64" "$root/variant" "$root/rejected"
variant
plutil -replace CFBundleName -string Other "$root/variant/DNSProxy.app/Contents/Info.plist"
resum "$root/variant"
refuse 'differ in DNSProxy.app/Contents/Info.plist' "$root/macos-x86_64" "$root/variant" "$root/rejected"
variant
# A resolver built for the wrong CPU, with honest checksums and a matching embedded copy.
cp "$root/macos-x86_64/dnsp-modern" "$root/variant/dnsp-modern"
cp "$root/macos-x86_64/dnsp-modern" "$root/variant/DNSProxy.app/Contents/Helpers/dnsp-modern"
resum "$root/variant"
refuse 'wrong architecture for the arm64 dnsp-modern' "$root/macos-x86_64" "$root/variant" "$root/rejected"
rm -rf "$root/variant"

out="$root/macos-universal"
bash scripts/merge-macos-universal.sh "$root/macos-x86_64" "$root/macos-arm64" "$out"
refuse 'output directory already exists' "$root/macos-x86_64" "$root/macos-arm64" "$out"
(cd "$out" && shasum -a 256 -c SHA256SUMS > /dev/null)
native=$(uname -m)
for item in "${executables[@]}" DNSProxy.app/Contents/Helpers/dnsp-modern; do
    lipo "$out/$item" -verify_arch x86_64 arm64
    [[ $(lipo -archs "$out/$item" | tr ' ' '\n' | sort | xargs) == 'arm64 x86_64' ]]
    codesign --verify --strict "$out/$item"
    # macOS loads this Mac's slice from the joined file.
    [[ $("$out/$item") == "${item##*/} $native" ]]
done
cmp "$out/dnsp-modern" "$out/DNSProxy.app/Contents/Helpers/dnsp-modern"
codesign --verify --deep --strict "$out/DNSProxy.app"
if codesign --display --verbose=4 "$out/DNSProxy.app" 2>&1 | grep -q 'Sealed Resources=none'; then
    echo 'The joined app does not seal its resources.' >&2
    exit 1
fi
grep -Fxq 'Architecture: universal' "$out/BUILD-INFO.txt"
grep -Fxq 'Slices: x86_64 arm64' "$out/BUILD-INFO.txt"
for arch in x86_64 arm64; do
    grep -Fxq "[$arch] Built for the $arch merge test" "$out/BUILD-INFO.txt"
    # The inputs stay exactly as they were built.
    (cd "$root/macos-$arch" && shasum -a 256 -c SHA256SUMS > /dev/null)
done
[[ $(grep -c '^Architecture: ' "$out/BUILD-INFO.txt") == 1 && $(grep -c '^Signing: ' "$out/BUILD-INFO.txt") == 1 ]]

# The release publisher reads the same files on Linux. Its reader must agree with Apple's lipo.
"${PYTHON:-python3}" - "$out" "$root/macos-$native" <<'PY'
import importlib.util
import pathlib
import sys

spec = importlib.util.spec_from_file_location('promotion', 'scripts/promote-notarized.py')
promotion = importlib.util.module_from_spec(spec)
spec.loader.exec_module(promotion)
joined, thin = map(pathlib.Path, sys.argv[1:])
for name in sorted(promotion.EXECUTABLES):
    promotion.check_universal(name, (joined / name).read_bytes())
    try:
        promotion.check_universal(name, (thin / name).read_bytes())
    except ValueError:
        continue
    sys.exit(f'The release gate accepted a single-architecture {name}')
PY
echo "Joined two real $version slices on $native: both architectures present, signatures valid, native slice runs."
