<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 5 Text Generation · fetched 2026-11-19 -->

# Text Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The `transformers` text-generation subsystem provides a shared interface for generating sequences from text-decoder, text-to-text, speech-to-text, and vision-to-text models. This parent page summarizes how generation configuration, decoding, KV caching, and related components fit together; detailed implementation guidance is linked to the child pages. [src/transformers/generation/configuration_utils.py:96-108]()

Sources: [src/transformers/generation/configuration_utils.py:96-108]()

---

## System Overview

`generate()` uses a `GenerationConfig` to select generation behavior. The configuration documents greedy decoding, multinomial sampling, beam search, beam sampling, and assisted decoding; `GenerationMode` represents these modes in code. Generation also draws on cache implementations, logits processors, stopping criteria, and candidate generators. [src/transformers/generation/configuration_utils.py:78-108]()

Sources: [src/transformers/generation/configuration_utils.py:78-108](), [src/transformers/generation/utils.py:31-37](), [src/transformers/generation/utils.py:60-80](), [src/transformers/generation/utils.py:81-119]()

---

## Text Generation Execution Flow

The diagram connects user-facing generation concepts to identifiers used in the codebase. It is a high-level relationship map, not a call-order specification.

**Diagram: Text Generation Concepts and Code Entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["User prompt"] --> Choice["Choose decoding behavior"]
        Choice --> Result["Generated sequence"]
    end

    subgraph "Code Entity Space"
        Generate["generate()"] --> Config["GenerationConfig"]
        Config --> Mode["GenerationMode"]
        Mode --> Dispatch["GENERATION_MODES_MAPPING"]
        Dispatch --> Sample["_sample"]
        Dispatch --> Beam["_beam_search"]
        Dispatch --> Assisted["_assisted_decoding"]
        Sample --> Cache["Cache implementations"]
        Beam --> Cache
        Assisted --> Candidate["CandidateGenerator"]
        Cache --> Result
        Candidate --> Result
    end

    Prompt -.-> Generate
    Result -.-> Result
```

Sources: [src/transformers/generation/configuration_utils.py:78-108](), [src/transformers/generation/utils.py:134-152](), [src/transformers/generation/candidate_generator.py:35-55](), [src/transformers/cache_utils.py:22-27]()

---

## Core Components Overview

### 1. GenerationMixin & Decoding Strategies

The generation interface uses configuration to determine a decoding mode. In the dispatch mapping, sampling and greedy modes map to `_sample`, beam modes map to `_beam_search`, and assisted generation maps to `_assisted_decoding`. Assisted generation can use candidate generators, including an assistant-model-based implementation. [src/transformers/generation/utils.py:143-152](), [src/transformers/generation/candidate_generator.py:35-40](), [src/transformers/generation/candidate_generator.py:73-94]()

For details, see [GenerationMixin & Decoding Strategies](#5.1).

Sources: [src/transformers/generation/utils.py:143-152](), [src/transformers/generation/candidate_generator.py:35-40](), [src/transformers/generation/candidate_generator.py:73-94]()

---

### 2. KV Cache Implementations

Caches hold model state used during generation. The cache layer interface includes operations for updating key/value states, querying sequence and mask sizes, resetting, and reordering for beam search. `DynamicLayer` grows its stored key/value tensors as new states are added; the generation utilities import several cache types, including `DynamicCache`, `StaticCache`, `QuantizedCache`, and `EncoderDecoderCache`. [src/transformers/cache_utils.py:22-27](), [src/transformers/cache_utils.py:48-69](), [src/transformers/cache_utils.py:96-100](), [src/transformers/cache_utils.py:103-153](), [src/transformers/generation/utils.py:31-37]()

For details, see [KV Cache Implementations](#5.2).

Sources: [src/transformers/cache_utils.py:22-27](), [src/transformers/cache_utils.py:48-69](), [src/transformers/cache_utils.py:96-100](), [src/transformers/cache_utils.py:103-153](), [src/transformers/generation/utils.py:31-37]()

---

### 3. Logits Processors, Stopping Criteria & Watermarking

`LogitsProcessorList` applies a sequence of processors to model scores. Generation utilities import processors and stopping criteria as separate components; the broader generation API also includes watermarking and streamers. These components provide hooks for controlling token scores, termination, and output handling. [src/transformers/generation/logits_process.py:49-68](), [src/transformers/generation/logits_process.py:70-98](), [src/transformers/generation/utils.py:81-119](), [tests/generation/test_utils.py:96-112]()

For details, see [Logits Processors, Stopping Criteria & Watermarking](#5.3).

Sources: [src/transformers/generation/logits_process.py:49-68](), [src/transformers/generation/logits_process.py:70-98](), [src/transformers/generation/utils.py:81-119](), [tests/generation/test_utils.py:96-112]()

---

### 4. Continuous Batching

The generation utilities import `ContinuousMixin`, connecting continuous-batching functionality to the generation subsystem. Its manager, scheduling, paged-cache, backend, and offloading details are covered in the child page. [src/transformers/generation/utils.py:82-82]()

For details, see [Continuous Batching](#5.4).

Sources: [src/transformers/generation/utils.py:82-82]()

---

## Component Relationships: Decoding Parameters to Internal Logic

The configuration documents how common settings select decoding methods. The diagram associates those settings with the corresponding mode or code entities where the supplied files identify that relationship. [src/transformers/generation/configuration_utils.py:78-108](), [src/transformers/generation/utils.py:143-152]()

**Diagram: Generation Settings and Code Entities**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Sampling["Sample token from probabilities"]
        Greedy["Select most likely next token"]
        Beam["Keep multiple candidate sequences"]
        Assistant["Propose candidate tokens"]
    end

    subgraph "Code Entity Space"
        DoSample["do_sample"]
        NumBeams["num_beams"]
        AssistantModel["assistant_model"]
        SampleMode["GenerationMode.SAMPLE"]
        GreedyMode["GenerationMode.GREEDY_SEARCH"]
        BeamMode["GenerationMode.BEAM_SEARCH"]
        AssistedMode["GenerationMode.ASSISTED_GENERATION"]
        Candidate["AssistedCandidateGenerator"]
    end

    DoSample --> SampleMode
    DoSample --> GreedyMode
    NumBeams --> BeamMode
    AssistantModel --> AssistedMode
    AssistedMode --> Candidate
    Sampling -.-> SampleMode
    Greedy -.-> GreedyMode
    Beam -.-> BeamMode
    Assistant -.-> Candidate
```

