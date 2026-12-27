import Foundation

private func telemetryFixture(_ n: Int, uptime: Int) -> String {
    var body = """
    # HELP dnsp_queries_total synthetic transport totals
    dnsp_queries_total{transport="udp"} \(12 * n)
    dnsp_queries_total{transport="tcp"} \(8 * n)
    dnsp_cache_hits_total \(4 * n)
    dnsp_cache_misses_total \(6 * n)
    dnsp_cache_entries 7
    dnsp_cache_capacity 10
    dnsp_upstream_requests_total \(30 * n)
    dnsp_upstream_success_total \(9 * n)
    dnsp_upstream_failures_total \(n)
    dnsp_upstream_timeouts_total \(n)
    dnsp_upstream_reused_requests_total \(8 * n)
    dnsp_upstream_hedges_cancelled_total \(5 * n)
    dnsp_upstream_http_responses_total{version="1"} \(n)
    dnsp_upstream_http_responses_total{version="2"} \(3 * n)
    dnsp_upstream_http_responses_total{version="3"} \(6 * n)
    dnsp_upstream_endpoint_replies_total{role="backup"} \(3 * n)
    dnsp_upstream_endpoint_failures_total{role="backup"} \(n)
    dnsp_upstream_phase_duration_seconds_count{phase="tls"} \(2 * n)
    dnsp_upstream_phase_duration_seconds_sum{phase="tls"} \(0.025 * Double(n))
    dnsp_client_responses_total{rcode="NXDOMAIN"} \(2 * n)
    dnsp_queries_inflight 1
    dnsp_upstream_attempts_inflight 2
    dnsp_queries_capacity 8
    dnsp_uptime_seconds \(uptime).000
    dnsp_build_info{version="private.invalid"} 1
    dnsp_client_responses_total{rcode="private.invalid"} 333
    dnsp_custom_counter_total{user="private.invalid"} 999

    """
    let bounds = ["0.001", "0.0025", "0.005", "0.01", "0.025", "0.05", "0.1",
                  "0.25", "0.5", "1", "2.5", "5", "10", "60", "+Inf"]
    for (kind, count) in [("udp", 12), ("tcp", 8), ("upstream", 10)] {
        let upstream = kind == "upstream"
        let name = upstream ? "dnsp_upstream_duration_seconds" : "dnsp_client_duration_seconds"
        let label = "transport=\"\(kind)\""
        let prefix = upstream ? "" : "\(label),"
        for bound in bounds {
            let size = bound == "0.001" ? (upstream ? 0 : count / 2) : count
            body += "\(name)_bucket{\(prefix)le=\"\(bound)\"} \(size * n)\n"
        }
        body += name + "_count" + (upstream ? "" : "{\(label)}") + " \(count * n)\n"
    }
    return body
}

