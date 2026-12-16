<!-- source: DeepWiki mcp.deepwiki.com · repo alphacep/vosk-api · page 3 Language Bindings · fetched 2026-11-25 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [android/lib/src/main/java/org/vosk/LibVosk.java](android/lib/src/main/java/org/vosk/LibVosk.java)
- [android/lib/src/main/java/org/vosk/Recognizer.java](android/lib/src/main/java/org/vosk/Recognizer.java)
- [csharp/nuget/Vosk.nuspec](csharp/nuget/Vosk.nuspec)
- [java/lib/build.gradle](java/lib/build.gradle)
- [java/lib/src/main/java/org/vosk/LibVosk.java](java/lib/src/main/java/org/vosk/LibVosk.java)
- [java/lib/src/main/java/org/vosk/Recognizer.java](java/lib/src/main/java/org/vosk/Recognizer.java)
- [java/lib/src/test/java/org/vosk/test/DecoderTest.java](java/lib/src/test/java/org/vosk/test/DecoderTest.java)
- [nodejs/.npmignore](nodejs/.npmignore)
- [nodejs/README.md](nodejs/README.md)
- [nodejs/index.js](nodejs/index.js)
- [nodejs/package.json](nodejs/package.json)
- [python/README.md](python/README.md)
- [webjs/index.js](webjs/index.js)

</details>



## Overview and Purpose

This page documents the language bindings available in the Vosk API speech recognition toolkit. Language bindings are interfaces that allow Vosk's core C/C++ functionality to be accessed from various programming languages without requiring users to interact with the C/C++ code directly.

