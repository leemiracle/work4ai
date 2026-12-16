# 02 — Plugin 三件套与 INT8-QDQ 插件骨架

## 角色定位
`cookbook/05-Plugin`（31 子目录 158 件，图谱 L06）是自定义算子开发教学全景。入门以"三件套+迁移尺"为骨架：`BasicExample`（现行 V3）、`BasicExample-V2-deprecated`、`BasicExample-static-deprecated` 三代对照，`MigrationV2toV3` 用同一 Scale 插件两代实现并排展示迁移差异；`INT8-QDQ-Plugin` 则给出量化图与插件协作的接线骨架（QDP）。

## 内部结构
现行 V3 接口实证（`cookbook/05-Plugin/BasicExample/AddScalarPlugin.h:31`）：`class AddScalarPlugin : public IPluginV3, public IPluginV3OneCore, public IPluginV3OneBuild, public IPluginV3OneRuntime`——能力拆到四个子接口，`:44` getCapabilityInterface 按 PluginCapabilityType 分发，`:73` `AddScalarPluginCreator : public IPluginCreatorV3One`，`:84` createPlugin 由 PluginFieldCollection 构造。host 侧装载链（`BasicExample/main.py`）：`:22` `from tensorrt_cookbook import TRTWrapperV1, case_mark, check_array, get_plugin`，`:30` plugin_file_list 指向编译出的 `AddScalarPlugin.so`，`:35` `TRTWrapperV1(..., plugin_file_list=...)` 触发 dlopen，`:53` `tw.network.add_plugin_v3([input_tensor], [], get_plugin(...))` 进网。

QDQ 骨架（`cookbook/05-Plugin/INT8-QDQ-Plugin/main.py:25` case_int8_qdq_plugin_skeleton）：复用 AddScalarPlugin.so（`:30`），`:35-36` 显式检查 .so 存在否则 FileNotFoundError 提示"Run `make build` first"，`:43` `add_quantize(input_tensor, scale, trt.int8)` 包 Q，`:46` 起 plugin_info 字典把插件接进量化图。纯 Q/DQ 层本身的语义可在 `cookbook/tests/NetworkSerialization/test_qdqstructure.py` 看到：`:31` set_flag(BuilderFlag.INT8)，`:35` add_quantize，`:37` add_dequantize 往返。

## 外部连接
`get_plugin` 实现在 `cookbook/tensorrt_cookbook/utils_plugin.py:65`，是全部插件样例的统一取件口；序列化回归由 `cookbook/tests/NetworkSerialization/pluginv2/test_pluginv2.py` 与 `pluginv3/test_pluginv3.py` 三策略参数化覆盖；Makefile 构建 .so 是每个 C++ 插件子目录的标配。历史对照延伸到 `cookbook/91-OldStuff/LayerNormPlugin-TRT8`（V1-V4 CUB+OneFlow 五代渐进优化）与 2022 赛道 AttentionPlugin。

## 数据流
编译期：.cu/.h → make → .so；运行期：main.py → TRTWrapperV1(plugin_file_list) dlopen → get_plugin 按名字+version 取 Creator → createPlugin → add_plugin_v3 进网络 → 序列化往返时插件 serialize/deserialize 自持状态。V2 与 V3 的核心差异即能力接口拆分与 IPluginResource 生命周期。

## 设计决策
① 三代并排保留而非删旧版——迁移教学需要对照物；② 缺依赖优雅退出范式：`CuteDSLPlugin/main.py:36` 注明 `pip install nvidia-cutlass-dsl` 前置，`:42-46` try-import cupy/cutlass 失败打印 [SKIP] 继续，不炸整章测试；③ QDQ 骨架复用 BasicExample 的 .so 而非自带插件——把"量化接线"与"插件实现"两个关注点解耦。

## 新人提示
从 BasicExample 三件套起步，先 diff V2-deprecated 与现行版的 main.py 看 API 变化，再读 `MigrationV2toV3/main.py` 的并排注释；跑 INT8-QDQ-Plugin 前必须先 make 出 .so（`:36` 的报错就是护栏）；写新插件时 AddScalarPlugin.h 的四个 IPluginV3One* 子接口实现顺序就是最佳模板。若遇 `test_qdqstructure.py:23` 的 skip——那是 TRT 10.14→10.16 的官方回归记录，不是你的环境坏了。
