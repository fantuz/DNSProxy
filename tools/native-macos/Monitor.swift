import Combine
import Darwin
import Foundation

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

    init(configuration: LaunchOptions = LaunchOptions()) {
        theme = configuration.theme ?? UserDefaults.standard.string(forKey: "monitorAppearance") ?? "system"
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
        }
    }

    var validationMessage: String? {
        do {
            _ = try arguments()
            return nil
        } catch { return error.localizedDescription }
    }

    var commandPreview: String {
        (try? options.commandPreview(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL,
                                     bootstrapIP: bootstrapIP)) ?? "Check the settings before starting."
    }

    private func arguments() throws -> [String] {
        try options.arguments(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
    }

    func apply(_ options: ResolverOptions, port: String, metricsPort: String, upstreamURL: String,
               bootstrapIP: String) async throws {
        guard !active && !checking else { throw MonitorProblem("Stop the session before editing.") }
        checking = true
        defer { checking = false }
        _ = try options.arguments(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
        if let args = options.policyArguments { try await NativeTools.validatePolicy(args) }
        try Task.checkCancellation()
        guard !active else { throw MonitorProblem("A session is already running.") }
        self.options = options
        self.port = port
        self.metricsPort = metricsPort
        self.upstreamURL = upstreamURL
        self.bootstrapIP = bootstrapIP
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
            clear("Invalid settings", validationMessage ?? "Check the listener and upstream settings.")
            return
        }
        guard let helper = NativeTools.resolver else {
            clear("Unavailable", "Reinstall the app with its matching resolver.")
            return
        }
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
    private func clear(_ label: String, _ message: String) {
        if label != status { appendMessage(label + " · " + message) }
        ready = false
        status = label
        detail = message
        metrics = []
        resetInterval()
    }

    func sampleNow() { requested = true }

    private func poll(_ url: URL?, launched: TimeInterval? = nil) {
        latest = nil
        lastSampleTime = nil
        resets = 0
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
            if !ready { appendMessage(demo ? "Demo sample" : "Receiving local metrics.") }
            ready = true
            status = paused ? "Paused" : (demo ? "Demo" : (ownsProcess ? "Running" : "Connected"))
            if demo { detail = "Synthetic data. No listener or DNS requests." }
            else if ownsProcess { detail = "DNS on \(options.listenerSummary) · port \(port). System DNS unchanged." }
            else { detail = "Read-only monitoring. Disconnecting leaves the resolver running." }
        } catch {
            guard !Task.isCancelled, generation == request else { return }
            clear("Unavailable", paused ? "No valid metrics. Try a manual refresh." : "No valid metrics. Check the local listener and port. Retrying.")
        }
    }

    func snapshot() throws -> Data {
        guard let latest, let lastSampleTime else { throw MonitorProblem("Collect a sample before exporting.") }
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
            clear("Exited", "Resolver exit code \(process.terminationStatus). Check ports and policy settings.")
        }
    }

    // AppKit may quit before an asynchronous stop finishes. Join the owned
    // resolver before returning, including when a stop is already in progress.
    func shutdown() {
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
