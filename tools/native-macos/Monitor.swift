import Combine
import Darwin
import Foundation
import os

// A different local application may occupy this port. Never follow its
// redirects, supply credentials, or persist responses between sessions.
private final class LocalOnly: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask,
                    willPerformHTTPRedirection response: HTTPURLResponse, newRequest request: URLRequest,
                    completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }

    func urlSession(_ session: URLSession, task: URLSessionTask, didReceive challenge: URLAuthenticationChallenge,
                    completionHandler: @escaping (URLSession.AuthChallengeDisposition, URLCredential?) -> Void) {
        completionHandler(.cancelAuthenticationChallenge, nil)
    }

    static func makeSession(timeout: Double) -> URLSession {
        let config = URLSessionConfiguration.ephemeral
        config.connectionProxyDictionary = [:]
        config.httpShouldSetCookies = false
        config.httpCookieStorage = nil
        config.urlCredentialStorage = nil
        config.urlCache = nil
        config.timeoutIntervalForRequest = timeout
        config.timeoutIntervalForResource = timeout
        return URLSession(configuration: config, delegate: LocalOnly(), delegateQueue: nil)
    }

    static func read(_ url: URL, session: URLSession) async throws -> TelemetrySample {
        let (bytes, response) = try await session.bytes(from: url)
        defer { bytes.task.cancel() }
        guard let http = response as? HTTPURLResponse, http.url == url, http.statusCode == 200,
              http.mimeType == "text/plain", http.expectedContentLength <= Int64(ResolverMetrics.limit)
        else { throw MonitorError.invalidResponse }
        var body = Data()
        for try await byte in bytes {
            guard body.count < ResolverMetrics.limit else { throw MonitorError.tooLarge }
            body.append(byte)
        }
        return try TelemetrySample.parse(body)
    }
}

@MainActor
final class Monitor: ObservableObject {
    @Published var port = "5300"
    @Published var metricsPort = "9090"
    @Published var upstreamURL = "https://cloudflare-dns.com/dns-query" {
        didSet {
            if MonitorSettings.upstreamHost(oldValue) != MonitorSettings.upstreamHost(upstreamURL) {
                bootstrapIP = ""
            }
        }
    }
    @Published var bootstrapIP = "1.1.1.1"
    @Published private(set) var active = false
    @Published private(set) var ownsProcess = false
    @Published private(set) var ready = false
    @Published private(set) var status = "Idle"
    @Published private(set) var detail = "Start a local resolver or connect to an existing metrics listener."
    // The same line as a catalog key and its values. Status and detail stay in English for the log,
    // exports and tests; the window shows them through `tr` and `detailText`.
    @Published private(set) var detailKey = "Start a local resolver or connect to an existing metrics listener."
    private(set) var detailArguments: [String] = []
    var detailText: String { L10n.string(detailKey, detailArguments) }
    @Published private(set) var metrics: [Metric] = []
    @Published private(set) var history: [Double] = []
    @Published var selectedPID: Int32?
    @Published var options = ResolverOptions()
    @Published var historyLimit = 60 { didSet { trimSeries() } }
    @Published var interval = 0.5
    @Published var timeout = 1.0
    @Published var showCharts = true
    @Published var paused = false {
        didSet {
            if paused != oldValue && monitoring {
                resetInterval()
                if paused { status = "Paused" }
                else { sampleNow() }
            }
        }
    }
    @Published private(set) var series: [String: [Double]] = [:]
    @Published private(set) var currentReport: TelemetryReport?
    @Published private(set) var lastSampleTime: Date?
    @Published private(set) var collectionMS = 0.0
    @Published private(set) var lastInterval = 0.0
    @Published private(set) var resets = 0
    @Published private(set) var messages: [String] = []
    @Published private(set) var demo = false
    @Published private(set) var checking = false
    @Published var theme: String
    // nil until the bundled resolver has been asked, or when it cannot be asked.
    @Published private(set) var http3Available: Bool?
    // The app sets this. Tests and command-line checks leave it empty.
    var notify: ((_ title: String, _ body: String) -> Void)?
    // Fixed, redacted event text only: the same lines the session log shows.
    private static let log = Logger(subsystem: "io.github.fantuz.DNSProxy", category: "monitor")
    private let defaults: UserDefaults?
    private let transient: Bool
    private var backupRequests: Double?
    private var lastFailoverNotice = -Double.infinity
    private var latest: TelemetrySample?
    private var window = TelemetryWindow()
    private var baselineTime: Double?
    private var child: Process?
    private var session: URLSession?
    private var worker: Task<Void, Never>?
    private var stopTimer: Task<Void, Never>?
    private var events: ResolverEvents?
    private var eventTask: Task<Void, Never>?
    private var forcedStop = false
    private var requested = false
    private var generation = 0
    var ownedPID: Int32? { child?.processIdentifier }
    var monitoring: Bool { active && (!ownsProcess || options.metrics) && stopTimer == nil }

