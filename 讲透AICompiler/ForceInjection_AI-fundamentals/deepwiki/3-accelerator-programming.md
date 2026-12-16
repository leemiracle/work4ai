<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 3 Accelerator Programming · fetched 2026-11-17 -->

# Accelerator Programming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/nvidia/README.md](01_hardware_architecture/nvidia/README.md)
- [01_hardware_architecture/nvidia/mig_hands_on.md](01_hardware_architecture/nvidia/mig_hands_on.md)
- [01_hardware_architecture/nvidia/understand_gpu_architecture/07_a100_architecture.md](01_hardware_architecture/nvidia/understand_gpu_architecture/07_a100_architecture.md)
- [01_hardware_architecture/nvidia/understand_gpu_architecture/README.md](01_hardware_architecture/nvidia/understand_gpu_architecture/README.md)
- [01_hardware_architecture/nvlink/nvlink_diagnostics.md](01_hardware_architecture/nvlink/nvlink_diagnostics.md)
- [02_dpu_programming/README.md](02_dpu_programming/README.md)
- [02_dpu_programming/doca/doca_programming_guide.md](02_dpu_programming/doca/doca_programming_guide.md)
- [02_gpu_programming/02_cuda/16_async_copy_pipeline.md](02_gpu_programming/02_cuda/16_async_copy_pipeline.md)
- [02_gpu_programming/02_cuda/17_roofline_optimization.md](02_gpu_programming/02_cuda/17_roofline_optimization.md)
- [02_gpu_programming/02_cuda/18_cuda_debugging.md](02_gpu_programming/02_cuda/18_cuda_debugging.md)
- [02_gpu_programming/02_cuda/README.md](02_gpu_programming/02_cuda/README.md)
- [02_gpu_programming/02_cuda/code/16_async_copy_bench.cu](02_gpu_programming/02_cuda/code/16_async_copy_bench.cu)
- [02_gpu_programming/02_cuda/code/18_debug_demo.cu](02_gpu_programming/02_cuda/code/18_debug_demo.cu)
- [02_gpu_programming/02_cuda/code/README.md](02_gpu_programming/02_cuda/code/README.md)
- [02_gpu_programming/04_profiling/07_nsight_systems_cli.md](02_gpu_programming/04_profiling/07_nsight_systems_cli.md)
- [02_gpu_programming/04_profiling/08_p2p_bandwidth.md](02_gpu_programming/04_profiling/08_p2p_bandwidth.md)
- [02_gpu_programming/04_profiling/README.md](02_gpu_programming/04_profiling/README.md)
- [02_gpu_programming/README.md](02_gpu_programming/README.md)
- [02_npu_programming/07_rag_on_npu/01_rag_pipeline_on_npu.md](02_npu_programming/07_rag_on_npu/01_rag_pipeline_on_npu.md)
- [02_npu_programming/07_rag_on_npu/rag_eval.py](02_npu_programming/07_rag_on_npu/rag_eval.py)
- [02_npu_programming/07_rag_on_npu/rag_eval_ragas.py](02_npu_programming/07_rag_on_npu/rag_eval_ragas.py)
- [02_npu_programming/07_rag_on_npu/rag_pipeline.py](02_npu_programming/07_rag_on_npu/rag_pipeline.py)
- [02_npu_programming/11_llm_inference/01_llm_inference_on_npu.md](02_npu_programming/11_llm_inference/01_llm_inference_on_npu.md)
- [02_npu_programming/11_llm_inference/02_fp16_nan_debug.md](02_npu_programming/11_llm_inference/02_fp16_nan_debug.md)
- [02_npu_programming/11_llm_inference/README.md](02_npu_programming/11_llm_inference/README.md)
- [02_npu_programming/11_llm_inference/llm_inference.py](02_npu_programming/11_llm_inference/llm_inference.py)
- [02_npu_programming/README.md](02_npu_programming/README.md)

</details>



## Purpose and Scope
This page provides a high-level overview of accelerator programming curricula, benchmarking suites, and tooling for NVIDIA GPUs (CUDA), Huawei Ascend NPUs (CANN/Ascend C), and NVIDIA BlueField DPUs (DOCA). It bridges the gap between hardware architecture and high-performance kernel implementation, offering structured learning paths and benchmark codes for SIMT/Tile-based models, profiling, and multi-accelerator execution.

Sources: `02_gpu_programming/README.md:1-13`, `02_npu_programming/README.md:1-4`, `02_dpu_programming/README.md:1-10`

---

