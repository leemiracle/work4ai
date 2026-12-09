# LEARNING-PATH · 语音栈学习路径（给人：从「知道结论」到「能自己做选型与工程」）

> 配套：结论与证据 `README.md`；动手手册 `PLAYBOOKS.md`（练习直接用它）；深读卡与书 = `/usr-data/data2/aiplus/speech-asr/research/books/`（下称 `$BOOKS`）。
> 用法：先做 §0 的 5 题定位，再按选定的线走；每阶段**先做练习、再看答案**（输出倒逼输入）。自测题在附录 A（33 题，答案带锚，可导入 Anki）。进度追踪可配合 skill `progress-tracker`。
> 时长都是 ⚡估计（按每天 1–2 小时计）；页锚口径：J&M「PDF=印刷+8」、O&S「PDF=印刷+23」、Yu&Deng 偏移随章变化（引用一律用 PDF 页锚）。

## §0 · 5 题定位（10 分钟）

1. 采样率从 48 kHz 降到 16 kHz，为什么必须先低通再抽取？不做会怎样？
2. CTC、Transducer、编码器-解码器（AED）三类模型的核心区别是什么？哪类天然支持流式？
3. RTF 的定义是什么？RTF 0.05 代表「延迟 50 ms」吗？
4. 「停嘴到出字」的延迟由哪几段组成？等待窗和静音窗是相加关系吗？
5. 一个模型包标着 Apache-2.0，能直接商用吗？要看哪几层？

- 5 题都答不上 → 从阶段 1 走（深研线）。
- 答上 1–2 题 → 阶段 1 快读 + 阶段 2 起细读（标准线）。
- 答上 3–4 题 → 阶段 0 → 阶段 3（速成线，1 天）。

**按目标选线（答对数只决定从哪一阶段切入）**：只想看懂选型报告、回答选型与许可问题 → 速成线（约 1 天）；要亲手给新模型做预筛、评分、判旗 → 标准线（约 6 周）；要做引擎实现、端点与延迟调优 → 深研线（约 3 个月）。零基础但目标只是速成：在速成线里把阶段 1 的「采样 / 抗混叠」与阶段 2 的「CTC / Transducer / AED」两行补上即可，不必走完深研线。

## 三条线

| 线 | 覆盖阶段 | 时长 ⚡ | 走完能做什么 |
|---|---|---|---|
| 速成 | 0 → 3.2/3.3 → 7 | 约 1 天 | 回答选型 / 许可 / 口径类问题，不踩已知坑 |
| 标准 | 0 → 1（快读）→ 2 → 3 → 4 → 7 | 约 6 周 | 自己给新候选模型做宿主预筛、精度评分、许可判旗 |
| 深研 | 全部 + 书全文 | 约 3 个月 | 做引擎实现、端点 / 轮次设计、延迟测量与调优 |

## 阶段 0 · 建立地图（1–2 小时）

- **读**：`README.md` §0（速览 8 条）→ §1（20 层全景表：每层「知识 × 仓 × 结论」）→ §4.1（223 行仓表总账：核心 188 + 详版增量 35）。详版分册 `detail/01-knowledge.md` §0（栈与数据流）与 `detail/README.md` §4 的 mermaid 栈图。
- **✍️ 练习**：合上文件，默画「采集 → 降噪 → VAD → 端点 → ASR → 二次解码 → 标点/ITN →（LLM 意图）→ TTS」管线，并在每层旁写出本机的结论关键词（如 VAD = Silero / MIT；端点 = 不立项模型、走应用层规则）。
- **验收**：20 层里至少 10 层能说出「我们有没有实测、结论是什么」。

- **自测**：附录 A 第 1–5 题（阶段 0）与第 6–11 题（选型）。

## 阶段 1 · 信号与语音基础（标准线快读 1 周；深研线 2 周）

