<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/onnxruntime-genai · page 4 API Reference · fetched 2026-11-26 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/csharp/NativeMethods.cs](src/csharp/NativeMethods.cs)
- [src/ort_genai.h](src/ort_genai.h)
- [src/ort_genai_c.cpp](src/ort_genai_c.cpp)
- [src/ort_genai_c.h](src/ort_genai_c.h)
- [src/python/python.cpp](src/python/python.cpp)
- [test/csharp/TestOnnxRuntimeGenAIAPI.cs](test/csharp/TestOnnxRuntimeGenAIAPI.cs)
- [test/python/test_onnxruntime_genai_api.py](test/python/test_onnxruntime_genai_api.py)

</details>





This document provides a comprehensive reference of the ONNX Runtime GenAI API across multiple language bindings. It covers the tiered architecture, core components, and how to use them across C, C++, Python, C#, Java, and Objective-C.

## API Architecture Overview

The ONNX Runtime GenAI API follows a tiered design to ensure stability, performance, and easy binding to multiple languages. The core logic is implemented in C++, exposed via a stable C API, and then wrapped in higher-level language-specific bindings.

```mermaid
graph TD
    subgraph "Native Core"
        core["C++ Internal Implementation"]
    end

    subgraph "Tier 1: Stable Bridge"
        c_api["C API (ort_genai_c.h)"]
    end

    subgraph "Tier 2: Wrappers"
        cpp_raii["C++ RAII (ort_genai.h)"]
        py_bind["Python (pybind11)"]
        cs_bind["C# (P/Invoke)"]
        java_bind["Java (JNI)"]
        objc_bind["Objective-C"]
    end

    core --> c_api
    c_api --> cpp_raii
    c_api --> py_bind
    c_api --> cs_bind
    c_api --> java_bind
    c_api --> objc_bind

    style core stroke-dasharray: 5 5
```
Sources: [src/ort_genai_c.h:1-83](), [src/ort_genai.h:17-20](), [src/python/python.cpp:3-8](), [src/csharp/NativeMethods.cs:28-108]()

## Core Components and Relationships

The API is centered around a few primary entities that manage the lifecycle of a generative AI inference session.

```mermaid
classDiagram
    class OgaConfig {
        +AppendProvider(name)
        +SetProviderOption(name, value)
    }
    class OgaModel {
        +Create(config)
    }
    class OgaTokenizer {
        +Encode(text)
        +Decode(tokens)
    }
    class OgaGeneratorParams {
        +SetSearchOption(key, value)
    }
    class OgaGenerator {
        +AppendTokens(tokens)
        +GenerateNextToken()
        +IsDone()
    }
    
    OgaConfig --> OgaModel : initializes
    OgaModel --> OgaTokenizer : creates
    OgaModel --> OgaGeneratorParams : creates
    OgaModel --> OgaGenerator : executes on
    OgaGeneratorParams --> OgaGenerator : configures
```
Sources: [src/ort_genai_c.h:62-82](), [src/ort_genai.h:159-460]()

### Global Lifecycle
The library requires explicit initialization and shutdown to manage ONNX Runtime globals safely.
*   **C API**: `OgaShutdown()` must be called before process exit [src/ort_genai_c.h:149-149]().
*   **C++ API**: Handled by the `OgaHandle` RAII wrapper [src/ort_genai.h:671-683]().
*   **C# API**: Managed via the `OgaHandle` `IDisposable` class [src/csharp/NativeMethods.cs:165-166]().

## Tiered API Reference

### 4.1 C/C++ API
The C API (`ort_genai_c.h`) is the source of truth for all external bindings. It uses opaque handles (e.g., `OgaModel*`) and returns `OgaResult*` for error handling [src/ort_genai_c.cpp:93-119](). The C++ API (`ort_genai.h`) is a header-only RAII wrapper that converts C-style errors into C++ exceptions [src/ort_genai.h:65-69]().

For details, see [C/C++ API](#4.1).

### 4.2 Python API
The Python binding is implemented using `pybind11` [src/python/python.cpp:3-5](). it provides seamless integration with NumPy arrays for input tokens and logits [src/python/python.cpp:161-175](). It also supports advanced features like the constrained generation interface (Guidance).

For details, see [Python API](#4.2).

### 4.3 C# API
The C# API uses P/Invoke to call into the native library via the `NativeMethods` class [src/csharp/NativeMethods.cs:11-21](). It provides high-level classes like `Generator`, `Model`, and `Tokenizer` that implement `IDisposable` [src/csharp/NativeMethods.cs:99-99](). It also includes an `OnnxRuntimeGenAIChatClient` for integration with `Microsoft.Extensions.AI`.

For details, see [C# API](#4.3).

### 4.4 Java API
The Java API provides JNI-based bindings primarily targeting Android and server-side Java applications. It mirrors the core classes (`Model`, `Tokenizer`, `Generator`) and provides a `SimpleGenAI` helper for rapid prototyping.

For details, see [Java API](#4.4).

### 4.5 Objective-C API
The Objective-C API provides a native wrapper for Apple platforms (iOS/macOS). It wraps the C API into Objective-C classes (e.g., `OGAModel`, `OGAGenerator`) and is typically distributed as an XCFramework.

For details, see [Objective-C API](#4.5).

## Search Options Reference

All language bindings allow configuring the generation process through `GeneratorParams`. Common options include:

| Option | Type | Description |
| :--- | :--- | :--- |
| `max_length` | int | Maximum tokens to generate |
| `do_sample` | bool | Enable sampling (Top-P/Top-K) |
| `temperature` | float | Soften probability distribution |
| `top_p` | float | Nucleus sampling threshold |
| `top_k` | int | Sample from top K tokens |

Sources: [src/ort_genai_c.h:296-320](), [src/python/python.cpp:181-200](), [src/csharp/NativeMethods.cs:101-105]()

## Multi-Modal Support
The API supports Vision-Language and Audio-Language models through the `MultiModalProcessor`.
*   **C++**: `OgaMultiModalProcessor::Create(*model)` [src/ort_genai.h:553-557]().
*   **Python**: `og.MultiModalProcessor(model)` [src/python/python.cpp:440-460]().
*   **C#**: `new MultiModalProcessor(model)` [src/csharp/NativeMethods.cs:390-390]()

Sources: [src/ort_genai_c.h:730-770](), [src/ort_genai.h:553-610]()

---

