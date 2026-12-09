---
unit: exp-realtime-asr
title: 经验卡 · 全端侧实时 ASR agent：C++ 核心三薄壳＋棘轮调优＋口径纪律
type: card
source: experience/exp-realtime-asr.md
level: 工程
topics: [实时 ASR agent, libasr_core, sherpa-onnx C API, 棘轮调优, vivo 替身机基准, 无 gradle APK, LLM 网关闭合 schema, 真机口径纪律]
related: [exp-speech-asr, exp-mx-perf, card-06-deploy-acquire, doc-00-overview]
---
# 全端侧实时 ASR agent 的实战经验（realtime-asr）
在 CPU-only 国产整机上把「实时语音 agent」做进一个 APK 时，怎么让 bench 数字就是产品数字、LLM 出口只剩一条受控通道、调优怎么一轮轮只进不退——本卡收束 libasr_core 单核三薄壳与棘轮五轮的实测结论。

## 根本价值
这条线是「单一 C++ 核心＋三薄壳」形态的完整样本：bench 测的就是产品、host 数字可迁移（D-002）；LLM 运行时唯一出口＝localhost 网关＋闭合 schema＋default-deny；棘轮调优只 promote 补丁不直改 profile。真机对比用 vivo 替身机文件级喂引擎，与宿主逐值同口径。

## 关键结论
- 门控 `verify.py --all`＝20/27（余 7 行＝界面 E2E blocked）；zh6 fp 736／lat 208／RTF 0.09（L38-39）。
- FLEURS-300 meeting streaming 12.08%→11.79%、offline 8.87%→8.83%；距 §12 门 11.46% 仍 +0.33、W 轴已穷尽（lat_wait 1373ms）→ D-022 建议重述门为「切段口径 ≤12.0%」（L40-41、L65）。
- 热词增益实为 mbs 解码效应：mbs 单独 14.49/11.10 已优于 greedy 15.33/11.31，加热词反而变差→热词默认永久关闭（L42）。
- vivo 替身机与宿主同口径逐值可比：dictation 11.58% 对宿主 11.66%、二次解码 8.79% 对 8.83%、首字 fp 中位 732ms 与宿主相同（L43）。
- 线程按设备标定：vivo 2 线程 0.090 优于 4 线程 0.151、宿主 3 线程最优——D-038 真机 pd2508 未测（L44、L66）。
- LLM 分工：意图 glm-5.3-flash／摘要 glm-5.3，密钥不出网关、接口只收文本；17 意图闭合 schema 不过即 deny（L23、L31）。
- 中断处置可复活：死机杀子代理→盘上验收再复活补提交零损失；1302 同法（L52）。

## 去哪查
- L8 标题＋L10 读法：线的身份与仓外汇总的绝对路径锚约定
- L12-17 §1 目标与约束：用户令原文、spec §12 判据、全端侧红线
- L19-23 §2 模型与引擎：libasr_core 管线、三薄壳与 APK 体积、LLM 分工
- L25-34 §3 关键决策：八条（方案 A／C API／端点／网关／schema／JNI 桥／降噪 false／英语不设门）
- L36-45 §4 结果与证据：门控数字、棘轮五轮、热词结案、vivo 双机对比、线程扫描
- L47-53 §5 坑与教训：度量盲点、口径 1.3× 差、brief 缺陷率、中断处置、tap 事故
- L55-61 §6 可复用资产：APK 配方、Bridge 外观、std-lib 网关、棘轮三件套、vivo 驱动器
- L63-69 §7 未决与边界：D-022/D-038 待裁决、真机离线、台账矛盾采信 PROGRESS

## 何时来查
- 问「端侧 agent 怎么接 LLM 才合规」→ 先读本 digest 再读卡 L16、L23、L31（唯一出口＋闭合 schema＋deny）
- 问「流式 ASR 调参到头了还差一点怎么办」→ 卡 L41＋L65（W 轴穷尽后重述门，而不是硬凑）
- 问「换台手机怎么做可信对比」→ 卡 L43-44（同口径文件级喂引擎＋逐值对照）
- 问「agent 被死机/限流杀了怎么救」→ 卡 L52（盘上验收→复活补提交）

## 局限与勘误
- D-022（+0.33）与 D-038（num_threads）均待用户裁决，未裁决不视为 §12 已满足（L65-66）。
- 真机 pd2508 自 11-30 22:05 离线、手机被占：阶段 2 与界面 E2E 7 行在等（L67）。
- 台账矛盾：README 17/27（12-03）对 PROGRESS 20/27（12-04 起），采信 PROGRESS（L68）。
- vivo 云端对比仅 8 条样本，只看量级（L45）。
