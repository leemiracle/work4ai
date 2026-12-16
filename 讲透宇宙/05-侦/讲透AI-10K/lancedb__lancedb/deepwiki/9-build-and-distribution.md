<!-- source: DeepWiki mcp.deepwiki.com · repo lancedb/lancedb · page 9 Build and Distribution · fetched 2026-11-19 -->

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nodejs.yml](.github/workflows/nodejs.yml)
- [.github/workflows/npm-publish.yml](.github/workflows/npm-publish.yml)
- [.github/workflows/pypi-publish.yml](.github/workflows/pypi-publish.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [java/pom.xml](java/pom.xml)
- [nodejs/package-lock.json](nodejs/package-lock.json)
- [python/Cargo.toml](python/Cargo.toml)
- [python/pyproject.toml](python/pyproject.toml)

</details>



This document describes the complete build, packaging, and distribution system for LanceDB across all supported platforms and languages. LanceDB maintains a complex multi-language architecture where Python and Node.js bindings wrap a shared Rust core, requiring coordinated builds and synchronized versioning across multiple package managers and platforms.

For information about the multi-language FFI architecture, see [Multi-Language Design](#2.1). For details on individual language SDK implementations, see [Language Bindings](#3).

## Build System Architecture

LanceDB uses a Cargo workspace-based build system that produces native packages for three language ecosystems: Rust (via crates.io), Python (via PyPI), and Node.js (via NPM).

### Workspace Structure

The workspace manages the relationship between the core Rust library and the language-specific FFI crates.

```mermaid
graph TB
    ROOT["Cargo workspace root<br/>(Cargo.toml)"]
    RUST["rust/lancedb/Cargo.toml<br/>Core Rust crate"]
    PYTHON["python/Cargo.toml<br/>lancedb-python<br/>(Part of workspace)"]
    NODEJS["nodejs/Cargo.toml<br/>NAPI bindings<br/>(Part of workspace)"]
    
    LANCE["lance-* crates<br/>(v11.0.0-beta.13)"]
    
    ROOT -->|"members"| RUST
    ROOT -->|"members"| NODEJS
    ROOT -->|"members"| PYTHON
    
    RUST --> LANCE
    PYTHON --> RUST
    NODEJS --> RUST
    
    style ROOT stroke-dasharray: 5 5
```

**Sources:** [Cargo.toml:1-3](), [python/Cargo.toml:1-2](), [python/Cargo.toml:21](), [nodejs/package-lock.json:2-3]()

The workspace defines shared dependencies and configurations:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `edition` | "2024" | Rust edition for all crates [Cargo.toml:6]() |
| `rust-version` | "1.91.0" | Minimum Rust version [Cargo.toml:13]() |
| `resolver` | "2" | Cargo feature resolver version [Cargo.toml:3]() |

Key workspace features:
- **Shared dependencies**: Arrow (v58.0.0), DataFusion (v54.0.0), and `lance-*` crates (v11.0.0-beta.13) use workspace versions [Cargo.toml:16-50]().
- **Profile inheritance**: `[profile.ci]` used across all CI builds to optimize binary size and cache reuse [Cargo.toml:70-82]().

### Dependency Management

Language bindings depend on the core `lancedb` crate and specialized FFI libraries.

```mermaid
graph TB
    subgraph "Language Binding Crates"
        PY_CRATE["python/Cargo.toml<br/>lancedb-python"]
        NODE_CRATE["nodejs/Cargo.toml<br/>@lancedb/lancedb"]
    end
    
    subgraph "Core Dependencies"
        LANCEDB["lancedb (Core)<br/>rust/lancedb"]
        LANCE_CORE["lance-core"]
        LANCE_NS["lance-namespace"]
    end
    
    subgraph "FFI Frameworks"
        PYO3["pyo3<br/>abi3-py310"]
        NAPI["@napi-rs/cli"]
    end
    
    PY_CRATE --> LANCEDB
    PY_CRATE --> PYO3
    NODE_CRATE --> LANCEDB
    NODE_CRATE --> NAPI
    LANCEDB --> LANCE_CORE
    LANCEDB --> LANCE_NS
```

**Sources:** [python/Cargo.toml:21-29](), [Cargo.toml:16-25](), [nodejs/package-lock.json:30]()

## Python Package Distribution

Python wheels are built using `maturin`, which handles `pyo3` compilation and metadata generation. The package `lancedb` contains a native extension named `_lancedb`.

### Build System: Maturin
The Python build is configured in `python/pyproject.toml` and `python/Cargo.toml`.
- **Module Name**: `lancedb._lancedb` [python/pyproject.toml:103]()
- **Python Source**: Located in `python` directory [python/pyproject.toml:102]()
- **Build Backend**: `maturin>=1.4` [python/pyproject.toml:106-107]()

### Compatibility and Standards
- **Python Version**: Requires `python >= 3.10` [python/pyproject.toml:19]().
- **ABI**: Uses PyO3's `abi3-py310` feature for stable ABI compatibility [python/Cargo.toml:29]().
- **Dependencies**: Includes `pyarrow>=16`, `numpy>=1.24.0`, and `pydantic>=1.10` [python/pyproject.toml:5-14]().

For details, see [Python Package Distribution](#9.2).

## Node.js Package Distribution

Node.js native addons are built using `napi-rs`, producing platform-specific `.node` binaries.

### NAPI-RS Configuration
- **Binary Name**: `@lancedb/lancedb` [nodejs/package-lock.json:2]()
- **Targets**: Supports multiple platforms including `aarch64-apple-darwin`, `x86_64-unknown-linux-gnu`, and `x86_64-pc-windows-msvc` [.github/workflows/npm-publish.yml:40-123]().
- **Node Version**: Requires `node >= 18` [nodejs/package-lock.json:51]().

### Package Structure
The Node.js distribution uses a main package (`@lancedb/lancedb`) and optional dependencies for specific runtimes.
- **Package Name**: `@lancedb/lancedb` [nodejs/package-lock.json:8]()
- **Peer Dependencies**: Requires `apache-arrow` between v15.0.0 and v18.1.0 [nodejs/package-lock.json:59]().

For details, see [Node.js Package Distribution](#9.3).

## Platform-Specific Packaging

LanceDB maintains a multi-platform build matrix to ensure performance across diverse environments.

| Platform | Target Triple | Architecture |
|----------|---------------|--------------|
| macOS | `aarch64-apple-darwin` | Apple Silicon [.github/workflows/npm-publish.yml:40]() |
| Linux | `x86_64-unknown-linux-gnu` | Intel/AMD Glibc [.github/workflows/npm-publish.yml:77]() |
| Linux (musl) | `x86_64-unknown-linux-musl` | Alpine/Static [.github/workflows/npm-publish.yml:91]() |
| Windows | `x86_64-pc-windows-msvc` | Intel/AMD MSVC [.github/workflows/npm-publish.yml:53]() |

For details, see [Platform-Specific Packaging](#9.4).

## Version Management System

LanceDB synchronizes version numbers across Rust, Python, Node.js, and Java.

### Synchronization
- **Rust/Python**: Version `0.38.0-beta.0` [python/Cargo.toml:3]().
- **Java**: Parent POM version `0.38.0-beta.0` [java/pom.xml:9]().
- **Node.js**: Version `0.38.0-beta.0` [nodejs/package-lock.json:9]().

For details, see [Version Management](#9.6).

## CI/CD Workflows

GitHub Actions automate the build, test, and release pipeline.

- **Rust Workflow**: Lints, dependency checks (`cargo-deny`), and cross-platform testing [ .github/workflows/rust.yml:1-210]().
- **Python Workflow**: Ruff formatting, pyright type checking, and wheel building for Linux, Mac, and Windows [.github/workflows/python.yml:1-231]().
- **Node.js Workflow**: NAPI-RS build and testing across Node 18/20 [.github/workflows/nodejs.yml:1-212]().
- **Publishing**: Automated publishing to PyPI [.github/workflows/pypi-publish.yml:1-197]() and NPM [.github/workflows/npm-publish.yml:1-167]().

For details, see [CI/CD Workflows](#9.5).

**Sources:** [Cargo.toml:1-82](), [python/Cargo.toml:1-52](), [python/pyproject.toml:1-146](), [java/pom.xml:1-174](), [nodejs/package-lock.json:1-66](), [.github/workflows/npm-publish.yml:1-125]()

---

