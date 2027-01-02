# Developer ID signing and notarization

## Release builds

Merging a new `VERSION` into protected `master` starts the
[release workflow](../.github/workflows/dnsp-modern.yml). A
[manual release](../packaging/README-packaging.md#automatic-and-manual-releases)
from that branch follows the same signing checks. A tag push cannot start
signing or publish a release.

Starting with **4.16.0**, a release provides one universal DMG and one
universal TAR.GZ for Intel and Apple Silicon Macs. Both contain the same
[SwiftUI app](MACOS-GUI.md) with its own resolver.
All monitor features, including the advanced controls,
run on macOS 15 or later without Homebrew, GTK or Python. **4.15.1** was the
first Developer ID signed and notarized release. It shipped one TAR.GZ
archive for each architecture and its desktop launcher required Homebrew GTK
and Python.

1. Review the release commit, workflow changes and native macOS test results
   before approving the `apple-signing` deployment. Reject unexpected runs.
   Approval gives the job access to the signing identity and Apple API key.
2. The job uses the two tested archives from this run, one built on an Intel
   runner and one on Apple Silicon. Before it loads any credential it joins
   them into one universal package with Apple's `lipo`
   ([`merge-macos-universal.sh`](../scripts/merge-macos-universal.sh)). The
   join refuses packages from another commit, packages that do not match
   their checksums, and any difference outside the executables. It extracts
   each slice again and requires it to be byte-identical to the binary the
   native runner tested. Nothing from either package is executed.
3. The job signs the joined resolver and service helper, embeds the signed
   resolver in `DNSProxy.app` and signs the app. Each signature uses the
   hardened runtime and a secure timestamp. Apple receives the app and both
   standalone tools in one submission. The job requires an `Accepted`
   response, staples the ticket to the app and verifies the signatures,
   ticket and checksums after repackaging. The standalone tools cannot carry
   a stapled ticket. A release never signs a single-architecture package.
4. The protected signing job builds a compressed, read-only DMG from the
   verified app extracted from the final TAR.GZ. The image also contains
   the license and an Applications shortcut. It receives its own timestamped
   Developer ID signature and a separate submission to Apple. Only after
   `Accepted` does the job staple and validate the image ticket. It checks
   the image signature, integrity and Gatekeeper assessment, mounts the image
   read-only, compares the app with the archive, checks the app signature,
   embedded resolver, ticket and Gatekeeper assessment, then detaches it.
   The signing job never launches the mounted app or its resolver.
5. Publication requires the universal archive, its disk image and all other
   [release checks](../packaging/README-packaging.md#automatic-and-manual-releases).
   The publisher checks two distinct Apple submission IDs against the
   exact commit and final file hashes. The image receipt also records its
   source archive's hash. Without running anything, the publisher reads each
   executable in the archive and requires exactly one Intel and one Apple
   Silicon slice. It then replaces the two tested single-architecture archives
   with the universal pair. A missing or failed check blocks the
   whole release. Public downloads use the release's `SHA256SUMS`.
   See [Mac verification](MACOS.md#download-approval-and-signing).

Earlier downloads keep their original signatures. PRs, ordinary CI builds
and Homebrew source builds do not use the Developer ID credentials.

<a id="developer-id-signing-pilot"></a>

## Run a pilot

The separate [manual workflow](../.github/workflows/dnsp-apple.yml) produces
one single-architecture test TAR.GZ per run. A pilot does not join
architectures, create a DMG or publish a release.
Its artifacts cannot replace either of the tested release archives.

1. In **Actions → DNSProxy macOS signing pilot**, select **Run workflow** on
   the protected `master` branch. Select `x86_64` for Intel or `arm64` for
   Apple Silicon. Start with `sign` to check the identity and timestamp.
2. Review the exact commit and workflow before approving the `apple-signing`
   deployment. Only approve a pilot for a trusted commit. Anyone who can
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
| `APPLE_CERTIFICATE_P12` | Base64 of the binary, password-protected PKCS#12 export of the Developer ID Application identity |
| `APPLE_CERTIFICATE_PASSWORD` | Password for that export |
| `APPLE_SIGN_ID` | 40 hex characters identifying the signing certificate in the keychain |
| `APPLE_TEAM_ID` | 10-character Apple Developer team identifier |
| `APPLE_API_KEY_P8` | The App Store Connect team API key, needed only for notarization: Base64 of the `.p8` file, or its PEM text |
| `APPLE_API_KEY_ID` | App Store Connect key identifier |
| `APPLE_API_ISSUER` | App Store Connect issuer UUID |

Use a separate Developer-role [team API key](https://developer.apple.com/help/app-store-connect/get-started/app-store-connect-api/).
Apple applies the role across all apps on the team. The signing identity
can sign other Mac software too. Reviewers must protect both credentials.
The signing step uses a temporary keychain on an ephemeral hosted Mac.
It verifies the [Apple G2 intermediate](https://www.apple.com/certificateauthority/)
against a pinned digest before import. When changing the issuer, verify the
new intermediate independently and update the pin in a reviewed change.

The keychain step checks the encodings before it creates a keychain or
contacts any host: the `.p12` value must decode to a PKCS#12 file, and in
notarize mode the `.p8` value must be, or decode to, a PEM private key that
parses. A raw PEM key is never Base64-decoded, and a refusal names the
secret, never a value. The step adds its temporary keychain in front of the
keychain search list and restores the list when it ends, whether it
succeeded or failed.

The Developer ID Application certificate identifies the team, not this
project. The one that signed 4.15.1 belongs to team `Z5RR42UDV5`, has
SHA-256 `BBECDFD49B99909E8346094186FC534AA019FDBCFB1F69DE182B1E07F303D262`
and is valid until 22 January 2028. On a Mac,
`codesign --display --verbose=4` on a downloaded tool prints
`TeamIdentifier=Z5RR42UDV5`; a different team identifier means the file was
not signed by this project. Releases signed before the certificate expires
keep working. Signing after that date needs a new certificate, with
`APPLE_CERTIFICATE_P12`, `APPLE_CERTIFICATE_PASSWORD` and `APPLE_SIGN_ID`
updated. Do not revoke the old certificate as part of a renewal: Apple stops
software signed with a revoked Developer ID certificate from being installed
or launched. A team can hold five Developer ID Application certificates.

To suspend signing, reject pending deployments and remove access to the
environment secrets. For suspected compromise, follow the [security
policy](../SECURITY.md) and contact Apple about revocation. Keep encrypted
backups of the original keys outside GitHub. GitHub secrets cannot be
downloaded as a backup.

## Offline checks

Run `bash tests/test_notarize_macos.sh` and `python3 tests/test_promote_notarized.py`
without credentials. The fixtures simulate Apple tools, rejection, image
tampering, Gatekeeper failures and unmount retries. They check the join of
the two builds and its refusals, signing order, acceptance receipts, hashes
and the two-slice check. On a Mac, `bash tests/test_merge_universal.sh` joins
two small real programs with Apple's own `lipo` and `codesign`; the native CI
jobs run it on both architectures. `python3 -m unittest discover -s tests -p
test_apple_keychain.py` runs the keychain step against stand-in tools: wrong
secret encodings, every later failure and the cleanup after each. On the
native CI Macs it also runs the encoding and search-list helpers against the
real system tools. Real Developer ID signing, timestamping, notarization and
Gatekeeper checks need a Mac. See [Apple's notarization workflow](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow).
