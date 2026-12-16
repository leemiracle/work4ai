<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 8 Flutter SDK · fetched 2026-11-19 -->

# Flutter SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/oss-keyless-telemetry.yml](.github/workflows/oss-keyless-telemetry.yml)
- [sdk/runanywhere-flutter/AGENTS.md](sdk/runanywhere-flutter/AGENTS.md)
- [sdk/runanywhere-flutter/README.md](sdk/runanywhere-flutter/README.md)
- [sdk/runanywhere-flutter/docs/Documentation.md](sdk/runanywhere-flutter/docs/Documentation.md)
- [sdk/runanywhere-flutter/packages/runanywhere/README.md](sdk/runanywhere-flutter/packages/runanywhere/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere/lib/generated/logging.pb.dart](sdk/runanywhere-flutter/packages/runanywhere/lib/generated/logging.pb.dart)
- [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart](sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart)
- [sdk/runanywhere-flutter/packages/runanywhere/lib/public/runanywhere.dart](sdk/runanywhere-flutter/packages/runanywhere/lib/public/runanywhere.dart)
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/README.md](sdk/runanywhere-flutter/packages/runanywhere_llamacpp/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere_mlx/README.md](sdk/runanywhere-flutter/packages/runanywhere_mlx/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/README.md](sdk/runanywhere-flutter/packages/runanywhere_onnx/README.md)
- [sdk/runanywhere-kotlin/README.md](sdk/runanywhere-kotlin/README.md)
- [sdk/runanywhere-kotlin/docs/Documentation.md](sdk/runanywhere-kotlin/docs/Documentation.md)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/generated/ai/runanywhere/proto/v1/LoggingConfiguration.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/generated/ai/runanywhere/proto/v1/LoggingConfiguration.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/generated/ai/runanywhere/proto/v1/SDKEnvironment.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/generated/ai/runanywhere/proto/v1/SDKEnvironment.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/generated/ai/runanywhere/proto/v1/SdkInitEnvironment.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/generated/ai/runanywhere/proto/v1/SdkInitEnvironment.kt)
- [sdk/runanywhere-react-native/AGENTS.md](sdk/runanywhere-react-native/AGENTS.md)
- [sdk/runanywhere-react-native/packages/mlx/README.md](sdk/runanywhere-react-native/packages/mlx/README.md)
- [sdk/runanywhere-swift/ARCHITECTURE.md](sdk/runanywhere-swift/ARCHITECTURE.md)
- [sdk/runanywhere-swift/Sources/LlamaCPPRuntime/README.md](sdk/runanywhere-swift/Sources/LlamaCPPRuntime/README.md)
- [sdk/runanywhere-swift/Sources/ONNXRuntime/README.md](sdk/runanywhere-swift/Sources/ONNXRuntime/README.md)
- [sdk/runanywhere-web/packages/core/src/Foundation/SDKLogger.ts](sdk/runanywhere-web/packages/core/src/Foundation/SDKLogger.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+STT.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+STT.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+TTS.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+TTS.ts)
- [sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+VAD.ts](sdk/runanywhere-web/packages/core/src/Public/Extensions/RunAnywhere+VAD.ts)

</details>



The RunAnywhere Flutter SDK provides a cross-platform, on-device AI toolkit for iOS and Android. It enables developers to run LLMs, Speech-to-Text (STT), Text-to-Speech (TTS), and Voice Agent pipelines entirely locally using Dart. The SDK is built as a set of Flutter packages that bridge to the high-performance C++ `RACommons` core via Dart FFI (Foreign Function Interface) [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:1-32]().

## Overview and Purpose

The Flutter SDK follows the same architectural patterns as the canonical Swift and Kotlin SDKs, ensuring cross-platform parity [sdk/runanywhere-swift/ARCHITECTURE.md:4-7](). It abstracts complex native memory management and model lifecycle operations into a namespaced Dart API [sdk/runanywhere-flutter/packages/runanywhere/lib/public/runanywhere.dart:131-137]().

### Core Features
*   **On-Device Inference:** Local execution of LLMs (GGUF), STT/TTS (ONNX), and Apple MLX models [sdk/runanywhere-flutter/README.md:147-155]().
*   **Multi-Package Architecture:** A modular approach where the core SDK is separated from specific ML backends [sdk/runanywhere-flutter/README.md:82-89]().
*   **Two-Phase Initialization:** A strict boot sequence that ensures native platform adapters are registered before services start [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:37-52]().

## System Architecture

