// DNSProxy native Mac app: Spanish.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let spanish = #"""
Other devices may reach your resolver. No client network restrictions are configured.
Otros dispositivos pueden llegar a su resolutor. No hay restricciones de redes cliente configuradas.

Other devices on the allowed networks may reach your resolver.
Otros dispositivos de las redes permitidas pueden llegar a su resolutor.

Forwarding ECS can disclose client subnet information to the provider.
Reenviar ECS puede revelar al proveedor la subred del cliente.

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
Las solicitudes paralelas retardadas pueden enviar una consulta lenta a ambos proveedores antes de que falle el primer intento.

Failover can send the same DNS query to both providers.
La conmutación por error puede enviar la misma consulta DNS a ambos proveedores.

{0} must be between {1} and {2}.
El valor de «{0}» debe estar entre {1} y {2}.

Choose a readable file for each list and CA bundle.
Elija un archivo legible para cada lista y para el paquete de CA.

Choose at least one blocklist and at most 64 list files in total.
Elija al menos una lista de bloqueo y como máximo 64 archivos de lista en total.

Choose a block response.
Elija una respuesta de bloqueo.

File check interval
Intervalo de comprobación de archivos

File checks need 0 or at least 100 ms.
La comprobación de archivos requiere 0 o al menos 100 ms.

Use up to eight numeric bootstrap addresses.
Use hasta ocho direcciones de arranque numéricas.

Check both HTTPS URLs.
Compruebe ambas URL HTTPS.

Choose a different host or port for the backup resolver.
Elija un host o un puerto distinto para el resolutor de respaldo.

Primary deadline share
Parte del plazo para el proveedor principal

The client network list is too long.
La lista de redes cliente es demasiado larga.

Use up to 64 client addresses or networks.
Use hasta 64 direcciones o redes cliente.

Use numeric client addresses or networks such as 127.0.0.0/8.
Use direcciones o redes cliente numéricas, por ejemplo 127.0.0.0/8.

Check the client network prefix.
Compruebe el prefijo de la red cliente.

Network prefix
Prefijo de red

Choose one to eight numeric DNS listener addresses.
Elija de una a ocho direcciones de escucha DNS numéricas.

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
Use direcciones de escucha IPv4 o IPv6 numéricas, únicas y sin identificador de zona.

Use a DNS port from 1024 to 65535.
Use un puerto DNS entre 1024 y 65535.

Choose a separate metrics port from 1024 to 65535.
Elija un puerto de métricas distinto, entre 1024 y 65535.

Cache entries
Entradas de la caché

Enable the cache to serve stale answers.
Active la caché para servir respuestas caducadas.

Stale window in seconds
Ventana de respuestas caducadas en segundos

The HTTPS connection deadline must fit within the total deadline.
El plazo de conexión HTTPS debe caber dentro del plazo total.

Parallel request delay
Retardo de la solicitud paralela

Parallel requests require a backup and a delay below the total HTTPS deadline.
Las solicitudes paralelas requieren un proveedor de respaldo y un retardo inferior al plazo HTTPS total.

Resolver settings
Ajustes del resolutor

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
Los cambios se aplican la próxima vez que inicie el resolutor incluido. El DNS del sistema y los servicios en ejecución no cambian.

Settings section
Sección de ajustes

Listeners
Escucha

Upstreams
Servidores ascendentes

Cache & filtering
Caché y filtrado

Limits
Límites

Review network and privacy changes
Revise los cambios de red y privacidad

Cancel
Cancelar

Apply settings
Aplicar ajustes

DNS listeners
Direcciones de escucha DNS

Listen addresses
Direcciones de escucha

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
Introduzca hasta ocho direcciones IPv4 o IPv6, separadas por comas o saltos de línea. Use 127.0.0.1 o ::1 solo para este Mac.

DNS port
Puerto DNS

Enable loopback metrics
Activar métricas en bucle local

Metrics port
Puerto de métricas

