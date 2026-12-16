# 01 · ONNX Runtime 会话创建与 Provider 分发——session.cc：所有模型 `Ort::SessionOptions` 的唯一出口

> 基于 sherpa-onnx commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/session.cc`）。

## 角色定位

`session.cc` 是 csrc 层**所有 ORT 会话选项的工厂**。每个模型类都在构造函数初始化列表里调 `GetSessionOptions(config)`，再用返回值建 `Ort::Session`——流式 zipformer2 的三个图各拿一份选项，见 `sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:41-43`。grep 现查 60 个模型文件里共 149 处调用（不含 `session.cc`/`session.h` 自身；含则 62 个文件 161 处）。

对飞腾 ARM 无 GPU 选型，这里是**线程数落到 ORT 的唯一位置**：`sherpa-onnx/csrc/session.cc:248` 与下一行分别设 intra/inter 线程数；而 CPU 分支 `sherpa-onnx/csrc/session.cc:336-337` 什么都不做，图优化、内存 arena 全取 ORT 默认值。

## 内部结构

按源码顺序列六个辅助函数（四个 `static`；`BuildCudaProviderOptions` 与四参 `GetSessionOptionsImpl` 非 static，声明在 `sherpa-onnx/csrc/session.h:32` 与 `sherpa-onnx/csrc/session.h:46`），均无状态：

- `sherpa-onnx/csrc/session.cc:38-46` `OrtStatusFailure`：TensorRT 失败日志，文案写死 "TensorRT"。
- `sherpa-onnx/csrc/session.cc:48-104` `ParseConfigFile`：读 provider 配置文件（每行 `key=value`），打不开则 `_Exit(-1)`。
- `sherpa-onnx/csrc/session.cc:106-142` `SplitProviderAndConfig`：按首个 `:` 切 `name:config_path` 再调上一函数；`DEBUG=1` 打印全部键值。
- `sherpa-onnx/csrc/session.cc:157-167` `BuildCudaProviderOptions`：非 static、供测试；`emplace` 填默认值，配置文件的键优先。
- `sherpa-onnx/csrc/session.cc:184-224` `AppendCudaProviderV2`：在 `#if ORT_API_VERSION >= 12` 内，C API 三步 Create/Update/Append。
- `sherpa-onnx/csrc/session.cc:233-634` 四参 `GetSessionOptionsImpl`：主体 402 行；三参版只补 `nullptr` 转发。
- `sherpa-onnx/csrc/session.cc:636-680` 五个 `GetSessionOptions` 重载（Online 两版/OfflineLM/OnlineLM/num_threads+str）；头文件另有 2 模板。

所有权：全部**按值返回**（`sherpa-onnx/csrc/session.cc:633`），调用方存为成员；`provider_config`、`cuda_provider_info` 是裸指针入参，可为空。

## 外部连接

include：自身头 `session.h`，另有 `file-utils.h`、`macros.h`、`provider.h`（九值枚举 `sherpa-onnx/csrc/provider.h:17-27`）、`text-utils.h`；四个平台头按宏引入。调用：`StringToProvider`，未识别字符串回落 CPU（`sherpa-onnx/csrc/provider.cc:37-38`）。被 67 个文件 include（图谱口径；源码连 `session-test.cc` 共 68），在线链路上的有 `online-recognizer-impl.cc`、各 `online-*-transducer-model.cc`、`sherpa-onnx/csrc/silero-vad-model.cc:25`。

## 数据流

以 `GetSessionOptions(config, "decoder")` 为例：

1. `sherpa-onnx/csrc/session.cc:642`：provider 为 `trt` 且 decoder/joiner → 改 `"cuda"`（`sherpa-onnx/csrc/session.cc:648-652`）；为 `openvino` 且 decoder/joiner → 改 `"cpu"`。
2. 四参版：拆 provider 名与配置 map，`StringToProvider` 转枚举。
3. 构造 `sess_opts`，立刻设 intra/inter 线程数，取 `GetAvailableProviders()` 拼日志串（`sherpa-onnx/csrc/session.cc:252-256`）。
4. 五个通用键（GraphOptimizationLevel 等）逐个消费并 `erase`（`sherpa-onnx/csrc/session.cc:259-300`）；`SessionConfig.` 前缀键去前缀后 `AddConfigEntry` 直通 ORT（`sherpa-onnx/csrc/session.cc:311-330`）。剩余键留给 provider。
5. `switch (p)`（`sherpa-onnx/csrc/session.cc:335`）：CPU 直接 `break`；其它分支 append EP，失败只打日志。
6. 返回；调用方用它建 `Ort::Session`。

