# 社区实战技术来源（COMMUNITY_SOURCES）

> **定位**：本文件收录「社区里的深度/精细/完整实战长文」——逆向工程实战帖、协议还原记录、
> VPS/云桌面保活实践。与 `REFERENCES.md`（官方文档与名家：kernel.org / systemd / man7 /
> CRIU / Mandiant / LWN 内核邮件）互补：那个文件回答「机制是什么」，本文件回答
> 「社区里真正做这件事的人是怎么做的、踩了什么坑」。
>
> **收录标准**（全部满足才收录）：
> 1. 真实存在——每条的 URL 都经 web 检索 + 页面抓取验证（2026-11-30 首轮；2026-12-01 二轮复核，见文末复核附录）；
> 2. 有深度——带证据链（反汇编/抓包/源码/数据），不是营销页、**不是博客首页/栏目页/网站导航**；
> 3. 与「沙箱回收逆向 + 容器内保活」技术栈直接相关；
> 4. 只收 ★★（实战教程）与 ★★★（深度逆向/内核级长文）；★（入门/短问答）弃收。
>
> **证据等级（与 SKILL.md §2.6 统一）**：T1 官方原文/官方人员表态 · T2 一手实测（有日志/数据/可复现）·
> T3 一手经验（无对照、平台有时未点名）· T4 二手汇编。**核验状态**：✅ 本轮实读 ·
> ⚠️ 可达但正文未读（反爬/需浏览器/Cloudflare 盾）· ❌ 本机不可读。
> 社区条目（尤其 linux.do，有 Cloudflare 盾）不假装已读——状态如实标注。
>
> **分级标准**：
> - ★★★ = 完整协议/机制还原（含反汇编、抓包对照、字段级证据），或一线维护者/大厂团队的实战长文；
> - ★★ = 可照做的完整流程、真实案例复盘、有数据/参数的社区深度讨论。
>
> **与 SKILL.md 的对应**：每条「对保活的用处」标注了具体环节——
> §4.1 二进制侦察 / §4.2 socket 发现与事件观察 / §4.3 协议探测与错误码收敛 /
> §4.4 peer 身份 / §4.5 daemon 自愈 / §3.2 机制分类（A 冻结 / B 回收 / C checkpoint-SIGTERM）。
>
> **未编造任何链接**。确实没找到高质量来源的方向，见文末「未找到高质量来源的方向」。

---

## 总览表（按地区分组）

| # | 标题 | 作者 / 社区 | 地区 | 级别 | URL |
|---|---|---|---|---|---|
| **A. 中国（逆向实战）** | | | | | |
| A1 | 从黑盒到可交互画面：极域 V6.0 连续投屏与远程操控协议逆向 | 看雪安全社区（原创） | 中国 | ★★★ | https://bbs.kanxue.com/thread-293148.htm |
| A2 | 【技术手记】逆向初步分析华为万兆光猫 HN8145X6N（下） | 哈吉米 · 看雪 | 中国 | ★★★ | https://bbs.kanxue.com/thread-293635.htm |
| A3 | 逆向 GO 语言程序教程【转-精校】【译】 | 涛之雨 译 · 吾爱破解 | 中国 | ★★★ | https://www.52pojie.cn/thread-863558-1-1.html |
| A4 | [修正版] 某修仙肉鸽游戏协议逆向分析折腾记录 | 吾爱破解（原创） | 中国 | ★★★ | https://www.52pojie.cn/thread-2057659-1-1.html |
| A5 | 用 radare2 进行网络协议逆向：从定位到动态调试的完整实战 | CSDN 博客 | 中国 | ★★★ | https://blog.csdn.net/weixin_30082367/article/details/168383754 |
| A6 | unix socket 抓包 | 苍山落暮 · 博客园 | 中国 | ★★★ | https://www.cnblogs.com/tomtellyou/p/16363751.html |
| A7 | 浅记 Go 语言逆向 | TLSN · 博客园 | 中国 | ★★★ | https://www.cnblogs.com/lordtianqiyi/articles/16315905.html |
| A8 | Claude 帮我逆向 Futu：把闭源行情通道做成命令行工具 | V2EX 原帖 | 中国 | ★★★ | https://www.v2ex.com/t/1228058 |
| **A. 中国（云桌面/VPS 保活实战）** | | | | | |
| A9 | 天翼云电脑保活，阻止休眠，纯协议不影响正常客户端使用 | leleji · GitHub | 中国 | ★★★ | https://github.com/leleji/CtYun |
| A10 | 中国移动云电脑保活工具（协议级，无需官方客户端） | codming · NodeSeek | 中国 | ★★★ | https://www.nodeseek.com/post-638723-1 |
| A11 | Oracle Cloud 甲骨文开始清退闲置 VPS 实例及保号措施 | TNEXT | 中国 | ★★ | https://tnext.org/12686.html |
| A12 | 继撬动甲骨文龟壳后……避雷及 🐢 保活指南 | goodin · NodeSeek | 中国 | ★★ | https://www.nodeseek.com/post-693570-1 |
| A13 | [统计分析] 甲骨文封号与是否保活无关 | RyanVan · NodeSeek | 中国 | ★★ | https://www.nodeseek.com/post-502404-1 |
| A14 | 各位大佬的甲骨文云都是如何保活的呢，防止突然被关闭 | rosebush373 · V2EX | 中国 | ★★ | https://v2ex.com/t/1152320 |
| A15 | 甲骨文保活不用啥脚本，自己就能活 | Luckysunnny · V2EX | 中国 | ★★ | https://v2ex.com/t/1034189 |
| A16 | 天翼云电脑如何后台保活？ | reseen · V2EX | 中国 | ★★ | https://www.v2ex.com/t/1061631 |
| A17 | 腾讯 cloudStudio 保活方案 | grbox · NodeSeek | 中国 | ★★ | https://www.nodeseek.com/post-423500-1 |
| A18 | Oracle-server-keep-alive-script（服务器资源占用脚本） | spiritLHLS · GitHub | 中国 | ★★ | https://github.com/spiritLHLS/Oracle-server-keep-alive-script |
| A19 | NeverIdle（资源定期浪费，可用于甲骨文保活） | layou233 · GitHub | 中国 | ★★ | https://github.com/layou233/NeverIdle |
| A20 | Serv00 到底需不需要 90 天续期？（官方表态，T1） | NodeLoc | 中国 | ★★★ | https://www.nodeloc.com/t/39012 |
| A21 | 借助 Serv00 的 Phusion Passenger 实现进程保活 | NodeLoc | 中国 | ★★ | https://www.nodeloc.com/t/topic/21641 |
| A22 | serv00 免费虚拟主机的续期和网站数据备份 | NodeSeek | 中国 | ★★ | https://www.nodeseek.com/post-24720-1 |
| A23 | segfault 免费机全自动保活教程（SHELL+VNC） | NodeLoc | 中国 | ★★ | https://www.nodeloc.com/t/53676 |
| A24 | vps-utility-box：防止闲置 VPS 被回收（三维保活） | NodeSeek | 中国 | ★★ | https://www.nodeseek.com/post-665254-1 |
| A25 | PM2/cron 被杀线索（未达收录标准） | linux.do | 中国 | ★ | https://linux.do/t/topic/179594 |
| **B. 美国 / 国际** | | | | | |
| B1 | A "kill" button for control groups | Jonathan Corbet · LWN | 美国 | ★★★ | https://lwn.net/Articles/855049/ |
| B2 | Extracting type information from Go binaries | Ivan Kwiatkowski · Securelist | 美国/国际 | ★★★ | https://securelist.com/extracting-type-information-from-go-binaries/104715/ |
| B3 | Reverse Engineering Go Binaries with Ghidra | CUJO AI 威胁情报团队 | 美国 | ★★★ | https://cujo.com/blog/reverse-engineering-go-binaries-with-ghidra/ |
| B4 | UNIX Socket Peer Credentials: Bind Local IPC to Kernel-Observed Identity | nalar.dev（个人技术博客） | 美国 | ★★★ | https://nalar.dev/unix-socket-peer-credentials-bind-local-ipc-to-kernel-observed-identity/ |
| B5 | All the data can be yours（API 逆向方法论） | Jerome Paulos · HN 首页 595 分 | 美国 | ★★ | https://jero.zone/posts/reverse-engineering-apis |
| B6 | Unix Sockets For Auth | mivehind.net | 美国/国际 | ★★ | https://mivehind.net/2017/05/21/unix-sockets-for-auth/ |
| B7 | Linux kernel hacking – support SO_PEERCRED for local TCP socket connections | daveti · davejingtian.org | 美国 | ★★ | https://davejingtian.org/2015/10/06/linux-kernel-hacking-support-so_peercred-for-local-tcp-socket-connections/ |
| B8 | Inside GoReSym: how Mandiant recovers symbols from stripped Go binaries | OffSec Blog | 美国/国际 | ★★ | https://www.offsecblog.com/2026/10/inside-goresym-how-mandiant-recovers.html |
| B9 | Lesson 8.2: Recovering function names and types in Go binaries | HaiND's Blog | 越南/英文 | ★★ | https://haind03.github.io/posts/re-8-2-recovering-function-names-types-go-binaries/ |
| B10 | Some notes, tools, and techniques for reverse engineering Golang binaries | 0xdevalias（Glenn Grant）· GitHub Gist | 美国/国际 | ★★ | https://gist.github.com/0xdevalias/4e430914124c3fd2c51cb7ac2801acba |
| **C. 俄罗斯** | | | | | |
| C1 | Реверс бинарных файлов Golang с использованием GHIDRA. Часть 1 | ap_security · Habr（译自 CUJO） | 俄罗斯 | ★★★ | https://habr.com/ru/articles/758310 |
| C2 | Как обновить ядро в системе без перезапуска сервисов（CRIU 实战） | avagin（CRIU 维护者）· Virtuozzo × Habr | 俄罗斯 | ★★★ | https://habr.com/ru/companies/virtuozzo/articles/318522 |