Monitoring uses 127.0.0.1 and needs a separate port.
La supervisión usa 127.0.0.1 y necesita un puerto distinto.

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
El resolutor puede funcionar sin métricas. Los gráficos de consultas y los totales de tráfico no estarán disponibles.

Client access
Acceso de clientes

Allowed networks
Redes permitidas

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
Una lista vacía acepta cualquier cliente que pueda conectarse. Introduzca hasta 64 direcciones o redes CIDR. Incluya 127.0.0.0/8 y ::1 de forma explícita si los clientes locales necesitan acceso.

Primary DNS over HTTPS
DNS sobre HTTPS principal

Primary HTTPS URL
URL HTTPS principal

Primary bootstrap IPs
IP de arranque principales

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
Use hasta ocho IP de arranque separadas por comas para cada nombre de host. Cambiar de host borra sus direcciones. Deje este campo vacío para los extremos HTTPS numéricos.

Backup provider
Proveedor de respaldo

Enable failover
Activar conmutación por error

Backup HTTPS URL
URL HTTPS de respaldo

Backup bootstrap IPs
IP de arranque de respaldo

1–99% of the total HTTPS deadline
1–99 % del plazo HTTPS total

Race a delayed backup request
Lanzar en paralelo una solicitud de respaldo retardada

Parallel request delay (ms)
Retardo de la solicitud paralela (ms)

Below the total HTTPS deadline
Inferior al plazo HTTPS total

Both providers may receive the same query. Choose providers with compatible policies.
Ambos proveedores pueden recibir la misma consulta. Elija proveedores con políticas compatibles.

Transport and privacy
Transporte y privacidad

Prefer HTTP/3 with fallback
Preferir HTTP/3 con alternativa

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
No disponible: la libcurl del sistema de este Mac no admite HTTP/3. Las solicitudes usan HTTP/2.

Startup requires a libcurl build with HTTP/3 support.
El inicio requiere una versión de libcurl compatible con HTTP/3.

Pad EDNS requests
Añadir relleno a las solicitudes EDNS

Use transaction ID 0 for eligible requests
Usar el identificador de transacción 0 en las solicitudes aptas

Forward EDNS Client Subnet (ECS)
Reenviar la subred de cliente EDNS (ECS)

This can reveal a client’s network to upstream providers.
Esto puede revelar la red de un cliente a los proveedores ascendentes.

Custom CA bundle
Paquete de CA personalizado

Remove
Eliminar

Choose…
Elegir…

Choose a PEM CA bundle
Elegir un paquete de CA en formato PEM

Choose a CA bundle
Elegir un paquete de CA

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
Las autoridades de certificación seleccionadas se aplican a ambos proveedores. La verificación del nombre de host HTTPS sigue activa.

Optional
Opcional

Answer cache
Caché de respuestas

Enable cache
Activar caché

Serve expired answers if upstreams fail
Servir respuestas caducadas si fallan los servidores ascendentes

Stale answer window (s)
Ventana de respuestas caducadas (s)

Domain filtering
Filtrado de dominios

Enable filtering
Activar filtrado

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
Seleccione al menos una lista de bloqueo. Se pueden comprobar hasta 64 archivos a la vez antes de aplicar los ajustes.

Blocklists
Listas de bloqueo

Allowlist exceptions
Excepciones permitidas

Block response
Respuesta de bloqueo

File check interval (ms)
Intervalo de comprobación de archivos (ms)

100–86400000 or 0 to disable
100–86400000, o 0 para desactivar

Add files…
Añadir archivos…

Choose at most 64 policy files across both lists.
Elija como máximo 64 archivos de política entre ambas listas.

Add files to {0}
Añadir archivos: {0}

Remove {0}
Eliminar: {0}

Connections, timeouts and reply size
Conexiones, plazos y tamaño de respuesta

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
Los límites por origen se aplican a cada dirección IPv4 o a cada /64 de IPv6. El plazo de conexión debe caber dentro del plazo HTTPS total.

