<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 3 Model Frontends · fetched 2026-11-17 -->

# Model Frontends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [cmake/toolchains/riscv64.linux.toolchain.cmake](cmake/toolchains/riscv64.linux.toolchain.cmake)
- [docs/requirements.txt](docs/requirements.txt)
- [src/bindings/python/constraints.txt](src/bindings/python/constraints.txt)
- [src/bindings/python/requirements.txt](src/bindings/python/requirements.txt)
- [src/common/transformations/include/transformations/fp16_compression/convert_legacy_precision_attribute.hpp](src/common/transformations/include/transformations/fp16_compression/convert_legacy_precision_attribute.hpp)
- [src/common/transformations/src/transformations/fp16_compression/convert_legacy_precision_attribute.cpp](src/common/transformations/src/transformations/fp16_compression/convert_legacy_precision_attribute.cpp)
- [src/common/transformations/src/transformations/rt_info/attributes.cpp](src/common/transformations/src/transformations/rt_info/attributes.cpp)
- [src/common/transformations/tests/common_optimizations/convert_legacy_precision_attribute_test.cpp](src/common/transformations/tests/common_optimizations/convert_legacy_precision_attribute_test.cpp)
- [src/common/transformations/tests/common_optimizations/disable_precision_conversion_api_test.cpp](src/common/transformations/tests/common_optimizations/disable_precision_conversion_api_test.cpp)
- [src/common/util/include/openvino/util/wstring_convert_util.hpp](src/common/util/include/openvino/util/wstring_convert_util.hpp)
- [src/core/dev_api/openvino/core/meta_data.hpp](src/core/dev_api/openvino/core/meta_data.hpp)
- [src/core/dev_api/openvino/xml_util/xml_serialize_util.hpp](src/core/dev_api/openvino/xml_util/xml_serialize_util.hpp)
- [src/core/include/openvino/core/graph_util.hpp](src/core/include/openvino/core/graph_util.hpp)
- [src/core/include/openvino/pass/serialize.hpp](src/core/include/openvino/pass/serialize.hpp)
- [src/core/src/pass/serialize.cpp](src/core/src/pass/serialize.cpp)
- [src/core/tests/frontend/frontend_manager.cpp](src/core/tests/frontend/frontend_manager.cpp)
- [src/core/tests/frontend/mock_frontend.cpp](src/core/tests/frontend/mock_frontend.cpp)
- [src/core/tests/models/ir/dynamic_variable.xml](src/core/tests/models/ir/dynamic_variable.xml)
- [src/core/tests/pass/serialization/cleanup.cpp](src/core/tests/pass/serialization/cleanup.cpp)
- [src/core/tests/pass/serialization/deterministicity.cpp](src/core/tests/pass/serialization/deterministicity.cpp)
- [src/core/tests/pass/serialization/rt_info_serialization.cpp](src/core/tests/pass/serialization/rt_info_serialization.cpp)
- [src/core/tests/pass/serialization/serialize.cpp](src/core/tests/pass/serialization/serialize.cpp)
- [src/core/tests/pass/serialization/tensor_names.cpp](src/core/tests/pass/serialization/tensor_names.cpp)
- [src/frontends/common/include/openvino/frontend/frontend.hpp](src/frontends/common/include/openvino/frontend/frontend.hpp)
- [src/frontends/common/src/frontend.cpp](src/frontends/common/src/frontend.cpp)
- [src/frontends/common/src/plugin_loader.cpp](src/frontends/common/src/plugin_loader.cpp)
- [src/frontends/ir/tests/rt_info_custom.cpp](src/frontends/ir/tests/rt_info_custom.cpp)
- [src/frontends/onnx/frontend/src/core/graph_iterator_proto.cpp](src/frontends/onnx/frontend/src/core/graph_iterator_proto.cpp)
- [src/frontends/onnx/frontend/src/translate_session.cpp](src/frontends/onnx/frontend/src/translate_session.cpp)
- [src/frontends/onnx/tests/graph_iterator.cpp](src/frontends/onnx/tests/graph_iterator.cpp)
- [src/frontends/paddle/tests/test_models/gen_scripts/generate_loop.py](src/frontends/paddle/tests/test_models/gen_scripts/generate_loop.py)
- [src/frontends/tensorflow/tests/requirements.txt](src/frontends/tensorflow/tests/requirements.txt)
- [src/frontends/tests/frontend/shared/src/conversion.cpp](src/frontends/tests/frontend/shared/src/conversion.cpp)
- [src/inference/tests/functional/ov_extension_test.cpp](src/inference/tests/functional/ov_extension_test.cpp)
- [tests/constraints.txt](tests/constraints.txt)
- [tests/e2e_tests/requirements.txt](tests/e2e_tests/requirements.txt)
- [tests/requirements_onnx](tests/requirements_onnx)
- [thirdparty/dependencies.cmake](thirdparty/dependencies.cmake)
- [thirdparty/protobuf/CMakeLists.txt](thirdparty/protobuf/CMakeLists.txt)
- [tools/benchmark_tool/pyproject.toml](tools/benchmark_tool/pyproject.toml)
- [vcpkg.json](vcpkg.json)

