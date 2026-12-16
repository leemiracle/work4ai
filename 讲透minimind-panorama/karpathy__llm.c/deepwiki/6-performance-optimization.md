<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/llm.c · page 6 Performance Optimization · fetched 2026-11-26 -->

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [llmc/mfu.h](llmc/mfu.h)
- [profile_gpt2.cu](profile_gpt2.cu)
- [profile_gpt2cu.py](profile_gpt2cu.py)

</details>



This page covers the performance optimization strategies and tools in the `llm.c` repository, focusing on how to maximize training efficiency and hardware utilization. For information about the core training pipeline architecture, see [Training Pipeline](#2.1).

## Profiling Framework

The repository includes specialized profiling tools for analyzing CUDA kernel performance during LLM training. These tools help identify bottlenecks and validate optimization efforts.

### Profile GPT-2 CUDA Tool

The `profile_gpt2.cu` file provides a dedicated profiling environment that exercises all important kernels while using a minimal model configuration (e.g., overriding `num_layers` to 1) to make profiling more manageable:

```mermaid
flowchart TD
    subgraph "ProfilingProcess[Profiling Process]"
        direction LR
        A["BuildProfiler[Build Profiler<br>make profile_gpt2cu]"] --> B["RunNCU[Run NVIDIA Nsight Compute<br>ncu]"]
        B --> C["GenRep[Generate profile.ncu-rep]"]
        C --> D["AnalyzeResults[Parse and analyze results<br>profile_gpt2cu.py]"]
    end
    
    subgraph "MetricsCollected[Metrics Collected]"
        direction TB
        M1["Time[Execution time ms]"] 
        M2["DRAM[DRAM bandwidth GB/s]"]
        M3["L2[L2 cache traffic]"]
        M4["TCU[Tensor core utilization %]"]
        M5["Inst[Instruction count]"]
    end
    
    D --> M1
    D --> M2
    D --> M3
    D --> M4
    D --> M5
```

The profiling workflow can be run with:

```bash
make profile_gpt2cu NO_MULTI_GPU=1
sudo ncu --set full --import-source yes -o profile -f ./profile_gpt2cu
python profile_gpt2cu.py  # For analysis
```

This identifies performance bottlenecks by:
- Breaking down kernel execution time.
- Monitoring memory bandwidth utilization via `dram__bytes_read.sum` and `dram__bytes_write.sum`.
- Calculating tensor core efficiency using `sm__pipe_tensor_op_hmma_cycles_active`.

Sources: [profile_gpt2.cu:1-25](), [profile_gpt2.cu:57-58](), [profile_gpt2cu.py:36-44]()

### Python Analyzer Tool

The `profile_gpt2cu.py` script automates the collection and interpretation of metrics. It classifies kernels into training phases (Forward, Backward, Optimizer) and calculates a "roofline" efficiency heuristic based on the maximum achieved DRAM bandwidth or Tensor Core utilization.

For details, see [Profiling and Benchmarking](#6.1).

Sources: [profile_gpt2cu.py:76-94](), [profile_gpt2cu.py:124-151]()

## Build System and Configuration

The `Makefile` in `llm.c` implements numerous optimizations that affect the performance of the compiled code, including hardware autodetection and precision toggles.

### Compiler Flags and Autodetection

The build system attempts to detect the local GPU's compute capability using `nvidia-smi` to generate optimized code for the specific architecture.

| Flag | Description | Impact |
|------|-------------|--------|
| `-Ofast` | Aggressive CFLAGS | Maximum CPU performance [Makefile:2]() |
| `--use_fast_math` | CUDA fast math | Faster but less precise math [Makefile:19]() |
| `GPU_COMPUTE_CAPABILITY` | Architecture detection | Targeted PTX/SASS generation [Makefile:54-62]() |
| `USE_CUDNN` | cuDNN Integration | Enables Flash Attention kernels [Makefile:113-127]() |

### Precision Modes

The codebase supports FP32, FP16, and BF16. The choice of precision impacts the `ncclDataType_t` used for multi-GPU synchronization and the Model Flops Utilization (MFU) calculations.

```mermaid
flowchart LR
    subgraph "PrecisionConfig[Precision Configuration]"
        direction TB
        
        PM["PrecisionFlag[PRECISION Mode]"] --> CHK["Validation[Valid precision check]"]
        CHK --> FP32["FP32[PRECISION=FP32]"]
        CHK --> FP16["FP16[PRECISION=FP16]"]
        CHK --> BF16["BF16[PRECISION=BF16]"]
        
        FP32 --> MFU["MFUCalc[llmc/mfu.h]"]
        FP16 --> MFU
        BF16 --> MFU
    end
```

For details, see [Build System and Configuration](#6.2).

Sources: [Makefile:19-26](), [llmc/mfu.h:15-17](), [llmc/mfu.h:131-136]()

## Runtime Optimizations

### ZeRO Optimizer

ZeRO (Zero Redundancy Optimizer) Stage 1 is implemented to shard optimizer states across GPUs, reducing the memory footprint per rank.

The implementation in `llmc/zero.cuh` handles:
- **Optimizer State Sharding**: Partitioning AdamW states.
- **Collective Communication**: Using `ncclReduceScatter` and `ncclAllGather` (or `ncclAllReduce` for Stage 0) to synchronize gradients.

Sources: [llmc/zero.cuh:59-65](), [llmc/zero.cuh:510-553]()

### Multi-GPU Scalability

Efficient scaling is achieved through `multi_gpu_config` which manages NCCL communicators and synchronization streams. It supports multiple initialization methods including MPI, TCP, and shared filesystem (FS).

Sources: [profile_gpt2.cu:31-37](), [llmc/zero.cuh:410-466]()

## Performance Monitoring

### Model Flops Utilization (MFU)

The `llmc/mfu.h` utility calculates MFU by comparing measured throughput against the theoretical peak of the hardware. It includes a `gpu_db` database of NVIDIA GPUs (Volta, Ampere, Hopper, Ada architectures) and their promised TFLOPS for various precisions.

```mermaid
flowchart TD
    subgraph "MFUMonitoring[MFU Monitoring System]"
        direction TB
        DB["gpu_db[GPU Hardware Database]"] --> FLOPS["get_flops_promised[Theoretical Peak]"]
        NVML["USE_NVML[NVML Telemetry]"] --> UTIL["GPUUtilization[Clock/Power/Temp]"]
        
        FLOPS --> CALC["MFU_Calculation[Efficiency Metric]"]
        UTIL --> CALC
    end
    
    subgraph "TelemetryMetrics[Telemetry Metrics]"
        M1["Clock[Clock Speed MHz]"]
        M2["Power[Power Draw W]"]
        M3["Throt[Throttle Reason]"]
    end
    
    UTIL --> M1
    UTIL --> M2
    UTIL --> M3
```

Key structures include:
- `PerfData`: Stores peak TFLOPS for different precisions (e.g., `TF_32`, `BF_16_32`).
- `GPUEntry`: Maps device names (e.g., "NVIDIA GeForce RTX 4090") to performance profiles.
- `GPUUtilInfo`: Captures real-time telemetry like `temp_slowdown` and `gpu_utilization` using NVML.

Sources: [llmc/mfu.h:30-46](), [llmc/mfu.h:56-95](), [llmc/mfu.h:154-166]()

### NVML Integration

If `nvml.h` is available, the system can lazily initialize a handle via `nvml_get_device()` to query hardware health and performance limiters during training runs.

Sources: [llmc/mfu.h:7-12](), [llmc/mfu.h:170-175]()

---

