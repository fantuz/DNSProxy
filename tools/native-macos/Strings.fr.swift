// DNSProxy native Mac app: French.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let french = #"""
Other devices may reach your resolver. No client network restrictions are configured.
D’autres appareils peuvent atteindre votre résolveur. Aucune restriction de réseau client n’est configurée.

Other devices on the allowed networks may reach your resolver.
D’autres appareils des réseaux autorisés peuvent atteindre votre résolveur.

Forwarding ECS can disclose client subnet information to the provider.
Transmettre l’ECS peut révéler le sous-réseau du client au fournisseur.

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
Les requêtes parallèles retardées peuvent envoyer une requête lente aux deux fournisseurs avant l’échec de la première tentative.

Failover can send the same DNS query to both providers.
Le basculement peut envoyer la même requête DNS aux deux fournisseurs.

{0} must be between {1} and {2}.
La valeur « {0} » doit être comprise entre {1} et {2}.

Choose a readable file for each list and CA bundle.
Choisissez un fichier lisible pour chaque liste et pour le lot de CA.

Choose at least one blocklist and at most 64 list files in total.
Choisissez au moins une liste de blocage et au plus 64 fichiers de liste au total.

Choose a block response.
Choisissez une réponse de blocage.

File check interval
Intervalle de vérification des fichiers

File checks need 0 or at least 100 ms.
La vérification des fichiers exige 0 ou au moins 100 ms.

Use up to eight numeric bootstrap addresses.
Utilisez jusqu’à huit adresses d’amorçage numériques.

Check both HTTPS URLs.
Vérifiez les deux URL HTTPS.

Choose a different host or port for the backup resolver.
Choisissez un hôte ou un port différent pour le résolveur de secours.

Primary deadline share
Part du délai accordée au fournisseur principal

The client network list is too long.
La liste des réseaux clients est trop longue.

Use up to 64 client addresses or networks.
Utilisez jusqu’à 64 adresses ou réseaux clients.

Use numeric client addresses or networks such as 127.0.0.0/8.
Utilisez des adresses ou des réseaux clients numériques, par exemple 127.0.0.0/8.

Check the client network prefix.
Vérifiez le préfixe du réseau client.

Network prefix
Préfixe réseau

Choose one to eight numeric DNS listener addresses.
Choisissez de une à huit adresses d’écoute DNS numériques.

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
Utilisez des adresses d’écoute IPv4 ou IPv6 numériques, uniques et sans identifiant de zone.

Use a DNS port from 1024 to 65535.
Utilisez un port DNS compris entre 1024 et 65535.

Choose a separate metrics port from 1024 to 65535.
Choisissez un port de métriques distinct, compris entre 1024 et 65535.

Cache entries
Entrées du cache

Enable the cache to serve stale answers.
Activez le cache pour servir des réponses périmées.

Stale window in seconds
Durée de validité des réponses périmées, en secondes

The HTTPS connection deadline must fit within the total deadline.
Le délai de connexion HTTPS doit tenir dans le délai total.

Parallel request delay
Délai de la requête parallèle

Parallel requests require a backup and a delay below the total HTTPS deadline.
Les requêtes parallèles exigent un fournisseur de secours et un délai inférieur au délai HTTPS total.

Resolver settings
Réglages du résolveur

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
Les modifications s’appliquent au prochain démarrage du résolveur intégré. Le DNS du système et les services en cours restent inchangés.

Settings section
Section des réglages

Listeners
Écoute

Upstreams
Serveurs amont

Cache & filtering
Cache et filtrage

Limits
Limites

Review network and privacy changes
Vérifiez les changements de réseau et de confidentialité

Cancel
Annuler

Apply settings
Appliquer les réglages

DNS listeners
Adresses d’écoute DNS

Listen addresses
Adresses d’écoute

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
Saisissez jusqu’à huit adresses IPv4 ou IPv6, séparées par des virgules ou des retours à la ligne. Utilisez 127.0.0.1 ou ::1 pour ce Mac uniquement.

