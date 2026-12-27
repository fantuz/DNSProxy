// DNSProxy native Mac app: Russian.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let russian = #"""
Other devices may reach your resolver. No client network restrictions are configured.
Другие устройства могут обращаться к вашему резолверу. Ограничения по клиентским сетям не настроены.

Other devices on the allowed networks may reach your resolver.
Другие устройства из разрешённых сетей могут обращаться к вашему резолверу.

Forwarding ECS can disclose client subnet information to the provider.
Пересылка ECS может раскрыть провайдеру сведения о подсети клиента.

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
Отложенные параллельные запросы могут отправить медленный запрос обоим провайдерам до того, как первая попытка завершится ошибкой.

Failover can send the same DNS query to both providers.
При переключении на резерв один и тот же DNS-запрос может уйти обоим провайдерам.

{0} must be between {1} and {2}.
Значение «{0}» должно быть от {1} до {2}.

Choose a readable file for each list and CA bundle.
Выберите читаемый файл для каждого списка и для набора CA.

Choose at least one blocklist and at most 64 list files in total.
Выберите хотя бы один список блокировки и не более 64 файлов списков в сумме.

Choose a block response.
Выберите ответ при блокировке.

File check interval
Интервал проверки файлов

File checks need 0 or at least 100 ms.
Для проверки файлов нужно 0 или не менее 100 мс.

Use up to eight numeric bootstrap addresses.
Используйте до восьми числовых bootstrap-адресов.

Check both HTTPS URLs.
Проверьте оба URL-адреса HTTPS.

Choose a different host or port for the backup resolver.
Выберите другой хост или порт для резервного резолвера.

Primary deadline share
Доля времени основного провайдера

The client network list is too long.
Список клиентских сетей слишком длинный.

Use up to 64 client addresses or networks.
Используйте до 64 клиентских адресов или сетей.

Use numeric client addresses or networks such as 127.0.0.0/8.
Используйте числовые клиентские адреса или сети, например 127.0.0.0/8.

Check the client network prefix.
Проверьте префикс клиентской сети.

Network prefix
Префикс сети

Choose one to eight numeric DNS listener addresses.
Выберите от одного до восьми числовых адресов прослушивания DNS.

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
Используйте уникальные числовые адреса прослушивания IPv4 или IPv6 без идентификатора зоны.

Use a DNS port from 1024 to 65535.
Используйте порт DNS от 1024 до 65535.

Choose a separate metrics port from 1024 to 65535.
Выберите отдельный порт метрик от 1024 до 65535.

Cache entries
Записи кэша

Enable the cache to serve stale answers.
Включите кэш, чтобы отдавать устаревшие ответы.

Stale window in seconds
Окно устаревших ответов в секундах

The HTTPS connection deadline must fit within the total deadline.
Предельное время HTTPS-соединения должно укладываться в общее предельное время.

Parallel request delay
Задержка параллельного запроса

Parallel requests require a backup and a delay below the total HTTPS deadline.
Для параллельных запросов нужен резервный провайдер и задержка меньше общего предельного времени HTTPS.

Resolver settings
Настройки резолвера

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
Изменения вступят в силу при следующем запуске встроенного резолвера. Системный DNS и работающие службы не меняются.

Settings section
Раздел настроек

Listeners
Прослушивание

Upstreams
Вышестоящие серверы

Cache & filtering
Кэш и фильтрация

Limits
Ограничения

Review network and privacy changes
Проверьте изменения сети и конфиденциальности

Cancel
Отменить

Apply settings
Применить настройки

DNS listeners
Прослушивание DNS

Listen addresses
Адреса прослушивания

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
Введите до восьми адресов IPv4 или IPv6 через запятую или с новой строки. Только для этого Mac используйте 127.0.0.1 или ::1.

DNS port
Порт DNS

Enable loopback metrics
Включить метрики на loopback-интерфейсе

Metrics port
Порт метрик

Monitoring uses 127.0.0.1 and needs a separate port.
Мониторинг использует 127.0.0.1, и ему нужен отдельный порт.

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
Резолвер может работать без метрик. Графики запросов и итоги по трафику будут недоступны.

Client access
Доступ клиентов

Allowed networks
Разрешённые сети

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
Пустой список принимает любого клиента, который может подключиться. Введите до 64 адресов или сетей CIDR. Явно добавьте 127.0.0.0/8 и ::1, если доступ нужен локальным клиентам.

Primary DNS over HTTPS
Основной DNS поверх HTTPS

Primary HTTPS URL
Основной URL HTTPS

