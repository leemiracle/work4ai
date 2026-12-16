# RAD-MMM Onboarding（NVIDIA 印地语 TTS 多说话人线）

> 图谱基线：561 节点 / 847 边 / 7 层 / 12 步 tour @ commit adc9ad93a4036614b7899e38801a2ff84d464a4a。仓根 `/usr-data/data2/repos/agent-repos/NVIDIA/RAD-MMM`。

## 1. 定位：印地语 TTS 挑战赛打底的多语种多口音多说话人 TTS

RAD-MMM（**M**ulti-lingual **M**ulti-accented **M**ulti-speaker TTS）是 NVIDIA ADLR 组（README.md:108）的 PyTorch Lightning 仓，对应 RAD-MMM（arXiv 2301.10335，README.md:132）与 VANI（README.md:134）论文。直接场景是 **LIMMITS-2023 印度语言 TTS 挑战赛**（`datasets/22khz-limmits-nonparallel.json:20`）；但训练配置实为**七语种开源拼盘**（58698 prompts，README.md:20-29），印地语仅 8237 条（README.md:26）——开源数据预训练、服务印度赛道的实验仓，README.md:2 自述 "Intended to be released publically"，整理未竟。

模型是 RAD-TTS 一系并行 flow：`decoders.py:82` `RADMMMFlow`（n_flows=8，`decoders.py:92`）继承 `models/radmmm.py:29` 骨架（上下文预处理 `models/radmmm.py:103`，双向 forward `decoders.py:168`）；四属性预测器在 `attribute_predictors.py`。声码器主推 HiFi-GAN（`vocoders/hifigan_models.py`），LIMMITS 线另带 WaveGlow 拼盘（第 3 节）。卖点是逐属性说话人混搭：`decoder/duration/f0/energy_spk_id` 四键（README.md:63，实现 `data.py:882-885`、`data.py:901-904`）。

## 2. 主仓核心：tacotron2 的名字，RAD-TTS 流的实际

满仓 tacotron2 残迹（类名/filelist 命名），真正训练链是 Lightning：`tts_main.py:36` `RADTTSLightningCLI` 用 `link_arguments` 把 sampling_rate/symbol_set/cleaner_names 等 12 条参数从 datamodule 自动注入模型；编排中枢 `tts_lightning_modules.py:53` `TTSModel`（training_step `:643`、validation_step `:752`、采样 `sample_full :286`/`sample_decoder :386`）。数据侧 `data_modules.py:30` 管三类 loader（`:135/:142/:152`），底座 `data.py` 的 `Data`/`DataCollate :616`/`TextOnlyData :793`。音频前端 `audio_processing.py`（`griffin_lim :79`/`TacotronSTFT :116`/可学习基 `STFT :192`）。

真正叫 tacotron2 且**不可运行**的在 vendored 副本：`vocoders/waveglow_for_LIMMITS23/tacotron2/hparams.py:8` 用 `tf.contrib.training.HParams`——TF 1.x 专属、TF2 已删 contrib，import 即崩（2018 官方仓原样：模型 PyTorch、超参 TF 的混搭年代）。

## 3. LJMITS23 waveglow 拼盘：82 文件递归 submodule 快照

`vocoders/waveglow_for_LIMMITS23/` 82 文件（图谱 L02 最大子树），三份 .gitmodules 拼出组织真相：顶层 `.gitmodules:1` 声明 submodule **tacotron2**，`tacotron2/.gitmodules:1` 声明 **waveglow**，`tacotron2/waveglow/.gitmodules:1` 再声明 **tacotron2**——waveglow↔tacotron2 互相引用的递归 submodule，被拍平成四层快照（waveglow/tacotron2/waveglow/tacotron2）。

顶层是 WaveGlow 官方 + **LIMMITS 印地语改装**：`glow.py` 四件套（`WaveGlowLoss :43`/`Invertible1x1Conv :62`/`WN :105`/主模型 `WaveGlow :178`，12 步流+early exit，正逆向 `:228/:271`）；训练 `train.py:38`；改装件 `infer_indic.py`（+`remove_weightnorm`，`infer_indic.py:44-46`）与 `infer_ljs.py`。**denoiser 断裂**：`denoiser.py:4` `from layers import STFT`，但 `sys.path.append('tacotron2')`（`denoiser.py:2`）解析到的 `tacotron2/layers.py` 只有 LinearNorm/ConvNorm/TacotronSTFT（`:8/:21/:42`），无 STFT——真身在 `tacotron2/stft.py:42`；正确写法即 `tacotron2/layers.py:5` 自己的 `from stft import STFT`。无论工作目录怎么摆都 ImportError（深层 `tacotron2/waveglow/denoiser.py` 同病）。

## 4. 三层 vendored 副本差异图谱

| 层 | 路径 | 身份 | 差异点 |
|---|---|---|---|
| 1 | `waveglow_for_LIMMITS23/` | WaveGlow+LIMMITS 改装 | 独有 `infer_indic.py`/`infer_ljs.py` |
| 2 | `tacotron2/` | tacotron2 官方 | `train.py`/`hparams.py`(TF1.x)/`text/` keithito 前端/filelists/Dockerfile(cuda10+apex) |
| 3 | `tacotron2/waveglow/` | WaveGlow 再副本 | 与顶层同构 |
| 4 | `tacotron2/waveglow/tacotron2/` | tacotron2 再副本 | **独有 `fp16_optimizer.py`**（apex 前身）；余与第 2 层近同构 |

