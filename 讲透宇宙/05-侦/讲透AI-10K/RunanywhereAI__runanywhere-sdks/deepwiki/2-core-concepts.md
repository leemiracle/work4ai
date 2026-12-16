<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 2 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sdk/runanywhere-cli/tests/test_rcli_unit.cpp](sdk/runanywhere-cli/tests/test_rcli_unit.cpp)
- [sdk/runanywhere-commons/include/rac/core/rac_error_proto.h](sdk/runanywhere-commons/include/rac/core/rac_error_proto.h)
- [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_dev_config.h](sdk/runanywhere-commons/include/rac/infrastructure/network/rac_dev_config.h)
- [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_environment.h](sdk/runanywhere-commons/include/rac/infrastructure/network/rac_environment.h)
- [sdk/runanywhere-commons/src/core/model_lifecycle.cpp](sdk/runanywhere-commons/src/core/model_lifecycle.cpp)
- [sdk/runanywhere-commons/src/core/model_lifecycle_download.cpp](sdk/runanywhere-commons/src/core/model_lifecycle_download.cpp)
- [sdk/runanywhere-commons/src/core/model_lifecycle_internal.h](sdk/runanywhere-commons/src/core/model_lifecycle_internal.h)
- [sdk/runanywhere-commons/src/core/model_lifecycle_resolve.cpp](sdk/runanywhere-commons/src/core/model_lifecycle_resolve.cpp)
- [sdk/runanywhere-commons/src/core/model_lifecycle_translation.cpp](sdk/runanywhere-commons/src/core/model_lifecycle_translation.cpp)
- [sdk/runanywhere-commons/src/core/rac_error_proto.cpp](sdk/runanywhere-commons/src/core/rac_error_proto.cpp)
- [sdk/runanywhere-commons/src/core/sdk_state.cpp](sdk/runanywhere-commons/src/core/sdk_state.cpp)
- [sdk/runanywhere-commons/src/infrastructure/network/development_config.cpp.template](sdk/runanywhere-commons/src/infrastructure/network/development_config.cpp.template)
- [sdk/runanywhere-commons/src/infrastructure/network/environment.cpp](sdk/runanywhere-commons/src/infrastructure/network/environment.cpp)
- [sdk/runanywhere-commons/src/infrastructure/storage/storage_analyzer.cpp](sdk/runanywhere-commons/src/infrastructure/storage/storage_analyzer.cpp)
- [sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp](sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp)
- [sdk/runanywhere-swift/DevTools/runanywhere-mlx-cli/Package.swift](sdk/runanywhere-swift/DevTools/runanywhere-mlx-cli/Package.swift)
- [sdk/runanywhere-swift/DevTools/runanywhere-mlx-cli/Sources/RunAnywhereMLXCLI/main.swift](sdk/runanywhere-swift/DevTools/runanywhere-mlx-cli/Sources/RunAnywhereMLXCLI/main.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_dev_config.h](sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_dev_config.h)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/CppBridge+Environment.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/CppBridge+Environment.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/CppBridge+Telemetry.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/CppBridge+Telemetry.swift)
- [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Errors/SDKException.swift](sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Errors/SDKException.swift)

</details>



This document explains the fundamental architectural concepts that apply across all RunAnywhere platform SDKs (Swift, Kotlin, Web, React Native, Flutter). These concepts form the foundation for understanding how the SDK operates internally, regardless of which platform you're targeting.

