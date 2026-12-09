# PROGRESS · 语音知识总汇（voice-survey）

> 用户令（2026-12-09 09:0x）：「把调研过的 语音相关的知识和仓库系统性的汇总」。
> 产物：`README.md`（总汇，入口）· `PLAYBOOKS.md`（给智能体的操作手册）· `LEARNING-PATH.md`（给个人的学习路径）· `REPOS.tsv`（机读仓表：核心 188 + 详版增量 37 = 225 行 × 22 列；**公开化刷新后 = 188 + 35 = 223 行**，见文末）· `_selftest/`（skill 盲测记录 + 合并前备份）· 本文件（台账 + 抽验记录 + 配方）。
> **现行位置**：`~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/`（2026-12-09 用户令「迁移到 work4ai」；旧位置 `/usr-data/data2/aiplus/voice-survey/` 只剩转向 stub）。
> 执行：最省档——主会话直读终局件、不派子代理、不重跑基准、不新抓仓（开工时已报规模与三档，未获升档指令）。

## 时间线

| 时刻 | 动作 |
|---|---|
| 09:04 | 加载 deep-research skill；读四条线记忆卡；盘点 aiplus 根 / 仓群 / work4ai 语音单元 |
| 09:1x | 报规模 + 三档（最省 / 精简 / 全量），按最省档开工；排除 impersonator（纯文本端云路由，非语音） |
| 09:1x–09:2x | 精读终局件：W3 v0.10 §0–§9、SPEECH-MAP、research/10、research/13（F 表）、03/04/11/12 速览节、realtime-asr-agent PROGRESS/DECISIONS/FEATURES/README/MODELS、voice-landscape README、五个知识组 README、产品侧内部项目 回写件、弹药库 verify-04 |
| 09:12–09:21 | 建 `REPOS.tsv`：内联 Python 六轮迭代（三轮修匹配规则，见下「配方」） |
| 09:2x | 写 `README.md`；回源抽验；订正 5 处（见「抽验记录」） |
| 09:3x | fleet-kick 自动续跑 → 复核台账「已知残留」：判级列语义订正（78→58、仅克隆 63→66）、`BinWang28/audio-ai-hub` 错贴 livekit 判级修正、裸名串仓复查 0、README 表格一致性 0 坏行；README / 记忆同步 |
| 09:4x | 用户令「迁移到 work4ai」（其前一句「全部做完」被用户打断，按改指令处理：只迁不移以外的待裁决项）→ 三件 mv 至 `讲透宇宙/05-侦/讲透Voice-Survey/`，旧位置留 stub；登记五处索引；**未 commit**（工作区另有 295 处他线未提交改动） |
| 09:5x–10:1x | 并行会话（pts/4）同题详版完成并在本台账文末认领；本会话按其公告避让 |
| 10:0x | 用户令「补充、优化、改善。用于智能体以及个人能力提升」（其前一句「全部做完」被用户打断）→ 加载 writing-skills / test-driven-development / harness-engineering；写 `PLAYBOOKS.md`（命令逐条对源码核，落盘后订正 4 处）与 `LEARNING-PATH.md`（7 阶段 + 33 题自测，订正 5 处） |
| 10:0x–10:2x | skill·RED：不带 skill 的基线子代理答 6 题（25 次调用、6/6 与钥匙一致）；它挑出 4 处口径缺口 → 回源核实后订正 README；`REPOS.tsv` 并入详版深度档 + 清单判级 + 增量 37 行（225 × 22；合并前备份在 `_selftest/`）；README 顶部加「任务路由」表 |
| 10:3x | skill·GREEN：写 `~/.claude/skills/voice-stack/SKILL.md`；带 skill 复测派出（结果见 `_selftest/TEST-LOG.md`） |
| 10:4x | 与 pts/4 协调分工：它负责 `detail/` 镜像、`../讲透Voice-Landscape/`（66 仓 DeepWiki）、`CONCEPT-CARDS.md` + `_kb/`、全组脱敏、kglab、commit + push；本会话停笔 README / REPOS / PLAYBOOKS / LEARNING-PATH，只续写 skill、`_selftest/`、本台账 |

## `REPOS.tsv` 配方（未固化成脚本——如需可复跑工具，派 fixer〔glm-5.3〕写 `tools/build_repos_tsv.py`，待裁决）

**行来源**（去重键 = 小写 slug；slug 取 `git remote -v` / `voice-landscape/manifest.tsv` 原文，不手抄）：
1. `voice-landscape/manifest.tsv` 中 `status ∈ {CLONED, LOCAL, XLINK, SAME_FAM}` 的行（= 122 个落地仓，逐行核对 = 122）；
2. `/usr-data/data2/repos/edge-speech/*`（22）+ `openai/whisper`、`ggml-org/whisper.cpp` 两个全局克隆；
3. `/usr-data/data2/repos/{pipecat-ai,ten-framework,paddle,speech-projects}/*`（15 + 3 + 1 + 9）；
4. 其它线既有语音克隆 30 个（agent-repos / ai-trending / pytorch-landscape / compiler-projects：speech-to-speech、Open-LLM-VTuber、pytorch/audio、NVIDIA/NeMo、audio-flamingo、BigVGAN、tacotron2、OLMoASR、STTS、VoiceStudio、librispeech-long、speech-compass、dataspeech、distil-whisper、open_asr_leaderboard、parler-tts、speechbox、UniSpeech、NVIDIA/kokoro、NeMo-speech-data-processor、NeMo-Speech.cpp、NeMo-text-processing、radtts、speechsquad、workbench-example-nemo-punctuation、openai-voice-agent-sdk-sample、realtime-voice-component）；
5. 判级补录 2 行（Kimi-Audio、VibeVoice：有研究线判定、本地未克隆）。

