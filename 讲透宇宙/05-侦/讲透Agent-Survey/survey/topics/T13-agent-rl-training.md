# T13 · agent RL 训练（agent 知识分册）

> **一句话定位**：把 agent 当策略来练——训练骨架／信用分配／探索引导蒸馏／评测部署。本机 A 档最密的主题：ZJU-REAL 23 仓全 A 档（两张机制卡：p4b 覆盖 19 仓、p4a 覆盖 4 仓；另有 7 个基准数据集仓只在卡里当评测基准、不算深研）＋AgentRL 生态深读 8 项目（torchrl/cleanrl 双管线图谱）＋agent-lightning（18950★，图谱 495n/773e＋32 页知识层）；topic18 九仓里只有 torchrl（新家 `pytorch/rl`）有图谱，其余仅知识层或克隆。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **整条线是「四冲程发动机」**：骨架（verl-agent 全族共享 rollout loop/environments/GiGPO）→信用分配（GiGPO 锚态分组／BEACON 里程碑切段／GraphGPO 图距离／Teacher 打分四条路线）→探索引导与蒸馏（GMSV/SDAR/SkillZero→AgentOPSD）→评测与部署（ClawGUI 锁进同一契约）（digest：`aiplus/agentic-books/_kb/digest/card-p4b-zju-gui-agent-rl.md L17`）。
- **骨架共享是 md5 级实证**：`ClawGUI/clawgui-rl/gigpo/core_gigpo.py` 与 `Agent-G2/gigpo/core_gigpo.py` 逐字节相同；decision-agents 同形、diff 870 行但无 8 个前缀 runtime 只多 decision_bridge（digest：同上 `L18`）。
- **GiGPO＝免 critic 步级信用分配**：锚态分组＋两层组内归一，合成 A=A_episode+step_advantage_w·A_step；代价＝同任务须并行采样 n 份（digest：同上 `L21`）。
- **GMSV 与 hint 的物理实现**：Agent-G2 把引导深度建模成 N(μ_k,σ_k)、μ/σ 从已采 rollout 在线估计零探针开销（ALFWorld 95.3%/98.4%）；hint 前缀不是塞 prompt 的文本，是把专家动作真在环境里执行到指定步——只贴 prompt 学生会复读前缀而非恢复任务进度（digest：同上 `L22-L23`）。
- **「演不好的决策模型可以教得好」**：decision-agents（arXiv:2611.17167）用 JEV 当 Teacher 把 Qwen2.5-1.5B 从 GRPO 72.8% 提到 82.9%（ALFWorld）；Judge 设计律：问「每步有没有贡献」才分开好坏步、失败显式建模禁止静默折 0 分（digest：同上 `L24-L25`）。
- **蒸馏三线各有绝活**：SkillZero 技能以 in-context 注入做 RL 逐步内化（`aiplus/agentic-books/projects/p4b-zju-gui-agent-rl.md L166`）；SDAR 同一策略在「检索参考（学生态）／自主行动（RL 态）」门控切换（同上 `L167`）；Relay-OPD 用 label-free 换手触发器修 on-policy 蒸馏前缀失败（teacher top-1 是反思 token、学生 top-K 没有）（同上 `L169`）；PaperGym 从论文抽 rubric 一份用两次（特权上下文＋GRPO 奖励），20k 实例 criterion 泄漏率 3.7%（同上 `L172`）。
- **部署感知是独立工程维度**：ClawGUI 纯截图＋前台应用包名、无无障碍树；纯手机端走 Shizuku shell、Manifest 无 AccessibilityService；上下文预算是部署一等参数（图片历史按模型家族裁 1/3/5 张）（digest：`_kb/digest/card-p4b-zju-gui-agent-rl.md L20`）。
- **生态演进地图（八项目）**：训练底座(verl)→工具扩展(verl-tool)→垂直场景(SkyRL)→通用解耦(AgentGym-RL)→任意 harness 接入(Uni-Agent)→数据闭环(AWorld-RL)，横切 skyrl-gym Gymnasium 标准环境接口（`work4ai/讲透宇宙/01-学/讲透Agent/AgentRL生态深读/README.md L26-L30`）。
- **「怎么写 RL 代码」的纵向参考系**：同一个 PPO 在 cleanrl 是 300 行可整读脚本、在 torchrl 是 EnvBase→Collector→TensorDictModule→PPOLoss→Trainer 五零件组装；三档对照＝cleanrl 读→torchrl 组→verl 训 LLM（同上 `L33、L39`）；双管线图谱 torchrl 2267n/5854e＋cleanrl 487n/1052e 校验 0 issues，精讲纠正 deepwiki 两处失实行号（同上 `L22`）。
- **agent-lightning v1.0 走「零改动」路线**：约 3500 行的 Harnessed Agentic RL 框架，训练不改 agent 业务逻辑与工具；三服务（Trainer 跑 verl+vLLM／AGL Server 中央枢纽／AGL Controller 调和派生执行环境）隔离训练算力与沙箱执行，经 OpenAI 兼容代理记录 token IDs/logprobs/rewards（`work4ai/讲透宇宙/05-侦/讲透RL/microsoft_agent-lightning/deepwiki/1-overview.md L24、L26、L32-L38`）。
- **平台治理线（P4a 四仓谱系）**：底座 HugAgentOS（run 钉成 content-addressed AssetBundle、IR 闸只做安全不做质量）→纪律平台 Polaris（护栏写死代码、「LLM 永远不编写 shell 命令」）→评测 ageval（gold 隔离、PASS/FAIL 只经 bind_evaluation）→终端 Easel（tool-budget 预扣、失败也消耗）（digest：`_kb/digest/card-p4a-zju-agent-platforms.md L17-L23`）。
- **成本红线约束**：Polaris 钉死 claude-opus-5、Easel 默认 OpenClaw——ZJU 平台仓本机不能直接跑、只作设计素材（digest：同上 `L24`）；方法论侧立场：规划本体始终在 agent 侧，底座唯一强输入是 GRPO 用并行 rollout 组内相对比较替代绝对打分（`aiplus/agentic-books/AGENT-METHODOLOGY.md L164`）。
- **引用勘误**：GUI-G2（grounding 奖励，arXiv:2507.15846）≠ Agent-G2（hint 引导 RL），不可合并引用（digest：`_kb/digest/card-p4b-zju-gui-agent-rl.md L26`）。

