import Darwin
import Foundation

enum NativeTools {
    static var resolver: URL? {
        let app = Bundle.main.bundleURL.resolvingSymlinksInPath()
        let file = app.appendingPathComponent("Contents/Helpers/dnsp-modern")
        guard file.resolvingSymlinksInPath().path == file.path,
              FileManager.default.isExecutableFile(atPath: file.path) else { return nil }
        return file
    }

    static func diagnose() -> Int32 {
        let version = Bundle.main.object(forInfoDictionaryKey: "CFBundleShortVersionString") as? String ?? "unknown"
        print("DNSProxy \(version)")
        #if arch(arm64)
        print("Architecture: arm64")
        #else
        print("Architecture: x86_64")
        #endif
        print("Monitor: native SwiftUI")
        let check = Process()
        check.executableURL = URL(fileURLWithPath: "/usr/bin/codesign")
        check.arguments = ["--verify", "--deep", "--strict", Bundle.main.bundlePath]
        check.standardError = FileHandle.nullDevice
        do {
            try check.run()
            check.waitUntilExit()
            guard check.terminationStatus == 0, resolver != nil else { throw MonitorError.invalidResponse }
            print("Bundle seal: valid")
            print("Resolver: dnsp-modern \(version)")
            return 0
        } catch {
            print("Bundle seal: verification failed")
            return 1
        }
    }

    static func validatePolicy(_ arguments: [String]) async throws {
        guard let helper = resolver, arguments.contains("--check-blocklists") else {
            throw MonitorProblem("The bundled policy validator is unavailable.")
        }
        let child = Process()
        child.executableURL = helper
        child.arguments = arguments
        child.environment = ["NO_PROXY": "*"]
        child.standardInput = FileHandle.nullDevice
        child.standardOutput = FileHandle.nullDevice
        child.standardError = FileHandle.nullDevice
        do { try child.run() }
        catch { throw MonitorProblem("The bundled resolver could not check these files.") }
        defer {
            if child.isRunning && child.processIdentifier > 0 {
                Darwin.kill(child.processIdentifier, SIGKILL)
            }
            child.waitUntilExit()
        }
        let limit = ProcessInfo.processInfo.systemUptime + 30
        while child.isRunning {
            guard ProcessInfo.processInfo.systemUptime < limit else {
                throw MonitorProblem("Policy validation timed out after 30 seconds.")
            }
            try await Task.sleep(for: .milliseconds(50))
        }
        guard child.terminationStatus == 0 else {
            throw MonitorProblem("The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.")
        }
    }
}

// Never retain raw stderr. A malicious file or endpoint can inject a name,
// URL or path into the resolver's diagnostic text. Only map known event codes.
final class ResolverEvents: @unchecked Sendable {
    let pipe = Pipe()
    private let lock = NSLock()
    private var pending = [String]()
    private var tail = Data()
    private var skipping = false

    init() {
        pipe.fileHandleForReading.readabilityHandler = { [weak self] handle in
            let data = handle.availableData
            if data.isEmpty { handle.readabilityHandler = nil }
            else { self?.accept(data) }
        }
    }

    func close() { pipe.fileHandleForReading.readabilityHandler = nil }

    func accept(_ data: Data) {
        lock.lock()
        defer { lock.unlock() }
        for byte in data {
            if byte == 10 {
                if let message = Self.message(tail), message != pending.last {
                    pending = Array(pending.suffix(39)) + [message]
                }
                tail.removeAll(keepingCapacity: true)
                skipping = false
            } else if !skipping {
                if tail.count < 160 { tail.append(byte) } else { skipping = true }
            }
        }
    }

    func drain() -> [String] {
        lock.lock()
        defer { lock.unlock() }
        defer { pending.removeAll(keepingCapacity: true) }
        return pending
    }

    private static func message(_ line: Data) -> String? {
        let parts = String(decoding: line, as: UTF8.self).split(separator: " ")
        guard parts.count > 1, parts[0].hasPrefix("level=") else { return nil }
        switch parts[1] {
        case "event=listening": return "Resolver listening."
        case "event=listener_failed": return "Listener failed. Check port conflicts and permissions."
        case "event=listener_address": return "Invalid listener address."
        case "event=dns_exposure": return "A DNS listener is reachable beyond loopback."
        case "event=blocklist_load":
            return parts[0] == "level=error" ? "Policy load failed." : "Policy loaded."
        case "event=blocklist_reload": return "Policy reloaded."
        case "event=blocklist_reload_failed": return "Policy reload failed."
        case "event=cache_allocation": return "Unable to allocate the cache."
        case "event=stats": return nil
        default:
            if parts[0] == "level=error" { return "The resolver reported an error." }
            if parts[0] == "level=warning" { return "The resolver reported a warning." }
            return nil
        }
    }
}
