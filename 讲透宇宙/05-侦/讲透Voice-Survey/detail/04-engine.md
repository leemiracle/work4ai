# 04 · 自研实线：realtime-asr-agent（全端侧实时转写引擎）

> **仓**：`/usr-data/data2/aiplus/realtime-asr-agent/`（git main，无 remote；115 commits，HEAD `2f5f65b`）。断点协议：`PROGRESS.md` 顶部节 → `DECISIONS.md` → `FEATURES.md`（状态只由 `tools/verify.py` 写）→ `docs/DEVICE.md`。
> **来龙去脉**：2026-11-30 由「语音 / agent / 模型」三条研究线汇合新建——模型与端点取自 speech-asr（W3 v0.10 / B1 / B1B / research 11·13），「agent 定档」取自 agentic 方法论（D1：先定档再立项，不为叙事拔高），许可审计与部署族取自 model-ops。
> 本分册数字全部转述自仓内台账；本汇总没有重跑任何东西。

## 1. 定位与硬约束

一句话：在飞腾 CPU-only 的长城 pd2508 上跑一条**全端侧**实时语音转文字管线，并以它为底座承载四个场景模块。

| # | 硬约束（节选自 `README.md`，全文 spec §2） |
|---|---|
| 1 | 目标设备 CPU-only、无 Python、**禁止外放声音**；一切反馈走文字 / 视觉 |
| 2 | **全端侧语音栈**：音频字节永不离机；端侧后处理只有热词偏置 + 标点 ITN |
| 3 | 运行时 = sherpa-onnx 预编译库，核心**只经 C API 动态链接**，不编 onnxruntime |
| 4 | **LLM 红线**：一切 LLM 调用只走智谱 coding plan；产品运行时唯一出口 = `llm_gateway.py` |
| 5 | 模型只用 W3 v0.10 选定件（`models/registry.json`）；红名单包禁用；sense-voice 不作默认 |
| 6 | 端点 = 应用层规则 `max(S, W)`，锚在停嘴时刻；不立项端点模型 |
| 7 | M3 **default-deny**：未知意图不执行；LLM 输出必须过闭合 schema |
| 8 | 模型分工：glm-5.4 规划 / 审查，glm-5.3 写码 / 补测试；主会话不直接写代码 |
| 9 | **WIP = 1**：一次只做一个功能点，端到端验证通过才开下一个；本线子代理并发 ≤1 |

「agent」的定档（D-004，避免概念拔高）：引擎 = workflow；策略控制器 = 最低档 agent；**M3 = 真 LLM agent**；M4 闭环 = 开发期 agent。

## 2. 架构

```
AudioRecord/WAV/stdin ─► libasr_core (C++17, sherpa-onnx C API 动态链接)
     Denoise? → Silero VAD → 流式 zipformer int8 → EndpointController(静音窗 + 等待窗)
     → Policy(profile) → [离线二次解码] → 标点 + ITN → EventSink(JSONL)
三薄壳：asr_cli(host/真机) · JNI(Android app) · Python bench
Android app: IME(M1) · Recorder(M2) · Command(M3) ──仅文本/LAN──► llm_gateway.py
```

数据流每 256 样本（16 ms）一块，引擎循环**单线程确定性**，onnxruntime intra-op 线程数由 profile `asr.num_threads` 决定（默认 4）；VAD 两块一窗。核心模块（`core/ARCHITECTURE.md`）：`endpoint`（纯逻辑状态机 S / W / max_utt / manual）· `ring`（按捕获索引寻址的样本环，preroll 回放）· `registry`（registry.json → 路径与 pin，缺必需件抛 `model_files_incomplete`）· `sherpa_vad` / `sherpa_online` / `sherpa_offline` / `sherpa_punct` / `sherpa_denoise` 五个 C API 封装 · `zh_itn`（自写保守中文 ITN）· `post`（ITN → 标点 → 收 ASCII 空格）· `policy` · `engine` · `bridge`（C++ 外观，JNI 只做薄垫片——C++ 异常永不穿越 JNI，D-024）。

