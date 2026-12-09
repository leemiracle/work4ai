<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 2 Inference Engines · fetched 2026-11-28 -->

# Inference Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh-CN.md](README_zh-CN.md)
- [docs/en/supported_models/supported_models.md](docs/en/supported_models/supported_models.md)
- [docs/zh_cn/supported_models/supported_models.md](docs/zh_cn/supported_models/supported_models.md)
- [lmdeploy/archs.py](lmdeploy/archs.py)
- [lmdeploy/cli/chat.py](lmdeploy/cli/chat.py)
- [lmdeploy/cli/cli.py](lmdeploy/cli/cli.py)
- [lmdeploy/cli/entrypoint.py](lmdeploy/cli/entrypoint.py)
- [lmdeploy/cli/serve.py](lmdeploy/cli/serve.py)
- [lmdeploy/cli/utils.py](lmdeploy/cli/utils.py)
- [lmdeploy/messages.py](lmdeploy/messages.py)
- [lmdeploy/model.py](lmdeploy/model.py)
- [lmdeploy/pytorch/config.py](lmdeploy/pytorch/config.py)
- [lmdeploy/pytorch/engine/config_builder.py](lmdeploy/pytorch/engine/config_builder.py)
- [lmdeploy/pytorch/models/module_map.py](lmdeploy/pytorch/models/module_map.py)
- [lmdeploy/serve/openai/api_client.py](lmdeploy/serve/openai/api_client.py)
- [lmdeploy/serve/openai/api_server.py](lmdeploy/serve/openai/api_server.py)
- [lmdeploy/serve/openai/protocol.py](lmdeploy/serve/openai/protocol.py)
- [lmdeploy/serve/proxy/proxy.py](lmdeploy/serve/proxy/proxy.py)
- [lmdeploy/turbomind/supported_models.py](lmdeploy/turbomind/supported_models.py)
- [lmdeploy/turbomind/turbomind.py](lmdeploy/turbomind/turbomind.py)
- [lmdeploy/vl/model/builder.py](lmdeploy/vl/model/builder.py)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [tests/test_lmdeploy/test_model.py](tests/test_lmdeploy/test_model.py)

</details>



LMDeploy provides two distinct inference engines that serve different deployment scenarios: **TurboMind** (C++ high-performance) and **PyTorchEngine** (Python flexible). This page introduces both engines, explains the backend selection mechanism, and outlines when to use each engine based on your requirements.

