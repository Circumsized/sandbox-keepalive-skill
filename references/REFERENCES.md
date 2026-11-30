# 专业技术参考文档（REFERENCES）

> **收录纪律**：只列具体文档、文章或规范页面；禁止博客首页、栏目页、导航页、作者主页。
> GitHub 仓库与源码属于“代码工件”，集中放在 `STRATEGIES_AND_TUTORIALS.md`，不混入本文。
> 核验日期：2026-12-01。标注 `live` 的页面在本次研究中取得实质正文；`存档` 必须带快照日期。

## A. 平台官方规则（判定逻辑的第一来源）

### A1. Oracle Always Free — Idle Compute Instances ★★★
- URL: <https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm>
- 状态：live；证据：强。
- 核心：7 天观察期内，CPU P95 `<20%`、网络 `<20%`、内存 `<20%`（仅 A1）三项同时成立时，实例可能被回收。
- 边界：官方未公开采样间隔、网络利用率分母、内存聚合方式，也未细化 `reclaimed` 的具体动作。

### A2. Oracle 官方阈值历史存档（10% → 15% → 20%）★★★
- 2023-02-01（10%）：<https://web.archive.org/web/20230201143500/https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm>
- 2023-05-21（15%）：<https://web.archive.org/web/20230521090113/https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm>
- 2023-10-03（20%）：<https://web.archive.org/web/20231003184207/https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm>
- 状态：存档；证据：强。
- 用途：解释旧帖中的 10%/15% 阈值，避免把历史规则当现行规则。

### A3. Oracle Cloud Free Tier 资格与账号停用 ★★★
- URL: <https://www.oracle.com/cloud/free>
- 状态：live；证据：强。
- 核心：账号闲置 30 天以上可能被视为放弃并停用/终止；违反协议也可能停用/终止。
- 用途：区分“实例闲置回收”与“账号层封禁”。

### A4. Oracle Cloud Services Agreement ★★★
- URL: <https://www.oracle.com/contracts/docs/cloud_csa_online_v062223_us_eng.pdf>
- 状态：live PDF；证据：强。
- 核心：AUP 禁止加密货币挖矿；AUP 违规、虚假账号/支付信息、支付方式被拒等可导致暂停。
- 用途：否定“挖矿保活”，明确账号风控独立于实例保活。

### A5. Instabox — Auto-pause and max-run ★★★
- URL: <https://instabox.sh/docs/machines/auto-pause>
- 状态：live；证据：强。
- 核心：免费档 idle 固定 30 分钟；`activity-leases` 的 PUT/DELETE、TTL、唤醒语义；免费档 max-run 每轮从 120 分钟开始，真实使用可延长至最多 480 分钟；阶梯冷却 5–20 / 60–75 / 120–135 分钟。文档业务 TTL 范围 30–3600 秒；OpenAPI `ttlSeconds` 默认 300，0 或省略时使用 300 秒。
- 边界：租约只阻止 idle pause，不计为 max-run 的“真实使用”；GET 查询租约未获官方支持。

### A6. Instabox — Limits ★★★
- URL: <https://instabox.sh/docs/account/limits>
- 状态：live；证据：强。
- 核心：免费档 1 台、4 vCPU/8 GiB、20 GiB `/data`、5 快照、100 GiB 出站/月；启动配额与公网端口上限。

### A7. Instabox — Errors ★★★
- URL: <https://instabox.sh/docs/reference/errors>
- 状态：live；证据：强。
- 核心：`machine_cooldown`、`operation_conflict`、`machine_not_running`、`max_run_disabled` 的区别，以及 `Retry-After`/`retryAfterSeconds` 语义。

### A8. Instabox — API keys ★★★
- URL: <https://instabox.sh/docs/security/api-keys>
- 状态：live；证据：强。
- 核心：`X-API-Key`/Bearer 鉴权、scope、401/403；租约接口接受 `machines:write` 或旧版 `machines:exec`。

