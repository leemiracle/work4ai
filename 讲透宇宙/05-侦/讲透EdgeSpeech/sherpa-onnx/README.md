# 讲透 sherpa-onnx（k2-fsa/sherpa-onnx）

> 端侧语音推理库：C++ 核心（ONNX Runtime 多后端 + RKNN/Ascend/QNN 等 NPU 后端）+ C API + Python/JVM/Rust/Swift 等绑定，覆盖流式与离线 ASR、VAD、TTS、说话人、语音增强。
> 本单元锚定 commit `17d5f144035fb35e13b787445fd3a0100998aa5a`（提交日 2026-11-24；版本 2.0.3，`CMakeLists.txt:38`），许可 Apache License 2.0。
> 本地仓 `/usr-data/data2/repos/edge-speech/sherpa-onnx`。本文档行号锚均指该 commit。
> 维护：speech-asr 线（台账 `/usr-data/data2/aiplus/speech-asr/PROGRESS.md`）；文档层两轮修订完成于 2026-11-29。

## 状态表（2026-11-29）

| 步骤 | 状态 | 规模（盘上实测） | 产物 |
|---|---|---|---|
| DeepWiki | ✅ 31/31（2026-11-25 抓取） | 31 内容页，`wiki_full.md` 430,957 B | `deepwiki/`：35 件 = 31 页 + `INDEX.md` + `_coverage-check.md` + `_structure.txt` + `wiki_full.md` |
| understand 图谱 | ✅（2026-11-29 finalize） | 6293 节点 / 12725 边 / 16 层 / 16 步；validator 0 issues 0 warnings；fingerprints 1270 文件 | 仓内 `.understand-anything/`（见下） |
| ONBOARDING | ✅ | 151 行 / 25,749 字符（不计空格）/ 349 个行号锚（全路径 270 + 短锚 79） | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇 | 47–62 行/篇；与 ONBOARDING 合计 72,699 字符（不计空格） | `explain/01–12` |
| 文档层锚终验 | ✅ 两轮修点已应用并复检 | round-1 47 处 + round-2 15 处 | 核对脚本、输出、三代快照归档在 `/usr-data/data2/aiplus/speech-asr/research/_raw/sherpa-doc-verify-20261129/` |

- 组 README 旧表写「33」页：内容页实测 31（`_coverage-check.md` 31/31）；现目录 35 件里 `.md` 34 个（31 页 + `INDEX.md` + `_coverage-check.md` + `wiki_full.md`），「33」的出处未证实（可能是抓取当刻、`wiki_full.md` 生成之前的计数）。
- 字数口径：不计空白的字符数（含代码与锚）。对照任务卡：ONBOARDING 卡面 5500–7500，实际 25,749（349 个行号锚〔全路径 270 + 短锚 79〕共 11,705 字符、占 45%，汉字 3,099），超上限 3.4 倍；explain 卡面每篇 1800–3800，原版 12 篇 3400–3801（工人按上限写），round-1 修点补口径文字后 3462–4323，01 / 02 / 04 / 06 / 07 / 09 / 10 / 11 八篇超上限（+1.8% ~ +13.8%），03 / 05 / 08 / 12 四篇在卡面内。是否接受待用户裁决。
- 另有他会话建的重复 deepwiki 单元 `05-侦/讲透AI-10K/k2-fsa__sherpa-onnx/`，未动。

## 怎么读

1. `deepwiki/INDEX.md` → 按需读 6 章页面（1 概览 / 2 核心 C++ 架构 / 3 公开 API 层 / 4 平台集成 / 5 构建与 CI / 6 术语）。
2. `onboarding/ONBOARDING.md`：§2 心智模型 → §3 代码地图（16 层）→ §4 核心链路（一帧音频的旅程）→ §6 已知坑（源码实证）→ §8 七天学习路径。附录列 5 条源码勘误与未核实项。
3. `explain/`：每篇 6 节（角色定位 / 内部结构 / 外部连接 / 数据流 / 设计决策 / 新人提示），行号锚抽讲一对核心文件。

