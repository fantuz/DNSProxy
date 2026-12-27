"""DNSProxy desktop monitor: German.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
System

Light
Hell

Dark
Dunkel

DISCONNECTED
GETRENNT

STALE
VERALTET

PAUSED
PAUSIERT

CONNECTING
VERBINDET

DEMO
DEMO

LIVE
LIVE

Connecting…
Verbindung wird aufgebaut…

Pause automatic sampling; Refresh now still takes one sample
Automatische Messung pausieren; „Jetzt aktualisieren“ nimmt weiterhin eine Messung vor

Start a separate resolver owned by this window
Einen eigenen Resolver starten, der zu diesem Fenster gehört

Detecting local DNSProxy
Lokaler DNSProxy wird gesucht

Automatic, or 9090
Automatisch oder 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
Liest nur 127.0.0.1:PORT/metrics. Aktivieren Sie Loopback-Metriken bei einem vorhandenen Dienst ausdrücklich oder nutzen Sie „Resolver starten“.

Recent interval · client replies and upstream attempts
Letztes Intervall · Antworten an Clients und Upstream-Versuche

Query activity
Anfrageaktivität

Waiting for the first sample
Warten auf die erste Messung

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
Beobachtete Anfrageraten über die verstrichene Zeit. Lücken trennen pausierte oder fehlgeschlagene Messungen; es werden keine künstlichen Punkte eingefügt.

Waiting for activity history
Warten auf den Aktivitätsverlauf

Estimated p95 · recent sampling window
Geschätztes p95 · letztes Messfenster

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
p95-Schätzungen aus begrenzten Histogrammklassen über das letzte Messfenster. Fehlende Daten und Pausen erzeugen Lücken; dies sind keine Spuren einzelner Anfragen.

Waiting for timing samples
Warten auf Zeitmessungen

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
Dieser Monitor liest den verfügbaren nativen Prozess- und Dienststatus sowie den vorhandenen Loopback-Listener /metrics. Er ändert weder einen überwachten Dienst noch das System-DNS. Der Reiter „Resolver starten“ kann einen eigenen Prozess als normaler Benutzer starten.

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
Die Aktivität eingehender Anfragen wird aus Zähleränderungen zwischen den Messungen abgeleitet. Das ist kein Paketmitschnitt: Client-Adressen, Anfragenamen und Anfrageinhalte werden weder erfasst noch angezeigt.

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
Die bevorzugte HTTP-Version ist eine Starteinstellung. Die tatsächlichen Antwortzähler für HTTP/1, HTTP/2 und HTTP/3 zeigen, was libcurl verwendet hat; HTTP/3 zu bevorzugen beweist nicht, dass HTTP/3 ausgehandelt wurde.

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
Die mittlere Upstream-Zeit ist der Mittelwert über die Laufzeit für abgeschlossene Versuche einschließlich Fehlschlägen. Erledigte Anfragen zählen vollständige NOERROR- oder NXDOMAIN-Antworten, die an Client-Sockets geschrieben wurden; abgeschnittene Antworten, andere DNS-Fehler und lokale Richtliniensperren sind ausgenommen. Versuche, Client-Anfragen, zusammengefasste Anfragen und Cache-Treffer haben unterschiedliche Nenner.

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
Übertragene Bytes und der Durchsatz der Systemschnittstellen werden vom Daemon nicht bereitgestellt. Sie werden nicht aus Anfragezahlen geschätzt. Eine nicht verfügbare Metrik wird als Strich angezeigt, nicht als Null.

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
„Pause“ wechselt zur Messung auf Abruf mit „Jetzt aktualisieren“. Die automatische Abfrage ruht auch, solange das Fenster nicht angezeigt wird. Das Schließen der GUI stoppt den von ihr gestarteten Resolver; externe Daemons und Dienste laufen weiter.

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
Nutzen Sie die Instanzauswahl, wenn mehrere Resolver laufen. Der Dienststatus wird unabhängig vom Dienstmanager der Plattform gelesen und ändert den Daemon nie. Sind die Prozessmetadaten eingeschränkt, bietet --metrics-port PORT eine reine Verkehrsüberwachung ohne Root-Rechte und ohne abgeleitete Starteinstellungen.

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
Perzentile sind Schätzungen, interpoliert aus begrenzten Histogrammklassen über die letzten Messungen. Client-Zeiten umfassen vollständige UDP/TCP-Antworten, Cache-Treffer, Richtliniensperren und DNS-Fehler. Versuchszeiten umfassen abgeschlossene Fehlschläge, aber keine abgebrochenen unterlegenen Rennen. Es wird kein Anfrageprotokoll erfasst. Ein Strich bedeutet zu wenige Messungen oder einen älteren Daemon ohne Histogramme; „über dem Bereich“ bezeichnet die letzte, unbegrenzte Klasse.

Sampling every {0} s · Read only
Messung alle {0} s · Nur lesend

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
Die Werte des letzten Intervalls nutzen die Änderungen zwischen aufeinanderfolgenden erfolgreichen Messungen. Quoten im Leerlauf und nicht unterstützte Metriken erscheinen als Strich. Kapazitäts- und Richtlinienwerte beschreiben die letzte Messung; die Summen der Übersicht beschreiben die Laufzeit des Daemons.

Export DNSProxy monitoring snapshot
DNSProxy-Überwachungs-Schnappschuss exportieren

Save
Sichern

Cancel
Abbrechen

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
„System“ folgt der GTK-Themeneinstellung. Unter Windows und macOS liest GTK die Einstellung des Betriebssystems möglicherweise nicht; wählen Sie dort Hell oder Dunkel. Die Auswahl wird für dieses Benutzerkonto gespeichert.

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
Bei einer Zeitüberschreitung bleiben die letzten Statistiken erhalten und werden als veraltet markiert. Gemessene Spitzen gehören zum gewählten Resolver in dieser GUI-Sitzung; exakte Latenzmaxima gehören zur Laufzeit des Daemons. Ein anderes Aktualisierungsintervall ändert die Mittelung der Raten und die gemessenen Spitzen.

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
Starten Sie einen eigenen Resolver als Ihr Desktop-Benutzer. Stoppen und Schließen betreffen nur den von diesem Fenster gestarteten Resolver. Vorhandene Dienste und das System-DNS bleiben unverändert.

Preview a validated command; URL credentials and query values are hidden
Vorschau eines geprüften Befehls; URL-Zugangsdaten und Abfragewerte sind ausgeblendet

Options validated · Start launches a new GUI-owned resolver
Optionen geprüft · „Starten“ startet einen neuen Resolver der GUI

Resolver diagnostics
Resolver-Diagnose

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
Letzte Ausgabe eines von diesem Fenster gestarteten Resolvers. Das Protokoll ist begrenzt; URL-Zugangsdaten und Abfragewerte sind ausgeblendet. Protokolle externer Dienste behalten ihre Betriebssystemberechtigungen.

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
Sichert aggregierte Metriken und Ressourcenwerte als JSON. URLs, Startargumente, Dateipfade und Resolver-Protokolle sind ausgenommen.

Aggregate metrics only
Nur aggregierte Metriken

No GUI-owned resolver has been started
Es wurde kein Resolver der GUI gestartet

Starting the selected resolver…
Der gewählte Resolver wird gestartet…

Started PID {0} · waiting for readiness
PID {0} gestartet · Warten auf Bereitschaft

Stopping the GUI-owned resolver…
Der Resolver der GUI wird gestoppt…

Disconnected · last values retained
Getrennt · letzte Werte bleiben erhalten

Connect to a loopback metrics port to resume monitoring
Verbinden Sie sich mit einem Loopback-Metrik-Port, um die Überwachung fortzusetzen

Reading the selected instance
Die gewählte Instanz wird gelesen

PID {0} · DNS port {1} · metrics {2}
PID {0} · DNS-Port {1} · Metriken {2}

On demand
Auf Abruf

Every {0} s
Alle {0} s

{0} · Last good traffic sample {1} s ago
{0} · Letzte gültige Verkehrsmessung vor {1} s

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
Starteinstellungen, nur lesend. Ausgelassene Optionen nutzen die aktuellen Standardwerte des C-Codes; dies sind keine Messwerte des ausgehandelten Transports oder des dynamischen Richtlinienzustands.

DNSProxy · Desktop monitor
DNSProxy · Desktop-Monitor

Pause
Pausieren

Refresh now
Jetzt aktualisieren

Resolver options…
Resolver-Optionen…

Start resolver
Resolver starten

Stop launched resolver
Gestarteten Resolver stoppen

Demo mode · resolver launch is disabled
Demomodus · Resolver-Start ist deaktiviert

Ready · options apply to the next GUI-owned resolver
Bereit · Optionen gelten für den nächsten Resolver der GUI

Monitoring connection
Überwachungsverbindung

Resolver instance
Resolver-Instanz

Automatic selection
Automatische Auswahl

Reconnect
Neu verbinden

Local metrics port
Lokaler Metrik-Port

Connect
Verbinden

Disconnect
Trennen

DEMO · All values are synthetic. No DNS requests or listeners are created.
DEMO · Alle Werte sind synthetisch. Es werden keine DNS-Anfragen und keine Listener erzeugt.

All queries
Alle Anfragen

QUERIES / SECOND
ANFRAGEN / SEKUNDE

Latency history
Latenzverlauf

Client reply p95
Client-Antwort p95

Upstream attempt p95
Upstream-Versuch p95

MILLISECONDS
MILLISEKUNDEN

Estimated latency · last 60 sampling intervals
Geschätzte Latenz · letzte 60 Messintervalle

DNS traffic
DNS-Verkehr

Cache and filtering
Cache und Filter

DoH upstream
DoH-Upstream

Daemon load
Daemon-Last

Overview
Übersicht

Waiting for a readable DNSProxy process…
Warten auf einen lesbaren DNSProxy-Prozess…

Startup options
Startoptionen

How to read this
So lesen Sie die Werte

Saved for this user account.
Für dieses Benutzerkonto gespeichert.

Could not save this choice; it applies to this session only.
Diese Auswahl ließ sich nicht speichern; sie gilt nur für diese Sitzung.

Sample health
Zustand der Messung

Completed upstream attempts · recent interval
Abgeschlossene Upstream-Versuche · letztes Intervall

Client DNS replies · recent interval
DNS-Antworten an Clients · letztes Intervall

Endpoints and transfer phases · recent interval
Endpunkte und Übertragungsphasen · letztes Intervall

Cache and policy
Cache und Richtlinie

Capacity and TCP
Kapazität und TCP

Monitoring
Überwachung

Collect a successful metrics sample before exporting
Erfassen Sie vor dem Export eine erfolgreiche Metrik-Messung

Monitor preferences · apply immediately
Monitor-Einstellungen · gelten sofort

Appearance
Erscheinungsbild

Automatic refresh
Automatisch aktualisieren

Show activity chart
Aktivitätsdiagramm anzeigen

Preferences
Einstellungen

Preview command
Befehlsvorschau

Launch resolver
Resolver starten

Stop this window's resolver before changing its startup options.
Stoppen Sie den Resolver dieses Fensters, bevor Sie seine Startoptionen ändern.

cache
Cache

filtering
Filter

EDNS padding
EDNS-Padding

HTTP/3 preference
HTTP/3-Präferenz

backup upstream
Ersatz-Upstream

Stop the GUI-owned resolver before applying startup options
Stoppen Sie den Resolver der GUI, bevor Sie Startoptionen anwenden

Validated invocation · URL credentials and query values are hidden
Geprüfter Aufruf · URL-Zugangsdaten und Abfragewerte sind ausgeblendet

Export monitoring snapshot…
Überwachungs-Schnappschuss exportieren…

Diagnostics
Diagnose

GUI-owned PID {0} · recent output retained
PID {0} der GUI · letzte Ausgabe bleibt erhalten

Resolver exited with status {0}
Resolver mit Status {0} beendet

{0}; see Diagnostics
{0}; siehe Diagnose

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
Wählen Sie einen Metrik-Port von 1 bis 65535 oder lassen Sie das Feld für die automatische Auswahl leer

Resume
Fortsetzen

Traffic only · port {0}
Nur Verkehr · Port {0}

Selected PID {0} · unavailable
Gewählte PID {0} · nicht verfügbar

No fresh data · last values retained
Keine neuen Daten · letzte Werte bleiben erhalten

Disconnected · statistics held
Getrennt · Statistiken angehalten

Waiting for metrics
Warten auf Metriken

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}. Aktivieren Sie Loopback-Metriken beim Dienst ausdrücklich oder starten Sie einen eigenen Resolver über „Resolver starten“.

No fresh metrics · last interval retained
Keine neuen Metriken · letztes Intervall bleibt erhalten

Running PID {0} · metrics responding
PID {0} läuft · Metriken antworten

DEMO · Receiving metrics
DEMO · Metriken werden empfangen

Receiving metrics
Metriken werden empfangen

Traffic unavailable — last history retained
Verkehr nicht verfügbar — letzter Verlauf bleibt erhalten

p95 estimates from histogram deltas · pauses and missing timings create gaps
p95-Schätzungen aus Histogrammänderungen · Pausen und fehlende Zeiten erzeugen Lücken

Invocation values
Aufrufwerte

Disabled / unset
Deaktiviert / nicht gesetzt

{0} samples · {1} s recorded · scale 0–{2} queries/s
{0} Messungen · {1} s aufgezeichnet · Skala 0–{2} Anfragen/s

Monitor
Monitor

GUI-owned resolver
Resolver der GUI

Queries / second
Anfragen / Sekunde

Peak sampled QPS
Gemessene QPS-Spitze

Satisfied queries
Erledigte Anfragen

Mean upstream time
Mittlere Upstream-Zeit

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
Fehlgeschlagene Upstream-Versuche

Cache hit ratio
Cache-Trefferquote

Reused upstream attempts
Wiederverwendete Upstream-Versuche

Collecting baseline
Ausgangswert wird erfasst

Live interval
Live-Intervall

Resolver counters reset · new baseline
Resolver-Zähler zurückgesetzt · neuer Ausgangswert

No fresh metrics · interval unavailable
Keine neuen Metriken · Intervall nicht verfügbar

Refresh interval (seconds)
Aktualisierungsintervall (Sekunden)

Metrics socket timeout (seconds)
Zeitlimit des Metrik-Sockets (Sekunden)

Chart samples
Diagramm-Messpunkte

No optional features selected
Keine optionalen Funktionen gewählt

Could not start resolver: {0}
Resolver ließ sich nicht starten: {0}

Resolver launch failed: {0}
Resolver-Start fehlgeschlagen: {0}

Traffic unavailable
Verkehr nicht verfügbar

No fresh data · chart and statistics held
Keine neuen Daten · Diagramm und Statistiken angehalten

Waiting for the first traffic sample
Warten auf die erste Verkehrsmessung

Running PID {0} · traffic metrics unavailable
PID {0} läuft · Verkehrsmetriken nicht verfügbar

DNSProxy PID {0}
DNSProxy-PID {0}

Process settings unavailable
Prozesseinstellungen nicht verfügbar

Collecting baseline…
Ausgangswert wird erfasst…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
Startoptionen für diesen Prozess nicht verfügbar. Die Verkehrsüberwachung funktioniert weiterhin über Loopback-Metriken.

Unrecognised arguments present: defaults may differ in this daemon version.
Nicht erkannte Argumente vorhanden: Die Standardwerte können in dieser Daemon-Version abweichen.

Client reply p50 / p95 / p99
Client-Antwort p50 / p95 / p99

Completed attempt p50 / p95 / p99
Abgeschlossener Versuch p50 / p95 / p99

UDP queries
UDP-Anfragen

TCP queries
TCP-Anfragen

In flight
In Arbeit

TCP clients
TCP-Clients

Coalesced UDP queries
Zusammengefasste UDP-Anfragen

Invalid queries / responses
Ungültige Anfragen / Antworten

Overload rejections
Ablehnungen wegen Überlast

Truncated UDP replies
Abgeschnittene UDP-Antworten

Peak sampled in flight
Gemessene Spitze in Arbeit

Max client reply · daemon lifetime
Längste Client-Antwort · Daemon-Laufzeit

Cache hits / misses
Cache-Treffer / Fehlgriffe

Blocked queries / aliases
Blockierte Anfragen / Aliasse

Deny / allow entries
Sperr- / Zulassungseinträge

Blocklist reload failures
Fehlgeschlagene Neuladungen der Sperrlisten

Attempts
Versuche

Successful / failed attempts
Erfolgreiche / fehlgeschlagene Versuche

Timeouts
Zeitüberschreitungen

Max attempt · daemon lifetime
Längster Versuch · Daemon-Laufzeit

Failed completed attempts
Fehlgeschlagene abgeschlossene Versuche

Reused attempts / completed attempts
Wiederverwendete Versuche / abgeschlossene Versuche

HTTP/1 · HTTP/2 · HTTP/3 replies
HTTP/1 · HTTP/2 · HTTP/3-Antworten

Reused requests / new connections
Wiederverwendete Anfragen / neue Verbindungen

Primary / backup attempts
Versuche primär / Ersatz

Parallel backups / backup wins
Parallele Ersatzanfragen / vom Ersatz gewonnene Rennen

CPU (% of one core)
CPU (% eines Kerns)

Peak sampled CPU
Gemessene CPU-Spitze

Resident memory
Belegter Speicher

Peak sampled memory
Gemessene Speicherspitze

Missed traffic samples · session
Verpasste Verkehrsmessungen · Sitzung

Process uptime
Prozesslaufzeit

Process ID
Prozess-ID

Packaged system service
Installierter Systemdienst

Daemon / libcurl version
Daemon- / libcurl-Version

Built HTTP/2 · HTTP/3 support
Einkompilierte Unterstützung für HTTP/2 · HTTP/3

Interval status
Intervallstatus

Observed interval
Beobachtetes Intervall

Last good sample age
Alter der letzten gültigen Messung

Collection duration
Erfassungsdauer

Detected resets · session
Erkannte Rücksetzungen · Sitzung

Completed attempts
Abgeschlossene Versuche

Successful attempts
Erfolgreiche Versuche

Failed attempts
Fehlgeschlagene Versuche

Timeouts / completed attempts
Zeitüberschreitungen / abgeschlossene Versuche

Reused / completed attempts
Wiederverwendet / abgeschlossene Versuche

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / Sonstige

Primary attempts / replies / failures
Versuche / Antworten / Fehler (primär)

Backup attempts / replies / failures
Versuche / Antworten / Fehler (Ersatz)

Primary / backup race wins
Gewonnene Rennen primär / Ersatz

Hedges started / suppressed / cancelled
Parallele Anfragen gestartet / unterdrückt / abgebrochen

Mean queue time
Mittlere Wartezeit in der Warteschlange

Mean TLS time
Mittlere TLS-Zeit

Mean time to first byte
Mittlere Zeit bis zum ersten Byte

Cache hits / misses · interval
Cache-Treffer / Fehlgriffe · Intervall

Cache hit ratio · interval
Cache-Trefferquote · Intervall

Live cache slots / capacity
Belegte Cache-Plätze / Kapazität

Blocked queries / aliases · interval
Blockierte Anfragen / Aliasse · Intervall

Coalesced UDP queries · interval
Zusammengefasste UDP-Anfragen · Intervall

Policy generation
Richtliniengeneration

Policy age
Alter der Richtlinie

Policy memory
Speicher der Richtlinie

Reload successes / failures · interval
Erfolgreiche / fehlgeschlagene Neuladungen · Intervall

Active attempts / shared slots
Aktive Versuche / gemeinsame Plätze

TCP clients / capacity
TCP-Clients / Kapazität

Overload rejections · interval
Ablehnungen wegen Überlast · Intervall

TCP source / capacity rejections
TCP-Ablehnungen nach Quelle / Kapazität

TCP idle / I/O timeouts
TCP-Zeitüberschreitungen Leerlauf / E/A

Resolver uptime from metrics
Resolver-Laufzeit laut Metriken

Monitoring snapshot exported
Überwachungs-Schnappschuss exportiert

Export failed: {0}
Export fehlgeschlagen: {0}

Monitor collection failed: {0}
Erfassung des Monitors fehlgeschlagen: {0}

● {0} incoming queries since last sample
● {0} eingehende Anfragen seit der letzten Messung

○ Idle · no incoming queries since last sample
○ Leerlauf · keine eingehenden Anfragen seit der letzten Messung

On
Ein

Off
Aus

Explicit
Explizit

Default
Standard

Choose a local file for the monitoring report
Wählen Sie eine lokale Datei für den Überwachungsbericht

DNS {0} · port {1}
DNS {0} · Port {1}

metrics {0}
Metriken {0}

metrics disabled
Metriken deaktiviert

Leave the bootstrap IP empty for a numeric HTTPS endpoint
Lassen Sie die Bootstrap-IP bei einem numerischen HTTPS-Endpunkt leer

Use 1..8 comma-separated unscoped numeric bootstrap IPs
Verwenden Sie 1..8 durch Kommas getrennte numerische Bootstrap-IPs ohne Zonenkennung

DNS port for a user process
DNS-Port für einen Benutzerprozess

Choose the native resolver EXE, not a Windows command script
Wählen Sie die native Resolver-EXE, kein Windows-Befehlsskript

Choose the dnsp-modern executable
Wählen Sie die ausführbare Datei dnsp-modern

Choose 1..8 numeric listen addresses, one per line or separated by commas
Wählen Sie 1..8 numerische Listen-Adressen, eine pro Zeile oder durch Kommas getrennt

Metrics port
Metrik-Port

Primary deadline share
Zeitanteil des primären Anbieters

Upstream connection limit
Limit für Upstream-Verbindungen

TCP connections per source
TCP-Verbindungen pro Quelle

Request slots per source
Anfrageplätze pro Quelle

TCP idle timeout (ms)
TCP-Leerlaufzeitlimit (ms)

TCP read/write deadline (ms)
TCP-Lese-/Schreibfrist (ms)

DoH connection deadline (ms)
DoH-Verbindungsfrist (ms)

DoH total deadline (ms)
Gesamte DoH-Frist (ms)

UDP reply ceiling (bytes)
Obergrenze für UDP-Antworten (Byte)

DoH connection deadline must not exceed the total deadline
Die DoH-Verbindungsfrist darf die Gesamtfrist nicht überschreiten

Hedge delay
Verzögerung der parallelen Anfrage

Choose at most 64 client networks
Wählen Sie höchstens 64 Client-Netzwerke

Blocklist reload interval (ms)
Intervall für das Neuladen der Sperrlisten (ms)

{0} must be {1}..{2}
{0} muss im Bereich {1}..{2} liegen

Upstreams must be HTTPS URLs without whitespace or fragments
Upstreams müssen HTTPS-URLs ohne Leerraum und ohne Fragment sein

DNS and metrics ports must differ
DNS- und Metrik-Port müssen sich unterscheiden

Cache entries
Cache-Einträge

Serving stale answers requires the answer cache
Das Ausliefern abgelaufener Antworten setzt den Antwort-Cache voraus

Stale answer window (s)
Zeitfenster für abgelaufene Antworten (s)

Choose a different host or port for the backup upstream
Wählen Sie für den Ersatz-Upstream einen anderen Host oder Port

Delayed parallel requests require a backup upstream
Verzögerte parallele Anfragen setzen einen Ersatz-Upstream voraus

Hedge delay must be below the DoH total deadline
Die Verzögerung der parallelen Anfrage muss unter der gesamten DoH-Frist liegen

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
Client-Netzwerke sind numerische Werte der Form ADDRESS oder ADDRESS/PREFIX

Choose an existing file for --blocklist
Wählen Sie eine vorhandene Datei für --blocklist

Blocklists and allowlists may use at most 64 files in total
Sperr- und Zulassungslisten dürfen zusammen höchstens 64 Dateien verwenden

Block response must be refused, nxdomain, nodata or null
Die Sperrantwort muss refused, nxdomain, nodata oder null sein

Blocklist reload interval must be 0 or 100..86400000 ms
Das Intervall für das Neuladen der Sperrlisten muss 0 oder 100..86400000 ms betragen

Choose an existing file for --ca-file
Wählen Sie eine vorhandene Datei für --ca-file

Policy validation timed out after 30 seconds
Die Richtlinienprüfung hat nach 30 Sekunden das Zeitlimit erreicht

Policy validation exited with status {0}
Die Richtlinienprüfung wurde mit Status {0} beendet

Choose an existing file for {0}
Wählen Sie eine vorhandene Datei für {0}

UDP and TCP listeners
UDP- und TCP-Listener

Metrics listener
Metrik-Listener

In-memory DNS cache
DNS-Cache im Arbeitsspeicher

Serve stale answers
Abgelaufene Antworten ausliefern

EDNS request padding
Auffüllen von EDNS-Anfragen

DoH transaction ID normalization
Normalisierung der DoH-Transaktions-ID

Forward client subnet (ECS)
Client-Subnetz (ECS) weiterleiten

Client allow-list
Zulassungsliste für Clients

Backup upstream
Ersatz-Upstream

Delayed parallel upstream
Verzögerter paralleler Upstream

Primary bootstrap address
Primäre Bootstrap-Adresse

Backup bootstrap address
Ersatz-Bootstrap-Adresse

Prefer HTTP/3 (with fallback)
HTTP/3 bevorzugen (mit Rückfall)

Custom CA bundle
Eigenes CA-Bundle

Domain blocklists
Domain-Sperrlisten

Allowlist exceptions
Ausnahmen (Zulassungsliste)

Periodic blocklist checks
Regelmäßige Prüfung der Sperrlisten

Multiple DNSProxy processes found; select one with --pid PID
Mehrere DNSProxy-Prozesse gefunden; wählen Sie einen mit --pid PID

Service not installed
Dienst nicht installiert

Endpoint does not expose DNSProxy query counters
Der Endpunkt stellt keine DNSProxy-Anfragezähler bereit

Metrics port must be 1..65535
Der Metrik-Port muss im Bereich 1..65535 liegen

Unexpected metrics content type
Unerwarteter Inhaltstyp der Metriken

Multiple DNSProxy instances found. Choose one in the instance selector.
Mehrere DNSProxy-Instanzen gefunden. Wählen Sie eine in der Instanzauswahl.

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
Metriken deaktiviert. Starten Sie dnsp-modern mit -m PORT für Live-Verkehr.

DNSProxy restarted during the sample; refresh to reconnect
DNSProxy wurde während der Messung neu gestartet; aktualisieren Sie, um neu zu verbinden

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
Der Metrik-Port dieser PID lässt sich nicht prüfen; lassen Sie --pid für reine Verkehrsüberwachung weg

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
Der gewählte Prozess verwendet diesen Metrik-Port nicht; lassen Sie --pid für reine Verkehrsüberwachung weg

No DNSProxy process found. Start dnsp-modern, then refresh.
Kein DNSProxy-Prozess gefunden. Starten Sie dnsp-modern und aktualisieren Sie dann.

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
Die Prozesseinstellungen sind nicht verfügbar. Geben Sie seinen Loopback-Metrik-Port ein, um den Verkehr zu überwachen.

Selected PID was reused; reopen with the new PID
Die gewählte PID wurde neu vergeben; öffnen Sie erneut mit der neuen PID

Local listeners
Lokale Listener

Client access
Client-Zugriff

DoH upstreams
DoH-Upstreams

Connection limits and deadlines
Verbindungslimits und Fristen

Resolver executable
Ausführbare Datei des Resolvers

Listen addresses (up to 8)
Listen-Adressen (bis zu 8)

DNS port
DNS-Port

Enable loopback traffic metrics
Loopback-Verkehrsmetriken aktivieren

Allowed client networks (empty serves every source)
Zugelassene Client-Netzwerke (leer bedient jede Quelle)

Request slots per source (1–128)
Anfrageplätze pro Quelle (1–128)

Primary HTTPS URL
Primäre HTTPS-URL

Primary bootstrap IPs
Primäre Bootstrap-IPs

Backup HTTPS URL
Ersatz-HTTPS-URL

Backup bootstrap IPs
Ersatz-Bootstrap-IPs

Primary deadline share (1–99%)
Zeitanteil des primären Anbieters (1–99%)

Parallel request delay (ms)
Verzögerung der parallelen Anfrage (ms)

Enable backup upstream
Ersatz-Upstream aktivieren

Delay and race backup requests
Ersatzanfragen verzögert parallel starten

Prefer HTTP/3 with fallback
HTTP/3 bevorzugen, mit Rückfall

Pad EDNS requests
EDNS-Anfragen auffüllen

Forward client subnet (ECS) to the upstream
Client-Subnetz (ECS) an den Upstream weiterleiten

Use transaction ID 0 for eligible DoH requests
Transaktions-ID 0 für geeignete DoH-Anfragen verwenden

Stale answer window (1–259200 s)
Zeitfenster für abgelaufene Antworten (1–259200 s)

Blocklist files (one per line)
Sperrlistendateien (eine pro Zeile)

Allowlist files (one per line)
Zulassungslistendateien (eine pro Zeile)

Block response (refused / nxdomain / nodata / null)
Sperrantwort (refused / nxdomain / nodata / null)

File check interval (ms; 0 disables)
Intervall der Dateiprüfung (ms; 0 deaktiviert)

Enable DNS cache
DNS-Cache aktivieren

Answer from expired cache entries when upstreams fail
Aus abgelaufenen Cache-Einträgen antworten, wenn die Upstreams ausfallen

Enable domain filtering
Domainfilter aktivieren

Upstream connections (1–16)
Upstream-Verbindungen (1–16)

TCP connections per source (1–128)
TCP-Verbindungen pro Quelle (1–128)

UDP reply ceiling (512–4096 bytes)
Obergrenze für UDP-Antworten (512–4096 Byte)

Checking policy files with the resolver…
Richtliniendateien werden mit dem Resolver geprüft…

Select {0}
Auswählen: {0}

Select
Auswählen

DNSProxy · Resolver options
DNSProxy · Resolver-Optionen

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
Die Einstellungen gelten für den nächsten von diesem Fenster gestarteten Resolver. Vorhandene Dienste und das DNS der Adapter bleiben unverändert.

Reset changes
Änderungen zurücksetzen

Close
Schließen

Validate and apply
Prüfen und anwenden

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
Gespeicherte Zugangsdaten, Abfrageparameter und Fragmente sind ausgeblendet. Bleibt dieses Feld unverändert, wird die ursprüngliche vollständige URL beibehalten; eine Änderung ersetzt diese URL.

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
Ein numerischer Wert ADDRESS oder ADDRESS/PREFIX pro Zeile (bis zu 64). Ist das Feld gesetzt, gilt Loopback nicht mehr automatisch: Fügen Sie 127.0.0.0/8 und ::1 hinzu, um lokale Clients zu behalten.

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
Nur mit einem Ersatz-Upstream verwendet. Ein größerer Prozentsatz lässt dem Ersatz nach einem langsamen primären Versuch weniger Zeit.

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
Geben Sie bis zu acht numerische IPs ein, durch Kommas getrennt. Ein Wechsel des Anbieter-Hostnamens löscht die bisherige Liste, sofern sie nicht bearbeitet wurde.

One complete file path per line. Spaces are part of the path; Browse appends a file.
Ein vollständiger Dateipfad pro Zeile. Leerzeichen gehören zum Pfad; „Durchsuchen“ hängt eine Datei an.

One numeric IPv4 or IPv6 address per line; commas are also accepted.
Eine numerische IPv4- oder IPv6-Adresse pro Zeile; Kommas werden ebenfalls akzeptiert.

Browse…
Durchsuchen…
"""
