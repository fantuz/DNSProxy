// DNSProxy native Mac app: German.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let german = #"""
Other devices may reach your resolver. No client network restrictions are configured.
Andere Geräte können Ihren Resolver erreichen. Es sind keine Einschränkungen für Client-Netzwerke eingerichtet.

Other devices on the allowed networks may reach your resolver.
Andere Geräte in den zugelassenen Netzwerken können Ihren Resolver erreichen.

Forwarding ECS can disclose client subnet information to the provider.
Das Weiterleiten von ECS kann dem Anbieter das Subnetz des Clients offenlegen.

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
Verzögerte parallele Anfragen können eine langsame Anfrage an beide Anbieter senden, bevor der erste Versuch scheitert.

Failover can send the same DNS query to both providers.
Beim Failover kann dieselbe DNS-Anfrage an beide Anbieter gehen.

{0} must be between {1} and {2}.
Der Wert für „{0}“ muss zwischen {1} und {2} liegen.

Choose a readable file for each list and CA bundle.
Wählen Sie für jede Liste und das CA-Bundle eine lesbare Datei.

Choose at least one blocklist and at most 64 list files in total.
Wählen Sie mindestens eine Sperrliste und insgesamt höchstens 64 Listendateien.

Choose a block response.
Wählen Sie eine Sperrantwort.

File check interval
Intervall der Dateiprüfung

File checks need 0 or at least 100 ms.
Die Dateiprüfung braucht 0 oder mindestens 100 ms.

Use up to eight numeric bootstrap addresses.
Verwenden Sie bis zu acht numerische Bootstrap-Adressen.

Check both HTTPS URLs.
Prüfen Sie beide HTTPS-URLs.

Choose a different host or port for the backup resolver.
Wählen Sie für den Ersatz-Resolver einen anderen Host oder Port.

Primary deadline share
Zeitanteil des primären Anbieters

The client network list is too long.
Die Liste der Client-Netzwerke ist zu lang.

Use up to 64 client addresses or networks.
Verwenden Sie bis zu 64 Client-Adressen oder -Netzwerke.

Use numeric client addresses or networks such as 127.0.0.0/8.
Verwenden Sie numerische Client-Adressen oder -Netzwerke wie 127.0.0.0/8.

Check the client network prefix.
Prüfen Sie das Präfix des Client-Netzwerks.

Network prefix
Netzwerkpräfix

Choose one to eight numeric DNS listener addresses.
Wählen Sie eine bis acht numerische DNS-Listen-Adressen.

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
Verwenden Sie eindeutige numerische IPv4- oder IPv6-Listen-Adressen ohne Zonenkennung.

Use a DNS port from 1024 to 65535.
Verwenden Sie einen DNS-Port von 1024 bis 65535.

Choose a separate metrics port from 1024 to 65535.
Wählen Sie einen eigenen Metrik-Port von 1024 bis 65535.

Cache entries
Cache-Einträge

Enable the cache to serve stale answers.
Aktivieren Sie den Cache, um abgelaufene Antworten auszuliefern.

Stale window in seconds
Zeitfenster für abgelaufene Antworten in Sekunden

The HTTPS connection deadline must fit within the total deadline.
Die Frist für den HTTPS-Verbindungsaufbau muss innerhalb der Gesamtfrist liegen.

Parallel request delay
Verzögerung der parallelen Anfrage

Parallel requests require a backup and a delay below the total HTTPS deadline.
Parallele Anfragen brauchen einen Ersatzanbieter und eine Verzögerung unterhalb der gesamten HTTPS-Frist.

Resolver settings
Resolver-Einstellungen

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
Änderungen gelten ab dem nächsten Start des mitgelieferten Resolvers. System-DNS und laufende Dienste bleiben unverändert.

Settings section
Einstellungsbereich

Listeners
Listener

Upstreams
Upstreams

Cache & filtering
Cache und Filter

Limits
Grenzwerte

Review network and privacy changes
Netzwerk- und Datenschutzänderungen prüfen

Cancel
Abbrechen

Apply settings
Einstellungen anwenden

DNS listeners
DNS-Listener

Listen addresses
Listen-Adressen

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
Geben Sie bis zu acht IPv4- oder IPv6-Adressen ein, getrennt durch Kommas oder Zeilenumbrüche. Verwenden Sie 127.0.0.1 oder ::1 nur für diesen Mac.

DNS port
DNS-Port

Enable loopback metrics
Loopback-Metriken aktivieren

