<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 7 Language Bindings · fetched 2026-11-19 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [examples/rust-axum/Cargo.toml](examples/rust-axum/Cargo.toml)
- [examples/rust-axum/package.json](examples/rust-axum/package.json)
- [rust/perspective-client/Cargo.toml](rust/perspective-client/Cargo.toml)
- [rust/perspective-client/perspective.proto](rust/perspective-client/perspective.proto)
- [rust/perspective-client/src/rust/client.rs](rust/perspective-client/src/rust/client.rs)
- [rust/perspective-client/src/rust/table.rs](rust/perspective-client/src/rust/table.rs)
- [rust/perspective-client/src/rust/utils/mod.rs](rust/perspective-client/src/rust/utils/mod.rs)
- [rust/perspective-client/src/rust/view.rs](rust/perspective-client/src/rust/view.rs)
- [rust/perspective-js/Cargo.toml](rust/perspective-js/Cargo.toml)
- [rust/perspective-js/package.json](rust/perspective-js/package.json)
- [rust/perspective-js/src/rust/client.rs](rust/perspective-js/src/rust/client.rs)
- [rust/perspective-js/src/ts/perspective.node.ts](rust/perspective-js/src/ts/perspective.node.ts)
- [rust/perspective-python/Cargo.toml](rust/perspective-python/Cargo.toml)
- [rust/perspective-python/package.json](rust/perspective-python/package.json)
- [rust/perspective-python/perspective/__init__.py](rust/perspective-python/perspective/__init__.py)
- [rust/perspective-python/pyproject.toml](rust/perspective-python/pyproject.toml)
- [rust/perspective-python/src/client/client_async.rs](rust/perspective-python/src/client/client_async.rs)
- [rust/perspective-python/src/client/client_sync.rs](rust/perspective-python/src/client/client_sync.rs)
- [rust/perspective-server/Cargo.toml](rust/perspective-server/Cargo.toml)
- [rust/perspective-viewer/Cargo.toml](rust/perspective-viewer/Cargo.toml)
- [rust/perspective/Cargo.toml](rust/perspective/Cargo.toml)

</details>



## Purpose and Scope

This document describes how Perspective's Rust layer is exposed to JavaScript and Python environments through language-specific bindings. The bindings enable the same C++ data engine to be used from multiple programming languages while maintaining a consistent API surface. For information about the C++ engine itself, see [Core C++ Engine](#5). For details about the Rust wrapper layer, see [Rust Layer](#6).

## Overview

Perspective uses Rust as a compilation and binding hub to expose the C++ engine to multiple language ecosystems. The architecture consists of:

1.  **`perspective-client`** - Shared Rust crate providing Protobuf serialization and client-side abstractions. [rust/perspective-client/Cargo.toml:14-31]()
2.  **`perspective-server`** - Rust crate with FFI bindings to the C++ engine. [rust/perspective-server/Cargo.toml:14-32]()
3.  **Language-specific binding crates**:
    *   **`perspective-js`** - Compiled to WebAssembly for JavaScript/browser environments. [rust/perspective-js/Cargo.toml:14-23]()
    *   **`perspective-python`** - Compiled to native extensions via PyO3 for Python. [rust/perspective-python/Cargo.toml:14-38]()

### Binding Architecture Flow

The following diagram illustrates the relationship between the core C++ engine, the intermediate Rust crates, and the final language-specific distributions.

```mermaid
graph TB
    subgraph "C++ Engine"
        CPP_ENGINE["C++ Data Engine"]
    end

    subgraph "Rust Foundation"
        P_SERVER["perspective-server"]
        P_CLIENT["perspective-client"]
    end

    subgraph "Language Bindings"
        P_JS["perspective-js"]
        P_PY["perspective-python"]
    end

    subgraph "Target Ecosystems"
        NPM["@perspective-dev/client (NPM)"]
        PYPI["perspective-python (PyPI)"]
    end

    CPP_ENGINE -->|"FFI"| P_SERVER
    P_SERVER --> P_JS
    P_SERVER --> P_PY
    
    P_CLIENT --> P_JS
    P_CLIENT --> P_PY
    
    P_JS -->|"wasm-bindgen"| NPM
    P_PY -->|"PyO3 / Maturin"| PYPI
```

**Sources:** [rust/perspective-client/Cargo.toml:51-52](), [rust/perspective-server/Cargo.toml:48](), [rust/perspective-js/Cargo.toml:66](), [rust/perspective-python/Cargo.toml:60-61]()

