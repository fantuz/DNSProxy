import Foundation
import SwiftUI

@main
enum DNSProxyLauncher {
    @MainActor static func main() {
        let options = CommandLine.arguments.dropFirst().filter { !$0.hasPrefix("-psn_") }
        if options == ["--help"] || options == ["-h"] {
            print(LaunchOptions.help)
            return
        }
        if options == ["--diagnose"] {
            exit(NativeTools.diagnose())
        }
        do {
            LaunchOptions.current = try LaunchOptions(options)
            NativeDNSProxyApp.main()
        } catch {
            FileHandle.standardError.write(Data((error.localizedDescription + "\n" + LaunchOptions.help + "\n").utf8))
            exit(2)
        }
    }
}