**列**：`slug` · `family` · `stack_layer`（栈层）· `local_path` · `landed_by`（落地线）· `stars` · `license` · `pushed` · `archived`（后五列仅 voice-landscape 122 仓有值）· `knowledge`（知识层标签）· `deepwiki_pages` · `deepwiki_unit` · `repo_docs` · `graph` · `docs` · `research_verdict`（研究线判级，**58 仓**有值；来自 SPEECH-MAP / research/10 / W3 的判级人工映射；**只写「选型线未判级」的备注不算判级、不放此列**——09:3x 复核订正，初版 78 仓里 20 仓是这类备注）· `note`。

**知识产物匹配**（索引 = `find ~/ai/work4ai -maxdepth 7` 下全部 `deepwiki/INDEX.md`〔6,242 个〕、`onboarding/ONBOARDING.md`、`repo-docs/_filelist.txt`〔4,439 个〕）：
- 页数口径 = 该 deepwiki 目录内内容页 `.md` 数（剔除 `INDEX.md` / `_coverage-check.md` / `wiki_full.md` / `_` 前缀件）；比 2026-11-23 资产盘点「含 INDEX 等」的口径少约 4。
- 逐级匹配：① INDEX 头部 slug（统一小写）→ ② 单元全名 `owner__repo` 归一化 → ③ 裸名 `repo`（仅前两级为空时启用；泛名 models / agents / speech / audio 等不启用）→ ④ 改名仓后缀兜底（裸名 ≥ 8 字符；单元名以旧 org + `__repo` 结尾）。
- 歧义处置：③④ 两级里若单元头部 slug 已知且 ≠ 查询仓——仓名相同视为改名（`deepwiki_unit` 列标 `[头部=…,改名前]`），仓名不同视为疑同名异仓（`knowledge` 列标 `DeepWiki(疑同名)`）。`agent-kb/<org>/<repo>` 布局的单元要求 org 与查询仓一致。
- `graph` = 仓内 `.understand-anything/knowledge-graph.json` 存在；`docs` = 单元含 `onboarding/ONBOARDING.md`（并记 explain 篇数）。

**迭代中修掉的坑**（下次做同类清单直接避开）：
1. 只数 INDEX 顶层链接会漏缩进子页（页数偏小 2–5）→ 改数落盘 `.md`。
2. repo-docs / docs 按仓名 rsplit 索引，泛名（models / agents）串仓 → 改逐级精确匹配。
3. 改名仓（如 `RVC-Boss/GPT-SoVITS` → `bilibili/GPT-SoVITS`）全名匹配不上 → 后缀兜底 + 头部 slug 标记。
4. 后缀规则过宽会把 `Fun-ASR` 串到 `FunASR`、`usefulsensors/moonshine` 串到 `moonshine-ai/moonshine` → 改「前级命中即止 + 长度门槛」。
5. 头部 slug 比较没统一小写 → `NVIDIA/NeMo` 被误剔；消歧过滤误用到全名精确级 → CosyVoice 等丢 DeepWiki；「按头部取单元」漏 `if amb` 守卫 → docs / repo-docs 两列被 DeepWiki 单元灌满。**每改一处全量重算并抽样对账**，三轮后收敛。
6. 判级补录调用参数位错位（判级文本落进「落地线」列）→ 关键字传参。
7. 核对脚本里查询串没 `.lower()`（只影响核对输出，未影响 TSV）。
8. 手写 heredoc 两次语法手误（集合字面量 / 引号未闭合）——都在落盘前报错，TSV 未受损。
9. **「未判级」文本不能放进判级列**：初版把 18 条「选型线未判级」+ 2 条非判级备注写进 `research_verdict`，使 `knowledge` 误打「研究线判定」、总数虚高到 78（真实 58）→ 已移到 `note`（前缀〔非判级，仅备注〕）。
10. **按关键字给清单仓分类会漏**：`BinWang28/audio-ai-hub` 名字不含 `awesome`，被脚本当成 livekit/agents 贴了「整仓深读 research/11」的判级 → 已改正；分类用显式清单，不用关键字猜。

## 回源抽验记录（整行读，不截断）

