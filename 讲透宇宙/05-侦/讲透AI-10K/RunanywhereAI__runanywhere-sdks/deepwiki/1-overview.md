<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Package.swift](Package.swift)
- [README.md](README.md)
- [examples/flutter/RunAnywhereAI/README.md](examples/flutter/RunAnywhereAI/README.md)
- [examples/ios/RunAnywhereAI/AGENTS.md](examples/ios/RunAnywhereAI/AGENTS.md)
- [examples/ios/RunAnywhereAI/README.md](examples/ios/RunAnywhereAI/README.md)
- [examples/ios/RunAnywhereAI/RunAnywhereExportedSymbols.txt](examples/ios/RunAnywhereAI/RunAnywhereExportedSymbols.txt)
- [examples/ios/RunAnywhereAI/docs/RELEASE_INSTRUCTIONS.md](examples/ios/RunAnywhereAI/docs/RELEASE_INSTRUCTIONS.md)
- [examples/react-native/RunAnywhereAI/README.md](examples/react-native/RunAnywhereAI/README.md)
- [sdk/runanywhere-commons/README.md](sdk/runanywhere-commons/README.md)
- [sdk/runanywhere-commons/docs/DEVELOPMENT.md](sdk/runanywhere-commons/docs/DEVELOPMENT.md)
- [sdk/runanywhere-flutter/docs/ARCHITECTURE.md](sdk/runanywhere-flutter/docs/ARCHITECTURE.md)
- [sdk/runanywhere-flutter/packages/runanywhere/ios/runanywhere/Package.swift](sdk/runanywhere-flutter/packages/runanywhere/ios/runanywhere/Package.swift)
- [sdk/runanywhere-flutter/packages/runanywhere/ios/runanywhere/Sources/runanywhere/RunAnywherePlugin.swift](sdk/runanywhere-flutter/packages/runanywhere/ios/runanywhere/Sources/runanywhere/RunAnywherePlugin.swift)
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/ios/runanywhere_llamacpp/Package.swift](sdk/runanywhere-flutter/packages/runanywhere_llamacpp/ios/runanywhere_llamacpp/Package.swift)
- [sdk/runanywhere-flutter/packages/runanywhere_mlx/ios/runanywhere_mlx.podspec](sdk/runanywhere-flutter/packages/runanywhere_mlx/ios/runanywhere_mlx.podspec)
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/ios/runanywhere_onnx/Package.swift](sdk/runanywhere-flutter/packages/runanywhere_onnx/ios/runanywhere_onnx/Package.swift)
- [sdk/runanywhere-kotlin/gradle.properties](sdk/runanywhere-kotlin/gradle.properties)
- [sdk/runanywhere-swift/README.md](sdk/runanywhere-swift/README.md)
- [sdk/runanywhere-swift/VERSION](sdk/runanywhere-swift/VERSION)
- [sdk/runanywhere-swift/docs/DEVELOPMENT.md](sdk/runanywhere-swift/docs/DEVELOPMENT.md)

</details>



This page provides a high-level introduction to the RunAnywhere SDK repository, explaining its purpose as a multi-platform on-device AI SDK and summarizing the key components, architecture, and distribution mechanisms.

