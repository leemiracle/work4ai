<!-- source: DeepWiki mcp.deepwiki.com · repo linkedin/Liger-Kernel · page 8 Testing and Quality Assurance · fetched 2026-11-17 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [dev/fmt-requirements.txt](dev/fmt-requirements.txt)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [src/liger_kernel/transformers/__init__.py](src/liger_kernel/transformers/__init__.py)
- [src/liger_kernel/transformers/monkey_patch.py](src/liger_kernel/transformers/monkey_patch.py)
- [test/convergence/bf16/test_mini_models.py](test/convergence/bf16/test_mini_models.py)
- [test/convergence/bf16/test_mini_models_multimodal.py](test/convergence/bf16/test_mini_models_multimodal.py)
- [test/convergence/bf16/test_mini_models_with_logits.py](test/convergence/bf16/test_mini_models_with_logits.py)
- [test/convergence/fp32/test_mini_models.py](test/convergence/fp32/test_mini_models.py)
- [test/convergence/fp32/test_mini_models_multimodal.py](test/convergence/fp32/test_mini_models_multimodal.py)
- [test/convergence/fp32/test_mini_models_with_logits.py](test/convergence/fp32/test_mini_models_with_logits.py)
- [test/transformers/test_monkey_patch.py](test/transformers/test_monkey_patch.py)
- [test/utils.py](test/utils.py)

</details>



This page documents the comprehensive testing strategy in Liger-Kernel that ensures correctness and performance of optimized implementations. The testing framework validates that Liger kernels maintain mathematical equivalence to reference implementations across multiple precisions (FP32, BF16) while delivering significant performance improvements.

## Overview

Liger-Kernel employs a three-tier quality assurance strategy to ensure correctness and performance:

1.  **Unit Testing**: Validates individual kernel correctness against PyTorch reference implementations using `pytest`.
2.  **Convergence Testing**: Verifies end-to-end training behavior using `MiniModelConfig` [test/utils.py:65]() instances in FP32 and BF16 precision.
3.  **Performance Benchmarking**: Measures speed and memory metrics via `triton.testing.do_bench` on H100 GPUs.

**Testing Architecture Overview**

```mermaid
graph TB
    subgraph "Unit Tests"
        TestTransformers["test/transformers/<br/>test_cross_entropy.py<br/>test_rms_norm.py<br/>test_rope.py<br/>test_swiglu.py"]
        TestChunkedLoss["test/chunked_loss/<br/>test_dpo_loss.py<br/>test_orpo_loss.py<br/>test_fused_linear_cross_entropy.py"]
    end
    
    subgraph "Convergence Tests"
        TestFP32["test/convergence/fp32/<br/>test_mini_models.py<br/>test_mini_models_with_logits.py<br/>test_mini_models_multimodal.py"]
        TestBF16["test/convergence/bf16/<br/>test_mini_models.py<br/>test_mini_models_with_logits.py<br/>test_mini_models_multimodal.py"]
    end
    
    subgraph "Benchmarks"
        BenchmarkScripts["benchmark/scripts/<br/>benchmark_cross_entropy.py<br/>benchmark_fused_linear_cross_entropy.py<br/>benchmark_rms_norm.py"]
        BenchmarkData["benchmark/data/<br/>all_benchmark_data.csv"]
    end
    
    subgraph "Test Utilities (test/utils.py)"
        AssertVerbose["assert_verbose_allclose(tensor1, tensor2, rtol, atol)"]
        SetSeed["set_seed(seed=42)"]
        MiniModelConfig["@dataclass MiniModelConfig"]
        HFAlignmentLoss["class HFAlignmentLoss"]
        SimpleCollate["simple_collate_fn(data)"]
        MultimodalCollate["multimodal_collate_fn(data)"]
    end
    
    subgraph "CI Platforms"
        ModalTests["dev/modal/tests.py<br/>@app.function(gpu='H100!')"]
        AMDCI[".github/workflows/amd-ci.yml<br/>linux-mi300-gpu-1"]
        IntelCI[".github/workflows/intel-ci.yml<br/>linux-max1550-pvc-8"]
    end
    
    TestTransformers -->|"uses"| AssertVerbose
    TestTransformers -->|"uses"| SetSeed
    TestChunkedLoss -->|"uses"| HFAlignmentLoss
    
    TestFP32 -->|"uses"| MiniModelConfig
    TestFP32 -->|"uses"| SimpleCollate
    TestBF16 -->|"uses"| MiniModelConfig
    TestBF16 -->|"uses"| MultimodalCollate
    
    BenchmarkScripts -->|"writes to"| BenchmarkData
    
    ModalTests -->|"runs"| TestTransformers
    ModalTests -->|"runs"| TestFP32
    ModalTests -->|"runs"| BenchmarkScripts
    
    AMDCI -->|"runs"| TestTransformers
    IntelCI -->|"runs"| TestTransformers
```

