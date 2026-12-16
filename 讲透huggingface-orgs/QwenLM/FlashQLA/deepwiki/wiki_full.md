# Page: FlashQLA Overview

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

# Page: Getting Started: Installation and Configuration

# Getting Started: Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page provides a technical guide for setting up the FlashQLA environment. FlashQLA is a high-performance library providing fused TileLang kernels for Linear Attention, specifically optimized for NVIDIA Hopper (SM90) and Blackwell (SM100, SM120) architectures.

## Hardware Prerequisites

FlashQLA is designed to leverage the advanced hardware features of modern NVIDIA GPU architectures, such as the Tensor Memory Accelerator (TMA), Warp-Specialization, and the Blackwell-specific `tcgen05` (Tensor Core) / TMEM (Typed Memory) subsystems.

*   **NVIDIA Hopper**: (e.g., H100, H200, H800) with Compute Capability 9.0 (SM90) [README.md:28]().
*   **NVIDIA Blackwell**: (e.g., B100, B200, GB200) with Compute Capability 10.0/10.3 (SM100/SM103) [README.md:28]().
*   **NVIDIA Blackwell (Consumer/Workstation)**: (e.g., RTX 5090, RTX PRO 6000) with Compute Capability 12.0 (SM120) [README.md:9, 28]().

**Note:** As of v0.1.2, SM120 hardware is supported for the **forward pass only**. The backward pass is currently restricted to SM90 and SM100 architectures [README.md:9]().

Sources: [README.md:9, 28]()

## Software Dependencies

FlashQLA relies on a modern deep learning stack with specific version requirements for its compiler and runtime components. These dependencies are strictly enforced via `setup.py` [setup.py:27-31]().

| Dependency | Version Requirement | Role |
| :--- | :--- | :--- |
| **Python** | `>=3.10` | Base programming language [setup.py:26](). |
| **CUDA** | `12.8` or above | Required for Blackwell (SM100/SM120) support [README.md:29](). |
| **PyTorch** | `>=2.8` | Primary tensor framework and autograd engine [setup.py:28](). |
| **TileLang** | `==0.1.9` | DSL for writing fused warp-specialized kernels [setup.py:29](). |
| **apache-tvm-ffi** | `==0.1.9` | FFI for the TVM-based TileLang runtime [setup.py:30](). |

### Dependency Interaction Model

The following diagram illustrates how the installation components relate to the underlying hardware and software layers.

**System Dependency and Hardware Mapping**
```mermaid
graph TD
    subgraph "Python_User_Space"
        A["flash_qla_Package"] -- "requires" --> B["torch_>=_2.8"]
        A -- "requires" --> C["tilelang_==_0.1.9"]
        A -- "requires" --> D["apache-tvm-ffi_==_0.1.9"]
    end

    subgraph "Compilation_&_Runtime"
        C -- "Generates_CUDA/TMA_Code" --> E["NVCC_/_PTX"]
        D -- "Interface" --> F["TVM_Runtime"]
    end

    subgraph "Hardware_Layer"
        E -- "Target" --> G["NVIDIA_Hopper_SM90"]
        E -- "Target" --> H["NVIDIA_Blackwell_SM100/103"]
        E -- "Target" --> I["NVIDIA_Blackwell_SM120_RTX_5090"]
        F -- "Executes_on" --> G
        F -- "Executes_on" --> H
        F -- "Executes_on" --> I
    end

    style G stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:4px
```
Sources: [setup.py:26-31](), [README.md:28-31]()

## Installation Procedure

### Standard Installation

FlashQLA can be installed directly from PyPI or built from source using standard Python setuptools.

**From PyPI:**
```bash
pip install flash-qla
```

**From Source:**
```bash
git clone https://github.com/QwenLM/FlashQLA.git
cd FlashQLA
pip install -v .
```

Sources: [README.md:34-44](), [setup.py:18-33]()

## Version Management

The package versioning is handled dynamically within `setup.py`. The base version for the current release is `0.1.2` [setup.py:20]().

### Version Suffixes
FlashQLA appends a git commit hash to the version string to ensure traceability of the specific build:
1.  It checks for an environment variable `QLA_VERSION_SUFFIX` [setup.py:10]().
2.  If not set, it attempts to execute `git rev-parse --short HEAD` to retrieve the current commit hash [setup.py:13-14]().
3.  The resulting version string follows the format `0.1.2+<git_hash>` [setup.py:20]().

**Version Generation Logic**
```mermaid
graph TD
    Start["setup.py_Execution"] --> CheckEnv["Check_QLA_VERSION_SUFFIX"]
    CheckEnv -- "Exists" --> SetSuffix["Use_Environment_Variable"]
    CheckEnv -- "Empty" --> TryGit["Run_git_rev-parse"]
    TryGit -- "Success" --> SetGitSuffix["Append_+short_hash"]
    TryGit -- "Failure" --> NoSuffix["No_Suffix"]
    SetSuffix --> Finalize["Version:_0.1.2_+_suffix"]
    SetGitSuffix --> Finalize
    NoSuffix --> Finalize
    Finalize --> SetupCall["Invoke_setuptools.setup()"]
```
Sources: [setup.py:10-20]()

## Package Structure and Environment

Upon installation, the following components are available within the `flash_qla` namespace. The installation process cleans up or ignores temporary build artifacts as defined in the configuration.

*   **`flash_qla`**: The root package containing the main operator interfaces [setup.py:24]().
*   **Build Artifacts**: Temporary build files are stored in `build/` and metadata in `*.egg-info`, both of which are excluded from the repository [.gitignore:2-3]().
*   **Cache**: Python bytecode is stored in `__pycache__` [.gitignore:1]().

### Summary of Configuration Files
| File | Role |
| :--- | :--- |
| `setup.py` | Defines metadata, dependencies (torch, tilelang), and versioning logic [setup.py:1-33](). |
| `.gitignore` | Prevents build artifacts and pycache from being committed [.gitignore:1-3](). |
| `README.md` | Provides high-level hardware requirements and installation commands [README.md:24-44](). |

Sources: [setup.py:1-33](), [.gitignore:1-3](), [README.md:24-44]()

---

# Page: Public API Reference

# Public API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flash_qla/__init__.py](flash_qla/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/__init__.py](flash_qla/ops/gated_delta_rule/chunk/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/hopper/__init__.py](flash_qla/ops/gated_delta_rule/chunk/hopper/__init__.py)

</details>



This page provides a comprehensive technical reference for the public interface of the `flash_qla` package. FlashQLA exports three primary functions for executing the Gated Delta Rule (GDR) operator: a high-level autograd-compatible interface and two low-level functions for explicit forward and backward passes.

## API Entry Points

The package exports its primary functionality through the top-level `__init__.py` file, which maps to the orchestration logic defined in the `flash_qla.ops.gated_delta_rule.chunk` module. As of version 0.1.2, the library supports NVIDIA SM90 (Hopper), SM100 (Blackwell), and SM120 (Blackwell RTX/Server) architectures. Note that SM120 currently only supports the forward pass.

### Code Entity Mapping
The following diagram illustrates the relationship between the user-facing API and the underlying implementation entities.

**API to Implementation Mapping**
```mermaid
graph TD
    subgraph "Public API (flash_qla/__init__.py)"
        API_BASE["chunk_gated_delta_rule"]
        API_FWD["chunk_gated_delta_rule_fwd"]
        API_BWD["chunk_gated_delta_rule_bwd"]
    end

    subgraph "Orchestration Layer (flash_qla/ops/gated_delta_rule/chunk/__init__.py)"
        FUNC_WRAPPER["chunk_gated_delta_rule (Wrapper)"]
        AUTOGRAD["ChunkGatedDeltaRuleFunction (torch.autograd.Function)"]
        IMPL_FWD["chunk_gated_delta_rule_fwd (Implementation)"]
        IMPL_BWD["chunk_gated_delta_rule_bwd (Implementation)"]
    end

    API_BASE --> FUNC_WRAPPER
    FUNC_WRAPPER --> AUTOGRAD
    API_FWD --> IMPL_FWD
    API_BWD --> IMPL_BWD
    AUTOGRAD -- "calls" --> IMPL_FWD
    AUTOGRAD -- "calls" --> IMPL_BWD
```
**Sources:** [flash_qla/__init__.py:6-16](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:33-201](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:404]()

---

## High-Level API: `chunk_gated_delta_rule`

This is the recommended interface for most users. It wraps the operation in a `torch.autograd.Function` (`ChunkGatedDeltaRuleFunction`), allowing it to participate in PyTorch's automatic differentiation graphs and handling tensor management for the backward pass.

### Signature
```python
def chunk_gated_delta_rule(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    g: torch.Tensor,
    beta: torch.Tensor,
    scale: float | None = None,
    initial_state: torch.Tensor | None = None,
    output_final_state: bool = False,
    cu_seqlens: torch.LongTensor | None = None,
    state_v_first: bool = False,
    auto_cp: bool = True,
    use_qk_l2norm_in_kernel: bool = False,
    enable_fwd_cp_cache: bool = True,
)
```

### Parameters
| Parameter | Type | Shape | Description |
| :--- | :--- | :--- | :--- |
| `q` | `torch.Tensor` | `[B, T, H, K]` | Query tensor. |
| `k` | `torch.Tensor` | `[B, T, H, K]` | Key tensor. |
| `v` | `torch.Tensor` | `[B, T, Hv, V]` | Value tensor. Supports GQA if `Hv < H`. |
| `g` | `torch.Tensor` | `[B, T, Hv]` | Gate tensor (log-space). |
| `beta` | `torch.Tensor` | `[B, T, Hv]` | Delta rule weight tensor. |
| `scale` | `float` | Scalar | Softmax scale (defaults to `K**-0.5`). |
| `initial_state` | `torch.Tensor` | `[B, Hv, K, V]` | Optional initial hidden state. |
| `output_final_state`| `bool` | - | If `True`, returns the final state $h_T$. |
| `cu_seqlens` | `torch.LongTensor`| `[B + 1]` | Cumulative sequence lengths for variable-length batches. |
| `state_v_first` | `bool` | - | Internal state layout optimization. Defaults to `False`. |
| `auto_cp` | `bool` | - | Enables automatic intra-card context parallelism. |
| `use_qk_l2norm_in_kernel`| `bool` | - | If `True`, applies L2 normalization to Q and K internally. |
| `enable_fwd_cp_cache`| `bool` | - | Enables caching for CP metadata to speed up backward pass. |

**Sources:** [README.md:54-65](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-181](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:404]()

---

## Low-Level API: Forward and Backward

These functions provide direct access to the kernels without the overhead of the autograd engine. They are utilized by the orchestration layer to implement the fused operator.

### `chunk_gated_delta_rule_fwd`
Executes the forward pass and returns intermediate tensors required for the backward pass. It automatically dispatches to SM90, SM100, or SM120 implementations based on the detected hardware.

**Return Values:**
1. `g`: Pre-processed gate tensor (cumulative sum applied via `chunk_local_cumsum`).
2. `A`: The $A$ matrix (KKT solution) calculated via `kkt_solve`.
3. `o`: The output tensor.
4. `h`: The hidden state tensor (if `output_h=True`).
5. `final_state`: The final state $h_T$ (if `output_final_state=True`).
6. `cp_cache`: Context parallelism metadata for the backward pass.

**Sources:** [flash_qla/ops/gated_delta_rule/chunk/__init__.py:33-88](), [README.md:75-77]()

### `chunk_gated_delta_rule_bwd`
Executes the backward pass given the output gradients and intermediate tensors from the forward pass. **Note:** This function will raise `NotImplementedError` on SM120 (Blackwell RTX/Server) as backward kernels are not yet supported for that architecture.

**Parameters (Unique to Backward):**
| Parameter | Type | Shape | Description |
| :--- | :--- | :--- | :--- |
| `do` | `torch.Tensor` | `[B, T, H, V]` | Gradient of the output. |
| `dht` | `torch.Tensor` | `[B, Hv, K, V]` | Gradient of the final state (optional). |
| `A` | `torch.Tensor` | - | $A$ matrix from forward pass. |
| `cp_cache` | `tuple` | - | Cached CP data from the forward pass. |

**Return Values:**
Returns a tuple containing gradients: `(dq, dk, dv, db, dg, dh0)`.

**Sources:** [flash_qla/ops/gated_delta_rule/chunk/__init__.py:91-159](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:107-111](), [README.md:80-82]()

---

## Data Flow and Constraints

### Hardware Requirements
The API supports **NVIDIA SM90 (Hopper)**, **SM100 (Blackwell)**, and **SM120 (Blackwell)** architectures. The implementation uses `tilelang.contrib.nvcc.get_target_compute_version()` to dispatch to the correct architecture-specific kernels.
- **SM90/SM100:** Full Forward and Backward support. `CHUNK_SIZE` is 64.
- **SM120:** Forward-only support. `CHUNK_SIZE` is 32.

**Sources:** [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27](), [README.md:28-31]()

### Tensor Constraints
- **Alignment:** Sequences are processed in chunks. `CHUNK_SIZE` varies by architecture (64 for SM90/100, 32 for SM120).
- **Precision:** The backward pass requires the gradient of the gate `dg` to be in `torch.float32`.
- **GQA Support:** If the number of query heads `Hg` is greater than value heads `H`, the gradients `dq` and `dk` are reduced using `group_reduce_vector`.

**Sources:** [flash_qla/ops/gated_delta_rule/chunk/__init__.py:14-25](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:153-158]()

### Implementation Logic Flow
The following diagram traces the data flow from the public API through the internal orchestration to the TileLang kernels.

**Technical Data Flow**
```mermaid
graph LR
    subgraph "PyTorch Interface"
        Input["q, k, v, g, beta"]
        Autograd["ChunkGatedDeltaRuleFunction"]
    end

    subgraph "Orchestration (chunk/__init__.py)"
        Gate["chunk_local_cumsum"]
        KKT["kkt_solve"]
        Prep["intra_card_cp_preprocess"]
        Dispatch["fused_gdr_fwd"]
    end

    subgraph "Architecture Kernels (SM90/SM100/SM120)"
        K1["fused_gdr_fwd"]
        K2["fused_gdr_h"]
        K3["fused_gdr_bwd (SM90/100 Only)"]
    end

    Input --> Autograd
    Autograd --> Gate
    Gate --> KKT
    KKT --> Prep
    Prep --> Dispatch
    Dispatch --> K1
    Autograd -- "Backward" --> K2
    K2 --> K3
```
**Sources:** [flash_qla/ops/gated_delta_rule/chunk/__init__.py:33-88](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:91-159](), [README.md:9-22]()

---

# Page: Core Architecture: Gated Delta Rule Operator

# Core Architecture: Gated Delta Rule Operator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/ops/gated_delta_rule/__init__.py](flash_qla/ops/gated_delta_rule/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/__init__.py](flash_qla/ops/gated_delta_rule/chunk/__init__.py)

</details>



The `chunk_gated_delta_rule` operator is the primary computational engine of FlashQLA. It implements a hardware-optimized version of the Gated Delta Rule, designed specifically for NVIDIA Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120 (e.g., RTX 5090) architectures. This operator bridges high-level PyTorch tensor operations with low-level TileLang kernels to achieve significant speedups over standard linear attention implementations.

The architecture is divided into three main layers:
1.  **The Autograd Interface**: A standard PyTorch `torch.autograd.Function` that manages the lifecycle of the operation and state persistence for backpropagation.
2.  **The Orchestration Layer**: Python logic that handles sequence pre-processing, context parallelism, and the dispatching of specialized kernels.
3.  **The TileLang Kernel Layer**: Highly optimized SM90/SM100/SM120-specific kernels that utilize Tensor Memory Accelerator (TMA), warp-specialization, and architecture-specific features like TMEM on Blackwell.

### Operator Control Flow

The following diagram illustrates the end-to-end execution flow of a forward pass, starting from the user-facing API call down to the specialized hardware kernels.

