# 03 · 仓库地图（语音 agent 相关本机仓库总表）

> 数据源 = 同目录 `repos.tsv`（223 行，2026-12-09 拼接生成；一次性脚本已从 /tmp 拷到活语料根 `_work/oneoff-scripts/`，不入镜像）。**本页表格全部由 `repos.tsv` 现算**，不手抄数字。
> 来源四路：① 人声大名单 13 族 `aiplus/voice-landscape/manifest.tsv`（122 唯一仓，★ / 许可 / 最近推送为 2026-11-27~28 GitHub 实查）；② 端侧语音组 `05-侦/讲透EdgeSpeech`（25 slug）、pipecat-ai 组（15）、TEN 组（3）、飞桨 PaddleSpeech、pytorch/audio；③ NVIDIA / 短剧线 / agent-repos 里的语音散仓（OpenAI Realtime 系 9 仓、parler-tts、speechbox、OLMoASR 等）；④ 清单仓 8 个。
> **调研深度档**（本汇总自定口径）：**A 实测** = 本机跑过模型或运行时（L0 / L0.5 / B1 / 自研引擎 / 真机）；**B 深读** = 整仓深读 + 图谱 + ONBOARDING + explain；**C 核验** = 清单逐条核验，README / LICENSE / 模型卡在手并给了判级；**D 镜像** = 只有 DeepWiki / repo-docs 知识层，未做源码级评估；**E 仅克隆**。
> **kb 列** = work4ai 知识层单元（`组:DW页数` / `组:rd件数` / `组:OB`=带 ONBOARDING 与 explain），页数为 INDEX 条目现数。**判级列** = `research/06`–`09` 对端侧相关度的原判级（A = sherpa-onnx 现成工厂或现成 C/C++ 引擎；B = 权重开放但只有通用导出件或纯 PyTorch；C = >1.5B / GPU 绑定；D = 云 API / 无代码 / 无中英）。

## 0. 总览

| 口径 | 数量 |
|---|---:|
| 唯一仓（TSV 行数） | 223 |
| A 实测 | 13 |
| A 实测 + B 深读 | 2 |
| B 深读 | 7 |
| C 核验 | 45 |
| D 镜像 | 150 |
| E 仅克隆 | 6 |
| 有 DeepWiki / repo-docs 镜像的仓 | 190 |

来源分布：大名单 122；散仓 27；短剧组 17；端侧组 16；pipecat 组 14；NVIDIA 13；清单 8；TEN 组 3；飞桨 1；判级补录 1；ai-trending 1。

**读法三条**：① 深度 A + B 只有 22 个仓，却覆盖了选型结论的全部一手证据——「调研过的语音 agent 知识」主体在这 22 个仓和 11 本书上；② C 档 45 个是清单核验（判级在手、未上机）；③ D / E 档 156 个是「在盘上但没读」，是待办池而不是已有知识。

## 1. 按层明细

### F01 前端增强 · 分离 · 降噪（16 仓）

sherpa-onnx 降噪工厂只有 gtcrn / dpdfnet / voxlock 三槽（白名单按图结构注册）；GTCRN 是已测基线（0.54 MB，宿主 RTF 0.08）。书与实测都指向「增强可能害 ASR」——自研引擎 md68 降噪 5.03% → 6.19%（D-019 默认关）；生成式增强「好听但改字」（RE-USE 卡 UniSE 字符准确率 76.54 → 54.82）。清单侧 A 级新增为 0，B 级三条（RE-USE / ZipEnhancer / PASE）只进观察。出处：speech-asr `research/07` §2、`research/13` F8、realtime-asr-agent `DECISIONS.md` D-019。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `deezer/spleeter` | 28544 | MIT | D 镜像 | 大名单 | 已克隆 | deezer__spleeter:DW21 | — | — |
| `Anjok07/ultimatevocalremovergui` | 27414 | MIT | D 镜像 | 大名单 | 已克隆 | Anjok07__ultimatevocalremovergui:DW19 | — | — |
| `facebookresearch/demucs` | 10426 | MIT | D 镜像 | 大名单 | 已克隆 | facebookresearch__demucs:DW15 | — | — |
| `Rikorose/DeepFilterNet` | 5117 | NOASSERTION | D 镜像 | 大名单 | 本地已有 | DeepFilterNet:DW20 | — | — |
| `modelscope/ClearerVoice-Studio` | 4666 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | modelscope__ClearerVoice-Studio:DW25 | — | — |
| `asteroid-team/asteroid` | 2606 | MIT | D 镜像 | 大名单 | 已克隆 | asteroid-team__asteroid:DW37 | — | 盘点缺口仍未补 |
| `resemble-ai/resemble-enhance` | 2511 | MIT | D 镜像 | 大名单 | 已克隆 | resemble-ai__resemble-enhance:DW15 | — | — |
| `timsainb/noisereduce` | 1900 | — | D 镜像 | 端侧组 | 本地克隆 | noisereduce:DW18 | — | — |
| `ZFTurbo/Music-Source-Separation-Training` | 1654 | MIT | D 镜像 | 大名单 | 已克隆 | ZFTurbo__Music-Source-Separation-Training:DW33 | — | — |
| `haoheliu/voicefixer` | 1407 | MIT | D 镜像 | 大名单 | 已克隆 | haoheliu__voicefixer:DW19 | — | — |
| `breizhn/DTLN` | 749 | MIT | D 镜像 | 大名单 | 已克隆 | breizhn__DTLN:DW15 | — | — |
| `inworld-ai/voice-isolator` | 482 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | — | — | 64M / Apache-2.0，仅 PyTorch 无 ONNX/C++（research/04 §7） |
| `maggie0830/DCCRN` | 212 | — | D 镜像 | 端侧组 | 本地克隆 | DCCRN:DW11 | — | — |
| `Audio-WestlakeU/FullSubNet` | — | — | D 镜像 | 端侧组 | 本地克隆 | FullSubNet:DW54 | — | — |
| `NVIDIA/diffusion-audio-restoration` | — | — | D 镜像 | NVIDIA | 本地克隆 | diffusion-audio-restoration:DW33 | B(纯 PyTorch（mamba-ssm，CUDA 核）);C | — |
| `xiph/rnnoise` | — | BSD-3-Clause | D 镜像 | 端侧组 | 本地克隆 | rnnoise:DW15 | — | — |

### F02 VAD · 唤醒 · 端点（8 仓）