---

## A. 中国技术社区

### A1. 从黑盒到可交互画面：极域 V6.0 连续投屏与远程操控协议逆向 ★★★
- 作者/来源：看雪安全社区原创帖（2026-10-05，未署名）
- 地区：中国
- URL：<https://bbs.kanxue.com/thread-293148.htm>
- 一句话：完整记录一套私有桌面投屏/远控协议从黑盒到可交互的还原——MESS feature=8
  通知（5512/UDP）→ 4806/TCP 的 UMSP 通道选路（SHCO）→ TKPC 分片重组 → HHRF/HJRF
  桌面记录 → COMD 事务内嵌 MCMD 建立模拟输入 → 28 字节鼠标/键盘包，全部有字节级表格。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1 二进制侦察**：给出了本任务最重要的一条中文经验——FourCC 在反汇编里是
    **32 位立即数**（`SHCO` = `0x4F434853`，x86 小端），只在 Strings 窗口搜 `SHCO`
    什么也找不到，必须搜立即数再看交叉引用。operator 二进制的 op 名/魔数同样适用。
  - **§4.3 协议收敛**：「差分比对比猜字段更快」——固定其他条件只改一个操作，
    比较两包差哪些字节；字段命名按证据逐步升级（unknown_08 → changes_with_x →
    normalized_x）。这就是 §2.5 决策树 B 的社区版实证。
  - **§4.2 观察**：抓包与反汇编互相约束（IDA 说代码怎么读，wireshark 说线上怎么写），
    以及 TCP 必须按字节流重组、不能按 recv 边界解析——unix socket 长连接协议同理。
  - **§4.5 daemon 设计**：文末的防崩溃清单（单会话限制、失败 60s 冷却、长度上限、
    日志限频）就是保活 daemon 该有的工程约束。

### A2. 【技术手记】逆向初步分析华为万兆光猫 HN8145X6N（下） ★★★
- 作者/来源：哈吉米 · 看雪（2026-11，上篇：<https://bbs.kanxue.com/thread-293634.htm>）
- 地区：中国
- URL：<https://bbs.kanxue.com/thread-293635.htm>
- 一句话：对华为光猫 `appmgr` 的 D-Bus（跑在 Unix domain socket `/var/run/dbus/system_bus_socket`
  上的 RPC）私有协议逆向：GVariant 强类型签名校验（`&sb&s&s`）、`PostMsg` 调度例程反汇编、
  JSON payload 字段判定（`InPlugin:1` + `RunScript:1`）、mount namespace OverlayFS
  可见性黑洞、独立构建 2320 字节 LKM；外加一个「容器沙箱缺 iptables 导致状态解析
  全部为 0、UI 开关回弹」的通信除虫案例。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.3/§4.4 同构案例**：本地 IPC socket + 服务端强类型校验 + 未知/类型不匹配
    直接拒绝——和 keep-awake.sock 的 `bad_request`/`DisallowUnknownFields` 是同一类机制；
    「错误码变化 = 靠近答案」在这里表现为 GVariant 类型错误。
  - **§4.4 peer 身份**：D-Bus 靠内核 socket 机制做本地身份边界，是 SO_PEERCRED 家族
    的现实对照（详见 B4/B6/B7）。
  - **§2.3 排错心法**：文中的沙箱通信除虫（容器内缺二进制 → 输出空 → 上层误判）
    正是「每个异常都是数据」的实例：保活 daemon 日志里的怪异失败要先怀疑环境差异，
    不要先改协议猜测。

### A3. 逆向 GO 语言程序教程【转-精校】【译】 ★★★
- 作者/来源：涛之雨 译校 · 吾爱破解（2019，原作为 Tim Strazzere《Reversing GO binaries
  like a pro》，rednaga.io，2016；2.6 万阅读）