Restore default limits
Restablecer límites predeterminados

Checking settings…
Comprobando ajustes…

Restore all defaults
Restablecer todos los valores predeterminados

Defaults restored in this editor. Validate and apply to keep them.
Valores predeterminados restablecidos en este editor. Valide y aplique para conservarlos.

Put every resolver setting back to its built-in value. Nothing changes until you apply.
Devuelve cada ajuste del resolutor a su valor original. Nada cambia hasta que aplique.

Validate and apply
Validar y aplicar

Background and startup
Segundo plano e inicio

Keep running in the menu bar when the window closes
Seguir en la barra de menús al cerrar la ventana

Start the resolver when DNSProxy opens
Iniciar el resolutor al abrir DNSProxy

Open DNSProxy at login
Abrir DNSProxy al iniciar sesión

Notify me if the resolver stops or fails over
Avisarme si el resolutor se detiene o conmuta al respaldo

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
macOS no cambió el ítem de inicio. Mueva DNSProxy a Aplicaciones o use Ajustes del Sistema › General › Ítems de inicio.

Allow notifications for DNSProxy in System Settings › Notifications first.
Permita primero las notificaciones de DNSProxy en Ajustes del Sistema › Notificaciones.

DNS port {0}
Puerto DNS {0}

Open DNSProxy
Abrir DNSProxy

Stop resolver
Detener resolutor

Disconnect
Desconectar

Start resolver
Iniciar resolutor

Quit DNSProxy
Salir de DNSProxy

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
HTTP/3 no está disponible con la libcurl del sistema de este Mac. Desactive «Preferir HTTP/3».

Check the settings before starting.
Compruebe los ajustes antes de iniciar.

Stop the session before editing.
Detenga la sesión antes de editar.

A session is already running.
Ya hay una sesión en curso.

Check the listener and upstream settings.
Compruebe los ajustes de escucha y del servidor ascendente.

DNSProxy is using the backup provider
DNSProxy está usando el proveedor de respaldo

The primary DNS provider did not answer in time.
El proveedor DNS principal no respondió a tiempo.

Collect a sample before exporting.
Recoja una muestra antes de exportar.

The DNSProxy resolver stopped
El resolutor de DNSProxy se detuvo

It exited on its own. Open DNSProxy to check ports and settings.
Se cerró por sí solo. Abra DNSProxy para comprobar los puertos y los ajustes.

Use port numbers from 1024 to 65535.
Use números de puerto entre 1024 y 65535.

Choose different ports for DNS and metrics.
Elija puertos distintos para DNS y métricas.

Use an HTTPS address without credentials, escapes, a query or a fragment.
Use una dirección HTTPS sin credenciales, secuencias de escape, consulta ni fragmento.

Leave the bootstrap field empty for a numeric upstream.
Deje vacío el campo de arranque para un servidor ascendente numérico.

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
Use hasta ocho direcciones IP numéricas separadas por comas, o deje el arranque vacío.

Sampling and appearance
Muestreo y apariencia

Refresh every {0} s
Actualizar cada {0} s

Timeout {0} s
Tiempo de espera {0} s

History · {0} samples
Historial · {0} muestras

Show charts
Mostrar gráficos

Appearance
Apariencia

System
Sistema

Light
Claro

Dark
Oscuro

Last good sample
Última muestra válida

{0} s ago
hace {0} s

Collection
Recogida

Interval
Intervalo

Waiting for baseline
Esperando la referencia

Detected resets
Reinicios detectados

Start a resolver or connect to a local metrics port.
Inicie un resolutor o conéctese a un puerto de métricas local.

Sample health
Estado del muestreo

No fresh interval. A snapshot will identify the last sample as retained.
No hay un intervalo reciente. Una instantánea marcará la última muestra como retenida.

Next launch · redacted preview
Próximo inicio · vista previa censurada

