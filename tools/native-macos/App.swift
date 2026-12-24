import AppKit
import Combine
import Foundation
import SwiftUI

@MainActor
private final class DNSProxyDelegate: NSObject, NSApplicationDelegate {
    private(set) lazy var monitor = Monitor(configuration: LaunchOptions.current)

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
