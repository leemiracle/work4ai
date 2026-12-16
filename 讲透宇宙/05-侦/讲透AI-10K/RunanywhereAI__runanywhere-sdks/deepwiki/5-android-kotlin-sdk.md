<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 5 Android/Kotlin SDK · fetched 2026-11-19 -->

# Android/Kotlin SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/runanywhere-flutter/AGENTS.md](sdk/runanywhere-flutter/AGENTS.md)
- [sdk/runanywhere-flutter/README.md](sdk/runanywhere-flutter/README.md)
- [sdk/runanywhere-flutter/docs/Documentation.md](sdk/runanywhere-flutter/docs/Documentation.md)
- [sdk/runanywhere-flutter/packages/runanywhere/README.md](sdk/runanywhere-flutter/packages/runanywhere/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere_llamacpp/README.md](sdk/runanywhere-flutter/packages/runanywhere_llamacpp/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere_mlx/README.md](sdk/runanywhere-flutter/packages/runanywhere_mlx/README.md)
- [sdk/runanywhere-flutter/packages/runanywhere_onnx/README.md](sdk/runanywhere-flutter/packages/runanywhere_onnx/README.md)
- [sdk/runanywhere-kotlin/README.md](sdk/runanywhere-kotlin/README.md)
- [sdk/runanywhere-kotlin/docs/Documentation.md](sdk/runanywhere-kotlin/docs/Documentation.md)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/CppBridge.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/CppBridge.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/HTTPClientAdapter.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/HTTPClientAdapter.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeDevice.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeDevice.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeEnvironment.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeEnvironment.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeHardware.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeHardware.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeTelemetry.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/extensions/CppBridgeTelemetry.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/native/bridge/RunAnywhereBridge.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/native/bridge/RunAnywhereBridge.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/public/RunAnywhere.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/public/RunAnywhere.kt)
- [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/public/extensions/Storage/RunAnywhereStorage.kt](sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/public/extensions/Storage/RunAnywhereStorage.kt)
- [sdk/runanywhere-react-native/AGENTS.md](sdk/runanywhere-react-native/AGENTS.md)
- [sdk/runanywhere-react-native/packages/mlx/README.md](sdk/runanywhere-react-native/packages/mlx/README.md)
- [sdk/runanywhere-swift/ARCHITECTURE.md](sdk/runanywhere-swift/ARCHITECTURE.md)
- [sdk/runanywhere-swift/Sources/LlamaCPPRuntime/README.md](sdk/runanywhere-swift/Sources/LlamaCPPRuntime/README.md)
- [sdk/runanywhere-swift/Sources/ONNXRuntime/README.md](sdk/runanywhere-swift/Sources/ONNXRuntime/README.md)

</details>



The Android/Kotlin SDK provides privacy-first, on-device AI capabilities for Android applications and JVM platforms. Built on Kotlin Multiplatform, it wraps the C++ `runanywhere-commons` layer with idiomatic Kotlin APIs and handles Android-specific concerns like JNI library management, platform context initialization, and secure storage.

