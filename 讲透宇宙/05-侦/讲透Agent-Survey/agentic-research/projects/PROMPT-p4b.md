你是一名 agent 项目的源码精读写手。任务：读浙大 ZJU-REAL 组的 GUI-Agent 训练与评测线，写一张**前沿模式卡**，产物落盘为中文文档。

## 输入（路径与 HEAD 均经主会话核实，2026-11-26）

仓根 `/usr-data/data2/repos/agent-repos/ZJU-REAL/`，只读，不联网、不安装、不跑任何脚本。分三档：

**深读档（读源码，带行号锚）**

| 仓 | HEAD | star | 规模 | 线索 |
|---|---|---|---|---|
| `ClawGUI` | `d990d3e` 2026-06-03 | 1,375 | 819 文件；py/ts/kt 约 607 | 论文 arXiv:2604.11784（"A Unified Framework for Training, Evaluating, and Deploying GUI Agents"）；四个子包 `clawgui-agent`（`phone_agent/`、`nanobot/`、`ios.py`、`main.py`、`webui.py`）、`clawgui-app`（Android，87 个 .kt）、`clawgui-eval`（`inference/`、`judge/`、`metric/`）、`clawgui-rl`（`agent_system/`、`gigpo/`、`recipe/`、`verl/`）、`clawgui-skills` |
| `Agent-G2` | `e065918` 2026-09-05 | 110 | 1,224 文件；py 约 557 | 多轮 agent RL 训练仓；`agent_system/{environments,memory,multi_turn_rollout,reward_manager}`、`gigpo/core_gigpo.py`、`trapo/{runtime.py,search.py}`、`gmsv/`、`liner_hint/`、`cosine_hint/`、`enumerate_hint/`、`fix_acc_hint/`、`fix_step_hint/`、`binary_search/`、`recipe/{dapo,hgpo,prime,r1,spin,sppo}`、vendored `verl/` |
| `decision-agents` | `824b394` 2026-11-14 | 50 | 1,372 文件；py 约 576 | "决策模型"：用带类型输出的模型替 agent 选动作 / 评判动作 / 给策略打分；`decision_model/{actor.py,judge.py,runner.py,runtime.py,types.py,registry.py,advantage/}`，另有与 Agent-G2 同形的 `agent_system/`、`gigpo/`、`recipe/`（多一个 `GraphGPO`）、`verl/` |

**文档档（README + docs + 论文摘要级，不要求行号锚；可打开一两个入口文件印证）**：`SkillZero`（391★，"in-context reinforcement learning framework for skill internalization"）· `SDAR`（382★，"Self-Distilled Agentic RL with gating mechanism"）· `BEACON`（56★）· `GUI-RCPO`（70★，AAAI 2026）· `EasySteer`（319★，vLLM 上的 steering，含 .gguf）· `Relay-OPD`（63★，"Trajectory-Relayed On-Policy Distillation"）· `TTPO`（75★，label-free test-time training）· `Mind-the-Gap`（46★，NeurIPS 2025）· `Self-Braking-Tuning`（56★）· `TimeHC-RL`（48★）· `InftyThink`（59★）· `SpatialEvo`（89★）· `SpatialLadder`（105★）· `PaperGym`（75★，"Rubric-Centered Evolution for Research-Plan Generation"）· `Code-A1`（39★）

**基准档（只取"评什么维度、怎么打分、规模"）**：`KnowU-Bench`（83★，mobile agent 评测）· `Awesome-GUI-Agents`（470★，清单仓，取它的分类法）· `ViewSpatial-Bench`（86★）· `OmniEmbodied`（47★，OmniEAR；1.5 万个 json，不要读数据）· `SVGenius`（80★）· `GSM8K-V`（43★，EMNLP 2026）· `UI-Zoomer`（38★）· `GUI-G2`（314★，网页仓；README 引的 arXiv 号与 ClawGUI 相同——核实它是不是同一工作的项目主页）

不要读：权重、数据集（.npy/.parquet/.json 数据）、图片、lock 文件全文、vendored `verl/` 的内部实现（只记它被怎么调用）。

## 要查清的事（查不到的如实写"未找到/未覆盖"，不要推测）

**ClawGUI**
- 四个子包的分工与数据流：训练（`clawgui-rl`）→ 评测（`clawgui-eval`）→ 部署（`clawgui-agent` + `clawgui-app`）之间靠什么衔接（模型格式、轨迹格式、技能包）
- 部署期 agent：`clawgui-agent/main.py`、`phone_agent/`、`nanobot/`、`ios.py` 的 loop——感知（截图/无障碍树）→ 决策 → 执行各在哪，设备通道是什么
- Android 端 `clawgui-app`：执行通道（无障碍服务？）、权限清单、有没有人工确认
- 评测：`clawgui-eval/{inference,judge,metric}`——判分器是规则还是模型，指标有哪些
- 技能包：`clawgui-skills/` 的技能文件格式与加载方式

