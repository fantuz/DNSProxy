// DNSProxy native Mac app: Simplified Chinese.
// Blocks of two lines: the English text, then its translation. Edit the second line only.
// tests/test_macos_localization.py checks keys, placeholders, numbers and technical terms.
extension L10n {
    static let chinese = #"""
Other devices may reach your resolver. No client network restrictions are configured.
其他设备可以访问您的解析器。尚未配置客户端网络限制。

Other devices on the allowed networks may reach your resolver.
允许的网络中的其他设备可以访问您的解析器。

Forwarding ECS can disclose client subnet information to the provider.
转发 ECS 可能向提供商泄露客户端的子网信息。

Delayed parallel requests can send a slow query to both providers before the first attempt fails.
延迟的并行请求可能在首次尝试失败之前把慢查询发送给两个提供商。

Failover can send the same DNS query to both providers.
故障转移可能把同一个 DNS 查询发送给两个提供商。

{0} must be between {1} and {2}.
“{0}”必须介于 {1} 和 {2} 之间。

Choose a readable file for each list and CA bundle.
请为每个列表和 CA 证书包选择可读取的文件。

Choose at least one blocklist and at most 64 list files in total.
请至少选择一个拦截列表，列表文件总数不超过 64 个。

Choose a block response.
请选择拦截响应。

File check interval
文件检查间隔

File checks need 0 or at least 100 ms.
文件检查间隔须为 0 或至少 100 毫秒。

Use up to eight numeric bootstrap addresses.
最多使用八个数字形式的引导地址。

Check both HTTPS URLs.
请检查两个 HTTPS URL。

Choose a different host or port for the backup resolver.
请为备用解析器选择不同的主机或端口。

Primary deadline share
主提供商的时限占比

The client network list is too long.
客户端网络列表过长。

Use up to 64 client addresses or networks.
最多使用 64 个客户端地址或网络。

Use numeric client addresses or networks such as 127.0.0.0/8.
请使用数字形式的客户端地址或网络，例如 127.0.0.0/8。

Check the client network prefix.
请检查客户端网络前缀。

Network prefix
网络前缀

Choose one to eight numeric DNS listener addresses.
请选择一至八个数字形式的 DNS 监听地址。

Use unique numeric IPv4 or IPv6 listener addresses without a scope.
请使用不重复、不带作用域的数字形式 IPv4 或 IPv6 监听地址。

Use a DNS port from 1024 to 65535.
请使用 1024 到 65535 之间的 DNS 端口。

Choose a separate metrics port from 1024 to 65535.
请另选一个 1024 到 65535 之间的指标端口。

Cache entries
缓存条目

Enable the cache to serve stale answers.
请启用缓存以提供过期应答。

Stale window in seconds
过期应答窗口（秒）

The HTTPS connection deadline must fit within the total deadline.
HTTPS 连接时限必须在总时限之内。

Parallel request delay
并行请求延迟

Parallel requests require a backup and a delay below the total HTTPS deadline.
并行请求需要备用提供商，且延迟须低于 HTTPS 总时限。

Resolver settings
解析器设置

Changes apply the next time you start the bundled resolver. System DNS and running services stay unchanged.
更改将在下次启动内置解析器时生效。系统 DNS 和正在运行的服务保持不变。

Settings section
设置分区

Listeners
监听

Upstreams
上游

Cache & filtering
缓存与过滤

Limits
限制

Review network and privacy changes
检查网络与隐私方面的更改

Cancel
取消

Apply settings
应用设置

DNS listeners
DNS 监听

Listen addresses
监听地址

Enter up to eight IPv4 or IPv6 addresses, separated by commas or new lines. Use 127.0.0.1 or ::1 for this Mac only.
最多输入八个 IPv4 或 IPv6 地址，用逗号或换行分隔。仅供本 Mac 使用时请填 127.0.0.1 或 ::1。

DNS port
DNS 端口

Enable loopback metrics
启用回环指标

Metrics port
指标端口

Monitoring uses 127.0.0.1 and needs a separate port.
监控使用 127.0.0.1，并需要单独的端口。

The resolver can run without metrics. Query charts and traffic totals will be unavailable.
解析器可以在没有指标的情况下运行。查询图表和流量总计将不可用。

Client access
客户端访问

Allowed networks
允许的网络

An empty list accepts every reachable client. Enter up to 64 addresses or CIDR networks. Include 127.0.0.0/8 and ::1 explicitly if local clients need access.
列表为空时接受所有可连接的客户端。最多输入 64 个地址或 CIDR 网络。如果本地客户端需要访问，请明确加入 127.0.0.0/8 和 ::1。

Primary DNS over HTTPS
主 DNS over HTTPS

Primary HTTPS URL
主 HTTPS URL

Primary bootstrap IPs
主引导 IP

Use up to eight comma-separated bootstrap IPs per hostname. Changing the host clears its addresses. Leave this field empty for numeric HTTPS endpoints.
每个主机名最多使用八个以逗号分隔的引导 IP。更改主机会清除其地址。对于数字形式的 HTTPS 端点，请将此栏留空。

Backup provider
备用提供商

Enable failover
启用故障转移

Backup HTTPS URL
备用 HTTPS URL

Backup bootstrap IPs
备用引导 IP

1–99% of the total HTTPS deadline
HTTPS 总时限的 1–99%

Race a delayed backup request
同时发起延迟的备用请求

Parallel request delay (ms)
并行请求延迟（毫秒）

Below the total HTTPS deadline
低于 HTTPS 总时限

Both providers may receive the same query. Choose providers with compatible policies.
两个提供商可能收到同一个查询。请选择策略相容的提供商。

Transport and privacy
传输与隐私

Prefer HTTP/3 with fallback
优先使用 HTTP/3，可回退

Not available: this Mac’s system libcurl has no HTTP/3 support. Requests use HTTP/2.
不可用：本 Mac 的系统 libcurl 不支持 HTTP/3。请求将使用 HTTP/2。

Startup requires a libcurl build with HTTP/3 support.
启动需要支持 HTTP/3 的 libcurl 版本。

Pad EDNS requests
填充 EDNS 请求

Use transaction ID 0 for eligible requests
对符合条件的请求使用事务 ID 0

Forward EDNS Client Subnet (ECS)
转发 EDNS 客户端子网 (ECS)

This can reveal a client’s network to upstream providers.
这可能向上游提供商泄露客户端所在的网络。

Custom CA bundle
自定义 CA 证书包

Remove
移除

Choose…
选择…

Choose a PEM CA bundle
选择 PEM 格式的 CA 证书包

Choose a CA bundle
选择 CA 证书包

The selected certificate authorities apply to both providers. HTTPS hostname verification stays enabled.
所选证书颁发机构对两个提供商都生效。HTTPS 主机名验证保持启用。

Optional
可选

Answer cache
应答缓存

Enable cache
启用缓存

Serve expired answers if upstreams fail
上游失败时提供已过期的应答

Stale answer window (s)
过期应答窗口（秒）

Domain filtering
域名过滤

Enable filtering
启用过滤

Select at least one blocklist. Up to 64 files can be checked together before applying settings.
请至少选择一个拦截列表。应用设置前最多可同时检查 64 个文件。

Blocklists
拦截列表

Allowlist exceptions
允许列表例外

Block response
拦截响应

File check interval (ms)
文件检查间隔（毫秒）

100–86400000 or 0 to disable
100–86400000，或填 0 以停用

Add files…
添加文件…

Choose at most 64 policy files across both lists.
两个列表合计最多选择 64 个策略文件。

Add files to {0}
向“{0}”添加文件

Remove {0}
移除 {0}

Connections, timeouts and reply size
连接、超时与应答大小

Per-source limits apply to each IPv4 address or IPv6 /64. The connection deadline must fit within the total HTTPS deadline.
按来源的限制适用于每个 IPv4 地址或每个 IPv6 /64。连接时限必须在 HTTPS 总时限之内。

Restore default limits
恢复默认限制

Checking settings…
正在检查设置…

Restore all defaults
恢复所有默认值

Defaults restored in this editor. Validate and apply to keep them.
已在此编辑器中恢复默认值。验证并应用后才会保留。

Put every resolver setting back to its built-in value. Nothing changes until you apply.
将每项解析器设置恢复为内置值。应用之前不会有任何更改。

Validate and apply
验证并应用

Background and startup
后台与启动

Keep running in the menu bar when the window closes
关闭窗口后继续在菜单栏中运行

Start the resolver when DNSProxy opens
打开 DNSProxy 时启动解析器

Open DNSProxy at login
登录时打开 DNSProxy

Notify me if the resolver stops or fails over
解析器停止或发生故障转移时通知我

macOS did not change the login item. Move DNSProxy to Applications, or use System Settings › General › Login Items.
macOS 未更改登录项。请将 DNSProxy 移到“应用程序”文件夹，或使用 系统设置 › 通用 › 登录项。

Allow notifications for DNSProxy in System Settings › Notifications first.
请先在 系统设置 › 通知 中允许 DNSProxy 发送通知。

DNS port {0}
DNS 端口 {0}

Open DNSProxy
打开 DNSProxy

Stop resolver
停止解析器

Disconnect
断开连接

Start resolver
启动解析器

Quit DNSProxy
退出 DNSProxy

HTTP/3 is not available with this Mac’s system libcurl. Turn off “Prefer HTTP/3”.
本 Mac 的系统 libcurl 不支持 HTTP/3。请关闭“优先使用 HTTP/3”。

Check the settings before starting.
启动前请检查设置。

Stop the session before editing.
编辑前请先停止会话。

A session is already running.
已有会话正在运行。

Check the listener and upstream settings.
请检查监听和上游设置。

DNSProxy is using the backup provider
DNSProxy 正在使用备用提供商

The primary DNS provider did not answer in time.
主 DNS 提供商未及时应答。

Collect a sample before exporting.
导出前请先采集一个样本。

The DNSProxy resolver stopped
DNSProxy 解析器已停止

It exited on its own. Open DNSProxy to check ports and settings.
它自行退出了。请打开 DNSProxy 检查端口和设置。

Use port numbers from 1024 to 65535.
请使用 1024 到 65535 之间的端口号。

Choose different ports for DNS and metrics.
请为 DNS 和指标选择不同的端口。

Use an HTTPS address without credentials, escapes, a query or a fragment.
请使用不含凭据、转义序列、查询或片段的 HTTPS 地址。

Leave the bootstrap field empty for a numeric upstream.
上游为数字地址时，请将引导栏留空。

Use up to eight comma-separated numeric IP addresses or leave bootstrap empty.
最多使用八个以逗号分隔的数字 IP 地址，或将引导留空。

Sampling and appearance
采样与外观

Refresh every {0} s
每 {0} 秒刷新

Timeout {0} s
超时 {0} 秒

History · {0} samples
历史 · {0} 个样本

Show charts
显示图表

Appearance
外观

System
跟随系统

Light
浅色

Dark
深色

Last good sample
上次有效样本

{0} s ago
{0} 秒前

Collection
采集

Interval
间隔

Waiting for baseline
正在等待基线

Detected resets
检测到的重置

Start a resolver or connect to a local metrics port.
请启动解析器或连接到本地指标端口。

Sample health
采样状况

No fresh interval. A snapshot will identify the last sample as retained.
没有新的间隔数据。快照会将最后一个样本标记为保留值。

Next launch · redacted preview
下次启动 · 已脱敏预览

Export monitoring snapshot…
导出监控快照…

Saves aggregate counters, rates, chart values and sample status as JSON. The log, command and paths stay out of the file.
以 JSON 保存汇总计数器、速率、图表数值和样本状态。日志、命令和路径不会写入文件。

Session log
会话日志

Clear
清除

No events yet.
暂无事件。

Snapshot saved.
快照已保存。

Could not export this snapshot. Check write access and retry.
无法导出此快照。请检查写入权限后重试。

The bundled policy validator is unavailable.
内置的策略验证器不可用。

The bundled resolver could not check these files.
内置解析器无法检查这些文件。

Policy validation timed out after 30 seconds.
策略验证在 30 秒后超时。

The resolver rejected these lists. Check file access and domain syntax. Settings are unchanged.
解析器拒绝了这些列表。请检查文件访问权限和域名语法。设置未更改。

Last exit {0}
上次退出代码 {0}

Demo mode leaves local processes and services untouched.
演示模式不会触及本地进程和服务。

Resolver instance
解析器实例

Choose a resolver
选择解析器

Launched by this window
由此窗口启动

PID {0} · Unavailable
PID {0} · 不可用

Packaged system service
已安装的系统服务

Process unavailable. Check permissions or select a running resolver.
进程不可用。请检查权限或选择正在运行的解析器。

Select a readable resolver to inspect its resources and startup options.
请选择可读取的解析器以查看其资源和启动选项。

Process inspection is read-only. Traffic readings follow the connected metrics port independently.
进程检查为只读。流量读数独立跟随已连接的指标端口。

Process ID
进程 ID

Uptime
运行时间

CPU · one core
CPU · 单核

Peak sampled CPU
采样 CPU 峰值

Resident memory
常驻内存

Peak sampled memory
采样内存峰值

Threads
线程

Startup options
启动选项

Loopback metrics port
回环指标端口

Off
关

Other argument values are hidden for privacy.
为保护隐私，其他参数值已隐藏。

Connect to loopback port {0}
连接到回环端口 {0}

Startup arguments unavailable or unrecognized.
启动参数不可用或无法识别。

View
视图

Queries
查询

Queries per second
每秒查询数

queries per second
每秒查询数

Latency
延迟

Latency (ms)
延迟（毫秒）

milliseconds
毫秒

Local resolver
本地解析器

Upstream HTTPS URL
上游 HTTPS URL

HTTPS resolver URL
HTTPS 解析器 URL

Enter an HTTPS URL without credentials, query parameters or a fragment.
请输入不含凭据、查询参数或片段的 HTTPS URL。

Bootstrap IP
引导 IP

Use up to eight comma-separated IP addresses for a hostname. Leave blank for numeric HTTPS hosts.
每个主机名最多使用八个以逗号分隔的 IP 地址。数字形式的 HTTPS 主机请留空。

Check settings. {0}
请检查设置。{0}

Synthetic data only
仅合成数据

Run the bundled resolver with these settings (⌘R)
使用这些设置运行内置解析器 (⌘R)

Connect to existing resolver
连接到现有解析器

Use the metrics port to monitor an existing resolver (⌘K)
通过指标端口监控现有解析器 (⌘K)

Close the demo and launch normally for live monitoring.
请关闭演示并正常启动以进行实时监控。

Only the metrics port applies here. Disconnect to edit settings.
此处仅指标端口有效。断开连接后才能编辑设置。

Stop to edit settings. Closing this window leaves the resolver running; use the menu bar item or Quit to stop it.
停止后才能编辑设置。关闭此窗口后解析器继续运行；请使用菜单栏项或“退出”来停止它。

Stop to edit settings. Closing this window also stops the resolver it started.
停止后才能编辑设置。关闭此窗口也会停止由它启动的解析器。

Start forwards eligible queries to your HTTPS provider. Connect uses only the metrics port.
“启动”会把符合条件的查询转发给您的 HTTPS 提供商。“连接”只使用指标端口。

Totals cover the resolver’s lifetime. Cache entries and in-flight queries show the latest reading.
总计涵盖解析器的整个运行期。缓存条目和进行中的查询显示最新读数。

Starting a resolver leaves system DNS unchanged. Send queries to its local DNS port to see traffic.
启动解析器不会更改系统 DNS。请向其本地 DNS 端口发送查询以查看流量。

Resolver options…
解析器选项…

Resume
继续

Pause
暂停

Sample now
立即采样

Resolver activity
解析器活动

Monitor status
监控状态

UDP and TCP queries received since this resolver started.
此解析器启动以来收到的 UDP 和 TCP 查询。

Queries answered from the cache.
由缓存应答的查询。

Unexpired entries in the cache right now.
缓存中当前未过期的条目。

DNS over HTTPS requests sent to the upstream provider.
发送给上游提供商的 DNS over HTTPS 请求。

Failed upstream requests, including timeouts.
失败的上游请求，包括超时。

Queries currently waiting for an upstream reply.
当前正在等待上游应答的查询。

Unavailable
不可用

Latest {0}
最新 {0}

Waiting for interval data.
正在等待间隔数据。

Intervals: {0}
间隔数：{0}

Latest
最新

Interval {0}
间隔 {0}

Idle
空闲

Paused
已暂停

Demo
演示

Ready to start
可以启动

Invalid port
端口无效

Connecting
正在连接

Invalid settings
设置无效

Starting
正在启动

Launched
已启动

Running
运行中

Connected
已连接

Disconnected
已断开

Stopping
正在停止

Stopped
已停止

Exited
已退出

Start a local resolver or connect to an existing metrics listener.
请启动本地解析器或连接到现有的指标监听端口。

Synthetic data. No listener or DNS requests.
合成数据。没有监听，也没有 DNS 请求。

Options validated for the next local resolver.
选项已验证，将用于下一个本地解析器。

Use a metrics port from 1024 to 65535.
请使用 1024 到 65535 之间的指标端口。

Reading aggregate metrics from the local resolver.
正在读取本地解析器的汇总指标。

Reinstall the app with its matching resolver.
请重新安装带有匹配解析器的应用。

The resolver could not start. Check the app installation.
解析器无法启动。请检查应用的安装。

Waiting for the local resolver to open its listeners.
正在等待本地解析器打开监听端口。

Metrics are disabled. Check process status in the inspector.
指标已停用。请在检查器中查看进程状态。

DNS on {0} · port {1}. System DNS unchanged.
DNS 位于 {0} · 端口 {1}。系统 DNS 未更改。

Read-only monitoring. Disconnecting leaves the resolver running.
只读监控。断开连接后解析器继续运行。

No valid metrics. Try a manual refresh.
没有有效指标。请尝试手动刷新。

No valid metrics. Check the local listener and port. Retrying.
没有有效指标。请检查本地监听和端口。正在重试。

Monitoring stopped. The existing resolver was left running.
监控已停止。现有解析器仍在运行。

Waiting for the local resolver to exit.
正在等待本地解析器退出。

The local resolver did not respond and was forced to quit.
本地解析器没有响应，已被强制退出。

The local resolver has stopped.
本地解析器已停止。

Resolver exit code {0}. Check ports and policy settings.
解析器退出代码 {0}。请检查端口和策略设置。

Cache hits
缓存命中

Upstream
上游

Failures
失败

In flight
进行中

Overview
概览

Monitoring
监控

Process
进程

Diagnostics
诊断

All
全部

Client p95
客户端 p95

Upstream p95
上游 p95

Upstream connections
上游连接数

TCP connections per source
每个来源的 TCP 连接数

Requests per source
每个来源的请求数

TCP idle timeout (ms)
TCP 空闲超时（毫秒）

TCP read and write deadline (ms)
TCP 读写时限（毫秒）

HTTPS connection deadline (ms)
HTTPS 连接时限（毫秒）

Total HTTPS deadline (ms)
HTTPS 总时限（毫秒）

UDP reply ceiling (bytes)
UDP 应答上限（字节）

Checking…
正在检查…

Not loaded
未加载

Waiting
等待中

Scheduled
已排定

Loaded
已加载

Recent interval
最近间隔

Estimated latency
估算延迟

Client DNS replies
发给客户端的 DNS 应答

Upstream attempts
上游尝试

Upstream endpoints
上游端点

Mean transfer durations
平均传输时长

Cache and filtering
缓存与过滤

Capacity and TCP
容量与 TCP

Duration
时长

Resolver uptime
解析器运行时间

Reset
已重置

Live
实时

Baseline
基线

All queries
全部查询

UDP queries
UDP 查询

TCP queries
TCP 查询

Cache hit rate
缓存命中率

Upstream failure rate
上游失败率

Connection reuse
连接复用

Client p50
客户端 p50

Client p99
客户端 p99

Upstream p50
上游 p50

Upstream p99
上游 p99

Started
已发起

Completed
已完成

Successful
成功

Failed
失败

Timed out
超时

Reused connections
复用的连接

New connections
新建连接

HTTP/1 replies
HTTP/1 应答

HTTP/2 replies
HTTP/2 应答

HTTP/3 replies
HTTP/3 应答

Primary attempts
主提供商尝试

Primary replies
主提供商应答

Primary failures
主提供商失败

Primary race wins
主提供商竞速获胜

Backup attempts
备用提供商尝试

Backup replies
备用提供商应答

Backup failures
备用提供商失败

Backup race wins
备用提供商竞速获胜

Hedges started
已发起的并行请求

Hedges suppressed
已抑制的并行请求

Hedges cancelled
已取消的并行请求

Queue
排队

First byte
首字节

Cache misses
缓存未命中

Stale replies
过期应答

Satisfied queries
已满足的查询

Blocked queries
已拦截的查询

Blocked aliases
已拦截的别名

Coalesced UDP queries
合并的 UDP 查询

Deny entries
拒绝条目

Allow entries
允许条目

Policy generation
策略代数

Policy age
策略存在时间

Policy memory
策略内存

Successful reloads
成功的重新加载

Failed reloads
失败的重新加载

Active attempts
活动尝试

TCP clients
TCP 客户端

Overload rejections
过载拒绝

Rejected by source limit
因来源限制被拒绝

Rejected by capacity
因容量被拒绝

TCP accepted
TCP 已接受

TCP closed
TCP 已关闭

Idle timeouts
空闲超时

I/O timeouts
I/O 超时

Invalid queries
无效查询

Invalid replies
无效应答

Truncated replies
截断的应答
"""#
}