Metrics port
Metrik-Port

Monitoring uses 127.0.0.1 and needs a separate port.
Die Überwachung nutzt 127.0.0.1 und braucht einen eigenen Port.

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
Der Resolver kann ohne Metriken laufen. Anfragediagramme und Verkehrssummen stehen dann nicht zur Verfügung.

Client access
Client-Zugriff

Allowed networks
Zugelassene Netzwerke

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
Eine leere Liste lässt jeden erreichbaren Client zu. Geben Sie bis zu 64 Adressen oder CIDR-Netzwerke ein. Nehmen Sie 127.0.0.0/8 und ::1 ausdrücklich auf, wenn lokale Clients Zugriff brauchen.

Primary DNS over HTTPS
Primäres DNS über HTTPS

Primary HTTPS URL
Primäre HTTPS-URL

Primary bootstrap IPs
Primäre Bootstrap-IPs

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
Verwenden Sie pro Hostname bis zu acht durch Kommas getrennte Bootstrap-IPs. Ein Wechsel des Hosts löscht dessen Adressen. Lassen Sie das Feld für numerische HTTPS-Endpunkte leer.

Backup provider
Ersatzanbieter

Enable failover
Failover aktivieren

Backup HTTPS URL
Ersatz-HTTPS-URL

Backup bootstrap IPs
Ersatz-Bootstrap-IPs

1–99% of the total HTTPS deadline
1–99 % der gesamten HTTPS-Frist

Race a delayed backup request
Verzögerte Ersatzanfrage parallel starten

Parallel request delay (ms)
Verzögerung der parallelen Anfrage (ms)

Below the total HTTPS deadline
Unterhalb der gesamten HTTPS-Frist

Both providers may receive the same query. Choose providers with compatible policies.
Beide Anbieter können dieselbe Anfrage erhalten. Wählen Sie Anbieter mit vereinbaren Richtlinien.

Transport and privacy
Transport und Datenschutz

Prefer HTTP/3 with fallback
HTTP/3 bevorzugen, mit Rückfall

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
Nicht verfügbar: Die System-libcurl dieses Mac unterstützt kein HTTP/3. Anfragen nutzen HTTP/2.

Startup requires a libcurl build with HTTP/3 support.
Der Start setzt eine libcurl-Version mit HTTP/3-Unterstützung voraus.

Pad EDNS requests
EDNS-Anfragen auffüllen

Use transaction ID 0 for eligible requests
Transaktions-ID 0 für geeignete Anfragen verwenden

Forward EDNS Client Subnet (ECS)
EDNS Client Subnet (ECS) weiterleiten

This can reveal a client’s network to upstream providers.
Das kann Upstream-Anbietern das Netzwerk eines Clients offenlegen.

Custom CA bundle
Eigenes CA-Bundle

Remove
Entfernen

Choose…
Auswählen…

Choose a PEM CA bundle
PEM-Datei mit CA-Bundle auswählen

Choose a CA bundle
CA-Bundle auswählen

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
Die gewählten Zertifizierungsstellen gelten für beide Anbieter. Die Prüfung des HTTPS-Hostnamens bleibt aktiv.

Optional
Optional

Answer cache
Antwort-Cache

Enable cache
Cache aktivieren

Serve expired answers if upstreams fail
Abgelaufene Antworten ausliefern, wenn die Upstreams ausfallen

Stale answer window (s)
Zeitfenster für abgelaufene Antworten (s)

Domain filtering
Domainfilter

Enable filtering
Filter aktivieren

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
Wählen Sie mindestens eine Sperrliste. Vor dem Anwenden lassen sich bis zu 64 Dateien gemeinsam prüfen.

Blocklists
Sperrlisten

Allowlist exceptions
Ausnahmen (Zulassungsliste)

Block response
Sperrantwort

File check interval (ms)
Intervall der Dateiprüfung (ms)

100–86400000 or 0 to disable
100–86400000 oder 0 zum Deaktivieren

Add files…
Dateien hinzufügen…

Choose at most 64 policy files across both lists.
Wählen Sie für beide Listen zusammen höchstens 64 Richtliniendateien.

Add files to {0}
Dateien hinzufügen: {0}

Remove {0}
Entfernen: {0}

Connections, timeouts and reply size
Verbindungen, Fristen und Antwortgröße

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
Grenzwerte pro Quelle gelten für jede IPv4-Adresse oder jedes IPv6-/64. Die Verbindungsfrist muss innerhalb der gesamten HTTPS-Frist liegen.

