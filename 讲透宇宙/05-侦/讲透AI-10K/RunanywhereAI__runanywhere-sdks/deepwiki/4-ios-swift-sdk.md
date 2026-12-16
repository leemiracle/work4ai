<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 4 iOS/Swift SDK · fetched 2026-11-19 -->

# iOS/Swift SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Package.resolved](Package.resolved)
- [examples/ios/RunAnywhereAI/Package.resolved](examples/ios/RunAnywhereAI/Package.resolved)
- [examples/ios/RunAnywhereAI/Package.swift](examples/ios/RunAnywhereAI/Package.swift)
- [examples/ios/RunAnywhereAI/RunAnywhereAI.xcodeproj/project.pbxproj](examples/ios/RunAnywhereAI/RunAnywhereAI.xcodeproj/project.pbxproj)
- [examples/ios/RunAnywhereAI/RunAnywhereAI.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved](examples/ios/RunAnywhereAI/RunAnywhereAI.xcodeproj/project.xcworkspace/xcshareddata/swiftpm/Package.resolved)
- [examples/ios/RunAnywhereAI/RunAnywhereAI/RunAnywhereAI.entitlements](examples/ios/RunAnywhereAI/RunAnywhereAI/RunAnywhereAI.entitlements)
- [jitpack.yml](jitpack.yml)
- [sdk/runanywhere-flutter/AGENTS.md](sdk/runanywhere-flutter/AGENTS.md)
- [sdk/runanywhere-flutter/README.md](sdk/runanywhere-flutter/README.md)
- [sdk/runanywhere-flutter/docs/Documentation.md](sdk/runanywhere-flutter/docs/Documentation.md)
- [sdk/runanywhere-flutter/packages/runanywhere/README.md](sdk/runanywhere-flutter/packages/runanywhere/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/README.md](sdk/runanywhere-flutter/packages/runanywhere_llamacpp/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere_mlx/README.md](sdk/runanywhere-flutter/packages/runanywhere_mlx/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/README.md](sdk/runanywhere-flutter/packages/runanywhere_onnx/README.md)
- [sdk/runanywhere-kotlin/README.md](sdk/runanywhere-kotlin/README.md)
- [sdk/runanywhere-kotlin/build.gradle.kts](sdk/runanywhere-kotlin/build.gradle.kts)
- [sdk/runanywhere-kotlin/docs/Documentation.md](sdk/runanywhere-kotlin/docs/Documentation.md)
- [sdk/runanywhere-kotlin/modules/runanywhere-core-llamacpp/build.gradle.kts](sdk/runanywhere-kotlin/modules/runanywhere-core-llamacpp/build.gradle.kts)
- [sdk/runanywhere-kotlin/modules/runanywhere-core-onnx/build.gradle.kts](sdk/runanywhere-kotlin/modules/runanywhere-core-onnx/build.gradle.kts)
- [sdk/runanywhere-kotlin/modules/runanywhere-core-qhexrt/build.gradle.kts](sdk/runanywhere-kotlin/modules/runanywhere-core-qhexrt/build.gradle.kts)
- [sdk/runanywhere-react-native/AGENTS.md](sdk/runanywhere-react-native/AGENTS.md)
- [sdk/runanywhere-react-native/packages/mlx/README.md](sdk/runanywhere-react-native/packages/mlx/README.md)
- [sdk/runanywhere-swift/ARCHITECTURE.md](sdk/runanywhere-swift/ARCHITECTURE.md)
- [sdk/runanywhere-swift/Package.resolved](sdk/runanywhere-swift/Package.resolved)
- [sdk/runanywhere-swift/Package.swift](sdk/runanywhere-swift/Package.swift)
- [sdk/runanywhere-swift/Sources/LlamaCPPRuntime/README.md](sdk/runanywhere-swift/Sources/LlamaCPPRuntime/README.md)
- [sdk/runanywhere-swift/Sources/ONNXRuntime/README.md](sdk/runanywhere-swift/Sources/ONNXRuntime/README.md)

</details>



The iOS/Swift SDK is a Swift Package Manager-based distribution of the RunAnywhere SDK for iOS, macOS, and visionOS platforms. It provides idiomatic Swift APIs that wrap the RACommons C++ core and backend modules, exposing on-device AI capabilities through async/await patterns, Combine publishers, and SwiftUI-friendly interfaces.