Sources:
- [test/utils.py:1-214]()
- [test/transformers/test_monkey_patch.py:1-260]()
- [test/convergence/bf16/test_mini_models.py:1-112]()
- [Makefile:1-75]()

## Test Infrastructure

The testing infrastructure in [test/utils.py]() provides core utilities for validating kernel correctness and managing test configurations across unit and convergence tests.

For details, see [Test Infrastructure](#8.1).

### Core Test Utilities

**Tensor Comparison: `assert_verbose_allclose`**

The `assert_verbose_allclose` function [test/utils.py:148-208]() validates tensor equivalence with detailed mismatch reporting, including NaN and infinity checks [test/utils.py:176-188]().

**Reproducibility: `set_seed`**

The `set_seed` function [test/utils.py:93-123]() ensures deterministic test execution across Python, NumPy, and PyTorch (including CUDA, XPU, and NPU backends).

### MiniModelConfig Dataclass

The `MiniModelConfig` dataclass [test/utils.py:65]() (implied structure in usage) manages test configurations, linking patching functions (e.g., `apply_liger_kernel_to_llama`) with their respective revert functions (e.g., `revert_liger_kernel_to_llama`) [test/convergence/fp32/test_mini_models.py:84-85]().

### Test Organization

The test suite is organized into directories serving specific validation purposes:
- `test/transformers/`: Unit tests for individual kernels [test/transformers/test_monkey_patch.py]().
- `test/convergence/`: End-to-end training validation in FP32 and BF16 [test/convergence/fp32/test_mini_models.py]().
- `test/chunked_loss/`: Specialized tests for memory-efficient loss functions.

Sources:
- [test/utils.py:93-208]()
- [test/convergence/fp32/test_mini_models.py:27-108]()
- [pyproject.toml:22-29]()

## Convergence Testing

Convergence tests verify that models using Liger kernels train identically to reference HuggingFace implementations. Tests run in both FP32 and BF16 precision to validate numerical stability.

For details, see [Convergence Testing](#8.2).

### Mini-Model Methodology

Liger-Kernel uses scaled-down model configurations (MiniModels) to allow for fast yet comprehensive training validation. This includes support for:
- **Text Models**: Llama, Mistral, Mixtral, Qwen2, Phi3, etc. [test/convergence/fp32/test_mini_models.py:12-25]().
- **Multimodal Models**: Llava, Qwen2-VL, Mllama, InternVL, etc. [test/convergence/fp32/test_mini_models_multimodal.py:16-30]().

### Validation Targets
- **Forward Pass**: Equivalence of loss and logits [test/utils.py:138-145]().
- **Backward Pass**: Equivalence of parameter gradients [test/convergence/fp32/test_mini_models.py:69]().
- **Precision**: Validated at FP32 [test/convergence/fp32/test_mini_models.py]() and BF16 [test/convergence/bf16/test_mini_models.py]().

Sources:
- [test/convergence/fp32/test_mini_models.py:1-108]()
- [test/convergence/bf16/test_mini_models.py:1-112]()
- [test/convergence/fp32/test_mini_models_multimodal.py:1-60]()

## Performance Benchmarking

Performance benchmarks quantify speed and memory improvements. Benchmarks typically run on high-end GPUs (like H100) to track performance across commits.

For details, see [Performance Benchmarking](#8.3).

### Benchmarking Methodology
- **Speed**: Uses `triton.testing.do_bench` to measure execution time (forward, backward, and full passes).
- **Memory**: Measures peak GPU memory usage using `torch.cuda.max_memory_allocated()`.
- **Comparison**: Directly compares Liger implementations against standard HuggingFace or PyTorch implementations [README.md:78-80]().

### Visualization and Reporting
Results are collected into `all_benchmark_data.csv` and can be visualized using scripts to generate performance line plots. Automated benchmarks are integrated into the CI pipeline via Modal [dev/modal/tests.py]().

Sources:
- [README.md:71-92]()
- [setup.py:48-62]()
- [Makefile:39-54]()

---