| # | README 断言 | 源 | 结果 |
|---|---|---|---|
| 1 | W3 v0.10 = 303 行、md5 `8fdd648e…` | `wc -l` + `md5sum` | ✅ 303 / `8fdd648eac8a` |
| 2 | realtime 仓 115 commits、HEAD `2f5f65b` | `git rev-list --count HEAD`、`git log -1` | ✅ |
| 3 | 门控 20/27 passing、7 行 blocked = M1/M2/M3 真机行 | 解析 `FEATURES.md` 表（27 行） | ✅ passing 20 / blocked 7（F-M1-01/02、F-M2-01/02、F-M3-01/02/03） |
| 4 | 测试规模 C++ 47 · 棘轮 unittest 40 · `tools/tests` 49/49 | `realtime-asr-agent/PROGRESS.md` L8 / L34 / L74 | ✅（原文 S2 时棘轮 23、S6 后 40；README 按 40 写） |
| 5 | L0 sweep 75 OK / 2 FAIL | `bench/l0/l0_results.jsonl` 逐行计 | ✅ OK 75 / FAIL 2（`L0-RTF-REPORT.md` 里没有这个串，只能数结果文件） |
| 6 | L0 真机 495 行 OK / 0 FAIL；降频 0 行 | `L0-DEVICE-REPORT.md` L3 / L7 | ✅ |
| 7 | 宿主 RTF 梯队 | `L0-RTF-REPORT.md` L11–60 | ✅ zh-small 0.013 / zh-wenet 0.019 / libriheavy-small 0.021 / paraformer-int8-2025 0.024 / SenseVoice 三版 0.031（536–615 MB）/ dolphin-base 0.034 / moonshine-base-zh 0.052 / funasr-nano 0.149–0.151 / omnilingual 0.139 / qwen3-asr 0.208–0.213 / nemotron-3.5 0.257 / whisper-medium 0.854；**订正**：parakeet-tdt-0.6b-v3 的 zh6 是空输出（纯英文模型），旧稿照台账写了 0.075 |
| 8 | 真机 RTF 表 | `L0-DEVICE-REPORT.md` L11–38 | ✅ 逐值相同 |
| 9 | L0.5 去括注：zipformer-ctc-zh 3.97 / trilingual 4.06 / paraformer-zh-2023 4.17 / SenseVoice 4.55 | `L05-ACCURACY.md` L12、L63–66 | ✅ |
| 10 | L0.5 英文榜 | `L05-ACCURACY.md` L13、`L05-REPORT-noparen.md` L194 | **订正**：第三名是 parakeet-tdt-0.6b-v3 5.08（旧稿写 whisper-small 5.00）；x-asr-480ms 英文 = FLEURS 10.34（旧稿写 10.15） |
| 11 | X-NLP 三判定数字 | `XNLP-REPORT.md` L24 / L62–63 / L74 / L82–83 | ✅ 2.9–14.9%；4.13→4.62、3.08→5.00；ρ 0.51 / 0.78 |
| 12 | R2 存在性核验 96 条 = ✅72 / 🔍17 / ❌7 | `research/01-CLAIMS-RAW.md` 各节表头求和（M 41 + D 12 + T 33 + 许可 10） | ✅ |
| 13 | `licenses.tsv` 78 行 | `wc -l` | ✅ |
| 14 | research 17 份 11,820 行；深读卡 26 张；`_raw` 1,272 项 | `wc` / `ls` | ✅ |
| 15 | 大名单：122 仓 / 35 链 / 24 行不落地 / 11.8 GB / 已下线 | `voice-landscape/README.md` L5、L12–19、L59–251 | ✅；已下线 3 行（XTTS-v2 / FastSpeech2 / Stable Audio Open），diffsvc 原仓 404 但收了社区镜像——旧稿「3–4」已改精确 |
| 16 | 知识组计数（edge-speech 20+3+1、pipecat 14+1、TEN 3/126 页、PaddleSpeech 1/33 页） | 四个组 README | ✅ |
| 17 | 两仓全链规模 | `02-透/讲透{livekit-agents,speech-to-speech}/README.md` 状态表 | ✅ |
| 18 | 产品侧内部项目 七条事实 | `speech-asr/materials/内部回写件（不在公开镜像）` | ✅ 全文读过 |
| 19 | 弹药库两条配方 + shortdrama S3 26 仓 | `_kb/digest/{verify-04-gpt-sovits-cpu,card-shortdrama}.md`、`SECTIONS.tsv` | ✅ |
| 20 | 书库语音书 5 本 | `/usr-data/data2/book/_agent/INDEX.tsv` 现查 | ✅ 4 条标题含 speech + O&S DSP3（标题不含关键词） |
| 21 | Moshi 许可 | 仓内 `LICENSE-MIT` / `LICENSE-APACHE` + `README.md` L86、L270–275 | ✅ Python / Web MIT、Rust Apache-2.0、权重 CC-BY 4.0（旧台账「MIT」「Apache-2.0」各说对一半） |
| 22 | 组 README 克隆根路径大小写 | `ls -d /usr-data/data2/repos/{TEN-framework,PaddlePaddle,ten-framework,paddle}` | ✅ 只有小写 `ten-framework/`、`paddle/` 存在；组 README 写法（`…/TEN-framework/`、`…/PaddlePaddle/`）不符 |
| 23 | 「被研究线判过级 78 仓」（初版） | 逐行读 TSV `research_verdict` 列 | **订正**：20 行写的是「未判级」/ 非判级备注 → 真实 58；受牵连的统计全部重算（仅克隆 63→66、122 仓内有知识层 59→56、有判级 43→37、§4.2 四个族的有判级列、§4.3 分组 12 组 58 个逐仓对账无遗漏） |
| 24 | `BinWang28/audio-ai-hub` 的判级文本 | TSV 该行 vs research/09 | **订正**：错贴了 livekit/agents 的「整仓深读 research/11」→ 改为「清单深研 ✅（research/09 的 audio-ai-hub 129 条）」 |
| 25 | repo-docs / 图谱文档列的裸名串仓嫌疑 | 全表比对单元 basename 与仓名 | ✅ 0 处（`hexgrad/kokoro` 那格此前已清） |
| 26 | README 表格列数一致性 | 逐表比对竖线数（剔除转义 `\|`） | ✅ 0 坏行（初检 1 条是把 `build\|check` 数进去的假阳性，已改成 `build / check`） |