- 地区：中国
- URL：<https://www.52pojie.cn/thread-863558-1-1.html>
- 一句话：中文精校的经典 Go 逆向长文：strip 前后对比、`.gopclntab` 手工解析函数名、
  利用 `runtime_morestack_noctxt` 交叉引用遍历定义全部函数、Go 字符串「指针+长度」
  三条 mov 加载模式、附完整 IDAPython 代码。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1 二进制侦察**：operator 若是 Go 且被 strip，这是中文世界最完整的「自己解析」
    路线（与 Mandiant/GoReSym 的「用工具」路线互补，见 B2/B8/B10）；核心结论：
    pclntab 不随 strip 消失，函数名永远在二进制里。

### A4. [修正版] 某修仙肉鸽游戏协议逆向分析折腾记录 ★★★
- 作者/来源：吾爱破解『Android 原创』区（OP 用户名未在抓取内容中确认）
- 地区：中国
- URL：<https://www.52pojie.cn/thread-2057659-1-1.html>
- 一句话：私有游戏协议的完整还原实战：IL2CPP Dumper + Lua 脚本提取 → 发现硬编码
  AES 密钥 → 线格式不对称（客户端发 `[len:2][protoID:2][AES 密文]`，服务端回
  `[len:4][protoID:2][明文 protobuf]`）→ protobuf schema 重建（含协议 ID 枚举）→
  构造报文逐包验证解析正确。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.3 协议建模**：「请求/响应帧格式可以不对称」「选择性加密」是私有控制协议的
    常见设计——探测 keep-awake.sock 时不要假设收发同构。
  - **§2.3 闭环**：从提取到验证的完整证据链（协议 ID → 消息体 → 解密 → 解析），
    就是 §4.3「构造报文验证」的中文范例。

### A5. 用 radare2 进行网络协议逆向：从定位到动态调试的完整实战 ★★★
- 作者/来源：CSDN 博客（2026-10-18）
- 地区：中国
- URL：<https://blog.csdn.net/weixin_30082367/article/details/168383754>
- 核验：⚠️ 2026-12-01 HTTP 521（站点反爬），正文本轮未读，需浏览器打开。
- 一句话：radare2 协议逆向全流程长文：rabin2 预分析（-I/-E/-z/-s）→ 字符串 +
  `axt` 交叉引用定位协议函数 → 协议解析函数三特征（缓冲区偏移访问 / 网络 API 调用 /
  循环分支密集）→ 静态优先动态兜底（`db @ imp.recv` 看真实缓冲区）→ 构造报文闭环验证。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1/§4.3 方法论**：心法「先跑通最小可验证闭环（长度字段+命令字段），再滚雪球」
    与 SKILL.md §2.3 的科学方法论完全一致；「先看导入表、再看字符串、再看网络 API
    交叉引用」的顺序可直接搬去逆向 operator。
  - **§4.3 密钥提取**：先找密钥协商（EVP_PKEY_derive/ECDH）再找解密函数的警告，
    适用于带认证的控制 socket。

### A6. unix socket 抓包 ★★★
- 作者/来源：苍山落暮（tomtellyou）· 博客园（2022-06）
- 地区：中国
- URL：<https://www.cnblogs.com/tomtellyou/p/16363751.html>
- 一句话：Unix domain socket 抓包实操大全：socat 代理（把 unix socket 搬成
  TCP 8089 再用 tcpdump 抓）、strace `-e trace=write` 追踪、eBPF 版
  `unixdump`（Gui774ume，被作者称为 "tcpdump for unix domain sockets"）、
  SystemTap、gdb 内核调试。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.2/§4.3 核心工具**：keep-awake.sock 这类 unix socket **没有** tcpdump
    直接支持（AF_PACKET 看不到），这是观察协议流量的唯一现实路径——socat 透明代理
    可以在不破解协议的前提下看到自己发的请求和服务端响应，是错误码收敛的加速器。
  - 与 §4.3「手动等价命令」组合：先用 socat 代理看一次完整往返，再写最小探测。

### A7. 浅记 Go 语言逆向 ★★★
- 作者/来源：TLSN · 博客园（2022-05）
- 地区：中国
- URL：<https://www.cnblogs.com/lordtianqiyi/articles/16315905.html>
- 一句话：pclntab/moduledata 结构级中文详解：magic（1.16 前 `0xFFFFFFFB`、之后
  `0xFFFFFFFA`）、header 各字节含义、函数表项（entry + name 偏移）、firstmoduledata
  定位法——包括 `-buildmode=pie -ldflags "-s -w"` 下没有 `.gopclntab` 节时
  按 uintptr 遍历 `.noptrdata` 搜 magic 的暴力定位。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1**：当 GoReSym 在某个 operator 二进制上失效（PIE/自定义构建/节被改），
    这是自己写解析器的结构参考；typelinks 段是恢复结构体 JSON tag 的入口。

### A8. Claude 帮我逆向 Futu：把闭源行情通道做成命令行工具 ★★★
- 作者/来源：V2EX 原帖（项目：<https://github.com/bigbigmonkey123/futu-moni>）
- 地区：中国
- URL：<https://www.v2ex.com/t/1228058>
- 一句话：用 Claude Code 完整逆向富途/Moomoo macOS 桌面客户端的私有 FT 协议：
  32 字节大端 header + protobuf body、实时行情命令 `CMD 0x1AA8`、登录包重放
  （绕开完整复现 RSA 登录加密）、本地 SQLite `SecListDB` 证券 ID 解析、
  经 Certificate Transparency 日志发现服务入口，最终做出零依赖单文件 CLI。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4 全流程参照**：这是「逆向一个闭源桌面客户端 → 找到它的原生协议 → 自己实现
    最小客户端」的完整现代案例，与「逆向 operator → 找到 keep-awake.sock → 自己喂狗」
    结构同构。
  - **§4.3**：登录包重放思路——不必复现全部加密，录下合法登录包重放，快速进入协议本体；
    服务端只返回合并请求中第一只股票之类的坑，对应「一次只变一个变量」的收敛纪律。
  - **AI 协作经验**：明确划定边界（不许研究 OpenD/网页接口，只准看桌面客户端）才能
    让 AI 不绕开真正的目标——用 AI 做保活逆向时同样适用。

### A9. CtYun 天翼云电脑保活（纯协议，不影响正常客户端使用） ★★★
- 作者/来源：leleji · GitHub（2025-06 创建，439 stars / 124 forks）
- 地区：中国
- URL：<https://github.com/leleji/CtYun>
- 一句话：天翼云电脑协议级保活参考实现：账号登录 → 设备码绑定（短信验证码交互）→
  维持 WebSocket 保活连接（`keepAliveSeconds: 60`），多账号/Docker/配置文件模式，
  日志按账号+桌面编号区分「收到保活校验 / 发送保活响应成功」。
- 为什么对保活逆向任务有用（具体环节）：
  - **同问题域的真实实现**：证明「协议级云电脑保活」在中国云桌面圈是成熟玩法——
    不用官方客户端、不模拟点击，直接实现协议的保活动作。对照 SKILL.md §5 的
    Manus 案例：同样是找到平台自己的「保持唤醒」通路（这里是 WebSocket 保活帧）。
  - **§4.5 daemon 形态**：设备码持久化、保活周期 60s、按桌面独立任务的日志设计。
  - 同类实现（均真实存在，搜索验证）：<https://github.com/swcoffee/ctyun_alive>
    （精英版保活）、<https://github.com/4x25/CTYunPCKeepAlive>（保活+自动积分任务）。

