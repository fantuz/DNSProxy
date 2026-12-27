# DNSProxy — DNS over HTTPS (DoH)

<!-- project-badges:start -->
<p align="center">
  <a href="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-modern.yml"><img src="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-modern.yml/badge.svg?branch=master" alt="Tests and packages" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/actions/workflows/codeql.yml"><img src="https://github.com/fantuz/DNSProxy/actions/workflows/codeql.yml/badge.svg?branch=master" alt="CodeQL" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/releases/latest"><img src="https://img.shields.io/github/v/release/fantuz/DNSProxy?filter=v*-modern&amp;sort=date&amp;label=release" alt="Latest stable modern release" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/releases"><img src="https://img.shields.io/github/downloads/fantuz/DNSProxy/total?label=downloads" alt="Downloads" height="20"></a>
  <br>
  <a href="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-linux-gui-poc.yml?query=branch%3Amaster"><img src="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-linux-gui-poc.yml/badge.svg?branch=master" alt="Linux desktop monitor on master" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-modern-windows.yml?query=branch%3Amaster"><img src="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-modern-windows.yml/badge.svg?branch=master" alt="Weekly native Windows build" height="20"></a>
  <br>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/fantuz/DNSProxy" alt="MIT license" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/stargazers"><img src="https://img.shields.io/github/stars/fantuz/DNSProxy?style=flat" alt="GitHub stars" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/issues"><img src="https://img.shields.io/github/issues/fantuz/DNSProxy" alt="Open issues" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/commits/master"><img src="https://img.shields.io/github/last-commit/fantuz/DNSProxy/master" alt="Last commit on master" height="20"></a>
  <br>
  <a href="packaging/README-packaging.md#packages-and-architectures"><img src="https://img.shields.io/badge/platforms-Linux%20%7C%20macOS%20%7C%20Windows-507269" alt="Platforms: Linux, macOS and Windows" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/pkgs/container/dnsproxy"><img src="https://img.shields.io/badge/container-GHCR-286090" alt="Container image on GitHub Container Registry" height="20"></a>
  <a href="dnsp-modern.c"><img src="https://img.shields.io/badge/core-C11-00599c" alt="Shared resolver core: C11" height="20"></a>
  <a href="packaging/README-packaging.md#packages-and-architectures"><img src="https://img.shields.io/badge/Install-DEB%2FRPM%20%C2%B7%20amd64%2Farm64-2e7d32" alt="Install DEB or RPM packages for amd64 and arm64" height="20"></a>
  <br>
  <a href="#optional-upstream-http3"><img src="https://img.shields.io/badge/Upstream%20DoH-HTTP%2F2%20%2B%20optional%20HTTP%2F3-0072b8" alt="Upstream DoH with HTTP/2 and optional HTTP/3" height="20"></a>
  <a href="https://www.rfc-editor.org/rfc/rfc8484"><img src="https://img.shields.io/badge/DoH-RFC%208484-blue" alt="RFC 8484" height="20"></a>
  <a href="docs/benchmarks/linux-doh-2026-11-27/README.md"><img src="https://img.shields.io/badge/DoH_benchmark-results-326b4c" alt="DoH forwarder benchmark results" height="20"></a>
  <a href="SECURITY.md"><img src="https://img.shields.io/badge/security-private%20reporting-507269" alt="Security policy and private vulnerability reporting" height="20"></a>
  <br>
  <a href="docs/DESKTOP-GUI.md"><img src="https://img.shields.io/badge/desktop_monitor-Linux_%7C_Windows_%7C_macOS-365aa2?logo=gtk&amp;logoColor=white" alt="Optional GTK 4 desktop monitor for Linux, Windows and macOS" height="20"></a>
  <a href="docs/MACOS.md#install-with-homebrew"><img src="https://img.shields.io/badge/Homebrew-tap-FBB040?logo=homebrew" alt="Install with Homebrew" height="20"></a>
  <a href="#logs-and-prometheus-metrics"><img src="https://img.shields.io/badge/metrics-Prometheus-365aa2?logo=prometheus&amp;logoColor=white" alt="Prometheus metrics" height="20"></a>
  <a href="#ipv4-and-ipv6-listeners"><img src="https://img.shields.io/badge/listeners-IPv4_%2B_IPv6-507269" alt="IPv4 and IPv6 listeners" height="20"></a>
  <a href="docs/UPSTREAM_FAILOVER.md"><img src="https://img.shields.io/badge/failover-optional_backup_resolver-507269" alt="Optional failover to a backup DoH resolver" height="20"></a>
  <br>
  <a href="https://www.rfc-editor.org/rfc/rfc8467"><img src="https://img.shields.io/badge/query_padding-RFC_8467-blue" alt="Optional query padding: RFC 8467" height="20"></a>
  <a href="#client-subnet-and-cookies"><img src="https://img.shields.io/badge/client_subnet-removed_by_default-blue" alt="EDNS Client Subnet (RFC 7871) is removed from unsigned queries by default" height="20"></a>
  <a href="https://www.rfc-editor.org/rfc/rfc8767"><img src="https://img.shields.io/badge/serve_stale-RFC_8767-blue" alt="Optional stale answers: RFC 8767" height="20"></a>
  <a href="docs/TCP_SESSIONS.md"><img src="https://img.shields.io/badge/TCP_pipelining-RFC_7766-blue" alt="DNS over TCP sessions with pipelining: RFC 7766" height="20"></a>
  <a href=".github/workflows/dnsp-modern-fuzz.yml"><img src="https://img.shields.io/badge/parsers-fuzzed-507269" alt="libFuzzer runs on the DNS and HTTP cache parsers" height="20"></a>
  <br>
  <a href="https://fantuz.github.io/DNSProxy/"><img src="https://img.shields.io/website?url=https%3A%2F%2Ffantuz.github.io%2FDNSProxy%2F&amp;label=website&amp;logo=github&amp;logoColor=white" alt="Project website" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/forks"><img src="https://img.shields.io/github/forks/fantuz/DNSProxy?style=flat" alt="Forks" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/graphs/commit-activity"><img src="https://img.shields.io/github/commit-activity/m/fantuz/DNSProxy" alt="Commit activity" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/pulls"><img src="https://img.shields.io/github/issues-pr/fantuz/DNSProxy" alt="Open pull requests" height="20"></a>
  <a href="https://github.com/fantuz/DNSProxy/discussions"><img src="https://img.shields.io/badge/discussions-community-507269" alt="Community discussions" height="20"></a>
  <a href=".github/dependabot.yml"><img src="https://img.shields.io/badge/Dependabot-weekly-025E8C?logo=dependabot&amp;logoColor=white" alt="Weekly Dependabot updates" height="20"></a>
</p>
<!-- project-badges:end -->

DNSProxy bridges conventional **DNS clients (UDP/TCP)** to upstream
**DNS-over-HTTPS (DoH)** resolvers. The `dnsp-modern` forwarder
uses RFC 8484 `application/dns-message` POST requests, libcurl's event-driven
multi interface, TLS verification, and opportunistic HTTP/2 multiplexing.

