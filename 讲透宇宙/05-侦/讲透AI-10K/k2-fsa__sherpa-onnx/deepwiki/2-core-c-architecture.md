<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/sherpa-onnx · page 2 Core C++ Architecture · fetched 2026-11-19 -->

# Core C++ Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [dart-api-examples/non-streaming-asr/pubspec.yaml](dart-api-examples/non-streaming-asr/pubspec.yaml)
- [dart-api-examples/streaming-asr/pubspec.yaml](dart-api-examples/streaming-asr/pubspec.yaml)
- [dart-api-examples/tts/pubspec.yaml](dart-api-examples/tts/pubspec.yaml)
- [dart-api-examples/vad/pubspec.yaml](dart-api-examples/vad/pubspec.yaml)
- [flutter-examples/streaming_asr/pubspec.yaml](flutter-examples/streaming_asr/pubspec.yaml)
- [flutter-examples/tts/pubspec.yaml](flutter-examples/tts/pubspec.yaml)
- [flutter/sherpa_onnx/pubspec.yaml](flutter/sherpa_onnx/pubspec.yaml)
- [flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec](flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec)
- [flutter/sherpa_onnx_macos/macos/sherpa_onnx_macos.podspec](flutter/sherpa_onnx_macos/macos/sherpa_onnx_macos.podspec)
- [nodejs-addon-examples/package.json](nodejs-addon-examples/package.json)
- [sherpa-onnx/csrc/CMakeLists.txt](sherpa-onnx/csrc/CMakeLists.txt)
- [sherpa-onnx/csrc/features.cc](sherpa-onnx/csrc/features.cc)
- [sherpa-onnx/csrc/features.h](sherpa-onnx/csrc/features.h)
- [sherpa-onnx/csrc/online-stream.cc](sherpa-onnx/csrc/online-stream.cc)
- [sherpa-onnx/csrc/online-stream.h](sherpa-onnx/csrc/online-stream.h)
- [sherpa-onnx/csrc/sherpa-onnx.cc](sherpa-onnx/csrc/sherpa-onnx.cc)
- [sherpa-onnx/python/tests/CMakeLists.txt](sherpa-onnx/python/tests/CMakeLists.txt)

</details>



