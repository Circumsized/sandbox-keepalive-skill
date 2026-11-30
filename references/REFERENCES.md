# 专业技术参考文档（REFERENCES）

> **收录标准**：真实存在、有深度、与「沙箱回收逆向 + 容器内保活」技术栈直接相关。
> 每条含：标题 / 作者·来源 / 地区 / URL / 一句话核心要点 / 对保活任务的用处。
>
> **分地区**：A 美国与国际（官方文档与名家）· B 中国 · C 俄罗斯 · D 知名专业人士
> （X/Twitter / 开源社区有知名度者的博客）。
>
> **检索时间**：2026-11-30，全部 URL 经 web 检索验证存在。如链接失效，用「标题 +
> 站点名」站内搜索找回。**未收录任何编造链接**；确实没找到高质量来源的方向，
> 见文末「检索覆盖度说明」。

---

## A. 美国 / 国际：官方文档与名家

### A1. cgroup v2 与冻结机制

**A1.1 Control Group v2 — The Linux Kernel documentation**
- 作者/来源：Tejun Heo（cgroup 子系统维护者）· kernel.org 官方文档
- 地区：美国/国际（内核官方）
- URL：<https://docs.kernel.org/admin-guide/cgroup-v2.html>
- 核心要点：cgroup v2 权威规范。`cgroup.freeze` 写 `1` 冻结该 cgroup **及所有子孙**；
  进程被移入已冻结 cgroup 会**立即停止**；冻结完成以 `cgroup.events` 的 `frozen=1`
  为准（写入只是请求，不是完成证明）。
- 对保活的用处：冻结死锁（SKILL.md §4.4「先解冻再入组再发送」）的内核级依据；
  判断平台是否用 cgroup v2 冻结的一手依据。

**A1.2 Cgroup Freezer（cgroup v1）— The Linux Kernel documentation**
- 作者/来源：kernel.org 官方文档
- 地区：美国/国际（内核官方）
- URL：<https://docs.kernel.org/admin-guide/cgroup-v1/freezer-subsystem.html>
- 核心要点：v1 `freezer.state` 的 THAWED/FREEZING/FROZEN 三态与 self/parent 状态组合；
  文档明确建议迁移到 v2 freezer。
- 对保活的用处：面对老平台（v1）时冻结接口的对照；三态机帮助读懂日志里的中间态。

**A1.3 freezer for cgroup v2 [LWN.net]**
- 作者/来源：Roman Gushchin（Meta 内核工程师）· LWN
- 地区：美国
- URL：<https://lwn.net/Articles/775462/>
- 核心要点：v2 freezer 补丁集的设计与实现细节——与 SIGSTOP/ptrace 任务的交互、
  与系统 freezer 的协同、6 个新 kselftests。
- 对保活的用处：理解「哪些任务冻不住/冻结为何可能不完整」的边界条件。

**A1.4 New Control Group Interfaces**
- 作者/来源：Lennart Poettering（systemd 作者）· systemd.io
- 地区：美国/国际
- URL：<https://systemd.io/CONTROL_GROUP_INTERFACE/>
- 核心要点：cgroup v2 的**单一写者**原则——root cgroup 只有 PID 1 可写；
  服务要管自己的子树必须 `Delegate=yes`。
- 对保活的用处：解释为什么不能随便 `mkdir` cgroup；daemon 进驻桌面 cgroup 的
  正确姿势（systemctl set-property vs 裸 echo）。

**A1.5 How to Behave Nicely in the cgroup Trees**
- 作者/来源：Lennart Poettering · 0pointer.net（其个人博客）
- 地区：美国/国际
- URL：<https://0pointer.net/blog/projects/pax-cgroups.html>
- 核心要点：用户态程序操作 cgroup 树的行为准则清单（避免多组件互相踩踏）。
- 对保活的用处：让自研 daemon 与平台/系统的 cgroup 管理相安无事。

**A1.6 Lennart Poettering: cgroupv1 support removed in systemd v258（Mastodon）**
- 作者/来源：Lennart Poettering（@pid_eins@mastodon.social）
- 地区：美国/国际（X/Twitter 社群同等级社交平台）
- URL：<https://mastodon.social/@pid_eins/115088154755010165>
- 核心要点：systemd v258 起彻底移除 cgroup v1 支持，「cgroupv1 land 的该升级了」。
- 对保活的用处：判断目标平台 cgroup 版本演进方向的现实依据（新平台几乎必是 v2）。