Primary bootstrap IPs
Основные bootstrap-IP

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
Используйте до восьми bootstrap-IP через запятую для каждого имени хоста. При смене хоста его адреса очищаются. Для числовых конечных точек HTTPS оставьте поле пустым.

Backup provider
Резервный провайдер

Enable failover
Включить переключение на резерв

Backup HTTPS URL
Резервный URL HTTPS

Backup bootstrap IPs
Резервные bootstrap-IP

1–99% of the total HTTPS deadline
1–99 % общего предельного времени HTTPS

Race a delayed backup request
Запускать отложенный резервный запрос параллельно

Parallel request delay (ms)
Задержка параллельного запроса (мс)

Below the total HTTPS deadline
Меньше общего предельного времени HTTPS

Both providers may receive the same query. Choose providers with compatible policies.
Оба провайдера могут получить один и тот же запрос. Выбирайте провайдеров с совместимыми политиками.

Transport and privacy
Транспорт и конфиденциальность

Prefer HTTP/3 with fallback
Предпочитать HTTP/3 с откатом

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
Недоступно: системная libcurl на этом Mac не поддерживает HTTP/3. Запросы используют HTTP/2.

Startup requires a libcurl build with HTTP/3 support.
Для запуска нужна сборка libcurl с поддержкой HTTP/3.

Pad EDNS requests
Дополнять запросы EDNS

Use transaction ID 0 for eligible requests
Использовать идентификатор транзакции 0 для подходящих запросов

Forward EDNS Client Subnet (ECS)
Пересылать клиентскую подсеть EDNS (ECS)

This can reveal a client’s network to upstream providers.
Это может раскрыть сеть клиента вышестоящим провайдерам.

Custom CA bundle
Свой набор CA

Remove
Удалить

Choose…
Выбрать…

Choose a PEM CA bundle
Выберите набор CA в формате PEM

Choose a CA bundle
Выберите набор CA

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
Выбранные центры сертификации действуют для обоих провайдеров. Проверка имени хоста HTTPS остаётся включённой.

Optional
Необязательно

Answer cache
Кэш ответов

Enable cache
Включить кэш

Serve expired answers if upstreams fail
Отдавать просроченные ответы при сбое вышестоящих серверов

Stale answer window (s)
Окно устаревших ответов (с)

Domain filtering
Фильтрация доменов

Enable filtering
Включить фильтрацию

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
Выберите хотя бы один список блокировки. Перед применением настроек можно проверить вместе до 64 файлов.

Blocklists
Списки блокировки

Allowlist exceptions
Исключения (список разрешений)

Block response
Ответ при блокировке

File check interval (ms)
Интервал проверки файлов (мс)

100–86400000 or 0 to disable
100–86400000 или 0, чтобы отключить

Add files…
Добавить файлы…

Choose at most 64 policy files across both lists.
Выберите не более 64 файлов политики для обоих списков вместе.

Add files to {0}
Добавить файлы: {0}

Remove {0}
Удалить: {0}

Connections, timeouts and reply size
Соединения, тайм-ауты и размер ответа

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
Ограничения на источник действуют для каждого адреса IPv4 или каждой сети IPv6 /64. Предельное время соединения должно укладываться в общее предельное время HTTPS.

Restore default limits
Восстановить ограничения по умолчанию

Checking settings…
Проверка настроек…

Restore all defaults
Восстановить все значения по умолчанию

Defaults restored in this editor. Validate and apply to keep them.
Значения по умолчанию восстановлены в этом редакторе. Проверьте и примените, чтобы сохранить их.

Put every resolver setting back to its built-in value. Nothing changes until you apply.
Возвращает каждой настройке резолвера исходное значение. Ничего не изменится, пока вы не примените.

Validate and apply
Проверить и применить

Background and startup
Фоновая работа и запуск

Keep running in the menu bar when the window closes
Продолжать работу в строке меню после закрытия окна

Start the resolver when DNSProxy opens
Запускать резолвер при открытии DNSProxy

Open DNSProxy at login
Открывать DNSProxy при входе в систему

Notify me if the resolver stops or fails over
Уведомлять, если резолвер остановится или переключится на резерв

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
macOS не изменила объект входа. Переместите DNSProxy в папку «Программы» или откройте Системные настройки › Основные › Объекты входа.

Allow notifications for DNSProxy in System Settings › Notifications first.
Сначала разрешите уведомления DNSProxy в разделе Системные настройки › Уведомления.

DNS port {0}
Порт DNS {0}

Open DNSProxy
Открыть DNSProxy

Stop resolver
Остановить резолвер

Disconnect
Отключиться

Start resolver
Запустить резолвер

Quit DNSProxy
Завершить DNSProxy

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
HTTP/3 недоступен с системной libcurl на этом Mac. Отключите «Предпочитать HTTP/3».

