<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · extra page vLLM Inference System · fetched 2026-11-22 -->

# vLLM Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ai/dockerfiles/Dockerfile.common](apps/ai/dockerfiles/Dockerfile.common)
- [apps/ai/dockerfiles/Dockerfile.vllm](apps/ai/dockerfiles/Dockerfile.vllm)
- [apps/ai/scripts/build_vllm.sh](apps/ai/scripts/build_vllm.sh)
- [apps/ai/scripts/run_vllm.sh](apps/ai/scripts/run_vllm.sh)
- [apps/ai/scripts/vllm_inference.py](apps/ai/scripts/vllm_inference.py)
- [apps/ai/vllm_atlahs_trace.patch](apps/ai/vllm_atlahs_trace.patch)

</details>



## Purpose and Scope

The vLLM Inference System provides distributed large language model inference capabilities within the ATLAHS network simulation toolchain. This system enables the execution and tracing of vLLM workloads for performance analysis and network simulation input generation. The system supports multi-node, multi-GPU inference with comprehensive NCCL communication tracing.

For information about training workloads, see [Megatron and Training Launchers](#3.1.1). For details on how inference traces are converted to simulation inputs, see [AI GOAL Generation](#5.1).

## System Architecture and Integration

The vLLM inference system integrates into the ATLAHS architecture as an application under test, providing inference workload traces for network simulation validation.

```mermaid
graph TD
    subgraph "vLLM Infrastructure"
        SCRIPT[vllm_inference.py]
        LAUNCHER[run_vllm.sh]
        BUILD[build_vllm.sh]
        PATCH[vllm_atlahs_trace.patch]
    end
    
    subgraph "Execution Environment"
        SLURM["SLURM Job Manager"]
        DOCKER["Docker Container"]
        NODES["Multi-Node Cluster"]
    end
    
    subgraph "vLLM Core Components"
        LLM["LLM Class"]
        ENGINE["LLMEngine"]
        RUNNER["ModelRunner"]
        EXECUTOR["DistributedExecutor"]
    end
    
    subgraph "Tracing System"
        NSYS["Nsight Systems"]
        NVTX["NVTX Annotations"]
        NCCL["NCCL Communication"]
    end
    
    subgraph "Output Generation"
        TRACES["Trace Files (.nsys-rep)"]
        SQLITE["SQLite Conversion"]
        GOAL["GOAL Files"]
    end
    
    LAUNCHER --> SLURM
    SCRIPT --> LLM
    BUILD --> DOCKER
    PATCH --> ENGINE
    PATCH --> RUNNER
    
    SLURM --> NODES
    LLM --> ENGINE
    ENGINE --> RUNNER
    RUNNER --> EXECUTOR
    
    NSYS --> NVTX
    NVTX --> NCCL
    PATCH --> NVTX
    
    EXECUTOR --> TRACES
    TRACES --> SQLITE
    SQLITE --> GOAL
```

**Sources:** [apps/ai/scripts/vllm_inference.py:1-206](), [apps/ai/scripts/run_vllm.sh:1-102](), [apps/ai/vllm_atlahs_trace.patch:1-109]()

## Configuration System

The vLLM inference system provides extensive configuration options through command-line arguments and environment variables, supporting various model types, parallelization strategies, and performance tuning parameters.

### Core Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model` | str | `meta-llama/Llama-3.1-70B-Instruct` | Model name or path |
| `--tensor-parallel-size` | int | 4 | Number of GPUs per node for tensor parallelism |
| `--pipeline-parallel-size` | int | 1 | Number of nodes for pipeline parallelism |
| `--gpu-memory-utilization` | float | 0.95 | GPU memory utilization ratio |
| `--max-model-len` | int | 8192 | Maximum sequence length |
| `--distributed-executor-backend` | str | `mp` | Backend: `mp`, `ray`, `external_launcher` |

### Performance and Batching Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--max-num-batched-tokens` | int | 8192 | Maximum number of batched tokens |
| `--max-num-seqs` | int | 256 | Maximum number of sequences |
| `--dtype` | str | `auto` | Model data type: `auto`, `float16`, `bfloat16`, `float32` |
| `--quantization` | str | None | Quantization method: `awq`, `gptq`, `squeezellm`, `fp8` |

**Sources:** [apps/ai/scripts/vllm_inference.py:8-115]()

## Distributed Execution Workflow

The system supports both single-node and multi-node distributed execution with automatic launcher selection and SLURM integration.

```mermaid
graph TD
    subgraph "SLURM Configuration"
        SBATCH["#SBATCH Directives"]
        NNODES["SLURM_NNODES"]
        NODELIST["SLURM_JOB_NODELIST"]
        MASTER["Master Node Selection"]
    end
    
    subgraph "Launcher Selection Logic"
        CHECK{"NNODES > 1?"}
        TORCHRUN["torchrun launcher"]
        PYTHON["python3 launcher"]
        BACKEND_EXT["external_launcher"]
        BACKEND_MP["mp backend"]
    end
    
    subgraph "Distributed Parameters"
        TP["Tensor Parallel Size"]
        PP["Pipeline Parallel Size"]
        GPUS["GPUs Per Node"]
        CALC["TP = NNODES * GPUS"]
    end
    
    subgraph "Execution Flow"
        SRUN["srun command"]
        ENV["Environment Setup"]
        VLLM_RUN["vLLM Execution"]
        TRACE["NSYS Profiling"]
    end
    
    SBATCH --> NNODES
    SBATCH --> NODELIST
    NODELIST --> MASTER
    
    NNODES --> CHECK
    CHECK -->|Yes| TORCHRUN
    CHECK -->|No| PYTHON
    TORCHRUN --> BACKEND_EXT
    PYTHON --> BACKEND_MP
    
    NNODES --> CALC
    GPUS --> CALC
    CALC --> TP
    
    BACKEND_EXT --> SRUN
    BACKEND_MP --> SRUN
    TP --> ENV
    PP --> ENV
    ENV --> VLLM_RUN
    VLLM_RUN --> TRACE
```

**Sources:** [apps/ai/scripts/run_vllm.sh:19-47](), [apps/ai/scripts/run_vllm.sh:93-102]()

### Multi-Node Execution Logic

The launcher selection follows this logic in `run_vllm.sh`:

```bash
if [ ${NNODES} -gt 1 ]; then
    LAUNCHER="torchrun --nproc_per_node ${GPUS_PER_NODE} --nnodes ${NNODES} ..."
    DISTRIBUTED_EXECUTOR_BACKEND="external_launcher"
else
    LAUNCHER="python3"
    DISTRIBUTED_EXECUTOR_BACKEND="mp"
fi
```

**Sources:** [apps/ai/scripts/run_vllm.sh:27-42]()

## Tracing Integration

The vLLM system includes comprehensive tracing capabilities through NVTX annotations and NCCL instrumentation, enabling detailed analysis of inference performance and communication patterns.

```mermaid
graph LR
    subgraph "vLLM Core Modifications"
        LLM_ENTRY["LLM.generate()"]
        ENGINE_EXEC["LLMEngine.execute_model()"]
        MODEL_RUNNER["ModelRunner"]
    end
    
    subgraph "NVTX Annotations"
        START_MARK["nsys profiling start"]
        END_MARK["nsys profiling stopped"]
        EXEC_START["MODEL_EXECUTION_STEP_START"]
        EXEC_END["MODEL_EXECUTION_STEP_END"]
    end
    
    subgraph "Tracing Infrastructure"
        NSYS_PROF["nsys profile"]
        NCCL_LIB["libnccl.so with NVTX"]
        TRACE_OUTPUT["nsys_report_%h_%p.nsys-rep"]
    end
    
    subgraph "Analysis Pipeline"
        SQLITE_CONV["SQLite Conversion"]
        EVENT_PARSE["Event Parsing"]
        GOAL_GEN["GOAL Generation"]
    end
    
    LLM_ENTRY --> START_MARK
    LLM_ENTRY --> END_MARK
    ENGINE_EXEC --> EXEC_START
    ENGINE_EXEC --> EXEC_END
    
    START_MARK --> NSYS_PROF
    END_MARK --> NSYS_PROF
    EXEC_START --> NSYS_PROF
    EXEC_END --> NSYS_PROF
    
    NSYS_PROF --> NCCL_LIB
    NCCL_LIB --> TRACE_OUTPUT
    
    TRACE_OUTPUT --> SQLITE_CONV
    SQLITE_CONV --> EVENT_PARSE
    EVENT_PARSE --> GOAL_GEN
```

**Sources:** [apps/ai/vllm_atlahs_trace.patch:38-96](), [apps/ai/scripts/run_vllm.sh:68-78](), [apps/ai/scripts/run_vllm.sh:99]()

### NVTX Annotation Implementation

The patch adds tracing markers at key execution points:

- **LLM Entry Point**: Process ID tracking in `LLM.generate()` method
- **Engine Execution**: Model execution step boundaries in `LLMEngine.execute_model()`
- **NCCL Integration**: Custom NCCL library with NVTX support

Key modifications include:
```python
# Process tracking
pid = os.getpid()
torch.cuda.nvtx.mark(f"nsys profiling start, pid: {pid}")

# Model execution boundaries
torch.cuda.nvtx.mark("MODEL_EXECUTION_STEP_START")
outputs = self.model_executor.execute_model(execute_model_req=execute_model_req)
torch.cuda.nvtx.mark("MODEL_EXECUTION_STEP_END")
```

**Sources:** [apps/ai/vllm_atlahs_trace.patch:73-82](), [apps/ai/vllm_atlahs_trace.patch:45-52]()

## Build and Deployment System

The vLLM system includes a comprehensive build and deployment pipeline supporting CUDA architecture optimization and containerized environments.

### Build Configuration

The build system configures vLLM for specific hardware architectures:

| Environment Variable | Value | Purpose |
|---------------------|-------|---------|
| `TORCH_CUDA_ARCH_LIST` | `90` | Target CUDA architecture |
| `CUDAARCHS` | `90` | CUDA compiler architectures |
| `FLASH_ATTENTION_CUDA_ARCH_LIST` | `90` | Flash Attention optimization |
| `CMAKE_ARGS` | `-DCMAKE_CUDA_ARCHITECTURES=90` | CMake CUDA configuration |
| `MAX_JOBS` | `24` | Parallel build jobs |

**Sources:** [apps/ai/scripts/build_vllm.sh:12-18]()

### Docker Environment

The Docker environment provides a complete runtime with all dependencies:

```mermaid
graph TD
    subgraph "Base Environment"
        PYTORCH["nvcr.io/nvidia/pytorch:24.12-py3"]
        SYSTEM["System Packages"]
        BUILD_TOOLS["Build Tools"]
    end
    
    subgraph "AI Framework Dependencies"
        CHAKRA["Chakra Ecosystem"]
        MLPERF["MLPerf Logging"]
        HTA["HolisticTraceAnalysis"]
        PARAM["Facebook Param"]
    end
    
    subgraph "vLLM Dependencies"
        CORE_DEPS["Core Dependencies"]
        TRANSFORMERS["Transformers Stack"]
        INFERENCE["Inference Libraries"]
        ATTENTION["Flash Attention"]
    end
    
    subgraph "Performance Libraries"
        CUTLASS["nvidia-cutlass"]
        RAY["Ray Framework"]
        FLASH_ATTN["flash_attn"]
        HF_TRANSFER["hf-transfer"]
    end
    
    PYTORCH --> SYSTEM
    SYSTEM --> BUILD_TOOLS
    BUILD_TOOLS --> CHAKRA
    CHAKRA --> MLPERF
    MLPERF --> HTA
    HTA --> PARAM
    
    PARAM --> CORE_DEPS
    CORE_DEPS --> TRANSFORMERS
    TRANSFORMERS --> INFERENCE
    INFERENCE --> ATTENTION
    
    ATTENTION --> CUTLASS
    CUTLASS --> RAY
    RAY --> FLASH_ATTN
    FLASH_ATTN --> HF_TRANSFER
```

**Sources:** [apps/ai/dockerfiles/Dockerfile.vllm:1-96](), [apps/ai/dockerfiles/Dockerfile.common:1-44]()

### Installation and Runtime Setup

The build process includes dependency management and environment configuration:

1. **Dependency Installation**: Core packages including `transformers`, `datasets`, `tokenizers`
2. **Performance Libraries**: `flash_attn`, `nvidia-cutlass`, specialized attention implementations
3. **Distributed Computing**: `ray` framework for distributed execution
4. **Model Management**: `huggingface-hub`, `hf-transfer` for efficient model downloads

The system supports both development installation (`pip install -e .`) and production deployment through containerized environments.

**Sources:** [apps/ai/scripts/build_vllm.sh:20-23](), [apps/ai/dockerfiles/Dockerfile.vllm:35-96]()

---

