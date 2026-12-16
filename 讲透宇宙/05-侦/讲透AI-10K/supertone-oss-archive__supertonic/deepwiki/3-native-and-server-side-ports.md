<!-- source: DeepWiki mcp.deepwiki.com · repo supertone-oss-archive/supertonic · page 3 Native and Server-Side Ports · fetched 2026-11-19 -->

# Native and Server-Side Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section provides a high-level overview of the non-UI command-line implementations and their respective build systems across the supported language ports. Supertonic maintains lightweight command-line interface (CLI) examples in eight different programming languages and runtimes, all leveraging ONNX Runtime to execute the core 99M-parameter text-to-speech models locally. 

Each port implements the shared inference contract (text preprocessing, tokenization, ONNX session execution, and WAV audio assembly) using idiomatic language constructs and native ONNX Runtime bindings. For detailed implementation mechanics, build configurations, and dependency management for a specific language, refer to the corresponding child pages.

Sources: [README.md:34-45]()

---

## Architecture and Port Overview

The native ports share a common architectural pattern: parsing command-line flags, normalizing input text, invoking ONNX models for acoustic and vocoder steps, and writing standard 44.1kHz 16-bit WAV files.

```mermaid
graph TD
    UserCLI["User CLI Input"] --> PythonPort["Python py/example_onnx.py"]
    UserCLI --> CppPort["C++ cpp/example_onnx.cpp"]
    UserCLI --> RustPort["Rust rust/src/example_onnx.rs"]
    UserCLI --> GoPort["Go go/example_onnx.go"]
    
    PythonPort --> PyHelper["py/helper.py"]
    CppPort --> CppHelper["cpp/helper.cpp"]
    RustPort --> RustHelper["rust/src/helper.rs"]
    GoPort --> GoHelper["go/helper.go"]
    
    PyHelper --> ONNXRuntime["ONNX Runtime Engine"]
    CppHelper --> ONNXRuntime
    RustHelper --> ONNXRuntime
    GoHelper --> ONNXRuntime
```
*Figure 1: Natural Language Space to Code Entity Mapping for Systemic CLI Execution (Python, C++, Rust, Go)*

Sources: [README.md:34-44]()

```mermaid
graph TD
    UserCLI["User CLI Input"] --> JavaPort["Java java/ExampleONNX.java"]
    UserCLI --> CSharpPort["C# csharp/ExampleONNX.cs"]
    UserCLI --> NodePort["Node.js nodejs/example_onnx.js"]
    UserCLI --> SwiftPort["Swift swift/Sources/ExampleONNX.swift"]
    
    JavaPort --> JavaHelper["java/Helper.java"]
    CSharpPort --> CSharpHelper["csharp/Helper.cs"]
    NodePort --> NodeHelper["nodejs/helper.js"]
    SwiftPort --> SwiftHelper["swift/Sources/Helper.swift"]
    
    JavaHelper --> ONNXRuntime["ONNX Runtime Engine"]
    CSharpHelper --> ONNXRuntime
    NodeHelper --> ONNXRuntime
    SwiftHelper --> ONNXRuntime
```
*Figure 2: Natural Language Space to Code Entity Mapping for Systemic CLI Execution (Java, C#, Node.js, Swift)*

Sources: [README.md:34-44]()

---

### 3.1 Python Example

The Python port serves as the reference implementation for Supertonic. It includes complete scripts for running raw ONNX inference (`py/example_onnx.py`) as well as utilizing the installable PyPI package wrapper (`example_pypi.py`). Dependency management is handled via `uv` or standard `pip` configurations defined in `pyproject.toml` and requirements files, supporting local execution and local HTTP server utilities (`supertonic serve`).

For details, see [Python Example](#3.1).

Sources: [README.md:59-64]()

---

### 3.2 C++ Example

The C++ port provides high-performance, low-latency execution using `cpp/example_onnx.cpp` alongside `cpp/helper.cpp` and `cpp/helper.h`. The build system relies on CMake to integrate native ONNX Runtime C++ APIs and `nlohmann/json` for metadata and voice style parsing.

For details, see [C++ Example](#3.2).

Sources: [README.md:44]()

---

### 3.3 Rust Example

The Rust port implements memory-safe native inference using `rust/src/example_onnx.rs` and `rust/src/helper.rs`. Cargo manages compilation profiles, enabling optimized release binaries that interface directly with the ONNX Runtime crate.

For details, see [Rust Example](#3.3).

Sources: [README.md:44]()

---

### 3.4 Go Example

The Go port uses foreign function interface (FFI) bindings via `go/example_onnx.go` and `go/helper.go`. It requires the `ONNXRUNTIME_LIB_PATH` environment variable to locate shared runtime libraries, with dependency resolution tracked through `go.mod` and `go.sum`.

For details, see [Go Example](#3.4).

Sources: [README.md:44]()

---

### 3.5 Java Example

The Java port packages enterprise-ready inference logic in `java/ExampleONNX.java` and `java/Helper.java`. Build and dependency orchestration are managed through Maven via `pom.xml`, supporting fat JAR packaging for portable deployment.

For details, see [Java Example](#3.5).

Sources: [README.md:44]()

---

### 3.6 C# (.NET) Example

The C# port targets modern .NET 9.0 runtimes through `csharp/Supertonic.csproj`, executing synthesis via `csharp/ExampleONNX.cs` and supporting utility routines in `csharp/Helper.cs`.

For details, see [C# (.NET) Example](#3.6).

Sources: [README.md:44]()

---

### 3.7 Node.js Example

The Node.js port executes text-to-speech pipelines using `nodejs/example_onnx.js` and `nodejs/helper.js`. It features pure-JavaScript WAV file generation and specialized performance considerations for mel-spectrogram handling under Node runtimes.

For details, see [Node.js Example](#3.7).

Sources: [README.md:44]()

---

### 3.8 Swift (macOS CLI) Example

The Swift port delivers a native macOS command-line tool via Swift Package Manager, utilizing `swift/Sources/ExampleONNX.swift` and `swift/Sources/Helper.swift` alongside locked dependency states in `Package.resolved`.

For details, see [Swift (macOS CLI) Example](#3.8).

Sources: [README.md:44]()

---

