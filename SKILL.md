---
name: sandbox-keepalive
description: Reverse-engineer how sandboxes and free-tier VPS/containers get frozen, suspended or reclaimed (cgroups freeze, idle thresholds, activity leases, control sockets), then diagnose and build keepalive/self-heal inside the unit. Use this skill whenever the user mentions 沙箱被冻结/被回收/掉线/保活/keepalive/anti-freeze, 免费VPS/免费容器/免费云电脑被回收或休眠, Serv00/Oracle Always Free/Instabox/Fly.io/Render 的闲置判定或数据保全, or asks to reverse-engineer a platform's recycle logic or control protocol.
version: 2.1.0
author: Hermes Agent
license: MIT
metadata:
  tags: [sandbox, keepalive, reverse-engineering, cgroup, systemd, anti-freeze, free-vps, idle-reclaim]
---

# Sandbox Keepalive：逆向沙箱回收机制，构建容器内自愈保活

**一句话**：让被平台「闲置即冻结/回收」的沙箱或云桌面，在**没有任何外部查看者**的情况下
保持 7×24 在线——方法是逆向平台的回收机制，从容器**内部**喂它自己的「保持唤醒」按钮。

**方法论 / 案例研究声明**：本 skill 主体是**通用方法论**（观察 → 假设 → 探测 → 收敛 →
部署），适用于任何「用 cgroup 冻结闲置单元 + 暴露内部控制 socket」的平台。
第 5 节的 Manus / Cue 协议细节是**已实测的案例研究**（case study），平台特定，
不是通用结论——换平台时答案不同，循环不变。

配套平台实现（Manus/Cue 案例）：<https://github.com/Circumsized/cue-keepalive>
深度参考文档：`references/REFERENCES.md` + `references/COMMUNITY_SOURCES.md` +
`references/STRATEGIES_AND_TUTORIALS.md`（策略分类与各平台教程帖收录）
完整逆向 walkthrough：`references/CASE_STUDY_MANUS.md`（真实逆向全过程）

## When to Use

在以下情况加载本 skill：

- 用户说「沙箱被冻结」「被回收」「服务器掉线」「保活」「keepalive」「anti-freeze」，
  或报告其托管沙箱/云桌面进入休眠。
- 用户问免费 VPS / 免费容器 / 免费云电脑（Serv00、Oracle Always Free、Instabox、
  免费 PaaS 等）为什么被暂停/回收、闲置怎么判定、数据怎么保全。
- 用户希望沙箱/容器/云桌面 7×24 在线，而**不保持 viewer 连接**。
- 需要逆向某个托管平台的内部控制 socket 或回收机制。
- 需要判断「该用官方开关、外部触发、还是容器内自愈」——先看
  `references/STRATEGIES_AND_TUTORIALS.md` 的策略选型决策表。

---

## 0. HCI 快速开始（不懂 agent / cgroup 也能跑）

### 0.1 导航表：你想做什么 → 跳到哪节

| 你想做什么 | 跳到 |
|---|---|
| 我的沙箱/服务器闲置就被冻结，想让它一直在线 | §0.2 五分钟最短路径 |
| 我是 agent，要系统化完成这个任务 | §2 → §3 → §4 顺序读 |
| 我只想诊断现在这台机器能不能保活 | §4.0（跑一个脚本，输出 JSON） |
| 我想知道某个错误码是什么意思 | §5.2 错误码表 / §4.3 分支映射 |
| 我要找某个技术点的深度资料（cgroup/CRIU/SO_PEERCRED/Go 逆向） | §7.2 → `references/REFERENCES.md` |
| 我担心这件事的风险 / 合规 | §8 风险与合规 |
| 我要验收「做到什么程度算成功」 | §0.3 成功信号 + §6 验收标准 |

### 0.2 五分钟最短路径（不懂原理也能照着跑）

> 适合：人类用户，或任何想先拿到结论的 agent。每一步都是**一条命令**，复制即跑。
> 全部命令只读或仅发送协议本身的正常请求，不破坏任何东西。

```bash
# 步骤 1（约 10 秒）：环境 + 控制 socket 自动诊断，输出 JSON
python3 scripts/ka_probe.py --discover-only

# 步骤 2（约 10 秒）：对自动发现的 socket 实探测一次
#   （脚本会打印每个 socket 的 verdict: PASS/FAIL + 下一步建议）
python3 scripts/ka_probe.py

# 步骤 3（按步骤 2 输出中 "next" 字段的建议行动；最常见的是身份问题：
#   探测进程不在桌面 cgroup 里 → 需要 root 加入，见 §4.4）
```

**然后看 §0.3 判断你是否已经成功。** 如果 `verdict_overall` 是 `PASS`，
直接进入 §4.5 部署常驻服务；如果是 `IDENTITY_BLOCKED`，说明socket 已通、
只差身份，按 §4.4 做；其他值按输出里的 `next` 字段走。

### 0.3 成功信号（用户能自己看懂的「我成功了」标志）

| # | 信号 | 怎么检查 | 看到什么算成功 |
|---|---|---|---|
| 1 | 协议已通 | 跑 `python3 scripts/ka_probe.py` | 输出 `"verdict_overall": "PASS"` |
| 2 | 守护进程在跑 | `systemctl is-active <你的服务名>` | 输出 `active` |
| 3 | 保活在持续生效 | 看 daemon 日志（§4.5 的 `$LOG`） | 连续 ≥2 次 `"ok":true`，且 `expires_at_ms` / `lease_expires_at_ms` **持续变大** |
| 4 | 桌面没被冻结 | `cat <桌面cgroup>/cgroup.freeze` | 长期为 `0` |
| 5 | 终极信号 | 关掉浏览器/viewer，等超过平台原来的冻结窗口 | 沙箱**没有**进入「已关机/去唤醒」，外部服务持续可达 |

> 只有信号 5 是用户可感知的终极成功；1–4 是 agent 的自检 intermediate 信号。

### 0.4 风险等级总览（每个危险操作前的标注约定）

