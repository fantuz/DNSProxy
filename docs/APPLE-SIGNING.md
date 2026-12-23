# Developer ID signing pilot

The [manual workflow](../.github/workflows/dnsp-apple.yml) produces one
macOS test archive per run. It does not publish a release or change existing
downloads, PR builds or Homebrew. The app still uses the [external GTK
runtime](MACOS-GUI.md). Apple signing does not install that runtime.

## Run a pilot

1. In **Actions → DNSProxy macOS signing pilot**, select **Run workflow** on
   the protected `master` branch. Select `x86_64` for Intel or `arm64` for
   Apple Silicon. Start with `sign` to check the identity and timestamp.
2. Review the exact commit and workflow before approving the `apple-signing`
   deployment. Only approve a manual run for a trusted commit. Anyone who can
   change the workflow on an allowed ref could ask it to use the identity.
3. Select `notarize` for a fresh signed build submitted to Apple. Each run
   requires approval. Apple must return `Accepted` before the job staples the
   ticket to `DNSProxy.app`. The submission includes both standalone tools.
   Standalone executables cannot carry a stapled ticket.
4. Download the `apple-candidate-…` artifact within seven days. Unpack
   GitHub's outer ZIP. In that directory verify the tarball, extract it into
   a new directory and check its contents on a Mac.

```sh
shasum -a 256 -c *.tar.gz.sha256
mkdir candidate
tar -xzf dnsp-modern-*-macos-*.tar.gz -C candidate
cd candidate
shasum -a 256 -c SHA256SUMS
grep '^Signing:' BUILD-INFO.txt
codesign --verify --deep --strict --verbose=2 DNSProxy.app
codesign --verify --strict dnsp-modern
codesign --verify --strict dnsp-macos
```

For a notarized build only, run `xcrun stapler validate DNSProxy.app`
and `spctl --assess --type execute --verbose=2 DNSProxy.app`. Repeat the
[interactive acceptance test](MACOS.md#download-approval-and-signing) on
each target. A signed build alone does not establish Apple acceptance.
If the upload times out, check its status in the Apple notary service before
making another submission. Never distribute a rejected or incomplete build.

## Configure the protected environment

In `fantuz/DNSProxy`, limit the `apple-signing` environment to the branch
`master` and require a trusted maintainer to review deployments. Store
these values only as environment secrets. Do not put key files in a checkout
or attach them to a run, issue or PR.

| Secret | Contents |
| --- | --- |
| `APPLE_CERTIFICATE_P12` | Base64 of a password-protected PKCS#12 export of the Developer ID Application identity |
| `APPLE_CERTIFICATE_PASSWORD` | Password for that export |
| `APPLE_SIGN_ID` | 40 hex characters identifying the signing certificate in the keychain |
| `APPLE_TEAM_ID` | 10-character Apple Developer team identifier |
| `APPLE_API_KEY_P8` | Base64 of the App Store Connect team API key, needed only for notarization |
| `APPLE_API_KEY_ID` | App Store Connect key identifier |
| `APPLE_API_ISSUER` | App Store Connect issuer UUID |

Use a separate Developer-role [team API key](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-api/).
Apple applies the role across all apps on the team. The signing identity
can sign other Mac software too. Reviewers must protect both credentials.
The signing step uses a temporary keychain on an ephemeral hosted Mac.
It verifies the [Apple G2 intermediate](https://www.apple.com/certificateauthority/)
against a pinned digest before import. When changing the issuer, verify the
new intermediate independently and update the pin in a reviewed change.

To suspend signing, reject pending deployments and remove access to the
environment secrets. For suspected compromise, follow the [security
policy](../SECURITY.md) and contact Apple about revocation. Keep encrypted
backups of the original keys outside GitHub. GitHub secrets cannot be
downloaded as a backup.

## Offline checks

Run `bash tests/test_notarize_macos.sh` without credentials. The fixtures
simulate Apple tools, check rejection and tampering, verify the signing
order and exercise both modes. Real signing, timestamping, notarization and
Gatekeeper checks need a Mac. See [Apple's notarization workflow](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow).
