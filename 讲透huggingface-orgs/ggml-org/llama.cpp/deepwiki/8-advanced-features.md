<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 8 Advanced Features · fetched 2026-11-18 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/speculative.cpp](common/speculative.cpp)
- [docs/build.md](docs/build.md)
- [examples/eval-callback/README.md](examples/eval-callback/README.md)
- [examples/llama.android/lib/src/main/cpp/ai_chat.cpp](examples/llama.android/lib/src/main/cpp/ai_chat.cpp)
- [include/llama.h](include/llama.h)
- [src/llama-ext.h](src/llama-ext.h)

</details>



## Purpose and Scope

This page introduces advanced capabilities and optimization areas in `llama.cpp` and points to the child pages that cover them in detail. It provides a high-level architectural overview rather than a substitute for implementation and usage guidance.

The topics fit into two broad groups: generation controls and acceleration techniques, such as structured output and speculative decoding; and execution strategies, such as attention optimizations and multi-GPU or distributed inference. For details, see the relevant child page:

| Topic | What the child page covers |
|---|---|
| [Grammar and Structured Output](#8.1) | GBNF grammars, JSON schema conversion, LLGuidance, function calling and tool use |
| [Flash Attention and Optimizations](#8.2) | Flash Attention across backends, continuous batching, context shifting and performance tuning |
| [Speculative Decoding](#8.3) | Draft models, n-gram methods and MTP, EAGLE-3 and DFlash variants |
| [Multi-GPU and Distributed Inference](#8.4) | Tensor and pipeline parallelism, and distributed execution using the RPC backend |

Sources: [common/speculative.cpp:1-12](), [common/speculative.cpp:98-105]()

---

## Grammar and Structured Output

Structured-output constraints are an advanced generation feature for applications that need output to follow a defined format. The child page covers grammar and schema options, including GBNF, JSON schema conversion, LLGuidance (`llama_sampler_init_llg`), and function calling or tool use. See [Grammar and Structured Output](#8.1) for details.

Sources: [include/llama.h:60-65]()

---

## Flash Attention and Optimizations

Attention and inference optimizations address the cost of processing sequences and serving concurrent work. The child page brings together Flash Attention across backends, continuous batching, context shifting, and performance tuning. 

The codebase also implements specialized memory paths for hybrid attention and recurrent models. For example, hybrid memory structures support efficient caching and batch initialization across layers [include/llama.h:60-70]().

### Diagram: Hybrid Memory Names in the Codebase

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        HybridConcept["Hybrid attention and recurrent memory"]
        IndexConcept["Attention indexer cache"]
        BatchConcept["Batch memory preparation"]
    end
    subgraph "Code_Entity_Space"
        HybridClass["llama_memory_i"]
        IndexMember["llama_vocab"]
        BatchMethod["llama_batch"]
        RecurrentPrepare["llama_context"]
        AttentionPrepare["llama_model"]
    end
    HybridConcept --> HybridClass
    IndexConcept --> IndexMember
    BatchConcept --> BatchMethod
    BatchMethod --> RecurrentPrepare
    BatchMethod --> AttentionPrepare
```
Sources: [include/llama.h:60-70]()

For backend support, continuous batching behavior, context shifting, and tuning guidance, see [Flash Attention and Optimizations](#8.2).

Sources: [include/llama.h:60-70]()

---

## Speculative Decoding

Speculative decoding accelerates generation by producing candidate tokens and having the target model verify them. The code exposes multiple implementation types, including draft-model (`draft-eagle3`, `draft-mtp`, `draft-dflash`, `draft-dspark`) and n-gram variants (`ngram-simple`, `ngram-cache`, `ngram-map-*`), and provides lifecycle operations for initialization, drafting, processing, and accepting tokens [common/speculative.cpp:72-84](), [common/speculative.cpp:98-105]().

### Diagram: Speculative Decoding from User Concept to Code Entities

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        DraftConcept["Draft model or n-gram candidate"]
        VerifyConcept["Target verification and accepted tokens"]
    end
    subgraph "Code_Entity_Space"
        TypeMap["common_speculative_type_from_name_map"]
        DraftParams["common_params_speculative"]
        DraftConfig["common_speculative_config"]
        CompatCheck["common_speculative_are_compatible"]
        RetuneFunc["spec_retune"]
    end
    DraftConcept --> TypeMap
    DraftConcept --> DraftParams
    DraftParams --> DraftConfig
    DraftConfig --> CompatCheck
    VerifyConcept --> RetuneFunc
```
Sources: [common/speculative.cpp:72-105](), [common/speculative.cpp:106-122]()

For details on draft-model compatibility, supported variants, configuration, and the generation loop, see [Speculative Decoding](#8.3). Public helper declarations include draft parameter access, drafting, processing, and acceptance operations [common/speculative.cpp:72-84]().

Sources: [common/speculative.cpp:72-84](), [common/speculative.cpp:106-122]()

---

## Multi-GPU and Distributed Inference

Multi-GPU and distributed inference covers approaches for executing models across devices or nodes, including tensor parallelism, pipeline parallelism, and the remote procedure call (`rpc`) backend managed via `ggml_backend_dev_t` device wrappers [common/speculative.cpp:86-96](). 

This page provides the entry point; the child page covers the execution model, device mapping, and setup. See [Multi-GPU and Distributed Inference](#8.4) for details.

Sources: [common/speculative.cpp:86-96]()

---

## Summary

Advanced features complement the core inference path in distinct ways: structured output constrains generation formats, speculative decoding proposes tokens for target-model verification, and attention or distributed-execution techniques address performance scaling. Use the child pages for complete configuration details.

Sources: [common/speculative.cpp:72-84]()

---