func telemetryTests() throws {
    func check(_ condition: Bool, _ message: String) throws {
        if !condition {
            FileHandle.standardError.write(Data(("Telemetry test failed: " + message + "\n").utf8))
            throw MonitorError.invalidResponse
        }
    }
    func frame(_ n: Int, _ uptime: Int) throws -> TelemetrySample {
        try TelemetrySample.parse(Data(telemetryFixture(n, uptime: uptime).utf8))
    }
    func value(_ report: TelemetryReport, _ label: String) -> String? {
        report.sections.flatMap { $0.metrics }.first { $0.label == label }?.value
    }

    let start = try frame(0, 20)
    let next = try frame(1, 22)
    var window = TelemetryWindow()
    let baseline = window.update(sample: start, elapsed: 0)
    try check(!baseline.reset && baseline.rates.isEmpty && value(baseline, "Interval") == "Baseline",
              "First sample must not imply traffic")
    let live = window.update(sample: next, elapsed: 2)
    try check(live.rates["All"] == 10 && live.rates["UDP"] == 6 && live.rates["TCP"] == 4, "Query rates")
    try check(abs((live.rates["Client p95"] ?? 0) - 2.35) < 0.0001 &&
              abs((live.rates["Upstream p95"] ?? 0) - 2.425) < 0.0001, "Interpolated p95 milliseconds")
    try check(value(live, "Cache hit rate") == "40.0%" && value(live, "Upstream failure rate") == "10.0%" &&
              value(live, "Connection reuse") == "80.0%", "Ratios require lookups and completed attempts")
    try check(value(live, "HTTP/3 replies") == "6 · 60.0%" && value(live, "Backup failures") == "1 · 25.0%" &&
              value(live, "NXDOMAIN") == "2", "Protocol, endpoint and client response breakdown")
    try check(value(live, "TLS") == "12.50 ms" && value(live, "Queue") == "—" &&
              value(live, "Active attempts") == "2 / 8 · 25.0%", "Phase populations or active capacity")
    try check(!next.counters.keys.contains { $0.contains("private") } && !next.counters.values.contains(999) &&
              !next.counters.values.contains(333), "Unrecognized metrics or labels reached the export")
    let idle = window.update(sample: next, elapsed: 1)
    try check(idle.rates["All"] == 0 && idle.rates["Client p95"] != nil &&
              value(idle, "Cache hit rate") == "—", "Idle rates, ratios or rolling latency")
    for _ in 1..<60 { _ = window.update(sample: next, elapsed: 1) }
    let expired = window.update(sample: next, elapsed: 1)
    try check(expired.rates["Client p95"] == nil, "Latency exceeded the 60-interval window")
    try check(window.update(sample: try frame(1, 1), elapsed: 2).reset, "Uptime rollback")
    try check(window.update(sample: try frame(0, 2), elapsed: 2).reset, "Counter rollback")
    try check(window.update(sample: next, elapsed: .nan).reset, "Invalid elapsed time")
    window.reset()
    try check(window.update(sample: next, elapsed: 1).rates.isEmpty, "Pause or failure baseline")

    var invalid = next.counters
    invalid["udp_le_0.001"] = 99
    invalid["upstream_reused_requests"] = 11
    let broken = TelemetryReport(sample: TelemetrySample(counters: invalid, base: next.base),
                                 previous: start, elapsed: 1)
    try check(broken.rates["Client p95"] == nil && broken.rates["Upstream p95"] != nil &&
              value(broken, "Connection reuse") == "—", "Invalid histogram or impossible ratio")
    var over = next.counters
    for key in next.counters.keys where key.hasPrefix("upstream_le_") && !key.hasSuffix("+Inf") {
        over[key] = 0
    }
    let overflow = TelemetryReport(sample: TelemetrySample(counters: over, base: next.base),
                                   previous: start, elapsed: 1)
    try check(overflow.rates["Upstream p95"] == nil && value(overflow, "Upstream p95") == "> 60 s",
              "Above-range observation clamped onto chart")
    for extra in ["dnsp_cache_capacity 7", "dnsp_tcp_clients -1", "dnsp_blocklist_generation NaN"] {
        do {
            _ = try TelemetrySample.parse(Data((telemetryFixture(1, uptime: 1) + extra).utf8))
        } catch { continue }
        try check(false, "Malformed or duplicate counter accepted")
    }
    let demo = TelemetryReport(sample: .demo(tick: 2), previous: .demo(tick: 1), elapsed: 0.5)
    try check(demo.rates.count == 5 && demo.rates.values.allSatisfy { $0.isFinite && $0 > 0 },
              "Demo failed to produce all five charts")

    // The window translates section titles, labels and the interval state when it shows them.
    // Each must be a listed key, or a protocol name that every language shows as written.
    let shown = Set(L10n.displayKeys).union(L10n.untranslated)
    for report in [baseline, live, idle, demo] {
        for section in report.sections {
            try check(shown.contains(section.title) && section.metrics.allSatisfy { shown.contains($0.label) },
                      "A telemetry title or label has no translation entry")
        }
    }
    try check(["Reset", "Live", "Baseline"].allSatisfy { shown.contains($0) },
              "An interval state has no translation entry")
}
