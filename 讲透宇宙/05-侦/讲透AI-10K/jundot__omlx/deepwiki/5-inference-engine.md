<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 5 Inference Engine · fetched 2026-11-19 -->

# Inference Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [omlx/admin/routes.py](omlx/admin/routes.py)
- [omlx/engine/batched.py](omlx/engine/batched.py)
- [omlx/engine/vlm.py](omlx/engine/vlm.py)
- [omlx/engine_core.py](omlx/engine_core.py)
- [omlx/engine_pool.py](omlx/engine_pool.py)
- [omlx/model_settings.py](omlx/model_settings.py)
- [omlx/request.py](omlx/request.py)
- [omlx/scheduler.py](omlx/scheduler.py)
- [omlx/settings.py](omlx/settings.py)
- [tests/test_batched_engine.py](tests/test_batched_engine.py)
- [tests/test_engine_core.py](tests/test_engine_core.py)
- [tests/test_engine_pool.py](tests/test_engine_pool.py)
- [tests/test_scheduler.py](tests/test_scheduler.py)
- [tests/test_server.py](tests/test_server.py)
- [tests/test_settings.py](tests/test_settings.py)
- [tests/test_vlm_engine.py](tests/test_vlm_engine.py)

</details>



This page describes the inference engine layer of oMLX — the subsystem responsible for loading models, batching concurrent requests, managing memory, and producing token outputs across text, vision, embedding, reranking, and audio modalities. As a parent overview, this page introduces the core inference components and delegates deep technical mechanics to dedicated child pages.

