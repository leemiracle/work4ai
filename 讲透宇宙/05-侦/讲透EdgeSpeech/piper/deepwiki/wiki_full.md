# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [VOICES.md](VOICES.md)
- [etc/logo.png](etc/logo.png)
- [etc/logo.svg](etc/logo.svg)
- [etc/test_sentences/ml.txt](etc/test_sentences/ml.txt)
- [script/generate_supported_languages.py](script/generate_supported_languages.py)
- [script/generate_voices_md.py](script/generate_voices_md.py)

</details>



Piper is a fast, local neural text-to-speech (TTS) system optimized for resource-constrained devices like the Raspberry Pi 4. It provides high-quality speech synthesis by leveraging the VITS model architecture exported to ONNX for high-performance inference.

**Project Status Note:** Development has moved to [OHF-Voice/piper1-gpl](https://github.com/OHF-Voice/piper1-gpl).
Sources: [README.md:1-1]()

## System Architecture

Piper's architecture is divided into a training pipeline (Python/PyTorch) and an inference engine (C++/ONNX Runtime). The system bridges natural language processing with efficient tensor computation through a structured phonemization process.

### Functional Entity Map
The following diagram maps high-level system components to their primary code entities and files.

```mermaid
graph TD
    subgraph "Text Processing Layer"
        Input["Text Input"] --> Phonemizer["Phonemizer (C++/Python)"]
        Phonemizer --> Espeak["espeak-ng"]
        Phonemizer --> Talf["Arabic Diacritization (talf)"]
    end

    subgraph "Synthesis Engine"
        Phonemizer --> Model["VitsModel (PyTorch)"]
        Model --> Export["export_onnx.py"]
        Export --> ONNX["ONNX Runtime (Inference)"]
    end

    subgraph "Output Layer"
        ONNX --> Audio["WAV / PCM Stream"]
    end

    subgraph "Configuration"
        Config["PiperConfig (Python)"] -.-> ONNX
        JSON["onnx.json"] -.-> ONNX
    end
```
Sources: [script/generate_voices_md.py:9-17](), [VOICES.md:5-6]()

## Text-to-Speech Pipeline

The pipeline transforms raw text into audio through a series of discrete stages. Piper uses `espeak-ng` for phonemization or maps UTF-8 codepoints directly to IDs for certain models.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Text["Raw Text"]
        Phonemes["Phoneme Sequence"]
    end

    subgraph "Tensor Space (Code Entities)"
        IDs["Phoneme IDs (Int64 Tensor)"]
        Inference["ONNX Session Run"]
        Waveform["Float32 Tensor"]
    end

    Text -- "Phonemization" --> Phonemes
    Phonemes -- "Phoneme ID Map" --> IDs
    IDs -- "Inference" --> Inference
    Inference -- "Synthesis" --> Waveform
    Waveform -- "Normalization" --> Audio["Audio Output"]
```
Sources: [script/generate_voices_md.py:84-92](), [VOICES.md:5-41]()

## Key Features

- **Performance:** Optimized for ARMv7 and ARMv8 architectures, achieving real-time factors (RTF) significantly below 1.0 on low-power hardware.
- **Language Support:** Supports over 30 languages, including Arabic, Catalan, Czech, Welsh, Danish, German, Greek, English, Spanish, Farsi, Finnish, French, and more.
- **Quality Tiers:** Models are provided in four quality presets: `x_low`, `low`, `medium`, and `high`.
- **Portability:** The inference engine is written in C++ with minimal dependencies, utilizing ONNX Runtime for cross-platform compatibility.
- **Voice Ecosystem:** Uses a standardized naming convention: `{lang_code}-{dataset}-{quality}.onnx`.

Sources: [script/generate_voices_md.py:26-72](), [VOICES.md:1-50]()

## Subsystem Summary

### Core TTS Engine
The heart of the system is the inference engine. It loads the `.onnx` model and the accompanying `.onnx.json` configuration. The configuration file defines the `phoneme_id_map`, which is critical for translating text into the numerical format expected by the model.

### Voice Management
Piper manages a vast library of voices hosted on Hugging Face. Each voice entry consists of:
- **Model URL:** The binary `.onnx` file.
- **Config URL:** Metadata including sample rate, phoneme settings, and speaker IDs for multi-speaker models.

| Language | Code | Quality Tiers |
| :--- | :--- | :--- |
| Arabic | `ar_JO` | low, medium |
| German | `de_DE` | x_low, low, medium, high |
| English (GB) | `en_GB` | low, medium |
| Malayalam | `ml_IN` | medium |

Sources: [script/generate_voices_md.py:84-92](), [VOICES.md:3-54]()

### Training and Export
The training pipeline uses PyTorch Lightning to train VITS models. Once trained, models are exported via `piper_train.export_onnx` to a simplified graph suitable for the C++ inference engine. This process strips training-only components like the discriminator and posterior encoder.

## Project Structure

- `src/cpp/`: Implementation of the high-performance inference engine.
- `src/python/`: Training scripts, Python API, and development tools.
- `etc/`: Test assets, including `test_sentences` for various languages (e.g., `ml.txt` for Malayalam).
- `script/`: Utilities for generating voice registries and documentation.

Sources: [etc/test_sentences/ml.txt:1-6](), [script/generate_voices_md.py:1-70]()

---

# Page: Core TTS Engine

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

# Page: Text Processing and Phonemization

# Text Processing and Phonemization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpp/main.cpp](src/cpp/main.cpp)
- [src/cpp/piper.cpp](src/cpp/piper.cpp)
- [src/cpp/piper.hpp](src/cpp/piper.hpp)
- [src/cpp/test.cpp](src/cpp/test.cpp)
- [src/cpp/utf8.h](src/cpp/utf8.h)
- [src/cpp/utf8/checked.h](src/cpp/utf8/checked.h)
- [src/cpp/utf8/core.h](src/cpp/utf8/core.h)
- [src/cpp/utf8/cpp11.h](src/cpp/utf8/cpp11.h)
- [src/cpp/utf8/cpp17.h](src/cpp/utf8/cpp17.h)
- [src/cpp/utf8/unchecked.h](src/cpp/utf8/unchecked.h)

</details>



## Purpose and Scope

This document describes how Piper processes and converts input text into phonemes (sound units) that can be understood by the neural speech synthesis model. Text processing and phonemization represent the first crucial stage in Piper's text-to-speech pipeline, converting natural language text into a numerical representation that the model can use to generate speech.

For information about how these phoneme representations are used to synthesize audio, see [Audio Synthesis](#2.2).

## Overview of the Text-to-Speech Pipeline

Text processing and phonemization sit at the beginning of the TTS pipeline, converting raw text into model-ready representations.

```mermaid
flowchart LR
    Text["Input Text"] --> TextProc["Text Processing"]
    TextProc --> Phone["Phonemization"]
    Phone --> PhoneID["Phoneme ID Conversion"]
    PhoneID --> Model["Neural Model Inference"]
    Model --> Audio["Audio Generation"]

    classDef current fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class TextProc,Phone,PhoneID current;
```

Sources: [src/cpp/piper.cpp:446-616](), [src/cpp/piper.hpp:121-125]()

## Text Processing and Phonemization Pipeline

The conversion from text to phoneme IDs involves several specific steps. In the C++ implementation, this is orchestrated primarily within `textToAudio` and its variants.

```mermaid
flowchart TD
    subgraph "Text Processing (Code Entities)"
        Text["Raw Text Input"] --> MainLoop["main() line loop"]
        MainLoop --> TAudio["textToAudio()"]
    end

    subgraph "Phonemization (Code Entities)"
        TAudio --> TashkeelProc["tashkeel::tashkeel()"]
        TashkeelProc --> PPhon["piper::phonemize()"]
    end

    subgraph "Phoneme ID Conversion (Code Entities)"
        PPhon --> PIDs["piper::phonemes_to_ids()"]
        PIDs --> ModelInput["Ready for Model Inference"]
    end

    TAudio -.-> TashkeelCheck{"voice.phonemizeConfig.eSpeak.voice == 'ar'"}
    TashkeelCheck -.->|True| TashkeelProc

    PPhon --> |"eSpeakPhonemes"| ESpeakLib["espeak_TextToPhonemesWithTerminator"]
    PPhon --> |"TextPhonemes"| UTF8Lib["utf8::iterator"]
```

Sources: [src/cpp/piper.cpp:446-479](), [src/cpp/main.cpp:231-250](), [src/cpp/piper.cpp:170-186]()

## Phonemization Methods

Piper supports two primary methods of phonemization, determined by the `PhonemeType` enum:

### 1. eSpeak Phonemization (`eSpeakPhonemes`)

The default method uses the `espeak-ng` library. During initialization, `piper::initialize` sets the path to `espeak-ng-data` and prepares the library for calls to `espeak_TextToPhonemesWithTerminator`.

*   **Voice selection**: Defined in `PhonemizeConfig.eSpeak.voice`.
*   **Data Path**: Configured via `PiperConfig.eSpeakDataPath`.

Sources: [src/cpp/piper.hpp:37-40](), [src/cpp/piper.cpp:216-235](), [src/cpp/main.cpp:147-163]()

### 2. Text (Codepoint) Phonemization (`TextPhonemes`)

An alternative approach that treats each UTF-8 codepoint as a phoneme. This is used when the model is trained directly on characters rather than phonetic representations. The implementation uses `utf8::iterator` to extract codepoints from the input string.

Sources: [src/cpp/piper.cpp:36-44](), [src/cpp/piper.hpp:37-40](), [src/cpp/piper.cpp:70-73]()

## Phonemization Configuration

Phonemization is controlled by the `PhonemizeConfig` structure, which is populated from the voice's JSON configuration file by `parsePhonemizeConfig`.

```mermaid
classDiagram
    class PhonemizeConfig {
        +PhonemeType phonemeType
        +optional phonemeMap
        +map phonemeIdMap
        +PhonemeId idPad
        +PhonemeId idBos
        +PhonemeId idEos
        +bool interspersePad
        +eSpeakConfig eSpeak
    }
    
    class PhonemeType {
        <<enumeration>>
        eSpeakPhonemes
        TextPhonemes
    }
    
    class eSpeakConfig {
        +string voice
    }
    
    PhonemizeConfig --> PhonemeType
    PhonemizeConfig --> eSpeakConfig
```

Sources: [src/cpp/piper.hpp:36-50](), [src/cpp/piper.cpp:47-132]()

### Configuration in JSON Format

The configuration is extracted from the `configRoot` JSON object:

*   **espeak.voice**: The language code for eSpeak-ng (e.g., "en-us").
*   **phoneme_type**: Either "espeak" (default) or "text".
*   **phoneme_id_map**: A required mapping of phoneme strings (single codepoints) to a list of integer IDs.
*   **phoneme_map**: An optional mapping to transform one phoneme codepoint into another before ID conversion.

Sources: [src/cpp/piper.cpp:47-132]()

## Phoneme to ID Mapping

Phonemes are converted to integer IDs (`PhonemeId`) for model consumption. This logic is handled by `piper::phonemes_to_ids`.

1.  **Validation**: `parsePhonemizeConfig` ensures every key in `phoneme_id_map` is a single UTF-8 codepoint using `isSingleCodepoint`.
2.  **Special Tokens**:
    *   **PAD**: ID 0 (controlled by `idPad`).
    *   **BOS**: ID 1 (controlled by `idBos`).
    *   **EOS**: ID 2 (controlled by `idEos`).
3.  **Interspersing**: If `interspersePad` is true, a PAD ID is placed between every phoneme ID.

Sources: [src/cpp/piper.cpp:77-100](), [src/cpp/piper.hpp:44-47](), [src/cpp/piper.cpp:36-38]()

## Special Language Support

### Arabic Language Processing

For Arabic text, Piper supports automatic diacritization (tashkeel). If the voice is "ar", `piperConfig.useTashkeel` is enabled. The system loads a `libtashkeel` ONNX model (typically `libtashkeel_model.ort`) to process text before it reaches the phonemizer.

Sources: [src/cpp/main.cpp:170-186](), [src/cpp/piper.hpp:32-34]()

## Implementation Details

### Key Data Structures

| Data Structure | Description | Source |
|----------------|-------------|--------|
| `PhonemizeConfig` | Stores phoneme types, ID maps, and eSpeak settings. | [src/cpp/piper.hpp:39-50]() |
| `PiperConfig` | System-level paths for eSpeak data and Tashkeel models. | [src/cpp/piper.hpp:28-35]() |
| `Voice` | Container for configs and the ONNX session. | [src/cpp/piper.hpp:93-99]() |

### Core Functions

| Function | Purpose | Source |
|----------|---------|--------|
| `initialize()` | Sets up eSpeak-ng and Tashkeel states. | [src/cpp/piper.cpp:216-248]() |
| `parsePhonemizeConfig()` | Populates `PhonemizeConfig` from JSON. | [src/cpp/piper.cpp:47-132]() |
| `getCodepoint()` | Extracts the first UTF-8 codepoint from a string. | [src/cpp/piper.cpp:41-44]() |
| `textToAudio()` | High-level API to process text through phonemization to audio. | [src/cpp/piper.cpp:446-616]() |

## Example Phonemization Process

A text string like "Hello" is processed as follows:

1.  **Input**: "Hello"
2.  **Phonemization**: If `eSpeakPhonemes` is used, it calls `espeak-ng` to get IPA-like characters.
3.  **Mapping**: Each character is looked up in `phonemeIdMap`.
4.  **Formatting**: 
    *   Start with `idBos` (1).
    *   Add phoneme IDs. If `interspersePad` is true, add `idPad` (0) between them.
    *   End with `idEos` (2).
5.  **Output**: A `std::vector<PhonemeId>` ready for the ONNX inference session.

Sources: [src/cpp/piper.cpp:446-616](), [src/cpp/piper.hpp:44-47]()

## Integration with Voice Configuration

The phonemization process is configured per voice through the voice configuration JSON file, which is loaded during `loadVoice`.

```mermaid
flowchart TD
    VoiceJson["voice.onnx.json"] --> LoadVoice["loadVoice()"]
    LoadVoice --> ParsePhone["parsePhonemizeConfig()"]
    
    ParsePhone --> PhonemeIdMap["Populate phonemeIdMap"]
    ParsePhone --> PhonemeType["Set PhonemeType"]
    
    PhonemeType --> TextToAudio["textToAudio()"]
    PhonemeIdMap --> TextToAudio
    
    subgraph "External Libraries"
        ESpeak["espeak-ng"]
        Tashkeel["libtashkeel"]
    end
    
    TextToAudio --> ESpeak
    TextToAudio --> Tashkeel
```

Sources: [src/cpp/piper.cpp:309-333](), [src/cpp/piper.cpp:47-132](), [src/cpp/main.cpp:119-121]()

---

# Page: Audio Synthesis

# Audio Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/test_sentences/ar.txt](etc/test_sentences/ar.txt)
- [etc/test_sentences/test_ar.jsonl](etc/test_sentences/test_ar.jsonl)
- [etc/test_voice.onnx](etc/test_voice.onnx)
- [etc/test_voice.onnx.json](etc/test_voice.onnx.json)
- [src/cpp/main.cpp](src/cpp/main.cpp)
- [src/cpp/piper.cpp](src/cpp/piper.cpp)
- [src/cpp/piper.hpp](src/cpp/piper.hpp)
- [src/cpp/test.cpp](src/cpp/test.cpp)
- [src/cpp/wavfile.hpp](src/cpp/wavfile.hpp)

</details>



## Purpose and Scope

This document explains how Piper converts phoneme sequences into audible speech. It covers the audio synthesis process, which is the final stage in the text-to-speech pipeline where phoneme IDs are transformed into audio waveforms using a VITS-based model. This page details the C++ implementation of the synthesis engine, the use of ONNX Runtime, and the post-processing steps required to produce high-quality audio.

## Audio Synthesis Overview

Audio synthesis in Piper is the process of generating audio waveforms from sequences of phoneme IDs using neural network inference. The system uses the ONNX Runtime to execute exported VITS models. The synthesis system provides fine-grained control over speech characteristics such as speed, variation, and silence insertion.

### Code to Natural Language Mapping: Synthesis Flow

The following diagram maps the logical synthesis flow to specific C++ entities and functions within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Text Input"]
        Params["Synthesis Settings"]
        Output["Audio Output"]
    end

    subgraph "Code Entity Space"
        Main["main() in main.cpp"]
        TTA["textToAudio() in piper.cpp"]
        Voice["struct Voice in piper.hpp"]
        Syn["synthesize() in piper.cpp"]
        ORT["Ort::Session::Run()"]
        Wav["writeWavHeader() in wavfile.hpp"]
    end

    Input --> Main
    Main --> TTA
    Params --> Voice
    TTA --> Syn
    Syn --> ORT
    ORT --> Syn
    Syn --> TTA
    TTA --> Wav
    Wav --> Output

    style Main stroke-dasharray: 5 5
    style Syn stroke-width:4px
```
Sources: [src/cpp/main.cpp:231-353](), [src/cpp/piper.cpp:337-441](), [src/cpp/piper.hpp:93-99]()

## Synthesis Components

### Synthesis Configuration
The `SynthesisConfig` struct in `piper.hpp` stores the parameters that influence the VITS model's behavior and the resulting audio format.

| Member | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `noiseScale` | `float` | 0.667f | Controls the stochasticity of the flow-based generator. |
| `lengthScale` | `float` | 1.0f | Global speed control (<1.0 is faster, >1.0 is slower). |
| `noiseW` | `float` | 0.8f | Variation in phoneme durations. |
| `sampleRate` | `int` | 22050 | Audio samples per second. |
| `speakerId` | `optional<SpeakerId>` | null | ID for multi-speaker models. |
| `sentenceSilenceSeconds` | `float` | 0.2f | Padding added between sentences. |
| `phonemeSilenceSeconds` | `map<Phoneme, float>` | null | Custom silence durations for specific phonemes. |

Sources: [src/cpp/piper.hpp:52-69](), [src/cpp/piper.cpp:135-195]()

### The Synthesis Engine
The core logic resides in the `synthesize` function, which manages the transition from C++ data structures to ONNX tensors and back to PCM audio.

```mermaid
flowchart TD
    Start["synthesize() Call"] --> TensorPrep["Prepare ONNX Input Tensors"]
    
    subgraph "ONNX Runtime Interface"
        Input1["'input': Phoneme IDs"]
        Input2["'input_lengths': Sequence Length"]
        Input3["'scales': [noiseScale, lengthScale, noiseW]"]
        Input4["'sid': Speaker ID (Optional)"]
        Run["session.onnx.Run()"]
    end
    
    TensorPrep --> Input1 & Input2 & Input3 & Input4
    Input1 & Input2 & Input3 & Input4 --> Run
    
    Run --> FloatAudio["Raw Float Audio Output"]
    FloatAudio --> Norm["Normalization & Scaling"]
    Norm --> PCM["16-bit PCM Conversion"]
    PCM --> End["audioBuffer Filled"]
```
Sources: [src/cpp/piper.cpp:337-441]()

## Implementation Details

### ONNX Inference
Piper uses the `ModelSession` struct to wrap ONNX Runtime entities. During inference, it populates a vector of `Ort::Value` inputs. The model expects:
1. **input**: An `int64` tensor of phoneme IDs [src/cpp/piper.cpp:357-360]().
2. **input_lengths**: An `int64` tensor containing the length of the phoneme sequence [src/cpp/piper.cpp:364-367]().
3. **scales**: A `float32` tensor containing `noiseScale`, `lengthScale`, and `noiseW` [src/cpp/piper.cpp:371-374]().
4. **sid**: An optional `int64` tensor for the speaker index [src/cpp/piper.cpp:378-382]().

The inference is timed to calculate the `RealTimeFactor` [src/cpp/piper.cpp:390-407]().

### Audio Post-Processing and Normalization
The VITS model outputs raw floating-point audio. Piper performs the following steps to convert this to standard 16-bit PCM:

1.  **Amplitude Detection**: It scans the float buffer to find the maximum absolute value (`maxAudioValue`) [src/cpp/piper.cpp:413-419]().
2.  **Scaling**: It calculates a scale factor based on `MAX_WAV_VALUE` (32767.0f) to maximize volume without clipping [src/cpp/piper.cpp:422]().
3.  **Clamping**: Each sample is multiplied by the scale, clamped to the `int16_t` range, and cast [src/cpp/piper.cpp:424-431]().

Sources: [src/cpp/piper.cpp:29-31](), [src/cpp/piper.cpp:410-431]()

### Silence and Streaming
Piper handles text as a series of sentences. The `textToAudio` function iterates through processed sentences and:
1.  Synthesizes the phoneme IDs for the sentence.
2.  Appends silence based on `sentenceSilenceSeconds` [src/cpp/piper.cpp:584-589]().
3.  Appends specific phoneme silences if configured in `phonemeSilenceSeconds` [src/cpp/piper.cpp:574-582]().
4.  Optionally triggers an `audioCallback` for streaming output [src/cpp/piper.cpp:591-594]().

### WAV Formatting
For file output, Piper uses `writeWavHeader` defined in `wavfile.hpp`. This function constructs a standard RIFF/WAVE header including the `fmt` chunk (PCM, mono, 16-bit) and the `data` chunk size [src/cpp/wavfile.hpp:27-38]().

## Command Line Interface Integration

The `main.cpp` file provides the user interface for these synthesis parameters. Users can override model defaults using flags:

| Flag | RunConfig Member | Source |
| :--- | :--- | :--- |
| `--noise_scale` | `noiseScale` | [src/cpp/main.cpp:435-440]() |
| `--length_scale` | `lengthScale` | [src/cpp/main.cpp:441-446]() |
| `--noise_w` | `noiseW` | [src/cpp/main.cpp:447-452]() |
| `--sentence_silence` | `sentenceSilenceSeconds` | [src/cpp/main.cpp:453-458]() |

The CLI also supports a `jsonInput` mode where these parameters can be specified per-line for dynamic synthesis [src/cpp/main.cpp:77-84]().

Sources: [src/cpp/main.cpp:41-91](), [src/cpp/main.cpp:424-517]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.projectile](.projectile)
- [src/cpp/json.hpp](src/cpp/json.hpp)
- [src/cpp/main.cpp](src/cpp/main.cpp)
- [src/cpp/piper.cpp](src/cpp/piper.cpp)
- [src/cpp/piper.hpp](src/cpp/piper.hpp)
- [src/cpp/test.cpp](src/cpp/test.cpp)

</details>



This document describes the command-line interface (CLI) for the Piper text-to-speech system, which provides a fast and flexible way to generate speech from text. The CLI enables you to convert text to audio files (WAV format) or stream raw audio data for use in other applications.

## Overview of the CLI

Piper's command-line interface allows you to synthesize speech from text with various options to control voice selection, output format, and speech synthesis parameters. It accepts input from standard input (stdin) and can output to files or standard output (stdout).

### Data Flow Architecture

The CLI acts as a wrapper around the `piper` namespace functions, managing the lifecycle of the `Voice` and `PiperConfig` structures.

