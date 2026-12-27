import Darwin
import Foundation

// Only pass arguments to the resolver packaged with this application. Keep
// validation errors independent of paths, domains, addresses and credentials.
struct ResolverOptions: Equatable, Codable {
    struct Invalid: LocalizedError {
        let message: String
        init(_ message: String) { self.message = message }
        var errorDescription: String? { message }
    }

    var listeners = "127.0.0.1"
    var metrics = true
    var allowedClients = ""

    var backupEnabled = false
    var backupURL = "https://dns.google/dns-query"
    var backupBootstrap = "8.8.8.8"
    var primaryShare = "50"
    var hedge = false
    var hedgeMS = "100"
    var caFile = ""
    var padding = false
    var forwardECS = false
    var zeroDoHID = false
    var http3 = false

    var cache = true
    var cacheEntries = "256"
    var serveStale = false
    var staleSeconds = "3600"
    var filtering = false
    var blocklists: [String] = []
    var allowlists: [String] = []
    var blockResponse = "refused"
    var reloadMS = "5000"
    static let responses = ["refused", "nxdomain", "nodata", "null"]

    var maxHostConnections = "8"
    var tcpPerSource = "32"
    var inflightPerSource = "96"
    var tcpIdleMS = "15000"
    var tcpIOMS = "15000"
    var dohConnectMS = "1500"
    var dohTimeoutMS = "3000"
    var udpReplyMax = "1232"

    init() {}

    // A saved file from an older or newer version may lack or add keys. Missing
    // keys keep their defaults; every value is validated again before a launch.
    init(from decoder: Decoder) throws {
        let saved = try decoder.container(keyedBy: CodingKeys.self)
        listeners = try saved.decodeIfPresent(String.self, forKey: .listeners) ?? listeners
        metrics = try saved.decodeIfPresent(Bool.self, forKey: .metrics) ?? metrics
        allowedClients = try saved.decodeIfPresent(String.self, forKey: .allowedClients) ?? allowedClients
        backupEnabled = try saved.decodeIfPresent(Bool.self, forKey: .backupEnabled) ?? backupEnabled
        backupURL = try saved.decodeIfPresent(String.self, forKey: .backupURL) ?? backupURL
        backupBootstrap = try saved.decodeIfPresent(String.self, forKey: .backupBootstrap) ?? backupBootstrap
        primaryShare = try saved.decodeIfPresent(String.self, forKey: .primaryShare) ?? primaryShare
        hedge = try saved.decodeIfPresent(Bool.self, forKey: .hedge) ?? hedge
        hedgeMS = try saved.decodeIfPresent(String.self, forKey: .hedgeMS) ?? hedgeMS
        caFile = try saved.decodeIfPresent(String.self, forKey: .caFile) ?? caFile
        padding = try saved.decodeIfPresent(Bool.self, forKey: .padding) ?? padding
        forwardECS = try saved.decodeIfPresent(Bool.self, forKey: .forwardECS) ?? forwardECS
        zeroDoHID = try saved.decodeIfPresent(Bool.self, forKey: .zeroDoHID) ?? zeroDoHID
        http3 = try saved.decodeIfPresent(Bool.self, forKey: .http3) ?? http3
        cache = try saved.decodeIfPresent(Bool.self, forKey: .cache) ?? cache
        cacheEntries = try saved.decodeIfPresent(String.self, forKey: .cacheEntries) ?? cacheEntries
        serveStale = try saved.decodeIfPresent(Bool.self, forKey: .serveStale) ?? serveStale
        staleSeconds = try saved.decodeIfPresent(String.self, forKey: .staleSeconds) ?? staleSeconds
        filtering = try saved.decodeIfPresent(Bool.self, forKey: .filtering) ?? filtering
        blocklists = try saved.decodeIfPresent([String].self, forKey: .blocklists) ?? blocklists
        allowlists = try saved.decodeIfPresent([String].self, forKey: .allowlists) ?? allowlists
        blockResponse = try saved.decodeIfPresent(String.self, forKey: .blockResponse) ?? blockResponse
        reloadMS = try saved.decodeIfPresent(String.self, forKey: .reloadMS) ?? reloadMS
        maxHostConnections = try saved.decodeIfPresent(String.self, forKey: .maxHostConnections) ?? maxHostConnections
        tcpPerSource = try saved.decodeIfPresent(String.self, forKey: .tcpPerSource) ?? tcpPerSource
        inflightPerSource = try saved.decodeIfPresent(String.self, forKey: .inflightPerSource) ?? inflightPerSource
        tcpIdleMS = try saved.decodeIfPresent(String.self, forKey: .tcpIdleMS) ?? tcpIdleMS
        tcpIOMS = try saved.decodeIfPresent(String.self, forKey: .tcpIOMS) ?? tcpIOMS
        dohConnectMS = try saved.decodeIfPresent(String.self, forKey: .dohConnectMS) ?? dohConnectMS
        dohTimeoutMS = try saved.decodeIfPresent(String.self, forKey: .dohTimeoutMS) ?? dohTimeoutMS
        udpReplyMax = try saved.decodeIfPresent(String.self, forKey: .udpReplyMax) ?? udpReplyMax
    }