## 设计决策

1. **单一汇聚点 + 大 switch**。所有后端分发集中在一个 402 行函数，新模型自动获得全部 provider；代价是每加一个 EP 都要改这里，且 case 内平台 `#if` 使各平台编译结果不同。
2. **配置键"先通用后 provider"两级消费**。剩余键原样给 EP（注释 `sherpa-onnx/csrc/session.cc:443-449`）。TRT→CUDA 故意 fallthrough（`sherpa-onnx/csrc/session.cc:428-429`）时传空 map，防止 TRT 键被 CUDA 拒收。
3. **CPU 分支刻意为空**。CPU EP 是默认 EP 无需 append，但也意味着没有 CPU 专属开关，只能靠配置文件通用键和 `SessionConfig.` 直通（如 `mlas.disable_kleidiai`）。
4. **线程数统一**。`num_threads` 同时设 intra 与 inter；唯一例外 SpacemiT 分支把两者改成 1、线程交给 EP 自建（`sherpa-onnx/csrc/session.cc:550-552`）。CPU 用户的 `num_threads` 默认 1（`sherpa-onnx/csrc/online-model-config.h:28`）。
5. **失败语义分两档**。EP 挂载失败只打日志回落 CPU；配置文件打不开则 `_Exit(-1)`。前者静默是 `CudaProviderInfo` 存在的原因。OpenVINO 成功后才关 ORT 图优化，回落 CPU 时保留（`sherpa-onnx/csrc/session.cc:615-623`）。

## 新人提示

- 注释 `sherpa-onnx/csrc/session.cc:66-67` 说支持 "legacy key:value"，但解析只找 `=`（`sherpa-onnx/csrc/session.cc:86`），这种行会被跳过，配置一律用 `=`。
- provider 字符串按**首个**冒号切，Windows 盘符路径会被截断。
- 调试：`DEBUG=1` 打印全部配置；"Available providers" 只在失败时打印；`ProfilingFilePrefix=xxx` 开启 ORT profiling。
- 飞腾走 CPU 空分支，真正影响性能的参数只有 `num_threads`。
- 新增 provider 要同步改 `provider.h`、`provider.cc`、本文件 switch。

## 附：勘误与未核实项

1. 笔记称两函数"各有 num_threads 与 bool debug 两版重载"（NOTES-DIGEST.md:65）：第二版多出的是 `CudaProviderInfo *` 出参，非 `bool debug`。
2. 图谱 `SplitProviderAndConfig` 摘要称"按分号拆键值对"：实为按 `:` 切 provider 名与配置文件路径（`sherpa-onnx/csrc/session.cc:116-122`）。
3. 图谱 `GetSessionOptions` lineRange=[642,667]、笔记称"6 重载+2 模板"：`.cc` 内实为 5 个非模板重载（`sherpa-onnx/csrc/session.cc:636-680`）。
4. 图谱缺 `OrtStatusFailure` 节点，`GetSessionOptions` 只建了 [642,667] 一个节点、三参版 `GetSessionOptionsImpl`（`sherpa-onnx/csrc/session.cc:226-231`）也无节点；`session.h` 的 imports 入边 67 条正常，但 `session.cc` 的 calls 边只有 5 条且全在文件内部（`GetSessionOptionsImpl` → `ParseConfigFile`/`SplitProviderAndConfig`/`BuildCudaProviderOptions`/`AppendCudaProviderV2`、`BuildCudaProviderOptions` → `CudnnConvAlgoSearchToString`），60 个文件 149 处 `GetSessionOptions` 调用一条没建。
5. 未核实项：无。
