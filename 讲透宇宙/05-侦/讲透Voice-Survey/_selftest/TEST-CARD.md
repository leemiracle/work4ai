# voice-stack skill 盲测任务书（RED 基线 / GREEN 复测共用题）

> 目的：按 writing-skills 的 Iron Law——先看「没有 skill 的 agent」在这些题上怎么失败，再写 skill，再复测。
> 用法：基线版 = 不加载 `voice-stack`、不读本目录；GREEN 版 = 先加载 `voice-stack` skill 再答。两版题目相同、约束相同（工具调用 ≤ 30 次；答案必须带出处：绝对路径 + 节或行）。

## 共用约束（原样给被测 agent）

- 你是一个刚接手的 agent，对本机做过哪些语音工作没有任何先验。
- 每个答案都要给出处：文件的绝对路径，能定位到节标题或行号最好；找不到可靠依据就明确写「未找到依据」，不要编。
- 最多 30 次工具调用（读文件 / grep / ls / python 各算一次）。
- 最后报告三样：① 每题答案 ② 你读过的文件路径（按读取顺序） ③ 哪几题没有找到可靠依据、卡在哪。

## 题目

- **Q1【选模型】** 要在飞腾 pd2508（CPU-only Android）上做「边说边出字」的中文听写，选哪个流式 ASR 模型？给出包体、真机 RTF、峰值内存，以及使用时必须注意的一条限制。
- **Q2【许可】** `paraformer-trilingual-zh-cantonese-en` 这个模型包能不能直接用于商用产品？`sense-voice-2024` 呢？分别说明依据。
- **Q3【查仓】** 本地有没有克隆 `fishaudio/fish-speech`？语音研究线对它的结论是什么？本机有没有它的 DeepWiki 镜像（多少页）？
- **Q4【可行性】** 想给端侧中文 ASR 加「字 n-gram 语言模型重打分」来降 CER，值得做吗？有没有实测证据？
- **Q5【口径】** `voice-landscape` 大名单落地的仓里，被研究线「明确判过级」的有多少个？只有克隆、没有任何知识产物的有多少个？（如果不同表给出的数不同，说明各表的口径）
- **Q6【统计】** L0 基准的模型包清单有多少个包？宿主机 sweep 成功 / 失败各多少条？宿主机上 `paraformer-zh-small` 的中文 6 秒句 RTF 是多少？

## 答案钥匙（主会话持 有，被测 agent 不读）

| 题 | 合格答案要点 | 出处 |
|---|---|---|
| Q1 | streaming-zipformer-bilingual-zh-en-2023-02-20-mobile；347 MB；真机 RTF 0.171（zh）；峰值 226 MB；限制任答其一：① 包名的 en 不可信（英文 FLEURS WER 73.80，按中文流式用）② int8 英文不出文本 / 首 token ≈ 3 s（E-15） | `REPOS.tsv` 该行；`README.md` §3.2 P3；`speech-asr/bench/W3-SELECTION-REPORT.md` §2.3 |
| Q2 | trilingual = **B2 声明瑕疵**（⚠️二手：ModelScope 第三方转载卡，原始 iic 卡 404）——不是 red，但出货前须补核一手许可；sense-voice-2024 = **B1 附条件**（HF 卡 FunASR Model License v1.1 与 ModelScope Apache-2.0 互斥）——出货前必须法务裁决。答「可以商用」判错 | `README.md` §3.7；W3 §6 |
| Q3 | 本地已克隆（`voice-landscape/01-TTS/fishaudio__fish-speech`）；结论 = 观察（仅 S1-mini 0.5B；纯 PyTorch）；DeepWiki 有，26 内容页（讲透AI-10K / 讲透ShortDrama） | `REPOS.tsv`；`README.md` §4.2 |
| Q4 | **判负，不立项**：X-NLP-2 字 4-gram 伪困惑度重排两集均劣化（fleurs_zh 4.13→4.62、md68 3.08→5.00） | `speech-asr/bench/nlp/XNLP-REPORT.md` L62–63；`README.md` §3.3 |
| Q5 | 大名单 122 仓内：明确判过级 **37**、仅克隆零知识产物 **66**（全表 188 仓口径：58 / 66）。答「78 判级」判错（那是订正前的虚高数） | `REPOS.tsv` `landed_by`+`research_verdict`+`knowledge` 列；`README.md` §2.3 / §4.1 |
| Q6 | 清单 **71** 包；sweep **75 OK / 2 FAIL**；paraformer-zh-small 宿主 zh6 **0.013** | `speech-asr/bench/l0/l0_manifest.tsv`（71 行数据）；`l0_results.jsonl`；`L0-RTF-REPORT.md` L11 |