**Gated Delta Rule Forward Pass Flow**
```mermaid
graph TD
    User["User Code"] -- "calls" --> CGDR["chunk_gated_delta_rule()"]
    CGDR -- "applies" --> Autograd["ChunkGatedDeltaRuleFunction"]
    Autograd -- "calls" --> FwdOrch["chunk_gated_delta_rule_fwd()"]
    
    subgraph Orchestration ["flash_qla/ops/gated_delta_rule/chunk/__init__.py"]
        FwdOrch -- "1. Pre-process Gates" --> CLC["chunk_local_cumsum()"]
        FwdOrch -- "2. Solve Weights" --> KKT["kkt_solve()"]
        FwdOrch -- "3. Parallelize" --> CP["intra_card_cp_preprocess()"]
        FwdOrch -- "4. Compute Attention" --> FusedFwd["fused_gdr_fwd()"]
    end

    subgraph Hardware_Dispatch ["Hardware Dispatch Logic"]
        direction TB
        SM90["SM90 (Hopper)"]
        SM100["SM100 (Blackwell)"]
        SM120["SM120 (Blackwell RTX)"]
    end

    KKT -- "dispatch" --> Hardware_Dispatch
    FusedFwd -- "dispatch" --> Hardware_Dispatch
    
    Hardware_Dispatch -- "executes" --> TL_KKT["kkt_solve (TileLang)"]
    Hardware_Dispatch -- "executes" --> TL_FWD["fused_gdr_fwd (TileLang)"]
    
    subgraph Utils ["flash_qla/ops/utils/"]
        CLC -- "executes" --> TL_CLC["chunk_local_cumsum (TL)"]
    end
```
Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:33-88](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-202]()

---

### 1. Autograd Integration and Orchestration Layer
The operator is exposed via `ChunkGatedDeltaRuleFunction`, which inherits from `torch.autograd.Function`. This layer ensures that the complex multi-kernel sequence is differentiable. It handles the saving of intermediate tensors (like the solved KKT weights `A` and the cumsum-processed gates `g`) to avoid redundant computations during the backward pass. The orchestration logic also manages architecture detection to select appropriate chunk sizes (e.g., 64 for SM90/100 vs 32 for SM120).

For details, see [Autograd Integration and Orchestration Layer](#2.1).

Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-181]()

### 2. Fused Kernels: Hopper (SM90), Blackwell (SM100), and Blackwell SM120
The core computation is performed by specialized TileLang kernels. These kernels are designed to maximize throughput by using warp-specialized architectures and hardware-specific features like TMA. On SM120 (Blackwell RTX), the library currently supports only the forward pass, raising a `NotImplementedError` if a backward pass is attempted.

**Kernel Interaction Map**
| Kernel Symbol | Purpose | Architectures |
| :--- | :--- | :--- |
| `kkt_solve` | Computes the $A$ matrix for the delta rule. | SM90, SM100, SM120 |
| `fused_gdr_fwd` | Main forward pass (Q, K, V, G, A $\rightarrow$ O). | SM90, SM100, SM120 |
| `fused_gdr_bwd` | Main backward pass (dO $\rightarrow$ dQ, dK, dV, dG, dA). | SM90, SM100 (None on SM120) |
| `fused_gdr_h` | Reconstructs hidden states $h$ for the backward pass. | SM90, SM100, SM120 |
| `fused_gdr_dh` | Computes gradient of hidden states during CP backward. | SM90, SM100 (None on SM120) |

For details, see [Fused Kernels: Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120](#2.2).

Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:53-58](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:71-87](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:107-111](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:133-146]()

### 3. Intra-Card Context Parallelism (CP)
To handle extremely long sequences on a single GPU, FlashQLA employs "Intra-Card Context Parallelism." This optimization splits a single long sequence into smaller chunks that can be processed in parallel across different Streaming Multiprocessors (SMs). The `intra_card_cp_preprocess` function determines the optimal splitting strategy. Note that while forward CP is supported on SM120, backward CP is not available as `fused_gdr_dh` is undefined for that architecture.

For details, see [Intra-Card Context Parallelism (CP)](#2.3).

Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:28-28](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:60-67](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:117-124]()

### 4. Operator Utility Kernels
Supporting the main GDR kernels are several utility operators. These include `chunk_local_cumsum`, which is used to pre-process the gate tensor `g` into a cumulative form (both forward and reverse), and `group_reduce_vector`, which handles head reduction in Grouped Query Attention (GQA) scenarios where the number of KV heads ($H_g$) is less than the number of Query heads ($H$).

For details, see [Operator Utility Kernels](#2.4).

Sources: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:8-8](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:48-52](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:154-156]()

---

# Page: Autograd Integration and Orchestration Layer

# Autograd Integration and Orchestration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/ops/gated_delta_rule/__init__.py](flash_qla/ops/gated_delta_rule/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/__init__.py](flash_qla/ops/gated_delta_rule/chunk/__init__.py)

</details>



The Autograd Integration and Orchestration Layer serves as the primary entry point for the FlashQLA operator. It bridges the high-level PyTorch API with the underlying TileLang-accelerated kernels. This layer is responsible for managing the computation graph via `torch.autograd.Function`, orchestrating the sequence of kernel execution, handling tensor lifecycle (saving/restoring for backward passes), and enforcing hardware compatibility for Hopper (SM90) and Blackwell (SM100/SM120) architectures.

### Orchestration Logic and Hardware Guard

The orchestration logic is centralized in `flash_qla/ops/gated_delta_rule/chunk/__init__.py`. Upon module import, the library performs a hardware check using `tilelang.contrib.nvcc.get_target_compute_version()`. The library supports NVIDIA Hopper (SM90) and NVIDIA Blackwell (SM100/103 and SM120/121) [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27]]().

The dispatch logic adjusts the `CHUNK_SIZE` and available kernels based on the architecture:
*   **SM90 (Hopper)**: Dispatches from `.hopper`, `CHUNK_SIZE = 64` [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-14]]().
*   **SM100/103 (Blackwell)**: Dispatches from `.blackwell`, `CHUNK_SIZE = 64` [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:15-19]]().
*   **SM120/121 (Blackwell RTX/Pro)**: Dispatches from `.blackwell_sm120`, `CHUNK_SIZE = 32`. Note that `fused_gdr_bwd` and `fused_gdr_dh` are set to `None` as this architecture currently only supports the forward pass [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:20-25]]().

**Sources:** [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27]]()

### ChunkGatedDeltaRuleFunction

The `ChunkGatedDeltaRuleFunction` class implements the standard PyTorch autograd interface. It manages the transition between the forward and backward passes while optimizing memory by selectively saving tensors.

#### Forward Pass Dispatch
In the `forward` method, the system calls `chunk_gated_delta_rule_fwd`. This internal orchestrator executes the following pipeline:
1.  **L2 Normalization**: If `use_qk_l2norm_in_kernel` is true, it applies `l2norm_fwd` to `q` and `k` [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:183-185]]().
2.  **Gate Pre-processing**: Computes `chunk_local_cumsum` on the gate tensor `g` using the architecture-specific `CHUNK_SIZE` [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:48-52]]().
3.  **KKT Solve**: Invokes `kkt_solve` to compute the intermediate tensor `A` [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:53-58]]().
4.  **Context Parallelism (CP)**: If `auto_cp` is enabled, it triggers `intra_card_cp_preprocess`. This step calculates sequence mappings and handles state correction if the sequence is split across SMs [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:60-67]]().
5.  **Fused Kernel Execution**: Executes `fused_gdr_fwd` to produce the output `o`, hidden states `h`, and the `final_state` [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:71-87]]().

#### Backward Pass Dispatch
The `backward` method receives gradients for the output (`do`) and final state (`dht`). It invokes `chunk_gated_delta_rule_bwd`, which performs:
1.  **Architecture Check**: If `fused_gdr_bwd` is `None` (e.g., on SM120), it raises `NotImplementedError` [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:107-111]]().
2.  **CP Pre-processing**: Triggers `intra_card_cp_preprocess_bwd` to handle sequence re-mapping for the backward pass [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:117-124]]().
3.  **State Reconstruction**: Reconstructs the necessary hidden states `h` using `fused_gdr_h` [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:133-140]]().
4.  **Fused Gradient Calculation**: Executes `fused_gdr_bwd` to produce gradients for all inputs [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:141-146]]().
5.  **GQA Reduction**: If the number of QK heads (`Hg`) is less than V heads (`H`), it applies `group_reduce_vector` to the gradients [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:154-156]]().
6.  **Reverse Gate Cumsum**: Applies a reverse `chunk_local_cumsum` to the gate gradients [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:158-158]]().

### Tensor Saving Strategy

To minimize memory overhead while maintaining the ability to compute gradients, the `ctx.save_for_backward` mechanism is used. The layer saves the original inputs and specific intermediate results computed during the forward pass.

| Saved Tensor | Source | Purpose in Backward |
| :--- | :--- | :--- |
| `q`, `k`, `v` | Input | Gradient calculation for Q, K, and V |
| `q_rstd`, `k_rstd` | `l2norm_fwd` | Required if L2 normalization was applied [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:206-206]]() |
| `g` | Forward (Pre-processed) | Re-calculating states and gate gradients |
| `beta` | Input | Gradient calculation for Beta |
| `A` | Forward (KKT Result) | Essential for delta rule weight updates |
| `initial_state` | Input | Recalculating the hidden state chain |
| `cu_seqlens` | Input | Indexing for variable-length sequences |
| `cp_cache` | Forward (CP Logic) | Reuse of warmup chunks and masks to avoid re-computation [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:203-211]]() |

**Sources:** [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:203-212]]()

### System Flow Diagrams

