# 讲透Voice-Survey · 语音知识总汇（2026-12-09）

> **范围**：本机已调研过的语音 / 人声相关知识与仓库——aiplus 三条线（speech-asr 选型研究、realtime-asr-agent 工程、voice-landscape 仓群落地）+ 知识组（edge-speech / pipecat-ai / TEN-framework / PaddleSpeech / awesome 清单）+ 关联项目回写（产品侧 ASR 服务，内部项目）+ 相邻层（弹药库配方、书库、课程目录）。配套：机读仓清单 `REPOS.tsv`（223 行 × 22 列 = 核心 188 + 详版增量 35）· 操作手册 `PLAYBOOKS.md`（给智能体，照着做）· 学习路径 `LEARNING-PATH.md`（给个人提升，含 33 题自测）· 台账 `PROGRESS.md` · 路由 skill `voice-stack` · 详版分册 `detail/`（同题并行会话的机制级详解，2026-12-09 并入本组）· 概念卡与最小实验 `detail/CONCEPT-CARDS.md` · 智能体导航 `_kb/`。
> **归档**：work4ai `讲透宇宙/05-侦/讲透Voice-Survey/`（2026-12-09 由 `aiplus/voice-survey/` 迁入，旧位置留转向 stub；公开镜像的提交与推送记录见同目录 `PROGRESS.md` 文末「收口轮」「收口结果」）。
> **性质**：只汇总、不新增研究——数字全部转述自各线终局件并带出处锚；本轮**没有重跑任何基准、没有新抓任何仓**。可信度沿用各线口径：✅ 一手核实 · ⚠️ 二手 · ⚡ 推断。
> **怎么用**：要结论看 §0 / §3；要「某一层我们研究到哪」看 §1；要「某仓本地有没有、研究过没」查 `REPOS.tsv`（读法见 §4）；要入口看 §5；踩坑看 §6；要续做看 §7。再提「语音 / 人声 / 语音 agent」先读本文件，再进对应线的台账。

## 任务路由（智能体先看这张表，再决定读哪里）

| 你要做的事 | 去处 | 不要做的事 |
|---|---|---|
| 回答「选什么模型 / 能不能做 / 能不能商用」 | 本文 §3.2 → §3.6 → §3.7；数字回唯一数字源 `$SA/bench/r5/R5-EVIDENCE.md`（`$SA=/usr-data/data2/aiplus/speech-asr`） | 不要引清单 / 榜单里的数；不要替用户做 §7 的待裁决项 |
| 查「某仓本地有没有、研究过没、有没有 DeepWiki」 | `REPOS.tsv`（查询配方见 `PLAYBOOKS.md` PB-0） | 不要凭记忆答仓名 / 归属（改名仓多） |
| 动手：跑 RTF / 评分 / 延迟 / 判许可 / 上真机 | `PLAYBOOKS.md` 对应手册（PB-1…PB-5） | 不要凭记忆写命令——子命令与参数以源码 docstring 为准 |
| 接手 speech-asr 或 realtime-asr-agent 线 | `PLAYBOOKS.md` PB-7 → 该线 `PROGRESS.md` | 不要重跑已收官的 W3 / R5；状态只认 `verify.py` 写的 `passing` / `failed` / `blocked`（主会话只能写 `active` / `not_started` 认领标记） |
| 问「为什么这么选」、要机制级解释 | 详版分册 `detail/01-knowledge.md`（端点 / 轮次 / 延迟 / 运行时事实）；选型读法 `detail/02-selection.md` | 本文只给结论层，机制细节不在本文 |
| 人要学（从零到能做选型 / 工程） | `LEARNING-PATH.md`（先做 §0 五题定位） | — |
| 上手概念、做最小实验 | `detail/CONCEPT-CARDS.md`（8 张卡：白话 → 核心 → 数学 → 实验 → 自测；实验在 `detail/demos/`，纯标准库） | 实验数字是合成的；实测数字看各卡「本机实测对照」 |
| 按「索引 → digest → 源件行区间」三步查 | `_kb/INDEX.tsv` → `_kb/digest/<id>.md` → 源件行段（`_kb/SECTIONS.tsv`） | 别整表读 `REPOS.tsv`、别一次读完本文 |
| 查原「仅克隆」66 仓的 DeepWiki / repo-docs | [`../讲透Voice-Landscape/`](../讲透Voice-Landscape/README.md)（2026-12-09 建组） | 那里只有知识层，研究线结论仍回 `REPOS.tsv` |
| 刷新仓表 / 新仓入库 | `PLAYBOOKS.md` PB-6 + `PROGRESS.md`「REPOS.tsv 配方」 | 不要手改统计数字，一律重算 |

## 0. 速览

1. **五块资产**：A 选型研究线 `speech-asr`（2026-11-23 开线，17 份研究文档 11,820 行 + 26 张书籍深读卡 + 七套基准报告 + W3 选型报告 v0.10）· B 工程线 `realtime-asr-agent`（2026-11-30 开线，C++17 全端侧实时转写引擎，S0–S7 宿主侧终态，115 commits）· C 仓群落地 `voice-landscape`（11-27~28，13 族 122 仓）及四个知识组（edge-speech 22 / pipecat-ai 15 / TEN 3 / PaddleSpeech 1 / awesome 清单 8）· D 关联回写（产品侧 ASR 服务，内部项目；同机型 MNN 管线的一手设备数据）· E 相邻层（弹药库 GPT-SoVITS CPU、Wav2Lip CPU 两条已验证配方；书库 5 本语音书）。
2. **目标机事实钉死**：飞腾 pd2508（长城 Kylin 桌面 Android 16，8 核自研 ARMv8 `CPU part 0x862`：2 大核 2.9 GHz + 6 小核 1.9 GHz，**CPU-only**，12.5 GB）；NNAPI 三层堵死（无 vendor 加速 / HAL 是 AOSP CPU 参考实现 / termux 包编译期 `__ANDROID_API__=24`）；宿主机 Phytium D3000 **同核**（8 核 2.5 GHz 单簇）→ 宿主 RTF 排名可迁移到设备（真机/宿主实测 1.3–2.3×；预估口径离线 ×1.5–1.8、流式 ×1.9–3.1）。
3. **选型结论**（W3 v0.10，经 review1–review8 多轮审查定稿，`speech-asr/bench/W3-SELECTION-REPORT.md` §0）：中文优先 = paraformer-zh-small ≈ paraformer-trilingual（0.781 / 0.784，硬币级，默认 zh-small）；中英均衡 = sense-voice-2024（0.778，**许可附条件待法务**）；中文流式 = streaming-zipformer-bilingual-mobile（英文能力不可信）；极致轻量 = paraformer-zh-small（78 MB，真机 RTF 0.017）。
4. **工程实证**：引擎落「流式 bilingual-mobile int8 + paraformer-zh-small 二次解码」——宿主 FLEURS-300 dictation CER 11.66%（W=900）/ meeting 二次解码 8.83%；vivo 替身机同口径 **11.58% / 8.79%**，首字 732 ms 与宿主逐值相同；**线程 2–3 条优于默认 4 条**（D-038 待裁决）。
5. **许可红线**：red 5 个模型（streaming-zipformer 2025-06-30 三包全链无授权声明 + reverb-diarization v1/v2 非生产许可）；附条件件 sense-voice-2024（HF 卡 FunASR Model License v1.1 与 ModelScope Apache-2.0 互斥）；moonshine-base-zh 非商用；ZipVoice / F5-TTS 权重 CC-BY-NC；LiveKit turn-detector 模型许可连「用输出训练其它模型」都禁。
6. **负面结论（省下的功夫）**：不立项——NNAPI、端点模型、LLM 纠错、音系规则纠错、句级 n-gram 重排（解码级 n-best 重打分未测，X-NLP-5 候选待裁决）、端到端 Speech LLM、语音 Agent 框架层、OpenAI Realtime API（触 coding plan 红线）、流式 TTS（sherpa-onnx 2.0.3 没有）、语音分离 / 声音转换。
7. **清单 ≠ 事实源**：四份 awesome 清单深读记下约 180 条出入、**没有一条改变选型结论**；大名单实测改名 12 / 已下线 3（另 diffsvc 原仓 404、只收社区镜像）/ 查无 10。
8. **最大未决**：目标机 11-30 起离线 → 7 个真机界面 E2E 行 blocked；D-022（§12 CER 门切段口径 +0.33）；D-038（线程标定）；sense-voice 许可；核心 188 仓里原 **66 仓只有克隆**（2026-12-09 10:26 已补知识层：60 DeepWiki / 5 repo-docs / 1 无文档，见 §4.4）。

## 1. 语音栈全景：每一层「调研过的知识 × 代表仓 × 结论」

读法：结论列的状态词沿用 SPEECH-MAP 口径——**进线**（进推荐组合）/ **观察**（有条件候选）/ **侦听哨**（只追不动）/ **出局**（判过级不进）/ **只读设计**（借设计不引代码）/ **未判级**（只有知识产物或只有克隆）。锚前缀 `SA:` = `/usr-data/data2/aiplus/speech-asr/`。