</details>



## Purpose and Scope

This page documents the model frontend subsystem: the set of components that parse framework-specific model formats and produce an `ov::Model` (OpenVINO IR graph). It covers the common `ov::frontend::FrontEnd` interface, how `ov::frontend::FrontEndManager` discovers and dispatches to individual frontends, the operational differences between statically typed formats (IR, ONNX) and dynamic graph formats (PyTorch, TensorFlow), and the extensibility mechanisms available to each. It also introduces specialized frontends including GGUF for LLM weight loading.

For details on how `ov::CoreImpl` invokes frontends when reading a model from a file path, see [Model Reading and Frontend Integration](#2.1). For deep coverage of specific frontends, see:
* [PyTorch Frontend](#3.1) — For details on `TorchDecoder`, `TranslateSession`, and `torch.compile` integration.
* [ONNX Frontend](#3.2) — For details on protobuf parsing, `ops_bridge`, and domain translation.
* [TensorFlow Frontend](#3.3) — For details on `NodeContext`, `tensorflow_common`, and SavedModel iteration.
* [Additional Frontends: PaddlePaddle, JAX, TensorFlow Lite, and GGUF](#3.4) — For details on PaddlePaddle, JAX, TFLite FlatBuffers, and `GgufDecoder`.

---

## Subsystem Overview

All frontends live under `src/frontends/` and share a common C++ interface defined in the public API. The `ov::frontend::FrontEndManager` class discovers available frontends (typically as shared libraries) and selects the correct one based on format detection or explicit framework name.

Title: "Model Frontend Architecture and Code Entities"
```mermaid
graph TD
    subgraph "CoreRuntimeSpace"
        CoreImpl["ov::CoreImpl\n(src/core/src/core.cpp)"]
    end

    subgraph "FrontendCommonSpace"
        FEM["ov::frontend::FrontEndManager\n(src/frontends/common/src/manager.cpp)"]
        FEI["ov::frontend::FrontEnd\n(src/frontends/common/include/openvino/frontend/frontend.hpp)"]
    end

    subgraph "FrontendImplementationSpace"
        IR["IRFrontend\n(src/frontends/ir)"]
        ONNX["ov::frontend::onnx::FrontEnd\n(src/frontends/onnx/frontend/src/frontend.cpp)"]
        TF["ov::frontend::tensorflow::FrontEnd\n(src/frontends/tensorflow/src/frontend.cpp)"]
        Paddle["ov::frontend::paddle::FrontEnd\n(src/frontends/paddle/src/frontend.cpp)"]
    end

    CoreImpl --> FEM
    FEM -.-> FEI
    FEI <|-- IR
    FEI <|-- ONNX
    FEI <|-- TF
    FEI <|-- Paddle
```
Sources: [src/frontends/common/src/manager.cpp:18-101](), [src/frontends/common/include/openvino/frontend/frontend.hpp:23-173](), [src/frontends/onnx/frontend/src/frontend.cpp:160-166](), [src/frontends/tensorflow/src/frontend.cpp:135-141](), [src/frontends/paddle/src/frontend.cpp:162-163]()

---

## The Common FrontEnd Interface

Every frontend implements the `ov::frontend::FrontEnd` base class [src/frontends/common/include/openvino/frontend/frontend.hpp:23-173](). The interface provides a standard lifecycle for model conversion:

| Method | Description |
|---|---|
| `supported(variants)` | Validates whether the `FrontEnd` can recognize a model from given parameters (path, stream, etc.) [src/frontends/common/include/openvino/frontend/frontend.hpp:53-58](). |
| `load(variants)` → `InputModel::Ptr` | Loads an input model into an `InputModel` wrapper without full conversion [src/frontends/common/include/openvino/frontend/frontend.hpp:68-73](). |
| `convert(InputModel::Ptr)` → `shared_ptr<Model>` | Completely converts and normalizes the entire model into an `ov::Model` [src/frontends/common/include/openvino/frontend/frontend.hpp:80-80](). |
| `convert_partially(InputModel::Ptr)` → `shared_ptr<Model>` | Converts parts of the model, leaving unsupported ops wrapped in framework nodes [src/frontends/common/include/openvino/frontend/frontend.hpp:93-93](). |
| `decode(InputModel::Ptr)` → `shared_ptr<Model>` | Converts ops with one-to-one mapping into decoding nodes [src/frontends/common/include/openvino/frontend/frontend.hpp:100-100](). |
| `normalize(shared_ptr<Model>)` | Runs frontend-specific normalization passes on the model [src/frontends/common/include/openvino/frontend/frontend.hpp:104-104](). |
| `add_extension(shared_ptr<Extension>)` | Registers extensions (custom ops, transformations) in the frontend [src/frontends/common/include/openvino/frontend/frontend.hpp:114-114](). |

Sources: [src/frontends/common/include/openvino/frontend/frontend.hpp:23-173]()

---

## FrontEndManager and Frontend Discovery

`ov::frontend::FrontEndManager` maintains a registry of available frontends as `PluginInfo` objects [src/frontends/common/src/manager.cpp:20-20](). It can load frontends by framework name or by probing model files.

* **Discovery**: It maps framework names to internal plugin names (e.g., `"tf"` maps to `"tensorflow"`, `"pytorch"` to `"pytorch"`, `"onnx"` to `"onnx"`) [src/frontends/common/src/manager.cpp:38-44]().
* **Auto-detection**: `load_by_model` first checks prioritized extensions (e.g., `.xml` for IR, `.onnx` for ONNX, `.pb` for TensorFlow, `.tflite` for TFLite, `.gguf` for GGUF) [src/frontends/common/src/manager.cpp:141-158](). If no extension match is found, it iterates through all available plugins and calls `supported()` [src/frontends/common/src/manager.cpp:90-99]().

Title: "FrontEndManager Discovery and Dispatch Flow"
```mermaid
graph TD
    subgraph "DiscoveryPipeline"
        ModelPath["Model File Path / Stream"] --> LoadByModel["ov::frontend::FrontEndManager::load_by_model\n(src/frontends/common/src/manager.cpp)"]
        LoadByModel --> CheckExt["Check File Extension\n(.xml, .onnx, .pb, .tflite, .gguf)"]
        CheckExt -->|Matched| LoadFE["Load Specific FrontEnd Plugin"]
        CheckExt -->|Unmatched| ProbeFE["Iterate All FrontEnd Plugins & Call supported()"]
        ProbeFE --> LoadFE
    end
```
Sources: [src/frontends/common/src/manager.cpp:36-158]()

---

## Statically Typed Formats: IR and ONNX

Statically typed formats carry explicit tensor shapes, data types, and attribute structures in their file representation.

### IR Frontend
The IR frontend handles OpenVINO's native format. It supports loading from file paths, streams, or memory buffers. It parses XML structure and maps binary data from the `.bin` file directly into `ov::op::v0::Constant` nodes. For details, see [Model Reading and Frontend Integration](#2.1).

### ONNX Frontend
The ONNX frontend parses Protobuf models (`ModelProto`). It utilizes `ov::frontend::onnx::GraphIteratorProto` to traverse computational graphs and handles external tensor data (such as weights stored in separate binary files or memory addresses) via `ov::frontend::onnx::detail::TensorExternalData` [src/frontends/onnx/frontend/src/core/tensor.cpp:24-31](), [src/frontends/onnx/frontend/src/utils/tensor_external_data.cpp:20-43](). Translators register in `ops_bridge` to map ONNX operators to OpenVINO operations. For details, see [ONNX Frontend](#3.2).

Sources: [src/frontends/onnx/frontend/src/core/graph_iterator_proto.cpp:1-26](), [src/frontends/onnx/frontend/src/utils/tensor_external_data.cpp:20-137]()

---

## Dynamic Graph Formats: PyTorch and TensorFlow

Dynamic graph frontends handle frameworks where graph structures may be constructed lazily, traced from Python execution, or contain control flow constructs requiring session management.

### PyTorch Frontend
The PyTorch frontend utilizes `TranslateSession` to coordinate the translation of PyTorch graphs (TorchScript or TorchFX) into an `ov::Model` [src/frontends/pytorch/src/frontend.cpp:103-125](). Decoders (`TorchScriptPythonDecoder`, `TorchFXPythonDecoder`) bridge Python representations to C++. For details, see [PyTorch Frontend](#3.1).

### TensorFlow Frontend
The TensorFlow frontend parses MetaGraph, SavedModel, and frozen protobuf formats via specialized graph iterators (`graph_iterator_saved_model`, `graph_iterator_proto`) [src/frontends/tensorflow/src/frontend.cpp:7-10](). It uses `get_supported_ops` registries and `NodeContext` to map operations, wrapping unconverted nodes in `FrameworkNode` [src/frontends/tensorflow/src/frontend.cpp:63-75](), [src/frontends/tensorflow/src/frontend.cpp:135-141](). For details, see [TensorFlow Frontend](#3.3).

Sources: [src/frontends/tensorflow/src/frontend.cpp:5-44](), [src/frontends/tensorflow/src/frontend.cpp:135-141]()

---

## Additional Frontends: PaddlePaddle, JAX, TensorFlow Lite, and GGUF

OpenVINO supports additional specialized frontends for diverse frameworks and weight formats:
* **PaddlePaddle Frontend**: Parses PaddlePaddle protobuf models via `DecoderProto` and `paddle::get_supported_ops()` [src/frontends/paddle/src/frontend.cpp:27-43](), [src/frontends/paddle/src/frontend.cpp:162-163]().
* **JAX Frontend**: Translates JAX expressions using `JaxprPythonDecoder`.
* **TensorFlow Lite Frontend**: Parses FlatBuffers-based `.tflite` model structures using `graph_iterator_flatbuffer`.
* **GGUF Frontend**: A lightweight frontend designed for LLM weight loading using `GgufDecoder` to parse metadata and tensor weights without heavy graph conversion.

For details, see [Additional Frontends: PaddlePaddle, JAX, TensorFlow Lite, and GGUF](#3.4).

Sources: [src/frontends/paddle/src/frontend.cpp:27-163]()

---

## Extensibility and Serialization

### Frontend Extensions
Users can add custom operations or conversion rules via `add_extension` [src/frontends/common/include/openvino/frontend/frontend.hpp:114-118](). Frontends handle these by registering them into their operational translators or module extension points. Extensions can also be packaged as shared libraries and loaded via `ov::detail::SOExtension` [src/inference/tests/functional/ov_extension_test.cpp:17-18]().

### Serialization
The `ov::pass::Serialize` transformation converts an `ov::Model` back into OpenVINO IR files (`.xml` and `.bin`) [src/core/src/pass/serialize.cpp:111-148]().
* **Versions**: Supports `IR_V10` and `IR_V11` [src/core/src/pass/serialize.cpp:74-77]().
* **Deterministicity**: Serialization supports deterministic output ordering [src/core/src/pass/serialize.cpp:59-60]().

Sources: [src/core/include/openvino/pass/serialize.hpp:32-56](), [src/core/src/pass/serialize.cpp:111-148]()

---

