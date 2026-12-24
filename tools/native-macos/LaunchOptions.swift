import Foundation

struct MonitorProblem: LocalizedError {
    let message: String
    init(_ message: String) { self.message = message }
    var errorDescription: String? { message }
}

struct LaunchOptions {
    @MainActor static var current = LaunchOptions()
    var port: String?
    var pid: Int32?
    var demo = false
    var paused = false
    var charts = true
    var history = 60
    var timeout = 1.0
    var interval = 0.5
    var theme: String?

    static let help = """
    DNSProxy native macOS monitor. No Homebrew or Python required.
    --metrics-port PORT   Observe a local metrics listener (1024–65535)
    --pid PID             Inspect a running resolver
    --interval SECONDS    Refresh every 0.25–30 seconds
    --timeout SECONDS     Metrics timeout (0.2–5)
    --history SAMPLES     Chart length (20–300)
    --paused              Start in manual sampling mode
    --no-chart            Hide charts
    --theme THEME         system, light or dark for this session
    --windowed            Use the normal window (default)
    --demo                Show synthetic readings without a live connection
    --diagnose            Check the native package and exit
    The app uses only its bundled resolver. --binary and --gtk are unsupported.
    """

    init() {}

    init(_ options: [String]) throws {
        var args = options.makeIterator()
        let invalid = MonitorProblem("Invalid monitor option or value.")
        while let option = args.next() {
            switch option {
            case "--demo": demo = true
            case "--paused": paused = true
            case "--no-chart": charts = false
            case "--windowed": continue
            case "--metrics-port":
                guard let raw = args.next(), MonitorSettings.portNumber(raw) != nil else { throw invalid }
                port = raw
            case "--pid":
                guard let raw = args.next(), let number = Int32(raw), number > 0 else { throw invalid }
                pid = number
            case "--history":
                guard let raw = args.next(), let number = Int(raw), (20...300).contains(number) else { throw invalid }
                history = number
            case "--interval":
                guard let raw = args.next(), let seconds = Double(raw), (0.25...30).contains(seconds) else { throw invalid }
                interval = seconds
            case "--timeout":
                guard let raw = args.next(), let seconds = Double(raw), (0.2...5).contains(seconds) else { throw invalid }
                timeout = seconds
            case "--theme":
                guard let value = args.next(), ["light", "dark", "system"].contains(value) else { throw invalid }
                theme = value
            default: throw invalid
            }
        }
        if demo && (pid != nil || port != nil) { throw invalid }
    }
}
