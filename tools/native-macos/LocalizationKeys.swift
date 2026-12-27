import Foundation

// Text that the model keeps in English and the window translates when it shows
// it: state names, the detail line, counter and telemetry labels, limit titles.
// The log, exports, `--diagnose` and the tests read the English form.
//
// Every string here must have a translation in each catalog. The native tests
// build a telemetry report and check that all of its titles and labels are
// listed, and tests/test_macos_localization.py checks this file against the
// catalogs and against the status lines in Monitor.swift.
extension L10n {
    static let displayKeys: [String] = [
        statusKeys, detailKeys, counterKeys, pageKeys, limitKeys, serviceKeys, telemetryKeys
    ].flatMap { $0 }

    static let statusKeys = [
        "Idle", "Paused", "Demo", "Ready to start", "Invalid port", "Connecting", "Invalid settings",
        "Unavailable", "Starting", "Launched", "Running", "Connected", "Disconnected", "Stopping",
        "Stopped", "Exited"
    ]

    static let detailKeys = [
        "Start a local resolver or connect to an existing metrics listener.",
        "Synthetic data. No listener or DNS requests.",
        "Options validated for the next local resolver.",
        "Use a metrics port from 1024 to 65535.",
        "Reading aggregate metrics from the local resolver.",
        "Reinstall the app with its matching resolver.",
        "The resolver could not start. Check the app installation.",
        "Waiting for the local resolver to open its listeners.",
        "Metrics are disabled. Check process status in the inspector.",
        "DNS on {0} · port {1}. System DNS unchanged.",
        "Read-only monitoring. Disconnecting leaves the resolver running.",
        "No valid metrics. Try a manual refresh.",
        "No valid metrics. Check the local listener and port. Retrying.",
        "Monitoring stopped. The existing resolver was left running.",
        "Waiting for the local resolver to exit.",
        "The local resolver did not respond and was forced to quit.",
        "The local resolver has stopped.",
        "Resolver exit code {0}. Check ports and policy settings."
    ]

    static let counterKeys = ["Queries", "Cache hits", "Cache entries", "Upstream", "Failures", "In flight"]

    static let pageKeys = ["Overview", "Monitoring", "Process", "Diagnostics", "All", "Client p95", "Upstream p95"]

    static let limitKeys = [
        "Upstream connections", "TCP connections per source", "Requests per source", "TCP idle timeout (ms)",
        "TCP read and write deadline (ms)", "HTTPS connection deadline (ms)", "Total HTTPS deadline (ms)",
        "UDP reply ceiling (bytes)"
    ]

    static let serviceKeys = ["Checking…", "Not loaded", "Waiting", "Scheduled", "Loaded"]

    static let telemetryKeys = [
        "Sample health", "Recent interval", "Estimated latency", "Client DNS replies", "Upstream attempts",
        "Upstream endpoints", "Mean transfer durations", "Cache and filtering", "Capacity and TCP",
        "Interval", "Duration", "Resolver uptime", "Reset", "Live", "Baseline",
        "All queries", "UDP queries", "TCP queries", "Cache hit rate", "Upstream failure rate", "Connection reuse",
        "Client p50", "Client p99", "Upstream p50", "Upstream p99",
        "Started", "Completed", "Successful", "Failed", "Timed out", "Reused connections", "New connections",
        "HTTP/1 replies", "HTTP/2 replies", "HTTP/3 replies",
        "Primary attempts", "Primary replies", "Primary failures", "Primary race wins",
        "Backup attempts", "Backup replies", "Backup failures", "Backup race wins",
        "Hedges started", "Hedges suppressed", "Hedges cancelled", "Queue", "First byte",
        "Cache misses", "Stale replies", "Satisfied queries", "Blocked queries", "Blocked aliases",
        "Coalesced UDP queries", "Deny entries", "Allow entries", "Policy generation", "Policy age",
        "Policy memory", "Successful reloads", "Failed reloads", "Active attempts", "TCP clients",
        "Overload rejections", "Rejected by source limit", "Rejected by capacity", "TCP accepted", "TCP closed",
        "Idle timeouts", "I/O timeouts", "Invalid queries", "Invalid replies", "Truncated replies"
    ]

    // Shown as written in every language: protocol names and DNS reply codes.
    static let untranslated: Set<String> = [
        "UDP", "TCP", "TLS", "NOERROR", "NXDOMAIN", "SERVFAIL", "REFUSED", "FORMERR", "NOTIMP", "BADVERS", "OTHER"
    ]
}
