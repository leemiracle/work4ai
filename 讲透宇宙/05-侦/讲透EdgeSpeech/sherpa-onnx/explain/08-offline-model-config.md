# 08 · 离线模型配置的注册与校验——offline-model-config.h + offline-model-config.cc：20 个模型族"哪个非空就校验哪个"，并没有"只能选一种"的检查

> 基于 commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/offline-model-config.h` 134 行、`sherpa-onnx/csrc/offline-model-config.cc` 269 行）。

## 角色定位

`OfflineModelConfig` 是 `OfflineRecognizerConfig.model_config` 的类型，聚合 19 个按值的模型子配置 + `telespeech_ctc` 字符串（`sherpa-onnx/csrc/offline-model-config.h:31-51`）和 7 个公共字段，是 C API/Python/JNI 三条绑定层与命令行共同的"模型段"；头文件被 59 个文件 include（csrc 下 57，grep 现查）。`Validate()` 的返回值就是 `OfflineRecognizerConfig::Validate` 的最后一棒（第 07 篇）。

## 内部结构

- `sherpa-onnx/csrc/offline-model-config.h:53-56` 公共字段默认值：`tokens` 空、`num_threads = 2`、`debug = false`、`provider = "cpu"`；`sherpa-onnx/csrc/offline-model-config.h:58-67` `model_type`（注释写明只为免二次加载模型）；`sherpa-onnx/csrc/offline-model-config.h:69-70` `modeling_unit = "cjkchar"`、`bpe_vocab`。
- `sherpa-onnx/csrc/offline-model-config.h:73-124` 27 参数全参构造：Python `py::init` 用（`sherpa-onnx/python/csrc/offline-model-config.cc:122`），C API 走默认构造 + 逐字段赋值。
- `sherpa-onnx/csrc/offline-model-config.cc:14-33` `Register` 前半：级联调用 19 个子配置的 `Register`；`sherpa-onnx/csrc/offline-model-config.cc:35-65` 后半：注册 `telespeech-ctc`、`tokens`、`num-threads`、`debug`、`provider`、`model-type`、`modeling-unit`、`bpe-vocab` 8 个选项。
- `sherpa-onnx/csrc/offline-model-config.cc:68-232` `Validate`，分五段（见数据流）。
- `sherpa-onnx/csrc/offline-model-config.cc:234-267` `ToString` 单行拼接全部子配置与公共字段。

所有权：全部按值，无指针；拷贝整个结构体即深拷贝。

## 外部连接

头文件 include 19 个 `offline-*-model-config.h`（`sherpa-onnx/csrc/offline-model-config.h:9-27`）。.cc 只 include `file-utils.h`/`macros.h`/`text-utils.h`，用 `FileExists`、`EndsWith`、`IsQnnTransducerArtifact`（`sherpa-onnx/csrc/offline-transducer-model-config.cc:20`）。`Validate` 委托 19 个子配置各自的 `Validate`。`provider` 字符串真正解析在建会话时：`StringToProvider` 小写化后不认识的名字打日志 `Unsupported string: %s. Fallback to cpu` 并退回 CPU（`sherpa-onnx/csrc/provider.cc:36-38`）。

## 数据流

1. `Register`：19 个子配置先注册，再注册 8 个公共选项；`num-threads` 帮助文案是 `Number of threads to run the neural network`（`sherpa-onnx/csrc/offline-model-config.cc:40-41`）。
2. `Validate` 第一段（`sherpa-onnx/csrc/offline-model-config.cc:78-90`）：provider ≠ rknn 时 `num_threads < 1` 直接失败，日志 `num_threads should be > 0. Given %d`；SenseVoice 模型名以 `.rknn` 结尾但 provider 不是 rknn 也失败。`sherpa-onnx/csrc/offline-model-config.cc:69-77` 注释：RK3588 上 `num_threads` 被重解释为 NPU 核选择（0/-1/-2/-3/-4）。
3. 第二段（`sherpa-onnx/csrc/offline-model-config.cc:92-100`）：provider = rknn 但 SenseVoice 模型是 `.onnx` → 失败。
4. 第三段（`sherpa-onnx/csrc/offline-model-config.cc:104-118`）：`tokens` 文件必须存在，但 funasr_nano / qwen3_asr 豁免；`modeling_unit` 为 bpe/bbpe/cjkchar+bpe 时 `bpe_vocab` 必须存在。
5. 第四段（`sherpa-onnx/csrc/offline-model-config.cc:120-199`）：按固定顺序 paraformer → nemo_ctc → whisper → fire_red_asr → tdnn → zipformer_ctc → wenet_ctc → sense_voice → moonshine → dolphin → canary → cohere → omnilingual → 其余 6 个，找**第一个**非空者直接 `return` 它的 `Validate()`；telespeech 只查文件存在。
6. 第五段（`sherpa-onnx/csrc/offline-model-config.cc:201-231`）：QNN transducer 工件必须配 `--provider=qnn`，反之 provider=qnn 时 transducer 必须是 QNN 工件；最后才轮到 `transducer.Validate()`；一个模型都没填则 `return true`。

## 设计决策

1. **短路链而非计数**：没有"已启用模型个数 == 1"的判定；同时填 sense_voice 和 paraformer，`Validate` 校验的是 paraformer，而 `Create`（第 07 篇）选的是 sense_voice——两边顺序不同，配置错了可能在运行期才炸。
2. **空配置放行**：模型段全空返回 `true`（`sherpa-onnx/csrc/offline-model-config.cc:231`），错误延迟到 `Create` 的 `Please provide a model` 才报；好处是只打印配置不建识别器的工具不会被卡。
3. **`provider` 不做白名单**：本文件只特判 rknn/qnn 两个字符串，拼写错误要到 `StringToProvider` 才静默退回 CPU。
4. **`num_threads` 语义按 provider 分叉**：CPU 下必须 ≥ 1，RKNN 下负数/0 合法，换平台时最容易踩。

## 新人提示

- `num_threads` 默认 2（`sherpa-onnx/csrc/offline-model-config.h:54`）；飞腾多核靠它提速，但 0 会被拒。
- `debug=true` 只影响加载时打印（帮助文案 `sherpa-onnx/csrc/offline-model-config.cc:43-44`），不影响识别结果。
- `model_type` 合法值见帮助文案（transducer/paraformer/nemo_ctc/whisper/tdnn/zipformer2_ctc/telespeech_ctc/fire_red_asr），填错只会多加载一次模型，不会报错。

## 附：勘误与未核实项

1. 任务书线索称 `Validate` "用已启用的模型个数判定只能选一种"：源码无此逻辑（git log -S 查无 "exactly"），实为短路委托。
2. 图谱 `Validate`/`Register` 的 calls 边各只有 12 条：源码各 19 处委托。图谱 `Register` 摘要与头文件摘要均写 19 个子配置：正确；但 `telespeech_ctc` 是裸字符串不是子配置，算第 20 个模型族。
3. 未核实项：无。
