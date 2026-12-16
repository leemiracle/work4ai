<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/BitNet · page 5 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/README.md](src/README.md)
- [utils/test_gemm_kernel.sh](utils/test_gemm_kernel.sh)
- [utils/tune_gemm_config.py](utils/tune_gemm_config.py)

</details>



## Purpose and scope

This page is a high-level entry point for advanced BitNet.cpp workflows: tuning GEMM performance, changing kernel configuration, handling manual model conversion, and quantizing embeddings. It links to focused guides rather than documenting each procedure in depth. The CPU inference optimization notes describe configurable tiling and parallelism, I2_S GEMM/GEMV, and embedding quantization as related optimization areas. [src/README.md:3-17]()

Sources: [src/README.md:3-17]()

## Advanced workflow map

The advanced topics connect configuration choices to measurement and model preparation: tune kernel settings for the target workload, benchmark the resulting kernel, and consider embedding quantization as a separate memory and performance trade-off. [src/README.md:13-17] [utils/tune_gemm_config.py:37-64] [utils/test_gemm_kernel.sh:1-3]()

**Diagram: Advanced usage concepts and code entities**

```mermaid
flowchart LR
    Tuning["Performance tuning"] --> GemmTuner["GemmTuner"]
    GemmTuner --> Config["include/gemm-config.h"]
    Config --> Kernel["ggml_gemm_i2_i8_s"]
    Kernel --> Bench["test_gemm_kernel.sh"]
    Conversion["Manual model conversion"] --> ConversionGuide["Manual Model Conversion"]
    Embeddings["Embedding quantization"] --> Q6K["Q6_K"]
    Q6K --> Setup["setup_env.py --quant-embd"]
```

Sources: [utils/tune_gemm_config.py:18-24] [utils/test_gemm_kernel.sh:1-3] [utils/test_gemm_kernel.sh:130-173] [src/README.md:23-45]()

**Diagram: Natural-language goals mapped to implementation entities**

```mermaid
flowchart TD
    GoalTune["Find throughput configuration"] --> Tuner["GemmTuner.run_tuning"]
    Tuner --> Parameters["ROW_BLOCK_SIZE / COL_BLOCK_SIZE / PARALLEL_SIZE"]
    Parameters --> Header["include/gemm-config.h"]
    GoalBenchmark["Measure GEMM kernel"] --> Script["utils/test_gemm_kernel.sh"]
    Script --> Kernel["ggml_gemm_i2_i8_s"]
    GoalQuantize["Reduce embedding footprint"] --> Flag["setup_env.py --quant-embd"]
    Flag --> Format["Q6_K"]
```

Sources: [utils/tune_gemm_config.py:175-188] [utils/tune_gemm_config.py:37-50] [utils/test_gemm_kernel.sh:94-120] [utils/test_gemm_kernel.sh:130-173] [src/README.md:33-45]()

## 5.1 Performance Tuning Guide

`utils/tune_gemm_config.py` provides the `GemmTuner` workflow for trying `ACT_PARALLEL`, `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE` configurations. It rebuilds the `llama-bench` target, runs a prompt-processing benchmark, parses throughput, and can save results for comparison. [utils/tune_gemm_config.py:18-25] [utils/tune_gemm_config.py:37-64] [utils/tune_gemm_config.py:110-173] [utils/tune_gemm_config.py:175-188]()

`utils/test_gemm_kernel.sh` is a separate kernel benchmark path with options for iteration count, CSV output, and skipping the build. Use the child guide for the tuning workflow, benchmark setup, and interpretation of results. For details, see [Performance Tuning Guide](#5.1). [utils/test_gemm_kernel.sh:14-37] [utils/test_gemm_kernel.sh:40-82] [utils/test_gemm_kernel.sh:94-120]()

Sources: [utils/tune_gemm_config.py:18-25] [utils/tune_gemm_config.py:37-64] [utils/tune_gemm_config.py:110-188] [utils/test_gemm_kernel.sh:14-37] [utils/test_gemm_kernel.sh:40-120]()

## 5.2 Custom Kernel Configuration

The CPU optimization notes identify `include/gemm-config.h` as the place to configure GEMM/GEMV behavior, including `ROW_BLOCK_SIZE`, `COL_BLOCK_SIZE`, and `PARALLEL_SIZE`. They also describe weight and activation parallelism; activation parallelism is the stated default for the I2_S kernel. [src/README.md:21-31] [src/README.md:50-58]()

Tuning scripts can generate candidate values for these settings, while direct edits support manual experimentation. The child page covers manual configuration, `preset_kernels`, and architecture-specific considerations. For details, see [Custom Kernel Configuration](#5.2). [utils/tune_gemm_config.py:37-50] [src/README.md:87-111]()

Sources: [src/README.md:21-31] [src/README.md:50-58] [src/README.md:87-111] [utils/tune_gemm_config.py:37-50]()

## 5.3 Manual Model Conversion

Manual conversion is a separate workflow from kernel tuning: it concerns preparing model artifacts for BitNet.cpp, rather than changing runtime kernel parameters. The child page covers the conversion tools and dummy model generation named in the advanced-usage scope. For details, see [Manual Model Conversion](#5.3).

Sources: [src/README.md:19-31]()

## 5.4 Embedding Quantization

Embedding quantization is an optional optimization alongside GEMM/GEMV tuning. The CPU optimization notes describe Q6_K embedding quantization and show both a `setup_env.py --quant-embd` route and a manual `llama-quantize` route. They recommend Q6_K based on the stated balance of memory footprint, perplexity preservation, and inference speed. [src/README.md:16-17] [src/README.md:33-46] [src/README.md:113-148]()

The child guide provides the detailed usage and quality/performance discussion, including `quantize_embeddings.py`. For details, see [Embedding Quantization](#5.4). [src/README.md:113-148]()

Sources: [src/README.md:16-17] [src/README.md:33-46] [src/README.md:113-148]()

---

