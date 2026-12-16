<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page Speculative Decoding Overview · fetched 2026-11-22 -->

# Speculative Decoding Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [specRL/histoSpec/README.md](specRL/histoSpec/README.md)
- [specRL/histoSpec/cache_manager.py](specRL/histoSpec/cache_manager.py)
- [specRL/histoSpec/config/specRL_trainer.yaml](specRL/histoSpec/config/specRL_trainer.yaml)
- [specRL/histoSpec/fsdp_workers.py](specRL/histoSpec/fsdp_workers.py)
- [specRL/histoSpec/main_ppo.py](specRL/histoSpec/main_ppo.py)
- [specRL/histoSpec/vllm_plugin/__init__.py](specRL/histoSpec/vllm_plugin/__init__.py)
- [specRL/histoSpec/vllm_plugin/patch.py](specRL/histoSpec/vllm_plugin/patch.py)
- [specRL/histoSpec/vllm_plugin/patch_utils.py](specRL/histoSpec/vllm_plugin/patch_utils.py)
- [specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py](specRL/histoSpec/vllm_plugin/v0_10_0/__init__.py)

</details>



## Purpose and Scope

This page explains the HistoSpec speculative decoding system used in `verl-recipe` to accelerate RL rollout generation. It covers the model-free drafting approach, suffix tree caching, and distributed draft server architecture. HistoSpec leverages token segments from historical responses as draft sequences, achieving up to **2.1× speedup** without requiring GPU inference for drafting [specRL/histoSpec/README.md:1-12]().

## Speculative Decoding Fundamentals

Speculative decoding accelerates token generation by predicting multiple tokens at once using a "draft" sequence, then verifying these predictions with the target model in parallel. Traditional approaches use smaller draft models (e.g., distilled LLMs or EAGLE models) that require GPU inference.

HistoSpec introduces a **model-free** approach that eliminates GPU inference for drafting by leveraging an observation: in RL training, datasets are recycled across multiple epochs, and responses to the same prompts exhibit high similarity, especially in structured tasks like mathematics and code generation [specRL/histoSpec/README.md:9-11](). Instead of generating drafts with a model, HistoSpec retrieves token segments from historical responses cached in previous epochs.

### Key Advantages

| Advantage | Description | Traditional Approach |
|-----------|-------------|---------------------|
| **Low Drafting Cost** | No GPU inference required for drafting [specRL/histoSpec/README.md:16]() | Requires small model inference |
| **Training Stability** | No draft model training during RL [specRL/histoSpec/README.md:17]() | Draft model may need updates |
| **High Flexibility** | Compatible with sync/multi-turn/async RL [specRL/histoSpec/README.md:18]() | May require architecture changes |
| **Large Batch Efficiency** | Effective even with large rollout batches [specRL/histoSpec/README.md:16]() | Draft overhead increases with batch size |

Sources: [specRL/histoSpec/README.md:1-19]()

## HistoSpec Architecture

### System Components

HistoSpec consists of three primary components that work together to enable model-free speculative decoding:

```mermaid
graph TB
    subgraph "HistoSpec System Architecture"
        HistoricalResponses["Historical Responses<br/>(from previous epochs)"]
        DraftServer["RolloutCacheServer<br/>(gRPC-based)"]
        SuffixTree["SuffixCache<br/>(C++ Suffix Tree)"]
        Workers["SpecRLAsyncActorRolloutRefWorker<br/>(Ray actors)"]
        TargetModel["Target Model<br/>(verification)"]
    end
    
    subgraph "Draft Generation Phase"
        Prompt["Current Prompt"]
        ContextMatch["Context Matching<br/>(prefix search)"]
        DraftSequence["Draft Token Sequence<br/>(from historical suffix)"]
    end
    
    subgraph "Verification Phase"
        ParallelVerify["Parallel Verification<br/>(target model forward)"]
        Accept["Accept/Reject Tokens"]
        Output["Final Output"]
    end
    
    HistoricalResponses -->|"indexed by"| SuffixTree
    SuffixTree -->|"stored in"| DraftServer
    
    Prompt -->|"request"| Workers
    Workers -->|"query"| DraftServer
    DraftServer -->|"prefix search"| ContextMatch
    SuffixTree -->|"retrieve"| ContextMatch
    ContextMatch -->|"return"| DraftSequence
    
    DraftSequence -->|"draft tokens"| Workers
    Workers -->|"verify with"| TargetModel
    TargetModel -->|"forward pass"| ParallelVerify
    ParallelVerify -->|"validate"| Accept
    Accept -->|"accepted tokens"| Output
    Output -->|"store for next epoch"| HistoricalResponses
```

