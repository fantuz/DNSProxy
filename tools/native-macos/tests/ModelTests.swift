import Darwin
import Foundation

// Use fixed failure messages. Never echo a rejected scrape, URL or command.
private struct Failure: Error {
    let message: String
    init(_ message: String) { self.message = message }
}

private func check(_ condition: Bool, _ message: String) throws {
    if !condition { throw Failure(message) }
}

private let upstream = "https://fixture.invalid/dns-query"
private let loopback = "127.0.0.1"

private func settingsTests() throws {
    func settings(_ port: String = "5300", metrics: String = "9090",
                  url: String = upstream, bootstrap: String = loopback) -> MonitorSettings? {
        MonitorSettings(port: port, metricsPort: metrics, upstreamURL: url, bootstrapIP: bootstrap)
    }
    guard let good = settings() else { throw Failure("Rejected valid local settings") }
    try check(good.metricsURL.absoluteString == "http://127.0.0.1:9090/metrics", "Wrong metrics endpoint")
    try check(good.arguments == ["-l", loopback, "-p", "5300", "-s", upstream, "-m", "9090",
                                 "--bootstrap-address", loopback, "--cache-entries", "256"],
              "Unexpected resolver arguments")
    try check(settings("1024", metrics: "65535") != nil, "Rejected valid port bounds")
    for bad in ["", "0", "1023", "65536", "-1", "5.3", "9090/metrics", "9090\n-m"] {
        try check(settings(bad) == nil && settings(metrics: bad) == nil &&
                  MonitorSettings.metricsURL(port: bad) == nil, "Accepted invalid port")
    }
    try check(settings("9090") == nil, "Accepted overlapping DNS and metrics ports")
    for bad in ["http://fixture.invalid/dns-query", "https://user:private@fixture.invalid/dns-query",
                upstream + "?token=private", upstream + "#fragment", "https:///dns-query"] {
        let message = MonitorSettings.validationError(port: "5300", metricsPort: "9090",
                                                      upstreamURL: bad, bootstrapIP: loopback)
        try check(settings(url: bad) == nil && message?.contains("private") == false,
                  "Accepted an unsafe upstream or echoed private URL content")
    }
    for bad in ["fixture.invalid", "127.0.0.1:443", "fe80::1%lo0", "127.0.0.1,,127.0.0.2"] {
        try check(settings(bootstrap: bad) == nil, "Accepted invalid bootstrap address")
    }
    try check(settings(bootstrap: "127.0.0.1, ::1")?.arguments.contains("127.0.0.1,::1") == true,
              "Multiple bootstraps not normalized")
    try check(settings(bootstrap: Array(repeating: loopback, count: 9).joined(separator: ",")) == nil,
              "Too many bootstrap addresses")
    let numeric = "https://127.0.0.1/dns-query"
    try check(settings(url: numeric) == nil && settings(bootstrap: "::1") != nil,
              "Unexpected bootstrap validation")
    guard let unpinned = settings(url: numeric, bootstrap: "") else {
        throw Failure("Rejected unpinned numeric endpoint")
    }
    try check(!unpinned.arguments.contains("--bootstrap-address"), "Empty bootstrap reached resolver")
}

private func metricsTests() throws {
    let scrape = """
    # HELP dnsp_queries_total synthetic counters
    dnsp_queries_total{transport="udp"} 11
    dnsp_queries_total{transport="tcp"} 5
    dnsp_cache_hits_total 4
    dnsp_cache_entries 3
    dnsp_upstream_requests_total 12
    dnsp_upstream_failures_total 2
    dnsp_queries_inflight 1
    dnsp_uptime_seconds 45.125
    dnsp_extra{client="private.invalid"} 901

    """
    let sample = try ResolverMetrics.parse(Data(scrape.utf8))
    try check(sample.queries == 16 && sample.cacheHits == 4 && sample.cacheEntries == 3 &&
              sample.upstream == 12 && sample.failures == 2 && sample.inFlight == 1 &&
              sample.uptime == 45.125, "Incorrect resolver counters")
    try check(sample.metrics.map(\.label) == ["Queries", "Cache hits", "Cache entries", "Upstream", "Failures", "In flight"]
              && sample.metrics.map(\.value) == ["16", "4", "3", "12", "2", "1"],
              "Unexpected dashboard values or private metric labels")
    let next = try ResolverMetrics.parse(Data(scrape.replacingOccurrences(of: " 11\n", with: " 17\n")
        .replacingOccurrences(of: "45.125", with: "47.125").utf8))
    try check(next.rate(since: sample, elapsed: 2) == 3, "Incorrect interval query rate")
    try check(next.rate(since: sample, elapsed: 0) == nil && sample.rate(since: next, elapsed: 2) == nil,
              "Invalid interval or restart fabricated a rate")
    let atLimit = scrape + "#" + String(repeating: "x", count: 65_536 - scrape.utf8.count - 1)
    _ = try ResolverMetrics.parse(Data(atLimit.utf8))
    for bad in ["", scrape.replacingOccurrences(of: "dnsp_cache_hits_total 4\n", with: ""),
                scrape + "dnsp_queries_inflight 5\n",
                scrape.replacingOccurrences(of: " 11\n", with: " -1\n"),
                scrape.replacingOccurrences(of: " 11\n", with: " \(UInt64.max)\n"),
                scrape.replacingOccurrences(of: "45.125", with: "NaN"),
                atLimit + "x"] {
        do {
            _ = try ResolverMetrics.parse(Data(bad.utf8))
        } catch {
            try check(!String(describing: error).contains("private.invalid"), "Error disclosed scrape content")
            continue
        }
        throw Failure("Malformed, overflowing or oversized scrape accepted")
    }
}

