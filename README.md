<p align="center">
  <img src="packaging/gui/dnsp-modern.svg" alt="" width="112">
</p>

<h1 align="center">DNSProxy</h1>

<p align="center">
  <b>DNS over HTTPS for every program on your computer or network.</b><br>
  A small C forwarder that answers ordinary UDP and TCP DNS queries and sends them to a DoH resolver over verified TLS, with a desktop monitor for Linux, Windows and macOS.
</p>

<p align="center">
  <a href="https://github.com/fantuz/DNSProxy/releases/latest#downloads">Download</a> ·
  <a href="docs/INSTALL.md">Install</a> ·
  <a href="docs/README.md">Guides</a> ·
  <a href="docs/OPTIONS.md">Options</a> ·
  <a href="docs/RELEASES.md">Release notes</a> ·
  <a href="https://fantuz.github.io/DNSProxy/">Website</a> ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

<p align="center">
  <a href="https://github.com/fantuz/DNSProxy/releases/latest#downloads"><img src="https://img.shields.io/badge/Download_for_Windows-Setup_%C2%B7_portable_ZIP-0078D4?style=for-the-badge" alt="Download for Windows: AMD64 or ARM64 setup installer and portable ZIP"></a>
  <a href="https://github.com/fantuz/DNSProxy/releases/latest#downloads"><img src="https://img.shields.io/badge/Download_for_macOS-universal_%C2%B7_notarized-222222?style=for-the-badge&amp;logo=apple" alt="Download for macOS 15 or later: one universal, notarized disk image or archive"></a>
  <a href="https://github.com/fantuz/DNSProxy/releases/latest#downloads"><img src="https://img.shields.io/badge/Download_for_Linux-DEB_%C2%B7_RPM_%C2%B7_container-2e7d32?style=for-the-badge&amp;logo=linux&amp;logoColor=white" alt="Download for Linux: DEB and RPM packages and a container image"></a>
</p>