For detailed information about specific engine implementations, see [TurboMind Engine](#2.1) and [PyTorch Engine](#2.2). For how requests are managed across engines, see [Request Management and Session Handling](#2.4).

## Dual-Engine Architecture

LMDeploy's architecture allows users to choose between two fundamentally different inference backends. The `AsyncEngine` [lmdeploy/serve/core.py:50]() serves as the unified orchestrator that works with either backend transparently. When initializing an engine, the system selects the appropriate backend or uses the user-specified choice via `TurbomindEngineConfig` [lmdeploy/messages.py:37]() or `PytorchEngineConfig` [lmdeploy/messages.py:35]().

### System Architecture Diagram

This diagram maps the high-level components to their corresponding code entities, showing the path from a user request to the specific engine backend.

```mermaid
graph TB
    User["User/Application"]
    API["API Server<br/>(lmdeploy.serve.openai.api_server:router)"]
    
    subgraph "Backend Configuration"
        TMConfig["TurbomindEngineConfig<br/>(lmdeploy.messages:TurbomindEngineConfig)"]
        PTConfig["PytorchEngineConfig<br/>(lmdeploy.messages:PytorchEngineConfig)"]
    end
    
    subgraph "TurboMind Backend"
        TMEngine["TurboMind<br/>(lmdeploy.turbomind.turbomind:TurboMind)"]
        TMLib["_turbomind C++ Binding<br/>(lmdeploy.turbomind.turbomind:30)"]
        TMWeight["_process_weights<br/>(lmdeploy.turbomind.turbomind:177)"]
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

**Sources:** [lmdeploy/serve/openai/api_server.py:35-37](), [lmdeploy/turbomind/turbomind.py:111-186](), [lmdeploy/messages.py:35-37](), [lmdeploy/pytorch/config.py:108-158]()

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

**Sources:** [lmdeploy/turbomind/turbomind.py:25](), [lmdeploy/turbomind/supported_models.py:1-50](), [docs/en/supported_models/supported_models.md:5-62]()

## TurboMind Engine Overview

TurboMind is a C++-based inference engine optimized for maximum performance. It focuses on achieving the highest possible throughput and lowest latency through advanced C++/CUDA kernels and optimized memory management.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Language** | C++ with Python bindings via `_turbomind` [lmdeploy/turbomind/turbomind.py:30]() |
| **Focus** | Extreme performance optimization for supported architectures |
| **Weight Processing** | Parallelized weight processing via `ThreadPoolExecutor` [lmdeploy/turbomind/turbomind.py:179-181]() |
| **KV Cache** | Blocked KV cache with optional INT4, INT8, or FP8 quantization [lmdeploy/messages.py:20-27]() |
| **Parallelism** | Supports complex TP, DP, and CP (Context Parallel) configurations [lmdeploy/turbomind/turbomind.py:68-109]() |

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
    end
    
    subgraph "Parallel Execution"
        TM_Entity -->|"update_parallel_config"| PCfg["update_parallel_config"]
        TM_Entity -->|"_process_weights"| WP["WeightProcessor"]
    end
```

**Sources:** [lmdeploy/turbomind/turbomind.py:48-65](), [lmdeploy/turbomind/turbomind.py:83-109](), [lmdeploy/turbomind/turbomind.py:111-186]()

## PyTorch Engine Overview

The PyTorch engine is implemented in Python and provides maximum flexibility for supporting diverse model architectures and hardware platforms.

### Key Characteristics

| Feature | Description |
|---------|-------------|
| **Language** | Pure Python (PyTorch) [lmdeploy/pytorch/config.py:7]() |
| **Focus** | Flexibility, rapid experimentation, and broad platform support |
| **Configuration** | Extensive control via `SchedulerConfig`, `CacheConfig`, and `DistConfig` [lmdeploy/pytorch/config.py:96-158]() |
| **Hardware** | NVIDIA (CUDA), Huawei Ascend, AMD (ROCm), and more [docs/en/supported_models/supported_models.md:62-100]() |
| **Advanced Features** | Supports Graph mode on Ascend and CUDA Graph on NVIDIA [README.md:50-52]() |

### PyTorch Component Association

This diagram bridges the PyTorch engine logical components to the specific code classes and files that implement them.

```mermaid
graph LR
    subgraph "Core Configuration"
        PTE["PytorchEngineConfig"] -->|"lmdeploy/messages.py"| PTE_Entity["PytorchEngineConfig"]
    end
    
    subgraph "Memory & Scheduling"
        PTE_Entity -->|"lmdeploy/pytorch/config.py"| CCH["CacheConfig"]
        PTE_Entity -->|"lmdeploy/pytorch/config.py"| SCH["SchedulerConfig"]
    end
    
    subgraph "Distributed Strategy"
        PTE_Entity -->|"lmdeploy/pytorch/config.py"| DC["DistConfig"]
        DC -->|"TPMode"| TPM["TPMode"]
    end
```

**Sources:** [lmdeploy/pytorch/config.py:96-176](), [lmdeploy/messages.py:35]()

## Comparison and Trade-offs

| Aspect | TurboMind | PyTorch Engine |
|--------|-----------|----------------|
| **Implementation** | C++ core with Python bindings | Python/PyTorch |
| **Parallelism** | TP, DP, CP [lmdeploy/turbomind/turbomind.py:103]() | TP, DP, EP (Expert Parallel) [lmdeploy/pytorch/config.py:159-170]() |
| **KV Cache Quant** | INT4, INT8, FP8, TurboQuant [lmdeploy/messages.py:20-27]() | INT4, INT8, FP8 [lmdeploy/pytorch/config.py:121]() |
| **Model Format** | HF, AWQ, GPTQ, FP8, MXFP4 [lmdeploy/cli/utils.py:144-149]() | HF, AWQ, GPTQ [lmdeploy/pytorch/config.py:44-50]() |
| **Serving Role** | Hybrid, Prefill, Decode [lmdeploy/messages.py:11]() | Hybrid, Prefill, Decode [lmdeploy/pytorch/config.py:132]() |

**Sources:** [lmdeploy/messages.py:20-27](), [lmdeploy/turbomind/turbomind.py:103](), [lmdeploy/pytorch/config.py:121-170](), [lmdeploy/cli/utils.py:144-149]()

## When to Use Each Engine

### Use TurboMind When:
- **Maximum performance** is required for standard LLM architectures (e.g., Llama, InternLM, Qwen).
- You are deploying on **NVIDIA GPUs** (V100, A100, H100, etc.) where MXFP4 or optimized FP8 kernels provide significant speedups [README.md:38-39]().
- You need specialized quantization like **MXFP4** or **TurboQuant** [lmdeploy/messages.py:27](), [lmdeploy/cli/utils.py:149]().
- You require **Context Parallelism (CP)** for extremely long sequences [lmdeploy/turbomind/turbomind.py:100]().

### Use PyTorch Engine When:
- You need to deploy on **non-NVIDIA hardware** such as **Huawei Ascend** or **AMD ROCm** [README.md:51](), [docs/en/supported_models/supported_models.md:62-100]().
- You are using **Mixture-of-Experts (MoE)** models that benefit from **Expert Parallelism (EP)** [lmdeploy/pytorch/config.py:160]().
- You require **CUDA Graph** optimization for smaller batch sizes to reduce overhead [README.md:52]().
- You are implementing **Disaggregated Serving** (Prefill-Decode separation) via DLSlime or Mooncake integration [lmdeploy/pytorch/config.py:131-133](), [README.md:40]().
- You are using models with **Sliding Window Attention** (e.g., Mistral, Qwen1.5) which TurboMind does not currently support [docs/en/supported_models/supported_models.md:57]().

---

For implementation details of each engine, see:
- [TurboMind Engine](#2.1) for C++/CUDA engine internals and weight processing.
- [PyTorch Engine](#2.2) for the Python-based engine architecture and execution strategies.
- [Engine Configuration](#2.3) for a deep dive into `TurbomindEngineConfig` and `PytorchEngineConfig`.
- [Memory Management and KV Cache](#2.5) for details on paging and cache policies.

---

