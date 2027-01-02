# Optional in-memory answer cache

[← All guides](README.md) · [Project page](../README.md)

```sh
./dnsp-modern --cache-entries 512 -m 9153
dig @127.0.0.1 -p 5300 +noedns example.com A
dig @127.0.0.1 -p 5300 +noedns example.com A
curl -fsS http://127.0.0.1:9153/metrics | grep '^dnsp_cache_'
```

The cache is disabled by default. It reuses complete positive IN A, AAAA,
SVCB and HTTPS answers, including CNAME chains, for matching UDP and TCP
queries. Entries are keyed on the question type, the lowercased name, the AD
flag and whether the query carries an OPT record. The transaction ID, the case
of the name and the EDNS UDP payload size do not split entries, and a hit
restores the caller's spelling of the name so 0x20 randomisation still validates.
An empty EDNS(0) OPT is eligible. EDNS options, DNSSEC DO/CD queries
and truncated replies use the upstream path.

For these four query types, the cache also accepts direct NXDOMAIN and NODATA
replies with a single IN SOA for the queried name or an enclosing zone. The
lower of the SOA TTL and MINIMUM determines the negative lifetime, subject to
HTTP freshness limits and the local retention cap. Reuse requires the same
question type. Referrals, negative replies with aliases, and negative replies without
a suitable SOA remain on the forwarding path.

Entries expire at the earliest answer TTL or upstream HTTP freshness limit,
with a local retention cap of one hour. Cache hits restore the caller's ID and
age each answer TTL, including the HTTP `Age` of the original DoH response.
Zero-TTL answers and HTTP responses with reuse restrictions such as `no-store`,
`no-cache`, or `private` skip storage. `Vary: Accept` is eligible because the
proxy always sends the same upstream `Accept` value. Other `Vary` values skip
storage. The cache accepts numeric
`max-age` and `s-maxage` and conservatively skips unfamiliar cache directives.
Expired entries are not served unless `--serve-stale` is set.
[RFC 8484 cache interaction](https://www.rfc-editor.org/rfc/rfc8484.html#section-5.1)

With `--serve-stale SECONDS` an expired entry stays usable for that long after
it expires ([RFC 8767](https://www.rfc-editor.org/rfc/rfc8767)). It is used only
when the upstream could not provide an answer: the proxy still asks the upstream
first, then the backup if one is configured, and answers from the expired entry
only if every attempt failed. The stale answer carries a TTL of 30 seconds so
resolvers ask again soon, never has the AD flag, and is counted in
`dnsp_cache_stale_answers_total`. Once the upstream recovers, the next query
fetches and stores a fresh answer. An expired entry is kept in preference to
older ones until its window ends. There is no background refresh or prefetch,
and a stale answer is subject to the same size limit as a cache hit.

Storage is allocated once, with at most 4 KiB of reply data per slot plus
metadata. Slots are grouped in pairs (2-way set-associative): a new entry
replaces an empty slot or one past its retention (expiry, or the end of the
`--serve-stale` window) in its pair, otherwise the least recently used one. Restarting
the process clears the cache. `dnsp_cache_lookups_total` and
`dnsp_cache_evictions_total` break hits, misses and evictions down by question
type; a steady eviction rate means `--cache-entries` is too small for the working
set. Hit and miss totals are also in the `SIGUSR1` status report. Misses count eligible queries that did not get a cached reply.
