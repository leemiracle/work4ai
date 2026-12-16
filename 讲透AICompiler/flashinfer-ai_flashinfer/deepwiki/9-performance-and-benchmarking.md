<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 9 Performance and Benchmarking · fetched 2026-11-17 -->

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/flashinfer_benchmark.py](benchmarks/flashinfer_benchmark.py)
- [benchmarks/routines/allreduce_comm.py](benchmarks/routines/allreduce_comm.py)
- [benchmarks/routines/attention.py](benchmarks/routines/attention.py)
- [benchmarks/routines/flashinfer_benchmark_utils.py](benchmarks/routines/flashinfer_benchmark_utils.py)
- [benchmarks/routines/gemm.py](benchmarks/routines/gemm.py)
- [benchmarks/routines/moe.py](benchmarks/routines/moe.py)
- [benchmarks/samples/sample_testlist.txt](benchmarks/samples/sample_testlist.txt)
- [benchmarks/samples/sample_testlist_output.csv](benchmarks/samples/sample_testlist_output.csv)
- [benchmarks/samples/sample_testlist_output.txt](benchmarks/samples/sample_testlist_output.txt)
- [csrc/bmm_fp8.cu](csrc/bmm_fp8.cu)
- [csrc/flashinfer_gemm_binding.cu](csrc/flashinfer_gemm_binding.cu)
- [csrc/mm_bf16_cublaslt.cu](csrc/mm_bf16_cublaslt.cu)
- [docs/api/testing.rst](docs/api/testing.rst)
- [flashinfer/gemm/gemm_base.py](flashinfer/gemm/gemm_base.py)
- [flashinfer/gemm/kernels/dense_blockscaled_gemm_sm100.py](flashinfer/gemm/kernels/dense_blockscaled_gemm_sm100.py)
- [flashinfer/gemm/kernels/dense_blockscaled_gemm_sm107.py](flashinfer/gemm/kernels/dense_blockscaled_gemm_sm107.py)
- [flashinfer/gemm/kernels/dense_blockscaled_gemm_sm120_b12x.py](flashinfer/gemm/kernels/dense_blockscaled_gemm_sm120_b12x.py)
- [flashinfer/gemm/kernels/epilogue_utils.py](flashinfer/gemm/kernels/epilogue_utils.py)
- [flashinfer/gemm/kernels/grouped_gemm_masked_rubin.py](flashinfer/gemm/kernels/grouped_gemm_masked_rubin.py)
- [flashinfer/gemm/kernels/utils.py](flashinfer/gemm/kernels/utils.py)
- [flashinfer/jit/page.py](flashinfer/jit/page.py)
- [flashinfer/testing/__init__.py](flashinfer/testing/__init__.py)
- [flashinfer/testing/utils.py](flashinfer/testing/utils.py)
- [include/flashinfer/gemm/bmm_fp8.cuh](include/flashinfer/gemm/bmm_fp8.cuh)
- [include/flashinfer/gemm/mm_bf16_cublaslt.cuh](include/flashinfer/gemm/mm_bf16_cublaslt.cuh)
- [tests/attention/test_page.py](tests/attention/test_page.py)
- [tests/autotuner/test_autotuner_bmm_fp8.py](tests/autotuner/test_autotuner_bmm_fp8.py)
- [tests/autotuner/test_autotuner_cublaslt_tactics.py](tests/autotuner/test_autotuner_cublaslt_tactics.py)
- [tests/comm/test_trtllm_allreduce_dynamic_fp8_quant.py](tests/comm/test_trtllm_allreduce_dynamic_fp8_quant.py)
- [tests/comm/test_trtllm_mnnvl_allreduce_dynamic_fp8_quant.py](tests/comm/test_trtllm_mnnvl_allreduce_dynamic_fp8_quant.py)
- [tests/experimental/b12x/sequence/test_embedding.py](tests/experimental/b12x/sequence/test_embedding.py)
- [tests/gemm/test_bmm_mxfp8.py](tests/gemm/test_bmm_mxfp8.py)
- [tests/gemm/test_mm_bf16.py](tests/gemm/test_mm_bf16.py)
- [tests/gemm/test_mm_fp4.py](tests/gemm/test_mm_fp4.py)
- [tests/gemm/test_mm_mxfp8.py](tests/gemm/test_mm_mxfp8.py)
- [tests/gemm/test_unified_gemm_fuzz.py](tests/gemm/test_unified_gemm_fuzz.py)
- [tests/moe_ep/test_sm90_push_fp8_gemm_contract.py](tests/moe_ep/test_sm90_push_fp8_gemm_contract.py)
- [tests/moe_ep/test_sm90_push_fp8_kernel.py](tests/moe_ep/test_sm90_push_fp8_kernel.py)

