<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanoGPT · page 6 Using nanoGPT · fetched 2026-11-26 -->

# Using nanoGPT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This page provides practical workflows for using nanoGPT. It covers common usage patterns including training from scratch, finetuning pretrained models, text generation, and performance benchmarking. The system is designed for simplicity: `train.py` (~300 lines) handles all training scenarios, `sample.py` performs text generation, and `bench.py` measures performance.

For step-by-step guides on specific tasks, see:
- **6.1 Training a Character-Level Model** - Quick start on consumer hardware
- **6.2 Reproducing GPT-2** - Large-scale multi-GPU training workflow
- **6.3 Finetuning Pretrained Models** - Adapting GPT-2 to custom datasets
- **6.4 Text Generation and Sampling** - Using `sample.py` for inference
- **6.5 Benchmarking Performance** - Measuring training speed and MFU

## Core System Workflow

The nanoGPT workflow consists of four stages: data preparation, configuration, training, and inference. Each stage uses specific scripts and produces well-defined outputs.

**Complete Workflow Diagram**

```mermaid
graph TB
    subgraph DataPrep["1. Data Preparation"]
        RawText["Raw Text Files"] -->|"prepare.py"| PrepScript["data/{dataset}/prepare.py"]
        PrepScript -->|"produces"| BinFiles["train.bin + val.bin<br/>(np.uint16 arrays)"]
        PrepScript -->|"may produce"| MetaPkl["meta.pkl<br/>(vocab_size, stoi, itos)"]
    end
    
    subgraph ConfigLayer["2. Configuration"]
        ConfigFile["config/*.py<br/>(e.g., train_gpt2.py)"] -->|"exec() in"| ConfigSys["configurator.py"]
        CLIArgs["Command Line Args<br/>(--batch_size, --device, etc.)"] -->|"overrides"| ConfigSys
        ConfigSys -->|"updates globals()"| FinalConfig["Final Configuration<br/>(injected into train.py)"]
    end
    
    subgraph Training["3. Training Loop"]
        FinalConfig -->|"configures"| TrainScript["train.py"]
        BinFiles -->|"np.memmap()"| GetBatch["get_batch()<br/>[train.py:116-131]"]
        MetaPkl -->|"loads vocab_size"| ModelInit["Model Initialization<br/>[train.py:137-193]"]
        GetBatch -->|"feeds"| TrainScript
        ModelInit -->|"creates"| GPTModel["GPT(gptconf)<br/>[model.py]"]
        GPTModel -->|"wrapped by"| TrainScript
        TrainScript -->|"saves"| Checkpoint["out_dir/ckpt.pt<br/>(model, optimizer, config)"]
    end
    
    subgraph Inference["4. Text Generation"]
        Checkpoint -->|"torch.load()"| SampleScript["sample.py"]
        UserPrompt["User Prompt<br/>(--start or FILE:)"] -->|"tiktoken.encode()"| SampleScript
        MetaPkl -->|"loads tokenizer"| SampleScript
        SampleScript -->|"model.generate()"| GenLoop["generate() loop<br/>[model.py:303-337]"]
        GenLoop -->|"tiktoken.decode()"| OutputText["Generated Text"]
    end
    
    BinFiles --> GetBatch
    Checkpoint --> SampleScript
```

Sources: [train.py:1-337](), [sample.py:1-89](), [configurator.py](), [README.md:36-204]()

## Execution Modes

nanoGPT supports multiple execution modes depending on available hardware and training objectives. All modes use the same `train.py` script with different invocation patterns.

**Execution Modes and Commands**