For information about the C++ core infrastructure that powers this SDK, see [Native Commons Layer](#3). For the Swift equivalent on iOS/macOS, see [iOS/Swift SDK](#4).

---

## SDK Architecture

The Kotlin SDK follows a layered architecture where Kotlin code provides platform-specific implementations while delegating all AI operations to the C++ layer via JNI.

```mermaid
graph TB
    subgraph "Application Layer"
        App["Android Application<br/>(Jetpack Compose)"]
    end
    
    subgraph "Public API Layer - sdk/public/"
        RunAnywhere["RunAnywhere object<br/>initialize(), events"]
        Extensions["Extension Functions<br/>generateStream(), transcribe(), synthesize()"]
    end
    
    subgraph "Common Source Set - commonMain"
        Models["Data Models<br/>ModelInfo, SDKEnvironment"]
        Events["EventBus<br/>ModelEvent, LLMEvent"]
        Logger["SDKLogger<br/>LogLevel"]
    end
    
    subgraph "Platform Bridge - jvmAndroidMain"
        CppBridge["CppBridge (expect/actual)<br/>JNI native methods"]
        PlatformAdapter["AndroidPlatformAdapter<br/>File I/O, HTTP, Keychain"]
        JNIBridge["RunAnywhereBridge.kt<br/>JNI External Declarations"]
    end
    
    subgraph "Native Layer (C++)"
        RACommons["librunanywhere_jni.so<br/>Core infrastructure"]
        LlamaCPP["librac_backend_llamacpp_jni.so<br/>LLM inference"]
        ONNX["librac_backend_onnx_jni.so<br/>STT/TTS/VAD"]
    end
    
    App --> RunAnywhere
    App --> Extensions
    RunAnywhere --> Models
    RunAnywhere --> Events
    RunAnywhere --> CppBridge
    Extensions --> CppBridge
    CppBridge --> JNIBridge
    JNIBridge --> RACommons
    
    style RunAnywhere fill:#e1f5ff
    style CppBridge fill:#ffe1e1
    style RACommons fill:#fff4e1
```

**Sources:** [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/public/RunAnywhere.kt:1-182](), [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/native/bridge/RunAnywhereBridge.kt:1-100]()

---

## Two-Phase Initialization Pattern

The SDK mirrors the iOS pattern with fast synchronous core initialization (Phase 1) followed by asynchronous services initialization (Phase 2).

```mermaid
sequenceDiagram
    participant App as Application
    participant RA as RunAnywhere
    participant Bridge as CppBridge
    participant JNI as RunAnywhereBridge
    participant Native as librunanywhere_jni.so
    
    rect rgb(240, 248, 255)
        Note over App,Native: Phase 1: Core Init (Sync, ~1-5ms)
        App->>RA: initialize(context, environment)
        RA->>Bridge: initialize(environment)
        Bridge->>JNI: ensureNativeLibraryLoaded()
        JNI->>Native: System.loadLibrary("runanywhere_jni")
        Bridge->>Bridge: CppBridgePlatformAdapter.register()
        Bridge->>JNI: racInit()
        Native-->>RA: Phase 1 complete
    end
    
    rect rgb(240, 255, 240)
        Note over App,Native: Phase 2: Services Init (Async)
        App->>RA: completeServicesInitialization()
        RA->>Bridge: initializeServices()
        Bridge->>JNI: racSetPlatformAdapter(adapter)
        Bridge->>JNI: racSdkInitPhase2Proto(...)
        Native-->>RA: Phase 2 complete
    end
```

**Implementation Details:**
- **Phase 1 (Synchronous):** Fast initialization that loads the native library and registers the platform adapter. It performs no network I/O. For details, see [Initialization and Configuration](#5.2).
- **Phase 2 (Asynchronous):** Performs device registration, authentication, and model discovery. For details, see [Core Architecture](#5.1).

**Sources:** [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/public/RunAnywhere.kt:166-210](), [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/CppBridge.kt:145-170]()

---

## Components and Services

The SDK provides high-level access to AI modalities through specialized service components. These components wrap the JNI bridge to provide coroutine-based APIs for LLM, STT, TTS, and VAD.

| Component | Purpose | Key API |
|-----------|---------|---------|
| **LLM** | Text generation & Tool calling | `RunAnywhere.generate()` |
| **STT** | Speech-to-text transcription | `RunAnywhere.transcribe()` |
| **TTS** | Text-to-speech synthesis | `RunAnywhere.synthesize()` |
| **VAD** | Voice Activity Detection | `RunAnywhere.detectSpeech()` |
| **Storage** | Model management & lifecycle | `RunAnywhere.registerModel()` |

For details on individual component behavior, see [Components and Services](#5.3).

**Sources:** [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/public/RunAnywhere.kt:175-180](), [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/public/extensions/Storage/RunAnywhereStorage.kt:61-104]()

---

## JNI Bridge and Platform Adapter

The `RunAnywhereBridge` object serves as the low-level JNI entry point, mapping Kotlin `external` functions to the C++ `rac_*` API surface.

```mermaid
graph LR
    subgraph "Kotlin Space"
        KBridge["RunAnywhereBridge.kt"]
        PContext["AndroidPlatformContext.kt"]
    end
    
    subgraph "JNI / C++ Space"
        JNI_C["runanywhere_commons_jni.cpp"]
        RAC_C["rac_platform_adapter.h"]
    end
    
    KBridge -- "JNI Call" --> JNI_C
    JNI_C -- "Wraps" --> RAC_C
    RAC_C -- "Callbacks" --> PContext
```

The **Platform Adapter** implements Inversion of Control (IoC), allowing the C++ core to call back into Android for:
- **HTTP Transport:** Implemented via `OkHttpHttpTransport`.
- **Secure Storage:** Implemented via `Android Keystore`.
- **Logging:** Routed to `Logcat`.

For details, see [JNI Bridge Integration](#5.4).

**Sources:** [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/native/bridge/RunAnywhereBridge.kt:38-142](), [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/foundation/bridge/CppBridge.kt:185-190]()

---

## Build System and Distribution

The SDK uses a Gradle-based build system that handles both Kotlin compilation and native library packaging.

- **ABI Support:** Packages `.so` libraries for `arm64-v8a`, `armeabi-v7a`, and `x86_64`.
- **Maven Publishing:** Supports publishing to Maven Central and GitHub Packages.
- **JitPack:** Integrated for easy consumption from GitHub.

For details on build tasks and ABI variants, see [Build System](#5.5).

**Sources:** [sdk/runanywhere-kotlin/README.md:22-37](), [sdk/runanywhere-kotlin/src/main/kotlin/com/runanywhere/sdk/native/bridge/RunAnywhereBridge.kt:59-78]()

---

