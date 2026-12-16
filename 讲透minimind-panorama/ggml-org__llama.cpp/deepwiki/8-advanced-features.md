<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/llama.cpp · page 8 Advanced Features · fetched 2026-11-26 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/ngram-map.cpp](common/ngram-map.cpp)
- [common/ngram-map.h](common/ngram-map.h)
- [common/speculative.cpp](common/speculative.cpp)
- [common/speculative.h](common/speculative.h)
- [conversion/qwen.py](conversion/qwen.py)
- [docs/speculative.md](docs/speculative.md)
- [examples/speculative-simple/speculative-simple.cpp](examples/speculative-simple/speculative-simple.cpp)
- [src/models/dflash.cpp](src/models/dflash.cpp)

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

Sources: [common/speculative.cpp:1-12](), [common/speculative.h:1-25]()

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

Speculative decoding accelerates generation by producing candidate tokens and having the target model verify them. The codebase exposes multiple implementation types via `common_speculative_type_from_name_map`, including draft-model variants like EAGLE-3 (`draft-eagle3`) and block-diffusion models (`draft-dflash`, `draft-dspark`, `draft-dflash2`) handled by `llama_model_dflash`, alongside n-gram methods such as `common_ngram_simple_draft` [common/speculative.cpp:72-86](), [src/models/dflash.cpp:39-49](), [common/ngram-map.h:24-33](). 

Compatibility between target and draft models is verified prior to execution using `common_speculative_are_compatible` [common/speculative.cpp:108-124]().

### Diagram: Speculative Decoding from User Concept to Code Entities

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        DraftTypeConcept["Draft variants like EAGLE-3 or DFlash"]
        CompatConcept["Model vocabulary and token compatibility check"]
    end
    subgraph "Code_Entity_Space"
        TypeMap["common_speculative_type_from_name_map"]
        CompatFunc["common_speculative_are_compatible"]
        DFlashModel["llama_model_dflash"]
        NgramDraft["common_ngram_simple_draft"]
    end
    DraftTypeConcept --> TypeMap
    DraftTypeConcept --> DFlashModel
    DraftTypeConcept --> NgramDraft
    CompatConcept --> CompatFunc
```
Sources: [common/speculative.cpp:72-86](), [common/speculative.cpp:108-124](), [src/models/dflash.cpp:39-49](), [common/ngram-map.h:24-33]()

For details on draft-model compatibility, supported variants, configuration, and the generation loop, see [Speculative Decoding](#8.3). Public helper declarations include draft parameter access, drafting, processing, and acceptance operations [common/speculative.cpp:72-84]().

Sources: [common/speculative.cpp:72-84](), [common/speculative.cpp:106-122]()

---

## Multi-GPU and Distributed Inference

Multi-GPU and distributed inference covers approaches for executing models across devices or nodes, including tensor parallelism, pipeline parallelism, and the remote procedure call (`rpc`) backend managed via `ggml_backend_dev_t` device wrappers [common/speculative.cpp:88-98](). 

This page provides the entry point; the child page covers the execution model, device mapping, and setup. See [Multi-GPU and Distributed Inference](#8.4) for details.

Sources: [common/speculative.cpp:88-98]()

---

## Summary

Advanced features complement the core inference path in distinct ways: structured output constrains generation formats, speculative decoding proposes tokens for target-model verification, and attention or distributed-execution techniques address performance scaling. Use the child pages for complete configuration details.

Sources: [common/speculative.cpp:72-84]()

---

