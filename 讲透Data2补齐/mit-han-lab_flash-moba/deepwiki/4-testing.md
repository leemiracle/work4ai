<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/flash-moba · page 4 Testing · fetched 2026-11-22 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [csrc/flash_moba/flash_moba_api.cpp](csrc/flash_moba/flash_moba_api.cpp)

</details>



The FlashMoBA test suite, located in the `tests/` directory, ensures the numerical correctness and functional integrity of the sparse attention kernels, the Top-K selection logic, and supporting Triton-based operations. The suite compares the high-performance CUDA implementations against reference PyTorch implementations to ensure parity with standard attention mechanisms.

### Test Architecture

The testing framework utilizes `pytest` and leverages helper utilities to generate synthetic variable-length data and reference attention patterns.

#### Data Generation and Utilities
Common testing tasks, such as generating packed variable-length tensors and random padding masks, are centralized in `flash_moba/utils/testing.py`.
*   `generate_qkv`: Creates query, key, and value tensors with specified distributions and shapes [flash_moba/utils/testing.py:11-47]().
*   `generate_random_padding_mask`: Simulates real-world variable length scenarios by creating random sequences within a batch [flash_moba/utils/testing.py:50-77]().

#### Reference Implementations
Correctness is verified by comparing kernel outputs against `attention_moba_sparse_ref`, a pure PyTorch implementation of the Mixture-of-Blocks Attention algorithm. This reference follows the logic of partitioning sequences into blocks and applying the Top-K selection mask before the softmax operation.

### Component Testing Overview

The following diagram maps the natural language testing concepts to the specific code entities and files responsible for verifying them.

**Testing Logic Mapping**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Sparse Attention Correctness"]
        B["Top-K Selection Accuracy"]
        C["Varlen Sorting Integrity"]
        D["Triton Kernel Verification"]
    end

    subgraph "Code Entity Space"
        A --> E["tests/test_moba_attn.py"]
        E --> E1["flash_moba_attn_varlen_func"]
        
        B --> F["tests/test_fused_topk.py"]
        F --> F1["moba_fused_topk"]
        
        C --> G["tests/test_varlen_sort.py"]
        G --> G1["varlen_sort"]
        
        D --> H["tests/test_triton_mean_pool.py"]
        H --> H1["flash_topk_mean_pool"]
    end
    
    E1 -- "Ref Check" --> REF["attention_moba_sparse_ref"]
    F1 -- "Ref Check" --> TREF["moba_fused_topk_ref"]
```
**Sources:** [tests/test_moba_attn.py:1-50](), [tests/test_fused_topk.py:1-30](), [tests/test_varlen_sort.py:1-20](), [tests/test_triton_mean_pool.py:1-20]()

### Running Tests

Tests can be executed using standard `pytest` commands. Because many tests are parametrized across multiple head dimensions and data types, it is recommended to run them in parallel.

```bash
# Run all tests
pytest tests/

# Run a specific test module
pytest tests/test_moba_attn.py

# Run tests with a specific head dimension (e.g., 128)
pytest tests/test_moba_attn.py -k "headdim128"
```

### Sub-Module Details

The test suite is divided into two primary categories:

#### [Attention Correctness Tests](#4.1)
This module focuses on the `flash_moba_attn_varlen_func`. It verifies the sparse attention execution stage, covering:
*   **Head Dimensions:** 32, 64, 96, 128, 160, 192, 224, 256.
*   **Data Types:** `fp16` and `bf16`.
*   **Features:** Causal masking, MHA/MQA/GQA configurations, and ALiBi bias.
*   **Numerical Precision:** Validates that the CUDA kernel output matches the reference within specific tolerance thresholds.

For details, see [Attention Correctness Tests](#4.1).

#### [Top-K and Auxiliary Tests](#4.2)
This module covers the "Pattern Discovery" phase and supporting kernels:
*   **Fused Top-K:** Verifies `moba_fused_topk` correctly identifies the highest-scoring blocks compared to a standard `torch.topk` approach.
*   **Variable-Length Sort:** Validates the `varlen_sort` utility which handles sequence-aware sorting for the Top-K indices.
*   **Triton Mean Pool:** Ensures the `flash_topk_mean_pool` kernel correctly compresses key blocks into representatives.

For details, see [Top-K and Auxiliary Tests](#4.2).

**Sources:** [tests/test_moba_attn.py:53-150](), [tests/test_fused_topk.py:34-80](), [flash_moba/flash_moba_interface.py:122-166]()

---

