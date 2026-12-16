<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/MNN · page 9 Tools and Utilities · fetched 2026-11-19 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/compile/cmake.md](docs/compile/cmake.md)
- [docs/compile/engine.md](docs/compile/engine.md)
- [docs/faq.md](docs/faq.md)
- [docs/inference/npu.md](docs/inference/npu.md)
- [docs/perf/README.md](docs/perf/README.md)
- [docs/perf/gemm_speed_benchmark.md](docs/perf/gemm_speed_benchmark.md)
- [docs/perf/gemv_bw_benchmark.md](docs/perf/gemv_bw_benchmark.md)
- [docs/tools/visual.md](docs/tools/visual.md)
- [project/android/build_32.sh](project/android/build_32.sh)
- [project/android/build_32_stl_shared.sh](project/android/build_32_stl_shared.sh)
- [source/backend/cpu/CPUEltwiseInt8.cpp](source/backend/cpu/CPUEltwiseInt8.cpp)
- [source/backend/opencl/CMakeLists.txt](source/backend/opencl/CMakeLists.txt)
- [test/MNNTestSuite.h](test/MNNTestSuite.h)
- [test/main.cpp](test/main.cpp)
- [test/sharedmem/AhardWareBufferTest.cpp](test/sharedmem/AhardWareBufferTest.cpp)
- [test/speed/GemvBWTest.cpp](test/speed/GemvBWTest.cpp)
- [tools/cpp/GetMNNInfo.cpp](tools/cpp/GetMNNInfo.cpp)
- [tools/cpp/GpuInterTest.cpp](tools/cpp/GpuInterTest.cpp)
- [tools/cpp/ModuleBasic.cpp](tools/cpp/ModuleBasic.cpp)
- [tools/cpp/backendTest.cpp](tools/cpp/backendTest.cpp)
- [tools/cpp/revertMNNModel.cpp](tools/cpp/revertMNNModel.cpp)
- [tools/cpp/testModel.cpp](tools/cpp/testModel.cpp)
- [tools/script/prue_mnn_ops.py](tools/script/prue_mnn_ops.py)
- [transformers/llm/engine/app/llm_benchmark.cpp](transformers/llm/engine/app/llm_benchmark.cpp)
- [transformers/llm/eval/README.md](transformers/llm/eval/README.md)

</details>



This section documents the development, debugging, and optimization tools available in the MNN ecosystem. These utilities assist with model validation, performance profiling, library customization, and troubleshooting common deployment issues.