### A10. 中国移动云电脑保活工具（协议级，无需官方客户端） ★★★
- 作者/来源：codming · NodeSeek（2026）
- 地区：中国
- URL：<https://www.nodeseek.com/post-638723-1>
- 一句话：逆向移动云电脑远程连接全链路（SOHO/CEM 业务 API → SCG 网关 AES-CTR
  认证 → 穿云 Trunk 多路复用 → SPICE 协议握手），发现保活的关键不是建连或认证，
  而是**必须完成 SPICE Display Surface 创建**；附 Go 写的单文件保活工具
  （每 10 分钟连接一次、保持 120 秒，压制 30 分钟关机倒计时）。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.3 的终极问题**：哪个协议动作才真正重置平台的空闲计时器？本文示范了
    「试错定位关键动作」的过程——连接不够、通道认证不够，必须走到 Display Surface
    创建。对 keep-awake.sock 的 op 收敛（keep_awake vs presence vs 其他）是直接的方法论对照。
  - **§3.2 机制定性**：断开→30 分钟关机的时序观察，就是 §4.2 要做的日志/行为观察。
  - 文中引用的详细协议分析博客 <https://codming.com/posts/cmcc-cloud-computer-keepalive/>
    当前 404（已核验），NodeSeek 帖内的架构摘要即为可用部分。

### A11. Oracle Cloud 甲骨文开始清退闲置 VPS 实例及保号措施 ★★
- 作者/来源：TNEXT（技术博客）
- 地区：中国
- URL：<https://tnext.org/12686.html>
- 核验：✅ 2026-12-01 实读（HTTP 200，标题一致）
- 一句话：汇总 Oracle Always Free 闲置回收规则与「强心针」方案：圆周率计算占用、
  NeverIdle、Oracle-server-keep-alive-script，并讨论触发条件是「与」还是「或」。
- **⚠ 阈值修正（2026-12-01 复核）**：本文写的「95% 时间 CPU<10%、网络<10%、内存<10%」
  与 Oracle 官方原文不一致——官方为 **CPU 第 95 百分位 <20%、网络 <20%、内存 <20%（仅 A1）**，
  7 天观察期；标题「4 核 24G」在当前官方页也对应 2 OCPU/12GB（存在版本漂移）。
  本条目**降级为 T4（二手汇编）**，规则一律以 `REFERENCES.md` §A7 官方原文为准。
- 为什么对保活逆向任务有用（具体环节）：
  - **§3.2 机制 B（idle 回收/销毁）的真实规则样本**：平台侧「闲置」的量化定义
    （阈值 + 时间窗）是设计策略的依据——把利用率稳定在高于闲置线的区间。
  - **§8 风险认知**：回收是停止/终止实例的破坏性操作，容器内无法对抗，只能提前规避。
    本条的长期价值是「社区转述会失真」的活样本：**任何阈值都要回官方原文核一遍**。

### A12. 继撬动甲骨文龟壳后……避雷及 🐢 保活指南 ★★
- 作者/来源：goodin · NodeSeek
- 地区：中国
- URL：<https://www.nodeseek.com/post-693570-1>
- 一句话：从「风控产品经理第一性原理」拆解保活：升级 PAYG 绑定信用卡是核心护城河
  （身份从白嫖者变客户）；部署轻量保活脚本把 CPU/内存稳在 15–20%；定期登录控制台、
  看账单、开工单模拟真人行为；公网 IP 上套 Nginx/Caddy 静态页做流量伪装。
- 为什么对保活逆向任务有用（具体环节）：
  - **平台判定模型的逆向**：站在出题人角度列举风控维度（利用率、控制台行为、
    公网端口画像），就是 §2.3「给机制命名」前的假设来源。
  - **反 idle 工程的社会工程维度**：技术指标之外的信号（登录行为、流量特征）。

### A13. [统计分析] 甲骨文封号与是否保活无关 ★★
- 作者/来源：RyanVan · NodeSeek
- 地区：中国
- URL：<https://www.nodeseek.com/post-502404-1>
- 一句话：用社区问卷数据（146 样本）对「保活方式 vs 封号」做 2×4 卡方检验
  （χ²=0.55，p=0.907，Cramér's V=0.062）、RR/Fisher 精确检验与 Wilson 置信区间，
  结论：两者无统计学显著关联，保活更可能是心理安慰。
- 为什么对保活逆向任务有用（具体环节）：
  - **§2.2 铁律的社区实证**：「流行经验 ≠ 事实」。本 skill 反复强调不许凭直觉下结论——
    这篇是「用可证伪统计否证一个广泛流传的经验」的完整示范；做保活决策前，
    先问「我的证据是什么」。
  - 也提示：真正致命的封号因素可能是信用卡三验/风控，而非 CPU 利用率——归因可能错。

### A14. 各位大佬的甲骨文云都是如何保活的呢，防止突然被关闭 ★★
- 作者/来源：rosebush373 · V2EX（2025-08，19 回复）
- 地区：中国
- URL：<https://v2ex.com/t/1152320>
- 一句话：V2EX 高回复保活讨论：`fogforest/lookbusy` docker（`CPU_UTIL=10-20`、
  `MEM_UTIL=15`、`SPEEDTEST_INTERVAL=120`）、信用卡验证次数与封号关系、
  「JP ARM 机器 uptime 1195 天未保活也活着」的反例、以及「整活越多死得越快」的共识。
- 为什么对保活逆向任务有用（具体环节）：
  - **§3.2 机制 B 的对抗参数**：lookbusy 的具体占用数值可直接作为反 idle 脚本的参数模板；
    同时给出「不保活也活着」的反例，提醒别把相关性当因果（与 A13 互证）。

### A15. 甲骨文保活不用啥脚本，自己就能活 ★★
- 作者/来源：Luckysunnny · V2EX（2024-04）
- 地区：中国
- URL：<https://v2ex.com/t/1034189>
- 一句话：作者自写监控脚本抓到实例「失联」元凶：`unattended-upgrades` 自动更新
  执行时占满资源，随后实例被判闲置/失联——保活失效的真实原因可能是系统自身行为。
- 为什么对保活逆向任务有用（具体环节）：
  - **§2.3 OBSERVE→HYPOTHESIZE→TEST 闭环**：不猜「平台又改规则了」，而是写监控
    抓现场，最终定位到 apt 自动更新。保活 daemon 的每次异常都该这样先取证再修正。
  - **§4.2**：监控日志（而非常识）才是回收事件的真相来源。

### A16. 天翼云电脑如何后台保活？ ★★
- 作者/来源：reseen · V2EX（2024-08）
- 地区：中国
- URL：<https://www.v2ex.com/t/1061631>
- 一句话：天翼云电脑后台约半小时自动断连、断连后几分钟自动关机；讨论 AHK 每
  20 分钟切换客户端保活、安卓模拟器 + 扫码登录等方案，以及官方登录态
  （短信/扫码）给自动化带来的困难。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.2 时间线观察**：掉线→自动关机的时序就是平台冻结决策的输入；登录态强校验
    （设备绑定/短信）解释了为什么协议级保活要先解决设备码（对照 A9）。

