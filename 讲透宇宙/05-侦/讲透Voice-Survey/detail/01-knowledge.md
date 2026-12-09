# 01 · 知识分册：语音 agent 栈的机制级结论

> **定位**：把三条线里「调研过、核实过」的语音 agent 知识按栈的层次收拢成可引用的结论。每条带出处（路径相对 `/usr-data/data2/aiplus/`，`SA:` = `speech-asr/`，`RA:` = `realtime-asr-agent/`）与确定性标注：✅ 一手核实（本机实测 / 读过原文）· ⚠️ 二手（官方自测、清单转述）· ⚡ 推断 · ❌ 查无。
> **与总入口的关系**：`aiplus/voice-survey/README.md`（并行会话 09:29 先完成的最省档总汇）给的是「20 层 × 知识 × 仓 × 结论」的横切表；本分册不重复那张表，只把**语音 agent 的核心问题**（端点 / 轮次 / 延迟 / 框架设计 / 运行时事实）讲到机制层。逐仓状态见 `03-repos.md`。
> **设备尺子**（贯穿全篇，✅ 一手）：目标机长城 pd2508 = 飞腾 ARMv8，8 核自研 `CPU part 0x862`（cpu3 / cpu7 大核 2.9 GHz + 6 小核 1.9 GHz），**CPU-only**（无 vendor NPU / OpenCL），Android 16 / Kylin 桌面形态，RAM 12.5 GB，**无 Python 运行时、禁止外放声音**；宿主机 Phytium D3000 与设备**同核**（8 核 2.5 GHz 单簇）→ 宿主 RTF 排名可迁移，绝对值打折（已测包的真机 / 宿主：离线 k≈1.6〔1.3–1.7〕、流式 k≈2.6〔1.9–3.2，含 VAD 开销〕）。出处：`SA:research/03-CANDIDATES.md` §0.2–0.3、`SA:research/SPEECH-MAP.md` R6-3。

## 0. 栈与数据流

```mermaid
flowchart LR
  A[采集<br/>AudioRecord 16k] --> B[前端增强 可选<br/>GTCRN]
  B --> C[VAD<br/>Silero]
  C --> D[端点 / 轮次<br/>静音窗 S + 等待窗 W]
  D --> E[ASR 流式<br/>zipformer bilingual int8]
  E --> F[二次解码 可选<br/>paraformer-zh-small]
  F --> G[后处理<br/>ITN + 标点 + 热词]
  G --> H[LLM 意图 / 摘要<br/>LAN 网关 → coding plan]
  H --> I[TTS 可选<br/>端侧零实测]
  C -. 唤醒 .-> K[KWS zh-en-3M]
  E -. 可选 .-> L[分人 / 声纹<br/>pyannote + CAM++]
```

一句话读法：**听（VAD → 端点 → ASR）这一段有一手实测与定稿选型；说（TTS）与想（LLM）在端侧只有设计参照**——TTS 因禁声零实测，LLM 只经 LAN 网关以文本形式出机。

## 1. 端点与轮次：语音 agent 最核心、也最容易被低估的问题

### 1.1 问题定义（三个时刻、两类延迟）

- 一轮对话要定三个时刻：**开口**（VAD 起段）、**停嘴**（VAD 收段，需回溯）、**提交**（把这句话交给下游）。端点判定 = 决定第三个时刻。书侧结论：turn 检测是**会话能力**而非识别器附赠，停止送音频必须发显式 flush 信号，否则尾部静音裁剪没有边界、末句迟迟不定稿（DR-HOTZ-1，`SA:research/books/deepreads/DR-HOTZ-1.md`；产品侧同症状实证：会议流式末句延迟 3.6–5.2 s，内部回写件 F3）。
- 延迟两分（F6-a，`SA:research/13-NLP-SPEECH-FUSION.md` F6 行 + §5）：**算法性**（端点等待窗 + 模型前瞻 / 帧移累积）与**处理性**（RTF × 段长 + 后处理）分开报，不加法合成。
- **停顿 ≠ 句末**（DR-HB-4 三反例，Handbook p.656）：朗读语料里「长停顿 = 句末」成立，自发语音里句中停顿、不流畅、连句无停顿都会破坏它 → 固定 `min_silence` 是反面教材，停顿时长应按话轮 / 说话人归一化作多特征之一。
- 禁用「人人通话延迟」裸数：G.114 的 <150 ms 是人际通话口径，只作背景尺度（DR-HB-4，p.334–335）。

### 1.2 VAD 机制（Silero，✅ 源码 + 实测）

| 事实 | 读数 / 结论 | 出处 |
|---|---|---|
| 许可 | **MIT**（v4 / v5 / v6 的 LICENSE md5 相同；README 徽章 alt 残留的 "CC BY-NC 4.0" 是陈旧文本） | `SA:research/08-AWESOME-voice-agents-SDS.md` §2.2、`SA:research/licenses.tsv` |
| 模型文件 | `silero_vad.onnx` 0.64 MB（v4，k2 反向重导出，仅 16 k）/ `silero_vad_v5.onnx` 2.31 MB（上游 v5，16k + 8k）/ `silero_vad_v4.onnx` 1.81 MB（上游 v4，未测）；上游已到 v6.x，仓内无预置 | 同上 |
| 速度 / 内存 | 宿主 4 线程 RTF 0.0063–0.0068（v4 重导出）/ 0.0063–0.0066（v5）；峰值 83 / 88 MB；加载 0.028 / 0.111 s → **VAD 不是瓶颈** | 同上、`SA:bench/l0/L0-RTF-REPORT.md` |
| 滞回 | 进阈值 `threshold`（缺省 0.5），出阈值 = `max(threshold − 0.15, 0.01)`；`min_silence` 从「概率 ≤ 负阈值」的首窗起计时。**滞回下限在 Python 绑定 / C API 不可设**，C++ 可执行命令行另有 `--silero-vad-neg-threshold`（`csrc/silero-vad-model-config.cc` L47-50）→ 宿主机 Python 路径可扫的自变量只有 `min_speech` 与 `threshold` | `SA:research/11-livekit-agents-DEEP.md` §7.5、`SA:bench/W3-SELECTION-REPORT.md` §7 |
| 切段差异（v4 vs v5） | zh57：v4 报 6 段 35.4 s，v5 报 8 段 30.1 s；en16：v4 报 4 段 8.7 s，v5 只报 2 段 4.3 s → 同一条音频语音时长最多差 2 倍、**无真值裁判**；按「宁可多送音频给 ASR」v4 重导出更稳，v5 先别换 | `SA:research/08` §2.2–2.3 |
| 出段时序 | 段末 = 出段调用缓冲区尾 − `min_silence_duration`（`csrc/voice-activity-detector.cc` L88 / L114）；段在停嘴判定之后**第一个不含说话窗的 100 ms 块末尾**交出，比停嘴判定窗晚 2–5 个窗（64–160 ms）（`csrc/silero-vad-model.cc` L155–170）。宿主机合成信号 1200 跑 + 按源码写的状态机复刻，末段出块 **1200/1200 相符**（整段序列 1018/1200，不符的 182 跑只差段数，起说侧逻辑未复刻 ⚡） | `SA:research/11` 补记 12（文末 §8.8） |
| 真实「停嘴 → 段到手」 | = 判停滞后（信号相关）+ ⌈档值 / 32 ms⌉ × 32 ms + 64–160 ms；旧三数 0.352 / 0.544 / 0.832 s 只含中间一项再多一个窗、**偏低**。段末相对拼接点的落后量因片段而异（两段中文 204–568 / 548–768 ms；英文片段反而早 336–476 ms）——以上是宿主机合成信号口径，真机未测 | 同上 |
| 自研引擎用法 | 2.0.3 C API 无底层 Silero 接口（spec E-01）→ 走 `SherpaOnnxVoiceActivityDetector`，逐 512 样本窗取 `Detected()`（自带滞回），min_speech / 端点由应用层自管 | `RA:DECISIONS.md` D-013 |

