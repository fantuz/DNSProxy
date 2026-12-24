# DNSProxy desktop GUI on macOS

## Open the native monitor

Starting with 4.16.0, **DNSProxy.app** runs on Intel and Apple Silicon
with macOS 15 or later. Both the DMG and TAR.GZ include the same SwiftUI
monitor with Charts and a bundled resolver. All controls run without
Homebrew, GTK or Python. Using the monitor requires no administrator
privileges and leaves your Mac's DNS settings unchanged.

[Choose the file for your Mac and verify its checksum](MACOS.md#download-and-start).
Then install the app from one of the two formats.

- **DMG** — Open the image, drag **DNSProxy.app** to **Applications**, eject
  the image and double-click the installed app. No separate archive is needed.
- **TAR.GZ** — Extract the full archive into a fresh folder. Double-click
  **DNSProxy.app** there or copy it to **Applications**. This download also
  includes the standalone tools and both `.command` launchers.

| Goal | Action | What happens on close |
| --- | --- | --- |
| Try the bundled resolver | Choose **Start resolver** (⌘R). Defaults are DNS on `127.0.0.1:5300`, metrics on `127.0.0.1:9090`, 256 cache entries and Cloudflare over HTTPS. | Stops the child process the window started |
| Watch an existing resolver | Enter its metrics port and choose **Connect to existing resolver** (⌘K). Only that port is used. | Disconnects without stopping the service |
| Edit advanced settings | Stop the current session, then open **Resolver options** (⇧⌘A). | Cancel discards the draft. Apply validates it for the next start |

Use ⌘. to stop or disconnect before editing. DNS and metrics need distinct
ports in the range 1024–65535. A hostname change clears the previous bootstrap
IP. Supply up to eight comma-separated IPs for that provider to avoid a system lookup of the
upstream hostname. Leave it blank for a numeric HTTPS host. Use an HTTPS URL
without credentials, query parameters, percent escapes or a fragment. The
resolver receives the endpoint as a command-line argument, so keep private
tokens out of the path too.

Starting the resolver does not route your Mac's traffic through it. To send
a test question to your chosen provider, run `dig @127.0.0.1 -p 5300 example.com A`.
For the separate console launcher (DNS port 5053), connect to its metrics
port 9090 instead of starting a second resolver with that port.

The window shows queries, cache hits, cache entries, upstream requests,
upstream failures and in-flight queries. Charts start after two valid
readings and show 60 samples by default. Only aggregate counters are displayed.
An unavailable listener clears stale values and the monitor retries. If a
new resolver exits, check both ports or connect to the running instance.

## Resolver options

- **Listeners** controls the addresses and client networks. The default is
  IPv4 loopback only. Restrict clients and check the firewall before adding a
  non-loopback address. A client allow-list must explicitly include any local
  clients that should keep access. Metrics always stay on IPv4 loopback.
  Disable metrics to run the resolver with only process diagnostics available.
- **Upstreams** includes a second HTTPS provider, failover timing, hedging,
  custom CA file, EDNS padding, client subnet forwarding, HTTP/3 preference
  and zeroing the DoH message ID. Failover can send a question to two
  operators. Enabling ECS can disclose client network information. Both
  start disabled. TLS certificate checks remain enabled.
- **Cache & filtering** configures cache size, stale answers, blocklists,
  allowlists, response policy and automatic reload. The app passes files
  directly to its bundled resolver in offline validation mode before applying
  changes. No remote list is downloaded. See [policy files](BLOCKLISTS.md).
- **Limits** covers per-host connections, per-source limits, TCP deadlines,
  DoH deadlines and maximum UDP reply size.

Changes apply only to the next resolver this window starts. For a separately
installed resolver use **Connect to existing resolver**. The app never launches
an arbitrary executable or edits an installed service.

## Charts, monitoring and diagnostics

Choose **All**, **UDP** or **TCP** in Overview and switch between client and
upstream p95 latency. Latencies are histogram estimates over a rolling window
of up to 60 intervals. Missing observations do not count as zero latency.
Use **Pause** and **Sample now** for manual collection. Sampling and appearance
controls include refresh interval (0.25–30 s), timeout (0.2–5 s), history
(20–300 samples), chart visibility and System, Light or Dark appearance.
Only appearance is saved between launches.

**Monitoring** shows sample age, resets and interval details for client
results, upstream attempts and HTTP versions, connection reuse, transfer
timing, cache, filtering, TCP and capacity. Ratios need a valid denominator.
Pausing, losing contact or detecting a restart resets the interval baseline.

**Process** inspects local resolver instances and launchd status read-only.
Process information may be unavailable because of macOS permissions.
Metrics always come from the selected port. A process selection by itself
does not prove that the selected process owns a metrics socket.

**Diagnostics** shows a redacted command preview and up to 100 normalized
events. Export a JSON snapshot to save aggregate counters, chart series
and sample health. After a disconnect or failure, any retained reading is
labelled with its age and state. The snapshot excludes startup arguments,
URLs, paths, log output and query names. Review it before sharing.

## Launch from Terminal

In the extracted TAR.GZ folder, **Start-DNSProxy-GUI.command** opens the
adjacent **DNSProxy.app**. For the DMG installation or a copy in
**Applications**, use the executable inside the app.

```sh
./Start-DNSProxy-GUI.command --metrics-port 9090
/Applications/DNSProxy.app/Contents/MacOS/DNSProxy --demo
/Applications/DNSProxy.app/Contents/MacOS/DNSProxy --diagnose
```

Use `--help` for options including `--pid`, `--interval`, `--timeout`,
`--history`, `--paused`, `--no-chart`, `--windowed` and `--theme`. Demo mode
uses synthetic data without starting a resolver or inspecting services.

### Enable monitoring when installing the launchd service

The full TAR.GZ includes the service helper. To install a persistent
service with an optional metrics port, run one of these examples from
the extracted folder.

```sh
sudo ./dnsp-macos install --metrics-port 9090
```

The helper also accepts an HTTPS upstream, numeric bootstrap IP and optional CA bundle.

```sh
sudo ./dnsp-macos install https://dns.google/dns-query 8.8.8.8 --metrics-port 9090
```

Omitting the option, or passing `--metrics-port 0`, keeps metrics disabled.
The metrics port must differ from the service's DNS port 53. The listener is
loopback only, and enabling it changes no adapter DNS settings. Existing
installations require explicit reconfiguration: restore any managed DNS state,
uninstall using the native helper and install again with the desired options.
See [service and reversible DNS integration](MACOS.md#persistent-launchd-service).

## Upgrading and native validation

**Upgrading from 4.15.1 or earlier.** Quit the old monitor. Install the new
DMG or extract the TAR.GZ into a fresh folder to avoid mixing launchers.
The 4.15.1 monitor required GTK 4 and PyGObject from Homebrew
(`brew install gtk4 pygobject3`). That step applies only to the older monitor.

From 4.16.0, neither Mac download includes Python scripts or a GTK runtime.
The original GTK code and the optional Python feed downloader remain in the
source repository. Custom `--binary` and `--gtk` launches are unsupported
in the native app.

To build with Apple's developer tools, run `bash scripts/build-macos.sh`
then `bash scripts/test-native-macos.sh`. CI on both architectures checks
the extracted app's signature, system libraries and window ownership using
a system-only PATH. Loopback fixtures exercise the bundled resolver, a port
conflict, observer disconnect, recovery and shutdown. These tests leave the
Mac's adapter DNS settings unchanged. Follow the [Mac verification guide](MACOS.md#download-approval-and-signing)
for the official downloads.
