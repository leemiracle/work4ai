<!-- source: DeepWiki mcp.deepwiki.com · repo Canner/WrenAI · page 3 Python Bindings and WASM SDK · fetched 2026-11-19 -->

# Python Bindings and WASM SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/wren-core-py/CHANGELOG.md](core/wren-core-py/CHANGELOG.md)
- [core/wren-core-py/pyproject.toml](core/wren-core-py/pyproject.toml)
- [core/wren-core-py/uv.lock](core/wren-core-py/uv.lock)
- [core/wren-core-wasm/CHANGELOG.md](core/wren-core-wasm/CHANGELOG.md)
- [core/wren-core-wasm/package.json](core/wren-core-wasm/package.json)

</details>



This page provides an overview of the cross-language interfaces for the WrenAI semantic engine. These interfaces allow the Rust-based `wren-core` engine to be utilized in diverse environments, bridging the gap between high-performance semantic query planning and external application runtimes like Python AI agent frameworks and browser-native TypeScript/JavaScript applications.

The two primary SDKs covered are:
1. **wren-core-py**: Python bindings built with PyO3 and Maturin [core/wren-core-py/pyproject.toml:35-44]().
2. **wren-core-wasm**: A WebAssembly SDK bringing DataFusion and the Wren semantic layer to the browser [core/wren-core-wasm/package.json:2-4]().

### Cross-Language Architecture

The following diagram associates natural language concepts with the underlying code entities that implement cross-language bridging from `wren-core`.

**Bridge Architecture: Rust to Language Runtimes**

```mermaid
graph TD
    subgraph "RustSpace[wren-core]"
        Core["wren_semantic_core"]
        Base["wren_core_base"]
    end

    subgraph "PythonSpace[wren-core-py]"
        PyO3["PyO3_Maturin"]
        PySession["PySessionContext"]
    end

    subgraph "BrowserSpace[wren-core-wasm]"
        WasmPack["wasm_pack_bindgen"]
        WrenEngine["WrenEngine_TS"]
    end

    Core --> PyO3
    Base --> PyO3
    PyO3 --> PySession
    
    Core --> WasmPack
    WasmPack --> WrenEngine
```
Sources: [core/wren-core-py/pyproject.toml:35-44](), [core/wren-core-wasm/package.json:19-22]()

---

## wren-core-py: Python Bindings

`wren-core-py` provides Python bindings for the Wren Engine semantic layer [core/wren-core-py/pyproject.toml:2-4](). It enables Python applications to load MDL manifests, transform SQL queries according to semantic rules, and manage session execution contexts.

The bindings are packaged using Maturin and PyO3 [core/wren-core-py/pyproject.toml:35-44](), integrating cleanly with Python packaging standards while maintaining direct memory access to the underlying Rust structures. Recent performance enhancements include releasing the Python Global Interpreter Lock (GIL) during blocking Tokio tasks and sharing a single Tokio runtime across session contexts [core/wren-core-py/CHANGELOG.md:36-37]().

For detailed documentation on `PySessionContext` methods, initialization patterns, remote function registration, and `CoreError` bridging, see **[wren-core-py: Python Bindings](#3.1)**.

Sources: [core/wren-core-py/pyproject.toml:1-44](), [core/wren-core-py/CHANGELOG.md:34-38]()

---

## wren-core-wasm: Browser WebAssembly SDK

`wren-core-wasm` is a browser-native semantic SQL engine powered by Apache DataFusion compiled to WebAssembly [core/wren-core-wasm/package.json:2-4](). It allows developers to execute SQL and semantic queries directly inside client-side applications or static web browsers without requiring an active backend database connection server.

The SDK supports zero-server execution, dataset registration across multiple formats (JSON, Parquet, CSV), inline vs. URL mode via HTTP range requests, and comprehensive multidimensional analytics through `cubeQuery()` and `listCubes()`. It is published on npm as `@wrenai/wren-core-wasm` [core/wren-core-wasm/package.json:2]().

For details on the `WrenEngine` API, initialization, data registration, and examples, see **[wren-core-wasm: Browser WebAssembly SDK](#3.2)**.

Sources: [core/wren-core-wasm/package.json:1-55](), [core/wren-core-wasm/CHANGELOG.md:1-28]()

---

## Interface Comparison

The following table highlights the primary differences between the Python bindings and the WebAssembly browser SDK:

| Feature | wren-core-py (Python) | wren-core-wasm (WASM) |
| :--- | :--- | :--- |
| **Primary Use Case** | AI Agents (LangChain / Pydantic AI) | Browser Dashboards / Static Sites |
| **Execution Engine** | Remote Warehouses & Local Data | Local Client-Side DataFusion |
| **Data Sources** | Cloud Warehouses & Local Files | Parquet, CSV, JSON, HTTP Range |
| **Binding Technology** | PyO3 / Maturin [core/wren-core-py/pyproject.toml:44]() | wasm-pack / wasm-bindgen [core/wren-core-wasm/package.json:19]() |
| **Distribution** | PyPI Wheels [core/wren-core-py/pyproject.toml:2-4]() | npm package [core/wren-core-wasm/package.json:2]() |

**Code Entity Space: SDK Entry Points**

```mermaid
graph LR
    subgraph "PythonSDK[wren_core]"
        PC["Class:SessionContext"]
        RP["Method:register_parquet"]
        LM["Method:load_mdl"]
        TS["Method:transform_sql"]
    end

    subgraph "WASMSDK[wren_core_wasm]"
        WE["Class:WrenEngine"]
        WI["Method:init"]
        WLM["Method:loadMDL"]
        WQ["Method:query"]
        CQ["Method:cubeQuery"]
    end

    PC -- "interop_via" --> Arrow["Arrow_IPC_Stream"]
    WE -- "interop_via" --> Arrow
```
Sources: [core/wren-core-py/pyproject.toml:35-44](), [core/wren-core-wasm/package.json:19-22]()

---