For platform-specific implementation details, see [iOS/Swift SDK](#4), [Android/Kotlin SDK](#5), [Web SDK](#6), or [React Native SDK](#7).

---

## Purpose and Scope

This page covers the core architectural patterns that are consistent across all platform implementations:

- **Two-phase initialization** separating synchronous setup from async service creation
- **Model lifecycle states** and the central model registry
- **Event-driven architecture** for reactive programming patterns
- **Platform abstraction layer** enabling bidirectional C++/platform communication
- **Service registry and capability system** for backend routing
- **Framework and modality selection** for AI task dispatch

---

## Initialization Architecture

The SDK uses a two-phase initialization pattern to provide immediate availability while deferring expensive setup operations.

### Initialization Phases

**Phase 1: Core Initialization** (Synchronous, ~1-5ms)
- Validates configuration parameters (`apiKey`, `baseURL`, `environment`)
- Configures logging subsystem
- Stores credentials in secure storage (Keychain on iOS, SharedPreferences on Android)
- Marks SDK as initialized (`isInitialized = true`)
- Does NOT perform network calls or load models

**Phase 2: Services Initialization** (Async, ~100-500ms)
- Configures HTTP client with authentication
- Registers C++ bridge callbacks (`CppBridge.Platform`, `CppBridge.ModelAssignment`)
- Initializes C++ service registry
- Loads model catalog from backend (or Supabase in development)
- Registers device with backend
- Discovers already-downloaded models on filesystem

### Initialization State Machine

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Phase1Complete: "rac_sdk_init_phase1_proto()"<br/>validate params<br/>set log level<br/>store config
    Phase1Complete --> Phase2Complete: "rac_sdk_init_phase2_proto()"<br/>async, background<br/>setup HTTP + auth<br/>register bridges<br/>load model catalog
    Phase2Complete --> Ready: "SDK ready for API calls"
    Ready --> Phase2Complete: "ensureServicesReady()"<br/>O(1) fast path
    
    note right of Phase1Complete
        `rac_state_is_initialized()` = true
        SDK usable immediately
        First API call triggers Phase 2
    end note
    
    note right of Phase2Complete
        `rac_state_is_device_registered()` = true
        All subsequent API calls are O(1)
    end note
```

Sources: [sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp:2-11]()

### Code Entities

| Entity | Location | Purpose |
|--------|----------|---------|
| `rac_sdk_init_phase1_proto()` | [sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp:303-306]() | C API entry point for Phase 1 |
| `rac_sdk_init_phase2_proto()` | [sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp:400-403]() | C API entry point for Phase 2 |
| `rac_state_initialize()` | [sdk/runanywhere-commons/src/core/sdk_state.cpp:190-193]() | Initializes core SDK state (environment, API key, base URL, device ID) |
| `rac_sdk_config_t` | [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_environment.h:61-69]() | C struct for SDK initialization configuration |
| `rac_environment_t` | [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_environment.h:38-41]() | Enum for environment mode (`RAC_ENV_DEVELOPMENT`, `RAC_ENV_PRODUCTION`) |
| `rac_dev_config_get_staging_base_url()` | [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_dev_config.h:38-40]() | Provides baked-in staging URL for development mode |

Sources: [sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp:2-11](), [sdk/runanywhere-commons/src/core/sdk_state.cpp:190-193](), [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_environment.h:38-69](), [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_dev_config.h:38-40]()

### Environment Modes

The SDK supports two primary environment modes with different behaviors, with a legacy "staging" value normalized to production:

| Environment | `rac_environment_t` | Use Case | Auth Required | Backend URL Required | Telemetry | Model Source |
|-------------|---------------------|----------|---------------|---------------------|-----------|--------------|
| **Development** | `RAC_ENV_DEVELOPMENT` | Local testing, OSS | No (unless explicit key) | No (uses baked-in staging URL) | Yes (keyless PUBLIC-org) | Backend API |
| **Production** | `RAC_ENV_PRODUCTION` | Live applications | Yes | Yes | Yes (authenticated) | Backend API |

Sources: [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_environment.h:38-41](), [sdk/runanywhere-commons/src/infrastructure/network/environment.cpp:73-84](), [sdk/runanywhere-commons/src/infrastructure/network/environment.cpp:109-112]()

---

## Model Lifecycle and Registry

Models transition through distinct states from registration to inference. The SDK maintains a unified registry across all platforms, with state synchronized between Swift/Kotlin/JS layers and the C++ core.

### Model States

```mermaid
stateDiagram-v2
    [*] --> Registered: "rac_model_registry_register()"<br/>or catalog fetch
    
    Registered --> Downloading: "rac_download_orchestrator_download()"<br/>HTTP download + progress events
    
    Downloading --> Downloaded: "Download complete"<br/>file on disk<br/>checksum validated
    
    Downloaded --> Registered: "rac_storage_analyzer_delete_models()"<br/>remove from filesystem
    
    Downloaded --> Loading: "rac_model_lifecycle_load_model()"<br/>for LLM<br/>or loadSTTModel() / loadTTSModel()
    
    Loading --> Loaded: "Model loaded"<br/>in RAM<br/>ready for inference
    
    Loaded --> InUse: "rac_llm_generate()"<br/>or rac_stt_transcribe() / rac_tts_synthesize()
    
    InUse --> Loaded: "Operation complete"<br/>model remains in memory
    
    Loaded --> Downloaded: "rac_model_lifecycle_unload_model()"<br/>free RAM<br/>file remains on disk
    
    note right of Registered
        Metadata only:
        - Model ID
        - Framework (LLAMA_CPP/ONNX/COREML)
        - Modality (TEXT/MULTIMODAL/SPEECH_RECOGNITION)
        - Memory requirement
        - Download URL
    end note
    
    note right of Downloaded
        On filesystem:
        iOS: Application Support/models/
        Android: context.filesDir/models/
        Web: OPFS (Origin Private FS)
    end note
    
    note right of Loaded
        Different services:
        - LLM: one at a time
        - STT: can coexist with LLM
        - TTS: can coexist with LLM
        - Voice pipeline: STT+LLM+TTS simultaneously
    end note
```

Sources: [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:43-51](), [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:94-116](), [sdk/runanywhere-commons/src/infrastructure/storage/storage_analyzer.cpp:128-150]()

### Registry Architecture

```mermaid
graph TB
    subgraph "Platform SDK (e.g., Swift)"
        RegisterModelAPI["RunAnywhere.registerModel()<br/>public API"]
        AvailableModelsAPI["RunAnywhere.availableModels()<br/>returns [ModelInfo]"]
        IsDownloadedAPI["ModelInfo.isDownloaded<br/>computed property"]
    end
    
    subgraph "C API Boundary"
        RacRegisterModelC["rac_model_registry_register()<br/>C API"]
        RacModelIsDownloadedC["rac_model_is_downloaded()<br/>C API"]
    end
    
    subgraph "C++ Core - RACommons"
        RacModelRegistry["rac::infrastructure::model_management::ModelRegistry<br/>singleton instance"]
        RacModelPaths["rac::infrastructure::model_management::ModelPaths<br/>path resolver"]
        RacModelLifecycle["rac::core::model_lifecycle::detail::g_loaded<br/>Loaded model state"]
    end
    
    subgraph "Platform Abstraction"
        PlatformFileIO["rac_platform_adapter_t.file_read<br/>rac_platform_adapter_t.path_exists"]
    end
    
    subgraph "Physical Storage"
        Filesystem["iOS: Application Support/<br/>Android: filesDir/<br/>Web: OPFS"]
        Metadata["SQLite or in-memory<br/>model metadata cache"]
    end
    
    RegisterModelAPI --> RacRegisterModelC
    RacRegisterModelC --> RacModelRegistry
    
    AvailableModelsAPI --> RacModelRegistry
    
    IsDownloadedAPI --> RacModelIsDownloadedC
    RacModelIsDownloadedC --> RacModelPaths
    RacModelPaths --> PlatformFileIO
    PlatformFileIO --> Filesystem
    
    RacModelRegistry --> Metadata
    RacModelLifecycle --> Metadata

    style RacModelRegistry fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RacModelPaths fill:#f9f9f9,stroke:#333,stroke-width:2px
    style RacModelLifecycle fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [sdk/runanywhere-commons/src/infrastructure/model_management/rac_model_registry.cpp:10-12](), [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:49-51](), [sdk/runanywhere-commons/src/core/model_lifecycle_resolve.cpp:20-21]()

### Model Registration Code Entities

| Entity | Location | Purpose |
|--------|----------|---------|
| `rac_model_registry_register()` | `rac_model_registry.h` | C API to register a model with metadata |
| `rac_model_registry_get_model_info()` | `rac_model_registry.h` | C API to retrieve model metadata by ID |
| `rac_model_is_downloaded()` | `rac_model_registry.h` | C API to check if model files exist on disk |
| `runanywhere::v1::ModelInfo` | `model_types.proto` | Protobuf message for model metadata |
| `runanywhere::v1::InferenceFramework` | `model_types.proto` | Protobuf enum for backend framework (`INFERENCE_FRAMEWORK_LLAMA_CPP`, `INFERENCE_FRAMEWORK_ONNX`, etc.) |
| `runanywhere::v1::ModelModality` | `model_types.proto` | Protobuf enum for model modality (`MODEL_MODALITY_TEXT`, `MODEL_MODALITY_MULTIMODAL`, etc.) |
| `rac::core::model_lifecycle::detail::g_loaded` | [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:51]() | Global map of currently loaded models in C++ core |

Sources: [sdk/runanywhere-commons/src/infrastructure/model_management/rac_model_registry.cpp:10-12](), [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:49-51]()

---

## Event-Driven Architecture

The SDK uses a publish-subscribe event system (`EventBus`) to enable reactive programming patterns. All significant SDK operations emit events that applications can subscribe to for UI updates, logging, or analytics.

### Event Flow Architecture

```mermaid
graph LR
    subgraph "SDK Internal Operations (C++ Core)"
        Init["rac_sdk_init_phase1_proto()<br/>rac_sdk_init_phase2_proto()"]
        ModelOps["rac_model_lifecycle_load_model()<br/>rac_download_orchestrator_download()"]
        LLMGen["rac_llm_generate()"]
        STT["rac_stt_transcribe()"]
        TTS["rac_tts_synthesize()"]
        Errors["rac_result_t failures"]
    end
    
    subgraph "C++ Event System"
        EventPublisherC["rac::events::publish_*()<br/>C++ functions"]
        EventStreamC["rac_sdk_event_stream_t<br/>C API"]
    end
    
    subgraph "Platform SDK (e.g., Swift)"
        EventBusSwift["RunAnywhere.events<br/>Swift EventBus"]
        CombinePublishers["Combine Publishers<br/>for specific event types"]
    end
    
    subgraph "Application Layer"
        ViewModels["ViewModels<br/>subscribe to events"]
        UIUpdates["UI Updates<br/>DispatchQueue.main"]
        Analytics["Analytics Tracking"]
        Logging["Application Logging"]
    end
    
    Init --> EventPublisherC
    ModelOps --> EventPublisherC
    LLMGen --> EventPublisherC
    STT --> EventPublisherC
    TTS --> EventPublisherC
    Errors --> EventPublisherC
    
    EventPublisherC --> EventStreamC
    EventStreamC --> EventBusSwift
    EventBusSwift --> CombinePublishers
    
    CombinePublishers --> ViewModels
    CombinePublishers --> Analytics
    CombinePublishers --> Logging
    
    ViewModels --> UIUpdates

    style EventPublisherC fill:#f9f9f9,stroke:#333,stroke-width:2px
    style EventStreamC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/CppBridge+Telemetry.swift:148-149]()

### Event Types and Usage

| Event Category | Event Types (Protobuf) | Use Case |
|----------------|------------------------|----------|
| **SDK Lifecycle** | `SDKInitStarted`, `SDKInitCompleted`, `SDKInitFailed`, `Shutdown` | Track initialization progress, SDK shutdown |
| **Model Lifecycle** | `ModelLoaded`, `ModelUnloaded`, `ModelDownloadProgress` | Update model management UI, track download status |
| **LLM Generation** | `GenerationStarted`, `TokenGenerated`, `GenerationCompleted` | Stream text to UI in real-time |
| **Speech** | `STTTranscriptionComplete`, `TTSAudioGenerated` | Voice pipeline orchestration |
| **Errors** | `SDKError` | Error handling and recovery |

**Event Access Code Entity:**
- `rac_sdk_event_stream_set_callback()`: C API to register a callback for raw protobuf event bytes.
- `rac::events::publish_sdk_init_completed()`: Example C++ function to publish an event.
- `TelemetryHTTPTaskRegistry`: [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/CppBridge+Telemetry.swift:37-113]() manages asynchronous HTTP tasks for telemetry events.

Sources: [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/CppBridge+Telemetry.swift:148-149](), [sdk/runanywhere-commons/src/core/rac_error_proto.cpp:40-64]()

---

## Platform Abstraction Layer

The SDK uses a bidirectional callback architecture to maintain platform independence in the C++ core while allowing platform-specific implementations of I/O, networking, and UI operations.

### Platform Adapter Pattern

```mermaid
graph TB
    subgraph "Platform SDK (e.g., Swift)"
        PlatformAPI["RunAnywhere Swift API<br/>async/await, Actor isolation"]
        PlatformBridge["CppBridge Actors<br/>Platform, HTTP, Logging, Device"]
        PlatformAdapterImpl["Swift Platform Adapter<br/>FileManager, URLSession, os.log"]
    end
    
    subgraph "C API Boundary - Stable ABI"
        CAPI["rac_*.h headers<br/>Opaque handles (rac_model_t*)<br/>POD structs (rac_generation_result_t)<br/>Function pointers"]
    end
    
    subgraph "C++ Core - RACommons"
        Services["Service Layer<br/>LLMService, STTService, TTSService"]
        Registry["rac_service_registry<br/>priority-based dispatch"]
        PlatformAdapterC["rac_platform_adapter_t<br/>callback struct"]
    end
    
    subgraph "Upward Callbacks - C++ calls platform"
        FileIO["File I/O:<br/>rac_file_read_callback<br/>rac_file_write_callback"]
        HTTP["HTTP Requests:<br/>rac_http_request_callback"]
        Logging["Logging:<br/>rac_log_callback"]
        SecureStorage["Secure Storage:<br/>rac_keychain_get_callback"]
    end
    
    subgraph "ML Backends"
        LlamaCPP["RABackendLLAMACPP.xcframework<br/>LLM + VLM"]
        ONNX["RABackendONNX.xcframework<br/>STT + TTS + VAD"]
    end
    
    PlatformAPI --> PlatformBridge
    PlatformBridge --> CAPI
    CAPI --> Services
    Services --> Registry
    Registry --> LlamaCPP
    Registry --> ONNX
    
    Services --> PlatformAdapterC
    PlatformAdapterC --> FileIO
    PlatformAdapterC --> HTTP
    PlatformAdapterC --> Logging
    PlatformAdapterC --> SecureStorage
    
    FileIO -.callback.-> PlatformAdapterImpl
    HTTP -.callback.-> PlatformAdapterImpl
    Logging -.callback.-> PlatformAdapterImpl
    SecureStorage -.callback.-> PlatformAdapterImpl
    
    PlatformAdapterImpl --> PlatformBridge

    style CAPI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PlatformAdapterC fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp:14-22]()

