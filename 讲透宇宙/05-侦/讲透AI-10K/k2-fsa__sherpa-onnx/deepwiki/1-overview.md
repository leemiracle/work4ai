<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/sherpa-onnx · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/wasm-simd-hf-space-vad-asr.yaml](.github/workflows/wasm-simd-hf-space-vad-asr.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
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
- [nodejs-examples/test-offline-dolphin-ctc.js](nodejs-examples/test-offline-dolphin-ctc.js)
- [scripts/wasm/generate-vad-asr.py](scripts/wasm/generate-vad-asr.py)
- [scripts/wasm/run-vad-asr.sh.in](scripts/wasm/run-vad-asr.sh.in)
- [sherpa-onnx/csrc/CMakeLists.txt](sherpa-onnx/csrc/CMakeLists.txt)
- [wasm/asr/app-asr.js](wasm/asr/app-asr.js)
- [wasm/vad-asr/app-vad-asr.js](wasm/vad-asr/app-vad-asr.js)
- [wasm/vad/app-vad.js](wasm/vad/app-vad.js)

</details>



`sherpa-onnx` is a high-performance, multi-platform speech processing toolkit powered by **ONNX Runtime** [CMakeLists.txt:26-31](). It delivers an extensive set of speech-related capabilities—including speech recognition (ASR), text-to-speech (TTS), voice activity detection (VAD), keyword spotting (KWS), speaker diarization and identification, audio tagging, source separation, speech enhancement, punctuation restoration, and diacritization. Designed for local execution without requiring an internet connection, it targets a broad spectrum of hardware platforms from embedded devices to desktops and mobile systems [README.md:95-132]().

## Key Capabilities

The repository integrates numerous speech and audio processing tasks within a unified modern C++ core located under `sherpa-onnx/csrc/` with consistent APIs exposed for various programming languages [README.md:133-139]().

| Feature | Description | Example Models / Architectures |
|---|---|---|
| **Automatic Speech Recognition (ASR)** | Streaming and non-streaming speech-to-text | Transducer, Paraformer, CTC, Whisper, SenseVoice, Moonshine, Qwen3, FireRedASR, Canary, FunASR Nano, Cohere Transcribe, X-ASR, MedASR, NeMo Parakeet Unified, Nemotron-3.5 [CHANGELOG.md:22-23](), [CHANGELOG.md:95]() |
| **Text-to-Speech (TTS)** | Offline text-to-speech synthesis | VITS, Piper, Matcha, Kokoro, Kitten, ZipVoice, Supertonic, PocketTTS, Supertonic3, KittenTTS v0.8, Inflect TTS [CHANGELOG.md:26](), [CHANGELOG.md:122-123]() |
| **Voice Activity Detection (VAD)** | Detect speech segments | Silero VAD, Ten VAD [CHANGELOG.md:32]() |
| **Keyword Spotting (KWS)** | Detect keywords / wake-words | Zipformer-based, Transducer-based [README.md:21]() |
| **Speaker Diarization** | "Who spoke when" segmentation | Pyannote-powered segmentation with a fast clustering algorithm [CHANGELOG.md:36]() |
| **Speaker Identification / Verification** | Extract and manage speaker embeddings | Speaker embedding extractor and manager [README.md:13-15]() |
| **Audio Tagging** | Classify audio events | CED, Zipformer-based models [README.md:18]() |
| **Source Separation** | Separate audio sources | Spleeter, UVR [README.md:109]() |
| **Speech Enhancement** | Audio denoising and enhancement (including VoxLock target-speaker isolation) | GTCRN, DPDFNet, VoxLock [CHANGELOG.md:20]() |
| **Punctuation Restoration** | Post-process ASR output with punctuation | CNN-BiLSTM, CT-Transformer [CHANGELOG.md:19]() |
| **Diacritization** | Add diacritics for text | CATT model [CHANGELOG.md:98]() |

For details on supported model architectures, downloading pre-trained ONNX models, and getting started with each task, see [Supported Features and Model Zoo](#1.2).

Sources: [README.md:7-24](), [README.md:95-139](), [CHANGELOG.md:1-142]()

---

## System Architecture

The core engine of `sherpa-onnx` is implemented in modern C++ housed under `sherpa-onnx/csrc/`. It interfaces directly with ONNX Runtime to provide efficient, hardware-accelerated inference capabilities [CMakeLists.txt:26-31](). The C++ core implements all major speech/audio subsystems and exposes them via a stable C API (`c-api.h`), which in turn is wrapped by a lightweight RAII C++ wrapper (`cxx-api.h`) to facilitate native development [CMakeLists.txt:54]().

### Mapping Speech Tasks to Code Entities

This diagram illustrates how the main speech processing tasks map to their principal code modules and classes, bridging natural language concepts to code components:

Title: "Speech Tasks to Code Entities Mapping"
```mermaid
graph TD
    subgraph "Public_API_Layer"
    C_API["c-api.h"]
    CXX_API["cxx-api.h"]
    end

    subgraph "Cpp_Core"
    RECOGNIZER["OnlineRecognizer\nonline-recognizer.cc/h"]
    OFFLINE_RECOGNIZER["OfflineRecognizer\noffline-recognizer-impl.cc/h"]
    TTS_ENGINE["OfflineTts\noffline-tts.cc/h"]
    VAD_ENGINE["VoiceActivityDetector\nvoice-activity-detector.cc/h"]
    KWS_ENGINE["KeywordSpotter\nkeyword-spotter.cc/h"]
    DIARIZATION["OfflineSpeakerDiarization\noffline-speaker-diarization.cc/h"]
    SPEAKER_ID["SpeakerEmbeddingExtractor\nspeaker-embedding-extractor.cc/h"]
    AUDIO_TAGGING["AudioTagging\naudio-tagging.cc/h"]
    DENOISER["OfflineSpeechDenoiser\noffline-speech-denoiser.cc/h"]
    SOURCE_SEPARATION["OfflineSourceSeparation\noffline-source-separation.cc/h"]
    DIACRITIZATION["OfflineDiacritization\noffline-diacritization.cc/h"]
    end

    subgraph "Inference_Engine"
    ORT_SESSION["OnnxRuntimeSession\nsession.cc"]
    PROVIDER["ExecutionProvider\nprovider.cc"]
    NPU_BACKENDS["RKNN_QNN_Ascend_Axera_Axcl_SpacemiT\nrknn/ qnn/ ascend/ axera/ axcl/"]
    end

    C_API -->|wraps| CXX_API
    CXX_API --> RECOGNIZER
    CXX_API --> OFFLINE_RECOGNIZER
    CXX_API --> TTS_ENGINE
    CXX_API --> VAD_ENGINE
    CXX_API --> KWS_ENGINE
    CXX_API --> DIARIZATION
    CXX_API --> SPEAKER_ID
    CXX_API --> AUDIO_TAGGING
    CXX_API --> DENOISER
    CXX_API --> SOURCE_SEPARATION
    CXX_API --> DIACRITIZATION

    RECOGNIZER --> ORT_SESSION
    OFFLINE_RECOGNIZER --> ORT_SESSION
    TTS_ENGINE --> ORT_SESSION
    VAD_ENGINE --> ORT_SESSION
    KWS_ENGINE --> ORT_SESSION
    DIARIZATION --> ORT_SESSION
    SPEAKER_ID --> ORT_SESSION
    AUDIO_TAGGING --> ORT_SESSION
    DENOISER --> ORT_SESSION
    SOURCE_SEPARATION --> ORT_SESSION
    DIACRITIZATION --> ORT_SESSION

    ORT_SESSION --> PROVIDER
    PROVIDER --> NPU_BACKENDS
```

Sources: [CMakeLists.txt:54-90](), [CMakeLists.txt:77-82](), [sherpa-onnx/csrc/CMakeLists.txt:1-221]()

---

### Hardware Acceleration and ONNX Runtime Session Management

`sherpa-onnx` manages ONNX Runtime sessions with support for various hardware execution providers, allowing seamless acceleration on CPUs, GPUs, and specialized NPUs using ONNX Runtime [CHANGELOG.md:6]().

Title: "Hardware Acceleration and Session Management"
```mermaid
graph LR
    subgraph "Session_Management"
    SESSION["OnnxRuntimeSession\nsession.cc"]
    end
    
    subgraph "Execution_Providers"
    CPU["CPU"]
    CUDA["CUDA\nSHERPA_ONNX_ENABLE_GPU"]
    DML["DirectML\nSHERPA_ONNX_ENABLE_DIRECTML"]
    end
    
    subgraph "NPU_Backends"
    RKNN["RockchipNPU\nSHERPA_ONNX_ENABLE_RKNN"]
    QNN["QualcommNPU\nSHERPA_ONNX_ENABLE_QNN"]
    ASCEND["AscendNPU\nSHERPA_ONNX_ENABLE_ASCEND_NPU"]
    AXERA["AxeraNPU\nSHERPA_ONNX_ENABLE_AXERA"]
    AXCL["AxclNPU\nSHERPA_ONNX_ENABLE_AXCL"]
    SPACEMIT["SpacemiTRISCV\nSHERPA_ONNX_ENABLE_SPACEMIT"]
    OPENVINO["IntelNPU\nOpenVINO"]
    end
    
    SESSION --> CPU
    SESSION --> CUDA
    SESSION --> DML
    SESSION --> RKNN
    SESSION --> QNN
    SESSION --> ASCEND
    SESSION --> AXERA
    SESSION --> AXCL
    SESSION --> SPACEMIT
    SESSION --> OPENVINO
```

Support for specialized NPUs and hardware accelerators is controlled via CMake build options (e.g., `-DSHERPA_ONNX_ENABLE_RKNN=ON`) [CMakeLists.txt:77-82]().

Sources: [CMakeLists.txt:54-90](), [CMakeLists.txt:77-82](), [CHANGELOG.md:6]()

---

## Supported Platforms and Programming Languages

`sherpa-onnx` supports a wide array of platforms, architectures, and programming environments [README.md:26-51]().

### Platforms and CPU Architectures

| Platform / OS | x64 | x86 | arm64/aarch64 | arm32 | riscv64 | Special Notes |
|---|---|---|---|---|---|---|
| Linux           | ✔️  |     | ✔️            | ✔️    | ✔️      | HarmonyOS also supported |
| Windows         | ✔️  | ✔️  | ✔️            |       |         |                            |
| macOS           | ✔️  |     | ✔️            |       |         |                            |
| Android         | ✔️  | ✔️  | ✔️            | ✔️    |         | WearOS supported            |
| iOS             |     |     | ✔️            |       |         |                            |
| WebAssembly     | ✔️  | ✔️  | ✔️            | ✔️    |         |                             |

### Supported NPUs and Accelerators (build flags)

- Rockchip NPU (RKNN) (`SHERPA_ONNX_ENABLE_RKNN`) [CMakeLists.txt:77]()
- Qualcomm NPU (QNN) (`SHERPA_ONNX_ENABLE_QNN`) [CMakeLists.txt:81]()
- Huawei Ascend NPU (`SHERPA_ONNX_ENABLE_ASCEND_NPU`) [CMakeLists.txt:80]()
- Axera NPU (`SHERPA_ONNX_ENABLE_AXERA`) [CMakeLists.txt:78]()
- Axcl NPU (`SHERPA_ONNX_ENABLE_AXCL`) [CMakeLists.txt:79]()
- SpacemiT RISC-V (`SHERPA_ONNX_ENABLE_SPACEMIT`) [CMakeLists.txt:82]()
- Intel NPU via OpenVINO [CHANGELOG.md:10]()

### Programming Languages and APIs

| Language     | API Integration and Location |
|--------------|------------------------------|
| C++ / C      | Native core and stable C API (`sherpa-onnx/c-api/`) [CMakeLists.txt:54]() |
| Python       | Pybind11 bindings (`sherpa-onnx/python/csrc/`) [CMakeLists.txt:48]() |
| Go           | CGO bridge (`scripts/go/sherpa_onnx.go`) [README.md:38]() |
| C# / .NET    | P/Invoke with NuGet (`scripts/dotnet/`) [README.md:42]() |
| Java / Kotlin| JNI bridge (`jni/`, `java-api/`, `kotlin-api/`) [CMakeLists.txt:53]() |
| Swift        | C interoperability (`swift-api-examples/`) [README.md:46]() |
| Rust         | FFI bindings (`rust/`) [README.md:47]() |
| Dart / Flutter | dart:ffi (`flutter/sherpa_onnx/`) [flutter/sherpa_onnx/pubspec.yaml:1-79]() |
| JavaScript   | Node.js addon and WASM (`nodejs-addon-examples/`, `wasm/`) [CMakeLists.txt:67]() |
| Pascal       | Object Pascal (`pascal-api/`) [README.md:48]() |

Sources: [README.md:26-61](), [CMakeLists.txt:48-82](), [flutter/sherpa_onnx/pubspec.yaml:1-79]()

---

## Repository Organization

The repository is organized into clear layers focusing on core functionality, APIs, bindings, examples, and platform integrations [CMakeLists.txt:135-137]().

Title: "Repository Organization Structure"
```mermaid
graph TD
    ROOT["RootDirectory"]
    CSRC["sherpa_onnx_csrc\nCppCore"]
    C_API_DIR["sherpa_onnx_c_api\nCCppPublicAPIs"]
    BINDINGS["LanguageBindingsAndScripts"]
    EXAMPLES["ExamplesAndPlatformIntegrations"]

    ROOT --> CSRC
    ROOT --> C_API_DIR
    ROOT --> BINDINGS
    ROOT --> EXAMPLES

    BINDINGS --> PY["python\nPythonBindings"]
    BINDINGS --> JNI["jni\nJniBridgeForJavaKotlin"]
    BINDINGS --> GO["scripts_go\nGoBindings"]
    BINDINGS --> DOTNET["scripts_dotnet\nDotNetBindings"]
    BINDINGS --> FLUTTER["flutter\nDartFlutterBindings"]
    BINDINGS --> SWIFT["swift_api_examples\nSwiftBindings"]
    BINDINGS --> RUST["rust\nRustBindings"]
    BINDINGS --> NODEJS["nodejs_addon_examples\nNodeJsAddon"]
    BINDINGS --> PASCAL["pascal_api\nObjectPascalBindings"]

    EXAMPLES --> WASM["wasm\nWasmApps"]
    EXAMPLES --> ANDROID["android\nAndroidAppExamples"]
    EXAMPLES --> HARMONYOS["harmony_os\nHarmonyOsIntegration"]
    EXAMPLES --> C_EXAMPLES["c_api_examples\nCCliTools"]
    EXAMPLES --> CXX_EXAMPLES["cxx_api_examples\nCppCliTools"]
```

Sources: [CMakeLists.txt:135-137]()

---

## Next Steps

To quickly get started or explore detailed features, consult the following child pages:

- **[Getting Started](#1.1)**  
  Step-by-step instructions to clone, build, and run `sherpa-onnx`. Covers CMake build options including TTS, GPU, WASM, JNI flags, and how to execute CLI tools.

- **[Supported Features and Model Zoo](#1.2)**  
  Comprehensive catalog of all supported tasks, model architectures, and instructions on how to obtain pre-trained ONNX models.

Sources: [CMakeLists.txt:1-175](), [README.md:1-110]()

---

