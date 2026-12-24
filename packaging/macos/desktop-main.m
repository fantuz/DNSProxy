// Optional adapter for the shared GTK desktop. Resolve everything from the
// bundle so moving it, including Gatekeeper translocation, preserves its paths.
#import <AppKit/AppKit.h>
#include "desktop-main.h"
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

// A non-nil command adds a "Copy Command" button for the text the user must run.
static int launchError(NSString *detail, NSString *command) {
    fprintf(stderr, "DNSProxy: %s\n", detail.UTF8String);
    [NSApplication sharedApplication];
    [NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
    [NSApp activate];
    NSAlert *alert = [[NSAlert alloc] init];
    alert.messageText = @"DNSProxy could not open the desktop monitor";
    alert.informativeText = detail;
    [alert addButtonWithTitle:@"OK"];
    if (command) [alert addButtonWithTitle:@"Copy Command"];
    if ([alert runModal] == NSAlertSecondButtonReturn && command) {
        NSPasteboard *pasteboard = NSPasteboard.generalPasteboard;
        [pasteboard clearContents];
        [pasteboard setString:command forType:NSPasteboardTypeString];
    }
    return EXIT_FAILURE;
}

// The launcher exits 3 when Homebrew is missing and 4 when no Homebrew Python can
// import GTK 4, PyGObject and Cairo. Its standard error says which Pythons were
// tried and why each was rejected, so show that instead of a generic message.
static int launcherFailure(int status, NSString *diagnostics, NSString *launcherPath) {
    NSString *install = @"brew install gtk4 pygobject3";
    NSString *summary;
    NSString *command = install;
    if (status == 3) {
        summary = @"Homebrew is not installed. Install it from https://brew.sh, then run this in Terminal and open DNSProxy again:\n\nbrew install gtk4 pygobject3\n\nThe included Start-DNSProxy.command runs the resolver without Homebrew.";
    } else if (status == 4) {
        summary = @"Homebrew is installed, but none of its Python interpreters can load GTK 4. Run this in Terminal and open DNSProxy again:\n\nbrew install gtk4 pygobject3\n\nThe included Start-DNSProxy.command runs the resolver without Homebrew.";
    } else {
        summary = @"The desktop launcher stopped before it could start the monitor.";
        command = nil;
    }
    NSString *quoted = [NSString stringWithFormat:@"'%@'",
        [launcherPath stringByReplacingOccurrencesOfString:@"'" withString:@"'\\''"]];
    NSMutableString *detail = [NSMutableString stringWithString:summary];
    NSString *trimmed = [diagnostics stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
    if (trimmed.length > 0) {
        if (trimmed.length > 800) trimmed = [[trimmed substringToIndex:800] stringByAppendingString:@"..."];
        [detail appendFormat:@"\n\nDetails:\n%@", trimmed];
    }
    [detail appendFormat:@"\n\nTo collect a report for a bug report, run this in Terminal:\n%@ --diagnose", quoted];
    return launchError(detail, command);
}

int dnsp_gtk_main(int argc, char *argv[]) {
    @autoreleasepool {
        NSBundle *bundle = NSBundle.mainBundle;
        NSURL *gui = [bundle.resourceURL URLByAppendingPathComponent:@"gui" isDirectory:YES];
        NSURL *launcher = [gui URLByAppendingPathComponent:@"dnsp-gui-macos"];
        NSURL *script = [gui URLByAppendingPathComponent:@"dnsp-gui.py"];
        NSURL *resolver = [bundle.bundleURL URLByAppendingPathComponent:@"Contents/Helpers/dnsp-modern"];

        // Use the same native Homebrew interpreter selection as the Terminal launcher.
        NSTask *probe = [[NSTask alloc] init];
        probe.executableURL = [NSURL fileURLWithPath:@"/bin/sh"];
        probe.arguments = @[launcher.path, @"--print-python"];
        NSPipe *pipe = [NSPipe pipe];
        NSPipe *errors = [NSPipe pipe];
        probe.standardOutput = pipe;
        probe.standardError = errors;
        NSError *error = nil;
        if (![probe launchAndReturnError:&error]) return launchError(error.localizedDescription, nil);
        // The launcher writes one line to standard output and a few short lines to
        // standard error, so reading them one after the other cannot fill a pipe.
        NSData *output = [pipe.fileHandleForReading readDataToEndOfFile];
        NSData *diagnostics = [errors.fileHandleForReading readDataToEndOfFile];
        [probe waitUntilExit];
        if (probe.terminationStatus != 0) {
            NSString *text = [[NSString alloc] initWithData:diagnostics encoding:NSUTF8StringEncoding];
            return launcherFailure(probe.terminationStatus, text ? text : @"", launcher.path);
        }
        NSString *python = [[[NSString alloc] initWithData:output encoding:NSUTF8StringEncoding]
            stringByTrimmingCharactersInSet:NSCharacterSet.newlineCharacterSet];
        if (!python.isAbsolutePath || ![NSFileManager.defaultManager isExecutableFileAtPath:python])
            return launchError(@"Could not locate an executable Homebrew Python for GTK.", nil);

        // Keep the signed bundle read-only. exec preserves the Finder-launched PID.
        char **args = calloc((size_t)argc + 6, sizeof(*args));
        if (!args) return launchError(@"Insufficient memory to start the desktop monitor.", nil);
        args[0] = (char *)python.fileSystemRepresentation;
        args[1] = "-B";
        args[2] = (char *)script.fileSystemRepresentation;
        args[3] = "--binary";
        args[4] = (char *)resolver.fileSystemRepresentation;
        size_t count = 5;
        for (int i = 1; i < argc; i++) {
            if (strncmp(argv[i], "-psn_", 5) != 0) args[count++] = argv[i];
        }
        execv(args[0], args);
        int saved = errno;
        free(args);
        return launchError([NSString stringWithFormat:@"Starting Python failed: %s", strerror(saved)], nil);
    }
}
