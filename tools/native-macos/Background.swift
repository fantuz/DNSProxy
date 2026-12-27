import AppKit
import ServiceManagement
import SwiftUI
import UserNotifications

// Opening at login is macOS's own per-user setting for this app. It is also
// listed, and can be turned off, under System Settings › General › Login Items.
enum LoginItem {
    static var enabled: Bool { SMAppService.mainApp.status == .enabled }

    static func set(_ enabled: Bool) throws {
        if enabled { try SMAppService.mainApp.register() } else { try SMAppService.mainApp.unregister() }
    }
}

// Notices carry fixed text only: never a domain, address, path or resolver message.
enum Notices {
    static func authorize() async -> Bool {
        (try? await UNUserNotificationCenter.current().requestAuthorization(options: [.alert])) ?? false
    }

    static func post(title: String, body: String) {
        let content = UNMutableNotificationContent()
        content.title = title
        content.body = body
        UNUserNotificationCenter.current().add(
            UNNotificationRequest(identifier: UUID().uuidString, content: content, trigger: nil),
            withCompletionHandler: nil)
    }
}

@MainActor
struct BackgroundPreferences: View {
    @AppStorage(BackgroundSettings.keepRunningKey) private var keepRunning = false
    @AppStorage(BackgroundSettings.autoStartKey) private var autoStart = false
    @AppStorage(BackgroundSettings.notifyKey) private var notify = false
    @State private var loginItem = false
    @State private var message = ""

    var body: some View {
        DisclosureGroup(tr("Background and startup")) {
            VStack(alignment: .leading, spacing: 10) {
                Toggle(tr("Keep running in the menu bar when the window closes"), isOn: $keepRunning)
                Toggle(tr("Start the resolver when DNSProxy opens"), isOn: $autoStart)
                Toggle(tr("Open DNSProxy at login"), isOn: Binding(get: { loginItem }, set: { setLoginItem($0) }))
                Toggle(tr("Notify me if the resolver stops or fails over"), isOn: Binding(get: { notify }, set: { setNotify($0) }))
                if !message.isEmpty {
                    Text(message).font(.callout).foregroundStyle(.secondary)
                        .fixedSize(horizontal: false, vertical: true)
                }
            }
            .padding(.top, 8)
        }
        // Ask macOS once per appearance, not on every redraw of the window.
        .onAppear { loginItem = LoginItem.enabled }
    }

    private func setLoginItem(_ enabled: Bool) {
        do {
            try LoginItem.set(enabled)
            message = ""
        } catch {
            message = tr("macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.")
        }
        loginItem = LoginItem.enabled
    }

    private func setNotify(_ enabled: Bool) {
        guard enabled else {
            notify = false
            message = ""
            return
        }
        Task { @MainActor in
            notify = await Notices.authorize()
            message = notify ? "" : tr("Allow notifications for DNSProxy in System Settings › Notifications first.")
        }
    }
}

// The menu bar item shows state and the same three actions as the window. It
// never shows a query, a provider address or a file path.
@MainActor
struct StatusMenu: View {
    @ObservedObject var monitor: Monitor
    @Environment(\.openWindow) private var openWindow

    var body: some View {
        Text(verbatim: "DNSProxy · " + tr(monitor.status))
        if monitor.ownsProcess {
            Text(tr("DNS port {0}", monitor.port))
        }
        Divider()
        Button(tr("Open DNSProxy")) {
            openWindow(id: "resolver")
            NSApp.activate()
        }
        if monitor.demo {
            EmptyView()
        } else if monitor.active {
            Button(monitor.ownsProcess ? tr("Stop resolver") : tr("Disconnect")) { monitor.stop() }
        } else {
            Button(tr("Start resolver")) { monitor.start() }
                .disabled(!monitor.canStart)
        }
        Divider()
        Button(tr("Quit DNSProxy")) { NSApp.terminate(nil) }
    }
}