| # | 栈层 | 我们调研过的知识（锚） | 代表仓 / 模型包 | 结论 · 状态 |
|---|---|---|---|---|
| 1 | 采集 · 重采样 · 特征前端 | DR-DSP-3：48k→16k = 低通 + ↓3，超 fs/2 分量只折回不消失（默认重采样器 8.1 kHz 处 −12.7 dB，soxr ≥45 dB）；DR-DSP-1：STFT 窗长 = 分辨率–泄漏权衡、语音准平稳 30–40 ms；DR-GME-1：临界频带 / mel 滤波器组（1 kHz 以下线性、以上对数）（`SA:research/books/deepreads/`） | pytorch/audio（讲透audio）、librosa、FFmpeg、sox | **不自写前端**：特征提取随 sherpa-onnx 模型包走（KWS 默认 16 kHz / 80 维）；设备采集若出 48k 须带数字抗混叠 |
| 2 | 降噪 · 增强 · AEC · 分离 | GTCRN 基线（`gtcrn_simple` 0.54 MB，流式 RTF 0.098）；降噪工厂 gtcrn / dpdfnet / voxlock 宿主已测；DR-HB-3「为人耳的增强未必帮 ASR」+ SNR 七档口径（clean/20/15/10/5/0/−5 dB）；引擎实测 md68 开降噪 CER 5.03%→6.19%（**变差**）；VoxLock 算力超预算 2 倍；RE-USE / ZipEnhancer / voice-isolator 仅观察（`SA:research/13` F8、`SA:research/07` §2） | ClearerVoice-Studio（MossFormer2/FRCRN）、DTLN、asteroid、DeepFilterNet、FullSubNet、DCCRN、rnnoise、noisereduce | 推荐组合里降噪是**可选件、只在高噪声场景挂**，默认关（D-019）；质量 / SNR / 分人数据（B1-B/C/D）未做；AEC 不适用（设备禁外放，退化为 VAD 端点 + 拒识） |
| 3 | VAD · 唤醒 · 情绪 · 音频事件 | Silero VAD（MIT；宿主 0.0063；**出段机制**源码 + 1200 跑实测：段末 = 缓冲区尾 − `min_silence`，自带滞回 threshold − 0.15）；端点指标六件套（DR-HB-4：非语音帧占比 / 切音·误触发分列 …）；KWS `zh-en-3M` int8（约 39 MB，chunk-8 延迟 160 ms，sanity RTF 0.047–0.050）（`SA:research/11` §7.5、`SA:research/10` §1） | silero-vad、ten-vad、libfvad、py-webrtcvad、openWakeWord、onnx-wakeword、emotion2vec、PANNs、AST、YAMNet、CLAP | VAD **进线**（默认 Silero v4 重导出）；ten-vad 技术A/许可B 备选；唤醒首选 sherpa KWS zh-en-3M；情绪 / 音频事件类**未判级** |
| 4 | ASR 离线 | L0：清单 71 行（ASR 50 + 配套件 17 + 测试音频 4）的宿主 RTF（`SA:bench/l0/L0-RTF-REPORT.md`）；L0.5：中文 CER / 英文 WER（`SA:bench/l05/`）；候选全景（`SA:research/03`）；公开基线（`SA:research/05`）；前沿增量（`SA:research/04`：候选池零净增） | paraformer 系、SenseVoice、zipformer-ctc、whisper、moonshine、dolphin、nemo 系、FireRedASR、Fun-ASR、Qwen3-ASR | **进线**（默认链路）；四预设榜见 §3.2 |
| 5 | ASR 流式 | 13 个流式候选 × 3 端点档（`SA:bench/b1/B1-LATENCY.md`，39 行 × 27 列）；工厂只有 6 个；NeMo 导出件须 `model_type='nemo_transducer'` | streaming-zipformer（bilingual-mobile / zh-14M / multi-zh-hans / 2025-06-30 三包）、streaming-paraformer、x-asr-480ms、nemotron 流式、nemo-streaming | **进线**（中文流式 = bilingual-mobile）；2025-06-30 三包许可 red 除名；详见 §3.2–3.4 |
| 6 | LLM 型 ASR · 语音对话 LLM | Qwen3-ASR-0.6B（真机 RTF 0.349、峰值 1853 MB）；Fun-ASR-Nano（官方 `keywords` 不是热词、fp16 不安全、>60 s 拒收）；级联 vs 原生（`SA:research/04` §1、`SA:research/09`） | Qwen3-ASR、Fun-ASR、Qwen-Omni 系、Moshi、Kimi-Audio、VibeVoice、Seamless、GLM-4-Voice、Step-Audio、MiniCPM-V | **侦听哨**（升级条件 = ≤1B 级且设备 RTF<1 的原生语音对话模型）；Moshi / Kimi-Audio 只读设计；端到端 SLM 在 CPU-only ARMv8 无现实路径 |
| 7 | 说话人：声纹 · 分人 | pyannote-seg-3.0 + CAM++ 宿主 RTF 0.057 / 0.107；声纹四件 RTF；EER + minDCF + DET 口径已定（`SA:research/13` F10）；产品侧内部项目 Sortformer v2.1（DER 3.96%、RTF 0.098、算法延迟 ~15 s）与「K 偏小是灾难」 | pyannote-audio、3D-Speaker（CAM++/ERes2Net）、wespeaker、speechbrain（ECAPA） | 分人**进线**（可选件，引擎里默认关）；DER / EER 未自测；reverb-diarization v1/v2 许可 red |
| 8 | 后处理：标点 · ITN · 热词 · 纠错 | punct-ct-transformer（离线 RTF 0.0002）；自写保守中文 ITN；热词必须 `modified_beam_search`；X-NLP-1/2 判负、X-NLP-3 判正（`SA:bench/nlp/XNLP-REPORT.md`）；繁简口径误差（whisper-small 19.41%→9.53% after t2s） | sherpa 标点包、NeMo-text-processing（未判级） | **端侧后处理只剩热词偏置 + 标点 ITN 两路**；热词默认永久关闭（增益 = mbs 解码效应，D-033）；槽位 / 意图最小路径（F14）候选未立项 |
| 9 | 端点 · 轮次 · 打断（对话管理） | 端点判定四方案判级（`SA:research/08` §3）；独立等待窗臂 B1B（`SA:bench/b1/B1-WAITWIN.md`）；livekit 整仓深读（`SA:research/11`，3,459 行）；HF speech-to-speech 抢跑轮次 / 宽限闸（`SA:research/12`）；Easy-Turn-Testset 800 件 | livekit/agents、pipecat（smart-turn）、ten-turn-detection | 方案 c（VAD + 离线 ASR + 标点）**A**；Smart Turn v3.2 B（权重许可未核）；LiveKit turn-detector C → **端点模型不立项**；提交延迟 = **max(等待窗, 静音窗 + 识别耗时)** |
| 10 | TTS 合成 | sherpa 7 个 TTS 工厂（vits / kokoro / matcha / kitten / zipvoice / supertonic / pocket）；**2.0.3 没有流式 TTS**（R6-4）；RPi4 速度序（⚠️）；弹药库 verify-04（GPT-SoVITS 节点 13 CPU 出 wav）（`SA:research/07` §3） | vits-zh-aishell3、vits-piper-zh、kokoro、MeloTTS、ZipVoice、GPT-SoVITS、CosyVoice、F5-TTS、fish-speech、IndexTTS、ChatTTS | 中文 TTS 零工程量路径 = sherpa `vits` 现成包；Kokoro 进线候选；CosyVoice 出局；ZipVoice / F5-TTS 非商用；**TTS 精度/速度零实测**（禁声，只做文件级 + ASR 回环） |
| 11 | 变声 · 歌声合成 · 克隆 | 仅清单层判级：克隆 = ZipVoice（A，权重 CC-BY-NC，只作内部评估）；转换关闭（`SA:research/09` §5.3） | 06 族 15 仓（RVC、so-vits-svc、seed-vc、OpenVoice、DiffSinger、Amphion…） | **关闭 / 未判级**（本线范围外） |
| 12 | 神经编解码 · 声码器 | 无专项研究 | 05 族 11 仓（EnCodec、DAC、SNAC、Mimi、Vocos、HiFi-GAN、BigVGAN…） | **未判级**（BigVGAN、NeMo-Speech.cpp 有 understand 图谱） |
| 13 | 语音翻译 | 无专项研究 | seamless_communication | 观察（未评级） |
| 14 | 反欺骗 · 水印 · 深伪评测 | 无专项研究 | 10 族 8 仓（AASIST、RawNet2、AudioSeal、WavMark、speech_df_arena…） | **未判级** |
| 15 | 音乐生成 | 无专项研究 | audiocraft、YuE、ACE-Step、riffusion | **未判级** |
| 16 | 对齐 · 字幕 · 工具链 | WhisperX 能力走 sherpa（对齐 = `sherpa-onnx-fa`，设备在位、用法未跑） | whisperX、MFA、stable-ts、ffsubsync、aeneas、Resemblyzer、SubtitleEdit | whisperX **出局**（判 C）；其余未判级 |
| 17 | 数据集 · 基准 | L0.5 四集：FLEURS（`cmn_hans_cn` / `en_us`）、LibriSpeech test-clean、MagicData SLR68；公开榜只借口径不借数 | open_asr_leaderboard、DNS-Challenge | 法定口径 = 中文去括注；Open ASR 的 RTFx 是 GPU 口径 |
| 18 | 语音 Agent 框架 | livekit 整仓深读 + 全量档图谱；speech-to-speech 整仓深读；pipecat 15 仓 / TEN 3 仓 / Open-LLM-VTuber 知识库（`SA:research/10` §1） | livekit/agents、pipecat、ten-framework、Open-LLM-VTuber、HF speech-to-speech、OpenAI Realtime | **框架层不引入**（设备无 Python），只抄设计：端点三信号、provider 隔离、许可分层、抢跑轮次；OpenAI Realtime 触红线 |
| 19 | 端侧整机 / 语音助手 | edge-speech 组 DeepWiki 20 仓（选型线未逐仓判级） | openwhispr、willow、rhasspy、OVOS、mycroft、buzz、Whisper-WebUI、marmalade | **未判级**（只做知识层） |
| 20 | 运行时 | sherpa-onnx 2.0.3 为主轴：离线工厂 20 / 流式 6；真机 CLI harness（termux 包 18 个二进制直跑）；understand 全链 6293 节点 / 12725 边 | sherpa-onnx、audio.cpp、transcribe.cpp、sherpa-ncnn、vosk-api、MNN（产品侧内部项目） | sherpa-onnx **A（主运行时）**；vosk A 待测；audio.cpp / transcribe.cpp B（NDK 可构建性待验）；sherpa-ncnn A 备选未测 |

**一句话读法**：研究深度从上到下递减——第 1–10 层有「知识 + 实测 + 判级」，第 11–17、19 层主要是「仓落地 + DeepWiki」，第 18 层有「深读 + 图谱」但结论是不引入。

