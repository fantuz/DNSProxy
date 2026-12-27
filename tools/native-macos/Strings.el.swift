// DNSProxy native Mac app: Greek.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let greek = #"""
Other devices may reach your resolver. No client network restrictions are configured.
Άλλες συσκευές μπορούν να φτάσουν στον επιλυτή σας. Δεν έχουν ρυθμιστεί περιορισμοί δικτύων πελατών.

Other devices on the allowed networks may reach your resolver.
Άλλες συσκευές στα επιτρεπόμενα δίκτυα μπορούν να φτάσουν στον επιλυτή σας.

Forwarding ECS can disclose client subnet information to the provider.
Η προώθηση ECS μπορεί να αποκαλύψει στον πάροχο πληροφορίες για το υποδίκτυο του πελάτη.

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
Τα καθυστερημένα παράλληλα αιτήματα μπορεί να στείλουν ένα αργό ερώτημα και στους δύο παρόχους πριν αποτύχει η πρώτη προσπάθεια.

Failover can send the same DNS query to both providers.
Η μεταγωγή στον εφεδρικό πάροχο μπορεί να στείλει το ίδιο ερώτημα DNS και στους δύο παρόχους.

{0} must be between {1} and {2}.
Η τιμή «{0}» πρέπει να είναι από {1} έως {2}.

Choose a readable file for each list and CA bundle.
Επιλέξτε ένα αναγνώσιμο αρχείο για κάθε λίστα και για το πακέτο CA.

Choose at least one blocklist and at most 64 list files in total.
Επιλέξτε τουλάχιστον μία λίστα αποκλεισμού και το πολύ 64 αρχεία λιστών συνολικά.

Choose a block response.
Επιλέξτε μια απάντηση αποκλεισμού.

File check interval
Διάστημα ελέγχου αρχείων

File checks need 0 or at least 100 ms.
Ο έλεγχος αρχείων χρειάζεται 0 ή τουλάχιστον 100 ms.

Use up to eight numeric bootstrap addresses.
Χρησιμοποιήστε έως οκτώ αριθμητικές διευθύνσεις bootstrap.

Check both HTTPS URLs.
Ελέγξτε και τις δύο διευθύνσεις URL HTTPS.

Choose a different host or port for the backup resolver.
Επιλέξτε διαφορετικό κεντρικό υπολογιστή ή θύρα για τον εφεδρικό επιλυτή.

Primary deadline share
Μερίδιο προθεσμίας του κύριου παρόχου

The client network list is too long.
Η λίστα δικτύων πελατών είναι πολύ μεγάλη.

Use up to 64 client addresses or networks.
Χρησιμοποιήστε έως 64 διευθύνσεις ή δίκτυα πελατών.

Use numeric client addresses or networks such as 127.0.0.0/8.
Χρησιμοποιήστε αριθμητικές διευθύνσεις ή δίκτυα πελατών, όπως 127.0.0.0/8.

Check the client network prefix.
Ελέγξτε το πρόθεμα του δικτύου πελατών.

Network prefix
Πρόθεμα δικτύου

Choose one to eight numeric DNS listener addresses.
Επιλέξτε από μία έως οκτώ αριθμητικές διευθύνσεις ακρόασης DNS.

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
Χρησιμοποιήστε μοναδικές αριθμητικές διευθύνσεις ακρόασης IPv4 ή IPv6 χωρίς αναγνωριστικό ζώνης.

Use a DNS port from 1024 to 65535.
Χρησιμοποιήστε θύρα DNS από 1024 έως 65535.

Choose a separate metrics port from 1024 to 65535.
Επιλέξτε ξεχωριστή θύρα μετρικών από 1024 έως 65535.

Cache entries
Καταχωρίσεις κρυφής μνήμης

Enable the cache to serve stale answers.
Ενεργοποιήστε την κρυφή μνήμη για να παρέχονται ληγμένες απαντήσεις.

Stale window in seconds
Παράθυρο ληγμένων απαντήσεων σε δευτερόλεπτα

The HTTPS connection deadline must fit within the total deadline.
Η προθεσμία σύνδεσης HTTPS πρέπει να χωρά μέσα στη συνολική προθεσμία.

Parallel request delay
Καθυστέρηση παράλληλου αιτήματος

