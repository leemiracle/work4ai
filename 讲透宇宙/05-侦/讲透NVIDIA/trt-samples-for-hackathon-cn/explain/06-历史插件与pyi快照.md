# 06 — 历史插件战场（Hackathon2021/2022）与 ListAPIs pyi 快照

## 角色定位
三届赛事存档 + `cookbook/91-OldStuff` 世代博物馆 + `07-Tool/ListAPIs` 版本快照，三者共同构成"TRT 6→11 演化史"的证据层（图谱 L12+L16+L10）。Hackathon2022 是其中唯一有完整代码工事的赛道。

## 内部结构
`Hackathon2022/README.md:1` 标题即"Transformer 模型优化赛"，`:27` 写明初赛对象是 **ASR 模型 WeNet** 的 encoder/decoder（图谱导览称"GPT encoder/decoder"系口径误差），`:40` 复赛自选 Transformer 开放赛。代码工事 `Hackathon2022/code/`：`encoder.py`（201 行）与 `decoder.py`（233 行）双塔；图手术三代 `encoder-surgeonV3/V5/V6.py`（V6 在 `:34` `gs.import_onnx(onnx.shape_inference.infer_shapes(...))` 先形状推断再手术，`:451` 收官打印）；插件四组——`AttentionPlugin/AttentionPlugin.h`（656 行，自注意力+相对位置编码，`:207-247` trt_serialize_size/trt_serialize_value 序列化辅助族）、`LayerNormPlugin/`（Welford kernel）、`MaskPlugin-1output/` 与 `MaskPlugin-2output/`（同插件两种输出形态对照）；`calibrator.py:7` `class EncoderCalibrator(trt.IInt8EntropyCalibrator2)`、`:62` DecoderCalibrator——npz 读校准数据+缓存；`createFakeIOData.py`/`testEncoderAndDecoder.py` 测试对。

91-OldStuff 博物馆：`SimpleDemo-TensorRT-6/7/8.0/8.6` 四代最简示例串起 API 世代差；`DeprecatedLayers` 收藏被 MatrixMultiply+Add 组合取代的 FullyConnected/Scale/Padding 旧层；`CCLPlugin-TRT7` 是 IPluginExt 时代 CCL 插件；`LayerNormPlugin-TRT8/` 的 `testLayerNormPluginCUBV1-V4.py`+`testLayerNormPluginOneFlow.py` 五代渐进优化是插件性能教学活化石；`90-Misc/DeviceInfo` 留下 57 份社区 GPU 快照。

ListAPIs（`cookbook/07-Tool/ListAPIs/main.py`）：`:18` from tensorrt_cookbook import list_api，`:22-23` 对 tensorrt 与 tensorrt_rtx 各调一次（polygraphy 在 `:24` 注释掉），`:27` 起附带"不依赖 cookbook 的独立版"并注明须与 `utils_cookbook.py` 对齐。产出 38 份 .pyi：tensorrt 27 个版本目录（8.6.15/8.7.11/9.3/10.0→10.16/11.0/11.1；10.16 与 11.1 期起目录含 `__init__.pyi`+`tensorrt.pyi` 双件）+ tensorrt_rtx 1.4/1.5/1.6 三代 + polygraphy 0.49.26 双件 + cuda 一件。

## 外部连接
`.gitattributes:1-2` 仅对 `Hackathon2022/code/encoder.onnx`/`decoder.onnx` 启用 LFS——全仓唯一二进制模型即出自 2022 赛道；Hackathon2021 仅剩 `README.md` 一页存档；`.claude/skills/` 五个 agent 技能（trt-perf-analysis 21 件、trt-cpp-runtime-quickstart、trt-onnx-quickstart、trt-strong-typing-migration、trt-torch-quickstart）把教学仓升级为 agent 可协作活文档；cookbook 主线的 `99-Todo/chatglm-6b.md` 记录了后来 KVCache 专线（`pyTorch-KVCache-ONNX-TensorRT/main.py:27` 引用）的技术源头。

## 数据流
快照线：pip install 某版 tensorrt → `list_api("tensorrt", output_path="output/")` 反射导出 → result-tensorrt-<version>/tensorrt.pyi 冻结 → diff 相邻版本读 API 演化（如 MoE/KVCache 算子何时出现、弱类型何时废弃）。赛道线：WeNet 导出 onnx → surgeonV6 图手术拆子图/换算子 → 插件（Attention/LayerNorm/Mask）接自定义节点 → calibrator INT8 校准 → testEncoderAndDecoder 对拍。

## 设计决策
① 历史代码原样归档不迁移——世代对照本身是教学素材；② pyi 快照有意提交生成产物——"本地证据链"比 release note 可信且可 diff；③ MaskPlugin 保留 1output/2output 两目录展示同一插件的不同 I/O 契约；④ skills 层让新 agent 直接继承 TRT 版本迁移知识（如 strong-typing 迁移）。

## 新人提示
读 2022 代码先看 `Hackathon2022/HackathonGuide.md` 拿环境语境；surgeonV3→V6 的 diff 就是一部"ONNX 图手术技巧演进史"；研究 API 兼容性优先 diff ListAPIs 快照而非猜版本；注意 `encoder.onnx`/`decoder.onnx` 是 LFS 文件，浅克隆需 `git lfs pull`；91-OldStuff 的样例多数被 `.skip_unit_test` 禁用，属预期行为不是坏件。