<!-- project-badges:start -->
| What | State |
| --- | --- |
| **Checks** | <a href="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-modern.yml?query=branch%3Amaster"><img src="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-modern.yml/badge.svg?branch=master" alt="Tests and packages on master" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/actions/workflows/codeql.yml?query=branch%3Amaster"><img src="https://github.com/fantuz/DNSProxy/actions/workflows/codeql.yml/badge.svg?branch=master" alt="CodeQL analysis on master" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-linux-gui-poc.yml?query=branch%3Amaster"><img src="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-linux-gui-poc.yml/badge.svg?branch=master" alt="Linux desktop monitor on master" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-modern-windows.yml?query=branch%3Amaster"><img src="https://github.com/fantuz/DNSProxy/actions/workflows/dnsp-modern-windows.yml/badge.svg?branch=master" alt="Weekly native Windows build" height="20"></a> <a href=".github/workflows/dnsp-modern-fuzz.yml"><img src="https://img.shields.io/badge/parsers-fuzzed-507269" alt="libFuzzer runs on the DNS and HTTP cache parsers" height="20"></a> <a href=".github/dependabot.yml"><img src="https://img.shields.io/badge/Dependabot-weekly-025E8C?logo=dependabot&amp;logoColor=white" alt="Weekly Dependabot updates" height="20"></a> <a href="docs/PERFORMANCE.md"><img src="https://img.shields.io/badge/DoH_benchmark-results-326b4c" alt="DoH forwarder benchmark results" height="20"></a> |
| **Release** | <a href="https://github.com/fantuz/DNSProxy/releases/latest"><img src="https://img.shields.io/github/v/release/fantuz/DNSProxy?filter=v*-modern&amp;sort=date&amp;label=release" alt="Latest stable modern release" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/releases/latest"><img src="https://img.shields.io/github/release-date/fantuz/DNSProxy?label=released" alt="Date of the latest release" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/releases"><img src="https://img.shields.io/github/downloads/fantuz/DNSProxy/total?label=downloads" alt="Downloads of all releases" height="20"></a> <a href="https://fantuz.github.io/DNSProxy/"><img src="https://img.shields.io/badge/website-fantuz.github.io%2FDNSProxy-365aa2?logo=github&amp;logoColor=white" alt="Project website" height="20"></a> |
| **Runs on** | <a href="docs/INSTALL.md"><img src="https://img.shields.io/badge/platforms-Linux%20%7C%20macOS%20%7C%20Windows-507269" alt="Platforms: Linux, macOS and Windows" height="20"></a> <a href="packaging/README-packaging.md#packages-and-architectures"><img src="https://img.shields.io/badge/Linux-amd64%20%7C%20arm64-507269" alt="Linux packages for amd64 and arm64" height="20"></a> <a href="docs/WINDOWS.md"><img src="https://img.shields.io/badge/Windows-AMD64%20%7C%20ARM64-507269" alt="Windows builds for AMD64 and ARM64" height="20"></a> <a href="docs/MACOS.md#download-and-start"><img src="https://img.shields.io/badge/macOS_15%2B-Apple_Silicon_%7C_Intel-507269" alt="macOS 15 or later: one universal download for Apple Silicon and Intel" height="20"></a> <a href="docs/OPTIONS.md#ipv4-and-ipv6-listeners"><img src="https://img.shields.io/badge/listeners-IPv4_%2B_IPv6-507269" alt="IPv4 and IPv6 listeners" height="20"></a> |
| **Packages** | <a href="packaging/README-packaging.md#packages-and-architectures"><img src="https://img.shields.io/badge/Linux-DEB%20%7C%20RPM-2e7d32" alt="DEB packages for Debian and Ubuntu, RPM packages for Rocky Linux 9" height="20"></a> <a href="docs/WINDOWS.md#standard-setup-installer"><img src="https://img.shields.io/badge/Windows-Setup%20%7C%20portable%20ZIP-2e7d32" alt="Windows setup installers and portable ZIP archives" height="20"></a> <a href="docs/MACOS.md#download-approval-and-signing"><img src="https://img.shields.io/badge/macOS-DMG%20%7C%20TAR.GZ%20%C2%B7%20notarized-2e7d32" alt="macOS disk image and archive, signed with Developer ID and notarized" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/pkgs/container/dnsproxy"><img src="https://img.shields.io/badge/container-GHCR-286090" alt="Container image on GitHub Container Registry" height="20"></a> <a href="docs/MACOS.md#install-with-homebrew"><img src="https://img.shields.io/badge/Homebrew-tap-FBB040?logo=homebrew" alt="Install with Homebrew" height="20"></a> |
| **Protocols** | <a href="https://www.rfc-editor.org/rfc/rfc8484"><img src="https://img.shields.io/badge/DoH-RFC%208484-blue" alt="DNS over HTTPS: RFC 8484" height="20"></a> <a href="docs/OPTIONS.md#optional-upstream-http3"><img src="https://img.shields.io/badge/Upstream%20DoH-HTTP%2F2%20%2B%20optional%20HTTP%2F3-0072b8" alt="Upstream DoH with HTTP/2 and optional HTTP/3" height="20"></a> <a href="docs/TCP_SESSIONS.md"><img src="https://img.shields.io/badge/TCP_pipelining-RFC_7766-blue" alt="DNS over TCP sessions with pipelining: RFC 7766" height="20"></a> <a href="https://www.rfc-editor.org/rfc/rfc8467"><img src="https://img.shields.io/badge/query_padding-RFC_8467-blue" alt="Optional query padding: RFC 8467" height="20"></a> <a href="docs/CACHE.md"><img src="https://img.shields.io/badge/serve_stale-RFC_8767-blue" alt="Optional stale answers: RFC 8767" height="20"></a> <a href="docs/ARCHITECTURE.md#client-subnet-and-cookies"><img src="https://img.shields.io/badge/client_subnet-removed_by_default-blue" alt="EDNS Client Subnet (RFC 7871) is removed from unsigned queries by default" height="20"></a> <a href="docs/UPSTREAM_FAILOVER.md"><img src="https://img.shields.io/badge/failover-optional_backup_resolver-507269" alt="Optional failover to a backup DoH resolver" height="20"></a> |
| **Built with** | <a href="dnsp-modern.c"><img src="https://img.shields.io/badge/core-C11-00599c" alt="Shared resolver core: C11" height="20"></a> <a href="packaging/README-packaging.md#how-libcurl-updates-reach-an-installation"><img src="https://img.shields.io/badge/HTTP_and_TLS-libcurl-555555?logo=curl&amp;logoColor=white" alt="HTTP and TLS through libcurl" height="20"></a> <a href="docs/DESKTOP-GUI.md"><img src="https://img.shields.io/badge/desktop_monitor-GTK_4_on_Linux_and_Windows-365aa2?logo=gtk&amp;logoColor=white" alt="GTK 4 desktop monitor on Linux and Windows" height="20"></a> <a href="docs/MACOS-GUI.md"><img src="https://img.shields.io/badge/Mac_app-SwiftUI-365aa2?logo=swift&amp;logoColor=white" alt="Native SwiftUI app on macOS" height="20"></a> <a href="docs/DESKTOP-GUI.md#languages"><img src="https://img.shields.io/badge/languages-10-365aa2" alt="Desktop interfaces in ten languages" height="20"></a> <a href="docs/METRICS.md#logs-and-prometheus-metrics"><img src="https://img.shields.io/badge/metrics-Prometheus-365aa2?logo=prometheus&amp;logoColor=white" alt="Prometheus metrics" height="20"></a> |
| **Licence** | <a href="LICENSE"><img src="https://img.shields.io/github/license/fantuz/DNSProxy" alt="MIT licence" height="20"></a> <a href="SECURITY.md"><img src="https://img.shields.io/badge/security-private%20reporting-507269" alt="Security policy and private vulnerability reporting" height="20"></a> |
| **Activity** | <a href="https://github.com/fantuz/DNSProxy/commits/master"><img src="https://img.shields.io/github/last-commit/fantuz/DNSProxy/master?label=last%20commit" alt="Last commit on master" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/graphs/commit-activity"><img src="https://img.shields.io/github/commit-activity/m/fantuz/DNSProxy" alt="Commits per month on the default branch" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/stargazers"><img src="https://img.shields.io/github/stars/fantuz/DNSProxy?style=flat" alt="GitHub stars" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/forks"><img src="https://img.shields.io/github/forks/fantuz/DNSProxy?style=flat" alt="Forks" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/issues"><img src="https://img.shields.io/github/issues/fantuz/DNSProxy" alt="Open issues" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/pulls"><img src="https://img.shields.io/github/issues-pr/fantuz/DNSProxy" alt="Open pull requests" height="20"></a> <a href="https://github.com/fantuz/DNSProxy/discussions"><img src="https://img.shields.io/badge/discussions-community-507269" alt="Community discussions" height="20"></a> |
<!-- project-badges:end -->

