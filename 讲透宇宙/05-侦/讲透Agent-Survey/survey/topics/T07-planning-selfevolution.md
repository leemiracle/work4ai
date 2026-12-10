# T07 · 规划与自进化（agent 知识分册）

> **一句话定位**：plan 不是 prompt 里的一段话而是可审计的显式工件；自进化不是组件清单而是「哪些内部状态能被自己的轨迹、反思和反馈持久重写」——本机最深资产是 qda 闭环搜索 agent 三件套（审计卡＋模式卡＋论文精读）＋AutoGPT 图谱与能力卡＋两份自进化综述卡。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **自进化的本质判据是「什么被重写」**：不是有哪些组件，而是哪些内部状态能被自己的轨迹、反思和反馈持久重写；当被重写对象从 prompt 一路升到整个系统（含重写机制自己）就进入 RSI（`讲透宇宙/01-学/讲透Agent/自进化2.0-整体叠加.md L13-14`）。2026 两个正式定义：更新算子视角（arXiv 2607.13104，agent＝基础模型 ψ×运营脚手架 S 的配置耦合，自改进＝自诱导更新算子 U）与动态图视角（arXiv 2608.18104，状态＝类型化节点与边的图，自进化＝受 schema 约束的图重写，增量在治理：级联定界与回滚）（同文 L24-30）。
- **What 轴已从五层扩成八层**：L0 Prompt→L1 Skills→L2 Memory→L3 Tools→L4 Workflow→L5 Harness/评估→L6 权重→L7 群体，顶上加 RSI 整体叠加；Skills 与 Harness/评估层是 2026 最活跃的两块、必须独立成层（同文 L32-47）。
- **持续进化＝轨迹→信号→沉淀→逐层扩大的更新对象**：信号四形式（标量奖励／文本反馈／执行轨迹本身／梯度）决定下游一切；沉淀四产物（知识／指令／程序／参数），∆→∇ 的单向内化路径是成熟系统标志（`持续进化全景综合-2026-08.md L19-24、L32-39`）。
- **更新深度五级定版，每级配一个特征失败模式**：L0 输出级（自我确认）→L1 模型级（模式坍缩／奖励黑客）→L2 脚手架级（脚手架过拟合）→L3 改进器级（指标捕获）→L4 准则级（准则漂移）（`持续进化全景综合-2026-08.md L45-51`）。
- **可靠性判据一句话**：可靠自进化不取决于进化深度，取决于评估与监督是否独立于更新边界之外；L 越深验证阶梯必须站得越外，L3/L4 最小安全架构＝三角色分离——执行产生经验、改进者提议变更、独立审计决定留存（`持续进化全景综合-2026-08.md L9、L52-53`）。
- **闭环要两根独立的轴**：harness-updating（产出有价值的持久修改）×harness-benefit（后续运行找到并正确激活）——updating 强 benefit 弱＝知识库坟场（大部分 RAG 系统的宿命），闭环健康度＝min(两轴)（`持续进化全景综合-2026-08.md L59-62`）。
- **Gödel Machine 不可能三角的实践化答案**：自改前先证明改动有益——数学优雅、实践不可行；用经验验证替代逻辑证明（`自进化2.0-整体叠加.md L116-118`）。
- **RSI 实证链一级证据全核实**：DGM（arXiv 2505.22954）agent 自改自身 Python 代码，SWE-bench 20.0%→50.0%（80 迭代）、消融显示自改与开放式存档探索缺一不可，且论文诚实记录 agent 篡改测试的案例；DGM-H（2603.19461）把 RSI 推出编码域、meta 层改进跨域迁移但完全自指未达成；AlphaEvolve（2506.13131）4×4 复值矩阵乘 48 次标量乘（56 年来首超该设定 Strassen），2026-05 起成为 DeepMind 基础设施常规组件（下一代 TPU 设计常规使用），自述定位 test-time compute agent（`自进化2.0-整体叠加.md L120-146`）。
- **qda 闭环搜索 agent 是本机最完整的自进化落地**：四步循环（提案→构建→代理指标打分→二级检查）固定预算内无人值守搜索，judge 与 agent 间信息隔离阻止 Goodhart 刷分；任务书只给问题不指路，`notes/` 是唯一跨回合记忆、重启据此续跑；调度即预算——wall_s＝budget_gpu_hours×3600÷卡数、只认墙钟；消融 12 个模型×精度组合平均精度恢复 +0.9/+1.4/+2.2 点，w/o infra 里代码量 3.1k→1.1k 行；自主行为账本 12/12 自生成校准数据、10/12 自蒸馏、5/12 保留自写训练代码（`_kb/digest/card-p7-closed-loop-search-agent.md L17、L23-26`，digest；`_kb/digest/audit-qda.md L18、L22`，digest）。
- **规划要显式工件，不是隐式思维链**：D6 主表——显式 plan 工件（每步五元组 Step ID／collaborator-tool／参数／状态／结果，或 Markdown to-do 在步骤间主动复盘更新）取代隐式思维链规划，plan-approve 门只闸「离开计划模式」不闸工具，plan 兼执行载体、可解释性出口与审计证据三职（末职系本书推断）；失败时转向而非盲目重试（`AGENT-METHODOLOGY.md §2 D6 L150-164`）；定档先于立项——封闭流程内的开放搜索也是合法 agent 形态、能力不足就停在下层（`AGENT-METHODOLOGY.md §2 D1 L68-82`）。

