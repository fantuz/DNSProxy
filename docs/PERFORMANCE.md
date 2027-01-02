# Performance

[← All guides](README.md) · [Project page](../README.md)

Measured comparisons with other DoH forwarders and with the Rust
feasibility port. Each figure belongs to the versions and the run named
next to it.

## Performance against other DoH forwarders

The [Linux HTTP/2 comparison](benchmarks/linux-doh-2026-11-27/README.md)
measures DNSProxy 4.11.1, AdGuard dnsproxy v0.86.0 and dnscrypt-proxy 2.1.21
with 1, 8 and 32 concurrent UDP clients. It includes throughput, tail latency,
CPU and resident memory, raw measurements and a command to repeat the test.
At 32 clients, median throughput was 2,752, 3,049 and 2,772 queries/s
respectively. DNSProxy used 10.9 MiB resident memory at that load. This run dates from
2026-11-27; later DNSProxy releases (4.12.0 onward) and AdGuard dnsproxy v0.87.x have not
been re-measured, so treat the figures as a snapshot of the versions named above.

With one uncached query outstanding, DNSProxy had the highest median throughput
(520 queries/s) and a p95 of 2.39 ms. A single PC can issue several lookups at
once. Choose the row that matches your outstanding queries, and account for cache
hits and upstream network time when comparing with your desktop. With 16 names
already cached and 32 clients, DNSProxy served 123,410 queries/s at 0.68 ms p99.
No timed warm queries reached the upstream. [Warm-cache comparison](benchmarks/linux-doh-2026-11-27/README.md#warm-cache-comparison)

A separate Ubuntu run includes the built-in `systemd-resolved` stub and its
plain UDP upstream. At 32 clients DNSProxy and the OS stub served 107,748 and
31,296 cached queries/s. On misses the same paths reached 2,681 over DoH and
10,439 over UDP. Direct UDP reached 19,362 queries/s.
[Five-path comparison and raw data](benchmarks/linux-doh-2026-11-27/README.md#linux-system-resolver-and-direct-upstream)

## Rust feasibility port

A separate Rust implementation evaluates feasibility, protocol compatibility
and performance. The code and port checklist are maintained on the
[Rust feasibility branch](https://github.com/fantuz/DNSProxy/tree/poc/rust-poc).
The recorded evaluation includes C integration fixtures on Linux amd64 and
arm64, HTTP/2 and HTTP/3 fixtures, and 24,226 DNS wire comparison cases. These
results apply to the revisions identified in the evaluation records.

The [Linux performance comparison](benchmarks/rust-poc-2026-11-12/README.md)
includes the method, latency, CPU/memory measurements and raw results. Below
are median queries per second from three short loopback runs with a local TLS
DoH upstream, a 1 ms upstream delay, UDP clients and the answer cache disabled.

| Upstream | Concurrent clients | C QPS | Rust QPS |
| --- | ---: | ---: | ---: |
| HTTP/2 | 1 | 683 | 693 |
| HTTP/2 | 8 | 2,755 | 2,871 |
| HTTP/2 | 32 | 4,285 | 4,412 |
| HTTP/3 | 1 | 659 | 673 |
| HTTP/3 | 8 | 3,570 | 3,450 |
| HTTP/3 | 32 | 3,451 | 3,387 |

A separate [C/Rust/Go application baseline](benchmarks/linux-c-rust-go-2026-11-12/README.md)
covers UDP and persistent TCP, larger replies and one CPU per proxy, using
AdGuard dnsproxy as the Go reference.

**C is the maintained release implementation.** The reported measurements show
similar performance and slightly higher Rust memory use; they do not establish
a consistent performance advantage or predict Internet throughput. Release
packaging, service integration and protocol maintenance use the C implementation.
The Rust implementation provides a separate ownership and memory-management
model; both implementations depend on native libcurl for HTTP/TLS/QUIC.
