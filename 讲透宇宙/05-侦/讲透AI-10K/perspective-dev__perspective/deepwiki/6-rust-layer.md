<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 6 Rust Layer · fetched 2026-11-19 -->

# Rust Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [examples/rust-axum/Cargo.toml](examples/rust-axum/Cargo.toml)
- [examples/rust-axum/package.json](examples/rust-axum/package.json)
- [rust/bundle/Cargo.toml](rust/bundle/Cargo.toml)
- [rust/bundle/main.rs](rust/bundle/main.rs)
- [rust/perspective-client/Cargo.toml](rust/perspective-client/Cargo.toml)
- [rust/perspective-js/Cargo.toml](rust/perspective-js/Cargo.toml)
- [rust/perspective-js/package.json](rust/perspective-js/package.json)
- [rust/perspective-python/Cargo.toml](rust/perspective-python/Cargo.toml)
- [rust/perspective-python/package.json](rust/perspective-python/package.json)
- [rust/perspective-python/perspective/__init__.py](rust/perspective-python/perspective/__init__.py)
- [rust/perspective-python/pyproject.toml](rust/perspective-python/pyproject.toml)
- [rust/perspective-server/Cargo.toml](rust/perspective-server/Cargo.toml)
- [rust/perspective-server/src/ffi.rs](rust/perspective-server/src/ffi.rs)
- [rust/perspective-server/src/lib.rs](rust/perspective-server/src/lib.rs)
- [rust/perspective-server/src/local_session.rs](rust/perspective-server/src/local_session.rs)
- [rust/perspective-viewer/Cargo.toml](rust/perspective-viewer/Cargo.toml)
- [rust/perspective-viewer/src/rust/config/viewer_config.rs](rust/perspective-viewer/src/rust/config/viewer_config.rs)
- [rust/perspective/Cargo.toml](rust/perspective/Cargo.toml)

</details>



The Rust Layer serves as the technical bridge between the high-performance C++ data engine and the target distribution environments (WebAssembly for browsers and native extensions for Python). It provides safe, type-safe abstractions over the C++ core and implements the core UI components using the Yew framework.

