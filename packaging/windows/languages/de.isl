; DNSProxy setup: German texts for the pages and messages that dnsproxy.iss
; adds to the wizard. Inno Setup's own wizard texts come from the compiler.
; Keep the entries of every file in this folder the same;
; tests/test_windows_installer_i18n.py checks them.
[CustomMessages]
TypeFull=Desktop-Oberfläche und Resolver
TypeCompact=Nur Resolver
TypeCustom=Benutzerdefinierte Installation
ComponentCore=DNSProxy-Resolver und Werkzeuge für den Dienst
ComponentGui=Desktop-Oberfläche mit eigener Python/GTK-Laufzeitumgebung
RunDesktop=DNSProxy-Desktop-Oberfläche öffnen
GuiRuntimeInUse=Schließen Sie die DNSProxy-Desktop-Oberfläche und alle Werkzeuge, die deren eigene Laufzeitumgebung verwenden, bevor Sie fortfahren.
GuiHelpersInUse=Schließen Sie die eigenen GTK-Hintergrundprozesse und versuchen Sie es erneut.
GuiRuntimeUnknown=Es konnte nicht geprüft werden, ob die eigene Desktop-Laufzeitumgebung verwendet wird. Schließen Sie die Desktop-Prozesse und versuchen Sie es erneut.
SwitchValue=Verwenden Sie 0 oder 1 für /%1.
OptionsNotWritten=Die Setup-Optionen können nicht geschrieben werden.
PowerShellNotStarted=Windows PowerShell konnte nicht gestartet werden.
ServiceSetupFailed=Die Einrichtung des Dienstes ist fehlgeschlagen. Prüfen Sie das Setup-Protokoll und die Windows-Dienste.
ServicePageCaption=Windows-Dienst
ServicePageDescription=Wählen Sie, wie DNSProxy ausgeführt wird.
ServicePageText=Die Anwendung und die Verknüpfungen im Startmenü werden immer installiert. Der optionale Dienst läuft im Hintergrund. Die DNS-Einstellungen der Netzwerkadapter bleiben unverändert. Testen Sie den Resolver, bevor Sie Windows darauf verweisen lassen.
ServiceRegister=DNSProxy als Windows-Dienst registrieren
ServiceRetained=Der vorhandene Dienst und seine Konfiguration bleiben erhalten.
OptionsPageCaption=Dienstoptionen
OptionsPageDescription=Konfigurieren Sie den lokalen DNS-Server.
OptionsPageText=Die Listener sind nur lokal erreichbar. Die Bootstrap-IP muss zum gewählten HTTPS-Anbieter gehören.
OptionPort=DNS-Port:
OptionUpstream=HTTPS-Upstream-URL:
OptionBootstrap=Numerische Bootstrap-IP:
OptionIPv6=Auch auf dem IPv6-Loopback (::1) lauschen
OptionAutoStart=Automatisch mit Windows starten
OptionStartNow=Dienst nach der Installation starten
MetricsPageCaption=Lokale Verkehrsüberwachung
MetricsPageDescription=Wählen Sie, ob die Desktop-Überwachung diesen Dienst lesen kann.
MetricsPageText=Die Metriken können nur gelesen werden und sind nur über 127.0.0.1 erreichbar. Mit 0 wird die Überwachung deaktiviert. Die Einstellungen eines vorhandenen Dienstes bleiben bei einem Upgrade erhalten.
MetricsPort=Loopback-Metrik-Port (0 deaktiviert):
DefaultFolderRequired=Installieren Sie DNSProxy im geschützten Standardordner unter Program Files.
GuiSetupRequired=Diese Installation enthält die Desktop-Oberfläche. Verwenden Sie das GUI-Setup mit ausgewählter Desktop-Komponente oder deinstallieren Sie sie zuerst über die Windows-Apps.
ServiceSetupFailedFinish=Die Programmdateien von DNSProxy wurden installiert, aber die Einrichtung des Windows-Dienstes ist fehlgeschlagen. Prüfen Sie den Fehler und das Setup-Protokoll, führen Sie das Setup dann erneut aus oder entfernen Sie DNSProxy über die Windows-Apps.