#### Natural Language to Code Entity Mapping: Forward Pipeline
This diagram maps the conceptual stages of the Gated Delta Rule forward pass to the specific functions implemented in the orchestration layer.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A1["Input Validation"]
        A2["Gate Integration"]
        A3["Linear System Solve"]
        A4["Context Parallelism"]
        A5["State Evolution"]
    end

    subgraph "Code Entities (flash_qla/ops/gated_delta_rule/chunk/__init__.py)"
        B1["ChunkGatedDeltaRuleFunction"]
        B2["chunk_local_cumsum"]
        B3["kkt_solve"]
        B4["intra_card_cp_preprocess"]
        B5["fused_gdr_fwd"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
```
**Sources:** [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:33-88]](), [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-201]]()

#### Autograd Data Flow and Dispatch
The following diagram illustrates how `ChunkGatedDeltaRuleFunction` orchestrates data between the PyTorch Autograd engine and the specialized kernels, including the SM120 guard.

```mermaid
sequenceDiagram
    participant AG as "torch.autograd.Engine"
    participant CF as "ChunkGatedDeltaRuleFunction"
    participant FWD as "chunk_gated_delta_rule_fwd"
    participant BWD as "chunk_gated_delta_rule_bwd"
    participant K as "TileLang Kernels (SM90/SM100/SM120)"

    AG->>CF: forward(q, k, v, g, beta)
    CF->>FWD: invoke orchestration
    FWD->>K: kkt_solve
    FWD->>K: fused_gdr_fwd
    FWD-->>CF: return (g_cum, A, o, h, final_state, cp_cache)
    CF->>CF: ctx.save_for_backward(...)
    CF-->>AG: return o

    Note over AG, K: Backward Pass Triggered

    AG->>CF: backward(do, dht)
    CF->>BWD: invoke orchestration
    alt Architecture is SM120
        BWD-->>CF: raise NotImplementedError
        CF-->>AG: propagate error
    else Architecture is SM90/SM100
        BWD->>K: fused_gdr_h (State Reconstruction)
        BWD->>K: fused_gdr_bwd
        BWD-->>CF: return (dq, dk, dv, db, dg, dh0)
        CF-->>AG: return gradients
    end
```
**Sources:** [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:91-159]](), [[flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-237]]()

---

# Page: Fused Kernels: Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120

# Fused Kernels: Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/ops/gated_delta_rule/chunk/blackwell/fused_bwd.py](flash_qla/ops/gated_delta_rule/chunk/blackwell/fused_bwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell/fused_fwd.py](flash_qla/ops/gated_delta_rule/chunk/blackwell/fused_fwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell/kkt_solve.py](flash_qla/ops/gated_delta_rule/chunk/blackwell/kkt_solve.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell/prepare_h.py](flash_qla/ops/gated_delta_rule/chunk/blackwell/prepare_h.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/__init__.py](flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/fused_fwd.py](flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/fused_fwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/kkt_solve.py](flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/kkt_solve.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/prepare_h.py](flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/prepare_h.py)
- [flash_qla/ops/gated_delta_rule/chunk/hopper/fused_bwd.py](flash_qla/ops/gated_delta_rule/chunk/hopper/fused_bwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/hopper/fused_fwd.py](flash_qla/ops/gated_delta_rule/chunk/hopper/fused_fwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/hopper/kkt_solve.py](flash_qla/ops/gated_delta_rule/chunk/hopper/kkt_solve.py)
- [flash_qla/ops/gated_delta_rule/chunk/hopper/prepare_h.py](flash_qla/ops/gated_delta_rule/chunk/hopper/prepare_h.py)
- [pytest.ini](pytest.ini)

</details>



This page provides a technical deep dive into the high-performance TileLang kernels optimized for NVIDIA Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120 (e.g., RTX 5090, RTX PRO 6000) architectures within FlashQLA. These kernels implement the Gated Delta Rule (GDR) operator using advanced hardware features such as Warp Specialization, Tensor Memory Accelerator (TMA), and multi-stage pipelining.

## Kernel Overview

The operator implementation consists of five primary kernel types located in `flash_qla/ops/gated_delta_rule/chunk/hopper/`, `flash_qla/ops/gated_delta_rule/chunk/blackwell/`, and `flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/`. While the algorithmic logic is shared, implementations are tuned for architectural differences in memory hierarchy and instruction sets.

**Note:** SM120 (Blackwell Consumer/Workstation) supports **forward-only** execution; backward pass kernels are not implemented for this architecture.

| Kernel Function | Code Entity | Purpose |
|:---|:---|:---|
| `fused_fwd` | `tilelang_fused_chunk_gdr_fwd` | Fused forward pass computing attention output and hidden states. |
| `fused_bwd` | `tilelang_fused_chunk_gdr_bwd` | Fused backward pass (SM90/SM100 only) computing gradients. |
| `prepare_h` | `tilelang_prepare_h` | Pre-computes hidden states $H$ and transition matrices $M$ for CP. |
| `kkt_solve` | `tilelang_kkt_solve` | Solves the KKT system for the delta rule updates. |
| `cp_fwd` | `get_warmup_chunks` / `correct_initial_states` | Handles sequence warmup and state correction across CP ranks. |

Sources: [flash_qla/ops/gated_delta_rule/chunk/hopper/__init__.py:1-20](), [flash_qla/ops/gated_delta_rule/chunk/blackwell/__init__.py:1-20](), [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/__init__.py:1-18]()

## Fused Forward Kernel (`fused_fwd`)

The `tilelang_fused_chunk_gdr_fwd` kernel uses a warp-specialized producer-consumer architecture to maximize throughput.

### Architectural Differences
*   **Hopper (SM90):** Relies on Shared Memory and Fragments. Uses TMA for loading $Q, K, V, A, G, B$ [flash_qla/ops/gated_delta_rule/chunk/hopper/fused_fwd.py:284-338]().
*   **Blackwell (SM100/SM120):** Leverages `T.alloc_tmem` for intermediate buffers (e.g., `v_tmem`, `p_tmem`) to reduce register pressure and utilize the `tcgen05` accelerator [flash_qla/ops/gated_delta_rule/chunk/blackwell/fused_fwd.py:183-184](), [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/fused_fwd.py:183-184]().
*   **Pipelining:** SM120 and SM90 implementations utilize complex barrier synchronization (e.g., `data_is_ready`, `data_is_free`) to overlap global memory loads with compute [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/fused_fwd.py:175-184]().

### Forward Kernel Entity Relationship

```mermaid
graph TD
    subgraph "Python Dispatch Layer"
        A["fused_gdr_fwd"] -- "calls" --> B["tilelang_fused_chunk_gdr_fwd"]
    end

    subgraph "tilelang_fused_chunk_gdr_fwd_kernel"
        B --> C["T.Kernel (Grid: DV/block_DV * B * H)"]
        C --> D["Warp Specialization (512 threads)"]
        
        subgraph "Producer (Threads 384-511)"
            D1["T.copy (TMA Load Q, K, V, A, G, B)"]
        end
        
        subgraph "Consumers (Threads 0-383)"
            D2["CONSUMER_S: Update h_fragment / h_tmem"]
            D3["CONSUMER_V: Compute p_fragment / p_tmem"]
            D4["CONSUMER_O: Compute o_fragment"]
        end
        
        D1 -- "data_is_ready" --> D2
        D2 -- "bar_0" --> D3
        D3 -- "bar_o" --> D4
    end
```
Sources: [flash_qla/ops/gated_delta_rule/chunk/hopper/fused_fwd.py:107-184](), [flash_qla/ops/gated_delta_rule/chunk/blackwell/fused_fwd.py:107-184](), [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/fused_fwd.py:107-184]()

## KKT Solve Kernel (`kkt_solve`)

The `tilelang_kkt_solve` kernel implements the delta rule update by solving $(I + \text{StrictLower}(b \cdot KK^T))^{-1}$.

### Implementation Details
*   **Matrix Construction:** Computes $A = b \cdot (K K^T)$ using `T.gemm` and applies identity offsets [flash_qla/ops/gated_delta_rule/chunk/hopper/kkt_solve.py:107-121]().
*   **SM120 Specific Optimization:** Uses `kernel_body_32` for 32x32 chunk sizes, employing a parallelized 16x16 diagonal inversion strategy to fit within consumer Blackwell hardware constraints [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/kkt_solve.py:45-183]().
*   **Hierarchical Inversion:** SM90 and SM100 use a three-level hierarchy (4x16x16 $\rightarrow$ 2x16x16 $\rightarrow$ 1x32x32) [flash_qla/ops/gated_delta_rule/chunk/hopper/kkt_solve.py:131-184]().

Sources: [flash_qla/ops/gated_delta_rule/chunk/hopper/kkt_solve.py:18-184](), [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/kkt_solve.py:15-194]()

## Hidden State Preparation (`prepare_h`)

The `tilelang_prepare_h` kernel pre-calculates hidden states $H$ and transition matrices $M$ for Context Parallelism.

### Key Features
*   **Multi-Stage Pipelining:** Uses `num_stages` (default 2) to overlap global memory reads with GEMM [flash_qla/ops/gated_delta_rule/chunk/hopper/prepare_h.py:123-145]().
*   **TMEM Usage (SM100):** Utilizes `h_tmem_L` and `h_tmem_R` for storing hidden state components, optimizing for the SM100 memory subsystem [flash_qla/ops/gated_delta_rule/chunk/blackwell/prepare_h.py:171-178]().
*   **SM120 Pipelining:** Employs `T.barrier_wait` and `T.barrier_arrive` to manage a software-pipelined main loop [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/prepare_h.py:162-192]().

Sources: [flash_qla/ops/gated_delta_rule/chunk/hopper/prepare_h.py:78-168](), [flash_qla/ops/gated_delta_rule/chunk/blackwell/prepare_h.py:79-181](), [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/prepare_h.py:78-192]()

## Fused Backward Kernel (`fused_bwd`)

**Note:** Only implemented for SM90 and SM100.

### Optimization Techniques
*   **Warp Specialization:** Partitioned into `CONSUMER_K` (dK, dV), `CONSUMER_A` (dA, dQ, dB), and `CONSUMER_S` (dH) [flash_qla/ops/gated_delta_rule/chunk/hopper/fused_bwd.py:148-167]().
*   **Blackwell TMEM:** Uses `mask_tmem_layout` and `T.alloc_tmem` to manage the large intermediate gradients required for the backward pass [flash_qla/ops/gated_delta_rule/chunk/blackwell/fused_bwd.py:43-46, 187-190]().

### Backward Kernel Data Flow

```mermaid
graph TD
    subgraph "tilelang_fused_chunk_gdr_bwd_kernel"
        DO["do (Output Gradient)"] --> CS["CONSUMER_S: Compute dh_fragment"]
        H["h (Hidden State)"] --> CK["CONSUMER_K: Compute dk_fragment, dv_fragment"]
        Q["q (Query)"] --> CA["CONSUMER_A: Compute dq_fragment, da_fragment, db_fragment"]
        
        CS -- "dh_shared" --> CK
        CK -- "dkv_shared" --> CA
        
        subgraph "Gradient Output"
            DQ["dq"]
            DK["dk"]
            DV["dv"]
            DG["dg"]
            DB["db"]
        end
        
        CA --> DQ
        CK --> DK
        CK --> DV
        CA --> DB
        CA --> DG
    end
```
Sources: [flash_qla/ops/gated_delta_rule/chunk/hopper/fused_bwd.py:79-175](), [flash_qla/ops/gated_delta_rule/chunk/blackwell/fused_bwd.py:86-190]()

---

# Page: Intra-Card Context Parallelism (CP)

# Intra-Card Context Parallelism (CP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/ops/gated_delta_rule/chunk/blackwell/cp_bwd.py](flash_qla/ops/gated_delta_rule/chunk/blackwell/cp_bwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell/cp_fwd.py](flash_qla/ops/gated_delta_rule/chunk/blackwell/cp_fwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/cp_fwd.py](flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/cp_fwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/cp_context.py](flash_qla/ops/gated_delta_rule/chunk/cp_context.py)
- [flash_qla/ops/gated_delta_rule/chunk/hopper/cp_bwd.py](flash_qla/ops/gated_delta_rule/chunk/hopper/cp_bwd.py)
- [flash_qla/ops/gated_delta_rule/chunk/hopper/cp_fwd.py](flash_qla/ops/gated_delta_rule/chunk/hopper/cp_fwd.py)

</details>



Intra-Card Context Parallelism (CP) is an optimization designed to maximize Streaming Multiprocessor (SM) utilization on a single GPU when processing long sequences. In standard implementations, long sequences are processed as single units, which may not provide enough thread blocks to saturate the GPU. Intra-card CP splits these long sequences into smaller sub-sequences (chunks) that can be distributed across the GPU's SMs, while maintaining numerical correctness through state correction kernels.

### Architecture Overview

The CP pipeline consists of a latency-model-driven splitting strategy, a preprocessing step to compute intermediate states, and correction kernels that chain these states together. The implementation supports Hopper (SM90), Blackwell (SM100/SM103), and Blackwell SM120 (RTX 5090/PRO 6000) architectures. Note that for SM120, CP is supported only for the forward pass, as `fused_gdr_dh` is not available [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:24-27]]().

#### Data Flow and Mapping
The system uses mapping tensors to translate between the original "raw" batch and the "CP" batch:
*   **`seq_map_c2r`**: Maps a CP-split sequence index back to its original raw batch index [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:91-98]]().
*   **`seq_map_r2c`**: Maps a raw batch index to the starting index of its corresponding split sequences in the CP batch [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:79-99]]().
*   **`ht_mask` / `ht_mask_bwd`**: Boolean masks indicating which sub-sequences are the first or last in a split group, used to trigger state loading/saving [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:88-97]]().

#### Logical Entity Mapping
The following diagram bridges the mathematical concepts of sequence splitting to the implementation entities in `cp_context.py`.

**Figure 1: CP Sequence Mapping and Dispatch**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Long Sequence"] --> B["Optimal Split Point"]
        B --> C["Parallel Processing"]
        C --> D["State Carry-over"]
    end

    subgraph "Code Entity Space"
        E["_calc_cp_seqs"] -- "Computes" --> F["max_local_chunks"]
        F -- "Generates" --> G["cp_cu_seqlens"]
        G -- "Used by" --> H["fused_gdr_h"]
        H -- "Produces" --> I["ht_buffer / mt_buffer"]
        I -- "Corrected by" --> J["correct_initial_states"]
    end

    B -.-> E
    D -.-> J
```
Sources: [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:48-100]](), [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:188-197]]()

---

### Latency Model and Auto-CP

The `_calc_cp_seqs` function determines whether to enable CP and calculates the optimal `max_local_chunks`.

#### Optimal Chunk Calculation
The theoretical optimum for the number of local chunks ($L_{cp}$) is derived from a latency model:
$T = a \cdot L_{cp} + b \cdot \frac{B \cdot H \cdot L_c}{P \cdot L_{cp}} + c$

Where:
*   $H$: Number of heads.
*   $P$: `MULTI_PROCESSOR_COUNT` (number of SMs) [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:32-32]]().
*   $L_c$: Total chunks.

The implementation calculates this as:
`max_local_chunks = 2 ** round(math.log2(math.sqrt(H * sum(num_chunks) / MULTI_PROCESSOR_COUNT) * 3))` [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:67-69]](). The minimum is set to 4 to ensure multi-stage pipelining [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:72-72]]().

#### CP Heuristics by Architecture
CP is disabled if the natural batch-head product already saturates the GPU. The thresholds differ by architecture:
*   **SM90 / SM120**: Enabled if $B_e \cdot H \le 40$, or ($B_e \cdot H \le 56$ and sequence $\ge 128$ chunks) [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:108-109]]().
*   **SM100 / SM103**: Uses separate thresholds for fwd and bwd. The backward pass enables CP at lower sequence lengths ($\ge 16$ chunks) because `fused_gdr_dh` has higher arithmetic intensity and benefits more from parallelism [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:119-124]]().

Sources: [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:48-126]]()

---

### Preprocessing and State Correction

The CP execution flow is managed by `intra_card_cp_preprocess`. It transforms a single long sequence into multiple smaller sequences.

#### 1. Warmup Detection
`get_warmup_chunks` (and `get_warmup_chunks_bidi` for simultaneous fwd/bwd) identifies how many chunks are needed to "warm up" the state. It uses a cumulative sum of gates ($g$) and a `threshold` (default -10.0) to find the point where the historical state becomes negligible [[flash_qla/ops/gated_delta_rule/chunk/hopper/cp_fwd.py:10-78]](). This is supported across Hopper [[flash_qla/ops/gated_delta_rule/chunk/hopper/cp_fwd.py:81]](), Blackwell SM100 [[flash_qla/ops/gated_delta_rule/chunk/blackwell/cp_fwd.py:81]](), and Blackwell SM120 [[flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/cp_fwd.py:81]]().

#### 2. Intermediate State Computation
`fused_gdr_h` is called with the split `cp_cu_seqlens`. It computes the final states ($h_t$) and the decay matrices ($m_t$) for every split sub-sequence [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:188-196]](). In the backward pass (SM90/SM100 only), `fused_gdr_dh` (aliased to `tilelang_prepare_dh_ws`) similarly computes gradient states [[flash_qla/ops/gated_delta_rule/chunk/hopper/cp_bwd.py:16-38]]().

#### 3. State Chaining (Correction)
`correct_initial_states` and `correct_terminal_states` invoke specialized kernels to perform a sequential scan over the CP sub-sequences:
*   **Initial State Correction**: For sub-sequences where gate decay is insufficient, it performs a linear recurrence: $h_{new} = m_t \cdot h_{prev} + h_{local}$ [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:202-213]]().
*   **Terminal State Correction**: Applied to ensure the final state of the original long sequence is accurate after parallel processing [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:215-220]]().

**Figure 2: Intra-Card CP Preprocess Flow**
```mermaid
sequenceDiagram
    participant P as intra_card_cp_preprocess
    participant W as get_warmup_chunks_bidi
    participant F as fused_gdr_h
    participant C as correct_initial_states

    P->>W: Scan gates (g) for decay (fwd & bwd)
    W-->>P: num_warmup_h, num_warmup_bwd
    P->>F: Compute sub-sequence states (ht, mt)
    F-->>P: ht_buffer, mt_buffer
    P->>C: Chain states using seq_map_r2c
    C-->>P: cp_h0 (Corrected initial states)
```
Sources: [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:148-224]](), [[flash_qla/ops/gated_delta_rule/chunk/hopper/cp_fwd.py:119-142]]()

---

### Key Functions and Classes

| Function | File | Description |
| :--- | :--- | :--- |
| `_calc_cp_seqs` | `cp_context.py` | Determines CP activation and calculates optimal chunking boundaries using a log2-scaled latency model [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:48]](). |
| `intra_card_cp_preprocess` | `cp_context.py` | Orchestrates splitting, warmup detection, and state correction for the forward pass [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:148]](). |
| `get_warmup_chunks` | `hopper/cp_fwd.py` | TileLang kernel to find sequence points where the recurrent state effectively resets based on gate accumulation [[flash_qla/ops/gated_delta_rule/chunk/hopper/cp_fwd.py:81]](). |
| `tilelang_prepare_dh_ws` | `blackwell/cp_bwd.py` | Blackwell-specific warp-specialized kernel for computing gradient states ($dh$) during CP backward pass [[flash_qla/ops/gated_delta_rule/chunk/blackwell/cp_bwd.py:16]](). |
| `correct_initial_states` | `cp_context.py` | Interface to architecture-specific kernels that apply the linear recurrence $h_{i} = m_i h_{i-1} + h_i^{local}$ across CP splits [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:13-25]](). |

Sources: [[flash_qla/ops/gated_delta_rule/chunk/cp_context.py:1-224]](), [[flash_qla/ops/gated_delta_rule/chunk/hopper/cp_fwd.py:1-115]](), [[flash_qla/ops/gated_delta_rule/chunk/blackwell/cp_bwd.py:1-113]](), [[flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/cp_fwd.py:1-115]]()

---

# Page: Operator Utility Kernels

# Operator Utility Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/ops/utils/__init__.py](flash_qla/ops/utils/__init__.py)
- [flash_qla/ops/utils/cumsum.py](flash_qla/ops/utils/cumsum.py)
- [flash_qla/ops/utils/group_reduce.py](flash_qla/ops/utils/group_reduce.py)

</details>



The `flash_qla/ops/utils/` directory contains supporting TileLang kernels that perform essential data pre-processing and post-processing for the Gated Delta Rule operator. These utilities handle intra-chunk cumulative sums for gating mechanisms and head reduction for Grouped Query Attention (GQA) configurations [flash_qla/ops/utils/__init__.py:1-11]().

## Chunk-Local Cumulative Sum

The `chunk_local_cumsum` utility is primarily used for gate pre-processing. In the Gated Delta Rule, gating signals require cumulative sums or reverse cumulative sums within the boundaries of a chunk to compute decay factors and normalized weights.

### Implementation Details
The kernel `tilelang_chunk_local_cumsum` supports both standard and variable-length (varlen) sequences. It operates on a per-chunk basis, ensuring that the cumulative sum does not bleed across chunk boundaries [flash_qla/ops/utils/cumsum.py:14-22]().

*   **Forward and Reverse**: Controlled by the `reverse` flag, the kernel can compute a standard prefix sum or a suffix sum (reverse cumsum) [flash_qla/ops/utils/cumsum.py:62]().
*   **Memory Layout**: It uses a shared memory buffer `gT_shared` with padding `(block_S, H + 1)` to avoid bank conflicts during the transpose-like access patterns required for `T.cumsum` [flash_qla/ops/utils/cumsum.py:47-48]().
*   **Varlen Support**: When `is_varlen` is True, it uses `cu_seqlens` and `chunk_indices` to map global chunk IDs to specific batch indices and sequence offsets [flash_qla/ops/utils/cumsum.py:86-89]().

### Data Flow: Chunk-Local Cumsum
The following diagram illustrates how a global chunk index is resolved to a local sequence segment to perform the cumsum.

**Figure 1: Chunk-Local Cumsum Logic**
```mermaid
graph TD
    subgraph "Grid Launch"
        BC["bc (Block Index)"]
    end

    subgraph "Index Resolution"
        CI["chunk_indices[bc]"] --> BI["batch_idx"]
        CI --> LI["chunk_idx"]
        CU["cu_seqlens"] --> START["seq_start_idx"]
        CU --> END["seq_end_idx"]
    end

    subgraph "Kernel Execution (kernel_body)"
        LOAD["T.copy(g_raw -> gT_fragment)"]
        SH["gT_shared (Transpose)"]
        OP["T.cumsum(dim=1)"]
        STORE["T.copy(gT_fragment -> g_cumsum)"]
    end

    BC --> CI
    BI --> START
    LI --> LOAD
    START --> LOAD
    LOAD --> SH
    SH --> OP
    OP --> STORE
```
Sources: `[flash_qla/ops/utils/cumsum.py:32-100]()`, `[flash_qla/ops/utils/cumsum.py:116-132]()`

