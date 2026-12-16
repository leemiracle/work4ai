# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [deepinfer/__init__.py](deepinfer/__init__.py)

</details>



## Purpose and Scope

`DeepInfer` is the high-performance inference framework powering DeepSeek's large-scale production services [README.md:1-3](). It provides optimized offline inference and serving capabilities designed for advanced decoder architectures and heterogeneous hardware clusters [README.md:1-3](). 

This page outlines the top-level architecture, entry points, repository layout, and core execution pipeline of DeepInfer, linking to more detailed child pages for configuration and implementation specifics.

Sources: [`README.md:1-3`](), [`deepinfer/__init__.py:1-35`]()

---

## Supported Models and Hardware

### Supported Models
- **DeepSeek-V4.1-Flash** (including multi-head latent attention, mixture-of-experts routing, and multi-token prediction components) [README.md:5-8]()

### Supported Hardware
- **NVIDIA SM100 GPUs** [README.md:33-35]()
- **Huawei Ascend 950 NPUs** [README.md:33-36]()

Sources: [`README.md:5-37`](), [`deepinfer/environ.py:1-40`]()

---

## Top-Level Architecture

DeepInfer coordinates requests from user-facing entrypoints down to low-level hardware accelerators via an iterative scheduling engine, worker abstraction, model runners, and custom TileLang kernels.

```mermaid
graph TD
    User["User Entrypoint \n deepinfer/entrypoints/llm.py"] --> Engine["LLM Engine \n deepinfer/engine/llm_engine.py"]
    Engine --> Scheduler["C++ Engine Core Scheduler \n csrc/engine/scheduler.cpp"]
    Scheduler --> Worker["Worker Runtime \n deepinfer/worker/worker.py"]
    Worker --> Runner["Model Runner & CUDA Graph \n deepinfer/worker/model_runner.py"]
    Runner --> Exec["Model Executor & Layers \n deepinfer/model_executor/models/deepseek.py"]
    Exec --> Kernels["TileLang Kernels & Ops \n deepinfer/model_executor/layers/tilelang_ops"]

    subgraph "Child Pages"
        CP1["Getting Started and Examples \n #1.1"]
        CP2["Configuration and Environment Variables \n #1.2"]
    end
```

Sources: [`README.md:1-30`](), [`deepinfer/__init__.py:1-44`]()

---

## Repository Layout

```text
DeepInfer/
├── deepinfer/             # Python core library package
│   ├── engine/            # Request lifecycle, LLMEngine, and scheduling
│   ├── entrypoints/       # High-level user APIs (LLM)
│   ├── model_executor/    # Model definitions, layers, attention, and TileLang ops
│   ├── worker/            # Worker processes, runners, KV cache management, CUDA graph
│   └── ve/                # Vision encoder and multimodal processors
├── csrc/                  # Native C++ engine, sequence management, and pybind stubs
├── examples/              # Offline inference, benchmarking, and example sweeps
├── eval/                  # Evaluation benchmarks (AIME, GPQA, HLE)
└── tests/                 # Correctness, sampler, and batch-invariance tests
```

Sources: [`README.md:1-50`](), [`deepinfer/__init__.py:1-40`]()

---

## Child Pages

