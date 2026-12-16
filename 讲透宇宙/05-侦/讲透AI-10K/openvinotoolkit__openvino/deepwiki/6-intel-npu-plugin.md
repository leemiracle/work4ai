<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 6 Intel NPU Plugin · fetched 2026-11-19 -->

# Intel NPU Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/articles_en/openvino-workflow/running-inference/inference-devices-and-modes/npu-device.rst](docs/articles_en/openvino-workflow/running-inference/inference-devices-and-modes/npu-device.rst)
- [src/bindings/python/src/pyopenvino/core/properties/properties.cpp](src/bindings/python/src/pyopenvino/core/properties/properties.cpp)
- [src/bindings/python/tests/test_runtime/test_properties.py](src/bindings/python/tests/test_runtime/test_properties.py)
- [src/inference/include/openvino/runtime/intel_npu/properties.hpp](src/inference/include/openvino/runtime/intel_npu/properties.hpp)
- [src/inference/include/openvino/runtime/properties.hpp](src/inference/include/openvino/runtime/properties.hpp)
- [src/plugins/intel_npu/README.md](src/plugins/intel_npu/README.md)
- [src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp](src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp)
- [src/plugins/intel_npu/src/al/include/intel_npu/npu_private_properties.hpp](src/plugins/intel_npu/src/al/include/intel_npu/npu_private_properties.hpp)
- [src/plugins/intel_npu/src/common/include/intel_npu/common/iparser.hpp](src/plugins/intel_npu/src/common/include/intel_npu/common/iparser.hpp)
- [src/plugins/intel_npu/src/compiler_adapter/include/parser.hpp](src/plugins/intel_npu/src/compiler_adapter/include/parser.hpp)
- [src/plugins/intel_npu/src/compiler_adapter/src/model_serializer.cpp](src/plugins/intel_npu/src/compiler_adapter/src/model_serializer.cpp)
- [src/plugins/intel_npu/src/plugin/include/blob_format_importers.hpp](src/plugins/intel_npu/src/plugin/include/blob_format_importers.hpp)
- [src/plugins/intel_npu/src/plugin/include/compiled_model.hpp](src/plugins/intel_npu/src/plugin/include/compiled_model.hpp)
- [src/plugins/intel_npu/src/plugin/include/metadata.hpp](src/plugins/intel_npu/src/plugin/include/metadata.hpp)
- [src/plugins/intel_npu/src/plugin/include/plugin.hpp](src/plugins/intel_npu/src/plugin/include/plugin.hpp)
- [src/plugins/intel_npu/src/plugin/src/blob_format_importers.cpp](src/plugins/intel_npu/src/plugin/src/blob_format_importers.cpp)
- [src/plugins/intel_npu/src/plugin/src/compiled_model.cpp](src/plugins/intel_npu/src/plugin/src/compiled_model.cpp)
- [src/plugins/intel_npu/src/plugin/src/metadata.cpp](src/plugins/intel_npu/src/plugin/src/metadata.cpp)
- [src/plugins/intel_npu/src/plugin/src/plugin.cpp](src/plugins/intel_npu/src/plugin/src/plugin.cpp)
- [src/plugins/intel_npu/tests/functional/behavior/compiled_model/property.cpp](src/plugins/intel_npu/tests/functional/behavior/compiled_model/property.cpp)
- [src/plugins/intel_npu/tests/functional/behavior/npu_driver_compiler_adapter/custom_stream.cpp](src/plugins/intel_npu/tests/functional/behavior/npu_driver_compiler_adapter/custom_stream.cpp)
- [src/plugins/intel_npu/tests/functional/behavior/ov_infer_request/compile_and_infer.cpp](src/plugins/intel_npu/tests/functional/behavior/ov_infer_request/compile_and_infer.cpp)
- [src/plugins/intel_npu/tests/unit/npu/blob_format_importers.cpp](src/plugins/intel_npu/tests/unit/npu/blob_format_importers.cpp)
- [src/plugins/intel_npu/tests/unit/npu/metadata/metadata_version.cpp](src/plugins/intel_npu/tests/unit/npu/metadata/metadata_version.cpp)
- [src/plugins/intel_npu/tests/unit/npu/metadata/metadata_wrappers.hpp](src/plugins/intel_npu/tests/unit/npu/metadata/metadata_wrappers.hpp)

</details>



## Purpose and Scope

