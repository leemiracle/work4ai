<!-- source: DeepWiki mcp.deepwiki.com · repo RunanywhereAI/runanywhere-sdks · page 3 Native Commons Layer · fetched 2026-11-19 -->

# Native Commons Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engines/AGENTS.md](engines/AGENTS.md)
- [sdk/runanywhere-commons/AGENTS.md](sdk/runanywhere-commons/AGENTS.md)
- [sdk/runanywhere-commons/CMakeLists.txt](sdk/runanywhere-commons/CMakeLists.txt)
- [sdk/runanywhere-commons/docs/ARCHITECTURE.md](sdk/runanywhere-commons/docs/ARCHITECTURE.md)
- [sdk/runanywhere-commons/exports/RACommons.exports](sdk/runanywhere-commons/exports/RACommons.exports)
- [sdk/runanywhere-commons/include/rac/core/rac_platform_adapter.h](sdk/runanywhere-commons/include/rac/core/rac_platform_adapter.h)
- [sdk/runanywhere-commons/include/rac/infrastructure/events/rac_sdk_event_stream.h](sdk/runanywhere-commons/include/rac/infrastructure/events/rac_sdk_event_stream.h)
- [sdk/runanywhere-commons/include/rac/infrastructure/http/rac_http_client.h](sdk/runanywhere-commons/include/rac/infrastructure/http/rac_http_client.h)
- [sdk/runanywhere-commons/include/rac/infrastructure/network/rac_endpoints.h](sdk/runanywhere-commons/include/rac/infrastructure/network/rac_endpoints.h)
- [sdk/runanywhere-commons/src/infrastructure/events/event_publisher.cpp](sdk/runanywhere-commons/src/infrastructure/events/event_publisher.cpp)
- [sdk/runanywhere-commons/src/infrastructure/http/rac_http_client_default.cpp](sdk/runanywhere-commons/src/infrastructure/http/rac_http_client_default.cpp)
- [sdk/runanywhere-commons/src/infrastructure/http/rac_http_client_emscripten.cpp](sdk/runanywhere-commons/src/infrastructure/http/rac_http_client_emscripten.cpp)
- [sdk/runanywhere-commons/src/infrastructure/http/rac_http_transport.cpp](sdk/runanywhere-commons/src/infrastructure/http/rac_http_transport.cpp)
- [sdk/runanywhere-commons/src/infrastructure/http/rac_http_transport_ref.h](sdk/runanywhere-commons/src/infrastructure/http/rac_http_transport_ref.h)
- [sdk/runanywhere-commons/src/infrastructure/network/endpoints.cpp](sdk/runanywhere-commons/src/infrastructure/network/endpoints.cpp)
- [sdk/runanywhere-commons/src/jni/runanywhere_commons_jni.cpp](sdk/runanywhere-commons/src/jni/runanywhere_commons_jni.cpp)
- [sdk/runanywhere-commons/tests/CMakeLists.txt](sdk/runanywhere-commons/tests/CMakeLists.txt)
- [sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_http_client.h](sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_http_client.h)
- [sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_model_registry.h](sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_model_registry.h)
- [sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_platform_adapter.h](sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_platform_adapter.h)
- [sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_sdk_event_stream.h](sdk/runanywhere-swift/Sources/RunAnywhere/CRACommons/include/rac_sdk_event_stream.h)
- [sdk/runanywhere-web/wasm/CMakeLists.txt](sdk/runanywhere-web/wasm/CMakeLists.txt)

</details>



## Purpose and Scope

The Native Commons Layer is the foundational C/C++ library (`rac_commons`) that provides core infrastructure, service abstractions, and ML backend integrations for the entire RunAnywhere SDK ecosystem. It serves as the common implementation layer shared across all platform SDKs (Swift, Kotlin, Web, React Native).

This page covers the architecture, build system, API surface, and backend modules of the RACommons library located at `sdk/runanywhere-commons/`. 

**Sources:** [sdk/runanywhere-commons/CMakeLists.txt:1-25](), [sdk/runanywhere-commons/AGENTS.md:81-85]()

---

## Architecture Overview

The RACommons library follows a layered architecture with clear separation between core infrastructure, service abstractions, feature implementations, and pluggable backends. It utilizes a **Two-Layer Feature Pattern**: a Service layer for dispatch and a Component layer for lifecycle and public API.

### Component Architecture

```mermaid
graph TB
    subgraph "Platform SDKs"
        SwiftSDK["Swift SDK<br/>(SPM Package)"]
        KotlinSDK["Kotlin SDK<br/>(JNI)"]
        WebSDK["Web SDK<br/>(WASM)"]
    end
    
    subgraph "C API Surface (rac_*.h)"
        CoreAPI["rac_init()<br/>rac_platform_adapter_t"]
        ProtoAPI["rac_llm_generate_proto()<br/>rac_stt_stream_start_proto()<br/>rac_voice_agent_process_proto()"]
    end
    
    subgraph "rac_commons Library"
        Core["Core Architecture<br/>rac_core.cpp<br/>rac_sdk_init.cpp"]
        Registry["Plugin Registry<br/>rac_plugin_loader.cpp<br/>rac_plugin_entry.cpp"]
        Infrastructure["Infrastructure<br/>rac_model_registry.cpp<br/>rac_download_orchestrator.cpp<br/>rac_http_client.cpp"]
        Features["Feature Components<br/>rac_llm_component.cpp<br/>rac_stt_component.cpp<br/>rac_voice_agent.cpp"]
    end
    
    subgraph "Backend Modules"
        LlamaCPP["rac_backend_llamacpp<br/>LLM + VLM<br/>(llama.cpp)"]
        ONNX["rac_backend_onnx<br/>STT/TTS/VAD/Embed<br/>(ONNX Runtime + Sherpa)"]
        Platform["rac_backend_platform<br/>Apple Foundation Models<br/>(AVFoundation)"]
    end
    
    SwiftSDK --> CoreAPI
    KotlinSDK --> CoreAPI
    WebSDK --> CoreAPI
    
    CoreAPI --> Core
    CoreAPI --> ProtoAPI
    
    ProtoAPI --> Features
    Features --> Registry
    Registry --> Infrastructure
    
    Features --> LlamaCPP
    Features --> ONNX
    Features --> Platform
```