sherpa-onnx 自带的 **endpoint rule 不是等待窗**（`SA:bench/W3-SELECTION-REPORT.md` §5 选件说明 (1)）：只对在线识别器生效且缺省关闭（`enable_endpoint_detection=False`）；信号是解码器尾部连续 blank（40 ms 粒度）；缺省阈 2.4 s / 1.2 s / 话语长 20 s；`is_endpoint` 为真后由应用自己 `reset` 切段；rule1 / rule2 随新语音失效，只有 rule3 不可逆。

### 1.3 端点判定四方案与判级（`SA:research/08` §3.3）

| 方案 | 新增模型 | 能解决 | 解决不了 | 判级 |
|---|---|---|---|---|
| a 纯 VAD 静音时长 | 无 | 实现最简、阈值可调 | 句中停顿会被切；停顿长的人延迟大 | 基线，必做 |
| b VAD + Smart Turn v3.2（音频） | 8 MB int8 ONNX，BSD-2 | 音频里的韵律线索 | 中文误切断率 42.9%（300 ms 口径，⚠️ 二手）；设备侧耗时未测 | **B**，测完再定 |
| c VAD + 离线 ASR + 标点 | 复用已选离线 ASR + ct-transformer 标点 | 文本线索（句子是否完整、有无句末标点） | 要先识别完；很短的段文本线索弱；语种不匹配会幻觉（须语种门控 + 长度比护栏） | **A**（零新增依赖，优先） |
| d 自适应静音 | 同 c | 以句末标点收尾就短静音即切，否则延长 | 同 c | 推荐形态 ⚡（设计推断，未验证） |

- 定稿形态（W3 v0.10）：**端点走应用层规则 = VAD 静音窗 + 独立等待窗；端点模型不立项**（`SA:bench/W3-SELECTION-REPORT.md` §0.7）。
- 自研引擎落地：端点 = `max(S, W)`，锚在停嘴时刻 `t_speech_end`（`RA:DECISIONS.md` D-006）；EOU 原因 ∈ silence / wait / max_utt / manual（`RA:docs/EVAL.md` §3）。
- 改进方向（来自 livekit 对照）：方案 d 应改成「**VAD 阈值固定、只调提交前的等待窗**」——调 VAD 阈值会连带改掉分段边界，识别输入随阈值漂移，CER 对照不干净（`SA:research/11` §5.2 #1）。

### 1.4 livekit/agents 的融合骨架（整仓深读 v1.3，3,459 行）

- **定位**：LiveKit 官方实时语音 agent 框架（`livekit-agents` 1.8.13，服务端 Python）；对本项目是 **C 档（仅设计参照）**——设备无 Python、无可嵌入端侧 SDK、无不连 LiveKit 运行时的纯本地模式（`SA:research/11` §0-1）。
- **端点 = 三类独立信号 + 组合层**，组合规则一句话：**VAD 决定「何时开始等」，STT final 决定「有没有东西可提交并重置等待」，turn detector 只决定「等多久」（`min_delay` 还是 `max_delay`），`START_OF_SPEECH` 一票否决**——没有加权融合（§0-6）。多来源融合的真身是**一个可被反复重置的单一定时器** `_end_of_turn_task`（`voice/audio_recognition.py` L2041-2051）；语义 EOU 模型只做一件事：认为「用户还没说完」时把等待从 `min_delay` 抬到 `max_delay`（L1758-1764）。
- **时间锚回溯**：`speech_end_time = now − silence_duration − inference_duration`（L1562-1563）；等待量 `extra_sleep = endpointing_delay + (last_speaking_time − now)`（L1891-1893）→ **提交延迟 = max(等待窗, 静音窗 + 识别最终结果耗时)**，慢 ASR 不多付等待窗；到点没转写不提交（L1902-1904，"A later final transcript will re-enter EOT detection."）。⚠️ 这条 max 式是全线被纠正过最多的一处：工人稿、主会话稿、审查回执三方曾同错写成串行相加（`SA:research/11` v1.2 勘误、`SA:research/13` §5）。
- **延迟基线（默认值推算 ⚡，无实测；引用必须标口径）**：开箱缺省（核心 VAD `min_silence` 0.25 s + 音频 EOT 流式检测器 `min_delay` 0.3 s）提交 ≈ **0.55 s**；显式插件 silero（0.55 s）+ 同一 `min_delay` ≈ **0.85 s**；legacy 文本 EOU（`min_delay` 0.5 s）≈ **1.05 s**，VAD 换回 0.25 s 则 ≈ **0.75 s**；判「没说完」等 `max_delay` 2.5 s（流式）/ 3.0 s（legacy）（§0-7）。
- **VAD 状态机**：32 ms 窗逐窗推理；进 0.5 / 出 0.35；`min_speech` 0.05 s；`min_silence` 0.25 s（核心）/ 0.55 s（插件）；回带 0.5 s。sherpa-onnx 的 Silero 同为双阈值滞回且缺省公式逐字相同；两边真正的差异是 `min_speech`（本项目 bench 0.25 vs livekit 0.05）、灰区窗计时语义、回带长度（§0-8、§5.1）。
- **端侧最小栈可保留的骨架**（§4.3.5，规则表 R1–R12）：迟滞判语音（R1）· 端点是可重置的定时器而不是 VAD 事件即判（R3）· 时间锚回溯（R4）· 再开口即取消并续段（R5）· 无转写不提交（R6）· 外部信号走硬 flush（R7，`VADStream.flush()` 契约）· 段长上限（R9）· 推理滞后自监控（R10）→ 归结为 **三态（IDLE / SPEAKING / PENDING）六转移一个 deadline**。对照总表 A 3 / B 6 / C 3：可直接搬的是端点融合骨架、延迟公式、回带缓冲设计；不适用的是 barge-in（本项目禁外放）、`stream_pacer`、云端重试参数。
- **可借的架构四件 + 要警惕一件**（§0-5）：输入拉 / 输出推 + 职责链；一句回复 = 一个 `SpeechHandle` + 三个 future + 单活跃生成调度；误打断「先暂停、静音 2 s 内没成回合就续播」；分段接力。**警惕：全管线 `Chan` 无界、无背压**——端侧 ASR 的 RTF 一旦 ≥ 1 会无限积压音频帧。
- **许可红线**（`MODEL_LICENSE`，113 行逐条读过）：turn-detector 权重只能随 LiveKit Agents 框架用、不得单独或与其它框架用（L7-9 / L46-48）；**连「用模型输出训练或改进其它模型」也禁止**（L48-51）；衍生作品仍算 LiveKit Model（L31-36）；下载即同意（L11-14）；可单方终止（L96-101）→ 端点模型不立项的三条理由 = 许可 / 体积（本地 v1-mini ≈450 MB RSS，docstring 自述）/ 运行时（Python `>=3.10,<3.16`）。
- **指标口径**：livekit `e2e_latency` = 本轮回答起播 − 上一轮用户停嘴（含 LLM / TTS / 起播），≠ B1 的 `e2e_final_ms`（= `ttf_final_ms`）——**同名异义，不可互引**；可搬的是「全部延迟量锚在回溯后的停嘴时刻、锚失效整轮判无效」；框架自带指标算不出 STT RTF（流式 `STTMetrics.duration` 恒 0.0）。
- **规模与活跃度**（供「值不值得跟」判断）：核心包 249 文件 / 88,302 行；4,547 次提交（首提交 2023-10-19）；`livekit-plugins/` 87 个插件目录；近 30 天 234 次提交；DeepWiki 快照（44 页）内部不同步，只当地图。
- 知识产物：图谱 3237 节点 / 7202 边 / 20 层 / 18 步（全量档）+ ONBOARDING + explain 12，归档 `work4ai/讲透宇宙/02-透/讲透livekit-agents/`。

