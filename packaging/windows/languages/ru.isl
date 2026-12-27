; DNSProxy setup: Russian texts for the pages and messages that dnsproxy.iss
; adds to the wizard. Inno Setup's own wizard texts come from the compiler.
; Keep the entries of every file in this folder the same;
; tests/test_windows_installer_i18n.py checks them.
[CustomMessages]
TypeFull=Интерфейс рабочего стола и резолвер
TypeCompact=Только резолвер
TypeCustom=Выборочная установка
ComponentCore=Резолвер DNSProxy и утилиты для службы
ComponentGui=Интерфейс рабочего стола с собственной средой выполнения Python/GTK
RunDesktop=Открыть интерфейс рабочего стола DNSProxy
GuiRuntimeInUse=Прежде чем продолжить, закройте интерфейс рабочего стола DNSProxy и утилиты, использующие его собственную среду выполнения.
GuiHelpersInUse=Закройте собственные фоновые процессы GTK и повторите попытку.
GuiRuntimeUnknown=Не удалось проверить, используется ли собственная среда выполнения рабочего стола. Закройте процессы интерфейса рабочего стола и повторите попытку.
SwitchValue=Укажите 0 или 1 для /%1.
OptionsNotWritten=Не удаётся записать параметры установки.
PowerShellNotStarted=Не удалось запустить Windows PowerShell.
ServiceSetupFailed=Не удалось настроить службу. Проверьте журнал установки и службы Windows.
ServicePageCaption=Служба Windows
ServicePageDescription=Выберите способ запуска DNSProxy.
ServicePageText=Приложение и ярлыки в меню «Пуск» устанавливаются всегда. Необязательная служба работает в фоновом режиме. Настройки DNS сетевых адаптеров не меняются. Проверьте резолвер, прежде чем направлять на него Windows.
ServiceRegister=Зарегистрировать DNSProxy как службу Windows
ServiceRetained=Существующая служба и её конфигурация будут сохранены.
OptionsPageCaption=Параметры службы
OptionsPageDescription=Настройте локальный DNS-сервер.
OptionsPageText=Прослушивание ведётся только локально. Bootstrap-IP должен принадлежать выбранному провайдеру HTTPS.
OptionPort=Порт DNS:
OptionUpstream=URL вышестоящего сервера HTTPS:
OptionBootstrap=Числовой bootstrap-IP:
OptionIPv6=Также прослушивать loopback IPv6 (::1)
OptionAutoStart=Запускать автоматически вместе с Windows
OptionStartNow=Запустить службу после установки
MetricsPageCaption=Мониторинг локального трафика
MetricsPageDescription=Выберите, может ли мониторинг на рабочем столе читать данные этой службы.
MetricsPageText=Метрики доступны только для чтения и только на 127.0.0.1. Укажите 0, чтобы отключить мониторинг. При обновлении настройки существующей службы сохраняются.
MetricsPort=Порт метрик на loopback (0 — отключить):
DefaultFolderRequired=Установите DNSProxy в защищённую папку по умолчанию в Program Files.
GuiSetupRequired=Эта установка включает интерфейс рабочего стола. Используйте установщик с GUI, выбрав компонент рабочего стола, или сначала удалите её через «Приложения» Windows.
ServiceSetupFailedFinish=Программные файлы DNSProxy установлены, но настроить службу Windows не удалось. Изучите ошибку и журнал установки, затем запустите установку снова или удалите DNSProxy через «Приложения» Windows.
