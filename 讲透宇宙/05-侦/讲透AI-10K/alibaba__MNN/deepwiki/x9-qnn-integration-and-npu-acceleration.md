<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · extra page QNN Integration and NPU Acceleration · fetched 2026-11-19 -->

# QNN Integration and NPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compile/other.md](docs/compile/other.md)
- [source/backend/qnn/CMakeLists.txt](source/backend/qnn/CMakeLists.txt)
- [source/backend/qnn/backend/QNNBackend.cpp](source/backend/qnn/backend/QNNBackend.cpp)
- [source/backend/qnn/backend/QNNBackend.hpp](source/backend/qnn/backend/QNNBackend.hpp)
- [source/backend/qnn/backend/QNNUtils.cpp](source/backend/qnn/backend/QNNUtils.cpp)
- [source/backend/qnn/backend/QNNUtils.hpp](source/backend/qnn/backend/QNNUtils.hpp)
- [source/backend/qnn/backend/QNNWrapper.cpp](source/backend/qnn/backend/QNNWrapper.cpp)
- [source/backend/qnn/backend/QNNWrapper.hpp](source/backend/qnn/backend/QNNWrapper.hpp)
- [source/backend/qnn/backend/dsprpc_interface.cc](source/backend/qnn/backend/dsprpc_interface.cc)
- [source/backend/qnn/backend/dsprpc_interface.h](source/backend/qnn/backend/dsprpc_interface.h)
- [source/backend/qnn/execution/QNNAttention.cpp](source/backend/qnn/execution/QNNAttention.cpp)
- [source/backend/qnn/execution/QNNBinary.cpp](source/backend/qnn/execution/QNNBinary.cpp)
- [source/backend/qnn/execution/QNNBinary.hpp](source/backend/qnn/execution/QNNBinary.hpp)
- [source/backend/qnn/execution/QNNConvolution.cpp](source/backend/qnn/execution/QNNConvolution.cpp)
- [source/backend/qnn/execution/QNNFlatten.cpp](source/backend/qnn/execution/QNNFlatten.cpp)
- [source/backend/qnn/execution/QNNLayerNorm.cpp](source/backend/qnn/execution/QNNLayerNorm.cpp)
- [source/backend/qnn/execution/QNNTopKV2.cpp](source/backend/qnn/execution/QNNTopKV2.cpp)
- [source/backend/qnn/execution/QNNTopKV2.hpp](source/backend/qnn/execution/QNNTopKV2.hpp)
- [tools/cpp/CMakeLists.txt](tools/cpp/CMakeLists.txt)
- [tools/cpp/MNN2QNNModel.cpp](tools/cpp/MNN2QNNModel.cpp)
- [tools/cpp/compilefornpu.cpp](tools/cpp/compilefornpu.cpp)
- [transformers/llm/engine/tools/generateLlmIO.cpp](transformers/llm/engine/tools/generateLlmIO.cpp)
- [transformers/llm/export/npu/generate_llm_qnn.py](transformers/llm/export/npu/generate_llm_qnn.py)

</details>



This document describes the Qualcomm Neural Network (QNN) SDK integration in the MNN Android ecosystem, enabling hardware-accelerated inference on Qualcomm Snapdragon NPUs (Neural Processing Units). The integration covers dynamic library loading, device-specific Hexagon DSP architecture mapping, and native backend implementation for executing Large Language Models (LLMs).

---

## Overview and Purpose

The QNN integration enables MNN to execute models on Qualcomm's dedicated NPU hardware. This offloads computation from the CPU/GPU to the specialized Hexagon DSP, providing significant performance gains for LLM prefill and decoding stages.

- **Hardware Acceleration**: Direct execution on Qualcomm Hexagon DSP cores using the HTP (Hexagon Tensor Processor) backend.
- **Dynamic Library Loading**: On-demand loading of Qualcomm proprietary libraries (`libQnnHtp.so`, `libQnnSystem.so`) to ensure compatibility with different DSP versions (V68-V79).
- **LLM Optimization**: Integration with MNN's transformer engine to support quantized LLM execution on NPU via specialized operator conversion and graph fusion.

