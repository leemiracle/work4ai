---
line: realtime-asr
line_root: /usr-data/data2/aiplus/realtime-asr-agent
status: 进行中
updated: 2026-12-09
sources: [README.md, DECISIONS.md, FEATURES.md, PROGRESS.md, PRACTICE-RECORD.md, VS README]
---
# 经验卡 · 全端侧实时 ASR agent：C++ 核心三薄壳＋棘轮调优＋口径纪律（realtime-asr，进行中）

> 读法：结论后挂线内锚〔文件:L行〕（相对 line_root）；仓外汇总的锚用绝对路径；数字照台账原文。glm-5.3 工人提炼，主会话逐锚回源抽验。

## 1. 目标与约束

- 用户令「结合语音/agent/模型三线研究，做实时 ASR agent；四场景全做、分模块；全部继续直到完成」；成功判据＝spec §12（fp≤1200／lat≤1500／RTF≤0.5／CER≤W3+0.5）〔PRACTICE-RECORD.md:L9〕。
- 目标机＝飞腾 CPU-only 长城 pd2508（Android／Kylin 桌面形态、无 Python、禁止外放）〔README.md:L3, L50〕。
- 硬约束：全端侧——音频字节永不离机〔README.md:L51〕；LLM 红线——运行时唯一出口＝`gateway/llm_gateway.py`（智谱 coding plan glm）〔README.md:L53〕；模型只用 W3 v0.10 选定件、红名单禁用、sense-voice 不作默认〔README.md:L54〕。
- 过程纪律：WIP=1、12-02 晚用户令子代理并发 ≤1〔README.md:L58〕；FEATURES 状态列只能由 `tools/verify.py` 写〔README.md:L59, FEATURES.md:L3〕。

## 2. 模型与引擎（用了什么、为什么）

- 核心＝`libasr_core`（C++17），sherpa-onnx 2.0.3 预编译库只经 **C API 动态链接**；管线＝[Denoise?]→Silero VAD→流式 zipformer int8→EndpointController（静音窗 S＋等待窗 W）→Policy(profile)→[二次解码 paraformer]→标点+ITN→JSONL〔README.md:L9-11, L52〕。
- 三薄壳＝asr_cli（host/真机）· JNI（Android app）· Python bench〔README.md:L12〕；APK 纯 Java 无 gradle（D-023）〔DECISIONS.md:L27〕；闭包 202.8MB→APK 180.7MB、＋meeting 并集 284.7MB（D-026/D-029）〔DECISIONS.md:L30, L33, PROGRESS.md:L23〕。
- LLM 分工：M3 意图＝glm-5.3-flash（thinking disabled）／M2 摘要＝glm-5.3，密钥不出网关、接口只收文本（D-005）〔DECISIONS.md:L9〕；agent 定档（D-004）：引擎＝workflow／M3＝真 LLM agent／M4＝开发期 agent——「先定档再立项」〔DECISIONS.md:L8〕。

## 3. 关键决策

1. 方案 A＝单一 C++17 核心三薄壳 JSONL（D-002）：bench 测的就是产品、host 数字可迁移；否决 Kotlin（两份管线必漂移）／Python 优先（真机无 Python）〔DECISIONS.md:L6〕。
2. C API 动态链接（D-003）：覆盖 Online/Offline/VAD/Punct/Denoise/Diarization；否决静态编译（重、NDK 风险）／C++ API（ABI 脆）〔DECISIONS.md:L7〕。
3. 端点＝应用层 `max(S,W)` 锚停嘴时刻、端点模型不立项（承 speech-asr B1B）（D-006）〔DECISIONS.md:L10〕。
4. 网关＝stdlib ThreadingHTTPServer 只绑 127.0.0.1＋`adb reverse`，key 只读环境变量（D-028）〔DECISIONS.md:L32〕。
5. M3 规则优先＋default-deny＋闭合 schema（17 意图＋`none`、白名单参数键），不过即 502→deny（D-011/D-030/D-031）〔DECISIONS.md:L35〕。
6. 桥接＝C++ 外观（host 可单测）＋JNI 薄垫片（只做字符串/字节跨界、异常全覆盖）——C++ 异常永不穿越 JNI（D-024）〔DECISIONS.md:L28〕。
7. 降噪默认 false（D-019）：host 实测 md68 CER 5.03%→6.19% 变差，且 GTCRN 抹平 ≤320ms 停顿→提前 EOU 伪影〔DECISIONS.md:L23〕。
8. 英语不设门（D-021）：int8 bilingual 在 en 不出文本或首 token ≈3s、复现 W3→模型限制非引擎 bug〔DECISIONS.md:L25〕。

## 4. 结果与证据