Parallel requests require a backup and a delay below the total HTTPS deadline.
Τα παράλληλα αιτήματα απαιτούν εφεδρικό πάροχο και καθυστέρηση μικρότερη από τη συνολική προθεσμία HTTPS.

Resolver settings
Ρυθμίσεις επιλυτή

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
Οι αλλαγές ισχύουν την επόμενη φορά που θα εκκινήσετε τον ενσωματωμένο επιλυτή. Το DNS του συστήματος και οι υπηρεσίες που εκτελούνται μένουν ως έχουν.

Settings section
Ενότητα ρυθμίσεων

Listeners
Ακρόαση

Upstreams
Ανάντη διακομιστές

Cache & filtering
Κρυφή μνήμη και φιλτράρισμα

Limits
Όρια

Review network and privacy changes
Ελέγξτε τις αλλαγές δικτύου και απορρήτου

Cancel
Ακύρωση

Apply settings
Εφαρμογή ρυθμίσεων

DNS listeners
Ακρόαση DNS

Listen addresses
Διευθύνσεις ακρόασης

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
Εισαγάγετε έως οκτώ διευθύνσεις IPv4 ή IPv6, χωρισμένες με κόμματα ή αλλαγές γραμμής. Χρησιμοποιήστε 127.0.0.1 ή ::1 μόνο για αυτό το Mac.

DNS port
Θύρα DNS

Enable loopback metrics
Ενεργοποίηση μετρικών τοπικού βρόχου

Metrics port
Θύρα μετρικών

Monitoring uses 127.0.0.1 and needs a separate port.
Η παρακολούθηση χρησιμοποιεί τη διεύθυνση 127.0.0.1 και χρειάζεται ξεχωριστή θύρα.

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
Ο επιλυτής μπορεί να λειτουργεί χωρίς μετρικές. Τα γραφήματα ερωτημάτων και τα σύνολα κίνησης δεν θα είναι διαθέσιμα.

Client access
Πρόσβαση πελατών

Allowed networks
Επιτρεπόμενα δίκτυα

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
Μια κενή λίστα δέχεται κάθε πελάτη που μπορεί να συνδεθεί. Εισαγάγετε έως 64 διευθύνσεις ή δίκτυα CIDR. Συμπεριλάβετε ρητά τα 127.0.0.0/8 και ::1 αν χρειάζονται πρόσβαση τοπικοί πελάτες.

Primary DNS over HTTPS
Κύριο DNS μέσω HTTPS

Primary HTTPS URL
Κύρια διεύθυνση URL HTTPS

Primary bootstrap IPs
Κύριες IP bootstrap

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
Χρησιμοποιήστε έως οκτώ IP bootstrap χωρισμένες με κόμματα για κάθε όνομα κεντρικού υπολογιστή. Η αλλαγή του κεντρικού υπολογιστή διαγράφει τις διευθύνσεις του. Αφήστε το πεδίο κενό για αριθμητικά τελικά σημεία HTTPS.

Backup provider
Εφεδρικός πάροχος

Enable failover
Ενεργοποίηση μεταγωγής στον εφεδρικό

Backup HTTPS URL
Εφεδρική διεύθυνση URL HTTPS

Backup bootstrap IPs
Εφεδρικές IP bootstrap

1–99% of the total HTTPS deadline
1–99% της συνολικής προθεσμίας HTTPS

Race a delayed backup request
Παράλληλη εκκίνηση καθυστερημένου εφεδρικού αιτήματος

Parallel request delay (ms)
Καθυστέρηση παράλληλου αιτήματος (ms)

Below the total HTTPS deadline
Μικρότερη από τη συνολική προθεσμία HTTPS

Both providers may receive the same query. Choose providers with compatible policies.
Και οι δύο πάροχοι μπορεί να λάβουν το ίδιο ερώτημα. Επιλέξτε παρόχους με συμβατές πολιτικές.

Transport and privacy
Μεταφορά και απόρρητο

Prefer HTTP/3 with fallback
Προτίμηση HTTP/3 με εναλλακτική

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
Μη διαθέσιμο: η libcurl συστήματος αυτού του Mac δεν υποστηρίζει HTTP/3. Τα αιτήματα χρησιμοποιούν HTTP/2.

Startup requires a libcurl build with HTTP/3 support.
Η εκκίνηση απαιτεί έκδοση της libcurl με υποστήριξη HTTP/3.

