"""DNSProxy desktop monitor: Turkish.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
Sistem

Light
Açık

Dark
Koyu

DISCONNECTED
BAĞLANTI KESİK

STALE
ESKİ VERİ

PAUSED
DURAKLATILDI

CONNECTING
BAĞLANIYOR

DEMO
DEMO

LIVE
CANLI

Connecting…
Bağlanıyor…

Pause automatic sampling; Refresh now still takes one sample
Otomatik örneklemeyi duraklat; “Şimdi yenile” yine de bir örnek alır

Start a separate resolver owned by this window
Bu pencereye ait ayrı bir çözümleyici başlat

Detecting local DNSProxy
Yerel DNSProxy aranıyor

Automatic, or 9090
Otomatik veya 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
Yalnızca 127.0.0.1:PORT/metrics okunur. Var olan bir hizmette geri döngü metriklerini açıkça etkinleştirin veya “Çözümleyiciyi başlat” seçeneğini kullanın.

Recent interval · client replies and upstream attempts
Son aralık · istemci yanıtları ve üst sunucu denemeleri

Query activity
Sorgu etkinliği

Waiting for the first sample
İlk örnek bekleniyor

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
Geçen süreye göre gözlenen sorgu hızları. Boşluklar duraklatılan veya başarısız olan örneklemeyi ayırır; yapay nokta eklenmez.

Waiting for activity history
Etkinlik geçmişi bekleniyor

Estimated p95 · recent sampling window
Tahmini p95 · son örnekleme penceresi

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
Son örnekleme penceresindeki sınırlı histogram kovalarından p95 tahminleri. Eksik veriler ve duraklatmalar boşluk oluşturur; bunlar tek tek istek izleri değildir.

Waiting for timing samples
Süre örnekleri bekleniyor

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
Bu izleyici, kullanılabilen yerel işlem ve hizmet durumunu ve var olan geri döngü /metrics dinleyicisini okur. İzlenen bir hizmeti veya sistem DNS’ini değiştirmez. “Çözümleyiciyi çalıştır” sekmesi sıradan kullanıcı olarak ayrı bir işlem başlatabilir.

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
Gelen sorgu etkinliği, örnekler arasındaki sayaç değişimlerinden çıkarılır. Bu bir paket yakalama değildir: istemci adresleri, sorgu adları ve sorgu içerikleri ne toplanır ne de gösterilir.

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
HTTP sürümü tercihi bir başlangıç ayarıdır. Gerçek HTTP/1, HTTP/2 ve HTTP/3 yanıt sayaçları libcurl’ün ne kullandığını gösterir; HTTP/3’ü tercih etmek HTTP/3’ün kararlaştırıldığını kanıtlamaz.

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
Ortalama üst sunucu süresi, başarısızlar dahil tamamlanan denemelerin ömür boyu ortalamasıdır. Karşılanan sorgular, istemci soketlerine yazılan eksiksiz NOERROR veya NXDOMAIN yanıtlarını sayar; kesilmiş yanıtlar, diğer DNS hataları ve yerel ilke engelleri sayılmaz. Denemelerin, istemci sorgularının, birleştirilen sorguların ve önbellek isabetlerinin paydaları farklıdır.

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
Trafik baytları ve sistem arayüzü hızı arka plan hizmeti tarafından sunulmaz. Sorgu sayılarından tahmin edilmez. Kullanılamayan bir metrik sıfır yerine çizgiyle gösterilir.

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
Duraklatma, “Şimdi yenile” ile isteğe bağlı örneklemeye geçer. Pencere görüntülenmediğinde otomatik yoklama da durur. Arayüzü kapatmak onun başlattığı çözümleyiciyi durdurur; dış hizmetler çalışmaya devam eder.

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
Birden çok çözümleyici çalışıyorsa örnek seçiciyi kullanın. Hizmet durumu platformun hizmet yöneticisinden bağımsız olarak okunur ve arka plan hizmetini hiçbir zaman değiştirmez. İşlem bilgileri kısıtlıysa --metrics-port PORT, root yetkisi veya tahmin edilen başlangıç ayarları olmadan yalnızca trafik izlemesi sunar.

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
Yüzdelikler, son örneklerdeki sınırlı histogram kovalarından ara değerlemeyle elde edilen tahminlerdir. İstemci süreleri eksiksiz UDP/TCP yanıtlarını, önbellek isabetlerini, ilke engellerini ve DNS hatalarını içerir. Deneme süreleri tamamlanan başarısızlıkları içerir, iptal edilen kaybeden yarışları içermez. Sorgu günlüğü toplanmaz. Çizgi, yetersiz örnek veya histogramsız eski bir sürüm demektir; “aralığın üstü” son sınırsız kovayı belirtir.

Sampling every {0} s · Read only
Örnekleme aralığı: {0} sn · Salt okunur

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
Son aralık değerleri, art arda gelen başarılı örnekler arasındaki değişimleri kullanır. Boştaki oranlar ve desteklenmeyen metrikler çizgi olarak görünür. Kapasite ve ilke değerleri son örneği, genel bakış toplamları ise arka plan hizmetinin ömrünü anlatır.

Export DNSProxy monitoring snapshot
DNSProxy izleme anlık görüntüsünü dışa aktar

Save
Kaydet

Cancel
Vazgeç

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
“Sistem”, GTK tema tercihini izler. Windows ve macOS üzerinde GTK işletim sisteminin ayarını okumayabilir; orada Açık veya Koyu seçin. Seçim bu kullanıcı hesabı için kaydedilir.

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
Zaman aşımı son istatistikleri korur ve eski olarak işaretler. Ölçülen en yüksek değerler bu arayüz oturumunda seçilen çözümleyiciye, kesin gecikme en yüksekleri ise arka plan hizmetinin ömrüne aittir. Yenileme aralığını değiştirmek hız ortalamasını ve ölçülen en yüksek değerleri değiştirir.

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
Masaüstü kullanıcınız olarak ayrı bir çözümleyici başlatın. Durdurma ve kapatma yalnızca bu pencerenin başlattığı çözümleyiciyi etkiler. Var olan hizmetler ve sistem DNS’i değişmez.

Preview a validated command; URL credentials and query values are hidden
Doğrulanmış bir komutun önizlemesi; URL kimlik bilgileri ve sorgu değerleri gizlenir

Options validated · Start launches a new GUI-owned resolver
Seçenekler doğrulandı · “Başlat” arayüze ait yeni bir çözümleyici başlatır

Resolver diagnostics
Çözümleyici tanılaması

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
Bu pencerenin başlattığı bir çözümleyicinin son çıktısı. Günlük sınırlıdır; URL kimlik bilgileri ve sorgu değerleri gizlenir. Dış hizmet günlükleri işletim sistemi izinlerini korur.

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
Toplu metrikleri ve kaynak ölçümlerini JSON olarak kaydeder. URL’ler, başlangıç bağımsız değişkenleri, dosya yolları ve çözümleyici günlükleri dahil edilmez.

Aggregate metrics only
Yalnızca toplu metrikler

No GUI-owned resolver has been started
Arayüze ait bir çözümleyici başlatılmadı

Starting the selected resolver…
Seçilen çözümleyici başlatılıyor…

Started PID {0} · waiting for readiness
PID {0} başlatıldı · hazır olması bekleniyor

Stopping the GUI-owned resolver…
Arayüze ait çözümleyici durduruluyor…

Disconnected · last values retained
Bağlantı kesildi · son değerler korundu

Connect to a loopback metrics port to resume monitoring
İzlemeyi sürdürmek için bir geri döngü metrik portuna bağlanın

Reading the selected instance
Seçilen örnek okunuyor

PID {0} · DNS port {1} · metrics {2}
PID {0} · DNS portu {1} · metrikler {2}

On demand
İsteğe bağlı

Every {0} s
{0} sn’de bir

{0} · Last good traffic sample {1} s ago
{0} · Son geçerli trafik örneği {1} sn önce

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
Salt okunur başlangıç ayarları. Belirtilmeyen seçenekler C kodundaki geçerli varsayılanları kullanır; bunlar kararlaştırılan aktarımın veya değişken ilke durumunun ölçümleri değildir.

DNSProxy · Desktop monitor
DNSProxy · Masaüstü izleyici

Pause
Duraklat

Refresh now
Şimdi yenile

Resolver options…
Çözümleyici seçenekleri…

Start resolver
Çözümleyiciyi başlat

Stop launched resolver
Başlatılan çözümleyiciyi durdur

Demo mode · resolver launch is disabled
Demo modu · çözümleyici başlatma devre dışı

Ready · options apply to the next GUI-owned resolver
Hazır · seçenekler arayüze ait bir sonraki çözümleyiciye uygulanır

Monitoring connection
İzleme bağlantısı

Resolver instance
Çözümleyici örneği

Automatic selection
Otomatik seçim

Reconnect
Yeniden bağlan

Local metrics port
Yerel metrik portu

Connect
Bağlan

Disconnect
Bağlantıyı kes

DEMO · All values are synthetic. No DNS requests or listeners are created.
DEMO · Tüm değerler sentetiktir. DNS isteği veya dinleyici oluşturulmaz.

All queries
Tüm sorgular

QUERIES / SECOND
SORGU / SANİYE

Latency history
Gecikme geçmişi

Client reply p95
İstemci yanıtı p95

Upstream attempt p95
Üst sunucu denemesi p95

MILLISECONDS
MİLİSANİYE

Estimated latency · last 60 sampling intervals
Tahmini gecikme · son 60 örnekleme aralığı

DNS traffic
DNS trafiği

Cache and filtering
Önbellek ve filtreleme

DoH upstream
DoH üst sunucusu

Daemon load
Arka plan hizmeti yükü

Overview
Genel bakış

Waiting for a readable DNSProxy process…
Okunabilir bir DNSProxy işlemi bekleniyor…

Startup options
Başlangıç seçenekleri

How to read this
Bu veriler nasıl okunur

Saved for this user account.
Bu kullanıcı hesabı için kaydedildi.

Could not save this choice; it applies to this session only.
Bu seçim kaydedilemedi; yalnızca bu oturum için geçerlidir.

Sample health
Örnekleme durumu

Completed upstream attempts · recent interval
Tamamlanan üst sunucu denemeleri · son aralık

Client DNS replies · recent interval
İstemcilere DNS yanıtları · son aralık

Endpoints and transfer phases · recent interval
Uç noktalar ve aktarım aşamaları · son aralık

Cache and policy
Önbellek ve ilke

Capacity and TCP
Kapasite ve TCP

Monitoring
İzleme

Collect a successful metrics sample before exporting
Dışa aktarmadan önce başarılı bir metrik örneği toplayın

Monitor preferences · apply immediately
İzleyici tercihleri · hemen uygulanır

Appearance
Görünüm

Automatic refresh
Otomatik yenileme

Show activity chart
Etkinlik grafiğini göster

Preferences
Tercihler

Preview command
Komutu önizle

Launch resolver
Çözümleyiciyi çalıştır

Stop this window's resolver before changing its startup options.
Başlangıç seçeneklerini değiştirmeden önce bu pencerenin çözümleyicisini durdurun.

cache
önbellek

filtering
filtreleme

EDNS padding
EDNS dolgusu

HTTP/3 preference
HTTP/3 tercihi

backup upstream
yedek üst sunucu

Stop the GUI-owned resolver before applying startup options
Başlangıç seçeneklerini uygulamadan önce arayüze ait çözümleyiciyi durdurun

Validated invocation · URL credentials and query values are hidden
Doğrulanmış çağrı · URL kimlik bilgileri ve sorgu değerleri gizlenir

Export monitoring snapshot…
İzleme anlık görüntüsünü dışa aktar…

Diagnostics
Tanılama

GUI-owned PID {0} · recent output retained
Arayüze ait PID {0} · son çıktı korundu

Resolver exited with status {0}
Çözümleyici {0} durumuyla sonlandı

{0}; see Diagnostics
{0}; Tanılama bölümüne bakın

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
1 ile 65535 arasında bir metrik portu seçin veya otomatik seçim için boş bırakın

Resume
Sürdür

Traffic only · port {0}
Yalnızca trafik · port {0}

Selected PID {0} · unavailable
Seçilen PID {0} · kullanılamıyor

No fresh data · last values retained
Yeni veri yok · son değerler korundu

Disconnected · statistics held
Bağlantı kesildi · istatistikler tutuluyor

Waiting for metrics
Metrikler bekleniyor

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}. Hizmette geri döngü metriklerini açıkça etkinleştirin veya “Çözümleyiciyi çalıştır” sekmesinden ayrı bir çözümleyici başlatın.

No fresh metrics · last interval retained
Yeni metrik yok · son aralık korundu

Running PID {0} · metrics responding
PID {0} çalışıyor · metrikler yanıt veriyor

DEMO · Receiving metrics
DEMO · Metrikler alınıyor

Receiving metrics
Metrikler alınıyor

Traffic unavailable — last history retained
Trafik kullanılamıyor — son geçmiş korundu

p95 estimates from histogram deltas · pauses and missing timings create gaps
Histogram değişimlerinden p95 tahminleri · duraklatmalar ve eksik süreler boşluk oluşturur

Invocation values
Çağrı değerleri

Disabled / unset
Devre dışı / ayarlanmamış

{0} samples · {1} s recorded · scale 0–{2} queries/s
{0} örnek · {1} sn kaydedildi · ölçek 0–{2} sorgu/sn

Monitor
İzleyici

GUI-owned resolver
Arayüze ait çözümleyici

Queries / second
Sorgu / saniye

Peak sampled QPS
Ölçülen en yüksek QPS

Satisfied queries
Karşılanan sorgular

Mean upstream time
Ortalama üst sunucu süresi

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
Başarısız üst sunucu denemeleri

Cache hit ratio
Önbellek isabet oranı

Reused upstream attempts
Yeniden kullanılan üst sunucu denemeleri

Collecting baseline
Başlangıç değeri toplanıyor

Live interval
Canlı aralık

Resolver counters reset · new baseline
Çözümleyici sayaçları sıfırlandı · yeni başlangıç değeri

No fresh metrics · interval unavailable
Yeni metrik yok · aralık kullanılamıyor

Refresh interval (seconds)
Yenileme aralığı (saniye)

Metrics socket timeout (seconds)
Metrik soketi zaman aşımı (saniye)

Chart samples
Grafik örnekleri

No optional features selected
İsteğe bağlı özellik seçilmedi

Could not start resolver: {0}
Çözümleyici başlatılamadı: {0}

Resolver launch failed: {0}
Çözümleyici başlatma başarısız oldu: {0}

Traffic unavailable
Trafik kullanılamıyor

No fresh data · chart and statistics held
Yeni veri yok · grafik ve istatistikler tutuluyor

Waiting for the first traffic sample
İlk trafik örneği bekleniyor

Running PID {0} · traffic metrics unavailable
PID {0} çalışıyor · trafik metrikleri kullanılamıyor

DNSProxy PID {0}
DNSProxy PID {0}

Process settings unavailable
İşlem ayarları kullanılamıyor

Collecting baseline…
Başlangıç değeri toplanıyor…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
Bu işlem için başlangıç seçenekleri kullanılamıyor. Trafik izleme geri döngü metrikleri üzerinden çalışmaya devam eder.

Unrecognised arguments present: defaults may differ in this daemon version.
Tanınmayan bağımsız değişkenler var: varsayılanlar bu sürümde farklı olabilir.

Client reply p50 / p95 / p99
İstemci yanıtı p50 / p95 / p99

Completed attempt p50 / p95 / p99
Tamamlanan deneme p50 / p95 / p99

UDP queries
UDP sorguları

TCP queries
TCP sorguları

In flight
İşlemde

TCP clients
TCP istemcileri

Coalesced UDP queries
Birleştirilen UDP sorguları

Invalid queries / responses
Geçersiz sorgular / yanıtlar

Overload rejections
Aşırı yük retleri

Truncated UDP replies
Kesilmiş UDP yanıtları

Peak sampled in flight
Ölçülen en yüksek işlemdeki sorgu

Max client reply · daemon lifetime
En uzun istemci yanıtı · hizmet ömrü

Cache hits / misses
Önbellek isabetleri / ıskaları

Blocked queries / aliases
Engellenen sorgular / takma adlar

Deny / allow entries
Engelleme / izin girdileri

Blocklist reload failures
Engelleme listesi yeniden yükleme hataları

Attempts
Denemeler

Successful / failed attempts
Başarılı / başarısız denemeler

Timeouts
Zaman aşımları

Max attempt · daemon lifetime
En uzun deneme · hizmet ömrü

Failed completed attempts
Başarısız tamamlanan denemeler

Reused attempts / completed attempts
Yeniden kullanılan denemeler / tamamlanan denemeler

HTTP/1 · HTTP/2 · HTTP/3 replies
HTTP/1 · HTTP/2 · HTTP/3 yanıtları

Reused requests / new connections
Yeniden kullanılan istekler / yeni bağlantılar

Primary / backup attempts
Birincil / yedek denemeler

Parallel backups / backup wins
Paralel yedekler / yedeğin kazandığı yarışlar

CPU (% of one core)
CPU (bir çekirdeğin %’si)

Peak sampled CPU
Ölçülen en yüksek CPU

Resident memory
Yerleşik bellek

Peak sampled memory
Ölçülen en yüksek bellek

Missed traffic samples · session
Kaçırılan trafik örnekleri · oturum

Process uptime
İşlem çalışma süresi

Process ID
İşlem kimliği

Packaged system service
Kurulu sistem hizmeti

Daemon / libcurl version
Hizmet / libcurl sürümü

Built HTTP/2 · HTTP/3 support
Derlenmiş HTTP/2 · HTTP/3 desteği

Interval status
Aralık durumu

Observed interval
Gözlenen aralık

Last good sample age
Son geçerli örneğin yaşı

Collection duration
Toplama süresi

Detected resets · session
Algılanan sıfırlamalar · oturum

Completed attempts
Tamamlanan denemeler

Successful attempts
Başarılı denemeler

Failed attempts
Başarısız denemeler

Timeouts / completed attempts
Zaman aşımları / tamamlanan denemeler

Reused / completed attempts
Yeniden kullanılan / tamamlanan denemeler

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / Diğer

Primary attempts / replies / failures
Birincil denemeler / yanıtlar / hatalar

Backup attempts / replies / failures
Yedek denemeler / yanıtlar / hatalar

Primary / backup race wins
Birincilin / yedeğin kazandığı yarışlar

Hedges started / suppressed / cancelled
Başlatılan / engellenen / iptal edilen paralel istekler

Mean queue time
Ortalama kuyruk süresi

Mean TLS time
Ortalama TLS süresi

Mean time to first byte
İlk bayta kadar ortalama süre

Cache hits / misses · interval
Önbellek isabetleri / ıskaları · aralık

Cache hit ratio · interval
Önbellek isabet oranı · aralık

Live cache slots / capacity
Dolu önbellek yuvaları / kapasite

Blocked queries / aliases · interval
Engellenen sorgular / takma adlar · aralık

Coalesced UDP queries · interval
Birleştirilen UDP sorguları · aralık

Policy generation
İlke kuşağı

Policy age
İlke yaşı

Policy memory
İlke belleği

Reload successes / failures · interval
Başarılı / başarısız yeniden yüklemeler · aralık

Active attempts / shared slots
Etkin denemeler / paylaşılan yuvalar

TCP clients / capacity
TCP istemcileri / kapasite

Overload rejections · interval
Aşırı yük retleri · aralık

TCP source / capacity rejections
Kaynak / kapasite nedeniyle TCP retleri

TCP idle / I/O timeouts
TCP boşta kalma / G/Ç zaman aşımları

Resolver uptime from metrics
Metriklere göre çözümleyici çalışma süresi

Monitoring snapshot exported
İzleme anlık görüntüsü dışa aktarıldı

Export failed: {0}
Dışa aktarma başarısız: {0}

Monitor collection failed: {0}
İzleyici veri toplama başarısız: {0}

● {0} incoming queries since last sample
● Son örnekten beri {0} gelen sorgu

○ Idle · no incoming queries since last sample
○ Boşta · son örnekten beri gelen sorgu yok

On
Açık

Off
Kapalı

Explicit
Açıkça belirtilmiş

Default
Varsayılan

Choose a local file for the monitoring report
İzleme raporu için yerel bir dosya seçin

DNS {0} · port {1}
DNS {0} · port {1}

metrics {0}
metrikler {0}

metrics disabled
metrikler devre dışı

Leave the bootstrap IP empty for a numeric HTTPS endpoint
Sayısal bir HTTPS uç noktası için önyükleme IP’sini boş bırakın

Use 1..8 comma-separated unscoped numeric bootstrap IPs
Virgülle ayrılmış, kapsam belirteci içermeyen 1..8 sayısal önyükleme IP’si kullanın

DNS port for a user process
Kullanıcı işlemi için DNS portu

Choose the native resolver EXE, not a Windows command script
Yerel çözümleyici EXE dosyasını seçin, Windows komut dosyasını değil

Choose the dnsp-modern executable
dnsp-modern yürütülebilir dosyasını seçin

Choose 1..8 numeric listen addresses, one per line or separated by commas
Satır başına bir tane veya virgülle ayrılmış 1..8 sayısal dinleme adresi seçin

Metrics port
Metrik portu

Primary deadline share
Birincil sağlayıcının süre payı

Upstream connection limit
Üst sunucu bağlantı sınırı

TCP connections per source
Kaynak başına TCP bağlantısı

Request slots per source
Kaynak başına istek yuvası

TCP idle timeout (ms)
TCP boşta kalma zaman aşımı (ms)

TCP read/write deadline (ms)
TCP okuma/yazma süre sınırı (ms)

DoH connection deadline (ms)
DoH bağlantı süre sınırı (ms)

DoH total deadline (ms)
DoH toplam süre sınırı (ms)

UDP reply ceiling (bytes)
UDP yanıt üst sınırı (bayt)

DoH connection deadline must not exceed the total deadline
DoH bağlantı süre sınırı toplam süre sınırını aşmamalıdır

Hedge delay
Paralel istek gecikmesi

Choose at most 64 client networks
En çok 64 istemci ağı seçin

Blocklist reload interval (ms)
Engelleme listesi yeniden yükleme aralığı (ms)

{0} must be {1}..{2}
“{0}” değeri {1}..{2} aralığında olmalıdır

Upstreams must be HTTPS URLs without whitespace or fragments
Üst sunucular boşluk veya parça içermeyen HTTPS URL’leri olmalıdır

DNS and metrics ports must differ
DNS ve metrik portları farklı olmalıdır

Cache entries
Önbellek girdileri

Serving stale answers requires the answer cache
Eskimiş yanıtları sunmak için yanıt önbelleği gerekir

Stale answer window (s)
Eskimiş yanıt penceresi (sn)

Choose a different host or port for the backup upstream
Yedek üst sunucu için farklı bir ana makine veya port seçin

Delayed parallel requests require a backup upstream
Gecikmeli paralel istekler bir yedek üst sunucu gerektirir

Hedge delay must be below the DoH total deadline
Paralel istek gecikmesi DoH toplam süre sınırından kısa olmalıdır

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
İstemci ağları sayısal ADDRESS veya ADDRESS/PREFIX değerleridir

Choose an existing file for --blocklist
--blocklist için var olan bir dosya seçin

Blocklists and allowlists may use at most 64 files in total
Engelleme ve izin listeleri toplamda en çok 64 dosya kullanabilir

Block response must be refused, nxdomain, nodata or null
Engelleme yanıtı refused, nxdomain, nodata veya null olmalıdır

Blocklist reload interval must be 0 or 100..86400000 ms
Engelleme listesi yeniden yükleme aralığı 0 veya 100..86400000 ms olmalıdır

Choose an existing file for --ca-file
--ca-file için var olan bir dosya seçin

Policy validation timed out after 30 seconds
İlke doğrulaması 30 saniye sonra zaman aşımına uğradı

Policy validation exited with status {0}
İlke doğrulaması {0} durumuyla sonlandı

Choose an existing file for {0}
Var olan bir dosya seçin: {0}

UDP and TCP listeners
UDP ve TCP dinleyicileri

Metrics listener
Metrik dinleyicisi

In-memory DNS cache
Bellek içi DNS önbelleği

Serve stale answers
Eskimiş yanıtları sun

EDNS request padding
EDNS istek dolgusu

DoH transaction ID normalization
DoH işlem kimliği normalleştirme

Forward client subnet (ECS)
İstemci alt ağını (ECS) ilet

Client allow-list
İstemci izin listesi

Backup upstream
Yedek üst sunucu

Delayed parallel upstream
Gecikmeli paralel üst sunucu

Primary bootstrap address
Birincil önyükleme adresi

Backup bootstrap address
Yedek önyükleme adresi

Prefer HTTP/3 (with fallback)
HTTP/3’ü tercih et (gerekirse geri dön)

Custom CA bundle
Özel CA paketi

Domain blocklists
Alan adı engelleme listeleri

Allowlist exceptions
İzin listesi istisnaları

Periodic blocklist checks
Düzenli engelleme listesi denetimleri

Multiple DNSProxy processes found; select one with --pid PID
Birden çok DNSProxy işlemi bulundu; --pid PID ile birini seçin

Service not installed
Hizmet kurulu değil

Endpoint does not expose DNSProxy query counters
Uç nokta DNSProxy sorgu sayaçlarını sunmuyor

Metrics port must be 1..65535
Metrik portu 1..65535 aralığında olmalıdır

Unexpected metrics content type
Beklenmeyen metrik içerik türü

Multiple DNSProxy instances found. Choose one in the instance selector.
Birden çok DNSProxy örneği bulundu. Örnek seçiciden birini seçin.

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
Metrikler devre dışı. Canlı trafik için dnsp-modern’i -m PORT ile başlatın.

DNSProxy restarted during the sample; refresh to reconnect
DNSProxy örnekleme sırasında yeniden başladı; yeniden bağlanmak için yenileyin

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
Bu PID’nin metrik portu doğrulanamıyor; yalnızca trafik izlemesi için --pid seçeneğini kullanmayın

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
Seçilen işlem bu metrik portunu kullanmıyor; yalnızca trafik izlemesi için --pid seçeneğini kullanmayın

No DNSProxy process found. Start dnsp-modern, then refresh.
DNSProxy işlemi bulunamadı. dnsp-modern’i başlatın, sonra yenileyin.

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
İşlem ayarları kullanılamıyor. Trafiği izlemek için geri döngü metrik portunu girin.

Selected PID was reused; reopen with the new PID
Seçilen PID yeniden kullanıldı; yeni PID ile yeniden açın

Local listeners
Yerel dinleyiciler

Client access
İstemci erişimi

DoH upstreams
DoH üst sunucuları

Connection limits and deadlines
Bağlantı sınırları ve süre sınırları

Resolver executable
Çözümleyici yürütülebilir dosyası

Listen addresses (up to 8)
Dinleme adresleri (en çok 8)

DNS port
DNS portu

Enable loopback traffic metrics
Geri döngü trafik metriklerini etkinleştir

Allowed client networks (empty serves every source)
İzin verilen istemci ağları (boşsa her kaynağa hizmet verilir)

Request slots per source (1–128)
Kaynak başına istek yuvası (1–128)

Primary HTTPS URL
Birincil HTTPS URL’si

Primary bootstrap IPs
Birincil önyükleme IP’leri

Backup HTTPS URL
Yedek HTTPS URL’si

Backup bootstrap IPs
Yedek önyükleme IP’leri

Primary deadline share (1–99%)
Birincil sağlayıcının süre payı (%1–99)

Parallel request delay (ms)
Paralel istek gecikmesi (ms)

Enable backup upstream
Yedek üst sunucuyu etkinleştir

Delay and race backup requests
Yedek istekleri gecikmeyle paralel başlat

Prefer HTTP/3 with fallback
HTTP/3’ü tercih et, gerekirse geri dön

Pad EDNS requests
EDNS isteklerine dolgu ekle

Forward client subnet (ECS) to the upstream
İstemci alt ağını (ECS) üst sunucuya ilet

Use transaction ID 0 for eligible DoH requests
Uygun DoH isteklerinde işlem kimliği olarak 0 kullan

Stale answer window (1–259200 s)
Eskimiş yanıt penceresi (1–259200 sn)

Blocklist files (one per line)
Engelleme listesi dosyaları (satır başına bir tane)

Allowlist files (one per line)
İzin listesi dosyaları (satır başına bir tane)

Block response (refused / nxdomain / nodata / null)
Engelleme yanıtı (refused / nxdomain / nodata / null)

File check interval (ms; 0 disables)
Dosya denetim aralığı (ms; 0 devre dışı bırakır)

Enable DNS cache
DNS önbelleğini etkinleştir

Answer from expired cache entries when upstreams fail
Üst sunucular başarısız olursa süresi dolmuş önbellek girdilerinden yanıtla

Enable domain filtering
Alan adı filtrelemeyi etkinleştir

Upstream connections (1–16)
Üst sunucu bağlantıları (1–16)

TCP connections per source (1–128)
Kaynak başına TCP bağlantısı (1–128)

UDP reply ceiling (512–4096 bytes)
UDP yanıt üst sınırı (512–4096 bayt)

Checking policy files with the resolver…
İlke dosyaları çözümleyiciyle denetleniyor…

Select {0}
Seç: {0}

Select
Seç

DNSProxy · Resolver options
DNSProxy · Çözümleyici seçenekleri

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
Ayarlar bu pencerenin başlattığı bir sonraki çözümleyiciye uygulanır. Var olan hizmetler ve bağdaştırıcı DNS’i değişmez.

Reset changes
Değişiklikleri geri al

Close
Kapat

Validate and apply
Doğrula ve uygula

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
Kayıtlı kimlik bilgileri, sorgu parametreleri ve parçalar gizlenir. Bu alanı değiştirmeden bırakmak özgün tam URL’yi korur; düzenlemek o URL’nin yerini alır.

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
Satır başına bir sayısal ADDRESS veya ADDRESS/PREFIX (en çok 64). Ayarlandığında geri döngü kendiliğinden dahil olmaz: yerel istemcileri korumak için 127.0.0.0/8 ve ::1 ekleyin.

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
Yalnızca yedek üst sunucuyla kullanılır. Daha büyük bir yüzde, yavaş bir birincil denemeden sonra yedeğe daha az süre bırakır.

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
Virgülle ayrılmış en çok sekiz sayısal IP girin. Sağlayıcının ana makine adını değiştirmek, düzenlenmediyse önceki listeyi siler.

One complete file path per line. Spaces are part of the path; Browse appends a file.
Satır başına bir tam dosya yolu. Boşluklar yolun parçasıdır; “Gözat” bir dosya ekler.

One numeric IPv4 or IPv6 address per line; commas are also accepted.
Satır başına bir sayısal IPv4 veya IPv6 adresi; virgül de kabul edilir.

Browse…
Gözat…
"""
