import Darwin
import Foundation
import SwiftUI

// Keep only known flag names and bounded numbers. Neither arbitrary option
// values nor the environment following argv may enter the model or the UI.
struct StartupOptions: Sendable {
    private(set) var dns: UInt16 = 5300
    private(set) var metrics: UInt16?
    private(set) var flags: [String] = []

    static func parse(_ buffer: [UInt8]) -> Self? {
        guard (6...262144).contains(buffer.count) else { return nil }
        let argc = buffer.withUnsafeBytes { $0.loadUnaligned(as: Int32.self) }
        guard (1...1024).contains(argc),
              let pathEnd = buffer[4...].firstIndex(of: 0) else { return nil }
        var offset = pathEnd + 1
        while offset < buffer.count && buffer[offset] == 0 { offset += 1 }
        var remaining = argc
        func next() -> String? {
            guard remaining > 0, offset < buffer.count,
                  let end = buffer[offset...].firstIndex(of: 0) else { return nil }
            defer {
                remaining -= 1
                offset = end + 1
            }
            return String(decoding: buffer[offset..<end], as: UTF8.self)
        }
        guard let executable = next(), executable.split(separator: "/").last == "dnsp-modern" else { return nil }
        var result = Self()
        while remaining > 0 {
            guard let flag = next() else { return nil }
            switch flag {
            case "-p", "-m":
                guard let value = next(), value.utf8.allSatisfy({ (48...57).contains($0) }),
                      let number = UInt16(value), number > 0 else { return nil }
                if flag == "-p" { result.dns = number } else { result.metrics = number }
                continue
            case "--edns-padding", "--doh-zero-id", "--forward-ecs",
                 "--upstream-http=auto", "--upstream-http=prefer-h3":
                break
            case "-l", "-s", "--bootstrap-address", "--backup-upstream", "--backup-bootstrap-address",
                 "--failover-primary-share", "--upstream-hedge-ms", "--ca-file", "--upstream-http",
                 "--max-host-connections", "--allow-client", "--max-inflight-per-source", "--tcp-max-per-source",
                 "--tcp-idle-ms", "--tcp-io-ms", "--doh-connect-ms", "--doh-timeout-ms",
                 "--cache-entries", "--serve-stale", "--blocklist", "--allowlist", "--block-response",
                 "--blocklist-reload-ms", "--udp-reply-max":
                guard next() != nil else { return nil }
            default:
                // Unknown option arity. Do not guess the location of -m.
                return nil
            }
            if !result.flags.contains(flag) { result.flags.append(flag) }
        }
        return result
    }

    static func read(pid: Int32) -> Self? {
        var mib: [Int32] = [CTL_KERN, KERN_PROCARGS2, pid]
        var bytes = [UInt8](repeating: 0, count: 262144)
        var size = bytes.count
        let status = bytes.withUnsafeMutableBytes { sysctl(&mib, 3, $0.baseAddress, &size, nil, 0) }
        guard status == 0, size <= bytes.count else { return nil }
        bytes.removeSubrange(size...)
        return parse(bytes)
    }
}

struct ResolverProcess: Sendable {
    let pid: Int32
    let started: UInt64
    let ticks: UInt64
    let cpuTicks: UInt64
    let resident: UInt64
    let threads: Int32
    let options: StartupOptions?

    // Under Rosetta, the observer's Mach clock may use a different time
    // base from the kernel's CPU counters. Leave CPU unavailable there.
    private static let translated: Bool = {
        var flag: Int32 = 0
        var size = MemoryLayout<Int32>.size
        return sysctlbyname("sysctl.proc_translated", &flag, &size, nil, 0) == 0 && flag == 1
    }()

    func cpu(since last: Self?) -> Double? {
        guard let last, last.pid == pid, last.started == started,
              ticks > last.ticks, cpuTicks >= last.cpuTicks else { return nil }
        return 100 * Double(cpuTicks - last.cpuTicks) / Double(ticks - last.ticks)
    }

    private static func resolver(_ pid: Int32) -> Bool {
        var path = [CChar](repeating: 0, count: 4096)
        let length = path.withUnsafeMutableBytes { proc_pidpath(pid, $0.baseAddress!, UInt32($0.count)) }
        guard length > 0 else { return false }
        return String(cString: path).hasSuffix("/dnsp-modern")
    }

    static func candidates() -> [Int32] {
        var pids = [Int32](repeating: 0, count: 65536)
        let count = pids.withUnsafeMutableBytes { proc_listallpids($0.baseAddress, Int32($0.count)) }
        guard count > 0 else { return [] }
        var name = [CChar](repeating: 0, count: 64)
        return pids.prefix(Int(count)).filter { pid in
            guard pid > 0 else { return false }
            let length = name.withUnsafeMutableBytes { proc_name(pid, $0.baseAddress!, UInt32($0.count)) }
            return length > 0 && String(cString: name) == "dnsp-modern" && resolver(pid)
        }.sorted()
    }

