<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 17 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oQ_Quantization.md](docs/oQ_Quantization.md)
- [omlx/admin/oq_manager.py](omlx/admin/oq_manager.py)
- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/cache/paged_ssd_cache.py](omlx/cache/paged_ssd_cache.py)
- [omlx/cache/prefix_cache.py](omlx/cache/prefix_cache.py)
- [omlx/cache/stats.py](omlx/cache/stats.py)
- [omlx/engine/batched.py](omlx/engine/batched.py)
- [omlx/engine/vlm.py](omlx/engine/vlm.py)
- [omlx/engine_core.py](omlx/engine_core.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_discovery.py](omlx/model_discovery.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/oq.py](omlx/oq.py)
- [omlx/request.py](omlx/request.py)
- [omlx/scheduler.py](omlx/scheduler.py)
- [omlx/settings.py](omlx/settings.py)
- [omlx/utils/model_loading.py](omlx/utils/model_loading.py)
- [tests/test_batched_engine.py](tests/test_batched_engine.py)
- [tests/test_engine_core.py](tests/test_engine_core.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_hot_cache.py](tests/test_hot_cache.py)
- [tests/test_model_discovery.py](tests/test_model_discovery.py)
- [tests/test_model_loading.py](tests/test_model_loading.py)
- [tests/test_oq.py](tests/test_oq.py)
- [tests/test_oq_manager.py](tests/test_oq_manager.py)
- [tests/test_paged_ssd_cache.py](tests/test_paged_ssd_cache.py)
- [tests/test_prefix_cache.py](tests/test_prefix_cache.py)
- [tests/test_prefix_cache_gdn_split.py](tests/test_prefix_cache_gdn_split.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_vlm_engine.py](tests/test_vlm_engine.py)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the oMLX project. It serves as a technical reference for onboarding engineers to understand the internal language, data structures, and implementation details of the system.

## Core System Concepts

### Continuous Batching
The process of adding new requests to an inference batch as soon as others finish or as soon as capacity becomes available, rather than waiting for an entire batch to complete.
*   **Implementation**: Managed by the `Scheduler` class [omlx/scheduler.py:3-12]() using `mlx_lm.generate.BatchGenerator` [omlx/scheduler.py:33-38]() for efficient token generation.
*   **Data Flow**: Incoming requests are placed in a waiting queue and promoted to the running set when the scheduler verifies sufficient KV cache capacity [omlx/scheduler.py:8-12]().

### Tiered KV Cache
A multi-level storage architecture for Key-Value (KV) tensors designed to maximize context lengths and optimize memory bandwidth on Apple Silicon.
*   **Tier 1 (GPU/Hot)**: Active blocks in Metal memory managed by `PagedCacheManager` [omlx/scheduler.py:56-56]().
*   **Tier 2 (RAM)**: Inactive but frequently referenced blocks stored in host system memory.
*   **Tier 3 (SSD/Cold)**: Persisted blocks stored on disk in `.safetensors` format, managed by `PagedSSDCacheManager` [omlx/cache/paged_ssd_cache.py:3-15]().

### Prefix Caching
A mechanism that identifies common instruction prefixes (e.g., system prompts) and reuses their computed KV cache blocks across different requests to eliminate redundant prefill computation.
*   **Implementation**: `BlockAwarePrefixCache` [omlx/scheduler.py:58-58]() uses a hash-based index to map token sequences to block IDs stored via `PagedCacheManager`.

Sources: [omlx/scheduler.py:3-58](), [omlx/cache/paged_ssd_cache.py:3-15]()

## Code Entity Mapping: Inference & Scheduling

The following diagram bridges the natural language concept of request processing to the specific classes and files that implement them.

