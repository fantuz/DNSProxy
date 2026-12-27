"""DNSProxy desktop monitor: French.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
Système

Light
Clair

Dark
Sombre

DISCONNECTED
DÉCONNECTÉ

STALE
PÉRIMÉ

PAUSED
EN PAUSE

CONNECTING
CONNEXION

DEMO
DÉMO

LIVE
EN DIRECT

Connecting…
Connexion…

Pause automatic sampling; Refresh now still takes one sample
Suspendre l’échantillonnage automatique ; « Actualiser » prend toujours un échantillon

Start a separate resolver owned by this window
Démarrer un résolveur distinct appartenant à cette fenêtre

Detecting local DNSProxy
Détection du DNSProxy local

Automatic, or 9090
Automatique, ou 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
Lit uniquement 127.0.0.1:PORT/metrics. Activez explicitement les métriques en boucle locale sur un service existant, ou utilisez « Démarrer le résolveur ».

Recent interval · client replies and upstream attempts
Intervalle récent · réponses aux clients et tentatives amont

Query activity
Activité des requêtes

Waiting for the first sample
En attente du premier échantillon

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
Débits de requêtes observés en fonction du temps écoulé. Les interruptions séparent les périodes de pause ou d’échec ; aucun point synthétique n’est ajouté.

Waiting for activity history
En attente de l’historique d’activité

Estimated p95 · recent sampling window
p95 estimé · fenêtre d’échantillonnage récente

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
Estimations p95 à partir de classes d’histogramme bornées sur la fenêtre d’échantillonnage récente. Les données manquantes et les pauses créent des interruptions ; ce ne sont pas des traces de requêtes individuelles.

Waiting for timing samples
En attente d’échantillons de durée

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
Ce moniteur lit l’état natif disponible des processus et services ainsi que l’écoute /metrics existante en boucle locale. Il ne modifie ni un service surveillé ni le DNS du système. L’onglet « Lancer le résolveur » peut démarrer un processus distinct d’utilisateur ordinaire.

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
L’activité des requêtes entrantes est déduite des variations de compteurs entre les échantillons. Ce n’est pas une capture de paquets : les adresses des clients, les noms et le contenu des requêtes ne sont ni collectés ni affichés.

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
La préférence de version HTTP est un réglage de démarrage. Les compteurs réels de réponses HTTP/1, HTTP/2 et HTTP/3 montrent ce que libcurl a utilisé ; préférer HTTP/3 ne prouve pas que HTTP/3 a été négocié.

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
Le temps amont moyen est la moyenne, sur la durée de vie, des tentatives terminées, échecs compris. Les requêtes satisfaites comptent les réponses NOERROR ou NXDOMAIN complètes écrites sur les sockets des clients ; les réponses tronquées, les autres erreurs DNS et les blocages de politique locale sont exclus. Les tentatives, les requêtes des clients, les requêtes regroupées et les succès du cache ont des dénominateurs différents.

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
Les octets de trafic et le débit des interfaces du système ne sont pas exposés par le démon. Ils ne sont pas estimés à partir du nombre de requêtes. Une métrique indisponible est affichée par un tiret plutôt que par un zéro.

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
La pause passe à l’échantillonnage à la demande avec « Actualiser ». L’interrogation automatique s’arrête aussi lorsque la fenêtre n’est pas affichée. Fermer l’interface arrête le résolveur qu’elle a lancé ; les démons et services externes continuent de fonctionner.

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
Utilisez le sélecteur d’instance lorsque plusieurs résolveurs fonctionnent. L’état du service est lu indépendamment auprès du gestionnaire de services de la plateforme et ne modifie jamais le démon. Si les métadonnées du processus sont restreintes, --metrics-port PORT offre une surveillance du trafic seul, sans privilèges root ni réglages de démarrage déduits.

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
Les centiles sont des estimations interpolées à partir de classes d’histogramme bornées sur les échantillons récents. Les durées côté client incluent les réponses UDP/TCP complètes, les succès du cache, les blocages de politique et les erreurs DNS. Les durées des tentatives incluent les échecs terminés mais excluent les courses perdues annulées. Aucun journal de requêtes n’est collecté. Un tiret signifie trop peu d’échantillons ou un démon plus ancien sans histogrammes ; « au-dessus de la plage » désigne la dernière classe non bornée.

Sampling every {0} s · Read only
Échantillonnage toutes les {0} s · Lecture seule

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
Les valeurs de l’intervalle récent utilisent les variations entre deux échantillons réussis consécutifs. Les ratios au repos et les métriques non prises en charge apparaissent sous forme de tiret. Les valeurs de capacité et de politique décrivent le dernier échantillon ; les totaux de l’aperçu décrivent la durée de vie du démon.

Export DNSProxy monitoring snapshot
Exporter un instantané de surveillance DNSProxy

Save
Enregistrer

Cancel
Annuler

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
« Système » suit la préférence de thème de GTK. Sous Windows et macOS, GTK peut ne pas lire le réglage du système d’exploitation ; choisissez alors Clair ou Sombre. Le choix est enregistré pour ce compte utilisateur.

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
Un délai dépassé conserve les dernières statistiques et les marque comme périmées. Les pics échantillonnés appartiennent au résolveur sélectionné dans cette session de l’interface ; les maxima exacts de latence appartiennent à la durée de vie du démon. Modifier l’intervalle d’actualisation change le lissage des débits et les pics échantillonnés.

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
Démarrez un résolveur distinct sous votre compte de bureau. Arrêter et fermer n’affectent que le résolveur lancé par cette fenêtre. Les services existants et le DNS du système restent inchangés.

Preview a validated command; URL credentials and query values are hidden
Prévisualisez une commande validée ; les identifiants d’URL et les valeurs de requête sont masqués

Options validated · Start launches a new GUI-owned resolver
Options validées · « Démarrer » lance un nouveau résolveur appartenant à l’interface

Resolver diagnostics
Diagnostic du résolveur

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
Sortie récente d’un résolveur lancé par cette fenêtre. Le journal est borné ; les identifiants d’URL et les valeurs de requête sont masqués. Les journaux des services externes conservent leurs autorisations du système d’exploitation.

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
Enregistre en JSON les métriques agrégées et les mesures de ressources. Les URL, les arguments de démarrage, les chemins de fichiers et les journaux du résolveur sont exclus.

Aggregate metrics only
Métriques agrégées uniquement

No GUI-owned resolver has been started
Aucun résolveur appartenant à l’interface n’a été démarré

Starting the selected resolver…
Démarrage du résolveur sélectionné…

Started PID {0} · waiting for readiness
PID {0} démarré · en attente de disponibilité

Stopping the GUI-owned resolver…
Arrêt du résolveur appartenant à l’interface…

Disconnected · last values retained
Déconnecté · dernières valeurs conservées

Connect to a loopback metrics port to resume monitoring
Connectez-vous à un port de métriques en boucle locale pour reprendre la surveillance

Reading the selected instance
Lecture de l’instance sélectionnée

PID {0} · DNS port {1} · metrics {2}
PID {0} · port DNS {1} · métriques {2}

On demand
À la demande

Every {0} s
Toutes les {0} s

{0} · Last good traffic sample {1} s ago
{0} · Dernier échantillon de trafic valide il y a {1} s

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
Réglages de démarrage en lecture seule. Les options omises utilisent les valeurs par défaut actuelles du code C ; ce ne sont pas des mesures du transport négocié ni de l’état dynamique de la politique.

DNSProxy · Desktop monitor
DNSProxy · Moniteur de bureau

Pause
Suspendre

Refresh now
Actualiser

Resolver options…
Options du résolveur…

Start resolver
Démarrer le résolveur

Stop launched resolver
Arrêter le résolveur lancé

Demo mode · resolver launch is disabled
Mode démo · le lancement du résolveur est désactivé

Ready · options apply to the next GUI-owned resolver
Prêt · les options s’appliquent au prochain résolveur appartenant à l’interface

Monitoring connection
Connexion de surveillance

Resolver instance
Instance du résolveur

Automatic selection
Sélection automatique

Reconnect
Reconnecter

Local metrics port
Port de métriques local

Connect
Connecter

Disconnect
Déconnecter

DEMO · All values are synthetic. No DNS requests or listeners are created.
DÉMO · Toutes les valeurs sont synthétiques. Aucune requête DNS ni écoute n’est créée.

All queries
Toutes les requêtes

QUERIES / SECOND
REQUÊTES / SECONDE

Latency history
Historique de latence

Client reply p95
Réponse client p95

Upstream attempt p95
Tentative amont p95

MILLISECONDS
MILLISECONDES

Estimated latency · last 60 sampling intervals
Latence estimée · 60 derniers intervalles d’échantillonnage

DNS traffic
Trafic DNS

Cache and filtering
Cache et filtrage

DoH upstream
Amont DoH

Daemon load
Charge du démon

Overview
Aperçu

Waiting for a readable DNSProxy process…
En attente d’un processus DNSProxy lisible…

Startup options
Options de démarrage

How to read this
Comment lire ces données

Saved for this user account.
Enregistré pour ce compte utilisateur.

Could not save this choice; it applies to this session only.
Impossible d’enregistrer ce choix ; il ne s’applique qu’à cette session.

Sample health
État de l’échantillonnage

Completed upstream attempts · recent interval
Tentatives amont terminées · intervalle récent

Client DNS replies · recent interval
Réponses DNS aux clients · intervalle récent

Endpoints and transfer phases · recent interval
Points d’accès et phases de transfert · intervalle récent

Cache and policy
Cache et politique

Capacity and TCP
Capacité et TCP

Monitoring
Surveillance

Collect a successful metrics sample before exporting
Collectez un échantillon de métriques réussi avant d’exporter

Monitor preferences · apply immediately
Préférences du moniteur · appliquées immédiatement

Appearance
Apparence

Automatic refresh
Actualisation automatique

Show activity chart
Afficher le graphique d’activité

Preferences
Préférences

Preview command
Prévisualiser la commande

Launch resolver
Lancer le résolveur

Stop this window's resolver before changing its startup options.
Arrêtez le résolveur de cette fenêtre avant de modifier ses options de démarrage.

cache
cache

filtering
filtrage

EDNS padding
remplissage EDNS

HTTP/3 preference
préférence HTTP/3

backup upstream
amont de secours

Stop the GUI-owned resolver before applying startup options
Arrêtez le résolveur appartenant à l’interface avant d’appliquer les options de démarrage

Validated invocation · URL credentials and query values are hidden
Invocation validée · les identifiants d’URL et les valeurs de requête sont masqués

Export monitoring snapshot…
Exporter un instantané de surveillance…

Diagnostics
Diagnostic

GUI-owned PID {0} · recent output retained
PID {0} appartenant à l’interface · sortie récente conservée

Resolver exited with status {0}
Le résolveur s’est terminé avec l’état {0}

{0}; see Diagnostics
{0} ; voir Diagnostic

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
Choisissez un port de métriques de 1 à 65535, ou laissez vide pour la sélection automatique

Resume
Reprendre

Traffic only · port {0}
Trafic seul · port {0}

Selected PID {0} · unavailable
PID {0} sélectionné · indisponible

No fresh data · last values retained
Aucune donnée récente · dernières valeurs conservées

Disconnected · statistics held
Déconnecté · statistiques figées

Waiting for metrics
En attente des métriques

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}. Activez explicitement les métriques en boucle locale sur le service, ou démarrez un résolveur distinct depuis « Lancer le résolveur ».

No fresh metrics · last interval retained
Aucune métrique récente · dernier intervalle conservé

Running PID {0} · metrics responding
PID {0} en marche · les métriques répondent

DEMO · Receiving metrics
DÉMO · Réception des métriques

Receiving metrics
Réception des métriques

Traffic unavailable — last history retained
Trafic indisponible — dernier historique conservé

p95 estimates from histogram deltas · pauses and missing timings create gaps
Estimations p95 à partir des variations d’histogramme · les pauses et les durées manquantes créent des interruptions

Invocation values
Valeurs d’invocation

Disabled / unset
Désactivé / non défini

{0} samples · {1} s recorded · scale 0–{2} queries/s
{0} échantillons · {1} s enregistrées · échelle 0–{2} requêtes/s

Monitor
Moniteur

GUI-owned resolver
Résolveur appartenant à l’interface

Queries / second
Requêtes / seconde

Peak sampled QPS
Pic de QPS échantillonné

Satisfied queries
Requêtes satisfaites

Mean upstream time
Temps amont moyen

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
Tentatives amont échouées

Cache hit ratio
Taux de succès du cache

Reused upstream attempts
Tentatives amont réutilisées

Collecting baseline
Collecte de la référence

Live interval
Intervalle en direct

Resolver counters reset · new baseline
Compteurs du résolveur réinitialisés · nouvelle référence

No fresh metrics · interval unavailable
Aucune métrique récente · intervalle indisponible

Refresh interval (seconds)
Intervalle d’actualisation (secondes)

Metrics socket timeout (seconds)
Délai du socket de métriques (secondes)

Chart samples
Échantillons du graphique

No optional features selected
Aucune fonction optionnelle sélectionnée

Could not start resolver: {0}
Impossible de démarrer le résolveur : {0}

Resolver launch failed: {0}
Échec du lancement du résolveur : {0}

Traffic unavailable
Trafic indisponible

No fresh data · chart and statistics held
Aucune donnée récente · graphique et statistiques figés

Waiting for the first traffic sample
En attente du premier échantillon de trafic

Running PID {0} · traffic metrics unavailable
PID {0} en marche · métriques de trafic indisponibles

DNSProxy PID {0}
DNSProxy PID {0}

Process settings unavailable
Réglages du processus indisponibles

Collecting baseline…
Collecte de la référence…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
Options de démarrage indisponibles pour ce processus. La surveillance du trafic fonctionne toujours via les métriques en boucle locale.

Unrecognised arguments present: defaults may differ in this daemon version.
Arguments non reconnus présents : les valeurs par défaut peuvent différer dans cette version du démon.

Client reply p50 / p95 / p99
Réponse client p50 / p95 / p99

Completed attempt p50 / p95 / p99
Tentative terminée p50 / p95 / p99

UDP queries
Requêtes UDP

TCP queries
Requêtes TCP

In flight
En cours

TCP clients
Clients TCP

Coalesced UDP queries
Requêtes UDP regroupées

Invalid queries / responses
Requêtes / réponses invalides

Overload rejections
Rejets pour surcharge

Truncated UDP replies
Réponses UDP tronquées

Peak sampled in flight
Pic échantillonné en cours

Max client reply · daemon lifetime
Réponse client max · durée de vie du démon

Cache hits / misses
Succès / échecs du cache

Blocked queries / aliases
Requêtes / alias bloqués

Deny / allow entries
Entrées de blocage / d’autorisation

Blocklist reload failures
Échecs de rechargement des listes de blocage

Attempts
Tentatives

Successful / failed attempts
Tentatives réussies / échouées

Timeouts
Délais dépassés

Max attempt · daemon lifetime
Tentative max · durée de vie du démon

Failed completed attempts
Tentatives terminées en échec

Reused attempts / completed attempts
Tentatives réutilisées / tentatives terminées

HTTP/1 · HTTP/2 · HTTP/3 replies
Réponses HTTP/1 · HTTP/2 · HTTP/3

Reused requests / new connections
Requêtes réutilisées / nouvelles connexions

Primary / backup attempts
Tentatives du principal / du secours

Parallel backups / backup wins
Secours parallèles / courses gagnées par le secours

CPU (% of one core)
CPU (% d’un cœur)

Peak sampled CPU
Pic de CPU mesuré

Resident memory
Mémoire résidente

Peak sampled memory
Pic de mémoire mesuré

Missed traffic samples · session
Échantillons de trafic manqués · session

Process uptime
Durée de fonctionnement du processus

Process ID
Identifiant du processus

Packaged system service
Service système installé

Daemon / libcurl version
Version du démon / de libcurl

Built HTTP/2 · HTTP/3 support
Prise en charge HTTP/2 · HTTP/3 compilée

Interval status
État de l’intervalle

Observed interval
Intervalle observé

Last good sample age
Âge du dernier échantillon valide

Collection duration
Durée de la collecte

Detected resets · session
Réinitialisations détectées · session

Completed attempts
Tentatives terminées

Successful attempts
Tentatives réussies

Failed attempts
Tentatives échouées

Timeouts / completed attempts
Délais dépassés / tentatives terminées

Reused / completed attempts
Réutilisées / tentatives terminées

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / Autre

Primary attempts / replies / failures
Tentatives / réponses / échecs du principal

Backup attempts / replies / failures
Tentatives / réponses / échecs du secours

Primary / backup race wins
Courses gagnées par le principal / le secours

Hedges started / suppressed / cancelled
Requêtes parallèles lancées / évitées / annulées

Mean queue time
Temps moyen en file d’attente

Mean TLS time
Temps TLS moyen

Mean time to first byte
Temps moyen jusqu’au premier octet

Cache hits / misses · interval
Succès / échecs du cache · intervalle

Cache hit ratio · interval
Taux de succès du cache · intervalle

Live cache slots / capacity
Entrées de cache actives / capacité

Blocked queries / aliases · interval
Requêtes / alias bloqués · intervalle

Coalesced UDP queries · interval
Requêtes UDP regroupées · intervalle

Policy generation
Génération de la politique

Policy age
Âge de la politique

Policy memory
Mémoire de la politique

Reload successes / failures · interval
Rechargements réussis / échoués · intervalle

Active attempts / shared slots
Tentatives actives / emplacements partagés

TCP clients / capacity
Clients TCP / capacité

Overload rejections · interval
Rejets pour surcharge · intervalle

TCP source / capacity rejections
Rejets TCP par source / par capacité

TCP idle / I/O timeouts
Délais d’inactivité / d’E/S TCP

Resolver uptime from metrics
Durée de fonctionnement du résolveur d’après les métriques

Monitoring snapshot exported
Instantané de surveillance exporté

Export failed: {0}
Échec de l’export : {0}

Monitor collection failed: {0}
Échec de la collecte du moniteur : {0}

● {0} incoming queries since last sample
● {0} requêtes entrantes depuis le dernier échantillon

○ Idle · no incoming queries since last sample
○ Inactif · aucune requête entrante depuis le dernier échantillon

On
Activé

Off
Désactivé

Explicit
Explicite

Default
Par défaut

Choose a local file for the monitoring report
Choisissez un fichier local pour le rapport de surveillance

DNS {0} · port {1}
DNS {0} · port {1}

metrics {0}
métriques {0}

metrics disabled
métriques désactivées

Leave the bootstrap IP empty for a numeric HTTPS endpoint
Laissez l’IP d’amorçage vide pour un point d’accès HTTPS numérique

Use 1..8 comma-separated unscoped numeric bootstrap IPs
Utilisez 1..8 IP d’amorçage numériques sans identifiant de zone, séparées par des virgules

DNS port for a user process
Port DNS pour un processus utilisateur

Choose the native resolver EXE, not a Windows command script
Choisissez l’EXE natif du résolveur, pas un script de commandes Windows

Choose the dnsp-modern executable
Choisissez l’exécutable dnsp-modern

Choose 1..8 numeric listen addresses, one per line or separated by commas
Choisissez 1..8 adresses d’écoute numériques, une par ligne ou séparées par des virgules

Metrics port
Port des métriques

Primary deadline share
Part du délai accordée au fournisseur principal

Upstream connection limit
Limite de connexions amont

TCP connections per source
Connexions TCP par source

Request slots per source
Emplacements de requête par source

TCP idle timeout (ms)
Délai d’inactivité TCP (ms)

TCP read/write deadline (ms)
Délai de lecture/écriture TCP (ms)

DoH connection deadline (ms)
Délai de connexion DoH (ms)

DoH total deadline (ms)
Délai total DoH (ms)

UDP reply ceiling (bytes)
Taille maximale des réponses UDP (octets)

DoH connection deadline must not exceed the total deadline
Le délai de connexion DoH ne doit pas dépasser le délai total

Hedge delay
Délai de la requête parallèle

Choose at most 64 client networks
Choisissez au plus 64 réseaux clients

Blocklist reload interval (ms)
Intervalle de rechargement des listes de blocage (ms)

{0} must be {1}..{2}
{0} doit être dans l’intervalle {1}..{2}

Upstreams must be HTTPS URLs without whitespace or fragments
Les serveurs amont doivent être des URL HTTPS sans espace ni fragment

DNS and metrics ports must differ
Les ports DNS et de métriques doivent être différents

Cache entries
Entrées du cache

Serving stale answers requires the answer cache
Servir des réponses périmées exige le cache des réponses

Stale answer window (s)
Durée des réponses périmées (s)

Choose a different host or port for the backup upstream
Choisissez un hôte ou un port différent pour l’amont de secours

Delayed parallel requests require a backup upstream
Les requêtes parallèles retardées exigent un amont de secours

Hedge delay must be below the DoH total deadline
Le délai de la requête parallèle doit être inférieur au délai total DoH

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
Les réseaux clients sont des valeurs numériques ADDRESS ou ADDRESS/PREFIX

Choose an existing file for --blocklist
Choisissez un fichier existant pour --blocklist

Blocklists and allowlists may use at most 64 files in total
Les listes de blocage et d’autorisation peuvent utiliser au plus 64 fichiers au total

Block response must be refused, nxdomain, nodata or null
La réponse de blocage doit être refused, nxdomain, nodata ou null

Blocklist reload interval must be 0 or 100..86400000 ms
L’intervalle de rechargement des listes de blocage doit être 0 ou 100..86400000 ms

Choose an existing file for --ca-file
Choisissez un fichier existant pour --ca-file

Policy validation timed out after 30 seconds
La validation de la politique a expiré après 30 secondes

Policy validation exited with status {0}
La validation de la politique s’est terminée avec l’état {0}

Choose an existing file for {0}
Choisissez un fichier existant pour {0}

UDP and TCP listeners
Écoutes UDP et TCP

Metrics listener
Écoute des métriques

In-memory DNS cache
Cache DNS en mémoire

Serve stale answers
Servir des réponses périmées

EDNS request padding
Remplissage des requêtes EDNS

DoH transaction ID normalization
Normalisation de l’identifiant de transaction DoH

Forward client subnet (ECS)
Transmettre le sous-réseau client (ECS)

Client allow-list
Liste d’autorisation des clients

Backup upstream
Amont de secours

Delayed parallel upstream
Amont parallèle retardé

Primary bootstrap address
Adresse d’amorçage principale

Backup bootstrap address
Adresse d’amorçage de secours

Prefer HTTP/3 (with fallback)
Préférer HTTP/3 (avec repli)

Custom CA bundle
Lot de CA personnalisé

Domain blocklists
Listes de blocage de domaines

Allowlist exceptions
Exceptions autorisées

Periodic blocklist checks
Vérifications périodiques des listes de blocage

Multiple DNSProxy processes found; select one with --pid PID
Plusieurs processus DNSProxy trouvés ; sélectionnez-en un avec --pid PID

Service not installed
Service non installé

Endpoint does not expose DNSProxy query counters
Le point d’accès n’expose pas les compteurs de requêtes DNSProxy

Metrics port must be 1..65535
Le port de métriques doit être dans 1..65535

Unexpected metrics content type
Type de contenu des métriques inattendu

Multiple DNSProxy instances found. Choose one in the instance selector.
Plusieurs instances DNSProxy trouvées. Choisissez-en une dans le sélecteur d’instance.

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
Métriques désactivées. Démarrez dnsp-modern avec -m PORT pour le trafic en direct.

DNSProxy restarted during the sample; refresh to reconnect
DNSProxy a redémarré pendant l’échantillon ; actualisez pour vous reconnecter

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
Impossible de vérifier le port de métriques de ce PID ; omettez --pid pour une surveillance du trafic seul

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
Le processus sélectionné n’utilise pas ce port de métriques ; omettez --pid pour une surveillance du trafic seul

No DNSProxy process found. Start dnsp-modern, then refresh.
Aucun processus DNSProxy trouvé. Démarrez dnsp-modern, puis actualisez.

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
Les réglages du processus sont indisponibles. Saisissez son port de métriques en boucle locale pour surveiller le trafic.

Selected PID was reused; reopen with the new PID
Le PID sélectionné a été réutilisé ; rouvrez avec le nouveau PID

Local listeners
Écoutes locales

Client access
Accès des clients

DoH upstreams
Serveurs amont DoH

Connection limits and deadlines
Limites de connexion et délais

Resolver executable
Exécutable du résolveur

Listen addresses (up to 8)
Adresses d’écoute (jusqu’à 8)

DNS port
Port DNS

Enable loopback traffic metrics
Activer les métriques de trafic en boucle locale

Allowed client networks (empty serves every source)
Réseaux clients autorisés (vide : toute source est servie)

Request slots per source (1–128)
Emplacements de requête par source (1–128)

Primary HTTPS URL
URL HTTPS principale

Primary bootstrap IPs
IP d’amorçage principales

Backup HTTPS URL
URL HTTPS de secours

Backup bootstrap IPs
IP d’amorçage de secours

Primary deadline share (1–99%)
Part du délai accordée au principal (1–99%)

Parallel request delay (ms)
Délai de la requête parallèle (ms)

Enable backup upstream
Activer l’amont de secours

Delay and race backup requests
Retarder puis lancer en parallèle les requêtes de secours

Prefer HTTP/3 with fallback
Préférer HTTP/3 avec repli

Pad EDNS requests
Ajouter du remplissage aux requêtes EDNS

Forward client subnet (ECS) to the upstream
Transmettre le sous-réseau client (ECS) à l’amont

Use transaction ID 0 for eligible DoH requests
Utiliser l’identifiant de transaction 0 pour les requêtes DoH éligibles

Stale answer window (1–259200 s)
Durée des réponses périmées (1–259200 s)

Blocklist files (one per line)
Fichiers de listes de blocage (un par ligne)

Allowlist files (one per line)
Fichiers de listes d’autorisation (un par ligne)

Block response (refused / nxdomain / nodata / null)
Réponse de blocage (refused / nxdomain / nodata / null)

File check interval (ms; 0 disables)
Intervalle de vérification des fichiers (ms ; 0 désactive)

Enable DNS cache
Activer le cache DNS

Answer from expired cache entries when upstreams fail
Répondre avec des entrées de cache expirées si les serveurs amont échouent

Enable domain filtering
Activer le filtrage de domaines

Upstream connections (1–16)
Connexions amont (1–16)

TCP connections per source (1–128)
Connexions TCP par source (1–128)

UDP reply ceiling (512–4096 bytes)
Taille maximale des réponses UDP (512–4096 octets)

Checking policy files with the resolver…
Vérification des fichiers de politique avec le résolveur…

Select {0}
Sélectionner : {0}

Select
Sélectionner

DNSProxy · Resolver options
DNSProxy · Options du résolveur

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
Les réglages s’appliquent au prochain résolveur démarré par cette fenêtre. Les services existants et le DNS des adaptateurs restent inchangés.

Reset changes
Annuler les modifications

Close
Fermer

Validate and apply
Valider et appliquer

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
Les identifiants enregistrés, les paramètres de requête et les fragments sont masqués. Laisser ce champ inchangé conserve l’URL complète d’origine ; le modifier remplace cette URL.

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
Une valeur numérique ADDRESS ou ADDRESS/PREFIX par ligne (jusqu’à 64). Une fois ce champ rempli, la boucle locale n’est plus implicite : ajoutez 127.0.0.0/8 et ::1 pour conserver les clients locaux.

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
Utilisé uniquement avec un amont de secours. Un pourcentage plus élevé laisse moins de temps au secours après une tentative lente du principal.

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
Saisissez jusqu’à huit IP numériques séparées par des virgules. Changer le nom d’hôte du fournisseur efface la liste précédente, sauf si elle a été modifiée.

One complete file path per line. Spaces are part of the path; Browse appends a file.
Un chemin de fichier complet par ligne. Les espaces font partie du chemin ; « Parcourir » ajoute un fichier.

One numeric IPv4 or IPv6 address per line; commas are also accepted.
Une adresse IPv4 ou IPv6 numérique par ligne ; les virgules sont aussi acceptées.

Browse…
Parcourir…
"""
