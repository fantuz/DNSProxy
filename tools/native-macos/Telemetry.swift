import Foundation

// Match dnsp-modern.c's fixed Prometheus vocabulary. No arbitrary labels,
// comments or strings from the HTTP response enter the sample or export.
private enum Schema {
    static let codes = ["NOERROR", "NXDOMAIN", "SERVFAIL", "REFUSED", "FORMERR", "NOTIMP", "BADVERS", "OTHER"]
    static let phases = ["queue", "tls", "first_byte"]
    static let gauges: Set<String> = [
        "uptime_seconds", "cache_entries", "cache_capacity", "upstream_attempts_inflight",
        "queries_inflight", "queries_capacity", "tcp_clients", "tcp_clients_capacity",
        "blocklist_age_seconds", "blocklist_generation", "blocklist_memory_bytes", "deny", "allow"
    ]
    static let bounds = ["0.001", "0.0025", "0.005", "0.01", "0.025", "0.05", "0.1",
                         "0.25", "0.5", "1", "2.5", "5", "10", "60", "+Inf"]
    static let keys: [String: String] = {
        var keys: [String: String] = [:]
        for name in gauges where name != "deny" && name != "allow" {
            keys["dnsp_\(name)"] = name
        }
        for name in [
            "queries_satisfied", "cache_hits", "cache_misses", "cache_stale_answers", "blocked_queries",
            "blocked_aliases", "udp_queries_coalesced", "upstream_requests", "upstream_success",
            "upstream_failures", "upstream_timeouts", "upstream_new_connections", "upstream_reused_requests",
            "overload", "invalid_queries", "invalid_responses", "truncated_responses",
            "blocklist_reload_success", "blocklist_reload_failures", "upstream_hedges_started",
            "upstream_hedges_suppressed", "upstream_hedges_cancelled", "tcp_idle_timeouts",
            "tcp_io_timeouts", "tcp_connections_accepted", "tcp_connections_closed"
        ] {
            keys["dnsp_\(name)_total"] = name
        }
        for action in ["deny", "allow"] {
            keys["dnsp_blocklist_entries{action=\"\(action)\"}"] = action
        }
        for reason in ["source_limit", "capacity"] {
            keys["dnsp_tcp_connections_rejected_total{reason=\"\(reason)\"}"] = "rejected_\(reason)"
        }
        for code in codes {
            keys["dnsp_client_responses_total{rcode=\"\(code)\"}"] = code
        }
        for version in 1...3 {
            keys["dnsp_upstream_http_responses_total{version=\"\(version)\"}"] = "http\(version)"
        }
        for role in ["primary", "backup"] {
            for metric in ["requests", "replies", "failures"] {
                keys["dnsp_upstream_endpoint_\(metric)_total{role=\"\(role)\"}"] = "\(role)_\(metric)"
            }
            keys["dnsp_upstream_hedge_wins_total{role=\"\(role)\"}"] = "\(role)_wins"
        }
        for phase in phases {
            for kind in ["count", "sum"] {
                keys["dnsp_upstream_phase_duration_seconds_\(kind){phase=\"\(phase)\"}"] = "\(phase)_\(kind)"
            }
        }
        for transport in ["udp", "tcp", "upstream"] {
            let upstream = transport == "upstream"
            let name = upstream ? "dnsp_upstream_duration_seconds" : "dnsp_client_duration_seconds"
            let label = "transport=\"\(transport)\""
            if !upstream { keys["dnsp_queries_total{\(label)}"] = transport }
            keys[name + "_count" + (upstream ? "" : "{\(label)}")] = "\(transport)_count"
            let prefix = upstream ? "" : "\(label),"
            for bound in bounds {
                keys["\(name)_bucket{\(prefix)le=\"\(bound)\"}"] = "\(transport)_le_\(bound)"
            }
        }
        return keys
    }()
}

struct TelemetrySample: Sendable {
    let counters: [String: Double]
    let base: ResolverMetrics

