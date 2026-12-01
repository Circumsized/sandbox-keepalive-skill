# 社区实战技术来源（COMMUNITY_SOURCES）

> **定位**：只收录具体、完整、可直接阅读的文章或帖子 URL；禁止博客首页、栏目页、网站导航。
> 社区帖用于补充“怎么实现、踩了什么坑”，平台阈值仍以 `REFERENCES.md` 的官方文档为准。
> 核验日期：2026-12-01。`live` = 本次取得实质正文；`存档` = Wayback 快照；`不可访问` = 未取得正文。

## 证据分级

- **★★★**：有完整步骤/代码、可核验参数或一手实测；但仍需与官方规则交叉检查。
- **★★**：完整教程或透明方法，但证据主要来自作者自述，未独立复现。
- **★**：经验帖、历史脚本、结论存疑；只作案例或反例。

## A. 三篇核心文章（完整阅读后的校正版）

### A1. 免费容器保活手记：闲置只看 CPU，心跳走平台 exec ★
- 作者/时间：yd_252071992 · 华为云开发者社区 · 2026-11-09
- URL: <https://bbs.huaweicloud.cn/blogs/522722>
- 状态：live 正文已读。
- 核心：作者自述以 CPU 活动作为闲置代理指标，保活脚本放在容器外，每 25 分钟调用平台 exec 在容器内执行轻量命令；单次失败不告警，停机窗口不硬扛。
- 证据边界：无代码、无官方引用、无原始日志，未明确具体华为云产品；**不能**把“只看 CPU”或“25 分钟足够”写成平台硬规则。
- 用途：判据对齐、避免常驻 agent、频率留余量的方法论案例。

### A2. 甲骨文云 Always Free 完全指南：白嫖 4 核 24G 服务器的正确姿势 ★★
- 作者/时间：qinrui · 华为云开发者社区 · 2026-09-11
- URL: <https://bbs.huaweicloud.com/blogs/490088>
- 状态：live 正文已读。
- 核心：保活相关在 §8.3 和第十章，给出 CPU、网络、内存三套示例脚本。
- 已核验规则：7 天观察期内 CPU P95 `<20%`、网络 `<20%`、A1 内存 `<20%` 时可能被回收；以 Oracle 官方文档为准。
- 重要更正：文章标题与正文的 **A1 4 OCPU/24 GB 已过时**；当前 Always Free 官方额度为 **2 OCPU/12 GB**。
- 代码问题：CPU 脚本实际周期约 65–125 分钟，不是注释所称“每小时”；网络脚本平均仅约 44.4 kbit/s；5 GiB 内存在新 12 GB 配额下约占 41.7%；脚本无自愈、限幅或失败处理。
- 用途：OCI 保活示例与避坑；不可把作者提示写成官方风控规则。

### A3. 2026 Instabox 免费云电脑保活与使用教程 ★★★
- 作者/时间：复利哥（页面元数据）· 主机八强 · 2026-11-26
- URL: <https://host.laowei8.com/instabox-keepalive-guide.html>
- 状态：live 正文已读。
- 核心：CLI、SSH/端口、Activity Lease、Cloudflare Worker、Public Port 按需唤醒；包含完整步骤与代码。
- 已核验参数：免费档 1 台、4 vCPU/8 GiB、20 GiB `/data`、5 快照、100 GiB 出站/月；idle 1800 秒固定；max-run 每轮从 120 分钟开始，真实使用可延长至最多 480 分钟；租约 TTL 30–3600 秒；阶梯冷却 5–20 / 60–75 / 120–135 分钟。
- 性质：**官方 API 的二手实操教程，不是逆向文章**。
- 代码问题：Shell 示例使用字面量 `X-API-Key: ***`，未使用已定义的 `API_KEY`，不可直接运行；Worker `fetch()` 无鉴权，`?release=1` 可被任何人调用；纯租约不计为 max-run 使用，可能先撞 120 分钟。
- 其他更正：Public Port 请求最多等待 45 秒，仍未恢复才返回 `503 + Retry-After`；只唤醒 idle-paused，不唤醒手动 stop/pause。

## B. Instabox、Docker 与 Segfault