### C++ Bridge Code Entities

The Swift SDK uses Actor-isolated bridge classes to safely interact with C++:

| Bridge Class | Purpose | Key Methods |
|--------------|---------|-------------|
| `CppBridge.Platform` | Platform-specific services (file I/O, logging) | Registers callbacks via `rac_platform_adapter_t` |
| `CppBridge.HTTP` | HTTP transport configuration | `configure(baseURL:apiKey:)`, `isConfigured` |
| `CppBridge.Auth` | Authentication with backend | `authenticate(apiKey:)` |
| `CppBridge.State` | Global SDK state (userId, orgId) | `initialize()`, `isAuthenticated` |
| `CppBridge.Device` | Device registration | `registerIfNeeded()`, `isRegistered` |
| `CppBridge.ModelRegistry` | Model registry access | `discoverDownloadedModels()` |
| `CppBridge.Events` | Event emission | `emitSDKInitStarted()`, `emitSDKInitCompleted()` |
| `CppBridge.Telemetry` | Telemetry tracking | `flush()` |

All bridge classes are `@MainActor` or use internal synchronization to ensure thread safety.

Sources: [sdk/runanywhere-swift/Sources/RunAnywhere/Foundation/Bridge/Extensions/CppBridge+Telemetry.swift:176-182]()

