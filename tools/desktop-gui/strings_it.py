"""DNSProxy desktop monitor: Italian.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
Sistema

Light
Chiaro

Dark
Scuro

DISCONNECTED
DISCONNESSO

STALE
NON AGGIORNATO

PAUSED
IN PAUSA

CONNECTING
CONNESSIONE

DEMO
DEMO

LIVE
IN DIRETTA

Connecting…
Connessione in corso…

Pause automatic sampling; Refresh now still takes one sample
Sospendi il campionamento automatico; «Aggiorna ora» preleva comunque un campione

Start a separate resolver owned by this window
Avvia un resolver separato che appartiene a questa finestra

Detecting local DNSProxy
Rilevamento del DNSProxy locale

Automatic, or 9090
Automatica, oppure 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
Legge solo 127.0.0.1:PORT/metrics. Attiva esplicitamente le metriche su loopback in un servizio esistente, oppure usa «Avvia il resolver».

Recent interval · client replies and upstream attempts
Intervallo recente · risposte ai client e tentativi upstream

Query activity
Attività delle query

Waiting for the first sample
In attesa del primo campione

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
Frequenze di query osservate rispetto al tempo trascorso. Le interruzioni separano i campionamenti in pausa o non riusciti; non vengono inseriti punti sintetici.

Waiting for activity history
In attesa della cronologia dell’attività

Estimated p95 · recent sampling window
p95 stimato · finestra di campionamento recente

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
Stime p95 da classi di istogramma limitate sulla finestra di campionamento recente. Dati mancanti e pause creano interruzioni; non sono tracce di singole richieste.

Waiting for timing samples
In attesa dei campioni di durata

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
Questo monitor legge lo stato nativo disponibile di processi e servizi e il listener /metrics esistente su loopback. Non modifica un servizio monitorato né il DNS di sistema. La scheda «Avvia il resolver» può avviare un processo separato come utente normale.

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
L’attività delle query in arrivo è dedotta dalle variazioni dei contatori tra un campione e l’altro. Non è una cattura di pacchetti: indirizzi dei client, nomi e contenuti delle query non vengono né raccolti né mostrati.

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
La preferenza sulla versione HTTP è un’impostazione di avvio. I contatori reali delle risposte HTTP/1, HTTP/2 e HTTP/3 mostrano che cosa ha usato libcurl; preferire HTTP/3 non dimostra che HTTP/3 sia stato negoziato.

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
Il tempo upstream medio è la media, sull’intera vita, dei tentativi completati, compresi quelli non riusciti. Le query soddisfatte contano le risposte NOERROR o NXDOMAIN complete scritte sui socket dei client; sono escluse le risposte troncate, gli altri errori DNS e i blocchi della policy locale. Tentativi, query dei client, query accorpate e risposte dalla cache hanno denominatori diversi.

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
I byte di traffico e la velocità delle interfacce di sistema non sono esposti dal demone. Non vengono stimati dal numero di query. Una metrica non disponibile è mostrata con un trattino, non con uno zero.

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
La pausa passa al campionamento su richiesta con «Aggiorna ora». Anche l’interrogazione automatica si ferma quando la finestra non è visualizzata. Chiudere l’interfaccia ferma il resolver che ha avviato; demoni e servizi esterni continuano a funzionare.

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
Usa il selettore di istanza quando sono in esecuzione più resolver. Lo stato del servizio è letto in modo indipendente dal gestore dei servizi della piattaforma e non modifica mai il demone. Se i metadati del processo sono riservati, --metrics-port PORT offre un monitoraggio del solo traffico senza privilegi di root né impostazioni di avvio dedotte.

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
I percentili sono stime interpolate da classi di istogramma limitate sui campioni recenti. I tempi lato client includono risposte UDP/TCP complete, risposte dalla cache, blocchi della policy ed errori DNS. I tempi dei tentativi includono gli insuccessi completati ma escludono le gare perse annullate. Non viene raccolto alcun registro delle query. Un trattino indica campioni insufficienti o un demone più vecchio senza istogrammi; «oltre l’intervallo» indica l’ultima classe non limitata.

Sampling every {0} s · Read only
Campionamento ogni {0} s · Sola lettura

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
I valori dell’intervallo recente usano le variazioni tra campioni riusciti consecutivi. I rapporti a riposo e le metriche non supportate appaiono come un trattino. I valori di capacità e di policy descrivono l’ultimo campione; i totali della panoramica descrivono la vita del demone.

Export DNSProxy monitoring snapshot
Esporta istantanea di monitoraggio di DNSProxy

Save
Salva

Cancel
Annulla

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
«Sistema» segue la preferenza di tema di GTK. Su Windows e macOS GTK potrebbe non leggere l’impostazione del sistema operativo; in quel caso scegli Chiaro o Scuro. La scelta è salvata per questo account utente.

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
Un timeout mantiene le ultime statistiche e le segna come non aggiornate. I picchi campionati appartengono al resolver selezionato in questa sessione dell’interfaccia; i massimi esatti di latenza appartengono alla vita del demone. Cambiare l’intervallo di aggiornamento cambia la media delle frequenze e i picchi campionati.

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
Avvia un resolver separato come utente del desktop. Ferma e chiudi riguardano solo il resolver avviato da questa finestra. I servizi esistenti e il DNS di sistema restano invariati.

Preview a validated command; URL credentials and query values are hidden
Anteprima di un comando convalidato; le credenziali degli URL e i valori delle query sono nascosti

Options validated · Start launches a new GUI-owned resolver
Opzioni convalidate · «Avvia» lancia un nuovo resolver dell’interfaccia

Resolver diagnostics
Diagnostica del resolver

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
Output recente di un resolver avviato da questa finestra. Il registro è limitato; le credenziali degli URL e i valori delle query sono nascosti. I registri dei servizi esterni mantengono i permessi del sistema operativo.

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
Salva in JSON le metriche aggregate e le letture delle risorse. URL, argomenti di avvio, percorsi dei file e registri del resolver sono esclusi.

Aggregate metrics only
Solo metriche aggregate

No GUI-owned resolver has been started
Nessun resolver dell’interfaccia è stato avviato

Starting the selected resolver…
Avvio del resolver selezionato…

Started PID {0} · waiting for readiness
PID {0} avviato · in attesa che sia pronto

Stopping the GUI-owned resolver…
Arresto del resolver dell’interfaccia…

Disconnected · last values retained
Disconnesso · ultimi valori mantenuti

Connect to a loopback metrics port to resume monitoring
Connettiti a una porta delle metriche su loopback per riprendere il monitoraggio

Reading the selected instance
Lettura dell’istanza selezionata

PID {0} · DNS port {1} · metrics {2}
PID {0} · porta DNS {1} · metriche {2}

On demand
Su richiesta

Every {0} s
Ogni {0} s

{0} · Last good traffic sample {1} s ago
{0} · Ultimo campione di traffico valido {1} s fa

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
Impostazioni di avvio in sola lettura. Le opzioni omesse usano i valori predefiniti attuali del codice C; non sono misure del trasporto negoziato né dello stato dinamico della policy.

DNSProxy · Desktop monitor
DNSProxy · Monitor desktop

Pause
Pausa

Refresh now
Aggiorna ora

Resolver options…
Opzioni del resolver…

Start resolver
Avvia il resolver

Stop launched resolver
Ferma il resolver avviato

Demo mode · resolver launch is disabled
Modalità demo · l’avvio del resolver è disattivato

Ready · options apply to the next GUI-owned resolver
Pronto · le opzioni valgono per il prossimo resolver dell’interfaccia

Monitoring connection
Connessione di monitoraggio

Resolver instance
Istanza del resolver

Automatic selection
Selezione automatica

Reconnect
Riconnetti

Local metrics port
Porta delle metriche locale

Connect
Connetti

Disconnect
Disconnetti

DEMO · All values are synthetic. No DNS requests or listeners are created.
DEMO · Tutti i valori sono sintetici. Non vengono create richieste DNS né listener.

All queries
Tutte le query

QUERIES / SECOND
QUERY / SECONDO

Latency history
Cronologia della latenza

Client reply p95
Risposta al client p95

Upstream attempt p95
Tentativo upstream p95

MILLISECONDS
MILLISECONDI

Estimated latency · last 60 sampling intervals
Latenza stimata · ultimi 60 intervalli di campionamento

DNS traffic
Traffico DNS

Cache and filtering
Cache e filtri

DoH upstream
Upstream DoH

Daemon load
Carico del demone

Overview
Panoramica

Waiting for a readable DNSProxy process…
In attesa di un processo DNSProxy leggibile…

Startup options
Opzioni di avvio

How to read this
Come leggere questi dati

Saved for this user account.
Salvato per questo account utente.

Could not save this choice; it applies to this session only.
Impossibile salvare questa scelta; vale solo per questa sessione.

Sample health
Stato dei campioni

Completed upstream attempts · recent interval
Tentativi upstream completati · intervallo recente

Client DNS replies · recent interval
Risposte DNS ai client · intervallo recente

Endpoints and transfer phases · recent interval
Endpoint e fasi di trasferimento · intervallo recente

Cache and policy
Cache e policy

Capacity and TCP
Capacità e TCP

Monitoring
Monitoraggio

Collect a successful metrics sample before exporting
Raccogli un campione di metriche riuscito prima di esportare

Monitor preferences · apply immediately
Preferenze del monitor · applicate subito

Appearance
Aspetto

Automatic refresh
Aggiornamento automatico

Show activity chart
Mostra il grafico dell’attività

Preferences
Preferenze

Preview command
Anteprima del comando

Launch resolver
Avvia il resolver

Stop this window's resolver before changing its startup options.
Ferma il resolver di questa finestra prima di cambiarne le opzioni di avvio.

cache
cache

filtering
filtro

EDNS padding
padding EDNS

HTTP/3 preference
preferenza HTTP/3

backup upstream
upstream di riserva

Stop the GUI-owned resolver before applying startup options
Ferma il resolver dell’interfaccia prima di applicare le opzioni di avvio

Validated invocation · URL credentials and query values are hidden
Invocazione convalidata · le credenziali degli URL e i valori delle query sono nascosti

Export monitoring snapshot…
Esporta istantanea di monitoraggio…

Diagnostics
Diagnostica

GUI-owned PID {0} · recent output retained
PID {0} dell’interfaccia · output recente mantenuto

Resolver exited with status {0}
Il resolver è terminato con stato {0}

{0}; see Diagnostics
{0}; vedi Diagnostica

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
Scegli una porta delle metriche da 1 a 65535, oppure lascia vuoto per la selezione automatica

Resume
Riprendi

Traffic only · port {0}
Solo traffico · porta {0}

Selected PID {0} · unavailable
PID {0} selezionato · non disponibile

No fresh data · last values retained
Nessun dato recente · ultimi valori mantenuti

Disconnected · statistics held
Disconnesso · statistiche bloccate

Waiting for metrics
In attesa delle metriche

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}. Attiva esplicitamente le metriche su loopback nel servizio, oppure avvia un resolver separato da «Avvia il resolver».

No fresh metrics · last interval retained
Nessuna metrica recente · ultimo intervallo mantenuto

Running PID {0} · metrics responding
PID {0} in esecuzione · le metriche rispondono

DEMO · Receiving metrics
DEMO · Ricezione delle metriche

Receiving metrics
Ricezione delle metriche

Traffic unavailable — last history retained
Traffico non disponibile — ultima cronologia mantenuta

p95 estimates from histogram deltas · pauses and missing timings create gaps
Stime p95 dalle variazioni degli istogrammi · pause e durate mancanti creano interruzioni

Invocation values
Valori di invocazione

Disabled / unset
Disattivato / non impostato

{0} samples · {1} s recorded · scale 0–{2} queries/s
{0} campioni · {1} s registrati · scala 0–{2} query/s

Monitor
Monitor

GUI-owned resolver
Resolver dell’interfaccia

Queries / second
Query / secondo

Peak sampled QPS
Picco di QPS campionato

Satisfied queries
Query soddisfatte

Mean upstream time
Tempo upstream medio

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
Tentativi upstream non riusciti

Cache hit ratio
Rapporto di risposte dalla cache

Reused upstream attempts
Tentativi upstream riutilizzati

Collecting baseline
Raccolta del riferimento

Live interval
Intervallo in diretta

Resolver counters reset · new baseline
Contatori del resolver azzerati · nuovo riferimento

No fresh metrics · interval unavailable
Nessuna metrica recente · intervallo non disponibile

Refresh interval (seconds)
Intervallo di aggiornamento (secondi)

Metrics socket timeout (seconds)
Timeout del socket delle metriche (secondi)

Chart samples
Campioni del grafico

No optional features selected
Nessuna funzione opzionale selezionata

Could not start resolver: {0}
Impossibile avviare il resolver: {0}

Resolver launch failed: {0}
Avvio del resolver non riuscito: {0}

Traffic unavailable
Traffico non disponibile

No fresh data · chart and statistics held
Nessun dato recente · grafico e statistiche bloccati

Waiting for the first traffic sample
In attesa del primo campione di traffico

Running PID {0} · traffic metrics unavailable
PID {0} in esecuzione · metriche di traffico non disponibili

DNSProxy PID {0}
DNSProxy PID {0}

Process settings unavailable
Impostazioni del processo non disponibili

Collecting baseline…
Raccolta del riferimento…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
Opzioni di avvio non disponibili per questo processo. Il monitoraggio del traffico funziona comunque tramite le metriche su loopback.

Unrecognised arguments present: defaults may differ in this daemon version.
Sono presenti argomenti non riconosciuti: i valori predefiniti possono differire in questa versione del demone.

Client reply p50 / p95 / p99
Risposta al client p50 / p95 / p99

Completed attempt p50 / p95 / p99
Tentativo completato p50 / p95 / p99

UDP queries
Query UDP

TCP queries
Query TCP

In flight
In corso

TCP clients
Client TCP

Coalesced UDP queries
Query UDP accorpate

Invalid queries / responses
Query / risposte non valide

Overload rejections
Rifiuti per sovraccarico

Truncated UDP replies
Risposte UDP troncate

Peak sampled in flight
Picco campionato in corso

Max client reply · daemon lifetime
Risposta al client massima · vita del demone

Cache hits / misses
Risposte / mancate risposte dalla cache

Blocked queries / aliases
Query / alias bloccati

Deny / allow entries
Voci di blocco / consentite

Blocklist reload failures
Ricaricamenti delle liste di blocco non riusciti

Attempts
Tentativi

Successful / failed attempts
Tentativi riusciti / non riusciti

Timeouts
Timeout

Max attempt · daemon lifetime
Tentativo massimo · vita del demone

Failed completed attempts
Tentativi completati non riusciti

Reused attempts / completed attempts
Tentativi riutilizzati / tentativi completati

HTTP/1 · HTTP/2 · HTTP/3 replies
Risposte HTTP/1 · HTTP/2 · HTTP/3

Reused requests / new connections
Richieste riutilizzate / nuove connessioni

Primary / backup attempts
Tentativi del principale / della riserva

Parallel backups / backup wins
Riserve parallele / gare vinte dalla riserva

CPU (% of one core)
CPU (% di un core)

Peak sampled CPU
Picco di CPU campionato

Resident memory
Memoria residente

Peak sampled memory
Picco di memoria campionato

Missed traffic samples · session
Campioni di traffico persi · sessione

Process uptime
Tempo di attività del processo

Process ID
ID del processo

Packaged system service
Servizio di sistema installato

Daemon / libcurl version
Versione del demone / di libcurl

Built HTTP/2 · HTTP/3 support
Supporto HTTP/2 · HTTP/3 compilato

Interval status
Stato dell’intervallo

Observed interval
Intervallo osservato

Last good sample age
Età dell’ultimo campione valido

Collection duration
Durata della raccolta

Detected resets · session
Azzeramenti rilevati · sessione

Completed attempts
Tentativi completati

Successful attempts
Tentativi riusciti

Failed attempts
Tentativi non riusciti

Timeouts / completed attempts
Timeout / tentativi completati

Reused / completed attempts
Riutilizzati / tentativi completati

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / Altro

Primary attempts / replies / failures
Tentativi / risposte / errori del principale

Backup attempts / replies / failures
Tentativi / risposte / errori della riserva

Primary / backup race wins
Gare vinte dal principale / dalla riserva

Hedges started / suppressed / cancelled
Richieste parallele avviate / evitate / annullate

Mean queue time
Tempo medio in coda

Mean TLS time
Tempo TLS medio

Mean time to first byte
Tempo medio al primo byte

Cache hits / misses · interval
Risposte / mancate risposte dalla cache · intervallo

Cache hit ratio · interval
Rapporto di risposte dalla cache · intervallo

Live cache slots / capacity
Voci di cache attive / capacità

Blocked queries / aliases · interval
Query / alias bloccati · intervallo

Coalesced UDP queries · interval
Query UDP accorpate · intervallo

Policy generation
Generazione della policy

Policy age
Età della policy

Policy memory
Memoria della policy

Reload successes / failures · interval
Ricaricamenti riusciti / non riusciti · intervallo

Active attempts / shared slots
Tentativi attivi / slot condivisi

TCP clients / capacity
Client TCP / capacità

Overload rejections · interval
Rifiuti per sovraccarico · intervallo

TCP source / capacity rejections
Rifiuti TCP per origine / per capacità

TCP idle / I/O timeouts
Timeout TCP di inattività / di I/O

Resolver uptime from metrics
Tempo di attività del resolver dalle metriche

Monitoring snapshot exported
Istantanea di monitoraggio esportata

Export failed: {0}
Esportazione non riuscita: {0}

Monitor collection failed: {0}
Raccolta del monitor non riuscita: {0}

● {0} incoming queries since last sample
● {0} query in arrivo dall’ultimo campione

○ Idle · no incoming queries since last sample
○ Inattivo · nessuna query in arrivo dall’ultimo campione

On
Attivo

Off
Disattivata

Explicit
Esplicito

Default
Predefinito

Choose a local file for the monitoring report
Scegli un file locale per il rapporto di monitoraggio

DNS {0} · port {1}
DNS {0} · porta {1}

metrics {0}
metriche {0}

metrics disabled
metriche disattivate

Leave the bootstrap IP empty for a numeric HTTPS endpoint
Lascia vuoto l’IP di bootstrap per un endpoint HTTPS numerico

Use 1..8 comma-separated unscoped numeric bootstrap IPs
Usa 1..8 IP di bootstrap numerici senza identificatore di zona, separati da virgole

DNS port for a user process
Porta DNS per un processo utente

Choose the native resolver EXE, not a Windows command script
Scegli l’EXE nativo del resolver, non uno script di comandi di Windows

Choose the dnsp-modern executable
Scegli l’eseguibile dnsp-modern

Choose 1..8 numeric listen addresses, one per line or separated by commas
Scegli 1..8 indirizzi di ascolto numerici, uno per riga o separati da virgole

Metrics port
Porta delle metriche

Primary deadline share
Quota di tempo del provider principale

Upstream connection limit
Limite di connessioni upstream

TCP connections per source
Connessioni TCP per origine

Request slots per source
Slot di richiesta per origine

TCP idle timeout (ms)
Timeout di inattività TCP (ms)

TCP read/write deadline (ms)
Scadenza di lettura/scrittura TCP (ms)

DoH connection deadline (ms)
Scadenza della connessione DoH (ms)

DoH total deadline (ms)
Scadenza totale DoH (ms)

UDP reply ceiling (bytes)
Dimensione massima delle risposte UDP (byte)

DoH connection deadline must not exceed the total deadline
La scadenza della connessione DoH non deve superare la scadenza totale

Hedge delay
Ritardo della richiesta parallela

Choose at most 64 client networks
Scegli al massimo 64 reti dei client

Blocklist reload interval (ms)
Intervallo di ricaricamento delle liste di blocco (ms)

{0} must be {1}..{2}
{0} deve essere nell’intervallo {1}..{2}

Upstreams must be HTTPS URLs without whitespace or fragments
Gli upstream devono essere URL HTTPS senza spazi né frammenti

DNS and metrics ports must differ
Le porte DNS e delle metriche devono essere diverse

Cache entries
Voci della cache

Serving stale answers requires the answer cache
Servire risposte scadute richiede la cache delle risposte

Stale answer window (s)
Finestra delle risposte scadute (s)

Choose a different host or port for the backup upstream
Scegli un host o una porta diversi per l’upstream di riserva

Delayed parallel requests require a backup upstream
Le richieste parallele ritardate richiedono un upstream di riserva

Hedge delay must be below the DoH total deadline
Il ritardo della richiesta parallela deve essere inferiore alla scadenza totale DoH

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
Le reti dei client sono valori numerici ADDRESS o ADDRESS/PREFIX

Choose an existing file for --blocklist
Scegli un file esistente per --blocklist

Blocklists and allowlists may use at most 64 files in total
Le liste di blocco e di eccezioni possono usare al massimo 64 file in totale

Block response must be refused, nxdomain, nodata or null
La risposta di blocco deve essere refused, nxdomain, nodata o null

Blocklist reload interval must be 0 or 100..86400000 ms
L’intervallo di ricaricamento delle liste di blocco deve essere 0 o 100..86400000 ms

Choose an existing file for --ca-file
Scegli un file esistente per --ca-file

Policy validation timed out after 30 seconds
La convalida della policy è scaduta dopo 30 secondi

Policy validation exited with status {0}
La convalida della policy è terminata con stato {0}

Choose an existing file for {0}
Scegli un file esistente per {0}

UDP and TCP listeners
Listener UDP e TCP

Metrics listener
Listener delle metriche

In-memory DNS cache
Cache DNS in memoria

Serve stale answers
Servi risposte scadute

EDNS request padding
Padding delle richieste EDNS

DoH transaction ID normalization
Normalizzazione dell’ID di transazione DoH

Forward client subnet (ECS)
Inoltra la sottorete client (ECS)

Client allow-list
Lista di client consentiti

Backup upstream
Upstream di riserva

Delayed parallel upstream
Upstream parallelo ritardato

Primary bootstrap address
Indirizzo di bootstrap principale

Backup bootstrap address
Indirizzo di bootstrap di riserva

Prefer HTTP/3 (with fallback)
Preferisci HTTP/3 (con ripiego)

Custom CA bundle
Bundle CA personalizzato

Domain blocklists
Liste di blocco dei domini

Allowlist exceptions
Eccezioni consentite

Periodic blocklist checks
Controlli periodici delle liste di blocco

Multiple DNSProxy processes found; select one with --pid PID
Trovati più processi DNSProxy; selezionane uno con --pid PID

Service not installed
Servizio non installato

Endpoint does not expose DNSProxy query counters
L’endpoint non espone i contatori di query di DNSProxy

Metrics port must be 1..65535
La porta delle metriche deve essere nell’intervallo 1..65535

Unexpected metrics content type
Tipo di contenuto delle metriche inatteso

Multiple DNSProxy instances found. Choose one in the instance selector.
Trovate più istanze di DNSProxy. Scegline una nel selettore di istanza.

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
Metriche disattivate. Avvia dnsp-modern con -m PORT per il traffico in diretta.

DNSProxy restarted during the sample; refresh to reconnect
DNSProxy si è riavviato durante il campione; aggiorna per riconnetterti

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
Impossibile verificare la porta delle metriche di questo PID; ometti --pid per il monitoraggio del solo traffico

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
Il processo selezionato non usa quella porta delle metriche; ometti --pid per il monitoraggio del solo traffico

No DNSProxy process found. Start dnsp-modern, then refresh.
Nessun processo DNSProxy trovato. Avvia dnsp-modern, poi aggiorna.

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
Le impostazioni del processo non sono disponibili. Inserisci la sua porta delle metriche su loopback per monitorare il traffico.

Selected PID was reused; reopen with the new PID
Il PID selezionato è stato riutilizzato; riapri con il nuovo PID

Local listeners
Listener locali

Client access
Accesso dei client

DoH upstreams
Upstream DoH

Connection limits and deadlines
Limiti di connessione e scadenze

Resolver executable
Eseguibile del resolver

Listen addresses (up to 8)
Indirizzi di ascolto (fino a 8)

DNS port
Porta DNS

Enable loopback traffic metrics
Attiva le metriche di traffico su loopback

Allowed client networks (empty serves every source)
Reti dei client consentite (vuoto: viene servita ogni origine)

Request slots per source (1–128)
Slot di richiesta per origine (1–128)

Primary HTTPS URL
URL HTTPS principale

Primary bootstrap IPs
IP di bootstrap principali

Backup HTTPS URL
URL HTTPS di riserva

Backup bootstrap IPs
IP di bootstrap di riserva

Primary deadline share (1–99%)
Quota di tempo del principale (1–99%)

Parallel request delay (ms)
Ritardo della richiesta parallela (ms)

Enable backup upstream
Attiva l’upstream di riserva

Delay and race backup requests
Ritarda e avvia in parallelo le richieste di riserva

Prefer HTTP/3 with fallback
Preferisci HTTP/3 con ripiego

Pad EDNS requests
Aggiungi padding alle richieste EDNS

Forward client subnet (ECS) to the upstream
Inoltra la sottorete client (ECS) all’upstream

Use transaction ID 0 for eligible DoH requests
Usa l’ID di transazione 0 per le richieste DoH idonee

Stale answer window (1–259200 s)
Finestra delle risposte scadute (1–259200 s)

Blocklist files (one per line)
File delle liste di blocco (uno per riga)

Allowlist files (one per line)
File delle liste di eccezioni (uno per riga)

Block response (refused / nxdomain / nodata / null)
Risposta di blocco (refused / nxdomain / nodata / null)

File check interval (ms; 0 disables)
Intervallo di controllo dei file (ms; 0 disattiva)

Enable DNS cache
Attiva la cache DNS

Answer from expired cache entries when upstreams fail
Rispondi dalle voci di cache scadute quando gli upstream falliscono

Enable domain filtering
Attiva il filtro dei domini

Upstream connections (1–16)
Connessioni upstream (1–16)

TCP connections per source (1–128)
Connessioni TCP per origine (1–128)

UDP reply ceiling (512–4096 bytes)
Dimensione massima delle risposte UDP (512–4096 byte)

Checking policy files with the resolver…
Controllo dei file di policy con il resolver…

Select {0}
Seleziona: {0}

Select
Seleziona

DNSProxy · Resolver options
DNSProxy · Opzioni del resolver

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
Le impostazioni valgono per il prossimo resolver avviato da questa finestra. I servizi esistenti e il DNS degli adattatori restano invariati.

Reset changes
Annulla le modifiche

Close
Chiudi

Validate and apply
Convalida e applica

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
Le credenziali salvate, i parametri di query e i frammenti sono nascosti. Lasciare invariato questo campo mantiene l’URL completo originale; modificarlo sostituisce quell’URL.

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
Un valore numerico ADDRESS o ADDRESS/PREFIX per riga (fino a 64). Se impostato, il loopback non è più implicito: aggiungi 127.0.0.0/8 e ::1 per mantenere i client locali.

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
Usato solo con un upstream di riserva. Una percentuale più alta lascia meno tempo alla riserva dopo un tentativo lento del principale.

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
Inserisci fino a otto IP numerici separati da virgole. Cambiare il nome host del provider cancella l’elenco precedente, a meno che non sia stato modificato.

One complete file path per line. Spaces are part of the path; Browse appends a file.
Un percorso di file completo per riga. Gli spazi fanno parte del percorso; «Sfoglia» aggiunge un file.

One numeric IPv4 or IPv6 address per line; commas are also accepted.
Un indirizzo IPv4 o IPv6 numerico per riga; sono accettate anche le virgole.

Browse…
Sfoglia…
"""