### 1.5 huggingface/speech-to-speech 的抢跑轮次（整仓深读，1,040 行）

- **定位**：HF 官方「本机全离线级联」参考仓（STT → LLM → TTS；26 条后端静态注册表 + 四能力位 + 6 线程管线）；对本项目 = **D 档**，价值全在设计参照与许可红线（`SA:research/12-hf-speech-to-speech-DEEP.md` §0-1）。
- **管线真相**：每 stage 一线程 + 无界队列无背压 + 五道丢帧闸（丢整段工作不丢音频帧）；`should_listen` **只有 set 没有 clear** → 默认全双工，播放中开口即打断——本项目禁外放，该场景不适用（§0-4）。
- **抢跑轮次（本仓最值钱的设计）**：单游标 `(turn_id, revision)` + 两阶段重开（VAD 触发只登记候选，有效语音 192 ms 才确认 rev+1）+ 宽限闸三件套（`start_reopen_grace` / `is_latest_after_reopen_grace` / `commit_if_latest_after_reopen_grace`）+ 软打断（revision 进位）与硬打断（generation+1 清队）分离（§0-5）。续说门限迟滞 192 ms < 新轮门限 384 ms → 单次 VAD 误触发不会作废进行中的解码（§0-8）。
- **借 1**：宽限是「放行闸」不是「起算闸」——终稿一到立即起算解码，UI 定稿在 deadline 由定时器放行，等待窗与处理重叠而非串行（与 livekit 的 max 式互证）。
- **借 3（延迟账本）**：每轮 `{vad_decision_s, hold_s, e2e_s}` 且**声明不可加**（"Server timings, not an additive breakdown"）。
- **警 2（抢跑的代价）**：重开即整段重转写、实时转写累积整段重解码 O(n²)——GPU 上便宜，飞腾 CPU 上每次重开多付「段长 × RTF」；端侧正确姿势 = **流式解码器保持状态续解，只重跑文本后处理** ⚡。
- **警 3（实验纪律）**：默认值不可直引——VAD 前滚 handler 签名 30 ms vs CLI 500 ms vs 迭代器三轨并存；仓内 RTF 定义方向与本项目相反（音频 ÷ 推理）→ 引其速度数先取倒数。
- **端侧化三态评估 46 项：A 18 / B 15 / C 13**——A 档全是语义与数据模型（轮次状态机、注册表、端点分工、TTS 输出契约、延迟账本）；B 档全因绑 Python 线程 / 队列 / 反射；C 档全因联网 / 远端 / 本项目没有的场景。
- 知识产物：图谱 995 节点 / 1903 边 / 12 层 / 14 步 + ONBOARDING + explain 12，归档 `02-透/讲透speech-to-speech/`。

### 1.6 延迟读数（全部宿主机、1× 实时节流喂入；**真机未测**）

| 量 | 读数 | 口径与出处 |
|---|---|---|
| 首字（B1-A，13 流式候选 × 3 端点档） | zh6 臂 partial **736–1236 ms**（7 包 ≤873，例外 x-asr-480ms 1236）；fin@300 **1423–1555 ms**（最快 zh-14M 1423）；bilingual-mobile partial 818 / fin@300 1455 | `SA:bench/b1/B1-LATENCY.md` 表 1 分臂列；fin@500 / 800 由素材停顿结构决定，不用于区分候选；RTF 只代表稳态吞吐，不能从 RTF 推首字 |
| 停嘴 → 提交（B1B，独立等待窗臂，100 ms 块量化） | 中文 5 个非 red 流式候选，W = 300 / 500 / 800 ms：bilingual-mobile **300 / 500 / 900**、zh-14M 400 / 600 / 800、streaming-paraformer 300 / 500 / 800、multi-zh-hans-int8 302 / 600 / 800、x-asr-480ms 400 / 500 / 800；慢解码候选在 W = 300 够不到（nemotron-3.5 573 ms） | `SA:bench/b1/B1-WAITWIN.md` 表 1；同格 100 ms 级差异是量化噪声不是候选差异；**不用于排序** |
| 静音窗臂 vs 等待窗臂 | @500 zh6 同 11 包：A 臂（VAD 静音窗）675–2081 ms vs B 臂（等待窗）500–606 ms | 同上；两臂的档是两个旋钮，`sil` / `asr` 不可跨臂比 |
| 本项目端点预算 | 0.50–0.63 s（max 式下的算术外推 ⚡，未测） | `SA:research/11` §5.1 / §5.2、`SA:research/13` §5 |
| 自研引擎实测 | zh6 门控：首字 736 ms / final 延迟 208 ms / RTF 0.09；vivo 文件级：首字中位 732 ms、wait-final 延迟中位 901 ms、句级 RTF 0.155 | `RA:docs/EVAL.md` §4、`RA:docs/DEVICE.md` 替身机节 |