## 2. 各线来龙去脉与终态

### 2.1 A 线 · speech-asr（端侧语音栈选型研究）

- **起点**（2026-11-23）：用户令在目标机对 ASR / 分人 / 降噪候选做真机对比选型；两份输入材料「不一定对」→ 先核验再上机。随后三批扩展输入：用户语音地图 + 5 本语音书 + 8 份 awesome 清单，都要深研并融入选型。
- **研究流程**：R0 设备侦察 → R2 存在性核验（96 条：✅72 / 🔍17 / ❌7）与许可终审（`SA:research/01`、`02`、`licenses.tsv` 78 行）→ R3 候选全景（`03`）+ 前沿增量（`04`）+ 公开基线（`05`）→ 清单深研（`06`–`09`，综合层 `10`）+ 用户地图对账（`SPEECH-MAP.md`）→ 书籍融合（`13`，F1–F14 融合点 + X-NLP 三实验）→ 两仓整仓深读（`11` livekit、`12` speech-to-speech）→ 基准 L0 / L0.5 / B1-A / B1B → 证据表 R5 → 选型报告 W3（v0.1 → v0.10，review1–review8）。
- **终态**：W3 v0.10 定稿（303 行，md5 `8fdd648e…`，「不再改」）；research/11 v1.3（3,459 行）；sherpa-onnx / livekit-agents / speech-to-speech 三仓 understand 全链归档。**选型数字唯一引用源 = `SA:bench/r5/R5-EVIDENCE.md`**（改数字一律改 `bench/r5/` 重跑 build，不手改 W3）。
- **口径演进提醒**：`SPEECH-MAP.md`（11-25）写「流式出局，改道 VAD 分段 + 离线模型（方案 c）」——那是当时对**实时语音 agent 端点判定路线**的判断；B1-A 流式延迟实测（11-27）后 W3 仍给出流式候选榜（P3），realtime-asr-agent 的主链路就是流式模型。读旧文档先看日期。
- **台账**：`SA:PROGRESS.md`（1,982 行，断点恢复先读末节）。

### 2.2 B 线 · realtime-asr-agent（全端侧实时转写引擎）

- **定位**：C++17 核心（sherpa-onnx **C API 动态链接**）+ 三薄壳（CLI / JNI / Python bench）+ JSONL 事件协议；四场景 M1 听写 IME / M2 会议记录 / M3 语音命令 / M4 棘轮调优闭环；LLM 唯一出口 = LAN 网关 `gateway/llm_gateway.py`（coding plan glm-5.3-flash 意图 / glm-5.3 摘要，只收文本）。
- **管线**：`AudioRecord/WAV → [Denoise?] → Silero VAD → 流式 zipformer int8 → EndpointController(静音窗 S + 等待窗 W，max(S,W) 锚在停嘴时刻) → Policy(profile) → [离线二次解码] → 标点 + ITN → JSONL`。
- **终态**（`/usr-data/data2/aiplus/realtime-asr-agent/PROGRESS.md` 顶部节，2026-12-07）：设计 + S0–S7 宿主侧完成并过终审修复波；门控 `verify.py --all` = **20/27 passing**，余 7 行（M1/M2/M3 真机界面 E2E）blocked——用户 12-07 裁决（D-037）**手机上只做文件级测试、不走界面 E2E**。115 commits，HEAD `2f5f65b`。
- **关键决策**（`DECISIONS.md` D-001…D-039）精选：方案 A 单一 C++ 核心（D-002）；C API 动态链接（D-003）；端点 = 应用层 `max(S,W)`、端点模型不立项（D-006）；二次解码只按 profile 触发（D-007）；热词只作用于流式 transducer + mbs（D-016）→ 默认永久关闭（D-033）；降噪默认关（D-019）；英语不设门（D-021）；Java + 无 gradle 构建 APK（D-023）；M3 default-deny + 闭合 schema（D-031）；棘轮 promote dictation W=900 / meeting W=1000（D-032/034/035）。
- **断点协议**：`PROGRESS.md` 顶部节 → `DECISIONS.md` → `FEATURES.md`（状态只由 `tools/verify.py` 写）→ `docs/DEVICE.md`。

### 2.3 C 线 · voice-landscape（人声 13 族大名单落地）与知识组

- **大名单落地**（2026-11-27~28）：两份清单（9 族版 + 13 族版）合并 162 行 → **122 个唯一仓**（新克隆 108 + 本地已有 14），13 个族目录，35 条软链 / 断链 0；24 行不落地（查无 10 · 已下线 3 · 商用 2 · 数据集 6 · 配方 3）；约 11.8 GB。落地目录 `/usr-data/data2/repos/voice-landscape/<族>/<owner>__<repo>`，台账 `/usr-data/data2/aiplus/voice-landscape/README.md`（逐仓 ★ / 许可 / 最近推送）。
- **清单勘误**（实查，截至 2026-11-28）：改名 / 迁移 12（如 `FunAudioLLM/*` → `QwenAudio/*`、`NVIDIA/NeMo` → `NVIDIA-NeMo/Speech`、`usefulsensors/moonshine` → `moonshine-ai/moonshine`）；404 / 下线：`coqui-ai/XTTS-v2`、`microsoft/FastSpeech2`、`Stability-AI/stable-audio-open`；查无 10（Qwen-Audio-3.0-TTS、SenseAudio-TTS-1.5、FLASepformer、JAEC、ConvexLLM、FAMA…）。
- **知识组**（均 2026-11-25 建组，DeepWiki 一次过）：edge-speech 25 slug（20 TRUE_100 + 3 repo-docs + 弃 1；本地 22 个）· pipecat-ai 15 仓（14 TRUE_100 共 465 页 + repo-docs 1）· TEN-framework 3 仓（126 页）· PaddleSpeech 1 仓（33 页）。归档 `~/ai/work4ai/讲透宇宙/05-侦/讲透{EdgeSpeech,pipecat-ai,TEN-framework,PaddleSpeech}/`。
- **注意**：这批大名单仓 **11-28 落地后没有单独跑 DeepWiki**——`REPOS.tsv` 里 122 仓中 56 仓的知识产物来自更早的其它线（AI-10K、ShortDrama、agent-repos 批等），原 66 仓仅克隆（2026-12-09 已补：DeepWiki 60 / repo-docs 5 / 无文档 1）；被研究线明确判过级的 37 仓。

### 2.4 D · 关联回写：产品侧 ASR 服务（内部项目；同机型 MNN 管线）

产品侧向研究线回写的一手事实（内部件，项目名与仓路径不进公开版；逐条带锚；项目数字 = MNN 运行时 + 自有语料，**与研究线数字不能直接相减**）：

- **Sortformer v2.1 端侧自接完成**（MNN 运行时）：峰值 766/798 MB、RTF 0.098、DER 3.96%；算法延迟 ~15.1 s；低延迟档（c6/c3）真机 RTF ≈ 1.74 → 已删除。
- **SeACo 热词端侧已落地但没测过效果**：仅静态文件入口（会话级无热词参数），既定验收门未落、准确率 / RTF 零实测。
- **FireRedASR2-AED int4**：离线 AISHELL-1 CER 2.98% / RTF 0.237；流式 CER 2.53% 但 RTF **0.796**、首字 2.8–3.2 s → 与研究线「AED 出局」同向。
- **Qwen3-ASR 0.6B（MNN HQQ）**：离线 CER 4.61% / RTF 0.145；流式 4.82% / 0.443；幻觉形态（同音近音 / 专名 / 凭空续写）与护栏清单。
- **分人稳定性**：同一对模型同一音频，官方 sherpa-onnx 2.0.1（ORT）DER 30.04% vs MNN 移植版 15.04%；**K 偏小是灾难**（K=2 时 49.24%，K=4 时 1.98%）。
- **评分三条经验**：VAD 空输出单独吃 CER（WeNet 500 条 6.399% 中 0.700pp 来自 4 条空输出）；ITN 口径制造非识别错误；离线定窗盲切可能比流式还差。

### 2.5 E · 相邻层

- **弹药库**（`~/ai/work4ai/讲透宇宙/05-侦/讲透Awesome-Universe/_kb/`）：shortdrama 卡 S3「TTS / 声音克隆」26 仓层；两条已验证配方——verify-04 **GPT-SoVITS 在节点 13 宿主机 CPU 合成出中文 wav**（九层依赖链逐层修法：模型源 / hf-mirror 302 / hf-hub<1.0 / transformers 离线检查伪装成缺文件 / torchcodec / G2PW），verify-08 **Wav2Lip CPU 口型同步**。
- **书库**（`/usr-data/data2/book/_agent/INDEX.tsv`，本轮现查 5 条）：Rabiner-Juang 1993、Yu & Deng 2015、J&M SLP3 2026 草稿、Springer Handbook of Speech Processing 2008、O&S DSP3 2009（文件名带 `mitres_6-dtsp` 系旧存误名）。
- **课程目录**（讲透名校课程）：MIT 6.8620[J] Spoken Language Processing 等条目——只有目录级，无课程内容。
- **不在语音范围**：impersonator 线（端云模仿游戏路由，纯文本 LLM，仅与目标机同型号设备）。

## 3. 选型结论与证据表

### 3.1 设备与运行时事实（一手实测）

