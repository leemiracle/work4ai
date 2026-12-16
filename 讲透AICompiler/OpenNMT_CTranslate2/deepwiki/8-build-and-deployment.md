<!-- source: DeepWiki mcp.deepwiki.com · repo OpenNMT/CTranslate2 · page 8 Build and Deployment · fetched 2026-11-17 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [include/ctranslate2/ops/ops.h](include/ctranslate2/ops/ops.h)
- [include/ctranslate2/utils.h](include/ctranslate2/utils.h)
- [python/tools/prepare_build_environment_linux.sh](python/tools/prepare_build_environment_linux.sh)
- [python/tools/prepare_build_environment_macos.sh](python/tools/prepare_build_environment_macos.sh)
- [python/tools/prepare_build_environment_windows.sh](python/tools/prepare_build_environment_windows.sh)
- [src/utils.cc](src/utils.cc)

</details>



CTranslate2 uses a CMake-based build system to compile the C++ inference engine and Python bindings across multiple platforms and hardware backends. The project provides three primary distribution channels: Python wheels on PyPI, Docker images on GitHub Container Registry, and source builds for custom configurations. This page provides an overview of the build and deployment architecture.

## Build System Architecture

CTranslate2's build system is centered around CMake with platform-specific dependency preparation scripts and Python wheel packaging via `cibuildwheel`.

**Build System Components and File Mapping**

```mermaid
graph TB
    subgraph "Build Configuration"
        CMAKE["CMakeLists.txt<br/>Lines 1-778"] --> OPTIONS["Build Options<br/>WITH_CUDA, WITH_MKL<br/>Lines 10-25"]
        CMAKE --> SOURCES["C++ Sources<br/>Lines 113-227"]
        CMAKE --> CUDA_SRC["CUDA Sources<br/>Lines 230-257"]
    end
    
    subgraph "Platform Prep Scripts"
        LINUX["prepare_build_environment_linux.sh"] --> LINUX_DEPS["CUDA 12.8<br/>Intel oneAPI MKL<br/>oneDNN 3.1.1<br/>OpenMPI 4.1.6"]
        MACOS["prepare_build_environment_macos.sh"] --> MACOS_DEPS["libomp<br/>Intel MKL<br/>oneDNN 3.1.1"]
        WINDOWS["prepare_build_environment_windows.sh"] --> WINDOWS_DEPS["CUDA 12.8<br/>cuDNN 9.10<br/>Intel oneAPI<br/>oneDNN 3.1.1"]
    end
    
    subgraph "Packaging"
        WHEEL["Python Wheel Build<br/>python/setup.py"] --> CIBUILD["cibuildwheel<br/>ci.yml lines 212-223"]
        DOCKER["Docker Multi-stage Build<br/>docker/Dockerfile"] --> DOCKERIMG["Container Images"]
    end
    
    OPTIONS --> LINUX
    OPTIONS --> MACOS
    OPTIONS --> WINDOWS
    
    LINUX_DEPS --> WHEEL
    MACOS_DEPS --> WHEEL
    WINDOWS_DEPS --> WHEEL
    
    SOURCES --> WHEEL
    CUDA_SRC --> WHEEL
```

Sources: [CMakeLists.txt:1-778](), [python/tools/prepare_build_environment_linux.sh:1-77](), [python/tools/prepare_build_environment_macos.sh:1-78](), [python/tools/prepare_build_environment_windows.sh:1-64](), [.github/workflows/ci.yml:212-223]()

## Distribution Channels

CTranslate2 artifacts are distributed through three main channels, each serving different deployment scenarios:

**Distribution Flow**

