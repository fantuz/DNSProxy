#!/usr/bin/env bash
# Run before the signing step. Only accept this run's exact release source.
set -euo pipefail
[[ $(git rev-parse HEAD) == "$RELEASE_COMMIT" ]]
version=$(cat VERSION)
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
if [[ -n ${STAGED_COMMIT:-} ]]; then
    [[ $GITHUB_EVENT_NAME == workflow_dispatch && $RELEASE_COMMIT == "$STAGED_COMMIT" &&
       $version == "$REQUESTED_VERSION" && $(git show -s --format=%P HEAD) == "$GITHUB_SHA" &&
       $(git diff --name-only --no-renames "$GITHUB_SHA" HEAD --) == VERSION ]]
    expected=$(printf '%s\n' "$version" | git hash-object --stdin)
    [[ $(git ls-tree HEAD -- VERSION) == "100644 blob $expected"$'\tVERSION' ]]
else
    [[ $RELEASE_COMMIT == "$GITHUB_SHA" ]]
fi

for arch in x86_64 arm64; do
    archive="dnsp-modern-$version-macos-$arch.tar.gz"
    (cd native && shasum -a 256 "$archive" | cmp - "$archive.sha256")
    stage="dist/macos-$arch"
    mkdir -p dist
    mkdir "$stage"
    "${PYTHON:-python3}" - "native/$archive" "$stage" <<'PY'
import pathlib, sys, tarfile

with tarfile.open(sys.argv[1], "r:gz") as archive:
    for item in archive.getmembers():
        path = pathlib.PurePosixPath(item.name)
        if path.is_absolute() or ".." in path.parts or not (item.isfile() or item.isdir()):
            raise SystemExit("Unsafe member in macOS release package")
    archive.extractall(sys.argv[2], filter="data")
PY
    grep -Fxq "Source commit: $RELEASE_COMMIT" "$stage/BUILD-INFO.txt"
    grep -Fxq "Architecture: $arch" "$stage/BUILD-INFO.txt"
    (cd "$stage" && shasum -a 256 -c SHA256SUMS)
done