默认 VAD = Silero（MIT，宿主 RTF 0.0063，32 ms 窗，进 0.5 / 出 0.35 滞回）；ten-vad 技术最轻但许可附条件；py-webrtcvad 要自己集成。唤醒首选 sherpa-onnx KWS zh-en-3M int8（开放词表，chunk-8 约 160 ms）。端点判定四方案：a 纯 VAD（基线）/ b VAD + Smart Turn v3.2（B，中文误切断率 42.9%）/ c VAD + 离线 ASR + 标点（A）/ d 自适应等待窗（推荐形态）；端点模型（LiveKit turn-detector）不立项。出处：`research/08` §2–§4、`bench/W3-SELECTION-REPORT.md` §0.7。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `snakers4/silero-vad` | 10779 | MIT | A 实测 | 大名单 | 本地已有 | silero-vad:DW28 | — | L0 宿主 RTF 0.0063；MIT（README 徽章 alt 残留 CC BY-NC 为假）；W3 默认 VAD；自研引擎经 VoiceActivityDetector.Detected() 使用 |
| `dscripka/openWakeWord` | 2979 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | — | — | 判 B：预训练只有英文，中文唤醒词需自训 |
| `wiseman/py-webrtcvad` | 2500 | NOASSERTION | C 核验 | 大名单 | 已克隆 | — | — | 判 B：规则型，需自己集成 C |
| `pipecat-ai/smart-turn` | 1687 | BSD-2-Clause | C 核验 | pipecat 组 | 本地克隆 | smart-turn:DW22 | — | 判 B：8MB int8 BSD-2；中文误切断率 42.9%（300ms 口径，二手）；v3.2 权重许可未核 |
| `voicute/onnx-wakeword` | 97 | MIT | D 镜像 | 大名单 | 已克隆 | voicute__onnx-wakeword:DW20 | — | — |
| `dpirch/libfvad` | — | — | D 镜像 | 端侧组 | 本地克隆 | libfvad:DW17 | — | — |
| `TEN-framework/ten-turn-detection` | — | — | C 核验 | TEN 组 | 本地克隆 | ten-turn-detection:DW16 | — | 判 D：Qwen2.5-7B 文本模型，需 GPU |
| `TEN-framework/ten-vad` | — | Apache-2.0+附加条件 | A 实测 | TEN 组 | 本地克隆 | ten-vad:DW54 | — | ten-vad.onnx 实测 RTF 0.0092；Apache-2.0 + 6 条附加条件（不上平台级） |

### F03 ASR 识别（30 仓）

本机实测过模型包的家族：Paraformer / SenseVoice / Fun-ASR-Nano（FunASR 系）、zipformer 系、Qwen3-ASR、FireRedASR、Moonshine、WeNet、Whisper、NeMo 系（Parakeet / Canary / Fast-Conformer / Nemotron 流式）。L0 清单 71 行（ASR 50 + 配套件 17 + 测试音频 4；宿主结果 77 行：75 OK / 2 FAIL）、L0.5 转写清单 1000 行、R5 证据表 50 个候选。 精度（L0.5，中文去括注口径）：zipformer-ctc-zh 3.97 / paraformer-trilingual 4.06 / paraformer-zh-2023 4.17 / SenseVoice-2024 4.55（英 6.10）；英文 parakeet-unified 3.48 / canary 4.52 / parakeet-tdt-0.6b-v3 5.08。选型结论见 `02-selection.md`。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `openai/whisper` | 113632 | MIT | A 实测 + B 深读 | 大名单 | 本地已有 | OpenAI-Whisper:OB · openai__whisper:DW22 · whisper:DW22 · whisper:DW22 | — | whisper 工厂实测（small 中文 CER 19.41）；02-透/讲透OpenAI-Whisper 图谱 130n/306e + ONBOARDING + explain 6 |
| `ggml-org/whisper.cpp` | 55576 | MIT | D 镜像 | 大名单 | 本地已有 | ggml-org__whisper.cpp:DW43 · whisper.cpp:DW43 | — | 端侧语音组有 DeepWiki 镜像；清单里的「实时 Whisper 实现」判 D |
| `SYSTRAN/faster-whisper` | 27059 | MIT | C 核验 | 大名单 | 已克隆 | SYSTRAN__faster-whisper:DW37 | — | 判 C：CTranslate2，无 Android 路径 |
| `modelscope/FunASR` | 21150 | MIT | A 实测 | 大名单 | 已克隆 | modelscope__FunASR:DW48 | — | Paraformer/SenseVoice 模型包实测；官方 llama.cpp 运行时无 Android 构建（research/04 §2） |
| `NVIDIA-NeMo/Speech` | 18796 | Apache-2.0 | A 实测 | 大名单 | 已克隆 | NVIDIA-NeMo__Speech:DW54 | C | parakeet / canary / fast-conformer / nemotron 流式实测；英文 parakeet-unified 3.48 / canary 4.52 / parakeet-tdt-0.6b-v3 5.08（纯英文模型，zh6 空输出） |
| `k2-fsa/sherpa-onnx` | 16275 | Apache-2.0 | A 实测 + B 深读 | 大名单 | 本地已有 | k2-fsa__sherpa-onnx:DW31 · sherpa-onnx:DW31 | — | 主运行时 2.0.3：L0 71 包宿主+真机实测；图谱 6293n/12725e + ONBOARDING + explain 12；API 事实见 speech-asr research/03 §0 |
| `kaldi-asr/kaldi` | 15517 | NOASSERTION | D 镜像 | 大名单 | 已克隆 | kaldi-asr__kaldi:DW23 | — | — |
| `speechbrain/speechbrain` | 11951 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | speechbrain__speechbrain:DW51 | — | — |
| `moonshine-ai/moonshine` | 11614 | NOASSERTION | A 实测 | 大名单 | 已克隆 | moonshine-ai__moonshine:DW45 · moonshine:DW19 | — | moonshine-tiny-en（MIT）/ base-zh（非商用）实测；均落选 |
| `espnet/espnet` | 10025 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | espnet__espnet:DW37 | — | 训练工具箱，不进端侧 |
| `QwenAudio/SenseVoice` | 9829 | MIT | A 实测 | 大名单 | 已克隆 | — | — | sense-voice-2024/2025/funasr-nano 实测；2024 版 P2 #1，但许可 FunASR MODEL_LICENSE v1.1 与 ModelScope Apache-2.0 互斥（附条件待法务） |
| `wenet-e2e/wenet` | 5261 | Apache-2.0 | A 实测 | 大名单 | 已克隆 | — | — | zh-wenet-aishell2 模型实测（中文 CER 14.04；许可附条件+二手） |
| `QwenLM/Qwen3-ASR` | 3951 | Apache-2.0 | A 实测 | 大名单 | 已克隆 | — | — | qwen3-asr-0.6B-int8：真机 zh6 0.349 / 峰值 1853MB → 侦听哨 |
| `FireRedTeam/FireRedASR` | 2014 | Apache-2.0 | A 实测 | 大名单 | 已克隆 | — | — | fire-red-asr-large / asr2-ctc 实测：真机 0.443–0.74 / 峰值 1908MB → 出局 |
| `QwenAudio/Fun-ASR` | 1617 | Apache-2.0 | A 实测 | 大名单 | 已克隆 | — | — | funasr-nano 实测：宿主 0.151 / 真机 0.266 / 峰值 1649MB → 落选；官方 GGUF --stream 为观察项 |
| `QwenLM/Qwen3-ASR-Toolkit` | 1021 | MIT | D 镜像 | 大名单 | 已克隆 | — | — | 强制对齐工具包；sherpa-onnx-fa 有等价能力 |
| `microsoft/VibeASR.cpp` | 293 | MIT | D 镜像 | 大名单 | 已克隆 | microsoft__VibeASR.cpp:DW24 | — | — |
| `allenai/OLMoASR` | — | — | D 镜像 | 散仓 | 本地克隆 | OLMoASR:DW19 | — | — |
| `allenai/STTS` | — | — | D 镜像 | 散仓 | 本地克隆 | STTS:rd2 | — | — |
| `alphacep/vosk-api` | — | Apache-2.0 | C 核验 | 端侧组 | 本地克隆 | vosk-api:DW30 | — | 判 A（待测）；42M / Apache-2.0 |
| `chidiwilliams/buzz` | — | — | D 镜像 | 端侧组 | 本地克隆 | buzz:DW25 | — | — |
| `huggingface/dataspeech` | — | — | D 镜像 | 散仓 | 本地克隆 | dataspeech:DW15 | — | — |
| `huggingface/distil-whisper` | — | — | D 镜像 | 散仓 | 本地克隆 | distil-whisper:DW10 | — | — |
| `huggingface/speechbox` | — | — | D 镜像 | 散仓 | 本地克隆 | speechbox:rd4 | — | — |
| `jhj0517/Whisper-WebUI` | — | — | D 镜像 | 端侧组 | 本地克隆 | Whisper-WebUI:DW19 | — | — |
| `microsoft/UniSpeech` | — | — | D 镜像 | 散仓 | 本地克隆 | UniSpeech:rd9 | — | — |
| `NVIDIA/NeMo` | — | — | A 实测 | 大名单 | 本地已有 | — | — | 同上（本地旧克隆，上游现名 NVIDIA-NeMo/Speech） |
| `NVIDIA/NeMo-Speech.cpp` | — | — | B 深读 | NVIDIA | 本地克隆 | NeMo-Speech.cpp:DW37 | — | understand 图谱 1037n/1513e + DW + explain 12（NVIDIA org 轮）；NeMo ASR 的 C++ 运行时——未进 speech-asr「第二运行时」候选评估（research/08 §7.2 未列）→ 建议补评 |
| `PaddlePaddle/PaddleSpeech` | — | — | D 镜像 | 飞桨 | 本地克隆 | PaddleSpeech:DW33 | — | — |
| `usefulsensors/moonshine` | — | — | D 镜像 | 大名单 | 本地已有 | moonshine:DW19 | — | 本地旧克隆（上游现名 moonshine-ai/moonshine） |

