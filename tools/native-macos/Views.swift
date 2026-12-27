import Charts
import Foundation
import SwiftUI

@MainActor
struct ResolverView: View {
    @ObservedObject var monitor: Monitor
    @State private var editing = false
    @State private var page = "Overview"
    @State private var transport = "All"
    @State private var latency = "Client p95"
    @AppStorage(BackgroundSettings.keepRunningKey) private var keepRunning = false

    private var observing: Bool { monitor.active && !monitor.ownsProcess }

    var body: some View {
        HStack(spacing: 0) {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    settings
                    actions
                    Divider()
                    advancedControls
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(20)
            }
            .frame(width: 316)
            .background(.regularMaterial)
            Divider()
            VStack(alignment: .leading, spacing: 14) {
                status
                Picker("View", selection: $page) {
                    ForEach(["Overview", "Monitoring", "Process", "Diagnostics"], id: \.self) { Text($0) }
                }
                .labelsHidden()
                .pickerStyle(.segmented)
                if page == "Process" {
                    ProcessInspectorView(monitor: monitor)
                } else if page == "Diagnostics" {
                    DiagnosticsView(monitor: monitor)
                } else if page == "Monitoring" {
                    ReadingsView(monitor: monitor)
                } else {
                    overview
                }
            }
            .padding(18)
        }
        .background(Color(nsColor: .windowBackgroundColor))
        .preferredColorScheme(monitor.theme == "dark" ? .dark : monitor.theme == "light" ? .light : nil)
        .sheet(isPresented: $editing) { AdvancedSettingsView(monitor: monitor) }
        .onAppear { if monitor.selectedPID != nil { page = "Process" } }
    }

    private var overview: some View {
        GeometryReader { window in
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    counters(columns: window.size.width < 545 ? 2 : 3)
                    if monitor.showCharts {
                        let layout = window.size.width >= 750
                            ? AnyLayout(HStackLayout(alignment: .top, spacing: 14))
                            : AnyLayout(VStackLayout(alignment: .leading, spacing: 14))
                        layout {
                            VStack {
                                Picker("Queries", selection: $transport) {
                                    ForEach(["All", "UDP", "TCP"], id: \.self) { Text($0) }
                                }.pickerStyle(.segmented)
                                QueryChart(title: "Queries per second", values: monitor.series[transport] ?? [],
                                           unit: "queries per second", height: 145)
                            }
                            VStack {
                                Picker("Latency", selection: $latency) {
                                    ForEach(["Client p95", "Upstream p95"], id: \.self) { Text($0) }
                                }.pickerStyle(.segmented)
                                QueryChart(title: "Latency (ms)", values: monitor.series[latency] ?? [],
                                           unit: "milliseconds", height: 145)
                            }
                        }
                    }
                    Label(footer, systemImage: "desktopcomputer")
                        .font(.callout).foregroundStyle(.secondary)
                        .fixedSize(horizontal: false, vertical: true)
                }
                .padding(.trailing, 6)
            }
        }
    }

    private var settings: some View {
        VStack(alignment: .leading, spacing: 14) {
            HStack(spacing: 10) {
                Image(systemName: "network")
                    .font(.title2.weight(.medium))
                    .foregroundStyle(.white)
                    .frame(width: 38, height: 38)
                    .background(Color.blue.gradient, in: RoundedRectangle(cornerRadius: 10))
                    .accessibilityHidden(true)
                VStack(alignment: .leading, spacing: 2) {
                    Text("Local resolver").font(.headline).accessibilityAddTraits(.isHeader)
                    Text(observing ? "127.0.0.1" : monitor.options.listenerSummary).lineLimit(2)
                        .font(.system(.body, design: .monospaced))
                        .foregroundStyle(.secondary)
                }
            }
            VStack(alignment: .leading, spacing: 12) {
                HStack(alignment: .top, spacing: 12) {
                    field("DNS port", value: $monitor.port, prompt: "5300")
                    field("Metrics port", value: $monitor.metricsPort, prompt: "9090")
                }
                field("Upstream HTTPS URL", value: $monitor.upstreamURL, prompt: "HTTPS resolver URL")
                    .help("Enter an HTTPS URL without credentials, query parameters or a fragment.")
                field("Bootstrap IP", value: $monitor.bootstrapIP, prompt: "Optional")
                    .help("Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.")
            }
            .textFieldStyle(.roundedBorder)
            .disabled(monitor.active)
            if !monitor.active, let message = monitor.validationMessage {
                Label(message, systemImage: "exclamationmark.triangle")
                    .font(.callout)
                    .fixedSize(horizontal: false, vertical: true)
                    .accessibilityLabel("Check settings. \(message)")
            }
        }
    }

    private func field(_ title: String, value: Binding<String>, prompt: String) -> some View {
        VStack(alignment: .leading, spacing: 5) {
            Text(title).accessibilityHidden(true)
            TextField(title, text: value, prompt: Text(prompt))
                .labelsHidden()
                .autocorrectionDisabled()
                .monospacedDigit()
                .accessibilityLabel(title)
        }
    }

    private var actions: some View {
        VStack(alignment: .leading, spacing: 9) {
            if monitor.demo {
                Label("Synthetic data only", systemImage: "waveform.path.ecg")
            } else if monitor.active {
                Button {
                    monitor.stop()
                } label: {
                    Label(observing ? "Disconnect" : "Stop resolver",
                          systemImage: observing ? "link" : "stop.fill")
                        .frame(maxWidth: .infinity)
                }
                .keyboardShortcut(".", modifiers: .command)
                .buttonStyle(.bordered)
            } else {
                Button {
                    monitor.start()
                } label: {
                    Label("Start resolver", systemImage: "play.fill")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.borderedProminent)
                .keyboardShortcut("r", modifiers: .command)
                .disabled(!monitor.canStart)
                .help("Run the bundled resolver with these settings (⌘R)")
                Button {
                    monitor.connect()
                } label: {
                    Label("Connect to existing resolver", systemImage: "link")
                        .frame(maxWidth: .infinity)
                }
                .buttonStyle(.bordered)
                .keyboardShortcut("k", modifiers: .command)
                .disabled(!monitor.canConnect)
                .help("Use the metrics port to monitor an existing resolver (⌘K)")
            }
            Text(actionHint)
                .font(.callout)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
        }
        .controlSize(.large)
    }

    private var actionHint: String {
        if monitor.demo { return "Close the demo and launch normally for live monitoring." }
        if observing { return "Only the metrics port applies here. Disconnect to edit settings." }
        if monitor.active {
            return keepRunning
                ? "Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it."
                : "Stop to edit settings. Closing this window also stops the resolver it started."
        }
        return "Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port."
    }

    private var footer: String {
        if monitor.ready {
            return "Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading."
        }
        return "Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic."
    }

    private var advancedControls: some View {
        VStack(alignment: .leading, spacing: 12) {
            Button {
                editing = true
            } label: {
                Label("Resolver options…", systemImage: "slider.horizontal.3")
                    .frame(maxWidth: .infinity)
            }
            .controlSize(.large)
            .keyboardShortcut("a", modifiers: [.command, .shift])
            .disabled(monitor.active || monitor.checking)
            if !observing {
                ForEach(monitor.options.warnings, id: \.self) { warning in
                    Label(warning, systemImage: "exclamationmark.triangle")
                        .font(.callout).fixedSize(horizontal: false, vertical: true)
                }
            }
            if monitor.monitoring {
                HStack {
                    Button(monitor.paused ? "Resume" : "Pause") { monitor.paused.toggle() }
                    Button("Sample now") { monitor.sampleNow() }
                }
            }
            SamplingPreferences(monitor: monitor)
            BackgroundPreferences()
        }
    }

    private var status: some View {
        VStack(alignment: .leading, spacing: 7) {
            HStack {
                Text("Resolver activity")
                    .font(.title.bold())
                    .accessibilityAddTraits(.isHeader)
                Spacer()
                Label(monitor.status, systemImage: statusIcon)
                    .font(.headline)
                    .padding(.horizontal, 11)
                    .padding(.vertical, 5)
                    .background(statusColor.opacity(0.16), in: Capsule())
                    .accessibilityLabel("Monitor status")
                    .accessibilityValue(monitor.status)
            }
            Text(monitor.detail)
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
        }
    }

    private var statusIcon: String {
        if monitor.active && monitor.ready { return "checkmark.circle.fill" }
        return monitor.active ? "clock" : "stop.circle"
    }

    private var statusColor: Color {
        if monitor.active && monitor.ready { return .green }
        return monitor.active ? .orange : .secondary
    }

    // Missing data should never look like zero queries or zero failures.
    private var displayedMetrics: [Metric] {
        if !monitor.metrics.isEmpty { return monitor.metrics }
        return ["Queries", "Cache hits", "Cache entries", "Upstream", "Failures", "In flight"]
            .map { Metric(label: $0, value: "—") }
    }

    private func explanation(_ metric: Metric) -> String {
        switch metric.label {
        case "Queries": return "UDP and TCP queries received since this resolver started."
        case "Cache hits": return "Queries answered from the cache."
        case "Cache entries": return "Unexpired entries in the cache right now."
        case "Upstream": return "DNS over HTTPS requests sent to the upstream provider."
        case "Failures": return "Failed upstream requests, including timeouts."
        case "In flight": return "Queries currently waiting for an upstream reply."
        default: return metric.label
        }
    }

    private func counters(columns: Int) -> some View {
        let grid = Array(repeating: GridItem(.flexible(), spacing: 10), count: columns)
        return LazyVGrid(columns: grid, spacing: 10) {
            ForEach(displayedMetrics) { metric in
                VStack(alignment: .leading, spacing: 5) {
                    Text(metric.label).foregroundStyle(.secondary)
                    Text(UInt64(metric.value)?.formatted() ?? metric.value)
                        .font(.system(.title3, design: .rounded, weight: .semibold))
                        .monospacedDigit()
                        .lineLimit(2)
                        .minimumScaleFactor(0.8)
                        .textSelection(.enabled)
                }
                .frame(maxWidth: .infinity, minHeight: 50, alignment: .leading)
                .panel()
                .help(explanation(metric))
                .accessibilityElement(children: .ignore)
                .accessibilityLabel(metric.label)
                .accessibilityValue(monitor.metrics.isEmpty ? "Unavailable" : metric.value)
                .accessibilityHint(explanation(metric))
            }
        }
    }
}