Check the settings before starting.
Проверьте настройки перед запуском.

Stop the session before editing.
Остановите сеанс перед редактированием.

A session is already running.
Сеанс уже запущен.

Check the listener and upstream settings.
Проверьте настройки прослушивания и вышестоящего сервера.

DNSProxy is using the backup provider
DNSProxy использует резервного провайдера

The primary DNS provider did not answer in time.
Основной провайдер DNS не ответил вовремя.

Collect a sample before exporting.
Сделайте замер перед экспортом.

The DNSProxy resolver stopped
Резолвер DNSProxy остановился

It exited on its own. Open DNSProxy to check ports and settings.
Он завершился сам. Откройте DNSProxy, чтобы проверить порты и настройки.

Use port numbers from 1024 to 65535.
Используйте номера портов от 1024 до 65535.

Choose different ports for DNS and metrics.
Выберите разные порты для DNS и метрик.

Use an HTTPS address without credentials, escapes, a query or a fragment.
Используйте адрес HTTPS без учётных данных, экранированных символов, строки запроса и фрагмента.

Leave the bootstrap field empty for a numeric upstream.
Для числового вышестоящего сервера оставьте поле bootstrap пустым.

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
Используйте до восьми числовых IP-адресов через запятую или оставьте bootstrap пустым.

Sampling and appearance
Замеры и оформление

Refresh every {0} s
Обновлять каждые {0} с

Timeout {0} s
Тайм-аут {0} с

History · {0} samples
История · замеров: {0}

Show charts
Показывать графики

Appearance
Оформление

System
Системное

Light
Светлое

Dark
Тёмное

Last good sample
Последний успешный замер

{0} s ago
{0} с назад

Collection
Сбор данных

Interval
Интервал

Waiting for baseline
Ожидание исходного замера

Detected resets
Обнаруженные сбросы

Start a resolver or connect to a local metrics port.
Запустите резолвер или подключитесь к локальному порту метрик.

Sample health
Состояние замеров

No fresh interval. A snapshot will identify the last sample as retained.
Нового интервала нет. Снимок пометит последний замер как сохранённый.

Next launch · redacted preview
Следующий запуск · предпросмотр со скрытыми данными

Export monitoring snapshot…
Экспортировать снимок мониторинга…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
Сохраняет сводные счётчики, скорости, значения графиков и состояние замеров в JSON. Журнал, команда и пути в файл не попадают.

Session log
Журнал сеанса

Clear
Очистить

No events yet.
Событий пока нет.

Snapshot saved.
Снимок сохранён.

Could not export this snapshot. Check write access and retry.
Не удалось экспортировать этот снимок. Проверьте право записи и повторите попытку.

The bundled policy validator is unavailable.
Встроенное средство проверки политики недоступно.

The bundled resolver could not check these files.
Встроенный резолвер не смог проверить эти файлы.

Policy validation timed out after 30 seconds.
Проверка политики прервана по тайм-ауту через 30 секунд.

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
Резолвер отклонил эти списки. Проверьте доступ к файлам и синтаксис доменов. Настройки не изменены.

Last exit {0}
Последний код завершения {0}

Demo mode leaves local processes and services untouched.
Демонстрационный режим не затрагивает локальные процессы и службы.

Resolver instance
Экземпляр резолвера

Choose a resolver
Выберите резолвер

Launched by this window
Запущен из этого окна

PID {0} · Unavailable
PID {0} · Недоступно

Packaged system service
Установленная системная служба

Process unavailable. Check permissions or select a running resolver.
Процесс недоступен. Проверьте права или выберите работающий резолвер.

Select a readable resolver to inspect its resources and startup options.
Выберите читаемый резолвер, чтобы просмотреть его ресурсы и параметры запуска.

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
Просмотр процессов работает только на чтение. Показатели трафика независимо следуют за подключённым портом метрик.

Process ID
Идентификатор процесса

Uptime
Время работы

CPU · one core
CPU · одно ядро

Peak sampled CPU
Пиковая загрузка CPU за замеры

Resident memory
Резидентная память

Peak sampled memory
Пиковая память за замеры

Threads
Потоки

Startup options
Параметры запуска

Loopback metrics port
Порт метрик на loopback

Off
Выключено

Other argument values are hidden for privacy.
Остальные значения аргументов скрыты ради конфиденциальности.

Connect to loopback port {0}
Подключиться к loopback-порту {0}

Startup arguments unavailable or unrecognized.
Аргументы запуска недоступны или не распознаны.

View
Вид

Queries
Запросы

Queries per second
Запросов в секунду