    // Share limits between the editor and argv validation. Defaults follow
    // dnsp-modern.c and are omitted to preserve the basic launch command.
    struct Limit: Identifiable {
        let key: WritableKeyPath<ResolverOptions, String>
        let id: String
        let title: String
        let range: ClosedRange<Int>

        init(_ key: WritableKeyPath<ResolverOptions, String>, _ flag: String,
             _ title: String, _ range: ClosedRange<Int>) {
            self.key = key
            self.id = flag
            self.title = title
            self.range = range
        }
    }

    static let limits = [
        Limit(\.maxHostConnections, "--max-host-connections", "Upstream connections", 1...16),
        Limit(\.tcpPerSource, "--tcp-max-per-source", "TCP connections per source", 1...128),
        Limit(\.inflightPerSource, "--max-inflight-per-source", "Requests per source", 1...128),
        Limit(\.tcpIdleMS, "--tcp-idle-ms", "TCP idle timeout (ms)", 100...600000),
        Limit(\.tcpIOMS, "--tcp-io-ms", "TCP read and write deadline (ms)", 100...600000),
        Limit(\.dohConnectMS, "--doh-connect-ms", "HTTPS connection deadline (ms)", 100...60000),
        Limit(\.dohTimeoutMS, "--doh-timeout-ms", "Total HTTPS deadline (ms)", 100...60000),
        Limit(\.udpReplyMax, "--udp-reply-max", "UDP reply ceiling (bytes)", 512...4096)
    ]

    private func entries(_ text: String) -> [String] {
        text.split { $0 == "," || $0.isNewline }
            .map { String($0).trimmingCharacters(in: .whitespaces) }.filter { !$0.isEmpty }
    }

    private func address(_ text: String) -> [UInt8]? {
        guard !text.isEmpty, text.utf8.count < Int(INET6_ADDRSTRLEN),
              !text.utf8.contains(0), !text.contains("%") else { return nil }
        var ipv4 = in_addr()
        var ipv6 = in6_addr()
        if inet_pton(AF_INET, text, &ipv4) == 1 { return withUnsafeBytes(of: ipv4) { Array($0) } }
        if inet_pton(AF_INET6, text, &ipv6) == 1 { return withUnsafeBytes(of: ipv6) { Array($0) } }
        return nil
    }

    var listenerSummary: String { entries(listeners).joined(separator: ", ") }

    var warnings: [String] {
        var messages: [String] = []
        let localOnly = entries(listeners).allSatisfy { host in
            guard let ip = address(host) else { return false }
            return ip.count == 4 ? ip.first == 127 : ip.dropLast().allSatisfy { $0 == 0 } && ip.last == 1
        }
        if !localOnly {
            messages.append(entries(allowedClients).isEmpty
                ? tr("Other devices may reach your resolver. No client network restrictions are configured.")
                : tr("Other devices on the allowed networks may reach your resolver."))
        }
        if forwardECS { messages.append(tr("Forwarding ECS can disclose client subnet information to the provider.")) }
        if backupEnabled {
            messages.append(hedge
                ? tr("Delayed parallel requests can send a slow query to both providers before the first attempt fails.")
                : tr("Failover can send the same DNS query to both providers."))
        }
        return messages
    }

