# DNSProxy desktop interface

The optional GTK 4 interface provides the same traffic, latency, startup options
and diagnostics views on Linux, Windows and macOS. The C resolver remains
independent of Python/GTK. The desktop runs as an ordinary user and does not
install services or change adapter DNS settings.

The shared interface ships in Linux GUI packages, Windows desktop installers
and Mac archives before 4.16.0. Release 4.11.0 adds client
DNS response codes, interval monitoring and validation of filtering files.
See the [4.11.0 release notes](releases/4.11.0.md).

## Platform delivery

| Platform | Desktop delivery |
| --- | --- |
| Debian 13 / Ubuntu 22.04 and 24.04 | Optional `dnsp-modern-gui` DEB |
| Rocky Linux 9 | Optional architecture-independent GUI RPM |
| Windows x64 | `dnsp-modern-VERSION-windows-amd64-gui-setup.exe` |
| Windows 11 ARM64 | `dnsp-modern-VERSION-windows-arm64-gui-setup.exe` with native ARM64 runtime |
| macOS 15+, Intel and Apple Silicon | [DNSProxy.app](MACOS-GUI.md) opens a native monitor from 4.16.0. Advanced controls are native too. GTK remains in the source tree. |

The Windows desktop setup includes private Python/GTK libraries and adds a
**DNSProxy desktop** Start Menu shortcut. No separate Python or MSYS2
installation is required.
The optional desktop component can be omitted; the smaller resolver/service
setup EXEs and portable ZIPs remain available separately. The private runtime
has no role in running the Windows service. Installed program files remain in
protected Program Files; GUI caches and runtime-startup error reports use
`%LOCALAPPDATA%\DNSProxy`. Resolver output in the **Diagnostics** tab is held
in bounded memory.

Windows runtime licenses, package/version records, hashes and exact corresponding
source archives accompany the installer. The matching
`dnsp-modern-VERSION-windows-ARCH-gui-sources.zip` is provided for redistribution
and is not required to run the application. Verify downloads with the release's
`SHA256SUMS`. Windows setup EXEs and Windows binaries are currently unsigned.