### A2. systemd 服务自愈（Restart 策略）

**A2.1 systemd.service(5) — freedesktop.org 官方 man page**
- 作者/来源：systemd 项目 · freedesktop.org
- 地区：美国/国际（官方文档）
- URL：<https://www.freedesktop.org/software/systemd/man/256/systemd.service.html>
- 核心要点：`Restart=` 七种取值的精确语义——SIGHUP/SIGINT/SIGTERM/SIGPIPE 算
  **干净退出**；`RestartForceExitStatus=` 无论 `Restart=` 如何都强制重启；
  `RestartPreventExitStatus=` 反向排除。
- 对保活的用处：SKILL.md §4.5 `RestartForceExitStatus=SIGTERM` 的权威依据——
  平台 checkpoint 快照给整个 cgroup 发 SIGTERM，`Restart=always` 不视为失败，
  只有 Force 列表能救。

**A2.2 Diagnosing Boot Problems / systemd.io DEBUGGING**
- 作者/来源：systemd 项目 · systemd.io
- 地区：美国/国际（官方文档）
- URL：<https://systemd.io/DEBUGGING/>
- 核心要点：systemd 官方调试方法论：`systemctl status` 看退出码、`journalctl -u`
  看服务日志、`systemd-analyze dump`。
- 对保活的用处：daemon 起不来/反复重启时的标准排查路径。

**A2.3 journalctl(1) — freedesktop.org 官方 man page**
- 作者/来源：systemd 项目 · freedesktop.org
- 地区：美国/国际（官方文档）
- URL：<https://freedesktop.org/software/systemd/man/latest/journalctl.html>
- 核心要点：结构化日志过滤（`--since`/`--unit`/`--grep`/`-b` 等）。
- 对保活的用处：SKILL.md §4.2「观察真实回收事件而非你的假设」的工具手册。

### A3. Unix socket 与 SO_PEERCRED 进程身份认证

**A3.1 unix(7) — Linux manual page**
- 作者/来源：Michael Kerrisk（《The Linux Programming Interface》作者）· man7.org
- 地区：美国/国际
- URL：<https://man7.org/linux/man-pages/man7/unix.7.html>
- 核心要点：`SO_PEERCRED` 返回的是 **connect() 时刻**的凭证（pid/uid/gid）；
  仅适用于已连接的 AF_UNIX 流 socket；配套 `SO_PASSCRED`/`SCM_CREDENTIALS`。
- 对保活的用处：peer 白名单机制（operator 如何确认「你是桌面自身」）的权威语义。

**A3.2 socket(7) — Linux manual page**
- 作者/来源：Michael Kerrisk · man7.org
- 地区：美国/国际
- URL：<https://man7.org/linux/man-pages/man7/socket.7.html>
- 核心要点：`SO_PEERCRED`/`SCM_CREDENTIALS`/`SO_PEERSEC` 的 socket 层概览。
- 对保活的用处：与 A3.1 对照阅读，快速定位选项归属。

**A3.3 sockets/scm_cred_recv.c — TLPI 示例代码**
- 作者/来源：Michael Kerrisk · man7.org（TLPI 随书源码）
- 地区：美国/国际
- URL：<https://man7.org/code/sockets/scm_cred_recv.c.html>
- 核心要点：可直接编译运行的 C 示例：`getsockopt(SO_PEERCRED)` + `SCM_CREDENTIALS`
  接收对端凭证。
- 对保活的用处：要写自己的凭证验证/探测程序时，直接抄这个骨架。

**A3.4 Authorization on Linux local IPC using SO_PEERCRED**
- 作者/来源：Shahriyar Jalayeri · defense.sh（安全研究博客）
- 地区：美国/国际（安全研究社区）
- URL：<https://defense.sh/unix/2022/05/21/local-ipc-auth.html>
- 核心要点：带内核源码摘录的本地 IPC 授权实践；解释为什么读
  `/proc/<pid>/status` 有 **PID race** 而 `SO_PEERCRED` 没有；dbus/SOME/IP/Thrift 的用法。
- 对保活的用处：理解「平台为什么用 SO_PEERCRED + /proc/<pid>/cgroup 两级校验」，
  以及为什么冒充 PID 不可行。

