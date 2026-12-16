<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 11 Speculative Decoding · fetched 2026-11-19 -->

# Speculative Decoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorrt_llm/_torch/models/modeling_speculative.py](tensorrt_llm/_torch/models/modeling_speculative.py)
- [tensorrt_llm/_torch/speculative/__init__.py](tensorrt_llm/_torch/speculative/__init__.py)
- [tensorrt_llm/_torch/speculative/drafter.py](tensorrt_llm/_torch/speculative/drafter.py)
- [tensorrt_llm/_torch/speculative/eagle3.py](tensorrt_llm/_torch/speculative/eagle3.py)
- [tensorrt_llm/_torch/speculative/interface.py](tensorrt_llm/_torch/speculative/interface.py)
- [tensorrt_llm/_torch/speculative/mtp.py](tensorrt_llm/_torch/speculative/mtp.py)
- [tensorrt_llm/_torch/speculative/ngram.py](tensorrt_llm/_torch/speculative/ngram.py)
- [tensorrt_llm/_torch/speculative/utils.py](tensorrt_llm/_torch/speculative/utils.py)
- [tests/unittest/_torch/speculative/test_eagle3.py](tests/unittest/_torch/speculative/test_eagle3.py)

</details>



## Purpose and scope

Speculative decoding aims to accelerate token generation by proposing draft tokens and checking them against the target model. TensorRT-LLM’s PyTorch implementation connects speculative workers, metadata, resource managers, and sampling components with the executor and model engine. This parent page summarizes those relationships and links to the child pages for implementation and configuration details. [tensorrt_llm/_torch/speculative/interface.py:52-75]()

Sources: [tensorrt_llm/_torch/speculative/interface.py:52-75]()

---

## Overview and Big Picture

The general workflow pairs draft generation with target-model verification. For example, `rejection_sampling_one_model` accepts draft probabilities and token IDs alongside target probabilities, then returns accepted tokens and an emitted-token count. The broader runtime imports speculative workers and samplers into `PyExecutor`, while `ModelEngine` uses `SpecMetadata` as part of its speculative-decoding integration. [tensorrt_llm/_torch/speculative/interface.py:52-75]()

The implementation distinguishes configurations that use one engine from those that do not: `should_use_separate_draft_kv_cache` checks `spec_dec_mode.use_one_engine()` and configuration flags before deciding whether a separate draft cache is appropriate. Strategy-specific resource managers can hold state such as hidden states, cache slots, or tree metadata. For details about configuration, EAGLE3, MTP, and other strategies, see the corresponding child pages. [tensorrt_llm/_torch/speculative/interface.py:101-131]()[tensorrt_llm/_torch/speculative/eagle3.py:41-112]()[tensorrt_llm/_torch/speculative/mtp.py:38-56]()

Sources: [tensorrt_llm/_torch/speculative/interface.py:52-75](), [tensorrt_llm/_torch/speculative/interface.py:101-131](), [tensorrt_llm/_torch/speculative/eagle3.py:41-112](), [tensorrt_llm/_torch/speculative/mtp.py:38-56]()

### Speculative decoding flow: Natural Language Space to Code Entity Space

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Request["Inference request"]
        Draft["Propose draft tokens"]
        Verify["Verify draft tokens"]
        Emit["Emit accepted tokens"]
    end

    subgraph "Code Entity Space"
        LlmRequest["LlmRequest"]
        Drafter["Drafter"]
        SpecSampler["SpecSampler"]
        ModelEngine["ModelEngine"]
        PyExecutor["PyExecutor"]
    end

    Request --> LlmRequest
    LlmRequest --> PyExecutor
    PyExecutor --> Drafter
    Drafter --> Draft
    Draft --> Verify
    Verify --> ModelEngine
    ModelEngine --> SpecSampler
    SpecSampler --> Emit
