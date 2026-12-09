# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build-rocm.sh](.github/scripts/build-rocm.sh)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [bitsandbytes/__init__.py](bitsandbytes/__init__.py)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/explanations/optimizers.mdx](docs/source/explanations/optimizers.mdx)
- [docs/source/explanations/resources.mdx](docs/source/explanations/resources.mdx)
- [docs/source/index.mdx](docs/source/index.mdx)
- [docs/source/integrations.mdx](docs/source/integrations.mdx)
- [docs/source/optimizers.mdx](docs/source/optimizers.mdx)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page provides a comprehensive technical overview of the `bitsandbytes` library architecture, core components, and system design. `bitsandbytes` is a modular quantization and optimization library for PyTorch designed to dramatically reduce memory consumption for large language model (LLM) inference and training without sacrificing model fidelity [README.md:11-17]().

The library implements three foundational pillars:
- **8-bit Optimizers**: Uses block-wise quantization to maintain 32-bit optimization performance at roughly 25% of the standard memory cost [README.md:13]().
- **LLM.int8()**: Enables vector-wise 8-bit quantization for inference, separating high-magnitude outliers into 16-bit precision matrix multiplications [README.md:14]().
- **QLoRA (4-bit Quantization)**: Combines 4-bit NormalFloat (NF4) and Float4 (FP4) quantization with Low-Rank Adaptation (LoRA) to enable efficient fine-tuning [README.md:15]().

Sources: [README.md:11-17](), [bitsandbytes/__init__.py:12-22]()

---

## Core Features and Capabilities

The library exposes low-level quantization primitives, custom `torch.nn.Module` wrappers, and drop-in 8-bit optimizers [README.md:17]().

| Feature | Algorithm / Technique | Memory Reduction | Key Implementation Classes / Functions |
|---|---|---|---|
| **8-bit Optimizers** | Block-wise quantization (`block_size=256`) | ~75% vs 32-bit | `Adam8bit`, `AdamW8bit`, `PagedAdamW32bit` in `bitsandbytes.optim` [README.md:13](), [docs/source/integrations.mdx:37]() |
| **LLM.int8()** | Vector-wise quantization + 16-bit outlier handling | ~50% vs 16-bit | `Linear8bitLt`, `MatMul8bitLt` in `bitsandbytes.nn` & `bitsandbytes.autograd` [README.md:14]() |
| **QLoRA (4-bit)** | NF4 / FP4 quantization with Double Quantization | ~75% vs 16-bit | `Linear4bit`, `Params4bit`, `MatMul4Bit` in `bitsandbytes.nn` & `bitsandbytes.autograd` [README.md:15]() |

Sources: [README.md:11-18](), [docs/source/integrations.mdx:37]()

---

## System Architecture and Five-Layer Design

`bitsandbytes` is structured around a strict five-layer architectural hierarchy. This design decouples high-level user APIs from platform-specific compiled CUDA, ROCm, XPU, and CPU binary kernels.

```mermaid
graph TB
    subgraph Layer1["1. User Interface Layer"]
        PythonAPI["Python API<br/>bitsandbytes.nn.Linear4bit<br/>bitsandbytes.optim.Adam8bit"]
        CLI["CLI Diagnostics<br/>python -m bitsandbytes"]
    end
    
    subgraph Layer2["2. Neural Network Layer"]
        Modules["Quantized Modules<br/>Linear8bitLt, Linear4bit<br/>Embedding8bit, Embedding4bit"]
        Autograd["Autograd Functions<br/>MatMul8bitLt, MatMul4Bit<br/>backward implementations"]
        Optimizers["8-bit Optimizers<br/>Adam8bit, AdamW8bit<br/>PagedAdamW, AdEMAMix8bit"]
    end
    
    subgraph Layer3["3. Functional Core"]
        Functional["bitsandbytes.functional<br/>quantize_4bit / quantize_8bit<br/>dequantize_4bit / dequantize_8bit<br/>gemm / gemv operations"]
        State["State Management<br/>QuantState<br/>MatmulLtState"]
    end
    
    subgraph Layer4["4. Native Backend Layer"]
        OpRegistry["torch.ops.bitsandbytes.*<br/>Custom operator registration"]
        LibLoader["Dynamic Library Loader<br/>Backend detection"]
    end
    
    subgraph Layer5["5. Compiled Binaries"]
        CUDA["libbitsandbytes_cuda*.so<br/>CUDA Toolkit variants"]
        CPU["libbitsandbytes_cpu.so<br/>AVX2 / AVX512 kernels"]
        Other["libbitsandbytes_xpu.so<br/>libbitsandbytes_rocm*.so"]
    end
    
    PythonAPI --> Modules
    PythonAPI --> Optimizers
    CLI --> LibLoader
    
    Modules --> Autograd
    Autograd --> Functional
    Optimizers --> Functional
    
    Functional --> State
    Functional --> OpRegistry
    
    OpRegistry --> LibLoader
    LibLoader --> CUDA
    LibLoader --> CPU
    LibLoader --> Other
```
**Five-Layer Architecture**

Each layer fulfills a specialized architectural contract:
- **Layer 1 (User Interface)**: Exposes standard PyTorch-compliant classes and modules alongside maintenance and diagnostic command-line tools.
- **Layer 2 (Neural Network & Training)**: Implements drop-in replacement layers (`bitsandbytes.nn`) and autograd functions (`bitsandbytes.autograd`) that manage forward passes, backward gradient computations, and optimizer state updates.
- **Layer 3 (Functional Core)**: Houses raw quantization/dequantization primitives, tensor packing utilities, and metadata containers like `QuantState` and `MatmulLtState` [bitsandbytes/__init__.py:12-17]().
- **Layer 4 (Native Backend & Dispatch)**: Detects hardware capabilities at runtime, registers custom operators under `torch.ops.bitsandbytes`, and handles dynamic library loading (`bitsandbytes._ops`) [bitsandbytes/__init__.py:12]().
- **Layer 5 (Compiled Binaries)**: Contains compiled C++/CUDA/HIP/SYCL shared objects (`.so`, `.dll`, `.dylib`) optimized for specific hardware architectures [.github/scripts/build-rocm.sh:102]().

Sources: [bitsandbytes/__init__.py:12-70](), [.github/scripts/build-rocm.sh:100-102]()

---

## Component Mapping and Code Entity Space

To bridge natural language descriptions to concrete codebase entities, the following diagram maps core subsystem names directly to their defining files, classes, and function signatures.

```mermaid
graph TB
    subgraph CodeEntitySpace["Code Entity Space"]
        ModulesFile["bitsandbytes/nn/modules.py<br/>Linear4bit, Linear8bitLt<br/>Embedding4bit, Params4bit"]
        OptimFile["bitsandbytes/optim/adam.py<br/>Adam8bit, PagedAdamW32bit"]
        AutogradFile["bitsandbytes/autograd/_functions.py<br/>MatMul8bitLt, MatMul4Bit<br/>MatmulLtState"]
        FunctionalFile["bitsandbytes/functional.py<br/>quantize_4bit, dequantize_4bit<br/>quantize_blockwise, gemv_4bit"]
        BackendFile["bitsandbytes/_ops.py<br/>get_native_library()<br/>Backend Loading"]
    end
    
    ModulesFile --> AutogradFile
    OptimFile --> FunctionalFile
    AutogradFile --> FunctionalFile
    FunctionalFile --> BackendFile
```
**Component to Code Entity Mapping**

- `Linear4bit` and `Linear8bitLt` (defined in `bitsandbytes/nn/modules.py`) interact directly with custom autograd functions such as `MatMul4Bit` and `MatMul8bitLt` (defined in `bitsandbytes/autograd/_functions.py`) [bitsandbytes/__init__.py:13-17]().
- Optimizer implementations like `Adam8bit` (defined in `bitsandbytes/optim/adam.py`) invoke low-level tensor operations exposed by `bitsandbytes.functional` [bitsandbytes/__init__.py:21]().
- Dynamic loading and hardware backend routing are centralized in `bitsandbytes/_ops.py`.

Sources: [bitsandbytes/__init__.py:12-21](), [bitsandbytes/autograd/_functions.py:13-17]()

---

## Multi-Backend System and Hardware Detection

`bitsandbytes` features a dynamic multi-backend dispatch mechanism initialized upon package import [bitsandbytes/__init__.py:52-70](). 

```mermaid
flowchart TD
    Import["import bitsandbytes"] --> CheckCUDA{"torch.cuda.is_available()"}
    
    CheckCUDA -->|Yes| LoadCUDA["from .backends.cuda import ops as cuda_ops"]
    CheckCUDA -->|No| CheckXPU{"torch.xpu.is_available()"}
    
    LoadCUDA --> RegisterOps["Register torch.ops.bitsandbytes.*"]
    
    CheckXPU -->|Yes| LoadXPU["from .backends.xpu import ops as xpu_ops"]
    CheckXPU -->|No| CheckHabana{"habana_frameworks / torch.hpu"}
    
    LoadXPU --> RegisterOps
    
    CheckHabana -->|Yes| LoadHPU["from .backends.hpu import ops as hpu_ops"]
    CheckHabana -->|No| DiscoverPlugins["_import_backends()<br/>entrypoint discovery"]
    
    LoadHPU --> RegisterOps
    DiscoverPlugins --> RegisterOps
    
    RegisterOps --> FallbackCPU["CPU Backend Fallback<br/>(bitsandbytes.backends.cpu)"]
```
**Backend Detection and Loading Workflow**

At runtime, `bitsandbytes` inspects active PyTorch runtimes (`cuda`, `xpu`, `hpu`, `mps`, `cpu`) and queries Python entry points under the `bitsandbytes.backends` group to discover third-party compute backends [bitsandbytes/__init__.py:26-70]().

Supported device types declared in `bitsandbytes.supported_torch_devices` include `cpu`, `cuda`, `xpu`, `hpu`, `npu`, and `mps` [bitsandbytes/__init__.py:26-33]().

Sources: [bitsandbytes/__init__.py:25-70]()

---

## Build, Distribution, and Framework Integration

The library distribution packages pre-compiled shared libraries (`.so`, `.dll`) inside standard Python wheels [setup.py:15-49](), [.github/scripts/build-rocm.sh:102]().

### Ecosystem Integrations
`bitsandbytes` is natively integrated across the Hugging Face and PyTorch ecosystem:
- **🤗 Transformers**: Configured via `BitsAndBytesConfig` for on-the-fly 4-bit and 8-bit model quantization during `from_pretrained` [docs/source/integrations.mdx:10-25]().
- **🤗 PEFT**: Used with `prepare_model_for_kbit_training` and `LoraConfig` for QLoRA training [docs/source/integrations.mdx:50-79]().
- **🤗 Accelerate**: Supports `BnbQuantizationConfig` and `load_and_quantize_model` [docs/source/integrations.mdx:86-114]().
- **PyTorch FSDP**: Supports Fully Sharded Data Parallel training workflows with pre-quantized weights and alternative storage formats [CHANGELOG.md:82-85]().

Sources: [setup.py:14-49](), [docs/source/integrations.mdx:10-114](), [CHANGELOG.md:82-85]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [docs/source/installation.mdx](docs/source/installation.mdx)

</details>



This page provides an overview of installation options, hardware backends, and the runtime distribution system for `bitsandbytes`. The library is designed to support multiple hardware platforms through a unified Python interface, dynamically detecting hardware capabilities and loading the appropriate native compiled extensions.

For comprehensive instructions and deep dives into specific topics, please refer to the child pages:
- [Installation Methods](#2.1) — Detailed installation guides via PyPI, source, and preview channels across platforms.
- [Dynamic Library Loading and Backend Detection](#2.2) — Internal mechanics of hardware scanning, library path resolution, and dynamic loading.
- [Multi-backend Support](#2.3) — Architectural overview of supported compute backends (CUDA, ROCm, XPU, CPU, MPS, HPU) and dispatch registration.

Sources: [docs/source/installation.mdx:1-35](), [bitsandbytes/__init__.py:25-71]()

## 2.1. Installation Methods

`bitsandbytes` supports pre-built PyPI installations, custom source compilations via CMake (`scikit-build-core`), and preview wheel channels [docs/source/installation.mdx:3-48](). Depending on the target hardware and operating system, users can install standard configurations or build specifically for custom toolchains and compute capabilities [docs/source/installation.mdx:98-125]().

For full step-by-step instructions, platform-specific prerequisites (such as MSVC setup on Windows or GCC versions on Linux), and environment variable configurations, see [Installation Methods](#2.1).

**Build System Components**
```mermaid
graph TD
    pyproject[""pyproject.toml""] --> setup[""setup.py""]
    setup --> BinaryDistribution[""BinaryDistribution class""]
    setup --> ExtBuildPy[""ExtBuildPy class""]
    ExtBuildPy --> CMakeBuild[""CMake build system""]
    CMakeBuild --> NativeLibs[""Native libraries""]
    NativeLibs --> CUDALibs[""libbitsandbytes_cudaXXX.so/.dll""]
    NativeLibs --> CPULib[""libbitsandbytes_cpu.so/.dll""]
```
Sources: [setup.py:14-41]()

## 2.2. Dynamic Library Loading and Backend Detection

Upon initialization (`import bitsandbytes`), the library scans the host environment to determine available compute devices [bitsandbytes/__init__.py:35-71](). It dynamically detects CUDA availability, Intel XPU extensions, Habana Gaudi HPU frameworks, and fallback CPU paths, subsequently resolving and loading the corresponding compiled C++/CUDA shared library (`.so` or ` .dll`).

For detailed architectural flows on how `bitsandbytes` discovers extensions via `importlib.metadata` entry points and loads native symbols at runtime, see [Dynamic Library Loading and Backend Detection](#2.2).

**Backend Detection Flow**
```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Init as "bitsandbytes.__init__"
    participant TorchCUDA as "torch.cuda"
    participant TorchXPU as "torch.xpu"
    participant EntryPoints as "importlib.metadata"
    
    User->>Init: "import bitsandbytes"
    Init->>TorchCUDA: "torch.cuda.is_available()"
    alt CUDA Available
        TorchCUDA-->>Init: "True"
        Init->>Init: "from .backends.cuda import ops as cuda_ops"
    end
    Init->>TorchXPU: "torch.xpu.is_available()"
    alt XPU Available
        TorchXPU-->>Init: "True"
        Init->>Init: "from .backends.xpu import ops as xpu_ops"
    end
    Init->>EntryPoints: "entry_points(group='bitsandbytes.backends')"
    EntryPoints-->>Init: "External backends"
    Init-->>User: "Library loaded"
```
Sources: [bitsandbytes/__init__.py:35-71]()

## 2.3. Multi-backend Support

`bitsandbytes` goes beyond NVIDIA CUDA to support a variety of compute backends including AMD ROCm (HIP), Intel XPU, Intel Gaudi HPU, Ascend NPU, Apple MPS, and standard CPU execution paths [docs/source/installation.mdx:5-10](). Each backend integrates into the `supported_torch_devices` set and registers device-specific operator implementations through Python dispatch modules [bitsandbytes/__init__.py:25-71]().

For detailed breakdowns of backend status, hardware requirements, and dispatcher registration, see [Multi-backend Support](#2.3).

**Backend Extension System**
```mermaid
graph TD
    Init[""bitsandbytes.__init__""] --> SupportedDevices[""supported_torch_devices set""]
    SupportedDevices --> cuda[""'cuda' ""]
    SupportedDevices --> xpu[""'xpu' ""]
    SupportedDevices --> hpu[""'hpu' ""]
    SupportedDevices --> npu[""'npu' ""]
    SupportedDevices --> mps[""'mps' ""]
    SupportedDevices --> cpu[""'cpu' ""]
    Init --> ImportBackends[""_import_backends()""]
    ImportBackends --> ExternalBackends[""External backend packages""]
```
Sources: [bitsandbytes/__init__.py:25-71]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build-rocm.sh](.github/scripts/build-rocm.sh)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [README.md](README.md)
- [check_bnb_install.py](check_bnb_install.py)
- [docs/source/installation.mdx](docs/source/installation.mdx)

</details>



This page provides a comprehensive reference for installing `bitsandbytes` across different platforms and hardware configurations. It documents the three primary installation methods: PyPI packages, source compilation, and preview wheels from continuous integration.

For information about how the library detects hardware and loads native binaries at runtime, see [Dynamic Library Loading and Backend Detection](#2.2). For details on supported compute backends and their capabilities, see [Multi-backend Support](#2.3).

## Overview

The `bitsandbytes` package can be installed through three main channels:

| **Method** | **Use Case** | **Platforms** | **Build Required** |
|------------|--------------|---------------|-------------------|
| **PyPI** | Production use, standard configurations | All supported platforms | No |
| **Source compilation** | Custom configurations, older toolkits, development | Linux, Windows | Yes |
| **Preview wheels** | Testing unreleased features | Linux, Windows, macOS | No |

The installation process is managed by `setup.py`, which uses `setuptools` with a custom `BinaryDistribution` class [setup.py:15-17]() to indicate that the package contains compiled binaries. The build system integrates with CMake via `scikit-build-core` [setup.py:22-34]().

Sources: [setup.py:1-49](), [docs/source/installation.mdx:1-266]()

## System Requirements

All installation methods require:

- **Python:** >= 3.10
- **PyTorch:** >= 2.4

Platform-specific requirements are documented in the sections below.

Sources: [docs/source/installation.mdx:25-31]()

## Installation Flow Architecture

```mermaid
graph TB
    User["UserInstallationCommand"]
    
    subgraph "Installation Methods"
        PyPI["pipInstallBitsandbytes"]
        Source["pipInstallEditable"]
        Preview["pipInstallWheelURL"]
    end
    
    subgraph "Distribution Sources"
        PyPIRepo["PyPIRepository"]
        GitHubCI["GitHubReleasesCI"]
        LocalBuild["LocalCMakeBuild"]
    end
    
    subgraph "Package Components"
        PythonCode["PythonPackageFiles"]
        NativeLibs["NativeLibraries"]
        Metadata["PackageMetadataSetup"]
    end
    
    subgraph "Site-Packages Installation"
        InstallDir["SitePackagesDir"]
        PythonFiles["PythonModules"]
        LibFiles["Binaries"]
    end
    
    User --> PyPI
    User --> Source
    User --> Preview
    
    PyPI --> PyPIRepo
    Source --> LocalBuild
    Preview --> GitHubCI
    
    PyPIRepo --> PythonCode
    PyPIRepo --> NativeLibs
    GitHubCI --> PythonCode
    GitHubCI --> NativeLibs
    LocalBuild --> PythonCode
    LocalBuild --> NativeLibs
    
    PythonCode --> Metadata
    NativeLibs --> Metadata
    
    Metadata --> InstallDir
    InstallDir --> PythonFiles
    InstallDir --> LibFiles
```

Sources: [setup.py:1-49](), [docs/source/installation.mdx:1-266]()

## PyPI Installation

The primary installation method for production use is via PyPI, which provides pre-compiled binaries for multiple platforms and configurations.

### Installation Command

```bash
pip install bitsandbytes
```

This command installs the latest stable release with pre-built native libraries for the detected platform.

Sources: [docs/source/installation.mdx:63-67]()

### Platform-Specific Package Configurations

#### NVIDIA CUDA

The PyPI packages for CUDA include binaries compiled for multiple CUDA Toolkit versions and compute architectures.

| **Platform** | **CUDA Toolkit** | **Compiler** | **Compute Capabilities** | **glibc** |
|--------------|------------------|--------------|-------------------------|-----------|
| Linux x86-64 | 11.8 - 12.6 | GCC 11.2 | sm60, sm70, sm75, sm80, sm86, sm89, sm90 | 2.24 |
| Linux x86-64 | 12.8 - 12.9 | GCC 11.2 | sm70, sm75, sm80, sm86, sm89, sm90, sm100, sm120 | 2.24 |
| Linux x86-64 | 13.0 | GCC 11.2 | sm75, sm80, sm86, sm89, sm90, sm100, sm120 | 2.24 |
| Linux aarch64 | 11.8 - 12.6 | GCC 11.2 | sm75, sm80, sm90 | 2.24 |
| Linux aarch64 | 12.8 - 13.0 | GCC 11.2 | sm75, sm80, sm90, sm100, sm110, sm120, sm121 | 2.24 |
| Windows x86-64 | 11.8 - 12.6 | MSVC 19.43+ | sm50, sm60, sm75, sm80, sm86, sm89, sm90 | N/A |
| Windows x86-64 | 12.8 - 12.9 | MSVC 19.43+ | sm70, sm75, sm80, sm86, sm89, sm90, sm100, sm120 | N/A |
| Windows x86-64 | 13.0 | MSVC 19.43+ | sm75, sm80, sm86, sm89, sm90, sm100, sm120 | N/A |

**Compute capability requirements by feature:**

| **Feature** | **Minimum CC** | **Example Hardware** |
|-------------|----------------|---------------------|
| LLM.int8() | 7.5+ | Turing (RTX 20 series, T4) |
| 8-bit optimizers/quantization | 6.0+ | Pascal (GTX 10X0 series, P100) |
| NF4/FP4 quantization | 6.0+ | Pascal (GTX 10X0 series, P100) |

Sources: [docs/source/installation.mdx:44-60]()

#### AMD ROCm

ROCm support is available across CDNA and RDNA accelerators. PyPI packages include multiple ROCm architecture targets built via scripts like `.github/scripts/build-rocm.sh` [.github/scripts/build-rocm.sh:26-46]().

Sources: [.github/scripts/build-rocm.sh:26-46](), [docs/source/installation.mdx:1-266]()

#### Intel XPU

Intel XPU packages require PyTorch with XPU support and leverage oneAPI toolkits and SYCL/Triton integration.

Sources: [docs/source/installation.mdx:1-266]()

#### Intel Gaudi

Intel Gaudi packages support Gaudi2 and Gaudi3 accelerators through standard PyPI installation.

Sources: [docs/source/installation.mdx:1-266]()

#### CPU

CPU packages support AVX2+ instruction sets on x86-64, as well as ARM64 and macOS platforms.

Sources: [docs/source/installation.mdx:1-266]()

## Source Compilation

Source compilation allows customization for specific CUDA versions, compute architectures, or non-standard configurations.

### Build System Architecture

```mermaid
graph TB
    subgraph "SourceFiles"
        PythonSrc["PythonSourceFiles"]
        CUDASrc["CudaHipSyclSources"]
        CPPSrc["CppSourceFiles"]
        CMakeConfig["CMakeListsTxt"]
    end
    
    subgraph "BuildConfiguration"
        SetupPy["setup.py"]
        BinaryDist["BinaryDistribution"]
        ExtBuild["ExtBuildPy"]
    end
    
    subgraph "CMakeBuildProcess"
        CMakeCmd["CMakeConfigureCommand"]
        DetectToolkit["DetectToolkitOrSDK"]
        SetTargets["ComputeTargetsOrArchitectures"]
    end
    
    subgraph "Compilation"
        BuildCmd["CMakeBuildCommand"]
        Compiler["NvccHipccIcpxGcc"]
        LinkLibs["LinkSharedLibraries"]
    end
    
    subgraph "Installation"
        PipInstall["PipInstallEditable"]
        CopyFiles["CopyToSitePackages"]
        RuntimeLib["SharedLibraryBinary"]
    end
    
    PythonSrc --> SetupPy
    CUDASrc --> CMakeConfig
    CPPSrc --> CMakeConfig
    CMakeConfig --> SetupPy
    
    SetupPy --> BinaryDist
    BinaryDist --> ExtBuild
    ExtBuild --> CMakeCmd
    
    CMakeCmd --> DetectToolkit
    DetectToolkit --> SetTargets
    SetTargets --> BuildCmd
    
    BuildCmd --> Compiler
    Compiler --> LinkLibs
    LinkLibs --> PipInstall
    
    PipInstall --> CopyFiles
    CopyFiles --> RuntimeLib
```

Sources: [setup.py:1-49](), [docs/source/installation.mdx:69-116]()

### CUDA Compilation

#### Prerequisites

- **CMake:** >= 3.22.1
- **Python:** >= 3.10
- **CUDA Toolkit:** >= 11.8 (minimum supported)
- **Compiler:** GCC 11+ (Linux) or MSVC 19.43+ (Windows)

#### Linux Build Process

```bash
# Clone repository
git clone https://github.com/bitsandbytes-foundation/bitsandbytes.git && cd bitsandbytes/

# Configure CMake with CUDA backend
cmake -DCOMPUTE_BACKEND=cuda -S .

# Compile
make

# Install (use -e for editable/development install)
pip install -e .
```

Sources: [docs/source/installation.mdx:77-98]()

### Build Control via setup.py

The `setup.py` file defines the build process with several control mechanisms:

```mermaid
graph TB
    PipInstall["pip install -e ."]
    
    CheckEnv{{"BNB_SKIP_CMAKE Environment Check"}}
    
    SkipBuild["SkipCMakeBuildStep"]
    
    TryCMake["RunBuildCMakeCommand"]
    
    CheckScikit{{"ScikitBuildCoreCheck"}}
    
    RunCMake["ExecuteCMakeViaScikitBuild"]
    
    WarnNoCMake["FallbackWarningNoScikitBuild"]
    
    CopyPython["SuperRunCopyPythonFiles"]
    
    Complete["InstallationComplete"]
    
    PipInstall --> CheckEnv
    CheckEnv -->|"1/true/yes"| SkipBuild
    CheckEnv -->|"Not set/other"| TryCMake
    
    SkipBuild --> CopyPython
    
    TryCMake --> CheckScikit
    CheckScikit -->|"Installed"| RunCMake
    CheckScikit -->|"Not installed"| WarnNoCMake
    
    RunCMake --> CopyPython
    WarnNoCMake --> CopyPython
    
    CopyPython --> Complete
```

**Key components:**

- **`BinaryDistribution` class** [setup.py:15-17](): Marks the package as containing compiled extensions via `has_ext_modules()` returning `True`.
- **`ExtBuildPy` class** [setup.py:20-34](): Custom build command that invokes CMake before copying Python files.
- **`BNB_SKIP_CMAKE` environment variable** [setup.py:22](): Allows skipping CMake build for scenarios where binaries are pre-built or unavailable.
- **Version string** [setup.py:40](): Currently set to `"0.49.1.dev0"`.

Sources: [setup.py:1-49]()

## Preview Wheels from Continuous Integration

Preview wheels provide access to unreleased features and are built automatically by the CI/CD pipeline [.github/workflows/python-package.yml:1-191]() for every commit to the main branch.

The CI pipeline builds wheels for a comprehensive matrix of platforms and backends across CUDA, ROCm, XPU, and CPU [.github/workflows/python-package.yml:31-191]().

Sources: [.github/workflows/python-package.yml:1-191](), [docs/source/installation.mdx:233-265]()

## CUDA Toolkit Installation Helpers

For development and testing scenarios requiring specific CUDA versions, the repository provides helper scripts.

### install_cuda.py

The Python-based installer supports CUDA Toolkit versions 11.8 through 12.6, downloading installers from NVIDIA's CDN, performing silent installation, and optionally updating environment variables [install_cuda.py:1-101]().

Sources: [install_cuda.py:1-101](), [install_cuda.sh:1-61]()

### install_cuda.sh

The Bash-based installer provides equivalent functionality for automating CUDA toolkit setup on Linux environments [install_cuda.sh:1-61]().

Sources: [install_cuda.sh:1-61]()

## Installation Troubleshooting Flow

```mermaid
graph TB
    Install["pip install bitsandbytes"]
    
    ImportPkg["import bitsandbytes"]
    
    ImportSuccess{{"ImportSuccessful"}}
    
    CheckLib["LoadNativeLibraryBackend"]
    
    LibSuccess{{"NativeLibraryLoaded"}}
    
    Ready["ReadyToUse"]
    
    DiagCLI["python -m bitsandbytes"]
    
    ShowInfo["DisplayEnvironmentDiagnostics"]
    
    CheckError{{"AnalyzeErrorType"}}
    
    MissingDeps["MissingSharedLibrariesOrPath"]
    
    VersionMismatch["CudaVersionMismatch"]
    
    UnsupportedArch["UnsupportedComputeCapability"]
    
    Install --> ImportPkg
    ImportPkg --> ImportSuccess
    
    ImportSuccess -->|"Yes"| CheckLib
    ImportSuccess -->|"No"| DiagCLI
    
    CheckLib --> LibSuccess
    
    LibSuccess -->|"Yes"| Ready
    LibSuccess -->|"No"| DiagCLI
    
    DiagCLI --> ShowInfo
    ShowInfo --> CheckError
    
    CheckError --> MissingDeps
    CheckError --> VersionMismatch
    CheckError --> UnsupportedArch
```

Sources: [docs/source/installation.mdx:1-266]()

---

# Page: Dynamic Library Loading and Backend Detection

# Dynamic Library Loading and Backend Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/cextension.py](bitsandbytes/cextension.py)
- [bitsandbytes/consts.py](bitsandbytes/consts.py)
- [bitsandbytes/cuda_specs.py](bitsandbytes/cuda_specs.py)
- [bitsandbytes/diagnostics/__init__.py](bitsandbytes/diagnostics/__init__.py)
- [bitsandbytes/diagnostics/cuda.py](bitsandbytes/diagnostics/cuda.py)
- [bitsandbytes/diagnostics/utils.py](bitsandbytes/diagnostics/utils.py)
- [tests/test_cuda_setup_evaluator.py](tests/test_cuda_setup_evaluator.py)

</details>



This page explains how `bitsandbytes` detects hardware capabilities at import time and loads the appropriate platform-specific native library. The system supports multiple compute backends (CUDA, ROCm, XPU, CPU) and dynamically selects the correct shared library based on runtime hardware specifications, environment variables, and fallback rules.

Sources: [bitsandbytes/cextension.py:1-81](), [bitsandbytes/cuda_specs.py:12-79]()

## Backend Detection and Priority

At module initialization, `bitsandbytes` checks available compute capabilities through PyTorch to configure environment flags and determine the active execution context.

```mermaid
flowchart TD
    Import["import bitsandbytes"] --> CheckHIP{"torch.version.hip?"}
    CheckHIP -->|"exists"| SetROCm["HIP_ENVIRONMENT = True<br/>BNB_BACKEND = 'ROCm'"]
    CheckHIP -->|"None"| CheckCUDA{"torch.cuda.is_available()?"}
    CheckCUDA -->|"True"| SetCUDA["BNB_BACKEND = 'CUDA'"]
    CheckCUDA -->|"False"| CheckXPU{"torch._C._has_xpu?"}
    CheckXPU -->|"True"| SetXPU["BNB_BACKEND = 'XPU'"]
    CheckXPU -->|"False"| SetCPU["BNB_BACKEND = 'CPU'"]
    
    SetROCm --> GetRocmSpecs["get_rocm_gpu_arch()<br/>get_rocm_warpsize()"]
    SetCUDA --> GetCudaSpecs["get_cuda_specs()"]
    GetRocmSpecs --> LoadLib["get_native_library()"]
    GetCudaSpecs --> LoadLib
    SetXPU --> LoadLib
    SetCPU --> LoadLib
```

**Backend Detection Flow at Import Time**

Sources: [bitsandbytes/cextension.py:1-18](), [bitsandbytes/cuda_specs.py:55-80]()

## Native Library Path Resolution and Version Matching

The `get_cuda_bnb_library_path()` function resolves the appropriate shared library path for CUDA and ROCm environments [bitsandbytes/cextension.py:22-81](). When no environment override is set, it queries packaged libraries using a strict priority order within the same major version:

1. **Exact Version Match**: If a packaged library matches the runtime CUDA/ROCm major and minor version exactly, it is selected [bitsandbytes/cextension.py:26-27]().
2. **Backward Fallback (Same Major)**: If no exact match exists, it selects the highest packaged version strictly less than the runtime version within the same major version (e.g., runtime `12.9` falls back to packaged `12.8`) [bitsandbytes/cextension.py:28]().
3. **Forward Fallback (Same Major)**: If no lower version is available, it selects the lowest packaged version strictly greater than the runtime version within the same major version (e.g., runtime `12.0` falls back to packaged `12.1`) [bitsandbytes/cextension.py:29]().
4. **No Cross-Major Fallback**: If no same-major library exists, it returns a non-existent path reflecting the runtime version so the caller raises a clear "not found" error [bitsandbytes/cextension.py:30-31]().

```mermaid
flowchart TD
    Start["get_cuda_bnb_library_path(cuda_specs)"] --> CheckOverride{"override_value is not None?"}
    CheckOverride -->|"Yes"| ValidateDigits{"override_value.isdigit()?"}
    ValidateDigits -->|"Yes"| ReturnOverride["Return PACKAGE_DIR / library_name"]
    ValidateDigits -->|"No"| RaiseError["Raise RuntimeError"]
    
    CheckOverride -->|"No"| FindLibs["_find_cuda_libs(prefix, is_hip)"]
    FindLibs --> HasAvailable{"available dict non-empty?"}
    
    HasAvailable -->|"No"| ReturnExact["Return PACKAGE_DIR / exact_runtime_path"]
    HasAvailable -->|"Yes"| CheckExact{"runtime_version in available?"}
    
    CheckExact -->|"Yes"| ReturnMatch["Return available[runtime_version]"]
    CheckExact -->|"No"| CheckLower["Find lower versions in same major"]
    
    CheckLower --> HasLower{"lower list non-empty?"}
    HasLower -->|"Yes"| ReturnMaxLower["Return max(lower) and log warning"]
    HasLower -->|"No"| CheckHigher["Find higher versions in same major"]
    
    CheckHigher --> HasHigher{"higher_same list non-empty?"}
    HasHigher -->|"Yes"| ReturnMinHigher["Return min(higher_same) and log warning"]
    HasHigher -->|"No"| ReturnExact
```

**Library Version Selection Logic**

Sources: [bitsandbytes/cextension.py:22-81](), [tests/test_cuda_setup_evaluator.py:31-135]()

## Native Library Wrapper Classes

The loaded shared libraries are wrapped by specialized wrapper classes defined in `bitsandbytes.cextension` to handle function dispatches, method caching, and error safety.

```mermaid
classDiagram
    class BNBNativeLibrary {
        +_lib: ct.CDLL
        +compiled_with_cuda: bool = False
        +__init__(lib: ct.CDLL)
        +__getattr__(name)
        +__getitem__(item)
    }
    
    class CudaBNBNativeLibrary {
        +compiled_with_cuda: bool = True
        +__init__(lib: ct.CDLL)
    }
    
    class XpuBNBNativeLibrary {
        +__init__(lib: ct.CDLL)
    }
    
    class ErrorHandlerMockBNBNativeLibrary {
        +__init__(error_msg: str)
        +__getattr__(name)
    }
    
    BNBNativeLibrary <|-- CudaBNBNativeLibrary
    BNBNativeLibrary <|-- XpuBNBNativeLibrary
    BNBNativeLibrary <|-- ErrorHandlerMockBNBNativeLibrary
```

**Native Library Class Hierarchy**

- **`BNBNativeLibrary`**: Base wrapper class. Uses `functools.cache` on `__getattr__` to lookup native functions. If a method is missing (e.g., in a CPU-only build), calling it raises a `RuntimeError` explaining that the method is unavailable [bitsandbytes/cextension.py:83-107]().
- **`CudaBNBNativeLibrary`**: Inherits from `BNBNativeLibrary` with `compiled_with_cuda = True`. Configures `ctypes` return types for `lib.get_context` and `lib.cget_managed_ptr` as `ct.c_void_p` [bitsandbytes/cextension.py:109-117]().
- **`XpuBNBNativeLibrary`**: Specialized wrapper for Intel XPU native libraries supporting SYCL USM paged memory (`lib.cget_managed_ptr`) [bitsandbytes/cextension.py:118-126]().
- **`ErrorHandlerMockBNBNativeLibrary`**: Mock handler used as a fallback when native library loading fails, deferring errors until specific methods are invoked [bitsandbytes/cextension.py:171-179]().

Sources: [bitsandbytes/cextension.py:83-179]()

## Environment Variable Overrides

Automatic version resolution can be bypassed using explicit environment variables:
- **`BNB_CUDA_VERSION`**: When set (e.g., `BNB_CUDA_VERSION=124`), forces the loading of `libbitsandbytes_cuda124.so` regardless of the detected PyTorch CUDA version [bitsandbytes/cextension.py:40-51](). Must consist of digits only [bitsandbytes/cextension.py:43-44]().
- **`BNB_ROCM_VERSION`**: When set in a ROCm environment, forces the loading of the corresponding ROCm binary (e.g., `libbitsandbytes_rocm72.so`) [bitsandbytes/cextension.py:38-51]().

Sources: [bitsandbytes/cextension.py:36-51](), [tests/test_cuda_setup_evaluator.py:108-135]()

---

# Page: Multi-backend Support

# Multi-backend Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/_ops.py](bitsandbytes/_ops.py)
- [bitsandbytes/backends/__init__.py](bitsandbytes/backends/__init__.py)
- [bitsandbytes/backends/cpu/__init__.py](bitsandbytes/backends/cpu/__init__.py)
- [bitsandbytes/backends/cpu/ops.py](bitsandbytes/backends/cpu/ops.py)
- [bitsandbytes/backends/cuda/__init__.py](bitsandbytes/backends/cuda/__init__.py)
- [bitsandbytes/backends/cuda/ops.py](bitsandbytes/backends/cuda/ops.py)
- [bitsandbytes/backends/default/__init__.py](bitsandbytes/backends/default/__init__.py)
- [bitsandbytes/backends/default/ops.py](bitsandbytes/backends/default/ops.py)
- [bitsandbytes/backends/hpu/ops.py](bitsandbytes/backends/hpu/ops.py)
- [bitsandbytes/backends/mps/__init__.py](bitsandbytes/backends/mps/__init__.py)
- [bitsandbytes/backends/mps/ops.py](bitsandbytes/backends/mps/ops.py)
- [bitsandbytes/backends/triton/kernels_optim.py](bitsandbytes/backends/triton/kernels_optim.py)
- [bitsandbytes/backends/triton/ops.py](bitsandbytes/backends/triton/ops.py)
- [bitsandbytes/backends/utils.py](bitsandbytes/backends/utils.py)
- [bitsandbytes/backends/xpu/ops.py](bitsandbytes/backends/xpu/ops.py)

</details>



This page documents the multi-backend support architecture of bitsandbytes. The system enables execution across diverse hardware compute backends—including CUDA, ROCm (via CUDA/HIP compatibility), Intel XPU, Apple Silicon (MPS), Habana HPU, and CPUs—while preserving a unified high-level Python API through PyTorch's custom operator registration system.

## Backend Architecture and Dispatch Registration

The multi-backend framework relies on PyTorch's operator library infrastructure (`torch.library`). Operations are declared centrally with type signatures and fake tensor implementations for shape and dtype propagation, and then backend-specific implementations are registered dynamically using backend keys (`cuda`, `cpu`, `xpu`, `mps`, `hpu`, `triton`, and `default`) [bitsandbytes/_ops.py:1-196](), [bitsandbytes/backends/cuda/ops.py:78-87](), [bitsandbytes/backends/cpu/ops.py:28-34](), [bitsandbytes/backends/xpu/ops.py:22-28](), [bitsandbytes/backends/mps/ops.py:84-88](), [bitsandbytes/backends/hpu/ops.py:19-27]().

```mermaid
graph TB
    subgraph "OperationDefinition"
        OP_DEF["torch.library.define()<br/>bitsandbytes::int8_linear_matmul<br/>bitsandbytes::dequantize_4bit"]
        FAKE_REG["@register_fake<br/>Signature Validation<br/>Dynamic Shape Prop"]
    end
    
    subgraph "BackendRegistration"
        REG_CUDA["@register_kernel(..., 'cuda')<br/>bitsandbytes/backends/cuda/ops.py"]
        REG_CPU["@register_kernel(..., 'cpu')<br/>bitsandbytes/backends/cpu/ops.py"]
        REG_XPU["@register_kernel(..., 'xpu')<br/>bitsandbytes/backends/xpu/ops.py"]
        REG_MPS["@register_kernel(..., 'mps')<br/>bitsandbytes/backends/mps/ops.py"]
        REG_HPU["@register_kernel(..., 'hpu')<br/>bitsandbytes/backends/hpu/ops.py"]
        REG_DEF["@register_kernel(..., 'default')<br/>bitsandbytes/backends/default/ops.py"]
    end
    
    subgraph "RuntimeExecution"
        DISPATCH["torch.ops.bitsandbytes.*<br/>Automatic Dispatch by Device"]
    end
    
    OP_DEF --> FAKE_REG
    FAKE_REG --> REG_CUDA
    FAKE_REG --> REG_CPU
    FAKE_REG --> REG_XPU
    FAKE_REG --> REG_MPS
    FAKE_REG --> REG_HPU
    FAKE_REG --> REG_DEF
    
    REG_CUDA --> DISPATCH
    REG_CPU --> DISPATCH
    REG_XPU --> DISPATCH
    REG_MPS --> DISPATCH
    REG_HPU --> DISPATCH
    REG_DEF --> DISPATCH
```

Sources: [bitsandbytes/_ops.py:1-196](), [bitsandbytes/backends/cuda/ops.py:78-87](), [bitsandbytes/backends/cpu/ops.py:28-34](), [bitsandbytes/backends/xpu/ops.py:22-28](), [bitsandbytes/backends/mps/ops.py:84-88](), [bitsandbytes/backends/hpu/ops.py:19-27](), [bitsandbytes/backends/default/ops.py:38-62]()

## Supported Compute Backends

bitsandbytes defines specialized execution paths for several hardware backends, optimized via custom C++/CUDA extensions, SYCL kernels, Triton JIT scripts, or hardware-specific PyTorch extension libraries.

### CUDA and ROCm Backend

The CUDA backend represents the reference implementation, offering complete support for all quantization algorithms, 4-bit/8-bit GEMM operations, vectorwise and blockwise quantization, and cuBLASLt integration [bitsandbytes/backends/cuda/ops.py:1-189](). Through HIP translation layers, the ROCm platform leverages these same C++ extension entry points (`lib.cigemmlt_32`, `lib.cdequantize_blockwise_fp16_nf4`, etc.) [bitsandbytes/backends/cuda/ops.py:24-66]().

```mermaid
graph TB
    subgraph "CUDAOpLayer"
        C_MATMUL["_int8_linear_matmul_impl<br/>bitsandbytes/backends/cuda/ops.py"]
        C_DEQUANT["cdequantize_blockwise_*<br/>bitsandbytes/backends/cuda/ops.py"]
    end
    
    subgraph "NativeInterface"
        CTYPES_SETUP["_setup_ctypes()<br/>ctypes bindings to lib"]
        CUBLAS_CTX["CUBLAS_Context<br/>cuBLASLt handle pooling"]
    end
    
    subgraph "HardwareExecution"
        GPU_KERNELS["ops.cu / CUDA Kernels<br/>sm50-sm120 execution"]
    end
    
    C_MATMUL --> CTYPES_SETUP
    C_DEQUANT --> CTYPES_SETUP
    CTYPES_SETUP --> CUBLAS_CTX
    CUBLAS_CTX --> GPU_KERNELS
```

Sources: [bitsandbytes/backends/cuda/ops.py:16-168]()

### CPU Backend

The CPU backend provides optimized execution paths using AVX-512 extensions and PyTorch's native integer matrix multiplication (`torch._int_mm`) [bitsandbytes/backends/cpu/ops.py:17-34](). Native routines such as `lib.cquantize_blockwise_cpu_fp32` and `lib.cdequantize_blockwise_cpu_fp32` are invoked via ctypes when processing blockwise quantization over floating-point tensors [bitsandbytes/backends/cpu/ops.py:38-127]().

```mermaid
graph TB
    subgraph "CPUOpLayer"
        CPU_INT_MM["int8_linear_matmul<br/>torch._int_mm<br/>bitsandbytes/backends/cpu/ops.py"]
        CPU_QUANT["quantize_blockwise<br/>lib.cquantize_blockwise_cpu_fp32<br/>bitsandbytes/backends/cpu/ops.py"]
    end
    
    subgraph "CPUHardwareChecks"
        AVX_CHECK["_has_avx512<br/>torch.backends.cpu.get_cpu_capability()"]
        TORCH_VER_CHECK["torch.__version__ >= (2, 6)"]
    end
    
    CPU_INT_MM --> TORCH_VER_CHECK
    TORCH_VER_CHECK --> AVX_CHECK
    CPU_QUANT --> AVX_CHECK
```

Sources: [bitsandbytes/backends/cpu/ops.py:17-127]()

### XPU Backend (Intel GPUs)

The Intel XPU backend interfaces with Intel Extension for PyTorch (IPEX) and SYCL native libraries (`lib.cdequantize_blockwise_bf16_nf4`, etc.) [bitsandbytes/backends/xpu/ops.py:30-86](). Additionally, when Triton is available, experimental kernels from `bitsandbytes/backends/triton/ops.py` are registered for `quantize_blockwise`, `quantize_4bit`, and optimizer updates [bitsandbytes/backends/xpu/ops.py:214-223]().

```mermaid
graph TB
    subgraph "XPUOpLayer"
        XPU_DEQ["_dequantize_4bit_impl<br/>lib.cdequantize_blockwise_*<br/>bitsandbytes/backends/xpu/ops.py"]
        XPU_GEMM["gemm_4bit<br/>_gemv_4bit_impl<br/>bitsandbytes/backends/xpu/ops.py"]
    end
    
    subgraph "TritonXPUFallback"
        TRITON_OPS["bitsandbytes/backends/triton/ops.py<br/>quantize_blockwise<br/>optimizer_update_8bit_blockwise"]
    end
    
    XPU_DEQ --> XPU_GEMM
    TRITON_OPS --> XPU_GEMM
```

Sources: [bitsandbytes/backends/xpu/ops.py:30-223](), [bitsandbytes/backends/triton/ops.py:17-189]()

### MPS Backend (Apple Silicon)

The MPS backend handles macOS execution by lazily attempting to load Hub-provided community kernels (`kernels-community/bitsandbytes-mps`) for block sizes such as 64, 128, 256, and 512 [bitsandbytes/backends/mps/ops.py:36-49](). On older macOS versions or unsupported configurations, it falls back to pure PyTorch implementations and optimized torch.compile routines (`_quantize_blockwise_compute`, `_quantize_4bit_compute`) [bitsandbytes/backends/mps/ops.py:32-142]().

```mermaid
graph TB
    subgraph "MPSOpLayer"
        MPS_QUANT["quantize_4bit<br/>bitsandbytes/backends/mps/ops.py"]
        MPS_DEQ["dequantize_4bit<br/>bitsandbytes/backends/mps/ops.py"]
    end
    
    subgraph "KernelLoading"
        GET_KERNEL["_get_kernel()<br/>kernels-community/bitsandbytes-mps"]
        FALLBACK_COMP["_quantize_4bit_fallback<br/>_quantize_4bit_compute"]
    end
    
    MPS_QUANT --> GET_KERNEL
    GET_KERNEL --> FALLBACK_COMP
    MPS_DEQ --> GET_KERNEL
```

Sources: [bitsandbytes/backends/mps/ops.py:36-191]()

### HPU Backend (Habana Gaudi)

The Habana HPU backend provides specialized support for NF4 dequantization via `torch.ops.hpu.dequantize_nf4` [bitsandbytes/backends/hpu/ops.py:19-53](). It manages compression format differences across Gaudi software versions using `_reverse_4bit_compress_format` [bitsandbytes/backends/hpu/ops.py:12-16]().

```mermaid
graph TB
    subgraph "HPUOpLayer"
        HPU_DEQ["dequantize_4bit<br/>bitsandbytes/backends/hpu/ops.py"]
    end
    
    subgraph "GaudiHelpers"
        GAUDI_VER["GAUDI_SW_VER<br/>get_gaudi_sw_version()"]
        COMPRESS_FMT["_reverse_4bit_compress_format()"]
    end
    
    subgraph "NativeHPUOp"
        TORCH_HPU["torch.ops.hpu.dequantize_nf4"]
    end
    
    HPU_DEQ --> GAUDI_VER
    GAUDI_VER --> COMPRESS_FMT
    COMPRESS_FMT --> TORCH_HPU
```

Sources: [bitsandbytes/backends/hpu/ops.py:12-53](), [bitsandbytes/backends/utils.py:78-94]()

### Default Backend

The default backend implements platform-agnostic, pure PyTorch fallback functions (such as `_int8_linear_matmul_impl`, `quantize_blockwise`, and `int8_mm_dequant`) decorated with `_try_torch_compile` to ensure compatibility when hardware-specific C++ extensions are unavailable [bitsandbytes/backends/default/ops.py:12-140]().

Sources: [bitsandbytes/backends/default/ops.py:12-140]()

## Operation Coverage Summary

| Operation | CUDA / ROCm | CPU | XPU | MPS | HPU | Default |
|-----------|-------------|-----|-----|-----|-----|---------|
| `int8_linear_matmul` | ✅ Full (cuBLASLt) | ✅ (torch._int_mm) | ✅ (torch._int_mm) | ❌ | ❌ | ✅ (FP32 fallback) |
| `quantize_4bit` | ✅ Full | ❌ | ✅ (Triton) | ✅ (Hub/Fallback) | ❌ | ✅ (Pure PyTorch) |
| `dequantize_4bit` | ✅ Full | ✅ (AVX512/Fallback) | ✅ (IPEX/Triton) | ✅ (Hub/Fallback) | ✅ (NF4 only) | ✅ (Pure PyTorch) |
| `gemv_4bit` | ✅ Optimized | ❌ | ✅ (Triton/Naive) | ✅ | ❌ | ✅ (Linear fallback) |
| `quantize_blockwise` | ✅ Full | ✅ (FP32/BF16/FP16) | ✅ (Triton) | ✅ (Compiled) | ❌ | ✅ (Pure PyTorch) |
| `dequantize_blockwise` | ✅ Full | ✅ (FP32/BF16/FP16) | ✅ (IPEX) | ✅ | ❌ | ✅ (Pure PyTorch) |
| `optimizer_update_8bit_blockwise` | ✅ Full | ❌ | ✅ (Triton) | ❌ | ❌ | ✅ (PyTorch optimizer) |

Sources: [bitsandbytes/backends/cuda/ops.py:24-66](), [bitsandbytes/backends/cpu/ops.py:28-137](), [bitsandbytes/backends/xpu/ops.py:22-223](), [bitsandbytes/backends/mps/ops.py:84-191](), [bitsandbytes/backends/hpu/ops.py:19-53](), [bitsandbytes/backends/default/ops.py:38-140]()

---

# Page: Core Quantization System

# Core Quantization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/functional.py](bitsandbytes/functional.py)
- [tests/test_functional.py](tests/test_functional.py)

</details>



## Purpose and Scope

The Core Quantization System provides the functional foundation of bitsandbytes, exposing low-level quantization primitives, state containers, specialized matrix multiplication routines, and optimizer update functions. This system bridges full-precision PyTorch tensors and memory-efficient quantized representations across supported compute backends.

Since this is a parent page, it provides a high-level architectural overview. Detailed explanations of specific operations, state management, matrix math, and optimizer routines are covered in the child pages below:
- **Quantization and Dequantization Operations** ([Quantization and Dequantization Operations](#3.1)): Primary quantization/dequantization functions including blockwise, 4-bit (NF4/FP4), and 8-bit variants.
- **QuantState and State Management** ([QuantState and State Management](#3.2)): Encapsulation of quantization metadata, device placement, and serialization/deserialization.
- **Matrix Operations with Quantized Data** ([Matrix Operations with Quantized Data](#3.3)): Specialized matrix multiplication functions including `gemv_4bit`, `igemm`, and sparse routines.
- **Optimizer Update Functions** ([Optimizer Update Functions](#3.4)): Low-level optimizer update routines for 32-bit and 8-bit optimizer states.

```mermaid
graph TB
    subgraph "Core Quantization System"
        A["Input Tensors"] --> B["Quantization & Dequantization Operations (3.1)"]
        B --> C["QuantState & State Management (3.2)"]
        C --> D["Matrix Operations (3.3)"]
        C --> E["Optimizer Update Functions (3.4)"]
    end
    
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```
**Core Quantization System Overview**

Sources: [bitsandbytes/functional.py:1-20]()

## 3.1 Quantization and Dequantization Operations

The quantization core implements algorithms for converting high-precision floating-point tensors (`torch.float32`, `torch.float16`, `torch.bfloat16`) into compact quantized representations (`torch.int8`, `torch.uint8`, or packed 4-bit formats). Key schemes include blockwise quantization, 4-bit NormalFloat (`nf4`), and 4-bit Float (`fp4`), alongside custom dynamic and linear quantization maps.

These operations utilize specialized lookup tables and scaling factors computed per block to minimize quantization error. For comprehensive documentation on blockwise routines, 4-bit variants, and dequantization pathways, see [Quantization and Dequantization Operations](#3.1).

Sources: [bitsandbytes/functional.py:150-185](), [tests/test_functional.py:130-170]()

## 3.2 QuantState and State Management

Quantization metadata—such as absolute maximum values (`absmax`), block sizes, quantization maps, and nested quantization states—is managed via the `QuantState` class. `QuantState` serves as the container that travels alongside quantized tensors to enable accurate dequantization and matmul operations.

The state management system supports recursive nesting (double quantization) to compress statistics further, as well as serialization to dictionaries and device transfer routines. For details on `QuantState` attributes, device placement, and serialization helpers, see [QuantState and State Management](#3.2).

Sources: [bitsandbytes/functional.py:460-550]()

## 3.3 Matrix Operations with Quantized Data

To accelerate neural network inference and training without full dequantization, bitsandbytes provides specialized low-level matrix multiplication primitives. These include 4-bit matrix-vector products (`gemv_4bit`), integer matrix multiplication (`igemm`), and dequantization-integrated matmul operations.

These functions interact directly with native compute kernels or through dispatch mechanisms to execute high-performance linear algebra on compressed data. For detailed documentation on 4-bit and 8-bit matmul functions, see [Matrix Operations with Quantized Data](#3.3).

Sources: [bitsandbytes/functional.py:1619-1673]()

## 3.4 Optimizer Update Functions

Memory-efficient training in bitsandbytes relies on low-level C++/CUDA kernels that perform optimizer updates directly on 8-bit quantized optimizer states (such as Adam, Lion, and RMSprop) combined with 32-bit master weights or gradients. 

These routines minimize memory overhead by storing optimizer states in 8-bit format while maintaining numerical stability through blockwise quantization and paged memory allocation. For details on the low-level update routines and paged optimizer primitives, see [Optimizer Update Functions](#3.4).

Sources: [bitsandbytes/functional.py:25-47]()

---

# Page: Quantization and Dequantization Operations

# Quantization and Dequantization Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/functional.py](bitsandbytes/functional.py)
- [tests/test_functional.py](tests/test_functional.py)

</details>



This page documents the core quantization and dequantization functions in the `bitsandbytes.functional` module. These operations convert between full-precision tensors and quantized representations, forming the foundation for quantized neural network layers and optimizers. For high-level module interfaces, see page 4. For quantization state management, see page 3.2.

## Overview

The bitsandbytes quantization system provides multiple quantization schemes with different precision levels and optimization characteristics:

```mermaid
graph TD
    A["torch.Tensor<br/>(float32/float16/bfloat16)"] --> Q4["F.quantize_4bit()"]
    A --> Q8["F.quantize_blockwise()"]
    A --> QI8["F.int8_vectorwise_quant()"]
    
    Q4 --> Q4_CONV["F.quantize_nf4()<br/>F.quantize_fp4()"]
    Q4 --> Q4_TYPES["F.get_4bit_type()<br/>• nf4, fp4, af4, int4"]
    Q8 --> Q8_MAPS["Map Creation<br/>• F.create_dynamic_map()<br/>• F.create_linear_map()<br/>• F.create_normal_map()"]
    
    Q4 --> DQ4["F.dequantize_4bit()"]
    Q8 --> DQ8["F.dequantize_blockwise()"]
    QI8 --> DQI8["F.int8_vectorwise_dequant()"]
    
    Q4_CONV --> DQ4_CONV["F.dequantize_nf4()<br/>F.dequantize_fp4()"]
    
    DQ4 --> FP_OUT["torch.Tensor<br/>(original dtype)"]
    DQ8 --> FP_OUT
    DQI8 --> FP_OUT
    DQ4_CONV --> FP_OUT
    
    Q4 --> STATE["QuantState<br/>functional.py:460-634"]
    Q8 --> STATE
    STATE --> DQ4
    STATE --> DQ8
```
Sources: [bitsandbytes/functional.py:570-638](), [bitsandbytes/functional.py:641-716](), [bitsandbytes/functional.py:826-904](), [bitsandbytes/functional.py:931-1005]()

**Core Quantization Functions:**
- `F.quantize_4bit()` / `F.dequantize_4bit()` - 4-bit quantization with NF4/FP4 types
- `F.quantize_blockwise()` / `F.dequantize_blockwise()` - 8-bit blockwise quantization  
- `F.int8_vectorwise_quant()` / `F.int8_vectorwise_dequant()` - LLM.int8() vector-wise quantization

Sources: [bitsandbytes/functional.py:570-638](), [bitsandbytes/functional.py:641-716](), [bitsandbytes/functional.py:826-904](), [bitsandbytes/functional.py:931-1005]()

## 4-bit Quantization Operations

4-bit quantization reduces memory usage by 75% compared to float16, using specialized data types optimized for neural network weights.

### Core 4-bit Functions

```mermaid
graph LR
    A["Input Tensor<br/>(float16/32/bf16)"] --> QA["quantize_4bit()"]
    QA --> QB["Quantized Tensor<br/>(uint8 packed)"]
    QA --> QS["QuantState<br/>• absmax scales<br/>• quant_type<br/>• blocksize<br/>• shape"]
    
    QB --> DQ["dequantize_4bit()"]
    QS --> DQ
    DQ --> OUT["Output Tensor<br/>(original dtype)"]
    
    subgraph "4-bit Types"
        NF4["NF4<br/>Normal Float 4<br/>QLoRA optimized"]
        FP4["FP4<br/>Float Point 4<br/>E2M1 format"] 
        AF4["AF4<br/>Abnormal Float 4<br/>Block-size specific"]
        INT4["INT4<br/>Signed integer"]
    end
    
    QA --> NF4
    QA --> FP4  
    QA --> AF4
    QA --> INT4
```
Sources: [bitsandbytes/functional.py:826-904](), [bitsandbytes/functional.py:931-1005]()

**Primary Functions:**
```python
def quantize_4bit(
    A: torch.Tensor,
    absmax: Optional[torch.Tensor] = None,
    out: Optional[torch.Tensor] = None,
    blocksize: int = 64,  # 128 on ROCm
    compress_statistics: bool = False,
    quant_type: str = "fp4",  # "nf4" or "fp4"
    quant_storage: torch.dtype = torch.uint8,
) -> tuple[torch.Tensor, QuantState]

def dequantize_4bit(
    A: torch.Tensor,
    quant_state: Optional[QuantState] = None,
    absmax: Optional[torch.Tensor] = None,
    out: Optional[torch.Tensor] = None,
    blocksize: Optional[int] = None,
    quant_type: str = "fp4",
) -> torch.Tensor
```
Sources: [bitsandbytes/functional.py:826-904](), [bitsandbytes/functional.py:931-1005]()

**Convenience Wrappers:**
- `quantize_nf4()` / `dequantize_nf4()` - Call `quantize_4bit` with `quant_type="nf4"`
- `quantize_fp4()` / `dequantize_fp4()` - Call `quantize_4bit` with `quant_type="fp4"`

Sources: [bitsandbytes/functional.py:813-823](), [bitsandbytes/functional.py:907-928]()

### 4-bit Data Types

The `get_4bit_type()` function creates quantization lookup tables for different 4-bit formats:

| Type | Description | Use Case | Value Range |
|------|-------------|----------|-------------|
| `nf4` | Normal Float 4 - optimized for normal distribution | QLoRA fine-tuning | 16 non-linear values |
| `fp4` | Float Point 4 - E2M1 IEEE-like format | General quantization | 16 values with sign/exp/mantissa |
| `af4` | Abnormal Float 4 - blocksize-optimized | Specific block sizes | 16 optimized values |
| `int4` | 4-bit signed integer | Simple quantization | -7 to 7 |

**NF4 Quantization Values:** The NF4 format uses 16 carefully chosen values that partition the normal distribution into equal probability bins.

**Code Example:**
```python
import torch
import bitsandbytes.functional as F

# Get NF4 quantization map
nf4_code = F.get_4bit_type("nf4", device="cuda")
# Returns tensor with 16 values optimized for normal distribution

# Get FP4 quantization map
fp4_code = F.get_4bit_type("fp4", device="cuda")
# Returns tensor with 16 values in E2M1 floating-point format
```
Sources: [bitsandbytes/functional.py:718-797]()

## 8-bit Blockwise Quantization

Blockwise quantization divides tensors into blocks and quantizes each block independently, providing better preservation of local statistics.

```mermaid
graph TD
    INPUT["Input Tensor<br/>Shape: [M, N]"] --> BLOCKS["Divide into Blocks<br/>blocksize=4096"]
    BLOCKS --> ABSMAX["Compute Block Absmax<br/>per-block scaling"]
    BLOCKS --> QUANT_MAP["Apply Quantization Map<br/>dynamic/linear/fp8"]
    
    ABSMAX --> QSTATE["QuantState<br/>• absmax: [num_blocks]<br/>• code: quantization map<br/>• blocksize: 4096<br/>• dtype: original type"]
    QUANT_MAP --> QTENSOR["Quantized Tensor<br/>uint8 values"]
    
    QTENSOR --> DEQUANT["dequantize_blockwise()"]
    QSTATE --> DEQUANT
    DEQUANT --> OUTPUT["Reconstructed Tensor<br/>original dtype"]
    
    subgraph "Nested Quantization"
        QSTATE --> NESTED["compress_statistics=True"]
        NESTED --> ABSMAX_Q["Quantize absmax values<br/>Second-level quantization"]
    end
```
Sources: [bitsandbytes/functional.py:570-638](), [bitsandbytes/functional.py:641-716]()

**Function Signatures:**
```python
def quantize_blockwise(
    A: torch.Tensor,
    code: Optional[torch.Tensor] = None,
    absmax: Optional[torch.Tensor] = None,
    out: Optional[torch.Tensor] = None,
    blocksize: int = 4096,
    nested: bool = False,
) -> tuple[torch.Tensor, QuantState]

def dequantize_blockwise(
    A: torch.Tensor,
    quant_state: Optional[QuantState] = None,
    absmax: Optional[torch.Tensor] = None,
    code: Optional[torch.Tensor] = None,
    out: Optional[torch.Tensor] = None,
    blocksize: int = 4096,
    nested: bool = False,
) -> torch.Tensor
```
Sources: [bitsandbytes/functional.py:570-638](), [bitsandbytes/functional.py:641-716]()

**Key Parameters:**
- `blocksize`: Block size for quantization - valid values are 64, 128, 256, 512, 1024, 2048, 4096
- `nested`: Whether to additionally quantize the absmax scaling factors (reduces memory)
- `code`: Optional quantization map tensor (defaults to `create_dynamic_map()`)
- `out`: Pre-allocated output tensor for in-place operation

**Default Behavior:** When `code=None`, uses dynamic quantization map via `name2qmap["dynamic"]` cache.

Sources: [bitsandbytes/functional.py:570-638](), [bitsandbytes/functional.py:641-716]()

## LLM.int8() Vectorwise Quantization

LLM.int8() implements the quantization scheme from the [LLM.int8() paper](https://arxiv.org/abs/2208.07339), designed specifically for large language model inference.

```mermaid
graph LR
    A["Input Matrix<br/>[M, N] float16"] --> THRESH["Outlier Detection<br/>threshold-based"]
    THRESH --> SPLIT["Split Tensor"]
    
    SPLIT --> OUTLIERS["Outlier Features<br/>keep in fp16"]
    SPLIT --> REGULAR["Regular Features<br/>quantize to int8"]
    
    REGULAR --> VQUANT["int8_vectorwise_quant()"]
    VQUANT --> INT8["INT8 Tensor<br/>[-127, 127]"]
    VQUANT --> SCALES["Quantization Scales<br/>per-row/column"]
    
    INT8 --> MATMUL["int8_linear_matmul()"]
    SCALES --> DEQUANT["int8_mm_dequant()"]
    MATMUL --> DEQUANT
    
    OUTLIERS --> FP16_MATMUL["FP16 Matrix Multiply"]
    DEQUANT --> COMBINE["Combine Results"]
    FP16_MATMUL --> COMBINE
    COMBINE --> OUTPUT["Final Output"]
```
Sources: [bitsandbytes/functional.py:1810]()

**Core Functions:**
```python
def int8_vectorwise_quant(
    A: torch.Tensor,
    threshold: float = 0.0,
) -> tuple[torch.Tensor, torch.Tensor, Optional[torch.Tensor]]
# Returns: (quantized_tensor, stats, outlier_cols)

def int8_vectorwise_dequant(
    A: torch.Tensor,
    stats: torch.Tensor,
) -> torch.Tensor

def int8_double_quant(
    A: torch.Tensor,
    col_stats: Optional[torch.Tensor] = None,
    row_stats: Optional[torch.Tensor] = None,
    out_col: Optional[torch.Tensor] = None,
    out_row: Optional[torch.Tensor] = None,
    threshold: float = 0.0,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor, Optional[torch.Tensor]]
# Returns: (out_row, out_col, row_stats, col_stats, outlier_cols)
```
Sources: [bitsandbytes/functional.py:1810]()

**Outlier Handling:** When `threshold > 0.0`, values with absolute magnitude >= threshold are marked as outliers and returned separately via `outlier_cols` indices. These are processed in full precision.

Sources: [bitsandbytes/functional.py:1810]()

## Quantization Map Creation

Quantization maps define the mapping between floating-point ranges and discrete quantization levels.

```mermaid
graph TD
    MAPS["Quantization Map Types"] --> DYNAMIC["create_dynamic_map()<br/>Exponential + Linear"]
    MAPS --> LINEAR["create_linear_map()<br/>Uniform spacing"]  
    MAPS --> NORMAL["create_normal_map()<br/>Normal distribution"]
    MAPS --> FP8["create_fp8_map()<br/>IEEE-like floating point"]
    
    DYNAMIC --> PARAMS_D["Parameters:<br/>• signed: bool<br/>• max_exponent_bits: 7<br/>• total_bits: 8"]
    LINEAR --> PARAMS_L["Parameters:<br/>• signed: bool<br/>• total_bits: 8<br/>• add_zero: bool"]
    NORMAL --> PARAMS_N["Parameters:<br/>• offset: 0.9677083<br/>• use_extra_value: bool"]
    FP8 --> PARAMS_F["Parameters:<br/>• exponent_bits: 5<br/>• precision_bits: 2<br/>• total_bits: 8"]
    
    PARAMS_D --> OUTPUT_MAP["256-element tensor<br/>Quantization lookup table"]
    PARAMS_L --> OUTPUT_MAP
    PARAMS_N --> OUTPUT_MAP  
    PARAMS_F --> OUTPUT_MAP
```
Sources: [bitsandbytes/functional.py:190-332]()

**Map Types:**
- **Dynamic**: Combines exponential and linear regions for better dynamic range
- **Linear**: Uniform quantization levels across the input range
- **Normal**: Optimized for normally distributed data (like neural network weights)
- **FP8**: IEEE-style floating point with configurable exponent/mantissa bits

**Function Signatures:**
```python
def create_dynamic_map(
    signed: bool = True,
    max_exponent_bits: int = 7,
    total_bits: int = 8,
) -> torch.Tensor

def create_linear_map(
    signed: bool = True,
    total_bits: int = 8,
    add_zero: bool = True,
) -> torch.Tensor

def create_normal_map(
    offset: float = 0.9677083,
    use_extra_value: bool = True,
) -> torch.Tensor

def create_fp8_map(
    signed: bool = True,
    exponent_bits: int = 5,
    precision_bits: int = 2,
    total_bits: int = 8,
) -> torch.Tensor
```
Sources: [bitsandbytes/functional.py:190-332]()

**Usage:** These functions are called internally by quantization operations or can be used to create custom quantization schemes. The returned 256-element tensor maps uint8 indices to their dequantized floating-point values.

Sources: [bitsandbytes/functional.py:190-332]()

## QuantState Management

The `QuantState` class encapsulates all metadata needed to dequantize tensors, supporting serialization and device movement.

```mermaid
classDiagram
    class QuantState {
        +Tensor absmax
        +Tensor code  
        +tuple shape
        +dtype dtype
        +int blocksize
        +str quant_type
        +Tensor offset
        +QuantState state2
        +bool nested
        
        +__init__(absmax, shape, code, blocksize, quant_type, dtype, offset, state2)
        +from_dict(qs_dict, device) QuantState
        +as_dict(packed=False) dict
        +to(device) void
        +__getitem__(idx) any
        +__eq__(other) bool
    }
    
    class NestedQuantState {
        +QuantState state2
        +Tensor offset
        +bool nested=True
    }
    
    QuantState --> NestedQuantState : "compress_statistics=True"
```
Sources: [bitsandbytes/functional.py:393-567]()

**Key Features:**
- **Serialization**: `as_dict()` and `from_dict()` for saving/loading quantized models
- **Device Movement**: `to(device)` moves all tensors to target device
- **Backward Compatibility**: `__getitem__()` supports legacy list-based access
- **Nested Quantization**: Supports second-level quantization of statistics

**Class Definition:**
```python
class QuantState:
    valid_quant_types = ("fp4", "nf4")
    valid_qs_type_keys = ["bitsandbytes__fp4", "bitsandbytes__nf4"]
    
    def __init__(self, absmax, shape=None, code=None, blocksize=None,
                 quant_type=None, dtype=None, offset=None, state2=None):
        self.absmax = absmax        # Scaling factors per block
        self.shape = shape          # Original tensor shape
        self.code = code            # Quantization map
        self.dtype = dtype          # Original dtype
        self.blocksize = blocksize  # Block size used
        self.quant_type = quant_type # "nf4" or "fp4"
        self.offset = offset        # For nested quantization
        self.state2 = state2        # Nested QuantState
        self.nested = state2 is not None
```
Sources: [bitsandbytes/functional.py:454-503]()

**Key Methods:**
- `as_dict(packed=False)` - Serialize to dict for saving (packed=True for safetensors)
- `from_dict(qs_dict, device)` - Deserialize from dict
- `to(device)` - Move all tensors to target device
- `__getitem__(idx)` - Backward compatibility with list-based interface

**Supported Quantization Types:** Only `"fp4"` and `"nf4"` are valid for 4-bit quantization. 8-bit operations use blockwise quantization without explicit type specification.

Sources: [bitsandbytes/functional.py:393-567]()

## Matrix Operations with Quantized Weights

Specialized matrix operations work directly with quantized tensors for efficient computation.

```mermaid
graph LR
    subgraph "4-bit Operations"
        A4["Input Activations<br/>[batch, seq, hidden]"] --> GEMV4["gemv_4bit()"]
        W4["4-bit Weights<br/>+ QuantState"] --> GEMV4
        GEMV4 --> OUT4["Output<br/>[batch, seq, out_features]"]
    end
    
    subgraph "8-bit Operations"  
        A8["INT8 Activations"] --> MATMUL8["int8_linear_matmul()"]
        W8["INT8 Weights"] --> MATMUL8
        MATMUL8 --> INT32["INT32 Result"]
        INT32 --> DEQUANT8["int8_mm_dequant()"]
        STATS["Row/Col Statistics"] --> DEQUANT8
        BIAS["Optional Bias"] --> DEQUANT8
        DEQUANT8 --> OUT8["FP16 Output"]
    end
    
    subgraph "Backend Operations"
        GEMV4 --> TORCH_OPS["torch.ops.bitsandbytes.*"]
        MATMUL8 --> TORCH_OPS
        TORCH_OPS --> KERNELS["CUDA/CPU Kernels"]
    end
```
Sources: [bitsandbytes/functional.py:1603-1810]()

**Core Functions:**
- `gemv_4bit(A, B, state)` - 4-bit general matrix-vector multiply
- `int8_linear_matmul(A, B)` - 8-bit linear matrix multiplication  
- `int8_mm_dequant(A, row_stats, col_stats, bias=None)` - Dequantize int8 matmul result

**Backend Integration:** These functions call into `torch.ops.bitsandbytes` operations which dispatch to optimized CUDA/CPU kernels.

Sources: [bitsandbytes/functional.py:1603-1810]()

---

# Page: QuantState and State Management

# QuantState and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/__main__.py](bitsandbytes/__main__.py)
- [bitsandbytes/functional.py](bitsandbytes/functional.py)
- [bitsandbytes/utils.py](bitsandbytes/utils.py)
- [tests/test_functional.py](tests/test_functional.py)

</details>



## Purpose and Scope

This page documents the `QuantState` class and associated state management infrastructure in bitsandbytes. `QuantState` encapsulates all metadata required for dequantizing 4-bit and 8-bit quantized tensors, including scaling factors (`absmax`), quantization maps (`code`), block sizes, and nested quantization states. It provides serialization and deserialization mechanisms that enable quantized models to be saved and loaded using PyTorch's `state_dict` and safetensors formats.

For information about the actual quantization operations that create these states, see [Quantization and Dequantization Operations](#3.1). For details on how quantized modules use these states, see [4-bit Quantized Layers](#4.1) and [8-bit Quantized Layers](#4.2).

Sources: `[bitsandbytes/functional.py:393-567]`, `[tests/test_functional.py:130-135]`

## QuantState Class Architecture

The `QuantState` class serves as a container for all quantization metadata needed to reconstruct the original tensor from its quantized representation.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `absmax` | `torch.Tensor` | Absolute maximum values per block, used for scaling |
| `code` | `torch.Tensor` | Quantization map (lookup table) mapping quantized values to dequantized values |
| `blocksize` | `int` | Number of elements per quantization block (e.g., 64, 128, 256) |
| `quant_type` | `str` | Quantization data type: `"fp4"` or `"nf4"` |
| `dtype` | `torch.dtype` | Target dtype for dequantization (e.g., `torch.float16`, `torch.bfloat16`) |
| `shape` | `torch.Size` | Original tensor shape before quantization |
| `offset` | `torch.Tensor` | Offset value for nested quantization (optional) |
| `state2` | `QuantState` | Nested QuantState for double quantization (optional) |
| `nested` | `bool` | Whether this state uses nested quantization (`state2 is not None`) |

**Valid Quantization Types:**
- `"fp4"`: 4-bit floating point quantization
- `"nf4"`: 4-bit normal float quantization (equal area under standard normal distribution)

Sources: `[bitsandbytes/functional.py:393-433]`

### Class Definition and Code-Entity Mapping

```mermaid
classDiagram
    class QuantState {
        +Tensor absmax
        +Tensor code
        +int blocksize
        +str quant_type
        +dtype dtype
        +Size shape
        +Tensor offset
        +QuantState state2
        +bool nested
        +__init__(absmax, shape, code, blocksize, quant_type, dtype, offset, state2)
        +__getitem__(idx) list
        +from_dict(qs_dict, device) QuantState
        +as_dict(packed) dict
        +to(device) void
        +__eq__(other) bool
    }
    
    class Params4bit {
        +Tensor data
        +QuantState quant_state
        +int blocksize
        +str quant_type
        +bool bnb_quantized
        +_quantize(device) Params4bit
    }
    
    class Linear4bit {
        +Params4bit weight
        +QuantState quant_state
        +forward(x) Tensor
        +_save_to_state_dict(destination, prefix, keep_vars)
    }
    
    QuantState "1" --o "1" Params4bit : "contains"
    Params4bit "1" --* "1" Linear4bit : "weight parameter"
```
Sources: `[bitsandbytes/functional.py:393-567]`, `[bitsandbytes/nn/modules.py:212-314]`, `[bitsandbytes/nn/modules.py:422-491]`

## State Creation During Quantization

`QuantState` objects are created as the second return value of quantization operations. The state captures all information necessary to reverse the quantization.

### Creation Flow and Code Entities

```mermaid
graph TB
    Input["Input Tensor<br/>(float16/bfloat16/float32)"]
    Quant["quant_type = quantize_4bit()"]
    Output["Quantized Tensor<br/>(uint8/packed)"]
    State["QuantState Object"]
    
    Input --> Quant
    Quant --> Output
    Quant --> State
    
    State --> StateAttrs["<b>QuantState Attributes:</b><br/>absmax: per-block scaling<br/>code: quantization map<br/>blocksize: 64/128<br/>quant_type: 'nf4'/'fp4'<br/>dtype: input dtype<br/>shape: input shape"]
    
    CompressStats{{"compress_statistics=True?"}}
    Quant --> CompressStats
    CompressStats -->|Yes| NestedState["Nested QuantState<br/>(state2)"]
    CompressStats -->|No| SimpleState["Simple QuantState"]
    
    NestedState --> StateAttrs
    SimpleState --> StateAttrs
```
Sources: `[bitsandbytes/functional.py:826-904]`, `[bitsandbytes/functional.py:570-638]`

**Simple Quantization** (`compress_statistics=False`):
```python
# Returns (quantized_tensor, quant_state)
out, state = F.quantize_4bit(
    A,
    blocksize=64,
    quant_type="nf4",
    compress_statistics=False
)
```

**Nested Quantization** (`compress_statistics=True`):
```python
# Double quantization: quantizes the absmax values themselves
out, state = F.quantize_4bit(
    A,
    blocksize=64,
    quant_type="nf4",
    compress_statistics=True
)
```

Sources: `[bitsandbytes/functional.py:826-904]`

## Serialization System

The serialization system enables quantized models to be saved using PyTorch's `state_dict` mechanism and safetensors format, which only supports tensor values.

### Packed Format for safetensors

Since safetensors can only store tensors, non-tensor metadata must be packed into a special tensor via `pack_dict_to_tensor`.

```mermaid
graph LR
    subgraph "QuantState Object"
        direction TB
        Tensors["<b>Tensor Components:</b><br/>absmax<br/>code<br/>state2.absmax<br/>state2.code"]
        NonTensors["<b>Non-Tensor Metadata:</b><br/>blocksize: int<br/>quant_type: str<br/>dtype: str<br/>shape: tuple"]
    end
    
    AsDict["as_dict(packed=True)"]
    
    Tensors --> AsDict
    NonTensors --> AsDict
    
    AsDict --> PackTensor["pack_dict_to_tensor()"]
    
    PackTensor --> PackedDict["<b>Packed state_dict:</b><br/>weight.quant_state.absmax<br/>weight.quant_state.quant_map<br/>weight.quant_state.bitsandbytes__nf4"]
```
Sources: `[bitsandbytes/functional.py:505-535]`, `[bitsandbytes/utils.py:166-180]`

**Implementation Details:**
The `as_dict` method with `packed=True` separates tensor and non-tensor components, packs non-tensor metadata using `pack_dict_to_tensor()`, and stores it under a special key `quant_state.bitsandbytes__{quant_type}`.

Sources: `[bitsandbytes/functional.py:505-535]`, `[bitsandbytes/utils.py:166-180]`

## Deserialization System

Deserialization reconstructs a `QuantState` object from a saved state dictionary using `QuantState.from_dict()`.

### Loading Flow

```mermaid
sequenceDiagram
    participant StateDict as state_dict
    participant FromDict as QuantState.from_dict
    participant Unpack as unpack_tensor_to_dict
    participant Device as Device Placement
    participant Result as QuantState Object
    
    StateDict->>FromDict: Keys with 'quant_state' prefix
    FromDict->>FromDict: Identify packed tensor key<br/>("bitsandbytes__nf4" or "bitsandbytes__fp4")
    FromDict->>Unpack: Extract packed tensor
    Unpack-->>FromDict: Return unpacked metadata dict
    FromDict->>FromDict: Strip prefixes from all keys
    
    alt Nested State Present
        FromDict->>FromDict: Check for nested_absmax
        FromDict->>FromDict: Create nested QuantState (state2)
    end
    
    FromDict->>Device: Move tensors to target device
    Device->>Result: absmax.to(device)
    Device->>Result: quant_map.to(device)
    FromDict->>Result: Construct QuantState with all components
    Result-->>StateDict: Return reconstructed state
```
Sources: `[bitsandbytes/functional.py:454-503]`, `[bitsandbytes/utils.py:183-197]`

## Module Integration

`QuantState` is integrated into quantized modules through the `Params4bit` custom parameter class, maintaining shared references between module parameters and state containers.

Sources: `[bitsandbytes/nn/modules.py:212-314]`, `[bitsandbytes/nn/modules.py:405-420]`

### FSDP State Recovery

Fully Sharded Data Parallel (FSDP) training can cause the `quant_state` reference in `Params4bit` to be lost during shard/unshard operations. The `fix_4bit_weight_quant_state_from_module` function recovers it dynamically during `forward()` calls.

Sources: `[bitsandbytes/nn/modules.py:405-420]`, `[bitsandbytes/nn/modules.py:527-529]`

## State Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Creation: quantize_4bit/quantize_blockwise
    
    state Creation {
        [*] --> ComputeAbsmax: "Compute per-block absmax"
        ComputeAbsmax --> SelectCode: "Select quantization code"
        SelectCode --> CheckCompress: "compress_statistics?"
        CheckCompress --> SimpleState: "False"
        CheckCompress --> NestedQuantize: "True"
        NestedQuantize --> NestedState: "Quantize absmax recursively"
        SimpleState --> [*]
        NestedState --> [*]
    }
    
    Creation --> InMemory: "QuantState object created"
    
    state InMemory {
        [*] --> Params4bit: "Stored in Params4bit.quant_state"
        Params4bit --> Linear4bit: "Shared with Linear4bit.quant_state"
        Linear4bit --> Forward: "Used in forward pass"
        Forward --> Dequantize: "dequantize_4bit(data, quant_state)"
    }
    
    InMemory --> Serialization: "torch.save() / safetensors.save()"
    
    state Serialization {
        [*] --> AsDict: "as_dict(packed=True)"
        AsDict --> PackMetadata: "pack_dict_to_tensor"
        PackMetadata --> StateDict: "Add to state_dict"
        StateDict --> Disk: "Write to file"
    }
    
    Serialization --> Disk
    Disk --> Deserialization: "torch.load() / safetensors.load()"
    
    state Deserialization {
        [*] --> LoadDict: "Load state_dict"
        LoadDict --> UnpackMetadata: "unpack_tensor_to_dict"
        UnpackMetadata --> FromDict: "QuantState.from_dict()"
        FromDict --> RecreateNested: "Recreate nested state if present"
        RecreateNested --> ToDevice: "Move tensors to device"
        ToDevice --> [*]
    }
    
    Deserialization --> Restored: "QuantState restored"
    Restored --> InMemory: "Continue usage"
```
Sources: `[bitsandbytes/functional.py:454-535]`, `[bitsandbytes/functional.py:826-904]`, `[bitsandbytes/nn/modules.py:212-314]`

## Nested Quantization States

Nested quantization (double quantization) reduces memory overhead by quantizing the `absmax` scaling factors themselves using blockwise 8-bit quantization.

```mermaid
graph TB
    subgraph "Main QuantState"
        MainAbsmax["absmax<br/>(quantized, 8-bit)"]
        MainCode["code<br/>(NF4/FP4 lookup table)"]
        MainOffset["offset: mean(original absmax)"]
        State2Ref["state2 -> Nested QuantState"]
    end
    
    subgraph "Nested QuantState"
        NestedAbsmax["absmax<br/>(per-block scaling for main absmax)"]
        NestedCode["code<br/>(8-bit dynamic map)"]
    end
    
    State2Ref --> NestedAbsmax
    
    Dequant["dequantize_blockwise()"]
    MainAbsmax --> Dequant
    NestedAbsmax --> Dequant
    MainOffset --> Dequant
    Dequant --> FinalAbsmax["Reconstructed absmax"]
```
Sources: `[bitsandbytes/functional.py:873-887]`, `[bitsandbytes/functional.py:983-987]`

## Device Management

`QuantState` objects provide a `.to(device)` method to move all component tensors (`absmax`, `code`, `offset`, and nested `state2` tensors) to the target compute device alongside parameters.

Sources: `[bitsandbytes/functional.py:537-544]`, `[bitsandbytes/nn/modules.py:342-362]`

## Compatibility and Backward Compatibility

The `__getitem__` method preserves backward compatibility with older nested list representations used in earlier bitsandbytes versions.

Sources: `[bitsandbytes/functional.py:434-452]`

## State Validation

The `__eq__` method enables rigorous comparison of `QuantState` instances, ensuring equality across all tensors, shapes, dtypes, and nested states during unit testing and validation.

Sources: `[bitsandbytes/functional.py:546-567]`, `[tests/test_functional.py:130-135]`

---

# Page: Matrix Operations with Quantized Data

# Matrix Operations with Quantized Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/_ops.py](bitsandbytes/_ops.py)
- [bitsandbytes/backends/cuda/ops.py](bitsandbytes/backends/cuda/ops.py)
- [bitsandbytes/backends/hpu/ops.py](bitsandbytes/backends/hpu/ops.py)
- [bitsandbytes/functional.py](bitsandbytes/functional.py)
- [tests/test_functional.py](tests/test_functional.py)

</details>



This page documents the matrix multiplication and related operations that operate directly on quantized data without full dequantization. These operations are critical for efficient inference and training with quantized models.

For basic quantization/dequantization primitives, see [Quantization and Dequantization Operations](#3.1). For state management, see [QuantState and State Management](#3.2). For optimizer-specific matrix operations, see [Optimizer Update Functions](#3.4).

Sources: [bitsandbytes/functional.py:1400-1810](), [bitsandbytes/backends/cuda/ops.py:1-1212](), [bitsandbytes/_ops.py:1-510]()

## Overview

The matrix operations system provides three main categories of functionality:

1. **Int8 matrix operations**: High-performance matrix multiplication using int8 data types with cuBLAS/cublasLt backends
2. **4-bit matrix operations**: Specialized operations for 4-bit quantized weights (NF4/FP4)
3. **Sparse matrix operations**: COO (Coordinate) format sparse matrix multiplication with optional int8 quantization

```mermaid
graph TB
    subgraph "Python API Layer"
        igemm["igemm"]
        int8_linear["int8_linear_matmul<br/>bitsandbytes/backends/cuda/ops.py:78"]
        int8_mm_dq["int8_mm_dequant<br/>bitsandbytes/backends/cuda/ops.py:171"]
        gemv4["gemv_4bit"]
        spmm["spmm_coo"]
    end
    
    subgraph "Backend Operations"
        gemmex["gemmex"]
        igemmlt["cigemmlt_32<br/>bitsandbytes/backends/cuda/ops.py:44"]
        cusparse["spmm_coo"]
        gemm4bit["cgemm_4bit_inference_naive<br/>bitsandbytes/backends/cuda/ops.py:38"]
    end
    
    subgraph "CUDA Kernels"
        dequant_kernel["kdequant_mm_int32_fp16"]
        vecquant_kernel["cint8_vector_quant<br/>bitsandbytes/backends/cuda/ops.py:57"]
        sparse_kernel["kspmm_coo_very_sparse_naive"]
        gemm4_kernel["kgemm_4bit_inference_naive"]
    end
    
    igemm --> gemmex
    igemm --> igemmlt
    int8_linear --> igemmlt
    int8_mm_dq --> dequant_kernel
    spmm --> cusparse
    spmm --> sparse_kernel
    gemv4 --> gemm4bit
    gemm4bit --> gemm4_kernel
    
    igemmlt --> dequant_kernel
```

**Diagram: Matrix Operations Architecture (Code Entity Map)**

Sources: [bitsandbytes/functional.py:1400-1810](), [bitsandbytes/backends/cuda/ops.py:43-60](), [bitsandbytes/_ops.py:1-150]()

## Int8 Matrix Operations

### igemm: Integer General Matrix Multiply

The `igemm()` function performs integer matrix multiplication on int8 tensors, producing int32 output. It supports multiple tensor dimensions and transpose operations.

**Function Signature:**
```python
def igemm(A: Tensor, B: Tensor, out: Optional[Tensor] = None) -> Tensor
```

**Supported Input Shapes:**
| A Shape | B Shape | Output Shape | Backend |
|---------|---------|--------------|---------|
| (m, k) | (k, n) | (m, n) | cuBLAS GEMM |
| (m, k) | (n, k) transposed | (m, n) | cuBLAS GEMM |
| (batch, m, k) | (k, n) | (batch, m, n) | cublasLt IMMA |
| (batch, seq, hidden) | (hidden, out) | (out, seq) reduced | cublasLt IMMA |

```mermaid
graph LR
    A["Input A<br/>int8 tensor"]
    B["Input B<br/>int8 tensor"]
    
    shape_check{{"Check dimensions"}}
    
    A --> shape_check
    B --> shape_check
    
    shape_check -->|"2D or 3D"| cublas["cuBLAS cublasGemmEx"]
    shape_check -->|"Batched 3D"| cublaslt["cublasLt igemmlt"]
    
    cublas --> output["Output int32 tensor"]
    cublaslt --> output
    
    cublaslt -->|"If dim reduction"| reduce["Einsum reduction"]
    reduce --> output
```

**Diagram: igemm Dispatch Logic**

The implementation uses different backends based on input characteristics:
- **2D tensors**: Uses `cublasGemmEx()` with `CUDA_R_8I` input type and `CUDA_R_32I` output type
- **3D tensors with einsum reduction**: Uses `cigemmlt_32` (cublasLt) with IMMA (Integer Matrix Multiply and Accumulate) kernels [bitsandbytes/backends/cuda/ops.py:43-47]()
- **Batched 3D tensors**: Uses strided batched GEMM via `cublasGemmStridedBatchedEx()`

Sources: [bitsandbytes/functional.py:1765-1810](), [bitsandbytes/backends/cuda/ops.py:43-47]()

### int8_linear_matmul: Linear Layer Matrix Multiplication

The `int8_linear_matmul()` function performs `A @ B.t()` where A and B are int8 tensors [bitsandbytes/backends/cuda/ops.py:78-87](). This is optimized for linear layer computations where weights are typically stored transposed.

```python
def int8_linear_matmul(A: Tensor, B: Tensor, out: Optional[Tensor] = None) -> Tensor
```

**Key characteristics:**
- A can be 2D `(m, k)` or 3D `(batch, seq, k)`
- B must be 2D `(n, k)` (will be transposed internally)
- Output is int32 with shape `(m, n)` or `(batch, seq, n)` [bitsandbytes/_ops.py:62-67]()
- Uses cublasLt IMMA kernels via `_int8_linear_matmul_impl` [bitsandbytes/backends/cuda/ops.py:89-168]()

Requirements:
- A must be transposed and B must be non-transposed (enforced by layout)
- Dimensions m and k must be multiples of 4
- All pointers must be 4-byte aligned (16-byte preferred)

Sources: [bitsandbytes/backends/cuda/ops.py:78-168](), [bitsandbytes/_ops.py:56-88]()

### int8_mm_dequant: Dequantization with Scaling

The `int8_mm_dequant()` function takes an int32 matrix multiplication result and dequantizes it back to float16/bfloat16 using row and column statistics [bitsandbytes/_ops.py:124-140]().

```python
def int8_mm_dequant(
    C: Tensor,          # int32 matmul result
    row_stats: Tensor,  # row-wise absmax values
    col_stats: Tensor,  # column-wise absmax values
    out: Optional[Tensor] = None,
    bias: Optional[Tensor] = None,
    dtype: torch.dtype = torch.float16
) -> Tensor
```

**Dequantization formula:**
```
out[i,j] = (C[i,j] / 127 / 127) * row_stats[i] * col_stats[j] + (bias[j] if bias else 0)
```

```mermaid
graph TB
    C["C: int32 (m,n)"]
    row["row_stats: float (m,1)"]
    col["col_stats: float (1,n)"]
    bias["bias: float16 (n,) optional"]
    
    C --> kernel["cdequant_mm_int32_fp16"]
    row --> kernel
    col --> kernel
    bias --> kernel
    
    kernel --> broadcast["Broadcast scaling"]
    broadcast --> add_bias["Add bias if present"]
    add_bias --> output["Output: float16/bfloat16"]
```

**Diagram: int8_mm_dequant Data Flow**

The kernel uses 512 threads with 4 elements per thread, processing blocks of 2048 elements efficiently.

Sources: [bitsandbytes/backends/cuda/ops.py:171-189](), [bitsandbytes/_ops.py:124-140]()

### int8_vectorwise_quant: Row-wise Quantization

The `int8_vectorwise_quant()` function quantizes a tensor to int8 using row-wise (vectorwise) scaling with optional outlier detection [bitsandbytes/_ops.py:90-106]().

```python
def int8_vectorwise_quant(
    A: Tensor,
    dim: int = 1,
    threshold: float = 0.0
) -> tuple[Tensor, Tensor, Optional[Tensor]]
```

**Returns:**
- Quantized int8 tensor
- Row-wise absmax statistics (scaling factors)
- Outlier column indices (if threshold > 0)

Sources: [bitsandbytes/_ops.py:90-106](), [bitsandbytes/backends/cuda/ops.py:55-60]()

## 4-bit Matrix Operations

### gemv_4bit: 4-bit General Matrix-Vector Product

The `gemv_4bit()` function performs matrix-vector multiplication where the matrix is stored in 4-bit format (NF4 or FP4).

```python
def gemv_4bit(
    A: Tensor,              # 4-bit quantized matrix (packed uint8)
    B: Tensor,              # Input vector (float16/bfloat16)
    out: Optional[Tensor],
    transposed_A: bool,
    state: QuantState
) -> Tensor
```

**Operation modes:**
- CPU + AVX512: Repacked weights, AVX512-BF16 optimization
- CUDA + vector input: Custom 4-bit kernel (`cgemm_4bit_inference_naive`) [bitsandbytes/backends/cuda/ops.py:36-41]()
- CUDA + matrix input: Dequantize + standard matmul

```mermaid
graph TB
    subgraph "Execution Dispatch"
        A["A: 4-bit weights"]
        B["B: input vector/matrix"]
        state["QuantState"]
        
        device{{"Device check"}}
        A --> device
        B --> device
        state --> device
        
        device -->|CPU| cpu_path["AVX512-BF16 path"]
        device -->|CUDA| cuda_path["cgemm_4bit_inference_naive"]
    end
    
    subgraph "Native C++ Interface"
        cuda_path --> setup_ctypes["_setup_ctypes for cgemm_4bit_inference_naive"]
        setup_ctypes --> lib_call["lib.cgemm_4bit_inference_naive"]
    end
    
    lib_call --> output["Output tensor"]
    cpu_path --> output
```

**Diagram: gemv_4bit Dispatch and Code Entity Mapping**

Sources: [bitsandbytes/functional.py:1810](), [bitsandbytes/backends/cuda/ops.py:36-41]()

## Sparse Matrix Operations

### COOSparseTensor: Coordinate Format Representation

The `COOSparseTensor` class encapsulates sparse matrices in COO (Coordinate) format for efficient storage and computation.

```python
class COOSparseTensor:
    def __init__(
        self,
        rows: int,
        cols: int,
        nnz: int,           # Number of non-zero elements
        rowidx: Tensor,     # Row indices (int32)
        colidx: Tensor,     # Column indices (int32)
        values: Tensor      # Non-zero values (float16)
    )
```

Sources: [bitsandbytes/functional.py:1810]()

### spmm_coo: Sparse Matrix-Dense Matrix Multiplication

The `spmm_coo()` function multiplies a sparse COO matrix with a dense matrix using cuSPARSE or custom kernels.

```python
def spmm_coo(
    cooA: COOSparseTensor,
    B: Tensor,
    out: Optional[Tensor] = None
) -> Tensor
```

**Computation:** `C = A @ B` where A is sparse (COO format) and B is dense.

Sources: [bitsandbytes/functional.py:1810]()

## Performance Characteristics

### Int8 Operations
- 2D GEMM: ~50% of FP16 TFLOPS (limited by memory bandwidth)
- 3D batched with IMMA: ~70% of FP16 TFLOPS
- Ensure dimensions are multiples of 4 for IMMA kernels (`lda % 4 == 0`) [bitsandbytes/backends/cuda/ops.py:126-129]()

### 4-bit Operations
- CPU AVX512-BF16: 2-3x speedup over standard float32 matmul
- CUDA custom kernel: 2x speedup over dequant+matmul for small batches

Sources: [bitsandbytes/backends/cuda/ops.py:126-129](), [tests/test_functional.py:23-37]()

## Native Backend Integration

### cuBLASLt and cublasLt Integration
The int8 matrix operations integrate with `cublasLt` via `cigemmlt_32` for hardware-accelerated mixed-precision GEMM and IMMA tensor cores [bitsandbytes/backends/cuda/ops.py:43-47](). Fallbacks to float32 are implemented if shapes or alignments are incompatible [bitsandbytes/backends/cuda/ops.py:126-128]().

Sources: [bitsandbytes/backends/cuda/ops.py:43-47](), [bitsandbytes/backends/cuda/ops.py:126-162]()

---

# Page: Optimizer Update Functions

# Optimizer Update Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/backends/triton/kernels_optim.py](bitsandbytes/backends/triton/kernels_optim.py)
- [bitsandbytes/backends/triton/ops.py](bitsandbytes/backends/triton/ops.py)
- [bitsandbytes/backends/utils.py](bitsandbytes/backends/utils.py)
- [bitsandbytes/backends/xpu/ops.py](bitsandbytes/backends/xpu/ops.py)
- [bitsandbytes/functional.py](bitsandbytes/functional.py)
- [tests/test_functional.py](tests/test_functional.py)

</details>



## Purpose and Scope

This page documents the low-level optimizer update functions in the `bitsandbytes` framework, covering both the functional Python/C++ interface and the backend-specific Triton and native implementations (`bitsandbytes/functional.py`, `bitsandbytes/backends/triton/kernels_optim.py`). These functions implement in-place parameter updates for various optimization algorithms, supporting both full-precision (32-bit) and memory-efficient (8-bit blockwise quantized) optimizer states.

For high-level optimizer classes (Adam8bit, Lion8bit, etc.), see [8-bit and Paged Optimizers](#6.1). For quantization primitives used to quantize optimizer states, see [Quantization and Dequantization Operations](#3.1).

Sources: `bitsandbytes/functional.py:22-141](), `bitsandbytes/backends/triton/kernels_optim.py:25-225]()

---

## System Architecture

The optimizer update system spans a multi-layered architecture, routing requests from high-level PyTorch optimizers down through the functional dispatcher into native CUDA/C++ kernels or Triton JIT-compiled kernels (`bitsandbytes/backends/triton/ops.py`).

```mermaid
graph TB
    subgraph "High-Level Optimizers"
        Adam8bit["Adam8bit"]
        Lion8bit["Lion8bit"]
    end

    subgraph "Python Functional Layer"
        update32["optimizer_update_32bit()"]
        update8block["optimizer_update_8bit_blockwise()"]
    end

    subgraph "Backend Dispatch & Triton Kernels"
        tritonOps["bitsandbytes.backends.triton.ops"]
        optimKernel["bitsandbytes.backends.triton.kernels_optim"]
        tritonUpdate["_optimizer_update_2state_32bit_triton_kernel"]
    end

    subgraph "Native CUDA/XPU Layer"
        libNative["bitsandbytes.cextension.lib"]
    end

    Adam8bit --> update32
    Adam8bit --> update8block
    Lion8bit --> update32
    Lion8bit --> update8block

    update32 --> tritonOps
    update8block --> tritonOps
    tritonOps --> optimKernel
    optimKernel --> tritonUpdate
    update32 --> libNative
    update8block --> libNative

    style update32 fill:none
    style update8block fill:none
    style tritonOps fill:none
    style optimKernel fill:none
    style tritonUpdate fill:none
    style libNative fill:none
```

Sources: `bitsandbytes/functional.py:22-48](), `bitsandbytes/backends/triton/ops.py:176-190](), `bitsandbytes/backends/triton/kernels_optim.py:151-176]()

---

## Function Registry and Dispatch

The system maps optimizer names to internal numeric identifiers and kernels to optimize execution. In Triton backends, `name2optimizer_id` maps algorithms like `"adam"`, `"lion"`, and `"ademamix"` to specific kernel execution branches (`bitsandbytes/backends/triton/kernels_optim.py`).

| Optimizer Name | Optimizer ID (`name2optimizer_id`) | State Count | Key Parameters |
|----------------|------------------------------------|-------------|----------------|
| `"momentum"` / `"lars"` | `MOMENTUM` (0) | 1-State | `beta1` |
| `"rmsprop"` | `RMSPROP` (1) | 1-State | `beta1` or `beta2`, `eps` |
| `"adagrad"` | `ADAGRAD` (2) | 1-State | `eps` |
| `"adam"` / `"lamb"` | `ADAM` (3) | 2-State | `beta1`, `beta2`, `eps` |
| `"lion"` | `LION` (4) | 1-State | `beta1`, `beta2` |
| `"ademamix"` | `ADEMAMIX` (5) | 2-State (Multi-momentum) | `beta1`, `beta2`, `beta3`, `alpha` |

Sources: `bitsandbytes/backends/triton/kernels_optim.py:17-34]()

---

## 32-bit Optimizer Updates

### Kernel Implementation and Execution

The 32-bit updates utilize preconditioning and update kernels [bitsandbytes/backends/triton/kernels_optim.py:37-225](). For instance, `_optimizer_update_2state_32bit_triton_kernel` performs block-parallel computations across tensor elements for 2-state algorithms such as Adam and AdEMAMix.

```mermaid
graph LR
    subgraph "Code Entity Space"
        precond["_optimizer_precondition_2state_32bit"]
        updateKernel["_optimizer_update_2state_32bit_triton_kernel"]
        tritonOps["optimizer_update_32bit()"]
    end

    tritonOps -->|"Dispatches to"| precond
    precond -->|"Computes update norm"| updateKernel
    updateKernel -->|"Applies in-place update to p_ptr"| pTensor["Parameter Tensor (p)"]

    style precond fill:none
    style updateKernel fill:none
    style tritonOps fill:none
    style pTensor fill:none
```

Sources: `bitsandbytes/backends/triton/kernels_optim.py:38-90](), `bitsandbytes/backends/triton/kernels_optim.py:152-225]()

---

## 8-bit Blockwise Optimizer Updates

### Blockwise Quantization Strategy

Blockwise updates partition tensors into fixed-size blocks (typically 256 elements) to maintain numerical stability while compressing optimizer states into `uint8` formats (`bitsandbytes/backends/triton/ops.py`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        qBlock["quantize_blockwise()"]
        dqBlock["dequant_8bit_blockwise()"]
        optUp8["optimizer_update_8bit_blockwise()"]
    end

    subgraph "Tensor Data Flow"
        grad["Gradient Tensor (g)"]
        param["Parameter Tensor (p)"]
        state1["State 1 (uint8) + absmax1"]
        state2["State 2 (uint8) + absmax2"]
    end

    grad --> optUp8
    param --> optUp8
    state1 --> dqBlock
    dqBlock --> optUp8
    optUp8 --> qBlock
    qBlock --> state1

    style qBlock fill:none
    style dqBlock fill:none
    style optUp8 fill:none
    style grad fill:none
    style param fill:none
    style state1 fill:none
    style state2 fill:none
```

Sources: `bitsandbytes/backends/triton/ops.py:17-38](), `bitsandbytes/backends/triton/ops.py:183-190]()

---

## Integration with High-Level Optimizers

High-level optimizers invoke backend-registered operations via PyTorch's dispatcher or backend-specific modules (`bitsandbytes/backends/xpu/ops.py`, `bitsandbytes/backends/triton/ops.py`). When XPU or Triton backends are active, custom kernels are registered under `bitsandbytes::optimizer_update_8bit_blockwise` and `bitsandbytes::optimizer_update_32bit`.

Sources: `bitsandbytes/backends/xpu/ops.py:219-222]()

---

## Supported Optimizer Algorithms

Supported optimizers are handled via unified dispatcher logic that maps configuration parameters (such as `beta1`, `beta2`, `beta3`, `alpha`, `eps`, and `weight_decay`) to the underlying JIT kernels.

- **Adam / AdamW**: Computes first and second moment estimates with decoupled weight decay.
- **Lion**: Maintains a single momentum state and applies the sign function to update parameters.
- **AdEMAMix**: Utilizes dual momentum terms combined via an alpha mixing parameter.

Sources: `bitsandbytes/backends/triton/kernels_optim.py:73-145](), `bitsandbytes/backends/triton/kernels_optim.py:188-225]()

---

## Performance Considerations

- **Memory Footprint**: 8-bit blockwise quantization compresses optimizer states to roughly 2 bytes per parameter (including scaling metadata).
- **Kernel FUSION**: Triton and CUDA kernels fuse dequantization, update computation, and requantization into single passes to minimize memory bandwidth overhead.

Sources: `bitsandbytes/backends/triton/ops.py:176-180]()

---

# Page: Neural Network Modules

# Neural Network Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/nn/__init__.py](bitsandbytes/nn/__init__.py)
- [bitsandbytes/nn/modules.py](bitsandbytes/nn/modules.py)
- [tests/test_modules.py](tests/test_modules.py)

</details>



This page provides an overview of the quantized `torch.nn.Module` implementations in bitsandbytes. These modules extend PyTorch's standard linear and embedding layers with 8-bit and 4-bit quantization, offering memory-efficient alternatives without requiring manual quantization code. Quantization occurs automatically during device transfer (e.g., `.cuda()` or `.to(device)`), enabling seamless integration into existing PyTorch models.

The module hierarchy is organized around two custom parameter classes (`Params4bit` and `Int8Params`) that encapsulate quantization state and trigger lazy quantization on device transfer. All quantized modules inherit from standard PyTorch base classes (`torch.nn.Linear`, `torch.nn.Embedding`, `torch.nn.Parameter`) to maintain API compatibility.

For detailed documentation, see the child pages below:
- **Page 4.1**: [4-bit Quantized Layers](#4.1) — Document Linear4bit, LinearFP4, LinearNF4, and 4-bit Embedding layers including QLoRA support
- **Page 4.2**: [8-bit Quantized Layers](#4.2) — Document Linear8bitLt and Embedding8bit layers including LLM.int8() implementation
- **Page 4.3**: [Custom Parameter Types](#4.3) — Explain Params4bit and Int8Params custom parameter classes and their lazy quantization behavior
- **Page 4.4**: [CPU Optimizations and Special Cases](#4.4) — Document CPU-specific optimizations including AVX512-BF16 support and weight repacking
- **Page 4.5**: [Parametrization Utilities](#4.5) — Document bitsandbytes/nn/parametrize.py replacement/parametrization helpers for swapping layers into existing models, and their tests

For the underlying quantization primitives, see Page 3 (Core Quantization System).

Sources: [bitsandbytes/nn/modules.py:27-933](), [bitsandbytes/nn/__init__.py:5-19]()

## Module Class Hierarchy

**Class Inheritance and Composition Diagram**

```mermaid
graph TB
    subgraph "PyTorchBaseClasses"
        TorchLinear["torch.nn.Linear"]
        TorchEmbedding["torch.nn.Embedding"]
        TorchParameter["torch.nn.Parameter"]
    end

    subgraph "CustomParameterTypes"
        Int8Params["Int8Params<br/>(lines 637-727)<br/>CB: int8 weights<br/>SCB: scaling factors"]
        Params4bit["Params4bit<br/>(lines 212-403)<br/>data: uint8 quantized<br/>quant_state: QuantState"]
    end

    subgraph "LinearLayerModules"
        Linear8bitLt["Linear8bitLt<br/>(lines 935-1114)<br/>weight: Int8Params<br/>state: MatmulLtState"]
        Linear4bit["Linear4bit<br/>(lines 422-556)<br/>weight: Params4bit<br/>quant_storage: torch.uint8"]
        LinearFP4["LinearFP4<br/>(lines 558-592)<br/>quant_type='fp4'"]
        LinearNF4["LinearNF4<br/>(lines 594-635)<br/>quant_type='nf4'"]
    end

    subgraph "EmbeddingLayerModules"
        StableEmbedding["StableEmbedding<br/>(lines 27-131)<br/>+ LayerNorm"]
        Embedding["Embedding<br/>(lines 133-210)<br/>32-bit optim states"]
        Embedding8bit["Embedding8bit<br/>(lines 750-795)<br/>weight: Int8Params"]
        Embedding4bit["Embedding4bit<br/>(lines 797-895)<br/>weight: Params4bit"]
        EmbeddingFP4["EmbeddingFP4<br/>(lines 897-914)<br/>quant_type='fp4'"]
        EmbeddingNF4["EmbeddingNF4<br/>(lines 916-933)<br/>quant_type='nf4'"]
    end

    TorchLinear -.->|"inherits"| Linear8bitLt
    TorchLinear -.->|"inherits"| Linear4bit
    Linear4bit -.->|"inherits"| LinearFP4
    Linear4bit -.->|"inherits"| LinearNF4
    
    TorchEmbedding -.->|"inherits"| StableEmbedding
    TorchEmbedding -.->|"inherits"| Embedding
    TorchEmbedding -.->|"inherits"| Embedding8bit
    TorchEmbedding -.->|"inherits"| Embedding4bit
    Embedding4bit -.->|"inherits"| EmbeddingFP4
    Embedding4bit -.->|"inherits"| EmbeddingNF4
    
    TorchParameter -.->|"extends"| Int8Params
    TorchParameter -.->|"extends"| Params4bit
    
    Linear8bitLt -->|"self.weight:"| Int8Params
    Linear4bit -->|"self.weight:"| Params4bit
    Embedding8bit -->|"self.weight:"| Int8Params
    Embedding4bit -->|"self.weight:"| Params4bit
```

This hierarchy shows how bitsandbytes modules extend PyTorch base classes while composing custom parameter types. The parameter classes (`Int8Params`, `Params4bit`) handle quantization storage and state management, while the module classes (`Linear8bitLt`, `Linear4bit`, etc.) implement forward passes using quantized weights. All modules maintain compatibility with PyTorch's serialization (`state_dict()`) and device transfer (`.to()`) APIs.

Sources: [bitsandbytes/nn/modules.py:27-933](), [bitsandbytes/nn/__init__.py:5-19]()

---

## 4.1. 4-bit Quantized Layers

Bitsandbytes provides several 4-bit quantized layers including `Linear4bit`, `LinearFP4`, `LinearNF4`, and 4-bit embedding layers (`Embedding4bit`, `EmbeddingFP4`, `EmbeddingNF4`). These layers leverage blockwise 4-bit quantization and support QLoRA workflows where weights are frozen in 4-bit format while low-rank adapters are trained in full precision.

For complete details on 4-bit layer implementations, supported formats (FP4 and Normalized Float 4-bit NF4), and QLoRA integration, see [4-bit Quantized Layers](#4.1).

Sources: [bitsandbytes/nn/modules.py:422-635](), [bitsandbytes/nn/modules.py:797-933]()

---

## 4.2. 8-bit Quantized Layers

The 8-bit quantized layers, primarily `Linear8bitLt` and `Embedding8bit`, implement the `LLM.int8()` algorithm. `Linear8bitLt` provides mixed-precision matrix multiplication where high-magnitude outliers are handled in 16-bit precision while the bulk of weights are quantized to 8-bit vectorwise format.

For complete details on `Linear8bitLt`, outlier thresholds, mixed-precision training support via `has_fp16_weights`, and 8-bit embeddings, see [8-bit Quantized Layers](#4.2).

Sources: [bitsandbytes/nn/modules.py:750-795](), [bitsandbytes/nn/modules.py:935-1114]()

---

## 4.3. Custom Parameter Types

Underpinning the quantized modules are custom `torch.nn.Parameter` subclasses: `Params4bit` for 4-bit blockwise quantized parameters and `Int8Params` for 8-bit vectorwise parameters. These classes encapsulate quantization metadata (`QuantState`, scaling factors) and implement lazy quantization upon device transfer (e.g. `.to(device)`).

For detailed explanations of lazy quantization behavior, internal storage attributes (`CB`, `SCB`, `quant_state`), and serialization handling, see [Custom Parameter Types](#4.3).

Sources: [bitsandbytes/nn/modules.py:212-403](), [bitsandbytes/nn/modules.py:637-727]()

---

## 4.4. CPU Optimizations and Special Cases

Bitsandbytes includes specialized CPU execution paths and weight repacking routines to support quantized inference on CPUs, including AVX512-BF16 acceleration and backend-specific conversion utilities.

For documentation on CPU-specific optimizations, AVX512-BF16 support, and weight repacking functions like `_convert_weight_packed_for_cpu()`, see [CPU Optimizations and Special Cases](#4.4).

Sources: [bitsandbytes/nn/modules.py:14-19](), [bitsandbytes/nn/modules.py:531-538]()

---

## 4.5. Parametrization Utilities

To facilitate swapping standard layers in existing PyTorch models with bitsandbytes quantized equivalents without manual module rewriting, bitsandbytes provides helper utilities in `bitsandbytes/nn/parametrize.py` alongside dedicated test suites.

For details on replacement and parametrization helpers for model conversion, see [Parametrization Utilities](#4.5).

Sources: [bitsandbytes/nn/__init__.py:5-19]()

---

# Page: 4-bit Quantized Layers

# 4-bit Quantized Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/nn/__init__.py](bitsandbytes/nn/__init__.py)
- [bitsandbytes/nn/modules.py](bitsandbytes/nn/modules.py)
- [docs/source/reference/nn/linear4bit.mdx](docs/source/reference/nn/linear4bit.mdx)
- [tests/helpers.py](tests/helpers.py)
- [tests/test_linear4bit.py](tests/test_linear4bit.py)
- [tests/test_linear8bitlt.py](tests/test_linear8bitlt.py)
- [tests/test_modules.py](tests/test_modules.py)

</details>



## Purpose and Scope

This page documents the 4-bit quantized neural network layers provided by bitsandbytes, including `Linear4bit`, `LinearFP4`, `LinearNF4`, and their corresponding embedding variants. These layers implement the QLoRA quantization algorithm for memory-efficient training and inference. This page covers layer initialization, lazy quantization behavior, forward pass execution, and integration with PyTorch training frameworks.

For information about the underlying 4-bit quantization primitives and operations, see [Quantization and Dequantization Operations](#3.1). For details about the `QuantState` class that manages quantization metadata, see [QuantState and State Management](#3.2). For autograd integration and backward pass behavior, see [Autograd Functions](#5.1). For custom parameter implementation details, see [Custom Parameter Types](#4.3).

## Overview of 4-bit Quantization Architecture

The 4-bit quantization system in bitsandbytes uses a three-component architecture: the layer module, the custom parameter type, and the quantization state manager.

```mermaid
graph TB
    subgraph "User Layer API"
        Linear4bit["Linear4bit<br/>bitsandbytes/nn/modules.py:455"]
        LinearNF4["LinearNF4<br/>bitsandbytes/nn/modules.py:594"]
        LinearFP4["LinearFP4<br/>bitsandbytes/nn/modules.py:558"]
        Embedding4bit["Embedding4bit<br/>bitsandbytes/nn/modules.py:797"]
    end
    
    subgraph "Parameter Management"
        Params4bit["Params4bit<br/>bitsandbytes/nn/modules.py:212"]
        QuantState["QuantState<br/>bitsandbytes/functional.py:15"]
    end
    
    subgraph "Execution Paths"
        MatMul4Bit["bnb.matmul_4bit<br/>bitsandbytes/functional.py"]
        Quantize["bnb.functional.quantize_4bit<br/>bitsandbytes/functional.py"]
        Dequantize["bnb.functional.dequantize_4bit<br/>bitsandbytes/functional.py"]
        CPUPack["_convert_weight_packed_for_cpu<br/>bitsandbytes/nn/modules.py:16"]
    end
    
    subgraph "Integration Features"
        FSDP["fix_4bit_weight_quant_state_from_module<br/>bitsandbytes/nn/modules.py:405"]
        Serialize["_save_to_state_dict<br/>bitsandbytes/nn/modules.py:513"]
        DeviceMove["Params4bit.to()<br/>bitsandbytes/nn/modules.py:299"]
    end
    
    LinearNF4 --> Linear4bit
    LinearFP4 --> Linear4bit
    Linear4bit --> Params4bit
    Embedding4bit --> Params4bit
    
    Params4bit --> QuantState
    Params4bit --> DeviceMove
    
    DeviceMove --> Quantize
    Quantize --> QuantState
    
    Linear4bit --> MatMul4Bit
    MatMul4Bit --> Dequantize
    MatMul4Bit --> CPUPack
    
    Linear4bit --> FSDP
    Linear4bit --> Serialize
    
    style Params4bit fill:#fff4e1
    style QuantState fill:#e1f5ff
    style MatMul4Bit fill:#e1ffe1
```

**Sources:** [bitsandbytes/nn/modules.py:212-556](), [bitsandbytes/nn/modules.py:797-894]()

## Linear4bit: Base 4-bit Linear Layer

### Class Definition and Initialization

The `Linear4bit` class is the foundation for 4-bit quantized linear layers. It inherits from `torch.nn.Linear` and replaces the standard `weight` parameter with a `Params4bit` instance [bitsandbytes/nn/modules.py:455-491]().

```mermaid
graph LR
    Init["__init__<br/>Linear4bit<br/>bitsandbytes/nn/modules.py:455"]
    CreateParams["Params4bit.__new__<br/>bitsandbytes/nn/modules.py:231"]
    ToDevice[".to('cuda')<br/>Device movement"]
    Quantize["Params4bit._quantize()<br/>bitsandbytes/nn/modules.py:342"]
    Ready["Quantized weight ready<br/>self.quant_state populated"]
    
    Init --> CreateParams
    CreateParams --> ToDevice
    ToDevice --> Quantize
    Quantize --> Ready
    
    style Init fill:#fff4e1
    style Quantize fill:#e1ffe1
    style Ready fill:#e1f5ff
```

**Initialization Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_features` | int | Required | Number of input features |
| `output_features` | int | Required | Number of output features |
| `bias` | bool | `True` | Whether to include bias term |
| `compute_dtype` | torch.dtype | `None` | Data type for computation (auto-detected if None) |
| `compress_statistics` | bool | `True` | Enable nested quantization of absmax values |
| `quant_type` | str | `"fp4"` | Quantization data type: `"fp4"` or `"nf4"` |
| `quant_storage` | torch.dtype | `torch.uint8` | Storage dtype for quantized weights |
| `device` | device | `None` | Device for parameter initialization |

**Sources:** [bitsandbytes/nn/modules.py:455-491]()

### Lazy Quantization Behavior

Quantization does not occur during `__init__()`. Instead, it is deferred until the first device movement operation [bitsandbytes/nn/modules.py:299-313](), [bitsandbytes/nn/modules.py:342-362]():

```mermaid
sequenceDiagram
    participant User
    participant Linear4bit
    participant Params4bit
    participant Functional as bnb.functional
    
    User->>Linear4bit: __init__(in_features, out_features)
    Linear4bit->>Params4bit: Create with unquantized data
    Note over Params4bit: bnb_quantized = False<br/>data = FP16/BF16 tensor
    
    User->>Linear4bit: .to("cuda")
    Linear4bit->>Params4bit: .to(device="cuda")
    
    alt Device is CUDA/XPU and not quantized
        Params4bit->>Params4bit: Check bnb_quantized flag
        Params4bit->>Functional: quantize_4bit(weight, blocksize, quant_type)
        Functional-->>Params4bit: w_4bit, quant_state
        Params4bit->>Params4bit: self.data = w_4bit<br/>self.quant_state = quant_state<br/>bnb_quantized = True
        Note over Params4bit: Weight now in uint8/nf4 format
    else Already quantized or meta device
        Params4bit->>Params4bit: Move quant_state to device
    end
    
    Params4bit-->>User: Quantized parameter
```

**Sources:** [bitsandbytes/nn/modules.py:299-313](), [bitsandbytes/nn/modules.py:342-362]()

### Forward Pass Execution

The forward pass automatically handles compute dtype selection, bias casting, and dispatches to optimized kernels [bitsandbytes/nn/modules.py:493-511](), [bitsandbytes/nn/modules.py:527-555]():

```mermaid
flowchart TD
    Start["forward(x)"] --> FixState["fix_4bit_weight_quant_state_from_module<br/>bitsandbytes/nn/modules.py:405"]
    
    FixState --> CheckCPU{x.device == 'cpu'<br/>AND has_avx512bf16<br/>AND inference mode?}
    
    CheckCPU -->|Yes| CPUPack["_convert_weight_packed_for_cpu<br/>bitsandbytes/nn/modules.py:16"]
    CheckCPU -->|No| CheckComputeDtype
    
    CPUPack --> CheckComputeDtype{compute_type_is_set?}
    
    CheckComputeDtype -->|No| SetCompute["set_compute_type(x)<br/>bitsandbytes/nn/modules.py:493"]
    CheckComputeDtype -->|Yes| CastBias
    
    SetCompute --> CastBias["Cast bias to x.dtype if needed"]
    CastBias --> CastInput["Cast x to compute_dtype if set"]
    CastInput --> PrepareWeight["weight = self.weight.t()<br/>(or no transpose for CPU packed)"]
    PrepareWeight --> MatMul["bnb.matmul_4bit(x, weight, bias, quant_state)"]
    MatMul --> CastOutput["output.to(inp_dtype)"]
    CastOutput --> Return["Return output"]
    
    style Start fill:#fff4e1
    style CPUPack fill:#e1ffe1
    style MatMul fill:#e1f5ff
```

**Compute Dtype Handling:**

The layer automatically selects an appropriate compute dtype based on input characteristics:

| Input dtype | Batch size | Default compute_dtype | Warning issued? |
|-------------|------------|----------------------|-----------------|
| `float32` | Any | `float32` | No |
| `bfloat16` | Any | `bfloat16` | No |
| `float16` | Single vector | `float32` (if unset) | Yes - slow inference |
| `float16` | Batch | `float32` (if unset) | Yes - slow training |

**Sources:** [bitsandbytes/nn/modules.py:493-511](), [bitsandbytes/nn/modules.py:527-555]()

## LinearNF4 and LinearFP4 Variants

The library provides two specialized subclasses that pre-configure the quantization type:

```mermaid
classDiagram
    class Linear4bit {
        +str quant_type
        +int blocksize
        +bool compress_statistics
        +__init__(quant_type="fp4")
        +forward(x)
    }
    
    class LinearNF4 {
        +__init__(quant_type="nf4")
    }
    
    class LinearFP4 {
        +__init__(quant_type="fp4")
    }
    
    Linear4bit <|-- LinearNF4
    Linear4bit <|-- LinearFP4
    
    note for LinearNF4 "NormalFloat4: bins with equal area\nunder standard normal N(0,1)\nOptimal for normally distributed weights"
    note for LinearFP4 "Float4: standard floating point\nequally spaced in log space"
```

### LinearNF4: Normal Float 4-bit

`LinearNF4` uses the NF4 (Normal Float 4-bit) data type where quantization bins have equal area under a standard normal distribution N(0,1) [bitsandbytes/nn/modules.py:594-634](). This is optimal for neural network weights which typically follow a normal distribution.

**Sources:** [bitsandbytes/nn/modules.py:594-634]()

### LinearFP4: Float Point 4-bit

`LinearFP4` uses the FP4 (Float Point 4-bit) data type with bins equally spaced in logarithmic space, similar to standard floating-point formats [bitsandbytes/nn/modules.py:558-591]().

**Sources:** [bitsandbytes/nn/modules.py:558-591]()

### Usage Example Pattern

```python
# Initialize with FP16/BF16 weights
model = nn.Sequential(
    Linear4bit(64, 128, quant_type="nf4"),
    nn.ReLU(),
    LinearNF4(128, 64)
)

# Load pre-trained weights (still FP16/BF16)
model.load_state_dict(pretrained_dict)

# Quantization happens here on device movement
model = model.to("cuda")  # Triggers quantization
```

## Params4bit: Custom Parameter Implementation

The `Params4bit` class is a custom `torch.nn.Parameter` subclass that implements lazy quantization and maintains quantization state across device movements and serialization [bitsandbytes/nn/modules.py:212-240]().

### Parameter Attributes and Lifecycle

| Attribute | Type | Description |
|-----------|------|-------------|
| `data` | Tensor | Quantized weight data (uint8/nf4) or unquantized (FP16/BF16) |
| `quant_state` | QuantState | Quantization metadata (absmax, code, blocksize, etc.) |
| `blocksize` | int | Quantization block size (64 for CUDA, 128 for ROCm warp64) |
| `compress_statistics` | bool | Whether to apply nested quantization to absmax |
| `quant_type` | str | `"fp4"` or `"nf4"` |
| `quant_storage` | dtype | Storage dtype for quantized data |
| `bnb_quantized` | bool | Flag indicating if weight has been quantized |
| `module` | Linear4bit | Back-reference to parent module |

**Sources:** [bitsandbytes/nn/modules.py:212-240]()

### Device Movement and Quantization Trigger

```mermaid
flowchart TD
    ToCall[".to(device)"] --> ParseArgs["torch._C._nn._parse_to<br/>Extract device, dtype"]
    
    ParseArgs --> CheckMeta{device == 'meta'<br/>OR bnb_quantized?}
    
    CheckMeta -->|Yes| MoveState["Move quant_state to device<br/>Create new Params4bit"]
    CheckMeta -->|No| CheckCPU{Check if<br/>packing_format_for_cpu?}
    
    CheckCPU -->|Yes, moving to GPU| Unpack["_convert_weight_packed_for_cpu_inverse<br/>bitsandbytes/nn/modules.py:17"]
    CheckCPU -->|No| DoQuantize
    
    Unpack --> DoQuantize["_quantize(device)<br/>bitsandbytes/nn/modules.py:342"]
    DoQuantize --> CallFunc["bnb.functional.quantize_4bit"]
    CallFunc --> UpdateState["self.data = w_4bit<br/>self.quant_state = quant_state<br/>bnb_quantized = True"]
    UpdateState --> SetModule["module.quant_state = quant_state"]
    
    MoveState --> Return["Return new Params4bit"]
    SetModule --> Return
    
    style DoQuantize fill:#e1ffe1
    style UpdateState fill:#fff4e1
```

**Sources:** [bitsandbytes/nn/modules.py:299-327](), [bitsandbytes/nn/modules.py:342-362]()

### CPU Weight Packing for AVX512

When moving quantized weights back to CPU for inference on AVX512-capable hardware, weights are repacked into a CPU-optimized format [bitsandbytes/nn/modules.py:315-326]().

**Sources:** [bitsandbytes/nn/modules.py:315-326]()

### Serialization Support

`Params4bit` supports serialization for saving quantized models to disk or HuggingFace Hub [bitsandbytes/nn/modules.py:513-525]():

```mermaid
sequenceDiagram
    participant User
    participant Linear4bit
    participant Params4bit
    participant QuantState
    participant StateDict
    
    User->>Linear4bit: state_dict()
    Linear4bit->>Linear4bit: _save_to_state_dict()
    
    alt CPU packed format
        Linear4bit->>Params4bit: Check packing_format_for_cpu
        Params4bit->>Params4bit: _convert_weight_packed_for_cpu_inverse
        Note over Params4bit: Convert back to GPU format for storage
    end
    
    Linear4bit->>Params4bit: Call super()._save_to_state_dict()
    Note over StateDict: Saves 'weight' (quantized tensor)
    
    Linear4bit->>QuantState: quant_state.as_dict(packed=True)
    QuantState->>QuantState: pack_dict_to_tensor()<br/>Pack metadata into tensor
    
    QuantState-->>Linear4bit: Dict with tensors:<br/>- absmax<br/>- code<br/>- bitsandbytes__nf4 (packed metadata)
    
    loop For each quant_state component
        Linear4bit->>StateDict: Add 'weight.{component_name}'
    end
    
    StateDict-->>User: Complete state_dict
```

The serialized state dict contains:
- `weight`: Quantized weight tensor (uint8/nf4)
- `weight.absmax`: Block-wise scaling factors
- `weight.code`: Quantization codebook
- `weight.bitsandbytes__nf4` (or `__fp4`): Packed non-tensor metadata (blocksize, shape, dtype, etc.)

**Sources:** [bitsandbytes/nn/modules.py:513-525]()

### Loading Pre-quantized Weights

The `from_prequantized` class method creates a `Params4bit` instance from already-quantized data [bitsandbytes/nn/modules.py:273-297]():

```python
@classmethod
def from_prequantized(cls, data: torch.Tensor, quantized_stats: dict, ...):
    self = torch.Tensor._make_subclass(cls, data.to(device))
    self.quant_state = QuantState.from_dict(qs_dict=quantized_stats, device=device)
    # ... set attributes ...
    return self
```

**Sources:** [bitsandbytes/nn/modules.py:273-297]()

## Embedding4bit: 4-bit Quantized Embeddings

The `Embedding4bit` layer applies 4-bit quantization to embedding tables, enabling memory-efficient storage of large vocabularies [bitsandbytes/nn/modules.py:797-894]().

### Architecture and Forward Pass

```mermaid
flowchart TD
    Start["forward(input)"] --> FixState["fix_4bit_weight_quant_state_from_module<br/>bitsandbytes/nn/modules.py:405"]
    
    FixState --> CheckDiv{embedding_dim %<br/>blocksize == 0?}
    
    CheckDiv -->|Yes| PartialDeq["_forward_with_partial_dequantize<br/>bitsandbytes/nn/modules.py:847"]
    CheckDiv -->|No| FullDeq["Full dequantization path"]
    
    PartialDeq --> EmbedQuant["F.embedding(input, w_4bit_uint8)"]
    EmbedQuant --> EmbedAbsmax["F.embedding(input, absmax)"]
    EmbedAbsmax --> CreateState["Create output_quant_state<br/>with selected absmax values"]
    CreateState --> DeqOutput["dequantize_4bit(output_4bit, output_quant_state)"]
    
    FullDeq --> DeqFull["dequantize_4bit(self.weight.data, self.weight.quant_state)"]
    DeqFull --> EmbedNormal["F.embedding(input, dequantized_weight)"]
    
    DeqOutput --> Return["Return output.to(dtype)"]
    EmbedNormal --> Return
    
    style PartialDeq fill:#e1ffe1
    style FullDeq fill:#fff4e1
```

### Partial Dequantization Optimization

When `embedding_dim` is divisible by `blocksize`, the layer uses an optimized path that avoids fully dequantizing the entire embedding table [bitsandbytes/nn/modules.py:847-878](). Instead, it:

1. Performs embedding lookup on the quantized (uint8) weight data
2. Performs embedding lookup on the absmax scaling factors
3. Creates a new `QuantState` for just the selected embeddings
4. Dequantizes only the selected embeddings

This significantly reduces memory bandwidth for inference with large vocabularies.

**Sources:** [bitsandbytes/nn/modules.py:847-878](), [bitsandbytes/nn/modules.py:883-894]()

### EmbeddingFP4 and EmbeddingNF4

Similar to linear layers, specialized embedding variants are provided [bitsandbytes/nn/modules.py:897-932]():

```python
class EmbeddingFP4(Embedding4bit):
    def __init__(self, num_embeddings, embedding_dim, quant_type="fp4", ...):
        super().__init__(...)

class EmbeddingNF4(Embedding4bit):
    def __init__(self, num_embeddings, embedding_dim, quant_type="nf4", ...):
        super().__init__(...)
```

**Sources:** [bitsandbytes/nn/modules.py:897-932]()

## QLoRA Training Support

4-bit layers are designed to support QLoRA (Quantized Low-Rank Adaptation) training, where base model weights remain frozen in 4-bit format while trainable adapters are added.

### Training Configuration

| Component | Setting | Behavior |
|-----------|---------|----------|
| 4-bit weights | `requires_grad=False` | Frozen, not updated by optimizer |
| Bias | `requires_grad=True` (if present) | Trainable in full precision |
| Compute dtype | Auto-detected or set | Forward pass computation precision |
| Gradients | Computed only for inputs | `grad_B=None` in backward pass |

### Backward Pass Behavior

During backpropagation through 4-bit layers:
1. Weights are dequantized to full precision
2. Gradients are computed for **inputs only** (`grad_A`)
3. No gradients are computed for weights (`grad_B=None`)
4. This enables gradient flow through frozen quantized layers to trainable adapters

**Sources:** [tests/test_modules.py:283-349]()

## FSDP (Fully Sharded Data Parallel) Integration

### Quantization State Recovery Mechanism

When using PyTorch FSDP for distributed training, the `quant_state` reference can be lost during shard/unshard operations. The `fix_4bit_weight_quant_state_from_module` function recovers it [bitsandbytes/nn/modules.py:405-420]():

```mermaid
flowchart TD
    Forward["forward(x) called"] --> CheckState{"weight.quant_state<br/>is None?"}
    
    CheckState -->|No| Continue["Proceed with forward"]
    CheckState -->|Yes| CheckModule{"module.quant_state<br/>exists?"}
    
    CheckModule -->|No| Error["Warn: FP4 state not initialized<br/>Call .cuda() first"]
    CheckModule -->|Yes| ValidateShape{"weight.shape[1]<br/>== 1?"}
    
    ValidateShape -->|Yes| CheckParams{"isinstance(weight,<br/>Params4bit)?"}
    ValidateShape -->|No| Error2["Assertion error:<br/>Invalid weight shape"]
    
    CheckParams -->|No| CreateParams["weight = Params4bit(weight)<br/>Set bnb_quantized=True"]
    CheckParams -->|Yes| RecoverState
    
    CreateParams --> RecoverState["weight.quant_state = module.quant_state"]
    RecoverState --> Continue
    
    Error --> Continue
    Error2 --> Fail["Raise error"]
    Continue --> RestOfForward["Continue forward pass"]
    
    style RecoverState fill:#e1ffe1
    style CheckState fill:#fff4e1
```

This function is called at the beginning of every `forward()` pass to ensure `quant_state` is available.

**Sources:** [bitsandbytes/nn/modules.py:405-420](), [bitsandbytes/nn/modules.py:528](), [bitsandbytes/nn/modules.py:884]()

### FSDP + QLoRA Training Pattern

```python
# Initialize model with 4-bit layers
model = nn.Sequential(
    LinearNF4(1024, 4096),
    nn.ReLU(),
    LinearNF4(4096, 1024)
)

# Move to device (triggers quantization)
model = model.to("cuda")

# Wrap with FSDP
from torch.distributed.fsdp import FullyShardedDataParallel as FSDP
model = FSDP(model)

# During training, fix_4bit_weight_quant_state_from_module
# automatically recovers quant_state after unshard operations
output = model(input)  # Works correctly
```

**Sources:** [tests/test_modules.py:494]()

## CPU Inference Optimizations

### AVX512-BF16 Support

On CPUs with AVX512_BF16 instruction set support, 4-bit weights are repacked into a CPU-optimized format during inference [bitsandbytes/nn/modules.py:16]():

```mermaid
sequenceDiagram
    participant Forward
    participant Module as Linear4bit
    participant Check as has_avx512bf16()
    participant Convert as _convert_weight_packed_for_cpu
    participant MatMul as bnb.matmul_4bit
    
    Forward->>Module: forward(x)
    Module->>Check: Check CPU capability
    
    alt x.device == 'cpu' AND AVX512BF16 AND inference
        Module->>Convert: _convert_weight_packed_for_cpu(weight, quant_state)
        Note over Convert: Repack weights for CPU SIMD
        Convert-->>Module: packed_weight, updated_quant_state
        Module->>Module: Set quant_state.packing_format_for_cpu = True
    end
    
    Module->>MatMul: matmul_4bit(x, weight, quant_state)
    Note over MatMul: Uses optimized CPU kernels<br/>for packed format
    MatMul-->>Module: output
    Module-->>Forward: output
```

### Conditions for CPU Packing

CPU weight packing is enabled when **all** of the following conditions are met:
1. `x.device.type == "cpu"` - Input is on CPU
2. `self.support_avx512bf16_for_cpu == True` - CPU supports AVX512_BF16
3. `not self.training` - Model is in inference mode
4. `x.requires_grad == False` - Input doesn't require gradients
5. `not getattr(quant_state, "packing_format_for_cpu", False)` - Not already packed

**Sources:** [bitsandbytes/nn/modules.py:531-538]()

### Weight Format Persistence

The CPU packing is applied **in-place** to the weight tensor and persists across forward passes. When moving the layer back to GPU or saving state, the format is automatically converted back [bitsandbytes/nn/modules.py:518-521]().

**Sources:** [bitsandbytes/nn/modules.py:518-521]()

## Complete Class Hierarchy

```mermaid
classDiagram
    class torch_nn_Linear {
        <<PyTorch>>
        +weight: Parameter
        +bias: Parameter
        +forward(x)
    }
    
    class torch_nn_Parameter {
        <<PyTorch>>
        +data: Tensor
        +requires_grad: bool
    }
    
    class Linear4bit {
        +weight: Params4bit
        +quant_state: QuantState
        +compute_dtype: dtype
        +compute_type_is_set: bool
        +support_avx512bf16_for_cpu: bool
        +__init__(...)
        +set_compute_type(x)
        +_save_to_state_dict(...)
        +forward(x)
    }
    
    class LinearFP4 {
        +__init__(quant_type="fp4")
    }
    
    class LinearNF4 {
        +__init__(quant_type="nf4")
    }
    
    class Params4bit {
        +quant_state: QuantState
        +blocksize: int
        +compress_statistics: bool
        +quant_type: str
        +quant_storage: dtype
        +bnb_quantized: bool
        +module: Linear4bit
        +__new__(...)
        +from_prequantized(...)
        +_quantize(device)
        +to(device)
        +cuda()
        +cpu()
    }
    
    class torch_nn_Embedding {
        <<PyTorch>>
        +weight: Parameter
        +forward(input)
    }
    
    class Embedding4bit {
        +weight: Params4bit
        +quant_state: QuantState
        +__init__(...)
        +_forward_with_partial_dequantize(input)
        +forward(input)
    }
    
    class EmbeddingFP4 {
        +__init__(quant_type="fp4")
    }
    
    class EmbeddingNF4 {
        +__init__(quant_type="nf4")
    }
    
    torch_nn_Linear <|-- Linear4bit
    Linear4bit <|-- LinearFP4
    Linear4bit <|-- LinearNF4
    
    torch_nn_Parameter <|-- Params4bit
    Linear4bit --> Params4bit : contains
    
    torch_nn_Embedding <|-- Embedding4bit
    Embedding4bit <|-- EmbeddingFP4
    Embedding4bit <|-- EmbeddingNF4
    Embedding4bit --> Params4bit : contains
```

**Sources:** [bitsandbytes/nn/modules.py:212-932](), [bitsandbytes/nn/__init__.py:1-19]()

## Usage Guidelines and Best Practices

### Recommended Workflow

1. **Initialize layers with target dimensions:**
   ```python
   layer = LinearNF4(input_features=1024, output_features=2048)
   ```

2. **Load pre-trained weights (optional):**
   ```python
   layer.load_state_dict(pretrained_state_dict)
   ```

3. **Move to device to trigger quantization:**
   ```python
   layer = layer.to("cuda")  # Quantization happens here
   ```

4. **For training, ensure weights are frozen:**
   ```python
   layer.weight.requires_grad = False  # Already default
   ```

### Memory Efficiency

4-bit quantization provides approximately **75% memory reduction** compared to FP16:

| Precision | Bytes per parameter | Relative memory |
|-----------|---------------------|-----------------|
| FP32 | 4 | 400% |
| FP16/BF16 | 2 | 200% |
| INT8 | 1 | 100% |
| NF4/FP4 | 0.5 | 50% |
| NF4+nested quantization | ~0.5 + overhead | <50% |

### Warnings and Edge Cases

The library issues warnings for potentially suboptimal configurations:

1. **FP16 input with FP32 compute (single vector):**
   - Warning: "This will lead to slow inference"
   - Solution: Set `compute_dtype=torch.float16` or use batch inference

2. **FP16 input with FP32 compute (batch):**
   - Warning: "This will lead to slow inference or training speed"
   - Solution: Set appropriate `compute_dtype`

3. **Embedding dimension not divisible by blocksize:**
   - Warning: "This will lead to slow inference"
   - Partial dequantization optimization cannot be used

**Sources:** [bitsandbytes/nn/modules.py:493-511](), [bitsandbytes/nn/modules.py:841-845]()

---

# Page: 8-bit Quantized Layers

# 8-bit Quantized Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/nn/__init__.py](bitsandbytes/nn/__init__.py)
- [bitsandbytes/nn/modules.py](bitsandbytes/nn/modules.py)
- [docs/source/reference/nn/linear8bit.mdx](docs/source/reference/nn/linear8bit.mdx)
- [tests/helpers.py](tests/helpers.py)
- [tests/test_linear4bit.py](tests/test_linear4bit.py)
- [tests/test_linear8bitlt.py](tests/test_linear8bitlt.py)
- [tests/test_modules.py](tests/test_modules.py)

</details>



## Purpose and Scope

This document describes the 8-bit quantized neural network layers provided by bitsandbytes, specifically `Linear8bitLt` and `Embedding8bit`. These layers implement the **LLM.int8()** algorithm for memory-efficient inference and training of large language models. For 4-bit quantization layers (QLoRA), see [4-bit Quantized Layers](#4.1). For details on the underlying quantization operations, see [Quantization and Dequantization Operations](#3.1). For information about the custom parameter types, see [Custom Parameter Types](#4.3).

The 8-bit layers quantize weights to int8 format with row-wise or vector-wise scaling factors, reducing memory consumption by approximately 75% compared to float16/bfloat16 weights while maintaining accuracy through selective outlier preservation.

**Sources:** [bitsandbytes/nn/modules.py:935-1100](), [CHANGELOG.md:15-47]()

## Overview: 8-bit Quantization Architecture

The 8-bit quantization system consists of three main components that work together to enable memory-efficient neural network operations:

```mermaid
graph TB
    subgraph "8-bit Layer Components"
        Layer["Linear8bitLt or Embedding8bit<br/>nn.Module subclass"]
        Params["Int8Params<br/>Custom nn.Parameter"]
        State["MatmulLtState<br/>Quantization metadata"]
    end
    
    subgraph "Quantization Process"
        FP16["FP16/BF16 Weights<br/>Original precision"]
        Quant["int8_vectorwise_quant<br/>bnb.functional"]
        INT8["INT8 Weights<br/>Quantized data"]
        Stats["CB, SCB<br/>Scaling factors"]
    end
    
    subgraph "Forward Pass"
        Input["Input Tensor<br/>FP16/BF16"]
        Matmul["bnb.matmul<br/>8-bit matrix multiply"]
        Output["Output Tensor<br/>Original dtype"]
    end
    
    Layer --> Params
    Layer --> State
    Params --> FP16
    FP16 --> Quant
    Quant --> INT8
    Quant --> Stats
    INT8 --> Params
    Stats --> Params
    Stats --> State
    
    Input --> Matmul
    Params --> Matmul
    State --> Matmul
    Matmul --> Output
    
    style Layer fill:#e1f5ff
    style Params fill:#fff4e1
    style State fill:#ffe1e1
```

**Diagram: 8-bit Quantization System Architecture**

The system uses **lazy quantization**: weights remain in FP16/BF16 until the first `.to("cuda")` call, at which point they are quantized to int8 format. The `Int8Params` custom parameter type manages this transition, while `MatmulLtState` tracks quantization metadata like scaling factors and outlier indices.

**Sources:** [bitsandbytes/nn/modules.py:637-727](), [bitsandbytes/nn/modules.py:935-1100]()

## Linear8bitLt Layer

### Class Definition and Initialization

`Linear8bitLt` is the primary 8-bit linear layer implementing the LLM.int8() algorithm. It extends `torch.nn.Linear` with int8 weight quantization and optional outlier handling.

```mermaid
classDiagram
    class nn_Linear {
        +Tensor weight
        +Tensor bias
        +int in_features
        +int out_features
        +forward(x)
    }
    
    class Linear8bitLt {
        +Int8Params weight
        +MatmulLtState state
        +float threshold
        +Optional index
        +init_8bit_state()
        +forward(x)
        +_save_to_state_dict()
        +_load_from_state_dict()
    }
    
    class Int8Params {
        +Tensor data
        +Tensor CB
        +Tensor SCB
        +bool has_fp16_weights
        +_quantize(device)
        +to()
    }
    
    class MatmulLtState {
        +Tensor CB
        +Tensor SCB
        +float threshold
        +bool has_fp16_weights
        +bool use_pool
        +bool is_training
        +Tensor idx
    }
    
    nn_Linear <|-- Linear8bitLt
    Linear8bitLt --> Int8Params : weight
    Linear8bitLt --> MatmulLtState : state
```

**Diagram: Linear8bitLt Class Structure**

**Constructor Parameters:**
- `input_features` (int): Number of input features
- `output_features` (int): Number of output features  
- `bias` (bool, default=True): Whether to include bias term
- `has_fp16_weights` (bool, default=True): If False, weights are quantized to int8; if True, weights remain in FP16
- `threshold` (float, default=0.0): Outlier threshold for LLM.int8() mixed-precision decomposition
- `index` (Optional): Custom indexing parameter
- `device` (Optional): Target device

**Sources:** [bitsandbytes/nn/modules.py:967-1000]()

### Lazy Quantization and Device Movement

The quantization process is **lazy** and triggered during device movement:

```mermaid
sequenceDiagram
    participant User
    participant Linear8bitLt
    participant Int8Params
    participant Functional as bnb.functional
    
    User->>Linear8bitLt: __init__(64, 128, has_fp16_weights=False)
    Linear8bitLt->>Int8Params: Create weight parameter (FP16)
    Note over Int8Params: Weight remains FP16 initially
    
    User->>Linear8bitLt: .to("cuda")
    Linear8bitLt->>Int8Params: .to("cuda")
    Int8Params->>Int8Params: Check: device != "meta" and data.device == "cpu"
    Int8Params->>Int8Params: _quantize(device)
    Int8Params->>Functional: int8_vectorwise_quant(weight)
    Functional-->>Int8Params: CB (int8 weights), SCB (scales), _
    Int8Params->>Int8Params: Store CB, SCB
    Note over Int8Params: Weight now quantized
    
    User->>Linear8bitLt: forward(x)
    Linear8bitLt->>Linear8bitLt: init_8bit_state() if needed
    Note over Linear8bitLt: Move CB, SCB to state
    Linear8bitLt->>Functional: bnb.matmul(x, weight, state)
    Functional-->>Linear8bitLt: output
```

**Diagram: Lazy Quantization Flow in Linear8bitLt**

The key insight is that quantization occurs in `Int8Params.to()` when moving from CPU to a compute device. The `_quantize()` method calls `bnb.functional.int8_vectorwise_quant()` to produce:
- **CB**: Quantized int8 weights
- **SCB**: Row-wise or vector-wise scaling factors
- The quantized data is stored directly in the parameter's `.data` attribute

**Sources:** [bitsandbytes/nn/modules.py:654-665](), [bitsandbytes/nn/modules.py:702-726]()

### Forward Pass and State Management

The forward pass performs int8 matrix multiplication with automatic state initialization:

```mermaid
flowchart TD
    Start["forward(x)"] --> SetTraining["state.is_training = self.training"]
    SetTraining --> CheckCB{"weight.CB<br/>is not None?"}
    
    CheckCB -->|Yes| InitState["init_8bit_state():<br/>Move CB, SCB to state<br/>Clear weight.CB, weight.SCB"]
    CheckCB -->|No| CheckBias
    
    InitState --> CheckBias{"bias is not None<br/>and bias.dtype != x.dtype?"}
    CheckBias -->|Yes| CastBias["Cast bias to x.dtype"]
    CheckBias -->|No| Matmul
    CastBias --> Matmul["output = bnb.matmul(x, weight, bias, state)"]
    
    Matmul --> CheckUpdate{"not state.has_fp16_weights<br/>and state.CB is not None?"}
    CheckUpdate -->|Yes| UpdateWeight["weight.data = state.CB"]
    CheckUpdate -->|No| Return
    UpdateWeight --> Return["return output"]
    
    style InitState fill:#e1f5ff
    style Matmul fill:#fff4e1
    style UpdateWeight fill:#ffe1e1
```

**Diagram: Linear8bitLt Forward Pass Logic**

**Key Operations:**

1. **State Initialization**: On first forward pass, `init_8bit_state()` transfers the quantization buffers (CB, SCB) from the parameter to the state object, then clears them from the parameter to avoid duplication.
2. **Bias Casting**: The bias is dynamically cast to match the input dtype since autograd doesn't handle this automatically for custom parameters.
3. **Matrix Multiplication**: Calls `bnb.matmul()` which dispatches to the appropriate 8-bit kernel based on state configuration (with or without outlier handling).
4. **Weight Data Update**: For quantized inference (`has_fp16_weights=False`), the weight's `.data` attribute is updated to point to `state.CB` to ensure the quantized data is accessible.

**Sources:** [bitsandbytes/nn/modules.py:1085-1099](), [bitsandbytes/nn/modules.py:1064-1068]()

### LLM.int8() Outlier Handling

When `threshold > 0.0`, the layer uses **mixed-precision decomposition** to handle outliers:

```mermaid
graph TB
    subgraph "Weight Matrix Decomposition"
        W["Weight Matrix W<br/>(float16)"]
        Outliers["Outlier Columns<br/>abs(W[:, i]) > threshold"]
        Regular["Regular Columns<br/>Quantized to int8"]
    end
    
    subgraph "Forward Pass with Outliers"
        X["Input X"]
        Split["Split columns by<br/>outlier indices"]
        
        RegularPath["Regular Matmul:<br/>X @ W_int8<br/>(int8 computation)"]
        OutlierPath["Outlier Matmul:<br/>X @ W_fp16<br/>(fp16 computation)"]
        
        Combine["Combine results"]
        Output["Output"]
    end
    
    W --> Outliers
    W --> Regular
    
    X --> Split
    Split --> RegularPath
    Split --> OutlierPath
    Outliers --> OutlierPath
    Regular --> RegularPath
    
    RegularPath --> Combine
    OutlierPath --> Combine
    Combine --> Output
    
    style Outliers fill:#ffe1e1
    style Regular fill:#e1f5ff
```

**Diagram: LLM.int8() Mixed-Precision Decomposition**

The threshold mechanism identifies columns with large magnitude values (outliers) and processes them separately in FP16 to maintain accuracy. The `MatmulLtState.idx` tensor stores outlier column indices, and `state.use_pool` is enabled when `threshold > 0.0` and `has_fp16_weights=False`.

**Configuration:**
- `threshold=0.0`: Pure int8 quantization, no outlier handling
- `threshold=3.0`: Recommended for LLM.int8(), columns with values > 3.0 standard deviations are treated as outliers
- `threshold=6.0`: More aggressive quantization, fewer outliers preserved

**Sources:** [bitsandbytes/nn/modules.py:992-996](), [tests/test_modules.py:56-68](), [tests/test_modules.py:146-160]()

### Serialization and State Persistence

`Linear8bitLt` implements custom serialization to save quantized weights:

| State Dict Key | Content | Shape | Description |
|---------------|---------|-------|-------------|
| `weight` | int8 tensor | `(out_features, in_features)` | Quantized weights (CB) |
| `SCB` | float tensor | `(out_features,)` | Row-wise scaling factors |
| `weight_format` | uint8 scalar | `()` | Format identifier (0 = row-major) |
| `bias` | float tensor | `(out_features,)` | Bias term (if present) |

**Serialization Flow:**

```mermaid
sequenceDiagram
    participant User
    participant Linear8bitLt
    participant StateDict
    participant Storage
    
    User->>Linear8bitLt: state_dict()
    Linear8bitLt->>Linear8bitLt: _save_to_state_dict()
    
    alt weight.SCB exists
        Linear8bitLt->>StateDict: Add "SCB" from weight.SCB
    else state.SCB exists
        Linear8bitLt->>StateDict: Add "SCB" from state.SCB
    end
    
    Linear8bitLt->>StateDict: Add "weight_format" = 0
    Note over StateDict: Format 0 = row-major
    
    StateDict->>Storage: Save to disk/hub
    
    Storage->>Linear8bitLt: load_state_dict()
    Linear8bitLt->>Linear8bitLt: _load_from_state_dict()
    Linear8bitLt->>Linear8bitLt: Copy SCB to weight.SCB
    Linear8bitLt->>Linear8bitLt: Sync state.SCB with weight.SCB
```

**Diagram: Linear8bitLt Serialization Process**

**Important Notes:**
1. The quantized weights (CB) are stored as the `weight` parameter directly in int8 format
2. Scaling factors (SCB) are saved as a separate tensor in the state dict
3. The `weight_format` field is saved for backward compatibility
4. When loading, the module must already be quantized (call `.cuda()` before `.load_state_dict()`)

**Sources:** [bitsandbytes/nn/modules.py:1001-1024](), [bitsandbytes/nn/modules.py:1025-1062](), [bitsandbytes/nn/modules.py:729-748]()

## Embedding8bit Layer

### Architecture and Row-wise Quantization

`Embedding8bit` implements 8-bit quantization for embedding layers using **row-wise** quantization:

```mermaid
graph LR
    subgraph "Embedding8bit Structure"
        Weight["Int8Params weight<br/>Shape: (num_embeddings, embedding_dim)<br/>dtype: int8"]
        SCB["Row Stats (SCB)<br/>Shape: (num_embeddings,)<br/>Scaling factor per embedding"]
    end
    
    subgraph "Forward Pass"
        Input["Input indices<br/>Shape: (batch, seq_len)"]
        Lookup1["F.embedding(input, weight)<br/>Quantized lookup"]
        Lookup2["F.embedding(input, SCB.view(-1, 1))<br/>Scale lookup"]
        Multiply["output * (scales / 127.0)"]
        Output["Dequantized embeddings"]
    end
    
    Input --> Lookup1
    Input --> Lookup2
    Weight --> Lookup1
    SCB --> Lookup2
    
    Lookup1 --> Multiply
    Lookup2 --> Multiply
    Multiply --> Output
    
    style Weight fill:#e1f5ff
    style SCB fill:#fff4e1
```

**Diagram: Embedding8bit Forward Pass**

Each embedding vector is quantized independently with its own scaling factor, stored in the `SCB` tensor. During the forward pass:

1. **Quantized Lookup**: Standard embedding lookup retrieves int8 vectors
2. **Scale Lookup**: Another embedding lookup retrieves the corresponding scaling factors  
3. **Dequantization**: Multiply by `(scale / 127.0)` to restore original magnitude
4. **Dtype Conversion**: Cast back to the original embedding dtype

**Sources:** [bitsandbytes/nn/modules.py:750-795](), [bitsandbytes/nn/modules.py:779-794]()

### Initialization and Quantization

```mermaid
sequenceDiagram
    participant User
    participant Embedding8bit
    participant Int8Params
    participant Functional
    
    User->>Embedding8bit: __init__(num_embeddings=1000, embedding_dim=512)
    Embedding8bit->>Embedding8bit: Call super().__init__()
    Note over Embedding8bit: Creates FP16/BF16 weight
    Embedding8bit->>Int8Params: Wrap weight as Int8Params
    Note over Int8Params: has_fp16_weights=False, requires_grad=False
    
    User->>Embedding8bit: .to("cuda")
    Embedding8bit->>Int8Params: .to("cuda")
    Int8Params->>Int8Params: _quantize("cuda")
    Int8Params->>Functional: int8_vectorwise_quant(weight)
    Functional-->>Int8Params: CB (int8), SCB (scales)
    Int8Params->>Int8Params: weight.data = CB
    Int8Params->>Int8Params: weight.SCB = SCB
    
    User->>Embedding8bit: forward(input)
    alt weight.SCB not exists
        Embedding8bit-->>User: RuntimeError("Not quantized")
    else
        Embedding8bit->>Embedding8bit: Perform lookup and dequantization
        Embedding8bit-->>User: embeddings
    end
```

**Diagram: Embedding8bit Initialization and Quantization Flow**

**Key Characteristics:**
- Weights are always quantized (`has_fp16_weights=False`) and frozen (`requires_grad=False`)
- The constructor wraps the standard `nn.Embedding` weight with `Int8Params`
- Quantization is mandatory - calling `forward()` without quantization raises a `RuntimeError`
- Serialization is **not supported** - attempting to save raises `NotImplementedError`

**Sources:** [bitsandbytes/nn/modules.py:770-774](), [bitsandbytes/nn/modules.py:776-781]()

## Int8Params Custom Parameter

### Design and Lazy Quantization

`Int8Params` is a custom `torch.nn.Parameter` subclass that manages the int8 quantization lifecycle:

```mermaid
classDiagram
    class torch_nn_Parameter {
        <<PyTorch>>
        +Tensor data
        +bool requires_grad
    }
    
    class Int8Params {
        +Tensor data
        +Tensor CB
        +Tensor SCB
        +bool has_fp16_weights
        +bool requires_grad
        
        +_quantize(device) Int8Params
        +cpu() Int8Params
        +cuda(device) Int8Params
        +xpu(device) Int8Params
        +to() Int8Params
        +__deepcopy__() Int8Params
    }
    
    torch_nn_Parameter <|-- Int8Params
```

**Diagram: Int8Params Class Hierarchy**

**Attributes:**
- `data`: The actual tensor data (FP16 before quantization, int8 after)
- `CB`: Quantized int8 weights (Code Book)
- `SCB`: Scaling factors (Scale Code Book)  
- `has_fp16_weights`: If True, keeps weights in FP16; if False, quantizes to int8
- `requires_grad`: Gradient tracking flag

**Sources:** [bitsandbytes/nn/modules.py:637-652](), [bitsandbytes/nn/modules.py:654-665](), [bitsandbytes/nn/modules.py:702-726]()

### Device Movement and Deepcopy

The `to()` method handles both quantization and device movement:

```mermaid
flowchart TD
    Start["Int8Params.to(device, dtype, ...)"] --> Parse["Parse arguments"]
    Parse --> CheckQuant{"data.dtype == int8?<br/>(Already quantized?)"}
    
    CheckQuant -->|No| CheckDevice{"device != 'meta'<br/>and data.device == 'cpu'?"}
    CheckQuant -->|Yes| AlreadyQuant["is_quantized = True"]
    
    CheckDevice -->|Yes| Quantize["_quantize(device):<br/>int8_vectorwise_quant<br/>Store CB, SCB"]
    CheckDevice -->|No| CreateNew
    
    AlreadyQuant --> CreateNew["new_param = Int8Params(<br/>  super().to(...),<br/>  requires_grad,<br/>  has_fp16_weights)"]
    Quantize --> Return["return self"]
    
    CreateNew --> CopyStats{"is_quantized?"}
    CopyStats -->|Yes| MoveCB["new_param.CB = data<br/>Move SCB to device"]
    CopyStats -->|No| ReturnNew
    MoveCB --> ReturnNew["return new_param"]
    
    style Quantize fill:#e1f5ff
    style MoveCB fill:#fff4e1
```

**Diagram: Int8Params Device Movement Logic**

**Sources:** [bitsandbytes/nn/modules.py:702-726](), [bitsandbytes/nn/modules.py:676-686]()

## Usage Patterns

### Basic Inference Setup

```python
# Example inference setup with quantized weights
import torch
import bitsandbytes as bnb

fp16_model = torch.nn.Sequential(
    torch.nn.Linear(512, 1024),
    torch.nn.Linear(1024, 512)
)

int8_model = torch.nn.Sequential(
    bnb.nn.Linear8bitLt(512, 1024, has_fp16_weights=False),
    bnb.nn.Linear8bitLt(1024, 512, has_fp16_weights=False)
)

int8_model.load_state_dict(fp16_model.state_dict())
int8_model = int8_model.to("cuda")

input_tensor = torch.randn(8, 512, device="cuda", dtype=torch.float16)
output = int8_model(input_tensor)
```

**Reference:** [bitsandbytes/nn/modules.py:943-964]()

### LLM.int8() with Outlier Handling

```python
layer = bnb.nn.Linear8bitLt(
    input_features=4096,
    output_features=4096,
    threshold=3.0,
    has_fp16_weights=False
)
layer = layer.to("cuda").half()
output = layer(input_tensor)

if layer.state.idx is not None:
    print(f"Outlier columns: {layer.state.idx.numel()}")
```

**Reference:** [tests/test_modules.py:56-68](), [tests/test_modules.py:146-160]()

**Sources:** [bitsandbytes/nn/modules.py:935-1100](), [tests/test_modules.py:55-233]()

## Technical Notes and Limitations

### Backward Compatibility

Starting with v0.45.0, the serialization format was improved to use a unified row-major format mapped via `INVERSE_LINEAR_8BIT_WEIGHTS_FORMAT_MAPPING`.

**Sources:** [bitsandbytes/nn/modules.py:729-748](), [CHANGELOG.md:15-38]()

### Known Limitations

1. **Embedding8bit serialization**: Saving/loading is not implemented - raises `NotImplementedError`
2. **Pre-quantization requirement**: When loading state dicts, the module must already be quantized (on CUDA/XPU) before calling `load_state_dict()`

**Sources:** [bitsandbytes/nn/modules.py:776-777](), [bitsandbytes/nn/modules.py:1048-1054]()

---

# Page: Custom Parameter Types

# Custom Parameter Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/nn/__init__.py](bitsandbytes/nn/__init__.py)
- [bitsandbytes/nn/modules.py](bitsandbytes/nn/modules.py)
- [tests/helpers.py](tests/helpers.py)
- [tests/test_linear4bit.py](tests/test_linear4bit.py)
- [tests/test_linear8bitlt.py](tests/test_linear8bitlt.py)
- [tests/test_modules.py](tests/test_modules.py)

</details>



## Purpose and Scope

This document details the custom `torch.nn.Parameter` subclasses implemented in `bitsandbytes`—specifically `Params4bit` and `Int8Params`—to handle lazy quantization for neural network weights. These parameter types enable seamless integration of quantized weights into PyTorch's native module and parameter systems while deferring the actual quantization operation until weights are explicitly moved to an accelerator device.

For related information about quantized layers, see 4-bit Quantized Layers and 8-bit Quantized Layers. For core quantization primitives, see Quantization and Dequantization Operations. For state management, see QuantState and State Management.

Sources: `[bitsandbytes/nn/modules.py:212-727]()`, `[bitsandbytes/nn/__init__.py:1-19]()`

---

## Overview

Bitsandbytes defines two specialized parameter subclasses to manage quantized weights:

| Parameter Class | Quantization Type | Associated Modules | Storage Dtype |
|----------------|-------------------|-------------------|----------------|
| `Params4bit` | 4-bit (`nf4` / `fp4`) | `Linear4bit`, `Embedding4bit`, `LinearNF4`, `LinearFP4` | `torch.uint8` or `torch.float32` |
| `Int8Params` | 8-bit integer (`int8`) | `Linear8bitLt`, `Embedding8bit` | `torch.int8` |

Both classes implement **lazy quantization**: weights remain in their original precision (`torch.float16`, `torch.bfloat16`, or `torch.float32`) when initialized. Quantization is triggered dynamically when the parameter or its parent module is moved to a compute device via `.to()`, `.cuda()`, or `.xpu()`.

```mermaid
graph TB
    subgraph "Initialization Space"
        FP16["torch.nn.Parameter<br/>(fp16/bf16/fp32)"] --> Create["Params4bit.__new__()<br/>Int8Params.__new__()<br/>bnb_quantized=False"]
    end
    
    subgraph "Device Dispatch Space"
        Create --> ToMethod["Params4bit.to()<br/>Int8Params.to()"]
        ToMethod --> CheckQuant{"bnb_quantized<br/>flag?"}
    end
    
    subgraph "Quantization Execution Space"
        CheckQuant -->|False| QuantizeFn["_quantize(device)<br/>quantize_4bit() / int8_vectorwise_quant()"]
        QuantizeFn --> SetFlag["bnb_quantized=True<br/>Store QuantState / SCB / CB"]
    end
    
    subgraph "Execution Ready Space"
        CheckQuant -->|True| MoveExisting["Move existing<br/>quantized tensor & state"]
        SetFlag --> Ready["Forward Pass Ready"]
        MoveExisting --> Ready
    end
```
*Figure 1: Lazy Quantization Workflow bridging high-level parameter initialization to internal quantization functions.*

Sources: `[bitsandbytes/nn/modules.py:212-403]`, `[bitsandbytes/nn/modules.py:637-727]()`

---

## Params4bit Implementation

### Class Structure and Initialization

`Params4bit` inherits from `torch.nn.Parameter` using `torch.Tensor._make_subclass()` to preserve parameter mechanics while supporting metadata injection.

```mermaid
classDiagram
    class torch_nn_Parameter {
        <<PyTorch Built-in>>
        +Tensor data
        +bool requires_grad
    }
    
    class Params4bit {
        +Tensor data
        +bool requires_grad
        +int blocksize
        +bool compress_statistics
        +str quant_type
        +QuantState quant_state
        +dtype quant_storage
        +bool bnb_quantized
        +nn.Module module
        +__new__()
        +_quantize(device)
        +to(*args, **kwargs)
        +cuda(device)
        +cpu()
        +xpu(device)
        +from_prequantized()
    }
    
    class QuantState {
        +Tensor absmax
        +Tensor code
        +int blocksize
        +str quant_type
        +dtype dtype
        +bool nested
        +torch.Size shape
    }
    
    torch_nn_Parameter <|-- Params4bit
    Params4bit --> QuantState : "references"
```
*Figure 2: `Params4bit` Class Hierarchy and `QuantState` Association.*

Sources: `[bitsandbytes/nn/modules.py:212-241]()`

Key attributes configured during `__new__` include:
- `blocksize`: Quantization block size (e.g., 64 or 128) `[bitsandbytes/nn/modules.py:212-241]()`.
- `compress_statistics`: Enables nested quantization on scaling factors `[bitsandbytes/nn/modules.py:212-241]()`.
- `quant_type`: String identifier, either `"fp4"` or `"nf4"` `[bitsandbytes/nn/modules.py:212-241]()`.
- `quant_storage`: Underlying storage tensor type (`torch.uint8` or `torch.float32`) `[bitsandbytes/nn/modules.py:212-241]()`.
- `module`: Back-reference to the parent `Linear4bit` or `Embedding4bit` module for FSDP recovery `[bitsandbytes/nn/modules.py:212-241]()`.

### Lazy Quantization Mechanism

The `to()` method intercepts device migration to execute quantization on demand:

```mermaid
flowchart TD
    Start["Params4bit.to(*args, **kwargs)"] --> Parse["torch._C._nn._parse_to()<br/>Extract device & dtype"]
    Parse --> CheckMeta{"device.type<br/>== 'meta'?"}
    CheckMeta -->|Yes| SkipQuant["Skip quantization<br/>for meta device"]
    CheckMeta -->|No| CheckQuant{"bnb_quantized<br/>== False?"}
    CheckQuant -->|Yes| DoQuant["Params4bit._quantize(device)"]
    CheckQuant -->|No| MoveState["Move existing<br/>quant_state to device"]
    
    DoQuant --> CallFunc["bnb.functional.quantize_4bit<br/>(data, blocksize, quant_type)"]
    CallFunc --> Store["self.data = w_4bit<br/>self.quant_state = quant_state"]
    Store --> SetModule["module.quant_state = quant_state<br/>if module is not None"]
    SetModule --> SetFlag["bnb_quantized = True"]
    
    SkipQuant --> CreateNew["Create new Params4bit<br/>with attributes"]
    MoveState --> MoveQS["quant_state.to(device)"]
    MoveQS --> CreateNew
    SetFlag --> Return["Return self"]
    CreateNew --> Return
```
*Figure 3: `Params4bit.to()` Device Movement and Quantization Flow.*

Sources: `[bitsandbytes/nn/modules.py:299-362]()`

### CPU-Specific Weight Repacking

When quantized 4-bit weights are loaded onto a CPU supporting `AVX512-BF16`, `Params4bit` and its modules invoke repacking utilities to accelerate CPU matrix operations.

```mermaid
sequenceDiagram
    participant User
    participant Linear4bit as Linear4bit.forward()
    participant Params4bit as Params4bit
    participant Repack as _convert_weight_packed_for_cpu()
    
    User->>Linear4bit: forward(x) on CPU
    Linear4bit->>Params4bit: Access weight data
    Note over Linear4bit: Check AVX512-BF16 & cpu device
    Linear4bit->>Repack: _convert_weight_packed_for_cpu(data, quant_state)
    Repack-->>Linear4bit: packed_weight, updated_quant_state
    Linear4bit->>Linear4bit: Perform optimized CPU matmul
    
    Note over User,Linear4bit: Serialization
    User->>Linear4bit: state_dict()
    Linear4bit->>Repack: _convert_weight_packed_for_cpu_inverse()
    Repack-->>Linear4bit: Standard format weight & state
    Linear4bit-->>User: Serialized state_dict
```
*Figure 4: CPU Weight Repacking and Inverse Transformation for AVX512-BF16.*

Sources: `[bitsandbytes/nn/modules.py:315-326]`, `[bitsandbytes/nn/modules.py:513-538]()`

### Serialization and Pre-Quantized Loading

`Params4bit` supports custom state dictionary serialization (`__getstate__`, `__setstate__`) and class methods like `from_prequantized()` to reconstruct weights directly from checkpoint tensors without re-quantizing [bitsandbytes/nn/modules.py:242-297]().

Sources: `[bitsandbytes/nn/modules.py:242-297]`, `[bitsandbytes/nn/modules.py:513-525]()`

### Special Tensor Operations

`Params4bit` overrides `__torch_function__` to intercept operations like `torch.chunk()` and `torch.split()`, ensuring that tensor slices retain the parent `quant_state` and parameter type [bitsandbytes/nn/modules.py:364-402]().

Sources: `[bitsandbytes/nn/modules.py:364-402]()`

---

## Int8Params Implementation

### Class Structure and Quantization Process

`Int8Params` manages 8-bit integer weights for `Linear8bitLt` and `Embedding8bit` modules `[bitsandbytes/nn/modules.py:637-652]()`.

```mermaid
classDiagram
    class torch_nn_Parameter {
        <<PyTorch Built-in>>
        +Tensor data
        +bool requires_grad
    }
    
    class Int8Params {
        +Tensor data
        +bool has_fp16_weights
        +Tensor CB
        +Tensor SCB
        +__new__()
        +_quantize(device)
        +to(*args, **kwargs)
        +cuda(device)
        +cpu()
        +xpu(device)
    }
    
    torch_nn_Parameter <|-- Int8Params
```
*Figure 5: `Int8Params` Class Structure.*

Sources: `[bitsandbytes/nn/modules.py:637-652]()`

When `has_fp16_weights=False`, `_quantize()` executes row-wise 8-bit vector quantization via `int8_vectorwise_quant()`:
1. Computes row-wise absolute maxima (`SCB`) `[bitsandbytes/nn/modules.py:654-665]()`.
2. Scales and casts matrix rows to signed 8-bit integers (`CB`) `[bitsandbytes/nn/modules.py:654-665]()`.

Sources: `[bitsandbytes/nn/modules.py:654-665]()`

---

## Integration with Modules

### Linear4bit and Linear8bitLt Integration

Modules initialize their weight parameters using `Params4bit` or `Int8Params` and establish module-to-parameter back-references:

- **`Linear4bit`**: Instantiates `Params4bit(..., module=self)` [bitsandbytes/nn/modules.py:455-491]().
- **`Linear8bitLt`**: Instantiates `Int8Params(...)` and extracts `CB` / `SCB` into `self.state` (`MatmulLtState`) during initialization [bitsandbytes/nn/modules.py:967-999](), `[bitsandbytes/nn/modules.py:1064-1068]()`.

Sources: `[bitsandbytes/nn/modules.py:455-491]`, `[bitsandbytes/nn/modules.py:967-999]`, `[bitsandbytes/nn/modules.py:1064-1068]()`

---

## FSDP State Recovery

During Fully Sharded Data Parallel (FSDP) training, sharding operations can strip `quant_state` attributes from parameters. `bitsandbytes` handles this via `fix_4bit_weight_quant_state_from_module()`, executed at the beginning of forward passes [bitsandbytes/nn/modules.py:405-420]().

```mermaid
flowchart TD
    Start["Linear4bit.forward(x)"] --> CheckWeight{"weight.quant_state<br/>is not None?"}
    CheckWeight -->|Yes| Proceed["Execute Forward Pass"]
    CheckWeight -->|No| CheckModule{"module.quant_state<br/>is not None?"}
    CheckModule -->|No| Warn["Raise Warning / Error<br/>'Call .cuda() first'"]
    CheckModule -->|Yes| Recover["Recover quant_state<br/>from module.quant_state"]
    Recover --> Assign["Assign weight.quant_state<br/>and ensure Params4bit type"]
    Assign --> Proceed
```
*Figure 6: FSDP Quantization State Recovery Mechanism.*

Sources: `[bitsandbytes/nn/modules.py:405-420]`, `[bitsandbytes/nn/modules.py:527-528]()`

---

## Summary

The custom parameter architecture in `bitsandbytes` achieves memory efficiency and training compatibility through:
1. **Lazy Quantization**: Deferring memory-intensive quantization until device migration (`.to()`) [bitsandbytes/nn/modules.py:299-362](), `[bitsandbytes/nn/modules.py:702-726]()`.
2. **Metadata Encapsulation**: Storing quantization parameters (`QuantState`, `CB`, `SCB`) directly within parameter objects [bitsandbytes/nn/modules.py:212-241](), `[bitsandbytes/nn/modules.py:637-652]()`.
3. **Framework Compatibility**: Supporting FSDP state recovery, serialization, and PyTorch tensor operations (`__torch_function__`) [bitsandbytes/nn/modules.py:364-420]().

Sources: `[bitsandbytes/nn/modules.py:212-727]()`

---

# Page: CPU Optimizations and Special Cases

# CPU Optimizations and Special Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/backends/cpu/ops.py](bitsandbytes/backends/cpu/ops.py)
- [bitsandbytes/backends/default/ops.py](bitsandbytes/backends/default/ops.py)
- [csrc/common.h](csrc/common.h)
- [csrc/cpu_ops.cpp](csrc/cpu_ops.cpp)
- [csrc/cpu_ops.h](csrc/cpu_ops.h)
- [examples/cpu/cpu_training.py](examples/cpu/cpu_training.py)

</details>



## Purpose and Scope

This page documents CPU-specific optimizations implemented in bitsandbytes for quantized layers and operations, including AVX512-BF16 and AVX-VNNI support, native C++ CPU kernels (`csrc/cpu_ops.cpp`), blockwise quantization/dequantization dispatch, and associated weight repacking mechanisms. These optimizations enable efficient inference and training on CPU hardware.

For general information about 4-bit quantized layers, see [4-bit Quantized Layers](#4.1). For custom parameter behavior and lazy quantization, see [Custom Parameter Types](#4.3).

Sources: [bitsandbytes/backends/cpu/ops.py:1-184](), [csrc/cpu_ops.cpp:1-167]()

## AVX512 and AVX512-BF16 CPU Acceleration

### Hardware Detection and Operator Dispatch

The CPU backend dynamically registers optimized kernels based on available CPU instruction sets such as AVX512 and AVX512-BF16 [bitsandbytes/backends/cpu/ops.py:17-26](). For instance, `int8_linear_matmul` leverages `torch._int_mm` on CPU when PyTorch 2.6+ and AVX512 are detected to avoid scalar fallbacks [bitsandbytes/backends/cpu/ops.py:26-34]().

```mermaid
flowchart TB
    Init["CPUOpDispatch"]
    CheckTorch["torch.__version__ >= 2.6"]
    CheckAVX["_has_avx512 == True"]
    RegisterIntMM["Register int8_linear_matmul using torch._int_mm"]
    Fallback["Fallback implementation"]

    Init --> CheckTorch
    CheckTorch -->|Yes| CheckAVX
    CheckTorch -->|No| Fallback
    CheckAVX -->|Yes| RegisterIntMM
    CheckAVX -->|No| Fallback
```

**AVX512 Int8 Matrix Multiplication Dispatch Flow**

Sources: [bitsandbytes/backends/cpu/ops.py:17-34]()

### Native C++ CPU Kernels and Data Types

Low-level blockwise quantization and dequantization routines are implemented in C++ (`csrc/cpu_ops.cpp`) with OpenMP parallelization support (`csrc/cpu_ops.cpp:9-15`()). These routines handle `float32`, `bfloat16`, and `float16` inputs via specialized functions like `cquantize_blockwise_cpu_bf16`, `cquantize_blockwise_cpu_fp16`, and `cquantize_blockwise_cpu_fp32` [bitsandbytes/backends/cpu/ops.py:47-73]().

```mermaid
graph TB
    subgraph "Python Dispatch Layer"
        QuantOp["quantize_blockwise (CPU)"]
        DequantOp["dequantize_blockwise (CPU)"]
    end

    subgraph "Native C++ Functions"
        CPUBF32["lib.cquantize_blockwise_cpu_fp32()"]
        CPUBF16["lib.cquantize_blockwise_cpu_bf16()"]
        CPUFP16["lib.cquantize_blockwise_cpu_fp16()"]
    end

    QuantOp -->|dtype == float32| CPUBF32
    QuantOp -->|dtype == bfloat16| CPUBF16
    QuantOp -->|dtype == float16| CPUFP16
```

**CPU Quantization Native Kernel Dispatch**

Sources: [bitsandbytes/backends/cpu/ops.py:38-73](), [csrc/cpu_ops.cpp:1-167]()

## Automatic Optimization Activation and Weight Repacking

### Activation Conditions

For 4-bit layers, CPU optimizations activate automatically during the forward pass when hardware support is verified, the input tensor resides on the CPU, and no gradients are required (inference mode) [bitsandbytes/nn/modules.py:531-538](). 

When optimization is enabled, weights are repacked into a CPU-optimized format (`packing_format_for_cpu = True`), using specialized lookup tables and vector instructions [bitsandbytes/nn/modules.py:17-20]().

Sources: [bitsandbytes/nn/modules.py:17-20](), [bitsandbytes/nn/modules.py:531-538]()

### Serialization and Device Movement

When moving parameters between devices or serializing state dicts, CPU-packed weight formats are automatically converted back to standard format via inverse conversion utilities to ensure hardware portability and checkpoint consistency [bitsandbytes/nn/modules.py:315-326]().

Sources: [bitsandbytes/nn/modules.py:315-326]()

## Special Cases and Limitations

### Training vs. Inference

| Mode | CPU Optimization | Reason |
|------|-----------------|---------|
| Training (`model.train()`) | ❌ Disabled | Weight updates are incompatible with CPU-packed formats |
| Inference (`model.eval()`) | ✅ Enabled (if conditions met) | Static weights can be optimized |
| Inference with `requires_grad=True` | ❌ Disabled | Requires gradient computation paths |

Sources: [bitsandbytes/nn/modules.py:531-538]()

### Blocksize Compatibility

CPU implementations have specific blocksize handling:
- **Blocksize 256**: Primary optimized path using native C++ routines [bitsandbytes/backends/cpu/ops.py:38-73]().
- **Generic Fallback**: Non-standard blocksizes or unsupported dtypes fall back to Python-based tensor computations [bitsandbytes/backends/cpu/ops.py:75-90]().

Sources: [bitsandbytes/backends/cpu/ops.py:75-90](), [csrc/cpu_ops.h:62-69]()

### Thread Safety and Performance

- **Multi-threading**: Quantization state flags tracking CPU packing formats should be managed carefully in concurrent multi-threaded execution environments.
- **Performance**: AVX512-BF16 optimizations provide significant speedups for single-sample inference (`batch_size = 1`) on modern x86 CPU architectures (Intel Sapphire Rapids, AMD Zen 4+).

Sources: [bitsandbytes/backends/cpu/ops.py:10-34]()

---

# Page: Parametrization Utilities

# Parametrization Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/nn/parametrize.py](bitsandbytes/nn/parametrize.py)
- [tests/test_parametrize.py](tests/test_parametrize.py)

</details>



## Purpose and Scope

The parametrization utilities provided in `bitsandbytes/nn/parametrize.py` leverage PyTorch's native `torch.nn.utils.parametrize` framework to inject 4-bit quantization directly into arbitrary `nn.Module` parameters without altering the underlying model architecture [bitsandbytes/nn/parametrize.py:1-8](). This capability is especially critical for non-linear layers, custom projections, and Mixture of Experts (MoE) expert weights where standard `Linear4bit` replacements cannot be cleanly applied [tests/test_parametrize.py:27-28](). This page documents the core parametrization classes, replacement functions, state management hooks, caching mechanics, and test suites.

Sources:
- `bitsandbytes/nn/parametrize.py:1-8`
- `tests/test_parametrize.py:20-33`

---

## Core Classes and Functions

### `Bnb4bitParametrization`

`Bnb4bitParametrization` is an `nn.Module` subclass that encapsulates the quantization state (`QuantState`) and intercepts parameter access to perform on-the-fly dequantization [bitsandbytes/nn/parametrize.py:11-40]().

* **`__init__(quant_state)`**: Accepts a `QuantState` object storing absmax scales, nested quantization parameters, block sizes, and quantization formats (`nf4` or `fp4`) [bitsandbytes/nn/parametrize.py:24-26]().
* **`forward(quantized_param)`**: Called automatically by PyTorch's parametrization system whenever the parameter is accessed. It invokes `F.dequantize_4bit` to reconstruct the original floating-point weight matrix [bitsandbytes/nn/parametrize.py:28-39]().

### Replacement Helpers

Two primary functions handle the conversion of standard parameters into 4-bit parametrized equivalents:

1. **`replace_parameter_4bit`**: Validates that the target attribute is an instance of `nn.Parameter`, quantizes the tensor data using `F.quantize_4bit`, swaps the parameter storage with packed 4-bit data (`requires_grad=False`), registers `Bnb4bitParametrization`, and attaches persistence and caching hooks [bitsandbytes/nn/parametrize.py:62-128]().
2. **`replace_parameter_4bit_prequantized`**: Designed for workflows that load pre-quantized checkpoints, deserializing the `QuantState` dictionary before registering the parametrization module [bitsandbytes/nn/parametrize.py:42-61]().

Sources:
- `bitsandbytes/nn/parametrize.py:11-128`

---

## Architectural Mapping: Natural Language to Code Entities

The following diagram bridges the high-level concepts of parameter substitution to the concrete code entities defined in `bitsandbytes/nn/parametrize.py`.

```mermaid
graph TD
    UserCode["Model Parameter Replacement"] -->| "Target module and parameter name" | ReplaceFn["replace_parameter_4bit"]
    ReplaceFn -->| "Compress and pack weights" | QuantFn["F.quantize_4bit"]
    ReplaceFn -->| "Swap weight tensor data" | ModuleParam["nn.Parameter (Packed 4-bit)"]
    ReplaceFn -->| "Attach dequantization wrapper" | ParamMod["Bnb4bitParametrization"]
    ParamMod -->| "Restore float tensor on access" | DequantFn["F.dequantize_4bit"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping of high-level parametrization replacement to underlying functional and module primitives.*

Sources:
- `bitsandbytes/nn/parametrize.py:62-128`

---

## Caching Mechanics and State Hooks

Because parametrized parameters are dequantized on every access, repeated reads within a single forward pass would introduce severe performance regressions. `bitsandbytes` implements a global caching mechanism alongside state-dict hooks to optimize execution [bitsandbytes/nn/parametrize.py:129-165]().

### Caching Hooks
* **`_enable_parametrization_cache`**: Increments the global `P._cache_enabled` reference counter upon entering a module's forward pass [bitsandbytes/nn/parametrize.py:139-141]().
* **`_disable_parametrization_cache`**: Decrements the reference counter safely using `max(0, ...)` and clears `P._cache` when the counter reaches zero [bitsandbytes/nn/parametrize.py:129-137](). This safeguards against counter leaks during activation checkpointing or early-abort exceptions [bitsandbytes/nn/parametrize.py:157-165]().

```mermaid
graph TD
    StartForward["Module Forward Start"] --> EnableCache["_enable_parametrization_cache"]
    EnableCache --> AccessParam["Access Parametrized Weight"]
    AccessParam --> Dequant["Bnb4bitParametrization.forward"]
    Dequant --> EndForward["Module Forward End"]
    EndForward --> DisableCache["_disable_parametrization_cache"]
    DisableCache --> CheckCounter{"Counter == 0?"}
    CheckCounter -->| "Yes" | ClearCache["P._cache.clear()"]
    CheckCounter -->| "No" | KeepCache["Retain Cache"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Execution and caching lifecycle managed by parametrization pre- and post-hooks.*

Sources:
- `bitsandbytes/nn/parametrize.py:129-165`

---

## Test Suite and Verification

The parametrization utility test suite (`tests/test_parametrize.py`) verifies correctness across diverse tensors shapes, quantization types, and hardware backends [tests/test_parametrize.py:1-151]().

### Key Test Structures
* **`ParametrizeTestModule`**: Defines a test module containing 2D weight matrices, 3D Mixture of Experts (MoE) expert tensors (`8 x 512 x 256`), 1D biases, and non-parameter attributes [tests/test_parametrize.py:20-33]().
* **`test_replace_parameter_4bit`**: Evaluates `replace_parameter_4bit` across `nf4` and `fp4` formats, various block sizes (`64`, `128`, `256`), and floating-point input dtypes (`float32`, `float16`, `bfloat16`), validating mean absolute and relative reconstruction errors against statistical error bounds [tests/test_parametrize.py:40-93]().
* **`test_moe_parameter_shape`**: Specifically targets 3D tensor configurations representative of MoE layers to ensure shape preservation and numerical stability [tests/test_parametrize.py:95-138]().

Sources:
- `tests/test_parametrize.py:1-151`

---

# Page: Autograd and Training Integration

# Autograd and Training Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/autograd/_functions.py](bitsandbytes/autograd/_functions.py)

</details>



## Purpose and Scope

This parent page provides a high-level overview of how bitsandbytes integrates with PyTorch's autograd system to support training quantized models. It links to detailed child pages covering specific autograd functions [Autograd Functions](#5.1) and training workflows/FSDP support [Training Workflows and FSDP Support](#5.2).

For details on the underlying quantized modules, see [Neural Network Modules](#4). For optimizer updates, see [Optimizers](#6).

---

## Autograd Integration Architecture

Bitsandbytes bridges high-level quantized PyTorch modules (`Linear4bit`, `Linear8bitLt`) and low-level C++/CUDA operations via custom PyTorch autograd functions. These functions manage quantization metadata, dispatch to specialized hardware kernels, and implement custom backward passes for memory-efficient gradient computation.

**Autograd System Code Entities**

```mermaid
graph TB
    subgraph "User Code Space"
        User["Model Forward/Backward<br/>model.forward() / loss.backward()"]
    end

    subgraph "Module Layer (bitsandbytes.nn)"
        Linear8bitLt["Linear8bitLt<br/>[bitsandbytes/nn/modules.py:1027-1047]"]
        Linear4bit["Linear4bit<br/>[bitsandbytes/nn/modules.py:527-555]"]
    end

    subgraph "Autograd Function Layer (bitsandbytes.autograd._functions)"
        MatMul8bitLt["MatMul8bitLt<br/>[bitsandbytes/autograd/_functions.py:101-206]"]
        MatMul8bitFp["MatMul8bitFp<br/>[bitsandbytes/autograd/_functions.py:245-291]"]
        MatMul4Bit["MatMul4Bit<br/>[bitsandbytes/autograd/_functions.py:298-348]"]
        MatmulLtState["MatmulLtState<br/>[bitsandbytes/autograd/_functions.py:57-93]"]
        GlobalOutlierPooler["GlobalOutlierPooler<br/>[bitsandbytes/autograd/_functions.py:25-52]"]
    end

    subgraph "Functional Core (bitsandbytes.functional)"
        FunctionalOps["F.int8_double_quant<br/>F.int8_vectorwise_quant<br/>F.dequantize_4bit"]
    end

    User --> Linear8bitLt
    User --> Linear4bit
    Linear8bitLt --> MatMul8bitLt
    Linear4bit --> MatMul4Bit
    MatMul8bitLt --> MatmulLtState
    MatMul8bitLt --> GlobalOutlierPooler
    MatMul8bitLt --> FunctionalOps
    MatMul4Bit --> FunctionalOps
```

Sources: [bitsandbytes/autograd/_functions.py:25-206](), [bitsandbytes/nn/modules.py:527-555](), [bitsandbytes/nn/modules.py:1027-1047]()

---

## 5.1 Autograd Functions

Bitsandbytes implements specialized `torch.autograd.Function` subclasses that handle the forward and backward mechanics for 8-bit and 4-bit matrix multiplications. These include `MatMul8bitLt` for full `LLM.int8()` training and inference, `MatMul8bitFp` for simplified CPU/XPU training paths, and `MatMul4Bit` for QLoRA scenarios where base weights remain frozen.

For a comprehensive technical breakdown of these classes, their forward quantization passes, and custom backward gradient calculations, see [Autograd Functions](#5.1).

Sources: [bitsandbytes/autograd/_functions.py:101-348]()

---

## 5.2 Training Workflows and FSDP Support

Training quantized models at scale introduces challenges such as state loss under Fully Sharded Data Parallel (FSDP) sharding/unsharding, gradient accumulation consistency, and device-specific execution paths. Bitsandbytes incorporates state recovery utilities like `fix_4bit_weight_quant_state_from_module()` to restore lost quantization metadata during distributed training.

For detailed documentation on training patterns, FSDP+QLoRA integration, and state recovery mechanisms, see [Training Workflows and FSDP Support](#5.2).

Sources: [bitsandbytes/nn/modules.py:405-419]()

---

# Page: Autograd Functions

# Autograd Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/autograd/__init__.py](bitsandbytes/autograd/__init__.py)
- [bitsandbytes/autograd/_functions.py](bitsandbytes/autograd/_functions.py)
- [tests/test_autograd.py](tests/test_autograd.py)

</details>



## Purpose and Scope

This document details the custom autograd functions in the bitsandbytes library that enable differentiable operations with quantized weights. These functions implement the forward and backward passes for matrix multiplication with 8-bit and 4-bit quantized weights, ensuring that gradients flow correctly through the computational graph during backpropagation. For information about the quantization operations themselves, see [Core Quantization System](#3).

Sources: [bitsandbytes/autograd/_functions.py:1-12]()

## Overview of Autograd Functions

The bitsandbytes library implements three primary custom autograd functions for handling quantized matrix multiplications:

- `MatMul8bitLt` - Handles 8-bit integer quantized matrix multiplication for CUDA [bitsandbytes/autograd/_functions.py:101-106]()
- `MatMul8bitFp` - Optimized 8-bit matrix multiplication for Intel CPU/XPU backends
- `MatMul4Bit` - Handles 4-bit quantized matrix multiplication

These functions are key components in the quantization system, allowing models to operate with quantized weights while maintaining differentiability for training or fine-tuning.

**Autograd Function Architecture**
```mermaid
graph TD
    subgraph "Neural Network Modules"
        Linear8bitLt["Linear8bitLt"]
        Linear4bit["Linear4bit"]
    end
    
    subgraph "Wrapper Functions"
        matmul["matmul"]
        matmul_4bit["matmul_4bit"]
    end
    
    subgraph "Autograd Functions"
        MatMul8bitLt["MatMul8bitLt"]
        MatMul8bitFp["MatMul8bitFp"]
        MatMul4Bit["MatMul4Bit"]
    end
    
    subgraph "Supporting Components"
        MatmulLtState["MatmulLtState"]
        GlobalOutlierPooler["GlobalOutlierPooler"]
        QuantState["QuantState"]
    end
    
    subgraph "Backend Operations"
        CUDA_OPS["int8_scaled_mm"]
        FUNCTIONAL["int8_vectorwise_quant"]
    end
    
    Linear8bitLt --> matmul
    Linear4bit --> matmul_4bit
    
    matmul --> MatMul8bitLt
    matmul --> MatMul8bitFp
    matmul_4bit --> MatMul4Bit
    
    MatMul8bitLt --> MatmulLtState
    MatMul8bitFp --> MatmulLtState
    MatMul8bitLt --> GlobalOutlierPooler
    MatMul4Bit --> QuantState
    
    MatMul8bitLt --> CUDA_OPS
    MatMul8bitFp --> FUNCTIONAL
```

Sources: [bitsandbytes/autograd/_functions.py:58-206]()

## MatMul8bitLt

`MatMul8bitLt` implements matrix multiplication with 8-bit quantized weights for CUDA devices while maintaining the ability to compute gradients for backpropagation. This is the primary autograd function for 8-bit quantization on GPU hardware [bitsandbytes/autograd/_functions.py:101-106]().

### Forward Pass

The forward pass implementation handles:
1. Quantization of input matrix `A` to 8-bit [bitsandbytes/autograd/_functions.py:137-141]()
2. Utilization of pre-quantized weight matrix `B` (or quantizing it if needed) [bitsandbytes/autograd/_functions.py:145-155]()
3. Handling of outliers for enhanced precision (if `threshold > 0`) [bitsandbytes/autograd/_functions.py:158-170]()
4. Performing the actual matrix multiplication through CUDA op integrations (`torch.ops.bitsandbytes.int8_scaled_mm` or `int8_mixed_scaled_mm`) [bitsandbytes/autograd/_functions.py:162-176]()
5. Adding bias if provided [bitsandbytes/autograd/_functions.py:108-176]()

```mermaid
flowchart TB
    subgraph "MatMul8bitLt.forward"
        Input["Inputs: A, B, out, bias, state"]
        
        Quant["1. Quantize A<br/>(CA, SCA, outlier_cols)"]
        CheckB["2. Check B weights<br/>Quantize B if needed<br/>(state.CB, state.SCB)"]
        
        CheckThresh{"threshold > 0.0?"}
        
        MixedMM["Mixed Int8 MatMul<br/>via int8_mixed_scaled_mm"]
        RegularMM["Int8 MatMul<br/>via int8_scaled_mm"]
        
        SaveState["5. Save state for backward"]
        Output["Return output"]
    end
    
    Input --> Quant
    Quant --> CheckB
    CheckB --> CheckThresh
    
    CheckThresh -- "Yes" --> MixedMM
    CheckThresh -- "No" --> RegularMM
    
    MixedMM --> SaveState
    RegularMM --> SaveState
    
    SaveState --> Output
```

Sources: [bitsandbytes/autograd/_functions.py:101-199]()

### Backward Pass

The backward pass computes gradients with respect to inputs `A`, `B`, and bias (when applicable):

1. For `gradB`: Quantizes the gradient output, then performs matrix multiplication with the transposed, quantized input `A`
2. For `gradA`: Uses the quantized `B` to compute gradients with respect to `A`
3. For `gradBias`: Computes the sum of gradients across the batch dimension

Sources: [bitsandbytes/autograd/_functions.py:201-250]()

## MatMul8bitFp

`MatMul8bitFp` is an optimized autograd function specifically designed for Intel CPU and XPU backends. It provides faster performance compared to `MatMul8bitLt` for fine-tuning operations on these platforms.

### Key Differences from MatMul8bitLt

| Aspect | MatMul8bitLt | MatMul8bitFp |
|--------|--------------|--------------|
| **Target Hardware** | CUDA GPUs | Intel CPU/XPU |
| **Forward Pass** | Complex quantization + specialized kernels | Dequantize + standard `torch.nn.functional.linear` |
| **Gradient Computation** | Specialized int8 kernels | Standard PyTorch operations |
| **Performance Focus** | Memory efficiency | Compute speed on CPU/XPU |

### Implementation Details

The forward pass in `MatMul8bitFp`:
1. Performs 8-bit vectorwise quantization of weight `B` if needed
2. Dequantizes the quantized weights to the input dtype
3. Uses standard PyTorch linear operation for the actual computation
4. Sets simplified state for backward compatibility

```mermaid
flowchart LR
    subgraph "MatMul8bitFp.forward"
        Input["A, B, bias, state"]
        Quant["Quantize B<br/>(if needed)"]
        Dequant["Dequantize to A.dtype"]
        Linear["torch.nn.functional.linear"]
        Output["Return output"]
    end
    
    Input --> Quant
    Quant --> Dequant
    Dequant --> Linear
    Linear --> Output
```

Sources: [bitsandbytes/autograd/_functions.py:302-356]()

## MatMul4Bit

`MatMul4Bit` implements matrix multiplication with 4-bit quantized weights while maintaining differentiability.

### Forward Pass

The forward implementation for 4-bit quantization:
1. Dequantizes the 4-bit weights `B` using `dequantize_4bit`
2. Performs standard linear operation with PyTorch's `nn.functional.linear`
3. Saves state for the backward pass

### Backward Pass

The backward pass:
1. Computes gradients for bias if needed
2. Computes gradients for input `A` using dequantized weights `B`
3. Note: Gradients for `B` are not currently supported in the backward pass

Sources: [bitsandbytes/autograd/_functions.py:359-413]()

## Wrapper Functions

The module provides convenience wrapper functions that abstract the selection of appropriate autograd functions and provide optimizations for different scenarios.

### matmul Function

The `matmul(A, B, out, state, threshold, bias)` function intelligently selects between autograd implementations based on the active compute device and training state.

### matmul_4bit Function

The `matmul_4bit(A, B, quant_state, out, bias)` function provides optimizations for different inference scenarios:

| Scenario | Optimization | Implementation |
|----------|-------------|----------------|
| **Single vector inference** | Fast GEMV kernel | `F.gemv_4bit()` |
| **CPU/XPU inference (no grad)** | IPEX optimizations | `F.gemv_4bit()` or `MatMul4Bit.apply()` |
| **Training/Batched inference** | Standard autograd | `MatMul4Bit.apply()` |
| **Incompatible dimensions** | Fallback with warning | `MatMul4Bit.apply()` |

**4-bit Matmul Decision Flow**
```mermaid
flowchart TD
    Input["matmul_4bit"]
    
    CheckCPU{"Device is CPU/XPU<br/>and no grad?"}
    CheckIPEX{"quant_state.ipex?"}
    CheckSingleVec{"Single vector inference?"}
    CheckBlocksize{"Valid blocksize?"}
    
    GemvIPEX["F.gemv_4bit<br/>(IPEX)"]
    GemvFast["F.gemv_4bit<br/>(Fast GEMV)"]
    MatMul4BitSlow["MatMul4Bit.apply<br/>(Warning fallback)"]
    MatMul4BitStd["MatMul4Bit.apply<br/>(Standard)"]
    
    Input --> CheckCPU
    CheckCPU -- "Yes" --> CheckIPEX
    CheckCPU -- "No" --> CheckSingleVec
    
    CheckIPEX -- "Yes" --> GemvIPEX
    CheckIPEX -- "No" --> MatMul4BitStd
    
    CheckSingleVec -- "Yes" --> CheckBlocksize
    CheckSingleVec -- "No" --> MatMul4BitStd
    
    CheckBlocksize -- "Yes" --> GemvFast
    CheckBlocksize -- "No" --> MatMul4BitSlow
```

Sources: [bitsandbytes/autograd/_functions.py:416-467]()

## Supporting Components

### MatmulLtState

`MatmulLtState` is a dataclass that maintains the state needed for 8-bit quantized matrix multiplication [bitsandbytes/autograd/_functions.py:57-100](). This includes:

- Quantized weights and scales (`CB`, `SCB`) [bitsandbytes/autograd/_functions.py:61-63]()
- Outlier handling information (`idx`, `outlier_pool`) [bitsandbytes/autograd/_functions.py:70-73]()
- Training state flags (`is_training`, `has_fp16_weights`) [bitsandbytes/autograd/_functions.py:74-75]()
- Threshold for outlier detection (`threshold`) [bitsandbytes/autograd/_functions.py:72]()

Sources: [bitsandbytes/autograd/_functions.py:57-100]()

### GlobalOutlierPooler

`GlobalOutlierPooler` is a singleton class that pools outlier dimensions across layers [bitsandbytes/autograd/_functions.py:25-52](). This is particularly important for small models where outlier features are less systematic and occur with low frequency [bitsandbytes/autograd/_functions.py:19-22]().

The pooler maintains a set of outlier indices and provides methods to:
- Add new outliers to the pool [bitsandbytes/autograd/_functions.py:42-48]()
- Retrieve the current set of outlier indices [bitsandbytes/autograd/_functions.py:50-51]()

Sources: [bitsandbytes/autograd/_functions.py:25-52]()

## Integration with PyTorch

The custom autograd functions seamlessly integrate with PyTorch's autograd system by extending `torch.autograd.Function`. This allows operations with quantized weights to be included in computational graphs and participate in gradient computation.

```mermaid
graph TD
    subgraph "PyTorch Autograd System"
    TorchGrad["torch.autograd.Function"]
    end
    
    subgraph "bitsandbytes Autograd Functions"
    MatMul8["MatMul8bitLt"]
    MatMul4["MatMul4Bit"]
    end
    
    subgraph "Runtime Flow"
    Forward["Forward Pass"]
    Backward["Backward Pass"]
    end
    
    TorchGrad --> MatMul8
    TorchGrad --> MatMul4
    
    MatMul8 --> Forward
    MatMul4 --> Forward
    Forward --> Backward
    Backward --> MatMul8
    Backward --> MatMul4
```

Sources: [bitsandbytes/autograd/_functions.py:101](), [bitsandbytes/autograd/_functions.py:359]()

## Testing and Verification

The autograd functions are thoroughly tested in `tests/test_autograd.py` to ensure they produce results comparable to full-precision operations and compute gradients correctly [tests/test_autograd.py:36-131](). Tests include:

1. Comparison of outputs with native PyTorch operations [tests/test_autograd.py:82-87]()
2. Verification of gradient computation accuracy [tests/test_autograd.py:108-127]()
3. Testing with different dimensions, data types, and configurations [tests/test_autograd.py:20-41]()

Sources: [tests/test_autograd.py:1-164]()

## Performance Considerations

The autograd functions are designed with performance in mind:

1. They leverage optimized CUDA kernels for efficient execution on GPUs [bitsandbytes/autograd/_functions.py:162-176]()
2. Special cases are handled differently for optimal performance, such as empty tensor handling [bitsandbytes/autograd/_functions.py:113-124]()
3. The code includes checks to avoid unnecessary weight re-quantization when weights remain static [bitsandbytes/autograd/_functions.py:145-155]()

Sources: [bitsandbytes/autograd/_functions.py:113-176]()

---

# Page: Training Workflows and FSDP Support

# Training Workflows and FSDP Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/contributing.mdx](docs/source/contributing.mdx)
- [docs/source/faqs.mdx](docs/source/faqs.mdx)
- [docs/source/fsdp_qlora.md](docs/source/fsdp_qlora.md)
- [docs/source/reference/functional.mdx](docs/source/reference/functional.mdx)
- [examples/xpu/benchmark_paged_memory.py](examples/xpu/benchmark_paged_memory.py)
- [examples/xpu/paged_xpu_training.py](examples/xpu/paged_xpu_training.py)
- [tests/fsdp_state_dict_save.py](tests/fsdp_state_dict_save.py)

</details>



## Purpose and Scope

This page documents the training integration mechanisms in bitsandbytes, with particular focus on how quantized layers integrate with PyTorch's autograd system and support distributed training via Fully Sharded Data Parallel (FSDP). This includes the specialized state management required for FSDP compatibility, device-specific training paths, and memory-efficient training workflows.

For information about the autograd function implementations themselves, see [Autograd Functions](#5.1). For optimizer integration, see [8-bit and Paged Optimizers](#6.1).

Sources: `docs/source/fsdp_qlora.md:1-17`, `tests/fsdp_state_dict_save.py:1-10`

---

## Overview of Training Workflows

Bitsandbytes supports two primary training paradigms with quantized layers:

| Training Mode | Weight Type | Weight Gradients | Typical Use Case | Key Class |
|---------------|-------------|------------------|------------------|-----------|
| **8-bit Training** | `Int8Params` | ✅ Computed | Full fine-tuning | `Linear8bitLt` |
| **4-bit Training (QLoRA)** | `Params4bit` | ❌ Frozen | Adapter-based training | `Linear4bit` |

The fundamental difference is that 8-bit layers support trainable weights with gradient computation, while 4-bit layers are designed for parameter-efficient fine-tuning where base weights remain frozen and only adapter parameters are trained.

Sources: `docs/source/fsdp_qlora.md:10-37`

---

## Autograd Integration for Training

### Training with 8-bit Layers

The `MatMul8bitLt` autograd function provides full backward pass support for 8-bit quantized weights:

```mermaid
graph TB
    Forward["Forward Pass"]
    QuantA["Quantize A<br/>bitsandbytes.autograd._functions.MatMul8bitLt"]
    QuantB["Quantize B<br/>bitsandbytes.autograd._functions.MatMul8bitLt"]
    MatMul["int8_scaled_mm<br/>bitsandbytes.functional.int8_linear_matmul"]
    Dequant["Dequantize + Scale<br/>bitsandbytes.functional.int8_mm_dequant"]
    
    Backward["Backward Pass"]
    QuantGrad["Quantize grad_output"]
    GradA["Compute grad_A"]
    GradB["Compute grad_B"]
    
    Forward --> QuantA
    QuantA --> QuantB
    QuantB --> MatMul
    MatMul --> Dequant
    
    Backward --> QuantGrad
    QuantGrad --> GradA
    QuantGrad --> GradB
    
    style Forward fill:#f9f9f9
    style Backward fill:#f9f9f9
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for 8-bit training execution.*

Sources: `docs/source/reference/functional.mdx:11-19`

### Training with 4-bit Layers (QLoRA)

The `MatMul4Bit` autograd function implements the QLoRA training paradigm:

```mermaid
graph TB
    Forward["Forward Pass"]
    Dequant["Dequantize 4-bit weights<br/>bitsandbytes.functional.dequantize_4bit"]
    MatMul["Standard fp16/bf16 matmul<br/>torch.nn.functional.linear"]
    
    Backward["Backward Pass"]
    GradA["Compute grad_A only"]
    NoGradB["grad_B = None<br/>(weights frozen)"]
    
    Forward --> Dequant
    Dequant --> MatMul
    
    Backward --> GradA
    Backward --> NoGradB
    
    style NoGradB fill:#ffe1e1
```
*Diagram 2: Code entity mapping for 4-bit QLoRA forward and backward passes.*

Sources: `docs/source/reference/functional.mdx:20-36`

### Device-Specific Training Paths

Bitsandbytes implements different execution paths for CPU/XPU versus CUDA:

```mermaid
graph TB
    TrainCall["Training Forward Pass"]
    CheckDevice{"Device type?"}
    CheckMode{"Training mode?"}
    
    CUDAPath["MatMul8bitLt.apply()<br/>Full int8 quantization"]
    CPUPath["MatMul8bitFp.apply()<br/>Dequant + fp matmul"]
    
    CUDABackward["Backward:<br/>int8 quant/dequant"]
    CPUBackward["Backward:<br/>fp matmul for gradients"]
    
    TrainCall --> CheckDevice
    CheckDevice -->|"CPU/XPU"| CheckMode
    CheckDevice -->|"CUDA"| CUDAPath
    CheckMode -->|"training=True"| CPUPath
    
    CUDAPath --> CUDABackward
    CPUPath --> CPUBackward
    
    style CPUPath fill:#f9f9f9
    style CUDAPath fill:#f9f9f9
```

Sources: `examples/xpu/paged_xpu_training.py:107-139`

---

## FSDP Integration and State Recovery

### The quant_state Loss Problem

Fully Sharded Data Parallel (FSDP) is PyTorch's distributed training framework that shards model parameters across multiple GPUs. When using FSDP with quantized layers, a critical issue arises: **FSDP's shard/unshard operations can cause the `quant_state` reference to be lost**.

```mermaid
graph LR
    Init["Linear4bit initialized<br/>weight.quant_state = QuantState"]
    FSDP["FSDP wraps module<br/>Shards parameters"]
    Unshard["Unshard for forward pass"]
    Lost["weight.quant_state = None<br/>⚠️ State lost!"]
    
    Init --> FSDP
    FSDP --> Unshard
    Unshard --> Lost
    
    style Lost fill:#ffe1e1
```

Sources: `docs/source/fsdp_qlora.md:10-18`, `tests/fsdp_state_dict_save.py:1-10`

### State Recovery Mechanism

#### Recovery Flow Diagram

```mermaid
sequenceDiagram
    participant FP as "Forward Pass"
    participant Fix as "fix_4bit_weight_quant_state_from_module"
    participant Weight as "module.weight (Params4bit)"
    participant Module as "module.quant_state"
    
    FP->>Fix: Call at forward start
    Fix->>Weight: Check weight.quant_state
    
    alt quant_state exists
        Fix->>FP: Return (no action needed)
    else quant_state is None
        Fix->>Module: Check module.quant_state
        alt module has state
            Fix->>Weight: Verify weight.shape[1] == 1
            Fix->>Weight: Reconstruct Params4bit if needed
            Fix->>Weight: weight.quant_state = module.quant_state
            Fix->>FP: State recovered ✓
        else no module state
            Fix->>FP: Warning (call .cuda() first)
        end
    end
```

Sources: `docs/source/fsdp_qlora.md:10-37`, `tests/fsdp_state_dict_save.py:75-96`

### Module-Level State Preservation

The key to FSDP compatibility is maintaining `quant_state` at the **module level** in addition to the parameter level:

```mermaid
graph TB
    subgraph "Normal Operation"
        W1["weight: Params4bit<br/>├─ data: quantized tensor<br/>├─ quant_state: QuantState<br/>└─ module: self"]
        M1["module (Linear4bit)<br/>└─ quant_state: QuantState"]
        W1 -.reference.-> M1
    end
    
    subgraph "After FSDP Unshard"
        W2["weight: Params4bit<br/>├─ data: quantized tensor<br/>├─ quant_state: None ⚠️<br/>└─ module: self"]
        M2["module (Linear4bit)<br/>└─ quant_state: QuantState ✓"]
        W2 -.recover from.-> M2
    end
    
    style W2 fill:#ffe1e1
    style M2 fill:#e1ffe1
```

Sources: `docs/source/fsdp_qlora.md:10-37`

---

## QLoRA + FSDP Training Workflow

### Enabling FSDP+QLoRA

The combination of QLoRA (4-bit base weights) and FSDP (distributed training) enables training very large models on consumer hardware.

Example configuration:
```python
from transformers import BitsAndBytesConfig, AutoModelForCausalLM
import torch

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16,
    bnb_4bit_quant_storage=torch.bfloat16,
)

model = AutoModelForCausalLM.from_pretrained(
    "meta-llama/Llama-2-70b",
    quantization_config=bnb_config,
    torch_dtype=torch.bfloat16,
)
```

Sources: `docs/source/fsdp_qlora.md:19-37`

### State Persistence with FSDP

When saving/loading FSDP checkpoints with quantized weights:

| State Component | Storage Location | Recoverable? |
|-----------------|------------------|--------------|
| Quantized weight data | `state_dict['weight']` | ✅ Yes |
| `quant_state.absmax` | `state_dict['weight.quant_state.absmax']` | ✅ Yes |
| `quant_state.code` | `state_dict['weight.quant_state.code']` | ✅ Yes |
| Packed metadata | `state_dict['weight.quant_state.bitsandbytes__*']` | ✅ Yes |
| Module reference | Not serialized | ✅ Reconstructed |

Sources: `tests/fsdp_state_dict_save.py:83-92`

---

## Memory-Efficient Training Patterns

### Gradient Accumulation with 8-bit Layers

When using gradient accumulation, 8-bit layers maintain their quantized state across accumulation steps. The optimizer step triggers state updates and gradient resets.

Sources: `examples/xpu/benchmark_paged_memory.py:100-112`

### CPU Offloading with Quantized Layers

Quantized parameters support CPU offloading for ultra-large models, automatically packing and unpacking weights when moving between devices.

Sources: `examples/xpu/benchmark_paged_memory.py:115-139`

---

## Best Practices for Training

### For 8-bit Training (Full Fine-tuning)
- Use threshold-based outlier handling for models with activation outliers.
- Leverage CPU/XPU acceleration when training on non-CUDA devices (`examples/xpu/paged_xpu_training.py:20-56`).
- Reset gradients properly to ensure state consistency.

### For 4-bit Training (QLoRA)
- Ensure proper quantization before FSDP wrapping (`docs/source/fsdp_qlora.md:70-78`).
- Use `compute_dtype` strategically based on hardware capabilities (`docs/source/fsdp_qlora.md:17-18`).

### For FSDP Training
- Verify state recovery in your training loop (`tests/fsdp_state_dict_save.py:85-92`).
- Load prequantized weights with correct storage format (`docs/source/fsdp_qlora.md:12-14`).

Sources: `docs/source/fsdp_qlora.md:38-108`, `tests/fsdp_state_dict_save.py:83-95`

---

# Page: Optimizers

# Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/optim/ademamix.py](bitsandbytes/optim/ademamix.py)
- [bitsandbytes/optim/optimizer.py](bitsandbytes/optim/optimizer.py)
- [tests/test_optim.py](tests/test_optim.py)

</details>



This page provides a high-level overview of the 8-bit and paged optimizers in `bitsandbytes`, which enable memory-efficient training by quantizing optimizer states and managing memory via paging [bitsandbytes/optim/optimizer.py:117-136](). For deep technical details on individual optimizer variants, quantization maps, and block-wise algorithms, see [8-bit and Paged Optimizers](#6.1). For details on per-parameter configuration overrides, see [GlobalOptimManager](#6.2).

## Introduction

`bitsandbytes` provides memory-efficient optimizer implementations that reduce memory consumption during training by quantizing optimizer states to 8-bit precision using block-wise quantization [bitsandbytes/optim/optimizer.py:117-156](). These optimizers maintain accuracy comparable to standard 32-bit optimizers while requiring a fraction of the memory footprint. The library supports both standard and paged variants, where paged optimizers enable training of models that exceed GPU memory capacity [bitsandbytes/optim/optimizer.py:120-135]().

Sources: [bitsandbytes/optim/optimizer.py:117-156]()

## Overview of 8-bit and Paged Optimizers

The 8-bit optimizers implement block-wise quantization with a blocksize of 256 elements to independently quantize each block of optimizer states, reducing outlier effects and improving training stability [bitsandbytes/optim/ademamix.py:165-174](). Paged optimizers leverage unified memory paging to offload inactive optimizer states from GPU to CPU memory automatically [bitsandbytes/optim/optimizer.py:135-136]().

For detailed documentation on supported optimizer implementations (such as `Adam8bit`, `Lion8bit`, `AdEMAMix8bit`, `LARS`, `LAMB`, `RMSprop`, `SGD`, and `Adagrad`) and paged memory management, see [8-bit and Paged Optimizers](#6.1).

Sources: [bitsandbytes/optim/optimizer.py:117-136](), [bitsandbytes/optim/ademamix.py:165-174]()

## Configuration and GlobalOptimManager

Optimizers support flexible per-parameter configuration through the `GlobalOptimManager` singleton [bitsandbytes/optim/optimizer.py:26-48](). This component allows developers to register parameters and override default optimizer hyperparameters—such as precision bits (`optim_bits`), learning rates, or betas—on a per-parameter basis [bitsandbytes/optim/optimizer.py:50-115]().

For details on how to use `GlobalOptimManager` for custom configuration overrides, see [GlobalOptimManager](#6.2).

Sources: [bitsandbytes/optim/optimizer.py:26-115]()

## Optimizer Architecture

The optimizer system builds on standard PyTorch optimizers, wrapping state allocation and update loops with quantization and paging primitives [bitsandbytes/optim/optimizer.py:117-136]().

```mermaid
graph TB
    TorchOptimizer["torch.optim.Optimizer"]
    Optimizer8bit["Optimizer8bit<br/>bitsandbytes/optim/optimizer.py"]
    ChildOptimizers["8-bit & Paged Optimizers<br/>Adam, Lion, AdEMAMix, SGD, etc.<br/>See section 6.1"]
    Manager["GlobalOptimManager<br/>bitsandbytes/optim/optimizer.py"]
    
    TorchOptimizer --> Optimizer8bit
    Optimizer8bit --> ChildOptimizers
    Optimizer8bit -.uses.-> Manager
```

Sources: [bitsandbytes/optim/optimizer.py:26-136]()

---

# Page: 8-bit and Paged Optimizers

# 8-bit and Paged Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/optim/__init__.py](bitsandbytes/optim/__init__.py)
- [bitsandbytes/optim/adagrad.py](bitsandbytes/optim/adagrad.py)
- [bitsandbytes/optim/adam.py](bitsandbytes/optim/adam.py)
- [bitsandbytes/optim/adamw.py](bitsandbytes/optim/adamw.py)
- [bitsandbytes/optim/ademamix.py](bitsandbytes/optim/ademamix.py)
- [bitsandbytes/optim/lamb.py](bitsandbytes/optim/lamb.py)
- [bitsandbytes/optim/lars.py](bitsandbytes/optim/lars.py)
- [bitsandbytes/optim/lion.py](bitsandbytes/optim/lion.py)
- [bitsandbytes/optim/optimizer.py](bitsandbytes/optim/optimizer.py)
- [bitsandbytes/optim/rmsprop.py](bitsandbytes/optim/rmsprop.py)
- [bitsandbytes/optim/sgd.py](bitsandbytes/optim/sgd.py)
- [tests/test_optim.py](tests/test_optim.py)

</details>



This document details the 8-bit and paged optimizer implementations in `bitsandbytes`, covering state quantization, class hierarchies for optimizers (`Adam8bit`, `Lion8bit`, `AdEMAMix`, `LARS`, `LAMB`, `RMSprop`, `SGD`, `Adagrad`), and unified memory page management.

Sources: [bitsandbytes/optim/optimizer.py:117-154](), [bitsandbytes/optim/__init__.py:1-22]()

---

## Architecture and Class Hierarchy

The optimizer infrastructure builds on top of `torch.optim.Optimizer` via base classes `Optimizer8bit`, `Optimizer2State`, and `Optimizer1State`.

```mermaid
graph TD
    TorchOpt["torch.optim.Optimizer"] --> Opt8Bit["Optimizer8bit\nbitsandbytes/optim/optimizer.py"]
    Opt8Bit --> Opt2State["Optimizer2State\nbitsandbytes/optim/optimizer.py"]
    Opt8Bit --> Opt1State["Optimizer1State\nbitsandbytes/optim/optimizer.py"]
    
    Opt2State --> AdamClass["Adam / Adam8bit / PagedAdam\nbitsandbytes/optim/adam.py"]
    Opt2State --> AdamWClass["AdamW / AdamW8bit / PagedAdamW\nbitsandbytes/optim/adamw.py"]
    Opt2State --> AdEMAMixClass["AdEMAMix / AdEMAMix8bit\nbitsandbytes/optim/ademamix.py"]
    Opt2State --> LAMBClass["LAMB / LAMB8bit\nbitsandbytes/optim/lamb.py"]
    
    Opt1State --> LionClass["Lion / Lion8bit / PagedLion\nbitsandbytes/optim/lion.py"]
    Opt1State --> SGDClass["SGD / SGD8bit\nbitsandbytes/optim/sgd.py"]
    Opt1State --> RMSpropClass["RMSprop / RMSprop8bit\nbitsandbytes/optim/rmsprop.py"]
    Opt1State --> LARSClass["LARS / LARS8bit\nbitsandbytes/optim/lars.py"]
    Opt1State --> AdagradClass["Adagrad / Adagrad8bit\nbitsandbytes/optim/adagrad.py"]
```

Sources: [bitsandbytes/optim/optimizer.py:117-187](), [bitsandbytes/optim/adam.py:9-124](), [bitsandbytes/optim/lion.py:8-97](), [bitsandbytes/optim/lars.py:11-116](), [bitsandbytes/optim/adagrad.py:8-128]()

---

## Supported Optimizer Implementations

`bitsandbytes` provides 8-bit, 32-bit, and paged variants across major optimization algorithms.

### Two-State Optimizers (Adam, AdamW, AdEMAMix, LAMB)
- **Adam / Adam8bit / PagedAdam**: [bitsandbytes/optim/adam.py:9-186]()
- **AdamW / AdamW8bit / PagedAdamW**: [bitsandbytes/optim/adamw.py:9-185]()
- **AdEMAMix / AdEMAMix8bit / PagedAdEMAMix**: [bitsandbytes/optim/ademamix.py:107-136]()
- **LAMB / LAMB8bit / LAMB32bit**: [bitsandbytes/optim/lamb.py:8-135]()

### One-State Optimizers (Lion, SGD, RMSprop, LARS, Adagrad)
- **Lion / Lion8bit / PagedLion**: [bitsandbytes/optim/lion.py:8-185]()
- **SGD / SGD8bit / SGD32bit**: [bitsandbytes/optim/sgd.py:8-104]()
- **RMSprop / RMSprop8bit / RMSprop32bit**: [bitsandbytes/optim/rmsprop.py:8-114]()
- **LARS / LARS8bit / LARS32bit**: [bitsandbytes/optim/lars.py:11-116]()
- **Adagrad / Adagrad8bit / Adagrad32bit**: [bitsandbytes/optim/adagrad.py:8-128]()

Sources: [bitsandbytes/optim/__init__.py:1-22]()

---

## State Allocation and Paged Memory Management

```mermaid
graph TD
    InitState["init_state()\nbitsandbytes/optim/optimizer.py"] --> CheckPaged{"is_paged == True?"}
    CheckPaged -->|Yes| CheckSize{"p.numel() >= 100000?"}
    CheckSize -->|Yes| GetPaged["F.get_paged()\nbitsandbytes/functional.py"]
    GetPaged --> AllocManaged["cget_managed_ptr()\nnative backend"]
    CheckPaged -->|No| AllocStandard["torch.zeros_like()\nPyTorch allocator"]
    CheckSize -->|No| AllocStandard
```

Sources: [bitsandbytes/optim/optimizer.py:262-350]()

---

## Update Flow and Execution Dispatch

```mermaid
graph TD
    StepCall["Optimizer8bit.step()\nbitsandbytes/optim/optimizer.py"] --> UpdateStep["update_step()\nbitsandbytes/optim/optimizer.py"]
    UpdateStep --> CheckDtype{"state['state1'].dtype"}
    CheckDtype -->|torch.float32| Call32["F.optimizer_update_32bit()\nbitsandbytes/functional.py"]
    CheckDtype -->|torch.uint8| CheckBlock{"config['block_wise'] == True?"}
    CheckBlock -->|Yes| Call8Block["F.optimizer_update_8bit_blockwise()\nbitsandbytes/functional.py"]
    CheckBlock -->|No| Call8["F.optimizer_update_8bit()\nbitsandbytes/functional.py"]
```

Sources: [bitsandbytes/optim/optimizer.py:444-588](), [bitsandbytes/functional.py:1112-1198]()

---

# Page: GlobalOptimManager

# GlobalOptimManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/optim/ademamix.py](bitsandbytes/optim/ademamix.py)
- [bitsandbytes/optim/optimizer.py](bitsandbytes/optim/optimizer.py)
- [docs/source/reference/optim/optim_overview.mdx](docs/source/reference/optim/optim_overview.mdx)
- [tests/test_optim.py](tests/test_optim.py)

</details>



This page documents the `GlobalOptimManager` singleton class within `bitsandbytes`, which provides centralized configuration management for optimizers [bitsandbytes/optim/optimizer.py:26-29](). The manager enables parameter-specific optimizer configuration overrides, allowing different parameters within the same optimizer instance to use customized settings such as precision bits (`optim_bits`), learning rates (`lr`), or other optimizer-specific hyperparameters [bitsandbytes/optim/optimizer.py:60-76]().

## Purpose and Architecture

The `GlobalOptimManager` implements a singleton pattern to maintain global configuration states across parameter groups and optimizer instances [bitsandbytes/optim/optimizer.py:26-48](). It allows fine-grained runtime control over whether specific layers or parameters are optimized using 8-bit or 32-bit states.

### Class Architecture Diagram

The following diagram maps the structural relationship between `GlobalOptimManager`, `Optimizer8bit`, and supporting helper structures:

```mermaid
classDiagram
    class GlobalOptimManager {
        -_instance: GlobalOptimManager
        -pid2config: dict
        -index2config: dict
        -optimizer: Optional
        -uses_config_override: bool
        -module_weight_config_triple: list
        +get_instance() GlobalOptimManager
        +initialize() void
        +register_parameters(params) void
        +override_config(parameters, key, value, key_value_dict) void
        +register_module_override(module, param_name, config) void
    }
    
    class Optimizer8bit {
        -mng: GlobalOptimManager
        -name2qmap: dict
        -is_paged: bool
        -page_mng: GlobalPageManager
        +fill_qmap() void
        +state_dict() dict
    }
    
    GlobalOptimManager <-- Optimizer8bit : "uses instance via GlobalOptimManager.get_instance()"
```

Sources: [bitsandbytes/optim/optimizer.py:26-116](), [bitsandbytes/optim/optimizer.py:117-138]()

---

## Core Functionality and Singleton Pattern

### Initialization and Instance Retrieval

Direct instantiation of `GlobalOptimManager` is disabled by overriding `__init__` to raise a `RuntimeError`, enforcing the use of the `get_instance()` class method [bitsandbytes/optim/optimizer.py:33-48]().

```python
@classmethod
def get_instance(cls):
    if cls._instance is None:
        cls._instance = cls.__new__(cls)
        cls._instance.initialize()
    return cls._instance
```

The `initialize()` method resets all internal lookup dictionaries and flags:
- `pid2config`: Maps parameter memory object IDs (`id(p)`) to override configuration dictionaries [bitsandbytes/optim/optimizer.py:37]().
- `index2config`: Maps `(group_index, param_index)` tuples to override configuration dictionaries [bitsandbytes/optim/optimizer.py:38]().
- `uses_config_override`: Boolean flag set to `True` once any override is applied [bitsandbytes/optim/optimizer.py:40]().
- `module_weight_config_triple`: Stores tuples of `(module, param_name, config)` for module-level configuration [bitsandbytes/optim/optimizer.py:41]().

Sources: [bitsandbytes/optim/optimizer.py:26-48]()

---

## Parameter Registration and Configuration Overrides

### Parameter Registration Workflow

Before parameters are moved or wrapped by an optimizer, they must be registered with the manager via `register_parameters()` [bitsandbytes/optim/optimizer.py:50-59]().

```mermaid
flowchart TD
    A["register_parameters(params)"] --> B["Normalize to param_groups list"]
    B --> C["Iterate over group_index, group in enumerate(param_groups)"]
    C --> D["Iterate over p_index, p in enumerate(group['params'])"]
    D --> E{"id(p) in pid2config?"}
    E -- Yes --> F["Map index2config[(group_index, p_index)] = pid2config[id(p)]"]
    E -- No --> G["Skip / No override"]
```

Sources: [bitsandbytes/optim/optimizer.py:50-59]()

### Overriding Configuration Parameters

The `override_config()` method enables setting specific hyperparameters for individual tensors or parameters [bitsandbytes/optim/optimizer.py:60-112](). It supports single tensors, lists of tensors, or `torch.nn.Parameter` inputs, updating or creating entries in `pid2config` [bitsandbytes/optim/optimizer.py:98-112]().

```python
def override_config(self, parameters, key=None, value=None, key_value_dict=None):
    self.uses_config_override = True
    if isinstance(parameters, torch.nn.Parameter):
        parameters = [parameters]
    if isinstance(parameters, torch.Tensor):
        parameters = [parameters]
    if key is not None and value is not None:
        assert key_value_dict is None
        key_value_dict = {key: value}

    if key_value_dict is not None:
        for p in parameters:
            if id(p) in self.pid2config:
                self.pid2config[id(p)].update(key_value_dict)
            else:
                self.pid2config[id(p)] = key_value_dict
```

Additionally, `register_module_override()` allows registering configurations by referencing a parent `torch.nn.Module` and parameter attribute name [bitsandbytes/optim/optimizer.py:113-115]().

Sources: [bitsandbytes/optim/optimizer.py:60-115]()

---

## Integration with Optimizer8bit

Optimizers inheriting from `Optimizer8bit` retrieve configuration entries during state initialization and update steps by querying the `GlobalOptimManager` singleton instance stored at `self.mng` [bitsandbytes/optim/optimizer.py:138]().

### Configuration Resolution Sequence

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Manager as "GlobalOptimManager"
    participant Opt as "Optimizer8bit"
    
    User->>Manager: get_instance()
    User->>Manager: register_parameters(model.parameters())
    User->>Manager: override_config(param, key="optim_bits", value=32)
    User->>Opt: __init__(params, optim_bits=8)
    Opt->>Manager: get_instance() (stores self.mng)
    Opt->>Opt: init_state(group, p, gindex, pindex)
    Opt->>Manager: check_overrides() / lookup index2config
    Manager-->>Opt: return parameter-specific config dict
    Opt->>Opt: allocate buffer based on resolved precision
```

Sources: [bitsandbytes/optim/optimizer.py:138]()

---

## Usage Patterns and Examples

### Basic Configuration Override Pattern

A typical workflow involves registering model parameters on the CPU, moving the model to the GPU, initializing an 8-bit optimizer, and selectively overriding specific layers (e.g., forcing a critical layer to use 32-bit precision) [bitsandbytes/optim/optimizer.py:78-95]().

```python
import torch
import bitsandbytes as bnb

mng = bnb.optim.GlobalOptimManager.get_instance()

# 1. Register parameters while still on CPU
mng.register_parameters(model.parameters())

model = model.cuda()

# Create an 8-bit optimizer for all parameters by default
optimizer = bnb.optim.Adam(model.parameters(), lr=0.001, optim_bits=8)

# 2. Override specific parameter settings (e.g., use 32-bit Adam for fc1)
mng.override_config(model.fc1.weight, 'optim_bits', 32)
```

Sources: [bitsandbytes/optim/optimizer.py:78-95]()

### Test Validation Example

The test suite validates `GlobalOptimManager` behavior by confirming that overridden parameters allocate 32-bit buffers while default parameters use 8-bit quantized states [tests/test_optim.py:250-289]().

Sources: [tests/test_optim.py:250-289]()

---

# Page: Native Backend Implementation

# Native Backend Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/kernels.cu](csrc/kernels.cu)
- [csrc/ops.cu](csrc/ops.cu)

</details>



## Purpose and Scope

The native backend implementation layer of bitsandbytes provides high-performance C++, CUDA, SYCL, and CPU routines that execute core quantization primitives, low-precision matrix multiplications, and memory-efficient optimizer updates. This layer forms the computational engine behind PyTorch-facing tensor operations and parameter modules.

This is a parent page providing a high-level architectural overview. For deep technical details, see the child pages:
- For CUDA kernel implementations, blockwise quantization, and 4-bit/8-bit GEMM variants, see [CUDA Kernel Architecture](#7.1).
- For how native operators are registered and exposed to Python via PyTorch dispatcher and `ctypes`, see [Operator Registration and Python-C Interface](#7.2).
- For CPU vectorization and Intel XPU/SYCL native acceleration paths, see [CPU and XPU Native Kernels](#7.3).

---

## Native Code Architecture and Compilation

The native codebase is structured around host-side operation wrappers and device-side compute kernels located in the `csrc/` directory. These components are compiled dynamically depending on the active hardware backend.

Diagram: Native Backend Directory Structure to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    NativeImpl["Native Implementation Layer"]
    KernelLayer["Device Kernel Layer"]
    OpsLayer["Host Operation Layer"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    CSRC["csrc/"]
    KernelsCU["csrc/kernels.cu"]
    OpsCU["csrc/ops.cu"]
    CommonCUH["csrc/common.cuh"]
    QuantFunc["kQuantizeBlockwise<T, blocksize, ...>() [csrc/ops.cu:43-81]"]
    OptFunc["optimizer32bit<T, OPTIMIZER>() [csrc/ops.cu:103-158]"]
    end

    NativeImpl --> CSRC
    KernelLayer --> KernelsCU
    OpsLayer --> OpsCU
    CSRC --> CommonCUH
    KernelsCU --> QuantFunc
    OpsCU --> OptFunc
```

**Sources:** [csrc/kernels.cu:1-12](), [csrc/ops.cu:31-81]()

The compilation workflow targets different hardware backends (CUDA, ROCm, XPU, CPU) by selecting appropriate compiler toolchains via CMake and `setup.py`. Host-side dispatch routines invoke specific device kernel templates compiled specifically for the target architecture.

**Sources:** [csrc/ops.cu:13-37]()

---

## CUDA Kernel Architecture

The CUDA backend implements optimized device kernels for quantization, dequantization, matrix multiplication, and optimizer updates. These kernels leverage NVIDIA CUB primitives for cooperative block reduction and thread-level vector loads.

Diagram: CUDA Kernel Execution Pipeline to Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    direction TB
    QuantizationStep["Blockwise Quantization"]
    OptimizerStep["32-bit/8-bit Optimizer Update"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    QuantKernel["kQuantizeBlockwise() [csrc/ops.cu:43-81]"]
    DequantKernel["kDequantizeBlockwise() [csrc/ops.cu:83-100]"]
    Opt32Kernel["kOptimizer32bit2State() [csrc/ops.cu:120-124]"]
    OptPrecond["kPreconditionOptimizer32bit2State() [csrc/ops.cu:115-118]"]
    end

    QuantizationStep --> QuantKernel
    QuantizationStep --> DequantKernel
    OptimizerStep --> Opt32Kernel
    OptimizerStep --> OptPrecond
```

For comprehensive documentation on thread block dimensions, shared memory usage, memory alignment rules, and low-level quantization lookup tables (`fp4_dequantization_lut`, `nf4_dequantization_lut`), see [CUDA Kernel Architecture](#7.1).

**Sources:** [csrc/kernels.cu:15-44](), [csrc/ops.cu:43-158]()

---

## Operator Registration and Python-C Interface

Native operations are bridged to PyTorch through custom C++ extension bindings. Operations are exposed using PyTorch's native operator registration framework (`torch.ops.bitsandbytes`) and dynamic library loading via `ctypes`.

Diagram: Python to C++ Operator Dispatch to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    PythonDispatcher["PyTorch Dispatcher"]
    CInterface["Dynamic Library Loader"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    TorchOps["torch.ops.bitsandbytes"]
    CtypesLoader["ctypes.CDLL()"]
    OpsCU["csrc/ops.cu"]
    end

    PythonDispatcher --> TorchOps
    CInterface --> CtypesLoader
    TorchOps --> OpsCU
```

For details on how shared libraries are loaded at runtime, function symbol resolution, and Python bindings, see [Operator Registration and Python-C Interface](#7.2).

**Sources:** [csrc/ops.cu:1-12]()

---

## CPU and XPU Native Kernels

In addition to CUDA and ROCm, bitsandbytes supports non-CUDA hardware via CPU-optimized C++ implementations and Intel XPU/SYCL native kernels.

Diagram: Alternative Backends to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    direction TB
    CPUBackend["CPU Vectorization"]
    XPUBackend["Intel XPU Acceleration"]
    end

    subgraph "CodeEntitySpace"
    direction TB
    CPUSrc["csrc/cpu/"]
    XPUSrc["csrc/xpu/"]
    SYCLKernels["SYCL Native Kernels"]
    end

    CPUBackend --> CPUSrc
    XPUBackend --> XPUSrc
    XPUSrc --> SYCLKernels
```

For details regarding AVX512-BF16 support, weight repacking, Intel SYCL kernel execution, and Triton-based XPU operator paths, see [CPU and XPU Native Kernels](#7.3).

**Sources:** [csrc/ops.cu:13-37]()

---

# Page: CUDA Kernel Architecture

# CUDA Kernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [csrc/common.cuh](csrc/common.cuh)
- [csrc/compat.cuh](csrc/compat.cuh)
- [csrc/gemm_4bit.cu](csrc/gemm_4bit.cu)
- [csrc/gemm_4bit_common.cuh](csrc/gemm_4bit_common.cuh)
- [csrc/gemm_4bit_mma.cuh](csrc/gemm_4bit_mma.cuh)
- [csrc/gemm_4bit_simt.cu](csrc/gemm_4bit_simt.cu)
- [csrc/gemm_4bit_simt.cuh](csrc/gemm_4bit_simt.cuh)
- [csrc/gemm_4bit_sm75.cu](csrc/gemm_4bit_sm75.cu)
- [csrc/gemm_4bit_sm80.cu](csrc/gemm_4bit_sm80.cu)
- [csrc/kernels.cu](csrc/kernels.cu)
- [csrc/ops.cu](csrc/ops.cu)

</details>



## Purpose and Scope

This document details the low-level C++/CUDA and HIP kernel implementations powering bitsandbytes' quantization, optimization, and matrix multiplication routines. It covers device-side kernel logic in files like `csrc/kernels.cu` [csrc/kernels.cu:1-1863](), `csrc/gemm_4bit_simt.cu` [csrc/gemm_4bit_simt.cu:1-547](), `csrc/gemm_4bit_sm75.cu` [csrc/gemm_4bit_sm75.cu:1-416](), and `csrc/gemm_4bit_sm80.cu` [csrc/gemm_4bit_sm80.cu:1-699](), alongside host-side dispatch wrappers in `csrc/ops.cu` [csrc/ops.cu:1-690]() and the cross-platform abstraction layer in `csrc/compat.cuh` [csrc/compat.cuh:1-207]().

For Python-facing bindings and operator registration, see [Operator Registration and Python-C Interface](#7.2). For high-level quantization math, see [Quantization and Dequantization Operations](#3.1).

Sources: `csrc/kernels.cu` [csrc/kernels.cu:1-1863](), `csrc/ops.cu` [csrc/ops.cu:1-690](), `csrc/compat.cuh` [csrc/compat.cuh:1-207]()

## Architecture Overview and Portability Layer

The native implementation layer supports both NVIDIA CUDA and AMD ROCm/HIP through a portability wrapper (`csrc/compat.cuh`) that abstracts platform-specific stream types, error handling macros, and bfloat16/half vector datatypes [csrc/compat.cuh:1-207](). Architectural features and warp sizes are managed via `csrc/common.cuh` [csrc/common.cuh:1-105]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        PlatformAbstraction["Platform Portability Abstraction"]
        QuantizationPrimitives["Blockwise Quantization Primitives"]
        MatrixMultiplication["4-bit GEMM Dispatch Layer"]
    end

    subgraph "Code Entity Space"
        compat["csrc/compat.cuh"]
        common["csrc/common.cuh"]
        kQuant["kQuantizeBlockwise()"]
        kDequant["kDequantizeBlockwise()"]
        hostGemm["cgemm_4bit_bf16() / cgemm_4bit_fp16()"]
        dispatchGemm["gemm_4bit() in csrc/gemm_4bit.cu"]
        simtKernel["gemm_4bit_simt()"]
        sm75Kernel["gemm_4bit_sm75_m16n8k8()"]
        sm80Kernel["gemm_4bit_sm80_m16n8k16()"]
    end

    PlatformAbstraction --> compat
    PlatformAbstraction --> common
    QuantizationPrimitives --> kQuant
    QuantizationPrimitives --> kDequant
    MatrixMultiplication --> hostGemm
    hostGemm --> dispatchGemm
    dispatchGemm --> simtKernel
    dispatchGemm --> sm75Kernel
    dispatchGemm --> sm80Kernel
```

Sources: `csrc/compat.cuh` [csrc/compat.cuh:1-207](), `csrc/common.cuh` [csrc/common.cuh:1-105](), `csrc/gemm_4bit.cu` [csrc/gemm_4bit.cu:1-168]()

## Quantization and Dequantization Kernels

Quantization primitives map floating-point values to 4-bit (NF4, FP4) or 8-bit representations block by block, storing per-block scaling factors (`absmax`) [csrc/kernels.cu:32-233](), [csrc/ops.cu:43-81]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        BlockQuant["Blockwise Quantization"]
        BlockDequant["Blockwise Dequantization"]
    end

    subgraph "Code Entity Space"
        opsQuant["quantizeBlockwise() in csrc/ops.cu"]
        kernelQuant["kQuantizeBlockwise() in csrc/kernels.cu"]
        opsDequant["dequantizeBlockwise() in csrc/ops.cu"]
        kernelDequant["kDequantizeBlockwise() in csrc/kernels.cu"]
        lutFP4["FP4_LUT_F32 in csrc/gemm_4bit_common.cuh"]
        lutNF4["NF4_LUT_F32 in csrc/gemm_4bit_common.cuh"]
    end

    BlockQuant --> opsQuant
    opsQuant --> kernelQuant
    BlockDequant --> opsDequant
    opsDequant --> kernelDequant
    kernelDequant --> lutFP4
    kernelDequant --> lutNF4
```

### Key Quantization Functions
- `kQuantizeBlockwise`: Template function supporting block sizes from 32 to 4096 elements, utilizing CUB block load and reduction primitives [csrc/ops.cu:43-81](), [csrc/kernels.cu:285-424]().
- `kDequantizeBlockwise`: Reconstructs original data types (`float`, `half`, `bnb_bfloat16`) using block scales and lookup trees [csrc/ops.cu:83-100](), [csrc/kernels.cu:426-489]().
- `dQuantizeFP4` / `dQuantizeNF4`: Device functions implementing binary search trees for 4-bit quantization maps [csrc/kernels.cu:64-153]().

Sources: `csrc/ops.cu` [csrc/ops.cu:43-100](), `csrc/kernels.cu` [csrc/kernels.cu:32-489](), `csrc/gemm_4bit_common.cuh` [csrc/gemm_4bit_common.cuh:16-54]()

## Optimizer Kernels

Low-level optimizer updates support 32-bit states (Adam, Momentum, RMSprop, Lion, Adagrad, AdEMAMix) and 8-bit blockwise/static states [csrc/ops.cu:102-233](), [csrc/kernels.cu:507-1759]().

- `optimizer32bit`: Host wrapper dispatching to `kPreconditionOptimizer32bit2State`, `kOptimizer32bit2State`, and 1-state equivalents [csrc/ops.cu:102-158](), [csrc/kernels.cu:507-877]().
- `optimizerStatic8bitBlockwise`: Manages 8-bit quantized states with blockwise scaling and 2D quantization lookups (`quantize_2D`) [csrc/ops.cu:160-233](), [csrc/kernels.cu:1353-1759]().

Sources: `csrc/ops.cu` [csrc/ops.cu:102-233](), `csrc/kernels.cu` [csrc/kernels.cu:507-1759]()

## 4-bit GEMM Variants and Matrix Operations

The matrix multiplication routines for 4-bit quantized weights (`gemm_4bit`) dynamically dispatch to SIMT kernels or Tensor Core MMA kernels depending on the hardware architecture (`sm75`, `sm80+`, or ROCm) and tensor shape dimensions [csrc/gemm_4bit.cu:39-134]().

### GEMM Dispatch Architecture
- **SIMT Fallback (`gemm_4bit_simt`)**: Compiled for all architectures (sm60+ and ROCm/HIP), processing 32 elements per warp step with warp reductions and shared memory centroid LUTs [csrc/gemm_4bit_simt.cu:1-547]().
- **sm75 MMA (`gemm_4bit_sm75_m16n8k8`)**: Uses `mma.sync.aligned.m16n8k8` instructions for fp16 precision on Turing GPUs [csrc/gemm_4bit_sm75.cu:76-155]().
- **sm80+ MMA (`gemm_4bit_sm80_m16n8k16`)**: Uses `mma.sync.aligned.m16n8k16` instructions supporting both `__nv_bfloat16` and `half` precisions with double-buffered shared memory pipelines [csrc/gemm_4bit_sm80.cu:103-154]().

Sources: `csrc/gemm_4bit.cu` [csrc/gemm_4bit.cu:39-134](), `csrc/gemm_4bit_simt.cu` [csrc/gemm_4bit_simt.cu:1-547](), `csrc/gemm_4bit_sm75.cu` [csrc/gemm_4bit_sm75.cu:76-155](), `csrc/gemm_4bit_sm80.cu` [csrc/gemm_4bit_sm80.cu:103-154]()

## Kernel Launch Infrastructure and Optimizations

Host wrappers orchestrate grid dimensions, block sizing, and error checking using macros defined in `csrc/compat.cuh` [csrc/compat.cuh:78-88]().

- **Memory Access**: Utilizes CUB block load/store utilities (`BLOCK_LOAD_WARP_TRANSPOSE`) and read-only cache loading via `__ldg()` [csrc/kernels.cu:293-297](), [csrc/kernels.cu:458]().
- **Atomic Operations**: Custom floating-point `atomicMax` implemented using `atomicCAS` loops where hardware support requires it [csrc/kernels.cu:47-57]().

Sources: `csrc/compat.cuh` [csrc/compat.cuh:78-88](), `csrc/kernels.cu` [csrc/kernels.cu:47-57](), `csrc/kernels.cu:293-297]()

---

# Page: Operator Registration and Python-C Interface

# Operator Registration and Python-C Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/_ops.py](bitsandbytes/_ops.py)
- [bitsandbytes/backends/cuda/ops.py](bitsandbytes/backends/cuda/ops.py)
- [bitsandbytes/backends/hpu/ops.py](bitsandbytes/backends/hpu/ops.py)
- [bitsandbytes/cextension.py](bitsandbytes/cextension.py)
- [csrc/kernels.cuh](csrc/kernels.cuh)
- [csrc/ops.cuh](csrc/ops.cuh)
- [csrc/pythonInterface.cpp](csrc/pythonInterface.cpp)
- [tests/test_cuda_setup_evaluator.py](tests/test_cuda_setup_evaluator.py)

</details>



## Purpose and Scope

This document describes how bitsandbytes exposes native C++/CUDA/XPU operations to Python through a two-layer interface architecture: (1) a `ctypes`-based dynamic library loading system that wraps native functions and manages backend-specific pointers, and (2) a `torch.ops` operator registration system that provides PyTorch-integrated access to these operations via `torch.library.define` and `@register_kernel`. This page focuses on the library loading mechanism, symbol exposure, `ctypes` type setup, and error handling. For information about the CUDA kernel implementations themselves, see [CUDA Kernel Architecture](#7.1). For the build system that produces these libraries, see [Building from Source](#8.1) and [CI/CD Pipeline](#8.2).

Sources: [bitsandbytes/cextension.py:1-126](), [bitsandbytes/_ops.py:1-200]()

---

## Architecture Overview

The Python-C interface consists of three primary components:

1. **Dynamic Library Loader** ([bitsandbytes/cextension.py]()): Detects the hardware environment, selects the appropriate native library binary, and loads it via `ctypes`.
2. **Library Wrapper Classes**: Provide a Python interface to native functions with error handling, type information, and backend-specific pointer management (`CudaBNBNativeLibrary`, `XpuBNBNativeLibrary`, `BNBNativeLibrary`).
3. **Operator Registry** (`bitsandbytes/_ops.py` and backend `ops.py` modules): Registers operations with PyTorch's custom operator system via `torch.ops.bitsandbytes.*`.

### Library Loading Flow

```mermaid
flowchart TB
    Import["import_bitsandbytes"]
    GetNative["get_native_library"]
    DetectEnv{"Environment_Detection"}
    
    GetSpecs["get_cuda_specs"]
    GetPath["get_cuda_bnb_library_path"]
    CheckOverride{"BNB_CUDA_VERSION_override"}
    
    XPUPath["XPU_libbitsandbytes_xpu_so"]
    CPUPath["CPU_libbitsandbytes_cpu_so"]
    
    CheckExists{"Library_file_exists"}
    LoadCTypes["ctypes_cdll_LoadLibrary"]
    
    CheckAttr{"has_get_context"}
    
    WrapCuda["CudaBNBNativeLibrary"]
    WrapXpu["XpuBNBNativeLibrary"]
    WrapBase["BNBNativeLibrary"]
    
    ErrorHandler["ErrorHandlerMockBNBNativeLibrary"]
    
    GlobalLib["Global_lib_object"]
    
    Import --> GetNative
    GetNative --> DetectEnv
    
    DetectEnv -->|"torch.version.hip or cuda"| GetSpecs
    DetectEnv -->|"torch._C._has_xpu"| XPUPath
    DetectEnv -->|"else"| CPUPath
    
    GetSpecs --> CheckOverride
    CheckOverride -->|"Yes"| GetPath
    CheckOverride -->|"No"| GetPath
    
    GetPath --> CheckExists
    XPUPath --> CheckExists
    CPUPath --> CheckExists
    
    CheckExists -->|"No"| ErrorHandler
    CheckExists -->|"Yes"| LoadCTypes
    
    LoadCTypes -->|"Success"| CheckAttr
    LoadCTypes -->|"Exception"| ErrorHandler
    
    CheckAttr -->|"Yes_CUDA"| WrapCuda
    CheckAttr -->|"Has_managed_ptr"| WrapXpu
    CheckAttr -->|"No"| WrapBase
    
    WrapCuda --> GlobalLib
    WrapXpu --> GlobalLib
    WrapBase --> GlobalLib
    ErrorHandler --> GlobalLib
```

Sources: [bitsandbytes/cextension.py:22-126]()

---

## Library Wrapper Class Hierarchy

The interface uses specialized wrapper classes to provide different levels of functionality and pointer return handling:

```mermaid
classDiagram
    class BNBNativeLibrary {
        -_lib: ctypes_CDLL
        +compiled_with_cuda: bool
        +__init__(lib: ctypes_CDLL)
        +__getattr__(name)
        +__getitem__(item)
    }
    
    class CudaBNBNativeLibrary {
        +compiled_with_cuda: bool
        +__init__(lib: ctypes_CDLL)
    }
    
    class XpuBNBNativeLibrary {
        +__init__(lib: ctypes_CDLL)
    }
    
    class ErrorHandlerMockBNBNativeLibrary {
        +__init__(error_msg: str)
        +__getattr__(name)
    }
    
    BNBNativeLibrary <|-- CudaBNBNativeLibrary
    BNBNativeLibrary <|-- XpuBNBNativeLibrary
    BNBNativeLibrary <|-- ErrorHandlerMockBNBNativeLibrary
```

### BNBNativeLibrary

The base wrapper class provides attribute-based access to native library functions through Python's `__getattr__` mechanism [bitsandbytes/cextension.py:83-106](). When a function name is accessed, it returns the corresponding `ctypes` function object from the loaded library. If the function doesn't exist, it returns a placeholder that raises an informative `RuntimeError` for CPU-only builds [bitsandbytes/cextension.py:90-103]().

Sources: [bitsandbytes/cextension.py:83-108]()

### CudaBNBNativeLibrary and XpuBNBNativeLibrary

- **`CudaBNBNativeLibrary`**: Extends `BNBNativeLibrary` for CUDA/ROCm libraries. Sets explicit return types (`restype = ct.c_void_p`) for pointer-returning functions such as `get_context` and `cget_managed_ptr` [bitsandbytes/cextension.py:109-117]().
- **`XpuBNBNativeLibrary`**: Supports Intel XPU environments with SYCL USM paged memory, configuring `cget_managed_ptr` return types when available [bitsandbytes/cextension.py:118-125]().

Sources: [bitsandbytes/cextension.py:109-126]()

---

## Dynamic Library Path Resolution

The library loading system constructs platform-specific paths based on hardware detection and environment specifications:

### Path Construction Logic

The function `get_cuda_bnb_library_path()` scans packaged libraries [bitsandbytes/cextension.py:22-81]() using priority sorting:
1. Exact version match.
2. Highest packaged version $\le$ runtime version within the same major version.
3. Lowest packaged version $>$ runtime version within the same major version.

Sources: [bitsandbytes/cextension.py:22-81](), [tests/test_cuda_setup_evaluator.py:11-106]()

---

## Ctypes Setup and Function Signatures

Once the native library is loaded via `ctypes`, backend modules (such as `bitsandbytes/backends/cuda/ops.py`) configure argument types (`argtypes`) and return types (`restype`) for each native symbol before invocation [bitsandbytes/backends/cuda/ops.py:16-66]().

### Example Ctypes Setup

```python
_setup_ctypes(
    [f"cdequantize_blockwise_{d}_{q}" for d in ("fp32", "bf16", "fp16") for q in ("nf4", "fp4")]
    + [f"cdequantize_blockwise_{d}" for d in ("fp32", "bf16", "fp16")],
    [ct.c_void_p] * 4 + [ct.c_int32, ct.c_int32, ct.c_void_p],
)
```

Sources: [bitsandbytes/backends/cuda/ops.py:16-67](), [csrc/pythonInterface.cpp:37-133]()

---

## Operator Registration via torch.ops

Bitsandbytes registers custom operations with PyTorch's operator dispatcher using `torch.library.define` and `@register_kernel` [bitsandbytes/_ops.py:1-200]().

```mermaid
flowchart TB
    DefineOp["torch_library_define_bitsandbytes_int8_linear_matmul"]
    FakeImpl["@register_fake_bitsandbytes_int8_linear_matmul"]
    KernelImpl["@register_kernel_bitsandbytes_int8_linear_matmul_cuda"]
    CTypesCall["lib_cigemmlt_32"]
    
    DefineOp --> FakeImpl
    DefineOp --> KernelImpl
    KernelImpl --> CTypesCall
```

### Registered Operators

Key operators defined in `bitsandbytes/_ops.py`:
- `bitsandbytes::int8_linear_matmul` [bitsandbytes/_ops.py:56-68]()
- `bitsandbytes::int8_scaled_mm` [bitsandbytes/_ops.py:37-54]()
- `bitsandbytes::int8_vectorwise_quant` [bitsandbytes/_ops.py:89-106]()
- `bitsandbytes::dequantize_4bit` [bitsandbytes/_ops.py:162-185]()

Sources: [bitsandbytes/_ops.py:1-196](), [bitsandbytes/backends/cuda/ops.py:78-88]()

---

## Summary of Key Components

| Component | File | Purpose |
|-----------|------|---------|
| `get_cuda_bnb_library_path()` | [bitsandbytes/cextension.py:22-81]() | Resolves matching CUDA/ROCm library binary path |
| `BNBNativeLibrary` | [bitsandbytes/cextension.py:83-108]() | Base `ctypes` wrapper with fallback handling |
| `CudaBNBNativeLibrary` | [bitsandbytes/cextension.py:109-117]() | CUDA/ROCm wrapper with context pointer bindings |
| `_setup_ctypes` | [bitsandbytes/backends/cuda/ops.py:16-21]() | Configures `argtypes` and `restype` for native calls |
| `torch.library.define` | [bitsandbytes/_ops.py:10-165]() | Registers custom ops under the `bitsandbytes::` namespace |

Sources: [bitsandbytes/cextension.py:1-126](), [bitsandbytes/_ops.py:1-196]()

---

# Page: CPU and XPU Native Kernels

# CPU and XPU Native Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/backends/triton/kernels_4bit.py](bitsandbytes/backends/triton/kernels_4bit.py)
- [bitsandbytes/backends/triton/kernels_8bit_quant.py](bitsandbytes/backends/triton/kernels_8bit_quant.py)
- [csrc/common.h](csrc/common.h)
- [csrc/cpu_ops.cpp](csrc/cpu_ops.cpp)
- [csrc/cpu_ops.h](csrc/cpu_ops.h)
- [csrc/xpu_kernels.cpp](csrc/xpu_kernels.cpp)
- [csrc/xpu_kernels.h](csrc/xpu_kernels.h)
- [csrc/xpu_ops.cpp](csrc/xpu_ops.cpp)
- [csrc/xpu_ops.h](csrc/xpu_ops.h)

</details>



This page documents the native C++ CPU implementations, Intel XPU/SYCL kernels, and Triton-based operator paths within `bitsandbytes`. It covers low-level quantization routines, vectorized SIMD/AMX optimizations for CPU, SYCL queue dispatching for Intel hardware, and fallback Triton JIT kernels.

---

## 1. CPU Native Kernels and Vectorized Optimizations

The CPU backend (`csrc/cpu_ops.cpp` and `csrc/cpu_ops.h`) provides highly optimized quantization primitives for hosts lacking CUDA or running non-GPU workloads. It supports blockwise quantization for standard floating-point types as well as half-precision variants (`bf16` and `fp16`), utilizing OpenMP for multi-core parallelism and explicit SIMD instructions (such as ARM NEON and x86 AVX2/AMX).

### Multi-Threading and Parallelization
To efficiently utilize multi-core CPUs, `bitsandbytes` implements a 2D parallel block scheduler (`parallel_2d`) and OpenMP work-sharing macros (`BNB_OMP_PARALLEL_FOR`) [csrc/cpu_ops.cpp:9-14](), [csrc/cpu_ops.h:78-124](). The helper function `adjust_num_threads` ensures even thread allocation, preventing thread-inefficiency on edge core counts [csrc/cpu_ops.h:71-76]().

### SIMD and Vectorized Dequantization
On ARM architecture targets (`__aarch64__`), the library leverages NEON vector intrinsics to accelerate 4-bit unpacking and table lookup dequantization via `neon_dequant_4bit_16values` [csrc/cpu_ops.cpp:89-132](). Lookup tables for NF4 (`neon_nf4_lut`) and FP4 (`neon_fp4_lut`) load 16-element float codebooks into vector registers [csrc/cpu_ops.cpp:44-81](). Conversion utilities like `neon_bf16x4_to_f32` and `neon_f32_to_bf16x4` handle half-precision type casting natively in vector lanes [csrc/cpu_ops.cpp:134-153]().

On x86 architectures, AVX2 and F16C instructions are used for rapid half-precision conversions (`float_to_fp16`, `fp16_to_float`) [csrc/cpu_ops.h:153-205]().

```mermaid
graph TD
    A["CPU_Input_Tensor"] --> B["parallel_2d / BNB_OMP_PARALLEL_FOR"]
    B --> C{"Architecture Check"}
    C -->|ARM_NEON| D["neon_dequant_4bit_16values"]
    C -->|x86_AVX2| E["AVX2_F16C_Intrinsics"]
    C -->|Generic_Fallback| F["lookup_code_index"]
    D --> G["Dequantized_Output_Tensor"]
    E --> G
    F --> G

    subgraph Code_Entities
        B["csrc/cpu_ops.h:parallel_2d"]
        D["csrc/cpu_ops.cpp:neon_dequant_4bit_16values"]
        F["csrc/cpu_ops.cpp:lookup_code_index"]
    end
```
*Figure 1: Natural Language to Code Space Mapping for CPU Quantization and SIMD Dispatch.*

Sources: `csrc/cpu_ops.cpp`, `csrc/cpu_ops.h`

---

## 2. Intel XPU and SYCL Native Kernels

For Intel XPU devices, `bitsandbytes` implements a SYCL-based native kernel layer (`csrc/xpu_ops.h`, `csrc/xpu_ops.cpp`, `csrc/xpu_kernels.h`, `csrc/xpu_kernels.cpp`). This layer bridges PyTorch operations to Intel GPU execution units using SYCL workgroups and subgroups.

### Execution Submissions and Queue Management
Kernel dispatches are managed via inline submission wrappers (`sycl_kernel_submit` and `sycl_comp_kernel_submit`) defined in `csrc/xpu_ops.h` [csrc/xpu_ops.h:15-29](). These templates configure subgroup sizes (`reqd_sub_group_size`) and bind local accessors for shared memory when required.

### Blockwise Dequantization on XPU
The core dequantization routine is encapsulated in the `kDequantizeBlockwise` class template (`csrc/xpu_kernels.h`) [csrc/xpu_kernels.h:7-21](). It handles three quantization formats (`General8bit`, `FP4`, and `NF4`) by dispatching work items across local workgroups:

```cpp
template <typename T, int TILE_SIZE, int NUM_PER_TH, int DATA_TYPE> 
class kDequantizeBlockwise {
  public:
    SYCL_EXTERNAL void operator()(sycl::nd_item<1> item) const;
    // ...
};
```
*Reference: `csrc/xpu_kernels.h:7-21`*

The kernel computes local absmax scaling factors using bit-shift optimizations (`std::countl_zero`), unpacks 4-bit nibbles or loads 8-bit codes, and maps them through `dDequantizeFP4` or `dDequantizeNF4` before scaling to type `T` (`float`, `sycl::half`, or `sycl::ext::oneapi::bfloat16`) [csrc/xpu_kernels.cpp:96-172]().

### 4-bit Matrix-Vector Multiplication Inference
The `kgemv_4bit_inference` class provides specialized 4-bit GEMV primitives on XPU, utilizing SYCL local accessors (`quant_map`) for codebook caching within workgroups [csrc/xpu_kernels.h:23-51]().

```mermaid
graph TD
    A["Python_XPU_Op_Call"] --> B["sycl_kernel_submit"]
    B --> C["kDequantizeBlockwise_Kernel"]
    C --> D{"DATA_TYPE Check"}
    D -->|General8bit| E["Codebook_Lookup"]
    D -->|FP4| F["dDequantizeFP4"]
    D -->|NF4| G["dDequantizeNF4"]
    E --> H["Scaled_Output_Buffer"]
    F --> H
    G --> H

    subgraph Code_Entities
        B["csrc/xpu_ops.h:sycl_kernel_submit"]
        C["csrc/xpu_kernels.h:kDequantizeBlockwise"]
        F["csrc/xpu_kernels.cpp:dDequantizeFP4"]
        G["csrc/xpu_kernels.cpp:dDequantizeNF4"]
    end
```
*Figure 2: Natural Language to Code Space Mapping for Intel XPU SYCL Dequantization Pipeline.*

Sources: `csrc/xpu_ops.h`, `csrc/xpu_ops.cpp`, `csrc/xpu_kernels.h`, `csrc/xpu_kernels.cpp`

---

## 3. Triton-Based XPU Operator Path

When native SYCL kernels are bypassed or when running on accelerator backends supporting Triton, `bitsandbytes` utilizes Triton JIT-compiled Python kernels (`bitsandbytes/backends/triton/`). These serve as flexible fallback implementations for blockwise quantization and dequantization.

### 4-bit Triton Kernels (`kernels_4bit.py`)
* `quantize_fp4_blockwise_kernel`: Computes blockwise absolute maximums, normalizes tensor partitions, maps normalized values to 4-bit FP4 representations via explicit threshold branching, and packs nibbles into `uint8` output streams [bitsandbytes/backends/triton/kernels_4bit.py:19-74]().
* `quantize_nf4_blockwise_kernel`: Performs identical blockwise partitioning for the NormalFloat4 (NF4) quantile distribution [bitsandbytes/backends/triton/kernels_4bit.py:88-159]().
* `quantize_4bit_blockwise_triton`: Python grid launch wrapper configuring thread blocks via `triton.cdiv` [bitsandbytes/backends/triton/kernels_4bit.py:161-175]().

### 8-bit Triton Kernels (`kernels_8bit_quant.py`)
* `quantize_8bit_blockwise_kernel`: Executes parallel blockwise quantization using binary search over the quantization codebook (`quantize_8bit_blockwise_kernel_util`) [bitsandbytes/backends/triton/kernels_8bit_quant.py:84-133]().
* `dequant_8bit_blockwise`: Reconstructs higher-precision activations from 8-bit indices and absmax scaling vectors [bitsandbytes/backends/triton/kernels_8bit_quant.py:45-71]().

Sources: `bitsandbytes/backends/triton/kernels_4bit.py`, `bitsandbytes/backends/triton/kernels_8bit_quant.py`

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [COMPILE_H100_L40.md](COMPILE_H100_L40.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agents/testing_guide.md](agents/testing_guide.md)
- [agents/worktree_guide.md](agents/worktree_guide.md)

</details>



This page serves as a high-level guide for developers contributing to the `bitsandbytes` library. It covers the core development workflow, quality assurance requirements, and provides links to detailed child pages for specific sub-topics such as compilation, CI/CD, testing, debugging, maintainer tooling, and benchmarking.

For detailed instructions on compiling the library from source for various backends, see [Building from Source](#8.1). For information about GitHub Actions workflows, see [CI/CD Pipeline](#8.2). For running test suites and understanding fixtures, see [Testing Framework](#8.3). For troubleshooting and the diagnostics CLI, see [Diagnostics and Debugging](#8.4). For maintainer workflows and LLM agent instructions, see [Agent Guides and Maintainer Tooling](#8.5). For performance benchmarks and usage examples, see [Benchmarking and Examples](#8.6).

## Development Workflow and Repository Standards

Development on `bitsandbytes` follows strict conventions to maintain code quality and stability. Contributors must use isolated Git worktrees for branch work, run the full pre-commit suite prior to submitting pull requests, and execute targeted tests rather than the entire test suite `[CLAUDE.md:1-43]`, `[agents/worktree_guide.md:1-16]()`.

```mermaid
graph TD
    A["MainCheckout"/.git] -->|"git worktree add"| B["WorktreeDirectory"~/git/bnb-fix-<NUMBER>]
    B --> C["WriteCode"/.py/.cu]
    C --> D["PreCommitSuite"/.pre-commit-config.yaml]
    D --> E["TargetedTests"/tests/]
    E --> F["PullRequest"/.github/workflows/]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```
Diagram: Development workflow and quality gates linking developer commands to repository structures.

Sources: [CLAUDE.md:1-34](), [agents/worktree_guide.md:1-25]()

## Building from Source

Compiling `bitsandbytes` from source is required when working on native C++/CUDA/HIP/XPU code or targeting specific GPU architectures (such as NVIDIA H100 or L40). The build system uses CMake via `CMakeLists.txt` and supports configuring compute backends and target capabilities `[COMPILE_H100_L40.md:1-39]`.

For comprehensive instructions covering CPU, CUDA, ROCm, and XPU backends, see [Building from Source](#8.1).

Sources: [COMPILE_H100_L40.md:1-113](), [CMakeLists.txt:1-223]()

## CI/CD Pipeline

The `bitsandbytes` continuous integration pipeline utilizes GitHub Actions to automate building native binaries across multiple platforms and compute backends, running test suites, validating lint rules, and publishing packages `[.github/workflows/python-package.yml:1-412]`.

For details on the workflow jobs, build matrices, and wheel packaging steps, see [CI/CD Pipeline](#8.2).

Sources: [.github/workflows/python-package.yml:1-412]()

## Testing Framework

The test suite contains thousands of parametrized tests covering functional primitives, quantized modules, optimizers, and autograd functions `[agents/testing_guide.md:1-87]`. Tests should be run with optimal parallelization using `pytest-xdist` (`-n 4`) to balance CPU preparation and GPU execution `[agents/testing_guide.md:5-45]`.

For details on test organization, device helpers, fixtures, and known architecture-specific failures (such as Blackwell int8 restrictions), see [Testing Framework](#8.3).

```mermaid
graph TD
    A["PyTestRunner"/pytest] -->|"pytest -n 4"| B["WorkerPool" / xdist]
    B --> C["TestFunctional" / tests/test_functional.py]
    B --> D["TestGemv4Bit" / tests/test_gemv_4bit.py]
    C --> E["DeviceBackend" / BNB_TEST_DEVICE]
    D --> E
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Diagram: Test execution architecture showing pytest-xdist worker distribution across functional and GEMV test modules.

Sources: [agents/testing_guide.md:1-87]()

## Diagnostics and Debugging

Diagnosing runtime environment issues—such as missing CUDA libraries, version mismatches between PyTorch and the CUDA Toolkit, or incorrect dynamic library loading—is supported through the built-in diagnostics module.

For instructions on invoking the diagnostics CLI (`python -m bitsandbytes`) and resolving common setup problems, see [Diagnostics and Debugging](#8.4).

Sources: [bitsandbytes/cuda_setup/main.py]()

## Agent Guides and Maintainer Tooling

The repository includes a dedicated `agents/` directory containing maintainer guidelines, LLM agent instructions, architecture notes, pull request review checklists, dispatch guides, and GitHub issue management scripts `[CLAUDE.md:45-64]`, `[agents/worktree_guide.md:1-42]`.

For detailed documentation on maintainer tooling, dispatch workflows, and review processes, see [Agent Guides and Maintainer Tooling](#8.5).

Sources: [CLAUDE.md:45-64](), [agents/worktree_guide.md:1-41]()

## Benchmarking and Examples

To evaluate inference performance, matrix multiplication speeds, optimizer throughput, and XPU/CPU acceleration, the repository provides scripts under `benchmarking/` and usage demonstrations under `examples/`.

For instructions on running performance benchmarks and sample inference scripts, see [Benchmarking and Examples](#8.6).

Sources: [pyproject.toml:73-77]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/build-cpu.sh](.github/scripts/build-cpu.sh)
- [.github/scripts/build-cuda.sh](.github/scripts/build-cuda.sh)
- [.github/scripts/build-rocm.sh](.github/scripts/build-rocm.sh)
- [.github/scripts/build-xpu-windows.bat](.github/scripts/build-xpu-windows.bat)
- [.github/scripts/build-xpu.sh](.github/scripts/build-xpu.sh)
- [.github/scripts/set_platform_tag.py](.github/scripts/set_platform_tag.py)
- [CHANGELOG.md](CHANGELOG.md)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bitsandbytes/__init__.py](bitsandbytes/__init__.py)
- [setup.py](setup.py)

</details>



This document covers the comprehensive process of building `bitsandbytes` from source code via CMake across different hardware backends (`cuda`, `hip`, `xpu`, `cpu`), detailing the build system architecture, configuration parameters, and platform-specific compilation workflows. Building from source is required for custom modifications, debugging, or deploying on platforms where pre-built wheels are unavailable.

For installation methods using pre-built packages, see [Installation and Setup](#2). For details about the CI/CD build pipeline, see [CI/CD Pipeline](#8.2).

---

## Build System Architecture

The `bitsandbytes` build system coordinates Python setuptools packaging with a native CMake build configuration. The Python package uses custom setuptools command subclasses (`ExtBuildPy`) to trigger CMake extensions during installation [setup.py:15-34]().

```mermaid
graph TD
    subgraph Python["Python Space"]
        Setup["setup.py"] --> ExtBuildPy["ExtBuildPy"]
        ExtBuildPy -->|runs build_command| BinaryDist["BinaryDistribution"]
    end
    
    subgraph CMake["Native CMake Space"]
        ExtBuildPy -->|invokes via CLI| CMakeLists["CMakeLists.txt"]
        CMakeLists -->|selects COMPUTE_BACKEND| Sources["Source Routing"]
        Sources -->|cuda| OpsCu["csrc/ops.cu & csrc/kernels.cu"]
        Sources -->|hip/xpu| XpuFiles["csrc/xpu_ops.cpp & csrc/xpu_kernels.cpp"]
        Sources -->|cpu| CpuFiles["csrc/cpu_ops.cpp & csrc/pythonInterface.cpp"]
    end

    CppBuild["Compiled Shared Library"]
    OpsCu --> CppBuild
    XpuFiles --> CppBuild
    CpuFiles --> CppBuild
    BinaryDist --> PackageOutput["bitsandbytes/*.so / .dll / .dylib"]
    CppBuild --> PackageOutput
```

*Build System Code and Architecture Flow*

Sources: [setup.py:15-34](), [CMakeLists.txt:63-65]()

---

## CMake Configuration Options

The core native compilation is controlled by `CMakeLists.txt`. CMake accepts several configuration arguments to customize the build environment, target architectures, and compute backends [CMakeLists.txt:6-16]().

| CMake Variable | Values / Options | Description |
|----------------|------------------|-------------|
| `COMPUTE_BACKEND` | `cpu`, `cuda`, `hip`, `xpu` | Selects the active target hardware compute backend [CMakeLists.txt:6](), [CMakeLists.txt:69-70]() |
| `CUDA_VERSION` | Shortcode (e.g. `128`) | Expected CUDA version for sanity-checking against the discovered compiler [CMakeLists.txt:7](), [CMakeLists.txt:145]() |
| `COMPUTE_CAPABILITY` | Semicolon-separated (e.g. `75;80;90`) | GPU architectures / compute codes to target for NVCC [CMakeLists.txt:9-10]() |
| `PTXAS_VERBOSE` | `ON`, `OFF` | Passes the `-v` verbose flag to the PTX Assembler [CMakeLists.txt:12](), [CMakeLists.txt:71]() |
| `ROCM_VERSION` | Version string (e.g. `70`) | Overrides the ROCm version shortcode used in the output library name [CMakeLists.txt:13-16]() |

```mermaid
graph TD
    UserCLI["cmake -DCOMPUTE_BACKEND=..."] --> CMakeParse["CMakeLists.txt"]
    CMakeParse --> CheckCUDA{COMPUTE_BACKEND == cuda}
    CMakeParse --> CheckHIP{COMPUTE_BACKEND == hip}
    CMakeParse --> CheckXPU{COMPUTE_BACKEND == xpu}
    CMakeParse --> CheckCPU{COMPUTE_BACKEND == cpu}

    CheckCUDA -->|Yes| EnableCUDA["enable_language(CUDA)<br>find_package(CUDAToolkit)"]
    CheckHIP -->|Yes| EnableHIP["Configure HIP flags & ROCm paths"]
    CheckXPU -->|Yes| EnableXPU["Set BUILD_XPU=ON"]
    CheckCPU -->|Yes| EnableCPU["Set BUILD_CPU=ON<br>find_package(OpenMP)"]

    EnableCUDA --> OutputLib["libbitsandbytes* shared library"]
    EnableHIP --> OutputLib
    EnableXPU --> OutputLib
    EnableCPU --> OutputLib
```

*Backend Selection Logic*

Sources: [CMakeLists.txt:6-16](), [CMakeLists.txt:81-116]()

---

## Compute Backend Compilation Workflows

### 1. CUDA Backend (NVIDIA GPUs)
The CUDA backend compiles device kernels defined in `csrc/ops.cu` and `csrc/kernels.cu` [CMakeLists.txt:64](). Target compute capabilities are automatically or manually configured via script [.github/scripts/build-cuda.sh:8-31]().

To build locally for CUDA:
```bash
cmake -B build -DCOMPUTE_BACKEND=cuda -DCOMPUTE_CAPABILITY="75;80;89;90"
cmake --build build --config Release
```

The build script configures Rocky Linux / Docker containers or local environments, managing MSVC compiler version overrides if required (`--allow-unsupported-compiler`) [.github/scripts/build-cuda.sh:33-47]().

Sources: [.github/scripts/build-cuda.sh:1-51](), [CMakeLists.txt:118-163]()

### 2. ROCm / HIP Backend (AMD GPUs)
The HIP backend compiles for AMD devices using `clang++` / `hipcc` [.github/scripts/build-rocm.sh:26-46](). 

To build locally for ROCm:
```bash
cmake -B build -DCOMPUTE_BACKEND=hip -DBNB_ROCM_ARCH="gfx90a;gfx942;gfx1100"
cmake --build build --parallel
```

On Windows or Linux containers, the script provisions ROCm headers/libraries and applies offload compression flags (`--offload-compress`) [.github/scripts/build-rocm.sh:58-97]().

Sources: [.github/scripts/build-rocm.sh:1-102](), [CMakeLists.txt:20-46]()

### 3. Intel XPU Backend (Intel GPUs)
The XPU backend builds Intel oneAPI / SYCL kernels via `csrc/xpu_ops.cpp` and `csrc/xpu_kernels.cpp` [CMakeLists.txt:65]().

To build locally for Linux/Windows:
```bash
# Ensure oneAPI environment is sourced (e.g., setvars.bat on Windows)
cmake -B build -G Ninja -DCOMPUTE_BACKEND=xpu
cmake --build build --config Release
```

Sources: [.github/scripts/build-xpu.sh:1-28](), [.github/scripts/build-xpu-windows.bat:1-39](), [CMakeLists.txt:93-100]()

### 4. CPU Backend
The CPU backend compiles `csrc/cpu_ops.cpp` and `csrc/pythonInterface.cpp` [CMakeLists.txt:63](), enabling OpenMP thread pools where available [CMakeLists.txt:115]().

To build locally:
```bash
cmake -B build -DCOMPUTE_BACKEND=cpu
cmake --build build --config Release
```

Sources: [.github/scripts/build-cpu.sh:1-16](), [CMakeLists.txt:108-116]()

---

## Python Package Integration

Setuptools orchestrates the build process using `setup.py`. The `ExtBuildPy` class intercepts the `build_py` phase to invoke CMake before collecting native extensions into the package directory [setup.py:20-34]().

```mermaid
graph TD
    PythonInvoke["pip install -e ."] --> SetupPy["setup.py"]
    SetupPy --> CheckSkip{"os.environ['BNB_SKIP_CMAKE']"}
    CheckSkip -->|1 / true / yes| SkipCMake["Skip CMake build step"]
    CheckSkip -->|False / Unset| RunExtBuild["ExtBuildPy.run()"]
    RunExtBuild --> RunCMake["Run cmake build via scikit-build-core or manual invoke"]
    RunCMake --> CopyArtifacts["Place compiled library into bitsandbytes/"]
    CopyArtifacts --> FinalInstall["Complete python package installation"]
```

*Python Packaging and Build Hook Execution*

Sources: [setup.py:20-34](), [setup.py:46-49]()

To bypass CMake execution during Python packaging (e.g., when packaging pre-compiled binaries), set the environment variable:
```bash
export BNB_SKIP_CMAKE=1
pip install -e .
```

Sources: [setup.py:22-24]()

---

## Troubleshooting Common Build Issues

1. **Scikit-Build-Core Missing**: If `scikit-build-core` is absent, setuptools warns that CMake will not be invoked automatically, requiring manual CMake configuration [setup.py:29-33]().
2. **CUDA / MSVC Version Mismatch**: On Windows with newer Visual Studio versions (e.g., VS2022 17.10+), CMake automatically appends `--allow-unsupported-compiler` and `-D_ALLOW_COMPILER_AND_STL_VERSION_MISMATCH` to allow older CUDA toolkits to compile [CMakeLists.txt:126-133]().
3. **Backend Not Found**: Verify that `COMPUTE_BACKEND` matches the installed PyTorch variant (e.g., matching a CUDA-enabled PyTorch build with `-DCOMPUTE_BACKEND=cuda`).

Sources: [setup.py:20-34](), [CMakeLists.txt:118-135]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build_documentation.yml](.github/workflows/build_documentation.yml)
- [.github/workflows/build_pr_documentation.yml](.github/workflows/build_pr_documentation.yml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/python-package.yml](.github/workflows/python-package.yml)
- [.github/workflows/stale.yml.disabled](.github/workflows/stale.yml.disabled)
- [.github/workflows/test-runner.yml](.github/workflows/test-runner.yml)
- [.github/workflows/tests-nightly.yml](.github/workflows/tests-nightly.yml)
- [.github/workflows/tests-pr.yml](.github/workflows/tests-pr.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [_typos.toml](_typos.toml)
- [docs/source/installation.mdx](docs/source/installation.mdx)
- [docs/source/quickstart.mdx](docs/source/quickstart.mdx)

</details>



This document covers the continuous integration and deployment (CI/CD) infrastructure for the `bitsandbytes` library, detailing the GitHub Actions workflows responsible for compiling native extensions, running multi-platform test suites, linting code quality, building documentation, and publishing packages. For information about manually building from source, see [Building from Source](#8.1). For details about the testing framework itself, see [Testing Framework](#8.3).

## Purpose and Scope

The `bitsandbytes` CI/CD pipeline automates the complete software delivery lifecycle across a heterogeneous matrix of operating systems, hardware architectures (x86_64, aarch64, arm64), and compute backends (CUDA, ROCm, XPU, CPU). 

The infrastructure is defined via GitHub Actions workflows and helper scripts across the following functional domains:
- **Build & Packaging**: Compiling shared libraries across CUDA toolsets, ROCm, oneAPI XPU, and CPU, and packaging them into Python wheels (`.github/workflows/python-package.yml`) [/.github/workflows/python-package.yml:1-419]().
- **Continuous Testing**: Executing validation suites across PRs (`.github/workflows/tests-pr.yml`) [/.github/workflows/tests-pr.yml:1-102]() and nightly schedules (`.github/workflows/tests-nightly.yml`) [/.github/workflows/tests-nightly.yml:1-113]() using modular runners (`.github/workflows/test-runner.yml`) [/.github/workflows/test-runner.yml:1-191]().
- **Code Quality & Linting**: Enforcing static analysis and formatting (`.github/workflows/lint.yml`) [/.github/workflows/lint.yml:1-19]() via pre-commit hooks (`.pre-commit-config.yaml`) [/.pre-commit-config.yaml:1-30]().
- **Documentation**: Generating and deploying documentation via Hugging Face doc-builder (`.github/workflows/build_documentation.yml` and `.github/workflows/build_pr_documentation.yml`) [/.github/workflows/build_documentation.yml:1-20](), [/.github/workflows/build_pr_documentation.yml:1-20]().

## Workflow Architecture and Code Entity Mapping

The following diagram bridges the high-level CI/CD system capabilities to their concrete implementation files and workflows within the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        PR_VAL["Pull Request Validation"]
        NIGHTLY_VAL["Nightly Regression Tests"]
        PKG_DIST["Package Compilation & Distribution"]
        LINT_CHK["Static Analysis & Formatting"]
        DOC_BLD["Documentation Generation"]
    end

    subgraph "Code Entity Space"
        TestsPR[.github/workflows/tests-pr.yml]
        TestsNightly[.github/workflows/tests-nightly.yml]
        TestRunner[.github/workflows/test-runner.yml]
        PythonPkg[.github/workflows/python-package.yml]
        LintWorkflow[.github/workflows/lint.yml]
        PreCommit[.pre-commit-config.yaml]
        DocBuild[.github/workflows/build_documentation.yml]
        DocPrBuild[.github/workflows/build_pr_documentation.yml]
    end

    PR_VAL --> TestsPR
    PR_VAL --> TestRunner
    NIGHTLY_VAL --> TestsNightly
    NIGHTLY_VAL --> TestRunner
    PKG_DIST --> PythonPkg
    LINT_CHK --> LintWorkflow
    LINT_CHK --> PreCommit
    DOC_BLD --> DocBuild
    DOC_BLD --> DocPrBuild
```

Sources: [/.github/workflows/python-package.yml:1-419](), [/.github/workflows/tests-pr.yml:1-102](), [/.github/workflows/tests-nightly.yml:1-113](), [/.github/workflows/test-runner.yml:1-191](), [/.github/workflows/lint.yml:1-19](), [/.pre-commit-config.yaml:1-30](), [/.github/workflows/build_documentation.yml:1-20](), [/.github/workflows/build_pr_documentation.yml:1-20]()

## Main Build Pipeline (`python-package.yml`)

The package build and distribution pipeline is managed by `[/.github/workflows/python-package.yml]()`. It triggers on pushes, pull requests touching build scripts or source code, and GitHub releases [/.github/workflows/python-package.yml:3-21]().

### Build Jobs and Matrix Strategy

The workflow defines discrete parallel build jobs for each compute backend:
- `build-cpu`: Compiles CPU shared libraries across `ubuntu-22.04`, `ubuntu-22.04-arm`, `windows-2025`, `windows-11-arm`, and `macos-15` [/.github/workflows/python-package.yml:31-52]().
- `build-cuda`: Compiles CUDA kernels across an extensive matrix of CUDA versions (`11.8.0`, `12.1.1`, `12.4.1`, `12.6.3`, `12.8.1`, `13.0.2`, `13.2.0`, `13.4.0`) and platforms [/.github/workflows/python-package.yml:56-102]().
- `build-xpu`: Compiles Intel XPU / oneAPI SYCL kernels (`oneapi_version`: `2025`, `2026`) on Linux and Windows [/.github/workflows/python-package.yml:103-130]().
- `build-rocm`: Compiles AMD ROCm kernels across multiple ROCm versions on Linux and Windows [/.github/workflows/python-package.yml:131-180]().
- `build-wheels`: Depends on backend build jobs, packages compiled binaries into platform wheels, and skips redundant CMake invocations using `BNB_SKIP_CMAKE=1` [/.github/workflows/python-package.yml:181-191]().

```mermaid
graph TD
    subgraph "Compilation Matrix Jobs"
        BuildCPU[build-cpu]
        BuildCUDA[build-cuda]
        BuildXPU[build-xpu]
        BuildROCm[build-rocm]
    end

    subgraph "Packaging & Publishing"
        BuildWheels[build-wheels]
        UploadArtifacts[Upload Artifacts]
        PublishPyPI[Publish to PyPI]
    end

    BuildCPU --> BuildWheels
    BuildCUDA --> BuildWheels
    BuildXPU --> BuildWheels
    BuildROCm --> BuildWheels
    BuildWheels --> UploadArtifacts
    UploadArtifacts --> PublishPyPI
```

Sources: [/.github/workflows/python-package.yml:31-191]()

## Testing Infrastructure (`tests-pr.yml`, `tests-nightly.yml`, `test-runner.yml`)

Test orchestration is split between pull request checks (`[/.github/workflows/tests-pr.yml]()`) and comprehensive nightly regression runs (`[/.github/workflows/tests-nightly.yml]()`). Both workflows delegate execution to a reusable runner template (`[/.github/workflows/test-runner.yml]()`).

### Test Runner Configuration and Execution

The `[/.github/workflows/test-runner.yml]()` workflow dynamically maps input platforms and backends to appropriate GitHub-hosted or self-hosted AWS runners, builds the required C++ components, downloads build artifacts, installs PyTorch versions, and runs pytest [/.github/workflows/test-runner.yml:38-191]().

```mermaid
graph TD
    subgraph "Test Entrypoints"
        PRTest[Tests PR Workflow<br/>.github/workflows/tests-pr.yml]
        NightlyTest[Nightly Tests Workflow<br/>.github/workflows/tests-nightly.yml]
    end

    subgraph "Runner Abstraction"
        TestRunner[Test Runner Workflow<br/>.github/workflows/test-runner.yml]
    end

    subgraph "Execution Stages"
        JobBuild[build Job<br/>Configure & Compile]
        JobTest[test Job<br/>Pytest Execution]
    end

    PRTest --> TestRunner
    NightlyTest --> TestRunner
    TestRunner --> JobBuild
    JobBuild --> JobTest
```

Sources: [/.github/workflows/tests-pr.yml:1-102](), [/.github/workflows/tests-nightly.yml:1-113](), [/.github/workflows/test-runner.yml:1-191]()

## Code Quality, Linting, and Documentation

### Static Analysis and Pre-commit Hooks

Code formatting and style rules are validated via `[/.github/workflows/lint.yml]()`, which executes `pre-commit` actions using Python 3.12 [/.github/workflows/lint.yml:1-19](). The underlying checks are defined in `[/.pre-commit-config.yaml]()`:
- **Ruff**: Linting and formatting checks (`astral-sh/ruff-pre-commit`) [/.pre-commit-config.yaml:2-8]().
- **General File Hooks**: Trailing whitespace removal, merge conflict detection, YAML syntax checks, and line ending normalization (`pre-commit/pre-commit-hooks`) [/.pre-commit-config.yaml:9-20]().
- **Typos**: Spell checking across source files (`crate-ci/typos`) [/.pre-commit-config.yaml:21-24]().
- **Clang-Format**: C++, C, and CUDA source formatting (`pre-commit/mirrors-clang-format`) [/.pre-commit-config.yaml:25-30]().

### Documentation Workflows

Documentation builds are triggered automatically using Hugging Face's `doc-builder` GitHub Actions reusable workflows:
- **Production Documentation**: `[/.github/workflows/build_documentation.yml]()` builds and publishes documentation on pushes to `main`, release branches, or doc-builder tags [/.github/workflows/build_documentation.yml:1-20]().
- **PR Documentation Preview**: `[/.github/workflows/build_pr_documentation.yml]()` generates documentation previews for open pull requests [/.github/workflows/build_pr_documentation.yml:1-20]().

Sources: [/.github/workflows/lint.yml:1-19](), [/.pre-commit-config.yaml:1-30](), [/.github/workflows/build_documentation.yml:1-20](), [/.github/workflows/build_pr_documentation.yml:1-20]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/helpers.py](tests/helpers.py)
- [tests/test_generation.py](tests/test_generation.py)
- [tests/test_linear4bit.py](tests/test_linear4bit.py)
- [tests/test_linear8bitlt.py](tests/test_linear8bitlt.py)
- [tests/test_ops.py](tests/test_ops.py)

</details>



The bitsandbytes testing framework provides comprehensive validation for all quantization operations, neural network modules, and optimizers across multiple hardware backends. This document covers the test suite structure, fixtures, device helpers, configuration, and execution patterns used throughout the codebase.

For information about building from source, see [Building from Source](#8.1). For details about the CI/CD pipeline, see [CI/CD Pipeline](#8.2).

## Test Suite Architecture

The testing framework is organized into modular test files that validate different subsystems of the quantization library, backed by shared utilities and pytest hooks.

### Test Organization Structure

```mermaid
graph TB
    subgraph "Test Categories"
        A["test_linear4bit.py"] --> AA["Linear4bit & Params4bit"]
        B["test_linear8bitlt.py"] --> BB["Linear8bitLt & Int8Params"]
        C["test_ops.py"] --> CC["torch.ops.bitsandbytes.*"]
        D["test_optim.py"] --> DD["Optimizers & Paged States"]
        E["test_generation.py"] --> EE["Transformers Integration"]
    end
    
    subgraph "Test Infrastructure"
        F["tests/helpers.py"] --> FF["get_available_devices()"]
        G["tests/conftest.py"] --> GG["pytest_runtest_call()"]
        H["pyproject.toml"] --> HH["[tool.pytest.ini_options]"]
    end
    
    A -.-> F
    B -.-> F
    C -.-> F
    D -.-> F
    E -.-> F
    
    G --> F
```
Sources: [tests/test_linear4bit.py:1-65](), [tests/test_linear8bitlt.py:27-48](), [tests/test_ops.py:12-24](), [tests/helpers.py:20-50](), [tests/conftest.py:1-45]()

### Device Testing Matrix and Code Entity Mapping

The testing framework uses dynamic device discovery to execute test matrices across hardware backends like CUDA, MPS, XPU, HPU, and CPU.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Device Discovery"] --> B["Backend Skip Logic"]
        B --> C["Operation Validation"]
    end

    subgraph "Code Entity Space"
        D["get_available_devices()"] --> E["is_supported_on_hpu()"]
        E --> F["torch.library.opcheck()"]
    end

    A === D
    B === E
    C === F
```
Sources: [tests/helpers.py:20-50](), [tests/helpers.py:105-114](), [tests/test_ops.py:9-37]()

## Testing Utilities and Helpers

### Core Testing Infrastructure

The `tests/helpers.py` module provides helper utilities for device parametrization, buffer serialization, and type formatting:

| Function | Code Reference | Purpose |
|----------|----------------|---------|
| `get_available_devices()` | `[tests/helpers.py:20-50]()` | Detects available hardware backends (`cuda`, `mps`, `xpu`, `hpu`, `cpu`) |
| `torch_save_to_buffer()` | `[tests/helpers.py:53-57]()` | Serializes PyTorch objects into memory buffers for state-dict testing |
| `torch_load_from_buffer()` | `[tests/helpers.py:60-64]()` | Deserializes PyTorch objects from memory buffers |
| `id_formatter()` | `[tests/helpers.py:83-88]()` | Formats parameter names for pytest test parametrization |
| `describe_dtype()` | `[tests/helpers.py:102-103]()` | Converts `torch.dtype` to readable shorthand strings (`fp16`, `bf16`, etc.) |
| `is_supported_on_hpu()` | `[tests/helpers.py:105-114]()` | Checks whether configuration combinations are supported on Habana HPU |

Sources: [tests/helpers.py:20-114]()

### Parameter Testing Constants

Boolean combinations are generated using helper constants to exhaustively test configuration flags such as biases, quantization statistics compression, and serialization flags:

```python
TRUE_FALSE = (True, False)
BOOLEAN_TRIPLES = list(product(TRUE_FALSE, repeat=3))
BOOLEAN_TUPLES = list(product(TRUE_FALSE, repeat=2))
```
Sources: [tests/helpers.py:15-17]()

## Pytest Configuration and Test Lifecycle

### Pytest Configuration (`pyproject.toml`)

The test suite configuration is defined under `[tool.pytest.ini_options]` in `pyproject.toml`:

- **Default Addopts**: `-rP -m 'not slow and not benchmark and not deprecated'` [pyproject.toml:91]()
- **Log Settings**: CLI logging enabled at `INFO` level [pyproject.toml:96-97]()
- **Custom Markers**: `benchmark`, `deprecated`, and `slow` markers for filtering test subsets [pyproject.toml:99-103]()

Sources: [pyproject.toml:90-104]()

### Test Hooks and Fixtures (`conftest.py`)

The `tests/conftest.py` module implements custom pytest hooks to manage random seeding, exception handling for missing hardware drivers, and automatic cache clearing during teardown:

- `_set_seed()`: Resets random seeds across `torch`, `torch.cuda`, `torch.mps`, `numpy`, and `random` [tests/conftest.py:9-14]()
- `pytest_runtest_call(item)`: Wraps test execution to gracefully skip tests if CUDA drivers or compiled capabilities are missing [tests/conftest.py:17-30]()
- `pytest_runtest_teardown(item, nextitem)`: Invokes garbage collection and clears accelerator caches every 50 tests or at session end [tests/conftest.py:35-45]()
- `requires_cuda()`: Session-level fixture that skips tests if CUDA is unavailable [tests/conftest.py:47-52]()

Sources: [tests/conftest.py:1-52]()

## Subsystem Test Implementation Details

### Neural Network Module Tests (`test_linear4bit.py`, `test_linear8bitlt.py`)

Layer tests validate serialization roundtrips, state dict persistence, memory footprint reductions, and forward/backward passes across devices:

- **4-bit Linear Serialization (`test_linear_serialization`)**: Tests `bnb.nn.Linear4bit` and `bnb.nn.Params4bit` serialization, quantization storage types (`uint8`, `float16`, `bfloat16`, `float32`), and compression ratios [tests/test_linear4bit.py:32-193]()
- **8-bit Linear Operations (`test_linear_no_igemmlt`)**: Validates custom `Linear8bitLt` execution against reference implementations [tests/test_linear8bitlt.py:27-67]()
- **8-bit Serialization and Device Loading (`test_linear_serialization`)**: Tests loading quantized states before and after `.to(device)` transfers [tests/test_linear8bitlt.py:77-173]()

Sources: [tests/test_linear4bit.py:32-193](), [tests/test_linear8bitlt.py:27-173]()

### Low-Level Operation Tests (`test_ops.py`)

Low-level custom operations are tested and validated for shape compliance, dtype correctness, and PyTorch dispatcher integration using `torch.library.opcheck`:

- `TestLLMInt8Ops`: Validates `torch.ops.bitsandbytes.int8_linear_matmul`, `int8_vectorwise_quant`, `int8_mm_dequant`, and `int8_scaled_mm` [tests/test_ops.py:12-94]()
- `TestInt8BlockwiseQuantOps`: Validates `quantize_blockwise` and `dequantize_blockwise` across block sizes and dtypes [tests/test_ops.py:96-135]()
- `Test4bitBlockwiseQuantOps`: Validates 4-bit blockwise quantization and dequantization routines [tests/test_ops.py:137-153]()

Sources: [tests/test_ops.py:12-153]()

## Running Tests

To run the test suite locally, use `pytest` after installing development and test dependencies:

```bash
# Run standard test suite (excluding slow and benchmark tests)
pytest

# Run tests on a specific hardware backend
BNB_TEST_DEVICE=cuda pytest tests/test_ops.py

# Run including slow tests (e.g., model generation evaluations)
pytest -m "slow or not slow"
```

Sources: [pyproject.toml:91](), [tests/helpers.py:22-25]()

---

# Page: Diagnostics and Debugging

# Diagnostics and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/__main__.py](bitsandbytes/__main__.py)
- [bitsandbytes/cuda_specs.py](bitsandbytes/cuda_specs.py)
- [bitsandbytes/diagnostics/cuda.py](bitsandbytes/diagnostics/cuda.py)
- [bitsandbytes/diagnostics/main.py](bitsandbytes/diagnostics/main.py)
- [bitsandbytes/utils.py](bitsandbytes/utils.py)
- [docs/source/errors.mdx](docs/source/errors.mdx)

</details>



This page details the diagnostic command-line interface (`python -m bitsandbytes`) [bitsandbytes/__main__.py:1-4](), environment detection systems [bitsandbytes/diagnostics/main.py:50-68](), hardware specification checks [bitsandbytes/cuda_specs.py:12-21](), and troubleshooting strategies for common runtime errors and library loading failures [docs/source/errors.mdx:1-47]().

---

## 1. Diagnostic Command-Line Interface

The bitsandbytes diagnostic suite is executed directly via Python:

```bash
python -m bitsandbytes
```

The execution flow starts at `bitsandbytes/__main__.py` [bitsandbytes/__main__.py:1-4](), which imports and invokes `main()` from `bitsandbytes.diagnostics.main` [bitsandbytes/diagnostics/main.py:70-134](). 

### Diagnostic Execution Flow

```mermaid
flowchart TD
    CLI[""python -m bitsandbytes""] --> MainModule[""bitsandbytes/__main__.py""]
    MainModule --> DiagMain[""bitsandbytes.diagnostics.main.main()""]
    DiagMain --> ShowEnv[""bitsandbytes.diagnostics.main.show_environment()""]
    DiagMain --> GetSpecs[""bitsandbytes.cuda_specs.get_cuda_specs()""]
    DiagMain --> PrintDiag[""bitsandbytes.diagnostics.cuda.print_diagnostics()""]
    DiagMain --> Sanity[""bitsandbytes.diagnostics.main.sanity_check()""]
    
    GetSpecs --> SpecsObj[""CUDASpecs""]
    PrintDiag --> LibPath[""bitsandbytes.cextension.get_cuda_bnb_library_path()""]
    Sanity --> AdamOpt[""bitsandbytes.optim.Adam""]
```

Sources: [bitsandbytes/__main__.py:1-4](), [bitsandbytes/diagnostics/main.py:70-134](), [bitsandbytes/cuda_specs.py:55-79]()

---

## 2. Hardware Specification and Environment Detection

The diagnostic tool evaluates system parameters, package versions, and hardware capabilities to ensure compatibility before loading compiled native extensions.

### Environment and Package Diagnostics

The `show_environment()` function [bitsandbytes/diagnostics/main.py:50-68]() checks platform details, Python versions, PyTorch backends (`cuda`, `hip`, `xpu`), and related ecosystem packages:

```python
_RELATED_PACKAGES = [
    "accelerate",
    "diffusers",
    "numpy",
    "pip",
    "peft",
    "safetensors",
    "transformers",
    "triton",
    "trl",
]
```

Package versions are resolved via `get_package_version()` using `importlib.metadata` [bitsandbytes/diagnostics/main.py:42-47]().

### CUDA and HIP Specifications

Hardware capabilities are encapsulated by the `CUDASpecs` dataclass [bitsandbytes/cuda_specs.py:12-21]():

```mermaid
flowchart TD
    CUDAAvail[""torch.cuda.is_available()""] -->|True| GetCap[""bitsandbytes.cuda_specs.get_compute_capabilities()""]
    GetCap --> VersionTuple[""bitsandbytes.cuda_specs.get_cuda_version_tuple()""]
    VersionTuple --> VersionStr[""bitsandbytes.cuda_specs.get_cuda_version_string()""]
    VersionStr --> Specs[""CUDASpecs(highest_compute_capability, cuda_version_string, cuda_version_tuple)""]
    Specs --> HasImma[""CUDASpecs.has_imma""]
```

Sources: [bitsandbytes/diagnostics/main.py:14-68](), [bitsandbytes/cuda_specs.py:11-21](), [bitsandbytes/cuda_specs.py:55-79]()

---

## 3. Runtime Library Discovery and Sanity Checking

When executing diagnostics, `bitsandbytes.diagnostics.cuda.print_diagnostics()` inspects environment variables (`CONDA_PREFIX`, `LD_LIBRARY_PATH`) [bitsandbytes/diagnostics/cuda.py:12-13] via `find_cudart_libraries()` [bitsandbytes/diagnostics/cuda.py:89-112]() to locate runtime shared libraries (`libcudart*.so*`, `cudart64*.dll`, `libamdhip64.so*`) [bitsandbytes/diagnostics/cuda.py:34-45]().

### Sanity Check Verification

The `sanity_check()` function verifies that the loaded extension is fully functional by executing a minimal parameter update step using `bitsandbytes.optim.Adam` on a CUDA tensor [bitsandbytes/diagnostics/main.py:27-41]():

```python
def sanity_check():
    from bitsandbytes.optim import Adam

    p = torch.nn.Parameter(torch.rand(10, 10).cuda())
    a = torch.rand(10, 10).cuda()
    p1 = p.data.sum().item()
    adam = Adam([p])
    out = a * p
    loss = out.sum()
    loss.backward()
    adam.step()
    p2 = p.data.sum().item()
    assert p1 != p2
```

Sources: [bitsandbytes/diagnostics/cuda.py:34-112](), [bitsandbytes/diagnostics/main.py:27-41]()

---

## 4. Troubleshooting Common Issues

### No Kernel Image Available / `fatbinwrap` Errors
These errors occur when there is a version mismatch between the loaded CUDA runtime libraries (`cudart`) and the compiled C++ extension [docs/source/errors.mdx:3-23](). 
- **Check Paths:** Inspect `$PATH`, `$LD_LIBRARY_PATH`, and `$CUDA_HOME` for conflicting CUDA versions (e.g., mixed Anaconda environments) [docs/source/errors.mdx:7-10]().
- **Conda Verification:** Ensure `$CONDA_PREFIX/lib` contains the correct runtime libraries and that `$LD_LIBRARY_PATH` points to them [docs/source/errors.mdx:13-18]().

### Library Version Mismatch and Overrides
The native shared library filename encodes the compiled version (e.g., `libbitsandbytes_cuda{major}{minor}` or `libbitsandbytes_rocm{major}{minor}`) [docs/source/errors.mdx:24-32](). If an exact match is missing, bitsandbytes falls back to the closest pre-compiled version [docs/source/errors.mdx:33-35](). 

To force loading a specific pre-compiled version or bypass automatic detection failures, set the corresponding environment override variable before execution [docs/source/errors.mdx:39-47]():
- `BNB_CUDA_VERSION` (e.g., `export BNB_CUDA_VERSION=128` for CUDA 12.8) [docs/source/errors.mdx:41-42]()
- `BNB_ROCM_VERSION` (e.g., `export BNB_ROCM_VERSION=72` for ROCm 7.2) [docs/source/errors.mdx:42]()

Sources: [bitsandbytes/diagnostics/cuda.py:142-152](), [docs/source/errors.mdx:1-47]()

---

## 5. Debugging Utilities: Outlier Tracking

For advanced debugging of quantization outliers in linear modules, bitsandbytes provides the `OutlierTracer` singleton and `outlier_hook` in `bitsandbytes/utils.py` [bitsandbytes/utils.py:11-84](). 

```mermaid
flowchart TD
    TracerInit[""OutlierTracer.initialize(model)""] --> RegisterHooks[""Linear modules register forward_pre_hook(outlier_hook)""]
    RegisterHooks --> HookExec[""outlier_hook(module, input)""]
    HookExec --> TracerGet[""OutlierTracer.get_instance()""]
    TracerGet --> OutlierDims[""find_outlier_dims(weight)""]
```

Sources: [bitsandbytes/utils.py:11-84]()

---

# Page: Agent Guides and Maintainer Tooling

# Agent Guides and Maintainer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/api_surface.md](agents/api_surface.md)
- [agents/architecture_guide.md](agents/architecture_guide.md)
- [agents/code_standards.md](agents/code_standards.md)
- [agents/dispatch_guide.md](agents/dispatch_guide.md)
- [agents/downstream_integrations.md](agents/downstream_integrations.md)
- [agents/fetch_issues.py](agents/fetch_issues.py)
- [agents/github_tools_guide.md](agents/github_tools_guide.md)
- [agents/issue_maintenance_guide.md](agents/issue_maintenance_guide.md)
- [agents/issue_patterns.md](agents/issue_patterns.md)
- [agents/issue_triage_workflow.md](agents/issue_triage_workflow.md)
- [agents/linting_guide.md](agents/linting_guide.md)
- [agents/pr_review_guide.md](agents/pr_review_guide.md)
- [agents/query_issues.py](agents/query_issues.py)
- [agents/security_guide.md](agents/security_guide.md)
- [scripts/stale.py](scripts/stale.py)

</details>



## Purpose and Scope

This page documents the `agents/` directory of maintainer and LLM-agent tooling within `bitsandbytes`. It covers the automated issue fetching pipeline, the local query and search utility, common issue patterns used during triage, the interactive human-agent triage workflow, and the autonomous dispatch mechanism that generates structured prompt files for worker agents.

Sources: `agents/dispatch_guide.md:1-138`, `agents/fetch_issues.py:1-81`, `agents/query_issues.py:1-38`

---

## 1. The `agents/` Infrastructure and Architecture

The `agents/` directory provides a specialized operational subsystem designed to handle GitHub issue volume, triage stale reports, detect duplicate failure modes, and orchestrate autonomous coding agents for bug fixing and pull request reviews. 

The architecture bridges natural language bug reports and GitHub API primitives with structured JSON storage and CLI query interfaces.

```mermaid
graph TD
    subgraph "GitHub API"
      GH[("GitHub GraphQL API")]
    end

    subgraph "Data Acquisition"
      FI["agents/fetch_issues.py"]
      JSON[("agents/bitsandbytes_issues.json")]
    end

    subgraph "Query and Triage Layer"
      QI["agents/query_issues.py"]
      IP["agents/issue_patterns.md"]
      IM["agents/issue_maintenance_guide.md"]
    end

    subgraph "Agent Orchestration"
      DG["agents/dispatch_guide.md"]
      TMP["/tmp/bnb-agents/issue-<NUMBER>.md"]
    end

    GH -->|gh api graphql| FI
    FI --> JSON
    JSON --> QI
    QI -->|List/Search/Related| IM
    IP -->|Pattern Matching| IM
    QI -->|Deep Dive| DG
    DG --> TMP
```
*Diagram 1: Natural Language Space to Code Entity Space bridging GitHub issues to local triage scripts and dispatch generators.*

Sources: `agents/dispatch_guide.md:1-138`, `agents/fetch_issues.py:1-66`, `agents/query_issues.py:1-38`, `agents/issue_patterns.md:1-75`

---

## 2. Issue Data Pipeline (`fetch_issues.py` and `query_issues.py`)

To prevent GitHub API rate limits and enable rapid local querying by agents, issue tracking data is synchronized via a GraphQL extraction script and queried through a dedicated CLI tool.

### Data Fetching Implementation

`agents/fetch_issues.py` executes a paginated GraphQL query against the repository (`bitsandbytes-foundation/bitsandbytes`), retrieving issues, assignees, labels, milestone data, reaction groups, comments, and timeline events (`CROSS_REFERENCED_EVENT`, `LABELED_EVENT`, `CLOSED_EVENT`).

- **GraphQL Execution**: `gh_graphql(query: str, variables: dict)` executes queries via the GitHub CLI (`gh api graphql --input -`) with exponential backoff handling (`agents/fetch_issues.py:69-81`).
- **Data Transformation**: Raw GraphQL nodes are flattened and stripped into clean JSON dictionaries via `transform_issue(raw: dict)` (`agents/fetch_issues.py:122-158`).

### Query and Search Interface

`agents/query_issues.py` loads the local dataset (`agents/bitsandbytes_issues.json`) and provides subcommands optimized for agent consumption:
- `list`: Summarizes open or closed issues in a compact one-line format with labels, comment counts, and reactions (`agents/query_issues.py:171-199`).
- `search`: Performs keyword matching across titles and bodies, ignoring domain-specific stopwords (`agents/query_issues.py:42-159`).
- `related`: Analyzes keyword and error-signature overlaps to locate duplicate or related reports (`agents/query_issues.py:15-18`).
- `show`: Dumps full bodies, comment histories, and timeline cross-references for specific issue numbers (`agents/query_issues.py:201-234`).

Sources: `agents/fetch_issues.py:12-158`, `agents/query_issues.py:33-234`

---

## 3. Issue Triage and Maintenance Framework

Issue maintenance relies on strict patterns cataloged in `agents/issue_patterns.md` and executed via the workflow defined in `agents/issue_maintenance_guide.md` and `agents/issue_triage_workflow.md`.

### Recurring Issue Patterns

The maintenance guide categorizes high-volume issue clusters:
1. **Legacy `cuda_setup/main.py` (Versions 0.41.x–0.42.x)**: Fragile CUDA detection modules that failed in containerized or multi-GPU environments, replaced in v0.43.0 by `cextension.py` (`agents/issue_patterns.md:9-25`).
2. **Windows Pre-support**: Reports prior to official Windows support in v0.43.0 referencing Linux `.so` files or unofficial forks (`agents/issue_patterns.md:26-36`).
3. **C Library Load Failures**: Downstream `NameError` exceptions (e.g., `str2optimizer32bit`) or `AttributeError` on `NoneType` resulting from underlying native library loading failures (`agents/issue_patterns.md:48-58`).
4. **Third-Party App Issues**: Environment misconfigurations in wrappers like Automatic1111, ComfyUI, or older PEFT/Transformers integrations (`agents/issue_patterns.md:70-75`).

### Human-Agent Collaboration Workflow

```mermaid
graph TD
    subgraph "Data Sync"
      A["python3 agents/fetch_issues.py"] --> B["agents/bitsandbytes_issues.json"]
    end

    subgraph "Agent Analysis Phase"
      B --> C["python3 agents/query_issues.py list"]
      C --> D["Group Issues by Pattern in issue_patterns.md"]
    end

    subgraph "Human Review Phase"
      D --> E{"Human Maintainer Review"}
      E -->|Approve Close| F["gh issue close <NUM> --comment"]
      E -->|Real Bug| G["agents/dispatch_guide.md"]
      E -->|Reject/Override| H["Keep Open / Modify"]
    end
```
*Diagram 2: Collaborative Issue Triage Data Flow between LLM agents and human maintainers.*

Sources: `agents/issue_patterns.md:1-75`, `agents/issue_maintenance_guide.md:1-121`, `agents/issue_triage_workflow.md:1-168`

---

## 4. Autonomous Dispatch and Worker Prompts

When an issue is identified as an actionable bug rather than a closeable duplicate or environment error, the dispatcher transitions the task to an autonomous worker agent using `agents/dispatch_guide.md`.

### Dispatch Procedure
1. **Freshness Check**: Refreshes local issue cache using `python3 agents/fetch_issues.py` (`agents/dispatch_guide.md:7-11`).
2. **PR Conflict Audit**: Queries open pull requests to ensure no existing contributor PR already addresses the issue (`agents/dispatch_guide.md:15-34`).
3. **Candidate Selection**: Filters issues for reproducible tracebacks, clear code pointers, and bounded scope (`agents/dispatch_guide.md:36-63`).
4. **Prompt Generation**: Writes a self-contained markdown file to `/tmp/bnb-agents/issue-<NUMBER>.md` containing raw tracebacks, issue discussions, and architectural analysis (`agents/dispatch_guide.md:100-138`).

Sources: `agents/dispatch_guide.md:1-138`

---

# Page: Benchmarking and Examples

# Benchmarking and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarking/README.md](benchmarking/README.md)
- [benchmarking/inference_benchmark.py](benchmarking/inference_benchmark.py)
- [benchmarking/int8/training_benchmark.py](benchmarking/int8/training_benchmark.py)
- [benchmarking/matmul_benchmark.py](benchmarking/matmul_benchmark.py)
- [benchmarking/optimizer_benchmark.py](benchmarking/optimizer_benchmark.py)
- [benchmarking/xpu/inference_benchmark.py](benchmarking/xpu/inference_benchmark.py)
- [examples/compile_inference.py](examples/compile_inference.py)
- [examples/cpu/cpu_training.py](examples/cpu/cpu_training.py)
- [examples/int8_inference_huggingface.py](examples/int8_inference_huggingface.py)

</details>



## Purpose and Scope
This page details the benchmarking utilities and usage examples provided in the `bitsandbytes` repository under `benchmarking/` and `examples/`. It covers inference benchmarking via `optimum-benchmark`, low-level matrix multiplication and optimizer benchmarking, hardware-specific XPU benchmarks, end-to-end CPU training scripts with 8-bit/32-bit optimizers, Hugging Face int8 inference integrations, and `torch.compile` compatibility.

---

## 1. Benchmarking Framework and Scripts

The `bitsandbytes` benchmarking suite measures throughput, latency, and memory consumption across quantization formats (`fp16`, `bf16`, `nf4`, `nf4-dq`, `int8`, `int8-decomp`) and hardware targets.

### 1.1 Inference Benchmarking (`inference_benchmark.py`)
End-to-end inference benchmarking uses the Hugging Face `optimum-benchmark` library [benchmarking/README.md:4](). The script `benchmarking/inference_benchmark.py` defines configuration maps for various weights and quantization schemes (`WEIGHTS_CONFIGS`) and launches isolated benchmark processes using `optimum_benchmark.Benchmark` [benchmarking/inference_benchmark.py:41-163]().

```mermaid
graph TD
    A["parse_args()"] --> B["WEIGHTS_CONFIGS"]
    B --> C["ProcessConfig"]
    B --> D["InferenceConfig"]
    B --> E["PyTorchConfig"]
    C --> F["Benchmark.launch(benchmark_config)"]
    D --> F
    E --> F
    F --> G["Benchmark Report JSON"]

    sub5["Sources: benchmarking/inference_benchmark.py:32-164"]
    style sub5 fill:none,stroke:none
```
Sources: [benchmarking/inference_benchmark.py:32-164]()

The `WEIGHTS_CONFIGS` dictionary defines settings for fp16, bf16, nf4, nf4 with double quantization (`nf4-dq`), int8 (`llm_int8_threshold: 0.0`), and int8 with decomposition (`llm_int8_threshold: 6.0`) [benchmarking/inference_benchmark.py:41-80]().

### 1.2 Matrix Multiplication Benchmarking (`matmul_benchmark.py`)
Extracted from functional unit tests, `benchmarking/matmul_benchmark.py` evaluates raw kernel execution times for PyTorch `torch.matmul` against `bitsandbytes` primitives such as `bitsandbytes.matmul_4bit`, `bitsandbytes.matmul`, and vectorwise int8 matrix multiplication (`bitsandbytes.functional.int8_linear_matmul`) [benchmarking/matmul_benchmark.py:1-131]().

```mermaid
graph TD
    A["test_bench_matmul(batch,seq,model,hidden)"] --> B["F.quantize_nf4(B)"]
    A --> C["bnb.nn.Linear8bitLt"]
    A --> D["torch.matmul(A, B.t())"]
    A --> E["bnb.matmul_4bit(A, B_nf4.t(), quant_state)"]
    A --> F["F.int8_vectorwise_quant(A)"]
    F --> G["F.int8_linear_matmul(CA, CB)"]

    sub1["Sources: benchmarking/matmul_benchmark.py:30-130"]
    style sub1 fill:none,stroke:none
```
Sources: [benchmarking/matmul_benchmark.py:30-130]()

### 1.3 Optimizer Benchmarking (`optimizer_benchmark.py`)
`benchmarking/optimizer_benchmark.py` benchmarks memory and step execution latency for paged optimizers (`bitsandbytes.optim.PagedAdamW`) relative to standard PyTorch optimizers (`torch.optim.AdamW`) [benchmarking/optimizer_benchmark.py:15-56](). It initializes a sequential network of linear layers, allocates large memory tensors to simulate memory pressure, and tracks execution times over training steps [benchmarking/optimizer_benchmark.py:23-56]().

Sources: [benchmarking/optimizer_benchmark.py:15-56]()

---

## 2. Hardware-Specific Benchmarks: XPU

Intel XPU acceleration is supported via scripts under `benchmarking/xpu/`. 

### 2.1 XPU Inference Benchmark (`benchmarking/xpu/inference_benchmark.py`)
The XPU inference benchmark measures token generation latencies and percentiles on Intel hardware using custom stream timers (`Streamer`) [benchmarking/xpu/inference_benchmark.py:51-80](). It loads Hugging Face causal language models, applies chat templates, and records token-by-token generation latencies [benchmarking/xpu/inference_benchmark.py:34-130]().

```mermaid
graph TD
    A["parse_arguments()"] --> B["AutoTokenizer.from_pretrained()"]
    A --> C["AutoModelForCausalLM.from_pretrained()"]
    B --> D["get_inputs(tokenizer)"]
    D --> E["model.to(device)"]
    C --> E
    E --> F["model.generate(...)"]
    F --> G["Streamer.put()"]
    G --> H["Streamer.print_report()"]

    sub2["Sources: benchmarking/xpu/inference_benchmark.py:82-130"]
    style sub2 fill:none,stroke:none
```
Sources: [benchmarking/xpu/inference_benchmark.py:82-130]()

Sources: [benchmarking/xpu/inference_benchmark.py:1-130]()

---

## 3. Usage Demos and Examples (`examples/`)

The `examples/` directory contains complete end-to-end usage demonstrations for CPU training, Hugging Face int8 inference, and `torch.compile`.

### 3.1 Int8 Inference with Hugging Face (`examples/int8_inference_huggingface.py`)
This demo illustrates loading a Llama model in 8-bit mode using `transformers` with `load_in_8bit=True` and automated device mapping across available GPUs [examples/int8_inference_huggingface.py:1-16]().

```python
model = LlamaForCausalLM.from_pretrained(
    model_name, 
    device_map="auto", 
    load_in_8bit=True, 
    max_memory=max_memory
)
```
[examples/int8_inference_huggingface.py:16]()

Sources: [examples/int8_inference_huggingface.py:1-19]()

### 3.2 CPU Finetuning and Optimizers (`examples/cpu/cpu_training.py`)
`examples/cpu/cpu_training.py` demonstrates CPU-based training using `bitsandbytes` optimizers (`AdamW`, `AdamW8bit`, `Lion`, `SGD`, etc.) on causal models (`JackFram/llama-68m`) and datasets (`yahma/alpaca-cleaned`) [examples/cpu/cpu_training.py:1-50]().

```mermaid
graph TD
    A["get_args()"] --> B["prepare_data(tokenizer, dataset)"]
    A --> C["create_optimizer(model, name, lr)"]
    B --> D["train_loop(model, optimizer, dataloader)"]
    C --> D
    D --> E["optimizer.step()"]
    D --> F["optimizer.zero_grad()"]

    sub3["Sources: examples/cpu/cpu_training.py:25-145"]
    style sub3 fill:none,stroke:none
```
Sources: [examples/cpu/cpu_training.py:25-145]()

The `create_optimizer` factory maps string arguments to `bitsandbytes.optim` classes, supporting 32-bit, 8-bit, and paged variants on CPU or GPU devices [examples/cpu/cpu_training.py:91-111]().

Sources: [examples/cpu/cpu_training.py:1-197]()

### 3.3 `torch.compile` Integration (`examples/compile_inference.py`)
`examples/compile_inference.py` demonstrates torch dynamo and `torch.compile` integration with bitsandbytes quantized models [examples/compile_inference.py:1-32]().

```python
quantization_config = BitsAndBytesConfig(load_in_8bit=True)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    quantization_config=quantization_config,
    device_map="auto",
    torch_dtype=torch.bfloat16,
)
model = torch.compile(model)
```
[examples/compile_inference.py:9-29]()

Sources: [examples/compile_inference.py:1-32]()

---

## 4. Performance Characteristics & Results

Summary insights derived from benchmarking reports (`benchmarking/README.md`) indicate significant speedups in recent versions:
* **LLM.int8()**: On Turing, Ampere, and Ada architectures, per-token throughput improves by 60–85% while latency drops by 40–45% [benchmarking/README.md:13](). On H100 hardware running large models (e.g., Llama 3.1 70B), LLM.int8() outperforms NF4 at batch sizes $\ge 8$ [benchmarking/README.md:14]().
* **NF4/FP4**: Batch size 1 inference shows a 10–25% throughput increase and 10–20% latency reduction on consumer NVIDIA GPUs [benchmarking/README.md:17]().

Sources: [benchmarking/README.md:1-88]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bitsandbytes/functional.py](bitsandbytes/functional.py)
- [bitsandbytes/nn/__init__.py](bitsandbytes/nn/__init__.py)
- [bitsandbytes/nn/modules.py](bitsandbytes/nn/modules.py)
- [bitsandbytes/optim/ademamix.py](bitsandbytes/optim/ademamix.py)
- [bitsandbytes/optim/optimizer.py](bitsandbytes/optim/optimizer.py)
- [csrc/kernels.cu](csrc/kernels.cu)
- [csrc/ops.cu](csrc/ops.cu)
- [docs/source/_toctree.yml](docs/source/_toctree.yml)
- [docs/source/explanations/optimizers.mdx](docs/source/explanations/optimizers.mdx)
- [docs/source/explanations/resources.mdx](docs/source/explanations/resources.mdx)
- [docs/source/index.mdx](docs/source/index.mdx)
- [docs/source/integrations.mdx](docs/source/integrations.mdx)
- [docs/source/optimizers.mdx](docs/source/optimizers.mdx)
- [tests/test_functional.py](tests/test_functional.py)
- [tests/test_modules.py](tests/test_modules.py)
- [tests/test_optim.py](tests/test_optim.py)

</details>



## Purpose and Scope

This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts utilized across the `bitsandbytes` library. It bridges high-level deep learning terminology (such as 4-bit quantization, outlier handling, and paged memory) with their concrete implementations, classes, functions, and C++/CUDA kernel entry points in the codebase.

---

## Core Quantization Concepts and Data Types

### 4-bit NormalFloat (NF4)
A information-theoretically optimal 4-bit quantile quantization datatype for normally distributed weights (common in large language model weights). NF4 divides the standard normal distribution into 16 bins with equal probability mass, eliminating sign/exponent/mantissa decomposition in favor of an explicit lookup table (`nf4_dequantization_lut`).
- **Implementation**: Defined via `create_normal_map` in `bitsandbytes/functional.py:169-191` and dequantized in CUDA kernels via `dDequantizeNF4` in `csrc/kernels.cu:108-153` (`csrc/kernels.cu`).
- **Sources**: `bitsandbytes/functional.py:169-191` [bitsandbytes/functional.py](), `csrc/kernels.cu:26-43` [csrc/kernels.cu]()

### 4-bit Float (FP4)
A 4-bit floating-point data representation with a specific bias (bias of 3) and custom subnormal configuration used for lightweight weight compression.
- **Implementation**: Implemented via lookup tables and tree search in `csrc/kernels.cu:15-24` and `csrc/kernels.cu:64-106`.
- **Sources**: `csrc/kernels.cu:15-106` [csrc/kernels.cu]()

### absmax (Absolute Maximum)
The maximum absolute value in a tensor or quantization block, used as a scaling factor to normalize weights into the range $[-1.0, 1.0]$ before quantization, and inversely scaled during dequantization.
- **Implementation**: Computed and passed across C++ blockwise quantization kernels in `csrc/ops.cu:43-81`.
- **Sources**: `csrc/ops.cu:43-81` [csrc/ops.cu]()

### QuantState
A metadata container class that encapsulates all parameters necessary to dequantize a tensor, including shape, dtype, block size, quantization type (`qtype`), absolute maximum scaling factors (`absmax`), and nested quantization state (`nested`).
- **Implementation**: Managed and serialized/deserialized in `bitsandbytes/functional.py` and instantiated during blockwise quantization `tests/test_functional.py:131-134`.
- **Sources**: `bitsandbytes/functional.py:130-135` [bitsandbytes/functional.py](), `tests/test_functional.py:131-134` [tests/test_functional.py]()

### Blockwise and Double Quantization
**Blockwise quantization** divides a large weight tensor into smaller blocks (e.g., block size 256 or 64) and computes an independent `absmax` scaling factor per block to minimize quantization error. **Double quantization** (nested quantization) further quantizes these `absmax` scaling factors themselves into 8-bit integers with a secondary blockwise quantization scale to save additional memory.
- **Implementation**: Blockwise quantization and dequantization functions are implemented in `csrc/ops.cu:43-100`.
- **Sources**: `csrc/ops.cu:43-100` [csrc/ops.cu](), `tests/test_functional.py:113-145` [tests/test_functional.py]()

### quant_storage
A parameter attribute used in modules (such as `Params4bit`) that specifies the underlying PyTorch storage dtype (e.g., `torch.uint8`) used to store compressed 4-bit weights inside the PyTorch parameter buffer.
- **Sources**: `bitsandbytes/nn/modules.py` [bitsandbytes/nn/modules.py]()

---

## Algorithmic Methodologies and Architectures

### QLoRA (Quantized Low-Rank Adaptation)
An efficient fine-tuning method that freezes a pre-trained language model in 4-bit (NF4) precision and attaches small, trainable low-rank adaptation matrices (`LoraModel`). It leverages `Linear4bit`, `Params4bit`, and double quantization to drastically reduce VRAM requirements.
- **Implementation**: High-level integration and preparation workflows are documented in `docs/source/integrations.mdx:43-79`.
- **Sources**: `docs/source/integrations.mdx:43-79` [docs/source/integrations.mdx]()

### LLM.int8()
An 8-bit matrix multiplication procedure designed for large language model inference and training without degradation. It uses mixed-precision decomposition: most matrix multiplications are performed in vector-wise 8-bit integers, while emergent high-magnitude features (**outliers**) are isolated and computed in 16-bit floating point precision.
- **Implementation**: Implemented via `Linear8bitLt` modules in `bitsandbytes/nn/modules.py` and tested in `tests/test_modules.py:65-77`.
- **Sources**: `bitsandbytes/nn/modules.py` [bitsandbytes/nn/modules.py](), `tests/test_modules.py:65-77` [tests/test_modules.py]()

### Outlier Threshold
The magnitude cutoff (e.g., $3.0$ or $6.0$ standard deviations) above which hidden-state feature activations are classified as outliers during `LLM.int8()` mixed-precision matrix multiplication. Features exceeding this threshold are extracted and processed in 16-bit precision.
- **Implementation**: Configured via the `threshold` parameter in `Linear8bitLt` (`tests/test_modules.py:25-45`).
- **Sources**: `tests/test_modules.py:25-45` [tests/test_modules.py]()

---

## Optimization and Memory Management

### Paged Optimizers
Optimizers (such as `PagedAdamW`, `PagedLion`, `PagedAdEMAMix`) that utilize CUDA Unified Memory (or managed memory) to automatically page out optimizer states to CPU RAM during peak memory pressure (e.g., during large activation memory allocations) and page them back to GPU VRAM when needed.
- **Implementation**: Managed globally via `GlobalPageManager` in `bitsandbytes/functional.py:25-48` and paged buffer allocation functions like `get_paged` (`bitsandbytes/functional.py:91-99`).
- **Sources**: `bitsandbytes/functional.py:25-99` [bitsandbytes/functional.py](), `tests/test_optim.py:38-49` [tests/test_optim.py]()

### GlobalOptimManager
A singleton manager that tracks parameter configurations and allows granular per-parameter optimizer overrides (e.g., forcing specific layers to use 32-bit states while others use 8-bit states, or registering module overrides).
- **Implementation**: Defined as `GlobalOptimManager` in `bitsandbytes/optim/optimizer.py:26-116`.
- **Sources**: `bitsandbytes/optim/optimizer.py:26-116` [bitsandbytes/optim/optimizer.py]()

---

## Hardware Backends and Low-Level Kernels

### igemmlt / gemv_4bit
Specialized low-level CUDA assembly/matrix multiplication routines optimized for integer matrix multiplication (`igemm`) and 4-bit general matrix-vector/matrix-matrix operations (`gemv_4bit`).
- **Sources**: `csrc/ops.cu` [bitsandbytes/ops.cu]()

### Compute Capability
The version number of an NVIDIA GPU's architecture (e.g., `sm_75` for Turing, `sm_80` for Ampere, `sm_89` for Ada Lovelace, `sm_90` for Hopper) that dictates which CUDA instruction sets, tile sizes, and hardware features can be dispatched by `bitsandbytes`.

### Multi-Backend Abstractions (HIP/ROCm, XPU, HPU, MPS)
Compute platform abstractions that enable `bitsandbytes` to run beyond CUDA. **HIP/ROCm** targets AMD GPUs, **XPU** targets Intel architectures, **HPU** targets Habana Gaudi accelerators, **MPS** targets Apple Silicon, and **CPU** provides fallback vector implementations.
- **Sources**: `csrc/ops.cu:13-37` [csrc/ops.cu](), `tests/test_functional.py:116-126` [tests/test_functional.py]()

---

## Conceptual Mapping Diagrams

### Quantization Concepts to Code Entities
The following diagram maps high-level quantization terms and configurations to their respective code structures and functions in `bitsandbytes`:

```mermaid
graph TD
    A["NF4 Quantization"] -->|calls| B["dQuantizeNF4 / csrc/kernels.cu"]
    C["Blockwise Quantization"] -->|invokes| D["quantizeBlockwise / csrc/ops.cu"]
    E["QuantState Metadata"] -->|encapsulates| F["QuantState / bitsandbytes/functional.py"]
    G["Double Quantization"] -->|stores| H["absmax / csrc/ops.cu"]
    
    B -.->|lookup table| I["nf4_dequantization_lut"]
    D -.->|grid configuration| J["kQuantizeBlockwise"]
```
*Sources: `bitsandbytes/functional.py:169-191` [bitsandbytes/functional.py](), `csrc/kernels.cu:26-43` [csrc/kernels.cu](), `csrc/ops.cu:43-81` [csrc/ops.cu]()*

### Optimization and Paged Memory to Code Entities
The following diagram connects memory-efficient training concepts to their corresponding Python and C++ classes:

```mermaid
graph TD
    A["Paged Optimizers"] -->|uses| B["GlobalPageManager / bitsandbytes/functional.py"]
    B -->|allocates via| C["cget_managed_ptr / lib"]
    D["Per-Parameter Overrides"] -->|managed by| E["GlobalOptimManager / bitsandbytes/optim/optimizer.py"]
    F["8-bit Optimizer State"] -->|inherits from| G["Optimizer8bit / bitsandbytes/optim/optimizer.py"]
    
    C -->|manages| H["Managed Paged Tensors"]
    E -->|updates config| I["pid2config"]
```
*Sources: `bitsandbytes/functional.py:25-99` [bitsandbytes/functional.py](), `bitsandbytes/optim/optimizer.py:26-187` [bitsandbytes/optim/optimizer.py]()*