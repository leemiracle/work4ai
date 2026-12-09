# PROGRESS · 语音 agent 系统性汇总（详版分册）

> **用户令**（2026-12-09 09:0x，pts/4）：「把调研过的 语音agent相关的知识和仓库系统性的汇总」。
> **产物**：`README.md`（总览）· `01-knowledge.md`（知识）· `02-selection.md`（选型）· `03-repos.md` + `repos.tsv`（仓库地图，223 行公开版）· `04-engine.md`（自研实线）· `05-pitfalls.md`（坑）· `06-open.md`（未决）· 本文件（台账 + 抽验记录 + 配方）。
> **执行**：主会话直读、零子代理、不重跑基准、不新抓仓；`deep-research` 卡 5 阶段（Plan → 盘上定位 → 读结论件 → Synthesize → Report）。
> **跨实例**：同一道题同时发到了 pts/3（PID 13405，09:02 启动）与本会话 pts/4（09:06 启动）。对方 09:29 先完成 `aiplus/voice-survey/`（最省档，README 321 行 + REPOS.tsv 188 仓）并写入记忆卡。按跨实例协议：**先 finalize 者为入口，本包做独立交叉验证 + 详版**，不覆盖对方任何文件；差异见 `README.md` §5。

## 顶部节 · 战役 2：增强（智能体可用 + 个人能力提升）与迁移 work4ai（2026-12-09 10:1x 起；断点续跑先读这里）

**用户令**（10:0x）：「补充、优化、改善。用于智能体以及个人能力提升; 最后迁移到 work4ai」。
**用户裁决**（AskUserQuestion，10:1x）：落位 = **并入** `work4ai/讲透宇宙/05-侦/讲透Voice-Survey/`（详版放 `detail/`，人读手册与 `_kb/` 放组根；不另起重复组）；档位 = **全量档**（精简档 + 两表合并总表 + 66 个仅克隆仓补 DeepWiki + kglab 入库）；公开与推送 = **commit 并 push**（推送前 `/data/usershare→~/` 批量替换并复查脱敏）；脱敏 = **去标识留机制**。
**硬约束**：①14:00–18:00 禁跑窗（工具全拦）→ 13:50 前留可提交状态并排 18:07 一次性唤醒续跑；②子代理串行 1 路（舰队当时 4 个 TUI + 2 个无头 worker）；③写码派 glm-5.3（fixer），digest / 盲测派会话模型工人，生成者不自评；④镜像同步用幂等 rsync（awesome-universe 配方）。
**跨会话**：并行会话 pts/3 已于 09:52–09:56 把 voice-survey 迁入同组（五处索引已登记、未 commit），其转向桩注明「详版是否随迁待用户裁决」→ 现已裁决并入；本会话在其 `PROGRESS.md` 文末追加了认领公告（只追加）。

