# 语音 agent 知识与仓库 · 系统性汇总（详版分册）

> **一句话**：把本机已调研过的语音 agent 相关知识与仓库收拢成一个可引用的入口——三条线的机制级结论（知识）、定稿选型（W3 v0.10）、自研引擎现状、223 行机读仓库总表（公开版，带调研深度档；2 个内部仓只在私有版）、坑、未决项。
> **生成**：2026-12-09 09:08–09:5x，会话 pts/4（PID 17015）。方法 = `deep-research` 卡的 5 阶段（Plan → 盘上定位 → 读结论件 → Synthesize → Report），主会话直读、零子代理；**只汇总、不新增研究，没有重跑任何基准**。时间线与回源抽验见 `PROGRESS.md`。
> **与 `voice-survey` 的关系（先读这条）**：同一道题今天同时发给了两个会话。pts/3 在 09:29 先完成最省档总汇 `aiplus/voice-survey/`（README 321 行 + `REPOS.tsv` 188 仓），**按跨实例协议以先 finalize 者为入口**；本包不覆盖它，定位是**独立交叉验证 + 详版分册**——两边的差异逐项列在 §5，对方的 4 个仓与 3 条新事实已回源确认并吸收，本包多出的 35 行仓库（公开版；私有版 37 行）与机制级内容是增量。

## 0. 速览（TL;DR）

1. **知识的主干只有 22 个仓 + 11 本书**：仓库总表 223 行里，本机实测（A）或整仓深读 + 图谱（B）的只有 22 个（`03-repos.md` §0）；其余 45 个是清单核验（C），156 个是「在盘上但没做源码级评估」（D 150 / E 6——其中 65 个已于 12-09 补上 DeepWiki / repo-docs 镜像）。选型结论的全部一手证据都落在这 22 个仓与 26 张书籍深读卡上。
2. **定稿选型（W3 v0.10，303 行，md5 `8fdd648e…`，「不再改」）**：中文优先 = paraformer-zh-small（默认，78 MB，真机 RTF 0.017）≈ paraformer-trilingual（精度上限，硬币级）；中英均衡 = sense-voice-2024（**许可附条件待法务**）；中文流式 = streaming-zipformer-bilingual-mobile（包名的 en 不可信）；极致轻量 = paraformer-zh-small。详见 `02-selection.md`。
3. **端点是语音 agent 的核心问题，结论是「不立项模型、走应用层规则」**：端点 = `max(静音窗 S, 等待窗 W)`，锚在停嘴时刻；提交延迟 = **max(等待窗, 静音窗 + 识别最终结果耗时)**——不是相加（三方曾同错）。可搬的骨架来自 livekit/agents：三态（IDLE / SPEAKING / PENDING）六转移一个 deadline。详见 `01-knowledge.md` §1。
4. **工程实证**：自研引擎 `realtime-asr-agent`（C++17 + sherpa-onnx C API）宿主侧 S0–S7 收官，门控 20 / 27（余 7 行全是界面 E2E 真机行）；vivo 替身机文件级 FLEURS-300：dictation CER 11.58%（宿主同日 11.66%）/ meeting 二次解码 8.79%（宿主 8.83%），句级 RTF 0.155，首字 732 ms 与宿主逐值相同；**默认 4 线程在两台机器上都不是最优，2–3 线程更省**（D-038 待裁决）。详见 `04-engine.md`。
5. **许可红线**：red 5 个模型（streaming-zipformer 2025-06-30 三包全链无授权声明 + reverb-diarization v1 / v2）；sense-voice-2024 两处官方口径互斥；LiveKit turn-detector 连「用输出训练其它模型」都禁；**旗 ok ≠ 许可干净**（A / B1 / B2 三档）。
6. **明确不做（省下的功夫）**：端点模型、NNAPI / NPU、LLM 纠错、音系规则纠错、句级 n-gram 重打分（解码级 n-best / lattice 重打分未测，X-NLP-5 候选待裁决）、端到端 Speech LLM、语音 Agent 框架层整体引入、OpenAI Realtime API、流式 TTS（sherpa-onnx 2.0.3 没有）、语音分离 / 声音转换。
7. **清单 ≠ 事实源**：八份 awesome 清单逐条核验记下约 180 条出入，**没有一条改变选型结论**；五份清单约 1450 条目里「端侧可跑 + 有中文 + 许可干净」的新条目 = 0。三份 AI 生成的书摘要核实 278 条：定量断言零 ❌，错的全是名字 / 结构。
8. **设备事实**：飞腾 pd2508，8 核自研 ARMv8 `CPU part 0x862`（2 大 + 6 小），**CPU-only**（NNAPI 三层堵死），无 Python、禁外放；宿主机 Phytium D3000 **同核** → 宿主 RTF 排名可迁移（离线 ×1.3–1.7、流式 ×1.9–3.2）。
9. **最大未决**：目标机 11-30 起离线（真机界面 E2E、真机首字与等待窗、配套件真机全未测）；D-022（切段口径 CER 门差 +0.33）；D-038（线程标定）；sense-voice 许可；D 档 150 仓只有镜像、未做源码级评估（E 档零知识产物只剩 6 仓）。详见 `06-open.md`。
10. **两个入口怎么用**：要横切全景与资产索引读 `voice-survey/README.md`；要机制、选型读法、引擎细目、逐仓深度读本包。

