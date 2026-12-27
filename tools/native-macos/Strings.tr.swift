// DNSProxy native Mac app: Turkish.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let turkish = #"""
Other devices may reach your resolver. No client network restrictions are configured.
Diğer aygıtlar çözümleyicinize ulaşabilir. Yapılandırılmış bir istemci ağı kısıtlaması yok.

Other devices on the allowed networks may reach your resolver.
İzin verilen ağlardaki diğer aygıtlar çözümleyicinize ulaşabilir.

Forwarding ECS can disclose client subnet information to the provider.
ECS iletmek, istemcinin alt ağ bilgisini sağlayıcıya açabilir.

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
Gecikmeli paralel istekler, ilk deneme başarısız olmadan önce yavaş bir sorguyu iki sağlayıcıya da gönderebilir.

Failover can send the same DNS query to both providers.
Yedeğe geçiş, aynı DNS sorgusunu iki sağlayıcıya da gönderebilir.

{0} must be between {1} and {2}.
“{0}” değeri {1} ile {2} arasında olmalıdır.

Choose a readable file for each list and CA bundle.
Her liste ve CA paketi için okunabilir bir dosya seçin.

Choose at least one blocklist and at most 64 list files in total.
En az bir engelleme listesi ve toplamda en çok 64 liste dosyası seçin.

Choose a block response.
Bir engelleme yanıtı seçin.

File check interval
Dosya denetim aralığı

File checks need 0 or at least 100 ms.
Dosya denetimi için 0 veya en az 100 ms gerekir.

Use up to eight numeric bootstrap addresses.
En çok sekiz sayısal önyükleme adresi kullanın.

Check both HTTPS URLs.
Her iki HTTPS URL’sini de denetleyin.

Choose a different host or port for the backup resolver.
Yedek çözümleyici için farklı bir ana makine veya port seçin.

Primary deadline share
Birincil sağlayıcının süre payı

The client network list is too long.
İstemci ağı listesi çok uzun.

Use up to 64 client addresses or networks.
En çok 64 istemci adresi veya ağı kullanın.

Use numeric client addresses or networks such as 127.0.0.0/8.
127.0.0.0/8 gibi sayısal istemci adresleri veya ağları kullanın.

Check the client network prefix.
İstemci ağı önekini denetleyin.

Network prefix
Ağ öneki

Choose one to eight numeric DNS listener addresses.
Bir ile sekiz arasında sayısal DNS dinleme adresi seçin.

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
Kapsam belirteci içermeyen, benzersiz ve sayısal IPv4 veya IPv6 dinleme adresleri kullanın.

Use a DNS port from 1024 to 65535.
1024 ile 65535 arasında bir DNS portu kullanın.

Choose a separate metrics port from 1024 to 65535.
1024 ile 65535 arasında ayrı bir metrik portu seçin.

Cache entries
Önbellek girdileri

Enable the cache to serve stale answers.
Eskimiş yanıtları sunmak için önbelleği etkinleştirin.

Stale window in seconds
Eskimiş yanıt penceresi (saniye)

The HTTPS connection deadline must fit within the total deadline.
HTTPS bağlantı süre sınırı, toplam süre sınırının içinde kalmalıdır.

Parallel request delay
Paralel istek gecikmesi

Parallel requests require a backup and a delay below the total HTTPS deadline.
Paralel istekler bir yedek sağlayıcı ve toplam HTTPS süre sınırından kısa bir gecikme gerektirir.

Resolver settings
Çözümleyici ayarları

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
Değişiklikler, birlikte gelen çözümleyiciyi bir sonraki başlatışınızda uygulanır. Sistem DNS’i ve çalışan hizmetler değişmez.

Settings section
Ayarlar bölümü

Listeners
Dinleyiciler

Upstreams
Üst sunucular

Cache & filtering
Önbellek ve filtreleme

Limits
Sınırlar

Review network and privacy changes
Ağ ve gizlilik değişikliklerini gözden geçirin

Cancel
Vazgeç

Apply settings
Ayarları uygula

DNS listeners
DNS dinleyicileri

Listen addresses
Dinleme adresleri

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
Virgül veya yeni satırla ayrılmış en çok sekiz IPv4 veya IPv6 adresi girin. Yalnızca bu Mac için 127.0.0.1 veya ::1 kullanın.

DNS port
DNS portu

Enable loopback metrics
Geri döngü metriklerini etkinleştir

Metrics port
Metrik portu

