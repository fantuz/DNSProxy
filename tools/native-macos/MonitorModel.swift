import Darwin
import Foundation

struct Metric: Identifiable {
    let label: String
    let value: String
    var id: String { label }
}

struct MonitorSettings {
    let arguments: [String]
    let metricsURL: URL

    static func portNumber(_ text: String) -> UInt16? {
        guard (1...5).contains(text.utf8.count),
              text.utf8.allSatisfy({ (48...57).contains($0) }),
              let number = UInt16(text), number >= 1024 else { return nil }
        return number
    }

    // Connect validates only the metrics listener. It never starts a resolver.
    static func metricsURL(port: String) -> URL? {
        guard let number = portNumber(port) else { return nil }
        return URL(string: "http://127.0.0.1:\(number)/metrics")
    }

    private static func numericIP(_ text: String) -> Bool {
        guard !text.isEmpty, text.utf8.count < Int(INET6_ADDRSTRLEN),
              !text.contains("%"), !text.utf8.contains(0) else { return false }
        var v4 = in_addr()
        var v6 = in6_addr()
        return inet_pton(AF_INET, text, &v4) == 1 || inet_pton(AF_INET6, text, &v6) == 1
    }

    // Only accept an unambiguous HTTPS origin and optional path. Reject user
    // info, query secrets and URL escapes before placing anything in argv.
    static func upstreamHost(_ text: String) -> String? {
        guard text.utf8.count <= 2048, text.utf8.allSatisfy({ (33...126).contains($0) }),
              text.rangeOfCharacter(from: CharacterSet(charactersIn: "%\\@?#")) == nil,
              let parts = URLComponents(string: text, encodingInvalidCharacters: false),
              parts.scheme?.lowercased() == "https", parts.user == nil, parts.password == nil,
              let name = parts.host?.lowercased(), !name.isEmpty else { return nil }
        let authority = text.dropFirst("https://".count).prefix { $0 != "/" }.lowercased()
        let host = name.hasPrefix("[") && name.hasSuffix("]") ? String(name.dropFirst().dropLast()) : name
        let origin = host.contains(":") ? "[\(host)]" : host
        if let port = parts.port {
            guard (1...65535).contains(port), authority == "\(origin):\(port)" else { return nil }
        } else if authority != origin {
            return nil
        }
        if numericIP(host) { return host }
        let domain = host.hasSuffix(".") ? String(host.dropLast()) : host
        guard domain.utf8.count <= 253, domain.contains(where: { $0.isLetter }) else { return nil }
        for label in domain.split(separator: ".", omittingEmptySubsequences: false) {
            guard (1...63).contains(label.utf8.count), label.first != "-", label.last != "-",
                  label.allSatisfy({ $0.isLetter || $0.isNumber || $0 == "-" }) else { return nil }
        }
        return domain
    }

    static func validationError(port: String, metricsPort: String, upstreamURL: String, bootstrapIP: String) -> String? {
        guard let dns = portNumber(port), let metrics = portNumber(metricsPort) else {
            return tr("Use port numbers from 1024 to 65535.")
        }
        guard dns != metrics else { return tr("Choose different ports for DNS and metrics.") }
        return upstreamError(upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
    }

    static func bootstrapList(_ raw: String) -> [String] {
        raw.components(separatedBy: ",").map { $0.trimmingCharacters(in: .whitespaces) }
    }

    static func upstreamError(upstreamURL: String, bootstrapIP: String) -> String? {
        guard let host = upstreamHost(upstreamURL) else {
            return tr("Use an HTTPS address without credentials, escapes, a query or a fragment.")
        }
        if !bootstrapIP.isEmpty {
            guard !numericIP(host) else { return tr("Leave the bootstrap field empty for a numeric upstream.") }
            let addresses = bootstrapList(bootstrapIP)
            guard addresses.count <= 8, addresses.allSatisfy(numericIP) else {
                return tr("Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.")
            }
        }
        return nil
    }

    init?(port: String, metricsPort: String, upstreamURL: String, bootstrapIP: String) {
        guard Self.validationError(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL,
                                   bootstrapIP: bootstrapIP) == nil,
              let dns = Self.portNumber(port), let metrics = Self.portNumber(metricsPort),
              let url = Self.metricsURL(port: metricsPort) else { return nil }
        metricsURL = url
        var args = ["-l", "127.0.0.1", "-p", String(dns), "-s", upstreamURL, "-m", String(metrics)]
        if !bootstrapIP.isEmpty { args += ["--bootstrap-address", Self.bootstrapList(bootstrapIP).joined(separator: ",")] }
        arguments = args + ["--cache-entries", "256"]
    }
}

enum MonitorError: Error {
    case invalidResponse
    case tooLarge
}

struct ResolverMetrics {
    static let limit = 65536
    let queries: UInt64
    let cacheHits: UInt64
    let cacheEntries: UInt64
    let upstream: UInt64
    let failures: UInt64
    let inFlight: UInt64
    let uptime: Double