    // Without `defaults` nothing is read or saved: the model tests and the
    // synthetic demo always start from the built-in settings.
    init(configuration: LaunchOptions = LaunchOptions(), defaults: UserDefaults? = nil) {
        self.defaults = defaults
        transient = configuration.demo || configuration.port != nil
        theme = configuration.theme ?? UserDefaults.standard.string(forKey: "monitorAppearance") ?? "system"
        if let saved = defaults.flatMap({ SavedSettings.load(from: $0) }) { restore(saved) }
        interval = configuration.interval
        timeout = configuration.timeout
        historyLimit = configuration.history
        showCharts = configuration.charts
        paused = configuration.paused
        selectedPID = configuration.pid
        demo = configuration.demo
        if demo {
            active = true
            clear("Demo", "Synthetic data. No listener or DNS requests.")
            poll(nil)
        } else if let initial = configuration.port {
            metricsPort = initial
            connect()
        } else if configuration.pid == nil, defaults?.bool(forKey: BackgroundSettings.autoStartKey) == true,
                  canStart {
            start()
        }
    }

    private func restore(_ saved: SavedSettings) {
        port = saved.port
        metricsPort = saved.metricsPort
        // Changing the host clears the bootstrap field, so set the address first.
        upstreamURL = saved.upstreamURL
        bootstrapIP = saved.bootstrapIP
        options = saved.options
    }

    // Save only settings that would start: a half-typed field never replaces a good set.
    private func persist() {
        guard let defaults, !transient, (try? arguments()) != nil else { return }
        var saved = SavedSettings()
        saved.port = port
        saved.metricsPort = metricsPort
        saved.upstreamURL = upstreamURL
        saved.bootstrapIP = bootstrapIP
        saved.options = options
        saved.save(to: defaults)
    }

    func refreshCapabilities() async {
        http3Available = await NativeTools.probeHTTP3()
    }

    static var http3Unavailable: String {
        tr("HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.")
    }

    var validationMessage: String? {
        do {
            _ = try arguments()
            return nil
        } catch { return error.localizedDescription }
    }

    var commandPreview: String {
        (try? options.commandPreview(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL,
                                     bootstrapIP: bootstrapIP)) ?? tr("Check the settings before starting.")
    }

    private func arguments() throws -> [String] {
        if options.http3 && http3Available == false { throw MonitorProblem(Self.http3Unavailable) }
        return try options.arguments(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL,
                                     bootstrapIP: bootstrapIP)
    }

