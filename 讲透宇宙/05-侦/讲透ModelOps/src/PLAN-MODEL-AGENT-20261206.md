# 模型研究及应用 agent · 总方案（2026-12-06 起草，主会话 5.4）

> 用户令：12-04「1. 研究完所有模型相关的内容 2. 将模型的所有知识转换成智能体易用 3. 做个模型 agent」；12-06「模型研究、真实项目、转智能体易用、提高个人能力；最后综合生成模型研究及应用的 agent」。
> 12-04 两项裁决：范围＝**在途 3 仓＋L 档核心 7 仓**（跳过 ms-swift／lmdeploy／Megatron）；档位＝**精简**（索引＋digest＋路由 skill）。
> 规模纪律：每阶段开工前报规模，长战役给档位（见 [[report-scale-before-long-campaigns]]）。

## 0. 四根支柱 → 一个 agent

| 支柱 | 现状 | 做什么 | 产物 |
|---|---|---|---|
| ① 模型研究 | A/A'/B/C/F 收官；D 档 10 仓全链；ART／LlamaFactory／EasyEdit 在途；L 档 7 仓未开 | 收尾在途 3 仓 → L 档 7 仓 understand 全链 | 23 仓图谱＋ONBOARDING＋explain |
| ② 真实项目 | 本机十几条模型相关实战线，经验散在各线台账与记忆卡 | 从各线台账提炼经验卡（目标／模型与引擎／关键决策／结果／坑／可复用资产） | 10–14 张经验卡 |
| ③ 转智能体易用 | 深研卡 8 张＋catalog 307 行＋10 个图谱单元＋180 个知识单元，无导航 | 复用 agent 线配方：`_kb/`（units／SECTIONS／INDEX／digest）＋路由 skill `model-research-kb` | 模型知识库 |
| ④ 提高个人能力 | 学习轨 skill 已有（learning-methodology／progress-tracker／concept-3layer／expert-track），但没有模型领域的路径 | 六族能力地图＋主题学习路径表＋教学子模式 | 路径表＋agent 教学模式 |
| **综合** | — | `~/.claude/agents/model-ops.md`：研究／应用／教学／知识维护四模式 | **模型研究及应用 agent** |

## 1. 顺序（先让 agent 能用，再随研究增量长胖）

```
Phase 0  agent 线打包（模板）                         ← 进行中
Phase 4a 模型知识首轮＋agent v0（基于已收官部分，约 3 小时）
Phase 1  模型研究收尾：ART DOCS → LlamaFactory → EasyEdit
Phase 2  L 档核心 7 仓
Phase 3  真实项目经验卡＋个人能力轨
Phase 4b 综合生成终版 agent＋盲测
```
理由：研究阶段要跑 7–10 晚，agent 骨架早建就能边用边长；每收官一仓／一线，知识库增量回流一次（`units.tsv` 加行 → digest → `kb_tool.py` 三连 → 抽验）。

## 2. Phase 1–2：研究收尾的固定流水线（沿用 D 档台账口径）

每仓顺序＝`.understandignore` → prepare → 批分析（5.3 工人，本线 ≤2 槽）→ 机器闸（verify／coverage／summary_gate／calls／imports）→ 主会话抽验 → unify → merge（E3 先清零、回补边逐条回源）→ phase4 → LT → finalize → DOCS → 锚验收 → 清 intermediate → 单元 README＋`UNDERSTAND.md` 行。

| 仓 | 现状 | 余量 |
|---|---|---|
| ART | 图谱收官 2500n／4130e；ONBOARDING＋explain 01–04 已落盘未验收 | 验收 → explain 05–12 → 收尾（约 3 小时） |
| LlamaFactory | 38/39 批落盘；LT 骨架已机算 | LF-I（批 37）→ 验收 → merge 链 → LT → DOCS（约 1 晚） |
| EasyEdit | 未开工（55 批／758 文件） | 全链（1–2 晚） |
| peft／trl／verl／dspy／optuna／shap／lm-eval | 未开工；软链仓就地钉旧 HEAD | 每仓 1 晚级（lm-eval 须裁 `lm_eval/tasks/`） |

## 3. Phase 3：真实项目经验卡（候选线；路径开工时逐个 `ls` 核）