| 主题 | 读什么（页锚） | 深读卡 |
|---|---|---|
| 采样 / 重采样 / 抗混叠 | O&S DSP3 ch.4（式 4.77 PDF p.204＝印刷 181；§4.8.1 PDF p.229＝印刷 206）——48k→16k = 低通（截止 π/3）+ ↓3；超 fs/2 的分量只折回不消失 | `$BOOKS/deepreads/DR-DSP-3.md` |
| 窗与 STFT | O&S ch.7 窗（PDF p.558–562）、ch.10（PDF p.815–867；书中自注 Fig 10.10 图注 N=1024 疑为笔误）——窗长 = 分辨率–泄漏权衡；语音准平稳 30–40 ms | `DR-DSP-1.md` |
| 线性预测 LPC | O&S ch.11（Parametric Signal Modeling；Levinson–Durbin；阶数 p=12 拟合包络 / p=40 跟随谐波，PDF p.932–933；帧移约 10 ms，p.1053） | `DR-DSP-2.md` |
| 基频 / 共振峰 / 谱图 | Springer Handbook：Pitch/Voicing PDF 210 · Formant 241 · STFT 256（目录页码与 PDF 非线性，按标题检索） | — |
| 听觉与临界频带 | Gold/Morgan/Ellis 2e：Ch15 临界频带（PDF p.231–232）、Ch14 耳蜗滤波器组（p.215）；mel 滤波器组 1 kHz 以下线性、以上对数 | `DR-GME-1.md` |

- **✍️ 练习**（宿主机，`PLAYBOOKS.md` 的 `$PY` 有 numpy）：用 `wave` + `numpy` 读 `$SA/bench/l0/wavs6/zh6.wav`（16 kHz 单声道），自己写 STFT，分别取 25 ms 与 50 ms 窗比较频率分辨率与时间分辨率；再把幅度谱映射到 40 个 mel 三角滤波器上画热图。验收：能解释为什么语音特征常用 25 ms 窗 / 10 ms 帧移。
- **📌 下一步**：能说清「特征前端为什么随 sherpa-onnx 模型包走、不自写」（`README.md` §1 第 1 层）。

## 阶段 2 · 识别原理与模型谱系（2–3 周）

| 主题 | 读什么 | 深读卡 |
|---|---|---|
| 经典时代：GMM-HMM | Rabiner-Juang 1993（OCR 件，公式 ⚠️，用 Yu&Deng ch.3 交叉核对；PDF=印刷+36） | `DR-RJ-1.md` |
| DNN-HMM 混合与谱系表 | Yu&Deng 2015 ch.1–5（ch.1–5 谱系表 29 条：存活 5 / 变形 15 / 已死 9） | `DR-YD-a.md` |
| 量化与加速 | Yu&Deng ch.6–7（8-bit 量化数据布局、训练与解码加速）——int8 的收益今天主要是体积不是速度 | `DR-YD-b.md` |
| 序列判别训练 / 表征学习 | Yu&Deng ch.8–9（MMI / MPE；i-vector）与 ch.11（p.205–227） | `DR-YD-c.md` |
| RNN / LSTM 与「书没覆盖的」 | Yu&Deng ch.13–15——全书对 CTC / RNN-T / attention **未覆盖**，只能作文献直系 | `DR-YD-d.md` |
| 现代：CTC / AED / Whisper / RNN-T | J&M SLP3 2026 草稿 ch.14–16 语音三章（PDF p.318–390；印刷 = PDF − 8）；谱系表 13 行（同名同义 6 / 同名异义 1 / …） | `DR-JM-f.md` |
| 2026 候选在谱系上的位置 | `research/03-CANDIDATES.md` §6 候选谱系注释；`research/13-NLP-SPEECH-FUSION.md` F7 行 | — |

- **✍️ 练习**：用 `$PY l0_rtf.py run --pkg …` 分别跑 `sherpa-onnx-paraformer-zh-small-2024-03-09`、`sherpa-onnx-zipformer-ctc-zh-int8-2025-07-03`、`sherpa-onnx-whisper-base`（都在 `$MODELS/models`），对照报告里的转写文本与 RTF，写 200 字：三者在「解码方式 / 是否自回归 / 速度」上的差异。
- **自测**：附录 A 第 31–33 题（谱系与模型）。

## 阶段 3 · 端侧运行时与基准（1 周）

- **3.1 运行时**：`~/ai/work4ai/讲透宇宙/05-侦/讲透EdgeSpeech/sherpa-onnx/`（`ONBOARDING.md` 151 行 → `explain/` 12 篇）；API 事实看 `$SA/research/03-CANDIDATES.md` §0.1（离线工厂 20 / 流式 6）与 `README.md` §6「运行时类」。
- **3.2 读基准报告**：`$SA/bench/l0/L0-RTF-REPORT.md`（宿主）→ `L0-DEVICE-REPORT.md`（真机）→ 对照 `README.md` §3.3 的梯队。
- **3.3 ✍️ 练习**：对 `paraformer-zh-small` 手测一次——用 `$PY` 加载 sherpa-onnx（pip 2.0.3），对 `zh6.wav` 计时解码，自己算 RTF（推理耗时 ÷ 6 秒音频时长），与 `l0_rtf.py` 的结果对账；再把线程数改成 1 / 2 / 4 / 6 各测一遍，看是否复现「线程不是越多越快」。
- **📌 下一步**：照 `PLAYBOOKS.md` PB-1 给一个清单外的新包做一次完整预筛。自测：附录 A 第 23–25 题。

