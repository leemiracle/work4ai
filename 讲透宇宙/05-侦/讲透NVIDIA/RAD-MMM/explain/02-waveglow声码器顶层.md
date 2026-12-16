# 02 · WaveGlow 声码器顶层：denoiser 与 DSP

## 角色定位

`vocoders/waveglow_for_LIMMITS23/` 顶层 16 文件是 WaveGlow 官方仓的完整快照加 LIMMITS 印地语改装件。角色是 mel 谱图→波形的流式声码器（LIMMITS-2023 赛道用），与主仓主推的 HiFi-GAN（`vocoders/hifigan_models.py`）构成双声码器线——README.md:35 只让用户放 HiFi-GAN，WaveGlow 线是挑战赛遗留。它不是 git submodule（引用已拍平，见 03 篇），代码与 NVIDIA/waveglow 官方仓几乎一致。

## 内部结构

核心 `glow.py`（311 行）四件套：`fused_add_tanh_sigmoid_multiply :34` 是耦合层的融合激活（tanh/sigmoid 各取半通道相乘，省 kernel launch）；`WaveGlowLoss :43` 流 NLL；`Invertible1x1Conv :62` QR 初始化的可逆 1x1 卷积；`WN :105` WaveNet 仿射耦合骨干（dilated conv+残差）；主模型 `WaveGlow :178`——mel 上采样后与音频分组拼接，`n_group % 2 == 0` 断言（`:186`），`glow.py:199-204` 循环堆 12 步流并按 n_early_every 分裂 early exit 通道，`unfold glow.py:220`/`glow.py:223` 把波形按 n_group 折叠成通道维；正向（训练）`glow.py:228` 起音频→z+logdet，逆向（推理）`glow.py:271` 起 z 采样→音频；`remove :306` 辅助剥离权重范数。训练入口 `train.py`：分布式三件从 `distributed.py` import（`train.py:33`），模型与数据 `from glow import WaveGlow, WaveGlowLoss`/`from mel2samp import Mel2Samp`（`:38-39`），checkpoint 整模型 torch.save（`train.py:52-58`——这也是 `infer_indic.py:45` 用 `torch.load(...)['model']` 直取的原因）。数据 `mel2samp.py`：`MAX_WAV_VALUE :40`=32768.0、`files_to_list :42`、`load_wav_to_torch :52`、`Mel2Samp :60` 读 wav 现算 mel+随机裁段，归一化 `:79` 与 `:103` 两处。**denoiser 是顶层唯一的改装断裂点**：`denoiser.py:2` 先 `sys.path.append('tacotron2')`，`:4` `from layers import STFT`——但解析到的 `tacotron2/layers.py` 只有 LinearNorm `:8`/ConvNorm `:21`/TacotronSTFT `:42` 三类，无 STFT；真身在 `tacotron2/stft.py:42`（Prem Seetharaman BSD-3 移植，卷积基实现 STFT/ISTFT）。正确写法就是 `tacotron2/layers.py:5` 自己的 `from stft import STFT`。STFT 类真被修好后逻辑是：`:13-15` 构造 STFT，零 mel 过 waveglow `infer sigma=0.0`（`:30`）得偏置音频，其频谱 `bias_spec` 存 buffer（`:33`），forward（`:36-39`）把输入音频 STFT 幅度减去 bias_spec×strength 再 ISTFT——与官方 WaveGlow Denoiser 的 mel 域做法不同，是 LJMITS 改装的 STFT 域变体。

## 外部连接

mel 的权威来源是中层副本 `tacotron2/layers.py:42` TacotronSTFT（`:63` mel_spectrogram 函数），Mel2Samp 消费它。改装件 `infer_indic.py:36` main：`:44-46` torch.load checkpoint 直取模型+remove_weightnorm，批量把 mel 文件声码化写 wav；`infer_ljs.py` 是 LJSpeech 对照版。`config.json`（41 行）存 n_flows/n_group/WN 配置，train.py/inference.py 启动时读。`convert_model.py` 是旧 checkpoint 迁移工具：检测 res_layers/cond_layers 旧版 WN 结构合并为 res_skip_layers。`glow_old.py` 是旧版保留。

## 数据流

训练：LJSpeech 类清单 → Mel2Samp（wav→mel+音频段对）→ WaveGlow 正向（音频侧→z）→ WaveGlowLoss NLL → 分布式 allreduce（`distributed.py`）。推理（LIMMITS 线）：RAD-MMM 出 mel → `infer_indic.py` torch.load 模型 → `WaveGlow :271` 逆向 infer（sigma 采样）→（可选）denoiser 减 bias——注意 denoiser 实际不可 import，LIMMITS 推理链只能跳过降噪步骤。

## 设计决策

①**12 步流+early exit**：每 4 步分裂 2 通道直接输出，减推理算量也减表达力，是 WaveGlow 论文配置原样；②**checkpoint 存整模型而非 state_dict**（`train.py:52-58`）：2018 年惯例，代价是加载时强依赖同版代码——`infer_indic.py:45` 必须在同仓内跑；③**denoiser 改 STFT 域**：官方版 mel 域偏置扣除要求 80 维 mel 配置匹配，STFT 域只依赖 filter_length/hop，对 LIMMITS 22khz 多配置更稳——可惜 import 写错从未生效，STFT 变体成了死代码，这解释了为何 LIMMITS 合成样本未做偏置降噪。

## 新人提示

读代码顺序：`glow.py:178` WaveGlow.__init__ 看 12 步流堆叠 → `:228/:271` 正逆向对照读（流模型的双向是理解关键）→ `mel2samp.py:60` Mel2Samp → 最后才碰 denoiser（当勘误案例读）。跑任何脚本前先修 `denoiser.py:4`（改成 `from stft import STFT`）或干脆绕开。旧 checkpoint 用 `convert_model.py` 过一遍再加载。与主仓联动时记住：`vocoders/vocoder_utils.py` 的 waveglow 分支同样会因 denoiser import 链失败，主推理线请走 hifigan 分支。