不变量：所有 `t*` 字段是**捕获时间轴**（喂入样本数 ÷ 16），与处理耗时无关；EOU 只在 VAD 窗口边界产生；识别器只在解码方式变化时重建；`feed()` 可能抛 `EngineError` 的路径有限且全部登记。

## 3. 模型清单（`docs/MODELS.md`）

| id | 角色 | 包 | 部署 | 许可 |
|---|---|---|---|---|
| zipformer-bilingual-mobile-int8 | streaming_asr | sherpa-onnx-streaming-zipformer-bilingual-zh-en-2023-02-20-mobile | 是 | Apache-2.0 |
| paraformer-zh-small-int8 | offline_asr（二次解码） | sherpa-onnx-paraformer-zh-small-2024-03-09 | 是 | Apache-2.0 |
| silero-vad | vad | silero_vad.onnx 0.64 MB | 是 | MIT |
| gtcrn-simple | denoiser | gtcrn_simple.onnx 0.54 MB | 是（默认关） | MIT |
| punct-ct-transformer-zh-en-int8 | punctuation | ct-transformer zh-en int8（75.5 MB） | 是 | Apache-2.0 |
| vits-zh-aishell3-int8 | tts_test_data_only | 只合成测试音频 | 否 | Apache-2.0 |
| pyannote-segmentation-3-0 | 分人实验 | — | 否 | MIT |
| 3dspeaker-campplus-zh-en | 声纹实验 | — | 否 | Apache-2.0 |

规则：引擎只加载 `deployed: true` 的模型；换模型 = 改 `tools/registry.py` 的 SPECS + 重跑 build + 记 DECISIONS；sha256 变化 = check 失败 = 不许部署；红名单必须为 0。APK 闭包：dictation 3 模型 202.8 MB（APK ≈180 MB）；`dictation:meeting` 并集 4 模型 284.7 MB。

## 4. 四个场景模块

| 模块 | 内容 | 宿主侧状态 |
|---|---|---|
| **M1 听写 IME** | `DictationImeService`：`AudioRecord`（16 kHz mono PCM16，VOICE_RECOGNITION）读线程每 100 ms 同步 feed；事件经 `Handler(mainLooper)` 投递后再碰 `InputConnection`；热词域随前台 app 切换 | 收官（47 cases，HotwordMapTest PASSED，APK 可构建）；真机 2 行 blocked |
| **M2 会议记录** | `MeetingRecorderService`（前台服务 + meeting profile）+ `TranscriptStore`（会话 jsonl + markdown 导出）+ `SummaryClient` | 收官（603.7 s 合成会议音；真机 2 行 blocked） |
| **M3 语音命令** | `CommandService`（一次性监听 → 路由 → 执行 → 审计）；`IntentRouter` 纯 Java：规则表 `rules/zh.tsv`（41 条规则 / 24 意图）→ LLM 回退 → deny；入口 = `CommandActivity` 按住说话 + 快捷设置磁贴 + 调试钩子 | 收官（规则表 30/30；真机 3 行 blocked） |
| **M4 调优闭环** | `skills/asr-ops`：`prepare.py`（候选 profile → host bench → results.tsv）→ `run.py`（约束 + 严格改进 + 对照臂裁决 → promote 补丁 + DECISIONS 行）；profile 不直接改 | 收官（五轮真实棘轮，`docs/OPS.md` §2–§7） |

**LAN LLM 网关**（`gateway/llm_gateway.py`，D-005 / D-028 / D-031）：Python stdlib `ThreadingHTTPServer`，只绑 `127.0.0.1`，设备经 `adb reverse tcp:8765` 访问；API key 只读环境变量 `ZHIPU_CODING_API_KEY`（不读 Claude settings、不入代码）；`/summarize`（glm-5.3）与 `/intent`（glm-5.3-flash，thinking disabled）；`/intent` 输出按不可信处理——闭合 schema（17 个可执行意图 + `none`，白名单参数键与整数 / 范围约束）不过即 502 → 设备 deny；鉴权前不读 body、1 MB 上限、60 s 超时、日志只记元数据。