**A3.5 Using SO_PEERCRED in Go**
- 作者/来源：jbowen.dev（个人技术博客）
- 地区：美国
- URL：<https://blog.jbowen.dev/2019/09/using-so_peercred-in-go>
- 核心要点：Go 里用 SO_PEERCRED 做本地守护进程认证的完整例子；
  指出连 root 都能被挡在 socket 外（文件权限做不到的事）。
- 对保活的用处：Manus operator 是 **Go 写的**——这是它做 peer 校验写法的最佳对照。

### A4. 容器 checkpoint / restore（CRIU）

**A4.1 CRIU — Main Page（官方 wiki）**
- 作者/来源：CRIU 项目（Virtuozzo 发起，社区维护）
- 地区：国际（俄裔团队发起，国际托管）
- URL：<https://criu.org>
- 核心要点：CRIU 可以**冻结**运行中的容器/应用并把状态存盘，之后原样恢复；
  用于实时迁移、快照、远程调试。
- 对保活的用处：「checkpoint」到底是什么、为什么平台快照常伴随冻结/SIGTERM 现象。

**A4.2 CRIU — Usage scenarios**
- 作者/来源：CRIU 项目
- 地区：国际
- URL：<https://criu.org/Usage_scenarios>
- 核心要点：容器实时迁移、快照回滚、增量镜像等官方场景清单。
- 对保活的用处：平台周期性做快照的动机与行为模式参照。

**A4.3 From Checkpoint/Restore to Container Migration**
- 作者/来源：Red Hat Blog（redhat.com）
- 地区：美国
- URL：<https://redhat.com/en/blog/checkpointrestore-container-migration>
- 核心要点：CRIU 工作原理长文——ptrace seize、注入 parasite code 从进程地址空间
  内 dump 内存、恢复时保持同一 PID、库版本必须完全一致。
- 对保活的用处：深入理解 checkpoint 机制，判断平台快照会不会动你的 daemon。

**A4.4 CRIU - Checkpoint/Restore in user space — Red Hat Knowledgebase**
- 作者/来源：Red Hat
- 地区：美国
- URL：<https://access.redhat.com/articles/2455211>
- 核心要点：企业视角的 CRIU 使用：`criu dump`/`criu restore`、镜像文件内容
  （内存页、fd、IPC）。
- 对保活的用处：CRIU 命令行与镜像结构的快速参考。

**A4.5 Forensic container checkpointing in Kubernetes**
- 作者/来源：Kubernetes 官方博客
- 地区：美国
- URL：<https://kubernetes.io/blog/2022/12/05/forensic-container-checkpointing-alpha>
- 核心要点：基于 CRIU 的容器 checkpoint 如何经 kubelet → CRI-O → runc → criu
  链路触发；容器无感知。
- 对保活的用处：平台侧「快照整个容器」的标准实现链路，对照 §3.2 机制 C。

### A5. Go 二进制逆向（operator 是 Go 写的）

**A5.1 Ready, Set, Go — Golang Internals and Symbol Recovery**
- 作者/来源：Mandiant（Google Cloud 威胁情报团队）
- 地区：美国
- URL：<https://cloud.google.com/blog/topics/threat-intelligence/golang-internals-symbol-recovery/>
- 核心要点：pclntab（.gopclntab）保存函数名/起止地址/文件名；typelinks 保存类型
  信息——**结构体的 JSON tag 可直接恢复，等于拿到线上协议字段名**。
- 对保活的用处：SKILL.md §4.1 二进制侦察的核心方法：不猜字段名，从类型信息里恢复。

**A5.2 GoReSym — Mandiant**
- 作者/来源：Mandiant
- 地区：美国
- URL：<https://github.com/mandiant/GoReSym/>
- 核心要点：跨平台 Go 符号解析器：CPU/OS/编译器等元数据 + 函数名 + 类型 +
  嵌入结构体。
- 对保活的用处：`GoReSym -t -d -p target > syms.json` 一把梭恢复 operator 符号表。

**A5.3 Analyzing Golang Executables – JEB in Action**
- 作者/来源：PNF Software（JEB 反编译器团队）
- 地区：美国/法国（PNF 为法美团队；内容国际通用）
- URL：<https://www.pnfsoftware.com/blog/analyzing-golang-executables/>
- 核心要点：Go 字符串是 StringHeader（指针+长度、**无 null 结尾符**），所以
  `strings` 会把相邻字面量连在一起、反汇编里要「指针+长度常量」成对读。