Monitoring uses 127.0.0.1 and needs a separate port.
İzleme 127.0.0.1 adresini kullanır ve ayrı bir port gerektirir.

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
Çözümleyici metrikler olmadan çalışabilir. Sorgu grafikleri ve trafik toplamları kullanılamaz.

Client access
İstemci erişimi

Allowed networks
İzin verilen ağlar

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
Boş liste, erişebilen her istemciyi kabul eder. En çok 64 adres veya CIDR ağı girin. Yerel istemcilerin erişmesi gerekiyorsa 127.0.0.0/8 ve ::1 adreslerini açıkça ekleyin.

Primary DNS over HTTPS
Birincil HTTPS üzerinden DNS

Primary HTTPS URL
Birincil HTTPS URL’si

Primary bootstrap IPs
Birincil önyükleme IP’leri

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
Her ana makine adı için virgülle ayrılmış en çok sekiz önyükleme IP’si kullanın. Ana makineyi değiştirmek adreslerini siler. Sayısal HTTPS uç noktaları için bu alanı boş bırakın.

Backup provider
Yedek sağlayıcı

Enable failover
Yedeğe geçişi etkinleştir

Backup HTTPS URL
Yedek HTTPS URL’si

Backup bootstrap IPs
Yedek önyükleme IP’leri

1–99% of the total HTTPS deadline
Toplam HTTPS süre sınırının %1–99’u

Race a delayed backup request
Gecikmeli bir yedek isteği paralel başlat

Parallel request delay (ms)
Paralel istek gecikmesi (ms)

Below the total HTTPS deadline
Toplam HTTPS süre sınırının altında

Both providers may receive the same query. Choose providers with compatible policies.
Her iki sağlayıcı da aynı sorguyu alabilir. İlkeleri uyumlu sağlayıcılar seçin.

Transport and privacy
Aktarım ve gizlilik

Prefer HTTP/3 with fallback
HTTP/3’ü tercih et, gerekirse geri dön

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
Kullanılamıyor: bu Mac’in sistem libcurl kitaplığında HTTP/3 desteği yok. İstekler HTTP/2 kullanır.

Startup requires a libcurl build with HTTP/3 support.
Başlatma, HTTP/3 destekli bir libcurl sürümü gerektirir.

Pad EDNS requests
EDNS isteklerine dolgu ekle

Use transaction ID 0 for eligible requests
Uygun isteklerde işlem kimliği olarak 0 kullan

Forward EDNS Client Subnet (ECS)
EDNS İstemci Alt Ağını (ECS) ilet

This can reveal a client’s network to upstream providers.
Bu, bir istemcinin ağını üst sağlayıcılara açabilir.

Custom CA bundle
Özel CA paketi

Remove
Kaldır

Choose…
Seç…

Choose a PEM CA bundle
PEM biçiminde bir CA paketi seçin

Choose a CA bundle
Bir CA paketi seçin

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
Seçilen sertifika yetkilileri her iki sağlayıcı için de geçerlidir. HTTPS ana makine adı doğrulaması etkin kalır.

Optional
İsteğe bağlı

Answer cache
Yanıt önbelleği

Enable cache
Önbelleği etkinleştir

Serve expired answers if upstreams fail
Üst sunucular başarısız olursa süresi dolmuş yanıtları sun

Stale answer window (s)
Eskimiş yanıt penceresi (sn)

Domain filtering
Alan adı filtreleme

Enable filtering
Filtrelemeyi etkinleştir

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
En az bir engelleme listesi seçin. Ayarlar uygulanmadan önce en çok 64 dosya birlikte denetlenebilir.

Blocklists
Engelleme listeleri

Allowlist exceptions
İzin listesi istisnaları

Block response
Engelleme yanıtı

File check interval (ms)
Dosya denetim aralığı (ms)

100–86400000 or 0 to disable
100–86400000 veya devre dışı bırakmak için 0

Add files…
Dosya ekle…

Choose at most 64 policy files across both lists.
İki liste için toplamda en çok 64 ilke dosyası seçin.

Add files to {0}
Dosya ekle: {0}

Remove {0}
Kaldır: {0}

Connections, timeouts and reply size
Bağlantılar, zaman aşımları ve yanıt boyutu

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
Kaynak başına sınırlar her IPv4 adresine veya her IPv6 /64 ağına uygulanır. Bağlantı süre sınırı, toplam HTTPS süre sınırının içinde kalmalıdır.