Restore default limits
Standardgrenzwerte wiederherstellen

Checking settings…
Einstellungen werden geprüft…

Restore all defaults
Alle Standardwerte wiederherstellen

Defaults restored in this editor. Validate and apply to keep them.
Standardwerte in diesem Editor wiederhergestellt. Prüfen und anwenden, um sie zu behalten.

Put every resolver setting back to its built-in value. Nothing changes until you apply.
Setzt jede Resolver-Einstellung auf ihren Ausgangswert zurück. Nichts ändert sich, bevor Sie anwenden.

Validate and apply
Prüfen und anwenden

Background and startup
Hintergrund und Start

Keep running in the menu bar when the window closes
In der Menüleiste weiterlaufen, wenn das Fenster geschlossen wird

Start the resolver when DNSProxy opens
Resolver starten, wenn DNSProxy geöffnet wird

Open DNSProxy at login
DNSProxy bei der Anmeldung öffnen

Notify me if the resolver stops or fails over
Benachrichtigen, wenn der Resolver stoppt oder auf den Ersatz wechselt

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
macOS hat das Anmeldeobjekt nicht geändert. Bewegen Sie DNSProxy in den Ordner „Programme“ oder nutzen Sie Systemeinstellungen › Allgemein › Anmeldeobjekte.

Allow notifications for DNSProxy in System Settings › Notifications first.
Erlauben Sie zuerst Mitteilungen für DNSProxy unter Systemeinstellungen › Mitteilungen.

DNS port {0}
DNS-Port {0}

Open DNSProxy
DNSProxy öffnen

Stop resolver
Resolver stoppen

Disconnect
Trennen

Start resolver
Resolver starten

Quit DNSProxy
DNSProxy beenden

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
HTTP/3 ist mit der System-libcurl dieses Mac nicht verfügbar. Schalten Sie „HTTP/3 bevorzugen“ aus.

Check the settings before starting.
Prüfen Sie die Einstellungen vor dem Start.

Stop the session before editing.
Stoppen Sie die Sitzung vor dem Bearbeiten.

A session is already running.
Es läuft bereits eine Sitzung.

Check the listener and upstream settings.
Prüfen Sie die Listener- und Upstream-Einstellungen.

DNSProxy is using the backup provider
DNSProxy nutzt den Ersatzanbieter

The primary DNS provider did not answer in time.
Der primäre DNS-Anbieter hat nicht rechtzeitig geantwortet.

Collect a sample before exporting.
Erfassen Sie vor dem Export eine Messung.

The DNSProxy resolver stopped
Der DNSProxy-Resolver wurde beendet

It exited on its own. Open DNSProxy to check ports and settings.
Er hat sich von selbst beendet. Öffnen Sie DNSProxy, um Ports und Einstellungen zu prüfen.

Use port numbers from 1024 to 65535.
Verwenden Sie Portnummern von 1024 bis 65535.

Choose different ports for DNS and metrics.
Wählen Sie unterschiedliche Ports für DNS und Metriken.

Use an HTTPS address without credentials, escapes, a query or a fragment.
Verwenden Sie eine HTTPS-Adresse ohne Zugangsdaten, Escape-Sequenzen, Abfrage oder Fragment.

Leave the bootstrap field empty for a numeric upstream.
Lassen Sie das Bootstrap-Feld bei einem numerischen Upstream leer.

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
Verwenden Sie bis zu acht durch Kommas getrennte numerische IP-Adressen oder lassen Sie Bootstrap leer.

Sampling and appearance
Messung und Erscheinungsbild

Refresh every {0} s
Alle {0} s aktualisieren

Timeout {0} s
Zeitlimit {0} s

History · {0} samples
Verlauf · {0} Messungen

Show charts
Diagramme anzeigen

Appearance
Erscheinungsbild

System
System

Light
Hell

Dark
Dunkel

Last good sample
Letzte gültige Messung

{0} s ago
vor {0} s

Collection
Erfassung

Interval
Intervall

Waiting for baseline
Warten auf Ausgangswert

Detected resets
Erkannte Rücksetzungen

Start a resolver or connect to a local metrics port.
Starten Sie einen Resolver oder verbinden Sie sich mit einem lokalen Metrik-Port.

Sample health
Zustand der Messung

No fresh interval. A snapshot will identify the last sample as retained.
Kein neues Intervall. Ein Schnappschuss kennzeichnet die letzte Messung als aufbewahrt.

