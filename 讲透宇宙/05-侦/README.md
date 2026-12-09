# 讲透宇宙 · 05-侦 —— 侦察层仓群组级索引

「讲透宇宙」五层（01-学 / 02-透 / 03-查 / 04-研 / 05-侦）中的侦察层：对 GitHub **org 级/集群级**仓群做广域扫描的知识库群，62 个组目录覆盖四类——**org 全量轮**（NVIDIA 645 仓/microsoft 172 仓/huggingface 132 仓等十余个大 org 的 DeepWiki 收录扫描）、**主题集群**（逆向资源八组/Resources-*、RL、Finance、GameAI、ShortDrama、Writing 等 awesome 清单展开）、**专项侦队**（AI-10K 千仓知识基座、KernelAgent 竞对、memory-fleet、AIOS/Harness 生态），以及 2026-11-25 起入层的**语音／模型操作主题组**（EdgeSpeech／PaddleSpeech／pipecat-ai／pydantic／TEN-framework／ModelOps），外加 2026-12-07 入层的**弹药库知识镜像**（Awesome-Universe：开源宇宙测绘＋四线选型评级与验证记录，非 DeepWiki 形态），以及 2026-12-09 迁入的**语音知识总汇**（Voice-Survey：20 层语音栈全景＋选型证据表＋223 行机读仓表＋智能体操作手册与个人学习路径＋路由 skill `voice-stack`，非 DeepWiki 形态；由 `aiplus/voice-survey/` 迁入），以及 2026-12-09 入层的 **agent 知识与仓库总汇**（Agent-Survey：人类手册＋2,016 行机读仓表＋agentic 方法论知识包镜像，非 DeepWiki 形态；由 `aiplus/agent-survey/` 迁入）。产物以 DeepWiki 镜像（`<仓>/deepwiki/`）为绝对主体，大组配 README 状态表（收录/页数/终判），未收录仓走 repo-docs 兜底或放弃清单。

## 总索引表（62 项，按目录名排序；2026-11-24 增 讲透google-research；2026-11-25 增 EdgeSpeech／PaddleSpeech／pipecat-ai／pydantic／TEN-framework；2026-11-28 增 ModelOps；2026-12-07 增 Awesome-Universe 并对账补登前六组；2026-12-09 增 Voice-Survey、Agent-Survey、Voice-Landscape）

规模列为盘上实测：子目录数≈仓数、INDEX.md 计数=DeepWiki 收录仓数、页=deepwiki 内容 md 计（不含 INDEX/_coverage）。有 README 状态表者以其自述为准。

