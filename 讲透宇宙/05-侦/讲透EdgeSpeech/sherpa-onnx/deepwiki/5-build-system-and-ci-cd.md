<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/sherpa-onnx · page 5 Build System and CI/CD · fetched 2026-11-25 -->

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