## 5. 门控与测试（`FEATURES.md` 27 行）

- `verify.py --all` = **20 / 27 passing**（2026-12-07）；7 行 blocked = F-M1-01 / 02、F-M2-01 / 02、F-M3-01 / 02 / 03，**全部是界面 E2E 真机行**。12-04 起在替身机 vivo 上翻绿 3 行（F-S0-02 / 04、F-DEV-01）。
- 测试规模：C++ 47 cases · JVM 10 · 网关 unittest 35 · 棘轮 unittest 40 · 隐私闸 8/8（+11 unittest）· `tools/tests` 49/49。
- 阈值：host 首字 ≤ 1200 ms / final 延迟 ≤ 1500 ms / RTF ≤ 0.5 / zh CER ≤ W3 同模型 + 0.5 = **11.46%**；真机首字 ≤ 1800 / 延迟 ≤ 2200 / RTF ≤ 0.35 / 峰值 RSS ≤ 400 MB；M3 规则 ≥ 90%、LLM schema 100% / 正确率 ≥ 80%。英语不设门（D-021：int8 bilingual 流式模型在英语上不出文本或首 token ≈ 3 s，模型限制非引擎 bug）。
- 两道静态闸：**隐私闸** F-PRIV-01（`tools/privacy_check.py` P1–P8：无音频上传路径、FQN / HttpsURLConnection / WebView 绕过、全名权限、exported / providers、debug 覆盖、`Log.i` 转写检查）；**许可闸** F-SEC-01（注册表全部 A / B 条件档，红名单 0）。

## 6. 实测数字

| 环境 | dictation（W = 900，流式 greedy） | meeting（W = 1000 + paraformer 二次解码） | 延迟 / 资源 |
|---|---|---|---|
| 宿主 Phytium D3000 | FLEURS-300 **11.66%**（去括注 8.57%）；100 句 10.89% | 流式 **11.79%** / 二次解码 **8.83%** | zh6 门控：首字 736 ms / final 208 ms / RTF 0.09 / RSS 213–214 MB（开后处理 ≈337 MB） |
| vivo V2353A（iQOO Z9x，SM6450，12-07 文件级） | **11.58%**（去括注 8.54%）；323 final；句级 RTF **0.155**（p90 0.196）；峰值 RSS 242 MB | 流式 11.70% / 二次解码 **8.79%**；324 final；RTF 0.172；RSS 368 MB | 首字中位 732 / p90 1052 / 最大 2972 ms（与宿主逐值相同）；wait-final 中位 901 / 最大 938 ms；二次解码耗时中位 158 / 最大 324 ms |
| vivo 云端参照（录音机「转文本」，n = 8） | 12.59%（去括注 8.17%） | — | 批处理 13–16 s / 13 s 音频；量不到流式首字 |

- 手机上分段与宿主**逐条相同**（323 个 (clip, utt) 键一致；24 条文本有细微差异 = 线程 / 内核路径的浮点非确定性）；AAC 64 kbps 往返对照臂 11.60% vs 原始 11.66% → 转码影响在噪声内。
- **线程扫描**（30 句，句级 RTF）：vivo 1 线程 0.104 · **2 线程 0.090** · 3 线程 0.096 · 4 线程（profile 现值）0.151 · 6 线程 0.242；绑大核 `taskset f0` 4 线程 0.269、绑小核 `taskset 0f` 4 线程 0.986。宿主 1 线程 0.078 · 2 线程 0.055 · 3 线程 0.052 · 4 线程 0.074 · 6 线程 0.171 · 8 线程 0.203（ABAB 复测排序一致）。CER 不随线程数变 → **`num_threads` 须按设备标定**（D-038 待裁决，未改 profile；目标机 pd2508 = 2 大 + 6 小，未测）。
- 口径提醒：`metric.audio_ms` 是段内时长，句级 RTF 读 `session_end.rtf_overall`（两者差 1.3×）；CER = 配对 L0.5 归一化语料级 CER = Σdist / Σlen(ref)。

