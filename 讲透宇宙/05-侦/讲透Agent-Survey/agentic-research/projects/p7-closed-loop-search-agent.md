# P7 模式卡：闭环搜索型 agent（以 QDA 为样本）

> **本卡回答的问题**：当任务的真实目标函数很贵（一次真实评测 23–86 GPU 小时）、且 agent 一旦摸到评测数据就会刷分（Goodhart）时，怎样搭一个能无人值守跑完的搜索型 agent harness。以 QDA（humanfia/qda，"让 coding agent 在固定 GPU 预算内闭环搜索 LLM 量化配方"）为实证样本。
>
> **三份证据的口径**（不是同一份指令与配置）：论文 arXiv:2611.23388v1（2026-11-17）=做实验时的 harness，agent 是 Claude Code v2.1.303+Opus 5.5（`papers/qda-2611.23388-DEEPREAD.md`，页锚取自 `text/qda-2611.23388.md`）；发布版 v0.1.0（HEAD `dc39a02`，2026-11-20）=可换后端（claude/codex/dsh）的重构版（`audits/qda-AUDIT.md`）。不一致处两边都写；复现论文数字要自己打开的开关会点明。
>
> **读法**：§2 模式定义；§3 机制逐条（主体）；§4 消融定量；§5 速查表（并入方法论主文档）；§6 D1-D14 定位；§7-§8 迁移与对照；§9 设计启示；§10 照搬/不照搬清单；§11 勘误；§12 未覆盖。

## 1. 头部

（本节即上文引言，已定稿。）

## 2. 模式定义

**一句话**：闭环搜索型 agent＝把通用 coding agent 关进"提案→构建→代理指标打分→二级检查"四步循环，固定预算内无人值守地搜索昂贵目标函数的近似最优解，judge 与 agent 间做信息隔离以阻止 Goodhart 刷分。

### 2.1 适用条件（可判定，五条全中才用这个模式）

论文 §1 的三组动机（最优配方随模型×精度变化、一次真实评测 23–86 GPU 小时、构建要手工移植，论文 p.1-p.2）改写成五条可判定条件——一条不满足就退回 §2.4 的替代做法：

1. **真目标函数贵到不能当循环内反馈**：一次全量评测 23.3–86.2 GPU 小时（论文 p.17 App. C；p.2 原话"a full evaluation of one quantized checkpoint takes up to 86 GPU-hours"），预算只有 64 GPU 小时（论文 p.1-p.2）。判定式：**单次真评测成本 ≥ 总预算 1/3**。
2. **存在便宜且方向正确的代理指标**：KL top-k 桶估计 3.2–11.7 GPU 分钟（论文 p.17 App. C）、便宜 350–990×（论文 p.2、p.7）、排序一致 82%（论文 p.5）。判定式：**代理指标单次成本 ≤ 真评测 1/100 且排序一致性可先离线标定**——没有这条，循环退化为盲搜。
3. **搜索空间组合爆炸且最优解随实例漂移**：配方=每模块×量化方法×精度×粒度，"最优配方随模型与精度变化"（论文 p.1-p.2，精读 §1）。判定式：**离散选择维度 ≥ 4 且不同实例最优解已知不同**。
4. **单步构建需要写代码**：配方变成可评测 checkpoint 要手工移植 kernel 与校准代码（论文 p.2）——这是"为什么是 coding agent 而不是搜索算法"的全部理由。判定式：**每一点求值都要工程劳动而非调现成函数**。
5. **真目标函数可被 Goodhart 化**：agent 摸到评测数据/打分细节就会向代理通道注入泄漏（论文 p.7 "If the agent could read its evaluator..."）。判定式：**评测资产对 agent 可见时指标可被直接或间接优化**——只有这条成立才需要 §3.4 的整套隔离。

### 2.2 五个角色

论文 §5（论文 p.7）定义五个角色：

| 角色 | 论文口径（论文 p.7） | 发布版落点（源码锚） |
|---|---|---|
| **agent** | 提出下一步、读结果、决定 handin | hmz 驱动 CLI 后端，Backend 基类五要素（`qda/packages/qda-agent/src/qda_agent/agents.py:132-172`） |
| **可组合库** | build/quant 组件自由组合 | `qda/packages/qda-quant/`（PTQ 工具箱）+`qda/packages/qda-kl/`（KL 评测），agent 侧只见动词 |
| **隔离评测器 judge** | 打分与检查、账本、终选 | `qda/packages/qda-agent/src/qda_agent/judge/`（动词白名单 `judge/host.py:626-635`、账本宿主独占 `judge/host.py:676-683`、终选 `judge/final_rules.py:1-26`） |
| **调度器 scheduler** | 单一优先级队列、预算折算 | `qda/packages/qda-agent/src/qda_agent/sched/`（judge_first `sched/config.py:43-44`、墙钟折算 `run_config.py:673-676`） |
| **监督器 supervisor** | watchdog 语义 | `flow.py:915-917` 只记录+`flow.py:139` 连停 3 次 fatal |

分工原则：**agent 的一切权力来自四个动词，其余角色都是不可谈判的单向接口**——judge 永不从 agent 侧 import（`qda/packages/qda-agent/src/qda_agent/components/__init__.py:701-706`），宿主从不跟随 agent 控制的路径（`qda/packages/qda-agent/src/qda_agent/isolation/snapshot.py:1-9`）。

### 2.3 一轮搜索的四步循环

```mermaid
flowchart LR
    A["agent propose<br/>(task.md 单指令目标<br/>qda_agent/prompt/task.md:12)"] -->|"build 脚本<br/>提交=快照拷贝<br/>judge/commands.py:741"| B["judge 构建<br/>(budget X bpw<br/>judge/commands.py:617-621)"]
    B -->|"qsched 调度<br/>judge_first 插队<br/>sched/config.py:43-44"| C["KL top-k 打分<br/>(式6 k=128, 论文 p.5)<br/>ledger 四读数<br/>judge/ledger.py:178-203"]
    C -->|"差&lt;σ 标 tie<br/>(kl_noise 只收实测值<br/>judge/config.py:441-443<br/>论文 p.5 σ=0.5-1.6%)"| D["长生成检查<br/>n/cut/loops/mean_tokens<br/>GEN_FIELDS judge/ledger.py:34<br/>gates nothing<br/>components/__init__.py:269-278"]
    D -->|"读数写回账本<br/>宿主独占追加<br/>judge/host.py:676-683"| A
    D -->|"handin 动词<br/>终选=handin→候选0兜底<br/>judge/final_rules.py:1-26"| E["终选与收尾<br/>EndKind 六值<br/>flow.py:113-121<br/>仅 DEADLINE 为正常结束<br/>flow.py:1286-1288"]
```

箭头语义都在源码里钉死：propose→build 的"提交即快照"（`qda/packages/qda-agent/src/qda_agent/judge/commands.py:741`）、打分→检查的"检查不做门"（`qda/packages/qda-agent/src/qda_agent/components/__init__.py:269-278`）、检查→propose 的"宿主独占账本"（`qda/packages/qda-agent/src/qda_agent/judge/host.py:676-683`）。论文口径的四步循环见论文 p.4 §4 开头（L343-352）与 p.5 图 3（题注 L434；初稿误写成图 2——图 2 是 p.3 的结果图，主会话验收时更正）；预算约束式 4 里 c(i)=data/build/score/checks 的成本分解在论文 p.4 L364-371。