DNS port
Port DNS

Enable loopback metrics
Activer les métriques en boucle locale

Metrics port
Port des métriques

Monitoring uses 127.0.0.1 and needs a separate port.
La surveillance utilise 127.0.0.1 et nécessite un port distinct.

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
Le résolveur peut fonctionner sans métriques. Les graphiques de requêtes et les totaux de trafic seront indisponibles.

Client access
Accès des clients

Allowed networks
Réseaux autorisés

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
Une liste vide accepte tout client joignable. Saisissez jusqu’à 64 adresses ou réseaux CIDR. Ajoutez explicitement 127.0.0.0/8 et ::1 si des clients locaux doivent y accéder.

Primary DNS over HTTPS
DNS sur HTTPS principal

Primary HTTPS URL
URL HTTPS principale

Primary bootstrap IPs
IP d’amorçage principales

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
Utilisez jusqu’à huit IP d’amorçage séparées par des virgules pour chaque nom d’hôte. Changer d’hôte efface ses adresses. Laissez ce champ vide pour les points d’accès HTTPS numériques.

Backup provider
Fournisseur de secours

Enable failover
Activer le basculement

Backup HTTPS URL
URL HTTPS de secours

Backup bootstrap IPs
IP d’amorçage de secours

1–99% of the total HTTPS deadline
1–99 % du délai HTTPS total

Race a delayed backup request
Lancer en parallèle une requête de secours retardée

Parallel request delay (ms)
Délai de la requête parallèle (ms)

Below the total HTTPS deadline
Inférieur au délai HTTPS total

Both providers may receive the same query. Choose providers with compatible policies.
Les deux fournisseurs peuvent recevoir la même requête. Choisissez des fournisseurs aux politiques compatibles.

Transport and privacy
Transport et confidentialité

Prefer HTTP/3 with fallback
Préférer HTTP/3 avec repli

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
Indisponible : la bibliothèque libcurl système de ce Mac ne prend pas en charge HTTP/3. Les requêtes utilisent HTTP/2.

Startup requires a libcurl build with HTTP/3 support.
Le démarrage exige une version de libcurl prenant en charge HTTP/3.

Pad EDNS requests
Ajouter du remplissage aux requêtes EDNS

Use transaction ID 0 for eligible requests
Utiliser l’identifiant de transaction 0 pour les requêtes éligibles

Forward EDNS Client Subnet (ECS)
Transmettre le sous-réseau client EDNS (ECS)

This can reveal a client’s network to upstream providers.
Cela peut révéler le réseau d’un client aux fournisseurs amont.

Custom CA bundle
Lot de CA personnalisé

Remove
Supprimer

Choose…
Choisir…

Choose a PEM CA bundle
Choisir un lot de CA au format PEM

Choose a CA bundle
Choisir un lot de CA

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
Les autorités de certification sélectionnées s’appliquent aux deux fournisseurs. La vérification du nom d’hôte HTTPS reste activée.

Optional
Facultatif

Answer cache
Cache des réponses

Enable cache
Activer le cache

Serve expired answers if upstreams fail
Servir les réponses expirées si les serveurs amont échouent

Stale answer window (s)
Durée des réponses périmées (s)

Domain filtering
Filtrage de domaines

Enable filtering
Activer le filtrage

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
Sélectionnez au moins une liste de blocage. Jusqu’à 64 fichiers peuvent être vérifiés ensemble avant l’application des réglages.

Blocklists
Listes de blocage

Allowlist exceptions
Exceptions autorisées

Block response
Réponse de blocage

File check interval (ms)
Intervalle de vérification des fichiers (ms)

100–86400000 or 0 to disable
100–86400000, ou 0 pour désactiver

Add files…
Ajouter des fichiers…

Choose at most 64 policy files across both lists.
Choisissez au plus 64 fichiers de politique pour les deux listes.

Add files to {0}
Ajouter des fichiers : {0}

Remove {0}
Supprimer : {0}