For detailed information about specific components:
- Repository structure and directory organization: see [Repository Structure](#1.1)
- Quick start guides for each platform: see [Quick Start](#1.2)
- Detailed architecture patterns: see [Architecture Overview](#1.3)

---

## Purpose and Scope

The RunAnywhere SDK repository (`runanywhere-sdks`) is a monorepo containing SDKs, native libraries, example applications, and build infrastructure for on-device AI inference across iOS, macOS, visionOS, Android, Web (browser), React Native, Flutter, Python, and Electron platforms. All AI processing runs locally on the device without requiring network connectivity, ensuring privacy and low latency.

The repository provides AI capabilities through modular backend components:
- **LLM Text Generation**: GGUF model inference via `llama.cpp` backend (`RABackendLLAMACPP`) [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/ios/runanywhere_llamacpp/Package.swift:24-27]()
- **Apple MLX**: Native LLM, VLM, and Speech capabilities on Apple Silicon via `RunAnywhereMLX` [Package.swift:156-160]()
- **Speech-to-Text**: Whisper/Moonshine transcription via Sherpa-ONNX backend (`RABackendONNX` / `RABackendSherpa`) [sdk/runanywhere-flutter/packages/runanywhere_onnx/ios/runanywhere_onnx/Package.swift:24-31]()
- **Text-to-Speech**: Neural voice synthesis (Piper, Kokoro) via ONNX and system TTS APIs [sdk/runanywhere-swift/README.md:113-119]()
- **Image Generation**: Stable Diffusion via Core ML (`RABackendNeuRT`) [sdk/runanywhere-flutter/packages/runanywhere_onnx/ios/runanywhere_onnx/Package.swift:37-40]()

**Architecture**: All platform SDKs share a common C++ core library (`RACommons`) that provides service registry, event bus, model management, and platform abstraction. Platform-specific SDKs wrap this core with idiomatic APIs.

**Sources**: [README.md:1-51](), [Package.swift:5-26](), [CLAUDE.md:69-71]()

---

## Repository Structure

**Monorepo Directory Structure**

```mermaid
graph TB
    subgraph "Root Configuration"
        README["README.md"]
        PackageSwift["Package.swift<br/>(SPM for Apple platforms)"]
        CLAUDE["CLAUDE.md / AGENTS.md<br/>(AI context & rules)"]
    end
    
    subgraph "sdk/ (Core & Bindings)"
        Commons["runanywhere-commons/<br/>(C++ Core)"]
        SwiftSDK["runanywhere-swift/<br/>(iOS/macOS SDK)"]
        KotlinSDK["runanywhere-kotlin/<br/>(Android SDK)"]
        FlutterSDK["runanywhere-flutter/<br/>(Multi-package Dart SDK)"]
        WebSDK["runanywhere-web/<br/>(TypeScript/WASM SDK)"]
    end
    
    subgraph "Native Backends (Binaries)"
        LlamaCPP["RABackendLLAMACPP<br/>(llama.cpp GGUF)"]
        ONNX["RABackendONNX / Sherpa<br/>(Speech/TTS)"]
        MLX["RABackendMLX<br/>(Apple Silicon Native)"]
        NeuRT["RABackendNeuRT<br/>(Core ML / ANE)"]
    end
    
    subgraph "Example Applications"
        iOSApp["examples/ios/RunAnywhereAI/"]
        AndroidApp["examples/android/RunAnywhereAI/"]
        FlutterApp["examples/flutter/RunAnywhereAI/"]
        WebApp["examples/web/RunAnywhereAI/"]
    end
    
    Commons --> SwiftSDK
    Commons --> KotlinSDK
    Commons --> FlutterSDK
    
    LlamaCPP -.-> SwiftSDK
    ONNX -.-> SwiftSDK
    MLX -.-> SwiftSDK
    
    SwiftSDK --> iOSApp
    KotlinSDK --> AndroidApp
    FlutterSDK --> FlutterApp
```

**Key Components**:

| Component | Path | Primary Files | Purpose |
|-----------|------|--------------|---------|
| **Commons (C++ Core)** | `sdk/runanywhere-commons/` | `VERSION`, `include/rac/`, `src/` | Cross-platform logic, model lifecycle, inference routing [CLAUDE.md:43-50]() |
| **Swift SDK** | `sdk/runanywhere-swift/` | `Sources/RunAnywhere/`, `Package.swift` | iOS/macOS/visionOS wrapper for Apple platforms [Package.swift:117-133]() |
| **Kotlin SDK** | `sdk/runanywhere-kotlin/` | `src/commonMain/`, `build.gradle.kts` | Android/JVM SDK with JNI bridge to RACommons [sdk/runanywhere-kotlin/gradle.properties:1-15]() |
| **Flutter SDK** | `sdk/runanywhere-flutter/` | `packages/runanywhere/`, `pubspec.yaml` | Multi-package SDK using Dart FFI to RACommons [sdk/runanywhere-flutter/packages/runanywhere/ios/runanywhere/Package.swift:1-40]() |
| **LlamaCPP Backend** | `sdk/runanywhere-commons/src/backends/llamacpp/` | `rac_llm_llamacpp.cpp` | LLM inference using GGUF models [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/ios/runanywhere_llamacpp/Package.swift:24-27]() |
| **MLX Backend** | `sdk/runanywhere-commons/src/backends/mlx/` | `rac_backend_mlx.cpp` | Apple-native LLM/VLM/STT/TTS [sdk/runanywhere-flutter/packages/runanywhere_mlx/ios/runanywhere_mlx.podspec:26-35]() |
| **Example Apps** | `examples/` | `ios/RunAnywhereAI/`, `android/RunAnywhereAI/` | Production-ready reference implementations [examples/ios/RunAnywhereAI/README.md:21-23]() |

**Sources**: [README.md:113-115](), [CLAUDE.md:75-85](), [Package.swift:117-160]()

---

## Multi-Platform Architecture

The SDK follows a strict layering rule: logic must live at the lowest layer that can serve all consumers.

**Cross-Platform Architecture with Code Entity Mapping**

```mermaid
graph TB
    subgraph "App Layer"
        iOS["RunAnywhereAI iOS<br/>SwiftUI / Observation"]
        Android["RunAnywhereAI Android<br/>Compose / Coroutines"]
    end
    
    subgraph "Platform SDK (Swift/Kotlin/Dart)"
        SwiftAPI["RunAnywhere.swift<br/>initialize()<br/>loadModel()<br/>generate()"]
        KotlinAPI["RunAnywhere.kt<br/>initialize()<br/>downloadModel()"]
    end
    
    subgraph "Bridge Layer"
        SwiftBridge["CppBridge.swift<br/>Native proto ABI calls"]
        JNI["rac_jni.cpp<br/>JNI Bridge Layer"]
    end
    
    subgraph "C++ Core (RACommons)"
        Registry["rac_service_registry<br/>Capability Routing"]
        Lifecycle["Model Lifecycle<br/>Registry Management"]
        Adapter["rac_platform_adapter_t<br/>HTTP / File / Audio I/O"]
    end
    
    subgraph "Engines (Backends)"
        LlamaCPP["llama.cpp<br/>GGUF / Metal / CUDA"]
        ONNX["Sherpa-ONNX<br/>Whisper / Piper"]
        MLX["Apple MLX<br/>Neural Engine / GPU"]
        NeuRT["QHexRT / NeuRT<br/>Hexagon NPU / ANE"]
    end
    
    iOS --> SwiftAPI
    Android --> KotlinAPI
    
    SwiftAPI --> SwiftBridge
    KotlinAPI --> JNI
    
    SwiftBridge --> Registry
    JNI --> Registry
    
    Registry --> LlamaCPP
    Registry --> ONNX
    Registry --> MLX
    Registry --> NeuRT
```

**Key Architecture Patterns**:

1. **Logic Centralization**: Cross-platform logic (model lifecycle, RAG session management, inference routing) belongs in **C++ commons** (`sdk/runanywhere-commons/`) [CLAUDE.md:43-50]().
2. **Platform Adapters**: Platform-specific I/O (iOS Keychain, Android Keystore, Web OPFS) belongs in the platform SDK layer [CLAUDE.md:51-52]().
3. **Canonical Reference**: The iOS SDK implementation is the canonical source of truth for business logic patterns when behavior is ambiguous [CLAUDE.md:63-65]().
4. **Protobuf IDL**: A single source of truth for type-safe communication between platforms and the C++ core.

**Sources**: [CLAUDE.md:43-65](), [README.md:28-31]()

---

## Distribution and Versioning

The SDK is distributed as pre-compiled binaries to ensure consistent performance and avoid massive build times for consumers.

| Platform | Distribution Mechanism | Versioning Source |
|----------|------------------------|-------------------|
| **iOS / macOS** | Swift Package Manager (SPM) | `Package.swift` [Package.swift:92]() |
| **Android** | Maven / JitPack | `gradle.properties` [sdk/runanywhere-kotlin/gradle.properties:14]() |
| **Flutter** | Pub.dev / Multi-package | `pubspec.yaml` [sdk/runanywhere-flutter/packages/runanywhere/ios/runanywhere/Package.swift:6]() |
| **CLI (rcli)** | Homebrew Tap | `rcli` Formula [README.md:109]() |

**Binary Distribution Details**:
- **XCFrameworks**: For Apple platforms, binaries are hosted as checksum-verified archives on GitHub releases [Package.swift:11-15]().
- **Local Development**: Contributors can toggle `RUNANYWHERE_USE_LOCAL_NATIVES=1` to use on-disk binaries instead of remote ones [Package.swift:32-34]().
- **Shared Versioning**: The current SDK version (e.g., `0.20.12`) is synchronized across all platform manifests [sdk/runanywhere-swift/VERSION:1]().

**Sources**: [Package.swift:28-48](), [README.md:88-113](), [sdk/runanywhere-kotlin/gradle.properties:12-14]()

---

## Getting Started

### For SDK Consumers

Install the SDK for your platform:

**Python**:
```bash
pip install runanywhere
```

**Swift (SPM)**:
Add `https://github.com/RunanywhereAI/runanywhere-sdks` in Xcode and select the `RunAnywhere` product plus desired backends (e.g., `RunAnywhereLlamaCPP`) [sdk/runanywhere-swift/README.md:27-41]().

**CLI**:
```bash
brew install runanywhere-ai/tap/rcli
```

### For SDK Contributors

Building the SDK requires generating the native core first.

1. **Clone the monorepo**: `git clone https://github.com/RunanywhereAI/runanywhere-sdks.git`
2. **Build Native Core (iOS example)**:
   ```bash
   ./sdk/runanywhere-swift/scripts/build-core-xcframework.sh
   ```
3. **Open Example App**: Open `examples/ios/RunAnywhereAI/RunAnywhereAI.xcodeproj` and ensure `RUNANYWHERE_USE_LOCAL_NATIVES=1` is set [examples/ios/RunAnywhereAI/README.md:48-54]().

For detailed instructions, see [Quick Start](#1.2).

**Sources**: [README.md:94-110](), [examples/ios/RunAnywhereAI/README.md:48-54](), [sdk/runanywhere-swift/README.md:27-41]()

---