```mermaid
graph TB
    subgraph SingleGPU["Single GPU Mode"]
        CMD1["python train.py config/train_shakespeare_char.py"]
        CMD1 --> Init1["ddp = False<br/>[train.py:82]"]
        Init1 --> Device1["device = 'cuda'<br/>[train.py:72]"]
        Device1 --> Model1["model.to(device)<br/>[train.py:193]"]
    end
    
    subgraph MultiGPU["Multi-GPU Single Node (DDP)"]
        CMD2["torchrun --nproc_per_node=8 train.py"]
        CMD2 --> Init2["init_process_group(backend='nccl')<br/>[train.py:84]"]
        Init2 --> Rank2["ddp_rank = RANK<br/>ddp_local_rank = LOCAL_RANK<br/>[train.py:85-86]"]
        Rank2 --> Device2["device = f'cuda:{ddp_local_rank}'<br/>[train.py:88]"]
        Device2 --> Wrap2["DDP(model, device_ids=[ddp_local_rank])<br/>[train.py:212]"]
    end
    
    subgraph MultiNode["Multi-Node Cluster"]
        CMD3["torchrun --nnodes=2 --node_rank=0<br/>--master_addr=X.X.X.X train.py"]
        CMD3 --> Init3["init_process_group(backend='nccl')<br/>[train.py:84]"]
        Init3 --> World3["ddp_world_size = WORLD_SIZE<br/>[train.py:87]"]
        World3 --> GradAccum["gradient_accumulation_steps //= ddp_world_size<br/>[train.py:95]"]
    end
    
    subgraph CPU["CPU Debug Mode"]
        CMD4["python train.py --device=cpu --compile=False"]
        CMD4 --> Device4["device = 'cpu'<br/>compile = False<br/>[train.py:72,74]"]
        Device4 --> Context4["ctx = nullcontext()<br/>[train.py:112]"]
    end
    
    subgraph AppleSilicon["Apple Silicon"]
        CMD5["python train.py --device=mps"]
        CMD5 --> Device5["device = 'mps'<br/>[train.py:72]"]
        Device5 --> Accel5["Metal Performance Shaders<br/>(GPU acceleration)"]
    end
```

**Mode Comparison Table**

| Mode | Command | Use Case | DDP Enabled | Typical Training Time (124M GPT-2) |
|------|---------|----------|-------------|-----------------------------------|
| Single GPU | `python train.py` | Development, small models | No | Weeks |
| Multi-GPU (1 node) | `torchrun --nproc_per_node=8` | Production training | Yes | ~4 days (8xA100) |
| Multi-Node | `torchrun --nnodes=N` | Very large models | Yes | Days (depends on cluster) |
| CPU | `--device=cpu --compile=False` | Debugging, no GPU available | No | Extremely slow |
| Apple MPS | `--device=mps` | MacBook development | No | 2-3x faster than CPU |

Sources: [train.py:1-17](), [train.py:82-100](), [train.py:210-212](), [README.md:82-106](), [README.md:123-132]()

## Key Configuration Parameters

Both `train.py` and `sample.py` accept configuration through files and command-line overrides. The configuration system uses `configurator.py` [configurator.py:1-31]() to merge defaults, config files, and CLI arguments.

**Training Parameters**

| Parameter | Description | Default | Defined At |
|-----------|-------------|---------|------------|
| `out_dir` | Checkpoint output directory | `'out'` | [train.py:35]() |
| `init_from` | Model initialization | `'scratch'` | [train.py:41]() |
| `dataset` | Dataset name (subdirectory in data/) | `'openwebtext'` | [train.py:47]() |
| `batch_size` | Batch size per GPU | `12` | [train.py:49]() |
| `block_size` | Context length (max sequence length) | `1024` | [train.py:50]() |
| `n_layer` | Number of transformer layers | `12` | [train.py:52]() |
| `n_head` | Number of attention heads | `12` | [train.py:53]() |
| `n_embd` | Embedding dimension | `768` | [train.py:54]() |
| `learning_rate` | Maximum learning rate | `6e-4` | [train.py:58]() |
| `max_iters` | Total training iterations | `600000` | [train.py:59]() |
| `gradient_accumulation_steps` | Gradient accumulation | `40` | [train.py:48]() |
| `device` | Device: 'cuda', 'cpu', 'mps' | `'cuda'` | [train.py:72]() |
| `compile` | Use torch.compile() | `True` | [train.py:74]() |
| `dtype` | Data type: 'float32', 'bfloat16', 'float16' | `'bfloat16'` | [train.py:73]() |

**Sampling Parameters**