Pad EDNS requests
Συμπλήρωση αιτημάτων EDNS

Use transaction ID 0 for eligible requests
Χρήση αναγνωριστικού συναλλαγής 0 για τα κατάλληλα αιτήματα

Forward EDNS Client Subnet (ECS)
Προώθηση υποδικτύου πελάτη EDNS (ECS)

This can reveal a client’s network to upstream providers.
Αυτό μπορεί να αποκαλύψει το δίκτυο ενός πελάτη στους ανάντη παρόχους.

Custom CA bundle
Προσαρμοσμένο πακέτο CA

Remove
Αφαίρεση

Choose…
Επιλογή…

Choose a PEM CA bundle
Επιλέξτε πακέτο CA σε μορφή PEM

Choose a CA bundle
Επιλέξτε πακέτο CA

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
Οι επιλεγμένες αρχές πιστοποίησης ισχύουν και για τους δύο παρόχους. Η επαλήθευση ονόματος κεντρικού υπολογιστή HTTPS παραμένει ενεργή.

Optional
Προαιρετικό

Answer cache
Κρυφή μνήμη απαντήσεων

Enable cache
Ενεργοποίηση κρυφής μνήμης

Serve expired answers if upstreams fail
Παροχή ληγμένων απαντήσεων αν αποτύχουν οι ανάντη διακομιστές

Stale answer window (s)
Παράθυρο ληγμένων απαντήσεων (s)

Domain filtering
Φιλτράρισμα τομέων

Enable filtering
Ενεργοποίηση φιλτραρίσματος

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
Επιλέξτε τουλάχιστον μία λίστα αποκλεισμού. Πριν από την εφαρμογή των ρυθμίσεων μπορούν να ελεγχθούν μαζί έως 64 αρχεία.

Blocklists
Λίστες αποκλεισμού

Allowlist exceptions
Εξαιρέσεις (λίστα επιτρεπόμενων)

Block response
Απάντηση αποκλεισμού

File check interval (ms)
Διάστημα ελέγχου αρχείων (ms)

100–86400000 or 0 to disable
100–86400000 ή 0 για απενεργοποίηση

Add files…
Προσθήκη αρχείων…

Choose at most 64 policy files across both lists.
Επιλέξτε το πολύ 64 αρχεία πολιτικής συνολικά για τις δύο λίστες.

Add files to {0}
Προσθήκη αρχείων: {0}

Remove {0}
Αφαίρεση: {0}

Connections, timeouts and reply size
Συνδέσεις, χρονικά όρια και μέγεθος απάντησης

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
Τα όρια ανά πηγή ισχύουν για κάθε διεύθυνση IPv4 ή για κάθε IPv6 /64. Η προθεσμία σύνδεσης πρέπει να χωρά μέσα στη συνολική προθεσμία HTTPS.

Restore default limits
Επαναφορά προεπιλεγμένων ορίων

Checking settings…
Έλεγχος ρυθμίσεων…

Restore all defaults
Επαναφορά όλων των προεπιλογών

Defaults restored in this editor. Validate and apply to keep them.
Οι προεπιλογές επαναφέρθηκαν σε αυτό το πρόγραμμα επεξεργασίας. Επαληθεύστε και εφαρμόστε για να διατηρηθούν.

Put every resolver setting back to its built-in value. Nothing changes until you apply.
Επαναφέρει κάθε ρύθμιση του επιλυτή στην αρχική της τιμή. Τίποτα δεν αλλάζει μέχρι να εφαρμόσετε.

Validate and apply
Επαλήθευση και εφαρμογή

Background and startup
Παρασκήνιο και εκκίνηση

Keep running in the menu bar when the window closes
Συνέχιση λειτουργίας στη γραμμή μενού όταν κλείνει το παράθυρο

Start the resolver when DNSProxy opens
Εκκίνηση του επιλυτή όταν ανοίγει το DNSProxy

Open DNSProxy at login
Άνοιγμα του DNSProxy κατά τη σύνδεση

Notify me if the resolver stops or fails over
Να ειδοποιούμαι αν ο επιλυτής σταματήσει ή περάσει στον εφεδρικό

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
Το macOS δεν άλλαξε το στοιχείο σύνδεσης. Μετακινήστε το DNSProxy στις Εφαρμογές ή χρησιμοποιήστε Ρυθμίσεις συστήματος › Γενικά › Στοιχεία σύνδεσης.

