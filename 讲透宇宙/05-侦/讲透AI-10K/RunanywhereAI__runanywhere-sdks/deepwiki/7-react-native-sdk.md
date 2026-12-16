<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 7 React Native SDK · fetched 2026-11-19 -->

# React Native SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/runanywhere-commons/VERSION](sdk/runanywhere-commons/VERSION)
- [sdk/runanywhere-commons/VERSIONS](sdk/runanywhere-commons/VERSIONS)
- [sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere/pubspec.yaml)
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere_llamacpp/pubspec.yaml)
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml](sdk/runanywhere-flutter/packages/runanywhere_onnx/pubspec.yaml)
- [sdk/runanywhere-react-native/package.json](sdk/runanywhere-react-native/package.json)
- [sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore+Voice.cpp](sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore+Voice.cpp)
- [sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.cpp](sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.cpp)
- [sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.hpp](sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.hpp)
- [sdk/runanywhere-react-native/packages/core/nitrogen/generated/shared/c++/HybridRunAnywhereCoreSpec.cpp](sdk/runanywhere-react-native/packages/core/nitrogen/generated/shared/c++/HybridRunAnywhereCoreSpec.cpp)
- [sdk/runanywhere-react-native/packages/core/nitrogen/generated/shared/c++/HybridRunAnywhereCoreSpec.hpp](sdk/runanywhere-react-native/packages/core/nitrogen/generated/shared/c++/HybridRunAnywhereCoreSpec.hpp)
- [sdk/runanywhere-react-native/packages/core/package.json](sdk/runanywhere-react-native/packages/core/package.json)
- [sdk/runanywhere-react-native/packages/core/src/Public/Extensions/Diffusion/RunAnywhere+Diffusion.ts](sdk/runanywhere-react-native/packages/core/src/Public/Extensions/Diffusion/RunAnywhere+Diffusion.ts)
- [sdk/runanywhere-react-native/packages/core/src/Public/RunAnywhere.ts](sdk/runanywhere-react-native/packages/core/src/Public/RunAnywhere.ts)
- [sdk/runanywhere-react-native/packages/core/src/index.ts](sdk/runanywhere-react-native/packages/core/src/index.ts)
- [sdk/runanywhere-react-native/packages/core/src/specs/RunAnywhereCore.nitro.ts](sdk/runanywhere-react-native/packages/core/src/specs/RunAnywhereCore.nitro.ts)
- [sdk/runanywhere-react-native/packages/llamacpp/package.json](sdk/runanywhere-react-native/packages/llamacpp/package.json)
- [sdk/runanywhere-react-native/packages/onnx/package.json](sdk/runanywhere-react-native/packages/onnx/package.json)
- [sdk/runanywhere-web/package.json](sdk/runanywhere-web/package.json)
- [sdk/runanywhere-web/packages/core/package.json](sdk/runanywhere-web/packages/core/package.json)
- [sdk/runanywhere-web/packages/llamacpp/package.json](sdk/runanywhere-web/packages/llamacpp/package.json)
- [sdk/runanywhere-web/packages/onnx/package.json](sdk/runanywhere-web/packages/onnx/package.json)

</details>



## Purpose and Scope

This document covers the React Native SDK implementation for cross-platform mobile development with on-device AI. The SDK provides TypeScript/JavaScript APIs that bridge to the native C++ core via **React Native Nitro Modules**, enabling LLM inference, speech recognition, text-to-speech, and integrated voice assistants on both iOS and Android.

The React Native SDK is built as a thin wrapper over the native commons [sdk/runanywhere-react-native/packages/core/src/Public/RunAnywhere.ts:1-8](). All heavy business logic resides in the shared C++ layer [sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.cpp:1-5]().

