# 06 · 未决项与下一步

> 汇集三条线台账里**仍开着**的事项，按「谁来动」分三档。状态截至 2026-12-09 上午（各线台账最后更新：speech-asr 12-01、realtime-asr-agent 12-07、voice-landscape 11-28）。**未回复 = 默认不动**（各线既有约定）。

## 1. 待用户裁决（带默认值）

| 项 | 内容 | 默认 / 建议 | 出处 |
|---|---|---|---|
| **D-022** | spec §12 CER 门（流式 ≤ 11.46%）在 meeting 切段口径下 11.79%，差 +0.33；W 轴已穷尽 | 控制器建议 (a) 接受偏差，门改述为「切段口径 ≤ 12.0%」 | `realtime-asr-agent/DECISIONS.md` |
| **D-038** | `asr.num_threads`（现 4）按设备标定——vivo 与宿主上 2–3 线程都优于 4 | 未改 profile（目标机 pd2508 未测）；候选做法 = CLI 按机型给默认 / 首启自标定 / profile 增 `num_threads_by_soc` | 同上 |
| sense-voice-2024 许可 | HF 卡 FunASR Model License v1.1 与 ModelScope Apache-2.0 互斥 | 不作默认；出货前须法务 | `speech-asr/bench/W3-SELECTION-REPORT.md` §6 |
| multi-zh-hans / zh-wenet-aishell2 | 是否按「训练数据含非商用集即排除」的保守口径收紧 | ok 旗（两种口径下 P3 / P3b #1 不变） | 同上 §6 边界情形 |
| 设备 RAM / 存储预算（B0） | 决定 P1 默认是 zh-small 还是 trilingual | 存储保守默认 zh-small | 同上 §0.1 |
| t2s 口径 | L0.5 / W3 的 whisper 系中文行是否按繁转简刷新 | 未刷新（whisper-small 19.41% → 9.53% 的差值一直挂在表上） | `speech-asr/research/13` §0.1 |
| voice-landscape 四条 | DNS-Challenge 是否移除 / 查无 10 项再查 HF 模型卡 / google-research sparse 克隆 / 22 个「计划浅档实为全量」是否回退 | 均不动 | `voice-landscape/README.md` 待裁决节 |
| X-NLP-4 / X-NLP-5 / F14 | 同音候选窗口重排 / 神经小 LM n-best 重打分 / 槽位-意图最小路径 | 均未立项（沿用 X-NLP-2 判负线） | `speech-asr/research/13` §2 |
| 书线尾款 | Yu-Deng ch.10 / ch.12 是否补卡；Quatieri 热点章 OCR；`alleyxd/awesome-local-voice-ai`、VoiceShare 是否深读 | 未做 | `speech-asr/research/SPEECH-MAP.md` §2–§4 |
| livekit 全量档 DOCS / s2s 升档 | ONBOARDING 随 20 层改写、增量 explain（篇 13–22）；speech-to-speech 是否升档 | 图谱侧已 finalize，文档层未做 | `speech-asr/PROGRESS.md` 12-01 末节 |
| ~~两份汇总怎么收口~~ | `voice-survey`（入口）与 `voice-agent-synthesis`（详版）并存 / 合并 / 其一归档 | **✅ 2026-12-09 用户裁决：详版并入 `讲透Voice-Survey/`（`detail/` + 概念卡 + `_kb/`），入口仍是总汇 README** | 本包 |

## 2. 等设备 / 等手机