**Diagram: HistoSpec System Architecture**

The system operates in a closed loop where historical responses from epoch N are cached and used to accelerate generation in epoch N+1. The suffix tree enables fast retrieval of relevant historical segments [specRL/histoSpec/README.md:9-12]().

Sources: [specRL/histoSpec/README.md:10-20](), [specRL/histoSpec/cache_manager.py:30-56]()

### Suffix Tree Structure

The suffix tree indexes historical responses to enable efficient prefix matching. When a prompt is encountered, the system searches for the longest matching prefix in the tree and retrieves the corresponding suffix as a draft sequence.

```mermaid
graph TD
    subgraph "Suffix Tree Indexing"
        Root["Root Node"]
        
        subgraph "Example: 'The answer is 42'"
            N1["T"]
            N2["h"]
            N3["e"]
            N4["[space]"]
            N5["a"]
            N6["n"]
            N7["s"]
            N8["w"]
            N9["e"]
            N10["r"]
            Leaf1["Leaf: [token_ids, response_id]"]
        end
        
        subgraph "Another Branch"
            B1["T"]
            B2["h"]
            B3["e"]
            B4["[space]"]
            B5["s"]
            B6["o"]
            B7["l"]
            Leaf2["Leaf: [different_tokens]"]
        end
    end
    
    subgraph "Lookup Process"
        Query["Query: 'The answer...'"]
        PrefixMatch["Find Longest<br/>Matching Prefix"]
        RetrieveSuffix["Retrieve Suffix<br/>from Leaf"]
        DraftTokens["Draft: 'is 42'"]
    end
    
    Root --> N1
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 --> N8
    N8 --> N9
    N9 --> N10
    N10 --> Leaf1
    
    Root --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    B5 --> B6
    B6 --> B7
    B7 --> Leaf2
    
    Query --> PrefixMatch
    PrefixMatch -->|"matches"| N10
    N10 --> RetrieveSuffix
    RetrieveSuffix --> DraftTokens
```

**Diagram: Suffix Tree Structure and Lookup**

The suffix tree enables fast lookup, making draft retrieval extremely efficient compared to model inference [specRL/histoSpec/README.md:20]().

Sources: [specRL/histoSpec/README.md:20]()

### Distributed Draft Server

The draft server is implemented as a separate process managed by `CacheWorker` that communicates with vLLM workers using gRPC [specRL/histoSpec/cache_manager.py:30-38](). It manages the `SuffixCache` index and serves draft sequences on demand.

```mermaid
graph LR
    subgraph "Training Process Space"
        Trainer["SpecRLRayPPOTrainer"]
        TaskRunner["SpecRLTaskRunner"]
        CacheMgr["CacheManager"]
    end
    
    subgraph "Ray Actor Nodes"
        WorkerGroup["RayWorkerGroup"]
        SpecWorker["SpecRLAsyncActorRolloutRefWorker"]
        vLLMEngine["vLLM Engine<br/>(patched by specRL_plugin)"]
    end
    
    subgraph "Draft Server Process (gRPC)"
        CacheWorker["CacheWorker (Ray Actor)"]
        RolloutCacheServer["RolloutCacheServer (C++)"]
        SuffixCache["SuffixCache"]
    end
    
    subgraph "Persistent Storage"
        HistoryFiles["Historical Response Files"]
    end
    
    Trainer --> TaskRunner
    TaskRunner --> CacheMgr
    CacheMgr -->|"starts"| CacheWorker
    CacheWorker -->|"spawns"| RolloutCacheServer
    
    SpecWorker -->|"calls"| vLLMEngine
    vLLMEngine -->|"gRPC GetDraft"| RolloutCacheServer
    RolloutCacheServer -->|"lookup"| SuffixCache
    
    HistoryFiles -->|"load"| SuffixCache
```

**Diagram: Distributed Draft Server Architecture**

The `CacheManager` orchestrates `CacheWorker` instances (one per GPU node) [specRL/histoSpec/cache_manager.py:185-186](). Each worker spawns a `RolloutCacheServer` in a separate process with specific CPU affinity to avoid interfering with GPU compute [specRL/histoSpec/cache_manager.py:53-62]().

Sources: [specRL/histoSpec/cache_manager.py:30-62](), [specRL/histoSpec/cache_manager.py:118-186](), [specRL/histoSpec/main_ppo.py:107-163]()

