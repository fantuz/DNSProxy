import AppKit
import Combine
import Foundation
import SwiftUI

@MainActor
private final class DNSProxyDelegate: NSObject, NSApplicationDelegate {
    private(set) lazy var monitor: Monitor = {
        let monitor = Monitor(configuration: LaunchOptions.current, defaults: .standard)
        monitor.notify = { title, body in
            guard UserDefaults.standard.bool(forKey: BackgroundSettings.notifyKey) else { return }
            Notices.post(title: title, body: body)
        }
        Task { await monitor.refreshCapabilities() }
        return monitor
    }()

    // The window is the whole app unless the user asked to keep the resolver in the menu bar.
    func applicationShouldTerminateAfterLastWindowClosed(_ sender: NSApplication) -> Bool {
        !UserDefaults.standard.bool(forKey: BackgroundSettings.keepRunningKey)
    }

    func applicationWillTerminate(_ notification: Notification) {
        monitor.shutdown()
    }
}

@MainActor
struct NativeDNSProxyApp: App {
    @NSApplicationDelegateAdaptor(DNSProxyDelegate.self) private var delegate
    @AppStorage(BackgroundSettings.keepRunningKey) private var keepRunning = false

    var body: some Scene {
        Window("DNSProxy", id: "resolver") {
            ResolverView(monitor: delegate.monitor)
                .frame(minWidth: 760, minHeight: 510)
        }
        .defaultSize(width: 1000, height: 668)
        .windowResizability(.contentMinSize)
        // Present only while "keep running" is on, so a closed window never hides a running resolver.
        MenuBarExtra("DNSProxy", systemImage: "network", isInserted: $keepRunning) {
            StatusMenu(monitor: delegate.monitor)
        }
    }
}