| # | explain | 核心文件 |
|---|---|---|
| 01 | ONNX Runtime 会话创建与 Provider 分发 | `csrc/session.cc` |
| 02 | 门面、pimpl 与工厂 | `csrc/online-recognizer.cc` + `online-recognizer-impl.cc` |
| 03 | 流式 transducer 实现 | `csrc/online-recognizer-transducer-impl.h` |
| 04 | 流与特征 | `csrc/online-stream.cc` + `features.cc` |
| 05 | 端点规则 | `csrc/endpoint.cc` + `endpoint.h` |
| 06 | VAD 分段 | `csrc/voice-activity-detector.cc` + `vad-model.cc` |
| 07 | 离线识别门面与模型分发 | `csrc/offline-recognizer.cc` + `offline-recognizer-impl.cc` |
| 08 | 离线模型配置的注册与校验 | `csrc/offline-model-config.h` + `.cc` |
| 09 | C API 导出层（抽讲：在线识别与 VAD） | `c-api/c-api.cc` |
| 10 | Python 绑定 | `python/csrc/sherpa-onnx.cc` + `online-recognizer.cc` |
| 11 | 命令行与配置文件解析 | `csrc/parse-options.h` + `.cc` |
| 12 | RKNN NPU 后端的流式识别 | `csrc/rknn/` 下流式模型与实现 |

## 图谱（仓内 `.understand-anything/`）

- 节点 6293 = file 1265 / class 1143 / function 3880 / config 5。
- 边 12725 = imports 2916 / contains 5021 / exports 3124 / inherits 129 / calls 1054 / depends_on 357 / tested_by 15 / configures 109（按 (source, target, type) 去重后 12725，按 (source, target) 9747；悬空 0）。
- 16 层只挂 file 1265 + config 5 = 1270 个节点（坏引用 0）：L01 工程配置与构建脚本 44 · L02 csrc 基础设施 51 · L03 解码框架与词表 40 · L04 在线模型族 42 · L05 在线解码器与识别器 33 · L06 离线模型族 90 · L07 离线解码器与识别器 64 · L08 VAD 与说话人 46 · L09 语音合成 TTS 72 · L10 语音增强与源分离 51 · L11 辅助音频能力 65 · L12 NPU 硬件后端 97 · L13 命令行与 C 接口 70 · L14 Python 绑定与包 176 · L15 JVM/Rust/Swift 绑定 207 · L16 CI 脚本与测试 122。
- tour 16 步 86 个节点引用（去重 86，坏引用 0）：01 构建体系与工程入口 → 02 ONNX Runtime 会话与后端分发 → 03 音频特征与张量基础工具 → 04 解码框架：假设、端点与热词 → 05 在线 transducer / CTC 模型族 → 06 在线解码器：greedy 与 beam search → 07 OnlineRecognizer 端到端 → 08 OfflineRecognizer 与离线模型分发 → 09 代表性离线模型与解码器 → 10 VAD 与说话人识别 → 11 语音合成 TTS 链路 → 12 辅助能力：KWS、标点、降噪与标签 → 13 NPU 硬件后端 → 14 C API：跨语言导出层 → 15 Python / JVM / Rust 绑定 → 16 CLI 示例、WebSocket 服务与 CI。
- 文件：`knowledge-graph.json`（6,070,051 B）· `meta.json`（lastAnalyzedAt 2026-11-29T07:52:06+08:00，analyzedFiles 1270）· `validate-report.json`（issues [] / warnings []）· `fingerprints.json`（1270 文件，可增量）· `NOTES-DIGEST.md`（批分析回执摘要，109,468 B）· `onboard-input.json` · `normalize-20261129/`（merge 前机械归一化的 apply-summary / backup / changes.tsv / calls_added.tsv / pruned_edges.tsv）· `intermediate/` 只剩 `scan-result.json`。
- 流程：61 批分析 → 归一化 → merge → finalize；批中间产物 `tmp/`（113 件）已打包进归档目录 `sherpa-onnx_understand_tmp_20261129.tar.gz` 后清除。

### 图谱已知局限（未量化、未定因；补图未做）