| 项 | 事实 | 锚 |
|---|---|---|
| SoC | 飞腾 FTG340，8 核 `CPU part 0x862`，cpu3/cpu7 大核 2.9 GHz + 6 小核 1.9 GHz；熄屏下满频（带频率采样 494 行里低于 2.9 GHz 的 0 行） | `SA:bench/l0/L0-DEVICE-REPORT.md` L4–7 |
| 加速器 | 无 vendor NPU / OpenCL；NNAPI 臂 RTF 0.043 与 CPU 臂逐字相同 | `SA:research/SPEECH-MAP.md` R6-3 |
| 宿主机 | Phytium D3000，同 `CPU part 0x862`，8 核 2.5 GHz 单簇；pip sherpa-onnx 2.0.3 | 同上「决定性事实」 |
| 运行时 | sherpa-onnx 2.0.3：离线识别工厂 20 / 流式 6；离线 TTS 工厂 7；降噪 GTCRN / DpdfNet / VoxLock；VAD Silero / Ten；分人 / 声纹 / 标点 / KWS / 强制对齐 | `SA:research/03` §0.1 |
| 真机 harness | termux `android-aarch64-termux-shared` 包 18 个 bionic CLI 在 `/data/local/tmp` 直跑（配 termux `libc++_shared.so`），不装 App、不出声 | `SA:PROGRESS.md` |
| 线程 | 线程 ≤ 核数 − 1（小核 6 线程 0.13 vs 4 线程 0.08）；真机/宿主 = 1.3–2.3× | `SA:research/03` §0.2、L0-DEVICE-REPORT |
| 第二运行时 | audio.cpp / transcribe.cpp 判 B（README 无 Android / NDK 构建说明）；sherpa-ncnn / vosk-api 判 A 未测 | `SA:research/10` §1 |

### 3.2 W3 四场景选型（数字源 = `SA:bench/r5/R5-EVIDENCE.md`；CER zh = FLEURS / md68）

| 场景 | 推荐 | 关键数 | 许可档 | 备注 |
|---|---|---|---|---|
| P1 中文优先 | paraformer-zh-small-2024-03-09（默认）/ paraformer-trilingual（精度上限） | zh-small：CER 6.50 / 5.74，真机 RTF **0.017**，峰值 231 MB，78 MB；trilingual：2.87 / 3.13，0.043，393 MB，1060 MB；P1 0.781 vs 0.784 | A / B2（⚠️二手） | 硬币级并列；默认 zh-small 是**存储策略上的保守默认**（B0 预算未定） |
| P2 中英均衡 | sense-voice-zh-en-ja-ko-yue-int8-2024-07-17 | CER 3.73 / 英 WER 7.54，真机 0.053，498 MB，163 MB；0.778 | **B1 附条件，待法务** | 许可无争议备选：zh-small / paraformer-zh-2023 / sv-funasr-nano |
| P3 低延迟流式 | streaming-zipformer-bilingual-zh-en-2023-02-20-mobile（**按中文流式用**） | CER 6.66 / 3.96，真机 0.171，226 MB，347 MB；0.644（P3）/ 0.7415（P3b） | A | 包名的 en 不可信（英文 FLEURS WER 73.80）；中英双可用的流式包只有 x-asr-480ms（5.05/9.55，但长句 md68 24.09） |
| P4 极致轻量 | paraformer-zh-small | 同上；0.759 | A | 「流式 + 轻量」无唯一解：<60 MB 且许可无争议只有 zh-14M（CER 13.13） |

- **权重敏感性**：离线四强（trilingual / zh-small / sense-voice-2024 / paraformer-zh-2023）占满 P1/P2/P4 前四；P1 与 P4 的 #1 是硬币级；P3b 的 #1 保持率 0.92/0.74 属稳的一档。
- **red 除名对流式榜**：前 6 名名次不变、#7 起重排（n 13→10）。
- **包体口径（2026-12-09 补）**：表中「包体」= 发布包（tar.bz2）的**下载体积**。bilingual-mobile 的发布包（347 MB）同时装着 fp32 encoder（253 MB）与 int8 encoder（105 MB）两套，引擎实际只部署 int8 三件 = **122.4 MB**（`realtime-asr-agent/docs/MODELS.md`；dictation 闭包 202.8 MB）。引「装机体积」时用后者；W3 §5 的四场景合计（≈172 / 257 / 348–413 / 143 MB）是下载体积口径。

### 3.3 精度与速度（宿主 Phytium D3000 4 线程；真机 pd2508）

- **宿主 RTF 梯队**（中文 6 秒句，括号 = 包体）：paraformer-zh-small **0.013**（194 MB）< zh-wenet-aishell2 0.019 < zipformer-en-libriheavy-small 0.021 < moonshine-tiny-en 0.023 < paraformer-zh-int8-2025 0.024 < SenseVoice 三版 **0.031**（536–615 MB）< dolphin-base 0.034 < moonshine-base-zh 0.052 < funasr-nano 0.15 / omnilingual-300M 0.14 < qwen3-asr-0.6B 0.21 < nemotron-3.5 streaming 0.26 < fire-red-asr-large 0.74 < whisper-medium-aishell 0.85（`SA:bench/l0/L0-RTF-REPORT.md` L11–60、`SA:PROGRESS.md` L127；parakeet-tdt-0.6b-v3 是纯英文模型，zh6 空输出，en6 0.072）。sweep 终态 = `l0_results.jsonl` 75 OK / 2 FAIL。
- **真机 RTF**（`L0-DEVICE-REPORT.md`，495 行 OK / 0 FAIL；4 线程 / 不绑核 / zh6）：zh-small 0.017（231 MB）· zh-wenet-aishell2 0.031（373 MB）· trilingual 0.043（393 MB）· paraformer-zh-2023 0.052（430 MB）· sense-voice-2024 0.053（498 MB）· zipformer-ctc-zh 0.076（1518 MB）· parakeet-tdt-0.6b-v3 0.122（1380 MB）· whisper-small 0.394（1090 MB）· fire-red-asr2-ctc 0.443（1908 MB）。
- **长音频内存放大**：telespeech-ctc 57 秒峰值 5.9 GB（6 秒 0.9 GB）、zipformer-ctc-zh 2.5 GB → 长音频一律 VAD 分段。
- **精度**（L0.5，中文法定去括注口径）：离线 zipformer-ctc-zh 3.97 / paraformer-trilingual 4.06 / paraformer-zh-2023 4.17 / SenseVoice-2024 4.55（英 6.10）；英文 parakeet-unified 3.48 / canary 4.52 / parakeet-tdt-0.6b-v3 5.08；流式 x-asr-480ms 中 9.16（FLEURS 英 10.34）（`SA:bench/l05/L05-ACCURACY.md` L12–13、`L05-REPORT-noparen.md` L194）。
- **X-NLP 三判定**（`SA:bench/nlp/XNLP-REPORT.md`）：F1 音系规则纠错**判负**（音系占比 2.9–14.9%，全不达 15% 线；错误是词汇性同音层，「它→他」头名）；F2 字 4-gram 重排**判负**——实验范围是**句级候选重排**（在 6 个包的整句输出里选一），不是解码级重打分（fleurs_zh 4.13→4.62、md68 3.08→5.00；伪困惑度与 CER 负相关；n-best / lattice 重打分本机未测，X-NLP-5 候选待裁决）；F5 归一化口径**判正**（英文杀手 = nfkc_only，libri ρ=0.51 / fleurs_en 0.78）。

### 3.4 延迟（B1-A / B1B，宿主机、1× 实时节流喂入；真机未测）

- **首字**（B1-A，13 流式候选 × 3 端点档）：zh6 臂 part **736–1236 ms**（7 包 ≤873，例外 x-asr-480ms 1236）；fin@300 1423–1555 ms（最快 zh-14M 1423）；bilingual-mobile part 818 / fin@300 1455 ms。
- **端点等待窗**（B1B，独立等待窗臂，100 ms 块量化）：中文 5 个非 red 流式候选在 W=300/500/800 ms 下停嘴→提交 = W 或 W+100 ms（bilingual-mobile 300/500/900）；慢解码候选在 W=300 够不到（nemotron-3.5 573 ms）。@500 zh6 同 11 包：A 臂（VAD 静音窗）675–2081 ms vs B 臂 500–606 ms。
- **读数纪律**：跨候选比较只用分臂列；`sil` / `asr` 不可跨臂比；fin@500/800 由素材停顿结构决定不用于区分候选；RTF 只代表稳态吞吐，不能从 RTF 推首字。
- **与 livekit 对表**：提交延迟 = **max(等待窗, 静音窗 + 识别最终结果耗时)**（期限锚在回溯后的停嘴时刻）；livekit `e2e_latency` ≠ B1 `e2e_final_ms`（同名异义）。

### 3.5 realtime-asr-agent 实测

| 环境 | dictation（W=900） | meeting（W=1000 + 二次解码） | 其它 |
|---|---|---|---|
| 宿主（12-03 棘轮终态 / 12-07 同日复跑） | FLEURS-300 流式 **11.66%**（12-07，`--no-post`）；100 句 10.89%（W=900） | 流式 **11.79%** / 二次解码 **8.83%** | zh6 门控：首字 736 ms / final 208 ms / RTF 0.09 / RSS 213–214 MB |
| vivo V2353A（iQOO Z9x，SM6450，12-07 文件级） | **11.58%**（去括注 8.54%）；句级 RTF 0.155；首字中位 732 ms；峰值 RSS 242 MB | 流式 11.70% / 二次解码 **8.79%**；RTF 0.172；峰值 368 MB | AAC 64 kbps 往返对照臂 11.60%（转码影响在噪声内） |
| vivo 云端参照（录音机「转文本」，n=8） | 12.59%（去括注 8.17%） | — | 样本极小；本机端侧离线转写有白名单，全走云端（D-039） |

- **线程扫描**（30 句，句级 RTF）：vivo 2 线程 **0.090** < 3 线程 0.096 < 1 线程 0.104 < 4 线程（profile 现值）0.151 < 6 线程 0.242；绑大核 4 线程 0.269、绑小核 0.986；宿主 3 线程 0.052 / 2 线程 0.055 < 4 线程 0.074 < 1 线程 0.078。CER 不随线程数变 → `num_threads` 须按设备标定（D-038）。
- **棘轮五轮**（`skills/asr-ops`）：dictation W 500→700→900（30 句 19.21→15.33；100 句 11.31→10.89）；meeting W 800→1000（300 句 12.08→11.79）；热词去混淆（mbs 单独 −0.84/−0.21，加热词反伤）；W 轴已穷尽（W1200 11.87% 且延迟 1373 ms）。
- **测试与门控**：C++ 47 cases · JVM 10 · 网关 unittest 35 · 棘轮 unittest 40 · 隐私闸 8/8（`tools/tests` 49/49）；APK 180.7 MB（dictation）/ 闭包 284.7 MB（+meeting）。