## 3.1 CUDA Programming Curriculum

The CUDA curriculum spans fundamental execution models to modern tile-based asynchronous architectures. It transitions learners from the classical SIMT (Single-Instruction Multiple-Threads) model—organized via Grids, Blocks, Warps, and Threads—to tile-based abstractions targeting Tensor Cores [02_gpu_programming/README.md:35-43]. Key topics include asynchronous copy pipelines (`cp.async`), shared memory bank conflict mitigation via padding and swizzling, Warp-level primitives, CUDA Graphs for launch overhead reduction, and TileLang compiler integration.

For a comprehensive breakdown of articles and benchmarks, see the [CUDA Programming Curriculum](#3.1) and `02_gpu_programming/02_cuda/README.md` [02_gpu_programming/02_cuda/README.md:1-124].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SIMTExecutionModel"] --> B["TileBasedProgramming"]
        C["AsyncCopyPipeline"] --> D["TensorCoreGEMM"]
    end
    subgraph "CodeEntitySpace"
        B --> E["cuTile / wmma::fragment"]
        C --> F["cp_async / cuda::pipeline"]
        D --> G["cudaTensorCoreGemm"]
    end
```
Sources: `02_gpu_programming/README.md:35-67`, `02_gpu_programming/02_cuda/README.md:1-124`

---

## 3.2 Profiling, Benchmarking and Debugging

Writing correct kernels is only the first step; validating hardware utilization requires rigorous profiling across kernel, system, and fabric layers. This domain covers Nsight Compute (`ncu`) for microarchitectural kernel analysis (SM occupancy, memory throughput), Nsight Systems (`nsys`) for CPU-GPU timelines and NCCL scheduling, `compute-sanitizer` for memory safety and race detection, and `cuda-gdb` for register/shared memory inspection [02_gpu_programming/04_profiling/README.md:1-12, 02_gpu_programming/02_cuda/18_cuda_debugging.md:1-12]. Additionally, tools like `nvbandwidth` evaluate HBM and PCIe limits [02_gpu_programming/04_profiling/README.md:20-27].

For detailed workflows, roofline analysis guides, and debugging standard operating procedures, see the [Profiling, Benchmarking and Debugging](#3.2) and `02_gpu_programming/04_profiling/README.md` [02_gpu_programming/04_profiling/README.md:1-35].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["KernelProfiling"] --> I["SystemTimeline"]
        J["MemorySafety"] --> K["BandwidthMeasurement"]
    end
    subgraph "CodeEntitySpace"
        I --> L["nsys profile"]
        H --> M["ncu --section ComputeWorkloadAnalysis"]
        J --> N["compute-sanitizer --tool racecheck"]
        K --> O["nvbandwidth"]
    end
```
Sources: `02_gpu_programming/04_profiling/README.md:1-35`, `02_gpu_programming/02_cuda/18_cuda_debugging.md:1-125`

---

## 3.3 Ascend NPU Programming

Ascend NPU programming bridges Huawei's DaVinci architecture (featuring Cube, Vector, and Scalar processing units) with standard deep learning frameworks [02_npu_programming/README.md:1-68]. Developers utilize PyTorch via `torch_npu` for rapid migration (replacing `.cuda()` with `.npu()`) or leverage MindSpore for native static/dynamic graph execution [02_npu_programming/README.md:30-42]. The ecosystem includes `npu-smi` and `ascend-dmi` for hardware telemetry, Ascend C for custom operator development via `msopgen`, and reference pipelines covering FlashAttention, DDP distributed training, LoRA fine-tuning, and NPU-backed RAG workflows (`rag_pipeline.py`) [02_npu_programming/README.md:7-22, 02_npu_programming/07_rag_on_npu/rag_pipeline.py:1-25].

For full architectural deep-dives, migration strategies, and mini-GPT implementations, see the [Ascend NPU Programming](#3.3) and `02_npu_programming/README.md` [02_npu_programming/README.md:1-121].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P["AscendRuntime"] --> Q["FrameworkAdapter"]
        R["HardwareDiagnostics"] --> S["DistributedTraining"]
    end
    subgraph "CodeEntitySpace"
        P --> T["AscendCL / CANN"]
        Q --> U["torch_npu / MindSpore"]
        R --> V["npu-smi / ascend-dmi"]
        S --> W["HCCL AllReduce"]
    end
```
Sources: `02_npu_programming/README.md:1-121`, `02_npu_programming/07_rag_on_npu/rag_pipeline.py:1-25`

---