- **function 节点不全**：`c-api/c-api.cc` 4246 行只有 79 个 function 节点、`csrc/parse-options.cc` 704 行 19 个、`csrc/voice-activity-detector.cc` 303 行 4 个、`csrc/session.cc` 682 行 8 个、`csrc/online-stream.cc` 421 行 7 个（门面 42 个转发函数没有节点）；全图 702 个文件有 function 节点。覆盖率与成因没有量化。
- **calls 边偏少**：指向 `GetSessionOptions` 的 calls 边 0 条（源码除 `session.cc` / `session.h` 自身外 60 个文件 149 处调用；含这两个文件则 62 个文件 161 处）。`sherpa-onnx/python/csrc/sherpa-onnx.cc` 里指向 `PybindXxx` 的 calls 边 16 条（15 条从 `PYBIND11_MODULE` 出、1 条挂在文件节点上；该文件源码 38 处；全仓指向 `PybindXxx` 函数的 calls 边共 67 条）。`IsEndpoint → Endpoint::IsEndpoint` 4 条（QNN 2、RKNN 2；源码 9 个实现各调用 1 处）。以上数字 2026-11-29 按图谱 JSON 与源码现算复核。
- `VadModel::Create` 的函数节点区间 [28,92] 把三段声明并成了一个。
- 用图谱查「谁调用谁」时，以源码 `grep` 为准；图谱适合看文件/类结构与依赖轮廓。

## 文档层锚终验修订清单（2026-11-29）

核对器三个（全路径锚 / 短锚与裸行号 / 锚相对图谱节点的落点）加散文行号扫描，脚本与全部输出在归档目录 `scripts/`、`out/`。

**口径**

- 全路径锚（`` `路径:行[-行]` ``）：路径能在仓内解析、行号界内、无同名歧义。核对器只判「界内」，不判「区间是否盖住所述内容」——后者靠逐条回源。
- 短锚（`` `:行` ``）：继承同一行里最近的那个全路径锚的文件。一句里混引多个文件时，继承会落到错的文件上，所以短锚必须人工定文件。
- 裸行号（`L123`）与散文里的「N 行 / N-M 行」：任何核对器都不覆盖，单独扫、单独回源。

**round-1（47 处）**：ONBOARDING 20 处（落在 19 行）+ explain 27 处（01×5、02×2、04×2、05×2、06×7、07×1、08×2、09×1、10×2、11×3；03 与 12 无修点）。ONBOARDING 的 20 处分三类：

- 行号端点 13 处：`:63-106`→`:63-105`（两处）、`:139-142`→`:136-143`、`:49-121`→`:49-127`、`:290-315`→`:290-342`、`:300-302`→`:301-303`、`:226-231`→`:228-231`、`sherpa-onnx-fa.cc:17-45`→`:17-44`、`log.h:70`→`log.h:71`、默认 INFO 行 `:71`→`:72`、`log.h:100-108`→`:101-108`、`offline-transducer-greedy-search-decoder.cc:66`→`:20`、`keyword-spotter-transducer-impl.h:196`→`:197`。
- 计数与口径 6 处：配置字段 10 路→11 路；默认二进制 19→17，并补「开 TTS / 说话人日志各再加 1 个 + ALSA 8 / PortAudio 9 / WebSocket 3，全开 39」；`*-microphone*.cc`「另 7 个」→「另 6 个（csrc 共 7 个文件读这两个变量）」；「15 个离线 Impl」→「15 个离线 Impl 中的 14 个」；csrc 文件数加口径括注（顶层 644，含子目录 739）；`cmake/` 下 `.cmake` 59→53。
- 写法 1 处：勘误行里的 offline-lm-config.cc 第 9 行（短写，按文件名解析有歧义）写成全路径锚 `sherpa-onnx/python/csrc/offline-lm-config.cc:9`。

explain 的修点多为在数字后补口径（全仓 / 图谱 / 源码三口径）并标明图谱缺的边与节点。逐条原文见补丁脚本 `sherpa_doc_patch_onb.py`、`sherpa_doc_patch_explain.py`。

**round-2（15 处）**

