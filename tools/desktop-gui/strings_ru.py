"""DNSProxy desktop monitor: Russian.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
Системное

Light
Светлое

Dark
Тёмное

DISCONNECTED
ОТКЛЮЧЕНО

STALE
УСТАРЕЛО

PAUSED
ПАУЗА

CONNECTING
ПОДКЛЮЧЕНИЕ

DEMO
ДЕМО

LIVE
В ЭФИРЕ

Connecting…
Подключение…

Pause automatic sampling; Refresh now still takes one sample
Приостановить автоматические замеры; «Обновить сейчас» по-прежнему делает один замер

Start a separate resolver owned by this window
Запустить отдельный резолвер, принадлежащий этому окну

Detecting local DNSProxy
Поиск локального DNSProxy

Automatic, or 9090
Автоматически или 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
Читается только 127.0.0.1:PORT/metrics. Явно включите метрики на loopback у существующей службы или используйте «Запустить резолвер».

Recent interval · client replies and upstream attempts
Последний интервал · ответы клиентам и попытки обращения к вышестоящим серверам

Query activity
Активность запросов

Waiting for the first sample
Ожидание первого замера

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
Наблюдаемая частота запросов по прошедшему времени. Разрывы отделяют паузы и неудачные замеры; искусственные точки не добавляются.

Waiting for activity history
Ожидание истории активности

Estimated p95 · recent sampling window
Оценка p95 · последнее окно замеров

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
Оценки p95 по ограниченным интервалам гистограммы за последнее окно замеров. Отсутствующие данные и паузы дают разрывы; это не трассировки отдельных запросов.

Waiting for timing samples
Ожидание замеров времени

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
Этот монитор читает доступное состояние процессов и служб системы и существующий loopback-порт /metrics. Он не меняет наблюдаемую службу и системный DNS. Вкладка «Запуск резолвера» может запустить отдельный процесс от имени обычного пользователя.

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
Активность входящих запросов выводится из изменений счётчиков между замерами. Это не перехват пакетов: адреса клиентов, имена и содержимое запросов не собираются и не показываются.

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
Предпочитаемая версия HTTP — параметр запуска. Фактические счётчики ответов HTTP/1, HTTP/2 и HTTP/3 показывают, что использовала libcurl; предпочтение HTTP/3 не доказывает, что HTTP/3 был согласован.

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
Среднее время вышестоящего сервера — среднее за всё время работы по завершённым попыткам, включая неудачные. Выполненные запросы — это полные ответы NOERROR или NXDOMAIN, записанные в сокеты клиентов; усечённые ответы, другие ошибки DNS и блокировки локальной политики не учитываются. У попыток, клиентских запросов, объединённых запросов и попаданий в кэш разные знаменатели.

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
Байты трафика и пропускная способность системных интерфейсов демоном не предоставляются. Они не оцениваются по числу запросов. Недоступная метрика показывается прочерком, а не нулём.

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
Пауза переключает на замеры по требованию через «Обновить сейчас». Автоматический опрос также останавливается, пока окно не отображается. Закрытие интерфейса останавливает запущенный им резолвер; внешние демоны и службы продолжают работать.

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
Используйте выбор экземпляра, когда работает несколько резолверов. Состояние службы читается независимо у диспетчера служб платформы и никогда не меняет демон. Если метаданные процесса недоступны, --metrics-port PORT позволяет наблюдать только трафик без прав root и без выведенных параметров запуска.

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
Процентили — это оценки, интерполированные по ограниченным интервалам гистограммы за последние замеры. Клиентское время включает полные ответы UDP/TCP, попадания в кэш, блокировки политики и ошибки DNS. Время попыток включает завершённые неудачи, но не отменённые проигравшие гонки. Журнал запросов не ведётся. Прочерк означает недостаточно замеров или более старый демон без гистограмм; «выше диапазона» означает последний неограниченный интервал.

Sampling every {0} s · Read only
Замер каждые {0} с · Только чтение

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
Значения последнего интервала используют изменения между последовательными успешными замерами. Доли в простое и неподдерживаемые метрики показываются прочерком. Значения ёмкости и политики описывают последний замер; итоги обзора описывают всё время работы демона.

Export DNSProxy monitoring snapshot
Экспорт снимка мониторинга DNSProxy

Save
Сохранить

Cancel
Отменить

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
«Системное» следует настройке темы GTK. В Windows и macOS GTK может не читать настройку операционной системы; выберите там светлое или тёмное оформление. Выбор сохраняется для этой учётной записи.

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
При тайм-ауте последние значения сохраняются и помечаются как устаревшие. Пиковые значения по замерам относятся к выбранному резолверу в этом сеансе интерфейса; точные максимумы задержки относятся ко всему времени работы демона. Изменение интервала обновления меняет усреднение частот и пики по замерам.

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
Запустите отдельный резолвер от имени вашего пользователя. Остановка и закрытие затрагивают только резолвер, запущенный этим окном. Существующие службы и системный DNS не меняются.

Preview a validated command; URL credentials and query values are hidden
Предпросмотр проверенной команды; учётные данные в URL и значения запроса скрыты

Options validated · Start launches a new GUI-owned resolver
Параметры проверены · «Запустить» запускает новый резолвер интерфейса

Resolver diagnostics
Диагностика резолвера

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
Последний вывод резолвера, запущенного этим окном. Журнал ограничен; учётные данные в URL и значения запроса скрыты. Журналы внешних служб сохраняют права операционной системы.

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
Сохраняет сводные метрики и показатели ресурсов в JSON. URL-адреса, аргументы запуска, пути к файлам и журналы резолвера не включаются.

Aggregate metrics only
Только сводные метрики

No GUI-owned resolver has been started
Резолвер интерфейса не запускался

Starting the selected resolver…
Запуск выбранного резолвера…

Started PID {0} · waiting for readiness
PID {0} запущен · ожидание готовности

Stopping the GUI-owned resolver…
Остановка резолвера интерфейса…

Disconnected · last values retained
Отключено · последние значения сохранены

Connect to a loopback metrics port to resume monitoring
Подключитесь к loopback-порту метрик, чтобы возобновить мониторинг

Reading the selected instance
Чтение выбранного экземпляра

PID {0} · DNS port {1} · metrics {2}
PID {0} · порт DNS {1} · метрики {2}

On demand
По требованию

Every {0} s
Каждые {0} с

{0} · Last good traffic sample {1} s ago
{0} · Последний успешный замер трафика {1} с назад

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
Параметры запуска, только для чтения. Опущенные флаги используют текущие значения по умолчанию из кода на C; это не измерения согласованного транспорта или динамического состояния политики.

DNSProxy · Desktop monitor
DNSProxy · Монитор рабочего стола

Pause
Приостановить

Refresh now
Обновить сейчас

Resolver options…
Параметры резолвера…

Start resolver
Запустить резолвер

Stop launched resolver
Остановить запущенный резолвер

Demo mode · resolver launch is disabled
Демонстрационный режим · запуск резолвера отключён

Ready · options apply to the next GUI-owned resolver
Готово · параметры применяются к следующему резолверу интерфейса

Monitoring connection
Подключение мониторинга

Resolver instance
Экземпляр резолвера

Automatic selection
Автоматический выбор

Reconnect
Переподключиться

Local metrics port
Локальный порт метрик

Connect
Подключиться

Disconnect
Отключиться

DEMO · All values are synthetic. No DNS requests or listeners are created.
ДЕМО · Все значения синтетические. DNS-запросы и порты прослушивания не создаются.

All queries
Все запросы

QUERIES / SECOND
ЗАПРОСОВ В СЕКУНДУ

Latency history
История задержки

Client reply p95
Ответ клиенту p95

Upstream attempt p95
Попытка вышестоящего p95

MILLISECONDS
МИЛЛИСЕКУНДЫ

Estimated latency · last 60 sampling intervals
Оценка задержки · последние 60 интервалов замеров

DNS traffic
Трафик DNS

Cache and filtering
Кэш и фильтрация

DoH upstream
Вышестоящий DoH

Daemon load
Нагрузка демона

Overview
Обзор

Waiting for a readable DNSProxy process…
Ожидание доступного для чтения процесса DNSProxy…

Startup options
Параметры запуска

How to read this
Как читать эти данные

Saved for this user account.
Сохранено для этой учётной записи.

Could not save this choice; it applies to this session only.
Не удалось сохранить этот выбор; он действует только в этом сеансе.

Sample health
Состояние замеров

Completed upstream attempts · recent interval
Завершённые попытки вышестоящих серверов · последний интервал

Client DNS replies · recent interval
Ответы DNS клиентам · последний интервал

Endpoints and transfer phases · recent interval
Конечные точки и фазы передачи · последний интервал

Cache and policy
Кэш и политика

Capacity and TCP
Ёмкость и TCP

Monitoring
Мониторинг

Collect a successful metrics sample before exporting
Перед экспортом сделайте успешный замер метрик

Monitor preferences · apply immediately
Настройки монитора · применяются сразу

Appearance
Оформление

Automatic refresh
Автоматическое обновление

Show activity chart
Показывать график активности

Preferences
Настройки

Preview command
Предпросмотр команды

Launch resolver
Запуск резолвера

Stop this window's resolver before changing its startup options.
Остановите резолвер этого окна, прежде чем менять его параметры запуска.

cache
кэш

filtering
фильтрация

EDNS padding
дополнение EDNS

HTTP/3 preference
предпочтение HTTP/3

backup upstream
резервный вышестоящий сервер

Stop the GUI-owned resolver before applying startup options
Остановите резолвер интерфейса, прежде чем применять параметры запуска

Validated invocation · URL credentials and query values are hidden
Проверенный вызов · учётные данные в URL и значения запроса скрыты

Export monitoring snapshot…
Экспортировать снимок мониторинга…

Diagnostics
Диагностика

GUI-owned PID {0} · recent output retained
PID {0} интерфейса · последний вывод сохранён

Resolver exited with status {0}
Резолвер завершился с кодом {0}

{0}; see Diagnostics
{0}; см. «Диагностика»

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
Выберите порт метрик от 1 до 65535 или оставьте поле пустым для автоматического выбора

Resume
Продолжить

Traffic only · port {0}
Только трафик · порт {0}

Selected PID {0} · unavailable
Выбранный PID {0} · недоступен

No fresh data · last values retained
Нет свежих данных · последние значения сохранены

Disconnected · statistics held
Отключено · статистика удерживается

Waiting for metrics
Ожидание метрик

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}. Явно включите метрики на loopback у службы или запустите отдельный резолвер на вкладке «Запуск резолвера».

No fresh metrics · last interval retained
Нет свежих метрик · последний интервал сохранён

Running PID {0} · metrics responding
PID {0} работает · метрики отвечают

DEMO · Receiving metrics
ДЕМО · Получение метрик

Receiving metrics
Получение метрик

Traffic unavailable — last history retained
Трафик недоступен — последняя история сохранена

p95 estimates from histogram deltas · pauses and missing timings create gaps
Оценки p95 по изменениям гистограммы · паузы и отсутствующие замеры времени дают разрывы

Invocation values
Значения вызова

Disabled / unset
Отключено / не задано

{0} samples · {1} s recorded · scale 0–{2} queries/s
Замеров: {0} · записано {1} с · шкала 0–{2} запросов/с

Monitor
Монитор

GUI-owned resolver
Резолвер интерфейса

Queries / second
Запросов в секунду

Peak sampled QPS
Пиковый QPS по замерам

Satisfied queries
Выполненные запросы

Mean upstream time
Среднее время вышестоящего

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
Неудачные попытки вышестоящих

Cache hit ratio
Доля попаданий в кэш

Reused upstream attempts
Повторно использованные попытки вышестоящих

Collecting baseline
Сбор исходного замера

Live interval
Текущий интервал

Resolver counters reset · new baseline
Счётчики резолвера сброшены · новый исходный замер

No fresh metrics · interval unavailable
Нет свежих метрик · интервал недоступен

Refresh interval (seconds)
Интервал обновления (секунды)

Metrics socket timeout (seconds)
Тайм-аут сокета метрик (секунды)

Chart samples
Точек на графике

No optional features selected
Дополнительные функции не выбраны

Could not start resolver: {0}
Не удалось запустить резолвер: {0}

Resolver launch failed: {0}
Сбой запуска резолвера: {0}

Traffic unavailable
Трафик недоступен

No fresh data · chart and statistics held
Нет свежих данных · график и статистика удерживаются

Waiting for the first traffic sample
Ожидание первого замера трафика

Running PID {0} · traffic metrics unavailable
PID {0} работает · метрики трафика недоступны

DNSProxy PID {0}
DNSProxy PID {0}

Process settings unavailable
Параметры процесса недоступны

Collecting baseline…
Сбор исходного замера…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
Параметры запуска этого процесса недоступны. Мониторинг трафика по-прежнему работает через метрики на loopback.

Unrecognised arguments present: defaults may differ in this daemon version.
Есть нераспознанные аргументы: значения по умолчанию в этой версии демона могут отличаться.

Client reply p50 / p95 / p99
Ответ клиенту p50 / p95 / p99

Completed attempt p50 / p95 / p99
Завершённая попытка p50 / p95 / p99

UDP queries
Запросы UDP

TCP queries
Запросы TCP

In flight
В обработке

TCP clients
Клиенты TCP

Coalesced UDP queries
Объединённые запросы UDP

Invalid queries / responses
Некорректные запросы / ответы

Overload rejections
Отказы из-за перегрузки

Truncated UDP replies
Усечённые ответы UDP

Peak sampled in flight
Пик запросов в обработке по замерам

Max client reply · daemon lifetime
Самый долгий ответ клиенту · время работы демона

Cache hits / misses
Попадания / промахи кэша

Blocked queries / aliases
Заблокированные запросы / псевдонимы

Deny / allow entries
Записи блокировки / разрешений

Blocklist reload failures
Сбои перезагрузки списков блокировки

Attempts
Попытки

Successful / failed attempts
Успешные / неудачные попытки

Timeouts
Тайм-ауты

Max attempt · daemon lifetime
Самая долгая попытка · время работы демона

Failed completed attempts
Неудачные завершённые попытки

Reused attempts / completed attempts
Повторно использованные / завершённые попытки

HTTP/1 · HTTP/2 · HTTP/3 replies
Ответы HTTP/1 · HTTP/2 · HTTP/3

Reused requests / new connections
Повторно использованные запросы / новые соединения

Primary / backup attempts
Попытки основного / резервного

Parallel backups / backup wins
Параллельные резервные / победы резервного

CPU (% of one core)
CPU (% одного ядра)

Peak sampled CPU
Пиковая загрузка CPU за замеры

Resident memory
Резидентная память

Peak sampled memory
Пиковая память за замеры

Missed traffic samples · session
Пропущенные замеры трафика · сеанс

Process uptime
Время работы процесса

Process ID
Идентификатор процесса

Packaged system service
Установленная системная служба

Daemon / libcurl version
Версия демона / libcurl

Built HTTP/2 · HTTP/3 support
Встроенная поддержка HTTP/2 · HTTP/3

Interval status
Состояние интервала

Observed interval
Наблюдаемый интервал

Last good sample age
Возраст последнего успешного замера

Collection duration
Длительность сбора

Detected resets · session
Обнаруженные сбросы · сеанс

Completed attempts
Завершённые попытки

Successful attempts
Успешные попытки

Failed attempts
Неудачные попытки

Timeouts / completed attempts
Тайм-ауты / завершённые попытки

Reused / completed attempts
Повторно использовано / завершённые попытки

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / Прочие

Primary attempts / replies / failures
Попытки / ответы / сбои основного

Backup attempts / replies / failures
Попытки / ответы / сбои резервного

Primary / backup race wins
Победы в гонке основного / резервного

Hedges started / suppressed / cancelled
Параллельные запросы: запущено / пропущено / отменено

Mean queue time
Среднее время в очереди

Mean TLS time
Среднее время TLS

Mean time to first byte
Среднее время до первого байта

Cache hits / misses · interval
Попадания / промахи кэша · интервал

Cache hit ratio · interval
Доля попаданий в кэш · интервал

Live cache slots / capacity
Занятые ячейки кэша / ёмкость

Blocked queries / aliases · interval
Заблокированные запросы / псевдонимы · интервал

Coalesced UDP queries · interval
Объединённые запросы UDP · интервал

Policy generation
Поколение политики

Policy age
Возраст политики

Policy memory
Память политики

Reload successes / failures · interval
Успешные / неудачные перезагрузки · интервал

Active attempts / shared slots
Активные попытки / общие слоты

TCP clients / capacity
Клиенты TCP / ёмкость

Overload rejections · interval
Отказы из-за перегрузки · интервал

TCP source / capacity rejections
Отказы TCP по источнику / по ёмкости

TCP idle / I/O timeouts
Тайм-ауты TCP: простой / ввод-вывод

Resolver uptime from metrics
Время работы резолвера по метрикам

Monitoring snapshot exported
Снимок мониторинга экспортирован

Export failed: {0}
Сбой экспорта: {0}

Monitor collection failed: {0}
Сбой сбора данных монитора: {0}

● {0} incoming queries since last sample
● Входящих запросов с последнего замера: {0}

○ Idle · no incoming queries since last sample
○ Простой · с последнего замера входящих запросов не было

On
Включено

Off
Выключено

Explicit
Явно

Default
По умолчанию

Choose a local file for the monitoring report
Выберите локальный файл для отчёта мониторинга

DNS {0} · port {1}
DNS {0} · порт {1}

metrics {0}
метрики {0}

metrics disabled
метрики отключены

Leave the bootstrap IP empty for a numeric HTTPS endpoint
Оставьте bootstrap-IP пустым для числовой конечной точки HTTPS

Use 1..8 comma-separated unscoped numeric bootstrap IPs
Используйте 1..8 числовых bootstrap-IP без идентификатора зоны через запятую

DNS port for a user process
Порт DNS для пользовательского процесса

Choose the native resolver EXE, not a Windows command script
Выберите исполняемый файл EXE резолвера, а не командный скрипт Windows

Choose the dnsp-modern executable
Выберите исполняемый файл dnsp-modern

Choose 1..8 numeric listen addresses, one per line or separated by commas
Выберите 1..8 числовых адресов прослушивания, по одному в строке или через запятую

Metrics port
Порт метрик

Primary deadline share
Доля времени основного провайдера

Upstream connection limit
Лимит соединений с вышестоящими серверами

TCP connections per source
TCP-соединений на источник

Request slots per source
Слотов запросов на источник

TCP idle timeout (ms)
Тайм-аут простоя TCP (мс)

TCP read/write deadline (ms)
Предельное время чтения/записи TCP (мс)

DoH connection deadline (ms)
Предельное время соединения DoH (мс)

DoH total deadline (ms)
Общее предельное время DoH (мс)

UDP reply ceiling (bytes)
Предельный размер ответа UDP (байт)

DoH connection deadline must not exceed the total deadline
Предельное время соединения DoH не должно превышать общее предельное время

Hedge delay
Задержка параллельного запроса

Choose at most 64 client networks
Выберите не более 64 клиентских сетей

Blocklist reload interval (ms)
Интервал перезагрузки списков блокировки (мс)

{0} must be {1}..{2}
Значение «{0}» должно быть в диапазоне {1}..{2}

Upstreams must be HTTPS URLs without whitespace or fragments
Вышестоящие серверы должны быть URL-адресами HTTPS без пробелов и фрагментов

DNS and metrics ports must differ
Порты DNS и метрик должны различаться

Cache entries
Записи кэша

Serving stale answers requires the answer cache
Для выдачи устаревших ответов нужен кэш ответов

Stale answer window (s)
Окно устаревших ответов (с)

Choose a different host or port for the backup upstream
Выберите другой хост или порт для резервного вышестоящего сервера

Delayed parallel requests require a backup upstream
Для отложенных параллельных запросов нужен резервный вышестоящий сервер

Hedge delay must be below the DoH total deadline
Задержка параллельного запроса должна быть меньше общего предельного времени DoH

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
Клиентские сети — это числовые значения ADDRESS или ADDRESS/PREFIX

Choose an existing file for --blocklist
Выберите существующий файл для --blocklist

Blocklists and allowlists may use at most 64 files in total
Списки блокировки и разрешений могут использовать не более 64 файлов в сумме

Block response must be refused, nxdomain, nodata or null
Ответ при блокировке должен быть refused, nxdomain, nodata или null

Blocklist reload interval must be 0 or 100..86400000 ms
Интервал перезагрузки списков блокировки должен быть 0 или 100..86400000 мс

Choose an existing file for --ca-file
Выберите существующий файл для --ca-file

Policy validation timed out after 30 seconds
Проверка политики прервана по тайм-ауту через 30 секунд

Policy validation exited with status {0}
Проверка политики завершилась с кодом {0}

Choose an existing file for {0}
Выберите существующий файл для {0}

UDP and TCP listeners
Прослушивание UDP и TCP

Metrics listener
Порт метрик

In-memory DNS cache
Кэш DNS в памяти

Serve stale answers
Выдача устаревших ответов

EDNS request padding
Дополнение запросов EDNS

DoH transaction ID normalization
Нормализация идентификатора транзакции DoH

Forward client subnet (ECS)
Пересылка клиентской подсети (ECS)

Client allow-list
Список разрешённых клиентов

Backup upstream
Резервный вышестоящий сервер

Delayed parallel upstream
Отложенный параллельный вышестоящий сервер

Primary bootstrap address
Основной bootstrap-адрес

Backup bootstrap address
Резервный bootstrap-адрес

Prefer HTTP/3 (with fallback)
Предпочитать HTTP/3 (с откатом)

Custom CA bundle
Свой набор CA

Domain blocklists
Списки блокировки доменов

Allowlist exceptions
Исключения (список разрешений)

Periodic blocklist checks
Периодическая проверка списков блокировки

Multiple DNSProxy processes found; select one with --pid PID
Найдено несколько процессов DNSProxy; выберите один с помощью --pid PID

Service not installed
Служба не установлена

Endpoint does not expose DNSProxy query counters
Конечная точка не предоставляет счётчики запросов DNSProxy

Metrics port must be 1..65535
Порт метрик должен быть в диапазоне 1..65535

Unexpected metrics content type
Неожиданный тип содержимого метрик

Multiple DNSProxy instances found. Choose one in the instance selector.
Найдено несколько экземпляров DNSProxy. Выберите один в списке экземпляров.

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
Метрики отключены. Запустите dnsp-modern с -m PORT, чтобы видеть трафик.

DNSProxy restarted during the sample; refresh to reconnect
DNSProxy перезапустился во время замера; обновите, чтобы переподключиться

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
Не удаётся проверить порт метрик этого PID; уберите --pid для мониторинга только трафика

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
Выбранный процесс не использует этот порт метрик; уберите --pid для мониторинга только трафика

No DNSProxy process found. Start dnsp-modern, then refresh.
Процесс DNSProxy не найден. Запустите dnsp-modern и обновите.

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
Параметры процесса недоступны. Введите его loopback-порт метрик, чтобы наблюдать трафик.

Selected PID was reused; reopen with the new PID
Выбранный PID был использован повторно; откройте заново с новым PID

Local listeners
Локальное прослушивание

Client access
Доступ клиентов

DoH upstreams
Вышестоящие серверы DoH

Connection limits and deadlines
Лимиты соединений и предельное время

Resolver executable
Исполняемый файл резолвера

Listen addresses (up to 8)
Адреса прослушивания (до 8)

DNS port
Порт DNS

Enable loopback traffic metrics
Включить метрики трафика на loopback

Allowed client networks (empty serves every source)
Разрешённые клиентские сети (пусто — обслуживается любой источник)

Request slots per source (1–128)
Слотов запросов на источник (1–128)

Primary HTTPS URL
Основной URL HTTPS

Primary bootstrap IPs
Основные bootstrap-IP

Backup HTTPS URL
Резервный URL HTTPS

Backup bootstrap IPs
Резервные bootstrap-IP

Primary deadline share (1–99%)
Доля времени основного провайдера (1–99%)

Parallel request delay (ms)
Задержка параллельного запроса (мс)

Enable backup upstream
Включить резервный вышестоящий сервер

Delay and race backup requests
Запускать резервные запросы параллельно с задержкой

Prefer HTTP/3 with fallback
Предпочитать HTTP/3 с откатом

Pad EDNS requests
Дополнять запросы EDNS

Forward client subnet (ECS) to the upstream
Пересылать клиентскую подсеть (ECS) вышестоящему серверу

Use transaction ID 0 for eligible DoH requests
Использовать идентификатор транзакции 0 для подходящих запросов DoH

Stale answer window (1–259200 s)
Окно устаревших ответов (1–259200 с)

Blocklist files (one per line)
Файлы списков блокировки (по одному в строке)

Allowlist files (one per line)
Файлы списков разрешений (по одному в строке)

Block response (refused / nxdomain / nodata / null)
Ответ при блокировке (refused / nxdomain / nodata / null)

File check interval (ms; 0 disables)
Интервал проверки файлов (мс; 0 отключает)

Enable DNS cache
Включить кэш DNS

Answer from expired cache entries when upstreams fail
Отвечать из просроченных записей кэша при сбое вышестоящих серверов

Enable domain filtering
Включить фильтрацию доменов

Upstream connections (1–16)
Соединения с вышестоящими серверами (1–16)

TCP connections per source (1–128)
TCP-соединений на источник (1–128)

UDP reply ceiling (512–4096 bytes)
Предельный размер ответа UDP (512–4096 байт)

Checking policy files with the resolver…
Проверка файлов политики резолвером…

Select {0}
Выбрать: {0}

Select
Выбрать

DNSProxy · Resolver options
DNSProxy · Параметры резолвера

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
Настройки применяются к следующему резолверу, запущенному этим окном. Существующие службы и DNS адаптеров не меняются.

Reset changes
Сбросить изменения

Close
Закрыть

Validate and apply
Проверить и применить

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
Сохранённые учётные данные, параметры запроса и фрагменты скрыты. Если оставить поле без изменений, сохранится исходный полный URL; правка заменяет этот URL.

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
Одно числовое значение ADDRESS или ADDRESS/PREFIX в строке (до 64). Если поле задано, loopback не подразумевается: добавьте 127.0.0.0/8 и ::1, чтобы сохранить локальных клиентов.

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
Используется только с резервным вышестоящим сервером. Больший процент оставляет резервному меньше времени после медленной попытки основного.

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
Введите до восьми числовых IP через запятую. Смена имени хоста провайдера очищает прежний список, если он не был изменён.

One complete file path per line. Spaces are part of the path; Browse appends a file.
Один полный путь к файлу в строке. Пробелы входят в путь; «Обзор» добавляет файл.

One numeric IPv4 or IPv6 address per line; commas are also accepted.
Один числовой адрес IPv4 или IPv6 в строке; запятые тоже допускаются.

Browse…
Обзор…
"""
