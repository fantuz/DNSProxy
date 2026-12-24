import Foundation

private enum InspectorFailure: Error {
    case arguments, redaction, malformedArguments, status, sampling
}

func inspectorTests() throws {
    // Simulate KERN_PROCARGS2 with padding and an environment tail. No host
    // process enumeration, live command lines, or launchd changes in these tests.
    func buffer(_ args: [String]) -> [UInt8] {
        var bytes = withUnsafeBytes(of: Int32(args.count)) { Array($0) }
        bytes += "/private/path/dnsp-modern\0\0\0".utf8
        for arg in args { bytes += (arg + "\0").utf8 }
        return bytes
    }
    let command = ["/private/path/dnsp-modern"]
    let environment = Array(["-m", "9090", "TOKEN=private", ""].joined(separator: "\0").utf8)
    let defaults = StartupOptions.parse(buffer(command) + environment)
    guard defaults?.metrics == nil, defaults?.dns == 5300, defaults?.flags.isEmpty == true else {
        throw InspectorFailure.arguments
    }
    let args = command + ["-p", "53", "-m", "9010", "-l", "192.0.2.3", "-l", "::1",
                          "-s", "https://example.invalid/private?token=hidden", "--ca-file", "-m",
                          "--allow-client", "192.0.2.0/24", "--blocklist", "/private/policy",
                          "--edns-padding", "--upstream-http=prefer-h3", "--cache-entries", "256"]
    guard let options = StartupOptions.parse(buffer(args) + environment), options.dns == 53,
          options.metrics == 9010, options.flags == ["-l", "-s", "--ca-file", "--allow-client",
                                                    "--blocklist", "--edns-padding",
                                                    "--upstream-http=prefer-h3", "--cache-entries"] else {
        throw InspectorFailure.redaction
    }
    for invalid in [["other"], command + ["-m"], command + ["-m", "0"], command + ["-m", "65536"],
                    command + ["-p", "bad"], command + ["--unknown", "-m", "9090"]] {
        guard StartupOptions.parse(buffer(invalid)) == nil else { throw InspectorFailure.malformedArguments }
    }
    guard StartupOptions.parse(Array(buffer(args).dropLast())) == nil,
          StartupOptions.parse([UInt8](repeating: 0, count: 262145)) == nil else {
        throw InspectorFailure.malformedArguments
    }

    func service(_ text: String, status: Int32 = 0) -> String {
        ResolverService.summary(Data(text.utf8), status: status)
    }
    guard service("state = running\n\tpid = 104\n\targuments = /private/file") == "Running · PID 104",
          service("state = exited\nlast exit code = 2") == "Exited · Last exit 2",
          service("state = private") == "Loaded",
          service("Could not find specified service", status: 113) == "Not loaded",
          service("Operation not permitted", status: 1) == "Unavailable",
          service("pid = 10") == "Unavailable",
          service("state = running\n" + String(repeating: "x", count: 65536)) == "Unavailable" else {
        throw InspectorFailure.status
    }

    func sample(_ ticks: UInt64, _ cpu: UInt64, pid: Int32 = 42, start: UInt64 = 123) -> ResolverProcess {
        ResolverProcess(pid: pid, started: start, ticks: ticks, cpuTicks: cpu,
                        resident: 1024, threads: 1, options: nil)
    }
    let first = sample(100, 25)
    guard first.cpu(since: nil) == nil, sample(200, 150).cpu(since: first) == 125,
          sample(200, 50, pid: 43).cpu(since: first) == nil,
          sample(200, 50, start: 124).cpu(since: first) == nil,
          sample(200, 0).cpu(since: first) == nil, first.cpu(since: first) == nil else {
        throw InspectorFailure.sampling
    }
}