读数纪律（`SA:bench/W3-SELECTION-REPORT.md` §7）：跨候选比较只用分臂列（zh6 / en6），汇总列不可跨候选比；`ttf_*` 是观测值、`proc_ms` 是处理分量换算，两列分开报；真机首字测法两条口径已钉——①每回合记停嘴真值时刻，所有延迟从它起算，锚失效判无效；②分臂列优先。

### 1.7 自研引擎里端点等待窗的取舍（棘轮五轮的实证）

- 等待窗 W 越长，切句越少、CER 越低，但算法性 EOU 延迟等量增加：dictation W 500 → 700（30 句 19.21% → 15.33%）→ 900（100 句 11.31% → 10.89%）；meeting W 800 → 1000（300 句 12.08% → **11.79%**）；W = 1200 不再降（11.87%）且 lat_wait 1373 ms → **W 轴已穷尽**（`RA:docs/OPS.md` §6、`RA:DECISIONS.md` D-032 / D-034 / D-035 / D-036）。
- W = 300 反而优于 W = 500（30 句 18.11% vs 19.21%，非单调）→ 30 句样本只能看趋势，300 句才是口径（`RA:PRACTICE-RECORD.md` 八问 3）。
- **切段口径 ≠ 整句口径**：FLEURS-300 里 45 句被 VAD / max_utt（15 s）切成多 final；单 final 子集流式 10.81% ≈ W3 整句口径 10.96%，多 final 子集 17.22% → spec §12 CER 门（11.46%）差 +0.33 的本质是口径差（`RA:DECISIONS.md` D-007 / D-022）。
- 度量盲点：zh6 是单句 + manual EOU，量不到 W 的延迟代价 → 第五轮把 FLEURS 上 wait-final 的真实延迟纳入门控（`lat_wait_ms` ≤ 1500，D-036）。

### 1.8 明确不做的事与理由

| 不做 | 理由 | 出处 |
|---|---|---|
| 端点模型（LiveKit turn-detector / Smart Turn 默认开启） | 许可（只能随框架用、输出也不得用于训练其它模型）/ 体积 ≈450 MB RSS / 运行时需 Python；Smart Turn v3.2 权重许可 ❌ 未核，是唯一可上端的模型件但要过三附加条件（Whisper log-mel 前处理 C++ 重写、模型随包离线、许可核实） | `SA:research/11` §5.4、`SA:research/12` §5.2 / §5.4 |
| NNAPI / NPU | 三层堵死：平台层无 vendor 加速（HAL 只有 AOSP sample driver = CPU 参考实现）/ termux 包编译期 `__ANDROID_API__=24` → OR T 运行时 fallback / 实测 nnapi 臂 RTF 0.043 与 CPU 臂逐字相同 | `SA:research/SPEECH-MAP.md` R6-3、`SA:research/04-FRONTIER-INCREMENT.md` §8 |
| LLM 纠错 / 音系规则纠错 / n-gram 重打分 | 用户裁定 LLM 纠错移出端侧候选；X-NLP-1 音系占比 2.9–14.9% 全不达 15% 线（错误是词汇性同音层，「它→他」头名）；X-NLP-2 字 4-gram 重排两集均劣化（4.13→4.62、3.08→5.00）——判负的是**句级候选重排**；解码级 n-best / lattice 重打分未测（X-NLP-5 候选待裁决） | `SA:research/13` §2 F1 / F2 |
| 语音 Agent 框架层整体引入 | 46 框架 = 30 CPython / 10 Node / 6 Rust，README 均无 Android 构建说明；设备无 Python | `SA:research/08` §6.4 |
| OpenAI Realtime API | 不是智谱 coding plan，触 LLM 红线；只作文档层对照（本地有 9 个 openai-realtime-* 仓） | `SA:research/SPEECH-MAP.md` §1.6 |
| 流式 TTS | sherpa-onnx 2.0.3 没有流式 / 在线 TTS（`OnlineTts*` 为空；C API 头 0 条 Online / Streaming Tts 声明），只有离线 + 回调式增量出音 | `SA:research/SPEECH-MAP.md` R6-4 |

### 1.9 端点评测的指标与素材

- **指标六件套**（DR-HB-4，F6-b）：非语音帧占比 / 切音与误触发分列（代价不对称，切音不可恢复）/ 起点、终点分报 / 事件级单列句末漏检 / 非预切条件（预切会测不出 VAD）/ VAD 开关两臂同报 CER 与 RTF。听写线场景只取两类半：complete（该切）、incomplete（停顿再说，不该切）、背景人声（不该当作用户）；列 = 过早切段率 / 漏切段延时 / 背景人声误触发率（`SA:research/08` §11.3）。
- **素材**：Easy-Turn-Testset（`ASLP-lab`，apache-2.0）全中文 800 条四状态轮次判定集——complete 300 / incomplete 300 / backchannel 100 / wait 100，真实合成各半，0.734 h，约 145 MB，音频已落盘（800/800 sha256 核过）；标签是片段级不是时间点级；incomplete 的一半是合成音频，真实的 150 条才是硬骨头（`SA:research/08` §11.3、§12.2）。
- **参照数**：Smart Turn **V2** 在该测试集上 complete 78.67% / incomplete 62%（Easy Turn 作者、单张 RTX 4090，⚠️），V3.2 无公开数；ru-speech-bench：Smart Turn v3.2 在无 AVX2 至强 4 线程推理中位 109.4 ms（p95 126.2）+ 梅尔特征提取 61.5 ms，8 线程反而更慢（`SA:research/08` §10.3）。
- 评测四层分开报、不合成总分（用户结果 / 交互质量 / 部件质量 / 安全与信任）；听写线记分卡 8 项里本项目只 1 项 ✅（归一化 CER），语义错误率 / 标点格式 / 首字定稿时延成本最低先补（`SA:research/08` §10.3、`SA:bench/TRG-L-TEMPLATE.md`）。

## 2. ASR：运行时与模型事实

### 2.1 sherpa-onnx 2.0.3 API 事实（✅ `inspect.signature` + 真模型实测；`__doc__` 的 Args 是通用模板不可信）

