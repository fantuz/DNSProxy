# Architecture and protocol scope

[← All guides](README.md) · [Project page](../README.md)

With `--edns-padding`, the proxy appends zero-filled EDNS Padding to unsigned
queries with a final EDNS(0) OPT record. Queries that already carry Padding,
use message signatures, lack a suitable OPT record, or would exceed the DNS
message limit pass through as sent. The proxy removes response padding from an
unsigned final EDNS(0) OPT when it added the request padding itself.
[RFC 8467](https://www.rfc-editor.org/rfc/rfc8467.html#section-4.1)

Padding does not anonymize a query, and its default setting remains off.

## Client subnet and cookies

An EDNS Client Subnet option ([RFC 7871](https://www.rfc-editor.org/rfc/rfc7871.html))
tells the upstream operator which network the client is on, and a DNS Cookie
([RFC 7873](https://www.rfc-editor.org/rfc/rfc7873.html)) is a stable identifier that
repeats across queries. A DoH upstream is authenticated by TLS, so neither helps
resolution. By default the proxy removes both from every unsigned query whose final
record is an EDNS(0) OPT, before the cache, coalescing, failover and padding rules
see it, and counts them in `dnsp_edns_options_stripped_total`. Other options pass
through unchanged.

Use `--forward-ecs` to keep client subnet options, for example when a trusted
upstream should choose a nearby CDN node for your clients. Cookies are still removed.
A query that keeps an ECS option is not cached, because its answer can depend on the
subnet. A query with a signature (TSIG or SIG(0)) or with records after the OPT is
forwarded as sent, since rewriting it would break the signature or the layout the
parser verified.

Because the options are gone, a query that carried only a cookie or a subnet option
is cached and replayed to a backup like any plain query. DNSProxy still does not
replay a query that carries any other option to a backup.

The optional HTTPS-only `--doh-zero-id` follows the
[RFC 8484 transaction ID recommendation](https://www.rfc-editor.org/rfc/rfc8484.html#section-4.1)
for unsigned, single-question IN queries with no additional records other
than an empty OPT. The client gets its original ID back. Signed queries and
option-bearing queries are not rewritten. DoH still uses POST, not GET.

```mermaid
flowchart LR
    Client["DNS client"] -->|"UDP or TCP"| Request["Validate DNS query"]
    Request --> Loop["poll event loop and libcurl"]
    Loop <-->|"DoH over TLS"| Upstream["Upstream resolver"]
    Loop --> Reply["Validate reply and apply UDP size limit"]
    Reply -->|"UDP or TCP"| Client
```

- Binary DNS wire packets arrive over UDP or framed DNS-over-TCP.
- DoH requests use a persistent libcurl multi manager; libcurl socket and timer
  callbacks are integrated into the main `poll()` event loop.
- The default HTTPS preference is HTTP/2 with HTTP/1.1 fallback. Operators can
  opt in to HTTP/3 where the linked libcurl and upstream support it. The HTTP
  version counters report the protocol used for each response.
- Outstanding upstream requests, TCP client slots, and response sizes are
  bounded; upstream requests have connection and overall timeouts.
- Incoming DNS packets and upstream HTTP status, `Content-Type`, transaction ID,
  question and DNS record boundaries are validated before replies are sent.
- The IPv4 UDP listener accepts up to 65,507 bytes per datagram. TCP and the
  DoH wire body accept DNS messages up to 65,535 bytes. DNS/TCP carries a
  two-byte length prefix outside that limit. Name compression pointer walks
  are bounded across each message. Compressed names cannot read the TTL bytes
  the proxy may age. The UDP receive loop yields after 32 datagrams or after
  reaching 64 KiB of wire data, whichever comes first.
- On an IPv4 wildcard bind, Linux packet information preserves the local
  address for UDP replies, including cache hits and coalesced replies.
- UDP replies are limited to 512 bytes without EDNS. With EDNS, the client's
  advertised size is clamped between 512 and `--udp-reply-max` (default 1232).
  Larger replies use `TC=1` for TCP
  retry. The input and reply limits are independent.
- DoH transports arbitrary QTYPEs and QCLASSes in standard DNS QUERY messages.
  Unknown record types and well-framed EDNS options are relayed as opaque
  data. The upstream resolver determines the actual answer and supported EDNS
  versions. DNSSEC records and flags pass through. The proxy keeps the original
  DNS transaction ID and supports questionless exchanges such as DNS Cookie
  negotiation when the upstream implements them.
- Query format errors receive `FORMERR` when the DNS header is available.
  AXFR, IXFR and unsupported opcodes receive `NOTIMP`. This service forwards
  single DNS exchanges. The upstream handles DNSSEC validation.
- A persistent TCP session accepts pipelined queries, runs up to four of them
  in parallel and writes each reply as it completes, so replies can arrive out
  of request order ([RFC 7766](https://www.rfc-editor.org/rfc/rfc7766#section-6.2.1.1));
  clients match them by ID. A query that reuses the ID of one still outstanding
  waits for it, so such clients stay in order. DNS/TCP has 128
  connection slots. Set `--tcp-max-per-source` for clients sharing an IPv4 address
  or IPv6 /64.
  With 96 or more open connections, the idle timeout is capped at 3 seconds.
  Partial frame reads and response writes keep their separate I/O deadlines.

The client-to-proxy DNS leg is not encrypted merely because the upstream DoH
connection is encrypted. Do not bind the proxy to an untrusted interface.

DNSProxy reduces record TTLs in unsigned replies by the greater of the age
implied by the HTTP `Date` and the HTTP `Age` plus upstream transfer time.
This applies from the first reply, even with the answer cache disabled.
TTL adjustments use whole elapsed seconds and preserve EDNS OPT fields.

## Client access and fairness

By default the proxy answers every client that can reach a listener. To limit
that, repeat `--allow-client` once per network, for example
`--allow-client 192.168.1.0/24 --allow-client 2001:db8:10::/48 --allow-client 127.0.0.1`.
Once any network is listed, everything else is refused: UDP datagrams are dropped
without a reply, so an exposed instance does not confirm itself to scanners or
answer spoofed sources, and TCP connections are closed right after `accept`.
Loopback is not added implicitly, so list `127.0.0.0/8` and `::1` if local tools
or a container health check query the proxy. IPv4 and IPv6 networks are matched
independently, bits after the prefix in an argument are ignored, and an
IPv4-mapped IPv6 peer is judged as IPv4. The list applies to the DNS listeners,
not to the loopback-only metrics port. The startup warning for a listener beyond
loopback (`event=dns_exposure`) now includes `allow_clients=N`, the number of listed
networks. `dnsp_client_denied_total{transport}`
counts refusals and `dnsp_client_acl_networks` shows how many networks are active.

Independently of the list, one IPv4 address or IPv6 /64 may hold at most 96 of the
128 shared request slots (`--max-inflight-per-source`; parallel backup attempts
count), so a noisy or looping client cannot starve the others. Cache hits,
blocked names and coalesced UDP queries use no slot. Past its share, a query is
answered `SERVFAIL` at once and counted in
`dnsp_queries_source_limited_total{transport}`; a completely full pool is still
reported as `dnsp_overload_total`. Raise the limit for many clients behind one NAT
address, or set it to 128 to disable the per-source share.

There is no per-client response-rate limiting. Keep the proxy on loopback or a
trusted network and use `--allow-client` or your firewall for anything wider.
