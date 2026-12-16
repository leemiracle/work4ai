<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · extra page Common Utilities · fetched 2026-11-22 -->

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/common/bindingNames.h](cpp/common/bindingNames.h)
- [cpp/common/checkMacros.h](cpp/common/checkMacros.h)
- [cpp/common/fileUtils.cpp](cpp/common/fileUtils.cpp)
- [cpp/common/fileUtils.h](cpp/common/fileUtils.h)
- [cpp/common/hashUtils.h](cpp/common/hashUtils.h)
- [cpp/common/inputLimits.h](cpp/common/inputLimits.h)
- [cpp/common/logger.h](cpp/common/logger.h)
- [cpp/common/mathUtils.h](cpp/common/mathUtils.h)
- [cpp/common/mmapReader.cpp](cpp/common/mmapReader.cpp)
- [cpp/common/mmapReader.h](cpp/common/mmapReader.h)
- [cpp/common/ropeUtils.h](cpp/common/ropeUtils.h)
- [cpp/common/safetensorsUtils.cpp](cpp/common/safetensorsUtils.cpp)
- [cpp/common/safetensorsUtils.h](cpp/common/safetensorsUtils.h)

</details>



## Purpose and Scope

The `cpp/common` directory provides the fundamental building blocks, utility functions, macros, and data structures shared across all libraries in the `TensorRT-Edge-LLM` framework (`edgellmCore`, `edgellmKernels`, `edgellmTokenizer`, and `edgellmBuilder`). This page documents these underlying utilities, including safety checks, logging infrastructure, input validation bounds, memory-mapped file I/O, safetensors checkpoint serialization, hashing helpers, math and safe-cast routines, RoPE configuration utilities, and unified tensor binding names.

---

## 1. Core Macros, Error Checking, and Logging

Robust execution on edge hardware requires strict precondition validation, specialized CUDA error checking, and structured logging that integrates cleanly with TensorRT's `nvinfer1::ILogger` interface.

### Precondition and CUDA Check Macros
`cpp/common/checkMacros.h` defines assertion macros (`ELLM_CHECK`) and error-checking wrappers for both the CUDA Runtime (`CUDA_CHECK`) and CUDA Driver API (`CUDA_DRIVER_CHECK`) [cpp/common/checkMacros.h:95-138](). 
* `ELLM_CHECK(cond, msg)` evaluates `cond` and throws a `std::runtime_error` prefixed with the source file and line number if the condition fails [cpp/common/checkMacros.h:95-113](). The message expression is lazily evaluated.
* `CUDA_CHECK(stat)` wraps CUDA runtime calls via `_checkCuda` [cpp/common/checkMacros.h:57-64,121-125]().
* `CUDA_DRIVER_CHECK(stat)` wraps driver calls via `_checkCudaDriver` [cpp/common/checkNav.h (or checkMacros.h):75-87,133-137]().

### Logging Infrastructure
The logging system (`cpp/common/logger.h`) defines `EdgeLLMLogger`, which implements the `nvinfer1::ILogger` interface to capture internal TensorRT messages and bridge them into the framework's logging stream [cpp/common/logger.h:72-119](). It utilizes an immortal process-wide singleton (`instance()`) to prevent use-after-free races during global plugin registry destruction [cpp/common/logger.h:75-95](). Source locations are tracked automatically using the `SourceLocation` struct [cpp/common/logger.h:43-61]().