Next launch · redacted preview
Nächster Start · geschwärzte Vorschau

Export monitoring snapshot…
Überwachungs-Schnappschuss exportieren…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
Sichert aggregierte Zähler, Raten, Diagrammwerte und den Messzustand als JSON. Protokoll, Befehl und Pfade bleiben außerhalb der Datei.

Session log
Sitzungsprotokoll

Clear
Leeren

No events yet.
Noch keine Ereignisse.

Snapshot saved.
Schnappschuss gesichert.

Could not export this snapshot. Check write access and retry.
Dieser Schnappschuss ließ sich nicht exportieren. Prüfen Sie die Schreibrechte und versuchen Sie es erneut.

The bundled policy validator is unavailable.
Die mitgelieferte Richtlinienprüfung ist nicht verfügbar.

The bundled resolver could not check these files.
Der mitgelieferte Resolver konnte diese Dateien nicht prüfen.

Policy validation timed out after 30 seconds.
Die Richtlinienprüfung hat nach 30 Sekunden das Zeitlimit erreicht.

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
Der Resolver hat diese Listen abgelehnt. Prüfen Sie Dateizugriff und Domain-Syntax. Die Einstellungen sind unverändert.

Last exit {0}
Letzter Beendigungscode {0}

Demo mode leaves local processes and services untouched.
Der Demomodus lässt lokale Prozesse und Dienste unberührt.

Resolver instance
Resolver-Instanz

Choose a resolver
Resolver auswählen

Launched by this window
Von diesem Fenster gestartet

PID {0} · Unavailable
PID {0} · Nicht verfügbar

Packaged system service
Installierter Systemdienst

Process unavailable. Check permissions or select a running resolver.
Prozess nicht verfügbar. Prüfen Sie die Berechtigungen oder wählen Sie einen laufenden Resolver.

Select a readable resolver to inspect its resources and startup options.
Wählen Sie einen lesbaren Resolver, um seine Ressourcen und Startoptionen einzusehen.

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
Die Prozessansicht ist nur lesend. Verkehrswerte folgen unabhängig davon dem verbundenen Metrik-Port.

Process ID
Prozess-ID

Uptime
Laufzeit

CPU · one core
CPU · ein Kern

Peak sampled CPU
Gemessene CPU-Spitze

Resident memory
Belegter Speicher

Peak sampled memory
Gemessene Speicherspitze

Threads
Threads

Startup options
Startoptionen

Loopback metrics port
Loopback-Metrik-Port

Off
Aus

Other argument values are hidden for privacy.
Andere Argumentwerte sind zum Schutz der Privatsphäre ausgeblendet.

Connect to loopback port {0}
Mit Loopback-Port {0} verbinden

Startup arguments unavailable or unrecognized.
Startargumente nicht verfügbar oder nicht erkannt.

View
Ansicht

Queries
Anfragen

Queries per second
Anfragen pro Sekunde

queries per second
Anfragen pro Sekunde

Latency
Latenz

Latency (ms)
Latenz (ms)

milliseconds
Millisekunden

Local resolver
Lokaler Resolver

Upstream HTTPS URL
Upstream-HTTPS-URL

HTTPS resolver URL
URL des HTTPS-Resolvers

Enter an HTTPS URL without credentials, query parameters or a fragment.
Geben Sie eine HTTPS-URL ohne Zugangsdaten, Abfrageparameter oder Fragment ein.

Bootstrap IP
Bootstrap-IP

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
Verwenden Sie für einen Hostnamen bis zu acht durch Kommas getrennte IP-Adressen. Lassen Sie das Feld bei numerischen HTTPS-Hosts leer.

Check settings. {0}
Einstellungen prüfen. {0}

Synthetic data only
Nur synthetische Daten

Run the bundled resolver with these settings (⌘R)
Den mitgelieferten Resolver mit diesen Einstellungen starten (⌘R)

Connect to existing resolver
Mit vorhandenem Resolver verbinden

Use the metrics port to monitor an existing resolver (⌘K)
Über den Metrik-Port einen vorhandenen Resolver überwachen (⌘K)

Close the demo and launch normally for live monitoring.
Schließen Sie die Demo und starten Sie normal, um live zu überwachen.

Only the metrics port applies here. Disconnect to edit settings.
Hier gilt nur der Metrik-Port. Trennen Sie die Verbindung, um Einstellungen zu bearbeiten.

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
Zum Bearbeiten stoppen. Beim Schließen dieses Fensters läuft der Resolver weiter; stoppen Sie ihn über das Menüleistensymbol oder mit „Beenden“.

