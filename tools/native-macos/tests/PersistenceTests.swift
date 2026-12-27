import Foundation

// Saved settings, their private test store and the HTTP/3 capability check.
// Nothing here starts a resolver or writes to the user's own preferences.
@MainActor
func persistenceTests() async throws {
    func fail(_ message: String) -> MonitorProblem { MonitorProblem("Saved settings: " + message) }
    let upstream = "https://fixture.invalid/dns-query"

    var saved = SavedSettings()
    saved.port = "5354"
    saved.options.cacheEntries = "512"
    saved.options.http3 = true
    saved.options.blocklists = ["/fixture/list one.txt"]
    guard let data = saved.encoded(), SavedSettings.decode(data) == saved else { throw fail("round trip failed") }
    // A file from another version: unknown keys are ignored, missing ones keep defaults.
    let partial = Data(#"{"port":"5400","options":{"cache":false},"futureKey":[1,2]}"#.utf8)
    guard let older = SavedSettings.decode(partial), older.port == "5400", !older.options.cache,
          older.metricsPort == "9090", older.options.cacheEntries == "256" else {
        throw fail("missing or unknown keys were not tolerated")
    }
    for damaged in [Data(), Data("[]".utf8), Data(#"{"port":5400}"#.utf8), Data("not json".utf8),
                    Data(repeating: 32, count: SavedSettings.limit + 1)] {
        guard SavedSettings.decode(damaged) == nil else { throw fail("damaged data was accepted") }
    }

    let suite = "io.github.fantuz.DNSProxy.tests." + UUID().uuidString
    guard let store = UserDefaults(suiteName: suite) else { throw fail("no private test store") }
    defer { store.removePersistentDomain(forName: suite) }
    let first = Monitor(defaults: store)
    guard first.port == "5300", !first.active, store.data(forKey: SavedSettings.key) == nil else {
        throw fail("unexpected first launch state")
    }
    var options = ResolverOptions()
    options.cacheEntries = "512"
    options.padding = true
    try await first.apply(options, port: "5354", metricsPort: "9191", upstreamURL: upstream, bootstrapIP: "127.0.0.1")
    first.shutdown()
    let second = Monitor(defaults: store)
    guard second.port == "5354", second.metricsPort == "9191", second.upstreamURL == upstream,
          second.bootstrapIP == "127.0.0.1", second.options == options, !second.active else {
        throw fail("applied settings were not restored")
    }
    // Quick fields are kept at quit, but only as a set that would start.
    second.metricsPort = "9292"
    second.shutdown()
    guard Monitor(defaults: store).metricsPort == "9292" else { throw fail("an edited field was not kept at quit") }
    let invalid = Monitor(defaults: store)
    invalid.port = "not a port"
    invalid.shutdown()
    guard Monitor(defaults: store).port == "5354" else { throw fail("invalid settings replaced a good set") }

    store.set(Data("not json".utf8), forKey: SavedSettings.key)
    guard Monitor(defaults: store).port == "5300" else { throw fail("a damaged store was used") }
    store.removeObject(forKey: SavedSettings.key)
    let demo = Monitor(configuration: try LaunchOptions(["--demo"]), defaults: store)
    demo.shutdown()
    let attached = Monitor(configuration: try LaunchOptions(["--metrics-port", "9393"]), defaults: store)
    attached.shutdown()
    guard store.data(forKey: SavedSettings.key) == nil else { throw fail("a demo or read-only session saved settings") }
    // No store: nothing is read or written, as in every other model test.
    guard Monitor().port == "5300" else { throw fail("a monitor without a store read saved settings") }

    guard NativeTools.http3Supported(versionOutput: "dnsp-modern 0.0.0\nhttp3=yes\nprefer_h3=yes\n"),
          !NativeTools.http3Supported(versionOutput: "http3=yes\nprefer_h3=no\n"),
          !NativeTools.http3Supported(versionOutput: "note prefer_h3=yes\n"),
          !NativeTools.http3Supported(versionOutput: "") else { throw fail("capability parsing failed") }
    let probe = Monitor()
    guard probe.http3Available == nil else { throw fail("capability was assumed before asking") }
    await probe.refreshCapabilities()
    guard let available = probe.http3Available else {
        throw fail("the bundled resolver did not report its HTTP/3 capability")
    }
    var fast = ResolverOptions()
    fast.http3 = true
    do {
        try await probe.apply(fast, port: "5354", metricsPort: "9191", upstreamURL: upstream, bootstrapIP: "127.0.0.1")
        guard available, probe.options.http3 else { throw fail("unsupported HTTP/3 was accepted") }
    } catch let error as MonitorProblem {
        guard !available, error.message == Monitor.http3Unavailable, !probe.options.http3 else { throw error }
    }
    print("HTTP/3 with this Mac's system libcurl: \(available ? "available" : "not available")")
}