### A9. Instabox — OpenAPI ★★★
- URL: <https://api.instabox.sh/v1/openapi.json>
- 状态：live；证据：强。
- 核心：`/v1/machines/{id}/activity-leases/{leaseID}` 只声明 PUT/DELETE；TTL 30–3600 秒，默认 300；单机最多 128 个活动租约。

### A10. Fly.io — Autostop/autostart Machines ★★★
- URL: <https://fly.io/docs/apps/autostart-stop>
- 状态：live；证据：强。
- 核心：`auto_stop_machines` 支持 `off`/`stop`/`suspend`；`min_machines_running` 仅在 stop/suspend 时生效，且只作用于主区域。

### A11. Fly.io — App configuration (`fly.toml`) ★★★
- URL: <https://fly.io/docs/reference/configuration>
- 状态：live；证据：强。
- 核心：所有机器常驻应设 `auto_stop_machines="off"` + `auto_start_machines=false`；只保留 N 台时才用 stop/suspend + `min_machines_running=N`。

### A12. Render — Free instance limitations ★★★
- URL: <https://render.com/docs/free>
- 状态：live；证据：强。
- 核心：Free web service 15 分钟无 inbound traffic 会 spin down；HTTP 请求和现有连接的 WebSocket messages 都算 traffic；付费实例不 spin down。

### A13. UptimeRobot — Which URLs should you monitor ★★★
- URL: <https://uptimerobot.com/knowledge-hub/monitoring/which-urls-should-you-monitor>
- 状态：live；证据：强。
- 核心：HTTP monitor 默认 HEAD；HEAD 失败时可 retry GET，也可明确选 GET。
- 用途：解释 Render `/livez` 的 405 是方法不匹配，不等于保活必然失效。

### A14. Serv00 — Terms of Service ★★★
- URL: <https://www.serv00.com/terms-of-service>
- 状态：live；证据：强（文本），但与其他官方口径冲突。
- 核心：第 13 条写明：90 天未通过 DevilWEB 或 SSH 面板正当登录，账号将被自动移除且数据不可恢复；同时禁止代理/VPN/隧道/AList/哪吒等用途。

### A15. Serv00 官方论坛 — Confused About Inactivity Policy ★★★
- URL: <https://forum.serv00.com/d/2401-confused-about-inactivity-policy-please-clarify>
- 状态：live；证据：强（管理员回复）。
- 核心：管理员明确回复不检查账号登录活跃度，也无计划这样做。
- 边界：与 Terms 第 13 条冲突；skill 必须写“政策口径冲突”，不能写死 90 天规则。

### A16. Serv00 官方论坛 — April cleaning and new ToS ★★★
- URL: <https://forum.serv00.com/d/2787-april-cleaning-and-new-tos>
- 状态：live；证据：强。
- 核心：清理代理/VPN/隧道/AList/哪吒等；禁止自动注册和多账号。

### A17. GitHub Docs — Events that trigger workflows ★★★
- URL: <https://docs.github.com/en/actions/reference/events-that-trigger-workflows>
- 状态：live；证据：强。
- 核心：公开仓库 60 天无活动会自动禁用 scheduled workflow；高负载时 schedule 可能延迟或丢弃。
- 用途：纠正“GitHub Actions 保活必然导致 serv00 封号”的无证据说法；可确认的是定时 trigger 会失效。

### A18. GitHub Docs — Disabling and enabling a workflow ★★★
- URL: <https://docs.github.com/en/actions/using-workflows/disabling-and-enabling-a-workflow>
- 状态：live；证据：强。
- 核心：公开仓库 60 天无活动时 scheduled workflow 可能被自动禁用；可手动重新启用。

### A19. Serv00 Docs — Node.js ★★★
- URL: <https://docs.serv00.com/Node.js/>
- 状态：live；证据：强。
- 核心：Passenger 托管页面 24 小时无请求后自动停止，下一次动态请求自动启动；与 nohup/pm2 常驻进程不同。

