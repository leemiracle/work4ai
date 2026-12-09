# 讲透宇宙（work4ai 五层知识库群 · 顶层总索引）

> 对本机全部收割线（GitHub 仓群/DeepWiki/论文/教学体系）的中文知识产品总库。五层按「产物形态」分流，每层有独立 README 组级索引（2026-11-20 建齐，357 项全覆盖；2026-11-24 增 05-侦/讲透google-research → 358 项；**2026-12-07 对账补登** 11-20 后入层未登记的 9 个单元——02-透 livekit-agents／speech-to-speech、03-查 speech-projects〔空壳〕、05-侦 EdgeSpeech／ModelOps／PaddleSpeech／pipecat-ai／pydantic／TEN-framework → 369 项；同日新建 05-侦/讲透Awesome-Universe（开源弹药库知识镜像：人类手册＋智能体 `_kb`）→ **370 项**；**2026-12-09** 05-侦 增 讲透Voice-Survey（语音知识总汇：20 层语音栈全景＋选型证据＋223 行机读仓表＋操作手册／学习路径／路由 skill，由 `aiplus/voice-survey/` 迁入）→ **371 项**；同日 05-侦 增 讲透Agent-Survey（agent 知识与仓库总汇：人类手册＋2,016 行机读仓表＋agentic 方法论知识包镜像，由 `aiplus/agent-survey/` 迁入）→ **372 项**；同日 05-侦 增 讲透Voice-Landscape（人声 13 族原「仅克隆」66 仓的 DeepWiki 知识层）→ **373 项**）。
>
> ⚠ **五层之外另有 13 个顶层讲透组未归区**（2026-11-17～12-02 各线直接建在 work4ai 根下：讲透AICompiler／CrossBorder／Data2补齐〔2,765 仓〕／huggingface-orgs／minimind／minimind-panorama／Liquid4All／mapping-networks／SWE-agent／togethercomputer／wgpu／mem-bench／ai-labs，另 FLEET-PRODUCTS／nccl-line 为台账类非知识组）——登记在顶层 [README.md「增量登记」](../README.md)，**是否收进五层待用户裁决**，收进前查找时两层都要看。

## 五层导览

| 层 | 项数 | 一句话定位 | 组级索引 |
|---|---|---|---|
| **01-学** | 53 | 教学层：五幕教学体/编号章节/GB/T 13745 学科全景宇宙（数学 33 系列 464 md 最大）/D 学区蒸馏单元（从 02-透 图谱反向蒸馏） | [01-学/README.md](01-学/README.md)（78 行） |
| **02-透** | 104 | 理解层：understand 全链（图谱+ONBOARDING+explain 12 篇）+DeepWiki+paper 精读的仓级深读群；UCCL/KCCL/NCCL/vLLM/SGLang/Chromium（40412n 最大图谱）+语音 agent 框架（livekit-agents/speech-to-speech）所在地 | [02-透/README.md](02-透/README.md)（130 行） |
| **03-查** | 134 | 泛查询层：DeepWiki 全站中文镜像群（MCP 通道）+逆向/eBPF 专题报告；PyTorch 生态/LLM 基建/压缩线/国产基础软件 | [03-查/README.md](03-查/README.md)（160 行） |
| **04-研** | 20 | 研究层：DeepSeek 技术谱系逐论文精读群（模型/数学/多模态/代码/方法/infra 五线），README+paper+deepwiki 三件套同构 | [04-研/README.md](04-研/README.md)（44 行） |
| **05-侦** | 62 | 侦队层：org 全量轮（Android 148/openJiuwen/OpenDCAI…）/主题集群（HKUDS/agent-repos…）/专项侦队/语音与模型操作主题组（EdgeSpeech/ModelOps…）/开源弹药库镜像（Awesome-Universe）/语音知识总汇（Voice-Survey，2026-12-09 迁入）/agent 知识与仓库总汇（Agent-Survey，2026-12-09 迁入）/人声仓群知识层（Voice-Landscape，2026-12-09 建组）的侦察与选型验证产物 | [05-侦/README.md](05-侦/README.md)（91 行） |

## 跨层专题速查