- 对保活的用处：解释 §4.1 `strings` 输出的假象，避免把粘在一起的字符串当协议。

### A6. 反 idle / keepalive 的 DevOps·SRE 实践（真实平台的回收策略）

**A6.1 Deep dive into GitHub Codespaces**
- 作者/来源：GitHub Docs
- 地区：美国
- URL：<https://docs.github.com/en/codespaces/about-codespaces/deep-dive>
- 核心要点：真实云开发环境的回收策略——默认 **30 分钟**不活跃即停止，
  且有 **12 小时最大寿命**；终端输出也算活跃。
- 对保活的用处：「闲置回收」不是臆测，是行业通用设计；对照 §3.2 的机制分类。

**A6.2 Workspace Lifecycle — Gitpod**
- 作者/来源：Gitpod 官方文档
- 地区：美国/国际（Gitpod 为德国公司，文档国际通用）
- URL：<https://gitpod.io/docs/configure/workspaces/workspace-lifecycle>
- 核心要点：工作区按设计为临时（ephemeral），停止即备份+删除，重启恢复到新容器。
- 对保活的用处：另一种「冻结 vs 销毁」路线的平台样本（注意它是销毁派）。

**A6.3 Introducing NLB TCP configurable idle timeout — AWS**
- 作者/来源：AWS Networking & Content Delivery Blog
- 地区：美国
- URL：<https://aws.amazon.com/blogs/networking-and-content-delivery/introducing-nlb-tcp-configurable-idle-timeout>
- 核心要点：空闲超时与 keepalive 探针的权衡：探针重置空闲计时器；
  超时设太长的流表耗尽风险。
- 对保活的用处：「反 idle」的通用 SRE 思维：周期探针 vs 调大阈值，各有代价。

**A6.4 Keepalive — gRPC 官方指南**
- 作者/来源：gRPC 项目
- 地区：美国/国际
- URL：<https://grpc.io/docs/guides/keepalive>
- 核心要点：HTTP/2 PING keepalive 与 **health checking 是两件事**——前者只保连接，
  后者才表达服务健康；ping 间隔别低于一分钟（防 DDoS 化）。
- 对保活的用处：概念辨析——本 skill 做的是「存在性证明」而非「健康检查」；
  周期别过密的旁证。

**A6.5 How to keep TCP sessions alive for extended periods of time — Red Hat**
- 作者/来源：Red Hat Customer Portal（Solution 23874）
- 地区：美国
- URL：<https://access.redhat.com/solutions/23874>
- 核心要点：会话保活是多层叠加：bash `TMOUT`、sshd、vsftpd、
  内核 `tcp_keepalive_time/intvl/probes`。
- 对保活的用处：定位「到底哪一层在杀空闲会话」的检查清单。

**A6.6 rig — Open-source cloud desktops for AI agents**
- 作者/来源：kaijiabo（GitHub 开源项目）
- 地区：美国/国际（开源社区）
- URL：<https://github.com/kaijiabo/rig>
- 核心要点：给 AI agent 的云桌面产品：**15 分钟无命令即 pause**（`RIG_IDLE_MIN`）、
  paused 且 7 天未用自动删除（`RIG_AUTO_PRUNE_DAYS`）。
- 对保活的用处：最新证据——「云桌面给 agent 用时按 idle 暂停」已是真实产品行为，
  本 skill 的问题域是活跃的。

---

## B. 中国技术社区

**B1. 进程冻结技术：深入探究 Linux 内核中的 cgroup freezer 子系统**
- 作者/来源：魅族内核团队 · kernel.meizu.com
- 地区：中国
- URL：<https://kernel.meizu.com/2024/07/12/sub-system-cgroup-freezer-in-Linux-kernel>
- 核心要点：目前中文最细的 freezer 解读——从 `cgroup_freeze_write` →
  `cgroup_freeze_task` → `JOBCTL_TRAP_FREEZE` → `do_freezer_trap` 完整调用链，
  带内核源码与 WCHAN 调用栈验证。
- 对保活的用处：冻结/解冻在内核里到底怎么发生的权威中文参考；
  理解「写 cgroup.freeze=1 后进程阻塞在哪」。