## 阶段 4 · 精度评测与口径（3–5 天）

- **读**：`$SA/bench/l05/L05-ACCURACY.md`（L53–55：去括注口径的来历与法定地位）→ `$SA/bench/nlp/XNLP-REPORT.md`（三个判定：F1 音系判负 / F2 n-gram 判负 / F5 口径敏感判正）→ `research/13` F5 行（WER 定义的五条英语归一化规则、S/I/D 拆分依赖回溯平局、MAPSSWE 配对检验）→ J&M §2.9（⌂p.368–369）。
- **✍️ 练习**：取一句 FLEURS 参考文本和一份模型转写（`$SA/bench/l05/l05_results/fleurs_zh/<包名>.jsonl`），手算编辑距离得到句级 CER；再用 `l05_score.py`（带与不带 `--strip-paren-latin`）各跑一次，解释两口径差在哪里、为什么中文法定口径是去括注。
- **自测**：附录 A 第 12–17 题（口径是最容易在读数上翻车的地方）。

## 阶段 5 · 端点、轮次与对话（1–2 周）

| 主题 | 读什么 |
|---|---|
| 端点判定四方案（VAD / Smart Turn / LiveKit / 自适应） | `$SA/research/08-AWESOME-voice-agents-SDS.md` §3 |
| livekit/agents 的端点骨架（三类独立信号 + 组合层、三态六转移一个 deadline） | `$SA/research/11-livekit-agents-DEEP.md` §0（14 条速览）→ §3 → §4.3.4–4.3.5 → §5.1；仓级知识库 `~/ai/work4ai/讲透宇宙/02-透/讲透livekit-agents/`（ONBOARDING + explain 06「识别与回合端点」） |
| 抢跑轮次 / 宽限闸（HF speech-to-speech） | `$SA/research/12-hf-speech-to-speech-DEEP.md` §0 第 5、7、8 条；`02-透/讲透speech-to-speech/explain/06` |
| 端点指标六件套 / 延迟两分 | `research/13` F6 行 + §5 补记（提交延迟 = max 式） |
| 等待窗实测 | `$SA/bench/b1/B1-WAITWIN.md`、`B1-LATENCY.md`；`README.md` §3.4 |
| 工程教训 | Hotz《Building Live Voice Agents》（`$BOOKS/hotz-live-voice-agents-2026/`，提取件 16,045 行 + `INDEX.md`）；`DR-HOTZ-1…4.md` |

- **✍️ 练习**：读 `$SA/bench/b1/b1_waitwin.tsv` 里 bilingual-mobile 那一行，解释为什么 W=300 / 500 / 800 ms 下 eou 是 300 / 500 / 900 ms（提示：100 ms 块量化）；再为自己项目画一张端点状态机（状态、转移、deadline 锚在停嘴时刻、新语音重置）。
- **📌 下一步**：读 `$RA/docs/PROTOCOL.md`，看自研引擎的端点事件是怎么落到 JSONL 的。自测：附录 A 第 18–22 题。

## 阶段 6 · 工程实现：接上自研引擎（2–3 周）

- **读序**：`$RA/README.md`（路由器）→ `docs/PROTOCOL.md`（事件协议与 profile）→ `core/ARCHITECTURE.md`（模块表）→ `docs/EVAL.md`（门控总表）→ `docs/OPS.md`（棘轮手册）→ `AGENTS.md`（agent 入口：硬约束与构建命令）。
- **✍️ 练习**：`cd $RA && python3 tools/verify.py --stage S1` 看门控；跑 `bench/run_host.py --profile dictation --set zh6 --json out/x.jsonl`，打开 `out/x.jsonl` 认出 `partial / final / metric / session_end` 四类事件并解释 `session_end.rtf_overall` 与 `metric.audio_ms` 的区别。
- **进阶练习**：复制 `core/profiles/dictation.json` 改一个 `endpoint.wait_ms`，跑 `bench/cer.py --set fleurs_zh` 看 CER 与延迟怎么变（这就是棘轮的一轮，纪律见 `PLAYBOOKS.md` PB-8）。
- **📌 下一步**：读 `DECISIONS.md` 的 D-006 / D-007 / D-016 / D-033，理解每条「为什么这么定、否决了什么」。自测：附录 A 第 26–27 题。

