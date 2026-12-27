// DNSProxy native Mac app: Italian.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let italian = #"""
Other devices may reach your resolver. No client network restrictions are configured.
Altri dispositivi possono raggiungere il tuo resolver. Non è configurata alcuna restrizione sulle reti dei client.

Other devices on the allowed networks may reach your resolver.
Altri dispositivi sulle reti consentite possono raggiungere il tuo resolver.

Forwarding ECS can disclose client subnet information to the provider.
L’inoltro di ECS può rivelare al provider informazioni sulla sottorete del client.

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
Le richieste parallele ritardate possono inviare una query lenta a entrambi i provider prima che il primo tentativo fallisca.

Failover can send the same DNS query to both providers.
Il failover può inviare la stessa query DNS a entrambi i provider.

{0} must be between {1} and {2}.
Il valore di «{0}» deve essere compreso tra {1} e {2}.

Choose a readable file for each list and CA bundle.
Scegli un file leggibile per ogni lista e per il bundle CA.

Choose at least one blocklist and at most 64 list files in total.
Scegli almeno una lista di blocco e al massimo 64 file di lista in totale.

Choose a block response.
Scegli una risposta di blocco.

File check interval
Intervallo di controllo dei file

File checks need 0 or at least 100 ms.
Il controllo dei file richiede 0 o almeno 100 ms.

Use up to eight numeric bootstrap addresses.
Usa fino a otto indirizzi di bootstrap numerici.

Check both HTTPS URLs.
Controlla entrambi gli URL HTTPS.

Choose a different host or port for the backup resolver.
Scegli un host o una porta diversi per il resolver di riserva.

Primary deadline share
Quota di tempo del provider principale

The client network list is too long.
L’elenco delle reti dei client è troppo lungo.

Use up to 64 client addresses or networks.
Usa fino a 64 indirizzi o reti dei client.

Use numeric client addresses or networks such as 127.0.0.0/8.
Usa indirizzi o reti dei client numerici, ad esempio 127.0.0.0/8.

Check the client network prefix.
Controlla il prefisso della rete dei client.

Network prefix
Prefisso di rete

Choose one to eight numeric DNS listener addresses.
Scegli da uno a otto indirizzi di ascolto DNS numerici.

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
Usa indirizzi di ascolto IPv4 o IPv6 numerici, univoci e senza identificatore di zona.

Use a DNS port from 1024 to 65535.
Usa una porta DNS compresa tra 1024 e 65535.

Choose a separate metrics port from 1024 to 65535.
Scegli una porta delle metriche distinta, compresa tra 1024 e 65535.

Cache entries
Voci della cache

Enable the cache to serve stale answers.
Attiva la cache per servire risposte scadute.

Stale window in seconds
Finestra delle risposte scadute in secondi

The HTTPS connection deadline must fit within the total deadline.
La scadenza della connessione HTTPS deve rientrare nella scadenza totale.

Parallel request delay
Ritardo della richiesta parallela

Parallel requests require a backup and a delay below the total HTTPS deadline.
Le richieste parallele richiedono un provider di riserva e un ritardo inferiore alla scadenza HTTPS totale.

Resolver settings
Impostazioni del resolver

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
Le modifiche si applicano al prossimo avvio del resolver incluso. Il DNS di sistema e i servizi in esecuzione restano invariati.

Settings section
Sezione delle impostazioni

Listeners
Listener

Upstreams
Upstream

Cache & filtering
Cache e filtri

Limits
Limiti

Review network and privacy changes
Rivedi le modifiche a rete e privacy

Cancel
Annulla

Apply settings
Applica impostazioni

DNS listeners
Listener DNS

Listen addresses
Indirizzi di ascolto

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
Inserisci fino a otto indirizzi IPv4 o IPv6, separati da virgole o a capo. Usa 127.0.0.1 o ::1 solo per questo Mac.

DNS port
Porta DNS

