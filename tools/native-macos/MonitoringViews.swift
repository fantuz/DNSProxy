import AppKit
import SwiftUI
import UniformTypeIdentifiers

@MainActor
struct SamplingPreferences: View {
    @ObservedObject var monitor: Monitor

    var body: some View {
        DisclosureGroup(tr("Sampling and appearance")) {
            VStack(alignment: .leading, spacing: 10) {
                Stepper(value: $monitor.interval, in: 0.25...30, step: 0.25) {
                    Text(tr("Refresh every {0} s", String(format: "%.2f", monitor.interval)))
                }
                Stepper(value: $monitor.timeout, in: 0.2...5, step: 0.1) {
                    Text(tr("Timeout {0} s", String(format: "%.1f", monitor.timeout)))
                }
                Stepper(tr("History · {0} samples", String(monitor.historyLimit)), value: $monitor.historyLimit,
                        in: 20...300, step: 10)
                Toggle(tr("Show charts"), isOn: $monitor.showCharts)
                Picker(tr("Appearance"), selection: $monitor.theme) {
                    Text(tr("System")).tag("system")
                    Text(tr("Light")).tag("light")
                    Text(tr("Dark")).tag("dark")
                }
                .onChange(of: monitor.theme) { _, value in
                    UserDefaults.standard.set(value, forKey: "monitorAppearance")
                }
            }.padding(.top, 8)
        }
    }
}

@MainActor
struct ReadingsView: View {
    @ObservedObject var monitor: Monitor

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                GroupBox {
                    VStack(alignment: .leading, spacing: 6) {
                        if let date = monitor.lastSampleTime {
                            TimelineView(.periodic(from: .now, by: 1)) { clock in
                                LabeledContent(tr("Last good sample"),
                                               value: tr("{0} s ago", String(max(0, Int(clock.date.timeIntervalSince(date))))))
                            }
                            LabeledContent(tr("Collection"), value: String(format: "%.1f ms", monitor.collectionMS))
                            LabeledContent(tr("Interval"), value: monitor.lastInterval > 0
                                           ? String(format: "%.2f s", monitor.lastInterval) : tr("Waiting for baseline"))
                            LabeledContent(tr("Detected resets"), value: "\(monitor.resets)")
                        } else {
                            Text(tr("Start a resolver or connect to a local metrics port."))
                        }
                    }.padding(6).frame(maxWidth: .infinity, alignment: .leading)
                } label: { Label(tr("Sample health"), systemImage: "waveform.path.ecg") }
                if let report = monitor.currentReport {
                    ForEach(report.sections.indices, id: \.self) { index in
                        let section = report.sections[index]
                        GroupBox {
                            VStack(spacing: 7) {
                                ForEach(section.metrics) { item in
                                    LabeledContent(tr(item.label), value: tr(item.value))
                                }
                            }.padding(6)
                        } label: { Text(tr(section.title)) }
                    }
                } else if monitor.lastSampleTime != nil {
                    Text(tr("No fresh interval. A snapshot will identify the last sample as retained."))
                        .foregroundStyle(.secondary)
                }
            }
            .monospacedDigit()
            .textSelection(.enabled)
            .padding(.trailing, 6)
        }
    }
}

@MainActor
struct DiagnosticsView: View {
    @ObservedObject var monitor: Monitor
    @State private var result = ""

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 14) {
                Text(tr("Next launch · redacted preview")).font(.headline)
                Text(monitor.commandPreview)
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                Divider()
                Button(tr("Export monitoring snapshot…"), action: export)
                    .disabled(monitor.lastSampleTime == nil)
                Text(tr("Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file."))
                    .font(.callout).foregroundStyle(.secondary)
                if !result.isEmpty { Text(result).font(.callout) }
                Divider()
                HStack {
                    Text(tr("Session log")).font(.headline)
                    Spacer()
                    Button(tr("Clear")) { monitor.clearMessages() }
                }
                Text(monitor.messages.isEmpty ? tr("No events yet.") : monitor.messages.reversed().joined(separator: "\n"))
                    .font(.system(.callout, design: .monospaced))
                    .textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }.padding(.trailing, 6)
        }
    }

    private func export() {
        let save = NSSavePanel()
        save.allowedContentTypes = [.json]
        save.nameFieldStringValue = "DNSProxy-monitor.json"
        guard save.runModal() == .OK, let url = save.url else { return }
        do {
            try monitor.snapshot().write(to: url, options: .atomic)
            result = tr("Snapshot saved.")
        } catch {
            result = tr("Could not export this snapshot. Check write access and retry.")
        }
    }
}