<p align="center">
  <a href="https://github.com/fantuz/DNSProxy/releases/latest#downloads"><img src="https://img.shields.io/badge/Download%20for%20Windows-AMD64%20%2F%20ARM64%20setup%20%2B%20ZIPs-0078D4?style=for-the-badge" alt="Download for Windows — AMD64 or ARM64 setup installer and portable ZIP" height="28"></a>
</p>

<p align="center">
  <a href="https://github.com/fantuz/DNSProxy/releases/latest#downloads"><img src="https://img.shields.io/badge/Download%20for%20macOS-Apple%20Silicon%20ARM64-222222?style=for-the-badge" alt="Download for macOS — Apple Silicon ARM64" height="28"></a>
</p>

<p align="center">
  <a href="https://github.com/fantuz/DNSProxy/releases/latest#downloads"><img src="https://img.shields.io/badge/Download%20for%20macOS-Intel%20x86--64-555555?style=for-the-badge" alt="Download for macOS — Intel x86-64" height="28"></a>
</p>

<p align="center">
  <a href="docs/MACOS.md#download-and-start">Verify the Mac download</a> ·
  <a href="docs/MACOS.md#download-approval-and-signing">Check the Mac signature and ticket</a> ·
  <a href="https://support.apple.com/en-us/102445">Full Apple guide</a>
</p>

<p align="center">
  <a href="https://github.com/fantuz/DNSProxy/releases/latest#downloads"><img src="https://img.shields.io/badge/Download%20for%20Linux-DEB%20%2F%20RPM-2e7d32?style=for-the-badge" alt="Download for Linux — DEB and RPM packages" height="28"></a>
</p>

The optional [desktop interface](docs/DESKTOP-GUI.md) displays startup settings,
query activity, latency and daemon statistics on Linux, Windows and macOS.
It includes grouped settings, diagnostics and controls for a resolver started
by the interface. Monitoring an existing service is read-only. Linux packages,
bundled Windows desktop installers and a native Mac app provide
the platform-specific distribution formats.

