<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 5 Backend Delegation Architecture · fetched 2026-11-17 -->

# Backend Delegation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/compiler-delegate-and-partitioner.md](docs/source/compiler-delegate-and-partitioner.md)
- [exir/backend/backend_api.py](exir/backend/backend_api.py)
- [exir/backend/backend_details.py](exir/backend/backend_details.py)
- [exir/backend/test/BUCK](exir/backend/test/BUCK)
- [exir/backend/test/backend_with_compiler_demo.py](exir/backend/test/backend_with_compiler_demo.py)
- [exir/backend/test/test_delegate_scratch.py](exir/backend/test/test_delegate_scratch.py)
- [exir/backend/test/test_lowered_backend_module.py](exir/backend/test/test_lowered_backend_module.py)
- [exir/dialects/_ops.py](exir/dialects/_ops.py)
- [exir/lowered_backend_module.py](exir/lowered_backend_module.py)
- [exir/print_program.py](exir/print_program.py)
- [exir/serde/export_serialize.py](exir/serde/export_serialize.py)
- [exir/serde/schema.py](exir/serde/schema.py)
- [exir/serde/serialize.py](exir/serde/serialize.py)
- [exir/tests/test_serde.py](exir/tests/test_serde.py)
- [pytest-windows.ini](pytest-windows.ini)
- [runtime/core/device_allocator.cpp](runtime/core/device_allocator.cpp)
- [runtime/core/device_allocator.h](runtime/core/device_allocator.h)
- [runtime/core/test/device_allocator_test.cpp](runtime/core/test/device_allocator_test.cpp)

</details>



## Purpose and Scope

This document describes the backend delegation architecture in ExecuTorch, which enables offloading subgraphs to specialized hardware accelerators and optimized implementations. Backend delegation transforms an Edge dialect program into a format that contains both native ExecuTorch operations and delegated subgraphs that execute on specific backends (Vulkan GPU, Qualcomm HTP/DSP, ARM TOSA/Ethos-U, Cadence DSP, XNNPACK, etc.).

