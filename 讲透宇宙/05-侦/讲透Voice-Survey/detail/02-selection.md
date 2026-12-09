# 02 · 选型分册：端侧语音栈的定稿结论（W3 v0.10）

> **唯一数字源** = `speech-asr/bench/r5/R5-EVIDENCE.md`（由 `r5_evidence.py build|check` 生成；改数字一律改 `bench/r5/` 重跑 build，不手改 W3）。本分册只是 W3 v0.10（2026-11-29 定稿，303 行，md5 `8fdd648e…`，「不再改」）的**带读法的摘录**，不新增任何数字。
> **设备**：飞腾 8 核 Android（Kylin 桌面形态，CPU-only，无 Python 运行时）；**运行时**：sherpa-onnx（C++ / JNI）。真机口径 = threads 4 / cpuset all / 6 秒短句 / 2 次取最快。
> 确定性：表中数字均 ✅ 自测；标 ⚠️ 的是二手声明，标 ⚡ 的是推断。

## 1. 四场景选型表

权重预设即场景（总分 = 加权百分位名次，只在同一预设、同组成员之间可比）：

| 场景 | 预设 | acc_zh | acc_en | speed | mem | size |
|---|---|---:|---:|---:|---:|---:|
| P1 中文优先（普通话办事助手） | 离线 | 0.50 | 0.10 | 0.20 | 0.10 | 0.10 |
| P2 中英均衡（混合语输入） | 离线 | 0.30 | 0.30 | 0.15 | 0.15 | 0.10 |
| P3 低延迟流式 / P3b 纯中文流式 | 流式 | 0.30 / 0.60 | 0.30 / 0 | 0.30 | 0.10 | 0 |
| P4 极致轻量（低端机型 / 多包共存） | 离线 | 0.25 | 0.25 | 0.15 | 0.20 | 0.15 |

### 1.1 P1 中文优先（离线）

| 角色 | ASR 包 | CER zh（FLEURS / md68） | 真机 zh6 RTF | 峰值 MB | 包体 MB | P1 名次 / 总分 | 许可档 |
|---|---|---|---:|---:|---:|---|---|
| 默认（存储保守） | **paraformer-zh-small-2024-03-09** | 6.50 / 5.74 | **0.017** | **231** | **78** | #2 / 0.781 | A（声明一手；权重经转载） |
| 精度上限 | paraformer-trilingual-zh-cantonese-en | **2.87 / 3.13** | 0.043 | 393 | 1060 | #1 / 0.784 | B2（⚠️ 二手） |
| 许可无争议的精度备选 | paraformer-zh-2023-09-14 | 3.41 / 3.34 | 0.052 | 430 | 234 | #4 / 0.766 | A |
| 要英文兜底时 | sense-voice-…-int8-2024-07-17 | 3.73 / 3.96 | 0.053 | 498 | 163 | #3 / 0.779 | B1（附条件，待法务） |

**怎么选**：zh-small 与 trilingual 实质并列（0.003 差在名次上无意义，权重扰动下居首比例 0.43 / 0.45 对 0.39 / 0.35 = 硬币级）。要精度且存储 / 许可补核过关 → trilingual（CER 约为 zh-small 一半）；要小而快 → zh-small。**默认 zh-small 是存储策略上的保守默认，不是硬件事实**；若设备存储预算 ≥ 约 1.1 GB 且 trilingual 许可补核通过，默认改为 trilingual。

### 1.2 P2 中英均衡（离线）

| # | ASR 包 | CER zh / WER en | 真机 RTF zh / en | 峰值 MB | 包体 MB | P2 总分 | 许可档 |
|---|---|---|---:|---:|---:|---:|---|
| 1 | **sense-voice-2024-07-17** | 3.73 / 7.54 | 0.053 / 0.049 | 498 | 163 | 0.778 | B1（附条件，待法务） |
| 2 | paraformer-zh-small | 6.50 / 27.77 | 0.017 / 未测 | 231 | 78 | 0.727 | A（权重经转载） |
| 3 | paraformer-trilingual | 2.87 / 19.62 | 0.043 / 0.041 | 393 | 1060 | 0.691 | B2 |
| 4 | paraformer-zh-2023 | 3.41 / 21.49 | 0.052 / 未测 | 430 | 234 | 0.684 | A |
| 5 | sense-voice-funasr-nano-2025-12-17 | 5.21 / 13.64 | 0.050 / 0.050 | 686 | 188 | 0.669 | A |

离线候选里 FLEURS「英文 WER < 10 且中文 CER < 10」的只有 sense-voice-2024（3.73 / 7.54）。许可无争议的备选：zh-small（#2，英文偏弱）、paraformer-zh-2023（#4）、sv-funasr-nano（#5）。

