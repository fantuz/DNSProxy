import Foundation
import SwiftUI

@main
enum DNSProxyLauncher {
    @MainActor static func main() {
        // Finder may supply a process serial number. A plain launch never
        // probes Homebrew or spawns a Python interpreter.
        let options = CommandLine.arguments.dropFirst().filter { !$0.hasPrefix("-psn_") }
        if options.isEmpty {
            NativeDNSProxyApp.main()
            return
        }
        if options.count == 1 && (options.first == "--help" || options.first == "-h") {
            print("""
            Open DNSProxy.app for the native macOS monitor. No Homebrew is required.
            Use --gtk for the advanced GTK monitor, or --gtk --help for its options.
            Legacy options such as --metrics-port PORT still open the GTK monitor.
            """)
            return
        }
        // The adapter supplies argv[0]. Consume only a leading selector.
        let skip = CommandLine.arguments.dropFirst().first == "--gtk" ? 1 : 0
        exit(dnsp_gtk_main(CommandLine.argc - Int32(skip), CommandLine.unsafeArgv + skip))
    }
}
