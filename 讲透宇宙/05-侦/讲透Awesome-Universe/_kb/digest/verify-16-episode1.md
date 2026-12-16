---
unit: verify-16-episode1
title: 验证 16：《破铁》第一集完整成片（量产首跑）
type: record
source: verify/16-episode1.md
level: 工程
topics: [验证记录, shortdrama 线, 破铁, 一句话到一集, 量产管线, 多音色 TTS, Wav2Lip 批量口型, 字幕时间轴, BGM 合成, 景别 crop 模拟, seq -w 前导零坑, temp 目录 cwd 坑]
related: [verify-13-end-to-end, verify-17-volume2-ep2, verify-18-portrait-ep3, verify-19-i2v-ep4, verify-12-h2-huobao-text-pipeline, verify-08-wav2lip, verify-04-gpt-sovits-cpu, card-shortdrama]
---
# 验证 16：两条脚本把剧本文本变成 56.5 秒的《破铁》第一集成片（13 句×4 音色），判 PASS——量产首跑（26 行）
2026-11-18 05:4x 的 Phase 3 量产首跑（L1、L3）：S01-S04 四场完整一集，13 句台词配 4 音色，带字幕与 BGM（L6-9）。对 agent 的用处：要搭「文本→一集」管线时，直接拿两条脚本的步骤与耗时（L12-13），并避开三个坑——其中 Wav2Lip 的 temp 依赖是静默失败（L16-18）。

## 根本价值
回答「一句话能不能自动变成一集成片」（L21）。独特之处是把量产口径落到了数字上——并行 10 句 TTS 约 15min、本机组装约 20min、全程两条脚本纯 CPU（L12-13、L21），并附同日的 v2 景别版（L23-26）。

## 关键结论
- 状态：PASS——13 句×4 音色全自动一集成片（L3）。
- 产出：`16-assets/poTie_ep1_final.mp4`，56.5 秒（1.26MB，h264+aac），S01-S04 四场完整一集（L6）。
- 台词与音色：13 句（岳母×3／江辰×4／来使×5／护士×1）×4 音色（291/209/95/345Hz 四 ref）（L7）。
- 字幕：13 段按实测 wav 时长自动生成时间轴（tools/ep1_assemble.sh）（L8）。
- BGM：56.6s 紧张低频（自动按总长合成）+首尾 fade（L9）。
- 管线第 1 条：`tools/n13_ep1.sh`（n13）——2 新 ref 生成→API 起→10 句批量 TTS（断点续传跳过已有），并行 10 句 ~15min（L12）。
- 管线第 2 条：`tools/ep1_assemble.sh`（本机）——Wav2Lip×13（幂等 skip）→concat→字幕轴（ffprobe 实测时长）→BGM→合成，~20min（L13）。
- 坑 1：Wav2Lip 相对 `temp/` 依赖（④cwd 条件）——cwd 离仓后 temp/result.avi 静默失败；组装脚本补 `mkdir -p $A/temp`（L16）。
- 坑 2：seq -w 前导零 vs python f-string 无零（②设计缺陷）——`line01.wav` 对 `line{i}.wav`；统一 `{i:02d}`（L17）。
- 坑 3：超短句（1s「几楼？」）在 temp 修复后正常产出，此前疑似空帧实为坑 1 连带（L18）。
- 结论：「一句话到一集」量产管线成立——剧本文本输入→56 秒成片输出，全程两条脚本、纯 CPU、三地协同（L21）。
- v2 景别版（同日，`poTie_ep1_v2_shots.mp4` 56.5s/1.43MB）：13 镜按分镜 JSON 的 shot_type 施加 crop 模拟（特写 0.45／近景 0.60／中景 0.72-0.75／跟镜 0.85+zoompan 呼吸）（L23-24）。
- v2 脚本：`tools/ep1_shots_v2.sh`，景别表从 verify/12 storyboard 提取（L25）。
- 剩余迭代项（本件时点）：立绘替换（I2V 协同）、多集滚动（foreshadow 卷二）（L26）。

## 去哪查
- L1-4 文首：日期（2026-11-18 05:4x）与状态行
- L5-10 产出：成片规格、台词与音色、字幕、BGM
- L11-14 管线：两条脚本各自步骤与耗时
- L15-19 本轮三坑钉版：cwd／前导零／超短句
- L20-22 结论
- L23-26 v2 景别版：crop 参数、脚本、剩余迭代项

## 何时来查
- 问「从剧本文本到一集成片的自动化管线怎么分步、各步多久」→ 先读本 digest，再读 L11-14、L20-22
- 问「Wav2Lip 批量跑时 result.avi 不出来、文件名对不上」→ 读 L15-19
- 问「静态画面怎么做景别切换」→ 读 L23-25

## 局限与勘误
- 句数口径：批量 TTS 写 10 句（L12），台词与 Wav2Lip 都是 13 句（L7、L13）；差额源件只有「断点续传跳过已有」一句解释（L12）。
- 景别层的做法是 crop 模拟（源件用词）：13 镜按 shot_type 取系数裁切（L24）；立绘替换在本件仍是剩余迭代项（L26），到 verify-18-portrait-ep3 才完成。
- 本件列的两个剩余迭代项（L26）其后分别由 verify-17-volume2-ep2 与 verify-18-portrait-ep3 处理，引用时以那两件为准。
- 「三地协同」本件只在结论里点名，未展开是哪三地（L21）；完整说法见 verify-13-end-to-end 的终判。
- 源件未见验收 caveat。