### B1. Docker 的 Pull 和 Push 接口调用流程 ★★★
- 作者/时间：Paper-Dragon · trusts.top · 2024-07-22（页面更新日志含 2026-03-27）
- URL: <https://www.trusts.top/note-book/Security/Docker%E7%9A%84Pull%E5%92%8CPush%E6%8E%A5%E5%8F%A3%E8%B0%83%E7%94%A8%E6%B5%81%E7%A8%8B.html>
- 状态：live 正文已读。
- 核心：Burp CA、Docker daemon 代理、Bearer token、blob upload 抓包。
- 定性：TLS 中间人抓包 + 标准 Registry V2 协议梳理；**不是私有接口逆向**。云端重写章节不完整，不适合作为完整实现教程。
- 风险：文中含过期 Bearer JWT 样本；references 不应复制凭据。

### B2. segfault 免费机全自动保活教程 ★★
- 作者/时间：u/runoneall · NodeLoc · 2025-08-03
- URL: <https://www.nodeloc.com/t/topic/53676>
- 状态：live 正文已读。
- 核心：SSH `LocalForward` + `screen` + VNC 保持连接。
- 定性：活跃连接保活技巧，**不是协议逆向**。
- 边界：楼主承认官方不推荐，回复报告偶尔断连；“不会关机或删除”不是官方保证。

### B3. Instabox 免费云电脑 vs Daytona 沙箱实测 ★★
- URL: <https://host.laowei8.com/instabox-vs-daytona.html>
- 状态：live 正文已读。
- 核心：Instabox 免费档限制、120→480 分钟运行窗口、阶梯冷却与保活策略。
- 边界：二手对比/实测；规则以官方文档为准。

### B4. 微信 Instabox activity-lease 文章（待核实，不作证据）
- URL: <http://mp.weixin.qq.com/s?__biz=MzYzODc5MzU5OA==&mid=2247483951&idx=1&sn=e28d8286be0c5912834fcfc75f5332ee>
- 状态：**不可访问**；验证码拦截，Wayback/archive.today 无可用正文。
- 处理：不引用其“GET 查询租约”或“逆向发现过程”；保留 URL 仅作待核实索引。

### B5. Kali Linux VPS for Free: A Segfault Tutorial ★★
- 作者/时间：sondt · HackMD · 2024-08-04
- URL: <https://hackmd.io/@sondt/vps-kali-linux-for-free>
- 状态：live 正文已读。
- 核心：Segfault 连接、SECRET 回连、Cloudflare Tunnel、GitHub Actions 每 20 分钟 SSH 重连。
- 边界：教程的 Actions 示例关闭主机密钥校验且把 SECRET 写入 workflow，不能原样使用；官方 FAQ 已确认活跃会话规则。

### B6. Serv00 服务器优雅保活（保进程，不是保号）★★
- 作者/时间：hkfires · NodeSeek · 2024-11
- URL: <https://www.nodeseek.com/post-294529-1>
- 状态：live 正文已读。
- 核心：利用 Serv00 Apache + Passenger 的懒启动，让 Node.js 在访问时唤醒并每 10 秒检查目标进程；给出 `mv public static` 静态优先坑与验收步骤。
- 边界：案例本质是 Socks5 代理保活，触及 Serv00 ToS 禁止用途；只借用 Passenger 机制，不推荐照搬代理部署。

### B7. Passenger 保活方案完整部署步骤（Gist）★★
- 作者/时间：iamspark1e · GitHub Gist · 2024-11
- URL: <https://gist.github.com/iamspark1e/daef45c52772674bb745cd2a30de8f1a>
- 状态：live 正文已读。
- 核心：删除默认网站、重建 Node.js 网站、`mv public static`、安装 Express、访问激活。
- 边界：与 B6 同源；代码片段不完整，需补全端口、用户与错误处理。

## C. Serv00 / CT8 社区实战

