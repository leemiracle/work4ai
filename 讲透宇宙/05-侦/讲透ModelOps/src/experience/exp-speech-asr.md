---
line: speech-asr
line_root: /usr-data/data2/aiplus/speech-asr
status: 进行中
updated: 2026-12-09
sources: [bench/W3-SELECTION-REPORT.md, PROGRESS.md, PRACTICE-RECORD.md, VS README]
---
# 经验卡 · 飞腾 CPU-only 端侧语音栈选型：真机横评＋权重扰动＋许可判旗（speech-asr，进行中）

> 读法：结论后挂线内锚〔文件:L行〕（相对 line_root）；仓外汇总 Voice-Survey README 的锚用绝对路径；数字照台账原文。glm-5.3 工人提炼，主会话逐锚回源抽验。

## 1. 目标与约束

- 目标＝在目标机（飞腾 8 核 Android 桌面形态、CPU-only、无 Python）对 ASR／分人／降噪／端点候选做真机横评，产出选型报告 W3〔bench/W3-SELECTION-REPORT.md:L3〕；输入材料「不一定对」→先核验再上机（11-23 用户令起点）〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L67〕。
- 设备事实：飞腾 FTG340，8 核（cpu3/cpu7 大核 2.9GHz＋6 小核 1.9GHz）、无 NPU/OpenCL〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L112-113〕。
- 铁律：选型数字唯一引用源＝`bench/r5/R5-EVIDENCE.md`（`r5_evidence.py check` ①–⑥ PASS）〔bench/W3-SELECTION-REPORT.md:L4〕。
- W3 v0.10 已定稿（11-29 12:49:29，303 行，md5 `8fdd648e…`，「不再起审查轮」）〔PROGRESS.md:L1481〕。

## 2. 模型与引擎（用了什么、为什么）

- 运行时＝sherpa-onnx 2.0.3（C++/JNI）：离线识别工厂 20／流式 6、离线 TTS 工厂 7、VAD Silero/Ten〔bench/W3-SELECTION-REPORT.md:L3, ~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L115〕；真机 harness＝termux 包 18 个 bionic CLI 直跑〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L116〕。
- 四场景主选（W3 §0）：P1 中文优先＝paraformer-zh-small-2024-03-09（默认）与 paraformer-trilingual-zh-cantonese-en（精度上限）实质并列——0.781 对 0.784、扰动居首 0.43/0.45 对 0.39/0.35 硬币级，分水岭是包体 78 对 1060MB（13.6×）〔bench/W3-SELECTION-REPORT.md:L9, L36-37〕；P2 中英均衡＝sense-voice-zh-en-ja-ko-yue-int8-2024-07-17（#1 0.778、领先 0.052、扰动 0.88/0.64 属稳档，许可附条件）〔bench/W3-SELECTION-REPORT.md:L10, L39〕；P3 流式＝streaming-zipformer-bilingual-zh-en-2023-02-20-mobile 按「中文流式」用（中文 CER 6.66/3.96、真机 RTF 0.171、峰值 226MB、包 347MB）〔bench/W3-SELECTION-REPORT.md:L11, L60〕；P4 轻量＝zh-small（0.759、78MB、0.017、231MB）〔bench/W3-SELECTION-REPORT.md:L12〕。
- 配套件全宽松许可：silero_vad（MIT，0.0063）／gtcrn_simple（MIT，0.0979）／punct-ct-transformer（Apache-2.0，0.0002）／campplus_advanced（Apache-2.0，0.0137）〔bench/W3-SELECTION-REPORT.md:L15〕。
- LLM 型 ASR 判级：Qwen3-ASR-0.6B 真机 RTF 0.349、峰值 1853MB——不进本线选型〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L45〕。

## 3. 关键决策

1. 权重敏感性方法论：每个非零权重乘 exp(σ·N(0,1)) 再归一、σ=0.3/0.6 各 1000 次、只动权重不动成员；#1 保持率 P2 0.88/0.64、P3b 0.92/0.74 属稳档，P1/P4 硬币级→按依据（包体/精度/许可）定、不按名次定〔bench/W3-SELECTION-REPORT.md:L9, L14〕。
2. 许可 Rule G 判旗（11-26 钉版）：许可明示非商用或不含商用授予→red；red 5＝streaming-zipformer 三包（2025-06-30，全链无授权声明）＋reverb-diarization-v1/v2、yellow 1＝titanet（❌查无）〔bench/W3-SELECTION-REPORT.md:L13, L125-127〕。
3. 「旗 ok ≠ 许可干净」：ok 里按出货风险分 A（宽松+一手核实 25 包）／B1 附条件／B2 声明瑕疵三档，依据 `research/licenses.tsv`〔bench/W3-SELECTION-REPORT.md:L128-131〕。
4. sense-voice-2024 许可两官方口径互斥（HF=FunASR License v1.1 限学习用途，ModelScope 同名卡=Apache-2.0）→ 出货前须法务、不作默认〔bench/W3-SELECTION-REPORT.md:L10, L130〕。
5. 端点模型（语义 EOU／turn-detector）不立项（v0.9）：许可＋体积＋运行时三否决，端点改走应用层 VAD 静音窗＋独立等待窗〔bench/W3-SELECTION-REPORT.md:L15〕。
6. 流式推荐不看 P3 名次（P3 中英各计 0.30 下 #1 0.644 对 x-asr-480ms #3 0.587）而看中文长句 CER／真机 RTF／峰值；包名里的 en 不可信（英文 FLEURS WER 73.80 对 LibriSpeech 10.26）〔bench/W3-SELECTION-REPORT.md:L11〕。
7. RTF 口径＝推理耗时/音频时长（本项目法定）；livekit 指标换算见 research/11 §4.4〔bench/W3-SELECTION-REPORT.md:L138〕。

