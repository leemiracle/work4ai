<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · page 5 Language Bindings · fetched 2026-11-25 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty-js/ts/errors.ts](crates/monty-js/ts/errors.ts)
- [crates/monty-js/ts/shared.ts](crates/monty-js/ts/shared.ts)
- [crates/monty-python/python/pydantic_monty/__init__.py](crates/monty-python/python/pydantic_monty/__init__.py)
- [crates/monty-python/src/exceptions.rs](crates/monty-python/src/exceptions.rs)
- [crates/monty-python/src/lib.rs](crates/monty-python/src/lib.rs)
- [docs/api/python/remote.md](docs/api/python/remote.md)

</details>



This page provides a high-level overview of the multi-language interfaces offered by Monty, a sandboxed Python interpreter written in Rust. Monty supports three primary language bindings: **Python** via PyO3 [crates/monty-python/src/lib.rs:3-10](), **JavaScript/TypeScript** via NAPI-RS and WASM [crates/monty-js/ts/shared.ts:1-3](), and a **command-line interface (CLI)** tool. 

A critical architectural feature of the language bindings is **crash isolation**. Because a sandboxed interpreter can never be fully proof against memory-related aborts from adversarial code, the Python and JavaScript bindings drive the interpreter in dedicated worker subprocesses via the `monty-pool` crate [crates/monty-python/src/lib.rs:5-10]().

For detailed API references, see the following child pages:
- [Python API](#5.1) — Full interface of the `pydantic-monty` Python package, including `Monty`, `AsyncMonty`, sessions, and snapshots [crates/monty-python/src/lib.rs:8-48]().
- [JavaScript API](#5.2) — Full interface of the `@pydantic/monty` package with Node.js, browser worker, and WASM support [crates/monty-js/ts/shared.ts:1-68]().
- [CLI Tool](#5.3) — Usage of the `monty` command-line interface for interactive execution, scripts, and type-checking.
- [MontyObject Public API](#5.4) — Shared boundary object model including `MontyGraph`, `MontyNode`, and object bridge serialization [crates/monty-python/src/lib.rs:90-107]().

---

## Architecture Overview

All language bindings encapsulate the core Rust interpreter and provide host-specific mechanisms for pool management, session lifecycles, iterative execution, and resource limit enforcement [crates/monty-python/src/lib.rs:8-26](), [crates/monty-js/ts/shared.ts:1-39]().

### Binding Flow and Entity Mapping

The following diagram bridges natural language concepts to the specific code entities used across the binding crates:

```mermaid
graph TB
    subgraph "Host_Environment"
        PY_APP["PythonApp"]
        JS_APP["NodeOrBrowserApp"]
    end
    
    subgraph "Binding_Crates"
        PY_BIND["crates/monty-python"]
        JS_BIND["crates/monty-js"]
    end
    
    subgraph "Pool_Management_Entities"
        PY_POOL["PyMonty / PyAsyncMonty"]
        JS_POOL["MontyClass"]
        POOL_CORE["monty_pool::Pool"]
    end
    
    subgraph "Session_Entities"
        PY_SESS["PyMontySession"]
        JS_SESS["MontySession"]
        WORKER["monty-runtime worker binary"]
    end
    
    PY_APP --> PY_BIND
    JS_APP --> JS_BIND
    
    PY_BIND --> PY_POOL
    JS_BIND --> JS_POOL
    
    PY_POOL --> POOL_CORE
    JS_POOL --> POOL_CORE
    
    PY_POOL --> PY_SESS
    JS_POOL --> JS_SESS
    
    PY_SESS -- "IPC Protocol" --> WORKER
    JS_SESS -- "IPC Protocol" --> WORKER
```
*Figure 1: Binding architecture mapping host applications to Rust pool and session primitives.*

Sources: [crates/monty-python/src/lib.rs:5-36](), [crates/monty-python/src/pool.rs:1-47](), [crates/monty-js/ts/shared.ts:1-39]()

---

## 5.1 Python API

The `pydantic-monty` package exposes both synchronous (`Monty`) and asynchronous (`AsyncMonty`, `AsyncMontyRemote`) interfaces through PyO3 [crates/monty-python/src/lib.rs:8-11](). Execution is managed via session objects (`MontySession`, `AsyncMontySession`) that maintain state across code feeds while isolating errors and managing suspension points.

For complete documentation on configuration limits, snapshots, and exception handling, see [Python API](#5.1).

Sources: [crates/monty-python/src/lib.rs:8-48](), [crates/monty-python/python/pydantic_monty/__init__.py:1-47]()

---

## 5.2 JavaScript API

The `@pydantic/monty` package provides a TypeScript-first interface for Node.js, browser web workers, and WebAssembly (WASM) targets [crates/monty-js/ts/shared.ts:1-68](). It implements equivalent worker pool and session constructs to handle code evaluation, mounts, and custom error types matching the Python exception hierarchy [crates/monty-js/ts/errors.ts:1-12]().

### Value Conversion Flow

```mermaid
graph LR
    subgraph "JavaScript_Space"
        JS_VAL["JSObjectsOrPrimitives"]
        JS_FUNC["JSFunctions"]
    end

    subgraph "Binding_Logic"
        CONV["ValueConversionLayer"]
        SESS["MontySession.feedRun"]
    end

    subgraph "Sandbox_Space"
        M_OBJ["MontyNode"]
        M_VAL["InterpreterValue"]
    end

    JS_VAL --> CONV
    JS_FUNC --> SESS
    CONV --> M_OBJ
    M_OBJ --> M_VAL
    M_VAL --> M_OBJ
    M_OBJ --> CONV
    CONV --> JS_VAL
```
*Figure 2: JavaScript-to-sandbox marshaling via `MontyNode` boundary conversions.*

For complete documentation on building, testing, and target environments, see [JavaScript API](#5.2).

Sources: [crates/monty-js/ts/shared.ts:1-68](), [crates/monty-js/ts/errors.ts:1-22]()

---

## 5.3 CLI Tool

The `monty` command-line tool is a standalone binary providing direct terminal access to the sandbox interpreter. It supports interactive REPL sessions, strict resource-limited script execution, and static type-checking workflows without requiring an external host language driver.

For configuration options and command switches, see [CLI Tool](#5.3).

Sources: [crates/monty-python/src/lib.rs:168-168]()

---

## 5.4 MontyObject Public API

Boundary data exchange relies on a unified object model (`MontyGraph` and `MontyNode`) [crates/monty-python/src/lib.rs:90-107](). This layer handles serialization (via postcard), object bridging, file handle delegation (`MontyFileHandle`), and read-only proxies for class instances (`MontyClassProxy`, `MontyClassTypeProxy`, `MontyStdTypeProxy`) when crossing between host and sandbox environments [crates/monty-python/src/lib.rs:90-107]().

For detailed structural reference and serialization rules, see [MontyObject Public API](#5.4).

Sources: [crates/monty-python/src/lib.rs:90-107]()

---