### 1.3 P3 低延迟流式

| # | ASR 包 | 中文 CER（FLEURS / md68） | 英文 WER（FLEURS / LibriSpeech） | 真机 RTF zh | 峰值 MB | 包体 MB | P3 / P3b 总分 | 许可档 |
|---|---|---|---:|---:|---:|---:|---|---|
| 1 | **streaming-zipformer-bilingual-zh-en-2023-02-20-mobile** | 6.66 / 3.96 | 73.80 / 10.26 | 0.171 | 226 | 347 | 0.644 / 0.7415 | A |
| 2 | streaming-paraformer-bilingual-zh-en | 6.66 / 15.43 | 34.00 / 28.45 | 0.153 | 336 | 1047 | 0.589 / 0.6321 | A |
| 3 | x-asr-480ms-streaming-zipformer-transducer-zh-en-int8-2026-06-05 | 5.05 / 24.09 | 9.55 / 9.96 | 0.230 | 307 | 134 | 0.587 / 0.5455 | A |
| 4 | streaming-zipformer-zh-14M-2023-02-23-mobile | 13.13 / 21.79 | 99.91 / 100.00 | 0.076 | 123 | 54 | 0.574 / 0.6550 | A |

- **包体列 = 发布包下载体积**：bilingual-mobile 的 347 MB 里含 fp32 encoder（253 MB）与 int8 encoder（105 MB）两套，引擎只部署 int8 三件 = 122.4 MB（encoder int8 105.3 + decoder 13.9 + joiner int8 3.2；`realtime-asr-agent/docs/MODELS.md`）。
- **#1 按「中文流式」用**：包名里的 en 不可信——英文 FLEURS 73.80 与 LibriSpeech 10.26 两集口径矛盾，按最坏集计 = 不可用。**推荐依据是中文长句 CER、真机 RTF 与峰值，不是 P3 名次**（P3 名次对英文分项敏感：把 #1 的英文按不可用计 0，它落到第 6）。
- **中英双可用的流式包只有 x-asr-480ms**（两集英文 < 10），代价是长句 md68 CER 24.09——口语短句可用，朗读 / 长句慎用。
- **英文专项流式兜底**：nemotron-speech-streaming（13.34 / 8.19，NVIDIA Open Model License）、nemotron-3.5（14.34 / 5.47，OpenMDW）、nemo-streaming-fast-conformer（29.42 / 8.68，cc-by-4.0 ⚡ 同族推断）。
- **除名（许可 red，不进榜不部署）**：streaming-zipformer-ctc-zh-int8 / -ctc-zh-xlarge-int8 / -zh-xlarge-int8（均 2025-06-30）。

### 1.4 P4 极致轻量（离线）

| # | ASR 包 | 包体 MB | 峰值 MB | 真机 RTF zh | CER zh / WER en | P4 总分 |
|---|---|---:|---:|---:|---|---:|
| 1 | **paraformer-zh-small** | 78 | 231 | 0.017 | 6.50 / 27.77 | 0.759 |
| 2 | sense-voice-2024 | 163 | 498 | 0.053 | 3.73 / 7.54 | 0.756 |
| 3 | paraformer-zh-2023 | 234 | 430 | 0.052 | 3.41 / 21.49 | 0.670 |

「流式 + 轻量」没有唯一解：许可无争议且 < 60 MB 的只有 streaming-zipformer-zh-14M（54 MB，中文 CER 13.13，仅够关键词级场景）；multi-zh-hans-int8（62 MB，6.95 / 6.05，许可 ⚠️ 二手）精度好得多。

## 2. 完整推荐组合（配套件；包体合计）

| 场景 | ASR（MB） | VAD | 降噪（可选） | 标点 | 声纹（可选） | 合计包体 |
|---|---|---|---|---|---|---|
| 中文优先 | paraformer-zh-small（78） | silero_vad（0.6） | gtcrn_simple（0.5） | punct-ct-transformer（65） | campplus_advanced（28） | ≈172 MB（+分人 pyannote 7 → 179） |
| 中英均衡 | sense-voice-2024（163） | 同上 | 同上 | 同上 | 同上 | ≈257 MB |
| 低延迟流式 | bilingual-mobile（347） | silero_vad（可选） | gtcrn_simple | punct-ct（对 final 段离线加标点） | — | ≈348 MB（不挂标点）/ ≈413 MB（挂） |
| 极致轻量 | paraformer-zh-small（78） | silero_vad | （不挂） | punct-ct | — | ≈143 MB |

