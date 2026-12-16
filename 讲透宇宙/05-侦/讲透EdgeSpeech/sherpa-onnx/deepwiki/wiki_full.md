# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [build-android-arm64-v8a.sh](build-android-arm64-v8a.sh)
- [build-android-armv7-eabi.sh](build-android-armv7-eabi.sh)
- [build-android-x86-64.sh](build-android-x86-64.sh)
- [build-android-x86.sh](build-android-x86.sh)
- [build-ios-no-tts.sh](build-ios-no-tts.sh)
- [build-ios.sh](build-ios.sh)
- [c-api-examples/Makefile](c-api-examples/Makefile)
- [cmake/onnxruntime-linux-aarch64-static.cmake](cmake/onnxruntime-linux-aarch64-static.cmake)
- [cmake/sherpa-onnx-static.pc.in](cmake/sherpa-onnx-static.pc.in)
- [dart-api-examples/non-streaming-asr/pubspec.yaml](dart-api-examples/non-streaming-asr/pubspec.yaml)
- [dart-api-examples/streaming-asr/pubspec.yaml](dart-api-examples/streaming-asr/pubspec.yaml)
- [dart-api-examples/tts/pubspec.yaml](dart-api-examples/tts/pubspec.yaml)
- [dart-api-examples/vad/pubspec.yaml](dart-api-examples/vad/pubspec.yaml)
- [flutter-examples/streaming_asr/pubspec.yaml](flutter-examples/streaming_asr/pubspec.yaml)
- [flutter-examples/tts/pubspec.yaml](flutter-examples/tts/pubspec.yaml)
- [flutter/sherpa_onnx/pubspec.yaml](flutter/sherpa_onnx/pubspec.yaml)
- [flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec](flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec)
- [flutter/sherpa_onnx_macos/macos/sherpa_onnx_macos.podspec](flutter/sherpa_onnx_macos/macos/sherpa_onnx_macos.podspec)
- [mfc-examples/NonStreamingSpeechRecognition/sherpa-onnx-deps.props](mfc-examples/NonStreamingSpeechRecognition/sherpa-onnx-deps.props)
- [mfc-examples/NonStreamingTextToSpeech/sherpa-onnx-deps.props](mfc-examples/NonStreamingTextToSpeech/sherpa-onnx-deps.props)
- [mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props](mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props)
- [nodejs-addon-examples/package.json](nodejs-addon-examples/package.json)
- [sherpa-onnx/csrc/CMakeLists.txt](sherpa-onnx/csrc/CMakeLists.txt)

</details>



This page provides a technical guide on how to clone, build, and run **sherpa-onnx** for the first time. It covers the CMake configuration environment, key feature flags for subsystems such as TTS, GPU, WASM, and JNI, and the fundamental usage of CLI binaries. Platform-specific build instructions are outlined with pointers to corresponding detailed guides and helper scripts.

Sources:
- [CMakeLists.txt:1-161]()

---

## Environment Setup and Cloning

**Sherpa-onnx** uses **CMake** as its primary build system and manages dependencies via `FetchContent`. Core dependencies include `onnxruntime`, `kaldi-native-fbank`, and `openfst`.

To clone the repository:
```bash
git clone https://github.com/k2-fsa/sherpa-onnx
cd sherpa-onnx
```

The current stable release version is defined as `2.0.1` in the root `CMakeLists.txt` [CMakeLists.txt:38-38]().

Sources:
- [CMakeLists.txt:38-38]()

---

## Build Configuration

The build is configured via CMake options. By default, when building from the root source directory, CLI binaries are enabled [CMakeLists.txt:49-53]().

### Key Build Options

| CMake Option | Default | Description |
|---|---|---|
| `SHERPA_ONNX_ENABLE_BINARY` | `${SUGGEST_BUILD_BINARIES}` | Build CLI executables such as `sherpa-onnx` [CMakeLists.txt:77-77]() |
| `SHERPA_ONNX_ENABLE_PYTHON` | OFF | Build Python bindings [CMakeLists.txt:55-55]() |
| `SHERPA_ONNX_ENABLE_TESTS` | OFF | Whether to build tests [CMakeLists.txt:56-56]() |
| `SHERPA_ONNX_ENABLE_CHECK` | OFF | Whether to build with assert [CMakeLists.txt:57-57]() |
| `BUILD_SHARED_LIBS` | OFF | Whether to build shared libraries [CMakeLists.txt:58-58]() |
| `SHERPA_ONNX_ENABLE_PORTAUDIO` | ON | Whether to build with portaudio [CMakeLists.txt:59-59]() |
| `SHERPA_ONNX_ENABLE_JNI` | OFF | Whether to build JNI interface [CMakeLists.txt:60-60]() |
| `SHERPA_ONNX_ENABLE_C_API` | ON | Whether to build C API [CMakeLists.txt:61-61]() |
| `SHERPA_ONNX_ENABLE_WEBSOCKET` | ON | Whether to build websocket server/client [CMakeLists.txt:62-62]() |
| `SHERPA_ONNX_ENABLE_GPU` | OFF | Enable ONNX Runtime GPU support [CMakeLists.txt:63-63]() |
| `SHERPA_ONNX_ENABLE_DIRECTML` | OFF | Enable ONNX Runtime DirectML support [CMakeLists.txt:64-64]() |
| `SHERPA_ONNX_LINK_D3D` | OFF | Whether static ONNX runtime lib with DML [CMakeLists.txt:65-65]() |
| `SHERPA_ONNX_ENABLE_TTS` | ON | Whether to build TTS related code [CMakeLists.txt:78-78]() |
| `SHERPA_ONNX_ENABLE_SPEAKER_DIARIZATION` | ON | Whether to build speaker diarization related code [CMakeLists.txt:79-79]() |
| `SHERPA_ONNX_LINK_LIBSTDCPP_STATICALLY` | ON | True to link libstdc++ statically. Used only when `BUILD_SHARED_LIBS` is OFF on Linux [CMakeLists.txt:80-80]() |
| `SHERPA_ONNX_USE_PRE_INSTALLED_ONNXRUNTIME_IF_AVAILABLE` | ON | True to use pre-installed onnxruntime if available [CMakeLists.txt:81-81]() |
| `SHERPA_ONNX_ENABLE_SANITIZER` | OFF | Whether to enable ubsan and asan [CMakeLists.txt:82-82]() |
| `SHERPA_ONNX_BUILD_C_API_EXAMPLES` | `${SUGGEST_BUILD_BINARIES}` | Whether to enable C API examples [CMakeLists.txt:83-83]() |

Sources:
- [CMakeLists.txt:49-83]()

### Hardware Acceleration Backends

Specialized hardware backends and NPUs are enabled via dedicated flags [CMakeLists.txt:84-89]():

| Option | Description |
|---|---|
| `SHERPA_ONNX_ENABLE_RKNN` | Whether to build for RKNN NPU [CMakeLists.txt:84-84]() |
| `SHERPA_ONNX_ENABLE_AXERA` | Whether to build for Axera NPU [CMakeLists.txt:85-85]() |
| `SHERPA_ONNX_ENABLE_AXCL` | Whether to build for Axcl NPU [CMakeLists.txt:86-86]() |
| `SHERPA_ONNX_ENABLE_ASCEND_NPU` | Whether to build for Ascend NPU [CMakeLists.txt:87-87]() |
| `SHERPA_ONNX_ENABLE_QNN` | Whether to build for Qualcomm NPU [CMakeLists.txt:88-88]() |
| `SHERPA_ONNX_ENABLE_SPACEMIT` | Whether to build for SpacemiT CPUs [CMakeLists.txt:89-89]() |

Sources:
- [CMakeLists.txt:84-89]()

### WebAssembly (WASM) Support

Sherpa-onnx supports selective WASM component builds toggled via specific flags [CMakeLists.txt:67-76]():

| Flag | Description |
|---|---|
| `SHERPA_ONNX_ENABLE_WASM` | Whether to enable WASM [CMakeLists.txt:67-67]() |
| `SHERPA_ONNX_ENABLE_WASM_SPEAKER_DIARIZATION` | Whether to enable WASM for speaker diarization [CMakeLists.txt:68-68]() |
| `SHERPA_ONNX_ENABLE_WASM_TTS` | Whether to enable WASM for TTS [CMakeLists.txt:69-69]() |
| `SHERPA_ONNX_ENABLE_WASM_ASR` | Whether to enable WASM for ASR [CMakeLists.txt:70-70]() |
| `SHERPA_ONNX_ENABLE_WASM_KWS` | Whether to enable WASM for KWS [CMakeLists.txt:71-71]() |
| `SHERPA_ONNX_ENABLE_WASM_VAD` | Whether to enable WASM for VAD [CMakeLists.txt:72-72]() |
| `SHERPA_ONNX_ENABLE_WASM_VAD_ASR` | Whether to enable WASM for VAD+ASR [CMakeLists.txt:73-73]() |
| `SHERPA_ONNX_ENABLE_WASM_NODEJS` | Whether to enable WASM for NodeJS [CMakeLists.txt:74-74]() |
| `SHERPA_ONNX_ENABLE_WASM_WEB` | Whether to enable WASM for Web browser [CMakeLists.txt:75-75]() |
| `SHERPA_ONNX_ENABLE_WASM_SPEECH_ENHANCEMENT` | Whether to enable WASM for speech enhancement [CMakeLists.txt:76-76]() |

Sources:
- [CMakeLists.txt:67-76]()

---

## Compilation Workflow

### Typical Linux/macOS Build

```bash
mkdir build
cd build
cmake -DCMAKE_BUILD_TYPE=Release ..
make -j
```

- Built executables are placed in `build/bin/` [CMakeLists.txt:144-144]()
- Built libraries are placed in `build/lib/` [CMakeLists.txt:142-142]()

Sources:
- [CMakeLists.txt:142-144]()

### Windows Build (MSVC)

Special care is taken to manage the C Runtime (CRT) via `CMAKE_MSVC_RUNTIME_LIBRARY` [CMakeLists.txt:98-140]():

- Default uses **Static CRT (/MT)** (controlled by `SHERPA_ONNX_USE_STATIC_CRT` option) [CMakeLists.txt:95-95]()
- To switch to **Dynamic CRT (/MD)**, specify `-DSHERPA_ONNX_USE_STATIC_CRT=OFF` in CMake [CMakeLists.txt:95-95]()

Sources:
- [CMakeLists.txt:95-140]()

---

## Running CLI Binaries and Execution Flow

After compilation, the `bin/` directory contains CLI executables [CMakeLists.txt:144-144]().

### Execution Data Flow

1. **Option Parsing**: Command-line flags are read to populate configuration structures.
2. **Recognizer Initialization**: Model implementations are instantiated using the parsed configuration.
3. **Stream Creation & Processing**: Audio waveforms are processed via streams and fed into decoders.

### Example CLI Execution

```bash
./bin/sherpa-onnx \
  --tokens=/path/to/tokens.txt \
  --encoder=/path/to/encoder.onnx \
  --decoder=/path/to/decoder.onnx \
  --joiner=/path/to/joiner.onnx \
  --provider=cpu \
  --num-threads=2 \
  /path/to/foo.wav
```

Sources:
- [CMakeLists.txt:144-144]()

---

## Architecture Diagrams

Mapping CMake Options to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TTSFlag["TTS Feature Flag"]
        RKNNFlag["RKNN Hardware Flag"]
        AscendFlag["Ascend NPU Flag"]
    end

    subgraph "CodeEntitySpace"
        TTSCore["OfflineTts Subsystem"]
        RknnModel["OfflineSenseVoiceModelRknn"]
        AscendModel["OfflineSenseVoiceModelAscend"]
    end

    TTSFlag -->|"SHERPA_ONNX_ENABLE_TTS"| TTSCore
    RKNNFlag -->|"SHERPA_ONNX_ENABLE_RKNN"| RknnModel
    AscendFlag -->|"SHERPA_ONNX_ENABLE_ASCEND_NPU"| AscendModel
```

Sources:
- [CMakeLists.txt:78-89]()

Recognizer Initialization Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserConfig["User Configuration"]
    end

    subgraph "CodeEntitySpace"
        Impl["OfflineRecognizerImpl::Create"]
        Config["OfflineRecognizerConfig"]
        RknnImpl["OfflineRecognizerSenseVoiceTplImpl"]
        AscendImpl["OfflineRecognizerZipformerCtcAscendImpl"]
    end

    UserConfig -->|"Passes"| Config
    Config -->|"Evaluates provider"| Impl
    Impl -->|"rknn provider"| RknnImpl
    Impl -->|"ascend provider"| AscendImpl
```

Sources:
- [CMakeLists.txt:84-89]()

---

## Platform-Specific Build Guides

| Platform | Notes | Reference Files |
|---|---|---|
| **Android** | Requires Android NDK. JNI is auto-enabled if Android ABI is detected. Supports static and dynamic linking. | `build-android-arm64-v8a.sh` [build-android-arm64-v8a.sh:1-181]() |
| **iOS/macOS** | Uses `CMAKE_OSX_DEPLOYMENT_TARGET` (default 10.14) [CMakeLists.txt:28-28](). Packaged via XCFramework. | `flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec` [flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec:1-33]() |
| **WebAssembly** | Enabled via `SHERPA_ONNX_ENABLE_WASM` and subsystem flags [CMakeLists.txt:67-76](). | [CMakeLists.txt:67-76]() |
| **Flutter** | Integrated via Dart FFI and platform-specific pubspec packages [flutter/sherpa_onnx/pubspec.yaml:1-80](). | `flutter/sherpa_onnx/pubspec.yaml` [flutter/sherpa_onnx/pubspec.yaml:1-80]() |

Sources:
- [CMakeLists.txt:28-28]()
- [CMakeLists.txt:67-76]()
- [build-android-arm64-v8a.sh:1-181]()
- [flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec:1-33]()
- [flutter/sherpa_onnx/pubspec.yaml:1-80]()

---

# Page: Supported Features and Model Zoo

# Supported Features and Model Zoo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-offline-whisper.sh](.github/scripts/test-offline-whisper.sh)
- [.github/workflows/export-whisper-to-onnx.yaml](.github/workflows/export-whisper-to-onnx.yaml)
- [.github/workflows/wasm-simd-hf-space-vad-asr.yaml](.github/workflows/wasm-simd-hf-space-vad-asr.yaml)
- [README.md](README.md)
- [nodejs-examples/test-offline-dolphin-ctc.js](nodejs-examples/test-offline-dolphin-ctc.js)
- [scripts/wasm/generate-vad-asr.py](scripts/wasm/generate-vad-asr.py)
- [scripts/wasm/run-vad-asr.sh.in](scripts/wasm/run-vad-asr.sh.in)
- [scripts/whisper/export-onnx.py](scripts/whisper/export-onnx.py)
- [scripts/whisper/test.py](scripts/whisper/test.py)
- [sherpa-onnx/csrc/offline-model-config.cc](sherpa-onnx/csrc/offline-model-config.cc)
- [sherpa-onnx/csrc/offline-model-config.h](sherpa-onnx/csrc/offline-model-config.h)
- [sherpa-onnx/csrc/offline-recognizer-impl.cc](sherpa-onnx/csrc/offline-recognizer-impl.cc)
- [sherpa-onnx/csrc/offline-recognizer-impl.h](sherpa-onnx/csrc/offline-recognizer-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-paraformer-impl.h](sherpa-onnx/csrc/offline-recognizer-paraformer-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-sense-voice-impl.h](sherpa-onnx/csrc/offline-recognizer-sense-voice-impl.h)
- [sherpa-onnx/csrc/offline-recognizer.cc](sherpa-onnx/csrc/offline-recognizer.cc)
- [sherpa-onnx/csrc/offline-recognizer.h](sherpa-onnx/csrc/offline-recognizer.h)
- [sherpa-onnx/csrc/offline-transducer-model-config.cc](sherpa-onnx/csrc/offline-transducer-model-config.cc)
- [sherpa-onnx/csrc/offline-transducer-model-config.h](sherpa-onnx/csrc/offline-transducer-model-config.h)
- [sherpa-onnx/csrc/offline-whisper-model-config.cc](sherpa-onnx/csrc/offline-whisper-model-config.cc)
- [sherpa-onnx/csrc/qnn/offline-zipformer-transducer-model-qnn.h](sherpa-onnx/csrc/qnn/offline-zipformer-transducer-model-qnn.h)
- [sherpa-onnx/python/csrc/offline-model-config.cc](sherpa-onnx/python/csrc/offline-model-config.cc)
- [sherpa-onnx/python/csrc/offline-recognizer.cc](sherpa-onnx/python/csrc/offline-recognizer.cc)
- [sherpa-onnx/python/csrc/offline-whisper-model-config.cc](sherpa-onnx/python/csrc/offline-whisper-model-config.cc)
- [wasm/asr/app-asr.js](wasm/asr/app-asr.js)
- [wasm/vad-asr/app-vad-asr.js](wasm/vad-asr/app-vad-asr.js)
- [wasm/vad/app-vad.js](wasm/vad/app-vad.js)

</details>



This page catalogs all speech and audio processing tasks supported locally by `sherpa-onnx` [README.md:97-112](). It outlines the underlying model architectures for each task, details their integration into the ONNX Runtime-backed C++ execution core [sherpa-onnx/csrc/offline-recognizer-impl.cc:81-181](), and documents how pre-trained models are acquired, exported, and packaged.

---

## Automatic Speech Recognition (ASR)

`sherpa-onnx` provides unified inference wrappers for both **streaming** (online) and **offline** (non-streaming) ASR tasks [README.md:101]().

### Offline ASR Architectures

The `OfflineRecognizer` dispatcher instantiates specific model implementation classes based on the provided configuration [wasm/vad-asr/app-vad-asr.js:72-135]() and feature extractors `OfflineStream` [sherpa-onnx/csrc/offline-recognizer-paraformer-impl.h:126-128]().

| Architecture | Description | Key Classes / Files |
|---|---|---|
| **Transducer** | End-to-end RNN-T and Zipformer transducer models supporting greedy search and modified beam search decoding. | `OfflineTransducerModel` <br/> `OfflineRecognizerTransducerImpl` [sherpa-onnx/csrc/offline-recognizer-impl.cc:42]() |
| **Paraformer** | Non-autoregressive end-to-end Transformer models from FunASR with NPU execution provider support. | `OfflineParaformerModel` <br/> `OfflineRecognizerParaformerTplImpl` [sherpa-onnx/csrc/offline-recognizer-impl.cc:38]() |
| **Whisper** | OpenAI Whisper models (`tiny` to `large-v3`, `turbo`, and `distil-whisper`) supporting multilingual transcription and translation. Uses specialized feature extraction and dual-session execution. | `OfflineWhisperModel` <br/> `OfflineRecognizerWhisperTplImpl` [sherpa-onnx/csrc/offline-recognizer-impl.cc:44]() |
| **SenseVoice** | Multilingual ASR integrating emotion and event detection [README.md:106-107](). | `OfflineSenseVoiceModel` <br/> `OfflineRecognizerSenseVoiceTplImpl` [sherpa-onnx/csrc/offline-recognizer-impl.cc:40]() |
| **CTC-based Models** | CTC models including WeNet, NeMo CTC, and TeleSpeech [wasm/vad-asr/app-vad-asr.js:107-108](). | `OfflineCtcModel` <br/> `OfflineRecognizerCtcImpl` [sherpa-onnx/csrc/offline-recognizer-impl.cc:32]() |
| **Moonshine** | Low-latency non-streaming ASR models (v1 and v2 variants with cached/uncached decoders or merged decoders) [wasm/vad-asr/app-vad-asr.js:109-122](). | `OfflineMoonshineModel` <br/> `OfflineRecognizerMoonshineImpl` [sherpa-onnx/csrc/offline-recognizer-impl.cc:35]() |
| **Qwen3-ASR** | Alibaba’s large-scale ASR models supporting hotwords and prompt templates. | `OfflineQwen3ASRModelConfig` <br/> `OfflineRecognizerQwen3ASRImpl` [sherpa-onnx/csrc/offline-recognizer-impl.cc:39]() |
| **FunASR Nano** | Compact models using adaptor modules and prompt parsing for resource-constrained environments. | `OfflineFunASRNanoModel` <br/> `OfflineRecognizerFunASRNanoImpl` [sherpa-onnx/csrc/offline-recognizer-impl.cc:34]() |

Sources:
- [README.md:97-112]()
- [wasm/vad-asr/app-vad-asr.js:72-135]()
- [sherpa-onnx/csrc/offline-recognizer-impl.cc:30-46]()
- [sherpa-onnx/csrc/offline-recognizer-paraformer-impl.h:126-128]()

### Streaming ASR Architectures

Online ASR is handled by `OnlineRecognizer`, which accepts audio chunks incrementally via stream objects (`OnlineStream`) to perform decoding on streaming feature frames (`GetFrames`). Supported architectures include streaming Zipformer Transducer, NeMo Unified Streaming, and transducer variants [README.md:101]().

Sources:
- [README.md:101]()

### ASR Offline Recognizer Implementation Mapping

Title: "ASR Offline Recognizer Implementation Mapping"
```mermaid
graph TD
    Config["OfflineRecognizerConfig"] --> Factory["OfflineRecognizerImpl::Create"]
    Factory -->|"whisper.encoder"| WhImpl["OfflineRecognizerWhisperTplImpl"]
    Factory -->|"sense_voice.model"| SvImpl["OfflineRecognizerSenseVoiceTplImpl"]
    Factory -->|"transducer.encoder"| TrImpl["OfflineRecognizerTransducerImpl"]
    Factory -->|"paraformer.model"| PaImpl["OfflineRecognizerParaformerTplImpl"]
    Factory -->|"moonshine.encoder"| MsImpl["OfflineRecognizerMoonshineImpl"]
    WhImpl --> WhModel["OfflineWhisperModel"]
    SvImpl --> SvModel["OfflineSenseVoiceModel"]
    TrImpl --> TrModel["OfflineTransducerModel"]
    PaImpl --> PaModel["OfflineParaformerModel"]
    MsImpl --> MsModel["OfflineMoonshineModel"]
```
Sources:
- [sherpa-onnx/csrc/offline-recognizer-impl.cc:81-181]()
- [wasm/vad-asr/app-vad-asr.js:72-135]()

---

## Text-to-Speech (TTS)

The offline TTS engine exposes the `OfflineTts` interface, supporting multiple model backends [README.md:9-12]():
- **VITS / Piper:** Fast CPU-optimized vocoders and neural synthesis architectures.
- **Matcha-TTS:** Flow-matching based high-quality mel-spectrogram synthesis.
- **Kokoro / Kitten:** Compact multi-speaker neural TTS architectures loading speaker style embeddings from binary tensors (`voices.bin`) and running via inference pipelines.
- **ZipVoice / Supertonic / Inflect / PocketTTS:** Specialized autoregressive and non-autoregressive synthesis engines.

Sources:
- [README.md:9-12]()

---

## Voice Activity Detection (VAD) and Audio Utilities

The VAD subsystem processes audio frames to detect speech boundaries via `Vad` wrappers and circular buffers [wasm/vad-asr/app-vad-asr.js:180-192]() using:
- **Silero VAD:** Neural network model (`SileroVadModel`) [wasm/vad-asr/app-vad-asr.js:185-186]().
- **Ten VAD:** Alternative high-efficiency VAD model (`TenVadModel`) [README.md:108]().

Sources:
- [README.md:108]()
- [wasm/vad-asr/app-vad-asr.js:180-192]()

---

## Speaker Processing: Diarization, Identification, and Audio Tagging

- **Speaker Identification & Verification:** Speaker embeddings are extracted using WeSpeaker and NeMo models managed by `SpeakerEmbeddingExtractor` [README.md:13-15]().
- **Speaker Diarization:** Uses Pyannote-derived segmentation coupled with clustering algorithms [README.md:13-15]().
- **Audio Tagging:** Classifies environmental and acoustic audio events using CED or Zipformer-based tagging models (`AudioTagging`) [README.md:17-20]().

Sources:
- [README.md:13-20]()

---

## Additional Tasks (KWS, Punctuation, Enhancement, Separation, Spoken Language ID, Diacritization)

- **Keyword Spotting (KWS):** Real-time keyword detection executed through online recognition pipelines [README.md:21-24]().
- **Punctuation Restoration:** Recovers punctuation marks and capitalization using offline/online neural models (`OfflinePunctuation`) [README.md:21-24]().
- **Speech Enhancement & Denoising:** Suppresses background noise using models like `GTCRN`, `DPDFNet`, and `VoxLock` [README.md:21-24]().
- **Source Separation:** Deconstructs audio into vocals and instrumental tracks using `Spleeter` or `UVR` architectures (`OfflineSourceSeparation`) [README.md:9-12]().
- **Spoken Language ID (SLID):** Detects spoken languages using Whisper encoder components or dedicated language identification models (`SpokenLanguageIdentification`) [README.md:17-20]().
- **Diacritization:** Restores diacritic marks for Arabic text (`OfflineCattModel`) [README.md:21-24]().

Sources:
- [README.md:9-24]()

---

## Model Acquisition, Export, and Packaging

Pre-trained ONNX models are hosted on GitHub Releases and Hugging Face spaces (`csukuangfj`, `k2-fsa`) [README.md:142-156](). Export scripts in the repository convert native PyTorch checkpoints into ONNX graphs with embedded metadata (`add_meta_data`) and dynamic quantization (`quantize_dynamic`) [scripts/whisper/export-onnx.py:24-88]().

Sources:
- [README.md:142-156]()
- [scripts/whisper/export-onnx.py:24-88]()

---

## Feature-to-Code Mapping Diagrams

### Diagram 1: ASR and TTS Subsystem Mapping

Title: "ASR and TTS Subsystem Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        T1["OpenAI Whisper"]
        T2["SenseVoice"]
        T3["Text-to-Speech VITS"]
    end

    subgraph "CodeEntitySpace"
        C1["OfflineWhisperModel"]
        C2["OfflineSenseVoiceModel"]
        C3["OfflineTts"]
        C4["OfflineRecognizerWhisperTplImpl"]
        C5["OfflineRecognizerSenseVoiceTplImpl"]
    end

    T1 --> C1
    T1 --> C4
    T2 --> C2
    T2 --> C5
    T3 --> C3
```
Sources:
- [sherpa-onnx/csrc/offline-recognizer-impl.cc:40-44]()
- [wasm/vad-asr/app-vad-asr.js:72-135]()

### Diagram 2: VAD, Speaker, and Audio Processing Mapping

Title: "VAD Speaker and Audio Processing Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["Silero VAD"]
        N2["Speaker Embedding"]
        N3["Audio Tagging"]
        N4["Source Separation"]
    end

    subgraph "CodeEntitySpace"
        E1["SileroVadModel"]
        E2["SpeakerEmbeddingExtractor"]
        E3["AudioTagging"]
        E4["OfflineSourceSeparation"]
    end

    N1 --> E1
    N2 --> E2
    N3 --> E3
    N4 --> E4
```
Sources:
- [README.md:108-112]()
- [wasm/vad-asr/app-vad-asr.js:180-192]()

---

# Page: Core C++ Architecture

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

# Page: Automatic Speech Recognition (ASR) Engine

# Automatic Speech Recognition (ASR) Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c-api-examples/nemo-parakeet-c-api.c](c-api-examples/nemo-parakeet-c-api.c)
- [c-api-examples/qwen3-asr-c-api.c](c-api-examples/qwen3-asr-c-api.c)
- [cxx-api-examples/qwen3-asr-cxx-api.cc](cxx-api-examples/qwen3-asr-cxx-api.cc)
- [python-api-examples/offline-nemo-parakeet-decode-file.py](python-api-examples/offline-nemo-parakeet-decode-file.py)
- [python-api-examples/offline-qwen3-asr-decode-files.py](python-api-examples/offline-qwen3-asr-decode-files.py)
- [scripts/nemo/parakeet-unified-en-0.6b/buffered_streaming_helpers.py](scripts/nemo/parakeet-unified-en-0.6b/buffered_streaming_helpers.py)
- [scripts/nemo/parakeet-unified-en-0.6b/test_buffered_streaming_helpers.py](scripts/nemo/parakeet-unified-en-0.6b/test_buffered_streaming_helpers.py)
- [scripts/nemo/parakeet-unified-en-0.6b/test_onnx_streaming.py](scripts/nemo/parakeet-unified-en-0.6b/test_onnx_streaming.py)
- [sherpa-onnx/c-api/docs/offline-asr.dox](sherpa-onnx/c-api/docs/offline-asr.dox)
- [sherpa-onnx/csrc/funasr-nano-tokenizer.cc](sherpa-onnx/csrc/funasr-nano-tokenizer.cc)
- [sherpa-onnx/csrc/funasr-nano-tokenizer.h](sherpa-onnx/csrc/funasr-nano-tokenizer.h)
- [sherpa-onnx/csrc/hifigan-vocoder.cc](sherpa-onnx/csrc/hifigan-vocoder.cc)
- [sherpa-onnx/csrc/hypothesis.cc](sherpa-onnx/csrc/hypothesis.cc)
- [sherpa-onnx/csrc/hypothesis.h](sherpa-onnx/csrc/hypothesis.h)
- [sherpa-onnx/csrc/math-test.cc](sherpa-onnx/csrc/math-test.cc)
- [sherpa-onnx/csrc/math.cc](sherpa-onnx/csrc/math.cc)
- [sherpa-onnx/csrc/math.h](sherpa-onnx/csrc/math.h)
- [sherpa-onnx/csrc/offline-fire-red-asr-decoder.h](sherpa-onnx/csrc/offline-fire-red-asr-decoder.h)
- [sherpa-onnx/csrc/offline-fire-red-asr-greedy-search-decoder.cc](sherpa-onnx/csrc/offline-fire-red-asr-greedy-search-decoder.cc)
- [sherpa-onnx/csrc/offline-fire-red-asr-greedy-search-decoder.h](sherpa-onnx/csrc/offline-fire-red-asr-greedy-search-decoder.h)
- [sherpa-onnx/csrc/offline-fire-red-asr-model-config.cc](sherpa-onnx/csrc/offline-fire-red-asr-model-config.cc)
- [sherpa-onnx/csrc/offline-fire-red-asr-model-config.h](sherpa-onnx/csrc/offline-fire-red-asr-model-config.h)
- [sherpa-onnx/csrc/offline-fire-red-asr-model.cc](sherpa-onnx/csrc/offline-fire-red-asr-model.cc)
- [sherpa-onnx/csrc/offline-fire-red-asr-model.h](sherpa-onnx/csrc/offline-fire-red-asr-model.h)
- [sherpa-onnx/csrc/offline-model-config.cc](sherpa-onnx/csrc/offline-model-config.cc)
- [sherpa-onnx/csrc/offline-model-config.h](sherpa-onnx/csrc/offline-model-config.h)
- [sherpa-onnx/csrc/offline-qwen3-asr-model.cc](sherpa-onnx/csrc/offline-qwen3-asr-model.cc)
- [sherpa-onnx/csrc/offline-recognizer-ctc-impl-test.cc](sherpa-onnx/csrc/offline-recognizer-ctc-impl-test.cc)
- [sherpa-onnx/csrc/offline-recognizer-ctc-impl.h](sherpa-onnx/csrc/offline-recognizer-ctc-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-fire-red-asr-impl.h](sherpa-onnx/csrc/offline-recognizer-fire-red-asr-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-funasr-nano-impl-test.cc](sherpa-onnx/csrc/offline-recognizer-funasr-nano-impl-test.cc)
- [sherpa-onnx/csrc/offline-recognizer-funasr-nano-impl.cc](sherpa-onnx/csrc/offline-recognizer-funasr-nano-impl.cc)
- [sherpa-onnx/csrc/offline-recognizer-funasr-nano-impl.h](sherpa-onnx/csrc/offline-recognizer-funasr-nano-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-impl.cc](sherpa-onnx/csrc/offline-recognizer-impl.cc)
- [sherpa-onnx/csrc/offline-recognizer-impl.h](sherpa-onnx/csrc/offline-recognizer-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-paraformer-impl.h](sherpa-onnx/csrc/offline-recognizer-paraformer-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-qwen3-asr-impl-test.cc](sherpa-onnx/csrc/offline-recognizer-qwen3-asr-impl-test.cc)
- [sherpa-onnx/csrc/offline-recognizer-qwen3-asr-impl.cc](sherpa-onnx/csrc/offline-recognizer-qwen3-asr-impl.cc)
- [sherpa-onnx/csrc/offline-recognizer-qwen3-asr-impl.h](sherpa-onnx/csrc/offline-recognizer-qwen3-asr-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-sense-voice-impl.h](sherpa-onnx/csrc/offline-recognizer-sense-voice-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-shared-rng-test.cc](sherpa-onnx/csrc/offline-recognizer-shared-rng-test.cc)
- [sherpa-onnx/csrc/offline-recognizer-transducer-impl-test.cc](sherpa-onnx/csrc/offline-recognizer-transducer-impl-test.cc)
- [sherpa-onnx/csrc/offline-recognizer-transducer-impl.h](sherpa-onnx/csrc/offline-recognizer-transducer-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-transducer-nemo-impl.h](sherpa-onnx/csrc/offline-recognizer-transducer-nemo-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-whisper-impl.h](sherpa-onnx/csrc/offline-recognizer-whisper-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-whisper-tpl-impl.h](sherpa-onnx/csrc/offline-recognizer-whisper-tpl-impl.h)
- [sherpa-onnx/csrc/offline-recognizer.cc](sherpa-onnx/csrc/offline-recognizer.cc)
- [sherpa-onnx/csrc/offline-recognizer.h](sherpa-onnx/csrc/offline-recognizer.h)
- [sherpa-onnx/csrc/offline-stream.cc](sherpa-onnx/csrc/offline-stream.cc)
- [sherpa-onnx/csrc/offline-stream.h](sherpa-onnx/csrc/offline-stream.h)
- [sherpa-onnx/csrc/offline-transducer-decoder.h](sherpa-onnx/csrc/offline-transducer-decoder.h)
- [sherpa-onnx/csrc/offline-transducer-greedy-search-decoder.cc](sherpa-onnx/csrc/offline-transducer-greedy-search-decoder.cc)
- [sherpa-onnx/csrc/offline-transducer-greedy-search-decoder.h](sherpa-onnx/csrc/offline-transducer-greedy-search-decoder.h)
- [sherpa-onnx/csrc/offline-transducer-greedy-search-nemo-decoder.cc](sherpa-onnx/csrc/offline-transducer-greedy-search-nemo-decoder.cc)
- [sherpa-onnx/csrc/offline-transducer-greedy-search-nemo-decoder.h](sherpa-onnx/csrc/offline-transducer-greedy-search-nemo-decoder.h)
- [sherpa-onnx/csrc/offline-transducer-model-config.cc](sherpa-onnx/csrc/offline-transducer-model-config.cc)
- [sherpa-onnx/csrc/offline-transducer-model-config.h](sherpa-onnx/csrc/offline-transducer-model-config.h)
- [sherpa-onnx/csrc/offline-transducer-model.cc](sherpa-onnx/csrc/offline-transducer-model.cc)
- [sherpa-onnx/csrc/offline-transducer-modified-beam-search-decoder.cc](sherpa-onnx/csrc/offline-transducer-modified-beam-search-decoder.cc)
- [sherpa-onnx/csrc/offline-transducer-modified-beam-search-decoder.h](sherpa-onnx/csrc/offline-transducer-modified-beam-search-decoder.h)
- [sherpa-onnx/csrc/offline-transducer-nemo-model.cc](sherpa-onnx/csrc/offline-transducer-nemo-model.cc)
- [sherpa-onnx/csrc/offline-transducer-nemo-model.h](sherpa-onnx/csrc/offline-transducer-nemo-model.h)
- [sherpa-onnx/csrc/offline-whisper-decoder.h](sherpa-onnx/csrc/offline-whisper-decoder.h)
- [sherpa-onnx/csrc/offline-whisper-greedy-search-decoder.cc](sherpa-onnx/csrc/offline-whisper-greedy-search-decoder.cc)
- [sherpa-onnx/csrc/offline-whisper-greedy-search-decoder.h](sherpa-onnx/csrc/offline-whisper-greedy-search-decoder.h)
- [sherpa-onnx/csrc/offline-whisper-language-candidates-test.cc](sherpa-onnx/csrc/offline-whisper-language-candidates-test.cc)
- [sherpa-onnx/csrc/offline-whisper-language-candidates.h](sherpa-onnx/csrc/offline-whisper-language-candidates.h)
- [sherpa-onnx/csrc/offline-whisper-model-config.h](sherpa-onnx/csrc/offline-whisper-model-config.h)
- [sherpa-onnx/csrc/offline-whisper-model.cc](sherpa-onnx/csrc/offline-whisper-model.cc)
- [sherpa-onnx/csrc/offline-whisper-model.h](sherpa-onnx/csrc/offline-whisper-model.h)
- [sherpa-onnx/csrc/online-model-config.cc](sherpa-onnx/csrc/online-model-config.cc)
- [sherpa-onnx/csrc/online-model-config.h](sherpa-onnx/csrc/online-model-config.h)
- [sherpa-onnx/csrc/online-recognizer-ctc-impl.h](sherpa-onnx/csrc/online-recognizer-ctc-impl.h)
- [sherpa-onnx/csrc/online-recognizer-impl.cc](sherpa-onnx/csrc/online-recognizer-impl.cc)
- [sherpa-onnx/csrc/online-recognizer-impl.h](sherpa-onnx/csrc/online-recognizer-impl.h)
- [sherpa-onnx/csrc/online-recognizer-transducer-impl-test.cc](sherpa-onnx/csrc/online-recognizer-transducer-impl-test.cc)
- [sherpa-onnx/csrc/online-recognizer-transducer-impl.h](sherpa-onnx/csrc/online-recognizer-transducer-impl.h)
- [sherpa-onnx/csrc/online-recognizer-transducer-nemo-impl.h](sherpa-onnx/csrc/online-recognizer-transducer-nemo-impl.h)
- [sherpa-onnx/csrc/online-recognizer-transducer-nemo-parakeet-unified-impl.h](sherpa-onnx/csrc/online-recognizer-transducer-nemo-parakeet-unified-impl.h)
- [sherpa-onnx/csrc/online-recognizer.cc](sherpa-onnx/csrc/online-recognizer.cc)
- [sherpa-onnx/csrc/online-recognizer.h](sherpa-onnx/csrc/online-recognizer.h)
- [sherpa-onnx/csrc/online-transducer-decoder.h](sherpa-onnx/csrc/online-transducer-decoder.h)
- [sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc](sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-greedy-search-decoder.h](sherpa-onnx/csrc/online-transducer-greedy-search-decoder.h)
- [sherpa-onnx/csrc/online-transducer-greedy-search-nemo-decoder.cc](sherpa-onnx/csrc/online-transducer-greedy-search-nemo-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-greedy-search-nemo-parakeet-unified-decoder.cc](sherpa-onnx/csrc/online-transducer-greedy-search-nemo-parakeet-unified-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.cc](sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.h](sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.h)
- [sherpa-onnx/csrc/online-transducer-nemo-model.cc](sherpa-onnx/csrc/online-transducer-nemo-model.cc)
- [sherpa-onnx/csrc/online-transducer-nemo-model.h](sherpa-onnx/csrc/online-transducer-nemo-model.h)
- [sherpa-onnx/csrc/online-websocket-server-impl.cc](sherpa-onnx/csrc/online-websocket-server-impl.cc)
- [sherpa-onnx/csrc/online-websocket-server-impl.h](sherpa-onnx/csrc/online-websocket-server-impl.h)
- [sherpa-onnx/csrc/qnn/offline-zipformer-transducer-model-qnn.h](sherpa-onnx/csrc/qnn/offline-zipformer-transducer-model-qnn.h)
- [sherpa-onnx/csrc/qwen-asr-tokenizer.cc](sherpa-onnx/csrc/qwen-asr-tokenizer.cc)
- [sherpa-onnx/csrc/qwen-asr-tokenizer.h](sherpa-onnx/csrc/qwen-asr-tokenizer.h)
- [sherpa-onnx/csrc/spoken-language-identification-whisper-impl.h](sherpa-onnx/csrc/spoken-language-identification-whisper-impl.h)
- [sherpa-onnx/python/csrc/features.cc](sherpa-onnx/python/csrc/features.cc)
- [sherpa-onnx/python/csrc/offline-model-config.cc](sherpa-onnx/python/csrc/offline-model-config.cc)
- [sherpa-onnx/python/csrc/offline-recognizer.cc](sherpa-onnx/python/csrc/offline-recognizer.cc)
- [sherpa-onnx/python/csrc/offline-stream.cc](sherpa-onnx/python/csrc/offline-stream.cc)
- [sherpa-onnx/python/csrc/online-model-config.cc](sherpa-onnx/python/csrc/online-model-config.cc)
- [sherpa-onnx/python/csrc/online-recognizer.cc](sherpa-onnx/python/csrc/online-recognizer.cc)
- [sherpa-onnx/python/csrc/online-stream.cc](sherpa-onnx/python/csrc/online-stream.cc)
- [sherpa-onnx/python/sherpa_onnx/offline_recognizer.py](sherpa-onnx/python/sherpa_onnx/offline_recognizer.py)
- [sherpa-onnx/python/sherpa_onnx/online_recognizer.py](sherpa-onnx/python/sherpa_onnx/online_recognizer.py)

</details>



The Automatic Speech Recognition (ASR) engine in `sherpa-onnx` provides a robust, extensible, and efficient C++ implementation for both streaming (online) and batch (offline) speech recognition [sherpa-onnx/csrc/online-recognizer.h:174-229](), [sherpa-onnx/csrc/offline-recognizer.h:40-45](). Its primary purpose is to encapsulate a wide variety of neural network model architectures, decoding algorithms, and complex audio input preprocessing pipelines behind a clean, unified C++ API and supporting multi-language bindings.

## Core Recognizer Architecture

The ASR engine is architected around two primary class hierarchies designed to meet different use cases:

-   **`OnlineRecognizer`**: Supports streaming speech recognition with minimal latency [sherpa-onnx/csrc/online-recognizer.h:174-229]().
-   **`OfflineRecognizer`**: Supports offline (non-streaming) speech recognition on complete utterances [sherpa-onnx/csrc/offline-recognizer.h:40-45]().

Both recognizers employ factory methods (`OnlineRecognizerImpl::Create` and `OfflineRecognizerImpl::Create`) that instantiate specific implementations (`Impl` classes) based on model configurations, hardware backends, and decoding algorithms [sherpa-onnx/csrc/online-recognizer-impl.cc:61-146](), [sherpa-onnx/csrc/offline-recognizer-impl.cc:81-181]().

Title: "ASR Engine Class Hierarchy and Data Structures"
```mermaid
graph TD
    subgraph "PublicAPI"
        OR["OnlineRecognizer"]
        OFR["OfflineRecognizer"]
    end

    subgraph "ImplementationLayer"
        OR_Impl["OnlineRecognizerImpl"]
        OFR_Impl["OfflineRecognizerImpl"]

        OR_Trans["OnlineRecognizerTransducerImpl"]
        OR_CTC["OnlineRecognizerCtcImpl"]

        OFR_Trans["OfflineRecognizerTransducerImpl"]
        OFR_CTC["OfflineRecognizerCtcImpl"]
        OFR_Whisper["OfflineRecognizerWhisperImpl"]
        OFR_Para["OfflineRecognizerParaformerImpl"]
        OFR_Qwen["OfflineRecognizerQwen3AsrImpl"]
        OFR_SenseVoice["OfflineRecognizerSenseVoiceImpl"]
    end

    subgraph "DecodingAndFeatureEngines"
        FE["FeatureExtractor"]
        OS["OnlineStream"]
        OFS["OfflineStream"]
        OTD["OnlineTransducerDecoder"]
        ST["SymbolTable"]
    end

    OR --> OR_Impl
    OFR --> OFR_Impl

    OR_Impl --> OR_Trans
    OR_Impl --> OR_CTC

    OFR_Impl --> OFR_Trans
    OFR_Impl --> OFR_CTC
    OFR_Impl --> OFR_Whisper
    OFR_Impl --> OFR_Para
    OFR_Impl --> OFR_Qwen
    OFR_Impl --> OFR_SenseVoice

    OR_Trans --> OTD
    OR_Impl --> OS
    OFS --> OFS
    OFR_Impl --> OFS

    OS --> FE
    OFS --> FE
    OTD --> ST
```

Sources:
[sherpa-onnx/csrc/online-recognizer.h:174-229](),
[sherpa-onnx/csrc/online-recognizer-transducer-impl.h:98-148](),
[sherpa-onnx/csrc/offline-recognizer.h:40-45](),
[sherpa-onnx/csrc/offline-recognizer-impl.cc:81-181]()

---

## The Stream Lifecycle

Both online and offline recognizers operate on stream objects (`OnlineStream` or `OfflineStream`). These streams encapsulate feature extraction buffers, neural network states, and decoding histories.

The typical lifecycle for an ASR stream is:

1.  **`CreateStream()`**: The recognizer creates a new stream object, binding feature extraction and decoding contexts [sherpa-onnx/csrc/online-recognizer.h:184-195]().
2.  **`AcceptWaveform(sample_rate, samples)`**: Pushes raw audio samples into the stream. The implementation handles resampling transparently if needed [sherpa-onnx/csrc/offline-stream.cc:136-182]().
3.  **`IsReady(stream)`**: Returns true if sufficient frames are buffered for decoding, considering the model's required frame chunk size or subsampling [sherpa-onnx/csrc/online-recognizer-ctc-impl.h:116-119]().
4.  **`DecodeStream(stream)`**: Performs neural network inference and decoding for the buffered frames, updating hypotheses and internal decoder states [sherpa-onnx/csrc/online-recognizer.h:204-207]().
5.  **`GetResult(stream)`**: Retrieves the intermediate decoding result including tokens, transcript text, timestamps, and confidence scores [sherpa-onnx/csrc/online-recognizer.h:215-216]().
6.  **`InputFinished()` / `Reset()`**: For online streams, input can be marked finished to signal end of audio. `Reset()` clears states after endpoint detection [sherpa-onnx/csrc/online-recognizer.h:129-132]().

Title: "Audio Processing Lifecycle in OnlineRecognizer"
```mermaid
sequenceDiagram
    participant App as "ApplicationCode"
    participant R as "OnlineRecognizer"
    participant S as "OnlineStream"
    participant FE as "FeatureExtractor"
    participant M as "OnlineTransducerModel"
    participant D as "OnlineTransducerGreedySearchDecoder"

    App->>R: CreateStream()
    R->>S: Instantiate OnlineStream
    loop Feeding Audio
        App->>S: AcceptWaveform(sample_rate, waveform)
        S->>FE: AcceptWaveform()
        FE-->>S: ExtractedFeatures
    end
    App->>S: InputFinished()
    loop Decoding Loop
        App->>R: IsReady(stream)
        alt Ready
            App->>R: DecodeStream(stream)
            R->>M: Forward(features)
            M-->>R: encoder_out
            R->>D: Decode(encoder_out, prev_state)
            D-->>R: UpdateDecoderStates
        end
    end
    App->>R: GetResult(stream)
    R-->>App: OnlineRecognizerResult
```

Sources:
[sherpa-onnx/csrc/online-recognizer.h:184-216](),
[sherpa-onnx/csrc/offline-stream.cc:136-182](),
[sherpa-onnx/csrc/online-recognizer-transducer-impl.h:98-148]()

---

## Feature Extraction

`sherpa-onnx` uses the `kaldi-native-fbank` library for feature extraction, supporting Mel-filterbank and MFCC feature types with various configurable parameters [sherpa-onnx/csrc/offline-stream.cc:18-78]().

-   **Automatic Resampling**: If input sample rate differs from the model's configured rate, resampling is performed automatically using a `LinearResample` implementation to maintain audio consistency [sherpa-onnx/csrc/offline-stream.cc:150-181]().
-   **`OnlineStream`**: Implements incremental feature extraction with internal buffering and thread-safe access to features [sherpa-onnx/csrc/online-stream.h:18-139]().
-   **`OfflineStream`**: Supports batch processing with specialized feature extraction modes for models such as Whisper (`WhisperTag`), Moonshine, and Omnilingual ASR [sherpa-onnx/csrc/offline-stream.cc:81-135](). It manages feature computation over the entire utterance with fine-grained control over MFCC and Fbank parameters [sherpa-onnx/csrc/offline-stream.cc:27-104]().
-   **Feature Configurations**: Includes parameters like `feature_dim`, `low_freq`, `high_freq`, `dither`, `snip_edges`, `remove_dc_offset`, `window_type`, and flags like `normalize_samples` or `is_whisper` for model-specific behavior [sherpa-onnx/csrc/online-recognizer.h:100-121](), [sherpa-onnx/csrc/offline-stream.cc:27-104]().

Sources:
[sherpa-onnx/csrc/offline-stream.cc:18-181](),
[sherpa-onnx/csrc/offline-stream.h:61-94](),
[sherpa-onnx/csrc/online-recognizer.h:100-121]()

---

## Supported Model Architectures

`sherpa-onnx` supports a diverse set of ASR model architectures, mapping abstract domain tasks directly to concrete C++ implementations and file paths:

Title: "Natural Language to Code Entity Space: Supported ASR Models"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_Trans["Streaming Transducer ASR"]
        NS_Whisper["OpenAI Whisper Speech Recognition"]
        NS_Para["Paraformer Non-Autoregressive ASR"]
        NS_Sense["SenseVoice Multilingual Audio Model"]
        NS_CTC["Connectionist Temporal Classification CTC"]
    end

    subgraph "CodeEntitySpace"
        CE_Trans["OnlineRecognizerTransducerImpl\n(sherpa-onnx/csrc/online-recognizer-transducer-impl.h)"]
        CE_Whisper["OfflineRecognizerWhisperImpl\n(sherpa-onnx/csrc/offline-recognizer-whisper-impl.h)"]
        CE_Para["OfflineRecognizerParaformerImpl\n(sherpa-onnx/csrc/offline-recognizer-paraformer-impl.h)"]
        CE_Sense["OfflineRecognizerSenseVoiceImpl\n(sherpa-onnx/csrc/offline-recognizer-sense-voice-impl.h)"]
        CE_CTC["OnlineRecognizerCtcImpl\n(sherpa-onnx/csrc/online-recognizer-ctc-impl.h)"]
    end

    NS_Trans --> CE_Trans
    NS_Whisper --> CE_Whisper
    NS_Para --> CE_Para
    NS_Sense --> CE_Sense
    NS_CTC --> CE_CTC
```

### 1. Transducer (RNN-T) Models
Transducer models are the core of streaming ASR in sherpa-onnx, performing sequence-to-sequence prediction with integrated alignment.
-   `OnlineRecognizerTransducerImpl`: Core transducer streaming implementation supporting greedy and modified beam search decoders [sherpa-onnx/csrc/online-recognizer-transducer-impl.h:98-148]().
-   `OfflineRecognizerTransducerImpl`: Handles batch-mode recognition with greedy or modified beam search decoding [sherpa-onnx/csrc/offline-recognizer-transducer-impl.h:91-128]().

### 2. CTC Models
Connectionist Temporal Classification (CTC) models are used for frame-synchronous recognition.
-   Online and offline CTC implementations handle models such as Zipformer2-CTC, WeNet CTC, NeMo CTC, T-One CTC, and FunASR Nano [sherpa-onnx/csrc/online-recognizer-ctc-impl.h:78-113](), [sherpa-onnx/csrc/offline-recognizer-ctc-impl.h:79-96]().

### 3. Offline Specialized Models
-   **Whisper**: Supports OpenAI Whisper using offline stream and decoder implementations [sherpa-onnx/csrc/offline-recognizer-whisper-impl.h:29-63]().
-   **Paraformer**: Streaming and offline Paraformer decoder implementations for efficient non-autoregressive ASR [sherpa-onnx/csrc/offline-recognizer-impl.cc:89-92]().
-   **Qwen3-ASR**, **SenseVoice**, **FireRedASR**, **Moonshine**, and others are supported via specialized offline classes [sherpa-onnx/csrc/offline-recognizer-impl.cc:30-45]().

Sources:
[sherpa-onnx/csrc/online-recognizer-transducer-impl.h:98-148](),
[sherpa-onnx/csrc/offline-recognizer-whisper-impl.h:29-63](),
[sherpa-onnx/csrc/online-recognizer-ctc-impl.h:78-113](),
[sherpa-onnx/csrc/offline-recognizer-impl.cc:30-45]()

---

## Decoding Algorithms

### Greedy Search
Greedy search selects the most probable token at each decoding step. It is the simplest and fastest decoding method, suitable for real-time applications.
-   `OnlineTransducerGreedySearchDecoder` [sherpa-onnx/csrc/online-recognizer-transducer-impl.h:139-142]()
-   `OfflineTransducerGreedySearchDecoder` [sherpa-onnx/csrc/offline-recognizer-transducer-impl.h:103-105]()

### Modified Beam Search
Modified beam search maintains multiple active hypotheses (paths) to globally explore candidate token sequences, providing better accuracy at the cost of computational complexity.
-   Integrates contextual biasing to boost hotwords or phrases [sherpa-onnx/csrc/online-recognizer-transducer-impl.h:124-128]().
-   Supports shallow fusion of language models (`OnlineLM`) [sherpa-onnx/csrc/online-recognizer-transducer-impl.h:130-137]().
-   `OnlineTransducerModifiedBeamSearchDecoder` [sherpa-onnx/csrc/online-recognizer-transducer-impl.h:134-138]()

Sources:
[sherpa-onnx/csrc/online-recognizer-transducer-impl.h:118-148](),
[sherpa-onnx/csrc/offline-recognizer-transducer-impl.h:103-122]()

---

## Data Structures

### OnlineRecognizerResult
Represents the recognition output for online streaming decoding.

| Member | Description |
|---|---|
| `text` | Final transcription text [sherpa-onnx/csrc/online-recognizer.h:30]() |
| `tokens` | List of decoded tokens (e.g., BPE tokens) [sherpa-onnx/csrc/online-recognizer.h:34]() |
| `timestamps` | Token-level timestamps in seconds [sherpa-onnx/csrc/online-recognizer.h:38]() |
| `ys_probs` | ASR model log-probabilities per token [sherpa-onnx/csrc/online-recognizer.h:40]() |
| `lm_probs` | Language model log-probabilities [sherpa-onnx/csrc/online-recognizer.h:41]() |
| `segment` | Segment ID, increments on endpoint detection [sherpa-onnx/csrc/online-recognizer.h:50]() |
| `start_time` | Segment start time in seconds [sherpa-onnx/csrc/online-recognizer.h:54]() |
| `is_final` | True if endpoint is detected [sherpa-onnx/csrc/online-recognizer.h:58]() |
| `is_eof` | True if all input audio has been processed [sherpa-onnx/csrc/online-recognizer.h:62]() |
| `num_trailing_blanks` | Number of trailing blank frames [sherpa-onnx/csrc/online-recognizer.h:71]() |

Sources:
[sherpa-onnx/csrc/online-recognizer.h:24-92](),
[sherpa-onnx/csrc/online-recognizer.cc:68-86]()

# End of Section 2.1

---

# Page: Text-to-Speech (TTS) Engine

# Text-to-Speech (TTS) Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-offline-tts.sh](.github/scripts/test-offline-tts.sh)
- [.github/workflows/export-matcha-zh-en.yaml](.github/workflows/export-matcha-zh-en.yaml)
- [.github/workflows/export-melo-tts-to-onnx.yaml](.github/workflows/export-melo-tts-to-onnx.yaml)
- [android/SherpaOnnx/app/src/main/java/com/k2fsa/sherpa/onnx/MainActivity.kt](android/SherpaOnnx/app/src/main/java/com/k2fsa/sherpa/onnx/MainActivity.kt)
- [python-api-examples/pocket-tts-play.py](python-api-examples/pocket-tts-play.py)
- [python-api-examples/pocket-tts.py](python-api-examples/pocket-tts.py)
- [scripts/matcha-tts/zh-en/README.md](scripts/matcha-tts/zh-en/README.md)
- [scripts/matcha-tts/zh-en/generate_lexicon.py](scripts/matcha-tts/zh-en/generate_lexicon.py)
- [scripts/matcha-tts/zh-en/generate_samples.py](scripts/matcha-tts/zh-en/generate_samples.py)
- [scripts/melo-tts/README.md](scripts/melo-tts/README.md)
- [scripts/melo-tts/export-onnx-en.py](scripts/melo-tts/export-onnx-en.py)
- [scripts/melo-tts/export-onnx.py](scripts/melo-tts/export-onnx.py)
- [scripts/melo-tts/run.sh](scripts/melo-tts/run.sh)
- [scripts/melo-tts/show-info.py](scripts/melo-tts/show-info.py)
- [scripts/melo-tts/test.py](scripts/melo-tts/test.py)
- [sherpa-onnx/csrc/character-lexicon.cc](sherpa-onnx/csrc/character-lexicon.cc)
- [sherpa-onnx/csrc/homophone-replacer.cc](sherpa-onnx/csrc/homophone-replacer.cc)
- [sherpa-onnx/csrc/lexicon.cc](sherpa-onnx/csrc/lexicon.cc)
- [sherpa-onnx/csrc/lexicon.h](sherpa-onnx/csrc/lexicon.h)
- [sherpa-onnx/csrc/melo-tts-lexicon.cc](sherpa-onnx/csrc/melo-tts-lexicon.cc)
- [sherpa-onnx/csrc/melo-tts-lexicon.h](sherpa-onnx/csrc/melo-tts-lexicon.h)
- [sherpa-onnx/csrc/normal-data-generator.cc](sherpa-onnx/csrc/normal-data-generator.cc)
- [sherpa-onnx/csrc/normal-data-generator.h](sherpa-onnx/csrc/normal-data-generator.h)
- [sherpa-onnx/csrc/offline-tts-impl.cc](sherpa-onnx/csrc/offline-tts-impl.cc)
- [sherpa-onnx/csrc/offline-tts-impl.h](sherpa-onnx/csrc/offline-tts-impl.h)
- [sherpa-onnx/csrc/offline-tts-matcha-impl.h](sherpa-onnx/csrc/offline-tts-matcha-impl.h)
- [sherpa-onnx/csrc/offline-tts-matcha-model-config.cc](sherpa-onnx/csrc/offline-tts-matcha-model-config.cc)
- [sherpa-onnx/csrc/offline-tts-matcha-model-meta-data.h](sherpa-onnx/csrc/offline-tts-matcha-model-meta-data.h)
- [sherpa-onnx/csrc/offline-tts-matcha-model.cc](sherpa-onnx/csrc/offline-tts-matcha-model.cc)
- [sherpa-onnx/csrc/offline-tts-model-config.cc](sherpa-onnx/csrc/offline-tts-model-config.cc)
- [sherpa-onnx/csrc/offline-tts-model-config.h](sherpa-onnx/csrc/offline-tts-model-config.h)
- [sherpa-onnx/csrc/offline-tts-pocket-impl.h](sherpa-onnx/csrc/offline-tts-pocket-impl.h)
- [sherpa-onnx/csrc/offline-tts-pocket-model-config.cc](sherpa-onnx/csrc/offline-tts-pocket-model-config.cc)
- [sherpa-onnx/csrc/offline-tts-pocket-model-config.h](sherpa-onnx/csrc/offline-tts-pocket-model-config.h)
- [sherpa-onnx/csrc/offline-tts-pocket-model.cc](sherpa-onnx/csrc/offline-tts-pocket-model.cc)
- [sherpa-onnx/csrc/offline-tts-supertonic-model.cc](sherpa-onnx/csrc/offline-tts-supertonic-model.cc)
- [sherpa-onnx/csrc/offline-tts-vits-impl.h](sherpa-onnx/csrc/offline-tts-vits-impl.h)
- [sherpa-onnx/csrc/offline-tts-vits-model-config.cc](sherpa-onnx/csrc/offline-tts-vits-model-config.cc)
- [sherpa-onnx/csrc/offline-tts-vits-model-config.h](sherpa-onnx/csrc/offline-tts-vits-model-config.h)
- [sherpa-onnx/csrc/offline-tts-vits-model.cc](sherpa-onnx/csrc/offline-tts-vits-model.cc)
- [sherpa-onnx/csrc/offline-tts-vits-model.h](sherpa-onnx/csrc/offline-tts-vits-model.h)
- [sherpa-onnx/csrc/offline-tts-zipvoice-impl.h](sherpa-onnx/csrc/offline-tts-zipvoice-impl.h)
- [sherpa-onnx/csrc/offline-tts-zipvoice-model-meta-data.h](sherpa-onnx/csrc/offline-tts-zipvoice-model-meta-data.h)
- [sherpa-onnx/csrc/offline-tts-zipvoice-model.cc](sherpa-onnx/csrc/offline-tts-zipvoice-model.cc)
- [sherpa-onnx/csrc/offline-tts-zipvoice-model.h](sherpa-onnx/csrc/offline-tts-zipvoice-model.h)
- [sherpa-onnx/csrc/offline-tts.cc](sherpa-onnx/csrc/offline-tts.cc)
- [sherpa-onnx/csrc/offline-tts.h](sherpa-onnx/csrc/offline-tts.h)
- [sherpa-onnx/csrc/phrase-matcher.cc](sherpa-onnx/csrc/phrase-matcher.cc)
- [sherpa-onnx/csrc/sherpa-onnx-offline-tts-play-alsa.cc](sherpa-onnx/csrc/sherpa-onnx-offline-tts-play-alsa.cc)
- [sherpa-onnx/csrc/sherpa-onnx-offline-tts-play.cc](sherpa-onnx/csrc/sherpa-onnx-offline-tts-play.cc)
- [sherpa-onnx/csrc/sherpa-onnx-offline-tts.cc](sherpa-onnx/csrc/sherpa-onnx-offline-tts.cc)
- [sherpa-onnx/csrc/vocoder.cc](sherpa-onnx/csrc/vocoder.cc)
- [sherpa-onnx/csrc/vocos-vocoder.cc](sherpa-onnx/csrc/vocos-vocoder.cc)
- [sherpa-onnx/jni/jni.cc](sherpa-onnx/jni/jni.cc)
- [sherpa-onnx/python/csrc/offline-tts-model-config.cc](sherpa-onnx/python/csrc/offline-tts-model-config.cc)
- [sherpa-onnx/python/csrc/offline-tts-pocket-model-config.cc](sherpa-onnx/python/csrc/offline-tts-pocket-model-config.cc)
- [sherpa-onnx/python/csrc/offline-tts-vits-model-config.cc](sherpa-onnx/python/csrc/offline-tts-vits-model-config.cc)
- [sherpa-onnx/python/csrc/offline-tts.cc](sherpa-onnx/python/csrc/offline-tts.cc)

</details>



The Text-to-Speech (TTS) subsystem in `sherpa-onnx` (`sherpa-onnx/csrc/`) is a modular C++ architecture designed for offline speech synthesis. It supports multiple backends—including VITS/Piper, Matcha, Kokoro, Kitten, ZipVoice, PocketTTS, Supertonic, and Inflect—managing everything from text normalization and G2P/lexicon frontends to acoustic model inference and vocoder waveform synthesis.

---

## System Architecture and Data Flow

The subsystem decouples text processing from neural inference and waveform generation:

1. **Text Normalization**: Raw text is normalized via FSTs using `kaldifst::TextNormalizer` [sherpa-onnx/csrc/offline-tts-vits-impl.h:46-47]().
2. **Frontend Processing**: Converted into token IDs via `OfflineTtsFrontend` implementations (`Lexicon`, `PiperPhonemizeLexicon`, `KokoroMultiLangLexicon`, `MatchaTtsLexicon`) [sherpa-onnx/csrc/lexicon.cc:146-159]().
3. **Acoustic Model Inference**: `OfflineTtsModel` subclasses run ONNX sessions to generate mel-spectrograms or latent features [sherpa-onnx/csrc/offline-tts-vits-model.cc:52-60]().
4. **Vocoder Synthesis**: When required, neural vocoders convert acoustic features into PCM audio samples (`GeneratedAudio`) [sherpa-onnx/csrc/offline-tts.cc:40-122]().

```mermaid
graph TD
    Text["RawText"] --> TN["kaldifst::TextNormalizer"]
    TN --> Frontend["OfflineTtsFrontend::ConvertTextToTokenIds"]
    Frontend --> LexiconOrPhonemize["LexiconOrPhonemize"]
    LexiconOrPhonemize --> Model["OfflineTtsModel::Run"]
    Model --> AcousticFeatures["AcousticFeatures"]
    AcousticFeatures --> Vocoder["Vocoder::Process"]
    Vocoder --> Audio["GeneratedAudio"]
    
    subgraph FrontendComponents ["Frontend Components"]
        Frontend
        LexiconOrPhonemize
        TN
    end

    subgraph BackendComponents ["Backend Components"]
        Model
        Vocoder
    end
```

Sources:  
[sherpa-onnx/csrc/offline-tts-vits-impl.h:31-85]()  
[sherpa-onnx/csrc/offline-tts.cc:40-122]()  
[sherpa-onnx/csrc/lexicon.cc:34-81]()

---

## Core Classes and Implementation

### OfflineTts Class

`OfflineTts` is the primary public C++ interface encapsulating speech generation. It delegates work to a backend implementation (`OfflineTtsImpl`).

- `OfflineTts` instantiates backend implementations based on `OfflineTtsConfig` [sherpa-onnx/csrc/offline-tts.h:19-55]().
- `Generate()` executes the full text-to-audio pipeline, returning a `GeneratedAudio` structure containing PCM float samples and sample rate [sherpa-onnx/csrc/offline-tts-vits-impl.h:82-160]().

Sources:  
[sherpa-onnx/csrc/offline-tts.cc:189-212]()  
[sherpa-onnx/csrc/offline-tts-vits-impl.h:82-160]()

---

### Backend Implementations

| Backend | Implementation Class | Description |
| :--- | :--- | :--- |
| VITS / Piper | `OfflineTtsVitsImpl` | Variational inference acoustic model with `espeak-ng` integration [sherpa-onnx/csrc/offline-tts-vits-impl.h:29-48]() |
| Matcha-TTS | `OfflineTtsMatchaImpl` | Flow-matching diffusion acoustic model with optional vocoder [sherpa-onnx/csrc/offline-tts-matcha-impl.h:28-48]() |
| Kokoro | `OfflineTtsKokoroImpl` | Multi-lingual lexicon and phonemizer frontend |
| Kitten | `OfflineTtsKittenImpl` | Lightweight footprint model backend |
| ZipVoice | `OfflineTtsZipVoiceImpl` | High-speed optimized speech synthesis backend [sherpa-onnx/csrc/offline-tts-zipvoice-model.cc:34-48]() |
| PocketTTS | `OfflineTtsPocketImpl` | Ultra-low latency model backend |
| Supertonic | `OfflineTtsSupertonicImpl` | Neural TTS model with style control |
| Inflect | `OfflineTtsVitsImpl` (shared) | VITS variant using `is_inflect` metadata flag [sherpa-onnx/csrc/offline-tts-vits-model.cc:55-57]() |

Sources:  
[sherpa-onnx/csrc/offline-tts-vits-impl.h:29-48]()  
[sherpa-onnx/csrc/offline-tts-vits-model.cc:52-60]()

---

## Text Frontends, Lexicons, and Normalization

The frontend subsystem maps raw text to token IDs.

### Lexicon and Phonemizers

- **`Lexicon`**: Handles dictionary-based word-to-token mappings for Chinese and non-Chinese text, including heteronym processing [sherpa-onnx/csrc/lexicon.cc:34-81]() [sherpa-onnx/csrc/lexicon.h:20-62]().
- **`PiperPhonemizeLexicon`**: Integrates `espeak-ng` via `piper::phonemize_eSpeak` to generate phoneme sequences. Handles VITS and Matcha token mappings, including special padding rules.
- **`KokoroMultiLangLexicon`**: Splits mixed-language inputs into CJK and non-CJK segments using regex iterators.
- **`MatchaTtsLexicon`**: Phonemizes text using `espeak-ng` with IPA symbol replacements (`ApplyReplacements`).

Sources:  
[sherpa-onnx/csrc/lexicon.cc:34-81]()  
[sherpa-onnx/csrc/lexicon.h:20-62]()

---

## Vocoder Integration

Backends like Matcha output acoustic spectrogram features that require neural vocoders to synthesize waveform samples. Supported vocoder architectures include **HiFiGAN** and **Vocos**, integrated directly into backend runners.

```mermaid
graph TD
    Features["AcousticFeatures"] --> Vocoder["Vocoder::Process"]
    Vocoder --> Waveform["WaveformSamples"]
```

Sources:  
[sherpa-onnx/csrc/offline-tts-vits-model.cc:52-120]()

---

## Speaker, Emotion, and Speech Speed Control

Control parameters are passed via `GenerationConfig` [sherpa-onnx/csrc/offline-tts.h:67-100]():
- **`sid`**: Speaker ID validated against `num_speakers` metadata [sherpa-onnx/csrc/offline-tts-vits-impl.h:174-203]().
- **`speed`**: Scaling factor altering duration prediction [sherpa-onnx/csrc/offline-tts-vits-model.cc:89-91]().
- **`silence_scale`**: Scales pauses between speech intervals, bounded between `0.01` and `10.0` [sherpa-onnx/csrc/offline-tts.cc:37-55]().
- **`emotion_id`**: Extra configuration key for multi-emotion VITS models [sherpa-onnx/csrc/offline-tts-vits-impl.h:100-101]().

Sources:  
[sherpa-onnx/csrc/offline-tts-vits-impl.h:174-203]()  
[sherpa-onnx/csrc/offline-tts-vits-model.cc:89-91]()  
[sherpa-onnx/csrc/offline-tts.cc:37-55]()

---

## Code Entity Mapping Diagrams

### Text Frontends to Code Entities

```mermaid
graph TD
    TextInput["TextInput"] --> Normalizer["kaldifst::TextNormalizer"]
    Normalizer --> Frontend["OfflineTtsFrontend"]

    Frontend --> Lexicon["Lexicon"]
    Frontend --> PiperPhoneme["PiperPhonemizeLexicon"]
    Frontend --> Kokoro["KokoroMultiLangLexicon"]
    Frontend --> MatchaLexicon["MatchaTtsLexicon"]

    Lexicon --> word2ids_["word2ids_"]
    PiperPhoneme --> CallPhonemizeEspeak["CallPhonemizeEspeak"]
    Kokoro --> RegexSegmentation["std::wsregex_iterator"]
    MatchaLexicon --> ApplyReplacements["ApplyReplacements"]
```

Sources:  
[sherpa-onnx/csrc/lexicon.cc:1-259]()  
[sherpa-onnx/csrc/lexicon.h:20-62]()

### TTS Backends to Code Entities

```mermaid
graph TD
    OfflineTts["OfflineTts"] --> VitsImpl["OfflineTtsVitsImpl"]
    OfflineTts --> MatchaImpl["OfflineTtsMatchaImpl"]
    OfflineTts --> KokoroImpl["OfflineTtsKokoroImpl"]
    OfflineTts --> KittenImpl["OfflineTtsKittenImpl"]
    OfflineTts --> ZipVoiceImpl["OfflineTtsZipVoiceImpl"]
    OfflineTts --> PocketImpl["OfflineTtsPocketImpl"]
    OfflineTts --> SupertonicImpl["OfflineTtsSupertonicImpl"]

    VitsImpl --> VitsModel["OfflineTtsVitsModel"]
    MatchaImpl --> MatchaModel["OfflineTtsMatchaModel"]

    VitsModel --> RunVitsInflect["RunVitsInflect"]
    MatchaImpl --> Vocoder["Vocoder"]
```

Sources:  
[sherpa-onnx/csrc/offline-tts.h:109-116]()  
[sherpa-onnx/csrc/offline-tts-vits-impl.h:29-48]()  
[sherpa-onnx/csrc/offline-tts-vits-model.cc:52-60]()

---

# Page: Voice Activity Detection (VAD) and Audio Utilities

# Voice Activity Detection (VAD) and Audio Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-c-api.sh](.github/scripts/test-c-api.sh)
- [.github/scripts/test-offline-ctc.sh](.github/scripts/test-offline-ctc.sh)
- [.github/scripts/test-spoken-language-identification.sh](.github/scripts/test-spoken-language-identification.sh)
- [c-api-examples/add-punctuation-c-api.c](c-api-examples/add-punctuation-c-api.c)
- [c-api-examples/run.sh](c-api-examples/run.sh)
- [cxx-api-examples/fire-red-asr-ctc-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/fire-red-asr-ctc-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/parakeet-tdt-ctc-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/parakeet-tdt-ctc-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/parakeet-tdt-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/parakeet-tdt-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/sense-voice-simulate-streaming-alsa-cxx-api.cc](cxx-api-examples/sense-voice-simulate-streaming-alsa-cxx-api.cc)
- [cxx-api-examples/sense-voice-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/sense-voice-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/sherpa-display.h](cxx-api-examples/sherpa-display.h)
- [cxx-api-examples/wenet-ctc-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/wenet-ctc-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/zipformer-ctc-simulate-streaming-alsa-cxx-api.cc](cxx-api-examples/zipformer-ctc-simulate-streaming-alsa-cxx-api.cc)
- [cxx-api-examples/zipformer-ctc-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/zipformer-ctc-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/zipformer-transducer-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/zipformer-transducer-simulate-streaming-microphone-cxx-api.cc)
- [ffmpeg-examples/Makefile](ffmpeg-examples/Makefile)
- [ffmpeg-examples/run.sh](ffmpeg-examples/run.sh)
- [ffmpeg-examples/sherpa-onnx-ffmpeg.c](ffmpeg-examples/sherpa-onnx-ffmpeg.c)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/libs/armeabi-v7a/.gitkeep](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/libs/armeabi-v7a/.gitkeep)
- [kotlin-api-examples/AudioTagging.kt](kotlin-api-examples/AudioTagging.kt)
- [kotlin-api-examples/OfflineStream.kt](kotlin-api-examples/OfflineStream.kt)
- [sherpa-onnx/csrc/alsa.cc](sherpa-onnx/csrc/alsa.cc)
- [sherpa-onnx/csrc/alsa.h](sherpa-onnx/csrc/alsa.h)
- [sherpa-onnx/csrc/audio-tagging-impl.cc](sherpa-onnx/csrc/audio-tagging-impl.cc)
- [sherpa-onnx/csrc/audio-tagging-impl.h](sherpa-onnx/csrc/audio-tagging-impl.h)
- [sherpa-onnx/csrc/audio-tagging-label-file.cc](sherpa-onnx/csrc/audio-tagging-label-file.cc)
- [sherpa-onnx/csrc/audio-tagging-label-file.h](sherpa-onnx/csrc/audio-tagging-label-file.h)
- [sherpa-onnx/csrc/audio-tagging-zipformer-impl.h](sherpa-onnx/csrc/audio-tagging-zipformer-impl.h)
- [sherpa-onnx/csrc/audio-tagging.cc](sherpa-onnx/csrc/audio-tagging.cc)
- [sherpa-onnx/csrc/audio-tagging.h](sherpa-onnx/csrc/audio-tagging.h)
- [sherpa-onnx/csrc/display.h](sherpa-onnx/csrc/display.h)
- [sherpa-onnx/csrc/log.h](sherpa-onnx/csrc/log.h)
- [sherpa-onnx/csrc/microphone.cc](sherpa-onnx/csrc/microphone.cc)
- [sherpa-onnx/csrc/microphone.h](sherpa-onnx/csrc/microphone.h)
- [sherpa-onnx/csrc/offline-speech-denoiser-impl.h](sherpa-onnx/csrc/offline-speech-denoiser-impl.h)
- [sherpa-onnx/csrc/offline-speech-denoiser-voxlock-impl.h](sherpa-onnx/csrc/offline-speech-denoiser-voxlock-impl.h)
- [sherpa-onnx/csrc/offline-speech-denoiser.cc](sherpa-onnx/csrc/offline-speech-denoiser.cc)
- [sherpa-onnx/csrc/offline-speech-denoiser.h](sherpa-onnx/csrc/offline-speech-denoiser.h)
- [sherpa-onnx/csrc/offline-tts-character-frontend.cc](sherpa-onnx/csrc/offline-tts-character-frontend.cc)
- [sherpa-onnx/csrc/online-speech-denoiser-impl.h](sherpa-onnx/csrc/online-speech-denoiser-impl.h)
- [sherpa-onnx/csrc/online-speech-denoiser-voxlock-impl.h](sherpa-onnx/csrc/online-speech-denoiser-voxlock-impl.h)
- [sherpa-onnx/csrc/online-speech-denoiser.cc](sherpa-onnx/csrc/online-speech-denoiser.cc)
- [sherpa-onnx/csrc/online-speech-denoiser.h](sherpa-onnx/csrc/online-speech-denoiser.h)
- [sherpa-onnx/csrc/parse-options.cc](sherpa-onnx/csrc/parse-options.cc)
- [sherpa-onnx/csrc/parse-options.h](sherpa-onnx/csrc/parse-options.h)
- [sherpa-onnx/csrc/resample.h](sherpa-onnx/csrc/resample.h)
- [sherpa-onnx/csrc/sherpa-onnx-alsa.cc](sherpa-onnx/csrc/sherpa-onnx-alsa.cc)
- [sherpa-onnx/csrc/sherpa-onnx-keyword-spotter-microphone.cc](sherpa-onnx/csrc/sherpa-onnx-keyword-spotter-microphone.cc)
- [sherpa-onnx/csrc/sherpa-onnx-microphone-offline-audio-tagging.cc](sherpa-onnx/csrc/sherpa-onnx-microphone-offline-audio-tagging.cc)
- [sherpa-onnx/csrc/sherpa-onnx-microphone-offline-speaker-identification.cc](sherpa-onnx/csrc/sherpa-onnx-microphone-offline-speaker-identification.cc)
- [sherpa-onnx/csrc/sherpa-onnx-microphone-offline.cc](sherpa-onnx/csrc/sherpa-onnx-microphone-offline.cc)
- [sherpa-onnx/csrc/sherpa-onnx-microphone.cc](sherpa-onnx/csrc/sherpa-onnx-microphone.cc)
- [sherpa-onnx/csrc/sherpa-onnx-vad-microphone-offline-asr.cc](sherpa-onnx/csrc/sherpa-onnx-vad-microphone-offline-asr.cc)
- [sherpa-onnx/csrc/sherpa-onnx-vad-microphone.cc](sherpa-onnx/csrc/sherpa-onnx-vad-microphone.cc)
- [sherpa-onnx/csrc/silero-vad-model.cc](sherpa-onnx/csrc/silero-vad-model.cc)
- [sherpa-onnx/csrc/silero-vad-model.h](sherpa-onnx/csrc/silero-vad-model.h)
- [sherpa-onnx/csrc/speech-denoiser-voxlock-stream.h](sherpa-onnx/csrc/speech-denoiser-voxlock-stream.h)
- [sherpa-onnx/csrc/vad-model.cc](sherpa-onnx/csrc/vad-model.cc)
- [sherpa-onnx/csrc/vad-model.h](sherpa-onnx/csrc/vad-model.h)
- [sherpa-onnx/csrc/voice-activity-detector.cc](sherpa-onnx/csrc/voice-activity-detector.cc)
- [sherpa-onnx/csrc/voice-activity-detector.h](sherpa-onnx/csrc/voice-activity-detector.h)
- [sherpa-onnx/csrc/wave-reader-test.cc](sherpa-onnx/csrc/wave-reader-test.cc)
- [sherpa-onnx/csrc/wave-reader.cc](sherpa-onnx/csrc/wave-reader.cc)
- [sherpa-onnx/csrc/wave-writer.cc](sherpa-onnx/csrc/wave-writer.cc)
- [sherpa-onnx/csrc/wave-writer.h](sherpa-onnx/csrc/wave-writer.h)
- [sherpa-onnx/python/csrc/circular-buffer.cc](sherpa-onnx/python/csrc/circular-buffer.cc)
- [sherpa-onnx/python/csrc/vad-model.cc](sherpa-onnx/python/csrc/vad-model.cc)
- [sherpa-onnx/python/csrc/voice-activity-detector.cc](sherpa-onnx/python/csrc/voice-activity-detector.cc)
- [sherpa-onnx/python/tests/test_vad.py](sherpa-onnx/python/tests/test_vad.py)

</details>



This section covers the core audio processing infrastructure of `sherpa-onnx`, including Voice Activity Detection (VAD), audio I/O, resampling, wave reading/writing, microphone interfaces, speech denoising, and source separation. These components establish the foundation for pipelines such as streaming ASR with endpoint detection, VAD-based segmentation, and offline audio processing.

---

## Voice Activity Detection (VAD)

Voice Activity Detection identifies speech segments in continuous audio streams, enabling efficient ASR by focusing computation on active speech regions and detecting endpoints in streaming scenarios.

### Core Components

- **`VoiceActivityDetector` (`sherpa-onnx/csrc/voice-activity-detector.cc`)**: A high-level class managing an internal `CircularBuffer` and a `VadModel` backend to segment continuous audio into discrete speech chunks [sherpa-onnx/csrc/voice-activity-detector.cc:28-45](). It provides methods like `AcceptWaveform()` to ingest audio samples [sherpa-onnx/csrc/voice-activity-detector.cc:50-141](), and `Front()`/`Pop()` to consume detected `SpeechSegment` items [sherpa-onnx/csrc/voice-activity-detector.cc:143-160]().
- **`VadModel` (Abstract Base Class) (`sherpa-onnx/csrc/silero-vad-model.h`)**: Defines the interface for VAD backends. Concrete implementations must implement `IsSpeech(const float* samples, int32_t n)`, `WindowSize()`, `WindowShift()`, and parameter setters [sherpa-onnx/csrc/silero-vad-model.cc:97-191]().
- **`VadModel::Create()` (`sherpa-onnx/csrc/vad-model.cc`)**: Factory method that instantiates either `SileroVadModel`, `TenVadModel`, or hardware-accelerated variants (such as `SileroVadModelRknn`) based on `VadModelConfig` [sherpa-onnx/csrc/vad-model.cc:28-56]().
- **`CircularBuffer` (`sherpa-onnx/csrc/circular-buffer.h`)**: A ring buffer that stores incoming audio samples, allowing `VoiceActivityDetector::Impl` to safely retrieve sliding windows and extract speech segments [sherpa-onnx/csrc/voice-activity-detector.cc:33,85]().

### Supported VAD Models

1. **Silero VAD (`sherpa-onnx/csrc/silero-vad-model.cc`)**: An LSTM-based neural VAD model supporting two distinct architectures:
   - **V4**: Uses separate hidden and cell state tensors [sherpa-onnx/csrc/silero-vad-model.cc:208-210]().
   - **V5**: Uses a consolidated state tensor structure and mandates a 512-sample window size for 16kHz audio [sherpa-onnx/csrc/silero-vad-model.cc:211-222]().  
   Silero VAD enforces a 16kHz sampling rate and computes speech probabilities against configurable thresholds [sherpa-onnx/csrc/silero-vad-model.cc:42-52,103-105]().
2. **Ten VAD (`sherpa-onnx/csrc/ten-vad-model.cc`)**: A lightweight alternative VAD backend selected via configuration flags [sherpa-onnx/csrc/vad-model.cc:50-52]().

### VAD Data Flow and Code Mapping

Title: "VAD Data Flow and Code Mapping"

```mermaid
graph TD
    subgraph Natural_Language_Space ["Functional Pipeline"]
        A["Accept Raw Audio Stream"] --> B["Buffer Audio Samples"]
        B --> C["Sliding Window Frame Analysis"]
        C --> D["Evaluate Speech Probability"]
        D --> E["Queue Speech Segments"]
    end

    subgraph Code_Entity_Space ["C++ Implementation Entities"]
        AC["VoiceActivityDetector::AcceptWaveform()"] --> BC["CircularBuffer::Push()"]
        BC --> CC["VoiceActivityDetector::Impl::AcceptWaveform()"]
        CC --> DC["SileroVadModel::IsSpeech() or VadModel::IsSpeech()"]
        DC --> EC["std::queue<SpeechSegment> segments_"]
    end

    A -.-> AC
    B -.-> BC
    C -.-> CC
    D -.-> DC
    E -.-> EC
```

Sources: [sherpa-onnx/csrc/voice-activity-detector.cc:50-141](), [sherpa-onnx/csrc/silero-vad-model.cc:97-173](), [sherpa-onnx/csrc/vad-model.cc:28-56]()

---

## Audio Utilities and I/O

### Wave Reading

The `ReadWaveImpl` function (`sherpa-onnx/csrc/wave-reader.cc`) parses RIFF/WAVE audio streams from input streams, validating chunk headers, subchunk tags (`fmt `, `data`), and audio formats [sherpa-onnx/csrc/wave-reader.cc:68-126](). It supports 8-bit, 16-bit, and 32-bit integer PCM, as well as 32-bit floating-point PCM, normalizing sample values to the range `[-1, 1)` [sherpa-onnx/csrc/wave-reader.cc:68,187-193](). It also handles extra formatting bytes and junk padding chunks [sherpa-onnx/csrc/wave-reader.cc:100-109,195-204]().

### Wave Writing

The `WriteWave` and `WriteWaveMultiChannel` functions (`sherpa-onnx/csrc/wave-writer.cc`) generate standard PCM WAV files from float audio buffers [sherpa-onnx/csrc/wave-writer.cc:41-187](). Floating-point samples are clamped and converted to signed 16-bit integers (`int16_t`) before writing RIFF headers and interleaved multi-channel sample blocks [sherpa-onnx/csrc/wave-writer.cc:80-187]().

### Audio Resampling

When microphone or input sample rates differ from model expectations (such as 16kHz for Silero VAD), `LinearResample` (`sherpa-onnx/csrc/resample.h`) provides linear interpolation resampling with configurable lowpass filtering [sherpa-onnx/csrc/speech-denoiser-voxlock-stream.h:30-37](). In streaming recognition pipelines, `OnlineStream::AcceptWaveform()` handles sample rate conversions internally [sherpa-onnx/csrc/sherpa-onnx-microphone.cc:29-31]().

Sources: [sherpa-onnx/csrc/wave-reader.cc:68-204](), [sherpa-onnx/csrc/wave-writer.cc:41-187](), [sherpa-onnx/csrc/speech-denoiser-voxlock-stream.h:30-37]()

---

## Hardware Microphone Interfaces

`sherpa-onnx` provides cross-platform and platform-native audio capture interfaces.

| Interface | Implementation File | Description and Usage |
| --------- | ------------------ | --------------------- |
| **PortAudio** | `sherpa-onnx/csrc/microphone.cc` | Cross-platform audio capture used by binaries like `sherpa-onnx-microphone` and `sherpa-onnx-vad-microphone` [sherpa-onnx/csrc/sherpa-onnx-microphone.cc:21-34,82-111](). `RecordCallback` receives audio buffers from PortAudio and feeds them into active streams or circular buffers [sherpa-onnx/csrc/sherpa-onnx-microphone.cc:21-34](). |
| **ALSA (Linux)** | `sherpa-onnx/csrc/alsa.cc` | Linux-native ALSA audio capture used by `sherpa-onnx-alsa` for low-latency microphone streaming [sherpa-onnx/csrc/sherpa-onnx-alsa.cc:85-108](). |

### Microphone to Streaming ASR Data Flow

Title: "Microphone Data Flow and Stream Integration"

```mermaid
graph LR
    subgraph Hardware_Source ["Hardware Source"]
        Mic["Microphone / ALSA Device"]
    end

    subgraph Core_Processing_Layer ["Core Processing Layer"]
        Callback["RecordCallback() / Alsa::Read()"]
        Stream["OnlineStream::AcceptWaveform()"]
        Recognizer["OnlineRecognizer::DecodeStream()"]
        Display["Display::Print()"]
    end

    Mic --> Callback
    Callback --> |"samples"| Stream
    Stream --> Recognizer
    Recognizer --> Display
```

Sources: [sherpa-onnx/csrc/sherpa-onnx-microphone.cc:21-34,82-111](), [sherpa-onnx/csrc/sherpa-onnx-alsa.cc:85-108]()

---

## Speech Enhancement and Source Separation

### Speech Denoising

- **GTCRN Model**: Gated Temporal Convolutional Recurrent Network for noise suppression, implemented via `OfflineSpeechDenoiserGtcrnModel` and associated stream handlers.
- **VoxLock**: Offline and online speech denoiser model implementations supporting targeted noise reduction and speaker isolation via `OnlineSpeechDenoiserVoxLockImpl` [sherpa-onnx/csrc/online-speech-denoiser-voxlock-impl.h:39-103]() and `OfflineSpeechDenoiserVoxLockModel` [sherpa-onnx/csrc/offline-speech-denoiser-voxlock-model.cc:1-1]().

### Source Separation

Models such as **Spleeter** and **UVR (Ultimate Vocal Remover)** decompose mixed audio recordings into distinct stems (vocals, accompaniment, drums, bass) through offline inference pipelines.

Sources: [sherpa-onnx/csrc/online-speech-denoiser-voxlock-impl.h:39-103](), [sherpa-onnx/csrc/offline-speech-denoiser-voxlock-model.cc:1-1]()

---

## Code Entity Mapping

Title: "Audio and VAD Subsystem Code Entity Mapping"

```mermaid
graph LR
  subgraph VAD_Subsystem ["VAD Subsystem"]
    VadConfig["VadModelConfig"]
    VADDetector["VoiceActivityDetector"]
    VadModel["VadModel"]
    SileroVad["SileroVadModel"]
    TenVad["TenVadModel"]
    CBuffer["CircularBuffer"]
  end

  subgraph Audio_Utilities ["Audio Utilities"]
    Resampler["LinearResample"]
    AlsaIO["Alsa"]
    MicIO["Microphone"]
    WaveReader["ReadWaveImpl"]
    WaveWriter["WriteWave"]
  end

  VADDetector --> VadModel
  VadModel --> SileroVad
  VadModel --> TenVad
  VADDetector --> CBuffer
  AlsaIO --> Resampler
  MicIO --> Resampler
```

Sources: [sherpa-onnx/csrc/voice-activity-detector.cc:28-226](), [sherpa-onnx/csrc/vad-model.cc:28-56](), [sherpa-onnx/csrc/alsa.cc:1-100](), [sherpa-onnx/csrc/microphone.cc:1-104](), [sherpa-onnx/csrc/wave-reader.cc:68-204](), [sherpa-onnx/csrc/wave-writer.cc:41-187]()

---

# Page: Speaker Processing: Diarization, Identification, and Audio Tagging

# Speaker Processing: Diarization, Identification, and Audio Tagging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-speaker-recognition-python.sh](.github/scripts/test-speaker-recognition-python.sh)
- [.github/workflows/c-api-from-buffer.yaml](.github/workflows/c-api-from-buffer.yaml)
- [android/SherpaOnnxKws/app/src/main/java/com/k2fsa/sherpa/onnx/MainActivity.kt](android/SherpaOnnxKws/app/src/main/java/com/k2fsa/sherpa/onnx/MainActivity.kt)
- [c-api-examples/keywords-spotter-buffered-tokens-keywords-c-api.c](c-api-examples/keywords-spotter-buffered-tokens-keywords-c-api.c)
- [c-api-examples/streaming-ctc-buffered-tokens-c-api.c](c-api-examples/streaming-ctc-buffered-tokens-c-api.c)
- [c-api-examples/streaming-paraformer-buffered-tokens-c-api.c](c-api-examples/streaming-paraformer-buffered-tokens-c-api.c)
- [c-api-examples/streaming-zipformer-buffered-tokens-hotwords-c-api.c](c-api-examples/streaming-zipformer-buffered-tokens-hotwords-c-api.c)
- [java-api-examples/OfflineSpeakerDiarizationDemo.java](java-api-examples/OfflineSpeakerDiarizationDemo.java)
- [java-api-examples/SpeakerIdentification.java](java-api-examples/SpeakerIdentification.java)
- [kotlin-api-examples/OfflineSpeakerDiarization.kt](kotlin-api-examples/OfflineSpeakerDiarization.kt)
- [kotlin-api-examples/test_offline_speaker_diarization.kt](kotlin-api-examples/test_offline_speaker_diarization.kt)
- [python-api-examples/offline-sense-voice-ctc-decode-files.py](python-api-examples/offline-sense-voice-ctc-decode-files.py)
- [python-api-examples/offline-speaker-diarization.py](python-api-examples/offline-speaker-diarization.py)
- [python-api-examples/two-pass-wss.py](python-api-examples/two-pass-wss.py)
- [sherpa-onnx/csrc/keyword-spotter-impl.cc](sherpa-onnx/csrc/keyword-spotter-impl.cc)
- [sherpa-onnx/csrc/keyword-spotter-impl.h](sherpa-onnx/csrc/keyword-spotter-impl.h)
- [sherpa-onnx/csrc/keyword-spotter-transducer-impl.h](sherpa-onnx/csrc/keyword-spotter-transducer-impl.h)
- [sherpa-onnx/csrc/keyword-spotter.cc](sherpa-onnx/csrc/keyword-spotter.cc)
- [sherpa-onnx/csrc/keyword-spotter.h](sherpa-onnx/csrc/keyword-spotter.h)
- [sherpa-onnx/csrc/offline-ctc-model.cc](sherpa-onnx/csrc/offline-ctc-model.cc)
- [sherpa-onnx/csrc/offline-dolphin-model.cc](sherpa-onnx/csrc/offline-dolphin-model.cc)
- [sherpa-onnx/csrc/offline-omnilingual-asr-ctc-model.cc](sherpa-onnx/csrc/offline-omnilingual-asr-ctc-model.cc)
- [sherpa-onnx/csrc/offline-speaker-diarization-impl.cc](sherpa-onnx/csrc/offline-speaker-diarization-impl.cc)
- [sherpa-onnx/csrc/offline-speaker-diarization-impl.h](sherpa-onnx/csrc/offline-speaker-diarization-impl.h)
- [sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h](sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h)
- [sherpa-onnx/csrc/offline-speaker-diarization-result.cc](sherpa-onnx/csrc/offline-speaker-diarization-result.cc)
- [sherpa-onnx/csrc/offline-speaker-diarization-result.h](sherpa-onnx/csrc/offline-speaker-diarization-result.h)
- [sherpa-onnx/csrc/offline-speaker-diarization.cc](sherpa-onnx/csrc/offline-speaker-diarization.cc)
- [sherpa-onnx/csrc/offline-speaker-diarization.h](sherpa-onnx/csrc/offline-speaker-diarization.h)
- [sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model-config.cc](sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model-config.cc)
- [sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model-config.h](sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model-config.h)
- [sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model.cc](sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model.cc)
- [sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model.h](sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model.h)
- [sherpa-onnx/csrc/rknn/context-blocking-queue-rknn.h](sherpa-onnx/csrc/rknn/context-blocking-queue-rknn.h)
- [sherpa-onnx/csrc/rknn/keyword-spotter-transducer-rknn-impl.h](sherpa-onnx/csrc/rknn/keyword-spotter-transducer-rknn-impl.h)
- [sherpa-onnx/csrc/rknn/online-transducer-modified-beam-search-decoder-rknn.cc](sherpa-onnx/csrc/rknn/online-transducer-modified-beam-search-decoder-rknn.cc)
- [sherpa-onnx/csrc/rknn/transducer-keyword-decoder-rknn.cc](sherpa-onnx/csrc/rknn/transducer-keyword-decoder-rknn.cc)
- [sherpa-onnx/csrc/rknn/transducer-keyword-decoder-rknn.h](sherpa-onnx/csrc/rknn/transducer-keyword-decoder-rknn.h)
- [sherpa-onnx/csrc/speaker-embedding-extractor-general-impl.h](sherpa-onnx/csrc/speaker-embedding-extractor-general-impl.h)
- [sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc](sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc)
- [sherpa-onnx/csrc/speaker-embedding-extractor-impl.h](sherpa-onnx/csrc/speaker-embedding-extractor-impl.h)
- [sherpa-onnx/csrc/speaker-embedding-extractor-model.cc](sherpa-onnx/csrc/speaker-embedding-extractor-model.cc)
- [sherpa-onnx/csrc/speaker-embedding-extractor-model.h](sherpa-onnx/csrc/speaker-embedding-extractor-model.h)
- [sherpa-onnx/csrc/speaker-embedding-extractor-nemo-impl.h](sherpa-onnx/csrc/speaker-embedding-extractor-nemo-impl.h)
- [sherpa-onnx/csrc/speaker-embedding-extractor-nemo-model.cc](sherpa-onnx/csrc/speaker-embedding-extractor-nemo-model.cc)
- [sherpa-onnx/csrc/speaker-embedding-extractor-nemo-model.h](sherpa-onnx/csrc/speaker-embedding-extractor-nemo-model.h)
- [sherpa-onnx/csrc/speaker-embedding-extractor.cc](sherpa-onnx/csrc/speaker-embedding-extractor.cc)
- [sherpa-onnx/csrc/speaker-embedding-extractor.h](sherpa-onnx/csrc/speaker-embedding-extractor.h)
- [sherpa-onnx/csrc/speaker-embedding-manager-test.cc](sherpa-onnx/csrc/speaker-embedding-manager-test.cc)
- [sherpa-onnx/csrc/speaker-embedding-manager.cc](sherpa-onnx/csrc/speaker-embedding-manager.cc)
- [sherpa-onnx/csrc/speaker-embedding-manager.h](sherpa-onnx/csrc/speaker-embedding-manager.h)
- [sherpa-onnx/csrc/spoken-language-identification-impl.cc](sherpa-onnx/csrc/spoken-language-identification-impl.cc)
- [sherpa-onnx/csrc/ten-vad-model.cc](sherpa-onnx/csrc/ten-vad-model.cc)
- [sherpa-onnx/csrc/timer.cc](sherpa-onnx/csrc/timer.cc)
- [sherpa-onnx/csrc/timer.h](sherpa-onnx/csrc/timer.h)
- [sherpa-onnx/csrc/transducer-keyword-decoder.cc](sherpa-onnx/csrc/transducer-keyword-decoder.cc)
- [sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/FastClusteringConfig.java](sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/FastClusteringConfig.java)
- [sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineSpeakerDiarizationSegment.java](sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineSpeakerDiarizationSegment.java)
- [sherpa-onnx/jni/offline-speaker-diarization.cc](sherpa-onnx/jni/offline-speaker-diarization.cc)
- [sherpa-onnx/python/csrc/offline-speaker-diarization-result.cc](sherpa-onnx/python/csrc/offline-speaker-diarization-result.cc)
- [sherpa-onnx/python/csrc/offline-speaker-diarization-result.h](sherpa-onnx/python/csrc/offline-speaker-diarization-result.h)
- [sherpa-onnx/python/csrc/offline-speaker-diarization.cc](sherpa-onnx/python/csrc/offline-speaker-diarization.cc)
- [sherpa-onnx/python/csrc/speaker-embedding-manager.cc](sherpa-onnx/python/csrc/speaker-embedding-manager.cc)
- [sherpa-onnx/python/tests/test_speaker_recognition.py](sherpa-onnx/python/tests/test_speaker_recognition.py)

</details>



This page covers the speaker-centric subsystems of `sherpa-onnx`. It details the architecture and implementation of the speaker embedding extractor, the embedding manager, offline speaker diarization (combining Pyannote-based segmentation and fast clustering), spoken language identification, keyword spotting (KWS), and audio tagging.

Sources: `[sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc:140-193]()`, `[sherpa-onnx/csrc/speaker-embedding-manager.h:19-120]()`, `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:57-195]()`, `[sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:58-187]()`

---

## Speaker Embedding Extraction

The `SpeakerEmbeddingExtractor` converts variable-length audio segments into fixed-dimensional speaker embeddings. These vectors represent speaker identity, where vector similarity correlates with speaker similarity.

### Implementation and Model Support

The `SpeakerEmbeddingExtractor` interface provides a factory method (`SpeakerEmbeddingExtractorImpl::Create`) to instantiate concrete extractors based on model metadata `[sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc:140-193]()`. The primary backend implementations include:

- **WeSpeaker Models**: ResNet architectures (e.g., ResNet34). Handled by `SpeakerEmbeddingExtractorGeneralImpl` `[sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc:150-153]()`.
- **3D-Speaker Models**: CAM++ and ERes2Net architectures. Handled by `SpeakerEmbeddingExtractorGeneralImpl` `[sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc:150-153]()`.
- **NVIDIA NeMo Models**: TitaNet and SpeakerNet architectures. Handled by `SpeakerEmbeddingExtractorNeMoImpl` `[sherpa-onnx/csrc/speaker-embedding-extractor-nemo-impl.h:20-145]()`.

### Data Flow

Audio input undergoes feature extraction (Filterbank). For NeMo models, features are normalized per dimension using `NormalizePerFeature` `[sherpa-onnx/csrc/speaker-embedding-extractor-nemo-impl.h:126-141]()` and padded to satisfy model alignment requirements (multiples of 16 frames) `[sherpa-onnx/csrc/speaker-embedding-extractor-nemo-impl.h:93-96]()`. Inference is executed via `model_.Compute` `[sherpa-onnx/csrc/speaker-embedding-extractor-nemo-impl.h:113-120]()`.

### Diagram: Natural Language Space to Code Entity Space for Speaker Extraction

```mermaid
graph TD
    NaturalLanguageTask["Speaker Embedding Extraction Task"] --> ExtractorFactory["sherpa_onnx::SpeakerEmbeddingExtractorImpl::Create"]
    ExtractorFactory --> GenImpl["sherpa_onnx::SpeakerEmbeddingExtractorGeneralImpl"]
    ExtractorFactory --> NeMoImpl["sherpa_onnx::SpeakerEmbeddingExtractorNeMoImpl"]
    NeMoImpl --> NeMoModel["sherpa_onnx::SpeakerEmbeddingExtractorNeMoModel"]
    GenImpl --> GeneralModel["sherpa_onnx::SpeakerEmbeddingExtractorGeneralModel"]
```

Sources: `[sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc:140-193]()`, `[sherpa-onnx/csrc/speaker-embedding-extractor-nemo-impl.h:20-145]()`

### Speaker Embedding Extraction Pipeline

```mermaid
graph TD
    A["Input Audio Samples"] --> B["OnlineStream::AcceptWaveform"]
    B --> C["Feature Extraction Filterbank"]
    C --> D["NormalizePerFeature NeMo"]
    D --> E["ONNX Model Forward Inference"]
    E --> F["L2 Normalization Pooling"]
    F --> G["Output Speaker Embedding Vector"]
```

Sources: `[sherpa-onnx/csrc/speaker-embedding-extractor-nemo-impl.h:20-145]()`, `[sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc:141-193]()`

---

## Speaker Embedding Manager

The `SpeakerEmbeddingManager` acts as an in-memory vector database for known speaker identities `[sherpa-onnx/csrc/speaker-embedding-manager.h:19-120]()`:

- **Registration**: Associates names with averaged embeddings from one or multiple audio samples using `SpeakerEmbeddingManager::Add` `[sherpa-onnx/csrc/speaker-embedding-manager.cc:25-87]()`, `[sherpa-onnx/python/tests/test_speaker_recognition.py:85-91]()`.
- **Verification**: Performs 1:1 comparison via `SpeakerEmbeddingManager::Verify` using cosine similarity against a threshold `[sherpa-onnx/csrc/speaker-embedding-manager.h:89-99]()`, `[sherpa-onnx/csrc/speaker-embedding-manager.cc:171-189]()`.
- **Identification**: Performs 1:N search via `SpeakerEmbeddingManager::Search` or `SpeakerEmbeddingManager::GetBestMatches` to find the closest registered speaker above a similarity threshold `[sherpa-onnx/csrc/speaker-embedding-manager.h:56-87]()`, `[sherpa-onnx/csrc/speaker-embedding-manager.cc:117-135]()`.

Sources: `[sherpa-onnx/csrc/speaker-embedding-manager.h:19-120]()`, `[sherpa-onnx/csrc/speaker-embedding-manager.cc:25-207]()`, `[sherpa-onnx/python/tests/test_speaker_recognition.py:85-115]()`

---

## Offline Speaker Diarization

Offline diarization detects speaker turns in complete audio recordings by combining segmentation models, embedding extraction, and clustering.

### Architecture: Pyannote Integration

`OfflineSpeakerDiarizationPyannoteImpl` implements offline diarization using Pyannote segmentation and fast clustering `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:64-188]()`:

1. **Segmentation**: Uses `OfflineSpeakerSegmentationPyannoteModel` to predict frame-level speaker activity across powerset classes `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:107-115]()`, `[sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model.cc:30-145]()`.
2. **Embedding Extraction**: Extracts speaker embeddings from active speech segments `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:157-167]()`.
3. **Fast Clustering**: Clusters embeddings to assign unique speaker IDs using `FastClustering`, performing efficient matrix operations with Eigen `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:74]()`, `[sherpa-onnx/csrc/fast-clustering.h]()`.
4. **Overlap Resolution**: Computes speaker counts per frame to handle overlapping speech and finalize diarization segments `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:144-153]()`.

Sources: `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:64-188]()`, `[sherpa-onnx/csrc/offline-speaker-segmentation-pyannote-model.cc:30-145]()`, `[sherpa-onnx/csrc/fast-clustering.h]()`

### Diarization Data Flow

```mermaid
graph TD
    subgraph "Offline Speaker Diarization Pipeline"
        A["Raw Audio Input"] --> B["sherpa_onnx::OfflineSpeakerSegmentationPyannoteModel"]
        B --> C["Segment-Level Multi-Label Speaker Activity"]
        C --> D["GetChunkSpeakerSampleIndexes"]
        D --> E["sherpa_onnx::SpeakerEmbeddingExtractor Compute Embeddings"]
        E --> F["sherpa_onnx::FastClustering Cluster Embeddings"]
        F --> G["ReLabel Frames According to Clusters"]
        G --> H["Overlap Resolution and Finalize Labels"]
        H --> I["sherpa_onnx::OfflineSpeakerDiarizationResult"]
    end
```

Sources: `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:64-188]()`, `[sherpa-onnx/csrc/offline-speaker-diarization-impl.h]()`, `[sherpa-onnx/csrc/fast-clustering.h]()`

---

## Keyword Spotting (KWS)

Keyword spotting detects specific keywords in streaming audio using a transducer acoustic backend.

### Implementation Details

- Uses `OnlineTransducerModel` for feature encoding and decoding `[sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:59-63]()`.
- Keywords are compiled into a `ContextGraph` containing token sequences, boosting scores, and thresholds `[sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:181-184]()`.
- `TransducerKeywordDecoder` performs beam search decoding optimized for streaming keyword detection `[sherpa-onnx/csrc/transducer-keyword-decoder.cc]()`.
- Supports dynamic keyword reconfiguration via `CreateStream(const std::string &keywords)` `[sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:113-187]()`.

Sources: `[sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:59-187]()`, `[sherpa-onnx/csrc/transducer-keyword-decoder.cc]()`

### Keyword Spotting Flow

```mermaid
graph TD
    A["Streaming Audio Input"] --> B["sherpa_onnx::OnlineStream Feature Extraction"]
    B --> C["sherpa_onnx::OnlineTransducerModel Encoder Decoder Joiner"]
    C --> D["sherpa_onnx::TransducerKeywordDecoder Keyword Search"]
    D --> E["sherpa_onnx::KeywordSpotterTransducerImpl Results Aggregation"]
```

Sources: `[sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:59-187]()`, `[sherpa-onnx/csrc/transducer-keyword-decoder.cc]()`

---

## Audio Tagging and Spoken Language Identification

### Spoken Language Identification (SLID)
The spoken language identification component classifies the spoken language in an audio clip, returning language codes and confidence scores. It is initialized via `SpokenLanguageIdentification` and executed using offline stream processing `[sherpa-onnx/csrc/spoken-language-identification-impl.cc]()`.

### Audio Tagging
Audio tagging detects general environmental sounds and acoustic scenes. The system leverages Zipformer-based models configured through `OfflineCtcModel` for inference `[sherpa-onnx/csrc/offline-ctc-model.cc:180-190]()`.

Sources: `[sherpa-onnx/csrc/spoken-language-identification-impl.cc]()`, `[sherpa-onnx/csrc/offline-ctc-model.cc:180-190]()`

---

## Natural Language Space to Code Entity Mapping

This diagram maps system-level speaker processing, identification, diarization, keyword spotting, and tagging tasks to their corresponding C++ code entities, bridging natural language tasks to concrete source code classes.

```mermaid
graph TD
    TaskDiarization["Offline Speaker Diarization Task"] --> DiarizationImpl["sherpa_onnx::OfflineSpeakerDiarizationPyannoteImpl"]
    TaskIdentification["Speaker Identification Verification Task"] --> Manager["sherpa_onnx::SpeakerEmbeddingManager"]
    TaskKWS["Keyword Spotting Task"] --> KwsImpl["sherpa_onnx::KeywordSpotterTransducerImpl"]
    TaskTagging["Audio Tagging Task"] --> CtcModel["sherpa_onnx::OfflineCtcModel"]
    DiarizationImpl --> ClusterEngine["sherpa_onnx::FastClustering"]
    DiarizationImpl --> Extractor["sherpa_onnx::SpeakerEmbeddingExtractor"]
    Manager --> Extractor
    KwsImpl --> DecoderEngine["sherpa_onnx::TransducerKeywordDecoder"]
```

Sources: `[sherpa-onnx/csrc/speaker-embedding-extractor-impl.cc:140-193]()`, `[sherpa-onnx/csrc/speaker-embedding-manager.h:19-120]()`, `[sherpa-onnx/csrc/offline-speaker-diarization-pyannote-impl.h:64-188]()`, `[sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:59-187]()`, `[sherpa-onnx/csrc/offline-ctc-model.cc:180-190]()`

---

# Page: ONNX Runtime Session Management and Hardware Acceleration

# ONNX Runtime Session Management and Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/export-ascend/__init__.py](.github/scripts/export-ascend/__init__.py)
- [.github/scripts/export-ascend/generate_paraformer.py](.github/scripts/export-ascend/generate_paraformer.py)
- [.github/scripts/export-ascend/generate_sense_voice.py](.github/scripts/export-ascend/generate_sense_voice.py)
- [.github/scripts/export-ascend/generate_whisper.py](.github/scripts/export-ascend/generate_whisper.py)
- [.github/scripts/export-ascend/generate_zipformer_ctc_20250703.py](.github/scripts/export-ascend/generate_zipformer_ctc_20250703.py)
- [.github/workflows/export-paraformer-to-ascend-npu.yaml](.github/workflows/export-paraformer-to-ascend-npu.yaml)
- [.github/workflows/export-sense-voice-to-ascend-npu.yaml](.github/workflows/export-sense-voice-to-ascend-npu.yaml)
- [.github/workflows/export-whisper-to-ascend-npu.yaml](.github/workflows/export-whisper-to-ascend-npu.yaml)
- [.github/workflows/export-zipformer-ctc-to-ascend-20250703.yaml](.github/workflows/export-zipformer-ctc-to-ascend-20250703.yaml)
- [.github/workflows/riscv64-spacemit-linux.yaml](.github/workflows/riscv64-spacemit-linux.yaml)
- [OPENVINO.md](OPENVINO.md)
- [build-riscv64-linux-gnu-spacemit.sh](build-riscv64-linux-gnu-spacemit.sh)
- [cmake/onnxruntime-linux-riscv64-spacemit.cmake](cmake/onnxruntime-linux-riscv64-spacemit.cmake)
- [scripts/zipformer-ctc/ascend/2025-07-03/onnx_test.py](scripts/zipformer-ctc/ascend/2025-07-03/onnx_test.py)
- [scripts/zipformer-ctc/ascend/2025-07-03/test_om.py](scripts/zipformer-ctc/ascend/2025-07-03/test_om.py)
- [sherpa-onnx/csrc/ascend/offline-paraformer-model-ascend.cc](sherpa-onnx/csrc/ascend/offline-paraformer-model-ascend.cc)
- [sherpa-onnx/csrc/ascend/offline-sense-voice-model-ascend.cc](sherpa-onnx/csrc/ascend/offline-sense-voice-model-ascend.cc)
- [sherpa-onnx/csrc/ascend/offline-whisper-model-ascend.cc](sherpa-onnx/csrc/ascend/offline-whisper-model-ascend.cc)
- [sherpa-onnx/csrc/ascend/offline-whisper-model-ascend.h](sherpa-onnx/csrc/ascend/offline-whisper-model-ascend.h)
- [sherpa-onnx/csrc/ascend/offline-zipformer-ctc-model-ascend.cc](sherpa-onnx/csrc/ascend/offline-zipformer-ctc-model-ascend.cc)
- [sherpa-onnx/csrc/ascend/utils.cc](sherpa-onnx/csrc/ascend/utils.cc)
- [sherpa-onnx/csrc/ascend/utils.h](sherpa-onnx/csrc/ascend/utils.h)
- [sherpa-onnx/csrc/provider-config.cc](sherpa-onnx/csrc/provider-config.cc)
- [sherpa-onnx/csrc/provider-config.h](sherpa-onnx/csrc/provider-config.h)
- [sherpa-onnx/csrc/provider.cc](sherpa-onnx/csrc/provider.cc)
- [sherpa-onnx/csrc/provider.h](sherpa-onnx/csrc/provider.h)
- [sherpa-onnx/csrc/qnn-config.cc](sherpa-onnx/csrc/qnn-config.cc)
- [sherpa-onnx/csrc/qnn-config.h](sherpa-onnx/csrc/qnn-config.h)
- [sherpa-onnx/csrc/qnn/offline-moonshine-model-qnn.cc](sherpa-onnx/csrc/qnn/offline-moonshine-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/offline-paraformer-model-qnn.cc](sherpa-onnx/csrc/qnn/offline-paraformer-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/offline-parakeet-ctc-model-qnn.cc](sherpa-onnx/csrc/qnn/offline-parakeet-ctc-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/offline-parakeet-tdt-model-qnn.cc](sherpa-onnx/csrc/qnn/offline-parakeet-tdt-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/offline-sense-voice-model-qnn.cc](sherpa-onnx/csrc/qnn/offline-sense-voice-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/offline-whisper-model-qnn.cc](sherpa-onnx/csrc/qnn/offline-whisper-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/offline-zipformer-ctc-model-qnn.cc](sherpa-onnx/csrc/qnn/offline-zipformer-ctc-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/offline-zipformer-transducer-model-qnn.cc](sherpa-onnx/csrc/qnn/offline-zipformer-transducer-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/online-nemo-transducer-model-qnn.cc](sherpa-onnx/csrc/qnn/online-nemo-transducer-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/online-zipformer-transducer-model-qnn.cc](sherpa-onnx/csrc/qnn/online-zipformer-transducer-model-qnn.cc)
- [sherpa-onnx/csrc/qnn/qnn-backend.cc](sherpa-onnx/csrc/qnn/qnn-backend.cc)
- [sherpa-onnx/csrc/qnn/qnn-backend.h](sherpa-onnx/csrc/qnn/qnn-backend.h)
- [sherpa-onnx/csrc/rknn/context-blocking-queue-rknn.cc](sherpa-onnx/csrc/rknn/context-blocking-queue-rknn.cc)
- [sherpa-onnx/csrc/rknn/offline-paraformer-model-rknn.cc](sherpa-onnx/csrc/rknn/offline-paraformer-model-rknn.cc)
- [sherpa-onnx/csrc/rknn/offline-sense-voice-model-rknn.cc](sherpa-onnx/csrc/rknn/offline-sense-voice-model-rknn.cc)
- [sherpa-onnx/csrc/rknn/online-recognizer-ctc-rknn-impl.h](sherpa-onnx/csrc/rknn/online-recognizer-ctc-rknn-impl.h)
- [sherpa-onnx/csrc/rknn/online-stream-rknn.h](sherpa-onnx/csrc/rknn/online-stream-rknn.h)
- [sherpa-onnx/csrc/rknn/online-transducer-decoder-rknn.h](sherpa-onnx/csrc/rknn/online-transducer-decoder-rknn.h)
- [sherpa-onnx/csrc/rknn/online-transducer-greedy-search-decoder-rknn.h](sherpa-onnx/csrc/rknn/online-transducer-greedy-search-decoder-rknn.h)
- [sherpa-onnx/csrc/rknn/online-transducer-modified-beam-search-decoder-rknn.h](sherpa-onnx/csrc/rknn/online-transducer-modified-beam-search-decoder-rknn.h)
- [sherpa-onnx/csrc/rknn/online-zipformer-ctc-model-rknn.cc](sherpa-onnx/csrc/rknn/online-zipformer-ctc-model-rknn.cc)
- [sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc](sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc)
- [sherpa-onnx/csrc/rknn/utils.cc](sherpa-onnx/csrc/rknn/utils.cc)
- [sherpa-onnx/csrc/rknn/utils.h](sherpa-onnx/csrc/rknn/utils.h)
- [sherpa-onnx/csrc/session-test.cc](sherpa-onnx/csrc/session-test.cc)
- [sherpa-onnx/csrc/session.cc](sherpa-onnx/csrc/session.cc)
- [sherpa-onnx/csrc/session.h](sherpa-onnx/csrc/session.h)
- [sherpa-onnx/python/csrc/tensorrt-config.cc](sherpa-onnx/python/csrc/tensorrt-config.cc)
- [toolchains/riscv64-linux-gnu-spacemit.toolchain.cmake](toolchains/riscv64-linux-gnu-spacemit.toolchain.cmake)

</details>



This page details how `sherpa-onnx` manages ONNX Runtime (ORT) sessions, configures execution providers (EPs) for hardware acceleration across CPU, CUDA, CoreML, DirectML, and integrates specialized Neural Processing Unit (NPU) backends including Rockchip RKNN, Qualcomm QNN, Huawei Ascend, Axera/axcl, and SpacemiT RISC-V.

---

## 1. Overview of ONNX Runtime Session Management

`sherpa-onnx` abstracts ONNX Runtime session creation via routines defined in `sherpa-onnx/csrc/session.cc` [sherpa-onnx/csrc/session.cc:1-5]() and `sherpa-onnx/csrc/provider.cc` [sherpa-onnx/csrc/provider.cc:1-5](). The primary goal is to initialize `Ort::SessionOptions` instances with configured intra- and inter-op thread counts, graph optimization levels, logging settings, profiling options, and execution provider attachments.

### Key Subsystems and Functions

- **`GetSessionOptionsImpl`**: Defined in `sherpa-onnx/csrc/session.cc`, this function acts as the central builder for `Ort::SessionOptions` based on thread counts, provider strings, and provider configurations [sherpa-onnx/csrc/session.cc:28-30]().
- **`SplitProviderAndConfig`**: Parses strings formatted as `"provider_name[:config_path]"`, separating the provider name and triggering configuration file parsing [sherpa-onnx/csrc/session.cc:106-142]().
- **`ParseConfigFile`**: Reads key-value pairs (separated by `=` or `:`) from provider configuration files, skipping comment lines starting with `#` [sherpa-onnx/csrc/session.cc:48-104](). Keys prefixed with `"SessionConfig."` have their prefix stripped and are forwarded directly to `Ort::SessionOptions::AddConfigEntry` [sherpa-onnx/csrc/session.cc:58-60]().
- **`StringToProvider`**: Maps string identifiers to the internal `Provider` enumeration defined in `sherpa-onnx/csrc/provider.h` [sherpa-onnx/csrc/provider.h:17-27]() and implemented in `sherpa-onnx/csrc/provider.cc` [sherpa-onnx/csrc/provider.cc:15-40]().

Sources:
- `sherpa-onnx/csrc/session.cc:28-142`
- `sherpa-onnx/csrc/provider.cc:15-40`
- `sherpa-onnx/csrc/provider.h:17-27`

---

## 2. Execution Provider Selection and Session Data Flow

The session manager maps requested provider strings to the `Provider` enum via `StringToProvider` [sherpa-onnx/csrc/provider.cc:15-40]() and attaches the appropriate execution provider factory to `Ort::SessionOptions`.

### Supported Execution Providers

| Provider Name | Target Hardware | Implementation / Append Method |
|---|---|---|
| `cpu` | CPU | Default ORT execution [sherpa-onnx/csrc/provider.cc:18-19]() |
| `cuda` | NVIDIA GPU | `AppendCudaProviderV2` / `OrtSessionOptionsAppendExecutionProvider_CUDA_V2` [sherpa-onnx/csrc/session.cc:169-195]() |
| `tensorrt` | NVIDIA TensorRT | Appends TensorRT EP with fallback handling via `OrtStatusFailure` [sherpa-onnx/csrc/session.cc:38-46]() |
| `coreml` | Apple Silicon / iOS | Appended if ORT API version >= 15 via `coreml_provider_factory.h` [sherpa-onnx/csrc/session.cc:19-22]() |
| `directml` | Windows DirectX 12 | Appended via `dml_provider_factory.h` on Windows [sherpa-onnx/csrc/session.cc:28-30]() |
| `nnapi` | Android NPU/CPU | Appended via `nnapi_provider_factory.h` (`__ANDROID_API__ >= 27`) [sherpa-onnx/csrc/session.cc:24-26]() |
| `spacemit` | SpacemiT RISC-V | Loaded via `spacemit_ort_env.h` and custom EP libraries [cmake/onnxruntime-linux-riscv64-spacemit.cmake:62-83](), [sherpa-onnx/csrc/session.cc:32-34]() |
| `openvino` | Intel OpenVINO | Appended via OpenVINO execution provider factory [sherpa-onnx/csrc/provider.cc:34-35]() |

### Diagram: Session Initialization to Code Entities

Title: "Session Initialization and Execution Provider Mapping"
```mermaid
graph TD
    Config["OfflineRecognizerConfig"] --> GetOpts["GetSessionOptionsImpl"]
    GetOpts --> Split["SplitProviderAndConfig"]
    Split --> Parse["ParseConfigFile"]
    Split --> StrProv["StringToProvider"]
    StrProv --> SwitchEP{"ProviderEnum"}
    SwitchEP -- "kCUDA" --> AppendCuda["AppendCudaProviderV2"]
    SwitchEP -- "kCoreML" --> AppendCoreML["coreml_provider_factory.h"]
    SwitchEP -- "kDirectML" --> AppendDML["dml_provider_factory.h"]
    SwitchEP -- "kSpacemiT" --> AppendSpace["spacemit_ort_env.h"]
    SwitchEP -- "kCPU" --> DefaultCPU["DefaultCPUExecution"]
    AppendCuda --> ReturnOpts["Ort::SessionOptions"]
    AppendCoreML --> ReturnOpts
    AppendDML --> ReturnOpts
    AppendSpace --> ReturnOpts
    DefaultCPU --> ReturnOpts
```
Sources:
- `sherpa-onnx/csrc/session.cc:28-203`
- `sherpa-onnx/csrc/provider.cc:15-40`
- `sherpa-onnx/csrc/provider.h:17-27`
- `cmake/onnxruntime-linux-riscv64-spacemit.cmake:62-83`

---

## 3. NPU-Specific Backends and Integration Strategies

For hardware accelerators requiring specialized runtimes outside standard ONNX Runtime EPs, `sherpa-onnx` implements dedicated backend wrappers.

### Rockchip RKNN
- **Integration**: Uses direct `rknn_context` handles managed in online recognizers and model wrappers such as `OnlineZipformerTransducerModelRknn::Impl` [sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:31-48]() and `OnlineZipformerCtcModelRknn::Impl` [sherpa-onnx/csrc/rknn/online-zipformer-ctc-model-rknn.cc:31-38]().
- **Concurrency**: Manages thread safety using blocking queues (`ContextBlockingQueueRknn`) to share context instances safely across execution threads [sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:178-209]().

### Qualcomm QNN
- **Integration**: Managed via `QnnBackend` and `QnnModel` classes (`sherpa-onnx/csrc/qnn/qnn-backend.h`, `sherpa-onnx/csrc/qnn/qnn-model.h`), supporting direct context binaries to speed up initialization.
- **Models**: Implemented for SenseVoice, Paraformer, Whisper, and Zipformer models (`OfflineSenseVoiceModelQnn`, `OfflineParaformerModelQnn`).

### Huawei Ascend (CANN Runtime)
- **Integration**: Bypasses ORT to interface directly with Ascend CANN driver APIs (`aclmdlExecute`, `aclrtMemcpy`, `aclrtSetCurrentContext`, `aclrtSetDevice`) [sherpa-onnx/csrc/ascend/offline-sense-voice-model-ascend.cc:55-117]().
- **Lifecycle**: Manages contexts explicitly with `aclrtSetDevice` and `AclContext` under `std::mutex` synchronization [sherpa-onnx/csrc/ascend/offline-sense-voice-model-ascend.cc:58-62](), [sherpa-onnx/csrc/ascend/offline-sense-voice-model-ascend.cc:136-146]().

### Axera / axcl
- **Integration**: Interfaces with Axera AXCL runtime APIs for NPU acceleration, handling device memory allocation and execution calls.

### SpacemiT RISC-V
- **Integration**: Links against custom SpacemiT ONNX Runtime builds (`spacemit-ort`) and `libspacemit_ep.so` [cmake/onnxruntime-linux-riscv64-spacemit.cmake:16-83]().
- **Environment Initialization**: Initialized via `spacemit_ort_env.h` to configure thread affinity and global options [sherpa-onnx/csrc/session.cc:32-34]().

### Diagram: NPU Backend Architecture and Code Mapping

Title: "NPU Backend Dispatcher and Implementation Binding"
```mermaid
graph TD
    ModelConfig["OfflineModelConfig"] --> ModelFactory{"OfflineRecognizerImpl"}
    ModelFactory -- "provider=rknn" --> RKNNImpl["OnlineZipformerTransducerModelRknn::Impl"]
    ModelFactory -- "provider=qnn" --> QNNImpl["QnnModel"]
    ModelFactory -- "provider=ascend" --> AscendImpl["OfflineSenseVoiceModelAscend::Impl"]
    ModelFactory -- "provider=spacemit" --> SpacemiTImpl["SpacemiTExecutionProvider"]
    
    RKNNImpl --> RKNNExec["rknn_run"]
    QNNImpl --> QNNExec["QnnModel::Run"]
    AscendImpl --> AscendExec["aclmdlExecute"]
    SpacemiTImpl --> SpacemiTExec["Ort::SessionOptions"]
```
Sources:
- `sherpa-onnx/csrc/session.cc:32-34`
- `sherpa-onnx/csrc/ascend/offline-sense-voice-model-ascend.cc:55-117`
- `cmake/onnxruntime-linux-riscv64-spacemit.cmake:62-83`
- `sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:31-185`

---

## 4. Testing and Configuration Passthrough

Session option parsing and environment options are extensively verified via unit tests in `sherpa-onnx/csrc/session-test.cc` [sherpa-onnx/csrc/session-test.cc:1-190](). 
- **Config Passthrough**: Tests ensure that `"SessionConfig."` prefixed entries correctly populate session config entries while ignoring comments and invalid lines [sherpa-onnx/csrc/session-test.cc:93-126]().
- **CUDA Options**: Validates `BuildCudaProviderOptions` fallback behavior and argument mapping across different cuDNN convolution algorithm search options [sherpa-onnx/csrc/session-test.cc:128-161]().

Sources:
- `sherpa-onnx/csrc/session-test.cc:93-190`

---

# Page: Language Models, Punctuation, and Post-Processing

# Language Models, Punctuation, and Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/export-nemo-canary-180m-flash.yaml](.github/workflows/export-nemo-canary-180m-flash.yaml)
- [android/SherpaOnnxSpeakerIdentification/app/src/main/java/com/k2fsa/sherpa/onnx/speaker/identification/Speaker.kt](android/SherpaOnnxSpeakerIdentification/app/src/main/java/com/k2fsa/sherpa/onnx/speaker/identification/Speaker.kt)
- [kotlin-api-examples/faked-log.kt](kotlin-api-examples/faked-log.kt)
- [python-api-examples/offline-funasr-nano-decode-files.py](python-api-examples/offline-funasr-nano-decode-files.py)
- [python-api-examples/two-pass-speech-recognition-from-microphone.py](python-api-examples/two-pass-speech-recognition-from-microphone.py)
- [scripts/nemo/canary/export_onnx_180m_flash.py](scripts/nemo/canary/export_onnx_180m_flash.py)
- [scripts/nemo/canary/run_180m_flash.sh](scripts/nemo/canary/run_180m_flash.sh)
- [scripts/nemo/canary/test_180m_flash.py](scripts/nemo/canary/test_180m_flash.py)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/test-onnx-ctc-non-streaming.py](scripts/nemo/fast-conformer-hybrid-transducer-ctc/test-onnx-ctc-non-streaming.py)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/test-onnx-transducer-non-streaming.py](scripts/nemo/fast-conformer-hybrid-transducer-ctc/test-onnx-transducer-non-streaming.py)
- [scripts/nemo/parakeet-tdt-0.6b-v2/test_onnx.py](scripts/nemo/parakeet-tdt-0.6b-v2/test_onnx.py)
- [scripts/text2token.py](scripts/text2token.py)
- [sherpa-onnx/csrc/context-graph-test.cc](sherpa-onnx/csrc/context-graph-test.cc)
- [sherpa-onnx/csrc/context-graph.cc](sherpa-onnx/csrc/context-graph.cc)
- [sherpa-onnx/csrc/context-graph.h](sherpa-onnx/csrc/context-graph.h)
- [sherpa-onnx/csrc/file-utils.cc](sherpa-onnx/csrc/file-utils.cc)
- [sherpa-onnx/csrc/file-utils.h](sherpa-onnx/csrc/file-utils.h)
- [sherpa-onnx/csrc/offline-canary-model-config.cc](sherpa-onnx/csrc/offline-canary-model-config.cc)
- [sherpa-onnx/csrc/offline-canary-model-config.h](sherpa-onnx/csrc/offline-canary-model-config.h)
- [sherpa-onnx/csrc/offline-canary-model.h](sherpa-onnx/csrc/offline-canary-model.h)
- [sherpa-onnx/csrc/offline-funasr-nano-model-config.cc](sherpa-onnx/csrc/offline-funasr-nano-model-config.cc)
- [sherpa-onnx/csrc/offline-funasr-nano-model-config.h](sherpa-onnx/csrc/offline-funasr-nano-model-config.h)
- [sherpa-onnx/csrc/offline-funasr-nano-model.cc](sherpa-onnx/csrc/offline-funasr-nano-model.cc)
- [sherpa-onnx/csrc/offline-lm-config.cc](sherpa-onnx/csrc/offline-lm-config.cc)
- [sherpa-onnx/csrc/offline-lm-config.h](sherpa-onnx/csrc/offline-lm-config.h)
- [sherpa-onnx/csrc/offline-lm.cc](sherpa-onnx/csrc/offline-lm.cc)
- [sherpa-onnx/csrc/offline-lm.h](sherpa-onnx/csrc/offline-lm.h)
- [sherpa-onnx/csrc/offline-recognizer-canary-impl-test.cc](sherpa-onnx/csrc/offline-recognizer-canary-impl-test.cc)
- [sherpa-onnx/csrc/offline-recognizer-canary-impl.h](sherpa-onnx/csrc/offline-recognizer-canary-impl.h)
- [sherpa-onnx/csrc/offline-rnn-lm.cc](sherpa-onnx/csrc/offline-rnn-lm.cc)
- [sherpa-onnx/csrc/offline-rnn-lm.h](sherpa-onnx/csrc/offline-rnn-lm.h)
- [sherpa-onnx/csrc/offline-tts-supertonic-impl.h](sherpa-onnx/csrc/offline-tts-supertonic-impl.h)
- [sherpa-onnx/csrc/online-cnn-bilstm-model.cc](sherpa-onnx/csrc/online-cnn-bilstm-model.cc)
- [sherpa-onnx/csrc/online-cnn-bilstm-model.h](sherpa-onnx/csrc/online-cnn-bilstm-model.h)
- [sherpa-onnx/csrc/online-lm-config.cc](sherpa-onnx/csrc/online-lm-config.cc)
- [sherpa-onnx/csrc/online-lm-config.h](sherpa-onnx/csrc/online-lm-config.h)
- [sherpa-onnx/csrc/online-lm.cc](sherpa-onnx/csrc/online-lm.cc)
- [sherpa-onnx/csrc/online-lm.h](sherpa-onnx/csrc/online-lm.h)
- [sherpa-onnx/csrc/online-punctuation-cnn-bilstm-impl.h](sherpa-onnx/csrc/online-punctuation-cnn-bilstm-impl.h)
- [sherpa-onnx/csrc/online-punctuation-impl.cc](sherpa-onnx/csrc/online-punctuation-impl.cc)
- [sherpa-onnx/csrc/online-punctuation-impl.h](sherpa-onnx/csrc/online-punctuation-impl.h)
- [sherpa-onnx/csrc/online-punctuation-model-config.cc](sherpa-onnx/csrc/online-punctuation-model-config.cc)
- [sherpa-onnx/csrc/online-punctuation-model-config.h](sherpa-onnx/csrc/online-punctuation-model-config.h)
- [sherpa-onnx/csrc/online-punctuation.cc](sherpa-onnx/csrc/online-punctuation.cc)
- [sherpa-onnx/csrc/online-punctuation.h](sherpa-onnx/csrc/online-punctuation.h)
- [sherpa-onnx/csrc/online-rnn-lm.cc](sherpa-onnx/csrc/online-rnn-lm.cc)
- [sherpa-onnx/csrc/online-rnn-lm.h](sherpa-onnx/csrc/online-rnn-lm.h)
- [sherpa-onnx/csrc/sentence-piece-tokenizer-test.cc](sherpa-onnx/csrc/sentence-piece-tokenizer-test.cc)
- [sherpa-onnx/csrc/sentence-piece-tokenizer.cc](sherpa-onnx/csrc/sentence-piece-tokenizer.cc)
- [sherpa-onnx/csrc/sentence-piece-tokenizer.h](sherpa-onnx/csrc/sentence-piece-tokenizer.h)
- [sherpa-onnx/csrc/sherpa-onnx-online-punctuation.cc](sherpa-onnx/csrc/sherpa-onnx-online-punctuation.cc)
- [sherpa-onnx/csrc/symbol-table.cc](sherpa-onnx/csrc/symbol-table.cc)
- [sherpa-onnx/csrc/symbol-table.h](sherpa-onnx/csrc/symbol-table.h)
- [sherpa-onnx/csrc/text-utils-test.cc](sherpa-onnx/csrc/text-utils-test.cc)
- [sherpa-onnx/csrc/text-utils.cc](sherpa-onnx/csrc/text-utils.cc)
- [sherpa-onnx/csrc/text-utils.h](sherpa-onnx/csrc/text-utils.h)
- [sherpa-onnx/csrc/utils.cc](sherpa-onnx/csrc/utils.cc)
- [sherpa-onnx/jni/audio-tagging.cc](sherpa-onnx/jni/audio-tagging.cc)
- [sherpa-onnx/jni/common.h](sherpa-onnx/jni/common.h)
- [sherpa-onnx/jni/keyword-spotter.cc](sherpa-onnx/jni/keyword-spotter.cc)
- [sherpa-onnx/jni/offline-punctuation.cc](sherpa-onnx/jni/offline-punctuation.cc)
- [sherpa-onnx/jni/offline-speech-denoiser.cc](sherpa-onnx/jni/offline-speech-denoiser.cc)
- [sherpa-onnx/jni/offline-tts.cc](sherpa-onnx/jni/offline-tts.cc)
- [sherpa-onnx/jni/online-punctuation.cc](sherpa-onnx/jni/online-punctuation.cc)
- [sherpa-onnx/jni/online-recognizer.cc](sherpa-onnx/jni/online-recognizer.cc)
- [sherpa-onnx/jni/speaker-embedding-extractor.cc](sherpa-onnx/jni/speaker-embedding-extractor.cc)
- [sherpa-onnx/jni/spoken-language-identification.cc](sherpa-onnx/jni/spoken-language-identification.cc)
- [sherpa-onnx/jni/voice-activity-detector.cc](sherpa-onnx/jni/voice-activity-detector.cc)
- [sherpa-onnx/jni/wave-reader.cc](sherpa-onnx/jni/wave-reader.cc)
- [sherpa-onnx/kotlin-api/Tts.kt](sherpa-onnx/kotlin-api/Tts.kt)
- [sherpa-onnx/python/csrc/offline-funasr-nano-model-config.cc](sherpa-onnx/python/csrc/offline-funasr-nano-model-config.cc)
- [sherpa-onnx/python/csrc/offline-lm-config.cc](sherpa-onnx/python/csrc/offline-lm-config.cc)
- [sherpa-onnx/python/csrc/online-lm-config.cc](sherpa-onnx/python/csrc/online-lm-config.cc)
- [sherpa-onnx/python/sherpa_onnx/cli.py](sherpa-onnx/python/sherpa_onnx/cli.py)
- [sherpa-onnx/python/sherpa_onnx/utils.py](sherpa-onnx/python/sherpa_onnx/utils.py)
- [sherpa-onnx/python/tests/test_text2token.py](sherpa-onnx/python/tests/test_text2token.py)

</details>



## Purpose and Scope

This page covers the core C++ subsystems in `sherpa-onnx` responsible for enhancing raw automatic speech recognition (ASR) outputs and preparing text for downstream applications or text-to-speech (TTS) pipelines. It details neural language model (NN-LM) rescoring, online and offline punctuation restoration, symbol tables and tokenization management, inverse text normalization (ITN), homophone correction, context graph hotword biasing, and offline diacritization.

Sources:
- [sherpa-onnx/csrc/online-rnn-lm.cc:24-140]()
- [sherpa-onnx/csrc/symbol-table.h:26-85]()
- [sherpa-onnx/csrc/text-utils.h:25-167]()

---

## Language Model Rescoring

`sherpa-onnx` provides neural language model rescoring to improve ASR decoding accuracy by combining acoustic scores with language model priors. Two primary strategies are implemented:

- **Shallow Fusion**: Incremental online scoring integrated into streaming decoders (e.g., Transducers), updating hypothesis scores during beam search [sherpa-onnx/csrc/online-rnn-lm.cc:35-70]().
- **Classic Rescoring**: Offline or chunked post-processing of completed or partial hypothesis chunks using batch sequence scoring [sherpa-onnx/csrc/online-rnn-lm.cc:73-123]().

### Core Interface and Implementation

The `OnlineRnnLM` class encapsulates an ONNX Runtime model session (`Ort::Session`) for RNN-LM inference [sherpa-onnx/csrc/online-rnn-lm.cc:165-184]().

- `ComputeLMScoreSF(...)`: Performs shallow fusion by evaluating the probability of the latest token given past history and updating hypothesis probabilities [sherpa-onnx/csrc/online-rnn-lm.cc:35-70]().
- `ComputeLMScore(...)`: Evaluates token chunks for classic hypothesis rescoring [sherpa-onnx/csrc/online-rnn-lm.cc:73-123]().
- `ScoreToken(...)`: Executes the underlying ONNX graph with input tokens and recurrent states (`Ort::Value`), returning updated logits and next states [sherpa-onnx/csrc/online-rnn-lm.cc:125-140]().

Look-Ahead Decoding Rescoring (LODR) is optionally integrated via `LodrFst` to inject finite-state transducer biasing during rescoring [sherpa-onnx/csrc/online-rnn-lm.cc:41-43](), [sherpa-onnx/csrc/online-rnn-lm.cc:51-59]().

### Diagram: Natural Language Space to Code Entity Space (LM Rescoring)

```mermaid
flowchart TD
    StreamingHypothesis["StreamingHypothesis"] --> OnlineRnnLMImplComputeLMScoreSF["OnlineRnnLM::Impl::ComputeLMScoreSF"]
    HypothesesChunk["HypothesesChunk"] --> OnlineRnnLMImplComputeLMScore["OnlineRnnLM::Impl::ComputeLMScore"]
    OnlineRnnLMImplComputeLMScoreSF --> OnlineRnnLMImplScoreToken["OnlineRnnLM::Impl::ScoreToken"]
    OnlineRnnLMImplComputeLMScore --> OnlineRnnLMImplScoreToken
    OnlineRnnLMImplScoreToken --> OrtSessionRun["Ort::Session::Run"]
    OrtSessionRun --> LodrFstComputeScore["LodrFst::ComputeScore"]
```
Sources:
- [sherpa-onnx/csrc/online-rnn-lm.cc:24-140]()

---

## Punctuation Restoration

Punctuation restoration modules insert missing punctuation marks and correct casing to format raw ASR transcripts.

### Online and Offline Punctuation

- **Online Punctuation**: Powered by `OnlinePunctuationCNNBiLSTMImpl` using a streaming CNN-BiLSTM architecture [sherpa-onnx/csrc/online-punctuation-cnn-bilstm-impl.h:32-116](). It processes incoming token IDs incrementally using BPE tokenization.
- **Offline Punctuation**: Utilizes CT-Transformer models for batch document processing, splitting transcripts into segments and accumulating punctuation labels across context windows.

Sources:
- [sherpa-onnx/csrc/online-punctuation-cnn-bilstm-impl.h:32-116]()

### Diagram: Natural Language Space to Code Entity Space (Punctuation)

```mermaid
flowchart TD
    RawASRStream["RawASRStream"] --> OnlinePunctuationCNNBiLSTMImplAddPunctuationWithCase["OnlinePunctuationCNNBiLSTMImpl::AddPunctuationWithCase"]
    OfflineDocumentTranscript["OfflineDocumentTranscript"] --> OfflinePunctuationImplAddPunctuation["OfflinePunctuationImpl::AddPunctuation"]
    OnlinePunctuationCNNBiLSTMImplAddPunctuationWithCase --> OnlineCNNBiLSTMModelForward["OnlineCNNBiLSTMModel::Forward"]
    OfflinePunctuationImplAddPunctuation --> OfflineCtTransformerModelForward["OfflineCtTransformerModel::Forward"]
    OnlineCNNBiLSTMModelForward --> SymbolTableAndBPETokenization["SymbolTable & BPE Tokenization"]
    OfflineCtTransformerModelForward --> SymbolTableAndBPETokenization
```
Sources:
- [sherpa-onnx/csrc/online-punctuation-cnn-bilstm-impl.h:32-116]()

---

## Symbol Tables, Tokenization, and Hotwords

Symbol tables manage the bidirectional mapping between string tokens and integer token IDs required by acoustic and language models.

### `SymbolTable` Implementation

The `SymbolTable` class parses text-based vocabulary files containing `symbol ID` pairs [sherpa-onnx/csrc/symbol-table.h:26-85](), [sherpa-onnx/csrc/symbol-table.cc:109-151]().

- **Byte BPE (BBPE)**: Automatically detects byte-level subword encodings (`IsByteBPE`) [sherpa-onnx/csrc/symbol-table.cc:55-105]().
- **Byte Fallback**: Supports models with byte fallbacks (e.g., `<0x00>` to `<0xFF>` ranges) to decode arbitrary byte sequences safely [sherpa-onnx/csrc/symbol-table.cc:173-179]().
- **Lookup Operators**: Provides constant-time indexing via `operator[](int32_t id)` and `operator[](const std::string &sym)` [sherpa-onnx/csrc/symbol-table.cc:191-221]().
- **Text Utilities**: Unicode normalization (NFC via `NormalizeNfc`), string splitting (`SplitStringToVector`, `SplitStringAndTrim`), and JSON string quoting (`QuoteJsonString`) are provided in `sherpa-onnx/csrc/text-utils.cc` and `sherpa-onnx/csrc/text-utils.h` [sherpa-onnx/csrc/text-utils.h:25-167](), [sherpa-onnx/csrc/text-utils.cc:35-76]().

Sources:
- [sherpa-onnx/csrc/symbol-table.h:26-85]()
- [sherpa-onnx/csrc/symbol-table.cc:109-221]()
- [sherpa-onnx/csrc/text-utils.h:25-167]()
- [sherpa-onnx/csrc/text-utils.cc:35-76]()

### Hotword Encoding and Context Graphs

Hotwords and biasing phrases are compiled into token sequences via `EncodeHotwords` and `EncodeKeywords` [sherpa-onnx/csrc/offline-recognizer-transducer-nemo-impl.h:119-159]() and structured using `ContextGraph` to guide beam search decoding towards specialized vocabulary. Asset and file loading supporting Android assets and cross-platform files is handled via `ReadFile` and `OpenInputFile` [sherpa-onnx/csrc/file-utils.cc:27-118]().

Sources:
- [sherpa-onnx/csrc/offline-recognizer-transducer-nemo-impl.h:119-159]()
- [sherpa-onnx/csrc/file-utils.cc:27-118]()

---

## Post-Processing Utilities

### Homophone Replacer and Inverse Text Normalization (ITN)

- **Homophone Replacer**: Corrects common substitution errors in Chinese ASR outputs by matching contextual homophones using lexicon rules [sherpa-onnx/csrc/homophone-replacer.cc:88-132]().
- **ITN**: Normalizes spoken-form tokens into written numeric and alphanumeric expressions via FST normalization engines.

### Offline Diacritization

- Restores diacritical marks for scripts such as Arabic via `OfflineDiacritization`, managing model execution streams through the unified C and JNI interfaces [sherpa-onnx/jni/CMakeLists.txt:18-18]().

Sources:
- [sherpa-onnx/jni/CMakeLists.txt:13-35]()
- [sherpa-onnx/csrc/homophone-replacer.cc:88-132]()

---

## Summary of Key Code Entities

| Subsystem | Primary Class / Function | Implementation Files |
|---|---|---|
| Online RNN-LM | `OnlineRnnLM` | [sherpa-onnx/csrc/online-rnn-lm.cc:24-140]() |
| Symbol Table | `SymbolTable` | [sherpa-onnx/csrc/symbol-table.h:26-85](), [sherpa-onnx/csrc/symbol-table.cc:109-221]() |
| Online Punctuation | `OnlinePunctuationCNNBiLSTMImpl` | [sherpa-onnx/csrc/online-punctuation-cnn-bilstm-impl.h:32-116]() |
| Hotword Encoding | `EncodeHotwords` | [sherpa-onnx/csrc/offline-recognizer-transducer-nemo-impl.h:119-159]() |
| Homophone Replacer | `HomophoneReplacer::Impl` | [sherpa-onnx/csrc/homophone-replacer.cc:88-132]() |
| Text Utilities | `NormalizeNfc`, `QuoteJsonString` | [sherpa-onnx/csrc/text-utils.h:25-167](), [sherpa-onnx/csrc/text-utils.cc:35-76]() |

Sources:
- [sherpa-onnx/csrc/online-rnn-lm.cc:24-140]()
- [sherpa-onnx/csrc/symbol-table.h:26-85]()
- [sherpa-onnx/csrc/symbol-table.cc:109-221]()
- [sherpa-onnx/csrc/online-punctuation-cnn-bilstm-impl.h:32-116]()
- [sherpa-onnx/csrc/offline-recognizer-transducer-nemo-impl.h:119-159]()
- [sherpa-onnx/csrc/homophone-replacer.cc:88-132]()
- [sherpa-onnx/csrc/text-utils.h:25-167]()
- [sherpa-onnx/csrc/text-utils.cc:35-76]()

---

# Page: Public API Layers

# Public API Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/c-api.yaml](.github/workflows/c-api.yaml)
- [.github/workflows/cxx-api.yaml](.github/workflows/cxx-api.yaml)
- [.gitignore](.gitignore)
- [c-api-examples/CMakeLists.txt](c-api-examples/CMakeLists.txt)
- [cxx-api-examples/CMakeLists.txt](cxx-api-examples/CMakeLists.txt)
- [sherpa-onnx/c-api/c-api.cc](sherpa-onnx/c-api/c-api.cc)
- [sherpa-onnx/c-api/c-api.h](sherpa-onnx/c-api/c-api.h)
- [sherpa-onnx/c-api/cxx-api.cc](sherpa-onnx/c-api/cxx-api.cc)
- [sherpa-onnx/c-api/cxx-api.h](sherpa-onnx/c-api/cxx-api.h)
- [sherpa-onnx/c-api/sherpa-onnx-symbols-c.exp](sherpa-onnx/c-api/sherpa-onnx-symbols-c.exp)

</details>



This page provides a high-level overview of the public-facing API layers that wrap the `sherpa-onnx` C++ core library (`sherpa-onnx/csrc/`) [sherpa-onnx/c-api/c-api.h:4-11](). The goal is to expose the full functionality of the speech and audio processing algorithms through stable, well-defined interfaces accessible from a wide variety of programming languages and environments.

To achieve broad compatibility and maintain a stable Application Binary Interface (ABI), `sherpa-onnx` provides a core **C API** (`sherpa-onnx/c-api/c-api.h`) as the foundational interoperability layer [sherpa-onnx/c-api/c-api.h:4-11](). On top of this stable C interface, there is a modern **C++ RAII wrapper** (`sherpa-onnx/c-api/cxx-api.h`) that supplies convenient resource management and idiomatic C++ interfaces [sherpa-onnx/c-api/cxx-api.h:4-19](). Building on these layers, the project offers robust language bindings for many popular programming languages.

---

### Architecture Overview

The public API architecture adopts a layered design, clearly separating the internal C++ engine implementation (`sherpa-onnx/csrc/`) from the external language bindings [sherpa-onnx/c-api/c-api.h:4-11](). This organization ensures minimal coupling and a stable ABI boundary at the C API level (`SherpaOnnxGetVersionStr`, `SherpaOnnxCreateOnlineRecognizer`), which serves as the core integration point for other languages [sherpa-onnx/c-api/c-api.h:131-138]().

Diagram 1: sherpa-onnx Public API Layering
```mermaid
graph TD
    subgraph "Language_Bindings_Space"
        PY["pybind11\nsherpa_onnx/python/"]
        JV["JNI Bridge\nsherpa-onnx/java/"]
        SW["Swift Bridging\nsherpa-onnx/swift/"]
        GO["CGO\nscripts/go/sherpa_onnx.go"]
        RS["FFI Crate\nsherpa-onnx-sys"]
        CS["P/Invoke\nscripts/dotnet/"]
        FL["Dart FFI\nsherpa-onnx/flutter/"]
        JS["Node Addon / WASM\nsherpa-onnx/nodejs/"]
        PS["Object Pascal\nsherpa_onnx.pas"]
    end

    subgraph "Stable_Interface_Space"
        CXXW["C++ RAII Wrapper\nsherpa-onnx/c-api/cxx-api.h\n(sherpa_onnx::cxx)"]
        CAPI["C API\nsherpa-onnx/c-api/c-api.h\n(SherpaOnnxAPI)"]
    end

    subgraph "Core_Engine_Space"
        CORE["C++ Core Engine\nsherpa-onnx/csrc/\n(OnlineRecognizer, OfflineTts)"]
    end

    PY --> CAPI
    JV --> CAPI
    SW --> CAPI
    GO --> CAPI
    RS --> CAPI
    CS --> CAPI
    FL --> CAPI
    JS --> CAPI
    PS --> CAPI
    CXXW --> CAPI
    CAPI --> CORE
```
Sources: [sherpa-onnx/c-api/c-api.h:4-69](), [sherpa-onnx/c-api/cxx-api.h:4-43](), [sherpa-onnx/c-api/c-api.cc:21-43]()

This diagram highlights:
- The **C++ Core** (`sherpa-onnx/csrc/`) implements all speech and audio models and algorithms [sherpa-onnx/c-api/c-api.cc:21-43]().
- The **C API** (`sherpa-onnx/c-api/c-api.h`) wraps the core into a stable ABI suitable for multiple languages [sherpa-onnx/c-api/c-api.h:4-11]().
- The **C++ Wrapper** (`sherpa-onnx/c-api/cxx-api.h`) offers safer, RAII-based resource management and idiomatic C++ interfaces [sherpa-onnx/c-api/cxx-api.h:4-19]().
- Each **language binding** consumes the C API, often adding language-specific idiomatic wrappers or integration patterns.

Sources:
- [sherpa-onnx/c-api/c-api.h:4-69]()
- [sherpa-onnx/c-api/cxx-api.h:4-43]()
- [sherpa-onnx/c-api/c-api.cc:21-43]()

---

### C API and C++ RAII Wrapper (cxx-api)

#### C API

The core stable API is defined in `sherpa-onnx/c-api/c-api.h` and implemented in `sherpa-onnx/c-api/c-api.cc` [sherpa-onnx/c-api/c-api.h:4-11](), [sherpa-onnx/c-api/c-api.cc:1-5](). It provides a flat, opaque pointer-based interface exposing all major functionality [sherpa-onnx/c-api/c-api.h:35-45]().

Key features include:
- **Explicit Lifecycle Management**: Objects such as recognizers (`SherpaOnnxOnlineRecognizer`), streams (`SherpaOnnxOnlineStream`), and results are allocated and freed via explicit `Create` and `Destroy` functions (e.g., `SherpaOnnxCreateOnlineRecognizer()` and `SherpaOnnxDestroyOnlineRecognizer()`) [sherpa-onnx/c-api/c-api.h:35-45]().
- **Stable ABI**: Uses plain C types and export macros (`SHERPA_ONNX_API`) to guarantee binary compatibility across compilers and platforms [sherpa-onnx/c-api/c-api.h:80-108]().
- **Wide Feature Coverage**: Encompasses streaming and non-streaming ASR, TTS, VAD, keyword spotting, speaker identification, diarization, audio tagging, speech enhancement, punctuation, and more [sherpa-onnx/c-api/c-api.h:12-34](), [sherpa-onnx/c-api/c-api.cc:21-44]().

#### C++ RAII Wrapper

The C++ wrapper declared in `sherpa-onnx/c-api/cxx-api.h` and implemented in `sherpa-onnx/c-api/cxx-api.cc` wraps the C API in safe, easy-to-use RAII classes [sherpa-onnx/c-api/cxx-api.h:4-19](), [sherpa-onnx/c-api/cxx-api.cc:1-4]().

Highlights:
- **RAII Handles**: Wrapper classes (such as `OnlineRecognizer` and `OnlineStream`) use the `MoveOnly` template base to ensure automatic release of underlying C handles when objects go out of scope [sherpa-onnx/c-api/cxx-api.h:8-19](), [sherpa-onnx/c-api/cxx-api.cc:50-55]().
- **Idiomatic C++ Configs**: Configuration structs use `std::string`, `std::vector`, and sensible defaults vs. the C style with raw pointers and `memset` [sherpa-onnx/c-api/cxx-api.h:11-19](), [sherpa-onnx/c-api/cxx-api.cc:78-140]().
- **Automatic Lifetime of Results**: Converts C results into standard C++ containers like `std::vector` and `std::string`, eliminating manual memory management [sherpa-onnx/c-api/cxx-api.h:15-19](), [sherpa-onnx/c-api/cxx-api.cc:188-205]().

| Feature | C API (`c-api.h`) | C++ Wrapper (`cxx-api.h`) |
| :--- | :--- | :--- |
| **Object handles** | Opaque pointers | Move-only RAII classes |
| **Resource management** | Manual `Create`/`Destroy` calls | Automatic via destructors |
| **Configurations** | C structs + `memset` | C++ structs with defaults |
| **Result management** | Manual free/destroy calls | Returned as C++ objects |

For detailed reference, memory conventions, config mapping, and usage examples, see [C API and C++ Wrapper (cxx-api)](#3.1).

Sources:
- [sherpa-onnx/c-api/c-api.h:71-152]()
- [sherpa-onnx/c-api/c-api.cc:57-191]()
- [sherpa-onnx/c-api/cxx-api.h:55-224]()
- [sherpa-onnx/c-api/cxx-api.cc:4-213]()

---

### Language Bindings

All higher-level language bindings build on top of the stable C API, guaranteeing ABI stability and broad platform support [sherpa-onnx/c-api/c-api.h:4-11]().

Diagram 2: Mapping High-Level API Objects to C API Entities
```mermaid
graph LR
    subgraph "High_Level_Language_Space"
        OBJ["OnlineRecognizer"]
        STREAM["OnlineStream"]
    end

    subgraph "C_API_Entity_Space"
        COBJ["SherpaOnnxOnlineRecognizer*\n(c-api.cc)"]
        CSTREAM["SherpaOnnxOnlineStream*\n(c-api.cc)"]
        F_CREATE["SherpaOnnxCreateOnlineRecognizer()\n(c-api.h)"]
        F_GET["SherpaOnnxGetOnlineStreamResult()\n(c-api.h)"]
    end

    OBJ -- "Manages" --> COBJ
    STREAM -- "Manages" --> CSTREAM
    OBJ -- "Calls" --> F_CREATE
    STREAM -- "Retrieves via" --> F_GET
```
Sources: [sherpa-onnx/c-api/c-api.h:131-210](), [sherpa-onnx/c-api/cxx-api.h:49-54](), [sherpa-onnx/c-api/cxx-api.cc:141-151]()

#### Overview of Key Language Bindings

- **Python Bindings**: Uses pybind11 to wrap the C API, providing native Python classes within the `sherpa_onnx` package. Implements full pipelines including subtitle generation, WebSocket servers, microphone streaming, speaker identification, and VAD+ASR pipelines. For details, see [Python Bindings](#3.2).

- **Java / Kotlin / Android API (JNI)**: Integrates via JNI bridge exposing native interfaces to Java and Kotlin. API uses a `ptr: Long` native handle pattern. Supports Android apps with examples covering WearOS, speaker diarization, spoken language ID, KWS, and QNN acceleration. For details, see [Java / Kotlin / Android API (JNI)](#3.3).

- **Swift API (macOS and iOS)**: Provides Swift wrappers with bridging headers. Includes Swift and SwiftUI examples for ASR, TTS, 2-pass decoding, subtitle generation, and language ID. Supports XCFramework packaging and Swift Package Manager integration (`Package.swift`). For details, see [Swift API (macOS and iOS)](#3.4).

- **Go Bindings**: CGO-based bindings implemented in `scripts/go/sherpa_onnx.go`. Manages memory explicitly with `Delete()` calls. Supports multi-architecture shared libraries and extensive examples for ASR, TTS, VAD, and speaker tasks. For details, see [Go Bindings](#3.5).

- **Rust Bindings**: Two crates: `sherpa-onnx-sys` for raw FFI and `sherpa-onnx` for safe wrappers. Covers all major tasks and supports Android linking. Configured via `build.rs` and `Cargo.toml`. For details, see [Rust Bindings](#3.6).

- **.NET (C#) Bindings**: Uses P/Invoke DLL loading pattern located under `scripts/dotnet/`. Covers offline/online ASR, multiple TTS engines (Kokoro, Kitten, Supertonic, ZipVoice), VAD, diarization, and punctuation. For details, see [.NET (C#) Bindings](#3.7).

- **Flutter / Dart Bindings**: Dart FFI bindings expose core libraries to Flutter apps on Android, iOS, macOS, Windows, and Linux. Includes support for streaming ASR, TTS, VAD, and web/WASM support. For details, see [Flutter / Dart Bindings](#3.8).

- **Node.js Bindings (Addon API and WASM)**: Provides two paths: native C++ addon (`node-addon-api` supporting sync/async worker patterns) and a WebAssembly-based module. Covers the JS API surface, config macros, and npm distribution. For details, see [Node.js Bindings (Addon API and WASM)](#3.9).

- **Pascal (Object Pascal / Lazarus / Delphi) Bindings**: Exposes a Pascal API via `sherpa_onnx.pas` for Delphi and Lazarus IDE usage. Supports all major features including streaming and offline ASR, TTS, VAD, speech enhancement, and subtitle generation. For details, see [Pascal (Object Pascal / Lazarus / Delphi) Bindings](#3.10).

Sources:
- [sherpa-onnx/c-api/c-api.h:4-69]()
- [sherpa-onnx/c-api/c-api.cc:5-191]()
- [sherpa-onnx/c-api/cxx-api.h:4-224]()
- [sherpa-onnx/c-api/cxx-api.cc:4-213]()

---

#### Summary Table of Public API Layers

| Layer           | Description                        | Key Files                                          |
|-----------------|----------------------------------|---------------------------------------------------|
| **C API**       | Stable ABI, opaque handles       | `c-api.h` [sherpa-onnx/c-api/c-api.h:5](),<br> `c-api.cc` [sherpa-onnx/c-api/c-api.cc:1]() |
| **C++ Wrapper** | RAII, idiomatic modern C++       | `cxx-api.h` [sherpa-onnx/c-api/cxx-api.h:6](),<br> `cxx-api.cc` [sherpa-onnx/c-api/cxx-api.cc:1]() |
| **Examples**    | C and C++ usage samples           | `c-api-examples/` [c-api-examples/CMakeLists.txt:4](),<br> `cxx-api-examples/` [cxx-api-examples/CMakeLists.txt:3]()  |

Sources:
- [sherpa-onnx/c-api/c-api.h:4-69]()
- [sherpa-onnx/c-api/c-api.cc:5-191]()
- [sherpa-onnx/c-api/cxx-api.h:4-224]()
- [sherpa-onnx/c-api/cxx-api.cc:4-213]()
- [c-api-examples/CMakeLists.txt:4-170]()
- [cxx-api-examples/CMakeLists.txt:3-162]()

---

# Page: C API and C++ Wrapper (cxx-api)

# C API and C++ Wrapper (cxx-api)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-offline-transducer.sh](.github/scripts/test-offline-transducer.sh)
- [.github/scripts/test-online-transducer.sh](.github/scripts/test-online-transducer.sh)
- [.github/workflows/c-api.yaml](.github/workflows/c-api.yaml)
- [.github/workflows/cxx-api.yaml](.github/workflows/cxx-api.yaml)
- [.gitignore](.gitignore)
- [c-api-examples/CMakeLists.txt](c-api-examples/CMakeLists.txt)
- [c-api-examples/decode-file-c-api.c](c-api-examples/decode-file-c-api.c)
- [cxx-api-examples/CMakeLists.txt](cxx-api-examples/CMakeLists.txt)
- [cxx-api-examples/fire-red-asr-ctc-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/fire-red-asr-ctc-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/parakeet-tdt-ctc-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/parakeet-tdt-ctc-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/parakeet-tdt-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/parakeet-tdt-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/sense-voice-simulate-streaming-alsa-cxx-api.cc](cxx-api-examples/sense-voice-simulate-streaming-alsa-cxx-api.cc)
- [cxx-api-examples/sense-voice-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/sense-voice-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/sherpa-display.h](cxx-api-examples/sherpa-display.h)
- [cxx-api-examples/wenet-ctc-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/wenet-ctc-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/zipformer-ctc-simulate-streaming-alsa-cxx-api.cc](cxx-api-examples/zipformer-ctc-simulate-streaming-alsa-cxx-api.cc)
- [cxx-api-examples/zipformer-ctc-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/zipformer-ctc-simulate-streaming-microphone-cxx-api.cc)
- [cxx-api-examples/zipformer-transducer-simulate-streaming-microphone-cxx-api.cc](cxx-api-examples/zipformer-transducer-simulate-streaming-microphone-cxx-api.cc)
- [scripts/nemo/generate_bpe_vocab.py](scripts/nemo/generate_bpe_vocab.py)
- [scripts/nemo/parakeet-tdt-0.6b-v2/export_onnx.py](scripts/nemo/parakeet-tdt-0.6b-v2/export_onnx.py)
- [scripts/nemo/parakeet-tdt-0.6b-v2/run.sh](scripts/nemo/parakeet-tdt-0.6b-v2/run.sh)
- [scripts/nemo/parakeet-tdt-0.6b-v3/export_onnx.py](scripts/nemo/parakeet-tdt-0.6b-v3/export_onnx.py)
- [scripts/nemo/parakeet-tdt-0.6b-v3/run.sh](scripts/nemo/parakeet-tdt-0.6b-v3/run.sh)
- [sherpa-onnx/c-api/c-api.cc](sherpa-onnx/c-api/c-api.cc)
- [sherpa-onnx/c-api/c-api.h](sherpa-onnx/c-api/c-api.h)
- [sherpa-onnx/c-api/cxx-api.cc](sherpa-onnx/c-api/cxx-api.cc)
- [sherpa-onnx/c-api/cxx-api.h](sherpa-onnx/c-api/cxx-api.h)
- [sherpa-onnx/c-api/sherpa-onnx-symbols-c.exp](sherpa-onnx/c-api/sherpa-onnx-symbols-c.exp)
- [sherpa-onnx/csrc/offline-transducer-modified-beam-search-nemo-decoder.cc](sherpa-onnx/csrc/offline-transducer-modified-beam-search-nemo-decoder.cc)
- [sherpa-onnx/csrc/offline-transducer-modified-beam-search-nemo-decoder.h](sherpa-onnx/csrc/offline-transducer-modified-beam-search-nemo-decoder.h)
- [sherpa-onnx/csrc/online-recognizer-paraformer-impl.h](sherpa-onnx/csrc/online-recognizer-paraformer-impl.h)
- [sherpa-onnx/csrc/online-transducer-greedy-search-nemo-decoder.h](sherpa-onnx/csrc/online-transducer-greedy-search-nemo-decoder.h)
- [sherpa-onnx/csrc/online-transducer-modified-beam-search-nemo-decoder.cc](sherpa-onnx/csrc/online-transducer-modified-beam-search-nemo-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-modified-beam-search-nemo-decoder.h](sherpa-onnx/csrc/online-transducer-modified-beam-search-nemo-decoder.h)
- [sherpa-onnx/csrc/online-transducer-nemo-decoder.h](sherpa-onnx/csrc/online-transducer-nemo-decoder.h)
- [sherpa-onnx/csrc/sherpa-onnx-keyword-spotter-microphone.cc](sherpa-onnx/csrc/sherpa-onnx-keyword-spotter-microphone.cc)
- [sherpa-onnx/csrc/sherpa-onnx-microphone-offline-audio-tagging.cc](sherpa-onnx/csrc/sherpa-onnx-microphone-offline-audio-tagging.cc)
- [sherpa-onnx/csrc/sherpa-onnx-microphone-offline-speaker-identification.cc](sherpa-onnx/csrc/sherpa-onnx-microphone-offline-speaker-identification.cc)
- [sherpa-onnx/csrc/sherpa-onnx-microphone-offline.cc](sherpa-onnx/csrc/sherpa-onnx-microphone-offline.cc)
- [sherpa-onnx/csrc/sherpa-onnx-offline.cc](sherpa-onnx/csrc/sherpa-onnx-offline.cc)
- [sherpa-onnx/csrc/sherpa-onnx-vad-microphone-offline-asr.cc](sherpa-onnx/csrc/sherpa-onnx-vad-microphone-offline-asr.cc)
- [sherpa-onnx/csrc/sherpa-onnx-vad-microphone.cc](sherpa-onnx/csrc/sherpa-onnx-vad-microphone.cc)
- [sherpa-onnx/csrc/sherpa-onnx-vad-with-offline-asr.cc](sherpa-onnx/csrc/sherpa-onnx-vad-with-offline-asr.cc)

</details>



The `sherpa-onnx` library provides a stable **C API** layer offering binary stability and cross-language interoperability, alongside a lightweight **C++ RAII wrapper** (`cxx-api.h`) offering a modern, type-safe interface for C++ developers. These API layers abstract the complex internal C++ core implementations (`sherpa-onnx/csrc/`), exposing speech recognition, text-to-speech, VAD, keyword spotting, speaker diarization, and speech enhancement capabilities through clean, uniform interfaces.

Sources: [sherpa-onnx/c-api/c-api.h:1-69](), [sherpa-onnx/c-api/cxx-api.h:8-43]()

---

## C API (`c-api.h`)

### Purpose and Design

The C API is a stable ABI designed for:
- **Language bindings**: enabling integration from Python, Rust, Go, Dart, Swift, .NET, and Java/Kotlin.
- **Stable ABI interoperability**: exposing consistent opaque handles and C function signatures without C++ name mangling.
- **Explicit lifecycle management**: manual creation and destruction of resources.

It follows a consistent **Handle-Stream-Result** design pattern where model inference engines act as handles, streaming input and decoding states are managed via streams, and query functions yield result snapshots.

Sources: [sherpa-onnx/c-api/c-api.h:1-69]()

### Object Lifecycle and Ownership

- **Handles** such as `SherpaOnnxOnlineRecognizer` or `SherpaOnnxOfflineRecognizer` encapsulate model parameters, ONNX Runtime sessions, and execution providers.
- **Streams** such as `SherpaOnnxOnlineStream` or `SherpaOnnxOfflineStream` manage audio buffers, feature extraction states, and decoding hypotheses.
- **Result objects** represent point-in-time inference outputs and must be explicitly released using dedicated free functions (e.g., `SherpaOnnxFreeOnlineRecognizerResult()`).

Sources: [sherpa-onnx/c-api/c-api.h:35-45]()

### Configuration Structures

Configuration parameters are exposed as plain C structs. Callers are expected to zero-initialize these structures (using `memset(&config, 0, sizeof(config))`) and populate the desired model paths or runtime options. The implementation applies fallback defaults for unspecified optional fields.

Sources: [sherpa-onnx/c-api/c-api.h:47-52](), [sherpa-onnx/c-api/c-api.cc:91-184]()

### Key C Entity Mapping

| C API Handle Type | Internal C++ Object | Description | Source Reference |
| :--- | :--- | :--- | :--- |
| `SherpaOnnxOnlineRecognizer` | `sherpa_onnx::OnlineRecognizer` | Streaming ASR engine | [sherpa-onnx/c-api/c-api.cc:77-79]() |
| `SherpaOnnxOnlineStream` | `sherpa_onnx::OnlineStream` | Streaming audio state | [sherpa-onnx/c-api/c-api.cc:81-85]() |
| `SherpaOnnxOfflineRecognizer` | `sherpa_onnx::OfflineRecognizer` | Non-streaming ASR engine | [sherpa-onnx/c-api/cxx-api.cc:218-220]() |
| `SherpaOnnxOfflineTts` | `sherpa_onnx::OfflineTts` | Text-to-Speech engine | [sherpa-onnx/csrc/offline-tts.h:100-102]() |
| `SherpaOnnxVoiceActivityDetector` | `sherpa_onnx::VoiceActivityDetector` | VAD engine | [sherpa-onnx/csrc/voice-activity-detector.h:63]() |

Sources: [sherpa-onnx/c-api/c-api.cc:77-85](), [sherpa-onnx/c-api/cxx-api.cc:218-220](), [sherpa-onnx/csrc/offline-tts.h:100-102](), [sherpa-onnx/csrc/voice-activity-detector.h:63]()

---

## C++ Wrapper (`cxx-api.h`)

### Purpose and Design

The C++ wrapper (`sherpa_onnx::cxx` namespace) wraps the C API to provide:
- **RAII semantics**: automatic resource deallocation upon scope exit.
- **Move-only semantics**: preventing accidental deep copies of expensive model inference handles.
- **Standard C++ containers**: utilizing `std::string` and `std::vector` instead of raw pointers and manual array lengths.

Sources: [sherpa-onnx/c-api/cxx-api.h:8-19]()

### The `MoveOnly` Template

Resource wrappers inherit from a `MoveOnly` template base class that:
- Stores the raw C pointer handle (`p_`).
- Disables copy constructors and copy assignment operators.
- Implements safe move constructors and move assignment operators.
- Automatically dispatches to the corresponding C destroy function in its destructor.

Sources: [sherpa-onnx/c-api/cxx-api.h:46-55]()

---

## Natural Language to Code Entity Space Mappings

### Diagram: NaturalLanguageToCodeMapping
```mermaid
graph TD
    NaturalLanguageSpace["Natural Language Space"]
    CodeEntitySpace["Code Entity Space"]

    subgraph NaturalLanguageSpace
        A["Streaming ASR Engine"]
        B["Audio Input Stream"]
        C["Inference Recognition"]
    end

    subgraph CodeEntitySpace
        D["sherpa_onnx::cxx::OnlineRecognizer"]
        E["sherpa_onnx::cxx::OnlineStream"]
        F["SherpaOnnxDecodeOnlineStream()"]
    end

    A -->|"Implemented By"| D
    B -->|"Managed By"| E
    C -->|"Invokes"| F
```
Sources: [sherpa-onnx/c-api/cxx-api.h:177-200](), [sherpa-onnx/c-api/cxx-api.cc:78-140]()

### Diagram: TextToSpeechModelMapping
```mermaid
graph TD
    NLSpace["Natural Language Space"]
    CESpace["Code Entity Space"]

    subgraph NLSpace
        TTS["Offline Text-to-Speech Engine"]
        AudioGen["Audio Generation Result"]
    end

    subgraph CESpace
        TTSClass["sherpa_onnx::cxx::OfflineTts"]
        GeneratedAudio["sherpa_onnx::cxx::GeneratedAudio"]
    end

    TTS -->|"Encapsulated By"| TTSClass
    AudioGen -->|"Returned As"| GeneratedAudio
```
Sources: [sherpa-onnx/c-api/cxx-api.h:400-450](), [sherpa-onnx/c-api/cxx-api.cc:300-350]()

---

## Handle-Stream-Result Data Flow

### Diagram: HandleStreamResultLifecycle
```mermaid
sequenceDiagram
    participant App as "ApplicationCode"
    participant Wrapper as "OnlineRecognizer"
    participant C_API as "SherpaOnnxCreateOnlineRecognizer"
    participant Core as "OnlineRecognizerImpl"

    App->>Wrapper: "OnlineRecognizer::Create(config)"
    Wrapper->>C_API: "SherpaOnnxCreateOnlineRecognizer(&c_config)"
    C_API->>Core: "new sherpa_onnx::OnlineRecognizer"
    Core-->>Wrapper: "SherpaOnnxOnlineRecognizer*"

    App->>Wrapper: "recognizer.CreateStream()"
    Wrapper->>C_API: "SherpaOnnxCreateOnlineStream(p_)"
    C_API->>Core: "recognizer->CreateStream()"
    Core-->>Wrapper: "SherpaOnnxOnlineStream*"

    App->>Wrapper: "stream.AcceptWaveform(samples, n)"
    Wrapper->>C_API: "SherpaOnnxOnlineStreamAcceptWaveform(stream, rate, samples, n)"
    C_API->>Core: "stream->AcceptWaveform()"

    App->>Wrapper: "~OnlineRecognizer()"
    Wrapper->>C_API: "SherpaOnnxDestroyOnlineRecognizer(p_)"
    C_API->>Core: "delete pointer"
```
Sources: [sherpa-onnx/c-api/cxx-api.cc:78-140](), [sherpa-onnx/c-api/cxx-api.cc:149-152](), [sherpa-onnx/c-api/cxx-api.cc:57-60]()

---

## WebSocket Servers

The C++ core architecture provides asynchronous WebSocket servers (`OnlineWebsocketDecoder` and `OnlineWebsocketServer`) built on `asio` and `websocketpp` to support real-time audio streaming over network connections.

### Decoder Pipeline & Batching

The `OnlineWebsocketDecoder` coordinates incoming client connections and dispatches recognition tasks in batches:
- **Connection Tracking**: `GetOrCreateConnection()` maps `connection_hdl` handles to dedicated `OnlineStream` instances [sherpa-onnx/csrc/online-websocket-server-impl.cc:64-77]().
- **Waveform Ingestion**: `AcceptWaveform()` queues incoming PCM chunks from network threads [sherpa-onnx/csrc/online-websocket-server-impl.cc:79-87]().
- **Batching & Decoding**: `ProcessConnections()` inspects stream readiness and feeds up to `max_batch_size` streams into `DecodeStreams()` for parallel execution [sherpa-onnx/csrc/online-websocket-server-impl.cc:121-212]().

### Diagram: WebsocketDecoderArchitecture
```mermaid
graph TD
    Client["WebSocketClient"] -->|Audio PCM| Server["OnlineWebsocketServer"]
    Server -->|Queues Audio| Decoder["OnlineWebsocketDecoder"]
    Decoder -->|Manages| Conn["Connection (connection_hdl)"]
    Conn -->|Holds Stream| Stream["OnlineStream"]
    Decoder -->|Batch Decode| Recog["OnlineRecognizer::DecodeStreams()"]
```
Sources: [sherpa-onnx/csrc/online-websocket-server-impl.cc:57-212](), [sherpa-onnx/csrc/online-websocket-server-impl.h:31-124]()

---

## Examples and Testing

Both the C API and C++ wrapper are thoroughly tested across platforms via dedicated test suites and continuous integration workflows:
- **C API Examples**: Located in `c-api-examples/` (e.g., `decode-file-c-api.c`, `kws-c-api.c`, `offline-tts-c-api.c`, `cohere-transcribe-c-api.c`) [c-api-examples/CMakeLists.txt:1-160]().
- **C++ Wrapper Examples**: Located in `cxx-api-examples/` (e.g., `streaming-zipformer-cxx-api.cc`, `qwen3-asr-cxx-api.cc`, `moonshine-cxx-api.cc`) [cxx-api-examples/CMakeLists.txt:1-150]().
- **CI Workflows**: Automated building and testing are governed by `.github/workflows/c-api.yaml` and `.github/workflows/cxx-api.yaml` [.github/workflows/c-api.yaml:1-72](), [.github/workflows/cxx-api.yaml:1-85]().

Sources: [c-api-examples/CMakeLists.txt:1-160](), [cxx-api-examples/CMakeLists.txt:1-150](), [.github/workflows/c-api.yaml:1-72](), [.github/workflows/cxx-api.yaml:1-85]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-python-asr-offline.sh](.github/scripts/test-python-asr-offline.sh)
- [.github/scripts/test-python-asr-streaming.sh](.github/scripts/test-python-asr-streaming.sh)
- [.github/scripts/test-python-fa.sh](.github/scripts/test-python-fa.sh)
- [.github/scripts/test-python-misc.sh](.github/scripts/test-python-misc.sh)
- [.github/scripts/test-python-tts.sh](.github/scripts/test-python-tts.sh)
- [.github/scripts/test-python.sh](.github/scripts/test-python.sh)
- [.github/workflows/ascend.yaml](.github/workflows/ascend.yaml)
- [.github/workflows/export-3dspeaker-to-onnx.yaml](.github/workflows/export-3dspeaker-to-onnx.yaml)
- [.github/workflows/export-ced-to-onnx.yaml](.github/workflows/export-ced-to-onnx.yaml)
- [.github/workflows/export-libriheavy.yaml](.github/workflows/export-libriheavy.yaml)
- [.github/workflows/export-nemo-speaker-verification-to-onnx.yaml](.github/workflows/export-nemo-speaker-verification-to-onnx.yaml)
- [.github/workflows/export-wenet-to-onnx.yaml](.github/workflows/export-wenet-to-onnx.yaml)
- [.github/workflows/export-wespeaker-to-onnx.yaml](.github/workflows/export-wespeaker-to-onnx.yaml)
- [.github/workflows/run-python-test.yaml](.github/workflows/run-python-test.yaml)
- [cmake/cmake_extension.py](cmake/cmake_extension.py)
- [python-api-examples/README.md](python-api-examples/README.md)
- [python-api-examples/generate-subtitles-doubao.py](python-api-examples/generate-subtitles-doubao.py)
- [python-api-examples/generate-subtitles.py](python-api-examples/generate-subtitles.py)
- [python-api-examples/non_streaming_server.py](python-api-examples/non_streaming_server.py)
- [python-api-examples/offline-decode-files.py](python-api-examples/offline-decode-files.py)
- [python-api-examples/offline-tts-play.py](python-api-examples/offline-tts-play.py)
- [python-api-examples/offline-tts.py](python-api-examples/offline-tts.py)
- [python-api-examples/online-decode-files.py](python-api-examples/online-decode-files.py)
- [python-api-examples/orukeet.md](python-api-examples/orukeet.md)
- [python-api-examples/simulate-streaming-sense-voice-microphone.py](python-api-examples/simulate-streaming-sense-voice-microphone.py)
- [python-api-examples/speaker-identification-with-vad-non-streaming-asr.py](python-api-examples/speaker-identification-with-vad-non-streaming-asr.py)
- [python-api-examples/speaker-identification-with-vad.py](python-api-examples/speaker-identification-with-vad.py)
- [python-api-examples/speaker-identification.py](python-api-examples/speaker-identification.py)
- [python-api-examples/speech-recognition-from-microphone-with-endpoint-detection-alsa.py](python-api-examples/speech-recognition-from-microphone-with-endpoint-detection-alsa.py)
- [python-api-examples/speech-recognition-from-microphone-with-endpoint-detection.py](python-api-examples/speech-recognition-from-microphone-with-endpoint-detection.py)
- [python-api-examples/speech-recognition-from-microphone.py](python-api-examples/speech-recognition-from-microphone.py)
- [python-api-examples/speech-recognition-from-url.py](python-api-examples/speech-recognition-from-url.py)
- [python-api-examples/streaming-paraformer-asr-microphone.py](python-api-examples/streaming-paraformer-asr-microphone.py)
- [python-api-examples/streaming_server.py](python-api-examples/streaming_server.py)
- [python-api-examples/vad-with-non-streaming-asr.py](python-api-examples/vad-with-non-streaming-asr.py)
- [python-api-examples/zipvoice-tts-play.py](python-api-examples/zipvoice-tts-play.py)
- [python-api-examples/zipvoice-tts.py](python-api-examples/zipvoice-tts.py)
- [scripts/3dspeaker/run.sh](scripts/3dspeaker/run.sh)
- [scripts/nemo/README.md](scripts/nemo/README.md)
- [scripts/nemo/speaker-verification/README.md](scripts/nemo/speaker-verification/README.md)
- [scripts/nemo/speaker-verification/export-onnx.py](scripts/nemo/speaker-verification/export-onnx.py)
- [scripts/nemo/speaker-verification/run.sh](scripts/nemo/speaker-verification/run.sh)
- [scripts/nemo/speaker-verification/test-onnx.py](scripts/nemo/speaker-verification/test-onnx.py)
- [scripts/wespeaker/run.sh](scripts/wespeaker/run.sh)
- [scripts/wheel/sherpa-onnx-bin/setup.py](scripts/wheel/sherpa-onnx-bin/setup.py)
- [scripts/wheel/sherpa-onnx-core/setup.py](scripts/wheel/sherpa-onnx-core/setup.py)
- [setup.py](setup.py)
- [sherpa-onnx/csrc/sherpa-onnx-alsa-offline-speaker-identification.cc](sherpa-onnx/csrc/sherpa-onnx-alsa-offline-speaker-identification.cc)
- [sherpa-onnx/csrc/sherpa-onnx-alsa-offline.cc](sherpa-onnx/csrc/sherpa-onnx-alsa-offline.cc)
- [sherpa-onnx/python/csrc/CMakeLists.txt](sherpa-onnx/python/csrc/CMakeLists.txt)
- [sherpa-onnx/python/csrc/alsa.cc](sherpa-onnx/python/csrc/alsa.cc)
- [sherpa-onnx/python/csrc/alsa.h](sherpa-onnx/python/csrc/alsa.h)
- [sherpa-onnx/python/csrc/faked-alsa.cc](sherpa-onnx/python/csrc/faked-alsa.cc)
- [sherpa-onnx/python/csrc/sherpa-onnx.cc](sherpa-onnx/python/csrc/sherpa-onnx.cc)
- [sherpa-onnx/python/sherpa_onnx/__init__.py](sherpa-onnx/python/sherpa_onnx/__init__.py)
- [sherpa-onnx/python/sherpa_onnx/display.py](sherpa-onnx/python/sherpa_onnx/display.py)
- [sherpa-onnx/python/tests/test_offline_recognizer.py](sherpa-onnx/python/tests/test_offline_recognizer.py)
- [sherpa-onnx/python/tests/test_online_recognizer.py](sherpa-onnx/python/tests/test_online_recognizer.py)

</details>



## Purpose and Scope

This page details the Python API layer of `sherpa-onnx`, explaining the `pybind11` native binding layer (`_sherpa_onnx`), the pure Python `sherpa_onnx` package layer, CMake/setuptools integration, wheel distribution strategies across multiple platforms (Linux, macOS, Windows, ARM), and end-to-end Python usage examples spanning subtitles generation, WebSocket streaming servers, microphone capture, and VAD+ASR pipelines.

Sources: [.github/workflows/run-python-test.yaml:1-100](), [sherpa-onnx/python/csrc/CMakeLists.txt:3-142](), [sherpa-onnx/python/sherpa_onnx/__init__.py:1-98]()

---

## Architecture Overview

`sherpa-onnx` Python bindings are structured into three primary layers:

1. **Pybind11 Binding Layer (`sherpa-onnx/python/csrc/`)**  
   Contains C++ source files implementing Python bindings using `pybind11`. The main Python extension module `_sherpa_onnx` is defined in `sherpa-onnx.cc` [sherpa-onnx/python/csrc/sherpa-onnx.cc:54](). It wraps core C++ classes and links against the internal `sherpa-onnx-core` library [sherpa-onnx/python/csrc/CMakeLists.txt:133]().

2. **Python Package Layer (`sherpa_onnx`)**  
   A pure Python layer importing and lightly wrapping `_sherpa_onnx`, offering Pythonic interfaces, helper functions, and factory methods [sherpa-onnx/python/sherpa_onnx/__init__.py:1-104]().

3. **Build and Distribution Layer**  
   Orchestrated by `setup.py` [setup.py:74-113]() and `cmake/cmake_extension.py` [cmake/cmake_extension.py:136-203](), handling native compilation of `_sherpa-onnx`, linking dependencies, patching ELF/Mach-O paths, and packaging multi-wheel distributions.

### Python-to-C++ Call Flow

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    NL_Script["OfflineDecodingScript python-api-examples/offline-decode-files.py"]
    NL_Recognizer["RecognizerFactory sherpa_onnx.OfflineRecognizer"]
    NL_Stream["AudioStream sherpa_onnx.OfflineStream"]
  end

  subgraph "Code_Entity_Space"
    PyBindModule["Pybind11Module sherpa-onnx/python/csrc/sherpa-onnx.cc"]
    BindRecognizer["OfflineRecognizerBinding sherpa-onnx/python/csrc/offline-recognizer.cc"]
    BindStream["OfflineStreamBinding sherpa-onnx/python/csrc/offline-stream.cc"]
    CppRecognizerImpl["sherpa_onnx::OfflineRecognizerImpl sherpa-onnx/csrc/offline-recognizer.cc"]
    ORTSession["Ort::Session onnxruntime_cxx_api.h"]
  end

  NL_Script --> NL_Recognizer
  NL_Script --> NL_Stream
  NL_Recognizer --> PyBindModule
  NL_Stream --> PyBindModule
  PyBindModule --> BindRecognizer
  PyBindModule --> BindStream
  BindRecognizer --> CppRecognizerImpl
  BindStream --> CppRecognizerImpl
  CppRecognizerImpl --> ORTSession

  classDef nlClass fill:#ffffff,stroke:#000,stroke-width:1px,font-weight:bold
  classDef codeClass fill:#ffffff,stroke:#333,font-family:monospace

  class NL_Script,NL_Recognizer,NL_Stream nlClass
  class PyBindModule,BindRecognizer,BindStream,CppRecognizerImpl,ORTSession codeClass
```
*Figure: Python-to-C++ Call Flow bridging Natural Language Space to Code Entity Space.*

Sources: [sherpa-onnx/python/csrc/CMakeLists.txt:3-142](), [sherpa-onnx/python/csrc/sherpa-onnx.cc:50-130](), [sherpa-onnx/python/sherpa_onnx/__init__.py:1-104]()

---

## The Pybind11 Binding Layer

The binding layer compiles into the `_sherpa_onnx` Python extension module [sherpa-onnx/python/csrc/CMakeLists.txt:103](). It exposes core features implemented in C++, including models, streams, processors, and utilities.

### Key Subsystems Bound

| Subsystem | Main Binding Source File(s) | Python-Exposed Classes/Structs (Examples) |
| :-------- | :-------------------------- | :---------------------------------------- |
| Offline ASR | `offline-recognizer.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:30]() | `OfflineRecognizer`, `OfflineStream`, `OfflineRecognizerConfig` [sherpa-onnx/python/sherpa_onnx/__init__.py:38,57]() |
| Online ASR | `online-recognizer.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:53]() | `OnlineRecognizer`, `OnlineStream` [sherpa-onnx/python/sherpa_onnx/__init__.py:79]() |
| Text-to-Speech (TTS) | `offline-tts.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:90]() | `OfflineTts`, `OfflineTtsConfig`, `SentencePieceTokenizer` [sherpa-onnx/python/sherpa_onnx/__init__.py:60-61,80]() |
| Voice Activity Detection (VAD) | `voice-activity-detector.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:71]() | `VoiceActivityDetector`, `VadModelConfig`, `CircularBuffer` [sherpa-onnx/python/sherpa_onnx/__init__.py:9,81,91]() |
| Speaker Processing | `speaker-embedding-extractor.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:63]() | `SpeakerEmbeddingExtractor`, `SpeakerEmbeddingManager` [sherpa-onnx/python/sherpa_onnx/__init__.py:82,84]() |
| Speaker Diarization | `offline-speaker-diarization.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:99]() | `OfflineSpeakerDiarization`, `FastClustering` [sherpa-onnx/python/sherpa_onnx/__init__.py:11,45]() |
| Audio Tagging | `audio-tagging.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:4]() | `AudioTagging`, `AudioTaggingConfig` [sherpa-onnx/python/sherpa_onnx/__init__.py:6-7]() |
| Speech Denoising | `offline-speech-denoiser.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:40]() | `OfflineSpeechDenoiser`, `OfflineSpeechDenoiserConfig` [sherpa-onnx/python/sherpa_onnx/__init__.py:51-52]() |
| Diacritization | `offline-diacritization.cc` [sherpa-onnx/python/csrc/CMakeLists.txt:16]() | `OfflineDiacritization`, `OfflineDiacritizationConfig` [sherpa-onnx/python/sherpa_onnx/__init__.py:23-24]() |

Sources: [sherpa-onnx/python/csrc/CMakeLists.txt:3-103](), [sherpa-onnx/python/sherpa_onnx/__init__.py:1-104](), [sherpa-onnx/python/csrc/sherpa-onnx.cc:53-130]()

---

## Build System and Wheel Distribution

Python package builds are tested and executed via continuous integration pipelines such as `.github/workflows/run-python-test.yaml` [.github/workflows/run-python-test.yaml:1-100](), utilizing `setup.py` [setup.py:74-113]() and `cmake/cmake_extension.py` [cmake/cmake_extension.py:142-203]() to configure CMake execution environments.

### Wheel Distribution Architecture

```mermaid
graph TD
  subgraph "Natural_Language_Space"
    NL_Workflow["GithubWorkflow .github/workflows/run-python-test.yaml"]
    NL_Script["PackagingScript setup.py"]
  end

  subgraph "Code_Entity_Space"
    SetupPy["SetupPy setup.py"]
    CMakeLists["PythonCsrcCMake sherpa-onnx/python/csrc/CMakeLists.txt:3-142"]
    ExtModule["_sherpa_onnx sherpa-onnx/python/csrc/sherpa-onnx.cc:54"]
    InitPy["SherpaOnnxInit sherpa-onnx/python/sherpa_onnx/__init__.py:1-98"]
  end

  NL_Workflow --> NL_Script
  NL_Script --> SetupPy
  SetupPy --> CMakeLists
  CMakeLists --> ExtModule
  ExtModule --> InitPy

  classDef nlClass fill:#ffffff,stroke:#000,stroke-width:1px,font-weight:bold
  classDef codeClass fill:#ffffff,stroke:#333,font-family:monospace

  class NL_Workflow,NL_Script nlClass
  class SetupPy,CMakeLists,ExtModule,InitPy codeClass
```
*Figure: Build System Architecture bridging Natural Language Space to Code Entity Space.*

Sources: [.github/workflows/run-python-test.yaml:1-100](), [setup.py:74-113](), [cmake/cmake_extension.py:142-203](), [sherpa-onnx/python/csrc/CMakeLists.txt:3-142](), [sherpa-onnx/python/sherpa_onnx/__init__.py:1-98]()

---

## Python Usage Examples

### 1. Subtitle Generation (VAD + ASR)
The `generate-subtitles.py` example integrates Voice Activity Detection (Silero VAD or Ten VAD) with offline ASR models to generate time-aligned subtitle segments from media files [python-api-examples/generate-subtitles.py:1-55]().

```python
import sherpa_onnx

vad_config = sherpa_onnx.VadModelConfig(
    silero_vad=sherpa_onnx.SileroVadModelConfig(
        model="silero_vad.onnx",
        threshold=0.5,
        min_silence_duration=0.5,
    ),
    sample_rate=16000,
)
```

Sources: [python-api-examples/generate-subtitles.py:1-55](), [sherpa-onnx/python/sherpa_onnx/__init__.py:81,90-92]()

### 2. WebSocket Streaming Servers
The non-streaming and online WebSocket server scripts allow multiple concurrent clients to perform speech recognition over WebSocket connections [python-api-examples/non_streaming_server.py:1-50](), [python-api-examples/streaming_server.py:1-70]().

```python
import asyncio
import websockets
import sherpa_onnx
```

Sources: [python-api-examples/non_streaming_server.py:1-165](), [python-api-examples/streaming_server.py:1-70]()

### 3. Real-time Microphone Streaming
Microphone capture uses audio input streams combined with `OnlineRecognizer` and streaming buffers [python-api-examples/speech-recognition-from-microphone.py:1-205]().

```python
import sounddevice as sd
import sherpa_onnx
```

Sources: [python-api-examples/speech-recognition-from-microphone.py:1-205]()

---

Sources:
- [.github/workflows/run-python-test.yaml:1-100]()
- [cmake/cmake_extension.py:142-203]()
- [python-api-examples/generate-subtitles.py:1-55]()
- [python-api-examples/non_streaming_server.py:1-165]()
- [python-api-examples/speech-recognition-from-microphone.py:1-205]()
- [python-api-examples/streaming_server.py:1-70]()
- [setup.py:74-113]()
- [sherpa-onnx/python/csrc/CMakeLists.txt:3-142]()
- [sherpa-onnx/python/csrc/sherpa-onnx.cc:50-130]()
- [sherpa-onnx/python/sherpa_onnx/__init__.py:1-104]()

---

# Page: Java / Kotlin / Android API (JNI)

# Java / Kotlin / Android API (JNI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/apk-asr-2pass.yaml](.github/workflows/apk-asr-2pass.yaml)
- [.github/workflows/apk-asr.yaml](.github/workflows/apk-asr.yaml)
- [.github/workflows/apk-audio-tagging-wearos.yaml](.github/workflows/apk-audio-tagging-wearos.yaml)
- [.github/workflows/apk-audio-tagging.yaml](.github/workflows/apk-audio-tagging.yaml)
- [.github/workflows/apk-kws.yaml](.github/workflows/apk-kws.yaml)
- [.github/workflows/apk-speaker-identification.yaml](.github/workflows/apk-speaker-identification.yaml)
- [.github/workflows/apk-spoken-language-identification.yaml](.github/workflows/apk-spoken-language-identification.yaml)
- [.github/workflows/apk-tts-engine.yaml](.github/workflows/apk-tts-engine.yaml)
- [.github/workflows/apk-tts.yaml](.github/workflows/apk-tts.yaml)
- [.github/workflows/apk-vad-asr-simulated-streaming.yaml](.github/workflows/apk-vad-asr-simulated-streaming.yaml)
- [.github/workflows/apk-vad-asr.yaml](.github/workflows/apk-vad-asr.yaml)
- [.github/workflows/apk-vad.yaml](.github/workflows/apk-vad.yaml)
- [.github/workflows/export-piper.yaml](.github/workflows/export-piper.yaml)
- [.github/workflows/upload-models.yaml](.github/workflows/upload-models.yaml)
- [android/SherpaOnnx/app/build.gradle](android/SherpaOnnx/app/build.gradle)
- [android/SherpaOnnx2Pass/app/build.gradle](android/SherpaOnnx2Pass/app/build.gradle)
- [android/SherpaOnnxAar/README.md](android/SherpaOnnxAar/README.md)
- [android/SherpaOnnxAudioTagging/app/build.gradle.kts](android/SherpaOnnxAudioTagging/app/build.gradle.kts)
- [android/SherpaOnnxAudioTaggingWearOs/app/build.gradle.kts](android/SherpaOnnxAudioTaggingWearOs/app/build.gradle.kts)
- [android/SherpaOnnxKws/app/build.gradle](android/SherpaOnnxKws/app/build.gradle)
- [android/SherpaOnnxSimulateStreamingAsr/app/build.gradle.kts](android/SherpaOnnxSimulateStreamingAsr/app/build.gradle.kts)
- [android/SherpaOnnxSimulateStreamingAsrWearOs/app/build.gradle.kts](android/SherpaOnnxSimulateStreamingAsrWearOs/app/build.gradle.kts)
- [android/SherpaOnnxSpeakerDiarization/app/build.gradle.kts](android/SherpaOnnxSpeakerDiarization/app/build.gradle.kts)
- [android/SherpaOnnxSpeakerIdentification/app/build.gradle.kts](android/SherpaOnnxSpeakerIdentification/app/build.gradle.kts)
- [android/SherpaOnnxSpokenLanguageIdentification/app/build.gradle.kts](android/SherpaOnnxSpokenLanguageIdentification/app/build.gradle.kts)
- [android/SherpaOnnxTts/app/build.gradle](android/SherpaOnnxTts/app/build.gradle)
- [android/SherpaOnnxTts/app/src/main/java/com/k2fsa/sherpa/onnx/MainActivity.kt](android/SherpaOnnxTts/app/src/main/java/com/k2fsa/sherpa/onnx/MainActivity.kt)
- [android/SherpaOnnxTts/app/src/main/java/com/k2fsa/sherpa/onnx/Tts.kt](android/SherpaOnnxTts/app/src/main/java/com/k2fsa/sherpa/onnx/Tts.kt)
- [android/SherpaOnnxTtsEngine/app/build.gradle.kts](android/SherpaOnnxTtsEngine/app/build.gradle.kts)
- [android/SherpaOnnxTtsEngine/app/src/main/AndroidManifest.xml](android/SherpaOnnxTtsEngine/app/src/main/AndroidManifest.xml)
- [android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/GetSampleText.kt](android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/GetSampleText.kt)
- [android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/MainActivity.kt](android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/MainActivity.kt)
- [android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/PreferencesHelper.kt](android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/PreferencesHelper.kt)
- [android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/TtsEngine.kt](android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/TtsEngine.kt)
- [android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/TtsService.kt](android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/TtsService.kt)
- [java-api-examples/OfflineAddDiacritics.java](java-api-examples/OfflineAddDiacritics.java)
- [java-api-examples/README.md](java-api-examples/README.md)
- [java-api-examples/run-offline-add-diacritics.sh](java-api-examples/run-offline-add-diacritics.sh)
- [jitpack.yml](jitpack.yml)
- [kotlin-api-examples/run.sh](kotlin-api-examples/run.sh)
- [pom.xml](pom.xml)
- [scripts/apk/build-apk-tts-engine.sh.in](scripts/apk/build-apk-tts-engine.sh.in)
- [scripts/apk/build-apk-tts.sh.in](scripts/apk/build-apk-tts.sh.in)
- [scripts/apk/generate-asr-2pass-apk-script.py](scripts/apk/generate-asr-2pass-apk-script.py)
- [scripts/apk/generate-asr-apk-script.py](scripts/apk/generate-asr-apk-script.py)
- [scripts/apk/generate-tts-apk-script.py](scripts/apk/generate-tts-apk-script.py)
- [scripts/apk/generate-vad-asr-apk-script.py](scripts/apk/generate-vad-asr-apk-script.py)
- [scripts/kitten-tts/README.md](scripts/kitten-tts/README.md)
- [scripts/piper/add_meta_data.py](scripts/piper/add_meta_data.py)
- [scripts/piper/generate.py](scripts/piper/generate.py)
- [scripts/piper/generate.sh.in](scripts/piper/generate.sh.in)
- [scripts/piper/generate_lexicon_zh.py](scripts/piper/generate_lexicon_zh.py)
- [scripts/piper/generate_samples.py.in](scripts/piper/generate_samples.py.in)
- [scripts/vits/inflect/micro_v2/generate_samples.py](scripts/vits/inflect/micro_v2/generate_samples.py)
- [scripts/vits/inflect/nano_v2/generate_samples.py](scripts/vits/inflect/nano_v2/generate_samples.py)
- [sherpa-onnx/c-api/CMakeLists.txt](sherpa-onnx/c-api/CMakeLists.txt)
- [sherpa-onnx/csrc/character-lexicon.h](sherpa-onnx/csrc/character-lexicon.h)
- [sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineDiacritization.java](sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineDiacritization.java)
- [sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineDiacritizationConfig.java](sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineDiacritizationConfig.java)
- [sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineDiacritizationModelConfig.java](sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineDiacritizationModelConfig.java)
- [sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineModelConfig.java](sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/OfflineModelConfig.java)
- [sherpa-onnx/jni/CMakeLists.txt](sherpa-onnx/jni/CMakeLists.txt)
- [sherpa-onnx/jni/offline-diacritization.cc](sherpa-onnx/jni/offline-diacritization.cc)
- [sherpa-onnx/jni/offline-recognizer.cc](sherpa-onnx/jni/offline-recognizer.cc)
- [sherpa-onnx/jni/sherpa-onnx-symbols.exp](sherpa-onnx/jni/sherpa-onnx-symbols.exp)
- [sherpa-onnx/kotlin-api/AudioTagging.kt](sherpa-onnx/kotlin-api/AudioTagging.kt)
- [sherpa-onnx/kotlin-api/KeywordSpotter.kt](sherpa-onnx/kotlin-api/KeywordSpotter.kt)
- [sherpa-onnx/kotlin-api/OfflinePunctuation.kt](sherpa-onnx/kotlin-api/OfflinePunctuation.kt)
- [sherpa-onnx/kotlin-api/OfflineRecognizer.kt](sherpa-onnx/kotlin-api/OfflineRecognizer.kt)
- [sherpa-onnx/kotlin-api/OfflineSpeakerDiarization.kt](sherpa-onnx/kotlin-api/OfflineSpeakerDiarization.kt)
- [sherpa-onnx/kotlin-api/OfflineSpeechDenoiser.kt](sherpa-onnx/kotlin-api/OfflineSpeechDenoiser.kt)
- [sherpa-onnx/kotlin-api/OnlinePunctuation.kt](sherpa-onnx/kotlin-api/OnlinePunctuation.kt)
- [sherpa-onnx/kotlin-api/OnlineRecognizer.kt](sherpa-onnx/kotlin-api/OnlineRecognizer.kt)
- [sherpa-onnx/kotlin-api/OnlineSpeechDenoiser.kt](sherpa-onnx/kotlin-api/OnlineSpeechDenoiser.kt)
- [sherpa-onnx/kotlin-api/Speaker.kt](sherpa-onnx/kotlin-api/Speaker.kt)
- [sherpa-onnx/kotlin-api/SpokenLanguageIdentification.kt](sherpa-onnx/kotlin-api/SpokenLanguageIdentification.kt)
- [sherpa-onnx/kotlin-api/Vad.kt](sherpa-onnx/kotlin-api/Vad.kt)

</details>



The `sherpa-onnx` project provides a robust Java Native Interface (JNI) layer that bridges the high-performance C++ core library with Java and Kotlin applications across desktop and mobile platforms. This section covers the JNI bridge implementation (`sherpa-onnx/jni/`), the Java API (`sherpa-onnx/java-api/`), Kotlin API (`sherpa-onnx/kotlin-api/`), and Android application examples. It explains the JNI translation layer, native handle management via the `ptr: Long` pattern, JAR/AAR packaging, Maven/Gradle build configurations, and Android demo applications including WearOS and Qualcomm QNN-accelerated apps.

---

## JNI Translation Layer

The JNI layer under `sherpa-onnx/jni/` implements bidirectional mapping between Java/Kotlin JVM objects and C++ core classes in `sherpa-onnx/csrc/`.

### Native Handle Pattern (`ptr: Long`)

To manage native C++ resources safely from the JVM, `sherpa-onnx` uses a pointer handle pattern:
- Java and Kotlin classes maintain a private `Long` field named `ptr` that stores the memory address of the underlying native C++ object instance [sherpa-onnx/kotlin-api/OfflineRecognizer.kt:193-197](), [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:95-95]().
- Creation methods (`newFromFile`, `newFromAsset`) allocate native instances via JNI and return their memory address as a `jlong` [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:132-139]().
- Subsequent operations pass this `ptr` back into native JNI functions to execute methods on the target object [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:117-127]().
- Resource cleanup is handled via finalizers and explicit `release()` methods which invoke native deletion functions (`delete(ptr)`) [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:108-115]().

### Mapping Configurations to Native C++ Structs

JNI functions unpack Java configuration objects using helper macros and JNI environment getters:
- Macros such as `SHERPA_ONNX_JNI_READ_STRING`, `SHERPA_ONNX_JNI_READ_INT`, `SHERPA_ONNX_JNI_READ_FLOAT`, and `SHERPA_ONNX_JNI_READ_BOOL` extract primitives and strings from JVM objects [sherpa-onnx/jni/common.h:1-50]().
- Composite configurations (e.g., `OfflineRecognizerConfig`, `OfflineModelConfig`, `FeatureConfig`) recursively resolve nested JVM class fields into native C++ structs inside files like `sherpa-onnx/jni/offline-recognizer.cc` [sherpa-onnx/jni/offline-recognizer.cc:17-162]().
- Complex structures like text-generation or TTS configurations parse maps (`Map<String, String>`) into `std::map<std::string, std::string>` [sherpa-onnx/jni/offline-tts.cc:19-116]().

### Support for Android AssetManager

To load models directly from Android APK assets without unpacking them to disk, the JNI layer accepts `AssetManager` instances:
- Kotlin constructors detect an optional `AssetManager` parameter and invoke `newFromAsset` native bindings [sherpa-onnx/kotlin-api/OfflineRecognizer.kt:193-202]().
- Native code leverages Android NDK `AAssetManager` APIs to stream model weights directly into ONNX Runtime.

```mermaid
graph TD
  subgraph "JVM_Space"
    OR_Kotlin["com.k2fsa.sherpa.onnx.OfflineRecognizer"]
    Config_Kotlin["com.k2fsa.sherpa.onnx.OfflineRecognizerConfig"]
  end

  subgraph "JNI_Layer"
    GetConfig["GetOfflineConfig(JNIEnv*, jobject)"]
    JNI_New["Java_com_k2fsa_sherpa_onnx_OfflineRecognizer_newFromFile"]
    JNI_Del["Java_com_k2fsa_sherpa_onnx_OfflineRecognizer_delete"]
  end

  subgraph "Cpp_Core_Space"
    OR_Cpp["sherpa_onnx::OfflineRecognizer"]
    Config_Cpp["sherpa_onnx::OfflineRecognizerConfig"]
  end

  OR_Kotlin -->|"passes config object"| GetConfig
  GetConfig -->|"populates struct"| Config_Cpp
  JNI_New -->|"instantiates"| OR_Cpp
  JNI_New -->|"returns ptr: Long"| OR_Kotlin
  OR_Kotlin -->|"stores ptr"| OR_Kotlin
  OR_Kotlin -->|"release() / finalize()"| JNI_Del
  JNI_Del -->|"destroys"| OR_Cpp
```

Title: "JNI Translation and Handle Flow for OfflineRecognizer"

Sources:
- [sherpa-onnx/jni/offline-recognizer.cc:17-162]()
- [sherpa-onnx/kotlin-api/OfflineRecognizer.kt:178-203]()
- [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:91-116]()
- [sherpa-onnx/jni/common.h:1-50]()
- [sherpa-onnx/jni/offline-tts.cc:19-116]()

---

## Java and Kotlin APIs

`sherpa-onnx` provides clean, high-level API wrappers for JVM clients.

### Java API

- Located in `sherpa-onnx/java-api/`, the Java package supplies standard classes for recognizers, synthesizers, and streams.
- `LibraryUtils.java` handles cross-platform native library loading (`libsherpa-onnx-jni`) [pom.xml]().

### Kotlin API

- Located in `sherpa-onnx/kotlin-api/`, the Kotlin package uses `data class` structures for configurations and idiomatic method signatures.
- Classes such as `OfflineRecognizer`, `OnlineRecognizer`, and `OfflineTts` encapsulate native pointers and declare external JNI methods [sherpa-onnx/kotlin-api/OfflineRecognizer.kt:193-203](), [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:91-156]().
- Supports advanced backends including Whisper, Paraformer, Moonshine, Qwen3-ASR, and multiple neural TTS engines [sherpa-onnx/kotlin-api/OfflineRecognizer.kt:144-171]().

### Task to Class Mapping Table & Entity Bridge

```mermaid
graph TD
  subgraph "Natural Language Domain"
    NL_ASR["Offline Speech Recognition"]
    NL_TTS["Text-To-Speech Generation"]
    NL_VAD["Voice Activity Detection"]
  end

  subgraph "Code Entity Space"
    CE_ASR["com.k2fsa.sherpa.onnx.OfflineRecognizer"]
    CE_TTS["com.k2fsa.sherpa.onnx.OfflineTts"]
    CE_VAD["com.k2fsa.sherpa.onnx.Vad"]
  end

  NL_ASR --> CE_ASR
  NL_TTS --> CE_TTS
  NL_VAD --> CE_VAD
```

Title: "Bridging Natural Language Features to Kotlin Classes"

| Task | Java Class | Kotlin Class | Native JNI Source |
|---|---|---|---|
| Offline Speech Recognition | `OfflineRecognizer` | `OfflineRecognizer` | `offline-recognizer.cc` |
| Online Speech Recognition | `OnlineRecognizer` | `OnlineRecognizer` | `online-recognizer.cc` |
| Text-to-Speech (TTS) | `OfflineTts` | `OfflineTts` | `offline-tts.cc` |
| Voice Activity Detection | `Vad` | `Vad` | `voice-activity-detector.cc` |
| Speaker Embedding Extraction | `SpeakerEmbeddingExtractor` | `Speaker` | `speaker-embedding-extractor.cc` |
| Audio Tagging | `AudioTagging` | `AudioTagging` | `audio-tagging.cc` |
| Keyword Spotting (KWS) | `KeywordSpotter` | `KeywordSpotter` | `keyword-spotter.cc` |
| Spoken Language Identification | `SpokenLanguageIdentification` | `SpokenLanguageIdentification` | `spoken-language-identification.cc` |
| Offline Speaker Diarization | `OfflineSpeakerDiarization` | `OfflineSpeakerDiarization` | `offline-speaker-diarization.cc` |

Sources:
- [sherpa-onnx/kotlin-api/OfflineRecognizer.kt:144-203]()
- [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:91-156]()
- [pom.xml]()
- [sherpa-onnx/jni/offline-recognizer.cc:1-20]()
- [sherpa-onnx/jni/offline-tts.cc:1-20]()

---

## Android Integration

The JNI layer integrates seamlessly with Android via CMake build configurations and dedicated application modules.

### Compilation and Packaging

- Native JNI libraries are compiled using CMake with `-DSHERPA_ONNX_ENABLE_JNI=ON`, producing `libsherpa-onnx-jni.so` across target ABIs (`arm64-v8a`, `armeabi-v7a`, `x86`, `x86_64`) [android/SherpaOnnx/app/build.gradle]().
- Android apps package these `.so` libraries inside AAR archives with Java 17 compatibility configured in Gradle [android/SherpaOnnx/app/build.gradle]().

### Android Demo Applications

| Application Module | Purpose / Task | Gradle Configuration |
|---|---|---|
| `SherpaOnnx` | General streaming and offline ASR | `android/SherpaOnnx/app/build.gradle` |
| `SherpaOnnxAudioTagging` | Audio classification / tagging | `android/SherpaOnnxAudioTagging/app/build.gradle.kts` |
| `SherpaOnnxAudioTaggingWearOs` | WearOS audio tagging | `android/SherpaOnnxAudioTaggingWearOs/app/build.gradle.kts` |
| `SherpaOnnxKws` | Keyword spotting | `android/SherpaOnnxKws/app/build.gradle` |
| `SherpaOnnxSpeakerDiarization` | Multi-speaker diarization | `android/SherpaOnnxSpeakerDiarization/app/build.gradle.kts` |
| `SherpaOnnxSpeakerIdentification` | Speaker verification / ID | `android/SherpaOnnxSpeakerIdentification/app/build.gradle.kts` |
| `SherpaOnnxSpokenLanguageIdentification` | Language detection | `android/SherpaOnnxSpokenLanguageIdentification/app/build.gradle.kts` |
| `SherpaOnnxSimulateStreamingAsr` | Simulated streaming ASR | `android/SherpaOnnxSimulateStreamingAsr/app/build.gradle.kts` |
| `SherpaOnnxSimulateStreamingAsrWearOs` | WearOS streaming ASR | `android/SherpaOnnxSimulateStreamingAsrWearOs/app/build.gradle.kts` |
| `SherpaOnnx2Pass` | Two-pass hybrid ASR | `android/SherpaOnnx2Pass/app/build.gradle` |

### QNN-Accelerated Android Apps

For Qualcomm NPU hardware acceleration:
- `QnnConfig` data classes specify `backendLib`, `contextBinary`, and `systemLib` paths [sherpa-onnx/kotlin-api/OfflineRecognizer.kt:21-26](), [sherpa-onnx/jni/offline-recognizer.cc:99-110]().
- `OnlineRecognizer.prependAdspLibraryPath` permits runtime injection of ADSP search directories for Hexagon DSP execution [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:153-155]().

```mermaid
graph LR
  subgraph "Android_App_Space"
    UI["MainActivity"] -->|invokes| API["com.k2fsa.sherpa.onnx.OnlineRecognizer"]
  end

  subgraph "JNI_Bridge_Space"
    API -->|JNI call| JNI_Native["libsherpa-onnx-jni.so"]
  end

  subgraph "Hardware_Execution_Space"
    JNI_Native -->|CPU Execution| CPU["Ort::Session"]
    JNI_Native -->|Hexagon DSP / NPU| QNN["com.k2fsa.sherpa.onnx.QnnConfig"]
  end
```

Title: "Android Code to Hardware Execution Pipeline"

Sources:
- [android/SherpaOnnx/app/build.gradle]()
- [sherpa-onnx/kotlin-api/OnlineRecognizer.kt:150-155]()
- [sherpa-onnx/kotlin-api/OfflineRecognizer.kt:21-26]()
- [sherpa-onnx/jni/offline-recognizer.cc:99-110]()

---

## Build, Testing, and Distribution

### Maven and Gradle Packaging

- Java bindings are compiled with Maven (`mvn package`), generating distribution JAR artifacts [pom.xml]().
- Android modules package binaries into AAR bundles supported by automated JitPack integration [jitpack.yml:1-22]().

### Automated APK Script Generation

- Python scripts utilizing Jinja2 templates under `scripts/apk/` automatically generate build scripts for model-specific APK configurations [scripts/apk/generate-vad-asr-apk-script.py:7-30](), [scripts/apk/generate-asr-2pass-apk-script.py:1-24]().

### Continuous Integration and Standalone Tests

- Kotlin script runners (`kotlin-api-examples/run.sh`) automate JNI compilation and standalone JAR verification [kotlin-api-examples/run.sh:9-182]().
- Java API examples catalogue diverse tasks including speech enhancement, offline diarization, streaming ASR, and KWS [java-api-examples/README.md:1-183]().

Sources:
- [pom.xml]()
- [jitpack.yml:1-22]()
- [scripts/apk/generate-vad-asr-apk-script.py:7-30]()
- [scripts/apk/generate-asr-2pass-apk-script.py:1-24]()
- [kotlin-api-examples/run.sh:9-182]()
- [java-api-examples/README.md:1-183]()

---

# Page: Swift API (macOS and iOS)

# Swift API (macOS and iOS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-swift.sh](.github/scripts/test-swift.sh)
- [.github/workflows/ios.yaml](.github/workflows/ios.yaml)
- [.github/workflows/swift.yaml](.github/workflows/swift.yaml)
- [.github/workflows/test-spm.yaml](.github/workflows/test-spm.yaml)
- [Package.swift](Package.swift)
- [build-ios-no-tts.sh](build-ios-no-tts.sh)
- [build-ios-shared.sh](build-ios-shared.sh)
- [build-ios.sh](build-ios.sh)
- [c-api-examples/Makefile](c-api-examples/Makefile)
- [cmake/sherpa-onnx-static.pc.in](cmake/sherpa-onnx-static.pc.in)
- [ios-swift/SherpaOnnxAsr/SherpaOnnxAsr.xcodeproj/project.pbxproj](ios-swift/SherpaOnnxAsr/SherpaOnnxAsr.xcodeproj/project.pbxproj)
- [ios-swiftui/README.md](ios-swiftui/README.md)
- [ios-swiftui/SherpaOnnx2Pass/SherpaOnnx2Pass.xcodeproj/project.pbxproj](ios-swiftui/SherpaOnnx2Pass/SherpaOnnx2Pass.xcodeproj/project.pbxproj)
- [ios-swiftui/SherpaOnnxAsr/SherpaOnnxAsr.xcodeproj/project.pbxproj](ios-swiftui/SherpaOnnxAsr/SherpaOnnxAsr.xcodeproj/project.pbxproj)
- [ios-swiftui/SherpaOnnxLangID/SherpaOnnxLangID.xcodeproj/project.pbxproj](ios-swiftui/SherpaOnnxLangID/SherpaOnnxLangID.xcodeproj/project.pbxproj)
- [ios-swiftui/SherpaOnnxSubtitle/SherpaOnnxSubtitle.xcodeproj/project.pbxproj](ios-swiftui/SherpaOnnxSubtitle/SherpaOnnxSubtitle.xcodeproj/project.pbxproj)
- [mfc-examples/NonStreamingSpeechRecognition/sherpa-onnx-deps.props](mfc-examples/NonStreamingSpeechRecognition/sherpa-onnx-deps.props)
- [mfc-examples/NonStreamingTextToSpeech/sherpa-onnx-deps.props](mfc-examples/NonStreamingTextToSpeech/sherpa-onnx-deps.props)
- [mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props](mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props)
- [spm-examples/iOS/Package.swift](spm-examples/iOS/Package.swift)
- [spm-examples/macOS/Package.swift](spm-examples/macOS/Package.swift)
- [swift-api-examples/.gitignore](swift-api-examples/.gitignore)
- [swift-api-examples/SherpaOnnx.swift](swift-api-examples/SherpaOnnx.swift)
- [swift-api-examples/fire-red-asr.swift](swift-api-examples/fire-red-asr.swift)
- [swift-api-examples/generate-subtitles.swift](swift-api-examples/generate-subtitles.swift)
- [swift-api-examples/moonshine-v2-asr.swift](swift-api-examples/moonshine-v2-asr.swift)
- [swift-api-examples/online-speech-enhancement-voxlock-with-voice-sample.swift](swift-api-examples/online-speech-enhancement-voxlock-with-voice-sample.swift)
- [swift-api-examples/online-speech-enhancement-voxlock.swift](swift-api-examples/online-speech-enhancement-voxlock.swift)
- [swift-api-examples/run-decode-file-non-streaming.sh](swift-api-examples/run-decode-file-non-streaming.sh)
- [swift-api-examples/run-decode-file.sh](swift-api-examples/run-decode-file.sh)
- [swift-api-examples/run-fire-red-asr.sh](swift-api-examples/run-fire-red-asr.sh)
- [swift-api-examples/run-generate-subtitles-ten-vad.sh](swift-api-examples/run-generate-subtitles-ten-vad.sh)
- [swift-api-examples/run-generate-subtitles.sh](swift-api-examples/run-generate-subtitles.sh)
- [swift-api-examples/run-moonshine-v2-asr.sh](swift-api-examples/run-moonshine-v2-asr.sh)
- [swift-api-examples/run-online-speech-enhancement-voxlock-with-voice-sample.sh](swift-api-examples/run-online-speech-enhancement-voxlock-with-voice-sample.sh)
- [swift-api-examples/run-online-speech-enhancement-voxlock.sh](swift-api-examples/run-online-speech-enhancement-voxlock.sh)
- [swift-api-examples/run-speech-enhancement-voxlock-with-voice-sample.sh](swift-api-examples/run-speech-enhancement-voxlock-with-voice-sample.sh)
- [swift-api-examples/run-speech-enhancement-voxlock.sh](swift-api-examples/run-speech-enhancement-voxlock.sh)
- [swift-api-examples/speech-enhancement-voxlock-with-voice-sample.swift](swift-api-examples/speech-enhancement-voxlock-with-voice-sample.swift)
- [swift-api-examples/speech-enhancement-voxlock.swift](swift-api-examples/speech-enhancement-voxlock.swift)

</details>



The purpose of this page is to document the Swift API for `sherpa-onnx`, detailing how macOS and iOS applications integrate advanced speech processing capabilities (ASR, TTS, VAD, diarization, source separation, and speech enhancement) via C-to-Swift interoperability over the stable C API and C++ core. It covers bridging headers, wrapper classes, configuration factories, SwiftUI app examples, Swift Package Manager (SPM) integration, and XCFramework build scripts.

---

## Architecture Overview

The Swift API bridges high-level Swift application code to the performant C++ core via a stable C API and Objective-C bridging mechanisms.

### Interoperability Layers and Data Flow

1. **C++ Core (`sherpa-onnx/csrc/`)**: Implements underlying speech engines (online/offline recognizers, TTS, VAD, source separation, and speech enhancement).
2. **C API (`sherpa-onnx/c-api/c-api.h` & `c-api.cc`)**: Exposes stable opaque handles and flat configuration structs.
3. **Objective-C Bridging / Module Maps**: Exposes C declarations to Swift through module maps or bridging headers.
4. **Swift Wrappers (`swift-api-examples/SherpaOnnx.swift`)**: Implements idiomatic Swift classes and functions wrapping C handles and managing lifecycles [swift-api-examples/SherpaOnnx.swift:1-203]().

### Component Mapping: Natural Language to Code Entity Space

**Figure 1: Natural Language to Code Entity Space Bridge**

```mermaid
graph TD
    subgraph "SwiftLayer [swift-api-examples/SherpaOnnx.swift]"
        A["SherpaOnnxOnlineRecognizer"]
        B["sherpaOnnxOnlineRecognizerConfig"]
        C["SherpaOnnxOnlineRecognitionResult"]
        D["toCPointer"]
        E["SherpaOnnxOfflineTtsWrapper"]
        F["SherpaOnnxVoiceActivityDetectorWrapper"]
        H["SherpaOnnxSourceSeparatorWrapper"]
    end

    subgraph "CApiLayer [sherpa-onnx/c-api/c-api.h]"
        I["SherpaOnnxOnlineRecognizerConfig"]
        J["SherpaOnnxCreateOnlineRecognizer"]
        K["SherpaOnnxOnlineRecognizer"]
        L["SherpaOnnxOnlineRecognizerResult"]
        M["SherpaOnnxOfflineTts"]
        N["SherpaOnnxVoiceActivityDetector"]
        O["SherpaOnnxSourceSeparator"]
    end

    subgraph "CppCoreLayer [sherpa-onnx/csrc]"
        P["OnlineRecognizer"]
        Q["OfflineTts"]
        R["VoiceActivityDetector"]
        S["SourceSeparator"]
    end

    A -->|"wrapsHandle"| K
    A -->|"createdBy"| J
    B -->|"factoryFor"| I
    C -->|"wraps"| L
    D -->|"convertsString"| I
    E -->|"wrapsHandle"| M
    F -->|"wrapsHandle"| N
    H -->|"wrapsHandle"| O

    I -->|"configures"| P
    M -->|"uses"| Q
    N -->|"uses"| R
    O -->|"uses"| S
```

Sources: [swift-api-examples/SherpaOnnx.swift:1-203]()

---

## Implementation Details

### String Handling and Configuration Structs

Since the C API requires `const char *` strings, the Swift API defines `toCPointer(_:)` to marshal Swift `String` instances into UTF-8 pointers via `NSString` [swift-api-examples/SherpaOnnx.swift:16-19]().

#### Configuration Struct Constructors

Factory functions assemble configuration structs with sensible defaults:
- `sherpaOnnxOnlineTransducerModelConfig(encoder:decoder:joiner:)` [swift-api-examples/SherpaOnnx.swift:33-43]()
- `sherpaOnnxOnlineParaformerModelConfig(encoder:decoder:)` [swift-api-examples/SherpaOnnx.swift:56-64]()
- `sherpa-onnx` online CTC and model configuration helpers [swift-api-examples/SherpaOnnx.swift:66-134]()
- `sherpaOnnxFeatureConfig(sampleRate:featureDim:)` [swift-api-examples/SherpaOnnx.swift:136-143]()
- `sherpaOnnxOnlineRecognizerConfig(...)` [swift-api-examples/SherpaOnnx.swift:174-203]()

Sources: [swift-api-examples/SherpaOnnx.swift:1-203]()

---

### Streaming Automatic Speech Recognition (ASR)

Streaming ASR is managed by instantiating `SherpaOnnxOnlineRecognizer` using a config created via `sherpaOnnxOnlineRecognizerConfig` [swift-api-examples/SherpaOnnx.swift:174-203](). Results are retrieved via recognition result wrappers.

Recent model additions tested via CI scripts include:
- Qwen3-ASR (`run-qwen3-asr.sh`) [.github/scripts/test-swift.sh:68-70]()
- Moonshine v2 (`run-moonshine-v2-asr.sh`) [.github/scripts/test-swift.sh:71-73]()
- FireRedASR (`run-fire-red-asr.sh`) [.github/scripts/test-swift.sh:114-116]()
- Cohere Transcribe (`run-cohere-transcribe.sh`) [.github/scripts/test-swift.sh:56-58]()

Sources: [swift-api-examples/SherpaOnnx.swift:1-2439](), [.github/scripts/test-swift.sh:1-166]()

---

### Text-to-Speech (TTS)

Offline TTS features support VITS, Matcha, Kokoro, Piper, ZipVoice, Supertonic, and Kitten engines wrapped by `SherpaOnnxOfflineTtsWrapper`.

| Factory Function / Script | Model Description | Sources |
|---------------------------|-------------------|---------|
| `sherpaOnnxOfflineTtsConfig` / VITS | Multi-speaker English VITS / Piper | [swift-api-examples/SherpaOnnx.swift:1-2439]() |
| `run-tts-pocket-en.sh` | Pocket English voice | [.github/scripts/test-swift.sh:18-20]() |
| `run-tts-supertonic-en.sh` | Supertonic English voice | [.github/scripts/test-swift.sh:22-25]() |
| `run-tts-kitten-en-lexicon.sh` | Kitten English voice with lexicon | [.github/scripts/test-swift.sh:26-29]() |
| `run-tts-matcha-zh-lexicon.sh` | Chinese Matcha model | [.github/scripts/test-swift.sh:42-45]() |
| `run-tts-kokoro-en-lexicon.sh` | Multilingual Kokoro model | [.github/scripts/test-swift.sh:38-41]() |

Sources: [swift-api-examples/SherpaOnnx.swift:1-2439](), [.github/scripts/test-swift.sh:1-166]()

---

## Platform Integrations

### iOS Swift and SwiftUI App Examples

- **Resource Utilities:** Helper functions fetch application bundle resource paths for models, tokens, and lexicons.
- **Subtitle Generation Pipeline:** Combines VAD (`SherpaOnnxVoiceActivityDetectorWrapper`) and offline ASR to segment audio and write `.srt` subtitle files [swift-api-examples/generate-subtitles.swift:1-238](). Tested in CI via Xcode projects like `SherpaOnnxAsr`, `SherpaOnnx2Pass`, `SherpaOnnxLangID`, and `SherpaOnnxSubtitle` [ios-swiftui/SherpaOnnxSubtitle/SherpaOnnxSubtitle.xcodeproj/project.pbxproj:1-429](), [.github/workflows/ios.yaml:1-209]().

**Figure 2: Subtitle Generation Pipeline Flow**

```mermaid
graph TD
    subgraph "AudioProcessingPipeline [swift-api-examples/generate-subtitles.swift]"
        A["AVAudioFileWav"] --> B["AVAudioPCMBufferFloat32"]
        B --> C["ConvertBufferToFloatArray"]
        C --> D["SherpaOnnxVoiceActivityDetectorWrapper"]
        D --> E["PopVoicedSegments"]
        E --> F["SherpaOnnxOfflineRecognizerSegments"]
        F --> G["CollectSpeechSegmentsTimestampsText"]
        G --> H["GenerateSRTFile"]
    end
```

Sources: [swift-api-examples/generate-subtitles.swift:1-238](), [ios-swiftui/SherpaOnnxSubtitle/SherpaOnnxSubtitle.xcodeproj/project.pbxproj:1-429](), [.github/workflows/ios.yaml:1-209]()

---

### Swift Package Manager (SPM) Integration

`Package.swift` defines target dependencies for `SherpaOnnx` and `SherpaOnnxShared`, linking binary XCFramework targets for macOS and iOS with `onnxruntime-libs` [Package.swift:1-179](). CI workflows test both local package paths (`spm-examples/macOS/`, `spm-examples/iOS/`) and remote binary resolution [.github/workflows/test-spm.yaml:1-138]().

Sources: [Package.swift:1-179](), [.github/workflows/test-spm.yaml:1-138]()

---

### Distribution and XCFramework Packaging

Build scripts generate XCFrameworks for iOS and macOS:
- `build-ios.sh`: Configures CMake with `-DBUILD_SHARED_LIBS=OFF`, compiles static library slices for device (`arm64`) and simulators (`arm64`, `x86_64`), packs them into static archives, and bundles headers with module maps [build-ios.sh:1-194]().
- `build-ios-shared.sh`: Builds dynamic library slices (`libsherpa-onnx-c-api.dylib`) for device and simulators using `lipo`, packaging them into `SherpaOnnxC.framework` with custom `Info.plist` and module maps [build-ios-shared.sh:1-198]().
- `build-ios-no-tts.sh`: Provides an optimized build variant with TTS disabled (`-DSHERPA_ONNX_ENABLE_TTS=OFF`) to reduce binary size for constrained environments [build-ios-no-tts.sh:37-37]().

Sources: [build-ios.sh:1-194](), [build-ios-shared.sh:1-198](), [build-ios-no-tts.sh:1-193]()

---

## Data Flow Diagrams

**Figure 3: Swift API Architecture Layers and Flow**

```mermaid
graph LR
    subgraph "UserSwiftCode"
        S["SherpaOnnxOnlineRecognizer"]
        F["SwiftConfigFactories"]
        G["toCPointer"]
    end

    subgraph "SwiftCInterop"
        C["SherpaOnnxOnlineRecognizerConfig"]
        B["BridgingHeader"]
    end

    subgraph "CoreCppLibrary"
        P["OnlineRecognizer"]
    end

    S -->|"uses"| F
    S -->|"calls"| C
    F -->|"creates"| C
    C -->|"exposedVia"| B
    B -->|"calls"| P
```

Sources: [swift-api-examples/SherpaOnnx.swift:1-203](), [build-ios-shared.sh:1-198]()

---

## Summary

The `sherpa-onnx` Swift API provides a robust, idiomatic interface for Apple platforms, leveraging stable C APIs, automated XCFramework packaging scripts, Swift Package Manager integration, and extensive SwiftUI/CLI examples spanning ASR, TTS, VAD, and source separation.

Sources: [swift-api-examples/SherpaOnnx.swift:1-203](), [Package.swift:1-179](), [build-ios-shared.sh:1-198]()

---

# Page: Go Bindings

# Go Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-go-package.yaml](.github/workflows/test-go-package.yaml)
- [.github/workflows/test-go.yaml](.github/workflows/test-go.yaml)
- [go-api-examples/non-streaming-decode-files/.gitignore](go-api-examples/non-streaming-decode-files/.gitignore)
- [go-api-examples/non-streaming-decode-files/go.mod](go-api-examples/non-streaming-decode-files/go.mod)
- [go-api-examples/non-streaming-decode-files/main.go](go-api-examples/non-streaming-decode-files/main.go)
- [go-api-examples/non-streaming-tts/main.go](go-api-examples/non-streaming-tts/main.go)
- [go-api-examples/non-streaming-tts/run-matcha-en.sh](go-api-examples/non-streaming-tts/run-matcha-en.sh)
- [go-api-examples/non-streaming-tts/run-matcha-zh.sh](go-api-examples/non-streaming-tts/run-matcha-zh.sh)
- [go-api-examples/non-streaming-tts/run-vits-piper-en_US-lessac-medium.sh](go-api-examples/non-streaming-tts/run-vits-piper-en_US-lessac-medium.sh)
- [go-api-examples/non-streaming-tts/run-vits-zh-aishell3.sh](go-api-examples/non-streaming-tts/run-vits-zh-aishell3.sh)
- [go-api-examples/real-time-speech-recognition-from-microphone/go.mod](go-api-examples/real-time-speech-recognition-from-microphone/go.mod)
- [go-api-examples/real-time-speech-recognition-from-microphone/main.go](go-api-examples/real-time-speech-recognition-from-microphone/main.go)
- [go-api-examples/streaming-decode-files/go.mod](go-api-examples/streaming-decode-files/go.mod)
- [go-api-examples/streaming-decode-files/main.go](go-api-examples/streaming-decode-files/main.go)
- [nodejs-examples/test-offline-nemo-ctc.js](nodejs-examples/test-offline-nemo-ctc.js)
- [nodejs-examples/test-offline-paraformer.js](nodejs-examples/test-offline-paraformer.js)
- [nodejs-examples/test-offline-transducer.js](nodejs-examples/test-offline-transducer.js)
- [nodejs-examples/test-offline-whisper.js](nodejs-examples/test-offline-whisper.js)
- [scripts/go/_internal/build_windows_arm64.go](scripts/go/_internal/build_windows_arm64.go)
- [scripts/go/_internal/lib/aarch64-pc-windows-gnu/.gitkeep](scripts/go/_internal/lib/aarch64-pc-windows-gnu/.gitkeep)
- [scripts/go/_internal/non-streaming-tts/run-matcha-en.sh](scripts/go/_internal/non-streaming-tts/run-matcha-en.sh)
- [scripts/go/_internal/non-streaming-tts/run-matcha-zh.sh](scripts/go/_internal/non-streaming-tts/run-matcha-zh.sh)
- [scripts/go/defines.go.jinja](scripts/go/defines.go.jinja)
- [scripts/go/generate.py](scripts/go/generate.py)
- [scripts/go/release.sh](scripts/go/release.sh)
- [scripts/go/sherpa_onnx.go](scripts/go/sherpa_onnx.go)

</details>



The Go bindings for `sherpa-onnx` provide a high-performance interface to the underlying C++ speech and audio processing core via CGO [scripts/go/sherpa_onnx.go:1-39](). They enable Go applications to perform streaming and non-streaming Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Voice Activity Detection (VAD), speaker identification, punctuation restoration, audio tagging, source separation, and other audio analysis tasks across multiple platforms such as Linux, Windows, and macOS [scripts/go/sherpa_onnx.go:1-39](). The Go API wraps stable C API native pointers into idiomatic Go structs and manages memory explicitly, bridging between Go’s garbage collector and native C++ resources [scripts/go/sherpa_onnx.go:40-181]().

Sources:
- [scripts/go/sherpa_onnx.go:1-181]()

---

## Architecture Overview

The Go bindings implement a layered architecture that separates concerns clearly between natural language requests, Go structs, CGO integration, the stable C API, and the underlying C++ core engine.

### Go Binding Stack and CGO Bridge

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLUser["Go Developer / User Program"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        GoWrapper["package sherpa_onnx\n[scripts/go/sherpa_onnx.go:40-50]()"]
        CGOBridge["CGO Link / #include c-api.h\n[scripts/go/sherpa_onnx.go:42-46]()"]
        CAPI["C API Layer\n[c-api.h]()"]
        CPPCore["C++ Core Engine\n[sherpa-onnx/csrc/]()"]
    end

    NLUser -->|Invokes API| GoWrapper
    GoWrapper -->|Bridges via CGO| CGOBridge
    CGOBridge -->|Calls functions| CAPI
    CAPI -->|Executes| CPPCore
```

Sources:
- [scripts/go/sherpa_onnx.go:1-50]()

---

## Data Flow and CGO Bridge Details

The Go-to-native data flow passes calls from Go into the C API functions, which forward to the native C++ sherpa-onnx engine. Native pointers are stored as `unsafe.Pointer` or explicit C struct pointers inside Go structs such as `OnlineRecognizer` and `OnlineStream` [scripts/go/sherpa_onnx.go:173-181](). For callback scenarios, native code invokes Go-exported functions via CGO [scripts/go/sherpa_onnx.go:44-45]().

### Streaming ASR Data Flow and Entity Mapping

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLRequest["Streaming Audio Recognition Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        MainFn["main()\n[go-api-examples/streaming-decode-files/main.go:11-74]()"]
        RecogStruct["OnlineRecognizer\n[scripts/go/sherpa_onnx.go:174-176]()"]
        StreamStruct["OnlineStream\n[scripts/go/sherpa_onnx.go:178-181]()"]
        NewRecog["NewOnlineRecognizer()\n[scripts/go/sherpa_onnx.go:196]()"]
        NewStream["NewOnlineStream()\n[scripts/go/sherpa_onnx.go:210]()"]
        CAPI_Recog["SherpaOnnxCreateOnlineRecognizer()\n[c-api.h]()"]
        CAPI_Stream["SherpaOnnxCreateOnlineStream()\n[c-api.h]()"]
        CPPCoreEngine["sherpa-onnx C++ Core Engine\n[sherpa-onnx/csrc/]()"]
    end

    NLRequest -->|Initiates| MainFn
    MainFn -->|Passes OnlineRecognizerConfig| NewRecog
    NewRecog -->|Calls C API| CAPI_Recog
    CAPI_Recog -->|Allocates| CPPCoreEngine
    MainFn -->|Creates stream| NewStream
    NewStream -->|Calls C API| CAPI_Stream
    CAPI_Stream -->|Initializes stream| CPPCoreEngine
    StreamStruct -->|AcceptWaveform() / Decode()| CPPCoreEngine
```

Sources:
- [scripts/go/sherpa_onnx.go:53-181]()
- [scripts/go/sherpa_onnx.go:196-215]()
- [go-api-examples/streaming-decode-files/main.go:11-74]()

---

## Memory Management and Object Lifecycle

Go’s garbage collector does not manage native C++ memory. Therefore, the Go bindings require explicit management of native objects via `Delete()` functions to avoid memory leaks. The common lifecycle pattern consists of:

1. **Creation:** Constructor functions like `NewOnlineRecognizer()` or `NewOfflineRecognizer()` allocate native structures and return Go structs embedding C pointers [scripts/go/sherpa_onnx.go:196-209]().
2. **Execution:** Methods on structs invoke C API functions on the inner pointers [scripts/go/sherpa_onnx.go:210-390]().
3. **Destruction:** Explicit destructor functions like `DeleteOnlineRecognizer()` invoke `SherpaOnnxDestroyOnlineRecognizer()` and nullify the pointer to prevent use-after-free [scripts/go/sherpa_onnx.go:188-192]().

### Lifecycle Table

| Go Type                 | Constructor Function       | Destructor Function        | Native Pointer Type                          |
|-------------------------|---------------------------|----------------------------|---------------------------------------------|
| `OnlineRecognizer`       | `NewOnlineRecognizer()`    | `DeleteOnlineRecognizer()` | `*C.struct_SherpaOnnxOnlineRecognizer`      |
| `OnlineStream`           | `NewOnlineStream()`        | `DeleteOnlineStream()`     | `*C.struct_SherpaOnnxOnlineStream`          |
| `OfflineRecognizer`      | `NewOfflineRecognizer()`   | `DeleteOfflineRecognizer()`| `*C.struct_SherpaOnnxOfflineRecognizer`    |
| `OfflineStream`          | `NewOfflineStream()`       | `DeleteOfflineStream()`    | `*C.struct_SherpaOnnxOfflineStream`         |
| `OfflineTts`             | `NewOfflineTts()`          | `DeleteOfflineTts()`       | `*C.struct_SherpaOnnxOfflineTts`            |
| `VoiceActivityDetector`  | `NewVoiceActivityDetector()`| `DeleteVoiceActivityDetector()` | `*C.struct_SherpaOnnxVoiceActivityDetector`|

### Example: Freeing an OnlineRecognizer

```go
recognizer := sherpa.NewOnlineRecognizer(&config)
// Use the recognizer for streaming ASR...

// Explicitly delete to release native memory
sherpa.DeleteOnlineRecognizer(recognizer)
recognizer.impl = nil // Avoid accidental reuse
```

Sources:
- [scripts/go/sherpa_onnx.go:188-192]()
- [scripts/go/sherpa_onnx.go:196-209]()

---

## Shared Library Distribution for Multiple Architectures

The Go bindings depend on shared native libraries exposing the C API. Libraries are built and distributed per platform/architecture with consistent naming schemes. Platforms supported include:

| Platform | Architecture(s)         | Library File Extension | Build / Link Files |
|----------|------------------------|-----------------------|--------------------|
| Linux    | x86_64, aarch64, armhf | `.so`                 | [.github/workflows/test-go.yaml:135-138]() |
| macOS    | x86_64, arm64          | `.dylib`              | [scripts/go/_internal/build_windows_arm64.go:1-6]() |
| Windows  | x64, x86, arm64        | `.dll`, `.lib`        | [scripts/go/_internal/build_windows_arm64.go:1-6]() |

The GitHub Actions workflows build these shared libs with `-DBUILD_SHARED_LIBS=ON` and place them in architecture-specific directories such as `x86_64-pc-windows-gnu` or `aarch64-apple-darwin` for linking with Go bindings [.github/workflows/test-go.yaml:73-155](). The release script `scripts/go/release.sh` automates fetching packaged wheels and synchronizing binaries across remote Go wrapper repositories [scripts/go/release.sh:70-195]().

Sources:
- [.github/workflows/test-go.yaml:73-155]()
- [scripts/go/release.sh:70-195]()
- [scripts/go/_internal/build_windows_arm64.go:1-6]()

---

## Usage Examples

The Go bindings provide extensive example programs located in `go-api-examples/` covering all major speech and audio tasks.

### 1. Offline Automatic Speech Recognition

Offline ASR decodes pre-recorded audio files using models such as Whisper, Paraformer, transducer, NeMo CTC, SenseVoice, and Qwen3-ASR [go-api-examples/non-streaming-decode-files/main.go:14-71]().

#### Offline ASR Sequence Diagram

```mermaid
sequenceDiagram
    participant GoApp as Main Function\n[go-api-examples/non-streaming-decode-files/main.go:11-107]
    participant OR as OfflineRecognizer\n[scripts/go/sherpa_onnx.go]
    participant OS as OfflineStream\n[scripts/go/sherpa_onnx.go]
    participant CAPI as C API Layer\n[c-api.h]
    participant CPPCore as C++ Core\n[sherpa-onnx/csrc]

    GoApp->>OR: NewOfflineRecognizer(&config)
    GoApp->>OS: NewOfflineStream(recognizer)
    GoApp->>OS: AcceptWaveform(wave.SampleRate, wave.Samples)
    GoApp->>OR: Decode(stream)
    OR->>CAPI: SherpaOnnxDecodeOfflineStream()
    CAPI->>CPPCore: Run inference and decoding
    CPPCore->>CAPI: Return decoding result
    CAPI->>OS: Deliver result
    GoApp->>OS: GetResult()
    OS-->>GoApp: OfflineRecognizerResult
    GoApp->>OS: DeleteOfflineStream(stream)
    GoApp->>OR: DeleteOfflineRecognizer(recognizer)
```

Sources:
- [go-api-examples/non-streaming-decode-files/main.go:11-107]()
- [scripts/go/sherpa_onnx.go:486-505]()

---

### 2. Text-to-Speech (TTS)

Supports offline TTS engines including VITS/Piper, Matcha, Kokoro, Kitten, Supertonic, and ZipVoice [go-api-examples/non-streaming-tts/main.go:20-48]().

| Parameter         | Description                              | Reference                         |
|-------------------|------------------------------------------|----------------------------------|
| `Speed`           | Speech speed scaling; >1 faster          | [go-api-examples/non-streaming-tts/main.go:50]() |
| `Sid`             | Speaker ID for multi-speaker models      | [go-api-examples/non-streaming-tts/main.go:59]() |
| `SilenceScale`    | Scale for silence segment duration       | [go-api-examples/non-streaming-tts/main.go:80]() |

#### TTS Example Basic Flow

```go
tts := sherpa.NewOfflineTts(&config)
defer sherpa.DeleteOfflineTts(tts)
cfg := sherpa.GenerationConfig{
    SilenceScale: 0.2,
    Speed:        float32(math.Max(float64(speed), 1e-6)),
    Sid:          sid,
}
audio := tts.GenerateWithConfig(text, &cfg, nil)
audio.Save(filename)
```

Sources:
- [go-api-examples/non-streaming-tts/main.go:73-90]()

---

### 3. Voice Activity Detection and Streaming ASR

Real-time microphone audio streaming is implemented using libraries like `malgo` combined with `sherpa.OnlineStream`. Audio chunks are accepted into the stream, and decoding runs iteratively when `recognizer.IsReady(stream)` is true [go-api-examples/streaming-decode-files/main.go:67-69]().

Sources:
- [go-api-examples/streaming-decode-files/main.go:67-69]()

---

## Task Support Matrix

The Go bindings support a broad range of speech and audio tasks, verified by CI test workflows [.github/workflows/test-go-package.yaml:23-157]():

| Task                        | Config Struct                | Go Example Directory                        |
|-----------------------------|-----------------------------|--------------------------------------------|
| Streaming ASR               | `OnlineRecognizerConfig`      | `streaming-decode-files`                    |
| Offline ASR                | `OfflineRecognizerConfig`     | `non-streaming-decode-files`                |
| Text-to-Speech (TTS)       | `OfflineTtsConfig`            | `non-streaming-tts`                         |
| Speaker Identification     | `SpeakerEmbeddingExtractorConfig` | `speaker-identification`                    |
| Voice Activity Detection (VAD)| `VadModelConfig`             | `vad`                                       |
| Source Separation           | `OfflineSourceExtractionConfig` | `source-separation`                     |
| Speech Enhancement         | `OfflineSpeechEnhancementConfig` | `speech-enhancement-gtcrn`                  |
| Punctuation                 | `OfflinePunctuationConfig`    | `add-punctuation`                            |

Sources:
- [scripts/go/sherpa_onnx.go:53-163]()
- [.github/workflows/test-go-package.yaml:23-157]()

---

## Glossary and Reference to Key Go API Structs and Methods

| Go Type               | Native Pointer Type                           | Common Methods                          |
|-----------------------|----------------------------------------------|---------------------------------------|
| `OnlineRecognizer`    | `*C.struct_SherpaOnnxOnlineRecognizer`       | `IsReady(*OnlineStream)`, `Decode(*OnlineStream)`, `GetResult(*OnlineStream)` |
| `OnlineStream`        | `*C.struct_SherpaOnnxOnlineStream`           | `AcceptWaveform(sampleRate int, samples []float32)`, `GetResult()` |
| `OfflineRecognizer`   | `*C.struct_SherpaOnnxOfflineRecognizer`      | `Decode(*OfflineStream)`                |
| `OfflineStream`       | `*C.struct_SherpaOnnxOfflineStream`          | `AcceptWaveform()`, `GetResult()`       |
| `OfflineTts`          | `*C.struct_SherpaOnnxOfflineTts`             | `GenerateWithConfig(text string, cfg *GenerationConfig, cb AudioCallback)` |
| `VoiceActivityDetector` | `*C.struct_SherpaOnnxVoiceActivityDetector` | `IsSpeech(samples []float32)`            |

Sources:
- [scripts/go/sherpa_onnx.go:1-390]()

---

# Page: Rust Bindings

# Rust Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-rust.sh](.github/scripts/test-rust.sh)
- [.github/workflows/test-rust-package-static.yaml](.github/workflows/test-rust-package-static.yaml)
- [.github/workflows/test-rust-package.yaml](.github/workflows/test-rust-package.yaml)
- [.github/workflows/test-rust.yaml](.github/workflows/test-rust.yaml)
- [rust-api-examples/Cargo.lock](rust-api-examples/Cargo.lock)
- [rust-api-examples/Cargo.toml](rust-api-examples/Cargo.toml)
- [rust-api-examples/README.md](rust-api-examples/README.md)
- [rust-api-examples/examples/offline_speech_enhancement_voxlock.rs](rust-api-examples/examples/offline_speech_enhancement_voxlock.rs)
- [rust-api-examples/examples/offline_speech_enhancement_voxlock_with_voice_sample.rs](rust-api-examples/examples/offline_speech_enhancement_voxlock_with_voice_sample.rs)
- [rust-api-examples/examples/streaming_speech_enhancement_voxlock.rs](rust-api-examples/examples/streaming_speech_enhancement_voxlock.rs)
- [rust-api-examples/examples/streaming_speech_enhancement_voxlock_with_voice_sample.rs](rust-api-examples/examples/streaming_speech_enhancement_voxlock_with_voice_sample.rs)
- [rust-api-examples/examples/telespeech_ctc.rs](rust-api-examples/examples/telespeech_ctc.rs)
- [rust-api-examples/for-advanced-users.md](rust-api-examples/for-advanced-users.md)
- [rust-api-examples/run-kitten-tts-en-phonemize.sh](rust-api-examples/run-kitten-tts-en-phonemize.sh)
- [rust-api-examples/run-kokoro-tts-en-phonemize.sh](rust-api-examples/run-kokoro-tts-en-phonemize.sh)
- [rust-api-examples/run-telespeech-ctc.sh](rust-api-examples/run-telespeech-ctc.sh)
- [sherpa-onnx/rust/sherpa-onnx-sys/Cargo.toml](sherpa-onnx/rust/sherpa-onnx-sys/Cargo.toml)
- [sherpa-onnx/rust/sherpa-onnx-sys/build.rs](sherpa-onnx/rust/sherpa-onnx-sys/build.rs)
- [sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs](sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs)
- [sherpa-onnx/rust/sherpa-onnx-sys/src/offline_asr.rs](sherpa-onnx/rust/sherpa-onnx-sys/src/offline_asr.rs)
- [sherpa-onnx/rust/sherpa-onnx-sys/src/speech_denoiser.rs](sherpa-onnx/rust/sherpa-onnx-sys/src/speech_denoiser.rs)
- [sherpa-onnx/rust/sherpa-onnx-sys/src/wave.rs](sherpa-onnx/rust/sherpa-onnx-sys/src/wave.rs)
- [sherpa-onnx/rust/sherpa-onnx/Cargo.toml](sherpa-onnx/rust/sherpa-onnx/Cargo.toml)
- [sherpa-onnx/rust/sherpa-onnx/README.md](sherpa-onnx/rust/sherpa-onnx/README.md)
- [sherpa-onnx/rust/sherpa-onnx/src/display.rs](sherpa-onnx/rust/sherpa-onnx/src/display.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/kws.rs](sherpa-onnx/rust/sherpa-onnx/src/kws.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/lib.rs](sherpa-onnx/rust/sherpa-onnx/src/lib.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/offline_asr.rs](sherpa-onnx/rust/sherpa-onnx/src/offline_asr.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/offline_punctuation.rs](sherpa-onnx/rust/sherpa-onnx/src/offline_punctuation.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/offline_speech_denoiser.rs](sherpa-onnx/rust/sherpa-onnx/src/offline_speech_denoiser.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/online_asr.rs](sherpa-onnx/rust/sherpa-onnx/src/online_asr.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/online_punctuation.rs](sherpa-onnx/rust/sherpa-onnx/src/online_punctuation.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/online_speech_denoiser.rs](sherpa-onnx/rust/sherpa-onnx/src/online_speech_denoiser.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/speaker_embedding.rs](sherpa-onnx/rust/sherpa-onnx/src/speaker_embedding.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/spoken_language_identification.rs](sherpa-onnx/rust/sherpa-onnx/src/spoken_language_identification.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/tts.rs](sherpa-onnx/rust/sherpa-onnx/src/tts.rs)
- [sherpa-onnx/rust/sherpa-onnx/src/utils.rs](sherpa-onnx/rust/sherpa-onnx/src/utils.rs)

</details>



The purpose and scope of this section is to provide a comprehensive technical reference for the `sherpa-onnx` Rust bindings, covering the raw FFI crate (`sherpa-onnx-sys`), the safe RAII wrapper crate (`sherpa-onnx`), link-time build script logic (`build.rs`), Cargo configuration patterns, and the comprehensive suite of examples under `rust-api-examples/`.

Sources:
- [rust-api-examples/README.md:1-40]()
- [sherpa-onnx/rust/sherpa-onnx/src/lib.rs:1-15]()
- [sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:1-20]()

---

## Crate Architecture and Organization

The Rust integration consists of two primary crates:

- **`sherpa-onnx-sys`**: Raw Foreign Function Interface (FFI) bindings directly exposing the `sherpa-onnx` C API as unsafe Rust functions and types.
- **`sherpa-onnx`**: A safe, higher-level Rust wrapper crate providing RAII-owned abstractions, idiomatic Rust configuration structs, and automatic resource management via `Drop` traits.

### Crate Roles

| Crate | Responsibility | Location |
|---|---|---|
| `sherpa-onnx-sys` | Raw FFI bindings to the sherpa-onnx C API. Declares all `extern "C"` functions and C structs as Rust unsafe types. | [sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:1-63](), [sherpa-onnx/rust/sherpa-onnx-sys/Cargo.toml:1-35]() |
| `sherpa-onnx` | Safe Rust abstraction wrappers that manage the lifetime of underlying C pointers using RAII and convert between Rust and C data structures. | [sherpa-onnx/rust/sherpa-onnx/src/lib.rs:1-127](), [sherpa-onnx/rust/sherpa-onnx/Cargo.toml:1-34]() |

Sources:
- [sherpa-onnx/rust/sherpa-onnx/src/lib.rs:1-15]()
- [sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:1-43]()
- [sherpa-onnx/rust/sherpa-onnx-sys/Cargo.toml:1-35]()
- [sherpa-onnx/rust/sherpa-onnx/Cargo.toml:1-34]()

### Relationship Diagram: Natural Language Space to Code Entity Space (Rust Types to C API Handles)

This diagram bridges natural language functional concepts to exact Rust module structures and raw C FFI entry points in `sherpa-onnx-sys`.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        ASR["Offline Speech Recognition"]
        TTS["Text-to-Speech Engine"]
        VAD["Voice Activity Detection"]
    end

    subgraph CodeSpace["Code Entity Space"]
        OfflineRecognizerStruct["OfflineRecognizer in sherpa-onnx/src/offline_asr.rs"]
        OfflineRecognizerSys["SherpaOnnxOfflineRecognizer in sherpa-onnx-sys/src/offline_asr.rs"]
        OfflineTtsStruct["OfflineTts in sherpa-onnx/src/tts.rs"]
        OfflineTtsSys["SherpaOnnxOfflineTts in sherpa-onnx-sys/src/tts.rs"]
        VadStruct["VoiceActivityDetector in sherpa-onnx/src/vad.rs"]
        VadSys["SherpaOnnxVoiceActivityDetector in sherpa-onnx-sys/src/vad.rs"]
    end

    ASR --> OfflineRecognizerStruct
    OfflineRecognizerStruct --> OfflineRecognizerSys
    TTS --> OfflineTtsStruct
    OfflineTtsStruct --> OfflineTtsSys
    VAD --> VadStruct
    VadStruct --> VadSys
```

Sources:
- [sherpa-onnx/rust/sherpa-onnx/src/lib.rs:1-15]()
- [sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:35-63]()

---

## Build System (`build.rs`) and Linking Logic

The Rust crates manage compilation and linking against `sherpa-onnx` native binaries through `sherpa-onnx-sys/build.rs`.

### Linking Modes

- **Static Linking (default):**
  Enabled by default via cargo features (`default = ["static"]`). The native `sherpa-onnx` libraries and all dependencies (such as `onnxruntime`, `kaldi-decoder-core`, `kaldi-native-fbank-core`, `kissfft-float`) are linked statically [sherpa-onnx/rust/sherpa-onnx-sys/build.rs:16-30]().
- **Shared Linking:**
  Enabled by passing `--no-default-features --features shared` [rust-api-examples/README.md:31-35](). The build script automatically configures RPATHs on Unix platforms and copies required runtime DLLs next to binaries on Windows [sherpa-onnx/rust/sherpa-onnx-sys/build.rs:64-84]().

Sources:
- [sherpa-onnx/rust/sherpa-onnx-sys/Cargo.toml:22-26]()
- [sherpa-onnx/rust/sherpa-onnx-sys/build.rs:16-90]()
- [rust-api-examples/README.md:31-35]()

### Automatic Dependency Download and Environment Variables

If `SHERPA_ONNX_LIB_DIR` is not set in the environment, `build.rs` inspects `CARGO_CFG_TARGET_OS` and `CARGO_CFG_TARGET_ARCH`, fetches the matching prebuilt release archive from GitHub releases (or copies it from `SHERPA_ONNX_ARCHIVE_DIR` if specified), extracts it into `OUT_DIR`, and emits appropriate cargo link directives [sherpa-onnx/rust/sherpa-onnx-sys/build.rs:46-190]().

- `SHERPA_ONNX_LIB_DIR`: Path to a directory containing pre-built native libraries (`.so`, `.dylib`, `.dll`, `.a`) [sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:8-13]().
- `SHERPA_ONNX_ARCHIVE_DIR`: Path to a directory containing pre-downloaded archive files (`.tar.bz2` or `.xcframework.zip`) [sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:14-19]().

Sources:
- [sherpa-onnx/rust/sherpa-onnx-sys/build.rs:46-190]()
- [sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:5-20]()

---

## Cargo Configuration and Usage

### Adding Dependencies in `Cargo.toml`

For standard static linking [sherpa-onnx/rust/sherpa-onnx/src/lib.rs:23-27]():
```toml
[dependencies]
sherpa-onnx = "2.0.1"
```

For shared linking [sherpa-onnx/rust/sherpa-onnx/src/lib.rs:29-34]():
```toml
[dependencies]
sherpa-onnx = { version = "2.0.1", default-features = false, features = ["shared"] }
```

Sources:
- [sherpa-onnx/rust/sherpa-onnx/src/lib.rs:23-35]()
- [sherpa-onnx/rust/sherpa-onnx/Cargo.toml:22-25]()

---

## `rust-api-examples` and Major Tasks

The `rust-api-examples/` directory provides runnable examples covering all major capabilities of `sherpa-onnx` [rust-api-examples/README.md:1-40]().

### Data Flow Overview: Audio Stream to Inference Result

```mermaid
graph TD
    subgraph AudioInput["Input Layer"]
        CPAL["cpal microphone stream"]
        WavFile["Wave file loader"]
    end

    subgraph RustSafeAPI["Safe Rust Wrapper sherpa-onnx"]
        StreamObj["OnlineStream / OfflineStream"]
        RecognizerObj["OnlineRecognizer / OfflineRecognizer"]
    end

    subgraph NativeFFI["Raw FFI sherpa-onnx-sys"]
        SysCalls["SherpaOnnxCreateOfflineRecognizer()"]
    end

    CPAL --> StreamObj
    WavFile --> StreamObj
    StreamObj --> RecognizerObj
    RecognizerObj --> SysCalls
```

Sources:
- [rust-api-examples/README.md:1-88]()
- [rust-api-examples/Cargo.toml:1-40]()
- [sherpa-onnx/rust/sherpa-onnx/src/lib.rs:1-15]()

### Relationship Diagram: Task Space to Rust Example Modules (Bridge Natural Language Space to Code Entity Space)

```mermaid
graph TD
    subgraph NaturalLanguage["Task Space"]
        TaskASR["Automatic Speech Recognition"]
        TaskTTS["Text-to-Speech"]
        TaskDiarization["Speaker Diarization"]
    end

    subgraph CodeSpace["Code Entity Space"]
        ExampleASR["rust-api-examples/examples/sense_voice.rs"]
        ExampleTTS["rust-api-examples/examples/kokoro_tts_en_lexicon.rs"]
        ExampleDiarization["rust-api-examples/examples/offline_speaker_diarization.rs"]
    end

    TaskASR --> ExampleASR
    TaskTTS --> ExampleTTS
    TaskDiarization --> ExampleDiarization
```

Sources:
- [rust-api-examples/README.md:42-88]()
- [.github/scripts/test-rust.sh:1-134]()

### Supported Task Examples

| Task Category | Representative Examples |
|---|---|
| **Automatic Speech Recognition (ASR)** | `sense_voice`, `whisper`, `cohere_transcribe`, `qwen3_asr`, `moonshine_v2`, `paraformer`, `streaming_zipformer_en`, `medasr_ctc`, `telespeech_ctc` [rust-api-examples/README.md:61-72](), [.github/scripts/test-rust.sh:98-103]() |
| **Text-to-Speech (TTS)** | `supertonic_tts`, `zipvoice_tts_lexicon`, `pocket_tts`, `kokoro_tts_en_lexicon`, `matcha_tts_en_lexicon`, `vits_tts_lexicon` [rust-api-examples/README.md:46-60]() |
| **Voice Activity Detection (VAD)** | `silero_vad_remove_silence`, `ten_vad_remove_silence` [.github/scripts/test-rust.sh:104-106]() |
| **Speaker Processing & Diarization** | `speaker_embedding_extractor`, `speaker_embedding_manager`, `offline_speaker_diarization` [rust-api-examples/README.md:84-87]() |
| **Speech Enhancement & Denoising** | `offline_speech_enhancement_gtcrn`, `streaming_speech_enhancement_dpdfnet`, `offline_speech_enhancement_voxlock` [rust-api-examples/README.md:74-77](), [.github/scripts/test-rust.sh:12-15]() |
| **Other Utilities** | `online_punctuation`, `keyword_spotter`, `spoken_language_identification`, `audio_tagging_zipformer` [rust-api-examples/README.md:78-83]() |

Sources:
- [rust-api-examples/README.md:42-88]()
- [.github/scripts/test-rust.sh:1-134]()
- [sherpa-onnx/rust/sherpa-onnx/src/offline_speech_denoiser.rs:1-88]()

---

# Page: .NET (C#) Bindings

# .NET (C#) Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-dot-net.sh](.github/scripts/test-dot-net.sh)
- [.github/workflows/dot-net.yaml](.github/workflows/dot-net.yaml)
- [.github/workflows/release-dart-package.yaml](.github/workflows/release-dart-package.yaml)
- [.github/workflows/test-dot-net-nuget.yaml](.github/workflows/test-dot-net-nuget.yaml)
- [.github/workflows/test-dot-net.yaml](.github/workflows/test-dot-net.yaml)
- [dotnet-examples/Common/Common.csproj](dotnet-examples/Common/Common.csproj)
- [dotnet-examples/offline-decode-files/Program.cs](dotnet-examples/offline-decode-files/Program.cs)
- [dotnet-examples/offline-decode-files/offline-decode-files.csproj](dotnet-examples/offline-decode-files/offline-decode-files.csproj)
- [dotnet-examples/offline-punctuation/run.sh](dotnet-examples/offline-punctuation/run.sh)
- [dotnet-examples/online-decode-files/Program.cs](dotnet-examples/online-decode-files/Program.cs)
- [dotnet-examples/online-decode-files/online-decode-files.csproj](dotnet-examples/online-decode-files/online-decode-files.csproj)
- [dotnet-examples/sherpa-onnx.sln](dotnet-examples/sherpa-onnx.sln)
- [dotnet-examples/speech-enhancement-voxlock-with-voice-sample/Program.cs](dotnet-examples/speech-enhancement-voxlock-with-voice-sample/Program.cs)
- [dotnet-examples/speech-enhancement-voxlock-with-voice-sample/run.sh](dotnet-examples/speech-enhancement-voxlock-with-voice-sample/run.sh)
- [dotnet-examples/speech-enhancement-voxlock-with-voice-sample/speech-enhancement-voxlock-with-voice-sample.csproj](dotnet-examples/speech-enhancement-voxlock-with-voice-sample/speech-enhancement-voxlock-with-voice-sample.csproj)
- [dotnet-examples/speech-enhancement-voxlock/Program.cs](dotnet-examples/speech-enhancement-voxlock/Program.cs)
- [dotnet-examples/speech-enhancement-voxlock/run.sh](dotnet-examples/speech-enhancement-voxlock/run.sh)
- [dotnet-examples/speech-enhancement-voxlock/speech-enhancement-voxlock.csproj](dotnet-examples/speech-enhancement-voxlock/speech-enhancement-voxlock.csproj)
- [dotnet-examples/speech-recognition-from-microphone/Program.cs](dotnet-examples/speech-recognition-from-microphone/Program.cs)
- [dotnet-examples/speech-recognition-from-microphone/speech-recognition-from-microphone.csproj](dotnet-examples/speech-recognition-from-microphone/speech-recognition-from-microphone.csproj)
- [dotnet-examples/streaming-speech-enhancement-voxlock-with-voice-sample/Program.cs](dotnet-examples/streaming-speech-enhancement-voxlock-with-voice-sample/Program.cs)
- [dotnet-examples/streaming-speech-enhancement-voxlock-with-voice-sample/run.sh](dotnet-examples/streaming-speech-enhancement-voxlock-with-voice-sample/run.sh)
- [flutter/sherpa_onnx_windows/windows/CMakeLists.txt](flutter/sherpa_onnx_windows/windows/CMakeLists.txt)
- [flutter/sherpa_onnx_windows/windows/README.md](flutter/sherpa_onnx_windows/windows/README.md)
- [scripts/dotnet/.gitignore](scripts/dotnet/.gitignore)
- [scripts/dotnet/KeywordSpotter.cs](scripts/dotnet/KeywordSpotter.cs)
- [scripts/dotnet/OfflineModelConfig.cs](scripts/dotnet/OfflineModelConfig.cs)
- [scripts/dotnet/OfflinePunctuation.cs](scripts/dotnet/OfflinePunctuation.cs)
- [scripts/dotnet/OfflineRecognizerResult.cs](scripts/dotnet/OfflineRecognizerResult.cs)
- [scripts/dotnet/OfflineSpeechDenoiserModelConfig.cs](scripts/dotnet/OfflineSpeechDenoiserModelConfig.cs)
- [scripts/dotnet/OfflineTts.cs](scripts/dotnet/OfflineTts.cs)
- [scripts/dotnet/OfflineTtsGeneratedAudio.cs](scripts/dotnet/OfflineTtsGeneratedAudio.cs)
- [scripts/dotnet/OfflineTtsKokoroModelConfig.cs](scripts/dotnet/OfflineTtsKokoroModelConfig.cs)
- [scripts/dotnet/OfflineTtsModelConfig.cs](scripts/dotnet/OfflineTtsModelConfig.cs)
- [scripts/dotnet/OfflineWhisperModelConfig.cs](scripts/dotnet/OfflineWhisperModelConfig.cs)
- [scripts/dotnet/SpeakerEmbeddingManager.cs](scripts/dotnet/SpeakerEmbeddingManager.cs)
- [scripts/dotnet/examples/Common.csproj](scripts/dotnet/examples/Common.csproj)
- [scripts/dotnet/generate.py](scripts/dotnet/generate.py)
- [scripts/dotnet/run.sh](scripts/dotnet/run.sh)
- [scripts/dotnet/sherpa-onnx.csproj.in](scripts/dotnet/sherpa-onnx.csproj.in)
- [scripts/dotnet/sherpa-onnx.csproj.runtime.in](scripts/dotnet/sherpa-onnx.csproj.runtime.in)
- [scripts/go/_internal/build_darwin_amd64.go](scripts/go/_internal/build_darwin_amd64.go)
- [scripts/go/_internal/build_darwin_arm64.go](scripts/go/_internal/build_darwin_arm64.go)

</details>



The purpose of this page is to document the .NET/C# API located in `scripts/dotnet/`, NuGet package generation mechanisms, P/Invoke DLL loading patterns, and the comprehensive suite of `dotnet-examples` covering Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Voice Activity Detection (VAD), speaker diarization, source separation, and speech enhancement.

The .NET bindings for `sherpa-onnx` offer a managed, high-performance interface for speech tasks via C#. These bindings wrap the native C++ core of `sherpa-onnx` through a stable, P/Invoke-based C API. The package supports a broad range of .NET platforms including .NET 6.0 through 10.0, .NET Standard 2.0, and legacy .NET Framework versions such as 2.0, 3.5, 4.0, and 4.5 [scripts/dotnet/sherpa-onnx.csproj.in:7-7]().

Sources:
[scripts/dotnet/sherpa-onnx.csproj.in:7-7](),
[scripts/dotnet/run.sh:1-239]()

---

## Architecture Overview and P/Invoke Pattern

The .NET integration is structured into three principal layers:

1. **Native Core Library**
   The native shared library `libsherpa-onnx-c-api` (`sherpa-onnx-c-api.dll` on Windows, `.so` on Linux, `.dylib` on macOS) exposes the stable C API wrapping the core C++ implementation. This layer internally depends on `onnxruntime` for neural model inference.

2. **Runtime NuGet Packages**
   Platform and architecture-specific NuGet packages contain the native binaries for each target Runtime Identifier (RID) [scripts/dotnet/generate.py:36-128]().

3. **Managed Wrapper Meta-Package**
   The meta-package `org.k2fsa.sherpa.onnx` contains pure C# source defining classes and structs for configuring, invoking, and retrieving results from native `sherpa-onnx` modules [scripts/dotnet/sherpa-onnx.csproj.in:34-60]().

### P/Invoke and Data Marshalling Conventions

- All C# structs exposed by the API use `[StructLayout(LayoutKind.Sequential)]` to ensure strict memory layout compatibility with the underlying C API structs [scripts/dotnet/OfflineModelConfig.cs:8-9]().
- String fields are marshaled as `UnmanagedType.LPStr` (null-terminated UTF-8 C strings) for native interop compatibility [scripts/dotnet/OfflineModelConfig.cs:46-47]().
- The managed layer calls native functions decorated with `[DllImport]` attributes, establishing direct runtime binding to the native shared libraries.

Sources:
[scripts/dotnet/OfflineModelConfig.cs:8-47](),
[scripts/dotnet/generate.py:36-128](),
[scripts/dotnet/sherpa-onnx.csproj.in:34-60]()

---

## Natural Language to Code Entity Mapping

The diagram below illustrates key .NET classes and their relationship to the native C API and C++ core implementations, bridging system concepts to actual code entities used in the bindings:

Title: ".NET Managed to Native Mapping"
```mermaid
graph TD
  subgraph ManagedSpace_CSharp ["ManagedSpace(C#)"]
    OfflineRecognizer["OfflineRecognizer"]
    OfflineModelConfig["OfflineModelConfig"]
    OnlineRecognizer["OnlineRecognizer"]
    OnlineStream["OnlineStream"]
  end

  subgraph PInvokeBridge ["P/InvokeBridge"]
    SherpaOnnxDll["libsherpa-onnx-c-api.so/.dll/.dylib"]
  end

  subgraph NativeSpace_CPP ["NativeSpace(C++)"]
    OfflineRecognizerImpl["sherpa_onnx::OfflineRecognizer"]
    OnlineRecognizerImpl["sherpa_onnx::OnlineRecognizer"]
    OnnxRuntimeLib["onnxruntime.dll/.so/.dylib"]
  end

  OfflineRecognizer -->|"configvia"| OfflineModelConfig
  OnlineRecognizer -->|"creates"| OnlineStream

  OfflineRecognizer -->|"calls"| SherpaOnnxDll
  OnlineRecognizer -->|"calls"| SherpaOnnxDll

  SherpaOnnxDll -->|"wraps"| OfflineRecognizerImpl
  SherpaOnnxDll -->|"wraps"| OnlineRecognizerImpl

  OfflineRecognizerImpl -->|"uses"| OnnxRuntimeLib
  OnlineRecognizerImpl -->|"uses"| OnnxRuntimeLib
```

Sources:
[scripts/dotnet/OfflineModelConfig.cs:1-81](),
[dotnet-examples/offline-decode-files/Program.cs:10-129]()

---

## Task to Code Entity Mapping

The following diagram links high-level speech tasks to their concrete C# configuration structs and engine classes:

Title: "Task to Code Entity Mapping"
```mermaid
graph TD
  subgraph NaturalLanguageSpace ["NaturalLanguageTasks"]
    BatchASR["BatchASRProcessing"]
    StreamingASR["StreamingASRProcessing"]
  end

  subgraph CodeEntitySpace ["CodeEntities&Structs"]
    OfflineRecognizerCls["OfflineRecognizer"]
    OfflineModelConfigStruct["OfflineModelConfig"]
    OnlineRecognizerCls["OnlineRecognizer"]
  end

  BatchASR --> OfflineRecognizerCls
  BatchASR --> OfflineModelConfigStruct
  StreamingASR --> OnlineRecognizerCls
```

Sources:
[scripts/dotnet/OfflineModelConfig.cs:8-81](),
[dotnet-examples/offline-decode-files/Program.cs:10-129](),
[dotnet-examples/online-decode-files/Program.cs:13-94]()

---

## NuGet Package Structure and Generation Flow

The .NET bindings are distributed across a meta-package and architecture-specific runtime packages [scripts/dotnet/generate.py:36-128](), [scripts/dotnet/sherpa-onnx.csproj.in:34-60]():
- `org.k2fsa.sherpa.onnx` (Meta-package)
- `org.k2fsa.sherpa.onnx.runtime.win-x64`
- `org.k2fsa.sherpa.onnx.runtime.win-x86`
- `org.k2fsa.sherpa.onnx.runtime.win-arm64`
- `org.k2fsa.sherpa.onnx.runtime.linux-x64`
- `org.k2fsa.sherpa.onnx.runtime.linux-arm64`
- `org.k2fsa.sherpa.onnx.runtime.android-arm64`
- `org.k2fsa.sherpa.onnx.runtime.android-x64`
- `org.k2fsa.sherpa.onnx.runtime.osx-x64`
- `org.k2fsa.sherpa.onnx.runtime.osx-arm64`

The `.csproj` files are dynamically generated via `scripts/dotnet/generate.py`, rendering `sherpa-onnx.csproj.in` and `sherpa-onnx.csproj.runtime.in` using Jinja2 [scripts/dotnet/generate.py:9-138](). Binaries are retrieved from pre-built wheels and release artifacts during `scripts/dotnet/run.sh` execution [scripts/dotnet/run.sh:31-216](). Windows ARM64 and x86 binaries are fetched from Hugging Face hosting repositories [scripts/dotnet/run.sh:178-214]().

Title: "NuGet Build and Distribution Pipeline"
```mermaid
sequenceDiagram
    participant GH as "GitHubActionsCI"
    participant Script as "scripts/dotnet/run.sh"
    participant Py as "generate.py"
    participant Dotnet as "dotnetCLI"
    participant Nuget as "NuGet.org"

    GH->>Script: "Execute run.sh"
    Script->>Script: "Download native wheels/tarballs"
    Script->>Py: "Call generate.py"
    Py->>Py: "Render .csproj with version"
    Script->>Dotnet: "dotnet build & pack runtime packages"
    Script->>Dotnet: "dotnet build & pack meta-package"
    GH->>Nuget: "dotnet nuget push *.nupkg"
```

Sources:
[scripts/dotnet/generate.py:16-138](),
[scripts/dotnet/run.sh:8-232](),
[.github/workflows/dot-net.yaml:168-204]()

---

## Detailed Implementation of Key Components

### Offline ASR Recognition
The `OfflineModelConfig` struct serves as the primary configuration gateway for non-streaming ASR [scripts/dotnet/OfflineModelConfig.cs:8-10](). It configures multiple underlying engine structures:
- `OfflineTransducerModelConfig` [scripts/dotnet/OfflineModelConfig.cs:13-40]()
- `OfflineParaformerModelConfig` [scripts/dotnet/OfflineModelConfig.cs:14-41]()
- `OfflineNemoEncDecCtcModelConfig` [scripts/dotnet/OfflineModelConfig.cs:15-42]()
- `OfflineWhisperModelConfig` [scripts/dotnet/OfflineModelConfig.cs:16-43]()
- `OfflineSenseVoiceModelConfig` [scripts/dotnet/OfflineModelConfig.cs:26-68]()
- `OfflineMoonshineModelConfig` [scripts/dotnet/OfflineModelConfig.cs:27-69]()
- `OfflineQwen3AsrModelConfig` [scripts/dotnet/OfflineModelConfig.cs:37-79]()
- `OfflineCohereTranscribeModelConfig` [scripts/dotnet/OfflineModelConfig.cs:38-80]()

Key global parameters include `NumThreads` for parallel execution and `Provider` (e.g., `"cpu"`, `"cuda"`, `"coreml"`) for hardware acceleration backends [scripts/dotnet/OfflineModelConfig.cs:49-54]().

### Text-to-Speech (TTS)
Managed TTS is coordinated via `OfflineTts` using `OfflineTtsModelConfig`. Supported architectures include Kokoro, Kitten, ZipVoice, PocketTTS, and Supertonic [.github/scripts/test-dot-net.sh:39-97]().

### Voice Activity Detection (VAD) and Audio Utilities
Voice Activity Detection supports Silero VAD and Ten VAD [.github/scripts/test-dot-net.sh:104-110, 188-194](). VAD segments input audio streams before feeding chunks into recognition engines.

Sources:
[scripts/dotnet/OfflineModelConfig.cs:1-81](),
[.github/scripts/test-dot-net.sh:1-240]()

---

## .NET Examples and Projects Catalog

The `dotnet-examples/` solution contains projects demonstrating every capability of the toolkit [dotnet-examples/sherpa-onnx.sln:1-77]():

| Project Directory | Task / Feature | Core Classes / Configurations |
| :--- | :--- | :--- |
| `offline-decode-files` | Batch ASR | `OfflineRecognizer`, `OfflineModelConfig` [dotnet-examples/offline-decode-files/Program.cs:10-129]() |
| `online-decode-files` | Streaming ASR | `OnlineRecognizer`, `OnlineStream` [dotnet-examples/online-decode-files/Program.cs:9-94]() |
| `non-streaming-cohere-transcribe-decode-files` | Cohere Transcription | `OfflineCohereTranscribeModelConfig` [.github/scripts/test-dot-net.sh:99-103]() |
| `non-streaming-qwen3-asr-decode-files` | Qwen3 ASR | `OfflineQwen3AsrModelConfig` [.github/scripts/test-dot-net.sh:111-115]() |
| `offline-tts-lexicon` | Text-to-Speech | `OfflineTts`, `OfflineTtsModelConfig` [.github/scripts/test-dot-net.sh:48-61]() |
| `offline-speaker-diarization` | Speaker Diarization | `OfflineSpeakerDiarization` [.github/scripts/test-dot-net.sh:235-240]() |
| `source-separation-spleeter` | Source Separation | `OfflineSourceSeparation` [.github/scripts/test-dot-net.sh:118-122]() |
| `source-separation-uvr` | UVR MDX-NET Separation | `OfflineSourceSeparation` [.github/scripts/test-dot-net.sh:123-127]() |
| `speech-enhancement-gtcrn` | Denoising / Enhancement | `OfflineSpeechEnhancement`, `DenoisedAudio` [.github/scripts/test-dot-net.sh:219-222]() |
| `offline-audio-tagging` | Audio Tagging | `OfflineAudioTagging` [.github/scripts/test-dot-net.sh:201-205]() |

Sources:
[dotnet-examples/sherpa-onnx.sln:1-77](),
[.github/scripts/test-dot-net.sh:1-240]()

---

## Summary

The .NET (C#) bindings offer a fully managed, robust interface to the `sherpa-onnx` speech AI library. By bridging the native C API via P/Invoke and packaging native runtime dependencies cleanly into NuGet packages, it enables cross-platform speech recognition, synthesis, diarization, source separation, and enhancement on Windows, Linux, macOS, and Android [.github/workflows/dot-net.yaml:129-204](), [scripts/dotnet/run.sh:27-229]().

Sources:
[scripts/dotnet/run.sh:27-229](),
[.github/workflows/dot-net.yaml:129-204]()

---

# Page: Flutter / Dart Bindings

# Flutter / Dart Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/flutter/generate_vad_asr_matrix.py](.github/scripts/flutter/generate_vad_asr_matrix.py)
- [.github/scripts/flutter/sign_macos_app.sh](.github/scripts/flutter/sign_macos_app.sh)
- [.github/scripts/test-dart.sh](.github/scripts/test-dart.sh)
- [.github/workflows/test-dart-package.yaml](.github/workflows/test-dart-package.yaml)
- [.github/workflows/test-dart.yaml](.github/workflows/test-dart.yaml)
- [.github/workflows/test-flutter-asr.yaml](.github/workflows/test-flutter-asr.yaml)
- [.github/workflows/test-flutter-package.yaml](.github/workflows/test-flutter-package.yaml)
- [.github/workflows/test-flutter-punct.yaml](.github/workflows/test-flutter-punct.yaml)
- [.github/workflows/test-flutter-tts.yaml](.github/workflows/test-flutter-tts.yaml)
- [.github/workflows/test-flutter-vad-asr.yaml](.github/workflows/test-flutter-vad-asr.yaml)
- [.github/workflows/test-flutter-vad.yaml](.github/workflows/test-flutter-vad.yaml)
- [.github/workflows/test-flutter.yaml](.github/workflows/test-flutter.yaml)
- [dart-api-examples/README.md](dart-api-examples/README.md)
- [dart-api-examples/add-punctuations/pubspec.yaml](dart-api-examples/add-punctuations/pubspec.yaml)
- [dart-api-examples/audio-tagging/pubspec.yaml](dart-api-examples/audio-tagging/pubspec.yaml)
- [dart-api-examples/keyword-spotter/pubspec.yaml](dart-api-examples/keyword-spotter/pubspec.yaml)
- [dart-api-examples/speaker-identification/pubspec.yaml](dart-api-examples/speaker-identification/pubspec.yaml)
- [dart-api-examples/speech-enhancement-gtcrn/.gitignore](dart-api-examples/speech-enhancement-gtcrn/.gitignore)
- [dart-api-examples/speech-enhancement-gtcrn/CHANGELOG.md](dart-api-examples/speech-enhancement-gtcrn/CHANGELOG.md)
- [dart-api-examples/speech-enhancement-gtcrn/README.md](dart-api-examples/speech-enhancement-gtcrn/README.md)
- [dart-api-examples/speech-enhancement-gtcrn/analysis_options.yaml](dart-api-examples/speech-enhancement-gtcrn/analysis_options.yaml)
- [dart-api-examples/speech-enhancement-gtcrn/bin/speech_enhancement_gtcrn.dart](dart-api-examples/speech-enhancement-gtcrn/bin/speech_enhancement_gtcrn.dart)
- [dart-api-examples/speech-enhancement-gtcrn/run.sh](dart-api-examples/speech-enhancement-gtcrn/run.sh)
- [dart-api-examples/vad-with-non-streaming-asr/pubspec.yaml](dart-api-examples/vad-with-non-streaming-asr/pubspec.yaml)
- [flutter-examples/streaming_asr/lib/utils.dart](flutter-examples/streaming_asr/lib/utils.dart)
- [flutter-examples/tts/lib/model.dart](flutter-examples/tts/lib/model.dart)
- [flutter-examples/tts/lib/utils.dart](flutter-examples/tts/lib/utils.dart)
- [flutter-examples/vad-non-streaming-asr-from-file/README.md](flutter-examples/vad-non-streaming-asr-from-file/README.md)
- [flutter-examples/vad-non-streaming-asr-from-file/lib/model_config.dart](flutter-examples/vad-non-streaming-asr-from-file/lib/model_config.dart)
- [flutter-examples/vad-non-streaming-asr-from-file/lib/worker_web.dart](flutter-examples/vad-non-streaming-asr-from-file/lib/worker_web.dart)
- [flutter-examples/vad-non-streaming-asr-from-microphone/README.md](flutter-examples/vad-non-streaming-asr-from-microphone/README.md)
- [flutter-examples/vad-non-streaming-asr-from-microphone/lib/model_config.dart](flutter-examples/vad-non-streaming-asr-from-microphone/lib/model_config.dart)
- [flutter-examples/vad-non-streaming-asr-from-microphone/lib/worker_web.dart](flutter-examples/vad-non-streaming-asr-from-microphone/lib/worker_web.dart)
- [flutter/sherpa_onnx/example/example.md](flutter/sherpa_onnx/example/example.md)
- [flutter/sherpa_onnx/lib/sherpa_onnx.dart](flutter/sherpa_onnx/lib/sherpa_onnx.dart)
- [flutter/sherpa_onnx/lib/src/audio_tagging.dart](flutter/sherpa_onnx/lib/src/audio_tagging.dart)
- [flutter/sherpa_onnx/lib/src/keyword_spotter.dart](flutter/sherpa_onnx/lib/src/keyword_spotter.dart)
- [flutter/sherpa_onnx/lib/src/offline_punctuation.dart](flutter/sherpa_onnx/lib/src/offline_punctuation.dart)
- [flutter/sherpa_onnx/lib/src/offline_recognizer.dart](flutter/sherpa_onnx/lib/src/offline_recognizer.dart)
- [flutter/sherpa_onnx/lib/src/offline_speaker_diarization.dart](flutter/sherpa_onnx/lib/src/offline_speaker_diarization.dart)
- [flutter/sherpa_onnx/lib/src/offline_speech_denoiser.dart](flutter/sherpa_onnx/lib/src/offline_speech_denoiser.dart)
- [flutter/sherpa_onnx/lib/src/online_punctuation.dart](flutter/sherpa_onnx/lib/src/online_punctuation.dart)
- [flutter/sherpa_onnx/lib/src/online_recognizer.dart](flutter/sherpa_onnx/lib/src/online_recognizer.dart)
- [flutter/sherpa_onnx/lib/src/sherpa_onnx_bindings.dart](flutter/sherpa_onnx/lib/src/sherpa_onnx_bindings.dart)
- [flutter/sherpa_onnx/lib/src/speaker_identification.dart](flutter/sherpa_onnx/lib/src/speaker_identification.dart)
- [flutter/sherpa_onnx/lib/src/tts.dart](flutter/sherpa_onnx/lib/src/tts.dart)
- [flutter/sherpa_onnx/lib/src/vad.dart](flutter/sherpa_onnx/lib/src/vad.dart)
- [flutter/sherpa_onnx_android/pubspec.yaml](flutter/sherpa_onnx_android/pubspec.yaml)
- [flutter/sherpa_onnx_android_arm64/pubspec.yaml](flutter/sherpa_onnx_android_arm64/pubspec.yaml)
- [flutter/sherpa_onnx_android_armeabi/pubspec.yaml](flutter/sherpa_onnx_android_armeabi/pubspec.yaml)
- [flutter/sherpa_onnx_android_x86/pubspec.yaml](flutter/sherpa_onnx_android_x86/pubspec.yaml)
- [flutter/sherpa_onnx_android_x86_64/pubspec.yaml](flutter/sherpa_onnx_android_x86_64/pubspec.yaml)
- [flutter/sherpa_onnx_ios/pubspec.yaml](flutter/sherpa_onnx_ios/pubspec.yaml)
- [flutter/sherpa_onnx_linux/pubspec.yaml](flutter/sherpa_onnx_linux/pubspec.yaml)
- [flutter/sherpa_onnx_macos/pubspec.yaml](flutter/sherpa_onnx_macos/pubspec.yaml)
- [flutter/sherpa_onnx_windows/pubspec.yaml](flutter/sherpa_onnx_windows/pubspec.yaml)
- [flutter/sherpa_onnx_windows/windows/.gitignore](flutter/sherpa_onnx_windows/windows/.gitignore)

</details>



The `sherpa-onnx` Flutter and Dart bindings provide a cross-platform interface for on-device speech processing. This subsystem utilizes `dart:ffi` to bridge Dart code directly with the native C++ core via the stable C API. It supports Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Voice Activity Detection (VAD), Speaker Diarization, and Audio Tagging across mobile, desktop, and web platforms without requiring an internet connection.

Sources: `[flutter/sherpa_onnx/lib/sherpa_onnx.dart:1-36]`, `[flutter/sherpa_onnx/pubspec.yaml:1-27]()`

---

## Federated Plugin Architecture

The plugin is structured using Flutter's federated architecture, separating the high-level Dart API logic from platform-specific binary packages. This modular setup ensures that applications only bundle the native libraries required for their target platforms.

| Package Name | Responsibility |
|---|---|
| `sherpa_onnx` | Main Dart API, FFI bindings, and common wrapper classes. |
| `sherpa_onnx_android_arm64` | Native shared library for Android ARM64 (`AArch64`). |
| `sherpa_onnx_android_armeabi`| Native shared library for Android ARMv7 (`armeabi-v7a`). |
| `sherpa_onnx_android_x86` | Native shared library for Android x86. |
| `sherpa_onnx_android_x86_64`| Native shared library for Android x86_64. |
| `sherpa_onnx_ios` | iOS native distribution via XCFramework. |
| `sherpa_onnx_macos` | macOS native framework distribution. |
| `sherpa_onnx_windows` | Windows DLL binaries and import libraries. |
| `sherpa_onnx_linux` | Linux shared object (`.so`) libraries. |
| `sherpa_onnx_web` | Web support package utilizing WebAssembly (WASM). |

Sources: `[flutter/sherpa_onnx/pubspec.yaml:28-79]()`

---

## Dart FFI Bindings and Native Structs

The low-level FFI layer in `flutter/sherpa_onnx/lib/src/sherpa_onnx_bindings.dart` maps native C structures and function signatures into Dart via `dart:ffi`. Configurations for models, audio processing streams, and decoding parameters are defined as Dart `Struct` subclasses that mirror the corresponding C structs.

Key configuration mappings include:
- **Speech Denoisers:** `SherpaOnnxOfflineSpeechDenoiserModelConfig` and `SherpaOnnxOfflineSpeechDenoiserConfig` supporting GTCRN and DPDFNet architectures `[flutter/sherpa_onnx/lib/src/sherpa_onnx_bindings.dart:5-32]()`.
- **Speaker Diarization:** `SherpaOnnxOfflineSpeakerDiarizationConfig`, embedding extractors, and Pyannote segmentation configurations (`windowShiftRatio`) `[flutter/sherpa_onnx/lib/src/sherpa_onnx_bindings.dart:48-115]()`.
- **Punctuation & Tagging:** `SherpaOnnxOfflinePunctuationConfig`, `SherpaOnnxOnlinePunctuationConfig`, and `SherpaOnnxAudioTaggingConfig` `[flutter/sherpa_onnx/lib/src/sherpa_onnx_bindings.dart:117-170]()`.
- **TTS Backends:** VITS (`SherpaOnnxOfflineTtsVitsModelConfig`), Matcha (`SherpaOnnxOfflineTtsMatchaModelConfig`), Kokoro (`SherpaOnnxOfflineTtsKokoroModelConfig`), Kitten, ZipVoice, and Pocket models `[flutter/sherpa_onnx/lib/src/sherpa_onnx_bindings.dart:182-270]()`.

Sources: `[flutter/sherpa_onnx/lib/src/sherpa_onnx_bindings.dart:1-2962]()`

---

## Natural Language Space to Code Entity Space: ASR and TTS

To bridge abstract speech processing concepts to concrete implementation entities, the following diagram maps high-level tasks to exact Dart classes and native C creation functions.

Diagram: "ASR and TTS Natural Language to Code Mapping"
```mermaid
graph TD
    NL_ASR["OfflineSpeechRecognition"] --> OfflineRecognizer["OfflineRecognizer"]
    OfflineRecognizer --> C_CreateRecognizer["SherpaOnnxCreateOfflineRecognizer"]
        
    NL_TTS["TextToSpeechSynthesis"] --> OfflineTts["OfflineTts"]
    OfflineTts --> C_CreateTts["SherpaOnnxCreateOfflineTts"]
```
Sources: 
- `[flutter/sherpa_onnx/lib/src/offline_recognizer.dart:54-94]()`
- `[flutter/sherpa_onnx/lib/src/tts.dart:13-51]()`

---

## Natural Language Space to Code Entity Space: VAD and Diarization

Similarly, voice activity detection and speaker diarization tasks map directly to specific detector and segmenter classes in the Dart wrapper layer.

Diagram: "VAD and Speaker Diarization Natural Language to Code Mapping"
```mermaid
graph TD
    NL_VAD["VoiceActivityDetection"] --> VoiceActivityDetector["VoiceActivityDetector"]
    VoiceActivityDetector --> C_CreateVAD["SherpaOnnxCreateVoiceActivityDetector"]
        
    NL_Diarization["OfflineSpeakerDiarization"] --> OfflineSpeakerDiarization["OfflineSpeakerDiarization"]
    OfflineSpeakerDiarization --> C_CreateDiarization["sherpaOnnxCreateOfflineSpeakerDiarization"]
```
Sources:
- `[flutter/sherpa_onnx/lib/src/vad.dart:1-50]()`
- `[flutter/sherpa_onnx/lib/src/offline_speaker_diarization.dart:1-60]()`

---

## Platform-Specific Integration Details

Platform integration relies on native build targets and package-level configurations:
- **Android:** JNI bindings are invoked automatically when compiled with `SHERPA_ONNX_ENABLE_JNI`, loading architecture-specific `.so` files packaged in `sherpa_onnx_android_*` dependencies `[flutter/sherpa_onnx/pubspec.yaml:28-44]()`.
- **iOS & macOS:** Native frameworks are packaged inside an XCFramework (`SherpaOnnxC.xcframework`) referenced by the build scripts and podspecs `[.github/workflows/test-flutter.yaml:49-71]()`. Swift Package Manager (SPM) is also supported for macOS and iOS `[.github/workflows/test-flutter.yaml:115-201]()`.
- **Web:** WebAssembly modules are handled via the `sherpa_onnx_web` package and conditional FFI/JS interop imports `[flutter/sherpa_onnx/lib/sherpa_onnx.dart:1-36]()`.
- **Windows & Linux:** Dynamic libraries (`.dll` and `.so`) are automatically linked at runtime via `dart:ffi` `DynamicLibrary.open` and resolved through path configurations `[flutter/sherpa_onnx/lib/sherpa_onnx.dart:1-36]()`.

Sources: `[flutter/sherpa_onnx/pubspec.yaml:28-79]`, `[flutter/sherpa_onnx/lib/sherpa_onnx.dart:1-36]`, `[.github/workflows/test-flutter.yaml:1-201]()`

---

## API Examples and Test Automation

The codebase includes comprehensive command-line Dart examples and Flutter application packages validated through automated CI integration test scripts.

| Example Domain | Path / Script Reference | Covered Architectures / Features |
|---|---|---|
| Non-Streaming ASR | `dart-api-examples/non-streaming-asr` | Moonshine v2, Cohere, Qwen3, FireRedASR, FunASR, SenseVoice, Whisper, Paraformer `[.github/scripts/test-dart.sh:55-145]()` |
| Streaming ASR | `dart-api-examples/streaming-asr` | T-one CTC, Zipformer CTC, Zipformer Transducer, NeMo, Paraformer `[.github/scripts/test-dart.sh:175-203]()` |
| Text-to-Speech | `dart-api-examples/tts` | Pocket, Kitten, Supertonic, Kokoro, Matcha, ZipVoice, Piper, VITS `[.github/scripts/test-dart.sh:13-53]()` |
| Voice Activity Detection | `dart-api-examples/vad` | Silero VAD and Ten VAD `[.github/scripts/test-dart.sh:205-209]()` |
| Speaker Diarization | `dart-api-examples/speaker-diarization` | Offline speaker diarization pipelines `[.github/scripts/test-dart.sh:211-214]()` |
| Speech Enhancement | `dart-api-examples/speech-enhancement-gtcrn` | GTCRN and DPDFNet models `[.github/scripts/test-dart.sh:147-170]()` |

Sources: `[.github/scripts/test-dart.sh:1-281]`, `[flutter-examples/tts/lib/model.dart:19-101]()`

---

# Page: Node.js Bindings (Addon API and WASM)

# Node.js Bindings (Addon API and WASM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/node-addon/notes.md](.github/scripts/node-addon/notes.md)
- [.github/scripts/node-addon/package-optional.json](.github/scripts/node-addon/package-optional.json)
- [.github/scripts/node-addon/package.json](.github/scripts/node-addon/package.json)
- [.github/scripts/node-addon/run.sh](.github/scripts/node-addon/run.sh)
- [.github/scripts/test-nodejs-addon-npm.sh](.github/scripts/test-nodejs-addon-npm.sh)
- [.github/scripts/test-nodejs-npm.sh](.github/scripts/test-nodejs-npm.sh)
- [.github/workflows/npm-addon-linux-aarch64.yaml](.github/workflows/npm-addon-linux-aarch64.yaml)
- [.github/workflows/npm-addon-linux-x64.yaml](.github/workflows/npm-addon-linux-x64.yaml)
- [.github/workflows/npm-addon-macos.yaml](.github/workflows/npm-addon-macos.yaml)
- [.github/workflows/npm-addon-win-arm64.yaml](.github/workflows/npm-addon-win-arm64.yaml)
- [.github/workflows/npm-addon-win-x64.yaml](.github/workflows/npm-addon-win-x64.yaml)
- [.github/workflows/npm-addon-win-x86.yaml](.github/workflows/npm-addon-win-x86.yaml)
- [.github/workflows/npm-addon.yaml](.github/workflows/npm-addon.yaml)
- [.github/workflows/test-nodejs-addon-api.yaml](.github/workflows/test-nodejs-addon-api.yaml)
- [.github/workflows/test-nodejs-addon-npm.yaml](.github/workflows/test-nodejs-addon-npm.yaml)
- [.github/workflows/test-nodejs-npm.yaml](.github/workflows/test-nodejs-npm.yaml)
- [.github/workflows/test-nodejs.yaml](.github/workflows/test-nodejs.yaml)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/Index.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/Index.ets)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/CMakeLists.txt](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/CMakeLists.txt)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/sherpa-onnx-node-addon-api.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/sherpa-onnx-node-addon-api.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/types/libsherpa_onnx/Index.d.ts](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/types/libsherpa_onnx/Index.d.ts)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/wave-reader.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/wave-reader.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/wave-writer.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/wave-writer.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/OfflineSourceSeparation.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/OfflineSourceSeparation.ets)
- [nodejs-addon-examples/README.md](nodejs-addon-examples/README.md)
- [nodejs-addon-examples/test_asr_non_streaming_fire_red_asr.js](nodejs-addon-examples/test_asr_non_streaming_fire_red_asr.js)
- [nodejs-addon-examples/test_asr_non_streaming_funasr_nano_async.js](nodejs-addon-examples/test_asr_non_streaming_funasr_nano_async.js)
- [nodejs-addon-examples/test_asr_non_streaming_paraformer_itn.js](nodejs-addon-examples/test_asr_non_streaming_paraformer_itn.js)
- [nodejs-addon-examples/test_asr_non_streaming_sense_voice.js](nodejs-addon-examples/test_asr_non_streaming_sense_voice.js)
- [nodejs-addon-examples/test_asr_non_streaming_sense_voice_with_hr.js](nodejs-addon-examples/test_asr_non_streaming_sense_voice_with_hr.js)
- [nodejs-addon-examples/test_asr_streaming_ctc_hlg_microphone.js](nodejs-addon-examples/test_asr_streaming_ctc_hlg_microphone.js)
- [nodejs-addon-examples/test_asr_streaming_ctc_microphone.js](nodejs-addon-examples/test_asr_streaming_ctc_microphone.js)
- [nodejs-addon-examples/test_asr_streaming_paraformer_microphone.js](nodejs-addon-examples/test_asr_streaming_paraformer_microphone.js)
- [nodejs-addon-examples/test_asr_streaming_transducer_microphone.js](nodejs-addon-examples/test_asr_streaming_transducer_microphone.js)
- [nodejs-addon-examples/test_asr_streaming_transducer_with_hr.js](nodejs-addon-examples/test_asr_streaming_transducer_with_hr.js)
- [nodejs-addon-examples/test_keyword_spotter_transducer_microphone.js](nodejs-addon-examples/test_keyword_spotter_transducer_microphone.js)
- [nodejs-addon-examples/test_offline_source_separation_spleeter.js](nodejs-addon-examples/test_offline_source_separation_spleeter.js)
- [nodejs-addon-examples/test_offline_source_separation_uvr.js](nodejs-addon-examples/test_offline_source_separation_uvr.js)
- [nodejs-addon-examples/test_offline_speech_enhancement_voxlock.js](nodejs-addon-examples/test_offline_speech_enhancement_voxlock.js)
- [nodejs-addon-examples/test_offline_speech_enhancement_voxlock_with_voice_sample.js](nodejs-addon-examples/test_offline_speech_enhancement_voxlock_with_voice_sample.js)
- [nodejs-addon-examples/test_online_speech_enhancement_voxlock.js](nodejs-addon-examples/test_online_speech_enhancement_voxlock.js)
- [nodejs-addon-examples/test_online_speech_enhancement_voxlock_with_voice_sample.js](nodejs-addon-examples/test_online_speech_enhancement_voxlock_with_voice_sample.js)
- [nodejs-addon-examples/test_tts_non_streaming_pocket_en.js](nodejs-addon-examples/test_tts_non_streaming_pocket_en.js)
- [nodejs-addon-examples/test_tts_non_streaming_pocket_en_async.js](nodejs-addon-examples/test_tts_non_streaming_pocket_en_async.js)
- [nodejs-examples/README.md](nodejs-examples/README.md)
- [nodejs-examples/package.json](nodejs-examples/package.json)
- [nodejs-examples/test-forced-alignment-chinese.js](nodejs-examples/test-forced-alignment-chinese.js)
- [nodejs-examples/test-forced-alignment-english.js](nodejs-examples/test-forced-alignment-english.js)
- [nodejs-examples/test-offline-medasr-ctc.js](nodejs-examples/test-offline-medasr-ctc.js)
- [nodejs-examples/test-offline-speech-enhancement-voxlock-with-voice-sample.js](nodejs-examples/test-offline-speech-enhancement-voxlock-with-voice-sample.js)
- [nodejs-examples/test-offline-speech-enhancement-voxlock.js](nodejs-examples/test-offline-speech-enhancement-voxlock.js)
- [nodejs-examples/test-offline-tts-pocket-en.js](nodejs-examples/test-offline-tts-pocket-en.js)
- [nodejs-examples/test-online-speech-enhancement-voxlock-with-voice-sample.js](nodejs-examples/test-online-speech-enhancement-voxlock-with-voice-sample.js)
- [nodejs-examples/test-online-speech-enhancement-voxlock.js](nodejs-examples/test-online-speech-enhancement-voxlock.js)
- [scripts/node-addon-api/.gitignore](scripts/node-addon-api/.gitignore)
- [scripts/node-addon-api/CMakeLists.txt](scripts/node-addon-api/CMakeLists.txt)
- [scripts/node-addon-api/lib/addon-static-import.js](scripts/node-addon-api/lib/addon-static-import.js)
- [scripts/node-addon-api/lib/addon.js](scripts/node-addon-api/lib/addon.js)
- [scripts/node-addon-api/lib/keyword-spotter.js](scripts/node-addon-api/lib/keyword-spotter.js)
- [scripts/node-addon-api/lib/non-streaming-asr.js](scripts/node-addon-api/lib/non-streaming-asr.js)
- [scripts/node-addon-api/lib/non-streaming-speaker-diarization.js](scripts/node-addon-api/lib/non-streaming-speaker-diarization.js)
- [scripts/node-addon-api/lib/non-streaming-speech-denoiser.js](scripts/node-addon-api/lib/non-streaming-speech-denoiser.js)
- [scripts/node-addon-api/lib/non-streaming-tts.js](scripts/node-addon-api/lib/non-streaming-tts.js)
- [scripts/node-addon-api/lib/offline-source-separation.js](scripts/node-addon-api/lib/offline-source-separation.js)
- [scripts/node-addon-api/lib/punctuation.js](scripts/node-addon-api/lib/punctuation.js)
- [scripts/node-addon-api/lib/sherpa-onnx.js](scripts/node-addon-api/lib/sherpa-onnx.js)
- [scripts/node-addon-api/lib/speaker-identification.js](scripts/node-addon-api/lib/speaker-identification.js)
- [scripts/node-addon-api/lib/spoken-language-identification.js](scripts/node-addon-api/lib/spoken-language-identification.js)
- [scripts/node-addon-api/lib/streaming-asr.js](scripts/node-addon-api/lib/streaming-asr.js)
- [scripts/node-addon-api/lib/types.js](scripts/node-addon-api/lib/types.js)
- [scripts/node-addon-api/lib/vad.js](scripts/node-addon-api/lib/vad.js)
- [scripts/node-addon-api/package.json](scripts/node-addon-api/package.json)
- [scripts/node-addon-api/src/audio-tagging.cc](scripts/node-addon-api/src/audio-tagging.cc)
- [scripts/node-addon-api/src/macros.h](scripts/node-addon-api/src/macros.h)
- [scripts/node-addon-api/src/non-streaming-asr.cc](scripts/node-addon-api/src/non-streaming-asr.cc)
- [scripts/node-addon-api/src/non-streaming-tts.cc](scripts/node-addon-api/src/non-streaming-tts.cc)
- [scripts/node-addon-api/src/sherpa-onnx-node-addon-api.cc](scripts/node-addon-api/src/sherpa-onnx-node-addon-api.cc)
- [scripts/node-addon-api/src/speaker-identification.cc](scripts/node-addon-api/src/speaker-identification.cc)
- [scripts/node-addon-api/src/streaming-asr.cc](scripts/node-addon-api/src/streaming-asr.cc)
- [scripts/node-addon-api/src/vad.cc](scripts/node-addon-api/src/vad.cc)
- [scripts/node-addon-api/src/wave-writer.cc](scripts/node-addon-api/src/wave-writer.cc)
- [scripts/node-addon-api/test/test_asr_streaming_transducer.js](scripts/node-addon-api/test/test_asr_streaming_transducer.js)
- [scripts/node-addon-api/test/test_source_separation.js](scripts/node-addon-api/test/test_source_separation.js)
- [scripts/nodejs/index.js](scripts/nodejs/index.js)
- [wasm/asr/sherpa-onnx-asr.js](wasm/asr/sherpa-onnx-asr.js)
- [wasm/nodejs/sherpa-onnx-forced-aligner.js](wasm/nodejs/sherpa-onnx-forced-aligner.js)
- [wasm/nodejs/sherpa-onnx-wasm-nodejs.cc](wasm/nodejs/sherpa-onnx-wasm-nodejs.cc)
- [wasm/speech-enhancement/sherpa-onnx-speech-enhancement.js](wasm/speech-enhancement/sherpa-onnx-speech-enhancement.js)
- [wasm/speech-enhancement/sherpa-onnx-wasm-main-speech-enhancement.cc](wasm/speech-enhancement/sherpa-onnx-wasm-main-speech-enhancement.cc)
- [wasm/wasm-common.cmake](wasm/wasm-common.cmake)

</details>



This page details the two primary integration paths provided by `sherpa-onnx` for Node.js applications:
1. A native Node.js addon built with `node-addon-api` supporting multi-threading and synchronous/asynchronous worker patterns [nodejs-addon-examples/README.md:6-7]().
2. A WebAssembly (WASM)-based Node.js module providing a single-threaded, highly portable alternative [nodejs-addon-examples/README.md:9]().

It covers the JavaScript API surface, configuration parsing macros bridging JS objects with native structs, external buffer optimization strategies, and npm distribution.

Sources: [nodejs-addon-examples/README.md:6-10]()

---

## 1. Native Addon (node-addon-api)

The native addon is located in `scripts/node-addon-api/` and exposes the core C++ functionality via `node-addon-api` bindings [nodejs-addon-examples/README.md:6-7]().

### 1.1 Implementation Architecture

* **Binding Layer:** JavaScript configuration objects are translated into native C-style structs via macros such as `SHERPA_ONNX_ASSIGN_ATTR_STR` [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-asr.cc:26-28]() and numeric assignment macros [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-asr.cc:146-148]().
* **Memory Management:** Raw C strings and buffers allocated for the C API are managed and freed safely using macros like `SHERPA_ONNX_DELETE_TTS_C_STR()` [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:25-77]().
* **Audio Buffer Handling:** Incoming audio provided as typed arrays (e.g., `Float32Array`) is accessed directly via raw pointers to avoid redundant memory copies [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:105-116]().
* **AsyncWorker Pattern:** Intensive tasks (ASR inference, TTS synthesis) use `AsyncWorker` to execute on background threads, preventing event loop blocking [nodejs-addon-examples/README.md:6-7]().

Sources: [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-asr.cc:26-148](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:25-116](), [nodejs-addon-examples/README.md:6-7]()

### 1.2 Key Components and Data Flow

```mermaid
graph TD
    subgraph "JavaScript Space"
        JS_Config["JSConfigObject"]
        JS_Audio["Float32ArrayAudio"]
        JS_Recognizer["OfflineRecognizer"]
    end

    subgraph "Node.js Addon (C++)"
        Parser["ConfigParsingMacros"]
        C_Structs["NativeCStructs"]
        AsyncWorker["AsyncWorkerOrSyncAPI"]
    end

    subgraph "Core SherpaONNX C API"
        C_Create["SherpaOnnxCreateOfflineRecognizer"]
        C_Handle["SherpaOnnxOfflineRecognizerHandle"]
    end

    JS_Config --> Parser
    Parser --> C_Structs
    C_Structs --> C_Create
    C_Create --> C_Handle
    C_Handle --> AsyncWorker
    AsyncWorker --> JS_Recognizer
    JS_Audio --> AsyncWorker

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Native Addon Data Flow showing how JavaScript configurations and audio buffers are processed through the C++ `node-addon-api` layer into the underlying C API handles.*

Sources: [scripts/node-addon-api/CMakeLists.txt:35-54](), [nodejs-addon-examples/README.md:46-128]()

### 1.3 Configuration Parsing Macros in C++

* Macros simplify extraction of native C struct fields from `Napi::Object` instances, as seen in `GetOfflineTtsVitsModelConfig` [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:131-150]().
* Nested sub-objects for complex model configs (VITS, Matcha, Kokoro, Kitten, ZipVoice, Pocket, Supertonic) are parsed within dedicated `Get*ModelConfig` functions [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:131-250]().
* Dedicated deletion macros (`SHERPA_ONNX_DELETE_TTS_C_STR()`) prevent leaks from dynamically allocated strings [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:25-77]().

Sources: [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:25-250](), [scripts/node-addon-api/CMakeLists.txt:41]()

---

## 2. WebAssembly (WASM) Module

The WASM Node.js module located in `wasm/nodejs/` compiles the core to WebAssembly via Emscripten [nodejs-examples/README.md:9]().

### 2.1 Features and Limitations

* The WASM module is **single-threaded** and does not support multi-threading or async workers [nodejs-examples/README.md:9]().
* Exposes core tasks including ASR, TTS, VAD, speaker identification, punctuation, and speech denoising [nodejs-examples/README.md:26-103]().
* Glue code handles memory allocation, string encoding, and C API invocation.

Sources: [nodejs-examples/README.md:9-103]()

### 2.2 Configuration & Buffer Management in WASM

* Configuration objects are serialized into WASM linear memory using init functions that allocate heap buffers, encode UTF-8 strings, and set native pointers.
* For TTS, functions like `initSherpaOnnxOfflineTtsVitsModelConfig` prepare nested structs [wasm/tts/sherpa-onnx-tts.js:41-96]().
* `freeConfig` releases all allocated heap buffers [wasm/tts/sherpa-onnx-tts.js:2-38]().
* For ASR, model path strings are allocated using functions such as `initSherpaOnnxOnlineTransducerModelConfig` [wasm/asr/sherpa-onnx-asr.js:114-149]().
* Direct heap manipulation via `Module._malloc`, `Module.stringToUTF8`, and `Module.setValue` reduces copy overhead [wasm/asr/sherpa-onnx-asr.js:1-111]().

Sources: [wasm/tts/sherpa-onnx-tts.js:2-96](), [wasm/asr/sherpa-onnx-asr.js:1-149]()

### 2.3 WASM Internals and Memory Flow Diagram

```mermaid
graph LR
    subgraph "Node.js (JS)"
        JS_Call["OfflineTtsGenerate"]
        JS_Buf["AudioBufferFloat32Array"]
    end

    subgraph "WASM Glue (Emscripten)"
        Malloc["ModuleMalloc"]
        ToUTF8["ModuleStringToUTF8SetValue"]
        Heap["HEAPF32HEAPU8"]
        Free["ModuleFree"]
    end

    subgraph "WASM Binary (C++ Core)"
        W_TTS["SherpaOnnxOfflineTtsGenerate"]
        W_Core["sherpa-onnx-core C API"]
    end

    JS_Call --> Malloc
    JS_Buf --> Heap
    Malloc --> W_TTS
    Heap --> W_TTS
    W_TTS --> W_Core
    Free --> Heap

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: WASM Module Memory Flow illustrating JS buffer allocation via Emscripten heap management before invoking underlying C API functions.*

Sources: [wasm/nodejs/sherpa-onnx-wasm-nodejs.cc:13-62](), [wasm/tts/CMakeLists.txt:54-60]()

---

## 3. JavaScript API Surface and Supported Tasks

The native addon exposes a modular JS layer in `scripts/node-addon-api/lib/` [scripts/node-addon-api/lib/sherpa-onnx.js:24-48]().

| Feature | Native Addon Support | WASM Support |
| :--- | :--- | :--- |
| **ASR (Streaming)** | Zipformer Transducer, Paraformer, T-one CTC [nodejs-addon-examples/README.md:105-121]() | Supported [nodejs-examples/README.md:117-121]() |
| **ASR (Offline)** | Whisper, Moonshine v2, Qwen3-ASR, FireRedASR, FunASR Nano, Cohere Transcribe [nodejs-addon-examples/README.md:127-133]() | Supported [nodejs-examples/README.md:16-90]() |
| **TTS** | VITS, Matcha, Kokoro, Kitten, ZipVoice, Supertonic 3, PocketTTS, Inflect TTS [nodejs-addon-examples/README.md:136-150]() | Supported [nodejs-examples/README.md:109-200]() |
| **VAD** | Silero VAD, Ten VAD using AsyncWorkers [nodejs-addon-examples/README.md:72]() | Supported [nodejs-examples/README.md:7]() |
| **Speaker Processing** | Identification, Diarization, Embeddings [nodejs-addon-examples/README.md:59-78]() | Supported [nodejs-examples/README.md:92-103]() |
| **Audio Tagging** | Zipformer, CED models [nodejs-addon-examples/README.md:91-92]() | Supported |
| **Punctuation** | Offline CT Transformer, Online streaming [nodejs-addon-examples/README.md:65-66]() | Both supported [nodejs-examples/README.md:28-49]() |
| **Keyword Spotting** | Zipformer Transducer–based KWS [nodejs-addon-examples/README.md:98-99]() | Supported [nodejs-examples/README.md:156]() |
| **Speech Denoising** | GTCRN, DPDFNet (online/offline) [nodejs-addon-examples/README.md:50-53]() | Supported [nodejs-examples/README.md:57-87]() |

Sources: [scripts/node-addon-api/lib/sherpa-onnx.js:25-48](), [nodejs-addon-examples/README.md:50-150](), [nodejs-examples/README.md:7-200]()

---

## 4. Distribution, Build, and Deployment

### 4.1 NPM Packages and Platform Support

* Native packages are distributed on npm under platform-specific names (`sherpa-onnx-darwin-x64`, `sherpa-onnx-linux-x64`, etc.) [nodejs-addon-examples/README.md:19-39]().
* Runtime linkage requires configuring library search paths (`LD_LIBRARY_PATH` or `DYLD_LIBRARY_PATH`) [nodejs-addon-examples/README.md:19-40]().

Sources: [nodejs-addon-examples/README.md:19-40]()

### 4.2 Building the Native Addon from Source

* Built using `cmake-js`, integrating CMake compilation with Node.js [scripts/node-addon-api/CMakeLists.txt:1-8]().
* Links against `sherpa-onnx-c-api`, `onnxruntime`, and `node-addon-api` headers [scripts/node-addon-api/CMakeLists.txt:89-94]().

Sources: [scripts/node-addon-api/CMakeLists.txt:1-94]()

### 4.3 Automated Testing and CI

* Tested across models (Qwen3-ASR, Moonshine v2, FireRedASR, PocketTTS, ZipVoice, FunASR Nano, SupertonicTTS, NeMo Canary) and platforms [.github/scripts/test-nodejs-addon-npm.sh:13-172](), [.github/scripts/test-nodejs-npm.sh:14-162]().

Sources: [.github/scripts/test-nodejs-addon-npm.sh:13-172](), [.github/scripts/test-nodejs-npm.sh:14-162]()

---

## 5. Summary Diagrams Bridging Natural Language and Code Entities

### 5.1 Native Addon: Mapping Features to Node-addon-api Source Files

```mermaid
graph TD
    ASR["StreamingAndOfflineASR"]
    TTS["TextToSpeechModels"]
    VAD["VoiceActivityDetection"]
    SID["SpeakerIDAndDiarization"]
    PUNCT["PunctuationRestoration"]
    AUDIO_TAG["AudioTagging"]
    KWS["KeywordSpotting"]
    DENOS["SpeechDenoising"]

    ASR --> NS_ASR["non-streaming-asr.cc"]
    ASR --> S_ASR["streaming-asr.cc"]
    TTS --> NS_TTS["non-streaming-tts.cc"]
    VAD --> VAD_SRC["vad.cc"]
    SID --> SID_SRC["speaker-identification.cc"]
    SID --> SD_SRC_ADD["non-streaming-speaker-diarization.cc"]
    PUNCT --> PUNCT_SRC["online-punctuation.cc"]
    PUNCT --> PUNCT_OFF["offline-punctuation.cc"]
    AUDIO_TAG --> AUDIO_TAG_SRC["audio-tagging.cc"]
    KWS --> KWS_SRC["keyword-spotting.cc"]
    DENOS --> SD_SRC["non-streaming-speech-denoiser.cc"]
    DENOS --> S_DENOS["streaming-speech-denoiser.cc"]

    subgraph "NodeAddonApiBindingCPlusPlus"
      NS_ASR
      S_ASR
      NS_TTS
      VAD_SRC
      SID_SRC
      SD_SRC_ADD
      PUNCT_SRC
      PUNCT_OFF
      AUDIO_TAG_SRC
      KWS_SRC
      SD_SRC
      S_DENOS
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: Mapping of high-level feature subsystems to native `node-addon-api` source files located in `scripts/node-addon-api/src/`.*

Sources: [scripts/node-addon-api/CMakeLists.txt:35-54]()

### 5.2 WASM Module: JS Features to WASM Glue & Core C API

```mermaid
graph LR
    StreamingASR["StreamingASR"]
    OfflineASR["OfflineASR"]
    TTS_WASM["TextToSpeech"]
    VAD_WASM["VAD"]
    SID_WASM["SpeakerID"]
    PUNCT_WASM["Punctuation"]
    KWS_WASM["KeywordSpotting"]

    StreamingASR --> WASM_ASR["sherpa-onnx-asr.js"]
    OfflineASR --> WASM_ASR
    TTS_WASM --> WASM_TTS["sherpa-onnx-tts.js"]
    VAD_WASM --> WASM_VAD["sherpa-onnx-vad.js"]
    SID_WASM --> WASM_SID["sherpa-onnx-speaker-diarization.js"]
    PUNCT_WASM --> WASM_PUNCT["sherpa-onnx-punctuation.js"]
    KWS_WASM --> WASM_KWS["sherpa-onnx-kws.js"]

    WASM_ASR --> C_API["SherpaOnnxCApiFunctions"]
    WASM_TTS --> C_API
    WASM_VAD --> C_API
    WASM_SID --> C_API
    WASM_PUNCT --> C_API
    WASM_KWS --> C_API

    subgraph "WasmGlueLayer"
        WASM_ASR
        WASM_TTS
        WASM_VAD
        WASM_SID
        WASM_PUNCT
        WASM_KWS
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 4: Mapping of WASM Node.js modules to glue wrapper scripts and underlying C API functions.*

Sources: [wasm/asr/sherpa-onnx-asr.js:1](), [wasm/tts/sherpa-onnx-tts.js:1]()

---

# Page: Pascal (Object Pascal / Lazarus / Delphi) Bindings

# Pascal (Object Pascal / Lazarus / Delphi) Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pascal.yaml](.github/workflows/pascal.yaml)
- [pascal-api-examples/.gitignore](pascal-api-examples/.gitignore)
- [pascal-api-examples/non-streaming-asr/.gitignore](pascal-api-examples/non-streaming-asr/.gitignore)
- [pascal-api-examples/non-streaming-asr/funasr_nano.pas](pascal-api-examples/non-streaming-asr/funasr_nano.pas)
- [pascal-api-examples/non-streaming-asr/moonshine_v2.pas](pascal-api-examples/non-streaming-asr/moonshine_v2.pas)
- [pascal-api-examples/non-streaming-asr/run-funasr-nano.sh](pascal-api-examples/non-streaming-asr/run-funasr-nano.sh)
- [pascal-api-examples/non-streaming-asr/run-moonshine-v2.sh](pascal-api-examples/non-streaming-asr/run-moonshine-v2.sh)
- [pascal-api-examples/speech-enhancement-voxlock-with-voice-sample/run-voxlock.sh](pascal-api-examples/speech-enhancement-voxlock-with-voice-sample/run-voxlock.sh)
- [pascal-api-examples/speech-enhancement-voxlock-with-voice-sample/voxlock.pas](pascal-api-examples/speech-enhancement-voxlock-with-voice-sample/voxlock.pas)
- [pascal-api-examples/speech-enhancement-voxlock/run-voxlock.sh](pascal-api-examples/speech-enhancement-voxlock/run-voxlock.sh)
- [pascal-api-examples/speech-enhancement-voxlock/voxlock.pas](pascal-api-examples/speech-enhancement-voxlock/voxlock.pas)
- [pascal-api-examples/streaming-speech-enhancement-voxlock-with-voice-sample/run-voxlock.sh](pascal-api-examples/streaming-speech-enhancement-voxlock-with-voice-sample/run-voxlock.sh)
- [pascal-api-examples/streaming-speech-enhancement-voxlock-with-voice-sample/voxlock.pas](pascal-api-examples/streaming-speech-enhancement-voxlock-with-voice-sample/voxlock.pas)
- [pascal-api-examples/streaming-speech-enhancement-voxlock/run-voxlock.sh](pascal-api-examples/streaming-speech-enhancement-voxlock/run-voxlock.sh)
- [pascal-api-examples/streaming-speech-enhancement-voxlock/voxlock.pas](pascal-api-examples/streaming-speech-enhancement-voxlock/voxlock.pas)
- [sherpa-onnx/pascal-api/sherpa_onnx.pas](sherpa-onnx/pascal-api/sherpa_onnx.pas)

</details>



The Pascal bindings for `sherpa-onnx` provide a native interface for Object Pascal developers to integrate advanced speech capabilities—including Automatic Speech Recognition (ASR), Text-to-Speech (TTS), Voice Activity Detection (VAD), and Speech Enhancement—into cross-platform desktop and mobile applications. These bindings support both the Free Pascal Compiler (FPC) and the Lazarus IDE, targeting operating systems such as Windows, Linux, and macOS.

Sources: [sherpa-onnx/pascal-api/sherpa_onnx.pas:1-22](), [.github/workflows/pascal.yaml:1-33]()

## Overview and Implementation

The Pascal API is implemented as a wrapper around the stable C API of `sherpa-onnx`. It uses `ctypes` for Foreign Function Interface (FFI) bindings and provides a high-level, object-oriented layer using classes and advanced records to manage the lifecycle of native handles [sherpa-onnx/pascal-api/sherpa_onnx.pas:8-22]().

### Key Components
*   **`sherpa_onnx.pas`**: The primary unit containing all type definitions, external function declarations, and class wrappers [sherpa-onnx/pascal-api/sherpa_onnx.pas:8-203]().
*   **Memory Management**: The bindings use a `Handle: Pointer` pattern. Classes like `TSherpaOnnxOfflineTts`, `TSherpaOnnxOfflineRecognizer`, `TSherpaOnnxLinearResampler`, and `TSherpaOnnxOnlineSpeechDenoiser` wrap native C pointers and ensure proper resource deallocation in their destructors [sherpa-onnx/pascal-api/sherpa_onnx.pas:28-47](), [pascal-api-examples/streaming-speech-enhancement-voxlock/voxlock.pas:30-92]().
*   **Configuration**: Extensive use of Pascal `record` types allows for structured configuration of models (e.g., `TSherpaOnnxOfflineTtsVitsModelConfig`, `TSherpaOnnxOfflineTtsMatchaModelConfig`, `TSherpaOnnxOnlineSpeechDenoiserConfig`) [sherpa-onnx/pascal-api/sherpa_onnx.pas:53-110](), [pascal-api-examples/streaming-speech-enhancement-voxlock/voxlock.pas:33-51]().

### Data Flow: From Audio and VAD to ASR Code Entities

The following diagram bridges the natural language concept of processing speech segments to the specific Pascal code entities (`TSherpaOnnxVoiceActivityDetector`, `TSherpaOnnxOfflineRecognizer`, `TSherpaOnnxOfflineStream`) used in applications.

**ASR and VAD Code Entity Mapping Diagram**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AudioFile["Wave Audio Input"] --> VADProcess["Voice Activity Detection"]
        VADProcess --> SpeechSegments["Extracted Speech Segments"]
        SpeechSegments --> SpeechRec["Offline Speech Recognition"]
    end

    subgraph "PascalCodeEntitySpace"
        Wave["TSherpaOnnxWave"] --> Vad["TSherpaOnnxVoiceActivityDetector"]
        Vad --> Segment["TSherpaOnnxSpeechSegment"]
        Segment --> Stream["TSherpaOnnxOfflineStream"]
        Config["TSherpaOnnxOfflineRecognizerConfig"] --> Recognizer["TSherpaOnnxOfflineRecognizer"]
        Recognizer --> Stream
        Stream --> Result["TSherpaOnnxOfflineRecognizerResult"]
    end
    
    AudioFile -.-> Wave
    VADProcess -.-> Vad
    SpeechSegments -.-> Segment
    SpeechRec -.-> Recognizer
```
Sources: [sherpa-onnx/pascal-api/sherpa_onnx.pas:8-203](), [pascal-api-examples/streaming-speech-enhancement-voxlock/voxlock.pas:30-92]()

## Supported Features

The Pascal bindings cover nearly the full range of `sherpa-onnx` capabilities:

| Feature | Pascal Class / Record | Example File |
| :--- | :--- | :--- |
| **Offline ASR** | `TSherpaOnnxOfflineRecognizer` | `pascal-api-examples/non-streaming-asr/cohere_transcribe.pas` |
| **Online ASR** | `TSherpaOnnxOnlineRecognizer` | `pascal-api-examples/streaming-asr` |
| **TTS** | `TSherpaOnnxOfflineTts` | `pascal-api-examples/tts/matcha-en.pas` [pascal-api-examples/speech-enhancement-voxlock/voxlock.pas:1-21]() |
| **VAD** | `TSherpaOnnxVoiceActivityDetector` | `pascal-api-examples/speech-enhancement-voxlock/voxlock.pas:30-92]() |
| **Resampling** | `TSherpaOnnxLinearResampler` | `sherpa-onnx/pascal-api/sherpa_onnx.pas:28-47]() |
| **Diarization** | `TSherpaOnnxOfflineSpeakerDiarization` | `pascal-api-examples/speaker-diarization/diarization.pas` [.github/workflows/pascal.yaml:112-129]() |
| **Speech Enhancement** | `TSherpaOnnxOfflineSpeechDenoiser` / `TSherpaOnnxOnlineSpeechDenoiser` | `pascal-api-examples/speech-enhancement-voxlock/voxlock.pas:30-63]() [.github/workflows/pascal.yaml:113-142]() |

Sources: [sherpa-onnx/pascal-api/sherpa_onnx.pas:28-47](), [.github/workflows/pascal.yaml:109-192](), [pascal-api-examples/speech-enhancement-voxlock/voxlock.pas:30-63]()

## Text-to-Speech (TTS) Implementation

The Pascal TTS API supports multiple backends including VITS/Piper, Matcha, Kokoro, Kitten, ZipVoice, PocketTTS, and Supertonic. The configuration is hierarchical: a master `TSherpaOnnxOfflineTtsConfig` contains a `TSherpaOnnxOfflineTtsModelConfig`, which in turn contains specific records for each model type (e.g., `TSherpaOnnxOfflineTtsPocketModelConfig`, `TSherpaOnnxOfflineTtsMatchaModelConfig`) [sherpa-onnx/pascal-api/sherpa_onnx.pas:57-190]().

### TTS Generation and Callback-Based Playback
The `TSherpaOnnxOfflineTts.Generate` method supports callback functions such as `TSherpaOnnxGeneratedAudioCallbackWithArg` and `TSherpaOnnxGeneratedAudioProgressCallbackWithArg` to stream or monitor generated audio chunks [sherpa-onnx/pascal-api/sherpa_onnx.pas:49-55]().

**TTS Architecture and Configuration Entity Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        TextPrompt["Input Text String"] --> TTSEngine["TTS Generation Engine"]
        TTSEngine --> ProgressEvents["Progress & Audio Callbacks"]
        ProgressEvents --> AudioBuffer["Circular Audio Buffer"]
    end

    subgraph "PascalCodeEntitySpace"
        Config["TSherpaOnnxOfflineTtsConfig"] --> Tts["TSherpaOnnxOfflineTts"]
        GenConfig["TSherpaOnnxGenerationConfig"] --> Tts
        Tts --> Gen["Generate() Method"]
        Gen --> Audio["TSherpaOnnxGeneratedAudio"]
        GenConfig -.-> ProgressCallback["TSherpaOnnxGeneratedAudioCallbackWithArg"]
    end
```
Sources: [sherpa-onnx/pascal-api/sherpa_onnx.pas:49-55](), [sherpa-onnx/pascal-api/sherpa_onnx.pas:176-201]()

## Building and Integration

### Library Requirements
To run Pascal applications, the compiled shared library (`sherpa-onnx-c-api.dll`, `libsherpa-onnx-c-api.so`, or `libsherpa-onnx-c-api.dylib`) must be present in the library search path. On Windows, CI scripts copy the `.dll` files directly into the example directories [.github/workflows/pascal.yaml:109-143]().

### Compilation with FPC
The Free Pascal Compiler can link against the shared library using compiler directives or command-line options such as `-dSHERPA_ONNX_USE_SHARED_LIBS`:
```bash
fpc \
  -dSHERPA_ONNX_USE_SHARED_LIBS \
  -Fu$SHERPA_ONNX_DIR/sherpa-onnx/pascal-api \
  -Fl$SHERPA_ONNX_DIR/build/install/lib \
  ./voxlock.pas
```
Sources: [.github/workflows/pascal.yaml:34-39](), [pascal-api-examples/streaming-speech-enhancement-voxlock/run-voxlock.sh:32-37]()

### Lazarus IDE Integration
Lazarus projects manage build modes and cross-platform linking through project files. Shared library loading macros and dynamic binding support allow cross-platform desktop applications to interface with `sherpa-onnx` binaries seamlessly.

Sources: [sherpa-onnx/pascal-api/sherpa_onnx.pas:1-22](), [.github/workflows/pascal.yaml:35-70]()

## Continuous Integration
The Pascal bindings are verified via GitHub Actions across multiple platforms:
*   **Ubuntu**: Uses `fpc` installed via `apt-get` [.github/workflows/pascal.yaml:50-55]().
*   **macOS**: Uses `brew install fpc` [.github/workflows/pascal.yaml:57-61]().
*   **Windows**: Uses `gcarreno/setup-lazarus` to provide a stable Lazarus environment [.github/workflows/pascal.yaml:65-70]().

The CI pipeline runs functional tests for:
1.  **ASR**: Cohere Transcribe, Zipformer CTC HLG [.github/workflows/pascal.yaml:179-191]().
2.  **Speech Enhancement**: VoxLock models in both streaming and non-streaming modes [.github/workflows/pascal.yaml:154-178]().

Sources: [.github/workflows/pascal.yaml:1-192]()

---

# Page: Platform-Specific Integrations

# Platform-Specific Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/wasm-simd-hf-space-vad-asr.yaml](.github/workflows/wasm-simd-hf-space-vad-asr.yaml)
- [README.md](README.md)
- [nodejs-examples/test-offline-dolphin-ctc.js](nodejs-examples/test-offline-dolphin-ctc.js)
- [scripts/wasm/generate-vad-asr.py](scripts/wasm/generate-vad-asr.py)
- [scripts/wasm/run-vad-asr.sh.in](scripts/wasm/run-vad-asr.sh.in)
- [wasm/asr/app-asr.js](wasm/asr/app-asr.js)
- [wasm/vad-asr/app-vad-asr.js](wasm/vad-asr/app-vad-asr.js)
- [wasm/vad/app-vad.js](wasm/vad/app-vad.js)

</details>



This page provides an overview of how `sherpa-onnx` integrates with specific operating systems, GUI frameworks, and multimedia toolkits [README.md:1-120](). While the core C++ library provides the underlying speech processing capabilities, these integrations bridge the gap between raw algorithms and platform-specific application environments.

### System Overview

The following diagrams illustrate how platform-specific wrappers and build systems interact with the core `sherpa-onnx` components to deliver functional applications, associating high-level system names with concrete code entities.

**Platform Integration Architecture**
```mermaid
graph TD
    subgraph "Application_Space"
        A["BrowserNodeJS_app-vad-asr.js"]
        B["HarmonyOS_App_Index.ets"]
        C["Windows_MFC_Tauri_v2"]
        D["FFmpeg_Pipeline"]
        F_APP["Flutter_App_pubspec.yaml"]
    end

    subgraph "Integration_Layer"
        E["WebAssembly_Emscripten"]
        F["NAPI_ArkTS_Bridge_libsherpa_onnx.so"]
        G["Native_Win32_Rust_FFI_sherpa-onnx-sys"]
        H["C_API_c-api.h"]
        FL["dart_ffi_sherpa_onnx_bindings.dart"]
    end

    subgraph "Core_Entity_Space"
        I["sherpa-onnx-core"]
        J["ONNX_Runtime_Session"]
        K["CircularBuffer_circular-buffer.cc"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    F_APP --> FL

    E --> I
    F --> I
    G --> I
    H --> I
    FL --> I
    
    I --> J
    I --> K
```
Sources: [README.md:66-110](), [wasm/vad-asr/app-vad-asr.js:185-192]()

---

### 4.1. WebAssembly (Browser and Node.js)

`sherpa-onnx` supports WebAssembly (WASM) to enable high-performance speech recognition and synthesis directly in the browser or within Node.js environments [README.md:51-51](). This integration leverages Emscripten to compile the C++ core and provides a JavaScript-friendly interface for handling audio streams via `AudioContext` and a `CircularBuffer` for real-time processing [wasm/vad-asr/app-vad-asr.js:188-189]().

Key features include SIMD optimization [.github/workflows/wasm-simd-hf-space-vad-asr.yaml:17-102](), integrated VAD+ASR pipelines [wasm/vad-asr/app-vad-asr.js:72-135](), automated deployment workflows using Jinja2 [scripts/wasm/generate-vad-asr.py:6-7](), and Node.js addon modules [README.md:89-90]().

**WASM Component Interaction**
```mermaid
graph LR
    subgraph "JS_Runtime"
        M["Module_Emscripten"]
        W["Web_Worker_sherpa-onnx-tts.worker.js"]
        AC["AudioContext_app-asr.js"]
    end

    subgraph "WASM_Exports"
        C["createOnlineRecognizer"]
        V["createVad"]
        T["createOfflineTts"]
    end

    AC -- "downsampleBuffer" --> M
    M -- "SherpaOnnxCreateOnlineRecognizer" --> C
    M -- "createVad" --> V
    W -- "createOfflineTts" --> T
```
Sources: [wasm/asr/app-asr.js:89-89](), [wasm/vad-asr/app-vad-asr.js:185-185]()

For details, see [WebAssembly (Browser and Node.js)](#4.1).

Sources: [README.md:51-51](), [wasm/asr/app-asr.js:138-160](), [wasm/vad-asr/app-vad-asr.js:72-135](), [scripts/wasm/generate-vad-asr.py:6-7](), [.github/workflows/wasm-simd-hf-space-vad-asr.yaml:17-102]()

---

### 4.2. HarmonyOS Integration

Support for HarmonyOS is provided through a dedicated architecture supporting `x64`, `arm64`, and `arm32` [README.md:28-33](). The integration uses a HAR package (`SherpaOnnxHar`) and a C++ NAPI bridge (`libsherpa_onnx.so`) to expose core functionality to ArkTS/ETS [README.md:1-120]().

The integration covers streaming ASR (`OnlineRecognizer`), text-to-speech (`OfflineTts`), and speaker identification and diarization [README.md:1-120]().

For details, see [HarmonyOS Integration](#4.2).

Sources: [README.md:28-35]()

---

### 4.3. Windows MFC and Tauri Desktop Applications

For desktop environments, `sherpa-onnx` provides support for traditional Windows GUI frameworks and modern cross-platform toolkits [README.md:28-32](). 

*   **Windows MFC:** Support for `x64` and `x86` Windows architectures [README.md:30-31](). Developers can link against the core C++ library to build streaming ASR and TTS applications.
*   **Tauri:** Leverages Rust bindings to build cross-platform desktop applications supporting file-based and microphone-based ASR [README.md:68-75]().

For details, see [Windows MFC and Tauri Desktop Applications](#4.3).

Sources: [README.md:28-32](), [README.md:68-75]()

---

### 4.4. FFmpeg Integration

`sherpa-onnx` can be integrated into FFmpeg pipelines to process a wide variety of audio formats [README.md:7-25](). By using the `sherpa-onnx` C API, users can decode streams from diverse sources and pass the decoded PCM data directly into the recognizers.

For details, see [FFmpeg Integration](#4.4).

Sources: [README.md:7-25]()

---

### Hardware and OS Matrix

The following table summarizes the primary platform-specific support across architectures as defined in the project core:

| Platform | x64 | x86 | arm64 | arm32 | riscv64 | NPU Support |
| :--- | :---: | :---: | :---: | :---: | :---: | :---|
| **Android** | ✔️ | ✔️ | ✔️ | ✔️ | - | Qualcomm (QNN), Ascend, RKNN, Axera [README.md:28-35](), [README.md:84-90]() |
| **iOS** | - | - | ✔️ | - | - | CoreML [README.md:28-35]() |
| **HarmonyOS** | ✔️ | - | ✔️ | ✔️ | - | - [README.md:28-35]() |
| **Linux** | ✔️ | - | ✔️ | ✔️ | ✔️ | Rockchip, Ascend, Axera, SpacemiT [README.md:28-35](), [README.md:84-90]() |
| **Windows** | ✔️ | ✔️ | ✔️ | - | - | DirectML [README.md:28-35]() |
| **Web (WASM)** | ✔️ | - | ✔️ | - | - | - [README.md:28-35](), [README.md:51-51]() |

Sources: [README.md:28-35](), [README.md:51-62](), [README.md:84-90]()

---

# Page: WebAssembly (Browser and Node.js)

# WebAssembly (Browser and Node.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/wasm-simd-hf-space-ten-vad.yaml](.github/workflows/wasm-simd-hf-space-ten-vad.yaml)
- [.github/workflows/wasm-simd-hf-space-tts.yaml](.github/workflows/wasm-simd-hf-space-tts.yaml)
- [.github/workflows/wasm-simd-hf-space-vad-asr.yaml](.github/workflows/wasm-simd-hf-space-vad-asr.yaml)
- [README.md](README.md)
- [nodejs-addon-examples/test_asr_non_streaming_moonshine.js](nodejs-addon-examples/test_asr_non_streaming_moonshine.js)
- [nodejs-addon-examples/test_vad_with_non_streaming_asr_moonshine.js](nodejs-addon-examples/test_vad_with_non_streaming_asr_moonshine.js)
- [nodejs-examples/test-offline-dolphin-ctc.js](nodejs-examples/test-offline-dolphin-ctc.js)
- [nodejs-examples/test-offline-funasr-nano.js](nodejs-examples/test-offline-funasr-nano.js)
- [nodejs-examples/test-offline-speaker-diarization.js](nodejs-examples/test-offline-speaker-diarization.js)
- [nodejs-examples/test-vad-with-non-streaming-asr-moonshine.js](nodejs-examples/test-vad-with-non-streaming-asr-moonshine.js)
- [scripts/wasm/generate-tts.py](scripts/wasm/generate-tts.py)
- [scripts/wasm/generate-vad-asr.py](scripts/wasm/generate-vad-asr.py)
- [scripts/wasm/run-tts.sh.in](scripts/wasm/run-tts.sh.in)
- [scripts/wasm/run-vad-asr.sh.in](scripts/wasm/run-vad-asr.sh.in)
- [wasm/asr/CMakeLists.txt](wasm/asr/CMakeLists.txt)
- [wasm/asr/app-asr.js](wasm/asr/app-asr.js)
- [wasm/asr/assets/README.md](wasm/asr/assets/README.md)
- [wasm/kws/CMakeLists.txt](wasm/kws/CMakeLists.txt)
- [wasm/kws/app.js](wasm/kws/app.js)
- [wasm/kws/sherpa-onnx-kws.js](wasm/kws/sherpa-onnx-kws.js)
- [wasm/kws/sherpa-onnx-wasm-main-kws.cc](wasm/kws/sherpa-onnx-wasm-main-kws.cc)
- [wasm/nodejs/CMakeLists.txt](wasm/nodejs/CMakeLists.txt)
- [wasm/speaker-diarization/CMakeLists.txt](wasm/speaker-diarization/CMakeLists.txt)
- [wasm/speaker-diarization/assets/README.md](wasm/speaker-diarization/assets/README.md)
- [wasm/speaker-diarization/sherpa-onnx-speaker-diarization.js](wasm/speaker-diarization/sherpa-onnx-speaker-diarization.js)
- [wasm/speech-enhancement/CMakeLists.txt](wasm/speech-enhancement/CMakeLists.txt)
- [wasm/tts/CMakeLists.txt](wasm/tts/CMakeLists.txt)
- [wasm/tts/app-tts.js](wasm/tts/app-tts.js)
- [wasm/tts/assets/README.md](wasm/tts/assets/README.md)
- [wasm/tts/index.html](wasm/tts/index.html)
- [wasm/tts/sherpa-onnx-tts.js](wasm/tts/sherpa-onnx-tts.js)
- [wasm/tts/sherpa-onnx-tts.worker.js](wasm/tts/sherpa-onnx-tts.worker.js)
- [wasm/tts/sherpa-onnx-wasm-main-tts.cc](wasm/tts/sherpa-onnx-wasm-main-tts.cc)
- [wasm/vad-asr/CMakeLists.txt](wasm/vad-asr/CMakeLists.txt)
- [wasm/vad-asr/app-vad-asr.js](wasm/vad-asr/app-vad-asr.js)
- [wasm/vad/CMakeLists.txt](wasm/vad/CMakeLists.txt)
- [wasm/vad/app-vad.js](wasm/vad/app-vad.js)
- [wasm/vad/assets/README.md](wasm/vad/assets/README.md)
- [wasm/vad/index.html](wasm/vad/index.html)
- [wasm/vad/sherpa-onnx-vad.js](wasm/vad/sherpa-onnx-vad.js)
- [wasm/vad/sherpa-onnx-wasm-main-vad.cc](wasm/vad/sherpa-onnx-wasm-main-vad.cc)

</details>



The purpose of this page is to detail the Emscripten WebAssembly (WASM) build system, browser JavaScript applications (ASR, TTS, VAD, VAD+ASR, KWS, diarization, and enhancement), audio pipelines, SIMD optimization, and automated deployment pipelines targeting Hugging Face Spaces and ModelScope [README.md:51-121](), [README.md:142-157]().

Sources: [README.md:51-157]()

## Architecture and Data Flow

The WASM integration relies on a layered architecture: a core C++ library, a C API bridge [wasm/nodejs/sherpa-onnx-wasm-nodejs.cc:9](), and a JavaScript helper layer that manages heap memory conversions between the JS runtime and WASM linear memory [wasm/asr/sherpa-onnx-asr.js:1-111]().

### Browser Audio Pipeline and Code Entities

Audio flows from web APIs through an `AudioContext` into a `CircularBuffer`, where VAD detectors process segments before dispatching them to recognition pipelines (`OfflineRecognizer`, `OnlineRecognizer`) [wasm/vad-asr/app-vad-asr.js:185-220]().

Audio Processing Pipeline Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        BrowserMic["Browser Microphone Stream"] --> AudioCapture["Audio Context Resampling"]
        AudioCapture --> RingBuffer["Audio Ring Buffer"]
        RingBuffer --> VoiceActivityDetection["Voice Activity Detection"]
        VoiceActivityDetection --> SpeechRecognizer["Speech Recognizer Engine"]
    end

    subgraph "Code Entity Space"
        BrowserMic --> MediaStreamNode["navigator.mediaDevices.getUserMedia() [wasm/vad-asr/app-vad-asr.js:194]()"]
        MediaStreamNode --> AudioContextNode["AudioContext [wasm/vad-asr/app-vad-asr.js:202]()"]
        AudioContextNode --> CircularBufferClass["CircularBuffer [wasm/vad-asr/app-vad-asr.js:188]()"]
        CircularBufferClass --> VadFunction["createVad() / SherpaOnnxVoiceActivityDetectorAcceptWaveform [wasm/vad-asr/app-vad-asr.js:185]()"]
        VadFunction --> OfflineRecognizerClass["OfflineRecognizer [wasm/vad-asr/app-vad-asr.js:134]()"]
    end
```
Sources: [wasm/vad-asr/app-vad-asr.js:72-220](), [wasm/asr/sherpa-onnx-asr.js:1-111](), [wasm/vad/sherpa-onnx-vad.js:1-50]()

### Key Classes, Helpers, and Memory Management

Because WebAssembly operates within a sandboxed linear memory space, the JavaScript wrapper explicitly allocates and frees memory buffers using `Module._malloc` and `Module._free` [wasm/asr/sherpa-onnx-asr.js:1-111](). Config initialization routines marshal structured JS objects into flat C-compatible pointer structs, verified at compile time via `static_assert` statements in main driver files [wasm/tts/sherpa-onnx-wasm-main-tts.cc:16-35](), [wasm/kws/sherpa-onnx-wasm-main-kws.cc:16-30]().

| JS Class / Helper | C Entity (`c-api.h`) | Responsibility |
|:---|:---|:---|
| `OfflineRecognizer` | `SherpaOnnxOfflineRecognizer` | Non-streaming ASR (Whisper, SenseVoice, Moonshine, Qwen3) [wasm/vad-asr/app-vad-asr.js:72-135](). |
| `OnlineRecognizer` | `SherpaOnnxOnlineRecognizer` | Streaming ASR (Zipformer, Paraformer) [wasm/asr/sherpa-onnx-asr.js:234-297](). |
| `OfflineTts` | `SherpaOnnxOfflineTts` | Speech synthesis (VITS, Matcha, Kokoro, Kitten, ZipVoice, Supertonic) [wasm/tts/sherpa-onnx-tts.js:11-33](). |
| `CircularBuffer` | `SherpaOnnxCircularBuffer` | Thread-safe ring buffer windowing for streaming chunks [wasm/vad-asr/app-vad-asr.js:188-189](). |
| `initModelConfig` | `SherpaOnnxModelConfig` | Marshals nested JS configuration maps into linear memory [wasm/kws/sherpa-onnx-kws.js:66-161](). |

Sources: [wasm/asr/sherpa-onnx-asr.js:1-111](), [wasm/tts/sherpa-onnx-tts.js:1-38](), [wasm/vad-asr/app-vad-asr.js:72-135](), [wasm/kws/sherpa-onnx-kws.js:66-161](), [wasm/tts/sherpa-onnx-wasm-main-tts.cc:16-35]()

## Build System and SIMD Optimization

The WASM build system relies on Emscripten paired with custom build shell scripts to compile the C++ core and ONNX Runtime dependencies into optimized WebAssembly modules.

### Build Scripts and Configuration Flags
- **Build Scripts:** Dedicated compilation drivers include `build-wasm-simd-asr.sh`, `build-wasm-simd-tts.sh`, `build-wasm-simd-nodejs.sh`, and `build-wasm-simd-vad-asr.sh`.
- **Memory Options:** Initial heap memory is configured to `512MB` with `ALLOW_MEMORY_GROWTH=1` [wasm/asr/CMakeLists.txt:40](), [wasm/tts/CMakeLists.txt:30](), [wasm/kws/CMakeLists.txt:33]().
- **Stack Size:** Configured to `10MB` via `-sSTACK_SIZE=10485760` [wasm/asr/CMakeLists.txt:41](), [wasm/tts/CMakeLists.txt:31](), [wasm/kws/CMakeLists.txt:34]().
- **SIMD Support:** Enabled via Emscripten SIMD compilation flags in the `build-wasm-simd-*` scripts to accelerate ONNX Runtime operator execution.
- **Node.js Specifics:** Utilizes `-sNODERAWFS=1` for direct filesystem access and `-sWASM_ASYNC_COMPILATION=0` for synchronous loading [wasm/nodejs/CMakeLists.txt:8-9]().

Sources: [wasm/asr/CMakeLists.txt:39-46](), [wasm/tts/CMakeLists.txt:30-40](), [wasm/kws/CMakeLists.txt:33-38](), [wasm/nodejs/CMakeLists.txt:1-20]()

## Node.js Integration

`sherpa-onnx` provides two distinct paths for Node.js integration:
1. **Native Addon:** Uses `node-addon-api` for direct multi-threaded C++ execution [nodejs-examples/README.md:11-13]().
2. **WASM Wrapper:** Uses the portable WebAssembly build module [nodejs-examples/README.md:9-10]().

### Supported Node.js Tasks
The WASM-based Node.js runtime supports a comprehensive catalog of tasks verified via npm test automation:
- **ASR Models:** Qwen3, Moonshine v2, FireRedASR, FunASR Nano, MedASR, Omnilingual ASR, WeNet CTC, T-one CTC, NeMo Canary [.github/scripts/test-nodejs-npm.sh:14-162]().
- **TTS Backends:** Zero-shot ZipVoice, Supertonic 3, PocketTTS, Kitten, Kokoro [nodejs-examples/README.md:105-200]().
- **VAD & Diarization:** Silero VAD and Pyannote-based speaker segmentation [nodejs-examples/README.md:89-103]().
- **Speech Enhancement:** GTCRN and DPDFNet [nodejs-examples/README.md:52-87]().
- **Punctuation:** Offline and online text punctuation models [nodejs-examples/README.md:26-49]().

Sources: [nodejs-examples/README.md:1-200](), [.github/scripts/test-nodejs-npm.sh:1-162](), [wasm/nodejs/CMakeLists.txt:21-35]()

## Flutter and Dart Web Support

Flutter and Dart web integration is driven by the `sherpa_onnx` plugin infrastructure, which loads the compiled WASM artifacts to execute local speech processing inside web browsers. The `sherpa_onnx_web` package bridges Dart FFI/JS interop patterns directly to the underlying WebAssembly binary exports.

Sources: [README.md:51-63]()

## Automated Deployment and ModelScope/Hugging Face Spaces

Automated CI/CD pipelines compile and deploy browser-ready WASM bundles and HTML applications to Hugging Face Spaces and ModelScope [README.md:142-157]().

### Deployment Pipeline and Code Entities

Automated Deployment Workflow Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        CIWorkflow["GitHub Actions CI Workflow"] --> CompileWASM["Emscripten WASM Compiler"]
        CompileWASM --> GenerateAssets["Model and Web Asset Packer"]
        GenerateAssets --> DeployTarget["Hugging Face and ModelScope Hosting"]
    end

    subgraph "Code Entity Space"
        CIWorkflow --> YamlConfig[".github/workflows/wasm-simd-hf-space-vad-asr.yaml [.github/workflows/wasm-simd-hf-space-vad-asr.yaml:1]"]
        CompileWASM --> CMakeFile["wasm/asr/CMakeLists.txt [wasm/asr/CMakeLists.txt:57]"]
        GenerateAssets --> PyGenerator["scripts/wasm/generate-vad-asr.py [scripts/wasm/generate-vad-asr.py:1]"]
        DeployTarget --> SpaceTarget["Hugging Face Space Repository"]
    end
```
Sources: [.github/workflows/wasm-simd-hf-space-vad-asr.yaml:1-50](), [scripts/wasm/generate-vad-asr.py:1-40](), [wasm/asr/CMakeLists.txt:1-71](), [README.md:142-157]()

## Supported Web Applications Summary

The `wasm/` directory contains complete reference web applications for major speech domains:

| Task Domain | Directory / Files | Supported Backends / Models |
|:---|:---|:---|
| **VAD + ASR** | `wasm/vad-asr/` | SenseVoice, Whisper, Paraformer, Moonshine, Telespeech [wasm/vad-asr/app-vad-asr.js:72-135](). |
| **TTS** | `wasm/tts/` | VITS, Matcha, Kokoro, ZipVoice, PocketTTS, Supertonic, Kitten [wasm/tts/sherpa-onnx-tts.js:11-33](), [wasm/tts/sherpa-onnx-wasm-main-tts.cc:16-30](). |
| **KWS** | `wasm/kws/` | Zipformer-based Keyword Spotting [wasm/kws/sherpa-onnx-kws.js:173-238](). |
| **Diarization** | `wasm/speaker-diarization/` | Pyannote Segmentation + Eres2Net [nodejs-examples/README.md:89-103](). |
| **Enhancement** | `wasm/speech-enhancement/` | GTCRN, DPDFNet [nodejs-examples/README.md:52-87](). |
| **Punctuation** | `wasm/nodejs/` | CT-Transformer (Offline/Online) [nodejs-examples/README.md:26-49](). |

Sources: [README.md:142-157](), [wasm/nodejs/CMakeLists.txt:21-35](), [wasm/vad-asr/app-vad-asr.js:72-135](), [wasm/tts/sherpa-onnx-tts.js:11-33](), [wasm/tts/sherpa-onnx-wasm-main-tts.cc:16-30](), [wasm/kws/sherpa-onnx-kws.js:173-238](), [nodejs-examples/README.md:26-103]()

---

# Page: HarmonyOS Integration

# HarmonyOS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/har.yaml](.github/workflows/har.yaml)
- [harmony-os/README.md](harmony-os/README.md)
- [harmony-os/SherpaOnnxHar/README.md](harmony-os/SherpaOnnxHar/README.md)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/BuildProfile.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/BuildProfile.ets)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/README.md](harmony-os/SherpaOnnxHar/sherpa_onnx/README.md)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/oh-package.json5](harmony-os/SherpaOnnxHar/sherpa_onnx/oh-package.json5)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/audio-tagging.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/audio-tagging.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/keyword-spotting.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/keyword-spotting.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/macros.h](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/macros.h)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-asr.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-asr.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-speaker-diarization.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-speaker-diarization.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/offline-punctuation.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/offline-punctuation.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/offline-source-separation.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/offline-source-separation.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/online-punctuation.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/online-punctuation.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/resampler.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/resampler.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speaker-identification.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speaker-identification.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speech-denoiser.h](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speech-denoiser.h)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/spoken-language-identification.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/spoken-language-identification.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/streaming-asr.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/streaming-asr.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/vad.cc](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/vad.cc)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingAsr.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingAsr.ets)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingSpeakerDiarization.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingSpeakerDiarization.ets)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingTts.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingTts.ets)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/SpeakerIdentification.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/SpeakerIdentification.ets)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/StreamingAsr.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/StreamingAsr.ets)
- [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/Vad.ets](harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/Vad.ets)
- [harmony-os/SherpaOnnxStreamingAsr/entry/src/main/resources/base/element/string.json](harmony-os/SherpaOnnxStreamingAsr/entry/src/main/resources/base/element/string.json)
- [harmony-os/SherpaOnnxStreamingAsr/entry/src/main/resources/en_US/element/string.json](harmony-os/SherpaOnnxStreamingAsr/entry/src/main/resources/en_US/element/string.json)
- [harmony-os/SherpaOnnxTts/README.md](harmony-os/SherpaOnnxTts/README.md)
- [harmony-os/SherpaOnnxTts/entry/src/main/ets/pages/Index.ets](harmony-os/SherpaOnnxTts/entry/src/main/ets/pages/Index.ets)
- [harmony-os/SherpaOnnxTts/entry/src/main/ets/workers/NonStreamingTtsWorker.ets](harmony-os/SherpaOnnxTts/entry/src/main/ets/workers/NonStreamingTtsWorker.ets)
- [harmony-os/SherpaOnnxVadAsr/README.md](harmony-os/SherpaOnnxVadAsr/README.md)
- [harmony-os/SherpaOnnxVadAsr/entry/README.md](harmony-os/SherpaOnnxVadAsr/entry/README.md)
- [harmony-os/SherpaOnnxVadAsr/entry/oh-package.json5](harmony-os/SherpaOnnxVadAsr/entry/oh-package.json5)

</details>



The HarmonyOS integration for `sherpa-onnx` provides a native runtime experience for ArkTS and eTS applications through a high-performance HarmonyOS Ability Resources (HAR) package [harmony-os/SherpaOnnxHar/sherpa_onnx/README.md:1-12](). It enables on-device speech recognition (ASR), text-to-speech (TTS), voice activity detection (VAD), speaker identification, keyword spotting (KWS), and speaker diarization entirely offline using the ONNX Runtime engine [harmony-os/SherpaOnnxHar/sherpa_onnx/README.md:3-7](), [harmony-os/SherpaOnnxHar/sherpa_onnx/oh-package.json5:3-4]().

## HAR Package Architecture

The integration centers around the `sherpa_onnx` HAR package (version `2.0.1`), which acts as a bridge between the ArkTS application layer and the native C++ core library (`libsherpa_onnx.so`) via Node-API (NAPI) [harmony-os/SherpaOnnxHar/sherpa_onnx/oh-package.json5:3-12](), [harmony-os/SherpaOnnxHar/sherpa_onnx/BuildProfile.ets:4](). The package exposes modular components through its main entry point (`Index.ets`).

### Data Flow and Component Bridge

**HarmonyOS Integration Code Entity Architecture**
```mermaid
graph TD
    subgraph "ArkTS_Application_Space"
        AppEntry["Index.ets"] --> WorkerThread["NonStreamingTtsWorker.ets"]
        AppEntry -- "imports" --> IndexEts["Index.ets"]
        WorkerThread -- "uses" --> IndexEts
    end

    subgraph "SherpaOnnx_HAR_Components"
        IndexEts -- "exports" --> OfflineTtsClass["OfflineTts (NonStreamingTts.ets)"]
        IndexEts -- "exports" --> OnlineRecognizerClass["OnlineRecognizer (StreamingAsr.ets)"]
        IndexEts -- "exports" --> VadClass["Vad (Vad.ets)"]
        IndexEts -- "exports" --> SpeakerEmbeddingExtractorClass["SpeakerEmbeddingExtractor (SpeakerIdentification.ets)"]
    end

    subgraph "NAPI_Bridge_Space"
        OfflineTtsClass -- "invokes" --> LibSherpaOnnxSo["libsherpa_onnx.so"]
        OnlineRecognizerClass -- "invokes" --> LibSherpaOnnxSo
        VadClass -- "invokes" --> LibSherpaOnnxSo
        SpeakerEmbeddingExtractorClass -- "invokes" --> LibSherpaOnnxSo
        
        subgraph "Native_Functions"
            LibSherpaOnnxSo --> CreateOfflineTts["createOfflineTts (non-streaming-tts.cc)"]
            LibSherpaOnnxSo --> CreateOnlineRecognizer["createOnlineRecognizer (streaming-asr.cc)"]
            LibSherpaOnnxSo --> CreateSpeakerEmbeddingExtractor["createSpeakerEmbeddingExtractor (speaker-identification.cc)"]
        end
    end

    subgraph "Core_Engine"
        CreateOfflineTts --> SherpaOnnxCAPI["c-api.h"]
        CreateOnlineRecognizer --> SherpaOnnxCAPI
        CreateSpeakerEmbeddingExtractor --> SherpaOnnxCAPI
        SherpaOnnxCAPI --> CPPCoreEngine["SherpaOnnx Core Engine"]
    end
```
Sources: [harmony-os/SherpaOnnxHar/sherpa_onnx/oh-package.json5:3-12](), [harmony-os/SherpaOnnxHar/sherpa_onnx/BuildProfile.ets:4](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:1-15](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/streaming-asr.cc:1-15]()

## Key Components and Wrappers

The HAR package provides object-oriented ArkTS wrappers encapsulating native opaque handles.

### Text-to-Speech (TTS)
The `OfflineTts` class manages speech synthesis, offering synchronous and asynchronous generation pipelines [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingTts.ets:173-188](). It supports backends like VITS, Matcha, Kokoro, Kitten, ZipVoice, PocketTTS, and Supertonic [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:17-78](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingTts.ets:12-113]().
*   **Initialization**: `createOfflineTts(config, mgr)` accepts an `OfflineTtsConfig` object and an optional native resource manager (`mgr`) for reading rawfiles [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingTts.ets:181-188]().
*   **Execution**: Methods like `generate(input)` and `generateAsync(input)` return a `TtsOutput` structure containing PCM `Float32Array` samples [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingTts.ets:123-126]().

### Automatic Speech Recognition (ASR)
*   **Streaming ASR**: Implemented via `OnlineRecognizer` and `OnlineStream`, handling incremental audio frames [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/streaming-asr.cc:1-159]().
*   **Non-Streaming ASR**: Implemented via `OfflineRecognizer` and `OfflineStream`, processing complete audio files using backends like Transducer, Paraformer, Zipformer CTC, and Qwen3-ASR [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-asr.cc:18-183]().

### Voice Activity Detection (VAD) and Utilities
The VAD subsystem wraps Silero and Ten VAD models, pairing with `CircularBuffer` (`vad.cc`) to manage streaming audio frames and extract speech segments [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/vad.cc:15-158]().

### Speaker Processing and Keyword Spotting
*   **Speaker Identification**: `SpeakerEmbeddingExtractor` computes embedding vectors via `CreateSpeakerEmbeddingExtractorWrapper` in `speaker-identification.cc` [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speaker-identification.cc:14-102]().
*   **Source Separation**: `OfflineSourceSeparation` wraps Spleeter and UVR models (`offline-source-separation.cc`) [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/offline-source-separation.cc:23-66]().

**Core Component Class Relationship to Native Functions**
```mermaid
classDiagram
    class OfflineTts {
        +OfflineTtsConfig config
        +number numSpeakers
        +number sampleRate
        +generate(input: TtsInput) TtsOutput
        +generateAsync(input: TtsInput) Promise<TtsOutput>
    }
    class Vad {
        +acceptWaveform(samples: Float32Array) void
        +isDetected() boolean
        +front() SpeechSegment
    }
    class OfflineRecognizer {
        +createStream() OfflineStream
        +decodeOfflineStream(stream: OfflineStream) void
    }
    class SpeakerEmbeddingExtractor {
        +computeEmbedding(stream: object) Float32Array
    }
    class OfflineSourceSeparation {
        +getOutputSampleRate() number
        +getNumberOfStems() number
    }

    OfflineTts ..> "createOfflineTts (non-streaming-tts.cc)" : "calls native"
    Vad ..> "createVoiceActivityDetector (vad.cc)" : "calls native"
    OfflineRecognizer ..> "createOfflineRecognizer (non-streaming-asr.cc)" : "calls native"
    SpeakerEmbeddingExtractor ..> "createSpeakerEmbeddingExtractor (speaker-identification.cc)" : "calls native"
    OfflineSourceSeparation ..> "createOfflineSourceSeparation (offline-source-separation.cc)" : "calls native"
```
Sources: [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speaker-identification.cc:14-102](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/vad.cc:15-42](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/offline-source-separation.cc:76-143](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/ets/components/NonStreamingTts.ets:173-188]()

## C++ NAPI Bridge Implementation

The native layer (`libsherpa_onnx.so`) translates Node-API calls into operations on the `sherpa-onnx` C API (`c-api.h`) [harmony-os/SherpaOnnxHar/sherpa_onnx/oh-package.json5:10-12](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speaker-identification.cc:11]().

| ArkTS Interface Function | Native C++ Implementation Module | Role |
| :--- | :--- | :--- |
| `createOfflineTts` | `non-streaming-tts.cc` | Parses `OfflineTtsConfig` structures across VITS, Matcha, Kokoro, Kitten, ZipVoice, Pocket, and Supertonic backends [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/non-streaming-tts.cc:17-78]() |
| `speakerEmbeddingExtractorComputeEmbedding` | `speaker-identification.cc` | Extracts speaker embedding features from input audio streams [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speaker-identification.cc:206-221]() |
| `createCircularBuffer` | `vad.cc` | Initializes circular buffers for VAD audio stream management [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/vad.cc:15-42]() |
| `createOfflineSourceSeparation` | `offline-source-separation.cc` | Initializes Spleeter/UVR source separation models [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/offline-source-separation.cc:76-143]() |

When executing on HarmonyOS (`__OHOS__`), functions accepting model assets utilize native resource manager APIs (`OH_ResourceManager_InitNativeResourceManager`) to read model weights directly from package rawfiles [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speaker-identification.cc:73-87]().

Sources: [harmony-os/SherpaOnnxHar/sherpa_onnx/oh-package.json5:10-12](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/speaker-identification.cc:73-87](), [harmony-os/SherpaOnnxHar/sherpa_onnx/src/main/cpp/offline-source-separation.cc:76-143]()

## Integration and Deployment

### Installation via OHPM
Projects include the HAR package by listing it in their `oh-package.json5` configuration [harmony-os/SherpaOnnxVadAsr/entry/oh-package.json5:8-11]():
```json5
"dependencies": {
  "sherpa_onnx": "2.0.1"
}
```
The package version `2.0.1` is maintained across build profiles and manifests [harmony-os/SherpaOnnxHar/sherpa_onnx/BuildProfile.ets:4](), [harmony-os/SherpaOnnxVadAsr/entry/oh-package.json5:10]().

### Application Examples and Sandbox Copying
HarmonyOS sample applications (`SherpaOnnxStreamingAsr`, `SherpaOnnxVadAsr`, `SherpaOnnxTts`, `SherpaOnnxSpeakerDiarization`, `SherpaOnnxSpeakerIdentification`) demonstrate end-to-end usage [harmony-os/SherpaOnnxHar/sherpa_onnx/README.md:36-40](). 

Because model weights packaged in rawfiles must be accessible via standard file paths by ONNX Runtime, background workers and startup routines copy assets from the application rawfile manager into the application sandbox storage directory (`context.getApplicationContext().filesDir`) prior to engine initialization [harmony-os/SherpaOnnxVadAsr/entry/README.md:1-7](), [harmony-os/SherpaOnnxTts/entry/src/main/ets/workers/NonStreamingTtsWorker.ets:32-70]().

Sources: [harmony-os/SherpaOnnxHar/sherpa_onnx/README.md:36-40](), [harmony-os/SherpaOnnxVadAsr/entry/oh-package.json5:8-11](), [harmony-os/SherpaOnnxHar/sherpa_onnx/BuildProfile.ets:4](), [harmony-os/SherpaOnnxVadAsr/entry/README.md:1-7]()

---

# Page: Windows MFC and Tauri Desktop Applications

# Windows MFC and Tauri Desktop Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-ios-no-tts.sh](build-ios-no-tts.sh)
- [build-ios.sh](build-ios.sh)
- [c-api-examples/Makefile](c-api-examples/Makefile)
- [cmake/sherpa-onnx-static.pc.in](cmake/sherpa-onnx-static.pc.in)
- [go-api-examples/streaming-decode-files/run-paraformer.sh](go-api-examples/streaming-decode-files/run-paraformer.sh)
- [go-api-examples/streaming-decode-files/run-transducer.sh](go-api-examples/streaming-decode-files/run-transducer.sh)
- [mfc-examples/NonStreamingSpeechRecognition/NonStreamingSpeechRecognitionDlg.cpp](mfc-examples/NonStreamingSpeechRecognition/NonStreamingSpeechRecognitionDlg.cpp)
- [mfc-examples/NonStreamingSpeechRecognition/NonStreamingSpeechRecognitionDlg.h](mfc-examples/NonStreamingSpeechRecognition/NonStreamingSpeechRecognitionDlg.h)
- [mfc-examples/NonStreamingSpeechRecognition/sherpa-onnx-deps.props](mfc-examples/NonStreamingSpeechRecognition/sherpa-onnx-deps.props)
- [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeech.rc](mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeech.rc)
- [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.cpp](mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.cpp)
- [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.h](mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.h)
- [mfc-examples/NonStreamingTextToSpeech/Resource.h](mfc-examples/NonStreamingTextToSpeech/Resource.h)
- [mfc-examples/NonStreamingTextToSpeech/sherpa-onnx-deps.props](mfc-examples/NonStreamingTextToSpeech/sherpa-onnx-deps.props)
- [mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props](mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props)

</details>



This page details the integration of `sherpa-onnx` into native Windows environments via Microsoft Foundation Class (MFC) applications built with Visual Studio, as well as cross-platform desktop applications built using the Tauri v2 framework. These integrations demonstrate how high-performance C++ and Rust cores interact with graphical user interfaces using static library linking [mfc-examples/README.md:1-13]().

---

## Windows MFC Applications

The MFC examples provide a traditional Windows GUI implementation for speech recognition and text-to-speech tasks. They link directly against the `sherpa-onnx` static libraries and external dependencies specified in MSBuild property sheets [mfc-examples/README.md:1-13](), [mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props:8-35]().

### Available MFC Examples

| Directory | Task | Description |
|---------|------|-------------|
| `NonStreamingSpeechRecognition` | Offline ASR | Transcribes recorded audio files [mfc-examples/README.md:8](). |
| `StreamingSpeechRecognition` | Online ASR | Real-time microphone input streaming transcription [mfc-examples/README.md:9](). |
| `NonStreamingTextToSpeech` | TTS | Converts text inputs to speech audio using PortAudio [mfc-examples/README.md:10](). |

Sources: [mfc-examples/README.md:6-10]()

### Natural Language Space to Code Entity Space: MFC Tasks

```mermaid
graph TD
    subgraph Natural_Language_Space
        NL1["Real-time Streaming ASR"]
        NL2["Offline File/Speech ASR"]
        NL3["Non-streaming Text-to-Speech"]
    end

    subgraph Code_Entity_Space
        CE1["CStreamingSpeechRecognitionDlg"]
        CE2["CNonStreamingSpeechRecognitionDlg"]
        CE3["CNonStreamingTextToSpeechDlg"]
        API1["SherpaOnnxCreateOnlineRecognizer"]
        API2["SherpaOnnxCreateOfflineRecognizer"]
        API3["SherpaOnnxCreateOfflineTts"]

        NL1 --> CE1
        NL2 --> CE2
        NL3 --> CE3
        CE1 --> API1
        CE2 --> API2
        CE3 --> API3
    end
```
Sources: [mfc-examples/README.md:6-10](), [mfc-examples/StreamingSpeechRecognition/StreamingSpeechRecognitionDlg.cpp:41-52](), [mfc-examples/NonStreamingSpeechRecognition/NonStreamingSpeechRecognitionDlg.cpp:106-117](), [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.h:21-26]()

### Implementation Detail: Streaming ASR
The streaming speech recognition dialog `CStreamingSpeechRecognitionDlg` manages a background thread (`RecognizerThread`) to perform decoding without blocking the UI thread [mfc-examples/StreamingSpeechRecognition/StreamingSpeechRecognitionDlg.cpp:188-191]().

1. **Initialization**: PortAudio initializes via `Pa_Initialize()` [mfc-examples/StreamingSpeechRecognition/StreamingSpeechRecognitionDlg.cpp:23-28]().
2. **Audio Callback**: `RecordCallback` accepts incoming microphone PCM frames and passes them to the online stream via `SherpaOnnxOnlineStreamAcceptWaveform` [mfc-examples/StreamingSpeechRecognition/StreamingSpeechRecognitionDlg.cpp:116-128]().
3. **Decoding Loop**: `RecognizerThread` evaluates stream readiness, triggers `SherpaOnnxDecodeOnlineStream`, and pulls hypotheses using `SherpaOnnxGetOnlineStreamResult`.

Sources: [mfc-examples/StreamingSpeechRecognition/StreamingSpeechRecognitionDlg.cpp:23-191]()

### Implementation Detail: Text-to-Speech (TTS)
`CNonStreamingTextToSpeechDlg` implements a thread-safe producer-consumer queue to bridge asynchronous audio generation with PortAudio streaming [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.cpp:23-142]().

1. **Audio Generation Callback**: `AudioGeneratedCallback` receives generated float chunks from the `sherpa-onnx` TTS engine and pushes them into `g_buffer` [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.cpp:60-73]().
2. **PortAudio Playback**: `PlayCallback` consumes blocks from `g_buffer`, writing data directly to the active audio output stream [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.cpp:81-142]().
3. **Synchronization**: A condition variable `g_cv` coordinates worker completion states with the UI execution flow [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.cpp:41-43, 144]().

Sources: [mfc-examples/NonStreamingTextToSpeech/NonStreamingTextToSpeechDlg.cpp:23-142]()

### Building MFC Projects
Building requires Visual Studio 2022 and CMake configured with static linking (`-DBUILD_SHARED_LIBS=OFF`) [mfc-examples/README.md:12-35](). MSBuild property sheets (`sherpa-onnx-deps.props`) define the required library targets (`sherpa-onnx-core.lib`, `sherpa-onnx-c-api.lib`, `onnxruntime.lib`, etc.) and include paths [mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props:8-33]().

```bash
cmake -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DCMAKE_INSTALL_PREFIX=./install ..
cmake --build . --config Release --target install
msbuild ./mfc-examples.sln /property:Configuration=Release /property:Platform=x64
```
Sources: [mfc-examples/README.md:21-45](), [mfc-examples/StreamingSpeechRecognition/sherpa-onnx-deps.props:8-35]()

---

## Tauri Desktop Applications

Tauri v2 applications combine a secure Rust core with web-technology frontends. The repository contains examples targeting VAD-assisted offline ASR pipelines [tauri-examples/non-streaming-speech-recognition-from-file/src-tauri/Cargo.toml:1-17]().

### System Architecture: File-based ASR Data Flow

```mermaid
graph TD
    subgraph Frontend_JS
        A["main.js::selectBtn"] -- "click" --> B["invoke('recognize_file')"]
        L["main.js::player"] -- "convertFileSrc" --> M["Audio Playback"]
    end

    subgraph Backend_Rust
        C["lib.rs::recognize_file"] --> D["lib.rs::open_audio_file"]
        D --> E["symphonia::decode"]
        E --> F["lib.rs::recognize_segment"]
        F --> G["sherpa_onnx::OfflineRecognizer"]
        H["AppState::segments"]
    end

    H -.-> B
    B --> C
```
Sources: [tauri-examples/non-streaming-speech-recognition-from-file/src/main.js:45-129](), [tauri-examples/non-streaming-speech-recognition-from-file/src-tauri/src/lib.rs:83-214]()

### Key Components

* **Symphonia Decoder**: The `symphonia` crate processes multi-format audio files (MP3, AAC, FLAC, WAV) entirely in safe Rust, eliminating platform-specific codec dependencies [tauri-examples/non-streaming-speech-recognition-from-file/src-tauri/Cargo.toml:26-39]().
* **Voice Activity Detection (VAD)**: Long audio inputs are segmented via VAD before hitting the `OfflineRecognizer`, optimizing memory overhead and transcription speed.
* **Model Management**: The backend configuration registry maps high-level model names to concrete ONNX file paths and options [scripts/tauri/generate-vad-asr.py:27-112]().

Sources: [tauri-examples/non-streaming-speech-recognition-from-file/src-tauri/Cargo.toml:26-39](), [scripts/tauri/generate-vad-asr.py:27-112]()

### Natural Language Space to Code Entity Space: Tauri Models

```mermaid
graph LR
    subgraph Natural_Language_Space
        M1["Chinese_English_Paraformer"]
        M2["Whisper_Tiny_English"]
        M3["Zipformer_Multi"]
        M4["Nemo_CTC_English"]
    end

    subgraph Code_Entity_Space
        C1["ModelModelTypeParaformer"]
        C2["ModelModelTypeWhisper"]
        C3["ModelNameIcefallAsrMultidataset"]
        C4["ModelNameSherpaOnnxNemoCtcEn"]
        R["model_registry.rs::get_model_config()"]

        M1 --> C1
        M2 --> C2
        M3 --> C3
        M4 --> C4
        C1 --> R
        C2 --> R
        C3 --> R
        C4 --> R
    end
```
Sources: [scripts/tauri/generate-vad-asr.py:53-112](), [tauri-examples/non-streaming-speech-recognition-from-file/src-tauri/src/model_registry.rs:17-36]()

### Build Infrastructure and CI/CD
Tauri application builds are automated across Linux, macOS, and Windows via GitHub Actions workflow matrix shards [.github/workflows/tauri-vad-asr.yaml:18-25]().

1. **CLI Setup**: Installs `tauri-cli` via Cargo [.github/workflows/tauri-vad-asr.yaml:43-46]().
2. **Script Generation**: Python scripts dynamically instantiate model definitions and build scripts [scripts/tauri/generate-vad-asr.py:8-16](), [.github/workflows/tauri-vad-asr.yaml:48-54]().
3. **Compilation & Packaging**: Executes Tauri bundler pipelines to generate distribution binaries [.github/workflows/tauri-vad-asr.yaml:56-74]().
4. **Artifact Distribution**: Publishes built packages directly to Hugging Face repositories [.github/workflows/tauri-vad-asr.yaml:83-123]().

Sources: [.github/workflows/tauri-vad-asr.yaml:18-123](), [scripts/tauri/generate-vad-asr.py:7-17]()

---

# Page: FFmpeg Integration

# FFmpeg Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [c-api-examples/run.sh](c-api-examples/run.sh)
- [ffmpeg-examples/Makefile](ffmpeg-examples/Makefile)
- [ffmpeg-examples/run.sh](ffmpeg-examples/run.sh)
- [ffmpeg-examples/sherpa-onnx-ffmpeg.c](ffmpeg-examples/sherpa-onnx-ffmpeg.c)
- [sherpa-onnx/csrc/alsa.cc](sherpa-onnx/csrc/alsa.cc)
- [sherpa-onnx/csrc/alsa.h](sherpa-onnx/csrc/alsa.h)
- [sherpa-onnx/csrc/display.h](sherpa-onnx/csrc/display.h)
- [sherpa-onnx/csrc/microphone.cc](sherpa-onnx/csrc/microphone.cc)
- [sherpa-onnx/csrc/microphone.h](sherpa-onnx/csrc/microphone.h)
- [sherpa-onnx/csrc/resample.h](sherpa-onnx/csrc/resample.h)
- [sherpa-onnx/csrc/sherpa-onnx-alsa.cc](sherpa-onnx/csrc/sherpa-onnx-alsa.cc)
- [sherpa-onnx/csrc/sherpa-onnx-microphone.cc](sherpa-onnx/csrc/sherpa-onnx-microphone.cc)

</details>



The FFmpeg integration in `sherpa-onnx` provides a robust mechanism for processing audio from a vast array of sources beyond simple WAVE files. By leveraging FFmpeg's extensive codec and protocol support, `sherpa-onnx` can perform speech recognition (ASR) on diverse formats including MP3, FLAC, and OGG, as well as live network streams such as RTMP, HLS, and RTSP `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:1-40]()`. This integration is implemented using the stable C API (`[sherpa-onnx/c-api/c-api.h]()`) to ensure cross-language compatibility and optimal performance.

## Implementation Overview

The integration resides primarily in the `ffmpeg-examples/` directory `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:1-40]()`. It uses FFmpeg libraries (`libavcodec`, `libavformat`, `libavutil`, and `libavfilter`) to demux, decode, and filter incoming audio into the exact format required by the `sherpa-onnx` C API (typically 16 kHz mono PCM) `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:42-53]()`.

### Data Flow

The following diagram illustrates how audio data flows from an external source through FFmpeg into the `sherpa-onnx` recognition engine.

**FFmpeg to sherpa-onnx Data Pipeline**

```mermaid
graph TD
    subgraph ExternalSource
        A["NetworkURLOrFileOrStream"] -- "Input" --> B["avformat_open_input"]
    end

    subgraph FFmpegDecodingAndFiltering
        B -- "DemuxedPackets" --> C["avcodec_send_packet"]
        C -- "DecodedFrames" --> D["avcodec_receive_frame"]
        D -- "RawAudioFrame" --> E["av_buffersrc_add_frame_flags"]
        E -- "FilteredFrame" --> F["av_buffersink_get_frame"]
        F -- "ResampledPCM16kHzMono" --> G["floatSamples"]
    end

    subgraph SherpaOnnxCApi
        G -- "AcceptWaveform" --> H["SherpaOnnxOnlineStreamAcceptWaveform"]
        H -- "Ready" --> I{"SherpaOnnxIsOnlineStreamReady"}
        I -- "Yes" --> J["SherpaOnnxDecodeOnlineStream"]
        J -- "Result" --> K["SherpaOnnxGetOnlineStreamResult"]
        K -- "Endpoint" --> L{"SherpaOnnxOnlineStreamIsEndpoint"}
        L -- "Yes" --> M["SherpaOnnxOnlineStreamReset"]
        L -- "No" --> J
    end

    subgraph Output
        K --> N["TranscribedText"]
    end
```

Sources: `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:62-98]()`, `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:100-192]()`

---

## Key Components and Functions

The integration maps FFmpeg's frame-based decoding workflow to `sherpa-onnx`'s stream-based processing via the C API `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:42-192]()`.

### FFmpeg Decoding and Filtering Logic
The core logic implemented in `ffmpeg-examples/sherpa-onnx-ffmpeg.c` follows standard FFmpeg decoding pipelines augmented with a filter graph:
1. **Input Initialization**: `avformat_open_input()` opens the input resource, and `av_find_best_stream()` identifies the primary audio track `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:62-83]()`.
2. **Codec Setup**: `avcodec_alloc_context3()` and `avcodec_open2()` configure the underlying decoder matching the audio codec parameters `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:86-95]()`.
3. **Filter Graph Configuration**: A filter description string (`aresample=16000,aformat=sample_fmts=s16:channel_layouts=mono`) normalizes input sample rates and channel layouts to 16 kHz mono signed 16-bit PCM `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:52-53]()`.
4. **Buffer Extraction**: Filtered frames are extracted from the sink via `av_buffersink_get_frame()` and converted to floating-point buffers for consumption by `sherpa-onnx` `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:100-192]()`.

Sources: `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:52-53]()`, `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:62-95]()`, `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:100-192]()`

### C API Integration Table
The integration relies on specific C API types and functions declared in `[sherpa-onnx/c-api/c-api.h]()`:

| Code Entity | Role |
| :--- | :--- |
| `SherpaOnnxOnlineRecognizerConfig` | Configuration structure for setting model paths, thread counts, and decoding configurations. |
| `SherpaOnnxCreateOnlineRecognizer` | Instantiates the opaque recognizer handle from configuration. |
| `SherpaOnnxCreateOnlineStream` | Allocates a streaming inference session handle. |
| `SherpaOnnxOnlineStreamAcceptWaveform` | Pushes raw PCM audio samples into the recognition stream. |
| `SherpaOnnxIsOnlineStreamReady` | Verifies whether the stream has accumulated enough features for neural network evaluation. |
| `SherpaOnnxDecodeOnlineStream` | Executes streaming inference steps. |
| `SherpaOnnxGetOnlineStreamResult` | Extracts current partial or final transcription results. |
| `SherpaOnnxOnlineStreamIsEndpoint` | Evaluates if an endpoint (silence / pause boundary) has been reached. |
| `SherpaOnnxOnlineStreamReset` | Resets stream states after an endpoint to prepare for subsequent utterances. |

Sources: `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:4-8]()`

---

## Code Entity Mapping

This diagram bridges FFmpeg decoding structures to `sherpa-onnx` C API handles within the example execution context, associating system concepts with exact code identifiers.

**FFmpeg to C API Entity Association**

```mermaid
classDiagram
    direction LR
    class AVFormatContext {
        +AVStream** streams
        +avformat_open_input()
        +avformat_find_stream_info()
    }
    class AVCodecContext {
        +int sample_rate
        +AVChannelLayout ch_layout
        +avcodec_open2()
    }
    class AVFilterGraph {
        +AVFilterContext* buffersrc_ctx
        +AVFilterContext* buffersink_ctx
        +avfilter_graph_alloc()
    }
    class SherpaOnnxOnlineRecognizer {
        +unique_ptr~sherpa_onnx::OnlineRecognizer~ impl
        +SherpaOnnxCreateOnlineRecognizer()
        +SherpaOnnxDecodeOnlineStream()
    }
    class SherpaOnnxOnlineStream {
        +unique_ptr~sherpa_onnx::OnlineStream~ impl
        +SherpaOnnxCreateOnlineStream()
        +SherpaOnnxOnlineStreamAcceptWaveform()
        +SherpaOnnxGetOnlineStreamResult()
    }

    AVFormatContext --> AVCodecContext : "av_find_best_stream()"
    AVCodecContext --> AVFilterGraph : "av_buffersrc_add_frame_flags()"
    AVFilterGraph --> SherpaOnnxOnlineStream : "av_buffersink_get_frame() -> AcceptWaveform()"
    SherpaOnnxOnlineRecognizer --> SherpaOnnxOnlineStream : "Decodes stream state"
```

Sources: `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:55-98]()`, `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:100-192]()`

---

## Usage and Capabilities

Because the FFmpeg-based example uses the streaming `OnlineRecognizer` interface, it supports both bounded files and unbounded live protocols.

### Supported Inputs
- **Local Media Files**: `.mp3`, `.m4a`, `.flac`, `.ogg`, `.wav`, etc. `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:62-68]()`
- **Live Streams**: `rtmp://`, `rtsp://`, and HLS (`http://.../playlist.m3u8`) URLs `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:62-68]()`

### Building and Running
Building requires FFmpeg development headers linked against `libsherpa-onnx-c-api` `[ffmpeg-examples/Makefile:1-35]()`. Below is an example invocation for executing the compiled binary:

```bash
# Building the integration example
cd ffmpeg-examples
make

# Running speech recognition on an MP3 file or network stream
./sherpa-onnx-ffmpeg \
  tokens.txt \
  encoder.onnx \
  decoder.onnx \
  joiner.onnx \
  "https://example.com/audio.mp3" \
  2 \
  greedy_search
```

Sources: `[ffmpeg-examples/Makefile:1-50]()`, `[ffmpeg-examples/sherpa-onnx-ffmpeg.c:62-98]()`

---

# Page: Build System and CI/CD

# Build System and CI/CD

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
- [new-release.sh](new-release.sh)
- [nodejs-addon-examples/package.json](nodejs-addon-examples/package.json)
- [sherpa-onnx/csrc/CMakeLists.txt](sherpa-onnx/csrc/CMakeLists.txt)

</details>



This page provides an overview of the build infrastructure, dependency management, cross-compilation toolchains, CI/CD pipelines, and release automation for `sherpa-onnx`. The build system supports a wide range of platforms—from high-performance Linux and Windows servers with GPU/NPU acceleration to mobile devices (Android, iOS, HarmonyOS) and embedded platforms (ARM, RISC-V).

---

## Build Infrastructure Overview

The project build system is orchestrated by a root `CMakeLists.txt` that manages feature toggles, compiler policies, and output targets. Version management and artifact synchronization across language wrappers and packaging manifests are automated via release scripts [new-release.sh:1-95](). Version `2.0.1` is defined centrally in the root configuration [CMakeLists.txt:38-38]().

### Key Build Components

| Component | Role | File Reference |
| :--- | :--- | :--- |
| **CMake Core** | Defines project version (`2.0.1`), policies, and binary output directories. | [CMakeLists.txt:5-39](), [CMakeLists.txt:142-145]() |
| **Dependency Manager** | Uses `FetchContent` and external management to fetch libraries such as `onnxruntime`. | [CMakeLists.txt:1-46](), [CHANGELOG.md:1-24]() |
| **Feature Flags** | Toggles for TTS, ASR, GPU, JNI, WebAssembly, and NPU hardware extensions (RKNN, Axera, QNN, Ascend, SpacemiT). | [CMakeLists.txt:55-90]() |
| **Output Directories** | Standardizes binary, library, and header output paths under `${CMAKE_BINARY_DIR}`. | [CMakeLists.txt:142-145]() |

### Code-to-System Mapping: Configuration and Code Entities

The following diagram associates natural language build configuration concepts with concrete code entities in the build system.

Title: Build Configuration Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Project Version Configuration"]
        B["Windows CRT Linkage Control"]
        C["Hardware Acceleration Flags"]
    end

    subgraph "Code_Entity_Space"
        A -->|"SHERPA_ONNX_VERSION"| D["CMakeLists.txt:38"]
        A -->|"Version sync automation"| E["new-release.sh:7-15"]
        B -->|"SHERPA_ONNX_USE_STATIC_CRT"| F["CMakeLists.txt:95"]
        B -->|"CMAKE_MSVC_RUNTIME_LIBRARY"| G["CMakeLists.txt:112-140"]
        C -->|"SHERPA_ONNX_ENABLE_GPU"| H["CMakeLists.txt:63"]
        C -->|"SHERPA_ONNX_ENABLE_RKNN"| I["CMakeLists.txt:84"]
    end
```
Sources: [CMakeLists.txt:38](), [CMakeLists.txt:63-95](), [CMakeLists.txt:112-140](), [new-release.sh:7-15]()

---

## CMake Build System and Dependencies

The project relies on a modular CMake configuration to incorporate complex dependencies like `onnxruntime`, `kaldi-native-fbank`, `kaldi-decoder`, `piper-phonemize`, and `espeak-ng`. 

*   **Dependency Management:** External libraries are managed via `FetchContent` or linked via pre-installed paths [CMakeLists.txt:1-46](), [CMakeLists.txt:81-81](). Special build hooks support NPUs like RKNN, Axera, Ascend, SpacemiT, and Qualcomm QNN [CMakeLists.txt:84-89]().
*   **Windows CRT Configuration:** MSVC runtime linking is controlled explicitly using `SHERPA_ONNX_USE_STATIC_CRT`, which configures `CMAKE_MSVC_RUNTIME_LIBRARY` for static (`/MT`/`/MTd`) or dynamic (`/MD`/`/MDd`) linking [CMakeLists.txt:95-140]().
*   **Linking Modes:** Supports static libraries as well as `BUILD_SHARED_LIBS` for dynamic libraries, alongside Linux-specific static `libstdc++` bundling [CMakeLists.txt:58-80]().

For details, see [CMake Build System and Dependencies](#5.1).

Sources: [CMakeLists.txt:1-140](), [CHANGELOG.md:1-24]()

---

## Multi-Platform CI/CD and Cross-Compilation

`sherpa-onnx` employs GitHub Actions to test and package libraries across diverse host and target platforms.

### CI Pipeline Flow and Release Automation

The following diagram connects release workflow operations to the specific files responsible for version synchronization and package definitions.

Title: Release Workflow and Package Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        J["Release Version Bump Automation"]
        K["Multi-Platform Flutter Plugins"]
        L["Android Package Configuration"]
    end

    subgraph "Code_Entity_Space"
        J -->|"sed version replacements"| M["new-release.sh:15-50"]
        K -->|"pubspec dependency locking"| N["flutter/sherpa_onnx/pubspec.yaml:28-64"]
        L -->|"versionName and versionCode"| O["new-release.sh:21-25"]
    end
```
Sources: [new-release.sh:15-50](), [flutter/sherpa_onnx/pubspec.yaml:28-64]()

### Supported CI Environments & Targets
*   **Linux:** x64, aarch64, armhf, RISC-V, and SpacemiT CPUs, with CUDA and OpenVINO acceleration pipelines [CMakeLists.txt:84-89](), [CHANGELOG.md:1-24]().
*   **Windows:** x64, x86, and ARM64 builds, including Python wheels and NuGet package generation [CHANGELOG.md:1-24]().
*   **macOS:** Universal binaries for `x86_64` and `arm64` [new-release.sh:40-47]().
*   **Mobile & Web:** Android AAR packages, iOS XCFrameworks, Flutter plugins, and WebAssembly deployments [flutter/sherpa_onnx/pubspec.yaml:28-64](), [flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec:25-27]().

For details, see [Multi-Platform CI/CD and Cross-Compilation](#5.2).

Sources: [CHANGELOG.md:1-24](), [flutter/sherpa_onnx/pubspec.yaml:28-64](), [new-release.sh:1-95]()

---

## Model Export and Packaging Scripts

The repository includes extensive packaging and export scripts to convert deep learning research models into optimized ONNX formats for deployment.

*   **Export Pipelines:** Automated scripts handle architectures such as Whisper, Piper/VITS, Matcha, Kokoro, Kitten, SenseVoice, Paraformer, NeMo, and Qwen3-ASR [CHANGELOG.md:1-24](), [new-release.sh:1-95]().
*   **Quantization and Metadata:** Includes utilities for INT8/FP16 quantization, metadata injection, and NPU compilation.
*   **Cross-Language Manifests:** Version synchronization scripts propagate updates across Dart/Flutter (`pubspec.yaml`), Node.js (`package.json`), and Maven/Gradle configurations [new-release.sh:1-95](), [flutter/sherpa_onnx/pubspec.yaml:28-64](), [nodejs-addon-examples/package.json:1-7]().

For details, see [Model Export and Packaging Scripts](#5.3).

Sources: [CHANGELOG.md:1-24](), [new-release.sh:1-95](), [flutter/sherpa_onnx/pubspec.yaml:28-64](), [nodejs-addon-examples/package.json:1-7]()

---

# Page: CMake Build System and Dependencies

# CMake Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/show-rust-binary-info.sh](.github/scripts/show-rust-binary-info.sh)
- [.github/scripts/test-rust-shared.sh](.github/scripts/test-rust-shared.sh)
- [.github/scripts/test-rust-static.sh](.github/scripts/test-rust-static.sh)
- [.github/workflows/export-pyannote-segmentation-to-onnx.yaml](.github/workflows/export-pyannote-segmentation-to-onnx.yaml)
- [.github/workflows/export-revai-segmentation-to-onnx.yaml](.github/workflows/export-revai-segmentation-to-onnx.yaml)
- [.github/workflows/pkg-config.yaml](.github/workflows/pkg-config.yaml)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [android/SherpaOnnxSpeakerDiarization/app/src/main/java/com/k2fsa/sherpa/onnx/speaker/diarization/SpeakerDiarizationObject.kt](android/SherpaOnnxSpeakerDiarization/app/src/main/java/com/k2fsa/sherpa/onnx/speaker/diarization/SpeakerDiarizationObject.kt)
- [build-macos.sh](build-macos.sh)
- [cmake/asio.cmake](cmake/asio.cmake)
- [cmake/download-all-deps.py](cmake/download-all-deps.py)
- [cmake/eigen.cmake](cmake/eigen.cmake)
- [cmake/googletest.cmake](cmake/googletest.cmake)
- [cmake/hclust-cpp.cmake](cmake/hclust-cpp.cmake)
- [cmake/json.cmake](cmake/json.cmake)
- [cmake/kaldi-decoder.cmake](cmake/kaldi-decoder.cmake)
- [cmake/kaldi-native-fbank.cmake](cmake/kaldi-native-fbank.cmake)
- [cmake/kaldifst.cmake](cmake/kaldifst.cmake)
- [cmake/onnxruntime-linux-aarch64.cmake](cmake/onnxruntime-linux-aarch64.cmake)
- [cmake/onnxruntime-linux-arm-static.cmake](cmake/onnxruntime-linux-arm-static.cmake)
- [cmake/onnxruntime-linux-arm.cmake](cmake/onnxruntime-linux-arm.cmake)
- [cmake/onnxruntime-linux-x86_64-gpu.cmake](cmake/onnxruntime-linux-x86_64-gpu.cmake)
- [cmake/onnxruntime-linux-x86_64-static.cmake](cmake/onnxruntime-linux-x86_64-static.cmake)
- [cmake/onnxruntime-linux-x86_64.cmake](cmake/onnxruntime-linux-x86_64.cmake)
- [cmake/onnxruntime-osx-arm64-static.cmake](cmake/onnxruntime-osx-arm64-static.cmake)
- [cmake/onnxruntime-osx-arm64.cmake](cmake/onnxruntime-osx-arm64.cmake)
- [cmake/onnxruntime-osx-universal-static.cmake](cmake/onnxruntime-osx-universal-static.cmake)
- [cmake/onnxruntime-osx-universal.cmake](cmake/onnxruntime-osx-universal.cmake)
- [cmake/onnxruntime-osx-x86_64-static.cmake](cmake/onnxruntime-osx-x86_64-static.cmake)
- [cmake/onnxruntime-osx-x86_64.cmake](cmake/onnxruntime-osx-x86_64.cmake)
- [cmake/onnxruntime-win-x64-gpu.cmake](cmake/onnxruntime-win-x64-gpu.cmake)
- [cmake/onnxruntime-win-x64-static.cmake](cmake/onnxruntime-win-x64-static.cmake)
- [cmake/onnxruntime-win-x64.cmake](cmake/onnxruntime-win-x64.cmake)
- [cmake/onnxruntime-win-x86-static.cmake](cmake/onnxruntime-win-x86-static.cmake)
- [cmake/onnxruntime-win-x86.cmake](cmake/onnxruntime-win-x86.cmake)
- [cmake/onnxruntime.cmake](cmake/onnxruntime.cmake)
- [cmake/openfst.cmake](cmake/openfst.cmake)
- [cmake/portaudio.cmake](cmake/portaudio.cmake)
- [cmake/pybind11.cmake](cmake/pybind11.cmake)
- [cmake/sherpa-onnx-static-no-tts.pc.in](cmake/sherpa-onnx-static-no-tts.pc.in)
- [cmake/simple-sentencepiece.cmake](cmake/simple-sentencepiece.cmake)
- [cmake/websocketpp.cmake](cmake/websocketpp.cmake)
- [cxx-api-examples/offline-speaker-diarization-cxx-api.cc](cxx-api-examples/offline-speaker-diarization-cxx-api.cc)
- [dart-api-examples/non-streaming-asr/pubspec.yaml](dart-api-examples/non-streaming-asr/pubspec.yaml)
- [dart-api-examples/speaker-diarization/bin/speaker-diarization.dart](dart-api-examples/speaker-diarization/bin/speaker-diarization.dart)
- [dart-api-examples/streaming-asr/pubspec.yaml](dart-api-examples/streaming-asr/pubspec.yaml)
- [dart-api-examples/tts/pubspec.yaml](dart-api-examples/tts/pubspec.yaml)
- [dart-api-examples/vad/pubspec.yaml](dart-api-examples/vad/pubspec.yaml)
- [flutter-examples/streaming_asr/pubspec.yaml](flutter-examples/streaming_asr/pubspec.yaml)
- [flutter-examples/tts/pubspec.yaml](flutter-examples/tts/pubspec.yaml)
- [flutter/sherpa_onnx/pubspec.yaml](flutter/sherpa_onnx/pubspec.yaml)
- [flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec](flutter/sherpa_onnx_ios/ios/sherpa_onnx_ios.podspec)
- [flutter/sherpa_onnx_macos/macos/sherpa_onnx_macos.podspec](flutter/sherpa_onnx_macos/macos/sherpa_onnx_macos.podspec)
- [nodejs-addon-examples/package.json](nodejs-addon-examples/package.json)
- [scripts/apk/generate-speaker-diarization-apk-script.py](scripts/apk/generate-speaker-diarization-apk-script.py)
- [scripts/pyannote/segmentation/.gitignore](scripts/pyannote/segmentation/.gitignore)
- [scripts/pyannote/segmentation/export-onnx.py](scripts/pyannote/segmentation/export-onnx.py)
- [scripts/pyannote/segmentation/notes.md](scripts/pyannote/segmentation/notes.md)
- [scripts/pyannote/segmentation/preprocess.sh](scripts/pyannote/segmentation/preprocess.sh)
- [scripts/pyannote/segmentation/run-revai.sh](scripts/pyannote/segmentation/run-revai.sh)
- [scripts/pyannote/segmentation/run.sh](scripts/pyannote/segmentation/run.sh)
- [scripts/pyannote/segmentation/show-onnx.py](scripts/pyannote/segmentation/show-onnx.py)
- [scripts/pyannote/segmentation/speaker-diarization-torch.py](scripts/pyannote/segmentation/speaker-diarization-torch.py)
- [scripts/pyannote/segmentation/vad-onnx.py](scripts/pyannote/segmentation/vad-onnx.py)
- [scripts/pyannote/segmentation/vad-torch.py](scripts/pyannote/segmentation/vad-torch.py)
- [sherpa-onnx/c-api/docs/speaker-diarization.dox](sherpa-onnx/c-api/docs/speaker-diarization.dox)
- [sherpa-onnx/csrc/CMakeLists.txt](sherpa-onnx/csrc/CMakeLists.txt)

</details>



## Purpose and Scope
This page provides a detailed technical overview of the `sherpa-onnx` build system and dependency management architecture. The project utilizes CMake as its primary build engine, employing a modular `FetchContent`-based approach to manage external libraries (such as ONNX Runtime, kaldi-native-fbank, kaldi-decoder, openfst, eigen, and portaudio) across multiple operating systems (Linux, Windows, macOS, Android, iOS) and hardware architectures (x86_64, ARM64, RISC-V, and various NPUs).

Sources: [CMakeLists.txt:1-161](), [cmake/onnxruntime.cmake:1-150]()

---

## Build System Overview

The build system is anchored by the root `CMakeLists.txt` that defines global options, project policies, and integrates the core library target `sherpa-onnx-core` located in `sherpa-onnx/csrc/` [CMakeLists.txt:1-161](), [sherpa-onnx/csrc/CMakeLists.txt:1-221]().

### Root Configuration and Policies
The project mandates a minimum CMake version of 3.15 and sets explicit policies to govern behavior across different generator versions—notably `CMP0091` for MSVC runtime library linkage, `CMP0169` for FetchContent script wrapping, and `CMP0135` for timestamp preservation during archive extraction [CMakeLists.txt:5-46]().

### Primary Build Options
The following table details the primary feature flags and configuration options exposed by the root `CMakeLists.txt`:

| Option | Default | Description |
| :--- | :--- | :--- |
| `SHERPA_ONNX_ENABLE_PYTHON` | `OFF` | Whether to build Python bindings |
| `BUILD_SHARED_LIBS` | `OFF` | Whether to build shared libraries instead of static ones |
| `SHERPA_ONNX_ENABLE_GPU` | `OFF` | Enable ONNX Runtime GPU (CUDA) support |
| `SHERPA_ONNX_ENABLE_TTS` | `ON` | Whether to build Text-to-Speech related code |
| `SHERPA_ONNX_ENABLE_JNI` | `OFF` | Whether to build JNI interface |
| `SHERPA_ONNX_ENABLE_WASM` | `OFF` | Whether to enable WASM build path |
| `SHERPA_ONNX_USE_STATIC_CRT` | `ON` | Windows only: `ON` for static C Runtime (`/MT`/`/MTd`); `OFF` for dynamic (`/MD`/`/MDd`) |
| `SHERPA_ONNX_ENABLE_QNN` | `OFF` | Whether to build for Qualcomm NPU |
| `SHERPA_ONNX_ENABLE_SPACEMIT` | `OFF` | Whether to build for SpacemiT CPUs |
| `SHERPA_ONNX_ENABLE_RKNN` | `OFF` | Whether to build for RKNN NPU |
| `SHERPA_ONNX_ENABLE_AXERA` | `OFF` | Whether to build for Axera NPU |
| `SHERPA_ONNX_ENABLE_AXCL` | `OFF` | Whether to build for Axcl NPU |
| `SHERPA_ONNX_ENABLE_ASCEND_NPU` | `OFF` | Whether to build for Ascend NPU |
| `SHERPA_ONNX_ENABLE_PORTAUDIO` | `ON` | Whether to build with PortAudio support |
| `SHERPA_ONNX_ENABLE_C_API` | `ON` | Whether to build the C API |
| `SHERPA_ONNX_ENABLE_WEBSOCKET` | `ON` | Whether to build websocket server/client |
| `SHERPA_ONNX_ENABLE_DIRECTML` | `OFF` | Enable ONNX Runtime DirectML support |
| `SHERPA_ONNX_LINK_D3D` | `OFF` | Whether to link static ONNX runtime lib with DML |
| `SHERPA_ONNX_ENABLE_BINARY` | `${SUGGEST_BUILD_BINARIES}` | Whether to build command-line binaries |
| `SHERPA_ONNX_ENABLE_SPEAKER_DIARIZATION` | `ON` | Whether to build speaker diarization code |
| `SHERPA_ONNX_LINK_LIBSTDCPP_STATICALLY` | `ON` | Link libstdc++ statically when `BUILD_SHARED_LIBS` is `OFF` on Linux |
| `SHERPA_ONNX_USE_PRE_INSTALLED_ONNXRUNTIME_IF_AVAILABLE` | `ON` | Use pre-installed onnxruntime if available [cmake/onnxruntime.cmake:152-179]() |
| `SHERPA_ONNX_ENABLE_SANITIZER` | `OFF` | Whether to enable AddressSanitizer and UndefinedBehaviorSanitizer |
| `SHERPA_ONNX_BUILD_C_API_EXAMPLES` | `${SUGGEST_BUILD_BINARIES}` | Whether to enable C API examples |

Sources: [CMakeLists.txt:49-90](), [cmake/onnxruntime.cmake:152-179]()

---

## Dependency Management via FetchContent

The build system organizes external dependencies into modular CMake include files located in the `cmake/` directory. When a dependency is absent from the host system, `FetchContent` downloads, configures, and integrates it into the build tree.

### Dependency Graph: Build System to Code Entities

The diagram below bridges natural language descriptions of the build modules to their corresponding CMake targets and source components, mapping `download_onnxruntime` and `download_kaldi_native_fbank` functions directly to code entities.

**Build Logic Mapping**
```mermaid
graph TD
    Root[""CMakeLists.txt""] -- "include()" --> ORT_M[""cmake/onnxruntime.cmake:download_onnxruntime""]
    Root -- "include()" --> FB_M[""cmake/kaldi-native-fbank.cmake:download_kaldi_native_fbank""]
    
    ORT_M -- "FetchContent" --> ORT_LIB[""onnxruntime""]
    FB_M -- "FetchContent" --> FB_LIB[""kaldi-native-fbank-core""]

    subgraph CoreLibrary ["CoreLibrary"]
        CSRC[""sherpa-onnx/csrc/CMakeLists.txt""]
        CSRC -- "links" --> ORT_LIB
        CSRC -- "links" --> FB_LIB
    end
```
Sources: [cmake/onnxruntime.cmake:1-150](), [cmake/kaldi-native-fbank.cmake:1-80](), [sherpa-onnx/csrc/CMakeLists.txt:1-221]()

### Key Dependency Details

1. **ONNX Runtime**: Handled in `cmake/onnxruntime.cmake`, selecting appropriate binaries or static libraries according to `CMAKE_SYSTEM_NAME`, `CMAKE_SYSTEM_PROCESSOR`, and acceleration flags like `SHERPA_ONNX_ENABLE_GPU` [cmake/onnxruntime.cmake:5-148](). It also supports fallback detection using environment variables (`SHERPA_ONNXRUNTIME_INCLUDE_DIR` and `SHERPA_ONNXRUNTIME_LIB_DIR`) [cmake/onnxruntime.cmake:152-179]().
2. **Feature Extraction (`kaldi-native-fbank`)**: Configures signal processing routines by disabling external tests/Python bindings and checking local fallback directories [cmake/kaldi-native-fbank.cmake:1-80]().
3. **Decoding and Graph Processing**: `kaldi-decoder` and `openfst` supply WFST-based decoders and symbol manipulations.
4. **Math and Audio I/O**: `Eigen` provides linear algebra primitives, while `PortAudio` supplies cross-platform microphone and audio stream device bindings.

Sources: [cmake/onnxruntime.cmake:1-179](), [cmake/kaldi-native-fbank.cmake:1-80]()

---

## Core Library Composition (`sherpa-onnx-core`)

The central component of the build is `sherpa-onnx-core`, defined in `sherpa-onnx/csrc/CMakeLists.txt` [sherpa-onnx/csrc/CMakeLists.txt:1-221]().

### Source File Grouping
The library compiles sources covering diverse speech processing capabilities:
* **Infrastructure & Utilities**: `circular-buffer.cc`, `features.cc`, `onnx-utils.cc`, `session.cc`, `wave-reader.cc`, `wave-writer.cc` [sherpa-onnx/csrc/CMakeLists.txt:13-162]().
* **ASR Recognizers**: Streaming and non-streaming models including Transducer, Paraformer, CTC, Whisper, SenseVoice, Moonshine, and Qwen3-ASR [sherpa-onnx/csrc/CMakeLists.txt:33-131]().
* **Voice Activity Detection**: `silero-vad-model.cc`, `ten-vad-model.cc`, and `voice-activity-detector.cc` [sherpa-onnx/csrc/CMakeLists.txt:141-159]().
* **Speaker Processing & Audio Tagging**: `speaker-embedding-extractor.cc`, `speaker-embedding-manager.cc`, and `audio-tagging.cc` [sherpa-onnx/csrc/CMakeLists.txt:164-182]().
* **Punctuation & Diacritization**: `offline-punctuation.cc`, `online-punctuation.cc`, and `offline-diacritization.cc` [sherpa-onnx/csrc/CMakeLists.txt:188-206]().

### Hardware Acceleration Providers
The C++ core maps runtime provider strings (e.g., `rknn`, `axera`, `ascend`, `qnn`) to specialized implementation files and classes conditionally appended in `sherpa-onnx/csrc/CMakeLists.txt`.

**Hardware Provider Dispatch**
```mermaid
graph TD
    Config[""SHERPA_ONNX_ENABLE_RKNN / AXERA / ASCEND / QNN""] --> Dispatch{"Condition Check"}
    Dispatch -- "SHERPA_ONNX_ENABLE_RKNN" --> RKNN[""rknn/offline-sense-voice-model-rknn.cc""]
    Dispatch -- "SHERPA_ONNX_ENABLE_RKNN" --> RKNN2[""rknn/online-stream-rknn.cc""]
    Dispatch -- "SHERPA_ONNX_ENABLE_AXERA" --> AXERA[""axera NPU sources""]
    Dispatch -- "SHERPA_ONNX_ENABLE_ASCEND_NPU" --> ASCEND[""Ascend NPU sources""]
    Dispatch -- "SHERPA_ONNX_ENABLE_QNN" --> QNN[""qnn-config.cc""]
    
    RKNN --> TargetLib[""sherpa-onnx-core""]
    RKNN2 --> TargetLib
    AXERA --> TargetLib
    ASCEND --> TargetLib
    QNN --> TargetLib
```
Sources: [sherpa-onnx/csrc/CMakeLists.txt:185-221]()

---

## Windows CRT and Linking Configuration

For Windows builds, the build system exposes flags to manage Visual C++ Runtime (CRT) linkage.

### CRT Selection Logic
Using `CMAKE_MSVC_RUNTIME_LIBRARY` (supported in CMake >= 3.15), the build system uniformly sets standard MSVC runtime linkage across all targets [CMakeLists.txt:8-140]().

**CRT Selection Flow**
```mermaid
graph TD
    Start[""SHERPA_ONNX_USE_STATIC_CRT""]
    Start -- "ON" --> Debug_S{"CMAKE_BUILD_TYPE MATCHES Debug?"}
    Debug_S -- "Yes" --> MTd[""CMAKE_MSVC_RUNTIME_LIBRARY = MultiThreadedDebug (/MTd)""]
    Debug_S -- "No" --> MT[""CMAKE_MSVC_RUNTIME_LIBRARY = MultiThreaded (/MT)""]
    
    Start -- "OFF" --> Debug_D{"CMAKE_BUILD_TYPE MATCHES Debug?"}
    Debug_D -- "Yes" --> MDd[""CMAKE_MSVC_RUNTIME_LIBRARY = MultiThreadedDebugDLL (/MDd)""]
    Debug_D -- "No" --> MD[""CMAKE_MSVC_RUNTIME_LIBRARY = MultiThreadedDLL (/MD)""]
```
Sources: [CMakeLists.txt:92-140]()

### Static Linking on Linux
When compiling on Linux with `BUILD_SHARED_LIBS` set to `OFF`, the `SHERPA_ONNX_LINK_LIBSTDCPP_STATICALLY` option (`ON` by default) ensures that `libstdc++` is linked statically, improving standalone binary portability [CMakeLists.txt:58-80]().

Sources: [CMakeLists.txt:58-80]()

---

## Pkg-Config Support

The build system supports generating configuration files like `pkg-config` files during installation (e.g., templates such as `cmake/sherpa-onnx-static-no-tts.pc.in`). This facilitates integration with external C/C++ applications via standard build tools. Applications can query compilation flags and linker requirements using:

```bash
pkg-config --cflags sherpa-onnx
pkg-config --libs sherpa-onnx
```

Sources: [cmake/sherpa-onnx-static-no-tts.pc.in:1-20]()

---

## Output Directories and RPATH

The build system standardizes output artifacts and configures RPATH handling to ensure that shared libraries and executables locate dependencies correctly at runtime [CMakeLists.txt:142-161]().

| Directory Variable | Default Value | Purpose |
| :--- | :--- | :--- |
| `CMAKE_ARCHIVE_OUTPUT_DIRECTORY` | `${CMAKE_BINARY_DIR}/lib` | Static libraries (`.a`, `.lib`) |
| `CMAKE_LIBRARY_OUTPUT_DIRECTORY` | `${CMAKE_BINARY_DIR}/lib` | Shared libraries (`.so`, `.dylib`, `.dll`) |
| `CMAKE_RUNTIME_OUTPUT_DIRECTORY` | `${CMAKE_BINARY_DIR}/bin` | Executables and DLL binaries |

On Unix-like platforms, `CMAKE_INSTALL_RPATH` and `CMAKE_BUILD_RPATH` are configured relative to `$ORIGIN` (or `@loader_path` on macOS) [CMakeLists.txt:146-161]().

Sources: [CMakeLists.txt:142-161]()

---

# Page: Multi-Platform CI/CD and Cross-Compilation

# Multi-Platform CI/CD and Cross-Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-xcframework.sh](.github/scripts/test-xcframework.sh)
- [.github/workflows/aarch64-linux-gnu-shared.yaml](.github/workflows/aarch64-linux-gnu-shared.yaml)
- [.github/workflows/aarch64-linux-gnu-static.yaml](.github/workflows/aarch64-linux-gnu-static.yaml)
- [.github/workflows/android.yaml](.github/workflows/android.yaml)
- [.github/workflows/arm-linux-gnueabihf.yaml](.github/workflows/arm-linux-gnueabihf.yaml)
- [.github/workflows/build-wheels-aarch64-cuda.yaml](.github/workflows/build-wheels-aarch64-cuda.yaml)
- [.github/workflows/build-wheels-aarch64-rknn.yaml](.github/workflows/build-wheels-aarch64-rknn.yaml)
- [.github/workflows/build-wheels-aarch64.yaml](.github/workflows/build-wheels-aarch64.yaml)
- [.github/workflows/build-wheels-armv7l.yaml](.github/workflows/build-wheels-armv7l.yaml)
- [.github/workflows/build-wheels-linux-cuda.yaml](.github/workflows/build-wheels-linux-cuda.yaml)
- [.github/workflows/build-wheels-linux.yaml](.github/workflows/build-wheels-linux.yaml)
- [.github/workflows/build-wheels-macos-arm64.yaml](.github/workflows/build-wheels-macos-arm64.yaml)
- [.github/workflows/build-wheels-macos-universal2.yaml](.github/workflows/build-wheels-macos-universal2.yaml)
- [.github/workflows/build-wheels-macos-x64.yaml](.github/workflows/build-wheels-macos-x64.yaml)
- [.github/workflows/build-xcframework.yaml](.github/workflows/build-xcframework.yaml)
- [.github/workflows/linux-gpu.yaml](.github/workflows/linux-gpu.yaml)
- [.github/workflows/linux-jni-aarch64.yaml](.github/workflows/linux-jni-aarch64.yaml)
- [.github/workflows/linux-jni.yaml](.github/workflows/linux-jni.yaml)
- [.github/workflows/linux.yaml](.github/workflows/linux.yaml)
- [.github/workflows/macos-jni.yaml](.github/workflows/macos-jni.yaml)
- [.github/workflows/macos.yaml](.github/workflows/macos.yaml)
- [.github/workflows/mfc.yaml](.github/workflows/mfc.yaml)
- [.github/workflows/riscv64-linux.yaml](.github/workflows/riscv64-linux.yaml)
- [.github/workflows/riscv64-spacemit-linux.yaml](.github/workflows/riscv64-spacemit-linux.yaml)
- [.github/workflows/rknn-linux-aarch64.yaml](.github/workflows/rknn-linux-aarch64.yaml)
- [.github/workflows/test-build-wheel.yaml](.github/workflows/test-build-wheel.yaml)
- [.github/workflows/test-pip-install.yaml](.github/workflows/test-pip-install.yaml)
- [.github/workflows/test-uv-install.yaml](.github/workflows/test-uv-install.yaml)
- [.github/workflows/windows-arm64.yaml](.github/workflows/windows-arm64.yaml)
- [.github/workflows/windows-x64-cuda.yaml](.github/workflows/windows-x64-cuda.yaml)
- [.github/workflows/windows-x64-jni.yaml](.github/workflows/windows-x64-jni.yaml)
- [.github/workflows/windows-x64.yaml](.github/workflows/windows-x64.yaml)
- [.github/workflows/windows-x86.yaml](.github/workflows/windows-x86.yaml)
- [build-aarch64-linux-gnu.sh](build-aarch64-linux-gnu.sh)
- [build-android-arm64-v8a.sh](build-android-arm64-v8a.sh)
- [build-android-armv7-eabi.sh](build-android-armv7-eabi.sh)
- [build-android-x86-64.sh](build-android-x86-64.sh)
- [build-android-x86.sh](build-android-x86.sh)
- [build-arm-linux-gnueabihf.sh](build-arm-linux-gnueabihf.sh)
- [build-riscv64-linux-gnu-spacemit.sh](build-riscv64-linux-gnu-spacemit.sh)
- [build-riscv64-linux-gnu.sh](build-riscv64-linux-gnu.sh)
- [cmake/onnxruntime-linux-aarch64-gpu.cmake](cmake/onnxruntime-linux-aarch64-gpu.cmake)
- [cmake/onnxruntime-linux-aarch64-static.cmake](cmake/onnxruntime-linux-aarch64-static.cmake)
- [cmake/onnxruntime-linux-riscv64-spacemit.cmake](cmake/onnxruntime-linux-riscv64-spacemit.cmake)
- [cmake/onnxruntime-linux-riscv64-static.cmake](cmake/onnxruntime-linux-riscv64-static.cmake)
- [cmake/onnxruntime-linux-riscv64.cmake](cmake/onnxruntime-linux-riscv64.cmake)
- [cmake/onnxruntime-win-arm64-static.cmake](cmake/onnxruntime-win-arm64-static.cmake)
- [cmake/onnxruntime-win-arm64.cmake](cmake/onnxruntime-win-arm64.cmake)
- [new-release.sh](new-release.sh)
- [sherpa-onnx/jni/common.cc](sherpa-onnx/jni/common.cc)
- [toolchains/riscv64-linux-gnu-spacemit.toolchain.cmake](toolchains/riscv64-linux-gnu-spacemit.toolchain.cmake)
- [toolchains/riscv64-linux-gnu.toolchain.cmake](toolchains/riscv64-linux-gnu.toolchain.cmake)

</details>



The `sherpa-onnx` project employs an extensive CI/CD infrastructure based on GitHub Actions to provide pre-compiled binaries, shared/static libraries, Python wheels, mobile archives, and desktop packages for a vast array of operating systems and hardware architectures `[.github/workflows/linux.yaml:1-65]`, `[new-release.sh:1-95]()`. This system ensures that the core C++ engine, defined in `sherpa-onnx/csrc/`, is validated, compiled, and packaged for x64, ARM, and RISC-V platforms `[.github/workflows/linux.yaml:1-65]`, `[new-release.sh:1-95]()`.

Sources: `[.github/workflows/linux.yaml:1-65]()`, `[new-release.sh:1-95]()`, `[sherpa-onnx/csrc/version.cc:1-30]()`

---

## CI/CD Pipeline Architecture and Version Synchronization

The repository utilizes GitHub Actions workflow definitions located in `.github/workflows/` to automate building, testing, and distribution `[.github/workflows/linux.yaml:1-23]()`. Workflows are triggered by pushes to the `master` branch, specific version tags matching `v[0-9]+.[0-9]+.[0-9]+*`, or manual `workflow_dispatch` events `[.github/workflows/linux.yaml:3-59]()`. 

The script `new-release.sh` acts as a central version-synchronization utility executed at the start of release pipelines `[new-release.sh:1-51]()`. It uses `sed` to update version identifiers, version codes, and commit hashes across `CMakeLists.txt`, C++ version metadata `[sherpa-onnx/csrc/version.cc:1-30]()`, Android build files (`android/build.gradle`, `android/build.gradle.kts`), Python packaging configs (`setup.py`, `scripts/wheel/sherpa-onnx-core/setup.py`), Java POM files (`pom.xml`, `sherpa-onnx/java-api/pom.xml`), iOS project files, and Swift Package Manager manifests `[new-release.sh:7-91]()`.

Sources: `[.github/workflows/linux.yaml:3-59]()`, `[new-release.sh:7-91]()`, `[sherpa-onnx/csrc/version.cc:1-30]()`

### Pipeline Architecture and Code Mapping

The following diagram bridges system workflow components to their corresponding codebase entities:

```mermaid
graph TD
    subgraph "Triggers & Version Sync"
        A["Git Push / Tag Event"] --> B["Version Script: new-release.sh"]
        B --> C1["CMake Build Config: CMakeLists.txt"]
        B --> C2["Version Metadata: sherpa-onnx/csrc/version.cc"]
        B --> C3["Python Packaging: setup.py"]
        B --> C4["Android Gradle: android/build.gradle"]
    end

    subgraph "Workflow Execution Nodes"
        C1 & C2 & C3 & C4 --> D1["Linux Workflow: .github/workflows/linux.yaml"]
        C1 & C2 --> D2["Windows Workflow: .github/workflows/windows-x64.yaml"]
        C1 & C2 --> D3["macOS Workflow: .github/workflows/macos.yaml"]
        C1 & C2 --> D4["Android Workflow: .github/workflows/android.yaml"]
    end

    subgraph "Artifact Packaging"
        D1 --> E1["Linux Tarball & Wheels"]
        D2 --> E2["Windows Binaries & PDBs"]
        D3 --> E3["macOS Universal2 Frameworks"]
        D4 --> E4["Android AAR & JNI .so"]
    end
```
Sources: `[.github/workflows/linux.yaml:1-204]`, `[.github/workflows/windows-x64.yaml:1-214]`, `[.github/workflows/android.yaml:1-211]`, `[new-release.sh:1-95]`

---

## Cross-Compilation and Platform Support Matrices

### Linux and Embedded ARM / RISC-V
Linux builds rely on `manylinux` Docker images to guarantee compatibility with older GLIBC versions across distribution vendors `[.github/workflows/linux.yaml:97-100]()`.
*   **x86_64:** Compiled inside `quay.io/pypa/manylinux2014_x86_64` containers using GCC toolchains (such as `devtoolset-11`) `[.github/workflows/linux.yaml:99-114]()`.
*   **aarch64:** Built natively on ARM runners (`ubuntu-24.04-arm`) using `manylinux2014_aarch64` containers or cross-compilation shell scripts `[.github/workflows/build-wheels-aarch64.yaml:29-54]`, `[build-aarch64-linux-gnu.sh:1-50]()`.
*   **armhf:** Cross-compiled targeting `arm-linux-gnueabihf` via `.github/workflows/arm-linux-gnueabihf.yaml` and `build-arm-linux-gnueabihf.sh` `[.github/workflows/linux.yaml:1-65]()`.
*   **ALSA Integration:** Linux builds automatically clone and build `alsa-lib` from source (`https://github.com/alsa-project/alsa-lib`) to configure audio capture and playback paths (`-DALSA_INCLUDE_DIR`, `-DALSA_LIBRARY`) `[.github/workflows/linux.yaml:134-150]()`.
*   **RISC-V:** Supported via specialized cross-compilation toolchains targeting `riscv64-linux` and SpacemiT hardware boards `[.github/workflows/riscv64-linux.yaml:1-50]`, `[build-riscv64-linux-gnu.sh:1-50]()`.

Sources: `[.github/workflows/linux.yaml:94-168]`, `[.github/workflows/build-wheels-aarch64.yaml:49-137]`, `[.github/workflows/riscv64-linux.yaml:1-50]()`

### Windows
Windows workflows target `x64`, `x86`, and `ARM64` configurations utilizing MSVC environments `[.github/workflows/windows-x64.yaml:52-69]`, `[.github/workflows/windows-x86.yaml:50-64]()`.
*   **CRT Linking:** Controlled by the `SHERPA_ONNX_USE_STATIC_CRT` CMake parameter, allowing developers to link against static (`/MT`) or dynamic (`/MD`) C runtimes `[.github/workflows/windows-x64.yaml:71]()`.
*   **Debug PDB Collection:** Workflows explicitly scan build directories for `.pdb` debug symbols during `Debug` or `RelWithDebInfo` builds, bundling them into release artifacts `[.github/workflows/windows-x64.yaml:173-190]()`.
*   **Dependency Inspection:** Uses `dumpbin /dependents` in CI steps to verify dynamic link dependencies on built executables `[.github/workflows/windows-x64.yaml:134-138]()`.

Sources: `[.github/workflows/windows-x64.yaml:60-143]`, `[.github/workflows/windows-x86.yaml:58-135]()`

### macOS and iOS
*   **Universal2 Binaries:** macOS workflows configure `CMAKE_OSX_ARCHITECTURES` to `"arm64;x86_64"` to produce universal fat binaries `[.github/workflows/macos.yaml:112]()`.
*   **Code Signing:** Release artifacts undergo automated ad-hoc signing (`codesign --force --sign -`) and verification across all Mach-O binaries and dynamic libraries (`.dylib`) `[.github/workflows/macos.yaml:147-157]()`.
*   **iOS XCFrameworks:** Built using scripts that combine static libraries for device (`arm64`) and simulator architectures, packaging them with custom `module.modulemap` and `Info.plist` headers `[build-ios.sh:1-196]`, `[build-ios-shared.sh:1-193]()`.

Sources: `[.github/workflows/macos.yaml:90-124]`, `[build-ios.sh:1-196]`, `[build-ios-shared.sh:1-193]()`

---

## Android Build System, JNI, and AAR Packaging

Android builds orchestrate cross-compilation through NDK CMake toolchain wrappers `[.github/workflows/android.yaml:1-120]`, `[build-android-arm64-v8a.sh:1-50]()`.

Sources: `[.github/workflows/android.yaml:1-120]`, `[build-android-arm64-v8a.sh:1-50]()`

### JNI and Shared Libraries
The build pipeline compiles the core engine and wraps it with JNI bindings to produce `libsherpa-onnx-jni.so` `[.github/workflows/android.yaml:53-120]()`.
*   **Multi-ABI Support:** Native binaries are built independently for `arm64-v8a`, `armeabi-v7a`, `x86_64`, and `x86` `[.github/workflows/android.yaml:53-120]()`.
*   **Hardware Acceleration:** Acceleration flags like `SHERPA_ONNX_ENABLE_RKNN` (for Rockchip NPUs) and `SHERPA_ONNX_ENABLE_QNN` (for Qualcomm NPUs) can be passed during NDK generation phases `[build-android-arm64-v8a.sh:127-146]()`.

Sources: `[.github/workflows/android.yaml:53-120]`, `[build-android-arm64-v8a.sh:127-146]()`

### AAR and JAR Assembly
The `.github/workflows/android.yaml` workflow gathers compiled JNI `.so` files into `jniLibs/`, packages Java classes, and constructs the final Android Archive (`.aar`) and Java Virtual Machine archives (`.jar`) `[.github/workflows/android.yaml:121-136]`, `[.github/workflows/linux-jni.yaml:48-63]()`.

Sources: `[.github/workflows/android.yaml:121-136]`, `[.github/workflows/linux-jni.yaml:48-63]()`

### Android Build and Packaging Flow

```mermaid
graph LR
    subgraph "Source Subsystems"
        CSRC["C++ Core: sherpa-onnx/csrc/"]
        JNIC["JNI Bridge: sherpa-onnx/jni/common.cc"]
    end

    subgraph "Cross-Compilation Shell Scripts"
        S1["build-android-arm64-v8a.sh"]
        S2["build-android-armv7-eabi.sh"]
        S3["build-android-x86-64.sh"]
        S4["build-android-x86.sh"]
    end

    subgraph "Packaging Actions"
        W1["android.yaml Workflow"]
        W2["maven package (pom.xml)"]
    end

    subgraph "Final Distributions"
        SO["libsherpa-onnx-jni.so"]
        AAR["sherpa-onnx.aar"]
        JAR["sherpa-onnx-jvm.jar"]
    end

    CSRC & JNIC --> S1 & S2 & S3 & S4
    S1 & S2 & S3 & S4 --> SO
    SO --> W1
    W1 --> AAR
    W2 --> JAR
```
Sources: `[.github/workflows/android.yaml:1-211]`, `[.github/workflows/linux-jni.yaml:1-100]`, `[build-android-arm64-v8a.sh:1-181]`

---

## Python Wheel Distribution and Patching

Python support spans multiple wheels, separating core shared libraries from standalone binaries `[.github/workflows/build-wheels-linux.yaml:49-195]`, `[.github/workflows/test-pip-install.yaml:1-50]()`.

Sources: `[.github/workflows/build-wheels-linux.yaml:49-195]`, `[.github/workflows/test-pip-install.yaml:1-50]()`

### Package Composition and Patchelf
The build process splits distribution into three distinct PyPI packages managed under `scripts/wheel/`:
1.  `sherpa-onnx`: Main Python package containing bindings.
2.  `sherpa-onnx-core`: Houses core shared libraries (`.so`, `.dylib`, `.dll`) and C-API headers `[.github/workflows/build-wheels-linux.yaml:122-128]()`.
3.  `sherpa-onnx-bin`: Bundles pre-compiled command-line interface utilities `[.github/workflows/build-wheels-linux.yaml:137-141]()`.

On Linux, `scripts/wheel/patch_wheel.py` uses `patchelf` to adjust runpath (`RPATH`/`RUNPATH`) settings inside compiled shared objects so that bundled dependencies resolve correctly when installed via `pip` `[.github/workflows/build-wheels-linux.yaml:175-190]()`.

Sources: `[.github/workflows/build-wheels-linux.yaml:122-190]()`

### Hardware-Accelerated Wheels
Dedicated workflows handle specialized hardware variants:
*   **CUDA:** Compiles with CUDA execution provider support for Linux x64 and aarch64 `[.github/workflows/build-wheels-linux-cuda.yaml:1-50]`, `[.github/workflows/build-wheels-aarch64-cuda.yaml:1-50]()`.
*   **RKNN:** Builds packages embedding Rockchip NPU runtimes for edge deployment `[.github/workflows/build-wheels-aarch64-rknn.yaml:1-50]()`.

Sources: `[.github/workflows/build-wheels-linux-cuda.yaml:1-50]`, `[.github/workflows/build-wheels-aarch64-rknn.yaml:1-50]()`

---

## Release Automation and Artifact Distribution

Upon tagging a release, pipelines automatically distribute generated artifacts to destination channels `[.github/workflows/linux.yaml:193-197]`, `[.github/workflows/android.yaml:139-170]()`.

### Distribution Targets
*   **GitHub Releases:** Hosts compressed archives (`.tar.bz2`) containing binaries, headers, and libraries for desktop and server platforms `[.github/workflows/linux.yaml:193-197]`, `[.github/workflows/windows-x64.yaml:139-143]()`.
*   **Hugging Face Spaces:** Acts as a secondary mirror for heavy binary distributions and mobile libs hosted at `csukuangfj2/sherpa-onnx-libs` `[.github/workflows/android.yaml:139-170]()`.
*   **PyPI:** Python wheels built across all matrices are published to PyPI for automated installation via `pip install sherpa-onnx` `[.github/workflows/build-wheels-linux.yaml:1-150]()`.

Sources: `[.github/workflows/linux.yaml:193-197]`, `[.github/workflows/android.yaml:139-170]`, `[.github/workflows/build-wheels-linux.yaml:1-150]()`

---

# Page: Model Export and Packaging Scripts

# Model Export and Packaging Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/test-offline-whisper.sh](.github/scripts/test-offline-whisper.sh)
- [.github/workflows/export-kitten.yaml](.github/workflows/export-kitten.yaml)
- [.github/workflows/export-kokoro.yaml](.github/workflows/export-kokoro.yaml)
- [.github/workflows/export-nemo-fast-conformer-hybrid-transducer-ctc-non-streaming.yaml](.github/workflows/export-nemo-fast-conformer-hybrid-transducer-ctc-non-streaming.yaml)
- [.github/workflows/export-nemo-fast-conformer-hybrid-transducer-ctc.yaml](.github/workflows/export-nemo-fast-conformer-hybrid-transducer-ctc.yaml)
- [.github/workflows/export-nemo-fast-conformer-hybrid-transducer-transducer-non-streaming.yaml](.github/workflows/export-nemo-fast-conformer-hybrid-transducer-transducer-non-streaming.yaml)
- [.github/workflows/export-nemo-fast-conformer-hybrid-transducer-transducer.yaml](.github/workflows/export-nemo-fast-conformer-hybrid-transducer-transducer.yaml)
- [.github/workflows/export-nemo-giga-am-to-onnx.yaml](.github/workflows/export-nemo-giga-am-to-onnx.yaml)
- [.github/workflows/export-nemo-parakeet-tdt-0.6b-v2.yaml](.github/workflows/export-nemo-parakeet-tdt-0.6b-v2.yaml)
- [.github/workflows/export-nemo-parakeet-tdt.yaml](.github/workflows/export-nemo-parakeet-tdt.yaml)
- [.github/workflows/export-whisper-to-onnx.yaml](.github/workflows/export-whisper-to-onnx.yaml)
- [.github/workflows/generate-tts-samples.yaml](.github/workflows/generate-tts-samples.yaml)
- [scripts/apk/build-apk-asr-2pass.sh.in](scripts/apk/build-apk-asr-2pass.sh.in)
- [scripts/apk/build-apk-asr.sh.in](scripts/apk/build-apk-asr.sh.in)
- [scripts/apk/build-apk-audio-tagging-wearos.sh.in](scripts/apk/build-apk-audio-tagging-wearos.sh.in)
- [scripts/apk/build-apk-audio-tagging.sh.in](scripts/apk/build-apk-audio-tagging.sh.in)
- [scripts/apk/build-apk-kws.sh](scripts/apk/build-apk-kws.sh)
- [scripts/apk/build-apk-slid.sh.in](scripts/apk/build-apk-slid.sh.in)
- [scripts/apk/build-apk-speaker-diarization.sh.in](scripts/apk/build-apk-speaker-diarization.sh.in)
- [scripts/apk/build-apk-speaker-identification.sh.in](scripts/apk/build-apk-speaker-identification.sh.in)
- [scripts/apk/build-apk-vad-asr-simulate-streaming.sh.in](scripts/apk/build-apk-vad-asr-simulate-streaming.sh.in)
- [scripts/apk/build-apk-vad-asr.sh.in](scripts/apk/build-apk-vad-asr.sh.in)
- [scripts/apk/build-apk-vad.sh](scripts/apk/build-apk-vad.sh)
- [scripts/kitten-tts/mini_v0_1/__init__.py](scripts/kitten-tts/mini_v0_1/__init__.py)
- [scripts/kitten-tts/mini_v0_1/add_meta_data.py](scripts/kitten-tts/mini_v0_1/add_meta_data.py)
- [scripts/kitten-tts/mini_v0_1/convert_opset.py](scripts/kitten-tts/mini_v0_1/convert_opset.py)
- [scripts/kitten-tts/mini_v0_1/generate_samples.py](scripts/kitten-tts/mini_v0_1/generate_samples.py)
- [scripts/kitten-tts/mini_v0_1/generate_tokens.py](scripts/kitten-tts/mini_v0_1/generate_tokens.py)
- [scripts/kitten-tts/mini_v0_1/generate_voices_bin.py](scripts/kitten-tts/mini_v0_1/generate_voices_bin.py)
- [scripts/kitten-tts/mini_v0_1/run.sh](scripts/kitten-tts/mini_v0_1/run.sh)
- [scripts/kitten-tts/mini_v0_1/show.py](scripts/kitten-tts/mini_v0_1/show.py)
- [scripts/kitten-tts/mini_v0_1/test.py](scripts/kitten-tts/mini_v0_1/test.py)
- [scripts/kitten-tts/nano_v0_1/generate_samples.py](scripts/kitten-tts/nano_v0_1/generate_samples.py)
- [scripts/kitten-tts/nano_v0_2/generate_samples.py](scripts/kitten-tts/nano_v0_2/generate_samples.py)
- [scripts/kitten-tts/v0_8/generate_samples.py](scripts/kitten-tts/v0_8/generate_samples.py)
- [scripts/kokoro/nabra/generate_samples.py](scripts/kokoro/nabra/generate_samples.py)
- [scripts/kokoro/v1.0/.gitignore](scripts/kokoro/v1.0/.gitignore)
- [scripts/kokoro/v1.0/README.md](scripts/kokoro/v1.0/README.md)
- [scripts/kokoro/v1.0/__init__.py](scripts/kokoro/v1.0/__init__.py)
- [scripts/kokoro/v1.0/add_meta_data.py](scripts/kokoro/v1.0/add_meta_data.py)
- [scripts/kokoro/v1.0/dynamic_quantization.py](scripts/kokoro/v1.0/dynamic_quantization.py)
- [scripts/kokoro/v1.0/export_onnx.py](scripts/kokoro/v1.0/export_onnx.py)
- [scripts/kokoro/v1.0/generate_lexicon_en.py](scripts/kokoro/v1.0/generate_lexicon_en.py)
- [scripts/kokoro/v1.0/generate_lexicon_zh.py](scripts/kokoro/v1.0/generate_lexicon_zh.py)
- [scripts/kokoro/v1.0/generate_tokens.py](scripts/kokoro/v1.0/generate_tokens.py)
- [scripts/kokoro/v1.0/generate_voices_bin.py](scripts/kokoro/v1.0/generate_voices_bin.py)
- [scripts/kokoro/v1.0/run.sh](scripts/kokoro/v1.0/run.sh)
- [scripts/kokoro/v1.0/test.py](scripts/kokoro/v1.0/test.py)
- [scripts/kokoro/v1.1-zh/README.md](scripts/kokoro/v1.1-zh/README.md)
- [scripts/kokoro/v1.1-zh/add_meta_data.py](scripts/kokoro/v1.1-zh/add_meta_data.py)
- [scripts/kokoro/v1.1-zh/dynamic_quantization.py](scripts/kokoro/v1.1-zh/dynamic_quantization.py)
- [scripts/matcha-tts/en/generate_samples.py](scripts/matcha-tts/en/generate_samples.py)
- [scripts/nemo/GigaAM/README.md](scripts/nemo/GigaAM/README.md)
- [scripts/nemo/GigaAM/export-onnx-ctc-v2.py](scripts/nemo/GigaAM/export-onnx-ctc-v2.py)
- [scripts/nemo/GigaAM/export-onnx-ctc.py](scripts/nemo/GigaAM/export-onnx-ctc.py)
- [scripts/nemo/GigaAM/export-onnx-rnnt-v2.py](scripts/nemo/GigaAM/export-onnx-rnnt-v2.py)
- [scripts/nemo/GigaAM/export-onnx-rnnt.py](scripts/nemo/GigaAM/export-onnx-rnnt.py)
- [scripts/nemo/GigaAM/run-ctc-v2.sh](scripts/nemo/GigaAM/run-ctc-v2.sh)
- [scripts/nemo/GigaAM/run-ctc-v3-punct.sh](scripts/nemo/GigaAM/run-ctc-v3-punct.sh)
- [scripts/nemo/GigaAM/run-ctc-v3.sh](scripts/nemo/GigaAM/run-ctc-v3.sh)
- [scripts/nemo/GigaAM/run-ctc.sh](scripts/nemo/GigaAM/run-ctc.sh)
- [scripts/nemo/GigaAM/run-rnnt-v2.sh](scripts/nemo/GigaAM/run-rnnt-v2.sh)
- [scripts/nemo/GigaAM/run-rnnt-v3-punct.sh](scripts/nemo/GigaAM/run-rnnt-v3-punct.sh)
- [scripts/nemo/GigaAM/run-rnnt-v3.sh](scripts/nemo/GigaAM/run-rnnt-v3.sh)
- [scripts/nemo/GigaAM/run-rnnt.sh](scripts/nemo/GigaAM/run-rnnt.sh)
- [scripts/nemo/GigaAM/test-onnx-ctc.py](scripts/nemo/GigaAM/test-onnx-ctc.py)
- [scripts/nemo/GigaAM/test-onnx-rnnt.py](scripts/nemo/GigaAM/test-onnx-rnnt.py)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/README.md](scripts/nemo/fast-conformer-hybrid-transducer-ctc/README.md)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/export-onnx-ctc-non-streaming.py](scripts/nemo/fast-conformer-hybrid-transducer-ctc/export-onnx-ctc-non-streaming.py)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/export-onnx-ctc.py](scripts/nemo/fast-conformer-hybrid-transducer-ctc/export-onnx-ctc.py)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/export-onnx-transducer-non-streaming.py](scripts/nemo/fast-conformer-hybrid-transducer-ctc/export-onnx-transducer-non-streaming.py)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/export-onnx-transducer.py](scripts/nemo/fast-conformer-hybrid-transducer-ctc/export-onnx-transducer.py)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/run-ctc-non-streaming.sh](scripts/nemo/fast-conformer-hybrid-transducer-ctc/run-ctc-non-streaming.sh)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/run-ctc.sh](scripts/nemo/fast-conformer-hybrid-transducer-ctc/run-ctc.sh)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/run-transducer-non-streaming.sh](scripts/nemo/fast-conformer-hybrid-transducer-ctc/run-transducer-non-streaming.sh)
- [scripts/nemo/fast-conformer-hybrid-transducer-ctc/run-transducer.sh](scripts/nemo/fast-conformer-hybrid-transducer-ctc/run-transducer.sh)
- [scripts/nemo/parakeet-tdt-0.6b-redux/README.md](scripts/nemo/parakeet-tdt-0.6b-redux/README.md)
- [scripts/nemo/parakeet-tdt-0.6b-redux/export_onnx.py](scripts/nemo/parakeet-tdt-0.6b-redux/export_onnx.py)
- [scripts/nemo/parakeet-tdt-0.6b-redux/run.sh](scripts/nemo/parakeet-tdt-0.6b-redux/run.sh)
- [scripts/nemo/parakeet-tdt-0.6b-redux/test_onnx.py](scripts/nemo/parakeet-tdt-0.6b-redux/test_onnx.py)
- [scripts/nemo/parakeet-tdt-0.6b-redux/test_redux_regression.py](scripts/nemo/parakeet-tdt-0.6b-redux/test_redux_regression.py)
- [scripts/nemo/parakeet-tdt-0.6b-ultra/README.md](scripts/nemo/parakeet-tdt-0.6b-ultra/README.md)
- [scripts/nemo/parakeet-tdt-0.6b-ultra/export_onnx.py](scripts/nemo/parakeet-tdt-0.6b-ultra/export_onnx.py)
- [scripts/nemo/parakeet-tdt-0.6b-ultra/run.sh](scripts/nemo/parakeet-tdt-0.6b-ultra/run.sh)
- [scripts/nemo/parakeet-tdt-0.6b-ultra/test_onnx.py](scripts/nemo/parakeet-tdt-0.6b-ultra/test_onnx.py)
- [scripts/nemo/parakeet-tdt-0.6b-v2/README.md](scripts/nemo/parakeet-tdt-0.6b-v2/README.md)
- [scripts/nemo/parakeet-tdt-0.6b-v3/README.md](scripts/nemo/parakeet-tdt-0.6b-v3/README.md)
- [scripts/whisper/export-onnx.py](scripts/whisper/export-onnx.py)
- [scripts/whisper/test.py](scripts/whisper/test.py)
- [sherpa-onnx/csrc/offline-whisper-model-config.cc](sherpa-onnx/csrc/offline-whisper-model-config.cc)
- [sherpa-onnx/python/csrc/offline-tts-matcha-model-config.cc](sherpa-onnx/python/csrc/offline-tts-matcha-model-config.cc)
- [sherpa-onnx/python/csrc/offline-whisper-model-config.cc](sherpa-onnx/python/csrc/offline-whisper-model-config.cc)

</details>



This section covers the `scripts/` directory, which contains model export pipelines for converting pre-trained models from frameworks like PyTorch, NeMo, and FunASR into ONNX format, applying quantization and metadata injection, and generating mobile deployment scripts (such as Android APK and HarmonyOS HAP packaging scripts) using Jinja2 templates.

## Overview of Export Pipelines

The `scripts/` directory provides specialized model conversion and packaging pipelines across multiple speech and audio tasks. These scripts resolve incompatibilities between dynamic training graphs and static ONNX inference requirements, often patching forward methods for streaming or custom caching architectures.

### Supported Model Families
*   **ASR:** Whisper `[scripts/whisper/export-onnx.py:39-55]`, SenseVoice `[scripts/sense-voice/export-onnx.py:125-157]()`, NeMo (Canary, Parakeet, FastConformer, Nemotron-3.5) `[scripts/nemo/nemotron-3.5-asr-streaming-0.6b/export_onnx.py:93-150]()`, Paraformer, Qwen3-ASR, and Zipformer.
*   **TTS:** Piper/VITS, Matcha, Kokoro `[scripts/kokoro/v1.0/run.sh:15-17]`, Kitten, MeloTTS, Supertonic, and ZipVoice `[android/SherpaOnnxTts/app/src/main/java/com/k2fsa/sherpa/onnx/MainActivity.kt:37-39]()`.
*   **Hardware Backends:** Ascend NPU (`.om` compilation), Rockchip (RKNN), and Qualcomm (QNN) runtimes.

Sources: `[scripts/whisper/export-onnx.py:39-55]`, `[scripts/kokoro/v1.0/run.sh:15-17]`, `[android/SherpaOnnxTts/app/src/main/java/com/k2fsa/sherpa/onnx/MainActivity.kt:37-39]()`

## Metadata Injection Pattern

`sherpa-onnx` embeds model-level configurations directly into ONNX metadata properties (such as sampling rates, vocabulary lists, feature dimensions, and normalization coefficients). This allows the C++ core inference engine to automatically configure runtime parameters from a single `.onnx` file without external config files.

The Python `onnx` library is used to inspect and modify model metadata properties in-place, as implemented in `add_meta_data()` functions across various export scripts (e.g., `[scripts/whisper/export-onnx.py:59-89]`). For models exceeding the 2GB ONNX protobuf limitation (e.g., large Whisper variants), weights are decoupled into external `.weights` or `.data` files `[scripts/whisper/export-onnx.py:78-89]`.

### Metadata Association Map

**Whisper Metadata and Implementation Bridge**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WhisperModelConcept"]
        B["CrossAttentionCaching"]
        C["DynamicLengthAudio"]
    end

    subgraph "CodeEntitySpace"
        D["add_meta_data"]
        E["AudioEncoderTensorCache"]
        F["MultiHeadAttentionSelf"]
        G["modified_audio_encoder_forward"]
    end

    subgraph "CppCore"
        H["OfflineWhisperModelConfig"]
        I["OfflineWhisperModel"]
    end

    A -- "Configures" --> D
    D -- "ReadBy" --> H
    B -- "ImplementedBy" --> E
    B -- "ImplementedBy" --> F
    C -- "EnabledBy" --> G
    E -- "UsedIn" --> I
    F -- "UsedIn" --> I
```
Sources: `[scripts/whisper/export-onnx.py:59-180]`, `[sherpa-onnx/csrc/offline-whisper-model-config.cc:1-50]()`

## Model-Specific Export Logic

### Whisper Export
The Whisper export script `[scripts/whisper/export-onnx.py:91-121]` replaces `AudioEncoder.forward` to remove the hardcoded 30-second audio constraint and adds specialized wrapper modules (`AudioEncoderTensorCache`, `MultiHeadAttentionSelf`, `MultiHeadAttentionCross`) to cache encoder-decoder cross-attention keys and values `[scripts/whisper/export-onnx.py:124-210]`. The resulting ONNX models are validated using test scripts like `[scripts/whisper/test.py:1-50]`.

### TTS Model Export (Piper, Kokoro, Kitten, Supertonic)
*   **Kokoro:** The `[scripts/kokoro/v1.0/run.sh:1-62]()` script orchestrates exporting the model `[scripts/kokoro/v1.0/run.sh:15-17]`, injecting metadata, performing dynamic quantization, and generating phonemization lexicons and voice embedding files (`voices.bin`) `[scripts/kokoro/v1.0/generate_voices_bin.py:1-30]()`.
*   **Kitten:** Export workflows convert compact TTS architectures into optimized ONNX files alongside `voices.bin` and `tokens.txt` `[ .github/workflows/export-kitten.yaml:99-149]()`.

### Hardware-Accelerated Export (Qualcomm QNN, Rockchip RKNN, Ascend NPU)
*   **Qualcomm QNN:** Python wrapper scripts wrap models for Qualcomm QNN compilation toolchains.
*   **Ascend NPU:** Export workflows use the Ascend `atc` command-line compiler to translate ONNX graphs into `.om` compiled offline model packages (`[ .github/workflows/export-sense-voice-to-ascend-npu.yaml:132-140]()`).

Sources: `[scripts/whisper/export-onnx.py:91-210]`, `[scripts/kokoro/v1.0/run.sh:1-63]`, `[ .github/workflows/export-sense-voice-to-ascend-npu.yaml:132-140]()`

## Dynamic Quantization and Optimization

To reduce model size and accelerate inference on edge devices, export pipelines apply dynamic quantization using `onnxruntime.quantization.quantize_dynamic`.

| Model Architecture | Quantization Target | Script Location |
| :--- | :--- | :--- |
| **Whisper** | INT8 Weight Quantization | `[scripts/whisper/export-onnx.py:24-24]()` |
| **Kokoro TTS** | INT8 Dynamic Quantization | `[scripts/kokoro/v1.0/dynamic_quantization.py:1-20]()` |
| **SenseVoice** | QUInt8 MatMul Quantization | `[ .github/workflows/export-sense-voice-to-ascend-npu.yaml:1-50]()` |

Sources: `[scripts/whisper/export-onnx.py:24-24]`, `[scripts/kokoro/v1.0/dynamic_quantization.py:1-20]`, `[ .github/workflows/export-sense-voice-to-ascend-npu.yaml:1-50]()`

## APK and HAP Script Generation via Jinja2

The repository uses Python scripts and Jinja2 templates (`.in` files) to automatically generate compilation scripts for Android APKs and HarmonyOS HAPs. These scripts download specific model archives, unpack them into asset directories, update Kotlin source configurations (`[android/SherpaOnnxTts/app/src/main/java/com/k2fsa/sherpa/onnx/Tts.kt:1-50]()`), and invoke Gradle build commands (`[scripts/apk/build-apk-tts.sh.in:36-164]()`).

### TTS Model Configuration Bridge

**TTS Model Configuration and Build Script Bridge**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        A["TtsVoiceAsset"]
        B["SpeakerCount"]
        C["LanguageIsoCode"]
        D["ModelArchitectureType"]
    end

    subgraph "PackagingScript"
        E["TtsModel"]
        F["get_piper_models"]
        G["build-apk-tts.sh.in"]
    end

    subgraph "AndroidApp"
        H["MainActivity"]
        I["TtsEngine"]
        J["TtsService"]
    end

    A -- "DefinedIn" --> E
    E -- "PopulatedBy" --> F
    F -- "Generates" --> G
    G -- "Configures" --> H
    G -- "Configures" --> I
    I -- "ManagedBy" --> J
    B -- "SetIn" --> E
    C -- "SetIn" --> E
    D -- "DeterminedBy" --> E
```
Sources: `[scripts/apk/generate-tts-apk-script.py:36-62]`, `[scripts/apk/build-apk-tts.sh.in:36-116]`, `[android/SherpaOnnxTtsEngine/app/src/main/java/com/k2fsa/sherpa/onnx/tts/engine/TtsService.kt:1-40]()`

## CI/CD Integration

Automated GitHub Actions workflows handle recurring model exports and publishing:
*   `export-whisper-to-onnx.yaml`: Exports all Whisper model sizes and variants, pushes artifacts to GitHub Releases and Hugging Face repositories `[ .github/workflows/export-whisper-to-onnx.yaml:11-143]()`.
*   `export-nemo-parakeet-tdt-0.6b-v2.yaml`: Exports NeMo Parakeet TDT variants across various configurations `[ .github/workflows/export-nemo-parakeet-tdt-0.6b-v2.yaml:17-27]()`.
*   `export-kokoro.yaml`: Generates Kokoro TTS models across multiple versions `[ .github/workflows/export-kokoro.yaml:15-25]()`.

Sources: `[ .github/workflows/export-whisper-to-onnx.yaml:11-143]`, `[ .github/workflows/export-nemo-parakeet-tdt-0.6b-v2.yaml:17-27]`, `[ .github/workflows/export-kokoro.yaml:15-25]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/c-api.yaml](.github/workflows/c-api.yaml)
- [.github/workflows/cxx-api.yaml](.github/workflows/cxx-api.yaml)
- [.github/workflows/wasm-simd-hf-space-vad-asr.yaml](.github/workflows/wasm-simd-hf-space-vad-asr.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [c-api-examples/CMakeLists.txt](c-api-examples/CMakeLists.txt)
- [cxx-api-examples/CMakeLists.txt](cxx-api-examples/CMakeLists.txt)
- [nodejs-examples/test-offline-dolphin-ctc.js](nodejs-examples/test-offline-dolphin-ctc.js)
- [scripts/wasm/generate-vad-asr.py](scripts/wasm/generate-vad-asr.py)
- [scripts/wasm/run-vad-asr.sh.in](scripts/wasm/run-vad-asr.sh.in)
- [sherpa-onnx/c-api/c-api.cc](sherpa-onnx/c-api/c-api.cc)
- [sherpa-onnx/c-api/c-api.h](sherpa-onnx/c-api/c-api.h)
- [sherpa-onnx/c-api/cxx-api.cc](sherpa-onnx/c-api/cxx-api.cc)
- [sherpa-onnx/c-api/cxx-api.h](sherpa-onnx/c-api/cxx-api.h)
- [sherpa-onnx/c-api/sherpa-onnx-symbols-c.exp](sherpa-onnx/c-api/sherpa-onnx-symbols-c.exp)
- [sherpa-onnx/csrc/hypothesis.cc](sherpa-onnx/csrc/hypothesis.cc)
- [sherpa-onnx/csrc/hypothesis.h](sherpa-onnx/csrc/hypothesis.h)
- [sherpa-onnx/csrc/offline-recognizer-ctc-impl-test.cc](sherpa-onnx/csrc/offline-recognizer-ctc-impl-test.cc)
- [sherpa-onnx/csrc/offline-recognizer-ctc-impl.h](sherpa-onnx/csrc/offline-recognizer-ctc-impl.h)
- [sherpa-onnx/csrc/offline-recognizer-transducer-impl.h](sherpa-onnx/csrc/offline-recognizer-transducer-impl.h)
- [sherpa-onnx/csrc/online-recognizer-ctc-impl.h](sherpa-onnx/csrc/online-recognizer-ctc-impl.h)
- [sherpa-onnx/csrc/online-recognizer-transducer-impl.h](sherpa-onnx/csrc/online-recognizer-transducer-impl.h)
- [sherpa-onnx/csrc/online-recognizer.cc](sherpa-onnx/csrc/online-recognizer.cc)
- [sherpa-onnx/csrc/online-recognizer.h](sherpa-onnx/csrc/online-recognizer.h)
- [sherpa-onnx/csrc/online-transducer-decoder.h](sherpa-onnx/csrc/online-transducer-decoder.h)
- [sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc](sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-greedy-search-decoder.h](sherpa-onnx/csrc/online-transducer-greedy-search-decoder.h)
- [sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.cc](sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.cc)
- [sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.h](sherpa-onnx/csrc/online-transducer-modified-beam-search-decoder.h)
- [sherpa-onnx/csrc/online-websocket-server-impl.cc](sherpa-onnx/csrc/online-websocket-server-impl.cc)
- [sherpa-onnx/csrc/online-websocket-server-impl.h](sherpa-onnx/csrc/online-websocket-server-impl.h)
- [sherpa-onnx/python/csrc/online-recognizer.cc](sherpa-onnx/python/csrc/online-recognizer.cc)
- [sherpa-onnx/python/sherpa_onnx/online_recognizer.py](sherpa-onnx/python/sherpa_onnx/online_recognizer.py)
- [wasm/asr/app-asr.js](wasm/asr/app-asr.js)
- [wasm/vad-asr/app-vad-asr.js](wasm/vad-asr/app-vad-asr.js)
- [wasm/vad/app-vad.js](wasm/vad/app-vad.js)

</details>



Purpose and scope: This page provides definitions of all codebase-specific terms, abbreviations, model names, and domain concepts used throughout `sherpa-onnx`. It serves as a direct bridge between high-level speech processing terminology and the underlying C++ classes, structs, and data structures in the codebase, with precise code pointers.

---

## 1. ASR (Automatic Speech Recognition) Concepts

### Online Recognizer vs. Offline Recognizer
The core architectural distinction in `sherpa-onnx` is between streaming (Online) and non-streaming (Offline) speech processing.
*   **Online Recognizer**: Designed for real-time streaming audio where input is processed incrementally chunk by chunk. It maintains internal temporal state across chunks using `OnlineStream`.
    *   **Implementation**: `SherpaOnnxOnlineRecognizer` [sherpa-onnx/c-api/c-api.cc:86-88]() and `OnlineRecognizer` [sherpa-onnx/c-api/cxx-api.cc:145-146]().
*   **Offline Recognizer**: Processes a complete, non-streaming audio file or segment in batch mode.
    *   **Implementation**: `OnlineRecognizerImpl` base structures and offline recognizer subclasses [sherpa-onnx/csrc/offline-recognizer-impl.h:65]().

### Decoding Methods
Algorithms used to map neural network emission probabilities (logits) to a sequence of discrete text tokens.
*   **Greedy Search**: Selects the token with the maximum probability at each time step.
    *   **Implementation**: Default setting in `SherpaOnnxOnlineRecognizerConfig` [sherpa-onnx/c-api/c-api.cc:160-164]().
*   **Modified Beam Search**: Maintains multiple active scoring hypotheses in parallel to improve recognition accuracy.
    *   **Implementation**: Configured via `decoding_method` in `OnlineRecognizerConfig` [sherpa-onnx/c-api/cxx-api.h:207-207]().

### Transducer (RNN-T)
A streaming ASR neural network architecture comprising an Encoder, a Prediction Network (Decoder), and a Joiner.
*   **Code Entity**: `SherpaOnnxOnlineTransducerModelConfig` [sherpa-onnx/c-api/c-api.h:188-193]() and `OnlineTransducerModelConfig` [sherpa-onnx/c-api/cxx-api.h:61-68]().

### CTC (Connectionist Temporal Classification)
An acoustic modeling approach that outputs frame-level token probabilities and utilizes a special "blank" token to collapse repeated symbols and silence.
*   **Code Entity**: `OnlineZipformer2CtcModelConfig` [sherpa-onnx/c-api/cxx-api.h:79-82]().

Sources: [sherpa-onnx/c-api/c-api.cc:86-88](), [sherpa-onnx/c-api/c-api.cc:160-164](), [sherpa-onnx/c-api/c-api.h:188-193](), [sherpa-onnx/c-api/cxx-api.cc:145-146](), [sherpa-onnx/c-api/cxx-api.h:61-68](), [sherpa-onnx/c-api/cxx-api.h:79-82](), [sherpa-onnx/c-api/cxx-api.h:207-207](), [sherpa-onnx/csrc/offline-recognizer-impl.h:65]()

---

## 2. Model Architectures & Engines

| Term | Category | Description | Relevant Code |
| :--- | :--- | :--- | :--- |
| **Paraformer** | ASR | Non-autoregressive fast speech recognition model from Alibaba DAMO Academy. | `OnlineParaformerModelConfig` [sherpa-onnx/c-api/cxx-api.h:71-76]() |
| **Whisper** | ASR | OpenAI's robust sequence-to-sequence speech transcription model. | `OfflineWhisperModelConfig` [sherpa-onnx/csrc/CMakeLists.txt:96-97]() |
| **VITS** | TTS | Variational Inference with Adversarial Learning for End-to-End TTS. | `OfflineTts` configuration and backends [sherpa-onnx/c-api/c-api.cc:46-48]() |
| **Silero VAD** | VAD | High-performance neural Voice Activity Detector. | `VoiceActivityDetector` [sherpa-onnx/c-api/c-api.cc:42-44]() |
| **Ten VAD** | VAD | Lightweight efficiency-focused voice activity detector. | `VoiceActivityDetector` [sherpa-onnx/c-api/c-api.cc:42-44]() |
| **T-One CTC** | ASR | Online CTC model. | `OnlineToneCtcModelConfig` [sherpa-onnx/c-api/cxx-api.h:90-94]() |
| **DPDFNet** | Speech Enhancement | Deep Perceptual Feature Denoising Network for speech enhancement. | `OfflineSpeechDenoiserModelConfig` [sherpa-onnx/c-api/cxx-api.cc:17-30]() |
| **UVR** | Source Separation | Ultimate Vocal Remover for source separation. | `OfflineSourceSeparation` [sherpa-onnx/c-api/c-api.cc:31-31]() |
| **Spleeter** | Source Separation | Deezer's source separation library. | `OfflineSourceSeparation` [sherpa-onnx/c-api/c-api.cc:31-31]() |

Sources: [sherpa-onnx/c-api/c-api.cc:31-31](), [sherpa-onnx/c-api/c-api.cc:42-44](), [sherpa-onnx/c-api/c-api.cc:46-48](), [sherpa-onnx/c-api/cxx-api.cc:17-30](), [sherpa-onnx/c-api/cxx-api.h:71-76](), [sherpa-onnx/c-api/cxx-api.h:90-94](), [sherpa-onnx/csrc/CMakeLists.txt:96-97]()

---

## 3. System Architecture: Natural Language Space to Code Entity Space

The following diagrams bridge high-level user tasks to underlying C++ classes and C-API bindings for both ASR and TTS subsystems.

### Diagram: ASR Task Flow from Natural Language to Code Entities
```mermaid
graph TD
    UserAudioInput["UserAudioInput"] -- "WAV/PCM" --> SherpaOnnxOnlineStream["SherpaOnnxOnlineStream"]
    subgraph CppCoreSpace
        SherpaOnnxOnlineStream -- "AcceptWaveform" --> Features["Features"]
        Features -- "Inference" --> OnlineTransducerModel["OnlineTransducerModel"]
        OnlineTransducerModel -- "Logits" --> OnlineTransducerDecoder["OnlineTransducerDecoder"]
        OnlineTransducerDecoder -- "Token IDs" --> SymbolTable["SymbolTable"]
    end
    subgraph CApiLayer
        SymbolTable -- "Text Result" --> SherpaOnnxOnlineRecognizerResult["SherpaOnnxOnlineRecognizerResult"]
    end
    SherpaOnnxOnlineRecognizerResult -- "Final Transcription" --> NaturalLanguageText["NaturalLanguageText"]
```
Sources: [sherpa-onnx/c-api/c-api.cc:86-94](), [sherpa-onnx/c-api/c-api.h:188-193](), [sherpa-onnx/c-api/cxx-api.h:132-133]()

### Diagram: TTS Task Flow from Natural Language to Code Entities
```mermaid
graph TD
    NaturalLanguageText["NaturalLanguageText"] -- "Text Input" --> OfflineTts["OfflineTts"]
    subgraph CppTtsCore
        OfflineTts -- "Phonemization" --> TextFrontend["TextFrontend"]
        TextFrontend -- "Acoustic Model" --> OfflineTtsVitsImpl["OfflineTtsVitsImpl"]
        OfflineTtsVitsImpl -- "Mel Spectrogram" --> Vocoder["Vocoder"]
    end
    subgraph CApiLayerTts
        Vocoder -- "PCM Samples" --> SherpaOnnxGeneratedAudio["SherpaOnnxGeneratedAudio"]
    end
    SherpaOnnxGeneratedAudio -- "Audio Output" --> GeneratedAudioWaveform["GeneratedAudioWaveform"]
```
Sources: [sherpa-onnx/c-api/c-api.cc:46-48](), [sherpa-onnx/c-api/cxx-api.cc:32-51]()

---

## 4. Codebase Specific Terminology

### Stream
An object representing a single incremental processing session. It maintains recurrent hidden states, convolutional context, or transformer caches between successive audio chunks.
*   **Online**: `SherpaOnnxOnlineStream` [sherpa-onnx/c-api/c-api.h:81-85]()
*   **Offline**: `SherpaOnnxOfflineStream` [sherpa-onnx/c-api/c-api.cc:31-31]()

### Symbol Table
A mapping structure that translates integer token IDs output by neural network output layers back into human-readable string representations (characters, subwords, or BPE units).
*   **Implementation**: Configured via `tokens` property in `OnlineModelConfig` [sherpa-onnx/c-api/cxx-api.h:132-133]() and `SymbolTable` [sherpa-onnx/csrc/CMakeLists.txt:151-151]().

### Hotwords / Contextual Biasing
A biasing mechanism that dynamically increases decoding probabilities for domain-specific vocabulary items, names, or command phrases.
*   **Implementation**: Configured via `hotwords_file` and `hotwords_score` in `OnlineRecognizerConfig` [sherpa-onnx/c-api/cxx-api.h:200-210]().

### Endpointing
Heuristic-based detection of utterance termination, allowing the engine to trigger partial/final decodes or reset decoder states.
*   **Implementation**: Controlled by trailing silence rules such as `rule1_min_trailing_silence` [sherpa-onnx/c-api/c-api.cc:172-174]().

Sources: [sherpa-onnx/c-api/c-api.cc:31-31](), [sherpa-onnx/c-api/c-api.cc:172-174](), [sherpa-onnx/c-api/c-api.h:81-85](), [sherpa-onnx/c-api/cxx-api.h:132-133](), [sherpa-onnx/c-api/cxx-api.h:200-210](), [sherpa-onnx/csrc/CMakeLists.txt:151-151]()

---

## 5. Data Flow: Audio Processing Pipeline

This diagram illustrates how raw audio data travels from hardware inputs or file readers through preprocessing, voice activity detection, and recognition engines.

### Diagram: Audio Processing Pipeline Data Flow
```mermaid
graph LR
    subgraph InputLayer
        SherpaOnnxReadWave["SherpaOnnxReadWave"]
        PortAudioOrAlsa["PortAudioOrAlsa"]
    end
    subgraph ProcessingPipeline
        SherpaOnnxLinearResample["SherpaOnnxLinearResample"]
        CircularBuffer["CircularBuffer"]
        VoiceActivityDetector["VoiceActivityDetector"]
        OnlineRecognizer["OnlineRecognizer"]
    end
    SherpaOnnxReadWave --> SherpaOnnxLinearResample
    PortAudioOrAlsa --> SherpaOnnxLinearResample
    SherpaOnnxLinearResample --> CircularBuffer
    CircularBuffer --> VoiceActivityDetector
    VoiceActivityDetector -- "Speech Segments" --> OnlineRecognizer
    OnlineRecognizer --> SherpaOnnxOnlineRecognizerResult["SherpaOnnxOnlineRecognizerResult"]
```
Sources: [sherpa-onnx/c-api/c-api.cc:21-44]()

---

## 6. Abbreviations and Domain Terms

| Abbreviation | Full Term | Description | Relevant Code |
| :--- | :--- | :--- | :--- |
| **TTS** | Text-to-Speech | Synthesizing acoustic speech waveforms from input text. | `OfflineTts` [sherpa-onnx/c-api/c-api.cc:46-48]() |
| **VAD** | Voice Activity Detection | Distinguishing human speech segments from background noise. | `VoiceActivityDetector` [sherpa-onnx/c-api/c-api.cc:42-44]() |
| **KWS** | Keyword Spotting | Real-time trigger word detection. | `KeywordSpotter` [sherpa-onnx/c-api/c-api.cc:26-26]() |
| **BPE** | Byte Pair Encoding | Subword tokenization algorithm. | `OnlineModelConfig` [sherpa-onnx/c-api/cxx-api.h:142-144]() |
| **SLID** | Spoken Language Identification | Identifying the spoken language of an audio stream. | `SpokenLanguageIdentification` [sherpa-onnx/c-api/c-api.cc:39-39]() |
| **SD** | Speaker Diarization | Partitioning audio streams by speaker identity ("who spoke when"). | `OfflineSpeakerDiarization` [sherpa-onnx/c-api/c-api.cc:50-52]() |
| **SE** | Speech Enhancement | Improving the quality of speech by reducing noise or reverberation. | `OfflineSpeechDenoiser` [sherpa-onnx/c-api/c-api.cc:32-32]() |
| **SS** | Source Separation | Separating different audio sources from a mixed signal. | `OfflineSourceSeparation` [sherpa-onnx/c-api/c-api.cc:31-31]() |
| **AT** | Audio Tagging | Classifying audio events or content. | `AudioTagging` [sherpa-onnx/c-api/c-api.cc:21-21]() |

Sources: [sherpa-onnx/c-api/c-api.cc:21-52](), [sherpa-onnx/c-api/cxx-api.h:142-144]()

---

## 7. Build System & Platform Terms

*   **JNI**: Java Native Interface bridge enabling Android and JVM language integration.
*   **WASM**: WebAssembly target enabling execution inside web browsers and Node.js [sherpa-onnx/c-api/c-api.cc:72-84]().
*   **NPU Backends**: Specialized hardware accelerators including Rockchip RKNN, Qualcomm QNN, and Ascend NPU integration [sherpa-onnx/c-api/c-api.cc:140-142]().
*   **MoveOnly**: C++ RAII wrapper template managing unique ownership of opaque C handles [sherpa-onnx/c-api/cxx-api.h:50-55]().
*   **Execution Provider**: ONNX Runtime hardware execution interface backend (e.g., `cpu`, `cuda`, `coreml`) [sherpa-onnx/c-api/c-api.cc:140-145]().

Sources: [sherpa-onnx/c-api/c-api.cc:72-84](), [sherpa-onnx/c-api/c-api.cc:140-145](), [sherpa-onnx/c-api/cxx-api.h:50-55]()