Stop to edit settings. Closing this window also stops the resolver it started.
Zum Bearbeiten stoppen. Beim Schließen dieses Fensters stoppt auch der von ihm gestartete Resolver.

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
„Starten“ leitet geeignete Anfragen an Ihren HTTPS-Anbieter weiter. „Verbinden“ nutzt nur den Metrik-Port.

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
Die Summen umfassen die gesamte Laufzeit des Resolvers. Cache-Einträge und laufende Anfragen zeigen den letzten Messwert.

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
Der Start eines Resolvers lässt das System-DNS unverändert. Senden Sie Anfragen an seinen lokalen DNS-Port, um Verkehr zu sehen.

Resolver options…
Resolver-Optionen…

Resume
Fortsetzen

Pause
Pausieren

Sample now
Jetzt messen

Resolver activity
Resolver-Aktivität

Monitor status
Überwachungsstatus

UDP and TCP queries received since this resolver started.
UDP- und TCP-Anfragen seit dem Start dieses Resolvers.

Queries answered from the cache.
Aus dem Cache beantwortete Anfragen.

Unexpired entries in the cache right now.
Derzeit nicht abgelaufene Einträge im Cache.

DNS over HTTPS requests sent to the upstream provider.
An den Upstream-Anbieter gesendete DNS-über-HTTPS-Anfragen.

Failed upstream requests, including timeouts.
Fehlgeschlagene Upstream-Anfragen, einschließlich Zeitüberschreitungen.

Queries currently waiting for an upstream reply.
Anfragen, die gerade auf eine Upstream-Antwort warten.

Unavailable
Nicht verfügbar

Latest {0}
Letzter Wert: {0}

Waiting for interval data.
Warten auf Intervalldaten.

Intervals: {0}
Intervalle: {0}

Latest
Letzter Wert

Interval {0}
Intervall {0}

Idle
Bereit

Paused
Pausiert

Demo
Demo

Ready to start
Startbereit

Invalid port
Ungültiger Port

Connecting
Verbindung wird aufgebaut

Invalid settings
Ungültige Einstellungen

Starting
Startet

Launched
Gestartet

Running
Läuft

Connected
Verbunden

Disconnected
Getrennt

Stopping
Wird gestoppt

Stopped
Gestoppt

Exited
Beendet

Start a local resolver or connect to an existing metrics listener.
Starten Sie einen lokalen Resolver oder verbinden Sie sich mit einem vorhandenen Metrik-Listener.

Synthetic data. No listener or DNS requests.
Synthetische Daten. Kein Listener und keine DNS-Anfragen.

Options validated for the next local resolver.
Optionen für den nächsten lokalen Resolver geprüft.

Use a metrics port from 1024 to 65535.
Verwenden Sie einen Metrik-Port von 1024 bis 65535.

Reading aggregate metrics from the local resolver.
Aggregierte Metriken des lokalen Resolvers werden gelesen.

Reinstall the app with its matching resolver.
Installieren Sie die App mit dem passenden Resolver neu.

The resolver could not start. Check the app installation.
Der Resolver konnte nicht starten. Prüfen Sie die Installation der App.

Waiting for the local resolver to open its listeners.
Warten, bis der lokale Resolver seine Listener öffnet.

Metrics are disabled. Check process status in the inspector.
Metriken sind deaktiviert. Prüfen Sie den Prozessstatus in der Prozessansicht.

DNS on {0} · port {1}. System DNS unchanged.
DNS auf {0} · Port {1}. System-DNS unverändert.

Read-only monitoring. Disconnecting leaves the resolver running.
Nur lesende Überwachung. Beim Trennen läuft der Resolver weiter.

No valid metrics. Try a manual refresh.
Keine gültigen Metriken. Versuchen Sie eine manuelle Aktualisierung.

No valid metrics. Check the local listener and port. Retrying.
Keine gültigen Metriken. Prüfen Sie den lokalen Listener und den Port. Neuer Versuch folgt.

Monitoring stopped. The existing resolver was left running.
Überwachung gestoppt. Der vorhandene Resolver läuft weiter.

Waiting for the local resolver to exit.
Warten, bis der lokale Resolver beendet ist.

The local resolver did not respond and was forced to quit.
Der lokale Resolver hat nicht reagiert und wurde zwangsweise beendet.

The local resolver has stopped.
Der lokale Resolver wurde gestoppt.

