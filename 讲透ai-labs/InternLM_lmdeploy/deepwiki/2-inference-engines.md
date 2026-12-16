<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 2 Inference Engines · fetched 2026-11-19 -->

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lmdeploy/metrics/loggers.py](lmdeploy/metrics/loggers.py)
- [lmdeploy/metrics/metrics_processor.py](lmdeploy/metrics/metrics_processor.py)
- [lmdeploy/metrics/stats.py](lmdeploy/metrics/stats.py)
- [lmdeploy/pytorch/engine/engine.py](lmdeploy/pytorch/engine/engine.py)
- [lmdeploy/pytorch/engine/engine_checker.py](lmdeploy/pytorch/engine/engine_checker.py)
- [lmdeploy/pytorch/engine/engine_instance.py](lmdeploy/pytorch/engine/engine_instance.py)
- [lmdeploy/pytorch/engine/logits_process.py](lmdeploy/pytorch/engine/logits_process.py)
- [lmdeploy/pytorch/engine/request.py](lmdeploy/pytorch/engine/request.py)
- [lmdeploy/pytorch/messages.py](lmdeploy/pytorch/messages.py)
- [src/turbomind/engine/engine.cc](src/turbomind/engine/engine.cc)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [src/turbomind/utils/metrics.h](src/turbomind/utils/metrics.h)
- [tests/pytorch/engine/test_request.py](tests/pytorch/engine/test_request.py)
- [tests/test_lmdeploy/test_metrics_loggers.py](tests/test_lmdeploy/test_metrics_loggers.py)

</details>



LMDeploy provides two distinct inference engines that serve different deployment scenarios: **TurboMind** (C++ high-performance) and **PyTorchEngine** (Python flexible). This page introduces both engines, explains the backend selection mechanism, and outlines when to use each engine based on your requirements.

