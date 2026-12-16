<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Android Development · fetched 2026-11-26 -->

# Android Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [examples/audio-transcription-cli/README.md](examples/audio-transcription-cli/README.md)
- [examples/audio-transcription-cli/examples.sh](examples/audio-transcription-cli/examples.sh)
- [examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py](examples/audio-transcription-cli/src/audio_transcription_cli/__init__.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/config.py](examples/audio-transcription-cli/src/audio_transcription_cli/config.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_downloader.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py](examples/audio-transcription-cli/src/audio_transcription_cli/model_wrapper.py)
- [examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py](examples/audio-transcription-cli/src/audio_transcription_cli/transcribe.py)
- [finetuning/notebooks/grpo_with_trl_ifstruct.ipynb](finetuning/notebooks/grpo_with_trl_ifstruct.ipynb)

</details>



## Purpose and Scope

This document provides comprehensive guidance for Android developers building applications with the LEAP Edge SDK using Kotlin. It covers the Android SDK API, integration patterns, and detailed analysis of the Android example applications that demonstrate different use cases and implementation approaches, including text generation, vision-language tasks, and audio integration.

For general LEAP SDK architecture and cross-platform concepts, see section 4.2.1. For iOS-specific development, see section 4.2.3.

Sources: [README.md:59-62](), [README.md:63-73]()

---

## Android SDK Overview

The LEAP Edge SDK for Android provides native Kotlin APIs for running LFM2 and LFM2.5 models on Android devices. The SDK enables on-device inference with low latency, offline operation, and privacy preservation.

### Key Capabilities

| Capability | Description |
|------------|-------------|
| **Model Loading** | Load LFM2 text, LFM2-VL vision-language, and LFM2.5-Audio models |
| **Text Generation** | Single-turn and multi-turn conversation generation |
| **Streaming Output** | Real-time token streaming for responsive UX |
| **Structured Output** | Generate JSON, XML, and YAML responses |
| **Multimodal Tasks** | Image understanding with VLM and speech-to-text/conversation with Audio models |
| **Memory Management** | Efficient on-device resource utilization for mobile hardware |

Sources: [README.md:61-62](), [README.md:65-73]()

---

## SDK Architecture

The Android SDK follows a layered architecture that separates model inference from application logic. The following diagram bridges the logical "Natural Language Space" of user features to the "Code Entity Space" of the SDK.

### System-to-Code Mapping

```mermaid
graph TB
    subgraph "ApplicationLayer [Code Entity Space]"
        UI["Jetpack Compose UI Components"]
        ViewModel["ViewModel State Management"]
        Repository["Repository Data Orchestration"]
    end
    
    subgraph "LEAPSDKLayer [System Names]"
        API["LeapSDK API Interface"]
        ModelLoader["ModelBundle Loader"]
        Inference["Inference Engine"]
        Memory["Resource Manager"]
    end
    
    subgraph "DeviceLayer"
        Storage["Local Storage bundle files"]
        Hardware["Mobile Hardware CPU GPU NPU"]
    end
    
    UI --> ViewModel
    ViewModel --> Repository
    Repository --> API
    API --> ModelLoader
    API --> Inference
    Inference --> Memory
    
    ModelLoader --> Storage
    Inference --> Hardware
    Memory --> Hardware
```

Sources: [README.md:61-62](), [README.md:67-73]()

---

## Example Applications Architecture

The repository provides several specialized Android examples demonstrating different implementation patterns and model families.

| Name | Model Type | Core Code Entities | Key Feature |
|------|------------|-------------------|-------------|
| **LeapChat** | Text | `ChatViewModel`, `LeapSDK` | Multi-turn streaming chat |
| **Voice Assistant** | Audio | `AudioInference`, `LFM2.5-Audio-1.5B` | On-device voice conversation |
| **VLM Example** | Vision | `VLMProcessor`, `LFM2-VL` | Image understanding & Q&A |
| **Recipe Generator** | Text | `StructuredOutput`, `JSONParser` | Schema-based JSON generation |
| **ShareAI** | Text | `IntentHandler`, `Summarizer` | Web content summarization via Share Intent |
| **SloganApp** | Text | `AndroidViews`, `SingleTurn` | Simple marketing text generation |
| **LeapKoogAgent** | Agent | `Koog Framework`, `LeapSDK` | AI agent functionality integration |

Sources: [README.md:67-73]()

---

## Detailed Example Analysis

### 1. LeapChat (Conversational AI)
Demonstrates multi-turn conversation implementation with chat history management and real-time streaming using `ChatViewModel` and `LeapSDK`.

Sources: [README.md:67]()

### 2. Voice Assistant (Audio Integration)
Demonstrates the use of `LFM2.5-Audio-1.5B` for on-device speech-to-text and conversation.

### Voice Assistant Data Flow Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserSpeech["User Voice Input"]
        AISpeech["AI Voice Response"]
    end

    subgraph "CodeEntitySpace"
        AudioRecord["AudioRecord Recording"]
        LeapAudio["LeapSDK Audio API"]
        AudioModel["LFM2.5-Audio-1.5B Model"]
        AudioTrack["AudioTrack Playback"]
    end

    UserSpeech --> AudioRecord
    AudioRecord --> LeapAudio
    LeapAudio --> AudioModel
    AudioModel --> AudioTrack
    AudioTrack --> AISpeech
```

Sources: [README.md:68](), [examples/audio-transcription-cli/README.md:87-94]()

### 3. VLM Example (Multimodal Vision)
Integrates Visual Language Models (`LFM2-VL`) for processing images with text prompts via `VLMProcessor`.

Sources: [README.md:73]()

### 4. Recipe Generator (Structured Output)
Demonstrates how to force the model to output structured data like JSON using `StructuredOutput` and `JSONParser`.

Sources: [README.md:72]()

---

## Model Selection for Android

Developers should choose models based on device hardware capabilities and memory constraints.

| Model Variant | Best For | Memory Footprint |
|---------------|----------|------------------|
| **LFM2-350M** | Low-end devices, ultra-fast latency | ~500MB - 700MB |
| **LFM2-700M** | Mid-range devices, balanced performance | ~1.4GB |
| **LFM2-1.2B** | High-end devices, complex reasoning | ~2.4GB |
| **LFM2-VL-1.6B** | Vision tasks (OCR, Captioning) | ~3.2GB |
| **LFM2.5-Audio-1.5B** | Voice assistants, transcription | ~3.0GB |

Sources: [README.md:53-54](), [README.md:61-62](), [README.md:68]()

---

## Development Workflow

1. **Environment Setup:** Use a physical Android device for inference performance benchmarking.
2. **SDK Initialization:** Initialize the `LeapSDK` runtime environment.
3. **Model Loading:** Download the `.bundle` artifact and load asynchronously using `Leap.load`.
4. **Inference Loop:** Instantiate a `Conversation` object and stream token events into reactive UI components.
5. **Lifecycle Management:** Release model resources on Activity or Fragment destruction to prevent memory leaks.

Sources: [README.md:61-62](), [README.md:67-73]()

---