## 1. 资产全景（三条线 + 两个关联面）

| 块 | 线 / 资产 | 开线 | 位置 | 规模（2026-12-09 现算） | 状态 |
|---|---|---|---|---|---|
| **A** | speech-asr：端侧语音栈选型研究 | 2026-11-23 | `aiplus/speech-asr/` | 研究文档 17 份 11,820 行（其中 `01`–`13` + `SPEECH-MAP` 十四份 10,939 行 / 2.19 MB）；`research/_raw/` 取证件 2,923 文件；书籍深读卡 26 张 4,296 行；许可台账 77 行数据；基准：L0 清单 71 行（ASR 50 / 配套件 17 / 测试音频 4）、L0.5 转写清单 1,000 行、R5 证据表 50 候选、B1-A 39 行、B1B 78 行；W3 v0.10 303 行；台账 `PROGRESS.md` 1,982 行 | 研究侧收官（W3 不再改）；文档层尾款见 `06-open.md` |
| **B** | realtime-asr-agent：全端侧实时转写引擎 + 四场景 | 2026-11-30 | `aiplus/realtime-asr-agent/` | 115 commits（HEAD `2f5f65b`，12-07 18:11）；`FEATURES.md` 27 行；手机原生 ASR 对比两阶段报告 + 18 份包笔记 | 宿主侧终态；等目标机回线 / 手机空闲 |
| **C** | voice-landscape：人声 13 族大名单 + 四个知识组 | 11-25（知识组）/ 11-27~28（大名单） | `/usr-data/data2/repos/voice-landscape/`、`05-侦/讲透{EdgeSpeech,pipecat-ai,TEN-framework,PaddleSpeech}` | 122 唯一仓（新克隆 108 + 本地已有 14），35 条软链；EdgeSpeech 25 slug / pipecat-ai 15 仓 / TEN 3 仓 / PaddleSpeech 1 仓 / 清单仓 8 | 落地完成；原「只有克隆」的 66 仓已于 12-09 补知识层（DeepWiki 60 / repo-docs 5 / 无文档 1 → 新组 `讲透Voice-Landscape`） |
| **D** | 产品侧 ASR 服务回写（内部项目，同机型一手数据；标识不进公开版） | 11-25 | `speech-asr/materials/`（内部件，不在镜像） | 7 条事实（Sortformer / SeACo / FireRed int4 / Qwen3-ASR MNN / 分人稳定性 / 评分经验 / 设备） | 只读参照，数字不与研究线相减 |
| **E** | 相邻层（弹药库 TTS / 口型配方、书库 5 本语音书、课程目录） | — | 见 `voice-survey/README.md` §2.5 | GPT-SoVITS CPU、Wav2Lip CPU 两条已验证配方 | 本包未覆盖，互为补充 |
| **本包** | 系统性汇总（详版） | 2026-12-09 | `aiplus/voice-agent-synthesis/` | 9 件 + `_private/`：README + 6 分册（01–06）+ `repos.tsv` 223 行 + `PROGRESS.md` | 本次 |

## 2. 导航（本包 11 件）

| 文件 | 内容 | 什么时候读 |
|---|---|---|
| `README.md` | 速览、资产全景、导航、与 voice-survey 对账、口径 | 第一次进来 |
| `01-knowledge.md` | 知识分册：端点 / 轮次 / 延迟机制、ASR 运行时与模型事实、框架层对照、前端 / 说话人 / 后处理 / TTS 要点、手机厂商栈、证据方法论、产品侧事实 | 要「为什么这么选」「机制是什么」 |
| `02-selection.md` | 选型分册：W3 v0.10 四场景表、配套组合、权重敏感性、落选原因、许可红线（Rule G）、缺口 | 要选模型 / 查许可 |
| `03-repos.md` | 仓库地图：15 层逐仓表（★ / 许可 / 深度 / 知识层 / 判级 / 结论指针），由 `repos.tsv` 现算 | 要看某一层有哪些仓、研究到哪 |
| `repos.tsv` | 机读总表 223 行 × 13 列（公开版） | 要程序化查仓 |
| `04-engine.md` | 自研实线：架构、模型、四模块、门控、实测、棘轮、决策、手机对比、状态 | 要接着做引擎 / 查引擎数字 |
| `05-pitfalls.md` | 坑与教训 38 条（机制认知 6 / 评测归因 10 / 运行时工程 8 / 许可 3 / 知识管理 7 / 流程 4），不重复 voice-survey 的 28 条 | 动手前、对账前 |
| `06-open.md` | 未决项与下一步（待裁决 / 等设备 / 三档续做） | 要续做 |
| `CONCEPT-CARDS.md` | 概念卡与最小实验（8 张卡：RTF / CER 口径 / VAD 滞回 / 端点 max(S,W) / 流式 vs 离线 / 模型谱系 / 量化与线程 / 许可与供应链；费曼五步 + 自测 + 练习地图） | 要动手学、要讲给别人 |
| `demos/` | 4 个纯标准库教学脚本（`cer_edit_distance` / `rtf_realtime` / `vad_endpoint_sim` / `ctc_collapse`）+ `expected/` 期望输出；两解释器逐字节一致 | 做概念卡里的实验 |
| `PROGRESS.md` | 时间线、方法、回源抽验记录、跨实例协同记录 | 核对本包数字 |