### 3.6 配套件与包体（W3 §5；配套件真机全部未测）

| 件 | 选定 | 备选 / 说明 |
|---|---|---|
| VAD | silero_vad（MIT，0.6 MB） | ten-vad 许可附条件；silero_vad_v5 同为 MIT |
| 降噪（可选） | gtcrn_simple（MIT，0.5 MB） | dpdfnet 系更慢；「挂了可能害 CER」 |
| 标点 | punct-ct-transformer（Apache-2.0，65 MB，离线 0.0002） | 无流式中文标点；online-punct-en 仅英文 |
| 声纹（可选） | campplus_advanced（Apache-2.0，28 MB） | titanet ❌查无；wespeaker 无独立许可声明 |
| 分人（可选） | pyannote-segmentation-3-0（MIT，7 MB）+ 声纹 | reverb-diarization v1/v2 red；DER 未测 |

四场景包体合计：中文优先 ≈172 MB（+分人 179）· 中英均衡 ≈257 MB · 低延迟流式 ≈348 MB（挂标点 ≈413）· 极致轻量 ≈143 MB。**运行内存另算、不可相加。**

### 3.7 许可红线（`SA:research/licenses.tsv`、W3 §6、Rule G）

| 档 | 对象 | 处置 |
|---|---|---|
| **red（不进榜不部署）** | streaming-zipformer-ctc-zh-int8 / -ctc-zh-xlarge-int8 / -zh-xlarge-int8（均 2025-06-30，全链无授权声明；训练数据含 KeSpeech、MagicData）；reverb-diarization-v1/v2（Rev 非生产许可） | 排除 |
| **yellow** | nemo_en_titanet_small（❌查无） | 不作默认 |
| **B1 附条件** | sense-voice-2024 / 2025（HF FunASR Model License v1.1「仅参考学习」 vs ModelScope Apache-2.0 **互斥**）、paraformer-zh-int8-2025、CC-BY-4.0 署名件（canary / parakeet 系）、NVIDIA Open Model License 件（parakeet-unified / nemotron）、OpenMDW（nemotron-3.5）、moonshine-base-zh（年营收 <US$1M 登记可商用）、telespeech、**fish-speech**（Fish Audio Community License v1.0，2026-10-13：商用限年收入 <US$50 万、托管服务另签——2026-12-09 核克隆内 `LICENSE`，`research/08` 的「清单称 Apache-2.0」已过时）；配套件 ten-vad、wespeaker | 出货前法务裁决 |
| **B2 声明瑕疵（⚠️二手 / ⚡推断）** | paraformer-trilingual（原始卡 404）、multi-zh-hans、zipformer-ctc-zh 系、whisper-base/tiny、zh-wenet-aishell2、nemo-fast-conformer 系（同族推断） | 补核一手许可 |
| 设计参照仓带出 | OmniVoice 权重 CC-BY-NC（排除）；Smart Turn v3.2 权重许可 ❌ 未核实；LiveKit `MODEL_LICENSE` 禁「用输出训练其它模型」 | 引入前必查模型卡 |

**判旗规则（Rule G）**：旗由**授权声明**决定——明示非商用或无商用授予 → red；全链无授权声明 → red；有声明（宽松 / 附条件 / 推断）→ ok；❌查无 → yellow；训练数据含非商用集只记备注。**旗 ok ≠ 许可干净。** 另：代码许可 ≠ 权重许可 ≠ 声音许可，三层分记。

## 4. 仓库地图（`REPOS.tsv` 怎么读）

### 4.1 总账

| 口径 | 数 |
|---|---|
| 表的构成（223 行 × 22 列） | **核心 188**（voice-landscape 落地 122 + edge-speech / pipecat-ai / TEN / PaddleSpeech / awesome 清单 / 其它线既有克隆 66）+ **详版增量 35**（并入并行会话 `aiplus/voice-agent-synthesis/repos.tsv`：短剧线语音单元 15 + NVIDIA Audio2Face 系等 6 + OpenAI Realtime 7 + 其它散仓 7）；另有 2 个内部仓行只在私有版，不入公开表 |
| 有 DeepWiki | 核心 **148 仓 / 4,068 内容页**；增量 32 仓 / 780 页；合计 180 仓 / 4,848 页（2026-12-09 10:26 给 60 个「仅克隆」仓补抓后；补抓前核心 88 仓 / 2,635 页。内容页 = 归档目录内 `.md` 数，不含 INDEX / coverage / wiki_full） |
| 有 repo-docs 兜底 | 核心 34 仓（补抓后 +5）；增量 16 仓 |
| 有 understand 图谱 | 14 仓 = 核心 9（sherpa-onnx、livekit/agents、speech-to-speech、openai/whisper、Open-LLM-VTuber、NVIDIA/BigVGAN、NVIDIA/NeMo-Speech.cpp、NVIDIA/NeMo-text-processing、NVIDIA/NeMo-speech-data-processor）+ 增量 5（NVIDIA/diffusion-audio-restoration、mit-han-lab/omniserve、Audio2Face-3D 的 Samples / SDK / Training-Framework） |
| 有 ONBOARDING + explain | 12 仓 = 核心 8（sherpa-onnx、livekit/agents、speech-to-speech、openai/whisper、Open-LLM-VTuber、NVIDIA/BigVGAN、NVIDIA/NeMo-Speech.cpp、NVIDIA/NeMo-text-processing）+ 增量 4 仓 |
| 被语音研究线明确判过级 | 核心 **58 仓**（判级 = 给出进线 / 观察 / 侦听哨 / 出局 / 只读设计等结论；只写「未判级」的备注不计）；增量 8 仓（OpenAI Realtime ×7 出局、OmniVoice 出局） |
| 仅克隆、零知识产物 | 核心 **1 仓**（`Speech-ADD/RDD-ADD-demo`，仓内无任何文档；2026-12-09 补抓前是 66 仓，名单与去向见 §4.4）；增量 0 |
| 调研深度档（详版口径，`vas_depth` 列，223 行全有值） | A 实测 13 · A+B 2 · B 深读 7 · C 清单核验 45 · D 只有镜像 150 · E 仅克隆 6（2026-12-09 补抓后；补抓前 A 14 / D 89 / E 67 / ? 1） |
| 清单判级（`awesome_tier` 列） | 只有 10 行能对上 awesome-ai-voice 一份清单的 A/B/C/D 判级表（A 1 / B 7 / C 1 / D 1；模糊匹配串仓的 3 条已剔除） |

> **三套「研究过没有」的口径不可直接相减，引用时写明用的是哪一种**：① `research_verdict`（明确结论：进线 / 观察 / 侦听哨 / 出局 / 只读设计）核心 58、全表 66；② `knowledge`（有没有知识产物）→ 核心「仅克隆」1（2026-12-09 10:26 补抓前是 66）；③ 详版 `vas_depth`（A–E 深度档）A+B+C = 67、D 150、E 6。补抓后 ② 与 ③ 基本对齐：剩下的 D 档是「只有 DeepWiki 镜像、没做源码级评估」，下一步是按 star / 相关性排 understand，而不是再抓 DeepWiki。并行会话 README 里曾出现的「判级 78」是本表 09:33 订正前的旧数。

> DeepWiki 页数 Top：pipecat-ai/nemotron-january-2026 62 · OpenWhispr/openwhispr 61 · pipecat-ai/gradient-bang 56 · TEN-framework/ten-framework 56 · debpalash/VoiceStudio 56 · NVIDIA-NeMo/Speech 54 · pipecat-ai/pipecat 54 · FullSubNet 54 · ten-vad 54 · HF speech-to-speech 52 · speechbrain 51 · FunASR 48 · Qwen3-ASR 46。

### 4.2 voice-landscape 13 族（族 → 落地仓数 / 其中有知识产物 / 其中被研究线判级）

| 族 | 主题 | 仓 | 有知识 | 有判级 | 备注 |
|---|---|---:|---:|---:|---|
| 01-TTS | 语音合成 | 19 | 19 | 6 | GPT-SoVITS 64k★、ChatTTS、F5-TTS、IndexTTS 2、VoxCPM、MOSS-TTS；Kokoro / Piper 进线候选 |
| 02-ASR | 语音识别 | 19 | 19 | 15 | FunASR / SenseVoice / Fun-ASR（org 已迁 QwenAudio）、whisper、whisper.cpp、faster-whisper、ESPnet、Kaldi、WeNet、NeMo、FireRedASR、VibeASR.cpp |
| 03-speaker | 说话人 | 6 | 6 | 4 | pyannote-audio、3D-Speaker（CAM++）、wespeaker；7 条别名软链 |
| 04-sep-enh-aec | 分离 / 增强 / AEC | 12 | 12 | 1 | ClearerVoice、DTLN、asteroid、voice-isolator、DeepFilterNet；Demucs / Spleeter / UVR5 于 12-09 补 DeepWiki |
| 05-codec | 神经编解码 | 11 | 11 | 1 | EnCodec、DAC、SNAC、Mimi（moshi）、Vocos、HiFi-GAN、BigVGAN |
| 06-vc-svs | 变声 / 歌声 | 15 | 15 | 0 | RVC 39k★、so-vits-svc、OpenVoice、seed-vc、Amphion、DiffSinger、OpenUtau |
| 07-llm-dialog | 语音对话 LLM | 12 | 12 | 6 | Qwen-Omni 系、qwen-audio-agent、MiniCPM-V、GLM-4-Voice、Moshi、SALMONN、Ultravox、Pipecat |
| 08-wake-vad-emo | 唤醒 / VAD / 情绪 | 9 | 9 | 3 | Silero VAD、py-webrtcvad、openWakeWord、emotion2vec、PANNs、AST、CLAP |
| 09-st | 语音翻译 | 1 | 1 | 1 | seamless_communication |
| 10-anti-spoof | 反欺骗 / 水印 | 8 | 7 | 0 | AASIST、RawNet2、AudioSeal、WavMark、speech_df_arena |
| 11-align-tools | 对齐 / 工具链 | 10 | 10 | 1 | WhisperX、MFA、stable-ts、ffsubsync、aeneas、torchaudio、librosa、FFmpeg、sox |
| 12-music | 音乐生成 | 5 | 5 | 0 | audiocraft、YuE、ACE-Step、riffusion-hobby、Amphion（软链） |
| 13-dataset | 数据集 / 基准 | 3 | 3 | 1 | DNS-Challenge（工具仓）；数据集本体不落地 |