**B2. Linux CGroup之freezer分析与应用**
- 作者/来源：ArnoldLu · 博客园
- 地区：中国
- URL：<https://www.cnblogs.com/arnoldlu/p/6227647.html>
- 核心要点：经典中文 freezer 分析：`freezer_apply_state`、`freeze_task`/
  `__thaw_task`、FREEZING/FROZEN 状态机与 v1 局限。
- 对保活的用处：冻结状态机的中文对照；v1→v2 演进背景。

**B3. 【学习】Linux 内核中的 cgroup freezer 子系统**
- 作者/来源：CSDN 博客（su749520）
- 地区：中国
- URL：<https://blog.csdn.net/su749520/article/details/150522816>
- 核心要点：中文 freezer 教学长文，含 Android 后台应用冻结（迁移 PID 到冻结
  cgroup）的移动端场景。
- 对保活的用处：云桌面/移动端「后台冻结」是同源机制，帮助理解平台的冻结动机。

**B4. cgroup v1 和 cgroup v2 之间的差异 — 阿里云帮助中心**
- 作者/来源：阿里云（Alibaba Cloud Linux 文档）
- 地区：中国
- URL：<https://help.aliyun.com/en/alinux/differences-between-cgroup-v1-and-cgroup-v2>
- 核心要点：中国云厂商的接口映射表：`freezer.state` ↔ `cgroup.freeze`；
  `freezer.self_freezing/parent_freezing` 在 v2 无对应。
- 对保活的用处：在国内云主机上排查时，v1/v2 文件路径对照的本地化速查。

---

## C. 俄罗斯技术社区（Habr 等）

**C1. Борьба за ресурсы, часть 1: Основы Cgroups（资源争夺 Part 1：Cgroups 基础）**
- 作者/来源：Red Hat Russia · Habr 企业博客
- 地区：俄罗斯
- URL：<https://habr.com/ru/companies/redhatrussia/articles/423051/>
- 核心要点：俄语区传播最广的 cgroups 基础教程：控制组=限制+计量+隔离进程集合的
  资源消耗。
- 对保活的用处：俄语术语对照（cgroup/контрольные группы），与俄语资料互证。

**C2. Механизмы контейнеризации: cgroups（容器化机制：cgroups）**
- 作者/来源：Selectel · Habr 企业博客
- 地区：俄罗斯
- URL：<https://habr.com/ru/companies/selectel/articles/303190/>
- 核心要点：容器化机制系列中的 cgroups 篇：子系统清单（含 **freezer——暂停/恢复
  组内任务**）、LXC 下的 cgroup 目录布局。
- 对保活的用处：freezer 在俄语社区的标准讲解；容器 cgroup 布局实例。

**C3. Управление ресурсами процессов с помощью контрольных групп Linux**
- 作者/来源：OTUS · Habr 企业博客
- 地区：俄罗斯
- URL：<https://habr.com/ru/companies/otus/articles/991970/>
- 核心要点：cgroup v2 实战三种姿势（cgroupfs 直写 / libcgroup / systemd-run 与
  slice）；关键事实：**进程同时只在一个 cgroup、可迁移、子进程继承父的 cgroup**。
- 对保活的用处：「把 daemon 搬进桌面 cgroup」操作（SKILL.md §4.4）的俄语权威说明，
  含继承与迁移语义。

**C4. Азы контейнеризации: namespaces и cgroups（容器化基础）**
- 作者/来源：Habr 公开博客
- 地区：俄罗斯
- URL：<https://habr.com/ru/articles/919210/>
- 核心要点：namespace（隔离可见性）+ cgroups（限制资源）= 容器的俄语入门长文，
  带可上手的实验命令。
- 对保活的用处：给不懂容器的用户/agent 的俄语版入门；术语对照。

**C5. Docker изнутри: исчерпывающее руководство（Docker 内部深度指南）**
- 作者/来源：Habr 公开博客
- 地区：俄罗斯
- URL：<https://habr.com/ru/articles/935178/>
- 核心要点：Docker 内部机制深度长文：namespace/cgroups/seccomp 等如何组合。
- 对保活的用处：容器机制的俄语进阶阅读。

---

## D. 知名专业人士（X/Twitter / 开源社区有知名度）

**D1. Lennart Poettering（systemd/PulseAudio 作者，Red Hat）**
- 博客：<https://0pointer.net/blog/archives.html>（含 A1.5 等全部 cgroup/systemd 文章）
- 社交：Mastodon @pid_eins@mastodon.social（X/Twitter 同级的系统开发公共讨论场）
- 地区：美国/国际
- 核心要点：cgroup v2 单一写者模型的主要设计者与阐释者；v258 移除 cgroup v1。
- 对保活的用处：cgroup/systemd 语义的「设计者原话」，比二手资料可靠一个量级。

