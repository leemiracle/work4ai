<!-- source: DeepWiki mcp.deepwiki.com · repo google-deepmind/mujoco_warp · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_warp/__init__.py](mujoco_warp/__init__.py)
- [mujoco_warp/_src/io_test.py](mujoco_warp/_src/io_test.py)
- [mujoco_warp/_src/types.py](mujoco_warp/_src/types.py)

</details>



This page provides an overview of the fundamental architecture of MuJoCo Warp (`mujoco_warp`), including its layered design, host-device separation, GPU acceleration model, and public API surface. The core architecture enables GPU-accelerated physics simulation by providing seamless conversion between MuJoCo's native data structures and NVIDIA Warp's GPU-optimized representations [mujoco_warp/_src/types.py:1-23]().

For detailed information about specific components, refer to the child pages:
- Data Types and Structures: [Data Types and Structures](#2.1)
- Host-Device I/O Bridge: [Host-Device I/O Bridge](#2.2)
- Multi-World Batching Architecture: [Multi-World Batching Architecture](#2.3)
- Warp Kernel Infrastructure: [Warp Kernel Infrastructure](#2.4)

## System Overview

MuJoCo Warp is a GPU-optimized version of the MuJoCo physics simulator. It uses NVIDIA Warp to provide a high-performance simulation environment that executes physics pipelines entirely on the GPU.

The architecture consists of three primary layers: the MuJoCo interface layer on the CPU, the core data management layer (`mujoco_warp._src.io`), and the GPU acceleration layer powered by Warp kernels [mujoco_warp/__init__.py:1-127]().

### Diagram: High-Level System Architecture

```mermaid
graph TB
    subgraph "MuJoCo Interface Layer (CPU)"
        MJ_MODEL["mujoco.MjModel"]
        MJ_DATA["mujoco.MjData"]
        USER_CODE["User Applications"]
    end
    
    subgraph "Core Data Management Layer (Bridge)"
        IO_MODULE["mujoco_warp._src.io"]
        TYPES_MODULE["mujoco_warp._src.types"]
        MODEL_TYPE["types.Model"]
        DATA_TYPE["types.Data"]
    end
    
    subgraph "GPU Acceleration Layer (Warp)"
        WARP_ARRAYS["wp.array"]
        WARP_KERNELS["Warp Kernels"]
    end
    
    subgraph "Bridge API"
        PUT_MODEL["put_model"]
        PUT_DATA["put_data"]
        GET_DATA["get_data_into"]
        MAKE_DATA["make_data"]
    end
    
    MJ_MODEL --> PUT_MODEL
    MJ_DATA --> PUT_DATA
    PUT_MODEL --> MODEL_TYPE
    PUT_DATA --> DATA_TYPE
    MAKE_DATA --> DATA_TYPE
    
    MODEL_TYPE --> WARP_ARRAYS
    DATA_TYPE --> WARP_ARRAYS
    WARP_ARRAYS --> WARP_KERNELS
    
    DATA_TYPE --> GET_DATA
    GET_DATA --> MJ_DATA
    
    IO_MODULE -.-> PUT_MODEL
    IO_MODULE -.-> PUT_DATA
    IO_MODULE -.-> GET_DATA
    IO_MODULE -.-> MAKE_DATA
    
    TYPES_MODULE -.-> MODEL_TYPE
    TYPES_MODULE -.-> DATA_TYPE
    
    USER_CODE --> MJ_MODEL
    USER_CODE --> MJ_DATA
```

Sources: [mujoco_warp/__init__.py:1-127](), [mujoco_warp/_src/types.py:1-23]()

## Host-Device Separation and Data Flow

The system implements a bidirectional data flow between MuJoCo's native host C-structures and Warp's device-allocated arrays. This enables users to load models and inspect results using standard MuJoCo tools on the CPU while executing heavy parallel physics computations on the GPU [mujoco_warp/__init__.py:58-64]().

The host-device bridge handles state transfers and memory allocation via functions exposed in `mujoco_warp._src.io`: `put_model`, `put_data`, `make_data`, `get_data_into`, and `reset_data` [mujoco_warp/__init__.py:58-64](). For details on sparse versus dense layouts, padding, capacity estimation (`nconmax`/`njmax`), and trajectory loading, see [Host-Device I/O Bridge](#2.2).

Sources: [mujoco_warp/__init__.py:58-64]()

## Core Data Structures and Public API Surface

The type system defined in `mujoco_warp._src.types` provides the fundamental dataclasses representing physics models, simulation states, contacts, constraints, and solver options. These structures are optimized for GPU memory layouts while maintaining semantic equivalence with MuJoCo [mujoco_warp/_src/types.py:105-172]().

### Diagram: Primary Core Data Structures

```mermaid
classDiagram
    class Model {
        +Option opt
        +Statistic stat
        +BlockDim block_dim
        +wp.array qpos0
        +wp.array body_mass
    }
    class Data {
        +wp.array qpos
        +wp.array qvel
        +wp.array ctrl
        +Contact contact
        +Constraint efc
    }
    class Option {
        +float timestep
        +int integrator
        +int solver
    }
    class Contact {
        +wp.array dist
        +wp.array pos
        +wp.array frame
    }
    class Constraint {
        +wp.array jac
        +wp.array diag
        +wp.array force
    }

    Model *-- Option
    Data *-- Contact
    Data *-- Constraint
```

Sources: [mujoco_warp/_src/types.py:105-172]()

For complete details on fields and relationships for `Model`, `Data`, `Contact`, `Constraint`, `Option`, `SolverContext`, and `RenderContext`, see [Data Types and Structures](#2.1).

## Multi-World Batching Architecture

To achieve high throughput, `mujoco_warp` introduces an `nworld` dimension across simulation data arrays. This allows a single Warp kernel launch to evaluate thousands of independent physical environments concurrently [mujoco_warp/_src/io_test.py:40-66]().

Key aspects of batching include batched state fields with leading `nworld` dimensions, per-world mesh and variant randomization, and batched execution patterns [mujoco_warp/_src/io_test.py:68-180](). For details, see [Multi-World Batching Architecture](#2.3).

Sources: [mujoco_warp/_src/io_test.py:40-180]()

## GPU Acceleration and Warp Kernel Infrastructure

All numeric pipelines are implemented using NVIDIA Warp kernels. The infrastructure manages kernel caching and specialization via `cache_kernel`, event tracing, CUDA graph capture for reduced launch overhead, and tile/block dimension configurations defined in `BlockDim` [mujoco_warp/_src/types.py:105-172]() and configured in `warp_util.py` and `set_const.py`.

For details on kernel specialization, tracing, conditional graphs, and launch configurations, see [Warp Kernel Infrastructure](#2.4).

Sources: [mujoco_warp/_src/types.py:105-172]()

---

