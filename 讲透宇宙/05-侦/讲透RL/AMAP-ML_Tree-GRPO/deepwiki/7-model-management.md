<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/Tree-GRPO · page 7 Model Management · fetched 2026-12-07 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh](scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh)
- [scripts/merge_ckpt/model_merger.py](scripts/merge_ckpt/model_merger.py)

</details>



## Purpose and Scope

The Model Management system handles conversion of distributed training checkpoints from the veRL framework into standard Hugging Face format. After training with Tree-GRPO or baseline GRPO (see [Core Algorithms](#3)), models are saved as distributed checkpoints using either FSDP or Megatron backends. This module provides utilities to merge these sharded checkpoints into a single deployable Hugging Face model.

For information about the training workflows that generate these checkpoints, see [Training Workflows](#6). For details on the specific training backends, see [Backend Support](#7.2).

**Sources:** [scripts/merge_ckpt/model_merger.py:15-37]()

---

## System Overview

The checkpoint conversion pipeline transforms distributed training checkpoints into production-ready Hugging Face models through three main stages:

1. **Shard Loading**: Load checkpoint files from multiple training ranks
2. **Tensor Merging**: Reconstruct full tensors from sharded/replicated pieces based on placement strategy
3. **Format Conversion**: Map parameter names from backend-specific conventions to Hugging Face naming

The system supports two distributed training backends (FSDP and Megatron) with different sharding strategies, but both produce standard Hugging Face outputs compatible with the Transformers library.

**Sources:** [scripts/merge_ckpt/model_merger.py:1-661]()

---

## Checkpoint Conversion Pipeline

```mermaid
flowchart TB
    subgraph Input["Distributed Checkpoints"]
        FSDP_SHARDS["FSDP Shards<br/>model_world_size_N_rank_M.pt"]
        MEG_SHARDS["Megatron Shards<br/>mp_rank_TP_PP/model.pt"]
    end
    
    subgraph Merger["Model Merger CLI"]
        CONFIG["ModelMergerConfig<br/>--backend, --local_dir, --target_dir"]
        BASE["BaseModelMerger<br/>Abstract base class"]
        FSDP_MERGER["FSDPModelMerger<br/>Handle FSDP DTensor format"]
        MEG_MERGER["MegatronModelMerger<br/>Handle Megatron TP/PP format"]
    end
    
    subgraph Loading["Shard Loading Phase"]
        FSDP_LOAD["ThreadPoolExecutor<br/>Load all rank files in parallel"]
        MEG_LOAD["ThreadPoolExecutor<br/>Load TP × PP shards"]
    end
    
    subgraph Merging["Tensor Merging Phase"]
        DTENSOR["DTensor Placement Analysis<br/>Shard/Replicate/Partial"]
        TP_MERGE["TP Merge Logic<br/>QKV split, gate_up split"]
        PP_MERGE["PP Merge Logic<br/>Layer number adjustment"]
    end
    
    subgraph Conversion["Name Conversion Phase"]
        PARAMS_MAP["params_mapping dict<br/>Megatron → HF names"]
        STATE_DICT["Merged state_dict<br/>HF parameter names"]
    end
    
    subgraph Output["Hugging Face Model"]
        MODEL_SAVE["save_pretrained()<br/>model.safetensors"]
        TOK_SAVE["save_pretrained()<br/>tokenizer files"]
        PROC_SAVE["save_pretrained()<br/>processor files"]
        HF_UPLOAD["Optional: upload_folder()<br/>to Hugging Face Hub"]
    end
    
    FSDP_SHARDS --> CONFIG
    MEG_SHARDS --> CONFIG
    CONFIG --> BASE
    BASE --> FSDP_MERGER
    BASE --> MEG_MERGER
    
    FSDP_MERGER --> FSDP_LOAD
    MEG_MERGER --> MEG_LOAD
    
    FSDP_LOAD --> DTENSOR
    MEG_LOAD --> TP_MERGE
    
    DTENSOR --> STATE_DICT
    TP_MERGE --> PP_MERGE
    PP_MERGE --> PARAMS_MAP
    PARAMS_MAP --> STATE_DICT
    
    STATE_DICT --> MODEL_SAVE
    STATE_DICT --> TOK_SAVE
    STATE_DICT --> PROC_SAVE
    
    MODEL_SAVE --> HF_UPLOAD
    TOK_SAVE --> HF_UPLOAD
    PROC_SAVE --> HF_UPLOAD
```

**Sources:** [scripts/merge_ckpt/model_merger.py:74-163](), [scripts/merge_ckpt/model_merger.py:284-305](), [scripts/merge_ckpt/model_merger.py:543-563]()

---

## Configuration and Base Classes

### ModelMergerConfig

The `ModelMergerConfig` dataclass defines all parameters for checkpoint conversion:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `operation` | str | Yes | Either `"merge"` or `"test"` |
| `backend` | str | Yes | Either `"fsdp"` or `"megatron"` |
| `local_dir` | str | Yes | Path to distributed checkpoint directory |
| `hf_model_config_path` | str | Yes | Path to original HF model config |
| `target_dir` | str | No | Output directory for merged model (default: `"tmp"`) |
| `hf_upload_path` | str | No | Hugging Face Hub repository ID for upload |
| `private` | bool | No | Whether to create private HF repository |
| `test_hf_dir` | str | No | Reference HF model directory for testing |
| `tie_word_embedding` | bool | No | Whether to tie embedding weights (Megatron only) |
| `is_value_model` | bool | No | Whether model is a value model (Megatron only) |

The config automatically determines `hf_upload` flag based on whether `hf_upload_path` is provided during a merge operation.

**Sources:** [scripts/merge_ckpt/model_merger.py:74-95]()

### BaseModelMerger

The `BaseModelMerger` abstract class provides shared functionality for both FSDP and Megatron backends:

```mermaid
classDiagram
    class BaseModelMerger {
        <<abstract>>
        +ModelMergerConfig config
        +str hf_model_config_path
        +PretrainedConfig model_config
        +__init__(config)
        +get_transformers_auto_model_class()
        +patch_model_generation_config(model)
        +save_hf_model_and_tokenizer(state_dict)
        +upload_to_huggingface()
        +merge_and_save()* 
    }
    
    class FSDPModelMerger {
        +_get_world_size() int
        +_load_rank_zero_state_dict(world_size) dict
        +_extract_device_mesh_info(state_dict, world_size) tuple
        +_calculate_shard_configuration(mesh, mesh_dim_names) tuple
        +_merge_by_placement(tensors, placement) Tensor
        +_load_and_merge_state_dicts(...) dict
        +merge_and_save()
        +_test_state_dict(state_dict)
    }
    
    class MegatronModelMerger {
        +dict params_mapping
        +_get_tp_pp_rank_from_sharded_dir(sharded_dir) tuple
        +_check_megatron_checkpoint_path(model_path) tuple
        +_merge_across_tp(key, tp_data, config, tp_size, is_value_model) Tensor
        +_load_state_dicts(model_ckpt_path, sharded_dirs, tp_size, pp_size) list
        +_check_megatron_state_key(key) bool
        +_merge_state_dicts(...) dict
        +_replace_name(megatron_name, name_mapping) str
        +merge_and_save()
        +_test_state_dict(state_dict)
    }
    
    BaseModelMerger <|-- FSDPModelMerger
    BaseModelMerger <|-- MegatronModelMerger
```

The base class handles:
- Loading model configuration from checkpoint directory
- Determining the correct AutoModel class (CausalLM, TokenClassification, Vision2Seq)
- Patching generation config to match pretrained model
- Saving merged state_dict as HF model with tokenizer/processor
- Optional upload to Hugging Face Hub

**Sources:** [scripts/merge_ckpt/model_merger.py:97-163]()

---

## FSDP Checkpoint Conversion

### FSDP Checkpoint Structure

FSDP checkpoints consist of multiple files named `model_world_size_N_rank_M.pt` where:
- `N` is the total number of training ranks (world size)
- `M` is the specific rank ID (0 to N-1)

Each checkpoint file contains a state dictionary where tensors may be stored as `DTensor` objects encoding sharding information through:
- `device_mesh`: The multi-dimensional device mesh (e.g., `[8]` for FSDP-only, `[2, 4]` for DDP+FSDP)
- `mesh_dim_names`: Names for each mesh dimension (e.g., `("fsdp",)` or `("ddp", "fsdp")`)
- `placements`: Tuple of placement strategies per dimension (Shard/Replicate/Partial)

**Sources:** [scripts/merge_ckpt/model_merger.py:165-196]()

### FSDP Merging Algorithm

The FSDP merger follows this sequence:

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Merger as FSDPModelMerger
    participant Loader as ThreadPoolExecutor
    participant Analyzer as DTensor Analyzer
    participant Builder as State Dict Builder
    participant Saver as HF Saver
    
    CLI->>Merger: Initialize with config
    Merger->>Merger: _get_world_size()
    Note over Merger: Parse "model_world_size_8_rank_0.pt"<br/>to extract world_size=8
    
    Merger->>Merger: _load_rank_zero_state_dict(8)
    Note over Merger: Load rank 0 to inspect structure
    
    Merger->>Analyzer: _extract_device_mesh_info(state_dict, 8)
    Analyzer-->>Merger: mesh=[8], mesh_dim_names=("fsdp",)
    
    Merger->>Merger: _calculate_shard_configuration(mesh, names)
    Note over Merger: total_shards=8, mesh_shape=(8,)
    
    Merger->>Loader: _load_and_merge_state_dicts(8, 8, (8,), ("fsdp",))
    
    loop For each rank 0..7
        Loader->>Loader: process_one_shard(rank)
        Note over Loader: Load model_world_size_8_rank_M.pt
    end
    
    Loader->>Builder: Merge tensors by placement
    
    loop For each parameter key
        alt DTensor with Shard placement
            Builder->>Builder: torch.cat along shard dim
        else DTensor with Replicate placement
            Builder->>Builder: Take first replica
        else Non-DTensor
            Builder->>Builder: torch.cat along dim 0
        end
    end
    
    Builder-->>Merger: merged_state_dict
    
    Merger->>Saver: save_hf_model_and_tokenizer(state_dict)
    Saver->>Saver: AutoModelForCausalLM.save_pretrained()
    Saver->>Saver: tokenizer.save_pretrained()
```

**Key Methods:**

| Method | Purpose | Lines |
|--------|---------|-------|
| `_get_world_size()` | Parse world size from checkpoint filenames | [166-173]() |
| `_extract_device_mesh_info()` | Extract sharding info from DTensor | [178-196]() |
| `_calculate_shard_configuration()` | Compute total shards and mesh shape | [198-210]() |
| `_merge_by_placement()` | Merge tensors based on placement type | [212-221]() |
| `_load_and_merge_state_dicts()` | Parallel load and merge all shards | [223-282]() |

The merging logic at [scripts/merge_ckpt/model_merger.py:264-281]() handles three placement types:
- **Shard**: Concatenate along the shard dimension
- **Replicate**: Use only the first copy
- **Partial**: Not yet implemented

**Sources:** [scripts/merge_ckpt/model_merger.py:165-335]()

---

## Megatron Checkpoint Conversion

### Megatron Checkpoint Structure

Megatron checkpoints use a directory-based structure:
```
checkpoint_dir/
├── mp_rank_00_000/model.pt    # TP rank 0, PP rank 0
├── mp_rank_01_000/model.pt    # TP rank 1, PP rank 0
├── mp_rank_00_001/model.pt    # TP rank 0, PP rank 1
└── mp_rank_01_001/model.pt    # TP rank 1, PP rank 1
```

The directory naming pattern is `mp_rank_TP_PP` where:
- `TP` is the tensor parallel rank (2 digits)
- `PP` is the pipeline parallel rank (3 digits)

Each `model.pt` contains a list of state dictionaries (one per virtual pipeline parallel stage).

**Sources:** [scripts/merge_ckpt/model_merger.py:381-408]()

### Parameter Name Mapping

Megatron uses different naming conventions than Hugging Face. The `MegatronModelMerger` maintains a `params_mapping` dictionary to convert names:

| Megatron Name | Hugging Face Name | Component |
|---------------|-------------------|-----------|
| `embedding.word_embeddings` | `model.embed_tokens` | Word embeddings |
| `self_attention.linear_qkv` | `self_attn.qkv_proj` | Attention QKV projection |
| `self_attention.linear_proj` | `self_attn.o_proj` | Attention output projection |
| `self_attention.q_layernorm` | `self_attn.q_norm` | Query layer norm |
| `self_attention.k_layernorm` | `self_attn.k_norm` | Key layer norm |
| `mlp.linear_fc1` | `mlp.gate_up_proj` | MLP gate+up projection |
| `mlp.linear_fc2` | `mlp.down_proj` | MLP down projection |
| `final_layernorm` | `norm` | Final layer norm |
| `output_layer` | `lm_head` | Language model head |

The mapper also handles MoE-specific parameters like `mlp.router` → `mlp.gate` and MLA (Multi-head Latent Attention) projections.

**Sources:** [scripts/merge_ckpt/model_merger.py:344-379]()

### Tensor Parallel Merging

The `_merge_across_tp()` method at [scripts/merge_ckpt/model_merger.py:410-457]() implements special logic for different parameter types:

**QKV Projection Handling:**
```mermaid
graph LR
    subgraph TP0["TP Rank 0"]
        QKV0["QKV tensor"]
        Q0["Q groups 0-1"]
        K0["K groups 0-1"]
        V0["V groups 0-1"]
    end
    
    subgraph TP1["TP Rank 1"]
        QKV1["QKV tensor"]
        Q1["Q groups 2-3"]
        K1["K groups 2-3"]
        V1["V groups 2-3"]
    end
    
    subgraph Merged["Merged Output"]
        Q_ALL["Q: [Q0, Q1]"]
        K_ALL["K: [K0, K1]"]
        V_ALL["V: [V0, V1]"]
    end
    
    QKV0 --> Q0
    QKV0 --> K0
    QKV0 --> V0
    QKV1 --> Q1
    QKV1 --> K1
    QKV1 --> V1
    
    Q0 --> Q_ALL
    Q1 --> Q_ALL
    K0 --> K_ALL
    K1 --> K_ALL
    V0 --> V_ALL
    V1 --> V_ALL
```

For GQA (Grouped Query Attention), the QKV tensor is chunked per query group, then split into Q/K/V components before concatenation.

**Gate-Up Projection Handling:**
```mermaid
graph LR
    subgraph TP_Ranks["TP Ranks"]
        GATE_UP0["gate_up rank 0<br/>[gate0, up0]"]
        GATE_UP1["gate_up rank 1<br/>[gate1, up1]"]
    end
    
    subgraph Split["Split Each"]
        GATE0["gate0"]
        UP0["up0"]
        GATE1["gate1"]
        UP1["up1"]
    end
    
    subgraph Concat["Concatenate"]
        GATE_MERGED["gate = cat([gate0, gate1])"]
        UP_MERGED["up = cat([up0, up1])"]
    end
    
    GATE_UP0 --> GATE0
    GATE_UP0 --> UP0
    GATE_UP1 --> GATE1
    GATE_UP1 --> UP1
    
    GATE0 --> GATE_MERGED
    GATE1 --> GATE_MERGED
    UP0 --> UP_MERGED
    UP1 --> UP_MERGED
```

**General Tensor Handling:**
- **Column-parallel** (e.g., `linear_fc1`, `linear_qkv`): Concatenate along dim 0 (output dimension)
- **Row-parallel** (e.g., `linear_fc2`, `linear_proj`): Concatenate along dim 1 (input dimension)
- **Replicated** (e.g., layer norms, router, value model output): Take from rank 0 only

**Sources:** [scripts/merge_ckpt/model_merger.py:410-457]()

### Pipeline Parallel Merging

Pipeline parallelism splits model layers across ranks. The `_merge_state_dicts()` method at [scripts/merge_ckpt/model_merger.py:495-541]() handles layer number adjustment:

```python
# Pseudo-code from the implementation
layers_cum = 0  # Cumulative layer count
for vpp_rank in range(vpp_size):
    for pp_rank in range(pp_size):
        layers_handled = 0
        for key in state_dict_keys:
            if "model.layers." in hf_name:
                local_layer_no = extract_layer_number(hf_name)
                global_layer_no = local_layer_no + layers_cum
                hf_name = replace_layer_number(hf_name, global_layer_no)
                layers_handled = max(local_layer_no, layers_handled)
        layers_cum += layers_handled + 1
```

This ensures layers from different PP ranks get sequential global layer numbers in the merged model.

**Sources:** [scripts/merge_ckpt/model_merger.py:495-541]()

---

## Command-Line Interface

The model merger provides a comprehensive CLI with two subcommands:

### Merge Operation

Convert and save distributed checkpoints to Hugging Face format:

**FSDP Example:**
```bash
python scripts/merge_ckpt/model_merger.py merge \
    --backend fsdp \
    --local_dir /path/to/checkpoint/global_step_160/actor \
    --target_dir /path/to/output_hf_model
```

**Megatron Example:**
```bash
python scripts/merge_ckpt/model_merger.py merge \
    --backend megatron \
    --local_dir /path/to/checkpoint/global_step_160/actor \
    --target_dir /path/to/output_hf_model \
    --tie-word-embedding
```

**With Hugging Face Hub Upload:**
```bash
python scripts/merge_ckpt/model_merger.py merge \
    --backend fsdp \
    --local_dir /path/to/checkpoint/global_step_160/actor \
    --target_dir /path/to/output_hf_model \
    --hf_upload_path username/model-name \
    --private
```

### Test Operation

Validate merged checkpoints against a reference Hugging Face model:

```bash
python scripts/merge_ckpt/model_merger.py test \
    --backend fsdp \
    --local_dir /path/to/checkpoint/global_step_160/actor \
    --test_hf_dir /path/to/reference_hf_model
```

The test operation loads the reference model and performs:
- Key presence validation (no missing or extra keys)
- Shape matching for all parameters
- Dtype consistency checks
- Numerical closeness assertion (atol=1e-6, rtol=1e-6 for FSDP; atol=1e-2, rtol=5e-2 for Megatron)

**Sources:** [scripts/merge_ckpt/model_merger.py:598-661](), [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh:1-5]()

### CLI Arguments Reference

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `operation` | Yes | - | `merge` or `test` |
| `--backend` | Yes | - | `fsdp` or `megatron` |
| `--local_dir` | Yes | - | Path to distributed checkpoint |
| `--target_dir` | Merge only | `"tmp"` | Output directory for merged model |
| `--hf_upload_path` | No | None | HF Hub repository ID |
| `--private` | No | False | Create private HF repository |
| `--test_hf_dir` | Test only | - | Reference HF model for validation |
| `--tie-word-embedding` | No | False | Tie embedding weights (Megatron) |
| `--is-value-model` | No | False | Model is value model (Megatron) |
| `--hf_model_path` | No | None | Deprecated; config auto-loaded from checkpoint |

**Sources:** [scripts/merge_ckpt/model_merger.py:598-648]()

---

## Checkpoint Directory Structure

The veRL framework saves checkpoints with the following structure:

```
experiment_name/
└── actor/
    └── global_step_N/
        ├── config.json                          # HF model config
        ├── tokenizer_config.json                # Tokenizer config
        ├── tokenizer.json                       # Tokenizer vocabulary
        ├── model_world_size_8_rank_0.pt         # FSDP shard 0 (if FSDP)
        ├── model_world_size_8_rank_1.pt         # FSDP shard 1
        ├── ...
        └── model_world_size_8_rank_7.pt         # FSDP shard 7
        
        OR
        
        ├── model/                               # Megatron checkpoints (if Megatron)
        │   ├── mp_rank_00_000/
        │   │   └── model.pt
        │   ├── mp_rank_01_000/
        │   │   └── model.pt
        │   └── ...
        └── hf_config/                           # HF config directory
            ├── config.json
            └── tokenizer files
```

The merger automatically detects the backend based on directory structure:
- Presence of `model_world_size_*_rank_*.pt` files → FSDP backend
- Presence of `model/mp_rank_*/model.pt` files → Megatron backend

Configuration files (model config, tokenizer) are saved alongside checkpoints, eliminating the need for `--hf_model_path` in most cases.

**Sources:** [scripts/merge_ckpt/model_merger.py:102-105](), [scripts/merge_ckpt/model_merger.py:337-342]()

---

## Performance Optimizations

### Parallel Shard Loading

Both FSDP and Megatron mergers use `ThreadPoolExecutor` for parallel checkpoint loading:

```python
with ThreadPoolExecutor(max_workers=min(32, os.cpu_count())) as executor:
    futures = [executor.submit(process_one_shard, rank, ...) for rank in range(total_shards)]
    for future in tqdm(futures, desc=f"Loading {total_shards} shards", total=total_shards):
        future.result()
```

This parallelizes I/O operations across up to 32 worker threads, significantly reducing loading time for large checkpoints.

**Sources:** [scripts/merge_ckpt/model_merger.py:232-235](), [scripts/merge_ckpt/model_merger.py:468-471]()

### Memory Management

The merger implements several memory optimization strategies:

1. **In-place state dict deletion**: After merging tensors from each rank, the original rank state dict is deleted with `.pop(key)` to free memory immediately ([scripts/merge_ckpt/model_merger.py:245]())

2. **List deletion after merging**: The full `model_state_dict_lst` is deleted after tensor merging completes ([scripts/merge_ckpt/model_merger.py:261](), [scripts/merge_ckpt/model_merger.py:552]())

3. **Empty weights initialization**: Uses `accelerate.init_empty_weights()` context to create model structure without allocating memory, then loads merged weights ([scripts/merge_ckpt/model_merger.py:134-136]())

4. **BFloat16 conversion during load**: Tensors are converted to `bfloat16` during loading rather than after merging to reduce peak memory usage ([scripts/merge_ckpt/model_merger.py:247](), [scripts/merge_ckpt/model_merger.py:259]())

**Sources:** [scripts/merge_ckpt/model_merger.py:132-142](), [scripts/merge_ckpt/model_merger.py:223-282]()

---

## Error Handling and Validation

### FSDP Validation

The FSDP merger performs several validation checks:

1. **World size detection**: Fails if no `model_world_size_*_rank_0.pt` file exists ([scripts/merge_ckpt/model_merger.py:172-173]())

2. **Mesh dimension support**: Asserts that `mesh_dim_names` is either `("fsdp",)` or `("ddp", "fsdp")` ([scripts/merge_ckpt/model_merger.py:200]())

3. **Placement type support**: Raises `NotImplementedError` for partial placements and FSDP+TP combinations ([scripts/merge_ckpt/model_merger.py:217](), [scripts/merge_ckpt/model_merger.py:278]())

**Sources:** [scripts/merge_ckpt/model_merger.py:165-335]()

### Megatron Validation

The Megatron merger validates:

1. **Checkpoint structure**: Verifies `model.pt` exists in each sharded directory ([scripts/merge_ckpt/model_merger.py:404]())

2. **Key naming conventions**: Ensures keys start with `decoder/embedding/output_layer` rather than `model.` ([scripts/merge_ckpt/model_merger.py:482-493]())

3. **Name mapping completeness**: Asserts that all parameter names can be converted to HF format ([scripts/merge_ckpt/model_merger.py:513]())

4. **Test reference matching**: During test operation, validates that merged model exactly matches reference model structure and values ([scripts/merge_ckpt/model_merger.py:565-584]())

**Sources:** [scripts/merge_ckpt/model_merger.py:395-408](), [scripts/merge_ckpt/model_merger.py:475-493](), [scripts/merge_ckpt/model_merger.py:565-584]()

---

## Integration with Training Workflows

The model merger integrates with the overall Tree-GRPO training pipeline at the checkpoint export stage:

```mermaid
graph TB
    subgraph Training["RL Training (veRL)"]
        CONFIG["Training Config<br/>fsdp or megatron backend"]
        TRAIN["Tree-GRPO Training Loop"]
        SAVE["Checkpoint Save<br/>FSDPCheckpointManager or<br/>MegatronCheckpointManager"]
    end
    
    subgraph Checkpoints["Distributed Checkpoints"]
        ACTOR["actor/global_step_N/<br/>sharded model files"]
        CRITIC["critic/global_step_N/<br/>sharded model files"]
    end
    
    subgraph Conversion["Model Merger"]
        MERGE_SCRIPT["convert_checkpoint_from_verl_to_hf.sh"]
        MERGER["model_merger.py merge"]
    end
    
    subgraph Output["HF Models"]
        ACTOR_HF["actor_hf/<br/>pytorch_model.bin<br/>config.json<br/>tokenizer files"]
        UPLOAD["Optional: HF Hub Upload"]
    end
    
    subgraph Deployment["Model Deployment"]
        INFERENCE["Inference with<br/>transformers.AutoModelForCausalLM"]
        EVAL["Evaluation Scripts"]
    end
    
    CONFIG --> TRAIN
    TRAIN --> SAVE
    SAVE --> ACTOR
    SAVE --> CRITIC
    
    ACTOR --> MERGE_SCRIPT
    MERGE_SCRIPT --> MERGER
    MERGER --> ACTOR_HF
    ACTOR_HF --> UPLOAD
    ACTOR_HF --> INFERENCE
    ACTOR_HF --> EVAL
```

After training completes (see [Tree-GRPO Training](#6.1) or [Baseline GRPO Training](#6.2)), checkpoints are saved in distributed format. The merger converts these to standard HF format for:
- Inference with standard Transformers pipelines
- Evaluation on downstream tasks
- Sharing via Hugging Face Hub
- Further fine-tuning with other frameworks

**Sources:** [scripts/merge_ckpt/convert_checkpoint_from_verl_to_hf.sh:1-5](), [scripts/merge_ckpt/model_merger.py:1-661]()

---