Allow notifications for DNSProxy in System Settings › Notifications first.
Επιτρέψτε πρώτα τις γνωστοποιήσεις για το DNSProxy στις Ρυθμίσεις συστήματος › Γνωστοποιήσεις.

DNS port {0}
Θύρα DNS {0}

Open DNSProxy
Άνοιγμα DNSProxy

Stop resolver
Διακοπή επιλυτή

Disconnect
Αποσύνδεση

Start resolver
Εκκίνηση επιλυτή

Quit DNSProxy
Τερματισμός DNSProxy

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
Το HTTP/3 δεν είναι διαθέσιμο με τη libcurl συστήματος αυτού του Mac. Απενεργοποιήστε την επιλογή «Προτίμηση HTTP/3».

Check the settings before starting.
Ελέγξτε τις ρυθμίσεις πριν από την εκκίνηση.

Stop the session before editing.
Διακόψτε τη συνεδρία πριν από την επεξεργασία.

A session is already running.
Εκτελείται ήδη μια συνεδρία.

Check the listener and upstream settings.
Ελέγξτε τις ρυθμίσεις ακρόασης και ανάντη διακομιστή.

DNSProxy is using the backup provider
Το DNSProxy χρησιμοποιεί τον εφεδρικό πάροχο

The primary DNS provider did not answer in time.
Ο κύριος πάροχος DNS δεν απάντησε εγκαίρως.

Collect a sample before exporting.
Συλλέξτε ένα δείγμα πριν από την εξαγωγή.

The DNSProxy resolver stopped
Ο επιλυτής του DNSProxy σταμάτησε

It exited on its own. Open DNSProxy to check ports and settings.
Τερματίστηκε από μόνος του. Ανοίξτε το DNSProxy για να ελέγξετε τις θύρες και τις ρυθμίσεις.

Use port numbers from 1024 to 65535.
Χρησιμοποιήστε αριθμούς θύρας από 1024 έως 65535.

Choose different ports for DNS and metrics.
Επιλέξτε διαφορετικές θύρες για το DNS και τις μετρικές.

Use an HTTPS address without credentials, escapes, a query or a fragment.
Χρησιμοποιήστε διεύθυνση HTTPS χωρίς διαπιστευτήρια, ακολουθίες διαφυγής, ερώτημα ή τμήμα.

Leave the bootstrap field empty for a numeric upstream.
Αφήστε κενό το πεδίο bootstrap για αριθμητικό ανάντη διακομιστή.

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
Χρησιμοποιήστε έως οκτώ αριθμητικές διευθύνσεις IP χωρισμένες με κόμματα ή αφήστε κενό το bootstrap.

Sampling and appearance
Δειγματοληψία και εμφάνιση

Refresh every {0} s
Ανανέωση κάθε {0} s

Timeout {0} s
Χρονικό όριο {0} s

History · {0} samples
Ιστορικό · {0} δείγματα

Show charts
Εμφάνιση γραφημάτων

Appearance
Εμφάνιση

System
Σύστημα

Light
Φωτεινή

Dark
Σκοτεινή

Last good sample
Τελευταίο έγκυρο δείγμα

{0} s ago
πριν από {0} s

Collection
Συλλογή

Interval
Διάστημα

Waiting for baseline
Αναμονή για τιμή αναφοράς

Detected resets
Επαναφορές που εντοπίστηκαν

Start a resolver or connect to a local metrics port.
Εκκινήστε έναν επιλυτή ή συνδεθείτε σε μια τοπική θύρα μετρικών.

Sample health
Κατάσταση δειγμάτων

No fresh interval. A snapshot will identify the last sample as retained.
Δεν υπάρχει νέο διάστημα. Ένα στιγμιότυπο θα επισημάνει το τελευταίο δείγμα ως διατηρημένο.

Next launch · redacted preview
Επόμενη εκκίνηση · προεπισκόπηση με αποκρυμμένα στοιχεία