Restore default limits
Varsayılan sınırları geri yükle

Checking settings…
Ayarlar denetleniyor…

Restore all defaults
Tüm varsayılanları geri yükle

Defaults restored in this editor. Validate and apply to keep them.
Varsayılanlar bu düzenleyicide geri yüklendi. Kalıcı olması için doğrulayıp uygulayın.

Put every resolver setting back to its built-in value. Nothing changes until you apply.
Her çözümleyici ayarını yerleşik değerine döndürür. Siz uygulayana kadar hiçbir şey değişmez.

Validate and apply
Doğrula ve uygula

Background and startup
Arka plan ve başlangıç

Keep running in the menu bar when the window closes
Pencere kapanınca menü çubuğunda çalışmayı sürdür

Start the resolver when DNSProxy opens
DNSProxy açılınca çözümleyiciyi başlat

Open DNSProxy at login
Oturum açılınca DNSProxy’yi aç

Notify me if the resolver stops or fails over
Çözümleyici durursa veya yedeğe geçerse bana bildir

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
macOS giriş öğesini değiştirmedi. DNSProxy’yi Uygulamalar klasörüne taşıyın veya Sistem Ayarları › Genel › Giriş Öğeleri bölümünü kullanın.

Allow notifications for DNSProxy in System Settings › Notifications first.
Önce Sistem Ayarları › Bildirimler bölümünden DNSProxy bildirimlerine izin verin.

DNS port {0}
DNS portu {0}

Open DNSProxy
DNSProxy’yi aç

Stop resolver
Çözümleyiciyi durdur

Disconnect
Bağlantıyı kes

Start resolver
Çözümleyiciyi başlat

Quit DNSProxy
DNSProxy’den çık

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
HTTP/3, bu Mac’in sistem libcurl kitaplığıyla kullanılamıyor. “HTTP/3’ü tercih et” seçeneğini kapatın.

Check the settings before starting.
Başlatmadan önce ayarları denetleyin.

Stop the session before editing.
Düzenlemeden önce oturumu durdurun.

A session is already running.
Zaten çalışan bir oturum var.

Check the listener and upstream settings.
Dinleyici ve üst sunucu ayarlarını denetleyin.

DNSProxy is using the backup provider
DNSProxy yedek sağlayıcıyı kullanıyor

The primary DNS provider did not answer in time.
Birincil DNS sağlayıcısı zamanında yanıt vermedi.

Collect a sample before exporting.
Dışa aktarmadan önce bir örnek toplayın.

The DNSProxy resolver stopped
DNSProxy çözümleyicisi durdu

It exited on its own. Open DNSProxy to check ports and settings.
Kendiliğinden kapandı. Portları ve ayarları denetlemek için DNSProxy’yi açın.

Use port numbers from 1024 to 65535.
1024 ile 65535 arasında port numaraları kullanın.

Choose different ports for DNS and metrics.
DNS ve metrikler için farklı portlar seçin.

Use an HTTPS address without credentials, escapes, a query or a fragment.
Kimlik bilgisi, kaçış dizisi, sorgu veya parça içermeyen bir HTTPS adresi kullanın.

Leave the bootstrap field empty for a numeric upstream.
Sayısal bir üst sunucu için önyükleme alanını boş bırakın.

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
Virgülle ayrılmış en çok sekiz sayısal IP adresi kullanın veya önyüklemeyi boş bırakın.

Sampling and appearance
Örnekleme ve görünüm

Refresh every {0} s
Yenileme aralığı: {0} sn

Timeout {0} s
Zaman aşımı {0} sn

History · {0} samples
Geçmiş · {0} örnek

Show charts
Grafikleri göster

Appearance
Görünüm

System
Sistem

Light
Açık

Dark
Koyu

Last good sample
Son geçerli örnek

{0} s ago
{0} sn önce

Collection
Toplama

Interval
Aralık

Waiting for baseline
Başlangıç değeri bekleniyor

Detected resets
Algılanan sıfırlamalar

Start a resolver or connect to a local metrics port.
Bir çözümleyici başlatın veya yerel bir metrik portuna bağlanın.

Sample health
Örnekleme durumu

No fresh interval. A snapshot will identify the last sample as retained.
Yeni bir aralık yok. Anlık görüntü, son örneği korunmuş olarak işaretler.

Next launch · redacted preview
Sonraki başlatma · gizlenmiş önizleme

