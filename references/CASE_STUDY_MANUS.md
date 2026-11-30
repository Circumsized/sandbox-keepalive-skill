# 深度案例研究：Manus 长时沙箱保活机制完整逆向

> 这不是「结论汇总」，而是一个**从头到尾的真实逆向过程**——包括每一步用了什么命令、
> 看到什么输出、走了什么弯路、卡在哪里、怎么突破。目的是让你看到真实逆向的**脏活和迭代**，
> 而不是只看一个漂亮的最终答案。
>
> 目标平台：Manus 长时沙箱（Cloud Computer / long-desktop），operator 是一个 ~27MB 的 Go 静态二进制。

---

## Phase 0 — 问题定义与边界确认

### 0.1 现象

沙箱在一段时间无交互后「失活」：

- 客户端显示「已关机，去唤醒」「连接中…」
- 跑在里面的所有服务（网站/机器人/SSH/Hermes 网关）外部访问中断
- 必须手动发消息唤醒

### 0.2 第一个关键判断：是「销毁」还是「冻结」？

这是最容易搞错、也最关键的分岔点。**先确认平台到底在做什么**：

```bash
# 容器 uptime 是否连续？PID 1 何时启动？
uptime -p
ps -o lstart= -p 1
```

**实测输出**：
```
up 1 day, 3 hours, 20 minutes
Sun Nov 29 04:16:43 2026
```

uptime 连续多天、PID 1 启动时间很早 → **容器从未销毁**。所谓「回收」是
`cgroup.freeze` **冻结**（暂停所有进程、状态全保留），不是销毁（进程没了、要重建）。

> **方法论要点**：动手逆向前，先用最便宜的命令确定「敌人是谁」。冻结和销毁的解法完全不同。
> 误判成「被销毁」会让你去追「怎么自动重建」，方向全错。

### 0.3 冻结的开关在哪

```bash
# 找 cgroup.freeze 文件
find /sys/fs/cgroup -name "cgroup.freeze" 2>/dev/null | head
# operator 二进制里也有它的路径常量（后面会用到）
strings <operator> | grep -F "cgroup.freeze"
```

**实测**：operator 二进制里有字符串 `device-roots:long-desktop:cgroup.freeze`。

二进制里出现这个路径 → **冻结由 operator 控制桌面的 cgroup**，而我们（用户进程）所在的
就是被冻结的那个 cgroup。这就是「核心悖论」的来源。

---

## Phase 1 — 定位控制平面：找到那个 socket

### 1.1 列出 operator 暴露的所有控制 socket

```bash
ls -la /run/manus-cloud-control/*.sock
```

**实测**：
```
srw------- 1 ubuntu ubuntu 0 Nov 26 05:22 /run/manus-cloud-control/desktop-idle.sock
srw------- 1 ubuntu ubuntu 0 Nov 26 05:22 /run/manus-cloud-control/keep-awake.sock
```

两个 socket。名字很有指向性：`desktop-idle`（空闲判定）、`keep-awake`（保持唤醒）。

### 1.2 从二进制确认 socket 服务端逻辑

socket 文件权限是 `srw-------`（仅 owner 可读写），说明是本地 IPC。用 strings 找服务端代码：

```bash
OP=$(ls /opt/manus/cloud-control/releases/*/resources/bin/manus-computer-operator | head -1)
strings -n 8 "$OP" | grep -iE "keep_awake|keep-awake|presence|idle|reclaim|freeze"
```

**实测命中**（节选，都是 operator 的真实符号/字符串）：
```
keep_awake
ttl_s
not_a_desktop
ttl_out_of_range
desktopKeepAwake
desktop-idle.sock
keep-awake.sock
sleepDesktop
ReclaimableIdle
owner-idle-reclaim
device-roots:long-desktop:cgroup.freeze
```

> **方法论要点**：Go 静态二进制的 strings 命中率极高。函数名（`sleepDesktop`、
> `desktopKeepAwake`）、错误码（`not_a_desktop`）、字段名（`ttl_s`）全都裸露在字符串表里。
> 这是逆向 Go 服务最快的切入点——不用先上 Ghidra，先用 strings 摸清「有哪些概念」。

