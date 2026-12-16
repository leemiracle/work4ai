<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/FlashQLA · page 4 Testing and Validation · fetched 2026-11-18 -->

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