- 合计 = 模型包体积（装机 / 下载体积）；**运行内存另算、不可相加**（真机峰值只有 ASR 的实测，配套件只有宿主机单进程峰值且真机未测）。
- 配套件推荐均为宽松许可；**但不是全绿**：分人 reverb ×4 组合 red、titanet yellow、ten-vad / wespeaker 附条件；**配套件全部真机未测**，降噪与分人质量未测。
- 降噪只在高噪声场景挂——挂了可能害 CER（见 `01-knowledge.md` §4）。无流式中文标点；流式场景对 final 段用离线 punct-ct-transformer（RTF 0.0002）。

## 3. 权重敏感性（结论的稳健度）

- **离线四强**（trilingual / zh-small / sense-voice-2024 / paraformer-zh-2023）占满 P1 / P2 / P4 三组预设的前四名，#1 三度易主。→ **候选集稳定，「谁是第一」不稳**。
- 权重扰动（每个非零权重乘 `exp(σ·N(0,1))` 再归一，σ=0.3 / 0.6 各 1000 次，只动权重不动成员）下的 **#1 保持率**：P2 0.88 / 0.64、P3b 0.92 / 0.74 属稳的一档；P3 0.86 / 0.57；**P1 与 P4 是硬币级**（P1：trilingual 0.39 / 0.35、zh-small 0.43 / 0.45、sense-voice-2024 0.18 / 0.18；P4：zh-small 0.54 / 0.53、sense-voice-2024 0.46 / 0.43）。
- 基准 #1 仍在前三的比例五个预设都高（σ=0.3 时 0.86–1.00、σ=0.6 时 0.73–0.98），但这一条只说基准 #1；基准 #2 / #3 的对应比例最低到 0.47 / 0.27。
- **读法**：P1 / P4 的 #1 不能按名次定，要按 §1.1 / §1.4 的依据定（包体、精度、许可核实深度）。

## 4. 落选原因（重点包）

| 包 | 落选场景 | 原因 |
|---|---|---|
| funasr-nano-int8-2025-12-30 | P1 / P2 / P4 | 宿主 zh6 0.151（zh-small 的 11.6×）→ 真机 0.266；真机峰值 1649 MB |
| zipformer-ctc-zh-int8-2025-07-03 | P1 / P2 / P4 | CER 3.11 / 3.13 很优，但真机峰值 1518 MB；许可仅为再分发者声明 |
| zipformer-ctc-small-zh-int8-2025-07-16 | 同上 | CER 3.63 / 4.17 优，但真机峰值 979 MB；名次 5↔11 波动大 |
| fire-red-asr2-ctc-zh_en-int8 | P1 / P2 | 真机 zh 0.443、峰值 1908 MB |
| whisper-small / base / tiny | 离线各场景 | 中文 19.41 / 17.73（small，含繁简口径误差）、29–45（base / tiny）；small 英文可用但真机 en RTF 0.576 |
| nemo-canary-180m-flash | P2 | 英文 6.19 优，中文崩（185+）——单语包勿混入中英榜 |
| dolphin-base / small | P2 / P4 | 上游语言码表无英文（英文 WER 99+）；中文不算差 |
| nemotron-3.5-streaming 等 | P3（中文） | 英文专项流式；中文偏弱且真机 en RTF 过慢 |
| streaming-zipformer-multi-zh-hans-int8 | P3 | 真机 0.247、speed 分位 0.33；许可 ⚠️ 二手；训练配方含非商用集系配方级推定 |
| zh-wenet-aishell2 | P1 / P2 / P4 | 中文 14.04 / 12.41；许可附条件 + 二手 |
| reverb-diarization-v1 / v2 | 配套件 | 许可 red（连输出都受限） |

## 5. 许可红线（Rule G）

**判旗规则**：旗由**授权声明**决定——(a) 许可明示非商用、或许可本身不含商用授予条款 → red；(b) 全链无任何授权声明（转发卡 / 上游卡 license 均空、包内无许可文件）→ red；(c) 存在授权声明 → 是 / 附条件 → ok；(d) ❌ 查无 → 未知 → yellow；(e) 训练数据含非商用集 → 不单独改旗，只记备注。**旗 ok ≠ 许可干净。**