// Let the kernel select unprivileged ports. Keep the TCP sockets bound until
// both numbers have been chosen, including an exclusive UDP check for DNS.
private final class Reservation {
    private var fd: Int32 = -1
    let port: UInt16

    init(_ type: Int32, port requested: UInt16 = 0) throws {
        let handle = Darwin.socket(AF_INET, type, 0)
        guard handle >= 0 else { throw Failure("Cannot create loopback socket") }
        var address = sockaddr_in()
        var size = socklen_t(MemoryLayout<sockaddr_in>.size)
        address.sin_len = UInt8(size)
        address.sin_family = sa_family_t(AF_INET)
        address.sin_port = requested.bigEndian
        address.sin_addr.s_addr = inet_addr(loopback)
        let bound = withUnsafeMutablePointer(to: &address) { pointer in
            pointer.withMemoryRebound(to: sockaddr.self, capacity: 1) { socketAddress in
                Darwin.bind(handle, socketAddress, size) == 0 &&
                    getsockname(handle, socketAddress, &size) == 0
            }
        }
        guard bound, UInt16(bigEndian: address.sin_port) >= 1024 else {
            Darwin.close(handle)
            throw Failure("Loopback port could not be reserved")
        }
        port = UInt16(bigEndian: address.sin_port)
        fd = handle
    }

    func release() {
        if fd >= 0 {
            Darwin.close(fd)
            fd = -1
        }
    }

    deinit { release() }
}

@main
@MainActor
enum ModelTests {
    static func main() async {
        do {
            // Expected text below is English, whatever language the test machine uses.
            L10n.language = "en"
            try settingsTests()
            try advancedSettingsTests()
            try localizationTests()
            try telemetryTests()
            try inspectorTests()
            try await monitorTests()
            try await persistenceTests()
            try metricsTests()
            try await lifecycle()
            print("Native DNSProxy settings, metrics, ownership and loopback lifecycle passed.")
        } catch {
            // MonitorProblem text is fixed too: it never carries a path, URL or resolver output.
            let message = (error as? Failure)?.message ?? (error as? MonitorProblem)?.message
                ?? "Unexpected monitor failure"
            FileHandle.standardError.write(Data((message + "\n").utf8))
            Darwin.exit(1)
        }
    }

    private static func waitFor(_ message: String, _ ready: () -> Bool) async throws {
        let deadline = ProcessInfo.processInfo.systemUptime + 12
        while !ready() {
            if ProcessInfo.processInfo.systemUptime >= deadline { throw Failure(message) }
            try await Task.sleep(nanoseconds: 50_000_000)
        }
    }

