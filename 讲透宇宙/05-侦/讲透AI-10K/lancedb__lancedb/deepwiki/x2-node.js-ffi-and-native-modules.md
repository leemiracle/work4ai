<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · extra page Node.js FFI and Native Modules · fetched 2026-11-19 -->

# Node.js FFI and Native Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-arm64-musl/package.json](nodejs/npm/linux-arm64-musl/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/linux-x64-musl/package.json](nodejs/npm/linux-x64-musl/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package.json](nodejs/package.json)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



## Purpose and Scope

This document explains the Foreign Function Interface (FFI) layer and native module architecture that connects the Node.js/TypeScript SDK to the Rust core implementation. It covers the N-API binding system, native addon compilation process, platform-specific binary packaging, and the build infrastructure that produces distributable Node.js packages.

For information about the higher-level Node.js API design and Arrow data handling, see [Node.js Arrow Data Handling](3.2.2). For the Rust core components that these bindings expose, see [Rust Core Components](2.2).

## FFI Architecture Overview

The Node.js bindings use N-API (Node API) through the `napi-rs` framework to create native addons that interface with the Rust core. This provides a stable ABI across Node.js versions and enables efficient data transfer between the V8 engine and Rust.

### N-API Bridge Layer

The following diagram illustrates the data flow and component relationships between the JavaScript runtime and the Rust implementation.

```mermaid
graph TB
    subgraph "Node.js Runtime"
        JS["JavaScript/TypeScript Code<br/>lancedb/connection.ts"]
        NAPI_JS["napi-rs JS Stubs<br/>native.js"]
        NODE_ADDON["Native Addon<br/>lancedb.node"]
    end
    
    subgraph "napi-rs Framework"
        NAPI_MACRO["#[napi] Macros<br/>napi-derive"]
        NAPI_RT["NAPI Runtime<br/>Type Conversion"]
        NAPI_ASYNC["Async Runtime<br/>Tokio Integration"]
    end
    
    subgraph "Rust Implementation"
        NODEJS_CRATE["lancedb-nodejs crate<br/>nodejs/Cargo.toml"]
        CORE["lancedb crate<br/>rust/lancedb/Cargo.toml"]
        ARROW_FFI["Arrow IPC/FFI<br/>arrow-ipc"]
    end
    
    JS -->|"Calls"| NAPI_JS
    NAPI_JS -->|"Loads"| NODE_ADDON
    NODE_ADDON -->|"Exposes"| NAPI_MACRO
    NAPI_MACRO -->|"Binds"| NAPI_RT
    NAPI_RT -->|"Invokes"| NODEJS_CRATE
    NAPI_ASYNC -->|"Polls"| NODEJS_CRATE
    NODEJS_CRATE -->|"Wraps"| CORE
    NODEJS_CRATE -->|"Serializes"| ARROW_FFI
```

**Sources:** [nodejs/Cargo.toml:24-31](), [nodejs/package.json:23-34](), [nodejs/package.json:76-79]()

## Native Module Structure

### Cargo Configuration

The Node.js bindings are defined in the `lancedb-nodejs` Rust crate, configured as a `cdylib` to produce the shared library required by Node.js.

**Sources:** [nodejs/Cargo.toml:1-13]()

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `crate-type` | `["cdylib"]` | Produces a dynamic library (`.node` file) |
| `napi` version | `3.8.3` | N-API binding framework |
| `napi` features | `["napi9", "async", "chrono_date", "serde-json"]` | Support for N-API v9, Promise-based async, and serialization |
| `napi-build` | `2.3.1` | Build-time script for generating N-API headers |

**Sources:** [nodejs/Cargo.toml:12-34](), [nodejs/Cargo.toml:43-44]()

### Native Dependencies

The `lancedb-nodejs` crate relies on specific native library configurations to ensure compatibility across environments, such as static linking for `lzma-sys` to avoid runtime dynamic linking issues common in DataFusion integrations.

**Sources:** [nodejs/Cargo.toml:35-36](), [nodejs/Cargo.toml:39-41]()

### Feature Flags

The `lancedb-nodejs` crate exposes features that correspond to the underlying `lancedb` core capabilities, such as cloud storage backends and remote client support.

**Sources:** [nodejs/Cargo.toml:46-49]()

