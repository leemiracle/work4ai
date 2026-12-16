<!-- source: DeepWiki mcp.deepwiki.com · repo alphacep/vosk-api · page 1 Overview · fetched 2026-11-25 -->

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