For details on the underlying engine, see [Core C++ Engine](#5). For the distribution-specific logic, see [JavaScript and WebAssembly Bindings](#7.1) and [Python Bindings](#7.2).

## Crate Architecture

The Rust codebase is organized as a workspace containing several specialized crates that build a layered API.

```mermaid
graph TD
    subgraph "Interface Layer"
        JS["perspective-js<br/>(WASM Bindings)"]
        PY["perspective-python<br/>(PyO3 Bindings)"]
        TOP["perspective<br/>(High-level Rust API)"]
    end

    subgraph "UI Layer"
        VIEWER["perspective-viewer<br/>(Yew UI & Custom Element)"]
    end

    subgraph "Service Layer"
        SERVER["perspective-server<br/>(C++ FFI & Session Mgmt)"]
    end

    subgraph "Core Layer"
        CLIENT["perspective-client<br/>(Types & Protobuf)"]
    end

    VIEWER --> CLIENT
    VIEWER --> JS
    JS --> CLIENT
    PY --> SERVER
    PY --> CLIENT
    SERVER --> CLIENT
    TOP --> SERVER
    TOP --> CLIENT
    
    subgraph "External"
        CPP["C++ Core Engine"]
    end
    
    SERVER -.-> CPP
```

**Sources:** [rust/perspective-client/Cargo.toml:13-102](), [rust/perspective-server/Cargo.toml:13-71](), [rust/perspective-viewer/Cargo.toml:13-180](), [rust/perspective-js/Cargo.toml:13-110](), [rust/perspective-python/Cargo.toml:13-89](), [rust/perspective/Cargo.toml:13-54]()

For a deep dive into crate dependencies and build orchestration, see [Crate Architecture](#6.1).

## perspective-client

The `perspective-client` crate is the "leaf" dependency of the Rust stack. It defines the universal data structures, the Protobuf-based wire protocol, and the client-side logic for interacting with a Perspective session.

- **Type Safety**: Defines the core API contracts and data models used across all bindings.
- **Serialization**: Uses `prost` [rust/perspective-client/Cargo.toml:90-93]() for Protobuf and `serde` [rust/perspective-client/Cargo.toml:83-83]() for JSON/Arrow metadata. It also supports `ts-rs` [rust/perspective-client/Cargo.toml:95-102]() for generating TypeScript definitions.
- **Memory Management**: Optionally integrates `talc` [rust/perspective-client/Cargo.toml:86-86]() via the `talc-allocator` feature [rust/perspective-client/Cargo.toml:52-54]() for enhanced runtime metrics.

For details on the client implementation and serialization, see [perspective-client](#6.2).

## perspective-server

The `perspective-server` crate hosts the C++ engine. It manages the lifecycle of engine objects and provides the FFI layer to manipulate them from Rust.

- **FFI**: Wraps the C++ core using `link-cplusplus` [rust/perspective-server/Cargo.toml:55-55]() and custom FFI bindings [rust/perspective-server/src/ffi.rs]().
- **Session Management**: Implements the `LocalSession` [rust/perspective-server/src/local_session.rs]() for in-process data manipulation.
- **Build System**: The `build.rs` [rust/perspective-server/Cargo.toml:23-23]() coordinates the C++ build, utilizing `cmake` [rust/perspective-server/Cargo.toml:42-42]() and `protobuf-src` [rust/perspective-server/Cargo.toml:45-45]().

For details on C++ integration and session hosting, see [perspective-server](#6.3).

## perspective-viewer Implementation

The `perspective-viewer` crate is a large-scale WebAssembly application built with the **Yew** framework [rust/perspective-viewer/Cargo.toml:118-118](). It provides the `<perspective-viewer>` Custom Element.

- **UI Components**: Implements the settings panel, column selectors, and status bars as reactive Yew components.
- **Async Handling**: Uses `async-lock` [rust/perspective-viewer/Cargo.toml:55-55]() for thread-safe rendering and `wasm-bindgen-futures` [rust/perspective-viewer/Cargo.toml:115-115]() for bridge async Rust to the JS event loop.
- **Web Bindings**: Heavily utilizes `web-sys` [rust/perspective-viewer/Cargo.toml:121-180]() to interact with Browser APIs like `ShadowRoot` [rust/perspective-viewer/Cargo.toml:174-176](), `IntersectionObserver`, and `Clipboard` [rust/perspective-viewer/Cargo.toml:128-128]().

For details on the UI architecture and rendering pipeline, see [perspective-viewer Implementation](#6.4).

## Cross-Language Support

The Rust layer is the primary vehicle for delivering Perspective to other ecosystems:

| Crate | Target Ecosystem | Primary Technology |
|-------|------------------|-------------------|
| `perspective-js` | JavaScript/TypeScript | `wasm-bindgen` [rust/perspective-js/Cargo.toml:96-98]() |
| `perspective-python` | Python/Data Science | `pyo3` [rust/perspective-python/Cargo.toml:72-76]() |
| `perspective` | Rust (Native) | `axum` [rust/perspective/Cargo.toml:43-43]() & `tokio` [rust/perspective/Cargo.toml:48-48]() |

### Binding Integration Diagram

```mermaid
graph LR
    subgraph "Python_Environment"
        PY_MOD["perspective-python<br/>(extension-module)"]
        PY_BIND["pyo3::Python"]
        PY_MOD --> PY_BIND
    end

    subgraph "Browser_Environment"
        JS_WASM["perspective-js<br/>(cdylib)"]
        W_BIND["wasm_bindgen"]
        JS_WASM --> W_BIND
    end

    PY_BIND --> SERVER["perspective-server"]
    W_BIND --> CLIENT["perspective-client"]
    SERVER --> CPP["libpsp.a / libpsp.so"]
```

**Sources:** [rust/perspective-python/Cargo.toml:50-52](), [rust/perspective-js/Cargo.toml:30-31](), [rust/perspective-js/package.json:1-35](), [rust/perspective-python/pyproject.toml:47-50]()

For information on how these bindings are surfaced to end-users, see [Language Bindings](#7).

---