副本只服务 LIMMITS 声码器线；主仓自用 `vocoders/` 三件 HiFi-GAN 套件（`hifigan_models.py`/`hifigan_denoiser.py`/`hifigan_utils.py` + 3 行 `hifigan_env.py`）与调度中枢 `vocoder_utils.py`（`get_vocoder :73` 按类型+说话人映射加载、`get_audio_for_mels :34` 统一接口）。`vocoder_utils.py:25-26` 把 `waveglow_for_LIMMITS23/tacotron2` 挂进 sys.path，而 import 的 hifigan 模块全在 `vocoders/` 下——纯命名空间污染。

## 5. tts_text_processing 副本

根级 `tts_text_processing/` 12 件是文本规范化副本（上游 radtts/NeMo 系），核心增量在 `symbols.py:188` `get_symbols`：上游 `english_basic :193`/`english_expanded :207`/`radtts :215` 外新增三个 RAD-MMM 符号集——`radmmm :224`、`radmmm_phonemizer_exhaustive :276`、`radmmm_phonemizer_marker_segregated :342`（多语 IPA+声调+marker 分隔；训练用第三个，`configs/RADMMM_opensource_data_config_phonemizerless.yaml:120`）。中枢 `text_processing.py` `TextProcessing` 聚合 Cleaner（`cleaners.py` 11 原子函数+radtts_cleaners 预设）、CMU/ipa-dict 双词典、Espeak phonemizer 后端。英文特化件照搬 keithito（`abbreviations.py` 19 正则、`numerical.py` 12 函数等）；`cmudict-0.7b`（134111 行）与 `heteronyms`（413 行）随仓分发。

## 6. 数据资产：manifest→filelist→speaker_stats 三级

- **manifest**（datasets/ 根 6 JSON）：`data.py:246` `load_data` 消费的 datasets dict（basedir/audio_dir/filelist/language/license 等）。**坑**：basedir 是作者内部绝对路径 `/home/dcg-adlr-rbadlani-data/...`（`datasets/22khz-limmits-nonparallel.json:3`），必手改。
- **filelist**（datasets/opensource/ 37 件）：`audiopath|text|speaker|emotion|duration` 竖线五列，多带 `_phonemized` 孪生版（文本列已转 IPA）。
- **speaker_stats**（8 JSON）：每说话人 f0/energy 线性+对数统计。**图谱摘要勘误**：图标"空占位待生成"，盘上实为真数据——`Hindi_F-other.json:1` 九键统计齐全（f0_median 139.29、n_files 100），`collated_stats.json`/`opensource_collated_stats.json` 分别汇总 LIMMITS 与开源说话人。消费点 `configs/RADMMM_opensource_data_config_phonemizerless.yaml:168`。

## 7. 配置群：19 YAML 与 filelist_basdir 笔误

三轴分族：**模型轴**（RADMMM vs RADTTS 基线——accent 进编码器 vs 进解码器，`RADMMM_model_config.yaml:7-9`；encoder_embedding_dim 520=512+8 accent 维 `:14`）、**预测器轴**（四属性 × 双系，RADTTS 系无 accent 嵌入、kernel 更宽）、**数据轴**（LJS 16k/22k、opensource、phonemizerless）、**训练器轴**（seed 42/DDP/val_check_interval 500）。speaker 三键：`speaker_ids :148`（null=自动编号）、`speaker_map :164`（推理时手动指定训练期映射，README.md:65）、`speaker_stats_path :168`；模型侧 `n_speakers: 7`/`n_accents: 7`/`n_accent_dim: 8`（`RADMMM_model_config.yaml:4-6`）+说话人口音交叉协方差正则（`:56-60`）。

**filelist_basdir 笔误**：`data.py:251` 读 `filelist_basedir`（正确拼写），旧版 `configs/opensource_data_16khz.yaml:5`（:11-84 共 14 处）全写成 `filelist_basdir`——丢一个 e，加载必 KeyError；新版 `RADMMM_opensource_data_config_phonemizerless.yaml:9` 已修正。另两处失效引用：配置 `:173` 与 README.md:39 引用的 scripts/ 两个文件实际都不存在（scripts/ 仅两件）。

## 8. 陷阱勘误清单（动手前必读）

1. **pdb.set_trace 残留**：`data.py:209-210`——phonemizer_dicts 非 None 时 Dataloader 初始化即断点挂起。
2. **compute_speaker_prosody 三重不可运行**（`scripts/compute_speaker_prosody_statistics.py`）：`:30` `from train import ...`——主仓无 train.py（入口已改 tts_main.py），ModuleNotFoundError；`:74` 模块级函数里用 `self.unpack_batch`（NameError）；`:126-140` 期望 RAD-TTS 四段 JSON config，与仓内 19 个 YAML 全不兼容——radtts 搬来未适配的孤儿脚本。
3. **denoiser STFT 断裂**（第 3 节）；**hparams TF1.x**（第 2 节）。
4. **GPL phonemizer 不随仓**：仓 MIT（README.md:144），bootphon/phonemizer 是 GPL，README.md:112 明示 "without modifications, is separately used"——独立分发（同 org 的 RAD-MMM-phonemizer 仓，Dockerfile:25）。无 Espeak 走 ipa-dict 词典路线。
5. **manifest 内部路径/speaker_stats 非空**（第 6 节）；**filelist_basdir+失效引用**（第 7 节）。

上手路径：README.md:51 训练命令 → tts_main.py 链路 → data.py 管线 → configs/ 配置轴 → LIMMITS 拼盘考古。