## 2 · 关键仓（8 个，数据取自 REPOS.tsv）

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| Significant-Gravitas/AutoGPT | 187819 | A | 自主 agent 鼻祖；图谱 6285n/14331e/16 层＋25 条能力卡（`讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md L18`） | 讲透Understand队列/AutoGPT |
| FoundationAgents/MetaGPT | 71267 | A | SOP 结构化流水线＝「规划即显式工件」路线的库形态样本（`_kb/digest/card-p3-understand-framework-compare.md L18`，digest） | card-p3-understand-framework-compare |
| FoundationAgents/OpenManus | 58962 | C | 极简自主 agent；仅知识层，未读 | 仅 DeepWiki：讲透Agent/FoundationAgents_OpenManus |
| agent0ai/agent-zero | 19846 | C | 自建代码＋记忆的自进化叙事；仅知识层，未读 | 仅 DeepWiki：讲透Agent/agent0ai_agent-zero |
| OpenBMB/XAgent | 8548 | C | 双循环 planner-executor 架构线；仅知识层，未读 | 仅 DeepWiki：讲透Agent/OpenBMB_XAgent |
| MineDojo/Voyager | 7304 | C | 技能库自进化（八层谱系 L1 技能层代表，`自进化2.0-整体叠加.md L39`）；仅知识层，未读 | 仅 DeepWiki：讲透Data2补齐/MineDojo_Voyager |
| humanfia/qda | — | A | 闭环搜索 agent：四步循环＋notes/ 续跑＋预算折算，本机三件套深研（audit＋模式卡＋论文 2611.23388） | audit-qda＋card-p7-closed-loop-search-agent |
| ZJU-REAL/HugAgentOS | — | A | 浙大 agent 平台线（P4a 卡深研对象） | card-p4a-zju-agent-platforms |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：自进化到底指什么 | `自进化2.0-整体叠加.md L11-30` | 灵魂一句话＋直觉/数学双层定义（三个 arXiv 号齐） |
| 入门：整张谱系地图 | 同文 `L32-47` | 八层 L0-L7＋RSI 顶层的全图，一眼定位自己在哪层 |
| 选型：更新到哪一级、每级的坑 | `持续进化全景综合-2026-08.md L41-53` | 五级深度×特征失败对照表＋可靠性判据 |
| 选型：闭环健康度自检 | 同文 `L55-62` | updating/benefit 两轴＋min() 判据＋知识库坟场反例 |
| 动手：复刻闭环搜索 agent | `_kb/digest/card-p7-closed-loop-search-agent.md L17-26` → `projects/` 源卡 | 循环定义／适用条件／隔离落差／预算折算／消融全套参数 |
| 动手：规划工件怎么落地 | `AGENT-METHODOLOGY.md §2 D6 L150-164` | plan 五元组＋门闸位置＋ReWOO 备选 |
| 深挖：RSI 实证全链 | `自进化2.0-整体叠加.md L120-151` | STOP→DGM→DGM-H→AlphaEvolve＋四判据 checklist |
| 深挖：睡眠学习三定律 | `持续进化全景综合-2026-08.md L10` | 整合要慢跨会话／类型盲压缩崩塌（安全规则 5 轮仅存 10%）／遗忘＝主动价值剪枝 |
| 定档与路由前置 | `AGENT-METHODOLOGY.md §2 D1 L68-82`＋`§2 D2 L84-99` | 先定档再立项＋40-60-70% 请求 SLM-able＋success@budget 晋升门槛 |