## 4. 结果与证据

- 首字延迟（B1-A，宿主机 1× 实时节流口径）：中文 8 包首字 736–1236ms（7 包 ≤873、例外 x-asr-480ms 1236）、末字 1423–1555ms（`r5_evidence.py` 读 `b1_latency.tsv` 生成、check ⑥ 核对）〔bench/W3-SELECTION-REPORT.md:L69, L147〕。
- 宿主 RTF 梯队（中文 6 秒句）：paraformer-zh-small 0.013 < … < qwen3-asr-0.6B 0.21 < whisper-medium-aishell 0.85；sweep 终态 75 OK/2 FAIL〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L135〕。
- understand 三仓：sherpa-onnx 6293 节点/12725 边/16 层/16 步 validator 0/0（文档 72,699 字）〔PROGRESS.md:L1514〕；最省档 livekit-agents 2522/5548＋speech-to-speech 995/1903〔PROGRESS.md:L1714〕；livekit 全量档 3237/7202/20 层/18 步、守恒账闭合 md5 `893f2abbca29`〔PROGRESS.md:L1956, L1980〕。
- 文档层验收：25 篇全量逐锚回源修点（lk＝ONBOARDING 6＋explain 04（3）/08/11/12（3）；s2s＝ONBOARDING 9＋explain 06/07/08/12 各 1），实质事实错 3 处〔PRACTICE-RECORD.md:L78, L80〕；「机器闸＋全量回源」两道关都要，三处实质错都落在「界内」锚上——抽验方案不采纳〔PRACTICE-RECORD.md:L92〕。

## 5. 坑与教训

- 端点等待窗读数：eou＝W 或 W+100ms 是 100ms 块量化的结果，同格 100ms 级差异是量化噪声不是候选差异（302 是三跑 300/302/400 的中位数）〔bench/W3-SELECTION-REPORT.md:L71〕。
- 包体口径：表列「包体」＝发布包下载体积；bilingual-mobile 347MB 装 fp32＋int8 两套 encoder，引擎实部署 int8 三件＝122.4MB——引「装机体积」用后者〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L131〕。
- VAD 收段口径（v0.10 更正）：Silero VAD 自带滞回（出阈值 max(threshold−0.15, 0.01)）——真实「段到手」≠停嘴判定窗算术值〔bench/W3-SELECTION-REPORT.md:L142〕。
- 工人 resume 续做会回头压缩已验收篇→md5 变、须重验（07/08/11 实证）；s2s README 首稿三数全错＝「README 数字凭印象写」是系统问题〔PRACTICE-RECORD.md:L38, L81〕；指标同名异义（livekit vs 本报告）不可互引〔bench/W3-SELECTION-REPORT.md:L138〕。
- 任务书线索凭印象写有误（UA-LT 卡分层线索 12 个路径不存在）→ 写卡前先用 ls/wc 点一遍路径〔PROGRESS.md:L1456〕。
- 台账声称已改、盘上未落盘（12-01 14:2x 声称已改 ONBOARDING §3，盘上实为 11-30 版）→ 收官以盘上 md5 为准、当日 18:5x 补做〔PROGRESS.md:L1963〕。

## 6. 可复用资产

- `bench/r5/R5-EVIDENCE.md`＋`r5_evidence.py`：数字唯一引用源＋check ①–⑥ 可重算〔bench/W3-SELECTION-REPORT.md:L4〕。
- `research/licenses.tsv`＋Rule G 判旗规则全文（audit v2 §5.1）〔bench/W3-SELECTION-REPORT.md:L125, L128〕。
- `bench/b1/`：B1-LATENCY.md（分臂延迟表）＋B1-WAITWIN.md（独立等待窗臂）〔bench/W3-SELECTION-REPORT.md:L69, L71〕。
- research/11（livekit 深读 v1.3，3,459 行）＝口径依据〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L70〕。
- 验收脚本 `research/_raw/accept-scripts-20261130/`（anchor_dump.py／explain_gate.py）＋六步模式「工人写→机器闸→整行 dump→逐条回源→修点→记 md5」〔PRACTICE-RECORD.md:L96, L99〕。

## 7. 未决与边界

- 配套件真机与质量数据未做（B1-B 降噪／B1-C SNR 七档／B1-D 分人 DER）；真机首字延迟未测（B1-A 仅宿主机 1× 实时节流）〔bench/W3-SELECTION-REPORT.md:L16, ~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L341〕。
- 设备 RAM/存储预算 B0 未定→P1「存储保守」只是缺省假设；9 个候选无 L0.5 转写〔bench/W3-SELECTION-REPORT.md:L16〕。
- sense-voice-2024 许可待法务；multi-zh-hans／zh-wenet-aishell2 保守口径待裁决（ok 旗、两种口径下 P3 #1 不变）〔bench/W3-SELECTION-REPORT.md:L10, ~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L338-339〕。
- bilingual-mobile 英文两集口径矛盾待复测〔bench/W3-SELECTION-REPORT.md:L11, L16〕。
- livekit 全量档 DOCS（ONBOARDING 随 20 层改写、增量 explain）与 s2s 是否升档待裁决〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L345〕；PROGRESS 末节「派 explain 两卡」未记收工〔PROGRESS.md:L1980〕。
- 口径演进（非矛盾）：11-25 SPEECH-MAP 曾判「流式出局」，B1-A 实测后 W3 仍立流式榜——采信 W3 v0.10〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L71〕。
- num_threads 须按设备标定（D-038：2–3 线程优于默认 4）〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L156, L337〕。