The core of `sherpa-onnx` is a high-performance C++ library located in the `sherpa-onnx/csrc/` directory [sherpa-onnx/csrc/CMakeLists.txt:1-162](). It is designed as a cross-platform, dependency-light runtime for speech and audio processing tasks. At its heart, it leverages [ONNX Runtime](https://onnxruntime.ai/) for neural model inference, augmented by custom C++ implementations for feature extraction, decoding algorithms, and post-processing operations.

This page provides an architectural overview of the sherpa-onnx C++ core library, outlining its major subsystems. For deep technical details, refer to the individual child pages linked in each section.

---

### System Overview

The C++ core is organized into several major subsystems, each specializing in a specific domain of speech technology. The build system uses CMake to orchestrate compilation with flexible support for multiple hardware accelerators and a wide range of operating systems [sherpa-onnx/csrc/CMakeLists.txt:1-162](). Specialized NPUs such as Rockchip (`RKNN`), Qualcomm (`QNN`), Huawei Ascend, Axera, and SpacemiT RISC-V are supported via tailored backends and provider implementations [sherpa-onnx/csrc/CMakeLists.txt:207-221]().

The diagram below maps natural language subsystem names to their main code entities, easing navigation from conceptual domains to concrete code artifacts.

**Subsystem to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ASR["AutomaticSpeechRecognition"]
        TTS["TextToSpeech"]
        VAD["VoiceActivityDetection"]
        SPK["SpeakerProcessingAndAudioTagging"]
        ONNX["HardwareAcceleration"]
    end

    subgraph "CodeEntitySpace"
        ASR_C["OfflineRecognizerImpl_OnlineRecognizerImpl"]
        TTS_C["OfflineTts"]
        VAD_C["VoiceActivityDetector_CircularBuffer"]
        SPK_C["SpeakerEmbeddingExtractor_AudioTagging"]
        ONNX_C["session.cc_provider.cc"]
    end

    ASR --> ASR_C
    TTS --> TTS_C
    VAD --> VAD_C
    SPK --> SPK_C
    ONNX --> ONNX_C

    ASR_C --> ONNX_C
    TTS_C --> ONNX_C
    VAD_C --> ONNX_C
    SPK_C --> ONNX_C
```
Sources: [sherpa-onnx/csrc/CMakeLists.txt:1-162](), [sherpa-onnx/csrc/CMakeLists.txt:13-160]()

---

### Automatic Speech Recognition (ASR) Engine

The ASR subsystem is split between **Online** (streaming) and **Offline** (non-streaming) recognizers, implemented primarily by `OnlineRecognizerImpl` and `OfflineRecognizerImpl` classes (`sherpa-onnx/csrc/offline-recognizer-impl.cc`, `sherpa-onnx/csrc/online-recognizer.cc`) [sherpa-onnx/csrc/CMakeLists.txt:64-65](). These classes use factory methods that instantiate concrete model-specific subclasses according to provided model configurations [sherpa-onnx/csrc/CMakeLists.txt:31-131]().

Supported models and decoding methods include:
- **Online ASR:** Real-time streaming recognition supporting Transducer models (Conformer, Ebranchformer, LSTM, Zipformer, Zipformer2) and CTC models (Wenet, Nemo, T-one, Zipformer2) [sherpa-onnx/csrc/CMakeLists.txt:96-131]().
- **Offline ASR:** Batch-mode recognition supporting architectures including Transducer, Paraformer, CTC models, Whisper, SenseVoice, Moonshine, FireRedASR, Qwen3-ASR, Cohere Transcribe, FunASR Nano, MedASR, Dolphin, and Omnilingual ASR [sherpa-onnx/csrc/CMakeLists.txt:31-95]().

The ASR engine manages the entire speech recognition pipeline lifecycle, from audio input and feature extraction (`sherpa-onnx/csrc/features.cc`) to decoding (greedy search and modified beam search) and result retrieval [sherpa-onnx/csrc/CMakeLists.txt:20-162]().

For a detailed breakdown of ASR internals, model families, and decoding workflows, see [Automatic Speech Recognition (ASR) Engine](#2.1).

Sources: [sherpa-onnx/csrc/CMakeLists.txt:31-131](), [sherpa-onnx/csrc/features.cc:1-207]()

---

### Text-to-Speech (TTS) Engine

The TTS subsystem is managed by the `OfflineTts` class (`sherpa-onnx/csrc/offline-tts.cc`), which orchestrates text-to-waveform generation. This encompasses text frontend processing, Grapheme-to-Phoneme (G2P) conversion, lexicon lookups, neural acoustic model inference, and vocoder integration [sherpa-onnx/csrc/CMakeLists.txt:1-162]().

Supported neural acoustic backends include VITS/Piper, Matcha, Kokoro, Kitten, ZipVoice, PocketTTS, Supertonic, and Inflect, paired with vocoders like HiFi-GAN and Vocos to synthesize high-quality audio [sherpa-onnx/csrc/CMakeLists.txt:1-162]().

For an in-depth exploration of TTS architecture and usage, see [Text-to-Speech (TTS) Engine](#2.2).

Sources: [sherpa-onnx/csrc/CMakeLists.txt:1-162]()

---

### Voice Activity Detection (VAD) and Audio Utilities

Voice Activity Detection and supporting audio utilities form a critical infrastructure layer for streaming and batch pipelines:
- The `VoiceActivityDetector` class (`sherpa-onnx/csrc/voice-activity-detector.cc`) encapsulates VAD, leveraging models like Silero VAD and Ten VAD for speech segment detection [sherpa-onnx/csrc/CMakeLists.txt:141-159]().
- `CircularBuffer` (`sherpa-onnx/csrc/circular-buffer.cc`) provides efficient buffering for streaming audio data [sherpa-onnx/csrc/CMakeLists.txt:17-17]().
- Audio resampling utilities (`sherpa-onnx/csrc/resample.cc`) ensure compatibility between diverse sample rates [sherpa-onnx/csrc/CMakeLists.txt:1-162]().
- Speech enhancement and source separation modules integrate models like GTCRN, DPDFNet, Spleeter, and UVR for audio cleanup [sherpa-onnx/csrc/CMakeLists.txt:69-75]().

See full architecture details in [Voice Activity Detection (VAD) and Audio Utilities](#2.3).

Sources: [sherpa-onnx/csrc/CMakeLists.txt:17-159]()

---

### Speaker Processing: Diarization, Identification, and Audio Tagging

This subsystem includes speaker embedding extraction (`SpeakerEmbeddingExtractor`) and management (`SpeakerEmbeddingManager`) to represent speaker characteristics [sherpa-onnx/csrc/CMakeLists.txt:165-171](). Audio tagging is handled via CED and Zipformer architectures [sherpa-onnx/csrc/CMakeLists.txt:174-182](), while keyword spotting is implemented via `KeywordSpotter` [sherpa-onnx/csrc/CMakeLists.txt:25-26](). Offline speaker diarization combines segmentation models with fast clustering algorithms.

Explore implementation and API details in [Speaker Processing: Diarization, Identification, and Audio Tagging](#2.4).

Sources: [sherpa-onnx/csrc/CMakeLists.txt:25-182]()

---

### ONNX Runtime Session Management and Hardware Acceleration

The inference backbone relies on ONNX Runtime sessions, managed by `sherpa-onnx/csrc/session.cc` and `sherpa-onnx/csrc/provider.cc` [sherpa-onnx/csrc/CMakeLists.txt:137-140](). These modules handle session configuration, threading, optimization levels, and execution provider parsing.

Supported execution providers span CPU options (XNNPACK, SpacemiT RISC-V), GPUs (CUDA, DirectML, TensorRT), mobile accelerators (CoreML, NNAPI), and specialized NPUs (Rockchip RKNN, Qualcomm QNN, Huawei Ascend, Axera, and Axcl) [cmake/cmake_extension.py:1-114](), [sherpa-onnx/csrc/CMakeLists.txt:207-221]().

The diagram below bridges conceptual acceleration providers to specific runtime functions and classes in the codebase.

**Inference Provider Architecture**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        API["RuntimeAPIRequest"]
        Sel["ProviderSelector"]
        HW["HardwareAccelerators"]
    end

    subgraph "CodeEntitySpace"
        API_ENT["GetSessionOptionsImpl_session.cc"]
        Sel_ENT["StringToProvider_provider.cc"]
        HW_ENT["ProviderConfig_OrtSession"]
    end

    API --> API_ENT
    Sel --> Sel_ENT
    HW --> HW_ENT

    API_ENT --> Sel_ENT
    Sel_ENT --> HW_ENT
```
Sources: [cmake/cmake_extension.py:1-114](), [sherpa-onnx/csrc/CMakeLists.txt:137-221]()

For comprehensive insights into session management and backend integration, refer to [ONNX Runtime Session Management and Hardware Acceleration](#2.5).

---

### Language Models, Punctuation, and Post-Processing

The sherpa-onnx core integrates optional post-processing components to refine ASR outputs:
- **Language Model Rescoring:** Incorporates online/offline RNN-LMs and FST-based LODR rescoring [sherpa-onnx/csrc/CMakeLists.txt:28-28](), [sherpa-onnx/csrc/CMakeLists.txt:66-66](), [sherpa-onnx/csrc/CMakeLists.txt:102-103]().
- **Punctuation Restoration:** Online and offline punctuation insertion using CNN-BiLSTM models [sherpa-onnx/csrc/CMakeLists.txt:189-198]().
- **Inverse Text Normalization (ITN) & Homophone Replacer:** Rule-based FST transformations and homophone correction for Chinese ASR [sherpa-onnx/csrc/CMakeLists.txt:23-23]().
- **Diacritization:** Offline diacritization via CATT models [sherpa-onnx/csrc/CMakeLists.txt:200-206]().

See the design and usage details at [Language Models, Punctuation, and Post-Processing](#2.6).

Sources: [sherpa-onnx/csrc/CMakeLists.txt:23-206]()

---

