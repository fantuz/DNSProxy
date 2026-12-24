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

    static func makeSession() -> URLSession {
        let config = URLSessionConfiguration.ephemeral
        config.connectionProxyDictionary = [:]
        config.httpShouldSetCookies = false
        config.httpCookieStorage = nil
        config.urlCredentialStorage = nil
        config.urlCache = nil
        config.timeoutIntervalForRequest = 2
        config.timeoutIntervalForResource = 2
        return URLSession(configuration: config, delegate: LocalOnly(), delegateQueue: nil)
    }

    static func read(_ url: URL, session: URLSession) async throws -> ResolverMetrics {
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
        return try ResolverMetrics.parse(body)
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
    let historyLabel = "Queries per second"

    var validationMessage: String? {
        MonitorSettings.validationError(port: port, metricsPort: metricsPort,
                                        upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
    }
    var canStart: Bool { !active && validationMessage == nil }
    var canConnect: Bool { !active && MonitorSettings.metricsURL(port: metricsPort) != nil }

    private var child: Process?
    private var session: URLSession?
    private var worker: Task<Void, Never>?
    private var stopTimer: Task<Void, Never>?
    private var forcedStop = false

    func connect() {
        guard !active else { return }
        guard let url = MonitorSettings.metricsURL(port: metricsPort) else {
            clear("Invalid port", "Use a metrics port from 1024 to 65535.")
            return
        }
        active = true
        clear("Connecting", "Reading aggregate metrics from the local resolver.")
        poll(url)
    }

    func start() {
        guard !active else { return }
        guard let settings = MonitorSettings(port: port, metricsPort: metricsPort,
                                             upstreamURL: upstreamURL, bootstrapIP: bootstrapIP) else {
            clear("Invalid settings", validationMessage ?? "Check the listener and upstream settings.")
            return
        }
        let app = Bundle.main.bundleURL.resolvingSymlinksInPath()
        let helper = app.appendingPathComponent("Contents/Helpers/dnsp-modern")
        guard helper.resolvingSymlinksInPath().path == helper.path,
              FileManager.default.isExecutableFile(atPath: helper.path) else {
            clear("Unavailable", "Reinstall the app with its matching resolver.")
            return
        }

        let process = Process()
        process.executableURL = helper
        process.arguments = settings.arguments
        // Never inherit launchd socket activation, proxy variables or debug settings.
        process.environment = ["NO_PROXY": "*"]
        process.standardInput = FileHandle.nullDevice
        process.standardOutput = FileHandle.nullDevice
        process.standardError = FileHandle.nullDevice
        process.terminationHandler = { [weak self] exited in
            Task { @MainActor in self?.finished(exited) }
        }
        let launched = ProcessInfo.processInfo.systemUptime
        do {
            try process.run()
        } catch {
            clear("Unavailable", "The resolver could not start. Check the app installation.")
            return
        }
        child = process
        forcedStop = false
        ownsProcess = true
        active = true
        clear("Starting", "Waiting for the local resolver to open its listeners.")
        poll(settings.metricsURL, launched: launched)
    }

    private func poll(_ url: URL, launched: TimeInterval? = nil) {
        let connection = LocalOnly.makeSession()
        session = connection
        worker = Task { [weak self] in
            var previous: (metrics: ResolverMetrics, time: TimeInterval)?
            // Give a failed bind time to exit. An older metrics listener on
            // the same port cannot establish readiness for our new child.
            if launched != nil { try? await Task.sleep(for: .milliseconds(250)) }
            while !Task.isCancelled {
                do {
                    let reading = try await LocalOnly.read(url, session: connection)
                    guard !Task.isCancelled, let self else { return }
                    let now = ProcessInfo.processInfo.systemUptime
                    if let launched {
                        guard self.child?.isRunning == true else { return }
                        guard reading.uptime <= now - launched + 0.5 else { throw MonitorError.invalidResponse }
                    }
                    if let previous, let rate = reading.rate(since: previous.metrics, elapsed: now - previous.time) {
                        self.history = Array(self.history.suffix(59)) + [rate]
                    } else {
                        self.history = []
                    }
                    previous = (reading, now)
                    self.metrics = reading.metrics
                    self.ready = true
                    self.status = self.ownsProcess ? "Running" : "Connected"
                    self.detail = self.ownsProcess
                        ? "Listening on 127.0.0.1:\(self.port). System DNS is unchanged."
                        : "Read-only monitoring. Disconnecting leaves the resolver running."
                } catch {
                    guard !Task.isCancelled else { return }
                    previous = nil
                    self?.clear("Unavailable", "No valid metrics. Check the local listener and port. Retrying.")
                }
                try? await Task.sleep(for: .seconds(1))
            }
        }
    }

    private func clear(_ label: String, _ message: String) {
        ready = false
        status = label
        detail = message
        metrics = []
        history = []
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
        cancelMonitoring()
        child = nil
        ownsProcess = false
        active = false
        if forcedStop {
            clear("Stopped", "The local resolver did not respond and was forced to quit.")
        } else if requested {
            clear("Stopped", "The local resolver has stopped.")
        } else {
            clear("Exited", "The resolver exited. Check both ports or connect to an existing resolver.")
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