`repos.tsv` 列：`slug` · `family`（F01–F15，见 `03-repos.md`）· `source`（来自哪张名单）· `status`（已克隆 / 本地已有 / 本地克隆 / 内部仓 / 未见本地克隆）· `local_path` · `stars` · `license` · `pushed`（后四列只有大名单与部分知识组有值）· `kb_unit`（work4ai 知识层单元，格式 `组/单元 [层 页数]`）· `awesome_lists`（被哪些清单收录）· `ai_voice_judgment`（`research/07` 的端侧相关度判级）· `depth`（A 实测 / A+B / B 深读 / C 核验 / D 镜像 / E 仅克隆）· `note`。

## 3. 按需求入口

- **要选模型** → `02-selection.md` §1（四场景表）+ §5（许可）→ 回到唯一数字源 `speech-asr/bench/r5/R5-EVIDENCE.md`。
- **要做端点 / 轮次 / 打断** → `01-knowledge.md` §1（四方案、livekit 骨架、延迟读数、自研引擎取舍）。
- **要查「某语音仓本地有没有、研究过没」** → `03-repos.md` 对应层，或 `repos.tsv`（`local_path` 空 = 本地未克隆；`depth` = 研究深度）。
- **要接着做引擎** → `04-engine.md` §10 → 再进 `realtime-asr-agent/PROGRESS.md` 顶部节。
- **要避坑** → `05-pitfalls.md` + `voice-survey/README.md` §6（两份不重复）。
- **要上手概念、做实验** → `CONCEPT-CARDS.md`（配 `LEARNING-PATH.md` 的阶段；实验在 `demos/`）。
- **要让智能体按索引查** → work4ai 组内 `_kb/INDEX.tsv`（索引 → digest → 源件行区间）+ 路由 skill `voice-stack`。
- **要 20 层横切表 / 资产索引 / 相邻层** → `voice-survey/README.md` §1 / §5 / §2.5。

## 4. 栈总览

```mermaid
flowchart LR
  A[采集 16 kHz] --> B[前端增强 可选]
  B --> C[VAD Silero]
  C --> D[端点 静音窗S + 等待窗W]
  D --> E[流式 ASR zipformer bilingual int8]
  E --> F[二次解码 paraformer-zh-small]
  F --> G[后处理 ITN + 标点]
  G --> H[LLM 意图 / 摘要 经 LAN 网关]
  H --> I[TTS 端侧零实测]
  C -.-> K[唤醒 KWS]
  E -.-> L[分人 / 声纹 可选]
```

各层的结论与代表仓：`03-repos.md` 每层开头一段；机制细节：`01-knowledge.md`。

## 5. 与 `voice-survey` 的对账（2026-12-09；两包已于同日按用户裁决并入同一个 work4ai 单元 `讲透Voice-Survey/`——总汇在组根、本包在其 `detail/`）