## Shared Foundation

Both language bindings depend on `perspective-client` and `perspective-server` crates, which provide common functionality:

| Component | Role | Key Types / Files |
| :--- | :--- | :--- |
| `perspective-client` | Protobuf serialization, configuration structures | `Table`, `View`, `perspective.proto` |
| `perspective-server` | FFI bindings to C++, Table/View implementations | `Server`, `Session`, `link-cplusplus` |

The `perspective-client` crate uses Protocol Buffers (`perspective.proto`) for cross-language serialization, ensuring that view configurations and data can be serialized consistently across JavaScript, Python, and the C++ engine. [rust/perspective-client/Cargo.toml:30-31]()

**Sources:** [rust/perspective-client/Cargo.toml:14-97](), [rust/perspective-server/Cargo.toml:14-71](), [rust/perspective-client/src/rust/client.rs:25-31]()

## 7.1 JavaScript and WebAssembly Bindings

The `perspective-js` crate compiles the Rust/C++ stack to WebAssembly, producing the `@perspective-dev/client` npm package. This package runs in both browser and Node.js environments. [rust/perspective-js/package.json:2-21]()

For details, see [JavaScript and WebAssembly Bindings](#7.1).

### Build and Features
The JavaScript binding uses `wasm-bindgen` to facilitate interop between Rust and JavaScript. [rust/perspective-js/Cargo.toml:96-98]() It supports feature flags like `talc-allocator` for memory metrics and `external-cpp` for development. [rust/perspective-js/Cargo.toml:49-56]()

### JavaScript Package Structure
The compiled package provides multiple entry points for different environments:
*   **Browser**: `dist/esm/perspective.js` [rust/perspective-js/package.json:33]()
*   **Node.js**: `dist/esm/perspective.node.js` [rust/perspective-js/package.json:28]()
*   **CDN**: `dist/cdn/perspective.js` [rust/perspective-js/package.json:23]()

**Sources:** [rust/perspective-js/Cargo.toml:1-110](), [rust/perspective-js/package.json:1-96]()

## 7.2 Python Bindings

The `perspective-python` crate uses PyO3 to create native Python extension modules. The build process is managed by Maturin, producing platform-specific wheels. [rust/perspective-python/pyproject.toml:13-15]()

For details, see [Python Bindings](#7.2).

### Python API Surface
The Python binding exposes a high-level API including `Table`, `View`, and `Server` classes. [rust/perspective-python/perspective/__init__.py:16-23]() It supports common data formats like `pandas.DataFrame`, `polars.DataFrame`, and Apache Arrow. [rust/perspective-python/perspective/__init__.py:113-120]()

### Python Entity Mapping

This diagram maps common Perspective concepts to their specific implementations within the `perspective-python` package.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_TABLE["Data Table"]
        NL_VIEW["Data View"]
        NL_ENGINE["Calculation Engine"]
        NL_WIDGET["UI Component"]
    end

    subgraph "Code Entity Space (perspective-python)"
        PY_TABLE["class Table"]
        PY_VIEW["class View"]
        PY_SERVER["class Server"]
        PY_ASYNC_SERVER["class AsyncServer"]
        PY_WIDGET["class PerspectiveWidget"]
    end

    NL_TABLE --> PY_TABLE
    NL_VIEW --> PY_VIEW
    NL_ENGINE --> PY_SERVER
    NL_ENGINE --> PY_ASYNC_SERVER
    NL_WIDGET --> PY_WIDGET
```

**Sources:** [rust/perspective-python/perspective/__init__.py:16-23](), [rust/perspective-python/perspective/__init__.py:78-81](), [rust/perspective-python/src/client/client_sync.rs:85-86]()

### Framework Integrations
`perspective-python` includes built-in handlers for popular web frameworks to host virtual tables:
*   `PerspectiveTornadoHandler` for Tornado. [rust/perspective-python/perspective/__init__.py:82-83]()
*   `PerspectiveStarletteHandler` for Starlette/FastAPI. [rust/perspective-python/perspective/__init__.py:84-86]()
*   `PerspectiveAIOHTTPHandler` for AIOHTTP. [rust/perspective-python/perspective/__init__.py:87-88]()

**Sources:** [rust/perspective-python/Cargo.toml:1-89](), [rust/perspective-python/perspective/__init__.py:1-175](), [rust/perspective-python/pyproject.toml:1-65]()

---

