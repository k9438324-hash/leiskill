# leiskill

[![Version](https://img.shields.io/badge/version-1.0.0-2563EB)](VERSION)

> 本次更新：重构为 `/leiskill` 与 `/jj` 双技能架构，`/leiskill` 集齐 12 个零依赖思考、决策与个人重建模块，支持豆包及主流 AI 客户端直接使用。

## leiskill 是什么

`leiskill` 是 lei 制作的中文 AI Skills 工具箱，只包含 **2 个核心 Skill**。安装到豆包、WorkBuddy、Antigravity、Claude Code、Codex、Cursor 等支持 Skills 的 Agent 后，可以在对话里直接使用；其中 `/leiskill` 全部 12 个模块均为零依赖纯对话能力，在豆包手机端（普通模式/工作模式）、DeepSeek、ChatGPT 等客户端里也可以直接复制正文开聊。

Skill 是一套写给 Agent 的做事方法。装好 `leiskill` 后，你可以让 Agent：

- 从情绪、大词和模糊困惑里剥离事实与隐含前提，找出真正卡住你的那一个问题
- 通过童年心流、顽固缺点、能量审计和嫉妒线索，区分「擅长但耗电的伪优势」与真正回血的底层天赋，输出《个人天赋使用说明书》
- 用斯坦福人生设计方法给健康、工作、娱乐、爱打分，切分重力问题与可设计真问题，生成三个五年奥德赛计划与《个人人生设计蓝图》
- 用双层解释、反向拆解、纵横分析、事实核查、专家会诊、第一性原理、跨领域借解、双向钢人论证和最小实验，把复杂问题拆透并落成明天就能试的一步
- 把带时间码的 SRT 和本地素材先做原话审稿与切点确认，再生成 60fps 独立可编辑的剪映草稿
- 按新闻编辑风制作 3:4（1080×1440）60fps 口播短视频，批量生成极简复古宋体 3:4 封面，把手机截屏排成带抖音防遮挡安全区的极简相纸卡片

---

## 快速开始

### 第 1 步：安装

在终端运行：

```bash
npx -y skills add k9438324-hash/leiskill -g --all
```

只装到单个 Agent、在豆包手机端/网页 AI 里直接使用，或安装 Windows 本地剪映运行环境，见下文 [安装详情](#安装详情)。

### 第 2 步：把问题交给 `/leiskill`，或把素材交给 `/jj`

在 Agent 对话框输入 `/leiskill` 或 `/jj`，后面直接写上你的现状、问题或本地素材路径。信息不完整也可以：

```text
/leiskill 我在两个方案之间犹豫不决：继续接甲方单子保现金流，还是离职半年专心做个人产品。帮我做一次双向钢人论证。
```

```text
/jj 我有带时间码的 SRT 和本地素材，想剪成约 2 分半。先给删留建议，确认后生成 60fps 独立剪映草稿。
字幕：本机 SRT 路径
素材：本机素材目录
```

第一次使用，也可以只输入 `/leiskill`，让助手展示模块清单后选一个起点直接开始。

### 第 3 步：在同一个对话里继续

收到追问、诊断、论证或切点审阅表后，直接回复事实、感受、确认意见或修改要求，不用重新输入命令。换一个新目标或新视频时，新开对话再输入一次即可。

---

## `/leiskill` 与 `/jj` 怎样工作

仓库把「想清楚」和「做出来」拆成两个边界清晰的入口，不要求用户记一堆零散命令。

常见用法有 4 种：

- **只用一个模块**：想搞懂新概念用双层解释；怀疑一段话真假用事实核查；两个选项僵住用双向钢人论证；迟迟不动手用最小实验。
- **按顺序串联个人重建闭环**：先用破内耗问诊找到真问题 → 再用天赋挖掘画出能量地图与 30 天实验 → 最后用人生设计拉出三条五年奥德赛路径。
- **从思考切到创作表达**：想清楚定位与观点后，切到 `/jj`，用极简封面（`fm`）、截屏相纸卡片（`jp`）、新闻编辑风口播（`cz`）或 SRT 剪映粗剪（`jj`）稳定出片。
- **环境先查再干**：首次在 Windows 上跑剪映粗剪或依赖报错时，让 `/jj` 运行只读环境检查（`doctor.py`），逐项报出缺失项，不盲目改动原工程。

---

## 全部 Skill 与内置模块

### 1. `/leiskill` — 思考、天赋与人生设计（12 个零依赖模块）

#### 自我重建与人生设计

| 模块 | 用途 | 交付物 |
| :--- | :--- | :--- |
| [`/leiskill`](skills/leiskill/SKILL.md) | 零依赖总入口，按你的问题自动匹配下面 12 个模块 | 自动分流与全流程推进 |
| └ [破内耗问诊（sgld）](skills/leiskill/references/sgld.md) | 最多 6 轮苏格拉底式单问问诊，剥离情绪、大词与未验证前提 | 6 项真问题诊断 + 确认后的判断与下一步 |
| └ [深度天赋挖掘（tf）](skills/leiskill/references/tf.md) | 最多 10 轮追问童年心流、顽固缺点、无意识胜任区、能量审计与嫉妒线索 | 万字级《个人天赋使用说明书》+ 30 天实验 |
| └ [斯坦福人生设计（rssj）](skills/leiskill/references/rssj.md) | 6～9 轮单问对话，完成四维仪表盘、重力问题切分与指南针校准 | 三个五年奥德赛计划 + 《个人人生设计蓝图》 |

#### 深度思考、研究与决策

| 模块 | 用途 | 解决什么问题 |
| :--- | :--- | :--- |
| └ [双层解释法](skills/leiskill/references/double-layer-explain.md) | 同一概念同时给小白类比与专业机制，附术语对照、易错点与 3 个自检题 | 我是真懂了，还是只好像懂了 |
| └ [反向拆解](skills/leiskill/references/reverse-engineering.md) | 从优秀产品、网页、方案或作品中还原结构、关键选择与完成标准 | 哪些规律可以迁移，哪些只适合这个案例 |
| └ [纵横分析法](skills/leiskill/references/vertical-horizontal-analysis.md) | 纵看演化路径、横看竞品差异，交叉推导未来 3 条路径与预警信号 | 如何快速建立可追溯的深度研究框架 |
| └ [事实核查](skills/leiskill/references/fact-check.md) | 拆分事实/结论/价值判断，五级标定可信度并排查推理漏洞 | 这件事究竟能不能信、能信到什么程度 |
| └ [专家会诊](skills/leiskill/references/expert-panel.md) | 组建 3 种真正互补的视角分别作答、互相质疑并综合风险与退出条件 | 真正的信息与分歧藏在哪里 |
| └ [第一性原理](skills/leiskill/references/first-principles.md) | 拆回基本事实、未验证假设、真目标与约束，放下惯例重新推导路径 | 眼前方案是在修补表面，还是回到本质 |
| └ [跨领域借解](skills/leiskill/references/cross-domain-analogy.md) | 剥掉行业术语抽象成底层结构，从历史与 3 个远距离领域借来可迁移机制 | 别的行业是否早已有成熟解法 |
| └ [双向钢人论证](skills/leiskill/references/steelman-debate.md) | 同时把两个方向说到最强，找真分歧与关键变量，问 1 题后再决断 | 两边都有道理时，究竟该选哪一个 |
| └ [最小实验替代空想](skills/leiskill/references/minimal-experiment.md) | 锁定最关键假设，设计低成本可逆短期实验、继续/停止指标与明日动作 | 如何用现实反馈替代纸上空想 |

### 2. `/jj` — 视频与视觉生产工作台（5 个生产模块）

| 模块 | 用途 | 交付物 |
| :--- | :--- | :--- |
| [`/jj`](skills/jj/SKILL.md) | 一站式内容与视觉生产总入口，按素材类型自动进入对应模式 | 可验收的草稿、成片、封面或卡片 |
| └ [SRT 审稿与剪映粗剪](skills/jj/references/srt-review.md) | 对带时间码 SRT 做原话与删留审阅，人工确认后再精裁锁定 | 原始时间码审阅表 + 独立 60fps 剪映草稿 |
| └ [新闻编辑风口播制片（cz）](skills/jj/references/cz-editorial-workflow.md) | 3:4（1080×1440）60fps 口播精剪、安全区画中画、音轨与关键帧校验 | 可发布口播成片 + 同风格封面 + 四平台标题 |
| └ [极简复古宋体封面（fm）](skills/jj/references/fm-minimal-cover.md) | 自动去黑边、感知亮度自适应压暗、纤细宋体居中排版与单字暖黄高亮 | 1080×1440 统一风格抖音封面与 3 列预览图 |
| └ [极简相纸卡片排版（jp）](skills/jj/references/jp-minimal-cards.md) | 黄金分割与斐波那契留白、自动去状态栏与滚动条、抖音防遮挡安全区 | 1080×1440 极简图文单卡/双图拼合与预览图 |
| └ [只读环境检查](skills/jj/references/install.md) | 检查 Python、FFmpeg、内置审稿脚本与剪映专业版运行环境 | 逐项检查结果与缺失依赖清单 |

---

## 安装详情

> 终端命令请在命令行工具中运行，不要当作普通聊天消息发给无终端权限的网页 AI。

### Skills CLI（支持 Skills 的客户端通用）

```bash
npx -y skills add k9438324-hash/leiskill -g --all
```

`-g` 表示全局安装，`--all` 表示安装到 Skills CLI 识别到的所有 Agent。只想装到某一个 Agent 时，删掉 `--all` 按提示选择即可。

### 在豆包（含手机端普通模式 / 工作模式）及 DeepSeek / ChatGPT 里使用

- **使用 `/leiskill`（全部 12 个模块零门槛可用）**：
  1. 点开上面表格中任意模块的文档链接；
  2. 复制正文直接发给豆包（手机端/电脑端、普通模式或工作模式均可）、DeepSeek 或 ChatGPT，也可以把正文粘进豆包自定义智能体设定里长期复用；
  3. 手机上直接语音输入一问一答推进，聊完后让豆包工作模式直接整理成完整文档导出。
- **关于 `/jj`**：剪映粗剪依赖 Windows 本地剪映专业版与硬盘素材，仅适合电脑端运行；手机端豆包无法直接操作你电脑里的剪映工程。

### Windows 本地剪映运行环境（仅 `/jj` 剪映粗剪需要）

如果你只用 `/leiskill`，**无需执行此步**。只有在 Windows 上需要用 `/jj` 生成独立剪映草稿时，才运行安装器准备隔离 Python、FFmpeg 与 `pyJianYingDraft` 环境（剪映专业版需提前安装并打开一次）：

```powershell
irm https://raw.githubusercontent.com/k9438324-hash/leiskill/main/install.ps1 | iex
```

详细路径、备份与排障见 [安装与排障](docs/安装与排障.md) · [下载 ZIP](https://github.com/k9438324-hash/leiskill/archive/refs/heads/main.zip)

---

## 更多用法

### 直接调用具体模块

```text
/leiskill 用第一性原理帮我拆一下：为什么我每天列很满的计划表，最后却一件事都没做成？
```

```text
/leiskill 帮我事实核查下面这段行业结论，告诉我哪些能信、漏洞在哪：【粘贴内容】
```

```text
/jj 帮我把桌面这 5 张跑步数据截屏排成抖音 3:4 极简相纸卡片，避开右侧点赞栏。
```

### 提问时附上这些信息，结果会更准确

- **使用 `/leiskill` 时**：尽量附上具体发生过的事实、现实约束（时间、资金、底线）或待核查原文，不要只给模糊大词。
- **使用 `/jj` 时**：直接给出本机明确路径（SRT、素材目录、截图或原片路径）和目标时长或发布平台。

---

## 推荐搭配生态

本仓库坚持只收录独立整理的技能正文，不复制任何第三方 Skill 源码或知识库。

如果你跑完 `/leiskill` 找准方向后，还需要进一步的**商业模式诊断、对标筛选、内容共鸣分析或文案改稿**，推荐配合安装官方开源生态：

- **[dontbesilent2025/dbskill](https://github.com/dontbesilent2025/dbskill)**：商业与内容诊断工具箱（`/jj` 中的新闻编辑风口播流程会在检测到本机已安装 `/dbs` 时自动联动前后审查，未安装时自动跳过）。
  ```bash
  npx -y skills add dontbesilent2025/dbskill -g --all
  ```

---

## 边界、文档与维护

- **能力边界**：`/leiskill` 不做临床心理治疗、医学诊断、玄学测算（MBTI/星座/八字）或一次性简历代写；`/jj` 不覆盖原剪映工程与原始素材，不自动上传或发布到任何社交平台。
- **文档与排障**：
  - [新手入门](docs/新手入门.md)
  - [安装与排障](docs/安装与排障.md)
  - [架构与交接](docs/架构与交接.md)
  - [审稿来源与验证边界](docs/审稿来源.md)
  - [更新记录](CHANGELOG.md)
  - [提交问题或建议](https://github.com/k9438324-hash/leiskill/issues)

## 来源与致谢

- [dontbesilent2025/dbskill](https://github.com/dontbesilent2025/dbskill)：参考统一入口、交接说明、目录与校验的组织方式；不复制其技能正文或知识库。
- `@数字生命卡兹克`：`/leiskill` 中的深度天赋挖掘与 9 个通用思考决策模块整理参考了其公开分享的 Prompt 框架思路，并按 Skill 规范补充了边界与停止条件。
- [vercel-labs/skills](https://github.com/vercel-labs/skills)：跨客户端技能安装工具。
- [aoguai/pyJianYingDraft](https://github.com/aoguai/pyJianYingDraft)：独立安装的剪映草稿依赖。
