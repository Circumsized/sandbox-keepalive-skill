# cue-keepalive-skill

> 一个可复用的 **Hermes Agent skill**：教 AI 如何逆向沙箱平台的回收机制，并在容器内构建保活守护进程。
> 配套可运行的实现见 [cue-keepalive](https://github.com/Circumsized/cue-keepalive)。

这个 skill 沉淀的**不是一段脚本，而是一整套方法论**：

- **科学方法论**：观察 → 假设 → 预测 → 可证伪测试 → 修正 的闭环；强调「错误码变化（not_a_desktop → bad_request → ok）就是收敛信号」
- **核心悖论**：保活守护进程与被保护对象在同一个会被冻结的单元里——以及破解它的思路（不对抗冻结器，而是按平台自己的「保持唤醒」按钮）
- **专业工具链**：strings 逆向、journalctl 看真实事件、探测 unix JSON socket、cgroup.procs / freeze 操作
- **高频指令**：可直接复制的命令
- **经典陷阱**：冻结死锁（先解冻再搬进程）、checkpoint SIGTERM 不触发 Restart 的坑
- **失败签名对照表** + **交付清单**

## 安装为 Hermes skill

把这个目录放进 Hermes 的 skills 目录（或用 skill_manage 安装）：

```bash
cp -r SKILL.md <your-hermes-home>/skills/software-development/sandbox-keepalive/
```

之后对 AI 说「沙箱被冻结」「服务器掉线」「保活」等，skill 会自动加载。

## 免责声明

逆向并规避平台空闲回收策略可能违反服务条款。仅用于个人学习研究或你拥有充分授权的环境。
