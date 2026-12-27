; DNSProxy setup: Turkish texts for the pages and messages that dnsproxy.iss
; adds to the wizard. Inno Setup's own wizard texts come from the compiler.
; Keep the entries of every file in this folder the same;
; tests/test_windows_installer_i18n.py checks them.
[CustomMessages]
TypeFull=Masaüstü arayüzü ve çözümleyici
TypeCompact=Yalnızca çözümleyici
TypeCustom=Özel kurulum
ComponentCore=DNSProxy çözümleyicisi ve hizmet araçları
ComponentGui=Özel Python/GTK çalışma ortamıyla masaüstü arayüzü
RunDesktop=DNSProxy masaüstü arayüzünü aç
GuiRuntimeInUse=Devam etmeden önce DNSProxy masaüstü arayüzünü ve onun özel çalışma ortamını kullanan araçları kapatın.
GuiHelpersInUse=Özel GTK arka plan yardımcılarını kapatıp yeniden deneyin.
GuiRuntimeUnknown=Özel masaüstü çalışma ortamının kullanımda olup olmadığı doğrulanamadı. Masaüstü işlemlerini kapatıp yeniden deneyin.
SwitchValue=/%1 için 0 veya 1 kullanın.
OptionsNotWritten=Kurulum seçenekleri yazılamıyor.
PowerShellNotStarted=Windows PowerShell başlatılamadı.
ServiceSetupFailed=Hizmet kurulumu başarısız oldu. Kurulum günlüğünü ve Windows Hizmetleri’ni inceleyin.
ServicePageCaption=Windows hizmeti
ServicePageDescription=DNSProxy’nin nasıl çalışacağını seçin.
ServicePageText=Uygulama ve Başlat menüsü kısayolları her zaman kurulur. İsteğe bağlı hizmet arka planda çalışır. Bağdaştırıcı DNS ayarları değişmez. Windows’u çözümleyiciye yönlendirmeden önce çözümleyiciyi sınayın.
ServiceRegister=DNSProxy’yi Windows hizmeti olarak kaydet
ServiceRetained=Var olan hizmet ve yapılandırması korunacak.
OptionsPageCaption=Hizmet seçenekleri
OptionsPageDescription=Yerel DNS sunucusunu yapılandırın.
OptionsPageText=Dinleyiciler yalnızca yereldir. Önyükleme IP’si seçilen HTTPS sağlayıcısına ait olmalıdır.
OptionPort=DNS portu:
OptionUpstream=HTTPS üst sunucu URL’si:
OptionBootstrap=Sayısal önyükleme IP’si:
OptionIPv6=IPv6 geri döngüsünü (::1) de dinle
OptionAutoStart=Windows ile otomatik başlat
OptionStartNow=Kurulumdan sonra hizmeti başlat
MetricsPageCaption=Yerel trafik izleme
MetricsPageDescription=Masaüstü izlemenin bu hizmeti okuyup okuyamayacağını seçin.
MetricsPageText=Metrikler salt okunurdur ve yalnızca 127.0.0.1 üzerinde dinler. İzlemeyi kapatmak için 0 kullanın. Var olan hizmetin ayarları yükseltmede korunur.
MetricsPort=Geri döngü metrik portu (0 kapatır):
DefaultFolderRequired=DNSProxy’yi korumalı varsayılan Program Files klasörüne kurun.
GuiSetupRequired=Bu kurulum masaüstü arayüzünü içeriyor. Masaüstü bileşeni seçili olarak GUI kurulumunu kullanın veya önce Windows Uygulamaları üzerinden kaldırın.
ServiceSetupFailedFinish=DNSProxy program dosyaları kuruldu, ancak Windows hizmeti kurulumu başarısız oldu. Hatayı ve kurulum günlüğünü inceleyin, ardından kurulumu yeniden çalıştırın veya DNSProxy’yi Windows Uygulamaları üzerinden kaldırın.