Export monitoring snapshot…
Exportar instantánea de supervisión…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
Guarda en JSON los contadores agregados, las tasas, los valores de los gráficos y el estado de las muestras. El registro, el comando y las rutas quedan fuera del archivo.

Session log
Registro de la sesión

Clear
Borrar

No events yet.
Aún no hay eventos.

Snapshot saved.
Instantánea guardada.

Could not export this snapshot. Check write access and retry.
No se pudo exportar esta instantánea. Compruebe el permiso de escritura y vuelva a intentarlo.

The bundled policy validator is unavailable.
El validador de políticas incluido no está disponible.

The bundled resolver could not check these files.
El resolutor incluido no pudo comprobar estos archivos.

Policy validation timed out after 30 seconds.
La validación de la política agotó el tiempo tras 30 segundos.

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
El resolutor rechazó estas listas. Compruebe el acceso a los archivos y la sintaxis de los dominios. Los ajustes no han cambiado.

Last exit {0}
Último código de salida {0}

Demo mode leaves local processes and services untouched.
El modo de demostración no toca los procesos ni los servicios locales.

Resolver instance
Instancia del resolutor

Choose a resolver
Elegir un resolutor

Launched by this window
Iniciado por esta ventana

PID {0} · Unavailable
PID {0} · No disponible

Packaged system service
Servicio del sistema instalado

Process unavailable. Check permissions or select a running resolver.
Proceso no disponible. Compruebe los permisos o seleccione un resolutor en ejecución.

Select a readable resolver to inspect its resources and startup options.
Seleccione un resolutor legible para inspeccionar sus recursos y opciones de inicio.

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
La inspección de procesos es de solo lectura. Las lecturas de tráfico siguen de forma independiente al puerto de métricas conectado.

Process ID
ID del proceso

Uptime
Tiempo de actividad

CPU · one core
CPU · un núcleo

Peak sampled CPU
Pico de CPU medido

Resident memory
Memoria residente

Peak sampled memory
Pico de memoria medido

Threads
Hilos

Startup options
Opciones de inicio

Loopback metrics port
Puerto de métricas en bucle local

Off
Desactivado

Other argument values are hidden for privacy.
Los demás valores de argumentos se ocultan por privacidad.

Connect to loopback port {0}
Conectar al puerto local {0}

Startup arguments unavailable or unrecognized.
Argumentos de inicio no disponibles o no reconocidos.

View
Vista

Queries
Consultas

Queries per second
Consultas por segundo

queries per second
consultas por segundo

Latency
Latencia

Latency (ms)
Latencia (ms)

milliseconds
milisegundos

Local resolver
Resolutor local

Upstream HTTPS URL
URL HTTPS ascendente

HTTPS resolver URL
URL del resolutor HTTPS

Enter an HTTPS URL without credentials, query parameters or a fragment.
Introduzca una URL HTTPS sin credenciales, parámetros de consulta ni fragmento.

Bootstrap IP
IP de arranque

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
Use hasta ocho direcciones IP separadas por comas para un nombre de host. Déjelo vacío para los hosts HTTPS numéricos.

Check settings. {0}
Compruebe los ajustes. {0}

Synthetic data only
Solo datos sintéticos

Run the bundled resolver with these settings (⌘R)
Ejecutar el resolutor incluido con estos ajustes (⌘R)

Connect to existing resolver
Conectar a un resolutor existente

Use the metrics port to monitor an existing resolver (⌘K)
Usar el puerto de métricas para supervisar un resolutor existente (⌘K)

Close the demo and launch normally for live monitoring.
Cierre la demostración e inicie normalmente para supervisar en vivo.

Only the metrics port applies here. Disconnect to edit settings.
Aquí solo se aplica el puerto de métricas. Desconecte para editar los ajustes.

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
Detenga para editar los ajustes. Al cerrar esta ventana el resolutor sigue en marcha; use el ítem de la barra de menús o Salir para detenerlo.