### Platform Adapter Callbacks (C++ → Platform)

The C++ core calls back to platform code via function pointers in `rac_platform_adapter_t`:

```c
typedef struct {
    rac_file_read_callback file_read;
    rac_file_write_callback file_write;
    rac_http_request_callback http_request;
    rac_log_callback log;
    rac_keychain_get_callback keychain_get;
    rac_keychain_set_callback keychain_set;
} rac_platform_adapter_t;
```

Platform implementations (Swift, Kotlin, JS) register their callbacks during Phase 2 initialization.

Sources: [sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp:14-22]()

---

## Service Registry and Capability System

The SDK uses a service registry to route AI operations to appropriate backend providers based on capability, priority, and availability.

### Capability Routing Architecture

```mermaid
graph TB
    subgraph "Public API - Capability Methods"
        Generate["rac_llm_generate()<br/>LLM text generation"]
        Transcribe["rac_stt_transcribe()<br/>STT audio → text"]
        Synthesize["rac_tts_synthesize()<br/>TTS text → audio"]
        ProcessVLM["rac_vlm_process_image()<br/>VLM vision + language"]
    end
    
    subgraph "Capability Enums"
        CapEnum["rac_capability_t enum:<br/>RAC_CAPABILITY_TEXT_GENERATION<br/>RAC_CAPABILITY_STT<br/>RAC_CAPABILITY_TTS<br/>RAC_CAPABILITY_VLM<br/>RAC_CAPABILITY_VAD<br/>RAC_CAPABILITY_DIFFUSION"]
    end
    
    subgraph "C++ Service Registry"
        Registry["rac::core::ServiceRegistry<br/>singleton instance"]
        ProviderList["Registered Providers List<br/>sorted by priority"]
        CanHandle["canHandle() check<br/>capability + model compatibility"]
    end
    
    subgraph "Backend Providers - Priority-Based"
        LlamaCPPLLM["LlamaCPP LLM Provider<br/>priority: 100<br/>handles: TEXT_GENERATION"]
        LlamaCPPVLM["LlamaCPP VLM Provider<br/>priority: 100<br/>handles: VLM"]
        ONNXSTT["ONNX STT Provider<br/>priority: 100<br/>handles: STT"]
        ONNXTTS["ONNX TTS Provider<br/>priority: 100<br/>handles: TTS"]
        PlatformLLM["Platform LLM Provider<br/>priority: 50<br/>handles: TEXT_GENERATION<br/>(iOS 26+ only)"]
        PlatformTTS["Platform TTS Provider<br/>priority: 50<br/>handles: TTS<br/>(System voices)"]
    end
    
    Generate --> CapEnum
    Transcribe --> CapEnum
    Synthesize --> CapEnum
    ProcessVLM --> CapEnum
    
    CapEnum --> Registry
    Registry --> ProviderList
    ProviderList --> CanHandle
    
    CanHandle --> LlamaCPPLLM
    CanHandle --> LlamaCPPVLM
    CanHandle --> ONNXSTT
    CanHandle --> ONNXTTS
    CanHandle --> PlatformLLM
    CanHandle --> PlatformTTS

    style Registry fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:33-37]()

### Provider Registration

Backend modules register providers during SDK initialization:

| Module | Registration Call | Capabilities Provided | Priority |
|--------|-------------------|----------------------|----------|
| `LlamaCPP` | `LlamaCPP.register(priority: 100)` | `TEXT_GENERATION`, `VLM` | 100 (highest) |
| `ONNX` | `ONNX.register(priority: 100)` | `STT`, `TTS`, `VAD` | 100 (highest) |
| Platform (iOS) | `Platform.register(priority: 50)` | `TEXT_GENERATION`, `TTS`, `DIFFUSION` | 50 (fallback) |

Higher priority providers are selected first. If a provider's `canHandle()` returns false (e.g., model not loaded, incompatible framework), the registry tries the next provider.

**Example:** For LLM generation, the registry checks:
1. LlamaCPP Provider (priority 100) - if GGUF model loaded → use this
2. Platform LLM Provider (priority 50, iOS 26+) - if Foundation Models available → use this
3. No provider available → return error `-422` (RAC_ERROR_NO_PROVIDER)

Sources: [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:66-89]()

---

## Framework and Modality System

Models are categorized by **framework** (which backend can load them) and **modality** (what AI task they perform). This dual classification enables precise routing in the service registry.

### Framework Types

| Framework | Enum Value | Backend Provider | Model Format | Use Case |
|-----------|-----------|------------------|--------------|----------|
| **LlamaCPP** | `INFERENCE_FRAMEWORK_LLAMA_CPP` | `RAC_ENGINE_ID_LLAMACPP` | `.gguf` files | LLM text generation, VLM |
| **ONNX** | `INFERENCE_FRAMEWORK_ONNX` | `RAC_ENGINE_ID_ONNX` | `.onnx` files + Sherpa config | STT (Whisper), TTS (Piper), VAD (Silero) |
| **QHexRT** | `INFERENCE_FRAMEWORK_QHEXRT` | `RAC_ENGINE_ID_QHEXRT` | `.bin` (QNN context) | LLM, VLM, Embeddings on Qualcomm Hexagon NPU |
| **MLX** | `INFERENCE_FRAMEWORK_MLX` | `RAC_ENGINE_ID_MLX` | `.safetensors` | LLM on Apple Neural Engine |
| **CoreML** | `INFERENCE_FRAMEWORK_COREML` | `RAC_ENGINE_ID_NEURT` | `.mlmodelc` or `.mlpackage` | Diffusion (Stable Diffusion) on iOS |
| **Platform** | `INFERENCE_FRAMEWORK_FOUNDATION_MODELS`, `INFERENCE_FRAMEWORK_SYSTEM_TTS` | `RAC_ENGINE_ID_PLATFORM` | N/A (system APIs) | iOS Foundation Models, System TTS |

Sources: [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:66-89]()

### Modality Types

| Modality | Enum Value | Capabilities | Example Models |
|----------|-----------|--------------|----------------|
| **Text** | `MODEL_MODALITY_TEXT` | `RAC_CAPABILITY_TEXT_GENERATION` | Llama, Mistral, Qwen, SmolLM |
| **Multimodal** | `MODEL_MODALITY_MULTIMODAL` | `RAC_CAPABILITY_VLM` | SmolVLM, Qwen2-VL, LFM2-VL |
| **Speech Recognition** | `MODEL_MODALITY_SPEECH_RECOGNITION` | `RAC_CAPABILITY_STT` | Whisper Tiny, Whisper Base |
| **Speech Synthesis** | `MODEL_MODALITY_SPEECH_SYNTHESIS` | `RAC_CAPABILITY_TTS` | Piper voices, Kokoro voices |
| **Image Generation** | `MODEL_MODALITY_IMAGE_GENERATION` | `RAC_CAPABILITY_DIFFUSION` | Stable Diffusion 1.5 CoreML |

Sources: [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:33-37]()

### Framework-Modality-Capability Mapping

```mermaid
graph TB
    subgraph "Model Registration Example"
        Model1["SmolLM2-360M-Q8<br/>framework: INFERENCE_FRAMEWORK_LLAMA_CPP<br/>modality: MODEL_MODALITY_TEXT"]
        Model2["Whisper-Tiny<br/>framework: INFERENCE_FRAMEWORK_ONNX<br/>modality: MODEL_MODALITY_SPEECH_RECOGNITION"]
        Model3["SmolVLM-500M<br/>framework: INFERENCE_FRAMEWORK_LLAMA_CPP<br/>modality: MODEL_MODALITY_MULTIMODAL"]
    end
    
    subgraph "Framework Selection"
        LlamaCPPBackend["RAC_ENGINE_ID_LLAMACPP<br/>loads .gguf files"]
        ONNXBackend["RAC_ENGINE_ID_ONNX<br/>loads .onnx + Sherpa"]
    end
    
    subgraph "Capability Dispatch"
        TextGenCap["RAC_CAPABILITY_TEXT_GENERATION"]
        STTCap["RAC_CAPABILITY_STT"]
        VLMCap["RAC_CAPABILITY_VLM"]
    end
    
    Model1 --> LlamaCPPBackend
    Model2 --> ONNXBackend
    Model3 --> LlamaCPPBackend
    
    LlamaCPPBackend --> TextGenCap
    ONNXBackend --> STTCap
    LlamaCPPBackend --> VLMCap
    
    TextGenCap --> GenAPI["rac_llm_generate()"]
    STTCap --> TransAPI["rac_stt_transcribe()"]
    VLMCap --> VisionAPI["rac_vlm_process_image()"]

    style LlamaCPPBackend fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ONNXBackend fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [sdk/runanywhere-commons/src/core/model_lifecycle.cpp:66-89]()