    private func number(_ text: String, _ range: ClosedRange<Int>, _ title: String) throws -> Int {
        guard (1...10).contains(text.utf8.count), text.utf8.allSatisfy({ (48...57).contains($0) }),
              let value = Int(text), range.contains(value) else {
            throw Invalid(tr("{0} must be between {1} and {2}.", title, String(range.lowerBound), String(range.upperBound)))
        }
        return value
    }

    private func validateFile(_ path: String) throws {
        guard path.hasPrefix("/"), path.utf8.count < Int(PATH_MAX), !path.utf8.contains(0),
              let info = try? URL(fileURLWithPath: path).resolvingSymlinksInPath()
                .resourceValues(forKeys: [.isRegularFileKey, .isReadableKey]),
              info.isRegularFile == true, info.isReadable == true else {
            throw Invalid(tr("Choose a readable file for each list and CA bundle."))
        }
    }

    private var policyFlags: [String] {
        blocklists.flatMap { ["--blocklist", $0] } + allowlists.flatMap { ["--allowlist", $0] }
            + ["--block-response", blockResponse, "--blocklist-reload-ms", reloadMS]
    }

    // Use after arguments(...) validates the exact same draft. The offline
    // parser needs no listener, upstream, TLS or client configuration.
    var policyArguments: [String]? {
        filtering ? ["--check-blocklists"] + policyFlags : nil
    }

    private func validatePolicy() throws {
        guard !blocklists.isEmpty, blocklists.count + allowlists.count <= 64 else {
            throw Invalid(tr("Choose at least one blocklist and at most 64 list files in total."))
        }
        guard Self.responses.contains(blockResponse) else { throw Invalid(tr("Choose a block response.")) }
        let interval = try number(reloadMS, 0...86400000, tr("File check interval"))
        guard interval == 0 || interval >= 100 else { throw Invalid(tr("File checks need 0 or at least 100 ms.")) }
    }

    private func upstream(_ url: String, _ bootstrap: String) throws -> String {
        guard bootstrap.utf8.count <= 512 else { throw Invalid(tr("Use up to eight numeric bootstrap addresses.")) }
        if let message = MonitorSettings.upstreamError(upstreamURL: url, bootstrapIP: bootstrap) {
            throw Invalid(message)
        }
        return MonitorSettings.bootstrapList(bootstrap).joined(separator: ",")
    }

    private func failoverFlags(primary: String) throws -> [String] {
        guard backupEnabled else { return [] }
        let pins = try upstream(backupURL, backupBootstrap)
        guard let original = MonitorSettings.upstreamHost(primary),
              let backup = MonitorSettings.upstreamHost(backupURL) else { throw Invalid(tr("Check both HTTPS URLs.")) }
        let sameHost = original == backup || (address(original) != nil && address(original) == address(backup))
        let firstPort = URLComponents(string: primary)?.port ?? 443
        let secondPort = URLComponents(string: backupURL)?.port ?? 443
        guard !sameHost || firstPort != secondPort else {
            throw Invalid(tr("Choose a different host or port for the backup resolver."))
        }
        var flags = ["--backup-upstream", backupURL]
        if !pins.isEmpty { flags += ["--backup-bootstrap-address", pins] }
        let share = try number(primaryShare, 1...99, tr("Primary deadline share"))
        if share != 50 { flags += ["--failover-primary-share", String(share)] }
        return flags
    }

    private func clientFlags() throws -> [String] {
        guard allowedClients.utf8.count <= 4096 else { throw Invalid(tr("The client network list is too long.")) }
        let clients = entries(allowedClients)
        guard clients.count <= 64, !clients.isEmpty || allowedClients.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
        else { throw Invalid(tr("Use up to 64 client addresses or networks.")) }
        var flags: [String] = []
        for network in clients {
            let parts = network.split(separator: "/", omittingEmptySubsequences: false)
            guard parts.count <= 2, let ip = address(String(parts[0])) else {
                throw Invalid(tr("Use numeric client addresses or networks such as 127.0.0.0/8."))
            }
            if parts.count == 2 {
                guard parts[1].count <= 3 else { throw Invalid(tr("Check the client network prefix.")) }
                _ = try number(String(parts[1]), 0...(ip.count * 8), tr("Network prefix"))
            }
            flags += ["--allow-client", network]
        }
        return flags
    }