The SDK acts as a bridge between the Dart VM and the native C++ backends. It utilizes `dart:ffi` to load dynamic libraries (`.so` on Android, `.framework` on iOS) and invokes C-ABI functions defined in the `RACommons` core [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:112-115]().

### Bridge to Code Entity Space: Core Lifecycle
This diagram maps the high-level initialization phases to the internal `DartBridge` entities.

```mermaid
graph TD
    subgraph "Dart Space"
        A["RunAnywhere.initialize()"] --> B["DartBridge.initialize()"]
        B --> C["PlatformLoader.loadCommons()"]
        B --> D["rac_sdk_init_phase1_proto"]
    end

    subgraph "Native C++ Core"
        D --> E["rac_state_initialize"]
        E --> F["rac_platform_adapter_t Registration"]
    end

    subgraph "Async Services"
        G["RunAnywhere.completeServicesInitialization()"] --> H["DartBridge.initializeServices()"]
        H --> I["rac_sdk_init_phase2_proto"]
    end

    style A stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:120-170](), [sdk/runanywhere-flutter/packages/runanywhere/lib/public/runanywhere.dart:138-160]()

## Package Structure

The Flutter SDK is divided into several packages to minimize binary size for applications that only need specific capabilities.

| Package | Purpose | Primary Engine |
| :--- | :--- | :--- |
| `runanywhere` | Core SDK, EventBus, Model Lifecycle | RACommons |
| `runanywhere_llamacpp` | LLM and VLM support (GGUF) | llama.cpp |
| `runanywhere_onnx` | STT, TTS, and VAD support | ONNX Runtime / Sherpa |
| `runanywhere_mlx` | Apple Silicon optimized LLM/VLM | MLX |
| `runanywhere_qhexrt` | Qualcomm NPU acceleration | QHexRT |

For a deep dive into the internal organization of these packages, see **[Architecture and Package Structure](#8.1)**.

**Sources:** [sdk/runanywhere-flutter/README.md:82-89](), [sdk/runanywhere-flutter/packages/runanywhere/README.md:1-16]()

## The Dart Bridge Layer

The `DartBridge` is the central coordinator for all FFI communication. It handles the conversion of Dart types to C-compatible pointers and manages the lifecycle of `NativeCallable` objects used for asynchronous streaming events (e.g., LLM token generation) [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:37-44]().

Key bridge components include:
*   **Modality Slices:** Dedicated bridge files for LLM, STT, TTS, and VAD [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:10-32]().
*   **Platform Adapters:** Dart implementations for logging, HTTP transport, and secure storage that the C++ core calls back into [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:121-129]().

For details on FFI implementation and streaming, see **[Dart Bridge Layer](#8.2)**.

**Sources:** [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:1-32](), [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:120-145]()

## Capabilities and Public API

Capabilities are exposed via a static `RunAnywhere` entry point, providing a consistent API surface across all modalities [sdk/runanywhere-flutter/packages/runanywhere/lib/public/runanywhere.dart:131-137]().

### Code Entity Mapping: Capability Accessors
This diagram maps public API namespaces to their underlying implementation classes.

```mermaid
graph LR
    subgraph "Public API (RunAnywhere)"
        RA["RunAnywhere"]
        RA --> LLM["llm: RunAnywhereLLM"]
        RA --> STT["stt: RunAnywhereSTT"]
        RA --> TTS["tts: RunAnywhereTTS"]
        RA --> MOD["models: RunAnywhereModels"]
    end

    subgraph "Native Implementation"
        LLM --> DB_LLM["dart_bridge_llm.dart"]
        STT --> DB_STT["dart_bridge_stt.dart"]
        TTS --> DB_TTS["dart_bridge_tts.dart"]
        MOD --> DB_REG["dart_bridge_model_registry.dart"]
    end
```
**Sources:** [sdk/runanywhere-flutter/packages/runanywhere/lib/public/runanywhere.dart:109-125](), [sdk/runanywhere-flutter/packages/runanywhere/lib/native/dart_bridge.dart:10-32]()

For build instructions and capability details, see **[Capabilities and Build](#8.3)**.

## Child Pages
*   **[Architecture and Package Structure](#8.1)**: Multi-package design and two-phase boot.
*   **[Dart Bridge Layer](#8.2)**: FFI slices, `NativeCallable` listeners, and platform adapters.
*   **[Capabilities and Build](#8.3)**: Modality APIs and native binary distribution (Gradle/CocoaPods).

---