| 目录 | 一句话定位 | 产物形态 | 规模 |
|---|---|---|---|
| 讲透AAIF | AAIF 基金会 7 仓组（A2A/goose/agentgateway 等） | DW+图谱（组级 README 索引） | 7 仓（6 仓全链 16183n） |
| 讲透Agent | agent 项目集群扫描（下划线 org_repo 命名） | DW | 178 仓 / 9971 页 |
| 讲透Agent-Survey | agent 知识与仓库总汇（由 `aiplus/agent-survey/` 迁入；**agent 线总入口**）：人类手册《Agent知识总汇手册》＋`REPOS.tsv` 2,016 行机读仓表（核心 1,190／相邻 826；深研 A 42／图谱 B／知识层 C／仅克隆 D 四档）＋`UNITS.tsv` 139 知识单元＋`W4AI-UNITS.tsv` 12,844 单元索引；并镜像 `agentic-research/`（agentic-books 方法论知识包：AGENT-METHODOLOGY v1.6、四审计、14 项目卡、15 书卡、`_kb` 导航）与 `ecosystem/`（agent-repos 2549 仓综合报告）；路由 skill `agent-atlas`；非 DeepWiki 形态 | 手册＋机读 TSV＋知识包镜像＋PROGRESS | 仓表 2,016 行；知识单元 139；`agentic-research/` 182 文件（2026-12-09） |
| 讲透agent-repos | 系统与仿真基础设施集群（gem5/k8s 系/CIRCT/OpenTitan） | DW | 46 仓 / 1639 页 |
| 讲透AI-10K | AI 宇宙 star≥10k 千仓知识基座（核心 432+生态 576） | DW+README | 1008 仓清单（2026-11-19） |
| 讲透AIOS | Agent OS 生态集群（agiresearch/AIOS 领衔） | DW | 61 仓 / 2984 页 |
| 讲透ai-trending | 趋势仓批量轮（A/B 层）＋trending 周扫新晋仓增补（12-01 六仓、12-07 四仓）＋两仓 understand（mattpocock-skills／taste-skill） | DW+图谱+EX+README | 50 目录；50/50 TRUE_100、内容页 2,335；EX 84 篇 |
| 讲透allenai | allenai org 全量（NLP/学术基础设施） | DW+README | 115 仓 TRUE_100 |
| 讲透Android | android org 148 仓扫描（49 收录/99 未收录） | DW+README | 49 仓 / 998 页 |
| 讲透anthropics | anthropics org 全量（SDK 全家+workshop） | DW+README | 48 仓 TRUE_100 |
| 讲透Awesome-RL-Reasoning-Recipes | TsinghuaC3I RL 推理配方清单 | DW | 1 仓 / 12 页 |
| 讲透Awesome-Universe | 开源宇宙弹药库（`aiplus/awesome-universe` 的知识镜像）：482 索引仓→74,093 项目测绘＋四线（finance/gameai/shortdrama/writing）弹药评级 ★60＋22 项验证记录；含人类手册《开源弹药库手册.md》与智能体导航 `_kb/`（路由 skill `ammo-library`） | 手册＋目录/评级/验证记录＋_kb | 镜像 117 文件 / 8.1MB；`_kb` 34 单元 digest，check PASS（2026-12-07） |
| 讲透browser-use | browser-use 集群 60 仓（27 DW+repo-docs 兜底） | DW+图谱+EX+README | 60 仓；7 仓图谱 2111n |
| 讲透compiler-projects | 编译器项目（shader-slang/slang+unifyai/ivy） | DW | 2 仓 / 97 页 |
| 讲透crossborder-projects | 跨界项目（ALwrity 写作平台） | DW | 1 仓 / 45 页 |
| 讲透DeepRL生态 | awesome-deep-rl 清单展开（RL 库全集） | DW | 30 仓 / 801 页 |
| 讲透deepseek-ai | deepseek 增量仓（dsh-superagent-prototype/HiGHS） | DW | 2 仓 / 69 页 |
| 讲透EdgeSpeech | 端侧语音项目知识组（whisper.cpp／piper／sherpa-onnx／vosk／rhasspy／willow／kokoro 等 25 slug，本地优先筛选） | DW+repo-docs+README | 24 目录；DW 20 仓 / 578 页；repo-docs 3 仓（2026-11-25） |
| 讲透Finance | 金融科技集群（FinRL 系/akshare/记账） | DW | 136 仓 / 4553 页 |
| 讲透formal-methods | 形式化方法（dafny/lean4/verus） | DW | 3 仓 / 119 页 |
| 讲透GameAI | 游戏引擎与 GameAI（GDevelop/Mindustry/aseprite） | DW | 111 仓 / 3925 页 |
| 讲透gnn | GNN 论文清单（thunlp/GNNPapers） | DW | 1 仓 / 20 页 |
| 讲透google-deepmind | google-deepmind org 全量（研究仓为主） | DW+README | 110 仓 TRUE_100 |
| 讲透google-research | google-research org 按 star 降序 Top 100（≥371★：bert/timesfm/ViT/tuning_playbook…） | DW+repo-docs+README | 79 仓 TRUE_100 / 1814 页；21 仓 repo-docs 兜底（2026-11-24） |
| 讲透Harness | agent harness 生态集群（dsh 衍生/评测 harness） | DW | 67 仓 / 2671 页 |
| 讲透HKUDS | HKUDS org 24 仓扫描（LightRAG/CLI-Anything 系） | DW+README | 21 仓 TRUE_100 |
| 讲透huggingface | huggingface org 全量（课程/工具/生态） | DW+README | 132 仓 TRUE_100 |
| 讲透intel-repos | OSINT/安全情报工具集群（sleuthkit/TheHive/nexfil） | DW | 31 仓 / 891 页 |
| 讲透InternLM | InternLM org 轮（lagent 框架） | DW+README | 1 仓 / 21 页 |
| 讲透KernelAgent竞对 | KernelAgent 竞对四仓深度库（DW+图谱+审计） | DW+图谱+OB+EX+REPORT | 4 仓（2026-09-03） |
| 讲透langchain-ai | langchain-ai org 全量（agents 应用层） | DW+README | 29 仓 TRUE_100 |
| 讲透memory-fleet | agent 记忆项目集群（ai-memory/engram/memvid） | DW | 3 仓 / 139 页 |
| 讲透microsoft | microsoft org 全量（研究+框架+工具） | DW+README | 172 仓 TRUE_100 |
| 讲透mit-han-lab | mit-han-lab 增量（kernel-design-agents） | DW | 1 仓 / 19 页 |
| 讲透ModelOps | 模型操作知识库（量化／合并／可解释／评测／安全／Unlearning 等：262 唯一 slug；177 个仓单元＋11 仓源码级图谱精讲＋七张深研卡＋8 张实战经验卡＋《模型操作手册》＋智能体导航 `_kb`；2026-12-09 补齐知识层） | DW+repo-docs+图谱精讲+人类手册+`_kb` | DW 85 仓 / 2511 页；repo-docs 92 仓（2026-11-28）；图谱 11 仓 9,638 节点；`_kb` 33 digest＋跨线指针 240 行 |
| 讲透NVIDIA | NVIDIA org 645 仓全量扫描（最大 org 轮） | DW+README+放弃清单 | 282 仓 TRUE_100；363 未收录 |
| 讲透openai | openai org 全量（工具/SDK/实验仓） | DW+README | 107 仓 TRUE_100 |
| 讲透OpenDCAI | OpenDCAI org >100★ 15 仓（DataFlow 数据清洗家族） | DW+repo-docs+README | 15 仓（2026-11-02） |
| 讲透openJiuwen-ai | openJiuwen-ai org 26 仓全量 | DW+repo-docs+README | 20 DW+6 兜底 |
| 讲透PaddleSpeech | PaddleSpeech 飞桨语音识别／合成工具箱 | DW | 1 仓 / 34 页（2026-11-25） |
| 讲透pipecat-ai | pipecat 实时语音 agent 框架 org 组（pipecat／pipecat-flows／smart-turn／voice-ui-kit／pipecat-esp32 等） | DW+README | 15 目录；DW 14 仓 / 479 页（2026-11-25） |
| 讲透prompt | 提示词泄露/集合仓（CL4R1T4S/prompts.chat 等） | DW+README | 4 仓 TRUE_100 |
| 讲透pydantic | pydantic org 全家（pydantic／pydantic-ai／logfire／FastUI／jiter／mcp-run-python 等） | DW+repo-docs+README | 28 目录；DW 20 仓 / 803 页；其余 repo-docs 兜底（2026-11-25） |
| 讲透Resources-agent-mcp | 逆向资源·agent/MCP 工具（lisa.py/WireMCP） | DW | 60 仓 / 1877 页 |
| 讲透Resources-app | 逆向资源·应用逆向（dnlib/NPatch/ilspy-cli） | DW | 107 仓 / 2751 页 |
| 讲透Resources-collections | 逆向资源·awesome 清单（RE/ghidra/frida） | DW | 20 仓 / 377 页 |
| 讲透Resources-firmware | 逆向资源·固件（ghidra 插件/flash/解包） | DW | 68 仓 / 1670 页 |
| 讲透Resources-game | 逆向资源·游戏（AssetRipper/FModel/重编译） | DW | 74 仓 / 2223 页 |
| 讲透Resources-native | 逆向资源·native/二进制（八组中最大） | DW | 283 仓 / 7483 页 |
| 讲透Resources-protocol | 逆向资源·协议分析（FISSURE/嗅探器） | DW | 49 仓 / 1223 页 |
| 讲透Resources-refs | 逆向资源·参考资料（课程/协议文档） | DW | 34 仓 / 793 页 |
| 讲透Resources-web | 逆向资源·Web/JS（反混淆/debundle） | DW | 44 仓 / 1128 页 |
| 讲透Reverse | storytold 逆向三仓（cadcraft/craft-anything/photocraft） | DW | 1 仓 DW / 40 页 |
| 讲透RL | RL 全集群 565 仓（十层 147 重点+wave2 star>100 扩量；A 层 26/26 收录） | DW+repo-docs+README | 288 仓 DW / 7648 页 + 277 仓 repo-docs（2026-12-07） |
| 讲透ShortDrama | 短剧/语音/创作集群（ChatTTS/AudioGPT） | DW | 63 仓 / 2110 页 |
| 讲透Storytold | storytold org 全家（craft 系列生成工具） | DW | 15 仓 / 618 页 |
| 讲透TEN-framework | TEN 实时对话 agent 框架组（ten-framework／ten-vad／ten-turn-detection） | DW+README | 3 仓 / 129 页（2026-11-25） |
| 讲透THUNLP | THUNLP org paper 仓 top40（star 降序） | DW+repo-docs+README | 40 仓（2026-11-02） |
| 讲透Understand队列 | understand 待办占位（半成品非 DW） | explain+onboarding | 2 仓（everything-claude-code/openclaw） |
| 讲透Voice-Landscape | 人声 13 族仓群里原「仅克隆」66 仓的知识层（2026-12-09 建组；名单取自 Voice-Survey 的 `REPOS.tsv`）：DeepWiki MCP 通道 10 并发批抓＋全层级终判，未收录走 repo-docs 兜底；克隆根 `/usr-data/data2/repos/voice-landscape/` | DW+repo-docs+README | 60 仓 / 1,433 页（终判全 TRUE_100，其中 8 仓 exit 1 系假阴性）＋ repo-docs 5 仓；无文档 1（2026-12-09） |
| 讲透Voice-Survey | 语音知识总汇（由 `aiplus/voice-survey/` 迁入；**语音线总入口**）：20 层语音栈全景（每层「知识 × 代表仓 × 结论」）＋选型证据表（W3 四预设／延迟／许可红线）＋五块资产来龙去脉＋`REPOS.tsv` 223 行机读仓表（核心 188 + 详版增量 35）；配套 `PLAYBOOKS.md`（给智能体的操作手册）、`LEARNING-PATH.md`（给个人的学习路径）；2026-12-09 并入详版分册 `detail/`（7 册＋概念卡 `CONCEPT-CARDS.md`＋4 个教学实验）与智能体导航 `_kb/`（13 单元 digest：索引 → digest → 源件行区间）；非 DeepWiki 形态 | 总汇 README＋PLAYBOOKS＋LEARNING-PATH＋机读 TSV＋PROGRESS＋_selftest＋detail/＋_kb/ | README 413 行；PLAYBOOKS 8 个手册 + 问答配方；LEARNING-PATH 7 阶段 33 题；TSV 223 行 × 22 列（核心 188：DeepWiki 148 仓 4,068 页／图谱 9／明确判级 58／仅克隆 1；增量 35：DeepWiki 32 仓 780 页；2026-12-09 10:26 补抓后）；`_kb/` 13 digest |
| 讲透Writing | 写作工具集群（bibisco/treesheets/AI-Writer） | DW | 45 仓 / 1437 页 |