For details on concurrent model management, LRU eviction, and memory enforcement, see [Engine Pool and Memory Management](#5.1). For text-only language model execution, see [Batched LLM Engine](#5.2). For vision-language models and OCR support, see [Vision-Language Model Engine](#5.3). For specialized embedding and document reranking, see [Embedding and Reranker Engines](#5.4). For continuous batching scheduling mechanics, see [Request Scheduler](#5.5). For audio modalities (TTS, STT, STS), see [Audio Engines (TTS, STT, STS)](#5.6). For external process engines like Splash and GGUF preparation, see [External Engines (Splash and GGUF)](#5.7).

---

## Architecture Overview

The inference layer is organized around an engine pool that coordinates model discovery and lifetime, routing requests to modality-specific engines backed by a shared asynchronous execution core and request scheduler.

**Diagram: Inference Engine Subsystem Architecture**

```mermaid
classDiagram
    class EnginePool {
        +[omlx/engine_pool.py:176-213]() get_entry()
        +[omlx/engine_pool.py:390-450]() _ensure_memory_available()
        +[omlx/engine_pool.py:530-650]() _load_engine()
    }
    class BaseEngine {
        <<abstract>>
        +[omlx/engine/base.py:1-50]() start()
        +[omlx/engine/base.py:51-100]() stop()
    }
    class BatchedEngine {
        +[omlx/engine/batched.py:62-125]() _preflight_or_raise_with_eviction()
    }
    class VLMBatchedEngine {
        +[omlx/engine/vlm.py:64-120]() OCR_MODEL_TYPES
    }
    class EmbeddingEngine {
        +[omlx/engine/embedding.py:24-149]() embed()
    }
    class RerankerEngine {
        +[omlx/engine/reranker.py:25-165]() rerank()
    }
    class Scheduler {
        +[omlx/scheduler.py:1120-1200]() step()
    }

    EnginePool --> BaseEngine : "manages"
    BaseEngine <|-- BatchedEngine
    BaseEngine <|-- VLMBatchedEngine
    BaseEngine <|-- EmbeddingEngine
    BaseEngine <|-- RerankerEngine
    BatchedEngine --> Scheduler : "drives via AsyncEngineCore"
```
Sources: [omlx/engine_pool.py:176-213](), [omlx/engine/batched.py:62-125](), [omlx/engine/vlm.py:64-120](), [omlx/scheduler.py:1120-1200]()

---

## 5.1 Engine Pool and Memory Management

`EnginePool` (`[omlx/engine_pool.py:176-213]()`) tracks discovered model checkpoints as `EngineEntry` dataclasses and coordinates dynamic loading and LRU eviction under memory constraints. Before any model is loaded, the pool consults memory enforcers to guarantee the process footprint stays within limits.

For details on LRU eviction, TTL-based unloading, model pinning, and `ProcessMemoryEnforcer`, see [Engine Pool and Memory Management](#5.1).

Sources: [omlx/engine_pool.py:176-213](), [omlx/engine_pool.py:390-450]()

---

## 5.2 Batched LLM Engine

`BatchedEngine` (`[omlx/engine/batched.py:62-125]()`) wraps `AsyncEngineCore` to provide continuous batching for text-only language models. It handles streaming token generation, streaming detokenization, and lazy initialization of grammar compilers for structured outputs.

For details on continuous batching, request streaming, and output parsers, see [Batched LLM Engine](#5.2).

Sources: [omlx/engine/batched.py:62-125](), [omlx/engine_core.py:150-200]()

---

## 5.3 Vision-Language Model Engine

`VLMBatchedEngine` (`[omlx/engine/vlm.py:64-120]`) extends text-based execution to handle multi-modal inputs. It extracts images from chat messages, performs image preprocessing, manages multi-image contexts, and applies specialized OCR prompt adjustments and stop sequences for models like DeepSeek-OCR and GLM-OCR.

For details on image preprocessing, multi-image contexts, and OCR model support, see [Vision-Language Model Engine](#5.3).

Sources: [omlx/engine/vlm.py:64-120]()

---

## 5.4 Embedding and Reranker Engines

`EmbeddingEngine` (`[omlx/engine/embedding.py:24-149]()`) and `RerankerEngine` (`[omlx/engine/reranker.py:25-165]()`) provide specialized vector generation and cross-encoder document scoring. They optimize model loading and compilation specifically for single-pass vector and scoring workloads.

For details on model loading, compilation optimization, and output formatting, see [Embedding and Reranker Engines](#5.4).

Sources: [omlx/engine/embedding.py:24-149](), [omlx/engine/reranker.py:25-165]()

---

## 5.5 Request Scheduler

The `Scheduler` (`[omlx/scheduler.py:1120-1200]()`) governs continuous batch execution by maintaining waiting queues and active running sets. It implements prefill chunking, FCFS or priority scheduling policies, and handles robust abort signaling.

For details on prefill chunking, abort handling, and policy configurations, see [Request Scheduler](#5.5).

Sources: [omlx/scheduler.py:1120-1200]()

---

## 5.6 Audio Engines (TTS, STT, STS)

oMLX integrates `mlx-audio`-based engines (`TTSEngine`, `STTEngine`, `STSEngine`) directly into the engine architecture (`[omlx/engine_pool.py:36-54]()`). These engines support text-to-speech, speech-to-text, and speech-to-speech inference, exposing `/v1/audio` endpoints and seamlessly participating in the `EnginePool` lifecycle.

For details on audio endpoints, supported formats, and engine pool integration, see [Audio Engines (TTS, STT, STS)](#5.6).

Sources: [omlx/engine_pool.py:36-54]()

---

## 5.7 External Engines (Splash and GGUF)

External runtimes such as `SplashEngine` (`[omlx/admin/routes.py:47-53]()`) handle separate process execution models and staging into private HuggingFace hub caches. Additionally, GGUF checkpoint discovery and format preparation allow alternative quantization distributions to run on Apple Silicon.

For details on external process staging and GGUF preparation, see [External Engines (Splash and GGUF)](#5.7).

Sources: [omlx/admin/routes.py:47-53]()

---

## Inference Execution Flow

**Diagram: Natural Language Space to Code Entity Space Request Flow**

```mermaid
flowchart TD
    NL["User API Request"] --> API["FastAPI Endpoint"]
    API --> Pool["EnginePool.get_engine(model_id)"]
    Pool --> Engine["BatchedEngine.stream_generate()"]
    Engine --> Core["AsyncEngineCore.add_request()"]
    Core --> Sched["Scheduler.step()"]
    Sched --> Gen["BatchGenerator.generate()"]
    Gen --> MLX["mx.eval() on _global_mlx_executor"]
    MLX --> Sched
    Sched --> Core
    Core --> Engine
    Engine --> NLStreaming["AsyncIterator[GenerationOutput]"]
```
Sources: [omlx/engine_pool.py:390-450](), [omlx/engine/batched.py:62-125](), [omlx/engine_core.py:150-200](), [omlx/scheduler.py:1120-1200]()

---

