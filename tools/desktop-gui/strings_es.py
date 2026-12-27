"""DNSProxy desktop monitor: Spanish.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
Sistema

Light
Claro

Dark
Oscuro

DISCONNECTED
DESCONECTADO

STALE
OBSOLETO

PAUSED
EN PAUSA

CONNECTING
CONECTANDO

DEMO
DEMO

LIVE
EN VIVO

Connecting…
Conectando…

Pause automatic sampling; Refresh now still takes one sample
Pausar el muestreo automático; «Actualizar ahora» sigue tomando una muestra

Start a separate resolver owned by this window
Iniciar un resolutor independiente que pertenece a esta ventana

Detecting local DNSProxy
Detectando el DNSProxy local

Automatic, or 9090
Automático, o 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
Lee solo 127.0.0.1:PORT/metrics. Active de forma explícita las métricas en bucle local en un servicio existente, o use «Iniciar resolutor».

Recent interval · client replies and upstream attempts
Intervalo reciente · respuestas a clientes e intentos ascendentes

Query activity
Actividad de consultas

Waiting for the first sample
Esperando la primera muestra

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
Tasas de consultas observadas frente al tiempo transcurrido. Los huecos separan muestreos en pausa o fallidos; no se insertan puntos sintéticos.

Waiting for activity history
Esperando el historial de actividad

Estimated p95 · recent sampling window
p95 estimado · ventana de muestreo reciente

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
Estimaciones p95 a partir de intervalos de histograma acotados sobre la ventana de muestreo reciente. Los datos que faltan y las pausas crean huecos; no son trazas de solicitudes individuales.

Waiting for timing samples
Esperando muestras de tiempo

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
Este monitor lee el estado nativo disponible de procesos y servicios y la escucha /metrics existente en bucle local. No cambia un servicio supervisado ni el DNS del sistema. La pestaña «Lanzar resolutor» puede iniciar un proceso independiente como usuario normal.

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
La actividad de consultas entrantes se deduce de los cambios de los contadores entre muestras. No es una captura de paquetes: las direcciones de los clientes, los nombres y el contenido de las consultas ni se recogen ni se muestran.

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
La preferencia de versión HTTP es un ajuste de inicio. Los contadores reales de respuestas HTTP/1, HTTP/2 y HTTP/3 muestran lo que usó libcurl; preferir HTTP/3 no demuestra que se haya negociado HTTP/3.

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
El tiempo ascendente medio es la media, durante toda la vida, de los intentos completados, incluidos los fallidos. Las consultas atendidas cuentan las respuestas NOERROR o NXDOMAIN completas escritas en los sockets de los clientes; se excluyen las respuestas truncadas, otros errores DNS y los bloqueos de la política local. Los intentos, las consultas de clientes, las consultas agrupadas y los aciertos de caché tienen denominadores distintos.

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
El demonio no expone los bytes de tráfico ni el caudal de las interfaces del sistema. No se estiman a partir del número de consultas. Una métrica no disponible se muestra con un guion, no con un cero.

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
La pausa cambia al muestreo bajo demanda con «Actualizar ahora». El sondeo automático también se detiene mientras la ventana no está visible. Cerrar la interfaz detiene el resolutor que inició; los demonios y servicios externos siguen funcionando.

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
Use el selector de instancia cuando haya varios resolutores en ejecución. El estado del servicio se lee de forma independiente del gestor de servicios de la plataforma y nunca cambia el demonio. Si los metadatos del proceso están restringidos, --metrics-port PORT ofrece supervisión solo del tráfico, sin privilegios de root ni ajustes de inicio deducidos.

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
Los percentiles son estimaciones interpoladas a partir de intervalos de histograma acotados sobre las muestras recientes. Los tiempos de cliente incluyen respuestas UDP/TCP completas, aciertos de caché, bloqueos de política y errores DNS. Los tiempos de los intentos incluyen los fallos completados pero excluyen las carreras perdidas canceladas. No se recoge ningún registro de consultas. Un guion significa muestras insuficientes o un demonio más antiguo sin histogramas; «por encima del rango» indica el último intervalo sin límite.

Sampling every {0} s · Read only
Muestreo cada {0} s · Solo lectura

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
Los valores del intervalo reciente usan los cambios entre muestras correctas consecutivas. Las proporciones en reposo y las métricas no admitidas aparecen como un guion. Los valores de capacidad y de política describen la última muestra; los totales del resumen describen la vida del demonio.

Export DNSProxy monitoring snapshot
Exportar instantánea de supervisión de DNSProxy

Save
Guardar

Cancel
Cancelar

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
«Sistema» sigue la preferencia de tema de GTK. En Windows y macOS, GTK puede no leer el ajuste del sistema operativo; elija allí Claro u Oscuro. La elección se guarda para esta cuenta de usuario.

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
Un tiempo de espera agotado conserva las últimas estadísticas y las marca como obsoletas. Los picos muestreados pertenecen al resolutor seleccionado en esta sesión de la interfaz; los máximos exactos de latencia pertenecen a la vida del demonio. Cambiar el intervalo de actualización cambia el promedio de las tasas y los picos muestreados.

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
Inicie un resolutor independiente como su usuario de escritorio. Detener y cerrar solo afectan al resolutor iniciado por esta ventana. Los servicios existentes y el DNS del sistema no cambian.

Preview a validated command; URL credentials and query values are hidden
Vista previa de un comando validado; las credenciales de las URL y los valores de consulta se ocultan

Options validated · Start launches a new GUI-owned resolver
Opciones validadas · «Iniciar» lanza un nuevo resolutor de la interfaz

Resolver diagnostics
Diagnóstico del resolutor

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
Salida reciente de un resolutor iniciado por esta ventana. El registro está acotado; las credenciales de las URL y los valores de consulta se ocultan. Los registros de servicios externos conservan sus permisos del sistema operativo.

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
Guarda en JSON las métricas agregadas y las lecturas de recursos. Se excluyen las URL, los argumentos de inicio, las rutas de archivos y los registros del resolutor.

Aggregate metrics only
Solo métricas agregadas

No GUI-owned resolver has been started
No se ha iniciado ningún resolutor de la interfaz

Starting the selected resolver…
Iniciando el resolutor seleccionado…

Started PID {0} · waiting for readiness
PID {0} iniciado · esperando a que esté listo

Stopping the GUI-owned resolver…
Deteniendo el resolutor de la interfaz…

Disconnected · last values retained
Desconectado · se conservan los últimos valores

Connect to a loopback metrics port to resume monitoring
Conéctese a un puerto de métricas en bucle local para reanudar la supervisión

Reading the selected instance
Leyendo la instancia seleccionada

PID {0} · DNS port {1} · metrics {2}
PID {0} · puerto DNS {1} · métricas {2}

On demand
Bajo demanda

Every {0} s
Cada {0} s

{0} · Last good traffic sample {1} s ago
{0} · Última muestra de tráfico válida hace {1} s

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
Ajustes de inicio de solo lectura. Las opciones omitidas usan los valores predeterminados actuales del código C; no son mediciones del transporte negociado ni del estado dinámico de la política.

DNSProxy · Desktop monitor
DNSProxy · Monitor de escritorio

Pause
Pausar

Refresh now
Actualizar ahora

Resolver options…
Opciones del resolutor…

Start resolver
Iniciar resolutor

Stop launched resolver
Detener el resolutor lanzado

Demo mode · resolver launch is disabled
Modo de demostración · el lanzamiento del resolutor está desactivado

Ready · options apply to the next GUI-owned resolver
Listo · las opciones se aplican al próximo resolutor de la interfaz

Monitoring connection
Conexión de supervisión

Resolver instance
Instancia del resolutor

Automatic selection
Selección automática

Reconnect
Reconectar

Local metrics port
Puerto de métricas local

Connect
Conectar

Disconnect
Desconectar

DEMO · All values are synthetic. No DNS requests or listeners are created.
DEMO · Todos los valores son sintéticos. No se crean solicitudes DNS ni escuchas.

All queries
Todas las consultas

QUERIES / SECOND
CONSULTAS / SEGUNDO

Latency history
Historial de latencia

Client reply p95
Respuesta al cliente p95

Upstream attempt p95
Intento ascendente p95

MILLISECONDS
MILISEGUNDOS

Estimated latency · last 60 sampling intervals
Latencia estimada · últimos 60 intervalos de muestreo

DNS traffic
Tráfico DNS

Cache and filtering
Caché y filtrado

DoH upstream
Ascendente DoH

Daemon load
Carga del demonio

Overview
Resumen

Waiting for a readable DNSProxy process…
Esperando un proceso DNSProxy legible…

Startup options
Opciones de inicio

How to read this
Cómo leer estos datos

Saved for this user account.
Guardado para esta cuenta de usuario.

Could not save this choice; it applies to this session only.
No se pudo guardar esta elección; solo se aplica a esta sesión.

Sample health
Estado del muestreo

Completed upstream attempts · recent interval
Intentos ascendentes completados · intervalo reciente

Client DNS replies · recent interval
Respuestas DNS a clientes · intervalo reciente

Endpoints and transfer phases · recent interval
Extremos y fases de transferencia · intervalo reciente

Cache and policy
Caché y política

Capacity and TCP
Capacidad y TCP

Monitoring
Supervisión

Collect a successful metrics sample before exporting
Recoja una muestra de métricas correcta antes de exportar

Monitor preferences · apply immediately
Preferencias del monitor · se aplican de inmediato

Appearance
Apariencia

Automatic refresh
Actualización automática

Show activity chart
Mostrar el gráfico de actividad

Preferences
Preferencias

Preview command
Vista previa del comando

Launch resolver
Lanzar resolutor

Stop this window's resolver before changing its startup options.
Detenga el resolutor de esta ventana antes de cambiar sus opciones de inicio.

cache
caché

filtering
filtrado

EDNS padding
relleno EDNS

HTTP/3 preference
preferencia de HTTP/3

backup upstream
ascendente de respaldo

Stop the GUI-owned resolver before applying startup options
Detenga el resolutor de la interfaz antes de aplicar las opciones de inicio

Validated invocation · URL credentials and query values are hidden
Invocación validada · las credenciales de las URL y los valores de consulta se ocultan

Export monitoring snapshot…
Exportar instantánea de supervisión…

Diagnostics
Diagnóstico

GUI-owned PID {0} · recent output retained
PID {0} de la interfaz · se conserva la salida reciente

Resolver exited with status {0}
El resolutor terminó con el estado {0}

{0}; see Diagnostics
{0}; consulte Diagnóstico

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
Elija un puerto de métricas del 1 al 65535, o déjelo vacío para la selección automática

Resume
Reanudar

Traffic only · port {0}
Solo tráfico · puerto {0}

Selected PID {0} · unavailable
PID {0} seleccionado · no disponible

No fresh data · last values retained
Sin datos recientes · se conservan los últimos valores

Disconnected · statistics held
Desconectado · estadísticas retenidas

Waiting for metrics
Esperando métricas

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}. Active de forma explícita las métricas en bucle local en el servicio, o inicie un resolutor independiente desde «Lanzar resolutor».

No fresh metrics · last interval retained
Sin métricas recientes · se conserva el último intervalo

Running PID {0} · metrics responding
PID {0} en ejecución · las métricas responden

DEMO · Receiving metrics
DEMO · Recibiendo métricas

Receiving metrics
Recibiendo métricas

Traffic unavailable — last history retained
Tráfico no disponible — se conserva el último historial

p95 estimates from histogram deltas · pauses and missing timings create gaps
Estimaciones p95 a partir de cambios de histograma · las pausas y los tiempos que faltan crean huecos

Invocation values
Valores de invocación

Disabled / unset
Desactivado / sin definir

{0} samples · {1} s recorded · scale 0–{2} queries/s
{0} muestras · {1} s registrados · escala 0–{2} consultas/s

Monitor
Monitor

GUI-owned resolver
Resolutor de la interfaz

Queries / second
Consultas / segundo

Peak sampled QPS
Pico de QPS muestreado

Satisfied queries
Consultas atendidas

Mean upstream time
Tiempo ascendente medio

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
Intentos ascendentes fallidos

Cache hit ratio
Proporción de aciertos de caché

Reused upstream attempts
Intentos ascendentes reutilizados

Collecting baseline
Recogiendo la referencia

Live interval
Intervalo en vivo

Resolver counters reset · new baseline
Contadores del resolutor reiniciados · nueva referencia

No fresh metrics · interval unavailable
Sin métricas recientes · intervalo no disponible

Refresh interval (seconds)
Intervalo de actualización (segundos)

Metrics socket timeout (seconds)
Tiempo de espera del socket de métricas (segundos)

Chart samples
Muestras del gráfico

No optional features selected
No hay funciones opcionales seleccionadas

Could not start resolver: {0}
No se pudo iniciar el resolutor: {0}

Resolver launch failed: {0}
Falló el lanzamiento del resolutor: {0}

Traffic unavailable
Tráfico no disponible

No fresh data · chart and statistics held
Sin datos recientes · gráfico y estadísticas retenidos

Waiting for the first traffic sample
Esperando la primera muestra de tráfico

Running PID {0} · traffic metrics unavailable
PID {0} en ejecución · métricas de tráfico no disponibles

DNSProxy PID {0}
DNSProxy PID {0}

Process settings unavailable
Ajustes del proceso no disponibles

Collecting baseline…
Recogiendo la referencia…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
Opciones de inicio no disponibles para este proceso. La supervisión del tráfico sigue funcionando mediante las métricas en bucle local.

Unrecognised arguments present: defaults may differ in this daemon version.
Hay argumentos no reconocidos: los valores predeterminados pueden diferir en esta versión del demonio.

Client reply p50 / p95 / p99
Respuesta al cliente p50 / p95 / p99

Completed attempt p50 / p95 / p99
Intento completado p50 / p95 / p99

UDP queries
Consultas UDP

TCP queries
Consultas TCP

In flight
En curso

TCP clients
Clientes TCP

Coalesced UDP queries
Consultas UDP agrupadas

Invalid queries / responses
Consultas / respuestas no válidas

Overload rejections
Rechazos por sobrecarga

Truncated UDP replies
Respuestas UDP truncadas

Peak sampled in flight
Pico muestreado en curso

Max client reply · daemon lifetime
Respuesta al cliente máxima · vida del demonio

Cache hits / misses
Aciertos / fallos de caché

Blocked queries / aliases
Consultas / alias bloqueados

Deny / allow entries
Entradas de bloqueo / permitidas

Blocklist reload failures
Recargas fallidas de las listas de bloqueo

Attempts
Intentos

Successful / failed attempts
Intentos correctos / fallidos

Timeouts
Tiempos de espera agotados

Max attempt · daemon lifetime
Intento máximo · vida del demonio

Failed completed attempts
Intentos completados fallidos

Reused attempts / completed attempts
Intentos reutilizados / intentos completados

HTTP/1 · HTTP/2 · HTTP/3 replies
Respuestas HTTP/1 · HTTP/2 · HTTP/3

Reused requests / new connections
Solicitudes reutilizadas / conexiones nuevas

Primary / backup attempts
Intentos del principal / del respaldo

Parallel backups / backup wins
Respaldos paralelos / carreras ganadas por el respaldo

CPU (% of one core)
CPU (% de un núcleo)

Peak sampled CPU
Pico de CPU medido

Resident memory
Memoria residente

Peak sampled memory
Pico de memoria medido

Missed traffic samples · session
Muestras de tráfico perdidas · sesión

Process uptime
Tiempo de actividad del proceso

Process ID
ID del proceso

Packaged system service
Servicio del sistema instalado

Daemon / libcurl version
Versión del demonio / de libcurl

Built HTTP/2 · HTTP/3 support
Compatibilidad compilada con HTTP/2 · HTTP/3

Interval status
Estado del intervalo

Observed interval
Intervalo observado

Last good sample age
Antigüedad de la última muestra válida

Collection duration
Duración de la recogida

Detected resets · session
Reinicios detectados · sesión

Completed attempts
Intentos completados

Successful attempts
Intentos correctos

Failed attempts
Intentos fallidos

Timeouts / completed attempts
Tiempos agotados / intentos completados

Reused / completed attempts
Reutilizados / intentos completados

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / Otros

Primary attempts / replies / failures
Intentos / respuestas / fallos del principal

Backup attempts / replies / failures
Intentos / respuestas / fallos del respaldo

Primary / backup race wins
Carreras ganadas por el principal / el respaldo

Hedges started / suppressed / cancelled
Solicitudes paralelas iniciadas / evitadas / canceladas

Mean queue time
Tiempo medio en cola

Mean TLS time
Tiempo TLS medio

Mean time to first byte
Tiempo medio hasta el primer byte

Cache hits / misses · interval
Aciertos / fallos de caché · intervalo

Cache hit ratio · interval
Proporción de aciertos de caché · intervalo

Live cache slots / capacity
Entradas de caché activas / capacidad

Blocked queries / aliases · interval
Consultas / alias bloqueados · intervalo

Coalesced UDP queries · interval
Consultas UDP agrupadas · intervalo

Policy generation
Generación de la política

Policy age
Antigüedad de la política

Policy memory
Memoria de la política

Reload successes / failures · interval
Recargas correctas / fallidas · intervalo

Active attempts / shared slots
Intentos activos / ranuras compartidas

TCP clients / capacity
Clientes TCP / capacidad

Overload rejections · interval
Rechazos por sobrecarga · intervalo

TCP source / capacity rejections
Rechazos TCP por origen / por capacidad

TCP idle / I/O timeouts
Tiempos agotados TCP de inactividad / de E/S

Resolver uptime from metrics
Tiempo de actividad del resolutor según las métricas

Monitoring snapshot exported
Instantánea de supervisión exportada

Export failed: {0}
Falló la exportación: {0}

Monitor collection failed: {0}
Falló la recogida del monitor: {0}

● {0} incoming queries since last sample
● {0} consultas entrantes desde la última muestra

○ Idle · no incoming queries since last sample
○ Inactivo · sin consultas entrantes desde la última muestra

On
Activado

Off
Desactivado

Explicit
Explícito

Default
Predeterminado

Choose a local file for the monitoring report
Elija un archivo local para el informe de supervisión

DNS {0} · port {1}
DNS {0} · puerto {1}

metrics {0}
métricas {0}

metrics disabled
métricas desactivadas

Leave the bootstrap IP empty for a numeric HTTPS endpoint
Deje vacía la IP de arranque para un extremo HTTPS numérico

Use 1..8 comma-separated unscoped numeric bootstrap IPs
Use 1..8 IP de arranque numéricas sin identificador de zona, separadas por comas

DNS port for a user process
Puerto DNS para un proceso de usuario

Choose the native resolver EXE, not a Windows command script
Elija el EXE nativo del resolutor, no un script de comandos de Windows

Choose the dnsp-modern executable
Elija el ejecutable dnsp-modern

Choose 1..8 numeric listen addresses, one per line or separated by commas
Elija 1..8 direcciones de escucha numéricas, una por línea o separadas por comas

Metrics port
Puerto de métricas

Primary deadline share
Parte del plazo para el proveedor principal

Upstream connection limit
Límite de conexiones ascendentes

TCP connections per source
Conexiones TCP por origen

Request slots per source
Ranuras de solicitud por origen

TCP idle timeout (ms)
Tiempo de inactividad TCP (ms)

TCP read/write deadline (ms)
Plazo de lectura/escritura TCP (ms)

DoH connection deadline (ms)
Plazo de conexión DoH (ms)

DoH total deadline (ms)
Plazo total DoH (ms)

UDP reply ceiling (bytes)
Tamaño máximo de respuesta UDP (bytes)

DoH connection deadline must not exceed the total deadline
El plazo de conexión DoH no debe superar el plazo total

Hedge delay
Retardo de la solicitud paralela

Choose at most 64 client networks
Elija como máximo 64 redes cliente

Blocklist reload interval (ms)
Intervalo de recarga de las listas de bloqueo (ms)

{0} must be {1}..{2}
{0} debe estar en el rango {1}..{2}

Upstreams must be HTTPS URLs without whitespace or fragments
Los servidores ascendentes deben ser URL HTTPS sin espacios ni fragmentos

DNS and metrics ports must differ
Los puertos DNS y de métricas deben ser distintos

Cache entries
Entradas de la caché

Serving stale answers requires the answer cache
Servir respuestas caducadas requiere la caché de respuestas

Stale answer window (s)
Ventana de respuestas caducadas (s)

Choose a different host or port for the backup upstream
Elija un host o un puerto distinto para el ascendente de respaldo

Delayed parallel requests require a backup upstream
Las solicitudes paralelas retardadas requieren un ascendente de respaldo

Hedge delay must be below the DoH total deadline
El retardo de la solicitud paralela debe ser inferior al plazo total DoH

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
Las redes cliente son valores numéricos ADDRESS o ADDRESS/PREFIX

Choose an existing file for --blocklist
Elija un archivo existente para --blocklist

Blocklists and allowlists may use at most 64 files in total
Las listas de bloqueo y de permitidos pueden usar como máximo 64 archivos en total

Block response must be refused, nxdomain, nodata or null
La respuesta de bloqueo debe ser refused, nxdomain, nodata o null

Blocklist reload interval must be 0 or 100..86400000 ms
El intervalo de recarga de las listas de bloqueo debe ser 0 o 100..86400000 ms

Choose an existing file for --ca-file
Elija un archivo existente para --ca-file

Policy validation timed out after 30 seconds
La validación de la política agotó el tiempo tras 30 segundos

Policy validation exited with status {0}
La validación de la política terminó con el estado {0}

Choose an existing file for {0}
Elija un archivo existente para {0}

UDP and TCP listeners
Escuchas UDP y TCP

Metrics listener
Escucha de métricas

In-memory DNS cache
Caché DNS en memoria

Serve stale answers
Servir respuestas caducadas

EDNS request padding
Relleno de solicitudes EDNS

DoH transaction ID normalization
Normalización del ID de transacción DoH

Forward client subnet (ECS)
Reenviar la subred del cliente (ECS)

Client allow-list
Lista de clientes permitidos

Backup upstream
Ascendente de respaldo

Delayed parallel upstream
Ascendente paralelo retardado

Primary bootstrap address
Dirección de arranque principal

Backup bootstrap address
Dirección de arranque de respaldo

Prefer HTTP/3 (with fallback)
Preferir HTTP/3 (con alternativa)

Custom CA bundle
Paquete de CA personalizado

Domain blocklists
Listas de bloqueo de dominios

Allowlist exceptions
Excepciones permitidas

Periodic blocklist checks
Comprobaciones periódicas de las listas de bloqueo

Multiple DNSProxy processes found; select one with --pid PID
Se encontraron varios procesos DNSProxy; seleccione uno con --pid PID

Service not installed
Servicio no instalado

Endpoint does not expose DNSProxy query counters
El extremo no expone los contadores de consultas de DNSProxy

Metrics port must be 1..65535
El puerto de métricas debe estar en el rango 1..65535

Unexpected metrics content type
Tipo de contenido de las métricas inesperado

Multiple DNSProxy instances found. Choose one in the instance selector.
Se encontraron varias instancias de DNSProxy. Elija una en el selector de instancia.

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
Métricas desactivadas. Inicie dnsp-modern con -m PORT para ver tráfico en vivo.

DNSProxy restarted during the sample; refresh to reconnect
DNSProxy se reinició durante la muestra; actualice para reconectar

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
No se puede verificar el puerto de métricas de este PID; omita --pid para supervisar solo el tráfico

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
El proceso seleccionado no usa ese puerto de métricas; omita --pid para supervisar solo el tráfico

No DNSProxy process found. Start dnsp-modern, then refresh.
No se encontró ningún proceso DNSProxy. Inicie dnsp-modern y luego actualice.

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
Los ajustes del proceso no están disponibles. Introduzca su puerto de métricas en bucle local para supervisar el tráfico.

Selected PID was reused; reopen with the new PID
El PID seleccionado se reutilizó; vuelva a abrir con el nuevo PID

Local listeners
Escuchas locales

Client access
Acceso de clientes

DoH upstreams
Ascendentes DoH

Connection limits and deadlines
Límites de conexión y plazos

Resolver executable
Ejecutable del resolutor

Listen addresses (up to 8)
Direcciones de escucha (hasta 8)

DNS port
Puerto DNS

Enable loopback traffic metrics
Activar métricas de tráfico en bucle local

Allowed client networks (empty serves every source)
Redes cliente permitidas (vacío: se atiende cualquier origen)

Request slots per source (1–128)
Ranuras de solicitud por origen (1–128)

Primary HTTPS URL
URL HTTPS principal

Primary bootstrap IPs
IP de arranque principales

Backup HTTPS URL
URL HTTPS de respaldo

Backup bootstrap IPs
IP de arranque de respaldo

Primary deadline share (1–99%)
Parte del plazo para el principal (1–99%)

Parallel request delay (ms)
Retardo de la solicitud paralela (ms)

Enable backup upstream
Activar el ascendente de respaldo

Delay and race backup requests
Retardar y lanzar en paralelo las solicitudes de respaldo

Prefer HTTP/3 with fallback
Preferir HTTP/3 con alternativa

Pad EDNS requests
Añadir relleno a las solicitudes EDNS

Forward client subnet (ECS) to the upstream
Reenviar la subred del cliente (ECS) al ascendente

Use transaction ID 0 for eligible DoH requests
Usar el ID de transacción 0 en las solicitudes DoH aptas

Stale answer window (1–259200 s)
Ventana de respuestas caducadas (1–259200 s)

Blocklist files (one per line)
Archivos de listas de bloqueo (uno por línea)

Allowlist files (one per line)
Archivos de listas de permitidos (uno por línea)

Block response (refused / nxdomain / nodata / null)
Respuesta de bloqueo (refused / nxdomain / nodata / null)

File check interval (ms; 0 disables)
Intervalo de comprobación de archivos (ms; 0 lo desactiva)

Enable DNS cache
Activar la caché DNS

Answer from expired cache entries when upstreams fail
Responder con entradas de caché caducadas cuando fallen los ascendentes

Enable domain filtering
Activar el filtrado de dominios

Upstream connections (1–16)
Conexiones ascendentes (1–16)

TCP connections per source (1–128)
Conexiones TCP por origen (1–128)

UDP reply ceiling (512–4096 bytes)
Tamaño máximo de respuesta UDP (512–4096 bytes)

Checking policy files with the resolver…
Comprobando los archivos de política con el resolutor…

Select {0}
Seleccionar: {0}

Select
Seleccionar

DNSProxy · Resolver options
DNSProxy · Opciones del resolutor

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
Los ajustes se aplican al próximo resolutor iniciado por esta ventana. Los servicios existentes y el DNS de los adaptadores no cambian.

Reset changes
Deshacer cambios

Close
Cerrar

Validate and apply
Validar y aplicar

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
Las credenciales guardadas, los parámetros de consulta y los fragmentos se ocultan. Dejar este campo sin cambios conserva la URL completa original; editarlo sustituye esa URL.

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
Un valor numérico ADDRESS o ADDRESS/PREFIX por línea (hasta 64). Cuando se define, el bucle local deja de estar implícito: añada 127.0.0.0/8 y ::1 para conservar los clientes locales.

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
Solo se usa con un ascendente de respaldo. Un porcentaje mayor deja menos tiempo al respaldo tras un intento lento del principal.

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
Introduzca hasta ocho IP numéricas separadas por comas. Cambiar el nombre de host del proveedor borra la lista anterior, salvo que se haya editado.

One complete file path per line. Spaces are part of the path; Browse appends a file.
Una ruta de archivo completa por línea. Los espacios forman parte de la ruta; «Examinar» añade un archivo.

One numeric IPv4 or IPv6 address per line; commas are also accepted.
Una dirección IPv4 o IPv6 numérica por línea; también se aceptan comas.

Browse…
Examinar…
"""