### Registration Examples from iOS App

**LLM Model (Text Generation):**
```swift
RunAnywhere.registerModel(
    id: "smollm2-360m-q8_0",
    name: "SmolLM2 360M Q8_0",
    url: smolLM2URL,
    framework: .llamaCpp,      // Maps to INFERENCE_FRAMEWORK_LLAMA_CPP
    memoryRequirement: 500_000_000
)
// Implicitly: modality = .text, capability = TEXT_GENERATION
```
[examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:159-166]()

**VLM Model (Vision + Language):**
```swift
RunAnywhere.registerModel(
    id: "smolvlm-500m-instruct-q8_0",
    name: "SmolVLM 500M Instruct",
    url: smolVLMURL,
    framework: .llamaCpp,      // Maps to INFERENCE_FRAMEWORK_LLAMA_CPP
    modality: .multimodal,     // Maps to MODEL_MODALITY_MULTIMODAL
    artifactType: .archive(.tarGz, structure: .directoryBased),
    memoryRequirement: 600_000_000
)
// Capability = VLM
```
[examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:242-252]()

**STT Model (Speech Recognition):**
```swift
RunAnywhere.registerModel(
    id: "sherpa-onnx-whisper-tiny.en",
    name: "Sherpa Whisper Tiny (ONNX)",
    url: whisperURL,
    framework: .onnx,          // Maps to INFERENCE_FRAMEWORK_ONNX
    modality: .speechRecognition,  // Maps to MODEL_MODALITY_SPEECH_RECOGNITION
    artifactType: .archive(.tarGz, structure: .nestedDirectory),
    memoryRequirement: 75_000_000
)
// Capability = STT
```
[examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:289-299]()