Connections, timeouts and reply size
Connexions, délais et taille des réponses

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
Les limites par source s’appliquent à chaque adresse IPv4 ou à chaque /64 IPv6. Le délai de connexion doit tenir dans le délai HTTPS total.

Restore default limits
Rétablir les limites par défaut

Checking settings…
Vérification des réglages…

Restore all defaults
Rétablir tous les réglages par défaut

Defaults restored in this editor. Validate and apply to keep them.
Valeurs par défaut rétablies dans cet éditeur. Validez et appliquez pour les conserver.

Put every resolver setting back to its built-in value. Nothing changes until you apply.
Rétablit la valeur d’origine de chaque réglage du résolveur. Rien ne change tant que vous n’appliquez pas.

Validate and apply
Valider et appliquer

Background and startup
Arrière-plan et démarrage

Keep running in the menu bar when the window closes
Continuer dans la barre des menus à la fermeture de la fenêtre

Start the resolver when DNSProxy opens
Démarrer le résolveur à l’ouverture de DNSProxy

Open DNSProxy at login
Ouvrir DNSProxy à l’ouverture de session

Notify me if the resolver stops or fails over
M’avertir si le résolveur s’arrête ou bascule

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
macOS n’a pas modifié l’élément d’ouverture. Déplacez DNSProxy dans Applications, ou utilisez Réglages Système › Général › Ouverture.

Allow notifications for DNSProxy in System Settings › Notifications first.
Autorisez d’abord les notifications de DNSProxy dans Réglages Système › Notifications.

DNS port {0}
Port DNS {0}

Open DNSProxy
Ouvrir DNSProxy

Stop resolver
Arrêter le résolveur

Disconnect
Déconnecter

Start resolver
Démarrer le résolveur

Quit DNSProxy
Quitter DNSProxy

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
HTTP/3 n’est pas disponible avec la bibliothèque libcurl système de ce Mac. Désactivez « Préférer HTTP/3 ».

Check the settings before starting.
Vérifiez les réglages avant de démarrer.

Stop the session before editing.
Arrêtez la session avant de modifier.

A session is already running.
Une session est déjà en cours.

Check the listener and upstream settings.
Vérifiez les réglages d’écoute et de serveur amont.

DNSProxy is using the backup provider
DNSProxy utilise le fournisseur de secours

The primary DNS provider did not answer in time.
Le fournisseur DNS principal n’a pas répondu à temps.

Collect a sample before exporting.
Collectez un échantillon avant d’exporter.

The DNSProxy resolver stopped
Le résolveur DNSProxy s’est arrêté

It exited on its own. Open DNSProxy to check ports and settings.
Il s’est arrêté de lui-même. Ouvrez DNSProxy pour vérifier les ports et les réglages.

Use port numbers from 1024 to 65535.
Utilisez des numéros de port compris entre 1024 et 65535.

Choose different ports for DNS and metrics.
Choisissez des ports différents pour le DNS et les métriques.

Use an HTTPS address without credentials, escapes, a query or a fragment.
Utilisez une adresse HTTPS sans identifiants, séquences d’échappement, requête ni fragment.

Leave the bootstrap field empty for a numeric upstream.
Laissez le champ d’amorçage vide pour un serveur amont numérique.

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
Utilisez jusqu’à huit adresses IP numériques séparées par des virgules, ou laissez l’amorçage vide.

Sampling and appearance
Échantillonnage et apparence

Refresh every {0} s
Actualiser toutes les {0} s

Timeout {0} s
Délai d’attente {0} s

History · {0} samples
Historique · {0} échantillons

Show charts
Afficher les graphiques

Appearance
Apparence

System
Système

Light
Clair

Dark
Sombre

Last good sample
Dernier échantillon valide

{0} s ago
il y a {0} s

Collection
Collecte

Interval
Intervalle

Waiting for baseline
En attente de la référence

Detected resets
Réinitialisations détectées

Start a resolver or connect to a local metrics port.
Démarrez un résolveur ou connectez-vous à un port de métriques local.

Sample health
État de l’échantillonnage