- **多厂商 GPU 通信线**：02-透{UCCL,KCCL,NCCL}+03-查（RDMA 组/国产 GPU 栈）+01-学（D 学区集合通信蒸馏）
- **DeepSeek 全家桶**：02-透{V3,V3.2-Exp,FlashMLA,TileKernels,3FS,DeepSeek-Harness…}+04-研（20 仓论文精读）
- **RL 库**：02-透{Gymnasium,StableBaselines3,RLBaselines3Zoo,baselines}+01-学（RL 学区）
- **推理引擎**：02-透{vLLM,SGLang,MLC-LLM,Xinference,KTransformers,LocalAI}
- **语音 agent／端侧语音线**（2026-12-07 补；2026-12-09 增总入口）：**总入口 [讲透Voice-Survey](05-侦/讲透Voice-Survey/README.md)**（语音知识总汇＋`REPOS.tsv` 223 行机读仓表＋智能体操作手册 `PLAYBOOKS.md`＋个人学习路径 `LEARNING-PATH.md`；路由 skill `voice-stack`）→ 02-透{livekit-agents,speech-to-speech,OpenAI-Whisper}+05-侦{EdgeSpeech,PaddleSpeech,pipecat-ai,TEN-framework,pydantic}；台账在 `aiplus/speech-asr/`（选型研究）/ `aiplus/realtime-asr-agent/`（引擎）/ `aiplus/voice-landscape/`（仓群）；详版分册 2026-12-09 并入讲透Voice-Survey 的 `detail/`（连同概念卡 `detail/CONCEPT-CARDS.md` 与智能体导航 `_kb/`；活语料根仍在 `aiplus/voice-agent-synthesis/`）；66 个原「仅克隆」仓的 DeepWiki 知识层 = [讲透Voice-Landscape](05-侦/讲透Voice-Landscape/README.md)
- **agent／智能体线**（2026-12-09 增总入口）：**总入口 [讲透Agent-Survey](05-侦/讲透Agent-Survey/README.md)**（agent 知识与仓库总汇：人类手册＋`survey/REPOS.tsv` 2,016 行机读仓表＋`agentic-research/` 方法论知识包镜像；路由 skill `agent-atlas`）→ 01-学{讲透Agent〔教程与实战〕, 讲透Prompt, 讲透Context, 讲透Loop, 讲透Harness, 讲透Graph, 讲透ClaudeCode-REA}＋02-透{讲透DeepSeek-Harness, 讲透goose, 讲透A2A, 讲透modelcontextprotocol, 讲透WeKnora…}＋05-侦{讲透Agent〔179 仓知识层〕, 讲透Harness, 讲透AAIF, 讲透browser-use, 讲透HKUDS, 讲透Understand队列}；活语料在 `aiplus/agent-survey/`（总汇）与 `aiplus/agentic-books/`（方法论知识包）
- **开源选型与验证（弹药库，2026-12-07 建并入层）**：05-侦/讲透Awesome-Universe（人类手册＋智能体导航 `_kb`＋skill `ammo-library`）＋候选池与知识层 05-侦{GameAI,ShortDrama,Writing,Finance,AI-10K}＋02-透/讲透TradingAgents；四条产线自己的台账在 `aiplus/{finance,gameai,shortdrama,writing}/`

## 已知跨层事项（2026-11-20 盘点）

1. `02-透/讲透AlphaFold/`（大写）为重复目录（小写版=权威超集、图谱同 md5）——**建议删除待用户确认**。
2. 03-查 与 02-透 跨层同名仓 4 个（分工：03-查=DeepWiki 镜像，02-透=图谱深读）——见 03-查 README 异常节。
3. 03-查 数学名目录空壳 5 个（预留位）；~~01-学 讲透Context 三部曲缺口~~ **已闭环（2026-11-20）**：12 章全补齐，三部曲全成形。
4. SGLang 图谱 json 曾丢已从真源仓恢复（02-透 异常③）。

## 维护约定

- 新仓入层先看该层 README 的产物形态定义；入层后**同 commit 更新组级索引表**（一仓一行）。
- 五层 README 均为盘上实测口径（非上游 README 自述照抄），数字滞后时以盘上为准。
