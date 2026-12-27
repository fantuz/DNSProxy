import Foundation

// The resolver settings kept between launches. Nothing here starts a resolver:
// every restored value passes ResolverOptions.arguments(...) again before a
// launch, so a damaged or hand-edited preference can only fail validation.
struct SavedSettings: Codable, Equatable {
    static let key = "resolverSettings"
    static let limit = 65536

    var version = 1
    var port = "5300"
    var metricsPort = "9090"
    var upstreamURL = "https://cloudflare-dns.com/dns-query"
    var bootstrapIP = "1.1.1.1"
    var options = ResolverOptions()

    init() {}

    init(from decoder: Decoder) throws {
        let saved = try decoder.container(keyedBy: CodingKeys.self)
        version = try saved.decodeIfPresent(Int.self, forKey: .version) ?? version
        port = try saved.decodeIfPresent(String.self, forKey: .port) ?? port
        metricsPort = try saved.decodeIfPresent(String.self, forKey: .metricsPort) ?? metricsPort
        upstreamURL = try saved.decodeIfPresent(String.self, forKey: .upstreamURL) ?? upstreamURL
        bootstrapIP = try saved.decodeIfPresent(String.self, forKey: .bootstrapIP) ?? bootstrapIP
        options = try saved.decodeIfPresent(ResolverOptions.self, forKey: .options) ?? options
    }

    // An unreadable, oversized or wrongly typed value means "no saved settings".
    static func decode(_ data: Data) -> SavedSettings? {
        guard !data.isEmpty, data.count <= limit else { return nil }
        return try? JSONDecoder().decode(SavedSettings.self, from: data)
    }

    func encoded() -> Data? {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys]
        guard let data = try? encoder.encode(self), data.count <= Self.limit else { return nil }
        return data
    }

    static func load(from defaults: UserDefaults) -> SavedSettings? {
        defaults.data(forKey: key).flatMap(decode)
    }

    func save(to defaults: UserDefaults) {
        if let data = encoded() { defaults.set(data, forKey: Self.key) }
    }
}

// Keys for the choices that apply at once, outside the validated settings draft.
enum BackgroundSettings {
    static let keepRunningKey = "keepRunningInMenuBar"
    static let autoStartKey = "startResolverAtLaunch"
    static let notifyKey = "notifyOnUnexpectedStop"
}
