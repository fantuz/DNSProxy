import Foundation

// Translations are compiled into the executable. The app needs no resource
// files for them, a package has nothing extra to seal or sign, and a test can
// check every language without an app bundle.
//
// English text is the key. A missing translation falls back to the key, so an
// untranslated string is shown in English, never as a blank or an identifier.
enum L10n {
    // Listed in the app's Info.plist as CFBundleLocalizations, so macOS offers
    // them under System Settings › General › Language & Region › Applications.
    static let languages = ["en", "fr", "de", "it", "es", "zh-Hans", "tr", "ru", "ja", "el"]

    private static let catalogs: [String: [String: String]] = [
        "fr": parse(french), "de": parse(german), "it": parse(italian), "es": parse(spanish),
        "zh-Hans": parse(chinese), "tr": parse(turkish), "ru": parse(russian), "ja": parse(japanese),
        "el": parse(greek)
    ]

    // Follows the user's language order, including a language chosen for this app alone.
    static var language = Bundle.preferredLocalizations(from: languages, forPreferences: nil).first ?? "en"

    // A catalog is blocks of two lines, the English key and its translation, separated by a blank line.
    static func parse(_ text: String) -> [String: String] {
        var table: [String: String] = [:]
        for block in text.components(separatedBy: "\n\n") {
            let lines = block.split(separator: "\n", omittingEmptySubsequences: true)
            guard lines.count == 2 else { continue }
            table[String(lines[0])] = String(lines[1])
        }
        return table
    }

    static func table(for language: String) -> [String: String] { catalogs[language] ?? [:] }

    // Values replace {0}, {1} and so on in one pass, so a value is never read as a placeholder.
    static func fill(_ template: String, _ arguments: [String]) -> String {
        guard !arguments.isEmpty else { return template }
        var result = ""
        var rest = Substring(template)
        while let open = rest.firstIndex(of: "{") {
            result.append(contentsOf: rest[..<open])
            let after = rest[rest.index(after: open)...]
            if let close = after.firstIndex(of: "}"), let index = Int(after[..<close]), arguments.indices.contains(index) {
                result.append(arguments[index])
                rest = after[after.index(after: close)...]
            } else {
                result.append("{")
                rest = after
            }
        }
        result.append(contentsOf: rest)
        return result
    }

    static func string(_ key: String, _ arguments: [String] = [], in language: String = L10n.language) -> String {
        fill(table(for: language)[key] ?? key, arguments)
    }
}

// The text for `key` in the current language, with {0}, {1}… replaced by the values.
func tr(_ key: String, _ arguments: String...) -> String {
    L10n.string(key, arguments)
}
