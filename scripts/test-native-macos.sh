#!/usr/bin/env bash
# Run only the monitor backend, using the resolver from the actual Finder bundle.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $(uname -s) == Darwin ]] || { echo "Native macOS is required." >&2; exit 2; }
arch=$(uname -m)
case "$arch" in arm64|x86_64) ;; *) exit 2 ;; esac
source_app=${1:-"dist/macos-$arch/DNSProxy.app"}
helper="$source_app/Contents/Helpers/dnsp-modern"
[[ -x "$helper" && ! -L "$helper" && $(lipo -archs "$helper") == "$arch" ]] || {
    echo "Expected a native bundled dnsp-modern executable." >&2
    exit 1
}
codesign --verify --strict "$helper"

# A throwaway app exercises Bundle.main with spaces in its path. Do not change
# the app or resolver that will be uploaded, or install anything on the runner.
scratch=$(mktemp -d "${TMPDIR:-/tmp}/DNSProxy monitor tests.XXXXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
contents="$scratch/DNSProxy.app/Contents"
mkdir -p "$contents/MacOS" "$contents/Helpers"
cp "$source_app/Contents/Info.plist" "$contents/"
cp "$helper" "$contents/Helpers/"
sources=()
for file in tools/native-macos/*.swift; do
    [[ $file == */Entry.swift ]] || sources+=("$file")
done
xcrun --sdk macosx swiftc -swift-version 5 -parse-as-library -target "$arch-apple-macosx15.0" \
    "${sources[@]}" tools/native-macos/tests/*.swift -o "$contents/MacOS/DNSProxy"
codesign --force --sign - "$scratch/DNSProxy.app"
cmp "$helper" "$contents/Helpers/dnsp-modern"
"$contents/MacOS/DNSProxy"
