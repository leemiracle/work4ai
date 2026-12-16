<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 3 Language Bindings · fetched 2026-11-19 -->

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.toml](.bumpversion.toml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/Cargo.toml](nodejs/Cargo.toml)
- [nodejs/npm/darwin-arm64/package.json](nodejs/npm/darwin-arm64/package.json)
- [nodejs/npm/linux-arm64-gnu/package.json](nodejs/npm/linux-arm64-gnu/package.json)
- [nodejs/npm/linux-x64-gnu/package.json](nodejs/npm/linux-x64-gnu/package.json)
- [nodejs/npm/win32-arm64-msvc/package.json](nodejs/npm/win32-arm64-msvc/package.json)
- [nodejs/npm/win32-x64-msvc/package.json](nodejs/npm/win32-x64-msvc/package.json)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [nodejs/package.json](nodejs/package.json)
- [python/Cargo.toml](python/Cargo.toml)
- [rust/lancedb/Cargo.toml](rust/lancedb/Cargo.toml)

</details>



## Overview

LanceDB implements a single Rust core library at [rust/lancedb/]() and exposes it to Python, Node.js, and Java through Foreign Function Interface (FFI) bindings. This architecture provides:

- **Single source of truth**: Core logic resides in Rust, preventing implementation divergence.
- **Native performance**: Critical paths execute in compiled Rust code with zero-copy data access.
- **Idiomatic APIs**: Each language wraps the Rust core with language-specific patterns and conventions.
- **Unified versioning**: Coordinated releases across SDKs ensure compatibility.

