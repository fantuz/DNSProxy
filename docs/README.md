# DNSProxy guides

Every guide, one line each. New to DNSProxy? Start with [Install](INSTALL.md), then [Options](OPTIONS.md). Back to the [project page](../README.md).

## Start here

- [Install DNSProxy](INSTALL.md): what a release contains, and the first steps for the container, Windows, macOS, Homebrew and the Debian package.
- [Native Windows builds](WINDOWS.md): setup installers, portable ZIPs, the Windows service, adapter DNS and how to undo each step.
- [Native macOS builds](MACOS.md): the universal download, Homebrew, the launchd service, system DNS, signing and notarization.
- [Linux packages](../packaging/README-packaging.md): DEB and RPM packages, the systemd service, resolver integration and how releases are made.
- [Container image](CONTAINERS.md): the Debian 13 slim image with Docker, Podman and Compose, health checks and published tags.
- [Release notes and process](RELEASES.md): what changed in each version and how a release is published.

## Run and tune

- [Options](OPTIONS.md): every flag with its default and limits, upstream HTTP/3, IPv4 and IPv6 listeners.
- [Upstream failover](UPSTREAM_FAILOVER.md): the backup resolver, sequential failover and delayed parallel requests.
- [Answer cache](CACHE.md): the in-memory cache, negative answers and stale answers during an upstream failure.
- [Domain filtering](BLOCKLISTS.md): blocklist and allowlist syntax, reply modes, reloading and downloading lists.
- [TCP sessions](TCP_SESSIONS.md): persistent DNS-over-TCP sessions, pipelining, timeouts and their metrics.
- [Metrics and observability](METRICS.md): the status report, logs, Prometheus metrics and the Linux desktop monitor.
- [Verify a deployment](OPERATIONS.md): check the listener, the upstream protocol, latency and capacity, and choose a test suite.

## Desktop interfaces

- [Desktop interface](DESKTOP-GUI.md): what the monitor shows on each platform, charts, appearance and languages.
- [Mac app](MACOS-GUI.md): the native SwiftUI monitor, saved settings, the menu bar and resolver options.
- [Linux desktop monitor](LINUX-GUI.md): the optional package, monitoring a real resolver and starting one from the window.
- [Screenshots on the project page](images/README.md): how each screenshot was made and what it shows.

## Design and evidence

- [Architecture and protocol scope](ARCHITECTURE.md): the request path, padding, client subnet and cookies, client access and fairness.
- [Performance](PERFORMANCE.md): comparisons with other DoH forwarders and the Rust feasibility port.
- [Benchmark records](benchmarks/): the method, measurements and environment of each recorded run.
- [Benchmark instructions](../bench/README.md): how to repeat a measurement or compare a resolver patch.

## Build and maintain

- [Build, test and run](BUILD.md): build from source, the test suites and quick manual checks.
- [Engineering agreement](development-practices.md): checks, evidence and handoff for every change.
- [C maintenance guide](C_MAINTENANCE.md): review checks for the resolver.
- [GitHub maintenance guide](GITHUB-MAINTENANCE.md): repository settings, branch rules and release controls.
- [Developer ID signing and notarization](APPLE-SIGNING.md): how a release signs and notarizes the Mac downloads.
- [CI dependency reuse and timing](CI-PERFORMANCE.md): caches, parallel tests and how to measure a change.
- [Contributor guide](../CONTRIBUTING.md) and [security policy](../SECURITY.md): reporting issues, sending changes and private vulnerability reports.
- [Legacy notes](README-legacy.md): the project's history, earlier experiments and the original command-line examples.
