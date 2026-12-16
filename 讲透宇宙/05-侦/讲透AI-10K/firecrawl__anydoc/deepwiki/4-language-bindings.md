<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/anydoc · page 4 Language Bindings · fetched 2026-11-19 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [node/src/lib.rs](node/src/lib.rs)
- [python/anydoc/_anydoc.pyi](python/anydoc/_anydoc.pyi)
- [python/src/lib.rs](python/src/lib.rs)
- [wasm/src/document.rs](wasm/src/document.rs)
- [wasm/src/typescript.rs](wasm/src/typescript.rs)

</details>



The `anydoc` core is implemented in Rust to provide high-performance, memory-safe document parsing. To make this functionality accessible to the broader ecosystem, `anydoc` provides official bindings for **Node.js**, **Python**, and **WebAssembly**. These bindings use Foreign Function Interface (FFI) and specialized toolchains to bridge the Rust core with target runtimes while maintaining the performance characteristics of the underlying engine [Cargo.toml:1-12]().

### High-Level Architecture

The bindings wrap the core `anydoc` crate and expose three primary conversion functions: `to_markdown`, `to_markdown_bytes`, and `to_document` [python/src/lib.rs:166-196](), [node/src/lib.rs:100-136](). The bindings are designed to be "invisible," ensuring that heavy computation does not block the host language's execution model.

| Feature | Node.js Implementation | Python Implementation | WebAssembly Implementation |
| :--- | :--- | :--- | :--- |
| **FFI Bridge** | `napi-rs` | `PyO3` | `wasm-bindgen` |
| **Concurrency** | `libuv` thread pool | GIL release via `py.detach()` | Single-threaded (Sync) |
| **Distribution** | Pre-built binaries via npm | Wheels via PyPI (Maturin) | npm package (@firecrawl/anydoc-wasm) |
| **Data Transfer** | Native FFI / Serde | Native FFI | `serde-wasm-bindgen` |

### FFI Mapping Overview

The following diagram illustrates how the language-specific wrappers interact with the Rust core entities.

**Binding Translation Layer**
```mermaid
graph LR
    subgraph "Node.js (N-API)"
        N_API["toMarkdown()"]
        N_DOC["Document Object"]
    end

    subgraph "Python (PyO3)"
        P_API["to_markdown()"]
        P_DOC["Document Class"]
    end

    subgraph "Rust Core"
        R_CORE["anydoc::to_markdown"]
        R_MODEL["anydoc::model::Document"]
    end

    N_API -->|"napi::bindgen_prelude::AsyncTask"| R_CORE
    P_API -->|"py.detach()"| R_CORE
    R_MODEL -->|"Serialize"| N_DOC
    R_MODEL -->|"PyClass"| P_DOC
```
Sources: [node/src/lib.rs:101-103](), [python/src/lib.rs:166-168](), [wasm/src/document.rs:9-15]()

---

### Node.js Binding (@firecrawl/anydoc)

The Node.js binding is built using `napi-rs`. It targets modern Node.js environments and provides a fully asynchronous API. By offloading document conversion to the `libuv` thread pool via `AsyncTask`, `anydoc` ensures that the Node.js event loop remains responsive even when processing large documents [node/src/lib.rs:101-136]().

**Key Characteristics:**
- **Async Execution:** Methods return Promises and execute in background threads via the `Task` trait [node/src/lib.rs:188-200]().
- **Error Handling:** Maps Rust `ConvertError` to JavaScript `Error` objects with a specific `code` property (e.g., `'needsOcr'`, `'resourceLimit'`) [node/src/lib.rs:148-180]().
- **Platform Coverage:** Distributed as platform-specific binary packages using the `@napi-rs/cli` toolchain.

For details, see [Node.js Binding (@firecrawl/anydoc)](#4.1).

---

### Python Binding (firecrawl-anydoc)

The Python binding is implemented using `PyO3` and managed via `maturin`. It allows Python developers to import `anydoc` as a native module. A critical feature is the explicit release of the Global Interpreter Lock (GIL) using `py.detach()`, allowing true parallel execution in multi-threaded Python applications [python/src/lib.rs:167-177]().

**Key Characteristics:**
- **GIL Management:** Uses `py.detach(|| ...)` to ensure Rust code runs independently of the Python lock.
- **Exception Hierarchy:** Maps Rust's `ConvertError` to a Python `ConvertError` base class and specific subclasses like `UnsupportedError` and `NeedsOcrError` [python/src/lib.rs:11-65]().
- **Type Stubs:** Provides a `.pyi` file for full IDE autocomplete and static type checking [python/anydoc/_anydoc.pyi:1-107]().

For details, see [Python Binding (firecrawl-anydoc)](#4.2).

---

### WebAssembly Binding (@firecrawl/anydoc-wasm)

The WebAssembly binding uses `wasm-bindgen` and `serde-wasm-bindgen` to enable document conversion directly in the browser or other WASM runtimes. Unlike the other bindings, it does not support PDF conversion (as `pdf-inspector` requires native OS features) but provides full support for Office and OpenDocument formats [wasm/src/typescript.rs:18-33]().

**Key Characteristics:**
- **Serialization:** Uses `serde-wasm-bindgen` to convert the Rust `Document` model into plain JavaScript objects [wasm/src/document.rs:1-15]().
- **TypeScript Sections:** Includes a `typescript_custom_section` to provide accurate type definitions for the serialized JS objects [wasm/src/typescript.rs:10-241]().

For details, see [WebAssembly Binding (@firecrawl/anydoc-wasm)](#4.3).

---

### Data Flow and Entity Mapping

The bindings act as a pass-through for the core logic, ensuring that the same `Document` model is used regardless of the entry point.

**Code Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (Rust)"
        RC["anydoc::to_document"]
        RM["anydoc::model::Document"]
        RE["anydoc::ConvertError"]
    end

    subgraph "Language Bindings"
        JS_M["wasm/src/typescript.rs: interface Document"]
        PY_M["python/anydoc/_anydoc.pyi: class Document"]
        NODE_E["node/src/lib.rs: enum Format"]
    end

    RC --> RM
    RM -.->|"serde / wasm-bindgen"| JS_M
    RM -.->|"PyO3 / pyclass"| PY_M
    RE -->|"Failure::capture"| JS_ERR["JavaScript Error (code)"]
    RE -->|"convert_error"| PY_ERR["anydoc.ConvertError"]
```
Sources: [node/src/lib.rs:16-33](), [python/src/lib.rs:106-139](), [wasm/src/typescript.rs:44-52]()

---