This page provides an overview of the binding architecture, FFI technologies, and cross-language patterns. For implementation details, see:
- [Python SDK](#3.1) — PyO3 FFI layer and Maturin build system.
- [Node.js SDK](#3.2) — NAPI-RS integration and platform packages.
- [Java SDK](#3.3) — JNI bindings and Maven integration.

## Binding Architecture

**Hub-and-Spoke Design**

```mermaid
graph TB
    subgraph LanguageSDKs["Language SDKs"]
        PySDK["lancedb-python<br/>Python package<br/>python/"]
        JSSDK["@lancedb/lancedb<br/>Node.js package<br/>nodejs/"]
        JavaSDK["lancedb-parent<br/>Maven artifact<br/>java/"]
    end
    
    subgraph FFILayers["FFI Binding Layers"]
        PyO3["PyO3 FFI<br/>_lancedb module<br/>python/src/"]
        NAPI["NAPI-RS FFI<br/>*.node binaries<br/>nodejs/src/"]
        JNI["JNI<br/>lancedb-jni<br/>java/lancedb-core/"]
    end
    
    subgraph RustCore["Rust Core Library"]
        CoreCrate["lancedb crate<br/>rust/lancedb/"]
        CoreAPI["Connection<br/>Database<br/>Table<br/>Query"]
    end
    
    subgraph DataLayer["Data Layer"]
        Arrow["Arrow C ABI<br/>Zero-copy interchange"]
        Lance["Lance Format<br/>lance crate"]
    end
    
    PySDK --> PyO3
    JSSDK --> NAPI
    JavaSDK --> JNI
    
    PyO3 --> CoreCrate
    NAPI --> CoreCrate
    JNI --> CoreCrate
    
    CoreCrate --> CoreAPI
    CoreCrate --> Lance
    
    PyO3 --> Arrow
    NAPI --> Arrow
    JNI --> Arrow
    CoreCrate --> Arrow
```

The three binding layers share the same Rust implementation but use different FFI technologies appropriate for their ecosystems. All data exchange occurs through Apache Arrow's C Data Interface for zero-copy performance.

**Sources:** [rust/lancedb/Cargo.toml:1-212](), [python/Cargo.toml:1-52](), [nodejs/package.json:1-112](), [java/pom.xml:1-200]()

## FFI Technologies

Each binding uses a mature FFI framework suited to its language ecosystem:

| Language | FFI Framework | Module Type | Build Tool |
|----------|---------------|-------------|------------|
| Python | PyO3 | C extension (cdylib) | Maturin |
| Node.js | NAPI-RS | Native addon (.node) | NAPI-RS CLI |
| Java | JNI | Shared library | Maven |

### Technology Comparison

**PyO3** ([python/Cargo.toml:29-34]()):
- Automatic type conversions between Rust and Python types.
- Python object lifetime management.
- Stable ABI support (`abi3-py310`) via Maturin.
- Procedural macros for ergonomic binding definitions.

**NAPI-RS** ([nodejs/package.json:23-34](), [nodejs/Cargo.toml:26-31]()):
- N-API bindings providing ABI stability across Node.js versions.
- Automatic Promise generation from Rust async functions.
- TypeScript type generation from Rust signatures.
- Cross-platform compilation targets via `napi-rs/cli`.

**JNI** ([java/pom.xml:81-85]()):
- Standard Java Native Interface for C/C++/Rust interop.
- Maven lifecycle integration for build automation.
- Native libraries embedded in JAR with platform detection.
- Manual memory management between Java and Rust heaps using `arrow-c-data`.

**Sources:** [python/Cargo.toml:29-34](), [nodejs/package.json:23-34](), [nodejs/Cargo.toml:26-31](), [java/pom.xml:81-85]()

## Data Interchange via Arrow C ABI

All language bindings use Apache Arrow's C Data Interface for zero-copy data exchange between Rust and host languages. This avoids expensive serialization and enables direct buffer sharing.

```mermaid
graph LR
    subgraph "Python Process"
        PyArrow["PyArrow<br/>RecordBatch"]
        PyO3Layer["PyO3 FFI<br/>_lancedb"]
    end
    
    subgraph "Arrow C ABI"
        ArrowArray["FFI_ArrowArray"]
        ArrowSchema["FFI_ArrowSchema"]
    end
    
    subgraph "Rust Process"
        ArrowRS["arrow-rs<br/>RecordBatch"]
        LanceDB["lancedb::Table"]
    end
    
    PyArrow -->|"export_to_c"| PyO3Layer
    PyO3Layer --> ArrowArray
    PyO3Layer --> ArrowSchema
    ArrowArray -->|"from_ffi"| ArrowRS
    ArrowSchema -->|"from_ffi"| ArrowRS
    ArrowRS --> LanceDB
    
    LanceDB --> ArrowRS
    ArrowRS -->|"to_ffi"| ArrowArray
    ArrowRS -->|"to_ffi"| ArrowSchema
    ArrowArray --> PyO3Layer
    ArrowSchema --> PyO3Layer
    PyO3Layer -->|"import_from_c"| PyArrow
```

### Arrow FFI Flow

All bindings follow the same data interchange pattern using Arrow C Data Interface:

1. **Export**: Host language converts data to `FFI_ArrowArray` and `FFI_ArrowSchema` structs.
2. **Transfer**: Raw pointers passed across FFI boundary (zero-copy).
3. **Import**: Rust reconstructs `arrow-rs` types from C structs.
4. **Process**: Rust core operates on native Arrow types.
5. **Return**: Reverse flow to return results to host language.

**Sources:** [rust/lancedb/Cargo.toml:15-22](), [python/Cargo.toml:18](), [nodejs/Cargo.toml:17-21](), [java/pom.xml:81-85]()

## Feature Parity and Configuration

The Rust core defines optional features that bindings can selectively enable based on target platform and use case requirements.

### Core Rust Features

Defined at [rust/lancedb/Cargo.toml:119-175]():

| Feature | Purpose |
|---------|---------|
| `aws` | AWS S3 and DynamoDB support. |
| `gcs` | Google Cloud Storage support. |
| `azure` | Azure Blob Storage support. |
| `remote` | LanceDB Cloud HTTP client (via `reqwest`). |
| `openai` | OpenAI embedding integration. |
| `polars` | Polars DataFrame support. |

**Sources:** [rust/lancedb/Cargo.toml:119-175]()

## Cross-Language Version Coordination

LanceDB maintains synchronized versions across all SDKs using `bumpversion` configuration. The root configuration at [.bumpversion.toml:1-89]() updates multiple files simultaneously.

```mermaid
graph TD
    BumpVersion[".bumpversion.toml<br/>Version: 0.38.0-beta.0"]
    
    RustCargo["rust/lancedb/Cargo.toml<br/>version = 0.38.0-beta.0"]
    NodeCargo["nodejs/Cargo.toml<br/>version = 0.38.0-beta.0"]
    NodePkg["nodejs/package.json<br/>version: 0.38.0-beta.0"]
    NodeBinPkgs["nodejs/npm/*/package.json<br/>glob pattern"]
    JavaPOM["java/pom.xml<br/>version: 0.38.0-beta.0"]
    
    BumpVersion -->|"[[tool.bumpversion.files]]"| RustCargo
    BumpVersion -->|"[[tool.bumpversion.files]]"| NodeCargo
    BumpVersion -->|"[[tool.bumpversion.files]]"| NodePkg
    BumpVersion -->|"glob pattern"| NodeBinPkgs
    BumpVersion -->|"pre_commit_hooks<br/>mvn versions:set"| JavaPOM
```

### Version File Updates

The root bumpversion updates Rust and Node.js at [.bumpversion.toml:55-83]():
```toml
[[tool.bumpversion.files]]
filename = "nodejs/package.json"
replace = "\"version\": \"{new_version}\","

[[tool.bumpversion.files]]
filename = "rust/lancedb/Cargo.toml"
replace = "\nversion = \"{new_version}\""
```

### Maven Version Updates

Java versions are updated via a Maven command in the pre-commit hooks at [.bumpversion.toml:30-49]():
```bash
NEW_VERSION="${BVHOOK_NEW_MAJOR}.${BVHOOK_NEW_MINOR}.${BVHOOK_NEW_PATCH}"
cd java && mvn versions:set -DnewVersion=$NEW_VERSION && mvn versions:commit
```

**Sources:** [.bumpversion.toml:1-89](), [nodejs/package.json:14](), [rust/lancedb/Cargo.toml:3](), [java/pom.xml:9]()

## Platform Support Matrix

All bindings target multiple platform combinations to ensure consistent deployment options. Node.js specifically uses a platform-package pattern.

| Platform | Architecture | Node.js Specific Package |
|----------|-------------|-------------------------|
| macOS | arm64 | `@lancedb/lancedb-darwin-arm64` |
| Linux (glibc) | x86_64 | `@lancedb/lancedb-linux-x64-gnu` |
| Linux (glibc) | arm64 | `@lancedb/lancedb-linux-arm64-gnu` |
| Windows | x86_64 | `@lancedb/lancedb-win32-x64-msvc` |

**Sources:** [nodejs/package.json:23-33](), [nodejs/npm/darwin-arm64/package.json:1-16](), [nodejs/npm/linux-x64-gnu/package.json:1-17](), [nodejs/npm/win32-x64-msvc/package.json:1-16]()

---

