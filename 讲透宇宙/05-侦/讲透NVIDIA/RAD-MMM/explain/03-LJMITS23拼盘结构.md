# 03 · LJMITS23 拼盘：82 文件的组织与 tacotron2 中层副本

## 角色定位

`vocoders/waveglow_for_LIMMITS23/` 是全仓最大子树（图谱 L02，82 文件），本质是 **waveglow↔tacotron2 互相引用的递归 git submodule 被一次性拍平的快照**。三份 .gitmodules 是铁证：顶层 `vocoders/waveglow_for_LIMMITS23/.gitmodules:1` 声明 submodule tacotron2（url=github.com/NVIDIA/tacotron2）；中层 `tacotron2/.gitmodules:1` 声明 waveglow；深层 `tacotron2/waveglow/.gitmodules:1` 再声明 tacotron2——官方两仓的 README 互引对方做 mel 前端/声码器，submodule 互指会无限递归，快照在第四层截断。这个结构是 2018-2019 年 NVIDIA TTS 工程生态的活化石。

## 内部结构

四层拆解（自外向内）：

**第 1 层 waveglow 根（16 文件）**：glow.py/train.py/inference.py/mel2samp.py/distributed.py/denoiser.py/convert_model.py/glow_old.py + config.json/LICENSE/README/requirements + LIMMITS 改装件 infer_indic.py/infer_ljs.py（详见 02 篇）。

**第 2 层 `tacotron2/`（28 文件）——tacotron2 官方仓副本，本篇主角**：模型 `model.py`（529 行）含卷积编码器 `Encoder model.py:149` 与顶层 `Tacotron2 model.py:457`（位置敏感注意力+Prenet/Postnet+自回归解码器）；超参 `hparams.py:8` 用 `tf.contrib.training.HParams`（TF1.x，import 即崩——但这无妨，本层在拼盘里只当 mel 库用）；mel 前端 `layers.py`（LinearNorm `:8`/ConvNorm `:21`/TacotronSTFT `:42`，mel_spectrogram 在 `layers.py:63`）；可学习 STFT `stft.py:42`；数据 `data_utils.py`（`TextMelLoader data_utils.py:11`/`TextMelCollate data_utils.py:67`）；文本前端 `text/__init__.py`（keithito text_to_sequence，cleaner 链+花括号 ARPAbet+EOS）；训练 `train.py`（TF 依赖，同 hparams 不可运行）；配套 logger.py/loss_function.py（双路 mel MSE+gate BCE）/loss_scaler.py/multiproc.py/plotting_utils.py/utils.py，以及 LJSpeech `filelists/` 三件、demo.wav、`inference.ipynb`、历史 `Dockerfile`（pytorch nightly+cuda10.0+ADD apex 源码编译——fp16 时代产物）。

**第 3 层 `tacotron2/waveglow/`（14 文件）**：waveglow 官方再副本（glow.py/train.py/inference.py/mel2samp.py/denoiser.py/convert_model.py/glow_old.py/config.json 等），与第 1 层同构；denoiser.py 同样带 `from layers import STFT` 断裂。

**第 4 层 `tacotron2/waveglow/tacotron2/`（24 文件）**：tacotron2 再副本，`model.py` 增至 540 行（与第 2 层近同构、行号略移），**独有 `fp16_optimizer.py`**：`FP16_Module fp16_optimizer.py:43` 半精度包装与 `FP16_Optimizer fp16_optimizer.py:51`（FP32 主权重拷贝+动态 loss scaling，委托 loss_scaler）——这是 NVIDIA apex 出现前的官方 fp16 方案，只在最深一层出现，考古价值最高。

## 外部连接

第 2 层是拼盘内部事实上的 mel 权威：第 1 层 `denoiser.py:2` sys.path.append('tacotron2')、mel2samp 的 TacotronSTFT 都解析到这里。主仓侧 `vocoders/vocoder_utils.py` 也会把 `waveglow_for_LIMMITS23/tacotron2` 挂进 sys.path。第 2 层 filelists 是 LJSpeech 原始三列格式（audiopath|text|编号），与主仓 datasets/opensource 的五列格式不同源。

## 数据流

拼盘自身的训练链（考古向）：filelists → `TextMelLoader data_utils.py:11`（text_to_sequence+mel_spectrogram）→ `TextMelCollate data_utils.py:67` 组批 → `Tacotron2 model.py:457` 前向 → loss_function.py 双路 MSE——这条链因 TF1.x hparams 而死。实际活着的链只有两条：mel 生产（`layers.py:63` 被第 1 层 Mel2Samp 调用）与 LIMMITS 推理（infer_indic.py 只需 glow.py）。

## 设计决策

①**递归 submodule 拍平而非裁剪**：作者要 waveglow 推理件，但其依赖闭包拖出 tacotron2→waveglow→tacotron2 三层，快照式拷贝（保 .gitmodules 但内容物化）是当时最省事的固化方式，代价是 82 文件里约七成与主任务无关；②**中层只当 mel 库**：`layers.py:42` TacotronSTFT 是唯一被顶层真实消费的部件，model.py/train.py 整体闲置；③**fp16_optimizer 只在第 4 层**：官方两仓不同年代快照的偶然叠加，非刻意选择——差异图谱是 submodule 版本考古的天然材料（第 2 层对应官方较早提交，第 4 层对应较晚带 fp16 的提交）。

## 新人提示

把这片当博物馆：先读三份 .gitmodules 理解结构，再对照第 2/4 层 model.py（529 vs 540 行）看官方演进（fp16 引入），最后看 `fp16_optimizer.py:51` 感受 apex 前史。不要试图运行任何 tacotron2 副本（hparams.py:8 TF 断裂）；不要引用第 2 层的 keithito text 前端做新项目（主仓已有更全的 `tts_text_processing/` 多语版）；改动请只发生在第 1 层改装件（infer_indic.py）。统计口径：82 文件含 LICENSE/README/.gitmodules/logo/png/wav/ipynb 等非代码件，代码件约 60。
