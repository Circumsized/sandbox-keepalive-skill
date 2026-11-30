# sandbox-keepalive-skill

> 一个可复用的 **Hermes Agent skill**：教 AI 如何**逆向任意沙箱 / 云桌面平台的回收机制**，
> 并在**容器内**构建自愈的保活守护进程 —— 让闲置的服务保持 7×24 在线，无需外部查看者（viewer）。

这不是一段针对某平台的脚本，而是一套**可迁移的方法论**。它已在 Manus 长时沙箱
（Cloud Computer / long-desktop）上完整验证并跑通，但方法适用于任何
「用 cgroup 冻结闲置容器 + 暴露内部控制 socket」的平台。

配套的平台案例实现（Manus / Cue）见 [cue-keepalive](https://github.com/Circumsized/cue-keepalive)。

---

## v2.0：精细化 / 专业化 / 系统化重构

本版本把 skill 重组为**四层结构**，并对两类读者同时优化：

| 层 | 内容 | 服务对象 |
|---|---|---|
| 方法论层 | 核心悖论、科学闭环（观察→假设→预测→可证伪测试→修正）、两张决策树 | agent 的思维模型 |
| 系统层 | 全景图、三类回收机制对比（冻结/回收/checkpoint-SIGTERM）、组件职责、保活四要素 | agent 的系统理解 |
| 操作层 | Phase 0–6 原子步骤，每步含前置条件/耗时/自包含命令/分支映射/失败回退 | agent 直接照做 |
| 参考层 | 工具链 + `references/REFERENCES.md`（30+ 条真实技术来源，按美国/中国/俄罗斯分地区） | 深度查阅 |

**Agent 原生优化**：每个步骤是单条可执行命令；探测用脚本（`scripts/ka_probe.py`，
输出结构化 JSON + PASS/FAIL + 确定性下一步）而非文字描述；「如果看到 X → 执行 Y」
的确定性映射贯穿全文。

**HCI 交互优化**：开头「5 分钟快速开始」+ 导航表 + 白话术语表 + 风险等级标注
（🟢🟡🟠🔴）+ 用户可自检的成功信号表。

## 目录结构

```
sandbox-keepalive-skill/
├── SKILL.md                      # skill 本体（四层结构 + HCI 快速开始）
├── README.md                     # 本文件
├── references/
│   └── REFERENCES.md             # 专业技术参考（美/中/俄三地 + 知名专业人士）
├── scripts/
│   └── ka_probe.py               # 控制 socket 探测脚本（JSON 输出，已实测）
└── LICENSE                       # MIT
```

## 五分钟体验

```bash
# 在目标沙箱内：自动发现控制 socket 并结构化探测
python3 scripts/ka_probe.py --discover-only
python3 scripts/ka_probe.py
```

输出 `verdict_overall: PASS` 即协议已通；`IDENTITY_BLOCKED` 表示只差 peer 身份
（加入桌面 cgroup，注意先解冻）——每一步该做什么，脚本的 `next` 字段会直接告诉你。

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
观察（journalctl 看真实事件）→ 假设（给机制命名）→ 预测 → 可证伪测试 → 修正。

> 关键心法：**错误码的变化就是收敛信号**。`not_a_desktop → bad_request → ok`
> 说明你正一步步逼近正确答案。每个「它返回了错误」都是数据，不是失败。

### 经典陷阱

- **冻结死锁**：桌面 cgroup 已冻结时，把自己的进程写进 `cgroup.procs` 会**立刻被冻住**、
  根本发不出请求 → 每个周期必须**先解冻**
- **checkpoint SIGTERM**：沙箱周期性做快照会给整个 cgroup 发 SIGTERM，而
  `Restart=always` **不把 SIGTERM 当失败** → 守护进程每次快照后就躺平。
  解法：`RestartForceExitStatus=SIGTERM`

## 安装为 Hermes skill

把这个目录放进 Hermes 的 skills 目录：

```bash
cp -r . <your-hermes-home>/skills/software-development/sandbox-keepalive/
```

之后对 AI 说「沙箱被冻结」「服务器掉线」「保活」「keepalive」等，skill 会自动加载。

## 免责声明

逆向并规避平台的空闲回收策略可能违反服务条款。仅用于个人学习研究，
或你拥有充分授权的环境。使用者需自行承担账号受限、封禁等风险。

## License

MIT