    static func parse(_ data: Data) throws -> TelemetrySample {
        let base = try ResolverMetrics.parse(data) // Also enforces the size limit and UTF-8.
        var values: [String: Double] = [:]
        for line in String(decoding: data, as: UTF8.self).split(whereSeparator: { $0.isNewline })
            where line.hasPrefix("dnsp_") {
            let parts = line.split(whereSeparator: { $0 == " " || $0 == "\t" })
            guard let field = parts.first, let key = Schema.keys[String(field)] else { continue }
            guard parts.count == 2, values[key] == nil else { throw MonitorError.invalidResponse }
            let raw = parts[1]
            if key.hasSuffix("_sum") || key == "uptime_seconds" {
                guard raw.utf8.allSatisfy({ (48...57).contains($0) || $0 == 46 }),
                      let number = Double(raw), number.isFinite, number <= Double(UInt64.max)
                else { throw MonitorError.invalidResponse }
                values[key] = number
            } else {
                guard raw.utf8.allSatisfy({ (48...57).contains($0) }), let count = UInt64(raw)
                else { throw MonitorError.invalidResponse }
                values[key] = Double(count)
            }
        }
        return TelemetrySample(counters: values, base: base)
    }

    // A deterministic synthetic resolver. Demo never creates a process or a socket.
    static func demo(tick: Int) -> TelemetrySample {
        let step = max(0, min(tick, 10_000_000))
        let units = UInt64(step * 4 + step % 3)
        let n = Double(units)
        let entries = UInt64(80 + step % 25)
        let active = UInt64(step % 8)
        let base = ResolverMetrics(queries: 110 * units, cacheHits: 30 * units, cacheEntries: entries,
                                   upstream: 78 * units, failures: 3 * units, inFlight: active,
                                   uptime: Double(step))
        var values: [String: Double] = [:]
        for key in Schema.keys.values { values[key] = 0 }
        let totals: [String: Double] = [
            "udp": 100, "tcp": 10, "queries_satisfied": 105, "cache_hits": 30, "cache_misses": 78,
            "blocked_queries": 2, "upstream_requests": 78, "upstream_success": 75, "upstream_failures": 3,
            "upstream_timeouts": 1, "upstream_reused_requests": 72, "upstream_new_connections": 6,
            "http1": 3, "http2": 65, "http3": 7, "primary_requests": 72, "primary_replies": 70,
            "primary_failures": 2, "backup_requests": 6, "backup_replies": 5, "backup_failures": 1,
            "NOERROR": 98, "NXDOMAIN": 7, "SERVFAIL": 3, "REFUSED": 2, "tcp_connections_accepted": 2,
            "tcp_connections_closed": 2, "queue_count": 78, "queue_sum": 0.039, "tls_count": 6,
            "tls_sum": 0.072, "first_byte_count": 75, "first_byte_sum": 1.2
        ]
        for (key, count) in totals { values[key] = n * count }
        let gauges: [String: Double] = [
            "uptime_seconds": Double(step), "queries_inflight": Double(active), "queries_capacity": 256,
            "upstream_attempts_inflight": Double(active), "cache_entries": Double(entries), "cache_capacity": 256,
            "tcp_clients": 3, "tcp_clients_capacity": 64, "blocklist_generation": 1, "deny": 500,
            "allow": 4, "blocklist_age_seconds": Double(step), "blocklist_memory_bytes": 65536
        ]
        values.merge(gauges) { _, new in new }
        for (transport, count) in [("udp", 100.0), ("tcp", 10.0), ("upstream", 78.0)] {
            values["\(transport)_count"] = n * count
            let quick = floor((n * count) * 0.65)
            for (index, bound) in Schema.bounds.enumerated() {
                let start = transport == "upstream" ? 4 : 2
                values["\(transport)_le_\(bound)"] = index < start ? 0 : (index == start ? quick : n * count)
            }
        }
        return TelemetrySample(counters: values, base: base)
    }

    fileprivate func rolledBack(since old: TelemetrySample) -> Bool {
        if base.uptime < old.base.uptime { return true }
        for (key, value) in counters where !Schema.gauges.contains(key) {
            if let before = old.counters[key], value < before { return true }
        }
        return false
    }

    // Check each transport before combining them. A decreasing cumulative
    // bucket or a missing +Inf observation must not produce a percentile.
    fileprivate func histogram(_ transports: [String]) -> [Double]? {
        var combined = Array(repeating: 0.0, count: Schema.bounds.count)
        for transport in transports {
            var previous = 0.0
            for (index, bound) in Schema.bounds.enumerated() {
                guard let count = counters["\(transport)_le_\(bound)"], count >= previous else { return nil }
                combined[index] += count
                previous = count
            }
            guard counters["\(transport)_count"] == previous else { return nil }
        }
        return combined
    }
}