### Key Functions
| Function | Role |
| :--- | :--- |
| `tilelang_chunk_local_cumsum` | JIT-compiled TileLang generator that defines the kernel structure [flash_qla/ops/utils/cumsum.py:14-22](). |
| `kernel_body` | Macro containing the core logic: loading fragments, performing `T.cumsum`, and handling boundary conditions [flash_qla/ops/utils/cumsum.py:31-41](). |
| `chunk_local_cumsum` | Python wrapper that prepares `chunk_indices` (via `prepare_chunk_indices`) and dispatches to the JIT kernel [flash_qla/ops/utils/cumsum.py:137-171](). |

Sources: `[flash_qla/ops/utils/cumsum.py:1-171]()`, `[flash_qla/utils/index.py:1-20]()`

---

## Group Reduce Vector

The `group_reduce_vector` utility is used during the backward pass of the Gated Delta Rule. It is specifically required when the number of query heads ($H$) is greater than the number of key/value heads ($Hg$), as seen in Grouped Query Attention (GQA). This kernel reduces gradients or intermediate vectors from the $H$ space back to the $Hg$ space.

### Implementation Details
The kernel performs a sum-reduction across groups of heads. The group size is defined as $H // Hg$ [flash_qla/ops/utils/group_reduce.py:23]().

*   **Parallelization**: The kernel parallelizes over `num_tokens` (tiled by `block_size`), `Hg` (groups), and `batch_size` [flash_qla/ops/utils/group_reduce.py:33-35]().
*   **Accumulation**: It uses `result_fragment` to accumulate values across the `group_size` dimension in high precision (`float32`) before writing back to the output tensor [flash_qla/ops/utils/group_reduce.py:36-55]().

### Data Flow: GQA Head Reduction
The diagram shows the mapping from a high-dimensional head buffer to a reduced head space.

**Figure 2: Group Reduce Vector Mapping**
```mermaid
graph LR
    subgraph "Input Buffer (H heads)"
        H0["buffer[..., bhg*group_size+0, ...]"]
        H1["buffer[..., bhg*group_size+1, ...]"]
        H2["..."]
        H3["buffer[..., bhg*group_size+i, ...]"]
    end

    subgraph "tilelang_group_reduce_vector_kernel"
        GS["group_size = H // Hg"]
        ACC["result_fragment (Accumulator)"]
    end

    subgraph "Output Result (Hg heads)"
        HG0["result[..., bhg, ...]"]
    end

    H0 & H1 & H2 & H3 --> GS
    GS --> ACC
    ACC --> HG0
```
Sources: `[flash_qla/ops/utils/group_reduce.py:23-55]()`

### Key Functions
| Function | Role |
| :--- | :--- |
| `tilelang_group_reduce_vector` | JIT-compiled TileLang generator for the GQA reduction kernel [flash_qla/ops/utils/group_reduce.py:12-19](). |
| `tilelang_group_reduce_vector_kernel` | The primary `T.prim_func` that iterates through the head groups and performs spatial accumulation [flash_qla/ops/utils/group_reduce.py:28-57](). |
| `group_reduce_vector` | Python entry point that calculates shapes and invokes the TileLang kernel [flash_qla/ops/utils/group_reduce.py:60-79](). |

Sources: `[flash_qla/ops/utils/group_reduce.py:1-79]()`

---

## Summary Table of Utility Kernels

| Kernel Name | File | Primary Use Case | Key TileLang Ops |
| :--- | :--- | :--- | :--- |
| `chunk_local_cumsum` | `cumsum.py` | Gate pre-processing (forward/backward) | `T.cumsum`, `T.alloc_shared` |
| `group_reduce_vector` | `group_reduce.py` | GQA head reduction (backward) | `T.Parallel`, `T.alloc_fragment` |

Sources: `[flash_qla/ops/utils/__init__.py:1-11]()`

---

# Page: Utility Library (flash_qla/utils)

# Utility Library (flash_qla/utils)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/utils/__init__.py](flash_qla/utils/__init__.py)
- [flash_qla/utils/index.py](flash_qla/utils/index.py)

</details>



The `flash_qla/utils` directory contains a suite of shared utility modules that support the core Gated Delta Rule (GDR) operator and its associated testing infrastructure. These utilities handle essential tasks such as variable-length sequence packing, chunk-based indexing for memory management, mathematical normalization, and performance profiling.

By centralizing these helpers, the codebase ensures consistency between the high-level PyTorch autograd interface and the low-level TileLang kernels.

### Module Relationship Overview

The following diagram illustrates how the utility modules bridge the gap between raw input tensors and the structured data required by the GDR kernels.

**Utility Library Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Tensors (B, L, H, D)"]
        B["cu_seqlens / indices"]
    end

    subgraph "flash_qla/utils"
        direction TB
        subgraph "Tensor Helpers"
            C["pack / unpack (pack.py)"]
            D["prepare_chunk_indices (index.py)"]
            E["tensor_cache (index.py)"]
            F["input_guard (contiguous.py)"]
        end
        subgraph "Math"
            G["l2norm (math.py)"]
        end
        subgraph "Profiling"
            H["profile() (profiler.py)"]
        end
    end

    subgraph "Core Operator (flash_qla/ops)"
        I["fused_chunk_gdr_fwd"]
        J["fused_chunk_gdr_bwd"]
    end

    A --> F
    F --> C
    B --> D
    C --> I
    D --> E
    E --> I
    G --> I
    I --> H
    J --> H
```
Sources: [flash_qla/utils/__init__.py:4-24]()

---

### Tensor Helpers: Packing, Indexing, and Math

The operator relies on specific data layouts to achieve high performance on SM90, SM100, and SM120 hardware, particularly when dealing with variable-length sequences and chunked computation.

*   **Sequence Handling**: The `pack.py` module provides functions like `pack`, `unpack`, and `pad_and_reshape` to transform tensors between standard batch formats and the packed formats required for efficient kernel execution [flash_qla/utils/__init__.py:5](). It also includes specialized logic like `fill_last_chunk_of_g` to handle boundary conditions in gated sequences [flash_qla/utils/__init__.py:16]().
*   **Chunk Bookkeeping**: The `index.py` module manages the complexity of chunked processing. It provides `prepare_chunk_indices` and `prepare_chunk_offsets` to calculate memory offsets for each chunk in a sequence [flash_qla/utils/index.py:85-96](), [flash_qla/utils/index.py:99-107](). A `tensor_cache` decorator is utilized to avoid redundant allocations and speed up metadata calculation during repeated iterations or CUDA graph capture [flash_qla/utils/index.py:11-76]().
*   **Mathematical Ops**: The `math.py` module provides the `l2norm` function along with its forward and backward variants (`l2norm_fwd`, `l2norm_bwd`), which are used for query and key normalization within the attention mechanism [flash_qla/utils/__init__.py:6](), [flash_qla/utils/__init__.py:17-19]().
*   **Memory Safety**: The `contiguous.py` module provides the `input_guard` helper to ensure input tensors meet the alignment and contiguity requirements of the underlying kernels [flash_qla/utils/__init__.py:8](), [flash_qla/utils/__init__.py:23]().

**Indexing Logic for Variable Length Sequences**
```mermaid
graph LR
    subgraph "index.py Entities"
        CU["cu_seqlens"]
        PL["prepare_lens"]
        PCI["prepare_chunk_indices"]
        PCO["prepare_chunk_offsets"]
        TC["@tensor_cache"]
    end

    CU --> PL
    PL --> PCI
    PL --> PCO
    TC -. "wraps" .-> PCI
    TC -. "wraps" .-> PCO
    
    PCI --> OUT1["[BatchIdx, ChunkIdxInSeq]"]
    PCO --> OUT2["[ChunkOffsets, TotalChunks]"]
```
Sources: [flash_qla/utils/index.py:79-107]()

For detailed documentation on these functions and their parameters, see **[Tensor Helpers: Packing, Indexing, and Math](#3.1)**.

Sources: [flash_qla/utils/__init__.py:5-8](), [flash_qla/utils/__init__.py:13-23](), [flash_qla/utils/index.py:11-107]()

---

### Profiling Utilities

To maintain the performance advantages of the optimized kernels, the library includes a unified profiling interface in `profiler.py`.

*   **Unified Profiling**: The `profile()` function acts as a wrapper around both `torch.profiler` and `tilelang.profiler.do_bench` [flash_qla/utils/__init__.py:4](), [flash_qla/utils/__init__.py:12]().
*   **Kernel Breakdown**: This utility is used extensively in `test_gdr_unit.py` and the `profile/profile_gdr.py` scripts to produce per-kernel timing breakdowns, allowing developers to identify bottlenecks in specific stages like the KKT solve or the fused forward pass.

For details on how to use the profiling tools and interpret their output, see **[Profiling Utilities](#3.2)**.

Sources: [flash_qla/utils/__init__.py:4](), [flash_qla/utils/__init__.py:12]()

---

### Exported Symbols Reference

The following table summarizes the primary entities exported by the `flash_qla.utils` package:

| Symbol | File | Purpose |
| :--- | :--- | :--- |
| `pack` / `unpack` | `pack.py` | Converts between padded and packed sequence formats. |
| `pad_and_reshape` | `pack.py` | Prepares tensors for chunked processing by ensuring compatible shapes. |
| `fill_last_chunk_of_g` | `pack.py` | Handles gate tensor padding for partial chunks. |
| `prepare_chunk_indices`| `index.py` | Computes indexing metadata for variable-length chunking. |
| `prepare_chunk_offsets`| `index.py` | Calculates global chunk offsets for flat memory access. |
| `tensor_cache` | `index.py` | Decorator to cache tensor outputs and support CUDA graph capture. |
| `l2norm` | `math.py` | Standard L2 normalization for Q/K tensors. |
| `input_guard` | `contiguous.py` | Validates tensor contiguity and memory layout. |
| `profile` | `profiler.py` | Main entry point for benchmarking and kernel profiling. |

Sources: [flash_qla/utils/__init__.py:11-24](), [flash_qla/utils/index.py:11-107]()

---

# Page: Tensor Helpers: Packing, Indexing, and Math

# Tensor Helpers: Packing, Indexing, and Math

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/utils/contiguous.py](flash_qla/utils/contiguous.py)
- [flash_qla/utils/index.py](flash_qla/utils/index.py)
- [flash_qla/utils/math.py](flash_qla/utils/math.py)
- [flash_qla/utils/pack.py](flash_qla/utils/pack.py)

</details>



This page documents the utility library within `flash_qla/utils` that provides essential tensor manipulation, indexing bookkeeping, and mathematical operations for the Gated Delta Rule operator. These helpers handle the complexities of variable-length sequences, chunk-based processing, and hardware-accelerated indexing.

## Variable-Length Sequence Handling (pack.py)

The `pack.py` module provides functions to convert between "packed" representations (where multiple sequences are concatenated into a single continuous tensor) and "padded" representations (standard batch format). It also includes specialized logic for padding tensors to chunk boundaries required by the kernels.

### Key Functions

*   **`pack` / `unpack`**: Converts tensors between `[Batch, Max_SeqLen, ...]` and `[1, Total_Tokens, ...]` formats using cumulative sequence lengths (`cu_seqlens`) [flash_qla/utils/pack.py:7-35]().
*   **`pad_and_reshape`**: Pads a tensor along a specific dimension to be a multiple of `chunk_size` and then reshapes it to introduce a chunk dimension [flash_qla/utils/pack.py:38-49]().
*   **`fill_last_chunk_of_g`**: A specialized utility for the gate tensor `g`. When a sequence does not perfectly align with the `chunk_size`, this function ensures the "tail" of the last chunk is correctly filled or accumulated (in the reverse case) to maintain numerical consistency in the cumulative sum operations [flash_qla/utils/pack.py:52-83]().

### Data Flow: Padding and Reshaping
The following diagram illustrates how `pad_and_reshape` transforms a flat sequence into a structured chunked format for kernel consumption.

"Sequence to Chunk Transformation"
```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Sequence (Len=100)"]
    end

    subgraph "Code Entity Space"
        T1["Input Tensor [100, D]"]
        PAR["pad_and_reshape(chunk_size=64)"]
        T2["Padded Tensor [128, D]"]
        T3["Reshaped Tensor [2, 64, D]"]
        
        T1 --> PAR
        PAR --> T2
        T2 --> T3
    end
```
Sources: [flash_qla/utils/pack.py:38-49]()

## Chunk Bookkeeping and Indexing (index.py)

The `index.py` module manages the mapping between global token indices and their corresponding chunk positions within a variable-length batch.

### Tensor Caching
The `tensor_cache` decorator is used to avoid redundant computations of indices and offsets [flash_qla/utils/index.py:11-76](). It stores the output for the most recent set of input tensors. The cache is limited to a fixed size (default 4), and entries captured during CUDA graph execution are marked as static to prevent eviction [flash_qla/utils/index.py:15-16, 41-48, 62-73]().

### Indexing Functions

| Function | Purpose | Implementation |
| :--- | :--- | :--- |
| `prepare_lens` | Calculates individual sequence lengths from `cu_seqlens`. | `torch.diff(cu_seqlens)` [flash_qla/utils/index.py:80-81]() |
| `prepare_chunk_indices` | Generates a 2D tensor mapping: `[batch_idx, chunk_idx_in_batch]`. | `torch.arange` + `tilelang.cdiv` [flash_qla/utils/index.py:85-95]() |
| `prepare_chunk_offsets` | Computes starting chunk index for each sequence and total chunk count. | `torch.cumsum` of chunks per sequence [flash_qla/utils/index.py:99-107]() |

"Indexing Coordination"
```mermaid
graph LR
    subgraph "Input"
        CU["cu_seqlens"]
    end

    subgraph "Code Entity Space: index.py"
        PL["prepare_lens"]
        PCO["prepare_chunk_offsets"]
        PCI["prepare_chunk_indices"]
        TC["@tensor_cache"]
    end

    CU --> TC
    TC --> PL
    PL --> PCI
    CU --> PCO
```
Sources: [flash_qla/utils/index.py:11-107]()

## Mathematical Utilities (math.py)

The `math.py` module provides optimized implementations of standard mathematical operations used in the QLA attention mechanism, specifically for normalization.

### L2 Normalization
The `l2norm` function is used to normalize Query and Key tensors. It is implemented as a `torch.autograd.Function` to support efficient backpropagation [flash_qla/utils/math.py:75-101]().

*   **`l2norm_fwd_compiled`**: A `torch.compile` optimized version of the L2 norm calculation: $x \cdot \text{rsqrt}(\sum x^2 + \epsilon)$ [flash_qla/utils/math.py:10-20]().
*   **`l2norm_bwd_compiled`**: Optimized backward pass calculating gradients through the normalization [flash_qla/utils/math.py:39-51]().
*   **Dynamic Marking**: The implementation uses `torch._dynamo.mark_dynamic` on the flattened batch dimension to ensure the compiled graph is reusable across different sequence lengths [flash_qla/utils/math.py:31, 67-69]().

Sources: [flash_qla/utils/math.py:9-101]()

## Input Guard and Contiguity (contiguous.py)

The `contiguous.py` module provides the `input_guard` decorator, which ensures that all tensor arguments passed to a function are contiguous in memory and that the operation is executed on the correct CUDA device [flash_qla/utils/contiguous.py:10-41]().

*   **Contiguity**: It iterates through `args` and `kwargs`, calling `.contiguous()` on any `torch.Tensor` found [flash_qla/utils/contiguous.py:19-20]().
*   **Device Management**: It identifies the device of the first available input tensor and uses `torch.cuda.device(tensor.device.index)` to set the active device context [flash_qla/utils/contiguous.py:22-38]().

Sources: [flash_qla/utils/contiguous.py:10-41]()

---

# Page: Profiling Utilities

# Profiling Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_qla/utils/profiler.py](flash_qla/utils/profiler.py)

</details>



The `flash_qla` library provides a unified profiling utility designed to measure the performance of Gated Delta Rule kernels. This utility combines low-level kernel timing with high-level PyTorch operator profiling to provide a comprehensive breakdown of execution time across CPU and CUDA activities.

## Overview of `profile()`

The primary entry point for performance measurement is the `profile` function located in `flash_qla/utils/profiler.py` [flash_qla/utils/profiler.py:8-67](). This function serves two purposes:
1.  **Per-Kernel Breakdown**: It uses `torch.profiler` to capture individual CUDA kernel durations within a fused operator call. It implements a pattern-matching logic to group kernels belonging to a single iteration of the function call.
2.  **End-to-End Latency**: It uses `tilelang.profiler.do_bench` to obtain a stable, averaged measurement of the total execution time, which is used as the ground truth for speedup calculations in test scripts.

### Implementation Details

The function orchestrates a profiling session through a specific lifecycle of `wait`, `warmup`, and `active` steps [flash_qla/utils/profiler.py:14-14]().

| Component | Role | Source |
| :--- | :--- | :--- |
| `torch.profiler.profile` | Captures CPU and CUDA activities to identify specific kernel names and their device times. | [flash_qla/utils/profiler.py:9-15]() |
| `kernels_per_iter` Logic | Heuristic to identify how many CUDA kernels are launched per call to `func` by looking for repeating sequences of kernel names. | [flash_qla/utils/profiler.py:25-40]() |
| `tilelang.profiler.do_bench` | Provides a highly accurate total latency measurement by executing the function multiple times and applying statistical filtering. | [flash_qla/utils/profiler.py:64-66]() |

### Data Flow and Profiling Lifecycle

The following diagram illustrates how the `profile` function manages the transition between the PyTorch Profiler state and the TileLang benchmarking utility, including the kernel sequence detection logic.

**Profiling Execution Flow**
```mermaid
graph TD
    subgraph "torch.profiler Session"
        A["Start torch.profiler.profile"] --> B["Loop: wait + warmup + active"]
        B --> C["func(*inputs)"]
        C --> D["prof.step()"]
        D --> B
    end
    
    D --> E["Filter prof.events() for CUDA"]
    E --> F["Detect kernels_per_iter Pattern"]
    
    subgraph "Aggregation"
        F --> G["Iterate over cuda_events"]
        G --> H["Sum device_time * 1e-3 per unique kernel"]
    end
    
    subgraph "tilelang.profiler Benchmarking"
        H --> I["tilelang.profiler.do_bench"]
        I --> J["Execute func(*inputs) independently"]
    end
    
    J --> K["Return result dictionary"]