This page covers the core delegation mechanisms common to all backends: partitioning, operator support checking, delegation tagging, `CompileSpec`, and the backend lowering interface (`BackendDetails`). For backend-specific implementation details, refer to the respective child pages:
- [Partitioning and Operator Support](#5.1) — Explains `CapabilityBasedPartitioner` and subgraph extraction.
- [Vulkan GPU Backend](#5.2) — Documenting `VulkanBackend` and the GLSL shader pipeline.
- [Qualcomm QNN Backend](#5.3) — Documenting `QnnBackend` and HTP/DSP execution.
- [ARM TOSA and Ethos-U Backend](#5.4) — Documenting `TOSABackend` and Ethos-U integration.
- [Cadence DSP Backend](#5.5) — Documenting Cadence AOT compilation and HiFi optimizations.
- [XNNPACK CPU Backend](#5.6) — Documenting XNNPACK delegate, compiler, and executor runtime.
- [CUDA / AOTI and Apple Metal Backends](#5.7) — Documenting AOTInductor backends and Apple Metal shims.
- [Native Runtime Backend and CPU/Engine Abstraction](#5.8) — Documenting native runtime package format and engines.
- [Other Backends](#5.9) — Documenting CoreML, MLX, OpenVINO, WebGPU, and micro-accelerator delegates.

Sources: [exir/backend/backend_api.py:43-65](), [exir/backend/backend_details.py:99-106]()

---

## Backend Delegation Pipeline

The backend delegation process transforms an Edge dialect program into an `ExecutorchProgram` containing delegated subgraphs. This happens between the `to_edge()` and `to_executorch()` stages of the compilation pipeline.

Title: "Backend Delegation Data Flow"
```mermaid
graph LR
    subgraph "Input"
        Edge["ExportedProgram"]
    end
    
    subgraph "Backend Delegation (Code Space)"
        API["to_backend"]
        Partitioner["Partitioner.partition"]
        Preprocess["BackendDetails.preprocess"]
    end
    
    subgraph "Output Entities"
        LBM["LoweredBackendModule"]
        Blob["processed_bytes"]
        CS["CompileSpec"]
    end
    
    Edge --> API
    API --> Partitioner
    Partitioner --> Preprocess
    Preprocess --> LBM
    LBM --> Blob
    LBM --> CS
```
Sources: [exir/backend/backend_api.py:43-139](), [exir/lowered_backend_module.py:56-95]()

**Pipeline stages:**

1. **Partitioning**: The `Partitioner` analyzes the graph and tags nodes that can be delegated to a backend using `delegation_tag` metadata [exir/backend/backend_api.py:174-175]().
2. **Lowering**: The `BackendDetails.preprocess()` method transforms tagged subgraphs into backend-specific representations, returning a `PreprocessResult` [exir/backend/backend_details.py:137-140]().
3. **Serialization**: Lowered subgraphs are serialized into binary blobs (`processed_bytes`) and wrapped in a `LoweredBackendModule` [exir/lowered_backend_module.py:77-95]().
4. **Execution**: The runtime dispatches delegated subgraphs using the `executorch_call_delegate` higher-order operator [exir/backend/backend_api.py:26-26]().

Sources: [exir/backend/backend_api.py:26-175](), [exir/backend/backend_details.py:137-140](), [exir/lowered_backend_module.py:77-95]()

---

## Core Components

### Partitioner and Backend Interface

All backends implement a `Partitioner` subclass to identify delegatable operations and a `BackendDetails` subclass to handle the compilation (preprocessing) of those operations.

Title: "Backend Delegation Entity Mapping"
```mermaid
graph TB
    subgraph "Search & Tagging (Partitioner)"
        P_Base["Partitioner"]
        P_Result["PartitionResult"]
        P_Impl["CapabilityBasedPartitioner"]
    end
    
    subgraph "Lowering & Compilation (Backend)"
        B_Details["BackendDetails"]
        B_Pre["preprocess"]
        B_Res["PreprocessResult"]
        B_Spec["CompileSpec"]
    end
    
    subgraph "Runtime Representation"
        LBM["LoweredBackendModule"]
        Call["executorch_call_delegate"]
    end
    
    P_Base --> P_Impl
    P_Impl -- returns --> P_Result
    
    B_Details -- implements --> B_Pre
    B_Pre -- takes --> B_Spec
    B_Pre -- returns --> B_Res
    
    B_Res -- initializes --> LBM
    LBM -- invoked_by --> Call
```
Sources: [exir/backend/backend_api.py:43-139](), [exir/backend/backend_details.py:99-158](), [exir/lowered_backend_module.py:56-95]()

**Key classes:**

| Class | Purpose | File |
| :--- | :--- | :--- |
| `Partitioner` | Base interface for identifying delegatable subgraphs. | [exir/backend/partitioner.py:34-47]() |
| `BackendDetails` | Base class for backend-specific preprocessing logic. | [exir/backend/backend_details.py:99-105]() |
| `LoweredBackendModule` | A `torch.nn.Module` subclass that wraps a lowered backend artifact. | [exir/lowered_backend_module.py:56-76]() |
| `CompileSpec` | Static metadata to configure the backend compilation process. | [exir/backend/compile_spec_schema.py:17]() |
| `PreprocessResult` | Wraps `processed_bytes`, scratch specs, and debug handle maps. | [exir/backend/backend_details.py:55-87]() |

Sources: [exir/backend/partitioner.py:34-47](), [exir/backend/backend_details.py:55-105](), [exir/lowered_backend_module.py:56-76](), [exir/backend/compile_spec_schema.py:17]()

---

### Operator Support Checking and Partitioning

Each backend determines if a node is delegatable by checking data types, tensor shapes, and operator-specific constraints via its partitioner.

*   **Partitioning API**: The `to_backend(edge_program, partitioner)` call invokes the partitioner, generating a `PartitionResult` [exir/backend/backend_api.py:60-63]().
*   **Delegation Tagging**: Nodes are grouped by assigning a `delegation_tag` in their metadata dictionary [exir/backend/backend_api.py:174-180]().
*   **Subgraph Extraction**: Connected tagged nodes are extracted into isolated subgraphs for lowering.

Sources: [exir/backend/backend_api.py:60-180]()

---

### Backend Preprocessing and Lowering

The `BackendDetails.preprocess` method serves as the entry point for backend-specific compilation.

1.  **Input**: An `ExportedProgram` in Edge dialect and a list of `CompileSpec` objects [exir/backend/backend_details.py:137-140]().
2.  **Compilation**: The backend executes internal translation, optimization, and target binary generation.
3.  **Output**: A `PreprocessResult` containing `processed_bytes`, `debug_handle_map`, and optional `scratch_specs` [exir/backend/backend_details.py:55-87]().

Sources: [exir/backend/backend_details.py:55-87](), [exir/backend/backend_details.py:137-140]()

---

## Major Backend Categories

ExecuTorch supports a wide array of hardware backends. Detailed architecture and runtime flows are documented in the respective child pages:

- **CPU and General Backends**: XNNPACK (`backends/xnnpack`), Native Runtime (`backends/native`), OpenVINO, WebGPU.
- **GPU Backends**: Vulkan (`backends/vulkan`), Apple Metal (`backends/apple/mps`), CUDA / AOTI (`backends/cuda`).
- **NPU and DSP Backends**: Qualcomm QNN (`backends/qualcomm`), ARM TOSA & Ethos-U (`backends/arm`), Cadence DSP (`backends/cadence`), Apple CoreML / MLX (`backends/apple/coreml`), Samsung Exynos ENN, MediaTek NPU, NXP Neutron.

For comprehensive deep dives into each backend's pass pipeline, custom operators, quantization, and runtime execution, navigate to sections [Partitioning and Operator Support](#5.1) through [Other Backends](#5.9).

Sources: [exir/backend/backend_details.py:99-105]()

---