// Keep a bounded window of 60 sampling intervals for the latency estimates.
// The immediately preceding good sample alone determines all other rates.
struct TelemetryWindow {
    private var samples: [TelemetrySample] = []

    mutating func reset() { samples.removeAll() }

    mutating func update(sample: TelemetrySample, elapsed: Double) -> TelemetryReport {
        let previous = samples.last
        if let previous {
            for group in [["udp", "tcp"], ["upstream"]] {
                if (sample.histogram(group) == nil) != (previous.histogram(group) == nil) {
                    reset()
                    break
                }
            }
        }
        let report = TelemetryReport(sample: sample, previous: previous, elapsed: elapsed,
                                     latencyBaseline: samples.first ?? sample)
        if report.reset { reset() }
        samples.append(sample)
        if samples.count > 60 { samples.removeFirst() }
        return report
    }
}

struct TelemetryReport {
    private(set) var sections: [(title: String, metrics: [Metric])] = []
    private(set) var rates: [String: Double] = [:]
    let reset: Bool

    private static func percentile(_ fraction: Double, latest: [Double], baseline: [Double]) -> Double? {
        var counts: [Double] = []
        for (now, before) in zip(latest, baseline) {
            let delta = now - before
            guard delta >= (counts.last ?? 0) else { return nil }
            counts.append(delta)
        }
        guard let total = counts.last, total > 0 else { return nil }
        let rank = fraction * total
        var low = 0.0
        var prior = 0.0
        for (bound, count) in zip(Schema.bounds, counts) {
            if bound == "+Inf" { return .infinity }
            guard let high = Double(bound) else { return nil }
            if count >= rank {
                return 1000 * (low + (high - low) * (rank - prior) / (count - prior))
            }
            low = high
            prior = count
        }
        return nil
    }