- 工厂：离线 `OfflineRecognizer.from_*` **20 个**（sense_voice / paraformer / qwen3_asr / funasr_nano / fire_red_asr / fire_red_asr_ctc / whisper / moonshine / moonshine_v2 / transducer / nemo_canary / nemo_ctc / dolphin_ctc / zipformer_ctc / wenet_ctc / telespeech_ctc / tdnn_ctc / omnilingual_asr_ctc / medasr_ctc / cohere_transcribe）；流式 `OnlineRecognizer.from_*` **6 个**（transducer / paraformer / nemo_ctc / zipformer2_ctc / wenet_ctc / t_one_ctc）；**没有 `from_nemotron_*`**（Nemotron 流式包以 transducer 形态进）。所有 `from_*` 吃路径字符串；pybind 配置类无参构造后逐个 `setattr`（`SA:research/03` §0.1）。
- **C++ 层初始化失败直接 abort 进程（rc=255），Python 的 try/except 接不住** → 自动探测必须先做文件结构判断，不能挨个工厂试。
- NeMo 导出的 transducer / TDT 包（encoder / decoder / joiner.int8.onnx）**必须 `model_type='nemo_transducer'`**：通用 transducer 工厂从 decoder 元数据读 `vocab_size`，NeMo 写在 encoder 元数据 → 否则 `InitDecoder:303` abort。纯英文模型在中文音频上**空输出**（parakeet-tdt-0.6b-v3 的 zh6 即如此）。
- **LLM 型 ASR（Qwen3-ASR-0.6B、funasr-nano）整段送入有 `max_total_len` 上限**：57 秒直接吐空（峰值 4 GB）→ 长音频必须 VAD 分段（`--vad silero` 口径 RTF 0.14–0.17，峰值 1.9–2.3 GB）。
- 包布局：moonshine 新包（2026-02-27）是 `.ort` → `from_moonshine_v2`；单文件包 stem 都是 `model` / `model.int8`；qwen3-asr 分词器是目录 `tokenizer/`，funasr-nano 是 `Qwen3-0.6B/`；sense-voice-funasr-nano 走 `from_sense_voice`。
- 模型包 release tag：ASR + VAD 都在 `asr-models`（**501 个资产**）；分人 = `speaker-segmentation-models`；声纹 = **`speaker-recongition-models`（上游拼写）**；标点 = `punctuation-models`；降噪 = `speech-enhancement-models`。**不存在** `speaker-models`、`speech-denoiser-models`、HF `csukuangfj/sherpa-onnx-gtcrn`。加速器专用件只有 RK35xx / Ascend / QNN——**没有飞腾**（`SA:research/03` §1）。
- 热词能力只有 transducer 系的 `hotwords_file` / `hotwords_score` 与 Qwen3-ASR / funasr-nano 的 `hotwords=`；**Paraformer 离线工厂没有热词入口**（SeACo 未导出，asr-models 里无任何 `seaco` / `hotword` 包）。
- VAD 细节：`SileroVadModelConfig` / `TenVadModelConfig` 没有 threads / provider / debug（都在 `VadModelConfig`）；**`pop()` 返回 None——先读 `vad.front` 再 `pop()`**；`accept_waveform(samples)` 不带采样率。分人：`OfflineSpeakerDiarization.process(samples)` 不带采样率，结果对象不可迭代（`.num_speakers` / `.num_segments`）。
- 真机 CLI harness（🪙 选型阶段不必先写 App）：termux `android-aarch64-termux-shared` 包 = 18 个 bionic CLI（整包 22 个，多出的 4 个含 `sherpa-onnx-offline-tts`），在设备 `/data/local/tmp` 直跑（`LD_LIBRARY_PATH=$R/lib`），**必须配 termux 自带 `libc++_shared.so`**（termux 包 libc++ v30，NDK 版缺 `__ndk1::__hash_memory`）；CLI 只认 `--x=y`；mksh 整数 32 位（纳秒相减溢出）。

### 2.2 速度（✅ 宿主 Phytium D3000 4 线程；真机 pd2508）

- **宿主 RTF 梯队**（zh6 口径**摘录**，非全榜；L0 清单 71 行〔ASR 50 + 配套件 17 + 测试音频 4〕，结果 77 行：75 OK / 2 FAIL）：paraformer-zh-small **0.013** < zh-wenet-aishell2 0.019 < zipformer-en-libriheavy-small 0.021 < moonshine-tiny-en 0.023 < paraformer-zh-int8-2025 0.024 < SenseVoice 三版 **0.031**（6 秒峰值 536–615 MB）< dolphin-base 0.034 < moonshine-base-zh 0.052 < omnilingual-300M 0.14 / funasr-nano 0.15 < qwen3-asr-0.6B 0.21 < nemotron-3.5 streaming 0.26 < fire-red-asr-large 0.74 < whisper-medium-aishell 0.85（`SA:bench/l0/L0-RTF-REPORT.md`）。注意 nemo-parakeet-tdt-0.6b-v3 是**纯英文模型，zh6 空输出**（en6 0.072），不入中文梯队——旧台账曾照抄成「中文 0.075」。
- **真机 RTF**（4 线程 / 不绑核 / zh6）：zh-small **0.017**（231 MB）· zh-wenet-aishell2 0.031 · trilingual 0.043（393 MB）· paraformer-zh-2023 0.052（430 MB）· sense-voice-2024 0.053（498 MB）· zipformer-ctc-zh 0.076（1518 MB）· whisper-small 0.394（1090 MB）· fire-red-asr2-ctc 0.443（1908 MB）；真机结果 495 行 OK / 0 FAIL（`SA:bench/l0/L0-DEVICE-REPORT.md`）。
- **核与线程**：绑大核（cpu3 / cpu7）与不绑定持平；只绑小核慢约 1.45×；**线程开满核数反而慢近一倍**（小核 6 线程 0.13 vs 4 线程 0.08——ORT 线程自旋等待）→「线程 ≤ 核数 − 1」；熄屏下满频跑、无需改电源设置（`SA:research/03` §0.2）。**后续修正（12-07，vivo 与宿主各 30 句 + ABAB 复测）：默认 4 线程在两台机器上都不是最优，2–3 线程更省 30–40%**——vivo 2 线程 0.090 < 3 线程 0.096 < 1 线程 0.104 < 4 线程 0.151 < 6 线程 0.242；宿主 3 线程 0.052 / 2 线程 0.055 < 4 线程 0.074；绑大核反而更差（`RA:DECISIONS.md` D-038，待裁决）。
- **长音频内存放大**：telespeech-ctc 57 秒峰值 5.9 GB（6 秒 0.9 GB）、zipformer-ctc-zh 2.5 GB → 长音频一律 VAD 分段。FAIL 2 条 = x-asr 离线包（上游 Reshape 导出缺陷）。
- 辅助件：Silero VAD 0.006 / Ten-VAD 0.009 · GTCRN 0.08（0.54 MB）· CAM++ 声纹 0.014 · 分人 pyannote-seg + CAM++ 0.06–0.11。

### 2.3 精度与口径（L0.5；法定口径 = 中文去括注）

