<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 2 Core Components · fetched 2026-11-17 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SECURITY.md](SECURITY.md)
- [docs/faq.md](docs/faq.md)
- [docs/installation.md](docs/installation.md)
- [docs/translation.md](docs/translation.md)
- [include/ctranslate2/encoder.h](include/ctranslate2/encoder.h)
- [include/ctranslate2/generation.h](include/ctranslate2/generation.h)
- [include/ctranslate2/translation.h](include/ctranslate2/translation.h)
- [python/cpp/encoder.cc](python/cpp/encoder.cc)
- [python/cpp/generator.cc](python/cpp/generator.cc)
- [python/cpp/replica_pool.h](python/cpp/replica_pool.h)
- [python/cpp/translator.cc](python/cpp/translator.cc)
- [python/cpp/wav2vec2.cc](python/cpp/wav2vec2.cc)
- [python/ctranslate2/version.py](python/ctranslate2/version.py)
- [python/setup.py](python/setup.py)
- [python/tests/test_translator.py](python/tests/test_translator.py)
- [src/encoder.cc](src/encoder.cc)
- [src/models/language_model.cc](src/models/language_model.cc)

</details>



This page documents the primary high-level components of CTranslate2 that users directly interact with when performing inference with transformer models. These components serve as the main entry points for translation, text generation, and other related tasks.

