# sandbox-keepalive-skill

> 一个可复用的 **Hermes Agent skill**：教 AI 如何**逆向任意沙箱 / 云桌面平台的回收机制**，
> 并在**容器内**构建自愈的保活守护进程 —— 让闲置的服务保持 7×24 在线，无需外部查看者（viewer）。

这不是一段针对某平台的脚本，而是一套**可迁移的方法论**。它已在 Manus 长时沙箱
（Cloud Computer / long-desktop）上完整验证并跑通，但方法适用于任何
「用 cgroup 冻结闲置容器 + 暴露内部控制 socket」的平台。

配套的平台案例实现（Manus / Cue）见 [cue-keepalive](https://github.com/Circumsized/cue-keepalive)。

---

## 它沉淀的是什么

skill 教给 AI 的是一套**思维方式和工作流**，而不是硬编码的答案：

### 核心悖论（最重要的洞察）

保活守护进程运行在**它所要保护的那个会被冻结的单元里**。如果平台冻结整个 cgroup，
守护进程会和它一起被冻结 —— 那「从容器内保活」岂不是逻辑上不可能？

这正是大多数人卡住几小时的地方。**破解思路**：平台几乎总会暴露一个**内部控制 socket**，
只要用正确的协议和身份去喂它，就能在冻结决策触发**之前**告诉 supervisor「这个桌面还活跃」。
你不是在和冻结器对抗，而是在按平台**自己的「保持唤醒」按钮**。

### 科学方法论闭环

不要在第一次失败后就下「容器内做不到」的结论。循环推进：

1. **观察**：用 journalctl 看真实的回收事件（是 freeze？SIGTERM？还是 idle-reclaim？）
2. **假设**：给机制命名（`cgroup.freeze` vs `owner-idle-reclaim` vs `checkpoint-SIGTERM`，它们是不同的、需要不同解法）
3. **预测**：若假设成立，某信号应出现在某日志里
4. **测试**：读日志 / 探 socket，拿到可证伪的 yes/no
5. **修正**：字段名错了、peer cgroup 不对、冻结了发不出去 —— 每次失败都缩小范围

> 关键心法：**错误码的变化就是收敛信号**。`not_a_desktop → bad_request → ok`
> 说明你正一步步逼近正确答案。每个「它返回了错误」都是数据，不是失败。

### 专业工具链

`strings` 逆向二进制找协议与阈值 · `journalctl` 看真实事件（而非你的假设）·
探测 unix JSON socket · 操作 `cgroup.procs` / `cgroup.freeze` · 部署自愈 systemd 服务

### 经典陷阱

- **冻结死锁**：桌面 cgroup 已冻结时，把自己的进程写进去会**立刻被冻住**、根本发不出请求 → 每个周期必须**先解冻**
- **checkpoint SIGTERM**：沙箱周期性做快照会给整个 cgroup 发 SIGTERM，而 `Restart=always` **不把 SIGTERM 当失败** → 守护进程每次快照后就躺平。解法：`RestartForceExitStatus=SIGTERM`

### 失败签名对照表 + 交付清单

把每个错误码（`not_a_desktop` / `bad_request` / `ttl_out_of_range` …）映射到具体含义，
以及一份「做到哪几条才算真正打通」的验收清单。

---

## 安装为 Hermes skill

把这个目录放进 Hermes 的 skills 目录：

```bash
cp -r . <your-hermes-home>/skills/software-development/sandbox-keepalive/
```

之后对 AI 说「沙箱被冻结」「服务器掉线」「保活」「keepalive」等，skill 会自动加载。

## 完整 SKILL.md

见 [SKILL.md](SKILL.md) —— 含完整的科学方法论、工具链命令、协议细节、陷阱与验收清单。

## 免责声明

逆向并规避平台的空闲回收策略可能违反服务条款。仅用于个人学习研究，
或你拥有充分授权的环境。使用者需自行承担账号受限、封禁等风险。

## License

MIT