    func arguments(port: String, metricsPort: String, upstreamURL: String, bootstrapIP: String) throws -> [String] {
        let args = try launchFlags(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
        if filtering {
            for file in blocklists + allowlists { try validateFile(file) }
        }
        if !caFile.isEmpty { try validateFile(caFile) }
        return args
    }

    // Diagnostics redraws after each sample. Only the apply and launch paths
    // in arguments(...) should touch the filesystem.
    private func launchFlags(port: String, metricsPort: String, upstreamURL: String, bootstrapIP: String) throws -> [String] {
        guard listeners.utf8.count <= 512, (1...8).contains(entries(listeners).count) else {
            throw Invalid(tr("Choose one to eight numeric DNS listener addresses."))
        }
        var args: [String] = []
        var seen = Set<[UInt8]>()
        for host in entries(listeners) {
            guard let ip = address(host), seen.insert(ip).inserted else {
                throw Invalid(tr("Use unique numeric IPv4 or IPv6 listener addresses without a scope."))
            }
            args += ["-l", host]
        }
        guard let dns = MonitorSettings.portNumber(port) else { throw Invalid(tr("Use a DNS port from 1024 to 65535.")) }
        let pins = try upstream(upstreamURL, bootstrapIP)
        args += ["-p", String(dns), "-s", upstreamURL]
        if metrics {
            guard let metric = MonitorSettings.portNumber(metricsPort), metric != dns else {
                throw Invalid(tr("Choose a separate metrics port from 1024 to 65535."))
            }
            args += ["-m", String(metric)]
        }
        if !pins.isEmpty { args += ["--bootstrap-address", pins] }
        if cache {
            args += ["--cache-entries", String(try number(cacheEntries, 1...1024, tr("Cache entries")))]
        }
        if serveStale {
            guard cache else { throw Invalid(tr("Enable the cache to serve stale answers.")) }
            args += ["--serve-stale", String(try number(staleSeconds, 1...259200, tr("Stale window in seconds")))]
        }
        if zeroDoHID { args.append("--doh-zero-id") }
        if padding { args.append("--edns-padding") }
        if forwardECS { args.append("--forward-ecs") }
        if http3 { args.append("--upstream-http=prefer-h3") }
        args.append(contentsOf: try failoverFlags(primary: upstreamURL))
        let defaults = Self()
        for limit in Self.limits {
            let value = try number(self[keyPath: limit.key], limit.range, tr(limit.title))
            if String(value) != defaults[keyPath: limit.key] { args += [limit.id, String(value)] }
        }
        guard let connect = Int(dohConnectMS), let timeout = Int(dohTimeoutMS), connect <= timeout else {
            throw Invalid(tr("The HTTPS connection deadline must fit within the total deadline."))
        }
        if hedge {
            let delay = try number(hedgeMS, 1...60000, tr("Parallel request delay"))
            guard backupEnabled, delay < timeout else {
                throw Invalid(tr("Parallel requests require a backup and a delay below the total HTTPS deadline."))
            }
            args += ["--upstream-hedge-ms", String(delay)]
        }
        args.append(contentsOf: try clientFlags())
        if filtering {
            try validatePolicy()
            args += policyFlags
        }
        if !caFile.isEmpty { args += ["--ca-file", caFile] }
        return args
    }

    // For local review only. Never use this redacted display string to run a command.
    func commandPreview(port: String, metricsPort: String, upstreamURL: String, bootstrapIP: String) throws -> String {
        var args = try launchFlags(port: port, metricsPort: metricsPort, upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
        for index in args.indices.dropLast() {
            switch args[index] {
            case "-s", "--backup-upstream":
                let authority = args[index + 1].dropFirst("https://".count).prefix { $0 != "/" }
                args[index + 1] = "https://\(authority)/…"
            case "--blocklist", "--allowlist", "--ca-file": args[index + 1] = "<file>"
            case "--allow-client": args[index + 1] = "<network>"
            case "--bootstrap-address", "--backup-bootstrap-address": args[index + 1] = "<addresses>"
            default: break
            }
        }
        return (["dnsp-modern"] + args).joined(separator: " ")
    }
}