| Parameter | Description | Default | Defined At |
|-----------|-------------|---------|------------|
| `init_from` | Model source: 'resume', 'gpt2', 'gpt2-xl' | `'resume'` | [sample.py:12]() |
| `out_dir` | Directory containing ckpt.pt | `'out'` | [sample.py:11]() |
| `start` | Prompt text or FILE:path | `"\n"` | [sample.py:13]() |
| `num_samples` | Number of samples to generate | `10` | [sample.py:14]() |
| `max_new_tokens` | Maximum tokens to generate | `500` | [sample.py:15]() |
| `temperature` | Sampling temperature (0.0 = greedy) | `0.8` | [sample.py:16]() |
| `top_k` | Top-k filtering (0 = disabled) | `200` | [sample.py:17]() |
| `seed` | Random seed for reproducibility | `1337` | [sample.py:18]() |
| `device` | Device: 'cuda', 'cpu', 'mps' | `'cuda'` | [sample.py:19]() |

Sources: [train.py:33-74](), [sample.py:11-23](), [configurator.py:1-31]()

## Configuration System

nanoGPT uses a three-tier configuration system implemented by `configurator.py`. Configuration values are resolved in the following priority order (highest to lowest):

1. **Command-line arguments** (highest priority)
2. **Configuration file** (e.g., `config/train_gpt2.py`)
3. **Default values in script** (lowest priority)

**Configuration Resolution Process**

```mermaid
graph LR
    subgraph Defaults["1. Script Defaults"]
        ScriptVars["train.py lines 34-74<br/>out_dir = 'out'<br/>batch_size = 12<br/>learning_rate = 6e-4<br/>..."]
    end
    
    subgraph ConfigFile["2. Config File Override"]
        ConfigExec["exec(open('config_file.py').read())<br/>[train.py:77]"]
        ConfigExec --> ConfigVars["Example: train_gpt2.py<br/>dataset = 'openwebtext'<br/>batch_size = 12<br/>n_layer = 12"]
    end
    
    subgraph CLIOverride["3. CLI Override"]
        Configurator["exec(open('configurator.py').read())<br/>[train.py:77]"]
        Configurator --> CLIParse["sys.argv parsing<br/>--batch_size=8<br/>--learning_rate=1e-4"]
        CLIParse --> GlobalsUpdate["globals()[key] = value<br/>[configurator.py]"]
    end
    
    ScriptVars --> ConfigExec
    ConfigVars --> Configurator
    GlobalsUpdate --> FinalConfig["Final Configuration<br/>injected into train.py globals()"]
    
    FinalConfig --> TrainLoop["Training Loop<br/>[train.py:249-333]"]
```

**Example Usage**

```bash
# Use only defaults
python train.py

# Use config file (overrides defaults)
python train.py config/train_shakespeare_char.py

# Use config file + CLI overrides (CLI overrides both)
python train.py config/train_gpt2.py --batch_size=8 --max_iters=5000 --device=cpu

# Multiple overrides
python train.py config/train_shakespeare_char.py \
    --out_dir=out-custom \
    --n_layer=8 \
    --n_head=8 \
    --n_embd=512 \
    --max_iters=10000
```

Sources: [train.py:76-78](), [configurator.py:1-31](), [README.md:45-49](), [README.md:84-86]()

## Data Preparation Requirements

Before training, raw text must be preprocessed into binary token files. Each dataset in `data/` includes a `prepare.py` script that handles downloading and tokenization.

**Data Preparation Commands**

```bash
# Character-level Shakespeare (~1MB, produces ~1M tokens)
python data/shakespeare_char/prepare.py

# Token-level Shakespeare (GPT-2 BPE, produces ~338K tokens)
python data/shakespeare/prepare.py

# OpenWebText (downloads ~54GB, produces ~9B tokens)
python data/openwebtext/prepare.py
```

**Expected Output Files**

Each `prepare.py` script produces:
- `train.bin` - Training data as `np.uint16` array
- `val.bin` - Validation data as `np.uint16` array  
- `meta.pkl` (optional) - Vocabulary metadata (for character-level tokenization)

**Data Loading in Training**

The training script loads data using memory-mapped files for efficiency:

```python
# From train.py:116-131
def get_batch(split):
    if split == 'train':
        data = np.memmap(os.path.join(data_dir, 'train.bin'), dtype=np.uint16, mode='r')
    else:
        data = np.memmap(os.path.join(data_dir, 'val.bin'), dtype=np.uint16, mode='r')
    ix = torch.randint(len(data) - block_size, (batch_size,))
    x = torch.stack([torch.from_numpy((data[i:i+block_size]).astype(np.int64)) for i in ix])
    y = torch.stack([torch.from_numpy((data[i+1:i+1+block_size]).astype(np.int64)) for i in ix])
```

The `get_batch()` function [train.py:116-131]() recreates the memory map on each call to avoid memory leaks, samples random subsequences of length `block_size`, and creates input-target pairs where targets are offset by one token.

Sources: [train.py:115-131](), [README.md:37-41](), [README.md:109-115](), [README.md:160-161]()

## Model Initialization Methods

nanoGPT supports three initialization methods controlled by the `init_from` parameter [train.py:41]():

**Initialization Methods**

| Method | When to Use | Initialization Source | Code Reference |
|--------|-------------|----------------------|----------------|
| `scratch` | Training new models from random weights | `GPT(GPTConfig(**model_args))` | [train.py:149-157]() |
| `resume` | Continue interrupted training | `torch.load(ckpt.pt)` | [train.py:158-180]() |
| `gpt2*` | Finetuning or transfer learning | `GPT.from_pretrained(init_from)` | [train.py:181-188]() |

**Initialization Flow**

```mermaid
graph TB
    InitParam["init_from parameter<br/>[train.py:41]"]
    
    InitParam -->|"'scratch'"| Scratch["Initialize from scratch<br/>[train.py:149-157]"]
    InitParam -->|"'resume'"| Resume["Resume from checkpoint<br/>[train.py:158-180]"]
    InitParam -->|"'gpt2', 'gpt2-medium',<br/>'gpt2-large', 'gpt2-xl'"| Pretrained["Load pretrained<br/>[train.py:181-188]"]
    
    subgraph ScratchFlow["Scratch Initialization"]
        Scratch --> MetaCheck["Check meta.pkl for vocab_size<br/>[train.py:138-144]"]
        MetaCheck --> CreateConfig["gptconf = GPTConfig(**model_args)<br/>[train.py:156]"]
        CreateConfig --> CreateModel["model = GPT(gptconf)<br/>[train.py:157]"]
    end
    
    subgraph ResumeFlow["Resume Initialization"]
        Resume --> LoadCkpt["checkpoint = torch.load(ckpt_path)<br/>[train.py:162]"]
        LoadCkpt --> ExtractArgs["checkpoint_model_args = checkpoint['model_args']<br/>[train.py:163]"]
        ExtractArgs --> CreateConfig2["gptconf = GPTConfig(**model_args)<br/>[train.py:169]"]
        CreateConfig2 --> CreateModel2["model = GPT(gptconf)<br/>[train.py:170]"]
        CreateModel2 --> LoadState["model.load_state_dict(checkpoint['model'])<br/>[train.py:178]"]
        LoadState --> RestoreIter["iter_num = checkpoint['iter_num']<br/>[train.py:179]"]
    end
    
    subgraph PretrainedFlow["Pretrained Initialization"]
        Pretrained --> FromPretrained["model = GPT.from_pretrained(init_from, override_args)<br/>[train.py:185]"]
        FromPretrained --> HFDownload["Downloads from HuggingFace<br/>[model.py:226-267]"]
        HFDownload --> LoadWeights["Loads OpenAI GPT-2 weights<br/>[model.py:268-280]"]
    end
    
    CreateModel --> FinalModel["model.to(device)<br/>[train.py:193]"]
    RestoreIter --> FinalModel
    LoadWeights --> FinalModel
```

Sources: [train.py:137-193](), [model.py:226-280](), [sample.py:34-53](), [README.md:158-165]()

## Training Loop Structure

The main training loop [train.py:249-333]() implements a standard supervised learning iteration with gradient accumulation, mixed precision, and periodic evaluation.

**Training Iteration Flow**

