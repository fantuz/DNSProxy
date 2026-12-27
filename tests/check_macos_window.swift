// Check the window owner and bounds without reading titles or screen contents.
import AppKit
import CoreGraphics
import Foundation

let pid = Int32(CommandLine.arguments[1])!
let executable = URL(fileURLWithPath: CommandLine.arguments[2]).resolvingSymlinksInPath()
let deadline = ProcessInfo.processInfo.systemUptime + 20
repeat {
    if let owner = NSRunningApplication(processIdentifier: pid),
       owner.executableURL?.resolvingSymlinksInPath().path == executable.path {
        let windows = CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements],
                                                 kCGNullWindowID) as? [[String: Any]] ?? []
        for window in windows where window[kCGWindowOwnerPID as String] as? Int32 == pid {
            if window[kCGWindowLayer as String] as? Int == 0,
               let bounds = window[kCGWindowBounds as String] as? [String: Double],
               (bounds["Width"] ?? 0) > 400, (bounds["Height"] ?? 0) > 200 {
                exit(0)
            }
        }
    }
    RunLoop.current.run(until: Date(timeIntervalSinceNow: 0.2))
} while ProcessInfo.processInfo.systemUptime < deadline
FileHandle.standardError.write(Data("The native DNSProxy executable did not open a window.\n".utf8))
exit(1)