private extension View {
    func panel() -> some View {
        padding(14)
            .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 12))
            .overlay {
                RoundedRectangle(cornerRadius: 12)
                    .strokeBorder(Color.primary.opacity(0.08))
            }
    }
}

// Rates are interval measurements, not lifetime averages. Use observation
// order rather than implying that every poll completed at an exact second.
private struct QueryChart: View {
    let title: String
    let values: [Double]
    let unit: String
    let height: CGFloat

    var body: some View {
        VStack(alignment: .leading, spacing: 13) {
            HStack {
                Text(title).font(.headline).accessibilityAddTraits(.isHeader)
                Spacer()
                if let latest = values.last {
                    Text(latest, format: .number.precision(.fractionLength(0...2)))
                        .font(.headline.monospacedDigit())
                        .accessibilityLabel("Latest \(unit)")
                        .accessibilityValue(latest.formatted(.number.precision(.fractionLength(0...2))))
                }
            }
            if values.isEmpty {
                VStack(spacing: 8) {
                    Image(systemName: "chart.xyaxis.line")
                        .font(.title2)
                        .accessibilityHidden(true)
                    Text("Waiting for interval data.")
                        .multilineTextAlignment(.center)
                }
                .foregroundStyle(.secondary)
                .frame(maxWidth: .infinity, minHeight: height)
            } else {
                chart.frame(height: height)
            }
            HStack {
                Text(values.count == 1 ? "1 interval" : "\(values.count) intervals")
                Spacer()
                Text("Latest")
            }
            .font(.caption.monospacedDigit())
            .foregroundStyle(.secondary)
            .opacity(values.isEmpty ? 0 : 1)
            .accessibilityHidden(true)
        }
        .panel()
    }

