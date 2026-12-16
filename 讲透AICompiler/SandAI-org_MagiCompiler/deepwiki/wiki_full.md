# Page: MagiCompiler Overview

# MagiCompiler Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/assets/magi_compiler_overview.jpeg](docs/assets/magi_compiler_overview.jpeg)
- [magi_compiler/__init__.py](magi_compiler/__init__.py)

</details>



MagiCompiler is an advanced compiler and runtime augmentation framework built on top of `torch.compile`. It is specifically designed to address memory walls and operator overheads in large-scale Transformer-like architectures [README.md:41-42]().

## Purpose and Scope

This page provides a high-level technical introduction to MagiCompiler's architecture, its "Compiler as Manager" philosophy, and its primary subsystems. It serves as a entry point for developers to understand how the system orchestrates the lifecycle of model execution, from graph capture to asynchronous dataflow management.

## "Compiler as Manager" Philosophy

MagiCompiler shifts the role of a compiler from mere kernel generation to global dataflow orchestration [README.md:49-53](). Instead of just fusing operators, it acts as a global manager that:
*   **Dispatches Subgraphs**: Actively manages the execution of partitioned FX graphs.
*   **Orchestrates Dataflow**: Handles smart asynchronous offloading and prefetching to overlap H2D transfers with computation [README.md:65-66]().
*   **Controls Memory**: Automatically manages memory allocation and activation recomputation policies [README.md:68-69]().

## Key Capabilities

MagiCompiler provides several core features designed for both inference and training workloads:

| Feature | Description |
| :--- | :--- |
| **Unified Execution** | Supports full-graph capture for inference and FSDP-aware layer-wise compilation for training [README.md:57-61](). |
| **Auto CUDA Graphs** | Eliminates CPU overhead by capturing and replaying CUDA Graphs across subgraph boundaries. |
| **Smart Offloading** | Overlaps computation with parameter transfers for memory-constrained hardware [README.md:65-66](). |
| **Heuristic Recomputation** | Slashing peak memory by automatically recomputing memory-bound ops while saving compute-bound ones [README.md:68-69](). |
| **Magi Depyf** | A native introspection toolkit for debugging compilation timelines and decompiled bytecode [README.md:71-72](). |

## System Architecture

The following diagram illustrates how the major components of MagiCompiler relate to the PyTorch ecosystem and how they bridge the gap between high-level Python code and low-level execution artifacts.

### High-Level Orchestration
The orchestration logic starts with the user-facing API and flows through the backend manager.