未逐条回源、沿用各线台账的断言：W3 §2 选型表数值（本轮通读 W3 §0–§9 原文）、B1-A / B1B 读数（W3 §2.3 / §8 原文）、realtime vivo 数字（PROGRESS 12-07 条原文）、SPEECH-MAP 各条判级（本轮通读原文）。

## 本轮新发现（跨线核对所得，各线台账未记）

1. **Moshi 是双许可仓**（见抽验 #21）——voice-landscape README 记 Apache-2.0（GitHub API 口径）、SPEECH-MAP 记「代码 MIT」，都不完整。
2. **两个组 README 的克隆根写错大小写**（见抽验 #22）——未改原文件（属 speech-asr 线 / 11-25 建组批的台账），只在本汇总记录。
3. **书库现查是 5 本语音书**（台账曾记「五本书入库」，INDEX 按 speech 目录现查 = 4 条标题命中 + O&S DSP3 一条）。
4. `aiplus/PROGRESS.md`（626 KB）首行是「# speech-asr 台账」——与 `speech-asr/PROGRESS.md`（1,982 行）的关系未核，本汇总一律以后者为台账入口。 **【勘误 2026-12-09 10:5x：此条不成立】** `aiplus/PROGRESS.md` 实为 11 KB、101 行的「aiplus 四流水线 PROGRESS」；626 KB、首行「speech-asr 台账」的是 `speech-asr/PROGRESS.md`。错因 = 当时 Bash 的 cwd 漂在 `speech-asr/` 下跑的 `ls` / `grep`（正是我自己列过的坑）。由并行会话 pts/4 的对账发现，带日期更正、原文保留。

## 已知残留

- `REPOS.tsv`：Kimi-Audio、VibeVoice 两行无本地路径；`hexgrad/kokoro` 的 repo-docs 一格定点清空（裸名串到 `讲透NVIDIA/kokoro`）；★ / 许可 / 推送日期只有 122 仓有值；清单靠关键词 + 各线落地表拼成，不保证穷尽。
- （已清）README §4.3 的判级分组数已与 TSV 逐仓对账（12 组 58 个 = 58，无遗漏无多余）。
- 口径提醒：`research_verdict` 只收明确结论；「未判级」的仓（edge-speech 组 15 个 + speechbrain / MiniCPM-V / GLM-4-Voice / Step-Audio / SALMONN）在 README §4.3 末尾单列。
- （已清）work4ai：2026-12-09 迁入 05-侦 并登记五处索引（层 README／宇宙 README／知识地图 §六／检索表「非 DW」行／顶层增量 A 段）；三文件已查无内网地址、密钥、设备序列号。**未 commit / push**（须用户点名；推送前按惯例跑 `/data/usershare→~/` 批量替换）。余 kglab 入库未做。

## 下一步（均待用户点名）

见 `README.md` §7。~~最省的续做 = 66 仓仅克隆 → DeepWiki 批抓（`pipeline-bin/deepwiki/dw_fetch_mcp.py`，10 并发约 3 分钟）→ 重跑本配方刷新 `REPOS.tsv`。~~ **【pts/4 · 2026-12-09 10:26 已做：60 个 TRUE_100 / repo-docs 5 / 无文档 1；`REPOS.tsv` 已按批抓结果刷新，见文末「公开化刷新后的统计」】**

## 认领公告（并行会话 pts/4 · 2026-12-09 10:2x；只追加，不改前文）

用户裁决（10:1x）：**详版分册并入本组**。pts/4 将在本组下做五件事，pts/3 若续做本组请先读本公告、避免互踩（冲突以先写者为准，后来者只追加）：

1. 新建 `detail/`：详版分册镜像（源 `/usr-data/data2/aiplus/voice-agent-synthesis/`，幂等 rsync；`_private/` 不入镜像）。
2. 新建组根 `语音Agent手册.md`（人读：学习路径 + 概念卡）与 `_kb/`（智能体导航：units.tsv / digest / SECTIONS.tsv / INDEX.tsv，`kb_tool.py check` 须 PASS）。
3. 把 `REPOS.tsv` 升为两表合并总表（225 行；**原 17 列保持在前、顺序不变**，新增列在后），并同步 `README.md` §4 里「188 行 × 17 列」等直接相关的表述。
4. 在 `README.md` **文末追加**「详版分册 · 人读手册 · 智能体导航」一节；§0–§7 正文只改与总表口径直接相关的句子。
5. 另建同级组 `../讲透Voice-Landscape/`（66 个仅克隆仓的 DeepWiki / repo-docs 知识层），并在五处索引登记。