### C1. 简单无脑的 Serv00 保活 + 续期手把手部署教程 ★★★
- 作者/时间：wyf9 · LINUX DO · 2025-03-13
- URL: <https://linux.do/t/topic/491153>
- 状态：live 正文已读。
- 核心：基于 `siiway/serv00-daemon`，创建 WWW Pages，外部定时访问 `/daemon/<key>` 触发 `pm2 resurrect`，访问 `/renew/<key>` 触发本机 SSH 命令。
- 参数：进程保活建议 5 分钟；登录续期建议一天至一月。
- 边界：不是“外部定时器直接 SSH 登录”，而是外部 HTTP 触发本机执行；URL 含 key，需鉴权、限流与日志脱敏。

### C2. 详解：在 Cloudflare Worker 上保活 serv00/CT8 服务进程 ★★★
- 作者/时间：xjfkkk · LINUX DO · 2024-08-20
- URL: <https://linux.do/t/topic/181957>
- 状态：live 正文已读。
- 核心：Worker 登录 serv00/CT8 面板、取 CSRF、检查并补建 cron job；带可视化面板、KV 结果存储和 Telegram 通知。
- 关键修正：它不是“外部 HTTP 访问 serv00 网页端点拉起进程”，而是**外部登录面板并维护内部 cron**。
- 边界：账号密码需远程存储；面板登录流程随 UI 变化易失效。

### C3. 可以用 Cloudflare Worker 保活 serv00 和 CT8（电报通知）★★
- 作者/时间：xjfkkk（Xiang）· LINUX DO · 2024-08-18
- URL: <https://linux.do/t/topic/180293>
- 状态：live 正文已读。
- 核心：Worker 登录面板并记录结果，接入 Telegram。
- 争议：楼主称“GitHub 保活会封账号”，但未提供可核验证据；只能作为社区传闻记录。

### C4. serv00 cron jobs 复活 + SSH login & web login 双保活 ★★★
- 作者/时间：cngeeks · LINUX DO · 2024-08-03
- URL: <https://linux.do/t/topic/168870>
- 状态：live 正文已读。
- 核心：在外部 VPS 上定时 SSH 检查 serv00 的 crontab，缺失则重建；另有 headless web login 脚本。
- 价值：完整展示“楼主自述 cron 不定期被清 → 外部检查并重建”的工程链路；后续回复与官方论坛提示应先排查软件自行修改 crontab，不能写成当前平台必然清理。
- 边界：账号密码以源码列表/占位符配置，落地时容易明文落盘；SSH 使用 `~/.ssh/config`，未关闭默认主机密钥校验。应改用环境变量或密钥、限制 `known_hosts` 与文件权限。

### C5. 国内 VPS 青龙面板 + WebSSH 保活 serv00/CT8 ★★★
- 作者/时间：lizhenmiao · LINUX DO · 2024-10-29
- URL: <https://linux.do/t/topic/245010>
- 状态：live 正文已读。
- 核心：青龙安装 selenium/chromium，Selenium 打开 WebSSH，填写 host/port/username/password，定时建立 SSH 连接；支持多账号。
- 价值：覆盖用户明确要求的“青龙面板 + WebSSH”方案。
- 边界：依赖第三方 WebSSH；源码会把包括 password 在内的输入写入日志，且第三方 WebSSH 接触明文密码。不要原样运行：删除密码日志，使用专用低权限账号或密钥，并审计或自建 WebSSH。多账号仅为社区功能记录；Serv00 ToS §15 禁止同一用户拥有多个账户。

### C6. serv00 部署 gpt-load && Passenger 进程保活 ★★★
- 作者/时间：banlan · LINUX DO · 2025-08-18
- URL: <https://linux.do/t/topic/880628>
- 状态：live 正文已读。
- 核心：Node/Express 常驻检查目标进程，不存在则 `nohup` 拉起；给出进程锁、重试上限和手动 kill 后的重启验证。
- 价值：主体是 Node/Express watchdog（nohup 部署），包含“手动 kill → 自动拉起”的验收闭环；Passenger 仅作外链案例。
- 边界：`/health` 只是固定返回 healthy 的占位端点，并非目标进程健康检查；代码含未填端口/用户名占位符和无效赋值，不能直接运行。Passenger 托管页面在 24 小时无请求后自动停止，并在下一次动态请求时自动启动；只有 nohup/pm2 部署才需要外部机制拉起 app.js。外链 `hkfires/Keep-Serv00-Alive`（<https://github.com/hkfires/Keep-Serv00-Alive>）实质是 Socks5 代理保活，属于 Serv00 ToS 禁止用途，不得作为合规部署建议。