    func apply(_ options: ResolverOptions, port: String, metricsPort: String, upstreamURL: String,
               bootstrapIP: String) async throws {
        guard !active && !checking else { throw MonitorProblem(tr("Stop the session before editing.")) }
        checking = true
        defer { checking = false }
        if options.http3 && http3Available == false { throw MonitorProblem(Self.http3Unavailable) }
        _ = try options.arguments(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
        if let args = options.policyArguments { try await NativeTools.validatePolicy(args) }
        try Task.checkCancellation()
        guard !active else { throw MonitorProblem(tr("A session is already running.")) }
        self.options = options
        self.port = port
        self.metricsPort = metricsPort
        self.upstreamURL = upstreamURL
        self.bootstrapIP = bootstrapIP
        persist()
        clear("Ready to start", "Options validated for the next local resolver.")
    }

    var canStart: Bool { !active && !checking && !demo && validationMessage == nil }
    var canConnect: Bool { !active && !checking && !demo && MonitorSettings.metricsURL(port: metricsPort) != nil }

    func connect() {
        guard !active && !checking && !demo else { return }
        guard let url = MonitorSettings.metricsURL(port: metricsPort) else {
            clear("Invalid port", "Use a metrics port from 1024 to 65535.")
            return
        }
        active = true
        clear("Connecting", "Reading aggregate metrics from the local resolver.")
        poll(url)
    }

    func start() {
        guard !active && !checking && !demo else { return }
        guard let args = try? arguments() else {
            clear("Invalid settings", validationMessage ?? tr("Check the listener and upstream settings."))
            return
        }
        guard let helper = NativeTools.resolver else {
            clear("Unavailable", "Reinstall the app with its matching resolver.")
            return
        }
        persist()
        let process = Process()
        process.executableURL = helper
        process.arguments = args
        process.environment = ["NO_PROXY": "*"]
        process.standardInput = FileHandle.nullDevice
        process.standardOutput = FileHandle.nullDevice
        let log = ResolverEvents()
        process.standardError = log.pipe
        process.terminationHandler = { [weak self] exited in
            Task { @MainActor in self?.finished(exited) }
        }
        let launched = ProcessInfo.processInfo.systemUptime
        do { try process.run() } catch {
            log.close()
            clear("Unavailable", "The resolver could not start. Check the app installation.")
            return
        }
        child = process
        events = log
        eventTask = Task { [weak self] in
            while !Task.isCancelled {
                self?.flushEvents()
                try? await Task.sleep(for: .milliseconds(500))
            }
        }
        forcedStop = false
        ownsProcess = true
        active = true
        if options.metrics, let url = MonitorSettings.metricsURL(port: metricsPort) {
            clear("Starting", "Waiting for the local resolver to open its listeners.")
            poll(url, launched: launched)
        } else {
            clear("Launched", "Metrics are disabled. Check process status in the inspector.")
        }
    }

    private func appendMessage(_ message: String) {
        Self.log.notice("\(message, privacy: .public)")
        let time = Date.now.formatted(date: .omitted, time: .standard)
        messages = Array(messages.suffix(99)) + ["\(time)   \(message)"]
    }
    private func flushEvents() { events?.drain().forEach { appendMessage($0) } }
    func clearMessages() { messages.removeAll() }

    private func resetInterval() {
        generation += 1
        baselineTime = nil
        lastInterval = 0
        currentReport = nil
        window.reset()
        series = [:]
        history = []
    }
    private func trimSeries() {
        series = series.mapValues { Array($0.suffix(max(1, historyLimit))) }
        history = series["All"] ?? []
    }
    private func describe(_ message: String, _ arguments: [String] = []) {
        detailArguments = arguments
        detailKey = message
        detail = L10n.fill(message, arguments)
    }
    private func clear(_ label: String, _ message: String, _ arguments: [String] = []) {
        if label != status { appendMessage(label + " · " + L10n.fill(message, arguments)) }
        ready = false
        status = label
        describe(message, arguments)
        metrics = []
        resetInterval()
    }

    func sampleNow() { requested = true }

    private func poll(_ url: URL?, launched: TimeInterval? = nil) {
        latest = nil
        lastSampleTime = nil
        resets = 0
        backupRequests = nil
        requested = !paused
        if paused { status = "Paused" }
        worker = Task { [weak self] in
            var tick = 0
            var next = 0.0
            if launched != nil { try? await Task.sleep(for: .milliseconds(250)) }
            while !Task.isCancelled {
                guard let self else { return }
                let now = ProcessInfo.processInfo.systemUptime
                if self.requested || (!self.paused && now >= next) {
                    self.requested = false
                    await self.collect(url, launched: launched, tick: tick)
                    next = now + self.interval
                    tick += 1
                }
                try? await Task.sleep(for: .milliseconds(50))
            }
        }
    }

    private func collect(_ url: URL?, launched: TimeInterval?, tick: Int) async {
        let request = generation
        let started = ProcessInfo.processInfo.systemUptime
        do {
            let sample: TelemetrySample
            if let url {
                let connection = LocalOnly.makeSession(timeout: timeout)
                session = connection
                defer { connection.invalidateAndCancel() }
                sample = try await LocalOnly.read(url, session: connection)
            } else if demo {
                sample = TelemetrySample.demo(tick: tick)
            } else { return }
            guard !Task.isCancelled, generation == request else { return }
            let now = ProcessInfo.processInfo.systemUptime
            if let launched {
                guard child?.isRunning == true else { return }
                guard sample.base.uptime <= now - launched + 0.5 else { throw MonitorError.invalidResponse }
            }
            collectionMS = (now - started) * 1000
            lastSampleTime = .now
            latest = sample
            lastInterval = baselineTime.map { now - $0 } ?? 0
            let report = window.update(sample: sample, elapsed: lastInterval)
            baselineTime = now
            if report.reset {
                resets += 1
                series.removeAll()
                lastInterval = 0
            }
            currentReport = report
            var values = series
            for key in ["All", "UDP", "TCP", "Client p95", "Upstream p95"] {
                if let rate = report.rates[key], rate.isFinite {
                    values[key] = Array((values[key] ?? []).suffix(historyLimit - 1)) + [rate]
                } else { values[key] = [] }
            }
            series = values
            history = values["All"] ?? []
            metrics = sample.base.metrics
            noteFailover(sample, reset: report.reset, now: now)
            if !ready { appendMessage(demo ? "Demo sample" : "Receiving local metrics.") }
            ready = true
            status = paused ? "Paused" : (demo ? "Demo" : (ownsProcess ? "Running" : "Connected"))
            if demo { describe("Synthetic data. No listener or DNS requests.") }
            else if ownsProcess {
                describe("DNS on {0} · port {1}. System DNS unchanged.", [options.listenerSummary, port])
            } else { describe("Read-only monitoring. Disconnecting leaves the resolver running.") }
        } catch {
            guard !Task.isCancelled, generation == request else { return }
            clear("Unavailable", paused ? "No valid metrics. Try a manual refresh." : "No valid metrics. Check the local listener and port. Retrying.")
        }
    }

    // With hedging the backup is used routinely, so only plain failover counts.
    // One notice per ten minutes keeps a flapping provider from flooding the user.
    private func noteFailover(_ sample: TelemetrySample, reset: Bool, now: TimeInterval) {
        guard ownsProcess, options.backupEnabled, !options.hedge,
              let total = sample.counters["backup_requests"] else { return }
        defer { backupRequests = total }
        guard !reset, let before = backupRequests, total > before, now - lastFailoverNotice >= 600 else { return }
        lastFailoverNotice = now
        appendMessage("Failover · Queries are being sent to the backup provider.")
        notify?(tr("DNSProxy is using the backup provider"), tr("The primary DNS provider did not answer in time."))
    }

    func snapshot() throws -> Data {
        guard let latest, let lastSampleTime else { throw MonitorProblem(tr("Collect a sample before exporting.")) }
        let report: [String: Any] = [
            "format": 1, "demo": demo, "paused": paused, "status": status, "retained": !ready,
            "sampleTime": ISO8601DateFormatter().string(from: lastSampleTime),
            "ageSeconds": max(0, -lastSampleTime.timeIntervalSinceNow), "collectionMS": collectionMS,
            "intervalSeconds": lastInterval, "resets": resets, "counters": latest.counters,
            "rates": currentReport?.rates ?? [:], "history": series
        ]
        return try JSONSerialization.data(withJSONObject: report, options: [.prettyPrinted, .sortedKeys])
    }

    private func cancelMonitoring() {
        worker?.cancel()
        worker = nil
        session?.invalidateAndCancel()
        session = nil
    }

    func stop() {
        guard active, stopTimer == nil else { return }
        cancelMonitoring()
        guard let child else {
            active = false
            clear("Disconnected", "Monitoring stopped. The existing resolver was left running.")
            return
        }
        clear("Stopping", "Waiting for the local resolver to exit.")
        if child.isRunning { child.terminate() }
        stopTimer = Task { [weak self] in
            try? await Task.sleep(for: .seconds(3))
            guard !Task.isCancelled else { return }
            self?.forceIfRunning(child)
        }
    }

    private func forceIfRunning(_ process: Process) {
        guard child === process, process.isRunning, process.processIdentifier > 0 else { return }
        forcedStop = Darwin.kill(process.processIdentifier, SIGKILL) == 0
    }

    private func finished(_ process: Process) {
        guard process === child else { return }
        let requested = stopTimer != nil
        stopTimer?.cancel()
        stopTimer = nil
        flushEvents()
        events?.close()
        events = nil
        eventTask?.cancel()
        eventTask = nil
        cancelMonitoring()
        child = nil
        ownsProcess = false
        active = false
        if forcedStop {
            clear("Stopped", "The local resolver did not respond and was forced to quit.")
        } else if requested {
            clear("Stopped", "The local resolver has stopped.")
        } else {
            clear("Exited", "Resolver exit code {0}. Check ports and policy settings.", [String(process.terminationStatus)])
            notify?(tr("The DNSProxy resolver stopped"), tr("It exited on its own. Open DNSProxy to check ports and settings."))
        }
    }

    // AppKit may quit before an asynchronous stop finishes. Join the owned
    // resolver before returning, including when a stop is already in progress.
    func shutdown() {
        if !active { persist() }
        stop()
        guard let child else { return }
        let deadline = ProcessInfo.processInfo.systemUptime + 3
        while child.isRunning && ProcessInfo.processInfo.systemUptime < deadline {
            Thread.sleep(forTimeInterval: 0.02)
        }
        forceIfRunning(child)
        child.waitUntilExit()
        finished(child)
    }
}