| Feature | Enables |
|---------|---------|
| `default` | `remote`, `aws`, `gcs`, `azure`, `dynamodb`, `oss`, `huggingface`, `goosefs`, `metrics-otel` |
| `remote` | Enables the `RemoteDatabase` client via `lancedb/remote` |
| `fp16kernels` | Accelerated kernels for half-precision float operations |

## Native Entity Mapping

The following diagram bridges the JavaScript API names to their corresponding Rust N-API implementation entities and the underlying Rust Core components.

```mermaid
graph LR
    subgraph "JavaScript (@lancedb/lancedb)"
        JS_CONN["class Connection"]
        JS_CREATE["createTable()"]
        JS_SESS["class Session"]
    end

    subgraph "Rust N-API (lancedb-nodejs)"
        R_CONN["struct Connection"]
        R_CREATE["fn create_table()"]
        R_SESS["struct Session"]
        R_OPTS["struct ConnectionOptions"]
    end

    subgraph "Rust Core (lancedb)"
        C_CONN["trait Connection"]
        C_DB["trait Database"]
        C_SESS["struct Session"]
    end

    JS_CONN -.->|"Binds to"| R_CONN
    JS_SESS -.->|"Binds to"| R_SESS
    JS_CREATE -.->|"Invokes"| R_CREATE
    
    R_CONN -->|"Wraps"| C_CONN
    R_SESS -->|"Wraps"| C_SESS
    R_CREATE -->|"Calls"| C_DB
    R_OPTS -->|"Configures"| C_CONN
```

**Sources:** [nodejs/Cargo.toml:24-26](), [rust/lancedb/Cargo.toml:1-5](), [nodejs/package.json:16-21]()

## Platform-Specific Packaging

LanceDB uses a distribution model where the main `@lancedb/lancedb` package acts as a wrapper that lazily loads platform-specific native binaries. The supported targets are defined in the `napi` configuration of the primary `package.json`.

**Sources:** [nodejs/package.json:23-34]()

### Multi-Platform Binary Distribution

Native binaries are compiled for various OS/CPU combinations and published as separate NPM packages. These packages include the `.node` binary and metadata specifying the target environment.

| Package Name | OS | CPU | LibC | Binary File |
|--------------|----|-----|------|-------------|
| `@lancedb/lancedb-darwin-arm64` | `darwin` | `arm64` | - | `lancedb.darwin-arm64.node` |
| `@lancedb/lancedb-linux-x64-gnu` | `linux` | `x64` | `glibc` | `lancedb.linux-x64-gnu.node` |
| `@lancedb/lancedb-linux-x64-musl` | `linux` | `x64` | `musl` | `lancedb.linux-x64-musl.node` |
| `@lancedb/lancedb-win32-x64-msvc` | `win32` | `x64` | - | `lancedb.win32-x64-msvc.node` |
| `@lancedb/lancedb-win32-arm64-msvc` | `win32` | `arm64` | - | `lancedb.win32-arm64-msvc.node` |

**Sources:** [nodejs/npm/darwin-arm64/package.json:1-16](), [nodejs/npm/linux-x64-gnu/package.json:1-17](), [nodejs/npm/linux-x64-musl/package.json:1-17](), [nodejs/npm/win32-x64-msvc/package.json:1-16](), [nodejs/npm/win32-arm64-msvc/package.json:1-22]()

## Build System and Compilation

The build process involves `napi-rs` CLI tools that orchestrate the Rust compilation and the generation of TypeScript definitions.

### Compilation Workflow

The build scripts in `package.json` define the workflow for producing both debug and release artifacts:

1. **Native Build**: `napi build` compiles the Rust code into a platform-specific `.node` binary and generates `native.d.ts` and `native.js` stubs. [nodejs/package.json:77-79]()
2. **TypeScript Compilation**: `tsc -b` compiles the TypeScript wrapper code. [nodejs/package.json:80-82]()
3. **Artifact Preparation**: The `postbuild` and `posttsc` scripts organize the binaries and type definitions into the `dist/` folder for distribution. [nodejs/package.json:78-83]()
4. **Universal Packaging**: `napi universalize` is used to create universal binaries where applicable. [nodejs/package.json:92]()

**Sources:** [nodejs/package.json:75-94]()

### Version Synchronization

Versions are synchronized across the workspace using `bumpversion`. This ensures that `nodejs/package.json`, the platform-specific packages in `nodejs/npm/*/package.json`, and the Rust `Cargo.toml` files all share the same version string.

**Sources:** [.bumpversion.toml:55-84]()

---