**Sources**: [source/backend/qnn/backend/QNNBackend.cpp:24-35](), [source/backend/qnn/backend/QNNUtils.cpp:69-96]()

---

## QNN SDK Architecture and Device Mapping

### Hexagon Architecture Mapping

MNN maps specific Qualcomm System-on-Chip (SOC) models to their respective Hexagon DSP architecture versions. This mapping is critical for the `MNN2QNNModel` tool and the runtime initialization to ensure the correct instruction set is targeted.

| SOC Model | Hexagon Version | Typical Device |
|-----------|----------------|----------------|
| SM8750    | V79            | Snapdragon 8 Elite |
| SM8650    | V75            | Snapdragon 8 Gen 3 |
| SM8550    | V73            | Snapdragon 8 Gen 2 |
| SM8450    | V69            | Snapdragon 8 Gen 1 |
| SM8350    | V68            | Snapdragon 888     |

**Sources**: [tools/cpp/MNN2QNNModel.cpp:158-161](), [source/backend/qnn/backend/QNNBackend.cpp:101-127]()

### System Architecture

The following diagram illustrates the bridge between MNN's native code and the Qualcomm hardware abstraction layer.

**QNN System Bridge Diagram**
```mermaid
graph TB
    subgraph "Natural Language Space"
        UserRequest["User wants NPU Acceleration"]
    end

    subgraph "Code Entity Space (MNN Native)"
        QNNBackend["class QNNBackend"]
        QnnContext["struct QnnContext"]
        loadQNNSymbol["loadQNNSymbol()"]
        registerQNNOps["registerQNNOps()"]
    end

    subgraph "Qualcomm SDK Space (External)"
        libQnnHtp["libQnnHtp.so"]
        libQnnSystem["libQnnSystem.so"]
        QnnInterface["QnnInterface_getProviders"]
    end

    subgraph "Hardware Space"
        HexagonDSP["Qualcomm Hexagon DSP (HTP)"]
    end

    UserRequest --> QNNBackend
    QNNBackend --> QnnContext
    QnnContext --> loadQNNSymbol
    loadQNNSymbol -- "dlopen/dlsym" --> libQnnHtp
    loadQNNSymbol -- "dlopen/dlsym" --> libQnnSystem
    QNNBackend -- "Online Mode" --> registerQNNOps
    libQnnHtp --> QnnInterface
    QnnInterface --> HexagonDSP
```

**Sources**: [source/backend/qnn/backend/QNNBackend.cpp:27-37](), [source/backend/qnn/backend/QNNUtils.cpp:52-100](), [source/backend/qnn/backend/QNNUtils.cpp:115-158]()

---

## Native Implementation Details

### Library Loading and Symbol Resolution

MNN uses dynamic loading (`dlopen`/`dlsym`) to interface with QNN libraries. This is implemented in `loadQNNSymbol` to avoid hard dependencies at compile time.

1. **Symbol Resolution**: MNN searches for `QnnInterface_getProviders` in `libQnnHtp.so`. If `MNN_WITH_PLUGIN` is defined, it also loads `QnnSystemInterface_getProviders` from `libQnnSystem.so`.
2. **Platform Handling**: On Windows, it looks for `QnnHtp.dll` using `LoadLibraryA` and `GetProcAddress`.

**Sources**: [source/backend/qnn/backend/QNNUtils.cpp:52-100]()

### Backend Initialization Flow

The `createQnnContext` function initializes the QNN environment:

1. **Interface Acquisition**: Calls `QnnInterface_getProviders` to get the API function table (`QNN_INTERFACE_VER_TYPE`).
2. **Log Creation**: Initializes `qnnInterface.logCreate` with `QNN_LOG_LEVEL_ERROR`.
3. **Backend Creation**: Calls `qnnInterface.backendCreate` to initialize the HTP backend.
4. **Device Creation**: Calls `qnnInterface.deviceCreate` and `deviceGetPlatformInfo` to query `dspArch` and `socId`.

**Sources**: [source/backend/qnn/backend/QNNBackend.cpp:40-132]()