### C7. Serv00 于 4 月 2 日更新 ToS ★★★
- 作者/时间：jibukeshi · LINUX DO · 2025-04-03
- URL: <https://linux.do/t/topic/531938>
- 状态：live 正文已读。
- 核心：转述官方清理代理/VPN/隧道/AList/哪吒等；同时记录“无需 90 天登录续期”的论坛回复与 Terms 第 13 条冲突。
- 用途：serv00 政策冲突与合规风险的一手社区记录。

### C8. （无需保活）serv00 官网界面更改，原保活脚本失效 ★★
- 作者/时间：mak 等 · LINUX DO · 2025-11-03
- URL: <https://linux.do/t/topic/1121068>
- 状态：live 正文已读。
- 核心：楼主报告 UI 改动后其旧脚本失效；回复中有人称脚本仍正常运行，也有人认为无需保活，还有人引用 Terms §13 担心 90 天规则。
- 用途：说明登录脚本脆弱性与政策口径不一致；不能当作“无需保活”的官方结论。

### C9. 注意：serv00 脚本保活可能会遇到的坑 ★★
- 作者/时间：lijian · LINUX DO · 2024-12-07
- URL: <https://linux.do/t/topic/285595>
- 状态：live 正文已读。
- 核心：复杂密码导致脚本失败、环境变量格式、跨域与 console 排错；多名回复确认改密码后恢复。
- 用途：登录自动化排错清单。

## D. Oracle Cloud 社区考证与反例

### D1. 甲骨文闲置云服务器回收规则：三个条件还是其中一个？★★
- URL: <https://www.nodeseek.com/post-14122-1>
- 状态：live 正文已读。
- 核心：转述 Oracle Product Management 回复，确认多个条件必须同时成立。
- 边界：帖子仍引用旧 10% 阈值；AND 结论需与当前官方 20% 文档分开引用。

### D2. [统计分析] 甲骨文封号与是否保活无关 ★★
- LINUX DO：<https://linux.do/t/topic/1156173>
- NodeSeek 同源版：<https://www.nodeseek.com/post-502404-1>
- 状态：live 正文已读。
- 核心：146 人问卷，2×4 卡方 `p=0.907`，二分类 Fisher `p=0.496`，未发现保活方式与封号的显著关联。
- 边界：自选择问卷、样本有限；不能证明“保活完全无效”，也不能区分账号封禁与实例回收。

### D3. 各位大佬的甲骨文云都是如何保活的呢 ★★
- URL: <https://v2ex.com/t/1152320>
- 状态：live 正文已读。
- 核心：lookbusy 参数、信用卡三验失败、账号没了但机器仍正常、JP ARM 长期空载等反例。
- 边界：`MEM_UTIL=15` 对当前 A1 的 20% 内存线可能不足；以个人经验为主。

### D4. 甲骨文保活不用啥脚本，自己就能活 ★
- URL: <https://v2ex.com/t/1034189>
- 状态：live 正文已读。
- 核心：作者用监控定位到 `unattended-upgrades` 占满资源后“失联”。
- 用途：排障案例；正文不能证明“不需要保活”。

### D5. 甲骨文服务器开通一个月，上行下行各跑了 4 TB 流量 ★★
- URL: <https://linux.do/t/topic/1724863>
- 状态：live 正文已读。
- 核心：楼主自报流量异常并归因于保活脚本；另一回复自报曾跑 700 多 GB。
- 用途：流量型保活的配额风险；不是受控实验。

### D6. 继撬动甲骨文龟壳后……避雷及 🐢 保活指南 ★
- URL: <https://www.nodeseek.com/post-693570-1>
- 全文存档：<https://web.archive.org/web/20260420044948/https://www.nodeseek.com/post-693570-1>
- 状态：存档 2026-04-20 全文；本次未独立复核“第六部分由 AI 写成”的归因。
- 核心：PAYG、轻量占用、控制台行为、静态 Web 伪装等社区经验。
- 边界：旧 10% 阈值；“PAYG 几乎免疫封号”无官方依据。

