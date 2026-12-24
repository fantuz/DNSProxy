import AppKit
import Combine
import Foundation
import SwiftUI

@MainActor
private final class DNSProxyDelegate: NSObject, NSApplicationDelegate {
    private(set) lazy var monitor = Monitor()

    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool {
        true
    }

    func applicationWillTerminate(_ notification: Notification) {
        monitor.shutdown()
    }
}

@MainActor
struct NativeDNSProxyApp: App {
    @NSApplicationDelegateAdaptor(DNSProxyDelegate.self) private var delegate

    var body: some Scene {
        Window("DNSProxy", id: "resolver") {
            ResolverView(monitor: delegate.monitor)
                .frame(minWidth: 760, minHeight: 510)
        }
        .defaultSize(width: 1000, height: 668)
        .windowResizability(.contentMinSize)
    }
}

// The optional GTK window owns its own session. Do not pass native settings,
// shell commands, or a request to start or manage a resolver.
@MainActor
final class AdvancedWindow: ObservableObject {
    @Published private(set) var running = false
    @Published var launchFailed = false
    private var process: Process?

    func open() {
        guard process == nil else { return }
        guard let executable = Bundle.main.executableURL else {
            launchFailed = true
            return
        }
        let launcher = Process()
        launcher.executableURL = executable
        launcher.arguments = ["--gtk"]
        launcher.currentDirectoryURL = FileManager.default.homeDirectoryForCurrentUser
        launcher.standardInput = FileHandle.nullDevice
        launcher.standardOutput = FileHandle.nullDevice
        launcher.standardError = FileHandle.nullDevice
        launcher.terminationHandler = { [weak self] child in
            Task { @MainActor in
                guard let self, self.process === child else { return }
                self.process = nil
                self.running = false
            }
        }
        do {
            try launcher.run()
            process = launcher
            running = true
        } catch {
            launchFailed = true
        }
    }
}