**D2. Tejun Heo（Linux cgroup 子系统维护者）**
- 载体：kernel.org 官方文档（A1.1）+ LWN 补丁讨论
- 地区：美国/国际（内核社区）
- 核心要点：cgroup v1→v2 重设计的核心推动者；v2 文档的权威作者。
- 对保活的用处：冻结语义的最终裁决者。

**D3. Michael Kerrisk（《The Linux Programming Interface》作者，man7.org）**
- 站点：<https://man7.org/linux/man-pages/>
- 地区：美国/国际
- 核心要点：Linux man page 的社区黄金参考；TLPI 是 Unix 系统编程标准教材。
- 对保活的用处：SO_PEERCRED/unix(7) 等每个机制细节的可信出处 + 可运行示例代码。

**D4. Pavel Kolyshkin（CRIU 维护者，Virtuozzo/OpenVZ 核心开发者）**
- 文章：Oracle in a Docker container checkpoint/restore debug fun
- 地区：国际（俄裔团队，Medium 托管）· <https://medium.com/@kolyshkin/oracle-in-a-docker-container-checkpoint-restore-debug-fun-dda98b7302ed>
- 核心要点：CRIU 一线维护者亲笔：checkpoint=把进程树完整状态 dump 到镜像文件，
  restore=按原样重建；用 Oracle in Docker 做实战排障。
- 对保活的用处：从「实现者」视角理解 checkpoint，判断平台快照的行为边界。

**D5. Mandiant / Google Cloud 威胁情报团队（Go 逆向方向）**
- 文章：A5.1（Golang Internals and Symbol Recovery）+ 工具 A5.2（GoReSym）
- 地区：美国
- 核心要点：安全业界逆向 Go 二进制的事实标准方法（pclntab/typelinks 恢复）。
- 对保活的用处：逆向 operator 协议的工具链源头。

---

## 检索覆盖度说明（如实说明）

- **已覆盖**：cgroup v2 冻结（内核官方 + LWN + Lennart + 中/俄社区长文）；
  CRIU/checkpoint（官方 wiki + Red Hat + K8s + CRIU 维护者博客）；
  SO_PEERCRED（man7/TLPI + 两个安全/工程博客 + Go 实现）；
  systemd Restart 语义（官方 man page + systemd.io）；
  Go 二进制逆向（Mandiant + PNF）；反 idle 实践（AWS/GitHub/Gitpod/gRPC/Red Hat/rig）。
- **地区覆盖**：美国/国际（A、D）、中国（B）、俄罗斯（C）三地均有直接可读的一手来源。
- **未找到高质量公开来源的方向**（如实说明，不编造）：
  1. 没有找到专门讲「在 Manus/Cue 沙箱内做 keepalive」的第三方公开文章——
     该平台的一手资料只有配套仓库 <https://github.com/Circumsized/cue-keepalive>
     的逆向记录（本 skill 第 5 节即摘自它）。
  2. 没有找到 X(Twitter) 上以「sandbox keepalive」为主题的知名长帖；
     Twitter/X 相关内容以短帖为主，深度资料实际沉淀在上述个人博客与 Habr。
  3. CRIU 作者 Alexey I. Kuznetsov 是 Virtuozzo 内核网络专家，但未检索到其
     个人名下与「保活」直接相关的公开长文；CRIU 的可信一手来源以 criu.org 官方
     wiki 与 Pavel Kolyshkin（D4）的文章替代，特此说明。

## 如何自行刷新本列表（检索关键词）

- 英文：`cgroup v2 cgroup.freeze kernel documentation`、`CRIU checkpoint restore
  container`、`SO_PEERCRED unix domain socket`、`RestartForceExitStatus SIGTERM`、
  `golang symbol recovery pclntab`、`cloud desktop idle freeze recycle`
- 中文：`cgroup freeze 冻结 机制 原理`、`Linux 内核 cgroup freezer 子系统`
- 俄文：`заморозка cgroup`、`cgroup v2 freezer контейнер`、`Habr cgroups`
- 检索后按本文件格式追加：标题/作者/地区/URL/要点/用处，**只收真实存在的链接**。