Export monitoring snapshot…
Εξαγωγή στιγμιότυπου παρακολούθησης…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
Αποθηκεύει συγκεντρωτικούς μετρητές, ρυθμούς, τιμές γραφημάτων και κατάσταση δειγμάτων ως JSON. Το αρχείο καταγραφής, η εντολή και οι διαδρομές μένουν εκτός αρχείου.

Session log
Αρχείο καταγραφής συνεδρίας

Clear
Εκκαθάριση

No events yet.
Δεν υπάρχουν ακόμη συμβάντα.

Snapshot saved.
Το στιγμιότυπο αποθηκεύτηκε.

Could not export this snapshot. Check write access and retry.
Δεν ήταν δυνατή η εξαγωγή αυτού του στιγμιότυπου. Ελέγξτε τα δικαιώματα εγγραφής και δοκιμάστε ξανά.

The bundled policy validator is unavailable.
Ο ενσωματωμένος επαληθευτής πολιτικής δεν είναι διαθέσιμος.

The bundled resolver could not check these files.
Ο ενσωματωμένος επιλυτής δεν μπόρεσε να ελέγξει αυτά τα αρχεία.

Policy validation timed out after 30 seconds.
Η επαλήθευση της πολιτικής έληξε έπειτα από 30 δευτερόλεπτα.

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
Ο επιλυτής απέρριψε αυτές τις λίστες. Ελέγξτε την πρόσβαση στα αρχεία και τη σύνταξη των τομέων. Οι ρυθμίσεις δεν άλλαξαν.

Last exit {0}
Τελευταίος κωδικός εξόδου {0}

Demo mode leaves local processes and services untouched.
Η λειτουργία επίδειξης δεν αγγίζει τις τοπικές διεργασίες και υπηρεσίες.

Resolver instance
Διεργασία επιλυτή

Choose a resolver
Επιλέξτε επιλυτή

Launched by this window
Εκκινήθηκε από αυτό το παράθυρο

PID {0} · Unavailable
PID {0} · Μη διαθέσιμο

Packaged system service
Εγκατεστημένη υπηρεσία συστήματος

Process unavailable. Check permissions or select a running resolver.
Η διεργασία δεν είναι διαθέσιμη. Ελέγξτε τα δικαιώματα ή επιλέξτε έναν επιλυτή που εκτελείται.

Select a readable resolver to inspect its resources and startup options.
Επιλέξτε έναν αναγνώσιμο επιλυτή για να εξετάσετε τους πόρους και τις επιλογές εκκίνησής του.

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
Η επιθεώρηση διεργασιών είναι μόνο για ανάγνωση. Οι ενδείξεις κίνησης ακολουθούν ανεξάρτητα τη συνδεδεμένη θύρα μετρικών.

Process ID
Αναγνωριστικό διεργασίας

Uptime
Χρόνος λειτουργίας

CPU · one core
CPU · ένας πυρήνας

Peak sampled CPU
Μέγιστη CPU στα δείγματα

Resident memory
Παραμένουσα μνήμη

Peak sampled memory
Μέγιστη μνήμη στα δείγματα

Threads
Νήματα

Startup options
Επιλογές εκκίνησης

Loopback metrics port
Θύρα μετρικών τοπικού βρόχου

Off
Ανενεργό

Other argument values are hidden for privacy.
Οι υπόλοιπες τιμές ορισμάτων αποκρύπτονται για λόγους απορρήτου.

Connect to loopback port {0}
Σύνδεση στη θύρα τοπικού βρόχου {0}

Startup arguments unavailable or unrecognized.
Τα ορίσματα εκκίνησης δεν είναι διαθέσιμα ή δεν αναγνωρίζονται.

View
Προβολή

Queries
Ερωτήματα

Queries per second
Ερωτήματα ανά δευτερόλεπτο

queries per second
ερωτήματα ανά δευτερόλεπτο

Latency
Καθυστέρηση

Latency (ms)
Καθυστέρηση (ms)

milliseconds
χιλιοστά του δευτερολέπτου

Local resolver
Τοπικός επιλυτής

Upstream HTTPS URL
Ανάντη διεύθυνση URL HTTPS

HTTPS resolver URL
Διεύθυνση URL επιλυτή HTTPS

Enter an HTTPS URL without credentials, query parameters or a fragment.
Εισαγάγετε μια διεύθυνση URL HTTPS χωρίς διαπιστευτήρια, παραμέτρους ερωτήματος ή τμήμα.

