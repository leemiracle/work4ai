---
unit: card-p4b-zju-gui-agent-rl
title: P4b ZJU-REAL GUI-Agent 训练与评测线
type: card
source: projects/p4b-zju-gui-agent-rl.md
level: 工程
topics: [GUI agent, RL 训练, ZJU-REAL, GiGPO, 信用分配, hint 引导, GMSV, 决策模型, 评测基准, 技能内化, verl-agent]
related: [card-p4a-zju-agent-platforms, card-p5-cross-topic-synthesis, paper-qda-2611.23388]
---
# ZJU-REAL 组 26 仓「agent 该怎么练」全景卡（深读 3＋文档 15＋基准 8）
四冲程发动机图景：verl-agent 骨架×信用分配×探索引导蒸馏×评测部署。深读档三仓（ClawGUI/Agent-G2/decision-agents）带源码行锚，给做 agentic RL 与端侧部署的人当机制地图。

## 根本价值
解决「浙大 ZJU-REAL 生态（联合百度/阿里/蚂蚁/美团）在 GUI agent 训练线上都做了什么、机制如何互通」。独特之处：md5 对拍实证全族共享同一 RL 骨架、四条信用分配路线横向对齐、七维前沿版图归并 26 仓，且经主会话逐项独立复核。

## 关键结论
- 整条线是四冲程发动机：骨架（verl-agent 全族共享 rollout loop/environments/GiGPO）（L10）；信用分配四条路线（GiGPO 锚态分组/BEACON 里程碑切段/GraphGPO 图距离/Teacher 打分）（L11）；探索引导与蒸馏（GMSV/SDAR/SkillZero→AgentOPSD）（L12）；评测与部署（ClawGUI 锁进同一契约）（L13）。
- 骨架实证：`ClawGUI/clawgui-rl/gigpo/core_gigpo.py` 与 `Agent-G2/gigpo/core_gigpo.py` 逐字节相同（md5）（L10）；decision-agents 同形、diff 870 行但无 8 个前缀 runtime 只多 decision_bridge（L156、L265）。
- ClawGUI＝GUI-Agent 全栈框架（训练→评测→部署→技能进化，arXiv:2604.11784）（L27）；端到端产物 ClawGUI-2B 在 MobileWorld SR 17.1 vs baseline 11.1（L27）。
- 部署感知＝纯截图＋前台应用包名、无无障碍树（L42）；纯手机端执行通道＝Shizuku shell、Manifest 无任何 AccessibilityService（L53）；上下文预算是部署工程一等参数（图片历史按模型家族裁 1/3/5 张）（L43）。
- GiGPO advantage：锚态分组＋两层组内归一，合成 A=A_episode+step_advantage_w·A_step（L63）；不用 critic 拿到步级信用分配，代价是同任务必须并行采样 n 份（L63）。
- Agent-G2（EMNLP 2026）：GMSV 把引导深度建模成 N(μ_k,σ_k)，μ/σ 从已采 rollout 统计在线估计、零探针开销（L83）；主结果 ALFWorld 95.3%/98.4%（Qwen2.5-1.5B/7B）（L83）。
- hint 的物理实现＝前缀不是塞进 prompt 的文本，是把专家动作真在环境里执行到指定步（L91）；只贴 prompt 会让学生复读前缀而非恢复任务进度（L248）。
- decision-agents（arXiv:2611.17167）核心发现「演不好的决策模型可以教得好」（L135）；JEV 当 Teacher 把 Qwen2.5-1.5B 从 GRPO 72.8% 提到 82.9%（ALFWorld）（L135）。
- Judge 设计律：问「任务会不会成」导致轨迹内分数趋同，问「每步有没有贡献」才分开好坏步（L135、L250）；失败要显式建模、禁止静默折算成 0 分（L251）。
- 勘误钉版：GUI-G2 是独立论文 arXiv:2507.15846 非 ClawGUI 项目主页（L262）；GUI-G2（grounding 奖励）≠ Agent-G2（hint 引导 RL）不可合并引用（L263）。

## 去哪查
- L1-4 文头：证据口径三档（深读/文档/基准）
- L6-21 0 头部图景＋覆盖清单：四冲程发动机读法、26 仓三档清单
- L25-79 1 ClawGUI 深读卡：架构衔接（L29）／部署 loop（L38）／手机端 Shizuku（L51）／训练核心 GiGPO（L58）／评测（L67）／技能包（L71）／族内关系（L77）
- L81-131 2 Agent-G2 深读卡：同构（L85）／前缀重放（L89）／GMSV 数学（L100）／六 hint 目录（L111）／trapo 与 recipe（L123）
- L133-160 3 decision-agents 深读卡：类型契约与三用法（L137）／Teacher 桥（L146）／GraphGPO（L150）／同形分叉（L154）
- L162-189 4 文档档速写：15 仓按训练目标/推理期行为/数据上下文/领域能力分组
- L191-206 5 基准档表：8 仓表格＋GUI-G2 arXiv 同号核实（L206）
- L208-222 6 前沿版图：七能力维度 (a)-(g) 归并
- L224-241 7 横向对照表：深读三仓 × D1-D14
- L243-258 8 对 Agent 设计的启示：14 条
- L260-270 9 勘误与版本差：8 条
- L272-279 10 未覆盖项：vendored verl 内部/数据文件/清单外 4 仓未读
- L283-292 回执（工人）：26 仓/正文 17991 字/锚 152 处
- L294-311 验收记录（主会话）：md5 与 diff 独立复核＋就地更正 10 组明细

## 何时来查
- 问「ZJU-REAL 组/GUI agent RL 某仓机制」→ L25-160 深读三仓，或 L224-241 横向表
- 问「多轮 RL 信用分配怎么做（免 critic）」→ L58-66（GiGPO）＋L208-210 四路线
- 问「hint/前缀引导、GMSV 高斯调度」→ L89-127
- 问「agentic RL 设计原则」→ L243-258 十四条

## 局限与勘误
- 未覆盖（L272-279）：vendored verl/ 内部只记调用；文档档 15 仓只读 README、与深读仓「同形」系目录名推断未 md5 对拍；任务书清单外 Easel/Polaris/HugAgentOS/ageval 未读。
- 验收记录（L294-311）：主会话独立复核不采信回执自报；更正 10 组（动作表 13→14 键补 Type_Name 别名、inferencer 13→12、KnowU 锚扩充等）；σ_k 代码默认 fixed_sigma=0.25、动态式只在 dynamic_sigma 下生效已补注（L305）。
- 卡内自认的引用 caveat：ClawGUI PRM 的 API 失败走乐观兜底=1 分（L267）；ViewSpatial「random chance 26.33%」非朴素 1/K、README 未说明构成（L269）。