For platform-specific details, see:
- [Package Structure](#7.1) — Organization of TypeScript bindings, Nitro specs, and native module bridges.
- [Initialization and Usage](#7.2) — Two-phase initialization, module registration, and API usage patterns.
- [Native Library Management](#7.3) — Management of native dependencies via CocoaPods and Gradle.

---

## Multi-Package Architecture

The React Native SDK uses a monorepo multi-package architecture [sdk/runanywhere-react-native/package.json:1-9](). This allows developers to include only the inference backends they need, reducing the final application binary size.

```mermaid
graph TB
    subgraph "React Native Application"
        App["App.tsx"]
    end
    
    subgraph "SDK Packages (@runanywhere/*)"
        Core["core<br/>(Nitro Spec + Public API)"]
        LlamaCPP["llamacpp<br/>(LLM Backend)"]
        ONNX["onnx<br/>(STT/TTS/VAD Backend)"]
        QHexRT["qhexrt<br/>(NPU Backend)"]
    end
    
    subgraph "Nitro Bridge Layer"
        Nitrogen["Nitrogen Generated<br/>C++ Hybrid Objects"]
        Spec["RunAnywhereCore.nitro.ts"]
    end
    
    subgraph "Native C++ Layer"
        HybridCore["HybridRunAnywhereCore.cpp"]
        RACommons["RACommons C++ Core"]
    end
    
    App --> Core
    App --> LlamaCPP
    App --> ONNX
    
    Core --> Spec
    Spec --> Nitrogen
    Nitrogen --> HybridCore
    HybridCore --> RACommons
    
    LlamaCPP -.->|"Registers Backend"| RACommons
    ONNX -.->|"Registers Backend"| RACommons
```
**Sources:** [sdk/runanywhere-react-native/package.json:1-9](), [sdk/runanywhere-react-native/packages/core/package.json:1-4](), [sdk/runanywhere-react-native/packages/core/src/specs/RunAnywhereCore.nitro.ts:1-24]()

### Package Responsibilities

| Package | Purpose | Key Code Entities |
|---------|---------|-------------------|
| `@runanywhere/core` | Main SDK entry point and Nitro spec definitions. | `RunAnywhere.ts`, `RunAnywhereCore.nitro.ts` |
| `@runanywhere/llamacpp` | Llama.cpp backend for GGUF model inference. | `LlamaCppPlugin` |
| `@runanywhere/onnx` | ONNX Runtime backend for speech and vision. | `OnnxPlugin` |
| `@runanywhere/qhexrt` | Qualcomm Hexagon NPU acceleration. | `QHexRTPlugin` |

**Sources:** [sdk/runanywhere-react-native/packages/core/package.json:1-4](), [sdk/runanywhere-react-native/packages/onnx/package.json:1-4](), [sdk/runanywhere-react-native/packages/llamacpp/package.json:1-4]()

---

## Bridge Implementation: Nitro Modules

The SDK leverages **Nitro Modules** to provide a high-performance, type-safe bridge between JavaScript and C++ [sdk/runanywhere-react-native/packages/core/package.json:106-109](). Unlike legacy React Native modules, Nitro uses `nitrogen` to generate C++ Hybrid Objects from TypeScript specs [sdk/runanywhere-react-native/packages/core/src/specs/RunAnywhereCore.nitro.ts:25-39]().

### The Hybrid Object Pattern

The core interface is defined in `RunAnywhereCore.nitro.ts` [sdk/runanywhere-react-native/packages/core/src/specs/RunAnywhereCore.nitro.ts:36-39](). This spec is implemented by `HybridRunAnywhereCore` in C++ [sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.hpp:1-10]().

```mermaid
classDiagram
    class RunAnywhereCore {
        <<interface>>
        +initialize(configJson) Promise~bool~
        +completeServicesInitialization() Promise~ArrayBuffer~
        +destroy() Promise~void~
        +getAvailableModelsProto() Promise~ArrayBuffer~
    }
    
    class HybridRunAnywhereCore {
        +initialize(string configJson)
        +destroy()
        -initMutex_ mutex
        -InitBridge initBridge
    }
    
    RunAnywhereCore <|.. HybridRunAnywhereCore : "Implements via Nitrogen"
    HybridRunAnywhereCore --> InitBridge : "Calls Native Commons"
```
**Sources:** [sdk/runanywhere-react-native/packages/core/src/specs/RunAnywhereCore.nitro.ts:36-74](), [sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.cpp:44-62]()

### Key Bridge Features
- **Zero-Copy Buffers**: Uses `ArrayBuffer` for passing Protobuf-encoded data between JS and C++ without expensive serialization [sdk/runanywhere-react-native/packages/core/src/specs/RunAnywhereCore.nitro.ts:60-61]().
- **Async Promises**: Native methods return `std::shared_ptr<Promise<T>>` which resolve to JavaScript Promises [sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.cpp:61-63]().
- **Platform Transports**: Automatically registers platform-specific HTTP transports (URLSession on iOS, OkHttp on Android) during initialization [sdk/runanywhere-react-native/packages/core/cpp/HybridRunAnywhereCore.cpp:68-77]().

---

## Dependency Management

The React Native SDK centralizes its native dependency versions in the `VERSIONS` file at the root of the commons layer [sdk/runanywhere-commons/VERSIONS:1-4]().

- **Android**: Managed via Gradle. Minimum SDK version is 24 [sdk/runanywhere-commons/VERSIONS:27](). Native libraries are downloaded using a custom `downloadNativeLibs` task [sdk/runanywhere-react-native/package.json:29]().
- **iOS**: Managed via CocoaPods. Deployment target is iOS 17.5 [sdk/runanywhere-commons/VERSIONS:23]().
- **Build Tools**: Requires Node 24+ [sdk/runanywhere-commons/VERSIONS:58]() and CMake 3.24+ [sdk/runanywhere-commons/VERSIONS:130]().

For details on how these are linked into projects, see [Native Library Management](#7.3).

---

## Core API Entry Point

The `RunAnywhere` class in `@runanywhere/core` provides the public surface for React Native developers [sdk/runanywhere-react-native/packages/core/src/Public/RunAnywhere.ts:1-15](). It manages:
1. **Lifecycle**: Initialization states and cleanup [sdk/runanywhere-react-native/packages/core/src/Public/RunAnywhere.ts:81-96]().
2. **Capability Extensions**: Modular APIs for Text Generation, STT, TTS, and VLM [sdk/runanywhere-react-native/packages/core/src/Public/RunAnywhere.ts:46-66]().
3. **Protobuf Wire**: Ensures proper text encoding for the binary ABI [sdk/runanywhere-react-native/packages/core/src/Public/RunAnywhere.ts:12]().

For usage patterns, see [Initialization and Usage](#7.2).

**Sources:** [sdk/runanywhere-react-native/packages/core/src/Public/RunAnywhere.ts:1-75](), [sdk/runanywhere-react-native/packages/core/src/specs/RunAnywhereCore.nitro.ts:1-24]()

---