| 文件 | 行 | 类别 | 修订 |
|---|---|---|---|
| ONBOARDING | L81 | 写法 | `:384-400` 首个短锚写成全路径（transducer-impl.h） |
| ONBOARDING | L82 | 写法 ×2 | `:402-417` 写全路径；`Reset` 的 `:419-467` 写全路径（此前继承到 endpoint.h） |
| ONBOARDING | L90 | 写法 ×2 | `:51-53` 写全路径（voice-activity-detector.cc）；`IsSpeech` 的 `:84-89` 写全路径（此前继承到 silero-vad-model.cc） |
| ONBOARDING | L96 | 真错 | provider 五路 `:83-190` → `:83-240`（190 只是 qnn 块的 `#if` 行） |
| ONBOARDING | L97 | 真错 | 重采样分支 `:163-199` → `:163-197` |
| ONBOARDING | L102 | 写法 | `install(TARGETS …)` 的 `:589` 写全路径（csrc/CMakeLists.txt；此前继承到 c-api.h） |
| ONBOARDING | L104 | 写法 | C API 最小循环首锚写成 `decode-file-c-api.c:48-49`，其后 8 个短锚随之继承对文件 |
| ONBOARDING | L115 | 真错 | `sherpa-onnx/csrc/offline-stream.cc:163-199` → `:163-197`；同采样率路径 `:200-210` → `:199-210` |
| ONBOARDING | L135 | 真错 + 写法 | `online-recognizer-impl.cc:61-143` → `:61-146`；transducer-impl.h 的 `:272` 写成全路径锚 |
| explain 04 | L57 | 写法 | 裸行号「L245-247 / L249」改成可机检锚 |
| explain 07 | L38 | 真错 | 工厂两版「合计 737 行」→「合计 736 行（81-445、447-817）」（737 是 81–817 整段跨，含 446 空行） |
| explain 10 | L11 | 真错 | 「TTS 与说话人日志两组条件块 `:86-122`」拆成四段：TTS 条件块 `:86-102`、3 个无条件注册 `:104-106`、说话人日志条件块 `:108-122`、其余 4 个 + `PybindVersion` `:124-128`（38 = 无条件 33 + 条件 5） |

**修后数字**

- 全路径锚：原版 525（界内 524 / AMBIG 1 / NO_KW 91）→ round-1 后 532 → round-2 后 **541，全部界内**（AMBIG 0 / OOB 0 / UNRESOLVED 0；NO_KW 90）。
- 短锚：原版 83（界内 63 / NOCTX 13 / OOB 7）→ round-1 后 87（ONBOARDING L102 补默认二进制数时新增 4 条；被标记的 20 条还在）→ round-2 后 **83，全部界内**（NOCTX 0 / OOB 0）。round-2 把 8 条短锚改写成全路径锚，同行其余短锚的继承随之落到对的文件，被标记的 20 条全部消除；另新增 4 条（explain 04 的 `:249`，explain 10 的 `:104-106`、`:108-122`、`:124-128`）。被标记的 20 条行号本身都对，问题只在继承错文件或同行没有可继承的全路径锚；界内但区间端点写错的短锚有 3 条（ONBOARDING L96 的 `:83-190`、L97 的 `:163-199`、L115 的 `:200-210`），核对器报不出来，靠逐条回源发现。
- 裸行号 `L…`：原版 29 → round-1 后 31（explain 04 L57 的修订文字里新写了 2 个）→ round-2 后 29，剩的全是层号（L01–L16），不是行号锚。
- 散文行号 50 处逐条回源，只修 1 处（explain 07「737 行」）。
- 锚相对图谱节点的落点（修后）：START 150 / INSIDE 158 / CLASS_BODY 85 / GAP 76 / NO_NODE 69 / PRE1 3 / EDGE 27 / OFF1 0。这一项反映图谱节点覆盖，不是文档对错；PRE1 3、END_FREE 23、EDGE 27、NO_KW 90 均已逐条回源读过。

**快照与补丁**

- round-0 原版：`snapshots/round0-tree/`（13 件；`round0-flat/` 是其中 11 件的扁平副本）；round-1：`snapshots/round1-tree/`（13 件）；round-2 = 本目录现行文件。
- 补丁脚本均为断言式（old 在文件中恰好出现 1 次 + 落在预期行号 + 源码关键词断言，不过就不落笔）：`scripts/sherpa_doc_patch_onb.py`、`sherpa_doc_patch_explain.py`、`sherpa_doc_patch_round2.py`。
- 两轮修点都由主会话（审查方）直接应用，机械核对器复检；没有派工人改写原文。