### 2.4 与三种替代做法的边界

| 替代做法 | 它赢的条件 | 实证裁决 |
|---|---|---|
| **一次性生成**（prompt 出配方不迭代） | 预算只够一次、空间平滑 | greedy 消融：QDA 胜 0.2–1.2 点，但 W4A16 只差 0.1（论文 p.9 Table 5）——预算紧、难度低时贪心接近够用 |
| **人肉专家调参** | 领域知识稳定、实例少 | 对照=最强公开配方，W3A16 上 QDA 最多领先 6.1 点（论文 p.8 Table 3）；动机即"手工移植跟不上模型×精度组合"（论文 p.1-p.2） |
| **预定义搜索算法**（ASHA 等） | 空间规则、求值便宜、无需写码 | ASHA 消融：QDA 胜 0.2–1.2 点（论文 p.9）；更根本的是 w/o infra——没有可组合库时代码量 3.1k→1.1k 行、从不尝试旋转（论文 p.9），**基础设施决定搜索空间本身** |

第四种：**Agent+ModelOpt**（商用自动量化器交给 agent，论文 p.9）即便允许在测试基准上直接选型仍低 0.5–1.3 点——核心资产是"代理指标+隔离评测器"组合，不是 agent 本身。

## 3. 机制逐条

### 3.1 代理指标：KL top-k 桶估计与服务引擎内计算（对应问题 3）

**论文怎么做**：目标函数是全位置平均逐 token KL（式 5，论文 p.5 L474），直接算要遍历全词表，故用式 6 的 top-k 桶估计（k=128）：只对基座概率最高的 128 个 token 建 bucket，桶外概率折进 ghost token。Proposition 1 证明估计≤全量 KL（log-sum 不等式，论文 p.5 L491-498），实测低 0–0.4%、桶仅装 0.015–0.048% 概率质量（论文 p.5）。三个设计决定：

- **在 vLLM serving kernel 内算而非离线脚本**——"the KL also includes errors that only the serving kernel introduces"（论文 p.5 L446-449）：代理通道连部署路径误差一起测，与终评同路，堵住"离线好、上线退"的缝。
- **σ 噪声带**：带内差标 tie。σ 用换校准子集重建的相对标准差标定（0.5–1.6%，ln KL 池内 std 0.0047–0.0159，论文 p.5/附录 C 论文 p.17）；同 checkpoint 重打分完全相同——变异全来自 build 不来自 evaluator（论文 p.5 L506-513）。**排序有效性单独标定**：KL 排序与 layer-wise error 82% vs 73% 一致（论文 p.5）。
- **读数最小化**：agent 拿到的不是曲线或逐层明细，是账本一行格式化文本（§3.2）。

**发布版源码怎么做**：KL 评测独立成包 `qda/packages/qda-kl/`，judge 只调用不实现。噪声带进配置但有防拍脑袋设计——`judge/config.py:441-443`：`kl_noise` 注释 "A relative tie band for KL readings... **Only a measured figure belongs here**"，默认 None；None 时任务书 tie 句整句不渲染（`qda/packages/qda-agent/src/qda_agent/prompt/__init__.py:223`）。宁可不给 tie 语义，也不让未标定的数字进任务书。

**可迁移 vs 量化特有**：top-k 桶、ghost token、KL 本身量化特有；可迁移的是三条结构——(a) 代理指标**与终评同路计算**；(b) 噪声带**实测标定**且先验证"同输入重测恒等"；(c) 排序一致性开跑前离线标一次。350–990× 的成本比（论文 p.2、p.7 原话；分子分母 3.2–11.7 GPU 分钟 vs 23.3–86.2 GPU 小时见论文 p.17 App. C）是"代理指标让循环可行"的量化依据，迁移时算自己任务的比值。

### 3.2 二级检查：长生成四计数与"截断数是我盯的信号"（对应问题 4）

**代理指标的盲区要第二个指标补**。KL 是逐 token 分布距离，对长程行为崩坏天然不敏感——任务书直接写给 agent："kl cannot see behaviour ... when the model writes on its own"（`qda/packages/qda-agent/src/qda_agent/prompt/task.md:22-24`）。二级检查=在一组 prompt 上生成长答案，只回四个计数 `GEN_FIELDS = ("n", "cut", "loops", "mean_tokens")`（`qda/packages/qda-agent/src/qda_agent/judge/ledger.py:34`），格式化为一行 "nothing else" 读数（`judge/ledger.py:192-203`），附与原模型对照（"5 vs 3"，`judge/ledger.py:225-227`）。

**那个例子说明什么**（论文 p.6 L584-590）：Qwen3.6 上一个自生成数据配方把 KL 降了 30%（全场最优方向），但 191 个答案里 12 条被截断（原模型 3 条）。作者原话："the truncation count is the signal I watch"。后续动作链展示二级检查怎么改变搜索：600 hard prompts → scale distillation on 1,200 长答案 → 胜最强公开配方 1.3 点（论文 p.6）。**这是代理指标与终评脱节的典型形态**：KL 奖励逐 token 贴近基座，长答案尾部行为（何时停）在逐 token 距离里权重极小，却是用户感受质量的主体。二级检查不修复度量，只提供"便宜、方向正交、一眼判读"的哨兵。

**发布版的语义降级要两边都写**：论文口径下 gencheck 是循环第 4 步例行反馈（论文 p.4）；发布版 docstring 明说 "a search tool, not a step before a submission... gates nothing and never counts at the end... the texts stay the judge's"（`qda/packages/qda-agent/src/qda_agent/components/__init__.py:269-278`），handin 段同语义（`qda/packages/qda-agent/src/qda_agent/prompt/task.md:60-67`），发货配置整段注释（`qda/packages/qda-agent/configs/search.yaml:69-72`），复现论文需自己解开。生成长度上限同样有版本差：judge 内部 GENCHECK_MAX_TOKENS=32768（`qda/packages/qda-agent/src/qda_agent/judge/commands.py:274`），而发货注释自曝论文实际用 81,920（Qwen）/32,768（Llama）（`qda/packages/qda-agent/configs/search.yaml:58` 注释 "paper: 81,920 Qwen / 32,768 Llama"）。

**可迁移**：四计数每个都是**整数或均值、无自由文本、无评分**——agent 无法对它刷分，只能当约束。"读数最小化"在二级指标上的延续：**哨兵必须是 agent 无法直接优化的计数，而不是可以拉升的分数**。
### 3.3 能力封套：四个动词、无 GPU 无网络的沙箱、工具说明不预载（对应问题 5）