## 2 · 关键仓（20 个，数据取自 REPOS.tsv）

筛选：`topic18=agent-rl-training`（9 仓：verl-tool／uni-agent／AReaL／TTRL／AgentGym-RL／AWorld-RL／cleanrl／skyrl／torchrl〔新家 `pytorch/rl`〕）∪ `microsoft/agent-lightning` ∪ `ZJU-REAL/` 前缀 23 仓（下表受 20 行上限所限只列其中 13 行）。★ 降序，无星仓 A 档在前；受 20 行上限所限，torchrl／cleanrl／skyrl 三行未列入下表（深度 B／C／D，见 `REPOS.tsv`）。

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| microsoft/agent-lightning | 18950 | B | 微软 Harnessed Agentic RL（零改动接 agent） | 图谱 495n/773e 在仓内＋DeepWiki 32 页：讲透RL/microsoft_agent-lightning |
| verl-project/uni-agent | 706 | C | 任意 harness 接进 RL（理念最近） | 仅 DeepWiki：讲透uni-agent；三件套在 AgentRL生态深读 |
| ZJU-REAL/ClawGUI | — | A | GUI-Agent 全栈框架（训练→评测→部署→技能进化，深读档） | digest：_kb/digest/card-p4b-zju-gui-agent-rl.md |
| ZJU-REAL/Agent-G2 | — | A | hint 引导 RL＋GMSV 高斯调度（EMNLP 2026，深读档） | digest：同上 |
| ZJU-REAL/decision-agents | — | A | JEV Teacher 把决策模型「教得好」（深读档） | digest：同上 |
| ZJU-REAL/HugAgentOS | — | A | 自进化 agent harness（AssetBundle 审计） | digest：_kb/digest/card-p4a-zju-agent-platforms.md |
| ZJU-REAL/Polaris | — | A | 科研 agent 平台（确定性代码压缩 LLM 活动范围） | digest：同上 |
| ZJU-REAL/ageval | — | A | 评测框架（gold 隔离/bind_evaluation） | digest：同上 |
| ZJU-REAL/Easel | — | A | OpenClaw 上内容工作台（发布闸/tool-budget） | digest：同上 |
| ZJU-REAL/SkillZero | — | A | 技能从上下文内化进权重（arXiv:2604.02268） | digest：card-p4b |
| ZJU-REAL/SDAR | — | A | 门控切换检索/自主的自蒸馏 RL（arXiv:2605.15155） | digest：card-p4b |
| ZJU-REAL/BEACON | — | A | 里程碑切段信用分配（arXiv:2605.06078） | digest：card-p4b |
| ZJU-REAL/Relay-OPD | — | A | label-free 换手的在线蒸馏（arXiv:2607.26057） | digest：card-p4b |
| ZJU-REAL/PaperGym | — | A | 论文 rubric 一份用两次（arXiv:2608.31119） | digest：card-p4b |
| ZJU-REAL/GUI-G2 | — | A | grounding 奖励（≠Agent-G2，arXiv:2507.15846） | digest：card-p4b |
| TIGER-AI-Lab/verl-tool | — | C | Tool-as-Environment（TMLR 2026，<200 行 agent loop） | 仅 DeepWiki：讲透verl-tool；深读卡在 AgentRL生态深读 |
| WooooDyy/AgentGym-RL | — | C | 环境/agent/训练解耦（ICLR 2026 Oral） | 仅 DeepWiki：讲透Data2补齐/WooooDyy_AgentGym-RL；三件套在生态深读 |
| inclusionAI/AWorld-RL | — | C | 数据闭环五子系统（RODS/EnvTuning ICLR 2026） | 仅 DeepWiki：讲透Data2补齐/inclusionAI_AWorld-RL；深读卡在生态深读 |
| areal-project/AReaL | — | C | 分布式 agent RL 训练框架（45 页知识层） | 仅 DeepWiki：讲透AReaL |
| PRIME-RL/TTRL | — | C | test-time RL 训练线（33 页知识层） | 仅 DeepWiki：讲透TTRL |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 总览整条 agentic RL 线 | `AgentRL生态深读/README.md` §二＋P4b digest L17 | 演进地图＋四冲程，两页搭骨架 |
| 问「多轮信用分配免 critic 怎么做」 | 源卡 `projects/p4b-zju-gui-agent-rl.md` ClawGUI 训练核心节 | GiGPO 数学＋四路线对照（digest L46 有节导航） |
| 学 hint／GMSV 引导调度 | 源卡 Agent-G2 深读节 | 前缀重放＋高斯调度数学（digest L47 导航） |
| 学最小型 RL 代码怎么读 | `AgentRL生态深读/cleanrl/` 三件套 | 300 行整读脚本＋43 关键文件精讲 |
| 学组件化工业库怎么组 | `AgentRL生态深读/torchrl/` 三件套 | TensorDict 五零件组装＋49 关键文件精讲 |
| 把自己的 harness 接进 RL | `AgentRL生态深读/uni-agent/` 三件套＋agent-lightning `deepwiki/1-overview.md` | 「任意 harness 接进 RL（理念最近）」（README L12）＋零改动路线 |
| 做手机端 GUI agent 部署 | P4b digest L20＋源卡 ClawGUI 部署 loop 节 | Shizuku＋纯截图＋上下文预算裁剪 |
| 设计自进化/评测平台 | `_kb/digest/card-p4a-zju-agent-platforms.md` L17-L23 | 四仓治理机制字典（审计/护栏/隔离/预算） |
| 选训练框架 | 本页 §2 仓表 | 13 个 A 档机制卡与知识层框架并排对比 |

