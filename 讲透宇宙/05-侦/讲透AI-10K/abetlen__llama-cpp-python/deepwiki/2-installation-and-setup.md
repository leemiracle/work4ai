<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/colab/notebook.ipynb](examples/colab/notebook.ipynb)

</details>



This page guides users through the installation of `llama-cpp-python`, covering standard pip installation, hardware acceleration backends, and platform-specific configurations. As this package provides Python bindings for the `llama.cpp` library, the installation process typically involves compiling native C++ code to match your hardware capabilities.

## Installation Overview

The installation process is managed by `scikit-build-core` [pyproject.toml:1-3](), which handles the bridge between Python's `pip` and the `CMake` build system used by the underlying `llama.cpp` vendor code [pyproject.toml:65-72]().

### Basic Installation

For a standard CPU-only installation on systems with a C compiler (gcc, clang, or Visual Studio) [README.md:33-39]():

```bash
pip install llama-cpp-python
```

This command triggers a local build of the `llama.cpp` shared libraries which are then installed alongside the Python package [README.md:41-47]().

### Pre-built Wheels

To avoid local compilation, pre-built wheels are available for common configurations via custom extra index URLs:

*   **CPU**: `https://abetlen.github.io/llama-cpp-python/whl/cpu` [README.md:51-58]()
*   **CUDA**: Support for versions 11.8 through 13.2 on Python 3.10+ [README.md:124-152]()
*   **Metal**: Support for MacOS 11.0+ [README.md:165-175]()
*   **ROCm/HIP**: Support for Linux (ROCm) and Windows (HIP Radeon) [README.md:188-202]()

For details, see [Basic Installation](#2.1).

## Hardware Acceleration

To leverage GPU or specialized CPU instructions, you must pass configuration flags to `CMake` during installation. This is done via the `CMAKE_ARGS` environment variable or the `-C` (`--config-settings`) flag in `pip` [README.md:60-66]().

### Acceleration Backends to Code Mapping

The following diagram maps hardware acceleration requirements to the specific `GGML` build flags and internal shared library targets defined in the build system.

```mermaid
graph TD
    subgraph "Hardware Backend"
        NVIDIA["NVIDIA GPU"]
        APPLE["Apple Silicon"]
        AMD["AMD GPU"]
        INTEL["Intel GPU/CPU"]
        GENERIC["Generic CPU"]
    end

    subgraph "Build Flags (CMAKE_ARGS)"
        D_CUDA["-DGGML_CUDA=on"]
        D_METAL["-DGGML_METAL=on"]
        D_HIP["-DGGML_HIP=on"]
        D_SYCL["-DGGML_SYCL=on"]
        D_BLAS["-DGGML_BLAS=ON"]
    end

    subgraph "Native Targets (llama.cpp)"
        T_CUDA["ggml-cuda"]
        T_METAL["ggml-metal"]
        T_HIP["ggml-hip"]
        T_SYCL["ggml-sycl"]
        T_BLAS["ggml-blas"]
    end

    NVIDIA --> D_CUDA --> T_CUDA
    APPLE --> D_METAL --> T_METAL
    AMD --> D_HIP --> T_HIP
    INTEL --> D_SYCL --> T_SYCL
    GENERIC --> D_BLAS --> T_BLAS
```

Sources: [README.md:101-217](), [docker/cuda_simple/Dockerfile:24](), [docker/openblas_simple/Dockerfile:15]()

For details on configuring these backends, see [Hardware Acceleration](#2.2).

## Building from Source

Developers or users requiring highly specific optimizations (e.g., `-DGGML_NATIVE=on`) should build from source. The repository utilizes `scikit-build-core` to manage the compilation of the `llama_cpp` package [pyproject.toml:65-66]().

### Development Environment Setup

The project defines several optional dependency groups in `pyproject.toml` [pyproject.toml:33-62]():
*   **server**: Requirements for the FastAPI-based OpenAI compatible server (`uvicorn`, `fastapi`, `pydantic-settings`) [pyproject.toml:34-41]().
*   **test**: Requirements for running the `pytest` suite [pyproject.toml:42-51]().
*   **dev**: Linting (`ruff`), deployment (`twine`), and documentation (`mkdocs`) tools [pyproject.toml:52-60]().

### Build System Flow

This diagram illustrates how the Python installation request flows into the native build system and identifies key configuration entities.

```mermaid
sequenceDiagram
    participant U as User/Developer
    participant P as "pip / pyproject.toml"
    participant S as "scikit-build-core"
    participant C as "CMake (Internal)"
    participant V as "vendor/llama.cpp"

    U->>P: pip install .[all]
    P->>S: Load build-backend [pyproject.toml:3]
    S->>C: Execute CMake configure [pyproject.toml:68-69]
    C->>V: Compile C++ source [README.md:47]
    V-->>C: Define 'llama' & 'ggml' targets
    C-->>S: Build shared libraries
    S-->>U: Install into llama_cpp/ package [pyproject.toml:66]
```

Sources: [pyproject.toml:1-3](), [pyproject.toml:65-72](), [README.md:41-47]()

For details, see [Building from Source](#2.3).

## Docker Deployment

Official Dockerfiles are provided for various environments, ensuring consistent setups for both CPU and GPU workloads.

*   **Simple/CPU**: Uses `python:3-slim-bookworm` and installs `libopenblas-dev` [docker/simple/Dockerfile:1-17]().
*   **CUDA**: Based on `nvidia/cuda` images, setting `GGML_CUDA=1` and `CMAKE_ARGS="-DGGML_CUDA=on"` [docker/cuda_simple/Dockerfile:1-24]().
*   **OpenBLAS**: Specialized image for optimized CPU inference [docker/openblas_simple/Dockerfile:1-15]().

For details, see [Docker Deployment](#2.4).

## Platform-Specific Considerations

*   **Windows**: Requires a C compiler like Visual Studio or MinGW [README.md:38](). Specific environment variable syntax is required for PowerShell (e.g., `$env:CMAKE_ARGS`) [README.md:75-79]().
*   **MacOS**: Requires Xcode command line tools [README.md:39](). Metal support is enabled via `GGML_METAL=on` [docs/install/macos.md:33]().
*   **Linux**: Requires `gcc` or `clang` and standard build tools like `ninja-build` [README.md:37](), [docker/simple/Dockerfile:12-16]().

Sources: [README.md:33-40](), [README.md:70-79](), [docs/install/macos.md:5-15]()

---