```mermaid
graph TB
    Start["Start Training Loop<br/>[train.py:255]"]
    
    Start --> SetLR["Update learning rate<br/>lr = get_lr(iter_num)<br/>[train.py:258-260]"]
    
    SetLR --> CheckEval{"iter_num % eval_interval == 0?<br/>[train.py:263]"}
    
    CheckEval -->|"Yes"| Evaluate["estimate_loss()<br/>[train.py:215-228]<br/>Evaluates on train + val"]
    Evaluate --> LogMetrics["Log to console/wandb<br/>[train.py:265-273]"]
    LogMetrics --> CheckSave{"val loss improved or<br/>always_save_checkpoint?<br/>[train.py:274]"}
    CheckSave -->|"Yes"| SaveCkpt["Save checkpoint dict:<br/>model, optimizer, config<br/>[train.py:277-286]"]
    CheckSave -->|"No"| GradAccum
    SaveCkpt --> GradAccum
    
    CheckEval -->|"No"| GradAccum["Gradient Accumulation Loop<br/>for micro_step in range(gradient_accumulation_steps)<br/>[train.py:292]"]
    
    GradAccum --> SyncCtrl["Control DDP grad sync<br/>model.require_backward_grad_sync<br/>[train.py:298]"]
    SyncCtrl --> Forward["Forward pass with autocast<br/>logits, loss = model(X, Y)<br/>[train.py:299-301]"]
    Forward --> Scale["Scale loss / gradient_accumulation_steps<br/>[train.py:301]"]
    Scale --> Prefetch["Async prefetch next batch<br/>X, Y = get_batch('train')<br/>[train.py:303]"]
    Prefetch --> Backward["Backward pass<br/>scaler.scale(loss).backward()<br/>[train.py:305]"]
    
    Backward --> CheckLastMicro{"Last micro step?<br/>[train.py:292]"}
    CheckLastMicro -->|"No"| GradAccum
    CheckLastMicro -->|"Yes"| GradClip["Gradient clipping<br/>clip_grad_norm_()<br/>[train.py:307-309]"]
    
    GradClip --> OptStep["Optimizer step<br/>scaler.step(optimizer)<br/>[train.py:311-312]"]
    OptStep --> ZeroGrad["Zero gradients<br/>optimizer.zero_grad(set_to_none=True)<br/>[train.py:314]"]
    
    ZeroGrad --> Timing["Calculate timing + MFU<br/>[train.py:316-327]"]
    Timing --> Increment["iter_num += 1<br/>[train.py:328]"]
    
    Increment --> CheckDone{"iter_num > max_iters?<br/>[train.py:332]"}
    CheckDone -->|"No"| SetLR
    CheckDone -->|"Yes"| End["End Training<br/>destroy_process_group()<br/>[train.py:335-336]"]
```

**Key Training Functions**

- **`get_batch(split)`** [train.py:116-131]() - Memory-mapped data loading with random sampling
- **`estimate_loss()`** [train.py:215-228]() - Computes average loss over `eval_iters` batches
- **`get_lr(it)`** [train.py:231-242]() - Cosine decay schedule with linear warmup
- **Main loop** [train.py:255-333]() - Training iteration with gradient accumulation

Sources: [train.py:116-131](), [train.py:215-242](), [train.py:249-336]()

## Hardware and Performance Considerations

**Hardware Requirements by Model Size**

| Model | Parameters | Context | Batch Size | Hardware | Training Time | Validation Loss |
|-------|------------|---------|------------|----------|---------------|----------------|
| Baby GPT (char) | 10.7M | 256 | 64 | CPU/Single GPU | ~3 min (A100) | 1.47 |
| Baby GPT (char, small) | ~0.8M | 64 | 12 | CPU | ~3 min (CPU) | 1.88 |
| GPT-2 124M | 124M | 1024 | 12x8 GPUs | 8x A100 40GB | ~4 days | 2.85 |
| GPT-2 Medium | 350M | 1024 | Variable | 8x A100 40GB | ~1 week | 2.84 |
| GPT-2 XL | 1558M | 1024 | Variable | Multi-node cluster | Weeks | 2.54 |

**Device-Specific Settings**