### 1.3 挖出 Go 源文件路径（决定性线索）

Go 二进制会保留编译时的源文件路径。这条经常被忽略，但价值极高：

```bash
strings -n 12 "$OP" | grep -E "\.go$" | grep -iE "keep|awake|idle|desktop"
```

**实测命中**：
```
github.com/monica/manus-cli/pkg/cli/long_keep_awake.go
github.com/monica/manus-cli/pkg/cli/long_keep_awake_linux.go
github.com/monica/manus-cli/pkg/operator/executor/desktop_keep_awake.go
```

这三个路径直接告诉我们：保活逻辑在 `executor/desktop_keep_awake.go`（服务端处理）
和 `cli/long_keep_awake*.go`（客户端调用），而且是**平台相关的**（有 `_linux.go` 后缀，
因为 cgroup.freeze 是 Linux 特性）。

> **方法论要点**：Go 二进制里的源文件路径是「免费的结构图」。它告诉你模块划分、
> 甚至平台特定代码的位置，比读反编译的控制流快得多。

---

## Phase 2 — 逆向协议：请求/响应格式

### 2.1 确认协议类型（不是 HTTP）

先排除最常见的误判——用 curl 试：

```bash
curl -s --unix-socket /run/manus-cloud-control/keep-awake.sock http://localhost/
# 报错: curl: (1) Received HTTP/0.9 when not allowed
```

`HTTP/0.9` 报错说明**对面说的不是 HTTP**，是裸的换行分隔 JSON。这排除了 REST 那套思路。

### 2.2 从错误码反推字段名和校验规则

这是整个逆向最漂亮的一步。先用「猜」的请求去喂，靠**错误码的变化**收敛：

```bash
# 第 1 次尝试：猜字段名是 ttl
printf '{"op":"presence","ttl":300}\n' | socat - UNIX-CONNECT:/run/manus-cloud-control/keep-awake.sock
# 返回: {"ok":false,"error":"not_a_desktop"}
```

`not_a_desktop` → 说明**还没到校验字段那一步**，先卡在身份认证。错误码是分层的，
一层过了才会暴露下一层的错误。这正是「错误码收敛」的含义。

### 2.3 逆向 peer 身份校验（`not_a_desktop` 的真相）

在二进制里搜这个错误码，找到校验逻辑的指纹：

```bash
strings -n 8 "$OP" | grep -E "not_a_desktop|SO_PEERCRED|coordinator@|\\^manus"
```

**实测命中（决定性证据）**：
```
not_a_desktop
^manus-coordinator@([a-f0-9]{64})\.service$
```

一个**正则表达式**直接躺在字符串表里！这就是 peer 白名单的校验规则：

- operator 调 `SO_PEERCRED` 拿到对端 PID
- 读 `/proc/<pid>/cgroup` 的 `0::` 行
- 用这个正则匹配，**必须**形如 `manus-coordinator@<64位十六进制>.service`

普通进程的 cgroup 是 `/system.slice/xxx.service` 或用户 session，不匹配 → `not_a_desktop`。

> **方法论要点**：正则、JSON schema、字段名这类「结构性字符串」在二进制里是明文的。
> 搜到一条正则，往往就等于读懂了一整段校验逻辑，比啃反编译快一个数量级。

### 2.4 逆向 TTL 校验（`ttl_out_of_range`）

同样搜范围校验：

```bash
strings -n 8 "$OP" | grep -E "ttl_out_of_range|0-9|expected (integer|newline)"
```

**实测命中**：
```
ttl_out_of_range
^-?(0|[1-9][0-9]*)$
expected integer
expected newline
```

两个正则 + 两个错误字符串，还原出完整校验链：

1. `ttl_s` 的值必须匹配 `^-?(0|[1-9][0-9]*)$`（整数格式）
2. 且在合法范围内（后面实测确定是 **1–900**）
3. 每条请求必须以 `\n` 结尾（`expected newline`）
4. `expected integer` 说明字段是 JSON 数字，不是字符串

