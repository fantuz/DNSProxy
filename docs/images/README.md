# Screenshots on the project page

[← All guides](../README.md) · [Project page](../../README.md)

The [project page](../../README.md) shows three screenshots of the GTK 4
desktop monitor and two details cut from the first one. The three are captures
of the window alone, 1120 × 920 pixels. They were last refreshed on 2026-12-24.

| File | What it shows | Data |
| --- | --- | --- |
| `linux-gui-poc-live-activity.png` | **Overview** in Dark mode with the **Live** indicator: query rate, peak rate, satisfied queries, mean upstream time and the two charts. | A local `dnsp-modern` answers test queries on loopback. The rates describe that short run. |
| `linux-gui-poc-demo-startup-options.png` | **Startup options** in Dark mode: each resolver setting as a read-only On/Off control. | Demo mode. All values are synthetic and no DNS request or listener is created. |
| `linux-gui-poc-demo-overview.png` | **Overview** in Light mode with sampling paused. | Demo mode, synthetic values. |
| `monitor-controls.png` | The action strip: status pill, **Pause**, **Refresh now**, **Resolver options…**, **Start resolver**, **Stop launched resolver** and **Monitoring connection**. | A crop of `linux-gui-poc-live-activity.png`, no other change. |
| `monitor-charts.png` | The tab row, the four headline tiles and the two charts. | A crop of `linux-gui-poc-live-activity.png`, no other change. |

## How they were made

The GTK tests in `tests/test_gui_gtk.py` open the monitor on a virtual X11
display. When `GUI_SCREENSHOTS` names a folder, they save a capture of the
window with ImageMagick `import` after each scenario. The
[Linux desktop monitor workflow](../../.github/workflows/dnsp-linux-gui-poc.yml)
runs them under Xvfb on Ubuntu and publishes the captures as a CI artifact.
The three files here were copied from such a run and renamed.

To take them yourself, with `xvfb`, `dbus-x11` and `imagemagick` installed:

```sh
make dnsp-modern
GUI_SCREENSHOTS="$PWD/dist/gui-screenshots" GDK_BACKEND=x11 GSK_RENDERER=cairo \
  dbus-run-session -- xvfb-run -a -s '-screen 0 1280x960x24' \
  /usr/bin/python3 tests/test_gui_gtk.py
```

The names and addresses in these captures are test fixtures on loopback. No
client data appears in them.

## What is not shown yet

There is no screenshot here of the Mac app or of the Windows setup wizard.
The language captures that the GTK tests save for each of the ten languages
are not in the repository either. See [Desktop interface](../DESKTOP-GUI.md)
and [Mac app](../MACOS-GUI.md) for what those windows contain.