queries per second
запросов в секунду

Latency
Задержка

Latency (ms)
Задержка (мс)

milliseconds
миллисекунды

Local resolver
Локальный резолвер

Upstream HTTPS URL
URL вышестоящего HTTPS-сервера

HTTPS resolver URL
URL резолвера HTTPS

Enter an HTTPS URL without credentials, query parameters or a fragment.
Введите URL HTTPS без учётных данных, параметров запроса и фрагмента.

Bootstrap IP
Bootstrap-IP

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
Используйте до восьми IP-адресов через запятую для имени хоста. Для числовых хостов HTTPS оставьте поле пустым.

Check settings. {0}
Проверьте настройки. {0}

Synthetic data only
Только синтетические данные

Run the bundled resolver with these settings (⌘R)
Запустить встроенный резолвер с этими настройками (⌘R)

Connect to existing resolver
Подключиться к работающему резолверу

Use the metrics port to monitor an existing resolver (⌘K)
Использовать порт метрик для наблюдения за работающим резолвером (⌘K)

Close the demo and launch normally for live monitoring.
Закройте демонстрацию и запустите приложение обычным образом для реального мониторинга.

Only the metrics port applies here. Disconnect to edit settings.
Здесь действует только порт метрик. Отключитесь, чтобы изменить настройки.

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
Остановите, чтобы изменить настройки. После закрытия этого окна резолвер продолжит работу; остановить его можно через значок в строке меню или командой «Завершить».

Stop to edit settings. Closing this window also stops the resolver it started.
Остановите, чтобы изменить настройки. Закрытие этого окна также остановит запущенный им резолвер.

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
«Запустить» пересылает подходящие запросы вашему провайдеру HTTPS. «Подключиться» использует только порт метрик.

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
Итоги охватывают всё время работы резолвера. Записи кэша и запросы в обработке показывают последнее значение.

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
Запуск резолвера не меняет системный DNS. Отправляйте запросы на его локальный порт DNS, чтобы увидеть трафик.

Resolver options…
Параметры резолвера…

Resume
Продолжить

Pause
Приостановить

Sample now
Сделать замер

Resolver activity
Активность резолвера

Monitor status
Состояние мониторинга

UDP and TCP queries received since this resolver started.
Запросы UDP и TCP, полученные с момента запуска этого резолвера.

Queries answered from the cache.
Запросы, на которые ответил кэш.

Unexpired entries in the cache right now.
Непросроченные записи, которые сейчас находятся в кэше.

DNS over HTTPS requests sent to the upstream provider.
Запросы DNS поверх HTTPS, отправленные вышестоящему провайдеру.

Failed upstream requests, including timeouts.
Неудачные запросы к вышестоящему серверу, включая тайм-ауты.

Queries currently waiting for an upstream reply.
Запросы, которые сейчас ждут ответа вышестоящего сервера.

Unavailable
Недоступно

Latest {0}
Последнее значение: {0}

Waiting for interval data.
Ожидание данных интервала.

Intervals: {0}
Интервалов: {0}

Latest
Последнее значение

Interval {0}
Интервал {0}

Idle
Простой

Paused
Приостановлено

Demo
Демо

Ready to start
Готов к запуску

Invalid port
Недопустимый порт

Connecting
Подключение

Invalid settings
Недопустимые настройки

Starting
Запуск

Launched
Запущен

Running
Работает

Connected
Подключён

Disconnected
Отключён

Stopping
Остановка

Stopped
Остановлен

Exited
Завершён

Start a local resolver or connect to an existing metrics listener.
Запустите локальный резолвер или подключитесь к существующему порту метрик.

Synthetic data. No listener or DNS requests.
Синтетические данные. Нет ни прослушивания, ни DNS-запросов.

Options validated for the next local resolver.
Параметры проверены для следующего локального резолвера.

Use a metrics port from 1024 to 65535.
Используйте порт метрик от 1024 до 65535.

Reading aggregate metrics from the local resolver.
Чтение сводных метрик локального резолвера.

Reinstall the app with its matching resolver.
Переустановите приложение вместе с соответствующим резолвером.

The resolver could not start. Check the app installation.
Не удалось запустить резолвер. Проверьте установку приложения.

Waiting for the local resolver to open its listeners.
Ожидание, пока локальный резолвер откроет порты прослушивания.

Metrics are disabled. Check process status in the inspector.
Метрики отключены. Проверьте состояние процесса в инспекторе.

DNS on {0} · port {1}. System DNS unchanged.
DNS на {0} · порт {1}. Системный DNS не изменён.

Read-only monitoring. Disconnecting leaves the resolver running.
Мониторинг только на чтение. После отключения резолвер продолжит работу.