> 族内「仓」按族标签计（一仓跨族出现两次就计两次，含跨族软链入口），合计 130 > 122；「有知识」129（补抓前 61）、「有判级」39（按唯一仓是 37）。要唯一仓口径就用 §2.3 / §4.1 的 122 / 37 / 1（「仅克隆」；补抓前 66）。

### 4.3 研究线判级一览（58 仓；括号内 = 仓数，与 TSV `research_verdict` 列逐仓对账一致）

- **主运行时 / 进线（9）**：sherpa-onnx（主运行时 A）· FunASR / Paraformer · SenseVoice（附条件）· whisper（兜底）· wenet · piper · kokoro（候选）· pyannote-audio · silero-vad。
- **观察（8）**：Fun-ASR（Nano）· GPT-SoVITS · F5-TTS · fish-speech（⚠️ 社区许可，商用限收入门槛，见 §3.7）· voice-isolator · seamless_communication · VibeVoice · ultravox（观察名单）。
- **侦听哨（3）**：Qwen3-ASR · Qwen3-Omni · Qwen2.5-Omni。
- **只读设计（4）**：livekit/agents（整仓深读）· pipecat · smart-turn · qwen-audio-agent（是否清单所指未证实）。
- **出局（9）**：CosyVoice · faster-whisper · whisperX · espnet · kaldi · moshi · Kimi-Audio · OpenAI voice-agent-sdk-sample / realtime-voice-component（红线）。
- **只读（1）**：whisper.cpp。
- **模型在池但落选 / 未进榜 / 非商用（4）**：FireRedASR · distil-whisper · NVIDIA-NeMo/Speech · moonshine（中文包非商用）。
- **清单深研（8）**：awesome-ai-voice · awesome-voice-agents · awesome-spoken-dialogue-systems · Awesome-Speech-Language-Model · audio-ai-hub · awesome-audio-plaza · Awesome-Speech-Enhancement · awesome-voice-conversion。
- **运行时 / 框架 / 工具箱（5）**：vosk-api（A 待测）· ten-vad（备选）· ten-turn-detection（判 D）· ten-framework（不引入）· PaddleSpeech（可导出性 ⏳）。
- **唤醒 / VAD 的 B 档（2）**：openWakeWord · py-webrtcvad。
- **声纹来源 / 备选（2）**：3D-Speaker（CAM++）· wespeaker。
- **其它（3）**：Qwen3-ASR-Toolkit（对齐工具包）· open_asr_leaderboard（只借表）· DNS-Challenge（待裁决）。
- **未判级**：edge-speech 组的 15 个整机 / 增强 / 工具仓（openwhispr、willow、rhasspy、OVOS-workshop、mycroft、buzz、Whisper-WebUI、marmalade、SubtitleEdit、libfvad、DeepFilterNet、FullSubNet、DCCRN、rnnoise、noisereduce）只有 DeepWiki，研究线没有给出结论，判级列为空；speechbrain、MiniCPM-V、GLM-4-Voice、Step-Audio、SALMONN 同理。
- **详版增量行的判级（8）**：OpenAI Realtime 七仓 + OmniVoice = 出局。

### 4.4 原「仅克隆」的 66 仓（2026-12-09 10:26 已补知识层：DeepWiki 60 / repo-docs 5 / 无文档 1）

**去向**：60 仓 DeepWiki TRUE_100（1,433 内容页，新组 [讲透Voice-Landscape](../讲透Voice-Landscape/README.md)；其中 8 仓 `dw_fetch_mcp.py` exit 1 系三级页假阴性，`dw_reconcile_dir.py` 终判翻正）· 5 仓 DeepWiki 未收录、走 repo-docs 兜底（AI-S2-Lab/RDD-ADD、bshall/knn-vc、hayeong0/Diff-HierVC、liusongxiang/diffsvc、swagshaw/verispoof）· 1 仓无任何文档（Speech-ADD/RDD-ADD-demo，仍为「仅克隆」）。**原名单（按族）**：06-vc-svs 14（seed-vc、RVC、so-vits-svc、DDSP-SVC、diffsvc、Diff-HierVC、knn-vc、VoiceCraft、Amphion、DiffSinger、OpenUtau、nnsvs、AllVoiceLab-MCP、Applio）· 04 族 9（demucs、spleeter、UVR5、MSST、ClearerVoice-Studio、DTLN、asteroid、voicefixer、resemble-enhance）· 05-codec 9（SoundStream 社区实现、encodec、descript-audio-codec、snac、WavTokenizer、SpeechTokenizer、vocos、hifi-gan、audiolm-pytorch）· 10-anti-spoof 8（verispoof、RDD-ADD、RDD-ADD-demo、aasist、asvspoof-2021、audioseal、wavmark、speech_df_arena）· 11-align-tools 8（MFA、stable-ts、ffsubsync、aeneas、librosa、FFmpeg、sox、Resemblyzer）· 01-TTS 5（MOSS-TTS、Matcha-TTS、StyleTTS2、vits、TTS-WebUI）· 08 族 5（onnx-wakeword、emotion2vec、PANNs、AST、CLAP）· 12-music 3（ACE-Step、audiocraft、riffusion-hobby）· 02-ASR 1（VibeASR.cpp）· 07 族 4（FlashLabs-Chroma、GLM-4-Voice、Step-Audio、SALMONN）。其中 MOSS-TTS、asteroid、GLM-4-Voice、Step-Audio 四仓在 awesome 清单判级表里被核验过（详版深度档 C / D）。

## 5. 知识资产索引（入口表）

| 资产 | 路径 | 规模 · 状态 |
|---|---|---|
| **选型报告** | `/usr-data/data2/aiplus/speech-asr/bench/W3-SELECTION-REPORT.md` | v0.10，303 行，七轮审查定稿；数字源 R5 |
| 证据表 | `…/speech-asr/bench/r5/R5-EVIDENCE.md`（+ `r5_scores.tsv`、`r5_evidence.py build / check`） | 41 行有 L0.5 转写的候选 + 9 个脚注；四预设 + P3b 榜；权重扰动 |
| 基准报告 | `…/speech-asr/bench/{l0,l05,b1,nlp}/`：`L0-RTF-REPORT.md`、`L0-DEVICE-REPORT.md`、`L05-ACCURACY.md`、`B1-LATENCY.md`、`B1-WAITWIN.md`、`XNLP-REPORT.md` | L0 清单 71 包（sweep 75 OK / 2 FAIL）/ L0.5 四集 / B1-A 39 行 / B1B 78 行 / X-NLP 三实验 |
| 研究文档 | `…/speech-asr/research/01…13`（17 份，11,820 行） | 01 存在性核验（96 条）· 02 深核 + 许可 · 03 候选全景 · 04 前沿增量 · 05 公开基线 · 06–09 清单深读 · 10 清单综合 · 11 livekit 深读（3,459 行）· 12 speech-to-speech 深读（1,040 行）· 13 书籍融合（F1–F14） |
| 地图对账 | `…/speech-asr/research/SPEECH-MAP.md`（+ 用户输入、资产盘点、`EXPANSION-CHARTER-20261123.md`） | 六主线「主张 → 实证判定 → 锚」+ R6 八条收口 |
| 许可台账 | `…/speech-asr/research/licenses.tsv` | 78 行；判旗见 W3 §6 |
| 取证件 | `…/speech-asr/research/_raw/`（1,272 项） | curl / API 原始响应、审查回执、验收脚本 |
| 书籍深读 | `…/speech-asr/research/books/deepreads/DR-*.md`（26 卡）+ 提取件 10 份 | 摘要核实账本 278 条（✅211 / ⚠️49 / ❌9 / 查无 9） |
| 清单机械表 | `…/speech-asr/research/awesome/*.tsv` + `tools/parse_awesome.py` | 条目 / 判级 TSV → AUTO 块 |
| 台账 | `…/speech-asr/PROGRESS.md`（1,982 行）· `PRACTICE-RECORD.md` | 断点先读末节 |
| **引擎仓** | `/usr-data/data2/aiplus/realtime-asr-agent/` | `README.md`（路由器）· `PROGRESS.md` · `DECISIONS.md`（D-001…D-039）· `FEATURES.md`（27 行）· `docs/{EVAL,OPS,PROTOCOL,MODELS,DEVICE,ANDROID,MEETING,COMMANDS}.md` · `research/phone-asr-20261204/` |
| **大名单台账** | `/usr-data/data2/aiplus/voice-landscape/`（`README.md` 逐仓总表 · `manifest.tsv` 162×18 · `clone_verify.tsv` 108×13 · `PROGRESS.md`） | 122 仓落地终态 + 清单勘误 + 待裁决四条 |
| 知识组归档 | `~/ai/work4ai/讲透宇宙/05-侦/讲透{EdgeSpeech,pipecat-ai,TEN-framework,PaddleSpeech}/` | DeepWiki 页 + 组 README 状态表；EdgeSpeech/sherpa-onnx 另有 README + ONBOARDING（151 行）+ explain 12 |
| 两仓全链 | `~/ai/work4ai/讲透宇宙/02-透/讲透{livekit-agents,speech-to-speech}/` | DeepWiki 44 / 52 页；图谱 3237n/7202e/20 层/18 步 与 995n/1903e/12 层/14 步；ONBOARDING + explain 12 ×2 |
| 其它语音单元 | `02-透/讲透{OpenAI-Whisper,Open-LLM-VTuber}`、`03-查/讲透audio`、`03-查/讲透NeMo`、`05-侦/讲透AI-10K`（大量语音仓 DeepWiki）、`05-侦/讲透ShortDrama`（TTS 仓） | Whisper 130n/306e + explain 6；VTuber 445n/851e + explain 6 |
| 关联回写 | 内部件（不在公开镜像） | 产品侧 ASR 服务回写的七条事实（见 §2.4） |
| 弹药库 | `~/ai/work4ai/讲透宇宙/05-侦/讲透Awesome-Universe/_kb/digest/{verify-04-gpt-sovits-cpu,verify-08-wav2lip,card-shortdrama}.md` | GPT-SoVITS CPU、Wav2Lip CPU 两条已验证 |
| **本汇总** | `讲透宇宙/05-侦/讲透Voice-Survey/README.md`（work4ai 内；2026-12-09 迁入） | 本文件（结论 / 全景 / 证据 / 仓地图 / 索引 / 坑 / 未决） |
| 操作手册 | 同目录 `PLAYBOOKS.md` | 给智能体：PB-0 问答配方 → PB-1…PB-8（RTF / 真机 / 评分 / 延迟 / 许可 / 入库 / 接手 / 棘轮）；命令逐条对源码核过 |
| 学习路径 | 同目录 `LEARNING-PATH.md` | 给人：5 题定位 → 三条线 → 7 阶段（页锚 + 练习）→ 33 题自测 |
| 机读仓表 | 同目录 `REPOS.tsv`（223 行 × 22 列）；合并前 188 行与公开化前 225 行的两份备份含内部仓行，只留在 aiplus 私有侧 `voice-agent-synthesis/_work/backups/`，不入镜像 | 核心 188 + 详版增量 35；含详版深度档与清单判级列 |
| 路由 skill | `~/.claude/skills/voice-stack/SKILL.md` | 智能体入口：任务路由 + 查询配方 + 口径陷阱；盲测记录在同目录 `_selftest/` |
| 详版分册 | 本组 `detail/`（镜像；活语料根 `/usr-data/data2/aiplus/voice-agent-synthesis/`：README + 01 知识 / 02 选型 / 03 仓库地图 / 04 引擎 / 05 坑 38 条 / 06 未决 + `repos.tsv` 223 行） | 同题并行会话产物：机制级详解；2026-12-09 经用户裁决并入本组（`detail/`，幂等 rsync） |