On macOS, open **DNSProxy.app** for the native monitor in 4.16.0 or later.
See the [Mac desktop guide](MACOS-GUI.md) for the SwiftUI equivalents of the
shared controls below. The official Mac releases have included a [signed,
notarized app](MACOS.md#download-approval-and-signing) since 4.15.1.
The GTK source remains available for source-based setups.

## Monitor an existing resolver

The monitor opens maximized. Use the window's Restore control to resize it, or launch the GUI with `--windowed` to start at its normal size. The **Monitor** and **GUI-owned resolver** action groups stay visible above the tabs and wrap on narrower windows.

Enable the resolver's loopback metrics listener with `-m PORT`, then expand **Monitoring connection**, enter the port under **Local metrics port**, and select **Connect**. **Disconnect** stops
monitoring that endpoint. It does not stop a separately started resolver.
Requests go only to `127.0.0.1`; HTTP proxies and redirects are not followed.

The Windows desktop shortcut initially tries port 9090. When installing a new
Windows service with GUI setup, the wizard offers a separate **Loopback metrics
port** field; 0 disables monitoring. Existing services retain their recorded
command and startup behavior when upgraded. Adding the GUI does not enable
metrics on an existing service. Choose the actual configured port or explicitly
reinstall with monitoring enabled after restoring any adapter DNS integration. The portable
service script also accepts `-MetricsPort PORT`.

The Mac service helper offers the same explicit choice:

```sh
sudo ./dnsp-macos install --metrics-port 9090
./Start-DNSProxy-GUI.command --metrics-port 9090
```

For source launches on Linux or a GTK-enabled Windows Python:

```sh
python3 tools/desktop-gui/dnsp-gui.py --metrics-port 9090
```

Use **Resolver instance** to select a readable local process, or `--pid PID` at
startup. Native process identity and executable paths are checked before
attributing CPU, memory and arguments. Another account's process information may
be unavailable; permission failures are displayed as unavailable. In that case
use traffic-only monitoring with an explicit metrics port. Configured service arguments are not treated as
proof of the currently running process's arguments.

Service state is read independently through systemd, Windows SCM or launchd.
These are read-only status queries. Service management continues through the
platform's explicit tools.

## Start a resolver owned by the window

Select **Resolver options…** to choose a native executable and edit grouped
listener, upstream, cache and filtering settings. File pickers select blocklists,
CA bundles and executables. **Validate and apply** rejects invalid values without
changing the current configuration. Enter up to eight numeric bootstrap IPs separated by commas. Changing a provider hostname clears its previous list unless you explicitly edit it. Numeric HTTPS endpoints use their own address. With filtering enabled, the editor checks the files using the selected resolver and displays its diagnostic before applying the settings. Unchanged redacted endpoint values retain
their original URL rather than overwriting hidden credentials/query parameters.

The editor also exposes the resolver's advanced startup parameters: multiple
IPv4/IPv6 listeners, multiple blocklists and allowlists, the block response mode
and reload interval, upstream connection limits, per-source TCP and request-slot
limits, TCP and DoH deadlines, the UDP reply ceiling, a client allow-list,
stale-answer serving and client-subnet (ECS) forwarding. Enter one policy file
path per line; spaces in a path remain part of that argument. Listener addresses
and client networks can be separated by commas or newlines. A client allow-list
serves only those networks and does not imply loopback, so add `127.0.0.0/8` and
`::1` to keep local clients. Stale answers need the cache. Values are validated against
CLI bounds and deadline dependencies before a new process is launched.

Use **Start resolver** in the persistent action strip. The **Launch resolver** tab still shows launch options and a validated command preview. Start and Stop are available on every tab, and the status below them shows launch and stop results. The default is DNS port 5300
with loopback metrics on 9090, avoiding a conflict with a service on port 53.
Linux/macOS ordinary-user launches require ports at least 1024; Windows permits
lower ports when they are available. Options apply only to the next owned launch.
They do not reconfigure another process or an installed service.

**Stop launched resolver** and closing the GUI stop/reap only the process owned
by that window. Graceful shutdown is attempted before bounded forced termination;
a forced stop is reported explicitly. Other resolvers and services remain
running. The **Diagnostics** tab keeps a bounded, selectable, URL-redacted log
and the actual startup/exit failure, including missing executables and port
conflicts. It is available even when no terminal was opened.

## Charts and sampling

The overview shows queries per second, traffic totals, cache/filtering state and
estimated latency percentiles. Query activity can show all queries, UDP or TCP.
The latency plot selects client reply p95 or completed upstream attempt p95.
Both plots appear side by side on a wide desktop and stack on a compact window,
with aligned panels and consistent gutters.

The default refresh interval is 0.5 seconds, adjustable from 0.25 to 30 seconds.
Collection happens off the GTK thread, with only one worker active at a time.
Histories and logs are bounded. Paused, unavailable or failed samples create
gaps; stale views retain their last known values. Closing
or unmapping the window stops automatic sampling. See the [Linux monitor guide](LINUX-GUI.md)
for histogram interpretation and metric meanings.

## Appearance

The window opens in a dark palette. **Preferences → Appearance** switches
between **System**, **Light** and **Dark** at once and saves the choice for the
current user account. System follows GTK's own theme preference. GTK builds on
Windows and macOS may not read the operating system's dark-mode setting; choose
Light or Dark there. `dnsp-gui --theme system|light|dark` overrides the saved
choice for one run without saving it.

The saved file, `gui.json`, holds one word and nothing else. It lives in
`~/.config/dnsproxy` on Linux (or `$XDG_CONFIG_HOME/dnsproxy`),
`~/Library/Application Support/DNSProxy` on macOS and `%APPDATA%\DNSProxy` on
Windows. A missing, oversized or malformed file selects the default, and a
failed save is reported in the tab while the choice still applies to the
session. `DNSP_GUI_CONFIG_DIR` moves the file; the automated tests use it.

A status pill beside the connection text shows **Live**, **Stale**, **Paused**,
**Connecting**, **Disconnected** or **Demo** in words, not only color. The four
headline values flash briefly when they change. GTK's *enable animations*
setting turns the flash off. The automated tests check at least 4.5:1 contrast
for text and 3:1 for the chart line in both palettes.

## Languages

The desktop monitor on Linux and Windows is available in English, French,
German, Italian, Spanish, Simplified Chinese, Turkish, Russian, Japanese and
Greek, the same ten as the [Mac app](MACOS-GUI.md#languages).

- On Linux it follows `LANGUAGE`, then `LC_ALL`, `LC_MESSAGES` and `LANG`. On
  Windows it follows the display language of your account. A language it does
  not have shows English.
- `dnsp-gui --language de` chooses a language for one run. The codes are
  `en`, `fr`, `de`, `it`, `es`, `zh-Hans`, `tr`, `ru`, `ja` and `el`. Setting
  `DNSP_GUI_LANGUAGE` does the same for a launcher or desktop entry.
- Translated: the window, its tabs, labels, explanations and status lines,
  the resolver options window and its checks.
- English in every language: `--help`, the resolver's own log, exported
  reports, captions drawn inside the charts, and rare error details from the
  operating system or the metrics parser. Protocol names, DNS reply codes,
  option names such as `--pid` and file paths stay as written.
- The translations were produced by machine and have not yet been reviewed
  by native speakers. Corrections are welcome. Each language is one module,
  `tools/desktop-gui/strings_<language>.py`, with the English text on one
  line and its translation on the next. Run `python3 tests/test_gui_i18n.py`
  after a change. It checks that every language has every text, with the same
  values, numbers and technical terms. It cannot judge wording.
- The Windows setup wizard has [its own language list](WINDOWS.md#setup-languages).
- Chinese and Japanese need a font that covers those scripts. Windows and
  most Linux desktops have one. A minimal Linux install may show boxes until
  a CJK font package is installed.

## Interval monitoring and diagnostics

The overview's **Recent interval** panel separates current upstream failure,
cache-hit and connection-reuse ratios from the lifetime totals below it. The
**Monitoring** tab provides the following additional readings:

| Area | Indicators |
| --- | --- |
| Sample health | Interval state and duration, last good sample age, collection duration and detected resolver resets |
| Client DNS replies | Counts by DNS result code for replies written to UDP and TCP clients, including policy responses and cache hits |
| Completed attempts | Success, failure and timeout counts and percentages; connection reuse; actual HTTP/1, HTTP/2 and HTTP/3 reply counts |
| Upstream endpoints | Primary and backup attempts, replies and failures; race wins; started, suppressed and cancelled hedges |
| Transfer phases | Mean queue, TLS and first-byte durations, calculated from each phase's own observations |
| Cache and filtering | Interval cache hits/misses, live cache occupancy/capacity, blocked queries and aliases, coalesced UDP queries, policy generation/age/memory and reload results |
| Capacity and TCP | Active upstream attempts against the shared query-slot limit, TCP clients/capacity, overload rejections, source/capacity rejections and idle/I/O timeouts |

An interval requires two consecutive successful samples. Pause, disconnect,
collection failure, process changes and observed counter resets require a new
baseline. When exposed by the resolver, monotonic uptime also detects restarts
for traffic-only monitoring. A failure retains the last readings with a stale
indicator and advancing sample age. Unsupported metrics remain unavailable;
idle intervals have zero counts and no ratio where the denominator is zero.

Success, failure, timeout and reuse percentages use completed upstream attempts
as their denominator, not newly started requests. Cache hit ratio uses cache
lookups. Cancelled losing hedges are not failed completed attempts. Active
attempt capacity includes parallel backup requests because they occupy the
same bounded pool. Cache occupancy excludes expired entries, even before a
subsequent query reuses their slots. The newer gauges are absent from older
resolvers; their remaining traffic metrics can still be monitored.

In **Diagnostics**, **Export monitoring snapshot…** saves a JSON report containing
aggregate metrics, sample age, interval status, build capabilities and available
process resource readings. The export includes whether the monitor is paused,
disconnected or displaying a retained sample. It excludes upstream URLs, startup
arguments, file paths, query names and resolver output. The log remains a
separate bounded view.

## Native validation and packaging

Native tests open actual GTK windows, resize both layouts, change settings,
exercise connection failures, generate local UDP/TCP DNS traffic, verify real
metrics/latency updates and check owned-process shutdown while an unrelated
resolver stays running. Each scenario has an isolated application process to
respect AppKit's lifecycle. Screenshots and structured results are retained as
CI artifacts. The Linux matrix also runs GTK and model regressions.

Windows runtime staging runs in parallel with native CLI validation. Desktop
setup is compiled from that run's already-tested CLI bundle and matching runtime;
the installed GUI is exercised before/after replacement with build-time runtime
paths unavailable. Tests check architecture, manifests, licenses/sources,
private-DLL loading, rejection of replacement while the GUI is running,
stale-file removal, retained user data, component opt-out and uninstall. Publication requires both
desktop installer jobs to pass and publishes their exact tested bytes.
The suite also launches the installed Start Menu shortcut and exercises owned
process controls through the private GUI interpreter without an initial console.

Mac tests launch the extracted native app and use its real embedded
resolver on both Intel and Apple Silicon. The functional CI matrix does not cover
all physical devices, mixed-DPI or multi-monitor configurations, accessibility
tools, or long-duration desktop sessions.
