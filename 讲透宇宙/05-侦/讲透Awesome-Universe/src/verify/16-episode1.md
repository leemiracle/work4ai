# verify/16 — 《破铁》第一集完整成片（Phase 3 量产首跑）

> 2026-11-18 05:4x · 状态：**PASS——13 句×4 音色全自动一集成片**

## 产出
`16-assets/poTie_ep1_final.mp4`：**56.5 秒**（1.26MB，h264+aac）——S01-S04 四场完整一集：
- 13 句台词（岳母×3/江辰×4/来使×5/护士×1）×**4 音色**（291/209/95/345Hz 四 ref）
- 字幕 13 段**按实测 wav 时长自动生成时间轴**（tools/ep1_assemble.sh）
- BGM 56.6s 紧张低频（自动按总长合成）+首尾 fade

## 管线（全自动两条命令）
1. `tools/n13_ep1.sh`（n13）：2 新 ref 生成→API 起→10 句批量 TTS（断点续传跳过已有）——**并行 10 句 ~15min**
2. `tools/ep1_assemble.sh`（本机）：Wav2Lip×13（幂等 skip）→concat→字幕轴（ffprobe 实测时长）→BGM→合成——**~20min**

## 本轮三坑钉版（四义归因示范）
1. **Wav2Lip 相对 `temp/` 依赖**（④cwd 条件）：cwd 离仓后 temp/result.avi 静默失败——组装脚本 `mkdir -p $A/temp`
2. **seq -w 前导零 vs python f-string 无零**（②设计缺陷）：`line01.wav` vs `line{i}.wav`——统一 `{i:02d}`
3. 超短句（1s「几楼？」）在 temp 修复后正常产出（此前疑似空帧实为坑 1 连带）

## 结论
**「一句话到一集」量产管线成立**：剧本文本输入→56 秒成片输出，全程两条脚本、纯 CPU、三地协同。

## v2 景别版（同日，`poTie_ep1_v2_shots.mp4` 56.5s/1.43MB）
- **景别层消除**：13 镜按分镜 JSON 的 shot_type 施加 crop 模拟（特写 0.45/近景 0.60/中景 0.72-0.75/跟镜 0.85+zoompan 呼吸；俯视上移/仰角下移中心）——画面从「静态单图」升「13 镜景别切换」
- 脚本 `tools/ep1_shots_v2.sh`（景别表从 verify/12 storyboard 提取）
- 剩余迭代项：立绘替换（I2V 协同）、多集滚动（foreshadow 卷二）