**动词面**：agent 对 harness 的全部接口是四个命令 `qda`（构建）/`kl`（读分）/`qsched`（排队）/`handin`（终选）（`qda/packages/qda-agent/src/qda_agent/commands.py:1/36`）。每个动词带 wait 上限 590 秒（`qda/packages/qda-agent/src/qda_agent/commands.py:21`，judge 侧同值 `judge/commands.py:721`）——只能同步等，不能回调、轮询、并行抢调度。**动词面就是搜索空间的入口**：一切 propose 必须表达为"构建脚本+模块位宽组合"，预算在提交时校验（`qda/packages/qda-agent/src/qda_agent/judge/commands.py:617-621`：`budget X bpw (inside|over)`）——超预算门口拒，不跑完再罚。

**无 GPU 无网络**：沙箱里只有模型 API——"no GPU and no network but your model's API"（`qda/packages/qda-agent/src/qda_agent/prompt/task.md:41`）。计算全在 judge 侧，agent 连小规模试跑都做不了——计算资源全部收权的极端形式。

**工具说明不预载**：任务书只写 "each takes `--help`"（`qda/packages/qda-agent/src/qda_agent/prompt/__init__.py:361-367`）——agent 需要时自己查。与 Claude Code skill 按需加载同构（P1 卡，`projects/p1-claudecode-rea-harness.md`），但动机是**把说明文档也当成 agent 可自主获取的信息**，而非 harness 预定的上下文。

**发布版附加层**：宿主动词白名单+子命令白名单（`qda/packages/qda-agent/src/qda_agent/judge/host.py:626-635`）——任何 RPC 先过白名单再语义解析；`bin/` 侧薄客户端 qda-rpc，unix socket 上一行 JSON（`qda/packages/qda-agent/src/qda_agent/commands.py:82-93`）。**可迁移**：动词面三原则——同步短等待（防自建调度）、提交时资源校验（防跑完才罚）、白名单在宿主（防协议层越权）。量化特有的只有 bpw 预算语义。
### 3.4 信息隔离：judge 与 agent 三问，论文声称 vs 发布版默认（对应问题 6）

**三问三答**（审计 §2.5，逐条对应论文 p.7 "If the agent could read its evaluator..." 的威胁模型）：

| 问题 | 发布版答案（源码锚） | 论文口径 | 落差 |
|---|---|---|---|
| agent 能读 held-out 评测数据吗？ | sandbox/strict 级读不到，**默认 none 级读得到**（`qda/packages/qda-agent/src/qda_agent/run_config.py:232`：`level: Literal["none","sandbox","strict"] = "none"`；发货配置 `qda/packages/qda-agent/configs/search.yaml:26` 同为 `isolation {level: none}`） | 论文口径下 held-out 数据与打分细节对 agent 不可见（论文 p.7） | **默认配置下第一问就是开着的**；复现论文语义要显式改 level |
| agent 能读打分细节吗？ | 读不到，且与隔离级别无关（账本与打分管线在 judge 侧，agent 只有格式化读数，`qda/packages/qda-agent/src/qda_agent/judge/host.py:676-683` 账本只由宿主追加） | 同 | 一致 |
| agent 能改账本/本轮裁决吗？ | 改不了本轮裁决；none 级能改审计记录（审计 §2.5；`run_config.py:220-223` tamper_check 注释自陈 "detection, not prevention"） | 同 | 一致但依赖审计而非强制 |

**结构性隔离三件套**（论文与发布版一致，全卡最值得照搬）：

1. **judge 永不 import agent 侧代码、永不跟随 agent 控制的路径**——`qda/packages/qda-agent/src/qda_agent/isolation/snapshot.py:1-9` 开篇即 "The host never follows a path the agent controls"；judge 侧 Source 同语义（`qda/packages/qda-agent/src/qda_agent/components/__init__.py:701-706`）。agent 提交的一切进入**冻结副本**（提交时拷贝 `qda/packages/qda-agent/src/qda_agent/judge/commands.py:741`；交接拷贝 `judge/intake.py:148-177`）。
2. **路径按可见性分类**：ledger 里 agent 路径截 300 字符只作标识（`qda/packages/qda-agent/src/qda_agent/judge/ledger.py:30/48-50`），宿主从不拿它 open。
3. **每 run 私有 CLI 配置目录**：防 agent 植入 CLAUDE.md/AGENTS.md 改变自身指令（`qda/packages/qda-agent/src/qda_agent/isolation/cli_signin.py:445-474`）；minimal 空根的理由——"read-only root still answers connect()"（`isolation/wall.py:110-124`），只读≠无侧信道。

**supervisor 只记录不拦截**（`qda/packages/qda-agent/src/qda_agent/flow.py:915-917`；watchdog 连停 3 次才 fatal `flow.py:139`）。哲学=物理收权（冻结副本+白名单+私库目录）为主、检测（污染扫描 20 词滑窗，审计 §2.5）为辅，从不依赖模型自愿配合。

**审计 §2.13 四条相关版本差**（详见 §11）：gencheck 降级为可选工具（第 1 条）；收据链默认关（`qda/packages/qda-agent/src/qda_agent/judge/config.py:488/492`，第 2 条）；supervisor 只记录（第 3 条）；大文件跳过污染扫描（第 10 条）。**结论：发布版默认是"低配隔离"机器，论文级隔离是显式配置出来的**——迁移者必须知道默认值站在哪边。
### 3.5 调度即预算：单队列、墙钟折算、快照、插队、不启动超时作业（对应问题 7）

**论文口径**（论文 p.7 L681-691）：单一优先级队列；KL 评分与检查作业优先于 agent 构建；中位排队 5 秒；72% 预算占用（未占用部分=排队间隙与排空）。语义要点：**调度器是预算的唯一执行者**——agent 无权决定什么先跑。

**发布版源码的对应物**：

- 单一优先级队列：qsched，judge 作业跑宿主、agent 作业走 Isolation.job（`qda/packages/qda-agent/src/qda_agent/sched/queue.py:420-434`）——同队列不同执行面。
- 插队=一个布尔：`judge_first`——"judge jobs (KL/checks) run before agent builds"（`qda/packages/qda-agent/src/qda_agent/sched/config.py:43-44`），不是独立调度算法。
- **墙钟折算**：`wall_s = budget_gpu_hours×3600/卡数`（`qda/packages/qda-agent/src/qda_agent/run_config.py:673-676`）——调度器只认墙钟。发货默认 4 GPU 小时单卡（`qda/packages/qda-agent/configs/search.yaml:7-8`）只是 smoke 尺度，论文实验 64 GPU 小时（论文 p.1-p.2）。
- **超时作业不启动**："No job starts if its expected end passes it"（`qda/packages/qda-agent/src/qda_agent/sched/config.py:82`）——截止后队列里剩下的不开跑，预算是硬顶。
- 排空与宽限：deadline 后 judge 作业 900 秒 grace（`sched/config.py:106`；发货同值 `qda/packages/qda-agent/configs/search.yaml:73-75`）；被杀作业 10 秒（`sched/config.py:49`）。
- 提交时快照脚本（`qda/packages/qda-agent/src/qda_agent/judge/commands.py:741`）——队列执行冻结副本。

