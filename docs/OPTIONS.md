# `dnsp-modern` options

[← All guides](README.md) · [Project page](../README.md)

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

## Optional upstream HTTP/3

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
more queries to the backup; use resolvers with equivalent DNS views and policies. See [upstream failover](UPSTREAM_FAILOVER.md) for
eligible requests, failure policy, and per-endpoint metrics.

Check the active deadlines in the [on-demand status report](METRICS.md#on-demand-status-report).
For systemd overrides, see the [packaging guide](../packaging/README-packaging.md).

The bundled [HTTP/2 benchmark](../bench/README.md) measures concurrent streams,
QPS, latency percentiles, CPU and RSS on local test servers.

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

## Optional domain filtering

Optional domain/hosts blocklists and allowlists are available with `--blocklist`
and `--allowlist`. Filtering covers UDP/TCP and all supported IN/ANY-class query types,
checks reachable aliases, and reloads lists in the background while keeping the
previous rules on failure. See [domain filtering and safe updates](BLOCKLISTS.md)
for reply modes, DNSSEC behaviour, packaged-service setup and CI performance comparisons.