**Agent-G2（兼作"这一族训练仓"的代表）**
- 先读 README 给 G2 定位（解决什么问题、在什么环境上、主结果一句话）
- 多轮 rollout：`agent_system/multi_turn_rollout/` 的循环、`environments/` 的环境接口、`memory/` 的记忆结构、`reward_manager/` 的奖励来源
- `gigpo/core_gigpo.py`：advantage 怎么算（用文字或 LaTeX 讲清）
- `trapo/{runtime.py,search.py}` 与 `gmsv/`：搜索/验证机制在做什么
- 六个 `*hint*` 目录：提示（hint）是怎么设计的，彼此差在哪
- `recipe/`：算法即配置——各 recipe 改了什么

**decision-agents**
- 三种用法（选动作 / 评判动作 / 打分）分别对应哪些入口（`actor.py`、`judge.py`、`runner.py`、`runtime.py`、`types.py`），类型化输出怎么定义
- `decision_model/advantage/` 与 `recipe/GraphGPO`：相对 Agent-G2 的 `gigpo/` 多了什么
- `agent_system/` 与 Agent-G2 是否同形（对比目录与关键文件，给出证据）——若是，写明"这一族仓复用同一套多轮 RL 骨架"

**文档档与基准档**
- 每个文档档仓 2-4 句：方法一句话、与 agent loop 的关系（改的是训练目标 / 上下文 / 推理期 / 评测）、有没有可复用的代码形态
- 基准档：一张表——基准 | 评什么 agent 能力 | 任务规模 | 打分方式 | 锚（README 行）
- `Awesome-GUI-Agents`：它的分类法（几大类、各含什么）——这张分类法是"GUI-Agent 前沿版图"的骨架

## 产出

写 `/usr-data/data2/aiplus/agentic-books/projects/p4b-zju-gui-agent-rl.md`。**先写头部落盘，再每写完一个仓立即追加写盘。**

结构：
1. 头部：这条线构成什么图景（一个学术组怎么把"训练—环境—评测—部署"串起来）、读法与口径说明（三档各自的证据等级）、覆盖清单
2. **深读档机制卡**（ClawGUI / Agent-G2 / decision-agents 各一节）：定位 → 架构分层 → 关键机制逐条（带锚，讲"怎么运转"）→ 与本线其他仓的关系
3. **文档档速写**（15 仓）与 **基准档表**
4. **前沿版图**：按能力维度归并这些工作（如：多轮信用分配 / 自蒸馏与门控 / 技能内化 / 推理期训练 / 上下文与 steering / 空间与具身 / 评测），每类列代表仓与一句话机制
5. **横向对照表**：深读档三仓 × 设计维度（D1 定位边界 / D2 模型推理 / D3 Loop 与 Harness / D4 工具层 / D5 记忆 / D6 规划分解 / D7 多 agent / D8 安全与信任 / D9 数据与知识底座 / D10 开发流程 / D11 评测 / D12 框架选择 / D13 部署运维 / D14 落地形态），格内一句话 + 锚
6. 「对 Agent 设计的启示」12-15 条，每条带锚（文档档结论带 README 锚）；侧重：训练期 loop 与部署期 loop 的契约（轨迹格式、动作空间）、记忆与多轮 rollout、奖励从哪来、hint 即上下文工程、算法即配置、评测维度对 agent 能力设计的反推、手机端执行通道与安全
7. 「勘误与版本差清单」（README 声称 vs 源码；没有就写"未发现"）
8. 「未覆盖项」

## 纪律（硬性）

- **锚的写法**：一律 `仓目录/相对路径:行号`（如 `Agent-G2/gigpo/core_gigpo.py:40-62`），**必须带仓目录名**（一张卡跨多个仓）。引用前用 Read 工具或 `sed -n '起,止p'` 打开那几行核实；禁止凭目录名、函数名或 README 推断内容。
- 深读档每个机制至少一个锚是你亲自打开核实过的源码行；文档档结论标 `(README)`。
- 文件大就分段读；`grep -rn` 定位后再读片段。禁止一次读入上千行。
- **每写完一个仓立即追加写盘**，防中断丢稿；被限流中断后先查盘上断点再续写。
- 中文写作，术语与标识符保留英文。**篇幅（不计空格、去代码块、去行号锚）12,000-18,000 字**；机制密度优先，不注水。
- 只读；不联网、不安装、不执行仓库里的脚本、不调用任何外部大模型 API。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试。
- 不要派发任何子代理，全部自己做。

## 回执

完成后报告：仓数（按三档分列）/ 总字数（`wc -m`）与去锚正文字数 / 锚数与涉及文件数 / 三个深读仓各自最有价值的 1 个机制（各一句）/ 文档档里最值得单独深读的 3 个仓（各一句理由）/ 勘误条数 / 未覆盖项。