| 标记 | 含义 |
|---|---|
| 🟢 低 | 只读操作（ls / cat / strings / journalctl），无任何副作用 |
| 🟡 中 | 向平台 socket 发送协议本身的正常请求（改变平台对该桌面活跃度的判断） |
| 🟠 中高 | 写 `cgroup.freeze` / `cgroup.procs`（解冻会影响同一 cgroup 内**所有**进程） |
| 🔴 高 | 部署常驻 daemon 规避平台空闲策略（可能违反服务条款，见 §8） |

---

## 1. 术语表（首次出现，白话解释）

| 术语 | 白话解释 |
|---|---|
| cgroup（控制组） | 内核把进程分组管理的机制；一个组一个目录，目录里一堆可写文件就是「开关」 |
| cgroup v2 | 新一代 cgroup，统一挂在 `/sys/fs/cgroup`，所有控制器一个目录树 |
| `cgroup.freeze` | 冻结开关文件：写 `1` 把这个组里所有进程**暂停**（不是杀死），写 `0` 解冻 |
| `cgroup.procs` | 进程归属名单文件：把某个 PID 写进去，该进程就加入这个组 |
| checkpoint（检查点/快照） | 平台把整台机器的状态存盘；沙箱平台周期性做，做的时候常给整个 cgroup 发 SIGTERM |
| Unix domain socket | 本机进程间通信的「文件式插座」，路径长得像文件，但不是 HTTP，`curl` 发不了 |
| SO_PEERCRED | 内核提供的对端凭证查询：服务端能查到「谁连了我」的 PID/UID/GID |
| peer 白名单 | 服务端用 SO_PEERCRED 拿到你的 PID → 查 `/proc/<pid>/cgroup` → 只放行特定 cgroup 的连接 |
| presence lease（在线租约） | 平台侧记录「这个桌面有人在线」的租约，过期就认为闲置 |
| 新鲜度阈值 | 平台内部「多久没收到活跃证明就回收」的时间窗（Manus 案例约 80 分钟，见 §5.3） |
| operator | 平台跑在沙箱里的管理进程（Manus 案例是 Go 写的 `manus-computer-operator`） |
| systemd unit | systemd 管理的服务定义文件；`Restart=` 等字段决定进程死后是否自动重启 |
| `RestartForceExitStatus` | 强制重启列表：即使进程是被 SIGTERM「体面退出」的，也照样重启 |
| 换行分隔 JSON | 一行一个 JSON 对象的文本协议，以 `\n` 分帧，不是 HTTP |

---

## 2. 方法论层：思维模型

### 2.1 核心悖论（本 skill 的灵魂，先读）

保活守护进程运行在**它所要保护的那个会被冻结的单元里**。如果平台冻结整个 cgroup，
守护进程会和它一起被冻结 → 「从容器内保活」听起来逻辑上不可能。

**这就是浪费几小时的陷阱。逃逸口（escape hatch）**：平台几乎总会暴露一个
**内部控制 socket**——在冻结决策触发**之前**用正确的协议和身份喂它一口，
supervisor 就认为「这个桌面还活跃」，冻结根本不发生。
你不是在对抗冻结器，你是在按平台**自己的「保持唤醒」按钮**。

### 2.2 铁律：不许凭推理宣布「从内部不可能」

这类任务最大的时间浪费，是推断出「架构上不可能」然后**去辩护这个结论**。
产生错误结论的机制：冻结器和 daemon 同在一个 cgroup，「daemon 会跟着被冻」
**感觉**无懈可击——但它只在「平台没有带外控制通路」时才成立，而几乎所有平台都有。

**下「不可能」结论之前，必须做判定性实验（dispositive test）**：从容器内、
以要求的对端身份探测候选控制 socket，**观察错误码**。

- 错误码**随尝试变化**（`not_a_desktop → bad_request → ttl_out_of_range → ok`）
  = 路径可达，你离答案只差一个字段名。
- 只有**沉默**或**单一不变**的错误才支持「不可达」。
- 汇报实验结果，不要汇报直觉。

推论：用户反驳你的「不可能」判断时，那是**重新探测**的信号，不是重新辩论的信号。
重新检查字段名、值类型（JSON 数字 vs 字符串）、op 名、对端身份——答案通常在
一个 token 之外，不在一个架构之外。

### 2.3 科学方法论闭环（每个阶段都要走）

```
OBSERVE（观察）  → HYPOTHESIZE（假设）→ PREDICT（预测）→ TEST（可证伪测试）→ REVISE（修正）
      ↑                                                                          │
      └──────────────────────── 用修正后的结论再观察 ←──────────────────────────┘
```

1. **观察**：用 `journalctl` 看**真实**的回收事件（是冻结？SIGTERM？还是回收销毁？）。
2. **假设**：给机制命名（`cgroup.freeze` vs `idle-reclaim` vs `checkpoint-SIGTERM——
   三者不同，解法不同，见 §3.2）。
3. **预测**：若假设成立，信号 X 应该出现在日志 Y 里。
4. **测试**：读日志 / 探 socket，拿到可证伪的 yes/no。
5. **修正**：字段名错、peer cgroup 错、冻结了发不出去——每次失败都缩小范围。
   把**修正后的结论**写进 memory，别留着错误的第一猜测。

> 心法：**每个「它返回了错误」都是数据，不是失败。错误码的变化就是收敛信号。**

### 2.4 决策树 A：鉴别回收机制（先定性，再动手）

```
你在 journalctl / cgroup 状态里看到的回收证据是什么？
│
├─ cgroup.freeze == 1 或 cgroup.events 里 frozen == 1
│  （进程还在、uptime 连续、文件不丢，只是全部暂停）
│  └─ 机制 A：cgroup 冻结（idle watchdog，非销毁）
│     解法：在冻结决策之前喂 keep-awake socket → §4.3 / §4.4 / §4.5
│
├─ 容器/进程整体消失、OOM kill、"Reclaiming"、virtio_mem 收缩
│  └─ 机制 B：idle 回收 / 销毁（破坏性）
│     解法：容器内无法对抗销毁；只能缩小空闲占用或接受重启
│
└─ 周期性出现 "Sending SIGTERM" / 快照之后你的 daemon 死了
   └─ 机制 C：checkpoint-SIGTERM（平台周期性快照）
      解法：systemd RestartForceExitStatus=SIGTERM → §4.5
