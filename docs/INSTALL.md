# Install DNSProxy

[← All guides](README.md) · [Project page](../README.md)

Pick a download for your system, check it and start the resolver. Each
platform has a full guide: [Windows](WINDOWS.md), [macOS](MACOS.md),
[Linux packages](../packaging/README-packaging.md) and the
[container image](CONTAINERS.md).

## What a release contains

The optional [desktop interface](DESKTOP-GUI.md) displays startup settings,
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

[Windows setup guide](WINDOWS.md)
· [macOS setup guide](MACOS.md)
· [Linux installation guide](../packaging/README-packaging.md)
· [Debian 13 slim container guide](CONTAINERS.md)

## Container

A [Debian 13 slim OCI image](CONTAINERS.md) packages the same C resolver
for Linux AMD64 and ARM64. It runs without root privileges inside the container,
supports read-only operation and publishes both UDP and TCP DNS ports. The guide
covers Docker/Podman, Compose, blocklists, health checks and release images on GHCR.

## Windows

On the release page, choose **Portable ZIP** in the Windows row. Extract the
entire archive and double-click **Start-DNSProxy.cmd**. Keep `dnsp-modern.exe`,
its DLLs and the certificate bundle together. The native Windows build uses the
same C resolver as Linux; the setup guide covers service installation,
Administrator options, DNS adapter configuration and rollback.
The [standard setup EXE](WINDOWS.md#standard-setup-installer) adds Windows Apps
and Start Menu entries, with optional configurable Windows service registration.
The Windows guide distinguishes resolver/service setup, bundled desktop setup,
portable ZIPs and CI artifacts.

## macOS

On **macOS 15 or later**, one universal download runs natively on
**Apple Silicon** and **Intel** Macs. [Verify it against `SHA256SUMS`](MACOS.md#download-and-start).
From [4.16.0](releases/4.16.0.md), both formats include the same
[native SwiftUI monitor](MACOS-GUI.md). Filtering, failover, charts
and diagnostics all work without Homebrew, GTK, Python or Rosetta. The app
keeps your resolver settings between launches and can stay in the menu bar
with the resolver running after its window closes. It follows your Mac's
language in [ten languages](MACOS-GUI.md#languages).

- **DMG** — Open the disk image, drag **DNSProxy.app** to **Applications**
  and eject the image. Open the app to start its bundled resolver on port
  **5300** or monitor an existing resolver.
- **TAR.GZ** — Extract the full archive into its own folder for the app,
  standalone resolver, service helper and launchers. **Start-DNSProxy.command**
  starts the console resolver on port **5053**.

Starting with [4.15.1](releases/4.15.1.md), the release app, resolver and
service helper are signed with Developer ID and submitted together for Apple
notarization. The app carries a stapled ticket. From 4.16.0 the DMG also
has its own signature and stapled ticket. See the [Mac guide](MACOS.md#download-approval-and-signing)
for verification, earlier releases and local builds.

### Homebrew

To [build with Homebrew](MACOS.md#install-with-homebrew), run
`brew tap fantuz/dnsproxy https://github.com/fantuz/DNSProxy` and
`brew install fantuz/dnsproxy/dnsp-modern`. The tap may lag behind the latest download while a new formula pin is tested. [Check the version Homebrew offers](MACOS.md#install-with-homebrew).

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
[packaging/README-packaging.md](../packaging/README-packaging.md) for details.