    private static func lifecycle() async throws {
        let dns = try Reservation(SOCK_STREAM)
        let metrics = try Reservation(SOCK_STREAM)
        let udp = try Reservation(SOCK_DGRAM, port: dns.port)
        let owner = Monitor()
        let observer = Monitor()
        defer {
            observer.shutdown()
            owner.shutdown()
        }
        try check(owner.port == "5300" && owner.metricsPort == "9090", "Unexpected default ports")
        owner.port = String(dns.port)
        owner.metricsPort = String(metrics.port)
        owner.upstreamURL = upstream
        try check(owner.bootstrapIP.isEmpty, "Old host bootstrap retained after hostname change")
        owner.bootstrapIP = loopback
        try check(owner.canStart && !owner.active && owner.metrics.isEmpty, "Expected idle resolver")
        dns.release()
        metrics.release()
        udp.release()

        // The only requests are loopback metrics GETs. Even the synthetic
        // upstream is pinned to loopback and no DNS questions are submitted.
        owner.start()
        try await waitFor("Bundled resolver did not become ready") { owner.ready && owner.ownsProcess }
        try check(owner.metrics.count == 6 && !owner.canStart, "Missing live counters or duplicate start allowed")

        guard let pid = owner.ownedPID, let inspected = ResolverProcess.inspect(pid) else {
            throw Failure("Unable to inspect owned resolver")
        }
        try check(inspected.pid == pid && inspected.resident > 0, "Incorrect process resource sample")
        if let startup = inspected.options {
            try check(startup.metrics == metrics.port, "Incorrect owned metrics listener")
        }

        // A second resolver cannot own the first one's listeners. Its monitor
        // must not mistake the existing server's good metrics for its own.
        observer.port = owner.port
        observer.metricsPort = owner.metricsPort
        observer.upstreamURL = upstream
        observer.bootstrapIP = loopback
        var stopNotices = 0
        var ownerNotices = 0
        observer.notify = { _, _ in stopNotices += 1 }
        owner.notify = { _, _ in ownerNotices += 1 }
        observer.start()
        try await waitFor("Port conflict did not release the second resolver") { !observer.active }
        try check(stopNotices == 1, "An unexpected resolver exit was not reported exactly once")
        try check(observer.status == "Exited" && !observer.ready && !observer.ownsProcess &&
                  observer.metrics.isEmpty && owner.ready, "Port conflict misattributed process state")

        // Invalid launch settings must not prevent a metrics-only connection.
        observer.port = ""
        observer.upstreamURL = "https://private.invalid/?token=private"
        try check(!observer.canStart && observer.canConnect, "Attach should depend only on the metrics port")
        observer.start()
        try check(!observer.active && !observer.detail.contains("private"), "Invalid settings started or leaked")
        observer.connect()
        try await waitFor("Observer did not receive two samples") { observer.ready && !observer.history.isEmpty }
        try check(!observer.ownsProcess && observer.history.allSatisfy { $0 == 0 },
                  "Unexpected ownership or traffic on the isolated resolver")
        observer.stop()
        try check(!observer.active && !observer.ownsProcess, "Observer did not disconnect")
        observer.connect()
        try await waitFor("Observer stopped the separately owned resolver") { observer.ready }
        owner.stop()
        try await waitFor("Owned resolver did not stop") { !owner.active && !owner.ownsProcess }
        try await waitFor("Observer did not report loss of metrics") { observer.status == "Unavailable" }
        try check(!observer.ready && observer.history.isEmpty && observer.metrics.isEmpty &&
                  !observer.detail.contains("private"), "Stale counters, readiness or leaked settings")
        owner.start()
        try await waitFor("Resolver or observer failed to recover") { owner.ready && observer.ready }
        observer.shutdown()
        try check(owner.ready && owner.ownsProcess, "Observer shutdown changed the owner")
        owner.shutdown()
        try check(!owner.active && !owner.ownsProcess, "Shutdown left an owned process")
        // A stale child would still have the DNS socket bound.
        let reclaimed = try Reservation(SOCK_DGRAM, port: dns.port)
        reclaimed.release()
        try check(stopNotices == 1 && ownerNotices == 0, "A requested stop or disconnect was reported as a failure")

        // "Start the resolver when DNSProxy opens" uses only saved, valid settings.
        let suite = "io.github.fantuz.DNSProxy.tests." + UUID().uuidString
        guard let store = UserDefaults(suiteName: suite) else { throw Failure("No private test preferences") }
        defer { store.removePersistentDomain(forName: suite) }
        var saved = SavedSettings()
        saved.port = String(dns.port)
        saved.metricsPort = String(metrics.port)
        saved.upstreamURL = upstream
        saved.bootstrapIP = loopback
        saved.save(to: store)
        let manual = Monitor(defaults: store)
        try check(!manual.active && manual.port == String(dns.port), "Resolver started without the startup choice")
        store.set(true, forKey: BackgroundSettings.autoStartKey)
        let automatic = Monitor(defaults: store)
        defer { automatic.shutdown() }
        try await waitFor("Saved settings did not start the resolver at launch") {
            automatic.ready && automatic.ownsProcess
        }
        automatic.shutdown()
        try check(!automatic.active && !automatic.ownsProcess, "Shutdown left the automatically started resolver")
        let released = try Reservation(SOCK_DGRAM, port: dns.port)
        released.release()
    }
}
