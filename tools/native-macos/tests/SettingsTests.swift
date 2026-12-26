import Foundation

// Compile alongside the native model tests. Never spawn a resolver, send a
// query or include any caller-provided text in a failure message.
private enum OptionTestError: Error {
    case wrongArguments, unexpectedSuccess, missingWarning, unsafePreview
}

private func checkOptions(_ condition: Bool) throws {
    guard condition else { throw OptionTestError.wrongArguments }
}

private func command(_ options: ResolverOptions, metrics: String = "9090") throws -> [String] {
    try options.arguments(port: "5300", metricsPort: metrics,
                          upstreamURL: "https://primary.invalid/fixture", bootstrapIP: "192.0.2.5, ::1")
}

private func rejectOptions(_ options: ResolverOptions) throws {
    do {
        _ = try command(options)
    } catch is ResolverOptions.Invalid {
        return
    }
    throw OptionTestError.unexpectedSuccess
}

func advancedSettingsTests() throws {
    var options = ResolverOptions()
    let basic = MonitorSettings(port: "5300", metricsPort: "9090", upstreamURL: "https://primary.invalid/fixture",
                                bootstrapIP: "192.0.2.5, ::1")
    let defaults = try command(options)
    try checkOptions(basic?.arguments == defaults && options.policyArguments == nil && options.warnings.isEmpty)

    options.listeners = "127.0.0.1,\n ::1"
    options.allowedClients = "127.0.0.0/8, ::1/128"
    let both = try command(options)
    try checkOptions(Array(both.prefix(4)) == ["-l", "127.0.0.1", "-l", "::1"])
    try checkOptions(Array(both.suffix(4)) == ["--allow-client", "127.0.0.0/8", "--allow-client", "::1/128"])
    try checkOptions(options.listenerSummary == "127.0.0.1, ::1" && options.warnings.isEmpty)
    options.metrics = false
    try checkOptions(!command(options, metrics: "").contains("-m"))
    options.listeners = (1...8).map { "192.0.2.\($0)" }.joined(separator: ",")
    try checkOptions(command(options).filter { $0 == "-l" }.count == 8)
    guard options.warnings.count == 1 else { throw OptionTestError.missingWarning }
    options.listeners += ",192.0.2.9"
    try rejectOptions(options)
    for bad in ["", ",", "host.invalid", "127.0.0.1/8", "fe80::1%en0", "::1,0:0:0:0:0:0:0:1", "127.0.0.1\0"] {
        options.listeners = bad
        try rejectOptions(options)
    }
    options = ResolverOptions()
    options.allowedClients = Array(repeating: "192.0.2.0/24", count: 64).joined(separator: "\n")
    try checkOptions(command(options).filter { $0 == "--allow-client" }.count == 64)
    options.allowedClients += "\n::1"
    try rejectOptions(options)
    for bad in [",,", "host.invalid", "127.0.0.1/33", "::1/129", "::1/-1", "/16", "::/0/1", "127.0.0.1/"] {
        options.allowedClients = bad
        try rejectOptions(options)
    }
    try checkUpstreams()
    try checkLimits()
    try checkPolicy()
}

private func checkUpstreams() throws {
    var options = ResolverOptions()
    options.hedge = true
    try rejectOptions(options)
    options.backupEnabled = true
    options.backupBootstrap = "192.0.2.9, 2001:db8::1"
    for bad in ["https://PRIMARY.invalid.:443/other", "http://backup.invalid", "https://backup.invalid/?private",
                "https://user:secret@backup.invalid", "https://127.0.0.1"] {
        options.backupURL = bad
        try rejectOptions(options)
    }
    options.backupURL = "https://primary.invalid:8443/other"
    options.primaryShare = "75"
    options.hedgeMS = "2999"
    options.forwardECS = true
    options.zeroDoHID = true
    options.padding = true
    options.http3 = true
    options.listeners = "0.0.0.0"
    let args = try command(options)
    for flag in ["--forward-ecs", "--edns-padding", "--doh-zero-id", "--upstream-http=prefer-h3",
                 "--failover-primary-share", "75", "--upstream-hedge-ms", "2999",
                 "--backup-bootstrap-address", "192.0.2.9,2001:db8::1"] {
        try checkOptions(args.contains(flag))
    }
    guard options.warnings.count == 3 else { throw OptionTestError.missingWarning }
    options.hedgeMS = "3000"
    try rejectOptions(options)
    options.hedge = false
    for share in ["0", "100", "-1"] {
        options.primaryShare = share
        try rejectOptions(options)
    }
    options.primaryShare = "50"
    options.backupBootstrap = Array(repeating: "127.0.0.1", count: 9).joined(separator: ",")
    try rejectOptions(options)
}