## 阶段 7 · 许可、交付与前沿追踪（2–3 天）

- **读**：`README.md` §3.7 → `$SA/bench/W3-SELECTION-REPORT.md` §6（Rule G 全文与三档）→ `$SA/research/licenses.tsv`（78 行，挑 sense-voice-2024 与 streaming-zipformer-2025-06-30 两行读 `notes`）→ `$SA/research/04-FRONTIER-INCREMENT.md` §0（追前沿的固定通道与「候选池零净增」的结论）→ `$SA/research/10-AWESOME-SYNTHESIS.md` §2（清单作为证据源的四类表述陷阱）。
- **✍️ 练习**：照 `PLAYBOOKS.md` PB-5 给 `sherpa-onnx-whisper-turbo`（sherpa release 资产里有、未进 L0 清单与 L0.5 转写）做一次完整判旗，把结果按 `licenses.tsv` 的列写出来。
- **📌 下一步**：附录 A 第 28–30 题与第 6–11 题；错的题回到对应阶段。

## 附录 A · 自测 33 题（先答再看锚）

**A. 地图与设备**

1. 目标机能不能用 NNAPI 加速？——不能：三层堵死（无 vendor 加速 / HAL 是 AOSP CPU 参考实现 / termux 包编译期 API 24）。`README.md` §0.2、§3.1
2. 为什么宿主机 RTF 排名能迁移到设备？——同款 CPU 核（`CPU part 0x862`）；绝对值打折，实测真机/宿主 1.3–2.3×。§3.1
3. 线程开满核数更快吗？——不会：线程 ≤ 核数 − 1（ORT 自旋等待）；默认 4 线程在 vivo 与宿主上都不是最优。§3.5、§6
4. 目标机为什么不能引入 LiveKit Agents 这类框架？——无 Python 运行时；其端点模型还受 `MODEL_LICENSE` 约束。§1 第 18 层、§3
5. 20 层里哪几层有「知识 + 实测 + 判级」？——第 1–10 层；11–17、19 层主要是克隆落地加 DeepWiki。§1 末句

**B. 选型**

6. 中文优先的默认件是哪个？为什么默认它而不是精度更高的？——paraformer-zh-small；与 trilingual 硬币级并列，默认它是存储策略上的保守选择（78 vs 1060 MB）。§3.2
7. sense-voice-2024 为什么不能直接当默认？——许可附条件：HF 卡 FunASR Model License v1.1 与 ModelScope Apache-2.0 互斥，须法务裁决。§3.2、§3.7
8. 流式推荐件包名带 en，英文可信吗？——不可信：FLEURS WER 73.80 与 LibriSpeech 10.26 两集口径矛盾。§3.2
9. 中英双可用的流式包是哪个？代价是什么？——x-asr-480ms；长句 md68 CER 24.09。§3.2
10. 哪 5 个模型是许可 red？——streaming-zipformer 2025-06-30 三包（全链无授权声明）+ reverb-diarization v1 / v2。§3.7
11. 「旗 ok」等于许可干净吗？——不等于：分 A（宽松一手）/ B1（附条件）/ B2（声明瑕疵）三档。§3.7

**C. 精度与口径**

12. 引用中文 CER 用什么口径？——去括注（FLEURS zh 46 句参考带英文括注，默认口径漏算约 2.5 分）。§6
13. 英文名次最怕哪种归一化差异？——NFKC（libri ρ=0.51、fleurs_en 0.78）。§3.3
14. 音系规则纠错为什么判负？——音系占比 2.9–14.9% 全不达 15% 线，错误是词汇性同音层（它→他）。§3.3
15. n-gram 重打分为什么判负？——两集均劣化（4.13→4.62、3.08→5.00），伪困惑度与 CER 负相关。§3.3
16. meeting 流式的切段口径与整句口径差多少？——12.08% vs 单 final 子集 10.81%。§6
17. whisper 系中文 CER 有什么隐藏误差？——繁简口径：繁转简后 whisper-small 19.41% → 9.53%。§6

**D. 延迟与端点**