```bash
# NVIDIA GPU (default)
python train.py config/train_gpt2.py

# CPU (debugging only - very slow)
python train.py config/train_shakespeare_char.py \
    --device=cpu \
    --compile=False \
    --eval_iters=20 \
    --block_size=64 \
    --batch_size=12 \
    --n_layer=4 \
    --max_iters=2000

# Apple Silicon (Metal Performance Shaders)
python train.py config/train_shakespeare_char.py \
    --device=mps

# Multi-GPU with NCCL
torchrun --standalone --nproc_per_node=8 train.py config/train_gpt2.py

# Multi-GPU without Infiniband
NCCL_IB_DISABLE=1 torchrun --standalone --nproc_per_node=8 train.py
```

**Performance Optimizations**

The training script includes several optimizations enabled by default:
- **torch.compile()** [train.py:205-208]() - Reduces iteration time by ~40% (requires PyTorch 2.0+)
- **Mixed precision** [train.py:73,112,196]() - Uses bfloat16/float16 to reduce memory and increase speed
- **Async data prefetch** [train.py:303]() - Overlaps data loading with GPU computation
- **Gradient accumulation** [train.py:292-305]() - Simulates larger batch sizes without OOM
- **TF32** [train.py:107-108]() - Enables TensorFloat-32 on Ampere+ GPUs
- **DDP** [train.py:210-212]() - Scales to multiple GPUs/nodes

To disable compile for debugging or compatibility:
```bash
python train.py --compile=False
```

Sources: [train.py:72-74](), [train.py:107-112](), [train.py:205-208](), [README.md:82-106](), [README.md:205-210]()

## Text Generation with sample.py

The `sample.py` script [sample.py:1-89]() performs autoregressive text generation using trained or pretrained models. It supports multiple sampling strategies and can generate multiple samples in parallel.

**Generation Process**

```mermaid
graph TB
    Start["python sample.py<br/>--out_dir=out-shakespeare"]
    
    Start --> LoadModel["Load model<br/>[sample.py:34-53]"]
    LoadModel --> LoadEnc["Load tokenizer<br/>[sample.py:55-67]"]
    
    LoadEnc --> Prompt["Process prompt<br/>--start parameter<br/>[sample.py:70-73]"]
    Prompt --> Encode["Encode prompt<br/>encode(start)<br/>[sample.py:74]"]
    
    Encode --> GenLoop["for k in range(num_samples)<br/>[sample.py:76]"]
    
    GenLoop --> Generate["model.generate(x, max_new_tokens)<br/>[sample.py:80]<br/>Calls model.py:303-337"]
    
    subgraph GenerateFunc["generate() in model.py"]
        GenStart["Start with context<br/>idx = idx_cond"]
        GenStart --> GenIter["for _ in range(max_new_tokens)<br/>[model.py:318]"]
        GenIter --> Crop["Crop to block_size<br/>idx_cond = idx[:, -block_size:]<br/>[model.py:320]"]
        Crop --> Forward["Forward pass<br/>logits, _ = self(idx_cond)<br/>[model.py:322]"]
        Forward --> Extract["Get next token logits<br/>logits = logits[:, -1, :]<br/>[model.py:324]"]
        Extract --> Temp["Apply temperature<br/>logits = logits / temperature<br/>[model.py:326-327]"]
        Temp --> TopK["Top-k filtering<br/>[model.py:329-331]"]
        TopK --> Sample["Sample with softmax<br/>torch.multinomial()<br/>[model.py:333]"]
        Sample --> Append["Append to sequence<br/>idx = torch.cat((idx, idx_next))<br/>[model.py:335]"]
        Append --> CheckDone{"Generated<br/>max_new_tokens?"}
        CheckDone -->|"No"| GenIter
        CheckDone -->|"Yes"| Return["return idx"]
    end
    
    Generate --> Decode["Decode tokens<br/>decode(x[0].tolist())<br/>[sample.py:81]"]
    Decode --> Print["Print sample<br/>[sample.py:82-85]"]
    
    Print --> CheckMore{"More samples?"}
    CheckMore -->|"Yes"| GenLoop
    CheckMore -->|"No"| Done["Done"]
```

**Sampling Parameters**

