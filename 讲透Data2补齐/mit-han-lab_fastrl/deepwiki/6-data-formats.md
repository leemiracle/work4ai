<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · page 6 Data Formats · fetched 2026-11-22 -->

# Data Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/Eurus_sample.json](data/Eurus_sample.json)
- [eagle-train/eagle_datagen.py](eagle-train/eagle_datagen.py)

</details>



## Purpose and Scope

This document describes the data formats used throughout the FastRL ecosystem. FastRL handles two distinct categories of training data: **structured reasoning data** for RL training and **conversational data** for Eagle drafter training. Each category has its own input format and corresponding processed format optimized for efficient training.

For detailed information about specific formats:
- Structured reasoning data format used in RL training: see [Structured Reasoning Data Format](#6.1)
- Processed `.pt` file format for Eagle training: see [Processed Training Data Format](#6.2)

For information about dataset preparation workflows: see [Dataset Preparation](#4.1)

---

## Data Format Categories

FastRL processes data through multiple stages, each with distinct format requirements:

| Category | Format Type | Purpose | Primary Consumer |
|----------|------------|---------|------------------|
| **RL Training Data** | JSON with action annotations | Structured reasoning problems for on-policy RL | VeRL Core |
| **Eagle Training Data (Raw)** | Conversational JSON/Parquet | Multi-turn dialogues for training draft models | `eagle_datagen.py` |
| **Eagle Training Data (Processed)** | PyTorch `.pt` tensors | Tokenized sequences with hidden states | `eagle_trainer.py`, `eagle3_trainer.py` |

### RL Training Data

Structured reasoning data follows a specialized format with explicit reasoning actions (`ASSESS`, `ADVANCE`, `VERIFY`, etc.). This format enables the RL agent to learn step-by-step problem-solving strategies.

**File Location**: [data/Eurus_sample.json:1-34]()

**Key Characteristics**:
- System prompt defines available reasoning actions
- User provides mathematical/logical problems
- Assistant responses follow structured action format
- Output format specified (e.g., LaTeX for mathematical answers)

### Eagle Training Data

Conversational data comes from multiple sources (ShareGPT, UltraChat, OpenThoughts2-1M) and gets processed into a unified format before training.

**Processing Pipeline**: [eagle-train/eagle_datagen.py:21-457]()

---

## Data Flow Through the System

```mermaid
graph TB
    subgraph "Input Data Sources"
        RL_JSON["Eurus_sample.json<br/>(Structured Reasoning)"]
        SHAREGPT["ShareGPT_V4.3<br/>(Conversations)"]
        ULTRACHAT["UltraChat_200k<br/>(Conversations)"]
        OPENTHOUGHTS["OpenThoughts2-1M<br/>(Reasoning Conversations)"]
    end
    
    subgraph "Data Processing Layer"
        CREATE_MIXED["create_mixed_dataset.py<br/>Format Standardization"]
        EAGLE_DATAGEN["eagle_datagen.py<br/>Tokenization + Hidden States"]
    end
    
    subgraph "Processed Data Formats"
        EAGLE_MIX["eagle-mix Dataset<br/>Standardized Conversations"]
        PT_FILES[".pt Files<br/>input_ids, hidden_states, loss_mask"]
    end
    
    subgraph "Training Consumers"
        VERL["VeRL Core<br/>RL Training"]
        EAGLE_TRAINER["eagle_trainer.py<br/>eagle3_trainer.py<br/>Eagle Model Training"]
    end
    
    RL_JSON --> VERL
    
    SHAREGPT --> CREATE_MIXED
    ULTRACHAT --> CREATE_MIXED
    OPENTHOUGHTS --> CREATE_MIXED
    
    CREATE_MIXED --> EAGLE_MIX
    EAGLE_MIX --> EAGLE_DATAGEN
    EAGLE_DATAGEN --> PT_FILES
    PT_FILES --> EAGLE_TRAINER
    
    style RL_JSON fill:#f9f9f9
    style PT_FILES fill:#f9f9f9
    style EAGLE_MIX fill:#f9f9f9
```

**Data Flow Architecture**

Sources: [data/Eurus_sample.json:1-34](), [eagle-train/eagle_datagen.py:21-457]()

---

## Conversation Format Processing

The `EagleDatasetGenerator` class handles multiple conversation formats and normalizes them for training:

```mermaid
graph LR
    subgraph "Input Formats"
        SHAREGPT_FMT["ShareGPT Format<br/>{from: 'human/gpt', value: text}"]
        MESSAGES_FMT["Messages Format<br/>{role: 'user/assistant', content: text}"]
        PROMPT_RESP["Prompt/Response<br/>{prompt: str, response: str}"]
    end
    
    subgraph "Processing Methods"
        PROCESS_CONV["process_conversation_item()<br/>line 179-227"]
        CREATE_ENTRY["create_conversation_entry()<br/>line 229-310"]
        FORMAT_CONV["format_conversation()<br/>line 312-323"]
    end
    
    subgraph "Unified Representation"
        MESSAGES["messages list<br/>[{role, content}, ...]"]
        CHAT_TEMPLATE["apply_chat_template()<br/>Model-specific format"]
        TOKENIZED["Tokenized Sequence<br/>input_ids + loss_mask"]
    end
    
    SHAREGPT_FMT --> PROCESS_CONV
    MESSAGES_FMT --> PROCESS_CONV
    PROMPT_RESP --> FORMAT_CONV
    
    PROCESS_CONV --> MESSAGES
    FORMAT_CONV --> MESSAGES
    MESSAGES --> CREATE_ENTRY
    CREATE_ENTRY --> CHAT_TEMPLATE
    CHAT_TEMPLATE --> TOKENIZED
    
    style TOKENIZED fill:#f9f9f9
```

**Conversation Format Normalization Pipeline**

Sources: [eagle-train/eagle_datagen.py:179-323]()

---

## Model-Specific Chat Templates

Different base models require different conversation formatting. The data generation pipeline detects the model type and applies appropriate separators:

| Model Type | Separator (Assistant) | Separator (User) | Detection Logic |
|------------|----------------------|------------------|-----------------|
| **Qwen** | `<|im_end|>\n<|im_start|>assistant\n` | `<|im_end|>\n<|im_start|>user\n` | `"qwen" in base_model_path.lower()` |
| **Llama** | `<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n` | `<|eot_id|><|start_header_id|>user<|end_header_id|>` | `"llama" in base_model_path.lower()` |
| **DeepSeek** | `<｜Assistant｜>\n\n` | `<｜User｜>` | `"deepseek" in base_model_path.lower()` |

**Implementation**: [eagle-train/eagle_datagen.py:46-71]()

The separators are used to:
1. Parse conversation turns: [eagle-train/eagle_datagen.py:259-304]()
2. Calculate loss mask positions to exclude user instructions from training loss

---

## Processed Data Structure

After tokenization and hidden state extraction, data is saved in PyTorch tensor format with the following structure:

### Eagle-2 Format

```mermaid
graph TB
    subgraph "data_N.pt Contents"
        INDEX["index: int<br/>Original dataset position"]
        INPUT_IDS["input_ids: Tensor[seq_len]<br/>Tokenized conversation"]
        HIDDEN_STATE["hidden_state: Tensor[seq_len, hidden_dim]<br/>Last layer activations"]
        LOSS_MASK["loss_mask: Tensor[seq_len]<br/>1=train, 0=ignore"]
        SEQ_LEN["seq_len: int<br/>Sequence length"]
    end
    
    INDEX --> FILE[".pt file"]
    INPUT_IDS --> FILE
    HIDDEN_STATE --> FILE
    LOSS_MASK --> FILE
    SEQ_LEN --> FILE
    
    style FILE fill:#f9f9f9
```

**Eagle-2 Processed Data Structure**

**Creation Logic**: [eagle-train/eagle_datagen.py:371-386]()

### Eagle-3 Format

```mermaid
graph TB
    subgraph "data_N.pt Contents"
        INDEX["index: int"]
        INPUT_IDS["input_ids: Tensor[seq_len]"]
        HIDDEN_STATES_DICT["hidden_states_dict: Dict<br/>layer_2, layer_N/2,<br/>layer_N-3, layer_N"]
        HIDDEN_STATES["hidden_states: Tensor[seq_len, 4*hidden_dim]<br/>Concatenated multi-layer states"]
        LOSS_MASK["loss_mask: Tensor[seq_len]"]
        SEQ_LEN["seq_len: int"]
    end
    
    INDEX --> FILE[".pt file"]
    INPUT_IDS --> FILE
    HIDDEN_STATES_DICT --> FILE
    HIDDEN_STATES --> FILE
    LOSS_MASK --> FILE
    SEQ_LEN --> FILE
    
    style FILE fill:#f9f9f9
```

**Eagle-3 Processed Data Structure**

**Creation Logic**: [eagle-train/eagle_datagen.py:388-407]()

**Key Differences**:
- Eagle-3 extracts hidden states from 4 strategic layers instead of just the final layer
- Layer indices: `[2, num_layers // 2, num_layers - 3, num_layers]`
- Hidden states are concatenated: `4 * hidden_dim` total dimension
- Both dictionary format (per-layer) and concatenated format are saved

Sources: [eagle-train/eagle_datagen.py:371-407]()

---

## Loss Mask Generation

The loss mask determines which tokens contribute to the training loss. User instructions and system prompts are masked out (set to 0), while assistant responses are included (set to 1).

**Masking Logic by Model Type**:

| Model Type | First Turn Masking | Subsequent Turns | Special Handling |
|------------|-------------------|------------------|------------------|
| **Qwen** | Mask `[0 : cur_len + instruction_len - 2]` | Mask `[cur_len - 2 : cur_len + instruction_len - 1]` | Add 2 tokens per turn for separators |
| **Llama** | Mask `[cur_len : cur_len + instruction_len - 2]` | Mask `[cur_len - 3 : cur_len + instruction_len + 1]` | Add 3 tokens per turn (except first) |
| **DeepSeek** | Same as Qwen | Same as Qwen | Add 2 tokens per turn for separators |

**Implementation**: [eagle-train/eagle_datagen.py:257-307]()

### Loss Mask Calculation Flow

```mermaid
graph TD
    START["Initialize loss_mask<br/>torch.ones_like(input_ids)"]
    SPLIT["Split conversation by<br/>sep_user separator"]
    FIRST_TURN["Process first turn:<br/>Combine system + first user msg"]
    
    START --> SPLIT
    SPLIT --> FIRST_TURN
    
    FIRST_TURN --> LOOP{"For each<br/>turn"}
    
    LOOP -->|Yes| SPLIT_ASSISTANT["Split turn by<br/>sep_assistant"]
    SPLIT_ASSISTANT --> CALC_LENS["Calculate:<br/>instruction_len<br/>turn_len"]
    CALC_LENS --> MASK["Apply mask to<br/>instruction portion"]
    MASK --> UPDATE["Update cur_len<br/>position"]
    UPDATE --> LOOP
    
    LOOP -->|No| MASK_END["Mask remaining<br/>tokens: loss_mask[cur_len:]=0"]
    MASK_END --> RETURN["Return loss_mask"]
    
    style RETURN fill:#f9f9f9
```

**Loss Mask Generation Algorithm**

Sources: [eagle-train/eagle_datagen.py:255-307]()

---

## Data Format Specifications

### Eurus Structured Reasoning Format

**Schema**:
```
[
  "system\n\n<system_prompt_defining_actions>\n\nuser\n\n<problem_statement>\n\nassistant\n\n"
]
```

**System Prompt Components**:
- Cutting Knowledge Date
- Available reasoning actions: `[ASSESS]`, `[ADVANCE]`, `[VERIFY]`, `[SIMPLIFY]`, `[SYNTHESIZE]`, `[PIVOT]`, `[OUTPUT]`
- Action format specification
- Output format requirements (e.g., LaTeX with `\boxed{}`)

**Example Entry**: [data/Eurus_sample.json:2-2]()

### Conversational Data (Pre-processing)

**ShareGPT Format**:
```json
{
  "conversations": [
    {"from": "human", "value": "<user_message>"},
    {"from": "gpt", "value": "<assistant_response>"}
  ]
}
```

**Messages Format**:
```json
{
  "messages": [
    {"role": "user", "content": "<user_message>"},
    {"role": "assistant", "content": "<assistant_response>"}
  ]
}
```

**Processing**: [eagle-train/eagle_datagen.py:133-178]()

### Processed Tensor Format

**File Naming**: `data_{index}.pt` where `index` is the original position in the dataset

**Tensor Shapes**:
- `input_ids`: `[seq_len]` - int64 token IDs
- `hidden_state` (Eagle-2): `[seq_len, hidden_dim]` - bfloat16 activations
- `hidden_states` (Eagle-3): `[seq_len, 4*hidden_dim]` - bfloat16 concatenated activations
- `loss_mask`: `[seq_len]` - int64 binary mask

**Constraints**:
- Maximum sequence length: 32,768 tokens (longer sequences are dropped)
- Model-specific maximum: `min(config.max_position_embeddings, 32768)`

**Implementation**: [eagle-train/eagle_datagen.py:339-424]()

---

## Data Loading and Distribution

The `EagleDatasetGenerator` distributes data processing across multiple workers in distributed training:

```mermaid
graph LR
    DATASET["Full Dataset<br/>N samples"]
    
    subgraph "Worker Distribution"
        W0["Worker 0<br/>samples[0::world_size]"]
        W1["Worker 1<br/>samples[1::world_size]"]
        W2["Worker 2<br/>samples[2::world_size]"]
        WN["Worker N<br/>samples[N::world_size]"]
    end
    
    DATASET --> W0
    DATASET --> W1
    DATASET --> W2
    DATASET --> WN
    
    W0 --> OUT0["data_0.pt, data_4.pt, ..."]
    W1 --> OUT1["data_1.pt, data_5.pt, ..."]
    W2 --> OUT2["data_2.pt, data_6.pt, ..."]
    WN --> OUTN["data_3.pt, data_7.pt, ..."]
    
    style OUT0 fill:#f9f9f9
    style OUT1 fill:#f9f9f9
    style OUT2 fill:#f9f9f9
    style OUTN fill:#f9f9f9
```

**Distributed Data Processing Strategy**

**Distribution Logic**: [eagle-train/eagle_datagen.py:325-337]()

Each worker processes every `world_size`-th sample, ensuring balanced workload without data duplication. The original dataset index is preserved in the output filename, making it easy to reconstruct the complete dataset.

Sources: [eagle-train/eagle_datagen.py:325-424]()

---

## Summary Table: All Data Formats

| Format Name | File Extension | Stage | Contains | Primary Use |
|-------------|---------------|-------|----------|-------------|
| Eurus Structured Reasoning | `.json` | Input | System prompts, reasoning problems, action-based solutions | RL training with VeRL |
| ShareGPT Conversations | `.json` | Input | Multi-turn dialogues with `from`/`value` structure | Eagle training dataset source |
| UltraChat Conversations | `.parquet` | Input | Multi-turn dialogues with `messages` structure | Eagle training dataset source |
| Eagle-mix Dataset | `.parquet` | Intermediate | Standardized conversation format | Input to `eagle_datagen.py` |
| Eagle-2 Processed Data | `.pt` | Processed | `input_ids`, `hidden_state` (last layer), `loss_mask` | Training Eagle-2 models |
| Eagle-3 Processed Data | `.pt` | Processed | `input_ids`, `hidden_states` (4 layers), `hidden_states_dict`, `loss_mask` | Training Eagle-3 models |

Sources: [data/Eurus_sample.json:1-34](), [eagle-train/eagle_datagen.py:1-457]()

---