Stop to edit settings. Closing this window also stops the resolver it started.
Detenga para editar los ajustes. Al cerrar esta ventana también se detiene el resolutor que inició.

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
Iniciar reenvía las consultas aptas a su proveedor HTTPS. Conectar solo usa el puerto de métricas.

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
Los totales abarcan toda la vida del resolutor. Las entradas de la caché y las consultas en curso muestran la última lectura.

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
Iniciar un resolutor no cambia el DNS del sistema. Envíe consultas a su puerto DNS local para ver tráfico.

Resolver options…
Opciones del resolutor…

Resume
Reanudar

Pause
Pausar

Sample now
Muestrear ahora

Resolver activity
Actividad del resolutor

Monitor status
Estado de la supervisión

UDP and TCP queries received since this resolver started.
Consultas UDP y TCP recibidas desde que se inició este resolutor.

Queries answered from the cache.
Consultas respondidas desde la caché.

Unexpired entries in the cache right now.
Entradas no caducadas que hay ahora en la caché.

DNS over HTTPS requests sent to the upstream provider.
Solicitudes de DNS sobre HTTPS enviadas al proveedor ascendente.

Failed upstream requests, including timeouts.
Solicitudes ascendentes fallidas, incluidos los tiempos de espera agotados.

Queries currently waiting for an upstream reply.
Consultas que esperan ahora una respuesta ascendente.

Unavailable
No disponible

Latest {0}
Último valor: {0}

Waiting for interval data.
Esperando datos del intervalo.

Intervals: {0}
Intervalos: {0}

Latest
Último valor

Interval {0}
Intervalo {0}

Idle
Inactivo

Paused
En pausa

Demo
Demostración

Ready to start
Listo para iniciar

Invalid port
Puerto no válido

Connecting
Conectando

Invalid settings
Ajustes no válidos

Starting
Iniciando

Launched
Iniciado

Running
En ejecución

Connected
Conectado

Disconnected
Desconectado

Stopping
Deteniendo

Stopped
Detenido

Exited
Finalizado

Start a local resolver or connect to an existing metrics listener.
Inicie un resolutor local o conéctese a un puerto de métricas existente.

Synthetic data. No listener or DNS requests.
Datos sintéticos. Sin escucha ni solicitudes DNS.

Options validated for the next local resolver.
Opciones validadas para el próximo resolutor local.

Use a metrics port from 1024 to 65535.
Use un puerto de métricas entre 1024 y 65535.

Reading aggregate metrics from the local resolver.
Leyendo las métricas agregadas del resolutor local.

Reinstall the app with its matching resolver.
Reinstale la app con el resolutor correspondiente.

The resolver could not start. Check the app installation.
El resolutor no pudo iniciarse. Compruebe la instalación de la app.

Waiting for the local resolver to open its listeners.
Esperando a que el resolutor local abra sus puertos de escucha.

Metrics are disabled. Check process status in the inspector.
Las métricas están desactivadas. Compruebe el estado del proceso en el inspector.

DNS on {0} · port {1}. System DNS unchanged.
DNS en {0} · puerto {1}. DNS del sistema sin cambios.

Read-only monitoring. Disconnecting leaves the resolver running.
Supervisión de solo lectura. Al desconectar, el resolutor sigue en marcha.

No valid metrics. Try a manual refresh.
No hay métricas válidas. Pruebe una actualización manual.

No valid metrics. Check the local listener and port. Retrying.
No hay métricas válidas. Compruebe la escucha local y el puerto. Reintentando.

Monitoring stopped. The existing resolver was left running.
Supervisión detenida. El resolutor existente sigue en marcha.

Waiting for the local resolver to exit.
Esperando a que el resolutor local termine.

The local resolver did not respond and was forced to quit.
El resolutor local no respondió y se forzó su cierre.

The local resolver has stopped.
El resolutor local se ha detenido.

Resolver exit code {0}. Check ports and policy settings.
Código de salida del resolutor: {0}. Compruebe los puertos y los ajustes de política.

