# Packages and releases

[← All guides](README.md) · [Project page](../README.md)

The [4.16.0 release notes](releases/4.16.0.md) cover the native SwiftUI monitor and the Mac disk images.
The [4.15.1 release notes](releases/4.15.1.md) cover Developer ID signing and notarization of the Mac app and tools.
The [4.15.0 release notes](releases/4.15.0.md) cover the dark, light and system appearance, state pill and refreshed charts of the desktop monitor.
The [4.14.0 release notes](releases/4.14.0.md) cover EDNS client-subnet and cookie stripping, a client allow-list with a per-source request-slot share, opt-in serve-stale, cache and failover metrics, and persistent desktop Start/Stop controls.
The [4.13.4 release notes](releases/4.13.4.md) cover multiple HTTPS bootstrap addresses, in-flight UDP HTTPS/SVCB coalescing, and opt-in DoH transaction-ID normalization.
The [4.13.3 release notes](releases/4.13.3.md) cover upstream timing and failover improvements.
The [4.13.2 release notes](releases/4.13.2.md) cover safer Windows service upgrades.
The [4.13.1 release notes](releases/4.13.1.md) cover macOS launch diagnostics,
signed app integrity, Homebrew installation and release pinning.
The [4.13.0 release notes](releases/4.13.0.md) cover parallel DNS-over-TCP pipelining
with out-of-order replies and the canonical-key, two-way answer cache.
The [4.12.4 release notes](releases/4.12.4.md) cover trusted blocklist validator
selection, subtree filtering for binary DNS labels and rejection of partial feeds.
The [4.12.3 release notes](releases/4.12.3.md) cover CI checkout and release
staging hardening, safer test fixtures and reliable Windows ARM64 failover checks.
The [4.12.2 release notes](releases/4.12.2.md) cover primary and backup
cache isolation, DNS reply freshness and interrupted blocklist downloads.
The [4.12.1 release notes](releases/4.12.1.md) cover lower desktop CPU
use when polling resolver logs and how Windows builds refresh bundled libcurl.
The [4.12.0 release notes](releases/4.12.0.md) cover the macOS Finder app,
warm-cache and OS resolver comparisons, and release asset verification.
The [4.11.1 release notes](releases/4.11.1.md) cover the retirement of
`dnsp-h2.c` and the port allocation fix for loopback tests and benchmarks.
The [4.11.0 release notes](releases/4.11.0.md) cover DNS outcome metrics,
HTTPS/SVCB and negative caching, desktop settings validation, Windows service
reconfiguration and measured Apple Silicon build times.
The [4.10.0 release notes](releases/4.10.0.md) describe the shared desktop
interface, native Windows GUI installers and native Mac monitor.
See the [4.9.0 release notes](releases/4.9.0.md) for faster desktop
sampling, timestamped charts, balanced information panels and CI build reuse.
The [4.8.0 release notes](releases/4.8.0.md) cover stable desktop refresh,
statistics, monitoring preferences and resolver launch controls. The
[4.7.0 release notes](releases/4.7.0.md) cover Debian 13 slim container
images, tested image publication and upgrade guidance. The
[4.6.0 release notes](releases/4.6.0.md) describe desktop packages,
latency reporting and delayed parallel upstream requests.

GitHub Actions builds DEBs for Debian 13 and Ubuntu 22.04/24.04, and RPMs for
Rocky Linux 9. Each distribution has native x86-64 and ARM64 builds. Download
the matching package and `SHA256SUMS` from
[GitHub Releases](https://github.com/fantuz/DNSProxy/releases).
Windows builds offer native AMD64 and Windows 11 ARM64 portable ZIPs from
the same C resolver. Both architectures are available from v4.5.0 onward;
resolver/service and bundled desktop setup EXEs are available from v4.10.0 onward. See the
[Windows guide](WINDOWS.md) for architecture selection, launch and DNS setup.

Merging a new `VERSION` into protected `master` starts a release build.
Publication requires the Linux package matrix, sanitizers, native Windows
and macOS tests, Windows desktop installer checks and container checks to pass.
A maintainer must approve the [Apple signing job](APPLE-SIGNING.md).
Both Mac archives and their separately signed disk images must pass
notarization and verification before publication.
The publishing workflow requires eight Linux daemon packages, four architecture-independent
GUI packages, two Windows ZIPs, two service setup EXEs, two desktop setup EXEs,
two matching desktop-runtime source ZIPs, two macOS archives and two DMGs,
all covered by `SHA256SUMS`. See the
[packaging guide](../packaging/README-packaging.md) for installation, local
builds, and manual release recovery.
