# Build, test and run

[← All guides](README.md) · [Project page](../README.md)

On Ubuntu or Debian:

```bash
sudo apt-get update
sudo apt-get install -y build-essential pkg-config libcurl4-openssl-dev python3 dnsutils
make
make modern-check
```

Tests probe IPv6 loopback over UDP and TCP at runtime. If IPv6 is disabled
(for example with `ipv6.disable=1`), IPv4 tests still run and IPv6-only cases
report a skip. The compiled resolver retains IPv6 support for deployment on
other hosts; requesting an unavailable listener with `-l ::1` remains an error.
To require IPv6 coverage, as CI does, run:

```sh
DNSP_REQUIRE_IPV6=1 make modern-check
```

CI also tests IPv4-only operation in an isolated Linux network namespace and
checks that requiring IPv6 there fails with a clear diagnostic.

With Clang and its sanitizer runtime installed, `make modern-fuzz` runs the
DNS wire and HTTP cache parser fuzzer for 30 seconds. Set `FUZZ_SECONDS` for
longer runs.

Run as an unprivileged process; UDP and TCP DNS both listen on port 5300:

```bash
./dnsp-modern -l 127.0.0.1 -p 5300 \
  -s https://cloudflare-dns.com/dns-query -m 9153
```

Do not replace your system resolver or bind port 53 until the proxy is tested.
DNS UDP/TCP listeners accept IPv4 or IPv6 addresses; repeat `-l` to enable both. Metrics always
bind **127.0.0.1** regardless of `-l`.

## Quick tests

See [deployment checks](OPERATIONS.md) for protocol troubleshooting and
the coverage of each test suite.

With the proxy running, open a second terminal. Check a UDP query, a TCP query,
and an EDNS query that requests DNSSEC records.

```sh
dig @127.0.0.1 -p 5300 example.com A
dig @127.0.0.1 -p 5300 +tcp example.com AAAA
dig @127.0.0.1 -p 5300 +dnssec +bufsize=1232 example.com DNSKEY
```

**Compare the proxy with direct DoH.** Install `dnsperf` with DoH support
(`sudo apt install dnsperf` on Debian 13). The same queries go through the
local UDP listener and directly to the Cloudflare DoH upstream, at up to 20
queries per second for five seconds per run.

```sh
queries=$(mktemp)
printf '%s\n' 'example.com A' 'example.net AAAA' 'example.org MX' > "$queries"

dnsperf -m udp -s 127.0.0.1 -p 5300 -d "$queries" -l 5 -Q 20 -q 10
dnsperf -m doh -s 1.1.1.1 -p 443 -d "$queries" -l 5 -Q 20 -q 10 \
  -O doh-uri=https://cloudflare-dns.com/dns-query -O doh-method=POST

rm -f "$queries"
```

Compare completed and lost queries, response codes, and average latency.
These runs compare two end-to-end paths with different client transports and
connection setup. The rate cap makes this a smoke test. For a Google baseline,
point the proxy upstream at `https://dns.google/dns-query` and use that URI and
`-s 8.8.8.8` in the direct `dnsperf` command.

**Query a DoH URL with `curl`.** An RFC 8484 GET puts the base64url-encoded DNS
wire query in `?dns=`. This example asks Cloudflare for `example.com A`, prints
the HTTP response headers, and saves the binary answer to `doh-answer.bin`.
Google's separate JSON endpoint returns a readable answer for the same query.

```sh
curl -fsS -D - -o doh-answer.bin -H 'Accept: application/dns-message' \
  'https://cloudflare-dns.com/dns-query?dns=AAABAAABAAAAAAAAB2V4YW1wbGUDY29tAAABAAE'

curl -fsS 'https://dns.google/resolve?name=example.com&type=A'
```

Both HTTPS requests go directly to the upstream providers. To see what the
local proxy handled, run `curl -fsS http://127.0.0.1:9153/metrics` if it was
started with `-m 9153`.

## Supported executable

`make` builds `dnsp-modern`, the executable shipped in DNSProxy releases.
The [legacy guide](README-legacy.md) links to the retired `dnsp-h2`
source and preserves the original CLI examples.

`dnsp-modern` supports **persistent DNS-over-TCP client sessions**, ordered
sequential/pipelined messages, and an adjustable `--tcp-idle-ms` timeout. See
[the TCP session documentation](TCP_SESSIONS.md) for behavior, limits,
metrics and tests.