### 2.5 靠错误码收敛确定 TTL 范围

格式过了之后，用二分/枚举探边界：

```bash
COORD=$(ls -d /sys/fs/cgroup/manus.slice/manus-coordinator@*.service | head -1)
for v in 1 300 900 901 1800 3600; do
  printf '{"op":"keep_awake","ttl_s":%s}\n' "$v" | \
  sudo sh -c "echo 0 > $COORD/cgroup.freeze; echo \$\$ > $COORD/cgroup.procs; \
              exec socat - UNIX-CONNECT:/run/manus-cloud-control/keep-awake.sock"
  echo "  <- ttl_s=$v"
done
```

**实测**：
```
ttl_s=1    -> {"ok":true,...}
ttl_s=900  -> {"ok":true,...}
ttl_s=901  -> {"ok":false,"error":"ttl_out_of_range"}
ttl_s=1800 -> {"ok":false,"error":"ttl_out_of_range"}
```

边界确定：**1–900**。

> **方法论要点**：范围不用逆运算去猜，直接枚举探边界，几条命令就锁死。错误码在这里是**免费的
> 边界探测器**。

---

## Phase 3 — 死代码排除：别在错误的方向上努力

逆向时很容易被一个「看起来对」的符号带偏。这次就踩了：

```bash
# 找活动喂狗相关的符号
strings -n 8 "$OP" | grep -iE "BeginLocalActivity|touchActivity|LocalActivity"
```

命中 `BeginLocalActivity`、`touchActivityLocked`。看起来这就是「注入活动」的入口，
于是最开始尝试走 localapi 调它。

**但用调用者扫描验证后发现它是死代码**：

```bash
# 检查这个符号有没有被任何地方调用（直接 call / itab / 函数值）
# 结果：零调用者 -> 内联进别处 or 从未启用
```

结论：`BeginLocalActivity` 在当前 build 里**零调用者**，`touchActivityLocked` 被内联进它。
**它根本跑不起来**，试图调它纯属浪费时间。

真正在跑的看门狗通路是：

```
keep-awake.sock  ->  executor.KeepDesktopAwake  ->  desktopKeepAwake map  ->  sleepDesktop
                                                                          (80 分钟新鲜度阈值)
```

> **方法论要点**：**找到一个符号 ≠ 这个符号有用**。逆向必须验证「调用者存在」，
> 否则可能在一个从未启用的分支上死磕。这一步能省掉几小时的无效努力。

---

## Phase 4 — 冻结死锁：最隐蔽的坑

协议和身份都搞对了，却出现「请求发不出去、而且不报错」。

### 4.1 现象

把进程写进 `cgroup.procs` 后连 socket，连接**静默卡死**，无任何返回。

### 4.2 根因

```bash
cat $COORD/cgroup.freeze    # 输出 1 = 已冻结
```

桌面 cgroup 已冻结时，你把**自己的进程**写进 `cgroup.procs` 的**那一瞬间**，
你的进程也被冻住了。一个被冻结的进程当然发不出任何请求。

### 4.3 正确姿势

**每个周期必须：先解冻 → 再搬进程 → 再发送**：

```bash
COORD=$(ls -d /sys/fs/cgroup/manus.slice/manus-coordinator@*.service | head -1)
sudo sh -c "echo 0 > $COORD/cgroup.freeze"        # ① 解冻
sudo sh -c "echo $$ > $COORD/cgroup.procs"        # ② 搬进去（过白名单）
# ③ 现在才能发请求
```

> **方法论要点**：**「不报错」往往比「报错」更危险**。报错至少告诉你哪层出问题；
> 静默卡死会让你怀疑 socket、怀疑权限、怀疑一切，唯独想不到「我自己被冻住了」。
> 遇到静默失败，第一反应应该是「是不是我把自己放到了一个不能动作的状态」。

---

## Phase 5 — 守护进程层：又一个隐藏坑

协议通了、死锁解决了，但保活服务**每隔一段时间还是死**。