Export monitoring snapshot…
İzleme anlık görüntüsünü dışa aktar…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
Toplu sayaçları, hızları, grafik değerlerini ve örnek durumunu JSON olarak kaydeder. Günlük, komut ve yollar dosyaya yazılmaz.

Session log
Oturum günlüğü

Clear
Temizle

No events yet.
Henüz olay yok.

Snapshot saved.
Anlık görüntü kaydedildi.

Could not export this snapshot. Check write access and retry.
Bu anlık görüntü dışa aktarılamadı. Yazma iznini denetleyip yeniden deneyin.

The bundled policy validator is unavailable.
Birlikte gelen ilke doğrulayıcı kullanılamıyor.

The bundled resolver could not check these files.
Birlikte gelen çözümleyici bu dosyaları denetleyemedi.

Policy validation timed out after 30 seconds.
İlke doğrulaması 30 saniye sonra zaman aşımına uğradı.

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
Çözümleyici bu listeleri reddetti. Dosya erişimini ve alan adı sözdizimini denetleyin. Ayarlar değişmedi.

Last exit {0}
Son çıkış kodu {0}

Demo mode leaves local processes and services untouched.
Demo modu yerel işlemlere ve hizmetlere dokunmaz.

Resolver instance
Çözümleyici örneği

Choose a resolver
Bir çözümleyici seçin

Launched by this window
Bu pencere tarafından başlatıldı

PID {0} · Unavailable
PID {0} · Kullanılamıyor

Packaged system service
Kurulu sistem hizmeti

Process unavailable. Check permissions or select a running resolver.
İşlem kullanılamıyor. İzinleri denetleyin veya çalışan bir çözümleyici seçin.

Select a readable resolver to inspect its resources and startup options.
Kaynaklarını ve başlangıç seçeneklerini incelemek için okunabilir bir çözümleyici seçin.

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
İşlem incelemesi salt okunurdur. Trafik değerleri, bağlı metrik portunu bağımsız olarak izler.

Process ID
İşlem kimliği

Uptime
Çalışma süresi

CPU · one core
CPU · tek çekirdek

Peak sampled CPU
Ölçülen en yüksek CPU

Resident memory
Yerleşik bellek

Peak sampled memory
Ölçülen en yüksek bellek

Threads
İş parçacıkları

Startup options
Başlangıç seçenekleri

Loopback metrics port
Geri döngü metrik portu

Off
Kapalı

Other argument values are hidden for privacy.
Diğer bağımsız değişken değerleri gizlilik nedeniyle gösterilmez.

Connect to loopback port {0}
Geri döngü portuna bağlan: {0}

Startup arguments unavailable or unrecognized.
Başlangıç bağımsız değişkenleri kullanılamıyor veya tanınmıyor.

View
Gösterim

Queries
Sorgular

Queries per second
Saniye başına sorgu

queries per second
saniye başına sorgu

Latency
Gecikme

Latency (ms)
Gecikme (ms)

milliseconds
milisaniye

Local resolver
Yerel çözümleyici

Upstream HTTPS URL
Üst sunucu HTTPS URL’si

HTTPS resolver URL
HTTPS çözümleyici URL’si

Enter an HTTPS URL without credentials, query parameters or a fragment.
Kimlik bilgisi, sorgu parametresi veya parça içermeyen bir HTTPS URL’si girin.

Bootstrap IP
Önyükleme IP’si

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
Bir ana makine adı için virgülle ayrılmış en çok sekiz IP adresi kullanın. Sayısal HTTPS ana makineleri için boş bırakın.

Check settings. {0}
Ayarları denetleyin. {0}

Synthetic data only
Yalnızca sentetik veri

Run the bundled resolver with these settings (⌘R)
Birlikte gelen çözümleyiciyi bu ayarlarla çalıştır (⌘R)

Connect to existing resolver
Var olan çözümleyiciye bağlan

Use the metrics port to monitor an existing resolver (⌘K)
Var olan bir çözümleyiciyi izlemek için metrik portunu kullan (⌘K)

Close the demo and launch normally for live monitoring.
Canlı izleme için demoyu kapatıp normal şekilde başlatın.

Only the metrics port applies here. Disconnect to edit settings.
Burada yalnızca metrik portu geçerlidir. Ayarları düzenlemek için bağlantıyı kesin.

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
Ayarları düzenlemek için durdurun. Bu pencereyi kapatmak çözümleyiciyi çalışır durumda bırakır; durdurmak için menü çubuğu öğesini veya Çık komutunu kullanın.