    static func inspect(_ pid: Int32) -> Self? {
        guard pid > 0 else { return nil }
        func sample() -> proc_taskallinfo? {
            var info = proc_taskallinfo()
            let size = Int32(MemoryLayout<proc_taskallinfo>.size)
            guard proc_pidinfo(pid, PROC_PIDTASKALLINFO, 0, &info, size) == size, resolver(pid) else { return nil }
            return info
        }
        guard let first = sample() else { return nil }
        let options = StartupOptions.read(pid: pid)
        // A PID can be recycled while reading the arguments.
        guard let last = sample(), first.pbsd.pbi_start_tvsec == last.pbsd.pbi_start_tvsec,
              first.pbsd.pbi_start_tvusec == last.pbsd.pbi_start_tvusec else { return nil }
        let start = last.pbsd.pbi_start_tvsec * 1_000_000 + last.pbsd.pbi_start_tvusec
        let task = last.ptinfo
        return Self(pid: pid, started: start, ticks: translated ? 0 : mach_absolute_time(),
                    cpuTicks: task.pti_total_user + task.pti_total_system, resident: task.pti_resident_size,
                    threads: task.pti_threadnum, options: options)
    }
}

enum ResolverService {
    static func summary(_ data: Data, status: Int32) -> String {
        guard data.count <= 65536, let text = String(data: data, encoding: .utf8) else { return "Unavailable" }
        guard status == 0 else {
            return text.contains("Could not find service") || text.contains("Could not find specified service")
                ? "Not loaded" : "Unavailable"
        }
        var state: String?
        var pid: Int32?
        var exit: Int32?
        for line in text.split(separator: "\n") {
            let field = line.trimmingCharacters(in: .whitespaces)
            if field.hasPrefix("state = "), state == nil {
                switch field.dropFirst("state = ".count) {
                case "running": state = "Running"
                case "waiting": state = "Waiting"
                case "not running": state = "Stopped"
                case "exited": state = "Exited"
                case "spawn scheduled": state = "Scheduled"
                default: state = "Loaded"
                }
            } else if field.hasPrefix("pid = "), pid == nil {
                pid = Int32(field.dropFirst("pid = ".count))
            } else if field.hasPrefix("last exit code = ") {
                exit = Int32(field.dropFirst("last exit code = ".count))
            }
        }
        guard var result = state else { return "Unavailable" }
        if let pid, pid > 0, result == "Running" { result += " · PID \(pid)" }
        if let exit, exit != 0 { result += " · Last exit \(exit)" }
        return result
    }

    // launchctl print can include private arguments. Drain a bounded pipe
    // away from the main actor, retaining only a normalized service status.
    static func read() -> String {
        let child = Process()
        child.executableURL = URL(fileURLWithPath: "/bin/launchctl")
        child.arguments = ["print", "system/net.fantuz.dnsproxy"]
        child.environment = ["LC_ALL": "C"]
        child.standardInput = FileHandle.nullDevice
        let pipe = Pipe()
        child.standardOutput = pipe
        child.standardError = pipe
        let fd = pipe.fileHandleForReading.fileDescriptor
        guard fcntl(fd, F_SETFL, O_NONBLOCK) == 0 else { return "Unavailable" }
        do { try child.run() } catch { return "Unavailable" }
        defer {
            if child.isRunning && child.processIdentifier > 0 { child.terminate() }
        }
        let deadline = ProcessInfo.processInfo.systemUptime + 1.5
        var data = Data()
        var bytes = [UInt8](repeating: 0, count: 4096)
        while ProcessInfo.processInfo.systemUptime < deadline {
            let count = bytes.withUnsafeMutableBytes { Darwin.read(fd, $0.baseAddress!, $0.count) }
            if count > 0 {
                guard data.count + count <= 65536 else { return "Unavailable" }
                data.append(contentsOf: bytes.prefix(count))
            } else if count == 0 && !child.isRunning {
                return summary(data, status: child.terminationStatus)
            } else if count < 0 && errno != EAGAIN && errno != EINTR {
                return "Unavailable"
            } else {
                usleep(10_000)
            }
        }
        return "Unavailable"
    }
}

@MainActor
struct ProcessInspectorView: View {
    @ObservedObject var monitor: Monitor
    @State private var pids: [Int32] = []
    @State private var process: ResolverProcess?
    @State private var service = "Checking…"
    @State private var cpu: Double?
    @State private var peakCPU: Double?
    @State private var peakMemory: UInt64 = 0

