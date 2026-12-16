<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/ltp · page 5 Building and Package Distribution · fetched 2026-11-19 -->

# Building and Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ltp-core-publish.yml](.github/workflows/ltp-core-publish.yml)
- [.github/workflows/ltp-extension-publish.yml](.github/workflows/ltp-extension-publish.yml)
- [.github/workflows/ltp-publish.yml](.github/workflows/ltp-publish.yml)
- [.ruff.toml](.ruff.toml)
- [python/core/ltp_core/datamodules/components/conllu.py](python/core/ltp_core/datamodules/components/conllu.py)
- [python/core/pyproject.toml](python/core/pyproject.toml)
- [python/extension/Cargo.toml](python/extension/Cargo.toml)
- [python/extension/pyproject.toml](python/extension/pyproject.toml)
- [python/interface/examples/server.py](python/interface/examples/server.py)
- [python/interface/pyproject.toml](python/interface/pyproject.toml)
- [rust/ltp/Cargo.toml](rust/ltp/Cargo.toml)

</details>



This document explains how the Language Technology Platform (LTP) is built, packaged, and distributed. It covers the build process for both Rust and Python components, package creation, and distribution mechanisms.

## Package Structure Overview

LTP consists of multiple packages that work together to provide Chinese natural language processing capabilities. Understanding this structure is essential for the build and distribution process.

```mermaid
graph TD
    subgraph "Package Structure"
        rustltp["rust/ltp (Rust crate)"]
        extension["python/extension (Rust->Python bindings)"]
        core["python/core (Neural models)"]
        interface["python/interface (User API)"]
    end

    rustltp --> extension
    extension --> interface
    core --> interface
```

Sources: [rust/ltp/Cargo.toml:1-73](), [python/extension/Cargo.toml:1-39](), [python/extension/pyproject.toml:1-52]()

## Rust Package Building

The core of LTP is implemented in Rust, which provides high-performance implementations of various NLP algorithms.

### Main Rust Crate

The `rust/ltp` crate is the foundation of the system, implementing core algorithms such as perceptron models for word segmentation, part-of-speech tagging, and named entity recognition.

```mermaid
graph LR
    subgraph "rust/ltp Package"
        main["Main Library"]
        features["Feature Flags"]
        examples["Examples"]
    end
    
    features -->|Enables| main
    main --> examples
    
    subgraph "Feature Flags"
        chartype["char-type"]
        crosschar["cross-char"]
        nearchar["near-char-type"]
        parallel["parallel (rayon)"]
        serialization["serialization (serde)"]
    end
```

Build the Rust crate using Cargo:

```
cd rust/ltp
cargo build --release
```

To build with specific features:

```
cargo build --release --features "parallel serialization"
```

Sources: [rust/ltp/Cargo.toml:1-73]()

## Python Package Building

LTP provides Python packages for ease of use and integration with the Python ecosystem. There are three main Python packages:

1. `ltp_extension`: Rust bindings to Python
2. `ltp_core`: Neural model implementations
3. `ltp`: Main user interface 

### Python Extension Package

The extension package provides Python bindings for the Rust implementation using PyO3, enabling Python code to call high-performance Rust functions.

```mermaid
graph TD
    subgraph "Extension Building Process"
        cargo["Cargo.toml"]
        pyproject["pyproject.toml"]
        maturin["Maturin Build Tool"]
        wheels["Platform-specific Wheels"]
        sdist["Source Distribution"]
    end
    
    cargo --> maturin
    pyproject --> maturin
    maturin --> wheels
    maturin --> sdist
```

Build the extension package using Maturin:

```
cd python/extension
pip install maturin
maturin build --release
```

This creates platform-specific wheels in the `target/wheels` directory.

Sources: [python/extension/Cargo.toml:1-39](), [python/extension/pyproject.toml:1-52](), [.github/workflows/ltp-extension-publish.yml:1-154]()

### Python Core Package

The core package implements neural models for NLP tasks using PyTorch and Transformers.

Build the core package using standard Python build tools:

```
cd python/core
pip wheel --no-deps -w dist .
```

Sources: [python/core/pyproject.toml:1-75](), [.github/workflows/ltp-core-publish.yml:1-45]()

### Python Interface Package

The interface package provides a unified API for users to access both the Rust and neural implementations.

Build the interface package:

```
cd python/interface
pip wheel --no-deps -w dist .
```

Sources: [python/interface/pyproject.toml:1-75](), [.github/workflows/ltp-publish.yml:1-47]()

## Cross-Platform Compilation

LTP supports multiple platforms and architectures, with automated builds for:

```mermaid
graph TD
    subgraph "Platform Support"
        linux["Linux"]
        windows["Windows"]
        macos["macOS"]
    end
    
    subgraph "CPU Architectures"
        x86_64["x86_64"]
        x86["x86"]
        aarch64["aarch64 (ARM64)"]
        armv7["armv7"]
        s390x["s390x"]
        ppc64le["ppc64le"]
    end
    
    linux --> x86_64
    linux --> x86
    linux --> aarch64
    linux --> armv7
    linux --> s390x
    linux --> ppc64le
    
    windows --> x86_64
    windows --> x86
    
    macos --> x86_64
    macos --> aarch64
```

The extension package uses cross-compilation with Maturin to build wheels for all supported platforms from a single environment.

Sources: [.github/workflows/ltp-extension-publish.yml:14-124]()

## Package Distribution

LTP packages are distributed through PyPI (Python Package Index), making them easily installable with pip.

### PyPI Distribution Workflow

```mermaid
flowchart TB
    build["Build Packages"]
    upload["Upload to PyPI"]
    install["User Installation"]
    
    build -->|"twine upload"| upload
    upload -->|"pip install ltp"| install
    
    subgraph "Package Build Jobs"
        rustExt["Build Rust Extension"]
        pyCore["Build Python Core"]
        pyInterface["Build Python Interface"]
    end
    
    rustExt --> build
    pyCore --> build
    pyInterface --> build
```

The distribution process is automated using GitHub Actions workflows:

1. **LTP Extension Publish**: Builds and publishes the Rust extension package to PyPI
2. **LTP Core Publish**: Builds and publishes the core neural package to PyPI
3. **LTP Publish**: Builds and publishes the main interface package to PyPI

These workflows are triggered manually or on release creation.

Sources: [.github/workflows/ltp-extension-publish.yml:1-154](), [.github/workflows/ltp-core-publish.yml:1-45](), [.github/workflows/ltp-publish.yml:1-47]()

## Development Installation

For development purposes, you can install the packages directly from the repository:

```
# Install Rust extension for development
cd python/extension
pip install -e .

# Install core package for development
cd python/core
pip install -e .

# Install interface package for development
cd python/interface
pip install -e .
```

## Continuous Integration

The repository uses GitHub Actions for continuous integration:

1. Building packages for all supported platforms
2. Running tests
3. Publishing releases to PyPI

This ensures that the packages are always buildable and compatible across platforms.

Sources: [.github/workflows/ltp-extension-publish.yml:1-154](), [.github/workflows/ltp-core-publish.yml:1-45](), [.github/workflows/ltp-publish.yml:1-47]()

## Server Deployment

LTP can be deployed as a web service using FastAPI:

```
pip install fastapi uvicorn
uvicorn server:app
```

The server exposes an API endpoint that accepts Chinese text and returns processed NLP results.

Sources: [python/interface/examples/server.py:1-126]()

---