### A17. 腾讯 cloudStudio 保活方案 ★★
- 作者/来源：grbox · NodeSeek
- 地区：中国
- URL：<https://www.nodeseek.com/post-423500-1>
- 一句话：cloudStudio 关掉标签页 10 分钟即回收；方案是在云服务器上用 Docker 跑
  `jlesage/firefox` 云浏览器，持续访问并操作 CloudStudio 页面模拟用户在线，
  只关 VNC 标签不关浏览器窗口。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.3 的 plan B**：当协议逆向走不通（或平台检测「真实用户行为」）时，
    「模拟用户在场」是兜底方案；也帮助理解平台判定的是「会话/标签页存在」而非
    纯网络心跳——这决定了保活动作必须模拟到哪一层。

### A18. Oracle-server-keep-alive-script（服务器资源占用脚本） ★★
- 作者/来源：spiritLHLS · GitHub（2.5k stars / 511 forks）
- 地区：中国
- URL：<https://github.com/spiritLHLS/Oracle-server-keep-alive-script>
- 一句话：最主流的甲骨文保活脚本：CPU（单核配额百分比，systemd 下再写 `CPUQuota`
  双重限幅）/ 内存（目标 25%，占 300s 休 300s）/ 带宽（每 45 分钟下载 6 分钟）
  三占用项可选，systemd + cron 双调度，原子目录锁防并发重入，一键卸载。
- 为什么对保活逆向任务有用（具体环节）：
  - **机制 B 对抗的工业级参考**：占用型保活的调度、限幅（CPUQuota）、降级
    （无 speedtest 回退估算）、锁与日志设计——SKILL.md §4.5 的 daemon 可以直接借鉴。
  - README 如实声明「资源占用能否影响回收策略没有确定保证」——与 §8 风险章节一致。

### A19. NeverIdle ★★
- 作者/来源：layou233 · GitHub（1k stars）
- 地区：中国
- URL：<https://github.com/layou233/NeverIdle>
- 一句话：Go 写的资源定期浪费工具：`-cp 0.15`（CPU 百分比浪费，随机器负载浮动）、
  `-m 2`（常驻 2GiB 内存）、`-n 4h`（每 4 小时跑一次 Speed Test）、默认最低优先级
  （nice）让路给其他进程，支持 Docker。
- 为什么对保活逆向任务有用（具体环节）：
  - **最小对抗实现**：参数化占用比例 + 低优先级 + 定时网络浪费，是「打强心针」
    的最小形态；`-cp` 随负载浮动的设计避免与真实业务抢资源（对照 §4.5 周期选择思路：
    任何单次动作都不该影响被保护的业务）。

### A20. Serv00 到底需不需要 90 天续期？（官方表态） ★★★（T1）
- 作者/来源：NodeLoc 论坛帖（转述 Serv00 官方论坛管理员回复，回复时间 2025-01-30；发帖 2025-03-29）
- 地区：中国（转述国际官方论坛）
- URL：<https://www.nodeloc.com/t/39012>
- 核验：✅ 2026-12-01 实读（HTTP 200，标题一致）
- 一句话：管理员明确回复「**不检查账户登录活跃度，也无此计划**」，并表示账号上的
  10 年期限字段未来会移除或替换；帖内另有用户称 S1 账户一年多未登录、网站仍存在。
- 为什么对保活逆向任务有用（具体环节）：
  - **直接修正一条广泛流传的旧规则**：把「90 天不登录封号」降级为历史传闻——
    serv00 的账号层风控应以官方表态为准；保活重点回到**进程/服务层被清理**（A21/A22）。
  - **§2.2 铁律的又一实证**：社区反复转述的「规则」可能早已失效，动手前先找官方原文。

### A21. 借助 Serv00 的 Phusion Passenger 实现进程保活 ★★（T3）
- 作者/来源：NodeLoc（2024-09-04）
- 地区：中国
- URL：<https://www.nodeloc.com/t/topic/21641>
- 核验：✅ 2026-12-01 实读（HTTP 200，标题一致）
- 一句话：文中称官方文档规定「网站 24 小时无请求强制休眠」；作者实测两个进程在无请求
  的情况下仍存活（**未给出 kill 前后日志、持续时长或休眠/恢复对照**），附进程 PID 检查、
  失败重启与 HTTP 唤醒代码。
- 为什么对保活逆向任务有用（具体环节）：
  - **§1.4 网页保活派的过程记录**：外部 HTTP 请求唤醒 + 容器内检查进程的组合形态；
  - **证据边界**：官方「24 小时规则」本轮抓取超时未核实、作者验收弱——**单源待证**，
    只能当假设，不能当 serv00 的确定规则。

### A22. serv00 免费虚拟主机的续期和网站数据备份 ★★（T2/T3）
- 作者/来源：NodeSeek（post-24720-1；页面显示 1167 days ago）
- 地区：中国
- URL：<https://www.nodeseek.com/post-24720-1>
- 核验：✅ 2026-12-01 实读（HTTP 200，标题一致）
- 一句话：作者实测：SSH 打包网站目录 + WebDAV 上传「命令可执行，但加入 cron 后不行」；
  数据库因权限不足无法通过 SSH dump，改用程序自身 autoBackup 定时邮件备份。
  有完整步骤与代码，**未展示备份完整性检查或实际恢复验收**；脚本含明文凭据写法
  （此处不转述代码）。
- 为什么对保活逆向任务有用（具体环节）：
  - **数据保全章节的实操样本**（见 `STRATEGIES_AND_TUTORIALS.md` 数据保全）；
  - **反面提醒**：备份写完必须做一次恢复演练——「有备份」和「能恢复」是两件事。

### A23. segfault 免费机全自动保活教程（SHELL+VNC） ★★（T2）
- 作者/来源：NodeLoc（2025-08-03，61 条回复）
- 地区：中国
- URL：<https://www.nodeloc.com/t/53676>
- 核验：⚠️ 2026-12-01 HTTP 200、关键步骤提取成功（`screen -R vncserver`、`vncserver :0`、`Ctrl+A D`），完整正文未逐段实读
- 一句话：不碰平台接口的「保持活跃连接」路线——SSH + screen 挂 VNC 会话，
  始终保持一条活跃连接让平台判定「有人在用」（标题自称全自动保活）。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.3 的 plan B**（与 A17 同派）：当协议逆向走不通时，模拟「会话存在」兜底；
  - 它同时暴露了判定口径问题：如果平台看的是**计算活动**而非连接存在，这条路无效——
    上机前先按 §2.6 对齐判据。