Sources: [src/transformers/generation/configuration_utils.py:78-108](), [src/transformers/generation/utils.py:143-152](), [src/transformers/generation/candidate_generator.py:73-94]()

---

## Summary Table of Components

| Component | Code entity | Role |
| :--- | :--- | :--- |
| Generation configuration | `GenerationConfig`, `GenerationMode` | Describes generation parameters and available modes. [src/transformers/generation/configuration_utils.py:78-108]() |
| Mode dispatch | `GENERATION_MODES_MAPPING` | Maps generation modes to internal method names or custom-generation identifiers. [src/transformers/generation/utils.py:143-154]() |
| KV cache | `CacheLayerMixin`, `DynamicLayer`, `DynamicCache`, `StaticCache`, `QuantizedCache`, `EncoderDecoderCache` | Cache interfaces and implementations used by generation. [src/transformers/cache_utils.py:22-27](), [src/transformers/cache_utils.py:103-153](), [src/transformers/generation/utils.py:31-37]() |
| Assisted generation | `CandidateGenerator`, `AssistedCandidateGenerator` | Candidate-generation interface and assistant-model implementation. [src/transformers/generation/candidate_generator.py:35-55](), [src/transformers/generation/candidate_generator.py:73-94]() |
| Score processing | `LogitsProcessorList` | Applies logits processors to scores. [src/transformers/generation/logits_process.py:63-98]() |
| Stopping | `StoppingCriteriaList` | A stopping-criteria component imported by generation utilities. [src/transformers/generation/utils.py:111-119]() |
| Continuous batching | `ContinuousMixin` | Continuous-batching mixin imported by generation utilities. [src/transformers/generation/utils.py:82-82]() |

Sources: [src/transformers/generation/configuration_utils.py:78-108](), [src/transformers/generation/utils.py:31-37](), [src/transformers/generation/utils.py:111-119](), [src/transformers/generation/utils.py:143-154](), [src/transformers/cache_utils.py:22-27](), [src/transformers/cache_utils.py:103-153](), [src/transformers/generation/logits_process.py:63-98](), [src/transformers/generation/candidate_generator.py:35-55](), [src/transformers/generation/candidate_generator.py:73-94]()

---

For subsystem details, see:

- [GenerationMixin & Decoding Strategies](#5.1)
- [KV Cache Implementations](#5.2)
- [Logits Processors, Stopping Criteria & Watermarking](#5.3)
- [Continuous Batching](#5.4)

---

