# `dnsp-modern`: persistent DNS-over-TCP sessions

`dnsp-modern` accepts conventional DNS-over-TCP messages, each prefixed by a
2-byte network-order length. It **keeps the client TCP connection open after a
response**.
This is independent of the persistent upstream libcurl/DoH connection pool.

## Protocol behavior

- Multiple complete requests can be sent sequentially over a single TCP connection.
- Coalesced / pipelined requests are accepted and dispatched **in parallel**. A
  session may have up to **four outstanding queries**: sent upstream, or answered
  with the reply not yet written. Each reply is written **as soon as it
  completes**, so replies can be **out of request order**, as RFC 7766 section
  6.2.1.1 permits. Clients must match replies to queries by DNS ID.
- A frame whose ID matches an outstanding query is **held back** until that reply
  has been written, so a client that reuses an ID still receives its replies in
  order and never has two queries with the same ID in flight.
- When a session is at its limit, one complete frame waits in the proxy and the
  remaining pipelined bytes stay in the kernel receive buffer, providing
  backpressure.
- Queries beyond a session's first only start while the shared upstream pool is
  below three quarters of its 128-query limit (96), so a few pipelining clients
  cannot starve UDP queries and other TCP sessions. This does not apply to a
  session's first outstanding query.
- The proxy allocates space for a request body after reading its length and for
  each reply when it completes. It releases each buffer as soon as its frame is
  submitted or sent, or when the session closes. At most four replies are queued
  per session, so a client that stops reading holds at most four buffers until
  the response write deadline closes it.
- A pipelining session with high upstream latency now completes in roughly the
  slowest query rather than the sum of all of them. Multiple TCP clients and UDP
  queries use the same bounded, asynchronous HTTP/2 upstream pool.
- Client write-half-closes (`shutdown(SHUT_WR)`) are supported: a client may send
  its final query and continue reading the corresponding response(s).
- Abrupt disconnects (including TCP resets) cancel every outstanding upstream
  request associated with that client, freeing the in-flight slots.
- Empty or malformed TCP frames and incomplete frames at EOF close the client
  connection. DNS error responses (e.g. SERVFAIL on upstream errors) do not
  automatically close an otherwise healthy TCP session.

## Configuration

```sh
./dnsp-modern -l 127.0.0.1 -p 5300 -m 9153 \
  --tcp-idle-ms 15000 \
  -s https://cloudflare-dns.com/dns-query
```

Both TCP settings accept **100–600000 milliseconds** and default to **15000**.

- `--tcp-idle-ms` limits the wait for the next query after accepting the
  connection or writing a response. `--doh-timeout-ms` controls the upstream
  deadline while a complete query is in flight; its default is 3000 milliseconds.
- `--tcp-io-ms` sets the maximum time to assemble a DNS frame from its first
  byte and, independently, to send a queued response. Partial reads and writes
  do not extend these deadlines.

An expired connection may be closed without notice. Clients must be able to
reconnect.

The current implementation is intended for trusted/local networks. It is not
hardened for use as a public DNS resolver: no per-client request rate limits
and no DNSSEC validation. The existing limits of 128 TCP clients and 128 active
upstream queries remain in effect.

## Metrics

With `-m 9153`, inspect `http://127.0.0.1:9153/metrics`:

| Metric | Meaning |
| --- | --- |
| `dnsp_tcp_connections_accepted_total` | TCP client connections accepted |
| `dnsp_tcp_connections_closed_total` | TCP client connections closed |
| `dnsp_tcp_keepalive_queries_total` | Queries after the first on a reused TCP client connection |
| `dnsp_tcp_pipeline_buffered_total` | Complete frames held back because the session was at its limit, the shared pool was under pressure, or the ID was still outstanding |
| `dnsp_tcp_half_closes_total` | Client write-side EOFs observed |
| `dnsp_tcp_idle_timeouts_total` | Client connections closed by the idle timer |
| `dnsp_tcp_io_timeouts_total` | Client connections closed by a frame assembly or response write deadline |
| `dnsp_tcp_cancelled_upstream_total` | In-flight upstream queries cancelled when their TCP client is closed |
| `dnsp_tcp_clients` | Currently open TCP client connections (existing gauge) |
| `dnsp_queries_inflight` | Currently active upstream requests (existing gauge) |

All counters are process-local and reset when the process restarts. An HTTP/2
upstream connection-reuse counter is **not** evidence of TCP client reuse;
measure the two concepts separately.

## Local regression tests

```sh
make -f modern.mk modern-check

# Optional sanitizer run:
make -B -f modern.mk dnsp-modern \
  CFLAGS='-O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer'
make -f modern.mk modern-check
```

The integration suite covers sequential TCP requests, pipelined/coalesced
requests, parallel dispatch, replies overtaking a slow query, held-back reused
IDs, the per-session and shared-pool limits, client write-half-close,
fragmented framing, idle expiry, invalid idle settings, abortive disconnect
cancellation of every outstanding query, and concurrent persistent sessions,
alongside the existing UDP/EDNS/DoH tests.
