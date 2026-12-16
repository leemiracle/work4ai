<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · extra page Megatron and Training Launchers · fetched 2026-11-22 -->

# Megatron and Training Launchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [apps/ai/megatron_atlahs_trace.patch](apps/ai/megatron_atlahs_trace.patch)
- [apps/ai/mmada_atlahs_trace.patch](apps/ai/mmada_atlahs_trace.patch)
- [apps/ai/scripts/run_dlrm.sh](apps/ai/scripts/run_dlrm.sh)
- [apps/ai/scripts/run_megatron.sh](apps/ai/scripts/run_megatron.sh)
- [apps/ai/scripts/run_mmada.sh](apps/ai/scripts/run_mmada.sh)
- [apps/ai/scripts/run_moe.sh](apps/ai/scripts/run_moe.sh)
- [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py](goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py)

</details>



This page documents the AI training applications and their launcher scripts within the ATLAHS system, specifically focusing on Megatron-LM, Mixture of Experts (MoE), DLRM, and MMaDA training workloads. These applications serve as the source workloads for AI/NCCL tracing and GOAL generation. For information about the tracing process itself, see [AI/NCCL Tracing](#4.1). For details about converting traces to GOAL files, see [AI GOAL Generation](#5.1).

## Training Launcher Scripts Overview

The ATLAHS system provides several SLURM-based training launcher scripts that execute different AI workloads with integrated tracing capabilities:

```mermaid
graph TD
    subgraph "AI Training Scripts"
        MEGATRON["run_megatron.sh<br/>Standard LLM Training"]
        MOE["run_moe.sh<br/>Mixture of Experts Training"]
        DLRM["run_dlrm.sh<br/>Recommendation Model Training"]
        MMADA["run_mmada.sh<br/>Multimodal Training"]
    end
    
    subgraph "Tracing Backends"
        ATLAHS["ATLAHS Tracing<br/>nsys + NCCL NVTX"]
        ASTRASIM["AstraSim Tracing<br/>PyTorch Profiler + Kineto"]
    end
    
    subgraph "Training Frameworks"
        MEGATRON_CORE["Megatron-LM<br/>pretrain_gpt.py"]
        DLRM_CORE["DLRM<br/>dlrm_s_pytorch.py"]
        MMADA_CORE["MMaDA<br/>train_mmada_stage3.py"]
    end
    
    MEGATRON --> ATLAHS
    MEGATRON --> ASTRASIM
    MOE --> ATLAHS
    MOE --> ASTRASIM
    DLRM --> ATLAHS
    MMADA --> ATLAHS
    
    MEGATRON --> MEGATRON_CORE
    MOE --> MEGATRON_CORE
    DLRM --> DLRM_CORE
    MMADA --> MMADA_CORE
```

**Sources**: [apps/ai/scripts/run_megatron.sh:1-325](), [apps/ai/scripts/run_moe.sh:1-332](), [apps/ai/scripts/run_dlrm.sh:1-118](), [apps/ai/scripts/run_mmada.sh:1-191]()

## Megatron-LM Training Configuration

The `run_megatron.sh` script provides standard Megatron-LM training with configurable model sizes and distributed training parameters:

### Model Size Configurations

| Model Size | Hidden Size | Attention Heads | Query Groups | Layers | FFN Hidden Size |
|------------|-------------|-----------------|--------------|--------|-----------------|
| 7B | 4096 | 32 | 32 | 32 | 11008 |
| 13B | 5120 | 40 | 40 | 40 | 13824 |
| 70B | 8192 | 64 | 8 | 80 | 28672 |
| tiny | 128 | 4 | 4 | 4 | 512 |

### Distributed Training Parameters

The launcher configures distributed training through several key parameter groups:

```mermaid
graph LR
    subgraph "Parallelism Configuration"
        TP["TP=1<br/>Tensor Parallel"]
        PP["PP=1<br/>Pipeline Parallel"] 
        DP["DP=GPU_NUM/(TP*PP)<br/>Data Parallel"]
    end
    
    subgraph "Batch Configuration"
        MICRO["MICRO_BATCH_SIZE=1"]
        GLOBAL["GLOBAL_BATCH_SIZE<br/>max(MICRO*DP, 32)"]
    end
    
    subgraph "Training Arguments"
        DIST_ARGS["DISTRIBUTED_ARGS<br/>--tensor-model-parallel-size<br/>--pipeline-model-parallel-size<br/>--distributed-backend nccl"]
        TRAIN_ARGS["TRAINING_ARGS<br/>--micro-batch-size<br/>--global-batch-size<br/>--train-iters 12"]
    end
    
    TP --> DIST_ARGS
    PP --> DIST_ARGS
    MICRO --> TRAIN_ARGS
    GLOBAL --> TRAIN_ARGS
```

**Sources**: [apps/ai/scripts/run_megatron.sh:72-85](), [apps/ai/scripts/run_megatron.sh:131-139](), [apps/ai/scripts/run_megatron.sh:176-188]()

## Mixture of Experts (MoE) Training

The `run_moe.sh` script extends Megatron training with MoE-specific configurations:

### MoE-Specific Parameters

The script adds specialized MoE arguments to the standard Megatron configuration:

```bash
MOE_ARGS=" \
    --num-experts 8 \
    --expert-model-parallel-size ${EP} \
    --moe-router-load-balancing-type aux_loss \
    --moe-router-topk 2 \
    --moe-aux-loss-coeff 1e-2 \
    --moe-grouped-gemm \
    --moe-token-dispatcher-type alltoall \
    "
```

### Pipeline Parallel Configuration

MoE training uses a different parallelism configuration optimized for expert routing:

- **Pipeline Parallel Size**: `PP=8` (vs PP=1 for standard Megatron)
- **Data Parallel**: Adjusted to `DP=$((${GPU_NUM}/${TP}/${PP}))`
- **Expert Parallel**: `EP=1` for expert model parallelism

**Sources**: [apps/ai/scripts/run_moe.sh:75-82](), [apps/ai/scripts/run_moe.sh:257-265]()

## DLRM Training Configuration

The `run_dlrm.sh` script configures Deep Learning Recommendation Model training with NCCL communication patterns:

### DLRM Architecture Parameters

```bash
DLRM_ARGS=" \
       --arch-embedding-size=\"80000-80000-80000-80000-80000-80000-80000-80000\" \
       --arch-sparse-feature-size=64 \
       --arch-mlp-bot=\"128-128-128-128-64\" \
       --arch-mlp-top=\"512-512-512-256-1\" \
       --max-ind-range=40000000 \
       --data-generation=random \
       --loss-function=bce \
       "
```

### DLRM Profiling Integration

DLRM includes built-in profiling support for tracing embedding lookups and all-to-all communications:

```bash
PROFILING_ARGS="\
       --enable-profiling \
       --profiling-start=10 \
       --profiling-end=15 \
       "
```

**Sources**: [apps/ai/scripts/run_dlrm.sh:42-53](), [apps/ai/scripts/run_dlrm.sh:66-70]()

## MMaDA Multimodal Training

The `run_mmada.sh` script launches multimodal training using the Accelerate framework instead of torchrun:

### Accelerate Launch Configuration

```bash
LAUNCHER=" \
       accelerate launch \
       "

CMD="${LAUNCHER} \
         --config_file=${ACCELERATE_CONFIG_FILE} \
         --main_process_port=${MASTER_PORT} \
         --main_process_ip=${MASTER_ADDR} \
         --num_processes=$((SLURM_GPUS_PER_NODE * NNODES)) \
         --num_machines=${NNODES} \
         --machine_rank=${SLURM_NODEID} \
         --rdzv_backend=c10d \
         ${SRC_PATH} \
         config=${TRAINING_CONFIG_FILE} \
         "
```

**Sources**: [apps/ai/scripts/run_mmada.sh:113-127]()

## Tracing Integration

All training scripts support two tracing modes controlled by the `--trace` parameter:

### ATLAHS Tracing Mode

When `--trace atlahs` is specified, scripts enable NVIDIA Nsight Systems profiling with NCCL NVTX markers:

```bash
if [[ "$USE_TRACING" == true && "$trace" == "atlahs" ]]; then
       NSYS="\
              nsys profile \
              --trace='nvtx,cuda' \
              --cuda-memory-usage=false \
              --force-overwrite true \
              --cuda-um-cpu-page-faults=false \
              --cuda-um-gpu-page-faults=false \
              -s none \
              --output='${TRACE_DIR}/nsys_report_%h_%p.nsys-rep' \
              "
fi
```

### AstraSim Tracing Mode

When `--trace astrasim` is specified, scripts enable PyTorch Profiler for Kineto trace generation:

```bash
if [[ "$USE_TRACING" == true && "$trace" == "astrasim" ]]; then
       TRAINING_ARGS=" \
              ${TRAINING_ARGS} \
              --use-pytorch-profiler \
              --profile-step-start 8 \
              --profile-step-end 10 \
              "
fi
```

**Sources**: [apps/ai/scripts/run_megatron.sh:200-216](), [apps/ai/scripts/run_moe.sh:191-207]()

## Training Environment Setup

### SLURM Integration

All scripts use SLURM environment variables for distributed coordination:

```mermaid
graph LR
    subgraph "SLURM Variables"
        NNODES["SLURM_NNODES"]
        NODEID["SLURM_NODEID"] 
        JOBID["SLURM_JOBID"]
        NODELIST["SLURM_JOB_NODELIST"]
    end
    
    subgraph "Derived Variables"
        WORLD_SIZE["WORLD_SIZE<br/>GPUS_PER_NODE * NNODES"]
        MASTER_ADDR["MASTER_ADDR<br/>scontrol show hostnames"]
        MASTER_PORT["MASTER_PORT<br/>10000 + JOBID tail"]
        NODE_RANK["NODE_RANK<br/>SLURM_NODEID"]
    end
    
    NNODES --> WORLD_SIZE
    NODELIST --> MASTER_ADDR
    JOBID --> MASTER_PORT
    NODEID --> NODE_RANK
```

### NCCL Preload Configuration

All scripts preload a custom NCCL library with NVTX instrumentation:

```bash
srun --export=ALL,LD_PRELOAD=/users/sshen/workspace/nccl_goal_generator/third_party/nccl_nvtx/nccl/build/lib/libnccl.so --mpi=pmi2
```

**Sources**: [apps/ai/scripts/run_megatron.sh:68-77](), [apps/ai/scripts/run_megatron.sh:320-324]()

## Training Modifications for Tracing

### Megatron Patch Integration

The `megatron_atlahs_trace.patch` modifies Megatron's training loop to add NVTX markers and PyTorch profiler support:

#### Key Modifications

1. **NVTX Marker Integration**: Adds process ID markers for trace correlation
2. **PyTorch Profiler Setup**: Configures `ExecutionTraceObserver` for Kineto traces
3. **Trace Handler Function**: Exports traces to specified directory

```python
def trace_handler(prof):
    rank = torch.distributed.get_rank()
    trace_dir = os.environ.get('TRACE_DIR', None)
    trace_path = os.path.join(trace_dir, f"kineto_trace_{rank}.json")
    prof.export_chrome_trace(trace_path)
```

### MMaDA Patch Integration

The `mmada_atlahs_trace.patch` adds similar tracing capabilities to MMaDA training:

#### Key Modifications

1. **NVTX Profiling Markers**: Adds start/stop markers at specific training steps
2. **Vocabulary Clamping**: Ensures token IDs don't exceed embedding matrix size
3. **Debug Logging**: Adds extensive debug output for training monitoring

**Sources**: [apps/ai/megatron_atlahs_trace.patch:19-31](), [apps/ai/mmada_atlahs_trace.patch:148-153]()

## NCCL Communication Pattern Analysis

The training launchers generate NCCL communication traces that are processed by the GOAL generation system. The `in_gpu_dependency.py` module analyzes these patterns to create dependency graphs:

### Ring AllReduce Processing

The system specifically handles Ring AllReduce operations, which are common in distributed training:

```mermaid
graph TD
    subgraph "Ring AllReduce Steps"
        SEND["Step 0: Send<br/>chunk = modRanks(ringIx + nranks - 1, nranks)"]
        RECV_REDUCE["Steps 1-(k-2): RecvReduceSend<br/>chunk = modRanks(ringIx + nranks - j, nranks)"]
        RECV_COPY["Step (k-1): RecvReduceCopySend<br/>chunk = ringIx + 0"]
        COPY_SEND["Steps k-(2k-3): RecvCopySend<br/>Forward results to other ranks"]
    end
    
    subgraph "Protocol Support"
        LL["NCCL_PROTO_LL<br/>proto = '0'"]
        SIMPLE["NCCL_PROTO_SIMPLE<br/>proto = '2'"]
    end
    
    SEND --> RECV_REDUCE
    RECV_REDUCE --> RECV_COPY
    RECV_COPY --> COPY_SEND
    
    LL --> SEND
    SIMPLE --> SEND
```

**Sources**: [goal_gen/ai/nccl_goal_generator/generator_modules/data_dependency_modules/in_gpu_dependency.py:175-448]()

---