| # | 步骤 | 状态 |
|---|---|---|
| 1 | 台账 + 认领公告 | ✅ 10:2x |
| 2 | 公开/私有分层：✅ 10:3x——`01-knowledge.md` §5（厂商组件标识）与 §7（内部项目名）原文移入 `_private/internal-notes.md`、正文改写为机制级结论；`repos.tsv` 移出 2 个内部仓行（225 → **223**，A 档 14 → 13）到 `_private/internal-repos.tsv`；README / 05 / PROGRESS 里的内部项目名同步泛化 |
| 3 | 66 仓补知识层：✅ 10:26——fixer 写 `\_tools/dw_worker.sh` + `dw_driver.sh` 并起批（10 并发）；52 DONE / 8 EXIT1_INCOMPLETE（三级页假阴性）/ 6 NOT_INDEXED / 0 ERROR；`dw_reconcile_dir.py --write` 终判 **60 个 TRUE_100（1,433 内容页，约 37 MB）**；repo-docs 兜底 5 仓；无文档 1（Speech-ADD/RDD-ADD-demo）；新组 `05-侦/讲透Voice-Landscape/` + README（10:57，表格现算）；主会话独立验收：INDEX.md 60、终判行 60、`_filelist.txt` 5 个非空、空壳 0 |
| 4 | 两表合并：对方会话 10:24 已把详版 37 行并入 `REPOS.tsv`（225 × 22）；我在 11:0x 做**公开化刷新**——66 行的 `knowledge` / `deepwiki_pages` / `deepwiki_unit` / `repo_docs` 按批抓结果回填，删 2 个内部仓行（→ **223 行 = 核心 188 + 增量 35**；备份 `_work/backups/REPOS.before-public-refresh-20261209.tsv`，12:2x 已从镜像的 `_selftest/` 移到私有侧），`vas_depth` 全量对齐详版公开表（A 13 / A+B 2 / B 7 / C 45 / D 150 / E 6）；组 README 的 §0 / §4 计数同步（核心 DeepWiki 88 → 148 仓、仅克隆 66 → 1） |
| 5 | 人读手册：学习路径由对方 `LEARNING-PATH.md` 承担（我不重做）；我写 **`CONCEPT-CARDS.md`**（8 张卡：RTF / CER 口径 / VAD 滞回 / 端点 max(S,W) / 流式 vs 离线 / 模型谱系 / 量化与线程 / 许可与供应链；费曼五步 + 自测 + 练习地图）。四个教学实验由 fixer 写并真跑（`demos/`，纯标准库）；**验收退回 2 处后修正**：D3 表 1「可取 ms = 停嘴 + W」语义不对、提交时刻应取 `max(deadline, 文本就绪)`（原式少算判停滞后 32 ms）；D4 去掉对任务书的指涉。终验：两解释器（3.8 / 3.12）四脚本 stdout 与 `demos/expected/` 逐字节相同，PASS 4/4 | ⏳→✅ 12:2x |
| 6 | `_kb`：`units.tsv` 13 单元、`SECTIONS.tsv` 机算（178 行）、`DISPATCH-digest.md` 任务书；digest 由两个工人并行（VA-A 9 单元 + 两台账；VA-B 4 大件）；主会话逐锚回源 → `INDEX.tsv` → `kb_tool.py check` → `_ACCEPT.md` | 产物齐（19:1x，13/13 digest）；**验收结论一律以 `_kb/_ACCEPT.md` 为准**（生成者不自评） |
| 7 | 路由 skill：对方 `voice-stack` 已定稿（盲测 25 → 15 次调用）；我不另建；12:3x 我给它同步了新口径（223 行 / 判级 66 / 补抓后仅克隆 1）并加 `_kb` 三步查与 Voice-Landscape 两行 | ✅（交叉检查） |
| 8 | 镜像同步：`detail/` 幂等 rsync 已跑（12:10，21 件；排除 `_private/ _work/ _tasks/`）；组 README 加任务路由三行 + 文末 §9「详版分册 · 概念卡 · 智能体导航」；五处索引已登记（05-侦 62 项 / 宇宙 373 项 / 知识地图 L侦 两行 / 检索表 / 顶层增量 A 段） | ✅ 12:14；19:1x 终同步，随后做 `/data/usershare→~/` 替换——**此后镜像不再裸 rsync**，同步须按组 README §9 同步块（rsync 后紧跟路径替换） |
| 9 | kglab 入库：图侧 ✅ 12:15——`harvest_docs.py` 全量重扫（9,701 deepwiki + 5,895 repo-docs 目录 → 13,949 行）+ `import_docs.py` 幂等导入（库内 DocUnit 9,670；Voice-Landscape 60 个 DeepWiki DocUnit 已挂 60 个 Repo，MCP `kglab_repo` 可查）；**向量侧未做**——`refresh_vector.sh` 要 ssh 13 节点起 GPU 容器全量重编（本机死机与远端 ssh/docker 动作有弱共例），须用户批准 | 图侧 ✅ / 向量侧待批 |
| 10 | 脱敏复查 + commit + push：脱敏终扫（IP / 序列号 / 密钥 / 内部项目名）→ 路径替换 → `kb_tool.py check` → 提交范围 = 本组两目录 + 五个索引文件整文件 | 结果记在组根 `PROGRESS.md` 文末「收口轮」（以公开仓 git log 为准） |

