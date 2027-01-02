# Security policy

## Supported versions

The supported implementation is `dnsp-modern`. Security fixes land on `master`
and ship in subsequent releases. If you found an issue on an older release,
include that version and whether it also affects the latest release if you can
check safely. The archived DNSProxy implementations are historical references.

## Reporting a vulnerability

Use [GitHub's private vulnerability reporting](https://github.com/fantuz/DNSProxy/security/advisories/new)
for suspected vulnerabilities. Use the [issue tracker](https://github.com/fantuz/DNSProxy/issues)
for general bugs and feature requests.

In a private report, include what you can reproduce.

- The output of `dnsp-modern --version`, the OS and architecture, and how you
  installed the binary.
- The relevant listener and upstream settings, including the transports used.
- Minimal steps or test data that reproduce the issue and the impact you observed.

Redact credentials and private client or network data from logs and test cases.

## Coordinated disclosure

Maintainers use the private advisory thread to confirm impact, coordinate a fix
or mitigation, and agree on disclosure timing. Please keep vulnerability details
private during that process. A published advisory identifies affected and fixed
versions and describes available mitigations.

## Security and release assurance

This section lists the checks built into development and release, what each
one covers and whether it can stop a release. It is an inventory, not a
promise: a passing check, a green badge or a code-signing certificate shows
that the check ran on that revision. None of them shows that the software has
no vulnerabilities.

### Checks on every change

| Check | What it covers | When it runs | Can it stop a merge? |
| --- | --- | --- | --- |
| Code scanning (GitHub default setup) | CodeQL for C, Python, GitHub Actions workflows and the other languages GitHub detects in the repository | Pull requests and pushes to `master` | It reports to code scanning. It is not a required check. |
| Managed CodeQL run, [`codeql.yml`](.github/workflows/codeql.yml) | A full build of `dnsp-modern` analysed for C. The result is kept as a workflow artifact and is not uploaded, so default setup stays the one source of alerts. | Pushes to `master` that touch the resolver or its build, and pull requests that do | Yes, as part of `DNSProxy PR checks` |
| Sanitizers | The integration tests under AddressSanitizer and UndefinedBehaviorSanitizer | Every pull request | Yes |
| Parser fuzzing, [`dnsp-modern-fuzz.yml`](.github/workflows/dnsp-modern-fuzz.yml) | libFuzzer on the DNS and HTTP cache parsers for 30 seconds per run, with a seed corpus. A crash uploads its reproducer. | Pull requests that change the resolver, its build, the fuzz target or the resolver tests | Yes |
| Platform tests | DEB and RPM builds on amd64 and arm64, an IPv4-only host, native Windows on AMD64 and ARM64, macOS on Apple Silicon and Intel, the GTK desktop monitor and the container image | Pull requests that touch the matching code; all of them when the build or a workflow changes | Yes |
| Protocol fixtures | A loopback TLS upstream: protocol negotiation, reply correctness next to two other forwarders, and streams over a lossy link | Pull requests that change the resolver, `ci/` or `bench/` | Yes |

`master` accepts a change only through a pull request whose `DNSProxy PR checks`
result is green on an up-to-date branch. Force pushes and deletion of `master`
are refused. A job that the path rules skip counts as passed; a job that fails
or is cancelled does not.

### Checks on a release

| Step | What it does | Blocks publication? |
| --- | --- | --- |
| Test gate | The signing job starts only after the DEB, RPM, sanitizer, IPv4-only, Windows, macOS and container jobs of the same run have passed. | Yes |
| Maintainer approval | Signing runs in the `apple-signing` environment, which needs a maintainer's approval for each run. The signing secrets exist only there. | Yes |
| Secret and certificate checks | The signing secrets must have the expected encoding before a keychain is created or Apple is contacted, and the Apple intermediate certificate must match a pinned SHA-256. | Yes |
| Mac signature and notarization | The app, the resolver and the service helper are signed with Developer ID and notarized by Apple, from 4.15.1. [How to check a download](docs/MACOS.md#download-approval-and-signing) | Yes |
| Checksums | `SHA256SUMS` lists every file. After upload, the published files are compared with it. | Yes |
| Homebrew pin | The formula is pinned to a release only when that release has a complete `SHA256SUMS`. | Yes, for the pin |

Dependabot proposes updates every week for the GitHub Actions and for the
Python packages of the test fixtures. Every action is pinned to a commit.

### What is not signed

- **Windows.** Setup EXEs, resolver binaries, PowerShell scripts and portable
  bundles are unsigned and give no Authenticode publisher verification. Check
  the download against `SHA256SUMS`. [Windows guide](docs/WINDOWS.md#download-and-start)
- **Linux packages.** The DEB and RPM files are not signed and there is no
  signed package repository. Check the download against `SHA256SUMS`.
- **Container image.** The image is published from the tested bundle by digest.
  It carries no provenance attestation and no SBOM.
- **Mac.** Releases before 4.15.1 have no Developer ID signature. CI, local and
  Homebrew builds use ad-hoc signatures.

### Keeping this section current

Update this section in the same pull request when a workflow is added, renamed
or removed, when a job joins or leaves `DNSProxy PR checks` or the release
gate, or when a download gains or loses a signature. The project page carries
a shorter table that links here; keep the two in step. Code-scanning findings
and private reports stay in the private advisory until a fix is coordinated.
`packaging/test_readme_badges.py` checks that every workflow and guide linked
from this file exists.