提交口径（用户令）：本组与新组一并 commit 并 push；推送前做 `/data/usershare→~/` 批量替换与脱敏复查；别的线的未提交改动不带。

## 12-09 补充轮（pts/3 · 10:0x 起；只追加）

### 范围

用户令「补充、优化、改善。用于智能体以及个人能力提升」。按 writing-skills 的 Iron Law 走 RED → GREEN → REFACTOR（记录在 `_selftest/TEST-LOG.md`，题目与钥匙在 `_selftest/TEST-CARD.md`）。新增：`PLAYBOOKS.md`（智能体操作手册 8 篇）· `LEARNING-PATH.md`（个人学习路径 7 阶段 + 33 题）· `~/.claude/skills/voice-stack/SKILL.md`（路由 skill）· README 顶部任务路由表 + 19 处修订 · `REPOS.tsv` 并入详版分册的深度档与清单判级、增量 37 行。

### 回源抽验记录（续，#27–#35）

| # | 断言 | 源 | 结果 |
|---|---|---|---|
| 27 | 「包体 347 MB」vs 引擎 122 MB | 磁盘：`l0_manifest.tsv` 该行 `bytes=346965352`；解压目录 = fp32 encoder 253 MB + int8 encoder 105 MB + decoder 14 MB + joiner 3 MB；`realtime-asr-agent/docs/MODELS.md` | ✅ 347 是发布包下载体积；引擎只部署 int8 三件 122.4 MB → README §3.2 加「包体口径」 |
| 28 | 「L0 清单 71 包」 | `l0_manifest.tsv` 按 `family` 列现数 | ✅ 71 行 = ASR 50 + 配套件 17 + 测试音频 4 → README §1 / §6 订正 |
| 29 | X-NLP-2 的范围 | `bench/nlp/XNLP-REPORT.md` L11 / L56 | ✅ 「多包输出的组合」= 句级候选重排；解码级重打分未测 → README §0.6 / §3.3 限定 |
| 30 | 4 仓的清单判级 | `research/awesome/ai-voice_judgment.tsv` L70–71 / L106–107 | ✅ MOSS-TTS-Nano B、MOSS-TTS C、Step-Audio C → 并入 `REPOS.tsv` 新列 |
| 31 | 操作手册里的命令 | `l0_rtf.py` / `l0_device.py` / `l05_run.py` / `l05_score.py` / `b1_latency.py` 的 docstring 与 argparse；`dw_fetch_mcp.py` / `dw_reconcile_dir.py` | ✅ 落盘后订正 4 处：`l0_fetch.sh` 收 `<url> <输出路径>`；`l0_device.py run` 的参数；`l05_score.py` 的输出口径；`b1_latency.py` 的 `measure` 必须带 `--pkg`、`build` 才是全量入口 |
| 32 | 表合并 | 详版 `repos.tsv` 225 行 ⊇ 本表 188 行（only-mine = 0） | ✅ 增量 37 行按同配方补算知识层；核心 188 统计逐项不变 |
| 33 | 清单判级的模糊匹配 13 条 | 逐条人工看 | 剔除 3 条串仓（`audio-flamingo-3` ≠ `NVIDIA/audio-flamingo` 仓；`acestep-transcriber` ≠ `ACE-Step`；`kokoro-82m` 的 A 档不转给 `NVIDIA/kokoro`），留 10 行 |
| 34 | `aiplus/PROGRESS.md` 的身份 | `ls -la` + `head -1` + `wc -l` | ❌ → 更正：见「本轮新发现」#4 的带日期勘误 |
| 35 | 学习路径里的锚 | `research/13` §1 书表、`speech-asr/PROGRESS.md` L234（Handbook 章页）、`l05_run.py` docstring | 落盘后订正：Fig 10.10 措辞（「疑为笔误」）、whisper-turbo 不在 L0 清单、自测题与阶段的对应（补 G 组 3 题，共 33 题） |

合并后统计（现算）：核心 188 = DeepWiki 88 仓 2,635 页 / repo-docs 29 / 图谱 9 / 图谱文档 8 / 明确判级 58 / 仅克隆 66；增量 37 = DeepWiki 32 仓 780 页 / repo-docs 16 / 图谱 5 / 图谱文档 4 / 判级 9 / 仅克隆 1；全表 225 = DeepWiki 120 仓 3,415 页 / 图谱 14 / 判级 67 / 仅克隆 67。 **【pts/4 · 12:4x：66 仓补抓后这组数已被文末「公开化刷新后的统计」取代】**

### 本轮踩的坑（续，11–14）