**对方会话同步来的口径订正（已回源核实并写进详版）**：bilingual-mobile「347 MB」是发布包下载体积（fp32 encoder 253 MB + int8 105 MB 两套），引擎只部署 int8 三件 122.4 MB；L0 清单 71 行 = ASR 50 + 配套件 17 + 测试音频 4；X-NLP-2 判负的是句级候选重排（解码级 n-best / lattice 重打分未测）；fish-speech 是 Fish Audio Community License v1.0（商用限年收入 < US$50 万、托管服务另签、禁止用输出训练其它语音模型），不是 Apache-2.0；「明确判级」订正为 核心 58 / 全表 66（78 是订正前虚高数）。

**时间线（战役 2）**：10:2x 台账 + 公告 → 10:3x 分层 → fixer#1（批抓脚本，6.6 min）→ 10:26 批完成 → 10:44 跨会话分工商定 → 11:0x 公开化刷新 → fixer#2（教学实验，33.8 min 含退回修正）→ 11:26 digest 工人起跑 → 12:0x 概念卡 → 12:14 五处索引 → 12:15 kglab 图侧 → 12:45–14:00 禁跑窗拦停 → 19:0x 续跑收口：陈旧行订正、digest 13/13 齐并逐锚验收、批抓脚本路径改 `$HOME/ai` 形式（fixer，路径替换不伤脚本）、`/data/usershare→~/` 替换、`kb_tool.py check`、脱敏终扫、提交。

**风险**：①work4ai 工作区另有约 296 项别的线的未提交改动，五个索引文件混有 12-07 的未提交 hunk，且 `讲透Awesome-Universe`、`讲透Voice-Survey` 两组本身未跟踪 → 提交范围到推送步精确处置（只带本组两目录与相关索引 hunk，不带别的线）【19:1x 处置：索引 hunk 与他线登记行交错、无法干净拆分 → 五个索引文件整文件提交（用户 2026-12-09「继续」确认），其余他线改动不带】；②kglab 向量侧若需 13 节点点火须用户批准；③禁跑窗。

**下一步**（19:1x 更新）：只剩步骤 10 收口，结果记在组根 `PROGRESS.md` 文末「收口轮」；`_kb` 验收结论见 `_kb/_ACCEPT.md`；kglab 向量侧须用户批准。

## 时间线（战役 1 · 初版汇总，09:08–09:5x）

| 时刻 | 动作 |
|---|---|
| 09:08 | 加载 `deep-research` 卡；读三条线记忆卡（speech-asr / voice-landscape / realtime-asr-agent） |
| 09:1x–09:2x | 盘点：aiplus 根、三个仓群集群（edge-speech / speech-projects / pipecat-ai / ten-framework / paddle）、work4ai 语音单元（EdgeSpeech / livekit / s2s / Whisper / TEN / audio / NVIDIA / ShortDrama）、产品侧回写 |
| 09:2x–09:3x | 读结论件：W3 v0.10 §0–§8、SPEECH-MAP、research 10 / 13 全文、01 / 02（§1–§2、§5）/ 03（§0–§2）/ 04（§0–§2）/ 06 / 07 / 08（§0、§2–§4、§6、§9–§12）/ 09 速览节、11 / 12 速览节 + §4.3.4–4.3.5 / §5 / §12 §5、R5 / L0 报告头、realtime-asr-agent 全部台账 + 手机对比两阶段报告、voice-landscape README、各知识组 README |
| 09:2x | 发现 `MEMORY.md` 新增对方会话的 `voice-survey-synthesis` 卡 → 读其 README / PROGRESS / REPOS.tsv，做两份仓库全集对账 |
| 09:21–09:35 | `repos.tsv` 拼接（内联脚本三轮修匹配规则）→ `03-repos.md` 生成 |
| 09:3x–09:4x | 回源核实对方三条新事实（Moshi 双许可 / 英文榜第三 / 5 个图谱仓）并吸收；写七个分册 |
| 09:4x | 两轮回源抽验（见下），订正自身 3 处表述 |

## `repos.tsv` 配方（未固化成脚本——一次性件原在 `/tmp`，2026-12-09 19:1x 已拷到 `_work/oneoff-scripts/`〔不入镜像〕；要固化须派 fixer〔glm-5.3〕，见 `06-open.md` §3）