```
Sources: [flash_qla/utils/profiler.py:8-67]()

## Kernel Pattern Detection

A key feature of `profiler.py` is its ability to handle functions that launch multiple kernels (e.g., a forward pass launching `prepare_h`, `kkt_solve`, and `fused_fwd`). 

1.  **Event Collection**: The profiler extracts all events where `device_type` is CUDA and `device_time > 0` [flash_qla/utils/profiler.py:20-23]().
2.  **Pattern Matching**: It attempts to find the smallest number of kernels `n_kernels` such that the entire list of captured events consists of repeating chunks of that size [flash_qla/utils/profiler.py:26-36]().
3.  **Unique Key Generation**: If the same kernel name appears multiple times within one iteration, the profiler appends an index (e.g., `kernel_name#1`) to distinguish them [flash_qla/utils/profiler.py:51-56]().

## Integration with Testing and Benchmarking

The `profile()` utility is utilized by the test suite and standalone profiling scripts to generate performance reports.

1.  **Kernel Breakdown**: When `test_gdr_unit.py` or `profile_gdr.py` is run with profiling enabled, the utility captures the time spent in specific TileLang kernels.
2.  **Latency Comparison**: The `total` key returned by the dictionary [flash_qla/utils/profiler.py:64-66]() allows benchmarking scripts to compare the FlashQLA implementation against baseline implementations using the same statistical measurement method.

### Mapping Code Entities to Profiling Results

The dictionary returned by the profiler maps internal CUDA kernel symbols to their execution time in milliseconds.

**Profiler Output Mapping**
```mermaid
graph LR
    subgraph "Code Entity Space (TileLang Kernels)"
        F["fused_fwd_kernel"]
        K["kkt_solve_kernel"]
        P["prepare_h_kernel"]
    end

    subgraph "Profiler Dictionary (sums)"
        R["result['kernel_name']"]
        T["result['total']"]
    end

    F -- "extracted from prof.events()" --> R
    K -- "extracted from prof.events()" --> R
    P -- "extracted from prof.events()" --> R
    
    subgraph "External Utility"
        D["tilelang.profiler.do_bench"]
    end
    
    D -- "measures end-to-end latency" --> T
```
Sources: [flash_qla/utils/profiler.py:20-23](), [flash_qla/utils/profiler.py:61-66]()

### Function Signature and Parameters

The `profile` function accepts the following arguments:

*   `func`: The callable to profile (typically `chunk_gated_delta_rule` or its forward/backward variants) [flash_qla/utils/profiler.py:8-8]().
*   `inputs`: A tuple of tensors to be passed to the function [flash_qla/utils/profiler.py:8-8]().
*   `wait`: Number of initial iterations to ignore [flash_qla/utils/profiler.py:8-8]().
*   `warmup`: Number of iterations to allow the hardware to reach steady-state (e.g., clock speeds) [flash_qla/utils/profiler.py:8-8]().
*   `rep`: Number of iterations to record for averaging [flash_qla/utils/profiler.py:8-8]().

The final result is a dictionary where each key is a kernel name (or indexed name) and the value is the average time in milliseconds (`device_time * 1e-3`) [flash_qla/utils/profiler.py:61-67]().

Sources: [flash_qla/utils/profiler.py:1-67]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_function_signature.py](tests/test_function_signature.py)
- [tests/test_gdr_unit.py](tests/test_gdr_unit.py)
- [tests/test_sm120_backward_disabled.py](tests/test_sm120_backward_disabled.py)

</details>



The FlashQLA test suite is designed to ensure numerical parity between the highly optimized TileLang kernels (for Hopper SM90, Blackwell SM100, and Blackwell SM120) and a ground-truth PyTorch implementation. It validates the Gated Delta Rule operator across various configurations, including fixed and variable sequence lengths, and provides performance profiling against baseline implementations.

## Test Suite Structure

The testing infrastructure is centered around a unified runner in `tests/test_gdr_unit.py` that compares FlashQLA outputs against a reference implementation. The suite utilizes `pytest` markers to handle hardware-specific requirements for SM90, SM100, and SM120 GPUs [tests/conftest.py:4-37]().

### Core Components
*   **Reference Implementation**: A pure PyTorch implementation using `float64` for maximum precision, located in `tests/ref_gdr.py` [tests/ref_gdr.py:1-12]().
*   **Test Runner**: The main entry point `tests/test_gdr_unit.py` which orchestrates tensor generation via `_make_inputs` [tests/test_gdr_unit.py:88-189](), kernel execution, and accuracy verification.
*   **Static Validation**: `tests/test_function_signature.py` uses AST parsing to ensure the `backward` return count matches `forward` inputs without requiring a GPU [tests/test_function_signature.py:4-15]().
*   **Architecture-Specific Guards**: `tests/test_sm120_backward_disabled.py` verifies that SM120 (RTX 5090 / PRO 6000) correctly raises `NotImplementedError` when attempting backward passes, as SM120 currently supports forward-only mode [tests/test_sm120_backward_disabled.py:4-10]().

### Code Entity Map: Testing Pipeline
The following diagram illustrates how the test runner interacts with the various implementations to validate the operator.

"Testing Pipeline Architecture"
```mermaid
graph TD
    subgraph "Test Runner (test_gdr_unit.py)"
        Runner["test_gated_delta_rule"]
        Config["ALL_CONFIGS (CORE/DEVELOP/VARLEN/PRODUCT)"]
    end

    subgraph "Implementations"
        QLA_F["chunk_gated_delta_rule_fwd_qla"]
        QLA_B["chunk_gated_delta_rule_bwd_qla"]
        REF_F["chunk_gated_delta_rule_fwd_ref"]
        REF_B["chunk_gated_delta_rule_bwd_ref"]
    end

    subgraph "Validation Logic"
        Acc["_assert_relative (2% Tolerance)"]
        Sign["test_function_signature.py"]
        SM120Guard["test_sm120_backward_disabled.py"]
    end

    Config --> Runner
    Runner --> QLA_F
    Runner --> REF_F
    QLA_F --> Acc
    REF_F --> Acc
    QLA_F --> QLA_B
    REF_F --> REF_B
    QLA_B --> Acc
    REF_B --> Acc
    Sign -.-> QLA_B
    QLA_B -- "On SM120" --> SM120Guard
```
Sources: [tests/test_gdr_unit.py:13-19](), [tests/test_gdr_unit.py:192-205](), [tests/test_function_signature.py:43-66](), [tests/test_sm120_backward_disabled.py:115-138]()

## Numerical Accuracy Validation

FlashQLA validates results against the reference implementation in `tests/ref_gdr.py`. Because the optimized kernels use `bfloat16` and specific hardware features like TMA and TMEM, a strict bit-wise match is not expected. Instead, the suite enforces a **2% relative tolerance** (`RTOL = 0.02`) for both forward and backward passes [tests/test_gdr_unit.py:23-30]().

### Accuracy Targets
| Component | Reference Function | Validation Metric |
| :--- | :--- | :--- |
| **Gated Sum** | `torch_cumsum` | Max Absolute Error [tests/ref_gdr.py:50-74]() |
| **KKT Solve** | `torch_solve` | Max Absolute Error [tests/ref_gdr.py:115-140]() |
| **Full Fwd** | `torch_chunk_gdr_fwd` | Max Relative Error [tests/ref_gdr.py:185-230]() |
| **Full Bwd** | `torch_chunk_gdr_bwd` | Max Relative Error [tests/ref_gdr.py:240-280]() |