## 源码级要点与勘误（行号实证）

- 非法 `provider` 只打 LOGE 然后回退 CPU（`sherpa-onnx/csrc/provider.cc:37-38`）。
- `sherpa-onnx/csrc/features.h:50-54` 关于 `normalize_samples` 的注释易误读，实际行为以 `sherpa-onnx/csrc/features.cc:88-98` 为准（true 原样、false ×32768）。
- `sherpa-onnx/csrc/offline-speech-denoiser.cc:1` 与 `sherpa-onnx/csrc/offline-speech-denoiser-impl.h:1` 的首行文件名注释均写错。
- Python 绑定两个 LM 配置文件的 include 路径多一个斜杠（`sherpa-onnx/python/csrc/online-lm-config.cc:9`，`sherpa-onnx/python/csrc/offline-lm-config.cc:9` 同）。
- NOTES-DIGEST 称 `sherpa-onnx-fa.cc` 的 usage 文本陈旧，本 commit 不成立（`sherpa-onnx/csrc/sherpa-onnx-fa.cc:17-44` 已是 GMM 强制对齐文本）。
- 离线流每次 `AcceptWaveform` 都新建 resampler 并立即 `InputFinished()`（`sherpa-onnx/csrc/offline-stream.cc:163-197`）：离线流是一次性的，整段音频一次喂入。
- 流式 transducer 的时间戳用硬编码 `frame_shift_ms=10`、`subsampling_factor=4`（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:389-390`）；端点判定把尾随 blank 数 ×4 折成 10 ms 帧（`:413`）。
- VAD 缓冲区超过 `max_speech_duration` 时切到 threshold=0.90、min_silence=0.1 s 强制切段（`sherpa-onnx/csrc/voice-activity-detector.cc:51-53`、`:239-240`）。
- 离线工厂 `OfflineRecognizerImpl::Create` 两版（`sherpa-onnx/csrc/offline-recognizer-impl.cc:81-445`、`:447-817`）把同一套分派重写两遍；provider / 配置字段 / `model_type` 都没命中时会加载模型读元数据（`:322-358`）。
- Python 绑定 38 个注册 = 无条件 33 + 条件 5（TTS 2、说话人日志 3），关掉的用 `py::none()` 占位（`sherpa-onnx/python/csrc/sherpa-onnx.cc:86-128`）。
- 其余见 ONBOARDING §6 与各篇「设计决策 / 新人提示」节。

## 本 README 的更正记录

- 2026-11-29 收口复核：「字数口径」一行原写「行号锚占 47%」「01 / 02 / 04 / 06 / 10 五篇略超」，现算更正为 45%（11,705 / 25,749 字符）与八篇（01 / 02 / 04 / 06 / 07 / 09 / 10 / 11，+1.8% ~ +13.8%），并补「原版 12 篇 3400–3801」这一对照（现算脚本与输出在归档目录 `sherpa_readme_size_recount`）。同日早些时候「33」页一条原写「那是 .md 文件数」，因现目录 `.md` 实为 34 个，已改成「出处未证实」（这一处没有留更正前的快照）。「字数口径」更正前的版本在归档目录 `snapshots/unit-readme-r2/README.md`。

## 来源

- DeepWiki：`mcp.deepwiki.com` MCP 通道，2026-11-25 抓取，31/31。
- 图谱：understand-anything 管线，2026-11-28 ~ 11-29，61 批分析 + 机械归一化 + merge + finalize。
- ONBOARDING / explain：2026-11-29 生成并做两轮锚终验。锚核对脚本、输出与三代快照归档在 `/usr-data/data2/aiplus/speech-asr/research/_raw/sherpa-doc-verify-20261129/`（用法登记在 `/usr-data/data2/aiplus/speech-asr/tools/ua/README.md`）；暂存副本在 `/usr-data/data2/aiplus/speech-asr/understand/sherpa-onnx/`。
