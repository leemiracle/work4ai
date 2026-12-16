<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Block-Sparse-Attention · page 6 Testing · fetched 2026-11-24 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [block_sparse_tests/fwd/test_correctness/utils.py](block_sparse_tests/fwd/test_correctness/utils.py)
- [block_sparse_tests/fwd_bwd/test_correctness/utils.py](block_sparse_tests/fwd_bwd/test_correctness/utils.py)

</details>



The Block-Sparse-Attention library includes a comprehensive test infrastructure designed to ensure numerical correctness against reference implementations and to evaluate performance gains across various GPU architectures. The infrastructure is divided into two primary categories: correctness verification and performance benchmarking.

### Testing Infrastructure Overview

The testing suite validates the library's ability to handle complex attention patterns, including block-sparse, streaming, and mixed-pattern attention. It utilizes specialized utilities to generate synthetic data and masks that mimic real-world Large Language Model (LLM) workloads.

Testing Logic Relationship
```mermaid
graph TD
    subgraph "Testing Infrastructure"
        A["Test Suite Runner"] --> B["Correctness Verification"]
        A --> C["Performance Benchmarking"]
    end

    subgraph "Correctness Verification Entities"
        B --> D["attention_blocksparse_ref"]
        D --> E["modified_check"]
        B --> F["Mask Generation Utilities"]
    end

    subgraph "Performance Benchmarking Entities"
        C --> G["profile_blocksparse_fwd"]
        C --> H["profile_block_streaming_fwd_bwd"]
        G --> I["Efficiency & Speedup Metrics"]
    end

    F --> J["generate_base_sparsity_mask"]
    F --> K["generate_streaming_mask"]
```
**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:1-26](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:1-26]()

---

### 6.1 Correctness Tests

The correctness testing framework ensures that the optimized CUDA kernels produce results mathematically equivalent to standard attention mechanisms when masked. 

Key components include:
*   **Reference Implementation**: The `attention_blocksparse_ref` function serves as the ground truth, implementing the attention logic in high-level PyTorch.
*   **Data Preparation**: The `generate_qkv` utility handles the conversion between padded and unpadded (varlen) tensor formats [block_sparse_tests/fwd/test_correctness/utils.py:91-118]().
*   **Masking Utilities**: Functions like `construct_local_mask` [block_sparse_tests/fwd/test_correctness/utils.py:28-55]() and `construct_exact_streaming_mask` [block_sparse_tests/fwd/test_correctness/utils.py:57-89]() generate the boolean masks used to verify the `base_blockmask` logic.
*   **Numerical Comparison**: The `modified_check` function performs element-wise comparisons with specific tolerances for `fp16` and `bf16` data types.

For details, see [Correctness Tests](#6.1).

**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:28-118](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:28-118]()

---

### 6.2 Performance Benchmarks

The performance suite benchmarks the efficiency of the block-sparse kernels against standard baselines, primarily `flash_attn_varlen_func`.

Key features include:
*   **Throughput Profiling**: Functions like `profile_blocksparse_fwd` and `profile_block_streaming_fwd_bwd` measure execution time and calculate TFLOPS.
*   **Sparsity Analysis**: The suite uses `get_sparsity_list` to evaluate performance across different density levels, demonstrating how the library scales as attention becomes sparser.
*   **Metric Reporting**: Results are aggregated into JSON and Excel formats, providing clear "Speedup" metrics that compare the custom block-sparse implementation to dense FlashAttention.

For details, see [Performance Benchmarks](#6.2).

**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:8-9](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:8-9]()

---

### Data Flow in Verification

The following diagram illustrates how the test utilities bridge the gap between high-level Python tensors and the internal block-sparse representations.

Verification Data Flow
```mermaid
graph LR
    subgraph "Natural Language Space (Input)"
        QKV["Raw Q, K, V Tensors"]
        PM["Padding Masks"]
    end

    subgraph "Code Entity Space (Processing)"
        G_QKV["generate_qkv"]
        C_LM["construct_local_mask"]
        P_MM["prepare_mixed_mask"]
    end

    subgraph "Verification"
        REF["attention_blocksparse_ref"]
        KERNEL["block_sparse_attn_func"]
        COMP["modified_check"]
    end

    QKV --> G_QKV
    PM --> G_QKV
    G_QKV --> KERNEL
    G_QKV --> REF
    C_LM --> P_MM
    P_MM --> KERNEL
    REF --> COMP
    KERNEL --> COMP
```
**Sources:** [block_sparse_tests/fwd/test_correctness/utils.py:28-118](), [block_sparse_tests/fwd_bwd/test_correctness/utils.py:28-118]()

---