Bootstrap IP
IP bootstrap

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
Χρησιμοποιήστε έως οκτώ διευθύνσεις IP χωρισμένες με κόμματα για ένα όνομα κεντρικού υπολογιστή. Αφήστε το κενό για αριθμητικούς κεντρικούς υπολογιστές HTTPS.

Check settings. {0}
Ελέγξτε τις ρυθμίσεις. {0}

Synthetic data only
Μόνο συνθετικά δεδομένα

Run the bundled resolver with these settings (⌘R)
Εκτέλεση του ενσωματωμένου επιλυτή με αυτές τις ρυθμίσεις (⌘R)

Connect to existing resolver
Σύνδεση σε υπάρχοντα επιλυτή

Use the metrics port to monitor an existing resolver (⌘K)
Χρήση της θύρας μετρικών για παρακολούθηση υπάρχοντος επιλυτή (⌘K)

Close the demo and launch normally for live monitoring.
Κλείστε την επίδειξη και εκκινήστε κανονικά για ζωντανή παρακολούθηση.

Only the metrics port applies here. Disconnect to edit settings.
Εδώ ισχύει μόνο η θύρα μετρικών. Αποσυνδεθείτε για να επεξεργαστείτε τις ρυθμίσεις.

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
Διακόψτε για να επεξεργαστείτε τις ρυθμίσεις. Το κλείσιμο αυτού του παραθύρου αφήνει τον επιλυτή σε λειτουργία. Χρησιμοποιήστε το στοιχείο της γραμμής μενού ή τον Τερματισμό για να τον σταματήσετε.

Stop to edit settings. Closing this window also stops the resolver it started.
Διακόψτε για να επεξεργαστείτε τις ρυθμίσεις. Το κλείσιμο αυτού του παραθύρου σταματά και τον επιλυτή που εκκίνησε.

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
Η Εκκίνηση προωθεί τα κατάλληλα ερωτήματα στον πάροχο HTTPS σας. Η Σύνδεση χρησιμοποιεί μόνο τη θύρα μετρικών.

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
Τα σύνολα καλύπτουν όλη τη διάρκεια λειτουργίας του επιλυτή. Οι καταχωρίσεις κρυφής μνήμης και τα ερωτήματα σε εξέλιξη δείχνουν την τελευταία ένδειξη.

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
Η εκκίνηση ενός επιλυτή δεν αλλάζει το DNS του συστήματος. Στείλτε ερωτήματα στην τοπική του θύρα DNS για να δείτε κίνηση.

Resolver options…
Επιλογές επιλυτή…

Resume
Συνέχιση

Pause
Παύση

Sample now
Δειγματοληψία τώρα

Resolver activity
Δραστηριότητα επιλυτή

Monitor status
Κατάσταση παρακολούθησης

UDP and TCP queries received since this resolver started.
Ερωτήματα UDP και TCP που ελήφθησαν από την εκκίνηση αυτού του επιλυτή.

Queries answered from the cache.
Ερωτήματα που απαντήθηκαν από την κρυφή μνήμη.

Unexpired entries in the cache right now.
Καταχωρίσεις που βρίσκονται τώρα στην κρυφή μνήμη και δεν έχουν λήξει.

DNS over HTTPS requests sent to the upstream provider.
Αιτήματα DNS μέσω HTTPS που στάλθηκαν στον ανάντη πάροχο.

Failed upstream requests, including timeouts.
Αποτυχημένα ανάντη αιτήματα, μαζί με τις λήξεις χρονικού ορίου.

Queries currently waiting for an upstream reply.
Ερωτήματα που περιμένουν τώρα ανάντη απάντηση.

Unavailable
Μη διαθέσιμο

Latest {0}
Τελευταία τιμή: {0}

Waiting for interval data.
Αναμονή για δεδομένα διαστήματος.

Intervals: {0}
Διαστήματα: {0}

Latest
Τελευταία τιμή

Interval {0}
Διάστημα {0}

Idle
Αδρανές

Paused
Σε παύση

Demo
Επίδειξη

Ready to start
Έτοιμο για εκκίνηση

Invalid port
Μη έγκυρη θύρα

Connecting
Σύνδεση σε εξέλιξη

Invalid settings
Μη έγκυρες ρυθμίσεις

