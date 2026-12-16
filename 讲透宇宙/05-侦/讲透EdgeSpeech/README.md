# 讲透EdgeSpeech · 端侧语音项目知识组（2026-11-25）

来源：用户提供 ~70 项目语音生态全景清单，筛"端侧/本地优先"23 项 + 补 openai/whisper、ggml-org/whisper.cpp 两个上游参照 = 25 slug。
克隆根：`/usr-data/data2/repos/edge-speech/`（22/23 落盘，唯一缺 voxscribe=GitHub 已删仓）。

## 状态表（DW 批 18:05-18:08 三分钟全完；20 TRUE_100 + 3 repo-docs + 1 弃）

| 仓 | ★ | 知识层 | 页数/件数 | 本地克隆 |
|---|---|---|---|---|
| openai/whisper | 84k+ | deepwiki TRUE_100 | 24 | （已有全局克隆） |
| ggml-org/whisper.cpp | — | deepwiki TRUE_100（exit1 假阴性 reconcile 43/43 终判） | 45 | （已有全局克隆） |
| SubtitleEdit/SubtitleEdit | 15.1k | repo-docs（NOT_INDEXED） | 52 件 | ✓ 18:18 |
| usefulsensors/moonshine | 11.6k | deepwiki TRUE_100 | 21 | ✓ |
| OpenWhispr/openwhispr | 12.2k | deepwiki TRUE_100 | 63 | ✓ |
| snakers4/silero-vad | 10.8k | deepwiki TRUE_100 | 30 | ✓ |
| hexgrad/kokoro | 10.4k | deepwiki TRUE_100 | 20 | ✓（原 Kokoro-82M 404，改名仓） |
| rhasspy/piper | 11.3k [arch] | deepwiki TRUE_100 | 27 | ✓（维护仓=OHF-Voice/piper1-gpl） |
| k2-fsa/sherpa-onnx | — | deepwiki TRUE_100 + understand 图谱 ✅（2026-11-29，speech-asr 线；单元说明 [sherpa-onnx/README.md](sherpa-onnx/README.md)） | 33（11-25 记；现目录内容页 31、`.md` 34 件） | ✓ |
| alphacep/vosk-api | — | deepwiki TRUE_100 | 32 | ✓ |
| Rikorose/DeepFilterNet | — | deepwiki TRUE_100 | 22 | ✓ |
| Audio-WestlakeU/FullSubNet | — | deepwiki TRUE_100 | 56 | ✓ |
| OpenVoiceOS/OVOS-workshop | — | deepwiki TRUE_100 | 32 | ✓ |
| toverainc/willow | — | deepwiki TRUE_100 | 32 | ✓ |
| rhasspy/rhasspy | — | deepwiki TRUE_100 | 44 | ✓ |
| chidiwilliams/buzz | — | deepwiki TRUE_100 | 27 | ✓ |
| jhj0517/Whisper-WebUI | — | deepwiki TRUE_100 | 21 | ✓ |
| timsainb/noisereduce | 1.9k | deepwiki TRUE_100 | 20 | ✓ |
| maggie0830/DCCRN | 212 | deepwiki TRUE_100 | 13 | ✓ |
| xiph/rnnoise | — | deepwiki TRUE_100 | 17 | ✓ |
| dpirch/libfvad | — | deepwiki TRUE_100 | 19 | ✓ |
| maxwhipw/marmalade-stt-android | — | repo-docs（NOT_INDEXED） | 56 件 | ✓ |
| mycroftai/mycroft-core | — | repo-docs（NOT_INDEXED） | 5 件 | ✓ |
| y20k/voxscribe | — | **弃**（GitHub 404 删仓，y20k 名下 transistor/escapepod/trackbook 无此项目；curl+git 双证） | — | ✗ |

## 筛选口径（对照 70 项目全景）

入组=端侧/本地优先可落飞腾 pd2508 的：轻量 ASR（whisper 系/vosk/sherpa/moonshine/buzz）、端侧 TTS（piper/kokoro）、增强/VAD（rnnoise/DeepFilterNet/DCCRN/FullSubNet/noisereduce/silero-vad/libfvad）、本地语音助手整装机（rhasspy/OVOS/mycroft/willow/openwhispr/marmalade/scrib）。
出局=非端侧：大工具链（ESPnet/FunASR/WeNet/Kaldi）、CTranslate2 系、云 agent 框架、大模型 TTS、说话人/VC 线（另有组）。scrib（thescrabi）404 弃；PulseVAD/OpenReader 未解析出 slug 未入线。

## understand 状态

⏳ 未做。18 点前禁令（用户令 2026-11-25）已到期，但 understand 波次启动须先向用户报规模（11-25 长战役先报规模令）。候选排序建议：sherpa-onnx（端侧核心）> vosk-api > whisper.cpp > silero-vad/DeepFilterNet。

- 2026-11-29 更新（speech-asr 线）：sherpa-onnx 已做完全链——图谱 6293 节点 / 12725 边 / 16 层 / 16 步（validator 0 issues）+ ONBOARDING 151 行 + explain 12 篇，行号锚两轮修点已应用并复检；修订清单与图谱已知局限见 [sherpa-onnx/README.md](sherpa-onnx/README.md)，核对材料在 `/usr-data/data2/aiplus/speech-asr/research/_raw/sherpa-doc-verify-20261129/`。其余 24 仓的 understand 未做。

## 台账

- DW 批：`/usr-data/data2/repos/dw-batch-1125/`（status/logs 与 47 仓批共存）
- 恢复清单（本批过程记录）：`/usr-data/data2/repos/edge-speech/_batch/RESUME.md`
- 弃：voxscribe（404）
