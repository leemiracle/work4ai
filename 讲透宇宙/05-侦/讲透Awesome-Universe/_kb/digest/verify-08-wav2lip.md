---
unit: verify-08-wav2lip
title: 验证 8：Wav2Lip CPU 口型同步（shortdrama）
type: record
source: verify/8-wav2lip.md
level: 工程
topics: [验证记录, shortdrama 线, Wav2Lip, CPU 口型同步, wav2lip_gan, s3fd 人脸检测, 兼容补丁, torch CPU 官方源, librosa, 双 pip 竞态, 悬置名单升格]
related: [verify-04-gpt-sovits-cpu, verify-13-end-to-end, verify-16-episode1, card-shortdrama, card-gameai]
---
# 验证 8：Wav2Lip 在本机纯 CPU 跑通「1 段音频＋1 张人脸图→口型对齐视频」，★升格「已验证」（21 行）
2026-11-13 19:3x 的 RATING #8 验证（L3、L6）：4 秒合成语音驱动一张测试人脸图，产出 4.064s 的 h264 视频，全链 CPU（L10-11）。对 agent 的用处：这是「2020 仓跑 2026 栈」的完整踩坑清单（L13）——三处兼容补丁、torch 装法、参数写法、双 pip 竞态，照抄即可省掉重踩（L15-18）。

## 根本价值
回答「Wav2Lip 在没有 GPU 的本机能不能推理」（L6）。独特之处是把「可用」钉到了流级证据上——h264 25fps＋aac、时长 4.064s 与音频对齐、ffprobe 验流通过（L10），并据此把 dcat2 数字人线的 Wav2Lip 从「悬置名单」钉版可用（L21）。

## 关键结论
- 假设（RATING #8）：Wav2Lip 在本机 CPU 推理可用，即 1 段音频+1 张人脸图→口型对齐视频→过场动画路径成立（L6）。
- 输入：skimage astronaut 人脸图（512²）＋4s 合成语音（3Hz 音节包络+基频起伏）（L9）。
- 产出：`result.mp4` 106KB，h264 25fps + aac，duration 4.064s（与音频对齐），ffprobe 验流通过（L10）。
- 推理路径：s3fd 人脸检测→mel 驱动口型→wav2lip_gan 生成→ffmpeg 合成，全 CPU（L11）。
- 模型来源：`camenduru/Wav2Lip` 的 hf-mirror 全套 checkpoints（wav2lip_gan.pth 435MB＋s3fd 89MB），绕开 Google Drive（L14）。
- 兼容补丁三处：①`np.int`→`int`（face_detection/utils.py）；②`torch.load(..., weights_only=False)`（inference.py+sfd_detector.py，torch 2.6+ 默认翻转）；③`librosa.filters.mel(sr=, n_fft=)` keyword-only（audio.py）（L15）。
- venv 依赖：torch 2.15.0+cpu 走官方源 `--index-url https://download.pytorch.org/whl/cpu`（190MB）；tuna/aliyun pypi 镜像的 torch 大 wheel 会拉 780MB cuda 版且 30min+ 卡死；另加 numpy<2＋librosa>=0.10.2（L16）。
- 参数写法：`--static True`（不是裸 `--static`）；`--wav2lip_batch_size 8` CPU 可跑（L17）。
- 双 pip 后台竞态坑：同一 venv 两个 pip install 并行会互相覆盖，启动前先 pgrep 查旧 pip（L18）。
- 终判：★核心弹药「已验证」；TTS（#4）→Wav2Lip（#8）→过场动画管线两环通一环半，TTS 终验在跑（L21）。

## 去哪查
- L1-4 文首：日期（2026-11-13 19:3x）与状态行
- L5-7 问题：RATING #8 假设
- L8-12 结果：输入、产出视频规格、推理路径
- L13-19 配方与坑钉版：L14 模型／L15 兼容补丁／L16 venv／L17 参数／L18 双 pip 竞态
- L20-21 终判

## 何时来查
- 问「没有 GPU 能不能跑开源口型同步，怎么装」→ 先读本 digest，再读 L13-19
- 问「Wav2Lip 在新 torch／numpy／librosa 上报错怎么改」→ 读 L15-16
- 问「Wav2Lip 这条弹药在评级里算验证过没有」→ 读 L20-21，并对照 card-shortdrama 的 S2 层

## 局限与勘误
- 验证用的是测试脸与合成语音（L9）：证明的是机制可用，不是成品画面或成品音色。
- 写本件时 TTS 环节仍在终验（L21 的「一环半」）；TTS 层的终果记在 verify-04-gpt-sovits-cpu。
- CPU 推理一段视频要多久，源件未记录；只有产出的时长与体积（L10）。
- 源件未见验收 caveat。
