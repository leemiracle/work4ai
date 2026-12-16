<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/fastrl · extra page Frequency Mapping for Eagle-3 · fetched 2026-11-22 -->

# Frequency Mapping for Eagle-3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eagle-train/README.md](eagle-train/README.md)
- [eagle-train/freq_map/generate_freq.py](eagle-train/freq_map/generate_freq.py)

</details>



## Purpose and Scope

This document explains the frequency mapping generation process required for Eagle-3 models. Frequency mapping creates optimized vocabulary mappings (`d2t` and `t2d`) that enable Eagle-3 to use a reduced vocabulary for more efficient token prediction. This is a prerequisite step before training Eagle-3 models.

For the overall Eagle-3 training process, see [Eagle-3 Training](#4.3). For dataset preparation that precedes this step, see [Creating Mixed Datasets](#4.1.1).

**Sources:** [eagle-train/README.md:33-39]()

## Overview

Eagle-3 uses vocabulary pruning to improve prediction efficiency by focusing on the most frequently occurring tokens in the training dataset. The frequency mapping process analyzes token distributions and generates two critical mappings:

- **`d2t` (draft-to-target)**: Maps Eagle-3's reduced vocabulary indices to the original model's token IDs
- **`t2d` (target-to-draft)**: Boolean mask indicating which tokens from the original vocabulary are included in the reduced set

This optimization allows Eagle-3 to predict only the most common tokens, significantly reducing the computational cost of the draft head while maintaining high acceptance rates during speculative decoding.

**Sources:** [eagle-train/freq_map/generate_freq.py:292-300]()

## Frequency Mapping Pipeline

```mermaid
graph TD
    A["load_from_disk()<br/>eagle-mix dataset"] --> B["TokenizationProcessor<br/>initialize per worker"]
    B --> C["multiprocessing.Pool<br/>parallel processing"]
    C --> D["process_data_chunk()<br/>tokenize conversations"]
    D --> E["Counter.update()<br/>token frequency tracking"]
    E --> F["merge_counters()<br/>aggregate results"]
    F --> G["sorted by frequency<br/>identify top-k tokens"]
    G --> H{"EOS token<br/>in top-k?"}
    H -->|No| I["Add EOS to freq_ids<br/>remove lowest freq token"]
    H -->|Yes| J["Use top-k as freq_ids"]
    I --> K["Generate d2t mapping<br/>used_tokens[i] - i"]
    J --> K
    K --> L["Generate t2d mask<br/>boolean per vocab token"]
    L --> M["torch.save()<br/>freq_{r}.pt"]
    
    style B fill:#f0f0f0
    style C fill:#f0f0f0
    style K fill:#f0f0f0
    style L fill:#f0f0f0
```

**Diagram: End-to-end frequency mapping generation pipeline**

**Sources:** [eagle-train/freq_map/generate_freq.py:203-310]()

## TokenizationProcessor Class

The `TokenizationProcessor` class handles conversation-to-token conversion across multiple model formats. It automatically detects model types and applies appropriate chat templates.

### Model Type Detection

```mermaid
graph LR
    A["model_path"] --> B{"Model type<br/>detection"}
    B -->|"contains 'deepseek'"| C["DeepSeek format<br/>sep_assistant='<｜Assistant｜>'"]
    B -->|"contains 'qwen'"| D["Qwen format<br/>sep_assistant='<|im_start|>assistant'"]
    B -->|"contains 'llama'"| E["Llama format<br/>sep_assistant='<|start_header_id|>'"]
    B -->|"default"| F["Generic format<br/>fallback separators"]
    
    C --> G["AutoTokenizer.from_pretrained()"]
    D --> G
    E --> G
    F --> G
```

**Diagram: Model type detection and tokenizer initialization**

**Sources:** [eagle-train/freq_map/generate_freq.py:41-86]()

### Supported Conversation Formats

The processor handles multiple dataset formats through specialized methods:

| Method | Format | Source Field | Description |
|--------|--------|--------------|-------------|
| `process_conversation_item()` | ShareGPT | `conversations` | Multi-turn dialogues with role/value pairs |
| `process_messages_item()` | OpenAI-style | `messages` | Standard messages array with role/content |
| `process_text_item()` | Plain text | `text` | Simple text without structure |
| `process_prompt_response_item()` | Prompt/Response | `prompt`, `response` | Single-turn Q&A pairs |

**Sources:** [eagle-train/freq_map/generate_freq.py:88-201]()

### Chat Template Application

The processor applies model-specific chat templates to ensure consistency with how the base model processes conversations:

```mermaid
graph TD
    A["messages list<br/>role + content"] --> B["tokenizer.apply_chat_template()<br/>tokenize=False"]
    B --> C["formatted conversation<br/>with special tokens"]
    C --> D["tokenizer()<br/>add_special_tokens=False"]
    D --> E["input_ids tensor"]
    E --> F["tolist()<br/>return token IDs"]
    
    B -.failure.-> G["Exception handler<br/>fallback"]
    G --> H["Simple concatenation<br/>join content"]
    H --> D
    
    style B fill:#f0f0f0
    style D fill:#f0f0f0
```

**Diagram: Chat template application with fallback mechanism**

**Sources:** [eagle-train/freq_map/generate_freq.py:177-201]()

## Parallel Processing Architecture

The script uses multiprocessing to efficiently process large datasets across multiple CPU cores:

```mermaid
graph TB
    A["dataset_list<br/>[sample_0, ..., sample_N]"] --> B["Split into chunks<br/>chunk_size = N / num_proc"]
    B --> C1["Process 0<br/>process_data_chunk()"]
    B --> C2["Process 1<br/>process_data_chunk()"]
    B --> C3["Process 2<br/>process_data_chunk()"]
    B --> C4["Process N<br/>process_data_chunk()"]
    
    C1 --> D1["Counter()<br/>local token counts"]
    C2 --> D2["Counter()<br/>local token counts"]
    C3 --> D3["Counter()<br/>local token counts"]
    C4 --> D4["Counter()<br/>local token counts"]
    
    D1 --> E["merge_counters()<br/>aggregate all counts"]
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F["global Counter<br/>token_id: frequency"]
    
    style B fill:#f0f0f0
    style E fill:#f0f0f0
```

**Diagram: Multiprocessing parallelization strategy**

Each worker process initializes its own `TokenizationProcessor` instance to avoid serialization overhead, then returns a `Counter` object with token frequencies from its chunk.

**Sources:** [eagle-train/freq_map/generate_freq.py:18-38](), [eagle-train/freq_map/generate_freq.py:210-232]()

## Mapping Generation Algorithm

### Token Selection Strategy

After computing token frequencies, the algorithm selects the top-k most frequent tokens while ensuring critical tokens (like EOS) are always included:

```mermaid
graph TD
    A["sorted token_counter<br/>by frequency desc"] --> B["ids, frequencies = zip()"]
    B --> C{"vocab_size r<br/>from args"}
    C --> D["Get top r tokens<br/>ids[:r]"]
    D --> E{"eos_token_id<br/>in top r?"}
    E -->|Yes| F["freq_ids = ids[:r]"]
    E -->|No| G["freq_ids = ids[:r-1] + [eos_token_id]"]
    F --> H["used_tokens = sorted(freq_ids)"]
    G --> H
    H --> I["Calculate d2t mapping"]
    H --> J["Calculate t2d mask"]
```

**Diagram: Token selection with EOS guarantee**

**Sources:** [eagle-train/freq_map/generate_freq.py:266-291]()

### Draft-to-Target Mapping (d2t)

The `d2t` mapping converts draft model token indices to original vocabulary token IDs:

```
d2t[i] = used_tokens[i] - i
```

This compact representation stores only the offset needed to map from contiguous draft indices to potentially sparse target token IDs.

**Example:**
- `used_tokens = [0, 5, 10, 15, 100]` (sorted)
- `d2t[0] = 0 - 0 = 0` (draft index 0 → target token 0)
- `d2t[1] = 5 - 1 = 4` (draft index 1 → target token 5)
- `d2t[2] = 10 - 2 = 8` (draft index 2 → target token 10)
- `d2t[4] = 100 - 4 = 96` (draft index 4 → target token 100)

**Sources:** [eagle-train/freq_map/generate_freq.py:292-294]()

### Target-to-Draft Mask (t2d)

The `t2d` mapping is a boolean tensor indicating which original vocabulary tokens are included in the reduced set:

```
t2d[i] = (i in used_tokens) for i in range(vocab_size)
```

This enables efficient checking during inference to determine if a target model token has a corresponding draft representation.

**Sources:** [eagle-train/freq_map/generate_freq.py:295-297]()

## Output Format

### File Structure

The script generates frequency mapping files with the naming convention `freq_{r}.pt`, where `r` is the reduced vocabulary size:

```
freq_map/
└── {model_name}/
    ├── freq_16384.pt
    ├── freq_32768.pt
    └── freq_65536.pt
```

Each file contains a dictionary with two tensors:

| Key | Type | Shape | Description |
|-----|------|-------|-------------|
| `d2t` | `torch.Tensor` (int64) | `[reduced_vocab_size]` | Draft-to-target token ID offsets |
| `t2d` | `torch.Tensor` (bool) | `[full_vocab_size]` | Boolean mask for included tokens |

**Sources:** [eagle-train/freq_map/generate_freq.py:298-309]()

### Coverage Statistics

The script reports coverage statistics showing what percentage of tokens in the dataset are captured by the reduced vocabulary:

```python
top_r_frequency_sum = sum(freq for token_id, freq in sort_by_freq[:r] if token_id in freq_ids)
top_r_ratio = top_r_frequency_sum / num_tokens
print(f"Top {r} token frequency ratio: {top_r_ratio:.2%}")
```

Typical coverage for `r=32768` on conversational datasets ranges from 95-99%, meaning the reduced vocabulary captures nearly all tokens while using only a fraction of the full vocabulary.

**Sources:** [eagle-train/freq_map/generate_freq.py:283-286]()

## Usage Example

### Command-Line Interface

```bash
python freq_map/generate_freq.py \
  --model_path Qwen/Qwen2.5-7B-Instruct \
  --dataset_path dataset/eagle-mix \
  --vocab_size 32768 \
  --save_path freq_map \
  --num_proc 32
```

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_name` | str | (auto-detected) | Model identifier for output directory |
| `--model_path` | str | `Qwen/Qwen2.5-7B-Instruct` | Path or HuggingFace model ID |
| `--dataset_path` | str | `dataset/eagle-mix` | Path to preprocessed dataset |
| `--vocab_size` | list[int] | `[32768]` | Reduced vocabulary sizes to generate |
| `--max_length` | int | `32768` | Maximum sequence length (unused) |
| `--save_path` | str | `freq_map` | Output directory for frequency maps |
| `--num_proc` | int | `32` | Number of parallel processes |

**Sources:** [eagle-train/freq_map/generate_freq.py:313-332]()

### Output Log Example

```
Tokenizer vocab_size: 151936
Model config vocab_size: 151936
Number of added special tokens: 0
Detected Qwen model type
Separator lengths - Assistant: 5, User: 4
Processing 250000 samples with 32 processes
Processing chunks: 100%|████████████| 32/32

Processed 85234567 tokens
Found 98432 unique tokens

Top 10 most frequent tokens:
 1. Token   220 (' '): 8523456 times (10.00%)
 2. Token   627 ('the'): 4261728 times (5.00%)
 3. Token  1820 ('.'): 3408517 times (4.00%)
...

Top 32768 token frequency ratio: 98.45%
```

**Sources:** [eagle-train/freq_map/generate_freq.py:238-254]()

## Integration with Eagle-3 Training

The generated frequency mappings are loaded during Eagle-3 training to initialize the draft head's vocabulary. The training script uses these mappings to:

1. **Initialize reduced embedding matrices**: Only allocate parameters for the `r` most frequent tokens
2. **Map predictions**: Convert draft model logits to target vocabulary space during inference
3. **Filter training targets**: Focus loss computation on the reduced vocabulary

This preprocessing step is critical for Eagle-3's efficiency gains - by reducing the output vocabulary from ~150K tokens to ~32K tokens, the draft head becomes 4-5x smaller while maintaining high accuracy on common tokens.

**Sources:** [eagle-train/README.md:33-39]()

---