1. **行来源**（去重键 = 小写 slug）：① `voice-landscape/manifest.tsv` 中 `status ∈ {CLONED, LOCAL}` 的行（= 122）；② 人工清单 E（约 110 行：端侧语音组 15、pipecat 组 14、TEN 3、飞桨 1、pytorch/audio、清单仓 8、NVIDIA 语音单元 13、短剧线语音单元 17、agent-repos 散仓约 20、判级补录 1）+ 内部仓 2（厂商内部件，只在私有版）。
2. **本地路径**：本地仓总账 `pipeline-bin/git/local-repos-inventory.tsv`（slug → 路径，优先含 `.git` 的）；短剧线兜底 `aiplus/shortdrama/repos/<owner>/<repo>`（总账未必收录）。
3. **知识层索引**：`os.walk(work4ai/讲透宇宙)` 深度 ≤ 4；单元键 = 目录名小写（剥 `讲透` 前缀；`__` 或 `_` 分隔的取仓名——**AI-10K 组用双下划线、短剧组用单下划线**）；层 = DW（数 INDEX 条目）/ repo-docs（数件数）/ OB（有 onboarding）。**匹配约束**：路径含 owner，或单元属于无 owner 命名的语音组（EdgeSpeech / PaddleSpeech / pipecat-ai / TEN / 讲透audio / 02-透）且仓名逐字相等；`nvidia/` 不走组内裸名（防 `NVIDIA/kokoro` 吃 hexgrad 的单元）。
4. **清单收录与判级**：`speech-asr/research/awesome/` 的 7 份链接 TSV → GitHub slug → 被哪些清单提及；`ai-voice_entries.tsv`（github 列）连接 `ai-voice_judgment.tsv` → 端侧相关度判级。
5. **深度档与结论指针**：人工字典（约 90 条），未登记的按「有知识层 → D，仅有克隆 → E」。
6. 排序：族序 F01–F15，族内 ★ 降序。`03-repos.md` 的表格与计数全部由 TSV 现算。

**迭代中修掉的坑**（已入 `05-pitfalls.md` §5）：①只按双下划线建索引漏掉整个短剧组；②裸名 `agents` 串到 wshobson / microsoft / tensorflow_agents；③组内裸名让 `NVIDIA/kokoro` 错配端侧组的 kokoro；④脚本内 `slug.split('/')` 对内部仓（无 owner）报错。

## 回源抽验记录（整行读，不截断）

