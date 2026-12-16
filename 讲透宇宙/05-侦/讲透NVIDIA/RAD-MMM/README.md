# 讲透 RAD-MMM（NVIDIA）

> NVIDIA RAD-MMM——**LIMMITS-2023 印度语言赛道 TTS 模型线**：Lightning 训练链+tacotron2/waveglow 双族**四层 vendored 副本**（含 LJMITS23 拼盘递归 submodule 拍平真相）+tts_text_processing 三符号集增量+19 YAML 谱系+开源数据拼盘。GPL phonemizer 剥离至独立仓（见 讲透RAD-MMM-phonemizer）。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-16 | 仓内 `.understand-anything/knowledge-graph.json`：**561n/847e/7 层/12 步 tour**，双 validate 0/0，fingerprints 197@adc9ad93 |
| onboarding | ✅ 2026-11-16 | `onboarding/ONBOARDING.md`（8 节 5993 字不计空格，45 锚） |
| explain 6 篇 | ✅ 2026-11-16 | `explain/01-06` 合计 **18959 字符**，117 锚（18+2 处抽验全命中） |

## 战况（25 批，跨两次 1302/1308 零损失）

批 1 拆 4 parts；LJMITS23 拼盘 82 文件单独成层；三层→四层 vendored 副本差异逐文件标注。

## 甄别精选（源码级实证）

1. **四层 vendored 副本谱系**：tacotron2/waveglow 双族×主仓+LJMITS 中层+最深层（三份 .gitmodules 铁证的递归 submodule 拍平；fp16_optimizer.py 仅存最深层=apex 前史化石）
2. **hparams.py:8 tf.contrib 依赖=TF1.x 不可运行钉版**；link_arguments 装配机制
3. **denoiser.py:4 双重断裂**：`from layers import STFT`——layers 无 STFT，真身在 stft.py:42
4. **14 处 filelist_basdir 拼写笔误**（opensource_data_16khz.yaml:5 起）——data.py:251 只认 basedir
5. **compute_speaker_prosody_statistics.py 三重不可运行归因**：import train 无目标/:74 模块级 self/四段 JSON config 与 19 YAML 不兼容（移植残留）
6. **speaker_stats 8 件是真数据非空占位**（写手推翻批阶段笔记：Hindi_F-other.json 九键统计齐全）
7. data.py:209-210 残留 pdb.set_trace；README:39 引用的 scripts/phonemize_text.py 不在主仓（真身在 phonemizer 独立仓——GPL 剥离闭环）
8. tts_text_processing vs 上游=radmmm 三符号集增量（marker_segregated 实际在用）+双 G2P 路线

## 分层速览（7 层，197 文件节点）

根治理核心 → LJMITS waveglow 拼盘(82) → 其他 vocoder → 开源数据集(37) → 说话人统计+外围(14) → 19 配置(19) → tts_text_processing(12)

*2026-11-16 · cuda-stack-第七轮会话（舰队 · 三连 VII）*