For details on model conversion workflows, see [Model Conversion and Optimization](#5). For backend-specific configuration, see [Hardware Backends](#3). For LLM-specific tools, see [Large Language Model Support](#7).

---

## Development and Debugging Tools

MNN provides command-line utilities and scripts for inspecting models, validating correctness, pruning unused operators, and visualizing model structure. For a deep dive into these techniques, see [Development and Debugging Tools](#9.1).

### GetMNNInfo - Model Inspector

`GetMNNInfo` extracts metadata and operator lists from MNN models without executing inference. This tool is essential for understanding model structure and generating operator lists for library pruning.

#### Usage
```bash
./GetMNNInfo model.mnn
```

#### Output Information
- **Model Metadata**: Default dimension format, input/output names, shapes, and types [tools/cpp/GetMNNInfo.cpp:87-105]().
- **Version & BizCode**: Model version string and business logic identifier [tools/cpp/GetMNNInfo.cpp:107-114]().
- **Operator List**: Scans the model's FlatBuffer (including subgraphs) to extract all operator types, which are then appended to `op.txt` [tools/cpp/GetMNNInfo.cpp:122-162]().

**Sources:** [tools/cpp/GetMNNInfo.cpp:1-166]()

### Netron Visualization

MNN models can be visualized using Netron, which has official MNN format support. Netron displays graph topology, tensor shapes, operator attributes, and weight values [docs/tools/visual.md:1-11]().

- **Desktop**: Supports macOS, Linux, and Windows [docs/tools/visual.md:13-16]().
- **Python**: `pip install netron` followed by `netron.start('model.mnn')` [docs/tools/visual.md:17, 29]().

**Sources:** [docs/tools/visual.md:1-32]()

### Operator Pruning Script

The `prue_mnn_ops.py` script removes unused operators from MNN's source code to reduce binary size for mobile or embedded deployments [tools/script/prue_mnn_ops.py:1-127]().

1. **Extract**: Use `GetMNNInfo` to generate `op.txt` [tools/cpp/GetMNNInfo.cpp:122-162]().
2. **Prune**: Run `python3 tools/script/prue_mnn_ops.py op.txt ${MNN_ROOT}` [tools/script/prue_mnn_ops.py:45]().
3. **Rebuild**: Compile MNN with modified registries in `CPUOPRegister.cpp`, `MetalOPRegister.mm`, and `ShapeRegister.cpp` [tools/script/prue_mnn_ops.py:5-11]().

**Sources:** [tools/script/prue_mnn_ops.py:1-127](), [docs/faq.md:321-342]()

### ModuleBasic - Model Validation Tool

`ModuleBasic` is the primary tool for validating model correctness against reference outputs using the Module API [tools/cpp/ModuleBasic.cpp:1-536]().

- **Validation**: Compares model outputs against `.txt` or `.mnn` reference data, reporting relative error rates and checking for NaN/Inf values [tools/cpp/ModuleBasic.cpp:27-86]().
- **Debug Features**: Controlled via `runMask` bit flags, including tensor dumping (bit 1), statistics (bit 2), and time tracing (bit 4) [tools/cpp/ModuleBasic.cpp:125-139, 215-230]().

**Sources:** [tools/cpp/ModuleBasic.cpp:1-536]()

---

## Performance Optimization and Profiling

MNN provides profiling tools and optimization strategies to maximize inference performance across hardware backends. For detailed optimization guides, see [Performance Optimization and Profiling](#9.2).

### Benchmark and Evaluation Tools

MNN includes specialized benchmarking tools for standard inference and Large Language Models (LLMs).

- **Inference Benchmark**: `MNN_BUILD_BENCHMARK` builds performance testing tools that report latency statistics [docs/compile/cmake.md:68]().
- **LLM Evaluation**: Tools like `llm_bench` and `ppl_eval` measure token generation speed and model perplexity [transformers/llm/eval/README.md:1-62]().
- **Microbenchmarks**: Specialized tests for GEMM and GEMV bandwidth help identify hardware bottlenecks [docs/perf/README.md:1-13]().

### Profiling and Tuning

- **Time Tracing**: Enable with `MNN_OPEN_TIME_TRACE` to get per-operator timing breakdowns [tools/cpp/ModuleBasic.cpp:14]().
- **Memory Optimization**: Use `MNN_LOW_MEMORY` and `BackendConfig::Memory_Low` to enable weight-quantized execution and reduced RAM footprint [docs/compile/cmake.md:100](), [docs/faq.md:120-124]().
- **Hardware Acceleration**: Support for CPU core affinity, GPU auto-tuning (OpenCL/Vulkan), and ARM KleidiAI integration [docs/compile/cmake.md:106-107](), [test/main.cpp:69-73]().

**Sources:** [docs/compile/cmake.md:1-115](), [transformers/llm/eval/README.md:1-62](), [docs/perf/README.md:1-13]()

---

## MNNCLI and MLS Server

The MNN ecosystem includes command-line management tools and a specialized Large Language Model (LLM) server. For details, see [MNNCLI and MLS Server](#9.3).

- **MNNCLI**: A unified command-line tool for model management, conversion, and deployment.
- **MLS (MNN LLM Server)**: Provides local LLM inference via HTTP APIs compatible with OpenAI and Anthropic formats. It leverages the MNN LLM Engine for optimized local execution.

---

## Frequently Asked Questions

Common issues regarding compilation, model conversion, and runtime errors are documented in the FAQ. For solutions to common problems, see [Frequently Asked Questions](#9.4).

- **Compilation**: Handling Protobuf version conflicts and CMake environment issues [docs/faq.md:34-79]().
- **Conversion**: Troubleshooting "NOT_SUPPORTED_OP" and result inconsistencies [docs/faq.md:103-116]().
- **Runtime**: Solving "compute shape error" and layout conversion (NC4HW4) issues [docs/faq.md:138-179]().

**Sources:** [docs/faq.md:1-411]()

---

## Tooling System Overview

The following diagram illustrates how MNN tools bridge the gap between high-level models and hardware-optimized binaries.

### MNN Tooling Ecosystem Architecture
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["Developer / Researcher"]
        Task1["Inspect Model Structure"]
        Task2["Validate Results"]
        Task3["Optimize Binary Size"]
    end

    subgraph "Code_Entity_Space"
        MNN_Model[/"model.mnn"/]
        
        subgraph "Inspection_Layer"
            GetMNNInfo["GetMNNInfo.cpp"]
            Netron["Netron (JS/Python)"]
        end
        
        subgraph "Execution_Layer"
            ModuleBasic["ModuleBasic.cpp"]
            TestModel["testModel.cpp"]
        end
        
        subgraph "Optimization_Layer"
            PruneScript["prue_mnn_ops.py"]
            RegCPU["CPUOPRegister.cpp"]
            RegMetal["MetalOPRegister.mm"]
        end
    end

    User --> Task1
    User --> Task2
    User --> Task3

    Task1 --> GetMNNInfo
    Task1 --> Netron
    Task2 --> ModuleBasic
    Task2 --> TestModel
    Task3 --> PruneScript

    GetMNNInfo --> MNN_Model
    ModuleBasic --> MNN_Model
    PruneScript --> RegCPU
    PruneScript --> RegMetal
```
**Sources:** [tools/cpp/GetMNNInfo.cpp](), [tools/cpp/ModuleBasic.cpp](), [tools/script/prue_mnn_ops.py](), [tools/cpp/testModel.cpp]()

### Performance Diagnostic Flow
```mermaid
graph LR
    subgraph "Performance_Profiling_Flow"
        Start["Run Inference"]
        Trace["MNN_OPEN_TIME_TRACE"]
        Stats["_initTensorStatic()"]
        
        subgraph "Metrics"
            Latency["Avg/Min/Max Latency"]
            OpBreakdown["Per-Op Time Trace"]
            MemUsage["Memory Mode"]
        end
        
        Start --> Trace
        Trace --> Stats
        Stats --> Latency
        Stats --> OpBreakdown
        Stats --> MemUsage
    end
```
**Sources:** [tools/cpp/ModuleBasic.cpp:14, 132, 540-586](), [test/main.cpp:27-56]()

---