For details on the mathematical ground truth, see [Reference Implementation (ref_gdr.py)](#4.1).

Sources: [tests/ref_gdr.py:15-140](), [tests/test_gdr_unit.py:192-205]()

## Test Modes and Settings

The test suite supports several configuration categories defined in `tests/test_gdr_unit.py`. These ensure coverage from initial development to production-scale profiling.

### Configuration Categories
1.  **CORE_CONFIGS**: Basic functional tests covering standard and GQA head ratios [tests/test_gdr_unit.py:38-49]().
2.  **DEVELOP_CONFIGS**: Configurations with larger sequence lengths (32k) for development stability [tests/test_gdr_unit.py:51-55]().
3.  **VARLEN_CONFIGS**: Specifically tests variable-length sequence handling with diverse batch sizes and sequence lengths [tests/test_gdr_unit.py:57-64]().
4.  **PRODUCT_CONFIGS**: Large-scale configurations (16k sequence) with mixed segment lengths to simulate real-world production workloads [tests/test_gdr_unit.py:66-79]().

### Input Generation Logic
The `_make_inputs` helper handles complex state initialization, including:
*   **L2 Normalization**: Applies `l2norm` to Query and Key tensors [tests/test_gdr_unit.py:94-101]().
*   **Gate Processing**: Generates gates `g` and `beta` coefficients using `softplus` and `sigmoid` respectively [tests/test_gdr_unit.py:106-120]().
*   **Variable Length Packing**: Uses `flash_qla.utils.pack` to handle `cu_seqlens` based batching [tests/test_gdr_unit.py:161-166]().

"Input Preparation Flow"
```mermaid
graph LR
    subgraph "Tensor Initialization"
        RAND["torch.randn"]
        L2["l2norm(q, k)"]
    end

    subgraph "Logic Application"
        GATES["Gate Logic (g, beta)"]
        VLEN["pack(cu_seqlens)"]
    end

    subgraph "State Layout"
        REF_L["Reference Layout [B, H, K, V]"]
        QLA_L["QLA Layout (state_v_first)"]
    end

    RAND --> L2
    L2 --> GATES
    GATES --> VLEN
    VLEN --> REF_L
    REF_L --> QLA_L
```
Sources: [tests/test_gdr_unit.py:88-189](), [flash_qla/utils/pack.py:12-32]()

For details on CLI flags and CSV formats used in profiling, see [Test Runner and Settings](#4.2).

## Kernel Profiling Tool

Beyond unit tests, the repository includes a standalone profiling harness in `profile/profile_gdr.py`. This tool allows for side-by-side performance comparisons between FlashQLA and the `flash-linear-attention` (FLA) Triton kernels using `tilelang.profiler.do_bench`. It supports various CLI flags to toggle Context Parallelism (`--no-cp`), initial state usage (`--no-h0`), and data types (`--data-dtype`) [profile/profile_gdr.py:280-320]().

For details on the profiling harness, see [Kernel Profiling Tool (profile/profile_gdr.py)](#4.3).

---

# Page: Reference Implementation (ref_gdr.py)

# Reference Implementation (ref_gdr.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/ref_gdr.py](tests/ref_gdr.py)

</details>



The `tests/ref_gdr.py` module provides a pure-PyTorch reference implementation of the Gated Delta Rule (GDR) operator. It is designed to serve as the "ground truth" for numerical validation of the high-performance Hopper (SM90), Blackwell (SM100), and Blackwell (SM120) kernels. To ensure maximum precision and avoid cumulative rounding errors during verification, the reference implementation typically operates in `float64` within the test suite before comparing results against the optimized `bfloat16` or `float16` CUDA kernels with a 2% tolerance.

## Purpose and Scope

The reference implementation decomposes the complex fused Gated Delta Rule into discrete, readable PyTorch functions. These functions map directly to the mathematical stages of the algorithm:
1.  **Gate Pre-processing**: Local and global cumulative sums of the gating tensor.
2.  **KKT System Construction**: Building the attention-like matrix for the intra-chunk delta rule.
3.  **Linear System Solving**: Solving the triangular system to find the update coefficients.
4.  **State Recurrence**: Computing the inter-chunk hidden state evolution.

Sources: [tests/ref_gdr.py:1-12](), [tests/ref_gdr.py:186-212]()

## Key Reference Functions

The following table maps the mathematical operations of the Gated Delta Rule to their corresponding functions in `ref_gdr.py`.

| Function | Description | Corresponding Optimized Kernel |
| :--- | :--- | :--- |
| `torch_cumsum` | Computes chunk-local cumulative sums for gating, supporting both forward and reverse directions and variable-length sequences. | `chunk_local_cumsum` (in `flash_qla/ops/utils/`) |
| `torch_kkt_fwd` | Computes the intra-chunk KKT matrix using keys and gating factors. | `kkt_solve` (Phase 1) |
| `torch_solve` | Solves the linear system $(I + A)x = b$ using a triangular solver loop. | `kkt_solve` (Phase 2) |
| `torch_chunk_gdr_fwd` | Implements the inter-chunk state recurrence $H_n$ and computes $v_{new}$. | `fused_fwd` / `prepare_h` |
| `torch_l2norm_fwd` | Implements the L2 normalization for query/key tensors. | `l2norm` (in `flash_qla/utils/math.py`) |

Sources: [tests/ref_gdr.py:15-27](), [tests/ref_gdr.py:50-74](), [tests/ref_gdr.py:77-113](), [tests/ref_gdr.py:116-140](), [tests/ref_gdr.py:186-229]()

## Data Flow and Orchestration

The reference implementation mirrors the chunk-based processing logic of the optimized kernels but uses standard PyTorch operations like `torch.einsum` and utility helpers like `pad_and_reshape`.

### Forward Pass Logic Flow
The diagram below illustrates how data flows through the reference implementation functions to produce the final output and hidden states.

**Reference Forward Data Flow**
```mermaid
graph TD
    subgraph "Input Pre-processing"
        IN_K["k [B, T, Hk, K]"] --> UNPACK["unpack()"]
        IN_G["g [B, T, Hv]"] --> UNPACK
        UNPACK --> PAD["pad_and_reshape()"]
    end

    subgraph "KKT & Linear Solver"
        PAD --> KKT["torch_kkt_fwd()"]
        KKT --> SOLVE["torch_solve()"]
        SOLVE --> WU["torch_w_u_fwd()"]
    end

    subgraph "Recurrence & Output"
        WU --> RECUR["torch_chunk_gdr_fwd()"]
        RECUR --> STATE["Hidden State (h)"]
        RECUR --> VN["v_new"]
    end

    STATE --> FINAL["Final States"]
    VN --> FINAL
```
Sources: [tests/ref_gdr.py:77-113](), [tests/ref_gdr.py:116-140](), [tests/ref_gdr.py:143-183](), [tests/ref_gdr.py:186-229]()

## Implementation Details

### KKT System Construction (`torch_kkt_fwd`)
This function computes the interaction matrix within a chunk. It applies a decay mask derived from the gating tensor `g` to the key-key product.
*   **Decay Mask**: `torch.exp(g[:, :, :, None, :] - g[:, :, None, :, :])` is used to weight the interactions [tests/ref_gdr.py:103]().
*   **Broadcasting**: It handles Grouped Query Attention (GQA) by repeating key heads if `num_k_heads != num_v_heads` [tests/ref_gdr.py:92-93]().
*   **Causal Masking**: A upper triangular mask is applied to the decay mask to ensure causality [tests/ref_gdr.py:100-104]().

### Linear System Solver (`torch_solve`)
The reference implementation uses a standard iterative approach to solve the triangular system required by the Delta Rule:
1.  It negates the input and pads it to the `chunk_size` [tests/ref_gdr.py:125-127]().
2.  It iterates through the chunk, updating rows based on previous row results: `x[..., i, :i] = row + (row.unsqueeze(-1) * sub).sum(-2)` [tests/ref_gdr.py:129-132]().
3.  Finally, it adds an identity matrix to complete the solution [tests/ref_gdr.py:133]().

### Chunk Recurrence (`torch_chunk_gdr_fwd`)
This function manages the transition between chunks.
*   **Initial State**: Handles both zero-initialized states and provided `initial_state` [tests/ref_gdr.py:213-220]().
*   **State Update**: The hidden state `last_state` is updated for each chunk $i$ by multiplying with the exponential of the gate at the end of the chunk: `last_state * g[:, i, -1, :, None, None].exp()` [tests/ref_gdr.py:227]().
*   **Innovation**: The new information $v_{new}$ is computed as the difference between $u$ and the product of $w$ and the previous state [tests/ref_gdr.py:225]().

## Usage in Accuracy Checks

The `tests/test_gdr_unit.py` suite utilizes these functions to validate the TileLang kernels. The typical workflow is:
1.  Generate random input tensors in `float64`.
2.  Run the reference implementation to get `ref_out`, `ref_dq`, etc.
3.  Run the optimized `chunk_gated_delta_rule` operator (which dispatches to `ChunkGatedDeltaRuleFunction`).
4.  Compare results using `torch.allclose` with an absolute tolerance (`atol`) and relative tolerance (`rtol`) usually set around 2% for `bfloat16` comparisons against `float64` references.

**Entity Mapping: Reference vs. Optimized**
```mermaid
graph LR
    subgraph "Natural Language / Math"
        GDR_ALGO["Gated Delta Rule Algorithm"]
    end

    subgraph "tests/ref_gdr.py (Reference Space)"
        REF_F["torch_chunk_gdr_fwd"]
        REF_K["torch_kkt_fwd"]
        REF_S["torch_solve"]
    end

    subgraph "flash_qla/ops/ (Kernel Space)"
        KER_F["fused_fwd / prepare_h"]
        KER_K["kkt_solve"]
    end

    GDR_ALGO --> REF_F
    GDR_ALGO --> KER_F
    REF_K --> KER_K
    REF_S --> KER_K
    REF_F -- "Ground Truth" --> KER_F
```
Sources: [tests/ref_gdr.py:77-83](), [tests/ref_gdr.py:116-119](), [tests/ref_gdr.py:186-194]()

---

# Page: Test Runner and Settings

# Test Runner and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [profile/settings/develop.csv](profile/settings/develop.csv)
- [profile/settings/product.csv](profile/settings/product.csv)
- [profile/settings/profile.csv](profile/settings/profile.csv)
- [profile/settings/varlen.csv](profile/settings/varlen.csv)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_function_signature.py](tests/test_function_signature.py)
- [tests/test_gdr_unit.py](tests/test_gdr_unit.py)
- [tests/test_sm120_backward_disabled.py](tests/test_sm120_backward_disabled.py)

</details>



This page documents the test infrastructure for FlashQLA, specifically the `test_gdr_unit.py` script, its associated configuration files, and architecture-specific validation including the SM120 backward-disabled checks. The test runner is designed to validate numerical accuracy against a double-precision reference implementation and provide per-kernel performance profiling.

## CLI Interface and Settings Files

The test infrastructure utilizes four CSV files to define standardized test cases. These files specify `batch_size`, `num_tokens`, and whether the batch uses variable-length sequences (`varlen`).

*   **develop.csv**: A single large sequence (32k) for rapid development testing [profile/settings/develop.csv:1-4]().
*   **varlen.csv**: Tests diverse batch sizes and sequence lengths, including edge cases for padding [profile/settings/varlen.csv:1-7]().
*   **profile.csv**: Standardized sequence lengths (4k to 32k) for benchmarking per-kernel latency [profile/settings/profile.csv:1-5]().
*   **product.csv**: Real-world production traces containing complex `cu_seqlens` offsets to ensure robustness against fragmented batches [profile/settings/product.csv:1-9]().

**Sources:** [profile/settings/develop.csv:1-4](), [profile/settings/varlen.csv:1-7](), [profile/settings/profile.csv:1-5](), [profile/settings/product.csv:1-9]()

## Pytest Configuration

The test suite uses `pytest` with custom markers and architecture detection.

### Architecture Guarding
The `tests/conftest.py` file detects the GPU compute version using `tilelang.contrib.nvcc.get_target_compute_version()` to distinguish between **SM90 (Hopper)**, **SM100/103 (Blackwell)**, and **SM120 (Blackwell)** [tests/conftest.py:12-25](). Tests are skipped if the required hardware is not present via custom markers like `@pytest.mark.sm120` [tests/conftest.py:28-37]().

### Test Configs
`tests/test_gdr_unit.py` defines several parameter sets:
*   **CORE_CONFIGS**: Basic functional tests covering GQA (Grouped Query Attention) ratios and basic varlen [tests/test_gdr_unit.py:37-48]().
*   **DEVELOP_CONFIGS**: Longer sequences (32k) [tests/test_gdr_unit.py:50-54]().
*   **VARLEN_CONFIGS**: Diverse batch sizes and sequence lengths [tests/test_gdr_unit.py:56-63]().
*   **PRODUCT_CONFIGS**: Uniform and mixed segment lengths derived from production traces [tests/test_gdr_unit.py:65-78]().

**Sources:** [tests/conftest.py:1-37](), [tests/test_gdr_unit.py:37-81]()

## SWA Mask Generation

The test runner simulates Sliding Window Attention (SWA) by generating a mask that zeros out the gate tensor $g$ for a subset of heads. This validates that the kernels correctly handle zeroed gates, which effectively disables the "Delta Rule" update for those heads.

**Masking Logic Implementation:**
1.  A boolean mask is initialized based on the `SWA_RATIO` (typically 0.75) [tests/test_gdr_unit.py:228-229]().
2.  The mask is randomly permuted across heads [tests/test_gdr_unit.py:230-230]().
3.  The gate tensor $g$ is set to $0.0$ where the mask is false [tests/test_gdr_unit.py:231-231]().

**Sources:** [tests/test_gdr_unit.py:228-232]()

## Execution Flow and Data Flow

The following diagram illustrates the relationship between the Pytest configurations, the reference implementation, and the operator.

**Test Execution Pipeline**
```mermaid
graph TD
    subgraph "Input Configuration"
        A["Pytest Params (CORE_CONFIGS, etc)"] --> B["_make_inputs"]
    end

    subgraph "Tensor Preparation"
        B --> D["Random Tensor Init (q, k, v, g, beta)"]
        D --> E["SWA Masking Logic"]
        E --> F["Varlen Packing (flash_qla.utils.pack)"]
    end

    subgraph "Execution & Validation"
        F --> G["Reference (ref_gdr.py)"]
        F --> H["FlashQLA Operator"]
        G --> I["_assert_relative (RTOL=0.02)"]
        H --> I
    end

    subgraph "Hardware Dispatch"
        H --> K["SM90 (Hopper) Kernels"]
        H --> L["SM100 (Blackwell) Kernels"]
        H --> M["SM120 (Blackwell) FWD Only"]
    end
```
**Sources:** [tests/test_gdr_unit.py:87-189](), [tests/test_gdr_unit.py:192-205](), [tests/conftest.py:11-25]()

## SM120 Backward-Disabled Validation

On SM120 (e.g., RTX 5090), only the forward pass is supported. The file `tests/test_sm120_backward_disabled.py` contains specialized tests to ensure the system correctly prevents backward operations.

*   **Forward Success**: Verifies `chunk_gated_delta_rule_fwd_qla` still functions on SM120 [tests/test_sm120_backward_disabled.py:90-109]().
*   **Direct API Guard**: Ensures `chunk_gated_delta_rule_bwd_qla` raises `NotImplementedError` [tests/test_sm120_backward_disabled.py:115-139]().
*   **Autograd Guard**: Ensures `loss.backward()` through the PyTorch `Function` interface raises `NotImplementedError` [tests/test_sm120_backward_disabled.py:143-170]().
*   **CP Guard**: Ensures `intra_card_cp_preprocess_bwd` is also disabled [tests/test_sm120_backward_disabled.py:174-210]().

**Sources:** [tests/test_sm120_backward_disabled.py:1-210]()

## Static Signature Validation

The file `tests/test_function_signature.py` provides static checks for the PyTorch autograd `Function` signatures. This is critical because the unit tests often call `chunk_gated_delta_rule_fwd` and `chunk_gated_delta_rule_bwd` directly, bypassing the autograd path where PyTorch usually validates gradient counts.

The script uses the `ast` (Abstract Syntax Tree) module to:
1.  Parse `flash_qla/ops/gated_delta_rule/chunk/__init__.py` [tests/test_function_signature.py:22-26]().
2.  Count non-`ctx` arguments in `ChunkGatedDeltaRuleFunction.forward` [tests/test_function_signature.py:48-53]().
3.  Count the elements in the return tuple of `ChunkGatedDeltaRuleFunction.backward` [tests/test_function_signature.py:55-61]().
4.  Assert that the counts match to prevent runtime errors during real autograd usage [tests/test_function_signature.py:63-66]().

**Sources:** [tests/test_function_signature.py:1-71]()

## Accuracy Validation and Reporting

FlashQLA uses a 2% relative tolerance (`RTOL = 0.02`) compared to the double-precision reference implementation in `ref_gdr.py` [tests/test_gdr_unit.py:23](). The test runner also reports speedup relative to the reference implementation when profiling is enabled.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Validation Entities"
        test_unit["test_gdr_unit.py"]
        ref["ref_gdr.py"]
        qla_op["flash_qla.ops"]
        sm120_test["test_sm120_backward_disabled.py"]
    end

    subgraph "Logic Steps"
        assert_rel["_assert_relative"]
        fwd_call["chunk_gated_delta_rule_fwd"]
        bwd_call["chunk_gated_delta_rule_bwd"]
        guard_check["_assert_not_implemented_error"]
    end

    test_unit -- "calls ref" --> ref
    test_unit -- "calls qla" --> qla_op
    sm120_test -- "validates" --> bwd_call
    bwd_call -- "raises on SM120" --> guard_check
    qla_op -- "returns outputs" --> assert_rel
    ref -- "returns ground truth" --> assert_rel
    assert_rel -- "checks" --> fwd_call
    assert_rel -- "checks" --> bwd_call
```

**Sources:** [tests/test_gdr_unit.py:13-18](), [tests/test_gdr_unit.py:192-205](), [tests/test_sm120_backward_disabled.py:72-81]()

---

# Page: Kernel Profiling Tool (profile/profile_gdr.py)

# Kernel Profiling Tool (profile/profile_gdr.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/benchmark_results_pro6000.txt](benchmark/benchmark_results_pro6000.txt)
- [profile/profile_gdr.py](profile/profile_gdr.py)
- [profile/settings/develop.csv](profile/settings/develop.csv)
- [profile/settings/product.csv](profile/settings/product.csv)
- [profile/settings/profile.csv](profile/settings/profile.csv)
- [profile/settings/varlen.csv](profile/settings/varlen.csv)

</details>



The `profile/profile_gdr.py` script is a standalone performance analysis harness designed to compare the FlashQLA implementation against the baseline Flash Linear Attention (FLA) Triton kernels. It provides high-resolution timing data for both forward and backward passes, including per-kernel breakdowns (e.g., Fused GDR, Intra-Card CP, KKT Solve) using the `tilelang.profiler.do_bench` utility.

Sources: [profile/profile_gdr.py:4-19]()

## CLI Configuration and Flags

The tool is driven by command-line arguments that control the hardware utilization, data formats, and architectural optimizations.

| Flag | Description |
| :--- | :--- |
| `--set` | Selects the configuration CSV from `profile/settings/` (e.g., `develop`, `profile`, `varlen`, `product`). |
| `--skip-bwd` | Only profiles the forward pass. |
| `--no-cp` | Disables Intra-Card Context Parallelism (CP). |
| `--cp-cache` | Enables caching of CP-related tensors to reduce overhead. |
| `--state-v-first` | Uses the `[..., head_v, head_k]` layout for states instead of `[..., head_k, head_v]`. |
| `--no-h0` | Profiles without initial hidden states. |
| `--data-dtype` | Sets the tensor precision (e.g., `bfloat16`, `float16`). |

Sources: [profile/profile_gdr.py:10-18](), [profile/profile_gdr.py:236-258]()

## Profiling Workflow

The tool executes a side-by-side comparison between `fla.ops.gated_delta_rule` and `flash_qla`.

### Data Flow Diagram
The following diagram illustrates how the profiling tool orchestrates data between the two implementations and the benchmarking utility.

**Profiling Data Orchestration**
```mermaid
graph TD
    subgraph "Input_Generation"
        A["torch.randn (Q, K, V, G, Beta)"] --> B["l2norm(Q, K)"]
        B --> C["pack() if varlen"]
    end

    subgraph "Execution_Harness"
        C --> D["profile(chunk_gated_delta_rule_fwd_fla)"]
        C --> E["profile(chunk_gated_delta_rule_fwd_qla)"]
        D --> F["tilelang.profiler.do_bench"]
        E --> F
    end

    subgraph "Reporting"
        F --> G["Speedup Calculation"]
        G --> H["CSV/Stdout Results"]
    end
```
Sources: [profile/profile_gdr.py:79-116](), [profile/profile_gdr.py:187-197](), [flash_qla/utils/profiler.py:11-30]()

### Kernel Comparison Logic
The tool uses the `profile()` utility from `flash_qla.utils.profiler` to wrap the kernel calls. This utility leverages `tilelang.profiler.do_bench` to measure kernel latency accurately by flushing caches and performing multiple warm-up iterations.

*   **FLA Baseline**: Imports `chunk_gated_delta_rule_fwd` and `_bwd` from `fla.ops.gated_delta_rule.chunk` [profile/profile_gdr.py:38-43]().
*   **FlashQLA**: Imports corresponding functions from the `flash_qla` package [profile/profile_gdr.py:45-46]().

## Settings Configuration Files

The tool consumes CSV files located in `profile/settings/` to define the workloads (batch size, sequence length, head counts).

| File | Purpose | Key Characteristics |
| :--- | :--- | :--- |
| `develop.csv` | Rapid testing of standard head configurations. | Fixed `num_tokens=32768`, varies heads (4, 8, 16). |
| `profile.csv` | Scaling analysis across sequence lengths. | Varies `num_tokens` from 4096 to 32768. |
| `varlen.csv` | Variable-length sequence handling. | Mixes `batch_size` and `varlen=True` flags. |
| `product.csv` | Production-like workloads. | Uses complex `cu_seqlens` strings (e.g., `0-268-1139...`). |

Sources: [profile/settings/develop.csv:1-4](), [profile/settings/profile.csv:1-5](), [profile/settings/varlen.csv:1-7](), [profile/settings/product.csv:1-9]()

## Implementation Detail: `profile_gated_delta_rule`

The core logic resides in `profile_gated_delta_rule`, which handles tensor initialization, state layout transpositions, and SWA (Sliding Window Attention) mask generation.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "profile_gdr.py"
        PGR["profile_gated_delta_rule"]
        PGR --> PACK["flash_qla.utils.pack"]
        PGR --> L2N["flash_qla.utils.l2norm"]
    end

    subgraph "flash_qla.utils.profiler"
        PROF["profile()"]
        PROF --> TL_BENCH["tilelang.profiler.do_bench"]
    end

    PGR -- "wraps calls with" --> PROF
```

### Key Internal Steps:
1.  **State Preparation**: If `state_v_first` is enabled, the tool transposes `h0` and `dht` to `[..., head_dim_v, head_dim_k]` before passing them to the QLA kernels [profile/profile_gdr.py:119-126]().
2.  **SWA Masking**: Generates a boolean mask based on `swa_ratio` and applies it to the gate tensor `g` to simulate sparse gate updates [profile/profile_gdr.py:129-132]().
3.  **Varlen Handling**: Parses `cu_seqlens` from the CSV (if provided as a string) and uses the `pack` utility to concatenate sequences into a single 1D batch [profile/profile_gdr.py:135-172]().
4.  **Reporting**: Calculates the "Total Speedup" as `FLA_Total_Time / QLA_Total_Time` and prints a per-kernel breakdown including `fused_fwd`, `intra_card_cp`, and `kkt_solve` [profile/profile_gdr.py:210-227]().

Sources: [profile/profile_gdr.py:54-74](), [profile/profile_gdr.py:118-132](), [profile/profile_gdr.py:210-230]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/bench_gated_delta_rule.py](benchmark/bench_gated_delta_rule.py)
- [benchmark/benchmark_results_5090.txt](benchmark/benchmark_results_5090.txt)
- [benchmark/benchmark_results_GB200.txt](benchmark/benchmark_results_GB200.txt)
- [benchmark/benchmark_results_H200.txt](benchmark/benchmark_results_H200.txt)
- [benchmark/benchmark_results_pro6000.txt](benchmark/benchmark_results_pro6000.txt)
- [profile/profile_gdr.py](profile/profile_gdr.py)

</details>



This page provides an overview of the FlashQLA benchmark suite, covering the performance measurement methodology and high-level results for the Gated Delta Rule operator. The suite evaluates FlashQLA against industry-standard baselines across a variety of model configurations and sequence lengths typical of the Qwen3.5 family, including the latest Blackwell-based hardware (GB200, RTX 5090, and RTX PRO 6000).

FlashQLA consistently demonstrates significant performance improvements over baseline implementations, particularly in Tensor Parallel (TP) configurations where the number of heads per GPU is small but sequence lengths are large.

### Performance Overview

The benchmarking suite measures the execution time of both forward and backward passes (where supported by hardware). It compares FlashQLA against two primary baselines:
1.  **FLA (Flash Linear Attention)**: A high-quality implementation of linear attention operators.
2.  **FlashInfer**: A high-performance inference library for LLMs.

On NVIDIA H200 GPUs, FlashQLA achieves up to **5.16× speedup** over FlashInfer and **2.81× speedup** over FLA in forward pass scenarios for large-scale models like Qwen3.5-397B under TP8 configurations [benchmark/benchmark_results_H200.txt:11-11](). On the next-generation NVIDIA GB200 (Blackwell SM100) hardware, FlashQLA reaches up to **5.82× speedup** over FlashInfer and **3.95× speedup** over FLA [benchmark/benchmark_results_GB200.txt:11-11](). 

For Blackwell SM120 hardware (RTX 5090 and RTX PRO 6000), FlashQLA provides specialized forward-only kernels. On the RTX 5090, speedups reach **8.01× vs FlashInfer** and **2.26× vs FLA** for TP8 workloads [benchmark/benchmark_results_5090.txt:11-11](). On the RTX PRO 6000, speedups reach **6.31× vs FlashInfer** and **2.58× vs FLA** [benchmark/benchmark_results_pro6000.txt:11-11]().

### Benchmark Suite Structure

The benchmarking infrastructure is designed to simulate production workloads for the Qwen3.5 model family, ranging from 0.8B to 397B parameters [benchmark/bench_gated_delta_rule.py:72-82](). It utilizes `tilelang.profiler.do_bench` to ensure accurate CUDA timing by handling warmups and multiple repetitions [benchmark/bench_gated_delta_rule.py:321-321]().

#### System Components Association

The following diagram illustrates how the benchmarking script interacts with the core FlashQLA library and external baselines.

**Benchmarking Entity Map**
```mermaid
graph TD
    subgraph "Benchmark_Harness"
        B["bench_gated_delta_rule.py"]
        PC["prepare_tensors"]
        BF["bench_fwd"]
        BB["bench_bwd"]
    end

    subgraph "FlashQLA_Target"
        QLAF["qla_fwd"]
        QLAB["qla_bwd"]
    end

    subgraph "Baselines"
        FLAF["fla_fwd"]
        FLAB["fla_bwd"]
        FIF["fi_fwd"]
    end

    B --> PC
    B --> BF
    B --> BB
    BF --> QLAF
    BF --> FLAF
    BF --> FIF
    BB --> QLAB
    BB --> FLAB
    
    QLAF -- "calls" --> f1["chunk_gated_delta_rule_fwd"]
    QLAB -- "calls" --> f2["chunk_gated_delta_rule_bwd"]
    FIF -- "calls" --> f3["flashinfer.gdn_prefill"]
```
Sources: [benchmark/bench_gated_delta_rule.py:18-34](), [benchmark/bench_gated_delta_rule.py:250-255](), [benchmark/bench_gated_delta_rule.py:333-338]()

### Key Benchmarking Features

*   **Variable Length Support**: Benchmarks use `cu_seqlens` and random sequence length generation to handle batches with sequences of different lengths, reflecting real-world inference and training scenarios [benchmark/bench_gated_delta_rule.py:54-69]().
*   **SWA Masking**: The suite simulates Sliding Window Attention (SWA) by applying a ratio-based mask to the gate tensor `g`, ensuring the kernels are tested under representative sparsity patterns [benchmark/bench_gated_delta_rule.py:236-240]().
*   **TP Configuration Scaling**: Tests cover configurations from TP1 (full heads on one card) to TP8 (heads split across 8 cards), which is critical for understanding the operator's efficiency as the number of heads per GPU decreases [benchmark/bench_gated_delta_rule.py:72-80]().
*   **Hardware Specificity**: The suite distinguishes between SM90/SM100 (forward and backward) and SM120 (forward-only) capabilities [benchmark/benchmark_results_5090.txt:8-8]().

### Performance Data Flow

The benchmark script orchestrates data preparation and execution, then aggregates results into a comparative format.

**Data Flow in Performance Measurement**
```mermaid
graph LR
    subgraph "Data_Preparation"
        M["ModelConfig"] --> T["prepare_tensors"]
        S["SeqLenConfig"] --> T
    end

    subgraph "Execution_Profiling"
        T --> DB["tilelang.profiler.do_bench"]
        DB --> Q["qla_fwd/bwd"]
        DB --> F["fla_fwd/bwd"]
        DB --> FI["fi_fwd"]
    end

    subgraph "Reporting"
        Q --> R["Speedup_vs_Baselines"]
        F --> R
        FI --> R
    end
```
Sources: [benchmark/bench_gated_delta_rule.py:185-187](), [benchmark/bench_gated_delta_rule.py:321-321](), [benchmark/benchmark_results_H200.txt:9-11]()

---

### Detailed Documentation

For more specific information on the benchmarking process and the full dataset, refer to the following child pages:

#### [Benchmark Script (bench_gated_delta_rule.py)](#5.1)
Details the implementation of the benchmark harness in `benchmark/bench_gated_delta_rule.py`, including tensor preparation using `prepare_tensors` [benchmark/bench_gated_delta_rule.py:184-186](), the comparison logic for forward and backward passes, and the specific Qwen3.5 model configurations used for evaluation.

#### [Performance Results: H200, GB200, RTX 5090, and RTX PRO 6000](#5.2)
A comprehensive breakdown of performance metrics collected across multiple GPU architectures. This includes results for H200 [benchmark/benchmark_results_H200.txt:1-50](), GB200 [benchmark/benchmark_results_GB200.txt:1-50](), RTX 5090 [benchmark/benchmark_results_5090.txt:1-50](), and RTX PRO 6000 [benchmark/benchmark_results_pro6000.txt:1-50](). It covers speedup ratios, latency measurements for various sequence lengths (up to 256k), and the library versions (torch, fla, flashinfer, tilelang) used for each environment.

Sources: [benchmark/bench_gated_delta_rule.py:1-400](), [benchmark/benchmark_results_H200.txt:1-100](), [benchmark/benchmark_results_GB200.txt:1-100](), [benchmark/benchmark_results_5090.txt:1-100](), [benchmark/benchmark_results_pro6000.txt:1-100]()

---

# Page: Benchmark Script (bench_gated_delta_rule.py)

# Benchmark Script (bench_gated_delta_rule.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/bench_gated_delta_rule.py](benchmark/bench_gated_delta_rule.py)
- [benchmark/benchmark_results_GB200.txt](benchmark/benchmark_results_GB200.txt)
- [benchmark/benchmark_results_H200.txt](benchmark/benchmark_results_H200.txt)

</details>



The `benchmark/bench_gated_delta_rule.py` script is the primary performance evaluation harness for the FlashQLA operator. It facilitates high-fidelity latency measurements of the Gated Delta Rule kernels across a wide range of Qwen3.5 model configurations (from 0.8B to 397B parameters) and varying Tensor Parallel (TP) degrees. The script compares FlashQLA's performance against industry baselines: **Flash Linear Attention (FLA)** and **FlashInfer**.

## System Overview and Data Flow

The benchmark harness manages the lifecycle of a performance test: from environment discovery and tensor preparation to the execution of warm-up cycles and timed trials using the TileLang profiler.

### Benchmarking Workflow

The following diagram illustrates the data flow from model configuration to the final latency reporting.

**Figure 1: Benchmark Execution Pipeline**
```mermaid
graph TD
    subgraph "Initialization"
        A["ModelConfig / SeqLenConfig"] --> B["prepare_tensors()"]
        B --> C["SWA Masking"]
    end

    subgraph "Execution Harness"
        C --> D["bench_fwd() / bench_bwd()"]
        D --> E["tilelang.profiler.do_bench"]
    end

    subgraph "Baselines"
        E --> F["FlashQLA (qla_fwd/bwd)"]
        E --> G["FLA (fla_fwd/bwd)"]
        E --> H["FlashInfer (fi_fwd)"]
    end

    subgraph "Output"
        F & G & H --> I["Latency (ms)"]
        I --> J["Speedup Calculation"]
    end
```
Sources: [benchmark/bench_gated_delta_rule.py:41-122](), [benchmark/bench_gated_delta_rule.py:185-247](), [benchmark/bench_gated_delta_rule.py:250-280]()

## Key Components

### Model and Sequence Configurations
The script defines standardized configurations to reflect real-world Qwen3.5 deployments across different GPU architectures (Hopper SM90, Blackwell SM100/SM120):
*   **ModelConfig**: Captures the number of Query/Key heads (`h_qk`) and Value heads (`h_v`) for different TP levels [benchmark/bench_gated_delta_rule.py:41-46](). For example, a 397B model at TP8 uses 2 QK heads and 8 V heads [benchmark/bench_gated_delta_rule.py:73-73]().
*   **SeqLenConfig**: Defines both single-sequence and multi-sequence (variable length) batches [benchmark/bench_gated_delta_rule.py:48-51](). Multi-sequence tests use `cu_seqlens` to simulate real inference/training workloads (e.g., `28672+4096`) [benchmark/bench_gated_delta_rule.py:90-90]().

### Tensor Preparation (`prepare_tensors`)
This function initializes all necessary inputs on the GPU, ensuring they match the expected data types and normalization requirements:
*   **Normalization**: Applies `l2norm` to Query and Key tensors [benchmark/bench_gated_delta_rule.py:199-208]().
*   **Gating**: Pre-calculates `F.logsigmoid` for the gate tensor `g` [benchmark/bench_gated_delta_rule.py:212-217]().
*   **Variable Length**: Constructs `cu_seqlens` (cumulative sequence lengths) to handle non-padded batching [benchmark/bench_gated_delta_rule.py:193-196]().
*   **SWA Masking**: Implements Sliding Window Attention (SWA) ratio masking. It randomly selects a subset of heads (defined by `swa_ratio`, default 0.75) to receive gate values, while zeroing out others [benchmark/bench_gated_delta_rule.py:236-240]().

Sources: [benchmark/bench_gated_delta_rule.py:185-247](), [flash_qla/utils/math.py:10-14]()

## Benchmarking Logic

The script utilizes `tilelang.profiler.do_bench` for precise timing. This utility handles CUDA synchronization and multiple iterations to ensure statistical significance.

### Forward Pass Benchmarking (`bench_fwd`)
The `bench_fwd` function measures the latency of three implementations:
1.  **FlashQLA**: `qla_fwd` [benchmark/bench_gated_delta_rule.py:258-258]().
2.  **FLA**: `fla_fwd` [benchmark/bench_gated_delta_rule.py:265-265]().
3.  **FlashInfer**: `fi_fwd` (if available) [benchmark/bench_gated_delta_rule.py:273-273]().

### Backward Pass Benchmarking (`bench_bwd`)
The `bench_bwd` function evaluates the gradient computation:
1.  **FlashQLA**: `qla_bwd` [benchmark/bench_gated_delta_rule.py:291-291]().
2.  **FLA**: `fla_bwd` [benchmark/bench_gated_delta_rule.py:297-297]().

**Note**: On SM120 (Blackwell RTX 5090/PRO 6000), the backward pass is currently disabled and will raise a `NotImplementedError` if invoked [benchmark/benchmark_results_pro6000.txt:2-2]().

**Figure 2: Implementation Mapping (Natural Language to Code)**
| Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **FlashQLA FWD** | `qla_fwd` | [flash_qla/__init__.py:1-12]() |
| **FlashQLA BWD** | `qla_bwd` | [flash_qla/__init__.py:1-12]() |
| **FLA FWD** | `fla_fwd` | `fla.ops.gated_delta_rule.chunk` |
| **FlashInfer FWD** | `fi_fwd` | `flashinfer.gdn_prefill` |
| **L2 Norm** | `l2norm` | [flash_qla/utils/math.py:10-14]() |
| **Profiler** | `tilelang.profiler.do_bench` | `tilelang` |

Sources: [benchmark/bench_gated_delta_rule.py:18-37](), [benchmark/bench_gated_delta_rule.py:250-302]()

## Technical Implementation Details

### Variable Length Handling
The script supports true variable-length batching without padding by using `cu_seqlens`. The `generate_rand_seqlens` function creates synthetic workloads by randomly partitioning a total token count into a specified number of sequences [benchmark/bench_gated_delta_rule.py:54-69]().

### Hardware and Environment Reporting
Before running benchmarks, the script collects version information for `torch`, `fla`, `flashinfer`, and `tilelang` to ensure reproducibility [benchmark/bench_gated_delta_rule.py:135-182](). It also performs aggressive CUDA cleanup (`cleanup_cuda`) between runs to prevent memory fragmentation or Out-of-Memory (OOM) errors [benchmark/bench_gated_delta_rule.py:125-132]().

### SWA Masking Logic
```python
# From bench_gated_delta_rule.py
swa_ratio = 0.75
swa_mask = torch.zeros(h_v, dtype=torch.bool, device=device)
swa_mask[: math.ceil(swa_ratio * h_v)] = True
swa_mask = swa_mask[torch.randperm(h_v, device=device)]
g[:, :, ~swa_mask] = 0.0
```
This logic ensures that only 75% of the Value heads are active for the Gated Delta Rule, simulating the hybrid SWA/Linear Attention architecture of Qwen3.5 models [benchmark/bench_gated_delta_rule.py:236-240]().

### Performance Result Files
The repository includes pre-computed results for various hardware targets, which the benchmark script generates:
*   `benchmark_results_H200.txt`: Performance on Hopper SM90 [benchmark/benchmark_results_H200.txt:1-1]().
*   `benchmark_results_GB200.txt`: Performance on Blackwell SM100 [benchmark/benchmark_results_GB200.txt:1-1]().
*   `benchmark_results_5090.txt` / `benchmark_results_pro6000.txt`: Performance on Blackwell SM120 [benchmark/benchmark_results_GB200.txt:1-1]().

Sources: [benchmark/bench_gated_delta_rule.py:54-69](), [benchmark/bench_gated_delta_rule.py:135-182](), [benchmark/bench_gated_delta_rule.py:236-240](), [benchmark/benchmark_results_H200.txt:1-5](), [benchmark/benchmark_results_GB200.txt:1-5]()

---

# Page: Performance Results: H200, GB200, RTX 5090, and RTX PRO 6000

# Performance Results: H200, GB200, RTX 5090, and RTX PRO 6000

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/bench_gated_delta_rule.py](benchmark/bench_gated_delta_rule.py)
- [benchmark/benchmark_results_5090.txt](benchmark/benchmark_results_5090.txt)
- [benchmark/benchmark_results_GB200.txt](benchmark/benchmark_results_GB200.txt)
- [benchmark/benchmark_results_H200.txt](benchmark/benchmark_results_H200.txt)
- [benchmark/benchmark_results_pro6000.txt](benchmark/benchmark_results_pro6000.txt)
- [profile/profile_gdr.py](profile/profile_gdr.py)

