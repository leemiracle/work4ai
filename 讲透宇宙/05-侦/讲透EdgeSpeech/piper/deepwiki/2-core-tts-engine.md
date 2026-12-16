<!-- source: DeepWiki mcp.deepwiki.com · repo rhasspy/piper · page 2 Core TTS Engine · fetched 2026-11-25 -->

# Core TTS Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/cpp/main.cpp](src/cpp/main.cpp)
- [src/cpp/piper.cpp](src/cpp/piper.cpp)
- [src/cpp/piper.hpp](src/cpp/piper.hpp)
- [src/cpp/test.cpp](src/cpp/test.cpp)
- [src/cpp/wavfile.hpp](src/cpp/wavfile.hpp)

</details>



This document explains the architecture and functionality of Piper's core text-to-speech (TTS) engine. It covers the primary components, processing pipeline, and key functions that transform text input into synthesized speech.

For details, see:
- [Text Processing and Phonemization](#2.1) — Details on text-to-phoneme conversion.
- [Audio Synthesis](#2.2) — Details on VITS/ONNX inference and audio processing.
- [Command Line Interface](#2.3) — Documentation for the `piper` binary usage.

## Overview

The Piper Core TTS Engine is implemented in C++ and provides a high-performance text-to-speech conversion pipeline optimized for local execution. The engine uses ONNX models exported from VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) and provides a configurable architecture for text processing, phonemization, and audio synthesis.

### Architecture Diagram

```mermaid
flowchart TB
    subgraph "Core_TTS_Engine_Components"
        direction TB
        Config["piper::PiperConfig"]
        Voice["piper::Voice"]
        Init["piper::initialize()"]
        Load["piper::loadVoice()"]
        Text["piper::textToAudio() / piper::textToWavFile()"]
        Term["piper::terminate()"]
        
        Config --> Init
        Init --> Text
        Voice --> Text
        Load --> Voice
        Text --> Term
    end

    subgraph "Processing_Pipeline"
        direction TB
        TextInput["Text Input"] --> Phonemization["Phonemization (espeak-ng / UTF-8)"]
        Phonemization --> PhonemeIDs["Phoneme IDs"]
        PhonemeIDs --> ModelInference["ONNX Model Inference (VITS)"]
        ModelInference --> AudioOutput["Audio Output (PCM/WAV)"]
    end

    User["main.cpp / API User"] --> Config
    User --> Load
    User --> Text
    AudioOutput --> User
```

Sources: [src/cpp/piper.hpp:111-128](), [src/cpp/piper.cpp:216-260](), [src/cpp/piper.cpp:446-617]()

## Core Components

Piper's TTS engine consists of several key structures defined in the `piper` namespace that manage the state and configuration of the system.

### Component Structure

```mermaid
classDiagram
    class PiperConfig {
        +string eSpeakDataPath
        +bool useESpeak
        +bool useTashkeel
        +string tashkeelModelPath
    }
    
    class Voice {
        +PhonemizeConfig phonemizeConfig
        +SynthesisConfig synthesisConfig
        +ModelConfig modelConfig
        +ModelSession session
    }
    
    class PhonemizeConfig {
        +PhonemeType phonemeType
        +map phonemeMap
        +map phonemeIdMap
        +eSpeakConfig eSpeak
    }
    
    class SynthesisConfig {
        +float noiseScale
        +float lengthScale
        +float noiseW
        +int sampleRate
        +optional~SpeakerId~ speakerId
    }
    
    class ModelConfig {
        +int numSpeakers
        +optional~map~ speakerIdMap
    }
    
    class ModelSession {
        +Ort::Session onnx
        +Ort::Env env
        +Ort::SessionOptions options
    }
    
    Voice *-- PhonemizeConfig
    Voice *-- SynthesisConfig
    Voice *-- ModelConfig
    Voice *-- ModelSession
```

Sources: [src/cpp/piper.hpp:22-99]()

### Key Data Structures

1.  **`piper::PiperConfig`**: Global configuration for the TTS engine, including paths to external dependencies like `espeak-ng` data and `libtashkeel` models [src/cpp/piper.hpp:28-35]().
2.  **`piper::Voice`**: The central structure that holds all components needed for a complete voice, including the ONNX runtime session and synthesis parameters [src/cpp/piper.hpp:93-99]().
3.  **`piper::PhonemizeConfig`**: Configuration for text-to-phoneme conversion, supporting both `eSpeakPhonemes` and `TextPhonemes` [src/cpp/piper.hpp:39-50]().
4.  **`piper::SynthesisConfig`**: Parameters that control audio synthesis, such as `noiseScale`, `lengthScale`, and `sampleRate` [src/cpp/piper.hpp:52-69]().
5.  **`piper::ModelSession`**: Manages the `Ort::Session` for ONNX Runtime inference [src/cpp/piper.hpp:78-85]().

Sources: [src/cpp/piper.hpp:22-99](), [src/cpp/piper.cpp:46-213]()

## Processing Pipeline

The TTS engine processes text through several stages to produce audio output.

### Text-to-Speech Pipeline Diagram

```mermaid
flowchart LR
    Text["Text Input"] --> Tashkeel["libtashkeel\n(Arabic Diacritization)"]
    Tashkeel --> Phonemes["Phonemization"]
    
    subgraph "Phonemization_Logic"
        eSpeak["espeak-ng"]
        TextCode["UTF-8 Codepoints"]
    end
    
    Phonemes --> eSpeak
    Phonemes --> TextCode
    
    eSpeak --> PhonemeMap["Phoneme Map"]
    TextCode --> PhonemeMap
    
    PhonemeMap --> PhonemeIDs["Phoneme ID Mapping"]
    
    PhonemeIDs --> ModelInput["Ort::Value Tensors"]
    
    subgraph "Inference_Parameters"
        NoiseScale["noiseScale"]
        LengthScale["lengthScale"]
        NoiseW["noiseW"]
        SpeakerId["speakerId"]
    end
    
    ModelInput --> ONNXInference["ONNX Runtime\n(VITS Inference)"]
    NoiseScale --> ONNXInference
    LengthScale --> ONNXInference
    NoiseW --> ONNXInference
    SpeakerId --> ONNXInference
    
    ONNXInference --> RawAudio["Raw Float32 Audio"]
    RawAudio --> AudioScaling["Normalization/Scaling"]
    AudioScaling --> IntConversion["Int16 Conversion"]
    IntConversion --> FinalAudio["PCM Samples"]
    
    FinalAudio --> WAVFile["wavfile.hpp"]
    FinalAudio --> RawOutput["STDOUT / Buffer"]
```

Sources: [src/cpp/piper.cpp:446-617](), [src/cpp/piper.cpp:336-441]()

### Pipeline Stages

1.  **Text Preparation**: For Arabic text, `libtashkeel` is used to add vowel marks [src/cpp/piper.cpp:458-465]().
2.  **Phonemization**: Text is converted to phonemes via `espeak-ng` or treated as raw UTF-8 codepoints [src/cpp/piper.cpp:467-479]().
3.  **Phoneme Processing**: Phonemes are mapped to numerical IDs using the `phonemeIdMap` defined in the voice configuration [src/cpp/piper.cpp:520-557]().
4.  **Inference**: The `ModelSession` executes the VITS model via ONNX Runtime, taking phoneme IDs and synthesis scales as input [src/cpp/piper.cpp:336-441]().
5.  **Audio Post-Processing**: Raw floating-point output is scaled to the 16-bit range (`MAX_WAV_VALUE`) and converted to `int16_t` samples [src/cpp/piper.cpp:410-431]().

Sources: [src/cpp/piper.cpp:446-617](), [src/cpp/piper.cpp:336-441]()

## Key Functions

The core TTS engine exposes the following C++ API:

| Function | Purpose | Source |
| :--- | :--- | :--- |
| `initialize(PiperConfig&)` | Initializes global resources (espeak-ng, tashkeel). | [src/cpp/piper.cpp:216-246]() |
| `loadVoice(...)` | Loads the ONNX model and JSON config into a `Voice` object. | [src/cpp/piper.cpp:262-334]() |
| `textToAudio(...)` | High-level function to convert text to PCM audio in a vector. | [src/cpp/piper.cpp:446-617]() |
| `textToWavFile(...)` | Synthesizes text directly to a WAV-formatted stream. | [src/cpp/piper.cpp:619-633]() |
| `terminate(PiperConfig&)` | Shuts down global resources. | [src/cpp/piper.cpp:248-260]() |

Sources: [src/cpp/piper.hpp:111-128]()

## Performance Metrics

During synthesis, Piper calculates a `SynthesisResult` which includes:
- `inferSeconds`: Time spent in ONNX inference [src/cpp/piper.cpp:396-402]().
- `audioSeconds`: Duration of the generated audio [src/cpp/piper.cpp:404-405]().
- `realTimeFactor`: The ratio of inference time to audio duration [src/cpp/piper.cpp:406]().

Sources: [src/cpp/piper.hpp:87-91](), [src/cpp/piper.cpp:396-406]()

## Integration with External Libraries

The Core TTS Engine integrates with several external libraries via CMake:

1.  **ONNX Runtime**: Used for model inference via the C++ API [CMakeLists.txt:89]().
2.  **espeak-ng**: Used for text-to-phoneme conversion [CMakeLists.txt:87]().
3.  **spdlog**: Used for structured logging [CMakeLists.txt:86]().
4.  **nlohmann/json**: Used for parsing voice configurations [src/cpp/piper.hpp:18]().

Sources: [CMakeLists.txt:84-91](), [src/cpp/piper.hpp:11-18]()

---

