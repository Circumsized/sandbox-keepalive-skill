# 保活策略、平台判据与可操作教程（STRATEGIES_AND_TUTORIALS）

> **定位**：把 `REFERENCES.md` 的官方机制与 `COMMUNITY_SOURCES.md` 的社区实战转成可执行决策。
> **来源纪律**：只引用具体文章/文档/帖子 URL；禁止首页、栏目页、导航页。GitHub 仓库是本文件的代码工件，不是文章引用。
> 核验日期：2026-12-01。平台规则会变，部署前必须复核官方文档与当前账号配额。

## 一、先记住三条原则

1. **先查官方开关**：能用 `auto_stop_machines="off"` 或付费 always-on，就不要逆向或造负载。
2. **判据必须对齐**：平台看 CPU P95，刷网络通常无用；平台看连接活跃，CPU 负载也未必有用。
3. **硬上限独立于闲置判定**：租约能防 idle pause，不一定能突破 max-run、冷却、账号封禁或配额。

## 二、六类保活策略

| 策略 | 操纵的信号 | 代表平台/实现 | 关键边界 |
|---|---|---|---|
| **官方配置派** | 平台配置 | Fly.io；Render 付费档 | 首选；常驻仍可能计费 |
| **接口续租派** | 控制面状态租约 | Manus `keep-awake.sock`；Instabox `activity-leases` | 区分官方 API 与逆向私有接口；租约不延长 max-run |
| **造真实/随机负载派** | CPU/内存/网络/磁盘指标 | OCI；`ocikeeplive` | 判据对齐、随机化、限幅；不是越高越好 |
| **活跃连接保活派** | WebSocket/SSH/VNC/隧道连接 | Render；Segfault | 只解决连接层；平台不看连接时无效 |
| **外部触发执行派** | 外部 HTTP/SSH 触发内部动作 | serv00 `/daemon`、Worker 补 cron、青龙 WebSSH | 触发源外置；端点鉴权、限流、脱敏 |
| **账号登录/签到续期派** | 账号登录活跃度 | serv00 面板登录、SSH 登录 | 与进程保活两层；90 天规则有官方口径冲突 |

**不把“网络层 NAT keepalive”混同于平台保活**：WireGuard `PersistentKeepalive` 只刷新 NAT/隧道映射，不证明平台不会回收实例。

## 三、平台判据速查

### 3.1 Instabox 免费档（官方 API，不是逆向）

| 项目 | 现行规则 |
|---|---|
| idle | 免费档固定 1800 秒，用户不能改成 0 |
| 空闲信号 | coding agent 工作、终端/SSH 流量、桌面输入、公网端口请求、CPU 负载等 |
| Activity Lease | `PUT /v1/machines/{id}/activity-leases/{leaseID}` 申请/续租；`DELETE` 释放；文档业务范围 TTL 30–3600 秒；OpenAPI `ttlSeconds` 默认 300，0 或省略时使用 300 秒 |
| GET 查询租约 | 官方 OpenAPI 未声明；无鉴权探针返回 404，**不要写成已支持** |
| max-run | 每轮从 120 分钟开始；最近 30 分钟真实使用 ≥5 分钟则 +120，1–4 分钟则 +30，0 分钟不延长；最多 480 分钟 |
| 租约与 max-run | 租约和 wake 调用只防 idle pause，**不计为 max-run 真实使用** |
| 阶梯冷却 | 第 1 次 5–20 分钟；第 2 次 60–75；第 3 次起 120–135 |
| 409 | `machine_cooldown` 等待 `Retry-After`；`operation_conflict` 等当前操作；`machine_not_running` 需 resume/start |
| Public Port 唤醒 | 请求最多等待 45 秒；仍未恢复才返回 `503 + Retry-After`；手动 stop/pause 不自动唤醒 |

官方来源：<https://instabox.sh/docs/machines/auto-pause>、<https://instabox.sh/docs/account/limits>、<https://instabox.sh/docs/reference/errors>、<https://api.instabox.sh/v1/openapi.json>。