### A24. vps-utility-box：防止闲置 VPS 被云厂商回收（脚本发布帖） ★★（T2）
- 作者/来源：NodeSeek 作者发布帖（post-665254-1；页面显示发布约 2026-03、编辑约 2026-04）
- 地区：中国
- URL：<https://www.nodeseek.com/post-665254-1>
- 核验：✅ 2026-12-01 实读（HTTP 200，标题一致；项目仓库链接见帖内）
- 一句话：Bash 模块化 VPS 维护工具，明确主打「**三维立体保活：CPU 计算 + 内存占用 +
  网络下行流量** 三大监控指标」，随机负载、清理物理残留、交互式一键部署。
- 为什么对保活逆向任务有用（具体环节）：
  - **造负载派的「三维对齐」实现样本**：不确定平台看哪项指标时，三项同时维持
    高于是非线之上；与 A18（CPU 配额限幅）/A19（参数化浪费）对照阅读；
  - 帖内「清理残留/无痕卸载」的工程细节，是对「保活动作要可回滚」的提醒。

### A25. linux.do：PM2 经常被杀、cron 好像也会被删（线索，未达收录标准） ★
- 作者/来源：linux.do 短帖
- 地区：中国
- URL：<https://linux.do/t/topic/179594>
- 核验：⚠️ 2026-12-01 本机 403（Cloudflare 盾），需浏览器打开；内容为简短陈述
- 一句话：「PM2 经常被杀、cron 好像也会被删」的社区短陈述，无步骤/日志/对照。
- 为什么保留：仅作 §2.5「serv00 进程层会被清理」的旁证线索，**不作为独立依据**。

---

## B. 美国 / 国际

### B1. A "kill" button for control groups ★★★
- 作者/来源：Jonathan Corbet · LWN（2021-05-03）
- 地区：美国
- URL：<https://lwn.net/Articles/855049/>
- 一句话：`cgroup.kill` 的设计与语义：向非 root cgroup 的 `kill` 文件写 `1`，组内
  所有进程（含子孙组）立即收到 SIGKILL；写入时置位防止 fork 新进程；threaded mode
  下会失败；内核线程不受影响。Christian Brauner 补丁集，明确用例之一就是容器管理
  （「决定这个容器该消失时，kill 是最快最直接的方式」）。
- 为什么对保活逆向任务有用（具体环节）：
  - **§3.2 机制 B 的内核级工具**：平台「回收/销毁」沙箱的标准实现——遇到
    「容器/进程整体消失、日志出现 Reclaiming」时，这就是对应内核机制；systemd
    停止服务、用户态 OOM killer 也复用它。
  - 与 `cgroup.freeze`（REFERENCES.md A1.1）构成平台侧「暂停你 vs 杀死你」的两个
    内核开关，鉴别回收机制时先分清平台按的是哪个。

### B2. Extracting type information from Go binaries ★★★
- 作者/来源：Ivan Kwiatkowski（前 Kaspersky GReAT）· Securelist（2021-10）
- 地区：美国/国际
- URL：<https://securelist.com/extracting-type-information-from-go-binaries/104715/>
- 一句话：Go 类型信息提取深度文：`rtype` 结构逐字段拆解、`runtime.newobject`
  调用如何暴露结构体、从 typelinks 还原类型——案例中直接从恶意软件恢复出
  描述 C2 通信内容的结构体。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1 的深层能力**：Mandiant 文章讲「能恢复」，这篇讲「怎么读类型」——
    operator 的结构体 JSON tag（= 线上协议字段名，见 SKILL.md §4.1）就活在
    typelinks/rtype 里；这是不猜字段名的根本依据。

### B3. Reverse Engineering Go Binaries with Ghidra ★★★
- 作者/来源：CUJO AI 威胁情报团队（2020-10，Hacktivity2020 演讲材料）
- 地区：美国
- URL：<https://cujo.com/blog/reverse-engineering-go-binaries-with-ghidra/>
- 一句话：Go 二进制两大难点及 Ghidra 脚本解法：①strip 后函数名丢失（`main.main`
  仍在 `.gopclntab`，go_func.py 三步行恢复，eCh0raix 勒索软件实测）②Go 字符串
  不可识别（无 null 结尾、指针+长度、存成大 string blob，所以 6540 个字符串里
  搜 "hacktivity" 搜不到；find_dynamic_strings.py 按架构匹配指令序列）。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1 假象解释**：为什么 `strings` 输出会把相邻字面量粘成一团、为什么
    Ghidra/IDA 默认看不懂 Go 字符串——避免把粘在一起的字符串当协议证据。
  - 提供可复用脚本（go_func.py / find_dynamic_strings.py，见 GitHub ThreatIntel 仓库）。

### B4. UNIX Socket Peer Credentials: Bind Local IPC to Kernel-Observed Identity ★★★
- 作者/来源：nalar.dev 个人技术博客（2026-09）
- 地区：美国
- URL：<https://nalar.dev/unix-socket-peer-credentials-bind-local-ipc-to-kernel-observed-identity/>
- 一句话：`SO_PEERCRED`（connect/listen/socketpair 时刻的快照，之后不随对端
   credential 变化）vs `SCM_CREDENTIALS`（消息时刻，`recvmsg` 控制消息链读取，
  内核校验自报值）的精确语义辨析，及「授权整个连接 vs 授权单条消息」的策略差异。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.4 的现代精确语义**：operator 用 SO_PEERCRED 拿 PID → 读
    `/proc/<pid>/cgroup` 做 peer 白名单——理解「凭证是连接时刻快照」对长连接
    保活 daemon 很重要（daemon 入组后再连接，顺序错了就 `not_a_desktop`）。
  - 解释为什么「请求体里自称的身份」不可信而内核通道可信。

### B5. All the data can be yours ★★
- 作者/来源：Jerome Paulos · 个人博客（2024-10，Hacker News 首页 595 分：
  <https://news.ycombinator.com/item?id=42057903>）
- 地区：美国
- URL：<https://jero.zone/posts/reverse-engineering-apis>
- 一句话： undocumented API 发现方法论长文：GitHub 代码搜索正则（找域名下的
  `.json/.xml` URL）、网络监视器找 fetch/GraphQL 端点、introspection 被关时
  **靠错误消息「纠正 typo」猜字段**、robots.txt、Google 搜 "ASP.NET Web API Help
  Page"、strings 扫 iOS bundle、crt.sh/子域名发现工具清单。
- 为什么对保活逆向任务有用（具体环节）：
  - **§2.5 决策树 B 的同构经验**：「服务端错误消息会提示它期待的字段名」——这与
    `bad_request → ttl_out_of_range` 的错误码收敛是同一战术；私有协议探测时，
    每个错误都是免费schema 提示。
  - §4.2 的发现面扩展：协议入口不一定在二进制里，CT 日志/GitHub/帮助页都可能泄露。

### B6. Unix Sockets For Auth ★★
- 作者/来源：mivehind.net 个人博客（2017-05）
- 地区：美国/国际
- URL：<https://mivehind.net/2017/05/21/unix-sockets-for-auth/>
- 一句话：SO_PEERCRED 的安全语义与陷阱：凭证在 `connect()` 时设定、之后可被对端
  drop privileges 改变（但不能用来提权）；用 `/proc/<pid>/exe` 做可执行文件过滤
  的陷阱——shebang 脚本的 exe 指向解释器而非脚本。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.4**：理解平台为什么敢用 SO_PEERCRED + `/proc/<pid>/cgroup` 两级校验，
    以及为什么「伪装 PID/UID 然后连上去」不可行（cred 内核记录、不可伪造）。
  - 提醒：读 `/proc/<pid>/cgroup` 存在 PID race，SO_PEERCRED 没有（REFERENCES.md A3.4 同主题）。