```mermaid
graph LR
    subgraph "Source Code"
        REPO["GitHub Repository<br/>OpenNMT/CTranslate2"]
    end
    
    subgraph "Build Process"
        CI["GitHub Actions CI<br/>ci.yml workflow"] --> CPPTEST["C++ Tests<br/>x86_64 & ARM64"]
        CI --> WHEELBUILD["Python Wheel Build<br/>cibuildwheel"]
        CI --> DOCKERBUILD["Docker Image Build<br/>docker/Dockerfile"]
    end
    
    subgraph "Distribution"
        WHEELBUILD --> PYPI["PyPI<br/>pip install ctranslate2"]
        DOCKERBUILD --> GHCR["GitHub Container Registry"]
        REPO --> SOURCEBUILD["Source Build<br/>cmake && make install"]
    end
    
    subgraph "End Users"
        PYPI --> PYTHONAPP["Python Applications"]
        GHCR --> CONTAINER["Containerized Deployments"]
        SOURCEBUILD --> CUSTOM["Custom Integrations<br/>C++ Applications"]
    end
```

Sources: [.github/workflows/ci.yml:1-183](), [README.md:41-59](), [docker/Dockerfile:1-106]()

| Channel | Artifacts | Platforms | Use Case |
|---------|-----------|-----------|----------|
| **PyPI** | Pre-compiled Python wheels | Linux (x86_64, aarch64), Windows (x86_64), macOS (x86_64, arm64) | Python applications, data science workflows |
| **GHCR** | Docker images with CUDA support | Linux x86_64 | Production services, containerized inference, GPU workloads |
| **Source** | Built from repository | Any supported platform | Custom hardware, specific optimization flags, C++ integration |

Sources: [.github/workflows/ci.yml:183-196](), [README.md:41-47]()

## Platform and Hardware Support Matrix

CTranslate2 builds are configured for multiple platforms and hardware backends through CMake options and CI matrix configurations.

**Platform and Backend Support**

| Platform | Architecture | CPU Backends | GPU Support | Build Configuration |
|----------|-------------|--------------|-------------|---------------------|
| **Linux** | x86_64 | MKL (default), oneDNN | CUDA 12.8, cuDNN, NCCL | [CMakeLists.txt:10-18](), [python/tools/prepare_build_environment_linux.sh:23-37]() |
| **Linux** | aarch64 | OpenBLAS, Ruy | No | [python/tools/prepare_build_environment_linux.sh:8-19]() |
| **macOS** | x86_64 | MKL, oneDNN | No | [python/tools/prepare_build_environment_macos.sh:30-60]() |
| **macOS** | arm64 | Accelerate, Ruy | No | [python/tools/prepare_build_environment_macos.sh:26-29]() |
| **Windows** | x86_64 | MKL, oneDNN | CUDA 12.8, cuDNN 9.10 | [python/tools/prepare_build_environment_windows.sh:6-31]() |

**ISA Dispatch and Optimization Flags**

On x86_64 platforms, CTranslate2 compiles kernels for multiple instruction set architectures (ISA) when `ENABLE_CPU_DISPATCH=ON`:

```mermaid
graph LR
    subgraph "CPU ISA Compilation"
        DISPATCH["ENABLE_CPU_DISPATCH<br/>CMakeLists.txt:19"] --> AVX["AVX Kernels"]
        DISPATCH --> AVX2["AVX2 Kernels"]
        DISPATCH --> AVX512["AVX512 Kernels"]
    end
    
    subgraph "Runtime Selection"
        RUNTIME["src/utils.cc<br/>log_system_config"] --> SELECT["Dispatch to best ISA<br/>cpu/cpu_isa.cc"]
    end
    
    AVX --> RUNTIME
    AVX2 --> RUNTIME
    AVX512 --> RUNTIME
```

Sources: [CMakeLists.txt:19](), [src/utils.cc:28-46](), [src/cpu/cpu_isa.cc:1-20]()

**GPU Build Configuration**

For CUDA-enabled builds, additional options control GPU feature support:

| CMake Option | Purpose | Requirement |
|--------------|---------|-------------|
| `WITH_CUDA=ON` | Enable CUDA backend | CUDA 11.0+ toolkit |
| `WITH_CUDNN=ON` | Enable cuDNN optimized convolutions | cuDNN libraries |
| `WITH_TENSOR_PARALLEL=ON` | Enable multi-GPU tensor parallelism | NCCL, OpenMPI |
| `WITH_FLASH_ATTN=ON` | Enable Flash Attention 2 kernels | CUDA compute capability 8.0+ |
| `CUDA_DYNAMIC_LOADING=ON` | Load CUDA libraries at runtime | Reduces wheel size |