### D7. Oracle Cloud 甲骨文开始清退闲置 VPS 实例及保号措施 ★
- URL: <https://tnext.org/12686.html>
- 状态：live 正文已读。
- 核心：早期 10% 规则汇总与方案讨论。
- 边界：阈值过时；文中“挖矿”建议与 Oracle AUP 冲突，应明确否定。

### D8. HostLoc 历史脚本（存档，仅作历史样本）★
- 圆周率 CPU 占用：<https://web.archive.org/web/20230202185344/https://hostloc.com/thread-1131769-1-1.html>（2023-02-02）
- 一键自动锻炼：<https://web.archive.org/web/20230203014554/https://hostloc.com/thread-1132743-1-1.html>（2023-02-03）
- 每 10 秒下载 100 MB 的流量型脚本：<https://web.archive.org/web/20230201144636/https://hostloc.com/thread-1131732-1-1.html>（2023-02-01）
- 状态：live 不可访问，存档可读。
- 边界：按旧 10% 规则设计；流量浪费明显，不建议作为当前教程。

## E. 逆向方法论扩展（不是保活机制本身）

### E1. All the data can be yours — API 逆向方法论 ★★★
- URL: <https://jero.zone/posts/reverse-engineering-apis>
- 核心： undocumented API 发现、错误消息字段收敛、CT 日志与代码搜索。

### E2. unix socket 抓包 ★★★
- URL: <https://www.cnblogs.com/tomtellyou/p/16363751.html>
- 核心：socat 代理、strace、eBPF unixdump、SystemTap、gdb。

### E3. Reverse Engineering Go Binaries with Ghidra ★★★
- URL: <https://cujo.com/blog/reverse-engineering-go-binaries-with-ghidra/>
- 核心：Go 函数名恢复与 Go 字符串存储问题。

### E4. Claude 帮我逆向 Futu：把闭源行情通道做成命令行工具 ★★★
- URL: <https://www.v2ex.com/t/1228058>
- 核心：桌面客户端私有协议、protobuf、登录包重放与最小客户端实现。

## F. 扩展索引（继承自远端来源库，未作为本次故障结论证据）

> 以下均为具体文章/仓库页面，无首页；本次未逐条重读，引用前需按收录规则复核。

- 极域 V6.0 连续投屏与远程操控协议逆向：<https://bbs.kanxue.com/thread-293148.htm>
- 华为光猫 HN8145X6N D-Bus/OverlayFS 逆向：<https://bbs.kanxue.com/thread-293635.htm>
- Go 语言程序逆向教程：<https://www.52pojie.cn/thread-863558-1-1.html>
- Habr：使用 Ghidra 逆向 Go 二进制：<https://habr.com/ru/articles/758310>
- Habr：CRIU 实战与内核热升级：<https://habr.com/ru/companies/virtuozzo/articles/318522>
- LWN：freezer for cgroup v2：<https://lwn.net/Articles/775462/>
- Lennart Poettering：cgroup 树行为准则：<https://0pointer.net/blog/projects/pax-cgroups.html>
- NodeLoc：Serv00 90 天续期官方表态：<https://www.nodeloc.com/t/39012>
- NodeLoc：Serv00 Passenger 进程保活：<https://www.nodeloc.com/t/topic/21641>
- NodeSeek：Serv00 续期与数据备份：<https://www.nodeseek.com/post-24720-1>
- NodeSeek：vps-utility-box 三维保活：<https://www.nodeseek.com/post-665254-1>
- 天翼云电脑协议级保活：<https://github.com/leleji/CtYun>
- NodeSeek：腾讯 cloudStudio 保活：<https://www.nodeseek.com/post-423500-1>
- V2EX：天翼云电脑后台保活：<https://www.v2ex.com/t/1061631>

---

## 收录与更新规则

1. 新条目必须先取得实质正文；搜索摘要不能作为正文证据。
2. 首页、栏目页、作者主页、导航页一律不收。
3. 社区数值与官方冲突时，以官方为准，并在条目中记录冲突。
4. 历史帖子必须标注日期与过时点；不可把旧阈值直接用于当前部署。
5. 代码示例必须检查占位符、鉴权、错误处理与可运行性；不可原样复制明显缺陷。