    var metrics: [Metric] {
        [
            Metric(label: "Queries", value: String(queries)),
            Metric(label: "Cache hits", value: String(cacheHits)),
            Metric(label: "Cache entries", value: String(cacheEntries)),
            Metric(label: "Upstream", value: String(upstream)),
            Metric(label: "Failures", value: String(failures)),
            Metric(label: "In flight", value: String(inFlight))
        ]
    }

    func rate(since previous: ResolverMetrics, elapsed: TimeInterval) -> Double? {
        guard uptime >= previous.uptime, queries >= previous.queries,
              elapsed.isFinite, elapsed > 0 else { return nil }
        let rate = Double(queries - previous.queries) / elapsed
        return rate.isFinite ? rate : nil
    }

    // dnsp-modern.c's Prometheus response also contains build labels and
    // other values. Only these numeric aggregates can reach the dashboard.
    static func parse(_ data: Data) throws -> ResolverMetrics {
        guard data.count <= limit else { throw MonitorError.tooLarge }
        guard let text = String(data: data, encoding: .utf8) else { throw MonitorError.invalidResponse }
        let udp = "dnsp_queries_total{transport=\"udp\"}"
        let tcp = "dnsp_queries_total{transport=\"tcp\"}"
        let hits = "dnsp_cache_hits_total"
        let entries = "dnsp_cache_entries"
        let requests = "dnsp_upstream_requests_total"
        let failed = "dnsp_upstream_failures_total"
        let pending = "dnsp_queries_inflight"
        let seconds = "dnsp_uptime_seconds"
        let wanted: Set<String> = [udp, tcp, hits, entries, requests, failed, pending, seconds]
        var values = [String: String]()
        for line in text.split(whereSeparator: { $0.isNewline }) where !line.hasPrefix("#") {
            let fields = line.split(whereSeparator: { $0 == " " || $0 == "\t" })
            guard let first = fields.first, wanted.contains(String(first)) else { continue }
            let key = String(first)
            guard fields.count == 2, values[key] == nil else { throw MonitorError.invalidResponse }
            values[key] = String(fields[1])
        }
        func integer(_ key: String) throws -> UInt64 {
            guard let raw = values[key], raw.utf8.allSatisfy({ (48...57).contains($0) }),
                  let value = UInt64(raw) else { throw MonitorError.invalidResponse }
            return value
        }
        let (total, overflow) = try integer(udp).addingReportingOverflow(integer(tcp))
        guard !overflow, let raw = values[seconds],
              raw.utf8.allSatisfy({ (48...57).contains($0) || $0 == 46 }),
              let uptime = Double(raw), uptime.isFinite, uptime >= 0 else { throw MonitorError.invalidResponse }
        return try ResolverMetrics(queries: total, cacheHits: integer(hits), cacheEntries: integer(entries),
                                   upstream: integer(requests), failures: integer(failed),
                                   inFlight: integer(pending), uptime: uptime)
    }
}
