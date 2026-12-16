---
unit: verify-19-i2v-ep4
title: 验证 19：I2V 动态镜（ep4 动态版）
type: record
source: verify/19-i2v-ep4.md
level: 工程
topics: [验证记录, shortdrama 线, 破铁, Wan2.2, I2V 图生视频, Wan2.2-TI2V-5B, 沐曦 C500, fp32 钉版, OOM 实测, ftfy import 陷阱, ffmpeg 混拼标准化, 成片谱系]
related: [verify-18-portrait-ep3, verify-16-episode1, verify-13-end-to-end, verify-03-torch-maca, card-shortdrama]
---
# 验证 19：Wan2.2 I2V 在 C500 上出 6.1s 动态片头并拼入 ep3 立绘正片，判 PASS——成片谱系四版本收官（23 行）
2026-11-18 19:3x 的成片谱系终章（L1、L3）：ep4＝6.1s Wan2.2 I2V 动态片头（江辰抬眼推镜 3.07s＋岳母冷笑摇头 3.07s）＋56.5s ep3 立绘正片（L6）。对 agent 的用处：在 C500 上跑 Wan2.2-TI2V-5B 的可跑参数与 OOM 边界（L8、L10），以及三条容器／模块级坑（L11），都是钉版结论。

## 根本价值
回答「静态立绘能不能动起来」。独特之处是给出了可跑参数与 OOM 边界的对照——81 帧 704×384 实测 OOM，fp32 单卡 64G 装不下 49.3G 权重+attention 激活（L10）；并补了 I2V 与 Wav2Lip 两种分辨率素材混拼的标准化配方（L12）。

## 关键结论
- 状态：PASS——Wan2.2 I2V 接入成片，「立绘→动态」最后一层进化（L3）。
- 产出：`19-assets/poTie_ep4_dynamic.mp4`，62.6s／2.87MB＝6.1s I2V 动态片头＋56.5s ep3 立绘正片（L6）。
- 模型：`/root/wan22`（32GB，shortdrama 退役容器 host 卷残留复用）＋官方镜像 vllm-omni 重起（L9）。
- 可跑参数：fp32＋49 帧＋512×288，约 57s/镜（L10）。
- OOM 实测：81 帧 704×384 装不下——fp32 单卡 64G 装不下 49.3G 权重+attention 激活（L10）。
- 坑①：diffusers wan pipeline 的 ftfy 条件 import 陷阱——ftfy 可 pip 但 pipeline 模块内 NameError；97 行 noop patch `text = text` 根治，monkey-patch 无效因模块命名空间隔离（L11）。
- 坑②：`--rm` 容器 sleep 到期自杀连杀 exec 进程，对策是 sleep 86400＋DONE 轮询（L11）。
- 坑③：exec -d 必须显式落盘重定向，否则读旧 log 误判（L11）。
- 拼接：I2V 与 Wav2Lip 素材混拼须三段全标准化（scale+setsar+fps+ar 统一重编后 concat copy）；SAR/采率不一致会致时长翻倍错乱，有 93.6s 假时长实录（L12）。
- 成片谱系终表：v1 ep1_final 56.5s/1.26MB；v2 ep1_v2_shots 56.5s/1.43MB；v3 ep3_portrait 56.5s/4.01MB；v4 ep4_dynamic 62.6s/2.87MB（L17-20）。
- 全项目最终态：verify/1–19 共 22 项验证全绿；成片管线四层进化完备（文本→TTS→口型→立绘→动态镜）（L23）。

## 去哪查
- L1-4 文首：日期（2026-11-18 19:3x）与状态行
- L5-7 产出：ep4 成片的构成
- L8-13 I2V 配方：L9 模型／L10 参数与 OOM／L11 三坑／L12 混拼标准化
- L14-21 成片谱系终表：同剧四版本
- L22-23 全项目最终态

## 何时来查
- 问「在 C500 上跑 Wan2.2 I2V 用什么分辨率和帧数不会 OOM、一镜多久」→ 先读本 digest，再读 L8-13
- 问「I2V 片段和 Wav2Lip 片段拼起来时长翻倍是怎么回事」→ 读 L12
- 问「同一集四个版本的成片差在哪」→ 读 L14-21

## 局限与勘误
- 「动态」只覆盖 6.1s 片头（两镜各 3.07s），其余 56.5s 是 ep3 立绘正片（L6）；全片动态化本件未做。
- 参数上限来自一次 OOM 实测（L10）；fp32 以外的精度本件未记录。
- 分辨率写法两处不同：参数行写 512×288（L10），拼接行写 288×512（L12），宽高顺序以哪个为准源件未说明。
- v4 比 v3 更长却更小（62.6s/2.87MB 对 56.5s/4.01MB），体积变化的原因源件未说明（L19-20）。
- 源件未见验收 caveat。
