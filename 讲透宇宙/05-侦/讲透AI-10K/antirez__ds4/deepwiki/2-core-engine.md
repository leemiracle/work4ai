<!-- source: DeepWiki mcp.deepwiki.com · repo antirez/ds4 · page 2 Core Engine · fetched 2026-11-19 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ds4.c](ds4.c)
- [ds4.h](ds4.h)
- [ds4_metal.m](ds4_metal.m)
- [ds4_server.c](ds4_server.c)
- [tests/ds4_test.c](tests/ds4_test.c)

</details>



## Purpose and Scope

The core engine is the boundary between model execution and the applications that use it. `ds4_engine` represents a loaded model; `ds4_session` represents a mutable inference timeline. Callers provide full token prefixes, and the session API can reuse, extend, or rebuild its inference state without exposing tensor internals to CLI or HTTP code. [ds4.h:11-17]()

This page maps that boundary to the major engine subsystems. It stays at overview level; implementation and API details are covered by the linked child pages. Sources: [ds4.h:11-17]()

## Engine and Session Architecture

The public header declares `ds4_engine` and `ds4_session` as opaque types. Engine options gather model paths, backend and context settings, optional MTP and DSpark settings, SSD-streaming controls, vision input, and distributed or tensor-parallel configuration. The engine is opened through `ds4_engine_open`; the public API describes each session as owning its live KV cache and logits. [ds4.h:63-66](), [ds4.h:127-179](), [ds4.h:223-223](), [ds4.h:13-17]()

At a high level, the engine holds model-level configuration and resources, while sessions hold per-timeline inference state. Model loading, tokenization, GPU execution, persistence, and optional acceleration features fit around this division rather than requiring frontends to manage tensors directly. [ds4.h:11-17](), [ds4.c:5-15](), [ds4_gpu.h:13-21]()

**Diagram: Natural-Language Roles Mapped to Public Code Entities**

```mermaid
graph TD
    App["Application or frontend"] --> Engine["ds4_engine"]
    Engine --> Options["ds4_engine_options"]
    App --> Session["ds4_session"]
    Session --> Sync["ds4_session_sync"]
    Engine --> ModelPath["model_path"]
    Options --> Backend["ds4_backend"]
```

Sources: [ds4.h:11-17](), [ds4.h:19-23](), [ds4.h:63-64](), [ds4.h:127-179]()

**Diagram: Engine Options Mapped to Layered Subsystems**

```mermaid
graph LR
    Options["ds4_engine_options"] --> Loading["model_path"]
    Options --> Speculation["mtp_path and dspark"]
    Options --> Vision["vision_path"]
    Options --> Streaming["ssd_streaming"]
    Options --> Distributed["distributed"]
    Options --> TP["tp"]
    Loading --> Engine["ds4_engine"]
    Engine --> Session["ds4_session"]
    Session --> State["KV cache and logits"]
```

Sources: [ds4.h:13-17](), [ds4.h:127-179]()