    private var selected: Int32? { monitor.selectedPID ?? monitor.ownedPID }

    // The service line is built in English, part by part. Translate each part for display only.
    static func serviceText(_ status: String) -> String {
        status.components(separatedBy: " · ").map { part -> String in
            let exit = "Last exit "
            return part.hasPrefix(exit) ? tr("Last exit {0}", String(part.dropFirst(exit.count))) : tr(part)
        }.joined(separator: " · ")
    }

    var body: some View {
        if monitor.demo {
            Text(tr("Demo mode leaves local processes and services untouched."))
                .foregroundStyle(.secondary)
        } else {
            ScrollView {
                VStack(alignment: .leading, spacing: 14) {
                    Picker(tr("Resolver instance"), selection: $monitor.selectedPID) {
                        Text(monitor.ownedPID == nil ? tr("Choose a resolver") : tr("Launched by this window"))
                            .tag(Optional<Int32>.none)
                        ForEach(pids, id: \.self) { pid in
                            Text(verbatim: "dnsp-modern · PID " + String(pid)).tag(Optional(pid))
                        }
                        if let pid = monitor.selectedPID, !pids.contains(pid) {
                            Text(tr("PID {0} · Unavailable", String(pid))).tag(Optional(pid))
                        }
                    }
                    LabeledContent(tr("Packaged system service"), value: Self.serviceText(service))
                    Divider()
                    if let process, process.pid == selected {
                        resources(process)
                    } else {
                        Text(selected != nil ? tr("Process unavailable. Check permissions or select a running resolver.")
                             : tr("Select a readable resolver to inspect its resources and startup options."))
                    }
                    Text(tr("Process inspection is read-only. Traffic readings follow the connected metrics port independently."))
                        .font(.callout).foregroundStyle(.secondary)
                }
                .padding(.vertical, 6)
            }
            .task(id: selected) { await refresh() }
        }
    }

    @ViewBuilder private func resources(_ sample: ResolverProcess) -> some View {
        let uptime = max(0, Date().timeIntervalSince1970 - Double(sample.started) / 1_000_000)
        LabeledContent(tr("Process ID"), value: String(sample.pid))
        LabeledContent(tr("Uptime"), value: Duration.seconds(uptime).formatted(.time(pattern: .hourMinuteSecond)))
        LabeledContent(tr("CPU · one core"), value: percent(cpu))
        LabeledContent(tr("Peak sampled CPU"), value: percent(peakCPU))
        LabeledContent(tr("Resident memory"), value: memory(sample.resident))
        LabeledContent(tr("Peak sampled memory"), value: memory(peakMemory))
        LabeledContent(tr("Threads"), value: String(sample.threads))
        Divider()
        Text(tr("Startup options")).font(.headline)
        if let options = sample.options {
            LabeledContent(tr("DNS port"), value: String(options.dns))
            LabeledContent(tr("Loopback metrics port"), value: options.metrics.map { String($0) } ?? tr("Off"))
            if !options.flags.isEmpty {
                Text(options.flags.joined(separator: "  ")).font(.system(.callout, design: .monospaced))
                Text(tr("Other argument values are hidden for privacy.")).foregroundStyle(.secondary)
            }
            if let port = options.metrics, port >= 1024 {
                Button(tr("Connect to loopback port {0}", String(port))) {
                    monitor.metricsPort = String(port)
                    monitor.connect()
                }
                .disabled(monitor.active || monitor.checking || monitor.demo)
            }
        } else {
            Text(tr("Startup arguments unavailable or unrecognized."))
        }
    }

    private func percent(_ value: Double?) -> String {
        value.map { String(format: "%.1f%%", $0) } ?? "—"
    }

    private func memory(_ bytes: UInt64) -> String {
        String(format: "%.1f MiB", Double(bytes) / 1_048_576)
    }

    private func refresh() async {
        let target = selected
        process = nil
        while !Task.isCancelled && !monitor.demo {
            let snapshot = await Task.detached(priority: .utility) {
                (ResolverService.read(), ResolverProcess.candidates(), target.flatMap(ResolverProcess.inspect))
            }.value
            guard !Task.isCancelled, !monitor.demo, selected == target else { return }
            (service, pids) = (snapshot.0, snapshot.1)
            let sample = snapshot.2
            cpu = sample?.cpu(since: process)
            if sample?.pid != process?.pid || sample?.started != process?.started {
                peakCPU = nil
                peakMemory = 0
            }
            if let cpu { peakCPU = max(peakCPU ?? 0, cpu) }
            peakMemory = max(peakMemory, sample?.resident ?? 0)
            process = sample
            do { try await Task.sleep(for: .seconds(3)) } catch { return }
        }
    }
}
