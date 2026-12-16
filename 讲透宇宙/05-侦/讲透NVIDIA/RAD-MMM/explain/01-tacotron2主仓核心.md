# 01 · 主仓核心：tacotron2 之名的 RAD-TTS 训练/推理链

## 角色定位

主仓根目录 22 个 .py 是 RAD-MMM 真正的模型与训练代码，属 RAD-TTS 谱系（并行 flow 解码器+属性预测器），只是继承了 tacotron2 时代的类名（TacotronSTFT）与 filelist 命名习惯。任务书称之"tacotron2 主仓核心"易生误导：这里没有 Tacotron2 模型本体（那份在 `vocoders/waveglow_for_LIMMITS23/tacotron2/model.py:457`），主仓训练的是 `RADMMMFlow` 流解码器——名字里的 tacotron2 是 2018 年代 TTS 工程习惯的化石。真正挂着 tacotron2 名且不可运行的是 vendored `hparams.py`：`vocoders/waveglow_for_LIMMITS23/tacotron2/hparams.py:8` 的 `tf.contrib.training.HParams` 是 TF 1.x API，TF2 删除 contrib 后 import 即崩——本仓模型侧全 PyTorch、唯超参管理留在 TF1，这是当年 NVIDIA/tacotron2 官方仓的原始形态（模型 PyTorch、训练循环 TF）。

## 内部结构

训练入口 `tts_main.py:36` `RADTTSLightningCLI(LightningCLI)`：构造器注册 ModelCheckpoint 与两个采样回调默认值（`tts_main.py:38-40`），再用 12 条 `link_arguments`（`tts_main.py:50-62`）把 datamodule 的 sampling_rate/symbol_set/cleaner_names/phonemizer_cfg 等键自动注入 TTSModel——训练命令里数据与模型配置分开写、CLI 内自动缝合的机制就在这；`lcli()`（`tts_main.py:64-66`）是命令行启动点。编排中枢 `tts_lightning_modules.py:53` `TTSModel(LightningModule)`：训练步 `:643`、验证步 `:752`、完整采样 `sample_full :286` 与解码器采样 `sample_decoder :386`。数据侧 `data_modules.py:30` `BaseAudioDataModule` 在 setup（`:100`）里按 inspect 签名过滤把配置分发给 `data.py` 的 `Data`，输出 train/val/predict 三 loader（`:135/:142/:152`）；`DataCollate`（`data.py:616`）零填充组批，`TextOnlyData`（`data.py:793`）服务推理。模型栈三层：`models/radmmm.py:29` `RADMMM` 骨架做 `preprocess_context :103`（文本编码+说话人/口音嵌入+f0/能量拼接过 LSTM）；`decoders.py:82` `RADMMMFlow` 用 `FlowStep :36`（可逆 1x1+耦合层）堆 n_flows=8 步流（默认 `:92`，构建循环 `:115-128`），mel→z 与 z→mel 双向 forward（`:168`）。属性预测器家族在 `attribute_predictors.py`：基类 `:54`，`ConvLSTMLinearDAP :142` 与 `LSTMConvDAP :200` 两种骨干。损失 `loss.py` 按训练模式分层：注意力 CTC `:112`+二值化 `:143`+总注意力损失 `:153`、flow 基座 `RADTTSLoss :182`、属性回归 `AttributeRegressionLoss :233`、`RADMMMLoss :500` 是总装。

## 外部连接

上游依赖三方：keithito 文本前端思想（经 `tts_text_processing/cleaners.py:98` Cleaner 类落地）、RAD-TTS/Flowtron 的 data.py 改写（`README.md:123` 致谢）、zunis 样条流（`splines.py`）。声码出口在 `vocoders/vocoder_utils.py` 的 get_vocoder；文本前端出口在 `tts_text_processing/text_processing.py:71` TextProcessing。Docker 权威环境 `docker/Dockerfile:15`（pytorch 2.0.0+cu117）钉 `pytorch-lightning==2.0.2`（`:25`）。

## 数据流

训练：filelist 竖线五列 → `data.py` `Data.__getitem__`（wav→mel/f0/energy，`audio_processing.py:116` TacotronSTFT 前端）→ `DataCollate :616` 组批 → `TTSModel.training_step :643`：文本过 `common.py:425` Encoder 与 `common.py:1188` ConvAttention 出软对齐，`alignment.py` 的 mas_width1（numba JIT）转硬对齐，flow 路 flow NLL、属性路 `AttributeRegressionLoss`，注意力按 binarization 调度加权（`RADMMM_model_config.yaml` 25k iter 起）。推理：`TextOnlyData :793` 读 JSON transcript → `sample_full :286`（先各属性预测器出 duration/f0/energy，再按 duration 展开过 `RADMMMFlow` 逆向采样）→ synth 声码化出 wav。

## 设计决策

三个决策值得注意：①** Lightning link_arguments 替代 RAD-TTS 的 JSON config**——上游 radtts 用 train_config/data_config 四段 JSON（这也是 `scripts/compute_speaker_prosody_statistics.py:126-140` 没跟上的原因），本仓全面 YAML+CLI 装配，配置即类签名；②**n_text_dim 520=512+8**——accent 嵌入直接拼进文本编码维度（`RADMMM_model_config.yaml:14`），而非 RADTTS 把 accent 送解码器（`:7-9` 的开关组），多口音建模从"解码条件"提前到"文本表征"；③**保留 tacotron2 命名**——降低 RAD-TTS 老用户迁移成本的工程妥协，代价是新人误读（本篇开头勘误）。

## 新人提示

跑通优先序：README.md:51 的 decoder 训练命令 → 属性预测器训练（README.md:56，四配置连挂）→ `inference.ipynb` 走一遍交互推理。三个坑：`data.py:209-210` 的 pdb.set_trace 残留会在 phonemizer_dicts 非 None 时挂起 Dataloader；vendored tacotron2 副本整体是死代码别 import；`requirements.txt` 是 236 行 pip freeze 快照，重建环境建议直接用 `docker/Dockerfile:15` 基底。