Enable loopback metrics
Attiva le metriche su loopback

Metrics port
Porta delle metriche

Monitoring uses 127.0.0.1 and needs a separate port.
Il monitoraggio usa 127.0.0.1 e richiede una porta distinta.

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
Il resolver può funzionare senza metriche. I grafici delle query e i totali del traffico non saranno disponibili.

Client access
Accesso dei client

Allowed networks
Reti consentite

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
Un elenco vuoto accetta ogni client raggiungibile. Inserisci fino a 64 indirizzi o reti CIDR. Includi esplicitamente 127.0.0.0/8 e ::1 se i client locali devono accedere.

Primary DNS over HTTPS
DNS su HTTPS principale

Primary HTTPS URL
URL HTTPS principale

Primary bootstrap IPs
IP di bootstrap principali

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
Usa fino a otto IP di bootstrap separati da virgole per ogni nome host. Cambiare host ne cancella gli indirizzi. Lascia vuoto questo campo per gli endpoint HTTPS numerici.

Backup provider
Provider di riserva

Enable failover
Attiva il failover

Backup HTTPS URL
URL HTTPS di riserva

Backup bootstrap IPs
IP di bootstrap di riserva

1–99% of the total HTTPS deadline
1–99% della scadenza HTTPS totale

Race a delayed backup request
Avvia in parallelo una richiesta di riserva ritardata

Parallel request delay (ms)
Ritardo della richiesta parallela (ms)

Below the total HTTPS deadline
Inferiore alla scadenza HTTPS totale

Both providers may receive the same query. Choose providers with compatible policies.
Entrambi i provider possono ricevere la stessa query. Scegli provider con policy compatibili.

Transport and privacy
Trasporto e privacy

Prefer HTTP/3 with fallback
Preferisci HTTP/3 con ripiego

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
Non disponibile: la libcurl di sistema di questo Mac non supporta HTTP/3. Le richieste usano HTTP/2.

Startup requires a libcurl build with HTTP/3 support.
L’avvio richiede una versione di libcurl con supporto HTTP/3.

Pad EDNS requests
Aggiungi padding alle richieste EDNS

Use transaction ID 0 for eligible requests
Usa l’ID di transazione 0 per le richieste idonee

Forward EDNS Client Subnet (ECS)
Inoltra la sottorete client EDNS (ECS)

This can reveal a client’s network to upstream providers.
Questo può rivelare la rete di un client ai provider upstream.

Custom CA bundle
Bundle CA personalizzato

Remove
Rimuovi

Choose…
Scegli…

Choose a PEM CA bundle
Scegli un bundle CA in formato PEM

Choose a CA bundle
Scegli un bundle CA

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
Le autorità di certificazione selezionate valgono per entrambi i provider. La verifica del nome host HTTPS resta attiva.

Optional
Facoltativo

Answer cache
Cache delle risposte

Enable cache
Attiva la cache

Serve expired answers if upstreams fail
Servi le risposte scadute se gli upstream falliscono

Stale answer window (s)
Finestra delle risposte scadute (s)

Domain filtering
Filtro dei domini

Enable filtering
Attiva il filtro

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
Seleziona almeno una lista di blocco. Prima di applicare le impostazioni si possono controllare insieme fino a 64 file.

Blocklists
Liste di blocco

Allowlist exceptions
Eccezioni consentite

Block response
Risposta di blocco

File check interval (ms)
Intervallo di controllo dei file (ms)

100–86400000 or 0 to disable
100–86400000 oppure 0 per disattivare

Add files…
Aggiungi file…

Choose at most 64 policy files across both lists.
Scegli al massimo 64 file di policy tra le due liste.

Add files to {0}
Aggiungi file: {0}

Remove {0}
Rimuovi: {0}

Connections, timeouts and reply size
Connessioni, timeout e dimensione delle risposte

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
I limiti per origine valgono per ogni indirizzo IPv4 o per ogni /64 IPv6. La scadenza della connessione deve rientrare nella scadenza HTTPS totale.