## 6. 勘误与陷阱精选（跨线通用）

**口径类**

1. 引用 L0.5 中文数字一律用**去括注口径**（FLEURS zh 46 句参考带英文括注，默认口径漏算 ~2.5 分）；`[SPK]/[FIL]` 标签先剥再算。
2. 跨源读数必须带口径标签（default / noparen / nfkc_only / keep_punct / lower_en + 数据集名）；英文名次的杀手是 NFKC 折叠（ρ 0.51 / 0.78）。
3. whisper 系中文 CER 含**繁简口径误差**（whisper-small 19.41% → 9.53% after t2s；L05 / W3 未按 t2s 刷新，待裁决）。
4. RTF = 推理耗时 ÷ 音频时长（本项目法定）；HF speech-to-speech 仓方向相反且是均值之比——引其速度数先取倒数。
5. `e2e_latency`（livekit，含 LLM / TTS / 起播）≠ `e2e_final_ms`（B1）——同名异义；禁「人人通话延迟」裸数。
6. 提交延迟 = **max(等待窗, 静音窗 + 识别耗时)**，不是相加；等待窗从回溯后的停嘴时刻起算（三方曾同错）。
7. B 臂 eou 有 100 ms 块量化抽签，同格 100 ms 级差异不是候选差异。
8. **切段口径 ≠ 整句口径**（meeting 流式 12.08% vs 单 final 子集 10.81%）；报 CER 同时报空输出条数。
9. 句级 RTF 读 `session_end.rtf_overall`；`metric.audio_ms` 是段内时长（差 1.3×）。
10. int8 的收益只写「体积」不写「速度」（L0.5 无 fp32 对照）。
11. 组 README 的路径 / 计数会脱钩：`讲透TEN-framework`、`讲透PaddleSpeech` 写的克隆根（`…/repos/TEN-framework/`、`…/repos/PaddlePaddle/`）实为小写 `…/repos/ten-framework/`、`…/repos/paddle/`（本轮核对）。

**运行时类**

12. sherpa-onnx C++ 层初始化失败直接 **abort 进程（rc=255）**，Python try/except 接不住 → 先判文件结构再选工厂。
13. NeMo 导出的 transducer / TDT 包必须 `model_type='nemo_transducer'`（`vocab_size` 写在 encoder 元数据）。
14. LLM 型 ASR 有 `max_total_len` 上限（57 秒直接吐空，峰值 4 GB）→ 长音频必须 VAD 分段。
15. CLI 只认 `--x=y`；设备 mksh 整数是 32 位（纳秒相减溢出）。
16. VAD：`pop()` 返回 None，先读 `vad.front`；`SileroVadModelConfig` 没有 threads / provider；**「X 不可设」要写清绑定面**——滞回下限在 Python 绑定 / C API 无，C++ 可执行有 `--silero-vad-neg-threshold`。
17. sherpa-onnx 2.0.3 **没有流式 TTS**（只有离线 + 回调式增量出音）；设备二进制 18 个 / 包 22 个（差的 4 个含 `sherpa-onnx-offline-tts`）。
18. 线程数 ≤ 核数 − 1；默认 4 线程在 vivo 与宿主上都不是最优（D-038）。
19. `vits-zh-aishell3` int8 原生 8 kHz（不是 22050）；int8 bilingual 流式模型英文不出文本或首 token ≈ 3 s（模型限制，E-15）。
20. `run_device.py --extra "--no-post"` 会被 argparse 当选项拒收，须写 `--extra=--no-post`。

**许可类**

21. Rule G：旗由授权声明决定；旗 ok ≠ 干净（A / B1 / B2 三档）；训练数据含非商用集只记备注。
22. 代码许可 ≠ 权重许可 ≠ 声音许可；Silero 徽章残留 CC BY-NC 是假的（LICENSE = MIT）；**Moshi 是双许可**（仓内 `LICENSE-MIT` + `LICENSE-APACHE`：Python / Web 部分 MIT、Rust 后端 Apache-2.0，权重 CC-BY 4.0——旧台账写「MIT」或「Apache-2.0」各说对一半，本轮核清）。
23. 热词必须走 `modified_beam_search`，实测「增益」其实是 mbs 解码效应（加热词反伤）→ 默认永久关闭。

**清单类**

24. 清单是**条目发现器，不是事实源**：四份清单约 180 条出入、零选型改变；四类表述陷阱——「榜首 / SOTA 互斥」「可上设备 ≠ 有中文」「用 Whisper ≠ 本地 Whisper」「官方自测 ≠ 复测」。
25. 第三方 AI 给的仓名会错：大名单改名 12 / 404 / 查无 10；slug 一律取 git remote / API / 索引头原文，不从台账行手抄。

**操作类**

26. vivo 替身机：系统 adb 跑 `install` 会崩 adb server → 用 SDK platform-tools（两版互杀，同一时段只用一版）；锁屏下安装被拒；**每次 tap 与前台校验写在同一条命令里**（用户中途切微信，一记 tap 落进过网页）；录音机「转文字」只能 UI 驱动，本机全走云端。
27. `/usr-data/data2` noexec → `build` 软链到 `~/.cache`；hf-mirror 对 Python UA 返 403 → 下载脚本 UA 写 `curl/8.6.0`。
28. Bash cwd 每条命令后重置 → 重定向 / 后台派发一律绝对路径；`pkill -f` 自匹配；派发任务书先落盘再派。

**盲测补录（2026-12-09，三轮盲测的子代理挑出：基线 → 29–32，带 skill 复测 → 33–34，缺口测试 → 35–37；记录见 `_selftest/TEST-LOG.md`）**

29. 「包体」列是发布包**下载体积**：bilingual-mobile 347 MB 里装着 fp32（253 MB）+ int8（105 MB）两套 encoder，引擎只部署 int8 三件 = 122.4 MB。
30. 「L0 清单 71 包」实为 71 行 = ASR 50 + 配套件 17 + 测试音频 4。
31. X-NLP-2 判负的是**句级候选重排**；解码级 n-best / lattice 重打标本机未测（X-NLP-5 候选待裁决），不能据此说「重打分都不行」。
32. 同一事实在不同表里口径不同（明确判级 58 / 深度档 A+B+C 67 / 旧数 78）——先问「哪张表、什么口径」。
33. 没有 skill 时，新 agent 答完 6 道常规题花了 25 次工具调用、读了 4 份大文件全文；带路由 skill `voice-stack` 复测降到 15 次（记录在 `_selftest/TEST-LOG.md`）。
34. **fish-speech 不是 Apache-2.0**：克隆内 `LICENSE` = Fish Audio Community License v1.0（2026-10-13），商用限年收入 <US$50 万、托管服务另签。`REPOS.tsv` 的 `license` 列是 GitHub API 口径，`NOASSERTION` ≠ 无许可——商用判断必须读仓内 `LICENSE`（带 skill 的复测子代理发现）。
35. 引擎线的入口文件对「接手时第四个读什么」说法不一：该线会话写的记忆卡 = 第四个读 `docs/DEVICE.md`，`AGENTS.md` = 最新 `docs/sdd/*/README.md`，`PROGRESS.md` 文首只列前三个；且 `AGENTS.md` 的决策号写到 D-033（实际到 D-039）——按任务选读、决策以 `DECISIONS.md` 为准（源线文档债，待该线修）。
36. 引擎的 `tools/registry.py check-licenses` 只查 registry 里登记的模型；清单外新包的许可结论要落在 `speech-asr/research/licenses.tsv`。
37. B1 的 `e2e_final_ms` 从音频帧进入（起说）起算，不是从停嘴；停嘴锚的量只有 B1B 的 `eou_<语种>_ms`。

## 7. 未决项与下一步

**待用户裁决（未回复 = 默认不动）**