```

The diagram connects the high-level draft-and-verify workflow to code entities referenced by the executor and model engine. The cited files show those entities being imported or used; they do not by themselves define every runtime call edge shown. [tensorrt_llm/_torch/speculative/interface.py:52-75]()

Sources: [tensorrt_llm/_torch/speculative/interface.py:52-75]()

---

## 11.1 Speculative Decoding Overview and Configuration

Speculative decoding is configurable through the LLM API configuration types imported by the PyExecutor utilities, including `SpeculativeConfig`. Runtime utilities also expose helpers for resolving speculative-decoding details, such as `get_spec_decoder`, `get_spec_drafter`, `get_spec_resource_manager`, and `should_use_separate_draft_kv_cache`. The interface’s `SpecMetadata` and worker abstractions provide shared integration points for strategy implementations. [tensorrt_llm/_torch/speculative/interface.py:101-131]()

For details on `SpeculativeDecodingMode`, one-engine versus two-engine configurations, metadata, drafters, samplers, heuristics, and factory utilities, see [Speculative Decoding Overview and Configuration](#11.1).

Sources: [tensorrt_llm/_torch/speculative/interface.py:101-131]()

---

## 11.2 EAGLE3 Architecture

EAGLE3’s `Eagle3ResourceManager` manages hidden-state storage and request slots. When dynamic-tree decoding is enabled in the applicable configuration, it also creates a `SpecTreeManager`. The EAGLE3 implementation is part of the shared speculative worker and metadata framework. [tensorrt_llm/_torch/speculative/eagle3.py:24-28]()[tensorrt_llm/_torch/speculative/eagle3.py:41-112]()

For the architecture, `Eagle3SpecMetadata`, dynamic tree operations, and one-model versus two-model configurations, see [EAGLE3 Architecture](#11.2).

Sources: [tensorrt_llm/_torch/speculative/eagle3.py:24-28](), [tensorrt_llm/_torch/speculative/eagle3.py:41-112]()

---

## 11.3 MTP and Other Speculative Strategies

MTP has its own hidden-state manager and `MTPSpecMetadata`; the manager allocates per-request storage for past hidden states and draft tokens. The speculative interface also includes shared verification functionality, while the executor imports the common `Drafter` and `SpecSampler` abstractions. These shared interfaces allow different strategies to participate in the broader speculative-decoding runtime. [tensorrt_llm/_torch/speculative/mtp.py:38-56]()[tensorrt_llm/_torch/speculative/mtp.py:130-149]()

For MTP, NGram, Draft-Target, Suffix Automaton, DFlash, DSpark, PARD, Lookahead, and Medusa, see [MTP and Other Speculative Strategies](#11.3).

Sources: [tensorrt_llm/_torch/speculative/mtp.py:38-56](), [tensorrt_llm/_torch/speculative/mtp.py:130-149]()

---

### Configuration and runtime entities: Natural Language Space to Code Entity Space

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Configure["Configure speculative decoding"]
        Choose["Choose a drafting strategy"]
        Manage["Track strategy state"]
        Sample["Verify and sample tokens"]
    end

    subgraph "Code Entity Space"
        SpeculativeConfig["SpeculativeConfig"]
        Creator["py_executor_creator.py"]
        EagleManager["Eagle3ResourceManager"]
        MtpMetadata["MTPSpecMetadata"]
        Sampler["SpecSampler"]
        Executor["PyExecutor"]
    end

    Configure --> SpeculativeConfig
    SpeculativeConfig --> Creator
    Choose --> EagleManager
    Choose --> MtpMetadata
    Manage --> EagleManager
    Manage --> MtpMetadata
    Sample --> Sampler
    Creator --> Executor
```

`SpeculativeConfig` is imported by the executor creator, while EAGLE3 and MTP define strategy-specific state managers or metadata. `PyExecutor` imports the common drafter and sampler abstractions. The diagram maps these concepts to searchable code entities; it is not a complete call graph. [tensorrt_llm/_torch/speculative/eagle3.py:41-112]()[tensorrt_llm/_torch/speculative/mtp.py:130-149]()

Sources: [tensorrt_llm/_torch/speculative/eagle3.py:41-112](), [tensorrt_llm/_torch/speculative/mtp.py:130-149]()

---

## Summary

TensorRT-LLM’s speculative-decoding framework connects draft generation, target verification, sampling, and strategy-specific state management. The parent page introduces those relationships; the child pages cover configuration, EAGLE3, MTP, and other strategies in detail. [tensorrt_llm/_torch/speculative/interface.py:52-75]()

- [Speculative Decoding Overview and Configuration](#11.1)
- [EAGLE3 Architecture](#11.2)
- [MTP and Other Speculative Strategies](#11.3)

Sources: [tensorrt_llm/_torch/speculative/interface.py:52-75]()

---