Starting
Εκκίνηση σε εξέλιξη

Launched
Εκκινήθηκε

Running
Σε λειτουργία

Connected
Συνδεδεμένο

Disconnected
Αποσυνδεδεμένο

Stopping
Διακοπή σε εξέλιξη

Stopped
Διακόπηκε

Exited
Τερματίστηκε

Start a local resolver or connect to an existing metrics listener.
Εκκινήστε έναν τοπικό επιλυτή ή συνδεθείτε σε υπάρχουσα θύρα μετρικών.

Synthetic data. No listener or DNS requests.
Συνθετικά δεδομένα. Χωρίς ακρόαση και χωρίς αιτήματα DNS.

Options validated for the next local resolver.
Οι επιλογές επαληθεύτηκαν για τον επόμενο τοπικό επιλυτή.

Use a metrics port from 1024 to 65535.
Χρησιμοποιήστε θύρα μετρικών από 1024 έως 65535.

Reading aggregate metrics from the local resolver.
Ανάγνωση συγκεντρωτικών μετρικών από τον τοπικό επιλυτή.

Reinstall the app with its matching resolver.
Εγκαταστήστε ξανά την εφαρμογή με τον αντίστοιχο επιλυτή της.

The resolver could not start. Check the app installation.
Ο επιλυτής δεν μπόρεσε να εκκινήσει. Ελέγξτε την εγκατάσταση της εφαρμογής.

Waiting for the local resolver to open its listeners.
Αναμονή μέχρι ο τοπικός επιλυτής να ανοίξει τις θύρες ακρόασης.

Metrics are disabled. Check process status in the inspector.
Οι μετρικές είναι απενεργοποιημένες. Ελέγξτε την κατάσταση της διεργασίας στον επιθεωρητή.

DNS on {0} · port {1}. System DNS unchanged.
DNS στο {0} · θύρα {1}. Το DNS του συστήματος δεν άλλαξε.

Read-only monitoring. Disconnecting leaves the resolver running.
Παρακολούθηση μόνο για ανάγνωση. Η αποσύνδεση αφήνει τον επιλυτή σε λειτουργία.

No valid metrics. Try a manual refresh.
Δεν υπάρχουν έγκυρες μετρικές. Δοκιμάστε μια χειροκίνητη ανανέωση.

No valid metrics. Check the local listener and port. Retrying.
Δεν υπάρχουν έγκυρες μετρικές. Ελέγξτε την τοπική ακρόαση και τη θύρα. Γίνεται νέα προσπάθεια.

Monitoring stopped. The existing resolver was left running.
Η παρακολούθηση σταμάτησε. Ο υπάρχων επιλυτής συνεχίζει να λειτουργεί.

Waiting for the local resolver to exit.
Αναμονή για τον τερματισμό του τοπικού επιλυτή.

The local resolver did not respond and was forced to quit.
Ο τοπικός επιλυτής δεν αποκρίθηκε και τερματίστηκε αναγκαστικά.

The local resolver has stopped.
Ο τοπικός επιλυτής σταμάτησε.

Resolver exit code {0}. Check ports and policy settings.
Κωδικός εξόδου επιλυτή {0}. Ελέγξτε τις θύρες και τις ρυθμίσεις πολιτικής.

Cache hits
Ευστοχίες κρυφής μνήμης

Upstream
Ανάντη

Failures
Αποτυχίες

In flight
Σε εξέλιξη

Overview
Επισκόπηση

Monitoring
Παρακολούθηση

Process
Διεργασία

Diagnostics
Διαγνωστικά

All
Όλα

Client p95
Πελάτης p95

Upstream p95
Ανάντη p95

Upstream connections
Ανάντη συνδέσεις

TCP connections per source
Συνδέσεις TCP ανά πηγή

Requests per source
Αιτήματα ανά πηγή

TCP idle timeout (ms)
Χρονικό όριο αδράνειας TCP (ms)

TCP read and write deadline (ms)
Προθεσμία ανάγνωσης και εγγραφής TCP (ms)

HTTPS connection deadline (ms)
Προθεσμία σύνδεσης HTTPS (ms)

Total HTTPS deadline (ms)
Συνολική προθεσμία HTTPS (ms)

UDP reply ceiling (bytes)
Ανώτατο μέγεθος απάντησης UDP (byte)