For the exported types and functions, see [Public API (ds4.h)](#2.1).

## Public API Boundary

`ds4.h` defines the public engine boundary and describes its purpose: keep CLI and HTTP consumers independent of tensor internals. The API includes backend and thinking-mode enums, engine and session types, engine configuration, callbacks, and data structures for vision embeddings, context-memory estimates, snapshots, and session payload files. [ds4.h:11-17](), [ds4.h:19-45](), [ds4.h:63-75](), [ds4.h:181-221]()

The API’s central state-management contract is that callers provide full token prefixes and `ds4_session_sync()` manages reuse, extension, or rebuilding of session graph state. The header also exposes options that connect the engine to SSD streaming, speculative decoding, vision, distributed execution, and tensor parallelism. [ds4.h:13-17](), [ds4.h:134-179]()

For the complete exported API reference, see [Public API (ds4.h)](#2.1).

Sources: [ds4.h:11-17](), [ds4.h:19-45](), [ds4.h:63-75](), [ds4.h:134-179](), [ds4.h:181-221]()

## Model Loading and Tokenizer

`ds4.c` describes a deliberately vertical engine implementation: it owns GGUF loading, fixed DeepSeek V4 tensor layouts, CPU reference kernels, the whole-model Metal graph driver, and tokenizer wiring. Its loader parses GGUF metadata and the tensor directory while leaving tensor data in the mapped file and operating-system page cache until needed. [ds4.c:5-15]()

The public options provide the model path and the engine entry point; model-family shape validation, tokenizer behavior, and inference details belong to the loader implementation. For those details, see [Model Loading and Tokenizer (ds4.c)](#2.2). [ds4.h:127-138](), [ds4.h:223-223]()

Sources: [ds4.c:5-15](), [ds4.h:127-138](), [ds4.h:223-223]()

## Sessions, KV Cache, and Persistence

A session is one mutable inference timeline. The public API describes it as owning live KV state and logits, with callers supplying complete token prefixes so `ds4_session_sync()` can reuse, extend, or rebuild graph state. This establishes the session as the ownership boundary for ongoing prompt and generation state. [ds4.h:11-17]()

The public header also defines data types for context-memory estimates, session snapshots, and payload files. Prefix matching, rewind and invalidation behavior, KV memory tiers, and disk-cache policy are covered in [Sessions, KV Cache and Persistence](#2.3). [ds4.h:202-221]()

Sources: [ds4.h:11-17](), [ds4.h:202-221]()

## SSD Streaming and Engram

SSD streaming is configured through engine options, including cache sizing, full-layer and preload controls, and flags for streaming behavior. The public header includes `ds4_ssd.h`, placing the SSD interface alongside the engine API. [ds4.h:9-9](), [ds4.h:142-163]()

Engram is included by the engine implementation, alongside distributed, image, and tensor-parallel interfaces. For the expert cache, streaming hotlists, Engram storage, and tuning guidance, see [SSD Streaming and Engram](#2.5). [ds4.c:44-49]()

Sources: [ds4.h:9-9](), [ds4.h:142-163](), [ds4.c:44-49]()

## Speculative Decoding

Speculative-decoding configuration is part of `ds4_engine_options`: it includes an MTP model path and draft controls, as well as DSpark enablement and confidence-related settings. These options let a frontend configure the feature without depending on its internal runtime structures. [ds4.h:131-160]()

The distinctions between MTP draft heads and DSpark, along with verifier behavior and acceptance semantics, are covered in [Speculative Decoding: MTP and DSpark](#2.6).

Sources: [ds4.h:131-160]()

## Vision and Multimodal Support

The engine options include a vision-model path, and the public API defines `ds4_vision_embedding` and `ds4_vision_span` for representing image-derived embeddings and their placement in a token sequence. The engine implementation includes the image interface. [ds4.h:131-136](), [ds4.h:181-198](), [ds4.c:44-49]()

For image processing, vision encoders, and server-side image paths, see [Vision and Multimodal Support](#2.7).

Sources: [ds4.h:131-136](), [ds4.h:181-198](), [ds4.c:44-49]()

## Distributed Inference and Tensor Parallelism

The public API represents distributed execution with `ds4_distributed_options`, including coordinator/worker roles, layer assignments, connection settings, and prefill controls. Tensor parallelism is configured separately through `ds4_tp_options`, with leader/worker roles and transport selection. Both configurations are grouped in `ds4_engine_options`. [ds4.h:71-96](), [ds4.h:98-129](), [ds4.h:177-179]()

The engine implementation includes both `ds4_distributed.h` and `ds4_tp.h`. Their runtime, transport, and deployment details are covered in [Distributed Inference and Tensor Parallelism](#2.4). [ds4.c:44-49]()

**Diagram: Distributed Configuration Mapped to Code Entities**

```mermaid
graph TD
    Options["ds4_engine_options"] --> DistributedOptions["ds4_distributed_options"]
    Options --> TPOptions["ds4_tp_options"]
    DistributedOptions --> Role["ds4_distributed_role"]
    DistributedOptions --> Layers["ds4_distributed_layers"]
    TPOptions --> TPRole["ds4_tp_role"]
    TPOptions --> Transport["ds4_tp_transport"]
    Engine["ds4.c"] --> DistributedHeader["ds4_distributed.h"]
    Engine --> TPHeader["ds4_tp.h"]
```

Sources: [ds4.h:71-96](), [ds4.h:98-129](), [ds4.h:177-179](), [ds4.c:44-49]()

## Child Pages

- [Public API (ds4.h)](#2.1) — Exported engine and session types, functions, and data structures.
- [Model Loading and Tokenizer (ds4.c)](#2.2) — GGUF loading, tokenizer, model shapes, and CPU inference.
- [Sessions, KV Cache and Persistence](#2.3) — Session synchronization, KV state, snapshots, and persistence.
- [Distributed Inference and Tensor Parallelism](#2.4) — Coordinator/worker execution and tensor-parallel transport.
- [SSD Streaming and Engram](#2.5) — Streaming model weights, expert caching, and Engram storage.
- [Speculative Decoding: MTP and DSpark](#2.6) — Drafting, verification, and speculative acceptance.
- [Vision and Multimodal Support](#2.7) — Vision embeddings, image handling, and encoder paths.

Sources: [ds4.h:127-179](), [ds4.h:181-221](), [ds4.c:44-49]()

---

