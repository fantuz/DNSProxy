"""DNSProxy desktop monitor: Simplified Chinese.

Blocks of two lines: the English text, then its translation. Edit the second
line only. tests/test_gui_i18n.py checks keys, placeholders, numbers and
technical terms.
"""

TEXT = r"""
System
跟随系统

Light
浅色

Dark
深色

DISCONNECTED
已断开

STALE
数据过期

PAUSED
已暂停

CONNECTING
正在连接

DEMO
演示

LIVE
实时

Connecting…
正在连接…

Pause automatic sampling; Refresh now still takes one sample
暂停自动采样；“立即刷新”仍会采集一个样本

Start a separate resolver owned by this window
启动一个由此窗口管理的独立解析器

Detecting local DNSProxy
正在检测本地 DNSProxy

Automatic, or 9090
自动，或 9090

Read only 127.0.0.1:PORT/metrics. Enable loopback metrics on an existing service explicitly, or use Start resolver.
只读取 127.0.0.1:PORT/metrics。请在现有服务上明确启用回环指标，或使用“启动解析器”。

Recent interval · client replies and upstream attempts
最近间隔 · 客户端应答与上游尝试

Query activity
查询活动

Waiting for the first sample
正在等待第一个样本

Observed query rates against elapsed time. Gaps separate paused or failed sampling; no synthetic points are inserted.
观测到的查询速率随时间的变化。空缺表示采样暂停或失败；不会插入合成的数据点。

Waiting for activity history
正在等待活动历史

Estimated p95 · recent sampling window
估算 p95 · 最近采样窗口

p95 estimates from bounded histogram buckets over the recent sampling window. Missing data and pauses create gaps; these are not individual request traces.
根据最近采样窗口内有界直方图桶估算的 p95。缺失的数据和暂停会产生空缺；这些不是单个请求的跟踪记录。

Waiting for timing samples
正在等待耗时样本

This monitor reads available native process/service status and the existing loopback /metrics listener. It does not change a monitored service or system DNS. The Launch resolver tab can start a separate ordinary-user process.
此监视器读取可用的本机进程和服务状态，以及现有的回环 /metrics 监听端口。它不会更改被监视的服务或系统 DNS。“运行解析器”标签页可以以普通用户身份启动一个独立进程。

Incoming-query activity is inferred from counter changes between samples. This is not a packet capture: client addresses, query names and query contents are neither collected nor shown.
传入查询的活动是根据两次采样之间计数器的变化推算的。这不是抓包：客户端地址、查询名称和查询内容既不收集也不显示。

The HTTP version preference is a startup setting. Actual HTTP/1, HTTP/2 and HTTP/3 reply counters show what libcurl used; preferring HTTP/3 does not prove that HTTP/3 was negotiated.
HTTP 版本偏好是一项启动设置。实际的 HTTP/1、HTTP/2 和 HTTP/3 应答计数器显示 libcurl 使用了什么；优先使用 HTTP/3 并不证明已协商使用 HTTP/3。

Mean upstream time is the lifetime mean across completed attempts, including failures. Satisfied queries count complete NOERROR or NXDOMAIN replies written to client sockets; truncated replies, other DNS errors and local policy blocks are excluded. Attempts, client queries, coalesced queries and cache hits have different denominators.
平均上游耗时是已完成尝试（包括失败的尝试）在整个运行期内的平均值。已满足的查询统计写入客户端套接字的完整 NOERROR 或 NXDOMAIN 应答；截断的应答、其他 DNS 错误和本地策略拦截不计入。尝试、客户端查询、合并的查询和缓存命中的分母各不相同。

Traffic bytes and system interface throughput are not exposed by the daemon. They are not estimated from query counts. An unavailable metric is shown as a dash, rather than a zero.
守护进程不提供流量字节数和系统接口吞吐量。它们不会根据查询数量估算。不可用的指标显示为短横线，而不是零。

Pause switches to on-demand sampling with Refresh now. Automatic polling also stops while the window is unmapped. Closing the GUI stops its owned resolver; external daemons and services keep running.
暂停后改为通过“立即刷新”按需采样。窗口未显示时，自动轮询也会停止。关闭界面会停止由它启动的解析器；外部守护进程和服务继续运行。

Use the instance selector when several resolvers run. Service state is read independently from the platform service manager and never changes the daemon. If process metadata is restricted, --metrics-port PORT offers traffic-only monitoring without root privileges or inferred startup settings.
有多个解析器在运行时，请使用实例选择器。服务状态从平台的服务管理器独立读取，绝不会更改守护进程。如果进程元数据受限，--metrics-port PORT 可提供仅流量的监视，无需 root 权限，也不推断启动设置。

Percentiles are estimates interpolated from bounded histogram buckets over recent samples. Client timings include complete UDP/TCP replies, cache hits, policy blocks and DNS errors. Attempt timings include completed failures but exclude cancelled losing races. No query log is collected. A dash means insufficient samples or an older daemon without histograms; above range means the final unbounded bucket.
百分位数是根据最近样本中有界直方图桶插值得到的估算值。客户端耗时包括完整的 UDP/TCP 应答、缓存命中、策略拦截和 DNS 错误。尝试耗时包括已完成的失败，但不包括被取消的落败竞速。不收集查询日志。短横线表示样本不足或较旧的守护进程没有直方图；“超出范围”表示最后一个无界桶。

Sampling every {0} s · Read only
每 {0} 秒采样 · 只读

Recent interval values use changes between consecutive successful samples. Idle ratios and unsupported metrics appear as a dash. Capacity and policy values describe the latest sample; overview totals describe daemon lifetime.
最近间隔的数值使用连续两次成功采样之间的变化。空闲时的比率和不支持的指标显示为短横线。容量和策略数值描述最新样本；概览中的总计描述守护进程的整个运行期。

Export DNSProxy monitoring snapshot
导出 DNSProxy 监控快照

Save
保存

Cancel
取消

System follows the GTK theme preference. GTK on Windows and macOS may not read the operating system's setting; choose Light or Dark there. The choice is saved for this user account.
“跟随系统”遵循 GTK 的主题偏好。在 Windows 和 macOS 上，GTK 可能读不到操作系统的设置；这时请选择浅色或深色。所选项会为此用户账户保存。

A timeout retains the last statistics and marks them as stale. Peak sampled values belong to the selected resolver in this GUI session; exact latency maxima belong to the daemon lifetime. Changing the refresh interval changes rate averaging and sampled peaks.
超时后会保留最后的统计数据并标记为过期。采样峰值属于本次界面会话中所选的解析器；精确的延迟最大值属于守护进程的整个运行期。更改刷新间隔会改变速率的平均方式和采样峰值。

Start a separate resolver as your desktop user. Stop and close affect only the resolver started by this window. Existing services and system DNS are unchanged.
以您的桌面用户身份启动一个独立解析器。停止和关闭只影响由此窗口启动的解析器。现有服务和系统 DNS 保持不变。

Preview a validated command; URL credentials and query values are hidden
预览已验证的命令；URL 凭据和查询值已隐藏

Options validated · Start launches a new GUI-owned resolver
选项已验证 · “启动”会启动一个由界面管理的新解析器

Resolver diagnostics
解析器诊断

Recent output from a resolver started by this window. The log is bounded; URL credentials and query values are hidden. External service logs retain their operating-system permissions.
由此窗口启动的解析器的最近输出。日志有长度上限；URL 凭据和查询值已隐藏。外部服务的日志保留其操作系统权限。

Save aggregate metrics and resource readings as JSON. URLs, startup arguments, file paths and resolver logs are excluded.
以 JSON 保存汇总指标和资源读数。不包含 URL、启动参数、文件路径和解析器日志。

Aggregate metrics only
仅汇总指标

No GUI-owned resolver has been started
尚未启动由界面管理的解析器

Starting the selected resolver…
正在启动所选解析器…

Started PID {0} · waiting for readiness
已启动 PID {0} · 正在等待就绪

Stopping the GUI-owned resolver…
正在停止由界面管理的解析器…

Disconnected · last values retained
已断开 · 保留最后的数值

Connect to a loopback metrics port to resume monitoring
连接到回环指标端口以恢复监控

Reading the selected instance
正在读取所选实例

PID {0} · DNS port {1} · metrics {2}
PID {0} · DNS 端口 {1} · 指标 {2}

On demand
按需

Every {0} s
每 {0} 秒

{0} · Last good traffic sample {1} s ago
{0} · 上次有效流量样本在 {1} 秒前

Read-only startup settings. Omitted flags use the current C defaults; these are not measurements of negotiated transport or dynamic policy state.
只读的启动设置。省略的选项使用 C 代码中的当前默认值；这些不是对已协商传输或动态策略状态的测量。

DNSProxy · Desktop monitor
DNSProxy · 桌面监视器

Pause
暂停

Refresh now
立即刷新

Resolver options…
解析器选项…

Start resolver
启动解析器

Stop launched resolver
停止已启动的解析器

Demo mode · resolver launch is disabled
演示模式 · 已停用解析器启动

Ready · options apply to the next GUI-owned resolver
就绪 · 选项将用于下一个由界面管理的解析器

Monitoring connection
监控连接

Resolver instance
解析器实例

Automatic selection
自动选择

Reconnect
重新连接

Local metrics port
本地指标端口

Connect
连接

Disconnect
断开连接

DEMO · All values are synthetic. No DNS requests or listeners are created.
演示 · 所有数值均为合成数据。不会创建 DNS 请求或监听端口。

All queries
全部查询

QUERIES / SECOND
查询 / 秒

Latency history
延迟历史

Client reply p95
客户端应答 p95

Upstream attempt p95
上游尝试 p95

MILLISECONDS
毫秒

Estimated latency · last 60 sampling intervals
估算延迟 · 最近 60 个采样间隔

DNS traffic
DNS 流量

Cache and filtering
缓存与过滤

DoH upstream
DoH 上游

Daemon load
守护进程负载

Overview
概览

Waiting for a readable DNSProxy process…
正在等待可读取的 DNSProxy 进程…

Startup options
启动选项

How to read this
如何阅读这些数据

Saved for this user account.
已为此用户账户保存。

Could not save this choice; it applies to this session only.
无法保存此选择；它仅在本次会话中生效。

Sample health
采样状况

Completed upstream attempts · recent interval
已完成的上游尝试 · 最近间隔

Client DNS replies · recent interval
发给客户端的 DNS 应答 · 最近间隔

Endpoints and transfer phases · recent interval
端点与传输阶段 · 最近间隔

Cache and policy
缓存与策略

Capacity and TCP
容量与 TCP

Monitoring
监控

Collect a successful metrics sample before exporting
导出前请先成功采集一次指标样本

Monitor preferences · apply immediately
监视器偏好设置 · 立即生效

Appearance
外观

Automatic refresh
自动刷新

Show activity chart
显示活动图表

Preferences
偏好设置

Preview command
预览命令

Launch resolver
运行解析器

Stop this window's resolver before changing its startup options.
更改启动选项前，请先停止此窗口的解析器。

cache
缓存

filtering
过滤

EDNS padding
EDNS 填充

HTTP/3 preference
HTTP/3 偏好

backup upstream
备用上游

Stop the GUI-owned resolver before applying startup options
应用启动选项前，请先停止由界面管理的解析器

Validated invocation · URL credentials and query values are hidden
已验证的调用 · URL 凭据和查询值已隐藏

Export monitoring snapshot…
导出监控快照…

Diagnostics
诊断

GUI-owned PID {0} · recent output retained
界面管理的 PID {0} · 保留最近输出

Resolver exited with status {0}
解析器已退出，状态为 {0}

{0}; see Diagnostics
{0}；请查看“诊断”

Choose a metrics port from 1 to 65535, or leave it blank for automatic selection
请选择 1 到 65535 之间的指标端口，或留空以自动选择

Resume
继续

Traffic only · port {0}
仅流量 · 端口 {0}

Selected PID {0} · unavailable
所选 PID {0} · 不可用

No fresh data · last values retained
没有新数据 · 保留最后的数值

Disconnected · statistics held
已断开 · 统计数据保持不变

Waiting for metrics
正在等待指标

{0}. Enable loopback metrics on the service explicitly, or start a separate resolver from Launch resolver.
{0}。请在该服务上明确启用回环指标，或从“运行解析器”启动一个独立解析器。

No fresh metrics · last interval retained
没有新指标 · 保留最后的间隔

Running PID {0} · metrics responding
PID {0} 运行中 · 指标有响应

DEMO · Receiving metrics
演示 · 正在接收指标

Receiving metrics
正在接收指标

Traffic unavailable — last history retained
流量不可用 — 保留最后的历史

p95 estimates from histogram deltas · pauses and missing timings create gaps
根据直方图变化估算的 p95 · 暂停和缺失的耗时会产生空缺

Invocation values
调用参数值

Disabled / unset
已停用 / 未设置

{0} samples · {1} s recorded · scale 0–{2} queries/s
{0} 个样本 · 已记录 {1} 秒 · 刻度 0–{2} 次查询/秒

Monitor
监视器

GUI-owned resolver
由界面管理的解析器

Queries / second
查询 / 秒

Peak sampled QPS
采样 QPS 峰值

Satisfied queries
已满足的查询

Mean upstream time
平均上游耗时

NOERROR / NXDOMAIN
NOERROR / NXDOMAIN

SERVFAIL / REFUSED
SERVFAIL / REFUSED

Failed upstream attempts
失败的上游尝试

Cache hit ratio
缓存命中率

Reused upstream attempts
复用的上游尝试

Collecting baseline
正在采集基线

Live interval
实时间隔

Resolver counters reset · new baseline
解析器计数器已重置 · 新基线

No fresh metrics · interval unavailable
没有新指标 · 间隔不可用

Refresh interval (seconds)
刷新间隔（秒）

Metrics socket timeout (seconds)
指标套接字超时（秒）

Chart samples
图表样本数

No optional features selected
未选择可选功能

Could not start resolver: {0}
无法启动解析器：{0}

Resolver launch failed: {0}
解析器启动失败：{0}

Traffic unavailable
流量不可用

No fresh data · chart and statistics held
没有新数据 · 图表和统计数据保持不变

Waiting for the first traffic sample
正在等待第一个流量样本

Running PID {0} · traffic metrics unavailable
PID {0} 运行中 · 流量指标不可用

DNSProxy PID {0}
DNSProxy PID {0}

Process settings unavailable
进程设置不可用

Collecting baseline…
正在采集基线…

Startup options unavailable for this process. Traffic monitoring still works through loopback metrics.
此进程的启动选项不可用。流量监控仍可通过回环指标工作。

Unrecognised arguments present: defaults may differ in this daemon version.
存在无法识别的参数：此版本守护进程的默认值可能不同。

Client reply p50 / p95 / p99
客户端应答 p50 / p95 / p99

Completed attempt p50 / p95 / p99
已完成尝试 p50 / p95 / p99

UDP queries
UDP 查询

TCP queries
TCP 查询

In flight
进行中

TCP clients
TCP 客户端

Coalesced UDP queries
合并的 UDP 查询

Invalid queries / responses
无效查询 / 应答

Overload rejections
过载拒绝

Truncated UDP replies
截断的 UDP 应答

Peak sampled in flight
采样的进行中峰值

Max client reply · daemon lifetime
最长客户端应答 · 守护进程运行期

Cache hits / misses
缓存命中 / 未命中

Blocked queries / aliases
已拦截的查询 / 别名

Deny / allow entries
拒绝 / 允许条目

Blocklist reload failures
拦截列表重新加载失败

Attempts
尝试

Successful / failed attempts
成功 / 失败的尝试

Timeouts
超时

Max attempt · daemon lifetime
最长尝试 · 守护进程运行期

Failed completed attempts
失败的已完成尝试

Reused attempts / completed attempts
复用的尝试 / 已完成的尝试

HTTP/1 · HTTP/2 · HTTP/3 replies
HTTP/1 · HTTP/2 · HTTP/3 应答

Reused requests / new connections
复用的请求 / 新建连接

Primary / backup attempts
主 / 备用尝试

Parallel backups / backup wins
并行备用请求 / 备用获胜

CPU (% of one core)
CPU（单核的 %）

Peak sampled CPU
采样 CPU 峰值

Resident memory
常驻内存

Peak sampled memory
采样内存峰值

Missed traffic samples · session
错过的流量样本 · 会话

Process uptime
进程运行时间

Process ID
进程 ID

Packaged system service
已安装的系统服务

Daemon / libcurl version
守护进程 / libcurl 版本

Built HTTP/2 · HTTP/3 support
编译时的 HTTP/2 · HTTP/3 支持

Interval status
间隔状态

Observed interval
观测间隔

Last good sample age
上次有效样本的时间

Collection duration
采集耗时

Detected resets · session
检测到的重置 · 会话

Completed attempts
已完成的尝试

Successful attempts
成功的尝试

Failed attempts
失败的尝试

Timeouts / completed attempts
超时 / 已完成的尝试

Reused / completed attempts
复用 / 已完成的尝试

FORMERR / NOTIMP / BADVERS / Other
FORMERR / NOTIMP / BADVERS / 其他

Primary attempts / replies / failures
主提供商尝试 / 应答 / 失败

Backup attempts / replies / failures
备用提供商尝试 / 应答 / 失败

Primary / backup race wins
主 / 备用竞速获胜

Hedges started / suppressed / cancelled
并行请求已发起 / 已抑制 / 已取消

Mean queue time
平均排队时间

Mean TLS time
平均 TLS 时间

Mean time to first byte
平均首字节时间

Cache hits / misses · interval
缓存命中 / 未命中 · 间隔

Cache hit ratio · interval
缓存命中率 · 间隔

Live cache slots / capacity
已用缓存槽位 / 容量

Blocked queries / aliases · interval
已拦截的查询 / 别名 · 间隔

Coalesced UDP queries · interval
合并的 UDP 查询 · 间隔

Policy generation
策略代数

Policy age
策略存在时间

Policy memory
策略内存

Reload successes / failures · interval
重新加载成功 / 失败 · 间隔

Active attempts / shared slots
活动尝试 / 共享槽位

TCP clients / capacity
TCP 客户端 / 容量

Overload rejections · interval
过载拒绝 · 间隔

TCP source / capacity rejections
TCP 因来源 / 容量被拒绝

TCP idle / I/O timeouts
TCP 空闲 / I/O 超时

Resolver uptime from metrics
来自指标的解析器运行时间

Monitoring snapshot exported
监控快照已导出

Export failed: {0}
导出失败：{0}

Monitor collection failed: {0}
监视器采集失败：{0}

● {0} incoming queries since last sample
● 自上次采样以来有 {0} 次传入查询

○ Idle · no incoming queries since last sample
○ 空闲 · 自上次采样以来没有传入查询

On
开

Off
关

Explicit
显式

Default
默认

Choose a local file for the monitoring report
请为监控报告选择一个本地文件

DNS {0} · port {1}
DNS {0} · 端口 {1}

metrics {0}
指标 {0}

metrics disabled
指标已停用

Leave the bootstrap IP empty for a numeric HTTPS endpoint
对于数字形式的 HTTPS 端点，请将引导 IP 留空

Use 1..8 comma-separated unscoped numeric bootstrap IPs
请使用 1..8 个以逗号分隔、不带作用域的数字引导 IP

DNS port for a user process
用户进程的 DNS 端口

Choose the native resolver EXE, not a Windows command script
请选择解析器的本机 EXE，而不是 Windows 命令脚本

Choose the dnsp-modern executable
请选择 dnsp-modern 可执行文件

Choose 1..8 numeric listen addresses, one per line or separated by commas
请选择 1..8 个数字形式的监听地址，每行一个或用逗号分隔

Metrics port
指标端口

Primary deadline share
主提供商的时限占比

Upstream connection limit
上游连接数上限

TCP connections per source
每个来源的 TCP 连接数

Request slots per source
每个来源的请求槽位

TCP idle timeout (ms)
TCP 空闲超时（毫秒）

TCP read/write deadline (ms)
TCP 读写时限（毫秒）

DoH connection deadline (ms)
DoH 连接时限（毫秒）

DoH total deadline (ms)
DoH 总时限（毫秒）

UDP reply ceiling (bytes)
UDP 应答上限（字节）

DoH connection deadline must not exceed the total deadline
DoH 连接时限不得超过总时限

Hedge delay
并行请求延迟

Choose at most 64 client networks
最多选择 64 个客户端网络

Blocklist reload interval (ms)
拦截列表重新加载间隔（毫秒）

{0} must be {1}..{2}
“{0}”必须在 {1}..{2} 范围内

Upstreams must be HTTPS URLs without whitespace or fragments
上游必须是不含空白或片段的 HTTPS URL

DNS and metrics ports must differ
DNS 端口和指标端口必须不同

Cache entries
缓存条目

Serving stale answers requires the answer cache
提供过期应答需要应答缓存

Stale answer window (s)
过期应答窗口（秒）

Choose a different host or port for the backup upstream
请为备用上游选择不同的主机或端口

Delayed parallel requests require a backup upstream
延迟的并行请求需要备用上游

Hedge delay must be below the DoH total deadline
并行请求延迟必须低于 DoH 总时限

Client networks are numeric ADDRESS or ADDRESS/PREFIX values
客户端网络是数字形式的 ADDRESS 或 ADDRESS/PREFIX 值

Choose an existing file for --blocklist
请为 --blocklist 选择一个已存在的文件

Blocklists and allowlists may use at most 64 files in total
拦截列表和允许列表合计最多使用 64 个文件

Block response must be refused, nxdomain, nodata or null
拦截响应必须是 refused、nxdomain、nodata 或 null

Blocklist reload interval must be 0 or 100..86400000 ms
拦截列表重新加载间隔必须为 0 或 100..86400000 ms

Choose an existing file for --ca-file
请为 --ca-file 选择一个已存在的文件

Policy validation timed out after 30 seconds
策略验证在 30 秒后超时

Policy validation exited with status {0}
策略验证已退出，状态为 {0}

Choose an existing file for {0}
请为 {0} 选择一个已存在的文件

UDP and TCP listeners
UDP 和 TCP 监听

Metrics listener
指标监听

In-memory DNS cache
内存中的 DNS 缓存

Serve stale answers
提供过期应答

EDNS request padding
EDNS 请求填充

DoH transaction ID normalization
DoH 事务 ID 规范化

Forward client subnet (ECS)
转发客户端子网 (ECS)

Client allow-list
客户端允许列表

Backup upstream
备用上游

Delayed parallel upstream
延迟的并行上游

Primary bootstrap address
主引导地址

Backup bootstrap address
备用引导地址

Prefer HTTP/3 (with fallback)
优先使用 HTTP/3（可回退）

Custom CA bundle
自定义 CA 证书包

Domain blocklists
域名拦截列表

Allowlist exceptions
允许列表例外

Periodic blocklist checks
定期检查拦截列表

Multiple DNSProxy processes found; select one with --pid PID
发现多个 DNSProxy 进程；请用 --pid PID 选择一个

Service not installed
服务未安装

Endpoint does not expose DNSProxy query counters
该端点未提供 DNSProxy 查询计数器

Metrics port must be 1..65535
指标端口必须在 1..65535 范围内

Unexpected metrics content type
指标的内容类型不符合预期

Multiple DNSProxy instances found. Choose one in the instance selector.
发现多个 DNSProxy 实例。请在实例选择器中选择一个。

Metrics disabled. Start dnsp-modern with -m PORT for live traffic.
指标已停用。请使用 -m PORT 启动 dnsp-modern 以查看实时流量。

DNSProxy restarted during the sample; refresh to reconnect
DNSProxy 在采样期间重新启动；请刷新以重新连接

Cannot verify this PID's metrics port; omit --pid for traffic-only monitoring
无法验证此 PID 的指标端口；如只需监视流量，请省略 --pid

Selected process does not use that metrics port; omit --pid for traffic-only monitoring
所选进程未使用该指标端口；如只需监视流量，请省略 --pid

No DNSProxy process found. Start dnsp-modern, then refresh.
未找到 DNSProxy 进程。请启动 dnsp-modern，然后刷新。

Process settings are unavailable. Enter its loopback metrics port to monitor traffic.
进程设置不可用。请输入其回环指标端口以监视流量。

Selected PID was reused; reopen with the new PID
所选 PID 已被重新使用；请用新的 PID 重新打开

Local listeners
本地监听

Client access
客户端访问

DoH upstreams
DoH 上游

Connection limits and deadlines
连接限制与时限

Resolver executable
解析器可执行文件

Listen addresses (up to 8)
监听地址（最多 8 个）

DNS port
DNS 端口

Enable loopback traffic metrics
启用回环流量指标

Allowed client networks (empty serves every source)
允许的客户端网络（留空则为所有来源提供服务）

Request slots per source (1–128)
每个来源的请求槽位（1–128）

Primary HTTPS URL
主 HTTPS URL

Primary bootstrap IPs
主引导 IP

Backup HTTPS URL
备用 HTTPS URL

Backup bootstrap IPs
备用引导 IP

Primary deadline share (1–99%)
主提供商的时限占比（1–99%）

Parallel request delay (ms)
并行请求延迟（毫秒）

Enable backup upstream
启用备用上游

Delay and race backup requests
延迟后并行发起备用请求

Prefer HTTP/3 with fallback
优先使用 HTTP/3，可回退

Pad EDNS requests
填充 EDNS 请求

Forward client subnet (ECS) to the upstream
向上游转发客户端子网 (ECS)

Use transaction ID 0 for eligible DoH requests
对符合条件的 DoH 请求使用事务 ID 0

Stale answer window (1–259200 s)
过期应答窗口（1–259200 秒）

Blocklist files (one per line)
拦截列表文件（每行一个）

Allowlist files (one per line)
允许列表文件（每行一个）

Block response (refused / nxdomain / nodata / null)
拦截响应（refused / nxdomain / nodata / null）

File check interval (ms; 0 disables)
文件检查间隔（毫秒；0 表示停用）

Enable DNS cache
启用 DNS 缓存

Answer from expired cache entries when upstreams fail
上游失败时用已过期的缓存条目应答

Enable domain filtering
启用域名过滤

Upstream connections (1–16)
上游连接数（1–16）

TCP connections per source (1–128)
每个来源的 TCP 连接数（1–128）

UDP reply ceiling (512–4096 bytes)
UDP 应答上限（512–4096 字节）

Checking policy files with the resolver…
正在用解析器检查策略文件…

Select {0}
选择：{0}

Select
选择

DNSProxy · Resolver options
DNSProxy · 解析器选项

Settings apply to the next resolver started by this window. Existing services and adapter DNS are unchanged.
设置将用于此窗口启动的下一个解析器。现有服务和适配器 DNS 保持不变。

Reset changes
重置更改

Close
关闭

Validate and apply
验证并应用

Saved credentials, query parameters and fragments are hidden. Leaving this field unchanged retains the original full URL; editing it replaces that URL.
已保存的凭据、查询参数和片段已隐藏。保持此栏不变会保留原始的完整 URL；编辑它会替换该 URL。

One numeric ADDRESS or ADDRESS/PREFIX per line (up to 64). When set, loopback is not implied: add 127.0.0.0/8 and ::1 to keep local clients.
每行一个数字形式的 ADDRESS 或 ADDRESS/PREFIX（最多 64 个）。设置后不再默认包含回环：请加入 127.0.0.0/8 和 ::1 以保留本地客户端。

Used only with a backup upstream. A larger percentage leaves less time for the backup after a slow primary attempt.
仅在有备用上游时使用。百分比越大，主提供商尝试缓慢后留给备用的时间越少。

Enter up to eight numeric IPs separated by commas. Changing the provider hostname clears the previous list unless edited.
最多输入八个以逗号分隔的数字 IP。更改提供商的主机名会清除先前的列表，除非已编辑过。

One complete file path per line. Spaces are part of the path; Browse appends a file.
每行一个完整的文件路径。空格是路径的一部分；“浏览”会追加一个文件。

One numeric IPv4 or IPv6 address per line; commas are also accepted.
每行一个数字形式的 IPv4 或 IPv6 地址；也接受逗号。

Browse…
浏览…
"""