| 项 | 内容 | 默认 |
|---|---|---|
| D-022 | spec §12 CER 门（流式 ≤ 11.46%）在 meeting 切段口径下 11.79%，差 +0.33 | 控制器建议 (a) 接受偏差、门改述为「切段口径 ≤ 12.0%」 |
| D-038 | `num_threads` 按设备标定（2–3 线程优于默认 4） | 未改 profile |
| sense-voice-2024 许可 | HF 与 ModelScope 口径互斥 | 不作默认，出货前须法务 |
| multi-zh-hans / zh-wenet-aishell2 | 是否按保守口径收紧（训练配方含非商用集） | ok 旗（两种口径下 P3 #1 不变） |
| voice-landscape 四条 | DNS-Challenge 是否移除 / 查无 10 项再查 HF 模型卡 / google-research sparse 克隆 / 22 个「计划浅档实为全量」是否回退 | 均不动 |
| B1-B / B1-C / B1-D | 降噪质量 / SNR 七档 / 分人 DER | 未做 |
| t2s 口径 | L05 / W3 的 whisper 系中文行是否按繁转简刷新 | 未刷新 |
| X-NLP-4 / X-NLP-5 / F14 | 同音候选窗口重排 / 神经小 LM n-best 重打分 / 槽位-意图最小路径 | 未立项 |
| 书线尾款 | ch.10 / ch.12（Yu-Deng）是否补卡；Quatieri 热点章 OCR；`awesome-local-voice-ai`、VoiceShare 是否深读 | 未做 |
| livekit 全量档 DOCS | ONBOARDING 随 20 层改写、增量 explain；speech-to-speech 是否升档 | 未做 |
| 详版分册怎么收口 | `aiplus/voice-agent-synthesis/`（同题并行会话产物）：与本单元并存 / 作为分册挂入本单元 / 合并 | 其 README §5 建议并存互链；本单元已互链并并入其仓库表，是否随迁待裁决 |

**等设备 / 等手机**

- 目标机 pd2508 回线 → device day（`realtime-asr-agent/AGENTS.md` 顺序）：探针 → `verify.py --stage S0/S1` 翻 3 行 → 推模型 → `tools/e2e_m1/m2/m3.sh` 七臂 → 回填 `docs/DEVICE.md`；D-019 真机 RTF；配套件真机测试。
- vivo 回手 → 阶段 2 录音机对比扩到 100 句（`tools/vivo_recorder_asr.py prepare/run` → `bench/cer_vivo.py`）→ `cleanup` + 还原手机（媒体音量 3、`stay_on_while_plugged_in 0`）。

**技术上可续做（按性价比排序）**

1. ~~66 仓仅克隆 → DeepWiki 批抓~~ **✅ 2026-12-09 10:26 已做**（DeepWiki 60 / repo-docs 5 / 无文档 1 → [`../讲透Voice-Landscape/`](../讲透Voice-Landscape/README.md)）；下一步 = 按 star / 相关性排 understand。
2. edge-speech 组其余仓 understand（建议序：vosk-api > whisper.cpp > silero-vad / DeepFilterNet）。
3. realtime：C1–C5 代码加固；英语流式模型选型（D-021）；端点等待窗真机读数。
4. speech-asr：R5 §6「1220/无」措辞、W3 L142 三档标注、锚核对器通用化进 `pipeline-bin/understand/`（写码卡，派 glm-5.3）。
5. ✅ 2026-12-09 已迁入 work4ai `讲透宇宙/05-侦/讲透Voice-Survey/` 并登记五处索引；kglab 图侧已入库，commit / push 已按用户令执行（推送前做了 `/data/usershare→~/` 批量替换；记录见 `PROGRESS.md` 文末「收口结果」）；余 kglab 向量侧（须用户批准）。

## 8. 本汇总的口径与局限

- **只转述、未重跑**：所有基准数字来自上列终局件；回源抽验记录见 `PROGRESS.md`。
- **`REPOS.tsv` 口径**：223 行 = 核心 188（slug 取 `git remote` / 清单 manifest 原文）+ 详版增量 35（slug 取详版表，能从本地路径恢复大小写的已恢复）；表尾 5 列（`vas_depth` / `vas_family` / `awesome_lists` / `awesome_tier` / `awesome_note`）来自详版分册；`deepwiki_pages` = 归档目录内内容页 `.md` 数（比 2026-11-23 资产盘点「含 INDEX 等」的口径少约 4；一仓有多个镜像单元时取最大页数、单元全列在 `deepwiki_unit`，如 fish-speech 的 25 / 26 页）；知识产物匹配按「INDEX 头部 slug → 单元全名 → 裸名 → 改名后缀」逐级，裸名歧义在 `deepwiki_unit` 列带 `[头部=…]` 标记；★ / 许可 / 推送日期只有 voice-landscape 122 仓有（2026-11-27 实查值）。
- **已知残留**：增量 35 行与 `awesome_tier`（只 10 行能对上 awesome-ai-voice 判级表）由同配方补算、未逐行人工核；Kimi-Audio、VibeVoice 两仓有判级但本地未克隆；`debpalash/VoiceStudio` 等少数仓的 DeepWiki 来自别的线（CrossBorder / ShortDrama），语音线未读；清单靠关键词 + 各线落地表拼成，**不保证穷尽**（agent-repos 等线的语音仓以 `multimodal` 类散落）。
- **不在范围**：语音线的实时运行维护、模型文件本体（在 `~/ai/models/speech-asr-l0/`，71 包约 25 GB 解压后）。

## 9. 详版分册 · 概念卡 · 智能体导航（2026-12-09 并入；pts/4 会话维护）

**怎么用（两种读者，两条路）**

| 读者 | 入口 | 走法 |
|---|---|---|
| 人（提升个人能力） | `LEARNING-PATH.md`（路径）+ `detail/CONCEPT-CARDS.md`（动手） | 先做路径 §0 五题定位 → 按阶段读详版分册 → 每到一个概念做对应的卡与实验（`detail/demos/`，`python3 <脚本>.py`）→ 回路径的自测题 |
| 智能体 | 本文件「任务路由」表 → `_kb/INDEX.tsv` | ① `grep -i <关键词> _kb/INDEX.tsv` 命中标题或 topics 列，取 id 与源件路径；② 读 `_kb/digest/<id>.md`（每份 800–6000 B，关键结论带源件行锚）；③ 按「去哪查」的行区间读源件。动手命令以 `PLAYBOOKS.md` 为准。 |

**目录**

```
讲透Voice-Survey/
  README.md  PLAYBOOKS.md  LEARNING-PATH.md  REPOS.tsv  PROGRESS.md     总汇（语音线入口）
  _kb/        units.tsv · SECTIONS.tsv · INDEX.tsv · digest/<id>.md · DISPATCH-digest.md · _ACCEPT.md
  _selftest/  skill 盲测记录（TEST-CARD / TEST-LOG）；REPOS.tsv 的历史备份含内部仓行，已移到 aiplus 私有侧
  detail/     详版分册镜像（源 = /usr-data/data2/aiplus/voice-agent-synthesis/）
    README.md  01-knowledge.md  02-selection.md  03-repos.md  04-engine.md  05-pitfalls.md  06-open.md
    CONCEPT-CARDS.md  repos.tsv（223 行公开版）  PROGRESS.md  demos/（4 个教学脚本 + expected/）  _tools/（66 仓批抓 worker / driver）
../讲透Voice-Landscape/   原「仅克隆」66 仓的知识层（DeepWiki 60 / repo-docs 5 / 无文档 1）
```

**同步（幂等；源目录更新后重跑）**

```bash
S=/usr-data/data2/aiplus/voice-agent-synthesis; U=~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey
rsync -a --delete --prune-empty-dirs --exclude='/_private/' --exclude='/_work/' --exclude='/_tasks/' --exclude='/.claude/' --exclude='__pycache__/' "$S/" "$U/detail/" && grep -rl '/data/usershar[e]/' "$U" | xargs -d '\n' -r sed -i 's#/data/usershar[e]/#~/#g'   # ② 同步后紧跟路径替换（公开仓红线；rsync 会带回绝对路径）
PY=/home/lwz/miniforge3/bin/python; T=/usr-data/data2/aiplus/tools/kb_tool.py      # 源件或 digest 改动后重跑；check 末行须 PASS
$PY $T sections --root "$U" --units "$U/_kb/units.tsv" --out "$U/_kb/SECTIONS.tsv"
$PY $T index    --root "$U" --units "$U/_kb/units.tsv" --out "$U/_kb/INDEX.tsv"
$PY $T check    --root "$U" --units "$U/_kb/units.tsv"
```

`REPOS.tsv` 的合并表只在本组：详版 `detail/repos.tsv` 变化后，按 `PROGRESS.md`「REPOS.tsv 配方」把表尾 5 列（`vas_depth` 等）重算进合并表。

**不入镜像与脱敏**

- 不入：`detail/_private/`（内部项目与厂商组件的原始细节）、`detail/_work/`（批抓日志与状态）、`detail/_tasks/`（任务书）。
- 脱敏口径（用户 2026-12-09 裁决：去标识留机制）：内网地址、设备序列号、内部仓路径与提交号不入；厂商 App 的包名 / 类名 / 库名 / 端点改泛称（`detail/01-knowledge.md` §5），机制结论保留；产品侧内部项目只写「产品侧 ASR 服务」（本文 §2.4）；`REPOS.tsv` 不含内部仓行（公开前 225 → 223 行；备份只在私有侧）。

**口径提醒**

- 详版分册里的路径前缀 `SA:` = `/usr-data/data2/aiplus/speech-asr`，`RA:` = `/usr-data/data2/aiplus/realtime-asr-agent`；分册之间的「§」指各自文件内的节号。
- 详版与总汇的数字同源（都转述自各线终局件）；两边统计口径不同的地方（判级口径、知识层页数口径）见本文 §4.1 的对照与 `detail/README.md` §5。
- `detail/demos/` 的输出是合成示例；概念卡里的实测数字带分册出处。

