# Native macOS builds

Native archives from release 4.10.0 onward include an optional
[Homebrew desktop interface](MACOS-GUI.md), with shared Python source and a Mac
launcher. The native resolver and service helper do not require Homebrew.
See the [4.10.0 release notes](releases/4.10.0.md). To build on your own Mac
instead of downloading, see [Install with Homebrew](#install-with-homebrew).

DNSProxy uses the same C resolver on macOS, Linux and Windows. Native packages
are built separately for **Intel (x86-64)** and **Apple Silicon (arm64)**, with
**macOS 15 or newer** as the deployment target. Native CI uses macOS 15 for
Intel. Apple Silicon uses macOS 26 by default and macOS 15 on the
[first workflow retry](GITHUB-MAINTENANCE.md#apple-silicon-capacity-and-retry-policy).
Both Apple Silicon images run the same native checks. CI covers a subset of
supported macOS versions and Apple chips.

## Download and start

Open the [latest release's download table](https://github.com/fantuz/DNSProxy/releases/latest#downloads)
and choose your Mac's architecture. **About This Mac** shows either an Intel
processor or an Apple chip. Use `x86_64` for Intel or `arm64` for Apple Silicon.
Download `SHA256SUMS` from the same release as the file you choose.

- **Desktop monitor** — choose the DMG when available. It contains
  **DNSProxy.app**, its bundled resolver, the license and an Applications
  shortcut. Install the [Homebrew GTK runtime](MACOS-GUI.md).
- **Full archive** — choose the TAR.GZ for the same app plus both standalone
  tools, console launchers, source modules and guides. The command-line
  resolver and service helper work without Homebrew.

In Terminal, open the download directory and set `archive` to the exact
filename you downloaded, including `.dmg` or `.tar.gz`. Replace `VERSION` with
the version in your filename.

```sh
archive='dnsp-modern-VERSION-macos-arm64.tar.gz'
expected=$(awk -v f="$archive" '$2 == f {print $1}' SHA256SUMS)
actual=$(shasum -a 256 "$archive") && [ "${actual%% *}" = "$expected" ] && echo "Archive verified"
```

Proceed when you see **Archive verified**. For a DMG, check the
[image signature and ticket](#download-approval-and-signing), open the disk
image and drag **DNSProxy.app** to **Applications**. Eject the image and
launch the app from Applications. For a TAR.GZ, extract the archive and run
`shasum -a 256 -c SHA256SUMS` in the extracted folder to check individual files.

**First launch.** Starting with 4.15.1, official Intel and Apple Silicon
release downloads include a Developer ID signed and notarized **DNSProxy.app**.
For the desktop monitor, install the [GTK runtime](MACOS-GUI.md), move
the app to Applications and double-click it. If macOS cannot verify the
app, resolver or service helper, stop and [check the signatures and app
ticket](#download-approval-and-signing).

**Earlier releases and command scripts.** The separate `.command` launchers
are shell scripts. macOS can prompt for them individually, even on a
notarized release. For a verified script or older ad-hoc build you trust,
try opening it once, then follow [Apple’s per-item approval instructions](https://support.apple.com/en-us/102445#openanyway)
in **System Settings → Privacy & Security → Open Anyway**. A managed Mac
may require administrator approval.

For a damaged-file or malware alert, stop and verify a fresh official download.
If an app or launcher still will not open, see
[If the app or a launcher will not open](#if-the-app-or-a-launcher-will-not-open).

For the console resolver, double-click **Start-DNSProxy.command** in the extracted folder,
or run it in Terminal. It listens on **127.0.0.1:5053** and **[::1]:5053**, using
UDP and TCP, and forwards to Cloudflare over HTTPS. It enables 256 cache slots
and loopback metrics on port 9090. Ctrl+C stops the foreground process.

Test it from another terminal:

```sh
dig @127.0.0.1 -p 5053 example.com A
dig @::1 -p 5053 example.com AAAA
dig @::1 -p 5053 example.com AAAA +tcp
```

The native resolver and helper need no Homebrew installation, Rosetta or
third-party library downloads: the resolver links to Apple's system libcurl.
TLS and HTTP capabilities depend on the installed macOS libcurl;
`./dnsp-modern --version` reports them. HTTP/2 is
tested on both architectures. HTTP/3 is not guaranteed by these packages.
`BUILD-INFO.txt` records the source commit, architecture and build environment.
It also records the compiler profile and flags. Each executable contains only
its advertised native architecture; the build rejects Rosetta-translated shells.

## Install with Homebrew

Homebrew builds DNSProxy on your Mac from a published source revision.
The local build uses ad-hoc signatures and has no Apple ticket. The formula
needs Apple's Command Line Tools
(`xcode-select --install`) and macOS 15 or newer.

```sh
brew tap fantuz/dnsproxy https://github.com/fantuz/DNSProxy
brew install fantuz/dnsproxy/dnsp-modern
dnsp-modern -l 127.0.0.1 -p 5053 --bootstrap-address 1.1.1.1
```

The formula runs `scripts/build-macos.sh` at a release tag and a fixed commit, then
installs the resolver, the service helper and **DNSProxy.app** into Homebrew's
`libexec` directory. `dnsp-modern` is linked into your `PATH`. The desktop monitor
is optional and uses Homebrew's GTK runtime:

```sh
brew install gtk4 pygobject3
open "$(brew --prefix dnsp-modern)/libexec/DNSProxy.app"   # or run: dnsp-gui
```

To keep the resolver running in the background, start it as a Homebrew service:

```sh
brew services start dnsp-modern
brew services stop dnsp-modern
```

It runs as you, not as root, with the settings of **Start-DNSProxy.command**:
loopback addresses `127.0.0.1` and `::1`, UDP and TCP port **5053**, a 256-entry
cache, and metrics on port 9090. It starts at login and restarts after a crash. It
uses an unprivileged port and does not change your Mac's DNS settings. Its log is
`$(brew --prefix)/var/log/dnsp-modern.log`. For a system service on port 53 with
reversible DNS configuration, use [Persistent launchd service](#persistent-launchd-service)
with the packaged archive; the service helper is installed in `libexec` but not
linked into your `PATH`.

Run `brew update`, then `brew info fantuz/dnsproxy/dnsp-modern` to check what the tap offers. Use `brew upgrade fantuz/dnsproxy/dnsp-modern` once the version you want is available. The [formula](../Formula/dnsp-modern.rb) is pinned independently of the [latest GitHub download](https://github.com/fantuz/DNSProxy/releases/latest#downloads), and its update may still be under review. Use the verified native archive if you need the new release before the formula pin lands. `brew uninstall dnsp-modern` removes the formula installation.

CI builds the formula from its pinned tag and from each pull request's sources on
Apple Silicon and Intel, runs its test, and checks the app's signature and that
nothing is quarantined. The pull request build also opens the installed app through
LaunchServices, and it starts the background service and probes it. After each release
a workflow prepares the pin to it as a pull request
([how it works](GITHUB-MAINTENANCE.md#homebrew-formula-pin)). Maintainers can also
re-pin by hand with `python3 scripts/homebrew-pin.py pin vX.Y.Z-modern`.

## If the app or a launcher will not open

Match what you see. Each row assumes you verified the archive as described above.

| What you see | Why | What to do |
| --- | --- | --- |
| Apple cannot verify **DNSProxy**, **dnsp-modern** or **dnsp-macos** in a 4.15.1 or later release | macOS could not establish trust in the signed item | Check the [signatures and ticket](#download-approval-and-signing) and try a fresh official download. Stop if verification fails. If it succeeds but the alert persists, report the exact message |
| A warning about an older ad-hoc build or a separate `.command` launcher | macOS checks each downloaded item individually | For a verified item you trust, follow the [per-item approval steps](#download-and-start) |
| **DNSProxy is damaged and can't be opened** | An incomplete or altered download, or a copy macOS refuses to run | Download again, verify the checksum, then run `codesign --verify --deep --strict --verbose=2 /Applications/DNSProxy.app`. If the check fails, discard the copy. If it passes, the files match their signature and the refusal comes from Gatekeeper policy: report it with the details below |
| **You can't use this version of the application with this version of macOS**, or the Mac is not supported | macOS older than 15, or the archive for the other processor | Check **About This Mac** and use the matching archive. The packages require macOS 15 or newer |
| **DNSProxy could not open the desktop monitor** | The desktop screen needs Homebrew's GTK runtime. The alert says whether Homebrew is missing or none of its Pythons can load GTK 4, and **Copy Command** copies `brew install gtk4 pygobject3` | Run the command in Terminal, then open the app again. **Start-DNSProxy.command** runs the resolver without Homebrew |
| You installed with Homebrew and the app does not open | A Homebrew build is not quarantined, so Gatekeeper's first-launch alerts do not apply. The usual cause is the missing GTK runtime | Run `brew install gtk4 pygobject3`, then `dnsp-gui` in Terminal to see its output. From release 4.13.1, `dnsp-gui --diagnose` prints the report described below |
| The app bounces in the Dock and quits without a message | Something failed after the launcher chose a Python | Run the launcher in Terminal to see its output, as shown below |

<a id="approving-a-verified-folder-at-once"></a>

**Repeated alerts.** Keep the folder's quarantine information intact.
Removing it for the entire folder disables checks for every item. To inspect
the attributes macOS recorded for a particular app, run `xattr -l DNSProxy.app`.

**Collecting details for a report.** Run the launcher from Terminal. Inside the
app it is `DNSProxy.app/Contents/Resources/gui/dnsp-gui-macos`. In the extracted
folder it is `gui/dnsp-gui-macos`.

```sh
/Applications/DNSProxy.app/Contents/Resources/gui/dnsp-gui-macos --diagnose
```

The report lists the macOS version and processor, whether the app is quarantined
or running from a randomized Gatekeeper location, whether its signature seal
verifies, the bundled resolver version, the Homebrew installation, and each
Homebrew Python with the reason it could not load GTK 4. It contains file
paths, which can include your user name. Add the exact alert wording and the macOS
version when you [open an issue](https://github.com/fantuz/DNSProxy/issues).

## Port 53 and system DNS

The launcher uses port 5053 so it can be tested without changing the Mac's DNS
settings or taking over a system service. To use standard DNS port 53, first
check for a listener with `sudo lsof -nP -iUDP:53 -iTCP:53`. Then run explicitly:

```sh
sudo ./dnsp-modern -l 127.0.0.1 -l ::1 -p 53 --bootstrap-address 1.1.1.1 --cache-entries 256
```

## Persistent launchd service

From the extracted bundle, install the service explicitly:

```sh
sudo ./dnsp-macos install
sudo ./dnsp-macos status
```

Installation copies the two executables into `/Library/Application Support/DNSProxy`,
protects them against unprivileged writes, and registers system LaunchDaemons.
launchd owns port **53** on **127.0.0.1** and **::1**, for UDP and TCP, and passes
those sockets to the shared C resolver running as **nobody**. No user login is
required. The resolver uses HTTPS with a numeric upstream bootstrap address,
so it can start without using the Mac's DNS resolver. Installation does not
change any network service's DNS settings.

An optional upstream, numeric bootstrap address and CA bundle can be provided:

```sh
sudo ./dnsp-macos install https://cloudflare-dns.com/dns-query 1.1.1.1
# For private enterprise trust, add the path to your PEM CA bundle as a third argument.
```

Installation rejects existing installations, jobs or reserved log paths. Failed
startup rolls back files and jobs created by that installation attempt. Upgrade by
restoring DNS, uninstalling and installing the new bundle. This helper does not
perform unattended upgrades.

launchd restarts failed processes with a minimum 10-second throttle. Logs go to
`/var/log/dnsp-modern.log`; a root recovery job checks them every minute and
keeps a previous log of up to 4 MiB. The current log can exceed 4 MiB between
checks. Copy/truncate rotation can lose concurrent log lines at the boundary.

```sh
sudo ./dnsp-macos stop
sudo ./dnsp-macos start
sudo ./dnsp-macos uninstall
```

Stop and uninstall require restoring any saved DNS snapshot first. Commands are
serialized with a root-owned lock, and destructive commands verify the saved
job ownership record.

## Reversible DNS configuration

List the network services and select explicit UUIDs (names can change):

```sh
sudo ./dnsp-macos services
sudo ./dnsp-macos enable-dns YOUR-NETWORK-SERVICE-UUID
# Multiple Ethernet/Wi-Fi UUIDs can be supplied in the same transaction.
sudo ./dnsp-macos status
sudo ./dnsp-macos restore-dns
```

`enable-dns` tests real upstream DNS through both loopback families over UDP and
TCP, then arms recovery **before** changing DNS. It saves the configured DNS dictionary
for every selected service, including search domains and the absence of static
settings. Restoration returns an automatic/DHCP service to automatic mode; it
does not save DHCP's current DNS addresses as a new static configuration.

The snapshot is stored as root-only `dns-state.plist` under the installation
directory. A Pending transaction has a two-minute deadline. The recovery job
runs at boot and every minute, restoring expired Pending or unfinished Restoring
transactions. Failed post-change health checks attempt immediate rollback. An
Active transaction persists across reboots with the resolver service; a runtime
upstream outage does not silently switch to an unencrypted DNS provider.

`restore-dns` compares current settings to the saved Before/After values.
Administrator edits, removed services or write failures retain the snapshot and produce an
error instead of overwriting unrelated settings. Resolve the conflict/reconnect
the service, then retry `restore-dns`. Repeated `enable-dns` calls do not replace
the original snapshot. Do not delete the snapshot to bypass stop/uninstall guards.

Only enabled Ethernet and Wi-Fi services are supported. VPN, scoped/split DNS,
configuration-profile managed DNS and applications with their own DNS/DoH path
are outside this helper's support scope. macOS may retain supplemental resolvers;
inspect `scutil --dns` and verify the intended traffic path on your Mac. A profile
may reject or override changes; use the organization's management tools in that
case. The helper does not remove profiles or disable VPNs.

## Blocklists and allowlists

The native helper accepts `install --blocklist FILE --allowlist FILE` alongside
the existing upstream/bootstrap/CA arguments. It copies and validates policy
files for the unprivileged resolver. See [blocklists](BLOCKLISTS.md) for syntax,
DNSSEC behaviour, automatic reloads and the optional Python update helper.

## Download approval and signing

The v4.11.1 archives provide `.command` launchers. Starting with v4.12.0, the
archives also include **DNSProxy.app** for Finder. The app contains the desktop code and a copy of the
resolver, so it can be moved to `~/Applications` on its own. The desktop screen
uses the Homebrew GTK runtime. The console launcher works with the system
libraries already on the Mac. [Desktop setup](MACOS-GUI.md)

From release 4.15.1, the Intel and Apple Silicon TAR.GZ archives each include
three Developer ID signed components. Apple checks **DNSProxy.app**, the
standalone **dnsp-modern** resolver and the **dnsp-macos** service helper
together. Only the app has a stapled ticket for offline verification.
The standalone executables may need network access for macOS to check
their notarization status.

After [verifying the download](#download-and-start), use the checks for
your package. The `stapler` command requires Xcode.

**Disk image.** Each DMG also has a separate Developer ID signature and
stapled ticket. With `archive` set to the downloaded DMG filename, run

```sh
hdiutil verify "$archive"
codesign --verify --strict --verbose=2 "$archive"
xcrun stapler validate "$archive"
spctl --assess --type open --context context:primary-signature --verbose=2 "$archive"
```

After copying the app and ejecting the image, check the installed copy.

```sh
codesign --verify --deep --strict --verbose=2 /Applications/DNSProxy.app
xcrun stapler validate /Applications/DNSProxy.app
spctl --assess --type execute --verbose=2 /Applications/DNSProxy.app
```

**Full archive.** Check the extracted files before moving the app.

```sh
grep '^Signing:' BUILD-INFO.txt
codesign --verify --deep --strict --verbose=2 DNSProxy.app
codesign --verify --strict dnsp-modern
codesign --verify --strict dnsp-macos
xcrun stapler validate DNSProxy.app
spctl --assess --type execute --verbose=2 DNSProxy.app
```

For an official 4.15.1 or later download, expect successful signature
checks, a valid ticket and an accepted app assessment. If a check fails,
stop and verify a fresh official download. Older releases lack Apple
notarization. Ordinary CI, Homebrew and local builds use ad-hoc signatures
for integrity. The [signing pilot](APPLE-SIGNING.md#run-a-pilot) can produce
signed test packages with or without notarization. Check `BUILD-INFO.txt`
for the signing status when available.

**Interactive acceptance test.** On a clean Mac of each architecture,
download each candidate in Safari and verify the checksum. Test the
archive and the DMG separately. For the DMG, copy the app and eject the
volume before opening it. With the desktop dependencies installed, start and
stop its bundled resolver, then reopen the app. Record the version, CPU
architecture and any alert wording. CI checks LaunchServices startup and
app signatures separately. This test exercises a real downloaded copy.

## Build and validation

Install Apple's Command Line Tools (`xcode-select --install`), then run:

```sh
bash scripts/build-macos.sh
```

The release build retains `-O2`, explicitly selects the native architecture and
uses the system linker's dead-code stripping. Independent compiler jobs run in
batches of two. It does not use `-mcpu=native`, a newer Apple chip's instruction
set, fast-math or link-time optimization. The resolver is a single C translation
unit and uses system libcurl, without a separately compiled dependency tree.

For pull requests that change the Mac build scripts or native workflow, CI
compares the sequential `-O2` baseline with the release profile on the same
Apple Silicon runner. A first release build warms the toolchain. Each profile
then builds four times, with each taking the first position in two of the four
pairs. The reported medians cover compilation, linking, executable checks,
checksums and packaging. The report also records the first build separately,
all eight measured times, executable sizes, compiler identity and flags in
`macos-build-arm64.json`. The native workflow can also run this comparison
on manual request. Routine release jobs build the release profile once.
Protocol and GUI acceptance checks use the resulting release archive.

CI extracts and tests the exact archive on each native architecture. It checks
system-only dynamic dependencies, IPv4/IPv6 UDP/TCP, wildcard reply addresses,
DNS parsing, caching, failover, TLS certificate checks and HTTP/2 multiplexing.
The C callback and socket probes run too. The packaged launcher is started from
another directory and checked for dual-stack DNS and clean Ctrl+C shutdown.
Loopback aliases are added on the
disposable CI runner to exercise distinct client addresses; users do not need
those aliases for normal operation.

Native CI also installs the exact bundled helper and launchd service, verifies
unprivileged IPv4/IPv6 UDP/TCP HTTPS forwarding, restart after termination,
stop/start/uninstall, ownership guards and startup conflict rollback. The DNS
transaction engine is tested with injected preferences and real durable state
files (automatic/static settings, partial writes, failed health checks, external
edits and unavailable services). The real SystemConfiguration backend is read on
each runner, but CI does **not** change the runner's live adapter DNS or reboot it.
Actual adapter DNS changes, sleep/wake, reboot, Wi-Fi/Ethernet switching and
interactions with local VPNs or configuration profiles require validation on
the target Mac; these conditions are not covered by the CI fixtures.