The Intel NPU plugin integrates Intel® Neural Processing Unit hardware into the OpenVINO runtime [src/plugins/intel_npu/README.md:6](). It implements the unified `ov::IPlugin` interface [src/plugins/intel_npu/README.md:52]() and exposes two major execution architectures:

1. **Direct Compilation and Zero Backend Path** — Compiles models directly via compiler adapters (`DriverCompilerAdapter` or `PluginCompilerAdapter`) [src/plugins/intel_npu/README.md:26-38]() into proprietary ELF blobs or graph descriptors executed entirely on the NPU via the Level Zero (L0) driver API (`ZeroInferRequest`, `Pipeline`, `Graph`) [src/plugins/intel_npu/README.md:53-54](). For comprehensive technical details, see [NPU Plugin Core and Zero Backend](#6.1).
2. **NPUW Partitioning and Heterogeneous Execution Path** — Activated when `ov::intel_npu::use_npuw` is enabled [src/plugins/intel_npu/src/plugin/src/plugin.cpp:67-70](). This path partitions models (`Partitioner`) across heterogeneous devices (`NPU`, `CPU`, `GPU`), manages weights using `weights::Bank` with deferred decompression (`LazyTensor`), and provides specialized optimizations for Large Language Models (LLMs), audio, embedding, and diffusion pipelines. For detailed specifications, see [NPUW Compiled Model and Partitioning](#6.2), [NPUW LLM Inference](#6.3), and [NPUW Specialized Model Pipelines](#6.4).

Sources: [src/plugins/intel_npu/README.md:6](), [src/plugins/intel_npu/README.md:26-54](), [src/plugins/intel_npu/src/plugin/src/plugin.cpp:10-21]()

---

## Plugin Initialization and Configuration

The entry point for the plugin is `intel_npu::Plugin`, which initializes device enumeration via backends and populates supported configuration options using `OptionsDesc` [src/plugins/intel_npu/src/plugin/src/plugin.cpp:171-176]().

### Configuration Management
Configuration parameters handle both runtime properties (such as `ov::device::id` [src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp:174-186](), `ov::cache_dir` [src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp:188-200](), and `ov::hint::performance_mode` [src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp:17-33]()) and compile-time compilation parameters (such as `ov::intel_npu::platform` [src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp:154-172](), `ov::intel_npu::compiler_type` [src/plugins/intel_npu/README.md:27](), and `ov::hint::inference_precision` [src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp:51-76]()). A `FilteredConfig` wrapper gates options based on compiler support and driver version compatibility [src/plugins/intel_npu/src/plugin/src/plugin.cpp:132-170]().

Model caching is supported via two mechanisms: UMD dynamic model caching (enabled by default in the driver) and OpenVINO model caching (enabled via `ov::cache_dir`, which bypasses UMD caching) [docs/articles_en/openvino-workflow/running-inference/inference-devices-and-modes/npu-device.rst:76-105]().

Sources: [src/plugins/intel_npu/src/plugin/src/plugin.cpp:132-176](), [src/plugins/intel_npu/src/al/include/intel_npu/config/options.hpp:17-214](), [docs/articles_en/openvino-workflow/running-inference/inference-devices-and-modes/npu-device.rst:76-105]()

---

## Compilation Dispatch Flow

When `Core::compile_model` is invoked, `Plugin::compile_model` inspects properties to determine whether to use the NPUW heterogeneous framework or the direct hardware compilation path [src/plugins/intel_npu/src/plugin/src/plugin.cpp:67-72]().

### Compilation Dispatch Architecture

Title: "Plugin compile_model dispatch mapping code entities"

```mermaid
flowchart TD
    PluginCompile["intel_npu::Plugin::compile_model"] --> CheckNPUW{"ov::intel_npu::use_npuw"}
    CheckNPUW -->|"true"| NPUWCreate["ov::npuw::ICompiledModel::create"]
    NPUWCreate --> CheckLLM{"ov::intel_npu::npuw::llm::enabled"}
    CheckLLM -->|"true"| LLMModel["ov::npuw::LLMCompiledModel"]
    CheckLLM -->|"false"| NPUWModel["ov::npuw::CompiledModel"]
    
    CheckNPUW -->|"false"| FactoryMake["intel_npu::CompilerAdapterFactory::makeAdapter"]
    FactoryMake --> CompilerTypeCheck{"ov::intel_npu::compiler_type"}
    CompilerTypeCheck -->|"DRIVER"| DriverAdapter["intel_npu::DriverCompilerAdapter"]
    CompilerTypeCheck -->|"PLUGIN"| PluginAdapter["intel_npu::PluginCompilerAdapter"]
    
    DriverAdapter --> ZeGraph["intel_npu::ZeGraphExtWrappers::getGraphDescriptor"]
    PluginAdapter --> VCLImpl["intel_npu::VCLCompilerImpl::compile"]
    
    ZeGraph --> DirectGraph["intel_npu::Graph (IGraph)"]
    VCLImpl --> DirectGraph
    DirectGraph --> CompiledModel["intel_npu::CompiledModel"]
```

Sources: [src/plugins/intel_npu/src/plugin/src/plugin.cpp:67-82](), [src/plugins/intel_npu/README.md:30-46]()

---

## Direct Compilation and Zero Backend

The direct execution path handles standard OpenVINO models (`ov::Model`) by converting them into target-specific binaries via either `DriverCompilerAdapter` (delegating to the Level Zero driver graph extension) or `PluginCompilerAdapter` (invoking the in-process VCL compiler library) [src/plugins/intel_npu/README.md:52-54](). 

The resulting graph (`IGraph` derivatives such as `Graph`, `WeightlessGraph`, or `DynamicGraph`) manages device-side memory allocation and command list creation via the Level Zero API [src/plugins/intel_npu/README.md:91-113]().

For detailed coverage of the compilation adapters, graph variants, memory management, and `ZeroInferRequest` execution, see [NPU Plugin Core and Zero Backend](#6.1).

Sources: [src/plugins/intel_npu/README.md:50-113](), [src/plugins/intel_npu/src/plugin/src/plugin.cpp:10-15]()

---

## NPUW Model Partitioning and Heterogeneous Execution

The NPUW subsystem intercepts compilation when `ov::intel_npu::use_npuw` is requested, enabling graph partitioning across mixed hardware topologies (`NPU`, `CPU`, `GPU`) [src/plugins/intel_npu/src/plugin/src/plugin.cpp:67-72](). 

### NPUW Subsystem Architecture

Title: "NPUW partitioning and execution mapping code entities"

```mermaid
flowchart LR
    EntryPoint["ov::npuw::ICompiledModel::create"] --> Partitioner["ov::npuw::Partitioner"]
    Partitioner --> SubgraphList["std::vector<ov::Model> Subgraphs"]
    SubgraphList --> CompileSub["compile_submodel()"]
    CompileSub --> TargetCore["ov::Core::compile_model() on NPU/CPU/GPU"]
    
    EntryPoint --> WeightsBank["ov::npuw::weights::Bank"]
    WeightsBank --> LazyTensor["ov::npuw::LazyTensor (Deferred Decompression)"]
    
    EntryPoint --> InferReq["ov::npuw::JustSyncInferRequest"]
```

For complete details on the partitioner logic, weights banking with `LazyTensor`, ORC serialization/deserialization, and synchronization request wrappers (`JustSyncInferRequest` and `UnfoldSyncInferRequest`), see [NPUW Compiled Model and Partitioning](#6.2).

Sources: [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:38-150](), [src/plugins/intel_npu/README.md:67-83]()

---

## NPUW LLM Inference and Specialized Pipelines

To achieve optimal performance on generative AI workloads, `LLMCompiledModel` provides dedicated transformations for Large Language Models [src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.cpp:1-57](). 

### Key Generative & Specialized Optimizations
* **KV-Cache Strategies & Descriptors**: Manages key-value cache memory blocks, sliding-window mask matchers, and separate prefill, generate, and language-model head compilation stages. For details, see [NPUW LLM Inference](#6.3).
* **Attention Optimizations**: Integrates host Flash Attention, Pyramid Attention, PagedAttention, and Group Query Attention (GQA) decompositions. For details, see [NPUW LLM Inference](#6.3) and [NPUW Specialized Model Pipelines](#6.4).
* **Advanced Features**: Supports LoRA weights dynamic injection, chunked/continued prefill, prefix caching, LongRoPE, and Eagle3 decoding. For details, see [NPUW LLM Inference](#6.3).
* **Specialized Pipelines**: Delivers dedicated execution graphs for Mixture of Experts (MoE), speech-to-text (Whisper), embedding models, and diffusion models (Flux2). For complete details, see [NPUW Specialized Model Pipelines](#6.4).

Sources: [src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.cpp:1-57](), [src/plugins/intel_npu/src/plugin/src/plugin.cpp:17-21]()

---