## How HistoSpec Works

### vLLM Patching and Plugin

HistoSpec requires runtime patching of vLLM to support the historical draft retrieval mechanism. This is handled by the `specRL_plugin` [specRL/histoSpec/vllm_plugin/patch.py:25-30]().

- **Patching Mechanism**: The `specRLPatch` class provides a utility for replacing or adding methods to existing vLLM classes or modules [specRL/histoSpec/vllm_plugin/patch_utils.py:25-33]().
- **Activation**: The plugin is activated within the `SpecRLActorRolloutRefWorker` during initialization if the worker is assigned a rollout role [specRL/histoSpec/fsdp_workers.py:28-35]().
- **Version Check**: The plugin currently targets `vllm==0.10.0` and requires the V1 engine (`VLLM_USE_V1=1`) [specRL/histoSpec/vllm_plugin/patch.py:40-55]().

Sources: [specRL/histoSpec/vllm_plugin/patch.py:25-58](), [specRL/histoSpec/vllm_plugin/patch_utils.py:25-141](), [specRL/histoSpec/fsdp_workers.py:25-36]()

### Request Flow

1. **Initialization**: `SpecRLTaskRunner` initializes the `SpecRLRayPPOTrainer` [specRL/histoSpec/main_ppo.py:107-163]().
2. **Cache Setup**: `CacheManager` starts `RolloutCacheServer` instances on each node [specRL/histoSpec/cache_manager.py:185-186]().
3. **Generation**: When a rollout worker (e.g., `SpecRLAsyncActorRolloutRefWorker`) calls `generate`, the patched vLLM engine intercepts the call [specRL/histoSpec/fsdp_workers.py:63-71]().
4. **Draft Retrieval**: The engine sends a gRPC request to the local `RolloutCacheServer` [specRL/histoSpec/cache_manager.py:50]().
5. **Verification**: The target model verifies the historical draft in a single forward pass.

Sources: [specRL/histoSpec/main_ppo.py:107-163](), [specRL/histoSpec/cache_manager.py:30-62](), [specRL/histoSpec/fsdp_workers.py:63-71]()

## Performance Characteristics

### Speedup Analysis

HistoSpec achieves speedup through two mechanisms:
1. **Amortized Generation**: Multiple tokens verified in a single forward pass instead of N separate passes.
2. **Zero Draft Cost**: No GPU inference required for drafting (only memory lookup via gRPC) [specRL/histoSpec/README.md:16]().

### Empirical Results

Our evaluations on Qwen2.5 and Qwen3 models demonstrate up to **2.1× speedup** in rollout and validation phases [specRL/histoSpec/README.md:24]().

**Experiment results**: Qwen3-14B-Base trained with DAPO, temperature = 1, max response length = 8K, FSDP backend, 32 H100 GPU, batch size = 256, rollout.n = 16 [specRL/histoSpec/README.md:26]().

Sources: [specRL/histoSpec/README.md:12-28]()

## Technical Components

### Code Integration Points

The HistoSpec implementation integrates with `verl-recipe` through several key components:

- **Main Entry Point**: `recipe.specRL.histoSpec.main_ppo` replaces the standard PPO entry point [specRL/histoSpec/main_ppo.py:36-42]().
- **Trainer**: `SpecRLRayPPOTrainer` manages the lifecycle of the training and cache infrastructure [specRL/histoSpec/main_ppo.py:25]().
- **Workers**: `SpecRLActorRolloutRefWorker` and `SpecRLAsyncActorRolloutRefWorker` apply the vLLM patches [specRL/histoSpec/fsdp_workers.py:25-38]().
- **Cache Infrastructure**: `CacheManager` and `CacheWorker` handle the distributed C++ draft servers [specRL/histoSpec/cache_manager.py:30-129]().

Sources: [specRL/histoSpec/main_ppo.py:25-42](), [specRL/histoSpec/fsdp_workers.py:25-38](), [specRL/histoSpec/cache_manager.py:30-129]()

### Dependencies

HistoSpec requires additional system dependencies for the C++ draft server:
- `libprotobuf-dev`, `protobuf-compiler`, `libprotoc-dev`
- `libgrpc-dev`, `libgrpc++-dev`, `protobuf-compiler-grpc`
- `libxxhash-dev`, `libboost-all-dev`, `cmake` [specRL/histoSpec/README.md:37-40]().

Sources: [specRL/histoSpec/README.md:37-40]()

---

