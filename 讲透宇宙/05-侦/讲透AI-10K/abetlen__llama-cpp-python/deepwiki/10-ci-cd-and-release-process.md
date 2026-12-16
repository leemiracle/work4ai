<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 10 CI/CD and Release Process · fetched 2026-11-19 -->

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-release.yaml](.github/workflows/build-and-release.yaml)

</details>



This document outlines the Continuous Integration (CI), Continuous Deployment (CD), and release processes for the `llama-cpp-python` project. It covers automated testing, multi-platform build workflows, and package publishing procedures.

## Overview of CI/CD Pipeline

The project utilizes GitHub Actions to automate code validation and distribution. These workflows manage the complexity of building native C++ extensions across diverse operating systems (Linux, Windows, macOS) and hardware backends (CPU, CUDA, Metal).

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"] --> test["test.yaml"]
        Push["Push to main"] --> test
        Manual["Workflow Dispatch"] --> release_workflows
    end
    
    subgraph "Release Workflows"
        standard["build-and-release.yaml"]
        cuda["build-wheels-cuda.yaml"]
        metal["build-wheels-metal.yaml"]
    end
    
    test --> TestResults["Pytest Results"]
    
    standard --> PyPI["PyPI / GitHub Release\n(Standard Wheels)"]
    cuda --> GHReleaseCUDA["GitHub Release\n(CUDA Wheels)"]
    metal --> GHReleaseMetal["GitHub Release\n(Metal Wheels)"]
```

Sources: [.github/workflows/build-and-release.yaml:1-3]()

## Continuous Integration

The CI process automatically validates code changes across multiple platforms and Python versions.

### Testing Workflow
The primary test suite is defined in `test.yaml`. It performs matrix testing across Python 3.9 through 3.12 on `ubuntu-latest`, `windows-latest`, and `macos-15` (including specialized jobs for Apple Silicon and Intel runners) [].

For details, see [Testing Workflow](#10.1).

**Key Code Entities in CI:**
* **Model Caching**: The workflow uses several GGUF models for functional testing, including `lmstudio-community/Qwen3.5-0.8B-GGUF` [] and embedding models like `CompendiumLabs/bge-small-en-v1.5-gguf` []. It downloads these via `huggingface-hub` and stores them in `~/.cache/huggingface/hub` using `actions/cache@v5` [].
* **Dependency Management**: Dependencies are installed using `uv` for high-speed environment setup, invoking `python -m uv pip install -e .[all]` [].
* **Native Configuration**: On macOS runners, `CMAKE_ARGS="-DGGML_NATIVE=off"` is passed during the pip install to ensure the built binary is portable across different Apple Silicon generations [].

Sources: []

## Release Process

The project produces several variants of the package to support different hardware acceleration backends and architectures.

### Build and Release Workflow
The `build-and-release.yaml` workflow is the primary mechanism for generating production-ready wheels and source distributions (`sdist`).

For details, see [Build and Release Workflow](#10.2).

```mermaid
flowchart TD
    subgraph "Build Tools"
        CIBW["pypa/cibuildwheel"]
        SDIST["python -m build --sdist"]
    end

    subgraph "Environment Variables"
        CIBW_ENV["CMAKE_ARGS=-DGGML_NATIVE=off"]
        CIBW_REP["CIBW_REPAIR_WHEEL_COMMAND"]
    end

    subgraph "Target Platforms"
        U22["ubuntu-22.04 (x86_64)"]
        W22["windows-2022"]
        M15["macos-15"]
        ARM["ubuntu-24.04-arm (aarch64)"]
        RV64["riscv64 (QEMU)"]
        PYO["pyodide (wasm32)"]
    end

    U22 & W22 & M15 & ARM & RV64 & PYO --> CIBW
    CIBW_ENV & CIBW_REP -.-> CIBW
    SDIST --> Artifacts["actions/upload-artifact@v7"]
    CIBW --> Artifacts
```

**Workflow Characteristics:**
* **Multi-Arch Support**: Includes specialized jobs for `aarch64` on native ARM runners [.github/workflows/build-and-release.yaml:77-79](), `riscv64` via QEMU [.github/workflows/build-and-release.yaml:108-119](), and `pyodide` for WebAssembly targets [.github/workflows/build-and-release.yaml:142-158]().
* **Portability**: Most release builds set `GGML_NATIVE=off` via `CIBW_ENVIRONMENT` to ensure wheels run on a broad range of CPUs within an architecture [.github/workflows/build-and-release.yaml:64-67]().
* **WASM Testing**: The Pyodide build includes a functional test using a `tinyllamas` model to verify `mtmd_cpp` and basic generation in the Emscripten environment [.github/workflows/build-and-release.yaml:161-163]().
* **Artifact Management**: Build outputs are collected using `actions/upload-artifact@v7` for subsequent distribution [.github/workflows/build-and-release.yaml:72-75]().

Sources: [.github/workflows/build-and-release.yaml:9-172]()

---