## 异常盘点（2026-11-20 实测）

1. **空壳目录 1 个**：`讲透`（名字就叫「讲透」，仅含一个空的 deepwiki/ 目录，0 页——疑似建组残留）。
2. **understand 半成品占位**：`讲透Understand队列`（everything-claude-code/openclaw 两仓有 explain/onboarding 但无 deepwiki 产物；everything-claude-code 另在 03-查 有 DW 106 页版本——跨层重复）。
3. **Storytold 线三处交叉**：`讲透Storytold`（org 全家 25 目录）、`讲透Reverse`（其中 3 仓 cadcraft/craft-anything/photocraft，仅 1 仓有 DW）、`讲透crossborder-projects` 均为小容量侦察组，引用 storytold_* 仓时先查 `讲透Storytold`。
4. **无 README 组约 30 个**：Agent/AIOS/DeepRL生态/Finance/GameAI/Harness/intel-repos/ShortDrama/Resources-* 八组/Writing 等（RL 已于 2026-12-07 补建）仅有仓目录+deepwiki 产物，组级状态表缺失——本表规模列即为此实测（子目录数/INDEX 数/页数）。
5. **子目录≠收录数**：各组均有部分子目录无 deepwiki/INDEX.md（未收录仓，部分有 repo-docs 兜底产物，部分为空占位），以「DW 仓」列为准；未收录明细在大组 README 的放弃清单（NVIDIA/browser-use/openJiuwen-ai 等）。
6. **DeepRL生态 与 03-查 RL 线交叉**：本层 `讲透DeepRL生态`（awesome-deep-rl 清单展开 30 DW 仓）与 03-查 的 RL 单仓（d3rlpy/chainerrl 等）存在同名仓不同层收录，定位互补（本层=清单全景，03-查=单仓深读）。