**MagiCompiler Orchestration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (User API)"
        A["@magi_compile"] -- "Decorates" --> B["torch.nn.Module / Function"]
    end

    subgraph "Code Entity Space (MagiCompiler Core)"
        B --> C["magi_compiler.api.magi_compile"]
        C --> D["MagiCompileState"]
        D --> E["PiecewiseBackend"]
        E --> F["CompilerManager"]
    end

    subgraph "Execution & Artifacts"
        F --> G["Inductor Codegen"]
        F --> H["CudaGraphMgr"]
        F --> I["OffloadExecutor"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
**Sources:** [magi_compiler/__init__.py:15-17](), [README.md:49-53]()

### Backend Dataflow and Subsystems
The `CompilerManager` serves as the central hub, coordinating between the graph partitioning logic and specialized execution managers.

**Subsystem Relationship Diagram**
```mermaid
graph LR
    subgraph "Graph Processing"
        PM["PostGradPassManager"]
        GM["FullGraphPassManager"]
    end

    subgraph "Core Backend"
        CM["CompilerManager"]
        PB["PiecewiseBackend"]
    end

    subgraph "Runtime Managers"
        CG["CudaGraphMgr"]
        OE["OffloadExecutor"]
        MD["magi_depyf"]
    end

    PB --> CM
    CM --> PM
    CM --> GM
    CM --> CG
    CM --> OE
    CM --> MD
```
**Sources:** [README.md:49-72]()

## Child Pages

For detailed technical specifications and implementation details, refer to the following child pages:

*   **[Getting Started](#1.1)**: Installation instructions, Docker environment setup, and running your first compiled model.
*   **[Public API Reference](#1.2)**: Comprehensive guide to `@magi_compile` and `@magi_register_custom_op`.
*   **[Configuration Reference](#1.3)**: Detailed breakdown of `CompileConfig`, including recomputation and offloading policies.

---
**Sources:**
*   [README.md:41-72]()
*   [magi_compiler/__init__.py:1-18]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile.magi_compiler.base](Dockerfile.magi_compiler.base)
- [magi_compiler/config.py](magi_compiler/config.py)
- [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py](magi_compiler/magi_depyf/example/magi_compile_transformer_example.py)
- [magi_compiler/magi_depyf/example/torch_compile_toy_example.py](magi_compiler/magi_depyf/example/torch_compile_toy_example.py)
- [magi_compiler/utils/envs.py](magi_compiler/utils/envs.py)

</details>



MagiCompiler is a high-performance compilation framework built on top of TorchInductor, designed to provide "Compiler as Manager" capabilities. This page details the environment setup, configuration, and execution of your first compiled model.

## Environment Setup

MagiCompiler requires a specific environment to handle its custom Inductor-based backend, piecewise compilation, and advanced CUDA features. The recommended way to run MagiCompiler is via the provided Docker environment.

### Docker Environment
The project provides a `Dockerfile.magi_compiler.base` which builds upon the NVIDIA PyTorch container. It includes critical dependencies such as Flash Attention (Hopper support) and system-level tools like `ninja-build` for JIT compilation.

| Component | Specification / Source |
| :--- | :--- |
| **Base Image** | `nvcr.io/nvidia/pytorch:25.10-py3` [Dockerfile.magi_compiler.base:2-2]() |
| **Build Tools** | `build-essential`, `ninja-build`, `git` [Dockerfile.magi_compiler.base:19-21]() |
| **Flash Attention** | Commit `b613d9e...` with Hopper interface [Dockerfile.magi_compiler.base:4-43]() |
| **Python Deps** | `requirements.txt` [Dockerfile.magi_compiler.base:55-56]() |

### Manual Installation
If not using Docker, ensure your environment meets these requirements:
1.  **PyTorch**: Version 2.5.1 or later.
2.  **Pydantic**: Used for `CompileConfig` and `BaseSettings` [magi_compiler/config.py:22-23]().
3.  **Ninja**: Required for high-speed C++ kernel compilation.

Sources: [Dockerfile.magi_compiler.base:1-58](), [magi_compiler/config.py:22-23]()

---

## Configuration

MagiCompiler is configured via the `CompileConfig` class, which inherits from `pydantic_settings.BaseSettings`. This allows configuration via Python code, environment variables, or CLI arguments.

### Global Configuration Hierarchy
Configuration values are resolved in the following priority:
1.  User-provided `config_patch` in the `@magi_compile` decorator [magi_compiler/config.py:149]().
2.  Environment variables prefixed with `MAGI_COMPILE_` [magi_compiler/config.py:153]().
3.  Hardcoded defaults in `CompileConfig` [magi_compiler/config.py:149]().

### Key Environment Variables
Beyond `CompileConfig`, several global environment variables control system-wide behavior:

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `MAGI_LOGGING_LEVEL` | String | `WARNING` | Controls verbosity (DEBUG, INFO, etc.) [magi_compiler/utils/envs.py:56]() |
| `MAGI_ENABLE_FX_GRAPH_VIZ` | Bool | `False` | Enables Graphviz-based FX graph visualization [magi_compiler/utils/envs.py:44]() |
| `MAGI_FX_GRAPH_VIZ_NODE_DESC`| String | `simple` | Sets detail level for graph nodes [magi_compiler/utils/envs.py:47]() |

### The CompileConfig Entity
The `CompileConfig` class orchestrates the behavior of the `MagiCompiler` backend.

**MagiCompiler Configuration Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Compilation Strategy"]
        B["Memory Management"]
        C["Hardware Acceleration"]
    end

    subgraph "Code Entity Space (magi_compiler/config.py)"
        A --> CM["CompileMode (NONE, TORCH_COMPILE, MAGI_COMPILE)"]
        B --> RC["RecomputeConfig (HEURISTIC, HANDCRAFT)"]
        B --> OC["OffloadConfig (BASE, COST_EFFECTIVE, HEURISTIC)"]
        C --> CG["CudaGraphMode (NONE, PIECEWISE, FULL)"]
        
        CC["CompileConfig"]
        CC --> CM
        CC --> RC
        CC --> OC
        CC --> CG
    end
```

Sources: [magi_compiler/config.py:29-190](), [magi_compiler/utils/envs.py:14-57]()

---

## Running Your First Model

To compile a model, use the `@magi_compile` decorator. This triggers the MagiCompiler orchestration pipeline, which handles Dynamo tracing and backend selection.

### Basic Example: Two-Layer Transformer
This example demonstrates how to use `@magi_compile` with dynamic dimensions and a custom configuration patch.

```python
import torch
from magi_compiler import magi_compile

def my_config_patch(conf):
    conf.cache_root_dir = "./my_cache"
    return conf

@magi_compile(dynamic_arg_dims={"x": 0}, config_patch=my_config_patch)
class MyModel(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.lin = torch.nn.Linear(128, 128)
    
    def forward(self, x):
        return self.lin(x)

model = MyModel().cuda()
x = torch.randn(16, 128).cuda()
output = model(x)
```
*Cited from logic in [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:88-98]()*

### Implementation Data Flow
When a model decorated with `@magi_compile` is executed, the following flow occurs:

**MagiCompiler Execution Flow**
```mermaid
sequenceDiagram
    participant User as "User Script"
    participant Decorator as "@magi_compile"
    participant Config as "CompileConfig"
    participant Backend as "Magi Backend"
    participant Cache as "Cache Storage"

    User->>Decorator: Instantiate & Call Model
    Decorator->>Config: Initialize with env vars & patches
    Config-->>Decorator: Finalized Config
    Decorator->>Backend: Dispatch FX Graph
    Backend->>Cache: Check for existing artifacts [magi_compiler/config.py:184]
    alt Cache Miss
        Backend->>Backend: Piecewise Compilation [magi_compiler/config.py:168]
        Backend->>Cache: Save Artifacts
    else Cache Hit
        Cache-->>Backend: Load Compiled Kernels
    end
    Backend-->>User: Execute Optimized Tensors
```

### Observability and Debugging
To inspect what the compiler is doing, you can use the `explain_compilation` context manager from the `magi_depyf` subsystem. This captures bytecode, FX graphs, and generated code.

```python
from magi_compiler.magi_depyf.inspect import explain_compilation

with explain_compilation(out_dir="./debug_logs"):
    model(x)
```
*Cited from usage in [magi_compiler/magi_depyf/example/torch_compile_toy_example.py:45-47]()*

Sources: [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:1-117](), [magi_compiler/magi_depyf/example/torch_compile_toy_example.py:1-54]()

---

# Page: Public API Reference

# Public API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/__init__.py](magi_compiler/__init__.py)
- [magi_compiler/_api.py](magi_compiler/_api.py)
- [magi_compiler/_magi_register_custom_op.py](magi_compiler/_magi_register_custom_op.py)
- [magi_compiler/api.py](magi_compiler/api.py)

</details>



This page provides a detailed technical reference for the two primary user-facing decorators in MagiCompiler: `@magi_compile` and `@magi_register_custom_op`. These APIs serve as the entry points for model optimization, graph capture, and custom kernel integration.

## 1. @magi_compile

The `magi_compile` decorator is the primary interface for triggering the MagiCompiler orchestration pipeline. It supports multiple target types and usage styles to accommodate different modeling patterns.

### Supported Target Types
MagiCompiler can be applied to four distinct categories of Python objects:

| Target Type | Implementation Detail | Behavior |
| :--- | :--- | :--- |
| **Class** (`nn.Module` subclass) | Mutates `cls.__call__` [magi_compiler/_api.py:172-184]() | Every instance created from this class will be compiled. |
| **Instance** (`nn.Module`) | Creates a dynamic subclass [magi_compiler/_api.py:228-232]() | Compiles only the specific instance without affecting other instances of the same class. |
| **Function** (Standalone) | Wraps callable in dispatch logic [magi_compiler/_api.py:246-255]() | Useful for non-member functions or general callables. |
| **Method** (Bound/Unbound) | Wraps specific attribute [magi_compiler/api.py:71-76]() | Enables focused compilation of specific object behaviors (e.g., `model.forward`). |

### Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `dynamic_arg_dims` | `dict[str, int \| list[int]]` | `None` | Maps argument names to their dynamic dimensions. If `None`, it is inferred from type annotations [magi_compiler/api.py:137-140](). |
| `model_tag` | `str` | `None` | A string identifier used for disk caching paths. Defaults to the class or function name [magi_compiler/_api.py:160-165](). |
| `enable_if` | `Callable[[], bool]` | `None` | A predicate function. Compilation only occurs if this returns `True` [magi_compiler/_api.py:153-156](). |
| `config_patch` | `Callable[[CompileConfig], CompileConfig]` | `None` | A function to modify the `CompileConfig` specifically for this compilation target [magi_compiler/_api.py:152-152](). |

### Data Flow and Orchestration
When a decorated object is invoked, `_run_orchestration` manages the transition from standard Python execution to compiled execution.

**MagiCompiler Orchestration Flow**
```mermaid
graph TD
    subgraph "Entry Point"
        A["User Call"] --> B{"_magi State Init?"}
        B -- "No" --> C["_lazy_init_magi_state"]
        B -- "Yes" --> D["_run_orchestration"]
    end

    subgraph "Dispatch Logic (_run_orchestration)"
        D --> E{"JIT Code Exists?"}
        E -- "Yes" --> F["dispatch_to_compiled_fwd(mode='jit')"]
        E -- "No" --> G{"AOT Enabled?"}
        
        G -- "Yes" --> H{"Artifacts Found?"}
        H -- "Yes" --> I["dispatch_to_compiled_fwd(mode='aot')"]
        H -- "No" --> J["_ensure_compiled()"]
        G -- "No" --> J
        
        J --> K["TorchDynamo Tracing"]
        K --> L{"AOT Mode?"}
        L -- "Yes" --> M["save_aot_compile_artifacts()"]
        L -- "No" --> N["_capture_compiled_bytecode()"]
    end

    F --> O["Execute Compiled Function"]
    I --> O
    M --> O
    N --> O
```
**Sources:** [magi_compiler/_api.py:76-137](), [magi_compiler/_api.py:138-170]()

---

## 2. @magi_register_custom_op

This decorator provides a unified interface to register custom operators (C++ or Python) into the PyTorch library while providing MagiCompiler-specific hints for graph partitioning and recomputation.

### Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | The qualified name (e.g., `"my_ns::my_op"`). Auto-generated if `None` [magi_compiler/_magi_register_custom_op.py:50-75](). |
| `mutates_args` | `tuple[str]` | Names of arguments modified in-place by the operator [magi_compiler/_magi_register_custom_op.py:186-186](). |
| `infer_output_meta_fn` | `Callable \| list[str]` | Function or list of input names used to infer output shapes/dtypes for tracing [magi_compiler/_magi_register_custom_op.py:171-171](). |
| `backward_fn` | `Callable` | Custom autograd backward implementation [magi_compiler/_magi_register_custom_op.py:199-201](). |
| `is_compute_sensitive` | `bool` | If `True`, the op is added to `custom_compute_sensitive_ops` for recomputation logic [magi_compiler/_magi_register_custom_op.py:180-181](). |
| `is_subgraph_boundary` | `bool` | If `True`, forces a graph split at this operator by adding it to `splitting_ops` [magi_compiler/_magi_register_custom_op.py:182-183](). |

### Meta Function Generation
MagiCompiler simplifies registration by automatically generating "Fake Tensor" (meta) functions. If `infer_output_meta_fn` is not provided, `_create_identity_meta_fn` is used to match output metadata to the first $N$ input tensors based on the return type annotation [magi_compiler/_magi_register_custom_op.py:78-120]().

**Custom Op Registration Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Custom Kernel Implementation"
        "Memory Mutation Hint"
        "Recomputation Priority"
        "Graph Splitting Point"
    end

    subgraph "Code Entity Space"
        "Custom Kernel Implementation" -.-> fn["Python Callable"]
        "Memory Mutation Hint" -.-> mut["mutates_args"]
        "Recomputation Priority" -.-> cs["is_compute_sensitive"]
        "Graph Splitting Point" -.-> sb["is_subgraph_boundary"]
        
        fn --> reg["torch.library.custom_op"]
        mut --> reg
        cs --> cfg["CompileConfig.recompute_config"]
        sb --> cfg2["CompileConfig.splitting_ops"]
    end
```
**Sources:** [magi_compiler/_magi_register_custom_op.py:168-204](), [magi_compiler/api.py:153-161]()

---

## 3. Usage Examples

### Dynamic Shape Inference
If `dynamic_arg_dims` is omitted, MagiCompiler inspects type hints. `torch.Tensor` arguments default to dynamic dimension 0 (typically the batch size) [magi_compiler/api.py:109-111]().

```python
@magi_compile
def forward(self, x: torch.Tensor, mask: torch.Tensor):
    # Inferred: dynamic_arg_dims={"x": 0, "mask": 0}
    return x * mask
```

### Config Patching
Specific models can override global configurations (e.g., enabling CPU offloading only for a large embedding layer).

```python
def enable_offload(conf: CompileConfig):
    conf.offload_config.model_cpu_offload = True
    return conf

@magi_compile(config_patch=enable_offload)
class LargeModel(nn.Module):
    ...
```
**Sources:** [magi_compiler/_api.py:152-156](), [magi_compiler/api.py:42-43]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/config.py](magi_compiler/config.py)
- [magi_compiler/utils/envs.py](magi_compiler/utils/envs.py)

</details>



This page provides a comprehensive technical reference for the configuration system in MagiCompiler. The configuration is hierarchical, centered around the `CompileConfig` class, and governs every aspect of the compilation pipeline, from graph transformation passes to CUDA Graph management and CPU offloading strategies.

## Configuration Hierarchy and Data Flow

MagiCompiler utilizes `pydantic` and `pydantic-settings` to manage configuration with strict type validation and multi-source override capabilities. The configuration is structured as a tree of specialized objects.

### Configuration Data Flow
The diagram below illustrates how configuration is initialized and how it flows into the various subsystems of the compiler.

**Diagram: Configuration Initialization and Propagation**
```mermaid
graph TD
    ENV["Environment Variables (MAGI_COMPILE_*)"] --> |"SettingsConfigDict"| CC["CompileConfig (Singleton/Instance)"]
    PATCH["User config_patch (Dict)"] --> |"model_copy(update=...)"| CC
    
    CC --> |"offload_config"| OE["OffloadExecutor"]
    CC --> |"recompute_config"| JGP["JointGraphPrititioner"]
    CC --> |"pass_config"| PM["PassManager"]
    CC --> |"cuda_graph_mode"| CGM["CudaGraphMgr"]
    
    subgraph "Code Entities"
        CC["CompileConfig (magi_compiler/config.py)"]
        OE["OffloadExecutor (magi_compiler/offload/offload_wrapper.py)"]
        JGP["JointGraphPrititioner (magi_compiler/passes/recompute.py)"]
        PM["PassManager (magi_compiler/passes/pass_manager.py)"]
        CGM["CudaGraphMgr (magi_compiler/cuda_graph/cuda_graph_mgr.py)"]
    end
```
**Sources:** [magi_compiler/config.py:144-158](), [magi_compiler/config.py:214-220]()

---

## CompileConfig Reference

`CompileConfig` is the top-level configuration class. It inherits from `pydantic_settings.BaseSettings`, allowing fields to be overridden by environment variables prefixed with `MAGI_COMPILE_` [magi_compiler/config.py:144-158]().

### Core Parameters

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `backend` | `Literal["inductor", "eager"]` | `"inductor"` | The underlying backend. `inductor` enables optimized codegen; `eager` is used for debugging [magi_compiler/config.py:161-163](). |
| `compile_mode` | `CompileMode` | `MAGI_COMPILE` | Controls the orchestration strategy (see Enums section) [magi_compiler/config.py:164-170](). |
| `cache_root_dir` | `str` | `~/.cache/magi_compiler` | Location for persisting compiled artifacts and debug dumps [magi_compiler/config.py:171-174](). |
| `aot` | `bool` | `False` | If True, enables Ahead-Of-Time compilation to skip Dynamo tracing on subsequent runs [magi_compiler/config.py:177-183](). |
| `cuda_graph_mode` | `CudaGraphMode` | `NONE` | Strategy for CUDA Graph capture (PIECEWISE or FULL) [magi_compiler/config.py:204-207](). |

**Sources:** [magi_compiler/config.py:144-212]()

---

## Nested Configuration Classes

### PassConfig
Governs custom Inductor passes applied during the compilation of subgraphs.
*   **`enable_sage_attn`** (`bool`): If enabled, replaces standard Flash Attention with Sage Attention kernels [magi_compiler/config.py:66-66]().
*   **`hash`**: A property that returns a unique MD5 hash of the configuration for cache key generation [magi_compiler/config.py:68-70]().

### RecomputeConfig
Controls activation rematerialization to manage GPU memory pressure.
*   **`recompute_policy`** (`RecomputePolicy`): The strategy used to select tensors for recomputation [magi_compiler/config.py:105-105]().
*   **`memory_budget`** (`float`): Threshold (0.0 to 1.0) for the `HANDCRAFT` policy, determining the target percentage of activations to save [magi_compiler/config.py:109-109]().
*   **`custom_compute_sensitive_ops`** (`list[str]`): List of operator names (registered via `@magi_register_custom_op`) treated as compute-heavy [magi_compiler/config.py:106-108]().

### OffloadConfig
Configures the CPU offloading system for weights and activations.
*   **`model_cpu_offload`** (`bool`): Global toggle for weight offloading [magi_compiler/config.py:134-134]().
*   **`gpu_resident_weight_ratio`** (`float`): The fraction of model weights to keep permanently on GPU [magi_compiler/config.py:135-137]().
*   **`offload_policy`** (`OffloadPolicy`): The scheduling algorithm (BASE, COST_EFFECTIVE, or HEURISTIC) [magi_compiler/config.py:138-140]().

**Sources:** [magi_compiler/config.py:59-142]()

---

## Enumerations and Policies

MagiCompiler uses Enums to define discrete strategies for various compiler stages.

### CompileMode
Defines the high-level execution path:
*   `NONE`: Standard Eager PyTorch [magi_compiler/config.py:38-38]().
*   `TORCH_COMPILE`: Standard `torch.compile` without Magi enhancements [magi_compiler/config.py:39-39]().
*   `MAGI_COMPILE`: Full Magi pipeline including piecewise compilation and caching [magi_compiler/config.py:40-40]().

### CudaGraphMode
*   `NONE`: No CUDA Graphs [magi_compiler/config.py:54-54]().
*   `PIECEWISE`: Captures CUDA Graphs for individual subgraphs within the `PiecewiseBackend` [magi_compiler/config.py:55-55]().
*   `FULL`: Captures a single CUDA Graph for the entire compiled function [magi_compiler/config.py:56-56]().

### RecomputePolicy
*   `HANDCRAFT`: Uses `memory_budget` to save a fixed percentage of activations [magi_compiler/config.py:83-87]().
*   `HEURISTIC`: Saves compute-bound ops (MatMul) and recomputes memory-bound ops (Element-wise) [magi_compiler/config.py:88-92]().
*   `AUTOSEARCH`: (WIP) Automatically optimizes based on memory footprint vs. compute cost [magi_compiler/config.py:93-97]().

**Sources:** [magi_compiler/config.py:28-131]()

---

## Environment Variables and Global Singleton

MagiCompiler maintains a global configuration state and provides environment variables for runtime control without code changes.

### Global Config Singleton
The `GLOBAL_CONFIG` object in `magi_compiler/config.py` acts as the default configuration used by `@magi_compile` if no explicit config is provided. It is initialized at import time, reading from the environment [magi_compiler/config.py:223-223]().

### Key Environment Variables
These variables are handled in `magi_compiler/utils/envs.py` and directly impact the compiler's behavior:

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `MAGI_LOGGING_LEVEL` | `str` | `"WARNING"` | Sets the logger verbosity (DEBUG, INFO, etc.) [magi_compiler/utils/envs.py:56-56](). |
| `MAGI_ENABLE_FX_GRAPH_VIZ` | `bool` | `False` | Enables Graphviz-based visualization of the FX graphs [magi_compiler/utils/envs.py:44-44](). |
| `MAGI_FX_GRAPH_VIZ_NODE_DESC`| `str` | `"simple"` | Detail level for visualization nodes (`simple` or `detailed`) [magi_compiler/utils/envs.py:47-47](). |
| `MAGI_PATTERN_MATCH_DEBUG` | `str` | `None` | Corresponds to Inductor's pattern match debugging [magi_compiler/utils/envs.py:50-50](). |

**Diagram: Config Override Priority**
```mermaid
graph TD
    DEFAULT["Hardcoded Defaults (config.py)"] --> |"Low Priority"| ENV["Environment Variables (MAGI_COMPILE_*)"]
    ENV --> |"Medium Priority"| SINGLETON["GLOBAL_CONFIG Singleton"]
    SINGLETON --> |"High Priority"| PATCH["Decorator config_patch Parameter"]
    
    subgraph "Entity Mapping"
        SINGLETON["GLOBAL_CONFIG (magi_compiler/config.py)"]
        PATCH["@magi_compile(config_patch=...) (magi_compiler/_api.py)"]
    end
```

**Sources:** [magi_compiler/config.py:223-223](), [magi_compiler/utils/envs.py:1-57]()

---

# Page: Core Compilation Architecture

# Core Compilation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [magi_compiler/magi_backend/magi_backend.py](magi_compiler/magi_backend/magi_backend.py)
- [magi_compiler/magi_backend/magi_compiler_base.py](magi_compiler/magi_backend/magi_compiler_base.py)

</details>



MagiCompiler acts as a "Compiler as Manager," orchestrating the full lifecycle of model execution beyond simple kernel fusion. It leverages `torch.compile` and TorchDynamo to capture computation graphs, then applies custom partitioning, optimization passes, and backend codegen to maximize performance for Transformer-like architectures.

## High-Level Orchestration Flow

The compilation process is triggered by the `@magi_compile` decorator. When a decorated function or module is called, MagiCompiler manages the transition from standard Python execution to a compiled, optimized runtime.

### 1. Decoration and State Management
The `@magi_compile` decorator initializes a `MagiCompileState` object [magi_compiler/magi_backend/magi_compiler_base.py:73-80](). This state object manages the lazy initialization of the `torch.compile` wrapper and handles both Just-In-Time (JIT) and Ahead-Of-Time (AOT) compilation paths. It also captures the original bytecode to support advanced introspection via `magi_depyf`.

For details, see [Compilation Orchestration and State Management](#2.1).

### 2. Graph Capture (TorchDynamo)
MagiCompiler utilizes TorchDynamo with `fullgraph=True` [magi_compiler/magi_backend/magi_compiler_base.py:145-147]() to trace the Python code into an FX Graph. This ensures the largest possible scope for optimization. During this phase, MagiCompiler isolates Dynamo configurations to prevent global state leakage.

### 3. Graph Transformation and Partitioning
Once the FX graph is captured, it passes through the `FullGraphPassManager` [magi_compiler/magi_backend/magi_backend.py:36](). The graph is then partitioned into subgraphs based on defined boundaries (e.g., custom operators or specific layers). This partitioning allows for:
*   **Selective Recomputation**: Saving compute-bound ops and recomputing memory-bound ones.
*   **Piecewise Compilation**: Compiling individual subgraphs independently to improve cache hits and manage memory.

For details, see [Graph Transformation Passes](#2.3).

### 4. Backend Codegen and Piecewise Compilation
The `CompilerManager` [magi_compiler/magi_backend/magi_backend.py:78-85]() coordinates the `PiecewiseBackend`. Each subgraph is processed by a `CompilerInterface` (typically `InductorStandaloneAdaptor`) [magi_compiler/magi_backend/magi_backend.py:66-71](). This stage generates the final executable kernels and manages a persistent disk cache to skip compilation in subsequent runs.

For details, see [Magi Backend and Piecewise Compilation](#2.2).

### 5. Custom Operator Integration
Custom kernels registered via `@magi_register_custom_op` are treated as first-class citizens in the pipeline. They can act as subgraph boundaries [magi_compiler/magi_backend/partition_rules.py:43-45]() and influence how the graph is split and optimized.

For details, see [Custom Operator Registration](#2.4).

---

## Architecture Diagrams

### Compilation Lifecycle
The following diagram illustrates the flow from a decorated user function to the final execution of compiled artifacts.

**Title: MagiCompiler Compilation Pipeline**
```mermaid
graph TD
    UserCode["@magi_compile User Function"] --> MCS["MagiCompileState (magi_compiler_base.py)"]
    MCS --> Dynamo["TorchDynamo Tracing (fullgraph=True)"]
    Dynamo --> FGPM["FullGraphPassManager (passes/)"]
    FGPM --> Partitioner["PiecewiseBackend Partitioning (piecewise_backend.py)"]
    
    subgraph "Piecewise Compilation"
        Partitioner --> SG1["Subgraph 1"]
        Partitioner --> SG2["Subgraph 2"]
        SG1 --> Inductor["InductorStandaloneAdaptor (piecewise_compiler.py)"]
        SG2 --> Inductor
    end
    
    Inductor --> Cache["CompilerManager Cache (magi_backend.py)"]
    Cache --> Exec["Final Executable"]
```
Sources: [magi_compiler/magi_backend/magi_compiler_base.py:73-111](), [magi_compiler/magi_backend/magi_backend.py:78-91](), [magi_compiler/magi_backend/piecewise_backend.py:44-55]()

### System-Code Entity Mapping
This diagram bridges the conceptual compilation stages to the specific classes and files responsible for them.

**Title: Entity Mapping: Orchestration to Implementation**
```mermaid
graph LR
    subgraph "Orchestration Layer"
        api["_api.py"] -- "calls" --> MCS["MagiCompileState"]
    end

    subgraph "Backend Management"
        MCS -- "triggers" --> CM["CompilerManager (magi_backend.py)"]
        CM -- "manages" --> PB["PiecewiseBackend (piecewise_backend.py)"]
    end

    subgraph "Codegen & Artifacts"
        PB -- "uses" --> ISA["InductorStandaloneAdaptor"]
        ISA -- "produces" --> MSF["MagiSerializableFunction (compile_artifacts.py)"]
    end
```
Sources: [magi_compiler/magi_backend/magi_backend.py:78-85](), [magi_compiler/magi_backend/magi_compiler_base.py:82-111](), [magi_compiler/magi_backend/piecewise_compiler.py:76-85]()

---

## Key Components Table

| Component | Responsibility | Primary File |
| :--- | :--- | :--- |
| `MagiCompileState` | Holds compilation state, handles JIT/AOT logic, and stores bytecode. | [magi_compiler/magi_backend/magi_compiler_base.py:73-80]() |
| `CompilerManager` | Manages the global compilation cache and artifact loading. | [magi_compiler/magi_backend/magi_backend.py:78-85]() |
| `PiecewiseBackend` | Splits the FX graph into subgraphs and orchestrates their compilation. | [magi_compiler/magi_backend/piecewise_backend.py:44-55]() |
| `FullGraphPassManager` | Executes optimization passes on the entire captured FX graph. | [magi_compiler/passes/pass_manager.py:27-35]() |
| `InductorStandaloneAdaptor` | Interface for calling Torch Inductor's standalone compilation. | [magi_compiler/magi_backend/piecewise_compiler.py:76-85]() |

Sources: [magi_compiler/magi_backend/magi_backend.py:78-91](), [magi_compiler/magi_backend/magi_compiler_base.py:73-80](), [magi_compiler/magi_backend/piecewise_backend.py:44-55]()

---

# Page: Compilation Orchestration and State Management

# Compilation Orchestration and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/_api.py](magi_compiler/_api.py)
- [magi_compiler/magi_backend/compile_artifacts.py](magi_compiler/magi_backend/compile_artifacts.py)
- [magi_compiler/magi_backend/magi_compiler_base.py](magi_compiler/magi_backend/magi_compiler_base.py)
- [magi_compiler/utils/compile_counter.py](magi_compiler/utils/compile_counter.py)
- [magi_compiler/utils/compile_time_monitor.py](magi_compiler/utils/compile_time_monitor.py)

</details>



This page details the core orchestration logic of MagiCompiler, focusing on how it manages the transition from high-level Python code to optimized, compiled artifacts. The system employs a "Compiler as Manager" philosophy, where the orchestration layer decides between Just-In-Time (JIT) execution, Ahead-Of-Time (AOT) loading, or full compilation based on the current state and configuration.

## MagiCompileState

The `MagiCompileState` class is the central repository for all metadata associated with a compiled target (either a `torch.nn.Module` or a standalone function). It is typically stored as a `_magi` attribute on the target object [magi_compiler/_api.py:146-150]().

Key responsibilities of `MagiCompileState` include:
*   **Metadata Storage**: Tracks the model index, tag, and dynamic argument dimensions [magi_compiler/magi_backend/magi_compiler_base.py:82-94]().
*   **Lazy Backend Initialization**: Initializes the `MagiBackend` only when a compilation path is actually triggered [magi_compiler/magi_backend/magi_compiler_base.py:112-122]().
*   **Bytecode Management**: Captures and stores the transformed Python bytecode produced by TorchDynamo to enable JIT fast paths [magi_compiler/magi_backend/magi_compiler_base.py:107-110]().
*   **AOT Lifecycle**: Manages the serialization, deserialization, and path generation for AOT artifacts [magi_compiler/magi_backend/magi_compiler_base.py:150-168]().

### State Transition and Orchestration Flow

The orchestration logic is primarily contained within the `_run_orchestration` function. It implements a multi-tier execution strategy to minimize overhead.

| Execution Path | Condition | Primary Action |
| :--- | :--- | :--- |
| **JIT Fast Path** | `state.compiled_code` is present | Swaps current frame's bytecode with `compiled_code` and executes [magi_compiler/_api.py:89-91](). |
| **AOT Fast Path** | `state.compile_config.aot` is True and artifacts exist | Loads serialized `MagiSerializableFunction` and executes [magi_compiler/_api.py:94-101](). |
| **Cold Start** | First execution | Triggers `torch.compile`, captures bytecode/artifacts, and executes [magi_compiler/_api.py:104-132](). |

**Sources:** [magi_compiler/magi_backend/magi_compiler_base.py:73-111](), [magi_compiler/_api.py:76-137]()

## Orchestration Logic Diagram

The following diagram illustrates how `_run_orchestration` interacts with `MagiCompileState` and the underlying TorchDynamo infrastructure.

**Orchestration Logic and Code Entities**
```mermaid
graph TD
    subgraph "Public API Layer"
        A["@magi_compile"] --> B["_magi_compile_class / _magi_compile_func"]
        B --> C["_lazy_init_magi_state"]
    end

    subgraph "Orchestration Logic (_api.py)"
        D["_run_orchestration"]
        C -.->|"Attaches _magi"| E["MagiCompileState"]
        D -->|Check JIT| F{"state.compiled_code?"}
        F -- Yes --> G["dispatch_to_compiled_fwd(mode='jit')"]
        F -- No --> H{"state.compile_config.aot?"}
        
        H -- Yes --> I["load_aot_compile_artifacts()"]
        I -- Success --> J["dispatch_to_compiled_fwd(mode='aot')"]
        
        H -- No / Miss --> K["_ensure_compiled()"]
        K --> L["torch.compile(backend=MagiBackend)"]
    end

    subgraph "State Management (magi_compiler_base.py)"
        E --> M["_capture_compiled_bytecode()"]
        L --> M
        M -->|Store| N["self.compiled_code"]
    end

    G --> O["Execute Bytecode"]
    J --> P["Execute Serialized Artifact"]
    N -.-> F
```
**Sources:** [magi_compiler/_api.py:76-137](), [magi_compiler/magi_backend/magi_compiler_base.py:112-147](), [magi_compiler/_api.py:138-170]()

## JIT vs AOT Fast Paths

MagiCompiler distinguishes between JIT (memory-cached bytecode) and AOT (disk-persistent artifacts) to handle different deployment scenarios.

### JIT Fast Path (Bytecode Capture)
During the first compilation, MagiCompiler uses a context manager `_capture_compiled_bytecode()` to intercept the transformed bytecode from TorchDynamo [magi_compiler/magi_backend/magi_compiler_base.py:186-213](). It installs a temporary hook in `InliningInstructionTranslator` to grab the `code_options` and stores the resulting `CodeType` object [magi_compiler/magi_backend/magi_compiler_base.py:199-204](). Subsequent calls bypass Dynamo entirely by using `dispatch_to_compiled_fwd` to run this cached bytecode [magi_compiler/_api.py:89-91]().

### AOT Fast Path (Serialization)
When `aot=True`, MagiCompiler leverages `MagiSerializableFunction` to package the FX graph, example inputs, and `CompileConfig` [magi_compiler/magi_backend/compile_artifacts.py:42-74]().
*   **Serialization**: Uses `GraphPickler` with custom patches to handle complex nodes and tensor metadata [magi_compiler/magi_backend/compile_artifacts.py:81-104]().
*   **Verification**: To ensure safety, a source checksum is saved. On load, `_verify_source_unchanged` checks if the original Python files have been modified [magi_compiler/magi_backend/magi_compiler_base.py:39-53](), [magi_compiler/magi_backend/magi_compiler_base.py:56-70]().

**Sources:** [magi_compiler/magi_backend/magi_compiler_base.py:186-213](), [magi_compiler/magi_backend/compile_artifacts.py:42-154]()

## Dynamo Config Isolation and Patching

To prevent MagiCompiler's internal requirements from leaking into the user's global environment, it uses isolation techniques.

### Isolated Config
The `_isolated_dynamo_config` context manager captures the current `torch._dynamo.config` and restores it after the block [magi_compiler/_api.py:61-74](). This is critical because MagiCompiler forcibly enables `enable_aot_compile` and modifies guard filters during AOT passes [magi_compiler/magi_backend/magi_compiler_base.py:137-138]().

### Runtime Workarounds
The system includes a specific workaround for TorchInductor's autotuning. The function `_patch_get_raw_stream` registers `_cuda_getCurrentRawStream` into Python's `builtins` as `get_raw_stream` [magi_compiler/_api.py:44-52](). This ensures that dynamically executed autotune snippets do not fail due to missing symbols [magi_compiler/_api.py:39-43]().

**Sources:** [magi_compiler/_api.py:39-74](), [magi_compiler/magi_backend/magi_compiler_base.py:126-138]()

## Data Flow: From Decoration to Execution

The following diagram maps the data flow from the user-facing decorator to the internal state objects and execution engines.

**Data Flow and System Entities**
```mermaid
flowchart LR
    UserCode["@magi_compile"] --> Target["Target Module/Func"]
    Target --> LazyInit["_lazy_init_magi_state"]
    
    subgraph "MagiCompileState (State Storage)"
        Config["CompileConfig"]
        Counter["compilation_counter"]
        BC["compiled_code (Bytecode)"]
        AOT["_aot_compiled_fn"]
    end
    
    LazyInit --> Config
    LazyInit --> Counter
    
    subgraph "Execution Engines"
        JIT["JIT Path: dispatch_to_compiled_fwd"]
        AOT_Path["AOT Path: load_aot_compile_artifacts"]
        Cold["Cold Path: _ensure_compiled"]
    end
    
    BC --> JIT
    AOT --> AOT_Path
    Cold --> BC
    Cold --> AOT
    
    subgraph "External Dependencies"
        Dynamo["torch._dynamo"]
        Inductor["torch._inductor"]
    end
    
    Cold --> Dynamo
    Dynamo --> Inductor
```

**Sources:** [magi_compiler/_api.py:76-137](), [magi_compiler/magi_backend/magi_compiler_base.py:73-111](), [magi_compiler/utils/compile_counter.py:24-48]()

## Monitoring and Observability

MagiCompiler integrates fine-grained monitoring into the orchestration process:
*   **CompileMonitor**: A singleton that tracks the wall-clock time spent in `torch.compile` [magi_compiler/utils/compile_time_monitor.py:21-55](). It is started before Dynamo tracing and ended after bytecode capture [magi_compiler/_api.py:111-134]().
*   **CompilationCounter**: A global singleton (`compilation_counter`) that tracks metrics such as `num_models_seen`, `num_backend_compilations`, and `num_cache_entries` [magi_compiler/utils/compile_counter.py:24-48]().
*   **Timeline Integration**: The `observe_lifecycle` decorator and `emit_after_dynamo_bytecode_transform` are used within the state management layer to feed events into the `magi_depyf` timeline [magi_compiler/magi_backend/magi_compiler_base.py:30-31]().

**Sources:** [magi_compiler/utils/compile_time_monitor.py:21-55](), [magi_compiler/utils/compile_counter.py:24-48](), [magi_compiler/_api.py:111-134]()

---

# Page: Magi Backend and Piecewise Compilation

# Magi Backend and Piecewise Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/magi_backend/_cache_data_cls.py](magi_compiler/magi_backend/_cache_data_cls.py)
- [magi_compiler/magi_backend/compile_artifacts.py](magi_compiler/magi_backend/compile_artifacts.py)
- [magi_compiler/magi_backend/magi_backend.py](magi_compiler/magi_backend/magi_backend.py)
- [magi_compiler/magi_backend/partition_rules.py](magi_compiler/magi_backend/partition_rules.py)
- [magi_compiler/magi_backend/piecewise_backend.py](magi_compiler/magi_backend/piecewise_backend.py)
- [magi_compiler/magi_backend/piecewise_compiler.py](magi_compiler/magi_backend/piecewise_compiler.py)

</details>



The MagiCompiler backend is responsible for taking a high-level FX graph (produced by TorchDynamo), partitioning it into subgraphs based on optimization boundaries, and orchestrating the compilation of these "pieces" using specialized adaptors. This "Piecewise Compilation" strategy allows MagiCompiler to apply different optimization configurations to different parts of the model and manage a granular compilation cache.

## Architecture Overview

The backend architecture consists of three primary layers:
1.  **`CompilerManager`**: The top-level orchestrator that manages the lifecycle of compilation, including cache lookups, context management, and artifact persistence.
2.  **`PiecewiseBackend`**: A runtime dispatcher that wraps compiled subgraphs. It handles the logic for switching between "general shape" (dynamic) and "static shape" (specialized) versions of a subgraph at execution time.
3.  **`CompilerInterface` Adaptors**: Concrete implementations (like `InductorStandaloneAdaptor`) that interface with the underlying compiler (e.g., PyTorch Inductor) to generate executable code.

### Backend Entity Mapping
The following diagram maps the logical compilation components to their implementation classes and files.

**Diagram: Backend Component Mapping**
```mermaid
graph TD
    subgraph "Magi Backend Core"
        CM["CompilerManager [magi_backend.py]"]
        PB["PiecewiseBackend [piecewise_backend.py]"]
        MSF["MagiSerializableFunction [compile_artifacts.py]"]
    end

    subgraph "Compiler Adaptors"
        CI["<< interface >>\nCompilerInterface [piecewise_compiler.py]"]
        ISA["InductorStandaloneAdaptor [piecewise_compiler.py]"]
        EA["EagerAdaptor [piecewise_compiler.py]"]
    end

    CM -->|uses| CI
    CI <|-- ISA
    CI <|-- EA
    PB -->|calls| CM
    MSF -->|wraps| PB
```
Sources: [magi_compiler/magi_backend/magi_backend.py:78-93](), [magi_compiler/magi_backend/piecewise_backend.py:37-61](), [magi_compiler/magi_backend/piecewise_compiler.py:58-65](), [magi_compiler/magi_backend/compile_artifacts.py:42-74]()

---

## CompilerManager and Cache Orchestration

The `CompilerManager` is the central hub for compilation state. It maintains a `cache` mapping `CacheEntry` (representing a specific graph index and shape) to a `CacheHandle` (pointing to the disk location of the compiled artifact).

### Compilation Flow
When `CompilerManager.compile` is called:
1.  **Cache Lookup**: It first checks if a valid artifact exists for the given `runtime_shape` and `graph_index` [magi_compiler/magi_backend/magi_backend.py:186-189]().
2.  **Context Setup**: It enters a `compile_context` which sets up `pass_context` and observability hooks [magi_compiler/magi_backend/magi_backend.py:98-105]().
3.  **Adaptor Execution**: It delegates the actual compilation to a `CompilerInterface` implementation [magi_compiler/magi_backend/magi_backend.py:202-210]().
4.  **Cache Update**: If successful, the new `CacheHandle` is stored in the manager's internal map [magi_compiler/magi_backend/magi_backend.py:213-214]().

### Cache Data Structures
The cache is persisted as a Python literal file (`magi_compile_cache.py`) for human readability and debugging [magi_compiler/magi_backend/magi_backend.py:84-85]().

| Class | Fields | Purpose |
| :--- | :--- | :--- |
| `CacheEntry` | `runtime_shape`, `graph_index`, `backend_name` | The unique key for a compiled piece. |
| `CacheHandle` | `key`, `path`, `restart_analysis_count` | Metadata about the location and stability of the artifact. |

Sources: [magi_compiler/magi_backend/_cache_data_cls.py:18-30](), [magi_compiler/magi_backend/magi_backend.py:107-141]()

---

## Piecewise Compilation Logic

The `PiecewiseBackend` acts as a runtime proxy. When a model is compiled, the full FX graph is split into $N$ submodules. Each submodule is assigned a `PiecewiseBackend` instance.

### Dynamic vs. Static Dispatch
MagiCompiler supports compiling specific "static" shapes (e.g., sequence lengths 1, 128, 2048) while falling back to a "general" dynamic shape for others.

**Diagram: Piecewise Runtime Dispatch**
```mermaid
sequenceDiagram
    participant User as Runtime Execution
    participant PB as PiecewiseBackend
    participant CM as CompilerManager
    participant Ind as Inductor

    User->>PB: __call__(*args)
    PB->>PB: Extract runtime_shape from args
    alt shape in compile_sizes
        alt not yet compiled
            PB->>CM: compile(runtime_shape)
            CM->>Ind: standalone_compile()
            Ind-->>PB: Return Static Runnable
        end
        PB->>User: Execute Static Runnable
    else shape not in compile_sizes
        PB->>User: Execute General Runnable (Dynamic)
    end
```
Sources: [magi_compiler/magi_backend/piecewise_backend.py:82-113](), [magi_compiler/magi_backend/magi_backend.py:195-210]()

### Subgraph Boundaries
The boundaries for splitting the graph are determined by `partition_rules.py`. It uses `resolve_defined_ops` to identify specific operators (like custom attention kernels) that should trigger a split [magi_compiler/magi_backend/partition_rules.py:22-48]().

---

## Inductor Standalone Adaptor

The `InductorStandaloneAdaptor` is the primary backend for production. It utilizes `torch._inductor.standalone_compile` (available in PyTorch 2.8+) to bypass the standard Dynamo overhead for subgraphs.

### Key Implementation Details:
*   **Hash Generation**: The adaptor computes a hash based on the system environment and PyTorch version to ensure cache validity [magi_compiler/magi_backend/piecewise_compiler.py:156-161]().
*   **Autotuning**: For static shapes, it enables `max_autotune` and `coordinate_descent_tuning` to optimize Triton kernels specifically for that workload [magi_compiler/magi_backend/piecewise_compiler.py:180-187]().
*   **Arity Validation**: When loading from cache, it validates the "arity" (number of arguments) of the generated code to prevent mismatches [magi_compiler/magi_backend/piecewise_compiler.py:43-55]().

Sources: [magi_compiler/magi_backend/piecewise_compiler.py:140-153](), [magi_compiler/magi_backend/piecewise_compiler.py:175-191]()

---

## Serialization and Artifacts

Compiled subgraphs are wrapped in `MagiSerializableFunction`. This class handles the complex task of pickling FX `GraphModule` objects and their associated metadata.

### Serialization Process
1.  **Monkey-patching**: It uses `GraphPicklerPatchUtils` to override the default PyTorch pickler behavior, ensuring that node-level data is captured correctly [magi_compiler/magi_backend/compile_artifacts.py:89-92]().
2.  **Config Embedding**: The `CompileConfig` is serialized into the artifact, making the compiled file self-contained [magi_compiler/magi_backend/compile_artifacts.py:86-88]().
3.  **AOT Rebuild**: Upon deserialization (`deserialize_compile_artifacts`), the backend is eagerly rebuilt by re-running the splitting and Inductor logic if necessary [magi_compiler/magi_backend/compile_artifacts.py:111-153]().

Sources: [magi_compiler/magi_backend/compile_artifacts.py:42-52](), [magi_compiler/magi_backend/compile_artifacts.py:81-104]()

---

# Page: Graph Transformation Passes

# Graph Transformation Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/passes/__init__.py](magi_compiler/passes/__init__.py)
- [magi_compiler/passes/full_graph/full_graph_pass_mgr.py](magi_compiler/passes/full_graph/full_graph_pass_mgr.py)
- [magi_compiler/passes/full_graph/remove_item.py](magi_compiler/passes/full_graph/remove_item.py)
- [magi_compiler/passes/full_graph/replace_sage_atten.py](magi_compiler/passes/full_graph/replace_sage_atten.py)
- [magi_compiler/passes/joint_graph/joint_graph_partition.py](magi_compiler/passes/joint_graph/joint_graph_partition.py)
- [magi_compiler/passes/pass_base/inductor_pass.py](magi_compiler/passes/pass_base/inductor_pass.py)
- [magi_compiler/passes/pass_base/magi_inductor_pass.py](magi_compiler/passes/pass_base/magi_inductor_pass.py)
- [magi_compiler/passes/pass_base/pass_context.py](magi_compiler/passes/pass_base/pass_context.py)
- [magi_compiler/passes/piecewise_graph/fix_functionalization.py](magi_compiler/passes/piecewise_graph/fix_functionalization.py)
- [magi_compiler/passes/piecewise_graph/post_cleanup.py](magi_compiler/passes/piecewise_graph/post_cleanup.py)
- [magi_compiler/passes/piecewise_graph/post_grad_pass_manager.py](magi_compiler/passes/piecewise_graph/post_grad_pass_manager.py)

</details>



The Graph Transformation Passes subsystem in MagiCompiler provides a multi-stage pipeline for optimizing and modifying FX graphs at different points in the compilation lifecycle. This includes pre-partitioning full-graph passes, custom joint-graph partitioning for activation recomputation, and piecewise post-gradient passes.

## Pass Infrastructure

All passes in MagiCompiler inherit from a base hierarchy that ensures compatibility with TorchInductor's caching mechanism and provides utilities for graph manipulation.

### Base Classes and Context
MagiCompiler extends `torch._inductor.custom_graph_pass.CustomGraphPass` to provide automatic UUID generation based on the source code of the pass implementation. This ensures that changes to a pass's logic correctly trigger recompilation in the Inductor cache.

*   **`InductorPass`**: Provides `uuid()` by hashing the source code of the class or function [magi_compiler/passes/pass_base/inductor_pass.py:27-40](). It also includes utility methods like `hash_source` and `hash_dict` [magi_compiler/passes/pass_base/inductor_pass.py:42-69]().
*   **`PassContext`**: A global state container managed via context manager that stores metadata like `runtime_shape` and `subgraph_index` for use during pass execution [magi_compiler/passes/pass_base/pass_context.py:20-44]().

### Pass Pipeline Overview

The following diagram illustrates the flow of a graph through the various pass managers:

**Graph Transformation Pipeline**
```mermaid
graph TD
    subgraph "Full Graph Stage"
        A["Input FX Graph (from Dynamo)"] --> B["FullGraphPassManager"]
        B --> C["AOTAutograd / Joint Graph"]
    end

    subgraph "Partitioning Stage"
        C --> D["CustomJointGraphPartitionFn"]
        D --> E["Forward Subgraph"]
        D --> F["Backward Subgraph"]
    end

    subgraph "Piecewise Stage"
        E --> G["PostGradPassManager (Piece 0)"]
        F --> H["PostGradPassManager (Piece 1)"]
        G --> I["Inductor Codegen"]
        H --> J["Inductor Codegen"]
    end

    B -- "Sources" --> B1["ReplaceSageAttentionPass"]
    B -- "Sources" --> B2["RemoveItemPass"]
    G -- "Sources" --> G1["PostCleanupPass"]
    G -- "Sources" --> G2["FixFunctionalizationPass"]
```
Sources: [magi_compiler/passes/full_graph/full_graph_pass_mgr.py:22-39](), [magi_compiler/passes/piecewise_graph/post_grad_pass_manager.py:46-58](), [magi_compiler/passes/joint_graph/joint_graph_partition.py:160-167]()

---

## Full Graph Passes

The `FullGraphPassManager` operates on the high-level FX graph immediately after TorchDynamo tracing but before the graph is split or lowered to ATen via AOTAutograd [magi_compiler/passes/full_graph/full_graph_pass_mgr.py:22-25]().

### Key Passes
1.  **`RemoveItemPass`**: Identifies patterns where a `placeholder` (input) is immediately followed by a `.item()` or `_local_scalar_dense` call before entering a binary operation [magi_compiler/passes/full_graph/remove_item.py:23-33](). It removes the scalar conversion and promotes the operation to a tensor-tensor op, keeping computation on the GPU [magi_compiler/passes/full_graph/remove_item.py:104-110]().
2.  **`ReplaceSageAttentionPass`**: Replaces calls to `athena.flash_attn_func` with `athena.sage_attn_func` when `enable_sage_attn` is toggled in the configuration [magi_compiler/passes/full_graph/replace_sage_atten.py:21-37]().

Sources: [magi_compiler/passes/full_graph/full_graph_pass_mgr.py:27-32](), [magi_compiler/passes/full_graph/remove_item.py:71-85](), [magi_compiler/passes/full_graph/replace_sage_atten.py:26-30]()

---

## Joint Graph Partitioning

The `CustomJointGraphPartitionFn` handles the division of the joint forward-backward graph into two distinct modules. It specifically implements heuristic-based activation recomputation to optimize memory usage during training [magi_compiler/passes/joint_graph/joint_graph_partition.py:160-168]().

### Heuristic Selection Logic
Instead of saving all activations, `heuristic_choose_saved_values_set` selects a subset of nodes to "save" for the backward pass [magi_compiler/passes/joint_graph/joint_graph_partition.py:127-158]():
*   **Primal Inputs**: Inputs required directly by the backward pass (e.g., weights in FSDP) are saved [magi_compiler/passes/joint_graph/joint_graph_partition.py:133-135]().
*   **Compute-Intensive Nodes (CIN)**: Nodes identified as compute-heavy (like Matmuls) are saved if they are followed by recomputable memory-intensive ops (like element-wise ops or activations) [magi_compiler/passes/joint_graph/joint_graph_partition.py:138-142]().
*   **Memory Optimization**: For patterns like `CIN -> aten.to`, the pass may choose to save the result of the `aten.to` (casting) operation if it reduces memory footprint (e.g., casting to lower precision) [magi_compiler/passes/joint_graph/joint_graph_partition.py:113-118]().

**Partitioning Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        P["custom_joint_graph_partition_fn"]
        H["heuristic_choose_saved_values_set"]
        CS["is_compute_sensitive_op"]
        RC["RecomputePolicy"]
    end

    subgraph "Logic Flow"
        Step1["Check RecomputePolicy"] --> P
        P --> H
        H --> CS
        CS --> Result["Identify Save Tensors"]
    end
```
Sources: [magi_compiler/passes/joint_graph/joint_graph_partition.py:44-55](), [magi_compiler/passes/joint_graph/joint_graph_partition.py:127-131](), [magi_compiler/passes/joint_graph/joint_graph_partition.py:168-170]()

---

## Post-Grad Piecewise Passes

The `PostGradPassManager` runs on each individual subgraph (piece) after partitioning and AOTAutograd lowering, but before Inductor's own internal passes [magi_compiler/passes/piecewise_graph/post_grad_pass_manager.py:46-58]().

### Execution Order
The manager executes passes in a specific sequence to ensure graph integrity:
1.  **Custom Passes**: Registered via `add()` [magi_compiler/passes/piecewise_graph/post_grad_pass_manager.py:89-91]().
2.  **`PostCleanupPass`**: Performs `stable_topological_sort` and `eliminate_dead_code` to clean up artifacts from previous transformations [magi_compiler/passes/piecewise_graph/post_cleanup.py:22-34]().
3.  **`FixFunctionalizationPass`**: The final step which "defunctionalizes" specific operations to avoid redundant tensor copies [magi_compiler/passes/piecewise_graph/post_grad_pass_manager.py:78]().

### FixFunctionalization Details
This pass identifies `auto_functionalized` nodes and replaces them with their in-place or mutated equivalents [magi_compiler/passes/piecewise_graph/fix_functionalization.py:30-45](). Key targets include:
*   **Rotary Embeddings**: Replaces functionalized rotary embeddings with in-place versions, often collapsing `slice_scatter` patterns [magi_compiler/passes/piecewise_graph/fix_functionalization.py:50-81]().
*   **Fused Normalization**: Handles `fused_add_rms_norm` and various quantized variants (static FP8, dynamic per-token) [magi_compiler/passes/piecewise_graph/fix_functionalization.py:92-101]().
*   **Activation Functions**: Specifically `silu_and_mul` and its quantized counterparts [magi_compiler/passes/piecewise_graph/fix_functionalization.py:107-112]().

**Functionalization Entity Mapping**
```mermaid
graph LR
    subgraph "Magi Classes"
        PGM["PostGradPassManager"]
        FFP["FixFunctionalizationPass"]
        PCP["PostCleanupPass"]
    end

    subgraph "External Ops"
        AF["auto_functionalized"]
        SS["slice_scatter"]
        DCE["eliminate_dead_code"]
    end

    PGM -- "calls" --> PCP
    PGM -- "calls" --> FFP
    FFP -- "targets" --> AF
    FFP -- "removes" --> SS
    PCP -- "calls" --> DCE
```
Sources: [magi_compiler/passes/piecewise_graph/post_grad_pass_manager.py:64-78](), [magi_compiler/passes/piecewise_graph/fix_functionalization.py:44-50](), [magi_compiler/passes/piecewise_graph/post_cleanup.py:32-33]()

---

# Page: Custom Operator Registration

# Custom Operator Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/_magi_register_custom_op.py](magi_compiler/_magi_register_custom_op.py)
- [magi_compiler/config.py](magi_compiler/config.py)
- [magi_compiler/magi_backend/partition_rules.py](magi_compiler/magi_backend/partition_rules.py)

</details>



The `magi_register_custom_op` decorator is the primary mechanism for integrating custom C++ or Python kernels into the MagiCompiler compilation pipeline. It bridges the gap between raw kernel implementations and the FX graph, providing the necessary metadata for shape inference, autograd support, and graph partitioning.

## Overview and Purpose

Custom operators in MagiCompiler are more than just opaque function calls. By using `@magi_register_custom_op`, developers can inform the compiler about an operator's behavior regarding memory, computation, and graph structure. This registration allows the `MagiCompiler` backend to make informed decisions during transformation passes, such as whether to split a graph at an operator boundary or whether to prioritize an operator's outputs for recomputation.

### Key Registration Flags

*   **`is_subgraph_boundary`**: When set to `True`, the compiler treats this operator as a hard boundary for piecewise compilation. The operator will be added to `CompileConfig.splitting_ops` [magi_compiler/_magi_register_custom_op.py:182-183]().
*   **`is_compute_sensitive`**: When set to `True`, the operator is marked as computationally expensive (e.g., a heavy MatMul or Attention kernel). These operators are added to `RecomputeConfig.custom_compute_sensitive_ops` [magi_compiler/_magi_register_custom_op.py:180-181](), signaling to the `HEURISTIC` recomputation policy that their outputs should be saved rather than recomputed [magi_compiler/config.py:88-92]().

## Registration Workflow

The registration process involves wrapping the function with `torch.library.custom_op` and attaching metadata inference functions (meta-functions).

### Data Flow: From Decoration to Global Config

The following diagram illustrates how the decorator parameters propagate into the system's global configuration and the PyTorch operator registry.

**Operator Registration Data Flow**
```mermaid
graph TD
    subgraph "User Code"
        [fn] -- "@magi_register_custom_op" --> [Decorator]
    end

    subgraph "MagiCompiler Registration Logic"
        [Decorator] --> [NameGen]
        [NameGen] -- "{namespace}::{func_name}" --> [op_name]
        
        [Decorator] -- "is_subgraph_boundary=True" --> [ConfigUpdate]
        [Decorator] -- "is_compute_sensitive=True" --> [ConfigUpdate]
        
        [ConfigUpdate] --> [CompileConfig.splitting_ops]
        [ConfigUpdate] --> [RecomputeConfig.custom_compute_sensitive_ops]
    end

    subgraph "PyTorch Integration"
        [op_name] --> [torch.library.custom_op]
        [fn] --> [torch.library.custom_op]
        [MetaFn] -- "register_fake" --> [torch.library.custom_op]
        [BackwardFn] -- "register_autograd" --> [torch.library.custom_op]
    end

    [torch.library.custom_op] --> [FX Graph / Inductor]
```
**Sources:** [magi_compiler/_magi_register_custom_op.py:168-195](), [magi_compiler/config.py:104-110](), [magi_compiler/config.py:182-184]()

## Implementation Details

### Automated Metadata Inference
MagiCompiler attempts to automate the creation of "meta functions" (required for FakeTensor propagation in FX graphs) by inspecting the function's signature and type annotations.

1.  **Identity Meta Function**: If no `infer_output_meta_fn` is provided, `_create_identity_meta_fn` is used. It inspects the `return_annotation` to determine the number of outputs [magi_compiler/_magi_register_custom_op.py:23-47]() and returns `torch.empty_like` tensors based on the first $N$ tensor inputs [magi_compiler/_magi_register_custom_op.py:78-120]().
2.  **Parameter-Based Meta Function**: If a list of strings is provided to `infer_output_meta_fn`, `_create_meta_fn_from_param_names` creates a meta function that uses those specific input parameters as templates for the output shapes and dtypes [magi_compiler/_magi_register_custom_op.py:123-165]().

### Operator Naming
To avoid collisions, `_generate_op_name` creates a unique identifier using the format `{filename_stem}::{function_name}`. It uses `inspect.getfile(fn)` to determine the source module and sanitizes the filename to ensure it is a valid PyTorch namespace [magi_compiler/_magi_register_custom_op.py:50-75]().

### Code Entity Mapping

The following diagram maps the logical components of the registration system to the specific functions and classes in the codebase.

**Code Entity Mapping: Registration Subsystem**
```mermaid
classDiagram
    class DecoratorAPI {
        <<function>>
        _magi_register_custom_op_impl()
    }
    class MetadataInference {
        <<internal>>
        _create_identity_meta_fn()
        _create_meta_fn_from_param_names()
        _get_num_outputs_from_return_annotation()
    }
    class ConfigIntegration {
        <<singleton>>
        CompileConfig
        RecomputeConfig
    }
    class NameManagement {
        <<internal>>
        _generate_op_name()
    }

    DecoratorAPI ..> NameManagement : "generates op_name"
    DecoratorAPI ..> MetadataInference : "creates meta_fn"
    DecoratorAPI ..> ConfigIntegration : "updates splitting_ops / sensitive_ops"
    DecoratorAPI ..> torch_library : "calls custom_op()"
```
**Sources:** [magi_compiler/_magi_register_custom_op.py:23-165](), [magi_compiler/_magi_register_custom_op.py:168-195](), [magi_compiler/config.py:144-150]()

## Integration with Partitioning Rules

Once an operator is registered and its name is added to the `CompileConfig`, the `resolve_defined_ops` utility is used by the backend to convert these string names into `torch._ops.OpOverload` objects [magi_compiler/magi_backend/partition_rules.py:22-48](). 

This resolution is critical for the `PiecewiseBackend`, which iterates through the FX graph and checks if a node's target matches any operator in the `splitting_ops` list. If a match is found, the graph is sliced at that point to create a new compilation unit.

| Flag | Impacted Config Field | Backend Behavior |
| :--- | :--- | :--- |
| `is_subgraph_boundary` | `splitting_ops` | Forces a break in the FX graph; the op becomes the start/end of a piecewise segment. |
| `is_compute_sensitive` | `custom_compute_sensitive_ops` | The `HEURISTIC` recompute policy will avoid re-calculating this op during the backward pass. |

**Sources:** [magi_compiler/_magi_register_custom_op.py:179-183](), [magi_compiler/magi_backend/partition_rules.py:41-43](), [magi_compiler/config.py:104-110]()

---

# Page: CUDA Graph Management

# CUDA Graph Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AutoCudaGraphDesign.md](docs/AutoCudaGraphDesign.md)
- [docs/assets/h100_inference.png](docs/assets/h100_inference.png)
- [docs/assets/rtx5090_inference.png](docs/assets/rtx5090_inference.png)
- [magi_compiler/magi_backend/cuda_graph_mgr.py](magi_compiler/magi_backend/cuda_graph_mgr.py)

</details>



The **AutoCudaGraph** system is a specialized optimization module within MagiCompiler designed to eliminate CPU-side overhead during neural network inference. By automating the capture, caching, and replay of CUDA Graphs, it allows the GPU to execute sequences of kernels without intervening CPU dispatch, which is critical for high-throughput Transformer architectures [docs/AutoCudaGraphDesign.md:5-10]().

## Overview of AutoCudaGraph

AutoCudaGraph targets dynamic workloads, specifically Transformer models with varying sequence lengths. It manages the entire lifecycle of a CUDA Graph—from initial capture during a "slow path" warmup to high-speed replay in the "fast path" [docs/AutoCudaGraphDesign.md:84-91]().

Key capabilities include:
*   **Dynamic Shape Adaptation**: Supporting sequence length expansion via static tensor buffer management [docs/AutoCudaGraphDesign.md:8-9]().
*   **Memory Efficiency**: Utilizing a global memory pool to minimize fragmentation and reusing static buffers across different dynamic shapes [docs/AutoCudaGraphDesign.md:9-10]().
*   **Minimal Intrusion**: Integration via the `@cuda_graph_enable_if` decorator, requiring little change to existing model code [docs/AutoCudaGraphDesign.md:7-8]().

### System Architecture: Code to Entity Mapping

The following diagram illustrates how high-level CUDA Graph concepts map to specific classes and data structures in the `magi_compiler/magi_backend/cuda_graph_mgr.py` file.

**CUDA Graph Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Manager["Central Manager"]
        CacheKey["Two-Tier Cache Key"]
        Buffer["Static Buffers"]
        StoredGraph["Graph Instance"]
    end

    subgraph "Code Entity Space (magi_compiler/magi_backend/cuda_graph_mgr.py)"
        CudaGraphMgr["class CudaGraphMgr"]
        Signatures["StaticSignature &<br/>DynamicSignature"]
        StaticEntry["class StaticTensorEntry"]
        GraphEntry["class GraphEntry"]
    end

    Manager --> CudaGraphMgr
    CacheKey --> Signatures
    Buffer --> StaticEntry
    StoredGraph --> GraphEntry

    CudaGraphMgr -- "uses" --> Signatures
    CudaGraphMgr -- "manages" --> StaticEntry
    StaticEntry -- "contains" --> GraphEntry
```
Sources: [docs/AutoCudaGraphDesign.md:14-21](), [magi_compiler/magi_backend/cuda_graph_mgr.py:17-21](), [magi_compiler/magi_backend/cuda_graph_mgr.py:115-144]()

---

## Key Subsystems

### CudaGraphMgr and Data Structures
The `CudaGraphMgr` acts as a singleton that orchestrates all graph operations. It uses a two-tier signature system to identify compatible graphs:
1.  **StaticSignature**: Encodes fixed properties like function names, tensor dtypes, and static dimensions (e.g., hidden size) [magi_compiler/magi_backend/cuda_graph_mgr.py:115-118]().
2.  **DynamicSignature**: Tracks dimensions that change at runtime, such as sequence length, and literal parameters [magi_compiler/magi_backend/cuda_graph_mgr.py:121-124]().

For a detailed breakdown of the signature system, memory pool management, and the `StaticTensorEntry` lifecycle, see **[CudaGraphMgr: Design and Data Structures](#3.1)**.

### Execution Modes: PIECEWISE vs. FULL
MagiCompiler supports two primary modes for CUDA Graph integration:
*   **PIECEWISE**: Integrates with the piecewise compilation backend, allowing specific subgraphs to be graphed while others run as standard Inductor-compiled kernels.
*   **FULL**: Attempts to capture the entire model execution in a single graph, subject to constraints like the absence of CPU/GPU synchronization.

These modes utilize the `InplaceSubstituteFakeClass` interface to handle stateful objects during replay [magi_compiler/magi_backend/cuda_graph_mgr.py:25-32](). For details on configuration and constraints, see **[CUDA Graph Modes: PIECEWISE and FULL](#3.2)**.

---

## Operational Flow

The system distinguishes between a **Slow Path (Capture)** and a **Fast Path (Replay)**.

**Capture vs. Replay Logic**
```mermaid
graph TD
    Start["Call @cuda_graph_enable_if function"] --> CheckCache{"Valid Graph in<br/>CudaGraphMgr.cache?"}
    
    subgraph "Fast Path (Replay)"
        CheckCache -- "Yes" --> Slice["Slice Static Tensors<br/>(ArgsUtils.replace_sliced_with_static)"]
        Slice --> Replay["torch.cuda.CUDAGraph.replay()"]
        Replay --> Wrap["Wrap Output Template<br/>(OutputTemplateEntry)"]
    end

    subgraph "Slow Path (Capture)"
        CheckCache -- "No" --> Warmup["Execute Function (Warmup)"]
        Warmup --> Expand["Expand Static Tensors<br/>(get_expanded_static_tensors)"]
        Expand --> Capture["wrapped_graph_capture()"]
        Capture --> Store["Store in StaticTensorEntry"]
    end
    
    Wrap --> End["Return Result"]
    Store --> End
```
Sources: [docs/AutoCudaGraphDesign.md:84-98](), [magi_compiler/magi_backend/cuda_graph_mgr.py:189-195]()

### Performance Impact
By eliminating the Python interpreter and PyTorch overhead during the fast path, AutoCudaGraph significantly reduces latency, particularly on high-end hardware where CPU dispatch is often the bottleneck.

| Feature | Without CUDA Graph | With AutoCudaGraph |
| :--- | :--- | :--- |
| **CPU Overhead** | High (Per-kernel dispatch) | Minimal (Single graph launch) |
| **Memory Allocation** | Dynamic (Per-run) | Static (Pre-allocated buffers) |
| **Dynamic Shapes** | Supported natively | Supported via buffer expansion |

Sources: [docs/AutoCudaGraphDesign.md:5-10](), [docs/AutoCudaGraphDesign.md:100-104]()

---

## Child Pages
*   **[CudaGraphMgr: Design and Data Structures](#3.1)**: Deep dive into the singleton implementation, the `HashableDataclass` system for cache keys, and static tensor expansion logic.
*   **[CUDA Graph Modes: PIECEWISE and FULL](#3.2)**: Details on the `@cuda_graph_enable_if` decorator, handling in-place updates, and architectural constraints.

---

# Page: CudaGraphMgr: Design and Data Structures

# CudaGraphMgr: Design and Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AutoCudaGraphDesign.md](docs/AutoCudaGraphDesign.md)
- [magi_compiler/cuda/__init__.py](magi_compiler/cuda/__init__.py)
- [magi_compiler/cuda/cudart.py](magi_compiler/cuda/cudart.py)
- [magi_compiler/magi_backend/cuda_graph_mgr.py](magi_compiler/magi_backend/cuda_graph_mgr.py)

</details>



The `CudaGraphMgr` is a central management singleton within MagiCompiler designed to automate the lifecycle of CUDA Graphs. It addresses the overhead of CPU-side kernel dispatch by capturing computation graphs and replaying them with static memory buffers. It is specifically optimized for Transformer architectures where sequence lengths may change dynamically, requiring a sophisticated two-tier signature system and buffer expansion logic.

[magi_compiler/magi_backend/cuda_graph_mgr.py:146-146]()
[docs/AutoCudaGraphDesign.md:5-10]()

## Architecture Overview

The system operates on a "Capture once, Replay many" principle. When a function decorated with `@cuda_graph_enable_if` is executed, the `CudaGraphMgr` determines if a compatible graph already exists. If not, it performs a "slow path" capture; otherwise, it executes a "fast path" replay.

### Code-to-Entity Mapping: Execution Flow

The following diagram illustrates how high-level execution concepts map to specific classes and methods in the codebase.

**Diagram: CudaGraphMgr Execution Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Function Call"]
        B["Check Cache"]
        C["Slow Path (Capture)"]
        D["Fast Path (Replay)"]
        E["Memory Management"]
    end

    subgraph "Code Entity Space"
        A --> F["@cuda_graph_enable_if"]
        F --> G["CudaGraphMgr.run()"]
        G --> H["StaticSignature / DynamicSignature"]
        H --> I{Cache Hit?}
        I -- "No" --> J["wrapped_graph_capture()"]
        I -- "Yes" --> K["wrapped_graph_replay()"]
        J --> L["get_expanded_static_tensors()"]
        L --> M["graph_mem_pool"]
    end
```
Sources: [magi_compiler/magi_backend/cuda_graph_mgr.py:17-30](), [docs/AutoCudaGraphDesign.md:23-29]()

## Signature System

MagiCompiler uses a two-tier hashing system to manage the relationship between static memory buffers and specific execution graphs.

### 1. StaticSignature
The `StaticSignature` acts as the primary key for `StaticTensorEntry`. It encodes properties that necessitate a reallocation of the underlying CUDA memory buffers.
* **Function Name**: The identifier of the captured module/function.
* **Tensor Static Info**: Includes `dtype` and "static" dimensions. In MagiCompiler, for N-dimensional tensors (N > 1), only the last dimension is considered static (e.g., hidden dimension), while others are treated as dynamic.
* **Implementation**: `StaticSignature` [magi_compiler/magi_backend/cuda_graph_mgr.py:115-118]().

### 2. DynamicSignature
The `DynamicSignature` is a secondary key used to look up specific `GraphEntry` instances within a static buffer context.
* **Tensor Dynamic Info**: Tracks actual shapes of dynamic dimensions (e.g., current sequence length).
* **Literals**: Captures non-tensor arguments (integers, strings, booleans) passed to the function.
* **Implementation**: `DynamicSignature` [magi_compiler/magi_backend/cuda_graph_mgr.py:121-124]().

Sources: [magi_compiler/magi_backend/cuda_graph_mgr.py:96-124](), [docs/AutoCudaGraphDesign.md:32-53]()

## Data Structures

The manager maintains a hierarchical cache to ensure memory reuse and graph validity.

| Class | Role | Key Attributes |
| :--- | :--- | :--- |
| `StaticTensorEntry` | Manages pre-allocated GPU buffers for inputs/outputs. | `input_tensors`, `output_tensors`, `template_entry_dict` |
| `OutputTemplateEntry` | Maps dynamic shapes to layer-specific graphs and output structures. | `graph_entry_dict`, `output_template` |
| `GraphEntry` | Holds the actual `torch.cuda.CUDAGraph` object and its state. | `graph`, `inconsistent`, `invalid` |

**Diagram: Cache Hierarchy**
```mermaid
classDiagram
    class CudaGraphMgr {
        +Dict cache
        +graph_mem_pool
        +run()
    }
    class StaticTensorEntry {
        +List input_tensors
        +List output_tensors
        +Dict template_entry_dict
    }
    class OutputTemplateEntry {
        +Dict graph_entry_dict
        +Any output_template
    }
    class GraphEntry {
        +CUDAGraph graph
        +bool inconsistent
        +bool invalid
    }

    CudaGraphMgr "1" -- "*" StaticTensorEntry : Keyed by StaticSignature
    StaticTensorEntry "1" -- "*" OutputTemplateEntry : Keyed by DynamicSignature
    OutputTemplateEntry "1" -- "*" GraphEntry : Keyed by layer_number
```
Sources: [magi_compiler/magi_backend/cuda_graph_mgr.py:127-144](), [docs/AutoCudaGraphDesign.md:56-82]()

## Tensor Expansion and Memory Management

A critical feature of `CudaGraphMgr` is the ability to handle increasing sequence lengths without constant re-capturing.

### Expansion Logic
When `get_expanded_static_tensors()` is called, the manager compares the required shape against the existing static buffer:
1. If the new shape fits within the current buffer, the existing buffer is reused.
2. If the new shape exceeds the buffer, a new, larger buffer is allocated.
3. **Invalidation**: When a buffer is expanded, all existing `GraphEntry` objects associated with that `StaticTensorEntry` are marked as `invalid = True` [magi_compiler/magi_backend/cuda_graph_mgr.py:130](), as the CUDA Graph pointers now point to stale memory addresses.

### Memory Pool
To minimize fragmentation and allocation overhead, `CudaGraphMgr` maintains a `graph_mem_pool` [magi_compiler/magi_backend/cuda_graph_mgr.py:20](). This pool is shared across all captured graphs, allowing PyTorch's caching allocator to manage the internal graph memory efficiently.

Sources: [magi_compiler/magi_backend/cuda_graph_mgr.py:461-510](), [docs/AutoCudaGraphDesign.md:8-10](), [docs/AutoCudaGraphDesign.md:54-65]()

## Execution Paths

### Slow Path: Capture
Triggered during the first encounter of a signature or after a tensor expansion.
1. **Warmup**: The function is executed once eagerly to initialize weights and internal states [docs/AutoCudaGraphDesign.md:93-98]().
2. **Allocation**: Static tensors are prepared via `get_expanded_static_tensors()`.
3. **Capture**: `torch.cuda.make_graphed_callables` or manual `graph.capture_begin()` is used to record operations into the `GraphEntry`.

### Fast Path: Replay
Triggered when a valid `GraphEntry` exists for the current `StaticSignature`, `DynamicSignature`, and `layer_number`.
1. **Input Copying**: Runtime inputs are copied into the static input buffers using `copy_()`. If the input is smaller than the static buffer, a slice is used [magi_compiler/magi_backend/cuda_graph_mgr.py:189-210]().
2. **Replay**: `graph.replay()` is invoked.
3. **Output Wrapping**: The `output_template` (often a `FakeTensor` or a custom dataclass) is used to reconstruct the expected Python return object from the static output buffers [magi_compiler/magi_backend/cuda_graph_mgr.py:134-137]().

Sources: [magi_compiler/magi_backend/cuda_graph_mgr.py:643-740](), [docs/AutoCudaGraphDesign.md:85-98]()

---

# Page: CUDA Graph Modes: PIECEWISE and FULL

# CUDA Graph Modes: PIECEWISE and FULL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/config.py](magi_compiler/config.py)
- [magi_compiler/magi_backend/cuda_graph_mgr.py](magi_compiler/magi_backend/cuda_graph_mgr.py)
- [magi_compiler/magi_backend/piecewise_backend.py](magi_compiler/magi_backend/piecewise_backend.py)

</details>



The CUDA Graph management system in MagiCompiler provides two distinct modes for capturing and replaying GPU operations to eliminate CPU-side overhead. These modes, defined in the `CudaGraphMode` enum, determine the granularity at which CUDA Graphs are applied relative to the compilation strategy.

## Overview of CUDA Graph Modes

MagiCompiler integrates CUDA Graph support through the `CudaGraphMgr` singleton, which handles the lifecycle of graph capture, memory pool management, and replay.

| Mode | Scope | Primary Use Case |
| :--- | :--- | :--- |
| `CudaGraphMode.NONE` | No CUDA Graphs used. | Debugging or models with high data-dependent control flow. |
| `CudaGraphMode.PIECEWISE` | Captured per compiled subgraph. | Models using piecewise compilation where subgraphs are stable. |
| `CudaGraphMode.FULL` | Captured for the entire model execution. | Small to medium models with no CPU/GPU synchronization. |

Sources: [magi_compiler/config.py:44-57](), [magi_compiler/magi_backend/cuda_graph_mgr.py:223-225]()

---

## PIECEWISE Mode Integration

In `PIECEWISE` mode, MagiCompiler wraps each compiled subgraph (generated by the `PiecewiseBackend`) with a CUDA Graph. This allows for fine-grained acceleration even if some parts of the model cannot be graphed (e.g., due to CPU/GPU sync points).

### Data Flow and Interaction
The `CudaGraphMgr` uses a two-tier signature system to manage these piecewise graphs:
1.  **StaticSignature**: Based on function name, tensor dtypes, and "static" shape properties (e.g., the last dimension of a hidden state). [magi_compiler/magi_backend/cuda_graph_mgr.py:115-118]()
2.  **DynamicSignature**: Based on runtime shapes and literal values (e.g., batch size, sequence length). [magi_compiler/magi_backend/cuda_graph_mgr.py:121-124]()

### Implementation Logic
The following diagram illustrates how the `PiecewiseBackend` interacts with `CudaGraphMgr` during execution:

**Piecewise CUDA Graph Execution Flow**
```mermaid
sequenceDiagram
    participant PB as PiecewiseBackend
    participant CGM as CudaGraphMgr
    participant CG as torch.cuda.CUDAGraph

    PB->>CGM: @cuda_graph_enable_if check
    alt is_enabled and mode == PIECEWISE
        CGM->>CGM: generate_signatures(args)
        CGM->>CGM: lookup GraphEntry
        alt Cache Hit
            CGM->>CG: replay()
        else Cache Miss (Slow Path)
            CGM->>CGM: capture_begin()
            CGM->>PB: execute original_func
            CGM->>CGM: capture_end()
            CGM->>CGM: store GraphEntry
        end
    else disabled
        PB->>PB: execute eager/inductor code
    end
```
Sources: [magi_compiler/magi_backend/piecewise_backend.py:82-113](), [magi_compiler/magi_backend/cuda_graph_mgr.py:383-435]()

---

## FULL Mode Integration

In `FULL` mode, the entire model execution is wrapped in a single CUDA Graph capture. This mode is activated via the `@magi_compile` decorator when `cuda_graph_mode=CudaGraphMode.FULL` is specified in the `CompileConfig`.

### Constraints for FULL Mode
- **No CPU/GPU Sync**: The model must not contain operations that force a synchronization (e.g., `.item()`, `.nonzero()`, or printing tensor values). [magi_compiler/magi_backend/cuda_graph_mgr.py:230-235]()
- **No Data-Dependent Control Flow**: Branching based on tensor values is not allowed within a captured graph.
- **Static Weights**: Weights must remain at fixed memory addresses or be handled via the `InplaceSubstituteFakeClass` interface.

Sources: [magi_compiler/config.py:195-200](), [magi_compiler/magi_backend/cuda_graph_mgr.py:25-32]()

---

## Key Interfaces and Decorators

### @cuda_graph_enable_if
This decorator is used to conditionally enable CUDA Graph capture for specific functions or subgraphs. It evaluates the `CudaGraphMode` and internal state before deciding whether to route the call through the `CudaGraphMgr.capture_or_replay` logic.

### InplaceSubstituteFakeClass
When capturing graphs, MagiCompiler often uses "static" tensors that act as placeholders for inputs and outputs. For complex objects (like `InferenceParams` or custom metadata classes), the `InplaceSubstituteFakeClass` interface tells the `CudaGraphMgr` to update the attributes of the existing instance in-place rather than replacing the object entirely. This ensures that references held by the CUDA Graph remain valid.

[magi_compiler/magi_backend/cuda_graph_mgr.py:25-32]()

---

## System Architecture: Natural Language to Code Entity Mapping

The following diagram maps high-level CUDA Graph concepts to their specific implementation classes in the codebase.

**Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "Logic & Control"
        "CUDA Graph Strategy" -->|maps to| CGM_Enum["CudaGraphMode (Enum)"]
        "Capture Orchestrator" -->|maps to| CGM_Class["CudaGraphMgr (Singleton)"]
        "Conditional Activation" -->|maps to| CGE_Decorator["@cuda_graph_enable_if"]
    end

    subgraph "Data Structures"
        "Graph Metadata" -->|maps to| GE_Struct["GraphEntry (Dataclass)"]
        "Input/Output Buffers" -->|maps to| STE_Struct["StaticTensorEntry (Dataclass)"]
        "Shape Specialization" -->|maps to| DS_Struct["DynamicSignature (Dataclass)"]
    end

    CGM_Enum --> CGM_Class
    CGE_Decorator --> CGM_Class
    CGM_Class --> GE_Struct
    CGM_Class --> STE_Struct
    STE_Struct --> DS_Struct
```
Sources: [magi_compiler/config.py:44-57](), [magi_compiler/magi_backend/cuda_graph_mgr.py:121-144](), [magi_compiler/magi_backend/cuda_graph_mgr.py:383-385]()

### Implementation Detail: The Slow Path (Capture)
When a signature is not found in the `template_entry_dict`, the system enters the slow path:
1.  **Tensor Expansion**: Input tensors are copied into pre-allocated static buffers. If the runtime tensor is smaller than the static buffer, only a slice is used. [magi_compiler/magi_backend/cuda_graph_mgr.py:189-204]()
2.  **Warmup**: The function is executed once to initialize any lazy kernels. [magi_compiler/magi_backend/cuda_graph_mgr.py:534-540]()
3.  **Capture**: `torch.cuda.make_graphed_callables` or manual `graph.capture_begin()` is used to record the stream. [magi_compiler/magi_backend/cuda_graph_mgr.py:545-560]()

Sources: [magi_compiler/magi_backend/cuda_graph_mgr.py:139-144](), [magi_compiler/magi_backend/cuda_graph_mgr.py:488-510]()

---

# Page: CPU Offloading System

# CPU Offloading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AutoCPUOffload.md](docs/AutoCPUOffload.md)
- [docs/assets/offload/base_offload_profile.png](docs/assets/offload/base_offload_profile.png)
- [docs/assets/offload/heuristic_offload.png](docs/assets/offload/heuristic_offload.png)
- [docs/assets/offload/heuristic_offload_profile.png](docs/assets/offload/heuristic_offload_profile.png)
- [magi_compiler/offload/__init__.py](magi_compiler/offload/__init__.py)

</details>



The **CPU Offloading System** in MagiCompiler is designed to enable the execution of ultra-large models on hardware with limited GPU memory. Unlike traditional offloading which often results in GPU "starvation" due to PCIe bandwidth bottlenecks, MagiCompiler utilizes a graph-based asynchronous pipeline to overlap computation with data transmission [docs/AutoCPUOffload.md:5-20]().

The system is particularly optimized for high-computational-efficiency models where the "overlap window" for prefetching is extremely short [docs/AutoCPUOffload.md:7-15]().

### System Architecture

The offloading system operates by analyzing the `torch.fx` graph to determine the lifecycle of every weight and activation. It uses a dedicated CUDA Stream for Host-to-Device (H2D) transfers, ensuring that weights for future submodules are pulled into GPU memory while the current submodule is still executing [docs/AutoCPUOffload.md:19-23]().

The following diagram illustrates the relationship between the high-level offload components and their implementation entities:

**Offload System Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Offload Executor"]
        B["Offload Scheduler"]
        C["Offload Profiler"]
    end

    subgraph "Code Entity Space"
        A --- E1["OffloadExecutor (offload_warpper.py)"]
        A --- E2["OffloadWrapper (offload_warpper.py)"]
        B --- S1["BaseScheduler (scheduler.py)"]
        B --- S2["CostEffectiveScheduler (scheduler.py)"]
        B --- S3["HeuristicScheduler (scheduler.py)"]
        C --- P1["OffloadProfiler (profiler.py)"]
    end

    E1 -->|Uses| S1
    E1 -->|Uses| P1
    E2 -->|Wraps| E1
```
Sources: [docs/AutoCPUOffload.md:17-23](), [docs/AutoCPUOffload.md:31-35]()

### Core Components

The system is divided into two primary functional layers:

1.  **Execution and Lifecycle Management**: Handled by the `OffloadExecutor`. It performs graph analysis to calculate `user_counts` for each node, enabling a "use-and-discard" memory release strategy [docs/AutoCPUOffload.md:31-33]().
2.  **Scheduling and Strategy**: Handled by the `OffloadScheduler` hierarchy. It determines the residency priority of weights and the precise timing for prefetch triggers [docs/AutoCPUOffload.md:23-24]().

### Low-Level Memory Optimizations

To maximize PCIe bandwidth and minimize CPU overhead, the system implements two critical memory configurations:
*   **Distributed Shared Memory**: Weights are reused within contiguous memory blocks via `torch.from_file(shared=True)` when `model_cpu_offload` is enabled [docs/AutoCPUOffload.md:26-27]().
*   **Pinned Memory**: The system uses `pin_memory_in_place` (via CUDA `cudaHostRegister` bindings) to ensure weights reside in non-pageable physical memory, which is essential for high-speed DMA transfers [docs/AutoCPUOffload.md:28-29]().

### Offload Pipeline Flow

The offload process transitions from an empirical profiling phase to a static optimal execution phase.

**Offload Execution Lifecycle**
```mermaid
sequenceDiagram
    participant GM as GraphModule
    participant OE as OffloadExecutor
    participant OP as OffloadProfiler
    participant OS as OffloadScheduler

    Note over OE: _analyze_graph() calculates user_counts
    OE->>OP: Warmup Phase: Measure Comp Time & H2D BW
    OP-->>OE: Empirical Data
    OE->>OE: _finalize_warmup()
    OE->>OS: Generate Static Strategy
    loop Execution
        OS->>OE: Trigger Asynchronous Prefetch (H2D Stream)
        OE->>GM: call_module (Compute Stream)
        Note over OE: Weight arrival synced via record_stream
        OE->>OE: Clear tensors based on user_counts
    end
```
Sources: [docs/AutoCPUOffload.md:31-34]()

---

## Child Pages

### [OffloadExecutor and OffloadWrapper](#4.1)
Detailed technical breakdown of how the `OffloadExecutor` analyzes the FX graph (submod_nodes), manages the asynchronous H2D CUDA stream, and handles the transition from warmup to execution. It covers the residency logic for weights in pinned/shared memory.

### [Offload Scheduling Strategies](#4.2)
Explains the three-tier scheduler hierarchy:
*   **BaseScheduler**: Simple look-ahead logic.
*   **CostEffectiveScheduler**: Prioritizes "transfer-heavy, compute-light" modules to eliminate bubbles.
*   **HeuristicScheduler**: Implements **JIT (Just-In-Time) Latest Loading**, using profiling data to calculate the latest possible moment to start a transfer to minimize peak memory usage.

---

# Page: OffloadExecutor and OffloadWrapper

# OffloadExecutor and OffloadWrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AutoCPUOffload.md](docs/AutoCPUOffload.md)
- [magi_compiler/cuda/cudart.py](magi_compiler/cuda/cudart.py)
- [magi_compiler/offload/offload_warpper.py](magi_compiler/offload/offload_warpper.py)

</details>



The **Auto CPU Offload** system in MagiCompiler is designed to enable the execution of ultra-large models on memory-constrained hardware by dynamically moving weights between CPU (Host) and GPU (Device). The `OffloadExecutor` and its associated components manage the asynchronous pipeline required to overlap data transfer with computation, minimizing "pipeline bubbles" and GPU starvation.

### Architectural Overview

The offloading system operates on a `torch.fx.GraphModule` that has been partitioned into submodules. It utilizes an independent CUDA Stream for Host-to-Device (H2D) transfers, allowing weights for future operations to be prefetched while the current operation executes on the default compute stream.

| Component | Role |
| :--- | :--- |
| `OffloadExecutor` | Orchestrates the FX graph execution, manages streams, and tracks tensor lifecycles. |
| `OffloadWrapper` | A conceptual wrapper (implemented within `OffloadExecutor`) that handles the transition between warmup and optimized execution. |
| `OffloadProfiler` | Measures execution time and H2D bandwidth during warmup phases. |
| `Scheduler` | Determines the timing of prefetches and which weights should remain resident on the GPU. |

Sources: [magi_compiler/offload/offload_warpper.py:31-56](), [docs/AutoCPUOffload.md:19-24]()

### Graph Analysis and Memory Lifecycle

Before execution, the `OffloadExecutor` performs a static analysis of the FX graph to prepare for efficient memory management.

#### Static Analysis (`_analyze_graph`)
The executor traverses the graph to identify:
1.  **Submodule Nodes**: All `call_module` operations which represent the units of offloading [magi_compiler/offload/offload_warpper.py:58-58]().
2.  **User Counts**: A reference count (`user_counts`) for every node to determine when a tensor is no longer needed and can be safely released from GPU memory [magi_compiler/offload/offload_warpper.py:62-69]().
3.  **Weight Mapping**: Identification of which `placeholder` nodes represent `torch.nn.Parameter` weights and which submodules consume them [magi_compiler/offload/offload_warpper.py:80-92]().

#### Use-and-Discard Release
Tensors are cleared from the environment immediately after their last use based on the calculated reference counts. To ensure memory is physically released only after the GPU has finished processing the tensor, the system uses `record_stream` [docs/AutoCPUOffload.md:31-34]().

Sources: [magi_compiler/offload/offload_warpper.py:57-96](), [docs/AutoCPUOffload.md:31-34]()

### Warmup vs. Execution Phases

The `OffloadExecutor` transitions through distinct phases to optimize scheduling based on real-world hardware performance.

1.  **Warmup Phase (`warmup=True`)**: The executor runs the graph while the `OffloadProfiler` records the duration of each submodule's computation and the actual H2D transfer speeds [magi_compiler/offload/offload_warpper.py:153-154]().
2.  **Finalization**: `_finalize_warmup()` is called to aggregate profile results. These results are fed into the `Scheduler` to generate a static, optimal prefetching strategy [magi_compiler/offload/offload_warpper.py:135-139]().
3.  **Execution Phase**: The executor uses the optimized schedule. It employs "JIT Latest Loading" to trigger prefetches at the last possible moment to minimize peak GPU memory usage [docs/AutoCPUOffload.md:42-49]().

#### Data Flow: Warmup to Strategy
The following diagram illustrates how profiling data flows from the initial execution into the scheduler strategy.

**Profile-Driven Strategy Flow**
```mermaid
graph TD
    subgraph "Warmup Phase"
        A["OffloadExecutor.__call__"] --> B["OffloadProfiler.start_compute_profile"]
        B --> C["Execute Submodule"]
        C --> D["OffloadProfiler.end_compute_profile"]
    end

    D --> E["_finalize_warmup()"]
    E --> F["OffloadProfiler.summarize()"]
    F --> G["Scheduler.schedule_kept_weights(profile_results)"]

    subgraph "Execution Phase"
        G --> H["Scheduler.prefetch()"]
        H --> I["H2D Stream Transfer"]
    end
```
Sources: [magi_compiler/offload/offload_warpper.py:135-178](), [docs/AutoCPUOffload.md:31-34]()

### H2D Stream and Memory Optimization

To maximize PCIe bandwidth and achieve zero-bubble execution, MagiCompiler utilizes low-level CUDA optimizations.

#### Pinned Memory (`cudaHostRegister`)
High-speed DMA transfers require non-pageable (pinned) memory. The utility `pin_memory_in_place` uses the CUDA Runtime API `cudaHostRegister` to pin existing CPU tensors without performing an extra copy [magi_compiler/cuda/cudart.py:43-62]().

#### Stream Management
The `OffloadExecutor` maintains two primary streams:
*   **Compute Stream**: The default stream where kernels are launched [magi_compiler/offload/offload_warpper.py:36-36]().
*   **H2D Stream**: A dedicated stream for asynchronous weight transfers [magi_compiler/offload/offload_warpper.py:37-37]().

During the `prefetch` call, the scheduler issues copy commands to the `h2d_stream`. The `compute_stream` is synchronized with the `h2d_stream` only when the specific submodule is ready to execute, ensuring maximum overlap [docs/AutoCPUOffload.md:19-24]().

#### Shared Memory
When `model_cpu_offload` is enabled, weights are mapped via `torch.from_file(shared=True)`. This allows multiple processes (e.g., in multi-GPU training) to share the same physical CPU memory for weights, reducing the total system memory footprint [docs/AutoCPUOffload.md:26-28]().

**Memory and Stream Interaction**
```mermaid
graph LR
    subgraph "Host (CPU) Pinned Memory"
        W["Weights (Pinned via cudaHostRegister)"]
    end

    subgraph "GPU Device"
        S1["h2d_stream (Asynchronous Copy)"]
        S2["compute_stream (Kernel Execution)"]
        MEM["GPU VRAM"]
    end

    W -- "PCIe Transfer" --> S1
    S1 --> MEM
    MEM --> S2
    S2 -- "Wait for Transfer" --> S1
```
Sources: [magi_compiler/cuda/cudart.py:43-62](), [magi_compiler/offload/offload_warpper.py:36-38](), [docs/AutoCPUOffload.md:25-28]()

### Key Implementation Details

#### Input Preparation (`_prepare_inputs`)
This function handles the initial state of tensors for each execution run:
*   **Input Tensors**: Moved to GPU immediately [magi_compiler/offload/offload_warpper.py:108-111]().
*   **Persistent Weights**: If the scheduler designates a weight as "kept" (resident), it is fetched from the `persistent_weights` cache [magi_compiler/offload/offload_warpper.py:114-119]().
*   **Submod 0 Handoff**: The very first submodule's weights are often handled specially to ensure they are ready before the main loop begins [magi_compiler/offload/offload_warpper.py:121-129]().

#### Runtime Context (`OffloadRuntimeContext`)
The `OffloadRuntimeContext` is a container passed to the scheduler during every step of the graph execution. It holds references to the current `env` (FX node mapping), streams, and profiling flags, allowing the scheduler to make side-effecting changes like triggering a prefetch [magi_compiler/offload/offload_warpper.py:146-153]().

Sources: [magi_compiler/offload/offload_warpper.py:97-133](), [magi_compiler/offload/offload_warpper.py:146-153]()

---

# Page: Offload Scheduling Strategies

# Offload Scheduling Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AutoCPUOffload.md](docs/AutoCPUOffload.md)
- [magi_compiler/offload/profiler.py](magi_compiler/offload/profiler.py)
- [magi_compiler/offload/scheduler.py](magi_compiler/offload/scheduler.py)

</details>



The Offload Scheduling system in MagiCompiler is designed to mitigate GPU memory bottlenecks when executing ultra-large models. By utilizing an independent CUDA stream for Host-to-Device (H2D) transfers, the system overlaps data movement with computation. The scheduling logic is organized into a three-tier hierarchy of schedulers, each addressing different performance characteristics and model architectures.

## Architectural Overview

The scheduling system operates within the `OffloadExecutor` and interacts with the `OffloadProfiler` to optimize the timing of weight prefetching. The core goal is to eliminate "GPU starvation" (pipeline bubbles) where the compute stream idles waiting for weights to arrive over the PCIe bus [docs/AutoCPUOffload.md:19-23]().

### Data Flow and Context
The `OffloadRuntimeContext` encapsulates the state required for scheduling decisions during the execution of a `torch.fx.GraphModule`.

| Field | Description |
| :--- | :--- |
| `env` | The tensor environment containing the current graph's nodes. |
| `h2d_stream` | Dedicated CUDA stream for asynchronous weight transfers. |
| `compute_stream` | The primary CUDA stream where submodule kernels are launched. |
| `buffers` | Pinned CPU memory buffers containing model weights. |
| `submod_0_handoff` | Container for weights needed by the first submodule in the next iteration. |

Sources: [magi_compiler/offload/scheduler.py:28-38]()

## Scheduler Hierarchy

MagiCompiler employs a factory pattern to instantiate the appropriate strategy based on the `OffloadPolicy` defined in `CompileConfig` [magi_compiler/offload/scheduler.py:44-63]().

### 1. BaseScheduler (`BASE`)
The `BaseScheduler` implements a simple look-ahead logic. It does not attempt to keep any weights resident on the GPU (`gpu_resident_weight_ratio` is effectively 0) [magi_compiler/offload/scheduler.py:122-127]().

*   **Logic**: It looks ahead 1–2 submodules in the execution order. If the target submodule contains weights, it triggers an asynchronous H2D copy [magi_compiler/offload/scheduler.py:157-173]().
*   **Limitation**: In high-throughput scenarios or models with short operator execution times, this fixed look-ahead often fails to cover the PCIe latency, leading to bubbles [docs/AutoCPUOffload.md:38-38]().

### 2. CostEffectiveScheduler (`COST_EFFECTIVE`)
This strategy prioritizes weights based on their "transfer-to-compute" ratio. It challenges the intuition that long-running operators should have their weights cached. Instead, it identifies modules with massive weight volumes but very fast execution times as the primary source of bubbles [docs/AutoCPUOffload.md:40-41]().

*   **Optimization**: It allocates the limited GPU residency quota to these "transfer-heavy, compute-light" modules to maximize the utility of available GPU memory [docs/AutoCPUOffload.md:41-41]().

### 3. HeuristicScheduler (`HEURISTIC`)
The most advanced strategy, utilizing empirical data from the `OffloadProfiler` to perform **JIT (Just-In-Time) Latest Loading** [docs/AutoCPUOffload.md:42-48]().

*   **JIT Loading**: It reverse-calculates the precise start time for transmission based on measured H2D bandwidth and submodule compute times. Weights arrive at the GPU at the "last possible second," minimizing peak memory usage [docs/AutoCPUOffload.md:48-48]().
*   **Residency Optimization**: It uses the `gpu_resident_weight_ratio` to designate specific weights to remain permanently on the GPU, further reducing PCIe pressure [docs/AutoCPUOffload.md:49-49]().

Sources: [magi_compiler/offload/scheduler.py:121-205](), [docs/AutoCPUOffload.md:35-50]()

## Profiling and Data Acquisition

The `OffloadProfiler` provides the empirical foundation for the `HeuristicScheduler`. It measures two critical metrics during the "warmup" phase of execution.

### Key Profiling Functions
*   **`get_h2d_bandwidth`**: Measures the actual GB/s throughput of the PCIe bus by performing timed copies of pinned memory buffers to the device [magi_compiler/offload/profiler.py:37-67]().
*   **`start_compute_profile` / `end_compute_profile`**: Uses `torch.cuda.Event` to record the execution duration of each submodule on the compute stream [magi_compiler/offload/profiler.py:25-35]().
*   **`summarize`**: Aggregates compute timings and bandwidth data, synchronizing across distributed ranks if necessary via `broadcast_object_list` [magi_compiler/offload/profiler.py:74-91]().

Sources: [magi_compiler/offload/profiler.py:20-91]()

## Implementation Diagrams

### Scheduler Class Structure
This diagram maps the internal class hierarchy and the factory registration mechanism.

```mermaid
classDiagram
    class SchedulerFactory {
        +_REGISTRY: Dict
        +register(name)
        +create(compile_config, common_args)
    }
    class OffloadScheduler {
        <<abstract>>
        +submod_nodes: List[Node]
        +kept_weights: Set[str]
        +schedule_kept_weights(profile_data)*
        +prefetch(current_node_name, ctx)*
        +is_kept(weight_name)
    }
    class BaseScheduler {
        +prefetch(current_node_name, ctx)
    }
    class CostEffectiveScheduler {
        +schedule_kept_weights(profile_data)
    }
    class HeuristicScheduler {
        +schedule_kept_weights(profile_data)
        +prefetch(current_node_name, ctx)
    }

    OffloadScheduler <|-- BaseScheduler
    OffloadScheduler <|-- CostEffectiveScheduler
    OffloadScheduler <|-- HeuristicScheduler
    SchedulerFactory ..> OffloadScheduler : creates
```
Sources: [magi_compiler/offload/scheduler.py:44-127]()

### Execution and Prefetch Pipeline
This diagram illustrates how the `OffloadExecutor` (via the wrapper) interacts with the `OffloadScheduler` and `OffloadProfiler` during a model forward pass.

```mermaid
sequenceDiagram
    participant Executor as OffloadExecutor (_run_with_offload)
    participant Sched as OffloadScheduler (prefetch)
    participant Prof as OffloadProfiler
    participant H2D as H2D_Stream (CUDA)
    participant Compute as Compute_Stream (CUDA)

    Note over Executor: Start Submodule N
    Executor->>Prof: start_compute_profile("submod_N")
    Executor->>Sched: prefetch("submod_N", ctx)
    
    activate Sched
    Sched->>H2D: copy_ (Weight N+1 / N+2)
    deactivate Sched

    Executor->>Compute: launch_kernel("submod_N")
    
    Note over Compute: Kernel Execution
    Note over H2D: Async Transfer (Overlap)

    Compute-->>Executor: kernel_complete
    Executor->>Prof: end_compute_profile("submod_N")
    
    Note over Executor: Release Weights (record_stream)
```
Sources: [magi_compiler/offload/offload_warpper.py:30-35](), [magi_compiler/offload/scheduler.py:98-106](), [magi_compiler/offload/profiler.py:25-35]()

## Low-Level Optimization
The efficiency of these strategies relies on two infrastructure components:
1.  **Pinned Memory**: Weights are registered using `pin_memory_in_place` (via `cudaHostRegister`) to enable non-pageable DMA transfers, maximizing PCIe bandwidth [docs/AutoCPUOffload.md:28-28]().
2.  **Shared Memory**: When `model_cpu_offload` is enabled, weights use `torch.from_file(shared=True)` to reduce memory fragmentation and overhead in multi-GPU/multi-process environments [docs/AutoCPUOffload.md:27-27]().

Sources: [docs/AutoCPUOffload.md:25-28]()

---

# Page: magi_depyf: Compilation Observability

# magi_depyf: Compilation Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WhyMagiDepyf.md](docs/WhyMagiDepyf.md)
- [magi_compiler/magi_depyf/__init__.py](magi_compiler/magi_depyf/__init__.py)

</details>



`magi_depyf` is the dedicated compilation observability and debugging framework for `MagiCompiler`. It provides a structured, deterministic way to inspect the complex lifecycle of a model as it moves through TorchDynamo tracing, FX graph transformations, and Inductor codegen.

While `magi_depyf` can be used as a standalone tool for plain `torch.compile` debugging, its primary role is as the internal telemetry engine for `magi_compile`. It captures events, decompiles Python bytecode into readable source, and persists graph snapshots to disk for post-mortem analysis.

### High-Level Architecture

The framework consists of three primary subsystems that hook into different stages of the compilation pipeline:

1.  **Timeline Event System**: Captures high-level lifecycle events (e.g., graph splitting, pass execution) and streams them to a structured log.
2.  **Bytecode Decompiler**: A robust engine that converts compiled Python bytecode back into human-readable source code, essential for understanding Dynamo-generated functions.
3.  **Inspection and Artifact Capture**: Manages the filesystem layout, session state, and the persistence of FX graphs and Inductor-generated code.

### Observability Flow

The following diagram illustrates how `magi_depyf` components interact with the `MagiCompiler` pipeline:

**Compilation Observability Pipeline**
```mermaid
graph TD
    subgraph "MagiCompiler Core"
        MC["@magi_compile"] --> TD["TorchDynamo Tracing"]
        TD --> MB["Magi Backend / Graph Splitting"]
        MB --> IC["Inductor Codegen"]
    end

    subgraph "magi_depyf Framework"
        CS["CaptureSession (inspect)"] -- "intercepts" --> TD
        TL["Timeline Subsystem"] -- "logs" --> MB
        DC["Decompiler"] -- "processes" --> CS
        WR["Artifact Writer"] -- "persists" --> FS[("Filesystem Output")]
    end

    TD -.-> CS
    MB -.-> TL
    IC -.-> WR
    DC -.-> WR
    TL -.-> WR
```
Sources: [magi_compiler/magi_depyf/__init__.py:15-18](), [docs/WhyMagiDepyf.md:12-21]()

---

### [Timeline Event System](#5.1)

The timeline subsystem is responsible for answering "what happened and when" during compilation. It uses a structured event model to track the progress of both the full graph and individual subgraphs.

*   **Lifecycle Hooks**: Uses the `observe_lifecycle` decorator to wrap compiler functions.
*   **Event Naming**: Follows a strict `[scope]_[status]_[stage]` pattern (e.g., `fullgraph_before_graph_split`, `subgraph_0_after_PostGradPassManager`).
*   **Structured Output**: Events are streamed to `timeline.jsonl`, while associated artifacts (like graph strings) are stored in a numbered `files/` directory.

For details on event schemas and lifecycle hooks, see [Timeline Event System](#5.1).

Sources: [docs/WhyMagiDepyf.md:104-132]()

---

### [Bytecode Decompiler](#5.2)

Because `torch.compile` often generates new Python functions at runtime, standard debugging tools cannot show the source code. The `magi_depyf` decompiler solves this by translating Python bytecode back into valid Python source.

*   **Orchestration**: The `Decompiler` class manages the `DecompileContext` and uses a `HandlerRegistry` to dispatch instructions.
*   **Instruction Handlers**: Specific logic for handling arithmetic, control flow (jumps/loops), and container operations.
*   **Source Emitter**: Formats the recovered logic into clean, indented Python code.

For details on the decompiler implementation and instruction mapping, see [Bytecode Decompiler](#5.2).

Sources: [magi_compiler/magi_depyf/__init__.py:17-17](), [magi_compiler/magi_depyf/decompile/__init__.py:1-22]()

---

### [Inspection and Artifact Capture](#5.3)

The `inspect` subsystem provides the user-facing API and the persistence logic for all captured data. It organizes the output into a hierarchical directory structure that mirrors the model's compilation state.

*   **CaptureSession**: A context-aware manager that intercepts bytecode events during Dynamo's execution.
*   **explain_compilation**: The primary manual entry point for developers to wrap `torch.compile` calls.
*   **Artifact Tree**: Produces the `compiled_functions/` directory, which includes `overview.md` summaries, `guards.txt` for cache invalidation debugging, and `piecewise_subgraphs/` snapshots.

For details on the filesystem layout and session management, see [Inspection and Artifact Capture](#5.3).

Sources: [docs/WhyMagiDepyf.md:134-160](), [magi_compiler/magi_depyf/inspect/__init__.py:1-20]()

---

### Recommended Debugging Workflow

When a compilation failure or performance regression occurs, `magi_depyf` artifacts should be inspected in the following order:

| Step | Artifact | Purpose |
| :--- | :--- | :--- |
| 1 | `timeline.jsonl` | Verify the sequence of events and identify where the pipeline stopped. |
| 2 | `files/NNNN_*/attributes.json` | Check for `failed` status and error metadata in specific stages. |
| 3 | `decompiled_code.py` | Inspect the source of the function Dynamo actually captured. |
| 4 | `overview.md` | Review the final structure of subgraphs and their cache status. |

**System Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        ES["TimelineEventSystem"]
        DI["DecompilerInterface"]
        CS["CaptureSession"]
    end

    subgraph "Filesystem Artifacts"
        TLJ["timeline.jsonl"]
        DCP["decompiled_code.py"]
        OMD["overview.md"]
    end

    ES -- "emits" --> TLJ
    DI -- "generates" --> DCP
    CS -- "coordinates" --> OMD
```
Sources: [docs/WhyMagiDepyf.md:161-176]()

---

# Page: Timeline Event System

# Timeline Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WhyMagiDepyf.md](docs/WhyMagiDepyf.md)
- [magi_compiler/magi_depyf/timeline/__init__.py](magi_compiler/magi_depyf/timeline/__init__.py)
- [magi_compiler/magi_depyf/timeline/core.py](magi_compiler/magi_depyf/timeline/core.py)
- [magi_compiler/magi_depyf/timeline/events.py](magi_compiler/magi_depyf/timeline/events.py)
- [magi_compiler/magi_depyf/timeline/formatters.py](magi_compiler/magi_depyf/timeline/formatters.py)
- [magi_compiler/magi_depyf/timeline/lifecycle.py](magi_compiler/magi_depyf/timeline/lifecycle.py)
- [magi_compiler/magi_depyf/timeline/naming.py](magi_compiler/magi_depyf/timeline/naming.py)
- [magi_compiler/magi_depyf/timeline/registry.py](magi_compiler/magi_depyf/timeline/registry.py)
- [magi_compiler/magi_depyf/timeline/resolvers.py](magi_compiler/magi_depyf/timeline/resolvers.py)

</details>



The Timeline Event System is the primary observability mechanism within `magi_depyf`. it provides a structured, streamable log of the compilation process, capturing high-level orchestration events, graph transformations, and low-level cache interactions. It is designed to help developers diagnose compilation failures, verify graph splitting logic, and understand cache reuse patterns.

## Architecture Overview

The system operates by intercepting key lifecycle stages in the `MagiCompiler` pipeline. It emits events to a `timeline.jsonl` file and stores associated artifacts (like FX graphs and generated code) in a structured directory layout.

### Data Flow and Components

The following diagram illustrates the flow from a compilation trigger to the persistent timeline artifacts:

**Timeline Event Generation Flow**
```mermaid
graph TD
    subgraph "Compilation Pipeline"
        A["@magi_compile"] --> B["Dynamo Capture"]
        B --> C["Magi Backend"]
        C --> D["Graph Splitting"]
        D --> E["Piecewise Compilation"]
    end

    subgraph "Timeline Subsystem"
        F["observe_lifecycle Decorator"]
        G["Event Emitters (events.py)"]
        H["Attribute Resolvers (resolvers.py)"]
        I["Core Emitter (core.py)"]
    end

    B -- "emit_after_dynamo_capture" --> G
    C -- "@observe_lifecycle" --> F
    D -- "resolve_attrs_for_graph_split" --> H
    F --> H
    H --> I
    G --> I

    subgraph "Storage Layer"
        I --> J["timeline.jsonl (Streaming)"]
        I --> K["files/ (Artifacts)"]
    end
```
Sources: [magi_compiler/magi_depyf/timeline/core.py:55-93](), [magi_compiler/magi_depyf/timeline/lifecycle.py:124-169](), [magi_compiler/magi_depyf/timeline/events.py:32-36]()

## Event Naming Convention

Events follow a strict naming convention to distinguish between the global compilation state and specific subgraph operations.

*   **Prefixes**: 
    *   `fullgraph_`: Events affecting the entire model (e.g., initial capture, splitting).
    *   `subgraph_N_`: Events affecting a specific partitioned piece (e.g., `subgraph_2_before_post_grad_pass`).
*   **Lifecycle Phases**:
    *   `before_<name>`: Triggered immediately before an operation.
    *   `after_<name>`: Triggered after successful completion.
    *   `failed_<name>`: Triggered if an exception occurs.
    *   `skip_<name>`: Triggered if the operation is bypassed (e.g., cache hit).

Sources: [magi_compiler/magi_depyf/timeline/naming.py:24-33](), [docs/WhyMagiDepyf.md:112-132]()

## Lifecycle Hooks and Decorators

The system uses the `observe_lifecycle` decorator to wrap internal functions without polluting the core logic with logging code.

### `observe_lifecycle`
This decorator automates the emission of `before`, `after`, and `failed` events. It relies on:
1.  **Lifecycle Name**: A string identifying the stage (e.g., `compiler_manager_compile`).
2.  **Attribute Resolvers**: Functions registered via `@register_attrs_resolver` that extract metadata from function arguments and return values.
3.  **Context Resolvers**: Functions that determine the current `subgraph_index` and `runtime_shape`.

### Pass Lifecycle
The `emit_pass_lifecycle` decorator is specialized for `MagiCompiler` graph passes. It automatically detects whether a pass belongs to the `full_graph` or `post_grad` stage and attaches the FX graph state before and after the pass execution.

**Pass Lifecycle Integration**
```mermaid
sequenceDiagram
    participant P as PassManager
    participant L as observe_lifecycle
    participant R as AttrsResolver
    participant C as CoreEmitter

    P->>L: Invoke Pass.__call__(graph)
    L->>C: emit_before_lifecycle_run
    Note over C: Writes graph to files/NNNN_before_...
    L->>P: Execute Actual Pass Logic
    P-->>L: Return Result
    L->>R: resolve_attrs(result)
    R-->>L: Metadata (e.g. num_nodes)
    L->>C: emit_after_lifecycle_run
```
Sources: [magi_compiler/magi_depyf/timeline/lifecycle.py:124-184](), [magi_compiler/magi_depyf/timeline/registry.py:23-34]()

## Directory Layout and Artifacts

Timeline data is stored under the cache directory in a timestamped run folder.

| File/Directory | Description |
| :--- | :--- |
| `timeline.jsonl` | A JSON-Lines file where each line is a single event record containing `index`, `name`, `relative_time`, and `attributes`. |
| `files/` | Contains subdirectories for events that have attached artifacts. |
| `files/NNNN_event_name/` | Individual event folder. `NNNN` is the event index. |
| `files/.../attributes.json` | The full metadata dictionary for that specific event. |
| `files/.../*.py` | FX GraphModules or Inductor generated code associated with the event. |

Sources: [magi_compiler/magi_depyf/timeline/core.py:96-112](), [docs/WhyMagiDepyf.md:134-159]()

## Attribute Resolvers

Resolvers are responsible for turning raw Python objects into JSON-serializable metadata. Key resolvers include:

*   **`resolve_attrs_for_graph_split`**: Captures the number of subgraphs generated after the `MagiBackend` partitions the graph. [magi_compiler/magi_depyf/timeline/resolvers.py:25-32]()
*   **`resolve_attrs_for_cache_load`**: Records whether a cache lookup was a `hit` or `miss`, the `cache_key`, and the `reason` for the outcome. [magi_compiler/magi_depyf/timeline/resolvers.py:35-85]()
*   **`resolve_attrs_for_compiler_compile`**: Attaches the `inductor_output.py` (the final generated Triton/C++ kernel) to the `after` event. [magi_compiler/magi_depyf/timeline/resolvers.py:107-170]()

## Implementation Details

### Core Emission
The `emit_event` function in `core.py` is the central bottleneck. It handles relative time calculation, directory creation, and atomic writes to the `.jsonl` file.

```python
# Simplified logic from core.py
def emit_event(name, message=None, files=None, attributes=None):
    # ... relative time calculation ...
    record = {
        "index": _event_index,
        "name": name,
        "relative_time": rel_str,
        "attributes": resolved_attributes,
        "timestamp": now,
    }
    # Append to timeline.jsonl
    # Call _write_event_files to save graph/code artifacts
```
Sources: [magi_compiler/magi_depyf/timeline/core.py:55-93]()

### Graph Formatting
The `fmt_gm` utility ensures that FX `GraphModule` objects are saved as valid, readable Python code by using `gm.print_readable` and adding necessary imports like `torch`.

Sources: [magi_compiler/magi_depyf/timeline/formatters.py:20-25]()

---

# Page: Bytecode Decompiler

# Bytecode Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/magi_depyf/decompile/__init__.py](magi_compiler/magi_depyf/decompile/__init__.py)
- [magi_compiler/magi_depyf/decompile/bytecode/__init__.py](magi_compiler/magi_depyf/decompile/bytecode/__init__.py)
- [magi_compiler/magi_depyf/decompile/bytecode/decompile_context.py](magi_compiler/magi_depyf/decompile/bytecode/decompile_context.py)
- [magi_compiler/magi_depyf/decompile/bytecode/handler_registry.py](magi_compiler/magi_depyf/decompile/bytecode/handler_registry.py)
- [magi_compiler/magi_depyf/decompile/bytecode/handlers/arithmetic.py](magi_compiler/magi_depyf/decompile/bytecode/handlers/arithmetic.py)
- [magi_compiler/magi_depyf/decompile/bytecode/handlers/calls.py](magi_compiler/magi_depyf/decompile/bytecode/handlers/calls.py)
- [magi_compiler/magi_depyf/decompile/bytecode/handlers/containers.py](magi_compiler/magi_depyf/decompile/bytecode/handlers/containers.py)
- [magi_compiler/magi_depyf/decompile/bytecode/handlers/control_flow.py](magi_compiler/magi_depyf/decompile/bytecode/handlers/control_flow.py)
- [magi_compiler/magi_depyf/decompile/bytecode/handlers/load_store.py](magi_compiler/magi_depyf/decompile/bytecode/handlers/load_store.py)
- [magi_compiler/magi_depyf/decompile/bytecode/handlers/stack_ops.py](magi_compiler/magi_depyf/decompile/bytecode/handlers/stack_ops.py)
- [magi_compiler/magi_depyf/decompile/bytecode/instruction.py](magi_compiler/magi_depyf/decompile/bytecode/instruction.py)
- [magi_compiler/magi_depyf/decompile/bytecode/source_emitter.py](magi_compiler/magi_depyf/decompile/bytecode/source_emitter.py)
- [magi_compiler/magi_depyf/decompile/decompiler.py](magi_compiler/magi_depyf/decompile/decompiler.py)
- [magi_compiler/magi_depyf/decompile/postprocess/__init__.py](magi_compiler/magi_depyf/decompile/postprocess/__init__.py)
- [magi_compiler/magi_depyf/decompile/postprocess/branch_dedup.py](magi_compiler/magi_depyf/decompile/postprocess/branch_dedup.py)
- [magi_compiler/magi_depyf/decompile/postprocess/for_temps.py](magi_compiler/magi_depyf/decompile/postprocess/for_temps.py)
- [magi_compiler/magi_depyf/decompile/postprocess/inline_temps.py](magi_compiler/magi_depyf/decompile/postprocess/inline_temps.py)
- [magi_compiler/magi_depyf/decompile/recompiler.py](magi_compiler/magi_depyf/decompile/recompiler.py)

</details>



The `magi_depyf` decompiler is a specialized subsystem designed to transform compiled Python bytecode back into human-readable source code. This is a critical component for MagiCompiler's observability, allowing developers to inspect the exact Python code generated by TorchDynamo and the Magi backend. Unlike generic decompilers, `magi_depyf` is optimized for the patterns produced by machine learning compilers, including heavy use of temporary variables and complex nested function structures.

## System Architecture

The decompiler follows a registry-based dispatch architecture. The `Decompiler` orchestrator traverses a sequence of `Instruction` objects, dispatching each to a specific handler based on its opcode. These handlers mutate a `SourceEmitter` which manages the virtual evaluation stack and the generated source text.

### Core Components and Data Flow

The following diagram illustrates the relationship between the primary classes and the flow of an instruction through the system.

**Decompiler Entity Relationship**
```mermaid
graph TD
    subgraph "Orchestration Space"
        A["Decompiler"] -- "manages" --> B["DecompileContext"]
        A -- "dispatches to" --> C["HandlerRegistry"]
    end

    subgraph "Execution Space"
        C -- "invokes" --> D["Opcode Handlers"]
        D -- "mutates" --> E["SourceEmitter"]
        D -- "queries" --> B
    end

    subgraph "Data Entities"
        B -- "contains" --> F["Instruction Tuple"]
        B -- "references" --> G["CodeType"]
        E -- "maintains" --> H["Evaluation Stack"]
        E -- "accumulates" --> I["Source Lines"]
    end

    A["Decompiler.decompile"] -- "1. Initialize" --> E
    A -- "2. Loop" --> F
    D["Instruction Handler"] -- "pop/push" --> H
    D -- "emit()" --> I
```
**Sources:** [magi_compiler/magi_depyf/decompile/decompiler.py:1-50](), [magi_compiler/magi_depyf/decompile/bytecode/decompile_context.py:30-46](), [magi_compiler/magi_depyf/decompile/bytecode/source_emitter.py:47-68]()

## Bytecode Representation

Before decompilation, raw bytecode is converted into a list of `Instruction` objects. This class is a mutable mirror of the standard library's `dis.Instruction`, enhanced with properties for easy querying of instruction categories (e.g., `is_jump`, `is_load`).

| Property | Description |
| :--- | :--- |
| `opcode` / `opname` | The numeric opcode and its string name (e.g., `100`, `LOAD_CONST`). |
| `argval` | The Python object resolved from the code's constants or names. |
| `argrepr` | Human-readable string representation of the argument. |
| `offset` | Bytecode offset, used as the key for jump targets. |

**Sources:** [magi_compiler/magi_depyf/decompile/bytecode/instruction.py:33-51](), [magi_compiler/magi_depyf/decompile/bytecode/instruction.py:66-96]()

## Source Emitter and Evaluation Stack

The `SourceEmitter` is the stateful core of the decompilation process. It simulates the Python Virtual Machine's (PVM) evaluation stack.

*   **Stack Management:** Handlers call `push()`, `pop()`, and `peek()` to simulate stack effects [magi_compiler/magi_depyf/decompile/bytecode/source_emitter.py:84-105]().
*   **Temp Generation:** To handle complex expressions where stack values are reused, the emitter provides `replace_tos_with_temp()`. This emits an assignment (e.g., `__temp_1 = ...`) and replaces the stack item with the variable name [magi_compiler/magi_depyf/decompile/bytecode/source_emitter.py:114-122]().
*   **Forking:** For control flow branches (like `if` or `for`), the emitter can `fork()`. This creates a child emitter with a copy of the current stack, allowing the decompiler to explore a branch and then retrieve the generated code and resulting stack state [magi_compiler/magi_depyf/decompile/bytecode/source_emitter.py:126-147]().

**Sources:** [magi_compiler/magi_depyf/decompile/bytecode/source_emitter.py:47-154]()

## Instruction Handlers

Handlers are registered in the `HandlerRegistry` using the `@_reg` decorator. Each handler has the signature `(emitter, inst, ctx)`.

### Arithmetic and Comparisons
Handlers for opcodes like `BINARY_ADD` or `COMPARE_OP` pop operands from the stack, format them into a Python expression string, and push the result back onto the stack [magi_compiler/magi_depyf/decompile/bytecode/handlers/arithmetic.py:60-65]().

### Function Calls
The `CALL` handler (supporting Python 3.11+) handles complex stack layouts, including `KW_NAMES` for keyword arguments and the `NULL` sentinel pushed by `LOAD_GLOBAL`. It reconstructs the call syntax `func(args, kwargs)` and immediately wraps the result in a temporary variable to ensure side-effect safety [magi_compiler/magi_depyf/decompile/bytecode/handlers/calls.py:40-79]().

### Control Flow (If/Else and Loops)
Control flow is the most complex part of decompilation. The `_jump_if` handler identifies the "merge point" where `if` and `else` branches rejoin by analyzing forward jump targets [magi_compiler/magi_depyf/decompile/bytecode/handlers/control_flow.py:115-185](). It uses `emitter.fork()` to decompile each branch independently.

**Control Flow Decompilation Logic**
```mermaid
sequenceDiagram
    participant D as Decompiler
    participant H as ControlFlow Handler
    participant E as SourceEmitter
    participant C as DecompileContext

    D->>H: Dispatch(POP_JUMP_IF_FALSE)
    H->>C: index_of(jump_target)
    H->>H: Identify Merge Point (end of if/else)
    H->>E: fork(current_stack)
    E-->>H: Child Emitter (If-Branch)
    H->>C: decompile_range(if_start, if_end, child)
    H->>E: fork(current_stack)
    E-->>H: Child Emitter (Else-Branch)
    H->>C: decompile_range(else_start, else_end, child)
    H->>E: emit("if ... else ...")
```
**Sources:** [magi_compiler/magi_depyf/decompile/bytecode/handlers/control_flow.py:115-160](), [magi_compiler/magi_depyf/decompile/bytecode/source_emitter.py:126-147]()

## Postprocessing Passes

Once the initial source is generated, it often contains redundant temporary variables or duplicated branch logic. The decompiler runs several postprocessing passes to improve readability:

1.  **Inline Temps:** Collapses `__temp_n = expr; func(__temp_n)` into `func(expr)` if the variable is used only once and has no side effects.
2.  **Branch Deduplication:** Identifies identical code blocks at the end of `if/else` branches and moves them after the control flow structure.
3.  **For-Loop Temp Cleanup:** Specifically cleans up the iterator and temporary variables generated by `FOR_ITER` bytecode.

**Sources:** [magi_compiler/magi_depyf/decompile/postprocess/inline_temps.py:1-20](), [magi_compiler/magi_depyf/decompile/postprocess/branch_dedup.py:1-20]()

## Usage and Entry Points

The primary entry point is `decompile(code_obj)`. For robustness during debugging, `safe_decompile` is provided, which wraps the process in a try-except block and returns a "Decompilation failed" string instead of crashing the compilation pipeline.

*   `Decompiler(code).decompile()`: The main orchestration method [magi_compiler/magi_depyf/decompile/decompiler.py:30-50]().
*   `DecompilationError`: Specialized exception containing the instruction where the failure occurred [magi_compiler/magi_depyf/decompile/decompiler.py:17-19]().

**Sources:** [magi_compiler/magi_depyf/decompile/__init__.py:17-19](), [magi_compiler/magi_depyf/decompile/decompiler.py:1-60]()

---

# Page: Inspection and Artifact Capture

# Inspection and Artifact Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/WhyMagiDepyf.md](docs/WhyMagiDepyf.md)
- [magi_compiler/magi_depyf/inspect/__init__.py](magi_compiler/magi_depyf/inspect/__init__.py)
- [magi_compiler/magi_depyf/inspect/dump_src.py](magi_compiler/magi_depyf/inspect/dump_src.py)
- [magi_compiler/magi_depyf/inspect/graph_capture.py](magi_compiler/magi_depyf/inspect/graph_capture.py)
- [magi_compiler/magi_depyf/inspect/introspect.py](magi_compiler/magi_depyf/inspect/introspect.py)
- [magi_compiler/magi_depyf/inspect/model.py](magi_compiler/magi_depyf/inspect/model.py)
- [magi_compiler/magi_depyf/inspect/result.py](magi_compiler/magi_depyf/inspect/result.py)
- [magi_compiler/magi_depyf/inspect/session.py](magi_compiler/magi_depyf/inspect/session.py)
- [magi_compiler/magi_depyf/inspect/writer.py](magi_compiler/magi_depyf/inspect/writer.py)

</details>



The `inspect` subsystem is the core of `magi_depyf`'s observability layer. It provides the mechanisms for intercepting `torch.compile` bytecode events, introspecting the resulting runtime artifacts (such as FX graphs and Inductor kernels), and persisting them into a structured, human-readable directory format. This system allows developers to verify graph splitting, cache reuse, and kernel generation details that are otherwise opaque during the compilation process [docs/WhyMagiDepyf.md:3-21]().

## System Architecture

The inspection subsystem operates by hooking into the `torch._dynamo` compilation pipeline to capture events as they occur. It then uses an `Introspector` to walk the resulting C++ and Python objects to build a comprehensive model of the compilation state [magi_compiler/magi_depyf/inspect/introspect.py:15-20]().

### Inspection Data Flow

The following diagram illustrates how compilation events are captured and transformed into persistent artifacts.

**Compilation Capture and Persistence Flow**
```mermaid
graph TD
    subgraph "Execution Space"
        UserCode["User Model/Function"]
        CaptureSession["CaptureSession (Bytecode Hook)"]
        GraphCapture["graph_capture (Inductor Hook)"]
    end

    subgraph "Introspection Space"
        Introspector["Introspector (Static Analysis)"]
        Model["Data Model (FunctionInfo/EntryInfo)"]
    end

    subgraph "Storage Space"
        Writer["FunctionWriter"]
        Artifacts["compiled_functions/ Artifact Tree"]
    end

    UserCode -->|"torch.compile"| CaptureSession
    CaptureSession -->|"CaptureResult"| Introspector
    GraphCapture -->|"GraphLowering"| Introspector
    Introspector -->|"Builds"| Model
    Model -->|"Serialized by"| Writer
    Writer -->|"Writes"| Artifacts
```
Sources: [magi_compiler/magi_depyf/inspect/session.py:34-44](), [magi_compiler/magi_depyf/inspect/introspect.py:32-41](), [magi_compiler/magi_depyf/inspect/writer.py:60-77]().

## Key Components

### 1. CaptureSession
The `CaptureSession` is a context manager that intercepts `torch.compile` bytecode events. It uses `torch._dynamo.convert_frame.register_bytecode_hook` to receive notifications whenever Dynamo transforms a Python frame [magi_compiler/magi_depyf/inspect/session.py:34-62]().

*   **Functionality**: It captures the original bytecode, the Dynamo-transformed bytecode, and the function's global namespace [magi_compiler/magi_depyf/inspect/result.py:26-42]().
*   **Frame Walking**: It identifies the specific `_compile` frame within Dynamo to extract the local frame being compiled, ensuring accurate metadata capture [magi_compiler/magi_depyf/inspect/session.py:78-92]().

### 2. explain_compilation
This is the primary user-facing entry point for manual debugging. It orchestrates both the `CaptureSession` and the `graph_capture` hooks, while also initializing the timeline event system [magi_compiler/magi_depyf/inspect/dump_src.py:42-58]().

*   **Timeline Integration**: Calls `start_timeline` and `end_timeline` to ensure structured logs are generated alongside file artifacts [magi_compiler/magi_depyf/inspect/dump_src.py:52-61]().
*   **Automatic Export**: Upon exiting the context, it automatically invokes the `Introspector` and `FunctionWriter` to dump all captured data to the specified `output_dir` [magi_compiler/magi_depyf/inspect/dump_src.py:63-73]().

### 3. Graph Capture
The `graph_capture` module monkey-patches `torch._inductor.graph.GraphLowering.compile_to_module` to intercept Inductor's lowering process [magi_compiler/magi_depyf/inspect/graph_capture.py:36-47]().

*   **Inductor Interception**: It captures the generated C++/Triton source code directly from the compiled module's file on disk [magi_compiler/magi_depyf/inspect/graph_capture.py:49-57]().
*   **Timeline Emission**: Emits an `after_inductor_schedule` event to the timeline for every captured lowering [magi_compiler/magi_depyf/inspect/graph_capture.py:65-68]().

## Model Introspection

The `Introspector` class provides static methods to extract structured information from live PyTorch objects [magi_compiler/magi_depyf/inspect/introspect.py:32-34]().

### Introspection Entity Mapping

This diagram bridges the gap between internal PyTorch/Magi entities and the `magi_depyf` data model.

**Entity Mapping: Code to Model**
```mermaid
graph LR
    subgraph "PyTorch/Magi Internal Entities"
        CacheEntry["torch._dynamo CacheEntry"]
        GuardMgr["RootGuardManager (C++)"]
        MSF["MagiSerializableFunction"]
        Piecewise["PiecewiseBackend"]
    end

    subgraph "magi_depyf Model Space"
        EntryInfo["EntryInfo"]
        GuardNode["GuardNode (Tree)"]
        CompiledFnInfo["CompiledFnInfo"]
        SubgraphInfo["SubgraphInfo"]
    end

    CacheEntry -->|"Mapped to"| EntryInfo
    GuardMgr -->|"Recursively built into"| GuardNode
    MSF -->|"Inspected for"| CompiledFnInfo
    Piecewise -->|"Details extracted to"| SubgraphInfo
```
Sources: [magi_compiler/magi_depyf/inspect/introspect.py:36-41](), [magi_compiler/magi_depyf/inspect/introspect.py:44-55](), [magi_compiler/magi_depyf/inspect/introspect.py:143-173]().

### Data Structures
The system uses several dataclasses to represent the compilation state:

| Class | Purpose | Key Attributes |
| :--- | :--- | :--- |
| `FunctionInfo` | Root container for a function's compilation state. | `name`, `original_code`, `entries` (list of `EntryInfo`) |
| `EntryInfo` | Represents one version in the Dynamo cache (e.g., for different shapes). | `index`, `guard`, `compiled_fns`, `resume_fns` |
| `CompiledFnInfo` | Details of the backend-generated function. | `backend`, `cudagraph_mode`, `subgraph_infos` |
| `GuardNode` | A node in the hierarchical guard tree. | `type_name`, `leaf_guards`, `children` |

Sources: [magi_compiler/magi_depyf/inspect/model.py:86-144](), [magi_compiler/magi_depyf/inspect/model.py:220-235]().

## Artifact Persistence

The `FunctionWriter` serializes the `FunctionInfo` tree into a standardized directory structure [magi_compiler/magi_depyf/inspect/writer.py:60-65]().

### Output Directory Structure
The writer produces the following hierarchy under the `compiled_functions/` directory [magi_compiler/magi_depyf/inspect/writer.py:17-35]():

```text
<fn_name>/
├── overview.md                # Summary of cache entries and backends
├── decompiled_code.py         # Original source (decompiled)
├── bytecode_info.txt          # Detailed bytecode instructions
└── entry_N/                   # One directory per cache entry
    ├── guards.txt             # Formatted guard tree
    ├── decompiled_code.py     # Dynamo-transformed source
    └── compiled_fns/          # Backend-specific outputs
        ├── __compiled_fn_X.py # FX Graph / Inductor code
        └── submod_Y/          # Magi piecewise subgraphs
            ├── graph_module.py
            └── inductor_output.py
```
Sources: [magi_compiler/magi_depyf/inspect/writer.py:17-35](), [magi_compiler/magi_depyf/inspect/writer.py:81-103]().

### Overview Generation
The `overview.md` file serves as a navigation hub, providing Markdown links to all captured artifacts and a summary of the guard logic for each cache entry [magi_compiler/magi_depyf/inspect/writer.py:134-151](). It uses a tree-like rendering for nested structures like `resume_fns` [magi_compiler/magi_depyf/inspect/writer.py:160-162]().

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/utils/__init__.py](magi_compiler/utils/__init__.py)
- [magi_compiler/utils/_utils.py](magi_compiler/utils/_utils.py)

</details>



The `MagiCompiler` ecosystem relies on a robust set of shared utilities and infrastructure components designed to support high-performance compilation, debugging, and memory management. These utilities are centralized under the `magi_compiler/utils/` directory and `magi_compiler/cuda/` package, providing standardized mechanisms for logging, hashing, profiling, and low-level CUDA interactions.

### Infrastructure Overview

The infrastructure layer serves as the foundation for the higher-level compilation pipeline, ensuring consistency across the `magi_depyf` observability framework and the core `magi_compiler` backend.

```mermaid
graph TD
    subgraph "Infrastructure Layer"
        ["magi_compiler/utils/"] --> ["magi_logger"]
        ["magi_compiler/utils/"] --> ["hash.py"]
        ["magi_compiler/utils/"] --> ["nvtx.py"]
        ["magi_compiler/utils/"] --> ["singleton_meta.py"]
        ["magi_compiler/utils/"] --> ["ordered_set.py"]
    end

    subgraph "Specialized Bindings"
        ["magi_compiler/cuda/"] --> ["cudart.py (pin_memory_in_place)"]
        ["magi_compiler/passes/"] --> ["joint_graph_visualizer.py"]
    end

    ["magi_logger"] --> ["Global Observability"]
    ["hash.py"] --> ["Compilation Cache Keys"]
    ["nvtx.py"] --> ["Performance Profiling"]
    ["cudart.py (pin_memory_in_place)"] --> ["Offload System (DMA)"]
```
**Sources:** [magi_compiler/utils/\_\_init\_\_.py:16-37](), [magi_compiler/utils/\_utils.py:21-37]()

---

### Utility Modules

MagiCompiler provides several core utility classes and functions to manage the internal state and performance of the compiler:

*   **Logging**: The `magi_logger` provides a unified logging interface used throughout the compilation process to report optimization passes, cache hits, and runtime errors [magi_compiler/utils/logger.py]().
*   **Hashing**: Functions like `compute_code_hash` and `compute_hash` are critical for the compilation cache, generating unique keys based on function bytecode and input metadata [magi_compiler/utils/hash.py]().
*   **Profiling**: `instrument_nvtx` and `add_nvtx_event` wrap NVIDIA Tools Extension (NVTX) APIs, allowing developers to visualize compilation stages and kernel execution in NVIDIA Nsight Systems [magi_compiler/utils/nvtx.py]().
*   **Data Structures**: `OrderedSet` ensures deterministic iteration orders during graph transformations, while `SingletonMeta` manages global state for managers like the `CudaGraphMgr` [magi_compiler/utils/ordered_set.py](), [magi_compiler/utils/singleton_meta.py]().

For details, see [Utility Modules](#6.1).

**Sources:** [magi_compiler/utils/\_\_init\_\_.py:16-37](), [magi_compiler/utils/\_utils.py:24-37]()

---

### FX Graph Visualization

To facilitate debugging of complex graph transformations—specifically joint-graph partitioning and activation recomputation—MagiCompiler includes a visualization utility.

*   **Joint Graph Visualizer**: This tool uses `graphviz` to generate visual representations of the FX graph.
*   **Functionality**: It highlights forward/backward node categories and identifies tensors saved for the backward pass.
*   **Activation**: Controlled via the `MAGI_ENABLE_FX_GRAPH_VIZ` environment variable.

For details, see [FX Graph Visualization](#6.2).

---

### CUDA Runtime Bindings

For performance-critical operations that exceed standard PyTorch capabilities, MagiCompiler implements direct bindings to the CUDA Runtime API.

*   **Pinning Memory**: The `magi_compiler/cuda/cudart.py` module provides `pin_memory_in_place`.
*   **Mechanism**: It utilizes `cudaHostRegister` to map existing page-aligned CPU memory into the CUDA address space.
*   **Use Case**: This is essential for the **Auto CPU Offload** system, enabling high-speed Direct Memory Access (DMA) transfers between host and device without requiring extra memory copies.

For details, see [CUDA Runtime Bindings](#6.3).

---

### Utility Inter-dependencies

The following diagram illustrates how utility entities are utilized by the core compiler components.

```mermaid
sequenceDiagram
    participant B as magi_backend.py
    participant H as hash.py (compute_code_hash)
    participant L as magi_logger
    participant C as compilation_counter

    B->>H: Request hash for Cache Key
    H-->>B: Return SHA256 Hash
    B->>C: Increment counter
    B->>L: Log "Compiling Subgraph..."
```

**Sources:** [magi_compiler/utils/\_\_init\_\_.py:16-23](), [magi_compiler/utils/\_utils.py:24-37]()

---

# Page: Utility Modules

# Utility Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/utils/_utils.py](magi_compiler/utils/_utils.py)
- [magi_compiler/utils/compile_counter.py](magi_compiler/utils/compile_counter.py)
- [magi_compiler/utils/compile_time_monitor.py](magi_compiler/utils/compile_time_monitor.py)
- [magi_compiler/utils/envs.py](magi_compiler/utils/envs.py)
- [magi_compiler/utils/hash.py](magi_compiler/utils/hash.py)
- [magi_compiler/utils/logger.py](magi_compiler/utils/logger.py)
- [magi_compiler/utils/nvtx.py](magi_compiler/utils/nvtx.py)
- [magi_compiler/utils/ordered_set.py](magi_compiler/utils/ordered_set.py)
- [magi_compiler/utils/singleton_meta.py](magi_compiler/utils/singleton_meta.py)

</details>



Utility modules in MagiCompiler provide foundational infrastructure for logging, state tracking, performance monitoring, and environment configuration. These helpers ensure consistency across the compilation pipeline, from the initial `@magi_compile` decoration to the final CUDA Graph capture.

## Logging System

The `magi_logger` is a specialized wrapper around the Python standard `logging` library, designed for distributed environments. It ensures that logs are clean and attributed to specific process ranks.

### MagiLogger Class
The `MagiLogger` class provides `info`, `debug`, `warning`, and `error` methods [magi_compiler/utils/logger.py:90-108](). It uses a custom `_RankFormatter` to inject the current process rank into every log message using the `%(rank)s` format string [magi_compiler/utils/logger.py:55-61]().

Key features include:
*   **Rank Filtering**: By default, logs only appear for Rank 0. Users can override this by passing `rank="all"` or a specific integer rank to the logging methods [magi_compiler/utils/logger.py:45-52]().
*   **Isolation**: The logger is named `"magi_compiler"` and does not propagate to the root logger, preventing interference with other libraries [magi_compiler/utils/logger.py:65-66]().
*   **Configuration**: The logging level is initialized at import time from the `MAGI_LOGGING_LEVEL` environment variable [magi_compiler/utils/logger.py:21,71]().

**Logging Flow**
Title: Logging Initialization and Dispatch
```mermaid
graph TD
    ENV["MAGI_LOGGING_LEVEL"] -->|Read at Import| BL["_build_logger()"]
    BL -->|Set Level| SL["_std_logger (logging.Logger)"]
    ML["magi_logger (MagiLogger)"] -->|Calls| SL
    SL -->|Format| RF["_RankFormatter"]
    RF -->|Inject| RANK["dist.get_rank()"]
    ML -->|Filter| SLD["_should_log(rank)"]
```
Sources: [magi_compiler/utils/logger.py:21-113](), [magi_compiler/utils/envs.py:56-56]()

---

## Cache Key Generation (Hashing)

MagiCompiler relies on stable hashing to manage its compilation cache. The `compute_hash` and `compute_code_hash` functions generate identifiers for tensors, functions, and source code.

### Hashing Strategies
*   **Object Hashing**: `compute_hash(obj)` handles lists, dictionaries, callables, and generic objects. For callables, it uses the function's qualified name and starting line number to ensure stability [magi_compiler/utils/hash.py:23-40]().
*   **Code Hashing**: `compute_code_hash(files)` reads the content of a set of files and generates a combined hash. This is used to detect if the source code of the model or its dependencies has changed [magi_compiler/utils/hash.py:55-64]().
*   **Dynamic Content**: `compute_code_hash_with_content` allows hashing directly from a dictionary of filenames and strings, specifically ignoring `<string>` identifiers common in dynamically generated code [magi_compiler/utils/hash.py:43-52]().

Sources: [magi_compiler/utils/hash.py:15-64]()

---

## State and Performance Monitoring

MagiCompiler tracks its internal state and execution timing through specialized singletons and counters.

### CompilationCounter
The `compilation_counter` is a global instance of `CompilationCounter` [magi_compiler/utils/compile_counter.py:74](). it tracks various metrics across the compilation lifecycle:
*   `num_models_seen`: Models decorated with `@magi_compile` [magi_compiler/utils/compile_counter.py:26]().
*   `num_graphs_seen`: Graphs processed by TorchDynamo [magi_compiler/utils/compile_counter.py:30]().
*   `num_backend_compilations`: Total subgraphs sent to the backend [magi_compiler/utils/compile_counter.py:36]().
*   `num_inductor_compiles`: Actual calls to the Inductor compiler [magi_compiler/utils/compile_counter.py:40]().

It includes an `accuracy_check()` method to validate the consistency of these counters (e.g., ensuring backend compilations match capturable graphs) [magi_compiler/utils/compile_counter.py:50-57]().

### CompileMonitor
`CompileMonitor` is a thread-safe singleton (via `SingletonMeta`) used to track the wall-clock time of `torch.compile` operations [magi_compiler/utils/compile_time_monitor.py:21-28](). It provides `start()`, `mark()`, and `end()` methods to log elapsed time at various stages of the pipeline [magi_compiler/utils/compile_time_monitor.py:34-55]().

Sources: [magi_compiler/utils/compile_counter.py:23-74](), [magi_compiler/utils/compile_time_monitor.py:21-55](), [magi_compiler/utils/singleton_meta.py:19-66]()

---

## NVTX Event Wrappers

To facilitate profiling with NVIDIA Nsight Systems, MagiCompiler provides NVTX (NVIDIA Tools Extension) wrappers that are compatible with `torch.compile`.

### Custom Operators
MagiCompiler registers two custom ops for NVTX:
1.  `magi_compile::nvtx_range_push`: Pushes a named range onto the NVTX stack [magi_compiler/utils/nvtx.py:29-33]().
2.  `magi_compile::nvtx_range_pop`: Pops the top range from the NVTX stack [magi_compiler/utils/nvtx.py:40-44]().

### add_nvtx_event Context Manager
The `add_nvtx_event` class handles range management. Crucially, it detects if `torch.compiler.is_compiling()` is true. During compilation, it uses a constant string `"torch compile region"` because `torch.compile` cannot capture dynamic attributes from `self` or modify external scope variables [magi_compiler/utils/nvtx.py:53-79]().

### instrument_nvtx Decorator
This decorator wraps functions to automatically record an NVTX range for the duration of the call, using `func.__name__` during compilation and `func.__qualname__` during standard execution [magi_compiler/utils/nvtx.py:81-105]().

**NVTX Integration Map**
Title: NVTX Range Management in Compiled vs Eager Mode
```mermaid
graph TD
    subgraph "Code Entity Space"
        DECO["@instrument_nvtx"]
        CTX["add_nvtx_event"]
        PUSH["nvtx_range_push"]
        POP["nvtx_range_pop"]
    end

    subgraph "Execution Logic"
        MODE{"is_compiling?"}
        EAGER["Eager Mode"]
        COMP["Compiled Mode"]
    end

    DECO --> CTX
    CTX --> MODE
    MODE -->|No| EAGER
    MODE -->|Yes| COMP
    
    EAGER -->|Uses| QN["func.__qualname__"]
    EAGER -->|Calls| TC["torch.cuda.nvtx"]
    
    COMP -->|Uses| CN["'torch compile region'"]
    COMP -->|Calls| PUSH
    COMP -->|Calls| POP
```
Sources: [magi_compiler/utils/nvtx.py:29-105]()

---

## Data Structures and Environment Helpers

### OrderedSet
The `OrderedSet` class implements a `MutableSet` using an `OrderedDict` to maintain insertion order while providing set-like O(1) lookups [magi_compiler/utils/ordered_set.py:24-28](). It supports standard set operations like `union` (`|`), `intersection` (`&`), and `difference` (`-`) [magi_compiler/utils/ordered_set.py:80-103](). It is also compatible with Pydantic v2 for serialization [magi_compiler/utils/ordered_set.py:115-133]().

### Environment Variable Helpers
MagiCompiler centralizes its environment variable parsing in `envs.py`:
*   `_env_to_bool`: Converts strings like "1", "true", "on", or "enabled" to boolean values [magi_compiler/utils/envs.py:20-26]().
*   `set_env_var`: A context manager for temporarily overriding environment variables [magi_compiler/utils/envs.py:29-41]().

**Common Environment Variables**
| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `MAGI_ENABLE_FX_GRAPH_VIZ` | `False` | Enables Inductor FX graph visualization [magi_compiler/utils/envs.py:44](). |
| `MAGI_FX_GRAPH_VIZ_NODE_DESC`| `"simple"` | Detail level for graph visualization nodes [magi_compiler/utils/envs.py:47](). |
| `MAGI_LOGGING_LEVEL` | `"WARNING"` | Global log level for `magi_logger` [magi_compiler/utils/envs.py:56](). |
| `MAGI_SHARED_BIN_PATH` | `"/dev/shm"` | Path for shared memory artifacts [magi_compiler/utils/envs.py:53](). |

Sources: [magi_compiler/utils/ordered_set.py:24-112](), [magi_compiler/utils/envs.py:20-57]()

---

# Page: FX Graph Visualization

# FX Graph Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/utils/envs.py](magi_compiler/utils/envs.py)
- [magi_compiler/utils/visualize/__init__.py](magi_compiler/utils/visualize/__init__.py)
- [magi_compiler/utils/visualize/joint_graph_visualizer.py](magi_compiler/utils/visualize/joint_graph_visualizer.py)

</details>



FX Graph Visualization is a diagnostic utility in MagiCompiler designed to provide high-fidelity insights into the structure of PyTorch FX graphs, particularly the **Joint Graph** produced during the AOT (Ahead-of-Time) Autograd process. By leveraging `graphviz`, this system categorizes nodes into functional groups (Forward, Backward, Saved Tensors, Tangents) and generates visual representations to help developers debug partitioning logic and tensor lifecycle management.

## System Overview

The visualization system is primarily controlled via environment variables and is integrated into the compilation pipeline to capture graphs before they are partitioned into separate forward and backward components.

### Key Components

| Component | Responsibility |
|:---|:---|
| `joint_graph_visualizer.py` | Core logic for node categorization, styling, and Graphviz DOT generation. |
| `NodeCategory` | Enum-like class defining categories such as `FWD`, `BWD`, `SAVE_TENSOR`, and `TANGENT`. |
| `MAGI_ENABLE_FX_GRAPH_VIZ` | Global environment variable toggle to enable visualization. |
| `joint_graph_vis` | The primary entry point function for visualizing joint graphs. |

Sources: [magi_compiler/utils/visualize/joint_graph_visualizer.py:27-35](), [magi_compiler/utils/envs.py:44-44]()

## Node Categorization and Styling

To make complex graphs readable, the visualizer assigns specific styles based on the functional role of a node within the autograd graph.

### Node Categories

The `categorize_joint_nodes` function assigns categories with the following priority: `SAVE_TENSOR` > `FWD` > `BWD`.

| Category | Visual Style | Description |
|:---|:---|:---|
| `INPUT` | Blue Box | Placeholders for model inputs and parameters. |
| `FWD` | Green Ellipse | Standard forward pass operations. |
| `BWD` | Orange Ellipse | Gradient computation nodes in the backward pass. |
| `SAVE_TENSOR` | Yellow Hexagon | Tensors produced in FWD and saved for BWD. |
| `TANGENT` | Cyan Box | Gradient inputs (incoming gradients) for the backward pass. |
| `BWD_OUTPUT` | Orange Box | Final gradient outputs of the joint graph. |

Sources: [magi_compiler/utils/visualize/joint_graph_visualizer.py:37-45](), [magi_compiler/utils/visualize/joint_graph_visualizer.py:58-95]()

### Implementation Logic
The categorization logic relies on comparing the `joint_graph` against the individual `fwd_graph` and `bwd_graph` provided by the AOTAutograd partitioner.

```mermaid
graph TD
    subgraph "categorize_joint_nodes Logic"
    A["Node in Joint Graph"] --> B{"Is placeholder?"}
    B -- "Yes" --> C{"Is tangent?"}
    C -- "Yes" --> D["NodeCategory.TANGENT"]
    C -- "No" --> E["NodeCategory.INPUT"]
    B -- "No" --> F{"In save_tensor_nodes?"}
    F -- "Yes" --> G["NodeCategory.SAVE_TENSOR"]
    F -- "No" --> H{"In fwd_graph?"}
    H -- "Yes" --> I["NodeCategory.FWD"]
    H -- "No" --> J{"In bwd_graph?"}
    J -- "Yes" --> K["NodeCategory.BWD"]
    end
```
Sources: [magi_compiler/utils/visualize/joint_graph_visualizer.py:75-95]()

## Data Flow and Visualization Pipeline

The visualization process extracts the graph structure, applies styles, and uses `graphviz` to render a PDF.

### Graph Extraction
The function `extract_joint_graph_structure` iterates through `graph.nodes` to build a list of nodes and edges. It handles various node target types (callables, built-in ops) and wraps long strings for better layout [magi_compiler/utils/visualize/joint_graph_visualizer.py:98-146]().

### Visual Layout
The `create_joint_graph_dot` function configures the Graphviz `Digraph` with a Bottom-to-Top (`BT`) rank direction. It organizes nodes into clusters to ensure that backward outputs appear at the top and forward inputs at the bottom [magi_compiler/utils/visualize/joint_graph_visualizer.py:149-174]().

### Integration with Code Entities

The following diagram maps the visualization logic to the specific code entities in `joint_graph_visualizer.py`.

```mermaid
graph LR
    subgraph "Visualizer Internal Flow"
    direction LR
    API["joint_graph_vis()"] --> CAT["categorize_joint_nodes()"]
    CAT --> EXT["extract_joint_graph_structure()"]
    EXT --> DOT["create_joint_graph_dot()"]
    
    subgraph "Data Entities"
    NC["NodeCategory"]
    NCS["NODE_CATEGORY_STYLES"]
    end
    
    CAT -.-> NC
    EXT -.-> NCS
    DOT -.-> GZ["graphviz.Digraph"]
    end
```
Sources: [magi_compiler/utils/visualize/joint_graph_visualizer.py:27-45](), [magi_compiler/utils/visualize/joint_graph_visualizer.py:149-160]()

## Usage and Configuration

Visualization is disabled by default to avoid performance overhead during compilation.

### Environment Variables

*   **`MAGI_ENABLE_FX_GRAPH_VIZ`**: Set to `1`, `True`, or `ON` to enable the visualizer. It is read by `magi_compiler.utils.envs` [magi_compiler/utils/envs.py:44]().
*   **`MAGI_FX_GRAPH_VIZ_NODE_DESC`**: Controls the level of detail in node labels. Options are `simple` (default) or `detailed` [magi_compiler/utils/envs.py:47]().

### Manual Trigger
While the system is integrated into the compiler backend, developers can manually invoke the visualizer using the following API:

```python
from magi_compiler.utils.visualize import joint_graph_vis

# Assuming joint_graph, fwd_graph, and bwd_graph are available from AOTAutograd
joint_graph_vis(
    joint_graph, 
    fwd_graph, 
    bwd_graph, 
    save_tensor_nodes=saved_nodes,
    path="debug_output/my_graph"
)
```
Sources: [magi_compiler/utils/visualize/__init__.py:15-18](), [magi_compiler/utils/visualize/joint_graph_visualizer.py:204-210]()

## Implementation Details

### Edge Traversal
The visualizer recursively traverses `node.args` and `node.kwargs` using the `traverse_args` helper to identify dependencies between `fx.Node` instances, ensuring all data flow edges are captured in the visualization [magi_compiler/utils/visualize/joint_graph_visualizer.py:131-144]().

### Output Artifacts
The visualizer generates a `.dot` file and renders it into a `.pdf` file at the specified path. If the directory does not exist, it is created automatically [magi_compiler/utils/visualize/joint_graph_visualizer.py:236-241]().

Sources:
- `magi_compiler/utils/envs.py`
- `magi_compiler/utils/visualize/joint_graph_visualizer.py`
- `magi_compiler/utils/visualize/__init__.py`

---

# Page: CUDA Runtime Bindings

# CUDA Runtime Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/cuda/__init__.py](magi_compiler/cuda/__init__.py)
- [magi_compiler/cuda/cudart.py](magi_compiler/cuda/cudart.py)

</details>



The `magi_compiler/cuda/` package provides low-level bindings to the NVIDIA CUDA Runtime (cudart) library. Its primary purpose is to enable high-performance memory operations that are not natively exposed through the standard PyTorch Python API, specifically the ability to pin existing CPU memory in-place. This capability is a critical dependency for the **CPU Offloading System**, as it allows for high-speed Direct Memory Access (DMA) transfers between host and device without requiring additional memory copies.

## Architecture and Initialization

The module utilizes `ctypes` to dynamically load the CUDA runtime shared library. It implements a search heuristic to locate the appropriate library version across different environment configurations.

### Library Discovery Logic
The `init_cudart` function [magi_compiler/cuda/cudart.py:24-40]() performs the following steps:
1.  **Caching**: Checks if the `_cudart` global handle is already initialized [magi_compiler/cuda/cudart.py:26-27]().
2.  **Candidate Search**: Iterates through a list of standard filenames including `libcudart.so`, versioned libraries (11.0, 12.0, 13), and paths derived from `torch.utils.cpp_extension._find_cuda_home()` [magi_compiler/cuda/cudart.py:28-31]().
3.  **Loading**: Uses `ctypes.CDLL` to load the first valid candidate found [magi_compiler/cuda/cudart.py:34-39]().

### Data Flow: Library Initialization
The following diagram illustrates the discovery and loading process of the CUDA runtime.

**CUDA Runtime Loading Sequence**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Search Logic"
        "Environment Discovery"
    end

    subgraph "Code Entity Space"
        Init["init_cudart()"]
        TorchHome["torch.utils.cpp_extension._find_cuda_home()"]
        Ctypes["ctypes.CDLL"]
        GlobalHandle["_cudart (Global)"]
    end

    Init -->|Check Cache| GlobalHandle
    Init -->|Locate CUDA| TorchHome
    TorchHome -->|Return Path| Init
    Init -->|Load Lib| Ctypes
    Ctypes -->|Success| GlobalHandle
```
**Sources:** [magi_compiler/cuda/cudart.py:21-40]()

---

## In-Place Memory Pinning

The core functionality provided by this package is `pin_memory_in_place`. Unlike standard PyTorch `tensor.pin_memory()`, which creates a **copy** of the tensor in a new page-locked memory area, `pin_memory_in_place` uses the CUDA driver's `cudaHostRegister` capability to page-lock the existing memory buffer in its current location.

### Implementation Details
The function interfaces with the `cudaHostRegister` C-API [magi_compiler/cuda/cudart.py:55]():

| Parameter | Source | Description |
| :--- | :--- | :--- |
| `ptr` | `tensor.data_ptr()` | The raw memory address of the CPU tensor [magi_compiler/cuda/cudart.py:53](). |
| `size` | `tensor.numel() * tensor.element_size()` | Total byte size of the tensor buffer [magi_compiler/cuda/cudart.py:54](). |
| `flags` | `0` | Default registration flags [magi_compiler/cuda/cudart.py:55](). |

### Error Handling
The implementation specifically handles common CUDA return codes to ensure robustness:
*   **0 (cudaSuccess)**: The memory was successfully pinned [magi_compiler/cuda/cudart.py:59]().
*   **712 (cudaErrorHostMemoryAlreadyRegistered)**: The memory range is already pinned. The function treats this as a success to allow idempotent calls [magi_compiler/cuda/cudart.py:59]().
*   **Other codes**: Raises a `RuntimeError` indicating the specific CUDA failure [magi_compiler/cuda/cudart.py:61-62]().

### Data Flow: Pinning Process
The diagram below shows how a standard CPU tensor is transformed into a page-locked (pinned) tensor suitable for high-speed DMA.

**In-Place Pinning Workflow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "CPU Tensor Buffer"
        "DMA-Ready Buffer"
    end

    subgraph "Code Entity Space"
        Tensor["torch.Tensor"]
        PinFunc["pin_memory_in_place()"]
        DataPtr["tensor.data_ptr()"]
        CudaReg["cudart.cudaHostRegister()"]
    end

    Tensor -->|Input| PinFunc
    PinFunc -->|Extract Address| DataPtr
    DataPtr -->|Raw Pointer| CudaReg
    CudaReg -->|Modify Page Tables| Tensor
    Tensor -->|Return| "DMA-Ready Buffer"
```
**Sources:** [magi_compiler/cuda/cudart.py:43-63]()

---

## Integration with Offload System

This module is a prerequisite for the `OffloadExecutor`. When models are too large for GPU VRAM, weights are stored in CPU memory. To maintain performance during the `H2D` (Host-to-Device) transfer phase:
1.  The `OffloadExecutor` identifies tensors that need to be transferred.
2.  `pin_memory_in_place` is called on these tensors to ensure they are page-locked.
3.  Asynchronous transfers can then be performed via CUDA streams, reaching maximum PCIe bandwidth without CPU intervention.

**Sources:** [magi_compiler/cuda/cudart.py:43-46]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py](magi_compiler/magi_depyf/example/magi_compile_transformer_example.py)
- [magi_compiler/magi_depyf/example/torch_compile_toy_example.py](magi_compiler/magi_depyf/example/torch_compile_toy_example.py)

</details>



The MagiCompiler test suite is designed to ensure the stability of the compilation orchestration, the correctness of graph transformations, and the reliability of specialized features like CUDA Graph management and CPU offloading. The suite is divided into several categories ranging from unit tests of the decompiler to end-to-end model training tests.

### Test Infrastructure Overview

MagiCompiler utilizes a structured testing approach that mirrors its architectural layers. Tests are primarily located in the `tests/` directory and are executed using standard Python testing frameworks. The suite covers the public API, internal feature flags, and integration with the `magi_depyf` observability toolset.

#### Test Categorization and Code Mapping

The following diagram illustrates how the test suite maps to the core components of the MagiCompiler codebase.

**Testing System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Test Suite (Natural Language Space)"
        API["API Tests"]
        FEAT["Feature Tests"]
        MODEL["Model Tests"]
        DEPYF["magi_depyf Tests"]
    end

    subgraph "Code Entities (Code Space)"
        API_CODE["tests/api_tests/"]
        FEAT_CODE["tests/feature_tests/"]
        MODEL_CODE["tests/model_tests/"]
        DEPYF_CODE["tests/magi_depyf/"]
        
        API_TARGET["magi_compiler/_api.py"]
        FEAT_TARGET["magi_compiler/cuda/cuda_graph_mgr.py"]
        DEPYF_TARGET["magi_compiler/magi_depyf/decompiler/"]
    end

    API --> API_CODE
    FEAT --> FEAT_CODE
    MODEL --> MODEL_CODE
    DEPYF --> DEPYF_CODE

    API_CODE -.->|"tests @magi_compile"| API_TARGET
    FEAT_CODE -.->|"tests CudaGraphMgr"| FEAT_TARGET
    DEPYF_CODE -.->|"tests Decompiler"| DEPYF_TARGET
```

### API and Feature Tests

These tests focus on the functional correctness of the user-facing interface and the underlying compilation logic.

*   **API Tests**: Validate the `@magi_compile` decorator [magi_compiler/_api.py:126-155](), handling of dynamic dimensions via `dynamic_arg_dims`, and the registration of custom operators using `@magi_register_custom_op` [magi_compiler/_api.py:175-199]().
*   **Feature Tests**: Exercise specific optimization paths, including:
    *   **CUDA Graph Modes**: Verification of `PIECEWISE` and `FULL` graph capture [magi_compiler/config.py:112-117]().
    *   **CPU Offloading**: Testing the `OffloadExecutor` and various scheduling strategies [magi_compiler/offload/scheduler.py:27-31]().
    *   **Cache Reuse**: Ensuring that `CompileConfig` settings correctly trigger cache hits for previously compiled subgraphs.

For details, see [API and Feature Tests](#7.1).

### magi_depyf and Model Tests

This segment of the test suite ensures that the observability tools provide accurate information and that real-world models execute correctly under MagiCompiler.

*   **magi_depyf Tests**: These include unit tests for the bytecode `Decompiler` [magi_compiler/magi_depyf/decompiler/decompiler.py:27-45]() and integration tests for the `CaptureSession` used during `explain_compilation` [magi_compiler/magi_depyf/inspect/api.py:28-44]().
*   **Model Tests**: End-to-end validation using standard architectures. These tests verify both inference and training (autograd) paths, checking for numerical parity against vanilla PyTorch. Examples include MLP and RMSNorm implementations.

For details, see [magi_depyf Tests and Model Tests](#7.2).

### Running Tests and Examples

Developers can refer to the `example/` directory within `magi_depyf` to see how compilation is verified in practice. For instance, `magi_compile_transformer_example.py` demonstrates a two-layer Transformer with custom boundary ops [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:35-37](), while `torch_compile_toy_example.py` shows how to use the `explain_compilation` context manager to debug graph captures [magi_compiler/magi_depyf/example/torch_compile_toy_example.py:45-47]().

**Execution Flow for Observability Tests**
```mermaid
sequenceDiagram
    participant U as User/Test
    participant E as explain_compilation
    participant D as Decompiler
    participant A as Artifact Writer

    U->>E: Start context [magi_compiler/magi_depyf/inspect/api.py:45]
    E->>D: Intercept Bytecode
    D->>D: Decompile to Source [magi_compiler/magi_depyf/decompiler/decompiler.py:133]
    E->>A: Dump Artifacts (timeline.jsonl)
    U->>U: Execute Model
    U->>E: Exit context
```

**Sources:**
- [magi_compiler/_api.py:126-199]()
- [magi_compiler/config.py:112-117]()
- [magi_compiler/magi_depyf/decompiler/decompiler.py:27-133]()
- [magi_compiler/magi_depyf/inspect/api.py:28-45]()
- [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:35-37]()
- [magi_compiler/magi_depyf/example/torch_compile_toy_example.py:45-47]()

---

# Page: API and Feature Tests

# API and Feature Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/_magi_register_custom_op.py](magi_compiler/_magi_register_custom_op.py)
- [magi_compiler/api.py](magi_compiler/api.py)
- [magi_compiler/magi_backend/compile_artifacts.py](magi_compiler/magi_backend/compile_artifacts.py)
- [magi_compiler/magi_backend/cuda_graph_mgr.py](magi_compiler/magi_backend/cuda_graph_mgr.py)
- [magi_compiler/offload/offload_warpper.py](magi_compiler/offload/offload_warpper.py)

</details>



This page details the testing infrastructure for MagiCompiler, specifically focusing on functional verification of the public API and advanced features. The test suite ensures that the orchestration logic, CUDA graph management, and CPU offloading systems behave correctly across diverse model architectures and execution environments.

## API Tests

The API tests verify the core decorators and registration mechanisms that form the primary user interface of MagiCompiler.

### @magi_compile Decorator
The `magi_compile` decorator is tested for its ability to handle various target types and configuration styles. Implementation logic in `magi_compiler/api.py` dispatches to specific handlers based on whether the object is a class, instance, or function [magi_compiler/api.py:145-150]().

*   **Class Decoration**: Tests verify that decorating an `nn.Module` subclass correctly replaces the `forward` logic and intercepts `__call__` [magi_compiler/api.py:49-56]().
*   **Dynamic Argument Dimensions**: Tests validate the inference of dynamic dimensions. By default, `torch.Tensor` arguments are inferred to have a dynamic dimension at index 0 if not explicitly provided [magi_compiler/api.py:109-110]().
*   **Nested Compilation**: Verifies behavior when `magi_compile` is applied to modules that contain already compiled sub-modules or when the decorator is called multiple times.

### Custom Operator Registration
The `@magi_register_custom_op` decorator is tested for its ability to bridge external kernels into the MagiCompiler FX graph. The test suite covers:

1.  **Meta Function Inference**: Verification of `_create_identity_meta_fn` which automatically maps input tensor metadata to outputs based on return type annotations [magi_compiler/_magi_register_custom_op.py:78-89]().
2.  **Boundary Marking**: Tests ensure that if `is_subgraph_boundary=True` is set, the operator is added to `splitting_ops` in the `CompileConfig`, forcing a graph break at that node [magi_compiler/_magi_register_custom_op.py:182-183]().
3.  **Compute Sensitivity**: Verification that `is_compute_sensitive=True` correctly registers the op in `custom_compute_sensitive_ops` for activation recomputation logic [magi_compiler/_magi_register_custom_op.py:180-181]().

**API Dispatch and Registration Flow**

```mermaid
graph TD
    A["User Code"] -- "@magi_compile" --> B["magi_compile() API"]
    B -- "inspect.isclass" --> C["_magi_compile_class"]
    B -- "isinstance(nn.Module)" --> D["_magi_compile_instance"]
    B -- "callable" --> E["_magi_compile_function"]
    
    F["User Code"] -- "@magi_register_custom_op" --> G["_magi_register_custom_op_impl"]
    G -- "is_subgraph_boundary" --> H["CompileConfig.splitting_ops"]
    G -- "is_compute_sensitive" --> I["CompileConfig.recompute_config"]
    G -- "torch.library.custom_op" --> J["PyTorch Dispatcher"]
```
Sources: [magi_compiler/api.py:36-150](), [magi_compiler/_magi_register_custom_op.py:168-183]()

## Feature Tests

Feature tests focus on complex runtime behaviors including memory management, hardware acceleration, and persistence.

### CUDA Graph Modes
Tests for `CudaGraphMode.PIECEWISE` and `CudaGraphMode.FULL` verify the stability of the `CudaGraphMgr`.
*   **Signature Matching**: Tests validate the two-tier signature system where `StaticSignature` handles shapes/dtypes and `DynamicSignature` handles specific runtime values and literals [magi_compiler/magi_backend/cuda_graph_mgr.py:115-124]().
*   **In-place Substitution**: Verification of the `InplaceSubstituteFakeClass` interface, ensuring that specific objects (like inference parameters) are updated in-place during graph replay rather than being replaced [magi_compiler/magi_backend/cuda_graph_mgr.py:25-32]().
*   **Tensor Expansion**: Tests the `ArgsUtils.replace_sliced_with_static` logic which copies input data into pre-allocated static buffers used during the CUDA graph capture [magi_compiler/magi_backend/cuda_graph_mgr.py:189-200]().

### CPU Offloading
Offload tests verify the `OffloadExecutor` and its interaction with the memory hierarchy.
*   **Graph Analysis**: Ensures `_analyze_graph` correctly identifies `call_module` nodes and calculates the memory footprint of associated weights [magi_compiler/offload/offload_warpper.py:57-80]().
*   **Stream Synchronization**: Tests the overlap between the `h2d_stream` (Host-to-Device) and the `compute_stream` to ensure weights are prefetched before execution [magi_compiler/offload/offload_warpper.py:36-38]().
*   **Warmup and Profiling**: Validates that the first call triggers a warmup phase, after which the `OffloadProfiler` results are used to determine which weights should remain resident on the GPU [magi_compiler/offload/offload_warpper.py:135-138]().

### Compile Artifacts and Cache Reuse
These tests ensure that compilation results can be serialized and reused to avoid redundant JIT overhead.
*   **Serialization**: Tests `MagiSerializableFunction.serialize_compile_artifacts`, which uses a patched `GraphPickler` to save the FX graph and `CompileConfig` [magi_compiler/magi_backend/compile_artifacts.py:81-101]().
*   **AOT Deserialization**: Verifies `deserialize_compile_artifacts` can reconstruct a functional `MagiBackend` from a byte stream, including the restoration of the `FakeTensorMode` and `ShapeEnv` [magi_compiler/magi_backend/compile_artifacts.py:111-138]().

**Feature Interaction: Offloading and Artifacts**

| Feature | Code Entity | Key Responsibility |
| :--- | :--- | :--- |
| **CUDA Graph** | `CudaGraphMgr` | Manages `StaticSignature` and `GraphEntry` for replay [magi_compiler/magi_backend/cuda_graph_mgr.py:127-145]() |
| **Offloading** | `OffloadExecutor` | Orchestrates `h2d_stream` and `compute_stream` [magi_compiler/offload/offload_warpper.py:31-40]() |
| **Artifacts** | `MagiSerializableFunction` | Handles `pickle` of `graph_module` and `compile_config` [magi_compiler/magi_backend/compile_artifacts.py:42-71]() |
| **Profiling** | `OffloadProfiler` | Captures timing data for the `SchedulerFactory` [magi_compiler/offload/offload_warpper.py:46-55]() |

**Data Flow: Artifact Serialization and Rebuild**

```mermaid
graph LR
    A["MagiBackend (Live)"] --> B["serialize_compile_artifacts"]
    B --> C["GraphPickler (Patched)"]
    C --> D["Binary Blob (Disk/Cache)"]
    D --> E["deserialize_compile_artifacts"]
    E --> F["rebuild_backend()"]
    F --> G["Inductor Codegen"]
    G --> H["MagiSerializableFunction (Callable)"]
```
Sources: [magi_compiler/magi_backend/compile_artifacts.py:81-160](), [magi_compiler/offload/offload_warpper.py:31-138]()

### Restart Analysis and Scalar Capture
Tests verify that the compiler can handle "restarts" (when TorchDynamo encounters an unsupported operation and must re-trace) and correctly capture scalar values that change between iterations without triggering a full re-compilation. This is primarily handled via the `DynamicSignature` literals check [magi_compiler/magi_backend/cuda_graph_mgr.py:121-124]().

---

# Page: magi_depyf Tests and Model Tests

# magi_depyf Tests and Model Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [magi_compiler/magi_depyf/decompile/decompiler.py](magi_compiler/magi_depyf/decompile/decompiler.py)
- [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py](magi_compiler/magi_depyf/example/magi_compile_transformer_example.py)
- [magi_compiler/magi_depyf/inspect/session.py](magi_compiler/magi_depyf/inspect/session.py)

</details>



This page provides a technical deep dive into the testing infrastructure for the `magi_depyf` observability suite and end-to-end model validation. The test suite ensures that the bytecode decompiler accurately reconstructs Python source from compiled artifacts and that the MagiCompiler successfully optimizes standard machine learning architectures (MLPs and Transformers) for inference and training.

## 1. magi_depyf Unit and Integration Tests

The `magi_depyf` testing framework focuses on two primary areas: the correctness of the bytecode decompiler and the reliability of the `CaptureSession` in intercepting `torch.compile` events.

### 1.1. Decompiler Unit Tests
The decompiler tests verify that the `Decompiler` class in `magi_compiler/magi_depyf/decompile/decompiler.py` [magi_compiler/magi_depyf/decompile/decompiler.py:91-102]() can handle complex Python bytecode patterns.

**Key Components Tested:**
*   **Signature Reconstruction:** The `SignatureBuilder` is tested for its ability to recreate function headers, including handling of `*args`, `**kwargs`, and keyword-only arguments from `CodeType` objects [magi_compiler/magi_depyf/decompile/decompiler.py:69-85]().
*   **Instruction Handlers:** Unit tests exercise the `HandlerRegistry` to ensure specific opcodes (e.g., `LOAD_GLOBAL`, `CALL`, `BINARY_OP`) produce the expected source code strings [magi_compiler/magi_depyf/decompile/decompiler.py:36-38]().
*   **Control Flow:** Tests verify that the decompiler correctly identifies jump targets and manages indentation for loops and conditional blocks [magi_compiler/magi_depyf/decompile/decompiler.py:115-132]().

### 1.2. Inspect Session Integration Tests
The `CaptureSession` tests validate the interception mechanism used for observability. This involves hooking into `torch._dynamo` without global state side effects.

**Data Flow in CaptureSession:**
The following diagram illustrates how `CaptureSession` intercepts bytecode generation during a `torch.compile` execution.

**CaptureSession Interception Flow**
```mermaid
graph TD
    subgraph "User Space"
        A["with CaptureSession()"] --> B["compiled_fn(input)"]
    end

    subgraph "Code Entity Space: magi_depyf.inspect"
        B --> C["CaptureSession.__enter__"]
        C --> D["cf.register_bytecode_hook(hook)"]
        D --> E["_make_hook"]
    end

    subgraph "TorchDynamo Internal"
        E --> F["_compile (convert_frame.py)"]
        F --> G["Execute Hook"]
    end

    subgraph "Result Generation"
        G --> H["CaptureResult"]
        H --> I["safe_decompile(new_code)"]
        I --> J["Append to session._results"]
    end
```
Sources: [magi_compiler/magi_depyf/inspect/session.py:34-44](), [magi_compiler/magi_depyf/inspect/session.py:54-62](), [magi_compiler/magi_depyf/inspect/session.py:100-118]()

**Implementation Details:**
*   **Stack Walking:** The `_find_compile_frame` function performs a frame walk (up to 64 frames) to locate the `_compile` frame in `convert_frame.py`, allowing the session to capture the original function's globals [magi_compiler/magi_depyf/inspect/session.py:78-92]().
*   **Non-Invasive Hooking:** The session uses the official `register_bytecode_hook` API, ensuring that it can be safely removed in `__exit__` [magi_compiler/magi_depyf/inspect/session.py:64-67]().

---

## 2. Model End-to-End Tests

Model tests serve as the final validation for the `MagiCompiler` backend. They verify that the piecewise compilation, CUDA graph management, and custom operator registration work in unison on real-world architectures.

### 2.1. Transformer and MLP Inference
The inference tests verify that `magi_compile` maintains numerical parity with eager mode while providing speedups.

**Transformer Example Architecture:**
The `magi_compile_transformer_example.py` file defines a two-layer Transformer used for end-to-end validation [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:88-98]().

| Component | Logic | Magi Feature Tested |
| :--- | :--- | :--- |
| **WrappedAttention** | Uses `wrapped_attention_boundary` | Subgraph boundary partitioning [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:35-37]() |
| **MLP** | Linear -> GELU -> Linear | Standard Inductor fusion [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:40-48]() |
| **TwoLayerTransformer** | Block1 -> Block2 | Piecewise backend orchestration [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:89-98]() |

**MagiCompiler Orchestration in Model Tests**
```mermaid
graph LR
    subgraph "Model Definition"
        M["TwoLayerTransformer"]
        D["@magi_compile"]
    end

    subgraph "Execution: model(x)"
        M --> P["PiecewiseBackend"]
        P --> S1["Subgraph 1: TransformerLayer 1"]
        P --> S2["Subgraph 2: TransformerLayer 2"]
    end

    subgraph "Custom Ops"
        S1 --> C["wrapped_attention_boundary"]
        C --> B["is_subgraph_boundary=True"]
    end

    subgraph "Cache & Debug"
        B --> CA["cache_root_dir"]
        CA --> L["timeline.jsonl"]
    end
```
Sources: [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:35-37](), [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:88-98](), [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:30-32]()

### 2.2. Training and RMSNorm Tests
Training tests verify the joint-graph partitioning logic and autograd compatibility.
*   **MLP Training:** Validates that the `FullGraphPassManager` correctly identifies tensors to be saved for the backward pass and that recomputation policies (if enabled) are applied correctly.
*   **RMSNorm End-to-End:** Specifically tests the compiler's ability to handle normalization layers which often involve complex reduction patterns. It ensures that the `PiecewiseBackend` does not break the reduction across subgraph boundaries unless explicitly requested.

### 2.3. Custom Operator Integration
Model tests heavily utilize `@magi_register_custom_op` to simulate external kernels. For instance, `wrapped_attention_boundary` is registered with `is_subgraph_boundary=True`, forcing the compiler to split the FX graph at that specific point [magi_compiler/magi_depyf/example/magi_compile_transformer_example.py:35-37](). This allows testing of the `PiecewiseBackend`'s ability to stitch subgraphs back together during execution.

Sources:
- `magi_compiler/magi_depyf/decompile/decompiler.py`
- `magi_compiler/magi_depyf/inspect/session.py`
- `magi_compiler/magi_depyf/example/magi_compile_transformer_example.py`

---

# Page: Developer Guide and CI

# Developer Guide and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codestyle/copyright.hook](.github/.codestyle/copyright.hook)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)

</details>



This page provides an overview of the contribution guidelines, code quality standards, and legal requirements for developing MagiCompiler. To maintain a high-performance and maintainable codebase, MagiCompiler employs a rigorous Continuous Integration (CI) pipeline that enforces consistent styling and licensing across Python and C++ components.

### Overview of Contribution Workflow

The development lifecycle in MagiCompiler is governed by a set of automated hooks and licensing rules. Before submitting a Pull Request, developers must ensure their code adheres to the defined formatting standards and includes the mandatory Apache 2.0 copyright headers.

MagiCompiler uses the `pre-commit` framework to orchestrate these checks. The pipeline includes:
1.  **Copyright Verification**: Ensuring every source file has the legal header.
2.  **Code Formatting**: Standardizing Python via `black` and `isort`.
3.  **Sanitization**: Removing unused imports, variables, and trailing whitespaces.
4.  **Structural Checks**: Preventing large files and merge conflicts from entering the repository.

### CI Pipeline and Code Entity Mapping

The following diagram illustrates how the CI configuration files relate to the specific tools and scripts used to validate the codebase.

**CI Infrastructure Mapping**
```mermaid
graph TD
    subgraph "Configuration Space"
        PC_CONFIG[".pre-commit-config.yaml"]
        GIT_IGNORE[".gitignore"]
    end

    subgraph "Tooling & Scripts"
        COPYRIGHT_SCRIPT["./.github/.codestyle/copyright.hook"]
        BLACK["psf/black"]
        ISORT["mirrors-isort"]
        AUTOFLAKE["PyCQA/autoflake"]
    end

    subgraph "Enforcement Targets"
        PY_FILES["*.py / *.pyi"]
        CPP_FILES["*.cpp / *.cu / *.hpp"]
        YAML_FILES["*.yaml"]
    end

    PC_CONFIG -->|"Executes local hook"| COPYRIGHT_SCRIPT
    PC_CONFIG -->|"Runs"| BLACK
    PC_CONFIG -->|"Runs"| ISORT
    PC_CONFIG -->|"Runs"| AUTOFLAKE

    COPYRIGHT_SCRIPT -->|"Validates headers"| PY_FILES
    COPYRIGHT_SCRIPT -->|"Validates headers"| CPP_FILES
    BLACK -->|"Formats"| PY_FILES
    ISORT -->|"Sorts imports"| PY_FILES
    AUTOFLAKE -->|"Cleans"| PY_FILES
    
    GIT_IGNORE -->|"Excludes"| BUILD_ART["build/ / dist/"]
    GIT_IGNORE -->|"Excludes"| PY_CACHE["__pycache__ / *.pyc"]
```
**Sources:**
- [.pre-commit-config.yaml:1-61]()
- [.github/.codestyle/copyright.hook:1-120]()
- [.gitignore:1-217]()

---

### Code Style and Pre-commit Hooks

MagiCompiler enforces strict indentation and formatting rules that differ by language. Python code follows a 4-space indentation standard and is automatically formatted to a line length of 127 characters using `black` [[.pre-commit-config.yaml:37-42]](). C++ and CUDA code (including `.cu` and `.cuh` files) utilize a 2-space indentation standard enforced by the `remove-tabs` hook [[.pre-commit-config.yaml:29-32]]().

The `copyright_checker` hook is a custom Python script located at `./.github/.codestyle/copyright.hook` [[.pre-commit-config.yaml:5-9]](). It automatically prepends the Apache 2.0 license header to supported file types if they are missing. It intelligently handles shebangs (`#!`) and encoding declarations in Python files to ensure the header is placed correctly [[.github/.codestyle/copyright.hook:71-92]]().

For details on setting up the environment and running hooks locally, see **[Code Style and Pre-commit Hooks](#8.1)**.

**Sources:**
- [.pre-commit-config.yaml:24-36]()
- [.github/.codestyle/copyright.hook:41-50]()

---

### License and Legal

MagiCompiler is licensed under the **Apache License, Version 2.0** [[LICENSE:1-2]](). All contributions to the repository are subject to the terms of this license, which includes a perpetual, worldwide, non-exclusive, and irrevocable copyright and patent grant from the contributors to the users [[LICENSE:66-87]]().

**Legal Requirements for Contributions:**
*   **Copyright Headers**: Every new source file must include the "Copyright (c) 2025 SandAI" notice [[.github/.codestyle/copyright.hook:12-24]]().
*   **Redistribution**: Any redistribution of the work or derivative works must include a copy of the license and retain all original copyright and patent notices [[LICENSE:89-104]]().
*   **Modifications**: Modified files must carry prominent notices stating that the files were changed [[LICENSE:97-98]]().

For a full breakdown of the license terms and the contribution lifecycle, see **[License and Legal](#8.2)**.

**Sources:**
- [LICENSE:1-131]()
- [.github/.codestyle/copyright.hook:12-24]()

---

### Code-to-Logic Association

The following diagram bridges the natural language requirements (Legal/Style) to the code entities that implement them.

**Legal and Style Implementation**
```mermaid
graph LR
    subgraph "Legal Requirement"
        APACHE["Apache 2.0"]
        COPYRIGHT_STMT["Copyright (c) 2025 SandAI"]
    end

    subgraph "Implementation Entity"
        LICENSE_FILE["LICENSE"]
        HOOK_SCRIPT["copyright.hook"]
        GEN_FUNC["_generate_copyright()"]
        CHECK_FUNC["_check_copyright()"]
    end

    subgraph "Language Rules"
        PY_STYLE["4-space / Black"]
        CPP_STYLE["2-space / No Tabs"]
    end

    APACHE --- LICENSE_FILE
    COPYRIGHT_STMT --- GEN_FUNC
    HOOK_SCRIPT --- GEN_FUNC
    HOOK_SCRIPT --- CHECK_FUNC
    
    PY_STYLE --- PC_YAML[".pre-commit-config.yaml"]
    CPP_STYLE --- PC_YAML
```
**Sources:**
- [LICENSE:1-5]()
- [.github/.codestyle/copyright.hook:26-39]()
- [.github/.codestyle/copyright.hook:57-69]()
- [.pre-commit-config.yaml:29-36]()

---

# Page: Code Style and Pre-commit Hooks

# Code Style and Pre-commit Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/.codestyle/copyright.hook](.github/.codestyle/copyright.hook)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



MagiCompiler enforces a rigorous code style and automated validation pipeline to ensure codebase consistency, legal compliance, and maintainability. This is primarily managed through a `pre-commit` configuration that orchestrates multiple linters, formatters, and custom scripts.

### Pre-commit Pipeline Overview

The pre-commit pipeline is triggered automatically before every commit to validate changes against the project's standards. It handles tasks ranging from legal header insertion to language-specific formatting (Python, C++, YAML).

#### Pipeline Execution Flow

The following diagram illustrates the sequence of hooks executed when a developer attempts to commit code.

**Pre-commit Hook Execution Sequence**
```mermaid
graph TD
    "Git_Commit_Trigger" --> "copyright_checker"
    "copyright_checker" --> "Basic_Linting"
    
    subgraph "Basic_Linting" ["General File Sanity"]
        "check-added-large-files"
        "check-merge-conflict"
        "end-of-file-fixer"
        "trailing-whitespace"
    end
    
    "Basic_Linting" --> "Indentation_Normalization"
    
    subgraph "Indentation_Normalization" ["Tab Removal & Indent Logic"]
        "Tabs_remover_CPP"["Tabs remover (C++): 2 spaces"]
        "Tabs_remover_Py"["Tabs remover (Python): 4 spaces"]
    end
    
    "Indentation_Normalization" --> "Python_Formatting"
    
    subgraph "Python_Formatting" ["Python Toolchain"]
        "autoflake" --> "isort"
        "isort" --> "black"
    end
    
    "Python_Formatting" --> "Config_Formatting"
    
    subgraph "Config_Formatting" ["YAML/Requirements"]
        "requirements-txt-fixer"
        "pretty-format-yaml"
    end
    
    "Config_Formatting" --> "Commit_Success"
```
**Sources:** [`.pre-commit-config.yaml:1-61`]()

---

### Copyright Enforcement

Every source file in the MagiCompiler repository must include the Apache License 2.0 header. This is enforced by a custom local hook.

#### `copyright_checker` Implementation
The `copyright_checker` identifies files by extension and prepends the required legal text if it is missing. It dynamically detects the current year and applies the correct comment syntax based on the file type.

| File Type | Extensions | Comment Mark |
| :--- | :--- | :--- |
| Scripting | `.py`, `.sh` | `#` |
| Native Code | `.h`, `.c`, `.hpp`, `.cc`, `.cpp`, `.cu`, `.cuh` | `//` |
| Other | `.proto`, `.go` | `//` |

**Key Logic in `copyright.hook`:**
- **`_get_comment_mark(path)`**: Uses regex to determine the appropriate comment prefix for the language [`.github/.codestyle/copyright.hook:41-50`]().
- **`_check_copyright(path)`**: Scans the first 4 lines of a file for the `Copyright (c) \d{4}` pattern to avoid redundant insertions [`.github/.codestyle/copyright.hook:57-69`]().
- **`generate_copyright(path, comment_mark)`**: Handles insertion logic, ensuring headers are placed after shebangs (`#!`) or encoding declarations (`# coding:`) if present [`.github/.codestyle/copyright.hook:71-96`]().

**Sources:** [`.github/.codestyle/copyright.hook:12-24`](), [`.github/.codestyle/copyright.hook:41-50`](), [`.github/.codestyle/copyright.hook:71-96`](), [`.pre-commit-config.yaml:5-9`]()

---

### Language-Specific Style Rules

MagiCompiler maintains distinct indentation and formatting rules for Python and C++ to align with industry standards for each ecosystem.

#### Python Code Style
Python files follow the "Black" style with specific overrides for line length and import organization.

- **Indentation**: 4 spaces [`.pre-commit-config.yaml:36`]().
- **Formatting**: `black` is used with a line length of 127 characters [`.pre-commit-config.yaml:41`]().
- **Import Sorting**: `isort` is configured to be compatible with Black (`--profile=black`) [`.pre-commit-config.yaml:47`]().
- **Cleanup**: `autoflake` removes unused imports and variables [`.pre-commit-config.yaml:53`]().

#### C++/CUDA Code Style
Native code uses a more compact indentation style.

- **Indentation**: 2 spaces [`.pre-commit-config.yaml:32`]().
- **Tab Removal**: All tabs are strictly replaced by 2 spaces for files ending in `.c`, `.cc`, `.cpp`, `.cu`, `.h`, `.hpp`, etc [`.pre-commit-config.yaml:31-32`]().

#### YAML and Configs
- **YAML Indentation**: 4 spaces, automatically fixed by `pretty-format-yaml` [`.pre-commit-config.yaml:59`]().
- **Requirements**: `requirements.txt` files are automatically sorted and deduplicated [`.pre-commit-config.yaml:22`]().

**Sources:** [`.pre-commit-config.yaml:29-61`]()

---

### Running Hooks Locally

Developers are encouraged to run the hooks manually before pushing code to the remote repository to ensure CI passes.

#### System Requirements
The hooks rely on several system-level dependencies and Python packages.
- **Pre-commit framework**: Must be installed via `pip install pre-commit`.
- **System Python**: The `copyright_checker` runs using the system `python3` [`.pre-commit-config.yaml:7-8`]().

#### Commands
To install the hooks into your local `.git/hooks` directory:
```bash
pre-commit install
```

To run all hooks against all files in the repository:
```bash
pre-commit run --all-files
```

To run a specific hook (e.g., the copyright checker) on a specific file:
```bash
pre-commit run copyright_checker --files path/to/file.py
```

**Sources:** [`.pre-commit-config.yaml:1-10`]()

---

### Technical Entity Mapping

The following diagram maps the logical style requirements to the specific tools and configuration entries defined in the codebase.

**Code Style Entity Mapping**
```mermaid
classDiagram
    class PreCommitConfig {
        <<File: .pre-commit-config.yaml>>
        exclude: .patch
        repos: List
    }
    
    class CopyrightHook {
        <<File: .github/.codestyle/copyright.hook>>
        _generate_copyright()
        _get_comment_mark()
        generate_copyright()
    }
    
    class PythonStyle {
        Tool: black --line-length=127
        Tool: isort --profile=black
        Tool: autoflake --remove-all-unused
        Indent: 4 spaces
    }
    
    class CPPStyle {
        Tool: remove-tabs
        Indent: 2 spaces
    }
    
    PreCommitConfig --|> CopyrightHook : "id: copyright_checker"
    PreCommitConfig --|> PythonStyle : "files: .py"
    PreCommitConfig --|> CPPStyle : "files: .cpp/.cu"
```
**Sources:** [`.pre-commit-config.yaml:1-61`](), [`.github/.codestyle/copyright.hook:1-121`]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



MagiCompiler is released under the **Apache License, Version 2.0**. This page outlines the legal framework governing the use, reproduction, and distribution of the software, as well as the obligations for contributors and the management of attribution via the `NOTICE` file.

## 1. Apache License 2.0 Overview

The Apache License 2.0 is a permissive free software license that provides a robust framework for both copyright and patent grants. It ensures that MagiCompiler can be used in both open-source and proprietary contexts, provided that the terms of the license are met.

### 1.1 Copyright Grant
Under Section 2, every contributor grants a perpetual, worldwide, non-exclusive, no-charge, royalty-free, and irrevocable copyright license to users [LICENSE:66-71](). This includes the right to:
* Reproduce the work.
* Prepare derivative works.
* Publicly display and perform the work.
* Sublicense and distribute the work in Source or Object form.

### 1.2 Patent Grant
Section 3 provides a reciprocal patent license [LICENSE:73-81](). Contributors grant users the right to make, use, and sell the work without infringing on their patents. 
* **Defensive Termination:** If a user institutes patent litigation against any entity alleging that the Work constitutes patent infringement, any patent licenses granted to that user under this license terminate immediately [LICENSE:81-87]().

### 1.3 Redistribution Requirements
To redistribute MagiCompiler or its derivatives, the following conditions must be met [LICENSE:89-92]():
1. **License Copy:** Recipients must be provided with a copy of the Apache 2.0 License [LICENSE:94-95]().
2. **Change Notices:** Modified files must carry prominent notices stating that the files were changed [LICENSE:97-98]().
3. **Attribution Retention:** All copyright, patent, and trademark notices from the Source form must be retained [LICENSE:100-104]().
4. **NOTICE File:** If a `NOTICE` file exists, its attribution notices must be preserved in the redistributed version [LICENSE:106-111]().

**Sources:**
* [LICENSE:1-128]()

---

## 2. Contribution Lifecycle

The license defines a clear pathway for how code and documentation move from an individual/entity into the MagiCompiler project.

### 2.1 Definition of Contribution
A "Contribution" is any work of authorship intentionally submitted to the Licensor for inclusion in the Work [LICENSE:48-53](). This includes communication via:
* Source code control systems (e.g., GitHub Pull Requests).
* Issue tracking systems.
* Electronic mailing lists managed by the project [LICENSE:53-58]().

### 2.2 Submission Terms
Unless explicitly stated otherwise, any contribution submitted for inclusion in the project is governed by the terms of the Apache 2.0 License [LICENSE:130-131](). This ensures that all incoming code is immediately covered by the same copyright and patent grants provided to the project's users.

### 2.3 Legal Entity Relationships
The license accounts for "Legal Entities," which include the acting entity and all others that control, are controlled by, or are under common control with it (defined by 50% ownership or management power) [LICENSE:15-21](). This ensures that corporate contributions cover the entire organization's patent portfolio regarding the specific contribution.

**Sources:**
* [LICENSE:15-64]()
* [LICENSE:130-131]()

---

## 3. Data Flow: The NOTICE File Pipeline

The `NOTICE` file serves as a cumulative ledger of attributions that are not part of the license text itself but are required for redistribution.

### 3.1 NOTICE File Logic
The following diagram illustrates how the `NOTICE` file is processed during redistribution and modification.

**Notice File Propagation Logic**
```mermaid
graph TD
    ["Start: Redistribute Work"] --> ["Check for 'NOTICE' file"]
    ["Check for 'NOTICE' file"] -- "Exists" --> ["Extract Attribution Notices"]
    ["Check for 'NOTICE' file"] -- "Does Not Exist" --> ["Proceed with LICENSE only"]
    
    ["Extract Attribution Notices"] --> ["Identify Pertinent Notices"]
    ["Identify Pertinent Notices"] --> ["Place in Derivative NOTICE"]
    ["Identify Pertinent Notices"] --> ["Place in Source/Documentation"]
    ["Identify Pertinent Notices"] --> ["Place in UI Display"]
    
    ["Place in Derivative NOTICE"] --> ["Add New Attributions (Optional)"]
    ["Add New Attributions (Optional)"] --> ["Final Redistributable Package"]
```

### 3.2 Attribution Requirements
Recipients of the Work must receive the `NOTICE` file content in at least one of three locations [LICENSE:107-115]():
1. Within a `NOTICE` text file in the derivative work.
2. Within the Source form or documentation.
3. Within a display generated by the derivative work (e.g., an "About" screen).

The contents of the `NOTICE` file are for informational purposes and do not modify the license itself [LICENSE:116-117]().

**Sources:**
* [LICENSE:106-121]()

---

## 4. Mapping Legal Concepts to Project Structure

The legal framework is mapped to specific files and entities within the MagiCompiler repository.

**Legal to Code Entity Mapping**
```mermaid
classDiagram
    class ProjectRoot {
        +LICENSE file
        +NOTICE file
    }
    class SourceCode {
        +Copyright Headers
        +Change Notices
    }
    class Contribution {
        +Pull Request
        +Issue Comment
    }
    class LegalEntities {
        +Licensor (SandAI-org)
        +Contributor (Developer)
        +You (User/Entity)
    }

    ProjectRoot --|> SourceCode : Governs
    LegalEntities --|> Contribution : Submits
    Contribution --|> SourceCode : Becomes
    ProjectRoot --* LegalEntities : Grants Rights
```

| Legal Term | Codebase Implementation / Location |
| :--- | :--- |
| **Source Form** | All `.py`, `.cpp`, `.h`, and `.yaml` files in the repository [LICENSE:26-28](). |
| **Object Form** | Compiled `.so` files, Docker images, or generated documentation [LICENSE:30-33](). |
| **Work** | The MagiCompiler software as a whole [LICENSE:35-38](). |
| **Derivative Work** | Any modification or "binding by name" to the MagiCompiler interfaces [LICENSE:40-46](). |

**Sources:**
* [LICENSE:7-64]()
* [LICENSE:123-128]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/AutoCPUOffload.md](docs/AutoCPUOffload.md)
- [docs/AutoCudaGraphDesign.md](docs/AutoCudaGraphDesign.md)
- [docs/WhyMagiDepyf.md](docs/WhyMagiDepyf.md)
- [magi_compiler/_magi_register_custom_op.py](magi_compiler/_magi_register_custom_op.py)
- [magi_compiler/config.py](magi_compiler/config.py)
- [magi_compiler/magi_backend/magi_backend.py](magi_compiler/magi_backend/magi_backend.py)
- [magi_compiler/magi_backend/piecewise_compiler.py](magi_compiler/magi_backend/piecewise_compiler.py)
- [magi_compiler/offload/scheduler.py](magi_compiler/offload/scheduler.py)
- [magi_compiler/passes/joint_graph/joint_graph_partition.py](magi_compiler/passes/joint_graph/joint_graph_partition.py)

</details>



This page provides technical definitions and code pointers for terms, abbreviations, and domain-specific concepts used within the MagiCompiler codebase. It serves as a reference for engineers to understand the implementation details of the "Compiler as Manager" philosophy.

## Core Compilation Terms

### Magi Mode (MAGI_COMPILE)
The primary compilation strategy of MagiCompiler. Unlike vanilla `torch.compile`, it employs a custom Inductor-based backend that supports piecewise compilation, persistent caching, and advanced graph transformation passes.
*   **Implementation**: Defined in the `CompileMode` enum [magi_compiler/config.py:30-41]().
*   **Orchestration**: Managed via `_run_orchestration` in the API layer [magi_compiler/api.py]().

### Piecewise Compilation
The process of splitting a large FX graph into multiple smaller subgraphs (pieces) at specific boundaries. Each piece is compiled independently, allowing for granular caching and memory management.
*   **Manager**: `CompilerManager` handles the lifecycle of these pieces [magi_compiler/magi_backend/magi_backend.py:78-86]().
*   **Logic**: The splitting logic resides in `PiecewiseBackend` [magi_compiler/magi_backend/piecewise_backend.py]().

### Subgraph Boundary
Specific operators or markers where the FX graph is partitioned. These are often defined by `@magi_register_custom_op(is_subgraph_boundary=True)`.
*   **Registration**: [magi_compiler/_magi_register_custom_op.py:182-183]().
*   **Configuration**: Tracked in `CompileConfig.splitting_ops` [magi_compiler/config.py:107-108]().

### Restart Analysis
A mechanism to skip redundant artifact loading when a compilation session is restarted or retried. It ensures that the system doesn't waste time loading cached subgraphs if the current execution context is known to be in a "warm-up" or "restart" state.
*   **Counter**: Tracked via `restart_analysis_count` in `CacheHandle` [magi_compiler/magi_backend/_cache_data_cls.py]().
*   **Logic**: Handled in `CompilerManager.load` [magi_compiler/magi_backend/magi_backend.py:162-171]().

---

## Data Flow: From Decoration to Execution

The following diagram illustrates how a user-defined function moves through the MagiCompiler system, transforming from Python bytecode to optimized CUDA kernels.

**MagiCompiler Compilation Pipeline**
```mermaid
graph TD
    UserCode["@magi_compile"] --> Dynamo["TorchDynamo (Bytecode Capture)"]
    Dynamo --> MagiBackend["MagiBackend (Piecewise Splitting)"]
    MagiBackend --> PassManager["FullGraphPassManager"]
    PassManager --> Partitioner["CustomJointGraphPartitionFn (Recompute)"]
    Partitioner --> PiecewiseComp["PiecewiseCompiler (Inductor)"]
    PiecewiseComp --> Cache["MagiCompileCache (.py)"]
    PiecewiseComp --> Artifacts["MagiSerializableFunction"]
    Artifacts --> Runtime["MagiCompiler Runtime"]

    subgraph "Passes & Transforms"
        PassManager
        Partitioner
    end

    subgraph "Persistence"
        Cache
        Artifacts
    end
```
**Sources**: [magi_compiler/api.py](), [magi_compiler/magi_backend/magi_backend.py:78-100](), [magi_compiler/magi_backend/piecewise_backend.py](), [magi_compiler/passes/joint_graph/joint_graph_partition.py:160-170]().

---

## CUDA Graph Management

### CudaGraphMgr
A singleton manager responsible for the lifecycle (capture, caching, and replay) of CUDA Graphs. It handles dynamic shapes by expanding static buffers and invalidating graphs when shapes exceed previous limits.
*   **Class**: `CudaGraphMgr` [docs/AutoCudaGraphDesign.md:14-22]().
*   **Key Method**: `run()` manages the transition between the "Slow Path" (capture) and "Fast Path" (replay) [docs/AutoCudaGraphDesign.md:26]().

### Static vs. Dynamic Signature
*   **StaticSignature**: Encodes fixed properties (dtype, static dimensions) used as the primary key for buffer caching [docs/AutoCudaGraphDesign.md:34-43]().
*   **DynamicSignature**: Tracks dynamic dimensions (e.g., sequence length) for secondary graph lookup [docs/AutoCudaGraphDesign.md:44-53]().

### StaticTensorEntry
A data structure that stores the actual `torch.Tensor` buffers used during CUDA Graph replay. It enables memory reuse by slicing these buffers based on current dynamic shapes.
*   **Structure**: [docs/AutoCudaGraphDesign.md:56-61]().

---

## CPU Offloading Concepts

### OffloadExecutor
The component that orchestrates the movement of weights between Host (CPU) and Device (GPU). It uses an independent CUDA stream (`h2d_stream`) to overlap transfers with computation.
*   **Implementation**: `OffloadWrapper` and `OffloadExecutor` in [magi_compiler/offload/offload_warpper.py]().
*   **Memory Optimization**: Uses `pin_memory_in_place` for high-speed DMA transfers [docs/AutoCPUOffload.md:25-28]().

### HeuristicScheduler
The most advanced offloading strategy. It uses profiling data to calculate the "Just-In-Time" (JIT) latest loading point for weights, minimizing peak GPU memory usage.
*   **Class**: `HeuristicScheduler` [magi_compiler/offload/scheduler.py]().
*   **Logic**: Prioritizes "transfer-heavy, compute-light" modules to prevent GPU starvation [docs/AutoCPUOffload.md:40-50]().

**Offload System Architecture**
```mermaid
graph LR
    Graph["FX Graph Analysis"] --> Scheduler["OffloadScheduler (BASE/COST_EFFECTIVE/HEURISTIC)"]
    Scheduler --> Profiler["OffloadProfiler (Compute vs H2D Time)"]
    Profiler --> Executor["OffloadExecutor"]
    Executor --> H2D["H2D Stream (Async Copy)"]
    Executor --> Compute["Compute Stream (Kernel Exec)"]
    H2D -.-> Sync["Stream Synchronization"]
    Sync -.-> Compute
```
**Sources**: [magi_compiler/offload/scheduler.py:66-106](), [magi_compiler/offload/offload_warpper.py](), [docs/AutoCPUOffload.md:19-35]().

---

## Observability (magi_depyf)

### Timeline Event System
A structured logging system that records every major step of the compilation process. Events are categorized by lifecycle (e.g., `before_graph_split`, `after_compiler_manager_load`).
*   **Log File**: `timeline.jsonl` [docs/WhyMagiDepyf.md:52]().
*   **Decorator**: `@observe_lifecycle` [magi_compiler/magi_backend/magi_backend.py:34]().

### Bytecode Decompiler
A tool within `magi_depyf` that converts compiled Python bytecode back into human-readable Python source code for debugging.
*   **Orchestrator**: `Decompiler` class [magi_compiler/magi_depyf/decompiler/decompiler.py]().

---

## Summary Table of Key Classes

| Class/Symbol | File Path | Role |
| :--- | :--- | :--- |
| `CompileConfig` | [magi_compiler/config.py:144]() | Central configuration singleton for all Magi settings. |
| `CompilerManager` | [magi_compiler/magi_backend/magi_backend.py:78]() | Orchestrates piecewise compilation and cache persistence. |
| `PiecewiseBackend` | [magi_compiler/magi_backend/piecewise_backend.py]() | Logic for splitting the FX graph into sub-modules. |
| `CudaGraphMgr` | [docs/AutoCudaGraphDesign.md:14]() | Manages CUDA Graph capture/replay and static memory pools. |
| `OffloadScheduler` | [magi_compiler/offload/scheduler.py:66]() | Abstract base for weight prefetching and residency logic. |
| `MagiSerializableFunction` | [magi_compiler/magi_backend/compile_artifacts.py]() | The disk-persisted representation of a compiled model. |
| `FullGraphPassManager` | [magi_compiler/passes/pass_manager.py]() | Runs transformations on the un-split FX graph. |

**Sources**: [magi_compiler/config.py](), [magi_compiler/magi_backend/magi_backend.py](), [magi_compiler/offload/scheduler.py](), [docs/AutoCudaGraphDesign.md]().