### F04 说话人 · 分人（3 仓）

分人主链路已实测：pyannote-segmentation-3.0（MIT）+ CAM++ 声纹（宿主 RTF 0.057 / 0.107）；reverb-diarization v1/v2 许可 red；DER / EER 评测口径已定未测。产品侧内部项目另有 Sortformer v2.1 的端侧自接先例（DER 3.96% / RTF 0.098）。出处：`research/13` F10、`research/02` §5 第 6 条。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `pyannote/pyannote-audio` | 10844 | MIT | A 实测 | 大名单 | 已克隆 | pyannote__pyannote-audio:DW35 | — | pyannote-seg-3.0 + CAM++ 分人实测（宿主 RTF 0.057/0.107）；Precision-3 / Live-1 为商用，开源只有 community-1（CC-BY-4.0） |
| `modelscope/3D-Speaker` | 3228 | Apache-2.0 | A 实测 | 大名单 | 已克隆 | — | — | CAM++ / ERes2Net 声纹实测（0.0137 / 0.0379）；campplus_advanced 为 W3 默认声纹 |
| `wenet-e2e/wespeaker` | 1477 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | — | — | 权重无独立许可声明（附条件） |

### F05 语音对话 LLM · 全模态（16 仓）

端到端语音模型不进主线：体量（≤1.5B 的中文档缺）、运行时（全是 PyTorch）、延迟口径三条硬约束同时成立；级联（ASR → LLM → TTS）不变。Qwen-Audio-3.1-Realtime、Qwen3.5-Omni 只有 API 没有权重。升级触发条件 = 出现 ≤1B 级、设备 RTF < 1 的原生语音对话模型。出处：`research/08` §9.3、`research/09` §1.4、`research/02` §2.1 / §2.3、`research/SPEECH-MAP.md` §1.5。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `OpenBMB/MiniCPM-V` | 27208 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | OpenBMB__MiniCPM-V:DW27 | — | MiniCPM-o 已并入 MiniCPM-V；权重另有模型许可（research/08 §9.3） |
| `fixie-ai/ultravox` | 4588 | MIT | C 核验 | 大名单 | 已克隆 | — | — | 唯一已有 C/C++ 运行时（llama.cpp mtmd）的语音 LLM；观察名单（本地 LFS 指针未拉） |
| `QwenLM/Qwen3-Omni` | 4124 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | — | — | 全模态，不进主线 |
| `QwenLM/Qwen2.5-Omni` | 4098 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | — | — | 全模态，不进主线；3B 的 MNN 端侧实测待核（F-E1） |
| `QwenAudio/qwen-audio-agent` | 3291 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | — | — | research/08 §9.3：speech-to-speech 作可替换前端的必读用例（F-M2） |
| `zai-org/GLM-4-Voice` | 3248 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | zai-org__GLM-4-Voice:DW22 | — | 权重另有模型许可；低帧率 tokenizer 设计可借（research/09 §1.4） |
| `bytedance/SALMONN` | 1578 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | bytedance__SALMONN:DW11 | — | — |
| `NVIDIA/audio-flamingo` | 1226 | None | C 核验 | 大名单 | 本地已有 | audio-flamingo:DW29 | C | >1.5B / GPU 绑定 → C |
| `FlashLabs-AI-Corp/FlashLabs-Chroma` | 552 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | FlashLabs-AI-Corp__FlashLabs-Chroma:DW45 | — | — |
| `stepfun-ai/Step-Audio` | 49 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | stepfun-ai__Step-Audio:DW24 | C | 判 C |
| `AIGC-Audio/AudioGPT` | — | — | D 镜像 | 短剧组 | 本地克隆 | AIGC-Audio__AudioGPT:DW16 · AIGC-Audio_AudioGPT:DW16 | — | — |
| `k2-fsa/OmniVoice` | — | — | C 核验 | 短剧组 | 本地克隆 | k2-fsa__OmniVoice:DW25 · k2-fsa_OmniVoice:DW25 | — | 预训练权重 CC-BY-NC → 直接排除（research/12 §5.2） |
| `Liquid4All/liquid-audio` | — | — | E 仅克隆 | 散仓 | 本地克隆 | — | — | — |
| `microsoft/VibeVoice` | — | — | C 核验 | 短剧组 | 本地克隆 | microsoft__VibeVoice:DW25 · microsoft_VibeVoice:DW25 | B(纯 PyTorch（待核）) | VibeVoice-Realtime 0.5B 判 B（MIT，纯 PyTorch） |
| `MoonshotAI/Kimi-Audio` | — | — | C 核验 | 判级补录 | 未见本地克隆 | — | C | 判 C / 只读设计：仓根无 LICENSE 文件，README L651–653 写明代码 Apache-2.0 + MIT，权重许可未写；本地未克隆 |
| `NVIDIA/audio-intelligence` | — | — | D 镜像 | NVIDIA | 本地克隆 | audio-intelligence:rd6 | — | — |