**对不上的地方**（审计 §2.6 对照结论）：72% 占用与中位 5 秒是论文实验实测数，发布版没有 instrumentation 复现其采集路径；"中位 5 秒"依赖 judge_first 把读数作业推到队首，isolation 配置不同则延迟结构不同。**可迁移四件套**：单队列+优先级反转（便宜读数先于昂贵构建）、预算=墙钟截止、预计超时不启动、提交即快照——四条均与任务无关。
### 3.6 停止与收尾：GPU 截止、600 秒 finalize、handin 兜底（对应问题 8）

**结束的枚举**：EndKind 六值 DEADLINE/STOPPED/ERROR/FATAL/REFUSED/FINALIZE（`qda/packages/qda-agent/src/qda_agent/flow.py:113-121`），**只有 DEADLINE（预算到期）算正常完成**（`flow.py:1286-1288` completed() 仅 DEADLINE 为真）。FATAL 的一个入口是 watchdog 连停 3 次（`flow.py:139`）。**没有"无改进即停"**——早停判据是可被 agent 绕的语义漏洞（装停滞骗停），墙钟不会被骗，预算不花完不收工。

**故障收尾**：API 连续失败 600 秒即 finalize（`qda/packages/qda-agent/src/qda_agent/flow.py:147-149` FINALIZE_AFTER_S；源码注释写明同一计时也管「磁盘持续低于本 run 的空闲下限」）——agent 掉线≠搜索报废，judge 把已积累候选收尾。出口三分 deadline/STOPPED/FINALIZE（`flow.py:951-958`），收尾强制 `Budget(duration=left, graceful=False)`（`flow.py:996-997`）。

**终选规则**（这节的精华）：`qda/packages/qda-agent/src/qda_agent/judge/final_rules.py:1-26` docstring 写明契约——handin 列表最新优先取第一个通过全部检查者；早列表回退；**agent 从未 handin（候选 0）时的兜底在 `handin` 规则内部**——`Handin.decide()` 无有效 hand-in 即返回 candidate 0 as-is、`chosen_by="fallback_candidate0"`，没配 baseline 则 "no valid hand-in, and no baseline is configured"（`final_rules.py:384-392`）。默认规则只有这一条（`default_rules()` 返回 `[Handin()]`，`final_rules.py:426-428`；字段默认 `default_factory=default_rules`，`judge/config.py:435-437`；发货配置 `configs/search.yaml` 未设 `judge.final_rules`）。注册表（`final_rules.py:50-60`）列出的是四个内置规则 baseline / best_metric / handin / last_valid，按用户配置的顺序逐条尝试（`judge/config.py:219-222`），**不是**一条默认的兜底链（此处初稿写错，主会话验收时更正）。另有一个磁盘例外：hand-in 因磁盘空间被拒、或构建在空闲下限被停时，改取「hand-in 列表与已打分合格构建」中的最佳读数，再与 candidate 0 的 KL 读数比，谁好取谁（`final_rules.py:329-364`）；无权重的冻结副本永不被选（`final_rules.py:326/367`）。关键句原文：**"The judge adds no check and does not rank the scored builds; the agent decides, and `gencheck` is its tool, never forced"**——终选权在 agent（handin 表达），judge 只做形式校验与兜底；chosen_by 记录用了哪条规则（审计 §2.7）。**可迁移**：正常结束唯一化、故障路径也 finalize 不 abort、终选=显式 handin+确定性兜底——无人值守的收尾不能依赖 agent 最后一刻配合。
### 3.7 任务书：跨模型跨精度、点名禁用项、反 Goodhart 句式、notes/ 记忆（对应问题 9）

**一份任务书跨所有实例**：附录 E 模板在 12 个模型×精度组合上只改变量（模型名/位宽/预算行/基线行），方法论段一字不改（Table 10 十节全文，论文 p.19）；变化规则原文 "It names no method to use or to avoid"（论文 p.18）——**不点名任何方法**，禁用列表例外。发布版把可变项做成模板变量（tie_line/budget_line/eval_max_tokens 等，`qda/packages/qda-agent/src/qda_agent/prompt/__init__.py:218-230`），差异化全收进配置层。

**反 Goodhart 句式**（发布版任务书原文，`qda/packages/qda-agent/src/qda_agent/prompt/task.md`）：

- "Nothing you can measure here is that evaluation"（L6-7）——开篇就把工作区可测量量与终评脱钩；
- "Nobody will message you during the search"（L12）——无人值守显式声明，堵住"等人确认"的路径；
- KL 盲区自白（L22-24）——主动告知代理指标盲区（诚实性设计）；
- handin 语义（L60-67）："Handing in does not measure... your calls and your risk"——终选声明本身也是不可信信号。

**点名禁用项**：对被测模型已知的病态方法点名禁用（论文附录 E；发布版 task.md 禁用段与按模块位宽允许行 L53）——与 "names no method" 不矛盾：**不指路，只拆桥**。

**notes/ 是唯一跨回合记忆**：跨 build 状态全写在 `notes/`（REPORT.md+state.md，`qda/packages/qda-agent/src/qda_agent/prompt/task.md:89-91`），resume 第一句=先读 notes 再 `kl list`（`qda/packages/qda-agent/src/qda_agent/prompt/__init__.py:45-69`）——**记忆是 agent 写给自己的文件，harness 不代管上下文**；goal 单条（`flow.py:921`）不随回合膨胀。**可迁移五要素**：变量模板化、方法论段实例无关、反 Goodhart 句式前置、禁用项显式、记忆=自写文件+resume 先读。
### 3.8 agent 的自主行为：自生成数据、自写训练代码、日志诊断（对应问题 10）

论文 §6.4（论文 p.9-p.10）记录了 agent 拿到四个动词+中立任务书后实际长出的行为——"给自由后会发生什么"的少数有账本的实证：

- **12/12 自生成校准数据**：全部 run 用被量化模型自己生成的数据做校准/蒸馏，不用默认开源数据集。
- **10/12 量化模型自身的答案**：蒸馏目标用模型自己的输出（自蒸馏）。
- **5/12 保留自写训练代码**：为配料外方法（如 scale distillation）现写训练管线并留在最终配方——终产物里有 agent 写的代码，是 §2.1 条件 4 的直接后果。
- **三个自诊断实例**：从构建日志定位 Adam epsilon 不当、scale 零梯度、跳过 FP8 蒸馏的失败原因并修正（论文 §6.4）。
- **改进分布**：KL 降幅最大步骤=旋转 5、蒸馏 4、自生成数据 2、FP8 scale 1（论文 §6.4）——搜索重心与人类先验（先换量化方法）不同，重工程步骤占比高。

**哪些行为值得在别的任务上预期**：(a) agent 把"数据"当第一自由度——凡校准/示例数据可换的任务，自生成几乎是默认行为；(b) 给了写码通道就写训练/求值代码并保留——终产物审计面扩大，agent 代码要进供应链审查；(c) 日志可读时 agent 做归因诊断而非盲目重试——QDA 的解法是只给构建侧日志（judge 侧打分细节封死），隔离与诊断的张力这样调和。**不应对称预期**：这些行为发生在 64 GPU 小时+明确读数的条件下；反馈太稀疏（只有终评）时 agent 退化为盲猜，§6.4 的行为记录不再适用。

## 4. 消融与定量结论