No fresh interval. A snapshot will identify the last sample as retained.
Aucun intervalle récent. Un instantané signalera le dernier échantillon comme conservé.

Next launch · redacted preview
Prochain lancement · aperçu expurgé

Export monitoring snapshot…
Exporter un instantané de surveillance…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
Enregistre en JSON les compteurs agrégés, les débits, les valeurs des graphiques et l’état des échantillons. Le journal, la commande et les chemins ne figurent pas dans le fichier.

Session log
Journal de session

Clear
Effacer

No events yet.
Aucun événement pour l’instant.

Snapshot saved.
Instantané enregistré.

Could not export this snapshot. Check write access and retry.
Impossible d’exporter cet instantané. Vérifiez l’accès en écriture et réessayez.

The bundled policy validator is unavailable.
Le validateur de politique intégré est indisponible.

The bundled resolver could not check these files.
Le résolveur intégré n’a pas pu vérifier ces fichiers.

Policy validation timed out after 30 seconds.
La validation de la politique a expiré après 30 secondes.

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
Le résolveur a rejeté ces listes. Vérifiez l’accès aux fichiers et la syntaxe des domaines. Les réglages sont inchangés.

Last exit {0}
Dernier code de sortie {0}

Demo mode leaves local processes and services untouched.
Le mode démo ne touche ni aux processus ni aux services locaux.

Resolver instance
Instance du résolveur

Choose a resolver
Choisir un résolveur

Launched by this window
Lancé par cette fenêtre

PID {0} · Unavailable
PID {0} · Indisponible

Packaged system service
Service système installé

Process unavailable. Check permissions or select a running resolver.
Processus indisponible. Vérifiez les autorisations ou sélectionnez un résolveur en cours d’exécution.

Select a readable resolver to inspect its resources and startup options.
Sélectionnez un résolveur lisible pour examiner ses ressources et ses options de démarrage.

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
L’inspection des processus est en lecture seule. Les mesures de trafic suivent indépendamment le port de métriques connecté.

Process ID
Identifiant du processus

Uptime
Durée de fonctionnement

CPU · one core
CPU · un cœur

Peak sampled CPU
Pic de CPU mesuré

Resident memory
Mémoire résidente

Peak sampled memory
Pic de mémoire mesuré

Threads
Threads

Startup options
Options de démarrage

Loopback metrics port
Port de métriques en boucle locale

Off
Désactivé

Other argument values are hidden for privacy.
Les autres valeurs d’arguments sont masquées par confidentialité.

Connect to loopback port {0}
Se connecter au port local {0}

Startup arguments unavailable or unrecognized.
Arguments de démarrage indisponibles ou non reconnus.

View
Vue

Queries
Requêtes

Queries per second
Requêtes par seconde

queries per second
requêtes par seconde

Latency
Latence

Latency (ms)
Latence (ms)

milliseconds
millisecondes

Local resolver
Résolveur local

Upstream HTTPS URL
URL HTTPS amont

HTTPS resolver URL
URL du résolveur HTTPS

Enter an HTTPS URL without credentials, query parameters or a fragment.
Saisissez une URL HTTPS sans identifiants, paramètres de requête ni fragment.

Bootstrap IP
IP d’amorçage

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
Utilisez jusqu’à huit adresses IP séparées par des virgules pour un nom d’hôte. Laissez vide pour les hôtes HTTPS numériques.

Check settings. {0}
Vérifiez les réglages. {0}

Synthetic data only
Données synthétiques uniquement

Run the bundled resolver with these settings (⌘R)
Lancer le résolveur intégré avec ces réglages (⌘R)

Connect to existing resolver
Se connecter à un résolveur existant

Use the metrics port to monitor an existing resolver (⌘K)
Utiliser le port de métriques pour surveiller un résolveur existant (⌘K)

Close the demo and launch normally for live monitoring.
Fermez la démo et relancez normalement pour une surveillance réelle.

