<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · page 8 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eagle-train/eagle3_trainer.py](eagle-train/eagle3_trainer.py)

</details>



This page covers advanced use cases and deep technical details for power users working with FastRL and Eagle training systems. Topics include distributed training setup, adapting the system to new model architectures, and performance optimization techniques.

For basic installation and setup, see [Getting Started](#2). For core TLT concepts, see [FastRL Core Concepts](#3). For standard Eagle training workflows, see [Eagle Model Training System](#4).

---

## Distributed Training Architecture

FastRL and Eagle training are designed for large-scale distributed training across multiple nodes and GPUs. The system leverages DeepSpeed for efficient parallelism and supports both single-node multi-GPU and multi-node configurations.

### DeepSpeed Integration

The training pipeline integrates DeepSpeed for ZeRO optimization, gradient accumulation, and mixed precision training. The DeepSpeed engine is initialized in [eagle-train/eagle3_trainer.py:600-620](), wrapping the model, optimizer, and data loader.

```mermaid
graph TB
    subgraph "Distributed Training Pipeline"
        ARGS["Command Line Args<br/>--deepspeed_config<br/>--batch_size<br/>--local_rank"]
        CONFIG["DeepSpeed Config JSON<br/>ds_config"]
        
        ARGS --> INIT["deepspeed.initialize()"]
        CONFIG --> INIT
        
        MODEL["Eagle Model<br/>LlamaModelEagle3<br/>Qwen2ModelEagle3"] --> INIT
        PARAMS["Trainable Parameters<br/>filter(requires_grad)"] --> INIT
        DATASET["EagleDataset<br/>train_dataset"] --> INIT
        COLLATOR["EagleDataCollator"] --> INIT
        
        INIT --> ENGINE["model_engine<br/>DeepSpeedEngine"]
        INIT --> OPT["optimizer<br/>AdamW/FusedAdam"]
        INIT --> LOADER["train_loader<br/>DistributedDataLoader"]
        
        ENGINE --> TRAIN["Training Loop<br/>backward()<br/>step()"]
        OPT --> TRAIN
        LOADER --> TRAIN
        
        TRAIN --> CKPT["save_checkpoint()<br/>output_dir/latest"]
    end
    
    subgraph "Validation Pipeline"
        VALDATA["val_dataset"] --> VALSAMP["DistributedSampler"]
        VALSAMP --> VALLOAD["val_loader<br/>DataLoader"]
        VALLOAD --> VALLOOP["Validation Loop<br/>_validate_epoch()"]
        ENGINE -.eval mode.-> VALLOOP
    end
```

**Key Configuration Parameters:**

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `train_micro_batch_size_per_gpu` | Batch size per GPU | 8 |
| `gradient_accumulation_steps` | Steps before optimizer update | 1-8 |
| `train_batch_size` | Global batch size | `micro_batch × ga_steps × world_size` |
| `zero_optimization` | ZeRO stage (0, 1, 2, 3) | 2 or 3 |
| `fp16` / `bf16` | Mixed precision training | enabled: true |

The system automatically computes global batch size: `train_batch_size = batch_size × gradient_accumulation_steps × world_size` [eagle-train/eagle3_trainer.py:606-611]().

**Sources:** [eagle-train/eagle3_trainer.py:600-620](), [eagle-train/eagle3_trainer.py:269-298]()

---

### Multi-Node Training with Slurm

FastRL provides scripts for multi-node training on HPC clusters using Slurm. The system uses environment variables to coordinate distributed processes.

```mermaid
graph LR
    subgraph "Slurm Job"
        SBATCH["sbatch script<br/>grpo_32B_multi_nodes.sh"] --> ALLOC["Slurm Allocates<br/>N Nodes × M GPUs"]
        
        ALLOC --> NODE1["Node 0<br/>RANK=0,1,...,M-1"]
        ALLOC --> NODE2["Node 1<br/>RANK=M,M+1,...,2M-1"]
        ALLOC --> NODE3["Node N-1<br/>RANK=..."]
        
        NODE1 --> INIT1["deepspeed.init_distributed()"]
        NODE2 --> INIT2["deepspeed.init_distributed()"]
        NODE3 --> INIT3["deepspeed.init_distributed()"]
        
        INIT1 --> NCCL["NCCL Backend<br/>All-Reduce<br/>Broadcast"]
        INIT2 --> NCCL
        INIT3 --> NCCL
        
        NCCL --> SYNC["Synchronized Training<br/>Gradient Aggregation<br/>Parameter Updates"]
    end
```

**Critical Environment Variables:**

- `LOCAL_RANK`: GPU rank within the node (0 to num_gpus_per_node - 1)
- `RANK`: Global process rank across all nodes
- `WORLD_SIZE`: Total number of processes (nodes × gpus_per_node)
- `MASTER_ADDR`: IP address of rank 0 node
- `MASTER_PORT`: Communication port

The trainer reads `LOCAL_RANK` to assign the correct GPU device [eagle-train/eagle3_trainer.py:271]() and uses `dist.get_rank()` and `dist.get_world_size()` for coordination [eagle-train/eagle3_trainer.py:272-273]().

**Sources:** [eagle-train/eagle3_trainer.py:269-273](), [eagle-train/eagle3_trainer.py:919-920](), [README.md:96-99]()

---

### Distributed Data Loading

The training system uses `DistributedSampler` to partition data across processes, ensuring each GPU sees different data shards without overlap.

```mermaid
graph TB
    subgraph "Data Distribution Strategy"
        FULLDATA["Full Dataset<br/>train_files: N files"] --> SPLIT["95/5 Split"]
        SPLIT --> TRAINFILES["Training Files<br/>0.95 × N files"]
        SPLIT --> VALFILES["Validation Files<br/>0.05 × N files"]
        
        TRAINFILES --> TRAINDS["EagleDataset<br/>train_dataset"]
        VALFILES --> VALDS["EagleDataset<br/>val_dataset"]
        
        TRAINDS --> DSINIT["DeepSpeed Initialize<br/>Automatic Sharding"]
        VALDS --> DISTSAMP["DistributedSampler<br/>num_replicas=world_size<br/>rank=local_rank<br/>shuffle=False"]
        
        DSINIT --> SHARD0["GPU 0 Shard<br/>Indices: 0,W,2W,..."]
        DSINIT --> SHARD1["GPU 1 Shard<br/>Indices: 1,W+1,2W+1,..."]
        DSINIT --> SHARDN["GPU N Shard<br/>Indices: N,W+N,..."]
        
        DISTSAMP --> VALSHARD0["GPU 0 Val Shard"]
        DISTSAMP --> VALSHARD1["GPU 1 Val Shard"]
    end
```

The validation loader explicitly creates a `DistributedSampler` [eagle-train/eagle3_trainer.py:630-643](), while the training loader is automatically sharded by DeepSpeed initialization [eagle-train/eagle3_trainer.py:614-620]().

**Sources:** [eagle-train/eagle3_trainer.py:630-643](), [eagle-train/eagle3_trainer.py:551-555](), [eagle-train/eagle3_trainer.py:558-574]()

---

### Checkpoint Management in Distributed Setting

DeepSpeed handles checkpoint saving across distributed processes, storing optimizer states, model parameters, and custom client state.

```mermaid
graph TB
    subgraph "Checkpoint Structure"
        CKPT["Checkpoint Directory<br/>output_dir/"] --> LATEST["latest<br/>(symlink to newest)"]
        CKPT --> GLOBAL["global_step_XXX/"]
        
        GLOBAL --> MP0["mp_rank_00_model_states.pt"]
        GLOBAL --> MP1["mp_rank_01_model_states.pt"]
        GLOBAL --> OPTIM["zero_pp_rank_0_optim_states.pt<br/>zero_pp_rank_1_optim_states.pt"]
        GLOBAL --> CLIENT["client_state.pt<br/>epoch: int<br/>step: int"]
        
        CLIENT --> RESUME["Resume Training<br/>start_epoch<br/>start_step"]
    end
    
    subgraph "Saving Logic"
        STEP["Training Step"] --> CHECK{Save Condition?}
        CHECK -->|save_steps| SAVE1["Save Every N Steps"]
        CHECK -->|No save_steps| SAVE2["Save Every Epoch"]
        
        SAVE1 --> BUILDSTATE["Build client_state<br/>epoch, step"]
        SAVE2 --> BUILDSTATE
        
        BUILDSTATE --> CLEANUP["torch.cuda.empty_cache()<br/>gc.collect()"]
        CLEANUP --> SAVECKPT["model_engine.save_checkpoint()<br/>exclude_frozen_parameters=False"]
    end
```

The checkpoint includes custom `client_state` with training progress [eagle-train/eagle3_trainer.py:861-864](), which is restored on resume [eagle-train/eagle3_trainer.py:346-365]().

**Key Implementation Details:**

- **Step-based checkpointing**: When `--save_steps` is specified, checkpoints are saved every N training steps [eagle-train/eagle3_trainer.py:860-871]()
- **Epoch-based checkpointing**: Without `--save_steps`, checkpoints are saved at the end of each epoch [eagle-train/eagle3_trainer.py:893-908]()
- **Memory cleanup**: Before saving, the system clears CUDA cache to prevent OOM errors [eagle-train/eagle3_trainer.py:866-868]()
- **Frozen parameter handling**: The flag `exclude_frozen_parameters=False` ensures embedding layer is saved even though frozen [eagle-train/eagle3_trainer.py:869]()

**Sources:** [eagle-train/eagle3_trainer.py:346-365](), [eagle-train/eagle3_trainer.py:860-871](), [eagle-train/eagle3_trainer.py:893-908]()

---

## Custom Model Architectures

FastRL's Eagle training system supports multiple model families through modular architecture classes. Adding support for new model types requires implementing architecture-specific components.

### Supported Architecture Pattern

The system uses architecture detection to select the appropriate Eagle model class based on the base model type.

```mermaid
graph TB
    subgraph "Model Architecture Selection"
        CONFIG["AutoConfig.from_pretrained()<br/>base_model_path"] --> DETECT{model_type?}
        
        DETECT -->|llama| LLAMA["LlamaModelEagle3<br/>from model.llama_eagle3"]
        DETECT -->|qwen2| QWEN2["Qwen2ModelEagle3<br/>from model.qwen2_eagle3"]
        DETECT -->|qwen3| QWEN3["Qwen3ModelEagle3<br/>from model.qwen3_eagle3"]
        DETECT -->|unknown| ERROR["ValueError<br/>Unsupported model type"]
        
        LLAMA --> BUILD["Instantiate Model<br/>model = model_class(config)"]
        QWEN2 --> BUILD
        QWEN3 --> BUILD
    end
    
    subgraph "Model Configuration"
        BUILD --> CONF["Eagle3 Config<br/>num_hidden_layers=1<br/>draft_vocab_size<br/>target_hidden_size<br/>tie_word_embeddings=False"]
        
        CONF --> EMBED["Load embed_tokens<br/>from base model"]
        CONF --> LMHEAD["Initialize lm_head<br/>draft vocab mapping"]
        CONF --> BUFFERS["Register Buffers<br/>d2t, t2d"]
    end
```

The architecture detection logic is in [eagle-train/eagle3_trainer.py:386-404](), with fallback to path-based detection if `model_type` is not available.

**Sources:** [eagle-train/eagle3_trainer.py:367-414](), [eagle-train/eagle3_trainer.py:386-404]()

---

### Implementing a New Architecture

To add support for a new model architecture (e.g., Mistral, Gemma), implement the following components:

#### Required Components

| Component | Purpose | Reference Implementation |
|-----------|---------|-------------------------|
| Eagle model class | Single-layer transformer with draft vocabulary | `LlamaModelEagle3` [eagle-train/model/llama_eagle3.py]() |
| Configuration | Model-specific hyperparameters | Config setup [eagle-train/eagle3_trainer.py:369-384]() |
| Weight loading | Transfer embeddings and LM head from base model | [eagle-train/eagle3_trainer.py:415-491]() |
| Architecture detection | Add model type to selection logic | [eagle-train/eagle3_trainer.py:386-404]() |

#### Implementation Pattern

```mermaid
graph LR
    subgraph "New Architecture Implementation Steps"
        STEP1["1. Create ModelEagle3 class<br/>Inherit from PreTrainedModel"] --> STEP2["2. Implement __init__<br/>Single transformer layer<br/>Draft vocab LM head"]
        
        STEP2 --> STEP3["3. Implement forward()<br/>Multi-step prediction loop<br/>Loss computation"]
        
        STEP3 --> STEP4["4. Update _build_model()<br/>Add architecture detection<br/>model_type mapping"]
        
        STEP4 --> STEP5["5. Update _load_base_model_weights()<br/>Handle weight file formats<br/>safetensors/pytorch_model"]
        
        STEP5 --> STEP6["6. Test with small dataset<br/>Verify loss convergence<br/>Check memory usage"]
    end
```

**Critical Architecture Requirements:**

1. **Single hidden layer**: Eagle models use `num_hidden_layers=1` for efficiency [eagle-train/eagle3_trainer.py:370]()
2. **Flash Attention 2**: Use `_attn_implementation="flash_attention_2"` for speed [eagle-train/eagle3_trainer.py:372]()
3. **Draft vocabulary**: Separate `draft_vocab_size` and `vocab_size` [eagle-train/eagle3_trainer.py:375-376]()
4. **No embedding tying**: Set `tie_word_embeddings=False` [eagle-train/eagle3_trainer.py:376]()
5. **Multi-layer hidden states**: Support concatenated hidden states from multiple target model layers [eagle-train/eagle3_trainer.py:379-384]()

**Sources:** [eagle-train/eagle3_trainer.py:367-414](), [eagle-train/eagle3_trainer.py:19-21]()

---

### Weight Transfer Strategy

The system loads embeddings and LM head weights from the base model with careful handling of different file formats.

```mermaid
graph TB
    subgraph "Weight Loading Pipeline"
        START["_load_base_model_weights()"] --> TRY["Try safetensors format"]
        
        TRY --> SAFE{safetensors<br/>exists?}
        SAFE -->|Yes| LOADINDEX1["Load index.json<br/>model.safetensors.index.json"]
        SAFE -->|No| FALLBACK["Fallback: pytorch format<br/>pytorch_model.bin.index.json"]
        
        LOADINDEX1 --> GETPATHS1["Get weight paths<br/>embed_tokens.weight<br/>lm_head.weight"]
        FALLBACK --> GETPATHS2["Get weight paths<br/>embed_tokens.weight<br/>lm_head.weight"]
        
        GETPATHS1 --> LOAD1["safe_open()<br/>tensor slicing<br/>to(dtype, device)"]
        GETPATHS2 --> LOAD2["torch.load()<br/>dict lookup<br/>to(dtype, device)"]
        
        LOAD1 --> COPY["Copy Weights"]
        LOAD2 --> COPY
        
        COPY --> EMBEDCOPY["embed_tokens.weight.data<br/>.copy_(embed_weight)"]
        COPY --> LMHEADMAP["Map LM head<br/>lm_head[d2t indices]"]
        
        EMBEDCOPY --> FREEZE1["Freeze Embeddings<br/>requires_grad=False"]
        LMHEADMAP --> TRAIN["Train LM Head<br/>requires_grad=True"]
    end
```

The implementation handles both safetensors [eagle-train/eagle3_trainer.py:421-442]() and PyTorch formats [eagle-train/eagle3_trainer.py:444-461](), with graceful fallback for models with tied embeddings [eagle-train/eagle3_trainer.py:424-428]().

**Vocabulary Mapping:** The LM head uses draft vocabulary indices via `d2t` mapping [eagle-train/eagle3_trainer.py:466-473](). This reduces the output vocabulary size for faster draft token generation.

**Sources:** [eagle-train/eagle3_trainer.py:415-491](), [eagle-train/eagle3_trainer.py:421-461](), [eagle-train/eagle3_trainer.py:466-473]()

---

## Performance Optimization

FastRL employs multiple optimization strategies for memory efficiency, training throughput, and inference speed.

### Memory Management

The training system implements aggressive memory management to handle large models and long sequences.

```mermaid
graph TB
    subgraph "Memory Optimization Strategy"
        LOAD["Load Data Batch"] --> FORWARD["Forward Pass<br/>_compute_loss()"]
        
        FORWARD --> HIDGEN{Generate Hidden<br/>States?}
        HIDGEN -->|use_target_model=True| ONLINE["Online Generation<br/>target_model.forward()<br/>output_hidden_states=True<br/>use_cache=False"]
        HIDGEN -->|use_target_model=False| CACHE["Use Pre-computed<br/>hidden_states from .pt"]
        
        ONLINE --> EXTRACT["Extract Target Logits<br/>target_logits = outputs.logits"]
        CACHE --> LOADDISK["Load last_hidden_states<br/>base_model_lm_head()"]
        
        EXTRACT --> TOLOGITS["Move to Same Device/Dtype"]
        LOADDISK --> TOLOGITS
        
        TOLOGITS --> MODELFW["model_engine.forward()<br/>Multi-step Prediction"]
        
        MODELFW --> LOSS["Compute Weighted Loss"]
        LOSS --> BACKWARD["model_engine.backward(total_loss)"]
        
        BACKWARD --> CLEANUP1["del target_logits<br/>del hidden_states"]
        CLEANUP1 --> STEP["model_engine.step()"]
        
        STEP --> CKPTCHECK{Checkpoint<br/>Step?}
        CKPTCHECK -->|Yes| CLEANUP2["torch.cuda.empty_cache()<br/>gc.collect()"]
        CKPTCHECK -->|No| NEXTBATCH["Next Batch"]
        CLEANUP2 --> SAVE["save_checkpoint()"]
        SAVE --> NEXTBATCH
    end
```

**Key Memory Optimizations:**

1. **Disable KV Cache for Target Model**: Use `use_cache=False` to prevent memory accumulation [eagle-train/eagle3_trainer.py:695]()
2. **Explicit Tensor Deletion**: Delete large tensors after use [eagle-train/eagle3_trainer.py:723]()
3. **Pre-checkpoint Cleanup**: Clear CUDA cache before saving [eagle-train/eagle3_trainer.py:866-868]()
4. **Gradient Accumulation**: Reduce memory by processing smaller micro-batches
5. **ZeRO Optimization**: Use DeepSpeed ZeRO stage 2 or 3 for parameter partitioning

**Memory Logging:** The system provides detailed memory statistics via `log_memory_stats()` [eagle-train/eagle3_trainer.py:30-36](), tracking allocated, reserved, and peak memory.

**Sources:** [eagle-train/eagle3_trainer.py:655-725](), [eagle-train/eagle3_trainer.py:866-868](), [eagle-train/eagle3_trainer.py:30-36]()

---

### Training Speed Optimization

Multiple techniques accelerate training throughput:

```mermaid
graph TB
    subgraph "Training Acceleration Techniques"
        TECH1["Flash Attention 2<br/>_attn_implementation<br/>=flash_attention_2"]
        TECH2["TF32 Matmul<br/>torch.backends.cuda<br/>.matmul.allow_tf32=True"]
        TECH3["Mixed Precision<br/>bf16 or fp16<br/>DeepSpeed Config"]
        TECH4["Gradient Accumulation<br/>gradient_accumulation_steps"]
        TECH5["Data Loading<br/>num_workers=4<br/>pin_memory=True"]
        TECH6["Distributed Training<br/>Multi-GPU/Multi-Node<br/>NCCL Backend"]
        
        TECH1 --> SPEEDUP["Training Throughput<br/>tokens/second"]
        TECH2 --> SPEEDUP
        TECH3 --> SPEEDUP
        TECH4 --> SPEEDUP
        TECH5 --> SPEEDUP
        TECH6 --> SPEEDUP
        
        SPEEDUP --> MONITOR["Track Metrics<br/>train/total_loss<br/>train/lr<br/>train/acc_i"]
    end
```

**Configuration Settings:**

| Optimization | Setting | Location |
|-------------|---------|----------|
| Flash Attention 2 | `_attn_implementation="flash_attention_2"` | [eagle-train/eagle3_trainer.py:372]() |
| TF32 | `torch.backends.cuda.matmul.allow_tf32 = True` | [eagle-train/eagle3_trainer.py:25]() |
| Mixed Precision | `precision="bf16"` or `"fp16"` | [eagle-train/eagle3_trainer.py:55]() |
| Data Loading | `num_workers=4, pin_memory=True` | [eagle-train/eagle3_trainer.py:640-642]() |

**Sources:** [eagle-train/eagle3_trainer.py:25](), [eagle-train/eagle3_trainer.py:372](), [eagle-train/eagle3_trainer.py:635-643]()

---

### Dynamic Hidden State Generation

The system supports two modes for hidden state handling: pre-computed (offline) and dynamic (online).

```mermaid
graph LR
    subgraph "Hidden State Generation Modes"
        MODE{use_target_model<br/>flag?}
        
        MODE -->|False| OFFLINE["Offline Mode<br/>Pre-computed .pt files"]
        MODE -->|True| ONLINE["Online Mode<br/>Dynamic generation"]
        
        OFFLINE --> LOAD["Load Cached States<br/>hidden_states_dict<br/>from .pt files"]
        LOAD --> CONCAT1["Concatenate Layers<br/>all_hidden_states[:-1]"]
        
        ONLINE --> TOKENIZE["Load/Tokenize Text<br/>input_ids<br/>attention_mask"]
        TOKENIZE --> GENERATE["target_model.forward()<br/>output_hidden_states=True"]
        GENERATE --> EXTRACTLAYERS["Extract Specified Layers<br/>target_model_layers"]
        EXTRACTLAYERS --> CONCAT2["Concatenate if Multiple<br/>torch.cat(hidden_states_list)"]
        
        CONCAT1 --> TRAIN["Training Forward Pass"]
        CONCAT2 --> TRAIN
    end
```

**Online Mode Benefits:**
- No disk storage for hidden states (saves TBs of storage)
- Flexibility to change target model or layers without reprocessing
- Useful for rapid experimentation

**Online Mode Drawbacks:**
- Slower training (target model forward pass per batch)
- Higher memory usage (target model + draft model simultaneously)
- Requires more GPU memory

The mode is controlled by `--use_target_model` flag [eagle-train/eagle3_trainer.py:60]() and target layers specified via `--target_model_layers` [eagle-train/eagle3_trainer.py:61-63]().

**Sources:** [eagle-train/eagle3_trainer.py:99-130](), [eagle-train/eagle3_trainer.py:136-198](), [eagle-train/eagle3_trainer.py:302-326]()

---

### Checkpoint Strategy Optimization

Two checkpoint strategies offer different trade-offs:

```mermaid
graph TB
    subgraph "Checkpoint Strategies"
        STRATEGY{save_steps<br/>parameter?}
        
        STRATEGY -->|Specified| STEPBASED["Step-Based Checkpointing<br/>Save every N steps"]
        STRATEGY -->|None| EPOCHBASED["Epoch-Based Checkpointing<br/>Save at epoch end"]
        
        STEPBASED --> FREQ1["High Frequency<br/>More checkpoints<br/>Higher I/O overhead<br/>Better recovery"]
        EPOCHBASED --> FREQ2["Low Frequency<br/>Fewer checkpoints<br/>Lower I/O overhead<br/>Risk more lost progress"]
        
        FREQ1 --> DISK1["Disk Space Usage<br/>N checkpoints per epoch"]
        FREQ2 --> DISK2["Disk Space Usage<br/>1 checkpoint per epoch"]
    end
    
    subgraph "Checkpoint Contents"
        CONTENTS["Checkpoint Directory"] --> MODELSTATES["Model Parameters<br/>mp_rank_XX_model_states.pt"]
        CONTENTS --> OPTIMSTATES["Optimizer States<br/>zero_pp_rank_X_optim_states.pt"]
        CONTENTS --> CLIENTSTATE["Training Progress<br/>client_state.pt<br/>epoch, step"]
    end
```

**Recommendations:**

- **Long Training Jobs (days)**: Use step-based with `--save_steps 1000` for fault tolerance
- **Short Training Jobs (hours)**: Use epoch-based to minimize I/O overhead
- **Limited Disk Space**: Use epoch-based or higher step intervals
- **Experimentation**: Use step-based for early stopping based on validation metrics

The `exclude_frozen_parameters=False` flag ensures frozen embeddings are included in checkpoints for proper model recovery [eagle-train/eagle3_trainer.py:869]().

**Sources:** [eagle-train/eagle3_trainer.py:57](), [eagle-train/eagle3_trainer.py:860-871](), [eagle-train/eagle3_trainer.py:893-908]()

---

### Inference Optimization with Speculative Decoding

FastRL's inference engine (SGLang with Adaptive SD) employs sophisticated optimizations described in the core TLT approach.

```mermaid
graph TB
    subgraph "Adaptive Speculation Decision Tree"
        REQUEST["Rollout Request"] --> ANALYZE["Analyze Request<br/>Sequence length<br/>Model state<br/>Drafter quality"]
        
        ANALYZE --> DECIDE{Enable SD?}
        
        DECIDE -->|Yes| SELECTSTRAT["Select Strategy<br/>Draft length<br/>Verification method"]
        DECIDE -->|No| STANDARD["Standard Decoding<br/>Target model only"]
        
        SELECTSTRAT --> DRAFT["Drafter Generates<br/>K draft tokens"]
        DRAFT --> VERIFY["Target Model Verifies<br/>Parallel scoring"]
        VERIFY --> ACCEPT["Accept/Reject<br/>Update KV cache"]
        
        ACCEPT --> CHECK{All tokens<br/>done?}
        STANDARD --> CHECK
        
        CHECK -->|No| ANALYZE
        CHECK -->|Yes| RETURN["Return Rollout"]
    end
```

**Key Optimization Features:**

1. **Lossless Decoding**: Mathematical guarantees preserve on-policy distribution (see [Lossless On-Policy RL Training](#3.1))
2. **Adaptive Strategy Selection**: Dynamic choice of draft length and verification method (see [Adaptive Rollout Engine](#3.2))
3. **Continuous Drafter Alignment**: Opportunistic updates using spare GPU resources (see [Adaptive Drafter Training](#3.3))

For detailed configuration of the adaptive rollout engine, see [Configuration Reference](#5).

**Sources:** [README.md:20-40](), [README.md:42-103]()

---

## Troubleshooting Common Issues

### Out of Memory Errors

**Symptoms**: `CUDA out of memory` errors during training

**Solutions**:
1. Reduce `--batch_size` per GPU
2. Increase `gradient_accumulation_steps` in DeepSpeed config
3. Enable ZeRO stage 3 for full parameter partitioning
4. Reduce `--max_len` sequence length
5. Use `--use_target_model=False` with pre-computed hidden states
6. Disable validation temporarily if memory is tight

### Checkpoint Loading Failures

**Symptoms**: Training fails to resume from checkpoint

**Solutions**:
1. Verify checkpoint directory contains `latest` symlink
2. Check `client_state.pt` exists with epoch/step information
3. Use `--load_optimizer=False` to skip optimizer state loading if corrupted
4. Ensure `exclude_frozen_parameters=False` when saving
5. Match `--precision` flag between save and load

### Distributed Training Hangs

**Symptoms**: Training stalls with no progress, processes wait indefinitely

**Solutions**:
1. Verify all nodes can communicate via NCCL
2. Check `MASTER_ADDR` and `MASTER_PORT` environment variables
3. Ensure consistent `WORLD_SIZE` across all processes
4. Use `NCCL_DEBUG=INFO` to diagnose communication issues
5. Verify firewall rules allow inter-node communication

**Sources:** [eagle-train/eagle3_trainer.py:30-36](), [eagle-train/eagle3_trainer.py:346-365](), [eagle-train/eagle3_trainer.py:919-920]()

---