## 7. 棘轮五轮（`docs/OPS.md`）

| 轮 | 候选 | 结果 | 处置 |
|---|---|---|---|
| 1 | dictation W = 300 / 500 / 700（30 句） | 18.11 / 19.21 / **15.33%** | promote W 500 → 700（D-032）；热词臂因与 mbs 解码混淆延后（D-033） |
| 2 / 4 | 热词去混淆：mbs 单独 vs greedy vs 加热词 | mbs 单独 −0.84 / −0.21；加热词@1.5 反而 +0.25 / +0.08 | **热词默认永久关闭**（D-033 已结） |
| 3 | meeting W = 700 / 800 / 1000（300 句） | 12.20 / 12.08 / **11.79%** | promote W 800 → 1000（D-034） |
| 4 | dictation W = 900 / 1000（100 句） | 10.89 / 10.84%（噪声内） | promote W 700 → 900，取延迟更低的（D-035） |
| 5 | meeting W = 1000 / 1200 | 11.79 / 11.87%；lat_wait 1182 / 1373 ms | **W 轴穷尽**；延迟纳入门控（D-036） |

三条实证教训：①**切段边界才是 CER 超标的主因**（单 final 子集 10.81% ≈ 整句口径，多 final 子集 17.22%）；②**热词的「增益」是解码方式的混淆效应**——没有对照臂不能归因；③**zh6 单句 + manual EOU 量不到 W 的延迟代价**（度量盲点），第五轮改用 FLEURS 上 wait-final 的真实延迟。

## 8. 决策精选（`DECISIONS.md` D-001…D-039）

- **D-002 方案 A**：单一 C++17 核心 + 三薄壳 + JSONL 事件协议（一份核心一份协议，bench 测的就是产品，host 同核数字可迁移）。
- **D-003**：核心只经 sherpa-onnx **C API 动态链接**（不编 onnxruntime、版本可钉、头文件轻、ABI 稳）。
- **D-006**：端点 = `max(S, W)` 应用层规则，锚在停嘴时刻；算法性 / 处理性延迟分开报。
- **D-007**：二次解码只按 profile 触发（meeting = always，其余 never）——流式 transducer 不输出置信度，不做置信度门控。
- **D-014**：真机构建 = 宿主 clang 10 + NDK r23 sysroot / libc++ 静态 + termux 2.0.3 shared 库，bash 脚本、无 CMake（本机 NDK 工具链仅 x86_64 宿主版）。
- **D-015**：ITN 自写 `core/zh_itn.cpp`（C API 无独立 rule-fst 文本接口）。
- **D-019**：降噪默认关——host 实测 md68 CER 5.03% → 6.19%，且 GTCRN 抹平短停顿导致提前 EOU。
- **D-021**：英语不设门，英语流式模型选型顺延到棘轮后续轮。
- **D-022（待裁决）**：spec §12 CER 门（流式 ≤ 11.46%）在切段口径下 11.79%，差 +0.33；控制器建议 (a) 接受偏差并以「切段口径 ≤ 12.0%」重述门。
- **D-023**：app 用 Java（framework API，无 androidx / Compose），无 gradle / kotlinc：`tools/build_apk.sh` = aapt2 → javac 17（`--release 11`）→ d8 → zip → zipalign → apksigner。
- **D-026 / D-029**：模型按 profile 闭包随 APK 打包，首次启动从 assets 解压；多 profile 取并集。
- **D-027**：PC 形态 IME 适配——逻辑挂 `onStartInput` / `onFinishInput`（`onStartInputView` 不触发），`onEvaluateInputViewShown() = false`。
- **D-030 / D-031**：M3 规则表 TSV + 纯 Java 路由 + `/intent` 闭合 schema + default-deny。
- **D-037**：手机（替身机）只做**文件级**测试（直接喂社区测试语音），不跑界面 E2E（会临时切输入法、占麦克风、弹界面）。
- **D-039**：vivo 录音机转文字在本机全走云端 → 对比表里 vivo 臂标「云端参照」而非「端侧 VASR」。