    init(sample: TelemetrySample, previous: TelemetrySample?, elapsed: Double,
         latencyBaseline: TelemetrySample? = nil) {
        reset = previous.map { !elapsed.isFinite || elapsed <= 0 || sample.rolledBack(since: $0) } ?? false
        let live = previous != nil && !reset
        let current = sample.counters
        func delta(_ key: String) -> Double? {
            guard live, let value = current[key], let before = previous?.counters[key] else { return nil }
            return value - before
        }
        func total(_ keys: String...) -> Double? {
            let values = keys.compactMap(delta)
            return values.count == keys.count ? values.reduce(0, +) : nil
        }
        func formatted(_ value: Double?, _ suffix: String = "", _ decimals: Int = 0) -> String {
            guard let value, value.isFinite else { return "—" }
            return String(format: "%.\(decimals)f", locale: Locale(identifier: "en_US_POSIX"), value) + suffix
        }
        func percent(_ top: Double?, _ bottom: Double?) -> String {
            guard let top, let bottom, bottom > 0, top >= 0, top <= bottom else { return "—" }
            return formatted(100 * top / bottom, "%", 1)
        }
        func row(_ label: String, _ value: String) -> Metric { Metric(label: label, value: value) }
        func count(_ label: String, _ key: String) -> Metric { row(label, formatted(delta(key))) }
        func share(_ label: String, _ key: String, _ denominator: Double?) -> Metric {
            let value = delta(key)
            guard let value else { return row(label, "—") }
            return row(label, formatted(value) + " · " + percent(value, denominator))
        }
        func capacity(_ label: String, _ used: String, _ maximum: String) -> Metric {
            let amount = current[used]
            let limit = current[maximum]
            return row(label, "\(formatted(amount)) / \(formatted(limit)) · \(percent(amount, limit))")
        }

        let queries = total("udp", "tcp")
        let completed = total("upstream_success", "upstream_failures")
        let lookups = total("cache_hits", "cache_misses")
        let replies = total("http1", "http2", "http3")
        for (label, value) in [("All", queries), ("UDP", delta("udp")), ("TCP", delta("tcp"))] {
            if let value, (value / elapsed).isFinite { rates[label] = value / elapsed }
        }
        sections.append(("Sample health", [
            row("Interval", reset ? "Reset" : (live ? "Live" : "Baseline")),
            row("Duration", formatted(live ? elapsed : nil, " s", 2)),
            row("Resolver uptime", formatted(sample.base.uptime, " s", 1))
        ]))
        sections.append(("Recent interval", [
            row("All queries", formatted(rates["All"], " q/s", 1)),
            row("UDP queries", formatted(rates["UDP"], " q/s", 1)),
            row("TCP queries", formatted(rates["TCP"], " q/s", 1)),
            row("Cache hit rate", percent(delta("cache_hits"), lookups)),
            row("Upstream failure rate", percent(delta("upstream_failures"), completed)),
            row("Connection reuse", percent(delta("upstream_reused_requests"), completed))
        ]))
        var latency: [Metric] = []
        for (name, group) in [("Client", ["udp", "tcp"]), ("Upstream", ["upstream"])] {
            let latest = sample.histogram(group)
            let baseline = (latencyBaseline ?? previous)?.histogram(group)
            for p in [50, 95, 99] {
                let key = "\(name) p\(p)"
                var value = "—"
                if live, let latest, let baseline,
                   let ms = Self.percentile(Double(p) / 100, latest: latest, baseline: baseline) {
                    if p == 95 && ms.isFinite { rates[key] = ms }
                    value = ms.isFinite ? formatted(ms, " ms", 2) : "> 60 s"
                }
                latency.append(row(key, value))
            }
        }
        sections.append(("Estimated latency", latency))
        sections.append(("Client DNS replies", Schema.codes.map { count($0, $0) }))
        sections.append(("Upstream attempts", [
            count("Started", "upstream_requests"), row("Completed", formatted(completed)),
            share("Successful", "upstream_success", completed), share("Failed", "upstream_failures", completed),
            share("Timed out", "upstream_timeouts", completed),
            share("Reused connections", "upstream_reused_requests", completed),
            count("New connections", "upstream_new_connections"),
            share("HTTP/1 replies", "http1", replies), share("HTTP/2 replies", "http2", replies),
            share("HTTP/3 replies", "http3", replies)
        ]))
        var endpoints: [Metric] = []
        for role in ["primary", "backup"] {
            let label = role.capitalized
            let done = total("\(role)_replies", "\(role)_failures")
            endpoints += [
                count("\(label) attempts", "\(role)_requests"), count("\(label) replies", "\(role)_replies"),
                share("\(label) failures", "\(role)_failures", done), count("\(label) race wins", "\(role)_wins")
            ]
        }
        endpoints += [count("Hedges started", "upstream_hedges_started"),
                      count("Hedges suppressed", "upstream_hedges_suppressed"),
                      count("Hedges cancelled", "upstream_hedges_cancelled")]
        sections.append(("Upstream endpoints", endpoints))
        sections.append(("Mean transfer durations", Schema.phases.map { phase in
            let label = phase == "tls" ? "TLS" : (phase == "queue" ? "Queue" : "First byte")
            guard let sum = delta("\(phase)_sum"), let observations = delta("\(phase)_count"),
                  observations > 0 else { return row(label, "—") }
            return row(label, formatted(1000 * sum / observations, " ms", 2))
        }))
        sections.append(("Cache and filtering", [
            capacity("Cache entries", "cache_entries", "cache_capacity"),
            count("Cache hits", "cache_hits"), count("Cache misses", "cache_misses"),
            count("Stale replies", "cache_stale_answers"), count("Satisfied queries", "queries_satisfied"),
            share("Blocked queries", "blocked_queries", queries), count("Blocked aliases", "blocked_aliases"),
            share("Coalesced UDP queries", "udp_queries_coalesced", delta("udp")),
            row("Deny entries", formatted(current["deny"])), row("Allow entries", formatted(current["allow"])),
            row("Policy generation", formatted(current["blocklist_generation"])),
            row("Policy age", formatted(current["blocklist_age_seconds"], " s")),
            row("Policy memory", formatted(current["blocklist_memory_bytes"], " B")),
            count("Successful reloads", "blocklist_reload_success"), count("Failed reloads", "blocklist_reload_failures")
        ]))
        sections.append(("Capacity and TCP", [
            capacity("Active attempts", "upstream_attempts_inflight", "queries_capacity"),
            capacity("TCP clients", "tcp_clients", "tcp_clients_capacity"),
            count("Overload rejections", "overload"), count("Rejected by source limit", "rejected_source_limit"),
            count("Rejected by capacity", "rejected_capacity"), count("TCP accepted", "tcp_connections_accepted"),
            count("TCP closed", "tcp_connections_closed"), count("Idle timeouts", "tcp_idle_timeouts"),
            count("I/O timeouts", "tcp_io_timeouts"), count("Invalid queries", "invalid_queries"),
            count("Invalid replies", "invalid_responses"), count("Truncated replies", "truncated_responses")
        ]))
    }
}