**可运行的最小续租示例**（修正了社区文章中的 `X-API-Key: ***` bug）：

```bash
#!/usr/bin/env bash
set -euo pipefail
: "${INSTABOX_API_KEY:?set INSTABOX_API_KEY}"
: "${MACHINE_ID:?set MACHINE_ID}"
TASK_ID="${TASK_ID:-keepalive-1}"
TTL="${TTL:-1800}"
URL="https://api.instabox.sh/v1/machines/${MACHINE_ID}/activity-leases/${TASK_ID}"

RESP=$(curl -sS -w '\n%{http_code}' -X PUT "$URL" \
  -H "X-API-Key: ${INSTABOX_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d "{\"ttlSeconds\":${TTL}}")
CODE=$(printf '%s\n' "$RESP" | tail -n1)
BODY=$(printf '%s\n' "$RESP" | sed '$d')
case "$CODE" in
  200|201) echo "renewed: $BODY" ;;
  409)
    ERROR_CODE=$(printf '%s' "$BODY" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("error",{}).get("code",""))' 2>/dev/null || true)
    case "$ERROR_CODE" in
      machine_cooldown) echo "cooldown; honor Retry-After/retryAfterSeconds: $BODY" >&2; exit 75 ;;
      operation_conflict) echo "operation in progress; retry later: $BODY" >&2; exit 75 ;;
      machine_not_running) echo "machine not running; resume/start first: $BODY" >&2; exit 77 ;;
      max_run_disabled) echo "max-run disabled; set maxRunMinutes: $BODY" >&2; exit 78 ;;
      *) echo "unknown 409: $BODY" >&2; exit 1 ;;
    esac ;;
  *) echo "HTTP $CODE: $BODY" >&2; exit 1 ;;
esac
```

> 纯租约方案可能先撞 120 分钟初始 max-run；需要持续真实使用时，应确保命令/文件/端口/终端/CPU 活动，并按官方规则观察 `maxRunMinutes` 与 `cooldownUntil`。

### 3.2 Oracle Cloud Always Free

| 项目 | 现行规则 |
|---|---|
| 观察窗口 | 7 天 |
| CPU | 第 95 百分位数 `<20%` |
| 网络 | `<20%`；官方未说明聚合方式 |
| 内存 | `<20%`，**仅 A1**；AMD `VM.Standard.E2.1.Micro` 不看内存 |
| 条件关系 | 三项同时成立（A1 三项；Micro 两项） |
| 当前 A1 配额 | 2 OCPU / 12 GB；旧帖 4C24G 已过时 |
| 后果 | 可能被回收；官方未细化具体动作，以通知与实例状态为准 |

官方来源：<https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm>。

**工程注意事项**：
- P95 不是平均值；多核实例上“单核忙几分钟”可能无法改变整机 P95。
- 网络脚本可能浪费大量出站流量；先算带宽归一化后的真实利用率。
- 1 GB Micro 上照抄 `-m 2` 会 OOM。
- 挖矿违反 Oracle AUP，不能作为保活方案。
- 实例回收 ≠ 账号封禁；刷 CPU 不能解决支付、身份或 AUP 风控。

### 3.3 Serv00 与 CT8（政策与实现分开）

**Serv00 政策口径冲突必须保留**：
- Terms §13 写明：90 天未通过 DevilWEB 或 SSH 面板正当登录，账号将被自动移除且数据不可恢复：<https://www.serv00.com/terms-of-service>
- 官方论坛管理员回复不检查账号登录活跃度、也无计划这样做：<https://forum.serv00.com/d/2401-confused-about-inactivity-policy-please-clarify>

因此不能断言当前必然执行，也不能删去条款风险。**上述官方证据仅覆盖 Serv00；未找到 CT8 官方对应条款，不得外推。**

**两种机制分开处理**：
1. **进程层**：pm2/Node/Passenger 进程可能死亡或被用户软件修改 → 外部 HTTP/SSH 触发重启，或外部检查并重建 cron。
2. **账号层**：面板/SSH 登录活跃度 → Worker 登录面板、青龙 WebSSH、外部 SSH 登录。

