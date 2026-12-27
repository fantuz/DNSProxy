"""DNSProxy desktop monitor: Greek.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
Σύστημα

Light
Φωτεινή

Dark
Σκοτεινή

DISCONNECTED
ΑΠΟΣΥΝΔΕΔΕΜΕΝΟ

STALE
ΠΑΛΑΙΑ ΔΕΔΟΜΕΝΑ

PAUSED
ΣΕ ΠΑΥΣΗ

CONNECTING
ΣΥΝΔΕΣΗ

DEMO
ΕΠΙΔΕΙΞΗ

LIVE
ΖΩΝΤΑΝΑ

Connecting…
Σύνδεση σε εξέλιξη…

Pause automatic sampling; Refresh now still takes one sample
Παύση της αυτόματης δειγματοληψίας. Η «Ανανέωση τώρα» εξακολουθεί να παίρνει ένα δείγμα

Start a separate resolver owned by this window
Εκκίνηση ξεχωριστού επιλυτή που ανήκει σε αυτό το παράθυρο

Detecting local DNSProxy
Εντοπισμός τοπικού DNSProxy

Automatic, or 9090
Αυτόματα ή 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
Διαβάζεται μόνο το 127.0.0.1:PORT/metrics. Ενεργοποιήστε ρητά τις μετρικές τοπικού βρόχου σε υπάρχουσα υπηρεσία ή χρησιμοποιήστε την «Εκκίνηση επιλυτή».

Recent interval · client replies and upstream attempts
Πρόσφατο διάστημα · απαντήσεις προς πελάτες και ανάντη προσπάθειες

Query activity
Δραστηριότητα ερωτημάτων

Waiting for the first sample
Αναμονή για το πρώτο δείγμα

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
Παρατηρούμενοι ρυθμοί ερωτημάτων ως προς τον χρόνο που πέρασε. Τα κενά χωρίζουν δειγματοληψία σε παύση ή αποτυχημένη. Δεν προστίθενται τεχνητά σημεία.

Waiting for activity history
Αναμονή για το ιστορικό δραστηριότητας

Estimated p95 · recent sampling window
Εκτιμώμενο p95 · πρόσφατο παράθυρο δειγματοληψίας

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
Εκτιμήσεις p95 από οριοθετημένες κλάσεις ιστογράμματος στο πρόσφατο παράθυρο δειγματοληψίας. Τα δεδομένα που λείπουν και οι παύσεις δημιουργούν κενά. Δεν πρόκειται για ίχνη μεμονωμένων αιτημάτων.

Waiting for timing samples
Αναμονή για δείγματα χρόνου

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
Αυτή η εφαρμογή παρακολούθησης διαβάζει τη διαθέσιμη εγγενή κατάσταση διεργασιών και υπηρεσιών και τον υπάρχοντα ακροατή /metrics τοπικού βρόχου. Δεν αλλάζει μια παρακολουθούμενη υπηρεσία ούτε το DNS του συστήματος. Η καρτέλα «Εκτέλεση επιλυτή» μπορεί να ξεκινήσει ξεχωριστή διεργασία απλού χρήστη.

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
Η δραστηριότητα εισερχόμενων ερωτημάτων συνάγεται από τις μεταβολές των μετρητών μεταξύ των δειγμάτων. Δεν είναι καταγραφή πακέτων: οι διευθύνσεις των πελατών, τα ονόματα και το περιεχόμενο των ερωτημάτων ούτε συλλέγονται ούτε εμφανίζονται.

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
Η προτίμηση έκδοσης HTTP είναι ρύθμιση εκκίνησης. Οι πραγματικοί μετρητές απαντήσεων HTTP/1, HTTP/2 και HTTP/3 δείχνουν τι χρησιμοποίησε η libcurl. Η προτίμηση του HTTP/3 δεν αποδεικνύει ότι έγινε διαπραγμάτευση HTTP/3.

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
Ο μέσος ανάντη χρόνος είναι ο μέσος όρος, σε όλη τη διάρκεια ζωής, των ολοκληρωμένων προσπαθειών μαζί με τις αποτυχίες. Τα ερωτήματα που εξυπηρετήθηκαν μετρούν τις πλήρεις απαντήσεις NOERROR ή NXDOMAIN που γράφτηκαν στις υποδοχές των πελατών. Εξαιρούνται οι περικομμένες απαντήσεις, τα άλλα σφάλματα DNS και οι αποκλεισμοί της τοπικής πολιτικής. Οι προσπάθειες, τα ερωτήματα πελατών, τα συγχωνευμένα ερωτήματα και οι ευστοχίες κρυφής μνήμης έχουν διαφορετικούς παρονομαστές.

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
Τα byte κίνησης και η ταχύτητα των διεπαφών του συστήματος δεν παρέχονται από τον δαίμονα. Δεν εκτιμώνται από το πλήθος των ερωτημάτων. Μια μη διαθέσιμη μετρική εμφανίζεται ως παύλα και όχι ως μηδέν.

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
Η παύση περνά σε δειγματοληψία κατ’ απαίτηση με την «Ανανέωση τώρα». Η αυτόματη δειγματοληψία σταματά επίσης όσο το παράθυρο δεν εμφανίζεται. Το κλείσιμο της εφαρμογής σταματά τον επιλυτή που εκκίνησε. Οι εξωτερικοί δαίμονες και υπηρεσίες συνεχίζουν να λειτουργούν.

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
Χρησιμοποιήστε τον επιλογέα διεργασίας όταν εκτελούνται πολλοί επιλυτές. Η κατάσταση της υπηρεσίας διαβάζεται ανεξάρτητα από τον διαχειριστή υπηρεσιών της πλατφόρμας και δεν αλλάζει ποτέ τον δαίμονα. Αν τα μεταδεδομένα της διεργασίας είναι περιορισμένα, το --metrics-port PORT προσφέρει παρακολούθηση μόνο της κίνησης, χωρίς δικαιώματα root και χωρίς συναγόμενες ρυθμίσεις εκκίνησης.

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
Τα εκατοστημόρια είναι εκτιμήσεις με παρεμβολή από οριοθετημένες κλάσεις ιστογράμματος στα πρόσφατα δείγματα. Οι χρόνοι πελάτη περιλαμβάνουν πλήρεις απαντήσεις UDP/TCP, ευστοχίες κρυφής μνήμης, αποκλεισμούς πολιτικής και σφάλματα DNS. Οι χρόνοι προσπαθειών περιλαμβάνουν τις ολοκληρωμένες αποτυχίες αλλά όχι τις ακυρωμένες χαμένες κούρσες. Δεν συλλέγεται αρχείο καταγραφής ερωτημάτων. Η παύλα σημαίνει ανεπαρκή δείγματα ή παλαιότερο δαίμονα χωρίς ιστογράμματα. «πάνω από το εύρος» σημαίνει την τελευταία κλάση χωρίς όριο.

Sampling every {0} s · Read only
Δειγματοληψία κάθε {0} s · Μόνο ανάγνωση

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
Οι τιμές του πρόσφατου διαστήματος χρησιμοποιούν τις μεταβολές μεταξύ διαδοχικών επιτυχημένων δειγμάτων. Οι λόγοι σε αδράνεια και οι μη υποστηριζόμενες μετρικές εμφανίζονται ως παύλα. Οι τιμές χωρητικότητας και πολιτικής περιγράφουν το τελευταίο δείγμα. Τα σύνολα της επισκόπησης περιγράφουν τη διάρκεια ζωής του δαίμονα.

Export DNSProxy monitoring snapshot
Εξαγωγή στιγμιότυπου παρακολούθησης DNSProxy

Save
Αποθήκευση

Cancel
Ακύρωση

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
Η επιλογή «Σύστημα» ακολουθεί την προτίμηση θέματος του GTK. Σε Windows και macOS το GTK ίσως να μη διαβάζει τη ρύθμιση του λειτουργικού συστήματος. Επιλέξτε εκεί Φωτεινή ή Σκοτεινή. Η επιλογή αποθηκεύεται για αυτόν τον λογαριασμό χρήστη.

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
Η λήξη χρονικού ορίου διατηρεί τα τελευταία στατιστικά και τα επισημαίνει ως παλαιά. Οι μέγιστες τιμές δειγμάτων ανήκουν στον επιλεγμένο επιλυτή σε αυτή τη συνεδρία της εφαρμογής. Τα ακριβή μέγιστα καθυστέρησης ανήκουν στη διάρκεια ζωής του δαίμονα. Η αλλαγή του διαστήματος ανανέωσης αλλάζει τον μέσο όρο των ρυθμών και τις μέγιστες τιμές δειγμάτων.

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
Εκκινήστε ξεχωριστό επιλυτή ως ο χρήστης της επιφάνειας εργασίας σας. Η διακοπή και το κλείσιμο αφορούν μόνο τον επιλυτή που εκκίνησε αυτό το παράθυρο. Οι υπάρχουσες υπηρεσίες και το DNS του συστήματος μένουν ως έχουν.

Preview a validated command; URL credentials and query values are hidden
Προεπισκόπηση επαληθευμένης εντολής. Τα διαπιστευτήρια των URL και οι τιμές ερωτήματος αποκρύπτονται

Options validated · Start launches a new GUI-owned resolver
Οι επιλογές επαληθεύτηκαν · η «Εκκίνηση» ξεκινά νέο επιλυτή της εφαρμογής

Resolver diagnostics
Διαγνωστικά επιλυτή

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
Πρόσφατη έξοδος επιλυτή που εκκίνησε αυτό το παράθυρο. Το αρχείο καταγραφής έχει όριο. Τα διαπιστευτήρια των URL και οι τιμές ερωτήματος αποκρύπτονται. Τα αρχεία καταγραφής εξωτερικών υπηρεσιών διατηρούν τα δικαιώματα του λειτουργικού συστήματος.

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
Αποθηκεύει συγκεντρωτικές μετρικές και ενδείξεις πόρων ως JSON. Εξαιρούνται τα URL, τα ορίσματα εκκίνησης, οι διαδρομές αρχείων και τα αρχεία καταγραφής του επιλυτή.

Aggregate metrics only
Μόνο συγκεντρωτικές μετρικές

No GUI-owned resolver has been started
Δεν έχει εκκινηθεί επιλυτής της εφαρμογής

Starting the selected resolver…
Εκκίνηση του επιλεγμένου επιλυτή…

Started PID {0} · waiting for readiness
Το PID {0} εκκινήθηκε · αναμονή ετοιμότητας

Stopping the GUI-owned resolver…
Διακοπή του επιλυτή της εφαρμογής…

Disconnected · last values retained
Αποσυνδεδεμένο · διατηρούνται οι τελευταίες τιμές

Connect to a loopback metrics port to resume monitoring
Συνδεθείτε σε θύρα μετρικών τοπικού βρόχου για να συνεχιστεί η παρακολούθηση

Reading the selected instance
Ανάγνωση της επιλεγμένης διεργασίας

PID {0} · DNS port {1} · metrics {2}
PID {0} · θύρα DNS {1} · μετρικές {2}

On demand
Κατ’ απαίτηση

Every {0} s
Κάθε {0} s

{0} · Last good traffic sample {1} s ago
{0} · Τελευταίο έγκυρο δείγμα κίνησης πριν από {1} s

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
Ρυθμίσεις εκκίνησης μόνο για ανάγνωση. Οι επιλογές που παραλείπονται χρησιμοποιούν τις τρέχουσες προεπιλογές του κώδικα C. Δεν είναι μετρήσεις της μεταφοράς που συμφωνήθηκε ούτε της δυναμικής κατάστασης της πολιτικής.

DNSProxy · Desktop monitor
DNSProxy · Παρακολούθηση επιφάνειας εργασίας

Pause
Παύση

Refresh now
Ανανέωση τώρα

Resolver options…
Επιλογές επιλυτή…

Start resolver
Εκκίνηση επιλυτή

Stop launched resolver
Διακοπή του επιλυτή που εκκινήθηκε

Demo mode · resolver launch is disabled
Λειτουργία επίδειξης · η εκκίνηση επιλυτή είναι απενεργοποιημένη

Ready · options apply to the next GUI-owned resolver
Έτοιμο · οι επιλογές ισχύουν για τον επόμενο επιλυτή της εφαρμογής

Monitoring connection
Σύνδεση παρακολούθησης

Resolver instance
Διεργασία επιλυτή

Automatic selection
Αυτόματη επιλογή

Reconnect
Επανασύνδεση

Local metrics port
Τοπική θύρα μετρικών

Connect
Σύνδεση

Disconnect
Αποσύνδεση

DEMO · All values are synthetic. No DNS requests or listeners are created.
ΕΠΙΔΕΙΞΗ · Όλες οι τιμές είναι συνθετικές. Δεν δημιουργούνται αιτήματα DNS ούτε ακροατές.

All queries
Όλα τα ερωτήματα

QUERIES / SECOND
ΕΡΩΤΗΜΑΤΑ / ΔΕΥΤΕΡΟΛΕΠΤΟ

Latency history
Ιστορικό καθυστέρησης

Client reply p95
Απάντηση προς πελάτη p95

Upstream attempt p95
Ανάντη προσπάθεια p95

MILLISECONDS
ΧΙΛΙΟΣΤΑ ΤΟΥ ΔΕΥΤΕΡΟΛΕΠΤΟΥ

Estimated latency · last 60 sampling intervals
Εκτιμώμενη καθυστέρηση · τελευταία 60 διαστήματα δειγματοληψίας

DNS traffic
Κίνηση DNS

Cache and filtering
Κρυφή μνήμη και φιλτράρισμα

DoH upstream
Ανάντη DoH

Daemon load
Φορτίο δαίμονα

Overview
Επισκόπηση

Waiting for a readable DNSProxy process…
Αναμονή για αναγνώσιμη διεργασία DNSProxy…

Startup options
Επιλογές εκκίνησης

How to read this
Πώς διαβάζονται αυτά τα δεδομένα

Saved for this user account.
Αποθηκεύτηκε για αυτόν τον λογαριασμό χρήστη.

Could not save this choice; it applies to this session only.
Δεν ήταν δυνατή η αποθήκευση αυτής της επιλογής. Ισχύει μόνο για αυτή τη συνεδρία.

Sample health
Κατάσταση δειγμάτων

Completed upstream attempts · recent interval
Ολοκληρωμένες ανάντη προσπάθειες · πρόσφατο διάστημα

Client DNS replies · recent interval
Απαντήσεις DNS προς πελάτες · πρόσφατο διάστημα

Endpoints and transfer phases · recent interval
Τελικά σημεία και φάσεις μεταφοράς · πρόσφατο διάστημα

Cache and policy
Κρυφή μνήμη και πολιτική

Capacity and TCP
Χωρητικότητα και TCP

Monitoring
Παρακολούθηση

Collect a successful metrics sample before exporting
Συλλέξτε ένα επιτυχημένο δείγμα μετρικών πριν από την εξαγωγή

Monitor preferences · apply immediately
Προτιμήσεις παρακολούθησης · εφαρμόζονται αμέσως

Appearance
Εμφάνιση

Automatic refresh
Αυτόματη ανανέωση

Show activity chart
Εμφάνιση γραφήματος δραστηριότητας

Preferences
Προτιμήσεις

Preview command
Προεπισκόπηση εντολής

Launch resolver
Εκτέλεση επιλυτή

Stop this window's resolver before changing its startup options.
Διακόψτε τον επιλυτή αυτού του παραθύρου πριν αλλάξετε τις επιλογές εκκίνησής του.

cache
κρυφή μνήμη

filtering
φιλτράρισμα

EDNS padding
συμπλήρωση EDNS

HTTP/3 preference
προτίμηση HTTP/3

backup upstream
εφεδρικός ανάντη διακομιστής

Stop the GUI-owned resolver before applying startup options
Διακόψτε τον επιλυτή της εφαρμογής πριν εφαρμόσετε τις επιλογές εκκίνησης

Validated invocation · URL credentials and query values are hidden
Επαληθευμένη κλήση · τα διαπιστευτήρια των URL και οι τιμές ερωτήματος αποκρύπτονται

Export monitoring snapshot…
Εξαγωγή στιγμιότυπου παρακολούθησης…

Diagnostics
Διαγνωστικά

GUI-owned PID {0} · recent output retained
PID {0} της εφαρμογής · διατηρείται η πρόσφατη έξοδος

Resolver exited with status {0}
Ο επιλυτής τερματίστηκε με κατάσταση {0}

{0}; see Diagnostics
{0}. Δείτε τα Διαγνωστικά

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
Επιλέξτε θύρα μετρικών από 1 έως 65535 ή αφήστε το κενό για αυτόματη επιλογή

Resume
Συνέχιση

Traffic only · port {0}
Μόνο κίνηση · θύρα {0}

Selected PID {0} · unavailable
Επιλεγμένο PID {0} · μη διαθέσιμο

No fresh data · last values retained
Χωρίς νέα δεδομένα · διατηρούνται οι τελευταίες τιμές

Disconnected · statistics held
Αποσυνδεδεμένο · τα στατιστικά διατηρούνται

Waiting for metrics
Αναμονή για μετρικές

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}. Ενεργοποιήστε ρητά τις μετρικές τοπικού βρόχου στην υπηρεσία ή εκκινήστε ξεχωριστό επιλυτή από την «Εκτέλεση επιλυτή».

No fresh metrics · last interval retained
Χωρίς νέες μετρικές · διατηρείται το τελευταίο διάστημα

Running PID {0} · metrics responding
Το PID {0} εκτελείται · οι μετρικές αποκρίνονται

DEMO · Receiving metrics
ΕΠΙΔΕΙΞΗ · Λήψη μετρικών

Receiving metrics
Λήψη μετρικών

Traffic unavailable — last history retained
Η κίνηση δεν είναι διαθέσιμη — διατηρείται το τελευταίο ιστορικό

p95 estimates from histogram deltas · pauses and missing timings create gaps
Εκτιμήσεις p95 από μεταβολές ιστογράμματος · οι παύσεις και οι χρόνοι που λείπουν δημιουργούν κενά

Invocation values
Τιμές κλήσης

Disabled / unset
Απενεργοποιημένο / δεν έχει οριστεί

{0} samples · {1} s recorded · scale 0–{2} queries/s
{0} δείγματα · καταγράφηκαν {1} s · κλίμακα 0–{2} ερωτήματα/s

Monitor
Παρακολούθηση

GUI-owned resolver
Επιλυτής της εφαρμογής

Queries / second
Ερωτήματα / δευτερόλεπτο

Peak sampled QPS
Μέγιστο QPS στα δείγματα

Satisfied queries
Ερωτήματα που εξυπηρετήθηκαν

Mean upstream time
Μέσος ανάντη χρόνος

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
Αποτυχημένες ανάντη προσπάθειες

Cache hit ratio
Λόγος ευστοχίας κρυφής μνήμης

Reused upstream attempts
Ανάντη προσπάθειες που επαναχρησιμοποιήθηκαν

Collecting baseline
Συλλογή τιμής αναφοράς

Live interval
Ζωντανό διάστημα

Resolver counters reset · new baseline
Οι μετρητές του επιλυτή μηδενίστηκαν · νέα τιμή αναφοράς

No fresh metrics · interval unavailable
Χωρίς νέες μετρικές · το διάστημα δεν είναι διαθέσιμο

Refresh interval (seconds)
Διάστημα ανανέωσης (δευτερόλεπτα)

Metrics socket timeout (seconds)
Χρονικό όριο υποδοχής μετρικών (δευτερόλεπτα)

Chart samples
Δείγματα γραφήματος

No optional features selected
Δεν επιλέχθηκαν προαιρετικές λειτουργίες

Could not start resolver: {0}
Δεν ήταν δυνατή η εκκίνηση του επιλυτή: {0}

Resolver launch failed: {0}
Η εκκίνηση του επιλυτή απέτυχε: {0}

Traffic unavailable
Η κίνηση δεν είναι διαθέσιμη

No fresh data · chart and statistics held
Χωρίς νέα δεδομένα · το γράφημα και τα στατιστικά διατηρούνται

Waiting for the first traffic sample
Αναμονή για το πρώτο δείγμα κίνησης

Running PID {0} · traffic metrics unavailable
Το PID {0} εκτελείται · οι μετρικές κίνησης δεν είναι διαθέσιμες

DNSProxy PID {0}
DNSProxy PID {0}

Process settings unavailable
Οι ρυθμίσεις της διεργασίας δεν είναι διαθέσιμες

Collecting baseline…
Συλλογή τιμής αναφοράς…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
Οι επιλογές εκκίνησης δεν είναι διαθέσιμες για αυτή τη διεργασία. Η παρακολούθηση κίνησης εξακολουθεί να λειτουργεί μέσω των μετρικών τοπικού βρόχου.

Unrecognised arguments present: defaults may differ in this daemon version.
Υπάρχουν μη αναγνωρισμένα ορίσματα: οι προεπιλογές μπορεί να διαφέρουν σε αυτή την έκδοση του δαίμονα.

Client reply p50 / p95 / p99
Απάντηση προς πελάτη p50 / p95 / p99

Completed attempt p50 / p95 / p99
Ολοκληρωμένη προσπάθεια p50 / p95 / p99

UDP queries
Ερωτήματα UDP

TCP queries
Ερωτήματα TCP

In flight
Σε εξέλιξη

TCP clients
Πελάτες TCP

Coalesced UDP queries
Συγχωνευμένα ερωτήματα UDP

Invalid queries / responses
Μη έγκυρα ερωτήματα / απαντήσεις

Overload rejections
Απορρίψεις λόγω υπερφόρτωσης

Truncated UDP replies
Περικομμένες απαντήσεις UDP

Peak sampled in flight
Μέγιστο σε εξέλιξη στα δείγματα

Max client reply · daemon lifetime
Μέγιστη απάντηση προς πελάτη · διάρκεια ζωής δαίμονα

Cache hits / misses
Ευστοχίες / αστοχίες κρυφής μνήμης

Blocked queries / aliases
Αποκλεισμένα ερωτήματα / ψευδώνυμα

Deny / allow entries
Καταχωρίσεις αποκλεισμού / επιτρεπόμενων

Blocklist reload failures
Αποτυχίες επαναφόρτωσης λιστών αποκλεισμού

Attempts
Προσπάθειες

Successful / failed attempts
Επιτυχείς / αποτυχημένες προσπάθειες

Timeouts
Λήξεις χρονικού ορίου

Max attempt · daemon lifetime
Μέγιστη προσπάθεια · διάρκεια ζωής δαίμονα

Failed completed attempts
Αποτυχημένες ολοκληρωμένες προσπάθειες

Reused attempts / completed attempts
Προσπάθειες που επαναχρησιμοποιήθηκαν / ολοκληρωμένες προσπάθειες

HTTP/1 · HTTP/2 · HTTP/3 replies
Απαντήσεις HTTP/1 · HTTP/2 · HTTP/3

Reused requests / new connections
Αιτήματα που επαναχρησιμοποιήθηκαν / νέες συνδέσεις

Primary / backup attempts
Προσπάθειες κύριου / εφεδρικού

Parallel backups / backup wins
Παράλληλα εφεδρικά / νίκες εφεδρικού

CPU (% of one core)
CPU (% ενός πυρήνα)

Peak sampled CPU
Μέγιστη CPU στα δείγματα

Resident memory
Παραμένουσα μνήμη

Peak sampled memory
Μέγιστη μνήμη στα δείγματα

Missed traffic samples · session
Χαμένα δείγματα κίνησης · συνεδρία

Process uptime
Χρόνος λειτουργίας διεργασίας

Process ID
Αναγνωριστικό διεργασίας

Packaged system service
Εγκατεστημένη υπηρεσία συστήματος

Daemon / libcurl version
Έκδοση δαίμονα / libcurl

Built HTTP/2 · HTTP/3 support
Ενσωματωμένη υποστήριξη HTTP/2 · HTTP/3

Interval status
Κατάσταση διαστήματος

Observed interval
Παρατηρούμενο διάστημα

Last good sample age
Ηλικία τελευταίου έγκυρου δείγματος

Collection duration
Διάρκεια συλλογής

Detected resets · session
Επαναφορές που εντοπίστηκαν · συνεδρία

Completed attempts
Ολοκληρωμένες προσπάθειες

Successful attempts
Επιτυχείς προσπάθειες

Failed attempts
Αποτυχημένες προσπάθειες

Timeouts / completed attempts
Λήξεις χρονικού ορίου / ολοκληρωμένες προσπάθειες

Reused / completed attempts
Επαναχρησιμοποιήθηκαν / ολοκληρωμένες προσπάθειες

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / Άλλα

Primary attempts / replies / failures
Προσπάθειες / απαντήσεις / αποτυχίες κύριου

Backup attempts / replies / failures
Προσπάθειες / απαντήσεις / αποτυχίες εφεδρικού

Primary / backup race wins
Νίκες στην κούρσα κύριου / εφεδρικού

Hedges started / suppressed / cancelled
Παράλληλα αιτήματα που ξεκίνησαν / αποφεύχθηκαν / ακυρώθηκαν

Mean queue time
Μέσος χρόνος στην ουρά

Mean TLS time
Μέσος χρόνος TLS

Mean time to first byte
Μέσος χρόνος έως το πρώτο byte

Cache hits / misses · interval
Ευστοχίες / αστοχίες κρυφής μνήμης · διάστημα

Cache hit ratio · interval
Λόγος ευστοχίας κρυφής μνήμης · διάστημα

Live cache slots / capacity
Ενεργές θέσεις κρυφής μνήμης / χωρητικότητα

Blocked queries / aliases · interval
Αποκλεισμένα ερωτήματα / ψευδώνυμα · διάστημα

Coalesced UDP queries · interval
Συγχωνευμένα ερωτήματα UDP · διάστημα

Policy generation
Γενιά πολιτικής

Policy age
Ηλικία πολιτικής

Policy memory
Μνήμη πολιτικής

Reload successes / failures · interval
Επιτυχείς / αποτυχημένες επαναφορτώσεις · διάστημα

Active attempts / shared slots
Ενεργές προσπάθειες / κοινόχρηστες θέσεις

TCP clients / capacity
Πελάτες TCP / χωρητικότητα

Overload rejections · interval
Απορρίψεις λόγω υπερφόρτωσης · διάστημα

TCP source / capacity rejections
Απορρίψεις TCP λόγω πηγής / χωρητικότητας

TCP idle / I/O timeouts
Λήξεις χρονικού ορίου TCP αδράνειας / Ε/Ε

Resolver uptime from metrics
Χρόνος λειτουργίας επιλυτή από τις μετρικές

Monitoring snapshot exported
Το στιγμιότυπο παρακολούθησης εξήχθη

Export failed: {0}
Η εξαγωγή απέτυχε: {0}

Monitor collection failed: {0}
Η συλλογή δεδομένων παρακολούθησης απέτυχε: {0}

● {0} incoming queries since last sample
● {0} εισερχόμενα ερωτήματα από το τελευταίο δείγμα

○ Idle · no incoming queries since last sample
○ Αδρανές · κανένα εισερχόμενο ερώτημα από το τελευταίο δείγμα

On
Ενεργό

Off
Ανενεργό

Explicit
Ρητό

Default
Προεπιλογή

Choose a local file for the monitoring report
Επιλέξτε ένα τοπικό αρχείο για την αναφορά παρακολούθησης

DNS {0} · port {1}
DNS {0} · θύρα {1}

metrics {0}
μετρικές {0}

metrics disabled
μετρικές απενεργοποιημένες

Leave the bootstrap IP empty for a numeric HTTPS endpoint
Αφήστε κενή την IP bootstrap για αριθμητικό τελικό σημείο HTTPS

Use 1..8 comma-separated unscoped numeric bootstrap IPs
Χρησιμοποιήστε 1..8 αριθμητικές IP bootstrap χωρίς αναγνωριστικό ζώνης, χωρισμένες με κόμματα

DNS port for a user process
Θύρα DNS για διεργασία χρήστη

Choose the native resolver EXE, not a Windows command script
Επιλέξτε το εγγενές EXE του επιλυτή, όχι δέσμη εντολών των Windows

Choose the dnsp-modern executable
Επιλέξτε το εκτελέσιμο dnsp-modern

Choose 1..8 numeric listen addresses, one per line or separated by commas
Επιλέξτε 1..8 αριθμητικές διευθύνσεις ακρόασης, μία ανά γραμμή ή χωρισμένες με κόμματα

Metrics port
Θύρα μετρικών

Primary deadline share
Μερίδιο προθεσμίας του κύριου παρόχου

Upstream connection limit
Όριο ανάντη συνδέσεων

TCP connections per source
Συνδέσεις TCP ανά πηγή

Request slots per source
Θέσεις αιτημάτων ανά πηγή

TCP idle timeout (ms)
Χρονικό όριο αδράνειας TCP (ms)

TCP read/write deadline (ms)
Προθεσμία ανάγνωσης/εγγραφής TCP (ms)

DoH connection deadline (ms)
Προθεσμία σύνδεσης DoH (ms)

DoH total deadline (ms)
Συνολική προθεσμία DoH (ms)

UDP reply ceiling (bytes)
Ανώτατο μέγεθος απάντησης UDP (byte)

DoH connection deadline must not exceed the total deadline
Η προθεσμία σύνδεσης DoH δεν πρέπει να υπερβαίνει τη συνολική προθεσμία

Hedge delay
Καθυστέρηση παράλληλου αιτήματος

Choose at most 64 client networks
Επιλέξτε το πολύ 64 δίκτυα πελατών

Blocklist reload interval (ms)
Διάστημα επαναφόρτωσης λιστών αποκλεισμού (ms)

{0} must be {1}..{2}
Η τιμή «{0}» πρέπει να είναι στο εύρος {1}..{2}

Upstreams must be HTTPS URLs without whitespace or fragments
Οι ανάντη διακομιστές πρέπει να είναι URL HTTPS χωρίς κενά ή τμήματα

DNS and metrics ports must differ
Οι θύρες DNS και μετρικών πρέπει να διαφέρουν

Cache entries
Καταχωρίσεις κρυφής μνήμης

Serving stale answers requires the answer cache
Η παροχή ληγμένων απαντήσεων απαιτεί την κρυφή μνήμη απαντήσεων

Stale answer window (s)
Παράθυρο ληγμένων απαντήσεων (s)

Choose a different host or port for the backup upstream
Επιλέξτε διαφορετικό κεντρικό υπολογιστή ή θύρα για τον εφεδρικό ανάντη διακομιστή

Delayed parallel requests require a backup upstream
Τα καθυστερημένα παράλληλα αιτήματα απαιτούν εφεδρικό ανάντη διακομιστή

Hedge delay must be below the DoH total deadline
Η καθυστέρηση παράλληλου αιτήματος πρέπει να είναι μικρότερη από τη συνολική προθεσμία DoH

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
Τα δίκτυα πελατών είναι αριθμητικές τιμές ADDRESS ή ADDRESS/PREFIX

Choose an existing file for --blocklist
Επιλέξτε ένα υπάρχον αρχείο για το --blocklist

Blocklists and allowlists may use at most 64 files in total
Οι λίστες αποκλεισμού και επιτρεπόμενων μπορούν να χρησιμοποιούν το πολύ 64 αρχεία συνολικά

Block response must be refused, nxdomain, nodata or null
Η απάντηση αποκλεισμού πρέπει να είναι refused, nxdomain, nodata ή null

Blocklist reload interval must be 0 or 100..86400000 ms
Το διάστημα επαναφόρτωσης λιστών αποκλεισμού πρέπει να είναι 0 ή 100..86400000 ms

Choose an existing file for --ca-file
Επιλέξτε ένα υπάρχον αρχείο για το --ca-file

Policy validation timed out after 30 seconds
Η επαλήθευση της πολιτικής έληξε έπειτα από 30 δευτερόλεπτα

Policy validation exited with status {0}
Η επαλήθευση της πολιτικής τερματίστηκε με κατάσταση {0}

Choose an existing file for {0}
Επιλέξτε ένα υπάρχον αρχείο για: {0}

UDP and TCP listeners
Ακροατές UDP και TCP

Metrics listener
Ακροατής μετρικών

In-memory DNS cache
Κρυφή μνήμη DNS στη μνήμη

Serve stale answers
Παροχή ληγμένων απαντήσεων

EDNS request padding
Συμπλήρωση αιτημάτων EDNS

DoH transaction ID normalization
Κανονικοποίηση αναγνωριστικού συναλλαγής DoH

Forward client subnet (ECS)
Προώθηση υποδικτύου πελάτη (ECS)

Client allow-list
Λίστα επιτρεπόμενων πελατών

Backup upstream
Εφεδρικός ανάντη διακομιστής

Delayed parallel upstream
Καθυστερημένος παράλληλος ανάντη διακομιστής

Primary bootstrap address
Κύρια διεύθυνση bootstrap

Backup bootstrap address
Εφεδρική διεύθυνση bootstrap

Prefer HTTP/3 (with fallback)
Προτίμηση HTTP/3 (με εναλλακτική)

Custom CA bundle
Προσαρμοσμένο πακέτο CA

Domain blocklists
Λίστες αποκλεισμού τομέων

Allowlist exceptions
Εξαιρέσεις (λίστα επιτρεπόμενων)

Periodic blocklist checks
Περιοδικοί έλεγχοι λιστών αποκλεισμού

Multiple DNSProxy processes found; select one with --pid PID
Βρέθηκαν πολλές διεργασίες DNSProxy. Επιλέξτε μία με --pid PID

Service not installed
Η υπηρεσία δεν είναι εγκατεστημένη

Endpoint does not expose DNSProxy query counters
Το τελικό σημείο δεν παρέχει μετρητές ερωτημάτων DNSProxy

Metrics port must be 1..65535
Η θύρα μετρικών πρέπει να είναι στο εύρος 1..65535

Unexpected metrics content type
Μη αναμενόμενος τύπος περιεχομένου μετρικών

Multiple DNSProxy instances found. Choose one in the instance selector.
Βρέθηκαν πολλές διεργασίες DNSProxy. Επιλέξτε μία στον επιλογέα διεργασίας.

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
Οι μετρικές είναι απενεργοποιημένες. Εκκινήστε το dnsp-modern με -m PORT για ζωντανή κίνηση.

DNSProxy restarted during the sample; refresh to reconnect
Το DNSProxy επανεκκινήθηκε κατά το δείγμα. Ανανεώστε για επανασύνδεση

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
Δεν είναι δυνατή η επαλήθευση της θύρας μετρικών αυτού του PID. Παραλείψτε το --pid για παρακολούθηση μόνο της κίνησης

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
Η επιλεγμένη διεργασία δεν χρησιμοποιεί αυτή τη θύρα μετρικών. Παραλείψτε το --pid για παρακολούθηση μόνο της κίνησης

No DNSProxy process found. Start dnsp-modern, then refresh.
Δεν βρέθηκε διεργασία DNSProxy. Εκκινήστε το dnsp-modern και μετά ανανεώστε.

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
Οι ρυθμίσεις της διεργασίας δεν είναι διαθέσιμες. Εισαγάγετε τη θύρα μετρικών τοπικού βρόχου της για να παρακολουθήσετε την κίνηση.

Selected PID was reused; reopen with the new PID
Το επιλεγμένο PID χρησιμοποιήθηκε ξανά. Ανοίξτε ξανά με το νέο PID

Local listeners
Τοπικοί ακροατές

Client access
Πρόσβαση πελατών

DoH upstreams
Ανάντη διακομιστές DoH

Connection limits and deadlines
Όρια συνδέσεων και προθεσμίες

Resolver executable
Εκτελέσιμο του επιλυτή

Listen addresses (up to 8)
Διευθύνσεις ακρόασης (έως 8)

DNS port
Θύρα DNS

Enable loopback traffic metrics
Ενεργοποίηση μετρικών κίνησης τοπικού βρόχου

Allowed client networks (empty serves every source)
Επιτρεπόμενα δίκτυα πελατών (κενό: εξυπηρετείται κάθε πηγή)

Request slots per source (1–128)
Θέσεις αιτημάτων ανά πηγή (1–128)

Primary HTTPS URL
Κύρια διεύθυνση URL HTTPS

Primary bootstrap IPs
Κύριες IP bootstrap

Backup HTTPS URL
Εφεδρική διεύθυνση URL HTTPS

Backup bootstrap IPs
Εφεδρικές IP bootstrap

Primary deadline share (1–99%)
Μερίδιο προθεσμίας του κύριου (1–99%)

Parallel request delay (ms)
Καθυστέρηση παράλληλου αιτήματος (ms)

Enable backup upstream
Ενεργοποίηση εφεδρικού ανάντη διακομιστή

Delay and race backup requests
Καθυστέρηση και παράλληλη εκκίνηση εφεδρικών αιτημάτων

Prefer HTTP/3 with fallback
Προτίμηση HTTP/3 με εναλλακτική

Pad EDNS requests
Συμπλήρωση αιτημάτων EDNS

Forward client subnet (ECS) to the upstream
Προώθηση υποδικτύου πελάτη (ECS) στον ανάντη διακομιστή

Use transaction ID 0 for eligible DoH requests
Χρήση αναγνωριστικού συναλλαγής 0 για τα κατάλληλα αιτήματα DoH

Stale answer window (1–259200 s)
Παράθυρο ληγμένων απαντήσεων (1–259200 s)

Blocklist files (one per line)
Αρχεία λιστών αποκλεισμού (ένα ανά γραμμή)

Allowlist files (one per line)
Αρχεία λιστών επιτρεπόμενων (ένα ανά γραμμή)

Block response (refused / nxdomain / nodata / null)
Απάντηση αποκλεισμού (refused / nxdomain / nodata / null)

File check interval (ms; 0 disables)
Διάστημα ελέγχου αρχείων (ms, το 0 το απενεργοποιεί)

Enable DNS cache
Ενεργοποίηση κρυφής μνήμης DNS

Answer from expired cache entries when upstreams fail
Απάντηση από ληγμένες καταχωρίσεις κρυφής μνήμης όταν αποτυγχάνουν οι ανάντη διακομιστές

Enable domain filtering
Ενεργοποίηση φιλτραρίσματος τομέων

Upstream connections (1–16)
Ανάντη συνδέσεις (1–16)

TCP connections per source (1–128)
Συνδέσεις TCP ανά πηγή (1–128)

UDP reply ceiling (512–4096 bytes)
Ανώτατο μέγεθος απάντησης UDP (512–4096 byte)

Checking policy files with the resolver…
Έλεγχος των αρχείων πολιτικής με τον επιλυτή…

Select {0}
Επιλογή: {0}

Select
Επιλογή

DNSProxy · Resolver options
DNSProxy · Επιλογές επιλυτή

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
Οι ρυθμίσεις ισχύουν για τον επόμενο επιλυτή που θα εκκινήσει αυτό το παράθυρο. Οι υπάρχουσες υπηρεσίες και το DNS των προσαρμογέων μένουν ως έχουν.

Reset changes
Αναίρεση αλλαγών

Close
Κλείσιμο

Validate and apply
Επαλήθευση και εφαρμογή

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
Τα αποθηκευμένα διαπιστευτήρια, οι παράμετροι ερωτήματος και τα τμήματα αποκρύπτονται. Αν το πεδίο μείνει ως έχει, διατηρείται το αρχικό πλήρες URL. Η επεξεργασία του αντικαθιστά αυτό το URL.

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
Μία αριθμητική τιμή ADDRESS ή ADDRESS/PREFIX ανά γραμμή (έως 64). Όταν οριστεί, ο τοπικός βρόχος δεν εννοείται: προσθέστε τα 127.0.0.0/8 και ::1 για να διατηρήσετε τους τοπικούς πελάτες.

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
Χρησιμοποιείται μόνο με εφεδρικό ανάντη διακομιστή. Μεγαλύτερο ποσοστό αφήνει λιγότερο χρόνο στον εφεδρικό μετά από αργή προσπάθεια του κύριου.

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
Εισαγάγετε έως οκτώ αριθμητικές IP χωρισμένες με κόμματα. Η αλλαγή του ονόματος κεντρικού υπολογιστή του παρόχου διαγράφει την προηγούμενη λίστα, εκτός αν έχει τροποποιηθεί.

One complete file path per line. Spaces are part of the path; Browse appends a file.
Μία πλήρης διαδρομή αρχείου ανά γραμμή. Τα κενά είναι μέρος της διαδρομής. Η «Αναζήτηση» προσθέτει ένα αρχείο.

One numeric IPv4 or IPv6 address per line; commas are also accepted.
Μία αριθμητική διεύθυνση IPv4 ή IPv6 ανά γραμμή. Γίνονται δεκτά και τα κόμματα.

Browse…
Αναζήτηση…
"""