Stop to edit settings. Closing this window also stops the resolver it started.
Ayarları düzenlemek için durdurun. Bu pencereyi kapatmak, başlattığı çözümleyiciyi de durdurur.

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
Başlat, uygun sorguları HTTPS sağlayıcınıza iletir. Bağlan yalnızca metrik portunu kullanır.

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
Toplamlar çözümleyicinin tüm çalışma süresini kapsar. Önbellek girdileri ve işlemdeki sorgular son ölçümü gösterir.

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
Bir çözümleyici başlatmak sistem DNS’ini değiştirmez. Trafik görmek için yerel DNS portuna sorgu gönderin.

Resolver options…
Çözümleyici seçenekleri…

Resume
Sürdür

Pause
Duraklat

Sample now
Şimdi örnekle

Resolver activity
Çözümleyici etkinliği

Monitor status
İzleme durumu

UDP and TCP queries received since this resolver started.
Bu çözümleyici başladığından beri alınan UDP ve TCP sorguları.

Queries answered from the cache.
Önbellekten yanıtlanan sorgular.

Unexpired entries in the cache right now.
Şu anda önbellekte bulunan, süresi dolmamış girdiler.

DNS over HTTPS requests sent to the upstream provider.
Üst sağlayıcıya gönderilen HTTPS üzerinden DNS istekleri.

Failed upstream requests, including timeouts.
Zaman aşımları dahil, başarısız üst sunucu istekleri.

Queries currently waiting for an upstream reply.
Şu anda üst sunucu yanıtı bekleyen sorgular.

Unavailable
Kullanılamıyor

Latest {0}
Son değer: {0}

Waiting for interval data.
Aralık verileri bekleniyor.

Intervals: {0}
Aralık sayısı: {0}

Latest
Son değer

Interval {0}
Aralık {0}

Idle
Boşta

Paused
Duraklatıldı

Demo
Demo

Ready to start
Başlatmaya hazır

Invalid port
Geçersiz port

Connecting
Bağlanıyor

Invalid settings
Geçersiz ayarlar

Starting
Başlatılıyor

Launched
Başlatıldı

Running
Çalışıyor

Connected
Bağlı

Disconnected
Bağlantı kesildi

Stopping
Durduruluyor

Stopped
Durduruldu

Exited
Sonlandı

Start a local resolver or connect to an existing metrics listener.
Yerel bir çözümleyici başlatın veya var olan bir metrik dinleyicisine bağlanın.

Synthetic data. No listener or DNS requests.
Sentetik veri. Dinleyici veya DNS isteği yok.

Options validated for the next local resolver.
Seçenekler bir sonraki yerel çözümleyici için doğrulandı.

Use a metrics port from 1024 to 65535.
1024 ile 65535 arasında bir metrik portu kullanın.

Reading aggregate metrics from the local resolver.
Yerel çözümleyiciden toplu metrikler okunuyor.

Reinstall the app with its matching resolver.
Uygulamayı eşleşen çözümleyicisiyle yeniden kurun.

The resolver could not start. Check the app installation.
Çözümleyici başlatılamadı. Uygulama kurulumunu denetleyin.

Waiting for the local resolver to open its listeners.
Yerel çözümleyicinin dinleyicilerini açması bekleniyor.

Metrics are disabled. Check process status in the inspector.
Metrikler devre dışı. İşlem durumunu denetçide kontrol edin.

DNS on {0} · port {1}. System DNS unchanged.
DNS: {0} · port {1}. Sistem DNS’i değişmedi.

Read-only monitoring. Disconnecting leaves the resolver running.
Salt okunur izleme. Bağlantıyı kesmek çözümleyiciyi çalışır durumda bırakır.

No valid metrics. Try a manual refresh.
Geçerli metrik yok. Elle yenilemeyi deneyin.

No valid metrics. Check the local listener and port. Retrying.
Geçerli metrik yok. Yerel dinleyiciyi ve portu denetleyin. Yeniden deneniyor.

Monitoring stopped. The existing resolver was left running.
İzleme durduruldu. Var olan çözümleyici çalışmaya devam ediyor.

Waiting for the local resolver to exit.
Yerel çözümleyicinin kapanması bekleniyor.

The local resolver did not respond and was forced to quit.
Yerel çözümleyici yanıt vermedi ve kapanmaya zorlandı.

The local resolver has stopped.
Yerel çözümleyici durdu.