### A20. Serv00 官方论坛 — Cron job always cleared ★★★
- URL: <https://forum.serv00.com/d/1199-cron-job-always-cleared>
- 状态：live；证据：强（管理员回复）。
- 核心：管理员建议先排查软件是否自行修改 crontab；不能把社区“平台定期清理 cron”的说法当成官方确认。

### A21. iThome — Render 免费档 UptimeRobot 保活与 HEAD/GET 405 案例 ★★
- URL: <https://ithelp.ithome.com.tw/articles/10399150>
- 状态：live；证据：中（作者实测）。
- 核心：UptimeRobot 默认 HEAD，端点仅支持 GET 时返回 405；作者记录 405 期间服务已停止 Shutdown。
- 边界：405 是监控方法不匹配，不能泛化为“所有 405 都导致保活失效”；Render 官方只确认 inbound traffic 判据。

### A22. Segfault — FAQ ★★★
- URL: <https://www.thc.org/segfault/faq/>
- 状态：live；证据：强。
- 核心：保持登录/活跃连接则服务器持续运行；无 tmux/screen shell 且 1.5 天无人登录才可能 auto-shutdown；`/sec` 数据不因关机删除；30+ 天未登录可能清理；TOKEN 用户豁免这些 timeout。
- 边界：这是 Segfault 官方规则，不能外推到 serv00/CT8 或其他平台。

## B. 内核、systemd 与本地 IPC 机制

### B1. Linux Kernel — Control Group v2 ★★★
- URL: <https://docs.kernel.org/admin-guide/cgroup-v2.html>
- 核心：`cgroup.freeze` 冻结 cgroup 及子孙；移入已冻结 cgroup 会立即停止；完成以 `cgroup.events` 的 `frozen=1` 为准。

### B2. Linux Kernel — Cgroup Freezer v1 ★★★
- URL: <https://docs.kernel.org/admin-guide/cgroup-v1/freezer-subsystem.html>
- 核心：v1 `freezer.state` 的 THAWED/FREEZING/FROZEN 三态与 self/parent 组合。

### B3. LWN — A "kill" button for control groups ★★★
- URL: <https://lwn.net/Articles/855049/>
- 核心：`cgroup.kill` 语义；平台销毁容器与冻结容器是不同机制。

### B4. systemd.service(5) ★★★
- URL: <https://www.freedesktop.org/software/systemd/man/256/systemd.service.html>
- 核心：`Restart=` 对 SIGTERM 等干净退出的处理；`RestartForceExitStatus=` 可强制重启。

### B5. systemd.io — DEBUGGING ★★★
- URL: <https://systemd.io/DEBUGGING/>
- 核心：`systemctl status`、`journalctl -u`、`systemd-analyze dump` 标准排障路径。

### B6. journalctl(1) ★★★
- URL: <https://www.freedesktop.org/software/systemd/man/latest/journalctl.html>
- 核心：`--since`、`--unit`、`--grep`、`-b` 等结构化日志过滤。

### B7. unix(7) ★★★
- URL: <https://man7.org/linux/man-pages/man7/unix.7.html>
- 核心：`SO_PEERCRED` 返回 connect 时刻凭证；配套 `SO_PASSCRED`/`SCM_CREDENTIALS`。

### B8. TLPI — sockets/scm_cred_recv.c ★★★
- URL: <https://man7.org/tlpi/code/online/dist/sockets/scm_cred_recv.c.html>
- 核心：可直接编译的 `getsockopt(SO_PEERCRED)` + `SCM_CREDENTIALS` 示例。

### B9. Authorization on Linux local IPC using SO_PEERCRED ★★★
- URL: <https://defense.sh/unix/2022/05/21/local-ipc-auth.html>
- 核心：`/proc/<pid>/status` 的 PID race 与 `SO_PEERCRED` 的差异；dbus/SOME/IP/Thrift 用法。

