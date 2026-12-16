<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · extra page Data Generation Pipeline · fetched 2026-11-22 -->

# Data Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/config/datagen_config.yaml](eagle-train/config/datagen_config.yaml)
- [eagle-train/eagle_datagen.py](eagle-train/eagle_datagen.py)

</details>



This document describes the hidden state extraction process performed by `eagle_datagen.py`, which transforms mixed conversational datasets into preprocessed training data for Eagle models. This is Step 3 in the Eagle training workflow, following dataset creation (see [4.1.1](#4.1.1)) and preceding model training (see [4.2](#4.2) and [4.3](#4.3)).

The data generation pipeline extracts hidden states from a base language model and caches them to disk, enabling offline Eagle model training without repeated forward passes through the base model. The pipeline supports both Eagle-2 (single-layer) and Eagle-3 (multi-layer) architectures.

## Overview

The data generation pipeline is implemented in `eagle_datagen.py` and orchestrated by the `EagleDatasetGenerator` class. The process involves:

1. Loading mixed conversational datasets created by `create_mixed_dataset.py`
2. Tokenizing conversations using the base model's tokenizer
3. Creating loss masks to distinguish training targets from context
4. Extracting hidden states from specific layers of the base model
5. Saving preprocessed data as `.pt` files for training

```mermaid
graph TB
    subgraph "Input"
        A["eagle-mix Dataset<br/>(Parquet or HuggingFace format)"]
        B["Base Model<br/>(Llama/Qwen)"]
        C["datagen_config.yaml"]
    end
    
    subgraph "EagleDatasetGenerator"
        D["load_data()<br/>Load and sample dataset"]
        E["distribute_data()<br/>Shard across workers"]
        F["process_dataset()<br/>Tokenize conversations"]
        G["process_data()<br/>Extract hidden states"]
    end
    
    subgraph "Processing Steps"
        H["create_conversation_entry()<br/>Apply chat template"]
        I["Tokenize with truncation"]
        J["Generate loss_mask<br/>using separator tokens"]
        K{mode?}
        L["eagle2:<br/>Extract layer[-1]"]
        M["eagle3:<br/>Extract layers [2, n//2, n-3, n]"]
    end
    
    subgraph "Output"
        N["data_*.pt files<br/>input_ids + hidden_states<br/>+ loss_mask"]
        O["stats.json<br/>max_seq_len, dropped_count"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> H
    H --> I
    I --> J
    J --> G
    G --> K
    K -->|eagle2| L
    K -->|eagle3| M
    L --> N
    M --> N
    G --> O
    
    style K fill:#f0f0f0
    style N fill:#f0f0f0
```

**Sources:** [eagle-train/eagle_datagen.py:21-431](), [eagle-train/README.md:41-47]()

## Configuration

The pipeline is configured using `datagen_config.yaml`, which uses Hydra for parameter management. The configuration file specifies data paths, processing parameters, and model settings.

### Configuration Schema

| Parameter | Type | Description |
|-----------|------|-------------|
| `data.data_path` | string | Path to input dataset (Parquet or HuggingFace format) |
| `data.max_length` | int | Maximum sequence length (default: 35768) |
| `data.save_dir` | string | Output directory for `.pt` files |
| `data.process_rank` | int | Process rank for distributed processing |
| `data.sample_ratio` | float | Fraction of dataset to use (0.0-1.0) |
| `data.mode` | string | Processing mode: `"eagle2"` or `"eagle3"` |
| `data.dp_size` | int | Data parallel size |
| `model.base_model_path` | string | Path to base model for hidden state extraction |

The `main()` function uses Hydra decorators to automatically load this configuration at runtime:

```python
@hydra.main(config_path="config", config_name="datagen_config", version_base=None)
def main(config):
    generator = EagleDatasetGenerator(
        datapath=config.data.data_path,
        max_len=config.data.max_length,
        base_model_path=config.model.base_model_path,
        save_dir=config.data.save_dir,
        sample_ratio=config.data.sample_ratio,
        mode=config.data.mode,
    )
```

**Sources:** [eagle-train/config/datagen_config.yaml:1-12](), [eagle-train/eagle_datagen.py:433-451]()

## EagleDatasetGenerator Class

The `EagleDatasetGenerator` class [eagle-train/eagle_datagen.py:21-431]() orchestrates the entire data generation pipeline. It handles dataset loading, tokenization, conversation formatting, and hidden state extraction.

### Initialization and Model Detection

The constructor initializes distributed training parameters and automatically detects the base model type to apply appropriate conversation formatting:

```mermaid
graph LR
    A["__init__()"] --> B["Load AutoTokenizer"]
    B --> C{Detect model type}
    C -->|"'deepseek' in path"| D["self.model_type = 'deepseek'<br/>Set DeepSeek separators"]
    C -->|"'qwen' in path"| E["self.model_type = 'qwen'<br/>Set Qwen separators"]
    C -->|"'llama' in path"| F["self.model_type = 'llama'<br/>Set Llama3 separators"]
    C -->|"unknown"| G["Generic separators"]
    D --> H["Load base model with<br/>flash_attention_2"]
    E --> H
    F --> H
    G --> H
```

The model type detection [eagle-train/eagle_datagen.py:46-66]() sets conversation separators specific to each model family:

| Model Type | Assistant Separator | User Separator |
|------------|-------------------|----------------|
| DeepSeek | `<｜Assistant｜>\n\n` | `<｜User｜>` |
| Qwen | `<\|im_end\|>\n<\|im_start\|>assistant\n` | `<\|im_end\|>\n<\|im_start\|>user\n` |
| Llama | `<\|eot_id\|><\|start_header_id\|>assistant<\|end_header_id\|>\n\n` | `<\|eot_id\|><\|start_header_id\|>user<\|end_header_id\|>` |

**Sources:** [eagle-train/eagle_datagen.py:23-106]()

## Data Loading and Distribution

### Dataset Loading

The `load_data()` method [eagle-train/eagle_datagen.py:109-131]() supports multiple dataset formats and implements random sampling:

```mermaid
graph TB
    A["load_data(datapath)"] --> B{Check format}
    B -->|"*.parquet files"| C["load_dataset('parquet')"]
    B -->|"HuggingFace dataset"| D["load_from_disk()"]
    C --> E["Calculate samples<br/>num_samples * sample_ratio"]
    D --> E
    E --> F["torch.randperm()<br/>Random sampling"]
    F --> G["full_dataset.select(indices)"]
    G --> H["self.dataset<br/>(sampled data)"]
```

The sampling mechanism [eagle-train/eagle_datagen.py:122-130]() enables processing subsets of large datasets:

```python
ratio = self.sample_ratio
num_samples = len(full_dataset)
samples_to_keep = int(num_samples * ratio)

indices = torch.randperm(num_samples)[:samples_to_keep].tolist()
self.dataset = full_dataset.select(indices)
```

### Distributed Data Sharding

The `distribute_data()` method [eagle-train/eagle_datagen.py:325-337]() implements round-robin distribution across workers:

```mermaid
graph LR
    A["distribute_data()"] --> B["Calculate worker_indices<br/>range(rank, num_samples, world_size)"]
    B --> C["Select samples<br/>self.dataset[i] for i in worker_indices"]
    C --> D["self.worker_data"]
    
    E["Worker 0"] -.processes.-> F["Samples 0, 4, 8, ..."]
    G["Worker 1"] -.processes.-> H["Samples 1, 5, 9, ..."]
    I["Worker 2"] -.processes.-> J["Samples 2, 6, 10, ..."]
    K["Worker 3"] -.processes.-> L["Samples 3, 7, 11, ..."]
```

**Sources:** [eagle-train/eagle_datagen.py:109-137](), [eagle-train/eagle_datagen.py:325-337]()

## Conversation Processing

### Multi-Format Support

The `process_dataset()` method [eagle-train/eagle_datagen.py:133-177]() handles three dataset formats:

1. **Conversations format**: ShareGPT-style with `"conversations"` field
2. **Messages format**: OpenAI-style with `"messages"` field
3. **Prompt/Response pairs**: Simple two-turn conversations

```mermaid
graph TB
    A["process_dataset(ds)"] --> B{Dataset format?}
    B -->|"'conversations' field"| C["process_conversation_item()"]
    B -->|"'messages' field"| D["Extract role/content pairs<br/>create_conversation_entry()"]
    B -->|"'prompt'+'response'"| E["format_conversation()"]
    
    C --> F["create_conversation_entry()"]
    E --> F
    
    F --> G["tokenizer.apply_chat_template()"]
    G --> H["Tokenize with truncation<br/>max_length=self.max_len"]
    H --> I["Generate loss_mask<br/>using separator positions"]
```

### Loss Mask Generation

The `create_conversation_entry()` method [eagle-train/eagle_datagen.py:229-310]() generates loss masks that specify which tokens should contribute to training loss. The masking strategy varies by model type:

**Qwen/DeepSeek Models** [eagle-train/eagle_datagen.py:283-292]():
- Mask all tokens before assistant responses
- For first turn: mask `[0 : cur_len + instruction_len - 2]`
- For subsequent turns: mask `[cur_len - 2 : cur_len + instruction_len - 1]`

**Llama Models** [eagle-train/eagle_datagen.py:293-301]():
- Mask system and user messages
- For first turn: mask `[cur_len : cur_len + instruction_len - 2]`
- For subsequent turns: mask `[cur_len - 3 : cur_len + instruction_len + 1]`

The masking algorithm splits conversations by separator tokens and calculates token boundaries:

```python
turns = conversation.split(self.sep_user)
cur_len = 1
loss_mask[:cur_len] = 0  # Mask beginning token

for i, turn in enumerate(turns):
    turn_len = len(self.tokenizer(turn).input_ids)
    parts = turn.split(self.sep_assistant)
    parts[0] += self.sep_assistant
    instruction_len = len(self.tokenizer(parts[0]).input_ids)
    
    # Mask user portion, keep assistant portion
    loss_mask[cur_len : cur_len + instruction_len] = 0
```

**Sources:** [eagle-train/eagle_datagen.py:133-310]()

## Hidden State Extraction

### Processing Mode Selection

The `process_data()` method [eagle-train/eagle_datagen.py:339-424]() extracts hidden states from the base model. The extraction strategy depends on the `mode` parameter:

```mermaid
graph TB
    A["process_data()"] --> B["Load input_ids and loss_mask"]
    B --> C["Forward pass through base_model<br/>output_hidden_states=True"]
    C --> D{mode?}
    
    D -->|eagle2| E["Extract single layer<br/>hidden_states[-1]"]
    D -->|eagle3| F["Extract multiple layers<br/>[2, n//2, n-3, n]"]
    
    E --> G["Save data_*.pt<br/>input_ids, hidden_state<br/>loss_mask, seq_len"]
    F --> H["Save data_*.pt<br/>input_ids, hidden_states_dict<br/>hidden_states, loss_mask, seq_len"]
```

### Eagle-2 Mode

Eagle-2 mode [eagle-train/eagle_datagen.py:371-386]() extracts only the final layer's hidden states:

```python
if self.mode == "eagle2":
    with torch.no_grad():
        outputs = self.base_model(input_ids=input_ids, output_hidden_states=True)
        num_layers = self.base_model.config.num_hidden_layers
        hidden_state = outputs.hidden_states[-1]  # Last layer only
    
    processed_data = {
        "index": orig_idx,
        "input_ids": input_ids.cpu().squeeze(0),
        "hidden_state": hidden_state.cpu().squeeze(0),
        "loss_mask": loss_mask,
        "seq_len": seq_len,
    }
```

### Eagle-3 Mode

Eagle-3 mode [eagle-train/eagle_datagen.py:387-407]() extracts multiple strategic layers and concatenates them:

| Layer Index | Description |
|-------------|-------------|
| 2 | Early layer for low-level features |
| `n // 2` | Middle layer for mid-level representations |
| `n - 3` | Near-final layer for high-level semantics |
| `n` | Final layer for token predictions |

```python
if self.mode == "eagle3":
    with torch.no_grad():
        outputs = self.base_model(input_ids=input_ids, output_hidden_states=True)
        num_layers = self.base_model.config.num_hidden_layers
        target_layers = [2, num_layers // 2, num_layers - 3, num_layers]
        hidden_states_dict = {
            f"layer_{i}": outputs.hidden_states[i].bfloat16().cpu() 
            for i in target_layers
        }
        hidden_states = torch.cat(list(hidden_states_dict.values()), dim=-1)
    
    processed_data = {
        "index": orig_idx,
        "input_ids": input_ids.cpu().squeeze(0),
        "hidden_states_dict": hidden_states_dict,
        "hidden_states": hidden_states.squeeze(0),  # Concatenated
        "loss_mask": loss_mask,
        "seq_len": seq_len,
    }
```

The concatenated `hidden_states` tensor has shape `[seq_len, hidden_dim * 4]` since it combines four layers.

**Sources:** [eagle-train/eagle_datagen.py:339-424]()

## Sequence Length Handling

The pipeline implements multiple safeguards for sequence length:

```mermaid
graph LR
    A["Input sequence"] --> B{Check length}
    B -->|"> 32768"| C["Drop sequence<br/>dropped_count++"]
    B -->|"<= 32768"| D["Truncate to max_len<br/>during tokenization"]
    D --> E["Process and save"]
    
    F["Model config"] --> G["model_max_length"]
    G --> H["self.max_len = min(max_len, model_max_length)"]
```

**Truncation Strategy:**
1. Model's `max_position_embeddings` is checked [eagle-train/eagle_datagen.py:101-105]()
2. `max_len` is capped at model's context window
3. Tokenization uses `truncation=True` [eagle-train/eagle_datagen.py:247-253]()
4. Sequences > 32768 tokens are dropped entirely [eagle-train/eagle_datagen.py:361-363]()

**Sources:** [eagle-train/eagle_datagen.py:101-105](), [eagle-train/eagle_datagen.py:361-363]()

## Output Format

### Per-Sample Output Files

Each processed sample is saved as a separate `.pt` file named `data_{index}.pt` where `index` is the original dataset index. This design enables:
- Parallel processing without conflicts
- Resumable data generation (existing files are skipped [eagle-train/eagle_datagen.py:352-355]())
- Easy inspection of individual samples

**Eagle-2 Output Structure:**
```python
{
    "index": int,              # Original dataset index
    "input_ids": Tensor[seq_len],
    "hidden_state": Tensor[seq_len, hidden_dim],
    "loss_mask": Tensor[seq_len],
    "seq_len": int
}
```

**Eagle-3 Output Structure:**
```python
{
    "index": int,
    "input_ids": Tensor[seq_len],
    "hidden_states_dict": {
        "layer_2": Tensor[1, seq_len, hidden_dim],
        "layer_{n//2}": Tensor[1, seq_len, hidden_dim],
        "layer_{n-3}": Tensor[1, seq_len, hidden_dim],
        "layer_{n}": Tensor[1, seq_len, hidden_dim]
    },
    "hidden_states": Tensor[seq_len, hidden_dim * 4],  # Concatenated
    "loss_mask": Tensor[seq_len],
    "seq_len": int
}
```

### Statistics File

Rank 0 saves a `stats.json` file [eagle-train/eagle_datagen.py:416-423]() containing:
```json
{
    "max_seq_len": 32768,
    "dropped_count": 42
}
```

**Sources:** [eagle-train/eagle_datagen.py:379-407](), [eagle-train/eagle_datagen.py:416-423]()

## Distributed Execution

### Process Group Initialization

The pipeline uses PyTorch distributed for multi-GPU/multi-node processing:

```mermaid
graph TB
    A["main()"] --> B["initialize_global_process_group()"]
    B --> C["Set RANK, LOCAL_RANK, WORLD_SIZE<br/>from environment variables"]
    C --> D["torch.cuda.set_device(local_rank)"]
    D --> E["dist.barrier()<br/>(if world_size > 1)"]
    E --> F["init_device_mesh('cuda', world_size)"]
    F --> G["EagleDatasetGenerator<br/>(per-process instance)"]
    G --> H["Each process handles<br/>rank, rank+world_size, rank+2*world_size, ..."]
```

The base model is loaded with device mapping [eagle-train/eagle_datagen.py:86-92]():
```python
self.base_model = AutoModelForCausalLM.from_pretrained(
    base_model_path,
    torch_dtype=torch.bfloat16,
    device_map={"": f"cuda:{self.local_rank}"},  # Pin to local GPU
    trust_remote_code=True,
    attn_implementation="flash_attention_2",
)
```

### Memory Optimization

The pipeline enables gradient checkpointing to reduce memory usage [eagle-train/eagle_datagen.py:96-98]():
```python
if hasattr(self.base_model, 'gradient_checkpointing_enable'):
    self.base_model.gradient_checkpointing_enable()
```

All forward passes are performed under `torch.no_grad()` [eagle-train/eagle_datagen.py:339]() and gradients are globally disabled [eagle-train/eagle_datagen.py:455]():
```python
torch.set_grad_enabled(False)
```

**Sources:** [eagle-train/eagle_datagen.py:86-98](), [eagle-train/eagle_datagen.py:433-456]()

## Usage Example

To run the data generation pipeline:

```bash
# Single-node execution
srun -J datagen -N 1 --exclusive bash scripts/datagen_eagle2.sh

# Multi-node execution (modify config for dp_size > 1)
srun -J datagen -N 4 --exclusive bash scripts/datagen_eagle2.sh
```

The script should configure `datagen_config.yaml` with appropriate paths and parameters before execution. The pipeline will:
1. Load and shard the dataset across workers
2. Process conversations and generate loss masks
3. Extract hidden states from the base model
4. Save individual `.pt` files to `save_dir`
5. Report statistics including dropped sequences and maximum sequence length

For Eagle-3 models, first generate frequency mappings (see [4.3.1](#4.3.1)) before running data generation with `mode: eagle3`.

**Sources:** [eagle-train/README.md:41-47](), [eagle-train/eagle_datagen.py:433-456]()

---