Resolver exit code {0}. Check ports and policy settings.
Çözümleyici çıkış kodu {0}. Portları ve ilke ayarlarını denetleyin.

Cache hits
Önbellek isabetleri

Upstream
Üst sunucu

Failures
Hatalar

In flight
İşlemde

Overview
Genel bakış

Monitoring
İzleme

Process
İşlem

Diagnostics
Tanılama

All
Tümü

Client p95
İstemci p95

Upstream p95
Üst sunucu p95

Upstream connections
Üst sunucu bağlantıları

TCP connections per source
Kaynak başına TCP bağlantısı

Requests per source
Kaynak başına istek

TCP idle timeout (ms)
TCP boşta kalma zaman aşımı (ms)

TCP read and write deadline (ms)
TCP okuma ve yazma süre sınırı (ms)

HTTPS connection deadline (ms)
HTTPS bağlantı süre sınırı (ms)

Total HTTPS deadline (ms)
Toplam HTTPS süre sınırı (ms)

UDP reply ceiling (bytes)
UDP yanıt üst sınırı (bayt)

Checking…
Denetleniyor…

Not loaded
Yüklenmedi

Waiting
Bekliyor

Scheduled
Zamanlandı

Loaded
Yüklendi

Recent interval
Son aralık

Estimated latency
Tahmini gecikme

Client DNS replies
İstemcilere DNS yanıtları

Upstream attempts
Üst sunucu denemeleri

Upstream endpoints
Üst sunucu uç noktaları

Mean transfer durations
Ortalama aktarım süreleri

Cache and filtering
Önbellek ve filtreleme

Capacity and TCP
Kapasite ve TCP

Duration
Süre

Resolver uptime
Çözümleyici çalışma süresi

Reset
Sıfırlandı

Live
Canlı

Baseline
Başlangıç değeri

All queries
Tüm sorgular

UDP queries
UDP sorguları

TCP queries
TCP sorguları

Cache hit rate
Önbellek isabet oranı

Upstream failure rate
Üst sunucu hata oranı

Connection reuse
Bağlantı yeniden kullanımı

Client p50
İstemci p50

Client p99
İstemci p99

Upstream p50
Üst sunucu p50

Upstream p99
Üst sunucu p99

Started
Başlatılan

Completed
Tamamlanan

Successful
Başarılı

Failed
Başarısız

Timed out
Zaman aşımına uğradı

Reused connections
Yeniden kullanılan bağlantılar

New connections
Yeni bağlantılar

HTTP/1 replies
HTTP/1 yanıtları

HTTP/2 replies
HTTP/2 yanıtları

HTTP/3 replies
HTTP/3 yanıtları

Primary attempts
Birincil denemeler

Primary replies
Birincil yanıtlar

Primary failures
Birincil hatalar

Primary race wins
Birincilin kazandığı yarışlar

Backup attempts
Yedek denemeler

Backup replies
Yedek yanıtlar

Backup failures
Yedek hatalar

Backup race wins
Yedeğin kazandığı yarışlar

Hedges started
Başlatılan paralel istekler

Hedges suppressed
Engellenen paralel istekler

Hedges cancelled
İptal edilen paralel istekler

Queue
Kuyruk

First byte
İlk bayt

Cache misses
Önbellek ıskaları

Stale replies
Eskimiş yanıtlar

Satisfied queries
Karşılanan sorgular

Blocked queries
Engellenen sorgular

Blocked aliases
Engellenen takma adlar

Coalesced UDP queries
Birleştirilen UDP sorguları

Deny entries
Engelleme girdileri

Allow entries
İzin girdileri

Policy generation
İlke kuşağı

Policy age
İlke yaşı

Policy memory
İlke belleği

Successful reloads
Başarılı yeniden yüklemeler

Failed reloads
Başarısız yeniden yüklemeler

Active attempts
Etkin denemeler

TCP clients
TCP istemcileri

Overload rejections
Aşırı yük retleri

Rejected by source limit
Kaynak sınırı nedeniyle reddedilen

Rejected by capacity
Kapasite nedeniyle reddedilen

TCP accepted
Kabul edilen TCP

TCP closed
Kapatılan TCP

Idle timeouts
Boşta kalma zaman aşımları

I/O timeouts
G/Ç zaman aşımları

Invalid queries
Geçersiz sorgular

Invalid replies
Geçersiz yanıtlar

Truncated replies
Kesilmiş yanıtlar
"""#
}
