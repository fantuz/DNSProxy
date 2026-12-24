# DNSProxy desktop GUI on macOS

## Open the native monitor

Starting with 4.16.0, **DNSProxy.app** runs on Intel and Apple Silicon
with macOS 15 or later, using SwiftUI and Charts. [Verify and extract the
matching archive](MACOS.md#download-and-start), move **DNSProxy.app** to
Applications and double-click it. No Homebrew, Python, administrator prompt
or system DNS change is required for the native monitor.

| Goal | Action | What happens on close |
| --- | --- | --- |
| Try the bundled resolver | Choose **Start resolver** (⌘R). Defaults are DNS on `127.0.0.1:5300`, metrics on `127.0.0.1:9090`, 256 cache entries and Cloudflare over HTTPS. | Stops the child process the window started |
| Watch an existing resolver | Enter its metrics port and choose **Connect to existing resolver** (⌘K). Only that port is used. | Disconnects without stopping the service |
| Inspect filtering or more diagnostics | Open the optional GTK window (⇧⌘A) after installing the packages below. | The separate GTK window manages its own session |

Use ⌘. to stop or disconnect before editing. DNS and metrics need distinct
ports in the range 1024–65535. A hostname change clears the previous bootstrap
IP. Supply the correct IP for that provider to avoid a system lookup of the
upstream hostname. Leave it blank for a numeric HTTPS host. Use an HTTPS URL
without credentials, query parameters, percent escapes or a fragment. The
resolver receives the endpoint as a command-line argument, so keep private
tokens out of the path too.

Starting the resolver does not route your Mac's traffic through it. To send
a test question to your chosen provider, run `dig @127.0.0.1 -p 5300 example.com A`.
For the separate console launcher (DNS port 5053), connect to its metrics
port 9090 instead of starting a second resolver with that port.

The window shows queries, cache hits, cache entries, upstream requests,
upstream failures and in-flight queries. A graph shows the last 60 query-rate
intervals after two valid readings. Only aggregate counters are displayed.
An unavailable listener clears stale values and the monitor retries. If a
new resolver exits, check both ports or connect to the running instance.

## Install the desktop dependencies

Only the advanced [shared GTK interface](DESKTOP-GUI.md) requires this step.
It is also the standard desktop for versions before 4.16.0.

Install Homebrew, then run:

```sh
brew install gtk4 pygobject3
```

Download the native DNSProxy archive matching the Mac's processor from release
4.10.0 or later and verify it against that release's `SHA256SUMS`. CI artifacts
also provide the archives with accompanying checksum files. Extract
the complete archive. Keep `gui/`, `dnsp-modern` and
`Start-DNSProxy-GUI.command` together. The archive's
own checksum manifest covers every included source module and launcher.

In 4.16.0 and later, select the advanced controls in **DNSProxy.app** or run
`open -n /Applications/DNSProxy.app --args --gtk`. The GTK monitor has its
own session. To observe the native resolver, connect to the same metrics
port. Existing GTK arguments such as `--demo` still choose GTK directly.
Use `--gtk --help` for the full GTK options. Versions 4.12.0 through 4.15.1
open GTK directly from Finder. From 4.15.1, both official Mac release
archives include a Developer ID signed app with a stapled Apple notarization
ticket. If macOS cannot verify that app, stop and
[check the signature and ticket](MACOS.md#download-approval-and-signing).

Earlier releases and ordinary CI builds lack Apple notarization. See
[first launch](MACOS.md#download-and-start) for those builds and scripts.
With any desktop archive, double-click **Start-DNSProxy-GUI.command**, or run
it in Terminal:

```sh
./Start-DNSProxy-GUI.command
```

The launcher finds Homebrew on PATH or in its usual Intel/Apple Silicon
locations, then selects a Homebrew Python able to import GTK 4, PyGObject and
Cairo. It does not replace system Python or change the user's global PATH.
If no compatible runtime is found, the launcher displays the dependency-install
command. DNSProxy.app tells you whether Homebrew is missing (launcher status 3)
or Homebrew has no Python that can load GTK 4 (status 4), lists the interpreters
it rejected and why, and offers to copy `brew install gtk4 pygobject3`.
`dnsp-gui-macos --diagnose` prints a report for a bug report; see
[If the app or a launcher will not open](MACOS.md#if-the-app-or-a-launcher-will-not-open).
Use a native Homebrew interpreter for the Mac's processor. With an Intel Python
translated by Rosetta on Apple Silicon, CPU time and process uptime are shown
as unavailable because the native clock conversion cannot be verified. Traffic,
resident memory and process controls remain available.

## Use the local resolver or connect to a service

The following controls belong to the advanced GTK interface.

Use **Resolver options…** and **Start resolver** to run a resolver owned by
that GUI window. The bundled executable is selected automatically.
**Stop launched resolver** stops that process. These actions do not install or
stop an existing launchd service or change system DNS.
Select nonconflicting local DNS and metrics ports when another resolver is
already running. A failed start, occupied port or missing executable is shown
in the GUI's diagnostics.

To observe an existing resolver, enable its loopback metrics listener with
`-m PORT` and connect to that port. For example:

```sh
./Start-DNSProxy-GUI.command --metrics-port 9090
```

The GUI's metrics requests stay on `127.0.0.1`; it does not expose a remote
management endpoint. Fields that cannot be inspected with the current user's
permissions are displayed as unavailable.

### Enable monitoring when installing the launchd service

The native helper accepts an explicit optional metrics port:

```sh
sudo ./dnsp-macos install --metrics-port 9090
```

An HTTPS upstream, numeric bootstrap IP and optional CA bundle remain supported:

```sh
sudo ./dnsp-macos install https://dns.google/dns-query 8.8.8.8 --metrics-port 9090
```

Omitting the option, or passing `--metrics-port 0`, keeps metrics disabled.
The metrics port must differ from the service's DNS port 53. The listener is
loopback only, and enabling it changes no adapter DNS settings. Existing
installations require explicit reconfiguration: restore any managed DNS state,
uninstall using the native helper and install again with the desired options.
See [service and reversible DNS integration](MACOS.md#persistent-launchd-service).

## Run from a source checkout

After building or obtaining a compatible native resolver, use:

```sh
tools/desktop-gui/dnsp-gui-macos --binary /absolute/path/dnsp-modern
```

The paths and arguments are passed directly, including paths containing spaces.
Use `--demo` for labelled synthetic data, or `--help` for connection and sampling
options. The application source remains shared with Linux and Windows.

## Native validation

The native macOS workflow runs on Intel and Apple Silicon runners. It checks
the C binaries' system-library dependencies, extracts the archive and verifies
its checksum manifest. After installing Homebrew GTK, it tests the packaged
launcher, native process adapters and real GTK interface against the bundled
resolver. CLI, launchd and protocol tests follow using the same extracted
executables. Before installing GTK, CI verifies the native window and
bundle signature with a system-only PATH. Run `bash scripts/test-native-macos.sh`
after building to exercise the real bundled resolver, observer disconnect,
port conflict and shutdown without changing system DNS. GTK scenarios use separate processes to satisfy AppKit's
application-lifetime requirements.

The workflow preserves screenshots, test results and Homebrew package versions
as `dnsp-macos-gui-evidence-ARCH` for 14 days. Launcher unit tests cover paths
with spaces, exact argv forwarding, compatible interpreter selection and clear
errors without requiring a Mac. Launchd acceptance also verifies the optional
metrics listener through real HTTP queries and rejects invalid/conflicting
metric port arguments before creating an installation.
