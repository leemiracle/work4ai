# 10 · Python 绑定——sherpa-onnx.cc + online-recognizer.cc：一个扁平模块 `_sherpa_onnx`，所有类注册进同一个 `m`，可选功能用 `py::none()` 占位

> 基于 commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/python/csrc/sherpa-onnx.cc` 131 行、`sherpa-onnx/python/csrc/online-recognizer.cc` 257 行）。

## 角色定位

`PYBIND11_MODULE(_sherpa_onnx, m)`（`sherpa-onnx/python/csrc/sherpa-onnx.cc:54`）是 pip 包 `sherpa_onnx.lib._sherpa_onnx` 的唯一入口：只做聚合，不含类定义。每个功能一个 `PybindXxx(py::module *)`，入口按固定顺序逐个调用。飞腾项目用 Python 做原型验证走的就是这层，底层与 C API 同一套 csrc。

## 内部结构

- 入口：模块 doc；无条件注册前半 25 个（在线 + 离线 + VAD）`sherpa-onnx/python/csrc/sherpa-onnx.cc:57-84`；TTS 条件块 `sherpa-onnx/python/csrc/sherpa-onnx.cc:86-102`（开 TTS 时 2 个注册，否则 11 个 `py::none()` 占位）；说话人嵌入与语种识别 3 个无条件注册 `:104-106`；说话人日志条件块 `:108-122`（3 个注册，否则 8 个占位）；其余 4 个无条件注册加 `PybindVersion` 收尾 `:124-128`。条件块之外共 8 个，无条件 33 + 条件 5 = 38。
- `online-recognizer.cc` 三段：`R"doc"` 文档字符串常量；`PybindOnlineRecognizerResult` `sherpa-onnx/python/csrc/online-recognizer.cc:137-175`（10 个只读属性 + `__str__`/`as_json_string`）；`PybindOnlineRecognizerConfig` `sherpa-onnx/python/csrc/online-recognizer.cc:177-214`（16 参 `py::init`，其中 12 个带默认值 + 16 个 `def_readwrite` + `__str__`）；`PybindOnlineRecognizer` `sherpa-onnx/python/csrc/online-recognizer.cc:216-255`（构造、`create_stream` 两重载、`is_ready`、`decode_stream`、`decode_streams`、`get_result`、`is_endpoint`、`reset`）。

所有权：`create_stream` 返回 `unique_ptr<OnlineStream>`，pybind 默认策略 take_ownership——Python 对象持有 C++ 流，GC 时 `delete`；`get_result` 按值返回 `OnlineRecognizerResult` 独立快照；`decode_streams` 参数 `std::vector<OnlineStream*>` 只借用指针。

## 外部连接

入口 include 33 个 python/csrc 头 + TTS 2 个 + 说话人日志 3 个（`sherpa-onnx/python/csrc/sherpa-onnx.cc:7-50`）。`online-recognizer.cc` 只 include `sherpa-onnx/csrc/online-recognizer.h`，调 `CreateStream/IsReady/DecodeStream(s)/GetResult/IsEndpoint/Reset`、`Result::AsJsonString`、`Config::ToString`；被入口一处 include。构建由 `pybind11_add_module(_sherpa_onnx ...)`（`sherpa-onnx/python/csrc/CMakeLists.txt:104`）链接 `sherpa-onnx-core`。纯 Python 层 `sherpa-onnx/python/sherpa_onnx/online_recognizer.py` 在其上再包一层。

## 数据流

1. `OnlineRecognizerConfig(feat_config, model_config, ...)`：命名参数与默认值由 `py::arg` 决定（`sherpa-onnx/python/csrc/online-recognizer.cc:186-195`），不传的字段取绑定层默认而非 C++ 结构体默认。
2. `OnlineRecognizer(config)`：`py::init` 带 `py::call_guard<py::gil_scoped_release>`，模型加载期间释放 GIL；坏配置在 C++ 工厂 `_Exit`，Python 进程直接消失（第 02 篇）。
3. `create_stream([hotwords])` 同样释放 GIL（`sherpa-onnx/python/csrc/online-recognizer.cc:226-236`），返回的流对象归 Python。
4. 循环：`is_ready(s)` → `decode_stream(s)`；多流 `decode_streams(ss)` 把 list 转成指针数组后一次 `DecodeStreams`（`sherpa-onnx/python/csrc/online-recognizer.cc:242-248`）。
5. `get_result(s)` 按值返回新 `OnlineRecognizerResult`；`.text` 经 `PyUnicode_DecodeUTF8(..., "ignore")` 解码（`sherpa-onnx/python/csrc/online-recognizer.cc:142-145`），`.tokens/.timestamps` 各返回一份 vector 拷贝；`__str__`/`as_json_string()` 调 `AsJsonString`，也释放 GIL。
6. `is_endpoint(s)` 为真 → `reset(s)`；销毁全靠 Python GC。

## 设计决策

1. **扁平模块、无子模块**：38 个 `PybindXxx(&m)`（33 无条件 + 5 条件）都往同一个 `m` 注册，类名靠 `Online*/Offline*` 前缀区分；代价是命名空间拥挤，新增功能只需加一行。
2. **可选功能用 `py::none()` 占位**（`sherpa-onnx/python/csrc/sherpa-onnx.cc:89-102`）：编译时关掉 TTS/说话人日志，`from ... import OfflineTts` 仍成功，用到时才报错；代价是错误信息不直观。
3. **识别器方法全部 `gil_scoped_release`**（`sherpa-onnx/python/csrc/online-recognizer.cc:237-254`）：多线程解码可真并行；Config 的 `__str__` 与 Result 属性读取没加 call_guard（属性本身要构造 Python 对象）。
4. **结果按值快照 + 宽容 UTF-8 解码**：BPE 半个字节的坏 token 不会让 `result.text` 抛 `UnicodeDecodeError`；代价是非法字节被静默丢弃。
5. **默认值在绑定层重复维护**，已漂移：`hotwords_score` 绑定默认 0（`sherpa-onnx/python/csrc/online-recognizer.cc:192`），C++ 结构体默认 1.5（`sherpa-onnx/csrc/online-recognizer.h:117`）。

## 新人提示

- 直接用 `_sherpa_onnx.OnlineRecognizerConfig` 不传 `hotwords_score` 会得到 0；走 `sherpa_onnx.OnlineRecognizer` 包装层才是 1.5（`sherpa-onnx/python/sherpa_onnx/online_recognizer.py:118`）。
- Config 类没有绑定 `Validate()`（`sherpa-onnx/python/csrc/online-recognizer.cc:179-213`）：路径填错不抛异常而是进程退出；先用命令行工具验证配置更稳。

## 附：勘误与未核实项

1. 图谱 `online-recognizer.cc` 文件摘要与 `PybindOnlineRecognizerConfig` 节点称 Config 构造"17 参数"、Result "11 个只读字段"：源码是 16 个 `py::arg`（`sherpa-onnx/python/csrc/online-recognizer.cc:186-195`）与 10 个属性。
2. 图谱指向 `PybindXxx` 的 calls 边只有 16 条（15 条从 `PYBIND11_MODULE` 出、1 条挂在文件节点上）：源码 38 处 `PybindXxx` 调用。
3. 任务书线索"子模块"：源码无子模块，全部扁平注册到一个模块对象。
4. 未核实：无。
