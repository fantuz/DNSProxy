import AppKit
import SwiftUI

// A detached draft keeps Cancel, failed validation and failed policy parsing
// from changing the next launch or overwriting the selected endpoint.
@MainActor
struct AdvancedSettingsView: View {
    @ObservedObject private var monitor: Monitor
    @Environment(\.dismiss) private var dismiss
    @State private var draft: ResolverOptions
    @State private var port: String
    @State private var metricsPort: String
    @State private var upstreamURL: String
    @State private var bootstrapIP: String
    @State private var section = 0
    @State private var message: String?
    @State private var confirm = false
    @State private var applying: Task<Void, Never>?

    init(monitor: Monitor) {
        self.monitor = monitor
        _draft = State(initialValue: monitor.options)
        _port = State(initialValue: monitor.port)
        _metricsPort = State(initialValue: monitor.metricsPort)
        _upstreamURL = State(initialValue: monitor.upstreamURL)
        _bootstrapIP = State(initialValue: monitor.bootstrapIP)
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            VStack(alignment: .leading, spacing: 10) {
                Text(tr("Resolver settings")).font(.title2.bold()).accessibilityAddTraits(.isHeader)
                Text(tr("Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged."))
                    .foregroundStyle(.secondary)
                Picker(tr("Settings section"), selection: $section) {
                    Text(tr("Listeners")).tag(0)
                    Text(tr("Upstreams")).tag(1)
                    Text(tr("Cache & filtering")).tag(2)
                    Text(tr("Limits")).tag(3)
                }
                .pickerStyle(.segmented)
                .labelsHidden()
                .disabled(applying != nil)
            }
            .padding(18)
            Divider()
            Form {
                switch section {
                case 0: listeners
                case 1: upstreams
                case 2: cacheAndPolicy
                default: limits
                }
            }
            .formStyle(.grouped)
            .autocorrectionDisabled()
            .disabled(applying != nil)
            Divider()
            footer
        }
        .frame(minWidth: 610, idealWidth: 704, maxWidth: 900,
               minHeight: 470, idealHeight: 620, maxHeight: 900)
        .interactiveDismissDisabled(applying != nil)
        .onDisappear { applying?.cancel() }
        .alert(tr("Review network and privacy changes"), isPresented: $confirm) {
            Button(tr("Cancel"), role: .cancel) {}
            Button(tr("Apply settings")) { apply() }
        } message: {
            Text(draft.warnings.joined(separator: "\n\n"))
        }
    }

    @ViewBuilder private var listeners: some View {
        Section(tr("DNS listeners")) {
            lines(tr("Listen addresses"), text: $draft.listeners)
            Text(tr("Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only."))
                .foregroundStyle(.secondary)
            numeric(tr("DNS port"), $port, hint: "1024–65535")
            Toggle(tr("Enable loopback metrics"), isOn: $draft.metrics)
            if draft.metrics {
                numeric(tr("Metrics port"), $metricsPort, hint: "1024–65535")
                Text(tr("Monitoring uses 127.0.0.1 and needs a separate port.")).foregroundStyle(.secondary)
            } else {
                Text(tr("The resolver can run without metrics. Query charts and traffic totals will be unavailable."))
                    .foregroundStyle(.secondary)
            }
        }
        Section(tr("Client access")) {
            lines(tr("Allowed networks"), text: $draft.allowedClients)
            Text(tr("An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access."))
                .foregroundStyle(.secondary)
        }
    }

    private func lines(_ title: String, text: Binding<String>) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title).accessibilityHidden(true)
            TextEditor(text: text)
                .font(.system(.body, design: .monospaced))
                .frame(height: 58)
                .overlay {
                    RoundedRectangle(cornerRadius: 5)
                        .strokeBorder(Color.secondary.opacity(0.3)).allowsHitTesting(false)
                }
                .accessibilityLabel(title)
        }
    }

    private func numeric(_ title: String, _ value: Binding<String>, hint: String) -> some View {
        LabeledContent {
            TextField(title, text: value)
                .labelsHidden()
                .textFieldStyle(.roundedBorder)
                .multilineTextAlignment(.trailing)
                .monospacedDigit()
                .frame(width: 108)
                .accessibilityLabel(title)
                .accessibilityHint(hint)
        } label: {
            Text(title)
            Text(hint).font(.caption).foregroundStyle(.secondary)
        }
    }

    @ViewBuilder private var upstreams: some View {
        Section(tr("Primary DNS over HTTPS")) {
            endpoint(tr("Primary HTTPS URL"), tr("Primary bootstrap IPs"), url: $upstreamURL, pins: $bootstrapIP)
            Text(tr("Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints."))
                .foregroundStyle(.secondary)
        }
        Section(tr("Backup provider")) {
            Toggle(tr("Enable failover"), isOn: $draft.backupEnabled)
                .onChange(of: draft.backupEnabled) { _, enabled in
                    if !enabled { draft.hedge = false }
                }
            if draft.backupEnabled {
                endpoint(tr("Backup HTTPS URL"), tr("Backup bootstrap IPs"), url: $draft.backupURL, pins: $draft.backupBootstrap)
                numeric(tr("Primary deadline share"), $draft.primaryShare, hint: tr("1–99% of the total HTTPS deadline"))
                Toggle(tr("Race a delayed backup request"), isOn: $draft.hedge)
                if draft.hedge {
                    numeric(tr("Parallel request delay (ms)"), $draft.hedgeMS, hint: tr("Below the total HTTPS deadline"))
                }
                Text(tr("Both providers may receive the same query. Choose providers with compatible policies."))
                    .foregroundStyle(.secondary)
            }
        }
        Section(tr("Transport and privacy")) {
            // Stay usable when a saved choice is on, so it can always be turned off.
            Toggle(tr("Prefer HTTP/3 with fallback"), isOn: $draft.http3)
                .disabled(monitor.http3Available == false && !draft.http3)
            if monitor.http3Available == false {
                Text(tr("Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2."))
                    .foregroundStyle(.secondary)
            } else if draft.http3 && monitor.http3Available == nil {
                Text(tr("Startup requires a libcurl build with HTTP/3 support.")).foregroundStyle(.secondary)
            }
            Toggle(tr("Pad EDNS requests"), isOn: $draft.padding)
            Toggle(tr("Use transaction ID 0 for eligible requests"), isOn: $draft.zeroDoHID)
            Toggle(tr("Forward EDNS Client Subnet (ECS)"), isOn: $draft.forwardECS)
            if draft.forwardECS {
                Text(tr("This can reveal a client’s network to upstream providers.")).foregroundStyle(.secondary)
            }
            HStack {
                Text(tr("Custom CA bundle"))
                Spacer()
                if !draft.caFile.isEmpty {
                    Text(URL(fileURLWithPath: draft.caFile).lastPathComponent)
                        .lineLimit(1).truncationMode(.middle).help(draft.caFile)
                    Button(tr("Remove")) { draft.caFile = "" }
                }
                Button(tr("Choose…")) {
                    if let file = selectFiles(tr("Choose a PEM CA bundle"), multiple: false).first {
                        draft.caFile = file
                    }
                }
                .accessibilityLabel(tr("Choose a CA bundle"))
            }
            Text(tr("The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled."))
                .foregroundStyle(.secondary)
        }
    }

    @ViewBuilder private func endpoint(_ urlTitle: String, _ pinsTitle: String, url: Binding<String>,
                                       pins: Binding<String>) -> some View {
        TextField(urlTitle, text: Binding(get: { url.wrappedValue }, set: { next in
            if MonitorSettings.upstreamHost(url.wrappedValue) != MonitorSettings.upstreamHost(next) {
                pins.wrappedValue = ""
            }
            url.wrappedValue = next
        }))
        TextField(pinsTitle, text: pins, prompt: Text(tr("Optional")))
    }

    @ViewBuilder private var cacheAndPolicy: some View {
        Section(tr("Answer cache")) {
            Toggle(tr("Enable cache"), isOn: $draft.cache)
                .onChange(of: draft.cache) { _, enabled in
                    if !enabled { draft.serveStale = false }
                }
            if draft.cache {
                numeric(tr("Cache entries"), $draft.cacheEntries, hint: "1–1024")
                Toggle(tr("Serve expired answers if upstreams fail"), isOn: $draft.serveStale)
                if draft.serveStale {
                    numeric(tr("Stale answer window (s)"), $draft.staleSeconds, hint: "1–259200")
                }
            }
        }
        Section(tr("Domain filtering")) {
            Toggle(tr("Enable filtering"), isOn: $draft.filtering)
            if draft.filtering {
                Text(tr("Select at least one blocklist. Up to 64 files can be checked together before applying settings."))
                    .foregroundStyle(.secondary)
                fileList(tr("Blocklists"), $draft.blocklists)
                fileList(tr("Allowlist exceptions"), $draft.allowlists)
                Picker(tr("Block response"), selection: $draft.blockResponse) {
                    ForEach(ResolverOptions.responses, id: \.self) { response in
                        Text(response.uppercased()).tag(response)
                    }
                }
                numeric(tr("File check interval (ms)"), $draft.reloadMS, hint: tr("100–86400000 or 0 to disable"))
            }
        }
    }

    private func fileList(_ title: String, _ paths: Binding<[String]>) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack {
                Text(title)
                Spacer()
                Button(tr("Add files…")) {
                    let selected = selectFiles(title, multiple: true)
                    guard selected.count <= 64 else {
                        message = tr("Choose at most 64 policy files across both lists.")
                        return
                    }
                    var updated = paths.wrappedValue
                    for path in selected where !updated.contains(path) { updated.append(path) }
                    let additional = updated.count - paths.wrappedValue.count
                    if draft.blocklists.count + draft.allowlists.count + additional > 64 {
                        message = tr("Choose at most 64 policy files across both lists.")
                    } else {
                        paths.wrappedValue = updated
                    }
                }
                .accessibilityLabel(tr("Add files to {0}", title))
            }
            ForEach(paths.wrappedValue, id: \.self) { path in
                HStack {
                    Text(path).font(.callout).lineLimit(1).truncationMode(.middle).help(path)
                    Spacer()
                    Button {
                        paths.wrappedValue.removeAll { $0 == path }
                    } label: {
                        Image(systemName: "minus.circle")
                    }
                    .buttonStyle(.borderless)
                    .accessibilityLabel(tr("Remove {0}", URL(fileURLWithPath: path).lastPathComponent))
                }
            }
        }
    }

    private func selectFiles(_ title: String, multiple: Bool) -> [String] {
        let panel = NSOpenPanel()
        panel.title = title
        panel.canChooseDirectories = false
        panel.canChooseFiles = true
        panel.allowsMultipleSelection = multiple
        guard panel.runModal() == .OK else { return [] }
        return panel.urls.map(\.path)
    }

    private var limits: some View {
        Section(tr("Connections, timeouts and reply size")) {
            ForEach(ResolverOptions.limits) { rule in
                numeric(tr(rule.title), $draft[dynamicMember: rule.key],
                        hint: "\(rule.range.lowerBound)–\(rule.range.upperBound)")
            }
            Text(tr("Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline."))
                .foregroundStyle(.secondary)
            Button(tr("Restore default limits")) {
                let defaults = ResolverOptions()
                for rule in ResolverOptions.limits { draft[keyPath: rule.key] = defaults[keyPath: rule.key] }
            }
        }
    }

    private var footer: some View {
        HStack(spacing: 12) {
            if applying != nil {
                ProgressView().controlSize(.small)
                Text(tr("Checking settings…"))
            } else if let message {
                Label(message, systemImage: "exclamationmark.triangle")
                    .font(.callout)
                    .fixedSize(horizontal: false, vertical: true)
            }
            Spacer(minLength: 0)
            Button(tr("Restore all defaults")) {
                let defaults = SavedSettings()
                draft = defaults.options
                port = defaults.port
                metricsPort = defaults.metricsPort
                upstreamURL = defaults.upstreamURL
                bootstrapIP = defaults.bootstrapIP
                message = tr("Defaults restored in this editor. Validate and apply to keep them.")
            }
            .disabled(applying != nil)
            .help(tr("Put every resolver setting back to its built-in value. Nothing changes until you apply."))
            Button(tr("Cancel")) {
                applying?.cancel()
                dismiss()
            }
            .keyboardShortcut(.cancelAction)
            Button(tr("Validate and apply")) {
                do {
                    _ = try draft.arguments(port: port, metricsPort: metricsPort,
                                            upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
                    if draft.warnings.isEmpty { apply() } else { confirm = true }
                } catch {
                    message = error.localizedDescription
                }
            }
            .disabled(monitor.active || applying != nil)
            .keyboardShortcut(.defaultAction)
        }
        .padding(16)
    }

    private func apply() {
        guard applying == nil, !monitor.active else { return }
        message = nil
        applying = Task { @MainActor in
            defer { applying = nil }
            do {
                try Task.checkCancellation()
                try await monitor.apply(draft, port: port, metricsPort: metricsPort,
                                        upstreamURL: upstreamURL, bootstrapIP: bootstrapIP)
                if !Task.isCancelled { dismiss() }
            } catch {
                if !Task.isCancelled { message = error.localizedDescription }
            }
        }
    }
}
