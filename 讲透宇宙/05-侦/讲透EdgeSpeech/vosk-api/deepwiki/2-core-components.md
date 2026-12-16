<!-- source: DeepWiki mcp.deepwiki.com · repo alphacep/vosk-api · page 2 Core Components · fetched 2026-11-25 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_ep.py](python/example/test_ep.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/batch_model.cc](src/batch_model.cc)
- [src/batch_model.h](src/batch_model.h)
- [src/batch_recognizer.cc](src/batch_recognizer.cc)
- [src/batch_recognizer.h](src/batch_recognizer.h)
- [src/language_model.cc](src/language_model.cc)
- [src/model.cc](src/model.cc)
- [src/model.h](src/model.h)
- [src/recognizer.cc](src/recognizer.cc)
- [src/recognizer.h](src/recognizer.h)
- [src/spk_model.cc](src/spk_model.cc)
- [src/spk_model.h](src/spk_model.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)

</details>



This page provides an overview of the main components that make up the Vosk speech recognition system. It covers the foundational classes and objects that form the core functionality of the Vosk API and how they interact with each other. For information about how to use these components through various programming language bindings, see [Language Bindings](#3).

## Component Overview

Vosk's architecture is built around several key components that work together to provide offline speech recognition capabilities. These components are implemented in C++ and exposed through a C API that enables cross-language bindings.

```mermaid
classDiagram
    class VoskModel ["VoskModel (Model)"] {
        +TransitionModel trans_model_
        +SymbolTable word_syms_
        +atomic_int ref_cnt_
        +FindWord(word)
    }
    
    class VoskRecognizer ["VoskRecognizer (Recognizer)"] {
        +OnlineNnet2FeaturePipeline feature_pipeline_
        +SingleUtteranceNnet3IncrementalDecoder decoder_
        +AcceptWaveform(data)
        +Result()
    }
    
    class VoskSpkModel ["VoskSpkModel (SpkModel)"] {
        +Nnet speaker_nnet
        +Vector mean
        +Matrix transform
    }
    
    class VoskBatchModel ["VoskBatchModel (BatchModel)"] {
        +CudaVideoDecoder cuda_pipeline_
        +DynamicBatcher dynamic_batcher_
    }
    
    class VoskBatchRecognizer ["VoskBatchRecognizer (BatchRecognizer)"] {
        +LinearResample resampler_
        +AcceptWaveform(data)
        +FrontResult()
    }
    
    VoskModel <-- VoskRecognizer: uses
    VoskSpkModel <-- VoskRecognizer: optional
    VoskBatchModel <-- VoskBatchRecognizer: uses
```

Sources: [src/vosk_api.h:24-53](), [src/model.h:41-104](), [src/recognizer.h:43-118](), [src/batch_recognizer.h:28-53]()

## Core Objects and Their Relationships

The following diagram illustrates how the core components are instantiated and how they relate to each other in a typical usage scenario:

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        Model["Model class\n(src/model.h)"]
        SpkModel["SpkModel class\n(src/spk_model.h)"]
        Recognizer["Recognizer class\n(src/recognizer.h)"]
    end
    
    ModelPath["model_path_str_"] --> Model
    SpkModelPath["spk_path"] --> SpkModel
    
    Model --> |"model_->Ref()"| Recognizer
    SpkModel --> |"spk_model->Ref()"| Recognizer
    
    Audio["PCM Audio Data"] --> Recognizer
    Recognizer --> |"AcceptWaveform()"| Processing["OnlineNnet2FeaturePipeline"]
    Processing --> |"Incremental Decoding"| Decoding["SingleUtteranceNnet3IncrementalDecoder"]
    Decoding --> Result["JSON string\n(Result/FinalResult)"]
```

Sources: [src/vosk_api.cc:31-139](), [src/model.cc:112-138](), [src/recognizer.cc:26-100]()

## Model Component

The `Model` class is the foundation of Vosk's speech recognition system. It loads and manages all the necessary data for recognizing speech, including acoustic models, language models, and word boundary information.

### Key Features

- Reads and configures neural network models from filesystem paths [src/model.cc:112-138]().
- Manages Kaldi `TransitionModel` and `AmNnetSimple` objects [src/model.h:84-85]().
- Stores `SymbolTable` for word decoding [src/model.h:86]().
- Implements reference counting using `std::atomic<int> ref_cnt_` [src/model.h:103]().
- Supports two model layout versions: `ConfigureV1()` and `ConfigureV2()` [src/model.cc:142-217]().

For details, see [Model](#2.1).

Sources: [src/model.cc:112-217](), [src/model.h:41-104]()

## Recognizer Component

The `Recognizer` class is responsible for processing audio data and generating recognition results. It uses a configured `Model` to perform feature extraction, decoding, and result generation.

### Key Features

- Processes audio via `AcceptWaveform` overloads for `char*`, `short*`, and `float*` [src/recognizer.h:57-59]().
- Manages an internal state machine (`RECOGNIZER_INITIALIZED`, `RUNNING`, `ENDPOINT`, `FINALIZED`) [src/recognizer.h:36-41]().
- Provides results in JSON format through `Result()`, `PartialResult()`, and `FinalResult()` [src/recognizer.cc:60-62]().
- Supports multi-stage rescoring including `ConstArpaLm` and `RNNLM` [src/recognizer.cc:133-152]().

For details, see [Recognizer](#2.2).

Sources: [src/recognizer.cc:26-190](), [src/recognizer.h:43-118]()

## Speaker Model Component

The `SpkModel` is an optional component that enables speaker identification capabilities. When used with a `Recognizer`, it extracts speaker embedding vectors (x-vectors).

### Key Features

- Loads speaker neural network and normalization matrices (`mean`, `transform`) [src/spk_model.h:38-40]().
- Integrated into `Recognizer` via `vosk_recognizer_new_spk` [src/vosk_api.cc:79-86]().
- Recognizer uses `OnlineMfcc` for speaker feature extraction [src/recognizer.cc:96]().

For details, see [Speaker Model](#2.3).

Sources: [src/spk_model.h:27-45](), [src/recognizer.cc:74-100](), [src/vosk_api.h:79-91]()

## Batch Processing Components

For high-throughput processing or GPU acceleration, Vosk provides `BatchModel` and `BatchRecognizer`.

### Key Features

- Uses `CudaVideoDecoder` and `DynamicBatcher` for parallel processing [src/batch_model.h]().
- `BatchRecognizer` manages asynchronous streams and result queues [src/batch_recognizer.h:45-52]().
- Supports GPU initialization via `vosk_gpu_init()` [src/vosk_api.cc:206-214]().

For details, see [Batch Recognizer](#2.4).

Sources: [src/vosk_api.h:47-53](), [src/batch_recognizer.cc:21-202](), [src/vosk_api.cc:223-307]()

## C API Interface

All core components are exposed through a C API in `vosk_api.h`, which serves as the base for all language bindings (Python, Java, etc.).

| Function Group | Description | Example |
|----------------|-------------|---------|
| **Model** | Lifecycle and word lookup | `vosk_model_new`, `vosk_model_find_word` |
| **Recognizer** | Recognition and config | `vosk_recognizer_accept_waveform`, `vosk_recognizer_set_words` |
| **Speaker** | Speaker ID setup | `vosk_spk_model_new`, `vosk_recognizer_set_spk_model` |
| **Batch** | GPU/Parallel processing | `vosk_batch_model_new`, `vosk_batch_recognizer_accept_waveform` |

Sources: [src/vosk_api.h:24-389](), [src/vosk_api.cc:31-332]()

## Memory Management

Vosk uses a reference-counting mechanism for heavy objects like `Model` and `SpkModel`.

```mermaid
sequenceDiagram
    participant App as Application Code
    participant API as vosk_api.cc
    participant Obj as Model/SpkModel Object
    
    App->>API: vosk_model_new(path)
    API->>Obj: constructor (ref_cnt_ = 1)
    App->>API: vosk_recognizer_new(model, ...)
    API->>Obj: Ref() (ref_cnt_ = 2)
    App->>API: vosk_model_free(model)
    API->>Obj: Unref() (ref_cnt_ = 1)
    App->>API: vosk_recognizer_free(recognizer)
    API->>Obj: Unref() (ref_cnt_ = 0)
    Obj->>Obj: delete this
```

Sources: [src/model.h:103](), [src/model.cc:137](), [src/vosk_api.cc:40-46]()

---