| 维度 | voice-survey（pts/3，09:29 完成） | 本包（pts/4） | 对账结论 |
|---|---|---|---|
| 形态 | 单 README 321 行 + `REPOS.tsv` 188 × 17 + `PROGRESS.md` | README + 6 分册 + `PROGRESS.md` + `repos.tsv` 223 × 13 | 互补：对方是横切入口，本包是纵向详述 |
| 仓库全集 | 188 | 223（公开版；另有 2 个内部仓只在私有版） | 对方多 4（`MoonshotAI/Kimi-Audio`〔未克隆〕、`NVIDIA/NeMo-text-processing`、`NVIDIA/workbench-example-nemo-punctuation`、`Open-LLM-VTuber`）**已吸收**；本包多 35 行（短剧线语音单元 15 + NVIDIA Audio2Face 系等 6 + OpenAI Realtime 7 + 其它散仓 7） |
| 有 understand 图谱的仓 | 9 | 9（补齐后一致） | 一致 |
| 研究深度口径 | 明确判级 = 核心 58 / 全表 66（对方 09:33 订正后的口径；此前写的 78 是订正前的虚高数，含 20 条「未判级」备注） | A 13 + A+B 2 + B 7 + C 45 = 67 | 对方把「判过出局 / 只读设计」也算判级；本包把未读原文的归 D（镜像）。两套口径各自成立，不可相减 |
| 知识层页数 | 内容页 `.md` 口径：DeepWiki 88 仓 2,635 页 | INDEX 条目现数：有镜像 125 仓 | 口径不同不可比；本包页数比组 README 记录普遍少 2–5 |
| 研究文档规模 | 17 份 11,820 行 | 十四份 10,939 行（不含 PR / 盘点 / 用户输入三份） | 同源不同集合，两边都对 |
| 英文榜第三 | parakeet-tdt-0.6b-v3 5.08 | 采纳 L0.5 结论行口径（订正本会话记忆卡里的 whisper-small 5.00） | 已回源：`speech-asr/bench/l05/L05-ACCURACY.md` §0 第 2 条；限定：whisper-small 5.00 属 **slow 档、仅前 100 句/集**，与 fast 档不可直接比 |
| Moshi 许可 | 双许可（`LICENSE-MIT` + `LICENSE-APACHE`）+ 权重 CC-BY 4.0 | 回源确认，采纳 | 仓内 README L272 / L277 属实 |
| 真机 / 宿主倍率 | 1.3–2.3× | 离线 k≈1.6〔1.3–1.7〕、流式 k≈2.6〔1.9–3.2〕 | 对方是全体包的比值范围；本包用 `research/03` §2 的分档中位数 |
| x-asr-480ms 英文 | 10.34（全量） | 10.34（全量）/ 9.55（W3 公共子集） | 一致，口径已在 `01-knowledge.md` §2.3 标明 |
| 端点机制 / 延迟读数 / 棘轮实证 / 手机原生栈逆向 | 概要级 | 机制级（`01-knowledge.md` §1、§5；`04-engine.md` §7、§9） | 本包增量 |
| 相邻层（弹药库配方 / 书库 / 课程目录） | 有（§2.5） | 无 | 对方增量 |
| `aiplus/PROGRESS.md` 首行 | 记为「speech-asr 台账，626 KB」 | 现查该文件 11 KB、首行「aiplus 四流水线 PROGRESS」 | **对方抽验记录 #4 与盘上不符**（626 KB 的是 `speech-asr/PROGRESS.md`）；未改对方文件，留待其会话或用户处置 |

**收口建议**：两包并存、互相链接（对方 README 是入口，本包是详版）；若要合并成一份，建议把本包的 `01` / `02` / `04` / `05` 作为 `voice-survey/` 的分册挂进去、`REPOS.tsv` 以本包 `repos.tsv` 为基础补上对方的 `stack_layer` / `landed_by` / `research_verdict` 三列——需用户点名，且应由一个会话一次做完。**【2026-12-09 10:1x 已裁决并落地：两包并入同一个 work4ai 单元，总汇在组根、本包在 `detail/`；`REPOS.tsv` 已是两表合并总表】**

## 6. 口径与局限

- **只转述、未重跑**：数字来自各线终局件；本包自己的回源抽验见 `PROGRESS.md`。
- **调研深度档是人工标注**（依据本包读到的材料）：未读过的仓一律 D / E，不凭印象升档；因此 D / E 档里可能混有「其实被别的线读过」的仓——本机的语音仓以 `multimodal` 类散落在多条线，**清单不保证穷尽**。
- **★ / 许可列不同源**：大名单 122 仓为 2026-11-27~28 实查；端侧组 / pipecat 组为 11-25 实查；其余留空（空 ≠ 无许可）。
- **知识层匹配规则**：路径含 owner，或单元属于无 owner 命名的语音组且仓名逐字相等；宁漏勿错。
- ✅ ~~未登记进 work4ai 索引 / kglab~~（2026-12-09）：五处索引已登记；kglab 图侧已入库，余向量侧（须用户批准）。公开镜像的提交结果见组根 `PROGRESS.md`「收口轮」。

## 7. 维护

- 数据变了（新克隆 / 新 DeepWiki / 新 understand）：改 `repos.tsv` 对应行或重跑拼接脚本（一次性件已从 `/tmp` 拷到活语料根 `_work/oneoff-scripts/`，不入镜像——要复用须固化，见 `06-open.md` §3 第 7 条），再重跑地图生成，`03-repos.md` 的表格全部现算。
- 各分册的数字若与源件冲突，**以源件为准**并在 `PROGRESS.md` 记一条带日期的勘误。
- 再提「语音 / 语音 agent 汇总」：先读 `voice-survey/README.md`，再按 §3 进本包。
