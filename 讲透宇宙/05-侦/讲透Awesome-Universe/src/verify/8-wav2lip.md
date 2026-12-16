# verify/8 — Wav2Lip CPU 口型同步（RATING #8，shortdrama/gameai ★）

> 2026-11-13 19:3x · 状态：**PASS——★升格「已验证」**

## 问题（RATING #8 假设）
Wav2Lip 在本机 CPU 推理可用：1 段音频+1 张人脸图→产出口型对齐视频→过场动画路径成立。

## 结果（verify/8-assets/result.mp4）
- 输入：skimage astronaut 人脸图（512²）+ 4s 合成语音（3Hz 音节包络+基频起伏，mel 特征丰富）
- 产出：**result.mp4 106KB，h264 25fps + aac，duration 4.064s**（与音频对齐）——ffprobe 验流通过
- 路径：s3fd 人脸检测→mel 驱动口型→wav2lip_gan 生成→ffmpeg 合成，全 CPU

## 配方与坑钉版（2020 仓跑 2026 栈全清单）
- **模型**：`camenduru/Wav2Lip` hf-mirror 全套 checkpoints（wav2lip_gan.pth 435MB+s3fd 89MB）——绕开 Google Drive
- **兼容补丁三处**：①`np.int`→`int`（face_detection/utils.py）②`torch.load(..., weights_only=False)`（inference.py+sfd_detector.py，torch 2.6+ 默认翻转）③`librosa.filters.mel(sr=, n_fft=)` keyword-only（audio.py）
- **venv 依赖**：torch **2.15.0+cpu 官方源**（`--index-url https://download.pytorch.org/whl/cpu`，190MB；tuna/aliyun pypi 镜像的 torch 大 wheel 会拉 780MB cuda 版且 30min+ 卡死）+numpy<2+librosa>=0.10.2
- `--static True`（不是裸 `--static`）；`--wav2lip_batch_size 8` CPU 可跑
- **双 pip 后台竞态坑**：同一 venv 两个 pip install 并行会互相覆盖——启动前 pgrep 查旧 pip

## 终判
**★核心弹药「已验证」**。dcat2 数字人线 Wav2Lip 从「悬置名单」正式钉版可用；TTS（#4）→Wav2Lip（#8）→过场动画管线两环通一环半（TTS 终验在跑）。