### F06 语音 Agent 框架 · 运行时（30 仓）

框架层不引入（设备无 Python 运行时；46 框架 = 30 CPython / 10 Node / 6 Rust），只抄设计。深读两仓：livekit/agents（research/11，端点 = 可重置单定时器 + max 式延迟）与 huggingface/speech-to-speech（research/12，抢跑轮次 + 宽限闸）。OpenAI Realtime 系触 LLM 红线，只作文档层对照。自研引擎见 `04-engine.md`。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `pipecat-ai/pipecat` | 17472 | BSD-2-Clause | C 核验 | 大名单 | 本地已有 | pipecat-ai_pipecat:DW54 · pipecat-ai__pipecat:DW54 · pipecat:DW54 | — | 框架不引入（设备无 Python）；org 15 仓有 DeepWiki；Smart Turn / RTVI 作设计参照 |
| `pipecat-ai/pipecat-flows` | 628 | — | D 镜像 | pipecat 组 | 本地克隆 | pipecat-flows:DW36 | — | — |
| `pipecat-ai/nemotron-january-2026` | 568 | — | D 镜像 | pipecat 组 | 本地克隆 | nemotron-january-2026:DW62 | — | — |
| `pipecat-ai/rtvi-web-demo` | 469 | — | D 镜像 | pipecat 组 | 本地克隆 | rtvi-web-demo:DW15 | — | — |
| `pipecat-ai/pipecat-examples` | 438 | — | D 镜像 | pipecat 组 | 本地克隆 | pipecat-examples:DW25 | — | — |
| `pipecat-ai/gradient-bang` | 423 | — | D 镜像 | pipecat 组 | 本地克隆 | gradient-bang:DW56 | — | — |
| `pipecat-ai/voice-ui-kit` | 420 | — | D 镜像 | pipecat 组 | 本地克隆 | voice-ui-kit:DW52 | — | — |
| `pipecat-ai/pipecat-client-web` | 327 | — | D 镜像 | pipecat 组 | 本地克隆 | pipecat-client-web:DW27 | — | — |
| `pipecat-ai/gemini-multimodal-live-demo` | 222 | — | D 镜像 | pipecat 组 | 本地克隆 | gemini-multimodal-live-demo:DW20 | — | — |
| `pipecat-ai/gemini-webrtc-web-simple` | 207 | — | D 镜像 | pipecat 组 | 本地克隆 | gemini-webrtc-web-simple:DW13 | — | — |
| `pipecat-ai/pipecat-mcp-server` | 156 | — | D 镜像 | pipecat 组 | 本地克隆 | pipecat-mcp-server:rd3 | — | — |
| `pipecat-ai/whisker` | 137 | — | D 镜像 | pipecat 组 | 本地克隆 | whisker:DW16 | — | — |
| `pipecat-ai/pipecat-esp32` | 116 | — | D 镜像 | pipecat 组 | 本地克隆 | pipecat-esp32:DW20 | — | — |
| `allvoicelab/AllVoiceLab-MCP` | 65 | MIT | D 镜像 | 大名单 | 已克隆 | allvoicelab__AllVoiceLab-MCP:DW13 | — | — |
| `abus-aikorea/voice-pro` | — | — | D 镜像 | 短剧组 | 本地克隆 | abus-aikorea__voice-pro:DW38 · abus-aikorea_voice-pro:DW38 | — | — |
| `huggingface/speech-to-speech` | — | Apache-2.0 | B 深读 | 散仓 | 本地克隆 | huggingface__speech-to-speech:DW52 · speech-to-speech:DW52 · speech-to-speech:DW52 | — | research/12 深读（1040 行）+ 图谱 995n/1903e + ONBOARDING + explain 12；抢跑轮次 / 宽限闸 |
| `jamiepine/voicebox` | — | — | D 镜像 | 短剧组 | 本地克隆 | jamiepine__voicebox:DW43 · jamiepine_voicebox:DW43 | — | — |
| `livekit/agents` | — | Apache-2.0 | B 深读 | 端侧组 | 本地克隆 | livekit-agents:DW44 · livekit__agents:DW44 · livekit_agents:DW44 | — | research/11 整仓深读 v1.3（3459 行）+ 图谱 3237n/7202e（全量档）+ ONBOARDING + explain 12；端点=可重置单定时器 + max 式延迟 |
| `mit-han-lab/omniserve` | — | — | E 仅克隆 | 散仓 | 本地克隆 | — | — | — |
| `Open-LLM-VTuber/Open-LLM-VTuber` | — | — | B 深读 | ai-trending | 本地克隆 | Open-LLM-VTuber__Open-LLM-VTuber:DW42 · Open-LLM-VTuber:DW42 · Open-LLM-VTuber:OB | — | understand 图谱 445n/851e/16 层/16 步 + ONBOARDING + explain 6（02-透）；本地语音助手（Live2D 交互），语音研究线未判级 |
| `openai/openai-realtime-agents` | — | — | D 镜像 | 散仓 | 本地克隆 | openai-realtime-agents:DW28 | — | OpenAI Realtime API 触红线（非 coding plan），仅文档层对照 |
| `openai/openai-realtime-api-beta` | — | — | D 镜像 | 散仓 | 本地克隆 | openai-realtime-api-beta:DW13 | — | — |
| `openai/openai-realtime-console` | — | — | D 镜像 | 散仓 | 本地克隆 | openai-realtime-console:DW16 | — | — |
| `openai/openai-realtime-embedded` | — | — | D 镜像 | 散仓 | 本地克隆 | openai-realtime-embedded:DW11 | — | — |
| `openai/openai-realtime-meeting-assistant` | — | — | D 镜像 | 散仓 | 本地克隆 | openai-realtime-meeting-assistant:DW17 | — | — |
| `openai/openai-realtime-solar-system` | — | — | D 镜像 | 散仓 | 本地克隆 | openai-realtime-solar-system:DW17 | — | — |
| `openai/openai-realtime-twilio-demo` | — | — | D 镜像 | 散仓 | 本地克隆 | openai-realtime-twilio-demo:DW17 | — | — |
| `openai/openai-voice-agent-sdk-sample` | — | — | D 镜像 | 散仓 | 本地克隆 | openai-voice-agent-sdk-sample:DW13 | — | — |
| `openai/realtime-voice-component` | — | — | D 镜像 | 散仓 | 本地克隆 | realtime-voice-component:DW27 | — | — |
| `TEN-framework/ten-framework` | — | — | C 核验 | TEN 组 | 本地克隆 | TEN-framework__ten-framework:DW56 · ten-framework:DW56 | — | 判 D（框架层）；DW 56 页 |