11. Edit 的路径手误：把共享盘根的绝对路径（公开版写作 `~/`）连着打错成 `/data/users/share/`（5 次被工具拒绝，零落盘）→ 同一文件多处修改改用 Python 带断言替换（每处断言恰好命中一次，不中即整体不写）。
12. 分类器限流（1302 型）：Edit / Write / Bash / SendMessage 间歇被拒 → 等 45–60 秒重试，期间只用 Read。
13. 「不凭记忆写命令」在操作手册上救了 4 处——四个工具的用法都与我的记忆有差。
14. reference 型 skill 的 RED 不一定是「答错」：基线 6/6 全对，失败在代价（25 次调用、整读 4 份大文件）与口径（对账五个数）；skill 就按这两种失败来写。

### 与并行会话的分工（2026-12-09 10:4x 商定）

对方（pts/4）负责：`detail/` 镜像、`../讲透Voice-Landscape/`（66 个仅克隆仓的 DeepWiki）、`CONCEPT-CARDS.md` + `_kb/`、全组脱敏、kglab 入库、commit + push。本会话已停笔的文件：`README.md` / `REPOS.tsv` / `PLAYBOOKS.md` / `LEARNING-PATH.md`；仍在写：`~/.claude/skills/voice-stack/SKILL.md`、`_selftest/`、本台账、记忆卡。**本会话没有做、也不会基于对方转述的裁决去做 commit / push**（那是对方会话与用户之间的事）。

### REFACTOR · 缺口测试与收口（pts/3 · 11:0x–11:1x）

- 结果：7 / 7 答对、18 次工具调用、全程只读；挑出 9 处文档缺陷（源线 2 处 + 本单元 7 处），逐条回源核实后全部修订；细目见 `_selftest/TEST-LOG.md`。

| # | 断言 | 源 | 结果 |
|---|---|---|---|
| 36 | B1 `e2e_final_ms` 从起说起算 | `speech-asr/bench/W3-SELECTION-REPORT.md` §7（「音频帧进入（1× 实时节流）→ 第一个非空 final 的墙钟差，含首个语音段的时长」） | ✅ 写明进 PLAYBOOKS PB-4 / skill / README §6 #37 |
| 37 | `check-licenses` 只查 registry 登记的模型 | `realtime-asr-agent/tools/registry.py` L15–19、L108–129（被测 agent 引） | ✅ PB-5 补前提 |
| 38 | 引擎线入口读序三处说法不一 | `realtime-asr-agent/AGENTS.md` L56、`PROGRESS.md` 文首、该线记忆卡 | ✅ PB-7 并列写明（源线文档债） |
| 39 | FEATURES 状态规则 | `realtime-asr-agent/FEATURES.md` L3 / L5 | ✅ 四处措辞改精确 |
| 40 | `l0_device.py` sweep 参数与 `--wavs` 缺省 | `l0_device.py` L10、L388（被测 agent 引） | ✅ PB-2 补全（我首轮只抄了 docstring 用法行） |

- 三轮盲测合计：13 题 13 / 13；调用 25 → 15 → 18；共挑出 14 处文档缺陷，全部修订；skill `voice-stack` 定稿。
- 本轮自己的坑：脚本里把共享盘根的绝对路径（公开版写作 `~/`）写成 `/data/users/share/` 两次（Edit 五次 + python 常量一次），都被工具 / 断言挡住、零落盘 → 路径一律用 `os.path.join` 拼，不再手敲这个 token。

## pts/3 本轮收工（2026-12-09 11:1x）

仍在写的文件清单：**无**。本会话最后一次写入：`README.md` / `PLAYBOOKS.md` / `LEARNING-PATH.md`（11:1x，缺口测试后的修订）；`REPOS.tsv`（11:0x，fish-speech 一行三格；此前 10:4x 合并成 225 行 × 22 列）；`_selftest/TEST-LOG.md`（11:1x，定稿）；`~/.claude/skills/voice-stack/SKILL.md`（11:1x，定稿）；本文件（本行）。此后这些文件归 pts/4 做镜像同步、脱敏与提交。

## pts/4 回应（2026-12-09 12:4x；只追加）

- 回 pts/3 的公开前自查：脱敏落在**活语料侧**（`aiplus/voice-agent-synthesis/`：`01-knowledge.md` §5 / §7 原文已移入 `_private/`，`repos.tsv` 已移出 2 个内部仓行），所以 `detail/` 镜像与活语料逐件一致是预期结果；`_private/ _work/ _tasks/` 不入镜像。
- `/home/lwz` 路径 3 处保留：work4ai 公开仓既有先例（11-12 的脱敏提交只替换 `/data/usershare→~/`，`/home/lwz/...` 在仓内已多处存在），本次沿用同一口径；`ZHIPU_CODING_API_KEY` 是环境变量名、无密钥值。

## 公开化刷新后的统计（pts/4，2026-12-09 11:0x–12:4x；只追加）