Release 4.16.0 contains 22 downloadable packages and source bundles plus
`SHA256SUMS`. These include Linux daemon/GUI packages, Windows portable ZIPs,
resolver/service and bundled desktop setup EXEs, matching desktop-runtime source
ZIPs, and one universal macOS disk image and archive with the SwiftUI monitor.
Each build records its source revision in
addition to the version number. See the [latest release and downloads](https://github.com/fantuz/DNSProxy/releases/latest#downloads).

[Windows setup guide](docs/WINDOWS.md)
· [macOS setup guide](docs/MACOS.md)
· [Linux installation guide](packaging/README-packaging.md)
· [Debian 13 slim container guide](docs/CONTAINERS.md)

A [Debian 13 slim OCI image](docs/CONTAINERS.md) packages the same C resolver
for Linux AMD64 and ARM64. It runs without root privileges inside the container,
supports read-only operation and publishes both UDP and TCP DNS ports. The guide
covers Docker/Podman, Compose, blocklists, health checks and release images on GHCR.

On the release page, choose **Portable ZIP** in the Windows row. Extract the
entire archive and double-click **Start-DNSProxy.cmd**. Keep `dnsp-modern.exe`,
its DLLs and the certificate bundle together. The native Windows build uses the
same C resolver as Linux; the setup guide covers service installation,
Administrator options, DNS adapter configuration and rollback.
The [standard setup EXE](docs/WINDOWS.md#standard-setup-installer) adds Windows Apps
and Start Menu entries, with optional configurable Windows service registration.
The Windows guide distinguishes resolver/service setup, bundled desktop setup,
portable ZIPs and CI artifacts.

On **macOS 15 or later**, one universal download runs natively on
**Apple Silicon** and **Intel** Macs. [Verify it against `SHA256SUMS`](docs/MACOS.md#download-and-start).
From [4.16.0](docs/releases/4.16.0.md), both formats include the same
[native SwiftUI monitor](docs/MACOS-GUI.md). Filtering, failover, charts
and diagnostics all work without Homebrew, GTK, Python or Rosetta. The app
keeps your resolver settings between launches and can stay in the menu bar
with the resolver running after its window closes. It follows your Mac's
language in [ten languages](docs/MACOS-GUI.md#languages).

- **DMG** — Open the disk image, drag **DNSProxy.app** to **Applications**
  and eject the image. Open the app to start its bundled resolver on port
  **5300** or monitor an existing resolver.
- **TAR.GZ** — Extract the full archive into its own folder for the app,
  standalone resolver, service helper and launchers. **Start-DNSProxy.command**
  starts the console resolver on port **5053**.

Starting with [4.15.1](docs/releases/4.15.1.md), the release app, resolver and
service helper are signed with Developer ID and submitted together for Apple
notarization. The app carries a stapled ticket. From 4.16.0 the DMG also
has its own signature and stapled ticket. See the [Mac guide](docs/MACOS.md#download-approval-and-signing)
for verification, earlier releases and local builds.

To [build with Homebrew](docs/MACOS.md#install-with-homebrew), run
`brew tap fantuz/dnsproxy https://github.com/fantuz/DNSProxy` and
`brew install fantuz/dnsproxy/dnsp-modern`. The tap may lag behind the latest download while a new formula pin is tested. [Check the version Homebrew offers](docs/MACOS.md#install-with-homebrew).

This project grew out of DNS transport and privacy experiments dating to roughly
2009–2010 and work surrounding [RFC 8484](https://www.rfc-editor.org/rfc/rfc8484).
Historical project notes, experiments, and original CLI examples are preserved
in [docs/README-legacy.md](docs/README-legacy.md).

The upstream resolver handles recursion and DNSSEC validation. DNS privacy
also depends on how clients route their DNS traffic and which upstream they use.

## Performance against other DoH forwarders

The [Linux HTTP/2 comparison](docs/benchmarks/linux-doh-2026-11-27/README.md)
measures DNSProxy 4.11.1, AdGuard dnsproxy v0.86.0 and dnscrypt-proxy 2.1.21
with 1, 8 and 32 concurrent UDP clients. It includes throughput, tail latency,
CPU and resident memory, raw measurements and a command to repeat the test.
At 32 clients, median throughput was 2,752, 3,049 and 2,772 queries/s
respectively. DNSProxy used 10.9 MiB resident memory at that load. This run dates from
2026-11-27; later DNSProxy releases (4.12.0 onward) and AdGuard dnsproxy v0.87.x have not
been re-measured, so treat the figures as a snapshot of the versions named above.

With one uncached query outstanding, DNSProxy had the highest median throughput
(520 queries/s) and a p95 of 2.39 ms. A single PC can issue several lookups at
once. Choose the row that matches your outstanding queries, and account for cache
hits and upstream network time when comparing with your desktop. With 16 names
already cached and 32 clients, DNSProxy served 123,410 queries/s at 0.68 ms p99.
No timed warm queries reached the upstream. [Warm-cache comparison](docs/benchmarks/linux-doh-2026-11-27/README.md#warm-cache-comparison)

A separate Ubuntu run includes the built-in `systemd-resolved` stub and its
plain UDP upstream. At 32 clients DNSProxy and the OS stub served 107,748 and
31,296 cached queries/s. On misses the same paths reached 2,681 over DoH and
10,439 over UDP. Direct UDP reached 19,362 queries/s.
[Five-path comparison and raw data](docs/benchmarks/linux-doh-2026-11-27/README.md#linux-system-resolver-and-direct-upstream)

## Rust feasibility port

A separate Rust implementation evaluates feasibility, protocol compatibility
and performance. The code and port checklist are maintained on the
[Rust feasibility branch](https://github.com/fantuz/DNSProxy/tree/poc/rust-poc).
The recorded evaluation includes C integration fixtures on Linux amd64 and
arm64, HTTP/2 and HTTP/3 fixtures, and 24,226 DNS wire comparison cases. These
results apply to the revisions identified in the evaluation records.

The [Linux performance comparison](docs/benchmarks/rust-poc-2026-11-12/README.md)
includes the method, latency, CPU/memory measurements and raw results. Below
are median queries per second from three short loopback runs with a local TLS
DoH upstream, a 1 ms upstream delay, UDP clients and the answer cache disabled.

| Upstream | Concurrent clients | C QPS | Rust QPS |
| --- | ---: | ---: | ---: |
| HTTP/2 | 1 | 683 | 693 |
| HTTP/2 | 8 | 2,755 | 2,871 |
| HTTP/2 | 32 | 4,285 | 4,412 |
| HTTP/3 | 1 | 659 | 673 |
| HTTP/3 | 8 | 3,570 | 3,450 |
| HTTP/3 | 32 | 3,451 | 3,387 |

A separate [C/Rust/Go application baseline](docs/benchmarks/linux-c-rust-go-2026-11-12/README.md)
covers UDP and persistent TCP, larger replies and one CPU per proxy, using
AdGuard dnsproxy as the Go reference.

**C is the maintained release implementation.** The reported measurements show
similar performance and slightly higher Rust memory use; they do not establish
a consistent performance advantage or predict Internet throughput. Release
packaging, service integration and protocol maintenance use the C implementation.
The Rust implementation provides a separate ownership and memory-management
model; both implementations depend on native libcurl for HTTP/TLS/QUIC.

## Supported executable

`make` builds `dnsp-modern`, the executable shipped in DNSProxy releases.
The [legacy guide](docs/README-legacy.md) links to the retired `dnsp-h2`
source and preserves the original CLI examples.

`dnsp-modern` supports **persistent DNS-over-TCP client sessions**, ordered
sequential/pipelined messages, and an adjustable `--tcp-idle-ms` timeout. See
[the TCP session documentation](docs/TCP_SESSIONS.md) for behavior, limits,
metrics and tests.

## Build, test and run

On Ubuntu or Debian:

```bash
sudo apt-get update
sudo apt-get install -y build-essential pkg-config libcurl4-openssl-dev python3 dnsutils
make
make modern-check
```

Tests probe IPv6 loopback over UDP and TCP at runtime. If IPv6 is disabled
(for example with `ipv6.disable=1`), IPv4 tests still run and IPv6-only cases
report a skip. The compiled resolver retains IPv6 support for deployment on
other hosts; requesting an unavailable listener with `-l ::1` remains an error.
To require IPv6 coverage, as CI does, run:

```sh
DNSP_REQUIRE_IPV6=1 make modern-check
```

CI also tests IPv4-only operation in an isolated Linux network namespace and
checks that requiring IPv6 there fails with a clear diagnostic.

With Clang and its sanitizer runtime installed, `make modern-fuzz` runs the
DNS wire and HTTP cache parser fuzzer for 30 seconds. Set `FUZZ_SECONDS` for
longer runs.

Run as an unprivileged process; UDP and TCP DNS both listen on port 5300:

```bash
./dnsp-modern -l 127.0.0.1 -p 5300 \
  -s https://cloudflare-dns.com/dns-query -m 9153
```

Do not replace your system resolver or bind port 53 until the proxy is tested.
DNS UDP/TCP listeners accept IPv4 or IPv6 addresses; repeat `-l` to enable both. Metrics always
bind **127.0.0.1** regardless of `-l`.

### Quick tests

See [deployment checks](docs/OPERATIONS.md) for protocol troubleshooting and
the coverage of each test suite.

With the proxy running, open a second terminal. Check a UDP query, a TCP query,
and an EDNS query that requests DNSSEC records.

```sh
dig @127.0.0.1 -p 5300 example.com A
dig @127.0.0.1 -p 5300 +tcp example.com AAAA
dig @127.0.0.1 -p 5300 +dnssec +bufsize=1232 example.com DNSKEY
```

**Compare the proxy with direct DoH.** Install `dnsperf` with DoH support
(`sudo apt install dnsperf` on Debian 13). The same queries go through the
local UDP listener and directly to the Cloudflare DoH upstream, at up to 20
queries per second for five seconds per run.

```sh
queries=$(mktemp)
printf '%s\n' 'example.com A' 'example.net AAAA' 'example.org MX' > "$queries"

dnsperf -m udp -s 127.0.0.1 -p 5300 -d "$queries" -l 5 -Q 20 -q 10
dnsperf -m doh -s 1.1.1.1 -p 443 -d "$queries" -l 5 -Q 20 -q 10 \
  -O doh-uri=https://cloudflare-dns.com/dns-query -O doh-method=POST

rm -f "$queries"
```

Compare completed and lost queries, response codes, and average latency.
These runs compare two end-to-end paths with different client transports and
connection setup. The rate cap makes this a smoke test. For a Google baseline,
point the proxy upstream at `https://dns.google/dns-query` and use that URI and
`-s 8.8.8.8` in the direct `dnsperf` command.

**Query a DoH URL with `curl`.** An RFC 8484 GET puts the base64url-encoded DNS
wire query in `?dns=`. This example asks Cloudflare for `example.com A`, prints
the HTTP response headers, and saves the binary answer to `doh-answer.bin`.
Google's separate JSON endpoint returns a readable answer for the same query.

```sh
curl -fsS -D - -o doh-answer.bin -H 'Accept: application/dns-message' \
  'https://cloudflare-dns.com/dns-query?dns=AAABAAABAAAAAAAAB2V4YW1wbGUDY29tAAABAAE'

curl -fsS 'https://dns.google/resolve?name=example.com&type=A'
```

Both HTTPS requests go directly to the upstream providers. To see what the
local proxy handled, run `curl -fsS http://127.0.0.1:9153/metrics` if it was
started with `-m 9153`.

### `dnsp-modern` options

Run `./dnsp-modern --help` for the options available in your build.

| Flag | Meaning | Default |
| --- | --- | --- |
| `-l IP` | DNS UDP/TCP bind address (repeatable) | `127.0.0.1` |
| `-p PORT` | DNS listener port, 1–65535 | `5300` |
| `-s URL` | Upstream DoH endpoint | `https://cloudflare-dns.com/dns-query` |
| `--backup-upstream URL` | Backup DoH endpoint for eligible transport failures | Disabled |
| `--failover-primary-share PCT` | Primary share of the available deadline, 1–99; requires a backup | `50` |
| `--upstream-hedge-ms MS` | Start an eligible parallel backup after this delay (0–60000); requires a backup and a delay below the total timeout | `0` (disabled) |
| `--backup-bootstrap-address IP[,IP…]` | Up to eight numeric addresses for the backup HTTPS hostname | Resolve the hostname normally |
| `-m PORT` | Loopback-only metrics port, 1–65535 and different from `-p` | Disabled for manual runs. The packaged service uses `9153`. |
| `--bootstrap-address IP[,IP…]` | Up to eight IPv4 or unbracketed IPv6 addresses for an HTTPS upstream hostname | Resolve the hostname normally |
| `--doh-zero-id` | Use transaction ID 0 for eligible upstream HTTPS queries and restore the client ID locally | Disabled |
| `--edns-padding` | Pad eligible upstream HTTPS DNS queries to a multiple of 128 bytes | Disabled |
| `--forward-ecs` | Keep client EDNS Client Subnet options in upstream queries; DNS Cookies are always removed | ECS and cookies removed |
| `--ca-file PEM` | CA certificate bundle for upstream TLS verification | libcurl's default CA bundle |
| `--upstream-http MODE` | `auto` for HTTP/2 with HTTP/1.1 fallback, or `prefer-h3` for HTTP/3 with TCP fallback | `auto` |
| `--max-host-connections N` | Maximum upstream connections per host, 1–16 | `8` |
| `--allow-client CIDR` | Serve only clients in this network; repeat up to 64 times. `ADDRESS` alone means one host. Loopback is not implicitly included | all clients |
| `--max-inflight-per-source N` | Request slots one IPv4 address or IPv6 /64 may hold at once, 1–128 | `96` |
| `--tcp-max-per-source N` | Maximum concurrent DNS/TCP connections per IPv4 address or IPv6 /64, 1–128 | `32` |
| `--tcp-idle-ms MS` | How long a TCP session can wait idle for its next query, 100–600000 ms | `15000` |
| `--tcp-io-ms MS` | Separate deadlines to read a TCP request frame and write a response frame, 100–600000 ms | `15000` |
| `--doh-connect-ms MS` | Deadline for the upstream connection phase, 100–60000 ms | `1500` |
| `--doh-timeout-ms MS` | Total deadline for an upstream request, 100–60000 ms | `3000` |
| `--cache-entries N` | In-memory DNS answer cache slots, 0–1024 | `0` (disabled) |
| `--serve-stale SECONDS` | Serve an expired cache entry for up to this long after expiry, but only when the upstream fails, 0–259200; requires `--cache-entries` | `0` (never) |
| `--blocklist FILE` / `--allowlist FILE` | Repeatable domain/hosts policy files; allow rules override denies for the same name | Filtering disabled |
| `--block-response MODE` | `refused`, `nxdomain`, `nodata` or `null` | `refused` |
| `--blocklist-reload-ms MS` | Background file checks, 100–86400000 ms; 0 disables automatic checks | `5000` |
| `--check-blocklists` | Validate configured policy files and exit without listeners | |
| `--udp-reply-max BYTES` | Maximum UDP reply size with EDNS, 512–4096 | `1232` |
| `-V`, `--version` | Print DNSProxy and libcurl versions, the TLS backend, and HTTP capabilities | |
| `-h`, `--help` | Print options and exit | |

Unknown options or invalid numeric options exit with status 2. Remote upstreams
must use HTTPS. Plaintext HTTP is limited to the `127.0.0.1` testing endpoint
and bypasses proxy environment settings. HTTPS upstreams use TLS certificate
and hostname verification, and redirects are disabled.

If the host uses DNSProxy as its system resolver, configure an upstream IP to
bootstrap the HTTPS connection without consulting the system resolver:

```sh
./dnsp-modern -s https://cloudflare-dns.com/dns-query --bootstrap-address 1.1.1.1
```

`--bootstrap-address` accepts one to eight comma-separated numeric IPv4 or
unbracketed IPv6 addresses for an HTTPS upstream hostname. Use only addresses
for the same provider hostname. libcurl can try another supplied address
within the existing connection deadline. The pin bypasses proxy environment
settings and system DNS; TLS and HTTP still use the URL hostname. This is not a
periodic re-bootstrap: update the list if the provider changes addresses.

A non-loopback DNS listener logs a startup warning. It still accepts clients
allowed by the host network, so restrict UDP and TCP access with your firewall
and don't expose the listener directly to the internet. The warning does not
enforce an ACL or an upstream request limit per client.

#### Optional upstream HTTP/3

```sh
./dnsp-modern --upstream-http=prefer-h3 -s https://cloudflare-dns.com/dns-query -m 9153
dig @127.0.0.1 -p 5300 example.com A
curl -fsS http://127.0.0.1:9153/metrics | grep dnsp_upstream_http_responses_total
```

`prefer-h3` requires an HTTPS upstream and a linked libcurl 7.88.0 or newer
with HTTP/3 support.
Debian 13 supplies a compatible libcurl. An unsupported explicit preference
exits at startup with status 2. When QUIC connection setup fails or is slow,
libcurl can negotiate HTTP/2 or HTTP/1.1 over TCP within the same upstream
deadlines. A fallback connection can be reused for subsequent queries.
libcurl uses TCP when a forward proxy is in use. Direct QUIC requires UDP
reachability to the upstream HTTPS port, usually 443.

Startup and `SIGUSR1` reports show the requested `http_preference`.
`dnsp_upstream_http_responses_total{version="3"}` counts negotiated HTTP/3
responses. [libcurl HTTP version selection](https://curl.se/libcurl/c/CURLOPT_HTTP_VERSION.html)

The upstream connection deadline covers name resolution and handshakes for a
new connection. The total deadline includes time queued by libcurl. Set
`--doh-connect-ms` no higher than `--doh-timeout-ms`. This example allows a
slower connection and more time for the reply.

```sh
./dnsp-modern --doh-connect-ms 2500 --doh-timeout-ms 5000
```

With a backup configured, eligible queries reserve half of the available
deadline for retry by default. Use `--failover-primary-share` to change the split. Optional `--upstream-hedge-ms 150` starts a delayed parallel
backup for a slow primary; the first validated DNS reply wins and cancels the
other attempt. Both attempts share the original deadline. TLS authentication
of the primary completes before a parallel backup starts. This can disclose
more queries to the backup; use resolvers with equivalent DNS views and policies. See [upstream failover](docs/UPSTREAM_FAILOVER.md) for
eligible requests, failure policy, and per-endpoint metrics.

Check the active deadlines in the [on-demand status report](#on-demand-status-report).
For systemd overrides, see the [packaging guide](packaging/README-packaging.md).

The bundled [HTTP/2 benchmark](bench/README.md) measures concurrent streams,
QPS, latency percentiles, CPU and RSS on local test servers.

## Architecture and protocol scope

With `--edns-padding`, the proxy appends zero-filled EDNS Padding to unsigned
queries with a final EDNS(0) OPT record. Queries that already carry Padding,
use message signatures, lack a suitable OPT record, or would exceed the DNS
message limit pass through as sent. The proxy removes response padding from an
unsigned final EDNS(0) OPT when it added the request padding itself.
[RFC 8467](https://www.rfc-editor.org/rfc/rfc8467.html#section-4.1)

Padding does not anonymize a query, and its default setting remains off.

### Client subnet and cookies

An EDNS Client Subnet option ([RFC 7871](https://www.rfc-editor.org/rfc/rfc7871.html))
tells the upstream operator which network the client is on, and a DNS Cookie
([RFC 7873](https://www.rfc-editor.org/rfc/rfc7873.html)) is a stable identifier that
repeats across queries. A DoH upstream is authenticated by TLS, so neither helps
resolution. By default the proxy removes both from every unsigned query whose final
record is an EDNS(0) OPT, before the cache, coalescing, failover and padding rules
see it, and counts them in `dnsp_edns_options_stripped_total`. Other options pass
through unchanged.

Use `--forward-ecs` to keep client subnet options, for example when a trusted
upstream should choose a nearby CDN node for your clients. Cookies are still removed.
A query that keeps an ECS option is not cached, because its answer can depend on the
subnet. A query with a signature (TSIG or SIG(0)) or with records after the OPT is
forwarded as sent, since rewriting it would break the signature or the layout the
parser verified.

Because the options are gone, a query that carried only a cookie or a subnet option
is cached and replayed to a backup like any plain query. DNSProxy still does not
replay a query that carries any other option to a backup.

The optional HTTPS-only `--doh-zero-id` follows the
[RFC 8484 transaction ID recommendation](https://www.rfc-editor.org/rfc/rfc8484.html#section-4.1)
for unsigned, single-question IN queries with no additional records other
than an empty OPT. The client gets its original ID back. Signed queries and
option-bearing queries are not rewritten. DoH still uses POST, not GET.

```mermaid
flowchart LR
    Client["DNS client"] -->|"UDP or TCP"| Request["Validate DNS query"]
    Request --> Loop["poll event loop and libcurl"]
    Loop <-->|"DoH over TLS"| Upstream["Upstream resolver"]
    Loop --> Reply["Validate reply and apply UDP size limit"]
    Reply -->|"UDP or TCP"| Client
```

- Binary DNS wire packets arrive over UDP or framed DNS-over-TCP.
- DoH requests use a persistent libcurl multi manager; libcurl socket and timer
  callbacks are integrated into the main `poll()` event loop.
- The default HTTPS preference is HTTP/2 with HTTP/1.1 fallback. Operators can
  opt in to HTTP/3 where the linked libcurl and upstream support it. The HTTP
  version counters report the protocol used for each response.
- Outstanding upstream requests, TCP client slots, and response sizes are
  bounded; upstream requests have connection and overall timeouts.
- Incoming DNS packets and upstream HTTP status, `Content-Type`, transaction ID,
  question and DNS record boundaries are validated before replies are sent.
- The IPv4 UDP listener accepts up to 65,507 bytes per datagram. TCP and the
  DoH wire body accept DNS messages up to 65,535 bytes. DNS/TCP carries a
  two-byte length prefix outside that limit. Name compression pointer walks
  are bounded across each message. Compressed names cannot read the TTL bytes
  the proxy may age. The UDP receive loop yields after 32 datagrams or after
  reaching 64 KiB of wire data, whichever comes first.
- On an IPv4 wildcard bind, Linux packet information preserves the local
  address for UDP replies, including cache hits and coalesced replies.
- UDP replies are limited to 512 bytes without EDNS. With EDNS, the client's
  advertised size is clamped between 512 and `--udp-reply-max` (default 1232).
  Larger replies use `TC=1` for TCP
  retry. The input and reply limits are independent.
- DoH transports arbitrary QTYPEs and QCLASSes in standard DNS QUERY messages.
  Unknown record types and well-framed EDNS options are relayed as opaque
  data. The upstream resolver determines the actual answer and supported EDNS
  versions. DNSSEC records and flags pass through. The proxy keeps the original
  DNS transaction ID and supports questionless exchanges such as DNS Cookie
  negotiation when the upstream implements them.
- Query format errors receive `FORMERR` when the DNS header is available.
  AXFR, IXFR and unsupported opcodes receive `NOTIMP`. This service forwards
  single DNS exchanges. The upstream handles DNSSEC validation.
- A persistent TCP session accepts pipelined queries, runs up to four of them
  in parallel and writes each reply as it completes, so replies can arrive out
  of request order ([RFC 7766](https://www.rfc-editor.org/rfc/rfc7766#section-6.2.1.1));
  clients match them by ID. A query that reuses the ID of one still outstanding
  waits for it, so such clients stay in order. DNS/TCP has 128
  connection slots. Set `--tcp-max-per-source` for clients sharing an IPv4 address
  or IPv6 /64.
  With 96 or more open connections, the idle timeout is capped at 3 seconds.
  Partial frame reads and response writes keep their separate I/O deadlines.

The client-to-proxy DNS leg is not encrypted merely because the upstream DoH
connection is encrypted. Do not bind the proxy to an untrusted interface.

DNSProxy reduces record TTLs in unsigned replies by the greater of the age
implied by the HTTP `Date` and the HTTP `Age` plus upstream transfer time.
This applies from the first reply, even with the answer cache disabled.
TTL adjustments use whole elapsed seconds and preserve EDNS OPT fields.

### Client access and fairness

By default the proxy answers every client that can reach a listener. To limit
that, repeat `--allow-client` once per network, for example
`--allow-client 192.168.1.0/24 --allow-client 2001:db8:10::/48 --allow-client 127.0.0.1`.
Once any network is listed, everything else is refused: UDP datagrams are dropped
without a reply, so an exposed instance does not confirm itself to scanners or
answer spoofed sources, and TCP connections are closed right after `accept`.
Loopback is not added implicitly, so list `127.0.0.0/8` and `::1` if local tools
or a container health check query the proxy. IPv4 and IPv6 networks are matched
independently, bits after the prefix in an argument are ignored, and an
IPv4-mapped IPv6 peer is judged as IPv4. The list applies to the DNS listeners,
not to the loopback-only metrics port. The startup warning for a listener beyond
loopback (`event=dns_exposure`) now includes `allow_clients=N`, the number of listed
networks. `dnsp_client_denied_total{transport}`
counts refusals and `dnsp_client_acl_networks` shows how many networks are active.

Independently of the list, one IPv4 address or IPv6 /64 may hold at most 96 of the
128 shared request slots (`--max-inflight-per-source`; parallel backup attempts
count), so a noisy or looping client cannot starve the others. Cache hits,
blocked names and coalesced UDP queries use no slot. Past its share, a query is
answered `SERVFAIL` at once and counted in
`dnsp_queries_source_limited_total{transport}`; a completely full pool is still
reported as `dnsp_overload_total`. Raise the limit for many clients behind one NAT
address, or set it to 128 to disable the per-source share.

There is no per-client response-rate limiting. Keep the proxy on loopback or a
trusted network and use `--allow-client` or your firewall for anything wider.

## Optional domain filtering

Optional domain/hosts blocklists and allowlists are available with `--blocklist`
and `--allowlist`. Filtering covers UDP/TCP and all supported IN/ANY-class query types,
checks reachable aliases, and reloads lists in the background while keeping the
previous rules on failure. See [domain filtering and safe updates](docs/BLOCKLISTS.md)
for reply modes, DNSSEC behaviour, packaged-service setup and CI performance comparisons.

## Optional in-memory answer cache


```sh
./dnsp-modern --cache-entries 512 -m 9153
dig @127.0.0.1 -p 5300 +noedns example.com A
dig @127.0.0.1 -p 5300 +noedns example.com A
curl -fsS http://127.0.0.1:9153/metrics | grep '^dnsp_cache_'
```

The cache is disabled by default. It reuses complete positive IN A, AAAA,
SVCB and HTTPS answers, including CNAME chains, for matching UDP and TCP
queries. Entries are keyed on the question type, the lowercased name, the AD
flag and whether the query carries an OPT record. The transaction ID, the case
of the name and the EDNS UDP payload size do not split entries, and a hit
restores the caller's spelling of the name so 0x20 randomisation still validates.
An empty EDNS(0) OPT is eligible. EDNS options, DNSSEC DO/CD queries
and truncated replies use the upstream path.

For these four query types, the cache also accepts direct NXDOMAIN and NODATA
replies with a single IN SOA for the queried name or an enclosing zone. The
lower of the SOA TTL and MINIMUM determines the negative lifetime, subject to
HTTP freshness limits and the local retention cap. Reuse requires the same
question type. Referrals, negative replies with aliases, and negative replies without
a suitable SOA remain on the forwarding path.

Entries expire at the earliest answer TTL or upstream HTTP freshness limit,
with a local retention cap of one hour. Cache hits restore the caller's ID and
age each answer TTL, including the HTTP `Age` of the original DoH response.
Zero-TTL answers and HTTP responses with reuse restrictions such as `no-store`,
`no-cache`, or `private` skip storage. `Vary: Accept` is eligible because the
proxy always sends the same upstream `Accept` value. Other `Vary` values skip
storage. The cache accepts numeric
`max-age` and `s-maxage` and conservatively skips unfamiliar cache directives.
Expired entries are not served unless `--serve-stale` is set.
[RFC 8484 cache interaction](https://www.rfc-editor.org/rfc/rfc8484.html#section-5.1)

With `--serve-stale SECONDS` an expired entry stays usable for that long after
it expires ([RFC 8767](https://www.rfc-editor.org/rfc/rfc8767)). It is used only
when the upstream could not provide an answer: the proxy still asks the upstream
first, then the backup if one is configured, and answers from the expired entry
only if every attempt failed. The stale answer carries a TTL of 30 seconds so
resolvers ask again soon, never has the AD flag, and is counted in
`dnsp_cache_stale_answers_total`. Once the upstream recovers, the next query
fetches and stores a fresh answer. An expired entry is kept in preference to
older ones until its window ends. There is no background refresh or prefetch,
and a stale answer is subject to the same size limit as a cache hit.

Storage is allocated once, with at most 4 KiB of reply data per slot plus
metadata. Slots are grouped in pairs (2-way set-associative): a new entry
replaces an empty slot or one past its retention (expiry, or the end of the
`--serve-stale` window) in its pair, otherwise the least recently used one. Restarting
the process clears the cache. `dnsp_cache_lookups_total` and
`dnsp_cache_evictions_total` break hits, misses and evictions down by question
type; a steady eviction rate means `--cache-entries` is too small for the working
set. Hit and miss totals are also in the `SIGUSR1` status report. Misses count eligible queries that did not get a cached reply.

## Metrics and observability

### On-demand status report

Send `SIGUSR1` to a running `dnsp-modern` process built from this source. For a
manual run, use `kill -USR1 "$pid"` with the proxy's PID and read stderr. For a
systemd installation, run the following commands.

```sh
sudo systemctl kill --kill-who=main --signal=SIGUSR1 dnsp-modern
sudo journalctl -u dnsp-modern -n 20 --grep='event=stats'
```

The event loop logs one `event=stats` line with uptime, listener and timeout
settings, queries by transport, upstream outcomes, truncation, connection
reuse and current load. It works with metrics disabled. Signals sent in quick
succession may produce one report. The report omits the upstream URL, query
names and client addresses.

`queries_satisfied` counts complete upstream `NOERROR` and `NXDOMAIN` replies
written to the client socket, including valid negative answers. Truncation
and error replies are excluded. `upstream_ok` counts validated DNS messages
from the upstream, including valid DNS error responses. For UDP, a successful
socket write means the kernel accepted the datagram for sending. Counters are
cumulative since start.

### Logs and Prometheus metrics

The proxy writes startup and failure diagnostics to stderr. For a systemd
installation, read them with `journalctl -u dnsp-modern`. Warnings include an
event name, client transport, upstream role, and numeric libcurl, HTTP and
proxy CONNECT codes when available. Each warning category emits at most once
per upstream role every ten seconds. The next warning reports how many messages
it suppressed. Startup logs identify the build-time and runtime libcurl versions.
The log omits the upstream URL, DNS questions, payloads, and client addresses.

Matching in-flight UDP A and AAAA queries without EDNS can share one upstream
transfer. Each reply uses the caller's transaction ID, and repeated datagrams
with the same client endpoint, local destination and ID use one reply slot.
Each transfer can serve the original request plus eight waiters. They share the
original upstream deadline.
When the returned HTTP response forbids reuse, joined clients get separate
upstream attempts within their original time budgets.

When all upstream slots are in use, queries that need a new transfer receive
`SERVFAIL`.
`dnsp_overload_total` includes these replies and local request setup failures.

The packaged systemd unit enables HTTP metrics at
`http://127.0.0.1:9153/metrics`; manual runs enable metrics only with `-m`.
Useful Prometheus-compatible series:

| Metric | Meaning |
| --- | --- |
| `dnsp_queries_total{transport="udp"}` / `{transport="tcp"}` | Submitted queries by protocol |
| `dnsp_queries_satisfied_total` | Complete `NOERROR` and `NXDOMAIN` replies written to client sockets |
| `dnsp_queries_inflight` | Active upstream requests |
| `dnsp_tcp_connections_rejected_total{reason="source_limit"}` / `{reason="capacity"}` | DNS/TCP connections closed at admission due to the per-source limit or a full table |
| `dnsp_client_denied_total{transport="udp"}` / `{transport="tcp"}` | Datagrams dropped or connections closed because the client is outside `--allow-client` |
| `dnsp_queries_source_limited_total{transport="udp"}` / `{transport="tcp"}` | Queries answered `SERVFAIL` because their source already held `--max-inflight-per-source` request slots |
| `dnsp_cache_lookups_total{qtype="A"\|"AAAA"\|"SVCB"\|"HTTPS",result="hit"\|"miss"}` | Cache lookups of cacheable queries by question type; the hit ratio of one type is `hit / (hit + miss)` |
| `dnsp_cache_evictions_total{qtype=...}` | Entries that could still be served (live, or inside the `--serve-stale` window) replaced to make room for another question, by the evicted entry's type. Refreshing the same question or reusing an expired slot is not counted |
| `dnsp_cache_stale_answers_total`, `dnsp_cache_stale_window_seconds` | Expired cache entries served because the upstream failed, and the configured `--serve-stale` window |
| `dnsp_client_acl_networks`, `dnsp_queries_per_source_capacity` | Configured `--allow-client` networks (0 serves everyone) and the per-source slot limit |
| `dnsp_udp_queries_coalesced_total` | UDP datagrams that joined an active transfer, including retransmits |
| `dnsp_upstream_requests_total` | Submitted upstream DoH requests |
| `dnsp_upstream_success_total`, `dnsp_upstream_failures_total`, `dnsp_upstream_timeouts_total` | Completion and errors |
| `dnsp_invalid_queries_total`, `dnsp_invalid_responses_total`, `dnsp_overload_total` | Validation/capacity events |
| `dnsp_truncated_responses_total` | Truncated UDP answers |
| `dnsp_upstream_http_responses_total{version="1"}`, `{version="2"}`, `{version="3"}` | Responses by negotiated upstream HTTP version |
| `dnsp_upstream_new_connections_total`, `dnsp_upstream_reused_requests_total` | libcurl connection activity |
| `dnsp_upstream_easy_handles_reused_total` | Transfers that took a reset easy handle from the idle pool |
| `dnsp_upstream_duration_seconds_bucket`, `_sum`, `_count` | Bounded completed-attempt latency histogram; cancelled attempts excluded |
| `dnsp_client_duration_seconds_bucket`, `_sum`, `_count` | Complete client reply latency by `transport="udp"` or `"tcp"`, including cache and policy replies |
| `dnsp_build_info` | Running daemon/libcurl version and built HTTP/2/3 capabilities |
| `dnsp_edns_options_stripped_total{option="ecs"}`, `{option="cookie"}` | Client subnet and cookie options removed from queries before the upstream request |
| `dnsp_upstream_hedges_started_total`, `_suppressed_total`, `_cancelled_total` | Parallel backup launches, capacity/setup suppression and cancelled losing attempts |
| `dnsp_upstream_failovers_total{reason="timeout"}`, `{reason="connect"}`, `{reason="transport"}` | Queries retried on the backup after the primary failed: its share of the deadline ran out, it could not be resolved or connected to, or the connection broke or returned a partial or empty reply. HTTP error statuses and hedged parallel attempts are not counted here |
| `dnsp_upstream_hedge_wins_total{role="primary"}`, `{role="backup"}` | Validated replies that win a launched race |
| `dnsp_upstream_hedges_inflight` | Extra parallel attempts; `dnsp_queries_inflight` counts logical queries |
| `dnsp_upstream_phase_duration_seconds_bucket`, `_sum`, `_count` | Latency histogram of queue wait (libcurl 8.6+), new TLS handshake, and time from transfer-ready to first byte, selected by `phase` |
| `dnsp_curl_socket_callbacks_total`, `dnsp_curl_timer_callbacks_total` | Event-loop activity |

Metrics reset when the process restarts. They do not expose query names or
client addresses. The HTTP version and connection reuse counters **do not
measure simultaneous HTTP/2 streams**; use the bundled benchmark for
that measurement.

### Optional Linux desktop monitor

The Linux package provides the shared GTK 4 desktop interface. It displays live
`dnsp-modern` statistics and retains the last valid values during slow or failed
scrapes, with a **No fresh data** indication. The overview includes query-rate
and latency histories, sampled QPS/load peaks, lifetime latency maxima, upstream
HTTP/1/2/3 counters, cache and filtering statistics, and available process CPU,
memory and uptime measurements. The instance picker selects among readable
resolvers; service state is read separately from the service manager. The
window follows your language in [ten languages](docs/DESKTOP-GUI.md#languages).

Startup settings distinguish explicit arguments from defaults when the process
command line is readable. Grouped options configure a separate resolver owned
by the GUI; diagnostics show its bounded recent output. Existing services and
system DNS retain their independent configuration. The GUI runs as an ordinary
desktop user and reads the loopback metrics endpoint. The C resolver has no
dependency on the graphical interface.

![Linux GUI with real local CI query activity and separated panels](docs/images/linux-gui-poc-live-activity.png)

The Linux monitor above shows local DNS traffic during an automated test.
**Preferences → Appearance** switches between Dark, Light and System.
See the [Linux preview](docs/LINUX-GUI.md#preview) for the Light theme and
startup options. To try the monitor with synthetic data, run

```sh
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0
/usr/bin/python3 tools/linux-gui/dnsp-gui.py --demo
```

For live traffic, enable metrics when starting the resolver, for example:

```sh
./dnsp-modern -l 127.0.0.1 -p 5300 -m 9153
```

Then open the monitor in another terminal:

```sh
/usr/bin/python3 tools/linux-gui/dnsp-gui.py
```

It auto-detects a single readable resolver. Choose among multiple instances
in the window or use `--pid PID`. Use `--metrics-port 9153` for traffic-only monitoring when
process details are inaccessible. The packaged systemd service already enables
metrics on port `9153`.

**Pause** switches to on-demand sampling with **Refresh now**. Incoming-query
activity appears on the next sample. Closing the window leaves an externally
started daemon or service running; it stops a resolver started by that window.
Optional `dnsp-modern-gui` DEB (`all`) and RPM (`noarch`) packages add a desktop
launcher and `dnsp-gui` command. They work on Linux x86-64 and ARM64; install the
package for your distribution alongside the daemon. These packages are available
from v4.6.0 onward. GTK dependencies
belong only to the optional GUI package. See the [installation guide](packaging/README-packaging.md#optional-linux-desktop-package).
X11 is tested in GitHub CI on Linux x86-64 and ARM64; native Wayland operation is
outside the automated desktop qualification. See the [Linux GUI guide](docs/LINUX-GUI.md) for the startup-options
preview, counter definitions, polling limits and troubleshooting.

## Debian packaging and systemd

```bash
sudo apt-get install -y dpkg-dev
sh scripts/build-deb.sh
# The default version comes from VERSION.
sudo apt install "./dist/dnsp-modern_$(cat VERSION)_$(dpkg --print-architecture).deb"
```

A different version can be supplied for packaging:

```bash
VERSION=0.2.1 sh scripts/build-deb.sh
sudo apt install ./dist/dnsp-modern_0.2.1_$(dpkg --print-architecture).deb
```

The package installs `/usr/bin/dnsp-modern` and a systemd service, **disabled
and stopped** by default. It does not edit `/etc/resolv.conf` or take port 53.
The packaged service runs under a restricted dynamic user and forwards to the
Cloudflare DoH endpoint on `127.0.0.1:5300` with metrics on `127.0.0.1:9153`.

```bash
sudo systemctl enable --now dnsp-modern
systemctl status dnsp-modern
journalctl -u dnsp-modern -f
```

Change settings with `sudo systemctl edit dnsp-modern`, clearing `ExecStart=`
before supplying a replacement. See
[packaging/README-packaging.md](packaging/README-packaging.md) for details.

## Packages and releases

The [4.16.0 release notes](docs/releases/4.16.0.md) cover the native SwiftUI monitor and the Mac disk images.
The [4.15.1 release notes](docs/releases/4.15.1.md) cover Developer ID signing and notarization of the Mac app and tools.
The [4.15.0 release notes](docs/releases/4.15.0.md) cover the dark, light and system appearance, state pill and refreshed charts of the desktop monitor.
The [4.14.0 release notes](docs/releases/4.14.0.md) cover EDNS client-subnet and cookie stripping, a client allow-list with a per-source request-slot share, opt-in serve-stale, cache and failover metrics, and persistent desktop Start/Stop controls.
The [4.13.4 release notes](docs/releases/4.13.4.md) cover multiple HTTPS bootstrap addresses, in-flight UDP HTTPS/SVCB coalescing, and opt-in DoH transaction-ID normalization.
The [4.13.3 release notes](docs/releases/4.13.3.md) cover upstream timing and failover improvements.
The [4.13.2 release notes](docs/releases/4.13.2.md) cover safer Windows service upgrades.
The [4.13.1 release notes](docs/releases/4.13.1.md) cover macOS launch diagnostics,
signed app integrity, Homebrew installation and release pinning.
The [4.13.0 release notes](docs/releases/4.13.0.md) cover parallel DNS-over-TCP pipelining
with out-of-order replies and the canonical-key, two-way answer cache.
The [4.12.4 release notes](docs/releases/4.12.4.md) cover trusted blocklist validator
selection, subtree filtering for binary DNS labels and rejection of partial feeds.
The [4.12.3 release notes](docs/releases/4.12.3.md) cover CI checkout and release
staging hardening, safer test fixtures and reliable Windows ARM64 failover checks.
The [4.12.2 release notes](docs/releases/4.12.2.md) cover primary and backup
cache isolation, DNS reply freshness and interrupted blocklist downloads.
The [4.12.1 release notes](docs/releases/4.12.1.md) cover lower desktop CPU
use when polling resolver logs and how Windows builds refresh bundled libcurl.
The [4.12.0 release notes](docs/releases/4.12.0.md) cover the macOS Finder app,
warm-cache and OS resolver comparisons, and release asset verification.
The [4.11.1 release notes](docs/releases/4.11.1.md) cover the retirement of
`dnsp-h2.c` and the port allocation fix for loopback tests and benchmarks.
The [4.11.0 release notes](docs/releases/4.11.0.md) cover DNS outcome metrics,
HTTPS/SVCB and negative caching, desktop settings validation, Windows service
reconfiguration and measured Apple Silicon build times.
The [4.10.0 release notes](docs/releases/4.10.0.md) describe the shared desktop
interface, native Windows GUI installers and native Mac monitor.
See the [4.9.0 release notes](docs/releases/4.9.0.md) for faster desktop
sampling, timestamped charts, balanced information panels and CI build reuse.
The [4.8.0 release notes](docs/releases/4.8.0.md) cover stable desktop refresh,
statistics, monitoring preferences and resolver launch controls. The
[4.7.0 release notes](docs/releases/4.7.0.md) cover Debian 13 slim container
images, tested image publication and upgrade guidance. The
[4.6.0 release notes](docs/releases/4.6.0.md) describe desktop packages,
latency reporting and delayed parallel upstream requests.

GitHub Actions builds DEBs for Debian 13 and Ubuntu 22.04/24.04, and RPMs for
Rocky Linux 9. Each distribution has native x86-64 and ARM64 builds. Download
the matching package and `SHA256SUMS` from
[GitHub Releases](https://github.com/fantuz/DNSProxy/releases).
Windows builds offer native AMD64 and Windows 11 ARM64 portable ZIPs from
the same C resolver. Both architectures are available from v4.5.0 onward;
resolver/service and bundled desktop setup EXEs are available from v4.10.0 onward. See the
[Windows guide](docs/WINDOWS.md) for architecture selection, launch and DNS setup.

Merging a new `VERSION` into protected `master` starts a release build.
Publication requires the Linux package matrix, sanitizers, native Windows
and macOS tests, Windows desktop installer checks and container checks to pass.
A maintainer must approve the [Apple signing job](docs/APPLE-SIGNING.md).
Both Mac archives and their separately signed disk images must pass
notarization and verification before publication.
The publishing workflow requires eight Linux daemon packages, four architecture-independent
GUI packages, two Windows ZIPs, two service setup EXEs, two desktop setup EXEs,
two matching desktop-runtime source ZIPs, two macOS archives and two DMGs,
all covered by `SHA256SUMS`. See the
[packaging guide](packaging/README-packaging.md) for installation, local
builds, and manual release recovery.

## IPv4 and IPv6 listeners

The same C resolver supports native UDP/TCP listeners on Linux, macOS and Windows.
Repeat `-l` for up to eight numeric addresses, sharing one DNS port and cache:

```sh
./dnsp-modern -l 127.0.0.1 -l ::1 -p 5300 --bootstrap-address 1.1.1.1
```

Omitting `-l` preserves the IPv4 loopback default. IPv6 sockets explicitly use
`IPV6_V6ONLY=1`; use both addresses to serve both families. An explicitly
requested listener must bind successfully, otherwise startup closes all listeners
and fails. Wildcards (`0.0.0.0` / `::`) expose the selected family on all interfaces
and require appropriate network access controls. Link-local IPv6 addresses need
an interface scope, for example `fe80::1%eth0` or a numeric interface index.
UDP replies preserve the receiving local address and IPv6 interface scope.
Non-jumbo UDP input limits are 65,507 bytes on IPv4 and 65,527 bytes on IPv6.
TCP connection limits apply per IPv4 source address and per IPv6 /64. Link-local
IPv6 prefixes on different interfaces count separately. Metrics listen on
`127.0.0.1`. DNS records and upstream transports are independent of the listener
family.

## Desktop validation scope

Automated desktop tests cover X11 on Linux and native windows on Windows and
macOS. Native Wayland, mixed-DPI and multi-monitor operation require separate
qualification. Functional tests establish bounded sampling and history storage;
they do not establish a general GUI-overhead bound for every workload.

## Contributing

The [contributor guide](CONTRIBUTING.md) covers reporting issues, testing
changes and opening a PR. See the [C maintenance guide](docs/C_MAINTENANCE.md)
for resolver review checks, the [GitHub maintenance guide](docs/GITHUB-MAINTENANCE.md)
for repository and release controls, and the [security policy](SECURITY.md)
for private vulnerability reporting.

