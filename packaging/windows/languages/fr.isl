; DNSProxy setup: French texts for the pages and messages that dnsproxy.iss
; adds to the wizard. Inno Setup's own wizard texts come from the compiler.
; Keep the entries of every file in this folder the same;
; tests/test_windows_installer_i18n.py checks them.
[CustomMessages]
TypeFull=Interface de bureau et résolveur
TypeCompact=Résolveur uniquement
TypeCustom=Installation personnalisée
ComponentCore=Résolveur DNSProxy et utilitaires de service
ComponentGui=Interface de bureau avec environnement Python/GTK privé
RunDesktop=Ouvrir l’interface de bureau DNSProxy
GuiRuntimeInUse=Fermez l’interface de bureau DNSProxy et les utilitaires qui utilisent son environnement privé avant de continuer.
GuiHelpersInUse=Fermez les processus d’arrière-plan GTK privés, puis réessayez.
GuiRuntimeUnknown=Impossible de vérifier si l’environnement de bureau privé est en cours d’utilisation. Fermez les processus de l’interface de bureau, puis réessayez.
SwitchValue=Utilisez 0 ou 1 pour /%1.
OptionsNotWritten=Impossible d’écrire les options d’installation.
PowerShellNotStarted=Impossible de démarrer Windows PowerShell.
ServiceSetupFailed=La configuration du service a échoué. Consultez le journal d’installation et les Services Windows.
ServicePageCaption=Service Windows
ServicePageDescription=Choisissez comment exécuter DNSProxy.
ServicePageText=L’application et les raccourcis du menu Démarrer sont toujours installés. Le service facultatif s’exécute en arrière-plan. Les paramètres DNS des cartes réseau restent inchangés. Testez le résolveur avant de diriger Windows vers lui.
ServiceRegister=Enregistrer DNSProxy comme service Windows
ServiceRetained=Le service existant et sa configuration seront conservés.
OptionsPageCaption=Options du service
OptionsPageDescription=Configurez le serveur DNS local.
OptionsPageText=L’écoute est uniquement locale. L’IP d’amorçage doit appartenir au fournisseur HTTPS sélectionné.
OptionPort=Port DNS :
OptionUpstream=URL HTTPS en amont :
OptionBootstrap=IP d’amorçage numérique :
OptionIPv6=Écouter aussi sur la boucle locale IPv6 (::1)
OptionAutoStart=Démarrer automatiquement avec Windows
OptionStartNow=Démarrer le service après l’installation
MetricsPageCaption=Surveillance du trafic local
MetricsPageDescription=Choisissez si la surveillance de bureau peut lire ce service.
MetricsPageText=Les métriques sont en lecture seule et ne sont exposées que sur 127.0.0.1. Utilisez 0 pour désactiver la surveillance. Les paramètres d’un service existant sont conservés lors d’une mise à niveau.
MetricsPort=Port de métriques en boucle locale (0 pour désactiver) :
DefaultFolderRequired=Installez DNSProxy dans le dossier protégé par défaut de Program Files.
GuiSetupRequired=Cette installation comprend l’interface de bureau. Utilisez le programme d’installation GUI en sélectionnant son composant de bureau, ou désinstallez-la d’abord depuis les applications Windows.
ServiceSetupFailedFinish=Les fichiers de programme de DNSProxy ont été installés, mais la configuration du service Windows a échoué. Consultez l’erreur et le journal d’installation, puis relancez l’installation ou supprimez DNSProxy depuis les applications Windows.