## 使用说明

- **找组**：先按本表三类定位（org 轮/主题集群/专项侦队），大组进其 README 状态表查仓级终判（TRUE_100/未收录/兜底），小组直接 ls 后进 `<仓>/deepwiki/INDEX.md`。
- **查语音**：语音线总入口 = [讲透Voice-Survey](讲透Voice-Survey/README.md)（选型结论、某仓有没有／研究过没 → 其 `REPOS.tsv`；详版分册与概念卡在其 `detail/`），原「仅克隆」66 仓的 DeepWiki 知识层 = [讲透Voice-Landscape](讲透Voice-Landscape/README.md)；再按其 §5 索引进 EdgeSpeech／pipecat-ai／TEN-framework／PaddleSpeech 与 02-透 两仓（livekit-agents／speech-to-speech）。
- **查 agent／智能体**：agent 线总入口 = [讲透Agent-Survey](讲透Agent-Survey/README.md)（选型速查 D1–D14、某仓有没有／研究过没 → 其 `survey/REPOS.tsv` 的 `depth` 列，学习路径 → 其手册 §7），再按其「关联」节进 讲透Agent／讲透Harness／讲透AAIF／讲透browser-use／讲透HKUDS 与 01-学/讲透Agent、02-透/讲透DeepSeek-Harness。
- **收录事实**：DeepWiki 收录与否由其后台决定（收录决定权钉版），本层大量「未收录」仓在组 README 有放弃清单；短窗重探无收益，2-4 周一轮。
- **跨层分工**：本层管广度（org/集群扫描），02-透 管深度（单仓全链），03-查 管泛查询（单仓 DW）；同名仓跨层出现时以 slug 对账。
- **逆向专题速查**：Resources-* 八组+ghidra/REA（02-透）+Reverse/Storytold 线构成完整逆向知识面；配合 03-查 的 讲透eBPF/CUDA-Stack-RE/国产GPU栈逆向 食用。
