# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [COPYING](COPYING)
- [README.md](README.md)
- [nodejs/.npmignore](nodejs/.npmignore)
- [nodejs/README.md](nodejs/README.md)
- [python/README.md](python/README.md)
- [python/example/test.wav](python/example/test.wav)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)
- [webjs/index.js](webjs/index.js)

</details>



Vosk is an offline open-source speech recognition toolkit that enables voice transcription across multiple platforms and programming languages. It provides a high-performance C-based core engine that leverages the Kaldi framework to deliver privacy-focused, low-latency voice recognition capabilities.

For detailed information about the technical architecture, see [Architecture](#1.1). For platform-specific setup guides, see [Installation](#1.2).

## What is Vosk?

Vosk is a speech recognition system that runs entirely on the user's device, requiring no internet connection. It scales from resource-constrained environments like Raspberry Pi to high-performance GPU-accelerated server clusters.

The following diagram bridges the natural language concepts of the system to the specific code entities found in the C API:

**Entity Mapping: Natural Language to C API**
```mermaid
flowchart TB
    subgraph "Natural Language Space"
        Audio["Audio Input"]
        Engine["Recognition Engine"]
        Result["JSON Transcription"]
        Speaker["Speaker ID"]
        Batch["Batch Processing"]
    end

    subgraph "Code Entity Space (src/vosk_api.h)"
        Audio --> Accept["vosk_recognizer_accept_waveform()"]
        Engine --> VoskRecognizer["struct VoskRecognizer"]
        VoskRecognizer --> Result["vosk_recognizer_result()"]
        Speaker --> VoskSpkModel["struct VoskSpkModel"]
        Batch --> VoskBatchModel["struct VoskBatchModel"]
    end

    VoskRecognizer -.-> |"references"| VoskModel["struct VoskModel"]
```
Sources: [src/vosk_api.h:27-53](), [src/vosk_api.h:149-156](), [src/vosk_api.h:176-189]()

## Key Features

Vosk offers a comprehensive set of features designed for modern ASR (Automatic Speech Recognition) tasks:

| Feature | Technical Implementation |
|---------|-------------|
| **Offline Processing** | Local inference using Kaldi-based `Model` and `Recognizer` classes. |
| **Small Model Size** | Compact models (~50MB) optimized for mobile and embedded use. |
| **Multilingual** | Support for 20+ languages including English, Chinese, Russian, and Hindi. |
| **Streaming API** | Zero-latency response via chunked audio processing. |
| **Speaker Identification** | X-vector based identification via `VoskSpkModel`. |
| **GPU Acceleration** | High-speed batch processing via CUDA-enabled `VoskBatchModel`. |

Sources: [README.md:3-22](), [src/vosk_api.h:30-32](), [src/vosk_api.h:48-53](), [python/vosk/__init__.py:10-12]()

## Architecture Overview

Vosk uses a layered architecture. The core logic is implemented in C++ (`src/`), exposed via a C interface (`src/vosk_api.h`), and then wrapped in high-level language bindings (Python, Java, Node.js, etc.).

**Layered System Architecture**
```mermaid
flowchart TD
    subgraph "Application Layer"
        App["User Application"]
    end

    subgraph "Binding Layer (FFI/JNA/CGo)"
        Py["python/vosk/__init__.py"]
        JS["nodejs/index.js"]
        Go["go/vosk.go"]
    end

    subgraph "Native Core (src/)"
        CAPI["vosk_api.cc / vosk_api.h"]
        Core["recognizer.cc / model.cc"]
    end

    subgraph "Backend Engine"
        Kaldi["Kaldi ASR Toolkit"]
        OpenFST["OpenFST"]
    end

    App --> Py & JS & Go
    Py & JS & Go --> CAPI
    CAPI --> Core
    Core --> Kaldi
    Kaldi --> OpenFST
```
Sources: [src/Makefile:21-35](), [src/vosk_api.h:15-22](), [python/vosk/__init__.py:22-37](), [src/Makefile:42-61]()

## Supported Languages

Vosk supports a wide array of languages and dialects. Models are typically categorized into "small" models for mobile/embedded use and "large" models for server-side transcription.

*   **Germanic:** English (US/Indian), German, Dutch, Swedish.
*   **Romance:** French, Spanish, Portuguese, Italian, Catalan.
*   **Slavic:** Russian, Ukrainian, Czech, Polish, Kazakh.
*   **Asian:** Chinese, Japanese, Vietnamese, Filipino, Hindi.
*   **Other:** Arabic, Greek, Farsi, Esperanto, Turkish.

Sources: [README.md:3-8](), [python/vosk/__init__.py:91-108]()

## Programming Language Bindings

Vosk is designed to be highly portable. All language bindings interact with the native `libvosk` library using Foreign Function Interfaces (FFI).

*   **Python:** Uses `CFFI` to load `libvosk.so`/`.dll`/`.dyld` [python/vosk/__init__.py:22-37]().
*   **Node.js:** Uses `ffi-napi` wrappers [nodejs/README.md:1]().
*   **Java/Android:** Uses `JNA` for desktop and native NDK builds for Android.
*   **C#:** Uses `P/Invoke` via `VoskPINVOKE`.
*   **Go:** Uses `CGo` to bridge Go code to the C API.

For details on how to set these up, see [Installation](#1.2).

## Use Cases

1.  **Smart Devices:** Integration into chatbots, smart home appliances, and virtual assistants [README.md:17-18]().
2.  **Content Creation:** Automatic subtitle generation (SRT/WebVTT) and lecture transcription [python/vosk/__init__.py:3-4](), [README.md:18-19]().
3.  **High-Volume Transcription:** GPU-accelerated processing for data centers using `VoskBatchRecognizer` [src/vosk_api.h:53](), [src/vosk_api.cc:246-253]().
4.  **Telephony:** Real-time streaming recognition for IVR and call center analytics.

---
For more detailed information about specific components and language bindings, refer to the appropriate sections in this wiki.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [nodejs/.npmignore](nodejs/.npmignore)
- [nodejs/README.md](nodejs/README.md)
- [python/README.md](python/README.md)
- [python/example/test_ep.py](python/example/test_ep.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/language_model.cc](src/language_model.cc)
- [src/model.cc](src/model.cc)
- [src/model.h](src/model.h)
- [src/recognizer.cc](src/recognizer.cc)
- [src/recognizer.h](src/recognizer.h)
- [src/spk_model.cc](src/spk_model.cc)
- [src/spk_model.h](src/spk_model.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)
- [webjs/index.js](webjs/index.js)

</details>



This document describes the high-level architecture of the Vosk speech recognition toolkit, explaining the relationships between its core components and how they interact to provide offline speech recognition functionality.

## Overview

Vosk is an offline speech recognition toolkit built on top of the Kaldi speech recognition framework. Its architecture follows a layered design with a C++ core and language bindings for multiple programming languages.

```mermaid
graph TD
    subgraph "Core Components (C++)"
        Model["Model [src/model.h]"]
        Recognizer["Recognizer [src/recognizer.h]"]
        SpkModel["SpkModel [src/spk_model.h]"]
        BatchRec["BatchRecognizer [src/batch_recognizer.h]"]
    end
    
    subgraph "C API Layer"
        CAPI["vosk_api.h Interface [src/vosk_api.h]"]
    end
    
    subgraph "Language Bindings"
        PyAPI["Python API [python/vosk/__init__.py]"]
        NodeAPI["Node.js API"]
        JavaAPI["Java API"]
        CsAPI["C# API"]
        OtherAPI["Other Bindings"]
    end
    
    Model --> CAPI
    Recognizer --> CAPI
    SpkModel --> CAPI
    BatchRec --> CAPI
    
    CAPI --> PyAPI
    CAPI --> NodeAPI
    CAPI --> JavaAPI
    CAPI --> CsAPI
    CAPI --> OtherAPI
    
    Model --> Recognizer
    SpkModel --> Recognizer
    Model --> BatchRec
```

Sources: [src/vosk_api.h:27-53](), [src/vosk_api.cc:31-77](), [README.md:1-27]()

## Core Components

### Model

The `Model` class is the fundamental component that loads and manages all the data required for speech recognition. It encapsulates Kaldi internals such as acoustic models, transition models, and decoding graphs.

```mermaid
classDiagram
    class Model {
        +Model(model_path)
        +Ref()
        +Unref()
        +FindWord(word)
        -ConfigureV1()
        -ConfigureV2()
        -ReadDataFiles()
        #trans_model_ : kaldi::TransitionModel*
        #nnet_ : kaldi::nnet3::AmNnetSimple*
        #word_syms_ : fst::SymbolTable*
        #hclg_fst_ : fst::Fst*
        #feature_info_ : kaldi::OnlineNnet2FeaturePipelineInfo
    }
    
    class VoskModel {
        <<C API Struct>>
        +vosk_model_new(model_path)
        +vosk_model_free(model)
        +vosk_model_find_word(model, word)
    }
    
    Model -- VoskModel : "wrapped by [src/vosk_api.cc:34]"
```

The Model supports two directory layout structures:
- **V1**: Legacy layout with files like `final.mdl` and `HCLG.fst` in the root [src/model.cc:142-188]().
- **V2**: Modern layout using a `conf/model.conf` file to specify paths for acoustic models (`am/`), graphs (`graph/`), and rescoring components [src/model.cc:190-217]().

Sources: [src/model.h:41-105](), [src/model.cc:112-146](), [src/model.cc:142-188](), [src/model.cc:190-217]()

### Recognizer

The `Recognizer` class is the main engine for processing audio. It maintains a state machine to track the progress of an utterance and interfaces with Kaldi's `SingleUtteranceNnet3IncrementalDecoder`.

```mermaid
classDiagram
    class Recognizer {
        +Recognizer(Model*, float sample_frequency)
        +Recognizer(Model*, float sample_frequency, SpkModel*)
        +Recognizer(Model*, float sample_frequency, char* grammar)
        +SetMaxAlternatives(max_alternatives)
        +AcceptWaveform(data, len)
        +Result()
        +PartialResult()
        +FinalResult()
        +Reset()
        -state_ : RecognizerState
        -feature_pipeline_ : kaldi::OnlineNnet2FeaturePipeline*
        -decoder_ : kaldi::SingleUtteranceNnet3IncrementalDecoder*
    }
    
    class VoskRecognizer {
        <<C API Struct>>
        +vosk_recognizer_new()
        +vosk_recognizer_accept_waveform()
        +vosk_recognizer_result()
    }
    
    Recognizer -- VoskRecognizer : "wrapped by [src/vosk_api.cc:73]"
```

Key characteristics include:
- **Incremental Processing**: Audio is fed in chunks via `AcceptWaveform` [src/recognizer.cc:365-418]().
- **State Management**: Transitions between `RECOGNIZER_INITIALIZED`, `RUNNING`, `ENDPOINT`, and `FINALIZED` [src/recognizer.h:36-41]().
- **Rescoring**: Supports CARPA and RNNLM rescoring for improved accuracy [src/recognizer.cc:133-152]().

Sources: [src/recognizer.h:43-117](), [src/recognizer.cc:24-98](), [src/recognizer.cc:365-418]()

### Speaker Model

The `SpkModel` component enables speaker identification by extracting x-vectors (embeddings).

```mermaid
classDiagram
    class SpkModel {
        +SpkModel(model_path)
        +Ref()
        +Unref()
    }
    
    class VoskSpkModel {
        <<C API Struct>>
        +vosk_spk_model_new(model_path)
        +vosk_spk_model_free(model)
    }
    
    SpkModel -- VoskSpkModel : "wrapped by [src/vosk_api.cc:56]"
```

Sources: [src/vosk_api.h:30-33](), [src/vosk_api.cc:53-68](), [python/vosk/__init__.py:134-143]()

## Data Flow Pipeline

The audio processing pipeline converts raw PCM audio into JSON-formatted text results.

```mermaid
flowchart LR
    Audio["Audio Input\n(PCM 16-bit)"] --> |"vosk_recognizer_accept_waveform()"| Features["OnlineNnet2FeaturePipeline\n(MFCC/iVector)"]
    Features --> |"nnet3::Decodable"| Decoder["SingleUtteranceNnet3IncrementalDecoder"]
    Decoder --> |"Lattice"| Rescoring["Rescoring\n(CARPA/RNNLM)"]
    Rescoring --> |"JSON"| Result["vosk_recognizer_result()"]
    
    subgraph "Feature Extraction [src/recognizer.cc:30-31]"
        Features
        SilenceWeighting["OnlineSilenceWeighting"]
    end
```

Sources: [src/recognizer.cc:30-49](), [src/recognizer.cc:365-418](), [src/model.cc:219-357]()

## C API Layer

The C API defined in `vosk_api.h` serves as the universal bridge for all language bindings. It uses opaque pointers (`VoskModel*`, `VoskRecognizer*`) to hide C++ implementation details.

- **Model Management**: `vosk_model_new`, `vosk_model_free` [src/vosk_api.h:60-68]().
- **Recognition**: `vosk_recognizer_new`, `vosk_recognizer_accept_waveform`, `vosk_recognizer_result` [src/vosk_api.h:102-188]().
- **GPU Initialization**: `vosk_gpu_init` for CUDA-enabled builds [src/vosk_api.h:345]().

Sources: [src/vosk_api.h:16-394](), [src/vosk_api.cc:31-332]()

## Language Bindings

### Python Binding
The Python module `vosk` uses `CFFI` to interface with the native library. It adds high-level features such as:
- **Model Downloader**: Automatically fetches models from the Alpha Cephei servers [python/vosk/__init__.py:110-122]().
- **DLL Loader**: Handles platform-specific library loading (`.so`, `.dll`, `.dyld`) [python/vosk/__init__.py:22-35]().

Sources: [python/vosk/__init__.py:50-212](), [python/vosk/__init__.py:134-143]()

## Implementation Details

### Reference Counting
To manage the memory of large models shared across multiple recognizers, Vosk uses an atomic reference counter `ref_cnt_`.
- `Model::Ref()` increments the counter [src/model.h:45]().
- `Model::Unref()` decrements it and deletes the object if it reaches zero [src/model.h:46]().

Sources: [src/model.cc:137](), [src/vosk_api.cc:45](), [src/model.h:103]()

### GPU Acceleration
When compiled with `HAVE_CUDA`, Vosk supports batch recognition on GPUs.
- `BatchModel` and `BatchRecognizer` classes handle the parallel processing pipeline [src/vosk_api.cc:223-260]().
- Uses `kaldi-cudadecoder` for high-throughput decoding [src/Makefile:100]().

Sources: [src/vosk_api.cc:206-214](), [src/Makefile:93-105]()

## Summary

Vosk provides a high-performance, offline speech recognition stack by:
1. Wrapping complex **Kaldi** C++ internals into a manageable class hierarchy.
2. Providing a stable **C API** for interoperability.
3. Offering **Language Bindings** that simplify model management and audio ingestion.
4. Supporting **GPU Batching** for server-side scalability.

Sources: [README.md:3-22](), [src/vosk_api.h:15-29]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [android/build.gradle](android/build.gradle)
- [android/lib/src/main/java/org/vosk/LibVosk.java](android/lib/src/main/java/org/vosk/LibVosk.java)
- [android/lib/src/main/java/org/vosk/Recognizer.java](android/lib/src/main/java/org/vosk/Recognizer.java)
- [csharp/nuget/Vosk.nuspec](csharp/nuget/Vosk.nuspec)
- [java/lib/build.gradle](java/lib/build.gradle)
- [java/lib/src/main/java/org/vosk/LibVosk.java](java/lib/src/main/java/org/vosk/LibVosk.java)
- [java/lib/src/main/java/org/vosk/Recognizer.java](java/lib/src/main/java/org/vosk/Recognizer.java)
- [java/lib/src/test/java/org/vosk/test/DecoderTest.java](java/lib/src/test/java/org/vosk/test/DecoderTest.java)
- [nodejs/.npmignore](nodejs/.npmignore)
- [nodejs/README.md](nodejs/README.md)
- [nodejs/index.js](nodejs/index.js)
- [nodejs/package.json](nodejs/package.json)
- [python/README.md](python/README.md)
- [python/setup.py](python/setup.py)
- [webjs/index.js](webjs/index.js)

</details>



This page provides instructions for installing Vosk across different platforms and programming languages. Vosk offers speech recognition capabilities for multiple programming languages including Python, Java, Node.js, C#, and others. For information about Vosk's architecture and components, see [Architecture](#1.1).

## Installation Overview

The installation process typically involves two main steps:
1. Installing the Vosk library for your programming language of choice.
2. Downloading an appropriate Vosk model for your target language.

### Installation Flow
```mermaid
flowchart TD
    A["Choose Programming Language"] --> B["Install Vosk Library"]
    B --> C["Download Vosk Model"]
    C --> D["Use Vosk in Your Application"]
    
    subgraph "Language Bindings"
        E["Python (pip)"]
        F["Java/Android (Maven)"]
        G["Node.js (npm)"]
        H["C# (.NET NuGet)"]
        I["Other Languages\n(Ruby, Go, etc.)"]
    end
    
    B --- E
    B --- F
    B --- G
    B --- H
    B --- I
```
Sources: [README.md:14-15]()

## Speech Recognition Models

Before using Vosk, you need to download at least one speech recognition model. Models are language-specific and must be downloaded separately.

### Available Models
Vosk provides models for 20+ languages and dialects, including English (variants like Indian English), German, French, Spanish, Portuguese, Chinese, Russian, Turkish, Vietnamese, Italian, Dutch, Catalan, Arabic, Greek, Farsi, Filipino, Ukrainian, Kazakh, Swedish, Japanese, Esperanto, Hindi, Czech, and Polish [README.md:3-8]().

Models are typically small (around 50 MB) and support large vocabulary transcription and speaker identification [README.md:10-12]().

### Downloading Models
Models can be downloaded from the [Vosk website](https://alphacephei.com/vosk/models) and should be extracted to a location accessible by your application.

Sources: [README.md:3-12](), [python/README.md:3-8]()

## Python Installation

Python is the primary interface for Vosk. The package is available through pip and includes pre-built shared libraries for various platforms.

### Installation Steps
```bash
pip install vosk
```

### Python Package Architecture
The Python package uses `cffi` to interface with the native C library. The `setup.py` script dynamically determines the platform to include the correct pre-compiled binaries (`.so`, `.dll`, or `.dyld`) [python/setup.py:56-74]().

```mermaid
classDiagram
    class "vosk-python-package" {
        +Model
        +KaldiRecognizer
        +SpkModel
        +vosk_builder.py
    }
    
    class "Dependencies" {
        cffi >= 1.0
        requests
        tqdm
        srt
        websockets
    }
    
    "vosk-python-package" --> "Dependencies" : requires
    "vosk-python-package" ..> "vosk_builder.py" : uses CFFI
```

### Platform-Specific Wheels
The `bdist_wheel` command is customized to generate OS-dependent tags [python/setup.py:25-41]():
- **Windows**: `win32` or `win_amd64`
- **macOS**: `macosx_10_6_universal2`
- **Linux**: `manylinux2014_aarch64` or `linux_{machine}`

Sources: [python/setup.py:20-41](), [python/setup.py:46-74]()

## Java/Android Installation

### Java Installation
The Java binding uses JNA (Java Native Access) to load the native library. It is available via Maven Central [java/lib/build.gradle:27-28]().

#### Gradle Configuration
Add to your `build.gradle`:
```gradle
dependencies {
    implementation group: 'com.alphacephei', name: 'vosk', version: '0.3.75'
}
```

### Android Installation
For Android, Vosk is distributed as an AAR. The build process uses the `vanniktech.maven.publish` plugin to handle releases [android/build.gradle:8-19]().

```gradle
dependencies {
    implementation 'com.alphacephei:vosk-android:0.3.75'
}
```

### Native Library Loading (JNA)
In Java, `LibVosk.java` handles the extraction and loading of native dependencies, especially on Windows where it must unpack `libwinpthread-1`, `libgcc_s_seh-1`, and `libstdc++-6` to a temporary directory before calling `Native.register` [java/lib/src/main/java/org/vosk/LibVosk.java:22-43]().

Sources: [java/lib/build.gradle:17-28](), [android/build.gradle:12-19](), [java/lib/src/main/java/org/vosk/LibVosk.java:12-43]()

## Node.js Installation

The Node.js binding provides an asynchronous interface using `ffi-napi`.

### Requirements
- Node.js >= 12.x [nodejs/package.json:17-19]()

### Installation
```bash
npm install vosk
```

### Runtime Library Resolution
The Node.js module dynamically resolves the shared object (`soname`) based on `os.platform()` and `os.arch()`, supporting Windows (`libvosk.dll`), macOS (`libvosk.dylib`), and Linux (`libvosk.so` for x86_64 and arm64) [nodejs/index.js:70-84]().

```mermaid
flowchart LR
    subgraph "Node.js Environment"
        index.js["index.js (ffi.Library)"]
    end
    
    subgraph "Native Binaries"
        win["lib/win-x86_64/libvosk.dll"]
        osx["lib/osx-universal/libvosk.dylib"]
        lin["lib/linux-x86_64/libvosk.so"]
    end
    
    index.js -- "os.platform() == 'win32'" --> win
    index.js -- "os.platform() == 'darwin'" --> osx
    index.js -- "os.platform() == 'linux'" --> lin
```

Sources: [nodejs/package.json:1-27](), [nodejs/index.js:70-105]()

## C# Installation

Vosk for C# is distributed as a NuGet package targeting `.net8.0` [csharp/nuget/Vosk.nuspec:25-27]().

### Installation
```bash
dotnet add package Vosk
```

The package includes native library files and uses P/Invoke via `VoskPINVOKE` to bridge to the C engine [csharp/nuget/Vosk.nuspec:29-31]().

Sources: [csharp/nuget/Vosk.nuspec:1-32]()

## Other Language Bindings

### Go Installation
The Go binding uses CGo to link against the Vosk shared library.
```bash
go get github.com/alphacep/vosk-api/go
```

### Ruby Installation
Available as a gem using FFI.
```bash
gem install vosk
```

## Cross-Platform Support

Vosk supports a wide array of architectures and operating systems [README.md:21-22]().

| Platform | Architectures | Shared Library Extension |
|----------|---------------|--------------------------|
| Windows  | x86, x86_64   | `.dll`                   |
| Linux    | x86_64, aarch64, arm | `.so`              |
| macOS    | Universal (Intel/M1) | `.dylib`          |
| Android  | v7a, v8a, x86, x86_64 | `.so` (inside AAR) |

Sources: [python/setup.py:28-40](), [nodejs/index.js:70-84](), [README.md:21-22]()

## Versioning

The current stable version across major bindings is **0.3.75**. Ensure consistency across your stack:
- **Python**: `0.3.75` [python/setup.py:48]()
- **Java/Android**: `0.3.75` [java/lib/build.gradle:19](), [android/build.gradle:13]()
- **Node.js**: `0.3.75` [nodejs/package.json:3]()
- **C#**: `0.3.75` [csharp/nuget/Vosk.nuspec:5]()

Sources: [python/setup.py:48](), [java/lib/build.gradle:19](), [android/build.gradle:13](), [nodejs/package.json:3](), [csharp/nuget/Vosk.nuspec:5]()

---

# Page: Core Components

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

# Page: Model

# Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/model.cc](src/model.cc)
- [src/model.h](src/model.h)
- [src/spk_model.cc](src/spk_model.cc)
- [src/spk_model.h](src/spk_model.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)

</details>



The Model component is the foundational building block of the Vosk speech recognition system. It encapsulates all the static data required for speech recognition, including acoustic models, language models, and associated resources needed to process and decode audio. This page documents the Model's architecture, implementation details, and usage patterns.

For information about Speaker Models used for voice identification, see [Speaker Model](#2.3).

## Overview

The `Model` class provides access to pre-trained acoustic and language models that are essential for speech recognition. These models include neural networks for acoustic modeling, finite state transducers (FST) for decoding, and pronunciation dictionaries.

Title: Model Architecture and Data Flow
```mermaid
graph TD
    subgraph "Model Components"
        acousticModel["Acoustic Model<br>(kaldi::nnet3::AmNnetSimple)"]
        decodingGraph["Decoding Graph<br>(HCLG.fst/HCL.fst+G.fst)"]
        wordSyms["Word Symbols<br>(fst::SymbolTable)"]
        wordBoundary["Word Boundary Info<br>(kaldi::WordBoundaryInfo)"]
        rescoring["Rescoring Models<br>(ConstArpaLm/RNNLM)"]
        featureConf["Feature Extraction<br>(OnlineNnet2FeaturePipelineInfo)"]
    end

    modelDir["Model Directory"] --> acousticModel
    modelDir --> decodingGraph
    modelDir --> wordSyms
    modelDir --> wordBoundary
    modelDir --> rescoring
    modelDir --> featureConf

    subgraph "Model Usage"
        VoskModel["VoskModel C API"]
        PyModel["python/vosk/__init__.py: Model"]
        JvmModel["Java Model Class"]
        Recognizer["src/recognizer.h: Recognizer"]
    end

    acousticModel --> VoskModel
    decodingGraph --> VoskModel
    wordSyms --> VoskModel
    wordBoundary --> VoskModel
    rescoring --> VoskModel
    featureConf --> VoskModel

    VoskModel --> PyModel
    VoskModel --> JvmModel
    VoskModel --> Recognizer
```

Sources: [src/model.h:41-104](), [src/model.cc:19-38](), [src/vosk_api.h:24-27]()

## Model Structure

The `Model` class uses a reference-counted design that allows sharing model data among multiple `Recognizer` instances, optimizing memory usage when performing recognition in parallel.

Title: Code Entities and Relationships
```mermaid
classDiagram
    class Model {
        +Model(model_path)
        +Ref()
        +Unref()
        +FindWord(word)
        -ConfigureV1()
        -ConfigureV2()
        -ReadDataFiles()
        -nnet3_decoding_config_ : LatticeIncrementalDecoderConfig
        -feature_info_ : OnlineNnet2FeaturePipelineInfo
        -trans_model_ : TransitionModel
        -nnet_ : AmNnetSimple
        -word_syms_ : SymbolTable
        -winfo_ : WordBoundaryInfo
        -hclg_fst_ : Fst
        -hcl_fst_ : Fst
        -g_fst_ : Fst
        -const_arpa_ : ConstArpaLm
        -rnnlm : Nnet
    }

    class VoskModel {
        <<C Struct>>
    }

    class PyModel {
        +__init__(model_path, model_name, lang)
        +vosk_model_find_word(word)
        +get_model_path()
        +download_model()
    }

    VoskModel <|-- Model : C API Typecast
    PyModel --> VoskModel : calls vosk_model_new
```

Sources: [src/model.h:41-104](), [python/vosk/__init__.py:50-132](), [src/vosk_api.cc:31-38]()

## Model Data Files

Models in Vosk follow specific directory structures, supporting two layout versions (V1 and V2). The system automatically detects the layout in the `Model` constructor [src/model.cc:121-135]() and configures itself accordingly.

### V1 Model Layout (Legacy)
In V1, files are located directly in the root directory.
*   `final.mdl`: Neural network model [src/model.cc:170]()
*   `HCLG.fst`: Full decoding graph [src/model.cc:171]()
*   `words.txt`: Word symbol table [src/model.cc:175]()
*   `mfcc.conf`: MFCC feature extraction config [src/model.cc:180]()
*   `rescore/G.carpa`: CARPA rescoring model [src/model.cc:177]()

### V2 Model Layout (Recommended)
V2 introduces a subfolder structure for better organization.
*   `am/final.mdl`: Acoustic model [src/model.cc:199]()
*   `conf/model.conf`: Main configuration [src/model.cc:196]()
*   `graph/HCLG.fst`: Decoding graph [src/model.cc:200]()
*   `rnnlm/final.raw`: RNNLM model [src/model.cc:217]()

Sources: [src/model.cc:142-217]()

## Model Loading Process

When a `Model` is created, it goes through the following process:

1.  **Logging**: Sets up a `KaldiLogHandler` to redirect Kaldi internal logs [src/model.cc:114]().
2.  **MKL Setup**: If compiled with MKL, sets threads to 1 for efficiency [src/model.cc:117]().
3.  **Layout Detection**: Checks for existence of `am/final.mdl` or root `final.mdl` [src/model.cc:121-125]().
4.  **Configuration**: Calls `ConfigureV1()` or `ConfigureV2()` to set default decoding parameters like `--max-active=7000` and `--beam=13.0` [src/model.cc:144-158]().
5.  **Data Reading**: `ReadDataFiles()` loads the Nnet3 model, SymbolTables, and FST graphs into memory [src/model.cc:219-359]().

Title: Model Loading Sequence
```mermaid
flowchart TD
    start["Model::Model(path)"] --> detectLayout["Detect Layout"]
    detectLayout -->|"am/final.mdl found"| configV2["Model::ConfigureV2()"]
    detectLayout -->|"final.mdl found"| configV1["Model::ConfigureV1()"]
    
    configV1 --> readData["Model::ReadDataFiles()"]
    configV2 --> readData
    
    readData --> loadNNet["ReadKaldiObject(nnet3_rxfilename_)"]
    loadNNet --> loadGraph["fst::ReadFstKaldiGeneric(hclg_fst_rxfilename_)"]
    loadGraph --> loadSymbols["fst::SymbolTable::ReadText(word_syms_rxfilename_)"]
    loadSymbols --> loadRNNLM["rnnlm_enabled_ = true"]
```

Sources: [src/model.cc:112-359](), [src/model.h:53-54]()

## Reference Counting

The `Model` uses `std::atomic<int> ref_cnt_` to manage its lifecycle [src/model.h:103](). This enables safe sharing between multiple `Recognizer` instances across different threads.

*   **Increment**: `Model::Ref()` uses `std::atomic_fetch_add_explicit` [src/model.cc:361-364]().
*   **Decrement**: `Model::Unref()` uses `std::atomic_fetch_sub_explicit`. If the count reaches 1 (meaning the last reference is being removed), it triggers `delete this` [src/model.cc:366-372]().

The C API `vosk_model_free` simply calls `Unref()` [src/vosk_api.cc:40-46]().

Sources: [src/model.cc:361-372](), [src/vosk_api.cc:40-46](), [src/model.h:103]()

## RNNLM Rescoring

Vosk supports neural network language model (RNNLM) rescoring to improve accuracy. The model looks for files in the `rnnlm/` directory:
*   `rnnlm/word_feats.txt` [src/model.cc:214]()
*   `rnnlm/feat_embedding.final.mat` [src/model.cc:215]()
*   `rnnlm/final.raw` [src/model.cc:217]()

If these files are present, `rnnlm_enabled_` is set to true [src/model.cc:358](), allowing the `Recognizer` to perform a second pass over the lattices using the RNNLM.

Sources: [src/model.cc:214-217](), [src/model.cc:344-359](), [src/model.h:98-101]()

## FindWord Interface

The `FindWord` interface allows users to check if a specific word is present in the model's vocabulary. It queries the internal `word_syms_` (an `fst::SymbolTable`).

```cpp
int Model::FindWord(const char *word)
{
    if (!word_syms_)
        return -1;
    return word_syms_->Find(word);
}
```
*   Returns the word symbol ID (integer) if found.
*   Returns -1 if the word is not in the vocabulary.
*   Note: Word symbol 0 is reserved for `<epsilon>` [src/vosk_api.h:75]().

Sources: [src/model.cc:374-379](), [src/vosk_api.cc:48-51](), [src/vosk_api.h:71-76]()

## Model in Python

The Python `Model` class in `python/vosk/__init__.py` provides high-level management:
1.  **Automated Downloading**: If `model_path` is not provided, it uses `get_model_by_lang(lang)` or `get_model_by_name(model_name)` to find or download the model [python/vosk/__init__.py:51-56]().
2.  **Standard Paths**: It searches in `MODEL_DIRS` including `~/.cache/vosk` and `/usr/share/vosk` [python/vosk/__init__.py:19-20]().
3.  **CFFI Integration**: The constructor calls `_c.vosk_model_new(model_path.encode("utf-8"))` to instantiate the C++ object [python/vosk/__init__.py:53]().

Sources: [python/vosk/__init__.py:50-132]()

## Performance and Threading

*   **Thread Safety**: `Model` contains static data and is thread-safe for concurrent access by multiple `Recognizer` instances [src/vosk_api.h:24-26]().
*   **GPU Initialization**: For models using CUDA, `vosk_gpu_init()` must be called to select the device [src/vosk_api.cc:206-214]().
*   **Memory**: Large models (like `vosk-model-en-us-0.22`) load several hundred megabytes of FST graphs and neural network parameters into RAM.

Sources: [src/vosk_api.h:24-26](), [src/vosk_api.cc:206-214](), [src/model.cc:28-31]()

---

# Page: Recognizer

# Recognizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_ep.py](python/example/test_ep.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/language_model.cc](src/language_model.cc)
- [src/language_model.h](src/language_model.h)
- [src/recognizer.cc](src/recognizer.cc)
- [src/recognizer.h](src/recognizer.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)

</details>



The Recognizer is the core component of the Vosk speech recognition system responsible for processing audio data and generating text transcriptions. It serves as the main interface between audio input and the recognition results, leveraging Kaldi's speech recognition algorithms while providing a simplified API for applications.

For information about the acoustic models used by the recognizer, see [Model](#2.1). For speaker identification capabilities, see [Speaker Model](#2.3). For batch processing of multiple audio files, see [Batch Recognizer](#2.4).

## Overview

The Recognizer component processes audio chunks incrementally, performs speech recognition, and provides both partial and final results in JSON format. It supports features like word timestamps, confidence scores, alternative hypotheses, and endpointing (detecting when a person has finished speaking).

### Recognizer in the Vosk Architecture

```mermaid
graph TD
    subgraph "Input"
        Audio["Audio Input\n(16kHz mono PCM)"]
    end
    
    subgraph "Core Components"
        Model["VoskModel"] --> Recognizer["VoskRecognizer"]
        SpkModel["VoskSpkModel"] -.-> |"optional"| Recognizer
        Grammar["Grammar FST"] -.-> |"optional"| Recognizer
    end
    
    subgraph "Processing"
        Recognizer --> Features["Feature Extraction"]
        Features --> Decoder["Neural Net Decoding"]
        Decoder --> Lattice["Word Lattice"]
    end
    
    subgraph "Output"
        Lattice --> PartialResults["Partial Results"]
        Lattice --> FinalResults["Final Results"]
    end
    
    Audio --> Recognizer
```

Sources: [src/recognizer.h:35-117](), [src/vosk_api.h:35-40](), [python/vosk/__init__.py:151-211]()

## Internal Architecture

The Recognizer integrates several Kaldi components into a streamlined processing pipeline for real-time speech recognition:

```mermaid
flowchart TD
    subgraph "Recognizer Internals"
        Input["Audio Chunks"] --> FeaturePipeline["OnlineNnet2FeaturePipeline"]
        FeaturePipeline --> Silence["OnlineSilenceWeighting"]
        FeaturePipeline --> Decoder["SingleUtteranceNnet3\nIncrementalDecoder"]
        
        Silence --> Decoder
        
        Model["Acoustic Model"] --> Decoder
        Grammar["HCLG or Grammar FST"] --> Decoder
        
        Decoder --> Lattice["Word Lattice"]
        Lattice --> |"Rescoring"| RescoreLattice["Rescored Lattice"]
        RescoreLattice --> |"MBR/N-best"| Results["JSON Results"]
        
        SpkFeature["Speaker Features"] -.-> |"if SpkModel present"| XVector["Speaker Embedding"]
    end
```

Sources: [src/recognizer.cc:15-43](), [src/recognizer.h:80-116]()

## Creating a Recognizer

The Recognizer must be created with a `Model` and sample rate. There are three constructors available:

1. Basic constructor with model and sample rate [src/vosk_api.cc:70-77]()
2. Constructor with model, sample rate, and speaker model [src/vosk_api.cc:79-86]()
3. Constructor with model, sample rate, and grammar [src/vosk_api.cc:88-95]()

### C API

```c
// Basic recognizer
VoskRecognizer *vosk_recognizer_new(VoskModel *model, float sample_rate);

// With speaker recognition
VoskRecognizer *vosk_recognizer_new_spk(VoskModel *model, float sample_rate, VoskSpkModel *spk_model);

// With grammar
VoskRecognizer *vosk_recognizer_new_grm(VoskModel *model, float sample_rate, const char *grammar);
```

Sources: [src/vosk_api.h:93-139](), [src/vosk_api.cc:70-95]()

### Python API

The Python `KaldiRecognizer` class wraps the C API and handles different argument combinations to instantiate the appropriate underlying recognizer.

```python
# Basic usage
recognizer = KaldiRecognizer(model, sample_frequency)

# With speaker model
recognizer = KaldiRecognizer(model, sample_frequency, spk_model)

# With grammar
recognizer = KaldiRecognizer(model, sample_frequency, grammar_str)
```

Sources: [python/vosk/__init__.py:151-163]()

## Configuration Options

The Recognizer provides several configuration methods to customize recognition behavior:

| Method | Purpose | Default |
|--------|---------|---------|
| `SetMaxAlternatives()` | Number of alternative transcriptions to return | 0 (disabled) |
| `SetWords()` | Include word timestamps and confidence scores | False |
| `SetPartialWords()` | Include word details in partial results | False |
| `SetNLSML()` | Use NLSML output format instead of JSON | False |
| `SetEndpointerMode()` | Configure silence detection sensitivity | DEFAULT |
| `SetEndpointerDelays()` | Fine-tune silence detection timing parameters | Model defaults |
| `SetSpkModel()` | Add speaker recognition capability | None |
| `SetGrm()` | Set recognition grammar | None |

Sources: [src/recognizer.cc:203-317](), [src/vosk_api.h:170-244](), [python/vosk/__init__.py:171-193]()

### Endpointer Modes

The Recognizer supports different endpointing sensitivity modes through `EndpointerMode`:

```python
from vosk import EndpointerMode

# Available modes:
# DEFAULT - normal sensitivity
# SHORT - quicker endpoints for short commands
# LONG - more patience for longer utterances
# VERY_LONG - maximum patience for lengthy speech

recognizer.SetEndpointerMode(EndpointerMode.LONG)
```

Sources: [python/vosk/__init__.py:145-149](), [src/vosk_api.h:222-234](), [python/example/test_ep.py:25]()

## Processing Audio

The Recognizer processes audio in chunks through the `AcceptWaveform` method. The audio must be mono PCM format (usually 16 kHz). 

```mermaid
sequenceDiagram
    participant App as Application
    participant Rec as Recognizer
    
    App->>Rec: Create(model, 16000)
    Note over App,Rec: Configuration (SetWords, etc.)
    
    loop Until End of Audio
        App->>Rec: AcceptWaveform(audio_chunk)
        Note over Rec: Process features
        Note over Rec: Update decoder state
        Note over Rec: Check for endpoint
        
        alt Endpoint Detected
            Rec-->>App: return true
            App->>Rec: Result()
            Rec-->>App: Final JSON for segment
        else No Endpoint Yet
            Rec-->>App: return false
            App->>Rec: PartialResult()
            Rec-->>App: Interim JSON
        end
    end
    
    App->>Rec: FinalResult()
    Note over Rec: Process remaining audio
    Rec-->>App: Final JSON
```

Sources: [src/recognizer.cc:392-418](), [python/example/test_ep.py:27-36]()

### AcceptWaveform Method

The `AcceptWaveform` method performs the following sequence:
1. Feeds audio data into `feature_pipeline_` [src/recognizer.cc:394-400]().
2. Updates `silence_weighting_` based on the decoder's traceback [src/recognizer.cc:192-201]().
3. Advances the `decoder_` with the new features [src/recognizer.cc:402-404]().
4. Evaluates if an endpoint is reached using `kaldi::EndpointDetected` [src/recognizer.cc:406-412]().

Multiple overloaded versions accept different audio data types:
- `AcceptWaveform(const char *data, int length)` [src/vosk_api.cc:149-156]()
- `AcceptWaveform(const short *data, int length)` [src/vosk_api.cc:158-165]()
- `AcceptWaveform(const float *data, int length)` [src/vosk_api.cc:167-174]()

Sources: [src/recognizer.cc:365-418](), [src/vosk_api.h:245-264]()

## Multi-stage Rescoring

Vosk supports advanced rescoring to improve accuracy by using larger language models on the generated word lattices.

### CARPA and RNNLM Rescoring
If the model includes a Constant ARPA (`const_arpa_`) or RNNLM (`rnnlm_`), the recognizer initializes rescoring in `InitRescoring()` [src/recognizer.cc:133-152]().
- **CARPA**: Uses `kaldi::ConstArpaLmDeterministicFst` to add higher-order n-gram probabilities [src/recognizer.cc:142]().
- **RNNLM**: If `rnnlm_enabled_` is true, it uses `kaldi::rnnlm::KaldiRnnlmDeterministicFst` to rescore the lattice with a neural language model [src/recognizer.cc:144-150]().

Sources: [src/recognizer.cc:133-152](), [src/recognizer.h:93-101]()

## Result Formats and MBR Decoding

Results are generated from the final lattice using different strategies depending on the configuration.

- **MBR Decoding**: By default, `MbrResult` uses Minimum Bayes Risk decoding to find the best word sequence [src/recognizer.h:76]().
- **N-Best**: If `max_alternatives_ > 0`, `NbestResult` generates multiple hypotheses [src/recognizer.h:77]().
- **NLSML**: If enabled via `SetNLSML(true)`, results are formatted in Natural Language Semantic Markup Language [src/recognizer.h:78]().

### JSON Output
Results include word timestamps and confidence if `SetWords(true)` is called [src/vosk_api.h:176-189]().

```json
{
  "text": "hello world",
  "result": [
    { "word": "hello", "start": 1.35, "end": 1.87, "conf": 0.97 },
    { "word": "world", "start": 1.89, "end": 2.35, "conf": 0.91 }
  ]
}
```

Sources: [src/recognizer.cc:774-913](), [src/vosk_api.h:267-306](), [python/vosk/__init__.py:201-208]()

## Speaker Recognition Integration

When initialized with a `SpkModel`, the recognizer extracts speaker x-vectors.
1. It creates an `OnlineMfcc` feature pipeline for the speaker model [src/recognizer.cc:96]().
2. During result generation, `GetSpkVector` computes the embedding from the audio corresponding to the recognized speech [src/recognizer.h:72]().

The embedding is returned in the JSON result under the `spk` key [src/vosk_api.h:320-330]().

Sources: [src/recognizer.cc:74-100](), [src/recognizer.cc:565-573]()

## Grammar-Based Recognition

The Recognizer supports dynamic grammar via `SetGrm` or the grammar constructor.
- It uses `LanguageModelEstimator` to build a small language model from the provided JSON list of phrases [src/language_model.cc:139-146]().
- This is converted to a `g_fst_` which is composed with the model's `hcl_fst_` to create a new decoding graph [src/recognizer.cc:319-362]().

Sources: [src/recognizer.cc:319-362](), [src/vosk_api.h:120-139](), [src/language_model.cc:27-64]()

## State Machine and Lifecycle

The Recognizer follows a strict state machine defined by `RecognizerState` [src/recognizer.h:36-41]().

```mermaid
statechart-v2
    [*] --> RECOGNIZER_INITIALIZED: vosk_recognizer_new
    RECOGNIZER_INITIALIZED --> RECOGNIZER_RUNNING: AcceptWaveform
    RECOGNIZER_RUNNING --> RECOGNIZER_RUNNING: AcceptWaveform (no endpoint)
    RECOGNIZER_RUNNING --> RECOGNIZER_ENDPOINT: AcceptWaveform (endpoint detected)
    RECOGNIZER_ENDPOINT --> RECOGNIZER_RUNNING: AcceptWaveform (new segment)
    RECOGNIZER_RUNNING --> RECOGNIZER_FINALIZED: FinalResult
    RECOGNIZER_ENDPOINT --> RECOGNIZER_FINALIZED: FinalResult
    RECOGNIZER_FINALIZED --> RECOGNIZER_INITIALIZED: Reset / CleanUp
    RECOGNIZER_FINALIZED --> [*]: vosk_recognizer_free
```

### Resource Management
To prevent memory leaks during long-running sessions, the recognizer calls `CleanUp()` which resets the `feature_pipeline_` and `decoder_` if more than 10 minutes of audio (approx. 20,000 frames) have been processed [src/recognizer.cc:168-182]().

Sources: [src/recognizer.h:36-41](), [src/recognizer.cc:122-131](), [src/recognizer.cc:154-190]()

---

# Page: Speaker Model

# Speaker Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_ep.py](python/example/test_ep.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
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



The Speaker Model component in Vosk provides speaker identification and verification capabilities, allowing applications to recognize who is speaking in addition to what is being said. This page documents the speaker identification functionality, its underlying x-vector architecture, and how it integrates with the core `Recognizer` class.

## Overview

The Speaker Model component extracts speaker-specific features from audio using **x-vector** embeddings. These embeddings are fixed-dimensional mathematical representations of a speaker's voice characteristics. Unlike i-vectors, x-vectors are typically extracted using deep neural networks (DNN) and have shown superior performance in speaker recognition tasks.

```mermaid
flowchart TB
    subgraph "Speaker Recognition Pipeline"
        SpkModel["SpkModel (Data)"]
        Extractor["OnlineMfcc (Feature Extraction)"]
        NNet["speaker_nnet (Neural Network)"]
        XVector["X-Vector Generation & Normalization"]
        Compare["Speaker Comparison (Client Side)"]
    end

    Audio["Audio Input"] --> Recognizer["Recognizer"]
    Recognizer -- "Raw Audio" --> Extractor
    SpkModel -- "Model Params" --> NNet
    SpkModel -- "Transforms" --> XVector
    Extractor -- "MFCC Features" --> NNet
    NNet -- "Raw Embeddings" --> XVector
    XVector -- "Normalized X-vector" --> Result["JSON Recognition Results"]
    XVector -- "Speaker Vectors" --> Compare
    Reference["Reference X-vector"] --> Compare
    Compare -- "Cosine Distance" --> Decision["Speaker ID/Verification"]
```

Sources: [src/spk_model.h:27-45](), [src/recognizer.h:89-91](), [src/recognizer.cc:96-98]()

## Core Components

The speaker identification system consists of the `SpkModel` class for data management and logic within `Recognizer` for extraction during the decoding process.

### SpkModel Class
The `SpkModel` class [src/spk_model.h:27-45]() encapsulates the neural network and associated transformation parameters. It is reference-counted to allow sharing across multiple recognizers [src/spk_model.cc:34-45]().

### Recognizer Integration
The `Recognizer` class holds an optional pointer to a `SpkModel`. If present, it initializes an `OnlineMfcc` feature pipeline specifically for speaker recognition [src/recognizer.cc:96]().

```mermaid
classDiagram
    class SpkModel {
        +kaldi::nnet3::Nnet speaker_nnet
        +kaldi::Vector mean
        +kaldi::Matrix transform
        +MfccOptions spkvector_mfcc_opts
        +SpkModel(model_path)
        +Ref()
        +Unref()
    }
    
    class Recognizer {
        -SpkModel* spk_model_
        -OnlineBaseFeature* spk_feature_
        +Recognizer(Model*, float, SpkModel*)
        +SetSpkModel(SpkModel*)
        -GetSpkVector(Vector& out_xvector, int* frames)
    }
    
    SpkModel "1" <-- Recognizer : references
```

Sources: [src/spk_model.h:27-45](), [src/recognizer.h:89-91](), [src/vosk_api.cc:79-86]()

## Speaker Model Data Layout

A speaker model is loaded from a directory containing specific Kaldi files. The `SpkModel` constructor [src/spk_model.cc:17-32]() reads the following:

| File | Entity | Purpose |
| :--- | :--- | :--- |
| `mfcc.conf` | `spkvector_mfcc_opts` | MFCC extraction parameters (e.g., sample rate, window size). |
| `final.ext.raw` | `speaker_nnet` | The pre-trained DNN for extracting embeddings. |
| `mean.vec` | `mean` | Global mean vector used for centering raw embeddings. |
| `transform.mat` | `transform` | Linear Transform/LDA matrix for dimensionality reduction/projection. |

Sources: [src/spk_model.cc:17-32]()

## X-Vector Extraction Process

When audio is processed via `AcceptWaveform`, the `Recognizer` feeds data into the `spk_feature_` pipeline [src/recognizer.cc:245-251](). The extraction of the x-vector occurs when a result is requested.

### Extraction Logic
The `Recognizer::GetSpkVector` function (not shown in snippet but referenced by result generation) handles the following steps:
1. **MFCC Extraction**: Computes features from the raw audio buffer using `spk_feature_`.
2. **DNN Forward Pass**: Passes features through `speaker_nnet`.
3. **Normalization**: The resulting vector is centered using the `mean` vector and projected via the `transform` matrix [src/spk_model.cc:28-29]().
4. **Length Normalization**: The vector is normalized to unit length to allow for cosine similarity comparison.

Sources: [src/recognizer.cc:183-186](), [src/spk_model.cc:23-29]()

## API Usage

### C API
The C interface provides functions to manage the lifecycle of the speaker model and link it to a recognizer.

*   **Creation**: `vosk_spk_model_new(path)` [src/vosk_api.cc:53-60]().
*   **Linking**: `vosk_recognizer_new_spk(model, sample_rate, spk_model)` [src/vosk_api.cc:79-86]() or `vosk_recognizer_set_spk_model(recognizer, spk_model)` [src/vosk_api.cc:117-123]().
*   **Cleanup**: `vosk_spk_model_free(spk_model)` [src/vosk_api.cc:62-68]().

### Python API
The Python binding wraps these calls in the `SpkModel` class [python/vosk/__init__.py:134-143]().

```python
from vosk import Model, KaldiRecognizer, SpkModel

model = Model("model-path")
spk_model = SpkModel("spk-model-path")

# Initialize recognizer with speaker identification
rec = KaldiRecognizer(model, 16000, spk_model)
```

Sources: [python/vosk/__init__.py:134-143](), [python/vosk/__init__.py:156-158]()

## Results and Data Format

When a `SpkModel` is attached, the JSON output from `Result()` and `FinalResult()` includes a `spk` field containing the x-vector and a `spk_frames` field indicating the amount of speech used for the estimate.

### JSON Output Example
```json
{
  "text": "hello world",
  "spk": [0.12, -0.05, 0.88, ...],
  "spk_frames": 150
}
```

The `spk` vector is typically a 128-dimensional array of floats. For speaker verification, users should calculate the **Cosine Similarity** between two x-vectors:
$$ \text{score} = \frac{A \cdot B}{\|A\| \|B\|} $$
Since Vosk x-vectors are length-normalized, this simplifies to the dot product of the two vectors.

Sources: [src/vosk_api.h:35-40](), [python/vosk/__init__.py:156-162]()

## Memory Management

`SpkModel` uses an atomic reference counter (`ref_cnt_`) [src/spk_model.h:44]().
*   `Ref()` increments the counter [src/spk_model.cc:34-37]().
*   `Unref()` decrements the counter and deletes the object when it reaches zero [src/spk_model.cc:39-45]().
*   The `Recognizer` calls `Ref()` on the speaker model in its constructor and `Unref()` in its destructor [src/recognizer.cc:77, 119]().

Sources: [src/spk_model.h:44](), [src/spk_model.cc:34-45](), [src/recognizer.cc:74-120]()

---

# Page: Batch Recognizer

# Batch Recognizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_alternatives.py](python/example/test_alternatives.py)
- [python/example/test_gpu_batch.py](python/example/test_gpu_batch.py)
- [python/example/test_nlsml.py](python/example/test_nlsml.py)
- [python/test/transcribe_scp.py](python/test/transcribe_scp.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/batch_model.cc](src/batch_model.cc)
- [src/batch_model.h](src/batch_model.h)
- [src/batch_recognizer.cc](src/batch_recognizer.cc)
- [src/batch_recognizer.h](src/batch_recognizer.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)

</details>



The Batch Recognizer is a high-performance component within the Vosk speech recognition toolkit designed for efficient processing of multiple audio files or streams using GPU/CUDA acceleration. Unlike the standard [Recognizer](#2.2) which typically operates in a sequential, low-latency mode on the CPU, the Batch Recognizer leverages Kaldi's `CudaOnlinePipeline` to achieve high-throughput parallel transcription.

## Purpose and Functionality

The Batch Recognizer is specifically architected to handle large-scale transcription tasks by batching audio data across multiple concurrent streams. It utilizes the `BatchModel` to manage shared GPU resources and neural network parameters.

Key use cases include:
- High-throughput offline transcription of large audio archives. [python/example/test_gpu_batch.py:15-61]()
- Parallel processing of multiple real-time streams on a single GPU server. [src/batch_model.cc:70-71]()
- Scenarios where maximizing transcription speed (xRT) is more critical than per-stream latency. [python/example/test_gpu_batch.py:57-61]()

Sources: [src/vosk_api.h:46-53](), [src/batch_recognizer.h:28-38](), [src/batch_model.h:43-50]()

## Architecture Overview

The system bridges the high-level C/Python API with the low-level Kaldi CUDA decoding pipeline.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Audio Files / Streams"]
        Text["JSON / NLSML Results"]
    end

    subgraph "Code Entity Space (C++/CUDA)"
        BR["BatchRecognizer (batch_recognizer.cc)"]
        BM["BatchModel (batch_model.cc)"]
        DB["CudaOnlinePipelineDynamicBatcher"]
        CP["BatchedThreadedNnet3CudaOnlinePipeline"]
        RS["LinearResample"]
    end
    
    User -->|AcceptWaveform| BR
    BR -->|Resample to 16kHz| RS
    BR -->|Push Chunks| DB
    
    BM -->|Initializes| CP
    BM -->|Initializes| DB
    
    DB -->|Batch Chunks| CP
    CP -->|CUDA Kernel Execution| GPU["GPU (CUDA)"]
    CP -->|Lattice Callback| BR
    BR -->|PushLattice| Text
```

Sources: [src/batch_recognizer.cc:21-30](), [src/batch_recognizer.cc:164-171](), [src/batch_model.cc:104-110](), [src/vosk_api.cc:246-267]()

## Core Components

### BatchModel
The `BatchModel` class handles the heavy lifting of loading the neural network and HCLG decoding graph into GPU memory. It initializes the `BatchedThreadedNnet3CudaOnlinePipeline`, which manages the underlying CUDA kernels and thread pools.

- **Model Configuration**: It reads `model.conf` and `mfcc.conf` from the model directory. [src/batch_model.cc:28-76]()
- **Resource Management**: It manages the `CudaOnlinePipelineDynamicBatcher`, which aggregates audio chunks from different `BatchRecognizer` instances into optimal batch sizes for the GPU. [src/batch_model.cc:108-110]()
- **Thread Safety**: It provides a `WaitForCompletion()` method to synchronize asynchronous GPU processing. [src/batch_model.cc:132-135]()

Sources: [src/batch_model.h:43-69](), [src/batch_model.cc:23-114]()

### BatchRecognizer
Each `BatchRecognizer` instance represents a single logical audio stream. It maintains its own resampler, buffer, and result queue.

- **Resampling**: Automatically resamples input audio to 16kHz using `LinearResample`. [src/batch_recognizer.cc:27-30]()
- **Data Flow**: Audio passed to `AcceptWaveform` is buffered and then pushed as chunks of size `samples_per_chunk_` to the `BatchModel`'s dynamic batcher. [src/batch_recognizer.cc:164-171]()
- **Result Processing**: It implements a lattice callback that receives `CompactLattice` results from the GPU pipeline, performs word alignment, and generates JSON or NLSML output. [src/batch_recognizer.cc:138-150]()

Sources: [src/batch_recognizer.h:28-53](), [src/batch_recognizer.cc:115-181]()

## Implementation Details

### Asynchronous Processing Pipeline
The Batch Recognizer operates asynchronously. When audio is submitted, it is not immediately processed. Instead, it enters a pipeline:

1. **Submission**: `AcceptWaveform` pushes audio into a local `buffer_`. [src/batch_recognizer.cc:161-162]()
2. **Chunking**: When the buffer exceeds `samples_per_chunk_`, chunks are pushed to `dynamic_batcher_->Push()`. [src/batch_recognizer.cc:166-168]()
3. **Execution**: The batcher waits for enough chunks from various recognizers or a timeout before launching a GPU task. [src/batch_model.cc:108-110]()
4. **Retrieval**: The user calls `model.Wait()` (or `vosk_batch_model_wait`) to ensure the GPU has finished, then retrieves results via `FrontResult()`. [src/vosk_api.cc:239-244](), [src/batch_recognizer.cc:183-189]()

### Data Association Mapping

```mermaid
classDiagram
    class VoskBatchModel {
        <<C API Struct>>
        +vosk_batch_model_new()
        +vosk_batch_model_wait()
    }
    class BatchModel {
        <<C++ Class>>
        -CudaOnlinePipelineDynamicBatcher* dynamic_batcher_
        -BatchedThreadedNnet3CudaOnlinePipeline* cuda_pipeline_
        +GetID()
    }
    class BatchRecognizer {
        <<C++ Class>>
        -uint64_t id_
        -queue~string~ results_
        +AcceptWaveform()
        +PushLattice()
    }
    VoskBatchModel ..> BatchModel : Opaque Pointer
    BatchRecognizer --> BatchModel : References
    BatchModel --> BatchRecognizer : Correlation via ID
```

Sources: [src/vosk_api.h:46-53](), [src/batch_model.h:43-71](), [src/batch_recognizer.h:28-53]()

## Result Formats

### JSON Result
The standard output provides detailed word-level timing and confidence.
- **text**: The full transcript. [src/batch_recognizer.cc:101]()
- **result**: An array of word objects containing `word`, `start`, `end`, and `conf`. [src/batch_recognizer.cc:87-94]()

### NLSML Result
Enabled via `SetNLSML(true)`, this provides an XML-based result format suitable for telephony and enterprise standards. [src/batch_recognizer.cc:58-81]()

Sources: [src/batch_recognizer.cc:43-107](), [src/vosk_api.h:269-274]()

## GPU Acceleration and CUDA

To use the Batch Recognizer, the library must be compiled with `HAVE_CUDA=1`. [src/Makefile:93-105]()

- **Initialization**: `vosk_gpu_init()` must be called once to select the GPU device and allow multithreading. [src/vosk_api.cc:206-214]()
- **Thread Initialization**: Each worker thread interacting with the GPU should call `vosk_gpu_thread_init()`. [src/vosk_api.cc:216-221]()
- **Dynamic Batching**: The system defaults to a `max_batch_size` of 32 and supports up to 600 concurrent channels. [src/batch_model.cc:70-71]()

Sources: [src/vosk_api.cc:206-221](), [src/batch_model.cc:69-73](), [src/Makefile:93-105]()

## Performance Considerations

| Factor | Impact on Batch Recognizer |
| :--- | :--- |
| **Sample Rate** | Input is resampled to 16kHz; providing 16kHz audio directly reduces CPU overhead. [src/batch_recognizer.cc:27-30]() |
| **Batch Size** | Larger batches (up to `max_batch_size`) increase GPU utilization and throughput. [src/batch_model.cc:70]() |
| **Chunk Size** | Determined by `frames_per_chunk`; affects the granularity of GPU task scheduling. [src/batch_model.cc:102]() |
| **Concurrency** | The `dynamic_batcher_` allows hundreds of `BatchRecognizer` instances to share one GPU. [src/batch_model.cc:71]() |

Sources: [src/batch_model.cc:69-112](), [src/batch_recognizer.cc:27-30]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [android/lib/src/main/java/org/vosk/LibVosk.java](android/lib/src/main/java/org/vosk/LibVosk.java)
- [android/lib/src/main/java/org/vosk/Recognizer.java](android/lib/src/main/java/org/vosk/Recognizer.java)
- [csharp/nuget/Vosk.nuspec](csharp/nuget/Vosk.nuspec)
- [java/lib/build.gradle](java/lib/build.gradle)
- [java/lib/src/main/java/org/vosk/LibVosk.java](java/lib/src/main/java/org/vosk/LibVosk.java)
- [java/lib/src/main/java/org/vosk/Recognizer.java](java/lib/src/main/java/org/vosk/Recognizer.java)
- [java/lib/src/test/java/org/vosk/test/DecoderTest.java](java/lib/src/test/java/org/vosk/test/DecoderTest.java)
- [nodejs/.npmignore](nodejs/.npmignore)
- [nodejs/README.md](nodejs/README.md)
- [nodejs/index.js](nodejs/index.js)
- [nodejs/package.json](nodejs/package.json)
- [python/README.md](python/README.md)
- [webjs/index.js](webjs/index.js)

</details>



## Overview and Purpose

This page documents the language bindings available in the Vosk API speech recognition toolkit. Language bindings are interfaces that allow Vosk's core C/C++ functionality to be accessed from various programming languages without requiring users to interact with the C/C++ code directly.

Vosk provides official bindings for multiple programming languages, enabling developers to use the speech recognition capabilities in their preferred development environment. For information about the core components that these bindings wrap, see [Core Components](#2).

Sources: [README.md:13-15]()

## Architecture of Language Bindings

The language bindings in Vosk follow a consistent architecture pattern where all language-specific implementations wrap a common C API defined in `vosk_api.h`. This design ensures uniform functionality across all supported programming languages while allowing idiomatic usage in each language.

```mermaid
flowchart TD
    subgraph "Native Core (C++)"
        NativeLib["libvosk (C++ Engine)"]
        Kaldi["Kaldi Framework"]
        Models["Acoustic Models"]
    end
    
    subgraph "C API Layer"
        CAPI["vosk_api.h (C Interface)"]
    end
    
    subgraph "Language Bindings (FFI/JNA/CGo)"
        Python["Python (CFFI)"]
        Java["Java/Android (JNA)"]
        NodeJS["Node.js (ffi-napi)"]
        CSharp["C# (P/Invoke)"]
        Go["Go (CGo)"]
        Rust["Rust (FFI)"]
    end
    
    NativeLib --> CAPI
    Kaldi --> NativeLib
    Models --> NativeLib
    
    CAPI --> Python
    CAPI --> Java
    CAPI --> NodeJS
    CAPI --> CSharp
    CAPI --> Go
    CAPI --> Rust
```

Sources: [README.md:13-15](), [nodejs/index.js:86-105](), [java/lib/src/main/java/org/vosk/LibVosk.java:45-95]()

## Common API Structure

All language bindings expose a similar API structure, wrapping the native `vosk_` functions into high-level classes. The common core classes and methods are described below:

```mermaid
classDiagram
    class LibVosk_Native {
        <<C Interface>>
        +vosk_model_new(path)
        +vosk_recognizer_new(model, rate)
        +vosk_recognizer_accept_waveform(rec, data, len)
        +vosk_recognizer_result(rec)
        +vosk_spk_model_new(path)
    }
    
    class Model {
        +handle/pointer
        +free()
    }
    
    class Recognizer {
        +acceptWaveform(data)
        +getResult()
        +getPartialResult()
        +getFinalResult()
    }
    
    LibVosk_Native ..> Model : creates
    LibVosk_Native ..> Recognizer : creates
    Recognizer --> Model : requires
```

Sources: [java/lib/src/main/java/org/vosk/LibVosk.java:45-95](), [nodejs/index.js:86-105](), [java/lib/src/main/java/org/vosk/Recognizer.java:18-24]()

## Available Language Bindings

Vosk provides bindings for the following programming languages:

| Language | Package Name | Version | Package Format | Dependencies |
|----------|--------------|---------|----------------|--------------|
| [Python API](#3.1) | `vosk` | 0.3.75 | PyPI wheel | `cffi` |
| [Java/Android API](#3.2) | `com.alphacephei:vosk` | 0.3.75 | Maven/Gradle | `JNA 5.18.1` |
| [Node.js API](#3.3) | `vosk` | 0.3.75 | npm | `ffi-napi`, `ref-napi` |
| [C# API](#3.4) | `Vosk` | 0.3.75 | NuGet | `.net8.0` |
| [Go API](#3.5) | `vosk-api/go` | - | go get | `CGo` |
| [Other Language Bindings](#3.6) | `vosk` | - | RubyGem, Rust, etc | - |

Sources: [java/lib/build.gradle:17-28](), [nodejs/package.json:2-26](), [csharp/nuget/Vosk.nuspec:4-27]()

## Python API
The Python binding uses `CFFI` to load the native library. It includes a high-level `KaldiRecognizer` and `Model` class. It also provides a CLI tool for transcription.
For details, see [Python API](#3.1).

Sources: [python/README.md:1-25]()

## Java/Android API
The Java binding uses `JNA` (`net.java.dev.jna`). On Windows, it includes logic in `LibVosk.java` to extract dependent DLLs like `libwinpthread-1` and `libstdc++-6` to a temporary directory before loading `libvosk`.
For details, see [Java/Android API](#3.2).

Sources: [java/lib/src/main/java/org/vosk/LibVosk.java:12-43](), [java/lib/build.gradle:28]()

## Node.js API
The Node.js interface relies on `ffi-napi` and `ref-napi`. It dynamically resolves the shared object name (`soname`) based on `os.platform()` and `os.arch()`, supporting Windows (`libvosk.dll`), macOS (`libvosk.dylib`), and Linux (`libvosk.so` for x86_64 and arm64).
For details, see [Node.js API](#3.3).

Sources: [nodejs/index.js:70-84](), [nodejs/package.json:20-26]()

## C# API
The C# binding is delivered via NuGet and uses P/Invoke via `VoskPINVOKE`. It targets `.net8.0` and includes MSBuild targets to ensure the native libraries are copied to the output directory.
For details, see [C# API](#3.4).

Sources: [csharp/nuget/Vosk.nuspec:25-32]()

## Go API
The Go binding uses `CGo` to interface with the C header. It provides wrappers for `VoskModel`, `VoskSpkModel`, and `VoskRecognizer`.
For details, see [Go API](#3.5).

Sources: [README.md:14-15]()

## Other Language Bindings
Vosk also supports Ruby (FFI-based), Rust, and iOS (Swift/Objective-C). These follow the same pattern of wrapping the `vosk_api.h` functions.
For details, see [Other Language Bindings](#3.6).

Sources: [README.md:14-15]()

## Usage Pattern

The basic pattern for using Vosk in any language binding follows this general flow:

```mermaid
sequenceDiagram
    participant App as Application
    participant Model as Vosk Model
    participant Rec as Recognizer
    
    App->>Model: new Model(path)
    Model-->>App: Handle
    App->>Rec: new Recognizer(model, sampleRate)
    loop Audio Data
        App->>Rec: acceptWaveform(bytes)
        alt is_silence
            Rec-->>App: getResult() (JSON)
        else processing
            Rec-->>App: getPartialResult() (JSON)
        end
    end
    App->>Rec: getFinalResult()
```

Sources: [java/lib/src/test/java/org/vosk/test/DecoderTest.java:29-48](), [nodejs/index.js:126-148]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/build.gradle](android/build.gradle)
- [python/setup.py](python/setup.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [python/vosk_builder.py](python/vosk_builder.py)
- [src/Makefile](src/Makefile)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)

</details>



The Python API for Vosk provides a simple yet powerful interface to perform offline speech recognition in Python applications. This page documents the Python interface, covering the core classes, their interactions with the underlying C library, and common usage patterns.

## Architecture Overview

The Python API wraps the native Vosk C/C++ library through **CFFI** (C Foreign Function Interface). The `vosk_builder.py` script uses the C preprocessor to parse `src/vosk_api.h` and generate the `vosk_cffi` module, which provides the low-level bridge to the shared library (`.so`, `.dll`, or `.dyld`).

### Data Flow and Bridge

```mermaid
graph TD
    subgraph "Python API Layer (vosk/__init__.py)"
        PyModel["Model"]
        PyRecognizer["KaldiRecognizer"]
        PySpkModel["SpkModel"]
        PyBatchModel["BatchModel"]
        PyBatchRec["BatchRecognizer"]
    end

    subgraph "CFFI Bridge (vosk_builder.py)"
        CFFI["vosk_cffi (_ffi)"]
        DLL["_c = open_dll()"]
    end

    subgraph "Native Library (libvosk)"
        VAPI["vosk_api.cc / vosk_api.h"]
        VModel["Model (C++)"]
        VRec["Recognizer (C++)"]
    end

    PyModel -- "vosk_model_new" --> CFFI
    PyRecognizer -- "vosk_recognizer_accept_waveform" --> CFFI
    CFFI -- "dlopen" --> DLL
    DLL --> VAPI
    VAPI --> VModel
    VAPI --> VRec
```

Sources:
- [python/vosk/__init__.py:13-37]()
- [python/vosk_builder.py:6-11]()
- [src/vosk_api.h:24-53]()

## Library Loading and Platform Resolution

Vosk uses a custom `open_dll()` function to resolve and load the correct native library based on the operating system. It handles environment variables and platform-specific paths to ensure the `libvosk` binary is accessible to the CFFI `dlopen` call.

| Platform | Library File | Logic |
| :--- | :--- | :--- |
| **Windows** | `libvosk.dll` | Adds `dlldir` to `PATH` and calls `os.add_dll_directory` if available. |
| **Linux** | `libvosk.so` | Loads from the package directory using `_ffi.dlopen`. |
| **macOS** | `libvosk.dyld` | Loads from the package directory using `_ffi.dlopen`. |

Sources:
- [python/vosk/__init__.py:22-37]()
- [python/setup.py:25-41]()

## Class Hierarchy

The Python classes act as thin wrappers around C pointers (`self._handle`), managing the lifecycle of native objects via `__del__` to ensure memory is freed in the C++ layer.

```mermaid
classDiagram
    class Model {
        +__init__(model_path, model_name, lang)
        +vosk_model_find_word(word)
        +get_model_path(model_name, lang)
        +download_model(model_name)
    }

    class KaldiRecognizer {
        +__init__(model, sample_rate, [spk_model|grammar])
        +AcceptWaveform(data) bool
        +Result() str
        +PartialResult() str
        +FinalResult() str
        +SetWords(bool)
        +SetEndpointerMode(EndpointerMode)
        +SrtResult(stream)
    }

    class SpkModel {
        +__init__(model_path)
    }

    class BatchModel {
        +__init__(model_path)
        +WaitForCompletion()
    }

    class Processor {
        +__init__(model, name)
        +FinalResult()
    }

    Model "1" --* "many" KaldiRecognizer : provides HCLG/GMM
    SpkModel "0..1" --* "1" KaldiRecognizer : optional x-vector extraction
    BatchModel "1" --* "many" BatchRecognizer : GPU context
```

Sources:
- [python/vosk/__init__.py:50-63]()
- [python/vosk/__init__.py:134-143]()
- [python/vosk/__init__.py:151-238]()
- [python/vosk/__init__.py:251-289]()

## Core Components

### Model Loading and Management
The `Model` class handles the location and loading of acoustic models. It searches in `MODEL_DIRS` (e.g., `/usr/share/vosk`, `~/.cache/vosk`) and can automatically download models from `https://alphacephei.com/vosk/models/` if a language code or name is provided but not found locally.

- **Initialization**: `vosk_model_new` is called to instantiate the C++ `Model` object [python/vosk/__init__.py:53-56]().
- **Word Lookup**: `vosk_model_find_word` checks if a specific string exists in the model's finite state transducer (FST) [python/vosk/__init__.py:64-65]().

Sources:
- [python/vosk/__init__.py:17-20]()
- [python/vosk/__init__.py:50-132]()
- [src/vosk_api.cc:31-38]()

### KaldiRecognizer
The primary interface for speech-to-text. It supports three initialization patterns:
1. **Basic**: `Model` + `sample_rate`.
2. **Speaker ID**: `Model` + `sample_rate` + `SpkModel` [python/vosk/__init__.py:156-158]().
3. **Grammar-based**: `Model` + `sample_rate` + `grammar` (JSON string array) [python/vosk/__init__.py:159-161]().

Key methods:
- `AcceptWaveform(data)`: Feeds raw PCM audio (bytes) into the engine. Returns `True` if a silence/endpoint is detected [python/vosk/__init__.py:195-200]().
- `Result()`: Returns a JSON string containing the full transcription and metadata for a completed segment [python/vosk/__init__.py:202-203]().
- `SrtResult(stream)`: A utility that iterates through a stream to produce SubRip Subtitle format [python/vosk/__init__.py:213-238]().

Sources:
- [python/vosk/__init__.py:151-238]()
- [src/vosk_api.cc:70-95]()

### Batch Processing (GPU)
For high-throughput scenarios, `BatchModel` and `BatchRecognizer` utilize the `kaldi-cudadecoder` implementation.
- `BatchModel` is created via `vosk_batch_model_new` [python/vosk/__init__.py:253]().
- `BatchRecognizer` accepts waveforms asynchronously, allowing the GPU to process multiple streams in parallel [python/vosk/__init__.py:265-289]().

Sources:
- [python/vosk/__init__.py:251-289]()
- [src/vosk_api.cc:223-261]()

## Result Formats

Vosk returns results as JSON strings. The structure varies based on the configuration (e.g., `SetWords`, `SetMaxAlternatives`).

| Feature | JSON Key | Source |
| :--- | :--- | :--- |
| **Partial Result** | `"partial"` | [src/vosk_api.h:207]() |
| **Final Text** | `"text"` | [src/vosk_api.h:199]() |
| **Word Timestamps** | `"result": [{"start":..., "end":..., "word":...}]` | [src/vosk_api.h:176-187]() |
| **Speaker Vector** | `"spk": [float, ...]` | [src/vosk_api.h:225]() |
| **Alternatives** | `"alternatives": [...]` | [src/vosk_api.h:160-170]() |

## Build and Setup
The `python/setup.py` script manages the distribution of the Python package. It:
1. Detects the build environment (OS, Architecture) to tag wheels correctly (e.g., `manylinux2014_aarch64`, `win_amd64`) [python/setup.py:25-41]().
2. Copies pre-compiled libraries from the `src/` directory into the `vosk/` package folder [python/setup.py:15-17]().
3. Registers the `vosk-transcriber` console script [python/setup.py:57-59]().

Sources:
- [python/setup.py:1-75]()
- [python/vosk_builder.py:1-14]()

---

# Page: Java/Android API

# Java/Android API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/lib/build.gradle](android/lib/build.gradle)
- [android/lib/src/main/AndroidManifest.xml](android/lib/src/main/AndroidManifest.xml)
- [android/lib/src/main/java/org/vosk/LibVosk.java](android/lib/src/main/java/org/vosk/LibVosk.java)
- [android/lib/src/main/java/org/vosk/Recognizer.java](android/lib/src/main/java/org/vosk/Recognizer.java)
- [android/lib/src/main/java/org/vosk/android/RecognitionListener.java](android/lib/src/main/java/org/vosk/android/RecognitionListener.java)
- [android/lib/src/main/java/org/vosk/android/SpeechService.java](android/lib/src/main/java/org/vosk/android/SpeechService.java)
- [android/lib/src/main/java/org/vosk/android/SpeechStreamService.java](android/lib/src/main/java/org/vosk/android/SpeechStreamService.java)
- [android/lib/src/main/java/org/vosk/android/StorageService.java](android/lib/src/main/java/org/vosk/android/StorageService.java)
- [android/model-en/build.gradle](android/model-en/build.gradle)
- [android/model-en/src/main/AndroidManifest.xml](android/model-en/src/main/AndroidManifest.xml)
- [android/model-en/src/main/assets/model-en-us/README](android/model-en/src/main/assets/model-en-us/README)
- [android/settings.gradle](android/settings.gradle)
- [csharp/nuget/Vosk.csproj](csharp/nuget/Vosk.csproj)
- [java/README.md](java/README.md)
- [java/demo/src/main/java/org/vosk/demo/DecoderDemo.java](java/demo/src/main/java/org/vosk/demo/DecoderDemo.java)
- [java/lib/src/main/java/org/vosk/LibVosk.java](java/lib/src/main/java/org/vosk/LibVosk.java)
- [java/lib/src/main/java/org/vosk/LogLevel.java](java/lib/src/main/java/org/vosk/LogLevel.java)
- [java/lib/src/main/java/org/vosk/Model.java](java/lib/src/main/java/org/vosk/Model.java)
- [java/lib/src/main/java/org/vosk/Recognizer.java](java/lib/src/main/java/org/vosk/Recognizer.java)
- [java/lib/src/main/java/org/vosk/SpeakerModel.java](java/lib/src/main/java/org/vosk/SpeakerModel.java)
- [java/lib/src/test/java/org/vosk/test/DecoderTest.java](java/lib/src/test/java/org/vosk/test/DecoderTest.java)

</details>



This document details the Java and Android APIs for the Vosk speech recognition toolkit. It covers the standard Java API which works across any Java environment as well as Android-specific features and functionality.

## Architecture Overview

The Java/Android API provides a high-level interface to the Vosk speech recognition system through JNA (Java Native Access), wrapping the native C/C++ implementation while adding Java-specific features and Android integration.

### Component Relationship

The following diagram bridges the natural language concepts of speech recognition to the specific Java entities used in the codebase.

```mermaid
classDiagram
    class LibVosk ["LibVosk (JNA Bindings)"] {
        +vosk_set_log_level()
        +vosk_model_new()
        +vosk_recognizer_new()
        +vosk_recognizer_accept_waveform()
        +vosk_recognizer_result()
        +setLogLevel(LogLevel)
    }
    
    class Model ["Model (Resource Wrapper)"] {
        +Model(String path)
        +close()
    }
    
    class Recognizer ["Recognizer (AutoCloseable)"] {
        +Recognizer(Model, float)
        +Recognizer(Model, float, SpeakerModel)
        +Recognizer(Model, float, String grammar)
        +acceptWaveForm(byte[], int)
        +getResult()
        +getPartialResult()
        +getFinalResult()
        +close()
    }
    
    class SpeakerModel ["SpeakerModel (X-Vector)"] {
        +SpeakerModel(String path)
        +close()
    }
    
    class SpeechService ["SpeechService (Android Wrapper)"] {
        +SpeechService(Recognizer, float)
        +startListening(RecognitionListener)
        +stop()
        +shutdown()
    }
    
    class RecognitionListener ["RecognitionListener (Interface)"] {
        <<interface>>
        +onPartialResult(String)
        +onResult(String)
        +onFinalResult(String)
        +onError(Exception)
        +onTimeout()
    }
    
    LibVosk <-- Model : "Native Handle"
    LibVosk <-- Recognizer : "Native Handle"
    LibVosk <-- SpeakerModel : "Native Handle"
    Model <-- Recognizer : "Static Data"
    SpeakerModel <-- Recognizer : "Optional Identity"
    Recognizer <-- SpeechService : "Processing Engine"
    SpeechService --> RecognitionListener : "Callback Events"
```

Sources: [java/lib/src/main/java/org/vosk/LibVosk.java:1-104](), [java/lib/src/main/java/org/vosk/Recognizer.java:6-247](), [java/lib/src/main/java/org/vosk/SpeakerModel.java:9-40](), [android/lib/src/main/java/org/vosk/android/SpeechService.java:32-258]()

## Core Components

### LibVosk JNA Bindings

`LibVosk` is the foundation of the Java API, providing JNA bindings to the native Vosk library. It handles platform-specific library loading and provides the `native` method signatures for the C API.

On Windows, `LibVosk` performs an extraction of required DLL dependencies (`libwinpthread-1`, `libgcc_s_seh-1`, `libstdc++-6`) from the JAR resources to a temporary directory before registering the native library.

Sources: [java/lib/src/main/java/org/vosk/LibVosk.java:14-43](), [java/lib/src/main/java/org/vosk/LibVosk.java:45-96]()

### Recognizer

The `Recognizer` class implements `AutoCloseable` and wraps a native pointer. It is the primary interface for feeding audio data and retrieving JSON-formatted transcripts.

**Key Recognition Patterns:**
- **AcceptWaveform**: Overloaded to support `byte[]`, `short[]`, and `float[]` buffers. [java/lib/src/main/java/org/vosk/Recognizer.java:161-171]()
- **Result Types**: 
    - `getPartialResult()`: Non-finalized hypothesis during speech. [java/lib/src/main/java/org/vosk/Recognizer.java:214-216]()
    - `getResult()`: Finalized hypothesis after a silence/endpoint. [java/lib/src/main/java/org/vosk/Recognizer.java:192-194]()
    - `getFinalResult()`: Final result when the stream is exhausted. [java/lib/src/main/java/org/vosk/Recognizer.java:206-208]()
- **Grammar**: Allows passing a JSON list of phrases to restrict the vocabulary. [java/lib/src/main/java/org/vosk/Recognizer.java:68-74]()

Sources: [java/lib/src/main/java/org/vosk/Recognizer.java:6-247]()

## Android-Specific Functionality

The Android implementation extends the core Java classes with hardware integration for mobile devices.

### SpeechService and AudioRecord

The `SpeechService` manages the lifecycle of the Android `AudioRecord` object and a dedicated `RecognizerThread`. It captures audio from `AudioSource.VOICE_RECOGNITION` and feeds it into the `Recognizer`.

```mermaid
flowchart LR
    subgraph "Android UI Space"
        Activity["Activity / Fragment"]
        Listener["RecognitionListener Implementation"]
    end
    
    subgraph "Vosk Android Code Space"
        SS["SpeechService"]
        RT["RecognizerThread"]
        VoskRec["org.vosk.Recognizer"]
    end
    
    subgraph "Hardware Space"
        AR["android.media.AudioRecord"]
        Mic["Microphone"]
    end
    
    Activity -- "startListening()" --> SS
    SS -- "new" --> RT
    RT -- "read()" --> AR
    AR -- "capture" --> Mic
    RT -- "acceptWaveForm()" --> VoskRec
    RT -- "onResult()" --> Listener
    Listener -- "Update UI" --> Activity
```

Sources: [android/lib/src/main/java/org/vosk/android/SpeechService.java:32-67](), [android/lib/src/main/java/org/vosk/android/SpeechService.java:120-144]()

### StorageService

The `StorageService` (in `org.vosk.android.StorageService`) provides utilities for managing model files on the Android filesystem, specifically handling the extraction of models from assets to the internal storage directory where the native engine can access them.

### RecognitionListener

Applications must implement this interface to receive callbacks from the `SpeechService`. All callbacks are delivered to the main thread via a `Handler(Looper.getMainLooper())` to ensure UI safety.

Sources: [android/lib/src/main/java/org/vosk/android/SpeechService.java:43](), [android/lib/src/main/java/org/vosk/android/RecognitionListener.java]()

## Integration and Build System

### Android Library (AAR)
The Android library is built using Gradle and includes JNA dependencies. It targets a minimum SDK version of 21.

Sources: [android/lib/build.gradle:7-29]()

### Model Packaging
Models can be packaged as separate Android library modules. For example, `vosk-model-en` generates a unique UUID for the model and stores the acoustic data in the `assets` directory.

Sources: [android/model-en/build.gradle:25-35]()

### Text Processing (ITN)
The `TextProcessor` class (available in the Java API) provides Inverse Text Normalization (ITN) capabilities, converting spoken numbers and symbols into their written form (e.g., "one two three" to "123") using OpenFST-based tagger and verbalizer models.

Sources: [java/lib/src/test/java/org/vosk/test/DecoderTest.java:116-119](), [java/lib/src/main/java/org/vosk/LibVosk.java:91-96]()

---

# Page: Node.js API

# Node.js API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csharp/nuget/Vosk.nuspec](csharp/nuget/Vosk.nuspec)
- [java/lib/build.gradle](java/lib/build.gradle)
- [nodejs/demo/test_ffmpeg.js](nodejs/demo/test_ffmpeg.js)
- [nodejs/demo/test_microphone.js](nodejs/demo/test_microphone.js)
- [nodejs/demo/test_simple.js](nodejs/demo/test_simple.js)
- [nodejs/demo/test_simple_async.js](nodejs/demo/test_simple_async.js)
- [nodejs/demo/test_speaker.js](nodejs/demo/test_speaker.js)
- [nodejs/demo/test_srt.js](nodejs/demo/test_srt.js)
- [nodejs/index.js](nodejs/index.js)
- [nodejs/package.json](nodejs/package.json)

</details>



This document provides comprehensive documentation for the Vosk Node.js API, which allows JavaScript developers to integrate speech recognition capabilities into Node.js applications. The API provides bindings to the core Vosk C/C++ library, enabling features such as speech-to-text conversion, speaker identification, and subtitle generation.

For other language bindings, see [Language Bindings](#3).

## Installation and Compatibility

The Vosk Node.js module can be installed using npm:

```bash
npm install vosk
```

The package requires Node.js version 12 or higher and depends on `ffi-napi` and `ref-napi` for native library interaction.

Sources: [nodejs/package.json:2-26]()

## Architecture Overview

The Node.js API bridges JavaScript applications with the native Vosk library using FFI (Foreign Function Interface). The architecture follows the same model-recognizer pattern as other Vosk language bindings.

### Component Architecture

```mermaid
graph TD
    subgraph "Node.js Application"
        App["User Application"]
    end

    subgraph "Node.js Binding"
        NodeAPI["index.js (module)"]
        FFI["ffi-napi / ref-napi"]
    end

    subgraph "Native Layer"
        NativeLib["libvosk (.so / .dll / .dylib)"]
        Models["Acoustic & Speaker Models"]
    end

    App --> NodeAPI
    NodeAPI --> FFI
    FFI --> NativeLib
    NativeLib --> Models
```

Sources: [nodejs/index.js:8-14](), [nodejs/index.js:70-84](), [nodejs/index.js:86-105]()

### Core Classes and Relationships

```mermaid
classDiagram
    class VoskAPI {
        setLogLevel(level: number): void
    }
    
    class Model {
        handle: pointer
        constructor(modelPath: string)
        free(): void
    }
    
    class SpeakerModel {
        handle: pointer
        constructor(modelPath: string)
        free(): void
    }
    
    class Recognizer {
        handle: pointer
        constructor(params: Base | Grammar | Speaker)
        acceptWaveform(data: Buffer): boolean
        acceptWaveformAsync(data: Buffer): Promise~boolean~
        result(): Result
        partialResult(): PartialResults
        finalResult(): Result
        setMaxAlternatives(max: number): void
        setWords(words: boolean): void
        setPartialWords(partial_words: boolean): void
        setSpkModel(spk_model: SpeakerModel): void
        reset(): void
        free(): void
    }
    
    VoskAPI --> Model
    VoskAPI --> SpeakerModel
    VoskAPI --> Recognizer
    Model --> Recognizer: vosk_recognizer_new
    SpeakerModel --> Recognizer: vosk_recognizer_new_spk
```

Sources: [nodejs/index.js:86-105](), [nodejs/index.js:111-445]()

## API Components

### Model Class

The `Model` class loads and manages acoustic models used for speech recognition. It wraps the native `vosk_model` pointer.

```javascript
const model = new vosk.Model("path/to/model");
```

Key methods:
- `constructor(modelPath)`: Calls `vosk_model_new` [nodejs/index.js:132]().
- `free()`: Calls `vosk_model_free` [nodejs/index.js:146]().

Sources: [nodejs/index.js:119-148]()

### SpeakerModel Class

The `SpeakerModel` class handles speaker identification models, wrapping the native `vosk_spk_model` pointer.

```javascript
const speakerModel = new vosk.SpeakerModel("path/to/speaker/model");
```

Key methods:
- `constructor(modelPath)`: Calls `vosk_spk_model_new` [nodejs/index.js:168]().
- `free()`: Calls `vosk_spk_model_free` [nodejs/index.js:182]().

Sources: [nodejs/index.js:155-184]()

### Recognizer Class

The `Recognizer` class is the primary interface for audio processing. It supports three initialization patterns based on the parameters object:

| Param Type | Required Fields | Native Function Called |
|------------|-----------------|------------------------|
| **Base** | `model`, `sampleRate` | `vosk_recognizer_new` |
| **Speaker** | `model`, `sampleRate`, `speakerModel` | `vosk_recognizer_new_spk` |
| **Grammar** | `model`, `sampleRate`, `grammar` | `vosk_recognizer_new_grm` |

Sources: [nodejs/index.js:216-248]()

Key methods:
- `acceptWaveform(data)`: Synchronous processing. Returns `true` if a silence/endpoint is detected [nodejs/index.js:337-342]().
- `acceptWaveformAsync(data)`: Wraps `acceptWaveform` in a `Promise` for use in async loops [nodejs/index.js:351-361]().
- `result()`: Returns a parsed JSON object of the last full result [nodejs/index.js:370-372]().
- `partialResult()`: Returns a parsed JSON object of the current hypothesis [nodejs/index.js:380-382]().
- `finalResult()`: Returns the final result and resets the recognizer state [nodejs/index.js:390-392]().

Sources: [nodejs/index.js:332-440]()

## Recognition Process Flow

The workflow utilizes Node.js `Buffer` objects to pass audio data to the native layer.

```mermaid
sequenceDiagram
    participant App as "Node.js Application"
    participant Rec as "Recognizer (JS)"
    participant FFI as "FFI Bridge"
    participant Lib as "libvosk (Native)"
    
    App->>Rec: acceptWaveform(buffer)
    Rec->>FFI: Buffer.address()
    FFI->>Lib: vosk_recognizer_accept_waveform(handle, ptr, len)
    Lib-->>FFI: bool (endpoint)
    FFI-->>Rec: boolean
    Rec-->>App: boolean
    
    Note over App, Lib: If endpoint is true
    App->>Rec: result()
    Rec->>FFI: vosk_recognizer_result(handle)
    Lib-->>FFI: char* (JSON)
    FFI-->>Rec: string
    Rec-->>App: Object (parsed JSON)
```

Sources: [nodejs/index.js:332-372](), [nodejs/demo/test_simple.js:24-42]()

## Result Structures

The API automatically parses the JSON strings returned by the native library into JavaScript objects.

### WordResult
Represents individual word timing and confidence.
- `conf`: number (0 to 1)
- `start`: number (seconds)
- `end`: number (seconds)
- `word`: string

Sources: [nodejs/index.js:23-28]()

### RecognitionResults
- `text`: string (full transcription)
- `result`: WordResult[] (optional, if `setWords(true)` is called)
- `spk`: number[] (optional, speaker vector)
- `spk_frames`: number (optional)

Sources: [nodejs/index.js:31-40]()

## Usage Examples

### Basic File Recognition (Stream API)

```javascript
const vosk = require('vosk');
const fs = require("fs");
const { Readable } = require("stream");
const wav = require("wav");

const model = new vosk.Model("model");
const wfReader = new wav.Reader();
const wfReadable = new Readable().wrap(wfReader);

wfReader.on('format', async ({ sampleRate }) => {
    const rec = new vosk.Recognizer({model: model, sampleRate: sampleRate});
    for await (const data of wfReadable) {
        if (rec.acceptWaveform(data)) {
            console.log(rec.result());
        }
    }
    console.log(rec.finalResult());
    rec.free();
    model.free();
});

fs.createReadStream("test.wav").pipe(wfReader);
```

Sources: [nodejs/demo/test_simple.js:1-48]()

### Asynchronous Parallel Processing

The Node.js API allows sharing a single `Model` across multiple `Recognizer` instances in parallel using `acceptWaveformAsync`.

```javascript
const model = new vosk.Model(MODEL_PATH);
// Inside an async context processing multiple files
const rec = new vosk.Recognizer({model: model, sampleRate: sampleRate});
for await (const data of wfReadable) {
    const end_of_speech = await rec.acceptWaveformAsync(data);
    if (end_of_speech) {
        console.log(rec.result());
    }
}
rec.free();
```

Sources: [nodejs/demo/test_simple_async.js:17-38]()

## Platform-Specific Library Loading

The module automatically resolves the correct `libvosk` binary based on `os.platform()` and `os.arch()`. On Windows, it additionally updates `process.env.Path` to ensure dependent DLLs are locatable.

| Platform | Arch | Binary |
|----------|------|--------|
| win32 | x86_64 | `lib/win-x86_64/libvosk.dll` |
| darwin | universal | `lib/osx-universal/libvosk.dylib` |
| linux | arm64 | `lib/linux-arm64/libvosk.so` |
| linux | x86_64 | `lib/linux-x86_64/libvosk.so` |

Sources: [nodejs/index.js:70-84]()

---

# Page: C# API

# C# API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csharp/README.md](csharp/README.md)
- [csharp/demo/VoskDemo.cs](csharp/demo/VoskDemo.cs)
- [csharp/nuget/build.sh](csharp/nuget/build.sh)
- [csharp/nuget/build/Vosk.targets](csharp/nuget/build/Vosk.targets)
- [csharp/nuget/build/lib/linux-x64/.keep-me](csharp/nuget/build/lib/linux-x64/.keep-me)
- [csharp/nuget/build/lib/osx-universal/.keep-me](csharp/nuget/build/lib/osx-universal/.keep-me)
- [csharp/nuget/build/lib/win-x64/.keep-me](csharp/nuget/build/lib/win-x64/.keep-me)
- [csharp/nuget/src/BatchModel.cs](csharp/nuget/src/BatchModel.cs)
- [csharp/nuget/src/Model.cs](csharp/nuget/src/Model.cs)
- [csharp/nuget/src/Vosk.cs](csharp/nuget/src/Vosk.cs)
- [csharp/nuget/src/VoskBatchRecognizer.cs](csharp/nuget/src/VoskBatchRecognizer.cs)
- [csharp/nuget/src/VoskPINVOKE.cs](csharp/nuget/src/VoskPINVOKE.cs)
- [csharp/nuget/src/VoskRecognizer.cs](csharp/nuget/src/VoskRecognizer.cs)

</details>



The Vosk C# API provides a comprehensive interface for offline speech recognition within .NET applications. This document covers the core components, usage patterns, and technical implementation of the C# binding for Vosk.

## Overview

The C# API allows .NET developers to integrate Vosk speech recognition capabilities into their applications through a NuGet package. The binding wraps the native Vosk library (written in C/C++) using P/Invoke to provide a familiar object-oriented interface for C# developers.

### System Architecture

The following diagram illustrates the relationship between the .NET application space and the underlying native engine.

```mermaid
flowchart TD
    subgraph "Managed Space (.NET)"
        App["C# Application"]
        VoskAPI["Vosk Namespace Classes<br/>(Model, VoskRecognizer, etc.)"]
        PINVOKE["VoskPINVOKE Class"]
    end
    
    subgraph "Unmanaged Space (Native)"
        LibVosk["libvosk (DLL/SO/DYLIB)"]
        VoskCore["Vosk C API Engine"]
        Kaldi["Kaldi / OpenFST / OpenBLAS"]
    end
    
    App --> VoskAPI
    VoskAPI --> PINVOKE
    PINVOKE -- "DllImport" --> LibVosk
    LibVosk --> VoskCore
    VoskCore --> Kaldi
```
Sources: [csharp/nuget/src/VoskPINVOKE.cs:1-113](), [csharp/nuget/src/Vosk.cs:1-17]()

## Installation and Packaging

The Vosk C# API is distributed as a NuGet package. It includes managed wrappers and pre-compiled native libraries for Windows (x64), macOS (universal), and Linux (x64).

### MSBuild Integration (`Vosk.targets`)
To ensure native libraries are available at runtime, the package includes a `Vosk.targets` file. This file instructs MSBuild to copy the appropriate native binary to the project's output directory based on the target OS.

| Platform | Native Library Extension | Path in Package |
| :--- | :--- | :--- |
| Windows | `.dll` | `lib/win-x64/` |
| Linux | `.so` | `lib/linux-x64/` |
| macOS | `.dylib` | `lib/osx-universal/` |

Sources: [csharp/nuget/build/Vosk.targets:1-11](), [csharp/nuget/build.sh:1-2]()

## Core API Classes

The C# interface is organized into several key classes that manage the lifecycle of recognition objects.

### Class Diagram

```mermaid
classDiagram
    class IDisposable {
        <<interface>>
        +Dispose()
    }

    class Model {
        -HandleRef handle
        +Model(string modelPath)
        +FindWord(string word) int
    }

    class VoskRecognizer {
        -HandleRef handle
        +VoskRecognizer(Model model, float sampleRate)
        +AcceptWaveform(byte[] data, int len) bool
        +Result() string
        +PartialResult() string
        +FinalResult() string
        +SetWords(bool words)
    }

    class VoskBatchRecognizer {
        -HandleRef handle
        +AcceptWaveform(byte[] data, int len) bool
        +Result() string
        +FinishStream()
    }

    IDisposable <|.. Model
    IDisposable <|.. VoskRecognizer
    IDisposable <|.. VoskBatchRecognizer
    Model <-- VoskRecognizer
    BatchModel <-- VoskBatchRecognizer
```
Sources: [csharp/nuget/src/Model.cs:3-39](), [csharp/nuget/src/VoskRecognizer.cs:10-109](), [csharp/nuget/src/VoskBatchRecognizer.cs:5-87]()

### Model & SpkModel
The `Model` class loads the acoustic and language model data. The `SpkModel` is used specifically for speaker identification (x-vector extraction). Both classes use `HandleRef` to track native pointers and implement `IDisposable` to call `vosk_model_free` and `vosk_spk_model_free` respectively.

- `Model(string model_path)`: Calls `VoskPINVOKE.new_Model(model_path)` [csharp/nuget/src/Model.cs:32-33]()
- `SpkModel(string model_path)`: Calls `VoskPINVOKE.new_SpkModel(model_path)` [csharp/nuget/src/VoskPINVOKE.cs:17-18]()

### VoskRecognizer
The primary class for stream-based recognition. It supports three data types for audio input via `AcceptWaveform` overloads:
- `byte[]`: Raw bytes (typically 16-bit PCM). [csharp/nuget/src/VoskRecognizer.cs:64-66]()
- `short[]`: 16-bit integer samples. [csharp/nuget/src/VoskRecognizer.cs:68-70]()
- `float[]`: Floating point samples. [csharp/nuget/src/VoskRecognizer.cs:72-74]()

### VoskBatchRecognizer
Designed for high-throughput or GPU-accelerated processing. Unlike the standard recognizer, it manages a queue of results that must be drained using `Result()` or `FrontResult()`.
- `GetNumPendingChunks()`: Checks the status of the processing queue. [csharp/nuget/src/VoskBatchRecognizer.cs:73-76]()
- `FinishStream()`: Signals the end of audio to the native engine. [csharp/nuget/src/VoskBatchRecognizer.cs:78-81]()

## Technical Implementation: P/Invoke

The bridge between C# and the native `libvosk` library is managed by the `VoskPINVOKE` class. This class uses `DllImport` to map C entry points to static external methods.

### Data Flow for Result Retrieval
Vosk returns UTF-8 strings from the native layer. Since C# strings are UTF-16, the wrapper performs manual marshaling in `PtrToStringUTF8`.

```csharp
private static string PtrToStringUTF8(System.IntPtr ptr) {
    int len = 0;
    while (System.Runtime.InteropServices.Marshal.ReadByte(ptr, len) != 0)
        len++;
    byte[] array = new byte[len];
    System.Runtime.InteropServices.Marshal.Copy(ptr, array, 0, len);
    return System.Text.Encoding.UTF8.GetString(array);
}
```
Sources: [csharp/nuget/src/VoskRecognizer.cs:76-83](), [csharp/nuget/src/VoskPINVOKE.cs:56-63]()

## Usage Examples

### Standard Recognition Loop
The following pattern is used for real-time or file-based recognition. `AcceptWaveform` returns `true` when a silence (endpoint) is detected, indicating that a "full" result is ready.

```csharp
VoskRecognizer rec = new VoskRecognizer(model, 16000.0f);
using(Stream source = File.OpenRead("test.wav")) {
    byte[] buffer = new byte[4096];
    int bytesRead;
    while((bytesRead = source.Read(buffer, 0, buffer.Length)) > 0) {
        if (rec.AcceptWaveform(buffer, bytesRead)) {
            Console.WriteLine(rec.Result()); // Full sentence
        } else {
            Console.WriteLine(rec.PartialResult()); // Intermediate hypothesis
        }
    }
}
Console.WriteLine(rec.FinalResult());
```
Sources: [csharp/demo/VoskDemo.cs:10-24]()

### Speaker Identification
To enable speaker identification, an `SpkModel` must be passed to the recognizer or set via `SetSpkModel`.

```csharp
SpkModel spkModel = new SpkModel("model-spk");
VoskRecognizer rec = new VoskRecognizer(model, 16000.0f);
rec.SetSpkModel(spkModel);
```
Sources: [csharp/demo/VoskDemo.cs:55-57]()

### Configuration Options
The API provides several methods to tune the recognition engine:
- `SetMaxAlternatives(int)`: Sets the number of N-best hypotheses in the JSON result. [csharp/nuget/src/VoskRecognizer.cs:48-50]()
- `SetWords(bool)`: Enables word-level timestamps and confidence scores. [csharp/nuget/src/VoskRecognizer.cs:52-54]()
- `SetEndpointerMode(EndpointerMode)`: Configures sensitivity to silence (DEFAULT, SHORT, LONG, VERY_LONG). [csharp/nuget/src/VoskRecognizer.cs:101-103]()

## GPU Support
GPU acceleration is initialized globally via the `Vosk` static class.

- `Vosk.GpuInit()`: Initializes CUDA resources. [csharp/nuget/src/Vosk.cs:8-10]()
- `Vosk.GpuThreadInit()`: Must be called if recognition runs on a specific worker thread in a GPU context. [csharp/nuget/src/Vosk.cs:12-14]()

Sources: [csharp/nuget/src/VoskPINVOKE.cs:77-81]()

---

# Page: Go API

# Go API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go/README.md](go/README.md)
- [go/batch.go](go/batch.go)
- [go/batch_example/README.md](go/batch_example/README.md)
- [go/batch_example/test_batch.go](go/batch_example/test_batch.go)
- [go/doc.go](go/doc.go)
- [go/example/README.md](go/example/README.md)
- [go/example/doc.go](go/example/doc.go)
- [go/example/test_simple.go](go/example/test_simple.go)
- [go/go.mod](go/go.mod)
- [go/vosk.go](go/vosk.go)

</details>



This page documents the Go programming language interface for Vosk, providing a straightforward way to incorporate speech recognition capabilities into Go applications. For information about other language bindings, see [Language Bindings](#3).

## Overview

The Vosk Go API is a CGo-based wrapper around the native Vosk C API, enabling Go developers to use Vosk's offline speech recognition capabilities in their applications. The binding provides access to core functionality including speech recognition, speaker identification, and grammar-constrained recognition.

### Go API Architecture

```mermaid
classDiagram
    class VoskModel {
        +model *C.struct_VoskModel
        +NewModel(modelPath string)
        +Free()
        +FindWord(word string) int
    }
    
    class VoskSpkModel {
        +spkModel *C.struct_VoskSpkModel
        +NewSpkModel(spkModelPath string)
        +Free()
    }
    
    class VoskRecognizer {
        +rec *C.struct_VoskRecognizer
        +NewRecognizer(model, sampleRate)
        +NewRecognizerSpk(model, sampleRate, spkModel)
        +NewRecognizerGrm(model, sampleRate, grammar)
        +AcceptWaveform(buffer) int
        +Result() string
        +PartialResult() string
        +FinalResult() string
        +Reset()
        +Free()
    }

    class VoskBatchModel {
        +model *C.struct_VoskBatchModel
        +NewBatchModel(modelPath string)
        +Wait()
        +Free()
    }

    class VoskBatchRecognizer {
        +rec *C.struct_VoskBatchRecognizer
        +NewBatchRecognizer(model, sampleRate)
        +AcceptWaveform(buffer)
        +FrontResult() string
        +Pop()
        +Free()
    }
    
    VoskModel <-- VoskRecognizer : "uses"
    VoskSpkModel <-- VoskRecognizer : "optional"
    VoskBatchModel <-- VoskBatchRecognizer : "uses"
```

Sources: [go/vosk.go:12-68](), [go/batch.go:12-55]()

## Installation and Setup

The Go API can be installed using the standard Go module system:

```bash
go get github.com/alphacep/vosk-api/go
```

### Prerequisites

- Go 1.16 or later [go/go.mod:3-3]()
- Vosk native library (`libvosk`)
- Pre-trained Vosk model

The binding uses CGo to interface with the native Vosk library, with appropriate compiler and linker flags to locate the native library:

```go
// #cgo CPPFLAGS: -I ${SRCDIR}/../src
// #cgo !windows LDFLAGS: -L ${SRCDIR}/../src -lvosk -ldl -lpthread
// #cgo windows LDFLAGS: -L ${SRCDIR}/../src -lvosk -lpthread
```

Sources: [go/go.mod:1-7](), [go/vosk.go:3-8]()

## Core Components

The Go API consists of several main components that map directly to their C counterparts in the Vosk API.

### VoskModel

The `VoskModel` struct represents a speech recognition model loaded from disk.

Key methods:
- `NewModel(modelPath string) (*VoskModel, error)`: Creates a new model instance [go/vosk.go:17-23]()
- `Free()`: Releases model resources [go/vosk.go:25-27]()
- `FindWord(word string) int`: Checks if a word exists in the model's vocabulary [go/vosk.go:36-41]()

Sources: [go/vosk.go:12-41]()

### VoskSpkModel

The `VoskSpkModel` struct represents a speaker identification model.

Key methods:
- `NewSpkModel(spkModelPath string) (*VoskSpkModel, error)`: Creates a new speaker model [go/vosk.go:49-55]()
- `Free()`: Releases speaker model resources [go/vosk.go:61-63]()

Sources: [go/vosk.go:44-63]()

### VoskRecognizer

The `VoskRecognizer` struct is the core component for speech recognition, processing audio data and producing recognition results.

Key methods:
- `NewRecognizer(model *VoskModel, sampleRate float64) (*VoskRecognizer, error)`: Creates a basic recognizer [go/vosk.go:79-83]()
- `NewRecognizerSpk(model *VoskModel, sampleRate float64, spkModel *VoskSpkModel) (*VoskRecognizer, error)`: Creates a recognizer with speaker identification [go/vosk.go:86-90]()
- `NewRecognizerGrm(model *VoskModel, sampleRate float64, grammar string) (*VoskRecognizer, error)`: Creates a recognizer with grammar constraints [go/vosk.go:93-99]()
- `AcceptWaveform(buffer []byte) int`: Processes a chunk of audio data [go/vosk.go:139-144]()
- `Result()`, `PartialResult()`, `FinalResult()`: Gets recognition results as JSON strings [go/vosk.go:147-160]()
- `Reset()`: Resets the recognizer state [go/vosk.go:163-165]()
- `Free()`: Releases recognizer resources [go/vosk.go:74-76]()

Configuration methods:
- `SetSpkModel(spkModel *VoskSpkModel)`: Adds a speaker model [go/vosk.go:102-104]()
- `SetGrm(grammar string)`: Sets grammar constraints [go/vosk.go:107-111]()
- `SetMaxAlternatives(maxAlternatives int)`: Enables n-best results [go/vosk.go:114-116]()
- `SetWords(words int)`: Enables word timestamps in results [go/vosk.go:119-121]()
- `SetPartialWords(words int)`: Enables word timestamps in partial results [go/vosk.go:124-126]()
- `SetEndpointerDelays(startMax, end, max float64)`: Sets utterance detection timeouts [go/vosk.go:134-136]()

Sources: [go/vosk.go:66-165]()

### Batch Processing

For efficient processing of multiple streams or large files, Vosk provides a batch API.

**VoskBatchModel**
- `NewBatchModel(modelPath string)`: Creates a model for batch processing [go/batch.go:17-23]()
- `Wait()`: Waits for all pending recognition tasks to complete [go/batch.go:29-31]()

**VoskBatchRecognizer**
- `NewBatchRecognizer(model *VoskBatchModel, sampleRate float64)`: Creates a batch recognizer [go/batch.go:51-55]()
- `AcceptWaveform(buffer []byte)`: Feeds data into the batch pipeline [go/batch.go:58-62]()
- `FrontResult()`: Returns the oldest available result in the queue [go/batch.go:83-85]()
- `Pop()`: Removes the oldest result from the queue [go/batch.go:90-92]()

Sources: [go/batch.go:12-99]()

### Utility Functions

Global functions for configuration and optimization:
- `SetLogLevel(logLevel int)`: Sets the log level for Kaldi messages [go/vosk.go:168-170]()
- `GPUInit()`: Initializes GPU acceleration [go/vosk.go:173-175]()
- `GPUThreadInit()`: Initializes GPU acceleration in multi-threaded environments [go/vosk.go:178-180]()

Sources: [go/vosk.go:167-180]()

## Recognition Workflow

The following diagram illustrates the typical workflow for speech recognition using the Go API:

```mermaid
sequenceDiagram
    participant App as "Go Application"
    participant Model as "VoskModel"
    participant Recognizer as "VoskRecognizer"
    participant Native as "Native Vosk Library"
    
    App->>Model: NewModel("model_path")
    Model->>Native: vosk_model_new()
    Native-->>Model: model_ptr
    Model-->>App: model
    
    App->>Recognizer: NewRecognizer(model, sampleRate)
    Recognizer->>Native: vosk_recognizer_new()
    Native-->>Recognizer: recognizer_ptr
    Recognizer-->>App: recognizer
    
    App->>Recognizer: SetWords(1)
    
    loop For each audio chunk
        App->>Recognizer: AcceptWaveform(audioChunk)
        Recognizer->>Native: vosk_recognizer_accept_waveform()
        Native-->>Recognizer: result_code
        Recognizer-->>App: result_code
        
        alt result_code != 0
            App->>Recognizer: Result()
            Recognizer->>Native: vosk_recognizer_result()
            Native-->>Recognizer: json_result
            Recognizer-->>App: json_result
        end
    end
    
    App->>Recognizer: FinalResult()
    Recognizer->>Native: vosk_recognizer_final_result()
    Native-->>Recognizer: json_result
    Recognizer-->>App: json_result
    
    App->>Recognizer: Free()
    App->>Model: Free()
```

Sources: [go/example/test_simple.go:14-61](), [go/vosk.go:139-165]()

## Usage Example

### Basic Recognition
Here's a basic example demonstrating how to use the Go API for speech recognition:

```go
// Load the model
model, err := vosk.NewModel("model")
if err != nil {
    log.Fatal(err)
}
defer model.Free()

// Create the recognizer (16kHz sample rate)
rec, err := vosk.NewRecognizer(model, 16000.0)
if err != nil {
    log.Fatal(err)
}
defer rec.Free()

// Enable word timestamps
rec.SetWords(1)

// Open audio file
file, err := os.Open("audio.wav")
if err != nil {
    log.Fatal(err)
}
defer file.Close()

// Process audio in chunks
buf := make([]byte, 4096)
for {
    _, err := file.Read(buf)
    if err != nil {
        if err != io.EOF {
            log.Fatal(err)
        }
        break
    }
    
    if rec.AcceptWaveform(buf) != 0 {
        // Full result is available
        fmt.Println(rec.Result())
    }
}

// Get final result
finalResult := rec.FinalResult()
fmt.Println(finalResult)
```

Sources: [go/example/test_simple.go:14-63]()

### Batch Processing Example
Batch processing is typically used for GPU-accelerated workloads:

```go
vosk.GPUInit()
model, _ := vosk.NewBatchModel("model")
rec, _ := vosk.NewBatchRecognizer(model, 16000.0)

// ... read file into buf ...
rec.AcceptWaveform(buf)
model.Wait()

if res := rec.FrontResult(); res != "" {
    fmt.Println(res)
    rec.Pop()
}
```

Sources: [go/batch_example/test_batch.go:13-54]()

## Advanced Features

### Speaker Identification

To use speaker identification capabilities:

```go
// Load speaker model
spkModel, err := vosk.NewSpkModel("speaker_model")
if err != nil {
    log.Fatal(err)
}
defer spkModel.Free()

// Create recognizer with speaker model
rec, err := vosk.NewRecognizerSpk(model, 16000.0, spkModel)
```

Sources: [go/vosk.go:85-90](), [go/vosk.go:102-104]()

### Grammar Constraints

To limit recognition to specific phrases:

```go
// Create a grammar in JSON format
grammar := `["hello world", "goodbye world"]`

// Create recognizer with grammar
rec, err := vosk.NewRecognizerGrm(model, 16000.0, grammar)
```

Sources: [go/vosk.go:93-99](), [go/vosk.go:106-111]()

## Memory Management

The Go API requires explicit resource management for objects backed by C pointers. Always call `Free()` on models and recognizers when they are no longer needed, typically using Go's `defer` statement immediately after creation:

```go
model, _ := vosk.NewModel("model")
defer model.Free()

rec, _ := vosk.NewRecognizer(model, 16000.0)
defer rec.Free()
```

Sources: [go/vosk.go:25-27](), [go/vosk.go:61-63](), [go/vosk.go:74-76](), [go/batch.go:25-27](), [go/batch.go:46-48]()

---

# Page: Other Language Bindings

# Other Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile](c/Makefile)
- [c/test_vosk.c](c/test_vosk.c)
- [c/test_vosk_speaker.c](c/test_vosk_speaker.c)
- [ios/VoskApiTest.xcodeproj/project.pbxproj](ios/VoskApiTest.xcodeproj/project.pbxproj)
- [ios/VoskApiTest.xcodeproj/project.xcworkspace/contents.xcworkspacedata](ios/VoskApiTest.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [ios/VoskApiTest/Vosk.swift](ios/VoskApiTest/Vosk.swift)
- [ios/VoskApiTest/Vosk/vosk_api.h](ios/VoskApiTest/Vosk/vosk_api.h)
- [java/demo/build.gradle](java/demo/build.gradle)
- [kotlin/build.gradle.kts](kotlin/build.gradle.kts)
- [kotlin/settings.gradle.kts](kotlin/settings.gradle.kts)
- [kotlin/src/commonMain/kotlin/org/vosk/EndPointerMode.kt](kotlin/src/commonMain/kotlin/org/vosk/EndPointerMode.kt)
- [kotlin/src/commonMain/kotlin/org/vosk/Recognizer.kt](kotlin/src/commonMain/kotlin/org/vosk/Recognizer.kt)
- [kotlin/src/commonMain/kotlin/org/vosk/TextProcessor.kt](kotlin/src/commonMain/kotlin/org/vosk/TextProcessor.kt)
- [kotlin/src/commonMain/kotlin/org/vosk/exception/IOException.kt](kotlin/src/commonMain/kotlin/org/vosk/exception/IOException.kt)
- [kotlin/src/jvmMain/kotlin/org/vosk/LibVosk.kt](kotlin/src/jvmMain/kotlin/org/vosk/LibVosk.kt)
- [kotlin/src/jvmMain/kotlin/org/vosk/Recognizer.kt](kotlin/src/jvmMain/kotlin/org/vosk/Recognizer.kt)
- [kotlin/src/jvmMain/kotlin/org/vosk/TextProcessor.kt](kotlin/src/jvmMain/kotlin/org/vosk/TextProcessor.kt)
- [kotlin/src/nativeInterop/cinterop/libvosk.def](kotlin/src/nativeInterop/cinterop/libvosk.def)
- [ruby/lib/vosk.rb](ruby/lib/vosk.rb)
- [ruby/lib/vosk/ffi.rb](ruby/lib/vosk/ffi.rb)
- [ruby/vosk.gemspec](ruby/vosk.gemspec)
- [rust/README.md](rust/README.md)
- [webjs/package.json](webjs/package.json)

</details>



This page covers additional language bindings for Vosk beyond the primary supported languages. While Python, Java/Android, Node.js, C#, and Go bindings are documented in their respective sections, this page focuses on Kotlin (Multiplatform), Ruby (FFI), direct C API usage, iOS/Swift, and Rust.

These bindings provide native interfaces to the Vosk speech recognition engine while maintaining a consistent API design across different programming languages and ecosystems.

## Overview of Language Binding Architecture

The following diagram illustrates how various language bindings interface with the core C/C++ library. Most bindings use a Foreign Function Interface (FFI) to wrap the exported C symbols.

```mermaid
flowchart TD
    subgraph "Native Core [src/vosk_api.cc]"
        VoskC["C/C++ Core Library"]
    end
    
    subgraph "C API [src/vosk_api.h]"
        CApi["Exported C Symbols"]
    end

    subgraph "JVM/Android Ecosystem"
        JavaB["Java Binding (JNA)"]
        KotlinB["Kotlin Binding (Multiplatform)"]
    end
    
    subgraph "Apple Ecosystem"
        SwiftB["iOS/Swift Binding (Bridging Header)"]
    end
    
    subgraph "Scripting & Systems"
        RubyB["Ruby Binding (FFI)"]
        RustB["Rust Binding"]
        CBind["Direct C Usage"]
    end
    
    VoskC --> CApi
    CApi --> JavaB
    JavaB --> KotlinB
    CApi --> SwiftB
    CApi --> RubyB
    CApi --> RustB
    CApi --> CBind
```

Sources: [ios/VoskApiTest/Vosk/vosk_api.h:15-40](), [kotlin/src/jvmMain/kotlin/org/vosk/LibVosk.kt:20-50](), [ruby/lib/vosk/ffi.rb:5-20](), [c/Makefile:1-15]()

## Kotlin Multiplatform Binding

The Kotlin binding provides a modern, type-safe interface with multiplatform support for JVM, Android, and Native targets. It leverages Kotlin Multiplatform (KMP) to share logic while providing platform-specific implementations.

### Implementation and FFI Mechanism
- **JVM/Android**: Uses **JNA** (Java Native Access) to load the native library and map C functions to Kotlin methods [kotlin/build.gradle.kts:146-176]().
- **Native**: Uses **cinterop** to generate Kotlin bindings directly from `vosk_api.h` for Linux, macOS, and Windows targets [kotlin/src/nativeInterop/cinterop/libvosk.def:1-25]().
- **JSON Support**: Integrates `kotlinx-serialization-json` for parsing recognition results [kotlin/build.gradle.kts:152-152]().

### Core Classes and Logic Flow
The Kotlin API uses the `expect`/`actual` pattern to define a common interface for recognition.

```mermaid
classDiagram
    class Freeable {
        <<interface>>
        +free()
    }
    class Recognizer {
        +acceptWaveform(data: ByteArray) Boolean
        +getResult() String
        +getPartialResult() String
        +getFinalResult() String
        +setSpeakerModel(spkModel: SpeakerModel)
    }
    class Model {
        +constructor(path: String)
    }
    class SpeakerModel {
        +constructor(path: String)
    }
    
    Freeable <|.. Recognizer
    Freeable <|.. Model
    Freeable <|.. SpeakerModel
    Recognizer ..> Model : requires
    Recognizer ..> SpeakerModel : optional
```

Sources: [kotlin/src/commonMain/kotlin/org/vosk/Recognizer.kt:23-273](), [kotlin/src/jvmMain/kotlin/org/vosk/Recognizer.kt:32-207]()

## Ruby Binding

The Ruby binding is implemented as a gem (`vosk`) that utilizes the `ffi` gem to call the native C library.

### Key Features
- **Automatic Model Management**: Includes methods to list and download models from the Alpha Cephei servers [ruby/lib/vosk.rb:26-156]().
- **FFI Mapping**: Maps `vosk_api.h` structures and functions to Ruby classes like `Vosk::Model` and `Vosk::KaldiRecognizer` [ruby/lib/vosk/ffi.rb:1-50]().
- **Integration**: Supports generating SRT subtitles directly via the `srt` gem dependency [ruby/vosk.gemspec:36-36]().

### Data Flow in Ruby
```mermaid
sequenceDiagram
    participant RB as Ruby Script
    participant FFI as FFI Layer
    participant C as libvosk.so/dll
    
    RB->>RB: Vosk::Model.new(path)
    RB->>FFI: C.vosk_model_new(path)
    FFI->>C: vosk_model_new
    C-->>RB: pointer (handle)
    
    RB->>RB: Vosk::KaldiRecognizer.new(model, 16000)
    RB->>FFI: C.vosk_recognizer_new
    FFI->>C: vosk_recognizer_new
```

Sources: [ruby/lib/vosk.rb:40-46](), [ruby/lib/vosk.rb:183-194]()

## iOS / Swift Binding

The iOS implementation uses a direct bridging mechanism between Swift and the C API.

### Integration Details
- **Bridging Header**: A `bridging.h` file includes `vosk_api.h`, making the C functions available globally in Swift [ios/VoskApiTest.xcodeproj/project.pbxproj:40-40]().
- **Opaque Pointers**: Swift interacts with the engine using `OpaquePointer` for the `VoskRecognizer` and `VoskModel` instances [ios/VoskApiTest/Vosk.swift:14-14]().
- **Audio Processing**: Handles `AVAudioPCMBuffer` by converting it to raw bytes for `vosk_recognizer_accept_waveform` [ios/VoskApiTest/Vosk.swift:45-53]().

### iOS Data Path
```mermaid
flowchart LR
    AV["AVAudioPCMBuffer"] -- "buffer.int16ChannelData" --> Swift["Vosk.swift"]
    Swift -- "vosk_recognizer_accept_waveform" --> C["libvosk.a"]
    C -- "JSON String" --> Swift
    Swift -- "validatingUTF8" --> Result["Swift String"]
```

Sources: [ios/VoskApiTest/Vosk.swift:45-54](), [ios/VoskApiTest.xcodeproj/project.pbxproj:45-55]()

## C API Usage

For systems programming or embedding in C/C++ applications, the API can be used directly. The library provides a single header `vosk_api.h` and a shared/static library `libvosk`.

### Core Functions
- **Initialization**: `vosk_model_new` and `vosk_recognizer_new` [ios/VoskApiTest/Vosk/vosk_api.h:47-89]().
- **Processing**: `vosk_recognizer_accept_waveform` accepts `const char *data` and `int length` [ios/VoskApiTest/Vosk/vosk_api.h:199-199]().
- **Cleanup**: Manual memory management is required via `vosk_model_free` and `vosk_recognizer_free` [ios/VoskApiTest/Vosk/vosk_api.h:55-225]().

Sources: [c/Makefile:1-16](), [c/test_vosk.c:1-29]()

## Summary of Versioning and Packaging

| Language | Packaging | Version | Main Mechanism |
| :--- | :--- | :--- | :--- |
| **Kotlin** | Maven Central | `0.3.75` | JNA / cinterop |
| **Ruby** | RubyGems | `0.3.75` | FFI gem |
| **iOS/Swift** | Static Lib (`.a`) | N/A | Bridging Header |
| **WebJS** | npm | `0.3.75` | Node FFI |

Sources: [kotlin/build.gradle.kts:30-30](), [ruby/vosk.gemspec:7-7](), [webjs/package.json:3-3](), [java/demo/build.gradle:14-14]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [android/build.gradle](android/build.gradle)
- [python/setup.py](python/setup.py)
- [travis/Dockerfile.dockcross](travis/Dockerfile.dockcross)
- [travis/Dockerfile.dockcross-musl](travis/Dockerfile.dockcross-musl)
- [travis/build-dockcross-musl.sh](travis/build-dockcross-musl.sh)
- [travis/build-dockcross.sh](travis/build-dockcross.sh)
- [travis/build-wheels-dockcross.sh](travis/build-wheels-dockcross.sh)

</details>



The Vosk build system is responsible for compiling the core C/C++ speech recognition library and creating packages for multiple programming languages and platforms. It enables cross-compilation for various architectures (x86, ARM, RISC-V) and operating systems (Linux, Windows, macOS, Android), ensuring that Vosk can be easily used regardless of the development environment.

## Overall Architecture

The build system uses a layered approach where the core library is first built, then cross-compiled for different architectures, and finally packaged for each supported programming language.

### Build System Architecture

```mermaid
graph TD
    Source["Source Code"] --> CoreBuild["Core Library Build (CMake)"]
    CoreBuild --> CrossComp["Cross-Compilation (Docker)"]
    CrossComp --> LinuxBins["Linux Binaries (.so)"]
    CrossComp --> WindowsBins["Windows Binaries (.dll)"]
    CrossComp --> MacBins["macOS Binaries (.dylib)"]
    CrossComp --> AndroidBins["Android Binaries (.so)"]
    
    LinuxBins --> PyWheel["Python Wheels (setup.py)"]
    WindowsBins --> PyWheel
    MacBins --> PyWheel
    
    AndroidBins --> AndroidPkg["Android Package (build.gradle)"]
    
    LinuxBins --> JvmPkg["Java Package (build.gradle)"]
    WindowsBins --> JvmPkg
    
    subgraph "Packaging Tools"
        "python/setup.py"
        "android/build.gradle"
        "CMakeLists.txt"
    end
```

Sources:
- [CMakeLists.txt:1-21]()
- [python/setup.py:1-75]()
- [android/build.gradle:1-53]()

## Core Library Build

The core Vosk library is built using CMake or a standard Makefile, which compiles the C/C++ source files and links against the Kaldi speech recognition framework.

### Core Library Build Process

```mermaid
graph LR
    VoskSrc["src/vosk_api.cc"] --> CMake["CMakeLists.txt"]
    ModelSrc["src/model.cc"] --> CMake
    RecognizerSrc["src/recognizer.cc"] --> CMake
    LMSrc["src/language_model.cc"] --> CMake
    SpkModelSrc["src/spk_model.cc"] --> CMake
    PostprocessorSrc["src/postprocessor.cc"] --> CMake
    
    KaldiBase["kaldi-base"] --> CMake
    KaldiOnline2["kaldi-online2"] --> CMake
    KaldiRnnlm["kaldi-rnnlm"] --> CMake
    FSTNgram["fstngram"] --> CMake
    
    CMake --> LibVosk["libvosk.so/dll/dylib"]
```

Sources:
- [CMakeLists.txt:7-21]()

The `CMakeLists.txt` file defines the core library targets and dependencies. The main library consists of source files that handle model loading, speech recognition, and speaker identification [CMakeLists.txt:7-14](). It requires the `kaldi` package and links against specific Kaldi modules like `kaldi-online2` and `kaldi-rnnlm` [CMakeLists.txt:16-17]().

## Cross-Platform Compilation

Vosk uses Docker-based cross-compilation to build for different architectures. The project maintains specialized Docker images based on `dockcross` and `manylinux` with all necessary dependencies for compiling Kaldi and Vosk on various target platforms.

For details, see [Cross-Platform Building](#4.1).

### Cross-Platform Docker Environment

```mermaid
graph TD
    DockerBase["Base Docker Images"] --> DockcrossARMv7["alphacep/dockcross-linux-armv7"]
    DockerBase --> DockcrossX86["dockcross/linux-x86"]
    DockerBase --> DockcrossRISCV["dockcross/linux-riscv64"]
    
    DockcrossARMv7 --> KaldiARMv7["Kaldi for ARMV7"]
    DockcrossX86 --> KaldiX86["Kaldi for CORE2"]
    DockcrossRISCV --> KaldiRISCV["Kaldi for RISCV64"]
    
    KaldiARMv7 --> VoskARMv7["Vosk for armv7l"]
    KaldiX86 --> VoskX86["Vosk for x86"]
    KaldiRISCV --> VoskRISCV["Vosk for riscv64"]
    
    VoskARMv7 --> OutputARMv7["/io/wheelhouse/vosk-linux-armv7l"]
```

Sources:
- [travis/Dockerfile.dockcross:1-50]()
- [travis/build-dockcross.sh:1-12]()
- [travis/build-wheels-dockcross.sh:1-38]()

The cross-compilation process involves:
1. Creating specialized Docker images with Kaldi and dependencies (OpenBLAS, OpenFST) for each target architecture [travis/Dockerfile.dockcross:25-49]().
2. Building the Vosk library inside these Docker containers using the provided scripts [travis/build-wheels-dockcross.sh:8]().
3. Copying the compiled libraries and headers to an output directory [travis/build-wheels-dockcross.sh:38]().

## Python Packaging

Python wheels are created with platform-specific tags to ensure the right binary is installed. The `setup.py` script detects the build environment and creates custom wheel tags.

### Python Wheel Building Process

```mermaid
graph TD
    SetupPy["python/setup.py"] --> DetectEnv["Detect Environment\nos.environ.get('VOSK_SYSTEM')"]
    DetectEnv --> BuildWheel["Build Wheel\nbdist_wheel_tag_name"]
    VoskLib["Copy Libraries\nsrc/lib*.* to vosk/"] --> BuildWheel
    BuildWheel --> TagOS["Tag OS\nmacosx/win_amd64/manylinux/linux"]
    TagOS --> PyWheel["Platform-specific Wheel"]
```

Sources:
- [python/setup.py:10-41]()
- [python/setup.py:15-17]()

The Python setup script handles several important tasks:
1. Determining the build environment via environment variables like `VOSK_SYSTEM` and `VOSK_ARCHITECTURE` [python/setup.py:10-12]().
2. Copying precompiled Vosk libraries from the `src/` directory into the `vosk/` package folder [python/setup.py:15-17]().
3. Creating platform-specific wheel tags (e.g., `manylinux2014_aarch64` or `macosx_10_6_universal2`) to ensure pip installs the correct binary [python/setup.py:25-40]().

## Android Packaging

For Android, Gradle builds and publishes the packages. The build.gradle files configure the build and publishing to Maven Central via the `gradle-maven-publish-plugin`.

For details, see [Android Building](#4.2).

### Android Build Process

```mermaid
graph TD
    AndroidSrc["Android Source Files"] --> GradleBuild["Gradle Build\nandroid/build.gradle"]
    GradleBuild --> MavenPublish["Maven Publish\npublishToMavenCentral"]
    MavenPublish --> MavenCentral["Maven Central"]
```

Sources:
- [android/build.gradle:1-53]()

The Android build process configures the `com.android.library` plugin and sets up the `com.vanniktech.maven.publish` plugin for artifact distribution [android/build.gradle:18-19](). It manages metadata such as the version (currently `0.3.75`) and license information for the generated AAR files [android/build.gradle:13, 34-39]().

## Version Management

All packages share the same version number across platforms, which is currently `0.3.75`.

| Platform | File | Current Version |
|-------------------|------|----------------|
| Python | `python/setup.py` | `0.3.75` [python/setup.py:48]() |
| Android | `android/build.gradle` | `0.3.75` [android/build.gradle:13]() |

## Build and Release Workflow

The overall build workflow can be summarized as follows:

1. **Environment Setup**: Docker images are built for specific architectures (e.g., `alphacep/kaldi-dockcross-armv7`) [travis/build-dockcross.sh:6]().
2. **Library Compilation**: The `build-wheels-dockcross.sh` script clones the repository and runs `make` with `KALDI_ROOT` [travis/build-wheels-dockcross.sh:6-8]().
3. **Artifact Collection**: Native binaries (`.so` files) and headers (`vosk_api.h`) are collected [travis/build-wheels-dockcross.sh:38]().
4. **Packaging**: Python wheels are generated using `pip wheel` [travis/build-wheels-dockcross.sh:42]().
5. **Distribution**: Android libraries are published to Maven Central using `publishToMavenCentral` [android/build.gradle:27]().

Sources:
- [travis/build-dockcross.sh:1-12]()
- [travis/build-wheels-dockcross.sh:1-42]()
- [android/build.gradle:26-29]()

---

# Page: Cross-Platform Building

# Cross-Platform Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [travis/Dockerfile.dockcross](travis/Dockerfile.dockcross)
- [travis/Dockerfile.dockcross-musl](travis/Dockerfile.dockcross-musl)
- [travis/Dockerfile.manylinux](travis/Dockerfile.manylinux)
- [travis/Dockerfile.manylinux-mkl](travis/Dockerfile.manylinux-mkl)
- [travis/Dockerfile.win](travis/Dockerfile.win)
- [travis/Dockerfile.win32](travis/Dockerfile.win32)
- [travis/Dockerfile.winaarch64](travis/Dockerfile.winaarch64)
- [travis/build-dockcross-musl.sh](travis/build-dockcross-musl.sh)
- [travis/build-dockcross.sh](travis/build-dockcross.sh)
- [travis/build-docker-mkl.sh](travis/build-docker-mkl.sh)
- [travis/build-docker-win.sh](travis/build-docker-win.sh)
- [travis/build-docker-win32.sh](travis/build-docker-win32.sh)
- [travis/build-docker-winaarch64.sh](travis/build-docker-winaarch64.sh)
- [travis/build-docker.sh](travis/build-docker.sh)
- [travis/build-wheels-dockcross.sh](travis/build-wheels-dockcross.sh)
- [travis/build-wheels-mkl.sh](travis/build-wheels-mkl.sh)
- [travis/build-wheels-win.sh](travis/build-wheels-win.sh)
- [travis/build-wheels-win32.sh](travis/build-wheels-win32.sh)
- [travis/build-wheels-winaarch64.sh](travis/build-wheels-winaarch64.sh)
- [travis/build-wheels.sh](travis/build-wheels.sh)

</details>



## Purpose and Scope

This document explains how Vosk is compiled for different operating systems and processor architectures. It details the Docker-based cross-compilation infrastructure that enables consistent builds across platforms, including specialized builds for MKL, musl/Alpine, and Windows ARM64. For Android-specific building instructions, see [Android Building](#4.2).

## Overview

Vosk uses a sophisticated cross-compilation system powered by Docker containers to create builds for multiple platforms from a single development environment. This approach ensures consistency and simplifies the maintenance of platform-specific code.

```mermaid
flowchart TD
    Source["Source Code Repository"] --> |"Cross-Compilation"| BuildSystem["Docker-based Build System"]
    
    BuildSystem --> LinuxBuilds["Linux Builds"]
    BuildSystem --> WindowsBuilds["Windows Builds"]
    
    LinuxBuilds --> Linux64["Linux x86_64 (manylinux)"]
    LinuxBuilds --> LinuxARM["Linux ARMv7 (32-bit)"]
    LinuxBuilds --> LinuxX86["Linux x86 (32-bit)"]
    LinuxBuilds --> LinuxRISCV["Linux RISC-V (64-bit)"]
    LinuxBuilds --> LinuxARM64["Linux AArch64 (64-bit)"]
    LinuxBuilds --> LinuxMusl["Linux Musl/Alpine"]
    
    WindowsBuilds --> Win64["Windows x64 (64-bit)"]
    WindowsBuilds --> Win32["Windows x86 (32-bit)"]
    WindowsBuilds --> WinARM64["Windows AArch64"]
    
    Linux64 --> |"produces"| SO64["libvosk.so"]
    LinuxMusl --> |"produces"| SOMUSL["libvosk.so (musl variant)"]
    
    Win64 --> |"produces"| DLL64["libvosk.dll + dependencies"]
    WinARM64 --> |"produces"| DLLWARM["libvosk.dll"]
    
    SO64 --> Wheels["Python Wheels"]
    SOMUSL --> Wheels
    DLL64 --> Wheels
    DLLWARM --> Wheels
```

Sources: [travis/build-dockcross.sh:1-16](), [travis/build-docker-win.sh:1-5](), [travis/build-docker-win32.sh:1-5](), [travis/build-docker-winaarch64.sh:1-5](), [travis/build-dockcross-musl.sh:1-7]()

## Docker-based Build Infrastructure

Vosk's cross-compilation system uses several Docker images as build environments:

| Platform | Docker Image | Architecture | Build Script |
|----------|--------------|--------------|-------------|
| Linux x86_64 | `manylinux2010_x86_64` | 64-bit | [travis/build-wheels.sh]() |
| Linux x86_64 (MKL) | `manylinux2010_x86_64` + MKL | 64-bit | [travis/build-wheels-mkl.sh]() |
| Linux ARMv7 | `alphacep/dockcross-linux-armv7` | 32-bit | [travis/build-wheels-dockcross.sh]() |
| Linux x86 | `dockcross/linux-x86` | 32-bit | [travis/build-wheels-dockcross.sh]() |
| Linux RISC-V | `dockcross/linux-riscv64` | 64-bit | [travis/build-wheels-dockcross.sh]() |
| Linux Musl | `alphacep/dockcross-linux-armv7-musl` | ARMv7 | [travis/build-wheels-dockcross.sh]() |
| Windows x64 | `debian:11` + MinGW | 64-bit | [travis/build-wheels-win.sh]() |
| Windows x86 | `debian:11` + MinGW | 32-bit | [travis/build-wheels-win32.sh]() |
| Windows ARM64 | `debian:11` + LLVM/MinGW | 64-bit | [travis/build-wheels-winaarch64.sh]() |

Sources: [travis/Dockerfile.manylinux:1-5](), [travis/Dockerfile.manylinux-mkl:1-5](), [travis/Dockerfile.dockcross:1-5](), [travis/Dockerfile.win:1-28](), [travis/Dockerfile.win32:1-26](), [travis/Dockerfile.winaarch64:1-30]()

## Dependency Graph and Makefile

The `src/Makefile` manages the compilation of the C++ core by linking against several upstream projects. The build relies on `KALDI_ROOT`, `OPENFST_ROOT`, and `OPENBLAS_ROOT` environment variables to locate headers and libraries.

```mermaid
graph TD
    subgraph "src/Makefile Dependency Graph"
        VOSK_SO["libvosk.so / libvosk.dll"] --> VOSK_API_CC["src/vosk_api.cc"]
        VOSK_SO --> MODEL_CC["src/model.cc"]
        VOSK_SO --> RECOGNIZER_CC["src/recognizer.cc"]
        VOSK_SO --> SPK_MODEL_CC["src/spk_model.cc"]
        
        VOSK_SO --> KALDI_LIB["Kaldi (online2, rnnlm, base)"]
        VOSK_SO --> OPENFST_LIB["OpenFST (fstngram)"]
        VOSK_SO --> MATH_LIB["OpenBLAS / MKL"]
        
        KALDI_LIB --> OPENFST_LIB
        KALDI_LIB --> MATH_LIB
    end
```

Sources: [src/Makefile:1-20](), [CMakeLists.txt:7-18](), [travis/build-wheels.sh:8-8]()

## Build Process Flow

The build process follows a consistent pattern across platforms:

1. **Environment Setup**: Docker images install toolchains (e.g., `g++-mingw-w64-x86-64`) and utilities like `cmake`, `automake`, and `libtool`.
2. **Dependency Compilation**:
    - **OpenBLAS**: Compiled with architecture-specific targets (e.g., `TARGET=NEHALEM` or `TARGET=ARMV7`).
    - **OpenFST**: Configured with `--enable-static --enable-shared --enable-lookahead-fsts`.
    - **Kaldi**: Configured with `--mathlib=OPENBLAS_CLAPACK` or `--mathlib=MKL`.
3. **Vosk Compilation**: `src/Makefile` compiles the C++ source files into a shared library.
4. **Python Packaging**: `python3 -m pip wheel` creates the final `.whl` artifact.

Sources: [travis/Dockerfile.dockcross:7-50](), [travis/Dockerfile.win:30-65](), [travis/build-wheels-dockcross.sh:1-42]()

## Platform-Specific Configurations

### Linux Manylinux & MKL
Standard Linux builds use `manylinux2010` for maximum compatibility. The MKL variant specifically enables AVX optimizations by modifying `kaldi.mk` with `-mavx -mavx2` and configuring Kaldi with `--mathlib=MKL`.

Sources: [travis/Dockerfile.manylinux-mkl:27-29](), [travis/build-docker-mkl.sh:1-5]()

### Musl / Alpine Support
Vosk supports `musl`-based distributions (like Alpine Linux) via specific dockcross images. These builds set `VOSK_VARIANT="-musl"` to distinguish the resulting artifacts.

Sources: [travis/Dockerfile.dockcross-musl:1-5](), [travis/build-wheels-dockcross.sh:17-21]()

### Windows Cross-Compilation
Windows builds use MinGW (`x86_64-w64-mingw32-g++-posix`) within a Debian container.
- **Dependencies**: The build bundles `libstdc++-6.dll`, `libgcc_s_seh-1.dll`, and `libwinpthread-1.dll`.
- **Import Library**: `EXTRA_LDFLAGS=-Wl,--out-implib,libvosk.lib` is used to generate the `.lib` file required for linking on Windows.

Sources: [travis/Dockerfile.win:60-65](), [travis/build-wheels-win.sh:8-13](), [travis/build-wheels-win32.sh:8-13]()

## Platform Detection Logic

The build scripts determine the target architecture using the `CROSS_TRIPLE` variable provided by dockcross environments:

| CROSS_TRIPLE Pattern | VOSK_MACHINE | VOSK_ARCHITECTURE |
|----------------------|--------------|-------------------|
| `*armv7-*`           | `armv7l`     | `32bit`           |
| `*i686-*`            | `x86`        | `32bit`           |
| `*aarch64-*`         | `aarch64`    | `64bit`           |
| `*riscv64-*`         | `riscv64`    | `64bit`           |

Sources: [travis/build-wheels-dockcross.sh:12-34]()

## Build Artifacts

The build process produces several types of artifacts in the `/io/wheelhouse` directory:

1. **Native Libraries**:
   - Linux: `libvosk.so`
   - Windows: `libvosk.dll` and `libvosk.lib`
   - Header file: `vosk_api.h`

2. **Python Wheels**:
   - Platform-specific wheels with appropriate tags (e.g., `vosk-linux-aarch64`).
   - Manylinux wheels are processed via `auditwheel repair` to ensure portability.

Sources: [travis/build-wheels.sh:10-23](), [travis/build-wheels-dockcross.sh:37-42](), [travis/build-wheels-win.sh:16-23]()

---

# Page: Android Building

# Android Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/build.gradle](android/build.gradle)
- [android/lib/build-vosk.sh](android/lib/build-vosk.sh)
- [android/lib/build.gradle](android/lib/build.gradle)
- [android/lib/src/main/AndroidManifest.xml](android/lib/src/main/AndroidManifest.xml)
- [android/lib/src/main/java/org/vosk/TextProcessor.java](android/lib/src/main/java/org/vosk/TextProcessor.java)
- [android/lib/src/main/java/org/vosk/android/SpeechService.java](android/lib/src/main/java/org/vosk/android/SpeechService.java)
- [android/model-en/build.gradle](android/model-en/build.gradle)
- [android/model-en/src/main/AndroidManifest.xml](android/model-en/src/main/AndroidManifest.xml)
- [android/settings.gradle](android/settings.gradle)
- [csharp/nuget/Vosk.csproj](csharp/nuget/Vosk.csproj)
- [python/setup.py](python/setup.py)
- [travis/Dockerfile.dockcross-manylinux](travis/Dockerfile.dockcross-manylinux)
- [travis/build-dockcross-manylinux.sh](travis/build-dockcross-manylinux.sh)

</details>



This page documents the process of building the Vosk speech recognition toolkit for Android platforms. It covers the build configuration, project structure, and the steps required to compile and package Vosk as an Android AAR library. For information about cross-platform building in general, see [Cross-Platform Building](#4.1).

## Overview

Vosk for Android is distributed as AAR (Android Archive) packages through Maven repositories. Building Vosk for Android involves compiling the native C/C++ code with the Android NDK and packaging it together with the Java bindings into an Android library.

```mermaid
flowchart TD
    subgraph "Android Build Process"
        NativeCode["Native C/C++ Code"]
        JavaBindings["Java Bindings"]
        BuildScript["build-vosk.sh Script"]
        GradleBuild["Gradle Build System"]

        NativeCode --> BuildScript
        BuildScript --> CompiledLib["Compiled .so Libraries"]
        JavaBindings --> GradleBuild
        CompiledLib --> GradleBuild
        GradleBuild --> AAR["Vosk Android AAR"]
        
        ModelAssets["Model Assets"] --> ModelAAR["Model AAR Packages"]
    end

    AAR --> MavenRepo["Maven Repository"]
    ModelAAR --> MavenRepo

    MavenRepo --> AndroidApp["Android Applications"]
```

Sources: [android/lib/build.gradle:1-39](), [android/model-en/build.gradle:1-43]()

## Project Structure

The Vosk Android build consists of multiple modules managed by a root project:

1.  **Main Library Module (`lib`)**: Contains the core Vosk functionality including Java wrappers and native libraries.
2.  **Model Modules (e.g., `model-en`)**: Separate modules containing acoustic models for specific languages, packaged as assets.

```mermaid
classDiagram
    class VoskAndroidProject {
        +settings.gradle
    }
    
    class LibraryModule {
        +build.gradle
        +build-vosk.sh
        +src/main/jniLibs
    }
    
    class ModelModule {
        +build.gradle
        +src/main/assets
    }
    
    class SpeechService {
        +startListening()
        +stop()
        +cancel()
        +getAudioSessionId()
    }
    
    VoskAndroidProject --> LibraryModule: includes
    VoskAndroidProject --> ModelModule: includes
    LibraryModule --> SpeechService: contains
```

Sources: [android/settings.gradle:1](), [android/lib/build.gradle:1-39](), [android/model-en/build.gradle:1-43](), [android/lib/src/main/java/org/vosk/android/SpeechService.java:32-197]()

## Library Module Configuration

The library module is configured in `android/lib/build.gradle` with the following key settings:

*   **Package namespace**: `org.vosk` [android/lib/build.gradle:6-6]()
*   **SDK versions**: 
    *   Minimum SDK: 21 (Android 5.0 Lollipop) [android/lib/build.gradle:9-9]()
    *   Target SDK: 36 [android/lib/build.gradle:10-10]()
*   **NDK version**: 28.2.13676358 [android/lib/build.gradle:14-14]()
*   **Dependencies**: Uses JNA (Java Native Access) for native code interface via `api 'net.java.dev.jna:jna:5.18.1@aar'` [android/lib/build.gradle:28-28]().

The build process triggers native compilation through the `buildVosk` task, which executes `build-vosk.sh` [android/lib/build.gradle:22-25]().

Sources: [android/lib/build.gradle:1-39]()

## Native Code Cross-Compilation

The `build-vosk.sh` script handles the complex task of cross-compiling the Kaldi stack for Android architectures (`armeabi-v7a`, `arm64-v8a`, `x86_64`, `x86`) [android/lib/build-vosk.sh:35-35]().

### Toolchain Setup
The script uses the LLVM toolchain provided by the Android NDK [android/lib/build-vosk.sh:30-32](). It configures specific compilers and flags for each architecture, such as `armv7a-linux-androideabi21-clang` for ARMv7 [android/lib/build-vosk.sh:45-46]() and `aarch64-linux-android21-clang` for ARM64 [android/lib/build-vosk.sh:55-56]().

### Dependency Graph
The script compiles the following dependencies in order:
1.  **OpenBLAS**: Compiled with `ONLY_CBLAS=1` [android/lib/build-vosk.sh:87-89]().
2.  **CLAPACK**: Cross-compiled using CMake [android/lib/build-vosk.sh:92-102]().
3.  **OpenFST**: Compiled with `-DFST_NO_DYNAMIC_LINKING` [android/lib/build-vosk.sh:106-113]().
4.  **Kaldi**: Configured with `--mathlib=OPENBLAS_CLAPACK` and `--shared` [android/lib/build-vosk.sh:117-126]().
5.  **Vosk-api**: The final `libvosk.so` is linked with `-llog` and `-static-libstdc++` [android/lib/build-vosk.sh:131-138]().

For ARM64 devices, specific linker flags are used to ensure compatibility with 16KiB page sizes: `-Wl,-z,common-page-size=4096 -Wl,-z,max-page-size=16384` [android/lib/build-vosk.sh:59-59]().

Sources: [android/lib/build-vosk.sh:1-140]()

## Model Module Configuration

Model modules (like `model-en`) package acoustic models. Key features include:

*   **Asset Generation**: A `genUUID` task creates a unique identifier for the model version [android/model-en/build.gradle:25-35]().
*   **Asset Packaging**: The model files are included in the AAR assets directory [android/model-en/build.gradle:18-22]().
*   **Maven Publishing**: Configured to publish as `com.alphacephei:vosk-model-en` [android/model-en/build.gradle:37-43]().

Sources: [android/model-en/build.gradle:1-43]()

## Maven Central Publishing

Vosk uses the `com.vanniktech:gradle-maven-publish-plugin` to handle distribution [android/build.gradle:8-8](). The root `build.gradle` defines global publishing settings:

*   **Signing**: All publications are signed [android/build.gradle:28-28]().
*   **Metadata**: POM files include Apache 2.0 license information and SCM links to the GitHub repository [android/build.gradle:32-51]().
*   **Version**: Centralized versioning (e.g., `0.3.75`) [android/build.gradle:13-13]().

Sources: [android/build.gradle:1-53]()

## Android Implementation Details

The `SpeechService` class provides the high-level API for Android applications. It manages the interaction between the Android `AudioRecord` hardware interface and the Vosk `Recognizer`.

### Audio Recording
`SpeechService` initializes an `AudioRecord` with `AudioSource.VOICE_RECOGNITION` and `CHANNEL_IN_MONO` [android/lib/src/main/java/org/vosk/android/SpeechService.java:57-60](). It supports custom `AudioRecord` instances for advanced use cases like pinning to a specific microphone [android/lib/src/main/java/org/vosk/android/SpeechService.java:101-113]().

### Threading and Callbacks
Recognition runs in a `RecognizerThread`. Results are dispatched back to the main UI thread using a `Handler(Looper.getMainLooper())` to ensure thread safety for UI updates [android/lib/src/main/java/org/vosk/android/SpeechService.java:43-43]().

```mermaid
sequenceDiagram
    participant App as "Android App"
    participant Service as "SpeechService"
    participant Recorder as "AudioRecord"
    participant Recognizer as "Vosk Recognizer"
    
    App->>Service: startListening(listener)
    Service->>Recorder: startRecording()
    
    loop Until stopped
        Recorder->>Service: audio buffer
        Service->>Recognizer: acceptWaveForm(buffer)
        alt Result Available
            Recognizer->>Service: getResult()
            Service->>App: onResult(json)
        end
    end
    
    App->>Service: stop()
    Service->>Recorder: stop()
    Recognizer->>Service: getFinalResult()
    Service->>App: onFinalResult(json)
```

Sources: [android/lib/src/main/java/org/vosk/android/SpeechService.java:32-197]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/demo/test_ffmpeg.js](nodejs/demo/test_ffmpeg.js)
- [nodejs/demo/test_microphone.js](nodejs/demo/test_microphone.js)
- [nodejs/demo/test_simple.js](nodejs/demo/test_simple.js)
- [nodejs/demo/test_simple_async.js](nodejs/demo/test_simple_async.js)
- [nodejs/demo/test_speaker.js](nodejs/demo/test_speaker.js)
- [nodejs/demo/test_srt.js](nodejs/demo/test_srt.js)
- [python/example/test_empty.py](python/example/test_empty.py)
- [python/example/test_ffmpeg.py](python/example/test_ffmpeg.py)
- [python/example/test_microphone.py](python/example/test_microphone.py)
- [python/example/test_simple.py](python/example/test_simple.py)
- [python/example/test_speaker.py](python/example/test_speaker.py)
- [python/example/test_srt.py](python/example/test_srt.py)
- [python/example/test_text.py](python/example/test_text.py)
- [python/example/test_words.py](python/example/test_words.py)

</details>



This page provides practical examples showcasing how to use the Vosk API for various speech recognition tasks across different programming languages. It demonstrates common usage patterns and implementation techniques to help developers integrate Vosk into their applications.

For detailed API documentation, see [Language Bindings](#3). For advanced features and customization, see [Advanced Topics](#6).

## Basic Recognition

The most fundamental use case is processing an audio file to convert speech to text.

### Logic Flow: File Recognition
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio File (WAV)"]
        B["Transcription Text"]
    end

    subgraph "Code Entity Space"
        C["Model(lang)"]
        D["KaldiRecognizer(model, rate)"]
        E["AcceptWaveform(data)"]
        F["Result() / FinalResult()"]
    end

    A --> C
    C --> D
    D --> E
    E -- "returns true (end of sil)" --> F
    E -- "returns false (partial)" --> G["PartialResult()"]
    F --> B
    G --> B
```
Sources: [python/example/test_simple.py:1-35](), [nodejs/demo/test_simple.js:1-43]()

The basic speech recognition workflow follows these steps:

1.  **Load Model**: Load an acoustic model for the target language.
2.  **Initialize Recognizer**: Create a `KaldiRecognizer` with the model and audio sample rate.
3.  **Process Chunks**: Process audio in manageable chunks (typically 4000-8000 samples).
4.  **Retrieve Results**: Retrieve recognition results in JSON format.

For details, see [Basic Recognition](#5.1).

### Python Implementation
In Python, the implementation first loads a model and initializes a recognizer:
[python/example/test_simple.py:16-24]()

Then it processes audio chunks and retrieves results:
[python/example/test_simple.py:26-35]()

### Node.js Implementation
The Node.js implementation follows a similar pattern using streams:
[nodejs/demo/test_simple.js:19-43]()

### Grammar-Based Recognition
For improved accuracy in specific domains, you can constrain recognition to a specific set of words or phrases by providing a JSON array to the `KaldiRecognizer` constructor [python/example/test_words.py:17-19](). The grammar can be dynamically updated during recognition using `SetGrammar` [python/example/test_words.py:27]().

## Microphone Input

Real-time speech recognition from microphone input is a common requirement for interactive applications.

### Logic Flow: Streaming Input
```mermaid
graph LR
    subgraph "Hardware Space"
        MIC["Microphone Device"]
    end

    subgraph "Code Entity Space"
        SD["sd.RawInputStream / mic package"]
        Q["queue.Queue / micInputStream"]
        REC["KaldiRecognizer.AcceptWaveform()"]
        RES["rec.PartialResult()"]
    end

    MIC --> SD
    SD -- "callback" --> Q
    Q -- "data chunk" --> REC
    REC -- "streaming" --> RES
```
Sources: [python/example/test_microphone.py:23-83](), [nodejs/demo/test_microphone.js:18-32]()

The microphone input workflow:
1.  Initialize audio capture using a platform-specific library like `sounddevice` (Python) or `mic` (Node.js).
2.  Stream audio data in small chunks.
3.  Process each chunk with `AcceptWaveform`.
4.  Display `PartialResult` during speech and `Result` when speech segments complete.

For details, see [Microphone Input](#5.2).

## Speaker Identification

Vosk can identify speakers by extracting x-vector embeddings and comparing them.

### Logic Flow: Speaker Identification
```mermaid
graph TD
    subgraph "Entity Space"
        SM["SpkModel(path)"]
        KR["KaldiRecognizer"]
        VEC["x-vector (JSON 'spk')"]
    end

    KR -- "SetSpkModel(SM)" --> KR
    KR -- "AcceptWaveform()" --> VEC
    VEC -- "cosine_dist()" --> Match["Speaker Match"]
```
Sources: [python/example/test_speaker.py:24-78](), [nodejs/demo/test_speaker.js:24-53]()

The speaker identification workflow:
1.  Load both a `Model` and a `SpkModel` [python/example/test_speaker.py:25-26]().
2.  Attach the speaker model using `SetSpkModel` [python/example/test_speaker.py:29]().
3.  Extract speaker embeddings (x-vectors) from the JSON result field `spk` [python/example/test_speaker.py:65-66]().
4.  Compare embeddings using cosine distance [python/example/test_speaker.py:53-56]().

For details, see [Speaker Identification](#5.3).

## Batch Processing

For processing multiple audio files efficiently, Vosk supports batching, particularly useful with GPU acceleration.

The batch processing workflow:
1.  Load a `BatchModel` once to be shared across tasks.
2.  Process multiple files in parallel using `BatchRecognizer`.
3.  Use asynchronous processing to handle multiple files concurrently.

For details, see [Batch Processing](#5.4).

## Subtitle Generation

Vosk can generate timestamped subtitles (SRT/WebVTT) from audio or video files by utilizing word-level timestamps.

### Python Subtitle Example
The Python example uses `rec.SrtResult(stream)` to generate SRT content directly from a subprocess stream:
[python/example/test_srt.py:12-21]()

### Node.js Subtitle Example
The Node.js implementation manually groups words from the `result` array into lines of a specific length (e.g., 7 words per line):
[nodejs/demo/test_srt.js:29-82]()

For details, see [Subtitle Generation](#5.5).

## Common Options and Parameters

| Option | Method | Description |
|--------|--------|-------------|
| Words with timestamps | `SetWords(True)` | Enable word-level timestamps in results [python/example/test_simple.py:23]() |
| Partial words | `SetPartialWords(True)` | Include words in partial results [python/example/test_simple.py:24]() |
| Speaker identification | `SetSpkModel(spk_model)` | Attach speaker model to recognizer [python/example/test_speaker.py:29]() |
| Alternative hypotheses | `setMaxAlternatives(10)` | Return multiple recognition hypotheses [nodejs/demo/test_simple.js:30]() |
| Logging level | `SetLogLevel(0)` | Control verbosity of debug output [python/example/test_simple.py:9]() |

Sources: [python/example/test_simple.py](), [python/example/test_speaker.py](), [nodejs/demo/test_simple.js]()

---

# Page: Basic Recognition

# Basic Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c/Makefile](c/Makefile)
- [c/test_vosk.c](c/test_vosk.c)
- [c/test_vosk_speaker.c](c/test_vosk_speaker.c)
- [go/batch.go](go/batch.go)
- [go/batch_example/README.md](go/batch_example/README.md)
- [go/batch_example/test_batch.go](go/batch_example/test_batch.go)
- [go/example/test_simple.go](go/example/test_simple.go)
- [go/go.mod](go/go.mod)
- [go/vosk.go](go/vosk.go)
- [python/example/test_empty.py](python/example/test_empty.py)
- [python/example/test_ffmpeg.py](python/example/test_ffmpeg.py)
- [python/example/test_srt.py](python/example/test_srt.py)
- [python/example/test_text.py](python/example/test_text.py)
- [ruby/Rakefile](ruby/Rakefile)
- [ruby/bin/console](ruby/bin/console)
- [ruby/bin/setup](ruby/bin/setup)
- [ruby/example/test.wav](ruby/example/test.wav)
- [ruby/example/test_simple.rb](ruby/example/test_simple.rb)

</details>



This page provides a comprehensive guide to performing basic speech recognition with Vosk across multiple programming languages. We'll cover how to process audio files for speech recognition with code examples and explanations of the key components. For real-time microphone input recognition, see [Microphone Input](#5.2). For speaker identification, see [Speaker Identification](#5.3).

## Core Recognition Workflow

The basic speech recognition process in Vosk follows a loop pattern where audio chunks are fed into a recognizer until the end of the stream.

### Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserAudio["User Speech (Audio File)"]
        Transcript["Text Transcript (JSON)"]
    end

    subgraph "Code Entity Space"
        VoskModel["VoskModel / Model"]
        VoskRec["VoskRecognizer / KaldiRecognizer"]
        AcceptWaveform["AcceptWaveform(data)"]
        Result["Result()"]
        FinalResult["FinalResult()"]
    end

    UserAudio --> AcceptWaveform
    VoskModel --> VoskRec
    AcceptWaveform -- "returns 1 (Silence/Endpoint)" --> Result
    AcceptWaveform -- "returns 0 (Partial)" --> PartialResult["PartialResult()"]
    AcceptWaveform -- "Loop until EOF" --> AcceptWaveform
    AcceptWaveform --> FinalResult
    Result --> Transcript
    FinalResult --> Transcript
```

The core workflow involves:
1. Loading an acoustic model via `vosk_model_new` or language-specific `Model` class.
2. Creating a recognizer with the model and a specific sample rate.
3. Processing audio data in chunks (typically 3200-8000 bytes) using `AcceptWaveform`.
4. Retrieving recognition results when an utterance is complete or at the end of the file.

Sources: [python/example/test_simple.py:16-35](), [go/example/test_simple.go:21-63](), [c/test_vosk_speaker.c:9-24]()

## Implementation by Language

### Python
Python uses the `vosk` package which wraps the C API. The `KaldiRecognizer` class handles the state machine for recognition.

```python
from vosk import Model, KaldiRecognizer
import json

model = Model(lang="en-us")
rec = KaldiRecognizer(model, 16000)

with open("test.wav", "rb") as wf:
    wf.read(44) # Skip WAV header
    while True:
        data = wf.read(4000)
        if len(data) == 0:
            break
        if rec.AcceptWaveform(data):
            print(rec.Result())
    print(rec.FinalResult())
```
Sources: [python/example/test_text.py:8-28](), [python/example/test_simple.py:16-35]()

### Go
The Go binding uses CGo to interface with `libvosk`. It provides `VoskModel` and `VoskRecognizer` structs.

| Function | Role | Source |
| :--- | :--- | :--- |
| `vosk.NewModel(path)` | Loads the acoustic model | [go/vosk.go:17-23]() |
| `vosk.NewRecognizer(model, rate)` | Initializes the recognition engine | [go/vosk.go:79-83]() |
| `rec.AcceptWaveform(buf)` | Feeds bytes to the engine | [go/vosk.go:139-144]() |
| `rec.Result()` | Returns JSON for a completed utterance | [go/vosk.go:147-149]() |

Example usage in Go:
[go/example/test_simple.go:21-63]()

### C
The C API is the foundation for all other bindings. It requires manual memory management using `free` functions.

```c
VoskModel *model = vosk_model_new("model");
VoskRecognizer *recognizer = vosk_recognizer_new(model, 16000.0);

// Inside read loop:
int final = vosk_recognizer_accept_waveform(recognizer, buf, nread);
if (final) {
    printf("%s\n", vosk_recognizer_result(recognizer));
}
// After loop:
printf("%s\n", vosk_recognizer_final_result(recognizer));

vosk_recognizer_free(recognizer);
vosk_model_free(model);
```
Sources: [c/test_vosk_speaker.c:9-28](), [c/Makefile:1-16]()

## Key Functions and Classes

### The AcceptWaveform Loop
The function `vosk_recognizer_accept_waveform` (or its language equivalents) is the engine's heartbeat. It returns an integer status:
* **1**: A silence or "endpoint" was detected. A full result is now available via `Result()`.
* **0**: The engine is still processing. Partial results are available via `PartialResult()`.

Sources: [go/vosk.go:139-144](), [python/example/test_ffmpeg.py:24-29]()

### Result Types
Vosk provides three primary methods to retrieve text, all returning JSON strings:

1.  **`PartialResult()`**: Returns current hypothesis while the user is still speaking. [go/vosk.go:152-154]()
2.  **`Result()`**: Returns the best hypothesis after a silence is detected. [go/vosk.go:147-149]()
3.  **`FinalResult()`**: Returns the remaining hypothesis at the end of the stream, even if no silence was detected. [go/vosk.go:158-160]()

## Advanced Input Handling

### Processing with FFmpeg
To process non-WAV files (MP3, OGG, etc.), Vosk can ingest data from an FFmpeg pipe. This avoids temporary files and handles resampling automatically.

```python
# Example of piping FFmpeg output to Vosk
with subprocess.Popen(["ffmpeg", "-loglevel", "quiet", "-i", sys.argv[1],
                        "-ar", "16000", "-ac", "1", "-f", "s16le", "-"],
                        stdout=subprocess.PIPE) as process:
    while True:
        data = process.stdout.read(4000)
        if len(data) == 0: break
        rec.AcceptWaveform(data)
```
Sources: [python/example/test_ffmpeg.py:15-29](), [python/example/test_srt.py:16-21]()

### Subtitle Generation (SRT)
Vosk includes built-in support for generating SRT subtitles via the `SrtResult` method, which handles the timing and formatting of the recognition results.
Sources: [python/example/test_srt.py:12-21]()

## Configuration Options

| Method | Description | Source |
| :--- | :--- | :--- |
| `SetWords(bool)` | Includes per-word confidence and timestamps in JSON output. | [go/vosk.go:119-121]() |
| `SetPartialWords(bool)` | Includes word timestamps in partial results. | [go/vosk.go:124-126]() |
| `SetLogLevel(int)` | Controls Kaldi's internal logging verbosity. | [go/vosk.go:168-170]() |
| `GPUInit()` | Initializes CUDA for GPU-accelerated models. | [go/vosk.go:173-175]() |

Sources: [go/vosk.go:113-180](), [python/example/test_simple.py:6-10]()

---

# Page: Microphone Input

# Microphone Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/demo/test_ffmpeg.js](nodejs/demo/test_ffmpeg.js)
- [nodejs/demo/test_microphone.js](nodejs/demo/test_microphone.js)
- [nodejs/demo/test_simple.js](nodejs/demo/test_simple.js)
- [nodejs/demo/test_simple_async.js](nodejs/demo/test_simple_async.js)
- [nodejs/demo/test_speaker.js](nodejs/demo/test_speaker.js)
- [nodejs/demo/test_srt.js](nodejs/demo/test_srt.js)
- [python/example/test_microphone.py](python/example/test_microphone.py)
- [python/example/test_simple.py](python/example/test_simple.py)
- [python/example/test_speaker.py](python/example/test_speaker.py)
- [python/example/test_words.py](python/example/test_words.py)

</details>



## Purpose and Scope

This document explains how to set up and use live microphone input with the Vosk speech recognition system. It covers capturing real-time audio from microphones in both Python and Node.js, passing the audio data to the Vosk recognition engine, and processing the results. For processing pre-recorded audio files, see [Basic Recognition](5.1).

## Overview

Real-time speech recognition with microphone input follows a consistent pattern across languages:

1.  Initialize a Vosk model and recognizer.
2.  Set up microphone capture with appropriate parameters.
3.  Feed audio chunks to the recognizer as they become available via `AcceptWaveform`.
4.  Process partial results during speech and final results at silence/endpoints.

The diagram below illustrates this workflow:

### Real-Time Audio Data Flow
```mermaid
flowchart LR
    subgraph "Audio Input"
        mic["Microphone"] --> capture["Audio Capture Library"]
    end
    
    subgraph "Processing"
        capture --> audioData["Raw Audio Chunks"]
        audioData --> recognizer["KaldiRecognizer.AcceptWaveform()"]
        recognizer --> |"JSON results"| results["Recognition Results"]
    end
    
    subgraph "Initialization"
        model["Model(lang=...)"] --> recognizer
        params["Sample Rate\nAudio Format"] --> recognizer
    end
    
    results --> |"Partial"| partial["PartialResult()"]
    results --> |"Final"| final["Result()/FinalResult()"]
```
Sources: [python/example/test_microphone.py:1-89](), [nodejs/demo/test_microphone.js:1-46]()

## Audio Format Requirements

Vosk has specific requirements for audio input:
- Mono channel (1 channel)
- 16-bit Signed Integer PCM
- Sample rate matching the model's expected rate (typically 16000 Hz or 8000 Hz)

The microphone capture setup must ensure these requirements are met to avoid distorted recognition.

## Python Implementation

### Required Dependencies

- `vosk`: The main speech recognition library.
- `sounddevice`: For capturing audio from the microphone.
- `queue`: For buffering audio data between the audio thread and the processing loop.

### Architecture

The Python implementation uses a producer-consumer pattern. The `sounddevice.RawInputStream` runs in a separate thread, pushing data into a `queue.Queue`, while the main thread pulls from the queue to process data with `KaldiRecognizer`.

```mermaid
classDiagram
    class Model {
        +__init__(lang="en-us")
    }
    
    class KaldiRecognizer {
        +__init__(model, sample_rate)
        +AcceptWaveform(data)
        +Result()
        +PartialResult()
        +FinalResult()
    }
    
    class SoundDevice {
        +RawInputStream(samplerate, blocksize, device, dtype, channels, callback)
    }
    
    class Queue {
        +put(item)
        +get()
    }
    
    Model --> KaldiRecognizer : initializes
    SoundDevice ..> Queue : "callback() puts bytes"
    Queue --> KaldiRecognizer : "main loop gets data"
```
Sources: [python/example/test_microphone.py:10-14](), [python/example/test_microphone.py:69-83]()

### Implementation Details

1.  **Initialize Audio Queue and Callback**: The `callback` function is called by the audio library for every new block of audio. It puts the raw bytes into the thread-safe `q`.
    [python/example/test_microphone.py:14-27]()
2.  **Model Loading**: The `Model` is loaded by language name or path.
    [python/example/test_microphone.py:59-62]()
3.  **Recognizer Setup**: `KaldiRecognizer` is instantiated with the model and the sample rate obtained from the audio device.
    [python/example/test_microphone.py:75-75]()
4.  **Streaming Loop**: The `with sd.RawInputStream` block manages the microphone lifecycle. Inside, `q.get()` blocks until data is available, which is then passed to `rec.AcceptWaveform(data)`.
    [python/example/test_microphone.py:69-83]()

### Command-Line Options
The `test_microphone.py` script provides utility arguments for hardware selection:
- `-l`, `--list-devices`: Calls `sd.query_devices()` to show available hardware IDs. [python/example/test_microphone.py:31-35]()
- `-d`, `--device`: Allows targeting a specific numeric ID or name substring. [python/example/test_microphone.py:45-46]()
- `-m`, `--model`: Selects the language model. [python/example/test_microphone.py:50-50]()

## Node.js Implementation

### Required Dependencies

- `vosk`: Node.js bindings.
- `mic`: A wrapper for system-level audio capture (e.g., `arecord`, `sox`).

### Architecture

The Node.js implementation leverages the Event-Driven nature of the platform. The `mic` library provides a `ReadableStream` that emits `data` events containing audio buffers.

```mermaid
classDiagram
    class Model {
        +constructor(path)
        +free()
    }
    
    class Recognizer {
        +constructor(options)
        +acceptWaveform(data)
        +result()
        +partialResult()
        +free()
    }
    
    class MicInstance {
        +getAudioStream()
        +start()
        +stop()
    }
    
    Model --> Recognizer : "passed to constructor"
    MicInstance --> Recognizer : "feeds data events"
```
Sources: [nodejs/demo/test_microphone.js:1-46]()

### Implementation Details

1.  **Initialization**: The `Model` and `Recognizer` are created. Note that `SAMPLE_RATE` is manually defined or passed in options.
    [nodejs/demo/test_microphone.js:15-16]()
2.  **Microphone Configuration**: The `mic` instance is configured for 1 channel and the target sample rate.
    [nodejs/demo/test_microphone.js:18-23]()
3.  **Event Handling**: The `data` event on `micInputStream` serves as the entry point for recognition.
    [nodejs/demo/test_microphone.js:27-32]()
4.  **Cleanup**: When `SIGINT` (Ctrl+C) is received, the microphone is stopped, and the recognizer/model are freed to prevent memory leaks.
    [nodejs/demo/test_microphone.js:34-46]()

## Understanding Results

The `KaldiRecognizer` returns two types of results during microphone streaming:

| Method | Output Format | Description |
| :--- | :--- | :--- |
| `PartialResult()` | `{"partial": "..."}` | Real-time hypothesis that changes as more audio arrives. [python/example/test_microphone.py:81]() |
| `Result()` | `{"text": "..."}` | The finalized transcription once silence/endpoint is detected. [python/example/test_microphone.py:79]() |
| `FinalResult()` | `{"text": "..."}` | The last remaining buffer of text when the stream ends. [python/example/test_microphone.py:35]() |

In both Python and Node.js, `AcceptWaveform` returns a boolean. If `true`, it indicates a silence/endpoint was reached, and a full `Result()` is available. [python/example/test_microphone.py:78-81](), [nodejs/demo/test_microphone.js:28-31]()

## Advanced Microphone Features

### Speaker Identification
You can integrate speaker identification into a microphone stream by attaching a `SpkModel` to the recognizer.
1.  Load the speaker model: `spk_model = SpkModel("model-spk")`.
2.  Set it on the recognizer: `rec.SetSpkModel(spk_model)`.
3.  The `Result()` JSON will then include an `"spk"` field containing the x-vector fingerprint.
Sources: [python/example/test_speaker.py:26-29](), [python/example/test_speaker.py:65-66]()

### Grammar Restriction
For command-and-control scenarios, you can restrict the microphone input to a specific set of phrases using a JSON list. This significantly improves accuracy for short commands.
```python
rec = KaldiRecognizer(model, samplerate, '["turn on the light", "turn off the light", "[unk]"]')
```
Sources: [python/example/test_words.py:17-19]()

## Common Challenges

1.  **Sample Rate Mismatch**: If the microphone `samplerate` does not match the `KaldiRecognizer` initialization rate, the audio will sound sped up or slowed down to the engine, causing poor recognition. [python/example/test_microphone.py:54-57]()
2.  **Buffer Sizes**: Using a `blocksize` that is too large (e.g., > 1 second of audio) will increase latency. Using one that is too small may increase CPU overhead. The Python example uses 8000 samples (0.5s at 16kHz). [python/example/test_microphone.py:69]()
3.  **Blocking IO**: In Node.js, for high-throughput or parallel streams, `acceptWaveformAsync` should be used to avoid blocking the event loop. [nodejs/demo/test_simple_async.js:30-30]()

---

# Page: Speaker Identification

# Speaker Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/demo/test_ffmpeg.js](nodejs/demo/test_ffmpeg.js)
- [nodejs/demo/test_microphone.js](nodejs/demo/test_microphone.js)
- [nodejs/demo/test_simple.js](nodejs/demo/test_simple.js)
- [nodejs/demo/test_simple_async.js](nodejs/demo/test_simple_async.js)
- [nodejs/demo/test_speaker.js](nodejs/demo/test_speaker.js)
- [nodejs/demo/test_srt.js](nodejs/demo/test_srt.js)
- [python/example/test_ep.py](python/example/test_ep.py)
- [python/example/test_microphone.py](python/example/test_microphone.py)
- [python/example/test_simple.py](python/example/test_simple.py)
- [python/example/test_speaker.py](python/example/test_speaker.py)
- [python/example/test_words.py](python/example/test_words.py)
- [src/language_model.cc](src/language_model.cc)
- [src/recognizer.cc](src/recognizer.cc)
- [src/recognizer.h](src/recognizer.h)

</details>



This document explains how to use the speaker identification capabilities in Vosk API. It covers the underlying components, integration with speech recognition, and practical examples. For information about basic speech recognition, see [Basic Recognition](5.1).

## Overview

Vosk's speaker identification system provides the ability to identify and compare speakers across audio recordings. The system works by extracting speaker embeddings (x-vectors) from audio and comparing them using cosine distance to determine if they represent the same speaker.

Speaker identification in Vosk allows you to:
- Extract speaker-specific characteristics from audio.
- Compare different speakers using mathematical distance metrics.
- Identify the same speaker across multiple recordings.
- Integrate speaker identification with standard speech recognition.

Sources: [python/example/test_speaker.py:1-78](), [src/recognizer.h:89-91]()

## Architecture and Components

### Speaker Identification System Structure

```mermaid
graph TD
    Audio["Audio Input"] --> Recognizer["Recognizer"]
    Model["Model"] --> Recognizer
    SpkModel["SpkModel"] --> Recognizer
    Recognizer --> RecResults["Recognition Results"]
    Recognizer --> Embeddings["Speaker Embeddings (x-vectors)"]
    Embeddings --> Comparison["Speaker Comparison (cosine distance)"]
    Comparison --> Identification["Speaker Identification"]
```

The speaker identification process is integrated with the main speech recognition pipeline through the following components:

1.  **SpkModel**: Loads and manages the speaker identification neural network.
2.  **Recognizer**: The C++ class that integrates both speech recognition and speaker identification logic.
3.  **X-vectors**: High-dimensional speaker embeddings extracted during recognition.
4.  **Cosine Distance**: Mathematical metric used to compare speaker embeddings.

Sources: [src/recognizer.h:43-117](), [src/recognizer.cc:74-100](), [python/example/test_speaker.py:24-29]()

### Component Interaction

```mermaid
classDiagram
    class Model {
        +Ref()
        +Unref()
    }
    
    class SpkModel {
        +Ref()
        +Unref()
        +spkvector_mfcc_opts
    }
    
    class Recognizer {
        -SpkModel* spk_model_
        -OnlineBaseFeature* spk_feature_
        +Recognizer(Model* model, float sample_frequency, SpkModel* spk_model)
        +SetSpkModel(SpkModel* spk_model)
        +AcceptWaveform(const char* data, int len)
        +Result()
        +FinalResult()
        -GetSpkVector(Vector& out_xvector, int* frames)
    }
    
    Recognizer o-- Model : references
    Recognizer o-- SpkModel : references for speaker ID
```

The `SpkModel` loads a neural network specifically trained to extract speaker embeddings from audio features. The underlying C++ implementation in `Recognizer` handles:

-   Loading the speaker neural network model via the `Recognizer` constructor [src/recognizer.cc:74-100]().
-   Preprocessing the audio with MFCC feature extraction using `spk_feature_` (an `OnlineMfcc` instance) [src/recognizer.cc:96]().
-   Generating x-vector embeddings during recognition via the private `GetSpkVector` method [src/recognizer.h:72]().

Sources: [src/recognizer.h:17-117](), [src/recognizer.cc:74-100](), [python/example/test_speaker.py:9-29]()

## Using Speaker Identification

### Loading Speaker Models

To use speaker identification, you need to download a specialized speaker model from the Vosk website. Speaker models are separate from regular speech recognition models.

```mermaid
flowchart TD
    Download["Download Speaker Model"]
    Extract["Extract Model Files"]
    LoadModel["Load Model in Code"]
    
    Download --> Extract
    Extract --> LoadModel
    
    subgraph "Speaker Model Directory"
        NeuralNet["final.ext.raw\n(Neural Network)"]
        Mean["mean.vec\n(Normalization Mean)"]
        Transform["transform.mat\n(Normalization Transform)"]
        Config["mfcc.conf\n(Feature Extraction Config)"]
    end
    
    LoadModel --> |"SpkModel(model_path)"| SpkModelInstance["SpkModel Instance"]
```

The model path should point to a directory containing the speaker model files. In Python, the model is loaded using the `SpkModel` class [python/example/test_speaker.py:26](). In Node.js, the `SpeakerModel` class is used [nodejs/demo/test_speaker.js:25]().

Sources: [python/example/test_speaker.py:11-17](), [nodejs/demo/test_speaker.js:25]()

### Integrating with Speech Recognition

There are two ways to integrate speaker identification with speech recognition:

1.  **Constructor Injection**: Pass the speaker model directly when creating a recognizer.
    -   Python: `rec = KaldiRecognizer(model, sample_rate, spk_model)` [python/example/test_speaker.py:27]().
    -   C++: `Recognizer(Model *model, float sample_frequency, SpkModel *spk_model)` [src/recognizer.cc:74]().

2.  **Post-Initialization**: Set the speaker model after creating the recognizer.
    -   Python: `rec.SetSpkModel(spk_model)` [python/example/test_speaker.py:29]().
    -   Node.js: `rec.setSpkModel(speakerModel)` [nodejs/demo/test_speaker.js:39]().
    -   C++: `void Recognizer::SetSpkModel(SpkModel *spk_model)` [src/recognizer.h:50]().

Sources: [python/example/test_speaker.py:26-29](), [src/recognizer.cc:74-100](), [nodejs/demo/test_speaker.js:38-39]()

### Processing Audio for Speaker Identification

The process for extracting speaker information follows the standard recognition loop:

1.  Create a recognizer with a speaker model.
2.  Process audio in chunks using `AcceptWaveform()`.
3.  Retrieve results that include speaker embeddings.

When using speaker identification, the JSON result contains an additional `"spk"` field (the x-vector) and `"spk_frames"` (the number of frames used) [python/example/test_speaker.py:65-68]().

Sources: [python/example/test_speaker.py:58-78](), [src/recognizer.h:57-62]()

### Comparing Speakers

Vosk uses cosine distance to compare speaker embeddings. The following implementation uses `numpy` to calculate the distance:

```python
def cosine_dist(x, y):
    nx = np.array(x)
    ny = np.array(y)
    return 1 - np.dot(nx, ny) / np.linalg.norm(nx) / np.linalg.norm(ny)
```

Interpretation of cosine distance:
-   **Values closer to 0**: More likely the same speaker.
-   **Values closer to 2**: Different speakers.
-   **Thresholds**: Typical values are between 0.3 and 0.6, depending on the application requirements.

Sources: [python/example/test_speaker.py:53-56](), [python/example/test_speaker.py:67-68]()

## Example Code Walkthrough

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Model as "Model"
    participant SpkModel as "SpkModel"
    participant Recognizer as "Recognizer"
    participant Audio as "Audio Stream"
    
    App->>Model: Create model (lang="en-us")
    App->>SpkModel: Create speaker model (path)
    App->>Recognizer: Create with model, sample_rate
    App->>Recognizer: SetSpkModel(spk_model)
    
    loop Process Audio
        App->>Audio: Read audio chunk
        App->>Recognizer: AcceptWaveform(data)
        Recognizer-->>App: Return results with speaker embeddings
    end
    
    App->>App: Compare embeddings with cosine_dist()
```

### Key Steps in the Process (Python)

1.  **Load Models**:
    ```python
    model = Model(lang="en-us")
    spk_model = SpkModel("model-spk")
    ```
2.  **Initialize Recognizer**:
    ```python
    rec = KaldiRecognizer(model, wf.getframerate())
    rec.SetSpkModel(spk_model)
    ```
3.  **Process and Extract**:
    ```python
    if rec.AcceptWaveform(data):
        res = json.loads(rec.Result())
        if "spk" in res:
            distance = cosine_dist(reference_sig, res["spk"])
    ```

Sources: [python/example/test_speaker.py:24-78]()

## Performance Considerations

For optimal speaker identification results:

-   **Audio Length**: Utterances longer than 4 seconds give better x-vectors [python/example/test_speaker.py:70-71]().
-   **Speaker Samples**: Maintain a database of known speaker fingerprints (x-vectors) for comparison [python/example/test_speaker.py:31-33]().
-   **Frame Count**: The `spk_frames` value in the result indicates reliability; more frames generally mean more accurate embeddings [python/example/test_speaker.py:68]().
-   **Pipeline Management**: The `Recognizer` drops the feature pipeline every 10 minutes of continuous processing to save memory, which may cause a minor accuracy drop [src/recognizer.cc:162-168]().

Sources: [python/example/test_speaker.py:70-71](), [src/recognizer.cc:162-190]()

## Common Use Cases

-   **Speaker Verification**: Confirming if a voice matches a previously enrolled speaker fingerprint [python/example/test_speaker.py:31-33]().
-   **Speaker Diarization**: Determining who spoke when in a multi-speaker recording.
-   **Voice Biometrics**: Using voice as an authentication factor.
-   **Audio Indexing**: Organizing recordings by speaker identity.

Sources: [python/example/test_speaker.py:31-51]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_alternatives.py](python/example/test_alternatives.py)
- [python/example/test_gpu_batch.py](python/example/test_gpu_batch.py)
- [python/example/test_nlsml.py](python/example/test_nlsml.py)
- [python/test/transcribe_scp.py](python/test/transcribe_scp.py)
- [src/batch_model.cc](src/batch_model.cc)
- [src/batch_model.h](src/batch_model.h)
- [src/batch_recognizer.cc](src/batch_recognizer.cc)
- [src/batch_recognizer.h](src/batch_recognizer.h)

</details>



## Purpose and Scope

This document describes the batch processing capabilities of the Vosk API, which enables efficient speech recognition for multiple audio files or large audio datasets using GPU acceleration. Batch processing is particularly useful for transcription projects that involve large volumes of audio data where real-time processing is not required.

For information about basic speech recognition of individual files, see [Basic Recognition](5.1). For real-time microphone input processing, see [Microphone Input](5.2).

## Batch Processing Overview

Batch processing in Vosk allows for efficient parallel processing of audio data using GPU acceleration. Unlike the standard `KaldiRecognizer` which processes audio sequentially, the batch processing system uses CUDA to process multiple audio chunks simultaneously, significantly improving throughput for large transcription tasks.

### System Architecture and Data Flow

The batch system is built around the `CudaOnlinePipelineDynamicBatcher`, which schedules work for the `BatchedThreadedNnet3CudaOnlinePipeline`.

```mermaid
flowchart TD
    subgraph "Batch Processing System"
        BM["BatchModel (src/batch_model.h)"]
        BR["BatchRecognizer (src/batch_recognizer.h)"]
        DB["CudaOnlinePipelineDynamicBatcher"]
        CP["BatchedThreadedNnet3CudaOnlinePipeline"]
    end

    Audio["Audio Files"] --> BR
    BR -- "Push(chunk)" --> DB
    BM -- "Owns" --> DB
    BM -- "Owns" --> CP
    DB -- "Schedules" --> CP
    CP -- "Lattice Callback" --> BR
    BR -- "Result Queue" --> Results["JSON/NLSML Output"]
```

Sources: `[src/batch_recognizer.h:15-54]()`, `[src/batch_recognizer.cc:15-41]()`, `[src/batch_model.h:43-69]()`

## Key Components

### BatchModel

The `BatchModel` class manages the lifecycle of the GPU-based decoding pipeline. It loads the acoustic model (`final.mdl`), the HCLG graph (`HCLG.fst`), and symbol tables. It also configures the CUDA pipeline with parameters such as `max_batch_size` (default 32) and `num_channels` (default 600).

- **Configuration**: It reads settings from `conf/model.conf` and `conf/mfcc.conf` `[src/batch_model.cc:28-76]()`.
- **Resource Management**: It initializes the `BatchedThreadedNnet3CudaOnlinePipeline` and the `CudaOnlinePipelineDynamicBatcher` `[src/batch_model.cc:104-110]()`.
- **Synchronization**: Provides `WaitForCompletion()` to block until all pending GPU tasks are finished `[src/batch_model.cc:132-135]()`.

### BatchRecognizer

The `BatchRecognizer` class is the per-stream interface for batch processing.

- **Resampling**: Every recognizer contains a `LinearResample` instance to convert input audio to the 16kHz required by the model `[src/batch_recognizer.cc:27-30]()`.
- **Chunking**: It buffers incoming audio and pushes it to the `BatchModel` in fixed-size chunks defined by the pipeline `[src/batch_recognizer.cc:165-171]()`.
- **Callbacks**: It sets up a lattice callback on the CUDA pipeline to receive recognition results asynchronously `[src/batch_recognizer.cc:138-150]()`.

Sources: `[src/batch_recognizer.h:28-53]()`, `[src/batch_recognizer.cc:21-36]()`, `[src/batch_model.cc:23-114]()`

## Implementation Details

### Audio Processing Pipeline

When `AcceptWaveform` is called, the data follows this path:
1. **Conversion**: Input `short` data is converted to `BaseFloat` `[src/batch_recognizer.cc:153-155]()`.
2. **Resampling**: `resampler_->Resample` ensures the frequency is 16kHz `[src/batch_recognizer.cc:158]()`.
3. **Buffering**: The resampled data is appended to `buffer_` `[src/batch_recognizer.cc:160-162]()`.
4. **Batching**: While the buffer exceeds `samples_per_chunk_`, the `dynamic_batcher_->Push` method is called with a `CorrelationID` unique to the recognizer instance `[src/batch_recognizer.cc:165-171]()`.

### Result Generation

Results are generated in `PushLattice` once the GPU pipeline returns a `CompactLattice`.
- **Word Alignment**: The lattice is aligned using `WordAlignLattice` and `WordBoundaryInfo` `[src/batch_recognizer.cc:47-48]()`.
- **MBR Decoding**: `MinimumBayesRisk` is used to extract the best path, confidences, and timings `[src/batch_recognizer.cc:50-54]()`.
- **Formatting**: Results are serialized to either JSON or NLSML and pushed to the internal `results_` queue `[src/batch_recognizer.cc:80-105]()`.

Sources: `[src/batch_recognizer.cc:43-107]()`, `[src/batch_recognizer.cc:153-181]()`

## Usage Examples

### GPU Batch Recognition (Python)

The script `test_gpu_batch.py` demonstrates high-performance processing by managing multiple file descriptors and recognizers in a single loop.

```python
# Initialization
GpuInit()
model = BatchModel("model")
recs = [BatchRecognizer(model, 16000) for x in fnames]

# Feeding loop
for i, fd in enumerate(fds):
    data = fd.read(8000)
    if len(data) == 0:
        recs[i].FinishStream()
    else:
        recs[i].AcceptWaveform(data)

# Synchronization
model.Wait()

# Result retrieval
res = recs[i].Result()
```

Sources: `[python/example/test_gpu_batch.py:11-51]()`

### SCP-based Transcription (CPU Multiprocessing)

For systems without GPU support, `transcribe_scp.py` shows how to use a standard `multiprocessing.Pool` to process multiple files in parallel on the CPU.

```python
def recognize(line):
    uid, fn = line.split()
    wf = wave.open(fn, "rb")
    rec = KaldiRecognizer(model, wf.getframerate())
    # ... standard AcceptWaveform loop ...
    return uid + text

p = Pool(8)
texts = p.map(recognize, open(sys.argv[1]).readlines())
```

Sources: `[python/test/transcribe_scp.py:7-34]()`

## Performance Considerations

To maximize throughput in batch mode:
1. **Saturation**: Ensure enough `BatchRecognizer` instances are active to saturate the GPU `max_batch_size` `[src/batch_model.cc:70]()`.
2. **Memory**: The `num_channels` parameter (default 600) limits the total concurrent streams to prevent GPU out-of-memory errors `[src/batch_model.cc:71]()`.
3. **Chunking**: Processing audio in chunks (e.g., 8000 bytes) allows the GPU to work on early parts of a file while later parts are still being read `[python/example/test_gpu_batch.py:32-37]()`.

Sources: `[src/batch_model.cc:69-74]()`, `[python/example/test_gpu_batch.py:57-61]()`

## Format Options

The `BatchRecognizer` supports two primary output formats, toggled via `SetNLSML(bool)`.

| Format | Structure | Call Site |
| :--- | :--- | :--- |
| **JSON** | `{"result": [...], "text": "..."}` | `[src/batch_recognizer.cc:83-105]()` |
| **NLSML** | `<?xml...><result><interpretation>...</result>` | `[src/batch_recognizer.cc:58-80]()` |

Sources: `[src/batch_recognizer.cc:109-112]()`, `[python/example/test_nlsml.py:18]()`

---

# Page: Subtitle Generation

# Subtitle Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nodejs/demo/test_ffmpeg.js](nodejs/demo/test_ffmpeg.js)
- [nodejs/demo/test_microphone.js](nodejs/demo/test_microphone.js)
- [nodejs/demo/test_simple.js](nodejs/demo/test_simple.js)
- [nodejs/demo/test_simple_async.js](nodejs/demo/test_simple_async.js)
- [nodejs/demo/test_speaker.js](nodejs/demo/test_speaker.js)
- [nodejs/demo/test_srt.js](nodejs/demo/test_srt.js)
- [python/example/test_empty.py](python/example/test_empty.py)
- [python/example/test_ffmpeg.py](python/example/test_ffmpeg.py)
- [python/example/test_reset.py](python/example/test_reset.py)
- [python/example/test_srt.py](python/example/test_srt.py)
- [python/example/test_text.py](python/example/test_text.py)
- [python/example/test_webvtt.py](python/example/test_webvtt.py)
- [python/vosk/transcriber/cli.py](python/vosk/transcriber/cli.py)
- [python/vosk/transcriber/transcriber.py](python/vosk/transcriber/transcriber.py)

</details>



## Purpose and Scope

This document explains how to use Vosk to generate subtitles from audio and video files. The Vosk API provides functionality to automatically create time-aligned subtitles in SRT (SubRip Text) and WebVTT formats. It covers implementation using the built-in `SrtResult` method, manual subtitle construction from word-level timestamps, and the high-level `Transcriber` pipeline for batch processing.

## Overview of Subtitle Generation Process

Subtitle generation converts media files into formatted text files with accurate timestamps. The process leverages Vosk's word-level timing capabilities to map recognized text to specific time offsets in the audio stream.

```mermaid
flowchart LR
    subgraph "Input"
        Media["Media File\n(Audio/Video)"]
    end

    subgraph "Code Entity Space"
        FFMPEG["subprocess.Popen\n(ffmpeg)"]
        Recognition["KaldiRecognizer\nAcceptWaveform"]
        TimingExtraction["JSON Result\n['result']"]
        Formatting["format_result()\n(srt/webvtt)"]
    end

    subgraph "Output"
        SRT["SRT/WebVTT\nSubtitle File"]
    end

    Media --> FFMPEG
    FFMPEG --> |"16kHz Mono PCM"| Recognition
    Recognition --> |"Words with 'start'/'end'"| TimingExtraction
    TimingExtraction --> Formatting
    Formatting --> SRT
```
Sources: [python/example/test_srt.py:1-21](), [python/vosk/transcriber/transcriber.py:114-118]()

## Implementation Strategies

### 1. Built-in SRT Generation (`SrtResult`)
The `KaldiRecognizer.SrtResult` method is the most direct way to generate subtitles. It accepts a stream and internally handles the recognition loop and SRT formatting.

```python
model = Model(lang="en-us")
rec = KaldiRecognizer(model, SAMPLE_RATE)
rec.SetWords(True) # Required for timing

with subprocess.Popen(["ffmpeg", "-loglevel", "quiet", "-i", sys.argv[1],
                       "-ar", str(SAMPLE_RATE), "-ac", "1", "-f", "s16le", "-"],
                       stdout=subprocess.PIPE).stdout as stream:
    print(rec.SrtResult(stream))
```
Sources: [python/example/test_srt.py:12-21]()

### 2. Manual Subtitle Construction (WebVTT/SRT)
For more control, such as custom line lengths or WebVTT formatting, developers can iterate over the JSON results. The `KaldiRecognizer.Result()` returns a JSON string containing a `result` list where each entry has `word`, `start`, and `end` keys.

```mermaid
classDiagram
    class KaldiRecognizer {
        +SetWords(bool)
        +AcceptWaveform(bytes)
        +Result() string
        +FinalResult() string
        +SrtResult(stream) string
    }
    class Transcriber {
        +recognize_stream(rec, stream)
        +format_result(result, words_per_line)
        +resample_ffmpeg(infile)
    }
    class SubtitleEntry {
        +word: string
        +start: float
        +end: float
        +conf: float
    }
    KaldiRecognizer ..> SubtitleEntry : returns via JSON
    Transcriber --> KaldiRecognizer : manages
```
Sources: [python/vosk/transcriber/transcriber.py:25-48](), [python/example/test_webvtt.py:44-54]()

#### WebVTT Example
In WebVTT generation, timestamps are formatted as `HH:MM:SS.mmm`. The logic involves grouping recognized words into captions based on a maximum word count (e.g., `WORDS_PER_LINE = 7`).
Sources: [python/example/test_webvtt.py:12-26](), [python/example/test_webvtt.py:44-54]()

## Audio Pipeline with FFmpeg

Vosk requires raw 16-bit Mono PCM audio. The `Transcriber` class uses `subprocess.Popen` to create an asynchronous resampling pipeline.

| Parameter | Value | Description |
|-----------|-------|-------------|
| `-ar` | 16000 | Sets the sample rate to 16kHz. |
| `-ac` | 1 | Downmixes audio to a single channel (mono). |
| `-f` | s16le | Outputs raw 16-bit little-endian PCM. |
| `-` | N/A | Directs output to `stdout` for pipe reading. |

Sources: [python/vosk/transcriber/transcriber.py:114-118](), [python/example/test_ffmpeg.py:15-18]()

## Advanced Transcriber Pipeline

The `vosk-transcriber` utility provides a high-level `Transcriber` class that supports multi-format output and parallel processing.

### Multi-Format Support
The `format_result` function in `transcriber.py` handles three main output types:
*   **SRT**: Uses the `srt` library to compose subtitles from word groups.
*   **TXT**: Concatenates recognized text fields.
*   **JSON**: Produces a detailed monologue schema including confidence scores (`conf`) and word-level metadata.

Sources: [python/vosk/transcriber/transcriber.py:74-112]()

### Parallel Processing
The system can process multiple files in parallel using `multiprocessing.dummy.Pool` (for local processing) or `asyncio` (for server-based recognition).
*   **Local Pool**: `pool_worker` initializes a `KaldiRecognizer`, runs the FFmpeg stream, and writes the result to a file.
*   **Server Worker**: `server_worker` connects via `websockets` to a Vosk server, sending audio chunks and receiving JSON results asynchronously.

Sources: [python/vosk/transcriber/transcriber.py:125-155](), [python/vosk/transcriber/transcriber.py:156-185]()

## Command Line Interface (CLI)

The `vosk-transcriber` CLI allows users to specify models by name or language and choose the output format.

```bash
# Example CLI Usage
vosk-transcriber -i input.mp4 -t srt -o output.srt --lang en-us
```
Sources: [python/vosk/transcriber/cli.py:12-43]()

## Summary of Subtitle Formats

| Format | Implementation | Metadata |
|--------|----------------|----------|
| **SRT** | `rec.SrtResult()` or `srt.compose()` | Sequential IDs, `-->` separator, comma for decimals. |
| **WebVTT** | `webvtt.Caption()` | Web-standard, dot for decimals, supports styling. |
| **JSON** | `json.dumps(monologues)` | Full metadata including `conf` (confidence) per word. |

Sources: [python/vosk/transcriber/transcriber.py:76-111](), [python/example/test_webvtt.py:43-60]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_alternatives.py](python/example/test_alternatives.py)
- [python/example/test_gpu_batch.py](python/example/test_gpu_batch.py)
- [python/example/test_nlsml.py](python/example/test_nlsml.py)
- [python/example/test_reset.py](python/example/test_reset.py)
- [python/example/test_webvtt.py](python/example/test_webvtt.py)
- [python/test/transcribe_scp.py](python/test/transcribe_scp.py)
- [python/vosk/transcriber/cli.py](python/vosk/transcriber/cli.py)
- [python/vosk/transcriber/transcriber.py](python/vosk/transcriber/transcriber.py)
- [training/README.md](training/README.md)
- [training/RESULTS](training/RESULTS)
- [training/RESULTS.txt](training/RESULTS.txt)
- [training/cmd.sh](training/cmd.sh)

</details>



This page covers advanced functionality and specialized features of the Vosk API beyond basic speech recognition. Here we explore tools for production use cases including the built-in transcription system, performance optimization with GPU acceleration, and methods to customize Vosk's behavior for specific applications.

For basic usage and core components, see [Core Components](#2). For language-specific implementation details, see [Language Bindings](#3).

## Transcriber Tool

The Vosk Transcriber tool is a complete audio transcription system built on top of the core Vosk functionality. It provides an easy-to-use command-line interface for batch processing audio files and producing formatted output.

### Overview and Architecture

The Transcriber uses FFmpeg for audio preprocessing, enabling it to handle virtually any audio format. It supports multiple output formats and can process files in parallel for efficiency.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["CLI Arguments Parser"]
        TaskGenerator["Task Generator"]
    end
    
    subgraph "Transcription Engine"
        Transcriber["Transcriber Class"]
        FFmpeg["FFmpeg Processor"]
        VoskEngine["Vosk Recognition Engine"]
        OutputFormatter["Output Formatter"]
    end
    
    subgraph "Output Formats"
        TXT["Plain Text"]
        SRT["SRT Subtitles"]
        JSON["JSON Format"]
    end
    
    CLI --> TaskGenerator
    TaskGenerator --> Transcriber
    Transcriber --> FFmpeg
    FFmpeg --> VoskEngine
    VoskEngine --> OutputFormatter
    OutputFormatter --> TXT
    OutputFormatter --> SRT
    OutputFormatter --> JSON

    classDef nocolor stroke:#333,stroke-width:1px;
    class CLI,TaskGenerator,Transcriber,FFmpeg,VoskEngine,OutputFormatter,TXT,SRT,JSON nocolor;
```
Sources: [python/vosk/transcriber/cli.py:11-46](), [python/vosk/transcriber/transcriber.py:18-23]()

### Command-Line Usage

The Transcriber tool has a comprehensive command-line interface for specifying input/output files, model selection, and processing parameters.

```bash
# Basic usage with model and input file
python -m vosk.transcriber --model /path/to/model --input audio.mp3

# Specify output file and format
python -m vosk.transcriber --model /path/to/model --input audio.mp3 --output transcript.srt --output-type srt

# Process a directory of files with 4 parallel tasks
python -m vosk.transcriber --model /path/to/model --input audio_dir/ --output output_dir/ --tasks 4
```

Key command-line options:

| Option | Description |
|--------|-------------|
| `--model`, `-m` | Path to the Vosk model directory |
| `--model-name`, `-n` | Select model by name (alternative to path) |
| `--lang`, `-l` | Select model by language code (default: en-us) |
| `--input`, `-i` | Audio file or directory to process |
| `--output`, `-o` | Output file or directory |
| `--output-type`, `-t` | Output format: txt, srt, or json |
| `--tasks`, `-ts` | Number of parallel recognition tasks |
| `--server`, `-s` | Use remote server for recognition (e.g., ws://localhost:2700) |

For details, see [Transcriber Tool](#6.1).

Sources: [python/vosk/transcriber/cli.py:12-46]()

### Processing Pipeline

The Transcriber uses a multi-step pipeline to convert audio to formatted text, utilizing either a local `Pool` for parallel processing or `asyncio` for WebSocket server modes.

```mermaid
sequenceDiagram
    participant CLI as "CLI"
    participant Transcriber as "Transcriber"
    participant FFmpeg as "FFmpeg"
    participant VoskRecognizer as "KaldiRecognizer"
    participant Formatter as "Result Formatter"
    
    CLI->>Transcriber: Create task list
    loop For each file in task list
        Transcriber->>FFmpeg: Resample audio (16kHz, mono)
        FFmpeg->>Transcriber: Stream PCM audio
        loop For each audio chunk
            Transcriber->>VoskRecognizer: AcceptWaveform(chunk)
            VoskRecognizer->>Transcriber: Return recognition results
        end
        Transcriber->>Formatter: Format results
        Formatter->>Transcriber: Return formatted output
        Transcriber->>CLI: Write output file
    end
```
Sources: [python/vosk/transcriber/transcriber.py:25-49](), [python/vosk/transcriber/transcriber.py:74-112](), [python/vosk/transcriber/transcriber.py:187-198]()

## GPU Acceleration

For high-throughput applications, Vosk provides GPU acceleration capabilities through CUDA integration. This significantly improves processing speed, especially for batch processing of multiple audio files.

### BatchModel and BatchRecognizer

The primary components for GPU-accelerated speech recognition are `BatchModel` and `BatchRecognizer`. These interface with the `kaldi-cudadecoder` to offload acoustic processing to the GPU.

```mermaid
classDiagram
    class BatchModel {
        +Wait()
        -LoadModel()
    }
    
    class BatchRecognizer {
        +AcceptWaveform(data)
        +FinishStream()
        +Result()
        -ProcessBatch()
    }
    
    class GpuInit {
        +Initialize CUDA
    }
    
    GpuInit <-- BatchModel
    BatchModel <-- BatchRecognizer
```
Sources: [python/example/test_gpu_batch.py:6-19]()

### GPU Processing Flow

GPU-accelerated batch processing differs from standard processing by requiring an explicit synchronization call to the GPU device via `model.Wait()`.

```mermaid
flowchart TD
    subgraph "Initialization"
        GpuInit["GpuInit()"] --> ModelLoad["BatchModel creation"]
        ModelLoad --> RecognizerInit["BatchRecognizer creation for each stream"]
    end
    
    subgraph "Processing Loop"
        InputData["Read audio data"] --> FeedData["Feed data to recognizers"]
        FeedData --> WaitForGPU["model.Wait() - Wait for CUDA processing"]
        WaitForGPU --> RetrieveResults["Retrieve results from recognizers"]
        RetrieveResults --> CheckComplete["Check if all streams complete"]
        CheckComplete -->|"No"| InputData
        CheckComplete -->|"Yes"| Finish["Processing complete"]
    end

    classDef nocolor stroke:#333,stroke-width:1px;
    class GpuInit,ModelLoad,RecognizerInit,InputData,FeedData,WaitForGPU,RetrieveResults,CheckComplete,Finish nocolor;
```
For details, see [GPU Acceleration](#6.2).

Sources: [python/example/test_gpu_batch.py:11-52]()

## Customization and Advanced Features

Vosk provides several features to customize recognition behavior, including grammar restrictions and alternative hypothesis generation.

### Multiple Recognition Alternatives

For applications requiring different interpretation options, Vosk can provide multiple alternative transcriptions with confidence scores using `SetMaxAlternatives`.

```python
rec = KaldiRecognizer(model, sample_rate)
rec.SetMaxAlternatives(10)  # Get up to 10 alternative transcriptions
rec.SetWords(True)
```
Sources: [python/example/test_alternatives.py:17-19]()

### NLSML Output Format

Natural Language Semantics Markup Language (NLSML) is an XML-based format often used in voice applications to provide semantic context.

Sources: [python/example/test_nlsml.py:17-18]()

### Recognition State Management

For streaming applications, it's sometimes necessary to reset the recognizer state using `Reset()` when a specific keyword or pattern is detected in `PartialResult()`.

Sources: [python/example/test_reset.py:31-33]()

For details on grammar-restricted recognition and dynamic updates, see [Customization](#6.3).

## Model Training

Vosk models are based on the Kaldi toolkit. The `training/` directory provides a structured environment for building custom models, from data preparation to TDNN chain model training.

### Training Pipeline Stages

The training process is orchestrated by `run.sh` and consists of several discrete stages:

1.  **Data Preparation**: Formatting datasets for Kaldi consumption.
2.  **MFCC Extraction**: Extracting Mel-frequency cepstral coefficients.
3.  **Acoustic Model Training**: Training GMM-based models (monophone, triphone).
4.  **TDNN Chain Training**: Training modern Time-Delay Neural Networks using i-vectors.
5.  **Decoding and Evaluation**: Calculating Word Error Rate (WER).

```mermaid
flowchart LR
    Data["Data Prep"] --> MFCC["MFCC Extraction"]
    MFCC --> GMM["GMM Training"]
    GMM --> TDNN["TDNN Chain Training"]
    TDNN --> Decode["Decoding & WER"]

    classDef nocolor stroke:#333,stroke-width:1px;
    class Data,MFCC,GMM,TDNN,Decode nocolor;
```
For details, see [Model Training](#6.4).

Sources: [training/README.md:10-17](), [training/README.md:68-108]()

---

# Page: Transcriber Tool

# Transcriber Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_reset.py](python/example/test_reset.py)
- [python/example/test_webvtt.py](python/example/test_webvtt.py)
- [python/vosk/transcriber/__init__.py](python/vosk/transcriber/__init__.py)
- [python/vosk/transcriber/cli.py](python/vosk/transcriber/cli.py)
- [python/vosk/transcriber/transcriber.py](python/vosk/transcriber/transcriber.py)

</details>



## Purpose and Scope

The Transcriber Tool is a high-level utility within the Vosk ecosystem designed for end-to-end audio transcription. It automates the pipeline of audio resampling, speech-to-text conversion, and output formatting into standard types like SRT or JSON. The system is implemented primarily in Python and provides both a Command Line Interface (CLI) and a reusable `Transcriber` class. It supports local execution using `KaldiRecognizer` and remote execution via a WebSocket server.

Sources: [python/vosk/transcriber/transcriber.py:1-201](), [python/vosk/transcriber/cli.py:1-89]()

## Architecture and Data Flow

The tool bridges the gap between raw audio files and structured text data by orchestrating external tools like FFmpeg and core Vosk components.

### System Mapping: Natural Language to Code Entities
The following diagram maps high-level system requirements to specific code entities within the `vosk-api` repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Audio File (MP3, WAV, etc.)"]
        Parallel["Parallel Processing"]
        Net["Network Recognition"]
        Fmt["Output Formatting"]
    end

    subgraph "Code Entity Space"
        FFmpeg["resample_ffmpeg() / resample_ffmpeg_async()"]
        Pool["multiprocessing.dummy.Pool / asyncio.gather"]
        WS["recognize_stream_server() / websockets"]
        Format["format_result()"]
        Rec["vosk.KaldiRecognizer"]
    end

    Input --> FFmpeg
    Parallel --> Pool
    Net --> WS
    Fmt --> Format
    FFmpeg -.-> Rec
```
Sources: [python/vosk/transcriber/transcriber.py:18-201](), [python/vosk/transcriber/cli.py:71-86]()

### Internal Logic Flow
The Transcriber operates by spawning FFmpeg as a subprocess to pipe raw PCM data into the recognition engine.

```mermaid
flowchart TD
    A["cli.main()"] --> B["Transcriber.process_task_list()"]
    B --> C{Server Mode?}
    
    C -- "No (Local)" --> D["process_task_list_pool()"]
    D --> E["pool_worker()"]
    E --> F["resample_ffmpeg()"]
    F --> G["recognize_stream()"]
    G --> H["KaldiRecognizer.AcceptWaveform()"]
    
    C -- "Yes (WebSocket)" --> I["process_task_list_server()"]
    I --> J["server_worker()"]
    J --> K["resample_ffmpeg_async()"]
    K --> L["recognize_stream_server()"]
    L --> M["websockets.connect()"]
    
    H --> N["format_result()"]
    M --> N
    N --> O["Write to File / Stdout"]
```
Sources: [python/vosk/transcriber/transcriber.py:25-71](), [python/vosk/transcriber/transcriber.py:114-123](), [python/vosk/transcriber/transcriber.py:156-201]()

## Key Components

### Transcriber Class
The `Transcriber` class [python/vosk/transcriber/transcriber.py:18-201]() encapsulates the recognition logic. It is initialized with an `args` object containing model paths and configuration settings [python/vosk/transcriber/transcriber.py:20-23]().

- **recognize_stream**: A synchronous loop that reads from an FFmpeg pipe and calls `rec.AcceptWaveform(data)` [python/vosk/transcriber/transcriber.py:25-48]().
- **recognize_stream_server**: An asynchronous version that streams data to a WebSocket endpoint [python/vosk/transcriber/transcriber.py:50-71]().
- **format_result**: Converts raw JSON results from the recognizer into `srt`, `txt`, or a custom `json` schema [python/vosk/transcriber/transcriber.py:74-112]().

### Parallelization Strategies
The tool handles multiple files differently depending on the mode:
1.  **Local Mode**: Uses `multiprocessing.dummy.Pool` to run `pool_worker` in parallel threads [python/vosk/transcriber/transcriber.py:13]().
2.  **Server Mode**: Uses `asyncio` with a `Queue` and multiple `server_worker` tasks created via `asyncio.create_task` [python/vosk/transcriber/transcriber.py:187-191]().

Sources: [python/vosk/transcriber/transcriber.py:125-154](), [python/vosk/transcriber/transcriber.py:156-186]()

## Audio Pipeline and FFmpeg
Vosk requires specific audio parameters (typically 16kHz, mono, 16-bit PCM). The transcriber uses `subprocess.Popen` to invoke FFmpeg:
- **Local**: `resample_ffmpeg` uses `shlex.split` to prepare a command that outputs to `stdout` for reading [python/vosk/transcriber/transcriber.py:114-118]().
- **Server**: `resample_ffmpeg_async` uses `asyncio.create_subprocess_shell` for non-blocking I/O [python/vosk/transcriber/transcriber.py:120-123]().

Sources: [python/vosk/transcriber/transcriber.py:114-123]()

## Output Formats

| Format | Implementation Logic | Key Features |
| :--- | :--- | :--- |
| **SRT** | Uses `srt.Subtitle` and `srt.compose` [python/vosk/transcriber/transcriber.py:77-91]() | Configurable `words_per_line` (default 7), timestamps. |
| **TXT** | Concatenates `part["text"]` [python/vosk/transcriber/transcriber.py:93-96]() | Simple plaintext output. |
| **JSON** | Custom schema with `monologues` and `terms` [python/vosk/transcriber/transcriber.py:98-111]() | Includes confidence scores and word-level timestamps. |
| **WebVTT** | External example using `webvtt.Caption` [python/example/test_webvtt.py:43-54]() | Standard WebVTT format for web players. |

Sources: [python/vosk/transcriber/transcriber.py:74-112](), [python/example/test_webvtt.py:43-60]()

## CLI Usage and Configuration

The `cli.py` module [python/vosk/transcriber/cli.py:1-89]() provides the entry point. It parses arguments using `argparse` and determines if the input is a single file or a directory.

### Key Arguments
- `--model` / `-m`: Path to the local model [python/vosk/transcriber/cli.py:15-16]().
- `--server` / `-s`: WebSocket server URL (e.g., `ws://localhost:2700`) [python/vosk/transcriber/cli.py:18-19]().
- `--tasks` / `-ts`: Concurrency level for parallel processing [python/vosk/transcriber/cli.py:42-43]().
- `--output-type` / `-t`: Choice of `txt`, `srt`, or `json` [python/vosk/transcriber/cli.py:39-40]().

Sources: [python/vosk/transcriber/cli.py:12-47]()

## Performance Monitoring
The tool calculates and logs the **Real-Time Factor (xRT)** for every processed file. This is computed by comparing the elapsed wall-clock time against the total audio duration derived from `tot_samples` and the `SAMPLE_RATE` [python/vosk/transcriber/transcriber.py:151-153](), [python/vosk/transcriber/transcriber.py:183-185]().

Sources: [python/vosk/transcriber/transcriber.py:151-154](), [python/vosk/transcriber/transcriber.py:183-186]()

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/example/test_alternatives.py](python/example/test_alternatives.py)
- [python/example/test_gpu_batch.py](python/example/test_gpu_batch.py)
- [python/example/test_nlsml.py](python/example/test_nlsml.py)
- [python/test/transcribe_scp.py](python/test/transcribe_scp.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/batch_model.cc](src/batch_model.cc)
- [src/batch_model.h](src/batch_model.h)
- [src/batch_recognizer.cc](src/batch_recognizer.cc)
- [src/batch_recognizer.h](src/batch_recognizer.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)

</details>



This document explains how to use GPU acceleration in the Vosk speech recognition toolkit to significantly improve processing speed, especially for batch processing of audio files. For basic speech recognition without GPU acceleration, see [Basic Recognition](#5.1). For batch processing without GPU acceleration, see [Batch Processing](#5.4).

## Overview of GPU Acceleration in Vosk

Vosk provides GPU acceleration support through the CUDA platform, allowing speech recognition tasks to be offloaded to NVIDIA GPUs. This can dramatically improve processing speed, especially for batch processing of multiple audio files simultaneously.

The GPU acceleration in Vosk is primarily implemented through the `BatchModel` and `BatchRecognizer` classes, which work together with a CUDA pipeline to process audio in parallel on the GPU.

```mermaid
flowchart TD
    subgraph "GPU Acceleration System"
        BatchModel["BatchModel (src/batch_model.h)"]
        BatchRecognizer["BatchRecognizer (src/batch_recognizer.h)"]
        DynamicBatcher["CudaOnlinePipelineDynamicBatcher (kaldi-cudadecoder)"]
        CudaPipeline["BatchedThreadedNnet3CudaOnlinePipeline (kaldi-cudadecoder)"]
        GPU["NVIDIA GPU"]
    end
    
    AudioInput["Audio Input"] --> BatchRecognizer
    BatchRecognizer --> DynamicBatcher
    BatchModel --> DynamicBatcher
    BatchModel --> CudaPipeline
    DynamicBatcher --> CudaPipeline
    CudaPipeline --> GPU
    GPU --> Results["Recognition Results"]
    Results --> BatchRecognizer
```

Sources: [src/batch_recognizer.cc:21-30](), [src/batch_model.h:64-65](), [src/vosk_api.cc:206-221]()

## Key Components for GPU Acceleration

### BatchModel

The `BatchModel` class is the central component that manages GPU resources. It initializes the `BatchedThreadedNnet3CudaOnlinePipeline` and the `CudaOnlinePipelineDynamicBatcher` which distribute workloads. It loads models from a specific directory structure including `am/final.mdl` and `graph/HCLG.fst` [src/batch_model.cc:32-33]().

### BatchRecognizer

The `BatchRecognizer` class processes audio data and sends it to the GPU. Each instance has a unique `CorrelationID` (stored as `id_`) to track its stream within the batcher [src/batch_recognizer.cc:24-25]().

```mermaid
classDiagram
    class BatchModel {
        +VoskBatchModel* vosk_batch_model_new(char*)
        +WaitForCompletion()
        -cuda_pipeline_ : BatchedThreadedNnet3CudaOnlinePipeline*
        -dynamic_batcher_ : CudaOnlinePipelineDynamicBatcher*
        -samples_per_chunk_ : int32
    }
    
    class BatchRecognizer {
        +BatchRecognizer(BatchModel*, float)
        +AcceptWaveform(char*, int)
        +FinishStream()
        +FrontResult()
        +Pop()
        -PushLattice(CompactLattice&, float)
        -resampler_ : LinearResample*
        -buffer_ : Vector~BaseFloat~
    }
    
    BatchModel <-- BatchRecognizer : model_
```

Sources: [src/batch_model.h:43-69](), [src/batch_recognizer.h:28-53](), [src/vosk_api.h:223-260]()

## Setting Up GPU Acceleration

### Dependencies
GPU support requires the `kaldi-cudadecoder` and `kaldi-cudafeat` libraries, which are linked during the build process if `HAVE_CUDA=1` is set in the Makefile [src/Makefile:93-105]().

### Initializing GPU Support
Before using GPU acceleration, you must initialize the global CUDA device context and, optionally, per-thread contexts.

- `vosk_gpu_init()`: Selects the GPU and allows multithreading [src/vosk_api.cc:206-214]().
- `vosk_gpu_thread_init()`: Instantiates the `CuDevice` for the calling thread [src/vosk_api.cc:216-221]().

In Python, these are wrapped in `GpuInit()` [python/example/test_gpu_batch.py:6]().

Sources: [src/vosk_api.cc:206-221](), [python/example/test_gpu_batch.py:11-12]()

## Using GPU Acceleration for Batch Recognition

The typical workflow for GPU-accelerated batch processing involves feeding audio chunks to multiple recognizers and periodically waiting for the GPU to catch up.

```mermaid
sequenceDiagram
    participant App as "test_gpu_batch.py"
    participant BR as "BatchRecognizer"
    participant BM as "BatchModel"
    participant GPU as "CuDevice / CUDA Pipeline"
    
    App->>GPU: vosk_gpu_init()
    App->>BM: vosk_batch_model_new("model")
    App->>BR: vosk_batch_recognizer_new(model, 16000)
    
    loop While audio data remains
        App->>BR: vosk_batch_recognizer_accept_waveform(data)
        BR->>BM: dynamic_batcher_->Push(id, chunk)
        App->>BM: vosk_batch_model_wait()
        BM->>GPU: WaitForCompletion()
        GPU-->>BR: Lattice Callback
        BR->>BR: PushLattice()
        App->>BR: vosk_batch_recognizer_front_result()
    end
    
    App->>BR: vosk_batch_recognizer_finish_stream()
```

Sources: [python/example/test_gpu_batch.py:26-50](), [src/vosk_api.cc:262-280](), [src/batch_recognizer.cc:165-171]()

## Implementation Details

### Audio Processing Flow
1. **Resampling**: `BatchRecognizer` uses `LinearResample` to convert input to 16kHz [src/batch_recognizer.cc:27-29]().
2. **Chunking**: Data is accumulated in `buffer_` until it reaches `samples_per_chunk_` (defined by the pipeline) [src/batch_recognizer.cc:160-171]().
3. **Pushing**: Chunks are pushed to `dynamic_batcher_` using the recognizer's `id_` [src/batch_recognizer.cc:167-168]().

### Result Processing
The `BatchModel` sets a `LatticeCallback` on the `cuda_pipeline_`. When the GPU completes a segment, it returns a `CompactLattice` [src/batch_recognizer.cc:138-149]().
The `PushLattice` method then:
1. Performs word alignment using `WordAlignLattice` [src/batch_recognizer.cc:47-48]().
2. Calculates Minimum Bayes Risk (MBR) for confidences [src/batch_recognizer.cc:50-54]().
3. Formats the output as JSON or NLSML and stores it in the `results_` queue [src/batch_recognizer.cc:80-105]().

Sources: [src/batch_recognizer.cc:42-107](), [src/batch_recognizer.cc:115-181]()

## Performance Considerations

GPU performance is optimized by:
- **Dynamic Batching**: The `CudaOnlinePipelineDynamicBatcher` combines requests from multiple `BatchRecognizer` instances into single GPU kernels.
- **Memory Management**: The `BatchModel` configures `max_batch_size` (default 32) and `num_channels` (default 600) to balance throughput and VRAM [src/batch_model.cc:70-71]().
- **Feature Extraction**: `use_gpu_feature_extraction` is enabled by default in the `BatchModel` config [src/batch_model.cc:73]().

Sources: [src/batch_model.cc:69-73](), [python/example/test_gpu_batch.py:57-61]()

## Common Issues and Troubleshooting

- **No GPU Support**: If Vosk is compiled without CUDA, `vosk_batch_model_new` returns `NULL` [src/vosk_api.cc:225-229]().
- **Sample Rate Mismatch**: `BatchRecognizer` expects the input rate to match the constructor argument; internal resampling converts it to 16kHz for the model [src/batch_recognizer.cc:27-30]().
- **Pending Chunks**: Use `vosk_batch_recognizer_get_num_pending_chunks` to monitor if the GPU is falling behind the input stream [src/vosk_api.cc:282-285]().

Sources: [src/vosk_api.cc:223-285](), [src/batch_recognizer.cc:199-202]()

---

# Page: Customization

# Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/lib/src/main/java/org/vosk/LibVosk.java](android/lib/src/main/java/org/vosk/LibVosk.java)
- [android/lib/src/main/java/org/vosk/Recognizer.java](android/lib/src/main/java/org/vosk/Recognizer.java)
- [java/lib/src/main/java/org/vosk/LibVosk.java](java/lib/src/main/java/org/vosk/LibVosk.java)
- [java/lib/src/main/java/org/vosk/Recognizer.java](java/lib/src/main/java/org/vosk/Recognizer.java)
- [java/lib/src/test/java/org/vosk/test/DecoderTest.java](java/lib/src/test/java/org/vosk/test/DecoderTest.java)
- [python/example/test_ep.py](python/example/test_ep.py)
- [python/example/test_itn.py](python/example/test_itn.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/language_model.cc](src/language_model.cc)
- [src/recognizer.cc](src/recognizer.cc)
- [src/recognizer.h](src/recognizer.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)

</details>



This document explains how to customize Vosk speech recognition to enhance performance for specific use cases. Customization in Vosk involves modifying models, grammars, recognition parameters, and text processing behavior to adapt the system to your specific needs.

## Overview of Customization Options

Vosk provides multiple ways to tailor the speech recognition system to your requirements:

1.  **Model Selection**: Choose from different pre-trained acoustic models.
2.  **Grammar-based Recognition**: Constrain recognition to specific phrases via JSON phrase lists.
3.  **Dynamic Grammar Updates**: Change the active vocabulary on-the-fly using `SetGrm`.
4.  **Inverse Text Normalization (ITN)**: Format spoken numbers, dates, and symbols using the `Processor`/`TextProcessor` API.
5.  **Endpointer Configuration**: Adjust speech detection thresholds and delays.
6.  **N-best Alternatives**: Retrieve multiple recognition hypotheses.

Title: Customization Data Flow
```mermaid
flowchart TB
    subgraph "Vosk Customization Options"
        A["Model Selection"]
        B["Grammar-based Recognition"]
        C["Inverse Text Normalization (ITN)"]
        D["Endpointer Settings"]
        E["N-best Alternatives"]
    end
    
    User -->|"Select language/domain"| A
    User -->|"JSON Phrase Lists"| B
    User -->|"Processor/TextProcessor"| C
    User -->|"Adjust speech detection"| D
    User -->|"SetMaxAlternatives"| E
    
    A & B & C & D & E -->|"Enhanced Result"| Recognition["vosk_recognizer_result"]
```
Sources: [src/vosk_api.h:120-139](), [src/vosk_api.h:268-283](), [src/vosk_api.h:222-243](), [python/vosk/__init__.py:171-187]()

## Model Selection and Vocabulary Discovery

Vosk supports loading acoustic models from the filesystem or automatically downloading them by language code.

### Vocabulary Lookup
You can check if a specific word exists in the model's vocabulary using `vosk_model_find_word`. This is useful for verifying if custom vocabulary words are supported by the acoustic model before defining a grammar.

*   **C API**: `vosk_model_find_word(VoskModel *model, const char *word)` [src/vosk_api.h:76-76]()
*   **Python**: `Model.vosk_model_find_word(word)` [python/vosk/__init__.py:64-65]()

Sources: [src/vosk_api.cc:48-51](), [python/vosk/__init__.py:50-108]()

## Grammar-based Recognition

For scenarios where you need to recognize a specific set of phrases, Vosk allows you to define a custom grammar. This improves recognition accuracy by constraining the vocabulary to your specific domain.

### Static and Dynamic Grammars
Vosk supports two ways to apply a grammar:
1.  **Initialization**: Create a recognizer with a fixed grammar [src/vosk_api.h:139-139]().
2.  **Dynamic Update**: Update the grammar of a running recognizer using `vosk_recognizer_set_grm` [src/vosk_api.h:157-157]().

### Implementation: Lookahead Graphs
Only models with lookahead support (containing `HCL.fst` and `G.fst` files) support dynamic grammar configuration. Precompiled `HCLG.fst` models are not supported for this feature [src/vosk_api.h:127-128]().

Title: Grammar to Code Entity Mapping
```mermaid
classDiagram
    class VoskRecognizer {
        +vosk_recognizer_new_grm(model, rate, grammar)
        +vosk_recognizer_set_grm(recognizer, grammar)
    }
    class Recognizer {
        -UpdateGrammarFst(grammar)
        -decode_fst_
        -g_fst_
    }
    class LanguageModelEstimator {
        +AddCounts(sentence)
        +Estimate(fst)
    }
    VoskRecognizer --> Recognizer : "Wraps C++ class"
    Recognizer --> LanguageModelEstimator : "Uses to build dynamic LM"
```
Sources: [src/recognizer.cc:51-72](), [src/recognizer.cc:320-362](), [src/language_model.cc:27-44]()

### Grammar Format
The grammar is a JSON array of strings. Use `[unk]` to allow the model to detect unknown words without crashing the search.
```python
# Example: Smart Home Commands
grammar = '["turn on the lights", "open the door", "[unk]"]'
rec = KaldiRecognizer(model, 16000, grammar)
```
Sources: [java/lib/src/test/java/org/vosk/test/DecoderTest.java:78-98](), [src/vosk_api.h:135-137]()

## Inverse Text Normalization (ITN)

Vosk provides an ITN engine via the `VoskTextProcessor` class. It uses OpenFST-based taggers and verbalizers to convert spoken-form text (e.g., "one hundred dollars") into written-form (e.g., "$100").

### Usage
1.  **Initialize**: Provide paths to the tagger and verbalizer FST files.
2.  **Process**: Call the `itn` method on a string.

*   **Java**: `TextProcessor p = new TextProcessor("tagger.fst", "verbalizer.fst");` [java/lib/src/test/java/org/vosk/test/DecoderTest.java:117-118]()
*   **C API**: `vosk_text_processor_itn(VoskTextProcessor *processor, const char *input)` [src/vosk_api.h:283-283]()

Sources: [src/vosk_api.cc:285-299](), [java/lib/src/main/java/org/vosk/LibVosk.java:91-95]()

## Endpointer Configuration

The endpointer determines when an utterance is finished. Vosk provides predefined modes and fine-grained control over timing.

### Endpointer Modes
| Mode | Value | Description |
| :--- | :--- | :--- |
| `DEFAULT` | 0 | Standard end-of-speech detection. |
| `SHORT` | 1 | Faster endpointing for short commands. |
| `LONG` | 2 | Longer silence allowed before finalizing. |
| `VERY_LONG` | 3 | Maximum silence for continuous dictation. |

Sources: [python/vosk/__init__.py:145-149](), [src/vosk_api.h:222-227]()

### Custom Delays
For precise control, use `vosk_recognizer_set_endpointer_delays`:
- `t_start_max`: Max silence at the start before giving up.
- `t_end`: Required silence after speech to trigger an endpoint.
- `t_max`: Absolute maximum duration for one utterance.

Sources: [src/vosk_api.h:239-243](), [java/lib/src/test/java/org/vosk/test/DecoderTest.java:101-108]()

## N-Best Alternatives

To handle ambiguity, Vosk can return multiple hypotheses ranked by confidence.

### Configuration
Use `vosk_recognizer_set_max_alternatives(recognizer, n)` to enable this feature [src/vosk_api.h:173-173]().

### Result Structure
When enabled, the JSON result contains an `alternatives` array instead of a single `text` field:
```json
{
  "alternatives": [
    { "text": "one two three", "confidence": 0.97 },
    { "text": "one to three", "confidence": 0.03 }
  ]
}
```
Sources: [src/vosk_api.h:162-170](), [java/lib/src/main/java/org/vosk/Recognizer.java:77-92]()

## Summary of Customization Methods

| Feature | Code Entity | Key Function |
| :--- | :--- | :--- |
| **Phrase Lists** | `Recognizer` | `vosk_recognizer_new_grm` |
| **Dynamic Vocabulary** | `Recognizer` | `vosk_recognizer_set_grm` |
| **Speaker Profiles** | `SpkModel` | `vosk_recognizer_set_spk_model` |
| **Text Formatting** | `TextProcessor` | `vosk_text_processor_itn` |
| **Confidence Scoring** | `Recognizer` | `vosk_recognizer_set_max_alternatives` |

Sources: [src/vosk_api.h:1-299](), [python/vosk/__init__.py:151-220]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [training/README.md](training/README.md)
- [training/RESULTS](training/RESULTS)
- [training/RESULTS.txt](training/RESULTS.txt)
- [training/cmd.sh](training/cmd.sh)
- [training/conf/mfcc.conf](training/conf/mfcc.conf)
- [training/conf/online_cmvn.conf](training/conf/online_cmvn.conf)
- [training/local/chain/run_ivector_common.sh](training/local/chain/run_ivector_common.sh)
- [training/local/chain/run_tdnn.sh](training/local/chain/run_tdnn.sh)
- [training/local/data_prep.sh](training/local/data_prep.sh)
- [training/local/download_and_untar.sh](training/local/download_and_untar.sh)
- [training/local/download_lm.sh](training/local/download_lm.sh)
- [training/run.sh](training/run.sh)

</details>



The Vosk API provides a comprehensive training pipeline based on the [Kaldi toolkit](https://github.com/kaldi-asr/kaldi) to create custom speech recognition models. This pipeline supports the full lifecycle of model development, from raw data ingestion to the production of Time-Delay Neural Network (TDNN) chain models compatible with the Vosk runtime [training/README.md:1-23]().

## Directory Structure

The training environment is organized into several functional directories and configuration scripts that interface with Kaldi's binaries [training/README.md:24-47]().

| File/Directory | Description |
| :--- | :--- |
| `run.sh` | The primary entry point for the multi-stage training pipeline [training/run.sh:1-102](). |
| `local/` | Project-specific scripts for data preparation and model configuration [training/README.md:32-40](). |
| `conf/` | Configuration files for feature extraction (e.g., `mfcc.conf`) [training/conf/mfcc.conf:1-7](). |
| `steps/` | Symbolic link to Kaldi standard acoustic model training scripts [training/README.md:45](). |
| `utils/` | Symbolic link to Kaldi utility scripts for data manipulation [training/README.md:46](). |
| `path.sh` | Defines environment variables and paths for Kaldi and external tools [training/README.md:51](). |
| `cmd.sh` | Configures the execution engine (e.g., `run.pl` for local or `queue.pl` for clusters) [training/cmd.sh:1-5](). |

**Sources:** [training/README.md:24-54](), [training/run.sh:1-10]()

## Prerequisites

Before initiating the training process, the following dependencies must be met:
* **Kaldi Toolkit**: Must be compiled and the `KALDI_ROOT` variable set in `path.sh` [training/README.md:58-63]().
* **External Tools**: `ffmpeg`, `sox`, `flac`, and `sctk` are required for audio processing and scoring [training/README.md:59](), [training/local/data_prep.sh:17-20]().

## Training Pipeline Stages

The training process is governed by `run.sh` and divided into logical stages that can be executed independently using the `--stage` and `--stop_stage` flags [training/run.sh:6-9]().

### Stage 0: Data Preparation
This stage handles the acquisition and formatting of the corpus. It downloads the LibriSpeech dataset and prepares the standard Kaldi directory structure (`wav.scp`, `text`, `utt2spk`, `spk2gender`) [training/run.sh:12-26](). The script `local/data_prep.sh` specifically processes FLAC files and extracts transcripts to map utterances to speakers [training/local/data_prep.sh:30-71]().

### Stage 1: Dictionary & Language Preparation
Prepares the pronunciation lexicon and the L.fst (Lexicon FST). It takes a raw dictionary and creates the `data/lang` directory containing phone sets and the compiled grammar [training/run.sh:29-32]().

### Stage 2: Feature Extraction
Extracts Mel-frequency cepstral coefficients (MFCC) based on the configuration in `conf/mfcc.conf` [training/run.sh:34-40]().
* **Configuration**: 40 mel bins, 40 cepstra, and a frequency range of 20Hz to -400Hz (Nyquist) [training/conf/mfcc.conf:1-5]().
* **CMVN**: Computes Cepstral Mean and Variance Normalization stats for feature scaling [training/run.sh:38]().

### Stage 3: GMM Training
Trains a sequence of Gaussian Mixture Models (GMM) to bootstrap the alignments needed for neural network training [training/run.sh:43-67]():
1. **Monophone**: `steps/train_mono.sh` [training/run.sh:44]().
2. **Triphone (LDA+MLLT)**: `steps/train_lda_mllt.sh` to handle context dependency and dimensionality reduction [training/run.sh:50-51]().
3. **Alignment**: Periodic alignment of audio to the current model state using `steps/align_si.sh` [training/run.sh:47, 53, 59, 65]().

### Stage 4: TDNN Chain Model Training
Executes `local/chain/run_tdnn.sh` to train the final neural network [training/run.sh:70-72](). This involves:
* **i-vector Extraction**: Training a UBM and i-vector extractor for speaker adaptation [training/local/chain/run_ivector_common.sh:23-59]().
* **Network Topology**: Defining a TDNN-F (Factored TDNN) architecture via `network.xconfig` [training/local/chain/run_tdnn.sh:96-131]().
* **Chain Training**: Training the model using the Lattice-free MMI objective function [training/local/chain/run_tdnn.sh:135-165]().

### Stage 5: Decoding & Evaluation
Generates the HCLG decoding graph and evaluates the model against test data [training/run.sh:75-102](). It calculates the Word Error Rate (WER) and outputs results to `RESULTS.txt` [training/README.md:112-120]().

**Sources:** [training/run.sh:12-102](), [training/local/data_prep.sh:1-85](), [training/local/chain/run_tdnn.sh:1-165]()

## Data Flow and Pipeline Architecture

The following diagram illustrates the transition from raw audio data to a trained TDNN model, mapping high-level stages to the specific scripts and functions utilized in the `vosk-api` training directory.

### Training Data Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        A["Raw Audio (FLAC)"]
        B["Transcripts (Text)"]
    end

    subgraph "Code Entity Space (Processing)"
        direction TB
        C["local/data_prep.sh"]
        D["steps/make_mfcc.sh"]
        E["steps/train_mono.sh"]
        F["local/chain/run_tdnn.sh"]
        G["steps/nnet3/chain/train.py"]
    end

    subgraph "Model Artifacts"
        H["data/train/wav.scp"]
        I["exp/make_mfcc/train/feats.scp"]
        J["exp/mono/final.mdl"]
        K["exp/chain/tdnn/final.mdl"]
    end

    A --> C
    B --> C
    C --> H
    H --> D
    D --> I
    I --> E
    E --> J
    J --> F
    F --> G
    G --> K
```
**Sources:** [training/run.sh:12-72](), [training/local/data_prep.sh:30-56](), [training/local/chain/run_tdnn.sh:42-52]()

### Neural Network Configuration Flow
The TDNN model is defined using an `xconfig` format which is parsed into Kaldi `nnet3` configurations.

```mermaid
graph LR
    subgraph "Configuration Definitions"
        X["network.xconfig"]
    end

    subgraph "Parsing & Generation"
        P["steps/nnet3/xconfig_to_configs.py"]
        T["steps/nnet3/chain/gen_topo.py"]
    end

    subgraph "Layer Entities (xconfig)"
        L1["input-layer (ivector)"]
        L2["tdnnf-layer"]
        L3["linear-component"]
        L4["output-layer"]
    end

    X --> P
    P --> L1
    P --> L2
    P --> L3
    P --> L4
    T --> L4
```
**Sources:** [training/local/chain/run_tdnn.sh:67, 96-132]()

## WER Evaluation

Word Error Rate (WER) is the primary metric for assessing model quality. The `RESULTS` script aggregates the scores from the decoding directories [training/RESULTS:1-2]().

Example output from `RESULTS.txt`:
```text
%WER 14.10 [ 2839 / 20138, 214 ins, 487 del, 2138 sub ] exp/chain/tdnn/decode_test/wer_11_0.0
%WER 12.67 [ 2552 / 20138, 215 ins, 406 del, 1931 sub ] exp/chain/tdnn/decode_test_rescore/wer_11_0.0
```
* **Rescoring**: The improvement from 14.10% to 12.67% is typically achieved using `steps/lmrescore_const_arpa.sh` which applies a larger, more complex language model to the initial lattices [training/run.sh:97-98]().

**Sources:** [training/README.md:112-120](), [training/run.sh:97-101](), [training/RESULTS:1-2]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android/lib/src/main/java/org/vosk/LibVosk.java](android/lib/src/main/java/org/vosk/LibVosk.java)
- [android/lib/src/main/java/org/vosk/Recognizer.java](android/lib/src/main/java/org/vosk/Recognizer.java)
- [csharp/nuget/Vosk.nuspec](csharp/nuget/Vosk.nuspec)
- [java/lib/build.gradle](java/lib/build.gradle)
- [java/lib/src/main/java/org/vosk/LibVosk.java](java/lib/src/main/java/org/vosk/LibVosk.java)
- [java/lib/src/main/java/org/vosk/Recognizer.java](java/lib/src/main/java/org/vosk/Recognizer.java)
- [java/lib/src/test/java/org/vosk/test/DecoderTest.java](java/lib/src/test/java/org/vosk/test/DecoderTest.java)
- [nodejs/index.js](nodejs/index.js)
- [nodejs/package.json](nodejs/package.json)
- [python/example/test_ep.py](python/example/test_ep.py)
- [python/vosk/__init__.py](python/vosk/__init__.py)
- [src/Makefile](src/Makefile)
- [src/language_model.cc](src/language_model.cc)
- [src/model.cc](src/model.cc)
- [src/model.h](src/model.h)
- [src/recognizer.cc](src/recognizer.cc)
- [src/recognizer.h](src/recognizer.h)
- [src/spk_model.cc](src/spk_model.cc)
- [src/spk_model.h](src/spk_model.h)
- [src/vosk_api.cc](src/vosk_api.cc)
- [src/vosk_api.h](src/vosk_api.h)
- [travis/Dockerfile.dockcross](travis/Dockerfile.dockcross)
- [travis/Dockerfile.dockcross-musl](travis/Dockerfile.dockcross-musl)
- [travis/build-dockcross-musl.sh](travis/build-dockcross-musl.sh)
- [travis/build-dockcross.sh](travis/build-dockcross.sh)
- [travis/build-wheels-dockcross.sh](travis/build-wheels-dockcross.sh)

</details>



This page provides definitions and technical context for terms, jargon, and abbreviations used throughout the Vosk API codebase. It covers core Automatic Speech Recognition (ASR) concepts, Kaldi internals, and the specific implementation mechanisms used in Vosk.

## Core ASR Terminology

| Term | Definition | Code Entity |
|:---|:---|:---|
| **AM** | Acoustic Model. Represents the relationship between audio signals and the phonemes or other linguistic units that make them up. | `nnet3_rxfilename_` [src/model.cc:170-170]() |
| **Decoding Graph** | A finite-state transducer (FST) that represents the search space for the recognizer, typically combining H, C, L, and G levels. | `hclg_fst_` [src/model.h:92-92]() |
| **Endpointing** | The process of detecting the end of an utterance based on trailing silence. | `endpoint_config_` [src/recognizer.h:73-73]() |
| **Grammar** | A restricted set of phrases provided at runtime to limit the search space and improve accuracy for specific commands. | `vosk_recognizer_new_grm` [src/vosk_api.cc:88-95]() |
| **HCLG** | The combined FST graph used for decoding: **H** (HMM transitions), **C** (Context dependency), **L** (Lexicon), and **G** (Grammar/Language Model). | `hclg_fst_rxfilename_` [src/model.cc:171-171]() |
| **i-vector** | A compact representation of speaker characteristics and channel environment, used for speaker adaptation. | `final_ie_rxfilename_` [src/model.cc:179-179]() |
| **Lattice** | A directed acyclic graph representing multiple possible hypotheses for a recognized utterance. | `kaldi::Lattice` [src/recognizer.cc:141-141]() |
| **MFCC** | Mel-frequency cepstral coefficients. The standard feature representation for audio used in speech recognition. | `mfcc_conf_rxfilename_` [src/model.cc:180-180]() |
| **x-vector** | A deep-learning based speaker embedding used for speaker identification. | `spk_model_` [src/recognizer.h:61-61]() |

**Sources:** [src/model.cc:170-205](), [src/vosk_api.cc:88-95](), [src/recognizer.h:61-73]()

---

## Codebase Entities & Mechanisms

### FFI (Foreign Function Interface)
Vosk uses a central C API defined in `vosk_api.h` as the bridge between the C++ core and various language bindings.
*   **Python:** Uses `cffi` to load `libvosk.so`/`.dll` and wrap handles in Python classes [python/vosk/__init__.py:22-37]().
*   **Java:** Uses `JNA` (Java Native Access) to map `LibVosk.java` to the native library [java/lib/src/main/java/org/vosk/LibVosk.java:3-42]().
*   **Node.js:** Uses `ffi-napi` and `ref-napi` to call C functions [nodejs/package.json:22-24]().

### Reference Counting
Vosk implements manual reference counting for large objects like `Model` and `SpkModel` to allow them to be shared across multiple `Recognizer` instances safely.
*   **Implementation:** Managed via `Ref()` and `Unref()` methods [src/model.cc:137-137](), [src/vosk_api.cc:45-45]().
*   **Behavior:** The `Model` is only freed when the last `Recognizer` using it is destroyed [src/vosk_api.h:63-67]().

### Data Flow: Audio to Result
The following diagram bridges the natural language concept of "Recognition" to the specific code entities involved in the data flow.

**Speech Recognition Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Audio Stream (PCM)"] --> B["Continuous Speech"]
        B --> C["Final Result"]
    end

    subgraph "Code Entity Space"
        direction TB
        PCM["vosk_recognizer_accept_waveform"] --> FEAT["kaldi::OnlineNnet2FeaturePipeline"]
        FEAT --> DEC["kaldi::SingleUtteranceNnet3IncrementalDecoder"]
        DEC --> RES["Recognizer::Result()"]
        RES --> JSON["JSON String Output"]
    end

    A -.-> PCM
    B -.-> DEC
    C -.-> JSON
```
**Sources:** [src/vosk_api.cc:149-156](), [src/recognizer.cc:30-45](), [src/recognizer.cc:176-179]()

---

## Kaldi Internals in Vosk

Vosk is built on the Kaldi speech recognition toolkit. Key Kaldi classes integrated into the `Recognizer` and `Model` include:

*   **`OnlineNnet2FeaturePipeline`**: Manages the extraction of MFCC and i-vector features from raw audio [src/recognizer.cc:30-30]().
*   **`SingleUtteranceNnet3IncrementalDecoder`**: The core decoding engine that traverses the HCLG graph using neural network outputs [src/recognizer.cc:41-45]().
*   **`OnlineSilenceWeighting`**: Adjusts the importance of silence frames to improve i-vector extraction accuracy [src/recognizer.cc:31-31]().
*   **`ConstArpaLmDeterministicFst`**: Used for second-pass rescoring with a large language model (CARPA) to improve accuracy [src/recognizer.cc:142-142]().

### Model Structure (V1 vs V2)
Vosk supports two directory layouts for models:
1.  **V1 (Legacy):** Files like `final.mdl` and `HCLG.fst` are in the root directory [src/model.cc:128-130]().
2.  **V2 (Modern):** Organized into subdirectories: `/am` for acoustic models, `/graph` for FSTs, and `/conf` for configuration [src/model.cc:121-127]().

**Model Loading Hierarchy**
```mermaid
classDiagram
    class Model {
        +ConfigureV1()
        +ConfigureV2()
        +ReadDataFiles()
        -nnet3_rxfilename_
        -hclg_fst_rxfilename_
    }
    class Recognizer {
        -decoder_
        -feature_pipeline_
        +AcceptWaveform()
        +Result()
    }
    class SpkModel {
        -spkvector_mfcc_opts
    }

    Recognizer o-- Model : "Uses for decoding"
    Recognizer o-- SpkModel : "Optional speaker ID"
    Model <.. "vosk_model_new" : "Instantiates"
```
**Sources:** [src/model.cc:121-135](), [src/recognizer.h:25-40](), [src/vosk_api.h:24-40]()

---

## Build System Terms

*   **Dockcross:** A toolset used by Vosk to cross-compile the C++ core for various architectures (armv7, aarch64, x86) using Docker containers [travis/build-wheels-dockcross.sh:12-34]().
*   **Manylinux:** A standard for building portable Linux Python wheels that work across different distributions [travis/Dockerfile.dockcross:4-4]().
*   **MKL / OpenBLAS:** Math libraries used for linear algebra operations. Vosk can be compiled to use either, though OpenBLAS is common for cross-platform builds [src/Makefile:9-12]().
*   **JNA (Java Native Access):** The mechanism used to load `libvosk` in Java without writing custom JNI headers [java/lib/build.gradle:28-28]().

**Sources:** [travis/build-wheels-dockcross.sh:1-42](), [src/Makefile:1-20](), [java/lib/build.gradle:27-30]()