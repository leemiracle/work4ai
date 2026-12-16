<!-- source: DeepWiki mcp.deepwiki.com · repo FlashML-org/FreeToken · page 4 Inference Engine · fetched 2026-11-19 -->

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/freetoken/engine/config.py](python/freetoken/engine/config.py)
- [python/freetoken/engine/engine.py](python/freetoken/engine/engine.py)
- [python/freetoken/layers/quantization/__init__.py](python/freetoken/layers/quantization/__init__.py)
- [python/freetoken/layers/quantization/configs/__init__.py](python/freetoken/layers/quantization/configs/__init__.py)
- [python/freetoken/llm/llm.py](python/freetoken/llm/llm.py)
- [python/freetoken/models/qwen3_5_moe/weight.py](python/freetoken/models/qwen3_5_moe/weight.py)

</details>



The `Engine` class is the central orchestrator of the FreeToken inference pipeline. It manages the lifecycle of a model, coordinating between the [Mixture-of-Experts (MoE) Subsystem](#5), the [KV Cache System](#4.2), the [Attention Backends](#4.3), and multimodal encoders [python/freetoken/engine/engine.py:1-35](). The engine is responsible for memory reconciliation, CUDA graph management, and providing a unified execution interface.

### Engine Architecture

The engine initializes the hardware environment, loads model weights via configuration specifications, and configures specialized memory pools based on `EngineConfig` [python/freetoken/engine/config.py:21-135](). It bridges high-level request handling with low-level kernel execution.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Engine["class Engine <python/freetoken/engine/engine.py>"]
        Config["class EngineConfig <python/freetoken/engine/config.py>"]
        Graph["class GraphRunner <python/freetoken/engine/graph.py>"]
    end

    subgraph "Natural Language Space"
        KV["KV Cache Pool"]
        MoE["MoE Backend"]
        Attn["Attention Backend"]
        MM["Multimodal Encoders"]
    end

    Engine -->|reconciles| Config
    Engine -->|manages| Graph
    Engine -->|coordinates| KV
    Engine -->|dispatches to| MoE
    Engine -->|configures| Attn
    Engine -->|initializes| MM

    style Engine stroke-width:2px
```
**Sources:** [python/freetoken/engine/engine.py:1-35](), [python/freetoken/engine/config.py:21-135]()

### Engine Configuration and Reconciliation

FreeToken uses `EngineConfig` to drive the setup of all subsystems. During `Engine.__init__`, the engine performs memory reconciliation—calculating the remaining VRAM after model weights are loaded to determine the maximum possible size for KV cache pages and MoE offload buffers [python/freetoken/engine/engine.py:33-75]().

*   **Attention Backend Selection**: The engine automatically resolves the best attention backend (e.g., `dsv4_sparse`, `fa,fi`, `trtllm`, `dsa`, `qsa_sparse`) via `_resolve_auto_attention_backend` based on the model's required attention types and the GPU architecture [python/freetoken/engine/engine.py:121-152]().
*   **Memory Budgeting**: The engine calculates the startup KV budget by measuring free memory before and after model loading, scaling by `memory_ratio` [python/freetoken/engine/engine.py:70-75]().
*   **MoE Cache Sizing**: For offload or hybrid MoE backends, `_require_offload_cache_size` ensures the `moe_cache_size` is sufficient to hold at least one expert per layer [python/freetoken/engine/engine.py:38-49]().
*   **Multimodal Encoders**: `EngineConfig` inspects the model specification and active encoders (`active_encoders`) to determine which vision towers or multi-modal modules must be loaded [python/freetoken/engine/config.py:113-125]().

**Sources:** [python/freetoken/engine/engine.py:33-152](), [python/freetoken/engine/config.py:113-125]()

### CUDA Graph Capture and Replay

To minimize CPU overhead during the decode phase, the `Engine` utilizes the `GraphRunner` class to capture and replay CUDA graphs [python/freetoken/engine/graph.py:20-80]().

*   **Capture**: The engine performs warmup passes with fixed batch sizes to record sequences of kernel launches [python/freetoken/engine/graph.py:20-80]().
*   **Replay**: During inference, matching batch sizes bypass Python-to-CUDA dispatch overhead by replaying the compiled graph.
*   **Metadata Preparation**: The engine maps `AttnMetadata` (page tables, sequence lengths) directly into the graph memory surface for dynamic updates during replay. The page table column width is aligned using `_page_table_width` to ensure safety across wide block formats [python/freetoken/engine/engine.py:77-83]().

**Sources:** [python/freetoken/engine/graph.py:20-80](), [python/freetoken/engine/engine.py:77-83]()

### Execution Flow and Subsystem Coordination

The engine coordinates several specialized subsystems. For detailed technical implementations, refer to the dedicated child pages below:

*   **Scheduler and Request Lifecycle**: Manages prefill/decode phases, overlap scheduling with dual CUDA streams, chunked prefill, and multimodal encoder scheduling. For details, see [Scheduler and Request Lifecycle](#4.1).
*   **KV Cache System**: Manages paged MHA, DSV4 paged, hybrid SWA, QSA compressed blocks, radix prefix caching, and linear state pools for Mamba/GDN/KDA. For details, see [KV Cache System](#4.2).
*   **Attention Backends**: Pluggable attention backends including FlashAttention, FlashInfer, TRT-LLM, sparse variants, and linear/KDA execution. For details, see [Attention Backends](#4.3).

```mermaid
graph TD
    subgraph "Code Entity Space"
        EngineRun["Engine.step() <python/freetoken/engine/engine.py>"]
        Sched["Scheduler <python/freetoken/scheduler/scheduler.py>"]
        KVPool["KV Pool <python/freetoken/kvcache/>"]
        Attn["Attention Backend <python/freetoken/attention/>"]
        MoE["MoE Backend <python/freetoken/moe/>"]
    end

    Sched -->|provides Batch| EngineRun
    EngineRun -->|queries metadata| KVPool
    EngineRun -->|invokes forward| Attn
    EngineRun -->|routes experts| MoE

    style EngineRun stroke-width:2px
```
**Sources:** [python/freetoken/engine/engine.py:1-50](), [python/freetoken/llm/llm.py:30-40]()

### Key Entities in Code

*   `Engine`: Main orchestrator defined in `python/freetoken/engine/engine.py`.
*   `EngineConfig`: Configuration data class defined in `python/freetoken/engine/config.py`.
*   `GraphRunner`: CUDA graph execution manager in `python/freetoken/engine/graph.py`.
*   `Sampler`: Sampling logic in `python/freetoken/engine/sample.py`.
*   `OffloadMoeCache`: Expert weight cache manager in `python/freetoken/moe/offload_cache.py`.

**Sources:** [python/freetoken/engine/engine.py:1-35](), [python/freetoken/engine/config.py:21-30](), [python/freetoken/engine/graph.py:20-30](), [python/freetoken/moe/offload_cache.py:20-25]()

---