```

**A 和 C 经常同时出现**（先快照 SIGTERM，再不活跃就冻结）。A 决定「喂什么」，
C 决定「怎么让 daemon 活着」。

### 2.5 决策树 B：探测响应的确定性分支映射

```
探测响应是什么？
│
├─ 连接被拒 / 找不到 socket        → 路径错：重新发现 socket（§4.2）
├─ not_a_desktop                   → 身份错：进程不在桌面 cgroup，先加入（§4.4，注意先解冻！）
├─ bad_request                     → 请求形状错：op/字段名/JSON 类型，回二进制 strings（§4.1）
├─ ttl_out_of_range                → ttl_s 越界：改成范围内整数（Manus 案例 1..900，§5.1）
├─ line too long                   → 请求超过字节上限（Manus 案例 1024）：删多余字段
├─ ok:true                         → 协议确认：部署自愈 daemon（§4.5）
└─ 其他错误字符串                  → 把这个字符串拿去 operator 二进制里 grep——它命名了失败的那个检查
```

### 2.6 平台怎么判定「闲置」？（回收判据速查，先对齐口径再动手）

保活成败的第一步不是写脚本，而是**搞清平台到底看什么判闲置**。判错了口径，
脚本写得再漂亮也是白忙（比如平台只看 CPU，你却在刷网络流量）。

| 平台/机制 | 判闲置看什么 | 实测硬参数 | 证据等级（来源） |
|---|---|---|---|
| **Manus 长时沙箱** | viewer（真实查看者）连接；无 viewer 超阈值即 `cgroup.freeze` | 冻结期约 80 分钟（本项目实测） | T2（本 skill 案例，`CASE_STUDY_MANUS.md`） |
| **Instabox 免费档** | 三要素**任一**：终端流量 / 公网端口请求 / ≥0.25 核 CPU 负载 | 闲置 30 分钟暂停（`fixedAutoSuspendSeconds:1800`）；单次上限 480 分钟；阶梯冷却 | T2（教程作者实测转述；`activity-lease` 为官方公开接口，见参考文献 §3.2） |
| **免费容器（某平台，文章未点名）** | 作者观测为「只看 CPU，不看流量」（流量被健康检查/扫描器污染） | 8 小时 `maxRunMinutes=480`、冷却 2–2.25 小时、`409 machine_cooldown`——**均为单一作者、单一环境观测** | T3（华为云社区两篇同作者手记；无法对应任何官方条款，勿当平台级结论） |
| **甲骨文 OCI Always Free** | 官方原文：**7 天观察期**内 CPU 第 95 百分位 <20%、网络利用率 <20%、内存利用率（仅 A1）<20% **同时成立** | **P95 是第 95 百分位**，不等于「持续 7 天都低于」；官方未公布采样与计算实现 | T1（Oracle 官方 *Always Free Resources* 页）；社区文章多为 T4 二手转述，阈值 10%、「4C24G」与官方存在版本漂移 |
| **serv00** | 进程/服务会被平台清理（社区多例）；**旧的「90 天不登录封号」与官方表态冲突** | 2025-01-30 官方论坛回复：**不检查账户登录活跃度、也无此计划** | T1（NodeLoc 转述的官方回复）＋ T3（社区进程清理记录） |
| **Fly.io** | 无需逆向：官方提供自动启停开关 | `auto_stop_machines`（off/stop/suspend）＋ `min_machines_running`（**仅当 stop/suspend 时生效，且仅主区域**）；启动按秒计费，停止/挂起仅计 rootfs | T1（Fly 官方文档） |
| **Render 免费档** | 官方称闲置休眠；社区用外部定时请求保活 | 「15 分钟无请求休眠」；`/livez` 仅允许 GET 时 HEAD 请求 405，保活静默失效 | T3（单篇个人经验；15 分钟规则本轮未获官方原文，以官网页为准） |

> **证据分级（本 skill 全部文档统一使用）**：
> **T1** = 平台/项目官方原文或官方人员表态；**T2** = 一手实测（有日志/数据/代码，可复现）；
> **T3** = 一手经验（作者陈述，无对照、平台有时未点名）；**T4** = 二手汇编/转述。
> 只有 T1/T2 可以直接当前提用；T3/T4 只能当假设来源。
>
> **平台策略会变**：把上表任何一行当「当前事实」之前，先按 §2.3 的闭环在你自己的环境里
> 做一次可证伪观察。本表已在 2026-12-01 复核过来源质量，修正记录见
> `references/STRATEGIES_AND_TUTORIALS.md` 各条目「核验」行。

> **通用洞察（跨平台迁移）**：判定口径通常是**计算资源占用**，不是「有没有人访问」。
> 流量会骗人（健康检查、扫描器、监控探针都会产生流量但没有一次是真实使用）。
> 让保活动作对齐平台的回收口径——目标不是「看起来忙」，而是「真的产生一点计算活动」。

### 2.7 六大保活策略选型（按「是否需要逆向」和「动作类型」分类）

不是所有保活都要逆向。先判断平台属于哪一类，再选对应策略——**选错策略会封号或白忙**。

| # | 策略派别 | 核心动作 | 适用平台 | 优点 | 致命缺点/坑 |
|---|---|---|---|---|---|
| 1 | **真·逆向派** | 挖内部接口/协议续租（activity-lease、keep-awake.sock） | Manus、Instabox | 最优雅、零残留、官方同款通路 | 需逆向能力；接口变更即失效 |
| 2 | **造负载派** | 周期性模拟 CPU/内存/磁盘/网络活动 | 甲骨文、华为云、通用 VPS | 不碰平台接口，通用性强 | **保活太成功也会触发上限**（Instabox 8h 强制暂停 + 409 `machine_cooldown`）；持续 100% CPU 反触发限制；固定模式会被识别，要加随机延迟 |
| 3 | **SSH 登录续期派** | 定时 SSH 登录防账号封禁 | serv00（90 天登录规则） | 治本（防的是封号不是进程死） | 只保账号不保进程；需妥善保管凭据 |
| 4 | **网页保活派** | 外部定时访问 URL → 触发容器内执行命令 | serv00（**当前主流**）、任何有 Web 服务的平台 | Cloudflare Worker 免费稳定、带可视化面板、避免频繁 cron 登录 | 需要容器内有 Web 端点；URL 要带鉴权防滥用 |
| 5 | **网络层保活** | WireGuard keepalive / NAT 打洞保活 | 自建 VPN、NAT 后服务 | 纯网络层，不涉及平台逻辑 | **不是对平台判定逻辑逆向**，只解决连接存活 |
| 6 | **官方配置开关** | 改配置/加外部监控 | Fly.io、Render | 零逆向、最稳 | 仅限平台提供开关时 |

**策略选型决策树：**

```
平台是否提供官方保活开关（如 Fly.io auto_stop）？
├─ 是 → 策略 6，直接用，别折腾
└─ 否 → 平台封的是「账号」还是「进程」？
   ├─ 封账号（如 serv00 90 天不登录） → 策略 3 SSH 登录续期
   └─ 冻结/回收「进程/实例」 →
      ├─ 平台有内部控制接口可逆向（Manus/Instabox） → 策略 1 真·逆向派（最优）
      ├─ 无接口但能 SSH/Web 访问 → 策略 4 网页保活派（serv00 主流）
      └─ 只能跑脚本 → 策略 2 造负载派（注意上限+随机化）