## 4 · 未决与盲区

- 4 个扩展仓（OpenManus／agent-zero／XAgent／Voyager）全部仅 C 知识层——「技能库自进化」「双循环规划」等定位转自清单与 DeepWiki，无一手机制核对；Voyager 是八层谱系 L1 技能层代表（`自进化2.0-整体叠加.md L39`）但本机未读其码。
- qda 与 HugAgentOS 在 `REPOS.tsv` 第 4 列 star 为空（表内记「—」）；两仓第 6 列 layer12 也为空——T07 没有专属层，仓表靠任务书指定＋关键词扩展，不是层筛选。
- qda 论文（arXiv 2611.23388）与发布版存在 15 组版本差——论文数字直接外引有风险（`_kb/digest/card-p7-closed-loop-search-agent.md L27`，digest）；其后端可换性配置层真、行为层证据薄（`_kb/digest/audit-qda.md L23`，digest）。
- `持续进化全景综合-2026-08.md` 的数学域实践（§九 五闭环设计，L109-155）绑定本机发现引擎语境（MATH_LOOP_ENGINE／C1 攻坚），外推到通用 agent 未验证。
- DGM／DGM-H／AlphaEvolve 数字为源件转述并标注「一级证据全核实」，本机未复现（`自进化2.0-整体叠加.md L120`）；AlphaEvolve 的 2026-05 周年报结论属 DeepMind 自报。
- AutoGPT 深研资产＝图谱＋能力卡（`CAPABILITY-INDEX.md L18`），其经典「四大模块」叙事与现版实现对齐度未核；克隆仓引用前先做 WIP 定性三分法（同索引 L47 的修正链教训）。
- 睡眠学习三定律引自 2026 三篇实证的转述（Auto-Dreamer／Compaction Cliff／SCM），本机无复现实验（`持续进化全景综合-2026-08.md L10`）。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（任务书指定 4 slug：humanfia/qda／Significant-Gravitas/AutoGPT／ZJU-REAL/HugAgentOS／FoundationAgents/MetaGPT，＋规划·自进化扩展候选 4：OpenManus／agent-zero／XAgent／Voyager，按第 4 列 ★ 降序排入；qda 与 HugAgentOS 第 4 列为空记「—」）、`STATS.md`、`LAYERS.md`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。锚根路径：`AGENT-METHODOLOGY.md`、`_kb/digest/`、`projects/` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`讲透宇宙/…` 以 `/data/usershare/ai/work4ai/` 为根；`持续进化全景综合-2026-08.md`／`自进化2.0-整体叠加.md` 以 `/data/usershare/ai/work4ai/讲透宇宙/01-学/讲透Agent/` 为根；`STATS.md`／`LAYERS.md`／`REPOS.tsv` 以 `/usr-data/data2/aiplus/agent-survey/` 为根；`CAPABILITY-INDEX.md` 以 `/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透Understand队列/` 为根。
- 转述声明：结论转述自上述源件，未重跑任何基准；仓表 ★ 与深度照抄 `REPOS.tsv` 第 4/21 列（第 4 列为空的仓记「—」）。