| # | 本包断言 | 源 | 结果 |
|---|---|---|---|
| 1 | W3 v0.10 = 303 行、md5 `8fdd648e…` | `wc -l` + `md5sum` | ✅ 303 / `8fdd648eac8a` |
| 2 | 9 个图谱规模（sherpa-onnx 6293/12725/16/16、livekit 3237/7202/20/18、s2s 995/1903/12/14、whisper 130/306/14/14、VTuber 445/851/16/16、BigVGAN 135/305/10/15、NeMo-Speech.cpp 1037/1513/16/16、NeMo-text-processing 3264/6767/15/15、NeMo-speech-data-processor 557/1200/14/14） | 各仓 `.understand-anything/knowledge-graph.json` 现读 | ✅ 9/9 |
| 3 | 引擎 115 commits、HEAD `2f5f65b`（12-07 18:11） | `git rev-list --count` / `git log -1` | ✅ |
| 4 | FEATURES 27 行 = passing 20 / blocked 7 | 解析 `FEATURES.md` 表 | ✅ |
| 5 | 研究文档 17 份 11,820 行；其中十四份 10,939 行 / 2,185,484 B | `wc` | ✅ |
| 6 | `_raw` 2,923 文件（1,272 项）；深读卡 26 张 4,296 行 | `find` / `wc` | ✅ |
| 7 | 许可台账 77 行数据（含表头 78） | `wc -l` | ✅ |
| 8 | L0 清单 71 / L0.5 1,000 / R5 50 / B1-A 39 / B1B 78 | 各 TSV 行数减表头 | ✅ |
| 9 | EdgeSpeech 25 slug = TRUE_100 20 + repo-docs 3 + 弃 1；pipecat 15 目录；TEN 3 | 组 README 计数 / `ls` | ✅ |
| 10 | livekit DeepWiki INDEX 44 条、s2s 52 条 | 数 INDEX 条目 | ✅（与两仓 README 状态表一致） |
| 11 | `repos.tsv` 225 行；A 14 / A+B 2 / B 7 / C 45 / D 89 / E 67；图谱档 9；有镜像 125 | 现算 | ✅（09:4x 口径）；**公开化刷新后**（11:0x）= 223 行；A 13 / A+B 2 / B 7 / C 45 / D 150 / E 6（66 仓补知识层后原 E 档转 D，见顶部节步骤 4） |
| 12 | 真机 RTF：zh-small 0.017（231 MB）/ zh-wenet 0.031（373）/ trilingual 0.043（393）/ paraformer-zh-2023 0.052（430）/ sense-voice 0.053（498）/ zipformer-ctc-zh 0.076（1518）/ whisper-small 0.394（1090）/ fire-red-asr2-ctc 0.443（1908）；真/宿 1.3–1.7 | `L0-DEVICE-REPORT.md` L11–38 逐行 | ✅ |
| 13 | 宿主梯队各值（0.013 / 0.019 / 0.021 / 0.023 / 0.024 / 0.031 / 0.034 / 0.052 / 0.139 / 0.149 / 0.208 / 0.257 / 0.736 / 0.854） | `L0-RTF-REPORT.md` | ✅；**订正**：nemo-parakeet-tdt-0.6b-v3 的 zh6 是空输出（纯英文模型），初稿照记忆卡写进中文梯队，已删并注明；梯队标明是摘录 |
| 14 | L0.5 中文 3.97 / 4.06 / 4.17 / 4.55；英文 parakeet-unified 3.48 / canary 4.52 / parakeet-tdt 5.08 | `L05-ACCURACY.md` §0 第 1–2 条、L115 | ✅；**订正**：按结论行口径写——whisper-small 5.00 属 slow 档、仅前 100 句/集（L115），与 fast 档不可直接比；本会话记忆卡原记「英文榜第三 whisper-small 5.00」，已同步改 |
| 15 | B1 zh6 partial 736–1236 ms；B1B @500 A 675–2081 vs B 500–606 | W3 §0.8 / §2.3、§8 | ✅ |
| 16 | livekit 延迟基线 0.55 / 0.85 / 1.05 / 0.75 | `research/11` §0-7 | ✅ |
| 17 | Moshi 双许可 | 仓内 `LICENSE-MIT` / `LICENSE-APACHE` + README L272 / L277 | ✅（对方新事实，回源确认后吸收） |
| 18 | Easy-Turn 800 条（300/300/100/100，0.734 h）；KWS chunk-8 160 ms；Smart Turn 中文误切断 42.9% | `research/08` §11.3 / §10；`research/10` §3.1；`research/08` §3.2 | ✅ |
| 19 | X-NLP-2：4.13→4.62、3.08→5.00 | `research/13` §2 F2 | ✅ |
| 20 | 引擎：vivo dictation 11.58%（宿主 11.66%）/ meeting 二次解码 8.79%（8.83%）；2 线程 0.090；棘轮 15.33% < 19.21%；meeting 11.79% < 12.08% | `realtime-asr-agent/PROGRESS.md` / `DECISIONS.md` | ✅ |
| 21 | 手机：无 `SpeechRecognizer` 实现；机型白名单 | `REPORT.md` §2；`notes/recorder-transcribe-flow.md` L12、`REPORT-PHASE2.md` L12 | ✅；**订正**：白名单一句出自阶段 2 的笔记，初稿把来源只写成阶段 1 报告，已改 |
| 22 | 产品侧内部项目：Sortformer DER 3.96% / RTF 0.098；K=2 时 49.24%、K=4 时 1.98% | 内部回写件 F1 / F5 | ✅ |
| 23 | 大名单 122 仓、约 11.8 GB | `voice-landscape/README.md` | ✅ |
| 24 | `tools/vivo_recorder_asr.py` / `bench/cer_vivo.py` 行数 | `wc -l` | ✅ 830 / 183（台账初稿记 816 / 178，按现值写） |

未逐条回源、沿用各线终局件原文的断言：W3 §2 选型表数值（本轮通读 §0–§8 原文）、B1 / B1B 其余读数、realtime 其余数字（PROGRESS 12-07 条原文）、research/13 各 F 行判定（本轮通读原文）。