**Sources:** [sdk/runanywhere-commons/AGENTS.md:87-119](), [sdk/runanywhere-commons/src/jni/runanywhere_commons_jni.cpp:16-35]()

### Core Components

The library is organized into distinct functional layers:

| Layer | Purpose | Detail Page |
|-------|---------|-------------|
| **C++ Core Architecture** | Service registry, lifecycle management, and plugin system. | [C++ Core Architecture](#3.1) |
| **Backend Modules** | Integration with inference engines like llama.cpp and ONNX Runtime. | [Backend Modules](#3.2) |
| **Platform Adapter** | Bidirectional callbacks for platform-specific I/O and transport. | [Platform Adapter Pattern](#3.3) |
| **Native Build System** | CMake configuration and dependency management. | [Native Build System](#3.4) |
| **IDL and Protobuf** | Canonical wire format for cross-platform communication. | [IDL and Protobuf System](#3.5) |

**Sources:** [sdk/runanywhere-commons/AGENTS.md:121-133](), [sdk/runanywhere-commons/CMakeLists.txt:20-25]()

---

## Source Organization

The RACommons codebase follows a structured directory layout:

```
sdk/runanywhere-commons/
├── CMakeLists.txt                 # Root build configuration
├── VERSION                        # Library version
├── VERSIONS                       # Dependency versions (Single Source of Truth)
├── include/rac/                   # Public C API headers
│   ├── core/                      # Core types, errors, platform adapter
│   ├── features/                  # Modality-specific headers (LLM, STT, etc.)
│   └── infrastructure/            # Model management and networking
├── src/                           # Implementation
│   ├── core/                      # Core logic
│   ├── infrastructure/            # Services (HTTP, Events, Models)
│   ├── features/                  # Component logic (LLM, Voice, etc.)
│   ├── jni/                       # Android JNI bridge
│   └── generated/                 # Generated Protobuf C++ sources
├── exports/                       # Symbol export lists (Apple/Linker)
└── tests/                         # Integration and unit tests
```

**Sources:** [sdk/runanywhere-commons/CMakeLists.txt:6-14](), [sdk/runanywhere-commons/exports/RACommons.exports:1-38]()

---

## Build System Overview

The build system is powered by CMake (minimum 3.24) and centers around the `rac_commons` target. It supports platform detection for iOS, Android, macOS, Linux, Windows, and Emscripten.

### Key Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `RAC_BUILD_BACKENDS` | `OFF` | Build ML backends (LlamaCPP, ONNX, RAG) |
| `RAC_BUILD_JNI` | `OFF` | Build JNI bridge for Android/JVM |
| `RAC_BUILD_PLATFORM` | `ON` | Build Apple Foundation Models / System TTS |
| `RAC_REGENERATE_PROTO` | `OFF` | Regenerate C++ proto sources from `idl/*.proto` |

For more details on platform detection and dependency management, see [Native Build System](#3.4).

**Sources:** [sdk/runanywhere-commons/CMakeLists.txt:28-43](), [sdk/runanywhere-commons/CMakeLists.txt:138-155]()

---

## C API and ABI Surface

The library exposes a stable C ABI, allowing it to be consumed by multiple languages. Modern SDK interactions primarily use the **Proto-byte ABI**, where complex data structures are passed as serialized Protobuf buffers.

### Symbol Exports
To maintain a clean binary interface, symbols are explicitly exported via export lists. On Apple platforms, this is controlled by `RACommons.exports`.

```c
// Example Core Exports
_rac_init
_rac_shutdown
_rac_get_version
_rac_set_platform_adapter
```

**Sources:** [sdk/runanywhere-commons/exports/RACommons.exports:43-66]()

### JNI Bridge
For Android and JVM platforms, a JNI bridge (`runanywhere_commons_jni.cpp`) wraps the C API. It focuses on thin data conversion, primarily passing `jbyteArray` (Protobuf bytes) between Kotlin and C++.

**Sources:** [sdk/runanywhere-commons/src/jni/runanywhere_commons_jni.cpp:1-35]()

---

## Child Pages

- **[C++ Core Architecture](#3.1)**: Detail the service registry, component architecture, and plugin system.
- **[Backend Modules](#3.2)**: Explain LlamaCPP, ONNX, and Platform backends.
- **[Platform Adapter Pattern](#3.3)**: Detail the `rac_platform_adapter_t` bidirectional callback architecture.
- **[Native Build System](#3.4)**: Document CMake configuration and the `VERSIONS` source of truth.
- **[IDL and Protobuf System](#3.5)**: Document the canonical wire format and multi-language codegen.

---