某能源客户 4-9 部署（vLLM 16 节点一键部署）／kccl（多厂商集合通信）／mx-perf（沐曦 C500）／speech-asr（端侧语音选型）／realtime-asr-agent／agentbook 模型横评（5.3 系与 4.x 系诚实度）／papers 战役（零 token 循环、1305／1308 处置）／舰队与模型分工（5.4 规划、5.3 写码，并发上限）／数字镜像（端侧记忆＋远程 VLM OCR）／impersonator（端云路由）／国产异构推理研究线／cs-ai-agent 与数学发现系统（模型池与反幻觉）。
每卡一份 digest（同一模板；源件＝该线 PROGRESS／README，行锚回源），数字与结论只取台账原文。

## 4. Phase 4：知识库与 agent

### 4a 首轮（现在就能做）
- `model-ops/_kb/units.tsv`（首轮 24 单元，5 个工人）：**深研卡 8**（00 总纲＋01a／01b／02–06，各 43–84KB）＋**许可审计与勘误账 2**＋**已收官图谱单元 10**＋**流程件 4**（`PROPOSAL-D-understand-queue`、`TASKBOOK-D-GATE-ADDENDUM`、`NOTES-D-art-merge`、`NOTES-D-hf-merge`）。
- **图谱单元的源件＝该单元的 `onboarding/ONBOARDING.md`**（标准八节：这是什么项目／五分钟架构／目录地图／核心子系统深读／新人第一周路线／构建与测试／设计哲学与坑／深入索引；14–36KB、8 个 H2）。单元 `README.md` 只作次源（S 档 5 个仓的 README 仅 1–3KB 且无 H2，不能当源件）：digest 的「局限与勘误」引 README 的覆盖缺口与勘误，**不写行锚**（机器闸只按主源件核锚）；「去哪查」列 ONBOARDING 八节的行区间＋`explain/` 篇目清单＋图谱文件位置。
- 180 个 DeepWiki／repo-docs 知识单元**不写 digest**：进一张机算的「仓索引」（slug／★／族／知识源路径／一句话定位，取自 `catalog.tsv`），由路由 skill 直接查。
- 路由 skill `~/.claude/skills/model-research-kb/SKILL.md`（镜像 agent 线）：按意图路由——选型对比／六族深读／某仓 internals／部署与国产化／许可合规／学习路径／复用流水线。
- agent v0 `~/.claude/agents/model-ops.md`。

### 4b 个人能力轨
- **六族能力地图**：改造（PEFT／编辑／遗忘）· 压缩（量化／合并／蒸馏／上下文）· 理解（可解释／归因）· 安全合规（护栏／红队／许可）· 自动化管理（注册／实验追踪／版本）· 转换部署与获取（导出／服务／端侧／模型库检索）——每族三行：核心概念／本机可动手的仓／深读资料。
- **主题学习路径表**：主题 → digest → 图谱与 ONBOARDING → 深研卡小节 → 书章（book-library）→ 课程（讲透名校课程）→ 论文（本地论文集／kglab）。
- **教学子模式**：先诊断（progress-tracker 口径）→ 三层讲解（concept-3layer）→ 路径与练习；引用一律带源件锚。

### 4c agent 卡要点
- 四模式：**研究**（对比／选型／溯源，结论必须带锚）· **应用**（部署／微调／合并／量化／评测的落地方案与检查单，引用真实项目经验卡）· **教学**（上面 4b）· **知识维护**（新增研究 → 索引与 digest 回流；新教训入账）。
- 模型：5.4（规划／审查／答问）；写码与写 digest 一律派 5.3（fixer／fable 工人）。
- 红线：只用智谱 coding plan；子代理并发 ≤2；镜像站直连；部署类问题以能部署为前提、不深挖源文件；先报规模再开工。
- 断点：`model-ops/PROGRESS.md` 台账节＋本方案。

## 5. 验收

- 研究件：沿用 D 档机器闸＋主会话抽验（固定种子分层抽样、整行回源）。
- 知识库：`kb_tool.py check` 末行 `PASS FAIL=0`；digest 逐份抽 2–4 锚整行回源；章节地图起点机核。
- agent：盲测——只给 agent 卡与路由 skill，派工人答 10 题（六族各 1＋部署 1＋许可 1＋学习路径 1＋真实项目先例 1），核对每题能否按「索引 → digest → 源件」定位并答对；盲测记录进台账。

## 6. 待用户裁决（不阻塞，按默认走）

1. 真实项目经验卡是否包含进行中的线（realtime-asr-agent／mx-perf）——默认：只写已落台账的事实，标注「进行中」。
2. 教学轨是否要「能力自评清单」落成独立文件——默认：要（`model-ops/_kb/learning-path.md`）。
3. L 档 7 仓做完后是否补 ms-swift／lmdeploy／Megatron——默认：不补，靠 DeepWiki。
