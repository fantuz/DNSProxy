# DNSProxy desktop GUI on macOS

## Open the native monitor

Starting with 4.16.0, **DNSProxy.app** runs natively on Intel and Apple
Silicon with macOS 15 or later, from one universal download. Both the DMG
and TAR.GZ include the same SwiftUI monitor with Charts and a bundled
resolver. All controls run without Homebrew, GTK or Python. Using the monitor
requires no administrator privileges and leaves your Mac's DNS settings
unchanged.

[Download a format and verify its checksum](MACOS.md#download-and-start).
Then install the app from one of the two formats.

- **DMG** — Open the image, drag **DNSProxy.app** to **Applications**, eject
  the image and double-click the installed app. No separate archive is needed.
- **TAR.GZ** — Extract the full archive into a fresh folder. Double-click
  **DNSProxy.app** there or copy it to **Applications**. This download also
  includes the standalone tools and both `.command` launchers.

| Goal | Action | What happens on close |
| --- | --- | --- |
| Try the bundled resolver | Choose **Start resolver** (⌘R). Defaults are DNS on `127.0.0.1:5300`, metrics on `127.0.0.1:9090`, 256 cache entries and Cloudflare over HTTPS. | Stops the child process the window started, unless you chose to [keep it running](#keep-the-resolver-running) |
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

## Saved settings

The resolver settings are kept between launches: both ports, the upstream
and bootstrap addresses and everything under **Resolver options**. They are
saved when you apply the options, when you start the resolver and when you
quit with settings that would start. A half-typed or invalid field never
replaces the last good set.

- The settings live in the app's own preferences for your account
  (`~/Library/Preferences/io.github.fantuz.DNSProxy.plist`). They hold the
  provider URLs and the paths of chosen list and CA files, and no credential:
  the editor rejects URLs with user names, queries or fragments.
- Every restored value is validated again before a start. A damaged or
  hand-edited preference shows the usual settings warning or falls back to
  the built-in values. It never bypasses a check.
- **Restore all defaults** in **Resolver options** puts every setting back in
  the editor. Nothing changes until you choose **Validate and apply**. To
  remove everything the app saved, quit it and run
  `defaults delete io.github.fantuz.DNSProxy`.
- A demo (`--demo`) or a read-only session opened with `--metrics-port`
  neither reads nor changes the saved resolver settings.

## Keep the resolver running

By default the window is the whole app: closing it stops the resolver it
started and quits. **Background and startup**, below the sampling controls,
changes that. Each choice applies at once and all four start off.

| Choice | What it does |
| --- | --- |
| Keep running in the menu bar when the window closes | Closing the window leaves the app and its resolver running. A menu bar item shows the state and offers **Open DNSProxy**, **Start** or **Stop resolver** and **Quit**. Quit stops the resolver the app started. |
| Start the resolver when DNSProxy opens | Starts the bundled resolver with the saved settings as soon as the app opens. Invalid settings start nothing. Launches with `--demo`, `--metrics-port` or `--pid` never start it. |
| Open DNSProxy at login | Registers the app as a login item for your account through macOS. It also appears, and can be turned off, under **System Settings › General › Login Items**. Install the app in **Applications** first. |
| Notify me if the resolver stops or fails over | Asks macOS for permission, then posts a notice when the resolver exits on its own, or when queries start going to the backup provider. |

- Together the first three give a resolver that is running after login
  without a window in the way. It still runs as your user on the unprivileged
  DNS port you chose and leaves the Mac's DNS settings unchanged. For a
  system service on port 53 use the [launchd service](MACOS.md#persistent-launchd-service).
- The menu bar item is present only while the first choice is on. It shows
  the state and the DNS port, never a query, provider address or file path.
- Notices carry fixed text only. A stop you asked for is not reported.
  Failover notices are skipped while delayed parallel requests are on, because
  the backup is then used routinely, and are limited to one per ten minutes.
- The events in the session log also go to the macOS unified log. Read them
  with `log show --last 1h --predicate 'subsystem == "io.github.fantuz.DNSProxy"'`.
  They are the same normalized lines as in **Diagnostics**: no resolver
  output, query name, URL or path.

## Languages

The monitor follows the language order under **System Settings › General ›
Language & Region**. It is available in English, French, German, Italian,
Spanish, Simplified Chinese, Turkish, Russian, Japanese and Greek. To choose a language
for DNSProxy alone, add the app under **Language & Region › Applications**.
With any other language first, the monitor shows the next listed language it
has, or English.

- Translated: the window, the resolver options with their checks and
  warnings, the menu bar item and the notices. macOS translates its own
  menus, file panels and dialogs.
- English in every language: the session log and the unified log, exported
  snapshots, `--help` and `--diagnose`, so a report reads the same whoever
  sends it. The one exception is a rejected setting, whose message is logged
  as shown. Protocol names, DNS reply codes and file paths stay as written.
- The translations were produced by machine and have not yet been reviewed
  by native speakers or checked in a running window. Corrections are welcome.
  Each language is one file, `tools/native-macos/Strings.<language>.swift`,
  with the English text on one line and its translation on the next. Run
  `python3 tests/test_macos_localization.py` after a change. It checks that
  every language has every text, with the same values, numbers and technical
  terms. It cannot judge wording.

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
  start disabled. TLS certificate checks remain enabled. The app asks its
  bundled resolver whether the system libcurl can use HTTP/3. Where it
  cannot, **Prefer HTTP/3** is unavailable and says so, instead of letting
  the next start fail.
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
Of these, only appearance is saved between launches. The resolver settings
are [saved separately](#saved-settings).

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
conflict, observer disconnect, recovery and shutdown. They also cover saved
settings in a private preferences suite, the HTTP/3 check against the bundled
resolver, stop notices, automatic start and the lookup of every translation
in each language. These tests leave the
Mac's adapter DNS settings and your own preferences unchanged. Follow the [Mac verification guide](MACOS.md#download-approval-and-signing)
for the official downloads.