```mermaid
flowchart LR
    Text["Text Input (stdin)"] --> Main["main() src/cpp/main.cpp"]
    Main --> Parse["parseArgs()"]
    Parse --> RunConfig["RunConfig struct"]
    RunConfig --> Load["loadVoice()"]
    Load --> Voice["Voice struct"]
    Voice --> Synth["textToAudio() / textToWavFile()"]
    Synth --> Output["Output (WAV/Raw)"]
```

Sources: [src/cpp/main.cpp:100-125](), [src/cpp/main.cpp:231-367]()

## Basic Usage

The simplest way to use the Piper CLI:

```bash
echo 'Welcome to the world of speech synthesis!' | \
  ./piper --model en_US-lessac-medium.onnx --output_file welcome.wav
```

This command reads the text from standard input, processes it using the specified voice model, and saves the synthesized speech as a WAV file.

Sources: [src/cpp/main.cpp:403-446]()

## Command-Line Arguments

The Piper CLI arguments are parsed into a `RunConfig` structure [src/cpp/main.cpp:41-91]() which determines the execution path of the `main` function.

### Required Arguments

| Argument | Description |
|----------|-------------|
| `--model FILE` or `-m FILE` | Path to the ONNX voice model file [src/cpp/main.cpp:43]() |

### Optional Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--config FILE` or `-c FILE` | `<model-path>.json` | Path to the model configuration file [src/cpp/main.cpp:46]() |
| `--output_file FILE` or `-f FILE` | - | Path to output WAV file (use `-` for stdout) [src/cpp/main.cpp:53]() |
| `--output_dir DIR` or `-d DIR` | Current directory | Path to output directory for generated WAV files [src/cpp/main.cpp:53]() |
| `--output_raw` | - | Output raw audio to stdout as it becomes available [src/cpp/main.cpp:39]() |
| `--speaker NUM` | 0 | Speaker ID for multi-speaker voices [src/cpp/main.cpp:56]() |
| `--noise_scale NUM` | 0.667 | Generator noise (affects voice quality) [src/cpp/main.cpp:59]() |
| `--length_scale NUM` | 1.0 | Phoneme length (affects speech speed) [src/cpp/main.cpp:62]() |
| `--noise_w NUM` | 0.8 | Phoneme width noise (affects variation) [src/cpp/main.cpp:65]() |
| `--sentence_silence NUM`| 0.2 | Seconds of silence after each sentence [src/cpp/main.cpp:68]() |
| `--espeak_data DIR` | Next to exe | Path to espeak-ng data directory [src/cpp/main.cpp:71]() |
| `--tashkeel_model FILE` | - | Path to libtashkeel ONNX model (for Arabic) [src/cpp/main.cpp:75]() |
| `--json-input` | - | Parse stdin as JSON instead of text [src/cpp/main.cpp:84]() |
| `--use-cuda` | - | Use CUDA execution provider [src/cpp/main.cpp:90]() |

Sources: [src/cpp/main.cpp:41-91](), [src/cpp/main.cpp:457-561]()

## Input Methods

### Text Input
By default, `piper` reads lines from `std::cin` [src/cpp/main.cpp:231](). Each line is treated as a separate synthesis request.

### JSON Input
With `--json-input`, the CLI expects a JSON object per line [src/cpp/main.cpp:78-83](). The `main` loop parses this using `nlohmann::json` [src/cpp/main.cpp:236-240]().

```json
{
  "text": "Text to synthesize",
  "speaker_id": 0,
  "speaker": "speaker_name",
  "output_file": "output.wav"
}
```

Sources: [src/cpp/main.cpp:78-84](), [src/cpp/main.cpp:236-264]()

## Output Methods

The `OutputType` enum [src/cpp/main.cpp:39]() defines four behaviors:

1.  **OUTPUT_FILE**: Writes a single WAV file using `textToWavFile` [src/cpp/main.cpp:295]().
2.  **OUTPUT_DIRECTORY**: Generates a timestamped filename in the specified directory [src/cpp/main.cpp:305-313]().
3.  **OUTPUT_STDOUT**: Writes WAV data to `std::cout` [src/cpp/main.cpp:322]().
4.  **OUTPUT_RAW**: Uses a background thread `rawOutputProc` [src/cpp/main.cpp:94-96]() to stream 16-bit PCM samples directly as they are produced by `textToAudio` [src/cpp/main.cpp:333-351]().

### Code Entity Mapping: CLI to Engine

```mermaid
classDiagram
    class RunConfig {
        +OutputType outputType
        +path modelPath
        +bool jsonInput
        +bool useCuda
    }
    class PiperConfig {
        +string eSpeakDataPath
        +bool useTashkeel
    }
    class Voice {
        +PhonemizeConfig phonemizeConfig
        +SynthesisConfig synthesisConfig
        +ModelSession session
    }
    RunConfig ..> Voice : configures
    RunConfig ..> PiperConfig : configures
    main ..> loadVoice : calls
    main ..> initialize : calls
    main ..> textToAudio : calls
```

Sources: [src/cpp/main.cpp:41-91](), [src/cpp/piper.hpp:28-35](), [src/cpp/piper.hpp:93-99]()

## Multi-Speaker and Parameters

For multi-speaker models, the CLI resolves speaker IDs in `main.cpp`:
1.  Checks `--speaker` argument [src/cpp/main.cpp:486]().
2.  In JSON mode, checks `speaker_id` or maps `speaker` name to ID using `voice.modelConfig.speakerIdMap` [src/cpp/main.cpp:250-264]().

Synthesis parameters like `noiseScale`, `lengthScale`, and `noiseW` are applied to the `voice.synthesisConfig` object before synthesis [src/cpp/main.cpp:191-201]().

Sources: [src/cpp/main.cpp:250-264](), [src/cpp/piper.cpp:197-214](), [src/cpp/piper.hpp:52-69]()

## Advanced Usage: Raw Audio Streaming

The `--output_raw` mode implements a producer-consumer pattern. The `textToAudio` function calls an audio callback as chunks are ready, which pushes data into a `sharedAudioBuffer` [src/cpp/main.cpp:333-351](). The `rawOutputProc` thread waits on a `condition_variable` to write this buffer to `stdout` [src/cpp/main.cpp:94-96]().

```bash
echo 'Streaming test' | ./piper -m model.onnx --output_raw | aplay -r 22050 -f S16_LE -t raw -
```

Sources: [src/cpp/main.cpp:94-96](), [src/cpp/main.cpp:333-351]()

## Performance Metrics

After each synthesis, the CLI calculates the Real-Time Factor (RTF) using `chrono::steady_clock` [src/cpp/main.cpp:118-124]().
*   **inferSeconds**: Time spent in ONNX inference [src/cpp/piper.hpp:88]().
*   **audioSeconds**: Duration of generated audio [src/cpp/piper.hpp:89]().
*   **RTF**: `inferSeconds / audioSeconds` [src/cpp/piper.hpp:90]().

Sources: [src/cpp/main.cpp:355-357](), [src/cpp/piper.hpp:87-91]()

---

# Page: Voice Management

# Voice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VOICES.md](VOICES.md)
- [etc/test_sentences/ml.txt](etc/test_sentences/ml.txt)
- [script/generate_supported_languages.py](script/generate_supported_languages.py)
- [script/generate_voices_md.py](script/generate_voices_md.py)
- [src/python_run/piper/__main__.py](src/python_run/piper/__main__.py)
- [src/python_run/piper/download.py](src/python_run/piper/download.py)
- [src/python_run/piper/voices.json](src/python_run/piper/voices.json)
- [src/python_run/setup.py](src/python_run/setup.py)

</details>