### F07 后处理 · 对齐 · 工具链（15 仓）

端侧后处理只剩热词偏置 + 标点 ITN 两路：音系纠错（X-NLP-1）与 n-gram 重打分（X-NLP-2）均判负；归一化口径敏感判正（X-NLP-3）。中文标点 = punct-ct-transformer（离线 RTF 0.0002），无流式中文标点；强制对齐二进制 `sherpa-onnx-fa` 在设备、用法未跑。出处：`research/13` §2、`bench/W3-SELECTION-REPORT.md` §5。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `FFmpeg/FFmpeg` | 68326 | NOASSERTION | D 镜像 | 大名单 | 已克隆 | FFmpeg__FFmpeg:DW81 | — | — |
| `m-bain/whisperX` | 25721 | BSD-2-Clause | C 核验 | 大名单 | 已克隆 | m-bain__whisperX:DW32 | — | 判 C：Python + GPU 流水线；能力由 sherpa-onnx-fa / pyannote 替代 |
| `SubtitleEdit/SubtitleEdit` | 15100 | — | D 镜像 | 端侧组 | 本地克隆 | SubtitleEdit:rd3 | — | — |
| `librosa/librosa` | 9204 | ISC | D 镜像 | 大名单 | 已克隆 | librosa__librosa:DW35 | — | — |
| `smacke/ffsubsync` | 7963 | MIT | D 镜像 | 大名单 | 已克隆 | smacke__ffsubsync:DW28 | — | — |
| `resemble-ai/Resemblyzer` | 3311 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | resemble-ai__Resemblyzer:DW15 | — | — |
| `pytorch/audio` | 2973 | BSD-2-Clause | D 镜像 | 大名单·散仓 | 本地已有 | audio:DW27 | — | — |
| `readbeyond/aeneas` | 2881 | AGPL-3.0 | D 镜像 | 大名单 | 已克隆 | readbeyond__aeneas:DW32 | — | — |
| `jianfch/stable-ts` | 2290 | MIT | D 镜像 | 大名单 | 已克隆 | jianfch__stable-ts:DW29 | — | — |
| `MontrealCorpusTools/Montreal-Forced-Aligner` | 1921 | MIT | D 镜像 | 大名单 | 已克隆 | MontrealCorpusTools__Montreal-Forced-Aligner:DW26 | — | — |
| `chirlu/sox` | 973 | NOASSERTION | D 镜像 | 大名单 | 已克隆 | chirlu__sox:DW24 | — | — |
| `google-research/leaf-audio` | — | — | D 镜像 | 散仓 | 本地克隆 | leaf-audio:rd3 | — | — |
| `NVIDIA/NeMo-speech-data-processor` | — | — | B 深读 | NVIDIA | 本地克隆 | NeMo-speech-data-processor:DW24 | — | understand 图谱 557n/1200e（无文档层） |
| `NVIDIA/NeMo-text-processing` | — | — | B 深读 | NVIDIA | 本地克隆 | NeMo-text-processing:DW25 | — | understand 图谱 3264n/6767e + explain 12；WFST 文本归一化 / ITN / 标点工具链 |
| `NVIDIA/workbench-example-nemo-punctuation` | — | — | D 镜像 | NVIDIA | 本地克隆 | workbench-example-nemo-punctuation:rd2 | — | — |

### F08 TTS 合成（29 仓）

TTS 零实测（设备禁外放，只做文档层 / 文件级评估）。中文零工程量路径 = sherpa-onnx `vits` 工厂现成包；「宽松 + 中英 + sherpa 现成」一手核对后只剩 Kokoro-82M 与 MeloTTS；ZipVoice 权重 CC-BY-NC 只能内部评估；RPi4 上 Kokoro multi-lang RTF 3.19、MeloTTS 2.52 → 小核不达实时。sherpa-onnx 2.0.3 没有流式 TTS（只有离线 + 回调式增量出音）。出处：`research/07` §0 / §3、`research/SPEECH-MAP.md` §1.3 与 R6-4。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `bilibili/GPT-SoVITS` | 64286 | MIT | C 核验 | 大名单 | 已克隆 | — | — | 判 B（PyTorch，需导出） |
| `coqui-ai/TTS` | 46288 | MPL-2.0 | C 核验 | 大名单 | 已克隆 | coqui-ai__TTS:DW25 · coqui-ai_TTS:DW25 | — | 判 C（XTTS v2）；coqui-ai/XTTS-v2 官方仓已 404 |
| `OpenBMB/VoxCPM` | 43032 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | OpenBMB__VoxCPM:DW43 · OpenBMB_VoxCPM:DW43 | B(纯 PyTorch);C | VoxCPM2 判 B |
| `2noise/ChatTTS` | 40043 | AGPL-3.0 | D 镜像 | 大名单 | 已克隆 | 2noise__ChatTTS:DW21 · 2noise_ChatTTS:DW21 | — | — |
| `suno-ai/bark` | 39429 | MIT | D 镜像 | 大名单 | 已克隆 | suno-ai__bark:DW14 | — | — |
| `fishaudio/fish-speech` | 33888 | NOASSERTION | C 核验 | 大名单 | 已克隆 | fishaudio__fish-speech:DW25 · fishaudio_fish-speech:DW26 | B(纯 PyTorch);C | 判 B（S1-mini 0.5B；S1 4B 超档） |
| `index-tts/index-tts` | 25320 | NOASSERTION | C 核验 | 大名单 | 已克隆 | index-tts__index-tts:DW36 | — | 判 B（纯 PyTorch） |
| `QwenAudio/CosyVoice` | 24536 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | QwenAudio__CosyVoice:DW24 | — | 判 B（Fun-CosyVoice 3.0，纯 PyTorch）；sherpa 2.0.3 无流式 TTS |
| `SWivid/F5-TTS` | 15669 | MIT | C 核验 | 大名单 | 已克隆 | SWivid__F5-TTS:DW24 | — | 权重 CC-BY-NC（推断）非商用；观察 |
| `neonbjb/tortoise-tts` | 14897 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | neonbjb__tortoise-tts:DW19 | — | — |
| `rhasspy/piper` | 11335 | MIT | C 核验 | 大名单 | 本地已有 | piper:DW25 | — | 进线（经 sherpa vits-piper 包）；旧仓已归档 MIT，维护仓 OHF-Voice/piper1-gpl 为 GPL-3.0 |
| `hexgrad/kokoro` | 10408 | Apache-2.0 | C 核验 | 大名单 | 本地已有 | hexgrad__kokoro:DW18 · kokoro:DW18 | A(sherpa-onnx 现成（kokoro 工厂）+ ONNX) | 判 A（kokoro 工厂）；RPi4 multi-lang RTF 3.19 → 小核不达实时；Apache-2.0 |
| `jaywalnut310/vits` | 7906 | MIT | D 镜像 | 大名单 | 已克隆 | jaywalnut310__vits:DW15 | — | — |
| `yl4579/StyleTTS2` | 6387 | MIT | D 镜像 | 大名单 | 已克隆 | yl4579__StyleTTS2:DW16 | — | — |
| `NVIDIA/tacotron2` | 5302 | BSD-3-Clause | D 镜像 | 大名单 | 本地已有 | tacotron2:DW14 | — | — |
| `OpenMOSS/MOSS-TTS-Nano` | 4721 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | OpenMOSS_MOSS-TTS-Nano:DW33 | B(纯 PyTorch（待核）) | 判 B（纯 PyTorch） |
| `OpenMOSS/MOSS-TTS` | 4380 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | OpenMOSS__MOSS-TTS:DW49 | C;D | 判 C |
| `rsxdalv/TTS-WebUI` | 3318 | MIT | D 镜像 | 大名单 | 已克隆 | rsxdalv__TTS-WebUI:DW25 | — | — |
| `shivammehta25/Matcha-TTS` | 1374 | MIT | D 镜像 | 大名单 | 已克隆 | shivammehta25__Matcha-TTS:DW16 | — | — |
| `devnen/Chatterbox-TTS-Server` | — | — | D 镜像 | 短剧组 | 本地克隆 | devnen_Chatterbox-TTS-Server:DW22 | — | — |
| `DrewThomasson/ebook2audiobook` | — | — | D 镜像 | 短剧组 | 本地克隆 | DrewThomasson_ebook2audiobook:DW27 | — | — |
| `FireRedTeam/FireRedTTS3` | — | — | C 核验 | 短剧组 | 本地克隆 | FireRedTeam_FireRedTTS3:DW24 | B(纯 PyTorch) | 判 B |
| `huggingface/parler-tts` | — | — | D 镜像 | 散仓 | 本地克隆 | parler-tts:DW19 | — | parlor 的 turn_detector.py 用的是 smart-turn-v3（research/08 §6.4 F2） |
| `NVIDIA/kokoro` | — | — | D 镜像 | NVIDIA | 本地克隆 | kokoro:rd4 | — | — |
| `NVIDIA/radtts` | — | — | D 镜像 | NVIDIA | 本地克隆 | radtts:rd2 | — | — |
| `OpenMOSS/MOSS-TTSD` | — | — | D 镜像 | 短剧组 | 本地克隆 | OpenMOSS_MOSS-TTSD:DW37 | — | — |
| `pnnbao97/VieNeu-TTS` | — | — | C 核验 | 短剧组 | 本地克隆 | pnnbao97_VieNeu-TTS:DW44 | D | 判 D |
| `QwenLM/Qwen3-TTS` | — | — | C 核验 | 短剧组 | 本地克隆 | QwenLM_Qwen3-TTS:DW35 | B(纯 PyTorch（官方）；社区 GGUF/ONNX 待核) | 判 B（0.6B 档，纯 PyTorch） |
| `ysharma3501/LuxTTS` | — | — | C 核验 | 短剧组 | 本地克隆 | ysharma3501_LuxTTS:DW32 | B(ZipVoice 基座（ONNX 待核）) | 判 B（ZipVoice 基座） |