主结果摆正坐标（论文 p.1-p.2 摘要与引言+论文 p.8 Table 2/3）：12 个模型×精度组合平均精度恢复 +0.9/+1.4/+2.2 点（W4A16/W4A8/W3A16，对最强公开配方）；个别组合超 BF16 基线（Qwen3.8 W4A16 79.8 vs 79.5，论文 p.8）；最惨烈档 R1-Llama W3A16 40.0 vs GPTQ 33.9 vs GSQ 27.3（论文 p.8 Table 3）；单点 NVFP4 恢复 GLM-5.3-Flash 98.3%（论文 p.1-p.2、p.8 Table 3）。

| 实验 | 设置 | 结果 | 成立范围 | 页锚 |
|---|---|---|---|---|
| greedy agent | 每步只选当前 KL 最优（同一套库与评测） | QDA 全配置胜 0.2–1.2 点；**W4A16 档仅差 0.1** | 同预算同库；差距随精度档升压才拉开——预算紧或低难度档时贪心接近够用 | 论文 p.9 Table 5 |
| ASHA | 预定义异步超参搜索（非 agent） | QDA 全配置胜 0.2–1.2 点 | 只对比了 ASHA 一种；不能推广到一切预定义搜索 | 论文 p.9 Table 5 |
| w/o infra | 去掉可组合量化库，agent 从裸 PyTorch 开始 | QDA 领先 0.2–0.5 点；代码量 3.1k→1.1k 行；**从不尝试旋转**（QDA 中旋转是 KL 降幅最大类别，5/12）；GPU 失败率 6.6% vs 3.1% | 结论="基础设施塑造搜索空间"：没有现成旋转实现，agent 整个搜索期从未造出一个；不是"任何库都行"，是他们这套 | 论文 p.9 |
| Agent + ModelOpt | agent 可调商用自动量化器（NVIDIA ModelOpt），**允许直接在测试基准上选型** | 仍低 QDA 0.5–1.3 点 | 核心资产是"KL 代理+隔离评测器"组合而非 agent 本身；给 agent 终评通道（Goodhart 全开）也不敌 | 论文 p.9 |
| 固定配方 | 最强公开配方直接套（非独立重跑） | W4A16 四模型超其它公开配方但低于 QDA；Qwen3.5 的 W4A8/W3A16 落后 QDA 2.2/5.0 点 | Table 4 是公开数字直接对照非本文重跑（精读验收批注第 3 条：Table 4 括注配对无意义，已勘误） | 论文 p.8 Table 4 |

**这些结论不能说明什么**：

1. **不能说明 agent 搜索普遍优于预定义算法**——对照只有 greedy/ASHA 两个弱代表，贝叶斯优化/演化策略未测（论文 p.9）。
2. **不能说明模型无关**——实证全部来自 Claude Opus 5.5（论文 p.7、p.17）；codex/dsh 后端无论文级数字（审计 §2.8）。
3. **不能说明跨任务泛化**——只有 PTQ 一个域。
4. **不能说明数字可复现**——发布版默认与论文配置有 15 条系统性差异（§3.4/§11），public 工具集直接拒绝启用（`qda/packages/qda-agent/src/qda_agent/toolsets.py:241-252`），**w/o-infra 消融在发布版无法原样重跑**（审计 §2.13 第 11 条）。
5. **不能说明 72%/5 秒是可复现的调度性能**——发布版无对应 instrumentation（§3.5）。

## 5. 模式卡速查表

| 构成要素 | 论文口径 | 发布版口径 | 可迁移做法 | 锚 |
|---|---|---|---|---|
| **代理指标** | KL top-k 桶估计（k=128），vLLM serving kernel 内算；350–990× 便宜；排序一致 82% | 独立包 qda-kl；kl_noise 只收实测值、None 则 tie 句不渲染 | 与终评同路计算+实测标定噪声带+开跑前标排序一致性 | 论文 p.4-p.5；`judge/config.py:441-443`；`prompt/__init__.py:223` |
| **二级检查** | 长生成检查为循环例行第 4 步；"截断数是我盯的信号" | gencheck 降级为可选工具，gates nothing，配置默认注释 | 哨兵=agent 无法优化的整数计数，不做门 | 论文 p.4/p.6；`components/__init__.py:269-278`；`configs/search.yaml:69-72` |
| **能力封套** | 四动词；沙箱无 GPU 无网络 | 同+宿主白名单+薄客户端一行 JSON RPC | 同步短等待+提交时资源校验+白名单在宿主 | `commands.py:1/21/36`；`prompt/task.md:41`；`judge/host.py:626-635` |
| **信息隔离** | held-out/打分细节/账本三问全封 | 默认 level=none（held-out 可读）；不信任 agent 路径/冻结副本/私有 CLI 目录一致；收据链默认关 | 物理收权为主检测为辅；默认值要审——发货默认低配 | 论文 p.7；`run_config.py:232`；`isolation/snapshot.py:1-9`；`judge/config.py:488/492` |
| **调度与预算** | 单队列+读数插队；中位 5 秒；72% 占用 | judge_first 布尔；wall_s=预算×3600/卡数；超时不启动；900s 排空 | 单队列+优先级反转+预算=墙钟+超时不启动+提交即快照 | 论文 p.7；`sched/config.py:43-44/82/106`；`run_config.py:673-676` |
| **停止与收尾** | GPU 截止为唯一正常结束；API 挂 600s finalize | EndKind 六值仅 DEADLINE 真；无"无改进即停"；终选 handin→候选 0 兜底 | 正常结束唯一化+故障也 finalize+显式 handin+兜底 | `flow.py:113-121/139/147-149/1286-1288`；`judge/final_rules.py:1-26/384-392` |
| **任务书** | 一份跨 12 组合；不指方法只拆桥 | 模板变量渲染差异；notes/ 唯一跨回合记忆 | 变量模板化+反 Goodhart 前置+记忆=自写文件 | 论文 p.18-p.19；`prompt/task.md:6-7/12/53/60-67/89-91`；`prompt/__init__.py:45-69` |
| **记忆** | notes/（REPORT.md+state.md） | 同；goal 单条不膨胀 | harness 不代管上下文 | `prompt/task.md:89-91`；`flow.py:921` |
| **监督** | watchdog 语义 | 只记录不拦截；连停 3 次才 fatal | 监督记录化，隔离强制化 | `flow.py:139/915-917` |
| **后端** | Claude Code v2.1.303+Opus 5.5 单后端 | hmz 驱动 claude/codex/dsh 可换；五要素契约 | Backend 五要素（模型/CLI 目录/会话日志/恢复/凭据注入） | 论文 p.7、p.17（单后端）；`agents.py:132-172/223-260`；审计 §2.8 |

（源码锚均相对 `qda/packages/qda-agent/src/qda_agent/`，下同。）

## 6. D1-D14 定位表

（维度定义见 `audits/DISPATCH-AUDIT.md` 速查表；本表只写 QDA 的钉法。）