**TTS Model (Speech Synthesis):**
```swift
RunAnywhere.registerModel(
    id: "vits-piper-en_US-lessac-medium",
    name: "Piper TTS (US English - Medium)",
    url: piperUSURL,
    framework: .onnx,          // Maps to INFERENCE_FRAMEWORK_ONNX
    modality: .speechSynthesis,  // Maps to MODEL_MODALITY_SPEECH_SYNTHESIS
    artifactType: .archive(.tarGz, structure: .nestedDirectory),
    memoryRequirement: 65_000_000
)
// Capability = TTS
```
[examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:301-311]()

Sources: [examples/ios/RunAnywhereAI/RunAnywhereAI/App/RunAnywhereAIApp.swift:146-343]()

---

## Cross-Platform Consistency

All concepts described in this document are implemented consistently across platform SDKs:

| Concept | Swift (iOS) | Kotlin (Android) | Web (TypeScript) | React Native |
|---------|-------------|------------------|------------------|--------------|
| Two-phase init | `RunAnywhere.initialize()` + background task | `RunAnywhere.initialize()` + coroutine | `RunAnywhere.initialize()` + Promise | `RunAnywhere.initialize()` + async |
| Model states | Enum-based state tracking | Sealed class hierarchy | TypeScript enum | Enum string constants |
| Event bus | Combine publishers | Kotlin Flow | EventEmitter | Callback registration |
| Platform adapter | Actor-isolated bridges | JNI + coroutines | WASM bridge + IndexedDB | Nitro Modules bridge |
| Service registry | C++ registry via Swift bridge | C++ registry via JNI | C++ registry via WASM | C++ registry via Nitro |

The C++ core (`RACommons`) provides unified business logic, while platform SDKs provide idiomatic APIs and handle platform-specific concerns (storage, networking, UI threading).

Sources: [sdk/runanywhere-commons/src/lifecycle/sdk_init.cpp:2-11]()

---

