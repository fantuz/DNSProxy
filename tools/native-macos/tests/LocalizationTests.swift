import Foundation

// A failure names a language code or a fixed check, never a translated line.
@MainActor
func localizationTests() throws {
    func check(_ condition: Bool, _ message: String) throws {
        if !condition {
            FileHandle.standardError.write(Data(("Localization test failed: " + message + "\n").utf8))
            throw MonitorError.invalidResponse
        }
    }
    func placeholders(_ text: String) -> [String] {
        (0..<4).map { "{\($0)}" }.filter { text.contains($0) }
    }

    // The bundle must declare the compiled languages, or macOS offers none of them for this app.
    let declared = Bundle.main.object(forInfoDictionaryKey: "CFBundleLocalizations") as? [String] ?? []
    try check(L10n.languages.first == "en", "English must lead the language list")
    try check(Set(L10n.languages).count == L10n.languages.count, "A language is listed twice")
    try check(declared == L10n.languages, "Info.plist must declare exactly the compiled languages")
    for (preferred, expected) in [("fr-CH", "fr"), ("de-AT", "de"), ("it-CH", "it"), ("es-ES", "es"),
                                  ("zh-Hans-CN", "zh-Hans"), ("tr-TR", "tr"), ("ru-RU", "ru"), ("ja-JP", "ja"),
                                  ("el-GR", "el"), ("en-GB", "en")] {
        try check(Bundle.preferredLocalizations(from: L10n.languages, forPreferences: [preferred]).first == expected,
                  "A regional preference must select its language: " + preferred)
    }

    // English is the key: it has no table, and unknown text or languages fall back to it.
    try check(L10n.table(for: "en").isEmpty && L10n.string("Cancel", in: "en") == "Cancel", "English is the key")
    try check(L10n.string("No such text", in: "fr") == "No such text", "Unknown text must fall back to English")
    try check(L10n.string("Cancel", in: "xx") == "Cancel", "An unknown language must fall back to English")

    // Every catalog loads with the same keys, covers all text the model keeps in English, and keeps placeholders.
    let reference = Set(L10n.table(for: "fr").keys)
    try check(!reference.isEmpty, "The French catalog did not load")
    for language in L10n.languages.dropFirst() {
        let table = L10n.table(for: language)
        try check(Set(table.keys) == reference, "Keys differ from the French catalog: " + language)
        try check(L10n.displayKeys.allSatisfy { table[$0] != nil }, "Model text has no translation: " + language)
        for (key, value) in table {
            try check(!value.isEmpty && placeholders(key) == placeholders(value),
                      "Empty text or changed placeholders: " + language)
        }
    }
    let cancel = ["fr": "Annuler", "de": "Abbrechen", "it": "Annulla", "es": "Cancelar", "zh-Hans": "取消",
                  "tr": "Vazgeç", "ru": "Отменить", "ja": "キャンセル", "el": "Ακύρωση"]
    try check(Set(cancel.keys) == Set(L10n.languages.dropFirst()), "A language has no lookup check")
    for (language, word) in cancel {
        try check(L10n.string("Cancel", in: language) == word, "Lookup returned other text: " + language)
    }

    // Values fill a translated line once. A value that looks like a placeholder stays a value.
    try check(L10n.string("DNS port {0}", ["5300"], in: "de") == "DNS-Port 5300", "One value in a translated line")
    let listening = L10n.string("DNS on {0} · port {1}. System DNS unchanged.", ["127.0.0.1", "5300"], in: "es")
    try check(listening == "DNS en 127.0.0.1 · puerto 5300. DNS del sistema sin cambios.",
              "Two values in a translated line")
    try check(L10n.fill("{0}{1}", ["{1}", "x"]) == "{1}x", "A value was read as a placeholder")
    try check(L10n.fill("{2} {", ["a"]) == "{2} {" && L10n.fill("{x}{0}", ["a"]) == "{x}a",
              "An unknown placeholder was lost")
    try check(L10n.fill("{0}", []) == "{0}", "Text without values must stay as written")

    // The model keeps English for the log, exports and these tests. Only what the window shows follows the language.
    let idle = Monitor()
    defer { idle.shutdown() }
    L10n.language = "ja"
    defer { L10n.language = "en" }
    let line = L10n.detailKeys[0]
    try check(idle.status == "Idle" && idle.detail == line, "The model line must stay English")
    try check(idle.detailText == L10n.string(line, in: "ja") && idle.detailText != line,
              "The window line must follow the language")
    let service = [L10n.string("Running", in: "ja"), "PID 42", L10n.string("Last exit {0}", ["3"], in: "ja")]
    try check(ProcessInspectorView.serviceText("Running · PID 42 · Last exit 3") == service.joined(separator: " · "),
              "Each part of the service line must be translated")
    let rejected = MonitorSettings.validationError(port: "53", metricsPort: "9090", upstreamURL: "", bootstrapIP: "")
    try check(rejected == L10n.string("Use port numbers from 1024 to 65535.", in: "ja"),
              "A rejected setting must be explained in the language")
}