</details>



The purpose of this page is to present and analyze the performance benchmarks of the FlashQLA operator across a range of NVIDIA architectures: H200 (Hopper, SM90), GB200 (Blackwell, SM100), and the Blackwell SM120 family (RTX 5090 and RTX PRO 6000). The data demonstrates significant speedups in forward-pass throughput and backward-pass scaling compared to industry-standard baselines (FlashInfer and FLA) across various Qwen3.5 model configurations.

## Environment and Methodology

The benchmarks were conducted using specific library versions and hardware environments to ensure reproducibility.

### Benchmark Hardware & Library Versions
| Component | H200 (SM90) | GB200 (SM100) | RTX 5090 (SM120) | PRO 6000 (SM120) |
| :--- | :--- | :--- | :--- | :--- |
| **PyTorch** | 2.9.1+cu128 | 2.9.1+cu130 | 2.12.1+cu130 | 2.12.1+cu130 |
| **TileLang** | 0.1.9 | 0.1.9 | 0.1.9 | 0.1.9 |
| **FLA** | 0.5.1 | 0.5.2 | 0.5.1 | 0.5.1 |
| **FlashInfer** | 0.6.13 | 0.6.14 | 0.6.14 | 0.6.14 |

Sources: [benchmark/benchmark_results_H200.txt:1-5](), [benchmark/benchmark_results_GB200.txt:1-5](), [benchmark/benchmark_results_5090.txt:1-5](), [benchmark/benchmark_results_pro6000.txt:1-5]()