18. 提交延迟的公式？——max(等待窗, 静音窗 + 识别最终结果耗时)，等待窗锚在回溯后的停嘴时刻。§3.4
19. 首字延迟能从 RTF 推出来吗？——不能；RTF 只代表稳态吞吐。§3.4
20. 端点模型为什么被否？——许可、体积（约 450 MB RSS）、运行时三条。§0.6
21. 独立等待窗臂比 VAD 静音窗臂好在哪？——@500 zh6 停嘴→提交 500–606 ms vs 675–2081 ms（宿主口径，100 ms 量化）。§3.4
22. livekit 的 `e2e_latency` 与 B1 的 `e2e_final_ms` 能互引吗？——不能，同名异义（前者含 LLM / TTS / 起播）。§6

**E. 运行时与工程**

23. sherpa-onnx 初始化失败时 Python 的 `try/except` 能接住吗？——接不住：C++ 层直接 abort 进程（rc=255）。§6
24. NeMo 导出的 transducer / TDT 包怎么加载？——必须 `model_type='nemo_transducer'`。§6
25. LLM 型 ASR 的长音频为什么要 VAD 分段？——`max_total_len` 上限，57 秒直接吐空、峰值 4 GB。§6
26. 热词为什么默认关闭？——必须走 modified_beam_search，实测「增益」是 mbs 解码效应，加热词反而伤（D-033）。§6
27. 降噪为什么默认关闭？——md68 开降噪 CER 5.03% → 6.19%，变差（D-019）。§1 第 2 层

**F. 许可与清单**

28. Rule G 的判旗依据是什么？——授权声明；训练数据含非商用集只记备注、不单独改旗。§3.7
29. Moshi 的许可是什么？——仓内双许可：Python / Web 部分 MIT、Rust 后端 Apache-2.0；权重 CC-BY 4.0。§6
30. awesome 清单能当事实源吗？——不能：约 180 条出入、零选型改变；四类表述陷阱（榜首互斥 / 可上设备≠有中文 / 用 Whisper≠本地 Whisper / 官方自测≠复测）。§6

**G. 谱系与模型**

31. Yu&Deng（2015）覆盖了 CTC / RNN-T / attention 吗？——没有：全书 `CTC` 0 处、`RNN-T` 0 处，二者只在参考文献（p.272）；zipformer-ctc / paraformer / SenseVoice 是旁系，transducer 与 CTC 才是文献直系。`research/13` F7 行
32. LLM 型 ASR（Qwen3-ASR / Fun-ASR-Nano）为什么只算侦听哨？——成本由 LLM 解码主导：宿主 RTF 0.13–0.3、峰值 1.9–2.3 GB，比同精度非自回归模型慢一个量级。`research/04` §1.1；`README.md` §1 第 6 层
33. sherpa-onnx 2.0.3 的流式识别工厂有几个？——6 个（transducer / paraformer / nemo_ctc / zipformer2_ctc / wenet_ctc / t_one_ctc）；没有 `from_nemotron_*`，Nemotron 流式包以 transducer 形态进。`research/03` §0.1

## 附录 B · 书与课程入口

- 书库（skill `book-library`：`INDEX.tsv` 查书 → `digest/` 读摘要 → `text/` 全文页锚）：`/usr-data/data2/book/_agent/`，五本语音书的 digest = `2a19d01a2d`（Rabiner-Juang）· `65291183e7`（Yu & Deng）· `16a89f8624`（J&M SLP3）· `0a507a2c3b`（Springer Handbook）· `e491225d72`（O&S DSP3；文件名带 `mitres_6-dtsp` 是旧存误名）。PDF 在 `/usr-data/data2/book/speech/`。
- 提取件与深读卡：`$BOOKS/`（提取件 10 份）与 `$BOOKS/deepreads/`（26 张 DR 卡，每卡 §1 骨架 + 页锚 / §2 融合点 / §3 摘要核实 / §4 速查卡）。
- 课程目录：`~/ai/work4ai/讲透宇宙/01-学/讲透名校课程/MIT-EECS.md`（6.8620[J] Spoken Language Processing 等条目，仅目录级）。
- 机制级详解（端点 / 轮次 / 延迟、sherpa-onnx API 事实、框架层对照）：`/usr-data/data2/aiplus/voice-agent-synthesis/01-knowledge.md`。

## 附录 C · 这份路径没覆盖的

- TTS、变声、编解码、反欺骗、音乐生成：本机只有选型面或克隆（`README.md` §1 第 10–15 层），没有成体系教材；要学需另开线。
- 数学推导（CTC 前向-后向、RNN-T、Viterbi、HMM Baum-Welch）：深读卡只到谱系与结论层，推导请回到书正文（Yu&Deng ch.3 / ch.8，J&M ch.15）。
- 端侧 NPU / 加速器：目标机无此路径，本机无素材。