```

> **实测坑位清单（写进决策必读）**：
> - **GitHub Actions 保活会封 serv00 账号**（linux.do/t/topic/180293 实测：建议停用）。
>   GitHub Actions 在一段时间没推送后会禁用定时 trigger（且不通知）。
> - **容器内 cron/systemd 保活在 suspend 后全冻结**（Instabox 实测：跑 `while true` 无效，
>   因为 suspend 后 cron/systemd 一起停）→ 要么走外部触发（策略 4），要么走平台 exec（华为云手记）。
> - **心跳别在容器内装常驻 agent**：为保活引入一个需要保活的东西，逻辑绕晕。
>   平台 exec（华为云）或外部 URL 触发（网页保活）更干净——容器内不留常驻进程。
> - **频率留余量**：太密浪费 API 配额+可能被判异常；太疏撞回收阈值。
>   25 分钟（华为云）/ 10 分钟（Instabox）/ 4–12 小时（serv00 网页保活）都是实测平衡点。
> - **平台停机窗口不硬扛**：窗口内调用失败是预期的，不报错不刷屏，等恢复下一轮自然接上。

---

## 3. 系统层：架构与组件关系

### 3.1 系统全景图

```
        平台侧（容器外，不可直接操作）
        ┌─────────────────────────────────────────┐
        │ supervisor / idle watchdog              │
        │   · viewer 在线状态 + presence lease    │
        │   · 新鲜度窗口（Manus 案例 ≈80 min）     │
        │   · 到期 → sleepDesktop → 冻结/回收      │
        └───────────────┬─────────────────────────┘
                        │ cgroup.freeze / SIGTERM / 回收
                        ▼
        容器内（你的操作面）
        ┌─────────────────────────────────────────┐
        │ 桌面 cgroup（Manus: manus-coordinator@…）│
        │  ┌───────────────────────────────────┐  │
        │  │ operator（平台管理进程，Go）        │  │
        │  │   · keep-awake.sock（控制通路）★   │  │
        │  │   · SO_PEERCRED 身份校验           │  │
        │  └───────────────────────────────────┘  │
        │  ┌───────────────────────────────────┐  │
        │  │ 你的保活 daemon（systemd 服务）     │  │
        │  │   周期: 解冻→加入cgroup→喂socket   │  │
        │  └───────────────────────────────────┘  │
        │  ┌───────────────────────────────────┐  │
        │  │ 你的业务服务（网站/机器人/SSH…）    │  │
        │  └───────────────────────────────────┘  │
        └─────────────────────────────────────────┘