Cache hits
Aciertos de caché

Upstream
Ascendente

Failures
Fallos

In flight
En curso

Overview
Resumen

Monitoring
Supervisión

Process
Proceso

Diagnostics
Diagnóstico

All
Todas

Client p95
Cliente p95

Upstream p95
Ascendente p95

Upstream connections
Conexiones ascendentes

TCP connections per source
Conexiones TCP por origen

Requests per source
Solicitudes por origen

TCP idle timeout (ms)
Tiempo de inactividad TCP (ms)

TCP read and write deadline (ms)
Plazo de lectura y escritura TCP (ms)

HTTPS connection deadline (ms)
Plazo de conexión HTTPS (ms)

Total HTTPS deadline (ms)
Plazo HTTPS total (ms)

UDP reply ceiling (bytes)
Tamaño máximo de respuesta UDP (bytes)

Checking…
Comprobando…

Not loaded
No cargado

Waiting
En espera

Scheduled
Programado

Loaded
Cargado

Recent interval
Intervalo reciente

Estimated latency
Latencia estimada

Client DNS replies
Respuestas DNS a clientes

Upstream attempts
Intentos ascendentes

Upstream endpoints
Extremos ascendentes

Mean transfer durations
Duraciones medias de transferencia

Cache and filtering
Caché y filtrado

Capacity and TCP
Capacidad y TCP

Duration
Duración

Resolver uptime
Tiempo de actividad del resolutor

Reset
Reiniciado

Live
En vivo

Baseline
Referencia

All queries
Todas las consultas

UDP queries
Consultas UDP

TCP queries
Consultas TCP

Cache hit rate
Tasa de aciertos de caché

Upstream failure rate
Tasa de fallos ascendentes

Connection reuse
Reutilización de conexiones

Client p50
Cliente p50

Client p99
Cliente p99

Upstream p50
Ascendente p50

Upstream p99
Ascendente p99

Started
Iniciadas

Completed
Completadas

Successful
Correctas

Failed
Fallidas

Timed out
Tiempo agotado

Reused connections
Conexiones reutilizadas

New connections
Conexiones nuevas

HTTP/1 replies
Respuestas HTTP/1

HTTP/2 replies
Respuestas HTTP/2

HTTP/3 replies
Respuestas HTTP/3

Primary attempts
Intentos del principal

Primary replies
Respuestas del principal

Primary failures
Fallos del principal

Primary race wins
Carreras ganadas por el principal

Backup attempts
Intentos del respaldo

Backup replies
Respuestas del respaldo

Backup failures
Fallos del respaldo

Backup race wins
Carreras ganadas por el respaldo

Hedges started
Solicitudes paralelas iniciadas

Hedges suppressed
Solicitudes paralelas evitadas

Hedges cancelled
Solicitudes paralelas canceladas

Queue
Cola

First byte
Primer byte

Cache misses
Fallos de caché

Stale replies
Respuestas caducadas

Satisfied queries
Consultas atendidas

Blocked queries
Consultas bloqueadas

Blocked aliases
Alias bloqueados

Coalesced UDP queries
Consultas UDP agrupadas

Deny entries
Entradas de bloqueo

Allow entries
Entradas permitidas

Policy generation
Generación de la política

Policy age
Antigüedad de la política

Policy memory
Memoria de la política

Successful reloads
Recargas correctas

Failed reloads
Recargas fallidas

Active attempts
Intentos activos

TCP clients
Clientes TCP

Overload rejections
Rechazos por sobrecarga

Rejected by source limit
Rechazadas por el límite de origen

Rejected by capacity
Rechazadas por capacidad

TCP accepted
TCP aceptadas

TCP closed
TCP cerradas

Idle timeouts
Tiempos de inactividad agotados

I/O timeouts
Tiempos de E/S agotados

Invalid queries
Consultas no válidas

Invalid replies
Respuestas no válidas

Truncated replies
Respuestas truncadas
"""#
}
