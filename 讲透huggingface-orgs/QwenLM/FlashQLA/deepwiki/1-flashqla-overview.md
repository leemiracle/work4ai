<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/FlashQLA · page 1 FlashQLA Overview · fetched 2026-11-18 -->

# FlashQLA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flash_qla/__init__.py](flash_qla/__init__.py)
- [flash_qla/ops/gated_delta_rule/__init__.py](flash_qla/ops/gated_delta_rule/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/hopper/__init__.py](flash_qla/ops/gated_delta_rule/chunk/hopper/__init__.py)

</details>



FlashQLA is a high-performance linear attention kernel library specifically optimized for the Gated Delta Rule (GDR) in linear attention models like Qwen. It leverages [TileLang](https://github.com/tile-ai/tilelang) to implement fused, warp-specialized kernels that target NVIDIA Hopper (SM90) and Blackwell (SM100, SM120) architectures. FlashQLA achieves significant performance gains—up to 3× speedup in forward passes and 2× in backward passes—compared to existing Triton-based implementations [README.md:12-14]().

The library is designed to handle the complex requirements of long-sequence pretraining and edge-side agentic inference by combining algebraic reformulations with hardware-aware optimizations like intra-card context parallelism [README.md:16-23]().

### System Architecture and Code Mapping

The following diagram illustrates how high-level components map to the physical codebase and how data flows from the public API down to the hardware-specific kernels.

**FlashQLA Component Mapping**
```mermaid
graph TD
    subgraph "Public API Layer"
        API["flash_qla.chunk_gated_delta_rule"]
    end

    subgraph "Orchestration Layer"
        FUNC["ChunkGatedDeltaRuleFunction (torch.autograd.Function)"]
        DISPATCH["flash_qla/ops/gated_delta_rule/chunk/__init__.py"]
        CP_LOGIC["cp_context.py: Intra-card CP"]
    end

    subgraph "Hardware-Specific Kernels"
        SM90["flash_qla/ops/gated_delta_rule/chunk/hopper/"]
        SM100["flash_qla/ops/gated_delta_rule/chunk/blackwell/"]
        SM120["flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/"]
    end

    API -->|calls| FUNC
    FUNC -->|orchestrates| DISPATCH
    DISPATCH -->|optimizes| CP_LOGIC
    DISPATCH -->|executes| SM90
    DISPATCH -->|executes| SM100
    DISPATCH -->|executes| SM120
```
**Sources:** [flash_qla/__init__.py:6-16](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:4-16](), [README.md:50-83]()

### Key Capabilities

FlashQLA provides several advanced features to maximize throughput on modern GPUs:

*   **Hardware-Friendly Reformulation**: The library reformulates GDN Chunked Prefill algebraic flows to reduce overhead on Tensor Cores, CUDA Cores, and Special Function Units (SFU) without losing precision [README.md:20-21]().
*   **Intra-Card Context Parallelism (CP)**: FlashQLA automatically enables intra-card CP by exploiting the exponential decay property of the GDN gate. This improves SM utilization in scenarios with long sequences or small head counts [README.md:18-19]().
*   **Warp-Specialization**: Kernels use TileLang to implement manual warpgroup specialization, overlapping data movement (via TMA) with computation [README.md:22-23]().
*   **Variable-Length Support**: The API supports `cu_seqlens` to efficiently process batches with varying sequence lengths [README.md:63-64]().
*   **Multi-Architecture Support**: FlashQLA supports Hopper (SM90) and Blackwell (SM100/SM103/SM120). Note that SM120 (e.g., RTX 5090) currently supports the forward pass only [README.md:9-10](), [README.md:28]().

### Hardware and Software Requirements

FlashQLA is built for the NVIDIA Hopper and Blackwell architectures and requires modern CUDA and PyTorch environments.

| Requirement | Minimum Version |
| :--- | :--- |
| **GPU Architecture** | SM90, SM100, SM103, SM120, or SM121 [README.md:28]() |
| **CUDA** | 12.8 or above [README.md:29]() |
| **PyTorch** | 2.8 or above [README.md:30]() |
| **TileLang** | 0.1.9 [README.md:10]() |
| **Apache TVM FFI** | 0.1.9 (required by TileLang) |

For detailed installation steps and dependency management, see [Getting Started: Installation and Configuration](#1.1).

### Subsystem Relationships

The FlashQLA codebase is organized into three primary areas: the core operators, utility functions, and the validation suite.

**Subsystem Interaction Diagram**
```mermaid
graph LR
    subgraph "flash_qla/ (Core)"
        OPS["ops/gated_delta_rule/"]
        UTILS["utils/ (Pack/Math/Index)"]
    end

    subgraph "External"
        PYT["PyTorch Autograd"]
        TL["TileLang Compiler"]
    end

    subgraph "Validation"
        TESTS["tests/test_gdr_unit.py"]
        REF["tests/ref_gdr.py"]
    end

    PYT <--> OPS
    OPS --> UTILS
    OPS --> TL
    TESTS --> OPS
    TESTS --> REF
```
**Sources:** [flash_qla/ops/gated_delta_rule/__init__.py:4-14](), [README.md:88-89](), [README.md:117-118]()

*   **Core Operators**: Located in `flash_qla/ops/`, these contain the TileLang kernel definitions and the PyTorch autograd logic. For a deep dive into the API, see [Public API Reference](#1.2).
*   **Utility Library**: Shared logic for tensor packing, sequence indexing, and math operations resides in `flash_qla/utils/`.
*   **Testing and Benchmarking**: The library includes a comprehensive test suite in `tests/` that validates against a float64 reference implementation and a benchmarking suite in `benchmark/` to measure performance against baselines like FLA and FlashInfer [README.md:88-118]().

---

**Child Pages:**
*   [Getting Started: Installation and Configuration](#1.1)
*   [Public API Reference](#1.2)

---

