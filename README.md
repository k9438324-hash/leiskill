# leiskill

**先看清自己，再把实话拍成作品。**

[![Version](https://img.shields.io/badge/version-1.0.0-2563EB)](VERSION)

一套开源免费、克制且极简的个人 AI 技能包，只做两件事：
1. **`/leiskill`**（零依赖，任何 AI 都能跑）：帮你撕掉情绪与假努力，挖出底层天赋，设计未来五年的可行路径。
2. **`/jj`**（内容与视觉生产工作台）：把你的真实思考，用极简审美做成口播短视频、3:4 复古宋体封面、相纸图文卡片与 60fps 剪映草稿。

---

## 只有 2 个技能，零冗余

| 技能 | 定位 | 内置模块 | 运行门槛 |
| :--- | :--- | :--- | :--- |
| [**`/leiskill`**](skills/leiskill/SKILL.md) | **清醒、天赋与人生设计** | ① 破内耗苏格拉底问诊（sgld）<br>② 深度天赋挖掘与能量审计（tf）<br>③ 斯坦福人生设计术（rssj） | **0 依赖**，支持 Skills 的客户端或纯对话均可直接运行 |
| [**`/jj`**](skills/jj/SKILL.md) | **视频与视觉生产工作台** | ① SRT 审稿与 60fps 剪映草稿（jj）<br>② 新闻编辑风 3:4 口播制片（cz）<br>③ 极简 3:4 复古宋体封面（fm）<br>④ 极简相纸卡片截屏排版（jp）<br>⑤ 本地只读环境检查（doctor） | 按需依赖 Python / FFmpeg / 剪映专业版（封面与图文仅需基础 Python + Pillow） |

---

## 快速开始

### 方式一：一键安装全部技能（推荐，全平台通用）

```bash
npx -y skills add k9438324-hash/leiskill -g --all
```

安装完成后重启或刷新你的 AI 客户端（Antigravity、Claude Code、Codex、Cursor 等），新开对话直接输入：
- **`/leiskill`** — 开始破内耗问诊、挖出隐藏天赋，或设计未来五年人生蓝图。
- **`/jj`** — 处理 SRT 剪映粗剪、新闻编辑风口播制片、极简 3:4 封面或截屏相纸排版。

### 方式二：零门槛直接用（不装 CLI 也能跑 `/leiskill`）

不想折腾命令行？直接点开下面三个核心大纲文件，复制发给你正在使用的任意 AI 即可开聊：
- 脑子一团乱、陷入关系或决策内耗 → [破内耗苏格拉底问诊（sgld）](skills/leiskill/references/sgld.md)
- 怀疑自己没天赋、不知道做什么回血 → [深度天赋挖掘机（tf）](skills/leiskill/references/tf.md)
- 想看清现状仪表盘、规划未来五年路 → [斯坦福人生设计术（rssj）](skills/leiskill/references/rssj.md)

### 方式三：Windows 本地剪映剪辑环境安装（仅 `/jj` 剪映粗剪需要）

如果你只用 `/leiskill` 做个人探索，**完全不需要这一步**。
只有在 Windows 上需要用 `/jj` 生成独立 60fps 剪映草稿时，才运行仓库自带安装器准备隔离 Python、FFmpeg 与 `pyJianYingDraft` 环境：

```powershell
irm https://raw.githubusercontent.com/k9438324-hash/leiskill/main/install.ps1 | iex
```

详细排障见 [安装与排障](docs/安装与排障.md) · [下载 ZIP](https://github.com/k9438324-hash/leiskill/archive/refs/heads/main.zip)

---

## 推荐搭配生态（不搬运源码，按需另行安装）

本仓库坚持只收录 100% 自研与独立编写的技能正文，不复制任何第三方 Skill 源码。如果你在跑完 `/leiskill` 找准方向后，还需要进一步的**商业模式诊断、内容传播分析、开头与流畅度审查或文案改稿**，推荐配合安装官方开源生态：

- **[dontbesilent2025/dbskill](https://github.com/dontbesilent2025/dbskill)**：商业与内容诊断工具箱（`/jj` 中的新闻编辑风口播流程支持在检测到本机已安装 `/dbs` 时自动联动，未安装时自动跳过）。
  ```bash
  npx -y skills add dontbesilent2025/dbskill -g --all
  ```

---

## 架构、文档与验收

- **双技能硬约束**：仓库通过 `tools/validate.py` 与 `tests/` 持续校验目录一致、无本机绝对路径、无私密凭证、链接全部有效。
- **能力与边界**：
  - `/leiskill` 不替代临床心理治疗、医学诊断或玄学测算；
  - `/jj` 不覆盖原剪映工程或原始素材，不自动上传或发布到任何社交平台。
- 参考文档：[新手入门](docs/新手入门.md) · [安装与排障](docs/安装与排障.md) · [架构与交接](docs/架构与交接.md) · [审稿来源](docs/审稿来源.md) · [更新记录](CHANGELOG.md)

## 来源与致谢

- [dontbesilent2025/dbskill](https://github.com/dontbesilent2025/dbskill)：参考统一入口、交接说明、目录与校验的组织方式；不复制其技能正文或知识库。
- [vercel-labs/skills](https://github.com/vercel-labs/skills)：跨客户端技能安装工具。
- [aoguai/pyJianYingDraft](https://github.com/aoguai/pyJianYingDraft)：独立安装的剪映草稿依赖。