For details about the underlying model architecture, see [Model Architecture](#3). For information about low-level operations and optimizations, see [Data Structures and Operations](#4).

## Component Overview

CTranslate2 provides several core components, each designed for specific types of inference tasks with different transformer model architectures. The Python interface uses `ReplicaPoolHelper` [python/cpp/replica_pool.h:39-194]() to wrap the C++ core classes, providing features like model loading, unloading, and thread management.

### Architecture Mapping: Natural Language to Code Entities

The following diagram maps high-level inference concepts to their corresponding C++ and Python classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Translate Text"]
        B["Generate Text"]
        C["Transcribe Speech"]
        D["Extract Features"]
    end

    subgraph "Code Entity Space (C++)"
        A --> T["Translator"]
        B --> G["Generator"]
        C --> W["Whisper"]
        D --> E["Encoder"]
    end

    subgraph "Python Binding Layer"
        T --> TW["TranslatorWrapper"]
        G --> GW["GeneratorWrapper"]
        W --> WW["WhisperWrapper"]
        E --> EW["EncoderWrapper"]
    end

    TW -- "inherits" --> RPH["ReplicaPoolHelper"]
    GW -- "inherits" --> RPH
    WW -- "inherits" --> RPH
    EW -- "inherits" --> RPH
```
Sources: [python/cpp/translator.cc:24-25](), [python/cpp/generator.cc:10-11](), [python/cpp/replica_pool.h:39-40]()

## Translator

The `Translator` component is primarily used for sequence-to-sequence translation tasks. It works with encoder-decoder models like Transformer, BART, T5, M2M-100, and NLLB. For details, see [Translator](#2.1).

```mermaid
sequenceDiagram
    participant C as Python Client
    participant TW as TranslatorWrapper
    participant RP as ReplicaPool
    participant R as TranslatorReplica
    
    C->>TW: translate_batch(source, target_prefix, options)
    TW->>RP: translate_batch_async(source, options)
    RP->>R: run_translation(batch, options)
    
    Note over R: Performs Beam Search / Greedy Search
    
    R-->>RP: TranslationResult
    RP-->>TW: std::future<TranslationResult>
    TW-->>C: list of TranslationResult objects
```
Sources: [python/cpp/translator.cc:120-212](), [include/ctranslate2/translation.h:88-146]()

### Key Methods
- `translate_batch()`: Translates batches of tokenized text [python/cpp/translator.cc:122-212]().
- `score_batch()`: Scores existing translations against source text [python/cpp/translator.cc:214-230]().
- `translate_file()`: Processes entire text files for translation [python/cpp/translator.cc:32-118]().

## Generator

The `Generator` component is used for text generation with decoder-only language models like GPT-2, BLOOM, OPT, Llama, and Gemma. For details, see [Generator](#2.2).

### Key Methods
- `generate_batch()`: Generates text from tokenized prompts [python/cpp/generator.cc:16-79]().
- `score_batch()`: Scores existing text sequences [python/cpp/generator.cc:81-96]().
- `forward_batch()`: Performs a forward pass through the model to get logits or log-probs [python/cpp/generator.cc:98-121]().

Sources: [python/cpp/generator.cc:1-125](), [include/ctranslate2/generation.h:14-78]()

## Whisper

The `Whisper` component provides functionality for Whisper speech recognition models, supporting transcription and translation from audio features. For details, see [Whisper](#2.3).

### Key Methods
- `generate()`: Transcribes or translates audio features to text.
- `detect_language()`: Detects the language of the audio input.
- `align()`: Performs timestamp alignment for generated tokens.

Sources: [CHANGELOG.md:17-17](), [python/cpp/wav2vec2.cc:1-80]()

## Encoder

The `Encoder` component is used for encoder-only models like BERT, DistilBERT, and Wav2Vec2. It is primarily used to extract representations (embeddings) from text or audio. For details, see [Encoder](#2.4).

### Key Methods
- `forward_batch()`: Runs the encoder on tokenized input and returns hidden states [python/cpp/encoder.cc:16-43]().

Sources: [python/cpp/encoder.cc:1-70](), [include/ctranslate2/encoder.h:1-50]()

## Common Decoding Infrastructure

All core components rely on shared decoding infrastructure for generating sequences. The `DecodingOptions` [include/ctranslate2/decoding.h:120-176]() are mapped from user-facing `TranslationOptions` [include/ctranslate2/translation.h:11-86]() and `GenerationOptions` [include/ctranslate2/generation.h:14-78]().

### Search Strategies
- **Beam Search**: Controlled by `beam_size` and `patience` [include/ctranslate2/translation.h:13-16]().
- **Greedy Search**: Activated when `beam_size` is 1 [include/ctranslate2/generation.h:15-16]().
- **Sampling**: Supports `sampling_topk`, `sampling_topp` (nucleus), and `sampling_temperature` [include/ctranslate2/generation.h:44-49]().

## Asynchronous Processing

All core components support asynchronous processing through methods that return `AsyncResult` (a wrapper around `std::future`). This allows for non-blocking execution and efficient utilization of multiple model replicas.

```mermaid
classDiagram
    class ReplicaPoolHelper {
        <<template>>
        #std::unique_ptr~T~ _pool
        #std::shared_mutex _mutex
        +load_model(keep_cache)
        +unload_model(to_cpu)
        +assert_model_is_ready()
    }
    ReplicaPoolHelper <|-- TranslatorWrapper
    ReplicaPoolHelper <|-- GeneratorWrapper
```
Sources: [python/cpp/replica_pool.h:39-194](), [python/cpp/translator.cc:24-25]()

## Shared Options and Patterns

The core components share many common options and patterns:
1. **Batch Processing**: All components support processing multiple examples via `max_batch_size` and `batch_type` ("examples" or "tokens") [python/cpp/translator.cc:156-157]().
2. **Compute Type Control**: Precision can be set to `int8`, `float16`, `bfloat16`, etc., via the `compute_type` argument [python/cpp/replica_pool.h:59-59]().
3. **Device Placement**: Supports `cpu` and `cuda` (and `hip` for AMD) with specific `device_index` [python/cpp/replica_pool.h:57-58]().
4. **Parallel Execution**: Managed via `inter_threads` (number of replicas) and `intra_threads` (OpenMP threads per replica) [python/cpp/replica_pool.h:60-64]().

Sources: [python/cpp/replica_pool.h:1-198](), [python/cpp/translator.cc:120-212](), [include/ctranslate2/translation.h:11-86]()

---