### Input Limits and DoS Prevention
`cpp/common/inputLimits.h` defines centralization guardrails under `trt_edgellm::limits` to prevent Denial-of-Service attacks and out-of-memory errors during request parsing and tokenization [cpp/common/inputLimits.h:22-75](). This includes upper bounds for batch sizes (`kReasonableMaxBatchSize = 16`), maximum message sizes (`kMaxMessageContentSizeBytes = 128 * 1024`), and guided-decoding guide byte limits (`kMaxGuidedDecodingGuideBytes = 128 * 1024`) [cpp/common/inputLimits.h:32-55]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Request Validation Check"] -->|Fails| B["Throw std::runtime_error"]
        C["CUDA API Execution"] -->|Error Code != cudaSuccess| D["Translate to Exception"]
    end

    subgraph Code Entity Space
        A --> E["ELLM_CHECK(cond, msg)" --> F["cpp/common/checkMacros.h:106"]
        C --> G["CUDA_CHECK(stat)" --> H["cpp/common/checkMacros.h:121"]
        E --> I["trt_edgellm::check::_checkCuda" --> J["cpp/common/checkMacros.h:57"]
        G --> I
        K["TensorRT Internal Log"] --> L["EdgeLLMLogger::log" --> M["cpp/common/logger.h:107"]
    end
```
*Sources: `cpp/common/checkMacros.h`, `cpp/common/logger.h`, `cpp/common/inputLimits.h`*

---

## 2. File I/O and Memory-Mapped Files

Efficient loading of large model weights and configuration files is handled by file utilities (`cpp/common/fileUtils.h`) and memory-mapped file abstractions (`cpp/common/mmapReader.h`).

* **File Utilities**: `copyFile(srcPath, dstPath)` safely copies files using `std::filesystem`, catching exceptions and logging errors internally [cpp/common/fileUtils.cpp:29-62]().
* **Memory-Mapped Reader (`MmapReader`)**: `MmapReader` maps file contents directly into virtual memory without intermediate host copies, supporting both POSIX (`mmap`/`munmap`) and Windows (`CreateFileMappingW`/`MapViewOfFile`) platforms [cpp/common/mmapReader.cpp:28-159](). It provides two operation modes: `Mode::kReadOnly` and `Mode::kCopyOnWrite` [cpp/common/mmapReader.h:38-44]().

```mermaid
graph TD
    subgraph Natural Language Space
        A["Open safetensors Checkpoint"] --> B["Map File into Virtual Memory"]
        B --> C["Zero-Copy Byte Pointer Access"]
    end

    subgraph Code Entity Space
        A --> D["MmapReader::loadFile" --> E["cpp/common/mmapReader.cpp:79"]
        D --> F["open() / CreateFileW()" --> G["cpp/common/mmapReader.cpp:86"]
        B --> H["mmap() / MapViewOfFile()" --> I["cpp/common/mmapReader.cpp:112"]
        C --> J["MmapReader::getByteData()" --> K["cpp/common/mmapReader.h:79"]
        C --> L["MmapReader::getData()" --> M["cpp/common/mmapReader.h:83"]
    end
```
*Sources: `cpp/common/fileUtils.h`, `cpp/common/fileUtils.cpp`, `cpp/common/mmapReader.h`, `cpp/common/mmapReader.cpp`*

---

## 3. Safetensors I/O Utilities

`cpp/common/safetensorsUtils.cpp` and its header provide parsers and serialization helpers for the `safetensors` format, which is extensively used for checkpoint loading, speculative decoding sidecars, and auxiliary adapter weights.

* **Metadata Parsing**: `parseMetadata(data, bytes, source)` inspects the JSON header of a safetensors buffer, extracts tensor dimensions, data offsets, and data types, returning a `FileMetadata` structure [cpp/common/safetensorsUtils.cpp:104-168]().
* **Data Type Mapping**: `dataTypeFromString(dtype)` and `dataTypeToString(dataType)` translate between string representations (`"F32"`, `"F16"`, `"BF16"`, `"F8_E4M3"`, etc.) and TensorRT's `nvinfer1::DataType` [cpp/common/safetensorsUtils.cpp:44-102]().

*Sources: `cpp/common/safetensorsUtils.h`, `cpp/common/safetensorsUtils.cpp`*

---

## 4. Hashing, Math, and Safe Integer Operations

### Hashing Utilities (`hashUtils.h`)
`trt_edgellm::hash_utils` implements Boost-style hash combining (`hashCombine`) and specialization for `std::tuple` hashing (`Hash<std::tuple<Args...>>`), enabling high-performance composite key lookups in runtime maps like `HashMap` [cpp/common/hashUtils.h:40-77]().

### Safe Integer Operations (`mathUtils.h`)
`trt_edgellm::math` provides C++17 equivalents of C++20 integer comparison features (`math::less`) to prevent sign-conversion warnings and undefined behavior [cpp/common/mathUtils.h:101-138](). It also defines custom exceptions `OverflowError` and `UnderflowError` for safe casting [cpp/common/mathUtils.h:146-178]().

### RoPE Utilities (`ropeUtils.h`)
`getRotaryDim(configJson, headDim)` calculates the rotary dimension for attention heads [cpp/common/ropeUtils.h:50-63](). It inspects configuration structures (including `rope_scaling` types like proportional RoPE and partial rotary factors) to determine the exact cos/sin cache width required by attention plugins [cpp/common/ropeUtils.h:50-63]().

*Sources: `cpp/common/hashUtils.h`, `cpp/common/mathUtils.h`, `cpp/common/ropeUtils.h`*

---

## 5. Unified Tensor Binding Names

`cpp/common/bindingNames.h` defines a centralized namespace `trt_edgellm::binding_names` containing all standard tensor binding strings used by TensorRT engines across both builder and runtime components [cpp/common/bindingNames.h:22-33]().

| Binding Constant | String Identifier | Description & Tensor Shape |
| :--- | :--- | :--- |
| `kInputsEmbeds` | `"inputs_embeds"` | Ragged input embeddings tensor: `[physical_tokens, hidden_size]` (`FLOAT16`) [cpp/common/bindingNames.h:40-44]() |
| `kPositions` | `"positions"` | Token-aligned absolute positions: `[T_exec]` (`INT32`) [cpp/common/bindingNames.h:46]() |
| `kQueryStartOffsets` | `"query_start_offsets"` | Physical entry starts: `[N + 1]` (`INT32`) [cpp/common/bindingNames.h:48]() |
| `kQueryLengths` | `"query_lengths"` | Logical per-entry lengths: `[N]` (`INT32`) [cpp/common/bindingNames.h:50]() |
| `kLogits` | `"logits"` | Output probability distribution over vocabulary (`FLOAT32`) [cpp/common/bindingNames.h:118-121]() |
| `kOutputHiddenStates` | `"hidden_states"` | Intermediate representations for speculative decoding (`FLOAT16`) [cpp/common/bindingNames.h:125-129]() |
| `kDFlashTargetHiddenConcat` | `"dflash_target_hidden_concat"` | Cached speculative draft target hidden concatenation [cpp/common/bindingNames.h:143-147]() |

*Sources: `cpp/common/bindingNames.h`*

---

