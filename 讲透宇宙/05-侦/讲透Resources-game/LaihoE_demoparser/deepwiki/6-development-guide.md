<!-- source: DeepWiki mcp.deepwiki.com · repo LaihoE/demoparser · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [README.md](README.md)
- [src/node/readme.md](src/node/readme.md)
- [src/parser/README.md](src/parser/README.md)
- [src/python/Cargo.toml](src/python/Cargo.toml)
- [src/python/README.md](src/python/README.md)
- [src/python/pyproject.toml](src/python/pyproject.toml)

</details>



This guide provides instructions for developers contributing to demoparser2, covering development environment setup, build processes, testing procedures, and the CI/CD pipeline. It focuses on the multi-language build system that produces Python wheels, Node.js packages, and WebAssembly bindings from a single Rust codebase.

For API usage documentation, see [Python API](#4.1) and [Node.js API](#4.2). For testing methodology, see [Testing and Validation](#5).

## Development Environment Setup

The demoparser2 project requires several tools and dependencies for development across multiple language targets.

### Core Dependencies

The build system requires these essential components:

| Tool | Purpose | Required For |
|------|---------|--------------|
| Rust toolchain (stable) | Core parser compilation | All targets |
| Protocol Buffers compiler (`protoc`) | CS2 protobuf generation | All targets |
| Python 3.8+ | Python binding development | Python target |
| Node.js/Yarn | Node.js binding development | Node.js target |
| Maturin | Python wheel building | Python target |

### Development Environment Diagram

```mermaid
graph TB
    subgraph "Development Dependencies"
        RUST["Rust Toolchain<br/>(stable)"]
        PROTOC["Protocol Compiler<br/>(protoc)"]
        PYTHON["Python 3.8+<br/>(development)"]
        NODEJS["Node.js/Yarn<br/>(development)"]
        MATURIN["Maturin<br/>(Python wheel builder)"]
    end
    
    subgraph "Core Crates"
        PARSER["parser crate<br/>src/parser/"]
        CSGOPROTO["csgoproto crate<br/>src/csgoproto/"]
    end
    
    subgraph "Language Bindings"
        PYBINDING["Python Binding<br/>src/python/"]
        NODEBINDING["Node.js Binding<br/>src/node/"]
        WASMBINDING["WASM Binding<br/>src/wasm/"]
    end
    
    subgraph "Build Outputs"
        WHEELS["Python Wheels<br/>.whl files"]
        NPMPACKAGE["NPM Package<br/>.tgz files"]
        WASMPACKAGE["WASM Package<br/>.wasm files"]
    end
    
    RUST --> PARSER
    PROTOC --> CSGOPROTO
    PARSER --> PYBINDING
    PARSER --> NODEBINDING
    PARSER --> WASMBINDING
    CSGOPROTO --> PYBINDING
    CSGOPROTO --> NODEBINDING
    CSGOPROTO --> WASMBINDING
    
    PYTHON --> MATURIN
    MATURIN --> PYBINDING
    PYBINDING --> WHEELS
    
    NODEJS --> NODEBINDING
    NODEBINDING --> NPMPACKAGE
    
    RUST --> WASMBINDING
    WASMBINDING --> WASMPACKAGE
```

Sources: [src/python/Cargo.toml:13-27](), [.github/workflows/ci.yml:26-27](), [.github/workflows/deploy.yml:30-31]()

### Local Development Setup

For Rust core development, the parser can be built and tested independently:

```bash
cd src/parser
cargo build --release
cargo test --release
```

For Python binding development:

```bash
cd src/python
python3 -m venv .venv
source .venv/bin/activate
pip install maturin
maturin develop --release
```

For Node.js binding development:

```bash
cd src/node
yarn build
```

Sources: [src/parser/README.md:1-8](), [src/python/README.md:1-6](), [src/node/readme.md:1-4]()

## Build System Architecture

The demoparser2 build system uses a multi-stage approach to produce artifacts for different target platforms and languages.

### Build Dependency Flow

```mermaid
graph LR
    subgraph "Source Generation"
        PROTOFILES["CS2 Protocol Files<br/>.proto definitions"]
        PROTOC_STEP["protoc compilation"]
        RUSTPROTOS["Generated Rust Code<br/>csgoproto crate"]
    end
    
    subgraph "Core Compilation"
        PARSERRUSTCODE["Parser Rust Code<br/>src/parser/"]
        CARGOBUILD["cargo build"]
        STATICLIB["Static Library<br/>libparser.a"]
    end
    
    subgraph "Python Target"
        PYBINDINGCODE["Python Binding Code<br/>src/python/"]
        MATURINBUILD["maturin build"]
        PYTHONWHEEL["Python Wheel<br/>.whl file"]
    end
    
    subgraph "Node.js Target"
        NODEBINDINGCODE["Node.js Binding Code<br/>src/node/"]
        NAPIBUILD["napi build"]
        NODEPACKAGE["Node Package<br/>.tgz file"]
    end
    
    PROTOFILES --> PROTOC_STEP
    PROTOC_STEP --> RUSTPROTOS
    
    RUSTPROTOS --> PARSERRUSTCODE
    PARSERRUSTCODE --> CARGOBUILD
    CARGOBUILD --> STATICLIB
    
    STATICLIB --> PYBINDINGCODE
    PYBINDINGCODE --> MATURINBUILD
    MATURINBUILD --> PYTHONWHEEL
    
    STATICLIB --> NODEBINDINGCODE
    NODEBINDINGCODE --> NAPIBUILD
    NAPIBUILD --> NODEPACKAGE
```

Sources: [src/python/Cargo.toml:23-27](), [src/python/pyproject.toml:1-3]()

### Cargo Configuration

The Python binding uses specific Cargo configuration for PyO3 integration:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `crate-type` | `["cdylib"]` | Dynamic library for Python |
| `pyo3` version | `0.22` | Python extension support |
| `polars` version | `0.41.2` | DataFrame output format |
| `parser` dependency | Local path | Core parsing logic |
| `csgoproto` dependency | Local path | Protocol definitions |

Sources: [src/python/Cargo.toml:7-27]()

## Testing Framework

The testing system validates functionality across multiple Python versions and target architectures using a matrix-based approach.

### Testing Matrix Configuration

```mermaid
graph TB
    subgraph "Test Triggers"
        PR["Pull Request Target<br/>to main branch"]
        TAGPUSH["Version Tag Push<br/>v[0-9]+.[0-9]+.[0-9]+"]
    end
    
    subgraph "Test Matrix"
        RUST_TEST["Rust Parser Tests<br/>Ubuntu latest"]
        PY_MATRIX["Python Matrix Tests<br/>Ubuntu latest"]
    end
    
    subgraph "Python Test Matrix"
        PY38["Python 3.8"]
        PY39["Python 3.9"] 
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
        PY313["Python 3.13"]
    end
    
    subgraph "Test Types"
        SIGNATURE["Signature Tests<br/>MyPy validation"]
        STUBTEST["Stub Tests<br/>Type checking"]
        E2E["End-to-End Tests<br/>Demo parsing validation"]
    end
    
    PR --> RUST_TEST
    PR --> PY_MATRIX
    
    PY_MATRIX --> PY38
    PY_MATRIX --> PY39
    PY_MATRIX --> PY310
    PY_MATRIX --> PY311
    PY_MATRIX --> PY312
    PY_MATRIX --> PY313
    
    PY38 --> SIGNATURE
    PY38 --> STUBTEST
    PY38 --> E2E
    
    PY39 --> SIGNATURE
    PY39 --> STUBTEST
    PY39 --> E2E
```

Sources: [.github/workflows/ci.yml:32-37](), [.github/workflows/ci.yml:63-72]()

### Test Execution Pipeline

The CI system executes tests through these stages:

1. **Rust Core Tests**: Validates core parser functionality
2. **Python Binding Tests**: Tests Python-specific integration
3. **Signature Validation**: Ensures type safety with MyPy
4. **Stub Testing**: Validates Python stub files

The test commands executed for Python bindings:

```bash
maturin develop
python3 tests/signature_tests.py
python3 -m mypy.stubtest demoparser2 --allowlist tests/mypy-stubtest-allowlist.txt
```

Sources: [.github/workflows/ci.yml:68-72]()

## CI/CD Pipeline

The continuous integration and deployment pipeline handles multi-platform builds and automated releases to package repositories.

### Multi-Platform Build Matrix

```mermaid
graph TB
    subgraph "Trigger Conditions"
        VERSIONTAG["Version Tag<br/>v[0-9]+.[0-9]+.[0-9]+"]
    end
    
    subgraph "Platform Matrix"
        WINDOWS["Windows Latest<br/>windows-latest"]
        LINUX["Ubuntu Latest<br/>ubuntu-latest"]
        MACOS["macOS Latest<br/>macos-latest"]
    end
    
    subgraph "Architecture Matrix"
        X86["x86 (32-bit)"]
        X64["x64 (64-bit)"]
        AARCH64["aarch64 (ARM64)"]
    end
    
    subgraph "Python Version Matrix"
        PY38_DEPLOY["Python 3.8"]
        PY39_DEPLOY["Python 3.9"]
        PY310_DEPLOY["Python 3.10"]
        PY311_DEPLOY["Python 3.11"]
        PY312_DEPLOY["Python 3.12"]
        PY313_DEPLOY["Python 3.13"]
    end
    
    subgraph "Build Outputs"
        PYPI_PUBLISH["PyPI Publication<br/>Python wheels"]
        NPM_PUBLISH["NPM Publication<br/>Node.js packages"]
    end
    
    VERSIONTAG --> WINDOWS
    VERSIONTAG --> LINUX
    VERSIONTAG --> MACOS
    
    WINDOWS --> X86
    WINDOWS --> X64
    LINUX --> X64
    LINUX --> AARCH64
    MACOS --> X64
    MACOS --> AARCH64
    
    X86 --> PY38_DEPLOY
    X64 --> PY38_DEPLOY
    AARCH64 --> PY38_DEPLOY
    
    PY38_DEPLOY --> PYPI_PUBLISH
    PY39_DEPLOY --> PYPI_PUBLISH
    PY310_DEPLOY --> PYPI_PUBLISH
    PY311_DEPLOY --> PYPI_PUBLISH
    PY312_DEPLOY --> PYPI_PUBLISH
    PY313_DEPLOY --> PYPI_PUBLISH
    
    PYPI_PUBLISH --> NPM_PUBLISH
```

Sources: [.github/workflows/deploy.yml:13-18](), [.github/workflows/deploy.yml:48-53](), [.github/workflows/deploy.yml:92-97]()

### Platform-Specific Build Configuration

Each platform requires specific dependency installation:

| Platform | Protoc Installation | Cross-compilation |
|----------|-------------------|-------------------|
| Windows | `arduino/setup-protoc@v3` | Native compilation |
| Linux x86_64 | Manual protoc download | CentOS-based containers |
| Linux aarch64 | `apt-get install protobuf-compiler` | Debian-based containers |
| macOS | `brew install protobuf` | Native compilation |

The deployment uses `maturin-action` with platform-specific arguments:

- Windows: `--target ${{ matrix.target }} -i ${{ matrix.python-version }}`
- Linux: `--no-default-features --target ${{ matrix.target }}`
- macOS: `--target ${{ matrix.target }} -i ${{ matrix.python-version }}`

Sources: [.github/workflows/deploy.yml:73-89](), [.github/workflows/deploy.yml:110-112]()

### Release Process

The automated release process triggers on version tags matching the pattern `v[0-9]+.[0-9]+.[0-9]+`. The pipeline:

1. **Build Matrix Execution**: Builds for all platform/Python version combinations
2. **Wheel Generation**: Creates platform-specific Python wheels using Maturin
3. **PyPI Publication**: Uploads wheels to PyPI with skip-existing flag
4. **NPM Publication**: Publishes Node.js packages to NPM registry

Authentication uses:
- `MATURIN_PYPI_TOKEN` secret for PyPI publication
- `id-token: write` permission for trusted publishing

Sources: [.github/workflows/deploy.yml:4-6](), [.github/workflows/deploy.yml:8-10](), [.github/workflows/deploy.yml:42]()

---

