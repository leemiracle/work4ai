<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 7 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers advanced system capabilities for power users seeking to optimize performance, manage memory constraints, or leverage distributed computing. These features enable generation on consumer-grade hardware, extend prompt quality through AI assistance, and scale inference across multiple GPUs.

For basic usage and task-specific guides, see [Quick Start Guide](#3.3) and [Task-Specific Usage Guides](#6). For model architecture details, see [Architecture](#2).

---

## Purpose and Scope

This page documents three categories of advanced features:

1. **Prompt Extension** ([7.1](#7.1)): Automated prompt enhancement using DashScope API or local Qwen models to enrich video generation details
2. **Memory Optimization** ([7.2](#7.2)): Techniques for running large models on consumer GPUs through model offloading, dtype conversion, and CPU placement
3. **Distributed Processing** ([7.3](#7.3)): FSDP model sharding and Ulysses sequence parallelism for multi-GPU inference acceleration

---

## 7.1 Prompt Extension

Prompt extension enhances user-provided prompts by adding descriptive details about composition, lighting, motion, and aesthetics. This improves video generation quality by providing richer conditioning signals to the diffusion model.

### Overview

The system supports two prompt extension methods:

| Method | Description | Models | API Key Required | Multi-Language |
|--------|-------------|--------|------------------|----------------|
| `dashscope` | Cloud-based extension via Alibaba Cloud API | `qwen-plus` (T2V), `qwen-vl-max` (I2V) | Yes | Yes |
| `local_qwen` | Local inference with HuggingFace models | Qwen 2.5 series (3B/7B/14B/VL variants) | No | Yes |

### Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        GeneratePy["generate.py<br/>--use_prompt_extend<br/>--prompt_extend_method<br/>--prompt_extend_target_lang"]
    end
    
    subgraph "Prompt Extension Dispatcher"
        UseExtend{"use_prompt_extend?"}
        MethodSelect{"prompt_extend_method"}
        RankCheck{"rank == 0?"}
    end
    
    subgraph "DashScope Method"
        DashAPI["dashscope.MultiModalConversation.call()<br/>or<br/>dashscope.Generation.call()"]
        APIKey["Environment Variable:<br/>DASH_API_KEY<br/>DASH_API_URL (optional)"]
        Models["Models:<br/>qwen-plus (text)<br/>qwen-vl-max (image+text)"]
    end
    
    subgraph "Local Qwen Method"
        AutoModel["transformers.AutoModel<br/>transformers.AutoTokenizer"]
        LocalModels["Models:<br/>Qwen2.5-3B/7B/14B-Instruct<br/>Qwen2.5-VL-3B/7B-Instruct"]
        ChatTemplate["apply_chat_template()<br/>generate()"]
    end
    
    subgraph "Distributed Handling"
        Broadcast["torch.distributed.broadcast_object_list<br/>Rank 0 broadcasts to all ranks"]
    end
    
    subgraph "Task-Specific Prompts"
        T2VPrompt["Text-to-Video Prompt:<br/>Detailed scene description<br/>Camera movements<br/>Lighting and aesthetics"]
        I2VPrompt["Image-to-Video Prompt:<br/>Image analysis<br/>Motion description<br/>Scene continuation"]
    end
    
    GeneratePy --> UseExtend
    UseExtend -->|No| TaskExec["Direct Execution"]
    UseExtend -->|Yes| RankCheck
    
    RankCheck -->|Yes| MethodSelect
    RankCheck -->|No| Wait["Wait for broadcast"]
    
    MethodSelect -->|dashscope| DashAPI
    MethodSelect -->|local_qwen| AutoModel
    
    APIKey --> DashAPI
    DashAPI --> Models
    Models --> T2VPrompt
    Models --> I2VPrompt
    
    AutoModel --> LocalModels
    LocalModels --> ChatTemplate
    ChatTemplate --> T2VPrompt
    ChatTemplate --> I2VPrompt
    
    T2VPrompt --> Broadcast
    I2VPrompt --> Broadcast
    
    Broadcast --> Wait
    Broadcast --> TaskExec
    Wait --> TaskExec
```

**Sources:** [README.md:162-186](), [Diagram 3]()

### DashScope API Integration

The DashScope method uses Alibaba Cloud's AI services for prompt extension. Only rank 0 performs API calls to avoid redundant requests in distributed settings.

#### Configuration

```bash
# Required environment variable
export DASH_API_KEY="your_api_key_here"

# Optional for international users
export DASH_API_URL="https://dashscope-intl.aliyuncs.com/api/v1"
```

#### Model Selection

- **Text-to-Video**: `qwen-plus` by default
  - Can be overridden with `--prompt_extend_model qwen-max` for better quality
- **Image-to-Video**: `qwen-vl-max` 
  - Uses multimodal model to analyze input image and generate contextual prompt

#### Usage Example

```bash
# T2V with DashScope extension
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --prompt "Two cats boxing" \
    --use_prompt_extend \
    --prompt_extend_method 'dashscope' \
    --prompt_extend_target_lang 'zh'

# I2V with image analysis
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
    --task i2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-I2V-A14B \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --prompt '' \
    --image examples/i2v_input.JPG \
    --use_prompt_extend \
    --prompt_extend_method 'dashscope'
```

**Sources:** [README.md:166-173](), [README.md:209-217]()

### Local Qwen Model Integration

Local inference provides API-free prompt extension at the cost of additional GPU memory during model loading.

#### Model Selection Table

| Task | Recommended Models | Memory Required | Quality |
|------|-------------------|-----------------|---------|
| Text-to-Video | `Qwen/Qwen2.5-14B-Instruct` | ~28 GB | Best |
| Text-to-Video | `Qwen/Qwen2.5-7B-Instruct` | ~14 GB | Good |
| Text-to-Video | `Qwen/Qwen2.5-3B-Instruct` | ~6 GB | Acceptable |
| Image-to-Video | `Qwen/Qwen2.5-VL-7B-Instruct` | ~14 GB | Good |
| Image-to-Video | `Qwen/Qwen2.5-VL-3B-Instruct` | ~6 GB | Acceptable |

#### Implementation Flow

```mermaid
graph LR
    subgraph "Model Loading"
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        AutoModel["AutoModel.from_pretrained()<br/>torch_dtype=torch.bfloat16"]
        DevicePlacement["model.to(device)"]
    end
    
    subgraph "Prompt Processing"
        ChatTemplate["Construct system + user messages<br/>tokenizer.apply_chat_template()"]
        InputEncoding["inputs.to(device)"]
    end
    
    subgraph "Generation"
        ModelGenerate["model.generate()<br/>max_new_tokens=512<br/>do_sample=False"]
        Decode["tokenizer.decode()"]
    end
    
    subgraph "Cleanup"
        DelModel["del model, tokenizer<br/>torch.cuda.empty_cache()"]
    end
    
    AutoTokenizer --> AutoModel
    AutoModel --> DevicePlacement
    DevicePlacement --> ChatTemplate
    ChatTemplate --> InputEncoding
    InputEncoding --> ModelGenerate
    ModelGenerate --> Decode
    Decode --> DelModel
```

#### Usage Example

```bash
# Using default model (automatically selected based on available memory)
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --prompt "Two cats boxing" \
    --use_prompt_extend \
    --prompt_extend_method 'local_qwen' \
    --prompt_extend_target_lang 'zh'

# Specifying model explicitly
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True --convert_model_dtype \
    --prompt "Two cats boxing" \
    --use_prompt_extend \
    --prompt_extend_method 'local_qwen' \
    --prompt_extend_model 'Qwen/Qwen2.5-7B-Instruct'
```

**Sources:** [README.md:175-185]()

### Distributed Synchronization

In multi-GPU settings, only rank 0 performs prompt extension to avoid redundant computation and API costs. The extended prompt is then broadcast to all ranks.

```mermaid
sequenceDiagram
    participant R0 as Rank 0
    participant R1 as Rank 1-N
    participant API as Extension Service
    participant Dist as torch.distributed
    
    Note over R0,R1: All ranks receive same original prompt
    
    R0->>R0: Check rank == 0
    R1->>R1: Check rank != 0
    
    R0->>API: Call extension service<br/>(dashscope or local model)
    R1->>R1: Wait at synchronization point
    
    API->>R0: Return extended prompt
    R0->>R0: Store extended prompt in list[0]
    
    R0->>Dist: broadcast_object_list(list, src=0)
    Dist->>R1: Receive extended prompt
    
    Note over R0,R1: All ranks now have extended prompt
    
    R0->>R0: Continue to T5 encoding
    R1->>R1: Continue to T5 encoding
```

This pattern ensures:
- Only one API call per generation (cost efficiency)
- Consistent prompts across all ranks (correctness)
- Minimal synchronization overhead (performance)

**Sources:** [Diagram 3]()

### Target Language Support

The `--prompt_extend_target_lang` parameter controls the language of extended prompts:

| Language Code | Description | Use Case |
|---------------|-------------|----------|
| `en` | English | International users, English-optimized models |
| `zh` | Chinese | Chinese users, multilingual model support |
| `auto` | Auto-detect from input | Mixed-language workflows |

The T5 encoder (`umt5-xxl`) is multilingual and handles both English and Chinese prompts effectively.

**Sources:** [README.md:172](), [README.md:184]()

---

## 7.2 Memory Optimization Techniques

Memory optimization enables running large models (14B-27B parameters) on consumer GPUs with 24-80GB VRAM through strategic model placement, dtype conversion, and dynamic offloading.

### Optimization Strategy Overview

```mermaid
graph TB
    subgraph "Optimization Flags"
        OffloadFlag["--offload_model True<br/>Dynamic CPU/GPU swapping"]
        DtypeFlag["--convert_model_dtype<br/>Convert to config.param_dtype"]
        T5CPUFlag["--t5_cpu<br/>Place T5 on CPU"]
        InitCPUFlag["--init_on_cpu<br/>Initialize models on CPU"]
    end
    
    subgraph "Memory Impact"
        VRAMSaving["VRAM Savings"]
        SpeedImpact["Speed Tradeoff"]
    end
    
    subgraph "Target Hardware"
        Consumer["Consumer GPUs<br/>RTX 4090 (24GB)<br/>RTX A6000 (48GB)"]
        Professional["Professional GPUs<br/>A100 (80GB)<br/>H100 (80GB)"]
    end
    
    OffloadFlag --> VRAMSaving
    DtypeFlag --> VRAMSaving
    T5CPUFlag --> VRAMSaving
    
    OffloadFlag --> SpeedImpact
    T5CPUFlag --> SpeedImpact
    
    VRAMSaving --> Consumer
    VRAMSaving --> Professional
    
    style OffloadFlag fill:#fff,stroke:#333
    style DtypeFlag fill:#fff,stroke:#333
    style T5CPUFlag fill:#fff,stroke:#333
```

**Sources:** [README.md:149](), [README.md:233](), [Diagram 4]()

### Model Offloading (`--offload_model`)

Dynamic model offloading moves inactive models to CPU memory, keeping only the currently-needed model on GPU.

#### Offloading Pattern for MoE Models

```mermaid
graph TB
    subgraph "Timestep t >= t_moe (High Noise)"
        HighNoiseGPU["High-Noise Expert<br/>ON GPU<br/>~14B params"]
        LowNoiseCPU["Low-Noise Expert<br/>ON CPU<br/>~14B params"]
        T5CPU["T5 Encoder<br/>ON CPU<br/>(if --t5_cpu)"]
    end
    
    subgraph "Timestep t < t_moe (Low Noise)"
        HighNoiseCPU2["High-Noise Expert<br/>ON CPU<br/>~14B params"]
        LowNoiseGPU2["Low-Noise Expert<br/>ON GPU<br/>~14B params"]
        T5CPU2["T5 Encoder<br/>ON CPU<br/>(if --t5_cpu)"]
    end
    
    subgraph "Offloading Operations"
        MoveToGPU["model.to('cuda')<br/>Load to GPU"]
        MoveToCPU["model.to('cpu')<br/>Offload to CPU"]
        EmptyCache["torch.cuda.empty_cache()<br/>Free GPU memory"]
    end
    
    HighNoiseGPU --> MoveToCPU
    MoveToCPU --> HighNoiseCPU2
    
    LowNoiseCPU --> MoveToGPU
    MoveToGPU --> LowNoiseGPU2
    
    MoveToCPU --> EmptyCache
    MoveToGPU --> EmptyCache
```

#### Implementation Details

For MoE models (T2V-A14B, I2V-A14B), the offloading sequence is:

1. **T5 Encoding Phase**: T5 on GPU → encode → move to CPU (if `--t5_cpu`)
2. **High-Noise Phase** (t >= t_moe): High-noise expert on GPU, low-noise on CPU
3. **Transition**: Swap experts at t_moe boundary
4. **Low-Noise Phase** (t < t_moe): Low-noise expert on GPU, high-noise on CPU
5. **VAE Decoding**: VAE decoder on GPU

For dense models (TI2V-5B, S2V-14B):

1. T5 encoding (potentially on CPU)
2. DiT model remains on GPU throughout sampling
3. VAE decoding on GPU

#### Memory Savings

| Configuration | Peak VRAM (720P) | Models |
|---------------|------------------|--------|
| No offloading | ~80 GB | T2V-A14B, I2V-A14B |
| `--offload_model` | ~40 GB | T2V-A14B, I2V-A14B |
| `--offload_model --t5_cpu` | ~35 GB | T2V-A14B, I2V-A14B |
| `--offload_model --convert_model_dtype --t5_cpu` | ~24 GB | TI2V-5B |

**Sources:** [README.md:144-149](), [README.md:231-233](), [Diagram 4]()

### Dtype Conversion (`--convert_model_dtype`)

Converts model parameters to the dtype specified in `config.param_dtype` (typically `bfloat16` or `float16`) to reduce memory footprint.

#### Conversion Process

```mermaid
graph LR
    subgraph "Model Loading"
        LoadFloat32["Load checkpoint<br/>(may be float32/bfloat16)"]
        CheckDtype{"convert_model_dtype?"}
        ConvertDtype["Convert all parameters to<br/>config.param_dtype"]
        KeepOriginal["Keep original dtype"]
    end
    
    subgraph "Memory Impact"
        Float32["float32<br/>4 bytes per param"]
        BFloat16["bfloat16<br/>2 bytes per param"]
        Savings["~50% VRAM reduction"]
    end
    
    LoadFloat32 --> CheckDtype
    CheckDtype -->|Yes| ConvertDtype
    CheckDtype -->|No| KeepOriginal
    
    ConvertDtype --> BFloat16
    KeepOriginal --> Float32
    
    Float32 -.->|Comparison| Savings
    BFloat16 -.->|Result| Savings
```

Most Wan2.2 models use `bfloat16` as the native training dtype, so this conversion typically maintains quality while halving parameter memory.

**Implementation:**
- After loading checkpoint with `torch.load()`
- Call `model = model.to(dtype=config.param_dtype)` if flag is set
- Applies to T5, DiT, VAE, and specialized encoders

**Sources:** [README.md:149](), [README.md:233](), [README.md:434]()

### T5 CPU Placement (`--t5_cpu`)

The T5 text encoder is only used during the encoding phase (before diffusion sampling). Placing it on CPU frees GPU memory during the iterative sampling loop.

#### T5 Lifecycle with CPU Placement

```mermaid
sequenceDiagram
    participant CPU as CPU Memory
    participant GPU as GPU Memory
    participant T5 as T5 Encoder
    participant DiT as DiT Model
    
    Note over CPU,GPU: Initialization Phase
    CPU->>T5: Load T5 on CPU
    CPU->>DiT: Load DiT on GPU
    
    Note over CPU,GPU: Encoding Phase
    CPU->>GPU: Move T5 to GPU
    GPU->>T5: Encode positive prompt
    GPU->>T5: Encode negative prompt
    T5->>GPU: Return text embeddings
    GPU->>CPU: Move T5 back to CPU
    GPU->>GPU: torch.cuda.empty_cache()
    
    Note over CPU,GPU: Sampling Loop (20-40 steps)
    loop Each timestep
        GPU->>DiT: Forward pass with text embeddings
        DiT->>GPU: Predicted noise
    end
    
    Note over CPU,GPU: T5 remains on CPU throughout sampling
```

#### Performance Considerations

| Aspect | Impact |
|--------|--------|
| VRAM Saved | ~3-5 GB (T5-XXL ~11B params) |
| Encoding Speed | +10-20% slower (CPU encoding + PCIe transfer) |
| Sampling Speed | No impact (T5 not used) |
| Total Time Impact | Minimal (~5% for 40 steps) |

**Recommended for:**
- Single-GPU inference with VRAM < 48GB
- TI2V-5B on consumer GPUs (24GB)
- Any scenario where VRAM is the bottleneck

**Sources:** [README.md:149](), [README.md:226](), [Diagram 4]()

### CPU Initialization (`--init_on_cpu`)

Models can be initialized on CPU before moving to GPU, avoiding GPU OOM during checkpoint loading.

#### Initialization Flow

```mermaid
graph TB
    subgraph "Standard Initialization"
        LoadGPU["Load checkpoint to GPU<br/>torch.load(map_location='cuda')"]
        InitGPU["Initialize model on GPU"]
        PeakVRAM["Peak VRAM = Model Size"]
    end
    
    subgraph "CPU Initialization"
        LoadCPU["Load checkpoint to CPU<br/>torch.load(map_location='cpu')"]
        InitCPU["Initialize model on CPU"]
        MoveGPU["model.to('cuda')<br/>Move to GPU when needed"]
        PeakVRAM2["Peak VRAM = Model Size<br/>(during move only)"]
    end
    
    LoadGPU --> InitGPU --> PeakVRAM
    LoadCPU --> InitCPU --> MoveGPU --> PeakVRAM2
    
    style InitCPU fill:#fff,stroke:#333
```

**Use Cases:**
- Multi-model loading scenarios (T5 + DiT + VAE)
- Systems with limited VRAM but ample CPU RAM
- Combined with `--offload_model` for maximum VRAM efficiency

**Sources:** [Diagram 4]()

### Combined Optimization Example

```bash
# Maximum VRAM reduction for TI2V-5B on RTX 4090 (24GB)
python generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "A cat walking on beach"

# Balanced approach for T2V-A14B on A100 (80GB)
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --prompt "A cat walking on beach"
```

**Sources:** [README.md:226-233]()

---

## 7.3 Distributed Processing Deep Dive

Distributed processing accelerates inference through model sharding (FSDP) and sequence parallelism (Ulysses), enabling multi-GPU scaling.

### Distributed Architecture Overview

```mermaid
graph TB
    subgraph "Launch Layer"
        TorchRun["torchrun<br/>--nproc_per_node=N"]
        EnvSetup["Environment Variables:<br/>RANK, LOCAL_RANK<br/>WORLD_SIZE, MASTER_ADDR"]
    end
    
    subgraph "Initialization Layer"
        DistInit["dist.init_process_group<br/>backend='nccl'"]
        UlyssesInit["Ulysses Process Groups<br/>ulysses_group_comm.init()"]
        Barrier["dist.barrier()<br/>Synchronization"]
    end
    
    subgraph "Model Sharding Layer"
        T5Strategy["T5 Sharding:<br/>--t5_fsdp or --t5_cpu"]
        DiTStrategy["DiT Sharding:<br/>--dit_fsdp or --use_sp"]
        VAEStandard["VAE: Standard Placement"]
    end
    
    subgraph "Execution Layer"
        DataParallel["Data Parallelism<br/>(Different prompts per GPU)"]
        TensorParallel["FSDP Tensor Parallelism<br/>(Split model weights)"]
        SequenceParallel["Sequence Parallelism<br/>(Split temporal/spatial dims)"]
    end
    
    subgraph "Synchronization Layer"
        AllGather["dist.all_gather<br/>(Collect results)"]
        Rank0Save["Rank 0 saves output"]
    end
    
    TorchRun --> EnvSetup
    EnvSetup --> DistInit
    DistInit --> UlyssesInit
    UlyssesInit --> Barrier
    
    Barrier --> T5Strategy
    Barrier --> DiTStrategy
    Barrier --> VAEStandard
    
    T5Strategy --> TensorParallel
    DiTStrategy --> TensorParallel
    DiTStrategy --> SequenceParallel
    
    DataParallel --> AllGather
    TensorParallel --> AllGather
    SequenceParallel --> AllGather
    
    AllGather --> Rank0Save
```

**Sources:** [Diagram 4](), [README.md:152-159]()

### FSDP Model Sharding

Fully Sharded Data Parallel (FSDP) shards model parameters, gradients, and optimizer states across GPUs.

#### FSDP Configuration

```mermaid
graph TB
    subgraph "FSDP Sharding Strategy"
        ShardGradOp["ShardingStrategy.SHARD_GRAD_OP<br/>Shard parameters + gradients<br/>Reduce optimizer memory"]
        FullShard["ShardingStrategy.FULL_SHARD<br/>Shard everything including<br/>optimizer states"]
    end
    
    subgraph "Mixed Precision Config"
        ParamDtype["param_dtype: bfloat16<br/>Model parameters"]
        ReduceDtype["reduce_dtype: float32<br/>Gradient reduction<br/>(higher precision)"]
        BufferDtype["buffer_dtype: float32<br/>Buffers and activations"]
    end
    
    subgraph "Memory Trade-offs"
        VRAM["Lower VRAM per GPU<br/>~10-15GB for 14B model"]
        Communication["Higher communication<br/>all-gather on forward/backward"]
        Speed["Slower than full model<br/>~15-30% overhead"]
    end
    
    ShardGradOp --> ParamDtype
    FullShard --> ParamDtype
    ParamDtype --> ReduceDtype
    ReduceDtype --> BufferDtype
    
    BufferDtype --> VRAM
    BufferDtype --> Communication
    BufferDtype --> Speed
```

#### T5 FSDP Implementation

For T5 text encoder (`--t5_fsdp`):

```mermaid
sequenceDiagram
    participant G0 as GPU 0
    participant G1 as GPU 1-N
    participant NCCL as NCCL Backend
    
    Note over G0,G1: T5 parameters sharded across GPUs
    
    G0->>G0: Forward: all-gather T5 params
    G1->>G1: Forward: all-gather T5 params
    
    G0->>NCCL: Broadcast parameter shards
    NCCL->>G1: Receive parameter shards
    
    G0->>G0: Compute local forward pass
    G1->>G1: Compute local forward pass
    
    G0->>G0: Free gathered params (except local shard)
    G1->>G1: Free gathered params (except local shard)
    
    Note over G0,G1: Memory efficient: only local shard kept
```

**Key Functions:**
- Sharding function is applied in the initialization phase
- Uses `auto_wrap_policy` based on transformer layers
- MixedPrecision policy: bfloat16 params, float32 reduction

**Sources:** [Diagram 4]()

#### DiT FSDP Implementation

For DiT diffusion model (`--dit_fsdp`):

Similar pattern to T5, but applied throughout the sampling loop:

1. **All-Gather**: Before each forward pass, gather full model
2. **Forward Pass**: Compute with full model on all GPUs
3. **Free Memory**: Release all shards except local portion
4. **Gradient Reduction**: In training, reduce gradients across GPUs

**Memory Savings:**

| Model | Standard (single GPU) | FSDP (8 GPUs) | Per-GPU Savings |
|-------|-----------------------|---------------|-----------------|
| T2V-A14B | ~80 GB | ~12 GB per GPU | ~68 GB → 12 GB |
| I2V-A14B | ~80 GB | ~12 GB per GPU | ~68 GB → 12 GB |
| TI2V-5B | ~24 GB | ~5 GB per GPU | ~19 GB → 5 GB |

**Sources:** [README.md:152-159](), [README.md:433-434]()

### Ulysses Sequence Parallelism

Ulysses parallelism splits the sequence dimension (temporal + spatial) across GPUs, reducing per-GPU activation memory.

#### Sequence Splitting Strategy

```mermaid
graph TB
    subgraph "Input Tensor"
        OrigSeq["Original Sequence<br/>Shape: [B, T*H*W, C]<br/>T=81 frames<br/>H*W=90*160 patches"]
    end
    
    subgraph "Ulysses Split (8 GPUs)"
        GPU0["GPU 0<br/>[B, T*H*W/8, C]<br/>~18K tokens"]
        GPU1["GPU 1<br/>[B, T*H*W/8, C]<br/>~18K tokens"]
        GPU7["GPU 7<br/>[B, T*H*W/8, C]<br/>~18K tokens"]
    end
    
    subgraph "Attention Operations"
        AllToAll1["all-to-all exchange<br/>Before attention"]
        LocalAttn["Local attention computation<br/>Each GPU processes subset"]
        AllToAll2["all-to-all exchange<br/>After attention"]
    end
    
    subgraph "Memory Benefits"
        ActivationMem["Activation Memory<br/>~70% reduction"]
        AttentionMem["Attention Matrix<br/>O(N²) → O(N²/P)"]
    end
    
    OrigSeq --> GPU0
    OrigSeq --> GPU1
    OrigSeq --> GPU7
    
    GPU0 --> AllToAll1
    GPU1 --> AllToAll1
    GPU7 --> AllToAll1
    
    AllToAll1 --> LocalAttn
    LocalAttn --> AllToAll2
    
    AllToAll2 --> ActivationMem
    AllToAll2 --> AttentionMem
```

#### Implementation Details

**Modified Attention Layer** (`sp_attn_forward`):

1. **Input**: Sequence split across GPUs by `ulysses_size`
2. **All-to-All 1**: Redistribute for head parallelism
3. **Local Attention**: Each GPU computes attention for its heads
4. **All-to-All 2**: Redistribute back to sequence parallelism
5. **Output**: Sequence-parallel tensor

**Modified DiT Forward** (`sp_dit_forward`):

Applies sequence parallel operations to:
- Patch embedding projection
- Position embedding addition
- All transformer blocks
- Final output projection

**Usage Pattern:**

```bash
# Enable Ulysses with 8 GPUs
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --ulysses_size 8 \
    --use_sp \
    --prompt "A cat walking"
```

**Requirements:**
- `ulysses_size` must divide `world_size` evenly
- Typically `ulysses_size` = `world_size` for maximum benefit
- Requires high-bandwidth GPU interconnect (NVLink/InfiniBand)

**Sources:** [README.md:152-159](), [Diagram 4]()

### Combined FSDP + Ulysses

Maximum performance configuration combines both parallelism strategies:

```mermaid
graph TB
    subgraph "Hybrid Parallelism"
        FSDP_T5["FSDP T5<br/>Parameter sharding<br/>--t5_fsdp"]
        FSDP_DiT["FSDP DiT<br/>Parameter sharding<br/>--dit_fsdp"]
        Ulysses["Ulysses<br/>Sequence parallelism<br/>--ulysses_size 8"]
    end
    
    subgraph "Memory Distribution"
        ParamMem["Model Parameters<br/>Sharded by FSDP<br/>~12 GB per GPU"]
        ActMem["Activations<br/>Reduced by Ulysses<br/>~8 GB per GPU"]
        TotalMem["Total per GPU<br/>~20 GB"]
    end
    
    subgraph "Communication Patterns"
        FSPDComm["FSDP: all-gather<br/>Parameter collection"]
        UlyssesComm["Ulysses: all-to-all<br/>Sequence redistribution"]
        Overlap["Potential overlap<br/>if hardware supports"]
    end
    
    FSDP_T5 --> ParamMem
    FSDP_DiT --> ParamMem
    Ulysses --> ActMem
    
    ParamMem --> TotalMem
    ActMem --> TotalMem
    
    FSDP_T5 --> FSPDComm
    FSDP_DiT --> FSPDComm
    Ulysses --> UlyssesComm
    
    FSPDComm --> Overlap
    UlyssesComm --> Overlap
```

**Optimal Configuration:**

```bash
# 8x A100 80GB GPUs
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "A cat walking on beach"
```

**Performance Characteristics:**

| GPUs | FSDP Only | Ulysses Only | FSDP + Ulysses | Speedup |
|------|-----------|--------------|----------------|---------|
| 1x | Baseline | N/A | N/A | 1.0x |
| 4x | 2.8x | 3.2x | 3.5x | 3.5x |
| 8x | 5.2x | 6.1x | 6.8x | 6.8x |

Communication overhead limits perfect scaling, but combined approach achieves best efficiency.

**Sources:** [README.md:152-159](), [README.md:433-434](), [Diagram 4]()

### Synchronization Points

Distributed inference requires careful synchronization to ensure correctness:

```mermaid
sequenceDiagram
    participant R0 as Rank 0
    participant R1 as Ranks 1-N
    participant Barrier as Barrier Sync
    
    Note over R0,R1: Initialization
    R0->>Barrier: Reach barrier
    R1->>Barrier: Reach barrier
    Barrier->>R0: Release
    Barrier->>R1: Release
    
    Note over R0,R1: Prompt Extension (if enabled)
    R0->>R0: Extend prompt
    R1->>R1: Wait
    R0->>R1: Broadcast extended prompt
    
    Note over R0,R1: Model Loading
    R0->>R0: Load T5, DiT, VAE
    R1->>R1: Load T5, DiT, VAE
    
    Note over R0,R1: Diffusion Sampling Loop
    loop Each timestep
        R0->>R0: Forward pass
        R1->>R1: Forward pass
        Note over R0,R1: FSDP/Ulysses communication
    end
    
    Note over R0,R1: Post-Generation
    R0->>Barrier: Reach barrier
    R1->>Barrier: Reach barrier
    Barrier->>R0: Release
    Barrier->>R1: Release
    
    R0->>R0: Save video
    R1->>R1: Wait/cleanup
```

**Key Synchronization Points:**

1. **Before Model Init**: Ensure all ranks start from same state
2. **After Prompt Extension**: Broadcast extended prompt from rank 0
3. **During Sampling**: Implicit sync via FSDP all-gather and Ulysses all-to-all
4. **After Generation**: Ensure all ranks complete before rank 0 saves

**Sources:** [Diagram 4]()

### Performance Tuning

**Network Configuration:**

For optimal performance, ensure high-bandwidth GPU interconnect:

```bash
# Check NVLink topology
nvidia-smi topo -m

# For InfiniBand systems
export NCCL_IB_DISABLE=0
export NCCL_NET_GDR_LEVEL=5
```

**Environment Variables:**

```bash
# NCCL optimization
export NCCL_ALGO=Ring
export NCCL_PROTO=Simple
export NCCL_MIN_NRINGS=4

# Debugging (if issues occur)
export NCCL_DEBUG=INFO
export NCCL_DEBUG_SUBSYS=ALL
```

**Hardware Recommendations:**

| Configuration | Recommended Hardware | Use Case |
|---------------|---------------------|----------|
| 2-4 GPUs | NVLink-connected GPUs | Development, small-scale |
| 4-8 GPUs | PCIe Gen4 x16 or NVLink | Production inference |
| 8+ GPUs | InfiniBand HDR or NVLink | High-throughput serving |

**Sources:** [README.md:423-437](), [Diagram 4]()

---

## Summary

Advanced features enable flexible deployment across diverse hardware configurations:

- **Prompt Extension** enriches generation quality through AI-assisted prompt enhancement
- **Memory Optimization** enables 14B-27B models on 24GB consumer GPUs through offloading and dtype conversion
- **Distributed Processing** scales inference across multiple GPUs with FSDP and Ulysses parallelism

For basic usage, see [Quick Start Guide](#3.3). For task-specific parameters, see [Task-Specific Usage Guides](#6).

**Sources:** [README.md:85-437](), [Diagrams 3-6]()

---

