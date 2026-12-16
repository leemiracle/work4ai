<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MSA · page 4 Testing and Validation · fetched 2026-12-14 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/fmha_sm100/cute/pytest.ini](python/fmha_sm100/cute/pytest.ini)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_proxy_kv_e2e.py](tests/integration/test_proxy_kv_e2e.py)
- [tests/regression/test_correctness.py](tests/regression/test_correctness.py)
- [tests/regression/test_sparse_attn.py](tests/regression/test_sparse_attn.py)
- [tests/smoke/test_proxy_kv_smoke.py](tests/smoke/test_proxy_kv_smoke.py)

</details>



This page provides an overview of the MiniMax Sparse Attention (MSA) test infrastructure. The codebase utilizes a multi-tiered testing strategy comprising smoke tests for rapid verification, integration tests for end-to-end (E2E) pipeline validation, and regression suites for deep correctness checking of the JIT-compiled kernels.

## Test Infrastructure Overview

The MSA test suite is designed to validate the two primary execution stacks: the **csrc JIT stack** (dense FMHA and Top-K selection) and the **CuTe-DSL stack** (block-sparse kernels). Testing is coordinated via PyTorch-based reference implementations that verify numerical accuracy using cosine similarity and multiset comparisons.

### System Architecture for Testing

The following diagram illustrates how the test suites interact with the codebase entities to validate the system.

**Test-to-Code Mapping**
```mermaid
graph TD
    subgraph "Test Suites"
        SMOKE["Smoke Tests"]
        INT["Integration Tests"]
        REG["Regression Tests"]
        CUTE_TEST["CuTe-DSL Tests"]
    end

    subgraph "Code Entrypoints"
        FMHA_PLAN["fmha_sm100_plan"]
        FMHA_EXEC["fmha_sm100"]
        TOPK["sparse_topk_select"]
        SPARSE_FUNC["sparse_atten_func"]
        ADAPTER["sparse_fmha_adapter.py"]
    end

    SMOKE -->|Validates| FMHA_EXEC
    INT -->|Validates| ADAPTER
    REG -->|Stress Tests| FMHA_PLAN
    CUTE_TEST -->|Validates| SPARSE_FUNC
    
    ADAPTER --> FMHA_EXEC
    ADAPTER --> TOPK
```
**Sources:** [tests/smoke/test_proxy_kv_smoke.py:29-30](), [tests/integration/test_proxy_kv_e2e.py:44-45](), [tests/regression/test_sparse_attn.py:16-17]()

---

## Integration and Smoke Tests

Integration tests focus on the **Two-Stage Proxy Pipeline**. This pipeline is a critical feature of MSA where a "proxy" MQA-compressed KV cache is used to generate scores, followed by a Top-K selection to attend to a "real" GQA KV cache.

### Two-Stage Pipeline Validation
The integration suite verifies the following lifecycle:
1.  **Dense Pass**: `fmha_sm100` computes `max_score` on proxy KV cache [tests/integration/test_proxy_kv_e2e.py:8-10]().
2.  **Selection**: `sparse_topk_select` picks the best blocks [tests/integration/test_proxy_kv_e2e.py:12-14]().
3.  **Sparse Pass**: `fmha_sm100` executes the sparse attention using selected indices [tests/integration/test_proxy_kv_e2e.py:16-18]().

### Key Verification Metrics
*   **Multiset Verification**: The function `verify_topk_selection` ensures that the indices picked by the CUDA kernel match the score multiset produced by `torch.topk` [tests/integration/test_proxy_kv_e2e.py:77-116]().
*   **Cosine Similarity**: The final output `o` is compared against a PyTorch reference (`sparse_ref_real_kv`) with a default threshold of 0.999 [tests/integration/test_proxy_kv_e2e.py:56-74]().

For details, see [Integration and Smoke Tests](#4.1).

**Sources:** [tests/integration/test_proxy_kv_e2e.py:4-36](), [tests/smoke/test_proxy_kv_smoke.py:4-21]()

---

## Regression and CuTe-DSL Tests

The regression suite provides exhaustive coverage of kernel variants, including edge cases like extreme GQA ratios, heavy padding, and Split-KV configurations.

### Correctness Testing
The `test_correctness.py` script uses PyTorch Scaled Dot Product Attention (SDPA) as a reference [tests/regression/test_correctness.py:33-40](). It validates:
*   **Dense/Paged FMHA**: Standard attention paths across various tile sizes.
*   **Max-Score Accuracy**: Compares the `max_score` output against a CPU/PyTorch reference `ref_tile_max_score` [tests/regression/test_correctness.py:123-163]().

### CuTe-DSL and Sparse Regression
The `test_sparse_attn.py` script specifically targets the sparse paths. It handles:
*   **Varlen Batches**: Testing sequences with different `qo_lens` and `kv_lens` [tests/regression/test_sparse_attn.py:106-120]().
*   **Shuffled Pages**: Validating that the Paged KV mechanism correctly handles non-contiguous memory [tests/regression/test_sparse_attn.py:164-166]().

### Data Flow for Correctness
```mermaid
graph LR
    subgraph "Natural Language Space"
        REF["Reference Implementation"]
        KERNEL["MSA JIT Kernel"]
        COMPARE["Numerical Comparison"]
    end

    subgraph "Code Entity Space"
        SDPA["torch.nn.functional.scaled_dot_product_attention"]
        EXEC["fmha_sm100"]
        CHECK["check_maxscore"]
    end

    REF --- SDPA
    KERNEL --- EXEC
    COMPARE --- CHECK

    SDPA -->|Ref Tensor| CHECK
    EXEC -->|Kernel Output| CHECK
```
**Sources:** [tests/regression/test_correctness.py:33-94](), [tests/regression/test_correctness.py:110-120](), [tests/regression/test_correctness.py:167-182]()

For details, see [Regression Tests and CuTe-DSL Tests](#4.2).

**Sources:** [tests/regression/test_correctness.py:5-11](), [tests/regression/test_sparse_attn.py:4-8]()

---