<p align="center">
  <img src="docs/images/linux-gui-poc-live-activity.png" width="900" alt="DNSProxy desktop monitor in Dark mode: a Live indicator, query rate, peak rate, satisfied queries and mean upstream time above two charts of query activity and client reply latency">
  <br>
  <sub>The <b>desktop monitor</b> on Linux while a local resolver answers test queries: query rate, satisfied queries and client reply latency. <a href="docs/images/README.md">How the screenshots were made</a></sub>
</p>

DNSProxy sits between the programs that look up names and a DNS-over-HTTPS (DoH) resolver such as Cloudflare or Google. Programs keep using ordinary DNS over UDP or TCP. The `dnsp-modern` forwarder sends each question upstream as an RFC 8484 `application/dns-message` POST, with TLS certificate and hostname verification and HTTP/2 connections shared between questions.

It runs as an unprivileged process on a loopback port of your choice. Pointing the system at it is a separate, reversible step in each platform guide, so you can test it first.

## Highlights

- **Standards-based DoH.** RFC 8484 over verified TLS with redirects disabled, HTTP/2 with HTTP/1.1 fallback and optional HTTP/3. [Options](docs/OPTIONS.md) · [HTTP/3](docs/OPTIONS.md#optional-upstream-http3)
- **UDP and TCP clients on IPv4 and IPv6.** Persistent TCP sessions with pipelining (RFC 7766) and a UDP reply size limit you can set. [TCP sessions](docs/TCP_SESSIONS.md) · [Listeners](docs/OPTIONS.md#ipv4-and-ipv6-listeners)
- **Privacy defaults.** EDNS Client Subnet is removed from unsigned queries and DNS Cookies are always removed. Query padding (RFC 8467) and transaction ID 0 are one flag each. [Client subnet and cookies](docs/ARCHITECTURE.md#client-subnet-and-cookies)
- **Keeps answering.** An optional backup resolver with sequential failover or a delayed parallel request, an in-memory answer cache, and stale answers (RFC 8767) when the upstream fails. [Failover](docs/UPSTREAM_FAILOVER.md) · [Cache](docs/CACHE.md)
- **Domain filtering.** Blocklists and allowlists in domain or hosts-file syntax, reloaded in the background, with four reply modes. [Blocklists](docs/BLOCKLISTS.md)
- **Limits for shared networks.** Serve only the client networks you list, and cap the requests and TCP connections one source can hold. [Client access and fairness](docs/ARCHITECTURE.md#client-access-and-fairness)
- **See what it is doing.** Loopback-only Prometheus metrics, a status report on `SIGUSR1`, and logs that leave out the upstream URL, query names and client addresses. [Metrics](docs/METRICS.md) · [Deployment checks](docs/OPERATIONS.md)
- **Desktop interfaces.** A GTK 4 monitor on Linux and Windows and a native SwiftUI app on macOS, each in ten languages, with charts, diagnostics and controls for a resolver the window starts. [Desktop interface](docs/DESKTOP-GUI.md) · [Mac app](docs/MACOS-GUI.md)
- **Packages for each system.** DEB and RPM for amd64 and arm64, Windows setup installers and portable ZIPs for AMD64 and ARM64, one universal notarized Mac download, a Debian 13 slim container image and a Homebrew tap. [Install](docs/INSTALL.md)

> [!NOTE]
> The upstream resolver handles recursion and DNSSEC validation. DNS privacy also depends on how clients route their DNS traffic and which upstream they use. [All limits](#limits)

## What you can do with it

<table>
  <tr>
    <td width="50%" align="center">
      <a href="docs/DESKTOP-GUI.md#monitor-an-existing-resolver"><b>Check how a resolver was started</b></a><br>
      <a href="docs/DESKTOP-GUI.md#monitor-an-existing-resolver"><img src="docs/images/linux-gui-poc-demo-startup-options.png" alt="Startup options tab in Dark mode: listeners, metrics, cache, padding, backup upstream and blocklists shown as read-only On and Off controls"></a><br>
      <sub>Startup options at a glance, here with demo values. Monitoring an existing service is read-only.</sub>
    </td>
    <td width="50%" align="center">
      <a href="docs/DESKTOP-GUI.md#appearance"><b>Pause and sample on demand</b></a><br>
      <a href="docs/DESKTOP-GUI.md#appearance"><img src="docs/images/linux-gui-poc-demo-overview.png" alt="Paused monitor in Light mode with synthetic demo data: query rate, satisfied queries and mean upstream time above the activity and latency charts"></a><br>
      <sub>Light, Dark or System. Demo mode shows synthetic values without a resolver.</sub>
    </td>
  </tr>
</table>

## The desktop monitor

<p align="center">
  <img src="docs/images/monitor-controls.png" width="860" alt="The action strip above the tabs: a Live status pill, Pause and Refresh now, then Resolver options, Start resolver and Stop launched resolver, the metrics address and the Monitoring connection expander">
</p>

The action strip stays above every tab. Its status pill says **Live**, **Stale**, **Paused**, **Connecting**, **Disconnected** or **Demo** in words, not only colour.

| Control | What it does |
| --- | --- |
| **Pause** and **Refresh now** | Pause stops automatic sampling; Refresh now takes one sample. Paused or failed samples leave gaps in the charts. |
| **Monitoring connection** | Enter the resolver's **Local metrics port** and select **Connect**. Requests go only to `127.0.0.1`. **Disconnect** stops monitoring, not the resolver. |
| **Resolver options…** | Choose an executable and edit listener, upstream, cache and filtering settings for the next start. **Validate and apply** rejects invalid values and changes nothing. |
| **Start resolver** | Starts a resolver owned by this window, by default on DNS port 5300 with loopback metrics on 9090. |
| **Stop launched resolver** | Stops only the process this window started. Other resolvers and services keep running. |

<p align="center">
  <img src="docs/images/monitor-charts.png" width="860" alt="The tab row and the Overview tab: tiles for queries per second, peak sampled rate, satisfied queries and mean upstream time above the Query activity and Latency history charts">
</p>

| Tab | What to look for |
| --- | --- |
| **Overview** | Query rate, peak sampled rate and two histories. The activity chart shows all queries, UDP or TCP; the latency chart shows client reply p95 or completed upstream attempt p95. |
| **Startup options** | The monitored resolver's settings as read-only On/Off pairs, with explicit values next to defaults. |
| **Preferences** | Refresh interval from 0.25 to 30 seconds, history size, automatic refresh, chart visibility and appearance: System, Light or Dark. |
| **Launch resolver** | A redacted command preview, and start and stop of a separate unprivileged resolver. |
| **Diagnostics** | A bounded, URL-redacted log with the actual startup or exit error, and **Export monitoring snapshot…** for a JSON report. |
| **How to read this** | What each counter means, its limits and troubleshooting. |
| **Monitoring** | Sample health, replies by DNS result code, upstream attempts by endpoint and HTTP version, transfer phases, cache occupancy and capacity pressure. |

The Mac app is a separate native SwiftUI window with its own menu bar item. [Desktop interface](docs/DESKTOP-GUI.md) · [Mac app](docs/MACOS-GUI.md) · [Linux monitor](docs/LINUX-GUI.md)

## Get it

| I want to | Choose |
| --- | --- |
| Install on Windows | **Setup EXE** for AMD64 or ARM64: the resolver with an optional Windows service, or the desktop setup that adds the monitor. [Windows guide](docs/WINDOWS.md#standard-setup-installer) |
| Try it on Windows without installing | **Portable ZIP**: extract the whole archive and double-click **Start-DNSProxy.cmd**. [Download and start](docs/WINDOWS.md#download-and-start) |
| Use it on a Mac | **DMG**: drag **DNSProxy.app** to **Applications**. One universal download for Apple Silicon and Intel on macOS 15 or later. [Mac guide](docs/MACOS.md#download-and-start) · [Check the signature and ticket](docs/MACOS.md#download-approval-and-signing) |
| Get the Mac command-line tools as well | **TAR.GZ**: the app, the standalone resolver, the service helper and launchers. [Mac guide](docs/MACOS.md#download-and-start) |
| Install on Debian or Ubuntu | **DEB** for Debian 13, Ubuntu 24.04 or Ubuntu 22.04, with an optional desktop package. [Linux packages](packaging/README-packaging.md#packages-and-architectures) |
| Install on Rocky Linux 9 | **RPM** for x86_64 or aarch64. [Linux packages](packaging/README-packaging.md#packages-and-architectures) |
| Run a container | `ghcr.io/fantuz/dnsproxy`, a Debian 13 slim image that runs without root. [Container guide](docs/CONTAINERS.md) |
| Build with Homebrew | `brew tap fantuz/dnsproxy https://github.com/fantuz/DNSProxy`, then `brew install fantuz/dnsproxy/dnsp-modern`. [Homebrew](docs/MACOS.md#install-with-homebrew) |
| Build from source | `make`, then `make modern-check`. [Build and test](docs/BUILD.md) |

Every file is on the [latest release](https://github.com/fantuz/DNSProxy/releases/latest#downloads) with a `SHA256SUMS` file, and each build records its source revision. The Mac app, resolver and service helper are signed with Developer ID and notarized by Apple. [What a release contains](docs/INSTALL.md#what-a-release-contains)

| System | Files on the release page |
| --- | --- |
| Windows AMD64 | `dnsp-modern-4.16.0-windows-amd64-setup.exe` (6 MB) · desktop setup `dnsp-modern-4.16.0-windows-amd64-gui-setup.exe` (158 MB) · portable `dnsp-modern-4.16.0-windows-amd64-poc.zip` |
| Windows ARM64 | `dnsp-modern-4.16.0-windows-arm64-setup.exe` · desktop setup `dnsp-modern-4.16.0-windows-arm64-gui-setup.exe` (128 MB) · portable `dnsp-modern-4.16.0-windows-arm64-poc.zip` |
| macOS 15 or later | `dnsp-modern-4.16.0-macos-universal.dmg` (the app) · `dnsp-modern-4.16.0-macos-universal.tar.gz` (the app and the command-line tools) |
| Debian 13, Ubuntu 24.04, Ubuntu 22.04 | `dnsp-modern_4.16.0+debian13_amd64.deb`, with `ubuntu24.04`, `ubuntu22.04` and `arm64` in the name for the others · desktop `dnsp-modern-gui_4.16.0+debian13_all.deb` |
| Rocky Linux 9 | `dnsp-modern-4.16.0-1.el9.x86_64.rpm` or `dnsp-modern-4.16.0-1.el9.aarch64.rpm` · desktop `dnsp-modern-gui-4.16.0-1.el9.noarch.rpm` |
| Every system | `SHA256SUMS`, the SHA-256 of each file |

On Debian 13 for amd64, for example:

```sh
sudo apt install ./dnsp-modern_4.16.0+debian13_amd64.deb
sudo systemctl enable --now dnsp-modern   # the service is installed disabled and stopped
dig @127.0.0.1 -p 5300 example.com A
```

The package does not edit `/etc/resolv.conf` or take port 53. [Service and resolver integration](docs/INSTALL.md#debian-packaging-and-systemd)

## Try it in two minutes

Start the resolver as an ordinary user. UDP and TCP both listen on port 5300, and metrics on loopback port 9153:

```bash
./dnsp-modern -l 127.0.0.1 -p 5300 \
  -s https://cloudflare-dns.com/dns-query -m 9153
```

In a second terminal, ask over UDP and TCP, then read the counters:

```sh
dig @127.0.0.1 -p 5300 example.com A
dig @127.0.0.1 -p 5300 +tcp example.com AAAA
curl -fsS http://127.0.0.1:9153/metrics
```

Do not replace your system resolver or bind port 53 until the proxy is tested. [More quick tests](docs/BUILD.md#quick-tests) · [Verify a deployment](docs/OPERATIONS.md)

### Options by purpose

| Purpose | Options | What they do |
| --- | --- | --- |
| Listen | `-l IP` · `-p PORT` · `--udp-reply-max BYTES` | The bind address, repeatable for IPv4 and IPv6 (default `127.0.0.1`), the port for UDP and TCP (default `5300`) and the largest UDP reply with EDNS (default `1232`). |
| Upstream | `-s URL` · `--upstream-http MODE` · `--bootstrap-address IP[,IP…]` · `--ca-file PEM` · `--max-host-connections N` · `--doh-connect-ms MS` · `--doh-timeout-ms MS` | The DoH endpoint (default `https://cloudflare-dns.com/dns-query`), `auto` for HTTP/2 with HTTP/1.1 fallback or `prefer-h3` for HTTP/3, fixed addresses for its hostname, a CA bundle, and the connection and deadline limits (1.5 s to connect, 3 s in total). |
| Failover | `--backup-upstream URL` · `--failover-primary-share PCT` · `--upstream-hedge-ms MS` · `--backup-bootstrap-address IP[,IP…]` | A second DoH endpoint for transport failures, the share of the deadline the primary gets (default 50) and an optional delayed parallel request. |
| Privacy | `--edns-padding` · `--doh-zero-id` · `--forward-ecs` | Pad upstream queries to a multiple of 128 bytes, send transaction ID 0 upstream, or keep the client subnet option that is removed by default. |
| Cache | `--cache-entries N` · `--serve-stale SECONDS` | Up to 1024 answers in memory (default off), and stale answers only while the upstream fails. |
| Filtering | `--blocklist FILE` · `--allowlist FILE` · `--block-response MODE` · `--blocklist-reload-ms MS` · `--check-blocklists` | Domain or hosts-style lists, the reply for a blocked name (`refused`, `nxdomain`, `nodata` or `null`), how often the files are checked (default 5 s) and a mode that validates the files and exits. |
| Client limits | `--allow-client CIDR` · `--max-inflight-per-source N` · `--tcp-max-per-source N` · `--tcp-idle-ms MS` · `--tcp-io-ms MS` | Serve only the listed networks, cap the requests (default 96) and TCP connections (default 32) one source holds, and bound idle and read/write time on a TCP session (15 s each). |
| Observe | `-m PORT` · `-V`, `--version` · `-h`, `--help` | Loopback-only Prometheus metrics, the DNSProxy and libcurl versions with the TLS backend and HTTP capabilities, and the option list. |

Two fuller examples, with documentation addresses:

```bash
# Keep answering during an upstream outage: a second resolver, a cache and padded queries
./dnsp-modern -l 127.0.0.1 -l ::1 -p 5300 -s https://cloudflare-dns.com/dns-query \
  --backup-upstream https://dns.google/dns-query \
  --cache-entries 1024 --serve-stale 3600 --edns-padding -m 9153

# Serve one network only and answer NXDOMAIN for the names in a list
./dnsp-modern -l 192.0.2.1 -p 5300 --allow-client 192.0.2.0/24 \
  --blocklist blocked.txt --block-response nxdomain
```

### Ask a running resolver how it is doing

```sh
curl -fsS http://127.0.0.1:9153/metrics    # Prometheus counters, loopback only
kill -USR1 "$pid"                          # one event=stats line on stderr

# The packaged systemd service
sudo systemctl kill --kill-who=main --signal=SIGUSR1 dnsp-modern
sudo journalctl -u dnsp-modern -n 20 --grep='event=stats'
```

The `event=stats` line reports uptime, listener and timeout settings, queries by transport, upstream outcomes, truncation, connection reuse and current load. It works with metrics disabled and leaves out the upstream URL, query names and client addresses. [Metrics and status report](docs/METRICS.md)

[All options, defaults and limits](docs/OPTIONS.md)

## How it fits together

```mermaid
flowchart LR
    Apps["Programs and devices<br>ordinary DNS"] -->|"UDP or TCP"| Proxy["dnsp-modern<br>client rules, blocklists, cache"]
    Proxy -->|"answer"| Apps
    Proxy <-->|"DoH over verified TLS<br>HTTP/2 or HTTP/3"| Primary["DoH resolver"]
    Proxy <-.->|"optional failover"| Backup["Backup DoH resolver"]
    Proxy -.->|"loopback metrics"| Watch["Desktop monitor<br>or Prometheus"]
```

`dnsp-modern` runs a `poll` event loop with libcurl's multi interface. It validates each query, forwards it, validates the reply and applies the UDP size limit before answering. [Architecture and protocol scope](docs/ARCHITECTURE.md)

## Security and release assurance

These checks are part of development and of every release. A green badge or a signature shows that a check ran. It does not show that the software is free of vulnerabilities.

| Layer | What it covers | When it runs |
| --- | --- | --- |
| Code scanning | CodeQL on the C resolver and on the Python, workflow and other code in the repository | Pull requests and pushes to `master` |
| Memory safety | The integration tests under AddressSanitizer and UndefinedBehaviorSanitizer | Every pull request, and before a release is signed |
| Parser fuzzing | libFuzzer on the DNS and HTTP cache parsers | Pull requests that change the resolver, its build or its tests |
| Dependencies | GitHub Actions pinned to commits; Dependabot updates for the actions and the Python test fixtures | Weekly |
| Release gate | The packages, sanitizers and platform tests must pass, then a maintainer approves the signing step | Every release |
| Mac downloads | Developer ID signature and Apple notarization | Every release since 4.15.1 |
| All downloads | `SHA256SUMS`, compared with the published files after upload; each build records its source revision | Every release |

Windows installers, binaries and scripts and the Linux packages carry no publisher signature: check them against `SHA256SUMS`. The container image has no provenance attestation or SBOM. Report a suspected vulnerability in private. [Security policy, with the scope of each check and what blocks a release](SECURITY.md#security-and-release-assurance)

## Performance

Median queries per second on 2026-11-27. All three forwarders sent uncached UDP questions to the same local HTTP/2 fixture on Linux:

| Concurrent UDP clients | DNSProxy 4.11.1 | AdGuard dnsproxy v0.86.0 | dnscrypt-proxy 2.1.21 |
| ---: | ---: | ---: | ---: |
| 1 | 520 | 480 | 494 |
| 8 | 1,981 | 2,141 | 2,026 |
| 32 | 2,752 | 3,049 | 2,772 |

DNSProxy had the highest median throughput with one client and the lowest resident memory at all three loads (10.9 MiB at 32 clients). With 16 names already cached and 32 clients it served 123,410 queries/s at 0.68 ms p99. Later releases of each project have not been re-measured. [Method, raw data and the Rust feasibility port](docs/PERFORMANCE.md)

## Limits

- DNSProxy forwards. Recursion and DNSSEC validation happen at the upstream resolver, and the upstream sees your queries.
- The upstream is DoH only, and clients reach DNSProxy over ordinary DNS. It does not serve DoH, DoT or DoQ to clients.
- The answer cache holds at most 1024 entries and is off by default. It lives in memory and is empty after a restart.
- Metrics listen on loopback only. The desktop monitor reads a resolver on the same computer.
- Windows downloads and Linux packages are unsigned. Only the Mac downloads carry a publisher signature.
- Automated desktop tests cover X11 on Linux and native windows on Windows and macOS. Native Wayland, mixed-DPI and multi-monitor operation require separate qualification.
- Benchmark figures are snapshots of the named versions on one host. Later releases have not been re-measured.

## When something else fits better

| You want | Look at |
| --- | --- |
| Your own recursive, validating resolver | [Unbound](https://nlnetlabs.nl/projects/unbound/about/) or [Knot Resolver](https://www.knot-resolver.cz/). DNSProxy forwards; the upstream does recursion and DNSSEC validation. |
| An upstream over DNSCrypt, DNS over TLS or DNS over QUIC | [dnscrypt-proxy](https://github.com/DNSCrypt/dnscrypt-proxy) or [AdGuard dnsproxy](https://github.com/AdguardTeam/dnsproxy). DNSProxy speaks DoH to its upstream. |
| Network-wide filtering with a web dashboard | [Pi-hole](https://pi-hole.net/) or [AdGuard Home](https://github.com/AdguardTeam/AdGuardHome). DNSProxy filters from list files and has no web interface. |
| A DoH endpoint that browsers and phones connect to | [dnsdist](https://www.dnsdist.org/). DNSProxy accepts ordinary DNS from its clients. |

## Take part

| You want to | Go to |
| --- | --- |
| Report a bug or ask for a feature | [Issues](https://github.com/fantuz/DNSProxy/issues/new/choose) |
| Ask a question or share a setup | [Discussions](https://github.com/fantuz/DNSProxy/discussions) |
| Report a vulnerability in private | [Security policy](SECURITY.md) |
| Send a change | [Contributor guide](CONTRIBUTING.md) and the [engineering agreement](docs/development-practices.md) |
| Review resolver code | [C maintenance guide](docs/C_MAINTENANCE.md) |
| Understand repository and release controls | [GitHub maintenance guide](docs/GITHUB-MAINTENANCE.md) |

## Documentation

| Task | Start here |
| --- | --- |
| Install and start | [Install](docs/INSTALL.md) · [Windows](docs/WINDOWS.md) · [macOS](docs/MACOS.md) · [Linux packages](packaging/README-packaging.md) · [Container](docs/CONTAINERS.md) |
| Choose options | [Options](docs/OPTIONS.md) · [Failover](docs/UPSTREAM_FAILOVER.md) · [Answer cache](docs/CACHE.md) · [Blocklists](docs/BLOCKLISTS.md) |
| Check a deployment | [Deployment checks](docs/OPERATIONS.md) · [Metrics and status report](docs/METRICS.md) · [TCP sessions](docs/TCP_SESSIONS.md) |
| Use the desktop interface | [Desktop interface](docs/DESKTOP-GUI.md) · [Mac app](docs/MACOS-GUI.md) · [Linux monitor](docs/LINUX-GUI.md) |
| Understand the design | [Architecture and protocol scope](docs/ARCHITECTURE.md) · [Performance](docs/PERFORMANCE.md) |
| Build, test and release | [Build and test](docs/BUILD.md) · [Release notes and process](docs/RELEASES.md) · [Mac signing](docs/APPLE-SIGNING.md) · [CI timing](docs/CI-PERFORMANCE.md) |

[All guides, one line each](docs/README.md)

## History and credits

This project grew out of DNS transport and privacy experiments dating to roughly
2009–2010 and work surrounding [RFC 8484](https://www.rfc-editor.org/rfc/rfc8484).
Historical project notes, experiments, and original CLI examples are preserved
in [docs/README-legacy.md](docs/README-legacy.md).

C is the maintained release implementation. A separate Rust port evaluates feasibility, protocol compatibility and performance. [Rust feasibility port](docs/PERFORMANCE.md#rust-feasibility-port)

## Licence

DNSProxy is released under the [MIT licence](LICENSE). Copyright © 2011–2026 Massimiliano Fantuzzi HB9GUS.