## 4 · 未决与盲区

- **topic18 九仓里只有 torchrl 有图谱**：AReaL（45 页）/TTRL（33 页）/AWorld-RL/verl-tool/AgentGym-RL/uni-agent/cleanrl 深度均 C、skyrl 仅克隆 D（`REPOS.tsv` 现算）；AgentGym-RL/uni-agent 的 understand 三件套在 `AgentRL生态深读/` 目录（该 README `L11-L12`），与 survey 表的 w4ai 单元未互链——查资产要跑两处。
- **训练底座 verl 本体未入本主题筛选集**：verl-project/verl 24065★、topic18 空、深度仅 C（105 页 DeepWiki，图谱列未建）——生态深读的 verl 深读卡（90+ 子页）是唯一深资产（README `L13`）。
- **torchrl／cleanrl／SkyRL 当晚已补入仓表**（2026-12-09 晚经 `seed/core-extra.tsv`：`pytorch/rl` B、`vwxyzjn/cleanrl` C、`novasky-ai/skyrl` D）；本页成文时它们还不在表里，双管线图谱与 SkyRL 深读卡只在 `AgentRL生态深读/` 目录。
- **P4b 深读档只三仓**：vendored verl 只记调用；文档档 15 仓只读 README、「同形」系目录名推断未 md5 对拍（digest：`_kb/digest/card-p4b-zju-gui-agent-rl.md L51`）。
- **两个已核 caveat**：σ_k 代码默认 fixed_sigma=0.25、动态式只在 dynamic_sigma 下生效；ClawGUI PRM API 失败走乐观兜底=1 分（digest：同上 `L52-L53`）。
- **star 口径不一致**：ZJU 23 仓 REPOS.tsv star 全空（照表记「—」），源卡实标 BEACON 56★/Relay-OPD 63★/PaperGym 75★/SDAR 382★/SkillZero 391★（`projects/p4b-zju-gui-agent-rl.md L166-L169、L172`）——排序用源卡口径。
- **已处理的口径问题**：`verl-project/uni-agent` 在 agent-repos 综合报告里被关键词分类成 gpu-systems-llm（标签噪声），仓表当晚已用种子把它的 topic18 覆盖为 agent-rl-training；主题标签只用来排队，不用来下结论。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（`topic18=agent-rl-training` 9 仓 ∪ `microsoft/agent-lightning` ∪ `ZJU-REAL/` 前缀 23 仓；`verl-project/uni-agent` 的 topic18 由种子覆盖为 agent-rl-training）。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（二手导航，行号＝digest 自身行号，回源件再引用）。本页 digest 锚多处已标明。
- 转述声明：结论转述自上述源件，未跑任何训练；C 档仓定位转述自 DeepWiki 知识层；agent-lightning 架构表述转述自其 DeepWiki overview 页（二手文档，未读源码）。