Restore default limits
Ripristina i limiti predefiniti

Checking settings…
Controllo delle impostazioni…

Restore all defaults
Ripristina tutti i valori predefiniti

Defaults restored in this editor. Validate and apply to keep them.
Valori predefiniti ripristinati in questo editor. Convalida e applica per mantenerli.

Put every resolver setting back to its built-in value. Nothing changes until you apply.
Riporta ogni impostazione del resolver al valore originale. Non cambia nulla finché non applichi.

Validate and apply
Convalida e applica

Background and startup
Background e avvio

Keep running in the menu bar when the window closes
Continua nella barra dei menu quando la finestra si chiude

Start the resolver when DNSProxy opens
Avvia il resolver all’apertura di DNSProxy

Open DNSProxy at login
Apri DNSProxy al login

Notify me if the resolver stops or fails over
Avvisami se il resolver si ferma o passa al provider di riserva

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
macOS non ha modificato l’elemento di login. Sposta DNSProxy in Applicazioni oppure usa Impostazioni di Sistema › Generali › Elementi login.

Allow notifications for DNSProxy in System Settings › Notifications first.
Consenti prima le notifiche di DNSProxy in Impostazioni di Sistema › Notifiche.

DNS port {0}
Porta DNS {0}

Open DNSProxy
Apri DNSProxy

Stop resolver
Ferma il resolver

Disconnect
Disconnetti

Start resolver
Avvia il resolver

Quit DNSProxy
Esci da DNSProxy

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
HTTP/3 non è disponibile con la libcurl di sistema di questo Mac. Disattiva «Preferisci HTTP/3».

Check the settings before starting.
Controlla le impostazioni prima di avviare.

Stop the session before editing.
Ferma la sessione prima di modificare.

A session is already running.
Una sessione è già in esecuzione.

Check the listener and upstream settings.
Controlla le impostazioni di listener e upstream.

DNSProxy is using the backup provider
DNSProxy sta usando il provider di riserva

The primary DNS provider did not answer in time.
Il provider DNS principale non ha risposto in tempo.

Collect a sample before exporting.
Raccogli un campione prima di esportare.

The DNSProxy resolver stopped
Il resolver di DNSProxy si è fermato

It exited on its own. Open DNSProxy to check ports and settings.
Si è chiuso da solo. Apri DNSProxy per controllare porte e impostazioni.

Use port numbers from 1024 to 65535.
Usa numeri di porta compresi tra 1024 e 65535.

Choose different ports for DNS and metrics.
Scegli porte diverse per DNS e metriche.

Use an HTTPS address without credentials, escapes, a query or a fragment.
Usa un indirizzo HTTPS senza credenziali, sequenze di escape, query o frammento.

Leave the bootstrap field empty for a numeric upstream.
Lascia vuoto il campo di bootstrap per un upstream numerico.

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
Usa fino a otto indirizzi IP numerici separati da virgole oppure lascia vuoto il bootstrap.

Sampling and appearance
Campionamento e aspetto

Refresh every {0} s
Aggiorna ogni {0} s

Timeout {0} s
Timeout {0} s

History · {0} samples
Cronologia · {0} campioni

Show charts
Mostra i grafici

Appearance
Aspetto

System
Sistema

Light
Chiaro

Dark
Scuro

Last good sample
Ultimo campione valido

{0} s ago
{0} s fa

Collection
Raccolta

Interval
Intervallo

Waiting for baseline
In attesa del riferimento

Detected resets
Azzeramenti rilevati

Start a resolver or connect to a local metrics port.
Avvia un resolver o connettiti a una porta delle metriche locale.

Sample health
Stato dei campioni

No fresh interval. A snapshot will identify the last sample as retained.
Nessun intervallo recente. Un’istantanea indicherà l’ultimo campione come conservato.