---

## Execution and Data Flow

The data flow between MNN Tensors and QNN NPU buffers involves layout conversion (typically to NHWC) and data type casting (e.g., Float32 to Float16/Int8).

**QNN Execution Data Flow**
```mermaid
sequenceDiagram
    participant MNN as MNN Runtime
    participant QB as QNNBackend
    participant QOP as QNNBinary/QNNConv
    participant NPU as Hexagon DSP

    MNN->>QB: onResize(inputs, outputs)
    QB->>QOP: onEncode(inputs, outputs)
    QOP->>QB: addNodeToGraph()
    MNN->>QB: onExecute()
    QB->>QB: QnnFloatToHalf (if FP16 mode)
    QB->>NPU: qnnInterface.graphExecute()
    NPU-->>QB: Computation Done
    QB->>QB: QnnHalfToFloat (Copy to MNN Tensor)
    QB-->>MNN: Execution Finished
```

**Key Execution Components**:
- **Operator Encoding**: `onEncode` in classes like `QNNBinary` handles broadcasting and scalar optimizations before adding nodes to the QNN graph. [source/backend/qnn/execution/QNNBinary.cpp:23-44]()
- **Data Conversion**: `QnnFloatToHalf` and `QnnHalfToFloat` handle FP32/FP16 conversions using `half.hpp` or ARMv8.2 instructions. [source/backend/qnn/backend/QNNUtils.cpp:24-44]()
- **Layout Management**: `getNHWCShape` converts MNN shapes to NHWC format required by the HTP backend. [source/backend/qnn/backend/QNNUtils.cpp:187-205]()

**Sources**: [source/backend/qnn/backend/QNNBackend.cpp:9-24](), [source/backend/qnn/backend/QNNUtils.cpp:24-44](), [source/backend/qnn/execution/QNNBinary.cpp:46-109]()

---

## LLM Integration and Tooling

### NPU Model Pipeline
For Large Language Models, MNN utilizes a specialized pipeline to convert and optimize models for the NPU.

1. **`generateIO`**: Generates reference input/output pairs for the LLM modules (prefill and decode) to validate NPU conversion. [transformers/llm/engine/tools/generateLlmIO.cpp:18-38]()
2. **`MNN2QNNModel`**: Compiles the MNN model into a QNN context binary. It generates `context_config.json` and `htp_backend_extensions.json` to configure VTCM memory (typically 8MB) and HVX threads (typically 4). [tools/cpp/MNN2QNNModel.cpp:23-62]()
3. **`compilefornpu`**: Analyzes the MNN graph and identifies subgraphs that can be offloaded to NPU, handling "break ops" like control flow or unsupported Attention variants. [tools/cpp/compilefornpu.cpp:103-115]()

### Python Export Logic
The `generate_llm_qnn.py` script automates the creation of QNN-ready LLMs by:
- Defining input shapes for `input_ids`, `attention_mask`, and `position_ids`.
- Handling specific logic for Qwen2.5/3.5 and VL models.
- Invoking `MNN2QNNModel` with the correct SOC ID and DSP architecture.

**Sources**: [transformers/llm/export/npu/generate_llm_qnn.py:19-77](), [transformers/llm/export/npu/generate_llm_qnn.py:168-177]()

---

## Build Configuration

To enable QNN support, the following CMake options are provided:

- `MNN_QNN`: Main toggle for the QNN backend. [source/backend/qnn/CMakeLists.txt:5]()
- `MNN_QNN_CONVERT_MODE`: Compiles the `MNN2QNNModel` tool and conversion logic. [source/backend/qnn/CMakeLists.txt:21-24]()
- `MNN_QNN_ONLINE_FINALIZE`: Enables online graph construction and op registration within the backend. [source/backend/qnn/CMakeLists.txt:36-38]()
- `QNN_SDK_ROOT`: Path to the Qualcomm QNN SDK headers and libraries. [source/backend/qnn/CMakeLists.txt:14-19]()

**Sources**: [source/backend/qnn/CMakeLists.txt:1-44](), [tools/cpp/CMakeLists.txt:71-76]()

---