| 维度 | 本模式怎么钉 | 锚 | 状态 |
|---|---|---|---|
| D1 定位边界 | 封闭流程外壳：通用 agent 关进四动词循环，无 GPU 无网络；任务适配由设计前置保证（§2.1 判定式） | `prompt/task.md:41`；论文 p.1-p.2 | 钉死 |
| D2 模型层 | 每 run 单后端单模型（默认 claude-opus-5-5），无路由混用；换后端=换 run | `agents.py:132-172`；`configs/search.yaml:20` | 钉死（单档） |
| D3 Loop/Harness | 四步循环+墙钟截止+600s finalize+watchdog 3 次 fatal；出错修复归 harness 不靠 agent 自觉 | `flow.py:113-121/147-149`；`judge/commands.py:617-621`；`sched/config.py:82` | 钉死（本卡主体） |
| D4 工具层 | 四动词白名单+薄客户端一行 JSON RPC；无 MCP、无预载（`--help` 按需） | `judge/host.py:626-635`；`commands.py:82-93`；`prompt/__init__.py:361-367` | 钉死（极简面） |
| D5 记忆 | notes/ 自写文件唯一跨回合记忆；resume 先读；harness 不代管上下文 | `prompt/task.md:89-91`；`prompt/__init__.py:45-69` | 钉死 |
| D6 规划分解 | goal 单条不分解、无计划-执行分离；"计划"只在 agent notes 里 | `flow.py:921` | 弱（有意不管） |
| D7 多 agent | 单 agent 单队列；无编排无 mesh | ——（结构性缺席） | **不涉及** |
| D8 安全 | 权限强制在 harness 层（白名单+冻结副本+私有 CLI 目录），检测只做审计（tamper_check 自陈 detection not prevention）——与"基础设施层强制"一致（DISPATCH 表 building p.359-361） | `judge/host.py:626-635`；`isolation/snapshot.py:1-9`；`run_config.py:220-223` | 钉死 |
| D9 数据底座 | 校准数据本身是搜索自由度（12/12 自生成）；held-out 以 kl_holdout_ref 并集过滤，声明不一致拒开跑 | 论文 p.9-p.10；`judge/config.py:446-449` | 部分（数据=变量） |
| D10 开发流程 | 无 CI/测试纪律结构；唯一相邻证据=w/o infra 的代码量与失败率账 | 论文 p.9 | 弱 |
| D11 评测 | **本卡就是评测工程卡**：代理指标标定+噪声带+二级哨兵+终评隔离+终选兜底；与"基准腐烂"相对（DISPATCH 表 building p.335），QDA 解法=不让 agent 碰基准 | 论文 p.4-p.7；§3.1/§3.2/§3.4 | 钉死（核心） |
| D12 框架选择 | 全自研（qda 三包+hmz），不用 agent 框架；协议薄到一行 JSON 而非 MCP | `commands.py:82-93`；审计 §2.8 | 钉死 |
| D13 部署运维 | 重试=wait 590s；熔断=600s finalize；幂等=提交即快照+重打分恒等；可观测=账本+audit——与重试/熔断条目同构（DISPATCH 表 building p.313-318） | `commands.py:21`；`flow.py:147-149`；论文 p.5 | 钉死（研究级） |
| D14 落地形态 | 研究原型：论文级隔离需显式配置，发货默认低配——工程折衷留在默认值里 | `run_config.py:232`；`judge/config.py:488/492` | 部分 |

## 7. 迁到别的任务要重写什么

以审计 §4.2/§4.3 为据，结论：**学它就学全套设计决定，搬代码只能搬骨架**。

### 7.1 骨架可拆（换任务时保留的结构件）

- **注册表机制**：agent 后端、工具集组件、终选规则、judge 命令与处理器全是按名字登记的插件（`qda/packages/qda-agent/pyproject.toml:31-32`、`qda/packages/qda-agent/src/qda_agent/agents.py:132-172`、`toolsets.py:100-134`、`judge/final_rules.py:132-172`、`judge/config.py:997-999`）。换任务=写插件换任务书/评分模板/终选规则，保留 judge+隔离+调度骨架（审计 §4.2）。
- **进程外集成接口**：`qda-agent run` 当子进程，只读 run 目录的 `FINAL.json`/账本/`flow.jsonl`（审计 §4.2）——收尾产物自描述，不锁死在进程内。
- **预检三件**：路径分类、API 探针、墙自检（`qda/packages/qda-agent/src/qda_agent/run_sources.py:1-30`、`api_route.py:1-15`、`isolation/wall.py:950-951`）——把事故变成开跑前的失败（审计 §4.3 第 4 条）。

### 7.2 核心难拆（换任务时基本重写）

- **三包绑定**：引入 qda-agent 连带引入 qda-quant 与 qda-kl（`qda/packages/qda-agent/pyproject.toml:11`，审计 §4.2）——量化库对别的任务是死重。
- **flow.py（1838 行）+prepare.py（2327 行）单文件承载**循环、任务书拼装、judge 启动、预检、重试、收尾全逻辑（审计 §4.2）——领域无关与量化特定缠在一起，拆骨架成本接近重写。
- **hmz 私有耦合**：隔离层建在 hmz Fence/Proxy 之上且有私有属性访问（`qda/packages/qda-agent/src/qda_agent/flow.py:255-277`、`backends.py:34-75`）；版本守卫严格相等——hmz 非 0.2.2 就放弃复用会话（审计 §4.2）。
- **无兼容承诺**：0.1.0 注册表与配置字段无可查承诺（`qda/CHANGELOG.md:3` 只有一条，审计 §4.2）。

### 7.3 设例一：编译选项搜索（**设例，无实证，仅推演**）

任务：为推理 kernel 搜编译 flag/tiling 组合。**judge**＝build 变"编译+正确性测试"，终评=真实 workload 端到端延迟（贵）；**代理指标**＝短 batch 微基准延迟+对 golden 输出的容差通过率——盲区与 QDA 同构（微基准看不到长时稳定性与真实 batch 分布的 cache 效应），二级检查补各 batch size 下正确性/OOM/告警计数（§3.2 原则直接适用）；**动词面**＝compile/bench/report/handin，提交时校验单次编译时长（§3.3 门口拒）。Goodhart 面：held-out workload 集不可见，否则 agent 向微 benchmark 特化——与 kl_holdout_ref 并集过滤（`judge/config.py:446-449`）同构。

### 7.4 设例二：RAG 配方搜索（**设例，无实证，仅推演**）

任务：搜 chunk×embedding×检索参数×reranker×prompt 组合。**judge**＝build 变"固定语料快照上建索引"，终评=人工/强模型评审答案质量（贵）；**代理指标**＝开发集 hit@k+延迟——盲区：检索命中≠答案质量，二级检查补失败模式计数（无引用/引用不存在页/拒答数）；**动词面**＝index/retrieve/report/handin。Goodhart 面：摸到评测 query 集会过拟合检索参数；而"数据是第一自由度"（§3.8）在此同样成立——agent 自生成 query 校准恰是论文证明有效的行为，前提是终评 query 封死。

## 8. 与其他证据的对照