Next launch · redacted preview
Prossimo avvio · anteprima oscurata

Export monitoring snapshot…
Esporta istantanea di monitoraggio…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
Salva in JSON contatori aggregati, frequenze, valori dei grafici e stato dei campioni. Il registro, il comando e i percorsi restano fuori dal file.

Session log
Registro della sessione

Clear
Cancella

No events yet.
Ancora nessun evento.

Snapshot saved.
Istantanea salvata.

Could not export this snapshot. Check write access and retry.
Impossibile esportare questa istantanea. Controlla i permessi di scrittura e riprova.

The bundled policy validator is unavailable.
Il validatore di policy incluso non è disponibile.

The bundled resolver could not check these files.
Il resolver incluso non ha potuto controllare questi file.

Policy validation timed out after 30 seconds.
La convalida della policy è scaduta dopo 30 secondi.

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
Il resolver ha rifiutato queste liste. Controlla l’accesso ai file e la sintassi dei domini. Le impostazioni sono invariate.

Last exit {0}
Ultimo codice di uscita {0}

Demo mode leaves local processes and services untouched.
La modalità demo non tocca processi e servizi locali.

Resolver instance
Istanza del resolver

Choose a resolver
Scegli un resolver

Launched by this window
Avviato da questa finestra

PID {0} · Unavailable
PID {0} · Non disponibile

Packaged system service
Servizio di sistema installato

Process unavailable. Check permissions or select a running resolver.
Processo non disponibile. Controlla i permessi o seleziona un resolver in esecuzione.

Select a readable resolver to inspect its resources and startup options.
Seleziona un resolver leggibile per esaminarne le risorse e le opzioni di avvio.

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
L’ispezione dei processi è in sola lettura. Le letture del traffico seguono in modo indipendente la porta delle metriche connessa.

Process ID
ID del processo

Uptime
Tempo di attività

CPU · one core
CPU · un core

Peak sampled CPU
Picco di CPU campionato

Resident memory
Memoria residente

Peak sampled memory
Picco di memoria campionato

Threads
Thread

Startup options
Opzioni di avvio

Loopback metrics port
Porta delle metriche su loopback

Off
Disattivata

Other argument values are hidden for privacy.
Gli altri valori degli argomenti sono nascosti per privacy.

Connect to loopback port {0}
Connetti alla porta loopback {0}

Startup arguments unavailable or unrecognized.
Argomenti di avvio non disponibili o non riconosciuti.

View
Vista

Queries
Query

Queries per second
Query al secondo

queries per second
query al secondo

Latency
Latenza

Latency (ms)
Latenza (ms)

milliseconds
millisecondi

Local resolver
Resolver locale

Upstream HTTPS URL
URL HTTPS upstream

HTTPS resolver URL
URL del resolver HTTPS

Enter an HTTPS URL without credentials, query parameters or a fragment.
Inserisci un URL HTTPS senza credenziali, parametri di query o frammento.

Bootstrap IP
IP di bootstrap

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
Usa fino a otto indirizzi IP separati da virgole per un nome host. Lascia vuoto per gli host HTTPS numerici.

Check settings. {0}
Controlla le impostazioni. {0}

Synthetic data only
Solo dati sintetici

Run the bundled resolver with these settings (⌘R)
Esegui il resolver incluso con queste impostazioni (⌘R)

Connect to existing resolver
Connetti a un resolver esistente

Use the metrics port to monitor an existing resolver (⌘K)
Usa la porta delle metriche per monitorare un resolver esistente (⌘K)

Close the demo and launch normally for live monitoring.
Chiudi la demo e avvia normalmente per il monitoraggio reale.

Only the metrics port applies here. Disconnect to edit settings.
Qui vale solo la porta delle metriche. Disconnetti per modificare le impostazioni.

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
Ferma per modificare le impostazioni. Chiudendo questa finestra il resolver resta in esecuzione; usa l’elemento nella barra dei menu o Esci per fermarlo.

