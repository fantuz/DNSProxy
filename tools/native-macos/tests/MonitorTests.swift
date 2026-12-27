import Foundation

@MainActor
func monitorTests() async throws {
    let usage = MonitorProblem("CLI or monitor validation failed.")
    let cli = try LaunchOptions(["--theme", "dark", "--demo", "--no-chart", "--paused",
                                 "--interval", "0.25", "--timeout", "0.2", "--history", "20"])
    guard cli.demo, cli.paused, !cli.charts, cli.theme == "dark", cli.interval == 0.25,
          cli.timeout == 0.2, cli.history == 20 else { throw usage }
    for args in [["--demo", "--metrics-port", "9090"], ["--pid", "0"], ["--interval", "nan"],
                 ["--timeout", "6"], ["--history", "301"], ["--gtk"], ["--binary", "/tmp/demo"]] {
        guard (try? LaunchOptions(args)) == nil else { throw usage }
    }
    let events = ResolverEvents()
    defer { events.close() }
    events.accept(Data("level=error event=listener_fai".utf8))
    events.accept(Data("led message=https://private.invalid/path\n".utf8))
    let lines = events.drain()
    guard lines.count == 1, lines[0].contains("Listener failed"), !lines[0].contains("private")
    else { throw MonitorProblem("Diagnostic redaction failed.") }
    let demo = Monitor(configuration: cli)
    defer { demo.shutdown() }
    demo.upstreamURL = "https://private.invalid/secret"
    demo.start()
    demo.connect()
    guard !demo.ownsProcess && !demo.ready else { throw usage }
    demo.sampleNow()
    for _ in 0..<100 where !demo.ready { try await Task.sleep(for: .milliseconds(25)) }
    let export = try demo.snapshot()
    let object = try JSONSerialization.jsonObject(with: export) as? [String: Any]
    guard demo.ready, demo.paused, object?["demo"] as? Bool == true,
          !String(decoding: export, as: UTF8.self).contains("private.invalid")
    else { throw MonitorProblem("Synthetic monitoring or export failed.") }
    let draft = Monitor()
    let root = FileManager.default.temporaryDirectory
    let rules = root.appendingPathComponent(UUID().uuidString + " fixture.txt")
    try Data("block.invalid\n".utf8).write(to: rules)
    defer { try? FileManager.default.removeItem(at: rules) }
    var options = ResolverOptions()
    options.filtering = true
    options.blocklists = [rules.path]
    try await draft.apply(options, port: "5354", metricsPort: "9191", upstreamURL: "https://fixture.invalid/dns-query",
                          bootstrapIP: "127.0.0.1")
    guard draft.port == "5354", draft.options.filtering, !draft.commandPreview.contains(rules.path) else { throw usage }
    try Data("invalid domain with spaces /?\n".utf8).write(to: rules)
    do {
        try await draft.apply(options, port: "5355", metricsPort: "9090", upstreamURL: "https://fixture.invalid/",
                              bootstrapIP: "127.0.0.1")
        throw usage
    } catch let error as MonitorProblem {
        guard error.message.contains("rejected"), draft.port == "5354" else { throw error }
    }
    let missing = root.appendingPathComponent(UUID().uuidString).path
    do {
        try await NativeTools.validatePolicy(["--check-blocklists", "--blocklist", missing])
        throw usage
    } catch let error as MonitorProblem {
        guard !error.message.contains(missing), error.message.contains("rejected") else { throw error }
    }
    guard !draft.active else { throw usage }
}
