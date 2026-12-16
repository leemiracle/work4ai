<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/InfLLM · page 7 Configuration and Setup · fetched 2026-11-22 -->

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/llama-3-inf-llm.yaml](config/llama-3-inf-llm.yaml)
- [config/minicpm-inf-llm.yaml](config/minicpm-inf-llm.yaml)
- [config/mistral-inf-llm.yaml](config/mistral-inf-llm.yaml)
- [config/qwen-inf-llm.yaml](config/qwen-inf-llm.yaml)

</details>



This document covers the configuration system for InfLLM, including model-specific settings, parameter definitions, and setup procedures for different pre-trained models. The configuration system enables InfLLM to work with various model architectures while maintaining optimal performance for infinite-length context processing.

For model integration details and patching mechanisms, see [Model Integration](#4). For benchmarking configurations, see [Dataset Configurations](#7.2).

## Configuration Architecture

InfLLM uses YAML configuration files to specify model parameters, attention mechanisms, and system settings. Each supported model has a dedicated configuration file that defines the optimal parameters for that specific architecture.

### Configuration File Structure

```mermaid
graph TB
    subgraph "Configuration File Structure"
        CONFIG["YAML Config File"]
        MODEL["model: {...}"]
        GLOBAL["Global Settings"]
    end
    
    subgraph "Model Section Parameters"
        TYPE["type: inf-llm"]
        PATH["path: HuggingFace Model"]
        MEMORY["Memory Parameters"]
        ATTN["Attention Parameters"]
        ROPE["RoPE Parameters"]
    end
    
    subgraph "Global Parameters"
        MAXLEN["max_len: 2147483647"]
        CHUNK["chunk_size: varies"]
        CONV["conv_type: model-specific"]
    end
    
    subgraph "Code Integration Points"
        CONTEXTMGR["ContextManager.__init__()"]
        PATCHER["patch_hf.py"]
        CHATSCRIPT["chat.py --config"]
    end
    
    CONFIG --> MODEL
    CONFIG --> GLOBAL
    
    MODEL --> TYPE
    MODEL --> PATH
    MODEL --> MEMORY
    MODEL --> ATTN
    MODEL --> ROPE
    
    GLOBAL --> MAXLEN
    GLOBAL --> CHUNK
    GLOBAL --> CONV
    
    TYPE --> CONTEXTMGR
    PATH --> PATCHER
    CONV --> CHATSCRIPT
```

Sources: [config/minicpm-inf-llm.yaml:1-18](), [config/qwen-inf-llm.yaml:1-17](), [config/mistral-inf-llm.yaml:1-17](), [config/llama-3-inf-llm.yaml:1-17]()

## Model Configuration Parameters

### Core Model Settings

| Parameter | Purpose | Values |
|-----------|---------|---------|
| `type` | Attention mechanism type | `inf-llm`, `infinite-lm`, `stream-llm`, `origin` |
| `path` | HuggingFace model identifier | Model repository path |
| `block_size` | Memory unit size for context blocks | 128 (standard) |
| `fattn` | Enable flash attention optimization | `true`/`false` |

### Memory Management Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `n_init` | 128 | Initial context tokens to always keep |
| `n_local` | 2048-4096 | Local sliding window size |
| `max_cached_block` | 32 | Maximum blocks in GPU cache |
| `exc_block_size` | 512 | Exclusive block size for memory units |

### Attention Retrieval Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `topk` | 16 | Top-K memory units to retrieve |
| `repr_topk` | 4 | Representative top-K for efficient search |

### RoPE (Rotary Position Embedding) Parameters

| Parameter | Model-Specific Values | Purpose |
|-----------|---------------------|---------|
| `base` | 10000 (MiniCPM), 500000 (LLaMA-3), 1000000 (Qwen/Mistral) | RoPE frequency base |
| `distance_scale` | 1.0 | Distance scaling factor |

Sources: [config/minicpm-inf-llm.yaml:1-13](), [config/qwen-inf-llm.yaml:1-13](), [config/mistral-inf-llm.yaml:1-13](), [config/llama-3-inf-llm.yaml:1-13]()

## Global System Settings

### Length and Processing Settings

```mermaid
graph LR
    subgraph "Global Configuration Parameters"
        MAXLEN["max_len: 2147483647<br/>(Effectively Infinite)"]
        CHUNK["chunk_size<br/>Model-Specific"]
        CONV["conv_type<br/>Conversation Format"]
    end
    
    subgraph "Model-Specific Values"
        MINICPM["MiniCPM: 8192"]
        QWEN["Qwen: 2048"] 
        MISTRAL["Mistral: 8192"]
        LLAMA3["LLaMA-3: 8192"]
    end
    
    subgraph "Conversation Types"
        MINICPMCONV["minicpm"]
        QWENCONV["qwen"]
        MISTRALCONV["mistral-inst"]
        LLAMA3CONV["llama-3-inst"]
    end
    
    CHUNK --> MINICPM
    CHUNK --> QWEN
    CHUNK --> MISTRAL
    CHUNK --> LLAMA3
    
    CONV --> MINICPMCONV
    CONV --> QWENCONV
    CONV --> MISTRALCONV
    CONV --> LLAMA3CONV
```

Sources: [config/minicpm-inf-llm.yaml:15-17](), [config/qwen-inf-llm.yaml:15-17](), [config/mistral-inf-llm.yaml:15-17](), [config/llama-3-inf-llm.yaml:15-17]()

## Configuration Loading and Validation

### Parameter Flow in Code

```mermaid
graph TD
    subgraph "Configuration Loading Process"
        YAMLFILE["YAML Config File"]
        LOADER["yaml.load()"]
        VALIDATOR["Parameter Validation"]
        MODELCONFIG["Model Config Object"]
    end
    
    subgraph "System Component Integration"
        CONTEXTMGR["ContextManager<br/>Memory Parameters"]
        PATCHER["HF Model Patcher<br/>Model Path & Type"]
        ATTENTION["Attention Forward<br/>Attention Parameters"]
        ROPE["RoPE Implementation<br/>base, distance_scale"]
    end
    
    subgraph "Runtime Usage"
        CHATINTERFACE["chat.py --config"]
        BENCHMARK["Benchmark Scripts"]
        INFERENCE["Model Inference"]
    end
    
    YAMLFILE --> LOADER
    LOADER --> VALIDATOR
    VALIDATOR --> MODELCONFIG
    
    MODELCONFIG --> CONTEXTMGR
    MODELCONFIG --> PATCHER
    MODELCONFIG --> ATTENTION
    MODELCONFIG --> ROPE
    
    CONTEXTMGR --> CHATINTERFACE
    PATCHER --> BENCHMARK
    ATTENTION --> INFERENCE
```

Sources: Configuration files referenced throughout the codebase for model initialization and parameter passing

## Model-Specific Configuration Examples

### High-Performance Models (Qwen, Mistral, LLaMA-3)

```yaml
model:
  type: inf-llm
  n_local: 4096        # Larger local context
  base: 1000000        # Higher RoPE base frequency
chunk_size: 8192       # Larger processing chunks
```

### Resource-Constrained Models (MiniCPM)

```yaml
model:
  type: inf-llm  
  n_local: 2048        # Smaller local context
  base: 10000          # Lower RoPE base frequency
chunk_size: 8192       # Standard chunk size
```

Sources: [config/minicpm-inf-llm.yaml:6-16](), [config/qwen-inf-llm.yaml:6-16]()

## Configuration Validation Rules

### Required Parameters

All model configurations must specify:
- `type`: Attention mechanism type
- `path`: Valid HuggingFace model path  
- `block_size`: Memory block size
- `n_init`, `n_local`: Context window parameters
- `topk`, `repr_topk`: Retrieval parameters

### Parameter Constraints

- `block_size` must be power of 2 (typically 128)
- `n_local` should be multiple of `block_size`
- `topk` ≤ `max_cached_block` for efficient retrieval
- `max_len` set to `2147483647` (maximum 32-bit integer) for infinite context

### Conversation Type Mapping

| Model Family | `conv_type` Value | Description |
|--------------|------------------|-------------|
| MiniCPM | `minicpm` | MiniCPM conversation format |
| Qwen | `qwen` | Qwen chat template |
| Mistral | `mistral-inst` | Mistral instruction format |
| LLaMA-3 | `llama-3-inst` | LLaMA-3 instruction format |

Sources: [config/minicpm-inf-llm.yaml:17](), [config/qwen-inf-llm.yaml:17](), [config/mistral-inf-llm.yaml:17](), [config/llama-3-inf-llm.yaml:17]()

---