Stop to edit settings. Closing this window also stops the resolver it started.
Ferma per modificare le impostazioni. Chiudendo questa finestra si ferma anche il resolver che ha avviato.

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
Avvia inoltra le query idonee al tuo provider HTTPS. Connetti usa solo la porta delle metriche.

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
I totali coprono l’intera vita del resolver. Le voci della cache e le query in corso mostrano l’ultima lettura.

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
Avviare un resolver non modifica il DNS di sistema. Invia query alla sua porta DNS locale per vedere il traffico.

Resolver options…
Opzioni del resolver…

Resume
Riprendi

Pause
Pausa

Sample now
Campiona ora

Resolver activity
Attività del resolver

Monitor status
Stato del monitoraggio

UDP and TCP queries received since this resolver started.
Query UDP e TCP ricevute dall’avvio di questo resolver.

Queries answered from the cache.
Query a cui ha risposto la cache.

Unexpired entries in the cache right now.
Voci non scadute presenti ora nella cache.

DNS over HTTPS requests sent to the upstream provider.
Richieste DNS su HTTPS inviate al provider upstream.

Failed upstream requests, including timeouts.
Richieste upstream non riuscite, timeout compresi.

Queries currently waiting for an upstream reply.
Query in attesa ora di una risposta upstream.

Unavailable
Non disponibile

Latest {0}
Ultimo valore: {0}

Waiting for interval data.
In attesa dei dati dell’intervallo.

Intervals: {0}
Intervalli: {0}

Latest
Ultimo valore

Interval {0}
Intervallo {0}

Idle
Inattivo

Paused
In pausa

Demo
Demo

Ready to start
Pronto all’avvio

Invalid port
Porta non valida

Connecting
Connessione in corso

Invalid settings
Impostazioni non valide

Starting
Avvio in corso

Launched
Avviato

Running
In esecuzione

Connected
Connesso

Disconnected
Disconnesso

Stopping
Arresto in corso

Stopped
Fermato

Exited
Terminato

Start a local resolver or connect to an existing metrics listener.
Avvia un resolver locale o connettiti a un listener delle metriche esistente.

Synthetic data. No listener or DNS requests.
Dati sintetici. Nessun listener e nessuna richiesta DNS.

Options validated for the next local resolver.
Opzioni convalidate per il prossimo resolver locale.

Use a metrics port from 1024 to 65535.
Usa una porta delle metriche compresa tra 1024 e 65535.

Reading aggregate metrics from the local resolver.
Lettura delle metriche aggregate dal resolver locale.

Reinstall the app with its matching resolver.
Reinstalla l’app con il resolver corrispondente.

The resolver could not start. Check the app installation.
Impossibile avviare il resolver. Controlla l’installazione dell’app.

Waiting for the local resolver to open its listeners.
In attesa che il resolver locale apra i listener.

Metrics are disabled. Check process status in the inspector.
Le metriche sono disattivate. Controlla lo stato del processo nell’ispettore.

DNS on {0} · port {1}. System DNS unchanged.
DNS su {0} · porta {1}. DNS di sistema invariato.

Read-only monitoring. Disconnecting leaves the resolver running.
Monitoraggio in sola lettura. Disconnettendo, il resolver resta in esecuzione.

No valid metrics. Try a manual refresh.
Nessuna metrica valida. Prova un aggiornamento manuale.

No valid metrics. Check the local listener and port. Retrying.
Nessuna metrica valida. Controlla il listener locale e la porta. Nuovo tentativo in corso.

Monitoring stopped. The existing resolver was left running.
Monitoraggio fermato. Il resolver esistente è rimasto in esecuzione.

Waiting for the local resolver to exit.
In attesa che il resolver locale termini.

The local resolver did not respond and was forced to quit.
Il resolver locale non ha risposto ed è stato chiuso forzatamente.

The local resolver has stopped.
Il resolver locale si è fermato.