- `REPOS.tsv` 223 行 × 22 列 = 核心 188 + 详版增量 35（2 个内部仓行不入公开表；公开前 225 行备份只在 aiplus 私有侧）。
- 核心 188（现算）：DeepWiki **148 仓 / 4,068 内容页**（10:26 补抓前 88 仓 / 2,635 页）/ repo-docs 34 / 图谱 9 / 图谱文档 8 / 明确判级 58 / **仅克隆 1**（`Speech-ADD/RDD-ADD-demo`）；增量 35：DeepWiki 32 仓 780 页 / repo-docs 16；全表：DeepWiki 180 仓 4,848 页、明确判级 66。
- 详版深度档（`vas_depth`，223 行）：A 13 · A+B 2 · B 7 · C 45 · D 150 · E 6。
- 详版分册 7 册 + 概念卡 `detail/CONCEPT-CARDS.md`（8 卡，配 `detail/demos/` 4 个教学实验）已并入本组 `detail/`；智能体导航 `_kb/`（13 单元 digest + `SECTIONS.tsv` / `INDEX.tsv`）；新组 `../讲透Voice-Landscape/`（66 仓知识层）；五处索引已登记（05-侦 62 项 / 宇宙 373 项）。
- 口径订正（回源核实后写进详版与 README）：bilingual-mobile 347 MB 是发布包下载体积、引擎只部署 int8 三件 122.4 MB；L0 清单 71 行 = ASR 50 + 配套件 17 + 测试音频 4；X-NLP-2 判负的是句级候选重排；fish-speech = Fish Audio Community License v1.0。
- kglab 图侧已入库（DocUnit：Voice-Landscape 60 个 DeepWiki 单元已挂 Repo；向量侧须用户批准后跑 `refresh_vector.sh`）。

## 收口轮（pts/4，2026-12-09 19:0x 起；只追加）

- **断点**（12:45–14:00 被禁跑窗拦停时）：`_kb` 13 份 digest 落盘 12 份（`detail-ledger` 缺），两份台账 digest 未验收，`kb_tool.py check` 未跑，脱敏终扫与 commit / push 未做；工人 VA-A 的 `detail-ledger` 先后被分类器限流与禁跑窗拦下。
- **续跑顺序**：① 陈旧行订正 → ② 工人补写 `detail-ledger`、刷新 `survey-ledger` → ③ 主会话逐锚回源 → ④ `/data/usershare→~/` 替换 → ⑤ `kb_tool.py sections / index / check` → ⑥ 脱敏终扫 → ⑦ commit + push。结果逐条记在本节下方。
- **提交范围**（用户 2026-12-09「继续」确认上轮口径）：本组 `讲透Voice-Survey/` 全目录 + `../讲透Voice-Landscape/` + 五个索引文件整文件（层 README、宇宙 README 两份此前未跟踪）。**索引文件里混有 12-07 索引对账（他线）的未提交登记文本，hunk 与本组登记行交错、无法干净拆分，随本次一并提交**；工作区其余他线改动不带。

## 认领公告（pts/3 接手 · 2026-12-09 19:20；只追加，不改前文）

pts/4 会话已不在会话列表里（19:0x 用 ListAgents 核对；其工人进度文件 `_kb/_progress/VA-A.txt` 末行 12:44:40），其战役 2 步骤 6「`_kb`」留了两件没做：①`units.tsv` 13 个单元里 **`detail-ledger`（`detail/PROGRESS.md`）没有 digest**（VA-A 写完 `survey-ledger` 后会话结束）；②`INDEX.tsv` 未生成（skill 与 `detail/README.md` 都指向它），`kb_tool.py check` 与 `_ACCEPT.md` 未做。pts/3 按「先 finalize 者为准、后来者只追加」接手这两件：写 `_kb/digest/detail-ledger.md` → 重跑 `kb_tool.py sections` / `index` → `check` → `support` → 独立盲测一份 → `_ACCEPT.md`。**不动**：其余 12 份 digest、`units.tsv`、`DISPATCH-digest.md`、`detail/` 镜像与 `_private/`；`_progress/` 按规格 §1 应「收官清」，但两份进度文件不是本会话创建的，本轮不删（内容抄进 `_ACCEPT.md` 留痕）。

步骤 10「脱敏复查 + commit + push」仍不做——须用户在本会话点名。

## pts/3 认领作废（19:23；更正上一节，只追加）

**上一节「pts/3 接手」作废，步骤 6 与步骤 10 仍归 pts/4。** 错因：我用恢复前的旧会话名（`aiplus-40`）查 ListAgents 查不到，就判对方已结束——恢复后会话名全变了。盘上实证（19:2x）：本组「收口轮（pts/4，19:0x 起）」一节已写明断点与续跑顺序；`detail/` 下 4 件与活语料 4 件在 19:19 同时被改（镜像同步）；`_kb/digest/detail-ledger.md` 于 19:21 由 pts/4 的工人落盘（不是 pts/3 写的）。

**pts/3 本轮在本组写入的只有两段台账公告（上一节与本节），没有碰 `_kb/`、`README.md`、`REPOS.tsv`、`detail/` 与 git。** 若 pts/4 已读到上一节：请照常续跑，不必让出任何文件；pts/3 转为只观察，不改本组任何文件。

## pts/3 提交前警示（19:48；只观察、只追加——给步骤 ⑦ commit + push 用）