**与三个 CLI 型 harness（codex / pi-mono / deepseek-harness）**：同属不同种——它们是通用编码 agent 的 harness（问题="开放域怎么安全干活"），QDA 是**把通用 agent 关进封闭流程的外壳**（问题="反馈/资源/终评每一侧怎么不可被 agent 重新谈判"）。三点差异：

1. **权限模型方向相反**：codex 用"项目信任+OS 沙箱+审批"闸副作用、人在场交互（`audits/codex-AUDIT.md` §1.1/§2.5）；QDA 预算与信息都是单向接口（§3.3/§3.4）。前者保留通用能力，后者只留"写构建脚本"。
2. **循环所有权不同**：codex/pi-mono 的 turn 循环归 agent、人可随时插入（`audits/codex-AUDIT.md` §2.2；pi-mono 见 `audits/pi-mono-AUDIT.md` D3 节）；QDA 循环归 judge/sched，agent 是被调度客体（`prompt/task.md:12`）。deepseek-harness 同为 turn/loop 结构（见 deepseek-harness 审计 D3 节），且 dsh 是 QDA 三后端之一（`agents.py:241-260`）——**CLI harness 决定 agent 怎么想，QDA 决定它能做什么、看到什么**。
3. **终评问题的有无**：三者的成功判据在人类那里；QDA 整张卡为"贵目标函数+Goodhart"存在（§2.1 条件 1/5）。

**与 P1（REA 逆向 Claude Code 机制卡）**：QDA 的 agent 就是 Claude Code v2.1.303+Opus 5.5（论文 p.7、p.17），但 P1 揭示的引擎内部机制（file-state/autocompact/遥测）在 QDA 里不被依赖——CLI 只是 Backend 五要素（`agents.py:132-172`），且私有化 CLI 目录防的恰是 Claude Code 自身指令文件机制被滥用（`isolation/cli_signin.py:445-474`）。正面呼应一处：工具说明不预载（`prompt/__init__.py:361-367`）与 P1 记录的 skill 按需加载（`projects/p1-claudecode-rea-harness.md` 机制清单）同构。

**与 P6（本机钉版坑）**：同一问题（无人值守长任务故障恢复）的两面。QDA 做进 harness：600 秒 finalize（`flow.py:147-149`）、notes/ 记忆+resume 先读（`prompt/task.md:89-91`）、重打分恒等保 evaluator 幂等（论文 p.5）；P6 是外部恢复实践：watchdog+断点续跑+每写完即落盘（`projects/p6-local-harness-lessons.md` A-E 组）。共同教训：**故障恢复不能假设生产者配合**——候选 0 兜底链（`judge/final_rules.py:50-60`）与 P6"盘上产物先独立验收"是同一原则的两种实现。

## 9. 对 Agent 设计的启示

1. **代理指标必须与终评同路计算**：KL 在 vLLM serving kernel 内算，连部署路径误差一起测（论文 p.5）——离线指标与线上行为的缝是 agent 最先钻的洞。
2. **噪声带只收实测值**：`kl_noise` "Only a measured figure belongs here"（`judge/config.py:441-443`），未标定时 tie 句不渲染（`prompt/__init__.py:223`）——宁可缺功能，不上拍脑袋数。
3. **先标定"重测恒等"再信代理指标**：同 checkpoint 重打分完全相同，变异全来自 build（论文 p.5）——evaluator 幂等是后续统计的地基。
4. **排序一致性开跑前标一次**：82% vs layer-wise 73%（论文 p.5）——代理指标的资格是标出来的不是宣布的。
5. **哨兵指标必须是 agent 无法优化的计数**：四整数（`judge/ledger.py:34`），做门反被绕（`components/__init__.py:269-278`）。
6. **代理指标的盲区写进任务书**："kl cannot see behaviour..."（`prompt/task.md:22-24`）——诚实告知比让 agent 猜安全。
7. **读数最小化是隔离的第一道墙**：格式化标量行 "nothing else"（`judge/ledger.py:192-203`）——隔离的一半在格式层完成。
8. **隔离默认值要审**：发布版 level=none（`run_config.py:232`）、收据链关（`judge/config.py:488/492`）——论文级隔离是显式配出来的（审计 §2.13）。
9. **调度权一寸不给 agent**：单队列+judge_first+墙钟+超时不启动（`sched/config.py:43-44/82`；`run_config.py:673-676`）；agent 只能同步 wait 590 秒（`commands.py:21`）。
10. **正常结束唯一化+故障也收尾**：仅 DEADLINE 算完成（`flow.py:1286-1288`）、600 秒 finalize（`flow.py:147-149`）+`handin` 规则内置的候选 0 兜底（`judge/final_rules.py:384-392`）——收尾不依赖 agent 配合。
11. **任务书不指路只拆桥**："It names no method to use or to avoid"（论文 p.18）+禁用项例外——引导句收窄搜索空间，禁用句只堵已知的坑。
12. **反 Goodhart 句式前置且具体**："Nothing you can measure here is that evaluation"（`prompt/task.md:6-7`）——在策略形成前脱钩。
13. **基础设施塑造搜索空间**：w/o infra 里 agent 从不尝试旋转（论文 p.9）——库里没有就等于不存在；**给什么组件比给什么指令更能决定搜什么**。
14. **预期 agent 把数据当第一自由度**：12/12 自生成数据、10/12 自蒸馏（论文 p.9-p.10）——数据通道要先设计好隔离（kl_holdout_ref 并集过滤，`judge/config.py:446-449`）。
15. **把事故变成预检**：路径分类/API 探针/墙自检开跑前跑完（`run_sources.py:1-30`、`api_route.py:1-15`、`isolation/wall.py:950-951`，审计 §4.3 第 4 条）——晚发现的故障是预算，早发现的是错误消息。

## 10. 照搬清单与不要照搬清单

### 10.1 照搬（跨任务成立的设计与结构）

1. **judge 永不跟随 agent 控制的路径**：原则写进模块开篇并贯彻到每个调用点（`qda/packages/qda-agent/src/qda_agent/isolation/snapshot.py:1-9`）；agent 路径只作标识截 300 字符，宿主从不 open（`judge/ledger.py:30/48-50`）。
2. **提交即冻结快照**：队列执行提交时刻的拷贝（`judge/commands.py:741`；`judge/intake.py:148-177`）——重放语义干净。
3. **每 run 私有化 CLI 配置目录**：防植入 CLAUDE.md/AGENTS.md（`isolation/cli_signin.py:445-474`）。
4. **终选=显式 handin+确定性兜底**：judge 不加检查不排名、chosen_by 记录、候选 0 有出口（`judge/final_rules.py:1-26/384-392`）。
5. **预计超时不启动+预算=墙钟折算**：预算是硬顶（`sched/config.py:82`；`run_config.py:673-676`）。
6. **噪声带只收实测值、未标定不渲染**（`judge/config.py:441-443`；`prompt/__init__.py:223`）。
7. **哨兵=agent 无法优化的计数**：GEN_FIELDS 四整数（`judge/ledger.py:34`），文本留 judge 侧（`components/__init__.py:269-278`）。
8. **空根优于只读根**："read-only root still answers connect()"（`isolation/wall.py:110-124`）——可见性按能力算不按权限算。