- **中文离线**：zipformer-ctc-zh **3.97** / paraformer-trilingual 4.06 / paraformer-zh-2023 4.17 / SenseVoice-2024 4.55（英 6.10）/ zipformer-ctc-small-zh 4.56；**英文**：parakeet-unified-en-0.6b **3.48** ± 0.20 / canary 4.52 / parakeet-tdt-0.6b-v3 5.08 / fast-conformer 5.88 ≈ SenseVoice-2024 6.10（whisper-small 5.00 属 slow 档、仅前 100 句 / 集，与 fast 档不可直接比）；**流式** x-asr-480ms 中文合并 9.16（fleurs_zh 5.93 / md68 20.72）、英文 FLEURS 10.34（`SA:bench/l05/L05-ACCURACY.md` §0、`L05-REPORT-noparen.md`）。> 注：W3 选型表用的是**公共子集**（每集前 100 句）口径，x-asr-480ms 英文为 9.55 / 9.96——引用时写明子集还是全量。
- 口径纪律：FLEURS zh 有 46 句参考带「音译名 (Latin)」括注而录音不读，默认口径把中文模型低估约 2.5 分 → noparen 为法定口径；`[SPK]` / `[FIL]` 标签先剥再算；跨源读数必须带口径标签（default / noparen / nfkc_only / keep_punct / lower_en + 数据集名）；英文榜的杀手是 NFKC 折叠（libri ρ=0.51 / fleurs_en 0.78），libri 三变体 top-3 全换血（X-NLP-3，`SA:bench/nlp/XNLP-REPORT.md`）。
- **繁简口径误差**：whisper-small 在 fleurs_zh 的替换 53.9% 是繁简对，只对 hyp 做字级 t2s 后 CER 19.41% → 9.53%（md68 17.73% → 11.89%）；L05 / W3 的 whisper 系中文行未按 t2s 刷新（待裁决，`SA:research/13` §0.1 S5 行）。
- **int8 的收益只写「体积」不写「速度」**：L0.5 只有 int8、无 fp32 对照；「无 SIMD 时 8-bit 仍提速」是同名异义（DR-YD-b）。
- 公开数只借表不借数：各家自测表口径不可横比（同一 Whisper-large-v3 在三张表里 AISHELL-1 是 5.14 / 4.72 / —）；公开 CPU 速度数没有一条出自 Android / 树莓派 / 本项目机器（`SA:research/05-PUBLIC-BASELINES.md` §0）。

### 2.4 LLM 型 ASR 与语音对话模型

- Qwen3-ASR-0.6B（约 0.8B = Qwen3-0.6B + projector + AuT encoder 180M）：官方效率数字**全部是 GPU**，无 CPU RTF / 内存数字；单次推理上限 1200 s；流式只走 vLLM。本项目实测宿主 0.208（VAD 分段 0.213）、真机 0.349、峰值 1853 MB → 侦听哨。Fun-ASR-Nano-2512（800M）：官方 CLI **拒绝总长 > 60 s**；**`keywords` 不是热词**（官方自述加「开放时间」没能纠正「开饭时间」）；**fp16 不安全**（adaptor 输出幅度大，须 bf16 / fp32）（`SA:research/04` §1）。
- 0.6B 以下无可 ONNX 化上端的 LLM-ASR（❌ 查无）；两家官方都没有 LLM-ASR 的 ONNX 导出件，sherpa-onnx 的两个 int8 包都是**第三方导出**。
- FunASR 官方 llama.cpp 运行时（`runtime/llamacpp/`，release `runtime-llamacpp-v0.2.6`）：自包含 C++ 单文件二进制 + 内置 ggml FSMN-VAD；**没有 Android 构建件**；官方 CPU 8 线程基准（机型未披露 ⚠️）：SenseVoiceSmall ~20× 实时、Paraformer ~21×、whisper.cpp small 4.6×（`SA:research/04` §2）。
- 端到端语音对话模型不进主线（体量 / 运行时 / 延迟口径三条硬约束）；**Qwen-Audio-3.1-Realtime、Qwen3.5-Omni 都是 API 产品、无开放权重**（HF / ModelScope / GitHub 三处查无）；pyannote Precision-3 / Live-1 同为商用（开源只有 community-1，CC-BY-4.0，离线）（`SA:research/02-CLAIMS-DEEP.md` §2.1–§2.3）。

### 2.5 热词（三处互相印证的「反直觉」）

- sherpa-onnx：热词只作用于流式 transducer 路径，且**必须 `modified_beam_search`**（greedy 不吃热词；C API 有逐 stream 热词 `CreateOnlineStreamWithHotwords`）（`RA:DECISIONS.md` D-016）。
- 自研引擎棘轮去混淆：热词臂的「增益」其实是 **mbs 解码效应**（mbs 单独 −0.84 / −0.21，加热词@1.5 反而 +0.25 / +0.08）→ 热词默认**永久关闭**；mbs 作默认亦无稳定收益（D-033）。
- 产品侧（内部项目）：SeACo 热词在端侧已落地但只有静态文件入口（会话级无热词参数），准确率 / RTF 零实测——「能跑」≠「有效」。

### 2.6 第二运行时（主运行时 sherpa-onnx 不动）

| 候选 | 判级 | 状态 |
|---|---|---|
| audio.cpp（0xShug0，ggml 纯 C++，覆盖 Fun-ASR / SenseVoice / Qwen3-ASR 的 GGUF） | B | README 无 Android / NDK 构建说明 → NDK 可构建性待验（F-T1，半天级） |
| transcribe.cpp 运行时（16 家族单一 C++ 引擎，MIT） | B（Fun-ASR-Nano 模型 A） | 同上 |
| sherpa-ncnn 2.1.15 | A（备选） | 有预编译包，未测 |
| vosk-api | A（待测） | 42M / Apache-2.0；中文小模型 CER 未测 |
| NVIDIA/NeMo-Speech.cpp | 未评估 | 本地有 understand 图谱（1037n / 1513e）+ explain 12；speech-asr 的第二运行时清单（`SA:research/08` §7.2）没有列它 → **建议补评**（本汇总新识别的缺口） |

## 3. 语音 Agent 框架层：横向对照