Only the metrics port applies here. Disconnect to edit settings.
Seul le port de métriques s’applique ici. Déconnectez-vous pour modifier les réglages.

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
Arrêtez pour modifier les réglages. La fermeture de cette fenêtre laisse le résolveur en marche ; utilisez l’élément de la barre des menus ou Quitter pour l’arrêter.

Stop to edit settings. Closing this window also stops the resolver it started.
Arrêtez pour modifier les réglages. La fermeture de cette fenêtre arrête aussi le résolveur qu’elle a démarré.

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
Démarrer transmet les requêtes éligibles à votre fournisseur HTTPS. Se connecter n’utilise que le port de métriques.

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
Les totaux couvrent toute la durée de vie du résolveur. Les entrées du cache et les requêtes en cours indiquent la dernière mesure.

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
Démarrer un résolveur ne modifie pas le DNS du système. Envoyez des requêtes à son port DNS local pour voir du trafic.

Resolver options…
Options du résolveur…

Resume
Reprendre

Pause
Suspendre

Sample now
Échantillonner maintenant

Resolver activity
Activité du résolveur

Monitor status
État de la surveillance

UDP and TCP queries received since this resolver started.
Requêtes UDP et TCP reçues depuis le démarrage de ce résolveur.

Queries answered from the cache.
Requêtes servies depuis le cache.

Unexpired entries in the cache right now.
Entrées non expirées actuellement dans le cache.

DNS over HTTPS requests sent to the upstream provider.
Requêtes DNS sur HTTPS envoyées au fournisseur amont.

Failed upstream requests, including timeouts.
Requêtes amont en échec, délais dépassés compris.

Queries currently waiting for an upstream reply.
Requêtes en attente d’une réponse amont.

Unavailable
Indisponible

Latest {0}
Dernière valeur : {0}

Waiting for interval data.
En attente des données d’intervalle.

Intervals: {0}
Intervalles : {0}

Latest
Dernière valeur

Interval {0}
Intervalle {0}

Idle
Inactif

Paused
En pause

Demo
Démo

Ready to start
Prêt à démarrer

Invalid port
Port invalide

Connecting
Connexion

Invalid settings
Réglages invalides

Starting
Démarrage

Launched
Lancé

Running
En marche

Connected
Connecté

Disconnected
Déconnecté

Stopping
Arrêt en cours

Stopped
Arrêté

Exited
Terminé

Start a local resolver or connect to an existing metrics listener.
Démarrez un résolveur local ou connectez-vous à un port de métriques existant.

Synthetic data. No listener or DNS requests.
Données synthétiques. Aucune écoute ni requête DNS.

Options validated for the next local resolver.
Options validées pour le prochain résolveur local.

Use a metrics port from 1024 to 65535.
Utilisez un port de métriques compris entre 1024 et 65535.

Reading aggregate metrics from the local resolver.
Lecture des métriques agrégées du résolveur local.

Reinstall the app with its matching resolver.
Réinstallez l’app avec le résolveur correspondant.

The resolver could not start. Check the app installation.
Le résolveur n’a pas pu démarrer. Vérifiez l’installation de l’app.

Waiting for the local resolver to open its listeners.
En attente de l’ouverture des ports d’écoute par le résolveur local.

Metrics are disabled. Check process status in the inspector.
Les métriques sont désactivées. Vérifiez l’état du processus dans l’inspecteur.

DNS on {0} · port {1}. System DNS unchanged.
DNS sur {0} · port {1}. DNS du système inchangé.

Read-only monitoring. Disconnecting leaves the resolver running.
Surveillance en lecture seule. La déconnexion laisse le résolveur en marche.

No valid metrics. Try a manual refresh.
Aucune métrique valide. Essayez une actualisation manuelle.

No valid metrics. Check the local listener and port. Retrying.
Aucune métrique valide. Vérifiez l’écoute locale et le port. Nouvelle tentative.

Monitoring stopped. The existing resolver was left running.
Surveillance arrêtée. Le résolveur existant continue de fonctionner.

Waiting for the local resolver to exit.
En attente de l’arrêt du résolveur local.