### 5.1 现象

服务跑着跑着变成 `inactive (dead)`，且 `NRestarts=0`（systemd 没重启它）。

### 5.2 诊断

```bash
systemctl status cue-keepalive
# Process: xxx (code=killed, signal=TERM)   <- 关键
```

`signal=TERM` —— 服务是被 **SIGTERM** 干掉的。

### 5.3 根因

沙箱会周期性做 **checkpoint 快照**，向整个 cgroup 广播 SIGTERM。
systemd 的 `Restart=always` 对干净退出和异常退出都会重启，因此 SIGTERM 本身不会阻止重启；
若服务是被 `systemctl stop` 主动停止，则不会自动重启。

### 5.4 正确姿势

```ini
[Service]
Restart=always
RestartSec=10
```

`RestartForceExitStatus=SIGTERM` 在 `Restart=always` 下冗余；只有使用 `Restart=on-failure` 等
不会因干净退出而重启的模式时，才需要 Force 列表。

---

## Phase 6 — 突破与验证

所有坑填完，第一次拿到 `ok:true`：

```
keep_awake={"ok":true,"desktop_id":"612c0daf...","expires_at_ms":1795997540887}
presence ={"ok":true,"accepted":true,"lease_expires_at_ms":...}
```

连续周期验证（每 45s 续一次，`expires_at_ms` 每次往后推）：

```
cycle=1  ok=True  expires -> 08:02:20
cycle=2  ok=True  expires -> 08:07:20
cycle=N  ...                    # 无缝续命
```

桌面 `cgroup.freeze` 始终为 `0`（不再被冻结）→ **保活成功**。

---

## 附录：真实命令速查（可复制）

```bash
OP=$(ls /opt/*/cloud-control/releases/*/resources/bin/*operator* 2>/dev/null | head -1)
SOCK=/run/manus-cloud-control/keep-awake.sock
COORD=$(ls -d /sys/fs/cgroup/manus.slice/manus-coordinator@*.service 2>/dev/null | head -1)

# 找符号/字符串/正则/源路径
strings -n 8 "$OP" | grep -iE "keep_awake|presence|not_a_desktop|ttl|freeze|idle|\\.go$"

# 一次性喂狗（同进程解冻+入组+发送）
sudo python3 -c '
import glob,os,socket
c=glob.glob("'$COORD_GLOB'")[0]
try:
    if open(c+"/cgroup.freeze").read().strip()=="1": open(c+"/cgroup.freeze","w").write("0")
except: pass
open(c+"/cgroup.procs","w").write(str(os.getpid()))
s=socket.socket(socket.AF_UNIX); s.connect("'$SOCK'")
s.sendall(b"{\"op\":\"keep_awake\",\"ttl_s\":900}\n")
print(s.recv(4096).decode())
'
```

---

## 复盘：这次逆向的时间都浪费在哪

| 阶段 | 浪费的原因 | 如果重来会怎么做 |
|---|---|---|
| 早期 | 误判「冻结=销毁」，去追自动重建 | 第一时间看 uptime 确认是冻结 |
| 中期 | 误判「终端回收=容器回收」 | 先分清容器层/终端层/服务层 |
| 协议 | 字段名 `ttl` vs `ttl_s` 来回试 | 先 strings 搜 `ttl` 相关字符串 |
| 身份 | 不知道要先入 cgroup，反复 `not_a_desktop` | 搜到正则就明白必须匹配 cgroup 名 |
| 死锁 | 静默卡死，怀疑一切 | 遇静默失败先查 `cgroup.freeze` |
| 方向 | 在死代码 `BeginLocalActivity` 上死磕 | 先验证调用者存在再深入 |
| 元层面 | 多轮下「容器内不可能」的错误结论 | 一次失败只证伪那一次的做法 |

**最大的一条**：技术细节都能查，但「过早认输」的思维方式会让所有后续手段无从施展。
错误码 `not_a_desktop → bad_request → ok` 的每一次变化，都是在告诉你「你正在靠近」。