**推荐架构**：

```
外部调度（Cloudflare Worker / cron-job.org / 青龙 / 自有 VPS）
        │ HTTPS 或 SSH（鉴权、限流、脱敏）
        ▼
serv00 上的受保护端点或 SSH 账号
        ├─ 检查并重启业务进程
        ├─ 检查并重建 cron
        └─ 登录面板/SSH 记录账号活跃
```

**不要做的事**：
- 不要把密码写进脚本、URL、日志或公开仓库。
- 不要假设 GitHub Actions 定时任务永远运行；公开仓库 60 天无活动会禁用 schedule。
- 不要运行 serv00 ToS 禁止的代理/VPN/隧道/AList/哪吒等；同一用户多账号也违反 ToS。
- CT8 的 90 天账号规则没有本次可核验的官方来源，只能按社区实现记录，不能套用 Serv00 政策。

**Serv00 Passenger 补充**：NodeSeek <https://www.nodeseek.com/post-294529-1> 与 Gist <https://gist.github.com/iamspark1e/daef45c52772674bb745cd2a30de8f1a> 展示 Apache + Passenger 懒启动：访问页面唤醒 Node.js，再检查目标进程。`mv public static` 用于避免静态 `index.html` 优先。该案例本质是代理保活，触及 ToS 禁止用途；只借用机制，不推荐照搬。

### 3.4 Segfault（活跃连接保活派）

官方 FAQ：<https://www.thc.org/segfault/faq/>。

- 保持登录/活跃连接时服务器持续运行。
- 无 tmux/screen shell 且 1.5 天无人登录时才可能 auto-shutdown。
- `/sec` 数据不因关机删除；30+ 天未登录可能清理；TOKEN 用户豁免 timeout。
- 教程：<https://hackmd.io/@sondt/vps-kali-linux-for-free>；NodeLoc 实战：<https://www.nodeloc.com/t/topic/53676>。

**边界**：这是 Segfault 官方规则，不能外推到 serv00/CT8；GitHub Actions 教程示例关闭主机密钥校验并把 SECRET 写入 workflow，需重写。

### 3.5 华为云免费容器（仅作者经验）

《免费容器保活手记》提出“CPU 作为闲置代理、平台 exec 每 25 分钟、停机窗口不硬扛”，但未给出具体产品、阈值、日志或代码。

可用结论只有方法论：**判据对齐、触发源外置、频率留余量、单次失败静默**。不能把“只看 CPU”或“25 分钟足够”写成华为云官方规则。

### 3.6 Fly.io / Render

**Fly.io 正确配置**：

```toml
# 所有 Machine 持续运行
[http_service]
  internal_port = 8080
  auto_stop_machines = "off"
  auto_start_machines = false
```

若只要求主区域至少 N 台运行：

```toml
[http_service]
  internal_port = 8080
  auto_stop_machines = "stop" # 或 "suspend"
  auto_start_machines = true
  min_machines_running = 1
```

`min_machines_running` 在 `auto_stop_machines="off"` 时不起作用；DEV 教程把它写成“确保至少一台”不够准确。

**Render**：Free web service 15 分钟无 inbound traffic 会 spin down；HTTP 请求和 WebSocket messages 都算 traffic。UptimeRobot 默认 HEAD，若 `/livez` 只支持 GET 会出现 405；应同时支持 GET/HEAD 或显式选 GET。**405 不等于保活必然失效**，教程实测 405 期间服务也已停止 Shutdown。

## 四、GitHub 代码工件（用户指定必须列入）

> 仓库页与源码用于证明“代码确实这样做”，不自动证明长期保活效果。

### 4.1 yutian81/Keepalive ★★★（必须列入）
- URL: <https://github.com/yutian81/Keepalive>
- 性质：保活/签到/代理脚本合集与生态索引。
- README 重点：`vps_sb5in1.sh` 安装 vless+reality、vmess+argo、hy2、tuic、socks5。
- 边界：不是单一保活机制；五协议脚本是代理部署，不是防回收实现。