### B10. Using SO_PEERCRED in Go ★★★
- URL: <https://blog.jbowen.dev/2019/09/using-so_peercred-in-go>
- 核心：Go 本地守护进程认证示例；文件权限不足以阻止 root 连接 socket。

## C. checkpoint / restore 与容器生命周期

### C1. Red Hat — From Checkpoint/Restore to Container Migration ★★★
- URL: <https://www.redhat.com/en/blog/checkpointrestore-container-migration>
- 核心：ptrace seize、 parasite code dump、恢复时 PID 与库版本约束。

### C2. Kubernetes — Forensic container checkpointing ★★★
- URL: <https://kubernetes.io/blog/2022/12/05/forensic-container-checkpointing-alpha>
- 核心：kubelet → CRI-O → runc → CRIU 的 checkpoint 链路。

## D. Go / API 逆向方法（用于未知控制面）

### D1. Mandiant — Ready, Set, Go ★★★
- URL: <https://cloud.google.com/blog/topics/threat-intelligence/golang-internals-symbol-recovery/>
- 核心：pclntab 保存函数名；typelinks 保存类型；结构体 JSON tag 可作为协议字段名候选，但必须结合实际请求探测验证。

### D2. Securelist — Extracting type information from Go binaries ★★★
- URL: <https://securelist.com/extracting-type-information-from-go-binaries/104715/>
- 核心：`rtype`、`runtime.newobject`、typelinks 还原 C2 结构体的完整方法。

### D3. CUJO AI — Reverse Engineering Go Binaries with Ghidra ★★★
- URL: <https://cujo.com/blog/reverse-engineering-go-binaries-with-ghidra/>
- 核心：strip 后函数名恢复；Go 字符串指针+长度存储导致 `strings` 误判。

### D4. Docker — Registry API 2 ★★★
- URL: <https://docs.docker.com/reference/api/registry/latest/>
- 核心：Docker Hub 支持的 Registry HTTP API V2 子集：pull/push、manifest、blob upload。

### D5. Docker — Registry authentication ★★★
- URL: <https://docs.docker.com/reference/api/registry/auth/>
- 核心：`401` challenge → token service → Bearer token → 重试。

### D6. CNCF Distribution — HTTP API V2 ★★★
- URL: <https://distribution.github.io/distribution/spec/api/>
- 核心：Registry V2 URL 布局、blob 分片上传、manifest 与 digest。

### D7. Go 符号恢复的地址校验与 pclntab 兜底 ★★★
- 场景：stripped Go 二进制；GoReSym 能列出函数名，但给出的 `StartVA` 可能超出 ELF `.text` 范围。
- 规则：先用 `objdump -h` / `readelf -l` 确认 `.text` 的虚拟地址范围；任何函数地址落在范围外都不可直接用于反汇编。
- 兜底：用 Go 标准库 `debug/elf` 读取 `.gopclntab` 与 `.text` 地址，再交给 `debug/gosym.NewTable`；这样得到可信的 `Entry`/`End`。
- 定位源码行：把 PC 批量喂给 `go tool addr2line <binary>`，可得到源文件与行号。
- 反汇编：`objdump -d -M intel --start-address=<Entry> --stop-address=<End> <binary>`；把 `call` 目标映射回函数表，并解析 RIP 相对字符串引用。
- 坑：不要因为工具列出了正确函数名就信任其地址；新 Go 版本的 modulldata/pclntab 布局可能让第三方解析器产生错误 VA。

---

## 使用规则

1. 平台阈值优先引用 A 组官方文档；社区帖只用于补充实现、反例和踩坑。
2. 官方文档与社区文章冲突时，默认以官方现行文档为准，并明确记录冲突。
3. 存档快照必须标注日期；旧阈值只能用于解释历史，不能直接指导当前部署。
4. 新增来源必须先取得实质正文，再写入本文；禁止用搜索摘要补事实。