Resolver exit code {0}. Check ports and policy settings.
Codice di uscita del resolver: {0}. Controlla le porte e le impostazioni di policy.

Cache hits
Risposte dalla cache

Upstream
Upstream

Failures
Errori

In flight
In corso

Overview
Panoramica

Monitoring
Monitoraggio

Process
Processo

Diagnostics
Diagnostica

All
Tutte

Client p95
Client p95

Upstream p95
Upstream p95

Upstream connections
Connessioni upstream

TCP connections per source
Connessioni TCP per origine

Requests per source
Richieste per origine

TCP idle timeout (ms)
Timeout di inattività TCP (ms)

TCP read and write deadline (ms)
Scadenza di lettura e scrittura TCP (ms)

HTTPS connection deadline (ms)
Scadenza della connessione HTTPS (ms)

Total HTTPS deadline (ms)
Scadenza HTTPS totale (ms)

UDP reply ceiling (bytes)
Dimensione massima delle risposte UDP (byte)

Checking…
Controllo in corso…

Not loaded
Non caricato

Waiting
In attesa

Scheduled
Pianificato

Loaded
Caricato

Recent interval
Intervallo recente

Estimated latency
Latenza stimata

Client DNS replies
Risposte DNS ai client

Upstream attempts
Tentativi upstream

Upstream endpoints
Endpoint upstream

Mean transfer durations
Durate medie di trasferimento

Cache and filtering
Cache e filtri

Capacity and TCP
Capacità e TCP

Duration
Durata

Resolver uptime
Tempo di attività del resolver

Reset
Azzerato

Live
In tempo reale

Baseline
Riferimento

All queries
Tutte le query

UDP queries
Query UDP

TCP queries
Query TCP

Cache hit rate
Tasso di risposte dalla cache

Upstream failure rate
Tasso di errori upstream

Connection reuse
Riutilizzo delle connessioni

Client p50
Client p50

Client p99
Client p99

Upstream p50
Upstream p50

Upstream p99
Upstream p99

Started
Avviati

Completed
Completati

Successful
Riusciti

Failed
Non riusciti

Timed out
Scaduti

Reused connections
Connessioni riutilizzate

New connections
Nuove connessioni

HTTP/1 replies
Risposte HTTP/1

HTTP/2 replies
Risposte HTTP/2

HTTP/3 replies
Risposte HTTP/3

Primary attempts
Tentativi del principale

Primary replies
Risposte del principale

Primary failures
Errori del principale

Primary race wins
Gare vinte dal principale

Backup attempts
Tentativi della riserva

Backup replies
Risposte della riserva

Backup failures
Errori della riserva

Backup race wins
Gare vinte dalla riserva

Hedges started
Richieste parallele avviate

Hedges suppressed
Richieste parallele evitate

Hedges cancelled
Richieste parallele annullate

Queue
Coda

First byte
Primo byte

Cache misses
Mancate risposte dalla cache

Stale replies
Risposte scadute

Satisfied queries
Query soddisfatte

Blocked queries
Query bloccate

Blocked aliases
Alias bloccati

Coalesced UDP queries
Query UDP accorpate

Deny entries
Voci di blocco

Allow entries
Voci consentite

Policy generation
Generazione della policy

Policy age
Età della policy

Policy memory
Memoria della policy

Successful reloads
Ricaricamenti riusciti

Failed reloads
Ricaricamenti non riusciti

Active attempts
Tentativi attivi

TCP clients
Client TCP

Overload rejections
Rifiuti per sovraccarico

Rejected by source limit
Rifiutate dal limite per origine

Rejected by capacity
Rifiutate per capacità

TCP accepted
TCP accettate

TCP closed
TCP chiuse

Idle timeouts
Timeout di inattività

I/O timeouts
Timeout di I/O

Invalid queries
Query non valide

Invalid replies
Risposte non valide

Truncated replies
Risposte troncate
"""#
}