- **[Getting Started and Examples](#1.1)** — Installation, build scripts (`setup.py`, `Makefile`, `build.sh`), external vendor dependencies (`DeepEP`, `DeepGEMM`, `FlashMLA`, `DeepSelect`), requirement specs, and `examples/` scripts for offline inference, benchmarking, and parameter sweeps.
- **[Configuration and Environment Variables](#1.2)** — Environment variable descriptors (`deepinfer/environ.py`), argument utilities (`arg_utils.py`), configuration loader (`config.py`), and platform selection.

Sources: [`README.md:30-85`](), [`deepinfer/environ.py:1-40`]()

---

# Page: Getting Started and Examples

# Getting Started and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [build.sh](build.sh)

</details>



## Purpose and Scope
This page covers the installation procedures, build system configuration, dependency management, vendored submodule compilation, and the execution of offline inference and validation scripts within the DeepInfer framework. It bridges natural language user operations with the underlying code entities responsible for compiling the C++ engine core, running build scripts (`build.sh`, `Makefile`), and invoking offline inference examples.

Sources: [Makefile:1-32](), [README.md:1-107](), [build.sh:1-27]()

---

## Requirements and Environment Setup
DeepInfer requires a Linux environment with GCC `>= 13.0`, Python `3.12`, and accelerator-specific runtimes (CUDA `13` for NVIDIA, or CANN `9.2` for Ascend). Before building, an empty Python 3.12 environment must be created and activated.

### Prerequisites and Accelerator Selection
The build script (`build.sh`) reads the `DEEPINFER_ACCELERATOR` environment variable to configure the target platform and install appropriate requirements:
- **`nvidia`**: Installs NVIDIA-specific packages and pins `nvidia-nccl-cu13==2.32.3` [build.sh:16-19]().
- **`ascend`**: Configures the environment for Huawei Ascend 950 NPUs [README.md:36]().

Sources: [README.md:46-63](), [build.sh:1-27]()

---

## Build System and Compilation Architecture
The compilation pipeline is orchestrated through the top-level `Makefile` [Makefile:1-32](), the build wrapper `build.sh` [build.sh:1-27](), and accelerator scripts.

```mermaid
graph TD
    UserCommand["UserCommand"] -->|Runs| BuildSh["build.sh"]
    BuildSh -->|Validates Accelerator| AcceleratorCheck["DEEPINFER_ACCELERATOR"]
    AcceleratorCheck -->|Installs Pip Packages| ReqFile["requirements-{DEEPINFER_ACCELERATOR}.txt"]
    BuildSh -->|Patches NCCL if NVIDIA| NcclPatch["nvidia-nccl-cu13==2.32.3"]
    BuildSh -->|Builds Vendors| VendorScript["scripts/build_vendor.sh"]
    BuildSh -->|Builds Extension| PythonBuild["scripts/build.sh build"]

    subgraph "Natural Language Space"
        UserCommand
    end
    subgraph "Code Entity Space"
        BuildSh
        AcceleratorCheck
        ReqFile
        NcclPatch
        VendorScript
        PythonBuild
    end
```
*Figure 1: Natural Language to Code Entity mapping for the DeepInfer build and compilation pipeline.*

Sources: [Makefile:1-32](), [build.sh:1-27]()

---

## Vendored Dependencies
High-performance execution relies on vendored submodules and operators compiled via `scripts/build_vendor.sh`. The `Makefile` exposes specific build targets for each hardware accelerator:

- `make build-nvidia` / `make build-ascend`: Builds the core Python extension [Makefile:3-11]().
- `make vendor-nvidia` / `make vendor-ascend`: Compiles vendored operators in `vendor/` [Makefile:13-20]().

```mermaid
graph TD
    MakeTarget["Makefile"] -->|Invokes| BuildVendor["vendor-nvidia / vendor-ascend"]
    BuildVendor -->|Executes| VendorScript["scripts/build_vendor.sh"]
    VendorScript -->|Compiles| VendoredOps["vendor/ operators"]

    subgraph "Code Entity Space"
        MakeTarget
        BuildVendor
        VendorScript
        VendoredOps
    end
```
*Figure 2: Data flow of the vendored dependency build targets.*

Sources: [Makefile:1-32](), [build.sh:1-27]()

---

## Code Quality and Developer Workflow
DeepInfer provides standard utilities for formatting code and linting project files via the `Makefile` [Makefile:30-32]().

- **Python Formatting and Linting**: Invoked via `make format`, running `ruff check --fix && ruff format` [Makefile:30-31]().
- **C++ Formatting**: Invoked via `bash scripts/format_csrc.sh` to format C++ extensions under `csrc/` [Makefile:32]().

Sources: [Makefile:30-32]()

---

## Examples and Validation Scripts
Offline inference can be executed directly once the framework and model weights are available. By default, DeepSeek models (such as `deepseek-ai/DeepSeek-V4.1-Flash-1017`) are downloaded into the Hugging Face cache on the first run, or loaded from a local path specified by `DEEPINFER_HF_MODEL_DIR` [README.md:67-69]().

```bash
# Set accelerator and run offline inference
export DEEPINFER_ACCELERATOR=nvidia
python examples/offline_inference.py
```

### Key Runtime Environment Variables
- `DEEPINFER_ACCELERATOR`: Selects between `nvidia` and `ascend` [build.sh:5]().
- `DEEPINFER_HF_MODEL_DIR`: Path to local model checkpoint directory [README.md:68]().
- `DEEPINFER_ENABLE_MTP_VARLEN`: Controls multi-token prediction (MTP) variable length verification [README.md:24]().
- `DEEPINFER_USE_NEXTN_DECODE`: Sets maximum draft length for verification (default: 5) [README.md:24]().
- `DEEPINFER_BATCH_INVARIANT`: Enforces batch-invariant inference results across varying batch compositions (NVIDIA only) [README.md:27]().

Sources: [README.md:20-31](), [README.md:65-76](), [build.sh:1-12]()

---

# Page: Configuration and Environment Variables

# Configuration and Environment Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/attrdict.py](deepinfer/attrdict.py)
- [deepinfer/config.py](deepinfer/config.py)
- [deepinfer/engine/arg_utils.py](deepinfer/engine/arg_utils.py)
- [deepinfer/environ.py](deepinfer/environ.py)
- [deepinfer/model_config_loader.py](deepinfer/model_config_loader.py)

</details>



### Purpose and Scope

This page details DeepInfer's configuration and environment variable architecture. It covers the descriptor-based environment variable system (`deepinfer/environ.py`), engine-level configuration classes (`deepinfer/config.py`), argument parsing utility (`deepinfer/engine/arg_utils.py`), model configuration loaders (`deepinfer/model_config_loader.py`), attribute dictionaries (`deepinfer/attrdict.py`), and how these structures drive runtime configuration and platform selection.

Sources: `deepinfer/environ.py`, `deepinfer/config.py`, `deepinfer/engine/arg_utils.py`, `deepinfer/model_config_loader.py`, `deepinfer/attrdict.py`

---

## 1. Environment Variable Descriptors and the `envs` Registry

DeepInfer implements a non-data descriptor pattern for environment variables via the `EnvVar[T]` class in `deepinfer/environ.py`. Descriptors are resolved on first access and thread-safely cached using a `threading.Lock` [deepinfer/environ.py:38-65]().

### Descriptor Implementation and Factories

The `EnvVar` class defines factory methods to coerce environment strings into appropriate types (`int`, `float`, `bool`, `str`, `choice`, or nullable variants) [deepinfer/environ.py:68-102](). 

```python
class EnvVar[T]:
    """Non-data descriptor, resolved on first access"""
    __slots__ = ("name", "init", "lock")
    ...
```
*(See implementation details in [deepinfer/environ.py:38-65]())*

### Subsystem Groupings in `envs`

The `envs` class centralizes all configuration flags, grouping them by serving subsystem [deepinfer/environ.py:104-188]():

| Subsystem | Key Variables | Description |
| :--- | :--- | :--- |
| **Platform** | `DEEPINFER_ACCELERATOR` | Target hardware platform (`nvidia` or `ascend`) [deepinfer/environ.py:108]() |
| **Runtime** | `DEEPINFER_COMPUTE_SUM_SMALLER_PROBS`, `DEEPINFER_JIT_CACHE_DIR` | Sampler probability stats and JIT compilation cache path [deepinfer/environ.py:111-112]() |
| **Distributed** | `DEEPINFER_NCCL_NUM_SMS`, `DEEPINFER_USERBUFFER_COMM_SMS`, `DEEPINFER_GLOO_TIMEOUT` | Communication stream counts and timeouts [deepinfer/environ.py:115-117]() |
| **MoE & EP** | `DEEPINFER_EXPERT_COUNT_WINDOW_SIZE`, `DEEPINFER_MOE_LB_STAT_INTERVAL`, `DEEPINFER_FORCE_LOAD_BALANCE` | Expert parallel load balancing parameters [deepinfer/environ.py:121-127]() |
| **Attention** | `DEEPINFER_PREFILL_MAX_SUM_SEQLEN_K`, `DEEPINFER_INDEX_ATTN_MEMORY_LIMIT` | Prefill sequence length limits and indexing memory bounds [deepinfer/environ.py:131-133]() |
| **MTP** | `DEEPINFER_USE_NEXTN_DECODE`, `DEEPINFER_ENABLE_MTP_VARLEN`, `DEEPINFER_DFLASH_CONFIDENCE_HEAD_TEMPERATURE` | Multi-token prediction draft length and confidence schedules [deepinfer/environ.py:136-150]() |
| **CUDA Graph** | `DEEPINFER_ENFORCE_EAGER`, `DEEPINFER_CUDAGRAPH_BATCH_SIZE_INTERVAL`, `DEEPINFER_DECODE_PERF_CACHE_DIR` | Graph capture triggers and decoding performance caching [deepinfer/environ.py:161-166]() |

Sources: `deepinfer/environ.py`

---

## 2. Configuration Classes, Model Loading, and Attribute Dictionaries

Core execution configurations are defined in `deepinfer/config.py`, alongside helper structures like `AttrDict` (`deepinfer/attrdict.py`) and `load_model_config` (`deepinfer/model_config_loader.py`).

### Key Configuration Classes and Loaders

* **`AttrDict`**: An attribute-access dictionary wrapper that recursively normalizes nested standard dictionaries into `AttrDict` instances upon writes, supporting recursive merging via `+` and shallow unions via `|` [deepinfer/attrdict.py:30-116]().
* **`load_model_config`**: Loads the V4.1 model configuration (`AttrDict`) from a HuggingFace model directory (`config.json`), ensuring the presence of required structures like `vl_aligner` [deepinfer/model_config_loader.py:8-23]().
* **`ModelConfig`**: Manages model paths, tokenizers, loading formats (`auto`, `dummy`), and computes `runtime_max_model_len` incorporating draft and scheduler overheads [deepinfer/config.py:19-79](). It implements custom `__getstate__` and `__setstate__` methods to serialize runtime scalars while reloading `model_cfg` across worker process boundaries [deepinfer/config.py:96-114]().
* **`CacheConfig`**: Holds `block_size`, `gpu_memory_utilization`, and `lookahead_tokens`, tracking physical allocation metrics after profiling [deepinfer/config.py:125-144]().
* **`ParallelConfig`**: Calculates Data Parallel (DP), Context Parallel (CP), Expert Parallel (EP), and Engram Parallel sizes alongside rank identifiers [deepinfer/config.py:150-174]().

Sources: `deepinfer/config.py`, `deepinfer/attrdict.py`, `deepinfer/model_config_loader.py`

---

## 3. Engine Arguments and Initialization

The `EngineArgs` dataclass in `deepinfer/engine/arg_utils.py` bridges user-facing entrypoints with internal engine configurations [deepinfer/engine/arg_utils.py:17-47]().

### Argument Processing Data Flow

Title: Configuration Initialization Flow
```mermaid
graph TD
    EngineArgsPostInit["EngineArgs.__post_init__"] -->|"Sets default envs"| Rearm["environ.rearm"]
    Rearm --> CreateConfigs["EngineArgs.create_engine_configs"]
    CreateConfigs --> LoadModelCfg["load_model_config"]
    CreateConfigs --> ModelMetadata["ModelMetadata"]
    ModelMetadata --> ModelConfig["ModelConfig"]
    ModelMetadata --> CacheConfig["CacheConfig"]
    ModelMetadata --> ParallelConfig["ParallelConfig"]
    ModelMetadata --> SchedulerConfig["SchedulerConfig"]

    subgraph "Code Entities"
        EngineArgsPostInit
        CreateConfigs
        ModelConfig
        CacheConfig
        ParallelConfig
        SchedulerConfig
    end
```

Sources: `deepinfer/engine/arg_utils.py`, `deepinfer/model_config_loader.py`, `deepinfer/config.py`

---

## 4. Platform Selection and Hardware Abstraction

Platform selection is controlled by `deepinfer/platform.py`, which exposes an abstraction layer over underlying hardware accelerators.

### Platform Classes

* **`PlatformGPU`**: Configures Tilelang backend as `cuda`, distributed backend as `nccl`, and provides host memory pinning via `cudaHostRegister`.
* **`PlatformNPU`**: Configures Tilelang backend as `asc`, distributed backend as `hccl`, sets environment variables like `PYTORCH_NPU_ALLOC_CONF=expandable_segments:True`, disables task queues, and resolves host register logic through `libascendcl.so`.

Sources: `deepinfer/platform.py`

---

## 5. Worker Runtime Configuration and Kernel Environment

Worker processes execute environment bootstrapping via `deepinfer/worker/runtime_config.py`.

### Key Functions

* **`expose_all_gpus_to_cuda_driver`**: Temporarily adjusts `CUDA_VISIBLE_DEVICES` to invoke `cuInit` for driver-level visibility when GPU storage is forced.
* **`configure_worker_environment`**: Sets process-wide environment variables such as `EP_AVOID_RECORD_STREAM`, disables NCCL peer access (`NCCL_PXN_DISABLE`), and routes JIT compilation caches (`TILELANG_CACHE_DIR`, `DG_JIT_CACHE_DIR`, `EP_JIT_CACHE_DIR`).
* **`configure_worker_kernels`**: Enables Program Dependent Launch (PDL) and deterministic execution flags for `deep_gemm` and `tile_kernels` under batch-invariant or NPU modes.

### Platform and Worker Bootstrap Flow

Title: Platform Dispatch and Worker Configuration
```mermaid
graph TD
    EnvVarAcc["DEEPINFER_ACCELERATOR"] -->|Evaluates| PlatformObj["PLATFORM"]
    PlatformObj -->|is_gpu| PlatformGPU["PlatformGPU"]
    PlatformObj -->|is_npu| PlatformNPU["PlatformNPU"]
    PlatformGPU --> ConfigWorkerEnv["configure_worker_environment"]
    PlatformNPU --> ConfigWorkerEnv
    ConfigWorkerEnv --> ConfigWorkerKernels["configure_worker_kernels"]

    subgraph "Code Entities"
        PlatformGPU
        PlatformNPU
        ConfigWorkerEnv
        ConfigWorkerKernels
    end
```

Sources: `deepinfer/worker/runtime_config.py`, `deepinfer/platform.py`, `deepinfer/environ.py`

---

# Page: Engine and Request Lifecycle

# Engine and Request Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/engine/scheduler.hpp](csrc/engine/scheduler.hpp)
- [deepinfer/engine/__init__.py](deepinfer/engine/__init__.py)
- [deepinfer/engine/llm_engine.py](deepinfer/engine/llm_engine.py)

</details>



This page provides an architectural overview of the DeepInfer serving engine, covering the end-to-end lifecycle of a request from user entrypoints to iteration-level scheduling, paged KV block management, model execution, and output sampling. 

As a PARENT page, this document outlines high-level abstractions and control flows. For deep technical details, implementation specifics, and code-level walkthroughs, please refer to the child pages listed below:
- [LLMEngine and Entrypoints](#2.1)
- [C++ Engine Core: Scheduler, Sequence, Block Manager](#2.2)
- [Input Metadata Preparation](#2.3)
- [Sampling and Output Processing](#2.4)
- [Structured Output (Grammar-Constrained Decoding)](#2.5)

---

## Overview of Request Execution and Lifecycle

Requests originate from user-facing entrypoints (such as the offline batched inference wrapper `LLM`), are admitted and managed by `LLMEngine` [deepinfer/engine/llm_engine.py:130-170](), scheduled via the C++ `Scheduler` [csrc/engine/scheduler.hpp:79-133](), mapped to GPU memory via paged block managers, executed iteratively through workers and CUDA graph runners, and finally sampled into token outputs.

Title: Request Lifecycle and Engine Architecture Flow

```mermaid
graph TD
    UserPrompt["User Prompt"] -->|"_add_request()"| LLMClass["LLM (deepinfer/entrypoints/llm.py)"]
    LLMClass -->|"add_request()"| Engine["LLMEngine (deepinfer/engine/llm_engine.py)"]
    Engine -->|"step()"| CppScheduler["Scheduler (csrc/engine/scheduler.hpp)"]
    CppScheduler -->|"schedule()"| BlockMgr["BlockManager (csrc/engine/block_manager.hpp)"]
    BlockMgr -->|"allocation & tables"| Worker["Worker (deepinfer/worker/worker.py)"]
    Worker -->|"forward()"| ModelRunner["ModelRunner (deepinfer/worker/model_runner.py)"]
    ModelRunner -->|"replay()"| GraphRunner["CudaGraphRunner (deepinfer/worker/cuda_graph_runner.py)"]
    GraphRunner -->|"outputs"| Sampler["Sampler Layer"]
    Sampler -->|"RequestOutput"| UserPrompt
```
Sources: `deepinfer/entrypoints/llm.py:23-142` [deepinfer/entrypoints/llm.py:23-142](), `deepinfer/engine/llm_engine.py:130-170` [deepinfer/engine/llm_engine.py:130-170](), `csrc/engine/scheduler.hpp:79-133` [csrc/engine/scheduler.hpp:79-133](), `deepinfer/worker/cuda_graph_runner.py:69-155` [deepinfer/worker/cuda_graph_runner.py:69-155]()

---

## 2.1 LLMEngine and Entrypoints

The high-level control plane centers around `LLM` [deepinfer/entrypoints/llm.py:23-142]() for offline inference and `LLMEngine` [deepinfer/engine/llm_engine.py:130-170]() for core orchestration. `LLMEngine` manages the iteration loop (`step()`), coordinates multi-process worker synchronization, handles deferred resource reclamation via `DeferredRelease` [deepinfer/engine/llm_engine.py:67-121](), and records telemetry via stats loggers and profile servers.

For comprehensive details on offline entrypoints, request injection, state aborts, `DeferredRelease`, and profiling infrastructure, see [LLMEngine and Entrypoints](#2.1).

Sources: `deepinfer/entrypoints/llm.py:23-142` [deepinfer/entrypoints/llm.py:23-142](), `deepinfer/engine/llm_engine.py:67-170` [deepinfer/engine/llm_engine.py:67-170]()

---

## 2.2 C++ Engine Core: Scheduler, Sequence, Block Manager

Core scheduling and memory tracking are implemented in C++ under `csrc/engine/` for maximal throughput and minimal overhead. The `Scheduler` [csrc/engine/scheduler.hpp:79-133]() manages waiting, running, and pre-empted request queues, enforcing token budgets (`max_num_batched_tokens`), sequence limits (`max_num_seqs`), and chunked prefill policies. Associated `Sequence` objects track token histories, sampling parameters, and block tables, while `BlockManager` handles physical KV cache allocation.

Title: Engine Scheduling and State Transition Flow

```mermaid
graph TD
    EngineStep["LLMEngine.step()"] -->|"pybind call"| CppSched["Scheduler::schedule() (csrc/engine/scheduler.hpp)"]
    CppSched -->|"inspects"| WaitQ["waiting deque"]
    CppSched -->|"inspects"| RunQ["running deque"]
    WaitQ -->|"checks tokens/blocks"| BlockM["BlockManager (csrc/engine/block_manager.hpp)"]
    RunQ -->|"triggers preemption if OOM"| Preempt["preempt_sequence()"]
    CppSched -->|"returns"| OutStruct["SchedulerOutputs (csrc/engine/scheduler.hpp)"]
```
Sources: `csrc/engine/scheduler.hpp:35-133` [csrc/engine/scheduler.hpp:35-133](), `deepinfer/engine/llm_engine.py:130-170` [deepinfer/engine/llm_engine.py:130-170]()

For details on sequence states, block tables, flops estimators, and pybind stubs, see [C++ Engine Core: Scheduler, Sequence, Block Manager](#2.2).

Sources: `csrc/engine/scheduler.hpp:1-133` [csrc/engine/scheduler.hpp:1-133]()

---

## 2.3 Input Metadata Preparation

Once sequences are scheduled for a given iteration, their token IDs, block tables, slot mappings, and positional encodings must be packed into structured inputs for the GPU model runner. The input metadata preparation phase constructs tensor inputs (supporting base, v4, and ZOS execution modes), builds block load plans, handles YoCo metadata, and manages variable-length multi-token prediction (`mtp_varlen`) structures.

For details on tensor preparation, block load plans, and input metadata structures, see [Input Metadata Preparation](#2.3).

Sources: `deepinfer/worker/cuda_graph_runner.py:82-96` [deepinfer/worker/cuda_graph_runner.py:82-96]()

---

## 2.4 Sampling and Output Processing

After the model forward pass executes logits are produced for each active sequence, generation requires sampling token IDs from the vocabulary distribution. The sampling subsystem handles input tensor formatting, temperature/top-k/top-p filtering, token blacklists, KL divergence verification, and output post-processing.

For details on the sampler layer, sampling inputs, `prepare_sample.cpp`, and correctness testing, see [Sampling and Output Processing](#2.4).

Sources: `deepinfer/worker/dflash_cuda_graph_runner.py:31-76` [deepinfer/worker/dflash_cuda_graph_runner.py:31-76]()

---

## 2.5 Structured Output (Grammar-Constrained Decoding)

To restrict model generations to specific syntaxes or schemas (e.g., JSON, regular expressions), DeepInfer integrates grammar-constrained decoding capabilities. This includes finite-state automata matchers, bitmask generators, xgrammar integration, and specialized TileLang kernels for structured output masking.

For details on structure output matchers, xgrammar, and TileLang kernels, see [Structured Output (Grammar-Constrained Decoding)](#2.5).

Sources: `deepinfer/engine/llm_engine.py:58-61` [deepinfer/engine/llm_engine.py:58-61]()

---

# Page: LLMEngine and Entrypoints

# LLMEngine and Entrypoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/engine/engine_type.py](deepinfer/engine/engine_type.py)
- [deepinfer/engine/llm_engine.py](deepinfer/engine/llm_engine.py)
- [deepinfer/engine/profile_server.py](deepinfer/engine/profile_server.py)
- [deepinfer/engine/stats_logger.py](deepinfer/engine/stats_logger.py)
- [deepinfer/entrypoints/llm.py](deepinfer/entrypoints/llm.py)

</details>



This page documents the top-level offline entrypoints and execution engine of DeepInfer, covering how prompts are ingested through the offline `LLM` wrapper, managed and scheduled by `LLMEngine`, optimized via asynchronous resource reclamation through `DeferredRelease`, tracked via `StatsLogger`, and dynamically profiled via `ProfileManager`.

---

## 1. Offline Entrypoint (`LLM`) and Request Admission

The offline batch inference interface is provided by the `LLM` class located in `deepinfer/entrypoints/llm.py` [deepinfer/entrypoints/llm.py:23-52](). It acts as a user-facing wrapper around the underlying `LLMEngine` [deepinfer/entrypoints/llm.py:84](), handling prompt tokenization, sampling parameter validation, request registration, and the offline generation loop.

When a user invokes `LLM.generate()`, prompts or pre-tokenized inputs are processed iteratively:
1. Prompts are converted into token IDs using the underlying HuggingFace or model-specific tokenizer [deepinfer/entrypoints/llm.py:153-156]().
2. Unique request IDs are assigned using a thread-safe counter [deepinfer/entrypoints/llm.py:85]().
3. Requests are submitted to the core engine via `LLMEngine.add_request()`.
4. The generation loop polls `LLMEngine.step()` until all registered sequences are completed.

### Request Admission Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    UserCode["User Code (LLM.generate)"] -->|Prompt / Token IDs| LLMGen["LLM.generate() [deepinfer/entrypoints/llm.py:90-142]"]
    LLMGen -->|Tokenize & Wrap| LLMAdd["LLM._add_request() [deepinfer/entrypoints/llm.py:144-156]"]
    LLMAdd -->|Engine API| EngineAdd["LLMEngine.add_request()"]
    EngineAdd -->|C++ Binding| CXXSched["Scheduler.add_request()"]
```
Sources: `deepinfer/entrypoints/llm.py:90-156()`, `deepinfer/engine/llm_engine.py:130-169()`

---

## 2. Core Engine Orchestration (`LLMEngine`)

`LLMEngine` is the central orchestrator responsible for managing request queues, coordinating execution worker processes via `_spawn_worker` [deepinfer/engine/llm_engine.py:122-128](), interacting with the block manager, and executing inference iterations [deepinfer/engine/llm_engine.py:130-169](). It accepts an `EngineType` parameter (`NORMAL`, `PROMPT`, `COMPLETION`) defining its scheduling semantics [deepinfer/engine/engine_type.py:4-17]().

### Key Methods and Responsibilities

* **`__init__`**: Initializes model configurations (`ModelConfig`), cache configurations (`CacheConfig`), parallel execution states (`ParallelConfig`), scheduler configs (`SchedulerConfig`), and spawns driver/worker processes [deepinfer/engine/llm_engine.py:155-169]() via `_spawn_worker` [deepinfer/engine/llm_engine.py:122-128]().
* **`add_request()`**: Admits new inference queries into the engine, allocating sequence objects and forwarding them to the C++ scheduler instance.
* **`step()`**: Executes a single inference iteration (prefill or decode), orchestrating input preparation, forward pass execution on workers, sampling, and statistics logging.
* **`abort()`**: Terminates specified request IDs mid-execution, freeing allocated KV cache blocks and releasing sequence states.

Sources: `deepinfer/engine/llm_engine.py:67-169()`, `deepinfer/engine/engine_type.py:4-18()`

---

## 3. Resource Lifecycle & Overlap (`DeferredRelease`)

To hide the latency of memory reclamation and pool state cleanups, DeepInfer implements a delayed resource release mechanism via the `DeferredRelease` class [deepinfer/engine/llm_engine.py:67-121](). 

Resources produced during a serving step (such as `SequenceMetadata` references, `RequestOutput` pools, and unpinned block allocations) are collected immediately after model execution but held for one iteration. They are released during the next iteration's `pre_sampler_sync` phase, overlapping memory freeing operations with ongoing GPU computations [deepinfer/engine/llm_engine.py:67-71]().

### `DeferredRelease` Lifecycle (Natural Language to Code Entity Space)

```mermaid
graph TD
    Step["LLMEngine.step() Execution"] -->|Collect Outputs| Collect["DeferredRelease.collect_*() [deepinfer/engine/llm_engine.py:89-98]"]
    Collect -->|GPU Compute Continues| Overlap["GPU Forward / Sampler Computation"]
    Overlap -->|Next Step pre_sampler_sync| Release["DeferredRelease.release() [deepinfer/engine/llm_engine.py:100-120]"]
    Release -->|Free Pools & Unpin Blocks| Pool["SequenceMetadataPool & BlockManager [deepinfer/engine/llm_engine.py:102-116]"]
```
Sources: `deepinfer/engine/llm_engine.py:67-121()`

---

## 4. Statistics Collection and Logging (`StatsLogger`)

Engine runtime metrics (such as throughput, TTFT, generation token rates, MoE load balancing ratios, and Model Floating-point Utilization / MFU) are managed by `StatsLogger`, `StepStats`, and sliding windows [deepinfer/engine/stats_logger.py:33-189]().

* **`StepStats`**: Captures per-step execution metrics including batched token counts, attention TFLOPS, sequence length extremes, and confidence errors [deepinfer/engine/stats_logger.py:33-51]().
* **`Window`**: Maintains sliding historical windows of step-level metrics [deepinfer/engine/stats_logger.py:92-115]() to compute rolling throughputs and averages.
* **`_log_worker`**: A dedicated background thread that consumes formatted logging messages from a thread-safe queue (`queue.SimpleQueue`), preventing logging I/O blocks on the main engine thread [deepinfer/engine/stats_logger.py:116-127]().

Sources: `deepinfer/engine/stats_logger.py:3-189()`

---

## 5. Runtime Profiling Server (`ProfileManager`)

`ProfileManager` provides an asynchronous HTTP profiling API built on FastAPI and Uvicorn, allowing users to trigger runtime `torch.profiler` traces dynamically without restarting engine processes [deepinfer/engine/profile_server.py:1-160]().

* **Endpoint**: Exposes a `POST /profile` route listening on port `DEEPINFER_PROFILE_HTTP_PORT_BASE + driver_gpu_id` [deepinfer/engine/profile_server.py:37-117]().
* **Thread Safety**: Operates inside a background daemon thread running an asyncio event loop, communicating with the main engine thread using synchronization primitives and `Future` objects [deepinfer/engine/profile_server.py:12-133]().
* **Exporting**: Dumps Chrome trace JSON files directly to disk via a bounded thread pool (`_io_pool`) to prevent disk I/O stalls from blocking the inference loop [deepinfer/engine/profile_server.py:72-84, 131-133]().

Sources: `deepinfer/engine/profile_server.py:1-160()`

---

# Page: C++ Engine Core: Scheduler, Sequence, Block Manager

# C++ Engine Core: Scheduler, Sequence, Block Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/engine/block_manager.hpp](csrc/engine/block_manager.hpp)
- [csrc/engine/flops_estimator.hpp](csrc/engine/flops_estimator.hpp)
- [csrc/engine/pybind_scheduler.cpp](csrc/engine/pybind_scheduler.cpp)
- [csrc/engine/pybind_sequence.cpp](csrc/engine/pybind_sequence.cpp)
- [csrc/engine/scheduler.hpp](csrc/engine/scheduler.hpp)
- [csrc/engine/sequence.hpp](csrc/engine/sequence.hpp)
- [csrc/engine/utils.hpp](csrc/engine/utils.hpp)
- [csrc/utils/lockable.hpp](csrc/utils/lockable.hpp)
- [csrc/utils/object_pool.hpp](csrc/utils/object_pool.hpp)
- [deepinfer/_C/engine.pyi](deepinfer/_C/engine.pyi)

</details>



This page details the implementation of the DeepInfer C++ engine core located in `csrc/engine/`. It covers the request sequence tracking (`csrc/engine/sequence.hpp`), the paged KV cache block management (`csrc/engine/block_manager.hpp`), the scheduling loop and batch construction (`csrc/engine/scheduler.hpp`), floating-point operations estimation (`csrc/engine/flops_estimator.hpp`), output serialization and pooling, and the corresponding Python bindings (`csrc/engine/pybind_scheduler.cpp`, `csrc/engine/pybind_sequence.cpp`, `deepinfer/_C/engine.pyi`).

---

## 1. Sequence Representation and Data Layout

A sequence represents an active text generation task. It encapsulates input token IDs, compressed token representations (used by the Engram memory subsystem), scheduling status, multi-modal data, generation parameters, and the active block table mapping virtual KV blocks to physical GPU/NPU memory blocks.

The primary data structures for sequences are defined in `csrc/engine/sequence.hpp` and exposed to Python via `csrc/engine/pybind_sequence.cpp`. A sequence transitions through various states defined by `SequenceStatus` [csrc/engine/pybind_sequence.cpp:75-85] including `WAITING`, `RUNNING`, `SWAPPED`, and multiple completion states (`FINISHED_STOPPED`, `FINISHED_LENGTH_CAPPED`, `FINISHED_ABORTED`, `FINISHED_PREEMPTED`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Request Lifecycle"
    A["Request_Submission"] --> B["Waiting_Queue"]
    B --> C["Block_Allocation_And_Scheduling"]
    C --> D["Running_Execution_Step"]
    D --> E{"Finished?"}
    E -->|No| D
    E -->|Yes| F["Request_Output_Pool_And_Cleanup"]
    end

    subgraph "CodeEntitySpace: C++ Engine Structures"
    A_CODE["SequenceInit / add_sequence()"] --> B_CODE["Scheduler::waiting (deque)"]
    B_CODE --> C_CODE["BlockManagerMutexAcquire::allocate_seq()"]
    C_CODE --> D_CODE["Scheduler::running (deque)"]
    D_CODE --> E_CODE["Sequence::is_finished()"]
    E_CODE --> F_CODE["build_request_outputs() / RequestOutputPool"]
    end

    A --- A_CODE
    B --- B_CODE
    C --- C_CODE
    D --- D_CODE
    E --- E_CODE
    F --- F_CODE
```
*Figure 1: Bridge from Natural Language request states to C++ code structures (`Sequence`, `BlockManager`, `Scheduler`).*

Sources: `csrc/engine/sequence.hpp`, `csrc/engine/pybind_sequence.cpp`

---

## 2. Paged KV Cache Management and Block Allocation

Memory management for KV caches is implemented in `csrc/engine/block_manager.hpp`. It provides a doubly-linked list free-block allocator (`Blocks`) and a thread-safe mutex-locked `BlockManager` wrapper.

### Block Allocation Mechanics
* **`Blocks`**: Manages physical block indices from `1` to `_n - 1` (index `0` is reserved as a null/padding block) [csrc/engine/block_manager.hpp:27-35]. It maintains `_head`, `_tail`, and `_size` counters for free blocks.
* **`BlockManager`**: Inherits from `deepinfer::Lockable` [csrc/utils/lockable.hpp:13-36] to provide thread safety across execution threads.
* **`BlockManagerMutexAcquire`**: RAII helper struct that locks both the KV block manager and an optional state manager simultaneously to prevent deadlocks during sequence allocation [csrc/engine/block_manager.hpp:189-204].

```cpp
// Example allocation check pattern in BlockManager
AllocStatus can_allocate_nolock(int to_allocate_blocks);
std::vector<int> allocate_nolock(int to_allocate_blocks);
```
[csrc/engine/block_manager.hpp:128-144]

Sources: `csrc/engine/block_manager.hpp`, `csrc/utils/lockable.hpp`

---

## 3. Core Request Scheduling and `SchedulerOutputs`

The `Scheduler` class (`csrc/engine/scheduler.hpp`) controls request admission, chunked prefill scheduling, preemption handling, and token batching.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Batch Scheduling"
    S1["Incoming_Prompts_And_Prefill"] --> S2["Chunked_Prefill_Allocation"]
    S2 --> S3["Decode_Batching_And_Lookahead"]
    S3 --> S4["SchedulerOutputs_Generation"]
    end

    subgraph "CodeEntitySpace: Scheduler Methods"
    S1_CODE["Scheduler::add_sequence()"] --> S2_CODE["Scheduler::schedule_prefill()"]
    S2_CODE --> S3_CODE["Scheduler::schedule_decode()"]
    S3_CODE --> S4_CODE["SchedulerOutputs struct"]
    end

    S1 --- S1_CODE
    S2 --- S2_CODE
    S3 --- S3_CODE
    S4 --- S4_CODE
```
*Figure 2: Mapping of scheduling phases to `Scheduler` functions.*

### Key Scheduler Outputs
The scheduler returns a `SchedulerOutputs` structure containing:
* `scheduled_seqs`: Vector of sequences scheduled for the current forward pass [csrc/engine/scheduler.hpp:57].
* `prompt_run`: Boolean indicating whether the batch contains prefill tokens [csrc/engine/scheduler.hpp:58].
* `num_batched_tokens`: Total number of active tokens in the batch [csrc/engine/scheduler.hpp:59].
* `finished_seqs` / `ignored_seqs`: Sequences that completed or were aborted [csrc/engine/scheduler.hpp:60-61].
* `attn_tflops` / `total_tflops`: Estimated computational workload for MFU tracking [csrc/engine/scheduler.hpp:69-70].

Sources: `csrc/engine/scheduler.hpp`

---

## 4. MFU and FLOPs Estimation

The `FlopsEstimator` class (`csrc/engine/flops_estimator.hpp`) calculates pre-execution FLOP counts for attention, MLPs, routing, and router/embedding projections to compute model FLOPS utilization (MFU).

### GEMM Coefficients and Counting
* **`flops_coef`**: Defines multiplier coefficients for precision modes (`FP4 = 1`, `FP8 = 2`, `BF16 = 4`, `TF32 = 8`) [csrc/engine/flops_estimator.hpp:14-20].
* **`calc_flops()`**: Accepts query length $q$, key length $k$, prefill flag, full sequence length, and sparse window attention starting positions to return `(attention_flops, total_flops)` [csrc/engine/flops_estimator.hpp:39-45].

Sources: `csrc/engine/flops_estimator.hpp`

---

## 5. Output Generation and Pooling

Output handling is implemented to serialize raw tensor predictions into high-level request outputs and provide a memory pool to reduce allocation overhead.

* **`RequestOutput`**: Holds generated token IDs, log probabilities, top-$k$ logprobs, beam scores, and speculative decoding metrics.
* **`RequestOutputPool`**: A pre-allocated memory pool maintaining `RequestOutput` instances.
* **`build_request_outputs()`**: Converts raw model tensor outputs and scheduler states into Python-accessible `RequestOutput` batches while releasing the Global Interpreter Lock (GIL).

Sources: `csrc/engine/pybind_scheduler.cpp`

---

## 6. Python Bindings and `_C` Extension Stubs

The C++ engine classes and functions are exposed to Python through pybind11 modules under `csrc/engine/`.

* **`csrc/engine/pybind_scheduler.cpp`**: Initializes scheduler, block manager, and flops estimator bindings [csrc/engine/pybind_scheduler.cpp:10-74].
* **`csrc/engine/pybind_sequence.cpp`**: Exposes `Sequence`, `SequenceData`, `SequenceStatus`, `encode_compressed`, and ZOS input preparations [csrc/engine/pybind_sequence.cpp:50-117].
* **`deepinfer/_C/engine.pyi`**: Type stub file providing Python type hints for classes such as `BlockManager`, `FlopsEstimator`, `Scheduler`, `SchedulerOutputs`, and `Sequence` [deepinfer/_C/engine.pyi:9-35].

Sources: `csrc/engine/pybind_scheduler.cpp`, `csrc/engine/pybind_sequence.cpp`, `deepinfer/_C/engine.pyi`

---

# Page: Input Metadata Preparation

# Input Metadata Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/engine/input_metadata/block_load_plan.cpp](csrc/engine/input_metadata/block_load_plan.cpp)
- [csrc/engine/input_metadata/block_load_plan.hpp](csrc/engine/input_metadata/block_load_plan.hpp)
- [csrc/engine/input_metadata/prepare_tensor_input.hpp](csrc/engine/input_metadata/prepare_tensor_input.hpp)
- [csrc/engine/input_metadata/prepare_tensor_input_base.cpp](csrc/engine/input_metadata/prepare_tensor_input_base.cpp)
- [csrc/engine/input_metadata/prepare_tensor_input_v4.cpp](csrc/engine/input_metadata/prepare_tensor_input_v4.cpp)
- [csrc/engine/mtp_varlen.hpp](csrc/engine/mtp_varlen.hpp)
- [csrc/engine/zos.cpp](csrc/engine/zos.cpp)
- [csrc/engine/zos.hpp](csrc/engine/zos.hpp)
- [deepinfer/model_executor/input_metadata/input_metadata.py](deepinfer/model_executor/input_metadata/input_metadata.py)
- [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py](deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py)
- [deepinfer/model_executor/input_metadata/yoco.py](deepinfer/model_executor/input_metadata/yoco.py)

</details>



## Purpose and Scope

Input Metadata Preparation bridges the scheduling decisions made by the C++ engine core and the tensor execution runtime. It transforms high-level sequence states (`SequenceMetadata`, `PrepareArgs`) into structured, contiguous, or paged GPU/pinned CPU tensors (`InputMetadata`, `DecodeInputsZOS`) required by model executors, custom TileLang kernels, and attention backends. This pipeline handles standard sequence layouts, DeepSeek-V4 compressed/sparse attention configurations, YoCo (You Only Cache Once) prefill truncation, Context Parallelism (CP) mirror reordering, and Zero-Overhead Serving (ZOS) buffers.

---

## 1. Base and V4 Tensor Preparation (`prepare_tensor_input`)

The core input preparation layer is implemented in C++ (`prepare_tensor_input_base.cpp` and `prepare_tensor_input_v4.cpp`) and exposes bindings to Python. It populates common request-level attributes such as `input_ids`, `positions`, `gate_force_random`, and `ngram_token_ids` for the Engram module [csrc/engine/input_metadata/prepare_tensor_input_base.cpp:65-140]().

For DeepSeek-V4 models, `update_common_v4` computes compressed token positions (`positions_c`), storage slot mappings for compressed attention (`slot_mapping_store_ca`), sliding window attention store slot mappings (`slot_mapping_store_swa`), and state block indices (`state_block_idx`) [csrc/engine/input_metadata/prepare_tensor_input_v4.cpp:26-127](). Depending on whether the batch is in prompt (prefill) or decode mode, tensor shapes and slicing logic adapt to compute sequence lengths and valid ranges dynamically [csrc/engine/input_metadata/prepare_tensor_input_v4.cpp:46-95]().

Diagram: Tensor Preparation Pipeline (Code Entity Mapping)
```mermaid
graph TD
    pa["PrepareArgs"] --> pcb["prepare_common_base"]
    pcb --> got["get_or_create_tensor"]
    got --> ids["input_ids"]
    got --> pos["positions"]
    got --> gfr["gate_force_random"]
    pcb --> v4["update_common_v4"]
    v4 --> posc["positions_c"]
    v4 --> stca["slot_mapping_store_ca"]
    v4 --> stswa["slot_mapping_store_swa"]
    v4 --> sbi["state_block_idx"]
```
Sources: [csrc/engine/input_metadata/prepare_tensor_input_base.cpp:65-140](), [csrc/engine/input_metadata/prepare_tensor_input_v4.cpp:26-127]()

Sources: [csrc/engine/input_metadata/prepare_tensor_input_base.cpp:65-140](), [csrc/engine/input_metadata/prepare_tensor_input_v4.cpp:26-127]()

---

## 2. Block Load Plans and Paged Memory

To load and rearrange paged KV cache blocks efficiently across non-contiguous physical storage locations, DeepInfer uses `BlockLoadPlanBuilder` [csrc/engine/input_metadata/block_load_plan.hpp:19-34](). 

The builder constructs segment lists representing physical source blocks, source offsets, lengths, and destination offsets [csrc/engine/input_metadata/block_load_plan.cpp:9-12](). It supports:
- `append_zero_fill`: Pads with sentinel or zero blocks when prompt tokens exceed valid cached lengths [csrc/engine/input_metadata/block_load_plan.cpp:14-21]().
- `append_paged_range`: Maps continuous logical token spans to underlying `block_table` entries [csrc/engine/input_metadata/block_load_plan.cpp:23-35]().
- `append_ring_range`: Manages circular buffering for sliding window attention [csrc/engine/input_metadata/block_load_plan.cpp:37-46]().

`make_paged_block_load_plan` translates sequence metadata and compression ratios into a finalized `BlockLoadPlan` tensor of shape `[N, 4]` (`[src_block_id, src_begin, src_end, dst_offset]`) [csrc/engine/input_metadata/prepare_tensor_input_base.cpp:51-63](), [csrc/engine/input_metadata/block_load_plan.hpp:14-17]().

Sources: [csrc/engine/input_metadata/prepare_tensor_input_base.cpp:51-63](), [csrc/engine/input_metadata/block_load_plan.cpp:9-60](), [csrc/engine/input_metadata/block_load_plan.hpp:14-34]()

---

## 3. YoCo Metadata and Prefill Truncation

YoCo (You Only Cache Once) prefill truncation optimizes memory and compute by truncating self-attention history for consumer layers. This is managed by `YocoMetadataMixin` in Python and `yoco_swa_visibility` in C++ [deepinfer/model_executor/input_metadata/yoco.py:31-65](), [csrc/engine/input_metadata/prepare_tensor_input_v4.cpp:131-152]().

YoCo supports two execution modes:
1. **Compaction Mode**: Extracts active query indices (`yoco_consumer_query_indices`), packs sequence lengths (`yoco_consumer_cu_seqlens_q`), and maps SWA visibility pivots into compact tensor layouts (`yoco_consumer_swa_index_pivots`) [deepinfer/model_executor/input_metadata/yoco.py:38-47]().
2. **Mask Mode**: Retains full sequence layouts while applying attention mask pivots (`yoco_mask_swa_index_pivots`) to zero out out-of-rectangle token interactions [deepinfer/model_executor/input_metadata/yoco.py:35-37]().

Sources: [deepinfer/model_executor/input_metadata/yoco.py:31-118]()

---

## 4. Python Input Metadata Abstraction (`input_metadata.py`)

`InputMetadata` provides the base dataclass shared across all execution paths [deepinfer/model_executor/input_metadata/input_metadata.py:26-28](). It holds global attributes (`is_prompt`, `input_ids`, `positions`, `ngram_token_ids`, `valid_token_mask`, `gate_force_random`) [deepinfer/model_executor/input_metadata/input_metadata.py:30-51]() and supports recursive copying (`recursive_copy_`) for CUDA graph buffer reuse [deepinfer/model_executor/input_metadata/input_metadata.py:100-110]().

The `broadcast()` method synchronizes input metadata across Context Parallel (CP) rank groups. CUDA tensors are broadcast in-place via NCCL using `cp_broadcast_multi_tensor`, while non-tensor configuration objects are serialized and broadcast via shared memory objects using `cp_broadcast_object` [deepinfer/model_executor/input_metadata/input_metadata.py:120-157](), [deepinfer/model_executor/parallel_utils/communication_op.py]() [assuming standard communication op import].

Sources: [deepinfer/model_executor/input_metadata/input_metadata.py:26-157]()

---

## 5. MTP Varlen and Runtime Estimation (`mtp_varlen.hpp`)

Variable-length Multi-Token Prediction (MTP) scheduling is handled by `MTPVarlen` in `mtp_varlen.hpp` [csrc/engine/mtp_varlen.hpp:133-149](). It works alongside two sliding-window runtime estimators:
- `SamplerRuntimeEstimator`: Maintains a rolling window of median execution times for the sampling stage [csrc/engine/mtp_varlen.hpp:20-42]().
- `ForwardRuntimeEstimator`: Dynamically fits a forward pass slope (`_forward_time_slope`) based on graph batch size and residual latencies using a dual-multiset median tracker (`MedianTracker`) [csrc/engine/mtp_varlen.hpp:48-131]().

`MTPVarlen::schedule` uses historical token acceptance rates (`accept_rates` and `prev_accept_rates`) to allocate optimal draft lengths (`seqlens_q`) for scheduled sequences [csrc/engine/mtp_varlen.hpp:150-179]().

Sources: [csrc/engine/mtp_varlen.hpp:20-179]()

---

## 6. Zero-Overhead Serving (ZOS) Input Preparation

Zero-Overhead Serving (ZOS) bypasses Python-side overhead by preparing decode tensors directly from C++ and pinning them into pre-allocated CUDA buffers [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py:39-78]().

`prepare_decode_inputs_zos` returns a `DecodeInputsZOS` tuple containing pinned CPU/GPU tensors for metadata, block table offsets, input IDs, and compressed windows [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py:14-77](). `get_or_create_stacked` validates and reconstructs 2D row-stride views for CUDA graph capture/replay without memory reallocation [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py:120-159]().

Diagram: ZOS Decode Input Preparation Flow (Code Entity Mapping)
```mermaid
graph TD
    pa["PrepareArgs"] --> pdiz["prepare_decode_inputs_zos"]
    pdiz --> c_cpp["prepare_decode_zos_inputs"]
    c_cpp --> diz["DecodeInputsZOS"]
    diz --> mz["metadata_zos"]
    diz --> bt["block_tables_in"]
    diz --> bto["block_tables_offsets"]
    diz --> fi["fresh_input_ids"]
    pa --> pcdb["prepare_common_decode_buffers_zos"]
    pcdb --> ccdb["CommonDecodeBuffersZOS"]
    ccdb --> gots["get_or_create_stacked"]
```
Sources: [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py:39-170](), [csrc/engine/zos.hpp:16-30]()

---

# Page: Sampling and Output Processing

# Sampling and Output Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/engine/outputs.hpp](csrc/engine/outputs.hpp)
- [csrc/engine/prepare_sample.cpp](csrc/engine/prepare_sample.cpp)
- [csrc/engine/prepare_sample.hpp](csrc/engine/prepare_sample.hpp)
- [csrc/engine/process_output.hpp](csrc/engine/process_output.hpp)
- [csrc/engine/pybind_output.cpp](csrc/engine/pybind_output.cpp)
- [deepinfer/model_executor/layers/sampler.py](deepinfer/model_executor/layers/sampler.py)
- [deepinfer/model_executor/layers/sampler_utils.py](deepinfer/model_executor/layers/sampler_utils.py)

</details>



## Purpose and Scope
This page documents the sampling and output processing subsystem of DeepInfer. This layer bridges model executor hidden states (`hidden_states`) back into discrete token outputs, logit distributions, and prompt logprobs. It covers native C++ sampling input preparation (`csrc/engine/prepare_sample.cpp`), the PyTorch `Sampler` layer (`deepinfer/model_executor/layers/sampler.py`), logit transform and prompt logprob utilities (`deepinfer/model_executor/layers/sampler_utils.py`), native output packaging (`csrc/engine/outputs.hpp`), prompt logprob accumulation (`csrc/engine/process_output.hpp`), token blacklisting constraints, and KL-divergence correctness tests.

---

## 1. Sampler Layer and Utilities

The `Sampler` module (`deepinfer/model_executor/layers/sampler.py:59`) maps hidden states back to vocabulary logits, executes logit transforms (temperature, top-$k$, top-$p$), samples new tokens, and—when Multi-Token Prediction (MTP) is enabled—verifies draft tokens against target distributions.

### Core Execution Path
1. **Hidden State Gathering:** The sampler extracts target rows from hidden states using `selected_token_indices` [deepinfer/model_executor/layers/sampler.py:141] or prompt-specific indices for prompt logprobs [deepinfer/model_executor/layers/sampler.py:133].
2. **Logit Computation:** `get_logits` performs a non-transpose FP16/BF16 GEMM (`bf16_gemm_nt`) against embedding weights (`embedding`) to project hidden states into the vocabulary dimension [deepinfer/model_executor/layers/sampler_utils.py:20-28].
3. **Sampling and Rejection:** Calls `process_sampling` [deepinfer/model_executor/layers/sampler_utils.py:113] to apply sampling hyperparameters (`temperatures`, `top_ps`, `top_ks`, `seq_seeds`) and evaluate speculative acceptance if MTP is active.

```mermaid
graph TD
    HiddenStates["HiddenStates"] --> gather["gather"]
    gather --> get_logits["get_logits"]
    get_logits --> process_sampling["process_sampling"]
    process_sampling --> SamplerOutput["SamplerOutput"]
```
*Figure 1: Sampler Execution Data Flow.*

Sources: `deepinfer/model_executor/layers/sampler.py:114-165` [deepinfer/model_executor/layers/sampler.py:114-165]*, `deepinfer/model_executor/layers/sampler_utils.py:20-28` [deepinfer/model_executor/layers/sampler_utils.py:20-28]*.

### Natural Language Space to Code Entity Space: Sampling Pipeline
The following diagram associates high-level generation inputs from text/multimodal prompts with the concrete code classes and functions responsible for orchestrating the sampling loop.

```mermaid
graph TD
    ClientPromptText["ClientPromptText"] --> TokenizerAndProcessor["TokenizerAndProcessor"]
    TokenizerAndProcessor --> LLMEngineStep["LLMEngine.step"]
    LLMEngineStep --> prepare_sampler_inputs["prepare_sampler_inputs"]
    prepare_sampler_inputs --> SamplerInputsObj["SamplerInputs"]
    SamplerInputsObj --> SamplerLayer["Sampler.forward"]
    SamplerLayer --> get_logitsOp["get_logits"]
    SamplerLayer --> SamplerUtilsProc["process_sampling"]
    SamplerUtilsProc --> SamplerOutputObj["SamplerOutput"]
```
*Figure 2: Natural Language Space to Code Entity Space (Sampling Pipeline).*

Sources: `csrc/engine/prepare_sample.cpp:40-132` [csrc/engine/prepare_sample.cpp:40-132]*, `deepinfer/model_executor/layers/sampler.py:59-123` [deepinfer/model_executor/layers/sampler.py:59-123]*, `deepinfer/model_executor/layers/sampler_utils.py:113-170` [deepinfer/model_executor/layers/sampler_utils.py:113-170]*.

---

## 2. Native Input Preparation (`prepare_sample.cpp`)

Input preparation for sampling is implemented in C++ to construct pinned-memory tensors for efficient host-to-device transfers.

### Key Data Structures
* `SamplerInputs`: Top-level structure containing selected indices, prefill configurations, decode configurations, and driver controls [csrc/engine/prepare_sample.hpp:58-63].
* `DriverSamplingInputs`: Holds kernel transform parameters (`temperatures`, `top_ps`, `top_ks`), sequence RNG seeds (`seq_seeds`), sample positions, and speculative decoding structures [csrc/engine/prepare_sample.hpp:50-56].
* `SpeculativeSamplingInputs`: Tracks MTP state including `nextn_tokens`, `mtp_info_read_rows`, `mtp_info_write_slots`, and `stop_token_ids` [csrc/engine/prepare_sample.hpp:38-43].

### Function: `prepare_sampler_inputs`
`prepare_sampler_inputs` processes a list of `SequenceMetadata` pointers, validates batch uniformity (preventing mixed prefill/decode batches), and allocates pinned host/device tensors for sampling kernels [csrc/engine/prepare_sample.cpp:40-132].

| Parameter | Type | Role |
| :--- | :--- | :--- |
| `seq_metadata_list` | `const std::vector<SequenceMetadata*>&` | Active sequences in the current batch. |
| `max_mtp_tokens` | `int` | Maximum Multi-Token Prediction slots. |
| `yoco_prefill_truncation_mode` | `YocoPrefillTruncationMode` | YoCo context window compaction mode (`OFF`, `MASK`, `COMPACT`) [csrc/engine/prepare_sample.cpp:40-54]. |
| `yoco_prefill_keep_tokens` | `int` | Number of tokens retained during YoCo prefill compaction. |

Sources: `csrc/engine/prepare_sample.cpp:1-132` [csrc/engine/prepare_sample.cpp:1-132]*, `csrc/engine/prepare_sample.hpp:1-67` [csrc/engine/prepare_sample.hpp:1-67]*.

---

## 3. Output Processing and Request Outputs (`outputs.hpp`, `process_output.hpp`)

Once tokens are sampled, results must be packaged back into Python-accessible data structures and engine sequence states using native allocators and structures.

### RequestOutput and RequestOutputPool
* `RequestOutput`: C++ struct representing individual sequence output metrics, token IDs, logprobs, top-$k$ entries, and speculation diagnostics (`draft_tok`, `accept_tok`) [csrc/engine/outputs.hpp:18-43].
* `RequestOutputPool`: Pre-allocates a fixed-capacity memory pool (`max_size = 10000`) using `aligned_alloc` to manage `RequestOutput` lifecycles without heap fragmentation overhead during high-throughput serving [csrc/engine/outputs.hpp:45-81].

### Building Request Outputs and Prompt Logprobs
* `build_request_outputs`: Constructs Python-accessible request outputs from scheduler and sampling tensor outputs, releasing the GIL during tensor pointer extractions [csrc/engine/outputs.hpp:94-104].
* `update_prompt_logprobs`: Accumulates prompt logprob chunks across sequence metadata chunks and extracts results when the final prompt chunk is processed [csrc/engine/process_output.hpp:9-39].

```mermaid
graph TD
    SchedulerOutputs["SchedulerOutputs"] --> build_request_outputs["build_request_outputs"]
    build_request_outputs --> RequestOutputPool["RequestOutputPool"]
    RequestOutputPool --> RequestOutput["RequestOutput"]
    sequence_metadata["SequenceMetadata"] --> update_prompt_logprobs["update_prompt_logprobs"]
```
*Figure 3: Output Processing and Packaging Data Flow.*

Sources: `csrc/engine/outputs.hpp:1-104` [csrc/engine/outputs.hpp:1-104]*, `csrc/engine/process_output.hpp:9-39` [csrc/engine/process_output.hpp:9-39]*.

---

## 4. Token Blacklists and Sampling Constraints

DeepInfer supports execution-time filtering and hardware-level restrictions on sampled tokens.

### Decode Token Blacklists
The environment variable `DEEPINFER_DECODE_TOKEN_BLACKLIST` allows operators to supply a comma-separated list of prohibited token IDs [deepinfer/model_executor/layers/sampler.py:107-113]. During `Sampler` initialization, these values are parsed, validated against the vocabulary range $[0, \text{vocab\_size}-1]$, and materialized as a CUDA tensor (`decode_token_blacklist`) [deepinfer/model_executor/layers/sampler.py:111-112].

### Force Top-K Optimization
When `DEEPINFER_SAMPLER_FORCE_TOPK` is set, sampling restricts calculations strictly to the top-$k$ logits [deepinfer/model_executor/layers/sampler.py:99], reducing memory bandwidth and compute requirements during large-vocabulary softmax and multinomial operations.

Sources: `deepinfer/model_executor/layers/sampler.py:96-113` [deepinfer/model_executor/layers/sampler.py:96-113]*.

---

## 5. Correctness, KL Divergence, and Determinism Tests

To verify sampling correctness and guard against regression in distributed and speculative execution paths, DeepInfer utilizes rigorous validation suites.

### KL Divergence Testing (`test_kl.py`)
`tests/models/test_kl.py` tests logprob fidelity by comparing step-by-step decode logprobs against a full prefill pass [tests/models/test_kl.py:1-8]. 

1. **First Pass:** Prompts (including multimodal image placeholder expansion) are evaluated, and text is generated with `prompt_logprobs=True` [tests/models/test_kl.py:124-151].
2. **Second Pass:** Generated tokens are folded back into the prompt, and a single-step decode pass recomputes full sequence logprobs [tests/models/test_kl.py:155-173].
3. **Verification:** The Kullback-Leibler (KL) divergence between the two logprob distributions is bounded to ensure numerical correctness across TP/EP/CP parallelism [tests/models/test_kl.py:30].

```mermaid
graph TD
    _build_vl_prompts["_build_vl_prompts"] --> FirstPassFullPrefillAndGenerate["FirstPassFullPrefillAndGenerate"]
    FirstPassFullPrefillAndGenerate --> FoldGeneratedTokensBackIntoPrompt["FoldGeneratedTokensBackIntoPrompt"]
    FoldGeneratedTokensBackIntoPrompt --> SecondPassSingleStepDecode["SecondPassSingleStepDecode"]
    SecondPassSingleStepDecode --> ComputeKLDivergenceBetweenLogprobs["ComputeKLDivergenceBetweenLogprobs"]
    ComputeKLDivergenceBetweenLogprobs --> AssertMaxKLBound["AssertMaxKLBound"]
```
*Figure 4: KL Divergence Verification Pipeline.*

Sources: `tests/models/test_kl.py:50-180` [tests/models/test_kl.py:50-180]*.

---

# Page: Structured Output (Grammar-Constrained Decoding)

# Structured Output (Grammar-Constrained Decoding)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/hugging_face/tokenizer.py](deepinfer/hugging_face/tokenizer.py)
- [deepinfer/model_executor/layers/sampler.py](deepinfer/model_executor/layers/sampler.py)

</details>



## Purpose and Scope

The structured output subsystem in DeepInfer provides grammar-constrained decoding (e.g., JSON schema adherence, regular expression matching) through integration with the `xgrammar` library and custom TileLang hardware kernels. This page details the implementation of stateful grammar matching (`XGrammarMatcher`), dynamic vocabulary mask allocation (`mask.py`), integration within the sampling layer (`sampler.py`), and high-performance cross-platform TileLang kernels (`structure_output.py`) that modify token logits in-place during generation.

---

## XGrammar Matcher and State Management

Grammar-constrained decoding state is managed by the `XGrammarMatcher` class, which wraps `xgrammar.GrammarMatcher` and handles triggers, boundary tokens, rollback limits, and EOS tracking.

The matcher tracks state transitions via `XGrammarMatcher.accept_token()` [deepinfer/structure_output/matcher.py:134-180](), supporting Knuth-Morris-Pratt (KMP) failure table precomputation for trigger token sequences (`_kmp_failure`) [deepinfer/structure_output/matcher.py:24-35]().

- **Key Class & Methods**:
  - `XGrammarMatcher`: Defined in `deepinfer/structure_output/matcher.py:58-86` [deepinfer/structure_output/matcher.py:58-86](). Maintains grammar context, trigger history, and token progress.
  - `validate_trigger_bound()`: Validates trigger token lists and boundary token constraints [deepinfer/structure_output/matcher.py:48-56]().
  - `XGrammarMatcher.accept_token()`: Consumes accepted tokens, updates rollback buffers, and invokes the underlying `InnerMatcher` [deepinfer/structure_output/matcher.py:134-180]().
  - `XGrammarMatcher.fill_vocab_mask()`: Populates the vocabulary bitmask for the current decoding step [deepinfer/structure_output/matcher.py:181-200]().

```mermaid
graph TD
    UserRequest["User Request (JSON Schema / Grammar)"] --> XMatcher["XGrammarMatcher (deepinfer/structure_output/matcher.py:58)"]
    XMatcher --> Validate["validate_trigger_bound (deepinfer/structure_output/matcher.py:48)"]
    XMatcher --> KMP["_kmp_failure (deepinfer/structure_output/matcher.py:24)"]
    XMatcher --> Inner["InnerMatcher (xgrammar.GrammarMatcher)"]
    XMatcher --> Accept["XGrammarMatcher.accept_token (deepinfer/structure_output/matcher.py:134)"]
    Accept --> FillMask["XGrammarMatcher.fill_vocab_mask (deepinfer/structure_output/matcher.py:181)"]
```
Sources: `deepinfer/structure_output/matcher.py:24-184`

---

## Vocabulary Masking and Mask Utilities

To communicate allowed tokens to the logit processor, DeepInfer allocates packed bitmask tensors where each bit represents whether a vocabulary token ID is permitted.

- **Key Functions**:
  - `allocate_vocab_mask()`: Allocates memory for vocabulary bitmasks using shapes defined by `xgrammar` [deepinfer/structure_output/mask.py:10-21](), [deepinfer/structure_output/matcher.py:36-45]().
  - `XGrammarUtils.apply_vocab_mask_by_step_inplace()`: Static utility that invokes the TileLang-backed bitmask application kernel [deepinfer/structure_output/mask.py:23-34]().
  - Sampler integration: The sampler retrieves structured-output masks via `Sampler._get_so_mask()` and applies them during request progression [deepinfer/model_executor/layers/sampler.py:135-139]().

```mermaid
graph TD
    Alloc["allocate_vocab_mask (deepinfer/structure_output/mask.py:10)"] --> MatcherAlloc["_allocate_vocab_mask (deepinfer/structure_output/matcher.py:36)"]
    MatcherAlloc --> BitmaskTensor["torch.Tensor (Bitmask Buffer)"]
    BitmaskTensor --> Utils["XGrammarUtils.apply_vocab_mask_by_step_inplace (deepinfer/structure_output/mask.py:23)"]
    Utils --> TileLangOp["apply_token_bitmask_by_step_inplace (deepinfer/model_executor/layers/tilelang_ops/structure_output.py:12)"]
    Sampler["Sampler.forward (deepinfer/model_executor/layers/sampler.py:135)"] --> GetSoMask["Sampler._get_so_mask (deepinfer/model_executor/layers/sampler.py:138)"]
```
Sources: `deepinfer/structure_output/mask.py:10-36`, `deepinfer/structure_output/matcher.py:36-45`, `deepinfer/model_executor/layers/sampler.py:135-139`

---

## TileLang Kernel Implementations (CUDA & Ascend)

The token masking operation modifies model logits in-place by setting forbidden token logits to `-inf` based on the bitmask. DeepInfer provides a unified Python dispatcher that targets both CUDA and Ascend NPU hardware via TileLang JIT compilation.

- **Python Dispatcher**:
  - `apply_token_bitmask_by_step_inplace()`: Validates vocab sizes against bitmask dimensions and executes the JIT-compiled TileLang kernel [deepinfer/model_executor/layers/tilelang_ops/structure_output.py:12-38]().
  - `apply_token_bitmask_by_step_inplace_ref()`: PyTorch reference implementation used for correctness testing [deepinfer/model_executor/layers/tilelang_ops/structure_output.py:40-62]().

- **CUDA Backend Kernel**:
  - `apply_token_bitmask_by_step_inplace_tl`: JIT kernel for CUDA targets [deepinfer/model_executor/layers/tilelang_ops/cuda/structure_output.py:18-59](). Loads fragments into shared memory (`T.alloc_fragment`, `T.alloc_shared`) and applies bitwise checks in parallel loops (`T.Parallel`).

- **Ascend NPU Backend Kernel**:
  - `apply_token_bitmask_by_step_inplace_tl`: JIT kernel for Ascend targets [deepinfer/model_executor/layers/tilelang_ops/asc/structure_output.py:17-102](). Utilizes software pipelining (`T.Pipelined`), vector SIMD operations (`T.SimdVF`), and masked comparisons (`T.simd.vcmps`) to perform high-throughput in-place logit masking.

```mermaid
graph TD
    Dispatcher["apply_token_bitmask_by_step_inplace (deepinfer/model_executor/layers/tilelang_ops/structure_output.py:12)"] --> Check["Vocab & Shape Validation"]
    Check --> CUDA["cuda/structure_output.py:apply_token_bitmask_by_step_inplace_tl"]
    Check --> Ascend["asc/structure_output.py:apply_token_bitmask_by_step_inplace_tl"]
    CUDA --> CUDASmem["T.alloc_fragment / T.alloc_shared (CUDA SMEM)"]
    Ascend --> AscendUb["T.alloc_shared / T.SimdVF (Ascend Vector Core)"]
    CUDASmem --> InPlaceLogits["Logits Modified In-Place (-inf)"]
    AscendUb --> InPlaceLogits
```
Sources: `deepinfer/model_executor/layers/tilelang_ops/structure_output.py:12-62`, `deepinfer/model_executor/layers/tilelang_ops/cuda/structure_output.py:18-59`, `deepinfer/model_executor/layers/tilelang_ops/asc/structure_output.py:17-102`

---

# Page: Worker and Execution Runtime

# Worker and Execution Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/__init__.py](deepinfer/model_executor/__init__.py)
- [deepinfer/model_executor/layer_utils.py](deepinfer/model_executor/layer_utils.py)

</details>



## Purpose and Scope
This page provides a high-level overview of the DeepInfer worker and execution runtime layer. This subsystem manages GPU worker processes, coordinates the execution loop (forward, post-processing, and sampling), handles zero-overhead scheduling (ZOS) state transitions, drives CUDA graph capture and replay for low-latency token generation, and manages the lifecycle of KV cache storage and block allocation.

For deep technical details, consult the child pages linked below:
- [WorkerBase, Worker and Model Runner](#3.1)
- [CUDA Graph Runners and Decode Perf Cache](#3.2)
- [KV Cache Engine and State Cache](#3.3)

---

## Architecture Overview

The execution runtime bridges the engine scheduler and the GPU hardware. The primary classes involved are `Worker` (which inherits from `WorkerBase`), `ModelRunner`, and `CacheEngine`. Together, they execute batched prefill and decode requests, applying optimizations like ZOS asynchronous pipelining and CUDA graphs.

### Execution Runtime Architecture

```mermaid
graph TD
    sub0["SchedulerOutput"] -->|"execute_model"| sub1["deepinfer/worker/worker.py:Worker"]
    sub1 -->|"execute_main_model"| sub2["deepinfer/worker/model_runner.py:ModelRunner"]
    sub1 -->|"gpu_cache"| sub3["deepinfer/worker/cache_engine.py:CacheEngine"]
    sub2 -->|"ForwardPass"| sub4["deepinfer/model_executor/models/deepseek.py:DeepseekForCausalLM"]
    sub2 -->|"Sampling"| sub5["SamplerLayer"]
    sub1 -->|"ZOSStatus"| sub6["deepinfer/worker/zos_status.py:MetadataZOS"]
```
Sources: [deepinfer/worker/worker.py:51-86](), [deepinfer/worker/model_runner.py:53-95](), [deepinfer/worker/zos_status.py:24-40]()

---

## 3.1 WorkerBase, Worker and Model Runner

The `Worker` class coordinates per-step GPU execution via `execute_model_step`, implementing a unified round of forward calculation, previous-step post-processing, current-step sampling, and deferred post-processing under zero-overhead scheduling (ZOS) [deepinfer/worker/worker.py:51-95](). 

`ModelRunner` is responsible for model loading (`load_model`), preparing input tensors (`_prepare_input_tensors`), and dispatching execution to the underlying causal language model [deepinfer/worker/model_runner.py:53-154](). Under ZOS, sequence length adjustments and remap tensors are computed via optimized TileLang kernels like `compute_seqlens_k_zos` to overlap CPU scheduling overhead with GPU compute [deepinfer/model_executor/layers/tilelang_ops/compute_seqlens_k_zos.py:10-33]().

For details, see [WorkerBase, Worker and Model Runner](#3.1).

Sources: [deepinfer/worker/worker.py:51-173](), [deepinfer/worker/model_runner.py:53-154](), [deepinfer/model_executor/layers/tilelang_ops/compute_seqlens_k_zos.py:10-33]()

---

## 3.2 CUDA Graph Runners and Decode Perf Cache

To minimize CPU dispatch overhead during token generation, DeepInfer incorporates CUDA graph capture and replay mechanisms through `CudaGraphRunner` and `DFlashCudaGraphRunner` [deepinfer/worker/model_runner.py:74-91](). These classes record static execution graphs across discrete batch-size buckets.

The runtime utilizes `DecodePerfCache` to track timing and performance profiles for graph execution, ensuring that dynamic batch variations or speculative decoding paths (such as DFlash and multi-token prediction) select optimal execution configurations.

For details, see [CUDA Graph Runners and Decode Perf Cache](#3.2).

Sources: [deepinfer/worker/model_runner.py:73-92]()

---

## 3.3 KV Cache Engine and State Cache

The `CacheEngine` and `GPUCacheInterface` manage physical GPU memory blocks allocated for attention key-value caches and state caches [deepinfer/worker/model_runner.py:33-33](). This component handles paged block layouts, sliding window attention (SWA) structures, and compressed or quantized KV formats (such as FP4 and MXFP8) [deepinfer/model_executor/model_metadata_utils.py:37-40]().

It interfaces directly with input metadata preparation routines to map logical sequence blocks to physical GPU memory slots during both prefill and decode phases.

For details, see [KV Cache Engine and State Cache](#3.3).

Sources: [deepinfer/worker/model_runner.py:33-33](), [deepinfer/model_executor/model_metadata_utils.py:37-40]()

---

# Page: WorkerBase, Worker and Model Runner

# WorkerBase, Worker and Model Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/engine/zos.hpp](csrc/engine/zos.hpp)
- [deepinfer/hugging_face/loading.py](deepinfer/hugging_face/loading.py)
- [deepinfer/model_executor/__init__.py](deepinfer/model_executor/__init__.py)

</details>



## Purpose and Scope
This page documents the worker architecture, execution lifecycle, and model runner implementation in DeepInfer. It details the GPU worker hierarchy (`WorkerBase` and `Worker`), the model runner initialization and forward path (`ModelRunner`), block size and token capacity profiling, the slave worker RPC loop, and Zero Overhead Scheduling (ZOS) metadata structures (`zos_status.py`, `csrc/engine/zos.hpp`).

---

## 1. Worker Hierarchy and Lifecycle (`WorkerBase` and `Worker`)

DeepInfer divides worker responsibilities between a base resource layer and a concrete execution layer. 

`WorkerBase` manages process initialization, PyTorch runtime configurations, distributed process groups (including context parallel and data parallel groups), model loading, KV cache engines, and the inter-process RPC loop for non-driver (slave) workers [deepinfer/worker/base.py:49-124]().

`Worker` inherits from `WorkerBase` and implements per-step model execution routines, orchestrating the forward-postprocess-sample pipeline [deepinfer/worker/worker.py:51-173]().

### Worker Initialization and Slave RPC Loop

When spawned, worker processes invoke `_spawn_worker` which instantiates the `Worker` class [deepinfer/engine/llm_engine.py:122-128](). Non-driver workers enter an infinite RPC loop via `start_slave_worker_loop()`, blocking on `cp_broadcast_object` to receive method calls and arguments from the driver worker [deepinfer/worker/base.py:129-134]().

```mermaid
graph TD
    A["_spawn_worker"] --> B["Worker.__init__"]
    B --> C["WorkerBase.__init__"]
    C --> D["ModelRunner.__init__"]
    C --> E["init_model"]
    C --> F["init_dist"]
    C --> G{"is_driver_worker?"}
    G -- "False" --> H["start_slave_worker_loop"]
    H --> I["cp_broadcast_object"]
    I --> J["getattr(self, method)(**kwargs)"]
    J --> H
    G -- "True" --> K["ReadyForDriverCommands"]
```
Sources: [deepinfer/engine/llm_engine.py:122-128](), [deepinfer/worker/base.py:49-134](), [deepinfer/worker/worker.py:51-87]()

---

## 2. Model Runner and Initialization (`ModelRunner`, `load_model`, Block Profiling)

`ModelRunner` handles weight loading, input tensor preparation, CUDA graph initialization, and execution dispatch for both the main causal language model and draft models (MTP/DFlash) [deepinfer/worker/model_runner.py:53-92]().

### `load_model` and Runtime Capacity Bounds

The `load_model()` method loads the model instance using `get_model()`, initializes the Multi-Token Prediction (MTP) info pool if enabled, determines sliding window attention (SWA) configurations, and calculates the maximum number of blocks based on runtime model length and block size [deepinfer/worker/model_runner.py:96-116]():

```python
self.max_num_blocks = ((self.model_config.runtime_max_model_len + self.block_size - 1) // self.block_size + 63) // 64 * 64
```
[deepinfer/worker/model_runner.py:115-115]()

It also validates YoCo prefill truncation parameters against the model window size and maximum backtracking tokens to guarantee sufficient sliding window context [deepinfer/worker/model_runner.py:106-113]().

### Graph Runners

`ModelRunner` conditionally initializes `CudaGraphRunner` and `DFlashCudaGraphRunner` depending on environment flags (`DEEPINFER_ENFORCE_EAGER`, `DEEPINFER_DFLASH_ENFORCE_EAGER`) and engine types [deepinfer/worker/model_runner.py:73-91]().

Sources: [deepinfer/worker/model_runner.py:53-116]()

---

## 3. Model Execution Forward Path & Step Lifecycle (`execute_model_step`)

The execution of a single engine step is unified inside `Worker.execute_model_step()` [deepinfer/worker/worker.py:89-112](). Every prefill or decode step (including ZOS and placeholder iterations) executes a fixed 4-phase sequence:

1. **Forward Current Step**: Corrects sequence lengths if ZOS is active, then executes the main model forward pass (`ModelRunner.execute_main_model`) [deepinfer/worker/worker.py:113-128]().
2. **Post-process Previous Step**: Invokes post-processing callbacks on `self.prev_step_state` [deepinfer/worker/worker.py:143-144]().
3. **Sample Current Step**: Executes sampling on model outputs (`ModelRunner.execute_sample`), using host-synchronized sequence lengths from the correction phase [deepinfer/worker/worker.py:146-159]().
4. **Post-process Current Step (or Defer)**: For non-ZOS steps, post-processing occurs immediately; under ZOS decode, post-processing is deferred to overlap with the subsequent forward pass [deepinfer/worker/worker.py:101-103]().

### Execution Flow and Resource Deferral

```mermaid
graph TD
    A["execute_model_step"] --> B["_correct_seqlens_qk"]
    B --> C["ModelRunner.execute_main_model"]
    C --> D["_post_process_step (prev_step_state)"]
    D --> E["ModelRunner.execute_sample"]
    E --> F["pre_sampler_sync (EngineCallbacks)"]
    F --> G["StoreCurrStepState"]
    G --> H["ReturnRequestOutputs"]
```
Sources: [deepinfer/engine/llm_engine.py:67-121](), [deepinfer/worker/worker.py:89-173]()

Resource release is handled asynchronously using `DeferredRelease` inside `LLMEngine`. Step resources are collected and released during the `pre_sampler_sync` phase of the next iteration to overlap with GPU compute [deepinfer/engine/llm_engine.py:67-121]().

Sources: [deepinfer/engine/llm_engine.py:67-121](), [deepinfer/worker/worker.py:89-173]()

---

## 4. Zero Overhead Scheduling (ZOS) Status and Corrections (`zos_status.py`, `zos.hpp`)

Zero Overhead Scheduling (ZOS) optimizes decode iteration scheduling by eliminating CPU-GPU synchronization bottlenecks during sequence length updates and remapping. C++ bindings (`csrc/engine/zos.hpp:16-28`) define the underlying tensor preparations such as `prepare_decode_zos_inputs` and `update_metadata_for_sampling_zos`.

### State Structures

- `WorkerStepState`: Encapsulates sequence metadata, scheduler outputs, sampler outputs, prompt flags, and CUDA events for a completed step [deepinfer/worker/zos_status.py:10-21]().
- `MetadataZOS`: Holds GPU tensors and pinned CPU remappings (`remap_cpu`, `remap`, `seqlens_q`, `seqlens_k`, and previous token predictions) used to prepare inputs without host stalls [deepinfer/worker/zos_status.py:24-40]().

### Seqlens Correction Kernel

During ZOS decode steps, `compute_seqlens_k_zos` fuses sequence length adjustments into a single TileLang kernel running in-place on the GPU [deepinfer/model_executor/layers/tilelang_ops/compute_seqlens_k_zos.py:10-30]():

$$\text{seqlens\_k}[i] \mathrel{+}= \text{seqlens\_q}[i]$$

$$\text{seqlens\_k}[i] \mathrel{-}= (\text{nextn} - \text{prev\_num\_accepted\_tokens}[j]) \quad \text{if } \text{remap}[i] = j \neq -1$$

Sources: [deepinfer/worker/zos_status.py:1-40](), [deepinfer/model_executor/layers/tilelang_ops/compute_seqlens_k_zos.py:10-33](), [csrc/engine/zos.hpp:1-30]()

---

# Page: CUDA Graph Runners and Decode Perf Cache

# CUDA Graph Runners and Decode Perf Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/graph_timer/graph_timer.hpp](csrc/graph_timer/graph_timer.hpp)
- [deepinfer/model_executor/input_metadata/dflash.py](deepinfer/model_executor/input_metadata/dflash.py)

</details>



## Purpose and Scope

This page documents the CUDA graph execution infrastructure, batch-size bucketing, execution timing via ping-pong event buffers, and performance curve caching in DeepInfer. The mechanisms detailed here reduce host-launch overhead during autoregressive decoding through graph capture and replay, optimize padding through batch-size bucketing, track performance metrics inside captured graphs, and persist performance profiles across runs.

The scope encompasses:
- `CudaGraphRunner` and batch-size bucketing strategies [deepinfer/worker/cuda_graph_runner.py:41-159]()
- `DFlashCudaGraphRunner` for draft model execution [deepinfer/worker/dflash_cuda_graph_runner.py:31-100]()
- `DFlashMetadataMixin` and metadata construction for draft attention [deepinfer/model_executor/input_metadata/dflash.py:26-84]()
- `CUDAGraphTimer` and the native `graph_timer` C++ extension [deepinfer/timer.py:78-185](), [csrc/graph_timer/graph_timer.hpp:15-83]()
- `DecodePerfCache` for persistent performance curve lookup [deepinfer/worker/decode_perf_cache.py:26-166]()

---

## 1. Batch-Size Bucketing and `CudaGraphRunner`

To avoid expensive host-side CUDA kernel launches and driver overhead during decoding steps, DeepInfer captures execution graphs across a discrete set of batch sizes. 

### Batch-Size Bucketing Strategy

The batch sizes for graph capture are generated by `build_graph_batch_sizes`, which creates a sequence of power-of-two steps up to an interval threshold, followed by linear intervals up to `max_size` [deepinfer/worker/cuda_graph_runner.py:41-51]().

```python
def build_graph_batch_sizes(max_size: int, interval: int) -> list[int]:
    ...
```
*Sources: [deepinfer/worker/cuda_graph_runner.py:41-51]()*

### `CudaGraphData` and `CudaGraphRunner`

`CudaGraphRunner` manages graph capture, selection, and replay [deepinfer/worker/cuda_graph_runner.py:69-159](). Captured artifacts are stored in `CudaGraphData`:

```python
@dataclasses.dataclass
class CudaGraphData:
    graph: torch.cuda.CUDAGraph | None = None
    graph_handle: graph_timer.GraphHandle | None = None
    output: CausalLMForwardOutput | None = None
    input_metadata_source: InputMetadata | None = None
    input_metadata_device: InputMetadata | None = None
```
*Sources: [deepinfer/worker/cuda_graph_runner.py:26-40]()*

During capture, `CudaGraphRunner` constructs padding sequences, warms up the model stream, and captures execution traces using `torch.cuda.CUDAGraph` [deepinfer/worker/cuda_graph_runner.py:82-142](). When replaying, it selects the smallest captured batch size that accommodates the current request count using `bisect_left` [deepinfer/worker/cuda_graph_runner.py:143-155]().

```mermaid
graph TD
    A["LLMEngineStep"] --> B["CudagraphRunnerSelect"]
    B --> C["BisectLeftBatchSize"]
    C --> D["CudaGraphDataReplay"]
    D --> E["CUDAGraphReplay"]
    E --> F["CausalLMForwardOutput"]

    subgraph "Code Entity Space"
        A["LLMEngine.step"]
        B["CudaGraphRunner.select"]
        C["bisect_left"]
        D["CudaGraphRunner.replay"]
        E["CUDAGraph.replay"]
        F["CausalLMForwardOutput"]
    end
```
*Diagram: Natural language to code entity mapping for CUDA graph selection and replay.*
*Sources: [deepinfer/worker/cuda_graph_runner.py:143-155]()*

### Sources
- `deepinfer/worker/cuda_graph_runner.py` [deepinfer/worker/cuda_graph_runner.py:1-168]()

---

## 2. DFlash CUDA Graph Runner (`DFlashCudaGraphRunner`) and Metadata Mixin

For speculative decoding and draft generation models (such as DFlash), DeepInfer implements `DFlashCudaGraphRunner` to accelerate multi-token prediction and draft model verification steps [deepinfer/worker/dflash_cuda_graph_runner.py:31-100](). Additionally, `DFlashMetadataMixin` supplies fixed-stride metadata and slot mapping configurations required during draft attention [deepinfer/model_executor/input_metadata/dflash.py:26-84]().

### `DFlashCudaGraphData` and Execution Flow

`DFlashCudaGraphRunner` operates similarly to the main model runner but handles `MTPDecodeInput` structures and draft outputs (`MTPPredictInfo`) [deepinfer/worker/dflash_cuda_graph_runner.py:24-89]().

```python
@dataclasses.dataclass
class DFlashCudaGraphData:
    graph: torch.cuda.CUDAGraph | None
    output: MTPPredictInfo | None
    decode_input: MTPDecodeInput
```
*Sources: [deepinfer/worker/dflash_cuda_graph_runner.py:24-29]()*

During `capture()`, it sets up padding input states via `MTPDecodeInput.build_padding()`, warms up the draft module `run_drafts()`, and records the execution graph [deepinfer/worker/dflash_cuda_graph_runner.py:42-76](). `replay()` copies dynamic inputs into the captured graph's buffer using `copy_dflash_decode_input()` before invoking `.replay()` [deepinfer/worker/dflash_cuda_graph_runner.py:84-92]().

### `DFlashMetadataMixin` Integration

`DFlashMetadataMixin` defines fields like `dflash_newx_slot_mapping_store` and `dflash_kv_index` [deepinfer/model_executor/input_metadata/dflash.py:27-35](). Its `build_dflash_input` method constructs fixed-stride metadata consumed by DFlash draft attention by invoking `get_fused_dflash_get_input` [deepinfer/model_executor/input_metadata/dflash.py:36-84]().

```mermaid
graph TD
    A["DFlashCudaGraphCapture"] --> B["MTPDecodeInputBuildPadding"]
    B --> C["RunDraftsWarmup"]
    C --> D["CUDAGraphCapture"]
    E["DFlashCudaGraphReplay"] --> F["CopyDFlashDecodeInput"]
    F --> G["CUDAGraphReplay"]
    H["InputMetadataV4"] --> I["DFlashMetadataMixinBuildDflashInput"]
    I --> J["GetFusedDflashGetInput"]

    subgraph "Code Entity Space"
        A["DFlashCudaGraphRunner.capture"]
        B["MTPDecodeInput.build_padding"]
        C["run_drafts"]
        D["torch.cuda.CUDAGraph"]
        E["DFlashCudaGraphRunner.replay"]
        F["copy_dflash_decode_input"]
        G["CUDAGraph.replay"]
        H["InputMetadataV4"]
        I["DFlashMetadataMixin.build_dflash_input"]
        J["get_fused_dflash_get_input"]
    end
```
*Diagram: Natural language to code entity mapping for DFlash graph execution and metadata generation.*
*Sources: [deepinfer/worker/dflash_cuda_graph_runner.py:31-100](), [deepinfer/model_executor/input_metadata/dflash.py:26-84]*

### Sources
- `deepinfer/worker/dflash_cuda_graph_runner.py` [deepinfer/worker/dflash_cuda_graph_runner.py:1-100]()
- `deepinfer/model_executor/input_metadata/dflash.py` [deepinfer/model_executor/input_metadata/dflash.py:1-84]()

---

## 3. Graph Timing and Ping-Pong Events

Measuring individual kernel execution times inside captured CUDA graphs requires specialized event record node swapping because standard eager PyTorch timers cannot be inserted dynamically into immutable graphs. DeepInfer solves this via `CUDAGraphTimer` and the native `graph_timer` C++ extension [deepinfer/timer.py:78-185](), [csrc/graph_timer/graph_timer.hpp:15-83]().

### C++ Graph Timer Extension (`graph_timer`)

The native extension exposes three core classes via Pybind11 [csrc/graph_timer/pybind.cpp:5-29]():
- `GraphHandle`: Wraps a captured platform graph and extracts its event-record nodes [csrc/graph_timer/graph_timer.hpp:15-31]().
- `EventHandle`: Manages raw CUDA events (`cudaEventCreate`, `cudaEventRecordWithFlags`) [csrc/graph_timer/graph_timer.hpp:33-66]().
- `EventRecordNodeHandle`: Modifies existing event-record nodes in an instantiated graph executable via `cudaGraphExecEventRecordNodeSetEvent` [csrc/graph_timer/graph_timer.hpp:68-83](), [csrc/graph_timer/graph_timer_cuda.cpp:48-60]().

### Ping-Pong Event Buffering

`CUDAGraphTimer` maintains two alternating event buffers (`self.events[0]` and `self.events[1]`) to measure durations across graph replays without synchronization hazards [deepinfer/timer.py:84-185]().

```mermaid
graph TD
    A["CUDAGraphTimerRecord"] --> B["CUDAGraphTimerRegisterGraph"]
    B --> C["GraphHandleGetEventRecordNodes"]
    C --> D["CUDAGraphTimerFlipEventBuffer"]
    D --> E["EventRecordNodeHandleSetEvent"]

    subgraph "Code Entity Space"
        A["CUDAGraphTimer.record"]
        B["CUDAGraphTimer.register_graph"]
        C["GraphHandle.get_event_record_nodes"]
        D["CUDAGraphTimer.flip_event_buffer"]
        E["EventRecordNodeHandle.set_event"]
    end
```
*Diagram: Natural language to code entity mapping for graph timing and ping-pong event updates.*
*Sources: [deepinfer/timer.py:78-185](), [csrc/graph_timer/graph_timer.hpp:15-83]()*

### Sources
- `deepinfer/timer.py` [deepinfer/timer.py:78-185]()
- `csrc/graph_timer/graph_timer.hpp` [csrc/graph_timer/graph_timer.hpp:1-87]()
- `csrc/graph_timer/graph_timer_cuda.cpp` [csrc/graph_timer/graph_timer_cuda.cpp:1-91]()
- `csrc/graph_timer/pybind.cpp` [csrc/graph_timer/pybind.cpp:1-31]()

---

## 4. Decode Performance Cache (`DecodePerfCache`)

To avoid re-profiling or searching optimal configurations on every launch, DeepInfer provides `DecodePerfCache` to persist and load decode performance curves [deepinfer/worker/decode_perf_cache.py:26-166]().

### Hash-Key Generation and TTL Management

`DecodePerfCache` constructs a unique hash key based on the model name, target batch sizes, and parallel configuration parameters (data, context, and expert parallelism) [deepinfer/worker/decode_perf_cache.py:40-53]().

Cached files are stored in the directory specified by `DEEPINFER_DECODE_PERF_CACHE_DIR` with a naming convention combining the SHA-256 hash, a random UUID, and a Unix timestamp [deepinfer/worker/decode_perf_cache.py:34-70]():

```python
class DecodePerfCache:
    def __init__(
        self,
        model: str,
        parallel_config: ParallelConfig,
        batch_sizes: list[int],
        group: dist.ProcessGroup,
    ) -> None:
        ...
```
*Sources: [deepinfer/worker/decode_perf_cache.py:26-33]()*

Rank 0 handles cleanup of stale or dirty cache files exceeding the time-to-live (`TTL`) threshold, reads valid performance curves, and broadcasts the results across the process group using `dist.broadcast_object_list()` [deepinfer/worker/decode_perf_cache.py:126-145](). Writes are performed atomically using temporary files followed by `os.replace()` [deepinfer/worker/decode_perf_cache.py:146-166]().

### Sources
- `deepinfer/worker/decode_perf_cache.py` [deepinfer/worker/decode_perf_cache.py:1-166]()

---

# Page: KV Cache Engine and State Cache

# KV Cache Engine and State Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/cuda_utils.cpp](csrc/cuda_utils.cpp)
- [csrc/cuda_utils.hpp](csrc/cuda_utils.hpp)
- [deepinfer/model_executor/layers/tilelang_ops/asc/compress.py](deepinfer/model_executor/layers/tilelang_ops/asc/compress.py)

</details>



This page documents the KV Cache Engine (`deepinfer/worker/cache_engine.py`), C++ block management (`csrc/engine/block_manager.hpp`), state cache operations and TileLang kernels, FlashMLA quantized KV backends (`deepinfer/model_executor/layers/attention_backend.py`), and cache common layouts within DeepInfer.

---

## 1. KV Cache Formats and Layout Specifications

DeepInfer manages physical memory layouts and quantization parameters for Key-Value caches using the `KVCacheFormat` dataclass defined in `deepinfer/model_executor/layers/tilelang_ops/cache_common.py:24-43`. This abstraction specifies logical and physical token layouts, scale factor formats (`ue8m0`, `e4m3`, `fp32`), quantization precision (`e2m1`, `e4m3`), and whether the layout is token-interleaved (`deepinfer/model_executor/layers/tilelang_ops/cache_common.py:44-55`).

Pre-configured standard layouts include:
- `V41_FORMAT`: `e4m3` quantization with UE8M0 scale factors for main/SWA KV caches (`deepinfer/model_executor/layers/tilelang_ops/cache_common.py:109-118`).
- `V41_FP4_FORMAT`: `e2m1` (FP4) quantization with `e4m3` scale factors (`deepinfer/model_executor/layers/tilelang_ops/cache_common.py:119-128`).
- `FP4_INDEX_KV_FORMAT` and `MXFP8_INDEX_KV_FORMAT`: Index KV formats for sparse/index attention mechanisms (`deepinfer/model_executor/layers/tilelang_ops/cache_common.py:129-162`).

Layout resolution helpers `get_kv_cache_format` and `resolve_kv_cache_layout` validate tensor dimensions and dtypes against these predefined formats (`deepinfer/model_executor/layers/tilelang_ops/cache_common.py:171-202`).

Sources: `deepinfer/model_executor/layers/tilelang_ops/cache_common.py:24-202`

---

## 2. C++ Block Management and Cache Engine Configuration

The engine relies on a robust C++ block allocator (`csrc/engine/block_manager.hpp`) alongside Python configurations (`deepinfer/worker/cache_engine.py`) to handle GPU block allocations, reference counting, and sliding window attention (SWA) alignments.

### C++ Block Manager Implementation
Block allocation statuses are tracked via the `AllocStatus` enum (`csrc/engine/block_manager.hpp:14-18`). Free blocks are organized as a doubly-linked list using the `Blocks` struct, where block `0` is reserved as an empty indicator (`csrc/engine/block_manager.hpp:27-35`).
- `Blocks::_push_back`, `Blocks::_erase`, and `Blocks::_pop_front` maintain the free block list (`csrc/engine/block_manager.hpp:39-78`).
- `Blocks::allocate` and `Blocks::free` manage reference counting (`csrc/engine/block_manager.hpp:82-103`).
- `BlockManager` extends `deepinfer::Lockable` to provide thread-safe allocation queries and transaction routines (`csrc/engine/block_manager.hpp:119-187`).
- `BlockManagerMutexAcquire` wraps block manager and state manager locks simultaneously to safely allocate sequence caches and state identifiers (`csrc/engine/block_manager.hpp:189-214`).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BlockAllocationRequest"] --> B["ThreadSafeMutexLocking"]
    end
    subgraph "CodeEntitySpace"
        C["csrc/engine/block_manager.hpp:BlockManager::allocate_nolock"] --> D["csrc/engine/block_manager.hpp:Blocks::allocate"]
        E["csrc/engine/block_manager.hpp:BlockManagerMutexAcquire"] --> C
    end
    A --> E
    B --> E
```
*Diagram 1: Natural Language Block Request mapped to C++ BlockManager and Blocks code entities.*

Sources: `csrc/engine/block_manager.hpp:1-223`

### Cache Engine Granularities
Disk dumps of state caches operate on a fixed granularity defined by `KVSTORE_GRAIN = 128`, meaning token states are stored at multiples of 128 tokens (`deepinfer/worker/cache_engine.py:32-34`).
- `_align_to_multiple`: Aligns element block counts to alignment boundaries (`deepinfer/worker/cache_engine.py:36-38`).
- `get_inference_swa_block_size`: Computes SWA window size adjusted for maximum backtracking tokens (`deepinfer/worker/cache_engine.py:88-93`).
- `get_kvstore_swa_block_size`: Extends SWA block size to account for prefill extra storage requirements and YoCo truncation (`deepinfer/worker/cache_engine.py:101-110`).
- `_get_kv_mapped_layer_id` and `_get_index_mapped_layer_id`: Resolve layer-sharing topologies where consumer layers reuse KV or index caches from preceding layers without re-allocating memory (`deepinfer/worker/cache_engine.py:141-174`).

Sources: `deepinfer/worker/cache_engine.py:32-174`

---

## 3. State Cache Operations and Circular Buffering

State cache operations manage circular buffer rotations between persistent store interfaces and runtime inference caches. The high-level Python API wraps TileLang kernels to select slices or load states in-place (`deepinfer/model_executor/layers/tilelang_ops/state_cache.py:12-71`).

Reference implementations (`select_state_slice_ref` and `load_state_to_cache_ref`) utilize PyTorch indexing over circular bounds to verify kernel correctness (`deepinfer/model_executor/layers/tilelang_ops/state_cache.py:37-82`). Furthermore, low-level memory allocation helpers such as `alloc_tensor` and CUDA IPC wrappers (`csrc/cuda_utils.cpp:77-89`, `csrc/cuda_utils.hpp:18-20`) provide efficient tensor blob wrapping that bypasses Python overhead during cache sharing and state migration.

Sources: `deepinfer/model_executor/layers/tilelang_ops/state_cache.py:12-82`, `csrc/cuda_utils.cpp:77-107`, `csrc/cuda_utils.hpp:18-21`

---

## 4. Hardware-Specific TileLang Kernels and Attention Backends

DeepInfer implements device-specific TileLang JIT kernels for CUDA and Ascend NPU architectures, paired with attention backends that interface with quantized paged KV caches.

### FlashMLA and Paged KV Caches
Attention backends like `deepinfer/model_executor/layers/attention_backend.py` manage paged FP8 KV caches for DeepSeek V4 models. 
- `_pad_attention_heads` pads attention head dimensions to match FlashMLA alignment requirements (`deepinfer/model_executor/layers/attention_backend.py:8-23`).
- `decode_mla_mqa_sparse` executes sparse attention decode over paged `uint8` KV caches with `is_fp8_kvcache=True` (`deepinfer/model_executor/layers/attention_backend.py:77-146`).

Sources: `deepinfer/model_executor/layers/attention_backend.py:8-146`

### CUDA Implementation
The CUDA JIT kernels disable TMA lowering and data-race checks to optimize raw buffer copying. `select_state_slice_tl` executes token-level parallel gathering across layers (`deepinfer/model_executor/layers/tilelang_ops/cuda/state_cache.py:16-69`), while `load_state_to_cache_tl` handles block-strided scatter operations into circular cache buffers (`deepinfer/model_executor/layers/tilelang_ops/cuda/state_cache.py:80-136`).

Sources: `deepinfer/model_executor/layers/tilelang_ops/cuda/state_cache.py:16-136`

### Ascend NPU Implementation
The Ascend NPU backend (`deepinfer/model_executor/layers/tilelang_ops/asc/state_cache.py`) uses `_state_cache_copy_tl` with shared memory vector allocations (`state_ub`) and multi-stage pipelined copying (`num_stages`) across vector cores (`deepinfer/model_executor/layers/tilelang_ops/asc/state_cache.py:8-62`). Additionally, compression routines like `compress_and_update_state_prefill_tl` (`deepinfer/model_executor/layers/tilelang_ops/asc/compress.py:12-144`) manage sequence scoring, latent extraction, and cache updates on vector cores using SIMD instructions (`S.vld`, `S.vmax`, `S.vexpdif`, `S.vmula`).

```mermaid
graph TD
    subgraph "ExecutionDispatch"
        X["OperationDispatcher"] --> Y["CUDAExecutionPath"]
        X --> Z["AscendNPUExecutionPath"]
    end
    subgraph "CodeEntitySpace"
        Y --> C1["deepinfer/model_executor/layers/tilelang_ops/cuda/state_cache.py:load_state_to_cache_tl"]
        Z --> C2["deepinfer/model_executor/layers/tilelang_ops/asc/state_cache.py:load_state_to_cache_tl"]
        Z --> C4["deepinfer/model_executor/layers/tilelang_ops/asc/compress.py:compress_and_update_state_prefill_tl"]
        Y --> C3["deepinfer/model_executor/layers/attention_backend.py:decode_mla_mqa_sparse"]
    end
```
*Diagram 2: Backend dispatch routing execution to CUDA, FlashMLA attention, and Ascend NPU state cache and compression JIT kernels.*

Sources: `deepinfer/model_executor/layers/tilelang_ops/asc/state_cache.py:8-96`, `deepinfer/model_executor/layers/tilelang_ops/asc/compress.py:12-144`, `deepinfer/model_executor/layers/attention_backend.py:77-146`

---

## 5. Testing and Verification Suite

State cache operations and configuration behaviors are validated via pytest suites (`tests/worker/test_state_cache_ops.py`). The test harness covers configuration isolation (`_deepcopy_unalias_layers`), hit position rounding (`_hit_position`), and distinct execution modes controlled by environment descriptors such as `DEEPINFER_PREFILL_STORE_EXTRA_STATE` and `DEEPINFER_YOCO_PREFILL_TRUNCATION_MODE` (`tests/worker/test_state_cache_ops.py:52-151`).

Sources: `tests/worker/test_state_cache_ops.py:52-151`

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layers/__init__.py](deepinfer/model_executor/layers/__init__.py)
- [deepinfer/model_executor/layers/linear.py](deepinfer/model_executor/layers/linear.py)

</details>



## Purpose and Scope

This section provides a high-level overview of the model architecture implementations within DeepInfer, focusing on the DeepSeek V4 family of models. DeepInfer organizes model code around a clean separation between parameter containers (which mirror HuggingFace weight layouts) and runtime adapters (which execute optimized operators and fused kernels, such as BF16 and FP8 GEMMs defined in `deepinfer/model_executor/layers/linear.py`) [deepinfer/model_executor/layers/linear.py:36-178]. 

For detailed technical breakdowns, see the following child pages:
- [DeepSeek Model and Decoder Layers](#4.1) — `deepseek.py`, `decoder_layer.py`, model loader, weight loading from HuggingFace, config parsing, parameter containers.
- [Attention: MLA, Sparse Indexing and SWA](#4.2) — `v4_modules/attn.py`, `mla_attn`, `index_attn` MQA candidate-block selection, attention_backend, rotary embeddings, compress.
- [MoE, MLP and Cross-Layer Modules](#4.3) — `moe.py`, `mlp.py`, `hc/mhc` modules, `cross_layer`, linear/layernorm/vocab embedding layers.
- [Engram Memory Subsystem](#4.4) — `engram.py`, builder, `engram_metadata`/parameters, engram token gathering kernels (ZOS).
- [Speculative Decoding: MTP and DFlash](#4.5) — `mtp`/`dflash` draft model, dflash kernels and copy, mtp varlen scheduling, `mtp_info_pool`, confidence rates.
- [Vision-Language Support](#4.6) — `deepseek_vl`, `vision_encoder` (`vit`, `mlp_projector`, `vl_aligner`), `deepinfer/ve` processors, multimodal tokens and VL input prep.

Sources:
- `deepinfer/model_executor/models/deepseek.py:59-149`
- `deepinfer/model_executor/models/decoder_layer.py:38-144`
- `deepinfer/model_executor/models/v4_modules/__init__.py:1-42`
- `deepinfer/model_executor/layers/linear.py:36-178`

---

## Model Architecture Overview

The core execution graph of DeepSeek models is anchored by `DeepseekModel`, which initializes the token embeddings, stacks multiple `DeepseekDecoderLayer` instances, manages hybrid chunking (`hc_enabled`), integrates Engram memory (`EngramRuntime`), and coordinates multi-token prediction via `DFlash` [deepinfer/model_executor/models/deepseek.py:59-116]. 

```mermaid
graph TD
    sub-title["Model Architecture and Code Entities"]
    Input[""Input Tokens / Multimodal Tensor""] --> Embed["VocabParallelEmbedding\ndeepinfer/model_executor/models/deepseek.py"]
    Embed --> Layers["ModuleList[DeepseekDecoderLayer]\ndeepinfer/model_executor/models/decoder_layer.py"]
    Layers --> EngramBlock["EngramRuntime / Engram\ndeepinfer/model_executor/models/v4_modules/engram.py"]
    Layers --> AttnBlock["V4Attention / DFlashAttention\ndeepinfer/model_executor/models/v4_modules/attn.py"]
    Layers --> MoeBlock["DeepseekMoE\ndeepinfer/model_executor/models/v4_modules/mlp.py"]
    Layers --> Head["MainPredictHeadHC / HCHead\ndeepinfer/model_executor/models/v4_modules/heads.py"]
    Head --> Output[""CausalLMForwardOutput""]
```
Sources:
- `deepinfer/model_executor/models/deepseek.py:59-149`
- `deepinfer/model_executor/models/decoder_layer.py:48-106`

---

## V4 Modules and Parameter-Runtime Separation

DeepSeek V4 modules are systematically partitioned into four distinct roles to maintain a clear boundary between parameter storage and kernel execution [deepinfer/model_executor/models/v4_modules/__init__.py:1-21]:
1. **Parameter containers**: Allocate parameters with names, shapes, and dtypes matching HuggingFace mapping targets without defining a `forward` method (`containers.py`, `mla_attn.py`, `moe.py`, `hc_blocks.py`, `engram_parameters.py`) [deepinfer/model_executor/models/v4_modules/__init__.py:6-9].
2. **Runtime adapters**: Wrap parameter containers and execute model computation (`attn.py`, `compress.py`, `mlp.py`, `hc.py`, `engram.py`) [deepinfer/model_executor/models/v4_modules/__init__.py:10-15].
3. **Tensor operators**: Stateless operations operating exclusively on tensors (`mhc_ops.py`, `yoco.py`, `hc_lazy.py`) [deepinfer/model_executor/models/v4_modules/__init__.py:16-17].
4. **Config-derived topology and metadata**: Validate structures and derive operational metadata (`cross_layer.py`, `engram_metadata.py`, `builder.py`) [deepinfer/model_executor/models/v4_modules/__init__.py:18-20].

```mermaid
graph LR
    sub-title["V4 Module Pairing Space"]
    Param["MLA Container\nmla_attn.py"] -->|Runtime Wrap| Runtime["V4Attention / DFlashAttention\nattn.py"]
    ParamMoE["MoE Container\nmoe.py"] -->|Runtime Wrap| RuntimeMoE["DeepseekMoE\nmlp.py"]
    ParamEngram["Engram Container\nengram_parameters.py"] -->|Runtime Wrap| RuntimeEngram["EngramRuntime\nengram.py"]
```
Sources:
- `deepinfer/model_executor/models/v4_modules/__init__.py:1-42`

---

## Decoder Layer Execution and Hybrid Chunking

Each `DeepseekDecoderLayer` coordinates attention and feed-forward operations while integrating hybrid chunking (`HCLayerMixin`), timers, and `CrossLayerRuntime` state propagation [deepinfer/model_executor/models/decoder_layer.py:48-106]. During decoding or prefill, layers interact with KV caches (`KVCache`) and input metadata (`InputMetadata`) to support features such as YOCO boundary compaction and DFlash intermediate feature storage [deepinfer/model_executor/models/decoder_layer.py:92-144].

For detailed information on decoder layers, see [DeepSeek Model and Decoder Layers](#4.1). For details on MoE and multi-layer shared topologies, see [MoE, MLP and Cross-Layer Modules](#4.3).

Sources:
- `deepinfer/model_executor/models/decoder_layer.py:48-144`

---

# Page: DeepSeek Model and Decoder Layers

# DeepSeek Model and Decoder Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/hugging_face/config.py](deepinfer/hugging_face/config.py)
- [deepinfer/hugging_face/loading.py](deepinfer/hugging_face/loading.py)
- [deepinfer/hugging_face/names.py](deepinfer/hugging_face/names.py)
- [deepinfer/hugging_face/parameters.py](deepinfer/hugging_face/parameters.py)
- [deepinfer/hugging_face/weights.py](deepinfer/hugging_face/weights.py)
- [deepinfer/load_class.py](deepinfer/load_class.py)

</details>



This leaf page documents the model definition, configuration parsing, HuggingFace checkpoint weight loading, and parameter container structures for DeepSeek V4 models within DeepInfer (`deepseek.py`, `decoder_layer.py`, `model_loader`, and `hugging_face/`) [deepinfer/model_executor/models/deepseek.py:1-525](), [deepinfer/model_executor/models/decoder_layer.py:1-239](), [deepinfer/hugging_face/weights.py:1-436]().

---

## 1. Configuration Parsing and Model Loading

Configuration parsing initializes model topologies, dimensions, and numerical execution settings from HuggingFace checkpoint directories [deepinfer/hugging_face/config.py:1-5](). The entrypoint `load_model_config()` reads `config.json` via `load_hf_model_config()` and validates that multimodal requirements are met [deepinfer/model_config_loader.py:8-23](). 

The configuration module defines defaults via `_GPT_DEFAULTS` [deepinfer/hugging_face/config.py:20-48](), enforces constraints through `_assert_supported()` [deepinfer/hugging_face/config.py:51-60](), and configures shared attention module layers and MoE parameters using helpers like `_shared_layer_cfg()` and `_build_moe()` [deepinfer/hugging_face/config.py:68-85](), [deepinfer/hugging_face/config.py:164-174]().

The model loader pipeline builds models on meta devices before weight population and finalizes runtime execution bounds [deepinfer/model_executor/model_loader.py:65-134](). `finalize_model_config()` calculates maximum token limits for prefilling and decoding, and invokes `_configure_moe_redundancy()` to ensure physical-expert allocations align with expert parallelism requirements [deepinfer/model_executor/model_loader.py:109-125]().

```mermaid
graph TD
    A["load_model_config"] -->|Reads config.json| B["load_hf_model_config"]
    B --> C["ModelConfig"]
    C --> D["finalize_model_config"]
    D --> E["_configure_moe_redundancy"]
    D --> F["build_model_on_meta"]
    F --> G["V41Builder.build_model"]
    
    subgraph "Natural Language Space: Configuration Pipeline"
        A
        C
    end
    
    subgraph "Code Entity Space"
        B
        D
        E
        F
        G
    end
```
Sources: [deepinfer/model_config_loader.py:8-23](), [deepinfer/hugging_face/config.py:1-181](), [deepinfer/model_executor/model_loader.py:65-134]()

---

## 2. Weight Loading and HuggingFace Index Resolution

Weight loading validates tensor shards, checks parameter coverage, and deserializes safetensors into device memory [deepinfer/hugging_face/weights.py:1-17](). `prepare_hf_coverage()` verifies shard integrity and checks that all required weights are present [deepinfer/hugging_face/loading.py:28-66](). `build_coverage()` maps index maps to ordinary, routed expert (`_scan_expert_coverage`), and Engram table groups [deepinfer/hugging_face/weights.py:88-110](), [deepinfer/hugging_face/weights.py:116-143]().

The name mapping infrastructure (`names.py`) translates HuggingFace hierarchical prefixes (`layers.{L}`, `mtp.{i}`) to internal container target names (`module.module.{L+1}.`) [deepinfer/hugging_face/names.py:1-16](), [deepinfer/hugging_face/names.py:132-144](). Expert weights stored as 1:2 splits (`w1` and `w3`) are merged along dimension 0 into unified linear weights (`experts.shared_experts.0.linear1.weight`), while expert tensors are concatenated into 3D packed layouts [deepinfer/hugging_face/weights.py:6-9](), [deepinfer/hugging_face/names.py:63-66](). `validate_hf_shapes()` checks compatibility prior to loading [deepinfer/hugging_face/loading.py:86-121](), and `cover_tied_parameters()` maps MTP embedding and head targets to their backbone storage owners [deepinfer/hugging_face/loading.py:69-83]().

```mermaid
graph TD
    HF["HuggingFaceSafetensors"] -->|resolve_hf_name| Map["names.py hf_to_model"]
    Map --> Cov["HFCoverage build_coverage"]
    Cov --> Val["validate_hf_shapes"]
    Val --> Load["load_covered_params"]
    Load --> Target["ModelParameters CUDA Memory"]

    subgraph "Natural Language Space: Weight Loading"
        HF
        Target
    end

    subgraph "Code Entity Space"
        Map
        Cov
        Val
        Load
    end
```
Sources: [deepinfer/hugging_face/weights.py:1-143](), [deepinfer/hugging_face/names.py:1-150](), [deepinfer/hugging_face/loading.py:28-121]()

---

## 3. Parameter Containers and Meta Building

Parameter containers allocate tensor memory with correct shapes, dtypes, and metadata tags without defining forward computation logic [deepinfer/model_executor/models/v4_modules/__init__.py:1-38](). `model_params()` extracts registered HF target paths and persistent buffers from the model hierarchy [deepinfer/hugging_face/parameters.py:14-27](). `set_ue8m0_sf()` packs scale factors for ordinary 2D E4M3 FP8 parameters [deepinfer/hugging_face/parameters.py:30-70]().

Tokenizers are loaded via `get_hf_tokenizer()` and subjected to release checkpoint token policies in `_apply_release_fixups()`, which pins BOS/PAD behavior and registers multimodal span tokens [deepinfer/hugging_face/tokenizer.py:33-121]().

The module taxonomy categorizes components into four roles:
1. **Parameter Containers**: `GPTEmbedding`, `MultimodalEmbedding`, `HFModelParameters` (`containers.py`), `FusedExperts`, `TopKGate` (`moe.py`) [deepinfer/model_executor/models/v4_modules/containers.py:1-61](), [deepinfer/model_executor/models/v4_modules/moe.py:24-112]().
2. **Runtime Adapters & Forward**: `DeepseekModel` (`deepseek.py`), `DeepseekDecoderLayer` (`decoder_layer.py`), `DeepseekMoE` (`mlp.py`) [deepinfer/model_executor/models/deepseek.py:59-149](), [deepinfer/model_executor/models/decoder_layer.py:48-91]().
3. **Tensor Operators**: `mhc_ops.py`, `yoco.py`, and `hc_lazy.py` [deepinfer/model_executor/models/v4_modules/__init__.py:16-17]().
4. **Topology & Metadata Builders**: `cross_layer.py`, `builder.py` [deepinfer/model_executor/models/v4_modules/__init__.py:18-20]().

Sources: [deepinfer/model_executor/models/v4_modules/__init__.py:1-42](), [deepinfer/model_executor/models/v4_modules/containers.py:1-135](), [deepinfer/model_executor/models/v4_modules/moe.py:24-112](), [deepinfer/hugging_face/parameters.py:14-70](), [deepinfer/hugging_face/tokenizer.py:33-121]()

---

## 4. DeepseekModel and Decoder Layer Implementation

`DeepseekModel` orchestrates token embedding (`VocabParallelEmbedding`), a sequence of `DeepseekDecoderLayer` blocks, an optional Engram runtime memory subsystem, and prediction heads (`HCHead` / `GPTHead`) [deepinfer/model_executor/models/deepseek.py:59-117](). It initializes YOCO (You Only Cache Once) prefill truncation boundaries and validates compatibility with DFlash draft models [deepinfer/model_executor/models/deepseek.py:118-139]().

`DeepseekDecoderLayer` manages multi-head latent attention (`V4Attention`), MoE layers (`DeepseekMoE`), attention normalization (`attn_layernorm`), and FFN normalization (`ffn_layernorm`) [deepinfer/model_executor/models/decoder_layer.py:38-91](). Its `forward()` method handles execution timers, residual connections, and YOCO boundary compaction [deepinfer/model_executor/models/decoder_layer.py:97-144]().

Sources: [deepinfer/model_executor/models/deepseek.py:1-525](), [deepinfer/model_executor/models/decoder_layer.py:1-239]()

---

# Page: Attention: MLA, Sparse Indexing and SWA

# Attention: MLA, Sparse Indexing and SWA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layers/attention_backend.py](deepinfer/model_executor/layers/attention_backend.py)
- [deepinfer/model_executor/layers/rotary_embedding.py](deepinfer/model_executor/layers/rotary_embedding.py)
- [deepinfer/model_executor/layers/tilelang_ops/asc/candidate_blocks.py](deepinfer/model_executor/layers/tilelang_ops/asc/candidate_blocks.py)
- [deepinfer/model_executor/layers/tilelang_ops/asc/compress.py](deepinfer/model_executor/layers/tilelang_ops/asc/compress.py)

</details>



## Purpose and Scope
This page details the implementation of Multi-head Latent Attention (MLA), sparse indexing via MQA candidate-block selection, Sliding Window Attention (SWA), and rotary positional embeddings (RoPE) within DeepInfer's v4 model executor. It covers the runtime classes, compression pipelines, TileLang acceleration kernels, and backend attention primitives.

---

## 1. Multi-head Latent Attention (MLA) Architecture & Runtime
MLA reduces key-value memory overhead by compressing KV states into a low-rank latent space while retaining full query expressivity through decoupled query/key-value paths.

The core parameter containers and runtime layers are defined across `mla_attn.py` and `attn.py`:
- `ColumnParallelLora`: Implements the low-rank projection `x -> A -> (norm) -> B` for query and key-value projections `[deepinfer/model_executor/models/v4_modules/mla_attn.py:26-62]()`.
- `V4AttentionBase`: Handles shared projection weights, RMSNorm initialization, rotary embeddings, and FlashMLA head dimension configurations `[deepinfer/model_executor/models/v4_modules/attn.py:65-103]()`.
- `LoraRopeCompressFlashMHAAutoRecomp`: The primary v4 attention container holding all layers for MLA, compressed KV, and sparse indexing `[deepinfer/model_executor/models/v4_modules/mla_attn.py:156-191]()`.

Title: MLA Projection and Attention Pipeline
```mermaid
graph TD
    InputTensor --> V4AttentionBase
    V4AttentionBase --> ColumnParallelLoraWq["ColumnParallelLora (Wq)"]
    V4AttentionBase --> SoftmaxAPEGatedColumnParallelLoraWkv["SoftmaxAPEGatedColumnParallelLora (Wkv)"]
    ColumnParallelLoraWq --> RMSNormAndRotaryEmb["RMSNorm & RotaryEmb"]
    SoftmaxAPEGatedColumnParallelLoraWkv --> Compressor
    Compressor --> StoreKVCacheFlashMLA["Store KV Cache / FlashMLA"]
```
*Figure 1: MLA Projection and Attention Pipeline bridging natural language flow to code entities.*

Sources: `deepinfer/model_executor/models/v4_modules/attn.py:65-103()`, `deepinfer/model_executor/models/v4_modules/mla_attn.py:26-62()`, `deepinfer/model_executor/models/v4_modules/mla_attn.py:156-191()`

---

## 2. Compressed KV and State Management
Compressed KV mechanisms (C1/C2 ratios) reduce active memory consumption during prefill and decode stages. The `Compressor` module handles gated low-rank compression and updates state caches.

- `Compressor`: Computes pre-RoPE compressed KV and writes post-RoPE values into the main KV cache `[deepinfer/model_executor/models/v4_modules/compress.py:56-68]()`.
- `KProject`: Projects pre-RoPE compressed latents to index-K for sparse retrieval `[deepinfer/model_executor/models/v4_modules/compress.py:32-55]()`.
- `fused_norm_rope_hadamard_cast_store_kvcache`: TileLang fused kernel handling normalization, rotary embedding application, casting, and KV cache storage `[deepinfer/model_executor/models/v4_modules/compress.py:131-167]()`.
- `compress_and_update_state_prefill_tl`: Ascend JIT kernel implementation for prefill state updates and compression ratios `[deepinfer/model_executor/layers/tilelang_ops/asc/compress.py:12-54]()`.

Sources: `deepinfer/model_executor/models/v4_modules/compress.py:32-168()`, `deepinfer/model_executor/layers/tilelang_ops/asc/compress.py:12-54()`

---

## 3. Sparse Indexing and MQA Candidate-Block Selection
Sparse attention limits attention computation to top-k candidate blocks determined by the `MQA` indexer.

- `MQA`: Computes $\text{relu}(Q K^T) \cdot \text{weights}$ logits to drive sparse attention and manages index-K sharing across layers `[deepinfer/model_executor/models/v4_modules/index_attn.py:56-81]()`.
- `candidate_block_max`: TileLang wrapper calculating maximum token scores per block for candidate block restriction `[deepinfer/model_executor/layers/tilelang_ops/candidate_blocks.py:12-48]()`.
- CUDA / Ascend TileLang Kernels: `candidate_block_max_tl` implemented for CUDA (`[deepinfer/model_executor/layers/tilelang_ops/cuda/candidate_blocks.py:16-124]()`) and Ascend NPU (`[deepinfer/model_executor/layers/tilelang_ops/asc/candidate_blocks.py:9-40]()`).

Title: Sparse Indexing and MQA Candidate-Block Selection Data Flow
```mermaid
graph TD
    QueryTensor --> MQA["MQA (index_attn.py)"]
    CompressedKV --> KProject["KProject (compress.py)"]
    MQA --> LogitsComputation["Logits computation relu(q@k)*w"]
    LogitsComputation --> CandidateBlockMax["candidate_block_max (candidate_blocks.py)"]
    CandidateBlockMax --> CUDAKernel["candidate_block_max_tl (cuda/ascend)"]
    CUDAKernel --> TopKBlockIndicesSelection["Top-K Block Indices Selection"]
```
*Figure 2: Sparse Indexing and MQA Candidate-Block Selection Data Flow.*

Sources: `deepinfer/model_executor/models/v4_modules/index_attn.py:56-81()`, `deepinfer/model_executor/layers/tilelang_ops/candidate_blocks.py:12-48()`, `deepinfer/model_executor/layers/tilelang_ops/cuda/candidate_blocks.py:16-124()`, `deepinfer/model_executor/layers/tilelang_ops/asc/candidate_blocks.py:9-40()`

---

## 4. Attention Backend and FlashMLA Integration
DeepInfer routes sparse and dense attention workloads through specialized backends in `attention_backend.py`, interfacing directly with `flash_mla` primitives.

- `prefill_attn_varlen_sparse`: Executes variable-length sparse prefill attention via `flash_mla_sparse_fwd` or fused norms `[deepinfer/model_executor/layers/attention_backend.py:26-74]()`.
- `decode_mla_mqa_sparse`: Executes sparse decode attention over paged FP8 KV caches via `flash_mla_with_kvcache` `[deepinfer/model_executor/layers/attention_backend.py:77-146]()`.
- `_pad_attention_heads`: Pads attention head counts to match FlashMLA alignment requirements (64 or 128) `[deepinfer/model_executor/layers/attention_backend.py:8-24]()`.

Sources: `deepinfer/model_executor/layers/attention_backend.py:8-147()`

---

## 5. Rotary Position Embeddings (RoPE) and YaRN Scaling
Positional embeddings are managed through `RotaryEmbedding` classes supporting standard and YaRN scaling configurations.

- `RotaryEmbedding`: Computes frequency caches and applies in-place rotary transformations via `apply_rotary` `[deepinfer/model_executor/layers/rotary_embedding.py:44-107]()`.
- `YaRNScalingRotaryEmbedding`: Extends rotary embeddings with YaRN interpolation parameters for extended context lengths `[deepinfer/model_executor/layers/rotary_embedding.py:153-183]()`.
- `build_rotary_emb`: Factory function instantiating `CustomRotaryEmbedding` or `RotaryEmbeddingYarn` variants `[deepinfer/model_executor/models/v4_modules/rope.py:42-53]()`.

Sources: `deepinfer/model_executor/layers/rotary_embedding.py:44-107()`, `deepinfer/model_executor/layers/rotary_embedding.py:153-183()`, `deepinfer/model_executor/models/v4_modules/rope.py:42-53()`

---

# Page: MoE, MLP and Cross-Layer Modules

# MoE, MLP and Cross-Layer Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layer_utils.py](deepinfer/model_executor/layer_utils.py)
- [deepinfer/model_executor/layers/layernorm.py](deepinfer/model_executor/layers/layernorm.py)
- [deepinfer/model_executor/layers/linear.py](deepinfer/model_executor/layers/linear.py)

</details>



## Purpose and Scope

This page documents the internal architecture and runtime execution of DeepSeek V4’s Mixture of Experts (MoE), Multi-Layer Perceptron (MLP), Hyper-Connection (`hc`), PolyNorm (`mhc`), Cross-Layer sharing modules, and foundational layers (`RMSNorm`, `ReplicatedLinear`, utility iterators). These components form the computational backbone of DeepInfer's model executor, interfacing directly with DeepGEMM, DeepEP, and TileLang primitives.

Sources:
- `deepinfer/model_executor/models/v4_modules/hc.py:1-164` []()
- `deepinfer/model_executor/models/v4_modules/mlp.py:1-179` []()
- `deepinfer/model_executor/models/v4_modules/cross_layer.py:1-110` []()
- `deepinfer/model_executor/layers/layernorm.py:14-63` []()
- `deepinfer/model_executor/layers/linear.py:36-182` []()
- `deepinfer/model_executor/layer_utils.py:6-16` []()

---

## 1. Mixture of Experts (MoE) Modules & Routing

DeepSeek MoE combines routed experts, shared experts, and load-balancing compensation mechanisms (`noaux_tc`). Expert sizing is strictly governed by counting semantics across Expert Parallel (EP) ranks.

### Expert Counting Semantics

Expert counts follow four distinct tiers defined in `moe.py`:
- **Logical (`n_logical_routed_experts`)**: The logical pool of routed experts specified by `cfg.moe.n_routed_experts` []().
- **Extra (`n_redundant_experts`)**: Additional padding experts added to satisfy divisibility constraints across EP ranks, computed by `_configure_moe_redundancy` []().
- **Physical**: Logical plus extra experts, guaranteeing divisibility by `ep_size` []().
- **Local**: Physical experts per GPU rank (`n_local_routed_experts = physical // ep_size`) [].

### Core Classes

- `TopKGate`: Implements the `sqrtsoftplus` scoring function and `noaux_tc` top-k routing with text/vision correction biases (`e_score_correction_bias`, `e_score_correction_bias_vl`) [].
- `ReplicatedSharedExpert`: Concatenates shared experts along the hidden dimension without sharding across EP ranks [].
- `FusedExperts`: Parameter container housing the routed linear weights (`ParallelRoutedLinear`), shared experts, and `TopKGate` [].
- `DeepseekMoE`: Runtime orchestrator managing dispatch, EPLB-aware expert selection, and grouped GEMM execution [].

### Weight Repacking and Grouped GEMM

Weights are transformed from HuggingFace layouts into packed FP8/FP4 and Mega-MoE formats using `process_moe_weight` and `_convert_mega_moe_weight` []. Grouped computations are dispatched via `_grouped_gemm`, targeting either `deep_gemm.m_grouped_fp8_fp4_gemm_nt_contiguous` or `deep_gemm.m_grouped_bf16_gemm_nt_contiguous` [].

### Diagram: MoE Execution & Grouped GEMM Pipeline

```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] --> |"Token Hidden States"| CodeEntitySpace["CodeEntitySpace"]
    
    CodeEntitySpace --> A["TopKGate.__call__" / moe.py]
    A --> B["sqrtsoftplus Scoring & noaux_tc Selection" / moe.py]
    B --> C["DeepseekMoE" / mlp.py]
    C --> D["_grouped_gemm" / mlp.py]
    D --> E["deep_gemm.m_grouped_fp8_fp4_gemm_nt_contiguous" / deep_gemm]
    D --> F["deep_gemm.m_grouped_bf16_gemm_nt_contiguous" / deep_gemm]
    E --> G["Combined Expert Output" / moe.py]
    F --> G
```
*Figure 1: MoE routing and grouped GEMM execution flow.*

Sources:
- `deepinfer/model_executor/models/v4_modules/moe.py:1-113` []()
- `deepinfer/model_executor/models/v4_modules/mlp.py:41-179` []()
- `deepinfer/model_executor/model_loader.py:83-107` []()

---

## 2. Hyper-Connection (`hc`) and PolyNorm (`mhc`) Framework

DeepSeek V4 introduces Hyper-Connection (`hc`) architectures to mix residual trunks across sub-layers, alongside PolyNorm (`mhc`) fused operations.

### HCLayerMixin

`HCLayerMixin` expands the residual trunk into `hc_mult` paths (`[n, hc_mult, hidden_size]`) []. Before each sub-layer (attention or FFN), the trunk is mixed into the sub-layer input (`attn_norm_forward` / `ffn_norm_forward`), and the output is written back via lazy post-data structures (`HCLazyPostData`) [].

### PolyNorm and Fused Inference (`mhc_ops.py` & `mhc_modeling.py`)

- `mhc_pre_big_fuse`: Fused inference path executing prenorm GEMM, reduction/RMSNorm, split mixes, Sinkhorn normalization, and mix application in a single compiled pass (`mhc_pre_big_fuse_fwd`) [].
- `mhc_head`: Final language model head processor combining `mhc_pre_norm_fn`, `mhc_head_compute_mix`, and `mhc_pre_apply_mix` [].
- `sinkhorn_normalize`: Applies iterative Sinkhorn-Knopp normalization using `mhc_sinkhorn_fwd` [].

### Diagram: Hyper-Connection & PolyNorm Pipeline

```mermaid
graph TD
    NaturalLanguageSpaceHC["NaturalLanguageSpace"] --> |"Residual Trunk States"| CodeEntitySpaceHC["CodeEntitySpace"]
    
    CodeEntitySpaceHC --> H["HCLayerMixin.attn_norm_forward" / hc.py]
    H --> I["mhc_pre_norm_fn" / mhc_ops.py]
    I --> J["mhc_prenorm_gemm & tf32_hc_prenorm_gemm" / mhc_ops.py]
    J --> K["mhc_pre_big_fuse" / mhc_modeling.py]
    K --> L["mhc_pre_big_fuse_fwd" / tile_kernels]
    L --> M["sinkhorn_normalize" / mhc_ops.py]
    M --> N["HCLazyPostData / hc_post" / hc.py]
```
*Figure 2: Hyper-Connection and PolyNorm execution pipeline.*

Sources:
- `deepinfer/model_executor/models/v4_modules/hc.py:1-164` []()
- `deepinfer/model_executor/models/v4_modules/mhc_modeling.py:1-143` []()
- `deepinfer/model_executor/models/v4_modules/mhc_ops.py:1-149` []()

---

## 3. Cross-Layer Sharing Topology

Cross-Layer sharing optimizes memory usage by sharing KV caches, index states, and candidate blocks across model layers.

### SharedLayerTopology

`SharedLayerTopology` parses and validates sharing configurations (`layer_index_module_map`, `layer_index_k_map`, `layer_kv_map`, and `layer_candidate_source_map`) at model initialization [].

### Validation Rules

`_validate` enforces strict topological invariants:
- Segment Granularity Chain: `index-topk ⊆ index-K ⊆ KV` (finer segments must fall completely within coarser segments) [].
- Contiguity: Unrelated sandwich layers cannot interrupt sharing segments [].
- Candidate Blocks: Monotonically non-decreasing candidate source layers [].

Sources:
- `deepinfer/model_executor/models/v4_modules/cross_layer.py:1-110` []()
- `deepinfer/hugging_face/config.py:62-86` []()

---

## 4. Basic Linear, Normalization and Layer Utility Modules

DeepInfer model modules rely on optimized linear layers, normalization primitives, and module iteration utilities.

### Linear Layers
- `ReplicatedLinear`: Replicates standard linear projections across tensor parallel ranks, handling `bfloat16` and FP8 scales with layout conversion []. It allocates aligned outputs via `_allocate_output` and executes GEMMs via `apply_weight_bf16` and `apply_weight_fp8` [].
- `ParallelRoutedLinear`: Shards expert projection weights across Expert Parallel ranks.

### Normalization and Casting
- `RMSNorm`: Implements root mean square normalization (`x -> w * x / sqrt(E[x^2] + eps)`) with optional FP8 casting support (`get_fp8_cast_params`) [] and `deep_gemm` integration.

### Module Iterators
- `iter_runtime_attn_modules`: Traverses attention module lists while excluding or adjusting for language model head indices (`n_main_layers`) to yield valid runtime layer identifiers [].

Sources:
- `deepinfer/model_executor/layers/layernorm.py:14-63` []()
- `deepinfer/model_executor/layers/linear.py:17-182` []()
- `deepinfer/model_executor/layer_utils.py:6-16` []()

---

# Page: Engram Memory Subsystem

# Engram Memory Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/engine/zos.cpp](csrc/engine/zos.cpp)
- [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py](deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py)

</details>



## Purpose and Scope
The Engram memory subsystem provides efficient sparse n-gram retrieval and fusion for DeepSeek models within DeepInfer. It maps raw token sequences to compressed vocabularies, hashes n-gram windows, fetches sharded embeddings across ranks via dedicated engram parallel groups, applies fused KV projections, and gates the results into model hidden states. This page details the vocabulary compression metadata, parameter containers, runtime execution modules, and the Zero-Overhead Scheduling (ZOS) token gathering and input preparation pipelines optimized for both CUDA and Ascend NPU hardware platforms.

---

## 1. Vocabulary Compression and Metadata Layout

The subsystem begins by normalizing and compressing the model's tokenizer vocabulary. `CompressedVocabulary` builds an original-to-compressed token mapping on the CPU, preserving special tokens and handling raw byte pieces for invalid UTF-8 sequences [deepinfer/model_executor/models/v4_modules/engram_metadata.py:16-57](). 

Static layout parameters and per-layer hash tensors are managed by `EngramLayout` and `NgramHashMapping` [deepinfer/model_executor/models/v4_modules/engram_metadata.py:58-116](). `EngramLayout` computes prime-sized hash tables across heads and ngram sizes using `sympy.nextprime`, ensuring prime allocations do not collide [deepinfer/model_executor/models/v4_modules/engram_metadata.py:68-96](). `NgramHashMapping` generates per-layer random multipliers and offset tensors consumed by the execution kernels [deepinfer/model_executor/models/v4_modules/engram_metadata.py:98-116]().

```mermaid
graph TD
    CV["CompressedVocabulary"] -->|old2new mapping| CT["CompressedTokenizer"]
    EL["EngramLayout"] -->|prime sizes & dims| NHM["NgramHashMapping"]
    NHM -->|ngram_multipliers & offsets| Ker["EngramKernels"]

    subgraph DataSpace
        CV
        EL
        NHM
    end
```
*Sources: [deepinfer/model_executor/models/v4_modules/engram_metadata.py:16-116]()*

---

## 2. Parameter Sharding and Embedding Containers

Inference-only parameter containers define the sharded weights for the engram embeddings. `NgramEmbeddingParameters` calculates head vocabularies, table alignments, and per-rank slice boundaries based on `PG.engram_parallel_group()` size [deepinfer/model_executor/models/v4_modules/engram_parameters.py:16-41](). Rows are padded to satisfy parallel alignment constraints (`math.lcm(256, engram_parallel_size)`) [deepinfer/model_executor/models/v4_modules/engram_parameters.py:27-30]().

`EngramEmbedding` preserves Hugging Face parameter structures while preparing replicated linear projections for key-value projections (`fused_kv_projection`) and scaling weights (`weight_hidden`, `weight_embed`) [deepinfer/model_executor/models/v4_modules/engram_parameters.py:43-64](). The builder class `V41Builder` instantiates these components during model construction [deepinfer/model_executor/models/v4_modules/builder.py:58-72]().

```mermaid
graph TD
    V4B["V41Builder"] -->|builds| EE["EngramEmbedding"]
    EE -->|instantiates| NEP["NgramEmbeddingParameters"]
    NEP -->|shards across| EPG["PG.engram_parallel_group"]
    EE -->|projections| RL["ReplicatedLinear"]

    subgraph CodeSpace
        V4B
        EE
        NEP
        RL
    end
```
*Sources: [deepinfer/model_executor/models/v4_modules/builder.py:58-72](), [deepinfer/model_executor/models/v4_modules/engram_parameters.py:16-64]()*

---

## 3. Runtime Engram Execution and Gating

At runtime, `CompressedTokenizer` acts as a global singleton providing CPU/GPU lookup tables and single-pass sequence encoding via `encode_compressed` [deepinfer/model_executor/models/v4_modules/engram.py:35-67](). 

`NgramEmbedding` handles shard-level weight storage and scale factor gathering (`gather_sf`) for FP8 quantization formats using `_pack_ue8m0_to_int` [deepinfer/model_executor/models/v4_modules/engram.py:69-106](). `Engram` coordinates the forward pass by hashing n-grams, gathering sharded sparse embeddings across ranks, projecting through `ReplicatedLinear`, and applying the fused gate mechanism `engram_gate_fwd` [deepinfer/model_executor/models/v4_modules/engram.py:107-158]().

```mermaid
graph TD
    CT["CompressedTokenizer.encode"] -->|compressed IDs| ENG["Engram.forward"]
    ENG -->|embed_hook| NE["NgramEmbedding"]
    NE -->|sharded fetch| DGB["EngramBuffer"]
    ENG -->|fused_kv_projection| RL["ReplicatedLinear"]
    ENG -->|gate fusion| TGF["tile_kernels.engram.engram_gate_fwd"]

    subgraph CodeSpace
        CT
        ENG
        NE
        RL
        TGF
    end
```
*Sources: [deepinfer/model_executor/models/v4_modules/engram.py:35-158]()*

---

## 4. Engram Token Gathering and ZOS Preparation

Zero-Overhead Scheduling (ZOS) token gathering and input preparation coordinate high-throughput execution by dispatching batched CPU extraction into pinned tensors and executing hardware-accelerated token gathering kernels.

The underlying C++ module `csrc/engine/zos.cpp` implements `prepare_token_inputs` and `prepare_zos_inputs`, which construct `PreparedTokenInputs` containing `input_ids`, `fresh_input_ids`, `ngram_token_ids`, `win_compressed`, and `curr_fresh` based on sequence remapping and lookup tables [csrc/engine/zos.cpp:14-138]().

On the Python side, `prepare_decode_inputs_zos` in `deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py` consumes these structures via `prepare_decode_zos_inputs` and packages them into `DecodeInputsZOS` and `CommonDecodeBuffersZOS` [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py:39-110](). Zero-copy tensor reuse across CUDA graph captures is managed via helper routines such as `get_or_create_stacked` [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py:120-159]().

```mermaid
graph TD
    CPP["prepare_zos_inputs"] -->|pinned tensors| PY["prepare_decode_inputs_zos"]
    PY -->|DecodeInputsZOS| BUF["CommonDecodeBuffersZOS"]
    BUF -->|stacked buffers| KERNEL["gather_engram_tokens_zos"]

    subgraph CodeSpace
        CPP["csrc/engine/zos.cpp"]
        PY["prepare_tensor_input_zos.py"]
        KERNEL["gather_engram_tokens_zos"]
    end
```
*Sources: [csrc/engine/zos.cpp:14-138](), [deepinfer/model_executor/input_metadata/prepare_tensor_input_zos.py:39-170]()*

---

## 5. ZOS Token Gathering TileLang Kernels

`gather_engram_tokens_zos` provides the Python dispatcher for the TileLang kernel `gather_engram_tokens_zos_tl`, branching logic between fresh tokens and previously sampled or predicted tokens based on sequence remapping (`remap`) and lookback indices (`max_ngram_size`) [deepinfer/model_executor/layers/tilelang_ops/gather_engram_tokens_zos.py:10-56](). A CPU reference implementation `gather_engram_tokens_zos_ref` is provided for correctness testing and verification [deepinfer/model_executor/layers/tilelang_ops/gather_engram_tokens_zos.py:58-117]().

The kernel implementation features platform-specific backends:
- **CUDA Backend**: Implemented via `@tilelang.jit` with warp specialization disabled, iterating over query lengths and ngram lookbacks using parallel threads [deepinfer/model_executor/layers/tilelang_ops/cuda/gather_engram_tokens_zos.py:7-76]().
- **Ascend NPU Backend**: Optimized for small `max_seqlen_q` decode paths using block-row persistence (`BR = 8`), staged user buffer allocations (`win_ub`, `tok_ub`), and SIMT vector execution (`T.SimtVF`) to minimize global memory access [deepinfer/model_executor/layers/tilelang_ops/asc/gather_engram_tokens_zos.py:29-142]().

```mermaid
graph TD
    GET["gather_engram_tokens_zos"] -->|dispatches| TL["gather_engram_tokens_zos_tl"]
    TL -->|CUDA JIT| CUD["deepinfer/model_executor/layers/tilelang_ops/cuda/gather_engram_tokens_zos.py"]
    TL -->|Ascend JIT| ASC["deepinfer/model_executor/layers/tilelang_ops/asc/gather_engram_tokens_zos.py"]
    GET -->|CPU ref| REF["gather_engram_tokens_zos_ref"]

    subgraph CodeSpace
        GET
        TL
        CUD
        ASC
        REF
    end
```
*Sources: [deepinfer/model_executor/layers/tilelang_ops/gather_engram_tokens_zos.py:10-117](), [deepinfer/model_executor/layers/tilelang_ops/cuda/gather_engram_tokens_zos.py:7-76](), [deepinfer/model_executor/layers/tilelang_ops/asc/gather_engram_tokens_zos.py:29-142]()*

---

# Page: Speculative Decoding: MTP and DFlash

# Speculative Decoding: MTP and DFlash

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/engine/mtp_varlen.hpp](csrc/engine/mtp_varlen.hpp)
- [deepinfer/model_executor/input_metadata/dflash.py](deepinfer/model_executor/input_metadata/dflash.py)
- [deepinfer/model_executor/layers/mtp_info_pool.py](deepinfer/model_executor/layers/mtp_info_pool.py)

</details>



This page documents the implementation of Multi-Token Prediction (MTP) and DFlash speculative decoding inside DeepInfer. It details the draft model architecture, the `MTPInfoPool` state store, variable-length sequence scheduling (`MTPVarlen` and runtime estimators), TileLang-accelerated fused kernels (such as the confidence head and input copy operations), and confidence-rate-driven scheduling logic.

---

## 1. DFlash and MTP Draft Model Architecture

The speculative decoding infrastructure uses the `DFlash` module to propose multiple subsequent tokens concurrently, validating layers against specialized head configurations and maintaining projection weights and hidden state configurations.

```mermaid
graph TD
    Title["Natural Language Space to Code Entity Space: DFlash Architecture"]
    DFlashDraftModel["DFlashDraftModel"] --> DFlash["DFlash (deepinfer/model_executor/models/mtp/dflash.py:82)"]
    DFlash --> DFlashDecoderLayer["DFlashDecoderLayer (deepinfer/model_executor/models/decoder_layer.py)"]
    DFlashDecoderLayer --> ConfidenceHead["ConfidenceHead (deepinfer/model_executor/models/mtp/dflash.py:46)"]
    ConfidenceHead --> confidence_head_fused["confidence_head_fused (deepinfer/model_executor/layers/tilelang_ops/dflash.py:10)"]
```

### Architecture Details
- **`DFlash`**: Initialized with model parameters and configuration [deepinfer/model_executor/models/mtp/dflash.py:82-89], it extracts prediction layers matching configured next-n parameters [deepinfer/model_executor/models/mtp/dflash.py:109-110].
- **`ConfidenceHead`**: Evaluates hidden representations combined with optional markov embeddings using a temperature-scaled linear transformation [deepinfer/model_executor/models/mtp/dflash.py:46-80].
- **Metadata Mixin (`DFlashMetadataMixin`)**: Manages fixed-stride metadata and builds DFlash input tensors for draft token attention via `build_dflash_input` [deepinfer/model_executor/input_metadata/dflash.py:27-84].

Sources:
- `deepinfer/model_executor/models/mtp/dflash.py:38-158`
- `deepinfer/model_executor/input_metadata/dflash.py:27-84`
- `deepinfer/model_executor/layers/tilelang_ops/dflash.py:10-155`

---

## 2. MTP Information Pool (`MTPInfoPool`)

The `MTPInfoPool` class manages global stable GPU storage for proposal token IDs, log probabilities, top-k log probability indices, and confidence rates indexed by scheduler slots [deepinfer/model_executor/layers/mtp_info_pool.py:14-23].

- **Slot Allocation**: Slot `0` is reserved for padding, while all other slots store one row per MTP proposal [deepinfer/model_executor/layers/mtp_info_pool.py:14-23].
- **State Buffer Storage**: The `store` method uses `store_mtp_info` to record batched MTP predictions into assigned scheduler slots while skipping padding indices [deepinfer/model_executor/layers/mtp_info_pool.py:54-79].

Sources:
- `deepinfer/model_executor/layers/mtp_info_pool.py:1-79`

---

## 3. Confidence Heads and Fused TileLang Kernels

The confidence head operation fuses concatenation, matrix-vector multiplication (GEMV), and a numerically stable temperature-scaled sigmoid function (`sigmoid(z / temp)`).

- **PyTorch Reference**: `confidence_head_fused_ref` computes uncompressed feature concatenation and applies floating-point scaling [deepinfer/model_executor/layers/tilelang_ops/dflash.py:54-74].
- **CUDA TileLang Kernel**: Implements pipelined sub-block GEMVs for embedded dimensions and optional markov features [deepinfer/model_executor/layers/tilelang_ops/cuda/dflash.py:12-72].
- **Ascend TileLang Kernel**: Vector-core optimized implementation using SIMD intrinsic loops and vector float conversions [deepinfer/model_executor/layers/tilelang_ops/asc/dflash.py:14-96].

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/dflash.py:10-74`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/dflash.py:12-72`
- `deepinfer/model_executor/layers/tilelang_ops/asc/dflash.py:14-96`

---

## 4. MTP Varlen Scheduling and Runtime Estimators

Dynamic adjustment of decode step timing and query sequence lengths is handled by runtime estimators and the `MTPVarlen` class in C++ [csrc/engine/mtp_varlen.hpp:20-179].

```mermaid
graph TD
    Title["Natural Language Space to Code Entity Space: MTP Varlen Scheduling"]
    RuntimeEstimator["RuntimeEstimator"] --> SamplerRuntimeEstimator["SamplerRuntimeEstimator (csrc/engine/mtp_varlen.hpp:20)"]
    RuntimeEstimator --> ForwardRuntimeEstimator["ForwardRuntimeEstimator (csrc/engine/mtp_varlen.hpp:48)"]
    SamplerRuntimeEstimator --> MTPVarlen["MTPVarlen (csrc/engine/mtp_varlen.hpp:133)"]
    ForwardRuntimeEstimator --> MTPVarlen
    MTPVarlen --> schedule["schedule (csrc/engine/mtp_varlen.hpp:150)"]
```

### Estimator and Scheduler Logic
- **`SamplerRuntimeEstimator`**: Maintains a sliding window of median samples to dynamically track and adapt the sampler component latency [csrc/engine/mtp_varlen.hpp:20-42].
- **`ForwardRuntimeEstimator`**: Fits a slope parameter (`slope_ms`) over recent forward steps grouped by graph size using dual multiset median trackers [csrc/engine/mtp_varlen.hpp:48-131].
- **`MTPVarlen`**: Encapsulates decode performance curves (`_decode_perf_curve`), runtime updates, and sequence scheduling logic based on confidence rates across multi-token steps [csrc/engine/mtp_varlen.hpp:133-179].

Sources:
- `csrc/engine/mtp_varlen.hpp:20-179`

---

## 5. Input Copy and Variable-Length Sequence Scheduling

Speculative decoding graphs require fast updates to per-request decoding inputs between execution steps without host-device synchronization overhead.

- **`copy_dflash_decode_input`**: Fills destination rows `[0, src_req_cnt)` from live source inputs and remaining rows from padding buffers in a single kernel invocation [deepinfer/model_executor/layers/tilelang_ops/dflash_copy.py:34-62].
- **`compute_seqlens_q_by_confidence_rates_tl`**: Computes cumulative acceptance probabilities across MTP steps and dynamically schedules query lengths (`seqlens_q`) based on confidence thresholds [deepinfer/model_executor/layers/tilelang_ops/asc/schedule_mtp_varlen.py:16-121].

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/dflash_copy.py:34-62`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/dflash_copy.py:13-82`
- `deepinfer/model_executor/layers/tilelang_ops/asc/dflash_copy.py:15-121`
- `deepinfer/model_executor/layers/tilelang_ops/asc/schedule_mtp_varlen.py:16-121`

---

## 6. Storing MTP Proposal Metadata

Once proposal sampling completes, metadata must be written back to the shared pools.

- **`store_mtp_info`**: Validates slot availability (skipping writes to slot `0`) and dispatches writes for token IDs, log probabilities, and confidence metrics [deepinfer/model_executor/layers/tilelang_ops/store_mtp_info.py:10-77].
- **CUDA Backend**: Binds threads across vocabulary chunks to copy continuous tensor slices into global memory pools [deepinfer/model_executor/layers/tilelang_ops/cuda/store_mtp_info.py:13-59].
- **Ascend Backend**: Employs vector-core persistent iteration over request, step, and vocabulary chunks utilizing unified buffer versioning [deepinfer/model_executor/layers/tilelang_ops/asc/store_mtp_info.py:9-67].

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/store_mtp_info.py:10-77`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/store_mtp_info.py:13-59`
- `deepinfer/model_executor/layers/tilelang_ops/asc/store_mtp_info.py:9-67`

---

# Page: Vision-Language Support

# Vision-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/hugging_face/processor.py](deepinfer/hugging_face/processor.py)
- [deepinfer/hugging_face/tokenizer.py](deepinfer/hugging_face/tokenizer.py)

</details>



## Purpose and Scope

This page documents the Vision-Language (VL) inference architecture in DeepInfer, spanning from host-side multimodal processing (`deepinfer/ve/`), HuggingFace configuration factories (`deepinfer/hugging_face/processor.py`) [deepinfer/hugging_face/processor.py:1-66](), release token policies (`deepinfer/hugging_face/tokenizer.py`) [deepinfer/hugging_face/tokenizer.py:1-121](), and prompt rewriting to the model-executor level integration (`deepseek_vl`) [deepinfer/model_executor/models/deepseek_vl.py](), vision encoder (`vit.py`), alignment/projection modules (`vl_aligner.py`), and high-performance TileLang image/embedding kernels (`deepinfer/model_executor/layers/tilelang_ops/`). 

DeepInfer supports multimodal inference through asynchronous worker processes that preprocess image bytes, dynamic geometry resolution [deepinfer/ve/processor/image_processor.py](), chunk-based KV-cache splitting [deepinfer/ve/prepare_tensor_input_vl.py](), and customized TileLang/CUDA kernels for in-place token embedding replacement and pad-to-patch normalization.

---

## 1. Multimodal Architecture Overview & Data Flow

The multimodal pipeline splits execution responsibilities across three main boundaries:
1. **Engine/API Worker Level (`deepinfer/ve/multimodal_processor.py`, `deepinfer/hugging_face/processor.py`)**: Intercepts requests containing image inputs, parses HF configuration parameters for image geometry, maps image token placeholders into expanded token sequences (`overwrite_prompt`), and dispatches pixel tasks to background multiprocess workers [deepinfer/hugging_face/processor.py:19-43]().
2. **Input Preparation & Chunk Slicing (`deepinfer/ve/prepare_tensor_input_vl.py`)**: Chunks metadata during prefill boundaries (`_chunk_mm_metadata`), managing prefix cache hits where image segments are already resident in KV cache.
3. **Model Executor (`deepseek_vl.py`, `vl_aligner.py`, `vit.py`)**: Reconstructs patches from raw HWC bytes on-device via `rgb_pad_to_patches`, passes patches through the Vision Transformer, downsamples and aligns features via `VisionLanguageInstructTuner`, and injects multimodal embeddings into token embedding spaces.

```mermaid
graph TD
    A["UserPrompt[ImageBytes+TokenIDs]"] --> B["MultimodalProcessor.overwrite_prompt"]
    B --> C["SegmentInput & Expanded Token IDs"]
    C --> D["Engine Scheduler & KV Cache Manager"]
    D --> E["prepare_input_metadata_vl"]
    E --> F["_chunk_mm_metadata (Per-Chunk Slicing)"]
    F --> G["DeepseekVLForCausalLM.forward"]
    G --> H["VisionLanguageInstructTuner"]
    H --> I["rgb_pad_to_patches (TileLang/CUDA)"]
    I --> J["VisionTransformer (ViT)"]
    J --> K["BatchDownsample & Aligner Layers"]
    K --> L["replace_input_embeds (In-Place Injection)"]
    L --> M["DeepseekForCausalLM Decoder Layers"]

    subsource1["Sources: deepinfer/ve/multimodal_processor.py, deepinfer/ve/prepare_tensor_input_vl.py, deepinfer/model_executor/models/deepseek_vl.py, deepinfer/hugging_face/processor.py"]
    style subsource1 fill:none,stroke:none
```

Sources: `deepinfer/ve/multimodal_processor.py`, `deepinfer/ve/prepare_tensor_input_vl.py`, `deepinfer/model_executor/models/deepseek_vl.py`, `deepinfer/hugging_face/processor.py`

---

## 2. Host-Side Preprocessing and Prompt Overwriting

Host-side preprocessing relies on configuration loaders and token policy application modules. The function `load_processor_config` in `deepinfer/hugging_face/processor.py` extracts required HF image geometry settings (`patch_size`, `downsample_ratio`, `max_image_tokens`, `min_pixels`, `max_wh_ratio`, and `image_token_id`) from `config.json` for `deepseek_v41` models, attaching RGB normalization constants (`mean=(0.5, 0.5, 0.5)`, `std=(0.5, 0.5, 0.5)`) [deepinfer/hugging_face/processor.py:19-43](). `build_mm_processor` then instantiates `MMProcessor` using `ImageProcessorAnyRes` and `TextTokenProcessor` [deepinfer/hugging_face/processor.py:46-66]().

Tokenizer configuration and span registration are handled by `deepinfer/hugging_face/tokenizer.py`. `_apply_release_fixups` validates and pins BOS behavior (ID 0), EOS behavior (ID 1), PAD behavior (ID 2 using `<｜▁pad▁｜>`), and registers multimodal span tokens at IDs `129280` through `129300` as required by the runtime layout [deepinfer/hugging_face/tokenizer.py:33-74]().

When an inference request arrives with raw image sizes and bytes, `MultimodalProcessor.overwrite_prompt` replaces single image placeholder token IDs with a structured sequence of format tokens: `mm_image_token` followed by N `mm_image_pad_token` instances corresponding to estimated patch tokens [tests/engine/test_mm_overwrite_prompt.py](), [deepinfer/ve/multimodal_processor.py]().

### Key Data Structures

* **`ImageInput` / `SegmentInput` / `TextLengthInput`**: Represent partitioned segments of the input prompt [deepinfer/ve/processor/common.py]().
* **`ResizedImage`**: Encapsulates CPU contain-resized HWC uint8 pixels [deepinfer/ve/processor/image_processor.py](). Final padding and normalization are deferred to the GPU via `rgb_pad_to_patches`.

```mermaid
classDiagram
    class MultimodalProcessor {
        +ModelConfig mm_config
        +int mm_image_token
        +int mm_image_pad_token
        +overwrite_prompt(token_ids, multi_modal_data) np.ndarray
        +_start_workers(num_workers)
    }

    class MMProcessor {
        +BaseProcessor text_token_processor
        +BaseProcessor image_processor
        +convert_segments_to_tensor_dict(seg) dict
    }

    class ImageTensorLoader {
        -Callable image_tensor_loader
        +load() Any
    }

    class ResizedImage {
        +Tensor pixels
    }

    MultimodalProcessor --> MMProcessor : uses
    MMProcessor --> SegmentInput : processes
    ImageTensorLoader --> ResizedImage : produces

    subsource2["Sources: deepinfer/ve/multimodal_processor.py, deepinfer/ve/processor/mm_processor.py, deepinfer/ve/processor/image_processor.py, deepinfer/hugging_face/processor.py"]
    style subsource2 fill:none,stroke:none
```

Sources: `deepinfer/ve/multimodal_processor.py`, `deepinfer/ve/processor/mm_processor.py`, `deepinfer/ve/processor/image_processor.py`, `deepinfer/hugging_face/processor.py`

---

## 3. Dynamic Image Layout and Anyres Geometry

Image resizing is handled by `deepinfer/ve/processor/image_processor.py`, which computes grid layouts (`ImageLayout`) to ensure multi-patch alignment without exceeding token budgets [deepinfer/ve/processor/image_processor.py]().

```mermaid
graph TD
    A["RawImage[Width,Height]"] --> B["compute_image_layout"]
    B --> C["Check max_wh_ratio & min_pixels"]
    C --> D["Calculate patch_size & downsample_ratio Grid"]
    D --> E["safe_resize / solve_resize_ratio"]
    E --> F["ImageLayout[n_llm_h, n_llm_w, best_width, best_height, n_vit_w, n_vit_h, num_tokens]"]

    subsource3["Sources: deepinfer/ve/processor/image_processor.py"]
    style subsource3 fill:none,stroke:none
```

Sources: `deepinfer/ve/processor/image_processor.py`

---

## 4. Chunk-Based Prefill Metadata Preparation

During chunked prefill (where prompts are split into processing chunks based on KV-cache availability), `prepare_input_metadata_vl` and `_chunk_mm_metadata` slice spatial crops, patch lengths, and raw byte offsets to match the active token chunk interval [deepinfer/ve/prepare_tensor_input_vl.py]().

* **Prefix Cache Splitting**: `_split_cached_prefix` replaces fully cached image segments with equivalent text lengths, omitting redundant tensor computations for cached images [deepinfer/model_executor/models/deepseek_vl.py]().
* **Bisect Slicing**: `_chunk_mm_metadata` uses binary search (`bisect.bisect_right`, `bisect.bisect_left`) to identify the subset of images intersecting the active `[start_idx, end_idx)` token span [deepinfer/ve/prepare_tensor_input_vl.py](), [tests/ve/test_chunk_mm_metadata.py]().

```mermaid
graph TD
    A["SequenceMetadata & Chunk Bounds[start_idx, end_idx]"] --> B["_chunk_mm_metadata"]
    B --> C{"Image Starts Bisect"}
    C -->|No Intersect| D["_drop_image_metadata"]
    C -->|Intersect Found| E["Slice images_spatial_crop & images_input_size"]
    E --> F["Rebase cu_raw_bytes & images_global_attn_pos_id"]
    F --> G["prepare_input_metadata_vl (Batch tensors)"]
    G --> H["InputMetadataV4VL Object"]

    subsource4["Sources: deepinfer/ve/prepare_tensor_input_vl.py, tests/ve/test_chunk_mm_metadata.py"]
    style subsource4 fill:none,stroke:none
```

Sources: `deepinfer/ve/prepare_tensor_input_vl.py`, `tests/ve/test_chunk_mm_metadata.py`

---

## 5. Vision-Language Aligner and Vision Encoder

The model-executor integration is anchored by `VisionLanguageInstructTuner` (`deepinfer/model_executor/models/vision_encoder/vl_aligner.py`) and `VisionTransformer` (`deepinfer/model_executor/models/vision_encoder/vit.py`).

```mermaid
classDiagram
    class VisionLanguageInstructTuner {
        +nn.Module visual_encoder
        +nn.Module aligner
        +float pixel_mean
        +float pixel_std
        +float pad_color
        +int patch_size
        +_encode_images(...) Tensor
        +_merge_image_embeds(...) Tensor
        +forward(...) Tensor
    }

    class VisionTransformer {
        +int patch_size
        +forward(...) Tensor
    }

    class DeepseekVLForCausalLM {
        +VisionLanguageInstructTuner vision_language_tuner
        +multi_modal_mapper(...)
    }

    DeepseekVLForCausalLM --> VisionLanguageInstructTuner : contains
    VisionLanguageInstructTuner --> VisionTransformer : delegates encoder

    subsource5["Sources: deepinfer/model_executor/models/deepseek_vl.py, deepinfer/model_executor/models/vision_encoder/vl_aligner.py, deepinfer/model_executor/models/vision_encoder/vit.py"]
    style subsource5 fill:none,stroke:none
```

Sources: `deepinfer/model_executor/models/deepseek_vl.py`, `deepinfer/model_executor/models/vision_encoder/vl_aligner.py`, `deepinfer/model_executor/models/vision_encoder/vit.py`

### Vision Transformer Execution Flow (`vit.py`)
1. **Patch Flattening**: `PatchEmbedFlatten` projects raw patches into embedding space [deepinfer/model_executor/models/vision_encoder/vit.py:69-77]().
2. **Rotary Embeddings**: `VisionRotaryEmbedding` applies 2D RoPE to queries and keys prior to attention [deepinfer/model_executor/models/vision_encoder/vit.py:79-105]().
3. **Flash Attention**: Utilizes `_flash_attn_fwd` with variable sequence lengths (`cu_seqlens`) [deepinfer/model_executor/models/vision_encoder/vit.py:107-122]().
4. **SwiGLU MLPs**: Fused MLP blocks with configurable expansion ratios [deepinfer/model_executor/models/vision_encoder/vit.py:126-166]().

---

## 6. TileLang Kernel Library for Multimodal Ops

High-performance GPU and Ascend NPU operations for multimodal execution reside under `deepinfer/model_executor/layers/tilelang_ops/` [deepinfer/model_executor/layers/tilelang_ops/image_embed_ops.py]().

* **`rgb_pad_to_patches`**: Converts concatenated HWC uint8 raw bytes into normalized bfloat16 patch tensors (`[total_patches, 3, patch_size, patch_size]`), center-padding images within their grid and applying mean/std normalization [deepinfer/model_executor/layers/tilelang_ops/cuda/image_embed_ops.py](), [deepinfer/model_executor/layers/tilelang_ops/image_embed_ops.py]().
* **`replace_input_embeds`**: Performs in-place replacement of multimodal token IDs with computed image embeddings or special token embeddings (e.g., `<|image_start|>`, `<|image_end|>`, `<|image_newline|>`) [deepinfer/model_executor/layers/tilelang_ops/image_embed_ops.py](), [deepinfer/model_executor/layers/tilelang_ops/cuda/image_embed_ops.py](), [deepinfer/model_executor/layers/tilelang_ops/asc/image_embed_ops.py]().

Sources: `deepinfer/model_executor/layers/tilelang_ops/image_embed_ops.py`, `deepinfer/model_executor/layers/tilelang_ops/cuda/image_embed_ops.py`, `deepinfer/model_executor/layers/tilelang_ops/asc/image_embed_ops.py`, `deepinfer/hugging_face/processor.py`, `deepinfer/hugging_face/tokenizer.py`

---

# Page: TileLang Kernel Library

# TileLang Kernel Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layers/tilelang_ops/__init__.py](deepinfer/model_executor/layers/tilelang_ops/__init__.py)
- [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py](deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py)

</details>



The TileLang Kernel Library located under `deepinfer/model_executor/layers/tilelang_ops` provides a collection of hardware-accelerated, JIT-compiled kernels implemented using TileLang and `tile_kernels`. It supports heterogeneous hardware backends—specifically NVIDIA CUDA and Huawei Ascend NPU—via a dynamic dispatch mechanism that exposes unified Python interfaces to the model execution layers.

Sources: [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1]()

---

## 1. Kernel Dispatch Pattern and Backend Architecture

The kernel library uses a wrapper-and-dispatcher design pattern. High-level model layers import `ops` from `deepinfer.model_executor.layers.tilelang_ops` and invoke functions ending in `_tl`. The dispatcher inspects the active platform configuration and dynamically imports either the `cuda/` or `asc/` backend package, registering all compatible kernel factories into the global namespace.

If a kernel is requested but unavailable on the active backend, the dispatcher raises a `KernelUnavailableError` (subclassing `AttributeError`), which test suites intercept to gracefully skip platform-unsupported tests.

### Dispatch Architecture

```mermaid
graph TD
    ModelLayer["ModelLayer"] -->|Calls ops.xxx_tl| Dispatcher["deepinfer/model_executor/layers/tilelang_ops/ops.py"]
    Dispatcher -->|Reads PLATFORM.tilelang_ops_backend| Selector{Backend}
    Selector -->|cuda| CudaBackend["deepinfer/model_executor/layers/tilelang_ops/cuda/"]
    Selector -->|asc| AscBackend["deepinfer/model_executor/layers/tilelang_ops/asc/"]
    CudaBackend -->|norm_tl| CudaNorm["deepinfer/model_executor/layers/tilelang_ops/cuda/norm.py"]
    AscBackend -->|norm_tl| AscNorm["deepinfer/model_executor/layers/tilelang_ops/asc/norm.py"]
```
*Diagram 1: Dispatch pattern routing model execution requests to hardware-specific backends.*

Sources: [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1](), [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py:1-1]()

---

## 2. Kernel Wrapper and Reference Implementations

Each tilelang operation exposes a high-level PyTorch wrapper (such as `norm`) that performs shape normalization, contiguous tensor layout validation, auxiliary buffer allocation, and invocation of the underlying JIT-compiled `_tl` primitive.

### Wrapper Invocation Flow

```mermaid
graph TD
    PyTorchCall["norm() in deepinfer/model_executor/layers/tilelang_ops/norm.py"] --> Validate["_check_vectorized_strides()"]
    Validate --> Alloc["_alloc_fp8_sf()"]
    Alloc --> JitInvoke["ops.norm_tl() JIT Kernel"]
    JitInvoke -->|CUDA Target| CudaImpl["deepinfer/model_executor/layers/tilelang_ops/cuda/norm.py"]
    JitInvoke -->|Ascend Target| AscImpl["deepinfer/model_executor/layers/tilelang_ops/asc/norm.py"]
```
*Diagram 2: Flow from high-level PyTorch wrapper to hardware-specific JIT kernel execution.*

Sources: [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1](), [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py:1-1]()

---

## 3. Sub-Topics and Child Pages

For detailed implementation specifics, memory layouts, and benchmark tests, refer to the following child pages:

- **KV Cache Index and Paged Cache Kernels**: For details on sequence indexing, sparse attention indexing, and paged KV cache loading and storage, see [KV Cache Index and Paged Cache Kernels](#5.1).
- **Normalization, Quantization and Fused Transforms**: For details on RMSNorm with FP8 casts, scale factor allocation, and fused multi-operation blocks, see [Normalization, Quantization and Fused Transforms](#5.2).
- **Sampling Kernels**: For details on batch-invariant sampling routines, random number generation, and probability reduction kernels, see [Sampling Kernels](#5.3).

Sources: [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1](), [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py:1-1]()

---

# Page: KV Cache Index and Paged Cache Kernels

# KV Cache Index and Paged Cache Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layers/tilelang_ops/__init__.py](deepinfer/model_executor/layers/tilelang_ops/__init__.py)
- [deepinfer/model_executor/layers/tilelang_ops/asc/candidate_blocks.py](deepinfer/model_executor/layers/tilelang_ops/asc/candidate_blocks.py)

</details>



## Purpose and Scope

This page documents the TileLang kernel library implementation for KV cache index generation, sliding window attention (SWA) indexing, index concatenation, paged KV cache loading and storing, Flash MLA utility operations, and DeepSeek V4 decode metadata preparation (`deepinfer/model_executor/layers/tilelang_ops`) [deepinfer/model_executor/layers/tilelang_ops/__init__.py:1-1](). These components form foundational execution primitives that map logical token ranges to physical paged memory blocks across NVIDIA CUDA and Ascend NPU hardware backends.

---

## 1. KV Index Generation Kernels (`get_kv_index` & `swa_index`)

KV index kernels transform per-row logical offsets and lengths into concrete physical token or block addresses. Depending on the attention pattern (causal prefill, causal decode, or sliding window attention), kernels execute distinct address translation paths.

### Core Functions and Implementation

*   `get_kv_ca_index_prefill`: Computes contiguous prefill indices where `block_size == 0` [deepinfer/model_executor/layers/tilelang_ops/get_kv_index.py:24-38]().
*   `get_kv_ca_index_decode`: Performs paged lookup during causal decode using flattened `block_tables` [deepinfer/model_executor/layers/tilelang_ops/get_kv_index.py:60-77]().
*   `get_kv_swa_index_decode`: Computes ring-buffer SWA slot indices within local blocks [deepinfer/model_executor/layers/tilelang_ops/get_kv_index.py:97-112]().
*   `load_kv_index_tl`: The TileLang JIT kernel implementation supporting both CUDA [deepinfer/model_executor/layers/tilelang_ops/cuda/get_kv_index.py:15-66]() and Ascend NPU [deepinfer/model_executor/layers/tilelang_ops/asc/get_kv_index.py:7-106]() backends.
*   `expand_swa_index`: Expands two KV segments per token into dense prefill SWA indices [deepinfer/model_executor/layers/tilelang_ops/swa_index.py:10-32]().

Diagram: KV Index Translation Data Flow bridging Natural Language Space to Code Entity Space
```mermaid
graph TD
    LogicalSpace["LogicalTokenIndexingSpace"] --> PythonFn["get_kv_ca_index_decode"]
    PythonFn --> TileLangKernel["load_kv_index_tl"]
    TileLangKernel --> CudaTarget["deepinfer/model_executor/layers/tilelang_ops/cuda/get_kv_index.py"]
    TileLangKernel --> AscendTarget["deepinfer/model_executor/layers/tilelang_ops/asc/get_kv_index.py"]
    CudaTarget --> PhysicalLookup["PhysicalMemoryBlockTableLookup"]
    AscendTarget --> PhysicalLookup
```
Sources: `deepinfer/model_executor/layers/tilelang_ops/get_kv_index.py`, `deepinfer/model_executor/layers/tilelang_ops/cuda/get_kv_index.py`, `deepinfer/model_executor/layers/tilelang_ops/asc/get_kv_index.py`, `deepinfer/model_executor/layers/tilelang_ops/swa_index.py`

---

## 2. KV Index Concatenation (`kv_index_cat`)

When models combine sliding window attention (SWA) caches with full causal or sparse attention caches, their respective index matrices must be concatenated with global offset adjustments.

### Implementation Details

*   `kv_index_cat`: Concatenates `kv_index` (`[total_q, window_size]`) and `kv_ca_index` (`[total_q, topk_tokens]`), adding `total_k_swa + total_k` to valid causal indices while preserving `-1` unallocated entries [deepinfer/model_executor/layers/tilelang_ops/kv_index_cat.py:10-52]().
*   Row strides are padded to multiples of 4 to maintain 16-byte vectorized copy alignment [deepinfer/model_executor/layers/tilelang_ops/kv_index_cat.py:34-37]().

Sources: `deepinfer/model_executor/layers/tilelang_ops/kv_index_cat.py`

---

## 3. Paged KV Cache Operations (`load_paged_kv_cache` & `store_kv_cache`)

Paged KV cache kernels manage physical layout translation between non-contiguous paged block tables and contiguous tensor formats required by attention layers, supporting FP8, FP4, and plain BF16 formats.

### Core Architecture

*   `load_paged_kv_cache`: Loads compact physical-block ranges specified by `load_segments` (`[num_segments, 4]`) into target activation tensors using `KVCacheFormat` metadata [deepinfer/model_executor/layers/tilelang_ops/load_paged_kv_cache.py:28-108]().
*   `load_paged_kv_cache_tl`: Backend TileLang implementation for CUDA [deepinfer/model_executor/layers/tilelang_ops/cuda/load_paged_kv_cache.py:14-107]() and Ascend NPU [deepinfer/model_executor/layers/tilelang_ops/asc/load_paged_kv_cache.py:17-127]().
*   `store_kv_cache_ref`: Reference implementation for writing activation tokens back into paged block structures [deepinfer/model_executor/layers/tilelang_ops/store_kv_cache.py:1-1]() (via `store_kv_cache.py`).

Diagram: Paged KV Cache Loading Pipeline bridging Natural Language Space to Code Entity Space
```mermaid
graph TD
    SegmentSpace["LogicalPagedBlockSegmentsSpace"] --> PythonApi["load_paged_kv_cache"]
    PythonApi --> LayoutResolver["resolve_kv_cache_layout"]
    LayoutResolver --> TileLangKern["load_paged_kv_cache_tl"]
    TileLangKern --> CudaBackend["deepinfer/model_executor/layers/tilelang_ops/cuda/load_paged_kv_cache.py"]
    TileLangKern --> AscendBackend["deepinfer/model_executor/layers/tilelang_ops/asc/load_paged_kv_cache.py"]
    CudaBackend --> OutputTensor["KVCacheActivationTensors"]
    AscendBackend --> OutputTensor
```
Sources: `deepinfer/model_executor/layers/tilelang_ops/load_paged_kv_cache.py`, `deepinfer/model_executor/layers/tilelang_ops/cuda/load_paged_kv_cache.py`, `deepinfer/model_executor/layers/tilelang_ops/asc/load_paged_kv_cache.py`, `deepinfer/model_executor/layers/tilelang_ops/store_kv_cache.py`

---

## 4. Flash MLA Utilities (`flash_mla_utils`)

Flash Multi-head Latent Attention (MLA) requires mapping top-k logical token indices to physical KV cache slot indices using per-sequence block tables.

### Functions

*   `convert_kv_index`: Remaps `topk_idxs` (`[bsz, seqlen_q, topk_tokens]`) in-place, setting positions exceeding `context_lens` to `-1` [deepinfer/model_executor/layers/tilelang_ops/flash_mla_utils.py:10-37]().
*   `convert_kv_index_tl`: TileLang compiled kernel for CUDA [deepinfer/model_executor/layers/tilelang_ops/cuda/flash_mla_utils.py:1-1]() and Ascend NPU [deepinfer/model_executor/layers/tilelang_ops/asc/flash_mla_utils.py:14-53]().

Sources: `deepinfer/model_executor/layers/tilelang_ops/flash_mla_utils.py`, `deepinfer/model_executor/layers/tilelang_ops/asc/flash_mla_utils.py`

---

## 5. V4 Decode Metadata Preparation (`prepare_v4_decode_metadata`)

DeepSeek V4 decode metadata preparation computes query lengths, sequence offsets, position indices, and compressed attention structures across multiple compression ratios without CPU-GPU synchronization.

### Key Routines

*   `prepare_v4_decode_metadata`: Main entrypoint validating compression ratios and dispatching TileLang execution [deepinfer/model_executor/layers/tilelang_ops/prepare_v4_decode_metadata.py:10-97]().
*   `prepare_v4_decode_metadata_tl`: Kernels generating multi-ratio packed metadata buckets [deepinfer/model_executor/layers/tilelang_ops/asc/prepare_v4_decode_metadata.py:78-164]().
*   `copy_block_tables_tl`: Expands compact 1D block tables into per-token 2D block tables [deepinfer/model_executor/layers/tilelang_ops/asc/prepare_v4_decode_metadata.py:15-68]().
*   `candidate_block_max_tl`: Computes maximum candidate block scores across dynamic rows and task partitions on Ascend vector cores [deepinfer/model_executor/layers/tilelang_ops/asc/candidate_blocks.py:9-126]().

Sources: `deepinfer/model_executor/layers/tilelang_ops/prepare_v4_decode_metadata.py`, `deepinfer/model_executor/layers/tilelang_ops/asc/prepare_v4_decode_metadata.py`, `deepinfer/model_executor/layers/tilelang_ops/asc/candidate_blocks.py`

---

# Page: Normalization, Quantization and Fused Transforms

# Normalization, Quantization and Fused Transforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layers/layernorm.py](deepinfer/model_executor/layers/layernorm.py)
- [deepinfer/model_executor/layers/tilelang_ops/asc/compress.py](deepinfer/model_executor/layers/tilelang_ops/asc/compress.py)

</details>



## Purpose and Scope
This section details the TileLang kernel implementations and Python dispatch wrappers for token normalization, quantization, fused attention-row transformations, state compression, outlier detection, and token gathering within DeepInfer. These operators target both NVIDIA CUDA and Ascend NPU hardware backends, optimizing memory bandwidth and compute intensity by fusing consecutive transformations—such as RMSNorm, Rotary Position Embedding (RoPE), Hadamard transforms, quantization casting, and KV cache storage—into single unified kernel launches.

---

## 1. Normalization and FP8/FP4 Casting (`norm`)

The normalization layer performs RMSNorm with optional residual tensor addition, a scaling factor, and casting to low-precision formats (such as `float8_e4m3fn` or `float4_e2m1`) with diverse scale factor (SF) layout layouts (e.g., UE8M0, E4M3, or FP32).

### Python API and Dispatch
The Python entrypoint `norm()` manages input tensor strides, validates tensor continuous memory requirements, allocates output buffers (including scaling factor tensors via `_alloc_fp8_sf`), and dispatches to backend-specific TileLang JIT compiled kernels. The `RMSNorm` module wrapper accepts residual streams, output buffers, quantization parameters, and scale factor block descriptors.

* RMSNorm module implementation: [deepinfer/model_executor/layers/layernorm.py:14-63]()
* Python wrapper definition: [deepinfer/model_executor/layers/tilelang_ops/norm.py:65-111]()
* Scale allocation helper: [deepinfer/model_executor/layers/tilelang_ops/norm.py:23-43]()

### Kernel Implementations
- **CUDA Backend**: Implements thread block tiling (`blk_m`, `blk_d`), vectorization optimization, and TMA-aligned column-major scale factor layouts: [deepinfer/model_executor/layers/tilelang_ops/cuda/norm.py:18-46]()
- **Ascend NPU Backend**: Utilizes vector register pipelines (`S.vld`, `S.vsts`), FMA accumulation chains, and hardware-specific tile row logic: [deepinfer/model_executor/layers/tilelang_ops/asc/norm.py:54-76]()

### Architecture to Code Mapping: Normalization Pipeline

```mermaid
graph TD
    InputTensor[""InputTensorx[B, M, d]""] --> RMSModule[""RMSNorm in layernorm.py""]
    RMSModule --> PythonWrapper[""norm() in tilelang_ops/norm.py""]
    PythonWrapper --> CheckStrides["""_check_vectorized_strides()""]
    CheckStrides --> AllocateSF["""_alloc_fp8_sf()""]
    AllocateSF --> DispatchCUDA["""norm_tl() in cuda/norm.py""]
    AllocateSF --> DispatchAscend["""norm_tl() in asc/norm.py""]
    DispatchCUDA --> CUDAOutput[""Quantized Output & Scales""]
    DispatchAscend --> AscendOutput[""Quantized Output & Scales""]
```
Sources: [deepinfer/model_executor/layers/layernorm.py:14-63](), [deepinfer/model_executor/layers/tilelang_ops/norm.py:23-111](), [deepinfer/model_executor/layers/tilelang_ops/cuda/norm.py:18-46](), [deepinfer/model_executor/layers/tilelang_ops/asc/norm.py:54-76]()

---

## 2. KV Quantization and Storage (`kv_quant` & `store_kv_cache`)

For quantized KV caching (supporting FP4 `e2m1` and FP8 `e4m3`), DeepInfer implements register-only quantization primitives and specialized storage kernels.

### Ascend KV Quantization Macros
Quantization routines compute group maxima (with group sizes 16 or 32), derive reciprocal scales via lookup tables or direct division, and pack low-precision representations.
* Reciprocal table builder: [deepinfer/model_executor/layers/tilelang_ops/asc/kv_quant.py:31-45]()
* Macro definitions and scale calculation: [deepinfer/model_executor/layers/tilelang_ops/asc/kv_quant.py:97-122]()

### Store KV Cache Kernels
The cache store operators map token indices to paged memory structures. 
* Ascend store implementation (`store_kv_cache_tl`): [deepinfer/model_executor/layers/tilelang_ops/asc/store_kv_cache.py:27-38]()

Sources: [deepinfer/model_executor/layers/tilelang_ops/asc/kv_quant.py:31-122](), [deepinfer/model_executor/layers/tilelang_ops/asc/store_kv_cache.py:27-38]()

---

## 3. Fused Norm-RoPE-Hadamard-Cast-Store Pipelines (`fused_transform`)

To eliminate intermediate global memory roundtrips during attention preparation, DeepInfer provides `fused_norm_rope_hadamard_cast_store_kvcache`. This operator fuses:
1. RMSNorm (with optional residual)
2. Rotary Position Embedding (RoPE)
3. Hadamard transform (optional)
4. Quantization casting (FP8/FP4)
5. Direct storage into the paged KV cache

### Python Dispatch and Arguments
The Python dispatcher structures configuration via dataclasses:
- `NormArgs`: [deepinfer/model_executor/layers/tilelang_ops/fused_transform.py:36-43]()
- `RopeArgs`: [deepinfer/model_executor/layers/tilelang_ops/fused_transform.py:45-55]()
- `HadamardArgs`: [deepinfer/model_executor/layers/tilelang_ops/fused_transform.py:57-59]()
- `CastArgs`: [deepinfer/model_executor/layers/tilelang_ops/fused_transform.py:61-87]()
- Main dispatch function: [deepinfer/model_executor/layers/tilelang_ops/fused_transform.py:189-200]()

### Kernel Implementations
- **CUDA Fused Kernel**: [deepinfer/model_executor/layers/tilelang_ops/cuda/fused_transform.py:17-41]()
- **Ascend Fused Kernel**: [deepinfer/model_executor/layers/tilelang_ops/asc/fused_transform.py:31-70]()

### Architecture to Code Mapping: Fused Transform Data Flow

```mermaid
graph TD
    RawInput[""Inputx[Tokens, Heads, Dim]""] --> Dispatcher[""fused_norm_rope_hadamard_cast_store_kvcache()""]
    Dispatcher --> NormStep[""RMSNorm (NormArgs)""]
    NormStep --> RopeStep[""RoPE Application (RopeArgs)""]
    RopeStep --> HadamardStep[""Hadamard Transform (HadamardArgs)""]
    HadamardStep --> QuantStep[""Cast & Quantize (CastArgs)""]
    QuantStep --> StoreStep[""Store to Paged KV Cache (KVCacheOutArgs)""]
    StoreStep --> CUDAKernel["""fused_norm_rope_hadamard_cast_store_kvcache_tl() (CUDA)""]
    StoreStep --> AscendKernel["""_fused_norm_rope_hadamard_cast_store_kvcache_kernel() (Ascend)""]
```
Sources: [deepinfer/model_executor/layers/tilelang_ops/fused_transform.py:36-200](), [deepinfer/model_executor/layers/tilelang_ops/cuda/fused_transform.py:17-41](), [deepinfer/model_executor/layers/tilelang_ops/asc/fused_transform.py:31-70]()

---

## 4. Context Compression and State Updates (`compress`)

During long-context prefill and decode phases, DeepInfer compresses key-value representations and updates sequence state caches using softmax-weighted latent reductions.

### Python Wrappers
- Prefill compression wrapper: [deepinfer/model_executor/layers/tilelang_ops/compress.py:20-31]()
- Decode compression wrapper: [deepinfer/model_executor/layers/tilelang_ops/compress.py:74-82]()

### Kernel Implementations
- **CUDA Implementation (`compress_and_update_state_prefill_tl`)**: Computes block-wise softmax max/sum reductions over latent vectors and updates state memory: [deepinfer/model_executor/layers/tilelang_ops/cuda/compress.py:31-35]()
- **Ascend Implementation (`compress_and_update_state_prefill_tl`)**: Leverages TileLang Ascend primitives, block thread partitioning (`T.Kernel(num_cores)`), vector register pipelines, and SIMD instructions (`S.vmax`, `S.vexpdif`, `S.vmula`, `S.vdiv`) for stable scale reduction: [deepinfer/model_executor/layers/tilelang_ops/asc/compress.py:11-144]()

### Architecture to Code Mapping: Compression Code Entities

```mermaid
graph TD
    PythonPrefill[""compress_and_update_state_prefill in compress.py""] --> AscendTL[""compress_and_update_state_prefill_tl in asc/compress.py""]
    AscendTL --> PersistentLoop["""T.Persistent loop block""]
    PersistentLoop --> SimdBlock["""T.SimdVF() execution context""]
    SimdBlock --> VMaxCall["""S.vmax() reduction""]
    SimdBlock --> VExpDif["""S.vexpdif() exponentiation""]
    SimdBlock --> VMulAcc["""S.vmula() & S.vdiv() normalization""]
```
Sources: [deepinfer/model_executor/layers/tilelang_ops/compress.py:20-116](), [deepinfer/model_executor/layers/tilelang_ops/cuda/compress.py:31-35](), [deepinfer/model_executor/layers/tilelang_ops/asc/compress.py:11-144]()

---

## 5. Outlier Detection and Gather (`outlier_detection` & `gather`)

### Token Gathering Operator (`gather`)
The gather operator performs indexed row retrieval (`x[index]`), automatically handling out-of-bound indices with zero-filling and supporting zero-copy views for dense inputs.

* Dense flat int8 view helper (`_flat_dense_int8`): [deepinfer/model_executor/layers/tilelang_ops/gather.py:10-22]()
* Python API (`gather`): [deepinfer/model_executor/layers/tilelang_ops/gather.py:24-41]()

```python
# Example invocation of gather
from deepinfer.model_executor.layers.tilelang_ops.gather import gather
```

Sources: [deepinfer/model_executor/layers/tilelang_ops/gather.py:10-41]()

---

# Page: Sampling Kernels

# Sampling Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/layers/sampler.py](deepinfer/model_executor/layers/sampler.py)
- [deepinfer/model_executor/layers/sampler_utils.py](deepinfer/model_executor/layers/sampler_utils.py)

</details>



## Purpose and Scope

This page details the implementation, data flow, architecture, and batch-invariance guarantees of the sampling and logit-transformation TileLang kernels in DeepInfer. The sampling subsystem bridges model execution outputs (`hidden_states` and logits) with token selection, supporting standard random sampling, fused temperature scaling, top-p/top-k nucleus/frequency filtering, speculative decoding verification metadata preparation, rejection sampling, and inclusive cumulative probability calculations (`sum_smaller_probs`). It also handles Multi-Token Prediction (MTP) verification, sequence decoding logic via `Sampler`, and prompt logprob extraction via `process_sampling` and `compute_prompt_logprobs` [deepinfer/model_executor/layers/sampler.py:59-123](), [deepinfer/model_executor/layers/sampler_utils.py:113-170](). 

Implementations are dual-backed across NVIDIA CUDA [deepinfer/model_executor/layers/tilelang_ops/cuda/fused_sample.py:1-18]() and Huawei Ascend NPU [deepinfer/model_executor/layers/tilelang_ops/asc/sampler.py:1-72]().

Sources:
- `deepinfer/model_executor/layers/sampler.py:59-123`
- `deepinfer/model_executor/layers/sampler_utils.py:113-170`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/fused_sample.py:1-18`
- `deepinfer/model_executor/layers/tilelang_ops/asc/sampler.py:1-72`

---

## Architectural Mapping: TileLang Operators

The following diagram associates high-level sampling operations and data structures with their concrete implementations across Python wrappers and TileLang kernel entrypoints.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language and System Space"]
        RS["Random Sampling Engine"]
        FS["Fused Sampling and Transform"]
        VM["Verification Metadata Prep"]
        SSP["Sum Smaller Probabilities"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RS_Py["deepinfer/model_executor/layers/tilelang_ops/random_sampling.py:random_sampling"]
        RS_CUDA["deepinfer/model_executor/layers/tilelang_ops/cuda/random_sampling.py:random_sampling_tl"]
        RS_ASC["deepinfer/model_executor/layers/tilelang_ops/asc/random_sampling.py:random_sampling_tl"]

        FS_Py["deepinfer/model_executor/layers/tilelang_ops/fused_sample.py:fused_sample"]
        FS_CUDA["deepinfer/model_executor/layers/tilelang_ops/cuda/fused_sample.py:fused_sample_tl"]
        FS_ASC["deepinfer/model_executor/layers/tilelang_ops/asc/fused_sample.py:fused_sample_tl"]

        VM_Py["deepinfer/model_executor/layers/tilelang_ops/sampler.py:prepare_verification_metadata"]
        VM_CUDA["deepinfer/model_executor/layers/tilelang_ops/cuda/sampler.py:prepare_verification_metadata_tl"]
        VM_ASC["deepinfer/model_executor/layers/tilelang_ops/asc/sampler.py:prepare_verification_metadata_tl"]

        SSP_Py["deepinfer/model_executor/layers/tilelang_ops/sum_smaller_probs.py:get_sum_smaller_probs"]
        SSP_CUDA["deepinfer/model_executor/layers/tilelang_ops/cuda/sum_smaller_probs.py:sum_smaller_probs_tl"]
        SSP_ASC["deepinfer/model_executor/layers/tilelang_ops/asc/sum_smaller_probs.py:sum_smaller_probs_tl"]
    end

    RS --> RS_Py
    RS_Py --> RS_CUDA
    RS_Py --> RS_ASC

    FS --> FS_Py
    FS_Py --> FS_CUDA
    FS_Py --> FS_ASC

    VM --> VM_Py
    VM_Py --> VM_CUDA
    VM_Py --> VM_ASC

    SSP --> SSP_Py
    SSP_Py --> SSP_CUDA
    SSP_Py --> SSP_ASC
```

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/random_sampling.py:11-38`
- `deepinfer/model_executor/layers/tilelang_ops/fused_sample.py:18-118`
- `deepinfer/model_executor/layers/tilelang_ops/sampler.py:28-53`
- `deepinfer/model_executor/layers/tilelang_ops/sum_smaller_probs.py:10-28`

---

## Architectural Mapping: Sampler Execution Flow

This second architectural mapping connects high-level prompt logging, logits generation, and speculative decoding verification to their concrete Python layer modules and utility functions.

```mermaid
graph TD
    subgraph NaturalLanguageSpace2["Execution & Verification Space"]
        HS["Hidden States Forward Output"]
        PL["Prompt Logprobs Extraction"]
        PS["Process Sampling & Rejection"]
    end

    subgraph CodeEntitySpace2["Module & Utility Entity Space"]
        SMP["deepinfer/model_executor/layers/sampler.py:Sampler.forward"]
        GL["deepinfer/model_executor/layers/sampler_utils.py:get_logits"]
        CPL["deepinfer/model_executor/layers/sampler_utils.py:compute_prompt_logprobs"]
        PRC["deepinfer/model_executor/layers/sampler_utils.py:process_sampling"]
    end

    HS --> SMP
    SMP --> GL
    SMP --> CPL
    SMP --> PRC
```

Sources:
- `deepinfer/model_executor/layers/sampler.py:59-123`
- `deepinfer/model_executor/layers/sampler_utils.py:20-28`
- `deepinfer/model_executor/layers/sampler_utils.py:81-110`
- `deepinfer/model_executor/layers/sampler_utils.py:113-170`

---

## Random Sampling (`random_sampling`)

The `random_sampling` subsystem implements deterministic, batch-invariant categorical sampling from probability distributions where each row sums to at most 1 [deepinfer/model_executor/layers/tilelang_ops/random_sampling.py:11-20]().

### Two-Level Sampling Layout and Configuration

The `Config` dataclass defines compile-time partitioning for two-level sampling [deepinfer/model_executor/layers/tilelang_ops/cuda/random_sampling.py:8-37](). A row of size `vocab_size` is folded into `bd` per-lane sums across chunks, and a fine pass scans candidate columns. Probabilities are fixed-point encoded into `scale_dtype` (typically `T.uint32`) with scale `2^scale_bits`:

```python
@dataclass(frozen=True)
class Config:
    vocab_size: int
    threads: int
    bd: int
    scale_dtype: Any = T.uint32
    scale_bits: int = scale_dtype.bits - 1
```

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/cuda/random_sampling.py:8-37`
- `deepinfer/model_executor/layers/tilelang_ops/asc/random_sampling.py:11-48`

### RNG Hashing and Determinism

Random numbers are seeded using a SplitMix64 hash over request seeds and sequence sample positions [deepinfer/model_executor/layers/tilelang_ops/random_sampling.py:58-84](). The reference implementation and CUDA/Ascend kernels hash `(seq_seeds, sample_positions)` independently of batch dimensions or padding, ensuring strict batch invariance.

```mermaid
graph TD
    Inputs["Inputs: seq_seeds & sample_positions"] --> Hash["SplitMix64 Hash Engine"]
    Hash --> Uniform["Uniform f64 / Fixed-Point Target r"]
    Uniform --> Coarse["Coarse Scan: sample_offset"]
    Coarse --> Fine["Fine Scan: sample_select"]
    Fine --> Output["Sampled Token ID"]
```

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/random_sampling.py:58-85`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/random_sampling.py:95-182`

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/cuda/random_sampling.py:1-182`
- `deepinfer/model_executor/layers/tilelang_ops/random_sampling.py:11-85`

---

## Fused Sample Pipeline (`fused_sample`)

The `fused_sample` kernel combines temperature scaling, top-p/top-k filtering, log-softmax, and optional draft-target rejection sampling into a single fused operation [deepinfer/model_executor/layers/tilelang_ops/fused_sample.py:28-64]().

### Pipeline Data Flow

```mermaid
graph TD
    Logits["Logits Tensor Q, vocab_size"] --> FusedKernel["fused_sample_tl Kernel"]
    
    subgraph FusedKernelOps["Kernel Operations"]
        Temp["Temperature Scaling and LSE"]
        Filter["Top-P / Top-K Radix Filtering"]
        LogSoft["Log-Softmax Generation"]
        Sample["Categorical Sampling"]
        Reject["Optional Rejection Sampling / MTP Verify"]
    end

    FusedKernel --> FusedKernelOps
    FusedKernelOps --> LogProbs["Logprobs Output Q, vocab_size"]
    FusedKernelOps --> Tokens["Candidate Token IDs Q"]
    FusedKernelOps --> RejOut["Accept/Reject and Accept Probs"]
```

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/fused_sample.py:28-118`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/fused_sample.py:19-161`

### Threshold Finding and Radix Filtering

For top-p and top-k filtering, `fused_sample_tl` implements bit-manipulation and radix-based histogram reductions (`find_threshold`) that convert floating-point logits into sortable unsigned integers (`f32_to_sortable`) to maintain stability and avoid costly sorting overhead across large vocabularies (`vocab_size >= 8192`) [deepinfer/model_executor/layers/tilelang_ops/cuda/fused_sample.py:68-151]().

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/cuda/fused_sample.py:10-161`
- `deepinfer/model_executor/layers/tilelang_ops/asc/fused_sample.py:77-153`

---

## Verification Metadata and Parameter Expansion (`sampler`)

In speculative decoding and Multi-Token Prediction (MTP) workflows, request rows are packed along a `total_q` dimension [deepinfer/model_executor/layers/tilelang_ops/sampler.py:28-53](), coordinated by high-level classes like `Sampler` [deepinfer/model_executor/layers/sampler.py:59-94]() and `process_sampling` [deepinfer/model_executor/layers/sampler_utils.py:113-160]().

### Key Functions

- `prepare_verification_metadata`: Builds mapping tensors (`row_to_req`, `local_step`, `is_verify`) from first packed row indices (`ftp`) and sequence lengths (`seqlen_q`) [deepinfer/model_executor/layers/tilelang_ops/sampler.py:13-53]().
- `expand_sampling_params`: Broadcasts per-request parameters (`temperatures`, `top_ps`, `top_ks`, `seq_seeds`) across packed `total_q` rows, applying draft position hash multipliers (`DRAFT_POS_HASH_MUL`) to local steps [deepinfer/model_executor/layers/tilelang_ops/sampler.py:56-110]().
- `map_lookup`: Performs key-value lookup or direct index gathering for draft token probability alignment [deepinfer/model_executor/layers/tilelang_ops/sampler.py:112-163]().

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/sampler.py:1-177`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/sampler.py:10-145`
- `deepinfer/model_executor/layers/sampler.py:59-123`
- `deepinfer/model_executor/layers/sampler_utils.py:113-170`

---

## Sum Smaller Probabilities (`sum_smaller_probs`)

The `sum_smaller_probs` kernel calculates the inclusive cumulative distribution function (CDF) sum of probabilities for all tokens whose probability is less than or equal to the sampled token's probability [deepinfer/model_executor/layers/tilelang_ops/sum_smaller_probs.py:10-28]().

### Implementation Details

Given normalized `logprobs` and integer `sample_results`:
1. Negative sample results (representing rejected or invalid tokens) are masked to yield `0.0` [deepinfer/model_executor/layers/tilelang_ops/sum_smaller_probs.py:31-44]().
2. The pivot log probability is retrieved using the sample result index [deepinfer/model_executor/layers/tilelang_ops/cuda/sum_smaller_probs.py:35-43]().
3. Tokens are accumulated across chunks: exponential probabilities are summed if `val < logprob_limit` or (`val == logprob_limit` and column index `<= sample_result`) [deepinfer/model_executor/layers/tilelang_ops/cuda/sum_smaller_probs.py:44-55]().

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/sum_smaller_probs.py:1-45`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/sum_smaller_probs.py:16-57`
- `deepinfer/model_executor/layers/tilelang_ops/asc/sum_smaller_probs.py:15-100`

---

## Batch-Invariance Guarantees

All sampling kernels in DeepInfer maintain strict batch invariance:
- **Seed Derivation**: RNG states are initialized per-token using `seq_seeds` and deterministic offsets (`sample_positions` combined with step indices), entirely decoupled from batch size or execution parallelism [deepinfer/model_executor/layers/tilelang_ops/random_sampling.py:70-84]().
- **Reduction Order**: Reductions (such as LSE and histogram prefix sums) use fixed block sizes (`LSE_BD`, `FILTER_BD`) and chunk iterations that do not vary based on active batch dimensions or padding tokens [deepinfer/model_executor/layers/tilelang_ops/cuda/fused_sample.py:35-61]().

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/random_sampling.py:11-85`
- `deepinfer/model_executor/layers/tilelang_ops/cuda/fused_sample.py:19-161`

---

# Page: Distributed Execution and Parallelism

# Distributed Execution and Parallelism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/distributed/__init__.py](deepinfer/distributed/__init__.py)
- [deepinfer/model_executor/eplb/__init__.py](deepinfer/model_executor/eplb/__init__.py)

</details>



This section provides a high-level overview of distributed execution strategies, process group management, expert load balancing, and cluster topology binding in DeepInfer. DeepInfer supports hybrid parallelism including tensor parallelism (TP), data parallelism (DP), context parallelism (CP), and expert parallelism (EP) to efficiently scale large language models across multi-node and multi-GPU/NPU infrastructures.

Sources: `deepinfer/model_executor/parallel_utils/parallel_state.py` [deepinfer/model_executor/parallel_utils/parallel_state.py:51-125]()

---

## 1. Parallelism Strategies Overview

DeepInfer orchestrates multiple dimensions of parallelism to handle massive transformer models and Mixture-of-Experts (MoE) architectures like DeepSeek. Tensor Parallelism splits individual weight matrices across devices, Context Parallelism divides sequence lengths across attention workers, and Expert Parallelism distributes MoE layers across distinct ranks using deep-ep communication primitives.

Process groups are initialized and managed centrally by `ParallelProcessGroup` in `deepinfer/model_executor/parallel_utils/parallel_state.py`, which sets up communication communicators for data parallelism (`dp`), context parallelism (`cp`), expert parallelism (`ep`), and engram parallelism (`enp`).

Title: "Parallel Topology to Code Entities"
```mermaid
graph TD
    A["WorldRank"] --> B["ParallelProcessGroup"]
    B --> C["dp: ProcessGroup"]
    B --> D["cp: ProcessGroup"]
    B --> E["ep: ProcessGroup"]
    B --> F["enp: ProcessGroup"]
    C --> G["cpu_dp_group"]
    D --> H["cpu_cp_group"]
    D --> I["MessageQueue"]
```
Sources: `deepinfer/model_executor/parallel_utils/parallel_state.py` [deepinfer/model_executor/parallel_utils/parallel_state.py:51-125]()

---

## 2. Parallel State and Communication

Managing collective communication across diverse parallel domains requires specialized primitives, process group wrappers, and shared-memory broadcast queues. Context parallel execution relies on efficient sequence sharding and ring/all-gather communication patterns.

For detailed information on parallel state initialization, communication operators, context parallel (`cp.py`) execution, userbuffer integration, and shared-memory broadcast utilities (`ShmRingBuffer`), see [Parallel State and Communication](#6.1).

Sources: `deepinfer/model_executor/parallel_utils/parallel_state.py` [deepinfer/model_executor/parallel_utils/parallel_state.py:1-202](), `deepinfer/distributed/shm_broadcast.py` [deepinfer/distributed/shm_broadcast.py:33-128]()

---

## 3. Expert Parallel Load Balancing (EPLB)

MoE models often suffer from load imbalance where specific routed experts receive a disproportionate number of tokens. DeepInfer implements Expert Parallel Load Balancing (`EPLB`) to dynamically rebalance expert execution by assigning redundant physical replicas to hot logical experts and re-shuffling weights across devices.

Title: "EPLB Architecture and Code Components"
```mermaid
graph TD
    A["ExpertLoadBalancer.step"] --> B["rebalance_experts_global"]
    B --> C["_batch_greedy_indices"]
    A --> D["expert_model_parallel_shuffle_inplace"]
    A --> E["expert_model_parallel_shuffle_inplace_intranode"]
```
Sources: `deepinfer/model_executor/eplb/__init__.py` [deepinfer/model_executor/eplb/__init__.py:42-140]()

The core rebalancing policy is governed by `rebalance_experts_global` in `deepinfer/model_executor/eplb/policy.py`, which computes physical-to-logical expert mappings based on historical token counts. Weight migration is handled in-place by `expert_model_parallel_shuffle_inplace` or intra-node IPC routines (`deepinfer/model_executor/eplb/shuffle.py`).

For details on the EPLB policy, shuffle mechanisms, rearrangement intervals, expert count windows, and validation test suites, see [Expert Parallel Load Balancing (EPLB)](#6.2).

Sources: `deepinfer/model_executor/eplb/__init__.py` [deepinfer/model_executor/eplb/__init__.py:42-140](), `deepinfer/model_executor/eplb/policy.py` [deepinfer/model_executor/eplb/policy.py:73-140](), `deepinfer/model_executor/eplb/shuffle.py` [deepinfer/model_executor/eplb/shuffle.py:65-165]()

---

## 4. Cluster Launch and Topology (deep_cluster)

Scaling execution across large server clusters requires hardware-aware topology binding. The `deep_cluster` module provides device abstractions for both NVIDIA CUDA and Ascend NPU environments, mapping process ranks directly to physical hardware topology, NUMA nodes, and high-speed network interfaces (NICs).

For details on hardware device abstraction, topology binding, and cluster launch utilities, see [Cluster Launch and Topology (deep_cluster)](#6.3).

Sources: `deepinfer/model_executor/parallel_utils/parallel_state.py` [deepinfer/model_executor/parallel_utils/parallel_state.py:80-110]()

---

# Page: Parallel State and Communication

# Parallel State and Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/distributed/__init__.py](deepinfer/distributed/__init__.py)
- [deepinfer/distributed/shm_broadcast.py](deepinfer/distributed/shm_broadcast.py)

</details>



## Purpose and Scope
This page details the distributed execution state, parallel process topologies, and high-performance communication subsystems in DeepInfer. It covers process group initialization (`parallel_state.py`), point-to-point and collective communication primitives (`communication_op.py`), context parallel session managers (`cp.py`), shared memory buffer resource controllers (`userbuffer.py`), and inter-process shared-memory ring buffers (`shm_broadcast.py`), along with their corresponding test suites.

---

## 1. Parallel State and Process Group Topologies (`parallel_state.py`)

The distributed execution environment relies on the `ParallelProcessGroup` class (`[deepinfer/model_executor/parallel_utils/parallel_state.py:51-170]`) and the global singleton instance `PG` (`[deepinfer/model_executor/parallel_utils/parallel_state.py:190-190]` roughly). These components initialize and manage tensor parallel (TP), data parallel (DP), context parallel (CP), expert parallel (EP), and engram parallel (ENP) process groups.

### Key Functions and Classes
- **`ParallelProcessGroup`**: Constructs and manages process groups over the global world rank array using `dist.new_group()` with platform-specific backends (`nccl` or `hccl`) and auxiliary `gloo` groups for CPU operations (`[deepinfer/model_executor/parallel_utils/parallel_state.py:51-119]()`).
- **`create_process_groups`**: Reshapes world ranks into multidimensional topologies (`dp_ranks`, `cp_ranks`, `ep_ranks`, `enp_ranks`) using `rearrange` and instantiates corresponding process groups (`[deepinfer/model_executor/parallel_utils/parallel_state.py:70-126]()`).
- **`cp_broadcast_object`**: Facilitates object broadcasting within the context parallel group using an underlying shared-memory message queue (`PG.mq`) (`[deepinfer/model_executor/parallel_utils/parallel_state.py:17-24]()`).
- **`init_device_groups`**: Forces lazy NCCL/HCCL communicators to initialize by performing a zero-tensor all-reduce across all active device process groups (`[deepinfer/model_executor/parallel_utils/parallel_state.py:173-188]()`).

### Diagram: Parallel Process Topology Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[WorldRankSet] --> B[DataParallelReplicaGroup]
        A --> C[ContextParallelGroupLayout]
        A --> D[ExpertParallelGroupLayout]
        A --> E[EngramParallelGroupLayout]
    end

    subgraph "CodeEntitySpace"
        PG[ParallelProcessGroup] -->|create_process_groups| DP[self.dp]
        PG -->|create_process_groups| CP[self.cp]
        PG -->|create_process_groups| EP[self.ep]
        PG -->|create_process_groups| ENP[self.enp]
        CP -->|if cp_size > 1| MQ[MessageQueue]
    end

    A -.-> PG
    B -.-> DP
    C -.-> CP
    D -.-> EP
    E -.-> ENP
```
Sources: `[deepinfer/model_executor/parallel_utils/parallel_state.py:51-190]()`

---

## 2. Communication Primitives (`communication_op.py`)

Communication helpers in `communication_op.py` (`[deepinfer/model_executor/parallel_utils/communication_op.py:1-82]()`) wrap PyTorch distributed operations for tensor gathering, CP broadcasting, and heterogeneous tensor dictionary synchronization.

### Key Functions
- **`gather`**: Collects tensors from all ranks in a process group along a specified dimension and concatenates them on the destination rank (`[deepinfer/model_executor/parallel_utils/communication_op.py:12-25]()`).
- **`cp_broadcast`**: In-place tensor broadcast across the active context parallel group (`[deepinfer/model_executor/parallel_utils/communication_op.py:28-33]()`).
- **`cp_broadcast_multi_tensor`**: Iterates over a list of CUDA tensors, broadcasting each in place across the CP group (`[deepinfer/model_executor/parallel_utils/communication_op.py:36-44]()`).
- **`broadcast_tensor_dict`**: Serializes non-tensor metadata via shared-memory object broadcasting (`cp_broadcast_object`) and synchronizes CUDA tensors via multi-tensor CP broadcast (`[deepinfer/model_executor/parallel_utils/communication_op.py:51-82]()`).

Sources: `[deepinfer/model_executor/parallel_utils/communication_op.py:1-82]()`

---

## 3. Context Parallelism and Bucket Management (`cp.py`)

Context parallelism divides sequence tokens across multiple ranks. `CPManager` (`[deepinfer/model_executor/parallel_utils/cp.py:9-54]()`) manages communication storage, context-parallel execution sessions, and all-gather buffers using DeepEP's `BucketBuffer` and `BucketSession`.

### Key Functions and Classes
- **`CPManager.__init__`**: Allocates an explicitly destroyable `BucketBuffer` for the context parallel process group (`[deepinfer/model_executor/parallel_utils/cp.py:16-20]()`).
- **`CPManager.session`**: Context manager yielding a `BucketSession` for staging communication buffers (`[deepinfer/model_executor/parallel_utils/cp.py:26-35]()`).
- **`CPManager.all_gather`**: Ensures tensor contiguity, launches an asynchronous all-gather operation through the bucket buffer, and returns a callable that waits for completion and reshapes/flattens the output tensor (`[deepinfer/model_executor/parallel_utils/cp.py:42-51]()`).

Sources: `[deepinfer/model_executor/parallel_utils/cp.py:1-54]()`

---

## 4. User Buffer Management and Symmetric Buffers (`userbuffer.py`)

`_UserBufferManager` (`[deepinfer/model_executor/parallel_utils/userbuffer.py:54-240]()`) owns process-wide communication buffers and symmetric memory allocations used during model execution, integrating with DeepEP-V2 and DeepGEMM.

### Key Functions and Classes
- **`_UserBufferManager.allocate_ep`**: Allocates or reuses an `EPBuffer` for expert parallelism, configuring multi-reduction flags and SM resource allocations (`[deepinfer/model_executor/parallel_utils/userbuffer.py:63-95]()`).
- **`limit_num_sms`**: Context manager that dynamically throttles TileLang and DeepGEMM kernel SM usage during communication overlap (`[deepinfer/model_executor/parallel_utils/userbuffer.py:40-52]()`).
- **`allocate_cp`**: Computes required byte sizes with RDMA alignments and instantiates a `CPManager` bucket buffer (`[deepinfer/model_executor/parallel_utils/userbuffer.py:97-117]()`).
- **`allocate_engram`**: Configures and initializes GPU/CPU RDMA storage buffers for the Engram memory subsystem (`[deepinfer/model_executor/parallel_utils/userbuffer.py:127-181]()`).
- **`allocate_sym_buffer`**: Manages symmetric memory allocations (`deep_gemm.SymmBuffer`) across ranks, supporting view sharing and reference counting (`[deepinfer/model_executor/parallel_utils/userbuffer.py:183-240]()`, `[tests/worker/test_userbuffer.py:66-92]()`).

### Diagram: User Buffer Allocation Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[ExpertParallelismBuffer] -->|allocate_ep| B[EPBuffer]
        C[ContextParallelismBuffer] -->|allocate_cp| D[CPManagerBuffer]
        E[EngramMemoryBuffer] -->|allocate_engram| F[RDMAStorageBuffer]
        G[SymmetricMemoryBuffer] -->|allocate_sym_buffer| H[SymmBuffer]
    end

    subgraph "CodeEntitySpace"
        UB[_UserBufferManager] --> B
        UB --> D
        UB --> F
        UB --> H
        LM[limit_num_sms] -->|throttles_SMs| UB
    end

    A -.-> UB
    C -.-> UB
    E -.-> UB
    G -.-> UB
```
Sources: `[deepinfer/model_executor/parallel_utils/userbuffer.py:40-240]()`, `[tests/worker/test_userbuffer.py:66-92]()`

---

## 5. Shared Memory Broadcast and Ring Buffers (`shm_broadcast.py`)

`ShmRingBuffer` and `MessageQueue` (`[deepinfer/distributed/shm_broadcast.py:33-461]()`) implement shared memory ring buffers for zero-copy broadcasting across local processes without explicit distributed synchronization primitives for every payload.

### Memory Layout and State Transitions
The shared memory buffer consists of a **Data Section** divided into `max_chunks` blocks of `max_chunk_bytes`, and a **Metadata Section** storing synchronization flags (`[deepinfer/distributed/shm_broadcast.py:49-63]()`, `[deepinfer/distributed/shm_broadcast.py:93-106]()`).

```
+---------------------------------------+---------------------------------------+
|              Data Region              |            Metadata Region            |
| [chunk0] [chunk1] ... [chunkN]        | [written_flag | reader0_flag ... ]    |
+---------------------------------------+---------------------------------------+
```

### Key Classes and Methods
- **`ShmRingBuffer.__init__`**: Allocates or opens POSIX shared memory segments, initializing metadata flags (`[deepinfer/distributed/shm_broadcast.py:33-122]()`).
- **`ShmRingBuffer.__del__`**: Closes and unlinks shared memory references safely (`[deepinfer/distributed/shm_broadcast.py:129-136]()`).
- **Test Coverage**: Correctness of ring buffer cleanup and large-payload array broadcasting via `MessageQueue` is validated under `tests/distributed/test_shm_broadcast.py` (`[tests/distributed/test_shm_broadcast.py:24-36]()`, `[tests/distributed/test_shm_broadcast.py:141-145]()`).

Sources: `[deepinfer/distributed/shm_broadcast.py:33-148]()`, `[tests/distributed/test_shm_broadcast.py:24-145]()`

---

# Page: Expert Parallel Load Balancing (EPLB)

# Expert Parallel Load Balancing (EPLB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepinfer/model_executor/eplb/__init__.py](deepinfer/model_executor/eplb/__init__.py)
- [deepinfer/model_executor/eplb/policy.py](deepinfer/model_executor/eplb/policy.py)
- [deepinfer/model_executor/eplb/shuffle.py](deepinfer/model_executor/eplb/shuffle.py)

</details>



## Purpose and Scope
Expert Parallel Load Balancing (EPLB) addresses token load skew across Mixture-of-Experts (MoE) layers by dynamically replicating hot logical experts into physical slots and rearranging their placement across expert-parallel (EP) ranks. This wiki page documents the EPLB control state (`ExpertLoadBalancer`), the global rebalancing and greedy allocation policies (`rebalance_experts_global`), weight rearrangement mechanisms via P2P and CUDA IPC (`shuffle.py`), windowing intervals, and the corresponding correctness test suites.

Sources: `deepinfer/model_executor/eplb/__init__.py:1-435`, `deepinfer/model_executor/eplb/policy.py:1-141`, `deepinfer/model_executor/eplb/shuffle.py:1-219`

---

## 1. Runtime State and Control Architecture

The runtime state of EPLB is coordinated by the `ExpertLoadBalancer` class, which tracks historical token counts per expert, maintains physical-to-logical mappings, and periodically triggers rebalancing and weight redistribution.

```mermaid
graph TD
    sub5["Model Executor Step"] -->|"calls step(is_prompt)"| nodeA["ExpertLoadBalancer.step"]
    nodeA -->|"updates window & checks interval"| nodeB["ExpertLoadBalancer._update_rearrangement"]
    nodeB -->|"invokes policy"| nodeC["rebalance_experts_global"]
    nodeC -->|"returns new map"| nodeD["expert_model_parallel_shuffle_inplace"]
    nodeA -->|"records stats"| nodeE["ExpertLoadBalancer._update_load_balance_stats"]
    nodeA -->|"clears counts"| nodeF["expert_count.zero_()"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: EPLB runtime step flow linking `ExpertLoadBalancer` methods to policy and shuffle execution.*

Sources: `deepinfer/model_executor/eplb/__init__.py:42-139`

### Initialization and Map Layouts
During construction (`ExpertLoadBalancer.__init__`), the allocator establishes initial expert placement structures:
* `resolve_num_extra_experts`: Computes the necessary redundancy count such that `num_physical_experts` is perfectly divisible by `ep_size` [deepinfer/model_executor/eplb/__init__.py:21-28].
* `get_initial_global_physical_to_logical_map`: Initializes mappings with original routed experts followed by cyclically repeated extra experts [deepinfer/model_executor/eplb/__init__.py:31-39].
* Tensors maintained per MoE layer include `expert_count`, `physical_to_logical_map`, `logical_to_physical_map`, and `logical_count` [deepinfer/model_executor/eplb/__init__.py:49-52].

Sources: `deepinfer/model_executor/eplb/__init__.py:21-124`

---

## 2. Rebalancing Policy and Greedy Allocation

The core optimization algorithm is implemented in `rebalance_experts_global`, which decides which logical experts should receive replica slots based on accumulated execution history [deepinfer/model_executor/eplb/policy.py:73-140].

```mermaid
graph TD
    sub6["Policy Entry"] -->|"input tokens_per_expert"| nodeA["rebalance_experts_global"]
    nodeA -->|"iterative score maximization"| nodeB["Select redundancy_indices"]
    nodeB -->|"update logical_count & maps"| nodeC["Check num_local_physical_experts > 1"]
    nodeC -->|"yes"| nodeD["_batch_greedy_indices"]
    nodeD -->|"rank-level assignment"| nodeE["Return (phy2log, log2phy, log_count)"]
    nodeC -->|"no"| nodeE

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Global rebalancing and batch-greedy allocation data flow within `policy.py`.*

Sources: `deepinfer/model_executor/eplb/policy.py:73-140`

### Key Functions
* `rebalance_experts_global`: Iteratively evaluates load-per-replica scores to identify hot logical experts, populating `physical_to_logical_map` and `logical_to_physical_map` [deepinfer/model_executor/eplb/policy.py:73-140].
* `_batch_greedy_indices`: Performs a greedy job-assignment across available ranks, minimizing the peak load per step while ensuring load balancing constraints are satisfied [deepinfer/model_executor/eplb/policy.py:12-70].

Sources: `deepinfer/model_executor/eplb/policy.py:12-140`

---

## 3. Weight Shuffling Mechanisms

When expert layouts change across ranks, weight tensors must be physically rearranged. Two distinct pathways are supported depending on cluster topology:

1. **NCCL P2P Shuffle (`expert_model_parallel_shuffle_inplace`)**: Uses batched peer-to-peer operations (`dist.batch_isend_irecv`) across distributed ranks [deepinfer/model_executor/eplb/shuffle.py:65-92]. It plans intra-copy paths (`_plan_intra_copies`) and determines remote routing routes (`_remote_routes`) using deterministic sender-receiver pairing (`_paired_sender`) [deepinfer/model_executor/eplb/shuffle.py:16-54].
2. **Intranode CUDA IPC Shuffle (`expert_model_parallel_shuffle_inplace_intranode`)**: Within a single node, ranks expose weight buffers through CUDA IPC handles, allowing direct zero-copy reads from peer memory without NCCL P2P overhead [deepinfer/model_executor/eplb/shuffle.py:150-166].

Sources: `deepinfer/model_executor/eplb/shuffle.py:1-219`

---

## 4. Windows, Intervals, and Configuration Envs

Rearrangement frequency and statistical accumulation windows are governed by environment variables parsed inside `ExpertLoadBalancer`:
* `DEEPINFER_EXPERT_COUNT_WINDOW_SIZE`: Defines the historical rolling window size for expert token counts [deepinfer/model_executor/eplb/__init__.py:102-111].
* `DEEPINFER_EXPERT_REARRANGEMENT_STEP_INTERVAL`: Specifies how many steps elapse between global rebalancing and weight shuffle cycles [deepinfer/model_executor/eplb/__init__.py:103].
* `DEEPINFER_MOE_LB_STAT_INTERVAL`: Controls the flushing interval for load balancing metrics [deepinfer/model_executor/eplb/__init__.py:125-129].

Sources: `deepinfer/model_executor/eplb/__init__.py:102-130`

---

## 5. Testing and Verification

Correctness of EPLB components is continuously validated through dedicated unit and integration tests:
* `tests/distributed/test_expert_shuffle.py`: Spawns multi-process groups to test both P2P (`test_expert_shuffle`) and intranode CUDA IPC (`test_expert_shuffle_intranode`) weight shuffle correctness over multiple randomized steps [tests/distributed/test_expert_shuffle.py:1-144]().
* `tests/models/test_eplb_policy.py`: Verifies structural invariants (`test_rebalance_experts_global_structure`), determinism across seeds (`test_rebalance_experts_global_deterministic`), boundary distributions (`test_rebalance_experts_global_edge_distributions`), and batch greedy objectives (`test_batch_greedy_objective_and_ties`) [tests/models/test_eplb_policy.py:1-117]().

Sources: `tests/distributed/test_expert_shuffle.py:1-145`, `tests/models/test_eplb_policy.py:1-118`

---

# Page: Cluster Launch and Topology (deep_cluster)

# Cluster Launch and Topology (deep_cluster)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_cluster/__init__.py](deep_cluster/__init__.py)
- [deep_cluster/hardware/__init__.py](deep_cluster/hardware/__init__.py)
- [deep_cluster/hardware/ascend.py](deep_cluster/hardware/ascend.py)
- [deep_cluster/hardware/cpu.py](deep_cluster/hardware/cpu.py)
- [deep_cluster/hardware/device.py](deep_cluster/hardware/device.py)
- [deep_cluster/hardware/nvidia.py](deep_cluster/hardware/nvidia.py)
- [deep_cluster/topology/__init__.py](deep_cluster/topology/__init__.py)
- [deep_cluster/topology/bind.py](deep_cluster/topology/bind.py)

</details>



The purpose of this page is to document the `deep_cluster` hardware device abstraction, multi-backend device discovery (NVIDIA and Ascend), and topology binding mechanisms that map distributed execution ranks to specific hardware devices, NUMA nodes, and network interfaces.

Sources: `deep_cluster/hardware/__init__.py:1-35()`, `deep_cluster/hardware/device.py:1-182()`, `deep_cluster/hardware/ascend.py:1-156()`, `deep_cluster/hardware/nvidia.py:1-130()`, `deep_cluster/hardware/cpu.py:1-48()`, `deep_cluster/topology/__init__.py:1-10()`, `deep_cluster/topology/bind.py:1-100()`

---

## 1. Hardware Abstraction and Accelerator Discovery

The core abstraction layer resides in `deep_cluster/hardware/device.py`, which exposes runtime-neutral functions to discover available accelerators, manage visibility environment variables, and map local process ranks to hardware identifiers [deep_cluster/hardware/device.py:1-182()].

The function `accelerator_kind()` inspects available backends via `ascend.is_available()` and `nvidia.is_available()` to determine whether the runtime environment is executing on an Ascend NPU, NVIDIA GPU, or CPU fallback [deep_cluster/hardware/device.py:17-24()]. 

Visible devices are controlled through environment variables mapped via `visible_device_env_name()`, which returns `ASCEND_RT_VISIBLE_DEVICES` for Ascend environments and `CUDA_VISIBLE_DEVICES` for NVIDIA systems [deep_cluster/hardware/device.py:37-44()]. Functions like `assign_visible_devices()` partition physical devices across multiple ranks using local rank indices [deep_cluster/hardware/device.py:108-127()].

```mermaid
graph TD
    subgraph Code_Entity_Space ["Code Entity Space"]
        AK["accelerator_kind()"]
        VD["visible_devices()"]
        AVD["assign_visible_devices()"]
        PDC["physical_device_count()"]
    end

    subgraph Hardware_Layer ["Hardware Layer"]
        Asc["ascend.is_available()"]
        Nvi["nvidia.is_available()"]
    end

    AK --> Asc
    AK --> Nvi
    VD --> AVD
    AVD --> PDC

    Sources: "deep_cluster/hardware/device.py:1-182"
```

Sources: `deep_cluster/hardware/device.py:1-182()`

---

## 2. NVIDIA and Ascend Backend Implementations

Hardware-specific discovery is encapsulated in dedicated modules that parse procfs, sysfs, device nodes, and management utilities without depending on high-level accelerator frameworks like PyTorch [deep_cluster/hardware/nvidia.py:1-130(), deep_cluster/hardware/ascend.py:1-156()].

### NVIDIA Discovery (`deep_cluster/hardware/nvidia.py`)
* Probes `/proc/driver/nvidia/gpus` to enumerate physical GPU bus IDs [deep_cluster/hardware/nvidia.py:18-26()].
* Falls back to `/dev/nvidia*` device node scanning if procfs entries are absent [deep_cluster/hardware/nvidia.py:28-38()].
* Queries NUMA nodes via `/sys/bus/pci/devices/{bus_id}/numa_node` [deep_cluster/hardware/nvidia.py:65-79()].
* Loads `libnvidia-ml` via `_nvml()` to fetch compute capabilities without initializing a CUDA context [deep_cluster/hardware/nvidia.py:82-108()].

### Ascend NPU Discovery (`deep_cluster/hardware/ascend.py`)
* Scans `/sys/class/ubcore` for `udma` entries and `ub_totalues` metadata to detect Ascend devices [deep_cluster/hardware/ascend.py:21-38()].
* Parses `/dev/davinci*` device nodes and `/dev/davinci_manager` [deep_cluster/hardware/ascend.py:40-50(),61-62()].
* Executes `npu-smi info -t topo -i 0` via `_npu_smi_numa_nodes()` and leverages `physical_core_cpus_by_numa()` from `deep_cluster/hardware/cpu.py` to extract CPU affinity masks and associate NPU devices with their closest NUMA nodes [deep_cluster/hardware/ascend.py:107-127(), deep_cluster/hardware/cpu.py:10-48()].

```mermaid
graph TD
    subgraph Code_Entity_Space ["Code Entity Space"]
        NviAvail["nvidia.is_available()"]
        AscAvail["ascend.is_available()"]
        Proc["nvidia._proc_entries()"]
        Ubcore["ascend._entries()"]
        NvidiaNuma["nvidia.device_numa_node()"]
        AscendNuma["ascend.device_numa_node()"]
        CpuNuma["physical_core_cpus_by_numa()"]
    end

    NviAvail --> Proc
    AscAvail --> Ubcore
    Proc --> NvidiaNuma
    Ubcore --> AscendNuma
    AscendNuma --> CpuNuma

    Sources: "deep_cluster/hardware/nvidia.py:1-130", "deep_cluster/hardware/ascend.py:1-156", "deep_cluster/hardware/cpu.py:1-48"
```

Sources: `deep_cluster/hardware/nvidia.py:1-130()`, `deep_cluster/hardware/ascend.py:1-156()`, `deep_cluster/hardware/cpu.py:1-48()`

---

## 3. Topology Binding and NUMA Node Alignment

Process and thread binding to specific NUMA domains and CPU cores is managed by `deep_cluster/topology/bind.py`. This ensures memory allocations remain local to the assigned accelerator and network interface cards (NICs).

### Key Functions and Data Structures
* `_libnuma()`: Loads `libnuma.so.1` dynamically using `ctypes` and sets up function prototypes for `numa_node_to_cpus`, `numa_sched_setaffinity`, and `set_mempolicy` [deep_cluster/topology/bind.py:26-39()].
* `which_numa(i_gpu, i_ib)`: Resolves the NUMA node for either a visible GPU/NPU ordinal or an InfiniBand device path (`/sys/class/infiniband/mlx5_{i_ib}/device/numa_node`) [deep_cluster/topology/bind.py:42-72()].
* `bind_numa(node)`: Applies strict NUMA binding (`MPOL_BIND`) and updates process CPU affinity using `numa_sched_setaffinity` [deep_cluster/topology/bind.py:79-93()].
* `set_cpu_affinity(cpus)`: Wraps `psutil.Process().cpu_affinity()` to restrict worker threads to designated CPU cores [deep_cluster/topology/bind.py:96-100()].

```mermaid
graph TD
    subgraph Code_Entity_Space ["Code Entity Space"]
        WW["which_numa()"]
        BN["bind_numa()"]
        SCA["set_cpu_affinity()"]
        LN["_libnuma()"]
    end

    subgraph System_Libraries ["System Libraries"]
        LibNuma["libnuma.so.1"]
        Psutil["psutil.Process"]
    end

    WW --> LN
    BN --> LN
    LN --> LibNuma
    SCA --> Psutil

    Sources: "deep_cluster/topology/bind.py:1-100"
```

Sources: `deep_cluster/topology/bind.py:1-100()`

---

# Page: Platform Abstraction and Native Extensions

# Platform Abstraction and Native Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/pybind.cpp](csrc/pybind.cpp)
- [deepinfer/_C/__init__.pyi](deepinfer/_C/__init__.pyi)

</details>



This page provides an architectural overview of how DeepInfer abstracts target hardware platforms—specifically NVIDIA GPUs and Huawei Ascend NPUs—through the `Platform` interface (`deepinfer/platform.py`), unified native C++ extensions (`_C`), IPC memory management, and thread-safe synchronization guards.

For deep technical details, refer to the child pages:
- [Device Memory, IPC and Sync Guards](#7.1)
- [Ascend NPU Backend](#7.2)
- [Profiling and Timers](#7.3)

---

## 1. Platform Dispatch and Environment Configuration (`platform.py`)

DeepInfer detects and manages the target accelerator via `PlatformEnum` and concrete implementations like `PlatformGPU` and `PlatformNPU` defined in `deepinfer/platform.py`. These classes configure backend-specific distributed frameworks (`nccl` vs `hccl`), TileLang compilation targets, FP8 scaling factor data types (`torch.int32` vs `torch.int16`), and environment variables for workers (`deepinfer/worker/runtime_config.py`).

Title: Platform Dispatch and Configuration Flow
```mermaid
graph TD
  A["Entrypoint"] --> B["platform.py"]
  B --> C["PlatformGPU"]
  B --> D["PlatformNPU"]
  C --> E["torch.cuda / nccl"]
  D --> F["torch_npu / hccl / npu_ops"]
  D --> G["libascendcl.so"]
```
Sources: [deepinfer/platform.py:14-182](), [deepinfer/worker/runtime_config.py:29-52]()

---

## 2. Device Memory, IPC and Synchronization Guards

To bypass PyTorch's caching allocator overhead for large tensor allocations (such as KV cache buffers) and to support cross-process peer transfers (Context Parallelism / EP fan-out), DeepInfer provides custom C++ memory routines (`alloc_tensor`, `export_ipc_tensor`, `import_ipc_tensor`) across CUDA and Ascend backends. Additionally, thread-safe sync debug arbiters (`forbid_cuda_sync` and `allow_cuda_sync`) monitor unintended CPU-GPU synchronization bottlenecks.

For comprehensive details, see [Device Memory, IPC and Sync Guards](#7.1).

Title: Memory IPC and Sync Arbiter Architecture
```mermaid
graph TD
  subgraph "Python Layer"
    U["utils.py"] --> F["forbid_cuda_sync"]
    U --> AA["allow_cuda_sync"]
    U --> CW["CudaIPCWrapper"]
  end
  subgraph "Sync Arbiter"
    F --> SA["_SyncDebugArbiter"]
    AA --> SA
    SA --> TC["torch.cuda.set_sync_debug_mode"]
  end
  subgraph "Native C++ Extensions (_C)"
    CW --> CU["cuda_utils.cpp"]
    CW --> AU["asc_utils.cpp"]
    CU --> CM["cuMemAlloc / cudaIpcGetMemHandle"]
    AU --> AM["aclrtMalloc / aclrtIpcMemGetExportKey"]
  end
```
Sources: [deepinfer/utils.py:52-141](), [csrc/cuda_utils.cpp:13-109](), [csrc/asc_utils.cpp:14-115]()

---

## 3. Ascend NPU Backend Abstraction

When running on Huawei Ascend NPUs, `PlatformNPU` patches standard torch behaviors, maps CUDA stream properties to NPU streams, loads `libascendcl.so` dynamically for host memory registration (`aclrtHostRegisterV2`), and directs TileLang operations to the `asc` backend.

For comprehensive details, see [Ascend NPU Backend](#7.2).

Sources: [deepinfer/platform.py:86-182](), [csrc/asc_utils.cpp:1-115]()

---

## 4. Native Extensions Build and Pybind11 Integration (`_C`)

DeepInfer exposes low-level hardware utilities, asynchronous memory copies, and profiling graph timers via compiled C++ stubs (`_C`) built using Pybind11. The core entry point `csrc/pybind.cpp` defines the extension module `TORCH_EXTENSION_NAME` and binds three primary submodules: `cuda_utils`, `engine`, and `graph_timer` [csrc/pybind.cpp:7-16](). Type stubs are defined in `deepinfer/_C/__init__.pyi` to ensure static analysis and autocompletion support [deepinfer/_C/__init__.pyi:1-5]().

For comprehensive details on profiling infrastructure and timer implementations, see [Profiling and Timers](#7.3).

Title: Pybind11 Native Extension Registration
```mermaid
graph TD
  A["csrc/pybind.cpp"] --> B["TORCH_EXTENSION_NAME"]
  B --> C["cuda_utils submodule"]
  B --> D["engine submodule"]
  B --> E["graph_timer submodule"]
  C --> F["deepinfer/_C/__init__.pyi"]
  D --> F
  E --> F
```
Sources: [csrc/pybind.cpp:1-17](), [deepinfer/_C/__init__.pyi:1-5]()

---

# Page: Device Memory, IPC and Sync Guards

# Device Memory, IPC and Sync Guards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/asc_utils.cpp](csrc/asc_utils.cpp)
- [csrc/cuda_utils.cpp](csrc/cuda_utils.cpp)
- [csrc/cuda_utils.hpp](csrc/cuda_utils.hpp)
- [deepinfer/_C/cuda_utils.pyi](deepinfer/_C/cuda_utils.pyi)

</details>



## Purpose and Scope
This page covers the low-level platform utilities implemented in DeepInfer for hardware memory management, cross-process tensor sharing via Inter-Process Communication (IPC), shared memory allocation pools, and synchronization debugging guards. These facilities span C++ extensions (`csrc/cuda_utils.cpp`, `csrc/asc_utils.cpp`, `csrc/cuda_utils.hpp`) and Python runtime managers (`deepinfer/utils.py`, `deepinfer/shared_memory.py`) to support multi-process pipeline/tensor parallelism and prevent unintended CPU-GPU synchronizations.

---

## 1. Direct Device Memory Allocation & PyTorch Integration
To bypass PyTorch's internal caching allocator for specialized allocations (such as IPC buffers or persistent weight/cache slots), DeepInfer provides direct driver-level allocation wrappers for both NVIDIA CUDA and Ascend NPU hardware backends.

- **CUDA Backend**: Uses `cuMemAlloc` directly, aligning requested sizes to page boundaries (`4096` bytes) and returning a 1D byte tensor via custom deleters [csrc/cuda_utils.cpp:24-89](). Exposed via pybind11 bindings defined in `csrc/cuda_utils.cpp` [csrc/cuda_utils.cpp:98-107]() and typed in `deepinfer/_C/cuda_utils.pyi` [deepinfer/_C/cuda_utils.pyi:1-18]().
- **Ascend NPU Backend**: Uses `aclrtMalloc` with huge-page first flags (`ACL_MEM_MALLOC_HUGE_FIRST`) [csrc/asc_utils.cpp:83-99](), exposed in `csrc/asc_utils.cpp` [csrc/asc_utils.cpp:108-113]().
- **Blob Wrapper**: Because PyTorch's `torch::from_blob` behaves differently across platforms (especially requiring `at_npu::native::from_blob` on NPU to preserve dtype metadata), a unified helper `make_from_blob` wraps raw device pointers safely [csrc/cuda_utils.hpp:35-45]().

Diagram: Device Memory Allocation Dispatch Flow
```mermaid
graph TD
    A["alloc_tensor(size)"] --> B["deepinfer::cuda::utils::alloc_tensor"]
    B --> C{"Platform Dispatch"}
    C -->|CUDA| D["cuMemAlloc / round_up_page_size"]
    C -->|NPU| E["aclrtMalloc / round_up_page_size"]
    D --> F["make_from_blob"]
    E --> F
    F --> G["torch::Tensor"]

    subpair1[Sources]
    classDef default font-family:monospace;
```
Sources: `[csrc/cuda_utils.cpp:24-89](), [csrc/asc_utils.cpp:83-99](), [csrc/cuda_utils.hpp:35-45](), [deepinfer/_C/cuda_utils.pyi:1-18]()`

---

## 2. Inter-Process Communication (IPC) Export and Import
DeepInfer utilizes CUDA and Ascend IPC handles to share tensor buffers efficiently across separate processes (e.g., in Pipeline Parallelism or tensor broadcasting).

- **`CudaIPCWrapper`**: A Python wrapper [deepinfer/utils.py:52-70]() that validates contiguous memory with a zero storage offset, exports the buffer into platform-specific IPC metadata via `export_ipc_tensor()`, and rebuilds the tensor on the importing rank via `import_ipc_tensor()`.
- **CUDA IPC**: Employs `cudaIpcGetMemHandle` and `cudaIpcOpenMemHandle` with `cudaIpcMemLazyEnablePeerAccess` [csrc/cuda_utils.cpp:34-64]().
- **Ascend IPC**: Employs `aclrtIpcMemGetExportKey` (requiring 2MB address alignment and `ACL_RT_IPC_MEM_EXPORT_FLAG_DISABLE_PID_VALIDATION`) and `aclrtIpcMemImportByKey` with peer access enabled [csrc/asc_utils.cpp:16-72]().

Diagram: IPC Export and Import Flow
```mermaid
graph TD
    A["CudaIPCWrapper.__init__"] --> B["export_ipc_tensor"]
    B --> C["cudaIpcGetMemHandle / aclrtIpcMemGetExportKey"]
    C --> D["ipc_mem_handle_info"]
    D --> E["CudaIPCWrapper.to_tensor"]
    E --> F["import_ipc_tensor"]
    F --> G["cudaIpcOpenMemHandle / aclrtIpcMemImportByKey"]
    G --> H["torch.Tensor View"]

    subpair2[Sources]
    classDef default font-family:monospace;
```
Sources: `[deepinfer/utils.py:52-70](), [csrc/cuda_utils.cpp:34-64](), [csrc/asc_utils.cpp:16-72]()`

---

## 3. Shared Memory Subsystem & Torch Memory Pool
Inter-process communication of control metadata and CPU tensors is managed via POSIX shared memory and a custom lock-protected block allocator.

- **`SharedMemory`**: Wraps `posix_ipc.SharedMemory` and Python's `mmap` to provide a mapped byte buffer with explicit cleanup and unlinking methods [deepinfer/shared_memory.py:24-66]().
- **`SharedTorchMemoryPool`**: Manages a large pre-allocated shared memory buffer (`shared_memory.SharedMemory`) wrapped as a pinned PyTorch tensor [deepinfer/shared_memory.py:80-121](). It coordinates multi-process block allocation using shared numpy/torch storage views for metadata (`starts`, `sizes`, `nexts`, `states`) protected by a `multiprocessing.Lock` [deepinfer/shared_memory.py:122-195]().
- **Host Pinning**: Automatically invokes `PLATFORM.pin_host_memory()` to accelerate Host-to-Device (H2D) DMA transfers [deepinfer/shared_memory.py:119-121]().

Sources: `[deepinfer/shared_memory.py:24-195]()`

---

## 4. CUDA Synchronization Guards and Debug Arbiter
PyTorch's built-in CUDA synchronization debugging mode (`torch.cuda.set_sync_debug_mode`) is a process-global C++ static singleton. DeepInfer introduces `_SyncDebugArbiter` to make synchronization debugging thread-aware and nestable.

- **`_SyncDebugArbiter`**: Tracks per-thread intent stacks (`forbid` vs `allow`) using thread identifiers and a reentrant lock [deepinfer/utils.py:72-110](). The global synchronization mode is synthesized from the top of all active thread stacks: if *any* thread enters an `allow` scope, synchronization is permitted; otherwise, if *any* thread enforces a `forbid` scope, synchronization triggers an error (`"error"`) [deepinfer/utils.py:100-108]().
- **Context Managers**: 
  - `forbid_cuda_sync()`: Raises an error on unexpected CPU-GPU synchronizations [deepinfer/utils.py:119-133](). Can be bypassed globally via the environment variable `DEEPINFER_DISABLE_SYNC_GUARD=1` [deepinfer/utils.py:130-131]().
  - `allow_cuda_sync()`: Temporarily lifts restrictions for legitimate initialization or logging operations [deepinfer/utils.py:135-141]().

Diagram: _SyncDebugArbiter Scope Evaluation
```mermaid
graph TD
    A["forbid_cuda_sync / allow_cuda_sync"] --> B["_SyncDebugArbiter.scope"]
    B --> C["Acquire Lock"]
    C --> D["Push/Pop thread stack"]
    D --> E["_SyncDebugArbiter._apply"]
    E --> F{"Any thread allow?"}
    F -->|Yes| G["torch.cuda.set_sync_debug_mode('default')"]
    F -->|No| H["torch.cuda.set_sync_debug_mode('error')"]

    subpair3[Sources]
    classDef default font-family:monospace;
```
Sources: `[deepinfer/utils.py:72-141](), [tests/test_cuda_sync_guards.py:1-174]()`

---

# Page: Ascend NPU Backend

# Ascend NPU Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/asc_utils.cpp](csrc/asc_utils.cpp)
- [csrc/graph_timer/graph_timer_asc.cpp](csrc/graph_timer/graph_timer_asc.cpp)
- [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py](deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py)

</details>



The purpose of this page is to document the Ascend NPU platform abstraction, runtime patches, C++ source extensions (`csrc/asc_utils.cpp`), hardware topology discovery (`deep_cluster/hardware/ascend.py`), graph timer stubs (`csrc/graph_timer/graph_timer_asc.cpp`), and SIMD/kernel infrastructure tailored for Huawei Ascend NPUs.

## 1. Overview of Ascend NPU Support

DeepInfer abstracts hardware accelerators via a unified runtime framework. When running on Ascend hardware, the framework hooks into standard CUDA/GPU import paths and redirects them to native Ascend NPU operators, ACL memory management utilities, and TileLang-compiled Ascend SIMD kernels.

```mermaid
graph TD
    sub5["ModelExecution"] --> sub4["PlatformDispatchLayer"]
    sub4 --> sub1["npu_ops_patch_imports"]
    sub4 --> sub2["deep_cluster_hardware_ascend"]
    sub1 --> sub3["TileLangAscendBackends"]
    sub2 --> sub6["csrc_asc_utils_cpp"]

    classDef default stroke:#000,fill:none;
```
*Diagram 1: Ascend Backend Integration Architecture bridging natural language components to code entities*

Sources: 
- `deepinfer/npu_ops/__init__.py` [deepinfer/npu_ops/__init__.py:1-12]()
- `deepinfer/npu_ops/patch_imports.py` [deepinfer/npu_ops/patch_imports.py:1-142]()
- `deep_cluster/hardware/ascend.py` [deep_cluster/hardware/ascend.py:1-155]()
- `csrc/asc_utils.cpp` [csrc/asc_utils.cpp:1-115]()

---

## 2. Dynamic Import Patching (`npu_ops.patch_imports`)

To execute models written with CUDA-centric assumptions on Ascend NPU targets without modifying core model source files, DeepInfer implements a dynamic import redirection mechanism in `deepinfer/npu_ops/patch_imports.py`.

### Implementation and Lazy Loading
`patch_imports()` hooks into Python's built-in import system (`builtins.__import__`) via `_hooked_import` [deepinfer/npu_ops/patch_imports.py:55-93](). It accepts a declarative `PatchSpec` dictionary mapping target module attributes to native Ascend sources. 

```mermaid
graph LR
    A["PythonImport"] --> B{"_hooked_import"}
    B -->|MatchesPatchSpec| C["LazyProxy"]
    B -->|MissesPatch| D["StandardImport"]
    C --> E["LoadAscendNPUModule"]

    classDef default stroke:#000,fill:none;
```
*Diagram 2: Lazy Import Interception Flow associating system events with `_hooked_import` and `Lazy` proxy functions*

The `Lazy` class defers module loading until an attribute or call is actually evaluated at runtime:
* **Lazy Proxy**: `Lazy` intercepts `__call__` and `__getattr__` to load the underlying Ascend module on demand [deepinfer/npu_ops/patch_imports.py:33-53]().
* **Circular Protection**: If a patched module imports itself internally, the hook bypasses redirection and returns the original target module object [deepinfer/npu_ops/patch_imports.py:87-90]().

Sources:
- `deepinfer/npu_ops/patch_imports.py` [deepinfer/npu_ops/patch_imports.py:1-142]()
- `deepinfer/npu_ops/__init__.py` [deepinfer/npu_ops/__init__.py:1-12]()

---

## 3. Hardware Discovery and Topology (`deep_cluster.hardware.ascend`)

The `deep_cluster` module handles hardware enumeration, NUMA affinity binding, and device node discovery for Ascend clusters.

### Device and Topology Detection
`deep_cluster/hardware/ascend.py` detects Ascend NPU devices by scanning `/dev/davinci_manager`, inspecting `/sys/class/ubcore` sysfs entries for `ub_totalues`, or enumerating `/dev/davinci*` device nodes [deep_cluster/hardware/ascend.py:17-68]().

| Function / Symbol | File Location | Role |
| :--- | :--- | :--- |
| `is_available()` | `deep_cluster/hardware/ascend.py:61-68` | Checks if Ascend NPU device nodes or `ubcore` total UEs are present. |
| `discover_npu_devices()` | `deep_cluster/hardware/ascend.py:71-86` | Enumerates physical NPU IDs, device directories, and NUMA nodes. |
| `device_numa_node()` | `deep_cluster/hardware/ascend.py:130-145` | Resolves CPU NUMA affinities via `npu-smi` topologies or sysfs fallback. |
| `IS_NPU` | `deep_cluster/hardware/ascend.py:153` | Boolean flag indicating runtime execution on Ascend hardware. |

Sources:
- `deep_cluster/hardware/ascend.py` [deep_cluster/hardware/ascend.py:1-155]()

---

## 4. Ascend NPU Memory Management, IPC and C++ Extensions (`csrc/asc_utils.cpp`)

The C++ extension layer (`csrc/asc_utils.cpp`) provides low-level Ascend Runtime (ACL) bindings exposed to Python via Pybind11. It handles tensor allocation, asynchronous device-to-device memory copies, and inter-process communication (IPC) for context parallelism (CP) and tensor parallelism (TP).

### Key Functions and IPC Handling
* **`alloc_tensor()`**: Allocates 1D byte tensors on the NPU using `aclrtMalloc` with `ACL_MEM_MALLOC_HUGE_FIRST`, aligned to page boundaries [csrc/asc_utils.cpp:88-99]().
* **`export_ipc_tensor()`**: Exports an NPU memory handle via `aclrtMemGetExportKey` with `ACL_RT_IPC_MEM_EXPORT_FLAG_DISABLE_PID_VALIDATION`. It validates that pointers are 2MB-aligned as required by ACL [csrc/asc_utils.cpp:56-72]().
* **`import_ipc_tensor()`**: Imports remote NPU memory handles using `aclrtMemImportByKey` with `ACL_RT_IPC_MEM_IMPORT_FLAG_ENABLE_PEER_ACCESS` to enable peer-to-peer cross-card access for context parallel fan-out [csrc/asc_utils.cpp:32-54]().
* **`cuda_copy_async()`**: Performs asynchronous device-to-device memory copies via `aclrtMemcpyAsync` [csrc/asc_utils.cpp:101-104]().
* **`get_current_stream()`**: Retrieves the current NPU stream from `c10_npu::getCurrentNPUStream()` [csrc/asc_utils.cpp:106-107]().

Sources:
- `csrc/asc_utils.cpp` [csrc/asc_utils.cpp:1-115]()

---

## 5. Graph Timer Stubs for Ascend (`csrc/graph_timer/graph_timer_asc.cpp`)

To maintain code compatibility across different hardware backends, DeepInfer defines graph timing bindings for Ascend via `csrc/graph_timer/graph_timer_asc.cpp`. 

### Implementation Status
Currently, graph timer primitives on Ascend (`EventHandle`, `EventRecordNodeHandle`, and `GraphHandle`) act as stubs that raise `std::runtime_error("NPU graph timer primitives are not implemented yet")` when invoked [csrc/graph_timer/graph_timer_asc.cpp:7-44](). This prevents compilation errors while isolating graph capture telemetry features to CUDA environments.

Sources:
- `csrc/graph_timer/graph_timer_asc.cpp` [csrc/graph_timer/graph_timer_asc.cpp:1-45]()

---

## 6. TileLang Ascend Kernel Library (`asc/`) and Comparison with CUDA

DeepInfer implements performance-critical operators using TileLang with Ascend NPU extensions (`tilelang.ascend.language`). These kernels leverage vector SIMD intrinsics and memory DMA abstractions. The directory `deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py` marks the package root for Ascend-specific TileLang modules.

Sources:
- `deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py` [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py:1-3]()

---

## 7. Summary of Key Code Symbols

* **`patch_imports`**: Dynamic import rewriter for substituting CUDA modules with Ascend equivalents [deepinfer/npu_ops/patch_imports.py:96-142]().
* **`Lazy`**: Deferred module loader proxy used during import interception [deepinfer/npu_ops/patch_imports.py:33-53]().
* **`discover_npu_devices`**: Hardware enumeration routine querying `ubcore` and davinci nodes [deep_cluster/hardware/ascend.py:71-86]().
* **`alloc_tensor`**: C++ extension allocating page-aligned NPU byte tensors via `aclrtMalloc` [csrc/asc_utils.cpp:88-99]().
* **`export_ipc_tensor` / `import_ipc_tensor`**: C++ routines managing NPU IPC memory handles and peer access [csrc/asc_utils.cpp:32-72]().
* **`EventHandle` / `GraphHandle`**: Ascend graph timer stubs indicating unimplemented NPU graph timing primitives [csrc/graph_timer/graph_timer_asc.cpp:7-44]().

Sources:
- `deepinfer/npu_ops/patch_imports.py` [deepinfer/npu_ops/patch_imports.py:33-142]()
- `deep_cluster/hardware/ascend.py` [deep_cluster/hardware/ascend.py:71-86]()
- `csrc/asc_utils.cpp` [csrc/asc_utils.cpp:32-99]()
- `csrc/graph_timer/graph_timer_asc.cpp` [csrc/graph_timer/graph_timer_asc.cpp:7-44]()
- `deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py` [deepinfer/model_executor/layers/tilelang_ops/asc/__init__.py:1-3]()

---

# Page: Profiling and Timers

# Profiling and Timers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/graph_timer/graph_timer.hpp](csrc/graph_timer/graph_timer.hpp)
- [csrc/graph_timer/graph_timer_cuda.cpp](csrc/graph_timer/graph_timer_cuda.cpp)
- [csrc/graph_timer/pybind.cpp](csrc/graph_timer/pybind.cpp)
- [deepinfer/_C/graph_timer.pyi](deepinfer/_C/graph_timer.pyi)
- [deepinfer/logger.py](deepinfer/logger.py)

</details>



This page details the profiling and timing infrastructure in DeepInfer, covering CPU timers, CUDA graph profiling primitives, native C++ extensions (`graph_timer`), ping-pong event buffering, and logging utilities.

---

## 1. Timer Hierarchy and CPU Profiling (`BaseTimer`, `CPUTimer`)

DeepInfer structures its timing statistics around a common base class, `BaseTimer`, which maintains accumulated runtimes, call counts, latest durations, and peak durations.

The CPU profiling component, `CPUTimer`, wraps arbitrary execution blocks using a context manager. It records wall-clock time via `time.perf_counter()` and bridges into PyTorch's internal profiler by emitting a `torch.profiler.record_function` annotation prefixed with `deepinfer:`.

```mermaid
graph TD
    A["BaseTimer"] -->|inherits| B["CPUTimer"]
    A -->|inherits| C["CUDAGraphTimer"]
    B -->|uses| D["time.perf_counter"]
    B -->|uses| E["torch.profiler.record_function"]
```
*Title: Timer Class Hierarchy and CPU Record Flow*

Sources: `[deepinfer/logger.py:1-174]()`

---

## 2. CUDA Graph Timers and Ping-Pong Event Buffers

Profiling kernel execution inside instantiated CUDA graphs requires bypassing standard eager-mode event recording because graph nodes are immutable post-capture. DeepInfer implements `CUDAGraphTimer` to map, bind, and dynamically swap event records across replay iterations.

### Warmup and Registration
During the warmup phase, record calls create initial `EventHandle` instances and record them with the external capture flag enabled. Once the graph is captured and instantiated, `register_graph()` inspects the raw graph nodes using the `_C.graph_timer` extension, filters for `cudaGraphNodeTypeEventRecord` nodes, and matches their underlying events to probe names `[csrc/graph_timer/graph_timer_cuda.cpp:67-85]()`.

### Ping-Pong Event Buffering
To avoid read-after-write hazards on event timestamps during concurrent graph replays, `CUDAGraphTimer` maintains a dual-buffer system managed via pending buffer queues. Right before graph replay, `flip_event_buffer()` cycles between buffer indices and updates the graph execution instance using `EventRecordNodeHandle.set_event()` `[csrc/graph_timer/graph_timer_cuda.cpp:57-60]()`.

```mermaid
graph TD
    A["flip_event_buffer"] -->|swaps buffer index| B["next_buffer ^= 1"]
    B -->|selects target buffer| C["self.events[buffer]"]
    C -->|updates node via C++ API| D["EventRecordNodeHandle.set_event"]
    D -->|modifies graph exec| E["cudaGraphExecEventRecordNodeSetEvent"]
```
*Title: Ping-Pong Event Buffer Management Flow*

Sources: `[csrc/graph_timer/graph_timer_cuda.cpp:57-90]()`

---

## 3. Native `graph_timer` C++ Extension (`_C.graph_timer`)

The `graph_timer` extension exposes low-level CUDA graph inspection and event manipulation structures to Python `[csrc/graph_timer/graph_timer.hpp:1-87]()`. It is exposed via Pybind11 modules `[csrc/graph_timer/pybind.cpp:1-31]()` and stubbed for type checking `[deepinfer/_C/graph_timer.pyi:1-61]()`.

### Core C++ Classes

| Class Name | Primary Role | Key Methods |
| :--- | :--- | :--- |
| `GraphHandle` | Wraps raw CUDA graph and execution instances (`cudaGraph_t`, `cudaGraphExec_t`) extracted from Python graph objects. | `get_event_record_nodes()` `[csrc/graph_timer/graph_timer.hpp:15-31]()` |
| `EventHandle` | Wraps `cudaEvent_t` handles for asynchronous measurements and synchronization. | `record()`, `synchronize()`, `query()`, `elapsed_time()` `[csrc/graph_timer/graph_timer.hpp:33-66]()` |
| `EventRecordNodeHandle` | Represents an event record node within a captured CUDA graph execution plan. | `get_event()`, `set_event()` `[csrc/graph_timer/graph_timer.hpp:68-83]()` |

### Platform Specific Implementations
* **CUDA Backend (`graph_timer_cuda.cpp`)**: Directly interacts with the CUDA Driver/Runtime API (e.g., `cudaEventCreate`, `cudaEventRecordWithFlags`, `cudaGraphGetNodes`, `cudaGraphExecEventRecordNodeSetEvent`) `[csrc/graph_timer/graph_timer_cuda.cpp:11-90]()`. Error states such as `cudaErrorNotReady` during `query()` are cleanly intercepted and cleared via `cudaGetLastError()` `[csrc/graph_timer/graph_timer_cuda.cpp:26-35]()`.
* **Ascend NPU Backend (`graph_timer_asc.cpp`)**: Raises explicit `std::runtime_error` exceptions indicating that NPU graph timer primitives are not yet supported `[csrc/graph_timer/graph_timer_asc.cpp:1-45]()`.

```mermaid
graph TD
    A["pymodule_init"] -->|registers class| B["EventHandle"]
    A -->|registers class| C["EventRecordNodeHandle"]
    A -->|registers class| D["GraphHandle"]
    B -->|invokes| E["cudaEventRecordWithFlags"]
    C -->|invokes| F["cudaGraphExecEventRecordNodeSetEvent"]
    D -->|invokes| G["cudaGraphGetNodes"]
```
*Title: Python-to-C++ Dispatch for Native Graph Timers*

Sources: `[csrc/graph_timer/graph_timer.hpp:1-87]`, `[csrc/graph_timer/graph_timer_cuda.cpp:1-90]`, `[csrc/graph_timer/pybind.cpp:1-31]()`

---

## 4. Logging and Crash Traceback Integration

DeepInfer's logging subsystem (`deepinfer/logger.py`) complements profiling by formatting timestamps, log levels, and multi-line messages with microsecond precision `[deepinfer/logger.py:33-69]()`. 

To assist debugging performance anomalies and abrupt process terminations, the logger installs custom exception hooks (`install_excepthook`) and process mixins (`SpawnProcessWithCrashHeader`, `ForkProcessWithCrashHeader`) that capture uncaught thread/process exceptions, log timestamps with process/thread identifiers, and output full stack traces before exit `[deepinfer/logger.py:115-174]()`.

Sources: `[deepinfer/logger.py:33-174]()`

---

# Page: Testing, Evaluation and Developer Workflow

# Testing, Evaluation and Developer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This page provides an overview of the test suites, the evaluation harness (`eval/`), and the developer workflow/build tools for DeepInfer. 

For detailed information, see the child pages:
- [Test Suites and Correctness Guarantees](#8.1) — Covers `tests/` layout, batch-invariance and sampler determinism tests, offline inference PPL baselines, and the kernel conftest/pytest-in-source pattern.
- [Evaluation Harness (eval/)](#8.2) — Covers `eval/run_eval.py`, loaders/encoders, judge and scoring protocols, AIME/GPQA/HLE benchmarks, and `run.sh` scripts [eval/README.md:1-171]().
- [Build System and Contributing](#8.3) — Covers `setup.py`, Makefiles, build scripts, vendor submodules, stub generation, linters (`clang-format`, `pyproject.toml`), `CONTRIBUTING`, and `LICENSE` [CONTRIBUTING.md:1-50]().

---

## High-Level Overview

DeepInfer relies on an extensive testing framework and offline benchmark suite to guarantee accuracy, throughput, and cross-platform numerical stability across NVIDIA and Ascend backends [CONTRIBUTING.md:38-41]().

```mermaid
graph TD
    A["Developer Workflow"] --> B["Build & Setup: setup.py, build.sh"]
    A --> C["Lint & Format: clang-format [CONTRIBUTING.md:20](), pyproject.toml [CONTRIBUTING.md:11]()"]
    
    D["Test Suites (tests/)"] --> E["Batch Invariance: tests/models/test_batch_invariant.py"]
    D --> F["Sampler Correctness: tests/models/test_sampler.py"]
    D --> G["Vision-Language: tests/models/test_ve_batch_invariant.py"]
    
    H["Evaluation Harness (eval/)"] --> I["Generation: eval/run_eval.py"]
    H --> J["Scoring: eval/score.py (LLM / Rule Judges)"]
    H --> K["Benchmarks: AIME, HLE, GPQA"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: [CONTRIBUTING.md:11-20, 38-41](), [tests/models/test_batch_invariant.py:1-7](), [tests/models/test_sampler.py:1-10](), [tests/models/test_ve_batch_invariant.py:1-14]() *

---

## 1. Test Suites and Correctness Guarantees

The `tests/` directory houses regression tests, correctness suites for TileLang kernels, and deterministic execution validators [CONTRIBUTING.md:29-31](). Key components include:
- **Batch-Invariance Testing:** Ensures that outputs remain bitwise identical when executed in large batched scenarios versus single-request runs [tests/models/test_batch_invariant.py:1-8]().
- **Sampler Determinism & KS Tests:** Uses randomized Probability Integral Transform (PIT) combined with Kolmogorov-Smirnov (KS) testing to verify that sampling multinomial outputs adhere strictly to data distributions [tests/models/test_sampler.py:1-10]().
- **Vision-Language Batch Invariance:** Validates ViT, downsampling, and alignment layers under mixed-shape and single-shape batching strategies [tests/models/test_ve_batch_invariant.py:1-14]().

For detailed test organization, see [Test Suites and Correctness Guarantees](#8.1).

Sources:
- [tests/models/test_batch_invariant.py:1-116]()
- [tests/models/test_sampler.py:1-197]()
- [tests/models/test_ve_batch_invariant.py:1-136]()

---

## 2. Evaluation Harness (`eval/`)

The evaluation framework in `eval/` provides offline evaluation pipelines for benchmark tasks such as AIME 2026, Humanities and Logic Evaluation (HLE), and GPQA Diamond [eval/README.md:1-18](). 

The evaluation pipeline is decoupled into two discrete stages:
1. **Generation (`run_eval.py`):** Submits batches to the engine and writes raw model outputs to `outputs/` [eval/README.md:6-9, 25]().
2. **Scoring (`score.py`):** Reads generated raw outputs and computes **Pass@1** using either rule-based grading or LLM judge services (`eval/common/judge.py`) [eval/README.md:8-11, 26, 160-164]().

```mermaid
graph LR
    subcode["Dataset JSONL (aime, hle, gpqa)"] --> gen["Generation: eval/run_eval.py"]
    gen --> raw["Raw Outputs: outputs/raw_rank*.jsonl"]
    raw --> score["Scoring: eval/score.py"]
    score --> judge["Judge Module: eval/common/judge.py"]
    judge --> metrics["Metrics Report (Pass@1, Pass@k)"]
```
*Sources: [eval/README.md:6-9, 25-26](), [eval/score.py:27-40](), [eval/common/judge.py:78-80]() *

For detailed dataset requirements, prompt templates, and scoring configuration, see [Evaluation Harness (eval/)](#8.2).

Sources:
- [eval/README.md:1-171]()
- [eval/score.py:1-163]()
- [eval/common/judge.py:1-116]()

---

## 3. Build System, Developer Tools and Contributing

DeepInfer builds as an in-tree extension utilizing standard python build setups and script wrappers [CONTRIBUTING.md:3-25](). 

- **Formatting and Code Style:** Code quality is maintained through `pyproject.toml` configuration [CONTRIBUTING.md:11](), Ruff check tools [CONTRIBUTING.md:14-15](), and `clang-format` scripts (`scripts/format_csrc.sh`) for C++ code under `csrc/` [CONTRIBUTING.md:20]().
- **Core Test Markers:** Lightweight pytest runs use `@pytest.mark.ci` and `@pytest.mark.ci_npu` markers to segregate target hardware testing [CONTRIBUTING.md:38-41]().

For build instructions, vendor submodules management, and contribution policies, see [Build System and Contributing](#8.3).

Sources:
- [CONTRIBUTING.md:1-50]()

---

# Page: Test Suites and Correctness Guarantees

# Test Suites and Correctness Guarantees

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [deepinfer/model_executor/layers/sampler.py](deepinfer/model_executor/layers/sampler.py)

</details>



## Purpose and Scope
This page details the testing infrastructure, verification strategies, and correctness guarantees implemented in DeepInfer. The test suite ensures that distributed execution, dynamic batching, advanced sampling, vision processing, and custom TileLang/DeepGEMM kernels maintain bitwise determinism and numerical parity across NVIDIA GPUs and Huawei Ascend NPUs [CONTRIBUTING.md:1-51] [tests/models/test_offline_inference.py:1-33]().

---

## 1. Test Directory Layout (`tests/`)
The repository organizes tests into functional domains under `tests/`, complemented by in-source test packages within model executor layers [CONTRIBUTING.md:27-33]():
- `tests/models/`: End-to-end regression tests, offline inference PPL evaluations, batch invariance tests, and sampler statistical verification [tests/models/offline_decode_ppl.json:1-90]().
- `deepinfer/model_executor/layers/tilelang_ops/`: In-source kernel unit tests, performance benchmarks, and GPU memory profiling [deepinfer/model_executor/layers/tilelang_ops/conftest.py:1-72]().

Tests are categorized using core markers defined in [CONTRIBUTING.md:34-41]():
- Use `@pytest.mark.ci` for GPU core tests [CONTRIBUTING.md:38-38]().
- Use `@pytest.mark.ci_npu` for NPU-only core tests [CONTRIBUTING.md:39-39]().
- Apply both `@pytest.mark.ci` and `@pytest.mark.ci_npu` to tests that must run on both GPUs and NPUs [CONTRIBUTING.md:40-41]().

```
tests/
├── models/
│   ├── test_batch_invariant.py     # Batched vs single generation comparisons
│   ├── test_sampler.py             # KS test and PIT sampler verification
│   ├── test_ve_batch_invariant.py  # Vision encoder batch invariance
│   ├── test_offline_inference.py   # Short-context PPL baseline checks
│   ├── test_offline_inference_long.py # Long-context PPL regression
│   └── offline_decode_ppl.json     # Multi-platform golden PPL baselines
└── deepinfer/model_executor/layers/tilelang_ops/
    └── conftest.py                 # TileLang plugin integration & worker binding
```

```mermaid
graph TD
    A["Test Suites Root: tests/"] --> B["tests/models/"]
    A --> C["deepinfer/model_executor/layers/tilelang_ops/"]
    B --> D["test_batch_invariant.py"]
    B --> E["test_sampler.py"]
    B --> F["test_offline_inference.py"]
    B --> G["offline_decode_ppl.json"]
    C --> H["conftest.py"]
    C --> I["Kernel Implementations"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [CONTRIBUTING.md:27-50](), [tests/models/test_offline_inference.py:1-33](), [tests/models/offline_decode_ppl.json:1-90](), [deepinfer/model_executor/layers/tilelang_ops/conftest.py:1-72]()

---

## 2. Batch-Invariance and Sampler Determinism Tests
DeepInfer provides strict guarantees for batch invariance (`DEEPINFER_BATCH_INVARIANT=1`) and deterministic sampling [tests/models/test_batch_invariant.py:1-116]() [tests/models/test_sampler.py:1-197](). These guarantees are validated by dedicated test modules.

### Batch Invariance (`test_batch_invariant.py`)
The test runner validates that executing prompts within a dynamic batched workload yields token-ids, logprobs, and top-k logprobs identical to running each sequence individually.
- Invokes `_run_batch_invariant` inside distributed subprocesses [tests/models/test_batch_invariant.py:52-106]().
- Sets `DEEPINFER_BATCH_INVARIANT=1` and enforces deterministic algorithm choices in runtime configuration [deepinfer/worker/runtime_config.py:54-69]().

### Sampler Correctness via KS Test and PIT (`test_sampler.py`)
Sampler verification uses a Kolmogorov-Smirnov (KS) test combined with randomized Probability Integral Transform (PIT) on `sum_smaller_probs` [tests/models/test_sampler.py:78-95]():
1. Generates rollouts across multiple sampling configurations (greedy, top-p, temperature) [tests/models/test_sampler.py:40-46]().
2. Extracts `sum_smaller_probs` and `token_logprobs` for each generated token [tests/models/test_sampler.py:78-95]().
3. Computes the randomized uniform variate $U = \text{clip}(\text{SSP} - P \cdot \text{Uniform}(0, 1), 0, 1)$ [tests/models/test_sampler.py:90-95]().
4. Evaluates uniformity using the KS survival function with finite-sample corrections [tests/models/test_sampler.py:51-75]().

### Vision Encoder Batch Invariance (`test_ve_batch_invariant.py`)
Validates that inline vision encoder (ViT, downsample, aligner) embedding outputs are bitwise identical (`torch.equal`) regardless of batch size or mixed-shape composition [tests/models/test_ve_batch_invariant.py:2-136]().

```mermaid
graph TD
    A["test_batch_invariant.py"] -->|"DEEPINFER_BATCH_INVARIANT=1"| B["Batched Generation Execution"]
    A --> C["Single-Sequence Execution"]
    B --> D["Bitwise Comparison: token_ids / logprobs"]
    C --> D
    E["test_sampler.py"] --> F["Rollout Generation"]
    F --> G["PIT + KS Test on sum_smaller_probs"]
    G --> H["Uniformity p-value Validation"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [tests/models/test_batch_invariant.py:1-116](), [tests/models/test_sampler.py:1-197](), [tests/models/test_ve_batch_invariant.py:1-136](), [deepinfer/worker/runtime_config.py:54-69]()

---

## 3. Offline Inference PPL Baselines
To prevent accuracy regressions, offline inference execution is measured against platform-specific, rank-indexed golden perplexity files [tests/models/test_offline_inference.py:35-46]().

- **Golden Baselines**: Stored in `tests/models/offline_decode_ppl.json` for both `nvidia` and `ascend` platforms under `long` and `short` workloads [tests/models/offline_decode_ppl.json:1-90]().
- **Parallel Workloads**: Bound to explicit EP/CP configurations (e.g., EP4/CP2 on NVIDIA, EP16/CP8 on Ascend) with data-parallel size `DP_SIZE` [tests/models/test_offline_inference.py:22-30]().
- **Execution Workflow**:
  1. `_collect_offline_ppls` invokes `examples/offline_inference.py` as a subprocess [tests/models/test_offline_inference.py:101-136]().
  2. Parses generated decode perplexities via `_parse_decode_ppls` using regular expressions matching `DP <rank>; ... decode_ppl=<value>` [tests/models/test_offline_inference.py:49-60]().
  3. Asserts exact matching against expected values per DP rank [tests/models/test_offline_inference.py:139-158]().
- **Long Context Regression**: `tests/models/test_offline_inference_long.py` runs separate long-context regression checks tagged with `pytest.mark.long_context` [tests/models/test_offline_inference_long.py:1-16]().

```mermaid
graph TD
    A["test_offline_inference.py"] -->|"Subprocess Launch"| B["examples/offline_inference.py"]
    B --> C["Extract decode_ppl via regex"]
    C --> D["Read offline_decode_ppl.json"]
    D -->|"Platform & Workload Match"| E{"Compare Actual vs Expected"}
    E -->|"Exact Match"| F["Test Passed"]
    E -->|"Mismatch"| G["Assertion Error: Stale Baseline"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [tests/models/test_offline_inference.py:1-158](), [tests/models/test_offline_inference_long.py:1-16](), [tests/models/offline_decode_ppl.json:1-90]()

---

## 4. Kernel Testing & The `pytest-in-source` Conftest Pattern
TileLang and native kernel tests located in `deepinfer/model_executor/layers/tilelang_ops/` utilize an in-source `conftest.py` pattern to integrate with the `tile_kernels` testing plugin suite without triggering premature CUDA/NPU initialization [deepinfer/model_executor/layers/tilelang_ops/conftest.py:1-19]().

### Key Mechanisms in `conftest.py`
- **Worker GPU Binding**: `_bind_worker_gpu()` inspects `PYTEST_XDIST_WORKER` and assigns appropriate visible device indices via `CUDA_VISIBLE_DEVICES` and `ASCEND_RT_VISIBLE_DEVICES` at import time using lightweight hardware queries (`deep_cluster.hardware`) [deepinfer/model_executor/layers/tilelang_ops/conftest.py:30-46]().
- **Environment Configuration**: Configures plugin directories and assertion limits for benchmarking and GPU memory profiling [deepinfer/model_executor/layers/tilelang_ops/conftest.py:48-63]():
  - `TK_BENCHMARK_BASELINES_DIR` [deepinfer/model_executor/layers/tilelang_ops/conftest.py:48-52]()
  - `TK_GPU_MEM_PROFILES_DIR` [deepinfer/model_executor/layers/tilelang_ops/conftest.py:53-58]()
- **Custom Collection Hook (`pytest_collect_file`)**: Because test files within `tilelang_ops/` do not follow the standard `test_*.py` naming convention, `pytest_collect_file` directly collects any `.py` file containing `def test_` when passed to pytest [deepinfer/model_executor/layers/tilelang_ops/conftest.py:74-98]().
- **Kernel Availability Wrapper (`pytest_runtest_call`)**: Intercepts `KernelUnavailableError` exceptions raised when a backend lacks a specific kernel implementation, automatically skipping the test on non-NVIDIA platforms [deepinfer/model_executor/layers/tilelang_ops/conftest.py:100-113]().

```mermaid
graph TD
    A["pytest deepinfer/model_executor/layers/tilelang_ops"] --> B["conftest.py: pytest_collect_file"]
    B -->|"Custom Module Collection"| C["Inspects *.py for def test_"]
    D["pytest xdist worker startup"] --> E["conftest.py: _bind_worker_gpu()"]
    E -->|"Parse PYTEST_XDIST_WORKER"| F["Set CUDA_VISIBLE_DEVICES / ASCEND_RT_VISIBLE_DEVICES"]
    G["Test Execution"] --> H["conftest.py: pytest_runtest_call"]
    H -->|"KernelUnavailableError on NPU"| I["pytest.skip()"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
Sources: [deepinfer/model_executor/layers/tilelang_ops/conftest.py:1-113]()

---

## 5. Summary of Natural Language to Code Entity Mapping

| Natural Language Concept | Code Entity / Path | Role |
| :--- | :--- | :--- |
| Batch-Invariance Test | `tests/models/test_batch_invariant.py` | Validates batched vs single execution identity |
| Sampler KS Test | `tests/models/test_sampler.py` | Verifies sampling distribution via PIT & KS survival |
| Vision Encoder Invariance | `tests/models/test_ve_batch_invariant.py` | Ensures ViT embed bitwise stability across shapes |
| Offline PPL Golden | `tests/models/offline_decode_ppl.json` | Stores reference per-rank perplexity baselines |
| Kernel Conftest Pattern | `deepinfer/model_executor/layers/tilelang_ops/conftest.py` | Configures xdist GPU binding and test collection for TileLang |

Sources: [CONTRIBUTING.md:1-50](), [tests/models/test_batch_invariant.py:1-116](), [tests/models/test_sampler.py:1-197](), [tests/models/test_ve_batch_invariant.py:1-136](), [tests/models/offline_decode_ppl.json:1-90](), [deepinfer/model_executor/layers/tilelang_ops/conftest.py:1-113]()

---

# Page: Evaluation Harness (eval/)

# Evaluation Harness (eval/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deepinfer/hugging_face/tokenizer.py](deepinfer/hugging_face/tokenizer.py)

</details>



The evaluation harness in DeepInfer provides offline batch evaluation infrastructure for complex reasoning and multimodal benchmarks, specifically **AIME 2026**, **GPQA Diamond**, and **Humanities/Hard Evaluation (HLE)** [eval/README.md:1-4](). The system decouples generation from scoring into two distinct stages: a generation phase that submits every request to the DeepInfer engine in a single batch and records raw outputs to disk, and a scoring phase that parses answers and computes Pass@1 metrics using rule-based criteria or LLM judges [eval/README.md:6-11]().

---

## 1. Harness Architecture and Data Flow

The evaluation pipeline bridges natural language prompts and model chat templates to the DeepInfer offline inference engine (`examples/_config.py`), storing serialized rollouts for downstream grading.

**Figure 1**: "Evaluation pipeline bridging natural language prompts to code entities in eval/ and examples/"
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputData[""Dataset JSONL (aime/hle/gpqa)""]
        PromptTpl[""Benchmark Prompt Template (bench.py)""]
        Encoder[""Checkpoint Chat Encoder (encoding.py)""]
    end

    subgraph "Code Entity Space"
        Loader[""eval/common/loader.py:load_bench()""]
        RunEval[""eval/run_eval.py:run_rank()""]
        Engine[""examples/_config.py:create_llm()""]
        RawOut[""outputs/[bench]/[tag]/raw_rank*.jsonl""]
        Score[""eval/score.py:score_run()""]
        Judge[""eval/common/judge.py:judge_answers()""]
        Summary[""outputs/[bench]/[tag]/summary.json""]
    end

    InputData -->|""Problem row""| Loader
    Loader -->|""Benchmark Module""| RunEval
    RunEval --> PromptTpl
    PromptTpl --> Encoder
    Encoder -->|""Rendered Message""| Engine
    Engine -->|""Model Rollouts""| RawOut
    RawOut --> Score
    Score --> Judge
    Judge --> Summary
```
Sources: `eval/README.md:21-35` [eval/README.md:21-35](), `eval/common/loader.py:12-25` [eval/common/loader.py:12-25](), `eval/common/encoder.py:9-24` [eval/common/encoder.py:9-23](), `eval/run_eval.py:160-169` [eval/run_eval.py:160-169](), `eval/score.py:87-124` [eval/score.py:87-124](), `eval/common/judge.py` [eval/common/judge.py]()

---

## 2. Generation Entry Point (`eval/run_eval.py`)

The generation stage is orchestrated via `eval/run_eval.py`, which sets up benchmark parameters, initializes environment variables for speculative decoding and expert parallelism, renders prompt messages using checkpoint-specific encoders, and dispatches inference requests.

### Configuration & Environment Setup
`eval/run_eval.py` defines default sample counts, temperatures, and top-p values per benchmark via `BENCH_DEFAULTS` [eval/run_eval.py:23-27](). Reasoning effort can be configured via integer levels (1–100) or named tokens (`low`, `high`, `max`) [eval/run_eval.py:33-43]().

```python
BENCH_DEFAULTS = {
    "aime": {"n_sample": 32, "temperature": 1.0, "top_p": 1.0},
    "hle": {"n_sample": 1, "temperature": 1.0, "top_p": 1.0},
    "gpqa": {"n_sample": 8, "temperature": 1.0, "top_p": 1.0},
}
```
Sources: `eval/run_eval.py:23-27` [eval/run_eval.py:23-27]()

Before initializing the engine, `_setup_env()` enables next-token prediction speculative decoding (`DEEPINFER_USE_NEXTN_DECODE=5`) and variable-length MTP (`DEEPINFER_ENABLE_MTP_VARLEN=1`), along with expert parallel load balancing (EPLB) [eval/run_eval.py:118-134]().

**Figure 2**: "Initialization flow for evaluation environment variables and engine loading in eval/run_eval.py"
```mermaid
graph TD
    CmdArgs[""CLI Arguments (run_eval.py)""] --> SetupEnv[""_setup_env()""]
    SetupEnv --> MTP[""Set DEEPINFER_USE_NEXTN_DECODE=5 & MTP_VARLEN=1""]
    MTP --> CommonEnv[""examples/_config.py:setup_common_env()""]
    CommonEnv --> LoadEnc[""common.encoder.load_encoder()""]
    LoadEnc --> LoadBench[""common.loader.load_bench()""]
    LoadBench --> EngineExec[""Run Offline Inference Engine""]
```
Sources: `eval/run_eval.py:118-169` [eval/run_eval.py:118-169](), `examples/_config.py` [examples/_config.py]()

---

## 3. Benchmarks, Loaders, and Encoders

The framework implements three primary reasoning and domain benchmarks under `eval/`: AIME 2026 (`aime/`), GPQA Diamond (`gpqa/`), and HLE (`hle/`) [eval/README.md:13-17](). Each benchmark module implements a unified interface consisting of `load()`, `build_records()`, `extract_answer_with_source()`, and `score_rollout()`.

### Benchmark Characteristics

| Benchmark | Default `n_sample` | Default Temperature | Answer Extraction Rule | Primary Grading Mode |
| :--- | :---: | :---: | :--- | :--- |
| **AIME 2026** | 32 | 1.0 | Last `\boxed{}` or tail integer | Rule / LLM Judge [eval/run_eval.py:24](), [eval/aime/bench.py:127-136]() |
| **HLE** | 1 | 1.0 | Last `Answer:` line in 3-part format | LLM Judge (Required) [eval/run_eval.py:25](), [eval/hle/bench.py:153-164]() |
| **GPQA Diamond** | 8 | 1.0 | `ANSWER: [A-D]`, `\boxed{}`, or tail letter | Rule / LLM Judge [eval/run_eval.py:26](), [eval/gpqa/bench.py:116-130]() |

Sources: `eval/run_eval.py:23-27` [eval/run_eval.py:23-27](), `eval/aime/bench.py` [eval/aime/bench.py](), `eval/hle/bench.py` [eval/hle/bench.py](), `eval/gpqa/bench.py` [eval/gpqa/bench.py]()

### Encoders and Dynamic Imports
Chat prompts are rendered using the checkpoint's native encoder script located at `<checkpoint>/encoding/encoding.py` [eval/README.md:46-48](). The loader utility `eval/common/encoder.py` uses `importlib.util` to load this module dynamically at runtime [eval/common/encoder.py:9-23](). Similarly, benchmark modules are dynamically loaded via `eval/common/loader.py` [eval/common/loader.py:12-25]().

**Figure 3**: "Dynamic module loading pattern for benchmark datasets and checkpoint chat encoders"
```mermaid
graph TD
    SubLoader[""eval/common/loader.py:load_bench()""] --> CheckBench[""Verify benchmark in SUPPORTED ('aime', 'hle', 'gpqa')""]
    CheckBench --> ExecBench[""Load eval/[name]/bench.py via importlib""]
    
    SubEncoder[""eval/common/encoder.py:load_encoder()""] --> ResolveModel[""examples/_config.py:resolve_model_path()""]
    ResolveModel --> CheckEnc[""Verify <checkpoint>/encoding/encoding.py""]
    CheckEnc --> ExecEnc[""Load encoding module via importlib""]
```
Sources: `eval/common/loader.py:12-25` [eval/common/loader.py:12-25](), `eval/common/encoder.py:9-24` [eval/common/encoder.py:9-23](), `examples/_config.py` [examples/_config.py]()

---

## 4. Scoring and Judge Subsystem (`eval/score.py`, `eval/common/judge.py`)

Scoring is handled independently by `eval/score.py`, which aggregates rank output JSONL files (`raw_rank*.jsonl`), extracts predicted answers, and grades them using either exact rules or an LLM judge [eval/score.py:27-123]().

### Two Scoring Protocols
1. **Rule-Based Scoring (`rule`)**: Extracts values via regular expressions (`\boxed{}` for AIME [eval/aime/bench.py:127](), `ANSWER:` fields for GPQA [eval/gpqa/bench.py:111]()) and performs exact normalization and matching [eval/aime/bench.py:95-148](), [eval/gpqa/bench.py:133-134]().
2. **LLM Judge Scoring (`llm`)**: Sends the question, gold reference answer, and model response to a judge endpoint using `eval/common/judge.py:judge_answers()` [eval/score.py:57-78](). HLE mandates the LLM judge because over half of its answers are free-form text where exact matching would fail [eval/score.py:45-51]().

**Figure 4**: "Scoring pipeline evaluating raw outputs using rule matchers or LLM judges"
```mermaid
graph TD
    RawResults[""outputs/[bench]/[tag]/raw_rank*.jsonl""] --> Merge[""score.py:load_raw()""]
    Merge --> Extract[""Benchmark-specific Answer Extraction""]
    Extract --> CheckJudge{""Judge Mode?""}
    CheckJudge -->|""rule""| RuleScore[""Exact Match / Normalized Comparison""]
    CheckJudge -->|""llm""| LLMJudge[""eval/common/judge.py:judge_answers()""]
    LLMJudge --> ParseVerdict[""Parse verdict via regex (_HLE_CORRECT_RE)""]
    RuleScore --> Report[""Summarize & Compute Pass@k (summary.json)""]
    ParseVerdict --> Report
```
Sources: `eval/score.py:27-156` [eval/score.py:27-156](), `eval/common/judge.py:56-116` [eval/common/judge.py:56-116]()

---

## 5. Two-Stage Driver Scripts (`run.sh`)

Each benchmark provides a self-contained shell script under `eval/[bench]/run.sh` that executes the two-stage pipeline: generation via `run_eval.py` followed by evaluation via `score.py` [eval/README.md:28-30]().

### Example: AIME Driver Script (`eval/aime/run.sh`)
```bash
#!/bin/bash
set -euo pipefail

EVAL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REPO="$(cd "${EVAL_DIR}/.." && pwd)"
cd "${REPO}"

MODEL="${MODEL:-deepseek-ai/DeepSeek-V4.1-Flash-1017}"
EP="${EP:-8}"
N_SAMPLE="${N_SAMPLE:-32}"
REASONING_EFFORT="${REASONING_EFFORT:-100}"
TAG="${TAG:-${MODEL//\//_}-n${N_SAMPLE}-j${REASONING_EFFORT}}"
DATA_FILE="${DATA_FILE:-${EVAL_DIR}/data/aime_2026.jsonl}"
OUT="${EVAL_DIR}/outputs/aime/${TAG}"

# 1) Inference Generation Stage
python eval/run_eval.py --bench aime --model-name "${MODEL}" --ep "${EP}" \
    --n-sample "${N_SAMPLE}" --reasoning-effort "${REASONING_EFFORT}" \
    --tag "${TAG}" --data-file "${DATA_FILE}"

# 2) Evaluation Scoring Stage
python eval/score.py --out-dir "${OUT}" --judge llm --judge-concurrency 16
```
Sources: `eval/aime/run.sh:1-30` [eval/aime/run.sh:1-30]()

Similar driver scripts govern GPQA (`eval/gpqa/run.sh`) and HLE (`eval/hle/run.sh`), with benchmark-specific sample counts and default datasets [eval/gpqa/run.sh:1-30](), [eval/hle/run.sh:1-26]().

---
Sources: `eval/README.md` [eval/README.md](), `eval/run_eval.py` [eval/run_eval.py](), `eval/score.py` [eval/score.py](), `eval/common/judge.py` [eval/common/judge.py](), `eval/aime/bench.py` [eval/aime/bench.py](), `eval/gpqa/bench.py` [eval/gpqa/bench.py](), `eval/hle/bench.py` [eval/hle/bench.py](), `eval/aime/run.sh` [eval/aime/run.sh](), `eval/gpqa/run.sh` [eval/gpqa/run.sh](), `eval/hle/run.sh` [eval/hle/run.sh](), `eval/common/loader.py` [eval/common/loader.py](), `eval/common/encoder.py` [eval/common/encoder.py]()

---

# Page: Build System and Contributing

# Build System and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [build.sh](build.sh)

</details>



## Purpose and Scope
This page details the build system, native C++ and CUDA/Ascend NPU extension compilation mechanisms, vendored submodule orchestration, linting and formatting standards, type stub generation, licensing, and contribution guidelines for DeepInfer. The repository supports both NVIDIA CUDA and Huawei Ascend NPU hardware backends, controlled via the `DEEPINFER_ACCELERATOR` environment variable [build.sh:5-11]().

---

## 1. Build Scripts and Orchestration
The top-level orchestration is handled through a combination of shell scripts and a `Makefile` [Makefile:1-32](). The main entrypoint for bootstrapping an environment is `build.sh`, which validates the accelerator target (`nvidia` or `ascend`), installs accelerator-specific Python dependencies, optionally patches NCCL for NVIDIA targets, triggers vendored operator compilation, and compiles the core DeepInfer framework [build.sh:1-27]().

The `Makefile` exposes convenience shortcuts for developers, such as `make build-nvidia`, `make build-ascend`, `make vendor-nvidia`, `make vendor-ascend`, `make clean`, `make stubgen`, and `make format` [Makefile:1-32]().

```mermaid
graph TD
    User["UserInvocation"] -->| "make build-nvidia" | Makefile[fa:file "Makefile"]
    Makefile -->| "DEEPINFER_ACCELERATOR=nvidia" | BuildSh[fa:file "build.sh"]
    BuildSh -->| "pip install requirements" | Req[fa:file "requirements-nvidia.txt"]
    BuildSh -->| "bash scripts/build_vendor.sh" | VendorSh[fa:file "scripts/build_vendor.sh"]
    BuildSh -->| "bash scripts/build.sh build" | ScriptBuild[fa:file "scripts/build.sh"]
    ScriptBuild -->| "Compile C++ and CUDA" | Extension["deepinfer._C"]

    subImage1["Natural Language to Code Space Mapping"]
    classDef file fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class Makefile,BuildSh,Req,VendorSh,ScriptBuild,Extension file;
```
*Sources: [build.sh:1-27](), [Makefile:1-32]()*

---

## 2. Native Extension Build System
The native extension `deepinfer._C` is compiled using PyTorch's extension setup utilities based on the platform accelerator kind [build.sh:5-11](). Hardware selection is determined by environment variables and build scripts.

The compilation configuration defines shared optimization flags, C++ standard compliance, and strict ABI requirements. Build artifact directories and temporary caches are managed and excluded from version control via `.gitignore` [.gitignore:1-97]().

```mermaid
graph TD
    BuildSh["build.sh"] -->| "DEEPINFER_ACCELERATOR=ascend" | IsNpu{IsNpu?}
    IsNpu -->|Yes| NpuExt["NpuExtension('deepinfer._C')"]
    IsNpu -->|No| CudaExt["CUDAExtension('deepinfer._C')"]
    NpuExt --> SoOutput["Compiled deepinfer._C Library"]
    CudaExt --> SoOutput

    subImage2["Natural Language to Code Space Mapping"]
    classDef code fill:#f5f5f5,stroke:#333,stroke-width:1px;
    class BuildSh,IsNpu,NpuExt,CudaExt,SoOutput code;
```
*Sources: [build.sh:1-27](), [.gitignore:1-97]()*

---

## 3. Vendored Submodules Management
DeepInfer integrates specialized high-performance operator libraries as git submodules inside the `vendor/` directory [.gitmodules:1-18](). The submodules include `DeepSelect`, `FlashMLA`, `DeepEP`, `DeepGEMM`, and their respective Ascend NPU variants [.gitmodules:1-18](). Depending on the accelerator target, `scripts/build_vendor.sh` compiles and installs the appropriate operator wheels [Makefile:13-19]().

For NVIDIA targets, the vendored packages are:
- `DeepSelect` [.gitmodules:1-3]()
- `FlashMLA` [.gitmodules:4-6]()
- `DeepEP` [.gitmodules:7-9]()
- `DeepGEMM` [.gitmodules:10-12]()

For Ascend NPU targets, the packages are:
- `DeepSelect` [.gitmodules:1-3]()
- `FlashMLA` [.gitmodules:4-6]()
- `DeepEP-Ascend` [.gitmodules:13-15]()
- `DeepGEMM-Ascend` [.gitmodules:16-18]()

Sources: [.gitmodules:1-18](), [Makefile:13-19]()

---

## 4. Code Quality, Linting and Formatting
DeepInfer enforces strict code formatting rules for both Python and C++ codebase assets [CONTRIBUTING.md:5-25]().

### Python Linting and Formatting
Python source files are linted and formatted using `ruff`, configured in `pyproject.toml` [CONTRIBUTING.md:11](). Run checks and automatic fixes via:
```bash
ruff check --fix && ruff format                          # Format
ruff check --no-cache && ruff format --check --no-cache  # Check
```

### C++ Formatting
C++ and CUDA files under `csrc/` adhere to `.clang-format`, which specifies a column limit of 140, 4-space indentation, and explicit brace wrapping rules [.clang-format:1-135](). Automated checks and formatting are executed through `scripts/format_csrc.sh` [CONTRIBUTING.md:20-25](). Run checks via:
```bash
bash scripts/format_csrc.sh          # Format
bash scripts/format_csrc.sh --check  # Check
```

Sources: [CONTRIBUTING.md:5-25](), [.clang-format:1-135]()

---

## 5. Stub Generation and IDE Support
To enable type checking and IDE autocompletion for the compiled C++ extension `deepinfer._C`, type stubs (`.pyi`) can be generated using the Makefile target `stubgen`, which executes `scripts/gen_stub.sh` [Makefile:27-29]().

Sources: [Makefile:27-29]()

---

## 6. Contributing Guidelines and Test Workflows
Contribution workflows are outlined in `CONTRIBUTING.md` [CONTRIBUTING.md:1-50](). Contributors must format all Python and C++ code before submission [CONTRIBUTING.md:5-25]().

### Test Directory Conventions & Markers
- `tests/`: Contains pytest test suites that are automatically discovered [CONTRIBUTING.md:31]().
- `examples/`: Contains standalone offline inference scripts and resource-intensive validation tasks that are excluded from pytest collection [CONTRIBUTING.md:32-33]().

Core tests are annotated with pytest markers to indicate hardware requirements [CONTRIBUTING.md:34-41]():
- `@pytest.mark.ci`: Core tests running on NVIDIA GPUs [CONTRIBUTING.md:38]().
- `@pytest.mark.ci_npu`: Core tests running on Huawei Ascend NPUs [CONTRIBUTING.md:39]().
- Both markers can be combined for platform-agnostic tests [CONTRIBUTING.md:40-41]().

Sources: [CONTRIBUTING.md:1-50]()

---

## 7. Licensing
DeepInfer is distributed under the Apache License, Version 2.0, as specified in the `LICENSE` file [LICENSE:1-201](). This license grants broad permissions for use, modification, and distribution while preserving copyright and patent notices.

Sources: [LICENSE:1-201]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [csrc/engine/sequence.hpp](csrc/engine/sequence.hpp)
- [deepinfer/environ.py](deepinfer/environ.py)

</details>



## Purpose and Scope

This wiki page provides formal technical definitions, implementation context, and codebase pointers for key terms, architectural concepts, data structures, and kernel primitives specific to the DeepInfer framework. It serves as a reference manual for developers navigating the codebase across model execution, KV cache memory layouts, speculative decoding pipelines, and TileLang kernel implementations.

---

## 1. Core Attention & Model Architecture

### MLA (Multi-head Latent Attention)
* **Definition**: DeepSeek's compressed attention mechanism that projects key and value vectors into a shared low-rank latent space, drastically reducing KV cache memory footprint during prefill and decode stages.
* **Implementation**: Supported via optimized FlashMLA integration and model execution layers [README.md:23]().

### MQA Indexer (Multi-Query Attention Indexer)
* **Definition**: A sparse indexing subsystem that selects candidate blocks via MQA/sparse scoring to accelerate attention over long contexts.
* **Implementation**: Configured and bounded by environment limits like `DEEPINFER_INDEX_ATTN_MEMORY_LIMIT` [deepinfer/environ.py:133]().

### SWA (Sliding Window Attention)
* **Definition**: A localized attention pattern restricting token interactions to a fixed recent window size, reducing computational complexity for long sequence generation.
* **Implementation**: Configured via SWA block sizing and bounded replay modes [README.md:25]().

### CA (Causal/Context Attention)
* **Definition**: Standard causal triangular attention mask enforcement or chunked context attention modes used in prefill and decode kernel dispatches.
* **Implementation**: Managed via runtime sequence length configurations and prefill sum-sequence limits [deepinfer/environ.py:131-132]().

### YoCo (You Only Cache Once / Bounded SWA Replay)
* **Definition**: An optimization technique minimizing decoder prefill workload by retaining and replaying only a bounded suffix (covering the SWA window plus backtracking length).
* **Implementation**: Configured through `DEEPINFER_YOCO_PREFILL_TRUNCATION_MODE` and `DEEPINFER_YOCO_PREFILL_KEEP_TOKENS` [README.md:25]().

### Engram
* **Definition**: An external memory subsystem and token gathering pipeline that supplies n-gram history to support auxiliary prediction and caching layers.
* **Implementation**: Configured via padding tokens and GPU storage toggles in `deepinfer/environ.py` [deepinfer/environ.py:153-154]().

### Diagram: Core Attention & Memory Flow
Title: "CoreAttentionDataFlow"
```mermaid
graph TD
    A["YoCo_Prefill_Suffix"] --> B["SWA_Bounded_Replay"]
    B --> C["MLA_Attention_Kernel"]
    D["Engram_Subsystem"] --> E["ZOS_Token_Gatherer"]
    E --> F["MTP_Verification"]

    subsource1["Sources: README.md:23-25, deepinfer/environ.py:153-154"]
```
*Sources: README.md:23-25, deepinfer/environ.py:153-154*

---

## 2. Speculative Decoding & Scheduling

### MTP (Multi-Token Prediction)
* **Definition**: Speculative decoding architecture predicting multiple future tokens simultaneously using auxiliary prediction heads and state tracking (e.g., `MtpState` in `csrc/engine/sequence.hpp`) [csrc/engine/sequence.hpp:118-166]().
* **Implementation**: Controlled by `DEEPINFER_USE_NEXTN_DECODE` and variable-length scheduling flags [deepinfer/environ.py:136-140]().

### DFlash
* **Definition**: Draft Flash model runner and CUDA graph acceleration pipeline used for fast speculative token generation and verification scheduling.
* **Implementation**: Configured with confidence head temperatures and eager execution overrides [deepinfer/environ.py:142-150,163-164]().

### ZOS (Zero-Overhead Scheduling)
* **Definition**: An asynchronous scheduling and token gathering mechanism that minimizes control overhead between CPU request admission and GPU execution loops.
* **Implementation**: Enabled via asynchronous scheduling settings [README.md:15]().

### FTP (First Token Position / Fixed-Stride Draft-Token Inputs)
* **Definition**: An indexing tensor tracking base token offsets for draft token generation.
* **Implementation**: Managed within sequence request scheduling structures [csrc/engine/sequence.hpp:168-177]().

### Padding Request
* **Definition**: Inactive or dummy request rows injected into batched execution kernels to maintain uniform tensor dimensions and hardware occupancy.
* **Implementation**: Tracked via sequence status definitions such as waiting or finished states [csrc/engine/sequence.hpp:30-41]().

### Batch Invariance
* **Definition**: A determinism guarantee ensuring that model outputs remain bit-identical regardless of batch composition, concurrent requests, or padding layout.
* **Implementation**: Enabled via `DEEPINFER_BATCH_INVARIANT=1` [README.md:27]().

### Diagram: Speculative Scheduling Pipeline
Title: "SpeculativeSchedulingPipeline"
```mermaid
graph TD
    A["Request_Admission"] --> B["ZOS_Scheduler"]
    B --> C["MTP_Varlen_Batching"]
    C --> D["FTP_Padding_Handler"]
    D --> E["DFlash_Graph_Runner"]

    subsource2["Sources: README.md:27, csrc/engine/sequence.hpp:30-41,118-166, deepinfer/environ.py:136-150"]
```
*Sources: README.md:27, csrc/engine/sequence.hpp:30-41,118-166, deepinfer/environ.py:136-150*

---

## 3. KV Cache & Memory Management

### Slot Mapping
* **Definition**: A 1D tensor mapping sequence token positions to physical memory storage offsets in the KV cache pool.
* **Implementation**: Supported through optimized memory management kernels [README.md:23]().

### Block Tables
* **Definition**: Paged memory redirection tables mapping logical block indices to physical block indices for non-contiguous KV cache allocation.
* **Implementation**: Managed via high-performance paged KV cache primitives [README.md:23]().

### Candidate Blocks
* **Definition**: Selected subsets of KV blocks evaluated during sparse or MQA attention indexing to avoid full-context memory bandwidth overhead.
* **Implementation**: Accelerated via custom TileLang indexing routines [README.md:23]().

### State Slots
* **Definition**: Allocated extra KV cache storage slots beyond active sequence lengths used to maintain speculative draft states and context padding.
* **Implementation**: Governed by `DEEPINFER_NUM_STATE_SLOTS_RATIO` and prefill extra size settings [deepinfer/environ.py:169-172]().

### KVCacheFormat
* **Definition**: A dataclass describing the logical structure, quantized data types, scale factor arrangements, and interleaving rules for tokens in a KV cache.
* **Implementation**: Defined across custom hardware acceleration layouts [README.md:23]().

### ue8m0
* **Definition**: An unsigned exponent 8, mantissa 0 scale factor format used for quantized floating-point scaling in compressed KV caches.
* **Implementation**: Utilized in quantized KV formats [README.md:23]().

### TMA-aligned SF
* **Definition**: Tensor Memory Accelerator aligned Scale Factor layouts ensuring hardware-friendly memory boundaries for asynchronous copy operations on modern accelerators.
* **Implementation**: Enforced across cache storage layers [README.md:23]().

### Diagram: Memory Layout Hierarchy
Title: "MemoryLayoutHierarchy"
```mermaid
graph TD
    A["Logical_Token_Index"] --> B["Block_Tables"]
    B --> C["Slot_Mapping"]
    C --> D["Physical_KV_Cache_Slot"]
    D --> E["KVCacheFormat_ue8m0_TMA_SF"]

    subsource3["Sources: README.md:23, deepinfer/environ.py:169-172"]
```
*Sources: README.md:23, deepinfer/environ.py:169-172*

---

## 4. Distributed, Execution & Kernel Runtime

### TileLang
* **Definition**: A domain-specific language and compiler framework used in DeepInfer to write platform-agnostic, highly optimized GPU and NPU hardware kernels.
* **Implementation**: Integrated across core layers and model execution modules [README.md:23]().

### SimdVF
* **Definition**: Ascend vector-functional SIMD extension namespace utilized within TileLang prim-funcs for vectorized arithmetic and gather/scatter operations.
* **Implementation**: Supported via multi-backend kernel architectures [README.md:23]().

### Userbuffer
* **Definition**: High-performance inter-process communication (IPC) and ring-buffer communication primitive used for low-latency tensor exchanges across distributed ranks.
* **Implementation**: Configured via `DEEPINFER_USERBUFFER_COMM_SMS` [deepinfer/environ.py:116]().

### Graph Timer Ping-Pong
* **Definition**: A profiling and synchronization mechanism employing alternating event buffers to measure CUDA graph execution latency without stream stalls.
* **Implementation**: Supported through CUDA graph capture and replay performance caches [README.md:23]().

### EPLB (Expert Parallel Load Balancing)
* **Definition**: A dynamic load balancing policy that reorders and replicates Mixture-of-Experts (MoE) experts across parallel ranks to mitigate workload imbalance.
* **Implementation**: Configured via expert count windows and rearrangement step intervals in `deepinfer/environ.py` [deepinfer/environ.py:121-129]().

### Diagram: Distributed Runtime Components
Title: "DistributedRuntimeComponents"
```mermaid
graph TD
    A["TileLang_IR"] --> B["SimdVF_Ascend_Backend"]
    A --> C["CUDA_JIT_Target"]
    D["Distributed_Ranks"] --> E["Userbuffer_IPC"]
    F["MoE_Layers"] --> G["EPLB_Load_Balancer"]

    subsource4["Sources: README.md:23, deepinfer/environ.py:116,121-129"]
```
*Sources: README.md:23, deepinfer/environ.py:116,121-129*