## 9. 关联研究：手机原生 ASR 对比（`research/phone-asr-20261204/`）

- **阶段 1（12-04，静态只读）**：18 个 APK + 20 个 `.so` 的指纹与反编译，结论见 `01-knowledge.md` §5；REA 与 craft-anything 两个逆向工具当时都不可用（未编译 / rust 版本不符），实际用 aapt2（qemu）+ JADX 1.5.3 + 自写 DEX / ELF 解析。
- **阶段 2（12-07，进行中）**：唯一可行入口 = 录音机「转文本」（UI 自动化：推 `/sdcard/Recordings/Record/ASRTEST-*.m4a` → MediaStore 扫描 → `ACTION_VIEW` → 暂停自动播放 → 点「转文本」→ 导出 TXT → pull）。驱动器 `tools/vivo_recorder_asr.py`（830 行）+ 评分器 `bench/cer_vivo.py`（183 行），35 测试。n=8 初算见 §6；30 → 100 句待手机空闲。
- **手机侧待清理**（收尾义务）：`ASRTEST-*`（8 m4a + 7 txt）、`stay_on_while_plugged_in` 还原 0、媒体音量还原 3。

## 10. 状态、阻塞与下一步

- **状态**：设计 + S0–S7 宿主侧终态；替身机文件级基准收官；最近提交 `2f5f65b`（12-07）。
- **阻塞**：目标机 pd2508 离线（2026-11-30 22:05 起）；手机被用户占用（12-07 11:3x 起）。
- **下一步**：①手机回手 → `vivo_recorder_asr.py prepare/run --limit 30` → `bench/cer_vivo.py` → 扩到 100 句 → `cleanup` + 还原手机；②目标机回线 → 按 `AGENTS.md` 的 device-day 顺序补测（探针 → `verify.py --stage S0/S1` → 推模型 → `tools/e2e_m1/m2/m3.sh` 七臂 → 回填 `docs/DEVICE.md`）；③D-022 / D-038 待裁决。
- **未做**：英语流式模型选型（D-021）；分人默认关（DER 未测）；TTS 不在范围。

## 11. 可复用资产与复盘

**可复用**：无 gradle 的 APK 配方（aapt2 经 qemu）+ 多 profile 闭包打包；Bridge 外观模式（host 可测 + JNI 薄垫片）；DUMP 保护的调试接收器 + 广播 E2E；std-lib 网关（鉴权前不读 body、闭合 schema、元数据日志）；棘轮三件套（results.tsv 为事实源、promote 走补丁不改 profile）；隐私静态闸 P1–P8；SDD 台账模板与「停机—裁决—复活」流程。

**实践复盘**（`PRACTICE-RECORD.md`，四义归因）：

| 归因 | 实例 |
|---|---|
| 假设不成立 | en6 能测英语（实为模型限制 E-15）；宿主有 kotlin / gradle / pytest / cmake（全无）；`JNIEnv` 可跨线程（实为线程局部）；meeting W = 500（实为 800） |
| 设计缺陷 | **brief 自带代码的缺陷占审查 Critical 的多数**——verify.py 闸门 6 项、zh_itn 算法 2 Critical、Android 14+ 麦克风 FGS 授权门禁、INTERNET 权限从未声明（潜伏两个阶段）、LLM 被迫二选一缺 `none` |
| 度量工具不准 | zh6 量不到 W 的延迟代价；热词臂与 mbs 混淆；30 句 CER 样本噪声；「S1 门控 RSS 216 MB」不在任何报告里 |
| 条件变化 | 真机离线整场战役、额度墙两次打断、宿主死机打断两次（盘上验收零损失） |

一句话教训：**计划是论证、spec 是权威、实测是裁判——三者不一致时，先改台账再改代码**，并让每一条文档数字都能指回一个文件。