| 框架 | 形态 | 本地知识 | 对本项目的结论 |
|---|---|---|---|
| livekit/agents 1.8.13 | Python 服务端；worker → job → 推理子进程池；RoomIO 接 LiveKit 房间 | 整仓深读 3,459 行 + 图谱 3237n + ONBOARDING + explain 12 | 不引入；借端点骨架 / 延迟公式 / 回带缓冲；端点模型许可红线 |
| huggingface/speech-to-speech 1.0.0 | Python 本机级联；26 后端注册表；另有 OpenAI Realtime 兼容服务 | 整仓深读 1,040 行 + 图谱 995n + ONBOARDING + explain 12 | 不引入；借抢跑轮次 / 宽限闸 / 延迟账本；OmniVoice 权重 CC-BY-NC |
| pipecat-ai（org 15 仓） | Python 实时语音 agent 框架；Smart Turn、RTVI 协议、flows、esp32、voice-ui-kit | DeepWiki 14 仓（组 README 记 465 页）+ repo-docs 1 | 不引入；Smart Turn v3.2 是端点方案 b 候选（B）；只抄 provider 隔离 |
| TEN-framework（3 仓） | 框架 + ten-vad + ten-turn-detection | DeepWiki 3 仓 126 页 | 框架判 D；ten-vad 备选（技术 A / 许可附条件）；ten-turn-detection 判 D |
| OpenAI Realtime（本地 9 仓） | 云 API 及示例 | 克隆 | 触 LLM 红线，仅文档层对照 |
| Open-LLM-VTuber | 本地语音助手（Live2D 交互） | 图谱 445n / 851e + ONBOARDING + explain 6（02-透） | 语音研究线未判级（本汇总新识别的待评项） |

清单层结论：46 框架 = 30 CPython / 10 Node / 6 Rust，无 Android 构建说明；许可红线 9 仓（GPL / AGPL / SUL / PolyForm Noncommercial / 无 LICENSE）；值得抄的三件事 = 端点判定三种工程化做法（语义 EOU 模型 / VAD 静音判停 / 文本规则判停）、provider 隔离、许可分层声明（`SA:research/08` §6.4）。语音 Agent 安全约束：**语音通道不得充当审批通道**（删除 / 发送 / 付款 / 改配置一律屏幕显式确认；`SA:research/08` §9.3、§10.3）——自研引擎 M3 的 default-deny + 闭合 schema 是这条约束的落地（`RA:DECISIONS.md` D-011 / D-031）。

## 4. 前端、说话人、后处理、TTS（要点）

- **前端增强**：降噪工厂三槽 gtcrn / dpdfnet / voxlock（白名单按图结构注册，外部 ONNX 不能直接喂）；GTCRN 48.2K 参数 / 33.0 MMACs / 0.54 MB，流式 RTF 0.098；速度序 gtcrn_simple 0.0979 < dpdfnet_baseline 0.1101 < dpdfnet2 0.2366 < dpdfnet8 0.5848；VoxLock（目标说话人提取）0.3318、峰值 279 MB → 算力超预算 2 倍。**增强可能害 ASR**：引擎实测 md68 开降噪 CER 5.03% → 6.19%，且 GTCRN 抹平 ≤320 ms 停顿 → VAD 判静音 → 提前 EOU（`RA:DECISIONS.md` D-019）；书侧三锚（Handbook p.667 / p.668 / p.938：识别器偏爱线性处理、为人耳的增强未必帮 ASR、开关增强的识别率「关键但未报告」）；生成式增强「好听但改字」（RE-USE 卡：UniSE 字符准确率 76.54 → 54.82）。SNR 七档口径（clean / 20 / 15 / 10 / 5 / 0 / −5 dB）已定未测；数字加噪合法但属 CLEAN-REF 曲线、Lombard 效应不在其中（`SA:research/13` F8）。
- **说话人 / 分人**：pyannote-segmentation-3.0（MIT，7 MB）+ CAM++（宿主 RTF 0.057 / 0.107）；声纹四件 CAM++ 0.0137 ≅ Titanet 0.0138 < wespeaker / eres2net 0.038；验证口径 = EER + minDCF + DET（权重 0.1 / 0.99，随数报注册 / 测试时长·信道·语言）；DER 定义 Handbook 查无、GME 2011 有（Eq 42.1，NIST collar 250 ms）；reverb-diarization v1 / v2 许可 red（连输出都受限）。产品侧教训：**K 偏小是灾难**（K=2 时 DER 49.24%，K=4 时 1.98%），官方 sherpa-onnx 2.0.1 流水线在难语料上会把 129 s 整段吸进别的簇（DER 30.04% vs MNN 移植版 15.04%）。
- **后处理**：中文标点 = punct-ct-transformer（int8 75.5 MB，离线 RTF 0.0002；sherpa 胶水会在 ASCII 标点两侧插空格 → 需 `collapse_ascii_spaces`）；**无流式中文标点**（online-punct-en 仅英文）；C API 无独立 rule-fst 文本 ITN → 自写保守中文 ITN（数字串须含零 / 四字 + 年 / 服务号；审查曾抓出「乱七八糟→乱78糟」类 Critical）；ITN 与标点耗时（host 约 25–30 ms）计入 `process_ms`、不计入 `final_latency_ms`。
- **TTS**：端侧零实测（禁声，评价只做 ASR 回环 CER、不做 MOS）；sherpa 7 个 TTS 工厂（vits / kokoro / matcha / kitten / zipvoice / supertonic / pocket），判 A 的 6 条全在 TTS（eSpeak-NG / KittenTTS / Kokoro-82M / MeloTTS / Supertonic 3 / ZipVoice），但「宽松 + 中英 + sherpa 现成」一手核对后只剩 Kokoro-82M 与 MeloTTS；RPi4 速度序 vits-zh-aishell3 0.156 > vits-piper-en 0.357 > matcha-icefall-zh-baker 0.391 ≫ vits-melo-tts-zh_en 2.518 > kokoro-multi-lang-v1_0 3.191（⚠️ sherpa 官方表，4 线程）→ 有名的两只在小核上不实时。ZipVoice 权重 CC-BY-NC（训练数据 Emilia 所限）；CosyVoice 3.0 判 B（纯 PyTorch）。相邻层另有已验证配方：GPT-SoVITS 在节点 13 宿主机 CPU 合成出中文 wav（弹药库 verify-04，见 `voice-survey/README.md` §2.5）。

## 5. 手机厂商语音栈（静态只读分析得到的机制级结论）

来源：`RA:research/phone-asr-20261204/REPORT.md`（阶段 1，12-04：对一台 Android 14 商用手机〔Qualcomm SM6450：4×A510 1.8 GHz + 4×A78 2.2 GHz〕的系统语音相关 APK 与原生库做 Manifest / DEX / ELF 指纹与反编译分析）与阶段 2（12-07）的 `notes/recorder-transcribe-flow.md`、`REPORT-PHASE2.md`。**厂商私有组件的包名、类名、库名与端点不进公开版**（只留在私有版 `_private/internal-notes.md`），下面只写可迁移的结论。