### B7. Linux kernel hacking – support SO_PEERCRED for local TCP socket connections ★★
- 作者/来源：daveti · davejingtian.org（2015-10）
- 地区：美国
- URL：<https://davejingtian.org/2015/10/06/linux-kernel-hacking-support-so_peercred-for-local-tcp-socket-connections/>
- 一句话：内核黑客视角拆解 SO_PEERCRED：从 `sock_getsockopt()` 的 `sk->sk_peercred`
  到尝试给本地 TCP 连接实现同样机制（tcp_v4_conn_request → selinux_inet_conn_request
  hook → 撞上 `skb_orphan()` 断链 → 最终给 skb 加字段并在 loopback_xmit 里填 PID），
  附补丁源码。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.4 的内核级原理**：ucred 到底从哪来、为什么 unix socket 天然有而 TCP 没有
    （loopback 会 orphan skb）。若要写自己的凭证校验/探测工具，这是内核依据。
  - 附带价值：`ss`/tcp_diag 找 socket→PID 映射的性能讨论（约 8ms vs getsockopt <30us），
    与 §4.2 的 socket 枚举手段相关。

### B8. Inside GoReSym: how Mandiant recovers symbols from stripped Go binaries ★★
- 作者/来源：OffSec Blog（2026-10）
- 地区：美国/国际
- URL：<https://www.offsecblog.com/2026/10/inside-goresym-how-mandiant-recovers.html>
- 一句话：GoReSym 工具解剖：pclntab/moduledata 定位策略、`-t/-d/-p/-strings/-m/-human`
  旗标全解、JSON 输出结构（Version/BuildId/Arch/TabMeta/ModuleMeta/Types/Files/
  Strings/UserFunctions）、版本覆盖边界（pclntab 回溯到 Go 1.2、类型解析 1.5 起、
  已支持 1.24）、抗损坏 magic 自动修复与 UPX 处理。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1 工具选型速查**：operator 二进制过 GoReSym 时的预期输出（含
    `UserFunctions`——直接看到 `main.*` 函数名）与失败时的退路（`-v` 手工指定版本）。
  - 版本兼容表告诉你「太老的 Go 二进制恢复不出类型」的现实边界。

### B9. Lesson 8.2: Recovering function names and types in Go binaries ★★
- 作者/来源：HaiND（越南开发者，英文内容；配套 Lesson 8.1 讲 Go 二进制形态）
- 地区：越南/英文社区
- URL：<https://haind03.github.io/posts/re-8-2-recovering-function-names-types-go-binaries/>
- 一句话：教学式 Go 符号恢复：为什么 strip 后 pclntab/moduledata 仍在（runtime
  自己 panic 栈要用）、`GoReSym -t -d -p` 一条命令、IDAGolangHelper/Ghidra GOA
  插件、**Go 1.17 ABI 变化（栈传参→寄存器传参）决定你怎么读函数参数**。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1 快速上手 + 版本意识**：拿到 operator 先 `go version -m` 看编译版本，
  再决定参数解读方式；对读反汇编、判断 op 处理函数的入参（ttl 字段从哪来）很关键。

### B10. Some notes, tools, and techniques for reverse engineering Golang binaries ★★
- 作者/来源：0xdevalias（Glenn Grant）· GitHub Gist（持续更新的导航型长文）
- 地区：美国/国际
- URL：<https://gist.github.com/0xdevalias/4e430914124c3fd2c51cb7ac2801acba>
- 一句话：Go 逆向工具链一站式导航：go-re.tk 家族（GoRE 库 / redress / PyGoRE）、
  GoReSym、IDAGolangHelper、gostringsr2、Binary Ninja 插件、OSIRIS NYU 的
  Go deepdive 系列，每项附说明与链接。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1 备选工具**：Mandiant GoReSym 之外的替代路线（redress 的 `strings`
    子命令、gore 库可脚本化），在 GoReSym 不兼容某个冷门 Go 版本时切换。

---

## C. 俄罗斯技术社区（Habr）

### C1. Реверс бинарных файлов Golang с использованием GHIDRA. Часть 1 ★★★
- 作者/来源：ap_security · Habr（2023-09，14K 阅读；内容译自 CUJO AI 的
  Ghidra Go 逆向文章，俄语社区讨论载体）
- 地区：俄罗斯
- URL：<https://habr.com/ru/articles/758310>
- 一句话：俄语区传播最广的 Go 逆向长文：静态链接 Go 二进制体积与函数规模（hello
  world = 1790 个函数，strip 后 Ghidra 只识别 1139 个）、pclntab 结构与
  go_func.py 恢复函数名、Go 字符串 6540 个但搜不到关键词的存储问题、
  从 eCh0raix 恢复 `main.Info` 结构体（直接看出恶意软件从 C2 期待什么数据）、
  以及 Windows Go 二进制无 pclntab 节需手工搜字段的注意事项。
- 为什么对保活逆向任务有用（具体环节）：
  - **§4.1**：与 B3 同源的俄语版本，附俄语术语对照；「恢复结构体=读到协议期望的
    字段」是 Go operator 逆向的核心价值示范。
  - 文末工具清单（IDA/radare2/Binary Ninja/Ghidra 各生态的 Go 助手）是快速入口。

### C2. Как обновить ядро в системе без перезапуска сервисов（CRIU 实战） ★★★
- 作者/来源：avagin（Andrei Vagin，CRIU 维护者）· Virtuozzo 企业博客 × Habr（15K 阅读）
- 地区：俄罗斯
- URL：<https://habr.com/ru/companies/virtuozzo/articles/318522>
- 一句话：CRIU 一线实战：给跑着 ssh 会话的 VM 换内核而进程无感知——`criu dump`
  整个进程子树（含 tcp/unix socket、文件锁、远端 fd）→ 新内核里 restore；
  连撞 PID 冲突（用 pid namespace 解决）、pty 编号占用（crit 改镜像 JSON）、
  `PR_SET_MM` EACCES（内核看到已删文件的执行位被 dpkg 摘掉）等深坑，33 次尝试才成功。
- 为什么对保活逆向任务有用（具体环节）：
  - **§3.2 机制 C（checkpoint-SIGTERM）的深度理解**：checkpoint/restore 会把
    PID、pty、socket、文件引用全部写进镜像——这解释了为什么平台周期性快照时
    daemon 必须能扛 SIGTERM 并重启（§4.5 `RestartForceExitStatus=SIGTERM`），
    以及为什么恢复后「同一 PID」不保证。
  - CRIU 是「冻结 + 存盘」的另一面（REFERENCES.md A4 讲官方能力，这篇讲真实战争的代价）。

---

## Reddit 专项说明（如实）

