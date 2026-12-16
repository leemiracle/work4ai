<!-- source: DeepWiki mcp.deepwiki.com · repo LostRuins/koboldcpp · page 6 Text Generation Pipeline · fetched 2026-11-19 -->

# Text Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/sampling.cpp](common/sampling.cpp)
- [common/sampling.h](common/sampling.h)
- [src/llama-context.cpp](src/llama-context.cpp)
- [src/llama-context.h](src/llama-context.h)
- [src/llama-graph.cpp](src/llama-graph.cpp)
- [src/llama-graph.h](src/llama-graph.h)
- [src/llama-kv-cache.cpp](src/llama-kv-cache.cpp)
- [src/llama-kv-cache.h](src/llama-kv-cache.h)
- [src/llama-kv-cells.h](src/llama-kv-cells.h)
- [src/llama-memory.h](src/llama-memory.h)

</details>



This page documents the text generation architecture in KoboldCpp, defining how user requests are converted into tokens, processed via the computation graph, evaluated by model weights, sampled using constraint chains, and detokenized into readable strings. As a parent page, it provides a high-level system overview; detailed technical implementations are maintained in the respective child pages.

Sources: [common/sampling.cpp:111-123](), [common/sampling.h:10-34]()

## Overview

The text generation pipeline orchestrates sequence execution through tokenization, context and memory preparation, tensor evaluation, sampling chains, and output generation. The system relies on `llama_context` to manage execution state and `common_sampler` to manage token selection parameters [src/llama-context.cpp:87-93](), [common/sampling.cpp:111-123]().

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        A["UserPrompt"] --> B["TokenizationAndVocabulary"]
    end
    
    subgraph "CodeEntitySpace"
        B --> C["llama_context"]
        C --> D["process_ubatch"]
        D --> E["ggml_backend_sched_graph_compute"]
        E --> F["common_sampler_sample"]
    end
    
    subgraph "OutputSpace"
        F --> G["AcceptedToken"]
        G --> H["TextResponse"]
    end
```

Sources: [src/llama-context.cpp:138-143](), [common/sampling.h:68-69]()

## 6.1 Tokenization and Vocabulary

Tokenization transforms input sequences into token IDs using vocabulary definitions parsed from GGUF metadata. Supported tokenization algorithms include SentencePiece (SPM), Byte-Pair Encoding (BPE), WordPiece (WPM), and Unigram (UGM), handled via the `llama_vocab` structure. Unicode normalization and pre-tokenization rules are applied prior to vocabulary lookup.

For details, see [Tokenization and Vocabulary](#6.1).

Sources: [common/sampling.cpp:135-138]()

## 6.2 Inference Graph Construction

Inference graph construction builds the `ggml_cgraph` instances representing neural network forward passes. Layer operations—including Rotary Positional Embeddings (RoPE), attention mechanisms, and Feed-Forward Networks (FFN)—are compiled dynamically. The `llm_graph_input_i` interface manages tensor inputs (`llm_graph_input_embd`, `llm_graph_input_pos`) and optimizes execution through topology matching and reuse checks.

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        A["llm_graph_input_embd"]
        B["llm_graph_input_pos"]
        C["llm_graph_input_i"]
    end

    subgraph "GraphExecution"
        D["ggml_cgraph"]
        E["process_ubatch"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
```

Sources: [src/llama-graph.h:101-140](), [src/llama-context.cpp:138-143]()

For details, see [Inference Graph Construction](#6.2).

## 6.3 Sampling System and Parameters

The sampling subsystem processes model logits through `common_sampler` and `llama_sampler_chain`. It coordinates transformations such as repetition penalties, frequency/presence penalties, DRY (Don't Repeat Yourself), temperature scaling, Top-K/Top-P filtering, min-p, XTC, and grammar constraints. 

```mermaid
flowchart TD
    subgraph "CodeEntitySpace"
        A["llama_get_logits_ith"] --> B["common_sampler"]
        B --> C["common_sampler_init"]
        C --> D["llama_sampler_chain"]
        D --> E["common_sampler_sample"]
    end
```

Sources: [common/sampling.cpp:130-162](), [common/sampling.h:40-69]()

For details, see [Sampling System and Parameters](#6.3).

## 6.4 Chat Templates and Formatting

KoboldCpp integrates a chat template engine supporting Jinja2 templates, AutoGuess format detection, tool-call parsers, and role formatting. This subsystem converts structured message arrays into raw model prompt strings matching architectures like ChatML, Llama-3, and DeepSeek.

For details, see [Chat Templates and Formatting](#6.4).

Sources: [src/llama-context.cpp:87-96]()

## 6.5 Speculative Decoding

Speculative decoding accelerates generation by utilizing auxiliary draft models or N-gram lookup strategies to predict candidate sequences. The verification pass evaluates multiple speculative tokens in a single batch using `common_sampler_sample_and_accept_n()`.

For details, see [Speculative Decoding](#6.5).

Sources: [common/sampling.h:86-89]()

## 6.6 LoRA and Control Vectors

Run-time model modifications are implemented through Low-Rank Adaptation (LoRA) matrices and control vectors (`llama_adapter_cvec`). These adapters apply additive or scaling transformations directly to hidden states within `llama_context`.

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        A["llama_adapter_cvec"] --> C["llama_context"]
        B["llama_adapter_loras"] --> C
    end
```

Sources: [src/llama-context.cpp:87-93](), [src/llama-context.h:123-132]()

For details, see [LoRA and Control Vectors](#6.6).

## Context and Memory Management

Memory orchestration during text generation relies on `llama_kv_cache`, which implements the `llama_memory_i` interface to manage key-value tensor allocations (`v_cells`, `v_heads`) across active sequence IDs (`seq_to_stream`).

```mermaid
flowchart LR
    subgraph "CodeEntitySpace"
        A["llama_kv_cache"] --> B["llama_kv_cells"]
        A --> C["llama_memory_i"]
    end
```

Sources: [src/llama-kv-cache.h:20-128](), [src/llama-memory.h:73-127]()

For details on context handling, see [KV Cache Architecture](#4.1).

---