For details about the underlying C++ architecture, see [Native Commons Layer](#3). For Android platform integration, see [Android/Kotlin SDK](#5). For web platform integration, see [Web SDK](#6).

---

## Package Structure and Distribution

The Swift SDK is distributed as a Swift Package containing four main products: `RunAnywhere` (core), `RunAnywhereONNX` (STT/TTS/VAD), `RunAnywhereLlamaCPP` (LLM), and `RunAnywhereMLX` (Apple Silicon optimized inference). Each product is a Swift module that depends on binary XCFrameworks or native Swift dependencies.

### Package Products

| Product | Purpose | Dependencies |
|---------|---------|--------------|
| `RunAnywhere` | Core SDK with initialization, model management, events | `RACommons.xcframework` |
| `RunAnywhereONNX` | Speech-to-text, text-to-speech, voice activity detection | `RABackendONNX.xcframework`, `onnxruntime.xcframework`, `SherpaONNX` |
| `RunAnywhereLlamaCPP` | LLM/VLM text generation with GGUF models | `RABackendLLAMACPP.xcframework` |
| `RunAnywhereMLX` | Apple MLX-optimized inference for LLM/STT/TTS | `mlx-swift`, `mlx-swift-lm`, `mlx-audio-swift` |

Sources: [sdk/runanywhere-swift/Package.swift:49-71](), [examples/ios/RunAnywhereAI/Package.swift:48-58]()

### Package Dependency Graph

```mermaid
graph TB
    App["iOS Application"]
    
    subgraph "Swift Package Products"
        Core["RunAnywhere<br/>(Swift Module)"]
        ONNX["RunAnywhereONNX<br/>(Swift Module)"]
        LlamaCPP["RunAnywhereLlamaCPP<br/>(Swift Module)"]
        MLX["RunAnywhereMLX<br/>(Swift Module)"]
    end
    
    subgraph "C Bridge Modules"
        CRACommons["CRACommons<br/>(C Headers)"]
        ONNXBackend["ONNXBackend<br/>(C Headers)"]
        LlamaCPPBackend["LlamaCPPBackend<br/>(C Headers)"]
    end
    
    subgraph "Binary XCFrameworks"
        RACommonsBin["RACommons.xcframework"]
        RABackendONNXBin["RABackendONNX.xcframework"]
        RABackendLlamaCPPBin["RABackendLLAMACPP.xcframework"]
    end
    
    subgraph "Swift Dependencies"
        Crypto["swift-crypto"]
        Files["JohnSundell/Files"]
        DeviceKit["DeviceKit"]
        Protobuf["swift-protobuf"]
        MLXSwift["mlx-swift (PrismML)"]
        MLXLM["mlx-swift-lm"]
        MLXAudio["mlx-audio-swift"]
        Transformers["swift-transformers"]
    end
    
    App --> Core
    App --> ONNX
    App --> LlamaCPP
    App --> MLX
    
    Core --> CRACommons
    Core --> Crypto
    Core --> Files
    Core --> DeviceKit
    Core --> Protobuf
    
    ONNX --> Core
    ONNX --> ONNXBackend
    
    LlamaCPP --> Core
    LlamaCPP --> LlamaCPPBackend
    
    MLX --> Core
    MLX --> MLXSwift
    MLX --> MLXLM
    MLX --> MLXAudio
    MLX --> Transformers
    
    CRACommons --> RACommonsBin
    ONNXBackend --> RABackendONNXBin
    LlamaCPPBackend --> RABackendLlamaCPPBin
```

Sources: [sdk/runanywhere-swift/Package.swift:72-140]()

---

## Platform Support and Requirements

### Supported Platforms

| Platform | Minimum Version | Deployment Targets |
|----------|----------------|-------------------|
| iOS | 17.5+ | iPhone, iPad |
| macOS | 14.5+ | Apple Silicon, Intel |
| visionOS | 2.0+ | Vision Pro |

Sources: [sdk/runanywhere-swift/Package.swift:46-47](), [examples/ios/RunAnywhereAI/Package.swift:25-26]()

### Runtime Dependencies

The SDK links against system frameworks and native libraries:

**Core SDK:**
- `libc++.tbd` (C++ standard library)
- `libarchive.tbd` (Model extraction)
- `libbz2.tbd` (Compression)

**LlamaCPP / ONNX Backends:**
- `Accelerate.framework` (Vectorized operations)
- `Metal.framework` (GPU acceleration for LLMs)

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI.xcodeproj/project.pbxproj:72-84]()

---

## Core Architecture Overview

The Swift SDK follows a layered architecture where Swift code provides idiomatic APIs while delegating core functionality to the C++ layer via a C bridge interface (`CRACommons`).

### Key Components

**`RunAnywhere` (Main Entry Point)**

The `RunAnywhere` singleton provides the primary public API. It manages SDK lifecycle and delegates to specialized services.

Key responsibilities:
- SDK initialization (two-phase pattern)
- Access to `ModelManager` and generation capabilities
- Coordination between the C++ core and Swift runtime

Sources: [sdk/runanywhere-swift/ARCHITECTURE.md]()

**`CppBridge` (C++ Integration)**

Actor-based bridge providing type-safe Swift interfaces to C++ functions. It handles:
- Type conversion between Swift types and Protobuf-encoded ABI buffers.
- Thread safety via Swift actors to prevent blocking the Main thread.
- Error mapping from C++ result codes to Swift `Error` types.

Sources: [sdk/runanywhere-swift/ARCHITECTURE.md]()

---

## Initialization and Configuration

The SDK uses a two-phase initialization pattern to ensure the core is ready immediately while heavy services (like model discovery and authentication) load asynchronously.

1.  **Phase 1 (Sync):** Sets up the `CRACommons` bridge, logging, and basic configuration.
2.  **Phase 2 (Async):** Initializes backend services, performs device registration, and bootstraps the model catalog.

For detailed steps and code examples, see [Initialization and Configuration](#4.2).

---

## Capability Modules

The SDK is modular; developers link only the backends they need to minimize binary size.

### Model Management
Handles model registration, downloading with progress tracking, and hardware-aware loading (e.g., filtering NPU vs GPU models).
For details, see [Model Management](#4.3).

### Text Generation
Provides LLM APIs supporting streaming, structured output (JSON), and tool calling. Supports GGUF (via llama.cpp) and MLX formats.
For details, see [Text Generation](#4.4).

### Voice Pipeline
An integrated pipeline for Voice Assistants. Orchestrates:
- **VAD:** Voice Activity Detection.
- **STT:** Speech-to-Text (Whisper/Sherpa).
- **TTS:** Text-to-Speech (Piper/MLX).
For details, see [Voice Pipeline](#4.5).

### Vision Language Models (VLM)
Enables multi-modal inference, allowing the model to "see" images via camera integration or photo library.
For details, see [Vision Language Models](#4.6).

---

## Build and Release

The SDK is built using a unified script that produces XCFrameworks for all Apple platforms. It supports both local development (linking to sibling directories) and remote distribution (SPM downloading binaries from GitHub).

For build instructions and release workflows, see [Build and Release](#4.7).

Sources: [sdk/runanywhere-swift/Package.swift:5-20]()

---