Vosk provides official bindings for multiple programming languages, enabling developers to use the speech recognition capabilities in their preferred development environment. For information about the core components that these bindings wrap, see [Core Components](#2).

Sources: [README.md:13-15]()

## Architecture of Language Bindings

The language bindings in Vosk follow a consistent architecture pattern where all language-specific implementations wrap a common C API defined in `vosk_api.h`. This design ensures uniform functionality across all supported programming languages while allowing idiomatic usage in each language.

```mermaid
flowchart TD
    subgraph "Native Core (C++)"
        NativeLib["libvosk (C++ Engine)"]
        Kaldi["Kaldi Framework"]
        Models["Acoustic Models"]
    end
    
    subgraph "C API Layer"
        CAPI["vosk_api.h (C Interface)"]
    end
    
    subgraph "Language Bindings (FFI/JNA/CGo)"
        Python["Python (CFFI)"]
        Java["Java/Android (JNA)"]
        NodeJS["Node.js (ffi-napi)"]
        CSharp["C# (P/Invoke)"]
        Go["Go (CGo)"]
        Rust["Rust (FFI)"]
    end
    
    NativeLib --> CAPI
    Kaldi --> NativeLib
    Models --> NativeLib
    
    CAPI --> Python
    CAPI --> Java
    CAPI --> NodeJS
    CAPI --> CSharp
    CAPI --> Go
    CAPI --> Rust
```

Sources: [README.md:13-15](), [nodejs/index.js:86-105](), [java/lib/src/main/java/org/vosk/LibVosk.java:45-95]()

## Common API Structure

All language bindings expose a similar API structure, wrapping the native `vosk_` functions into high-level classes. The common core classes and methods are described below:

```mermaid
classDiagram
    class LibVosk_Native {
        <<C Interface>>
        +vosk_model_new(path)
        +vosk_recognizer_new(model, rate)
        +vosk_recognizer_accept_waveform(rec, data, len)
        +vosk_recognizer_result(rec)
        +vosk_spk_model_new(path)
    }
    
    class Model {
        +handle/pointer
        +free()
    }
    
    class Recognizer {
        +acceptWaveform(data)
        +getResult()
        +getPartialResult()
        +getFinalResult()
    }
    
    LibVosk_Native ..> Model : creates
    LibVosk_Native ..> Recognizer : creates
    Recognizer --> Model : requires
```

Sources: [java/lib/src/main/java/org/vosk/LibVosk.java:45-95](), [nodejs/index.js:86-105](), [java/lib/src/main/java/org/vosk/Recognizer.java:18-24]()

## Available Language Bindings

Vosk provides bindings for the following programming languages:

| Language | Package Name | Version | Package Format | Dependencies |
|----------|--------------|---------|----------------|--------------|
| [Python API](#3.1) | `vosk` | 0.3.75 | PyPI wheel | `cffi` |
| [Java/Android API](#3.2) | `com.alphacephei:vosk` | 0.3.75 | Maven/Gradle | `JNA 5.18.1` |
| [Node.js API](#3.3) | `vosk` | 0.3.75 | npm | `ffi-napi`, `ref-napi` |
| [C# API](#3.4) | `Vosk` | 0.3.75 | NuGet | `.net8.0` |
| [Go API](#3.5) | `vosk-api/go` | - | go get | `CGo` |
| [Other Language Bindings](#3.6) | `vosk` | - | RubyGem, Rust, etc | - |

Sources: [java/lib/build.gradle:17-28](), [nodejs/package.json:2-26](), [csharp/nuget/Vosk.nuspec:4-27]()

## Python API
The Python binding uses `CFFI` to load the native library. It includes a high-level `KaldiRecognizer` and `Model` class. It also provides a CLI tool for transcription.
For details, see [Python API](#3.1).

Sources: [python/README.md:1-25]()

## Java/Android API
The Java binding uses `JNA` (`net.java.dev.jna`). On Windows, it includes logic in `LibVosk.java` to extract dependent DLLs like `libwinpthread-1` and `libstdc++-6` to a temporary directory before loading `libvosk`.
For details, see [Java/Android API](#3.2).

Sources: [java/lib/src/main/java/org/vosk/LibVosk.java:12-43](), [java/lib/build.gradle:28]()

## Node.js API
The Node.js interface relies on `ffi-napi` and `ref-napi`. It dynamically resolves the shared object name (`soname`) based on `os.platform()` and `os.arch()`, supporting Windows (`libvosk.dll`), macOS (`libvosk.dylib`), and Linux (`libvosk.so` for x86_64 and arm64).
For details, see [Node.js API](#3.3).

Sources: [nodejs/index.js:70-84](), [nodejs/package.json:20-26]()

## C# API
The C# binding is delivered via NuGet and uses P/Invoke via `VoskPINVOKE`. It targets `.net8.0` and includes MSBuild targets to ensure the native libraries are copied to the output directory.
For details, see [C# API](#3.4).

Sources: [csharp/nuget/Vosk.nuspec:25-32]()

## Go API
The Go binding uses `CGo` to interface with the C header. It provides wrappers for `VoskModel`, `VoskSpkModel`, and `VoskRecognizer`.
For details, see [Go API](#3.5).

Sources: [README.md:14-15]()

## Other Language Bindings
Vosk also supports Ruby (FFI-based), Rust, and iOS (Swift/Objective-C). These follow the same pattern of wrapping the `vosk_api.h` functions.
For details, see [Other Language Bindings](#3.6).

Sources: [README.md:14-15]()

## Usage Pattern

The basic pattern for using Vosk in any language binding follows this general flow:

```mermaid
sequenceDiagram
    participant App as Application
    participant Model as Vosk Model
    participant Rec as Recognizer
    
    App->>Model: new Model(path)
    Model-->>App: Handle
    App->>Rec: new Recognizer(model, sampleRate)
    loop Audio Data
        App->>Rec: acceptWaveform(bytes)
        alt is_silence
            Rec-->>App: getResult() (JSON)
        else processing
            Rec-->>App: getPartialResult() (JSON)
        end
    end
    App->>Rec: getFinalResult()
```

Sources: [java/lib/src/test/java/org/vosk/test/DecoderTest.java:29-48](), [nodejs/index.js:126-148]()

---