This page documents Piper's voice management system, which handles the discovery, selection, configuration, and loading of voice models. Voice models provide the foundation for Piper's text-to-speech synthesis capabilities. For information about the actual text-to-speech process, see [Core TTS Engine](#2).

## Voice System Overview

Piper's voice system is built around ONNX model files and their associated configuration files. A voice in Piper consists of:

- An ONNX model file (`.onnx`) - Contains the trained neural network.
- A configuration file (`.onnx.json`) - Contains metadata and parameters for the voice.
- Speaker information (for multi-speaker models).

Each voice is organized by language, country code, speaker/dataset name, and quality level.

```mermaid
graph TD
    subgraph "Voice Hierarchy"
        Language["Language (e.g., en)"] --> CountryCode["Country Code (e.g., en_US)"]
        CountryCode --> Speaker["Speaker/Dataset (e.g., ljspeech)"]
        Speaker --> Quality["Quality Level (x_low, low, medium, high)"]
        Quality --> Files["Voice Files"]
    end

    subgraph "Voice Files"
        Model[".onnx Model File"] --- Config[".onnx.json Config File"]
    end

    subgraph "Voice Access Methods"
        CLI["piper binary / __main__.py"] --> VoiceSelection["Voice Selection"]
        Python["PiperVoice.load"] --> VoiceSelection
        VoiceSelection --> Files
    end
```

Sources: [VOICES.md:1-50](), [script/generate_voices_md.py:93-125](), [src/python_run/piper/__main__.py:108-108]()

## Voice Discovery and Catalog

Piper maintains a catalog of available voices in three primary formats:

1. `VOICES.md`: A human-readable list of all available voices with download links [VOICES.md:1-50]().
2. `voices.json`: A machine-readable registry containing file sizes, MD5 hashes, and language metadata [src/python_run/piper/voices.json:1-31]().
3. `script/generate_voices_md.py`: A utility script that organizes voices by language family and quality [script/generate_voices_md.py:78-130]().

The following diagram illustrates how the system resolves a voice name to physical files:

```mermaid
flowchart TD
    subgraph "Registry Entities"
        V_JSON["voices.json"]
        V_INFO["Voice Info Object"]
    end

    subgraph "Code Entities"
        GET_V["get_voices()"]
        ENSURE_V["ensure_voice_exists()"]
        FIND_V["find_voice()"]
    end

    V_JSON --> GET_V
    GET_V --> V_INFO
    V_INFO --> ENSURE_V
    ENSURE_V --> FIND_V
    FIND_V --> ONNX_PATH["Path to .onnx"]
    FIND_V --> JSON_PATH["Path to .onnx.json"]
```

Sources: [src/python_run/piper/download.py:23-45](), [src/python_run/piper/download.py:48-53](), [src/python_run/piper/download.py:130-140]()

## Voice Structure and Quality Levels

Piper provides voices at different quality levels, representing a trade-off between audio quality and computational requirements [script/generate_voices_md.py:72-72]():

| Quality Level | Description | Use Case |
|---------------|-------------|----------|
| `x_low` | Very small models (approx. 20MB) | Resource-constrained devices, fastest inference |
| `low` | Small models (approx. 60MB) | Embedded systems, fast inference |
| `medium` | Balanced models with good quality | General purpose, desktop systems |
| `high` | Large models with best quality | High-quality synthesis, powerful systems |

Each voice is identified by a combination of language code, speaker/dataset name, and quality level (e.g., `en_GB-alan-low`) [VOICES.md:47-50](). For details, see [Available Voices](#3.1).

Sources: [script/generate_voices_md.py:72-72](), [src/python_run/piper/voices.json:47-50]()

## Voice Configuration and Loading

When using Piper, voice selection occurs through command-line arguments or API calls. The `PiperVoice.load` method in the Python API or the `main` function in the CLI handles the initialization [src/python_run/piper/__main__.py:108-108]().

For multi-speaker models, a `speaker_id` is required to specify which voice should be used for synthesis. The mapping is defined in the `speaker_id_map` within the configuration file [src/python_run/piper/voices.json:15-15](). For details on configuration parameters, see [Voice Configuration](#3.2).

```mermaid
sequenceDiagram
    participant User as "User/Application"
    participant CLI as "piper.__main__"
    participant DL as "download.py"
    participant Voice as "PiperVoice"

    User->>CLI: --model {name}
    CLI->>DL: ensure_voice_exists()
    DL->>DL: Verify MD5/Size
    CLI->>Voice: load(model_path)
    Voice->>Voice: Parse .onnx.json
    CLI->>Voice: synthesize(text)
    Voice->>User: Audio Output
```

Sources: [src/python_run/piper/__main__.py:92-108](), [src/python_run/piper/download.py:48-105]()

## Voice Download Management

Voices are hosted on Hugging Face. The `download.py` module manages local storage and integrity checking using MD5 digests [src/python_run/piper/download.py:94-104]().

The general structure of voice download URLs follows this pattern:
`https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/{file}` [src/python_run/piper/download.py:11-11]().

For detailed information on the download process and the `voices.json` registry, see [Voice Download and Management](#3.3).

Sources: [src/python_run/piper/download.py:11-11](), [src/python_run/piper/voices.json:19-23]()

## Language Support

Piper supports a wide range of languages. The `_LANGUAGES` registry in the generation scripts defines the native names and country codes for over 40 languages [script/generate_voices_md.py:26-70]().

| Language Family | Language Codes | Examples |
|-----------------|---------------|----------|
| Arabic | `ar_JO` | kareem |
| Catalan | `ca_ES` | upc_ona, upc_pau |
| German | `de_DE` | thorsten, ramona, karlsson |
| English | `en_US`, `en_GB` | ljspeech, ryan, alan |

For a complete list of available voices and the language registry, see [Available Voices](#3.1).

Sources: [script/generate_voices_md.py:26-70](), [VOICES.md:3-54]()

---

# Page: Available Voices

# Available Voices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VOICES.md](VOICES.md)
- [etc/nabu_casa_sponsored.png](etc/nabu_casa_sponsored.png)
- [etc/nabu_casa_sponsored.svg](etc/nabu_casa_sponsored.svg)
- [etc/test_sentences/ar.txt](etc/test_sentences/ar.txt)
- [etc/test_sentences/ca.txt](etc/test_sentences/ca.txt)
- [etc/test_sentences/cy.txt](etc/test_sentences/cy.txt)
- [etc/test_sentences/da.txt](etc/test_sentences/da.txt)
- [etc/test_sentences/de.txt](etc/test_sentences/de.txt)
- [etc/test_sentences/en.txt](etc/test_sentences/en.txt)
- [etc/test_sentences/es.txt](etc/test_sentences/es.txt)
- [etc/test_sentences/fa.txt](etc/test_sentences/fa.txt)
- [etc/test_sentences/fr.txt](etc/test_sentences/fr.txt)
- [etc/test_sentences/hi.txt](etc/test_sentences/hi.txt)
- [etc/test_sentences/id.txt](etc/test_sentences/id.txt)
- [etc/test_sentences/ka.txt](etc/test_sentences/ka.txt)
- [etc/test_sentences/ml.txt](etc/test_sentences/ml.txt)
- [etc/test_sentences/nl.txt](etc/test_sentences/nl.txt)
- [etc/test_sentences/no.txt](etc/test_sentences/no.txt)
- [etc/test_sentences/pl.txt](etc/test_sentences/pl.txt)
- [etc/test_sentences/ru.txt](etc/test_sentences/ru.txt)
- [etc/test_sentences/sl.txt](etc/test_sentences/sl.txt)
- [etc/test_sentences/te.txt](etc/test_sentences/te.txt)
- [etc/test_sentences/test_ar.jsonl](etc/test_sentences/test_ar.jsonl)
- [etc/test_sentences/test_ca.jsonl](etc/test_sentences/test_ca.jsonl)
- [etc/test_sentences/test_da.jsonl](etc/test_sentences/test_da.jsonl)
- [etc/test_sentences/test_de.jsonl](etc/test_sentences/test_de.jsonl)
- [etc/test_sentences/test_en-us.jsonl](etc/test_sentences/test_en-us.jsonl)
- [etc/test_sentences/test_es.jsonl](etc/test_sentences/test_es.jsonl)
- [etc/test_sentences/test_fr.jsonl](etc/test_sentences/test_fr.jsonl)
- [etc/test_sentences/test_ka.jsonl](etc/test_sentences/test_ka.jsonl)
- [etc/test_sentences/test_nb.jsonl](etc/test_sentences/test_nb.jsonl)
- [etc/test_sentences/test_nl.jsonl](etc/test_sentences/test_nl.jsonl)
- [etc/test_sentences/test_pl.jsonl](etc/test_sentences/test_pl.jsonl)
- [etc/test_sentences/test_ru.jsonl](etc/test_sentences/test_ru.jsonl)
- [etc/test_sentences/test_vi.jsonl](etc/test_sentences/test_vi.jsonl)
- [etc/test_sentences/test_zh-cn.jsonl](etc/test_sentences/test_zh-cn.jsonl)
- [etc/test_sentences/vi.txt](etc/test_sentences/vi.txt)
- [etc/test_sentences/zh.txt](etc/test_sentences/zh.txt)
- [etc/test_voice.onnx](etc/test_voice.onnx)
- [etc/test_voice.onnx.json](etc/test_voice.onnx.json)
- [script/generate_supported_languages.py](script/generate_supported_languages.py)
- [script/generate_voices_md.py](script/generate_voices_md.py)

</details>



This document provides a comprehensive listing of the voice models available for use with the Piper text-to-speech system. For information about voice configuration details and parameters, see [Voice Configuration](3.2). For help with downloading and managing voices, see [Voice Download and Management](3.3).

## Voice Organization

Piper voices are organized hierarchically by language, speaker/dataset, and quality level. Each voice is represented by two essential files:

1.  A `.onnx` model file containing the trained neural network.
2.  A `.onnx.json` configuration file specifying phoneme sets and other voice parameters [README.md:55-58]().

### Voice Naming Convention

Voice files follow a consistent naming pattern that identifies language, speaker, and quality. The logic for this naming is implemented in the voice generation scripts [script/generate_voices_md.py:100-105]().

```
{language_code}-{speaker_name}-{quality_level}.onnx
{language_code}-{speaker_name}-{quality_level}.onnx.json
```

Where:
*   `language_code`: In format `{language}_{country}` (e.g., `en_US`, `de_DE`) [script/generate_voices_md.py:26-70]().
*   `speaker_name`: Identifies the voice dataset or speaker (e.g., `lessac`, `thorsten`) [VOICES.md:39-48]().
*   `quality_level`: Indicates model size and audio quality (`x_low`, `low`, `medium`, `high`) [script/generate_voices_md.py:72]().

### Code-to-Entity Mapping: Voice Naming

This diagram shows how the naming convention relates to the `Voice` dataclass used in management scripts.

```mermaid
graph LR
    subgraph "script/generate_voices_md.py"
        VoiceClass["class Voice"]
        VoiceClass --> lang_code["lang_code (e.g. en_GB)"]
        VoiceClass --> dataset["dataset (e.g. alan)"]
        VoiceClass --> quality["quality (e.g. medium)"]
    end

    subgraph "File System / URI"
        FileName["{lang_code}-{dataset}-{quality}.onnx"]
        FileName -.-> lang_code
        FileName -.-> dataset
        FileName -.-> quality
    end
```
Sources: [script/generate_voices_md.py:9-17](), [script/generate_voices_md.py:105-130]()

## Voice Directory Structure

Voice files are organized in a hierarchical directory structure on the Hugging Face repository. The URL structure is derived from the language family and code [script/generate_voices_md.py:84-92]().

```
{language_family}/{language_code}/{speaker_name}/{quality_level}/{language_code}-{speaker_name}-{quality_level}.onnx
```

For example, the Arabic `kareem` voice in `low` quality is located at:
`ar/ar_JO/kareem/low/ar_JO-kareem-low.onnx` [VOICES.md:5]().

```mermaid
graph TD
    root["Piper Voices Repository"]
    root --> langFamily["Language Family\n(e.g., ar)"]
    langFamily --> langCode["Language Code\n(e.g., ar_JO)"]
    langCode --> speaker["Speaker/Dataset\n(e.g., kareem)"]
    speaker --> quality["Quality Level\n(e.g., low)"]
    quality --> modelFile["ar_JO-kareem-low.onnx"]
    quality --> configFile["ar_JO-kareem-low.onnx.json"]
```
Sources: [script/generate_voices_md.py:107-119](), [VOICES.md:3-6]()

## Quality Levels

Piper voices are categorized into quality levels that map to specific model architectures and performance profiles. These levels are defined in a priority map for sorting and selection [script/generate_voices_md.py:72]().

| Quality Level | Priority Value | Description |
| :--- | :--- | :--- |
| **x_low** | 0 | Smallest models, highest performance on low-end hardware. |
| **low** | 1 | Optimized for Raspberry Pi 4 level devices. |
| **medium** | 2 | Standard quality, recommended for most desktop/server use. |
| **high** | 3 | Highest fidelity, requires more computational resources. |

Sources: [script/generate_voices_md.py:72](), [VOICES.md:9-41]()

## Language Registry

Piper uses a centralized language registry to map language codes to native names and countries. This is defined in the `_LANGUAGES` dictionary [script/generate_voices_md.py:26-70]().

### Language Metadata Entity Mapping

```mermaid
graph TD
    subgraph "script/generate_supported_languages.py"
        LangDict["_LANGUAGES: Dict[str, Language]"]
        LangClass["class Language"]
        
        LangDict -->|"key: 'ar_JO'"| LangInst["Language('العربية', 'Arabic', 'Jordan')"]
        LangInst --> native["native: 'العربية'"]
        LangInst --> english["english: 'Arabic'"]
        LangInst --> country["country: 'Jordan'"]
    end
```
Sources: [script/generate_supported_languages.py:5-53](), [script/generate_voices_md.py:26-70]()

## Supported Languages

The following languages are currently supported. Each entry includes the language code and its native representation used in the registry.

| Language Code | Native Name | Country | Example Dataset |
| :--- | :--- | :--- | :--- |
| `ar_JO` | العربية | Jordan | kareem |
| `ca_ES` | Català | Spain | upc_ona |
| `cs_CZ` | Čeština | Czech Republic | jirka |
| `cy_GB` | Cymraeg | Great Britain | bu_tts |
| `da_DK` | Dansk | Denmark | talesyntese |
| `de_DE` | Deutsch | Germany | thorsten |
| `el_GR` | Ελληνικά | Greece | rapunzelina |
| `en_GB` | English | Great Britain | alan |
| `en_US` | English | United States | lessac |
| `es_ES` | Español | Spain | sharvard |
| `fa_IR` | فارسی | Iran | amir |
| `fi_FI` | Suomi | Finland | harri |
| `fr_FR` | Français | France | siwis |
| `hu_HU` | Magyar | Hungary | anna |
| `it_IT` | Italiano | Italy | riccardo |
| `ka_GE` | ქართული ენა | Georgia | natia |
| `kk_KZ` | қазақша | Kazakhstan | kazakh_soft |
| `ne_NP` | नेपाली | Nepal | ne_google |
| `nl_BE` | Nederlands | Belgium | rd_h_vlaams |
| `no_NO` | Norsk | Norway | tts_bakery |
| `pl_PL` | Polski | Poland | darka |
| `pt_BR` | Português | Brazil | edresson |
| `ru_RU` | Русский | Russia | irina |
| `tr_TR` | Türkçe | Turkey | dfki |
| `uk_UA` | украї́нська мо́ва | Ukraine | lada |
| `vi_VN` | Tiếng Việt | Vietnam | 25_female |
| `zh_CN` | 简体中文 | China | huayan |

Sources: [script/generate_voices_md.py:26-70](), [script/generate_supported_languages.py:12-53](), [VOICES.md:3-60]()

## Multi-Speaker Models

Many models (especially those in the `medium` and `high` tiers) support multiple speakers. The speaker selection is handled via a `speaker_id` which maps to a specific embedding in the VITS model.

*   **Mapping**: The `.onnx.json` config contains a `speaker_id_map` for resolving names to IDs.
*   **Inference**: The ID is passed as an input tensor to the ONNX model.

Sources: [etc/test_voice.onnx.json](), [README.md:114-126]()

## Voice Validation and Testing

To ensure quality across languages, the repository maintains a set of test sentences and pre-processed phoneme IDs for various languages.

*   **Test Sentences**: Located in `etc/test_sentences/{lang}.txt` [etc/test_sentences/ar.txt:1-5]().
*   **Phoneme ID Reference**: JSONL files in `etc/test_sentences/test_{lang}.jsonl` provide the ground-truth `phoneme_ids` and `processed_text` used for verification [etc/test_sentences/test_ar.jsonl:1-3]().

Sources: [etc/test_sentences/ar.txt](), [etc/test_sentences/test_ar.jsonl](), [etc/test_sentences/test_en-us.jsonl]()

---

# Page: Voice Configuration

# Voice Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/test_sentences/ar.txt](etc/test_sentences/ar.txt)
- [etc/test_sentences/test_ar.jsonl](etc/test_sentences/test_ar.jsonl)
- [etc/test_voice.onnx](etc/test_voice.onnx)
- [etc/test_voice.onnx.json](etc/test_voice.onnx.json)
- [src/python_run/.gitignore](src/python_run/.gitignore)
- [src/python_run/MANIFEST.in](src/python_run/MANIFEST.in)
- [src/python_run/piper/__init__.py](src/python_run/piper/__init__.py)
- [src/python_run/piper/config.py](src/python_run/piper/config.py)
- [src/python_run/piper/const.py](src/python_run/piper/const.py)
- [src/python_run/piper/file_hash.py](src/python_run/piper/file_hash.py)
- [src/python_run/piper/util.py](src/python_run/piper/util.py)
- [src/python_run/piper/voice.py](src/python_run/piper/voice.py)

</details>



Voice Configuration in Piper defines how text is processed and synthesized into speech using specific voice models. This page explains the structure and parameters of voice configuration files, which control phoneme mapping, audio quality, and inference behavior, as well as the underlying Python classes that manage these settings.

## Voice Configuration File Format

In Piper, voice configurations are stored in JSON files with an `.onnx.json` extension. Each configuration file is paired with an ONNX model file (`.onnx`) that contains the actual neural network weights. The `PiperVoice.load` method automatically looks for this JSON file by appending `.json` to the model path if a specific config path is not provided [src/python_run/piper/voice.py:31-35]().

### Voice Configuration Structure

```mermaid
graph TD
    subgraph "PiperConfig (Python Class)"
        SampleRate["sample_rate: int"]
        EspeakVoice["espeak_voice: str"]
        PhonemeType["phoneme_type: Enum"]
        Inference["Inference Defaults"]
        IDMap["phoneme_id_map: Mapping"]
    end

    subgraph "VoiceConfigFile (.onnx.json)"
        AudioSettings["audio"] --> JSON_SR["sample_rate"]
        EspeakSettings["espeak"] --> JSON_EV["voice"]
        InferenceParams["inference"] --> NoiseScale["noise_scale"]
        InferenceParams --> LengthScale["length_scale"]
        InferenceParams --> NoiseW["noise_w"]
        PhonemeIdMap["phoneme_id_map"]
        NumSpeakers["num_speakers"]
        SpeakerIdMap["speaker_id_map"]
    end
    
    PiperConfig -- "from_dict()" --> VoiceConfigFile
```

Sources: [src/python_run/piper/config.py:12-54](), [etc/test_voice.onnx.json:1-409]()

## Configuration Parameters

### Audio Settings
The `audio` section contains parameters related to audio output:
- `sample_rate`: The sample rate of the generated audio (e.g., 16000 or 22050). This is used by `PiperVoice.synthesize` to set the WAV file framerate [src/python_run/piper/voice.py:100]().

Sources: [etc/test_voice.onnx.json:2-4](), [src/python_run/piper/config.py:45]()

### Espeak and Phoneme Settings
- `espeak.voice`: The eSpeak NG voice used for phonemization (e.g., "en-us") [src/python_run/piper/config.py:50]().
- `phoneme_type`: Determines if the system uses `espeak` or raw `text` (UTF-8 codepoints) for phonemization [src/python_run/piper/config.py:7-9]().
- `phoneme_id_map`: A mapping of phoneme strings to sequences of integer IDs. These IDs correspond to the input expected by the ONNX model [src/python_run/piper/config.py:51]().

Sources: [src/python_run/piper/voice.py:57-87](), [etc/test_voice.onnx.json:14-405]()

### Inference Defaults
These parameters are stored in the `inference` section and provide default values for the synthesis process:
- `noise_scale`: Controls the variation in voice characteristics (default: 0.667) [src/python_run/piper/config.py:46]().
- `length_scale`: Adjusts the speech rate (default: 1.0) [src/python_run/piper/config.py:47]().
- `noise_w`: Controls the variation in phoneme durations (default: 0.8) [src/python_run/piper/config.py:48]().

Sources: [src/python_run/piper/config.py:40-48](), [etc/test_voice.onnx.json:8-12]()

## Implementation Details

### The PiperConfig Dataclass
The `PiperConfig` class acts as the internal representation of the JSON configuration. It is initialized via `PiperConfig.from_dict` [src/python_run/piper/config.py:39-53]().

### Data Flow: Text to ONNX Input
The following diagram illustrates how configuration data guides the transformation of input text into tensors for the ONNX runtime.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        InputText["'Hello'"]
    end

    subgraph "Code Entity Space (piper.voice)"
        PV_Phonemize["PiperVoice.phonemize()"]
        PV_ToIds["PiperVoice.phonemes_to_ids()"]
        PV_Synthesize["PiperVoice.synthesize_ids_to_raw()"]
    end

    subgraph "ONNX Runtime Space"
        Session["onnxruntime.InferenceSession"]
        InputTensor["'input' tensor"]
        ScalesTensor["'scales' tensor"]
    end

    InputText --> PV_Phonemize
    PV_Phonemize -- "uses espeak_voice" --> PV_ToIds
    PV_ToIds -- "uses phoneme_id_map" --> PV_Synthesize
    PV_Synthesize -- "constructs args" --> Session
    
    PV_Synthesize -- "noise_scale, length_scale, noise_w" --> ScalesTensor
    PV_ToIds -- "integer IDs" --> InputTensor
```

Sources: [src/python_run/piper/voice.py:57-185](), [src/python_run/piper/config.py:12-54]()

### Multi-Speaker Support
Piper supports multi-speaker models using the following logic in `synthesize_ids_to_raw`:
1. If `num_speakers` is $\le 1$, `speaker_id` is forced to `None` [src/python_run/piper/voice.py:171-172]().
2. If `num_speakers` $> 1$ and no `speaker_id` is provided, it defaults to `0` [src/python_run/piper/voice.py:174-176]().
3. If a `speaker_id` is present, it is passed to the ONNX model as the `sid` input [src/python_run/piper/voice.py:178-180]().

Sources: [src/python_run/piper/voice.py:171-180](), [etc/test_voice.onnx.json:407-408]()

## Phoneme Mapping Implementation
The `phonemes_to_ids` function uses the `phoneme_id_map` from the configuration to convert phoneme strings into the specific integer sequences required by the model. It automatically handles special tokens defined in `piper.const`:
- `BOS` (`^`): Beginning of sentence [src/python_run/piper/const.py:4]().
- `EOS` (`$`): End of sentence [src/python_run/piper/const.py:5]().
- `PAD` (`_`): Inter-phoneme padding [src/python_run/piper/const.py:3]().

```python
# Implementation logic in PiperVoice.phonemes_to_ids
ids: List[int] = list(id_map[BOS])
for phoneme in phonemes:
    if phoneme in id_map:
        ids.extend(id_map[phoneme])
        ids.extend(id_map[PAD])
ids.extend(id_map[EOS])
```

Sources: [src/python_run/piper/voice.py:72-87](), [src/python_run/piper/const.py:1-6]()

## Summary Table of Configuration Fields

| JSON Field | PiperConfig Attribute | Type | Description |
| :--- | :--- | :--- | :--- |
| `audio.sample_rate` | `sample_rate` | `int` | Output Hz (e.g. 22050) |
| `espeak.voice` | `espeak_voice` | `str` | eSpeak-ng voice identifier |
| `inference.noise_scale` | `noise_scale` | `float` | Variation in voice |
| `inference.length_scale`| `length_scale` | `float` | Speed (higher = slower) |
| `inference.noise_w` | `noise_w` | `float` | Phoneme duration variation |
| `phoneme_id_map` | `phoneme_id_map` | `Mapping` | Phoneme string to ID list |
| `num_speakers` | `num_speakers` | `int` | Capacity of the model |

Sources: [src/python_run/piper/config.py:12-54](), [etc/test_voice.onnx.json:1-409]()

---

# Page: Voice Download and Management

# Voice Download and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python_run/.gitignore](src/python_run/.gitignore)
- [src/python_run/MANIFEST.in](src/python_run/MANIFEST.in)
- [src/python_run/piper/__init__.py](src/python_run/piper/__init__.py)
- [src/python_run/piper/__main__.py](src/python_run/piper/__main__.py)
- [src/python_run/piper/config.py](src/python_run/piper/config.py)
- [src/python_run/piper/const.py](src/python_run/piper/const.py)
- [src/python_run/piper/download.py](src/python_run/piper/download.py)
- [src/python_run/piper/file_hash.py](src/python_run/piper/file_hash.py)
- [src/python_run/piper/util.py](src/python_run/piper/util.py)
- [src/python_run/piper/voices.json](src/python_run/piper/voices.json)
- [src/python_run/requirements_gpu.txt](src/python_run/requirements_gpu.txt)
- [src/python_run/script/format](src/python_run/script/format)
- [src/python_run/script/lint](src/python_run/script/lint)
- [src/python_run/script/piper](src/python_run/script/piper)
- [src/python_run/script/setup](src/python_run/script/setup)
- [src/python_run/setup.py](src/python_run/setup.py)

</details>



This document explains how to download, install and manage voice models in Piper. It covers the voice file structure, discovery mechanism, automated download processes, and manual voice management using the Python-based management system.

## Voice System Overview

Piper's voice system is built around downloadable voice models hosted on Hugging Face. Each voice requires two key files for inference:

1.  **ONNX model file (`.onnx`)**: Contains the trained neural network for speech synthesis.
2.  **JSON configuration file (`.onnx.json`)**: Contains metadata, phoneme mappings, and synthesis parameters.

The `piper-tts` Python package includes a `voices.json` registry that acts as a central catalog for discovery and integrity verification [src/python_run/piper/voices.json:1-16]().

### Voice Download Data Flow

The following diagram illustrates the relationship between the remote Hugging Face repository and the local management logic.

**Figure 1: Remote to Local Data Flow**
```mermaid
graph TD
    subgraph "Remote (Hugging Face)"
        HF_REPO["rhasspy/piper-voices"]
        REMOTE_V_JSON["voices.json Catalog"]
        ONNX_FILES[".onnx Models"]
        CONFIG_FILES[".onnx.json Configs"]
    end

    subgraph "Local Code Entities"
        GET_VOICES["download.py: get_voices()"]
        ENSURE_VOICE["download.py: ensure_voice_exists()"]
        VERIFY["download.py: get_file_hash()"]
        FIND_VOICE["download.py: find_voice()"]
    end

    subgraph "Storage"
        LOCAL_DATA_DIR["Data Directories (data_dirs)"]
        EMBEDDED_JSON["piper/voices.json (Embedded)"]
    end

    HF_REPO --> REMOTE_V_JSON
    REMOTE_V_JSON -- "urllib.request" --> GET_VOICES
    GET_VOICES -- "Update" --> EMBEDDED_JSON
    
    ENSURE_VOICE -- "Check MD5/Size" --> VERIFY
    VERIFY -- "Validate" --> LOCAL_DATA_DIR
    
    ENSURE_VOICE -- "Download Missing" --> HF_REPO
    FIND_VOICE -- "Locate Paths" --> LOCAL_DATA_DIR
```
Sources: [src/python_run/piper/download.py:11-129](), [src/python_run/piper/voices.json:1-31]()

## Voice Discovery and the Registry

Piper discovers available voices through a JSON catalog. This catalog is either embedded within the package or updated dynamically from the web.

### The voices.json Registry
The registry provides structured metadata for every voice, including:
*   **Language**: Language code, family, and region [src/python_run/piper/voices.json:5-12]().
*   **Quality**: Tier of the model (e.g., `x_low`, `medium`) [src/python_run/piper/voices.json:13-13]().
*   **File Manifest**: Specific paths on Hugging Face, file sizes in bytes, and MD5 digests for integrity checking [src/python_run/piper/voices.json:16-29]().
*   **Aliases**: Alternative names for backwards compatibility [src/python_run/piper/voices.json:30-30]().

### Discovery Logic
The `get_voices` function in `download.py` manages the catalog lifecycle:
1.  If `update_voices` is `True`, it downloads the latest `voices.json` from Hugging Face to the local `download_dir` [src/python_run/piper/download.py:30-37]().
2.  It prefers the downloaded version over the version embedded in the package [src/python_run/piper/download.py:39-41]().
3.  It loads the JSON into a dictionary for use by the downloader and CLI [src/python_run/piper/download.py:43-45]().

Sources: [src/python_run/piper/download.py:23-46](), [src/python_run/piper/voices.json:1-63]()

## Automatic Voice Download and Verification

The `ensure_voice_exists` function is the primary entry point for managing local voice files. It ensures that the required files for a specific voice name are present and valid.

### Integrity Checking
Piper uses both file size and MD5 hashing to verify files:
1.  **Size Check**: Compares `data_file_path.stat().st_size` against the `size_bytes` value in the registry [src/python_run/piper/download.py:82-92]().
2.  **MD5 Check**: Uses `get_file_hash` (from `file_hash.py`) to compute the local MD5 and compares it against `md5_digest` from the registry [src/python_run/piper/download.py:94-104]().

### Download Execution
If files are missing or invalid, they are added to a `files_to_download` set. Piper then:
1.  Constructs the Hugging Face URL using the format: `https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/{file}` [src/python_run/piper/download.py:11-117]().
2.  Downloads the file using `urllib.request.urlopen` and saves it to the `download_dir` [src/python_run/piper/download.py:121-127]().
3.  Skips metadata-only files like `MODEL_CARD` [src/python_run/piper/download.py:16-16]().

**Figure 2: CLI Model Resolution Logic**
```mermaid
flowchart TD
    START["__main__.py: main()"] --> CHECK_PATH{"model_path.exists()?"}
    CHECK_PATH -- "Yes" --> LOAD["PiperVoice.load()"]
    
    CHECK_PATH -- "No" --> GET_V["download.py: get_voices()"]
    GET_V --> ALIAS["Resolve Aliases"]
    ALIAS --> ENSURE["download.py: ensure_voice_exists()"]
    
    ENSURE --> VERIFY_LOCAL{"Files valid locally?"}
    VERIFY_LOCAL -- "No" --> DOWNLOAD["Download from HF"]
    VERIFY_LOCAL -- "Yes" --> FIND["download.py: find_voice()"]
    DOWNLOAD --> FIND
    
    FIND --> LOAD
```
Sources: [src/python_run/piper/__main__.py:92-108](), [src/python_run/piper/download.py:48-129]()

## Manual Management and Storage

While the automatic system is preferred, Piper supports manual management by searching through multiple data directories.

### Data Directories
The CLI allows specifying multiple directories to search for voices via the `--data-dir` (or `--data_dir`) argument [src/python_run/piper/__main__.py:61-67](). 
*   The search happens in the order directories are provided.
*   The first directory in the list is used as the default `download_dir` if none is explicitly provided [src/python_run/piper/__main__.py:87-89]().

### Locating Files
The `find_voice` function takes a voice name and a list of directories. It iterates through each directory looking for a pair of files: `{name}.onnx` and `{name}.onnx.json` [src/python_run/piper/download.py:130-137](). Both must exist for the voice to be considered "found".

Sources: [src/python_run/piper/download.py:130-140](), [src/python_run/piper/__main__.py:61-90]()

## Implementation Summary

| Component | File | Key Responsibility |
|-----------|------|-------------------|
| Registry | `voices.json` | Metadata, MD5 hashes, and remote paths for all official voices. |
| Downloader | `download.py` | Catalog updates, MD5 verification, and Hugging Face integration. |
| Integrity | `file_hash.py` | MD5 checksum calculation. |
| CLI Entry | `__main__.py` | Orchestrates discovery, alias resolution, and loading. |

Sources: [src/python_run/piper/download.py:1-140](), [src/python_run/piper/__main__.py:1-159](), [src/python_run/piper/voices.json:1-100]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [TRAINING.md](TRAINING.md)
- [notebooks/piper_multilingual_training_notebook.ipynb](notebooks/piper_multilingual_training_notebook.ipynb)
- [src/python/.dockerignore](src/python/.dockerignore)
- [src/python/Dockerfile](src/python/Dockerfile)
- [src/python/requirements.txt](src/python/requirements.txt)
- [src/python/run-docker](src/python/run-docker)
- [src/python_run/requirements.txt](src/python_run/requirements.txt)

</details>



The Piper training pipeline is a comprehensive system for training new text-to-speech voice models based on the VITS architecture. This document provides an overview of the end-to-end process, from data preparation to model export and benchmarking.

For information about using pre-trained models for speech synthesis, see [Core TTS Engine](#2).

## Pipeline Overview

The Piper training pipeline consists of four main stages:

```mermaid
flowchart LR
    subgraph "Data Preparation"
        RawAudio["Raw Audio Files"] --> AudioNorm["Audio Normalization"]
        TextCorpus["Text Corpus"] --> Phonemize["Phonemization"]
        AudioNorm --> Dataset["Dataset Creation"]
        Phonemize --> Dataset
    end

    subgraph "Model Training"
        Dataset --> TrainModel["Train VITS Model"]
        TrainModel --> ModelCheckpoint["Model Checkpoint (.ckpt)"]
    end

    subgraph "Model Export"
        ModelCheckpoint --> ExportONNX["Export to ONNX"]
        ExportONNX --> ONNXModel["ONNX Model (.onnx)"]
        ExportONNX --> ConfigJSON["Config (.onnx.json)"]
    end

    subgraph "Benchmarking"
        ONNXModel --> Benchmark["Performance Benchmarking"]
        ConfigJSON --> Benchmark
        Benchmark --> Release["Model Release"]
    end
```

Sources: [TRAINING.md:9-13](), [src/python/piper_train/preprocess.py:1-10]()

## Data Preparation

The first stage involves processing raw audio files and text transcripts into a format suitable for the VITS training loop. This is primarily handled by the `piper_train.preprocess` module.

```mermaid
flowchart TD
    subgraph "Input Dataset Formats"
        LJ["LJSpeech (id|text)"]
        Mycroft["Mycroft (id|speaker|text)"]
    end
    
    subgraph "preprocess.py"
        Audio["WAV Files"] --> Norm["Audio Normalization (.pt)"]
        Text["Transcripts"] --> Phonemes["Phonemization"]
        Phonemes --> IDs["Phoneme IDs"]
        Norm --> JSONL["dataset.jsonl"]
        IDs --> JSONL
    end
    
    LJ --> Audio
    LJ --> Text
    Mycroft --> Audio
    Mycroft --> Text
```

Sources: [TRAINING.md:49-97](), [src/python/piper_train/preprocess.py:34-106]()

The preparation process includes:
*   **Audio Normalization**: Converting raw WAVs into normalized tensors (`.pt` files).
*   **Phonemization**: Converting text to phonemes using `espeak-ng` or a custom alphabet.
*   **Mapping**: Creating `phoneme_id_map` and `speaker_id_map` in a generated `config.json`.

For details, see [Data Preparation](#4.1).

## Model Training

Piper uses the VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) architecture. Training is managed via PyTorch Lightning.

```mermaid
flowchart TD
    subgraph "piper_train.vits"
        Config["config.py (Hyperparams)"]
        Models["models.py (VitsModel)"]
    end

    subgraph "Training Loop"
        JSONL["dataset.jsonl"] --> Loader["DataLoader"]
        Loader --> VitsModel["PyTorch Lightning Module"]
        VitsModel --> Checkpoint["Checkpoint (.ckpt)"]
    end
```

Sources: [TRAINING.md:146-181](), [src/python/piper_train/vits/config.py:30-45]()

Key training features:
*   **Quality Presets**: Supports `low` (16kHz), `medium` (22.05kHz), and `high` (22.05kHz, larger model) presets.
*   **Fine-tuning**: Highly recommended to fine-tune from existing checkpoints rather than training from scratch.
*   **Multi-speaker**: Support for datasets with multiple speaker IDs.

For details, see [Training Models](#4.2).

## Model Export

Once a model is trained, the PyTorch Lightning checkpoint (`.ckpt`) must be converted to an ONNX model for high-performance inference.

```mermaid
flowchart LR
    CKPT[".ckpt Checkpoint"] --> Export["export_onnx.py"]
    Export --> ONNX[".onnx Model"]
    Export --> JSON[".onnx.json Config"]
```

Sources: [TRAINING.md:184-192](), [src/python/piper_train/export_onnx.py:16-104]()

The export process:
1.  Loads the model state from the checkpoint.
2.  Removes weight normalization for faster inference.
3.  Exports the graph with dynamic axes for variable-length text and audio.
4.  Generates the metadata JSON required by the Piper C++ engine.

For details, see [Exporting Models](#4.3).

## Model Benchmarking

Benchmarking evaluates the efficiency of the exported model across different backends (PyTorch, ONNX Runtime, TorchScript).

*   **RTF (Real Time Factor)**: Measures synthesis speed relative to audio duration.
*   **Memory Usage**: Tracks RAM/VRAM consumption during inference.
*   **Backends**: Compares performance across CPU and GPU execution providers.

For details, see [Model Benchmarking](#4.4).

## Environment Setup

Training requires specific dependencies, including `espeak-ng` for phonemization and a compiled `monotonic_align` extension for the VITS alignment algorithm.

```bash
# Example setup for training environment
pip3 install -r src/python/requirements.txt
bash build_monotonic_align.sh
sudo apt-get install espeak-ng
```

Sources: [TRAINING.md:27-46](), [src/python/requirements.txt:1-7]()

For high-performance training, an NVIDIA GPU with the PyTorch container is recommended.

Sources: [src/python/Dockerfile:1-7](), [src/python/run-docker:1-15]()

---

# Page: Data Preparation

# Data Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/test_sentences/hu.txt](etc/test_sentences/hu.txt)
- [etc/test_sentences/test_hu.jsonl](etc/test_sentences/test_hu.jsonl)
- [src/python/piper_train/VERSION](src/python/piper_train/VERSION)
- [src/python/piper_train/check_phonemes.py](src/python/piper_train/check_phonemes.py)
- [src/python/piper_train/clean_cached_audio.py](src/python/piper_train/clean_cached_audio.py)
- [src/python/piper_train/filter_utterances.py](src/python/piper_train/filter_utterances.py)
- [src/python/piper_train/norm_audio/__init__.py](src/python/piper_train/norm_audio/__init__.py)
- [src/python/piper_train/preprocess.py](src/python/piper_train/preprocess.py)
- [src/python/piper_train/select_speaker.py](src/python/piper_train/select_speaker.py)

</details>



This document describes the data preparation process for training new voice models in the Piper text-to-speech system. The process involves collecting and processing audio datasets, converting text to phonemes, and preparing all necessary files for the training pipeline. For information about the actual training process, see [Training Models]().

## Overview

The data preparation stage is a critical first step in the voice model training process. It ensures that audio data and corresponding text are processed into a consistent format that can be effectively used by the training algorithms.

```mermaid
flowchart TD
    subgraph "Input Data"
        AudioFiles["Audio Files (.wav)"]
        TextData["Text Transcriptions"]
        MetadataFiles["Metadata Files"]
    end

    subgraph "Processing Pipeline"
        FormatCheck["Dataset Format Check"]
        AudioNorm["Audio Normalization"]
        Phonemization["Text to Phoneme Conversion"]
        SpeakerID["Speaker Identification"]
        FilterUtterances["Utterance Filtering"]
    end

    subgraph "Output Data"
        ConfigFile["config.json"]
        DatasetFile["dataset.jsonl"]
        NormalizedAudio["Normalized Audio Files"]
    end

    AudioFiles --> FormatCheck
    TextData --> FormatCheck
    MetadataFiles --> FormatCheck
    
    FormatCheck --> FilterUtterances
    FilterUtterances --> AudioNorm
    FilterUtterances --> Phonemization
    FilterUtterances --> SpeakerID
    
    AudioNorm --> NormalizedAudio
    Phonemization --> DatasetFile
    SpeakerID --> DatasetFile
    NormalizedAudio --> DatasetFile
    
    DatasetFile --> ConfigFile
```

Sources: [src/python/piper_train/preprocess.py:43-106](), [src/python/piper_train/filter_utterances.py:52-163]()

## Supported Dataset Formats

Piper supports two primary dataset formats for training:

1. **LJSpeech format**: A widely-used format where metadata is stored in a CSV file with pipe-separated values.
2. **Mycroft format**: A format used by the Mycroft project with metadata stored in text files.

### LJSpeech Format

The LJSpeech format uses a `metadata.csv` file with pipe-separated fields in the following format:

```
filename|[speaker]|text
```

The `speaker` field is optional for single-speaker datasets. Audio files are typically stored in a `wav` or `wavs` directory.

Example structure:
```
dataset/
├── metadata.csv
├── wav/
│   ├── file1.wav
│   ├── file2.wav
│   └── ...
```

Sources: [src/python/piper_train/preprocess.py:137-137](), [src/python/piper_train/filter_utterances.py:68-92]()

### Mycroft Format

The Mycroft format uses multiple metadata files for different speakers, with each file named like `*-metadata.txt`. Each speaker's data is stored in a separate directory.

Example structure:
```
dataset/
├── speaker1/
│   ├── file1.wav
│   ├── file2.wav
│   └── speaker1-metadata.txt
├── speaker2/
│   ├── file1.wav
│   ├── file2.wav
│   └── speaker2-metadata.txt
└── ...
```

Sources: [src/python/piper_train/preprocess.py:134-135]()

## Preprocessing Steps

The data preparation process consists of several key steps:

```mermaid
sequenceDiagram
    participant Input as "Input Dataset"
    participant Parser as "Dataset Parser"
    participant Filter as "Utterance Filter"
    participant Audio as "Audio Processor"
    participant Phoneme as "Phonemizer"
    participant Output as "Output Files"
    
    Input->>Parser: Raw audio files & text
    Parser->>Filter: Parse dataset format
    Filter->>Filter: Remove problematic utterances
    
    par Processing
        Filter->>Audio: Process valid utterances
        Audio->>Audio: Normalize audio
        Audio->>Audio: Trim silence
        
        Filter->>Phoneme: Send text
        Phoneme->>Phoneme: Convert to phonemes
        Phoneme->>Phoneme: Map to phoneme IDs
    end
    
    Audio->>Output: Normalized audio files
    Phoneme->>Output: Phoneme sequences
    Output->>Output: Generate dataset.jsonl
    Output->>Output: Generate config.json
```

Sources: [src/python/piper_train/preprocess.py:143-197](), [src/python/piper_train/preprocess.py:209-222]()

### 1. Loading and Parsing Dataset

The first step is to load and parse the dataset according to its format. This involves:
- Detecting the dataset format (LJSpeech or Mycroft) [src/python/piper_train/preprocess.py:134-137]()
- Reading metadata files to extract utterance information [src/python/piper_train/preprocess.py:143-146]()
- Mapping audio files to their corresponding text [src/python/piper_train/filter_utterances.py:79-94]()
- Identifying speakers in multi-speaker datasets [src/python/piper_train/preprocess.py:150-162]()

### 2. Filtering Utterances

The filtering process removes problematic utterances based on audio quality and speaking rate. The `filter_utterances.py` script identifies:
- Missing or empty audio files [src/python/piper_train/filter_utterances.py:28-30]()
- Speaking rate outliers (too fast or too slow) using Interquartile Range (IQR) scaling [src/python/piper_train/filter_utterances.py:113-118]()

Sources: [src/python/piper_train/filter_utterances.py:127-136](), [src/python/piper_train/filter_utterances.py:165-190]()

### 3. Audio Normalization and Silence Detection

Piper uses a VAD (Voice Activity Detection) model to handle silence trimming. The `cache_norm_audio` function in `norm_audio/__init__.py` performs the following:
- Trims silence using `SileroVoiceActivityDetector` [src/python/piper_train/norm_audio/__init__.py:16-18]()
- Normalizes audio to the target sample rate using `librosa` [src/python/piper_train/norm_audio/__init__.py:65-70]()
- Computes and saves spectrograms for the VITS training pipeline [src/python/piper_train/norm_audio/__init__.py:82-90]()

### 4. Phonemization

The phonemization process converts text to phoneme sequences using two possible targets:

```mermaid
flowchart LR
    subgraph "phonemize_batch_espeak"
        Text["Raw Text"]
        Casing["Apply Text Casing"]
        Tashkeel["tashkeel_run()"]
        EspeakPhon["phonemize_espeak()"]
        PhonemeIDs["phoneme_ids_espeak()"]
    end
    
    subgraph "phonemize_batch_text"
        TextCode["Raw Text"]
        CasingCode["Apply Text Casing"]
        TashkeelCode["tashkeel_run()"]
        TextPhon["phonemize_codepoints()"]
        PhonemeIDsCode["phoneme_ids_codepoints()"]
    end
    
    Text --> Tashkeel
    Tashkeel --> Casing
    Casing --> EspeakPhon
    EspeakPhon --> PhonemeIDs
    
    TextCode --> TashkeelCode
    TashkeelCode --> CasingCode
    CasingCode --> TextPhon
    TextPhon --> PhonemeIDsCode
```

Sources: [src/python/piper_train/preprocess.py:17-26](), [src/python/piper_train/preprocess.py:209-212]()

### 5. Generating Output Files

The final step creates the files needed for training:

1. **dataset.jsonl**: A JSON Lines file containing processed utterances, including `phonemes` and `phoneme_ids` [src/python/piper_train/preprocess.py:245-257]().
2. **config.json**: A configuration file containing the `phoneme_id_map`, `num_symbols`, and `speaker_id_map` [src/python/piper_train/preprocess.py:168-196]().

## Data Structure

### Configuration File Structure

The `config.json` file is generated by `preprocess.py` and contains metadata required for both training and inference.

| Field | Description | Source |
|-------|-------------|--------|
| `dataset` | Name of the dataset | [preprocess.py:171]() |
| `audio` | Sample rate and quality information | [preprocess.py:172-175]() |
| `espeak` | eSpeak-ng voice name | [preprocess.py:176-178]() |
| `phoneme_id_map` | Mapping from phonemes to numerical IDs | [preprocess.py:185-187]() |
| `num_symbols` | Total count of unique phoneme symbols | [preprocess.py:188]() |
| `speaker_id_map` | Mapping of speaker names to IDs | [preprocess.py:190]() |

## Command-Line Usage

### preprocess.py

The main entry point for data preparation is `preprocess.py`.

| Argument | Description |
|----------|-------------|
| `--input-dir` | Directory with raw audio and metadata |
| `--output-dir` | Directory for training files |
| `--language` | eSpeak-ng voice (e.g., `en-us`) |
| `--sample-rate` | Target sample rate (e.g., `22050`) |
| `--dataset-format` | `ljspeech` or `mycroft` |
| `--phoneme-type` | `espeak` or `text` |

Sources: [src/python/piper_train/preprocess.py:44-106]()

## Additional Utilities

### Speaker Selection

The `select_speaker.py` script allows filtering a multi-speaker metadata file to extract a single speaker by name or by their rank in the dataset (most utterances first) [src/python/piper_train/select_speaker.py:19-39]().

### Phoneme Validation

The `check_phonemes.py` script reads `dataset.jsonl` from stdin and identifies phonemes that are not present in the `DEFAULT_PHONEME_ID_MAP`, reporting them with their Unicode hex codes and categories [src/python/piper_train/check_phonemes.py:14-51]().

### Cache Maintenance

The `clean_cached_audio.py` script verifies that cached `.pt` files (audio and spectrograms) are not corrupted by attempting to load them with `torch.load()`. It can optionally delete invalid files [src/python/piper_train/clean_cached_audio.py:30-40]().

---

# Page: Training Models

# Training Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [notebooks/piper_multilenguaje_cuaderno_de_entrenamiento.ipynb](notebooks/piper_multilenguaje_cuaderno_de_entrenamiento.ipynb)
- [notebooks/piper_multilingual_training_notebook.ipynb](notebooks/piper_multilingual_training_notebook.ipynb)
- [notebooks/pretrained_models.json](notebooks/pretrained_models.json)
- [src/python/piper_train/__main__.py](src/python/piper_train/__main__.py)
- [src/python/piper_train/vits/mel_processing.py](src/python/piper_train/vits/mel_processing.py)

</details>



This document explains how to train new voice models for the Piper text-to-speech system using the `piper_train` module. Piper uses the VITS (Variational Inference with adversarial learning for end-to-end Text-to-Speech) architecture, implemented via PyTorch Lightning.

## Overview of the Training Pipeline

The training pipeline converts preprocessed datasets into PyTorch Lightning checkpoints (`.ckpt`). The core logic resides in `piper_train.vits.lightning.VitsModel`, which handles the training loop, loss calculation, and validation.

### Data Flow and Code Entities

The following diagram maps the training process from the filesystem to the primary code entities responsible for model logic.

```mermaid
graph TD
    subgraph "Filesystem"
        DS_JSONL["dataset.jsonl"]
        CFG_JSON["config.json"]
        WAVS["*.wav files"]
    end

    subgraph "piper_train Module"
        Main["__main__.py:main()"]
        LightningModel["vits.lightning:VitsModel"]
        MelProc["vits.mel_processing"]
    end

    DS_JSONL --> Main
    CFG_JSON --> Main
    WAVS --> MelProc
    
    Main -->|instantiates| LightningModel
    MelProc -->|computes spectrograms| LightningModel
    LightningModel -->|saves| Checkpoint["model.ckpt"]
```
Sources: [src/python/piper_train/__main__.py:15-90](), [src/python/piper_train/vits/lightning.py:1-50](), [src/python/piper_train/vits/mel_processing.py:93-139]()

## Training Configuration and Quality Presets

Piper provides quality presets that adjust the neural network's complexity (channels, layers, and kernels). These are selected via the `--quality` argument in the training module.

| Preset | `hidden_channels` | `upsample_rates` | `resblock` | Description |
| :--- | :--- | :--- | :--- | :--- |
| **x-low** | 96 | (8, 8, 2, 2) | 1 | Optimized for mobile/embedded CPUs. |
| **medium** | 192 | (8, 8, 2, 2) | 1 | Balanced performance and quality (Default). |
| **high** | 192 | (8, 8, 2, 2) | 1 | Uses larger kernels and initial channels (512). |

### Implementation Detail
In `piper_train/__main__.py`, the quality flags modify the `dict_args` before they are passed to the `VitsModel` constructor:
- **x-low**: Reduces `hidden_channels` and `inter_channels` to 96 [src/python/piper_train/__main__.py:68-71]().
- **high**: Increases `upsample_initial_channel` to 512 and sets specific `resblock_kernel_sizes` (3, 7, 11) [src/python/piper_train/__main__.py:72-82]().

Sources: [src/python/piper_train/__main__.py:68-82]()

## Multi-Speaker Support

Piper supports training models with multiple voices in a single checkpoint. This is handled by a speaker embedding table.

### Resuming from Single-Speaker Checkpoints
A unique feature of the training module is the ability to "upgrade" a single-speaker checkpoint to a multi-speaker one. This is useful for transfer learning where a high-quality single-voice model serves as the base for a multi-voice dataset.

The function `load_state_dict` in `piper_train/__main__.py` manages this by:
1. Loading the single-speaker weights.
2. Popping keys that require speaker conditioning (e.g., `dec.cond`, `dp.cond`, `enc.cond_layer`) because their shapes will differ in a multi-speaker context [src/python/piper_train/__main__.py:107-114]().
3. Initializing the new multi-speaker parameters while retaining the core encoder/decoder weights [src/python/piper_train/__main__.py:127-140]().

Sources: [src/python/piper_train/__main__.py:92-124](), [src/python/piper_train/__main__.py:127-140]()

## Training Execution

Training is initiated by calling the `piper_train` module. It utilizes PyTorch Lightning's `Trainer` to handle GPU acceleration and checkpointing.

### Command Structure
```bash
python3 -m piper_train \
    --dataset-dir /path/to/processed_data/ \
    --checkpoint-epochs 1 \
    --quality medium \
    --batch-size 16 \
    --max_epochs 1000 \
    --accelerator gpu \
    --devices 1
```

### Key Functions
- `main()`: Parses arguments and initializes the `VitsModel` and `Trainer` [src/python/piper_train/__main__.py:15-40]().
- `VitsModel.add_model_specific_args()`: Injects VITS-specific hyperparameters into the argument parser [src/python/piper_train/__main__.py:38]().
- `trainer.fit(model)`: Starts the PyTorch Lightning training loop [src/python/piper_train/__main__.py:124]().

Sources: [src/python/piper_train/__main__.py:15-125]()

## Audio Processing in Training

During training, raw audio is converted to mel-spectrograms on-the-fly. The module `piper_train.vits.mel_processing` provides the necessary transformations.

### Spectrogram Calculation
The `mel_spectrogram_torch` function performs the following steps:
1. **Padding**: Reflective padding is applied to the waveform [src/python/piper_train/vits/mel_processing.py:113-118]().
2. **STFT**: Computes the Short-Time Fourier Transform using a Hann window [src/python/piper_train/vits/mel_processing.py:119-132]().
3. **Mel Projection**: Projects the magnitude spectrogram onto the mel scale using a basis generated via `librosa` [src/python/piper_train/vits/mel_processing.py:136-137]().
4. **Normalization**: Applies dynamic range compression [src/python/piper_train/vits/mel_processing.py:137]().

Sources: [src/python/piper_train/vits/mel_processing.py:93-139]()

## Fine-tuning and Checkpoints

Fine-tuning is the recommended way to create high-quality voices with limited data. You can start from a pretrained checkpoint provided by the Piper project.

### Pretrained Models Registry
Piper maintains a list of community-contributed checkpoints in `notebooks/pretrained_models.json`. These are categorized by language and quality tier:
- **Arabic (ar)**: `qasr-low`, `qasr-high` [notebooks/pretrained_models.json:2-5]().
- **English (en-us)**: `lessac-medium`, `amy_medium`, `ryan-medium` [notebooks/pretrained_models.json:25-35]().
- **Spanish (es)**: `davefx-medium`, `sharvard-medium` [notebooks/pretrained_models.json:36-39]().

To fine-tune, use the `--resume_from_checkpoint` flag (provided by PyTorch Lightning) pointing to one of these `.ckpt` files.

Sources: [notebooks/pretrained_models.json:1-100](), [notebooks/piper_multilingual_training_notebook.ipynb:118-128]()

## Training Environment Setup

For high-performance training, Piper requires specific dependencies and a compiled monotonic alignment module.

### Setup Steps
1. **Install Dependencies**: Requires `pytorch-lightning==1.7.0`, `torch==1.11.0`, and `piper-phonemize` [notebooks/piper_multilingual_training_notebook.ipynb:118-121]().
2. **Build Monotonic Align**: A Cython extension used for aligning text to audio during training [notebooks/piper_multilingual_training_notebook.ipynb:122]().
3. **System Tools**: `espeak-ng` must be installed for phonemization [notebooks/piper_multilingual_training_notebook.ipynb:123]().

Sources: [notebooks/piper_multilingual_training_notebook.ipynb:105-130]()

---

# Page: Exporting Models

# Exporting Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [notebooks/piper_inference_(ONNX).ipynb](notebooks/piper_inference_(ONNX).ipynb)
- [notebooks/piper_inference_(ckpt).ipynb](notebooks/piper_inference_(ckpt).ipynb)
- [notebooks/piper_model_exporter.ipynb](notebooks/piper_model_exporter.ipynb)
- [src/python/piper_train/export_onnx.py](src/python/piper_train/export_onnx.py)
- [src/python/piper_train/export_onnx_streaming.py](src/python/piper_train/export_onnx_streaming.py)
- [src/python/piper_train/infer_onnx_streaming.py](src/python/piper_train/infer_onnx_streaming.py)

</details>



This page details the process of exporting trained Piper voice models from PyTorch checkpoints to optimized ONNX format for inference. It covers standard export, streaming-optimized export, and packaging into voice archives.

## Overview

After training a Piper voice model using `piper_train` [src/python/piper_train/vits/lightning.py](), the resulting PyTorch Lightning checkpoints (`.ckpt`) must be converted to ONNX format. This conversion allows the Piper inference engine to run the models efficiently across different hardware platforms using ONNX Runtime.

```mermaid
flowchart LR
    subgraph "Model Export Process"
        Checkpoint["PyTorch Checkpoint (.ckpt)"] --> ExportScript["export_onnx.py"]
        Checkpoint --> StreamExport["export_onnx_streaming.py"]
        
        ExportScript --> ONNXModel["Standard ONNX (.onnx)"]
        StreamExport --> EncoderONNX["Encoder (.onnx)"]
        StreamExport --> DecoderONNX["Decoder (.onnx)"]
    end
    
    subgraph "Deployment"
        ONNXModel --> VoiceArchive["Voice Package (.tar.gz)"]
        EncoderONNX --> VoiceArchive
        DecoderONNX --> VoiceArchive
        ConfigJSON[".onnx.json"] --> VoiceArchive
    end
```

Sources: [src/python/piper_train/export_onnx.py](), [src/python/piper_train/export_onnx_streaming.py]()

## Standard Export Process

The standard export process uses `piper_train.export_onnx` to create a single ONNX file containing the full VITS inference graph.

### Technical Implementation

The script loads a `VitsModel` from a checkpoint [src/python/piper_train/export_onnx.py:42](), removes weight normalization from the decoder [src/python/piper_train/export_onnx.py:52](), and wraps the model's `infer` method in a custom forward function [src/python/piper_train/export_onnx.py:56-69]().

```mermaid
sequenceDiagram
    participant CLI as "export_onnx.py"
    participant PL as "VitsModel (PyTorch Lightning)"
    participant VITS as "VitsModel.model_g"
    participant ONNX as "torch.onnx"

    CLI->>PL: load_from_checkpoint(args.checkpoint)
    PL-->>CLI: model
    CLI->>VITS: eval()
    CLI->>VITS: dec.remove_weight_norm()
    Note over CLI, VITS: Overwrite forward with infer_forward
    CLI->>ONNX: export(model_g, dummy_input, ...)
    ONNX-->>CLI: model.onnx
```

**Key Data Flow Entities:**
- `VitsModel`: The Lightning module wrapping the generator [src/python/piper_train/vits/lightning.py:15]().
- `model_g`: The actual VITS generator architecture [src/python/piper_train/export_onnx.py:43]().
- `infer_forward`: A wrapper that extracts `noise_scale`, `length_scale`, and `noise_scale_w` from a `scales` tensor [src/python/piper_train/export_onnx.py:56-69]().

Sources: [src/python/piper_train/export_onnx.py:16-103]()

## Streaming Export

For low-latency applications, Piper supports a streaming export mode that splits the model into separate Encoder and Decoder ONNX files. This allows the system to begin synthesizing audio chunks before the entire sequence is processed.

### Encoder and Decoder Split

The `export_onnx_streaming.py` script defines two specialized wrapper classes:

1.  **`VitsEncoder`**: Handles text encoding (`enc_p`), speaker embedding (`emb_g`), and duration prediction (`dp`). It outputs the latent representation `z` and the `y_mask` [src/python/piper_train/export_onnx_streaming.py:19-58]().
2.  **`VitsDecoder`**: Handles the flow transformation (`flow`) and the final wave synthesis (`dec`) [src/python/piper_train/export_onnx_streaming.py:61-69]().

### Streaming Inference Logic

The `SpeechStreamer` class in `piper_train.infer_onnx_streaming` manages the chunked execution of these models:

| Component | Function | Data Flow |
|-----------|----------|-----------|
| `encoder_infer` | Processes full text | Phoneme IDs -> `z`, `y_mask` [src/python/piper_train/infer_onnx_streaming.py:54-62]() |
| `chunk` | Splits latent space | `z` -> Chunks of `chunk_size` + `chunk_padding` [src/python/piper_train/infer_onnx_streaming.py:76-108]() |
| `decoder_infer` | Synthesizes audio | Latent Chunk -> PCM Audio [src/python/piper_train/infer_onnx_streaming.py:64-74]() |

Sources: [src/python/piper_train/export_onnx_streaming.py:19-69](), [src/python/piper_train/infer_onnx_streaming.py:20-125]()

## Voice Package Generation

Once exported, models are typically packaged into a compressed archive (`.tar.gz`) for distribution. This process is automated in the Piper Model Exporter notebook.

### Archive Structure
A standard voice package contains:
- `{language}-{voice}-{quality}.onnx`: The exported model.
- `{language}-{voice}-{quality}.onnx.json`: Configuration file including sample rate and phoneme maps [notebooks/piper_model_exporter.ipynb:118-122]().
- `MODEL_CARD`: (Optional) Metadata regarding dataset and training [notebooks/piper_model_exporter.ipynb:138-143]().

### Packaging Workflow
The exporter notebook performs the following:
1.  **Download**: Retrieves `.ckpt` and `config.json` [notebooks/piper_model_exporter.ipynb:110-122]().
2.  **Export**: Runs `piper_train.export_onnx` [notebooks/piper_model_exporter.ipynb:97]().
3.  **Compress**: Uses `tar -czvf` to create the final package [notebooks/piper_model_exporter.ipynb:99]().

Sources: [notebooks/piper_model_exporter.ipynb:69-151]()

## Technical Reference

### ONNX Input/Output Specification

| Name | Type | Shape | Source |
|------|------|-------|--------|
| `input` | Int64 | `[batch, phonemes]` | [src/python/piper_train/export_onnx.py:97]() |
| `input_lengths` | Int64 | `[batch]` | [src/python/piper_train/export_onnx.py:98]() |
| `scales` | Float32 | `[3]` (noise, length, noise_w) | [src/python/piper_train/export_onnx.py:84]() |
| `sid` | Int64 | `[batch]` (Optional) | [src/python/piper_train/export_onnx.py:94]() |
| `output` | Float32 | `[batch, 1, time]` | [src/python/piper_train/export_onnx.py:99]() |

### Opset Version
Piper targets **ONNX Opset 15** [src/python/piper_train/export_onnx.py:13]() [src/python/piper_train/export_onnx_streaming.py:16](). This version provides the necessary operators for the VITS architecture, specifically for the flow-based transformations and the stochastic duration predictor.

Sources: [src/python/piper_train/export_onnx.py:88-101](), [src/python/piper_train/export_onnx_streaming.py:142-155]()

---

# Page: Model Benchmarking

# Model Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/benchmark/benchmark_generator.py](src/benchmark/benchmark_generator.py)
- [src/benchmark/benchmark_onnx.py](src/benchmark/benchmark_onnx.py)
- [src/benchmark/benchmark_torchscript.py](src/benchmark/benchmark_torchscript.py)
- [src/benchmark/requirements.txt](src/benchmark/requirements.txt)
- [src/python/piper_train/export_torchscript.py](src/python/piper_train/export_torchscript.py)
- [src/python/piper_train/infer.py](src/python/piper_train/infer.py)
- [src/python/piper_train/infer_generator.py](src/python/piper_train/infer_generator.py)
- [src/python/piper_train/infer_onnx.py](src/python/piper_train/infer_onnx.py)
- [src/python/piper_train/infer_torchscript.py](src/python/piper_train/infer_torchscript.py)

</details>



This page explains how to benchmark Piper voice models to evaluate their performance characteristics, particularly focusing on inference speed and efficiency. For information about model training and exporting models, see [Training Models](#4.2) and [Exporting Models](#4.3) respectively.

## Overview of Benchmarking in Piper

Benchmarking is a critical step in evaluating voice models to ensure they meet performance requirements for real-world applications. Piper provides specialized benchmarking tools for different model formats to measure metrics such as model loading time and the **Real-time factor (RTF)**—the ratio of inference time to audio duration.

### Benchmarking Architecture

The following diagram bridges the benchmarking logic to the specific code entities responsible for performance evaluation:

```mermaid
flowchart TD
    subgraph "Input Space"
        STDIN["sys.stdin (JSONL)"]
        CFG["config.json"]
    end

    subgraph "Code Entity Space (Benchmark Suite)"
        B_ONNX["benchmark_onnx.py"]
        B_TS["benchmark_torchscript.py"]
        B_GEN["benchmark_generator.py"]
        
        SYNTH_ONNX["synthesize() function"]
        SYNTH_TS["synthesize() function"]
        SYNTH_GEN["synthesize() function"]
    end

    subgraph "Backend Space"
        ORT["onnxruntime.InferenceSession"]
        JIT["torch.jit.load"]
        PT["torch.load"]
    end

    STDIN --> B_ONNX
    STDIN --> B_TS
    STDIN --> B_GEN

    B_ONNX --> SYNTH_ONNX
    B_TS --> SYNTH_TS
    B_GEN --> SYNTH_GEN

    SYNTH_ONNX --> ORT
    SYNTH_TS --> JIT
    SYNTH_GEN --> PT

    subgraph "Output Metrics"
        RTF_M["rtf_mean"]
        RTF_S["rtf_stdev"]
        LOAD["load_sec"]
    end

    SYNTH_ONNX --> RTF_M
    SYNTH_TS --> RTF_M
    SYNTH_GEN --> RTF_M
```

Sources: [src/benchmark/benchmark_onnx.py:19-81](), [src/benchmark/benchmark_torchscript.py:18-64](), [src/benchmark/benchmark_generator.py:14-60]()

## Benchmark Tools

Piper provides three specialized tools for benchmarking different model formats. All tools share a similar interface, reading phoneme IDs from `stdin` and outputting performance statistics to `stdout`.

### ONNX Model Benchmarking
The `benchmark_onnx.py` script measures the performance of ONNX models using `onnxruntime` [src/benchmark/benchmark_onnx.py:9](). It is the primary tool for production-ready models.

**Implementation Details:**
- Uses `onnxruntime.SessionOptions` to disable graph optimizations for raw performance measurement [src/benchmark/benchmark_onnx.py:39-42]().
- Disables memory reuse to ensure clean benchmarks [src/benchmark/benchmark_onnx.py:45]().
- Passes `scales` (noise and length parameters) as a `np.float32` array to the model [src/benchmark/benchmark_onnx.py:87-90]().

### TorchScript Model Benchmarking
The `benchmark_torchscript.py` script evaluates TorchScript models (`.ts`). These models are created using `torch.jit.trace` in the export pipeline [src/python/piper_train/export_torchscript.py:69]().

**Implementation Details:**
- Loads models via `torch.jit.load` [src/benchmark/benchmark_torchscript.py:37]().
- Sets the model to evaluation mode using `model.eval()` [src/benchmark/benchmark_torchscript.py:40]().
- Passes parameters like `_NOISE_SCALE`, `_LENGTH_SCALE`, and `_NOISE_W` as individual `torch.FloatTensor` objects [src/benchmark/benchmark_torchscript.py:78-80]().

### Generator Model Benchmarking
The `benchmark_generator.py` script benchmarks the raw PyTorch generator models (`.pt`). This is typically used during the training phase to evaluate the `VitsModel` before any export optimizations.

Sources: [src/benchmark/benchmark_onnx.py:1-125](), [src/benchmark/benchmark_torchscript.py:1-103](), [src/benchmark/benchmark_generator.py:1-96]()

## Test Utterance Format

All benchmark scripts expect test utterances in JSONL format (one JSON object per line) from standard input. 

| Field | Type | Description |
|-------|------|-------------|
| `phoneme_ids` | `List[int]` | Required. Sequence of phoneme IDs generated by the phonemizer. |
| `speaker_id` | `int` | Optional. Used for multi-speaker models to select the voice identity. |

Sources: [src/benchmark/benchmark_onnx.py:62-63](), [src/benchmark/benchmark_torchscript.py:45-46](), [src/benchmark/benchmark_generator.py:41-42]()

## The Real-Time Factor (RTF) Metric

The Real-Time Factor is the standard metric for TTS efficiency. It is calculated within the `synthesize` function of each benchmark script.

```mermaid
flowchart LR
    subgraph "RTF Calculation Logic"
        T_START["time.monotonic_ns()"]
        INFER["Model Inference"]
        T_END["time.monotonic_ns()"]
        
        DUR["Audio Duration = len(audio) / sample_rate"]
        LATENCY["Inference Time = (T_END - T_START) / 1e9"]
        
        RTF["RTF = LATENCY / DUR"]
    end
```

**Implementation in Code:**
- **ONNX**: `rtf = infer_sec / audio_sec` [src/benchmark/benchmark_onnx.py:112]().
- **TorchScript**: `rtf = infer_sec / audio_sec` [src/benchmark/benchmark_torchscript.py:90]().
- **PyTorch**: `rtf = infer_sec / audio_sec` [src/benchmark/benchmark_generator.py:83]().

Sources: [src/benchmark/benchmark_onnx.py:110-112](), [src/benchmark/benchmark_torchscript.py:88-90](), [src/benchmark/benchmark_generator.py:81-83]()

## TorchScript Export and Inference

Piper supports exporting models to TorchScript for environments where ONNX might not be preferred. The `piper_train.export_torchscript` module handles this conversion.

### Export Process
1. Loads a `VitsModel` from a PyTorch Lightning checkpoint [src/python/piper_train/export_torchscript.py:39]().
2. Removes weight normalization from the decoder via `model_g.dec.remove_weight_norm()` [src/python/piper_train/export_torchscript.py:48]().
3. Uses `torch.jit.trace` with a dummy input of length 50 to create the graph [src/python/piper_train/export_torchscript.py:52-69]().

### TorchScript Inference
The `piper_train.infer_torchscript` module provides a utility to verify exported `.ts` models by generating WAV files from phoneme IDs provided via `stdin` [src/python/piper_train/infer_torchscript.py:36-48]().

Sources: [src/python/piper_train/export_torchscript.py:13-72](), [src/python/piper_train/infer_torchscript.py:18-81]()

## Benchmark Output Format

All benchmark scripts produce a JSON summary to `stdout` containing:
- `load_sec`: Time taken to load the model into memory [src/benchmark/benchmark_onnx.py:75]().
- `rtf_mean`: Average RTF across all processed utterances [src/benchmark/benchmark_onnx.py:76]().
- `rtf_stdev`: Standard deviation of RTF, indicating performance stability [src/benchmark/benchmark_onnx.py:77]().
- `rtfs` / `synthesize_rtf`: A list of RTF values for every individual utterance [src/benchmark/benchmark_onnx.py:78]().

Sources: [src/benchmark/benchmark_onnx.py:73-81](), [src/benchmark/benchmark_torchscript.py:56-64](), [src/benchmark/benchmark_generator.py:52-60]()

## Comparison of Inference Backends

Piper provides multiple inference scripts in `piper_train` to compare quality and speed across backends:

| Script | Backend | Model Format | Key Feature |
|--------|---------|--------------|-------------|
| `infer.py` | PyTorch | `.ckpt` | Direct inference from training checkpoints [src/python/piper_train/infer.py:37]() |
| `infer_onnx.py` | ONNX Runtime | `.onnx` | Supports denoiser strength via STFT/ISTFT [src/python/piper_train/infer_onnx.py:105-119]() |
| `infer_torchscript.py` | TorchScript | `.ts` | Optimized PyTorch graph inference [src/python/piper_train/infer_torchscript.py:31]() |
| `infer_generator.py` | PyTorch | `.pt` | Inference from raw generator weights [src/python/piper_train/infer_generator.py:29]() |

Sources: [src/python/piper_train/infer.py](), [src/python/piper_train/infer_onnx.py](), [src/python/piper_train/infer_torchscript.py](), [src/python/piper_train/infer_generator.py]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python_run/.gitignore](src/python_run/.gitignore)
- [src/python_run/MANIFEST.in](src/python_run/MANIFEST.in)
- [src/python_run/piper/__init__.py](src/python_run/piper/__init__.py)
- [src/python_run/piper/__main__.py](src/python_run/piper/__main__.py)
- [src/python_run/piper/config.py](src/python_run/piper/config.py)
- [src/python_run/piper/const.py](src/python_run/piper/const.py)
- [src/python_run/piper/download.py](src/python_run/piper/download.py)
- [src/python_run/piper/file_hash.py](src/python_run/piper/file_hash.py)
- [src/python_run/piper/util.py](src/python_run/piper/util.py)
- [src/python_run/piper/voices.json](src/python_run/piper/voices.json)
- [src/python_run/setup.py](src/python_run/setup.py)

</details>



This document provides a comprehensive guide to the Python interface for Piper, a fast and efficient local neural text-to-speech system. The Python interface allows developers to integrate Piper's TTS capabilities into Python applications with minimal effort. For information about the HTTP API, see [HTTP Server](#5.2).

## Overview

The Python interface to Piper provides a simple yet powerful way to perform text-to-speech synthesis using trained neural voice models. It offers both a programmatic API for integration with Python applications and a command-line interface for direct use.

```mermaid
flowchart LR
    subgraph "Python Interface Components"
        PyAPI["Python API"]
        CLI["Command Line Interface"]
        VoiceManagement["Voice Management"]
    end

    subgraph "Core Components"
        PiperVoice["PiperVoice Class"]
        ModelLoading["Model Loading"]
        TextProcessing["Text Processing"]
        Phonemization["Phonemization"]
        AudioGeneration["Audio Generation"]
    end

    PyAPI --> PiperVoice
    CLI --> PiperVoice
    VoiceManagement --> ModelLoading
    
    PiperVoice --> ModelLoading
    PiperVoice --> TextProcessing
    TextProcessing --> Phonemization
    Phonemization --> AudioGeneration
```

Sources: [src/python_run/piper/voice.py:1-186](), [src/python_run/piper/__main__.py:1-160]()

## Installation

Piper's Python interface can be installed via pip. The package metadata defines standard dependencies and optional extras for GPU support and the web server.

```bash
pip install piper-tts
```

For GPU acceleration (using `onnxruntime-gpu`), you can install with:

```bash
pip install piper-tts[gpu]
```

For HTTP server functionality (using `flask`):

```bash
pip install piper-tts[http]
```

The package supports Python 3.7 through 3.10 and is available on PyPI under the name `piper-tts`.

Sources: [src/python_run/setup.py:20-48]()

## Core Components

### PiperVoice Class

The central component of the Python interface is the `PiperVoice` class, which encapsulates the TTS functionality and provides methods for converting text to speech.

```mermaid
classDiagram
    class PiperVoice {
        +session: onnxruntime.InferenceSession
        +config: PiperConfig
        +load(model_path, config_path, use_cuda) PiperVoice
        +phonemize(text) List[List[str]]
        +phonemes_to_ids(phonemes) List[int]
        +synthesize(text, wav_file, speaker_id, length_scale, noise_scale, noise_w, sentence_silence)
        +synthesize_stream_raw(text, speaker_id, length_scale, noise_scale, noise_w, sentence_silence) Iterable[bytes]
        +synthesize_ids_to_raw(phoneme_ids, speaker_id, length_scale, noise_scale, noise_w) bytes
    }
```

The TTS pipeline in the `PiperVoice` class consists of several steps:

1.  **Text Processing**: Input text is processed and prepared for phonemization.
2.  **Phonemization**: Text is converted to phonemes (language-specific sound units) via `phonemize`.
3.  **Phoneme ID Conversion**: Phonemes are converted to numerical IDs via `phonemes_to_ids` based on the `phoneme_id_map` in `PiperConfig`.
4.  **Inference**: The ONNX model generates raw audio from phoneme IDs using `onnxruntime`.
5.  **Audio Processing**: The raw audio is post-processed (normalized and converted to int16) and returned.

Sources: [src/python_run/piper/voice.py:19-186](), [src/python_run/piper/config.py:13-53](), [src/python_run/piper/util.py:5-13]()

## Using the Python API

### Loading a Voice Model

To use Piper's TTS functionality, you first need to load a voice model. The `load` method handles initializing the ONNX session and parsing the associated JSON configuration.

```python
from piper import PiperVoice

# Load a voice model
voice = PiperVoice.load(
    model_path="path/to/model.onnx",
    config_path="path/to/model.onnx.json",  # Optional, defaults to model_path + .json
    use_cuda=False  # Set to True for GPU acceleration
)
```

### Synthesizing Speech

Once you have loaded a voice model, you can synthesize speech directly to a WAV file:

```python
import wave

# Open a WAV file for writing
with wave.open("output.wav", "wb") as wav_file:
    # Synthesize speech
    voice.synthesize(
        text="Hello, world!",
        wav_file=wav_file,
        speaker_id=None,  # Optional: Speaker ID for multi-speaker models
        length_scale=None,  # Optional: Controls speech speed (lower = faster)
        noise_scale=None,  # Optional: Controls variability in voice
        noise_w=None,  # Optional: Controls phoneme duration variability
        sentence_silence=0.0  # Optional: Seconds of silence between sentences
    )
```

### Working with Raw Audio Data

If you need direct access to the raw audio data (PCM), you can use the stream API:

```python
# Get raw audio data as byte stream
for audio_bytes in voice.synthesize_stream_raw(
    text="Hello, world!",
    speaker_id=None,
    length_scale=None,
    noise_scale=None,
    noise_w=None,
    sentence_silence=0.0
):
    # Process audio_bytes as needed
    pass
```

Sources: [src/python_run/piper/voice.py:19-186]()

## Data Flow

The following diagram illustrates the data flow when using the Python API for text-to-speech synthesis:

```mermaid
flowchart TD
    Text["Input Text"] --> Phonemize["phonemize()"]
    Phonemize --> PhonemeList["Phoneme List"]
    PhonemeList --> PhonemeIds["phonemes_to_ids()"]
    PhonemeIds --> ModelInput["Phoneme IDs Array"]
    
    subgraph "ONNX Model Inference"
        ModelInput --> ONNXSession["session.run()"]
        SpeakerId["Optional Speaker ID"] --> ONNXSession
        Scales["Synthesis Parameters"] --> ONNXSession
        ONNXSession --> RawAudio["Raw Audio Array"]
    end
    
    RawAudio --> AudioBytes["Audio Bytes"]
    AudioBytes --> WAVFile["WAV File"]
```

Sources: [src/python_run/piper/voice.py:89-186]()

## Voice Management

The Python interface includes functionality for managing voice models, including downloading voices and finding installed voices.

### Voice Structure

Voices in Piper are organized by language, region, name, and quality in a central `voices.json` registry.

```mermaid
flowchart LR
    subgraph "Voice Selection"
        VoiceKey["Voice Key"]
        VoicePath["Voice Path"]
    end

    subgraph "Voice Information"
        VoiceInfo["Voice Info"]
        SpeakerMap["Speaker ID Map"]
        VoiceQuality["Voice Quality"]
        Language["Language Info"]
    end

    subgraph "Voice Files"
        ModelFile["ONNX Model File"]
        ConfigFile["Config JSON File"]
    end

    VoiceKey --> get_voices["get_voices()"]
    get_voices --> VoiceInfo
    VoiceInfo --> ensure_voice_exists["ensure_voice_exists()"]
    ensure_voice_exists --> ModelFile
    VoicePath --> find_voice["find_voice()"]
    find_voice --> ModelFile
    find_voice --> ConfigFile
```

### Downloading Voices

Piper can automatically download voice models from Hugging Face using the `download` module. It verifies file integrity using MD5 hashes.

```python
from piper.download import get_voices, ensure_voice_exists, find_voice

# Get available voices (optionally update from remote)
voices_info = get_voices("path/to/download/dir", update_voices=True)

# Ensure a voice exists (downloads if needed)
ensure_voice_exists(
    "en_US-amy-medium",  # Voice key
    ["path/to/data/dir"],  # Directories to check for existing voices
    "path/to/download/dir",  # Directory to download to
    voices_info  # Voice information dictionary
)

# Find the model and config files on disk
model_path, config_path = find_voice(
    "en_US-amy-medium",
    ["path/to/data/dir"]
)
```

Sources: [src/python_run/piper/download.py:1-140](), [src/python_run/piper/voices.json:1-125](), [src/python_run/piper/file_hash.py:9-18]()

## Command Line Interface

The Python package includes a command-line interface defined in `piper.__main__`:

```bash
# Basic usage
piper --model path/to/model.onnx < input.txt > output.wav

# With additional options
piper --model en_US-amy-medium \
      --output-file output.wav \
      --speaker 0 \
      --length-scale 1.0 \
      --noise-scale 0.667 \
      --noise-w 0.8 \
      --sentence-silence 0.2 \
      --cuda
```

The CLI supports the following key options:

| Option | Description |
|--------|-------------|
| `-m`, `--model` | Path to ONNX model file (required) |
| `-c`, `--config` | Path to model config file (optional) |
| `-f`, `--output-file` | Path to output WAV file (default: stdout) |
| `-d`, `--output-dir` | Path to output directory for multiple files |
| `--output-raw` | Stream raw audio to stdout |
| `-s`, `--speaker` | Speaker ID for multi-speaker models |
| `--length-scale` | Phoneme length scale (lower = faster speech) |
| `--noise-scale` | Generator noise (higher = more expressive) |
| `--noise-w` | Phoneme width noise (higher = more variation) |
| `--sentence-silence` | Seconds of silence after each sentence |
| `--cuda` | Use GPU acceleration |
| `--data-dir` | Directory to check for downloaded models |
| `--download-dir` | Directory to download voices into |
| `--update-voices` | Download latest `voices.json` during startup |

Sources: [src/python_run/piper/__main__.py:17-156]()

## Multi-Speaker and Advanced Features

### Multi-Speaker Models

For models where `num_speakers > 1`, you can specify a `speaker_id` during synthesis. These IDs are mapped in the voice configuration's `speaker_id_map`.

```python
# For a multi-speaker model
voice.synthesize(
    text="Hello, world!",
    wav_file=wav_file,
    speaker_id=2  # Select the third speaker (zero-indexed)
)
```

### Synthesis Parameters

The following parameters in `PiperConfig` can be overridden during the `synthesize` call:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `length_scale` | Phoneme duration | 1.0 |
| `noise_scale` | Generator noise | 0.667 |
| `noise_w` | Phoneme width noise | 0.8 |

Sources: [src/python_run/piper/voice.py:89-186](), [src/python_run/piper/config.py:40-53]()

## Package Structure

The Python package is organized as follows:

```
piper-tts/
├── piper/
│   ├── __init__.py      # Exports PiperVoice
│   ├── __main__.py      # CLI entry point (main)
│   ├── config.py        # PiperConfig dataclass
│   ├── const.py         # Phoneme constants (PAD, BOS, EOS)
│   ├── download.py      # get_voices, ensure_voice_exists
│   ├── file_hash.py     # MD5 integrity checking
│   ├── util.py          # audio_float_to_int16
│   ├── voice.py         # Core PiperVoice class
│   └── voices.json      # Embedded voice registry
└── setup.py             # Package metadata and entry points
```

Sources: [src/python_run/setup.py:1-48](), [src/python_run/piper/__init__.py:1-5](), [src/python_run/piper/const.py:1-6]()

## Summary

The Python interface to Piper provides a straightforward way to integrate high-quality text-to-speech synthesis into Python applications. With just a few lines of code, you can load a voice model and convert text to speech. The interface also provides flexibility for advanced users who need to customize the synthesis parameters or work with raw audio data.

For network-based TTS functionality, refer to the [HTTP Server](#5.2) documentation, which builds on top of this Python interface.

---

# Page: Using the Python API

# Using the Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python_run/.gitignore](src/python_run/.gitignore)
- [src/python_run/MANIFEST.in](src/python_run/MANIFEST.in)
- [src/python_run/mypy.ini](src/python_run/mypy.ini)
- [src/python_run/piper/__init__.py](src/python_run/piper/__init__.py)
- [src/python_run/piper/__main__.py](src/python_run/piper/__main__.py)
- [src/python_run/piper/config.py](src/python_run/piper/config.py)
- [src/python_run/piper/const.py](src/python_run/piper/const.py)
- [src/python_run/piper/download.py](src/python_run/piper/download.py)
- [src/python_run/piper/file_hash.py](src/python_run/piper/file_hash.py)
- [src/python_run/piper/util.py](src/python_run/piper/util.py)
- [src/python_run/piper/voice.py](src/python_run/piper/voice.py)
- [src/python_run/piper/voices.json](src/python_run/piper/voices.json)
- [src/python_run/pylintrc](src/python_run/pylintrc)
- [src/python_run/requirements_dev.txt](src/python_run/requirements_dev.txt)
- [src/python_run/setup.py](src/python_run/setup.py)

</details>



This page documents how to use Piper's Python API for integrating text-to-speech functionality into Python applications. The Python API provides a convenient wrapper around Piper's core synthesis engine, allowing developers to load models, process text into phonemes, and generate audio.

## Installation

The Piper Python API is packaged as `piper-tts`. It can be installed via `pip`:

```bash
pip install piper-tts
```

For GPU acceleration, the `onnxruntime-gpu` package is required as an extra:

```bash
pip install piper-tts[gpu]
```

Sources: [src/python_run/setup.py:21-48](), [src/python_run/setup.py:36-36]()

## API Overview

The primary interface is the `PiperVoice` class, which manages the `onnxruntime.InferenceSession` and the `PiperConfig`.

### PiperVoice Class Structure

```mermaid
classDiagram
    class "PiperVoice" {
        +session: onnxruntime.InferenceSession
        +config: PiperConfig
        +load(model_path, config_path, use_cuda) PiperVoice$
        +phonemize(text) List[List[str]]
        +phonemes_to_ids(phonemes) List[int]
        +synthesize(text, wav_file, speaker_id, length_scale, noise_scale, noise_w, sentence_silence)
        +synthesize_stream_raw(text, speaker_id, length_scale, noise_scale, noise_w, sentence_silence) Iterable[bytes]
        +synthesize_ids_to_raw(phoneme_ids, speaker_id, length_scale, noise_scale, noise_w) bytes
    }
    
    class "PiperConfig" {
        +num_symbols: int
        +num_speakers: int
        +sample_rate: int
        +espeak_voice: str
        +length_scale: float
        +noise_scale: float
        +noise_w: float
        +phoneme_id_map: Dict[str, List[int]]
        +phoneme_type: PhonemeType
    }

    PiperVoice --> PiperConfig : contains
```

Sources: [src/python_run/piper/voice.py:19-22](), [src/python_run/piper/config.py:12-32]()

## Core Methods

### PiperVoice.load()
Loads an ONNX model and its corresponding JSON configuration.

*   **model_path**: Path to the `.onnx` file.
*   **config_path**: Optional path to the `.json` config. If `None`, it defaults to `model_path + ".json"`.
*   **use_cuda**: If `True`, attempts to use `CUDAExecutionProvider`.

Sources: [src/python_run/piper/voice.py:24-55]()

### phonemize() and phonemes_to_ids()
Piper converts text to audio in two stages:
1.  **Phonemization**: Text is split into sentences and then into phonemes using `espeak-ng` or UTF-8 codepoints.
2.  **ID Mapping**: Phonemes are converted to integer IDs based on the model's `phoneme_id_map`.

For Arabic text (`espeak_voice == "ar"`), the API automatically runs `tashkeel_run` for diacritization before phonemization.

Sources: [src/python_run/piper/voice.py:57-70](), [src/python_run/piper/voice.py:72-87]()

## Output Modes

The API supports three primary ways to consume synthesized audio.

### 1. File-based Synthesis (`synthesize`)
Writes complete 16-bit mono PCM audio into a `wave.Wave_write` object. It automatically sets the correct sample rate from the voice config.

Sources: [src/python_run/piper/voice.py:89-112]()

### 2. Raw Streaming (`synthesize_stream_raw`)
An `Iterable[bytes]` that yields raw PCM audio chunks. Each chunk represents one synthesized sentence, followed by an optional duration of silence.

Sources: [src/python_run/piper/voice.py:114-138]()

### 3. Low-level ID Synthesis (`synthesize_ids_to_raw`)
The most direct interface to the ONNX model. It accepts a list of phoneme IDs and returns raw bytes. This method handles the `onnxruntime` session execution.

Sources: [src/python_run/piper/voice.py:140-185]()

## Implementation Data Flow

The following diagram bridges the high-level synthesis request to the internal class methods and ONNX session inputs.

```mermaid
flowchart TD
    Input["Input Text"] --> P["phonemize(text)"]
    P --> S["synthesize_stream_raw(...)"]
    
    subgraph "Per Sentence Loop"
        S --> PIDs["phonemes_to_ids(phonemes)"]
        PIDs --> Raw["synthesize_ids_to_raw(phoneme_ids)"]
        
        subgraph "Inference Session"
            Raw --> Prep["Prepare numpy arrays: input, input_lengths, scales, sid"]
            Prep --> Run["session.run(None, args)"]
            Run --> Float["audio_float_to_int16()"]
        end
    end
    
    Float --> Output["Raw Bytes / WAV Frame"]

    style Prep stroke-dasharray: 5 5
    style Run font-weight:bold
```

Sources: [src/python_run/piper/voice.py:104-112](), [src/python_run/piper/voice.py:130-138](), [src/python_run/piper/voice.py:158-185]()

## Synthesis Parameters

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `speaker_id` | `int` | ID for multi-speaker models. Defaults to 0 if not provided for multi-speaker models. |
| `length_scale` | `float` | Controls speech speed (higher is slower). |
| `noise_scale` | `float` | Volatility of the synthesizer (generator noise). |
| `noise_w` | `float` | Phoneme width noise (variation in phoneme lengths). |
| `sentence_silence` | `float` | Seconds of silence added after each sentence. |

Sources: [src/python_run/piper/voice.py:149-181](), [src/python_run/piper/voice.py:127-128]()

## Code Entity Association

This diagram maps the Python module structure to the synthesis components.

```mermaid
flowchart LR
    subgraph "piper-tts Package"
        V["voice.py: PiperVoice"]
        C["config.py: PiperConfig"]
        U["util.py: audio_float_to_int16"]
    end

    subgraph "External Dependencies"
        OR["onnxruntime: InferenceSession"]
        PP["piper_phonemize: phonemize_espeak"]
    end

    V -- "uses" --> C
    V -- "calls" --> PP
    V -- "executes" --> OR
    V -- "formats" --> U
```

Sources: [src/python_run/piper/voice.py:9-14](), [src/python_run/piper/voice.py:21-22](), [src/python_run/piper/voice.py:183-184]()

---

# Page: HTTP Server

# HTTP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python_run/README_http.md](src/python_run/README_http.md)
- [src/python_run/piper/__main__.py](src/python_run/piper/__main__.py)
- [src/python_run/piper/download.py](src/python_run/piper/download.py)
- [src/python_run/piper/http_server.py](src/python_run/piper/http_server.py)
- [src/python_run/piper/voices.json](src/python_run/piper/voices.json)
- [src/python_run/requirements_http.txt](src/python_run/requirements_http.txt)
- [src/python_run/setup.py](src/python_run/setup.py)

</details>



This page documents the HTTP server component of Piper, which allows you to expose Piper's text-to-speech capabilities over a network interface. For information about using the Python API directly in your applications, see [5.1 Using the Python API]().

## Overview

The Piper HTTP Server provides a simple web API that accepts text input and returns synthesized speech as WAV audio data. It is built using Flask and exposes the core Piper TTS functionality over HTTP, making it easy to integrate with web applications or any system that can make HTTP requests.

```mermaid
flowchart TB
    subgraph "Piper_HTTP_Server"
        Flask["Flask_Web_Server"]
        PiperVoice["PiperVoice_Engine"]
    end
    
    Client["HTTP_Client"] -->|"GET_or_POST\nwith_text"| Flask
    Flask -->|"Process_Request"| PiperVoice
    PiperVoice -->|"Synthesized_Audio"| Flask
    Flask -->|"WAV_Audio_Response"| Client
    
    VoiceModel["Voice_Model_(.onnx)"] --> PiperVoice
    ConfigFile["Config_File_(.onnx.json)"] --> PiperVoice
```

Sources: [src/python_run/piper/http_server.py:1-127]()

## Installation

To use the HTTP server, you need to install the Flask dependency. This is available as an optional extra in the `piper-tts` package or can be installed via requirements files.

1. Ensure you have Piper installed (`pip install piper-tts`)
2. Install Flask:

```bash
pip install flask>=3,<4
```

Alternatively, if you're working directly with the source code, install from the specific requirements file:

```bash
pip install -r src/python_run/requirements_http.txt
```

The `setup.py` file defines an `http` extra for this purpose: `pip install piper-tts[http]`.

Sources: [src/python_run/requirements_http.txt:1-1](), [src/python_run/README_http.md:3-7](), [src/python_run/setup.py:36-36]()

## Starting the Server

To start the HTTP server, run the following command:

```bash
python3 -m piper.http_server --model <path-to-model>
```

By default, the server will:
- Listen on all interfaces (`0.0.0.0`)
- Use port `5000`
- Use the specified voice model

### Command-line Arguments

The HTTP server accepts the following command-line arguments:

| Argument | Default | Description |
|----------|---------|-------------|
| `--host` | `0.0.0.0` | HTTP server host address |
| `--port` | `5000` | HTTP server port |
| `-m`, `--model` | (required) | Path to Onnx model file |
| `-c`, `--config` | (auto-detected) | Path to model config file |
| `-s`, `--speaker` | `None` (0) | ID of speaker (for multi-speaker models) |
| `--length-scale` | `None` | Phoneme length scaling factor |
| `--noise-scale` | `None` | Generator noise scale |
| `--noise-w` | `None` | Phoneme width noise |
| `--cuda` | (off) | Use GPU for inference |
| `--sentence-silence` | `0.0` | Seconds of silence after each sentence |
| `--data-dir` | (current dir) | Directory to check for downloaded models |
| `--download-dir` | (first data dir) | Directory to download voices into |
| `--update-voices` | (off) | Download latest `voices.json` during startup |
| `--debug` | (off) | Print DEBUG messages to console |

Sources: [src/python_run/piper/http_server.py:18-68]()

### Example Startup Commands

Basic usage:

```bash
python3 -m piper.http_server --model en_US-lessac-medium.onnx
```

Custom port and speaker:

```bash
python3 -m piper.http_server --model en_US-lessac-medium.onnx --port 8080 --speaker 1
```

With GPU acceleration:

```bash
python3 -m piper.http_server --model en_US-lessac-medium.onnx --cuda
```

Sources: [src/python_run/README_http.md:9-15]()

## API Usage

The HTTP server exposes a single endpoint at the root path (`/`) that accepts both `GET` and `POST` requests.

```mermaid
sequenceDiagram
    participant C as "HTTP_Client"
    participant S as "flask.Flask"
    participant P as "piper.PiperVoice"
    
    Note over C,S: GET Request
    C->>S: GET /?text=Hello
    S->>P: synthesize("Hello", wav_file, **synthesize_args)
    P-->>S: wav_io (BytesIO)
    S-->>C: 200 OK (WAV bytes)
    
    Note over C,S: POST Request
    C->>S: POST / (body: "Hello")
    S->>P: synthesize("Hello", wav_file, **synthesize_args)
    P-->>S: wav_io (BytesIO)
    S-->>C: 200 OK (WAV bytes)
```

Sources: [src/python_run/piper/http_server.py:105-121]()

### Making Requests

#### GET Request

For GET requests, the text to synthesize is passed as a `text` query parameter:

```bash
curl -G --data-urlencode 'text=This is a test.' -o test.wav 'localhost:5000'
```

#### POST Request

For POST requests, the text to synthesize is passed in the request body as plain text:

```bash
curl -X POST -H 'Content-Type: text/plain' --data 'This is a test.' -o test.wav 'localhost:5000'
```

In both cases, the response is a WAV audio file containing the synthesized speech.

Sources: [src/python_run/README_http.md:17-27](), [src/python_run/piper/http_server.py:107-110]()

## Implementation Details

The HTTP server is implemented in the `piper.http_server` module. It bridges the Flask web framework with the `PiperVoice` class.

### Code Entity Mapping

The following diagram maps the logical server operations to the specific code entities in the implementation.

```mermaid
classDiagram
    class "http_server.py" {
        +main()
        +app_synthesize()
    }
    class "flask.Flask" {
        +run(host, port)
        +route(path)
    }
    class "piper.PiperVoice" {
        +load(model_path, config_path)
        +synthesize(text, wav_file)
    }
    class "piper.download" {
        +get_voices()
        +ensure_voice_exists()
        +find_voice()
    }

    "http_server.py" --> "flask.Flask" : creates app
    "http_server.py" --> "piper.PiperVoice" : initializes voice
    "http_server.py" --> "piper.download" : resolves model path
    "flask.Flask" ..> "app_synthesize()" : invokes on request
```

Sources: [src/python_run/piper/http_server.py:17-123](), [src/python_run/piper/__init__.py:1-1]()

### Server Initialization Process

1. **Argument Parsing**: Uses `argparse` to collect server and synthesis configuration [src/python_run/piper/http_server.py:18-68]().
2. **Voice Resolution**: If the provided `--model` path does not exist, the server attempts to download it:
   - It fetches voice metadata using `get_voices` [src/python_run/piper/http_server.py:80]().
   - It handles voice aliases for backward compatibility [src/python_run/piper/http_server.py:83-88]().
   - It ensures the voice files exist locally via `ensure_voice_exists` [src/python_run/piper/http_server.py:89]().
3. **Voice Loading**: The `PiperVoice.load` method is called to initialize the ONNX session [src/python_run/piper/http_server.py:93]().
4. **Flask Setup**: A Flask app is instantiated and the root route is mapped to `app_synthesize` [src/python_run/piper/http_server.py:103-106]().

### Request Handling Process

When a request is received by `app_synthesize`:

1. **Text Extraction**: Text is pulled from `request.data` (POST) or `request.args` (GET) [src/python_run/piper/http_server.py:107-110]().
2. **Synthesis**: The server uses `io.BytesIO` and the standard `wave` module to create a WAV container in memory [src/python_run/piper/http_server.py:117-118]().
3. **Execution**: `voice.synthesize(text, wav_file, **synthesize_args)` is called to populate the buffer [src/python_run/piper/http_server.py:119]().
4. **Response**: The raw bytes from the buffer are returned to the client [src/python_run/piper/http_server.py:121]().

Sources: [src/python_run/piper/http_server.py:105-121]()

## Synthesis Parameters

The HTTP server captures synthesis parameters at startup and applies them to every request via the `synthesize_args` dictionary.

| Parameter | Code Variable | Source |
|-----------|---------------|--------|
| Speaker ID | `speaker_id` | `--speaker` |
| Length Scale | `length_scale` | `--length-scale` |
| Noise Scale | `noise_scale` | `--noise-scale` |
| Noise W | `noise_w` | `--noise-w` |
| Sentence Silence | `sentence_silence` | `--sentence-silence` |

Sources: [src/python_run/piper/http_server.py:94-100]()

## Error Handling

- **Missing Text**: If no text is provided in the request, a `ValueError` is raised [src/python_run/piper/http_server.py:114]().
- **Voice Not Found**: If a model name is provided that does not exist in the local directories or the remote registry, `ensure_voice_exists` raises a `VoiceNotFoundError` [src/python_run/piper/download.py:56-56]().
- **Logging**: The server supports a `--debug` flag which sets the logging level to `DEBUG`, providing detailed information about requests and synthesis progress [src/python_run/piper/http_server.py:66-70]().

Sources: [src/python_run/piper/http_server.py:112-114](), [src/python_run/piper/download.py:19-20]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)

</details>



This document explains how to build Piper from source code and deploy it across different platforms. It covers the build system, containerization options, and continuous integration/continuous deployment (CI/CD) pipeline.

## Build System Overview

Piper uses CMake as its primary build system. The build process downloads and compiles several dependencies, including text processing libraries and the neural network inference engine.

```mermaid
flowchart TD
    subgraph "Build System Components"
        CMakeConfig["CMakeLists.txt"]
        MakeFile["Makefile"]
        ExternalDeps["External Dependencies"]
    end

    subgraph "Dependencies"
        fmt["fmt library"]
        spdlog["spdlog"]
        PiperPhonemize["piper-phonemize"]
        espeakNG["espeak-ng"]
        onnxruntime["onnxruntime"]
    end

    subgraph "Build Artifacts"
        PiperBinary["piper executable"]
        LibraryFiles["Shared libraries"]
        EspeakData["espeak-ng-data"]
        TashkeelModel["libtashkeel_model.ort"]
    end

    CMakeConfig --> |"Configures build"| BuildProcess["Build Process"]
    MakeFile --> |"Simplifies commands"| BuildProcess
    BuildProcess --> |"Produces"| PiperBinary
    BuildProcess --> |"Produces"| LibraryFiles
    
    ExternalDeps --> fmt
    ExternalDeps --> spdlog
    ExternalDeps --> PiperPhonemize
    
    PiperPhonemize --> espeakNG
    PiperPhonemize --> onnxruntime
    
    fmt --> BuildProcess
    spdlog --> BuildProcess
    PiperPhonemize --> BuildProcess
    espeakNG --> BuildProcess
    onnxruntime --> BuildProcess
    
    BuildProcess --> EspeakData
    BuildProcess --> TashkeelModel
```

Sources: [CMakeLists.txt:1-173](), [Makefile:1-14]()

## Building from Source

Piper is written in C++17 and requires CMake 3.13 or newer for configuration. The build system is designed to handle the retrieval of major dependencies like `fmt`, `spdlog`, and `piper-phonemize` (which in turn pulls in `onnxruntime` and `espeak-ng`) through `ExternalProject_Add` commands.

For details on platform-specific requirements and build targets, see [Building from Source](#6.1).

### Basic Build Process

The project includes a `Makefile` that wraps the standard CMake workflow. Running `make` triggers the following sequence:

1.  Configuration: `cmake -Bbuild -DCMAKE_INSTALL_PREFIX=install` [Makefile:4]()
2.  Compilation: `cmake --build build --config Release` [Makefile:5]()
3.  Testing: `cd build && ctest --config Release` [Makefile:6]()
4.  Installation: `cmake --install build` [Makefile:7]()

### Platform-Specific Considerations

The build system includes specific configurations for different platforms:

| Platform | Compiler Flags | Linking | Notes |
|----------|---------------|---------|-------|
| Windows (MSVC) | `/utf-8` | Dynamic | Enforces UTF-8 for IPA constants [CMakeLists.txt:10-13]() |
| Linux | `-Wall -Wextra` | Static for libgcc/libstdc++ | Uses `$ORIGIN` rpath for library discovery [CMakeLists.txt:14-18](), [CMakeLists.txt:75-82]() |

Sources: [CMakeLists.txt:1-173](), [Makefile:3-8]()

## Containerization

Piper provides a `Dockerfile` that utilizes multi-stage builds to create portable Linux binaries for multiple architectures. This environment ensures that the `piper` binary is built against a consistent set of libraries (Debian Bullseye).

For details on Docker usage and training containers, see [Containerization](#6.2).

### Docker Build Architecture

```mermaid
flowchart TD
    subgraph "Docker Build Process"
        DockerFile["Dockerfile"]
        BuildStage["build (debian:bullseye)"]
        FinalStage["scratch"]
    end

    subgraph "Build Stage Steps"
        InstallDeps["apt-get install build-essential cmake..."]
        CopySource["COPY ./ ./"]
        RunBuild["cmake --build build"]
        RunInstall["cmake --install build"]
        TestRun["./build/piper --help"]
        CreateTarball["tar -czf piper_ARCH.tar.gz"]
    end

    DockerFile --> |"Defines"| BuildStage
    DockerFile --> |"Defines"| FinalStage
    
    BuildStage --> InstallDeps
    InstallDeps --> CopySource
    CopySource --> RunBuild
    RunBuild --> RunInstall
    RunInstall --> TestRun
    TestRun --> CreateTarball
    
    CreateTarball --> |"COPY --from=build"| FinalStage
```

The build process supports `TARGETARCH` and `TARGETVARIANT` arguments to produce binaries for `amd64`, `arm64`, and `armv7` [Dockerfile:2-3]().

Sources: [Dockerfile:1-53](), [Makefile:9-10]()

## CI/CD Pipeline

Piper uses GitHub Actions to automate the creation of release assets. The workflow `main.yml` is triggered on tag pushes and handles the orchestration of builds across Linux, Windows, and macOS runners.

For details on artifact naming and the release workflow, see [CI/CD Pipeline](#6.3).

### CI/CD Workflow Architecture

```mermaid
flowchart TD
    subgraph "GitHub Actions: main.yml"
        TagPush["Push Tag '*'"]
        CreateRel["create_release"]
        
        subgraph "Parallel Build Jobs"
            LinuxJob["build_linux"]
            WinJob["build_windows"]
            MacJob["build_macos"]
        end
        
        Upload["upload-release-asset"]
    end

    TagPush --> CreateRel
    CreateRel --> |"upload_url"| LinuxJob
    CreateRel --> |"upload_url"| WinJob
    CreateRel --> |"upload_url"| MacJob

    LinuxJob --> |"docker buildx"| Upload
    WinJob --> |"cmake build"| Upload
    MacJob --> |"cmake build"| Upload
```

The pipeline produces the following standardized artifacts:
- **Linux**: `piper_linux_x86_64.tar.gz`, `piper_linux_aarch64.tar.gz`, `piper_linux_armv7l.tar.gz` [.github/workflows/main.yml:37-63]()
- **Windows**: `piper_windows_amd64.zip` [.github/workflows/main.yml:87-95]()
- **macOS**: `piper_macos_x64.tar.gz`, `piper_macos_aarch64.tar.gz` [.github/workflows/main.yml:119-127]()

Sources: [.github/workflows/main.yml:1-128]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [src/python/build_monotonic_align.sh](src/python/build_monotonic_align.sh)
- [src/python/scripts/check.sh](src/python/scripts/check.sh)
- [src/python/scripts/setup.sh](src/python/scripts/setup.sh)
- [src/python/setup.py](src/python/setup.py)
- [src/python_run/.isort.cfg](src/python_run/.isort.cfg)
- [src/python_run/py.typed](src/python_run/py.typed)

</details>



This page details how to build Piper from source code using CMake. It covers the C++ core engine, its dependencies, platform-specific build logic, and the Makefile interface used for automation.

## Overview of the Build Process

The Piper build system is centered around CMake, designed to fetch and compile external dependencies automatically. It produces a standalone executable and associated libraries required for inference.

### Data Flow and Code Entity Association

The following diagram maps the build-time entities and dependencies to the resulting code artifacts.

**Build Artifact Association**
```mermaid
graph TD
    subgraph "ExternalProject_Add"
        FMT_EXT["fmt_external"]
        SPD_EXT["spdlog_external"]
        PHO_EXT["piper_phonemize_external"]
    end

    subgraph "Build Targets"
        PIPER_EXE["piper (executable)"]
        TEST_EXE["test_piper (executable)"]
    end

    subgraph "Source Files"
        MAIN_CPP["src/cpp/main.cpp"]
        PIPER_CPP["src/cpp/piper.cpp"]
        TEST_CPP["src/cpp/test.cpp"]
    end

    FMT_EXT --> PIPER_EXE
    SPD_EXT --> PIPER_EXE
    PHO_EXT --> PIPER_EXE

    MAIN_CPP --> PIPER_EXE
    PIPER_CPP --> PIPER_EXE
    PIPER_CPP --> TEST_EXE
    TEST_CPP --> TEST_EXE

    PHO_EXT -.-> |Provides| ORT["onnxruntime"]
    PHO_EXT -.-> |Provides| ES["espeak-ng"]
```
Sources: [CMakeLists.txt:20-21](), [CMakeLists.txt:33-42](), [CMakeLists.txt:49-57](), [CMakeLists.txt:63-71]()

## Prerequisites

Building Piper requires a C++17 compatible compiler and CMake version 3.13 or higher [CMakeLists.txt:1-8]().

### Dependencies
Piper manages its dependencies via CMake's `ExternalProject` module. If not provided via command-line variables, the build system will download and build the following:

| Dependency | Version | CMake Variable | Role |
| :--- | :--- | :--- | :--- |
| **fmt** | 10.0.0 | `FMT_DIR` | String formatting [CMakeLists.txt:28-30]() |
| **spdlog** | 1.12.0 | `SPDLOG_DIR` | Logging [CMakeLists.txt:46-48]() |
| **piper-phonemize** | master | `PIPER_PHONEMIZE_DIR` | Text processing & phonemization [CMakeLists.txt:61-63]() |

*Note: `piper-phonemize` provides `espeak-ng` and `onnxruntime` [CMakeLists.txt:24-24]().*

## Build Instructions

### Using the Makefile Interface
A `Makefile` is provided in the repository root to simplify the build and installation process [Makefile:1-14]().

```bash
# Build and install to the 'install' directory
make all
```

The `all` target executes the following sequence:
1. Configures CMake with an install prefix [Makefile:4-4]().
2. Builds the `Release` configuration [Makefile:5-5]().
3. Runs tests via `ctest` [Makefile:6-6]().
4. Installs the artifacts [Makefile:7-7]().

### Manual CMake Build
For custom configurations, use the standard CMake workflow:

```bash
cmake -Bbuild -DCMAKE_INSTALL_PREFIX=install
cmake --build build --config Release
cmake --install build
```
Sources: [Dockerfile:15-17](), [Makefile:3-8]()

## Platform-Specific Considerations

### Linux
The build system applies specific flags for Linux to ensure portability:
- Sets `rpath` to `$ORIGIN` to find shared libraries in the same directory [CMakeLists.txt:16-16]().
- Statically links `libgcc` and `libstdc++` [CMakeLists.txt:79-79]().
- Links against `pthread` [CMakeLists.txt:81-81]().

### Windows (MSVC)
To handle International Phonetic Alphabet (IPA) constants correctly, the build forces the compiler to use UTF-8 [CMakeLists.txt:10-13](). External project prefixes are also shortened (e.g., `f` for `fmt`) to avoid Windows MAX_PATH length restrictions [CMakeLists.txt:23-35]().

## Build Targets and Implementation

### Core Executable: `piper`
The main binary is composed of `src/cpp/main.cpp` and `src/cpp/piper.cpp` [CMakeLists.txt:20-20](). It links against the phonemization and inference libraries [CMakeLists.txt:84-91]().

### Test Target: `test_piper`
The test suite uses a dedicated executable `test_piper` [CMakeLists.txt:21-21](). It is integrated into `ctest` and validates the engine using a test voice model [CMakeLists.txt:110-113]().

**Build Logic Flow**
```mermaid
flowchart TD
    subgraph "Configuration Stage"
        VERSION["Read VERSION file"] --> DEF["Define _PIPER_VERSION"]
        OS_CHECK{"Check OS"}
        OS_CHECK --> |MSVC| MSVC_FLAGS["Set /utf-8"]
        OS_CHECK --> |Linux| LNX_FLAGS["Set -static-libstdc++"]
    end

    subgraph "Dependency Stage"
        FMT["Build fmt"]
        SPD["Build spdlog"]
        PHO["Build piper-phonemize"]
    end

    subgraph "Linking Stage"
        PIPER_TARGET["Target: piper"]
        PIPER_TARGET --> |Links| FMT
        PIPER_TARGET --> |Links| SPD
        PIPER_TARGET --> |Links| PHO
        PIPER_TARGET --> |Links| ORT["onnxruntime"]
    end

    DEF --> PIPER_TARGET
    MSVC_FLAGS --> PIPER_TARGET
    LNX_FLAGS --> PIPER_TARGET
```
Sources: [CMakeLists.txt:5-5](), [CMakeLists.txt:10-18](), [CMakeLists.txt:75-91](), [CMakeLists.txt:105-105]()

## Installation and Distribution

The installation process gathers all necessary runtime components into the `CMAKE_INSTALL_PREFIX` [CMakeLists.txt:141-143]().

### Installed Artifacts
The following files are packaged for distribution:
- **Binaries**: `piper`, `piper_phonemize`, and `espeak-ng` [CMakeLists.txt:147-154]().
- **Libraries**: Shared objects (`.so`) or DLLs (`.dll`) for dependencies [CMakeLists.txt:156-162]().
- **Data**: The `espeak-ng-data` directory [CMakeLists.txt:165-168]().
- **Models**: `libtashkeel_model.ort` for Arabic diacritization [CMakeLists.txt:170-172]().

### Automation via CI/CD
Piper uses GitHub Actions to automate these builds across platforms.
- **Linux**: Uses Docker with `buildx` for multi-arch (amd64, arm64, armv7) [Makefile:10-10](), [.github/workflows/main.yml:34-36]().
- **Windows/macOS**: Uses native runners to build and package `.zip` or `.tar.gz` archives [.github/workflows/main.yml:64-128]().

Sources: [Dockerfile:22-26](), [.github/workflows/main.yml:1-128](), [Makefile:9-10]()

---

# Page: Containerization

# Containerization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [lib/.gitignore](lib/.gitignore)
- [src/python/.dockerignore](src/python/.dockerignore)
- [src/python/Dockerfile](src/python/Dockerfile)
- [src/python/run-docker](src/python/run-docker)

</details>



This page documents the containerization approach used in Piper, explaining how Docker is used for building, testing, and distributing the Piper text-to-speech system across multiple platforms, as well as providing specialized environments for model training.

## Docker-based Build System Overview

Piper uses Docker containers to provide a consistent build environment and enable cross-platform compilation. The containerization approach serves several key purposes:

1. Providing a reproducible build environment.
2. Enabling cross-platform builds (x86_64, ARM64, ARMv7).
3. Simplifying the distribution process via minimalist `scratch` images.
4. Supporting the training environment with NVIDIA GPU acceleration.

The diagram below maps the build process to the code entities involved:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Input["Source Code"]
        Process["Build Process"]
        Output["Artifacts"]
    end

    subgraph "Code Entity Space"
        Dockerfile["Dockerfile"]
        CMakeLists["CMakeLists.txt"]
        Makefile["Makefile"]
        Workflow[".github/workflows/main.yml"]
        
        Input --> Dockerfile
        Dockerfile -->|calls| CMakeLists
        Makefile -->|triggers| Workflow
        Workflow -->|executes| Dockerfile
        Process --> Output
    end

    subgraph "Execution Flow"
        C1["cmake -Bbuild"]
        C2["cmake --build"]
        C3["cmake --install"]
        
        Dockerfile -- "Line 15" --> C1
        Dockerfile -- "Line 16" --> C2
        Dockerfile -- "Line 17" --> C3
    end
```

Sources: [Dockerfile:1-26](), [Makefile:1-14](), [.github/workflows/main.yml:1-63]()

## Multi-stage Inference Dockerfile

Piper uses a multi-stage Dockerfile to create lightweight distribution images. The first stage builds the application using a full Debian environment, while the final stage only contains the distribution tarball.

```mermaid
flowchart LR
    subgraph "Stage 1: build"
        InstallDeps["apt-get install"]
        CopySource["COPY ./ ./"]
        Build["cmake --build"]
        Install["cmake --install"]
        Test["piper --help"]
        Tar["tar -czf"]
    end
    
    subgraph "Stage 2: scratch"
        direction LR
        CopyTarball["COPY --from=build"]
    end
    
    InstallDeps --> CopySource --> Build --> Install --> Test --> Tar
    Tar --> CopyTarball
```

Sources: [Dockerfile:1-53]()

### Build Stage Implementation
The build stage uses `debian:bullseye` and targets specific architectures using Docker build arguments.

*   **Base Image**: `debian:bullseye` [Dockerfile:1]()
*   **Architecture Support**: Uses `TARGETARCH` and `TARGETVARIANT` to handle multi-arch builds [Dockerfile:2-3]().
*   **Verification**: A test run is performed within the container using `./build/piper --help` to ensure the binary is functional before packaging [Dockerfile:20]().
*   **Packaging**: The build artifacts are installed to `/build/install` and then compressed into a platform-specific tarball (e.g., `piper_${TARGETARCH}${TARGETVARIANT}.tar.gz`) [Dockerfile:23-26]().

### Final Stage
The final stage utilizes the `scratch` image to minimize size, containing only the resulting `.tar.gz` file [Dockerfile:49-53]().

## Training Environment (NVIDIA GPU)

For model training, Piper provides a specialized Docker environment based on NVIDIA's PyTorch containers. This environment is designed to handle the heavy computational requirements of VITS model training.

```mermaid
flowchart TD
    subgraph "Training Container Architecture"
        Base["nvcr.io/nvidia/pytorch:22.03-py3"]
        Deps["pytorch-lightning~=1.7.0"]
        Config["ENV NUMBA_CACHE_DIR"]
    end

    subgraph "Run Script: src/python/run-docker"
        GPU["--gpus all"]
        IPC["--ipc=host"]
        Mount1["-v $HOME:$HOME"]
        Mount2["-v /media/cache:/media/cache:ro"]
    end

    Base --> Deps --> Config
    Config -.-> GPU
```

Sources: [src/python/Dockerfile:1-7](), [src/python/run-docker:1-15]()

### Training Implementation Details
*   **Base Image**: Built on `nvcr.io/nvidia/pytorch:22.03-py3` to provide CUDA and cuDNN support [src/python/Dockerfile:1]().
*   **Dependencies**: Installs `pytorch-lightning` version `1.7.0` [src/python/Dockerfile:3-4]().
*   **Resource Constraints**: The `run-docker` script configures the container with `--gpus all` for hardware acceleration and `--ipc=host` to prevent shared memory issues during data loading [src/python/run-docker:4-9]().
*   **Volume Mapping**: Maps the user's home directory and a cache directory (`/media/cache`) to the container for data persistence and access [src/python/run-docker:10-11]().

## Cross-platform Building with Docker Buildx

Piper leverages Docker's `buildx` feature to create builds for multiple architectures from a single development machine. This is integrated into the project's automation via the `Makefile` and GitHub Actions.

| Target Platform | Architecture String | Asset Name Example |
| :--- | :--- | :--- |
| x86_64 | `linux/amd64` | `piper_linux_x86_64.tar.gz` |
| ARM64 | `linux/arm64` | `piper_linux_aarch64.tar.gz` |
| ARMv7 | `linux/arm/v7` | `piper_linux_armv7l.tar.gz` |

Sources: [Makefile:9-10](), [.github/workflows/main.yml:34-63]()

### Buildx Integration
The `Makefile` defines a `docker` target that executes the multi-platform build:
```make
docker:
	docker buildx build . --platform linux/amd64,linux/arm64,linux/arm/v7 --output 'type=local,dest=dist'
```
Sources: [Makefile:9-10]()

In the CI pipeline, this is preceded by `docker/setup-qemu-action` and `docker/setup-buildx-action` to enable emulation for non-native architectures [ .github/workflows/main.yml:32-33]().

## Build Context Optimization

The `.dockerignore` files ensure that only the necessary source code is sent to the Docker daemon, excluding build artifacts and Python virtual environments.

*   **Inference Engine**: Only includes `VERSION`, `src/cpp/`, and `CMakeLists.txt` [.dockerignore:1-5]().
*   **Python Training**: Excludes all files by default to prevent large datasets from bloating the build context [src/python/.dockerignore:1-2]().

Sources: [.dockerignore:1-5](), [src/python/.dockerignore:1-2]()

## Summary

Piper's containerization strategy differentiates between **inference** and **training**:
1.  **Inference**: Uses multi-stage builds and `scratch` images to produce portable, architecture-specific tarballs for Linux (AMD64, ARM64, ARMv7).
2.  **Training**: Provides a high-performance NVIDIA-based environment for PyTorch Lightning model development.

This dual approach ensures that Piper can be deployed on low-power edge devices while still maintaining a robust, GPU-accelerated development pipeline.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [VERSION](VERSION)
- [src/python/piper_train/export_onnx.py](src/python/piper_train/export_onnx.py)

</details>



This document details the Continuous Integration and Continuous Deployment (CI/CD) pipeline for the Piper text-to-speech system. It covers the automated build and release processes used to produce binaries for multiple platforms. For information about manually building Piper from source, see [Building from Source](#6.1), and for containerization details, see [Containerization](#6.2).

## Overview

Piper uses GitHub Actions to automate the build and release process. The pipeline automatically builds Piper binaries for multiple platforms (Linux, Windows, macOS) and multiple architectures (x86_64/amd64, ARM64, ARMv7) when a new tag is pushed to the repository or via manual trigger.

### CI/CD Workflow Architecture
The following diagram bridges the natural language concepts of "Release" and "Build" to the specific GitHub Actions jobs and Docker configurations.

```mermaid
flowchart TD
    subgraph "Triggers [.github/workflows/main.yml]"
        push["push: tags '*'"]
        manual["workflow_dispatch"]
    end

    subgraph "Release Job [create_release]"
        release_step["actions/create-release@v1"]
    end

    subgraph "Build Jobs [build_linux, build_windows, build_macos]"
        linux_build["docker buildx build ."]
        win_build["cmake --build build --config Release"]
        mac_build["cmake --build build --config Release"]
    end

    subgraph "Deployment [upload-release-asset]"
        asset_up["actions/upload-release-asset@v1"]
    end

    push --> release_step
    manual --> release_step
    release_step --> linux_build
    release_step --> win_build
    release_step --> mac_build
    linux_build --> asset_up
    win_build --> asset_up
    mac_build --> asset_up
```

Sources: [.github/workflows/main.yml:1-30](), [.github/workflows/main.yml:64-67](), [.github/workflows/main.yml:96-99]()

## GitHub Actions Workflow

The CI/CD pipeline is defined in `.github/workflows/main.yml` and consists of the following jobs:

### Release Creation
The `create_release` job initializes the release process. It uses `actions/create-release@v1` to generate a new release entry on GitHub, providing an `upload_url` used by subsequent build jobs to attach binary artifacts.

Sources: [.github/workflows/main.yml:10-25]()

### Platform-Specific Builds
The workflow includes separate jobs for building Piper for each supported platform. Artifact naming conventions are strictly enforced during the upload phase to ensure consistency across releases.

| Job Name | Runner | Architectures | Artifact Name |
| :--- | :--- | :--- | :--- |
| `build_linux` | `ubuntu-latest` | `amd64`, `arm64`, `arm/v7` | `piper_linux_{arch}.tar.gz` |
| `build_windows` | `windows-latest` | `x64` | `piper_windows_amd64.zip` |
| `build_macos` | `macos-latest` | `x64`, `aarch64` | `piper_macos_{arch}.tar.gz` |

Sources: [.github/workflows/main.yml:26-127]()

## Linux Build Process (Multi-Arch)

The Linux build utilizes `docker/setup-buildx-action` to perform multi-platform builds within a single job. It targets `linux/amd64`, `linux/arm64`, and `linux/arm/v7` simultaneously.

```mermaid
flowchart TD
    subgraph "GitHub Runner [build_linux]"
        setup["setup-buildx-action"]
        exec["docker buildx build"]
    end

    subgraph "Dockerfile Execution"
        base["FROM debian:bullseye"]
        compile["cmake --build build"]
        install["cmake --install"]
        test["./build/piper --help"]
        dist["tar -czf piper_ARCH.tar.gz"]
    end

    exec --> base
    base --> compile
    compile --> install
    install --> test
    test --> dist
```

The `Dockerfile` uses a multi-stage approach. The `build` stage installs `build-essential`, `cmake`, and `git` to compile the source. A test run is performed using `./build/piper --help` to verify the binary's basic functionality before packaging.

Sources: [.github/workflows/main.yml:32-36](), [Dockerfile:1-27](), [Makefile:9-10]()

## Windows and macOS Build Process

Unlike the Linux build, Windows and macOS jobs run directly on their respective OS runners. 

*   **Windows**: Uses `cmake` with a prefix of `_install/piper`. The resulting directory is compressed using `Compress-Archive` into a `.zip` file.
*   **macOS**: Uses a matrix strategy for `x64` and `aarch64`. It compiles via `cmake` and packages the `_install/piper` directory into a `.tar.gz` archive.

Sources: [.github/workflows/main.yml:64-95](), [.github/workflows/main.yml:96-127]()

## Docker Build Details

The `Dockerfile` is optimized for CI by using `.dockerignore` to exclude unnecessary files, only including `VERSION`, `src/cpp/`, and `CMakeLists.txt`.

The final stage of the `Dockerfile` uses `FROM scratch` to export the tarballs generated in the `build` stage, which are then mapped to the `dist` directory on the host via the `--output` flag in the `buildx` command.

Sources: [Dockerfile:49-53](), [.dockerignore:1-5](), [Makefile:10-10]()

## Manual Build and Release Management

### Makefile Interface
For local development and testing of the CI pipeline, the `Makefile` provides a shorthand for the multi-arch Docker build:
*   `make docker`: Executes the same `docker buildx` command used in the GitHub Action, outputting artifacts to the `dist/` folder.
*   `make clean`: Removes `build`, `install`, and `dist` directories.

Sources: [Makefile:1-14]()

### Versioning
The project version is centrally managed in the `VERSION` file. This version string is used during the release process and within the build metadata.

Sources: [VERSION:1-1]()

## Model Export Pipeline

While the C++ engine is built via the CI/CD pipeline, the voice models it consumes are prepared using the `piper_train.export_onnx` module. This script bridges the training environment (PyTorch) to the inference environment (ONNX Runtime).

```mermaid
flowchart LR
    ckpt["VitsModel (.ckpt)"]
    script["export_onnx.py"]
    onnx["Inference Model (.onnx)"]

    subgraph "Internal Logic [main]"
        load["VitsModel.load_from_checkpoint"]
        eval["model_g.eval()"]
        export["torch.onnx.export"]
    end

    ckpt --> load
    load --> eval
    eval --> export
    export --> onnx
```

The export script sets the ONNX opset version to 15 and configures dynamic axes for the `input` (phonemes) and `output` (audio time) tensors to allow for variable-length text synthesis.

Sources: [src/python/piper_train/export_onnx.py:13-13](), [src/python/piper_train/export_onnx.py:42-43](), [src/python/piper_train/export_onnx.py:88-101]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/requirements.txt](src/python/requirements.txt)
- [src/python_run/mypy.ini](src/python_run/mypy.ini)
- [src/python_run/pylintrc](src/python_run/pylintrc)
- [src/python_run/requirements.txt](src/python_run/requirements.txt)
- [src/python_run/requirements_dev.txt](src/python_run/requirements_dev.txt)

</details>



This page provides high-level guidance for developers contributing to the Piper text-to-speech system. It covers the project structure, development workflow, and the relationship between the C++ inference engine and the Python training pipeline.

For detailed instructions on setting up your local machine, see [Development Environment](#7.1). For specifics on linting, type checking, and test suites, see [Code Style and Testing](#7.2).

## Codebase Architecture

Piper is a hybrid codebase consisting of a high-performance C++ core for inference and a Python-based ecosystem for training, research, and high-level APIs.

### System Mapping: Logic to Code Entities

The following diagram bridges high-level system concepts to the specific code entities that implement them.

**Entity Mapping: Inference and Training**
```mermaid
graph TD
    subgraph "Inference Space (C++)"
        "piper_binary"["piper CLI [src/cpp/main.cpp]"]
        "PiperVoice"["PiperVoice Class [src/cpp/piper.hpp]"]
        "Synthesize"["Synthesize() [src/cpp/piper.cpp]"]
    end

    subgraph "Training & Tooling Space (Python)"
        "piper_train"["piper_train Module [src/python/piper_train/]"]
        "VitsModel"["VitsModel [src/python/piper_train/vits/model.py]"]
        "Export"["export_onnx.py [src/python/piper_train/export_onnx.py]"]
        "PythonRun"["piper-tts package [src/python_run/piper/]"]
    end

    "piper_binary" -- "calls" --> "PiperVoice"
    "PiperVoice" -- "executes" --> "Synthesize"
    "VitsModel" -- "exported via" --> "Export"
    "Export" -- "produces .onnx for" --> "PiperVoice"
    "PythonRun" -- "wraps" --> "piper_binary"
```
Sources: [src/python/piper_train/vits/model.py:1-20](), [src/python/piper_train/export_onnx.py:1-15](), [src/python_run/piper/__init__.py:1-10]()

## Development Environment Overview

Piper requires a multi-faceted environment to support its various components. Developers typically work within a Python virtual environment to manage dependencies for training and linting.

### Dependency Management
The project separates dependencies into runtime and development sets:
*   **Runtime Dependencies**: Necessary for model inference and training, including `onnxruntime`, `torch`, and `piper-phonemize` [src/python/requirements.txt:1-7]().
*   **Development Tools**: Used for maintaining code quality, such as `pylint`, `mypy`, and `black` [src/python_run/requirements_dev.txt:1-5]().

For a step-by-step setup guide, see [Development Environment](#7.1).

## Development Workflow

The workflow is designed to ensure that changes to the neural network architecture (Python/PyTorch) remain compatible with the optimized inference engine (C++/ONNX Runtime).

**Workflow: From Training to Inference**
```mermaid
graph LR
    subgraph "Research & Training"
        "DataPrep"["preprocess.py"]
        "Train"["piper_train"]
    end

    subgraph "Optimization"
        "CKPT"["PyTorch .ckpt"]
        "ONNX_Export"["export_onnx.py"]
    end

    subgraph "Distribution"
        "Model"["model.onnx"]
        "Config"["model.onnx.json"]
    end

    "DataPrep" --> "Train"
    "Train" --> "CKPT"
    "CKPT" --> "ONNX_Export"
    "ONNX_Export" --> "Model"
    "ONNX_Export" --> "Config"
```
Sources: [src/python/piper_train/export_onnx.py:1-50](), [src/python/piper_train/preprocess.py:1-20]()

## Standards and Quality Control

To maintain a consistent codebase across different languages and contributors, Piper enforces strict linting and testing protocols.

### Python Standards
Python code is governed by configurations that balance strictness with the practicalities of deep learning development.
*   **Static Analysis**: `pylint` is configured to ignore certain "too-many" metrics (e.g., `too-many-arguments`, `too-many-locals`) which are common in complex neural network implementations [src/python_run/pylintrc:12-20]().
*   **Type Checking**: `mypy` handles type safety, with specific overrides to ignore missing imports from binary dependencies like `onnxruntime` and `piper_phonemize` [src/python_run/mypy.ini:3-8]().

### Testing
Testing spans from C++ unit tests to Python-based validation of phonemization accuracy. For details on running these suites, see [Code Style and Testing](#7.2).

| Test Layer | Tools Used | Focus |
| :--- | :--- | :--- |
| **C++ Core** | `ctest` | Inference engine stability, memory safety |
| **Python API** | `pytest` | Wrapper logic, HTTP server endpoints |
| **Model Quality** | Test Sentences | Phoneme coverage, audio clarity |

Sources: [src/python_run/requirements_dev.txt:1-6](), [src/python_run/pylintrc:1-38](), [src/python_run/mypy.ini:1-8]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [src/python/.dockerignore](src/python/.dockerignore)
- [src/python/Dockerfile](src/python/Dockerfile)
- [src/python/build_monotonic_align.sh](src/python/build_monotonic_align.sh)
- [src/python/requirements.txt](src/python/requirements.txt)
- [src/python/run-docker](src/python/run-docker)
- [src/python/scripts/check.sh](src/python/scripts/check.sh)
- [src/python/setup.py](src/python/setup.py)
- [src/python_run/mypy.ini](src/python_run/mypy.ini)
- [src/python_run/pylintrc](src/python_run/pylintrc)
- [src/python_run/requirements.txt](src/python_run/requirements.txt)
- [src/python_run/requirements_dev.txt](src/python_run/requirements_dev.txt)
- [src/python_run/requirements_gpu.txt](src/python_run/requirements_gpu.txt)
- [src/python_run/script/format](src/python_run/script/format)
- [src/python_run/script/lint](src/python_run/script/lint)
- [src/python_run/script/piper](src/python_run/script/piper)
- [src/python_run/script/setup](src/python_run/script/setup)

</details>



This document provides comprehensive instructions for setting up and configuring a development environment for contributing to the Piper text-to-speech system. It covers both Python and C++ development environments, including required dependencies, development tools, and configuration settings for training and inference.

## Development Environment Overview

Piper is a multi-language codebase with components written in C++ and Python. The development environment setup varies depending on whether you are working on the core inference engine (C++), the training pipeline (Python/PyTorch), or the runtime interface.

### System Architecture and Code Entities

The following diagram bridges the logical system components with their specific code representations.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Text["Input Text"]
        Phonemes["Phoneme Sequences"]
    end

    subgraph "Code Entity Space"
        subgraph "Training (Python)"
            PL["pytorch-lightning~=1.7.0"]
            MA["monotonic_align"]
            PT["torch>=1.11.0,<2"]
        end

        subgraph "Inference (Python/C++)"
            PP["piper-phonemize~=1.1.0"]
            ORT["onnxruntime>=1.11.0"]
            PV["PiperVoice (Python API)"]
        end
    end

    Text --> PP
    PP --> Phonemes
    Phonemes --> PL
    Phonemes --> PV
    PL --> ORT
    PV --> ORT
```

Sources: [src/python/requirements.txt:1-7](), [src/python_run/requirements.txt:1-2]()

## Python Development Environment

### Python Dependencies

Piper maintains separate dependency lists for training and runtime to keep the inference footprint small.

#### Core/Training Dependencies
Required for training new models and data preparation.
- `cython`: Used for building performance-critical components like `monotonic_align`.
- `pytorch-lightning`: High-level interface for PyTorch models.
- `librosa`: Audio processing and normalization.

Sources: [src/python/requirements.txt:1-7]()

#### Runtime Dependencies
Minimal set required to run inference using the Python wrapper.
- `piper-phonemize`: Handles text-to-phoneme conversion using espeak-ng.
- `onnxruntime`: Executes the exported `.onnx` model files.

Sources: [src/python_run/requirements.txt:1-2]()

#### GPU Support
For GPU-accelerated inference, the `onnxruntime-gpu` package is required instead of the standard CPU version.

Sources: [src/python_run/requirements_gpu.txt:1-1]()

### Automated Environment Management

The repository provides scripts to automate the setup of virtual environments (`.venv`) and the execution of common tasks.

| Script | Location | Purpose |
| :--- | :--- | :--- |
| `setup` | `src/python_run/script/setup` | Initializes the `.venv` and installs dependencies. |
| `piper` | `src/python_run/script/piper` | Runs the piper module within the managed virtual environment. |
| `format` | `src/python_run/script/format` | Automatically formats code using `black` and `isort`. |
| `lint` | `src/python_run/script/lint` | Runs the full suite of static analysis tools. |

The `piper` script specifically ensures the environment is ready before execution:
[src/python_run/script/piper:11-12]()

## Development Tools and Configuration

### Static Analysis and Formatting
Piper enforces strict code quality through a suite of tools defined in `requirements_dev.txt`.

| Tool | Version | Purpose |
| :--- | :--- | :--- |
| `black` | 22.12.0 | Opinionated code formatting. |
| `flake8` | 6.0.0 | Style guide enforcement. |
| `isort` | 5.11.3 | Import statement sorting. |
| `mypy` | 0.991 | Static type checking. |
| `pylint` | 2.15.9 | Error and bug detection. |

Sources: [src/python_run/requirements_dev.txt:1-5]()

### Tool Configuration

**Mypy Configuration**: Configured to ignore missing type stubs for third-party libraries like `onnxruntime` and `piper_phonemize`.
[src/python_run/mypy.ini:1-8]()

**Pylint Configuration**: Custom rules are defined in `pylintrc`. Many complexity checks (e.g., `too-many-arguments`, `too-many-locals`) are disabled to accommodate the complex nature of TTS model implementation.
[src/python_run/pylintrc:1-34]()

## Training Environment (Docker)

Due to the complexity of CUDA and PyTorch dependencies, the training environment is often managed via Docker.

### Docker-based Workflow

The `src/python/Dockerfile` uses the NVIDIA PyTorch container as a base:
[src/python/Dockerfile:1-4]()

To run the training container with GPU access, the `run-docker` script handles volume mounting and GPU passthrough:
[src/python/run-docker:4-15]()

## C++ Development Environment

### Build System and Dependencies
The C++ inference engine uses CMake for cross-platform builds. Key requirements include:
- A C++17 compatible compiler.
- `onnxruntime` (C++ headers and shared libraries).
- `piper-phonemize` (which bundles `espeak-ng`).

### Build Directory Structure
The `.gitignore` file is configured to exclude common build artifacts, ensuring a clean repository state:
- `/build/`, `/local/`, `/dist/`, `/install/` are ignored.
- Compiled shared objects (`*.so`) are ignored.

Sources: [/.gitignore:9-19]()

## Development Workflow

The following diagram illustrates the interaction between the development scripts and the codebase entities.

```mermaid
flowchart LR
    subgraph "Source Code"
        SRC["src/python/piper/"]
    end

    subgraph "Quality Scripts"
        LINT["script/lint"]
        FMT["script/format"]
    end

    subgraph "Tools"
        PYLINT["pylint"]
        MYPY["mypy"]
        BLACK["black"]
    end

    subgraph "Environment"
        VENV[".venv/"]
    end

    FMT -- "calls" --> BLACK
    LINT -- "calls" --> PYLINT
    LINT -- "calls" --> MYPY
    BLACK -- "modifies" --> SRC
    PYLINT -- "checks" --> SRC
    MYPY -- "checks" --> SRC
    VENV -- "provides binary context" --> FMT
    VENV -- "provides binary context" --> LINT
```

Sources: [src/python_run/script/lint:11-16](), [src/python_run/script/format:11-13]()

### Build and Test Commands

1.  **Initialize Environment**:
    Run `src/python_run/script/setup` to create the virtual environment.
2.  **Format Code**:
    Run `src/python_run/script/format`. This executes `black` and `isort` on the `piper` module directory.
    [src/python_run/script/format:12-13]()
3.  **Verify Code Quality**:
    Run `src/python_run/script/lint`. This performs a comprehensive check using `black --check`, `isort --check`, `flake8`, `pylint`, and `mypy`.
    [src/python_run/script/lint:12-16]()

---

# Page: Code Style and Testing

# Code Style and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etc/nabu_casa_sponsored.png](etc/nabu_casa_sponsored.png)
- [etc/nabu_casa_sponsored.svg](etc/nabu_casa_sponsored.svg)
- [etc/test_sentences/ar.txt](etc/test_sentences/ar.txt)
- [etc/test_sentences/en.txt](etc/test_sentences/en.txt)
- [etc/test_sentences/ru.txt](etc/test_sentences/ru.txt)
- [etc/test_sentences/test_ar.jsonl](etc/test_sentences/test_ar.jsonl)
- [etc/test_sentences/test_en-us.jsonl](etc/test_sentences/test_en-us.jsonl)
- [etc/test_sentences/test_ru.jsonl](etc/test_sentences/test_ru.jsonl)
- [etc/test_sentences/test_vi.jsonl](etc/test_sentences/test_vi.jsonl)
- [etc/test_sentences/vi.txt](etc/test_sentences/vi.txt)
- [etc/test_voice.onnx](etc/test_voice.onnx)
- [etc/test_voice.onnx.json](etc/test_voice.onnx.json)
- [src/python/scripts/setup.sh](src/python/scripts/setup.sh)
- [src/python_run/.isort.cfg](src/python_run/.isort.cfg)
- [src/python_run/mypy.ini](src/python_run/mypy.ini)
- [src/python_run/py.typed](src/python_run/py.typed)
- [src/python_run/pylintrc](src/python_run/pylintrc)
- [src/python_run/requirements_dev.txt](src/python_run/requirements_dev.txt)
- [src/python_run/setup.cfg](src/python_run/setup.cfg)

</details>



This document outlines the coding standards, style guidelines, and testing procedures for the Piper text-to-speech system. It covers both Python and C++ code style conventions, linting tools, and testing fixtures used in the project.

## Code Style

Piper enforces consistent code style through automated formatting and linting tools across both Python and C++ codebases.

### Python Code Style

The Python codebase follows standard conventions with enforcement through several tools specified in the development requirements.

#### Natural Language to Code Entity Space: Python Tooling
```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Formatting["Code Formatting"]
        Linting["Static Analysis"]
        Types["Type Safety"]
    end

    subgraph "Code Entity Space"
        Black["black [src/python_run/requirements_dev.txt:1]"]
        Isort["isort [src/python_run/requirements_dev.txt:3]"]
        Pylint["pylint [src/python_run/requirements_dev.txt:5]"]
        Mypy["mypy [src/python_run/requirements_dev.txt:4]"]
        Flake8["flake8 [src/python_run/requirements_dev.txt:2]"]
    end

    Formatting --> Black
    Formatting --> Isort
    Linting --> Pylint
    Linting --> Flake8
    Types --> Mypy
```

#### Formatting and Linting Configuration
- **Black** (version 22.12.0): The primary Python code formatter [src/python_run/requirements_dev.txt:1]().
- **isort** (version 5.11.3): Sorts imports alphabetically [src/python_run/requirements_dev.txt:3]().
- **pylint** (version 2.15.9): Piper uses a specific `.pylintrc` to manage message control. It disables several "too-many" checks (e.g., `too-many-arguments`, `too-many-locals`) and documentation requirements (`missing-function-docstring`) to balance strictness with development speed [src/python_run/pylintrc:1-34]().
- **mypy** (version 0.991): Configured via `mypy.ini` to ignore missing imports for external libraries like `onnxruntime` and `piper_phonemize` [src/python_run/mypy.ini:1-8]().

Sources: [src/python_run/requirements_dev.txt](), [src/python_run/pylintrc](), [src/python_run/mypy.ini]()

## Testing Procedures

Piper utilizes a combination of automated unit tests, language-specific validation files, and voice fixtures to ensure synthesis quality and engine stability.

### Language Validation (Test Sentences)
For every supported language, Piper maintains a set of test sentences used to validate phonemization and synthesis. These are stored in `etc/test_sentences/`.

| Language | Text Source | Phoneme/ID Fixture |
| :--- | :--- | :--- |
| Arabic | `ar.txt` | `test_ar.jsonl` |
| English (US) | `en.txt` | `test_en-us.jsonl` |
| Russian | `ru.txt` | `test_ru.jsonl` |
| Vietnamese | `vi.txt` | `test_vi.jsonl` |

The `.jsonl` files contain pre-computed `phoneme_ids` and `phonemes` for specific strings, allowing the engine to verify that the text processing pipeline remains consistent [etc/test_sentences/test_ar.jsonl:1-2](), [etc/test_sentences/test_en-us.jsonl:1]().

#### Data Flow: Language Validation
```mermaid
graph TD
    subgraph "Natural Language Space"
        RawText["Raw Text (e.g., ru.txt)"]
        ExpectedPhonemes["Linguistic Phonemes"]
    end

    subgraph "Code Entity Space"
        JSONL["test_*.jsonl [etc/test_sentences/]"]
        PhonemeIDs["phoneme_ids [etc/test_sentences/test_ru.jsonl:1]"]
        ProcessedText["processed_text [etc/test_sentences/test_ru.jsonl:1]"]
    end

    RawText --> ProcessedText
    ExpectedPhonemes --> JSONL
    JSONL --> PhonemeIDs
```

### Voice Fixtures
The repository includes a `test_voice` fixture used for engine integration tests. This consists of:
- `etc/test_voice.onnx`: The ONNX model file.
- `etc/test_voice.onnx.json`: The configuration file containing `phoneme_id_map`, `audio` settings, and `espeak` voice details.

### C++ and CTest
The C++ inference engine is tested via `ctest`. The build system (CMake) integrates these tests to verify that the `piper` binary and the underlying `libpiper` correctly handle audio synthesis and ONNX runtime interactions.

## Running Tests Locally

### Python Environment Setup
To run the linting suite, developers should install the development requirements:
```bash
pip install -r src/python_run/requirements_dev.txt
```

### Execution Commands
1. **Formatting**: `black src/python_run`
2. **Import Sorting**: `isort src/python_run`
3. **Linting**: `pylint --rcfile=src/python_run/pylintrc src/python_run`
4. **Type Checking**: `mypy --config-file=src/python_run/mypy.ini src/python_run`

Sources: [src/python_run/requirements_dev.txt](), [src/python_run/pylintrc](), [src/python_run/mypy.ini](), [etc/test_sentences/test_ar.jsonl](), [etc/test_sentences/test_en-us.jsonl](), [etc/test_sentences/test_ru.jsonl]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [VOICES.md](VOICES.md)
- [etc/test_sentences/ml.txt](etc/test_sentences/ml.txt)
- [notebooks/piper_multilingual_training_notebook.ipynb](notebooks/piper_multilingual_training_notebook.ipynb)
- [script/generate_supported_languages.py](script/generate_supported_languages.py)
- [script/generate_voices_md.py](script/generate_voices_md.py)
- [src/benchmark/benchmark_generator.py](src/benchmark/benchmark_generator.py)
- [src/benchmark/benchmark_onnx.py](src/benchmark/benchmark_onnx.py)
- [src/benchmark/benchmark_torchscript.py](src/benchmark/benchmark_torchscript.py)
- [src/benchmark/requirements.txt](src/benchmark/requirements.txt)
- [src/cpp/main.cpp](src/cpp/main.cpp)
- [src/cpp/piper.cpp](src/cpp/piper.cpp)
- [src/cpp/piper.hpp](src/cpp/piper.hpp)
- [src/cpp/test.cpp](src/cpp/test.cpp)
- [src/python/piper_train/VERSION](src/python/piper_train/VERSION)
- [src/python/piper_train/check_phonemes.py](src/python/piper_train/check_phonemes.py)
- [src/python/piper_train/export_torchscript.py](src/python/piper_train/export_torchscript.py)
- [src/python/piper_train/preprocess.py](src/python/piper_train/preprocess.py)
- [src/python/piper_train/select_speaker.py](src/python/piper_train/select_speaker.py)
- [src/python_run/piper/voice.py](src/python_run/piper/voice.py)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the Piper codebase.

## Core Concepts & Terms

### Phonemization
The process of converting raw text into a sequence of phonemes (the distinct units of sound in a specified language). Piper supports two primary methods of phonemization:
*   **eSpeak-ng**: Uses the `espeak-ng` library to convert text to IPA-like phonemes. This is the default for most languages.
*   **UTF-8 Codepoints**: A simpler mapping where each character (codepoint) in the input text is treated as a unique phoneme. This is often used for character-based languages or specific datasets.

Implementation details:
*   `PhonemeType` enum defines `eSpeakPhonemes` and `TextPhonemes` [src/cpp/piper.hpp:37-37]().
*   In Python, this is handled by `PiperVoice.phonemize` [src/python_run/piper/voice.py:57-71]().

### RTF (Real-Time Factor)
A performance metric calculated as `Inference Time / Audio Duration`. 
*   An RTF < 1.0 means the engine is synthesizing audio faster than it plays.
*   An RTF > 1.0 means the engine is slower than real-time.

Implementation details:
*   Calculated in the C++ engine within `SynthesisResult` [src/cpp/piper.hpp:87-91]().
*   Used in benchmarking scripts to evaluate model efficiency [src/benchmark/benchmark_generator.py:83-83]().

### Tiers (Quality Levels)
Piper models are categorized into quality tiers based on their complexity and sample rate:
*   **x_low**: Very low complexity, typically 16kHz.
*   **low**: Low complexity, typically 16kHz.
*   **medium**: Balanced, typically 22.05kHz.
*   **high**: High complexity, typically 22.05kHz.

The tier mapping is defined in the voice generation scripts [script/generate_voices_md.py:72-72]().

### Tashkeel
Refers to the process of adding diacritics to Arabic text to clarify pronunciation. Piper integrates `libtashkeel` for this purpose.
*   The C++ engine enables it if the voice language is "ar" [src/cpp/main.cpp:170-171]().
*   The Python API calls `tashkeel_run` before phonemization [src/python_run/piper/voice.py:63-63]().

---

## Architectural Mapping

### Natural Language to Phoneme Space
This diagram illustrates how raw text is transformed into the numerical representations required by the ONNX models.

**Text Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Raw Text (std::string)"]
    end

    subgraph "Processing Logic (piper.cpp / voice.py)"
        Tash["tashkeel_run (Arabic Only)"]
        Phon["phonemize_espeak / phonemize_codepoints"]
        IDMap["phonemes_to_ids / phonemeIdMap"]
    end

    subgraph "Code Entity Space"
        PV["PiperVoice::phonemize [Python]"]
        PP["parsePhonemizeConfig [C++]"]
        PConfig["PhonemizeConfig struct"]
    end

    Input --> Tash
    Tash --> Phon
    Phon --> PV
    PV --> IDMap
    IDMap --> PConfig
```
**Sources:** [src/python_run/piper/voice.py:57-87](), [src/cpp/piper.cpp:47-132](), [src/cpp/piper.hpp:39-50]()

---

### Synthesis to Audio Space
This diagram shows the relationship between the synthesized numerical buffers and the final audio output formats.

**Synthesis Data Flow**
```mermaid
graph LR
    subgraph "Code Entity Space"
        MS["ModelSession (Ort::Session)"]
        SC["SynthesisConfig"]
        TR["textToAudio / textToWavFile"]
    end

    subgraph "Audio Processing"
        ONNX["onnxruntime::InferenceSession::run"]
        F2I["audio_float_to_int16"]
        WAV["wavfile.hpp / wave module"]
    end

    SC --> MS
    MS --> ONNX
    ONNX --> F2I
    F2I --> TR
    TR --> WAV
```
**Sources:** [src/cpp/piper.hpp:52-69](), [src/python_run/piper/voice.py:140-185](), [src/cpp/piper.cpp:135-195]()

---

## Key Class & Struct Glossary

| Symbol | Location | Description |
| :--- | :--- | :--- |
| `PiperConfig` | [src/cpp/piper.hpp:28-35]() | Holds global engine state, including paths to `espeak-ng-data` and `libtashkeel` models. |
| `PhonemizeConfig` | [src/cpp/piper.hpp:39-50]() | Configuration for text-to-phoneme conversion, including ID maps for BOS (Beginning of Sentence) and EOS (End of Sentence). |
| `SynthesisConfig` | [src/cpp/piper.hpp:52-69]() | Parameters for the VITS model inference, such as `noiseScale`, `lengthScale`, and `sampleRate`. |
| `Voice` | [src/cpp/piper.hpp:93-99]() | The primary container in C++ that holds the ONNX session and all associated configurations for a specific voice. |
| `PiperVoice` | [src/python_run/piper/voice.py:20-23]() | The Python equivalent of the `Voice` struct, wrapping `onnxruntime.InferenceSession`. |
| `RunConfig` | [src/cpp/main.cpp:41-91]() | CLI-specific structure used to parse and store arguments from the command line. |

---

## Technical Jargon & Abbreviations

*   **BOS / EOS / PAD**: Special tokens used in phoneme sequences. 
    *   `BOS` (1): Beginning of Sentence.
    *   `EOS` (2): End of Sentence.
    *   `PAD` (0): Padding token, often interspersed between phonemes to improve model stability [src/cpp/piper.hpp:44-47]().
*   **Inference Session**: An instance of the ONNX Runtime session (`Ort::Session` in C++ or `InferenceSession` in Python) that performs the actual mathematical computation of the VITS model [src/cpp/piper.hpp:78-85]().
*   **Noise Scale ($noise\_scale$)**: Controls the amount of noise added during audio generation to influence vocal variety. Default is 0.667 [src/python/piper_train/preprocess.py:182-182]().
*   **Length Scale ($length\_scale$)**: Controls the speed of speech. Values > 1.0 are slower; values < 1.0 are faster [src/cpp/main.cpp:61-62]().
*   **Noise W ($noise\_w$)**: Specifically controls the variation in phoneme lengths (stochastic duration predictor) [src/cpp/main.cpp:64-66]().

**Sources:** [src/cpp/piper.hpp:1-130](), [src/python_run/piper/voice.py:1-186](), [src/cpp/main.cpp:41-91](), [src/python/piper_train/preprocess.py:1-222]()