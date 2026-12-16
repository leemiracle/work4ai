<!-- source: DeepWiki mcp.deepwiki.com · repo k2-fsa/sherpa-onnx · page 3 Public API Layers · fetched 2026-11-25 -->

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