### F09 神经编解码 · 声码器（11 仓）

清单 24 条 Anything-to-Audio / Codecs / Transcription 的 A/B = 0；codec 只在评估 B 级 TTS 时当作导出工程量与 RTF 预算的一部分。Moshi 的 Mimi 编解码随 Moshi 仓（只读设计）。出处：`research/07` §4.1、§5.2。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `kyutai-labs/moshi` | 11609 | Apache-2.0 | C 核验 | 大名单 | 已克隆 | — | — | 只读设计；仓内双许可（LICENSE-MIT + LICENSE-APACHE：Python / Web 部分 MIT、Rust 后端 Apache-2.0，README L272），权重 CC-BY 4.0（L277）；无 GGUF 或 C++ 路径 |
| `facebookresearch/encodec` | 4075 | MIT | D 镜像 | 大名单 | 已克隆 | facebookresearch__encodec:DW19 | — | — |
| `lucidrains/audiolm-pytorch` | 2624 | MIT | D 镜像 | 大名单 | 已克隆 | lucidrains__audiolm-pytorch:DW14 | — | — |
| `jik876/hifi-gan` | 2381 | MIT | D 镜像 | 大名单 | 已克隆 | jik876__hifi-gan:DW23 | — | — |
| `descriptinc/descript-audio-codec` | 1898 | MIT | D 镜像 | 大名单 | 已克隆 | descriptinc__descript-audio-codec:DW15 | — | — |
| `jishengpeng/WavTokenizer` | 1331 | MIT | D 镜像 | 大名单 | 已克隆 | jishengpeng__WavTokenizer:DW15 | — | — |
| `NVIDIA/BigVGAN` | 1235 | MIT | B 深读 | 大名单 | 本地已有 | BigVGAN:DW15 | — | understand 图谱 135n/305e + ONBOARDING + explain 6（NVIDIA org 轮）；通用声码器 |
| `gemelo-ai/vocos` | 1168 | MIT | D 镜像 | 大名单 | 已克隆 | gemelo-ai__vocos:DW18 | — | — |
| `hubertsiuzdak/snac` | 780 | MIT | D 镜像 | 大名单 | 已克隆 | hubertsiuzdak__snac:DW15 | — | — |
| `ZhangXInFD/SpeechTokenizer` | 667 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | ZhangXInFD__SpeechTokenizer:DW22 | — | — |
| `wesbz/SoundStream` | 432 | None | D 镜像 | 大名单 | 已克隆 | wesbz__SoundStream:DW8 | — | — |

### F10 变声 · 克隆 · 歌声（21 仓）