private func checkLimits() throws {
    for limit in ResolverOptions.limits {
        var options = ResolverOptions()
        for bad in [String(limit.range.lowerBound - 1), String(limit.range.upperBound + 1), "1 ", "０", "1\n"] {
            options[keyPath: limit.key] = bad
            try rejectOptions(options)
        }
        options.dohConnectMS = "100"
        options.dohTimeoutMS = "60000"
        for bound in [limit.range.lowerBound, limit.range.upperBound] {
            options[keyPath: limit.key] = String(bound)
            let args = try command(options)
            guard let index = args.firstIndex(of: limit.id), index + 1 < args.count,
                  args[index + 1] == String(bound) else { throw OptionTestError.wrongArguments }
        }
    }
    var options = ResolverOptions()
    options.dohConnectMS = "3001"
    try rejectOptions(options)
    options = ResolverOptions()
    options.cache = false
    try checkOptions(!command(options).contains("--cache-entries"))
    options.serveStale = true
    try rejectOptions(options)
    options.cache = true
    options.cacheEntries = "1024"
    options.staleSeconds = "259200"
    try checkOptions(command(options).contains("--serve-stale"))
    options.staleSeconds = "259201"
    try rejectOptions(options)
    options.staleSeconds = "1"
    options.cacheEntries = "1025"
    try rejectOptions(options)
}

private func checkPolicy() throws {
    let manager = FileManager.default
    let folder = manager.temporaryDirectory.appendingPathComponent(UUID().uuidString)
    try manager.createDirectory(at: folder, withIntermediateDirectories: false)
    defer { try? manager.removeItem(at: folder) }
    let file = folder.appendingPathComponent("synthetic list & fixture.txt")
    try Data("blocked.invalid\n".utf8).write(to: file)
    var options = ResolverOptions()
    options.filtering = true
    try rejectOptions(options)
    options.blocklists = [file.path]
    options.allowlists = [file.path]
    options.caFile = file.path  // Existence check only. No TLS operation is performed.
    options.allowedClients = "192.0.2.128/25"
    options.backupEnabled = true
    options.backupURL = "https://backup.invalid/other"
    options.backupBootstrap = "192.0.2.9"
    for response in ["refused", "nxdomain", "nodata", "null"] {
        options.blockResponse = response
        let args = try command(options)
        try checkOptions(!args.contains("--check-blocklists") && args.contains("--ca-file"))
        try checkOptions(options.policyArguments == ["--check-blocklists", "--blocklist", file.path,
                                                      "--allowlist", file.path, "--block-response", response,
                                                      "--blocklist-reload-ms", "5000"])
    }
    let preview = try options.commandPreview(port: "5300", metricsPort: "9090",
                                             upstreamURL: "https://primary.invalid/fixture", bootstrapIP: "192.0.2.5")
    guard preview.hasPrefix("dnsp-modern -l 127.0.0.1"), preview.contains("https://primary.invalid/…"),
          !preview.contains("fixture"), !preview.contains("/other"), !preview.contains(folder.path),
          !preview.contains("192.0.2.") else { throw OptionTestError.unsafePreview }
    options.blockResponse = "unsafe"
    try rejectOptions(options)
    options.blockResponse = "refused"
    for bad in ["1", "99", "86400001"] {
        options.reloadMS = bad
        try rejectOptions(options)
    }
    options.reloadMS = "0"
    options.allowlists = Array(repeating: file.path, count: 63)
    _ = try command(options)
    options.allowlists.append(file.path)
    try rejectOptions(options)
    options.allowlists = []
    options.blocklists = [folder.path]
    try rejectOptions(options)
    options.blocklists = [file.path]
    options.caFile = folder.appendingPathComponent("missing.pem").path
    try rejectOptions(options)
    let offlinePreview = try options.commandPreview(port: "5300", metricsPort: "9090",
                                                   upstreamURL: "https://primary.invalid/fixture", bootstrapIP: "")
    guard offlinePreview.hasSuffix("--ca-file <file>"), !offlinePreview.contains(folder.path)
    else { throw OptionTestError.unsafePreview }
}