1. **标准接口缺位**：该机型没有任何包实现 Android 标准 `android.speech.RecognitionService`（`voice_recognition_service` 为空）→ 系统 `SpeechRecognizer` 路径不可行；系统语音能力全部走厂商私有 Binder 接口，受签名级权限保护，第三方不可绑。
2. **端侧引擎存在，但按机型白名单下发**：厂商有一个自研的端侧离线 ASR 底座（ONNX Runtime 上的 RNN-T 系引擎，权重不随 APK 打包、按需下载）；录音转写是否走端侧由机型白名单决定——测试机型不在名单 → 录音机「转文字」**全走厂商云端**（有每周配额）。
3. **默认链路是云优先**：系统语音助手、语音输入、翻译、电话秘书等默认都是「本地 VAD + 压缩上传 → 厂商云端 WebSocket ASR」，离线只是委托给上面那个底座。
4. **输入法分化**：一家输入法定制版内置真·端侧小引擎（约 9 MB 原生库 + 按需下载的约 30 MB 离线包）；另一家 APK 内没有端侧 ASR 推理库，默认云端、离线引擎靠运行期下载。
5. **芯片厂商的预留能力未必可用**：SoC 厂商的语音助手包里预留了 Whisper 转写（NPU 栈），但本机型因模型目录缺失与 SoC 型号门槛不可用。
6. 唤醒链路 = 一级唤醒（第三方供应商 SDK）+ 二级关键词 + 双麦降噪；环境声音事件识别（烟雾 / 喇叭 / 婴儿哭）是另一个包，不是语音。
7. **唯一可行的文件级入口 = 系统录音机的「转文字」**：没有可直接触发的 Intent（识别服务不导出），只能 UI 自动化驱动；结果只进应用私有数据库，须「导出为 TXT」再取出。n=8 初算：厂商云端 CER 12.59% vs 我们流式 17.41% / 二次解码 12.96%（样本极小，只看量级）。

**对我们的含义**：在厂商手机上做「与系统自带识别对比」要先确认机型是否在端侧白名单内（否则比的是云端）；文件级喂入 + UI 自动化是唯一不占麦克风、不外放的对比路径；厂商端侧引擎走的也是 ONNX Runtime / RNN-T 这类 CPU 路线，与我们自研引擎的路线一致。

## 6. 证据方法论（书、清单、声明核验）

- **书**：11 本入账（J&M SLP3 2026 草稿、Yu & Deng 2015、Rabiner-Juang 1993、Springer Handbook 2008、O&S DSP3、Hotz & Kartakis 2026、Rao & McMahan 2019、Madisetti DSP Handbook 2e、Gold-Morgan-Ellis 2e 2011、Perez Meana 2007、Quatieri 2002〔扫描件无文本层〕）→ 26 张深读卡（`SA:research/books/deepreads/`，4,296 行），融合框架 F1–F14（`SA:research/13` §2）。页锚口径各书不同（J&M PDF=印刷+8；Yu&Deng 偏移非常数；GME 分段 +20 / +19 / +18 / +17；Springer 目录页码与 PDF 非线性）。
- **三份 AI 生成的书摘要核实账本**：278 条 = ✅211 / ⚠️49 / ❌9 / 查无 9（严格通过 75.9%、宽口径 93.5%）；❌ 里 7 条是编号 / 小节结构 / Part 划分类、1 条机制张冠李戴，**定量类断言至今零 ❌**；Hotz 摘要四卡收口 50 条（✅33 / ⚠️15 / ❌1 / 查无 1）。教训：摘要是噪声源但不是虚构源——「名字写歪、结构错位」多于「数字编造」。
- **清单**：八份 awesome 清单逐条核验，记下约 180 条出入（06：19 行 / 07：50 条 / 08：31 条 / 09：80 行），**没有一条改变选型结论**；五份清单约 1450 条目里「端侧可跑 + 有中文 + 许可干净」的新条目 = 0。四类表述陷阱：「榜首 / SOTA 互斥」「可上设备 ≠ 有中文」「用 Whisper ≠ 本地 Whisper」「官方自测 ≠ 复测」。清单时效滞后 6–18 个月是常态（SE 清单 2020-12 停更）；**用清单追前沿不如用 arXiv / HF API，清单只做召回**（`SA:research/10-AWESOME-SYNTHESIS.md` §2）。
- **声明核验**（R1 → R2）：96 条存在性核验 ✅72 / 🔍17 / ❌7；7 条 ❌ **没有一条是凭空捏造的模型，全部是「名字写歪了」**（仓名 / 版本号 / 平台）；`Qwen-Audio-3.1-Realtime` 技术报告属实但无开放权重；会议场地抽验纠出「投稿 4200+」（官方 3446）等转述放大（`SA:research/01-CLAIMS-RAW.md`、`02-CLAIMS-DEEP.md` §1–§2）。
- **追前沿的固定通道** ⚡：HF `/api/models` 榜单（按 `createdAt` 过滤，许可必须读卡）+ sherpa release notes + ISCA 索引页；一轮复核（HF trending ×2 / ModelScope / sherpa 近一年 release notes / INTERSPEECH 2026 端侧 8 个 session）候选池**零净增** → 季度一轮即可（`SA:research/04` §0）。

## 7. 产品侧同机型事实（内部项目回写；公开版只留可迁移结论）

来源：产品侧 ASR 服务向研究线回写的一手事实（内部件，不在公开镜像；文件名、项目名与仓路径见私有版 `_private/internal-notes.md`）。口径：项目数字 = MNN 运行时 + 项目自有语料，与研究线数字**不能直接相减**，只用于互证方向或补缺口：

- 分人：Sortformer v2.1 已做端侧自接（MNN 运行时）——DER 3.96% / RTF 0.098 / 峰值约 0.8 GB，但算法延迟约 15 s；低延迟档真机 RTF ≈ 1.74 → 不可行，已删除。
- 热词：SeACo 热词在端侧已落地，但只有静态文件入口（会话级无热词参数）且效果未经实测——「能跑」≠「有效」。
- AED 系（FireRedASR2 int4）：离线 AISHELL-1 CER 2.98% / RTF 0.237；流式 CER 2.53% 但 **RTF 0.796**、首字 2.8–3.2 s → 与研究线「AED 出局」同向。
- LLM-ASR（Qwen3-ASR 0.6B，MNN）：离线 CER 4.61% / RTF 0.145；幻觉形态 = 同音近音 / 专名 / 过度标点 / 凭空续写尾部；已有护栏（复读停、token 上限、解码 deadline），缺长度比护栏 / 空输出回退 / 语种门控。
- 分人稳定性：**K 偏小是灾难**（K=2 时 DER 49.24%，K=4 时 1.98%）；官方流水线在难语料上会把 129 s 整段吸进别的簇。
- 评分三条经验：VAD 空输出单独吃 CER（WeNet 500 条 6.399% 中 0.700pp 来自 4 条空输出）；ITN 口径会制造非识别错误（「七亿元」对「700000000元」）；离线定窗盲切可能比流式还差。