- 门控 `verify.py --all`＝**20/27**（12-04 起）；余 7 行＝界面 E2E blocked（D-037 手机只做文件级测试）〔PROGRESS.md:L8, ~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L77〕；测试面 C++47/JVM10/网关35/棘轮40/隐私闸 8/8〔PROGRESS.md:L23〕。
- zh6 门控：fp 736／lat 208／RTF 0.09／RSS 213–214MB〔PROGRESS.md:L23〕。
- FLEURS-300 meeting：streaming 12.08%→**11.79%**／offline 8.87%→8.83%（W=1000 棘轮后；D-022 距 §12 门 11.46% 仍 +0.33）〔PROGRESS.md:L23, DECISIONS.md:L26〕。
- 棘轮五轮：dictation W 500→700→900（30 句 19.21→15.33、100 句 11.31→10.89）、meeting W 800→1000、W1200 不再降且 lat_wait 1373ms→**W 轴穷尽**；round 5 把 wait-final 延迟纳入门控（D-036）〔PROGRESS.md:L23, DECISIONS.md:L36, L38-40〕。
- 热词增益＝mbs 解码效应（D-033 已结）：mbs 单独 14.49/11.10 vs greedy 15.33/11.31，加热词反而 +0.25/+0.08→**热词默认永久关闭**〔DECISIONS.md:L37〕。
- vivo 替身机文件级基准（12-07，FLEURS-300）：dictation CER **11.58%**（宿主同日 11.66%）／meeting 二次解码 **8.79%**（宿主 8.83%）；首字 fp 中位 732ms 与宿主逐值相同；句级 RTF 0.155/0.172、RSS 242/368MB〔PROGRESS.md:L8, L71〕。
- 线程扫描：vivo 2 线程 0.090 < 4 线程 0.151、宿主 3 线程 0.052 < 4 线程 0.074——稳妥值 2–3 线程（D-038 待裁决）〔PROGRESS.md:L70, L61, DECISIONS.md:L42〕。
- vivo 云端对比 8 条样本：vivo 云端 CER 12.59% vs 我们流式 17.41%／二次解码 12.96%（样本极小）〔PROGRESS.md:L8, L66〕。

## 5. 坑与教训

- **度量盲点**：zh6 单句 manual EOU 量不到 W 的延迟代价——round 5 补 lat_wait 门关掉（D-036）〔DECISIONS.md:L40〕；热词臂与 mbs 解码混淆——无对照臂不归因〔DECISIONS.md:L37, PRACTICE-RECORD.md:L14〕。
- 口径坑：`metric.audio_ms` 是段内时长、句级 RTF 读 `session_end.rtf_overall`（差 1.3×）〔PROGRESS.md:L71〕；切段与整句口径不可直比〔DECISIONS.md:L11, L26〕。
- brief 自带代码的缺陷率远高于工人自写；INTERNET 权限缺失潜伏两个阶段才被复审抓出〔PRACTICE-RECORD.md:L14, L25〕。
- 中断处置：死机杀 Task 8→盘上验收 25 cases→复活补提交零损失〔PROGRESS.md:L88〕；1302 杀 fixer→查盘验收 49/49→SendMessage 复活带三处修正〔PROGRESS.md:L67, L62〕。
- 手机 UI 自动化事故：`input tap` 前未重核前台（可能落在用户微信页）→ **tap 必须与前台校验写在同一条 shell 命令里**〔PROGRESS.md:L69〕；系统 adb 跑 `install` 崩 adb server→安装用 SDK platform-tools、一时段只用一版〔PROGRESS.md:L72〕。

## 6. 可复用资产

- 无 gradle 的 APK 配方（aapt2 经 qemu→javac 17→d8→zipalign→apksigner）＋多 profile 闭包打包〔DECISIONS.md:L27, L33, PRACTICE-RECORD.md:L17〕。
- Bridge 外观模式（host 可测核心＋JNI 薄垫片）〔DECISIONS.md:L28〕。
- std-lib 网关（鉴权前不读 body、闭合 schema、元数据日志）＋隐私静态闸 `tools/privacy_check.py`〔PRACTICE-RECORD.md:L17, FEATURES.md:L35〕。
- 棘轮三件套 `skills/asr-ops`（prepare/run/program.md＋results.tsv 事实源＋promote 补丁不直改 profile）〔PRACTICE-RECORD.md:L17, FEATURES.md:L33〕。
- vivo 录音机对比驱动器 `tools/vivo_recorder_asr.py`（816 行）＋评分器 `bench/cer_vivo.py`〔PROGRESS.md:L62〕。

## 7. 未决与边界

- **D-022 待用户裁决**：meeting 切段口径 11.79% 距 §12 门 11.46% 仍 +0.33；W 轴已穷尽，控制器建议 (a) 接受口径偏差、重述门为「切段口径 ≤12.0%」；未裁决不视为 §12 已满足〔DECISIONS.md:L26〕。
- **D-038 待裁决**：`num_threads` 按设备标定（目标机 pd2508 未测，不能直改共享 profile）〔DECISIONS.md:L42〕。
- 真机 pd2508 自 11-30 22:05 离线、手机被占：阶段 2 对比等手机、界面 E2E 7 行等目标机或用户点名〔PROGRESS.md:L13, L17〕；收尾须还原手机（音量/stay_on/清理 ASRTEST-*）〔PROGRESS.md:L17, L68〕。
- 台账矛盾：README「17/27」（12-03 口径）〔README.md:L78〕 vs PROGRESS 顶部节「20/27」（12-04 起）〔PROGRESS.md:L8〕——**采信 PROGRESS（更新）**；VS README 记 115 commits@`2f5f65b`〔~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/README.md:L77〕。
- 英语流式选型推迟棘轮后续轮（D-021）；D-019 真机 RTF 待回线〔DECISIONS.md:L25, L23, PROGRESS.md:L57〕。