- **目标机 pd2508 回线**（2026-11-30 22:05 起离线）→ device day（`realtime-asr-agent/AGENTS.md` 顺序）：`device_probe.py` → `verify.py --stage S0/S1` → `device.sh push-models` → `tools/e2e_m1.sh`（含 `--hotwords`）→ `e2e_m2.sh`（含 `--summary`，需 `ZHIPU_CODING_API_KEY`）→ `e2e_m3.sh --rules|--llm|--deny` → 回填 `docs/DEVICE.md`；配套件（VAD / 降噪 / 标点 / 声纹）真机测试；真机首字延迟与端点等待窗（测法两条口径已钉）。
- **vivo 回手** → 阶段 2：`tools/vivo_recorder_asr.py prepare --set fleurs_zh --limit 30 --skip-existing` → `run` → `bench/cer_vivo.py` → 扩到 100 句 → `cleanup` + **还原手机**（媒体音量 3、`settings put global stay_on_while_plugged_in 0`；清 `ASRTEST-*`）。
- 等用户在场：界面 E2E 七臂（手机上默认不跑，D-037）；外放类实验（设备禁外放）。

## 3. 技术上可续做（按性价比分档）

**最省档（零 / 低 token，半天内）**

1. **✅ 12-09 10:26 已做——66 个「仅克隆」仓补知识层**：`dw_fetch_mcp.py` 10 并发一次跑完 → DeepWiki 60 仓 / 1,433 内容页（`dw_reconcile_dir.py` 终判全 TRUE_100，8 仓 exit 1 系三级页假阴性）/ repo-docs 兜底 5 仓 / 无文档 1 仓 → 新组 `05-侦/讲透Voice-Landscape/`；本包 `repos.tsv` 已刷新（D 150 / E 6）。**余下的 D 档不是「再抓一次 DeepWiki」能解决的**——它们已有镜像，缺的是源码级评估（understand），下一步按 star / 相关性排 understand。
2. **补评两个漏网仓**：`NVIDIA/NeMo-Speech.cpp`（NeMo ASR 的 C++ 运行时，本地已有图谱 1037n / 1513e + explain 12，却不在 speech-asr 的「第二运行时」候选清单里）；`Open-LLM-VTuber/Open-LLM-VTuber`（图谱 445n / 851e + explain 6，语音研究线未判级）。
3. **手机收尾清理**（见 §2）。

**精简档（数小时，需派工）**

4. edge-speech 组其余仓 understand（建议序：vosk-api > whisper.cpp > silero-vad / DeepFilterNet）。
5. livekit 全量档文档层（增量 explain 10 篇）+ speech-to-speech 升档评估。
6. 英语流式模型选型（D-021 顺延项）+ 端点等待窗真机读数（B1B 只有宿主机口径）。
7. 把 `build_repos.py` 固化进 `pipeline-bin`（写码卡，派 glm-5.3）——`voice-survey/PROGRESS.md` 也提了同一需求（它的配方未固化）。

**全量档（需设备 / 用户在场）**

8. B1-B（降噪质量）/ B1-C（SNR 七档）/ B1-D（分人 DER）。
9. 目标机 device day 全量 + 阶段 2 扩到 100 句。
10. 端到端语音对话模型侦听哨季度一轮（升级条件 = ≤1B 级且设备 RTF < 1）；前沿固定通道 = HF `/api/models` + sherpa release notes + ISCA 索引。
11. F14 槽位 / 意图最小路径、X-NLP-4 / 5（须用户立项）。

## 4. 本汇总自身的局限

- **只转述、未重跑**：所有基准数字来自各线终局件；回源抽验记录见 `PROGRESS.md`（本包）。
- **深度档是人工标注**：依据是本包读到的材料；未读过的仓一律 D / E，不凭印象升档——所以 D / E 档里可能混有「其实被别的线读过」的仓（agent-repos 等线的语音仓以 `multimodal` 类散落，不保证穷尽）。
- **★ / 许可列不同源**：大名单 122 仓为 2026-11-27~28 实查；端侧组 / pipecat 组为 11-25 实查；其余留空（空 ≠ 无许可）。
- ✅ ~~未登记进 work4ai 索引 / kglab~~（2026-12-09）：五处索引已登记；kglab 图侧已入库，余向量侧（须用户批准）。公开镜像的提交结果见组根 `PROGRESS.md`「收口轮」。