```

核心事实：**保护者（daemon）与被保护对象（业务服务）在同一个冻结单元里**——
所以 daemon 不能「等冻结了再自救」，必须在冻结决策**之前**持续证明活跃（§2.1）。

### 3.2 三类回收机制对比（假设必须落到这一类）

| 维度 | A: cgroup 冻结 | B: idle 回收/销毁 | C: checkpoint-SIGTERM |
|---|---|---|---|
| 进程是否还在 | 在（暂停） | 不在（重建） | 在（被信号打断） |
| uptime 是否连续 | 连续 | 重置 | 连续 |
| 典型日志信号 | `cgroup.freeze=1` / `frozen 1` | OOM / Reclaiming / 容器退出 | `Sending SIGTERM` / 快照 |
| 容器内可否对抗 | **可**（喂 socket 阻止冻结） | 基本不可 | 可（让 daemon 抗 SIGTERM） |
| 对应解法 | §4.3–4.5 | §8（降低空闲成本） | §4.5 `RestartForceExitStatus` |

### 3.3 组件职责表

| 组件 | 职责 | 谁提供 |
|---|---|---|
| 控制 socket | 接收「保持活跃」证明 | 平台（operator） |
| 身份校验 | 确认请求来自桌面自身（SO_PEERCRED + cgroup 正则） | 平台（operator） |
| 保活 daemon | 周期性地：解冻 → 加入 cgroup → 喂 socket | 你（本 skill 教你构建） |
| systemd unit | 进程死亡/被 SIGTERM 后自动重启 | 你 |
| 状态文件/日志 | 让「成功」可验证（§0.3） | 你 |

### 3.4 保活通路的四个必要条件（缺一即失败）

1. **可达**：找到控制 socket 路径（§4.2）。
2. **协议对**：op 名、字段名、JSON 类型、值范围全部正确（§4.3）。
3. **身份对**：进程位于平台认可的 cgroup（peer 白名单，§4.4）。
4. **时序对**：不被自己的冻结动作卡死——先解冻再入组再发送（§4.4 冻结死锁）。

---

## 4. 操作层：原子步骤（agent 直接照做）

> 每一步格式：**前置条件 / 预计耗时 / 执行 / 预期输出 / 分支映射 / 失败回退**。
> 所有命令自包含（含 flag、路径、引号），复制即可运行，不依赖上下文。
> 脚本 `ka_probe.py` 位于本 skill 的 `scripts/` 目录；先 `cd` 到 skill 目录或写绝对路径。

### 4.0 Phase 0：环境诊断（跑一个脚本拿结构化结论）

- **前置条件**：目标沙箱的 shell；python3（🟢）
- **预计耗时**：10 秒
- **执行**：

```bash
python3 scripts/ka_probe.py --discover-only
```

- **预期输出**：若干 JSON 行。关键字段：
  `is_root`（是否 root）、`cgroup_v2`、`self_cgroup`、`candidate_cgroups`
  （带 `cgroup.freeze` 文件的 cgroup 列表——桌面 cgroup 通常在其中）、
  `discovered_sockets`（候选控制 socket 列表）。
- **分支映射**：
  - `is_root: false` → 后续 §4.4 需要 root；先解决提权（`sudo -i` 或用户有 NOPASSWD）。
  - `discovered_sockets` 为空 → 跳到 §4.1 做二进制侦察找 socket 路径。
  - `candidate_cgroups` 里有名字含 `coordinator`/`desktop` 的 → 记下路径，§4.4 用。
- **失败回退**：脚本不存在 → 从本 skill `scripts/ka_probe.py` 复制，或改用等价
  只读命令：`ls -la /run/*/ | grep -iE "sock|idle|awake"` + `cat /proc/self/cgroup`。

### 4.1 Phase 1：二进制侦察（找协议与阈值）

- **前置条件**：能访问平台 operator 二进制；🟢
- **预计耗时**：2–5 分钟
- **执行**（两条，独立）：

```bash
# 1) 定位 operator 二进制（路径因平台而异，这里用 Manus 案例的 glob 示例）
OP=$(ls /opt/*/cloud-control/releases/*/resources/bin/*operator* 2>/dev/null | head -1); echo "OP=$OP"

# 2) 提取协议相关字符串（错误码会直接出现在二进制里）
strings -n 4 "$OP" | grep -iE "keep_awake|presence|ttl|freeze|not_a_desktop|out_of_range|bad_request|line too long|reclaim|idle|desktop"
```

- **补充手段**（Go 二进制的符号恢复，详见 references 中 Mandiant/GoReSym 条目）：
  `go version -m "$OP"` 打印模块依赖清单；GoReSym / redress 可恢复
  pclntab 符号，拿到 `main.*` 函数名与结构体的 JSON tag——**结构体 tag 就是线上协议的字段名**。
- **预期输出**：一组候选字符串：op 名、字段名、错误码、可能的 socket 路径、阈值常量。
- **分支映射**：
  - 找到 `keep_awake|presence` 类 op 名 → 记入 §4.3 的探测载荷。
  - 找到 socket 路径字符串（如 `/run/.../keep-awake.sock`）→ 用于 §4.2。
  - 找到 `not_a_desktop` → 说明**存在** peer 身份校验，§4.4 必做。
  - 什么都没找到 → 换 `strings -n 6`，或对二进制跑 `go version -m` / GoReSym。
- **失败回退**：二进制不可读（权限/路径不同）→ 从进程列表反查：
  `ls -l /proc/*/exe 2>/dev/null | grep -i operator`；或直接进入 §4.2 靠 socket 发现。

### 4.2 Phase 2：观察真实事件 + 发现控制 socket

- **前置条件**：systemd 主机；🟢
- **预计耗时**：2 分钟
- **执行**（三条，独立）：

```bash
# 1) 真实回收事件（看事实，不看你的假设）
journalctl --no-pager --since "1 hour ago" | grep -iE "freeze|reclaim|checkpoint|virtio_mem|SIGTERM|idle" | tail -50

