; DNSProxy setup: Italian texts for the pages and messages that dnsproxy.iss
; adds to the wizard. Inno Setup's own wizard texts come from the compiler.
; Keep the entries of every file in this folder the same;
; tests/test_windows_installer_i18n.py checks them.
[CustomMessages]
TypeFull=Interfaccia desktop e resolver
TypeCompact=Solo resolver
TypeCustom=Installazione personalizzata
ComponentCore=Resolver DNSProxy e utilità per il servizio
ComponentGui=Interfaccia desktop con runtime Python/GTK privato
RunDesktop=Apri l’interfaccia desktop di DNSProxy
GuiRuntimeInUse=Chiudi l’interfaccia desktop di DNSProxy e le utilità che usano il suo runtime privato prima di continuare.
GuiHelpersInUse=Chiudi i processi GTK privati in background e riprova.
GuiRuntimeUnknown=Impossibile verificare se il runtime desktop privato è in uso. Chiudi i processi dell’interfaccia desktop e riprova.
SwitchValue=Usa 0 o 1 per /%1.
OptionsNotWritten=Impossibile scrivere le opzioni di installazione.
PowerShellNotStarted=Impossibile avviare Windows PowerShell.
ServiceSetupFailed=Configurazione del servizio non riuscita. Controlla il registro dell’installazione e i Servizi di Windows.
ServicePageCaption=Servizio di Windows
ServicePageDescription=Scegli come eseguire DNSProxy.
ServicePageText=L’applicazione e i collegamenti del menu Start vengono sempre installati. Il servizio facoltativo viene eseguito in background. Le impostazioni DNS delle schede di rete restano invariate. Prova il resolver prima di indirizzare Windows verso di esso.
ServiceRegister=Registra DNSProxy come servizio di Windows
ServiceRetained=Il servizio esistente e la sua configurazione verranno mantenuti.
OptionsPageCaption=Opzioni del servizio
OptionsPageDescription=Configura il server DNS locale.
OptionsPageText=I listener sono solo locali. L’IP di bootstrap deve appartenere al provider HTTPS selezionato.
OptionPort=Porta DNS:
OptionUpstream=URL HTTPS upstream:
OptionBootstrap=IP di bootstrap numerico:
OptionIPv6=Ascolta anche sul loopback IPv6 (::1)
OptionAutoStart=Avvia automaticamente con Windows
OptionStartNow=Avvia il servizio dopo l’installazione
MetricsPageCaption=Monitoraggio del traffico locale
MetricsPageDescription=Scegli se il monitoraggio desktop può leggere questo servizio.
MetricsPageText=Le metriche sono di sola lettura e in ascolto solo su 127.0.0.1. Usa 0 per disattivare il monitoraggio. Le impostazioni di un servizio esistente vengono mantenute durante l’aggiornamento.
MetricsPort=Porta delle metriche su loopback (0 la disattiva):
DefaultFolderRequired=Installa DNSProxy nella cartella predefinita protetta di Program Files.
GuiSetupRequired=Questa installazione include l’interfaccia desktop. Usa il programma di installazione GUI con il componente desktop selezionato, oppure disinstallala prima dalle app di Windows.
ServiceSetupFailedFinish=I file di programma di DNSProxy sono stati installati, ma la configurazione del servizio di Windows non è riuscita. Controlla l’errore e il registro dell’installazione, quindi riesegui l’installazione o rimuovi DNSProxy dalle app di Windows.
