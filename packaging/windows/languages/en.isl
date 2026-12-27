; DNSProxy setup: English texts for the pages and messages that dnsproxy.iss
; adds to the wizard. Inno Setup's own wizard texts come from the compiler.
; Keep the entries of every file in this folder the same;
; tests/test_windows_installer_i18n.py checks them.
[CustomMessages]
TypeFull=Desktop interface and resolver
TypeCompact=Resolver only
TypeCustom=Custom installation
ComponentCore=DNSProxy resolver and service utilities
ComponentGui=Desktop interface with private Python/GTK runtime
RunDesktop=Open DNSProxy desktop
GuiRuntimeInUse=Close DNSProxy desktop and utilities using its private runtime before continuing.
GuiHelpersInUse=Close the private GTK background helpers and retry.
GuiRuntimeUnknown=Could not verify whether the private desktop runtime is in use. Close desktop processes and retry.
SwitchValue=Use 0 or 1 for /%1.
OptionsNotWritten=Cannot write setup options.
PowerShellNotStarted=Windows PowerShell could not be started.
ServiceSetupFailed=Service setup failed. Review the setup log and Windows Services.
ServicePageCaption=Windows service
ServicePageDescription=Choose how to run DNSProxy.
ServicePageText=The application and Start Menu shortcuts are always installed. The optional service runs in the background. Adapter DNS settings remain unchanged. Test the resolver before pointing Windows at it.
ServiceRegister=Register DNSProxy as a Windows service
ServiceRetained=The existing service and its configuration will be retained.
OptionsPageCaption=Service options
OptionsPageDescription=Configure the local DNS server.
OptionsPageText=Listeners are local only. The bootstrap IP must belong to the selected HTTPS provider.
OptionPort=DNS port:
OptionUpstream=HTTPS upstream URL:
OptionBootstrap=Numeric bootstrap IP:
OptionIPv6=Also listen on IPv6 loopback (::1)
OptionAutoStart=Start automatically with Windows
OptionStartNow=Start the service after installation
MetricsPageCaption=Local traffic monitoring
MetricsPageDescription=Choose whether desktop monitoring can read this service.
MetricsPageText=Metrics are read-only and listen only on 127.0.0.1. Use 0 to disable monitoring. Existing service settings are retained on upgrade.
MetricsPort=Loopback metrics port (0 disables):
DefaultFolderRequired=Install DNSProxy in the protected default Program Files folder.
GuiSetupRequired=This installation includes the desktop interface. Use the GUI setup with its desktop component selected, or uninstall it through Windows Apps first.
ServiceSetupFailedFinish=DNSProxy program files were installed, but Windows service setup failed. Review the error and setup log, then rerun setup or remove DNSProxy through Windows Apps.
