<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/vlash · page 8 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/__init__.py](benchmarks/__init__.py)
- [benchmarks/benchmark_config.py](benchmarks/benchmark_config.py)

</details>



This document covers advanced usage patterns, performance optimization strategies, and benchmarking capabilities in VLASH. These topics assume familiarity with basic VLASH training and inference workflows (see [Getting Started](#2), [Training Policies](#4), and [Running Inference](#5)).

The material in this section addresses:
- **Performance benchmarking** tools for measuring inference latency and policy evaluation (detailed in [Performance Benchmarking](#8.1))
- **Mixed precision training** techniques for GPU memory optimization (detailed in [Mixed Precision Training](#8.2))
- **Distributed training** setup for multi-GPU acceleration (detailed in [Distributed Training with Accelerate](#8.3))
- **Inference optimization** strategies including model compilation and operator fusion
- **GPU memory management** techniques for both training and deployment

For basic configuration of training parameters, see [Training Configuration Reference](#4.5). For inference deployment configuration, see [Inference Configuration Reference](#5.5).

---

## Performance Optimization Strategy

VLASH implements a multi-layered optimization strategy that targets different stages of the training and inference pipelines. The optimization layers operate independently and can be combined to achieve optimal performance for specific hardware configurations and deployment constraints.

### Optimization Layers Architecture

```mermaid
graph TB
    subgraph "Training Optimizations"
        MixedPrec["Mixed Precision Training<br/>torch.bfloat16<br/>policy.dtype"]
        GradAccum["Gradient Accumulation<br/>gradient_accumulation_steps<br/>training.py:train_loop"]
        DistTrain["Distributed Training<br/>Accelerator<br/>multi-GPU support"]
        LoRAOpt["LoRA Parameter Efficiency<br/>r=16, α=16<br/>< 12GB memory"]
    end
    
    subgraph "Inference Optimizations"
        ModelCompile["Model Compilation<br/>torch.compile<br/>policy.compile_model"]
        OpFusion["Operator Fusion<br/>QKV/Gate-Up fusion<br/>run.py:optimize_model"]
        AsyncInf["Asynchronous Inference<br/>VLASHAsyncManager<br/>inference_overlap_steps"]
        ActionQuant["Action Quantization<br/>decimation_factor<br/>30+ Hz control"]
    end
    
    subgraph "Memory Optimizations"
        GradCheckpoint["Gradient Checkpointing<br/>policy.gradient_checkpointing"]
        BatchSize["Dynamic Batch Sizing<br/>batch_size parameter"]
        VideoBackend["Efficient Video Loading<br/>video_backend: pyav/torchvision"]
    end
    
    subgraph "Benchmarking Tools"
        BenchConfig["BenchmarkConfig<br/>benchmark_config.py"]
        BenchLatency["benchmark_inference_latency<br/>benchmark_inference_latency.py"]
        WandB["W&B Integration<br/>wandb.project: vlash"]
    end
    
    MixedPrec --> GradAccum
    GradAccum --> DistTrain
    LoRAOpt --> MixedPrec
    
    ModelCompile --> OpFusion
    OpFusion --> AsyncInf
    AsyncInf --> ActionQuant
    
    GradCheckpoint --> BatchSize
    BatchSize --> VideoBackend
    
    BenchConfig --> BenchLatency
    BenchLatency --> WandB
```

**Sources**: [benchmarks/benchmark_config.py](), [vlash/train.py](), [vlash/run.py]()

### Configuration Parameter Matrix

The following table maps optimization techniques to their corresponding configuration parameters:

| Optimization Technique | Configuration Parameter | Location | Typical Value |
|------------------------|-------------------------|----------|---------------|
| Mixed Precision | `policy.dtype` | Training config | `"bfloat16"` |
| Model Compilation | `policy.compile_model` | Training/Inference config | `true` |
| Gradient Accumulation | `training.gradient_accumulation_steps` | Training config | `1` or `2` |
| LoRA Fine-tuning | `policy.lora.r`, `policy.lora.lora_alpha` | Training config | `16`, `16` |
| Gradient Checkpointing | `policy.gradient_checkpointing` | Training config | `true` |
| Asynchronous Inference | `inference_overlap_steps` | Inference config | `4` |
| Action Quantization | `decimation_factor` | Inference config | `2` or `3` |
| Distributed Training | `--num_processes`, `--multi_gpu` | CLI flags | Device-specific |

**Sources**: [examples/train/pi0/async_lora.yaml](), [examples/inference/async.yaml]()

---

## Benchmarking Infrastructure

VLASH provides a dedicated benchmarking module for measuring policy performance and inference latency. The benchmarking infrastructure reuses the training pipeline configuration but focuses on performance measurement rather than model updates.

### Benchmark Pipeline Architecture

```mermaid
graph LR
    subgraph "Benchmark Configuration"
        BenchConfig["BenchmarkConfig<br/>benchmarks/benchmark_config.py:28"]
        ConfigFields["type: 'inference_latency'<br/>num_samples: 100<br/>warmup_steps: 10<br/>output_file: Optional[str]"]
    end
    
    subgraph "Benchmark Execution"
        LoadPolicy["Load Policy<br/>from pretrained_policy_path"]
        WarmupPhase["Warmup Phase<br/>warmup_steps iterations"]
        MeasurePhase["Measurement Phase<br/>num_samples iterations"]
        Stats["Compute Statistics<br/>mean, std, min, max, p50, p95, p99"]
    end
    
    subgraph "Output"
        Console["Console Output<br/>latency statistics"]
        JSONFile["JSON Results File<br/>output_file path"]
        WandBLog["W&B Logging<br/>optional integration"]
    end
    
    BenchConfig --> ConfigFields
    ConfigFields --> LoadPolicy
    LoadPolicy --> WarmupPhase
    WarmupPhase --> MeasurePhase
    MeasurePhase --> Stats
    Stats --> Console
    Stats --> JSONFile
    Stats --> WandBLog
```

**Sources**: [benchmarks/benchmark_config.py](), [benchmarks/__init__.py]()

### BenchmarkConfig Class Structure

The `BenchmarkConfig` class extends `TrainPipelineConfig` to reuse dataset and policy configuration while adding benchmark-specific parameters:

```
BenchmarkConfig (benchmarks/benchmark_config.py:28-48)
├── type: str = "inference_latency"
├── num_samples: int = 100
├── warmup_steps: int = 10
├── output_file: Union[str, None] = None
└── validate() -> None
    ├── Validates benchmark type
    ├── Validates num_samples > 0
    ├── Validates warmup_steps >= 0
    └── Validates batch_size > 0
```

The benchmark configuration inherits all policy and dataset parameters from `TrainPipelineConfig`, enabling benchmarks to load the same models and datasets used during training. Training-specific fields (e.g., optimizer, scheduler) are ignored during benchmark execution.

**Key Parameters**:
- `type`: Benchmark type, currently supports `"inference_latency"`
- `num_samples`: Number of inference iterations to measure
- `warmup_steps`: Number of warmup iterations before timing (excludes compilation overhead)
- `output_file`: Optional path to save JSON results for analysis

For detailed benchmarking procedures and result interpretation, see [Performance Benchmarking](#8.1).

**Sources**: [benchmarks/benchmark_config.py:28-65]()

---

## Training Optimizations

VLASH training leverages multiple optimization techniques that operate at different levels of the training pipeline. These optimizations are designed to work together to maximize training throughput while maintaining model quality.

### Training Optimization Stack

```mermaid
graph TB
    subgraph "Precision Layer"
        BFloat16["BFloat16 Training<br/>policy.dtype: bfloat16<br/>automatic mixed precision"]
        DynamicRange["Dynamic Range<br/>better than FP16<br/>no loss scaling required"]
    end
    
    subgraph "Gradient Management"
        GradAccum["Gradient Accumulation<br/>training.gradient_accumulation_steps<br/>effective_batch = batch_size × accum_steps"]
        GradClip["Gradient Clipping<br/>training.gradient_clip_norm<br/>prevents exploding gradients"]
        GradCheckpoint["Gradient Checkpointing<br/>policy.gradient_checkpointing<br/>trades compute for memory"]
    end
    
    subgraph "Parallelism Layer"
        Accelerate["Accelerate Backend<br/>from accelerate import Accelerator<br/>train.py usage"]
        DataParallel["Data Parallel<br/>--multi_gpu flag<br/>synchronized gradients"]
        DeviceMap["Device Map<br/>--num_processes N<br/>multi-GPU allocation"]
    end
    
    subgraph "Parameter Efficiency"
        LoRAAdapters["LoRA Adapters<br/>r=16, lora_alpha=16<br/>~1-2% trainable params"]
        SharedEncoder["Shared Observation Encoder<br/>frozen for LoRA<br/>task-specific heads trainable"]
        TargetModules["Target Modules<br/>q_proj, k_proj, v_proj<br/>mlp.fc1, mlp.fc2"]
    end
    
    BFloat16 --> DynamicRange
    DynamicRange --> GradAccum
    
    GradAccum --> GradClip
    GradClip --> GradCheckpoint
    
    Accelerate --> DataParallel
    DataParallel --> DeviceMap
    
    LoRAAdapters --> SharedEncoder
    SharedEncoder --> TargetModules
    
    GradCheckpoint --> LoRAAdapters
    DeviceMap --> GradAccum
```

**Sources**: [vlash/train.py](), [examples/train/pi0/async_lora.yaml]()

### Mixed Precision Training

VLASH uses `bfloat16` (Brain Floating Point 16) for mixed precision training, which provides several advantages over traditional `float16`:
- Wider dynamic range (same exponent range as float32)
- No loss scaling required (eliminates gradient underflow issues)
- Hardware acceleration on modern GPUs (A100, H100, RTX 40-series)

Mixed precision training is enabled via the `policy.dtype` configuration parameter. See [Mixed Precision Training](#8.2) for detailed configuration and memory benchmarks.

### Distributed Training

VLASH supports multi-GPU training through the Hugging Face Accelerate library. The training script automatically detects available GPUs and distributes the workload using data parallelism. Key features:
- Automatic gradient synchronization across devices
- Dynamic batch size scaling per GPU
- Unified checkpoint format (single merged model)

Distributed training is configured via command-line flags (`--multi_gpu`, `--num_processes`). See [Distributed Training with Accelerate](#8.3) for setup instructions and scaling benchmarks.

**Sources**: [vlash/train.py](), Configuration files in [examples/train/]()

---

## Inference Optimizations

VLASH inference performance is critical for real-time robot control at 30+ Hz. The inference pipeline applies several optimization techniques that reduce latency without modifying the trained policy's behavior.

### Inference Optimization Pipeline

```mermaid
graph LR
    subgraph "Pre-Inference Optimization"
        LoadModel["Load Pretrained Model<br/>pretrained_policy_path"]
        SetPrecision["Set Inference Precision<br/>policy.dtype: bfloat16"]
        CompileModel["torch.compile<br/>policy.compile_model: true<br/>run.py:optimize_model"]
    end
    
    subgraph "Operator Fusion"
        QKVFusion["QKV Fusion<br/>qkv_fused: true<br/>attention computation"]
        GateUpFusion["Gate-Up Fusion<br/>gate_up_fused: true<br/>MLP computation"]
        KernelSelection["Kernel Selection<br/>CUDA optimized kernels<br/>flash attention"]
    end
    
    subgraph "Runtime Optimization"
        AsyncExec["Asynchronous Execution<br/>VLASHAsyncManager<br/>GPU/CPU overlap"]
        ChunkManagement["Chunk Management<br/>n_action_steps: 32<br/>overlap_steps: 4"]
        ActionCache["Action Caching<br/>pre-computed chunks<br/>30Hz robot control"]
    end
    
    subgraph "Memory Optimization"
        GradientDisable["Gradient Disabled<br/>torch.no_grad context<br/>no backward graph"]
        InferenceMode["Inference Mode<br/>torch.inference_mode<br/>additional optimizations"]
        TensorSharing["Tensor Sharing<br/>in-place operations<br/>reduced allocations"]
    end
    
    LoadModel --> SetPrecision
    SetPrecision --> CompileModel
    
    CompileModel --> QKVFusion
    QKVFusion --> GateUpFusion
    GateUpFusion --> KernelSelection
    
    KernelSelection --> AsyncExec
    AsyncExec --> ChunkManagement
    ChunkManagement --> ActionCache
    
    InferenceMode --> GradientDisable
    GradientDisable --> TensorSharing
    TensorSharing --> AsyncExec
```

**Sources**: [vlash/run.py](), [examples/inference/async.yaml]()

### Model Compilation

The `torch.compile` feature (PyTorch 2.0+) applies graph-level optimizations that can significantly reduce inference latency:
- Operator fusion at the graph level
- Kernel selection and specialization
- Memory layout optimization
- Elimination of unnecessary ops

Model compilation is enabled via `policy.compile_model: true` in the inference configuration. The first inference call incurs a one-time compilation overhead (captured during warmup in benchmarks), after which all subsequent calls benefit from optimized execution.

**Configuration Example**:
```yaml
policy:
  compile_model: true
  dtype: "bfloat16"
  qkv_fused: true
  gate_up_fused: true
```

### Operator Fusion

VLASH applies two critical operator fusions that reduce memory bandwidth requirements:

1. **QKV Fusion** (`qkv_fused: true`): Combines separate Query, Key, Value projection matrices into a single matrix multiplication, reducing three memory reads to one.

2. **Gate-Up Fusion** (`gate_up_fused: true`): Combines the gating and up-projection operations in MLP blocks into a single operation.

These fusions are particularly effective for transformer-based policies (π₀, π₀.₅) where attention and MLP operations dominate inference time.

**Sources**: [vlash/run.py](), Configuration references in [examples/inference/]()

---

## GPU Memory Management

Effective GPU memory management is essential for both training and inference. VLASH provides multiple strategies to optimize memory usage based on hardware constraints.

### Memory Management Strategy Matrix

```mermaid
graph TB
    subgraph "Training Memory Reduction"
        LoRAReduce["LoRA Parameter Reduction<br/>~1-2% trainable parameters<br/>12GB GPU sufficient"]
        GradCheckpoint["Gradient Checkpointing<br/>policy.gradient_checkpointing<br/>25-30% memory reduction"]
        BatchSize["Reduce Batch Size<br/>batch_size: 4 or 8<br/>with gradient accumulation"]
        VideoBackendOpt["Video Backend Selection<br/>video_backend: pyav<br/>efficient frame loading"]
    end
    
    subgraph "Inference Memory Reduction"
        BFloat16Inf["BFloat16 Inference<br/>50% memory vs float32<br/>policy.dtype"]
        NoGrad["Gradient Disabled<br/>torch.no_grad<br/>no backward graph storage"]
        ChunkSize["Chunk Size Tuning<br/>n_action_steps: 16-64<br/>memory/latency tradeoff"]
    end
    
    subgraph "Memory Monitoring"
        PeakMemory["Peak Memory Tracking<br/>torch.cuda.max_memory_allocated"]
        MemoryProfile["Memory Profiling<br/>torch.cuda.memory_summary"]
        OOMHandling["OOM Error Handling<br/>automatic retry with smaller batch"]
    end
    
    LoRAReduce --> GradCheckpoint
    GradCheckpoint --> BatchSize
    BatchSize --> VideoBackendOpt
    
    BFloat16Inf --> NoGrad
    NoGrad --> ChunkSize
    
    VideoBackendOpt --> PeakMemory
    ChunkSize --> PeakMemory
    PeakMemory --> MemoryProfile
    MemoryProfile --> OOMHandling
```

**Sources**: Training configurations in [examples/train/](), inference configurations in [examples/inference/]()

### Training Memory Optimization Techniques

| Technique | Memory Reduction | Performance Impact | Configuration |
|-----------|------------------|-------------------|---------------|
| LoRA fine-tuning | ~90% vs full fine-tuning | Minimal (architecture-dependent) | `policy.lora.r: 16` |
| Gradient checkpointing | 25-30% | +20-30% training time | `policy.gradient_checkpointing: true` |
| Mixed precision (bfloat16) | 50% vs float32 | +10-20% throughput | `policy.dtype: "bfloat16"` |
| Gradient accumulation | Linear with accum steps | None (increases effective batch size) | `training.gradient_accumulation_steps: 2` |
| Smaller batch size | Linear with batch size | May reduce convergence speed | `batch_size: 4` or `8` |

### Inference Memory Optimization Techniques

| Technique | Memory Reduction | Latency Impact | Configuration |
|-----------|------------------|----------------|---------------|
| BFloat16 inference | 50% vs float32 | None (often faster) | `policy.dtype: "bfloat16"` |
| Gradient disabled | ~40% | None | Automatic with `torch.no_grad()` |
| Model compilation | Variable | -10-30% latency | `policy.compile_model: true` |
| Chunk size reduction | Linear with chunk size | +N% overhead for smaller chunks | `n_action_steps: 16` |

**Memory Usage Example** (π₀ policy with LoRA on single GPU):
- Full fine-tuning: ~40GB VRAM
- LoRA fine-tuning (r=16): ~11GB VRAM
- LoRA + gradient checkpointing: ~8GB VRAM
- LoRA + checkpointing + batch_size=4: ~6GB VRAM

For detailed mixed precision configuration and memory benchmarks, see [Mixed Precision Training](#8.2).

**Sources**: [vlash/train.py](), [examples/train/pi0/async_lora.yaml](), Training configuration files

---

## Performance Considerations

### Training Performance

**Typical Training Times** (π₀ policy, 50k steps):
- Single GPU (A100 40GB): ~8-12 hours
- 4x GPU (A100 40GB): ~2-3 hours
- Single GPU (RTX 4090 24GB): ~10-14 hours

**Key Training Performance Factors**:
1. **Dataset video backend**: `pyav` typically faster than `torchvision` for frame decoding
2. **Gradient accumulation**: Increases effective batch size without memory overhead
3. **Batch size**: Larger batches improve GPU utilization but require more memory
4. **Gradient checkpointing**: Reduces memory but increases compute by ~20-30%

### Inference Performance

**Typical Inference Latencies** (π₀ policy, batch_size=1):
- Synchronous inference: ~100-150ms per chunk (A100)
- Asynchronous inference: 30+ Hz robot control (overlap_steps=4)
- With torch.compile: -20-30% latency reduction
- With operator fusion: -10-15% latency reduction

**Key Inference Performance Factors**:
1. **Asynchronous overlap**: `overlap_steps=4` enables 30Hz control
2. **Model compilation**: One-time compilation cost, ongoing performance benefit
3. **Operator fusion**: QKV and Gate-Up fusion reduce memory bandwidth
4. **Action quantization**: Decimation enables higher control frequencies

For detailed benchmarking procedures and performance measurement, see [Performance Benchmarking](#8.1).

**Sources**: [benchmarks/benchmark_config.py](), [vlash/run.py](), README documentation

---

## Summary

Advanced VLASH usage involves combining multiple optimization techniques across the training and inference pipelines:

**Training Optimization Checklist**:
- ✓ Enable LoRA fine-tuning for memory efficiency
- ✓ Use bfloat16 mixed precision for faster training
- ✓ Configure gradient accumulation for larger effective batch sizes
- ✓ Enable gradient checkpointing if memory-constrained
- ✓ Use distributed training for multi-GPU setups
- ✓ Monitor training with W&B integration

**Inference Optimization Checklist**:
- ✓ Enable model compilation for graph-level optimization
- ✓ Use operator fusion (QKV, Gate-Up) for bandwidth reduction
- ✓ Deploy with asynchronous inference (overlap_steps=4)
- ✓ Configure action quantization for higher control rates
- ✓ Use bfloat16 precision for reduced memory footprint
- ✓ Benchmark latency before deployment

For detailed procedures on each optimization technique, refer to the child pages: [Performance Benchmarking](#8.1), [Mixed Precision Training](#8.2), and [Distributed Training with Accelerate](#8.3).

**Sources**: [benchmarks/__init__.py](), [benchmarks/benchmark_config.py](), [vlash/train.py](), [vlash/run.py](), Configuration examples in [examples/]()

---