    private var chart: some View {
        Chart(values.indices, id: \.self) { index in
            AreaMark(x: .value("Interval", index), y: .value(unit, values[index]))
                .foregroundStyle(LinearGradient(colors: [.blue.opacity(0.26), .blue.opacity(0.03)],
                                                startPoint: .top, endPoint: .bottom))
                .accessibilityHidden(true)
            LineMark(x: .value("Interval", index), y: .value(unit, values[index]))
                .foregroundStyle(Color.blue)
                .lineStyle(StrokeStyle(lineWidth: 2, lineJoin: .round))
                .accessibilityLabel("Interval \(index + 1)")
                .accessibilityValue("\(values[index].formatted(.number.precision(.fractionLength(0...2)))) \(unit)")
            if index == values.count - 1 {
                PointMark(x: .value("Interval", index), y: .value(unit, values[index]))
                    .foregroundStyle(Color.blue)
                    .symbolSize(36)
                    .accessibilityHidden(true)
            }
        }
        .chartXAxis(.hidden)
        .chartYAxis {
            AxisMarks(position: .leading, values: .automatic(desiredCount: 4)) {
                AxisGridLine()
                AxisValueLabel()
            }
        }
        .chartYScale(domain: 0...max(1, (values.max() ?? 0) * 1.1))
        .accessibilityLabel(title)
    }
}