## 与并行会话的对账结果

- **吸收对方 4 个仓**：`MoonshotAI/Kimi-Audio`（判级、未克隆）、`NVIDIA/NeMo-text-processing`、`NVIDIA/workbench-example-nemo-punctuation`、`Open-LLM-VTuber/Open-LLM-VTuber`。
- **吸收对方 3 条新事实**（均回源确认）：Moshi 双许可；L0.5 英文榜结论行 = parakeet-tdt-0.6b-v3 5.08（whisper-small 5.00 是 slow 档前 100 句/集；x-asr-480ms 英文全量 10.34）；五个仓另有 understand 图谱（VTuber / BigVGAN / NeMo-Speech.cpp / NeMo-text-processing / NeMo-speech-data-processor）——补齐后两边「有图谱的仓 = 9」一致。
- **对方一处抽验记录与盘上不符**（未改对方文件，记在 `README.md` §5）：其 PROGRESS「本轮新发现 4」称 `aiplus/PROGRESS.md`（626 KB）首行是「# speech-asr 台账」；现查该文件 11,130 B、首行「# aiplus 四流水线 PROGRESS…（2026-11-12）」，626 KB 的是 `speech-asr/PROGRESS.md`。
- **口径差（两边都对，不可直接比）**：研究文档行数（17 份 11,820 vs 十四份 10,939）；判级口径（对方 09:33 订正后 = 明确判级核心 58 / 全表 66〔公开化刷新后〕；初稿的 78 是含 20 条「未判级」备注的虚高数——本包 A/B/C 67）；页数口径（内容页 `.md` vs INDEX 条目）；真机 / 宿主倍率（1.3–2.3× 全体范围 vs 离线 / 流式分档中位数）。

## 本轮新识别的缺口（各线台账未记）

1. **`NVIDIA/NeMo-Speech.cpp` 没进第二运行时候选评估**：本地有 understand 图谱（1037n / 1513e）+ explain 12，但 `research/08` §7.2 的第二运行时清单未列 → 建议补评。
2. **`Open-LLM-VTuber` 有图谱无判级**（445n / 851e + explain 6）。
3. **大名单 122 仓里 63 仓至今只有克隆**（对方已点名，本包 D / E 档口径为 157 行）。**【2026-12-09 已补：60 个 DeepWiki TRUE_100 + 5 个 repo-docs + 1 个无文档，见顶部节步骤 3】**

## 已知残留

- `repos.tsv` 的深度档是人工标注，D / E 档可能混有被别的线读过的仓；本机语音仓以 `multimodal` 类散落多线，清单不保证穷尽。
- ★ / 许可 / 推送日期只有大名单与部分知识组有值。
- 一次性脚本原在 /tmp，现拷在 `_work/oneoff-scripts/`（未固化成可复跑工具，见 `06-open.md` §3）；~~未登记进 work4ai 索引 / kglab~~ 2026-12-09 已登记五处索引，kglab 图侧已入库（向量侧待批）。
- ~~两份汇总的收口方式待用户裁决~~ 2026-12-09 10:1x 用户裁决：并入同一组，本包放 `detail/`（见顶部节与 `README.md` §5）。

## 产物清单（md5 前 12 位与行数，2026-12-09 19:1x 重算〔公开化与口径订正后〕；PROGRESS.md 自身不列，`demos/` 终验见顶部节步骤 5）

```
f99fda3c53bd README.md
81a0848f11b9 01-knowledge.md
ab16f53d1a25 02-selection.md
ca890cd47113 03-repos.md
2fee69d069d1 04-engine.md
cdf41ae323db 05-pitfalls.md
2727e383e4a2 06-open.md
d4ea65a53ea2 repos.tsv
44e11b3b87a2 CONCEPT-CARDS.md
 110 README.md
 229 01-knowledge.md
 131 02-selection.md
 369 03-repos.md
 140 04-engine.md
  59 05-pitfalls.md
  54 06-open.md
 224 repos.tsv
 227 CONCEPT-CARDS.md
```

注：`03-repos.md` 与本文件的镜像副本做过公开化路径替换，md5 与上面清单不同——清单是活语料口径（2026-12-09 19:5x 注）。