For detailed information about specific engine implementations, see [TurboMind Engine](#2.1) and [PyTorch Engine](#2.2). For how requests are managed across engines, see [Request Management and Session Handling](#2.4).

## Dual-Engine Architecture

LMDeploy's architecture allows users to choose between two fundamentally different inference backends. The `AsyncEngine` [lmdeploy/serve/core.py:33]() serves as the unified orchestrator that works with either backend transparently. When initializing an engine, the system selects the appropriate backend or uses the user-specified choice via `TurbomindEngineConfig` [lmdeploy/messages.py:28]() or `PytorchEngineConfig` [lmdeploy/messages.py:26]().

### System Architecture Diagram

This diagram maps the high-level components to their corresponding code entities, showing the path from a user request to the specific engine backend.

```mermaid
graph TB
    User["User/Application"]
    API["API Server<br/>(lmdeploy.serve.openai.api_server:api_server)"]
    
    subgraph "Backend Configuration"
        TMConfig["TurbomindEngineConfig<br/>(lmdeploy.messages:TurbomindEngineConfig)"]
        PTConfig["PytorchEngineConfig<br/>(lmdeploy.messages:PytorchEngineConfig)"]
    end
    
    subgraph "TurboMind Backend"
        TMEngine["TurboMind<br/>(lmdeploy.turbomind.turbomind:TurboMind)"]
        TMLib["_turbomind C++ Binding<br/>(lmdeploy.turbomind.turbomind:31)"]
        TMWeight["_process_weights<br/>(lmdeploy.turbomind.turbomind:170)"]
    end
    
    subgraph "PyTorch Backend"
        PTEngine["Engine<br/>(lmdeploy.pytorch.engine.engine:Engine)"]
        CacheCfg["CacheConfig<br/>(lmdeploy.pytorch.config:CacheConfig)"]
        DistCfg["DistConfig<br/>(lmdeploy.pytorch.config:DistConfig)"]
    end
    
    User --> API
    API --> TMConfig
    API --> PTConfig
    
    TMConfig --> TMEngine
    PTConfig --> PTEngine
    
    TMEngine --> TMLib
    TMEngine --> TMWeight
    
    PTEngine --> CacheCfg
    PTEngine --> DistCfg
```

**Sources:** [lmdeploy/serve/openai/api_server.py:25-33](), [lmdeploy/turbomind/turbomind.py:108-171](), [lmdeploy/messages.py:26-28](), [lmdeploy/pytorch/config.py:108-158]()

## Backend Selection Logic

The system determines which backend to use through internal selection logic or via explicit user specification. The selection considers model architecture compatibility, specifically checking if a model is optimized for TurboMind's C++ kernels via the `is_supported` check.

```mermaid
graph TD
    Start["Inference Request"]
    ExplicitBackend{"User specified<br/>backend?"}
    UseSpecified["Use specified backend:<br/>'turbomind' or 'pytorch'"]
    
    AutoDetect["Internal Selection Logic"]
    
    CheckSupported{"Model in<br/>is_supported()?<br/>(lmdeploy.turbomind.supported_models)"}
    
    UseTM["Return 'turbomind'"]
    UsePT["Return 'pytorch'"]
    
    Start --> ExplicitBackend
    ExplicitBackend -->|Yes| UseSpecified
    ExplicitBackend -->|No| AutoDetect
    
    AutoDetect --> CheckSupported
    
    CheckSupported -->|No| UsePT
    CheckSupported -->|Yes| UseTM
```

**Sources:** [lmdeploy/turbomind/turbomind.py:26](), [lmdeploy/turbomind/turbomind.py:123-129](), [lmdeploy/cli/chat.py:1-50]()

## TurboMind Engine Overview

TurboMind is a C++-based inference engine optimized for maximum performance. It focuses on achieving the highest possible throughput and lowest latency through advanced C++/CUDA kernels and optimized memory management. It exposes its functionalities to Python via `pybind11` bindings [src/turbomind/python/bind.cpp:11-15](). The core logic is encapsulated within the `turbomind::Engine` class [src/turbomind/engine/engine.cc:17]().

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Language** | C++ with Python bindings via `_turbomind` [lmdeploy/turbomind/turbomind.py:31]() |
| **Focus** | Extreme performance optimization for supported architectures |
| **Weight Processing** | Parallelized weight processing via `ThreadPoolExecutor` [lmdeploy/turbomind/turbomind.py:11]() |
| **KV Cache** | Blocked KV cache with optional INT4, INT8, FP8, or TurboQuant [lmdeploy/messages.py:20-27]() |
| **Parallelism** | Supports complex TP, DP, EP, and CP configurations [lmdeploy/turbomind/turbomind.py:87-101]() |

### TurboMind Component Association

This diagram bridges the TurboMind logical components to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Python Interface"
        TM["TurboMind Class"] -->|"lmdeploy/turbomind/turbomind.py"| TM_Entity["TurboMind"]
    end
    
    subgraph "C++ Binding Layer"
        TM_Entity -->|"_tm.TensorMap"| TMap["TensorMap"]
        TM_Entity -->|"_tm.from_dlpack"| DLPack["DLPack Interface"]
        TMap -- "pybind11" --> Pybind11["src/turbomind/python/bind.cpp"]
    end
    
    subgraph "Parallel Execution"
        TM_Entity -->|"update_parallel_config"| PCfg["update_parallel_config"]
        TM_Entity -->|"_process_weights"| WP["_process_weights"]
    end

    subgraph "Core C++ Engine"
        Pybind11 --> CppEngine["turbomind::Engine<br/>(src/turbomind/engine/engine.cc)"]
        CppEngine --> ModelExecutor["ModelExecutor<br/>(src/turbomind/engine/model_executor.h)"]
        CppEngine --> Scheduler["Scheduler<br/>(src/turbomind/engine/scheduler.h)"]
    end
```

**Sources:** [lmdeploy/turbomind/turbomind.py:50-67](), [lmdeploy/turbomind/turbomind.py:87-106](), [lmdeploy/turbomind/turbomind.py:108-171](), [src/turbomind/python/bind.cpp:11-15](), [src/turbomind/engine/engine.cc:17](), [src/turbomind/engine/model_executor.h](), [src/turbomind/engine/scheduler.h]()

## PyTorch Engine Overview

The PyTorch engine is implemented in Python and provides maximum flexibility for supporting diverse model architectures and hardware platforms. The main entry point for the PyTorch engine is the `Engine` class [lmdeploy/pytorch/engine/engine.py:93](). It manages the entire inference lifecycle, from configuration and model loading to scheduling and execution.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Language** | Pure Python (PyTorch) [lmdeploy/pytorch/config.py:7]() |
| **Focus** | Flexibility, rapid experimentation, and broad platform support |
| **Configuration** | Extensive control via `SchedulerConfig`, `CacheConfig`, and `DistConfig` [lmdeploy/pytorch/config.py:96-158]() |
| **Hardware Support** | Configurable via `device_type` (CUDA, Ascend, etc.) [lmdeploy/pytorch/config.py:92]() |
| **Advanced Features** | Supports CUDA Graph capture batch sizes [lmdeploy/pytorch/config.py:17-32]() |
| **Request Management** | Uses `RequestManager` [lmdeploy/pytorch/engine/request.py:175]() for asynchronous request handling |
| **Metrics** | Integrates with `MetricsProcessor` [lmdeploy/metrics/metrics_processor.py:13]() for performance monitoring |

### PyTorch Component Association

This diagram bridges the PyTorch engine logical components to the specific code classes and files that implement them.

```mermaid
graph LR
    subgraph "Core Engine"
        PTEngine["Engine<br/>(lmdeploy.pytorch.engine.engine:Engine)"]
        PTEngine -- "build_scheduler_config" --> SchedulerConfig["SchedulerConfig<br/>(lmdeploy.pytorch.config:SchedulerConfig)"]
        PTEngine -- "build_cache_config" --> CacheConfig["CacheConfig<br/>(lmdeploy.pytorch.config:CacheConfig)"]
        PTEngine -- "build_dist_config" --> DistConfig["DistConfig<br/>(lmdeploy.pytorch.config:DistConfig)"]
        PTEngine -- "RequestManager" --> ReqManager["RequestManager<br/>(lmdeploy.pytorch.engine.request:RequestManager)"]
        PTEngine -- "EngineChecker" --> EngChecker["EngineChecker<br/>(lmdeploy/pytorch/engine/engine_checker.py:13)"]
        PTEngine -- "MetricsProcessor" --> MetricsProc["MetricsProcessor<br/>(lmdeploy/metrics/metrics_processor.py:13)"]
    end
    
    subgraph "Configuration Builders"
        ConfigBuilder["ConfigBuilder<br/>(lmdeploy.pytorch.engine.config_builder:ConfigBuilder)"]
        ConfigBuilder -- "update_engine_config" --> PytorchEngineConfig["PytorchEngineConfig<br/>(lmdeploy.messages:PytorchEngineConfig)"]
    end

    PTEngine --> ConfigBuilder
    ReqManager -- "RequestSender" --> ReqSender["RequestSender<br/>(lmdeploy/pytorch/engine/request.py:67)"]
    EngChecker -- "check environment" --> TorchChecker["TorchChecker<br/>(lmdeploy/pytorch/check_env/torch:TorchChecker)"]
    MetricsProc -- "update_schedule_stats" --> SchedulerStats["SchedulerStats<br/>(lmdeploy/metrics/stats.py:13)"]
    MetricsProc -- "record_iteration" --> IterationStats["IterationStats<br/>(lmdeploy/metrics/stats.py:96)"]
```

**Sources:** [lmdeploy/pytorch/engine/engine.py:93-173](), [lmdeploy/pytorch/config.py:96-176](), [lmdeploy/messages.py:12](), [lmdeploy/pytorch/engine/request.py:175](), [lmdeploy/pytorch/engine/engine_checker.py:13](), [lmdeploy/metrics/metrics_processor.py:13](), [lmdeploy/metrics/stats.py:13](), [lmdeploy/metrics/stats.py:96]()

## Comparison and Trade-offs

| Aspect | TurboMind | PyTorch Engine |
|--------|-----------|----------------|
| **Implementation** | C++ core with Python bindings | Python/PyTorch |
| **Parallelism** | TP, DP, CP, EP [lmdeploy/turbomind/turbomind.py:87-101]() | TP, DP, EP [lmdeploy/pytorch/config.py:159-170]() |
| **KV Cache Quant** | INT4, INT8, FP8, TurboQuant [lmdeploy/messages.py:20-27]() | INT4, INT8, FP8 [lmdeploy/pytorch/config.py:121]() |
| **Model Format** | HF, AWQ, GPTQ, FP8, MXFP4 [lmdeploy/cli/utils.py:140-150]() | HF, AWQ, GPTQ [lmdeploy/pytorch/config.py:44-50]() |
| **Serving Role** | Hybrid, Prefill, Decode [lmdeploy/pytorch/disagg/config.py:11]() | Hybrid, Prefill, Decode [lmdeploy/pytorch/config.py:132]() |

**Sources:** [lmdeploy/messages.py:20-27](), [lmdeploy/turbomind/turbomind.py:87-101](), [lmdeploy/pytorch/config.py:121-170](), [lmdeploy/cli/utils.py:140-150]()

## When to Use Each Engine

### Use TurboMind When:
- **Maximum performance** is required for standard LLM architectures (e.g., Llama, InternLM, Qwen).
- You are deploying on **NVIDIA GPUs** where optimized kernels like **MXFP4** provide significant speedups [lmdeploy/cli/utils.py:149]().
- You need specialized quantization like **TurboQuant** [lmdeploy/messages.py:27]().
- You require **Context Parallelism (CP)** for extremely long sequences [lmdeploy/turbomind/turbomind.py:96]().

### Use PyTorch Engine When:
- You need to deploy on **diverse hardware** platforms where PyTorch provides better compatibility [lmdeploy/pytorch/config.py:92]().
- You are using **Mixture-of-Experts (MoE)** models that benefit from flexible **Expert Parallelism (EP)** [lmdeploy/pytorch/config.py:160]().
- You require **CUDA Graph** optimization for specific batch sizes to reduce CPU overhead [lmdeploy/pytorch/config.py:147-149]().
- You are implementing **Disaggregated Serving** (Prefill-Decode separation) via specialized roles [lmdeploy/pytorch/config.py:131-133]().
- You need to utilize **Prefix Caching** with specific budget and interval controls [lmdeploy/pytorch/config.py:124-125]().

---

For implementation details of each engine, see:
- [TurboMind Engine](#2.1) for C++/CUDA engine internals and weight processing.
- [PyTorch Engine](#2.2) for the Python-based engine architecture and execution strategies.
- [Engine Configuration](#2.3) for a deep dive into `TurbomindEngineConfig` and `PytorchEngineConfig`.
- [Memory Management and KV Cache](#2.5) for details on paging and cache policies.

---

