<!-- source: DeepWiki mcp.deepwiki.com · repo GeeeekExplorer/nano-vllm · page 4 Configuration and State Management · fetched 2026-11-19 -->

# Configuration and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nanovllm/config.py](nanovllm/config.py)
- [nanovllm/engine/sequence.py](nanovllm/engine/sequence.py)
- [nanovllm/sampling_params.py](nanovllm/sampling_params.py)
- [nanovllm/utils/context.py](nanovllm/utils/context.py)

</details>



This document provides an overview of how nano-vllm manages configuration and runtime state across its components. The system uses a combination of static configuration (model parameters, resource limits), dynamic sequence state (token generation progress), sampling parameters (generation behavior), and execution context (shared runtime information).

For detailed information about specific components:
- **Configuration System**: Detail the `Config` dataclass, its parameters, validation logic, and integration with Hugging Face configs. See [Configuration System](#4.1).
- **Sequence Management**: Explain the `Sequence` class, `SequenceStatus` lifecycle, block tables, and how sequences track their state. See [Sequence Management](#4.2).
- **Sampling Parameters and Token Selection**: Document `SamplingParams` configuration and the Sampler implementation. See [Sampling Parameters and Token Selection](#4.3).
- **Context Management**: Explain the global `Context` utility for propagating runtime parameters across components. See [Context Management](#4.4).

## Configuration and State Components

Nano-vllm's configuration and state management system consists of four primary components:

| Component | Purpose | Lifecycle | Primary Location |
|-----------|---------|-----------|------------------|
| `Config` | Static system configuration (model path, batch limits, memory settings, tensor parallelism) | Created at initialization, immutable throughout execution | [nanovllm/config.py:7-18]() |
| `Sequence` | Per-request state tracking (token IDs, generation progress, KV cache mappings) | Created when request starts, exists until completion | [nanovllm/engine/sequence.py:14-31]() |
| `SamplingParams` | Per-request generation parameters (temperature, max_tokens, stop conditions) | Created with request, attached to `Sequence` | [nanovllm/sampling_params.py:5-8]() |
| `Context` | Global runtime execution state (prefill/decode mode, attention metadata, slot mappings) | Set before each model execution step, reset after completion | [nanovllm/utils/context.py:6-14]() |

Sources: [nanovllm/config.py:1-26](), [nanovllm/engine/sequence.py:1-83](), [nanovllm/sampling_params.py:1-12](), [nanovllm/utils/context.py:1-28]()

## System Configuration Architecture

```mermaid
graph TB
    subgraph "Initialization Time"
        UserConfig["User Configuration<br/>model path, tp_size,<br/>memory limits"]
        ConfigClass["Config dataclass<br/>nanovllm/config.py"]
        HFConfig["AutoConfig.from_pretrained<br/>model architecture params"]
        
        UserConfig --> ConfigClass
        ConfigClass --> HFConfig
        ConfigClass --> Validation["__post_init__ validation<br/>- Directory exists<br/>- Block size divisible by 256<br/>- TP size in 1-8<br/>- Max model len check"]
    end
    
    subgraph "Config Distribution"
        Validation --> LLMEngine["LLMEngine<br/>receives config"]
        Validation --> Scheduler["Scheduler<br/>extracts batch limits"]
        Validation --> BlockManager["BlockManager<br/>extracts cache params"]
        Validation --> ModelRunner["ModelRunner<br/>extracts TP, model path"]
    end
    
    subgraph "Key Config Parameters"
        BatchLimits["max_num_seqs: 512<br/>max_num_batched_tokens: 16384"]
        MemoryParams["gpu_memory_utilization: 0.9<br/>kvcache_block_size: 256<br/>num_kvcache_blocks: -1 (auto)"]
        TPParams["tensor_parallel_size: 1-8"]
        ModelParams["max_model_len: 4096<br/>eos token ID<br/>enforce_eager: false"]
    end
    
    Scheduler --> BatchLimits
    BlockManager --> MemoryParams
    ModelRunner --> TPParams
    LLMEngine --> ModelParams
```

**Diagram: Configuration Initialization and Distribution Flow**

The `Config` dataclass serves as the central configuration authority. At initialization, it accepts user-specified parameters, loads the Hugging Face model configuration via `AutoConfig.from_pretrained`, and performs validation in `__post_init__` [nanovllm/config.py:20-26](). The validated configuration is then distributed to all engine components.

Sources: [nanovllm/config.py:1-26]()

## Runtime State Management

```mermaid
graph LR
    subgraph "Request Creation"
        Prompt["User Prompt"]
        TokenIDs["Tokenized IDs"]
        SP["SamplingParams<br/>temperature<br/>max_tokens<br/>ignore_eos"]
        
        Prompt --> TokenIDs
        TokenIDs --> SeqCreation
        SP --> SeqCreation
        SeqCreation["Sequence(token_ids,<br/>sampling_params)"]
    end
    
    subgraph "Sequence State"
        SeqCreation --> SeqObj["Sequence Object<br/>- token_ids: list[int]<br/>- status: SequenceStatus<br/>- block_table: list[int]<br/>- num_cached_tokens: int"]
        
        StatusEnum["SequenceStatus Enum<br/>WAITING<br/>RUNNING<br/>FINISHED"]
        SeqObj --> StatusEnum
    end
    
    subgraph "Execution Context"
        SeqObj --> CtxBuild["Context Building<br/>ModelRunner.prepare_*"]
        CtxBuild --> SetCtx["set_context()<br/>is_prefill, cu_seqlens,<br/>slot_mapping, block_tables"]
        SetCtx --> CtxObj["Global _CONTEXT<br/>accessible via get_context()"]
        
        CtxObj --> ModelExec["Model Execution<br/>Attention layers read context"]
        ModelExec --> ResetCtx["reset_context()"]
    end
    
    subgraph "State Updates"
        ResetCtx --> PostProcess["Scheduler.postprocess<br/>seq.append_token(token_id)"]
        PostProcess --> StatusUpdate["Update status if finished"]
    end
    
    StatusUpdate -.->|"Next iteration"| CtxBuild
```

**Diagram: Runtime State Lifecycle**

Runtime state flows through three layers. **Sequence State** tracks per-request progress including token IDs and KV cache block mappings [nanovllm/engine/sequence.py:14-31](). **Execution Context** provides shared metadata for model execution—before each forward pass, the system builds context parameters and calls `set_context()` to populate the global `_CONTEXT` variable [nanovllm/utils/context.py:21-23](). Model layers access this context via `get_context()`. **State Updates** occur after execution when new tokens are appended to sequences [nanovllm/engine/sequence.py:66-69]().

Sources: [nanovllm/engine/sequence.py:1-83](), [nanovllm/utils/context.py:1-28]()

## Configuration Parameter Reference

The `Config` dataclass [nanovllm/config.py:7-18]() contains the following parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `model` | `str` | Required | Path to model directory |
| `max_num_batched_tokens` | `int` | 16384 | Maximum total tokens in a batch |
| `max_num_seqs` | `int` | 512 | Maximum number of sequences in a batch |
| `max_model_len` | `int` | 4096 | Maximum sequence length |
| `gpu_memory_utilization` | `float` | 0.9 | Fraction of GPU memory for KV cache |
| `tensor_parallel_size` | `int` | 1 | Number of GPUs for tensor parallelism (1-8) |
| `enforce_eager` | `bool` | False | Disable CUDA graph optimization |
| `kvcache_block_size` | `int` | 256 | Tokens per KV cache block (must be multiple of 256) |

**Validation Rules** (enforced in `__post_init__`):
- Model directory must exist [nanovllm/config.py:21]().
- `kvcache_block_size` must be divisible by 256 [nanovllm/config.py:22]().
- `tensor_parallel_size` must be between 1 and 8 [nanovllm/config.py:23]().
- `max_model_len` is capped by model's `max_position_embeddings` [nanovllm/config.py:25]().

Sources: [nanovllm/config.py:1-26]()

## Context Management System

The `Context` dataclass provides a mechanism for propagating execution metadata across model layers without passing parameters through every function call.

```mermaid
graph TB
    subgraph "Context Fields - nanovllm/utils/context.py"
        CtxDC["Context dataclass"]
        
        PhaseFlag["is_prefill: bool<br/>Distinguishes prefill vs decode"]
        AttentionMeta["Attention Metadata<br/>cu_seqlens_q: Tensor<br/>cu_seqlens_k: Tensor"]
        CacheMeta["KV Cache Metadata<br/>slot_mapping: Tensor<br/>block_tables: Tensor"]
        
        CtxDC --> PhaseFlag
        CtxDC --> AttentionMeta
        CtxDC --> CacheMeta
    end
    
    subgraph "Global State"
        GlobalVar["_CONTEXT: Context<br/>Module-level variable"]
    end
    
    subgraph "Access Functions"
        GetFn["get_context() -> Context"]
        SetFn["set_context(...)"]
        ResetFn["reset_context()"]
    end
    
    CtxDC --> GlobalVar
    GlobalVar --> GetFn
    GlobalVar --> SetFn
    GlobalVar --> ResetFn
```

**Diagram: Context Management Implementation**

The context system uses a module-level `_CONTEXT` variable [nanovllm/utils/context.py:16]() that holds a `Context` instance. Three functions provide access: `get_context()` returns the current context [nanovllm/utils/context.py:18](), `set_context()` updates it with new values [nanovllm/utils/context.py:21](), and `reset_context()` clears it [nanovllm/utils/context.py:25]().

Sources: [nanovllm/utils/context.py:1-28]()

---