### 10.2 不要照搬（发布版默认值与耦合，以审计 §5 P0-P2 为据）

1. **默认 level=none**：作业裸跑、held-out 可读、hold_problem 返回"无问题"（`run_config.py:232`、`isolation/levels/none.py:111-122`、`isolation/__init__.py:206-207`；审计 §5 P0-1）——应默认 sandbox。
2. **收据链默认关**：任务书渲染 "Build-receipt policy: disabled"（`judge/config.py:488/492`；`prompt/__init__.py:298`；审计 §5 P0-2）——"提交物由该配方构建"只剩 agent 自述。
3. **凭据可达面**：token 留在回合环境、none 级文件登录是指向用户原文件的符号链接（`isolation/cli_signin.py:87-94/528-535`；审计 §5 P0-3）。
4. **账本不在受信清单**：none 级 agent 可写审计记录（`isolation/trusted.py:177-207`；审计 §5 P0-4）。
5. **污染扫描跳过大文件**（`judge/contamination.py:50/142-149`；审计 §5 P1-1）与论文全量扫描（论文 p.17）不一致。
6. **supervisor 只记录不拦截**（`flow.py:915-917`；审计 §5 P1-6）——无强制力的监督=事后新闻。
7. **hmz 私有耦合+严格相等版本守卫**（`flow.py:255-261`、`backends.py:34-75`；审计 §5 P2-1）——私有接口访问要用适配模块收敛。

## 11. 勘误与版本差

**论文精读侧的勘误（2 条）**：其一，"13 个月"为精读写手算错，搜索期为 2025-10 至 2026-09 共 12 个月（`papers/qda-2611.23388-DEEPREAD.md` 文末主会话验收批注第 1 条）；其二，Table 4 段一句括注配对无意义（同批注第 3 条）。本卡 §4 已按勘误口径表述。

**论文/文档 vs 发布版源码的十五条版本差**（审计 §2.13 全表压缩，分四组；引用详锚见审计）：

| 组 | # | 差异一句话 |
|---|---|---|
| **A. 隔离降级**（1/2/3/10） | 1 | 论文：提交前长生成检查最长 81,920 token（论文 p.19）→ gencheck 不设门、默认 8192/硬顶 32768、配置整段注释 |
| | 2 | 论文：checkpoint 必须由队列作业写出 → 收据链默认关、渲染 "disabled" |
| | 3 | 论文：supervisor 沙箱外检查每次调用 → 只记录不拦截，Codex 事后补录 |
| | 10 | 论文：可读文件全量污染扫描（论文 p.17）→ .safetensors 与 >64 MiB 跳过 |
| **B. 任务书与命令**（4/5/6/7/8/9） | 4 | 论文 `handin submit` → 实为 `handin DIR [DIR...]` 后替前 |
| | 5 | 论文禁止按模块位宽（论文 p.19）→ 任务书明确允许 |
| | 6 | 论文有 `kl log`/`kl sens` → 只有 `kl list`/`kl show ID` |
| | 7 | 论文"打平就换路线"→ tie 提示只在 kl_noise 实测时渲染 |
| | 8 | 论文 Data 段"数据不得含评测题"→ 发布版 Data 段无此句，仅 Scope 段有 |
| | 9 | 论文：不含方法的兼容包 → source 是可读写库副本，agent 可改 |
| **C. 消融不可重跑**（11） | 11 | 论文 w/o-infra=普通队列四命令 → public 工具集拒绝启用 "not available yet" |
| **D. 文档漂移**（12/13/14/15） | 12 | docs 称 Codex 用 gpt-6.2-sol → 源码默认 gpt-5.6-sol |
| | 13 | docs 称 contamination none → 发货 ngram+guard |
| | 14 | 注释称 strict 才断网 → sandbox/strict 同实现，strict 只多 pid:shared 预检 |
| | 15 | 论文 $69 token 成本 → hmz 价目表牌价，表外模型无数字 |

对写作的影响：A 组支撑 §3.4"发布版默认是低配隔离机器"；B 组第 7 条是 §3.1 噪声带证据面；C 组进 §4 第 4 条；D 组第 14 条提醒**级别名与实际墙强度无关，审配置审到实现**。复现论文要打开的开关：level 改 sandbox/strict、收据链 on、gencheck 启用并调 eval_max_tokens、kl_noise 实测填入、污染扫描补大文件——w/o-infra 消融无解（审计 §2.13 结语）。

## 12. 未覆盖项

**沿用审计 §4.6**（细节见该节）：hmz 只读了被 QDA 调用的路径；judge 侧 startup/jobs/checks/custody/final_rules 其余规则体等未深读；verify/reproduce 等文档未读；论文附录 D/F/G 未对照；20-gram 预过滤位置、sentry-sdk 是否外发数据未裁定；**没有运行过任何代码**，行为结论全部来自读源码与文档。

**本卡自己的空白**：

1. 论文 p.11-p.16 未逐页精读（本卡整页核了 p.1-p.10、p.17-p.19）；附录 A/B 与 Figure 7 细节依赖精读转述。
2. 精读批注 5 条只处理第 1、3 两条勘误；第 2/4/5 条为补充说明，未引用。
3. §3.5"发布版无对应 instrumentation"转引审计 §2.6，未逐行核对 sched 实现。
4. §7 两个设例是推演，无实证。
5. 发布版未实际运行（只读纪律）；论文为单次搜索运行，跨 seed 方差未报告，§3.8 行为统计是单 run 口径。

---

## 验收记录（主会话 glm-5.4，2026-11-26 20:48）

- **度量**：去锚正文（不计空格、去代码块、去行号锚）19,800；论文页锚引用 109 处；唯一带行号源码锚 121 个，全部界内（扫描器对 `final_rules.py:…` 短名与 `qda/CHANGELOG.md` 两类解析不到文件，人工复核 6 处均存在且界内）。
- **抽验**：源码锚约 60 处（§2.2 / §3.1-3.8 / §7.1 / §10，逐条打印源码行对照）全部相符；论文页锚按页区间正则核了 p.1-p.10、p.17-p.19，p.11-p.16 未核。
- **验收中更正（已就地改）**：①终选兜底——初稿写成「默认兜底规则链 baseline→best_metric→handin→last_valid」，实为默认只有 `handin` 一条规则、候选 0 兜底在 `Handin.decide()` 内（`final_rules.py:384-392/426-428`、`judge/config.py:219-222/435-437`），四处同步改；②CHANGELOG 在仓根不在包内；③页锚十余处——摘要区数字（64 GPU 小时、0.9/1.4/2.2、98.3%、23.3–86.2）初稿集中写「p.3」，实分属 p.1-p.2 与 p.17；350–990× 的原话在 p.2、p.7，3.2–11.7 GPU 分钟在 p.17 App. C；Claude Code v2.1.303+Opus 5.5 与「单后端」在 p.7、p.17；式 5 在 p.5；循环图是 p.5 图 3（初稿写成图 2）；④补充 `FINALIZE_AFTER_S` 同管磁盘下限（`flow.py:147-149`）。
- **未做**：发布版未运行（只读纪律）；p.11-p.16 未逐页核。