**Request Processing Flow**
```mermaid
graph TD
    subgraph "API_Space [omlx/api/]"
        A["OpenAI/Anthropic Request"] -- "Converted to" --> B["omlx.request.Request"]
    end

    subgraph "Engine_Space [omlx/engine/]"
        B -- "add_request()" --> C["omlx.engine.batched.BatchedEngine"]
        C -- "manages" --> D["omlx.scheduler.Scheduler"]
    end

    subgraph "Cache_Space [omlx/cache/]"
        D -- "lookup" --> E["BlockAwarePrefixCache"]
        E -- "manages" --> F["PagedCacheManager"]
        F -- "offloads to" --> G["PagedSSDCacheManager"]
    end

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
```
Sources: [omlx/scheduler.py:3-58](), [omlx/request.py:1-83](), [omlx/cache/paged_ssd_cache.py:3-15](), [omlx/engine/batched.py:62-98]()

## Quantization (oQ) Terminology

### oQ (oMLX Universal Dynamic Quantization)
The proprietary mixed-precision quantization system used in oMLX, combining GGUF-style layer strategies with dynamic non-quantization for sensitive tensors [omlx/oq.py:2-10]().

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **oQ Level** | Target bit-width tier (e.g., oQ4 for 4-bit base). | `OQ_LEVELS` [omlx/oq.py:66-66]() |
| **BPW** | Bits Per Weight. The actual average precision achieved after mixed-precision layout adjustment. | `estimate_bpw_and_size` [omlx/oq.py:81-81]() |
| **Quant Predicate** | A logic function that decides whether to quantize a specific tensor based on its path and sensitivity [omlx/oq.py:2-10](). | `universal_quant_predicate` [omlx/oq.py:86-86]() |
| **QuantPlan** | A byte-budgeted mixed-precision plan for a single quantization run [omlx/oq.py:2-10](). | `_build_quant_plan` [omlx/oq.py:36-36]() |

**Quantization Task Management**
```mermaid
graph LR
    subgraph "UI_Space [omlx/admin/]"
        UI["routes.py"] -- "API POST" --> Mgr["OQManager"]
    end

    subgraph "Task_Space [omlx/admin/oq_manager.py]"
        Mgr -- "spawns" --> Task["QuantTask"]
        Task -- "calls" --> OQ["omlx.oq.quantize_oq_streaming"]
    end

    subgraph "Execution [mlx/core]"
        OQ -- "uses" --> MLX["mlx.core"]
        Task -- "reports" --> Status["QuantStatus"]
    end

    style UI fill:none
    style Mgr fill:none
    style Task fill:none
    style OQ fill:none
    style MLX fill:none
    style Status fill:none
```
Sources: [omlx/oq.py:2-86](), [omlx/admin/routes.py:1-100](), [omlx/admin/oq_manager.py:1-20]()

## Specialized Engine Terms

### VLM (Vision-Language Model)
Engines capable of processing both text and image inputs.
*   **VLMBatchedEngine**: Specialized engine for vision-language models, handling image preprocessing, OCR support, and multi-image context integration [omlx/engine/vlm.py:3-24]().
*   **OCR Support**: Automatically adjusts prompts for document parsing models like `deepseekocr` or `glm_ocr` [omlx/engine/vlm.py:90-110]().
*   **VLM MTP (Multi-Token Prediction)**: Speculative decoding for vision models using a drafter to predict multiple tokens per step [omlx/scheduler.py:89-93]().

### DFlash
A block-diffusion speculative decoding engine that uses a draft model to accelerate generation [omlx/engine/batched.py:25-25]().

### IndexCache
A specialized optimization for DeepSeek and GLM-5 models using DSA (Dense-Sparse-Attention) layers to skip redundant indexer computation.

Sources: [omlx/engine/vlm.py:3-110](), [omlx/engine/batched.py:25-25](), [omlx/scheduler.py:89-93]()

## Administrative & Deployment Terms

### MCP (Model Context Protocol)
An open standard for connecting AI models to external tools and data sources, exposed through dedicated endpoints like `/v1/mcp/tools` and `/v1/mcp/execute`.

### Admin Dashboard
The web-based management interface for monitoring and controlling the oMLX server.
*   **I18n**: Supports dynamic locale switching for multiple languages (English, Chinese, Japanese, Korean, Spanish, Russian, Czech, Portuguese, and French).

### Sub-Keys
API keys derived from the master admin key, used for limited API access without administrative privileges [omlx/admin/routes.py:82-86]().

Sources: [omlx/admin/routes.py:82-120]()