Checking…
Έλεγχος…

Not loaded
Δεν φορτώθηκε

Waiting
Σε αναμονή

Scheduled
Προγραμματισμένο

Loaded
Φορτώθηκε

Recent interval
Πρόσφατο διάστημα

Estimated latency
Εκτιμώμενη καθυστέρηση

Client DNS replies
Απαντήσεις DNS προς πελάτες

Upstream attempts
Ανάντη προσπάθειες

Upstream endpoints
Ανάντη τελικά σημεία

Mean transfer durations
Μέσες διάρκειες μεταφοράς

Cache and filtering
Κρυφή μνήμη και φιλτράρισμα

Capacity and TCP
Χωρητικότητα και TCP

Duration
Διάρκεια

Resolver uptime
Χρόνος λειτουργίας επιλυτή

Reset
Έγινε επαναφορά

Live
Ζωντανά

Baseline
Τιμή αναφοράς

All queries
Όλα τα ερωτήματα

UDP queries
Ερωτήματα UDP

TCP queries
Ερωτήματα TCP

Cache hit rate
Ποσοστό ευστοχίας κρυφής μνήμης

Upstream failure rate
Ποσοστό ανάντη αποτυχιών

Connection reuse
Επαναχρησιμοποίηση συνδέσεων

Client p50
Πελάτης p50

Client p99
Πελάτης p99

Upstream p50
Ανάντη p50

Upstream p99
Ανάντη p99

Started
Ξεκίνησαν

Completed
Ολοκληρώθηκαν

Successful
Επιτυχείς

Failed
Αποτυχημένες

Timed out
Έληξε το χρονικό όριο

Reused connections
Συνδέσεις που επαναχρησιμοποιήθηκαν

New connections
Νέες συνδέσεις

HTTP/1 replies
Απαντήσεις HTTP/1

HTTP/2 replies
Απαντήσεις HTTP/2

HTTP/3 replies
Απαντήσεις HTTP/3

Primary attempts
Προσπάθειες κύριου

Primary replies
Απαντήσεις κύριου

Primary failures
Αποτυχίες κύριου

Primary race wins
Νίκες κύριου στην κούρσα

Backup attempts
Προσπάθειες εφεδρικού

Backup replies
Απαντήσεις εφεδρικού

Backup failures
Αποτυχίες εφεδρικού

Backup race wins
Νίκες εφεδρικού στην κούρσα

Hedges started
Παράλληλα αιτήματα που ξεκίνησαν

Hedges suppressed
Παράλληλα αιτήματα που αποφεύχθηκαν

Hedges cancelled
Παράλληλα αιτήματα που ακυρώθηκαν

Queue
Ουρά

First byte
Πρώτο byte

Cache misses
Αστοχίες κρυφής μνήμης

Stale replies
Ληγμένες απαντήσεις

Satisfied queries
Ερωτήματα που εξυπηρετήθηκαν

Blocked queries
Αποκλεισμένα ερωτήματα

Blocked aliases
Αποκλεισμένα ψευδώνυμα

Coalesced UDP queries
Συγχωνευμένα ερωτήματα UDP

Deny entries
Καταχωρίσεις αποκλεισμού

Allow entries
Καταχωρίσεις επιτρεπόμενων

Policy generation
Γενιά πολιτικής

Policy age
Ηλικία πολιτικής

Policy memory
Μνήμη πολιτικής

Successful reloads
Επιτυχείς επαναφορτώσεις

Failed reloads
Αποτυχημένες επαναφορτώσεις

Active attempts
Ενεργές προσπάθειες

TCP clients
Πελάτες TCP

Overload rejections
Απορρίψεις λόγω υπερφόρτωσης

Rejected by source limit
Απορρίφθηκαν λόγω ορίου πηγής

Rejected by capacity
Απορρίφθηκαν λόγω χωρητικότητας

TCP accepted
TCP που έγιναν δεκτές

TCP closed
TCP που έκλεισαν

Idle timeouts
Λήξεις χρονικού ορίου αδράνειας

I/O timeouts
Λήξεις χρονικού ορίου Ε/Ε

Invalid queries
Μη έγκυρα ερωτήματα

Invalid replies
Μη έγκυρες απαντήσεις

Truncated replies
Περικομμένες απαντήσεις
"""#
}