VC 关闭：设备无路径且助手栈无对应任务；换音色两条更省事的路都在 TTS 侧（vits 多音色 / ZipVoice 克隆）。克隆观察项 ZipVoice 权重 CC-BY-NC。出处：`research/09` §5.3、`research/10` §1。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `RVC-Project/Retrieval-based-Voice-Conversion-WebUI` | 39329 | MIT | D 镜像 | 大名单 | 已克隆 | RVC-Project__Retrieval-based-Voice-Conversion-WebUI:DW23 | — | — |
| `myshell-ai/OpenVoice` | 38341 | MIT | D 镜像 | 大名单 | 已克隆 | myshell-ai__OpenVoice:DW21 · myshell-ai_OpenVoice:DW21 | — | — |
| `svc-develop-team/so-vits-svc` | 28022 | AGPL-3.0 | D 镜像 | 大名单 | 已克隆 | svc-develop-team__so-vits-svc:DW32 | — | — |
| `open-mmlab/Amphion` | 10356 | MIT | D 镜像 | 大名单 | 已克隆 | open-mmlab__Amphion:DW30 | — | — |
| `jasonppy/VoiceCraft` | 8595 | NOASSERTION | D 镜像 | 大名单 | 已克隆 | jasonppy__VoiceCraft:DW25 | — | — |
| `MoonInTheRiver/DiffSinger` | 4910 | MIT | D 镜像 | 大名单 | 已克隆 | MoonInTheRiver__DiffSinger:DW16 | — | — |
| `openutau/OpenUtau` | 4659 | MIT | D 镜像 | 大名单 | 已克隆 | openutau__OpenUtau:DW37 | — | — |
| `IAHispano/Applio` | 4086 | MIT | D 镜像 | 大名单 | 已克隆 | IAHispano__Applio:DW47 | — | — |
| `Plachtaa/seed-vc` | 3906 | GPL-3.0 | D 镜像 | 大名单 | 已克隆 | Plachtaa__seed-vc:DW22 | — | — |
| `yxlllc/DDSP-SVC` | 2729 | MIT | D 镜像 | 大名单 | 已克隆 | yxlllc__DDSP-SVC:DW22 | — | — |
| `nnsvs/nnsvs` | 757 | MIT | D 镜像 | 大名单 | 已克隆 | nnsvs__nnsvs:DW47 | — | — |
| `bshall/knn-vc` | 530 | NOASSERTION | D 镜像 | 大名单 | 已克隆 | bshall__knn-vc:rd2 | — | — |
| `hayeong0/Diff-HierVC` | 237 | None | D 镜像 | 大名单 | 已克隆 | hayeong0__Diff-HierVC:rd2 | — | — |
| `liusongxiang/diffsvc` | 81 | None | D 镜像 | 大名单 | 已克隆 | liusongxiang__diffsvc:rd5 | — | — |
| `CorentinJ/Real-Time-Voice-Cloning` | — | — | D 镜像 | 短剧组 | 本地克隆 | CorentinJ_Real-Time-Voice-Cloning:DW16 | — | — |
| `debpalash/VoiceStudio` | — | — | D 镜像 | 短剧组 | 本地克隆 | debpalash__VoiceStudio:DW56 · debpalash_VoiceStudio:DW56 | — | — |
| `fishaudio/Bert-VITS2` | — | — | E 仅克隆 | 散仓 | 本地克隆 | — | — | — |
| `jianchang512/clone-voice` | — | — | D 镜像 | 短剧组 | 本地克隆 | jianchang512_clone-voice:DW21 | — | — |
| `leemysw/yovoice` | — | — | D 镜像 | 短剧组 | 本地克隆 | leemysw_yovoice:DW35 | — | — |
| `saharmor/voice-lab` | — | — | D 镜像 | 散仓 | 本地克隆 | saharmor_voice-lab:DW18 | — | — |
| `voice-cloning-app/Voice-Cloning-App` | — | — | D 镜像 | 短剧组 | 本地克隆 | voice-cloning-app_Voice-Cloning-App:DW20 | — | — |

### F11 情绪 · 音频事件 · 翻译（6 仓）

本线未展开：emotion2vec / CLAP / PANNs / AST / YAMNet 只克隆；Seamless 未评级。SenseVoice 自带情感与事件标签，是现有栈里唯一的情绪 / 事件来源。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `tensorflow/models` | 77634 | NOASSERTION | D 镜像 | 大名单 | 已克隆 | tensorflow__models:DW23 | — | — |
| `facebookresearch/seamless_communication` | 11910 | NOASSERTION | D 镜像 | 大名单 | 已克隆 | facebookresearch__seamless_communication:DW19 | — | 语音翻译；未评级 |
| `LAION-AI/CLAP` | 2361 | CC0-1.0 | D 镜像 | 大名单 | 已克隆 | LAION-AI__CLAP:DW22 | — | — |
| `qiuqiangkong/audioset_tagging_cnn` | 1801 | MIT | D 镜像 | 大名单 | 已克隆 | qiuqiangkong__audioset_tagging_cnn:DW14 | — | — |
| `YuanGongND/ast` | 1485 | BSD-3-Clause | D 镜像 | 大名单 | 已克隆 | YuanGongND__ast:DW11 | — | — |
| `ddlBoJack/emotion2vec` | 1216 | None | D 镜像 | 大名单 | 已克隆 | ddlBoJack__emotion2vec:DW15 | — | — |

### F12 反欺骗 · 水印（7 仓）

本线未展开（不在端侧语音栈范围内）；VoiceAgentBench 与 CC-BY-NC 数据不引入。语音 agent 若对外提供服务，反欺骗与水印是待补的防线。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `facebookresearch/audioseal` | 808 | MIT | D 镜像 | 大名单 | 已克隆 | facebookresearch__audioseal:DW17 | — | — |
| `wavmark/wavmark` | 324 | MIT | D 镜像 | 大名单 | 已克隆 | wavmark__wavmark:DW21 | — | — |
| `clovaai/aasist` | 316 | MIT | D 镜像 | 大名单 | 已克隆 | clovaai__aasist:DW17 | — | — |
| `asvspoof-challenge/2021` | 259 | None | D 镜像 | 大名单 | 已克隆 | asvspoof-challenge__2021:DW16 | — | — |
| `swagshaw/verispoof` | 18 | NOASSERTION | D 镜像 | 大名单 | 已克隆 | swagshaw__verispoof:rd2 | — | — |
| `AI-S2-Lab/RDD-ADD` | 0 | None | D 镜像 | 大名单 | 已克隆 | AI-S2-Lab__RDD-ADD:rd2 | — | — |
| `Speech-ADD/RDD-ADD-demo` | 0 | None | E 仅克隆 | 大名单 | 已克隆 | — | — | — |

### F13 音乐 · 音效 · 音画同步（8 仓）

与语音 agent 主线弱相关，只克隆 / 镜像；audiocraft 同时是 codec 与音乐生成的参照。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `facebookresearch/audiocraft` | 23978 | MIT | D 镜像 | 大名单 | 已克隆 | facebookresearch__audiocraft:DW25 | — | — |
| `multimodal-art-projection/YuE` | 13775 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | multimodal-art-projection__YuE:DW27 | — | — |
| `ace-step/ACE-Step` | 5119 | Apache-2.0 | D 镜像 | 大名单 | 已克隆 | ace-step__ACE-Step:DW38 | — | — |
| `riffusion/riffusion-hobby` | 3908 | MIT | D 镜像 | 大名单 | 已克隆 | riffusion__riffusion-hobby:DW20 | — | — |
| `NVIDIA/Audio2Face-3D` | — | — | D 镜像 | NVIDIA | 本地克隆 | Audio2Face-3D:DW20 | — | — |
| `NVIDIA/Audio2Face-3D-Samples` | — | — | D 镜像 | NVIDIA | 本地克隆 | Audio2Face-3D-Samples:DW20 | — | — |
| `NVIDIA/Audio2Face-3D-SDK` | — | — | D 镜像 | NVIDIA | 本地克隆 | Audio2Face-3D-SDK:DW17 | — | — |
| `NVIDIA/Audio2Face-3D-Training-Framework` | — | — | D 镜像 | NVIDIA | 本地克隆 | Audio2Face-3D-Training-Framework:DW19 | — | — |