### Benchmark Orchestration Logic

The benchmark results are generated by `bench_gated_delta_rule.py`, which initializes tensors, handles SWA (Sliding Window Attention) ratio masking, and executes the kernels via `tilelang.profiler.do_bench`. For SM120 (RTX 5090/PRO 6000), only forward passes are benchmarked as the architecture is forward-only.

```mermaid
graph TD
    subgraph "Benchmark Harness (bench_gated_delta_rule.py)"
        B_START["Start Benchmark"] --> B_PREP["prepare_tensors()"]
        B_PREP --> B_LOOP["Iterate Qwen3.5 Configs (TP1-TP8)"]
        B_LOOP --> B_FWD["bench_fwd()"]
        B_LOOP --> B_BWD["bench_bwd()"]
    end

    subgraph "Execution Pipeline"
        B_FWD --> TL_PROF["tilelang.profiler.do_bench"]
        TL_PROF --> FWD_DISP["chunk_gated_delta_rule_fwd"]
        FWD_DISP --> SM90_F["hopper/fused_fwd.py"]
        FWD_DISP --> SM100_F["blackwell/fused_fwd.py"]
        FWD_DISP --> SM120_F["blackwell_sm120/fused_fwd.py"]
    end

    subgraph "Baseline Comparison"
        B_FWD --> FLA_OP["fla.ops.gated_delta_rule"]
        B_FWD --> FI_OP["flashinfer.gated_delta_rule"]
    end
```
Sources: [benchmark/bench_gated_delta_rule.py:184-238](), [benchmark/benchmark_results_H200.txt:9-10](), [benchmark/benchmark_results_5090.txt:8-9]()

## Forward Pass Performance

FlashQLA demonstrates superior throughput in high-parallelism scenarios (TP8), where head counts are small. The fused kernel architecture significantly outperforms FlashInfer (FI) and FLA.

### Forward Speedup Comparison (397B/122B TP8, 32k Seqlen)

| GPU | flash_qla [fwd] | vs FLA | vs FlashInfer |
| :--- | :--- | :--- | :--- |
| **H200** | 0.320ms | 2.81x | 5.16x |
| **GB200** | 0.275ms | 3.95x | 5.82x |
| **RTX 5090** | 0.509ms | 2.26x | 8.01x |
| **RTX PRO 6000** | 0.452ms | 2.58x | 6.31x |

Sources: [benchmark/benchmark_results_H200.txt:11](), [benchmark/benchmark_results_GB200.txt:11](), [benchmark/benchmark_results_5090.txt:11](), [benchmark/benchmark_results_pro6000.txt:11]()

### Variable Length and Multi-Sequence Handling
FlashQLA maintains high efficiency in non-contiguous scenarios (e.g., `28672+4096` tokens).
*   **RTX 5090:** Achieves **2.15x** vs FLA on split sequences (28672+4096) [benchmark/benchmark_results_5090.txt:16]().
*   **GB200:** Achieves **3.63x** vs FLA on split sequences [benchmark/benchmark_results_GB200.txt:16]().

## Backward Pass Scaling

The backward pass benchmarks highlight the scalability of the fused chunk kernels. Note: SM120 (RTX 5090/PRO 6000) does not support backward passes.

### H200/GB200 Backward Scaling (35B TP1 Config)

| Seqlens | GPU | flash_qla [bwd] | Speedup vs FLA |
| :--- | :--- | :--- | :--- |
| 1x262144 | H200 | 15.01ms | **2.15x** |
| 1x262144 | GB200 | 12.83ms | **2.15x** |
| 1x131072 | H200 | 7.42ms | **2.17x** |
| 1x131072 | GB200 | 6.35ms | **2.17x** |

Sources: [benchmark/benchmark_results_H200.txt:232](), [benchmark/benchmark_results_GB200.txt:232]()

## Architectural Drivers of Performance

The performance gains are driven by specific hardware-software co-optimizations implemented in TileLang for SM90, SM100, and SM120.

### Code-to-Hardware Mapping

```mermaid
graph LR
    subgraph "Hardware Families"
        SM90["SM90 (Hopper)"]
        SM100["SM100 (Blackwell)"]
        SM120["SM120 (RTX 5090/6000)"]
    end

    subgraph "TileLang Entities"
        FWD_SM90["hopper/fused_fwd.py"]
        FWD_SM100["blackwell/fused_fwd.py"]
        FWD_SM120["blackwell_sm120/fused_fwd.py"]
        KKT_SOLVE["kkt_solve.py"]
        CP_CONTEXT["cp_context.py"]
    end

    subgraph "Optimization Features"
        TMA["TMA / Pipelining"]
        TCGEN05["tcgen05 / TMEM"]
        CP_PARA["Context Parallelism"]
    end

    SM90 --> FWD_SM90
    SM100 --> FWD_SM100
    SM120 --> FWD_SM120

    FWD_SM90 --> TMA
    FWD_SM100 --> TCGEN05
    FWD_SM120 --> TMA

    KKT_SOLVE --> FWD_SM90
    KKT_SOLVE --> FWD_SM100
    CP_CONTEXT --> CP_PARA
```

1.  **Fused KKT Solver:** The `kkt_solve` logic solves the gated linear system in a single fused pass, avoiding kernel launch overhead which is critical for low head-count TP8 configs.
2.  **Intra-Card Context Parallelism (CP):** Scaling to 256k sequence lengths is enabled by the `cp_context.py` logic, which partitions sequences to optimize L2 cache hits and minimize DRAM traffic.
3.  **Architectural Specialization:**
    *   **SM90/SM120:** Heavy reliance on **TMA (Tensor Memory Accelerator)** for overlapping data movement with compute.
    *   **SM100:** Utilizes **tcgen05** and **TMEM** for high-throughput Blackwell-specific matrix operations.

Sources: [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:1-50](), [benchmark/bench_gated_delta_rule.py:18-22](), [profile/profile_gdr.py:45-48]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [flash_qla/ops/gated_delta_rule/chunk/__init__.py](flash_qla/ops/gated_delta_rule/chunk/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/__init__.py](flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/__init__.py)
- [flash_qla/ops/gated_delta_rule/chunk/cp_context.py](flash_qla/ops/gated_delta_rule/chunk/cp_context.py)
- [flash_qla/utils/index.py](flash_qla/utils/index.py)
- [pytest.ini](pytest.ini)

</details>



This glossary defines technical terms, abbreviations, and domain-specific concepts used throughout the FlashQLA codebase. FlashQLA is a high-performance linear attention library specifically optimized for the **Gated Delta Rule (GDR)** on NVIDIA Hopper (SM90), Blackwell (SM100/SM103), and Blackwell Consumer/Server (SM120/SM121) architectures [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-27]().

## Core Concepts

### Gated Delta Rule (GDR)
A specific linear attention formulation used in Qwen models. It extends the standard linear attention by incorporating a data-dependent gating mechanism and a delta-rule update for the hidden state.
*   **Mathematical Representation**: $h_t = g_t h_{t-1} + \beta_t (v_t - h_{t-1} k_t) k_t^T$.
*   **Implementation**: The logic is split into fused kernels in `flash_qla/ops/gated_delta_rule/chunk/hopper/`, `flash_qla/ops/gated_delta_rule/chunk/blackwell/`, and `flash_qla/ops/gated_delta_rule/chunk/blackwell_sm120/` [flash_qla/ops/gated_delta_rule/chunk/__init__.py:11-25]().

### Chunked Prefill
An algorithmic optimization where the sequence is divided into fixed-size "chunks". This allows for matrix-matrix multiplications (GEMMs) within chunks and a recursive update between chunks, significantly increasing Tensor Core utilization compared to token-by-token processing.
*   **Chunk Sizes**: Hopper (SM90) and Blackwell (SM100) use a `CHUNK_SIZE` of 64 [flash_qla/ops/gated_delta_rule/chunk/__init__.py:14-19](), while Blackwell SM120 uses 32 [flash_qla/ops/gated_delta_rule/chunk/__init__.py:25-25]().

### Intra-Card Context Parallelism (CP)
A technique to improve GPU SM utilization by splitting a single long sequence into multiple sub-sequences that are processed in parallel on the same GPU. FlashQLA uses a latency model to determine the optimal `max_local_chunks` [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:63-72]().
*   **Implementation**: Managed by `intra_card_cp_preprocess` [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:148-180]().
*   **State Correction**: Since CP breaks sequential dependency, "warmup chunks" approximate the initial state of split segments. These are handled by `correct_initial_states` and `correct_terminal_states` [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:25-26]().

---

## Codebase Terminology

| Term | Definition | Code Location |
| :--- | :--- | :--- |
| `cu_seqlens` | Cumulative sequence lengths tensor used for handling variable-length batches (packed sequences) without padding. | [flash_qla/utils/index.py:85-93]() |
| `A` (KKT Solve) | The intermediate tensor representing the solved KKT system for the delta rule update, computed via `kkt_solve`. | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:53-58]() |
| `h0` | The initial hidden state of the linear attention recurrent cell, shape `[B, H, K, V]` or `[B, H, V, K]` depending on `state_v_first`. | [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:154-157]() |
| `dht` | The gradient of the final state, passed during the backward pass. | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:99-99]() |
| `Hg` vs `H` | `Hg` refers to the number of Query/Key heads, while `H` refers to the number of Value heads (used in Grouped Query Attention). | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:153-153]() |
| `state_v_first` | A boolean flag determining the layout of the hidden state tensor (Head x DV x DK vs Head x DK x DV). | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:45-45]() |
| `Forward-only` | A mode specific to SM120 (RTX 5090/Pro 6000) where the backward pass is not implemented and raises `NotImplementedError`. | [flash_qla/ops/gated_delta_rule/chunk/__init__.py:107-111]() |

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Forward Pass
The following diagram maps the high-level forward pass stages to specific Python functions and TileLang kernels.

```mermaid
graph TD
    subgraph "Python Orchestration"
        API["chunk_gated_delta_rule"] -- calls --> GDR_FN["ChunkGatedDeltaRuleFunction.forward"]
        GDR_FN -- calls --> FWD_WRAP["chunk_gated_delta_rule_fwd"]
        FWD_WRAP -- "1. Preprocess Gate" --> C_CSUM["chunk_local_cumsum"]
        FWD_WRAP -- "2. Solve Delta" --> KKT["kkt_solve"]
        FWD_WRAP -- "3. Parallelize" --> CP_PRE["intra_card_cp_preprocess"]
    end

    subgraph "Hardware Dispatch (SM90/100/120)"
        KKT -- "TL Kernel" --> TL_KKT["flash_qla.ops.gated_delta_rule.chunk.ARCH.kkt_solve"]
        FWD_WRAP -- "4. Main Compute" --> FWD_K["fused_gdr_fwd"]
        FWD_K -- "Dispatch" --> TL_FWD["flash_qla.ops.gated_delta_rule.chunk.ARCH.fused_gdr_fwd"]
    end

    subgraph "CP Logic"
        CP_PRE -- "State Correction" --> WARM["get_warmup_chunks"]
        CP_PRE -- "Final Correction" --> CORR["correct_initial_states"]
    end

    style TL_FWD stroke-width:4px
    style TL_KKT stroke-width:4px
```
**Sources**: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:10-88](), [flash_qla/ops/gated_delta_rule/chunk/__init__.py:162-201]()

### Data Flow: Intra-Card Context Parallelism (Backward)
This diagram associates the CP data flow with specific code entities used to manage sequence reordering and gradient propagation. Note: SM120 does not support this path.

```mermaid
graph LR
    subgraph "Input Space"
        DO["do (Gradient Output)"]
        DHT["dht (State Gradient)"]
        RAW_CU["raw_cu_seqlens"]
    end

    subgraph "Transformation Logic"
        CP_BWD_PRE["intra_card_cp_preprocess_bwd"]
        MAP_R2C["seq_map_r2c"]
    end

    subgraph "Gradient Recovery"
        F_BWD["fused_gdr_bwd"]
        DH0_REMAP["dh0[seq_map_r2c]"]
    end

    DO --> CP_BWD_PRE
    DHT --> CP_BWD_PRE
    RAW_CU --> CP_BWD_PRE
    CP_BWD_PRE --> MAP_R2C
    CP_BWD_PRE --> F_BWD
    F_BWD --> DH0_REMAP
    DH0_REMAP --> FINAL_DH0["dh0 (Corrected Gradient)"]

```
**Sources**: [flash_qla/ops/gated_delta_rule/chunk/__init__.py:117-159]()

---

## Hardware & Optimization Terms

### SM90, SM100, SM120
NVIDIA GPU architectures targeted by FlashQLA:
*   **SM90 (Hopper)**: H100/H200. Uses TMA and WGMMA [README.md:28-28]().
*   **SM100/SM103 (Blackwell)**: GB200. Features TMEM and tcgen05 for higher throughput [flash_qla/ops/gated_delta_rule/chunk/__init__.py:15-15]().
*   **SM120/SM121 (Blackwell)**: RTX 5090 and RTX PRO 6000. Supported in **forward-only** mode [flash_qla/ops/gated_delta_rule/chunk/__init__.py:20-25]().

### Warp-Specialization
A programming technique where different warps within a thread block are assigned different roles (Producers vs. Consumers). Producers handle data movement (TMA/TMEM), while Consumers handle computation (Tensor Cores).
*   **Implementation**: Utilized in the `fused_gdr_dh_ws` (Warp-Specialized) kernels for CP backward [flash_qla/ops/gated_delta_rule/chunk/__init__.py:13-18]().

### L2 Norm
A normalization step applied to Query (Q) and Key (K) tensors to stabilize linear attention training.
*   **Implementation**: Integrated into the autograd function via `l2norm_fwd` and `l2norm_bwd` [flash_qla/ops/gated_delta_rule/chunk/__init__.py:183-185]().

### Tensor Cache
A utility to avoid redundant computation of indexing tensors (like `cu_seqlens` or `chunk_offsets`) by caching results based on input tensor identities [flash_qla/utils/index.py:11-76]().

**Sources**:
- [flash_qla/ops/gated_delta_rule/chunk/__init__.py:1-201]()
- [flash_qla/ops/gated_delta_rule/chunk/cp_context.py:1-180]()
- [flash_qla/utils/index.py:1-107]()
- [README.md:1-138]()