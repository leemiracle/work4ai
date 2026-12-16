<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · page 3 Software Guide · fetched 2026-11-22 -->

# Software Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_spatten_llama.py](run_spatten_llama.py)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the SpAtten software implementation for efficient LLM inference with dynamic token pruning. The software layer implements algorithm-level optimizations that reduce memory footprint and computation during text generation by selectively pruning unimportant tokens from the KV cache.

This guide covers:
- The Python `spatten_llm` package architecture and integration with Hugging Face transformers
- Token pruning mechanisms and strategies
- The inference pipeline and how pruning decisions are made
- API usage and configuration parameters

For hardware accelerator implementation details, see [Hardware Architecture](#4). For initial setup and running the software, see [Getting Started](#2).

**Sources:** [README.md:1-17](), [README.md:37-56]()

---

## Software Architecture Overview

The SpAtten software implementation is built as a Python package that extends Hugging Face's transformers library with KV cache pruning capabilities. The architecture consists of three primary layers:

**Diagram: SpAtten Software Architecture**

```mermaid
graph TB
    subgraph "User Application Layer"
        SCRIPT["run_spatten_llama.py<br/>Main Execution Script"]
        CONFIG["Configuration<br/>start_size, important_size, recent_size"]
    end
    
    subgraph "spatten_llm Package"
        ENABLE["enable_spatten_llm()<br/>Initialization Function"]
        UTILS["utils Module<br/>load(), download_url(), load_jsonl()"]
        KVCACHE["KVCache Class<br/>apply_token_pruning()"]
    end
    
    subgraph "Transformers Integration"
        LLAMAMODEL["LlamaForCausalLM<br/>Hugging Face Model"]
        LLAMAATTN["LlamaAttention<br/>attn_scores Collection"]
        TOKENIZER["LlamaTokenizer<br/>Text Processing"]
    end
    
    subgraph "Inference Pipeline"
        GENERATE["greedy_generate()<br/>Token Generation Loop"]
        INFERENCE["spatten_inference()<br/>Multi-Turn Orchestration"]
        PRUNE["Token Pruning Logic<br/>Score-Based Selection"]
    end
    
    SCRIPT --> CONFIG
    SCRIPT --> UTILS
    SCRIPT --> ENABLE
    SCRIPT --> INFERENCE
    
    ENABLE --> KVCACHE
    ENABLE --> LLAMAMODEL
    
    INFERENCE --> GENERATE
    INFERENCE --> PRUNE
    INFERENCE --> LLAMAATTN
    
    GENERATE --> LLAMAMODEL
    GENERATE --> TOKENIZER
    
    PRUNE --> KVCACHE
    PRUNE --> LLAMAATTN
```

The software implements a hook-based approach where `enable_spatten_llm()` modifies the model to collect attention scores during inference, and `spatten_inference()` applies pruning between generation rounds based on these scores.

**Sources:** [run_spatten_llama.py:1-16](), [run_spatten_llama.py:91-124]()

---

## Core Components

### Main Execution Script

The primary entry point is `run_spatten_llama.py`, which orchestrates model loading, dataset processing, and multi-turn inference with token pruning.

**Diagram: run_spatten_llama.py Execution Flow**

```mermaid
graph LR
    subgraph "main() Function"
        A["Parse Arguments<br/>model_name_or_path, data_root<br/>start_size, important_size, recent_size"]
        B["load()<br/>Load Model & Tokenizer"]
        C["load_jsonl()<br/>Load MT-Bench Dataset"]
        D["enable_spatten_llm()<br/>Initialize KV Cache Pruning"]
        E["spatten_inference()<br/>Run Multi-Turn Generation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

| Function | Location | Purpose |
|----------|----------|---------|
| `main()` | [run_spatten_llama.py:91-124]() | Orchestrates entire execution pipeline |
| `load()` | [run_spatten_llama.py:14]() | Loads pre-trained model and tokenizer from spatten_llm.utils |
| `load_jsonl()` | [run_spatten_llama.py:14]() | Parses MT-Bench prompts from JSONL format |
| `enable_spatten_llm()` | [run_spatten_llama.py:15](), [run_spatten_llama.py:110-115]() | Configures KV cache with pruning parameters |

**Sources:** [run_spatten_llama.py:91-144]()

---

## Inference Pipeline

The inference pipeline implements token-by-token generation with periodic KV cache pruning. The pruning occurs between conversation turns to manage memory as the context grows.

**Diagram: spatten_inference() Pipeline**

```mermaid
graph TB
    START["spatten_inference()<br/>Entry Point"]
    INIT["Initialize past_key_values = None<br/>n_token_pruned_cumulative = 0"]
    
    subgraph "Per-Prompt Loop"
        PROMPT["Format Prompt<br/>USER: {prompt} ASSISTANT:"]
        TOKENIZE["tokenizer()<br/>Convert to input_ids"]
        
        CHECKIDX{"idx > 0?<br/>Is this after first prompt?"}
        
        subgraph "Token Pruning Block"
            COLLECT["Collect attn_scores<br/>from all LlamaAttention modules"]
            CALCSPACE["Calculate space_needed<br/>seq_len + max_gen_len"]
            APPLYPRUN["kv_cache.apply_token_pruning()<br/>past_key_values, space_needed, attn_score_all"]
            COUNTTOK["Count Pruned Tokens<br/>n_token_prev - n_token_remained"]
        end
        
        GENERATE["greedy_generate()<br/>Generate Response Tokens"]
    end
    
    OUTPUT["Return past_key_values<br/>with pruned KV cache"]
    
    START --> INIT
    INIT --> PROMPT
    PROMPT --> TOKENIZE
    TOKENIZE --> CHECKIDX
    
    CHECKIDX -->|Yes| COLLECT
    CHECKIDX -->|No| GENERATE
    
    COLLECT --> CALCSPACE
    CALCSPACE --> APPLYPRUN
    APPLYPRUN --> COUNTTOK
    COUNTTOK --> GENERATE
    
    GENERATE --> PROMPT
    PROMPT --> OUTPUT
```

**Key Implementation Details:**

1. **Attention Score Collection** [run_spatten_llama.py:74-77]():
   ```python
   attn_score_all = []
   for m in model.modules():
       if isinstance(m, LlamaAttention):
           attn_score_all.append(m.attn_scores)
   ```
   Iterates through all model modules to extract attention scores from each `LlamaAttention` layer.

2. **Pruning Trigger** [run_spatten_llama.py:71-83]():
   Pruning only occurs when `idx > 0`, meaning the first prompt is never pruned. This preserves the initial context while managing memory for subsequent turns.

3. **Space Calculation** [run_spatten_llama.py:72]():
   ```python
   space_needed = seq_len + max_gen_len
   ```
   Determines how much KV cache space is required for the next generation round.

4. **Pruning Statistics** [run_spatten_llama.py:78-83]():
   Tracks both per-round and cumulative token pruning to monitor efficiency:
   ```python
   n_token_pruned = n_token_prev - n_token_remained
   n_token_pruned_cumulative += n_token_pruned
   ```

**Sources:** [run_spatten_llama.py:60-88]()

---

## Token Generation

The `greedy_generate()` function implements the core token-by-token generation loop with KV cache reuse.

**Diagram: greedy_generate() Execution**

```mermaid
graph TB
    ENTRY["greedy_generate()<br/>input_ids, past_key_values, max_gen_len"]
    
    FIRSTPASS["model(input_ids, past_key_values, use_cache=True)<br/>Initial Forward Pass"]
    GETLOGITS["outputs.logits[:, -1, :].argmax()<br/>Select Most Likely Token"]
    INITLIST["generated_ids = [pred_token_idx]<br/>pos = 0"]
    
    subgraph "Generation Loop (max_gen_len-1 iterations)"
        FORWARD["model(pred_token_idx, past_key_values)<br/>Forward Pass with Single Token"]
        PREDICT["argmax(logits[:, -1, :])<br/>Get Next Token"]
        DECODE["tokenizer.decode(generated_ids)<br/>Convert to Text"]
        PRINT["Print Generated Words<br/>Incremental Output"]
        CHECKEOS{"pred_token_idx ==<br/>eos_token_id?"}
    end
    
    RETURN["Return past_key_values<br/>Updated KV Cache"]
    
    ENTRY --> FIRSTPASS
    FIRSTPASS --> GETLOGITS
    GETLOGITS --> INITLIST
    INITLIST --> FORWARD
    
    FORWARD --> PREDICT
    PREDICT --> DECODE
    DECODE --> PRINT
    PRINT --> CHECKEOS
    
    CHECKEOS -->|No| FORWARD
    CHECKEOS -->|Yes| RETURN
```

**Key Features:**

| Feature | Implementation | Location |
|---------|---------------|----------|
| **KV Cache Reuse** | `use_cache=True` enables past_key_values reuse across tokens | [run_spatten_llama.py:23](), [run_spatten_llama.py:33]() |
| **Greedy Decoding** | `argmax()` selects highest probability token | [run_spatten_llama.py:26](), [run_spatten_llama.py:36]() |
| **Incremental Output** | Prints words as they complete, not token-by-token | [run_spatten_llama.py:49-52]() |
| **EOS Detection** | Stops generation when end-of-sequence token appears | [run_spatten_llama.py:54-55]() |

The function maintains the `past_key_values` tuple throughout generation, which contains the cached key and value tensors for all previous tokens. This cache is pruned by `spatten_inference()` between conversation turns.

**Sources:** [run_spatten_llama.py:18-57]()

---

## Configuration and API

### enable_spatten_llm API

The primary API for enabling SpAtten optimizations is the `enable_spatten_llm()` function, which configures the KV cache pruning strategy.

**Function Signature:**
```python
enable_spatten_llm(
    model,
    start_size: int,
    important_size: int, 
    recent_size: int
) -> KVCache
```

**Parameters:**

| Parameter | Type | Description | Default Value |
|-----------|------|-------------|---------------|
| `model` | `LlamaForCausalLM` | The Hugging Face model to augment with SpAtten | Required |
| `start_size` | `int` | Number of initial tokens to always keep (e.g., system prompt) | `0` |
| `important_size` | `int` | Number of high-attention-score tokens to preserve | `150` |
| `recent_size` | `int` | Number of most recent tokens to keep (local context) | `150` |

**Usage Example** [run_spatten_llama.py:110-115]():
```python
kv_cache = enable_spatten_llm(
    model, 
    start_size=args.start_size, 
    important_size=args.important_size,
    recent_size=args.recent_size
)
```

**Return Value:**
The function returns a `KVCache` object with an `apply_token_pruning()` method that performs the actual pruning during inference.

**Sources:** [run_spatten_llama.py:110-117](), [README.md:41-49]()

---

## Pruning Strategy Implementation

The token pruning strategy balances three competing objectives: maintaining important context (high attention scores), preserving recent information (recency bias), and keeping fixed context (start tokens).

**Diagram: Token Selection Strategy**

```mermaid
graph LR
    subgraph "Token Categories"
        START["Start Tokens<br/>0 to start_size<br/>Always Kept"]
        IMPORTANT["Important Tokens<br/>Top important_size by attn_score<br/>High Relevance"]
        RECENT["Recent Tokens<br/>Last recent_size tokens<br/>Local Context"]
        PRUNED["Pruned Tokens<br/>Low attention scores<br/>Removed from KV Cache"]
    end
    
    subgraph "Selection Process"
        SCORES["attn_scores from<br/>all LlamaAttention layers"]
        RANK["Rank Tokens<br/>by Importance"]
        SELECT["Union of<br/>START + IMPORTANT + RECENT"]
    end
    
    SCORES --> RANK
    RANK --> START
    RANK --> IMPORTANT
    RANK --> RECENT
    START --> SELECT
    IMPORTANT --> SELECT
    RECENT --> SELECT
    
    RANK --> PRUNED
```

**Pruning Algorithm Flow:**

1. **Attention Score Aggregation** [run_spatten_llama.py:74-77]():
   - Collects `attn_scores` from all `LlamaAttention` modules in the model
   - Each layer contributes its own importance assessment
   - Scores are aggregated across layers to determine overall token importance

2. **Category-Based Selection:**
   - **Start tokens**: First `start_size` tokens are unconditionally kept (typically for system prompts)
   - **Important tokens**: Top `important_size` tokens ranked by aggregated attention scores
   - **Recent tokens**: Last `recent_size` tokens to maintain local context

3. **Cache Update** [run_spatten_llama.py:79]():
   ```python
   past_key_values = kv_cache.apply_token_pruning(
       past_key_values, 
       space_needed, 
       attn_score_all
   )
   ```
   The `apply_token_pruning()` method modifies the `past_key_values` tuple in-place, removing unselected tokens.

4. **Statistics Tracking** [run_spatten_llama.py:78-83]():
   ```python
   n_token_prev = past_key_values[0][0].size(2)
   # ... pruning ...
   n_token_remained = past_key_values[0][0].size(2)
   n_token_pruned = n_token_prev - n_token_remained
   ```

**Sources:** [run_spatten_llama.py:71-83](), [README.md:11-21]()

---

## Integration with Transformers

SpAtten integrates seamlessly with Hugging Face's transformers library by hooking into the attention mechanism at runtime.

**Diagram: Transformers Integration Points**

```mermaid
graph TB
    subgraph "Hugging Face Model"
        LLAMAMODEL["LlamaForCausalLM"]
        
        subgraph "Attention Layers"
            LAYER0["LlamaAttention Layer 0"]
            LAYER1["LlamaAttention Layer 1"]
            LAYERN["LlamaAttention Layer N"]
        end
        
        KV["past_key_values<br/>Tuple of (key, value) tensors<br/>Shape: (batch, heads, seq_len, head_dim)"]
    end
    
    subgraph "SpAtten Augmentation"
        HOOK["Attention Score Collection<br/>Added to LlamaAttention.forward()"]
        KVCACHE["KVCache Object<br/>apply_token_pruning()"]
    end
    
    LLAMAMODEL --> LAYER0
    LLAMAMODEL --> LAYER1
    LLAMAMODEL --> LAYERN
    
    LAYER0 --> HOOK
    LAYER1 --> HOOK
    LAYERN --> HOOK
    
    LAYER0 --> KV
    LAYER1 --> KV
    LAYERN --> KV
    
    HOOK --> KVCACHE
    KV --> KVCACHE
    KVCACHE --> KV
```

**Integration Mechanism:**

1. **Attention Score Injection:**
   - SpAtten modifies `LlamaAttention` modules to store attention scores in `m.attn_scores`
   - These scores are collected after each forward pass [run_spatten_llama.py:74-77]()

2. **KV Cache Format:**
   - `past_key_values` is a tuple with one entry per layer
   - Each entry is `(key_tensor, value_tensor)`
   - Tensor shape: `(batch_size, num_heads, sequence_length, head_dim)`
   - Pruning modifies the `sequence_length` dimension [run_spatten_llama.py:78-80]()

3. **Non-Intrusive Design:**
   - No modifications to core transformer code required
   - Works with standard Hugging Face checkpoints
   - Pruning is optional and can be disabled by passing `kv_cache=None` [run_spatten_llama.py:116-117]()

**Sources:** [run_spatten_llama.py:16](), [run_spatten_llama.py:74-83]()

---

## Dataset and Evaluation

### MT-Bench Integration

SpAtten uses MT-Bench, a multi-turn conversation benchmark, for evaluation and demonstration.

**Dataset Loading Process:**

```mermaid
graph LR
    CHECK{"mt_bench.jsonl<br/>exists?"}
    DOWNLOAD["download_url()<br/>Fetch from FastChat repo"]
    RENAME["Rename question.jsonl<br/>to mt_bench.jsonl"]
    LOAD["load_jsonl()<br/>Parse JSONL"]
    EXTRACT["Extract turns<br/>from each sample"]
    PROMPTS["List of prompts<br/>for inference"]
    
    CHECK -->|No| DOWNLOAD
    CHECK -->|Yes| LOAD
    DOWNLOAD --> RENAME
    RENAME --> LOAD
    LOAD --> EXTRACT
    EXTRACT --> PROMPTS
```

**Implementation Details:**

1. **Automatic Download** [run_spatten_llama.py:97-102]():
   - If `data/mt_bench.jsonl` doesn't exist, downloads from FastChat repository
   - URL: `https://raw.githubusercontent.com/lm-sys/FastChat/main/fastchat/llm_judge/data/mt_bench/question.jsonl`

2. **Data Structure** [run_spatten_llama.py:104-107]():
   ```python
   list_data = load_jsonl(test_filepath)
   prompts = []
   for sample in list_data:
       prompts += sample["turns"]
   ```
   Each sample contains multiple turns, which are flattened into a single prompt list.

3. **Prompt Formatting** [run_spatten_llama.py:65]():
   ```python
   prompt = "USER: " + prompt + "\n\nASSISTANT: "
   ```
   Follows instruction-following format for chat models.

**Sources:** [run_spatten_llama.py:94-107](), [README.md:51-55]()

---

## Command-Line Interface

The software provides a flexible CLI for configuring SpAtten parameters and model selection.

**Argument Reference:**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model_name_or_path` | `str` | `"lmsys/vicuna-13b-v1.3"` | Hugging Face model identifier or local path |
| `--data_root` | `str` | `"data/"` | Directory containing MT-Bench dataset |
| `--enable_spatten` | `flag` | `False` | Enable SpAtten optimizations (currently unused in code) |
| `--start_size` | `int` | `0` | Number of initial tokens to preserve |
| `--important_size` | `int` | `150` | Number of important tokens to keep |
| `--recent_size` | `int` | `150` | Number of recent tokens to keep |
| `--pdb` | `flag` | `False` | Launch Python debugger on startup |

**Usage Examples:**

```bash
# Default configuration (Vicuna-13B, 150 important + 150 recent)
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py

# Custom pruning strategy: 50 start + 100 important + 50 recent
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py \
    --start_size 50 \
    --important_size 100 \
    --recent_size 50

# Different model
CUDA_VISIBLE_DEVICES=0 python run_spatten_llama.py \
    --model_name_or_path meta-llama/Llama-2-7b-chat-hf
```

**Sources:** [run_spatten_llama.py:127-144](), [README.md:51-55]()

---

## Package Structure

The `spatten_llm` package provides modular utilities for model loading, data handling, and KV cache management.

**Module Organization:**

```mermaid
graph TB
    subgraph "spatten_llm Package"
        INIT["__init__.py<br/>Package Initialization"]
        
        subgraph "Core Modules"
            ENABLE["enable_spatten_llm.py<br/>enable_spatten_llm() function<br/>KVCache class"]
            UTILS["utils.py<br/>load() - Model loading<br/>download_url() - Data fetching<br/>load_jsonl() - JSON parsing"]
        end
    end
    
    subgraph "External Dependencies"
        TORCH["torch<br/>PyTorch Deep Learning"]
        TRANSFORMERS["transformers<br/>Hugging Face Models"]
        TQDM["tqdm<br/>Progress Bars"]
    end
    
    INIT --> ENABLE
    INIT --> UTILS
    
    ENABLE --> TORCH
    ENABLE --> TRANSFORMERS
    UTILS --> TORCH
    UTILS --> TRANSFORMERS
    UTILS --> TQDM
```

**Key Exports:**

| Module | Exports | Purpose |
|--------|---------|---------|
| `spatten_llm.enable_spatten_llm` | `enable_spatten_llm()`, `KVCache` | Main API for enabling pruning |
| `spatten_llm.utils` | `load()`, `download_url()`, `load_jsonl()` | Utility functions for model and data handling |

**Package Installation** [README.md:41-49]():
```bash
conda create -yn spatten python=3.8
conda activate spatten
pip install torch torchvision torchaudio
pip install transformers==4.33.0 accelerate datasets evaluate wandb scikit-learn scipy sentencepiece
python setup.py develop
```

**Sources:** [run_spatten_llama.py:14-16](), [README.md:41-49]()

---

## Relationship to Hardware Implementation

The software implementation serves as both a practical tool and a specification for the hardware accelerator.

**Software-Hardware Correspondence:**

```mermaid
graph LR
    subgraph "Software (spatten_llm)"
        SW_PRUNE["KVCache.apply_token_pruning()<br/>Python Implementation"]
        SW_SCORES["Attention Score Collection<br/>from LlamaAttention"]
        SW_CONFIG["Configuration<br/>start_size, important_size, recent_size"]
    end
    
    subgraph "Hardware (SpAttenController)"
        HW_TOPK["TopK Engine<br/>QuickSelect + PrefixSum"]
        HW_DOTPROD["DotProduct Unit<br/>Q*K Computation"]
        HW_REQUANT["RequantDecision<br/>Progressive Quantization"]
    end
    
    SW_PRUNE -.Concept.-> HW_TOPK
    SW_SCORES -.Concept.-> HW_DOTPROD
    SW_CONFIG -.Concept.-> HW_TOPK
```

The software demonstrates the algorithmic benefits of token pruning, while the hardware (documented in [Hardware Architecture](#4)) implements these concepts with specialized pipeline stages for maximum throughput and energy efficiency.

**Key Differences:**

| Aspect | Software | Hardware |
|--------|----------|----------|
| **Pruning Trigger** | Between conversation turns | Every attention computation |
| **Score Computation** | Uses full-precision floating point | Progressive quantization (MSB-first) |
| **Memory** | Standard GPU DRAM | Specialized buffers + HBM2 |
| **Parallelism** | Limited by GPU utilization | Custom TopK engine with parallel sorting |

**Sources:** [README.md:91-102](), [run_spatten_llama.py:71-83]()

---

