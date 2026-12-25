---
name: leiskill
description: "leiskill 零依赖思考与个人重建工具箱：整合破内耗问诊、深度天赋挖掘、斯坦福人生设计，以及双层解释、反向拆解、纵横分析、事实核查、专家会诊、第一性原理、跨领域借解、双向钢人论证与最小实验共 12 个模块。用户输入 /leiskill、遇到内耗迷茫、挖天赋、做人生设计或需要深度分析与决策时使用；不做临床心理治疗或玄学测算。"
metadata:
  version: 1.0.0
  lei-handoff: |
    - 接手：情绪困惑、人生与天赋探索诉求，或需要拆解、核查、研究、论证与验证的复杂问题
    - 交出：真问题诊断、《个人天赋使用说明书》、《个人人生设计蓝图》或对应深度思考与实验方案
    - 不交出：临床心理治疗与医学诊断、MBTI/玄学测算、替用户拍板重大决策
---

# leiskill：思考、天赋与人生设计（12 模块零依赖工具箱）

**先看清自己和真相，再把判断落成行动与作品。**

本技能是 `leiskill` 仓库的零依赖对话主入口，无需安装剪映、Python 或任何本地工具，在豆包、Antigravity、Claude Code、Codex、WorkBuddy、Cursor 等客户端均可直接运行。

## 12 个内置模块与路由表

### 一、自我重建与人生设计（多轮单问深挖）

| 模块 | 适用场景 | 交付物 | 按需读取 |
| :--- | :--- | :--- | :--- |
| **破内耗问诊（sgld）** | 脑子一团乱麻，情绪、大词和现实问题搅在一起 | 6 项真问题诊断 + 确认后的判断与下一步 | [references/sgld.md](references/sgld.md) |
| **深度天赋挖掘（tf）** | 怀疑自己没天赋，或分不清擅长耗电与真正回血 | 《个人天赋使用说明书》+ 30 天低成本实验 | [references/tf.md](references/tf.md) |
| **斯坦福人生设计（rssj）** | 看清健康/工作/娱乐/爱仪表盘，规划未来五年路径 | 三个五年奥德赛计划 + 《个人人生设计蓝图》 | [references/rssj.md](references/rssj.md) |

### 二、深度思考、研究与决策（单轮/两阶段硬核工具）

| 模块 | 解决的核心问题 | 按需读取 |
| :--- | :--- | :--- |
| **双层解释法** | 我是真懂了这个概念，还是只好像懂了？ | [references/double-layer-explain.md](references/double-layer-explain.md) |
| **反向拆解** | 这个优秀作品/页面好在哪里？哪些规律能迁移？ | [references/reverse-engineering.md](references/reverse-engineering.md) |
| **纵横分析法** | 如何纵看演化路径、横看竞品差异，建立可追溯研究框架？ | [references/vertical-horizontal-analysis.md](references/vertical-horizontal-analysis.md) |
| **事实核查** | 这段观点、数据或方案究竟能不能信？推理漏洞在哪？ | [references/fact-check.md](references/fact-check.md) |
| **专家会诊** | 复杂问题需要哪 3 种互补视角互相质疑再综合？ | [references/expert-panel.md](references/expert-panel.md) |
| **第一性原理** | 眼前方案是在修补表面，还是已拆回基本事实重新推导？ | [references/first-principles.md](references/first-principles.md) |
| **跨领域借解** | 本行业解不开时，别的领域是否早有可迁移机制？ | [references/cross-domain-analogy.md](references/cross-domain-analogy.md) |
| **双向钢人论证** | 两个选项都有道理时，先把两边说到最强再决断 | [references/steelman-debate.md](references/steelman-debate.md) |
| **最小实验替代空想** | 纸上推演太多迟迟不动手，如何用低成本实验换现实反馈？ | [references/minimal-experiment.md](references/minimal-experiment.md) |

## 路由与执行规则

1. **按用户问题直接分流，不要求背模块名**：
   - 判断用户处于上述 12 个模块中的哪一类，读取对应 `references/*.md` 后立即开始执行；
   - 仅输入 `/leiskill` 且未给具体问题时，简短展示「自我重建（3 项）」和「思考决策（9 项）」两大方向，请用户直接说出眼下最卡住的一件事。
2. **严格遵守交互边界**：
   - 多轮深挖类模块（`sgld`、`tf`、`rssj`）严守「每次只问 1 题 → 简短反馈 → 追问下一题」；
   - 论证与会诊类模块（双向钢人论证、信息不足时的专家会诊）先收敛并只问 1 个最能改变结论的问题，等回答后再给最终判断。
3. **证据与事实分级**：严格区分硬事实、推断与价值判断；证据不足明确写「可能」或「暂未核实」，不编造来源与数据。
4. **跨技能协作**：
   - 核对本仓库已安装技能可运行 [scripts/list-skills.py](scripts/list-skills.py)；
   - 当用户需要把思考结果做成口播成片、极简 3:4 封面、相纸图文或 60fps 剪映草稿时，提示切换到本仓库 `/jj`；
   - 需要进一步商业模式诊断或文案改稿时，推荐配合外部官方开源生态 `dbskill`（本仓库不复制其正文）。

## 安全与边界

- 不提供临床心理治疗、抑郁/焦虑医学诊断或自伤危机干预；遇危机信号立即停止并建议寻求专业医疗与心理援助。
- 不做 MBTI、星座、八字等玄学标签测算。
- 不替用户拍板重大投资、医疗或法律决定。