Sources: [CMakeLists.txt:15-25](), [python/tools/prepare_build_environment_linux.sh:69-70]()

## CI/CD Pipeline Overview

The CI/CD pipeline orchestrates building, testing, and deploying CTranslate2 artifacts across multiple platforms and architectures.

**GitHub Actions Workflow Structure**

```mermaid
graph TB
    subgraph "C++ Testing"
        PUSH["Push/PR"] --> CPPX86["build-and-test-cpp-x86_64<br/>MKL & DNNL backends"]
        PUSH --> CPPARM["build-and-test-cpp-arm64<br/>OpenBLAS & Ruy"]
        PUSH --> ASAN["build-and-test-cpp-x86_64-address_sanitizer"]
    end
    
    subgraph "Python Wheels"
        PUSH --> WHEELBUILD["build-python-wheels<br/>cibuildwheel"]
    end
    
    subgraph "Release Deployment"
        WHEELBUILD --> TAG{"Tag v*?"}
        TAG -->|Yes| PYPIPUSH["Publish to PyPI"]
    end
```

Sources: [.github/workflows/ci.yml:1-223]()

## Build Pipeline Flow

The build pipeline transforms source code into deployable artifacts through environment preparation, compilation, testing, and packaging stages.

**Python Wheel Build Pipeline**

```mermaid
sequenceDiagram
    participant CI as "GitHub Actions"
    participant PREP as "prepare_build_environment_*.sh"
    participant CMAKE as "CMakeLists.txt"
    participant CIBW as "cibuildwheel"
    
    CI->>PREP: Execute script
    Note over PREP: Install CUDA, MKL, oneDNN
    PREP->>CMAKE: Configure with options
    CMAKE->>CIBW: Build Python bindings
    CIBW->>CI: Upload .whl artifact
```

Sources: [.github/workflows/ci.yml:212-223](), [python/tools/prepare_build_environment_linux.sh:64-74]()

**Docker Image Build Pipeline**

The Docker build uses a multi-stage approach to create minimal runtime images:

```mermaid
graph TB
    subgraph "Stage 1: Builder"
        BASE1["cuda:12.8.1-cudnn-devel"] --> DEPS["Install MKL, oneDNN, OpenMPI"]
        DEPS --> BUILD["Build CTranslate2 & Wheel"]
    end
    
    subgraph "Stage 2: Runtime"
        BASE2["cuda:12.8.1-base"] --> RUNTIME["Install libcublas, libnccl, etc."]
        BUILD --> COPY["Copy binary & wheel"]
        COPY --> FINAL["Final image"]
    end
```

Sources: [docker/Dockerfile:1-106]()

## Deployment Examples

### Python Deployment

Basic deployment in a Python application:

```python
import ctranslate2

# Initialize translator
translator = ctranslate2.Translator(
    "path/to/model",
    device="cuda",
    compute_type="int8"
)

# Translate tokens
results = translator.translate_batch(tokens)
```

Sources: [README.md:51-57]()

### Docker Deployment

Using the Docker image:

```bash
docker run --gpus all --rm -v /path/to/model:/model \
    ctranslate2:latest \
    --model /model --device cuda
```

Sources: [docker/Dockerfile:105-105]()

## Detailed Sub-pages

For in-depth instructions, refer to the following child pages:

* **[Building from Source](#8.1)**: Detailed CMake options, dependency installation for all platforms, and manual wheel building.
* **[Docker Deployment](#8.2)**: Comprehensive guide on multi-stage Docker builds, ROCm support, and runtime optimization in containers.
* **[CI/CD Pipeline](#8.3)**: Technical documentation of the GitHub Actions workflows, `cibuildwheel` configuration, and automated testing strategies.

---