| 档 | 对象 | 处置 |
|---|---|---|
| **red 5 个模型** | streaming-zipformer-ctc-zh-int8 / -ctc-zh-xlarge-int8 / -zh-xlarge-int8（全链无授权声明；佐证：训练数据含 KeSpeech、MagicData）；reverb-diarization-v1 / v2（Rev Model Non-Production License） | 不进榜、不部署 |
| **yellow 1 个** | nemo_en_titanet_small（❌ 查无） | 不作默认 |
| **A 宽松 + 一手核实（25 个 ASR 包）** | paraformer-zh-2023 / zh-small、streaming-paraformer、bilingual-mobile、x-asr-480ms、zh-14M、funasr-nano、sv-funasr-nano、dolphin 系、omnilingual、whisper-small、moonshine-tiny-en、wenetspeech-wu / yue、fire-red-asr2-ctc、streaming-zipformer-en 两包等；配套件 gtcrn_simple、silero_vad / v5、pyannote、campplus_advanced、eres2net、dpdfnet ×3、voxlock、punct-ct、online-punct-en | 可用；**例外提示**：zh-small 的许可声明出自原始模型卡，但包内 onnx 取自第三方转载仓（供应链多一跳）→ 出货前建议改从 ModelScope 原始发布取权重；funasr-nano / qwen3-asr 同类（第三方导出 `zengshuishui/*-onnx`） |
| **B1 附条件** | sense-voice-2024 / 2025（HF = FunASR Model Open Source License Agreement v1.1，含 "for reference and learning purposes only"；ModelScope 同名卡 = Apache-2.0——**两处官方口径互斥**）、paraformer-zh-int8-2025、canary / parakeet_tdt_ctc_110m / parakeet-tdt-0.6b-v3（CC-BY-4.0 署名）、parakeet-unified / nemotron-speech-streaming（NVIDIA Open Model License）、nemotron-3.5（OpenMDW）、moonshine-base-zh（年营收 < US$1M 且登记者可商用）、telespeech；配套件 ten-vad、wespeaker | 出货前须法务裁决 / 履行义务 |
| **B2 声明瑕疵** | paraformer-trilingual（原始 iic 卡 404，第三方转载卡）、multi-zh-hans、zipformer-ctc-zh / -small-zh（再分发者声明）、whisper-base / tiny、zipformer-en-libriheavy-small、zh-wenet-aishell2（附条件 + 二手）、nemo-fast-conformer 系（⚡ 同族推断）、whisper-medium-aishell（继承推断） | 补核一手许可 |
| **边界情形（待裁决）** | multi-zh-hans 与三 red 包同样「训练配方含非商用集」，差别在它有转发包卡的 Apache-2.0 声明；按保守口径处理则中文商用流式包从 5 个减为 4 个，**两种口径下 P3 / P3b 的 #1 推荐不变** | — |

三条通则：**框架 Apache-2.0 ≠ 模型 Apache-2.0**（LiveKit `MODEL_LICENSE` 先例，且比这还严一层——连用输出训练其它模型也禁）；**代码许可 ≠ 权重许可 ≠ 声音许可，三层分记**；README 自述与 LICENSE 文件矛盾时以文件为准（Silero 徽章 vs 正文）；仓根无 LICENSE 文件的，代码不可复用、只读设计（Kimi-Audio、LLaMA-Omni2、Freeze-Omni 等）。

设计参照仓带出的许可条目（均不进推荐组合）：OmniVoice 预训练权重 CC-BY-NC → 直接排除；Smart Turn v3.2 权重许可 ❌ 未核实 → 引入前必须查 HF 模型卡；HF speech-to-speech 仓的 Silero 经 `torch.hub.load("snakers4/silero-vad:master")` 加载（钉分支不钉版本）；`trust_remote_code=True` 与远程默认后端在端侧禁止。

## 6. 个人使用场景

个人、非商业、评测用途下没有必须规避的候选（4 个非商用包可合法在本机运行；Rev 协议明文允许 testing / research / evaluation）。三条注意：Moonshine 有年营收门槛（企业内部使用不算「个人」）；Rev 的**输出**也受限，不要把 reverb 的分人结果放进商业交付物；HF gated 模型（pyannote、yuekai zipformer）下载须在网页端接受条款（`speech-asr/research/02-CLAIMS-DEEP.md` §5 第 7 条）。

## 7. 缺口（定稿时登记，至今多数未补）

1. 配套件**真机全部未测**；降噪质量（B1-B）/ SNR 七档（B1-C）/ 分人 DER（B1-D）未做。
2. 设备 RAM / 存储预算未定（B0）——它决定 P1 的默认选择。
3. 9 个候选无 L0.5 转写（cohere-transcribe、fire-red-asr-large、fire-red-asr2-0226、qwen3-asr-0.6B、telespeech、whisper-distil-large-v3.5、whisper-medium-aishell、x-asr 非流式 ×2）。
4. bilingual-mobile 与 en-2023-06-26-mobile 的英文两集口径矛盾，待复测。
5. sense-voice-2024 许可口径冲突（法务）；multi-zh-hans / zh-wenet-aishell2 是否按保守口径收紧。
6. **真机首字延迟与端点等待窗均未测**（B1-A / B1B 只有宿主机 1× 实时节流口径）。
7. Smart Turn v3.2 权重许可未核实；LiveKit 全量档的增量 explain 未写；speech-to-speech 是否升档未议。
