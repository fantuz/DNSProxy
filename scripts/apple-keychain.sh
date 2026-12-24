#!/usr/bin/env bash
# A fresh GitHub-hosted Mac. Credentials are scoped to this single step.
set +x
set -euo pipefail
umask 077
[[ $(uname -s) == Darwin && ${GITHUB_ACTIONS:-} == true &&
   ( ${GITHUB_EVENT_NAME:-} == workflow_dispatch || ${GITHUB_EVENT_NAME:-} == push ) &&
   ${GITHUB_REPOSITORY:-} == fantuz/DNSProxy && ${GITHUB_REF:-} == refs/heads/master &&
   ${GITHUB_REF_PROTECTED:-} == true && $(git rev-parse HEAD) == "${DNSP_APPLE_RELEASE:-$GITHUB_SHA}" ]] || {
    echo 'Use the protected master signing workflow.' >&2
    exit 1
}
if [[ -n ${DNSP_APPLE_RELEASE:-} ]]; then
    [[ $DNSP_APPLE_MODE == notarize ]] || exit 1
    [[ $DNSP_APPLE_RELEASE == "$GITHUB_SHA" || ( $GITHUB_EVENT_NAME == workflow_dispatch &&
       $(git show -s --format=%P HEAD) == "$GITHUB_SHA" &&
       $(git diff --name-only --no-renames "$GITHUB_SHA" HEAD --) == VERSION ) ]] || exit 1
else
    [[ $GITHUB_EVENT_NAME == workflow_dispatch ]] || exit 1
fi
: "${APPLE_TEAM_ID:?}" "${APPLE_SIGN_ID:?}" "${APPLE_CERTIFICATE_P12:?}" "${APPLE_CERTIFICATE_PASSWORD:?}"
[[ $APPLE_SIGN_ID =~ ^[0-9A-Fa-f]{40}$ && $APPLE_TEAM_ID =~ ^[A-Z0-9]{10}$ ]] || {
    echo 'Invalid signing certificate fingerprint or team ID.' >&2
    exit 1
}
case "$DNSP_APPLE_MODE" in
    sign) ;;
    notarize) : "${APPLE_API_ISSUER:?}" "${APPLE_API_KEY_ID:?}" "${APPLE_API_KEY_P8:?}" ;;
    *) exit 2 ;;
esac

private=$(mktemp -d "$RUNNER_TEMP/dnsproxy-signing.XXXXXXXX")
export APPLE_KEYCHAIN="$private/dnsproxy.keychain-db"
cleanup() {
    security delete-keychain "$APPLE_KEYCHAIN" >/dev/null 2>&1 || true
    rm -f "$private/identity.p12" "$private/issuer.cer" "$private/notary.p8"
    rmdir "$private" || true
}
trap cleanup EXIT
# Drop exported private values before invoking tools that don't need them.
printf '%s' "$APPLE_CERTIFICATE_P12" | base64 -D > "$private/identity.p12"
p12_password=$APPLE_CERTIFICATE_PASSWORD
if [[ $DNSP_APPLE_MODE == notarize ]]; then
    printf '%s' "$APPLE_API_KEY_P8" | base64 -D > "$private/notary.p8"
fi
unset APPLE_CERTIFICATE_P12 APPLE_CERTIFICATE_PASSWORD APPLE_API_KEY_P8

# Pin the public G2 intermediate. Never alter system trust settings.
curl --fail --silent --show-error --max-time 45 --retry 2 \
    https://www.apple.com/certificateauthority/DeveloperIDG2CA.cer -o "$private/issuer.cer"
(cd "$private" && echo 'f16cd3c54c7f83cea4bf1a3e6a0819c8aaa8e4a1528fd144715f350643d2df3a  issuer.cer' | shasum -a 256 -c -)
password=$(openssl rand -hex 32)
security create-keychain -p "$password" "$APPLE_KEYCHAIN"
# One temporary keychain serves both architectures. Allow the protected
# release job's 135-minute budget for all four submissions. Keep the pilot
# timeout unchanged and delete the keychain as soon as the step exits.
keychain_timeout=5400
if [[ -n ${DNSP_APPLE_RELEASE:-} ]]; then keychain_timeout=8100; fi
security set-keychain-settings -lut "$keychain_timeout" "$APPLE_KEYCHAIN"
security unlock-keychain -p "$password" "$APPLE_KEYCHAIN"
security import "$private/issuer.cer" -k "$APPLE_KEYCHAIN"
security import "$private/identity.p12" -P "$p12_password" -k "$APPLE_KEYCHAIN" -T /usr/bin/codesign
unset p12_password
rm -f "$private/identity.p12"
security set-key-partition-list -S apple-tool:,apple:,codesign: -s -k "$password" "$APPLE_KEYCHAIN" >/dev/null
unset password
security list-keychains -d user -s "$APPLE_KEYCHAIN"
security find-identity -v -p codesigning "$APPLE_KEYCHAIN" |
    awk -v id="$APPLE_SIGN_ID" 'toupper($2) == toupper(id) && /"Developer ID Application: / { found=1 }
        END { exit !found }' || {
    echo 'No matching Developer ID Application signing identity in the temporary keychain.' >&2
    exit 1
}

if [[ $DNSP_APPLE_MODE == notarize ]]; then
    xcrun notarytool store-credentials dnsproxy-notary --keychain "$APPLE_KEYCHAIN" \
        --key "$private/notary.p8" --key-id "$APPLE_API_KEY_ID" --issuer "$APPLE_API_ISSUER"
    rm -f "$private/notary.p8"
fi
unset APPLE_API_ISSUER APPLE_API_KEY_ID
if [[ -n ${DNSP_APPLE_RELEASE:-} ]]; then
    # Native builds have already run on their own CPUs. Never execute archive contents here.
    for arch in x86_64 arm64; do
        echo "Signing $arch"
        bash scripts/notarize-macos.sh "dist/macos-$arch" "$arch"
    done
else
    bash scripts/notarize-macos.sh "dist/macos-$(uname -m)"
fi