### 4.2 yutian81/Keepalive → cf-sb00-alive ★★★
- URL: <https://github.com/yutian81/Keepalive/tree/main/cf-sb00-alive>
- 源码: <https://github.com/yutian81/Keepalive/blob/main/cf-sb00-alive/serv-account-alive.js>
- 真实动作：Cloudflare Worker 读取账号直链，GET 登录页取 CSRF，POST 用户名/密码，以 302 判登录成功；带面板、KV、Cron、Telegram。
- 分类：**账号登录续期派**，不是“网页端点拉起进程”。
- 风险：账号密码放远程直链 JSON，凭据保护要求高；90 天规则有官方口径冲突。

### 4.3 wzlinbin/ocikeeplive ★★★
- URL: <https://github.com/wzlinbin/ocikeeplive>
- 源码: <https://github.com/wzlinbin/ocikeeplive/blob/main/cpu-guardian.py>
- 真实动作：psutil 每 1.5 秒采样，目标总 CPU 约 50%，低于 15% 启动，高于 75% 或可用内存低于 10% 退避；nice 19 + systemd。
- 分类：造真实/随机负载派。
- 边界：约 1 MB 读写缓冲区不能满足 A1 内存 `<20%` 的反向条件；更准确是 PI 类闭环；持续约 50% CPU 有成本与合规风险。

### 4.4 siiway/serv00-daemon ★★★
- URL: <https://github.com/siiway/serv00-daemon>
- 源码: <https://github.com/siiway/serv00-daemon/blob/main/app/application.py>
- 真实动作：`/daemon/<key>` 默认 `pm2 resurrect`；`/renew/<key>` 默认本机 `ssh localhost "devil info account"`；由外部监控定时访问。
- 分类：外部触发执行 + 账号登录续期。
- 风险：URL 含 key；README 推荐空密码 RSA 私钥；无可见限流。

### 4.5 frankiejun/serv00-play ★★
- URL: <https://github.com/frankiejun/serv00-play>
- 关键源码: <https://github.com/frankiejun/serv00-play/blob/main/revive_node.sh>、<https://github.com/frankiejun/serv00-play/blob/main/keepalive/app.js>、<https://github.com/frankiejun/serv00-play/blob/main/keepalive.sh>
- 真实动作：GitHub Actions 每日 SSH 登录、每 10 分钟请求 `/keep`、检查并重启 sing-box/Nezha/mtg/Alist/Sun Panel/WebSSH/Redis、重建 cron。
- 分类：外部触发执行 + 账号登录续期。
- 风险：默认依赖 GitHub Actions；凭据出现在 URL/日志/命令行；`StrictHostKeyChecking=no`；项目功能包含 serv00 ToS 禁止用途，合规风险高。

### 4.6 ryty1/serv00-save-me ★（降级）
- URL: <https://github.com/ryty1/serv00-save-me>
- 源码: <https://github.com/ryty1/serv00-save-me/blob/main/single/app.js>
- README 意图是“网页保进程”，但当前源码 `/info` 中 `KeepAlive()` 与 `runShellCommand()` 被注释，核心自动拉起未启用。
- 风险：部分路由未见鉴权；不能写成“已核实可用”。

### 4.7 QWsudo/serv00-keepalive ★★
- URL: <https://github.com/QWsudo/serv00-keepalive>
- 源码: <https://github.com/QWsudo/serv00-keepalive/blob/main/keep.sh>
- 真实动作：Express `GET /info` 执行固定命令；外部脚本并行 curl 多个 `/info`，4 分钟内不重复触发。
- 分类：最小外部 HTTP 触发执行范式。
- 风险：README 提 basic-auth，但示例未使用鉴权；不适合原样公网部署。

### 4.8 liao96312/teleagent-proxy ★★（非保活）
- URL: <https://github.com/liao96312/teleagent-proxy>
- 方法笔记: <https://github.com/liao96312/teleagent-proxy/blob/main/docs/recon-notes.md>
- 性质：TeleAgent 模型能力反代成本地 OpenAI 兼容接口；包含抓包、令牌解密、HMAC 与进程内存读取。
- 边界：**API 逆向方法资料，不是保活机制**；作者明确提示 TOS 与封号风险。