### F14 清单 · 基准 · 数据 · 课程（17 仓）

八份 awesome 清单已逐条核验（约 180 条出入，无一条改变选型结论）：清单是条目发现器，不是事实源。可借的是表不是数：Open ASR 的 WER × RTFx 双列、FFASR 的 SNR 分层、OpenBenchmarks 的四层报告。本机已用的测试集：FLEURS（cmn_hans_cn / en_us）、md68、LibriSpeech、AISHELL 系；Easy-Turn-Testset 800 件已落盘。出处：`research/10`、`research/06`–`09`。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `microsoft/DNS-Challenge` | 1483 | CC-BY-4.0 | E 仅克隆 | 大名单 | 已克隆 | — | — | — |
| `pipecat-ai/stt-benchmark` | 142 | — | D 镜像 | pipecat 组 | 本地克隆 | stt-benchmark:DW47 | — | — |
| `Speech-Arena/speech_df_arena` | 44 | None | D 镜像 | 大名单 | 已克隆 | Speech-Arena__speech_df_arena:DW18 | — | — |
| `BinWang28/audio-ai-hub` | — | — | C 核验 | 清单 | 本地克隆 | — | — | research/09 逐条核验（129 条） |
| `ddlBoJack/Awesome-Speech-Language-Model` | — | CC0-1.0 | C 核验 | 清单 | 本地克隆 | — | — | research/09 逐条核验（43 条） |
| `google-deepmind/librispeech-long` | — | — | D 镜像 | 散仓 | 本地克隆 | librispeech-long:rd3 | — | — |
| `google-deepmind/speech-compass` | — | — | D 镜像 | 散仓 | 本地克隆 | speech-compass:rd7 | — | — |
| `huggingface/audio-transformers-course` | — | — | D 镜像 | 散仓 | 本地克隆 | audio-transformers-course:rd3 | — | — |
| `huggingface/open_asr_leaderboard` | — | — | D 镜像 | 散仓 | 本地克隆 | open_asr_leaderboard:DW37 | — | — |
| `JeffC0628/awesome-voice-conversion` | — | — | C 核验 | 清单 | 本地克隆 | — | — | research/09 逐条核验（113 唯一） |
| `metame-ai/awesome-audio-plaza` | — | — | C 核验 | 清单 | 本地克隆 | — | — | research/09（946 条，谱系价值） |
| `nanahou/Awesome-Speech-Enhancement` | — | — | C 核验 | 清单 | 本地克隆 | — | — | research/09（2020-12 停更） |
| `NVIDIA/speechsquad` | — | — | D 镜像 | NVIDIA | 本地克隆 | speechsquad:rd7 | — | — |
| `snkii/awesome-spoken-dialogue-systems` | — | CC0-1.0 | C 核验 | 清单 | 本地克隆 | — | — | research/08 §11（54 条，已停更不追踪） |
| `verl-project/verl-omni` | — | — | E 仅克隆 | 散仓 | 本地克隆 | — | — | — |
| `whobot-ai/awesome-voice-agents` | — | — | C 核验 | 清单 | 本地克隆 | — | — | research/08（273 个首链接，语音 Agent 栈判级书） |
| `wildminder/awesome-ai-voice` | — | — | C 核验 | 清单 | 本地克隆 | — | — | research/06/07（151 条：ASR 24+1 / TTS·SE·codec 127） |

### F15 端侧语音助手整机（6 仓）

本地优先整装机（rhasspy / OVOS / mycroft / willow / openwhispr / marmalade）：只有 DeepWiki 或 repo-docs 镜像，未做源码级评估；设备无 Python / Node，多数只能借交互形态。

| 仓库 | ★ | 许可 | 深度 | 来源 | 本地 | 知识层 | 判级 | 结论指针 / 备注 |
|---|---:|---|---|---|---|---|---|---|
| `OpenWhispr/openwhispr` | 12200 | — | D 镜像 | 端侧组 | 本地克隆 | openwhispr:DW61 | — | — |
| `maxwhipw/marmalade-stt-android` | — | — | D 镜像 | 端侧组 | 本地克隆 | marmalade-stt-android:rd7 | — | — |
| `mycroftai/mycroft-core` | — | — | D 镜像 | 端侧组 | 本地克隆 | mycroft-core:rd5 | — | — |
| `OpenVoiceOS/OVOS-workshop` | — | — | D 镜像 | 端侧组 | 本地克隆 | OVOS-workshop:DW30 | — | — |
| `rhasspy/rhasspy` | — | — | D 镜像 | 端侧组 | 本地克隆 | rhasspy:DW42 | — | — |
| `toverainc/willow` | — | — | D 镜像 | 端侧组 | 本地克隆 | willow:DW30 | — | — |

## 2. 大名单里不落地的 24 行（`voice-landscape/README.md` 口径）

查无 10（Qwen-Audio-3.0 / -TTS、SenseAudio-TTS-1.5、FLASepformer、JAEC、rlx-encodec / rlx-snac / rlx-wavtokenizer、ConvexLLM、FAMA、Wav2Vec2 SER / AASIST、SoundStream 官方目录）· 已下线 3（`coqui-ai/XTTS-v2`、`microsoft/FastSpeech2`、`Stability-AI/stable-audio-open`）· 商用 2（pyannoteAI Precision-3、Porcupine）· 数据集 6 · 配方 3。清单勘误：改名 / 迁移 12、404 若干、归档 5（seed-vc / demucs / stable-ts / piper / so-vits-svc）。

## 3. 模型包不是仓库（另行建账）

选型实测的对象大量是 sherpa-onnx 的 release 模型包而非 GitHub 仓：L0 清单 71 个包（`speech-asr/bench/l0/l0_manifest.tsv`）、L0.5 转写清单 1000 行（`bench/l05/l05_manifest.tsv`）、R5 证据表 50 个候选（`bench/r5/r5_evidence.tsv`）、许可台账 77 行数据（`research/licenses.tsv`）。模型文件在 NVMe `~/ai/models/speech-asr-l0/`。自研引擎实际部署的 8 个模型见 `04-engine.md` §3。

## 4. 这张表的已知局限

- ★ 列不同源：大名单 122 仓为 2026-11-27~28 实查；端侧组 / pipecat 组为 2026-11-25 实查；其余留空（未查）。许可列同理，空 ≠ 无许可。
- 知识层匹配按「路径含 owner 或语音组内仓名逐字相等」规则，通用仓名已加约束，仍可能有漏配（宁漏勿错）。
- 「本地克隆」只核对了目录存在，未逐仓验 `.git` 完整性（大名单 108 仓另有 `clone_verify.tsv` 逐仓校验）。
- 深度档是人工标注（依据本汇总读到的材料），未读过的仓一律 D / E，不凭印象升档。