Resolver exit code {0}. Check ports and policy settings.
Beendigungscode des Resolvers: {0}. Prüfen Sie Ports und Richtlinieneinstellungen.

Cache hits
Cache-Treffer

Upstream
Upstream

Failures
Fehler

In flight
In Arbeit

Overview
Übersicht

Monitoring
Überwachung

Process
Prozess

Diagnostics
Diagnose

All
Alle

Client p95
Client p95

Upstream p95
Upstream p95

Upstream connections
Upstream-Verbindungen

TCP connections per source
TCP-Verbindungen pro Quelle

Requests per source
Anfragen pro Quelle

TCP idle timeout (ms)
TCP-Leerlaufzeitlimit (ms)

TCP read and write deadline (ms)
TCP-Lese- und Schreibfrist (ms)

HTTPS connection deadline (ms)
HTTPS-Verbindungsfrist (ms)

Total HTTPS deadline (ms)
Gesamte HTTPS-Frist (ms)

UDP reply ceiling (bytes)
Obergrenze für UDP-Antworten (Byte)

Checking…
Wird geprüft…

Not loaded
Nicht geladen

Waiting
Wartet

Scheduled
Geplant

Loaded
Geladen

Recent interval
Letztes Intervall

Estimated latency
Geschätzte Latenz

Client DNS replies
DNS-Antworten an Clients

Upstream attempts
Upstream-Versuche

Upstream endpoints
Upstream-Endpunkte

Mean transfer durations
Mittlere Übertragungsdauern

Cache and filtering
Cache und Filter

Capacity and TCP
Kapazität und TCP

Duration
Dauer

Resolver uptime
Laufzeit des Resolvers

Reset
Zurückgesetzt

Live
Live

Baseline
Ausgangswert

All queries
Alle Anfragen

UDP queries
UDP-Anfragen

TCP queries
TCP-Anfragen

Cache hit rate
Cache-Trefferquote

Upstream failure rate
Upstream-Fehlerquote

Connection reuse
Wiederverwendete Verbindungen (Anteil)

Client p50
Client p50

Client p99
Client p99

Upstream p50
Upstream p50

Upstream p99
Upstream p99

Started
Gestartet

Completed
Abgeschlossen

Successful
Erfolgreich

Failed
Fehlgeschlagen

Timed out
Zeitüberschreitung

Reused connections
Wiederverwendete Verbindungen

New connections
Neue Verbindungen

HTTP/1 replies
HTTP/1-Antworten

HTTP/2 replies
HTTP/2-Antworten

HTTP/3 replies
HTTP/3-Antworten

Primary attempts
Versuche (primär)

Primary replies
Antworten (primär)

Primary failures
Fehler (primär)

Primary race wins
Gewonnene Rennen (primär)

Backup attempts
Versuche (Ersatz)

Backup replies
Antworten (Ersatz)

Backup failures
Fehler (Ersatz)

Backup race wins
Gewonnene Rennen (Ersatz)

Hedges started
Parallele Anfragen gestartet

Hedges suppressed
Parallele Anfragen unterdrückt

Hedges cancelled
Parallele Anfragen abgebrochen

Queue
Warteschlange

First byte
Erstes Byte

Cache misses
Cache-Fehlgriffe

Stale replies
Abgelaufene Antworten

Satisfied queries
Erledigte Anfragen

Blocked queries
Blockierte Anfragen

Blocked aliases
Blockierte Aliasse

Coalesced UDP queries
Zusammengefasste UDP-Anfragen

Deny entries
Sperreinträge

Allow entries
Zulassungseinträge

Policy generation
Richtliniengeneration

Policy age
Alter der Richtlinie

Policy memory
Speicher der Richtlinie

Successful reloads
Erfolgreiche Neuladungen

Failed reloads
Fehlgeschlagene Neuladungen

Active attempts
Aktive Versuche

TCP clients
TCP-Clients

Overload rejections
Ablehnungen wegen Überlast

Rejected by source limit
Abgelehnt durch Quellenlimit

Rejected by capacity
Abgelehnt durch Kapazität

TCP accepted
TCP angenommen

TCP closed
TCP geschlossen

Idle timeouts
Leerlauf-Zeitüberschreitungen

I/O timeouts
E/A-Zeitüberschreitungen

Invalid queries
Ungültige Anfragen

Invalid replies
Ungültige Antworten

Truncated replies
Abgeschnittene Antworten
"""#
}