The local resolver did not respond and was forced to quit.
Le résolveur local n’a pas répondu et a été forcé à quitter.

The local resolver has stopped.
Le résolveur local s’est arrêté.

Resolver exit code {0}. Check ports and policy settings.
Code de sortie du résolveur : {0}. Vérifiez les ports et les réglages de politique.

Cache hits
Succès du cache

Upstream
Amont

Failures
Échecs

In flight
En cours

Overview
Aperçu

Monitoring
Surveillance

Process
Processus

Diagnostics
Diagnostic

All
Tout

Client p95
Client p95

Upstream p95
Amont p95

Upstream connections
Connexions amont

TCP connections per source
Connexions TCP par source

Requests per source
Requêtes par source

TCP idle timeout (ms)
Délai d’inactivité TCP (ms)

TCP read and write deadline (ms)
Délai de lecture et d’écriture TCP (ms)

HTTPS connection deadline (ms)
Délai de connexion HTTPS (ms)

Total HTTPS deadline (ms)
Délai HTTPS total (ms)

UDP reply ceiling (bytes)
Taille maximale des réponses UDP (octets)

Checking…
Vérification…

Not loaded
Non chargé

Waiting
En attente

Scheduled
Planifié

Loaded
Chargé

Recent interval
Intervalle récent

Estimated latency
Latence estimée

Client DNS replies
Réponses DNS aux clients

Upstream attempts
Tentatives amont

Upstream endpoints
Points d’accès amont

Mean transfer durations
Durées moyennes de transfert

Cache and filtering
Cache et filtrage

Capacity and TCP
Capacité et TCP

Duration
Durée

Resolver uptime
Durée de fonctionnement du résolveur

Reset
Réinitialisé

Live
En direct

Baseline
Référence

All queries
Toutes les requêtes

UDP queries
Requêtes UDP

TCP queries
Requêtes TCP

Cache hit rate
Taux de succès du cache

Upstream failure rate
Taux d’échec amont

Connection reuse
Réutilisation des connexions

Client p50
Client p50

Client p99
Client p99

Upstream p50
Amont p50

Upstream p99
Amont p99

Started
Lancées

Completed
Terminées

Successful
Réussies

Failed
Échouées

Timed out
Délai dépassé

Reused connections
Connexions réutilisées

New connections
Nouvelles connexions

HTTP/1 replies
Réponses HTTP/1

HTTP/2 replies
Réponses HTTP/2

HTTP/3 replies
Réponses HTTP/3

Primary attempts
Tentatives du principal

Primary replies
Réponses du principal

Primary failures
Échecs du principal

Primary race wins
Courses gagnées par le principal

Backup attempts
Tentatives du secours

Backup replies
Réponses du secours

Backup failures
Échecs du secours

Backup race wins
Courses gagnées par le secours

Hedges started
Requêtes parallèles lancées

Hedges suppressed
Requêtes parallèles évitées

Hedges cancelled
Requêtes parallèles annulées

Queue
File d’attente

First byte
Premier octet

Cache misses
Échecs du cache

Stale replies
Réponses périmées

Satisfied queries
Requêtes satisfaites

Blocked queries
Requêtes bloquées

Blocked aliases
Alias bloqués

Coalesced UDP queries
Requêtes UDP regroupées

Deny entries
Entrées de blocage

Allow entries
Entrées d’autorisation

Policy generation
Génération de la politique

Policy age
Âge de la politique

Policy memory
Mémoire de la politique

Successful reloads
Rechargements réussis

Failed reloads
Rechargements échoués

Active attempts
Tentatives actives

TCP clients
Clients TCP

Overload rejections
Rejets pour surcharge

Rejected by source limit
Rejetées par la limite par source

Rejected by capacity
Rejetées par la capacité

TCP accepted
TCP acceptées

TCP closed
TCP fermées

Idle timeouts
Délais d’inactivité

I/O timeouts
Délais d’E/S

Invalid queries
Requêtes invalides

Invalid replies
Réponses invalides

Truncated replies
Réponses tronquées
"""#
}