### 4.9 其他 OCI 工程参考
- spiritLHLS/Oracle-server-keep-alive-script：<https://github.com/spiritLHLS/Oracle-server-keep-alive-script>
- NeverIdle：<https://github.com/layou233/NeverIdle>
- 边界：作者声明资源占用对回收策略“没有确定保证”；默认值需按实例规格调整。

## 五、策略选型决策表

| 优先级 | 情况 | 首选 | 理由 |
|---:|---|---|---|
| 1 | 有官方 always-on / auto-stop 开关 | 官方配置派 | 零逆向、最稳 |
| 2 | 有官方或可逆向控制面租约 | 接口续租派 | 精准、低开销 |
| 3 | 平台看账号登录活跃度 | 账号登录/签到续期派 | 直击账号层 |
| 4 | 内部进程/cron 会被清理 | 外部触发执行派 | 触发源外置 |
| 5 | 平台按资源占用判回收 | 造真实/随机负载派 | 先确认阈值与硬上限 |
| 6 | 平台按连接活跃判定 | 活跃连接保活派 | 维持 WebSocket/SSH/VNC |

## 六、通用避坑清单

| # | 坑 | 正确做法 |
|---:|---|---|
| 1 | 把 Instabox activity-lease 叫“逆向接口” | 改称官方控制面 API；私有逆向另列 |
| 2 | 以为租约能突破 max-run | 同时观察 `maxRunMinutes`、真实使用与 `cooldownUntil` |
| 3 | 复制 `X-API-Key: ***` | 使用环境变量 `${INSTABOX_API_KEY}` |
| 4 | Worker 手动接口裸奔 | 加鉴权、限流、操作审计 |
| 5 | OCI 旧帖写 10% | 当前官方 20%；历史阈值只作解释 |
| 6 | 把 OCI 三项都写 P95 | 只有 CPU 明确 P95 |
| 7 | 把回收一律说成删机 | 写“可能停止/回收；动作以通知与状态为准” |
| 8 | 认为保活能防封号 | 实例回收与账号风控分开管理 |
| 9 | serv00 90 天规则写死 | 记录 Terms 与管理员回复冲突 |
| 10 | GitHub Actions 保活“必封号” | 无可靠证据；确认的是 schedule 可能被禁用 |
| 11 | Render 405 = 保活失效 | 405 是方法不匹配；inbound traffic 可能已重置计时 |
| 12 | 流量型保活不看配额 | 先算真实带宽利用率与月出站量 |
| 13 | 在 1 GB Micro 上占 2 GiB | 按规格限幅，保留业务内存 |
| 14 | 照抄旧脚本不审计 | 检查占位符、鉴权、错误处理、TOS 与供应链 |

## 七、交叉索引

| 主题 | 官方机制 | 社区实战 |
|---|---|---|
| Instabox | `REFERENCES.md` A5–A9 | `COMMUNITY_SOURCES.md` A3/B3 |
| Segfault | `REFERENCES.md` A22 | `COMMUNITY_SOURCES.md` B2/B5 |
| Oracle | `REFERENCES.md` A1–A4 | `COMMUNITY_SOURCES.md` A2/D1–D8 |
| serv00 | `REFERENCES.md` A14–A20 | `COMMUNITY_SOURCES.md` B6/B7/C1–C9 |
| Fly.io / Render | `REFERENCES.md` A10–A13、A21 | 本文 §3.6 |
| Go/API 逆向 | `REFERENCES.md` D1–D6 | `COMMUNITY_SOURCES.md` B1/E1–E4 |
| Manus 案例 | `CASE_STUDY_MANUS.md` | 本项目自有实测 |

---

> **最后提醒**：保活的目标不是“把脚本写得多漂亮”，而是安静、便宜、可验证、长期不用管。
> 动手前先问：平台看什么信号？有没有官方开关？有没有硬上限？我会不会违反 TOS？