```bash
# Basic generation from checkpoint
python sample.py --out_dir=out-shakespeare-char

# Generation from pretrained GPT-2
python sample.py --init_from=gpt2-xl --start="What is the answer to life?"

# Advanced sampling control
python sample.py \
    --out_dir=out-shakespeare \
    --start="ROMEO:" \
    --num_samples=5 \
    --max_new_tokens=200 \
    --temperature=0.9 \
    --top_k=100 \
    --seed=42

# Prompt from file
python sample.py --start=FILE:prompt.txt
```

**Temperature and Top-K Effects**

- **temperature=0.0** - Greedy decoding (always pick highest probability token)
- **temperature=0.5** - More deterministic, focused output
- **temperature=1.0** - Sample from true model distribution
- **temperature=1.5** - More random, creative output
- **top_k=1** - Greedy decoding (like temperature=0.0)
- **top_k=10** - Only consider top 10 most likely tokens
- **top_k=0** - No filtering (consider all tokens)

Sources: [sample.py:1-89](), [model.py:303-337](), [README.md:192-204]()

## Common Workflows

This section provides a quick reference for common nanoGPT workflows. For detailed step-by-step guides, see the subsections below.

**Quick Start: Character-Level Model (3 minutes)**

```bash
# 1. Prepare data (~1MB Shakespeare text → ~1M tokens)
python data/shakespeare_char/prepare.py

# 2. Train baby GPT (10.7M parameters, 6 layers)
python train.py config/train_shakespeare_char.py

# 3. Generate samples
python sample.py --out_dir=out-shakespeare-char
```

Produces output like: [README.md:59-78]()

**GPT-2 Reproduction (4 days on 8xA100)**

```bash
# 1. Download and tokenize OpenWebText (~54GB → ~9B tokens)
python data/openwebtext/prepare.py

# 2. Train GPT-2 124M with DDP
torchrun --standalone --nproc_per_node=8 train.py config/train_gpt2.py

# 3. Evaluate against baselines
python train.py config/eval_gpt2.py

# 4. Generate samples
python sample.py --out_dir=out
```

Expected validation loss: ~2.85 (matches finetuned GPT-2) [README.md:121-122]()

**Finetuning GPT-2 on Custom Data**

```bash
# 1. Prepare token-level Shakespeare
python data/shakespeare/prepare.py

# 2. Finetune from gpt2-xl (1558M parameters)
python train.py config/finetune_shakespeare.py

# 3. Sample from finetuned model
python sample.py --out_dir=out-shakespeare --start="ROMEO:"
```

Produces coherent Shakespeare-style text: [README.md:168-190]()

**CPU/MacBook Development**

```bash
# Reduced model for CPU training
python train.py config/train_shakespeare_char.py \
    --device=cpu \
    --compile=False \
    --eval_iters=20 \
    --block_size=64 \
    --batch_size=12 \
    --n_layer=4 \
    --n_head=4 \
    --n_embd=128 \
    --max_iters=2000

# Apple Silicon acceleration
python train.py config/train_shakespeare_char.py --device=mps
```

**Benchmarking Performance**

```bash
# Measure training performance
python bench.py

# Profile with detailed metrics
python bench.py --profile
```

See section 6.5 for details on interpreting MFU (Model FLOPs Utilization).

## Related Sections

For detailed guides on specific workflows:
- **6.1 Training a Character-Level Model** - Complete walkthrough of the quick start
- **6.2 Reproducing GPT-2** - Multi-GPU training and validation
- **6.3 Finetuning Pretrained Models** - Transfer learning techniques
- **6.4 Text Generation and Sampling** - Advanced generation control
- **6.5 Benchmarking Performance** - Understanding training speed and MFU

Sources: [README.md:36-204](), [train.py:1-337](), [sample.py:1-89]()

## Next Steps

After familiarizing yourself with the basic usage of nanoGPT, you can explore more detailed guides on:

- [Training a Model](#5.1) - For detailed instructions on model training
- [Text Generation](#5.2) - For advanced text generation techniques
- [Benchmarking](#5.3) - For evaluating model performance
- [Fine-tuning](#5.4) - For adapting pre-trained models to new tasks

For configuration details, see [Configuration System](#6) and [Configuration Files](#6.1).

---