No valid metrics. Try a manual refresh.
Нет корректных метрик. Попробуйте обновить вручную.

No valid metrics. Check the local listener and port. Retrying.
Нет корректных метрик. Проверьте локальное прослушивание и порт. Повторная попытка.

Monitoring stopped. The existing resolver was left running.
Мониторинг остановлен. Существующий резолвер продолжает работать.

Waiting for the local resolver to exit.
Ожидание завершения локального резолвера.

The local resolver did not respond and was forced to quit.
Локальный резолвер не ответил и был завершён принудительно.

The local resolver has stopped.
Локальный резолвер остановлен.

Resolver exit code {0}. Check ports and policy settings.
Код завершения резолвера: {0}. Проверьте порты и настройки политики.

Cache hits
Попадания в кэш

Upstream
Вышестоящий сервер

Failures
Сбои

In flight
В обработке

Overview
Обзор

Monitoring
Мониторинг

Process
Процесс

Diagnostics
Диагностика

All
Все

Client p95
Клиент p95

Upstream p95
Вышестоящий p95

Upstream connections
Соединения с вышестоящими серверами

TCP connections per source
TCP-соединений на источник

Requests per source
Запросов на источник

TCP idle timeout (ms)
Тайм-аут простоя TCP (мс)

TCP read and write deadline (ms)
Предельное время чтения и записи TCP (мс)

HTTPS connection deadline (ms)
Предельное время HTTPS-соединения (мс)

Total HTTPS deadline (ms)
Общее предельное время HTTPS (мс)

UDP reply ceiling (bytes)
Предельный размер ответа UDP (байт)

Checking…
Проверка…

Not loaded
Не загружено

Waiting
Ожидание

Scheduled
Запланировано

Loaded
Загружено

Recent interval
Последний интервал

Estimated latency
Оценка задержки

Client DNS replies
Ответы DNS клиентам

Upstream attempts
Попытки обращения к вышестоящим серверам

Upstream endpoints
Вышестоящие конечные точки

Mean transfer durations
Средняя длительность передачи

Cache and filtering
Кэш и фильтрация

Capacity and TCP
Ёмкость и TCP

Duration
Длительность

Resolver uptime
Время работы резолвера

Reset
Сброшено

Live
В реальном времени

Baseline
Исходный замер

All queries
Все запросы

UDP queries
Запросы UDP

TCP queries
Запросы TCP

Cache hit rate
Доля попаданий в кэш

Upstream failure rate
Доля сбоев вышестоящих серверов

Connection reuse
Повторное использование соединений

Client p50
Клиент p50

Client p99
Клиент p99

Upstream p50
Вышестоящий p50

Upstream p99
Вышестоящий p99

Started
Начато

Completed
Завершено

Successful
Успешно

Failed
С ошибкой

Timed out
Тайм-аут

Reused connections
Повторно использованные соединения

New connections
Новые соединения

HTTP/1 replies
Ответы HTTP/1

HTTP/2 replies
Ответы HTTP/2

HTTP/3 replies
Ответы HTTP/3

Primary attempts
Попытки основного

Primary replies
Ответы основного

Primary failures
Сбои основного

Primary race wins
Победы основного в гонке

Backup attempts
Попытки резервного

Backup replies
Ответы резервного

Backup failures
Сбои резервного

Backup race wins
Победы резервного в гонке

Hedges started
Параллельных запросов запущено

Hedges suppressed
Параллельных запросов пропущено

Hedges cancelled
Параллельных запросов отменено

Queue
Очередь

First byte
Первый байт

Cache misses
Промахи кэша

Stale replies
Устаревшие ответы

Satisfied queries
Выполненные запросы

Blocked queries
Заблокированные запросы

Blocked aliases
Заблокированные псевдонимы

Coalesced UDP queries
Объединённые запросы UDP

Deny entries
Записи блокировки

Allow entries
Записи разрешений

Policy generation
Поколение политики

Policy age
Возраст политики

Policy memory
Память политики

Successful reloads
Успешные перезагрузки

Failed reloads
Неудачные перезагрузки

Active attempts
Активные попытки

TCP clients
Клиенты TCP

Overload rejections
Отказы из-за перегрузки

Rejected by source limit
Отклонено по лимиту источника

Rejected by capacity
Отклонено по ёмкости

TCP accepted
TCP принято

TCP closed
TCP закрыто

Idle timeouts
Тайм-ауты простоя

I/O timeouts
Тайм-ауты ввода-вывода

Invalid queries
Некорректные запросы

Invalid replies
Некорректные ответы

Truncated replies
Усечённые ответы
"""#
}