按任务要求检索了 Reddit 的相关社区，结论如实说明：

- **r/VPS**：`keepalive` 相关内容基本是**网络层**话题（WireGuard Persistent
  Keepalive、SSH 断连、TCP keepalive），与「平台级 anti-idle / 防回收」不是同一个
  问题域，且为短帖（★），未收录。
- **r/oraclecloud**：闲置回收讨论真实存在且活跃（如
  <https://www.reddit.com/r/oraclecloud/comments/1ulme2e/my_always_free_oracle_instance_got_idlereclaimed/>
  「实例被 idle-reclaimed 且配额被静默下调」），但以遭遇分享+短问答为主（★），
  未达收录标准；深度实战沉淀在中国社区（A11–A19）。
- **r/ReverseEngineering / r/AskReverseEngineering**：Go stripped binaries、
  协议逆向以提问和链接聚合为主（如
  <https://www.reddit.com/r/ReverseEngineering/comments/yru6p/reverse_engineering_network_protocols>），
  真正有深度的内容在个人博客与看雪/吾爱（A1–A8、B2–B5）。
- **结论**：Reddit 适合做「发现问题/遭遇」的信号源，不适合作为本任务的深度参考来源。

---

## 未找到高质量来源的方向（如实说明，不编造）

1. **phrack**：未找到与现代协议逆向/保活技术栈匹配的长文。现存经典（LOKII 实现、
   Project Hades: TCP weaknesses、white-box cracking 等）属于 90 年代末—2010 年代的
   另一个技术世代，不覆盖 unix socket 协议逆向 / Go 二进制 / cgroup / 容器保活。
2. **Reddit 无 ★★+ 的 VPS/沙箱保活长文**（原因见上节）；俄语区（Habr）同样没有
   「VPS 防回收」主题的实战长文——俄语深度内容集中在 cgroups/容器机制与 CRIU（C1/C2）。
3. **先知社区（security.alibaba.com）**：未检索到与 unix socket 协议逆向、容器保活
   相关的深度长文；站点内容以漏洞披露与SRC公告为主。
4. **Manus / Cue 平台本身的第三方逆向文章**：不存在。该平台的一手资料只有配套仓库
   <https://github.com/Circumsized/cue-keepalive> 的逆向记录（SKILL.md §5 即摘自它）。
5. **systemd logind 的「anti-idle」深度社区长文**：未检索到；官方
   `logind.conf(5)`（`IdleAction=`/`IdleActionSec=`）已在 REFERENCES.md 体系内覆盖，
   社区层无达标文章。
6. **HostLoc（全球主机交流论坛）**：保活内容以脚本短帖为主（如圆周率计算占用、
   Google Voice IFTTT 保号，★ 级），本次未逐条核验深度，按收录标准未收；
   同主题的深度内容在 NodeSeek（A10/A12/A13/A17）。
7. **linux.do 的 InstaBox 保活脚本帖**（如
   <https://linux.do/t/topic/3064685>、<https://linux.do/t/topic/3051236>）真实存在，
   但属「一键脚本分享」（★ 级，且针对 120 分钟硬上限的免费沙箱），按标准未收录；
    其英文世界的同类项目（instabox-keepalive）同为脚本级，亦未收录。

---

## 本轮 URL 复核结果（2026-12-01，curl + 标题比对）

> 对文件内全部条目做可达性复核。状态定义：✅ 200 且标题一致 · ⚠️ 200 但正文/标题未能读取
> （反爬、CF 盾、需 JS/登录）· ❌ 本机不可读（超时/403/000）。
> 复核不等于「已读全文」——实读状态以各条目「核验」行为准。

| 状态 | URL | 备注 |
|---|---|---|
| ✅ | bbs.kanxue.com/thread-293148.htm · thread-293635.htm · thread-293634.htm | 标题核对一致 |
| ⚠️ | 52pojie.cn/thread-863558-1-1.html | 200 但标题为空（反爬），正文未读 |
| ⚠️ | 52pojie.cn/thread-2057659-1-1.html | 200 但标题异常（截断） |
| ⚠️ | blog.csdn.net/weixin_30082367/article/details/168383754 | HTTP 521（站点反爬），本轮不可读 |
| ✅ | cnblogs.com/tomtellyou/p/16363751.html · lordtianqiyi/articles/16315905.html | 标题一致 |
| ✅ | v2ex.com 四帖（1228058 / 1152320 / 1034189 / 1061631） | 标题一致 |
| ✅ | nodeseek 帖（638723 / 693570 / 502404 / 423500 / 24720 / 665254） | 标题一致 |
| ⚠️ | linux.do 六帖（181957 / 491153 / 165552 / 180293 / 289208 / 179594） | 403 Cloudflare 盾，需浏览器打开 |
| ✅ | nodeloc.com t/39012 · t/topic/21641 · t/topic/23763/3 · t/53676 | 标题一致 |
| ✅ | zgcwkj.com/archives/234.html · tbr8.org/?p=9847/ · blog.nbvil.com/blog/serv00playalive | 标题一致 |
| ⚠️ | freebuf.com/articles/web/488672.html | 200 但标题为空（反爬），正文未读；且属攻击持久化语境 |
| ✅ | trusts.top Docker Pull/Push · host.laowei8.com/instabox-keepalive-guide.html · tnext.org/12686.html | 标题一致 |
| ✅ | taogoldi.github.io · frichetten.com · oasis-security.io | 标题一致 |
| ❌ | lemmy.world/post/40916890 | 本机取不到（000），且为 JS 渲染页 |
| ⚠️ | mp.weixin.qq.com Instabox 长文 | 200 但返回反爬壳页，正文需微信内打开；链接可能失效，建议存档 |
| ✅ | bbs.huaweicloud.com/blogs/490088 · .cn/blogs/522722 · .cn/blogs/527063 | 标题一致（内容等级见 STRATEGIES 修正说明） |

---

## 检索方法（供后续自行刷新）

- 英文：`GoReSym pclntab symbol recovery`、`extracting type information Go binaries`、
  `unix domain socket protocol reverse engineering`、`SO_PEERCRED vs SCM_CREDENTIALS`、
  `cgroup.kill LWN`、`reverse engineering APIs methodology`、`VPS keepalive anti-idle`
- 中文：`协议逆向 实战`、`Go 逆向 pclntab`、`unix socket 抓包 socat`、`保活 回收 闲置`
  （站点限定：`site:v2ex.com` / `site:nodeseek.com` / `site:52pojie.cn` /
  `site:bbs.kanxue.com` / `site:cnblogs.com` / `site:csdn.net`）
- 俄文：`habr.com реверс golang ghidra`、`habr.com CRIU checkpoint restore`、
  `habr.com cgroups freezer`
- 社区直接逛：V2EX 标签「后台保活/保活」、NodeSeek「技术/日常」分区、
  吾爱破解『脱壳破解区』、看雪「逆向工程」版。
- **收录纪律**：新条目必须先 web_search + web_extract 验证 URL 可达、内容达标，
  再按本文件格式追加；只收 ★★/★★★，宁缺毋滥。