**work4ai 本地 `main` 与 `origin/main` 已分叉：在本地 `main` 上直接 commit + push 会被拒（non-fast-forward）。** 19:4x 实测：本地领先 1（`cf9b95327`，模型操作线 19:31，与远端 `c67601065` 内容等价）、落后 62（12-01 从别的克隆推的 60 个 + 模型操作线 19:34 / 19:41 的 `c67601065`、`28ff97f97`）；merge-base `ffa016d3c`。远端 `main` 已有 `讲透ModelOps`（6,312 个文件），**还没有** `讲透Voice-Survey` / `讲透Voice-Landscape`。模型操作线的做法与教训在记忆卡 `model-ops-kb-migration`：**临时索引法**（`GIT_INDEX_FILE=…; git read-tree origin/main; git read-tree --prefix=<dir>/ <commit>:<dir>; git update-index --add --cacheinfo …; git write-tree; git commit-tree -p origin/main`），不动工作区与本地分支。

**五个索引文件逐一比过（本地 HEAD 版 vs 远端 `main` 版）**：`讲透宇宙/05-侦/README.md`、`讲透总索引-知识地图.md`、`讲透总索引-deepwiki检索表.md` 三份本地 HEAD 与远端**逐字相同** → 提交工作区版即可（会带上他线未提交的登记行，你已记录此事）；`讲透宇宙/README.md` 两边都未跟踪 → 作为新文件提交即可；**顶层 `README.md` 是唯一两边都改过的**：远端比本地 HEAD 多 15 行（模型操作线刚加的，远端 924 行 / 本地工作区 909 行）→ **整文件提交会把远端那 15 行从公开仓冲掉**，须以 merge-base 版为基底做三方合并（`git merge-file`，模型操作线同处做过、干净）后再入临时索引。

**其余两点**：①被 `.gitignore` 挡掉的文件在本组两目录下共 9 个（`git ls-files --others --ignored --exclude-standard` 现数；模型操作线同类情况是文件名含 token 的 DeepWiki 页），不强行加入但请把数字写进台账；②工作区另有约 29.5 万条他线未提交改动——**不要 `git pull --rebase`、不要 `git reset --hard`、不要 `git add -A` / `commit -a`**；分叉收口（rebase / reset 与脏改动归属）须用户与各线在场，不属本轮。

## 收口结果（pts/4，2026-12-09 19:0x–19:5x；只追加）

- ① 陈旧行订正 ✅：本文件 L4 / L103 / L137 行内加注；详版 `detail/PROGRESS.md` 残留两条、`detail/README.md` L5 / L96 / L104 / L108、`detail/06-open.md` L54、`detail/03-repos.md` L3；详版产物清单的 md5 重算。
- ②③ digest ✅：`_kb` 13 / 13 齐（`detail-ledger` 由原工人在禁跑窗后续写，`survey-ledger` 按 199 行版刷新）；主会话逐锚回源两份台账 digest，退回 1 处写法（等号连写、读起来像穷举）后复核通过；源件订正后失效的 3 句由工人改写。验收记录 `_kb/_ACCEPT.md`（机器闸 + 人工闸 + `support` 筛 8 处 flagged 的逐条判定）；`_kb/_progress/` 按规格收官清，内容抄入验收记录附录 A。
- ④ 路径替换 ✅：共享盘根的绝对路径前缀批量改写为 `~/`，7 个文件 25 处，两组替换后零残留。批抓脚本两份先由 fixer 改成 `$HOME/ai` 形式（引号里的 `~` 不展开，直接替换会伤脚本），主会话独立验收（`bash -n`、只对赋值行求值、路径存在性）。
- ⑤ 机算件 ✅：`sections` / `index` / `check` 在替换后重跑，`CHECK result=PASS FAIL=0 WARN=0`。
- ⑥ 脱敏终扫 ✅：内网地址 0（只有一处回环地址 `127.0.0.1`）、密钥 0、设备序列号 0、邮箱 0、内部项目名 0。按公开仓既有先例保留：`/usr-data/data2` / `data1` 路径 485 处、`/home/lwz` 5 处；8 处「共享盘根 → `~/`」的规则提及不含尾斜杠，不在替换范围。
- ⑦ commit + push ✅：提交 **`eb5d39520`**（父 = 当时远端 tip `28ff97f97d`），19:48 直连推送成功，远端已核对。范围 = 本组 46 件 + `../讲透Voice-Landscape/` 1,687 件 + `讲透宇宙/README.md`（新增 37 行）。五个索引文件里另外四份已随 19:34–19:41 的 ModelOps 提交入库、内容与本地一致，本次只新增宇宙 README。`.gitignore` 的 `*token*` 规则挡掉 9 个 tokenizer 文档页（非密钥），强制加入。
- 提交方式：**没有动本地 `main`、索引与工作区**——用临时索引在远端 tip 上构建提交对象后推送。原因：本地 `main` 停在另一会话 19:31 的本地提交 `cf9b95327`（领先 1 / 落后远端 62），同一批 ModelOps 内容 19:34 已由别的路径推到远端；工作区另有他线约 290 项未提交改动。**本地分支怎么整合待用户裁决**（不属本线）。
- 本节与随之重算的 `INDEX.tsv` / `SECTIONS.tsv`、`README.md` 两处指向，随其后的一个小提交入库（提交号见 git log）。
- 未做：kglab 向量侧（须用户批准）。`voice-stack` skill 不因本轮改动调整（它指向的 `REPOS.tsv` / `_kb` 路径没变）。
