<!-- source: DeepWiki mcp.deepwiki.com · repo perspective-dev/perspective · page 10 Build and CI/CD · fetched 2026-11-19 -->

# Build and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cargo/config.toml](.cargo/config.toml)
- [.cargo/release.toml](.cargo/release.toml)
- [.github/actions/install-deps/action.yaml](.github/actions/install-deps/action.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [docs/deploy.mjs](docs/deploy.mjs)
- [rust/perspective-js/src/rust/typed_array.rs](rust/perspective-js/src/rust/typed_array.rs)
- [rust/perspective-js/test/js/duckdb/typed_arrays.spec.js](rust/perspective-js/test/js/duckdb/typed_arrays.spec.js)
- [rust/perspective-js/test/js/leaks.spec.js](rust/perspective-js/test/js/leaks.spec.js)
- [rust/perspective-js/test/js/pivot_nulls.spec.js](rust/perspective-js/test/js/pivot_nulls.spec.js)
- [rust/perspective-server/build.rs](rust/perspective-server/build.rs)
- [rust/perspective-server/clean.mjs](rust/perspective-server/clean.mjs)
- [rust/perspective-server/cmake/modules/FindProtoc.cmake](rust/perspective-server/cmake/modules/FindProtoc.cmake)
- [rust/perspective-server/cpp/perspective/CMakeLists.txt](rust/perspective-server/cpp/perspective/CMakeLists.txt)
- [rust/perspective-viewer/test/js/stability/export.spec.ts](rust/perspective-viewer/test/js/stability/export.spec.ts)
- [tools/scripts/install_emsdk.mjs](tools/scripts/install_emsdk.mjs)
- [tools/scripts/lint_headers.mjs](tools/scripts/lint_headers.mjs)
- [tools/scripts/publish.mjs](tools/scripts/publish.mjs)
- [tools/scripts/setup.mjs](tools/scripts/setup.mjs)
- [tools/scripts/sh_perspective.mjs](tools/scripts/sh_perspective.mjs)

</details>



This page documents the build system architecture and continuous integration/deployment pipeline for the Perspective monorepo. It covers the multi-stage build process that compiles C++ to WebAssembly, packages Python wheels, builds Rust crates, and coordinates testing across all target platforms and languages.

For detailed information about the monorepo structure and workspace organization, see [Monorepo Organization](#4). For language-specific build details, see [JavaScript Build Path](#10.3), [Python Build Path](#10.4), and [Rust Layer](#6).

---

## Build System Architecture

The build system orchestrates compilation across multiple languages (C++, Rust, JavaScript/TypeScript, Python) and targets multiple platforms (Linux, macOS, Windows) and architectures (x86_64, aarch64, wasm32).

### Build Orchestration Flow

```mermaid
graph TB
    Root["package.json<br/>Root Workspace"]
    Scripts["tools/scripts/<br/>Build Scripts"]
    
    subgraph "Build Entry Points"
        BuildCmd["pnpm run build"]
        TestCmd["pnpm run test"]
        BenchCmd["pnpm run bench"]
    end
    
    subgraph "Build Script Layer"
        BuildMJS["build.mjs"]
        TestMJS["test.mjs"]
        BenchMJS["bench.mjs"]
    end
    
    subgraph "Language-Specific Builds"
        JSBuild["JavaScript/WASM Build<br/>rust/perspective-js/build.rs<br/>Emscripten + wasm-pack"]
        PyBuild["Python Build<br/>rust/perspective-python/build.rs<br/>PyO3 + maturin"]
        RustBuild["Rust Build<br/>cargo build<br/>Native compilation"]
        CPPBuild["C++ Build<br/>cmake::Config<br/>CMakeLists.txt"]
    end
    
    subgraph "Artifact Generation"
        WASMModule["perspective-server.wasm<br/>perspective-server.js"]
        NPMPkgs["NPM Packages<br/>@perspective-dev/*"]
        PyWheels["Python Wheels<br/>*.whl files"]
        RustCrates["Rust Crates<br/>*.crate files"]
    end
    
    Root --> BuildCmd
    Root --> TestCmd
    Root --> BenchCmd
    
    BuildCmd --> BuildMJS
    TestCmd --> TestMJS
    BenchCmd --> BenchMJS
    
    BuildMJS --> Scripts
    Scripts --> JSBuild
    Scripts --> PyBuild
    Scripts --> RustBuild
    
    JSBuild --> CPPBuild
    PyBuild --> CPPBuild
    RustBuild --> CPPBuild
    
    JSBuild --> WASMModule
    JSBuild --> NPMPkgs
    PyBuild --> PyWheels
    RustBuild --> RustCrates
```

**Sources:** `package.json` [package.json:71-90](), `tools/scripts/build.mjs`

### Build Configuration

The root `package.json` defines key toolchain versions and workspace configuration:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `emscripten` | `4.0.9` | WebAssembly compiler version |
| `llvm` | `17.0.6` | C++ toolchain version |
| `pyodide` | `0.29.3` | Python-in-browser runtime version |
| `engines.node` | `>=16 <23` | Supported Node.js versions |
| `workspaces` | 16 packages | pnpm workspace members |

**Sources:** `package.json` [package.json:16-39]()

---

## CI/CD Pipeline Architecture

The GitHub Actions workflow [`.github/workflows/build.yaml`]() defines a multi-stage pipeline that builds, tests, and publishes artifacts for all supported platforms. For details, see [CI/CD Pipeline](#10.1).

### CI/CD Job Dependency Graph

```mermaid
graph TB
    Trigger["Trigger Events<br/>push, pull_request, workflow_dispatch"]
    
    subgraph "Stage 1: Lint and Metadata"
        Lint["lint_and_docs<br/>ubuntu-22.04<br/>Python 3.11, Node 22"]
    end
    
    subgraph "Stage 2: Build Artifacts"
        BuildJS["build_js<br/>ubuntu-22.04<br/>WASM + NPM packages"]
        BuildPy["build_python<br/>Matrix: 4 platforms<br/>manylinux/macOS/Windows"]
        BuildRust["build_and_test_rust<br/>ubuntu + windows<br/>Native Rust builds"]
        BuildPyodide["build_emscripten_wheel<br/>ubuntu-22.04<br/>Pyodide wheel"]
    end
    
    subgraph "Stage 3: Testing"
        TestJS["test_js<br/>Playwright tests"]
        TestPy["test_python<br/>pytest on all platforms"]
        TestPyodide["test_emscripten_wheel<br/>Pyodide tests"]
        TestJupyter["build_and_test_jupyterlab<br/>JupyterLab extension"]
        TestPySDist["test_python_sdist<br/>Source distribution tests"]
    end
    
    subgraph "Stage 4: Benchmarking"
        BenchJS["benchmark_js<br/>JavaScript benchmarks"]
        BenchPy["benchmark_python<br/>Python benchmarks"]
    end
    
    subgraph "Stage 5: Publishing"
        Publish["publish<br/>GitHub Release<br/>PyPI + npm"]
    end
    
    Trigger --> Lint
    
    Lint --> BuildJS
    Lint --> BuildPy
    Lint --> BuildRust
    Lint --> BuildPyodide
    
    BuildJS --> TestJS
    BuildPy --> TestPy
    BuildPyodide --> TestPyodide
    BuildJS --> TestJupyter
    BuildPy --> TestJupyter
    BuildRust --> TestJupyter
    
    TestJupyter --> TestPySDist
    BuildRust --> TestPySDist
    
    BuildJS --> BenchJS
    BuildPy --> BenchPy
    BuildJS --> BenchPy
    
    TestJS --> Publish
    TestPy --> Publish
    TestPyodide --> Publish
    TestJupyter --> Publish
    TestPySDist --> Publish
    BenchJS --> Publish
    BenchPy --> Publish
    BuildRust --> Publish
    Lint --> Publish
```

**Sources:** `.github/workflows/build.yaml` [.github/workflows/build.yaml:67-112](), [.github/workflows/build.yaml:131-175](), [.github/workflows/build.yaml:194-221]()

### CI/CD Job Matrix

The pipeline uses build matrices to target multiple platforms and architectures. For details, see [Multi-Platform Builds](#10.2).

| Job | OS | Architectures | Container | Purpose |
|-----|----|--------------|-----------| --------|
| `build_python` | ubuntu-22.04, ubuntu-22.04-arm, macos-14, windows-2025 | x86_64, aarch64 | manylinux_2_28 | Build native Python wheels |
| `build_js` | ubuntu-22.04 | x86_64 | - | Build WASM + NPM packages |
| `build_and_test_rust` | ubuntu-22.04, windows-2025 | x86_64 | - | Build and test Rust crates |

**Sources:** `.github/workflows/build.yaml` [.github/workflows/build.yaml:132-142](), [.github/workflows/build.yaml:194-210]()

---

## Dependency Installation

The reusable action [`.github/actions/install-deps/action.yaml`]() handles dependency installation across different build configurations. For details, see [Toolchain Setup](#10.5).

### Dependency Installation Flow

```mermaid
graph TB
    Start["install-deps Action"]
    
    subgraph "Cache Layer"
        EmsdkCache["Emscripten Cache<br/>.emsdk/"]
        PipCache["Python pip Cache<br/>~/.cache/pip"]
        CargoCache["Cargo Cache<br/>~/.cargo/"]
    end
    
    subgraph "System Dependencies"
        CMake["CMake 3.29.6<br/>actions-setup-cmake"]
        PNPM["pnpm 9<br/>pnpm/action-setup"]
        Python["Python matrix-version<br/>actions/setup-python"]
        Node["Node.js matrix-version<br/>actions/setup-node"]
        Rust["Rust toolchain<br/>dtolnay/rust-toolchain"]
    end
    
    subgraph "Language-Specific Setup"
        JSSetup["JavaScript Setup<br/>pnpm install<br/>playwright install"]
        PySetup["Python Setup<br/>pip install -r requirements.txt"]
        RustSetup["Rust Setup<br/>targets: wasm32-unknown-unknown"]
    end
    
    subgraph "Platform Adjustments"
        MacOS["macOS Fixes<br/>MACOSX_DEPLOYMENT_TARGET"]
        Windows["Windows Fixes<br/>MSVC env + Ninja"]
        Manylinux["manylinux Setup<br/>/opt/python/cp311-cp311/bin"]
    end
    
    Start --> EmsdkCache
    Start --> PipCache
    Start --> CargoCache
    
    Start --> CMake
    Start --> PNPM
    Start --> Python
    Start --> Node
    Start --> Rust
    
    PNPM --> JSSetup
    Python --> PySetup
    Rust --> RustSetup
    
    Start --> MacOS
    Start --> Windows
    Start --> Manylinux
```

**Sources:** `.github/actions/install-deps/action.yaml` [.github/actions/install-deps/action.yaml:60-228]()

### Cache Strategy

The CI/CD pipeline uses three primary cache layers:

1.  **Emscripten Cache** (`emsdk-cache`): Stores Emscripten SDK and toolchain sysroots.
    -   Key: `${{ runner.os }}-emsdk-${{ inputs.emsdk_cache }}-${{ hashFiles('package.json') }}`
    -   Path: `.emsdk/` [ .github/actions/install-deps/action.yaml:103-112]()

2.  **Pip Cache** (`pip`): Stores Python packages, specifically for manylinux environments.
    -   Key: `${{ runner.os }}-pip-${{ hashFiles('rust/perspective-python/requirements.txt') }}`
    -   Path: `~/.cache/pip` [.github/actions/install-deps/action.yaml:115-123]()

3.  **Cargo Cache** (`cargo`): Stores Rust registry and git databases.
    -   Key: `${{ runner.os }}-cargo-${{ hashFiles('**/Cargo.lock') }}`
    -   Path: `~/.cargo/` [.github/actions/install-deps/action.yaml:124-136]()

**Sources:** `.github/actions/install-deps/action.yaml` [.github/actions/install-deps/action.yaml:103-136]()

---

## JavaScript/WASM Build Path

The JavaScript build compiles C++ to WebAssembly using Emscripten and packages the result as NPM modules. For details, see [JavaScript Build Path](#10.3).

### WASM Compilation Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        CPPSrc["C++ Source<br/>rust/perspective-server/cpp/"]
        RustSrc["Rust Bindings<br/>rust/perspective-js/src/"]
    end
    
    subgraph "Build System"
        BuildRS["rust/perspective-js/build.rs<br/>calls perspective-server build"]
        CMake["CMakeLists.txt<br/>Emscripten toolchain"]
        Emscripten["emcc 4.0.9<br/>-O3 -fwasm-exceptions"]
    end
    
    subgraph "Compilation Output"
        WASM["perspective-server.wasm"]
        JSGlue["perspective-server.js<br/>Module loader"]
    end
    
    subgraph "Packaging"
        WasmPack["wasm-pack build<br/>wasm-bindgen"]
        NPM["@perspective-dev/client<br/>@perspective-dev/viewer"]
    end
    
    CPPSrc --> CMake
    RustSrc --> BuildRS
    BuildRS --> CMake
    CMake --> Emscripten
    
    Emscripten --> WASM
    Emscripten --> JSGlue
    
    WASM --> WasmPack
    JSGlue --> WasmPack
    WasmPack --> NPM
```

**Sources:** `.github/workflows/build.yaml` [.github/workflows/build.yaml:170-175](), `rust/perspective-server/build.rs` [rust/perspective-server/build.rs:88-95]()

### Emscripten and CMake Configuration

The Rust crate `perspective-server` contains the logic for invoking CMake to build the C++ engine.

-   `cmake_build()`: Configures the CMake build with definitions like `PSP_WASM_BUILD`, `PSP_PYTHON_BUILD`, and `PSP_WASM_EXCEPTIONS` [rust/perspective-server/build.rs:35-137]().
-   `link_cmake_static_archives()`: Walks the build output to link static libraries (`.a` or `.lib`) into the Rust binary [rust/perspective-server/build.rs:160-183]().

**Sources:** `rust/perspective-server/build.rs` [rust/perspective-server/build.rs:20-183]()

---

## Python Build Path

The Python build compiles C++ and Rust to native extensions using PyO3 and maturin, producing platform-specific wheels. For details, see [Python Build Path](#10.4).

### PyO3 Build Configuration

The Rust build script [`rust/perspective-server/build.rs`]() configures CMake for Python builds:

-   `PSP_PYTHON_BUILD=1`: Enable Python-specific compilation [rust/perspective-server/build.rs:99]().
-   `CMAKE_POSITION_INDEPENDENT_CODE=ON`: Required for shared libraries [rust/perspective-server/build.rs:98]().
-   `PSP_ARCH`: Target architecture (x86_64/aarch64) used to select macOS toolchain files [rust/perspective-server/build.rs:71-86]().

**Sources:** `rust/perspective-server/build.rs` [rust/perspective-server/build.rs:65-101]()

---

## Toolchain Requirements

### Core Toolchain Versions

| Tool | Version | Purpose |
|------|---------|---------|
| CMake | 3.29.6 | C++ build system |
| Emscripten | 4.0.9 | WebAssembly compiler |
| Rust | - | Rust compiler (managed via toolchain file) |
| Protoc | 33.2 | Protobuf compiler |

**Sources:** `.github/actions/install-deps/action.yaml` [.github/actions/install-deps/action.yaml:77-80](), `rust/perspective-server/cmake/modules/FindProtoc.cmake` [rust/perspective-server/cmake/modules/FindProtoc.cmake:1]()

### macOS Cross-Compilation

Cross-compiling between x86_64 and aarch64 on macOS requires specific toolchain files defined in `rust/perspective-server/build.rs`:

-   `darwin-x86_64.cmake`: Intel architecture.
-   `darwin-arm64.cmake`: Apple Silicon.

These are selected based on the `PSP_ARCH` environment variable [rust/perspective-server/build.rs:71-86]().

**Sources:** `rust/perspective-server/build.rs` [rust/perspective-server/build.rs:65-86]()

---

This page documents the build and CI/CD systems. For details on specific build paths, see [JavaScript Build Path](#10.3) and [Python Build Path](#10.4).

---