</details>



## Purpose and Scope

This page documents FlashInfer's comprehensive performance benchmarking infrastructure, profiling utilities, operation tracing systems, and runtime kernel substitution tools. The framework provides tools to measure and compare kernel performance across multiple backends, operations, and configurations, supporting both single-test runs and batch testing [benchmarks/README.md:1-38](). 

As a parent page, this document provides a high-level architectural overview. For detailed technical explorations, see the child pages linked throughout and at the bottom. For testing correctness and functional validation, see [Testing and Validation](#10).

**Sources:** [benchmarks/README.md:1-38](), [benchmarks/flashinfer_benchmark.py:1-64]()

---

## Framework Architecture

FlashInfer's benchmarking system is built around a modular architecture that routes benchmark requests to specialized test routines. The main entry point `flashinfer_benchmark.py` dispatches to category-specific modules based on the operation being benchmarked [benchmarks/flashinfer_benchmark.py:13-75]().

### Main Entry Point and Routing

```mermaid
graph TB
    CLI["flashinfer_benchmark.py<br/>Command Line Entry"]
    Parser["parse_args()<br/>Argument Parser"]
    Router["run_test()<br/>Test Router"]
    
    AttentionMod["routines/attention.py<br/>run_attention_test()"]
    GEMMMod["routines/gemm.py<br/>run_gemm_test()"]
    MoEMod["routines/moe.py<br/>run_moe_test()"]
    NormMod["routines/norm.py<br/>run_norm_test()"]
    QuantMod["routines/quantization.py<br/>run_quantization_test()"]
    SamplingMod["routines/sampling.py<br/>run_sampling_test()"]
    RoPEMod["routines/rope.py<br/>run_rope_test()"]
    MambaMod["routines/mamba.py<br/>run_mamba_test()"]
    GDNMod["routines/gdn.py<br/>run_gdn_test()"]
    ARCommMod["routines/allreduce_comm.py<br/>run_allreduce_comm_test()"]
    MixedCommMod["routines/mixed_comm.py<br/>run_mixed_comm_test()"]
    
    Utils["flashinfer_benchmark_utils.py<br/>benchmark_apis dict<br/>output_column_dict<br/>full_output_columns"]
    
    CLI --> Parser
    Parser --> Router
    Router --> Utils
    
    Router --> AttentionMod
    Router --> GEMMMod
    Router --> MoEMod
    Router --> NormMod
    Router --> QuantMod
    Router --> SamplingMod
    Router --> RoPEMod
    Router --> MambaMod
    Router --> GDNMod
    Router --> ARCommMod
    Router --> MixedCommMod
```

**Sources:** [benchmarks/flashinfer_benchmark.py:13-86](), [benchmarks/routines/flashinfer_benchmark_utils.py:246-284]()

For detailed documentation on benchmark routines, backend comparisons, and output formats, see [Benchmarking Framework](#9.1).

---

## Performance Metrics and Analysis

The framework reports standardized metrics including execution latency (`median_time`, `std_time`), throughput (`tflops`), and effective memory bandwidth (`tb_per_sec`) [benchmarks/routines/flashinfer_benchmark_utils.py:8-17](). Profiling tools utilize CUDA events, CUPTI, and custom intra-kernel profilers to analyze kernel execution bottlenecks.

For detailed metric formulas, profiling tools, and optimization strategies, see [Performance Metrics and Analysis](#9.2).

**Sources:** [benchmarks/routines/flashinfer_benchmark_utils.py:8-17](), [benchmarks/routines/attention.py:28-37]()

---

## fi_trace Operation Schema System

The `fi_trace` infrastructure captures operation schemas as portable JSON files during execution. This allows recording tensor shapes, data types, and attributes across various workloads without heavy overhead, enabling reproducible offline analysis and integration with `flashinfer-bench`.

For details on schema structure, `TraceTemplate`, and environment variables like `FLASHINFER_TRACE_DUMP`, see [fi_trace Operation Schema System](#9.3).

**Sources:** [flashinfer/gemm/gemm_base.py:37-51]()

---

## Trace Apply and Kernel Substitution

The `trace_apply` system provides zero-code runtime kernel substitution. By setting environment variables such as `FLASHINFER_TRACE_APPLY`, users can dynamically match captured operation solutions and swap underlying kernel implementations at dispatch time.

For information on solution matching, dispatch statistics, and import hooks, see [Trace Apply and Kernel Substitution](#9.4).

---

## Navigation to Child Pages

This page serves as a high-level overview. For comprehensive details, explore the child pages:

- [Benchmarking Framework](#9.1) — Detail the benchmark framework: routines (attention, GEMM, MoE, RoPE, sampling, norm, mamba, GDN, communication, unified MoE), backend comparison, metrics collection, CSV output, and the intra-kernel profiler tool.
- [Performance Metrics and Analysis](#9.2) — Explain performance metrics (TFLOPS, bandwidth, latency), profiling tools (CUPTI, CUDA events, CUDA graphs, rotating buffers), the Perfetto-based intra-kernel profiler in profiler/, and optimization strategies.
- [fi_trace Operation Schema System](#9.3) — Document the fi_trace system for capturing operation schemas as portable JSON, the TraceTemplate infrastructure, FLASHINFER_TRACE_DUMP env vars, JSON format, and flashinfer-bench integration.
- [Trace Apply and Kernel Substitution](#9.4) — Document trace_apply for zero-code runtime kernel substitution: enable_apply, FLASHINFER_TRACE_APPLY, Solution matching, dispatch statistics, and the import hook.

---

## Summary Diagrams

### Benchmark Execution to Code Entities

```mermaid
graph TD
    subgraph UserCLI["User Level"]
        CLICommand["flashinfer_benchmark.py<br/>--routine <routine_name>"]
    end

    subgraph BenchmarkRouting["Benchmark Routing"]
        Router["run_test()"]
        APIRegistry["benchmark_apis dict<br/>(flashinfer_benchmark_utils.py)"]
    end

    subgraph RoutineModules["Routine Implementations"]
        Attention["routines/attention.py<br/>run_attention_test()"]
        GEMM["routines/gemm.py<br/>run_gemm_test()"]
        MoE["routines/moe.py<br/>run_moe_test()"]
        Norm["routines/norm.py<br/>run_norm_test()"]
        Quant["routines/quantization.py<br/>run_quantization_test()"]
        Sampling["routines/sampling.py<br/>run_sampling_test()"]
    end

    subgraph PerfUtils["Profiling & Metric Utilities"]
        BenchUtils["flashinfer_benchmark_utils.py"]
    end

    CLICommand --> Router
    Router --> APIRegistry
    APIRegistry -->|Maps routine to function| Attention
    APIRegistry --> GEMM
    APIRegistry --> MoE
    APIRegistry --> Norm
    APIRegistry --> Quant
    APIRegistry --> Sampling
    Attention --> BenchUtils
    GEMM --> BenchUtils
    MoE --> BenchUtils
    Norm --> BenchUtils
    Quant --> BenchUtils
    Sampling --> BenchUtils
```

**Sources:** [benchmarks/flashinfer_benchmark.py:1-193](), [benchmarks/routines/flashinfer_benchmark_utils.py:1-284]()

### Performance Metrics to Code Entities

```mermaid
graph LR
    BenchOutputs["Benchmark Outputs<br/>CSV results & Console print"]
    MetricsCalc["Calculate Metrics:<br/>median_time, std_time,<br/>TFLOPS, Bandwidth"]
    ProfilingTimers["Profiling Timers:<br/>CUPTI, CUDAEvent, Rotating Buffers"]
    
    AttentionPerf["Attention Metric Calcs:<br/>attention_tflops_per_sec_with_actual_seq_lens()"]
    GEMMPerf["GEMM Metric Calcs"]
    MoEPerf["MoE Metric Calcs"]
    
    BenchUtils["flashinfer_benchmark_utils.py"]
    BenchmarkRoutines["routines/*.py"]
    
    BenchmarkRoutines --> BenchUtils
    BenchUtils --> MetricsCalc
    MetricsCalc --> BenchOutputs
    ProfilingTimers --> BenchmarkRoutines
    
    AttentionPerf --> MetricsCalc
    GEMMPerf --> MetricsCalc
    MoEPerf --> MetricsCalc
```

**Sources:** [benchmarks/routines/flashinfer_benchmark_utils.py:1-17](), [benchmarks/routines/attention.py:28-37]()

---

