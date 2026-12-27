; DNSProxy setup: Spanish texts for the pages and messages that dnsproxy.iss
; adds to the wizard. Inno Setup's own wizard texts come from the compiler.
; Keep the entries of every file in this folder the same;
; tests/test_windows_installer_i18n.py checks them.
[CustomMessages]
TypeFull=Interfaz de escritorio y resolutor
TypeCompact=Solo resolutor
TypeCustom=Instalación personalizada
ComponentCore=Resolutor DNSProxy y utilidades del servicio
ComponentGui=Interfaz de escritorio con entorno Python/GTK privado
RunDesktop=Abrir la interfaz de escritorio de DNSProxy
GuiRuntimeInUse=Cierre la interfaz de escritorio de DNSProxy y las utilidades que usan su entorno privado antes de continuar.
GuiHelpersInUse=Cierre los procesos auxiliares privados de GTK en segundo plano y vuelva a intentarlo.
GuiRuntimeUnknown=No se pudo comprobar si el entorno de escritorio privado está en uso. Cierre los procesos de la interfaz de escritorio y vuelva a intentarlo.
SwitchValue=Use 0 o 1 para /%1.
OptionsNotWritten=No se pueden escribir las opciones de instalación.
PowerShellNotStarted=No se pudo iniciar Windows PowerShell.
ServiceSetupFailed=La configuración del servicio falló. Revise el registro de instalación y los Servicios de Windows.
ServicePageCaption=Servicio de Windows
ServicePageDescription=Elija cómo ejecutar DNSProxy.
ServicePageText=La aplicación y los accesos directos del menú Inicio se instalan siempre. El servicio opcional se ejecuta en segundo plano. La configuración DNS de los adaptadores no cambia. Pruebe el resolutor antes de dirigir Windows hacia él.
ServiceRegister=Registrar DNSProxy como servicio de Windows
ServiceRetained=Se conservarán el servicio existente y su configuración.
OptionsPageCaption=Opciones del servicio
OptionsPageDescription=Configure el servidor DNS local.
OptionsPageText=La escucha es solo local. La IP de arranque debe pertenecer al proveedor HTTPS seleccionado.
OptionPort=Puerto DNS:
OptionUpstream=URL HTTPS ascendente:
OptionBootstrap=IP de arranque numérica:
OptionIPv6=Escuchar también en el bucle local IPv6 (::1)
OptionAutoStart=Iniciar automáticamente con Windows
OptionStartNow=Iniciar el servicio después de la instalación
MetricsPageCaption=Supervisión del tráfico local
MetricsPageDescription=Elija si la supervisión de escritorio puede leer este servicio.
MetricsPageText=Las métricas son de solo lectura y solo escuchan en 127.0.0.1. Use 0 para desactivar la supervisión. La configuración de un servicio existente se conserva al actualizar.
MetricsPort=Puerto de métricas en bucle local (0 lo desactiva):
DefaultFolderRequired=Instale DNSProxy en la carpeta protegida predeterminada de Program Files.
GuiSetupRequired=Esta instalación incluye la interfaz de escritorio. Use el instalador GUI con su componente de escritorio seleccionado, o desinstálela antes desde las aplicaciones de Windows.
ServiceSetupFailedFinish=Los archivos de programa de DNSProxy se instalaron, pero la configuración del servicio de Windows falló. Revise el error y el registro de instalación; después vuelva a ejecutar la instalación o quite DNSProxy desde las aplicaciones de Windows.
