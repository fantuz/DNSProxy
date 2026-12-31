# Metrics and observability

[← All guides](README.md) · [Project page](../README.md)

## On-demand status report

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

## Logs and Prometheus metrics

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

## Optional Linux desktop monitor

The Linux package provides the shared GTK 4 desktop interface. It displays live
`dnsp-modern` statistics and retains the last valid values during slow or failed
scrapes, with a **No fresh data** indication. The overview includes query-rate
and latency histories, sampled QPS/load peaks, lifetime latency maxima, upstream
HTTP/1/2/3 counters, cache and filtering statistics, and available process CPU,
memory and uptime measurements. The instance picker selects among readable
resolvers; service state is read separately from the service manager. The
window follows your language in [ten languages](DESKTOP-GUI.md#languages).

Startup settings distinguish explicit arguments from defaults when the process
command line is readable. Grouped options configure a separate resolver owned
by the GUI; diagnostics show its bounded recent output. Existing services and
system DNS retain their independent configuration. The GUI runs as an ordinary
desktop user and reads the loopback metrics endpoint. The C resolver has no
dependency on the graphical interface.

![Linux GUI with real local CI query activity and separated panels](images/linux-gui-poc-live-activity.png)

The Linux monitor above shows local DNS traffic during an automated test.
**Preferences → Appearance** switches between Dark, Light and System.
See the [Linux preview](LINUX-GUI.md#preview) for the Light theme and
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
belong only to the optional GUI package. See the [installation guide](../packaging/README-packaging.md#optional-linux-desktop-package).
X11 is tested in GitHub CI on Linux x86-64 and ARM64; native Wayland operation is
outside the automated desktop qualification. See the [Linux GUI guide](LINUX-GUI.md) for the startup-options
preview, counter definitions, polling limits and troubleshooting.

## Desktop validation scope

Automated desktop tests cover X11 on Linux and native windows on Windows and
macOS. Native Wayland, mixed-DPI and multi-monitor operation require separate
qualification. Functional tests establish bounded sampling and history storage;
they do not establish a general GUI-overhead bound for every workload.