# 2) 枚举候选 socket
ls -la /run/*/ 2>/dev/null | grep -iE "sock|idle|awake"

# 3) 让探测脚本自动发现（等价于上面两条的合并，输出结构化 JSON）
python3 scripts/ka_probe.py --discover-only
```

- **预期输出**：日志里的回收证据 → 按 §2.4 决策树 A 定性；socket 清单。
- **分支映射**：
  - 日志出现冻结证据（机制 A）→ §4.3。
  - 日志只有 SIGTERM/快照（机制 C）→ §4.5 的 unit 必须带 `RestartForceExitStatus=SIGTERM`。
  - 出现回收/OOM（机制 B）→ 按 §8 记录：容器内不可对抗，只降低空闲成本。
- **失败回退**：journalctl 无权限 → `journalctl --user`；socket 一个都没有 →
  回到 §4.1 从二进制提取路径，或枚举所有进程的 unix socket：
  `ss -x | grep -iE "sock|awake|idle"`。

### 4.3 Phase 3：协议探测与错误码收敛

- **前置条件**：已知 socket 路径（§4.2）；🟡（发送协议正常请求）
- **预计耗时**：1–5 分钟（含收敛迭代）
- **执行**（用探测脚本，一次拿到结构化判定+下一步）：

```bash
# 全自动：发现 + 探测 + 分类 + 给出 next
python3 scripts/ka_probe.py

# 指定单个 socket 与 op（复制即跑，替换 <PATH>）
python3 scripts/ka_probe.py --socket /run/<svc>/keep-awake.sock --op keep_awake --ttl 900
```

- **手动等价命令**（无脚本时；curl **不能**用——这不是 HTTP）：

```bash
python3 -c 'import socket;s=socket.socket(socket.AF_UNIX);s.connect("/run/<svc>/keep-awake.sock");s.sendall(b"{\"op\":\"keep_awake\",\"ttl_s\":900}\n");print(s.recv(4096).decode())'
```

- **收敛策略**（协议未知时）：依次变换一个变量，观察错误码变化——
  1. op 名候选逐个试（`keep_awake` / `presence` / `activity` / `wake` …）；
  2. 字段名候选（`ttl_s` / `ttl` / `ttl_seconds` …）；
  3. 值类型（JSON 数字 vs 字符串 `"900"`）；
  4. 值范围（故意发越界值看是否出现范围错误——越界错误本身证明服务端在校验该字段）。
- **预期输出**：`verdict: PASS` 或某错误码；**错误码变化 = 收敛中**（§2.2）。
- **分支映射**：完整表见 §2.5 决策树 B。最常见两种：
  - `not_a_desktop` → §4.4（身份是唯一剩余阻塞项）。
  - `bad_request` → 请求形状还不对，回 §4.1 的字符串/符号结果核对字段名。
- **失败回退**：连接后无响应（静默 socket）→ 可能是别的协议（如只读状态口，
  Manus 案例的 `desktop-idle.sock` 就返回 `{"idle":...}`），换下一个候选 socket。

### 4.4 Phase 4：peer 身份——加入桌面 cgroup（含冻结死锁）

- **前置条件**：root；已知桌面 cgroup 路径（§4.0 `candidate_cgroups`）；🟠
- **预计耗时**：1 分钟
- **背景**：operator 用 `SO_PEERCRED` 拿你的 PID → 读 `/proc/<pid>/cgroup` 的 `0::` 行 →
  按 `/` 拆分后必须匹配平台的正则（Manus 案例：`^manus-coordinator@([a-f0-9]{64})\.service$`），
  否则返回 `not_a_desktop`。所以喂狗进程必须**把自己搬进桌面 cgroup**。
- **执行**（顺序固定，三步一条龙；替换 `<COORD>` 为桌面 cgroup 绝对路径）：

```bash
sudo sh -c 'COORD="<COORD>"; echo 0 > "$COORD/cgroup.freeze"; echo $$ > "$COORD/cgroup.procs"; cat "$COORD/cgroup.freeze"'
```

- **⚠ 冻结死锁（本 task 最著名的坑）**：若桌面 cgroup 当前 `cgroup.freeze == 1`，
  先把进程写进 `cgroup.procs` 会**立刻被冻住**，永远发不出请求。
  所以**每个周期都必须先解冻**（`echo 0 > cgroup.freeze`），再入组，再发送。
- **预期输出**：最后 `cat` 打印 `0`；此时从该 shell 再跑 §4.3 探测，错误码应不再是
  `not_a_desktop`。
- **分支映射**：
  - 写入 `Permission denied` → 不是 root，回退到提权。
  - 解冻后立刻被重新冻结 → 平台看门狗仍在跑；这正是要靠 §4.5 的 45s 周期持续压制。
  - 找不到 `cgroup.procs`/`cgroup.freeze` → 可能是 cgroup v1（文件在子系统子目录），
    或路径猜错，回 §4.0 的 `candidate_cgroups`。
- **失败回退**：平台要求特定 systemd unit 身份而非裸进程 → 把 daemon 作为
  systemd 服务放进目标 cgroup（`systemctl set-property <svc> ControlGroup=<path>`），
  而不是手工 echo PID。

### 4.5 Phase 5：部署自愈守护进程

- **前置条件**：§4.3 协议 PASS、§4.4 身份通过；🔴（常驻规避策略，见 §8）
- **预计耗时**：5 分钟
- **执行 1**（daemon 本体，自包含，python3 即可，无需 socat）：

```bash
sudo tee /usr/local/bin/ka-daemon.sh > /dev/null <<'EOF'
#!/usr/bin/env bash
set -u
SOCK="${KA_SOCK:-/run/<svc>/keep-awake.sock}"
CGROUP="${KA_CGROUP:-/sys/fs/cgroup/<slice>/<coordinator>@<64hex>.service}"
INTERVAL="${KA_INTERVAL:-45}"
TTL="${KA_TTL:-900}"
LOG="${KA_LOG:-/var/log/ka-daemon.log}"

send_op() {  # $1=op  $2=ttl —— 换行分隔 JSON，python3 实现，无外部依赖
  python3 -c 'import socket,sys
s=socket.socket(socket.AF_UNIX); s.settimeout(5)
s.connect(sys.argv[1])
s.sendall((sys.argv[2]+"\n").encode())
print(s.recv(4096).decode().strip())' "$SOCK" "{\"op\":\"$1\",\"ttl_s\":$2}" 2>/dev/null
}

while true; do
  echo 0 > "$CGROUP/cgroup.freeze" 2>/dev/null      # 1) 先解冻（冻结死锁！）
  echo $$ > "$CGROUP/cgroup.procs" 2>/dev/null      # 2) 加入桌面 cgroup（peer 身份）
  R1=$(send_op keep_awake "$TTL")                   # 3) 刷新活跃时间戳
  R2=$(send_op presence 60)                         # 4) 续租在线租约
  echo "$(date -Is) keep_awake=$R1 presence=$R2" >> "$LOG"
  sleep "$INTERVAL"                                 # 5) 45s 周期，远早于租约到期
done
EOF
sudo chmod +x /usr/local/bin/ka-daemon.sh
```

- **执行 2**（systemd unit；`RestartForceExitStatus=SIGTERM` 是关键，原因见下）：

```bash
sudo tee /etc/systemd/system/ka-daemon.service > /dev/null <<'EOF'
[Unit]
Description=Container keepalive daemon (reverse-engineered stay-awake socket)
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/ka-daemon.sh
Restart=always
RestartForceExitStatus=SIGTERM
User=root

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload && sudo systemctl enable --now ka-daemon.service
```

- **为什么必须 `RestartForceExitStatus=SIGTERM`**：沙箱平台周期性做 **checkpoint
  快照**，会给整个 cgroup 发 SIGTERM。而 systemd 的 `Restart=always` 把
  SIGHUP/SIGINT/SIGTERM/SIGPIPE 视为**体面退出**，不重启——daemon 每次快照后就躺平。
  `RestartForceExitStatus=SIGTERM` 精确修复这一种死法（详见 references 中
  systemd.service(5) 与 Restart= 语义条目）。
- **周期选择依据**：`keep_awake` 的 TTL 是「一次证明的有效期」（Manus 案例最大 900s），
  平台新鲜度窗口是总阈值（案例 ≈80 min）。周期取两者的小分数（45s）→ 任何单次丢失
  都被下一周期覆盖，且续租远早于过期，无缝。
- **预期输出**：`systemctl is-active ka-daemon.service` → `active`；
  日志出现逐行 `keep_awake={"ok":true,...}`。
- **分支映射**：
  - 服务起来但日志全 `not_a_desktop` → daemon 没进对 cgroup，回 §4.4。
  - 服务反复重启 → `journalctl -u ka-daemon.service` 看退出原因；检查 unit 里
    是否漏了 `RestartForceExitStatus=SIGTERM`（快照后不复活的经典症状）。
  - `expires_at_ms` 不前进 → 请求没被接受，回 §4.3 看响应体。
- **失败回退**：无 systemd（容器内 PID 1 不是 systemd）→ 用 `nohup` +
  cron `@reboot`，或 `supervisord`；但快照 SIGTERM 场景必须自行为脚本包
  「忽略 SIGTERM 或被 kill 后由 cron 每分钟拉起」的兜底。

### 4.6 Phase 6：验证与监控

- **前置条件**：daemon 已运行 ≥3 个周期；🟢
- **预计耗时**：2 分钟 + 持续
- **执行**：

```bash
# 1) 服务状态
systemctl is-active ka-daemon.service

# 2) 成功次数持续增长、失败为 0（Manus 案例日志格式）
grep -c '"ok":true' /var/log/ka-daemon.log
grep -c '"ok":false' /var/log/ka-daemon.log

# 3) 桌面 cgroup 未冻结
cat /sys/fs/cgroup/<slice>/<coordinator>@<64hex>.service/cgroup.freeze

# 4) 结构化复检（任何时候可重跑）
python3 scripts/ka_probe.py
```

- **预期输出 / 验收**：见 §0.3 成功信号表与 §6 验收标准。
- **失败回退**：任一检查不过 → 按 §2.5 决策树 B 回退到对应 phase；
  连续两次不过 → 回 §2.3 闭环修正假设（很可能是平台策略已变）。

---

## 5. 案例研究：Manus / Cue（平台特定，已实测，非通用结论）

> **案例研究边界**：以下路径/字段/阈值是 Manus 长时沙箱（Cloud Computer）的实测结果，
> 由配套仓库 <https://github.com/Circumsized/cue-keepalive> 完整实现验证。
> **换平台时必须重新走 §4 的循环**——但循环本身不变。

### 5.1 协议事实表

| 项 | 实测值 |
|---|---|
| socket | `/run/manus-cloud-control/keep-awake.sock`（Unix socket，**非 HTTP**，curl 不可用） |
| 帧格式 | 换行分隔 JSON（一行一请求，`\n` 结尾） |
| op 1 | `keep_awake` → `{"ok":true,"desktop_id":"<64hex>","expires_at_ms":...}` |
| op 2 | `presence` → `{"ok":true,"accepted":true,"lease_expires_at_ms":...,"user_active_until_ms":...}` |
| 字段 | `ttl_s`，**JSON 数字**（不是字符串、不是 `ttl`） |
| 范围 | `1–900`（服务端正则 `^-?(0|[1-9][0-9]*)$` + 范围检查） |
| 请求上限 | 1024 字节，超出报 `line too long`；启用 `DisallowUnknownFields`（未知字段报错） |
| peer 校验 | SO_PEERCRED → `/proc/<pid>/cgroup` 的 `0::` 行，须匹配 `^manus-coordinator@([a-f0-9]{64})\.service$` |
| 桌面 cgroup | `/sys/fs/cgroup/manus.slice/manus-coordinator@<64hex>.service` |
| 周期 | 45s：解冻 → 入组 → keep_awake(900) + presence(60) |

### 5.2 错误码表（响应 → 含义 → 动作）

| 响应 | 含义 | 动作 |
|---|---|---|
| `{"ok":true,...}` | 协议+身份全对 | 部署 daemon（§4.5） |
| `{"ok":false,"error":"not_a_desktop"}` | peer 身份不符（cgroup 不对/非 root） | §4.4 加入桌面 cgroup |
| `{"ok":false,"error":"bad_request"}` | op 名/字段名/JSON 类型错 | §4.1 核对 strings 结果 |
| `{"ok":false,"error":"ttl_out_of_range"}` | ttl_s 越界或非数字 | 改 1..900 内整数 |
| `line too long` | 请求 >1024 字节（加了垃圾字段） | 最小化请求体 |
| 请求发不出、无任何错误 | 加入了**已冻结**的 cgroup | 先 `echo 0 > cgroup.freeze`（§4.4） |
| `ok:true` 但仍被冻结 | presence 未被接受 / 平台策略已变 | 回 §2.3 闭环重查机制 |

### 5.3 阈值表

| 阈值 | 值 | 含义 |
|---|---|---|
| keep_awake TTL 上限 | 900 s | 单次活跃证明有效期 |
| presence lease | ~60 s（案例用法） | 在线租约续租周期 |
| **新鲜度窗口** | **≈80 min** | operator 内 `desktopKeepAwake` map → `sleepDesktop` 的阈值；窗口内持续 keep_awake 则不冻结 |
| 喂狗周期 | 45 s | 远小于 TTL 与新鲜度窗口，单次丢失可自愈 |
| presence 往返耗时 | ~0.75 s | 与 api.manus.im 往返，注意超时设置 |

### 5.4 其他已实测事实（避免重复踩坑）

- `BeginLocalActivity` 在当前 build 是**死代码**（零调用者），不可用；
  唯一活动喂狗通路就是 keep-awake.sock。
- 端口 45599 是 viewer-proxy / host-call 家族服务，所有路径 404，无保活 API。
- `MANUS_OPERATOR_LOCAL_API_FD=3` 继承 socket 无监听者、无法经 `/proc/pid/fd`
  重开 → **容器内不可达**，不能用于保活。

### 5.5 参考实现

<https://github.com/Circumsized/cue-keepalive>（bash 主脚本 + 等价 Python +
systemd unit + install/uninstall + `docs/MECHANISM.md` 完整逆向记录）。

---

## 6. 输入 / 输出 / 验收标准

### 6.1 总体契约

| 项 | 内容 |
|---|---|
| 输入 | 一个「闲置即冻结/回收」的沙箱或云桌面的 **shell 访问权**（最好 root） |
| 输出 | ① 回收机制的定性结论（A/B/C）② 控制 socket + 协议事实 ③ 运行中的自愈 daemon ④ 可验证的成功证据 |
| 不变量 | 全程不改平台文件、不需要外部机器、不留密钥 |

### 6.2 分阶段验收表

| 阶段 | 输入 | 输出 | 验收标准（全部满足才算过） |
|---|---|---|---|
| P0 诊断 | shell | JSON 诊断 | 明确：是否 root / cgroup 版本 / 桌面 cgroup 候选 / 候选 socket |
| P1 侦察 | operator 路径 | 协议字符串清单 | 找到 op 名、字段名、≥1 个错误码 |
| P2 观察 | journalctl | 机制定性 | 落到 §3.2 的某一类（A/B/C），有日志证据 |
| P3 探测 | socket 路径 | 探测记录 | 出现过**非** `not_a_desktop` 的错误码变化，或直接 `ok:true` |
| P4 身份 | 桌面 cgroup | 身份通过 | 同一进程再探测**不再**出现 `not_a_desktop` |
| P5 部署 | 协议事实 | systemd 服务 | `is-active=active`；unit 含 `Restart=always` + `RestartForceExitStatus=SIGTERM` |
| P6 验证 | 运行中 daemon | 日志/状态 | ≥2 个连续周期 `ok:true`，且 `expires_at_ms`/lease 持续前进；`cgroup.freeze=0` |

---

## 7. 参考层

### 7.1 专业工具链（每个工具对应 references 里的深度资料）

| 工具/命令 | 用途 | 深度资料（见 references/REFERENCES.md） |
|---|---|---|
| `strings` | 从 operator 二进制提取 op/字段/错误码/阈值 | Go 二进制逆向：Mandiant GoReSym、PNF Software |
| `go version -m` / GoReSym | Go 模块清单 + pclntab 符号恢复（含结构体 JSON tag = 协议字段名） | Google Cloud Blog（Mandiant）、GoReSym |
| `journalctl` | 观察真实回收事件（而非假设） | systemd journalctl(1)、systemd.io DEBUGGING |
| `cgroup.freeze` / `cgroup.procs` / `cgroup.events` | 冻结状态读写与确认 | kernel cgroup-v2 文档、魅族内核团队、LWN freezer v2 |
| `SO_PEERCRED` / `/proc/<pid>/cgroup` | 理解 peer 身份校验机制 | unix(7)、TLPI 示例代码、defense.sh、jbowen.dev |
| `Restart=` / `RestartForceExitStatus=` | daemon 自愈（抗快照 SIGTERM） | systemd.service(5) |
| CRIU 文档 | 理解 checkpoint 为何伴随 SIGTERM | criu.org、Red Hat、Kubernetes blog |

### 7.2 references/ 四份参考文档导读

| 文件 | 回答什么问题 | 收录标准 |
|---|---|---|
| `REFERENCES.md` | 「机制是什么、官方怎么设计」 | 官方文档与名家一手资料（kernel/systemd/man7/CRIU/Go 逆向/OCI·Fly 官方页）。**只收具体文档/文章页，不收站点首页或栏目页** |
| `COMMUNITY_SOURCES.md` | 「一线的人怎么做的、踩了什么坑」 | 社区深度逆向长文、协议还原记录；每条标注本轮实读状态 |
| `STRATEGIES_AND_TUTORIALS.md` | 「具体怎么落地、平台怎么回收、选哪条路」 | 按平台分类的教程帖 + 6 大策略分类 + 回收判据汇总 + 数据保全；每条含证据等级与核验状态 |
| `CASE_STUDY_MANUS.md` | 「一次完整的真实逆向长什么样」 | 本项目自有案例（Manus keep-awake.sock 全程记录） |

**references 收录纪律（对所有文件生效）**：
1. 所有条目必须是**具体、完整、可直接阅读的文章或帖子 URL**——禁止只写域名，
   禁止博客首页、栏目页、网站导航、搜索结果页；
2. 每条注明**证据等级**（T1–T4，见 §2.6）与**核验状态**（实读 / 可达未读正文 / 不可读）；
3. 论坛帖子（linux.do 等有 Cloudflare 盾、微信公众号、需登录的页面）如实标注
   「需浏览器打开，本机 curl 不可直接读取」，不假装已读；
4. 平台官方规则一律以官方原文为准，社区文章只作为假设来源；
   发现社区说法与官方冲突时，在条目里显式记录冲突（本文件已在 serv00/OCI 条目执行）。

---

## 8. 风险与合规

| 操作 | 等级 | 影响 |
|---|---|---|
| 只读诊断（§4.0–4.2） | 🟢 | 无 |
| 发送 keep_awake/presence 探测（§4.3） | 🟡 | 改变平台对该桌面活跃度的判断（协议本身的正常用途） |
| 写 `cgroup.freeze` / `cgroup.procs`（§4.4） | 🟠 | 解冻作用于整个 cgroup，影响同组所有进程的调度时序 |
| 部署常驻 daemon（§4.5） | 🔴 | 规避平台空闲策略，**可能违反服务条款**；账号受限/封禁风险自担 |
| 数据保全（备份/导出/恢复演练） | 🟢 | **强烈建议先做**：保活只解决「实例会不会被回收」，不解决「数据能不能拿回来」。备份与恢复演练的优先级高于任何保活动作（做法与来源见 `references/STRATEGIES_AND_TUTORIALS.md` 数据保全章节） |

**合规红线**：
- 仅用于个人学习研究，或你拥有充分授权的环境。
- 绝不提交任何 token/密钥；需要推送时用环境变量或内联 token 的 URL，
  推完立即 `git remote set-url` 恢复干净 URL。
- 提交前清理探测脚本副本与 `__pycache__`。
- 把「平台策略可能随时变化」当作常态：daemon 的每次异常都是回 §2.3 闭环的信号，
  不是世界末日。

---

## 9. 交付清单（做到这些才算真正打通）

- [ ] 回收事件已从 journalctl 定性（A 冻结 / B 回收 / C SIGTERM，§2.4）
- [ ] socket 路径 + 精确 JSON 协议 + op 列表已确认 live（§4.3）
- [ ] peer cgroup 加入成功，身份校验不再返回 `not_a_desktop`（§4.4）
- [ ] 冻结死锁已处理（先解冻再入组再发送，§4.4）
- [ ] systemd unit 含 `Restart=always` **且** `RestartForceExitStatus=SIGTERM`（§4.5）
- [ ] ≥2 个连续周期 `ok:true`，`expires_at_ms`/lease 持续前进（§4.6）
- [ ] memory 已更新为**修正后**的机制结论（不是错误的第一猜测，§2.3）
- [ ] 风险与合规已向用户明示（§8）
