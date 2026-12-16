# Page: Lc0 Overview

# Lc0 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AUTHORS](AUTHORS)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [COPYING](COPYING)
- [README.md](README.md)
- [changelog.txt](changelog.txt)
- [install_openSUSE_lc0.sh](install_openSUSE_lc0.sh)
- [openSUSE_install.md](openSUSE_install.md)
- [pyproject.toml](pyproject.toml)
- [scripts/bumpversion.py](scripts/bumpversion.py)
- [src/version.cc](src/version.cc)
- [src/version.h](src/version.h)
- [src/version.inc](src/version.inc)

</details>



## Purpose and Scope

This page provides a high-level introduction to Leela Chess Zero (Lc0), its architecture, and how its major components interact. It is intended for developers and contributors who want to understand the overall system design before diving into specific subsystems.

For detailed build instructions, see [Building and Installation](#2). For in-depth coverage of the search algorithm, see [Search Algorithm](#5). For neural network backend details, see [Neural Network System](#6).

## What is Lc0?

Lc0 is a UCI-compliant chess engine that uses deep neural networks for position evaluation. Unlike traditional chess engines that use hand-crafted evaluation functions, Lc0 combines Monte Carlo Tree Search (MCTS) with neural network evaluation to select moves. The project is part of the broader [LeelaChessZero project](https://lczero.org), which trains neural networks through distributed self-play.

**Key characteristics:**
- **UCI Protocol**: Communicates with chess GUIs via the Universal Chess Interface protocol. [README.md:6-6]()
- **Neural Network Evaluation**: Position evaluation is performed by loading and executing trained neural network models. [README.md:6-6]()
- **MCTS Search**: Uses Monte Carlo Tree Search to explore the game tree, guided by neural network policy and value predictions. [changelog.txt:27-28]()
- **Multiple Backends**: Supports execution on CPUs (OpenBLAS, DNNL) and GPUs (CUDA, cuDNN, ONNX-based, Metal, OpenCL, SYCL). [README.md:42-42]()
- **Self-Play Capability**: Can generate training data by playing games against itself. [changelog.txt:114-117]()
- **Modular Architecture**: Pluggable search algorithms and neural network backends. [changelog.txt:27-31]()

Sources: [README.md:1-136](), [changelog.txt:1-64]()

## System Architecture Overview

The Lc0 codebase is organized into several major layers that interact through well-defined interfaces:

**Lc0 Architecture & Code Entities**
```mermaid
graph TB
    subgraph "Entry Points"
        Main["main()<br/>src/main.cc"]
        BinaryName["Binary Name Detection<br/>lc0, lc0-classic, lc0-valuehead"]
    end
    
    subgraph "Operational Modes"
        EngineMode["UCI Engine Mode<br/>RunEngine()"]
        SelfPlayMode["Self-Play Mode<br/>SelfPlayLoop"]
        BenchMode["Benchmark Mode<br/>Benchmark"]
        BackendBenchMode["Backend Bench<br/>BackendBenchmark"]
        ConversionMode["Model Conversion<br/>leela2onnx, onnx2leela"]
    end
    
    subgraph "Core Engine Layer"
        Engine["Engine<br/>src/engine.cc"]
        UciLoop["UciLoop<br/>src/chess/uciloop.h"]
        OptionsParser["OptionsParser<br/>src/utils/optionsparser.h"]
    end
    
    subgraph "Search Layer"
        SearchManager["SearchManager<br/>Singleton Registry"]
        SearchFactory["SearchFactory<br/>Interface"]
        ClassicSearch["ClassicSearch<br/>src/search/classic/"]
        DagSearch["DAGClassicSearch<br/>src/search/dag-classic/"]
        ValueHeadSearch["ValueHead Search"]
        PolicyHeadSearch["PolicyHead Search"]
    end
    
    subgraph "Chess Logic Layer"
        ChessBoard["ChessBoard<br/>src/chess/board.h"]
        Position["Position<br/>src/chess/position.h"]
        Syzygy["SyzygyTablebase<br/>src/syzygy/"]
    end
    
    subgraph "Neural Network Layer"
        NetworkFactory["NetworkFactory<br/>Singleton Registry"]
        Backend["Backend Implementations<br/>CUDA, cuDNN, ONNX, CPU, Metal"]
        WeightsLoader["LoadWeights()<br/>src/neural/loader.cc"]
        NNCache["NN Cache<br/>HashKeyedCache"]
    end
    
    Main --> BinaryName
    BinaryName --> EngineMode
    BinaryName --> SelfPlayMode
    Main --> BenchMode
    Main --> BackendBenchMode
    Main --> ConversionMode
    
    EngineMode --> Engine
    Engine --> UciLoop
    Engine --> OptionsParser
    
    Engine --> SearchManager
    SearchManager --> SearchFactory
    SearchFactory --> ClassicSearch
    SearchFactory --> DagSearch
    SearchFactory --> ValueHeadSearch
    SearchFactory --> PolicyHeadSearch
    
    ClassicSearch --> ChessBoard
    ClassicSearch --> Position
    ClassicSearch --> NetworkFactory
    
    Position --> Syzygy
    
    NetworkFactory --> Backend
    Backend --> WeightsLoader
    Backend --> NNCache
    
    SelfPlayMode --> SearchFactory
    SelfPlayMode --> NetworkFactory
```

**Architecture Principles:**

1. **Factory Pattern**: Both search algorithms (`SearchManager`) and neural network backends (`NetworkFactory`) use factory patterns with static registration. [changelog.txt:27-31](), [changelog.txt:46-47]()
2. **Plugin Architecture**: New search algorithms and backends can be added without modifying core code. [changelog.txt:32-34]()
3. **Separation of Concerns**: Chess logic, search, and neural network evaluation are cleanly separated. [changelog.txt:35-38]()
4. **Configuration Hierarchy**: Options flow from command-line → config file → UCI options → defaults. [README.md:121-123]()

Sources: [changelog.txt:23-64](), [CONTRIBUTING.md:31-64]()

## Operational Modes

Lc0 supports multiple operational modes, selected either via command-line arguments or by renaming the binary:

### UCI Engine Mode

The default mode, implementing the Universal Chess Interface protocol for integration with chess GUIs. The engine waits for UCI commands on stdin and responds on stdout. [README.md:6-6]()

### Self-Play Mode

Generates training data by playing games against itself. Controlled by the `SelfPlayLoop` class. [changelog.txt:114-117]()

### Benchmark Modes

Three benchmark modes are available:
- **Full Benchmark**: `lc0 benchmark` - Runs search on test positions. [changelog.txt:63-63]()
- **Quick Benchmark**: `lc0 bench` - Shorter version for quick performance checks. [changelog.txt:63-63]()
- **Backend Benchmark**: `lc0 backendbench` - Tests only neural network evaluation performance.

### Conversion Tools

Convert between neural network formats:
- **leela2onnx**: Converts Lc0 weights to ONNX format. [changelog.txt:104-107]()
- **onnx2leela**: Converts ONNX models back to Lc0 format. [changelog.txt:133-133]()

Sources: [changelog.txt:23-64](), [README.md:125-131]()

## Core Subsystems

### Configuration System

Options can be specified via command-line flags, the `lc0.config` file, or UCI `setoption` commands. The engine supports `simple`, `normal`, and `pro` modes for options. [changelog.txt:52-53]()

### Search Algorithms

Multiple MCTS-based search algorithms are available through the `SearchManager` registry:

| Algorithm | Description | Directory |
|-----------|-------------|-----------|
| `classic` | Traditional tree-based MCTS (default). [changelog.txt:36-38]() | `src/search/classic/` |
| `dag-preview` | DAG-based search with transposition tables. [changelog.txt:39-41]() | `src/search/dag-classic/` |
| `valuehead` | Selects move with best value head evaluation. [changelog.txt:42-44]() | - |
| `policyhead` | Best move using just the policy head. [changelog.txt:45-45]() | - |

Search algorithm selection can be changed at build time by the `default_search` option or by renaming the executable. [changelog.txt:29-31]()

### Neural Network System

The neural network evaluation system supports multiple hardware backends. [README.md:42-43]()

**Backend Priority Example**:
- `cudnn` - NVIDIA GPUs with cuDNN. [README.md:53-53]()
- `cuda` - NVIDIA GPUs. [README.md:53-53]()
- `onnx-trt` - TensorRT on NVIDIA. [changelog.txt:51-51]()
- `sycl` - AMD, Intel, and NVIDIA GPUs. [changelog.txt:50-50]()
- `metal` - Apple Metal on macOS. [README.md:42-42]()
- CPU backends (OpenBLAS, DNNL). [README.md:55-55]()

Sources: [changelog.txt:23-64](), [README.md:40-60]()

## Runtime Execution Flow

The following diagram shows the typical execution flow when running as a UCI engine:

**Engine Data Flow & Execution**
```mermaid
sequenceDiagram
    participant User as "Chess GUI"
    participant Main as "main() [src/main.cc]"
    participant Engine as "Engine [src/engine_loop.cc]"
    participant Search as "Search Worker [src/search/]"
    participant NN as "Network Backend [src/neural/]"
    participant Cache as "NN Cache [HashKeyedCache]"
    
    User->>Main: Launch lc0
    Main->>Main: Parse command line
    Main->>NN: NetworkFactory::Create()
    NN->>NN: LoadWeights() [src/neural/loader.cc]
    Main->>Engine: RunEngine()
    
    loop UCI Command Processing
        User->>Engine: "position startpos moves e2e4"
        User->>Engine: "go movetime 5000"
        Engine->>Search: Start Search Iterations
        
        loop MCTS Iterations
            Search->>NN: Request Position Eval
            NN->>Cache: Check HashKeyedCache
            
            alt Cache Hit
                Cache-->>NN: Return cached result
            else Cache Miss
                NN->>NN: Run backend inference
                NN->>Cache: Store result
            end
            
            NN-->>Search: Policy + Value
        end
        
        Search-->>Engine: BestMove
        Engine-->>User: "bestmove e2e4"
    end
```

Sources: [changelog.txt:23-45](), [README.md:6-15]()

## Version Management

Lc0 uses semantic versioning (major.minor.patch) with an optional postfix:
- Current version defined in `src/version.inc`. [src/version.inc:1-5]()
- Format: `major.minor.patch-postfix+build_id`. [src/version.cc:33-41]()
- Versioning follows semantic guidelines. [src/version.h:29-29]()
- Version bumping is performed using `scripts/bumpversion.py`. [src/version.h:30-30]()

Sources: [src/version.inc:1-5](), [src/version.h:27-46](), [src/version.cc:27-42]()

## Build System Architecture

Lc0 uses the [Meson](https://mesonbuild.com/) build system. [README.md:40-40]()

**Key Build Options:**
- `default_search`: Overrides the default search algorithm. [changelog.txt:29-30]()
- `default_backend`: Overrides the fixed priority for the default backend. [changelog.txt:46-47]()
- `native_arch`: Overrides `-march=native` for Linux release builds. [changelog.txt:48-49]()
- `python_bindings`: Enables building Python bindings. [pyproject.toml:25-25]()

Sources: [README.md:36-46](), [changelog.txt:23-64](), [CONTRIBUTING.md:19-30]()

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build.cmd](build.cmd)
- [build.sh](build.sh)
- [install_openSUSE_lc0.sh](install_openSUSE_lc0.sh)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [openSUSE_install.md](openSUSE_install.md)
- [pyproject.toml](pyproject.toml)
- [src/neural/backends/cuda/cutlass_kernels.cu](src/neural/backends/cuda/cutlass_kernels.cu)
- [src/utils/cache-old.h](src/utils/cache-old.h)
- [src/utils/cache.h](src/utils/cache.h)
- [subprojects/cutlass.wrap](subprojects/cutlass.wrap)
- [subprojects/packagefiles/cutlass/meson.build](subprojects/packagefiles/cutlass/meson.build)
- [third_party/fused_multi_head_attention/CMakeLists.txt](third_party/fused_multi_head_attention/CMakeLists.txt)
- [third_party/fused_multi_head_attention/debug_utils.h](third_party/fused_multi_head_attention/debug_utils.h)

</details>



## Purpose and Scope

This page provides an overview of the build process, dependencies, and installation methods for Lc0 across different platforms. It covers the Meson build system architecture, dependency requirements, backend detection, and basic build commands. For detailed platform-specific instructions, see [Linux and macOS Build Process](#2.2) and [Windows Build Process](#2.3). For information about the build system's internal architecture, see [Build System Architecture](#2.1).

## Build System Overview

Lc0 uses the [Meson build system](https://mesonbuild.com/) (version ≥0.60) with Ninja as the backend [meson.build:17-19](). The build is configured through `meson.build` and `meson_options.txt`, which together define compilation options, backend detection logic, and conditional compilation paths.

The build system supports:
- Multiple neural network backends (CUDA, cuDNN, ONNX, OpenCL, Metal, SYCL, CPU-based BLAS) [README.md:42-43]()
- Conditional compilation based on available libraries [meson.build:241-796]()
- Cross-platform builds (Windows, Linux, macOS) [README.md:48-115]()
- Multiple C++ compilers (MSVC, GCC ≥10, Clang ≥12) [README.md:44-45]()

**Key Build Files:**

| File | Purpose |
|------|---------|
| `meson.build` | Main build configuration, backend detection, compilation rules [meson.build:1-210]() |
| `meson_options.txt` | User-configurable build options (backends, paths, features) [meson_options.txt:1-262]() |
| `build.sh` | Wrapper script for Unix-like systems [build.sh:1-36]() |
| `build.cmd` | Wrapper script for Windows [build.cmd:1-86]() |

Sources: [meson.build:1-210](), [meson_options.txt:1-262](), [README.md:36-47](), [build.sh:1-36](), [build.cmd:1-86]()

## Build System Flow

The following diagram associates build stages with the script entities and configuration files that drive them.

### Build Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "User Interface"
        CLI_SH["build.sh"]
        CLI_CMD["build.cmd"]
        OPTS["meson_options.txt"]
    end
    
    subgraph "Configuration Phase"
        MESON["meson.build"]
        GEN_PB["compile_proto.py"]
        VER_GEN["src/version.cc"]
    end
    
    subgraph "Backend Detection (meson.build)"
        CUDA_DET["check: cc.find_library('cudart')"]
        ONNX_DET["check: dependency('onnxruntime')"]
        BLAS_DET["check: get_option('blas')"]
        SYCL_DET["check: get_option('sycl')"]
    end
    
    subgraph "Compilation Phase"
        CPP_FILES["common_files + files"]
        NVCC["CUDA Kernels (.cu)"]
        LD["Linker (cc.find_library)"]
    end
    
    CLI_SH --> MESON
    CLI_CMD --> MESON
    OPTS --> MESON
    
    MESON --> GEN_PB
    MESON --> VER_GEN
    
    MESON --> CUDA_DET
    MESON --> ONNX_DET
    MESON --> BLAS_DET
    MESON --> SYCL_DET
    
    CUDA_DET --> NVCC
    ONNX_DET --> CPP_FILES
    BLAS_DET --> CPP_FILES
    
    NVCC --> LD
    CPP_FILES --> LD
    LD --> BIN["lc0 executable"]
```
Sources: [meson.build:51-106](), [meson.build:128-202](), [build.sh:20-30](), [build.cmd:69-85](), [meson_options.txt:51-100]()

## Core Dependencies

### Required Dependencies

| Dependency | Purpose | Minimum Version |
|------------|---------|-----------------|
| C++ Compiler | Compilation | GCC 10, Clang 12, MSVC 2019 16.11 [README.md:44-45]() |
| Meson | Build system | 0.60 [meson.build:19-19]() |
| Ninja | Build backend | Required by Meson [README.md:40-41]() |
| Python 3 | Meson runtime & Protobuf scripts | Required [README.md:40-41]() |
| zlib | Compression for weights | [meson.build:38-38]() |
| Abseil | Hash maps and utilities | [meson.build:210-210]() |

### Backend-Specific Dependencies

| Backend | Libraries | Configuration Options |
|---------|-----------|----------------------|
| **CUDA** | CUDA Toolkit, cuBLAS | `-Dplain_cuda=true` [meson_options.txt:86-89]() |
| **cuDNN** | cuDNN Library | `-Dcudnn=true` [meson_options.txt:81-84]() |
| **ONNX** | ONNX Runtime | `-Donnx=true` [meson_options.txt:201-204]() |
| **OpenBLAS** | OpenBLAS | `-Dopenblas=true` [meson_options.txt:116-119]() |
| **DNNL** | Intel oneDNN | `-Ddnnl=true` [meson_options.txt:126-129]() |
| **SYCL** | Intel oneAPI | `-Dsycl=l0|amd|nvidia` [meson_options.txt:221-225]() |

Sources: [meson.build:52-116](), [README.md:40-47](), [meson_options.txt:1-225]()

## Backend Registration and Selection

Backends are not just hard-linked; they are part of a factory system. The build system determines which source files are included in the `files` array based on the enabled options in `meson_options.txt`.

### Backend Discovery and Registration
```mermaid
graph LR
    subgraph "Source Space"
        REG["src/neural/register.cc"]
        FACT["src/neural/factory.cc"]
        WRAP["src/neural/wrapper.cc"]
    end
    
    subgraph "Build Space (meson.build)"
        OPT_CUDA["option('plain_cuda')"]
        OPT_ONNX["option('onnx')"]
        OPT_BLAS["option('blas')"]
    end
    
    subgraph "Entity Space"
        CUDA_NET["CudaNetwork"]
        ONNX_NET["OnnxNetwork"]
        BLAS_NET["BlasNetwork"]
    end
    
    OPT_CUDA -- "if true" --> CUDA_NET
    OPT_ONNX -- "if true" --> ONNX_NET
    OPT_BLAS -- "if true" --> BLAS_NET
    
    CUDA_NET -- "REGISTER_NETWORK" --> REG
    ONNX_NET -- "REGISTER_NETWORK" --> REG
    BLAS_NET -- "REGISTER_NETWORK" --> REG
    
    REG --> FACT
    FACT --> WRAP
```
Sources: [meson.build:133-141](), [meson.build:162-168](), [meson_options.txt:81-139]()

### Configuration Options

Key build options that can be passed to Meson via `-D<option>=<value>`:

- **Backend Toggles**: `cudnn`, `plain_cuda`, `onnx`, `opencl`, `metal`, `sycl`, `onednn`.
- **Optimization**: `native_arch` (uses `-march=native`) [meson.build:31-33](), `popcnt`, `f16c`, `neon` [meson_options.txt:151-170]().
- **Paths**: `cuda_path`, `cudnn_include`, `onnx_libdir`, `openblas_libdirs` [meson_options.txt:1-45]().

## Build Process by Platform

### Linux and macOS
Users typically run the `build.sh` script [build.sh:1-36](). It defaults to a `release` build type and creates a directory at `build/release` [build.sh:14-18]().
- For details, see [Linux and macOS Build Process](#2.2).

### Windows
Windows users use `build.cmd` [build.cmd:1-86](). This script detects the Visual Studio version (2017, 2019, or 2022) and configures the environment using `vcvarsall.bat` [build.cmd:42-54](). It generates a `.sln` file for use with `msbuild` or the Visual Studio IDE [build.cmd:84-85]().
- For details, see [Windows Build Process](#2.3).

## Version Management

The build system automatically extracts version information from Git. It uses `git rev-parse --short HEAD` to generate a `BUILD_IDENTIFIER` [meson.build:79-101](). This identifier is written to `build_id.h` and compiled into the engine [meson.build:105-106]().
- For details, see [Version Management](#2.4).

Sources: [meson.build:75-106](), [README.md:12-14](), [build.sh:1-36](), [build.cmd:1-86]()

---

# Page: Build System Architecture

# Build System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [scripts/compile_proto.py](scripts/compile_proto.py)
- [scripts/sycl_build_hack.py](scripts/sycl_build_hack.py)
- [src/utils/protomessage.cc](src/utils/protomessage.cc)
- [src/utils/protomessage.h](src/utils/protomessage.h)
- [subprojects/abseil-cpp.wrap](subprojects/abseil-cpp.wrap)
- [subprojects/eigen.wrap](subprojects/eigen.wrap)
- [subprojects/gtest.wrap](subprojects/gtest.wrap)
- [subprojects/packagefiles/abseil-cpp-20240722.0/LICENSE.build](subprojects/packagefiles/abseil-cpp-20240722.0/LICENSE.build)
- [subprojects/packagefiles/abseil-cpp-20240722.0/absl/base/internal/per_thread_tls.h](subprojects/packagefiles/abseil-cpp-20240722.0/absl/base/internal/per_thread_tls.h)
- [subprojects/packagefiles/abseil-cpp-20240722.0/meson.build](subprojects/packagefiles/abseil-cpp-20240722.0/meson.build)
- [subprojects/zlib.wrap](subprojects/zlib.wrap)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for the lc0 build system, covering the Meson build configuration, backend detection mechanisms, conditional compilation strategies, and build customization options. The build system is responsible for detecting available hardware acceleration libraries (CUDA, cuDNN, OpenCL, BLAS variants, etc.) and selectively compiling only the appropriate backend code for the target platform.

For information about the actual compilation process on specific platforms, see [Linux and macOS Build Process](#2.2) and [Windows Build Process](#2.3). For CI/CD automation details, see [AppVeyor Windows CI/CD](#9.1).

## Build System Overview

The lc0 project uses **Meson** as its build system, configured to require version 0.60 or higher [meson.build:19-19](). The build system supports C++20 and enables several default optimizations including link-time optimization (LTO) and multi-threaded static runtime on Windows [meson.build:18-18]().

### Core Build Files

| File | Purpose |
|------|---------|
| `meson.build` | Main build configuration script [meson.build:1-1004]() |
| `meson_options.txt` | User-configurable build options [meson_options.txt:1-272]() |
| `scripts/compile_proto.py` | Custom protocol buffer compiler for C++ [scripts/compile_proto.py:1-203]() |
| `subprojects/*.wrap` | External dependency management (Abseil, Eigen, GTest, Zlib) [subprojects/abseil-cpp.wrap:1-105]() |

**Sources:** [meson.build:17-19](), [meson_options.txt:1-272](), [scripts/compile_proto.py:1-203]()

### Project Configuration

The build is initialized with the following defaults:

```cpp
project('lc0', 'cpp',
        default_options : ['cpp_std=c++20', 'b_ndebug=if-release', 'warning_level=3', 'b_lto=true', 'b_vscrt=mt'],
        meson_version: '>=0.60')
```

**Sources:** [meson.build:17-19]()

## Build Identifier Generation

The build system extracts git metadata to create a unique build identifier. This identifier is embedded into the binary and displayed in version information.

```mermaid
flowchart TD
    Start["Build Start"] --> FindGit["find_program('git')"]
    FindGit --> GitFound{Git Found?}
    GitFound -->|No| SetUnknown["short_rev = 'unknown'"]
    GitFound -->|Yes| GetRevParse["git rev-parse --short HEAD"]
    GetRevParse --> CheckDirty["git diff-index --quiet HEAD"]
    CheckDirty --> IsDirty{Working Dir<br/>Clean?}
    IsDirty -->|No| SetDirty["short_rev = 'dirty'"]
    IsDirty -->|Yes| CheckTag["git describe --exact-match --tags"]
    CheckTag --> IsTag{On Tag?}
    IsTag -->|Yes| EmptyRev["short_rev = ''"]
    IsTag -->|No| UseRev["short_rev = <commit hash>"]
    SetUnknown --> BuildID["build_identifier = 'git.' + short_rev"]
    SetDirty --> BuildID
    EmptyRev --> BuildID
    UseRev --> BuildID
    BuildID --> ConfigureFile["configure_file('build_id.h')"]
```

**Sources:** [meson.build:76-105]()

## Build Options System

The `meson_options.txt` file defines all configurable build parameters. Options are organized into several categories:

### Backend Enable/Disable Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `build_backends` | boolean | true | Build any backends for NN computation [meson_options.txt:51-54]() |
| `blas` | boolean | true | Enable BLAS backend [meson_options.txt:56-59]() |
| `cudnn` | boolean | false | Enable cuDNN backend [meson_options.txt:81-84]() |
| `plain_cuda` | boolean | true | Enable CUDA backend [meson_options.txt:86-89]() |
| `opencl` | boolean | false | Enable OpenCL backend [meson_options.txt:96-99]() |
| `dx` | boolean | false | Enable DirectX12 backend [meson_options.txt:101-104]() |
| `onednn` | boolean | false | Enable oneDNN backend [meson_options.txt:111-114]() |
| `onnx` | boolean | true | Enable ONNX backends [meson_options.txt:201-204]() |
| `metal` | feature | auto | Enable Metal backend [meson_options.txt:136-139]() |
| `xla` | boolean | false | Enable XLA backend [meson_options.txt:216-219]() |
| `sycl` | combo | off | Enable SYCL backend (off/l0/amd/nvidia) [meson_options.txt:221-225]() |

**Sources:** [meson_options.txt:51-226]()

### Library Path Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `openblas_include` | array | ['/usr/include/openblas/'] | OpenBLAS header paths [meson_options.txt:1-4]() |
| `cudnn_libdirs` | array | ['/opt/cuda/lib64/', ...] | CUDA/cuDNN library paths [meson_options.txt:21-24]() |
| `cudnn_include` | array | ['/opt/cuda/include/', ...] | CUDA/cuDNN header paths [meson_options.txt:41-44]() |
| `onnx_libdir` | string | '/usr/lib/' | ONNX runtime library path [meson_options.txt:206-209]() |

**Sources:** [meson_options.txt:1-49](), [meson_options.txt:206-214]()

## Protocol Buffer Compilation

Lc0 uses a custom `compile_proto.py` script instead of the standard `protoc` to generate lightweight C++ headers. This avoids heavy dependencies on the full Protobuf library in the final binary.

```mermaid
flowchart LR
    Start["proto/*.proto files"] --> Generator["generator(compile_proto.py)"]
    Generator --> GenArgs["arguments=[<br/>'--proto_path=@CURRENT_SOURCE_DIR@',<br/>'--cpp_out=@BUILD_DIR@',<br/>'@INPUT@']"]
    GenArgs --> ProcessProto["gen.process('proto/net.proto')"]
    ProcessProto --> Output["net.pb.h"]
    
    ProcessProto --> ProcessONNX["gen.process('proto/onnx.proto')"]
    ProcessProto --> ProcessHLO["gen.process('proto/hlo.proto')"]
    
    Output --> ProtoMessage["src/utils/protomessage.cc"]
    ProtoMessage --> AddToCommon["common_files += pb_files"]
```

The `Lexer` class in `compile_proto.py` [scripts/compile_proto.py:98-161]() parses the `.proto` grammar, while `ProtoMessage` [src/utils/protomessage.h:22-84]() provides the base interface for parsing wire-format fields like `VarInt` [src/utils/protomessage.cc:10-21]() and `Fixed` [src/utils/protomessage.cc:30-39]().

**Sources:** [meson.build:62-73](), [scripts/compile_proto.py:1-203](), [src/utils/protomessage.cc:1-183](), [src/utils/protomessage.h:1-86]()

## SYCL Backend Architecture

The SYCL backend requires a specific build hack on Windows to handle the Intel LLVM compiler (`icx`) behavior within the Ninja build system.

```mermaid
flowchart TD
    Start["get_option('sycl') != 'off'"] --> Flags["add_project_arguments('-fsycl')"]
    Flags --> TargetCheck{SYCL Target?}
    
    TargetCheck -->|l0| Intel["Target: Intel Level Zero"]
    TargetCheck -->|amd| AMD["Target: AMD gfxXXX"]
    TargetCheck -->|nvidia| NVIDIA["Target: NVIDIA sm_XX"]
    
    Intel --> WindowsCheck{System == Windows?}
    AMD --> WindowsCheck
    NVIDIA --> WindowsCheck
    
    WindowsCheck -->|Yes| SYCLHack["scripts/sycl_build_hack.py"]
    SYCLHack --> NinjaEdit["Replace xilink.exe with icx<br/>Replace deps=msvc with deps=gcc"]
    WindowsCheck -->|No| Build["Standard SYCL Build"]
```

The `sycl_build_hack.py` script [scripts/sycl_build_hack.py:1-38]() post-processes the `build.ninja` file to replace the linker `xilink.exe` with `icx` [scripts/sycl_build_hack.py:19-21]() and adjusts dependency tracking to use GCC-style `depfile` logic [scripts/sycl_build_hack.py:30-33]().

**Sources:** [meson.build:710-795](), [scripts/sycl_build_hack.py:1-38]()

## Platform and Architecture Flags

The build system applies conditional arguments based on the compiler ID and host machine.

| Condition | Flag / Action | Purpose |
|-----------|---------------|---------|
| `cc.get_id() == 'clang'` | `-Wthread-safety` | Enable Clang thread safety analysis [meson.build:25-28]() |
| `host_machine.system() == 'windows'` | `-DNOMINMAX` | Prevent Windows header macro conflicts [meson.build:40-41]() |
| `host_machine.cpu_family() == 'arm'` | `-mfpu=neon` | Enable NEON SIMD if `neon` option is true [meson.build:44-49]() |
| `cc.get_id() == 'msvc'` | `/wd4131`, `/wd4267` | Silence specific zlib/third-party warnings [meson.build:36-39]() |

**Sources:** [meson.build:25-50]()

## Memory Allocator Selection

Lc0 allows overriding the default system allocator via the `malloc` option [meson_options.txt:141-144]().

- **mimalloc**: Specifically handled for MSVC, requiring the `/INCLUDE:mi_version` linker flag and specific CRT settings (`-Db_vscrt=md`) [meson.build:108-113]().
- **Generic**: Other allocators (e.g., `tcmalloc`, `jemalloc`) are linked via `cc.find_library` using the string provided in the option [meson.build:114-116]().

**Sources:** [meson.build:108-117](), [meson_options.txt:141-150]()

## Source File Organization

The build system categorizes files into `common_files` (core logic) and `files` (engine-specific logic).

- **Common Files**: Includes bitboard logic, position handling, UCI loop, and basic neural network factory components [meson.build:128-157]().
- **Engine Files**: Includes the search algorithm, stoppers, self-play tournament logic, and tools like `leela2onnx` [meson.build:159-202]().
- **Third Party**: Headers are included as system directories from the `third_party` folder [meson.build:59-59]().

**Sources:** [meson.build:51-60](), [meson.build:125-207]()

---

# Page: Linux and macOS Build Process

# Linux and macOS Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/Dockerfile](.circleci/Dockerfile)
- [.circleci/config.yml](.circleci/config.yml)
- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [build.sh](build.sh)
- [cross-files/aarch64-darwin](cross-files/aarch64-darwin)
- [cross-files/aarch64-linux-android](cross-files/aarch64-linux-android)
- [cross-files/armv7a-linux-android](cross-files/armv7a-linux-android)
- [cross-files/x86_64-darwin](cross-files/x86_64-darwin)
- [install_openSUSE_lc0.sh](install_openSUSE_lc0.sh)
- [openSUSE_install.md](openSUSE_install.md)
- [pyproject.toml](pyproject.toml)
- [scripts/appveyor_android_build.cmd](scripts/appveyor_android_build.cmd)
- [src/utils/cache-old.h](src/utils/cache-old.h)
- [src/utils/cache.h](src/utils/cache.h)
- [subprojects/protobuf.wrap](subprojects/protobuf.wrap)

</details>



This document provides step-by-step instructions for building Leela Chess Zero on Unix-like systems (Linux and macOS). It covers prerequisite installation, the build process using the `build.sh` script and Meson, backend configuration, and platform-specific considerations.

For Windows-specific build instructions, see page 2.3. For detailed information about the Meson build system architecture and backend selection logic, see page 2.1.

## Overview

Lc0 uses the Meson build system with Ninja as the build backend. The build process is simplified through the `build.sh` wrapper script, which handles common configurations automatically. Advanced users can invoke Meson directly for more control over build options.

### Build Process Flow

The following diagram shows the typical build workflow from source checkout to executable binary:

```mermaid
graph LR
    GitClone["git clone<br/>Source Download"]
    SubmoduleInit["git submodule update --init<br/>lczero-common"]
    BuildShell["./build.sh<br/>Wrapper Script"]
    MesonSetup["meson setup build/<br/>Configuration"]
    NinjaBuild["ninja -C build/<br/>Compilation"]
    Lc0Binary["build/release/lc0<br/>Executable"]
    
    GitClone --> SubmoduleInit
    SubmoduleInit --> BuildShell
    BuildShell --> MesonSetup
    MesonSetup --> NinjaBuild
    NinjaBuild --> Lc0Binary
```

Sources: [README.md:16-33](), [CONTRIBUTING.md:13-15]()

## Prerequisites

### Required Tools

All Unix-like platforms require the following tools:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| `git` | Any recent version | Source code checkout and submodule management |
| `python3` | 3.8+ | Running Meson build system |
| `meson` | 0.57+ | Build system configuration |
| `ninja` | Latest | Build execution |
| C++ Compiler | C++20 support | Code compilation |

Minimum compiler versions tested:
- GCC: 10.0+
- Clang: 12.0+

Sources: [README.md:40-44](), [CONTRIBUTING.md:79-80]()

### Compiler Requirements

The project requires C++20 support. Minimal versions verified in CI include GCC 10 and Clang 12. For Linux environments, `zlib` is a mandatory dependency for handling compressed network files.

Sources: [README.md:44-45](), [README.md:72](), [.circleci/config.yml:12]()

## Linux Build Process

### Step 1: Install System Dependencies

The required packages vary by distribution. Install the base build tools and any desired backend libraries.

#### Ubuntu/Debian

```bash
# Base build tools
sudo apt-get update
sudo apt-get install git python3-pip gcc-10 g++-10 zlib1g zlib1g-dev

# Install Meson and Ninja
pip3 install meson ninja

# Optional: OpenBLAS for CPU backend
sudo apt-get install libopenblas-dev
```

Sources: [README.md:70-76](), [.circleci/config.yml:11-14]()

#### openSUSE

The [install_openSUSE_lc0.sh]() script (if available in the source tree) automates the installation process by detecting the version and installing appropriate `gcc-c++` and `openblas` packages.

Sources: [openSUSE_install.md:39-63]()

### Step 2: Download Source Code

Clone the repository with submodules:

```bash
# Clone specific release branch (recommended)
git clone -b release/0.32 --recurse-submodules https://github.com/LeelaChessZero/lc0.git
cd lc0

# Or clone and initialize submodules separately
git clone -b release/0.32 https://github.com/LeelaChessZero/lc0.git
cd lc0
git submodule update --init
```

Sources: [README.md:16-27](), [CONTRIBUTING.md:13-15]()

### Step 3: Run the Build Script

The simplest method is to use the provided `build.sh` script:

```bash
./build.sh
```

The script `build.sh` [build.sh:8-16]() defaults to a `release` build type if no argument is provided. It automatically locates the `meson` binary and configures the build directory at `build/release` [build.sh:18-21]().

Sources: [build.sh:1-36](), [README.md:58-59]()

### Step 4: Verify the Build

After compilation completes, the binary is located at:
```
build/release/lc0
```

Test the binary:
```bash
./build/release/lc0 --help
```

### Environment Variables for Build Customization

The build process respects standard compiler selection environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CC` | C compiler | `CC=clang-12` |
| `CXX` | C++ compiler | `CXX=clang++-12` |
| `INSTALL_PREFIX` | Installation path | `INSTALL_PREFIX=~/.local` |

Sources: [README.md:62-65](), [.circleci/config.yml:22-31]()

## macOS Build Process

The macOS build process supports both Intel x86_64 and Apple Silicon (ARM64) architectures. 

### Step 1: Install Dependencies

macOS requires Xcode command-line tools and Python 3:

```bash
# Install Meson and Ninja
pip3 install meson ninja
```

Sources: [README.md:105-108]()

### Step 2: Run the Build

Execute the build script with the gtest option disabled to speed up the process:

```bash
./build.sh -Dgtest=false
```

Sources: [README.md:113-115]()

### Creating Universal Binaries

For distribution, Lc0 can be built as a universal binary using `lipo`. This is the process used for official releases.

```mermaid
graph TD
    subgraph "Build Pipeline"
        X86_64["Build x86_64<br/>(Cross-file)"]
        ARM64["Build ARM64<br/>(Native)"]
    end
    
    subgraph "Entities"
        X86_BIN["build/lc0"]
        ARM_BIN["build-arm/lc0"]
        LIPO["lipo tool"]
    end

    X86_64 --> X86_BIN
    ARM64 --> ARM_BIN
    X86_BIN --> LIPO
    ARM_BIN --> LIPO
    LIPO --> FINAL["/tmp/lc0 (Universal)"]
```

The CI configuration in [.circleci/config.yml:58-69]() demonstrates this workflow:
1. Build x86_64 using `--cross-file cross-files/x86_64-darwin`.
2. Build ARM64 using native configuration.
3. Merge using `lipo -create -o /tmp/lc0 build/lc0 build-arm/lc0`.

Sources: [.circleci/config.yml:58-69](), [README.md:117-118]()

## Backend Considerations

### CUDA and cuDNN (Linux)

If the `nvcc` compiler is not in the default path, you must provide it via `PATH`:
```bash
PATH=/usr/local/cuda/bin:$PATH ./build.sh
```
If your system compiler is too new for CUDA, use the `nvcc_ccbin` option:
```bash
./build.sh -Dnvcc_ccbin=g++-11
```

Sources: [README.md:119-124]()

### ONNX Runtime

Lc0 supports multiple ONNX-based backends (CPU, CUDA, TensorRT). If the system doesn't provide `onnxruntime` packages, you can point to a manual installation:
```bash
./build.sh -Donnx_libdir=/path/to/lib -Donnx_include=/path/to/include
```

Sources: [README.md:126-131](), [.circleci/config.yml:25]()

### Metal (macOS)

Apple's Metal Performance Shaders are supported for GPU acceleration on macOS. This is typically detected automatically by Meson when building on Apple hardware.

Sources: [README.md:42]()

## Build System Mapping

This diagram maps build-time configuration entities to their corresponding implementation roles in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        BuildScript["Build Wrapper"]
        Subproject["Subproject Management"]
        CrossComp["Cross Compilation"]
    end

    subgraph "Code Entity Space"
        BS["build.sh"]
        MS["meson.build"]
        WRAP["subprojects/protobuf.wrap"]
        XFILE["cross-files/aarch64-linux-android"]
    end

    BuildScript -.-> BS
    Subproject -.-> WRAP
    Subproject -.-> MS
    CrossComp -.-> XFILE
```

Sources: [build.sh:1-36](), [subprojects/protobuf.wrap:1-5](), [cross-files/aarch64-linux-android:1-25]()

## Advanced Configuration

For development, it is recommended to use `meson setup` directly to enable specific features like unit testing or specific allocators.

| Feature | Option |
|---------|--------|
| Disable Tests | `-Dgtest=false` |
| Linker Optimization | `-Db_lto=true` |
| Android Cross-build | `--cross-file cross-files/armv7a-linux-android` |

Sources: [CONTRIBUTING.md:21-29](), [cross-files/armv7a-linux-android:1-32](), [.circleci/config.yml:31]()

---

# Page: Windows Build Process

# Windows Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appveyor.yml](appveyor.yml)
- [build.cmd](build.cmd)
- [dist/README-onnx-trt.txt](dist/README-onnx-trt.txt)
- [dist/install-cuda_12_9.cmd](dist/install-cuda_12_9.cmd)
- [dist/install-trt.cmd](dist/install-trt.cmd)
- [scripts/appveyor_android_package.cmd](scripts/appveyor_android_package.cmd)
- [scripts/appveyor_win_build.cmd](scripts/appveyor_win_build.cmd)
- [scripts/appveyor_win_package.cmd](scripts/appveyor_win_package.cmd)
- [src/neural/backends/cuda/cutlass_kernels.cu](src/neural/backends/cuda/cutlass_kernels.cu)
- [subprojects/cutlass.wrap](subprojects/cutlass.wrap)
- [subprojects/packagefiles/cutlass/meson.build](subprojects/packagefiles/cutlass/meson.build)
- [third_party/fused_multi_head_attention/CMakeLists.txt](third_party/fused_multi_head_attention/CMakeLists.txt)
- [third_party/fused_multi_head_attention/debug_utils.h](third_party/fused_multi_head_attention/debug_utils.h)
- [windows_build.md](windows_build.md)

</details>



## Purpose and Scope

This page provides detailed instructions for building Lc0 on Windows systems, including prerequisite installation, backend configuration, and the build process. It covers both manual local builds and the automated AppVeyor CI/CD pipeline used for official releases.

For general build system architecture and backend selection logic, see [Build System Architecture](#2.1). For Linux and macOS build procedures, see [Linux and macOS Build Process](#2.2).

## Prerequisites

### Required Software

| Component | Minimum Version | Purpose |
|-----------|----------------|---------|
| Microsoft Visual Studio | 2017 or later | C++ compiler (MSVC) |
| Python | 3.x | Meson build system dependency |
| Meson | Latest | Build system |
| Git | Any recent version | Source code management |

**Installation Steps:**

1.  **Visual Studio**: Install from Microsoft with "Desktop development with C++" [windows_build.md:3-4]().
2.  **Git**: Install Git for Windows [windows_build.md:6]().
3.  **Python**: Install Python 3 and ensure it is added to the system `PATH` [windows_build.md:35]().
4.  **Meson**: Run `pip3 install --upgrade meson` [windows_build.md:37]().

**Build Process Workflow:**

```mermaid
graph TB
    Prerequisites["Prerequisites<br/>MSVC, Python, Meson"]
    SourceCode["Clone Source<br/>git clone lc0"]
    Dependencies["Install Backend<br/>Dependencies"]
    Configure["Configure Build<br/>meson setup build/"]
    VSProject["Visual Studio<br/>Solution Generated<br/>build/lc0.sln"]
    Build["Build Execution"]
    Binary["Output Binary<br/>build/lc0.exe"]
    
    Prerequisites --> SourceCode
    SourceCode --> Dependencies
    Dependencies --> Configure
    Configure --> VSProject
    VSProject --> Build
    Build --> Binary
    
    Build -->|via build.cmd| VSAuto["Automated:<br/>msbuild"]
    Build -->|manual| VSManual["Manual:<br/>Open in VS IDE"]
```

Sources: [windows_build.md:1-54]()

## Backend Dependencies

The Windows build supports multiple neural network backends. Each backend requires specific dependencies to be installed before building.

### CUDA Backend (NVIDIA GPUs)

The CUDA backend provides GPU acceleration for NVIDIA graphics cards using the CUDA toolkit.

**Required Components:**
- CUDA Toolkit (v10.0+ for VS2017, newer for VS2019/2022) [windows_build.md:11-12]().
- NVIDIA CUDA compiler (`nvcc`).
- cuBLAS library.
- cuRAND library.
- Optionally: cuDNN library for additional optimizations [windows_build.md:13]().

**Installation on AppVeyor:**

```mermaid
graph LR
    CUDACheck{{"CUDA_PATH exists?"}}
    DownloadCUDA["Download CUDA<br/>Network Installer"]
    InstallCUDA["Install CUDA<br/>Components:<br/>nvcc, cublas, cudart"]
    SetPath["Set CUDA_PATH<br/>Environment Variable"]
    CuDNNCheck{{"cuDNN needed?"}}
    DownloadCuDNN["Download cuDNN"]
    ExtractCuDNN["Extract to<br/>CUDA_PATH/cuda/"]
    Complete["CUDA Ready"]
    
    CUDACheck -->|No| DownloadCUDA
    CUDACheck -->|Yes| CuDNNCheck
    DownloadCUDA --> InstallCUDA
    InstallCUDA --> SetPath
    SetPath --> CuDNNCheck
    CuDNNCheck -->|Yes| DownloadCuDNN
    CuDNNCheck -->|No| Complete
    DownloadCuDNN --> ExtractCuDNN
    ExtractCuDNN --> Complete
```

**Manual Installation:**
1. Download CUDA Toolkit from [developer.nvidia.com/cuda-downloads](https://developer.nvidia.com/cuda-downloads).
2. Run installer, selecting at minimum: `nvcc`, `cublas`, `cudart` [appveyor.yml:79]().
3. Set `CUDA_PATH` environment variable (e.g., `C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9`) [build.cmd:25]().
4. For cuDNN: Download and extract to the CUDA path [appveyor.yml:81]().

Sources: [appveyor.yml:76-95](), [build.cmd:16-28](), [windows_build.md:10-14]()

### cuDNN Backend (Optimized NVIDIA)

cuDNN provides optimized operations for NVIDIA GPUs.

**Required Components:**
- All CUDA backend requirements.
- cuDNN library (e.g., v7.5.1 for CUDA 10.1, or 9.x for CUDA 12.9) [appveyor.yml:80](), [dist/install-trt.cmd:55]().

**Build Configuration:**
- Enabled with `-Dcudnn=true` meson option [build.cmd:69]().
- Requires `-Dcudnn_libdirs` and `-Dcudnn_include` pointing to cuDNN installation [build.cmd:71]().

Sources: [appveyor.yml:77-81](), [build.cmd:69-71]()

### CUTLASS Library (CUDA 11/12+)

CUTLASS provides optimized matrix multiplication kernels.

**Configuration:**
- Enabled with `-Dcutlass=true` [build.cmd:75]().
- AppVeyor downloads CUTLASS v4.4.1 for CUDA 11 and 12 builds [appveyor.yml:91-94]().
- The wrap file defines the source at [subprojects/cutlass.wrap:1-8]().

Sources: [appveyor.yml:91-94](), [build.cmd:14](), [subprojects/cutlass.wrap:1-8]()

### CPU Backends

#### OpenBLAS

**Installation:**
1. Download binary package (e.g., `OpenBLAS-0.3.3-win-oldthread.zip`) [appveyor.yml:68]().
2. Extract to a location like `C:\OpenBLAS` [build.cmd:29]().
3. Configure with `-Dopenblas_include` and `-Dopenblas_libdirs` [build.cmd:74]().

Sources: [appveyor.yml:68-69](), [build.cmd:29-74](), [windows_build.md:21-23]()

#### DNNL (Intel oneDNN)

**Installation:**
1. Download `dnnl_win_*_cpu_vcomp.zip` [windows_build.md:27]().
2. Extract to a directory (e.g., `C:\dnnl_win_1.1.1_cpu_vcomp`) [build.cmd:31]().
3. Configure with `-Ddnnl_dir` [build.cmd:72]().

Sources: [appveyor.yml:56-61](), [build.cmd:31-72](), [windows_build.md:26-27]()

### ONNX Backend

ONNX Runtime supports DirectML and TensorRT execution providers on Windows.

**Installation:**
1. AppVeyor uses `onnxruntime-win-x64-dml-1.22.1` and `onnxruntime-win-x64-gpu-1.22.1` [appveyor.yml:62-63]().
2. Dependencies are extracted to `C:\cache` [appveyor.yml:65-67]().

**Build Variants:**
- `lc0-dml.exe`: Renamed binary for DirectML [scripts/appveyor_win_build.cmd:29]().
- `lc0-trt.exe`: Renamed binary for TensorRT [scripts/appveyor_win_build.cmd:23]().

Sources: [appveyor.yml:62-67](), [scripts/appveyor_win_build.cmd:22-30]()

### DirectX 12 Backend

DirectX 12 backend is Windows-specific and enabled via `-Ddx=true` [build.cmd:69]().

Sources: [build.cmd:7](), [build.cmd:69]()

### Memory Allocator: mimalloc

Lc0 uses Microsoft's mimalloc for memory performance.

**Installation:**
1. Download mimalloc source (e.g., v1.8.7) [appveyor.yml:102]().
2. Build the `mimalloc-override.vcxproj` using MSBuild [appveyor.yml:104]().
3. Required DLLs: `mimalloc-override.dll` and `mimalloc-redirect.dll` [scripts/appveyor_win_build.cmd:12-13]().

Sources: [appveyor.yml:101-104](), [scripts/appveyor_win_build.cmd:12-13]()

## Build Configuration with Meson

### Configuration Command Structure

The basic meson configuration command structure for Windows:

```batch
meson setup build --backend %backend% --buildtype release [OPTIONS]
```

**Common Options used in `build.cmd`:**

| Option | Values | Purpose |
|--------|--------|---------|
| `--backend` | `vs2022`, `vs2019`, `vs2017` | Visual Studio version [build.cmd:45-53]() |
| `-Ddx` | `true`, `false` | Enable DirectX 12 [build.cmd:69]() |
| `-Dcudnn` | `true`, `false` | Enable cuDNN [build.cmd:69]() |
| `-Dplain_cuda` | `true`, `false` | Enable CUDA [build.cmd:69]() |
| `-Dopenblas` | `true`, `false` | Enable OpenBLAS [build.cmd:70]() |
| `-Ddnnl` | `true`, `false` | Enable DNNL [build.cmd:70]() |
| `-Dcutlass` | `true`, `false` | Enable CUTLASS [build.cmd:75]() |

Sources: [build.cmd:42-76]()

## Building from Source

### Method 1: Automated Build Script (`build.cmd`)

The repository includes `build.cmd` for automated local builds.

**Usage:**
1. Edit the top of `build.cmd` to set backends (e.g., `set CUDA=true`) [build.cmd:4-14]().
2. Set the paths for dependencies (e.g., `set OPENBLAS_PATH=C:\OpenBLAS`) [build.cmd:25-31]().
3. Run `build.cmd`. It automatically detects the Visual Studio version and calls `vcvarsall.bat` [build.cmd:42-54]().
4. The script runs `meson setup` and then `msbuild` to compile the solution [build.cmd:69-85]().

Sources: [build.cmd:1-86](), [windows_build.md:39-48]()

### Method 2: Manual Visual Studio Build

1. Run the `meson setup` command as seen in `build.cmd` [build.cmd:69-76]().
2. Open the generated solution `build/lc0.sln` in Visual Studio [windows_build.md:54]().
3. Build the solution within the IDE.

Sources: [windows_build.md:52-54]()

## AppVeyor CI/CD Pipeline

AppVeyor builds multiple Windows configurations and packages them for release.

### Build Matrix

Official builds include:
- `gpu-nvidia-cudnn` [appveyor.yml:8]()
- `gpu-nvidia-cuda12` [appveyor.yml:9]()
- `cpu-dnnl` [appveyor.yml:12]()
- `cpu-openblas` [appveyor.yml:13]()
- `onnx` [appveyor.yml:15]()

Sources: [appveyor.yml:6-17]()

### Build Phases

#### 1. Build Execution (`scripts/appveyor_win_build.cmd`)

The build script handles Profile-Guided Optimization (PGO) for release tags.

```mermaid
graph TB
    CheckPGO{{"PGO Enabled?<br/>Tag build &&<br/>not DX/ONNX"}}
    
    BuildInstr["Build with<br/>PGOptimization=PGInstrument"]
    RunBenchmark["Run Benchmark:<br/>lc0 benchmark<br/>--backend=trivial"]
    BuildOptimize["Build with<br/>PGOptimization=PGOptimize"]
    
    BuildNormal["Build with<br/>WholeProgramOptimization=true"]
    
    CheckPGO -->|Yes| BuildInstr
    BuildInstr --> RunBenchmark
    RunBenchmark --> BuildOptimize
    CheckPGO -->|No| BuildNormal
```

Sources: [scripts/appveyor_win_build.cmd:1-21]()

#### 2. Packaging (`scripts/appveyor_win_package.cmd`)

The packaging script bundles the executable with required DLLs and the neural network.

**DLL Bundling Logic:**
- **CUDA/cuDNN**: Includes `cudart64_*.dll`, `cublas64_*.dll`, and `cudnn64_*.dll` [scripts/appveyor_win_package.cmd:18-22]().
- **OpenBLAS**: Includes `libopenblas.dll` [scripts/appveyor_win_package.cmd:14]().
- **ONNX**: Creates separate `-dml` and `-trt` zip files [scripts/appveyor_win_package.cmd:44-45]().
- **mimalloc**: Always includes `mimalloc-override.dll` and `mimalloc-redirect.dll` [scripts/appveyor_win_package.cmd:9-10]().

Sources: [scripts/appveyor_win_package.cmd:1-72]()

## Installer Scripts

Lc0 provides scripts to help users download heavy NVIDIA dependencies that cannot be redistributed directly in the main package.

### TensorRT Backend Installer

**Script:** `dist/install-trt.cmd`
- Downloads `cudart`, `cublas`, `cufft`, `cudnn`, and `TensorRT` archives using `curl` [dist/install-trt.cmd:18-72]().
- Extracts specific DLLs (e.g., `nvinfer_10.dll`, `nvonnxparser_10.dll`) using `tar` [dist/install-trt.cmd:22-86]().

Sources: [dist/install-trt.cmd:1-93](), [dist/README-onnx-trt.txt:17-34]()

### CUDA 12.9 Installer

**Script:** `dist/install-cuda_12_9.cmd`
- Downloads and extracts `cudart64_12.dll`, `cublas64_12.dll`, and `cublasLt64_12.dll` [dist/install-cuda_12_9.cmd:11-31]().

Sources: [dist/install-cuda_12_9.cmd:1-44]()

## Troubleshooting

- **SSL Errors**: If Meson fails to download `zlib` due to expired certificates, manually import the "Let's Encrypt R3" certificate or download the zip manually to `subprojects/packagecache` [windows_build.md:59-79]().
- **Missing DLLs**: If the engine fails to start, ensure all backend-specific DLLs (e.g., `dnnl.dll`, `libopenblas.dll`) are in the same directory as `lc0.exe` [dist/README-onnx-trt.txt:11-15]().
- **PGO Failure**: PGO requires running a benchmark; ensure the `trivial` backend is functional [scripts/appveyor_win_build.cmd:18]().

Sources: [windows_build.md:57-80](), [dist/README-onnx-trt.txt:11-15]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [changelog.txt](changelog.txt)
- [scripts/bumpversion.py](scripts/bumpversion.py)
- [src/version.cc](src/version.cc)
- [src/version.h](src/version.h)
- [src/version.inc](src/version.inc)

</details>



This document covers the version management system in lc0, including version storage, automated version bumping, changelog maintenance, and release processes. This system follows semantic versioning principles and provides tooling for managing development, release candidate, and stable releases.

## Version Storage and Format

The lc0 version management system follows [semantic versioning](https://semver.org/) standards with major.minor.patch numbering and optional postfix identifiers for development and release candidate builds.

### Core Version Definition

Version information is centrally stored in [src/version.inc:1-4]() using C preprocessor macros:

```c
#define LC0_VERSION_MAJOR 0
#define LC0_VERSION_MINOR 33
#define LC0_VERSION_PATCH 0
#define LC0_VERSION_POSTFIX "dev"
```

This approach allows the version to be embedded at compile time throughout the codebase. The postfix field supports development markers like `"dev"` and release candidate identifiers like `"rc1"`, `"rc2"`.

### Version Utility Functions

The [src/version.h:37-45]() and [src/version.cc:29-41]() files provide utility functions for version handling:

- `GetVersionInt(int major, int minor, int patch)` [src/version.cc:29-31]() - Converts version to integer format using the formula `major * 1000000 + minor * 1000 + patch`.
- `GetVersionStr(int major, int minor, int patch, const std::string& postfix, const std::string& build_id)` [src/version.cc:33-41]() - Formats version as string with optional postfix and build identifier.

The string format follows the pattern: `major.minor.patch[-postfix][+build_id]`.

**Version Management Architecture**
```mermaid
graph TB
    subgraph "VersionStorage"
        VersionInc["src/version.inc<br/>Preprocessor Defines"]
        VersionH["src/version.h<br/>Function Declarations"]
        VersionCC["src/version.cc<br/>Function Implementations"]
    end
    
    subgraph "VersionAutomation"
        BumpScript["scripts/bumpversion.py<br/>Version Bumping Tool"]
    end
    
    subgraph "ReleaseDocumentation"
        Changelog["changelog.txt<br/>Release History"]
        Authors["AUTHORS<br/>Contributor List"]
    end
    
    subgraph "BuildIntegration"
        BuildID["build_id.h<br/>Build Identifier"]
    end
    
    BumpScript --> VersionInc
    VersionInc --> VersionH
    VersionH --> VersionCC
    BuildID --> VersionCC
    
    style VersionInc stroke-width:2px
    style BumpScript stroke-width:2px
    style Changelog stroke-width:2px
```

Sources: [src/version.inc:1-4](), [src/version.h:37-45](), [src/version.cc:29-41](), [scripts/bumpversion.py:7-33]()

## Automated Version Bumping

The [scripts/bumpversion.py:1-80]() script provides automated version management with support for semantic versioning rules.

### Version Bump Operations

The script supports four main operations via command-line arguments:

| Operation | Effect | Reset Rules |
|-----------|--------|-------------|
| `--major` | Increments `LC0_VERSION_MAJOR` | Resets minor=0, patch=0, postfix="" [scripts/bumpversion.py:43-47]() |
| `--minor` | Increments `LC0_VERSION_MINOR` | Resets patch=0, postfix="" [scripts/bumpversion.py:49-52]() |
| `--patch` | Increments `LC0_VERSION_PATCH` | Resets postfix="" [scripts/bumpversion.py:54-56]() |
| `--postfix` | Sets `LC0_VERSION_POSTFIX` | Maintains major.minor.patch [scripts/bumpversion.py:57-59]() |

### Version Reading and Writing

The script implements version persistence through file I/O operations:

- `get_version()` [scripts/bumpversion.py:17-25]() - Parses current version from `src/version.inc` by reading lines and splitting tokens.
- `set_version()` [scripts/bumpversion.py:28-32]() - Writes new version to `src/version.inc` using the `VERSION_CONTENT` template [scripts/bumpversion.py:8-14]().

**Version Bump Workflow**
```mermaid
graph LR
    subgraph "InputSpace"
        CLI["argparse.ArgumentParser<br/>--major/--minor/--patch/--postfix"]
    end
    
    subgraph "CodeEntitySpace"
        GetVer["get_version()<br/>Parse version.inc"]
        Main["main(argv)<br/>Apply logic rules"]
        Update["update()<br/>Trigger write"]
        SetVer["set_version()<br/>Write to version.inc"]
    end
    
    subgraph "FileSystem"
        VersionFile["src/version.inc<br/>C++ Macros"]
    end
    
    CLI --> Main
    Main --> GetVer
    GetVer --> Main
    Main --> Update
    Update --> SetVer
    SetVer --> VersionFile
```

Sources: [scripts/bumpversion.py:17-32](), [scripts/bumpversion.py:39-65](), [scripts/bumpversion.py:68-79]()

## Changelog System

The [changelog.txt:1-154]() file maintains comprehensive release documentation following a structured format for each version.

### Changelog Format

Each release entry follows this pattern:

```
v{major}.{minor}.{patch}[-postfix] (YYYY-MM-DD)
~~~~~~~
* Feature/fix description
* Another change description
...
```

Release candidates use the postfix format: `v0.32.0-rc2` [changelog.txt:7](), `v0.32.0-rc1` [changelog.txt:23]().

### Release Categories

The changelog tracks multiple types of releases:

- **Stable releases**: `v0.32.0` [changelog.txt:1](), `v0.31.2` [changelog.txt:66]() - Production-ready versions.
- **Release candidates**: `v0.32.0-rc2` [changelog.txt:7](), `v0.31.0-rc1` [changelog.txt:98]() - Pre-release testing versions.
- **Development versions**: Indicated by `"dev"` postfix in [src/version.inc:4]().

### Change Documentation

Each changelog entry documents:

- **Backend improvements**: Support for CUDA 13 [changelog.txt:3](), new SYCL backend [changelog.txt:50](), and ONNX-TRT [changelog.txt:51]().
- **Search algorithm modifications**: New Search API and `classic`, `dag-preview`, `valuehead`, `policyhead` algorithms [changelog.txt:27-31]().
- **Neural network updates**: Multihead network architecture support (BT3/BT4) [changelog.txt:100-101]().
- **Build system changes**: New `native_arch` and `default_backend` build options [changelog.txt:46-49]().

**Release Timeline Structure**
```mermaid
timeline
    title "Recent Release History"
    
    section "2025"
        August : v0.32.0 : CUDA 13 support
        August : v0.32.0-rc2 : ONNX-TRT fixes : RPE net detection
        July   : v0.32.0-rc1 : Search API reorg : New backend interface
    
    section "2024"
        October : v0.31.2 : Linux C++ library fixes
        August  : v0.31.1 : WDL_mu score fixes
        June    : v0.31.0 : Stable release
        March   : v0.31.0-rc1 : XLA backend : Multihead support
```

Sources: [changelog.txt:1-65](), [changelog.txt:66-143](), [changelog.txt:144-154]()

## Release Process Integration

The version management system integrates with the continuous integration and build processes to ensure consistent versioning across all distribution packages.

### Build Identifier Integration

The [src/version.h:35]() includes `build_id.h` which provides the `BUILD_IDENTIFIER` used in version strings. This allows builds to include git commit hashes or other build-specific information.

### Version Display in UCI

The version information is exposed through the UCI (Universal Chess Interface) protocol, allowing chess GUIs to display the exact lc0 version. The `GetVersionStr()` function [src/version.cc:33-41]() formats the complete version string including build identifiers for this purpose.

### Contributor Recognition

The [AUTHORS:1-130]() file lists all contributors who have participated in the project, maintained as part of the release and versioning metadata.

**Version Integration Flow**
```mermaid
graph TB
    subgraph "CodeEntitySpace"
        VersionInc["src/version.inc<br/>LC0_VERSION_*"]
        BuildID["build_id.h<br/>BUILD_IDENTIFIER"]
        VersionCC["src/version.cc<br/>GetVersionStr()"]
    end
    
    subgraph "Distribution"
        UCI["UCI Protocol<br/>'id name lc0 v...'"]
        ReleasePkg["Release Packages<br/>Tagged binaries"]
    end
    
    VersionInc --> VersionCC
    BuildID --> VersionCC
    VersionCC --> UCI
    VersionCC --> ReleasePkg
```

Sources: [src/version.h:34-45](), [src/version.cc:33-41](), [changelog.txt:1-154](), [AUTHORS:1-130]()

---

# Page: Core Engine Architecture

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chess/callbacks.h](src/chess/callbacks.h)
- [src/chess/uciloop.cc](src/chess/uciloop.cc)
- [src/chess/uciloop.h](src/chess/uciloop.h)
- [src/engine.cc](src/engine.cc)
- [src/engine.h](src/engine.h)
- [src/engine_loop.cc](src/engine_loop.cc)
- [src/engine_loop.h](src/engine_loop.h)
- [src/engine_test.cc](src/engine_test.cc)
- [src/main.cc](src/main.cc)
- [src/neural/mock_backend.h](src/neural/mock_backend.h)
- [src/search/mock_search.h](src/search/mock_search.h)

</details>



This page describes the core engine architecture of Lc0, including the main entry points, engine controller, UCI protocol handling, and the coordination between different subsystems. The focus is on the high-level architectural components and their interactions.

For details about the neural network system, see [Neural Network System](#6). For search algorithm implementation, see [Search Algorithm](#5). For UCI protocol specifics, see [UCI Protocol Implementation](#3.2).

## System Overview

The Lc0 engine follows a modular architecture where the core engine serves as a coordinator between the UCI protocol layer, search algorithms, neural network backends, and chess game logic. The architecture supports multiple execution modes including standard UCI engine operation, self-play tournaments, and various utility tools.

## Main Entry Point and Engine Selection

The application starts in `main()` where it initializes core systems and determines which execution mode to use. The primary engine selection logic resides in `ChooseAndRunEngine()`.

For details, see [Application Entry Point and Mode Selection](#3.1).

### Engine Selection Flow

```mermaid
graph TD
    [main_cc_main] --> [InitSystems]
    [InitSystems] --> [CheckMode]
    [CheckMode] --> [SelfplayMode]
    [CheckMode] --> [BenchMode] 
    [CheckMode] --> [ToolMode]
    [CheckMode] --> [ChooseAndRunEngine]
    
    [ChooseAndRunEngine] --> [CheckExplicitSearch]
    [CheckExplicitSearch] --> [CheckDefaultSearch]
    [CheckDefaultSearch] --> [CheckBinaryName]
    [CheckBinaryName] --> [DefaultClassic]
    
    [CheckExplicitSearch] --> [RunEngine_factory]
    [CheckDefaultSearch] --> [RunEngine_factory]
    [CheckBinaryName] --> [RunEngine_factory]
    [DefaultClassic] --> [RunEngine_factory]
```

**Sources:** [src/main.cc:45-76](), [src/main.cc:79-142]()

## Core Engine Architecture Components

The engine architecture consists of several key layers that work together to provide UCI-compliant chess engine functionality.

### Architecture Overview

```mermaid
graph TB
    subgraph "Entry Layer"
        [main_cc_main]
        [RunEngine_func]
    end
    
    subgraph "UCI Protocol Layer"  
        [UciLoop_class]
        [StringUciResponder_class]
        [StdoutUciResponder_class]
    end
    
    subgraph "Engine Controller Layer"
        [Engine_class]
        [EngineControllerBase_class]
        [UciPonderForwarder_class]
    end
    
    subgraph "Core Systems"
        [SearchBase_class]
        [CachingBackend_class] 
        [SyzygyTablebase_class]
        [OptionsDict_class]
    end
    
    subgraph "Game State"
        [GameState_struct]
        [Position_class]
        [ChessBoard_class]
    end
    
    [main_cc_main] --> [RunEngine_func]
    [RunEngine_func] --> [UciLoop_class]
    [RunEngine_func] --> [Engine_class]
    [UciLoop_class] --> [StringUciResponder_class]
    [StringUciResponder_class] --> [StdoutUciResponder_class]
    [UciLoop_class] --> [EngineControllerBase_class]
    [Engine_class] -- "implements" --> [EngineControllerBase_class]
    [Engine_class] --> [UciPonderForwarder_class]
    [Engine_class] --> [SearchBase_class]
    [Engine_class] --> [CachingBackend_class]
    [Engine_class] --> [SyzygyTablebase_class]
    [Engine_class] --> [OptionsDict_class]
    [Engine_class] --> [GameState_struct]
    [GameState_struct] --> [Position_class]
    [Position_class] --> [ChessBoard_class]
```

**Sources:** [src/engine_loop.cc:47-82](), [src/engine.cc:147-155](), [src/chess/uciloop.cc:171-175](), [src/engine.h:40-40]()

## Engine Class Design

The `Engine` class implements `EngineControllerBase` and serves as the primary coordinator for all engine operations. It manages the lifecycle of searches, backend configurations, and game state.

### Engine Component Relationships

```mermaid
graph TB
    subgraph "Engine Class Internal Structure"
        [Engine_class]
        [uci_forwarder_ptr]
        [options_ref]
        [search_ptr]
        [backend_ptr]
        [syzygy_tb_ptr]
        [last_position_opt]
        [last_go_params_opt]
    end
    
    subgraph "External Interfaces"
        [SearchFactory_class]
        [BackendManager_class]
        [UciResponder_class]
    end
    
    [Engine_class] --> [uci_forwarder_ptr]
    [Engine_class] --> [options_ref]
    [Engine_class] --> [search_ptr]
    [Engine_class] --> [backend_ptr]
    [Engine_class] --> [syzygy_tb_ptr]
    [Engine_class] --> [last_position_opt]
    [Engine_class] --> [last_go_params_opt]
    
    [SearchFactory_class] --> [search_ptr]
    [BackendManager_class] --> [backend_ptr]
    [UciResponder_class] --> [uci_forwarder_ptr]
```

**Sources:** [src/engine.h:40-87](), [src/engine.cc:147-155]()

## UCI Protocol Integration

The UCI protocol handling is implemented through a layered approach where `UciLoop` processes commands and delegates engine operations to `EngineControllerBase` implementations.

For details, see [UCI Protocol Implementation](#3.2).

### UCI Command Flow

```mermaid
graph LR
    subgraph "Input Processing"
        [stdin_input]
        [ParseCommand_func]
        [DispatchCommand_func]
    end
    
    subgraph "UCI Commands"
        [cmd_uci]
        [cmd_isready] 
        [cmd_position]
        [cmd_go]
        [cmd_stop]
        [cmd_setoption]
    end
    
    subgraph "Engine Operations"
        [EnsureReady_func]
        [SetPosition_func]
        [Go_func]
        [Stop_func]
        [OptionsParser_class]
    end
    
    subgraph "Output"
        [SendId_func]
        [OutputBestMove_func]
        [OutputThinkingInfo_func]
        [stdout_output]
    end
    
    [stdin_input] --> [ParseCommand_func]
    [ParseCommand_func] --> [DispatchCommand_func]
    [DispatchCommand_func] --> [cmd_uci]
    [DispatchCommand_func] --> [cmd_isready]
    [DispatchCommand_func] --> [cmd_position]
    [DispatchCommand_func] --> [cmd_go]
    [DispatchCommand_func] --> [cmd_stop]
    [DispatchCommand_func] --> [cmd_setoption]
    
    [cmd_uci] --> [SendId_func]
    [cmd_isready] --> [EnsureReady_func]
    [cmd_position] --> [SetPosition_func]
    [cmd_go] --> [Go_func]
    [cmd_stop] --> [Stop_func]
    [cmd_setoption] --> [OptionsParser_class]
    
    [SendId_func] --> [stdout_output]
    [OutputBestMove_func] --> [stdout_output]
    [OutputThinkingInfo_func] --> [stdout_output]
```

**Sources:** [src/chess/uciloop.cc:179-250](), [src/chess/uciloop.cc:85-136]()

## Engine Lifecycle and State Management

The engine manages several types of state and coordinates their updates across different operations.

### Engine State Management

| State Component | Type | Purpose | Update Triggers |
|-----------------|------|---------|-----------------|
| `strict_uci_timing_` | `bool` | UCI timing mode | `SetPosition()` |
| `last_position_` | `std::optional<GameState>` | Current game position | `SetPosition()`, `NewGame()` |
| `last_go_params_` | `std::optional<GoParams>` | Last search parameters | `Go()` |
| `backend_name_` | `std::string` | Active backend name | `UpdateBackendConfig()` |
| `previous_tb_paths_` | `std::string` | Tablebase paths | `EnsureSyzygyTablebasesLoaded()` |

**Sources:** [src/engine.h:76-86](), [src/engine.cc:164-178](), [src/engine.cc:180-198]()

## Backend and Search Integration

The engine coordinates between the search algorithm and neural network backend through well-defined interfaces.

### Integration Flow

```mermaid
graph TD
    subgraph "Engine Operations"
        [SetPosition_func]
        [Go_func]
        [UpdateBackendConfig_func]
    end
    
    subgraph "Backend Management"
        [BackendManager_class]
        [CreateMemCache_func]
        [backend_ptr]
    end
    
    subgraph "Search Integration"
        [search_ptr]
        [SetBackend_func]
        [StartSearch_func]
        [SetSyzygyTablebase_func]
    end
    
    subgraph "Game State"
        [MakeGameState_func]
        [InitializeSearchPosition_func]
        [GameState_struct]
    end
    
    [UpdateBackendConfig_func] --> [BackendManager_class]
    [BackendManager_class] --> [CreateMemCache_func]
    [CreateMemCache_func] --> [backend_ptr]
    [backend_ptr] --> [SetBackend_func]
    [SetBackend_func] --> [search_ptr]
    
    [SetPosition_func] --> [MakeGameState_func]
    [MakeGameState_func] --> [GameState_struct]
    [Go_func] --> [InitializeSearchPosition_func]
    [InitializeSearchPosition_func] --> [search_ptr]
    [search_ptr] --> [StartSearch_func]
    [search_ptr] --> [SetSyzygyTablebase_func]
```

**Sources:** [src/engine.cc:164-178](), [src/engine.cc:200-213](), [src/engine.cc:233-242]()

## Pondering Support

The engine includes pondering support through the `UciPonderForwarder` class, which transforms search output for ponder mode to report scores and PVs relative to the move being pondered.

### Ponder Implementation

```mermaid
graph TB
    subgraph "Ponder Flow"
        [Go_ponder_true]
        [InitializeSearchPosition_ponder]
        [TrimPosition]
        [StartSearch_func]
    end
    
    subgraph "Ponder Hit Flow" 
        [PonderHit_func]
        [EnsureSearchStopped_func]
        [StartClock_func]
        [RestorePosition]
        [ContinueSearch]
    end
    
    subgraph "Output Transformation"
        [UciPonderForwarder_class]
        [TransformThinkingInfo_func]
        [FilterPV_func]
    end
    
    [Go_ponder_true] --> [InitializeSearchPosition_ponder]
    [InitializeSearchPosition_ponder] --> [TrimPosition]
    [TrimPosition] --> [StartSearch_func]
    [StartSearch_func] --> [UciPonderForwarder_class]
    [UciPonderForwarder_class] --> [TransformThinkingInfo_func]
    [UciPonderForwarder_class] --> [FilterPV_func]
    
    [PonderHit_func] --> [EnsureSearchStopped_func]
    [EnsureSearchStopped_func] --> [StartClock_func]
    [StartClock_func] --> [RestorePosition]
    [RestorePosition] --> [ContinueSearch]
```

**Sources:** [src/engine.cc:91-145](), [src/engine.cc:249-257](), [src/engine.cc:200-213]()

## Configuration and Options Management

The engine uses an options system that integrates configuration from multiple sources including command line, UCI options, and configuration files.

For details, see [Configuration System](#3.3).

### Options Integration

```mermaid
graph LR
    subgraph "Option Sources"
        [CommandLine_class]
        [ConfigFile_class]  
        [UCIOptions]
    end
    
    subgraph "Options Processing"
        [OptionsParser_class]
        [OptionsDict_class]
    end
    
    subgraph "Engine Options"
        [kSyzygyTablebaseId]
        [kStrictUciTiming] 
        [kPonderId]
        [kPreload]
    end
    
    subgraph "Backend Options"
        [SharedBackendParams_class]
        [kBackendId]
        [kNNCacheSizeId]
    end
    
    [CommandLine_class] --> [OptionsParser_class]
    [ConfigFile_class] --> [OptionsParser_class]
    [UCIOptions] --> [OptionsParser_class]
    [OptionsParser_class] --> [OptionsDict_class]
    
    [OptionsDict_class] --> [kSyzygyTablebaseId]
    [OptionsDict_class] --> [kStrictUciTiming]
    [OptionsDict_class] --> [kPonderId]
    [OptionsDict_class] --> [kPreload]
    [OptionsDict_class] --> [SharedBackendParams_class]
    [SharedBackendParams_class] --> [kBackendId]
    [SharedBackendParams_class] --> [kNNCacheSizeId]
```

**Sources:** [src/engine.cc:41-72](), [src/engine_loop.cc:51-63]()

---

# Page: Application Entry Point and Mode Selection

# Application Entry Point and Mode Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/engine_loop.cc](src/engine_loop.cc)
- [src/engine_loop.h](src/engine_loop.h)
- [src/main.cc](src/main.cc)
- [src/utils/commandline.cc](src/utils/commandline.cc)
- [src/utils/commandline.h](src/utils/commandline.h)
- [src/utils/configfile.cc](src/utils/configfile.cc)
- [src/utils/configfile.h](src/utils/configfile.h)

</details>



This document describes the application entry point in lc0, the initialization sequence, command-line argument processing, and the mode selection mechanism that determines which subsystem to execute. For details on the UCI protocol loop that runs in engine mode, see [UCI Protocol Implementation](#3.2). For configuration system details, see [Configuration System](#3.3).

## Purpose and Scope

The lc0 application provides multiple operational modes through a single binary. The entry point system handles:

- Application initialization (magic bitboards, logging, command-line parsing)
- Mode registration and command-line argument processing
- Dispatching to the appropriate subsystem based on command-line arguments
- Search algorithm selection for engine mode
- Error handling and cleanup

## Application Entry Point

The main entry point is located in [src/main.cc:79-142](). The `main()` function performs initialization and delegates to mode-specific handlers.

### Main Function Structure

```mermaid
graph TB
    main["main(argc, argv)<br/>src/main.cc:79"]
    init_trace["LCTRACE_INITIALIZE<br/>line 80"]
    init_esc["EscCodes::Init()<br/>line 82"]
    banner["Display Banner<br/>lines 84-87"]
    init_magic["InitializeMagicBitboards()<br/>line 90"]
    init_cmdline["CommandLine::Init(argc, argv)<br/>line 92"]
    register_modes["Register Modes<br/>lines 93-110"]
    consume_check{"CommandLine::<br/>ConsumeCommand()"}
    mode_dispatch["Mode-specific<br/>Dispatch"]
    exception["catch std::exception<br/>lines 138-141"]
    
    main --> init_trace
    init_trace --> init_esc
    init_esc --> banner
    banner --> init_magic
    init_magic --> init_cmdline
    init_cmdline --> register_modes
    register_modes --> consume_check
    consume_check -->|"mode found"| mode_dispatch
    consume_check -->|"exception"| exception
    
    style main fill:#f9f9f9
    style mode_dispatch fill:#f9f9f9
```

**Sources:** [src/main.cc:79-142]()

### Initialization Sequence

| Step | Function/Operation | Purpose | Location |
|------|-------------------|---------|----------|
| 1 | `LCTRACE_INITIALIZE` | Initialize tracing system | [src/main.cc:80]() |
| 2 | `EscCodes::Init()` | Initialize terminal escape codes | [src/main.cc:82]() |
| 3 | Display banner | Output lc0 logo and version | [src/main.cc:84-87]() |
| 4 | `InitializeMagicBitboards()` | Initialize bitboard tables for move generation | [src/main.cc:90]() |
| 5 | `CommandLine::Init(argc, argv)` | Parse command-line arguments | [src/main.cc:92]() |
| 6 | Register modes | Register all available operational modes | [src/main.cc:93-110]() |
| 7 | Dispatch | Invoke appropriate mode handler | [src/main.cc:112-137]() |

**Sources:** [src/main.cc:79-92](), [src/utils/commandline.cc:37-57]()

## Mode Registration

Modes are registered conditionally based on the binary name. If the binary name contains "simple", only search modes are registered [src/main.cc:93](). Otherwise, all utility modes are registered in addition to search modes.

### Registered Modes

```mermaid
graph TB
    subgraph "Mode Registration"
        check_simple{"Binary name<br/>contains 'simple'?<br/>line 93"}
        
        subgraph "Utility Modes (if not simple)"
            selfplay["selfplay<br/>line 94"]
            benchmark["benchmark<br/>line 95"]
            bench["bench<br/>line 96"]
            backendbench["backendbench<br/>lines 97-98"]
            leela2onnx["leela2onnx<br/>line 99"]
            onnx2leela["onnx2leela<br/>lines 100-101"]
            describenet["describenet<br/>lines 102-103"]
        end
        
        subgraph "Search Modes (always)"
            search_modes["For each search in<br/>SearchManager<br/>lines 105-110"]
            classic["'classic' search"]
            dag["'dag' search"]
            other_search["other registered<br/>search algorithms"]
        end
        
        check_simple -->|"yes"| search_modes
        check_simple -->|"no"| selfplay
        check_simple -->|"no"| benchmark
        check_simple -->|"no"| bench
        check_simple -->|"no"| backendbench
        check_simple -->|"no"| leela2onnx
        check_simple -->|"no"| onnx2leela
        check_simple -->|"no"| describenet
        selfplay --> search_modes
        
        search_modes --> classic
        search_modes --> dag
        search_modes --> other_search
    end
```

**Sources:** [src/main.cc:93-110]()

## Mode Selection and Dispatch

Mode selection uses `CommandLine::ConsumeCommand()` to check which mode was requested. This function checks the first argument, and if it matches, removes it from the argument list and returns true [src/utils/commandline.cc:59-63]().

### Mode Dispatch Logic

```mermaid
graph TB
    start["Command Line Parsed"]
    
    selfplay_check{"ConsumeCommand<br/>('selfplay')?<br/>line 112"}
    selfplay_exec["SelfPlayLoop loop<br/>loop.Run()<br/>lines 114-116"]
    
    benchmark_check{"ConsumeCommand<br/>('benchmark')?<br/>line 117"}
    benchmark_exec["Benchmark benchmark<br/>benchmark.Run()<br/>lines 119-120"]
    
    bench_check{"ConsumeCommand<br/>('bench')?<br/>line 121"}
    bench_exec["Benchmark benchmark<br/>benchmark.Run(true)<br/>lines 123-124"]
    
    backendbench_check{"ConsumeCommand<br/>('backendbench')?<br/>line 125"}
    backendbench_exec["BackendBenchmark<br/>benchmark.Run()<br/>lines 127-128"]
    
    leela2onnx_check{"ConsumeCommand<br/>('leela2onnx')?<br/>line 129"}
    leela2onnx_exec["ConvertLeelaToOnnx()<br/>line 130"]
    
    onnx2leela_check{"ConsumeCommand<br/>('onnx2leela')?<br/>line 131"}
    onnx2leela_exec["ConvertOnnxToLeela()<br/>line 132"]
    
    describenet_check{"ConsumeCommand<br/>('describenet')?<br/>line 133"}
    describenet_exec["DescribeNetworkCmd()<br/>line 134"]
    
    default["ChooseAndRunEngine()<br/>line 136"]
    
    start --> selfplay_check
    selfplay_check -->|"yes"| selfplay_exec
    selfplay_check -->|"no"| benchmark_check
    
    benchmark_check -->|"yes"| benchmark_exec
    benchmark_check -->|"no"| bench_check
    
    bench_check -->|"yes"| bench_exec
    bench_check -->|"no"| backendbench_check
    
    backendbench_check -->|"yes"| backendbench_exec
    backendbench_check -->|"no"| leela2onnx_check
    
    leela2onnx_check -->|"yes"| leela2onnx_exec
    leela2onnx_check -->|"no"| onnx2leela_check
    
    onnx2leela_check -->|"yes"| onnx2leela_exec
    onnx2leela_check -->|"no"| describenet_check
    
    describenet_check -->|"yes"| describenet_exec
    describenet_check -->|"no"| default
    
    style default fill:#f9f9f9
```

**Sources:** [src/main.cc:112-137](), [src/utils/commandline.cc:59-63]()

### Mode Details

| Mode | Purpose | Handler | Location |
|------|---------|---------|----------|
| `selfplay` | Generate training data by playing games | `SelfPlayLoop::Run()` | [src/main.cc:112-116]() |
| `benchmark` | Extended performance benchmark | `Benchmark::Run(false)` | [src/main.cc:117-120]() |
| `bench` | Quick performance benchmark | `Benchmark::Run(true)` | [src/main.cc:121-124]() |
| `backendbench` | Backend-only performance test | `BackendBenchmark::Run()` | [src/main.cc:125-128]() |
| `leela2onnx` | Convert Leela weights to ONNX | `ConvertLeelaToOnnx()` | [src/main.cc:129-130]() |
| `onnx2leela` | Convert ONNX model to Leela | `ConvertOnnxToLeela()` | [src/main.cc:131-132]() |
| `describenet` | Display network architecture details | `DescribeNetworkCmd()` | [src/main.cc:133-134]() |
| (default) | UCI chess engine | `ChooseAndRunEngine()` | [src/main.cc:136]() |

**Sources:** [src/main.cc:112-137]()

## Search Engine Selection

When engine mode is selected (the default case), `ChooseAndRunEngine()` determines which search algorithm to use. The selection follows a multi-tier priority system [src/main.cc:45-76]().

### Search Selection Priority

```mermaid
graph TB
    start["ChooseAndRunEngine()<br/>src/main.cc:45"]
    
    tier1{"Tier 1: Explicit<br/>command-line flag?<br/>lines 47-53"}
    tier1_loop["Loop through all<br/>SearchManager names<br/>lines 47-48"]
    tier1_check["ConsumeCommand(search_name)"]
    tier1_run["RunEngine(factory)<br/>line 50"]
    
    tier2{"Tier 2: DEFAULT_SEARCH<br/>macro defined?<br/>lines 56-62"}
    tier2_get["GetFactoryByName<br/>(DEFAULT_SEARCH)<br/>lines 57-58"]
    tier2_check{"factory exists?<br/>line 59"}
    tier2_error["throw Exception<br/>line 59"]
    tier2_run["RunEngine(factory)<br/>line 60"]
    
    tier3{"Tier 3: Binary name<br/>contains search name?<br/>lines 65-72"}
    tier3_loop["Loop through all<br/>search names<br/>lines 66-67"]
    tier3_check["binary_name.find<br/>(search_name)<br/>line 68"]
    tier3_run["RunEngine(factory)<br/>line 69"]
    
    tier4["Fallback: Run 'classic'<br/>search<br/>lines 74-75"]
    tier4_run["RunEngine('classic')<br/>line 75"]
    
    start --> tier1
    tier1 -->|"yes"| tier1_loop
    tier1_loop --> tier1_check
    tier1_check -->|"match"| tier1_run
    
    tier1 -->|"no match"| tier2
    tier2 -->|"defined"| tier2_get
    tier2_get --> tier2_check
    tier2_check -->|"no"| tier2_error
    tier2_check -->|"yes"| tier2_run
    
    tier2 -->|"not defined"| tier3
    tier3 -->|"search"| tier3_loop
    tier3_loop --> tier3_check
    tier3_check -->|"match"| tier3_run
    
    tier3 -->|"no match"| tier4
    tier4 --> tier4_run
    
    style tier1_run fill:#f9f9f9
    style tier2_run fill:#f9f9f9
    style tier3_run fill:#f9f9f9
    style tier4_run fill:#f9f9f9
```

**Sources:** [src/main.cc:45-76]()

### Search Selection Tiers

1. **Explicit Command-Line Flag** [src/main.cc:47-53]()
   - Checks if any registered search name appears as a command-line argument.
   - Example: `lc0 --classic` or `lc0 --dag`.
   - First matching search is selected via `SearchManager::Get()->GetFactoryByName()`.

2. **DEFAULT_SEARCH Macro** [src/main.cc:56-62]()
   - If `DEFAULT_SEARCH` is defined at compile time, use that search.
   - Throws `Exception` if the specified search algorithm is unknown.

3. **Binary Name Detection** [src/main.cc:65-72]()
   - Checks if the executable filename contains a registered search name.
   - Uses `CommandLine::BinaryName()` for detection.

4. **Fallback to Classic** [src/main.cc:74-75]()
   - If no search is specified by any method, defaults to "classic" search.

**Sources:** [src/main.cc:45-76](), [src/utils/commandline.cc:43-49]()

## Engine Mode Execution

Once a search algorithm is selected, `RunEngine()` initializes the engine subsystem, processes configuration, and enters the UCI command loop.

### RunEngine Execution Flow

```mermaid
graph TB
    start["RunEngine(factory)<br/>src/engine_loop.cc:47"]
    
    responder["Create StdoutUciResponder<br/>line 49"]
    parser["Create OptionsParser<br/>line 52"]
    
    populate["Populate Options<br/>lines 53-58"]
    
    config_init["ConfigFile::Init()<br/>line 61"]
    process_flags["options_parser.<br/>ProcessAllFlags()<br/>line 61"]
    
    get_options["options_parser.<br/>GetOptionsDict()<br/>line 62"]
    set_log["Logging::Get().<br/>SetFilename<br/>line 63"]
    
    create_engine["Create Engine<br/>line 66"]
    create_loop["Create UciLoop<br/>line 67"]
    
    read_loop["while std::getline<br/>(std::cin, line)<br/>line 72"]
    process_line["loop.ProcessLine(line)<br/>line 75"]
    
    start --> responder
    responder --> parser
    parser --> populate
    populate --> config_init
    config_init --> process_flags
    process_flags --> get_options
    get_options --> set_log
    set_log --> create_engine
    create_engine --> create_loop
    create_loop --> read_loop
    read_loop --> process_line
    process_line --> read_loop
```

**Sources:** [src/engine_loop.cc:47-82]()

### Configuration and Config Files

The engine processes configuration files via `ConfigFile::Init()` [src/utils/configfile.cc:83-97](). 

- **Discovery**: It searches for `lc0.config` in the binary directory, user config directory, and system config directories [src/utils/configfile.cc:108-122]().
- **Format**: One command-line parameter per line (e.g., `--weights=/path/to/weights`) [src/utils/configfile.cc:41-44]().
- **Override**: Users can specify a custom config file using the `--config` or `-c` flag [src/utils/configfile.cc:41-45]().

**Sources:** [src/utils/configfile.cc:41-160](), [src/engine_loop.cc:61]()

### Option Population Order

The options system is populated from multiple sources [src/engine_loop.cc:52-58]():

1. **LogFile Option** (`--logfile`) [src/engine_loop.cc:53]()
2. **ConfigFile** options [src/engine_loop.cc:54]()
3. **Engine** core options [src/engine_loop.cc:55]()
4. **SearchFactory** specific parameters [src/engine_loop.cc:56]()
5. **UciResponder** protocol options [src/engine_loop.cc:57]()
6. **SharedBackendParams** for neural networks [src/engine_loop.cc:58]()

**Sources:** [src/engine_loop.cc:52-58]()

## Error Handling

The main function wraps all execution in a try-catch block to handle unexpected errors [src/main.cc:89-141]().

| Action | Code |
|--------|------|
| Catching | `catch (std::exception& e)` [src/main.cc:138]() |
| Reporting | `std::cerr << "Unhandled exception: " << e.what()` [src/main.cc:139]() |
| Termination | `abort()` [src/main.cc:140]() |

**Sources:** [src/main.cc:138-141]()

---

# Page: UCI Protocol Implementation

# UCI Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FLAGS.md](FLAGS.md)
- [src/chess/callbacks.h](src/chess/callbacks.h)
- [src/chess/uciloop.cc](src/chess/uciloop.cc)
- [src/chess/uciloop.h](src/chess/uciloop.h)
- [src/engine.cc](src/engine.cc)
- [src/engine.h](src/engine.h)

</details>



This document details how Leela Chess Zero (lc0) implements the Universal Chess Interface (UCI) protocol, which enables communication between the chess engine and user interfaces or other controlling processes. For information about engine configuration options, see [Configuration System](3.3).

## Overview of UCI Protocol

The Universal Chess Interface (UCI) is a text-based protocol that defines how chess engines communicate with user interfaces. Lc0 implements this protocol to allow seamless integration with UCI-compatible chess GUIs and to facilitate automated testing and tournaments.

```mermaid
sequenceDiagram
    participant "UI/Controller" as UI
    participant "UCI Loop" as Loop
    participant "Engine" as Engine
    participant "Neural Network" as NN
    
    UI->>Loop: "uci"
    Loop->>UI: "id name Lc0 v[version]"
    Loop->>UI: "id author [author]"
    Loop->>UI: "option [options list]"
    Loop->>UI: "uciok"
    
    UI->>Loop: "isready"
    Loop->>Engine: EnsureReady()
    Engine->>Loop: "ready"
    Loop->>UI: "readyok"
    
    UI->>Loop: "position [fen/startpos] moves..."
    Loop->>Engine: SetPosition()
    
    UI->>Loop: "go [parameters]"
    Loop->>Engine: Go()
    Engine->>NN: Evaluate positions
    Engine-->>UI: "info [thinking information]"
    Engine->>Loop: BestMove
    Loop->>UI: "bestmove [move] ponder [ponder]"
```

Sources: [src/chess/uciloop.cc:182-190](), [src/chess/uciloop.cc:200-218](), [src/engine.cc:209-235]()

## UCI Protocol Implementation Architecture

The UCI implementation in Lc0 is organized around several key classes that work together to handle communication and process commands.

```mermaid
classDiagram
    class "UciLoop" {
        +ProcessLine(line)
        +DispatchCommand(command, params)
    }
    
    class "StringUciResponder" {
        <<abstract>>
        +OutputBestMove(info)
        +OutputThinkingInfo(infos)
        +SendRawResponse(response)
        +SendRawResponses(responses)
    }
    
    class "StdoutUciResponder" {
        +SendRawResponses(responses)
    }
    
    class "EngineControllerBase" {
        <<interface>>
        +EnsureReady()
        +NewGame()
        +SetPosition(fen, moves)
        +Go(params)
        +PonderHit()
        +Stop()
        +RegisterUciResponder(responder)
        +UnregisterUciResponder(responder)
    }
    
    class "Engine" {
        +EnsureReady()
        +NewGame()
        +SetPosition(fen, moves)
        +Go(params)
        +PonderHit()
        +Stop()
    }
    
    class "UciPonderForwarder" {
        +OutputBestMove(info)
        +OutputThinkingInfo(infos)
    }
    
    class "GoParams" {
        +wtime
        +btime
        +winc
        +binc
        +movestogo
        +depth
        +nodes
        +movetime
        +infinite
        +searchmoves
        +ponder
    }
    
    StringUciResponder <|-- StdoutUciResponder
    EngineControllerBase <|-- Engine
    UciLoop o-- StringUciResponder
    UciLoop o-- EngineControllerBase
    Engine *-- UciPonderForwarder
    UciPonderForwarder --|> UciResponder
    UciLoop -- GoParams
```

Sources: [src/chess/uciloop.h:42-126](), [src/engine.h:40-87](), [src/chess/callbacks.h:143-148](), [src/engine.cc:91-145]()

## Command Processing Flow

When a UCI command is received, it goes through several processing steps:

1. The `UciLoop` class receives the command text via `ProcessLine`.
2. The command is parsed into a command name and parameter map using `ParseCommand` [src/chess/uciloop.cc:85-136]().
3. The appropriate method is called on the `EngineControllerBase` object within `DispatchCommand` [src/chess/uciloop.cc:179-218]().
4. The engine processes the command and may generate responses.
5. Responses are sent back through the `StringUciResponder` [src/chess/uciloop.h:57-74]().

```mermaid
flowchart TD
    A["Receive UCI Command"] --> B["ParseCommand()"]
    B --> C{"DispatchCommand()"}
    
    C -->|"uci"| D["SendId()"]
    C -->|"isready"| E["EnsureReady()"]
    C -->|"setoption"| F["OptionsParser::SetUciOption()"]
    C -->|"ucinewgame"| G["NewGame()"]
    C -->|"position"| H["SetPosition()"]
    C -->|"go"| I["Go()"]
    C -->|"stop"| J["Stop()"]
    C -->|"ponderhit"| K["PonderHit()"]
    C -->|"quit"| L["Return false"]
    
    D --> M["Send uciok"]
    E --> N["Send readyok"]
    I --> O["Output thinking info"]
    I --> P["Output bestmove"]
```

Sources: [src/chess/uciloop.cc:85-136](), [src/chess/uciloop.cc:179-218]()

## Supported UCI Commands

Lc0 supports the standard UCI protocol commands defined in `kKnownCommands` [src/chess/uciloop.cc:67-83]():

| Command | Description | Implementation |
|---------|-------------|----------------|
| `uci` | Initialize the UCI protocol | `uci_responder_->SendId()` [src/chess/uciloop.cc:183]() |
| `isready` | Check if engine is ready | `engine_->EnsureReady()` [src/chess/uciloop.cc:189]() |
| `setoption` | Set engine option | `options_->SetUciOption(...)` [src/chess/uciloop.cc:195]() |
| `ucinewgame` | Prepare for a new game | `engine_->NewGame()` [src/chess/uciloop.cc:199]() |
| `position` | Set the current position | `engine_->SetPosition(...)` [src/chess/uciloop.cc:209]() |
| `go` | Start searching | `engine_->Go(params)` [src/chess/uciloop.cc:213]() |
| `stop` | Stop searching | `engine_->Stop()` [src/chess/uciloop.cc:215]() |
| `ponderhit` | Opponent played expected move | `engine_->PonderHit()` [src/chess/uciloop.cc:217]() |
| `quit` | Terminate the engine | Returns `false` to exit loop [src/chess/uciloop.cc:218]() |

Sources: [src/chess/uciloop.cc:67-83](), [src/chess/uciloop.cc:179-218]()

## Go Parameters

The `go` command parameters are encapsulated in the `GoParams` struct:

```mermaid
classDiagram
    class "GoParams" {
        +wtime: std::optional<int64_t>
        +btime: std::optional<int64_t>
        +winc: std::optional<int64_t>
        +binc: std::optional<int64_t>
        +movestogo: std::optional<int>
        +depth: std::optional<int>
        +mate: std::optional<int>
        +nodes: std::optional<int>
        +movetime: std::optional<int64_t>
        +infinite: bool
        +searchmoves: std::vector<std::string>
        +ponder: bool
    }
```

Sources: [src/chess/uciloop.h:42-55]()

## Response Handling

Lc0 sends responses via the `UciResponder` interface [src/chess/callbacks.h:143-148]().

### Thinking Information
Sent periodically during search using the `info` command. The `ThinkingInfo` struct contains metrics like `nps` (nodes per second), `eps` (evaluations per second), and `wdl` (win/draw/loss) [src/chess/callbacks.h:58-102]().

### Best Move
Sent after search completion. `BestMoveInfo` includes the selected move and optionally a `ponder` move [src/chess/callbacks.h:43-55]().

Sources: [src/chess/callbacks.h:43-102](), [src/chess/callbacks.h:143-148]()

## Pondering Implementation

Pondering (thinking on the opponent's time) is managed by `Engine` and a specialized `UciPonderForwarder` [src/engine.cc:91-145]().

When pondering, the engine typically searches a position as if the opponent has already made a specific move. The `UciPonderForwarder` intercepts thinking info to adjust depths and scores to be from the correct perspective [src/engine.cc:102-126]().

```mermaid
flowchart TD
    A["Go command with ponder=true"] --> B["Engine::Go()"]
    B --> C["InitializeSearchPosition(true)"]
    C --> D["Set up position for ponder"]
    D --> E["Start search"]
    
    F["ponderhit command"] --> G["Engine::PonderHit()"]
    G --> H["Stop ponder search"]
    H --> I["Start normal search with current position"]
    
    J["UciPonderForwarder"] --> K["OutputThinkingInfo()"]
    K --> L{"Is pondering?"}
    L -->|"Yes"| M["Adjust depth/score/WDL perspective"]
    L -->|"No"| N["Forward thinking info unchanged"]
```

Sources: [src/engine.cc:91-145](), [src/engine.h:84-86]()

## Extension Features

Lc0 implements several UCI extensions to provide more data to modern GUIs:

*   **UCI_Chess960**: Enables king-takes-rook castling notation [src/chess/uciloop.cc:48-52]().
*   **UCI_ShowWDL**: Outputs Win/Draw/Loss probabilities [src/chess/uciloop.cc:53-56]().
*   **UCI_ShowEPS**: Outputs neural network evaluations per second [src/chess/uciloop.cc:57-61]().
*   **UCI_ShowMovesLeft**: Outputs estimated moves remaining in the game [src/chess/uciloop.cc:62-65]().

Sources: [src/chess/uciloop.cc:48-65]()

## Integration with Engine

The `UciLoop` communicates with the `Engine` via the `EngineControllerBase` interface [src/chess/uciloop.h:76-101](). The `Engine` class handles the transition from UCI commands to actual MCTS search operations, including:

*   **UpdateBackendConfig**: Dynamically switching or reconfiguring neural network backends [src/engine.cc:164-178]().
*   **EnsureSyzygyTablebasesLoaded**: Loading Syzygy paths provided via UCI options [src/engine.cc:180-198]().
*   **SetPosition**: Converting FEN and move strings into internal `GameState` objects [src/engine.cc:74-88]().

Sources: [src/engine.cc:74-198](), [src/engine.h:40-58]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FLAGS.md](FLAGS.md)
- [src/utils/configfile.cc](src/utils/configfile.cc)
- [src/utils/configfile.h](src/utils/configfile.h)
- [src/utils/optionsdict.cc](src/utils/optionsdict.cc)
- [src/utils/optionsdict.h](src/utils/optionsdict.h)
- [src/utils/optionsparser.cc](src/utils/optionsparser.cc)
- [src/utils/optionsparser.h](src/utils/optionsparser.h)
- [src/utils/optionsparser_test.cc](src/utils/optionsparser_test.cc)

</details>



## Purpose and Scope

The Configuration System provides a unified framework for handling all configuration parameters in Leela Chess Zero. It manages command-line arguments, UCI protocol options, configuration files, and runtime parameter changes through a type-safe, hierarchical structure. The system supports multiple visibility modes for different user experience levels and contextual parameter organization.

For information about the UCI protocol implementation that uses this configuration system, see [UCI Protocol Implementation]().

## System Architecture

The configuration system consists of four main components that work together to provide flexible parameter management:

- **`OptionsParser`**: The central orchestrator for registering and processing options from all sources. [src/utils/optionsparser.h:40-130]()
- **`OptionsDict`**: A hierarchical, type-safe dictionary that stores the actual values. [src/utils/optionsdict.h:163-268]()
- **`OptionId`**: A descriptor for an option, containing its flags, UCI name, and help text. [src/utils/optionsdict.h:95-147]()
- **`ConfigFile`**: A utility for discovering and parsing persistent configuration files. [src/utils/configfile.h:37-48]()

```mermaid
graph TB
    subgraph "Configuration Sources"
        CommandLine["CommandLine::Arguments()"]
        ConfigFileSrc["ConfigFile::Arguments()"]
        UCI["UCI Protocol Commands"]
    end
    
    subgraph "Core Configuration Classes"
        OptionsParser["OptionsParser"]
        OptionsDict["OptionsDict"]
        OptionId["OptionId"]
    end
    
    subgraph "Option Types"
        StringOption["StringOption"]
        IntOption["IntOption"] 
        FloatOption["FloatOption"]
        BoolOption["BoolOption"]
        ButtonOption["ButtonOption"]
        ChoiceOption["ChoiceOption"]
    end
    
    subgraph "Storage Structure"
        DefaultsDict["defaults_ (OptionsDict)"]
        ValuesDict["values_ (OptionsDict)"]
        Subdicts["Contextual Subdictionaries"]
    end
    
    CommandLine --> OptionsParser
    ConfigFileSrc --> OptionsParser
    UCI --> OptionsParser
    
    OptionsParser --> OptionsDict
    OptionsParser --> OptionId
    
    OptionsParser --> StringOption
    OptionsParser --> IntOption
    OptionsParser --> FloatOption
    OptionsParser --> BoolOption
    OptionsParser --> ButtonOption
    OptionsParser --> ChoiceOption
    
    OptionsDict --> DefaultsDict
    OptionsDict --> ValuesDict
    OptionsDict --> Subdicts
    
    StringOption --> OptionsDict
    IntOption --> OptionsDict
    FloatOption --> OptionsDict
    BoolOption --> OptionsDict
    ButtonOption --> OptionsDict
    ChoiceOption --> OptionsDict
```

Sources: [src/utils/optionsparser.h:40-130](), [src/utils/optionsdict.h:163-268](), [src/utils/configfile.h:37-48]()

## Option Type Hierarchy

The system supports six distinct option types, each inheriting from `OptionsParser::Option` [src/utils/optionsparser.h:44-81](). Each type implements specific validation and string conversion logic.

| Class | Value Type | Features |
|-------|------------|----------|
| `StringOption` | `std::string` | Basic text parameters. [src/utils/optionsparser.h:132-149]() |
| `IntOption` | `int` | Range validation via `min_` and `max_`. [src/utils/optionsparser.h:151-172]() |
| `FloatOption` | `float` | Range validation via `min_` and `max_`. [src/utils/optionsparser.h:174-194]() |
| `BoolOption` | `bool` | Supports `--flag` and `--no-flag` syntax. [src/utils/optionsparser.h:196-214]() |
| `ButtonOption` | `Button` | Maps to UCI `button` type; triggers an action. [src/utils/optionsparser.h:216-231]() |
| `ChoiceOption` | `std::string` | Restricts values to a specific `choices_` vector. [src/utils/optionsparser.h:233-252]() |

```mermaid
graph TB
    subgraph "OptionsParser::Option Base Class"
        BaseOption["Option (Abstract)"]
    end
    
    subgraph "Concrete Option Types"
        StringOption["StringOption"]
        IntOption["IntOption"]
        FloatOption["FloatOption"]
        BoolOption["BoolOption"]
        ButtonOption["ButtonOption"]
        ChoiceOption["ChoiceOption"]
    end
    
    subgraph "Processing Methods"
        ProcessLongFlag["ProcessLongFlag()"]
        ProcessShortFlag["ProcessShortFlag()"]
        ProcessShortFlagWithValue["ProcessShortFlagWithValue()"]
        SetValue["SetValue()"]
        GetOptionString["GetOptionString()"]
    end
    
    BaseOption --> StringOption
    BaseOption --> IntOption
    BaseOption --> FloatOption
    BaseOption --> BoolOption
    BaseOption --> ButtonOption
    BaseOption --> ChoiceOption
    
    StringOption --> ProcessLongFlag
    IntOption --> SetValue
    BoolOption --> ProcessShortFlag
    ChoiceOption --> GetOptionString
```

Sources: [src/utils/optionsparser.h:132-252](), [src/utils/optionsparser.cc:287-660]()

## Configuration Processing Flow

The system processes configuration from multiple sources in a specific order, with later sources (like command-line flags) overriding earlier ones (like config files).

1.  **Initialization**: `ConfigFile::PopulateOptions` adds the `--config` flag to the parser [src/utils/configfile.cc:52-54]().
2.  **Discovery**: `ConfigFile::Init()` searches for `lc0.config` in the binary directory, user config directory, and system paths [src/utils/configfile.cc:108-122]().
3.  **Parsing**: `ProcessAllFlags()` executes `ProcessFlags` first for the config file and then for the command line [src/utils/optionsparser.cc:116-119]().
4.  **Application**: Flags are mapped to `Option` objects via `FindOptionByLongFlag` or `FindOptionByShortFlag` and applied to the `OptionsDict` [src/utils/optionsparser.cc:140-195]().

Sources: [src/utils/optionsparser.cc:116-200](), [src/utils/configfile.cc:83-96]()

## OptionsDict Storage Architecture

The `OptionsDict` class provides a hierarchical storage system. It uses a template-based multi-inheritance from `TypeDict<T>` to store different types in separate `std::unordered_map` structures [src/utils/optionsdict.h:163-167]().

Values are wrapped in a `V<T>` structure which tracks usage via an `std::atomic<bool> was_read_since_last_set_` [src/utils/optionsdict.h:45-77](). This allows the engine to detect unused or misspelled options.

```mermaid
graph TB
    subgraph "OptionsDict Storage"
        OptionsDict["OptionsDict"]
        ParentDict["parent_ (const OptionsDict*)"]
        Subdicts["subdicts_ (std::map<std::string, OptionsDict>)"]
    end
    
    subgraph "Key Resolution Logic"
        Get["Get<T>(key)"]
        OwnGet["OwnGet<T>(key)"]
        Set["Set<T>(key, value)"]
    end
    
    OptionsDict --> ParentDict
    OptionsDict --> Subdicts
    OptionsDict --> Get
    
    Get -- "If not found" --> ParentDict
    Get -- "If found" --> V["V<T> Wrapper"]
    V --> AtomicFlag["was_read_since_last_set_ = true"]
```

Sources: [src/utils/optionsdict.h:42-93](), [src/utils/optionsdict.h:163-267](), [src/utils/optionsdict.cc:39-78]()

## Option Visibility System

Options are assigned a `VisibilityMask` to control their exposure in UCI or help menus [src/utils/optionsdict.h:103-108]().

| Visibility Mode | Description | Trigger |
|-----------------|-------------|---------|
| `kSimpleMode` | Minimal options | Binary name contains "simple" |
| `kNormalMode` | Standard options | Default |
| `kProMode` | Advanced/Hidden options | Binary name contains "pro" or `--show-hidden` |

Sources: [src/utils/optionsdict.h:95-147](), [src/utils/optionsparser.cc:123-133]()

## Contextual Configuration

Contexts allow parameters to be grouped (e.g., `backend.minibatch-size`). The `OptionsParser` traverses the `OptionsDict` hierarchy using dot notation in `GetMutableOptions` [src/utils/optionsparser.cc:98-105]().

The `OptionsDict` supports a nested structure where each `OptionsDict` can contain `subdicts_` [src/utils/optionsdict.h:265](). This is heavily used by neural network backends to receive their specific configuration parameters.

Sources: [src/utils/optionsparser.cc:98-114](), [src/utils/optionsdict.cc:39-78]()

## Configuration File Processing

The `ConfigFile` class parses files where each line is treated as a command-line flag. It supports:
-   **Comments**: Lines starting with `#` are ignored [src/utils/configfile.cc:142]().
-   **Implicit Prefixes**: If a line doesn't start with `-` or `--`, the parser automatically adds `--` [src/utils/configfile.cc:146-148]().
-   **Discovery**: It checks multiple directories, including `CommandLine::BinaryDirectory()` and system-specific config paths [src/utils/configfile.cc:109-116]().

Sources: [src/utils/configfile.cc:58-160](), [src/utils/configfile.h:37-58]()

## Integration with Other Systems

| Integration Point | Description | Key Methods |
|-------------------|-------------|-------------|
| **UCI Protocol** | Exposes options as UCI parameters | `ListOptionsUci()`, `SetUciOption()` [src/utils/optionsparser.cc:51-72]() |
| **Command Line** | Processes startup arguments | `ProcessAllFlags()`, `CommandLine::Arguments()` [src/utils/optionsparser.cc:116-119]() |
| **Help System** | Generates formatted help output | `ShowHelp()`, `FormatFlag()` [src/utils/optionsparser.cc:207-255]() |
| **Validation** | Ensures parameter correctness | `ValidateIntString()`, `ValidateFloatString()` [src/utils/optionsparser.cc:365-375]() |

Sources: [src/utils/optionsparser.cc:51-72](), [src/utils/optionsparser.cc:257-285](), [src/utils/optionsparser.h:95-116]()

---

# Page: Chess Representation

# Chess Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chess/bitboard.h](src/chess/bitboard.h)
- [src/chess/board.cc](src/chess/board.cc)
- [src/chess/board.h](src/chess/board.h)
- [src/chess/board_test.cc](src/chess/board_test.cc)
- [src/chess/gamestate.cc](src/chess/gamestate.cc)
- [src/chess/gamestate.h](src/chess/gamestate.h)
- [src/chess/position_test.cc](src/chess/position_test.cc)
- [src/chess/types.h](src/chess/types.h)
- [src/search/artifacts.h](src/search/artifacts.h)
- [src/search/register.cc](src/search/register.cc)
- [src/syzygy/syzygy.cc](src/syzygy/syzygy.cc)
- [src/syzygy/syzygy.h](src/syzygy/syzygy.h)
- [src/syzygy/syzygy_test.cc](src/syzygy/syzygy_test.cc)
- [src/utils/bititer.h](src/utils/bititer.h)

</details>



## Purpose and Scope

This document describes how chess positions, boards, and moves are represented internally in the lc0 codebase. It covers the core data structures used throughout the engine: `BitBoard`, `ChessBoard`, `Position`, and `PositionHistory`. 

For detailed information about move generation algorithms and magic bitboards, see [Bitboards and Move Generation](#4.1). For neural network input encoding formats and position history management, see [Position Encoding and History](#4.2). For endgame tablebase integration, see [Syzygy Tablebase Integration](#4.3).

## Core Data Structures

The chess representation system is built around a hierarchy of classes that efficiently encode board state, game history, and move information.

### Class Hierarchy and Relationships

```mermaid
graph TB
    BitBoard["BitBoard<br/>(bitboard.h:43-162)"]
    ChessBoard["ChessBoard<br/>(board.h:61-255)"]
    Position["Position<br/>(position.h:38-90)"]
    PositionHistory["PositionHistory<br/>(position.h:99-159)"]
    Move["Move<br/>(types.h:139-182)"]
    GameState["GameState<br/>(gamestate.h:38-46)"]
    
    ChessBoard -->|"contains multiple"| BitBoard
    ChessBoard -->|"stores"| Castlings["Castlings<br/>(board.h:123-207)"]
    Position -->|"contains"| ChessBoard
    Position -->|"stores metadata"| MetaData["rule50_ply_<br/>repetitions_<br/>ply_count_"]
    PositionHistory -->|"vector of"| Position
    ChessBoard -->|"generates"| Move
    GameState -->|"manages"| Position
    GameState -->|"stores"| Move
    
    style BitBoard fill:#f9f9f9
    style ChessBoard fill:#f9f9f9
    style Position fill:#f9f9f9
    style PositionHistory fill:#f9f9f9
```

**Sources:** [src/chess/bitboard.h:43-162](), [src/chess/board.h:61-255](), [src/chess/position.h:38-159](), [src/chess/types.h:139-182](), [src/chess/gamestate.h:38-46]()

### BitBoard: 64-bit Piece Representation

The `BitBoard` class wraps a 64-bit unsigned integer where each bit represents one square on the chessboard. Bit 0 corresponds to square a1, bit 7 to h1, bit 8 to a2, and bit 63 to h8.

| Property | Description | Implementation |
|----------|-------------|----------------|
| Storage | Single `uint64_t` | [src/chess/bitboard.h:161]() |
| Square Encoding | a1=0, h1=7, a2=8, h8=63 | [src/chess/bitboard.h:41-42]() |
| Operations | Set, reset, get, count, intersect | [src/chess/bitboard.h:88-104]() |
| Iteration | `BitIterator` for set bits | [src/chess/bitboard.h:115-117]() |
| Transformations | Mirror, flip, transpose | [src/chess/bitboard.h:106-107]() |

**Sources:** [src/chess/bitboard.h:43-162]()

### ChessBoard: Complete Position Representation

The `ChessBoard` class maintains the complete state of a chess position using multiple bitboards and additional metadata.

```mermaid
graph LR
    ChessBoard["ChessBoard"]
    
    ChessBoard --> our_pieces_["our_pieces_<br/>(BitBoard)"]
    ChessBoard --> their_pieces_["their_pieces_<br/>(BitBoard)"]
    ChessBoard --> rooks_["rooks_<br/>(BitBoard)"]
    ChessBoard --> bishops_["bishops_<br/>(BitBoard)"]
    ChessBoard --> pawns_["pawns_<br/>(BitBoard)"]
    ChessBoard --> our_king_["our_king_<br/>(Square)"]
    ChessBoard --> their_king_["their_king_<br/>(Square)"]
    ChessBoard --> castlings_["castlings_<br/>(Castlings)"]
    ChessBoard --> flipped_["flipped_<br/>(bool)"]
    
    style ChessBoard fill:#f9f9f9
```

**Sources:** [src/chess/board.h:231-255]()

### Piece Encoding Strategy

Pieces are stored using overlapping bitboards to minimize memory usage:

| Piece Type | Bitboard Combination |
|------------|---------------------|
| Pawns | `pawns_ & kPawnMask` |
| Knights | `(our_pieces_ \| their_pieces_) - pawns() - kings - rooks_ - bishops_` |
| Bishops | `bishops_ - rooks_` |
| Rooks | `rooks_ - bishops_` |
| Queens | `rooks_ & bishops_` |
| Kings | `our_king_` and `their_king_` squares |

This encoding allows queens to be represented implicitly by setting both the rook and bishop bits for the same square.

**Sources:** [src/chess/board.h:211-224]()

## Board Mirroring Convention

A critical design decision in lc0 is that the board is **always represented from the perspective of the player to move**. When it's Black's turn, the entire board is mirrored so that Black's pieces occupy the "our" bitboards and appear on ranks 1-2 (as if Black were playing from the bottom).

```mermaid
graph TB
    subgraph "White to Move"
        W1["Rank 8: Black pieces (their_pieces_)"]
        W2["Rank 7-2: "]
        W3["Rank 1: White pieces (our_pieces_)"]
    end
    
    subgraph "Black to Move (After Mirror)"
        B1["Rank 8: White pieces (their_pieces_)"]
        B2["Rank 7-2: "]
        B3["Rank 1: Black pieces (our_pieces_)"]
    end
    
    subgraph "Mirror Operation"
        MirrorFunc["ChessBoard::Mirror()<br/>(board.cc:57-69)"]
    end
    
    W1 --> MirrorFunc
    W3 --> MirrorFunc
    MirrorFunc --> B1
    MirrorFunc --> B3
```

**Key Points:**
- The `flipped_` flag indicates if the board has been mirrored (true = Black to move) [src/chess/board.h:254]()
- `Mirror()` method swaps `our_pieces_` with `their_pieces_` and flips all bitboards [src/chess/board.cc:57-69]()
- Kings are also swapped and their positions flipped [src/chess/board.cc:64-66]()
- This simplifies move generation and neural network encoding since both always work from the same perspective.

**Sources:** [src/chess/board.cc:57-69](), [src/chess/board.h:254]()

## Position and Game State Management

### Position Class

The `Position` class wraps a `ChessBoard` with additional game state information required for proper chess rules:

| Field | Type | Purpose |
|-------|------|---------|
| `us_board_` | `ChessBoard` | The board from perspective of player to move |
| `rule50_ply_` | `int` | Half-moves since last pawn move or capture |
| `repetitions_` | `int` | Number of times this position appeared before |
| `cycle_length_` | `int` | Half-moves since previous repetition |
| `ply_count_` | `int` | Total half-moves since game start |

**Sources:** [src/chess/position.h:78-90]()

### PositionHistory Class

`PositionHistory` maintains a vector of `Position` objects representing the game history. This is essential for detecting threefold repetition and tracking the 50-move rule.

```mermaid
sequenceDiagram
    participant Game
    participant PosHistory as PositionHistory
    participant Pos as Position
    participant Board as ChessBoard
    
    Game->>PosHistory: Reset(board, rule50, gameply)
    PosHistory->>Pos: Create initial Position
    
    loop Each Move
        Game->>PosHistory: Append(move)
        PosHistory->>Pos: Position(parent, move)
        Pos->>Board: ApplyMove(move)
        Pos->>Board: Mirror()
        PosHistory->>PosHistory: ComputeLastMoveRepetitions()
        Note over PosHistory: Updates repetition count
    end
    
    Game->>PosHistory: ComputeGameResult()
    PosHistory-->>Game: GameResult
```

**Sources:** [src/chess/position.cc:94-130](), [src/chess/position.h:99-159]()

## FEN String Parsing and Generation

The system supports Forsyth-Edwards Notation (FEN) for position initialization:

**Parsing Flow:**
1. `ChessBoard::SetFromFen()` parses FEN string into board state [src/chess/board.cc:977-1064]().
2. Handles piece placement, side to move, castling rights, en passant, and counters.
3. Supports partial FEN strings with defaults [src/chess/board_test.cc:46-68]().
4. Validates piece positions (e.g., no pawns on rank 1 or 8) [src/chess/board_test.cc:30-35]().

**Generation:**
1. `BoardToFen()` converts `ChessBoard` to FEN piece placement and state.
2. `PositionToFen()` adds rule50 and move number from `Position` [src/chess/position.cc:151-157]().

**Sources:** [src/chess/board.cc:977-1064](), [src/chess/position.cc:151-157](), [src/chess/board_test.cc:30-68]()

## Move Representation

Moves are represented by the `Move` class (defined in `types.h`) which encodes:
- Source square (`from`)
- Destination square (`to`)
- Special move flags (castling, en passant, promotion)
- Promotion piece type (if applicable)

The encoding is designed to fit compactly while supporting all chess move types. For example, `Move::WhiteCastling` takes the king and rook files as arguments [src/chess/types.h:150-152]().

**Sources:** [src/chess/types.h:139-182](), [src/chess/board.cc:596-726]()

## Magic Bitboards for Move Generation

Move generation for sliding pieces (rooks, bishops, queens) uses magic bitboards.

**Initialization:** `InitializeMagicBitboards()` builds attack tables at startup [src/chess/board.h:40]().

**Key Components:**
| Component | Description |
|-----------|-------------|
| `kRookAttacks` | Pre-computed rook attacks per square |
| `kBishopAttacks` | Pre-computed bishop attacks per square |
| `kKnightAttacks` | Pre-computed knight attacks per square |

The system supports both traditional magic bitboards and modern PEXT instruction when available [src/chess/board.cc:41-44]().

**Sources:** [src/chess/board.cc:40-148](), [src/chess/board.h:40]()

## Endgame Tablebase Integration

Lc0 integrates Syzygy tablebases via the `SyzygyTablebase` class.

| Feature | Implementation |
|---------|----------------|
| WDL Probing | `probe_wdl(pos, result)` [src/syzygy/syzygy.h:78]() |
| DTZ Probing | `probe_dtz(pos, result)` [src/syzygy/syzygy.h:83]() |
| Root Probing | `root_probe(pos, ...)` [src/syzygy/syzygy.h:92]() |

For details, see [Syzygy Tablebase Integration](#4.3).

**Sources:** [src/syzygy/syzygy.h:61-110](), [src/syzygy/syzygy.cc:185-225]()

## En Passant Encoding

En passant state is encoded within the `pawns_` bitboard using ranks 1 and 8 (which cannot normally contain pawns):
- A bit set on rank 1 indicates an en passant target for "ours".
- A bit set on rank 8 indicates an en passant target for "theirs".
- The `kPawnMask` (0x00FFFFFFFFFFFF00ULL) is used to filter real pawns from these flags [src/chess/board.cc:53]().

**Sources:** [src/chess/board.cc:53](), [src/chess/board.h:246-249]()

---

# Page: Bitboards and Move Generation

# Bitboards and Move Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chess/bitboard.h](src/chess/bitboard.h)
- [src/chess/board.cc](src/chess/board.cc)
- [src/chess/board.h](src/chess/board.h)
- [src/chess/board_test.cc](src/chess/board_test.cc)
- [src/chess/position_test.cc](src/chess/position_test.cc)
- [src/chess/types.h](src/chess/types.h)
- [src/syzygy/syzygy.cc](src/syzygy/syzygy.cc)
- [src/syzygy/syzygy.h](src/syzygy/syzygy.h)
- [src/syzygy/syzygy_test.cc](src/syzygy/syzygy_test.cc)
- [src/utils/bititer.h](src/utils/bititer.h)

</details>



## Purpose and Scope

This document describes the bitboard implementation and move generation pipeline in Leela Chess Zero (lc0). Bitboards are the fundamental data structure for board representation, providing efficient storage and high-performance move generation through bitwise parallelism. This page covers the `BitBoard` class, magic bitboard initialization for sliding pieces, and the multi-stage move generation process (pseudolegal and legal).

For information about how positions are encoded for neural network input, see [Position Encoding and History](4.2).

## Bitboard Representation

A bitboard is a 64-bit integer (`uint64_t`) where each bit corresponds to a square on the chess board. In lc0, bit 0 represents square **a1**, and bit 63 represents square **h8**.

```mermaid
graph TD
    subgraph "Bitboard Square Indexing"
        A8["a8 (56)"] --- B8["b8 (57)"] --- C8["c8 (58)"] --- D8["d8 (59)"] --- E8["e8 (60)"] --- F8["f8 (61)"] --- G8["g8 (62)"] --- H8["h8 (63)"]
        A7["a7 (48)"] --- B7["b7 (49)"] --- C7["c7 (50)"] --- D7["d7 (51)"] --- E7["e7 (52)"] --- F7["f7 (53)"] --- G7["g7 (54)"] --- H7["h7 (55)"]
        A6["a6 (40)"] --- B6["b6 (41)"] --- C6["c6 (42)"] --- D6["d6 (43)"] --- E6["e6 (44)"] --- F6["f6 (45)"] --- G6["g6 (46)"] --- H6["h6 (47)"]
        A5["a5 (32)"] --- B5["b5 (33)"] --- C5["c5 (34)"] --- D5["d5 (35)"] --- E5["e5 (36)"] --- F5["f5 (37)"] --- G5["g5 (38)"] --- H5["h5 (39)"]
        A4["a4 (24)"] --- B4["b4 (25)"] --- C4["c4 (26)"] --- D4["d4 (27)"] --- E4["e4 (28)"] --- F4["f4 (29)"] --- G4["g4 (30)"] --- H4["h4 (31)"]
        A3["a3 (16)"] --- B3["b3 (17)"] --- C3["c3 (18)"] --- D3["d3 (19)"] --- E3["e3 (20)"] --- F3["f3 (21)"] --- G3["g3 (22)"] --- H3["h3 (23)"]
        A2["a2 (8)"] --- B2["b2 (9)"] --- C2["c2 (10)"] --- D2["d2 (11)"] --- E2["e2 (12)"] --- F2["f2 (13)"] --- G2["g2 (14)"] --- H2["h2 (15)"]
        A1["a1 (0)"] --- B1["b1 (1)"] --- C1["c1 (2)"] --- D1["d1 (3)"] --- E1["e1 (4)"] --- F1["f1 (5)"] --- G1["g1 (6)"] --- H1["h1 (7)"]
    end
```

Sources: [src/chess/bitboard.h:40-43](), [src/chess/types.h:109-130]().

### BitBoard Class and Operations

The `BitBoard` class encapsulates the 64-bit integer and provides optimized methods for bit manipulation.

```mermaid
classDiagram
    class BitBoard {
        -uint64_t board_
        +count() int
        +count_few() int
        +set(Square square) void
        +reset(Square square) void
        +get(Square square) bool
        +Mirror() void
        +intersects(BitBoard other) bool
        +begin() Iterator
    }
    class BitIterator {
        -uint64_t value_
        +operator++()
        +operator*() Square
    }
    BitBoard ..> BitIterator : provides
```

| Operation | Description | Implementation |
|-----------|-------------|----------------|
| `count()` | Population count | Uses `__builtin_popcountll` or `_mm_popcnt_u64` [src/chess/bitboard.h:55-69]() |
| `count_few()` | Sparse bit count | Optimized loop for < 4 bits if hardware POPCNT is missing [src/chess/bitboard.h:74-86]() |
| `Mirror()` | Vertical flip | Uses `ReverseBytesInBytes` [src/chess/bitboard.h:107](), [src/utils/bititer.h:73-78]() |
| `begin()` | Iteration | Returns a `BitIterator` starting at the lowest set bit [src/chess/bitboard.h:112-117]() |

Sources: [src/chess/bitboard.h:43-162](), [src/utils/bititer.h:37-110]().

## Attack Computation

Lc0 uses a combination of precomputed tables for non-sliding pieces and Magic Bitboards for sliding pieces.

### Non-Sliding Pieces
Attacks for Kings and Knights are stored in static arrays `kKingAttacks` and `kKnightAttacks`. These are indexed by the square index (0-63).
- **King Attacks**: 8 possible directions [src/chess/board.cc:72-73](), [src/chess/board.cc:154-219]().
- **Knight Attacks**: "L" shaped moves [src/chess/board.cc:130-153]().

### Sliding Pieces (Magic Bitboards)
For Rooks and Bishops, the engine uses **Magic Bitboards** to handle occupancy.
1. **Masking**: Occupancy is masked for the relevant file/rank or diagonal [src/chess/board.cc:82-128]().
2. **Hashing**: The masked occupancy is multiplied by a "magic" constant and right-shifted to produce an index into a precomputed attack table.
3. **Initialization**: `InitializeMagicBitboards()` computes these tables at startup [src/chess/board.h:40]().

Sources: [src/chess/board.cc:71-153](), [src/chess/board.h:39-40]().

## Move Generation Pipeline

Move generation is split into two phases: **Pseudolegal** generation (fast, ignores checks) and **Legal** filtering (ensures the king is safe).

### Pseudolegal Move Generation
The `GeneratePseudolegalMoves()` function iterates through piece-specific bitboards to generate moves.

```mermaid
flowchart TD
    Start["GeneratePseudolegalMoves()"] --> Pawns["Generate Pawn Moves (Push, Capture, EP)"]
    Pawns --> Knights["Generate Knight Moves (kKnightAttacks)"]
    Knights --> Sliding["Generate Sliding Moves (Magic Bitboards)"]
    Sliding --> King["Generate King Moves & Castling"]
    King --> End["Return MoveList"]
```

Sources: [src/chess/board.h:88](), [src/chess/board_test.cc:37-44]().

### Legal Move Generation
Legal move generation uses `KingAttackInfo` to efficiently filter pseudolegal moves.

```mermaid
classDiagram
    class KingAttackInfo {
        +bool double_check_
        +BitBoard pinned_pieces_
        +BitBoard attack_lines_
        +in_check() bool
        +is_pinned(Square) bool
    }
    class ChessBoard {
        +GenerateKingAttackInfo() KingAttackInfo
        +IsLegalMove(Move, KingAttackInfo) bool
        +GenerateLegalMoves() MoveList
    }
    ChessBoard ..> KingAttackInfo : creates
```

**Legality Logic**:
1. **King Moves**: Must not land on a square attacked by the opponent [src/chess/board.h:92-93]().
2. **Double Check**: If `double_check_` is true, only king moves are legal [src/chess/board.h:54]().
3. **Pinned Pieces**: Pieces in `pinned_pieces_` can only move along the ray connecting them to the king [src/chess/board.h:47-49]().
4. **Single Check**: Non-king moves must land on `attack_lines_` (either capturing the checker or blocking the ray) [src/chess/board.h:50-52]().

Sources: [src/chess/board.h:42-57](), [src/chess/board.h:101-104]().

## Implementation Details: ChessBoard Class

The `ChessBoard` class manages the bitboard state and provides the interface for move application and generation.

| Member | Type | Role |
|--------|------|------|
| `our_pieces_` | `BitBoard` | All pieces of the side to move [src/chess/board.h:115]() |
| `their_pieces_` | `BitBoard` | All pieces of the opponent [src/chess/board.h:115]() |
| `pawns_`, `rooks_`, `bishops_` | `BitBoard` | Piece-type specific bitboards (shared by both sides) [src/chess/board.h:116]() |
| `our_king_`, `their_king_` | `Square` | Locations of both kings [src/chess/board.h:117-118]() |
| `flipped_` | `bool` | Perspective flag; lc0 often mirrors the board for Black [src/chess/board.h:60](), [src/chess/board.h:120]() |

### Move Application
`ApplyMove(Move move)` updates the internal bitboards. It returns `true` if the 50-move rule counter should be reset (capture or pawn move).
- **Mirroring**: Lc0 uses a perspective-neutral approach where `Mirror()` is called to swap sides, effectively making the engine always "White" from its own perspective during search [src/chess/board.cc:57-69]().

Sources: [src/chess/board.h:59-122](), [src/chess/board.cc:57-69]().

## Performance Testing (Perft)
The move generator is validated using `Perft` (Performance Test), which recursively counts nodes at specific depths. Lc0 includes test suites for standard positions (Kiwipete, Position 3, etc.) to ensure accuracy [src/chess/board_test.cc:71-111]().

Sources: [src/chess/board_test.cc:71-184]().

---

# Page: Position Encoding and History

# Position Encoding and History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chess/gamestate.cc](src/chess/gamestate.cc)
- [src/chess/gamestate.h](src/chess/gamestate.h)
- [src/chess/pgn.h](src/chess/pgn.h)
- [src/chess/position.cc](src/chess/position.cc)
- [src/chess/position.h](src/chess/position.h)
- [src/neural/encoder.cc](src/neural/encoder.cc)
- [src/neural/encoder.h](src/neural/encoder.h)
- [src/neural/encoder_test.cc](src/neural/encoder_test.cc)
- [src/search/artifacts.h](src/search/artifacts.h)
- [src/search/register.cc](src/search/register.cc)
- [src/utils/cppattributes.h](src/utils/cppattributes.h)
- [src/utils/random.cc](src/utils/random.cc)
- [src/utils/random.h](src/utils/random.h)

</details>



## Purpose and Scope

This document describes how chess positions are represented at the game level and how they are encoded for neural network evaluation. It covers the `Position` and `PositionHistory` classes that track game state and metadata, and the encoding pipeline that transforms position history into input planes for neural network inference.

For low-level board representation using bitboards, see [Bitboards and Move Generation](#4.1). For the neural network backend architecture that consumes these encodings, see [Network Factory and Backend Architecture](#6.1).

## Position Class

The `Position` class [[src/chess/position.h:38-90]]() represents a single chess position with associated game metadata. Unlike `ChessBoard` which only represents piece placement, `Position` includes temporal information about the game.

### Core Components

| Field | Type | Purpose |
|-------|------|---------|
| `us_board_` | `ChessBoard` | Board from the perspective of the player to move |
| `rule50_ply_` | `int` | Half-moves since last capture or pawn move (for 50-move rule) |
| `repetitions_` | `int` | Number of times this position has occurred before |
| `cycle_length_` | `int` | Half-moves since last repetition, or 0 |
| `ply_count_` | `int` | Total half-moves since game start |

**Sources:** [[src/chess/position.h:78-89]]()

### Construction Methods

```cpp
// From parent position and move
Position(const Position& parent, Move m);

// From specific board state
Position(const ChessBoard& board, int rule50_ply, int game_ply);

// From FEN string
static Position FromFen(std::string_view fen);
```

The constructor from parent position [[src/chess/position.cc:40-46]]() applies a move, mirrors the board (switching perspective to the opponent), and increments counters. If the move is "zeroing" (capture or pawn move), it resets `rule50_ply_` to 0.

**Sources:** [[src/chess/position.h:38-46]](), [[src/chess/position.cc:40-56]]()

### Position Hierarchy Diagram

```mermaid
graph TB
    subgraph "Code Entity Space"
    Position["class Position"]
    ChessBoard["class ChessBoard"]
    BitBoards["struct BitBoard"]
    Metadata["rule50_ply_, repetitions_,<br/>ply_count_, cycle_length_"]
    end
    
    Position --> ChessBoard
    Position --> Metadata
    ChessBoard --> BitBoards
    
    Position -->|Hash| HashValue["Hash()<br/>Board + repetitions"]
    Position -->|FEN| PositionToFen["PositionToFen()<br/>Full FEN string"]
```

**Sources:** [[src/chess/position.h:38-90]](), [[src/chess/position.cc:59-67]]()

## PositionHistory Class

The `PositionHistory` class [[src/chess/position.h:99-159]]() manages a sequence of positions representing game history. It handles repetition detection, game result computation, and provides access to historical positions for neural network encoding.

### Data Structure

```cpp
class PositionHistory {
 private:
  std::vector<Position> positions_;
  
 public:
  const Position& Starting() const;  // First position
  const Position& Last() const;      // Current position
  const Position& GetPositionAt(int idx) const;
  int GetLength() const;
};
```

**Sources:** [[src/chess/position.h:99-159]]()

### Key Operations

#### Appending Moves

The `Append` method [[src/chess/position.cc:105-113]]() creates a new position from the last position and a move, then computes repetitions:

```mermaid
graph LR
    LastPos["Last()"]
    NewPos["Position(Last(), m)"]
    ComputeReps["ComputeLastMoveRepetitions()"]
    SetReps["SetRepetitions()"]
    
    LastPos -->|Move m| NewPos
    NewPos --> ComputeReps
    ComputeReps --> SetReps
    SetReps --> NewPos
```

**Sources:** [[src/chess/position.cc:105-113]]()

#### Repetition Detection

The `ComputeLastMoveRepetitions` method [[src/chess/position.cc:115-130]]() walks backward through history to detect position repetitions:

- Only checks positions with the same player to move (steps back by 2)
- Stops early if `rule50_ply < 2` (no repetition possible)
- Returns repetition count and cycle length
- Used for draw detection (2+ repetitions = draw)

**Sources:** [[src/chess/position.cc:115-130]]()

#### Game Result Computation

The `ComputeGameResult` method [[src/chess/position.cc:75-92]]() determines game outcome:

| Condition | Result |
|-----------|--------|
| No legal moves + in check | Checkmate (opponent wins) |
| No legal moves + not in check | Stalemate (draw) |
| No mating material | Draw |
| `rule50_ply >= 100` | Draw by 50-move rule |
| `repetitions >= 2` | Draw by repetition |
| Otherwise | `UNDECIDED` |

**Sources:** [[src/chess/position.cc:75-92]]()

## Neural Network Input Encoding

The encoding pipeline transforms position history into input planes suitable for neural network evaluation. This is the critical interface between the chess engine and the neural network.

### Encoding Pipeline Overview

```mermaid
graph TB
    subgraph "Natural Language Space"
    History["Game History"]
    Format["Network Input Format"]
    end

    subgraph "Code Entity Space"
    EncodeFunc["EncodePositionForNN()"]
    InputPlanes["class InputPlanes"]
    Transform["ChooseTransform()"]
    end
    
    History --> EncodeFunc
    Format --> EncodeFunc
    EncodeFunc --> InputPlanes
    EncodeFunc --> Transform
    
    InputPlanes --> HistoryPlanes["History Planes<br/>0-103: 8 positions × 13 planes"]
    InputPlanes --> AuxPlanes["Auxiliary Planes<br/>104-111: Metadata"]
    
    HistoryPlanes --> OurPieces["Our pieces: P,N,B,R,Q,K<br/>planes 0-5 per position"]
    HistoryPlanes --> TheirPieces["Their pieces: P,N,B,R,Q,K<br/>planes 6-11 per position"]
    HistoryPlanes --> Repetition["Repetition marker<br/>plane 12 per position"]
```

**Sources:** [[src/neural/encoder.cc:134-328]](), [[src/neural/encoder.h:37-40]]()

### Input Plane Structure Constants

```cpp
constexpr int kMoveHistory = 8;          // Positions to encode
constexpr int kPlanesPerBoard = 13;      // Planes per position
constexpr int kAuxPlaneBase = 104;       // Start of auxiliary planes
```

Each of the 8 historical positions uses 13 planes:
- Planes 0-5: Our pieces (pawns, knights, bishops, rooks, queens, king)
- Planes 6-11: Their pieces (same order)
- Plane 12: Repetition indicator (set if position repeated)

**Sources:** [[src/neural/encoder.h:38-40]]()

### Input Format Variants

The encoding supports multiple input formats specified by `pblczero::NetworkFormat::InputFormat`:

| Format | Planes | Key Features |
|--------|--------|--------------|
| `INPUT_CLASSICAL_112_PLANE` | 112 | Legacy format, castling as all-ones planes |
| `INPUT_112_WITH_CASTLING_PLANE` | 112 | Castling indicated by rook positions |
| `INPUT_112_WITH_CANONICALIZATION` | 112 | + Board transformations for symmetry |
| `INPUT_112_WITH_CANONICALIZATION_HECTOPLIES` | 112 | + Rule50 in hectoplies (0-1 range) |
| `INPUT_112_WITH_CANONICALIZATION_V2` | 112 | + Sparse history (only repeated positions) |

**Sources:** [[src/neural/encoder.cc:105-123]]()

### Auxiliary Planes Detail

The 8 auxiliary planes (104-111) encode metadata:

```mermaid
graph TB
    Aux["Auxiliary Planes<br/>104-111"]
    
    Aux --> P104["Plane 104<br/>Queenside castling rooks"]
    Aux --> P105["Plane 105<br/>Kingside castling rooks"]
    Aux --> P106["Plane 106<br/>Unused or en passant"]
    Aux --> P107["Plane 107<br/>Unused"]
    Aux --> P108["Plane 108<br/>Side to move or en passant"]
    Aux --> P109["Plane 109<br/>Rule50 counter"]
    Aux --> P110["Plane 110<br/>Unused or Armageddon flag"]
    Aux --> P111["Plane 111<br/>All ones (edge detection)"]
```

**Format-specific encoding:**

**Classical Format** [[src/neural/encoder.cc:155-167]]():
- Planes 104-107: All-ones if castling rights exist
- Plane 108: All-ones if black to move

**Castling Plane Format** [[src/neural/encoder.cc:170-203]]():
- Planes 104-105: Bitboard positions of rooks with castling rights
- Plane 108: All-zeros (white always encodes as to-move)

**Canonical Format** [[src/neural/encoder.cc:209-223]]():
- Planes 104-105: Rook positions (as above)
- Plane 108: En passant squares
- Plane 110: Side-to-move indicator (for Armageddon variants)

**Sources:** [[src/neural/encoder.cc:148-229]]()

### History Encoding Loop

```mermaid
graph TB
    Start["Start with current position"]
    Loop["Loop i = 0 to min(history_planes, 8)"]
    GetPos["Get position at index<br/>history_idx = size - 1 - i"]
    CheckStop["Check stop conditions"]
    Mirror["Mirror board if flip needed"]
    EncodePieces["Encode piece bitboards<br/>to planes base + i*13 + 0..11"]
    EncodeRep["Set repetition plane<br/>if repetitions >= 1"]
    Continue["Continue to next position"]
    
    Start --> Loop
    Loop --> GetPos
    GetPos --> CheckStop
    CheckStop -->|Stop early?| End["End loop"]
    CheckStop -->|Continue| Mirror
    Mirror --> EncodePieces
    EncodePieces --> EncodeRep
    EncodeRep --> Continue
    Continue --> Loop
```

**Early stopping conditions** [[src/neural/encoder.cc:242-269]]():
1. Castling rights changed (canonical format only)
2. En passant in non-current position (canonical format only)
3. Empty history and `fill_empty_history == NO`
4. Start position and `fill_empty_history == FEN_ONLY`
5. `rule50_ply == 0` (irreversible move, no prior repetitions possible)

**Sources:** [[src/neural/encoder.cc:230-308]]()

### Encoding Example: Piece Planes

For each historical position `i`, piece planes are encoded [[src/neural/encoder.cc:276-288]]():

```cpp
const int base = i * kPlanesPerBoard;
result[base + 0].mask = (board.ours() & board.pawns()).as_int();    // Our pawns
result[base + 1].mask = (board.ours() & board.knights()).as_int();  // Our knights
result[base + 2].mask = (board.ours() & board.bishops()).as_int();  // Our bishops
result[base + 3].mask = (board.ours() & board.rooks()).as_int();    // Our rooks
result[base + 4].mask = (board.ours() & board.queens()).as_int();   // Our queens
result[base + 5].mask = (board.ours() & board.kings()).as_int();    // Our king

result[base + 6].mask = (board.theirs() & board.pawns()).as_int();  // Their pawns
// ... (planes 7-11 for their other pieces)

if (repetitions >= 1) result[base + 12].SetAll();  // Repetition marker
```

**Sources:** [[src/neural/encoder.cc:276-290]]()

## Board Transformations and Canonicalization

Canonical input formats apply geometric transformations to reduce the effective input space and improve training efficiency.

### Transformation Types

```cpp
enum {
  NoTransform = 0,
  FlipTransform = 1,      // Horizontal flip (files a-h → h-a)
  MirrorTransform = 2,    // Vertical flip (ranks 1-8 → 8-1)
  TransposeTransform = 4  // Diagonal transpose (files ↔ ranks)
};
```

Transformations can be combined (e.g., `FlipTransform | MirrorTransform = 3`).

**Sources:** [[src/neural/encoder.cc:36-48]]()

### Choosing Transformations

The `ChooseTransform` function [[src/neural/encoder.cc:50-102]] selects transformations to normalize board orientation:

```mermaid
graph TB
    Start["Start: transform = NoTransform"]
    CheckCastle["Castling rights exist?"]
    OurKingLeft["Our king in left half?"]
    HasPawns["Any pawns on board?"]
    OurKingTop["Our king in top half?"]
    OurKingTopRight["Our king in top-right triangle?"]
    CompareSymmetry["CompareTransposing()"]
    
    Start --> CheckCastle
    CheckCastle -->|Yes| Return["Return NoTransform"]
    CheckCastle -->|No| OurKingLeft
    OurKingLeft -->|Yes| AddFlip["transform |= FlipTransform"]
    OurKingLeft -->|No| HasPawns
    AddFlip --> HasPawns
    HasPawns -->|Yes| Return
    HasPawns -->|No| OurKingTop
    OurKingTop -->|Yes| AddMirror["transform |= MirrorTransform"]
    OurKingTop -->|No| OurKingTopRight
    AddMirror --> OurKingTopRight
    OurKingTopRight -->|Yes| AddTranspose["transform |= TransposeTransform"]
    OurKingTopRight -->|Diagonal| CompareSymmetry
    AddTranspose --> Return
    CompareSymmetry --> Return
```

**Algorithm goals:**
1. If castling possible, no transformation (castling breaks symmetry)
2. Move "our king" to right half (horizontal flip if needed)
3. If no pawns, move king to bottom half (vertical mirror if needed)
4. If no pawns, prefer king in bottom-right triangle (transpose if beneficial)

**Sources:** [[src/neural/encoder.cc:50-102]]()

### Applying Transformations

After encoding planes, transformations are applied to bitboard masks [[src/neural/encoder.cc:309-325]]():

```cpp
if (transform != NoTransform) {
  for (int i = 0; i <= kAuxPlaneBase + 4; i++) {
    auto v = result[i].mask;
    if (v == 0 || v == ~0ULL) continue;  // Skip empty/full planes
    
    if (transform & FlipTransform) {
      v = ReverseBitsInBytes(v);  // Flip horizontally
    }
    if (transform & MirrorTransform) {
      v = ReverseBytesInBytes(v);  // Flip vertically
    }
    if (transform & TransposeTransform) {
      v = TransposeBitsInBytes(v);  // Transpose diagonal
    }
    result[i].mask = v;
  }
}
```

**Sources:** [[src/neural/encoder.cc:309-325]]()

## FEN String Conversion

FEN (Forsyth-Edwards Notation) is used for human-readable position representation.

### FEN Structure

Standard FEN format:
```
<piece placement> <active color> <castling> <en passant> <halfmove clock> <fullmove number>
```

### FEN Parsing

The `SetFromFen` method [[src/chess/board.cc:977-1046]] parses FEN strings with support for:
- Partial FEN (missing fields use defaults)
- Chess960 castling notation (rook files instead of KQkq)
- En passant validation (checking legality of the en passant capture)

**Sources:** [[src/chess/board.cc:977-1046]]()

### FEN Generation

The `PositionToFen` function [[src/chess/position.cc:151-157]] generates FEN from a `Position`:

```cpp
std::string PositionToFen(const Position& pos) {
  std::string result = BoardToFen(pos.GetBoard());
  result += " " + std::to_string(pos.GetRule50Ply());
  result += " " + std::to_string(
      (pos.GetGamePly() + (pos.IsBlackToMove() ? 1 : 2)) / 2);
  return result;
}
```

**Sources:** [[src/chess/position.cc:151-157]]()

## Complete Encoding Pipeline

```mermaid
graph TB
    subgraph "Natural Language Space"
    UCI["UCI Protocol Input"]
    Search["MCTS Search"]
    Backend["NN Evaluation"]
    end

    subgraph "Code Entity Space"
    GameState["struct GameState"]
    PosHistory["class PositionHistory"]
    EncodeNN["EncodePositionForNN()"]
    InputPlanes["class InputPlanes"]
    end
    
    UCI --> GameState
    GameState --> PosHistory
    PosHistory --> Search
    Search --> EncodeNN
    EncodeNN --> InputPlanes
    InputPlanes --> Backend
```

**Sources:** [[src/neural/encoder.cc:134-328]](), [[src/chess/gamestate.h:38-48]]()

## Testing and Validation

The encoder is extensively tested in [[src/neural/encoder_test.cc]]():

- **Start position encoding** [[src/neural/encoder_test.cc:27-106]](): Validates all planes for initial position
- **Format variations** [[src/neural/encoder_test.cc:108-284]](): Tests classical, castling plane, and canonical formats
- **Fifty-move counter** [[src/neural/encoder_test.cc:286-355]](): Verifies rule50 tracking
- **Transformations** [[src/neural/encoder_test.cc:357-532]](): Tests canonicalization transformations

**Sources:** [[src/neural/encoder_test.cc:1-541]]()

---

# Page: Syzygy Tablebase Integration

# Syzygy Tablebase Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chess/bitboard.h](src/chess/bitboard.h)
- [src/syzygy/syzygy.cc](src/syzygy/syzygy.cc)
- [src/syzygy/syzygy.h](src/syzygy/syzygy.h)
- [src/syzygy/syzygy_test.cc](src/syzygy/syzygy_test.cc)
- [src/utils/bititer.h](src/utils/bititer.h)

</details>



This document covers the Syzygy endgame tablebase integration in Leela Chess Zero, including WDL and DTZ probing, position encoding, file management, and integration with the search system. For information about the chess position representation itself, see [Chess Representation](#4). For details about the search algorithm that uses tablebase probes, see [Search Algorithm](#5).

## Overview

Syzygy tablebases are compressed endgame databases that provide perfect play information for chess positions with a limited number of pieces. The lc0 integration supports both WDL (Win/Draw/Loss) and DTZ (Distance to Zero) tablebase formats, enabling the engine to play endgames with perfect accuracy when tablebase files are available.

The system uses memory-mapped file access for efficient tablebase reading, sophisticated position encoding schemes to minimize storage requirements, and thread-safe probing operations that integrate seamlessly with the Monte Carlo Tree Search.

Sources: [src/syzygy/syzygy.h:1-113](), [src/syzygy/syzygy.cc:1-100]()

## Main Interface

The `SyzygyTablebase` class provides the primary interface for tablebase operations. It follows a PIMPL (Pointer to Implementation) pattern, with the actual implementation hidden in `SyzygyTablebaseImpl`.

```mermaid
classDiagram
    class SyzygyTablebase {
        +int max_cardinality()
        +bool init(string paths)
        +WDLScore probe_wdl(Position pos, ProbeState* result)
        +int probe_dtz(Position pos, ProbeState* result)
        +bool root_probe(Position pos, bool has_repeated, bool win_only, vector~Move~* safe_moves)
        +bool root_probe_wdl(Position pos, vector~Move~* safe_moves)
        -string paths_
        -int max_cardinality_
        -unique_ptr~SyzygyTablebaseImpl~ impl_
    }
    
    class SyzygyTablebaseImpl {
        +int max_cardinality()
        +int probe_wdl_table(ChessBoard pos, int* success)
        +int probe_dtm_table(ChessBoard pos, int won, int* success)
        +int probe_dtz_table(ChessBoard pos, int wdl, int* success)
        -vector~PieceEntry~ piece_entries_
        -vector~PawnEntry~ pawn_entries_
        -vector~TbHashEntry~ tb_hash_
        -string paths_
    }
    
    class BaseEntry {
        +Key key
        +uint8_t* data[3]
        +map_t mapping[3]
        +atomic~bool~ ready[3]
        +uint8_t num
        +bool symmetric
        +bool hasPawns
        +bool hasDtm
        +bool hasDtz
    }
    
    class PieceEntry {
        +EncInfo ei[5]
        +uint16_t* dtmMap
        +void* dtzMap
        +uint8_t dtzFlags
    }
    
    class PawnEntry {
        +EncInfo ei[24]
        +uint16_t* dtmMap
        +void* dtzMap
        +uint8_t dtzFlags[4]
        +bool dtmSwitched
    }
    
    SyzygyTablebase --> SyzygyTablebaseImpl
    SyzygyTablebaseImpl --> BaseEntry
    BaseEntry <|-- PieceEntry
    BaseEntry <|-- PawnEntry
```

Sources: [src/syzygy/syzygy.h:58-111](), [src/syzygy/syzygy.cc:131-165](), [src/syzygy/syzygy.cc:865-1008]()

## Tablebase Types and Scoring

The system supports three types of tablebase files, each serving different purposes in endgame evaluation:

| Type | Extension | Purpose | Value Range |
|------|-----------|---------|-------------|
| WDL | `.rtbw` | Win/Draw/Loss evaluation | WDL_LOSS (-2) to WDL_WIN (2) |
| DTM | `.rtbm` | Distance to Mate | Plies to mate/mated |
| DTZ | `.rtbz` | Distance to Zeroing move | Plies to pawn move/capture |

The `WDLScore` enumeration includes special cases for the 50-move rule:

```mermaid
graph LR
    WDL_LOSS["-2: Loss"] --> WDL_BLESSED_LOSS["-1: Blessed Loss<br/>(Draw under 50-move rule)"]
    WDL_BLESSED_LOSS --> WDL_DRAW["0: Draw"]
    WDL_DRAW --> WDL_CURSED_WIN["1: Cursed Win<br/>(Draw under 50-move rule)"]
    WDL_CURSED_WIN --> WDL_WIN["2: Win"]
```

Sources: [src/syzygy/syzygy.h:40-54](), [src/syzygy/syzygy.cc:81-83](), [src/syzygy/syzygy.cc:172-177]()

## Probing Workflow

The tablebase probing process follows a structured workflow that handles position encoding, file access, and result interpretation. Probing is initiated via `probe_wdl` [src/syzygy/syzygy.h:78]() or `probe_dtz` [src/syzygy/syzygy.h:83]().

```mermaid
flowchart TD
    Start["`**Position Input**`"] --> CheckCard{"`**Check Cardinality**<br/>pos.pieces <= max_cardinality`"}
    CheckCard -->|No| ReturnFail["`**Return FAIL**`"]
    CheckCard -->|Yes| CalcKey["`**calc_key_from_position()**<br/>Generate material hash`"]
    
    CalcKey --> HashLookup["`**Hash Table Lookup**<br/>tb_hash_[key >> (64 - TB_HASHBITS)]`"]
    HashLookup --> CheckEntry{"`**Entry Found?**`"}
    CheckEntry -->|No| ReturnFail
    CheckEntry -->|Yes| CheckReady{"`**Tablebase Ready?**<br/>atomic_load(be->ready[type])`"}
    
    CheckReady -->|No| LoadTB["`**Load Tablebase**<br/>init_table(be, str, type)`"]
    LoadTB --> MapFile["`**Memory Map File**<br/>mmap() / MapViewOfFile()`"]
    MapFile --> SetReady["`**atomic_store(be->ready[type], true)`"]
    SetReady --> EncodePos
    
    CheckReady -->|Yes| EncodePos["`**Position Encoding**<br/>encode_piece() / encode_pawn_f()`"]
    EncodePos --> DecompressData["`**Decompress Data**<br/>decompress_pairs(ei->precomp, idx)`"]
    DecompressData --> ReturnResult["`**Return Result**<br/>WDL score or DTZ value`"]
```

Sources: [src/syzygy/syzygy.cc:1327-1443](), [src/syzygy/syzygy.cc:1041-1087](), [src/syzygy/syzygy.cc:1188-1325]()

## Position Encoding System

The tablebase system uses sophisticated position encoding to compress the astronomical number of possible chess positions into manageable indices. The engine determines the encoding type based on the presence of pawns [src/syzygy/syzygy.cc:137-138]().

```mermaid
graph TD
    subgraph "Position Types"
        HasPawns{"`**Has Pawns?**`"}
        HasPawns -->|No| PieceEnc["`**PIECE_ENC**<br/>King-King encoding`"]
        HasPawns -->|Yes| PawnEnc{"`**Encoding Type**`"}
        PawnEnc --> FileEnc["`**FILE_ENC**<br/>File-based pawn encoding`"]
        PawnEnc --> RankEnc["`**RANK_ENC**<br/>Rank-based pawn encoding`"]
    end
    
    subgraph "Encoding Process"
        FillSquares["`**fill_squares()**<br/>Extract piece positions`"]
        CheckSymmetry["`**Check board symmetry**<br/>Mirror if p[0] & 0x04`"]
        CheckDiagonal["`**Check diagonal**<br/>Flip if kOffDiag[p[i]] > 0`"]
        CalcFactors["`**Calculate factors**<br/>Binomial coefficients`"]
        ComposeIndex["`**Compose final index**<br/>idx = Σ(factor[i] * placement[i])`"]
        
        FillSquares --> CheckSymmetry
        CheckSymmetry --> CheckDiagonal
        CheckDiagonal --> CalcFactors
        CalcFactors --> ComposeIndex
    end
    
    PieceEnc --> FillSquares
    FileEnc --> FillSquares
    RankEnc --> FillSquares
```

The encoding functions handle different piece configurations:
- `encode_piece()` for pieceful endgames without pawns [src/syzygy/syzygy.cc:1395]().
- `encode_pawn_f()` for pawn endgames with file-based encoding [src/syzygy/syzygy.cc:1416]().
- `encode_pawn_r()` for pawn endgames with rank-based encoding [src/syzygy/syzygy.cc:1416]().

Bitboards are heavily utilized during encoding to count and locate pieces [src/chess/bitboard.h:43-162](). Functions like `count_few()` [src/chess/bitboard.h:74-86]() and `BitIterator` [src/utils/bititer.h:94-111]() allow for efficient iteration over set bits representing piece locations.

Sources: [src/syzygy/syzygy.cc:490-601](), [src/syzygy/syzygy.cc:851-861](), [src/syzygy/syzygy.cc:1395-1416](), [src/chess/bitboard.h:74-86](), [src/utils/bititer.h:94-111]()

## File Management and Compression

The system manages tablebase files through memory mapping and uses sophisticated compression based on Huffman-like encoding via the `PairsData` structure [src/syzygy/syzygy.cc:110-122]().

```mermaid
graph TB
    subgraph "File Structure"
        Header["`**File Header**<br/>Magic number (kMagic[type])<br/>Flags and metadata`"]
        EncInfo["`**Encoding Info**<br/>Piece placement factors<br/>Normalization data`"]
        PairsData["`**Compressed Data**<br/>Huffman-encoded positions<br/>Index and size tables`"]
        
        Header --> EncInfo
        EncInfo --> PairsData
    end
    
    subgraph "Memory Management"
        MapTB["`**map_tb()**<br/>mmap() on Unix<br/>MapViewOfFile() on Windows`"]
        SetupPairs["`**setup_pairs()**<br/>Initialize compression structures`"]
        DecompressPairs["`**decompress_pairs()**<br/>Extract position data`"]
        
        MapTB --> SetupPairs
        SetupPairs --> DecompressPairs
    end
    
    subgraph "Data Structures"
        PairsDataStruct["`**PairsData**<br/>indexTable: uint8_t*<br/>sizeTable: uint16_t*<br/>data: uint8_t*<br/>symLen: uint8_t*<br/>symPat: uint8_t*`"]
        BaseEntryStruct["`**BaseEntry**<br/>data[3]: uint8_t*<br/>mapping[3]: map_t<br/>ready[3]: atomic<bool>`"]
    end
    
    PairsData --> PairsDataStruct
    Header --> BaseEntryStruct
```

Sources: [src/syzygy/syzygy.cc:110-122](), [src/syzygy/syzygy.cc:723-781](), [src/syzygy/syzygy.cc:783-845](), [src/syzygy/syzygy.cc:1041-1096]()

## Integration with Search System

The tablebase system integrates with the search algorithm through several key interfaces that provide both position evaluation and move filtering. The `root_probe` function [src/syzygy/syzygy.h:92-93]() is critical for move selection at the root, ensuring the engine plays optimal moves when a tablebase hit is found.

```mermaid
sequenceDiagram
    participant Search as "MCTS Search"
    participant TB as "SyzygyTablebase"
    participant Impl as "SyzygyTablebaseImpl"
    participant Files as "Tablebase Files"
    
    Search->>TB: root_probe(pos, has_repeated, win_only, safe_moves)
    TB->>Impl: probe_wdl_table(pos, &success)
    Impl->>Files: Memory-mapped access
    Files-->>Impl: WDL result
    Impl-->>TB: WDL score
    
    alt If WDL indicates win/loss
        TB->>Impl: probe_dtz_table(pos, wdl, &success)
        Impl->>Files: Memory-mapped access
        Files-->>Impl: DTZ result
        Impl-->>TB: DTZ value
    end
    
    TB->>TB: Generate legal moves
    loop For each legal move
        TB->>TB: Apply move and probe resulting position
        TB->>TB: Filter moves based on WDL/DTZ optimality
    end
    
    TB-->>Search: safe_moves list (optimal moves only)
```

Key integration points:
- `max_cardinality()` [src/syzygy/syzygy.h:68]() determines if tablebase can handle the current number of pieces.
- `probe_wdl()` [src/syzygy/syzygy.h:78]() provides exact evaluation for terminal positions.
- `root_probe()` [src/syzygy/syzygy.h:92-93]() filters moves to maintain optimal play path.
- Thread-safe design allows concurrent probing during parallel search workers.

Sources: [src/syzygy/syzygy.h:68-99](), [src/syzygy/syzygy.cc:1012-1022](), [src/syzygy/syzygy_test.cc:39-77]()

---

# Page: Search Algorithm

# Search Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backends/opencl/OpenCLBuffers.cc](src/neural/backends/opencl/OpenCLBuffers.cc)
- [src/search/classic/node.cc](src/search/classic/node.cc)
- [src/search/classic/node.h](src/search/classic/node.h)
- [src/search/classic/search.cc](src/search/classic/search.cc)
- [src/search/classic/search.h](src/search/classic/search.h)
- [src/search/classic/stoppers/stoppers.cc](src/search/classic/stoppers/stoppers.cc)
- [src/search/classic/wrapper.cc](src/search/classic/wrapper.cc)
- [src/search/dag_classic/search.cc](src/search/dag_classic/search.cc)
- [src/search/dag_classic/search.h](src/search/dag_classic/search.h)
- [src/search/dag_classic/wrapper.cc](src/search/dag_classic/wrapper.cc)
- [src/search/instamove/instamove.cc](src/search/instamove/instamove.cc)
- [src/search/register.h](src/search/register.h)
- [src/search/search.h](src/search/search.h)

</details>



## Purpose and Scope

This page documents the core Monte Carlo Tree Search (MCTS) algorithm implementation in Leela Chess Zero, including its two variants (Classic and DAG), node data structures, search iteration flow, worker parallelization, and critical performance optimizations. The search algorithm coordinates between chess position evaluation, neural network backends, and tree traversal to select the best moves.

For neural network evaluation details, see [Neural Network System](#6). For search parameter configuration and stopping conditions, see [Search Parameters and Stopping Conditions](#5.4). For fast mathematical utilities critical to search performance, see [Fast Mathematical Functions](#5.1).

## MCTS Algorithm Overview

The search system implements Monte Carlo Tree Search, an algorithm that iteratively:
1. **Selection**: Traverses the tree from root to a leaf node using the PUCT (Predictor + Upper Confidence bounds applied to Trees) formula.
2. **Expansion**: Expands the leaf node by querying the neural network for policy and value.
3. **Backup**: Propagates the evaluation back up the tree, updating visit counts and Q-values.

This process repeats until stopping conditions are met (time limit, node limit, or smart pruning), at which point the most-visited root child is selected as the best move.

**MCTS Iteration Flow**

```mermaid
graph TB
    Start["Start Search Iteration"]
    Select["Select: Traverse tree using<br/>PUCT formula until leaf"]
    CheckTerm{"Leaf is<br/>terminal?"}
    CheckCache{"In NN<br/>cache?"}
    Expand["Expand: Create child edges<br/>from policy priors"]
    NN["Query Neural Network<br/>for policy + value"]
    Backup["Backup: Propagate values<br/>up the path"]
    Update["Update: Increment counters<br/>check stopping conditions"]
    Stop{"Stop<br/>conditions<br/>met?"}
    Return["Return best move"]
    
    Start --> Select
    Select --> CheckTerm
    CheckTerm -->|Yes| Backup
    CheckTerm -->|No| CheckCache
    CheckCache -->|Hit| Backup
    CheckCache -->|Miss| Expand
    Expand --> NN
    NN --> Backup
    Backup --> Update
    Update --> Stop
    Stop -->|No| Start
    Stop -->|Yes| Return
```

Sources: `src/search/dag_classic/search.cc:1349-1391`(), `src/search/classic/search.cc:890-933`()

## Search Architecture

Lc0 provides two main search implementations that share common interfaces but differ in their handling of transpositions. Additionally, specialized "instamove" searches exist for simple policy or value head evaluation.

| Feature | Classic Search | DAG Search | Instamove |
|---------|---------------|------------|-----------|
| Implementation | `classic::Search` | `dag_classic::Search` | `PolicyHeadSearch` / `ValueHeadSearch` |
| Node structure | Tree-based, no sharing | DAG with transposition table | No tree (single evaluation) |
| Memory efficiency | Lower (duplicate positions) | Higher (shared positions) | Minimal |
| Complexity | Simpler | More complex | Very Simple |
| Status | Production-ready | Preview (experimental) | Utility/Testing |
| Registration | `"classic"` | `"dag-preview"` | `"policy"`, `"value"` |

Both primary implementations inherit from `SearchBase` and use the same `SearchWorker` pattern for parallelization.

**Search Class Hierarchy**

```mermaid
graph TB
    SearchBase["SearchBase<br/>(src/search/search.h)"]
    ClassicSearch["ClassicSearch<br/>(src/search/classic/wrapper.cc)"]
    DagClassicSearch["DagClassicSearch<br/>(src/search/dag_classic/wrapper.cc)"]
    InstamoveSearch["InstamoveSearch<br/>(src/search/instamove/instamove.cc)"]
    
    ClassicSearchImpl["classic::Search<br/>(src/search/classic/search.h)"]
    DagSearchImpl["dag_classic::Search<br/>(src/search/dag_classic/search.h)"]
    
    SearchBase -->|"inherits"| ClassicSearch
    SearchBase -->|"inherits"| DagClassicSearch
    SearchBase -->|"inherits"| InstamoveSearch
    
    ClassicSearch -->|"creates"| ClassicSearchImpl
    DagClassicSearch -->|"creates"| DagSearchImpl
    
    NodeTree["NodeTree"]
    Backend["Backend"]
    SearchStopper["SearchStopper"]
    
    ClassicSearchImpl -->|"uses"| NodeTree
    ClassicSearchImpl -->|"queries"| Backend
    ClassicSearchImpl -->|"checks"| SearchStopper
    
    TT["TranspositionTable<br/>(src/search/dag_classic/search.h)"]
    DagSearchImpl -->|"uses"| TT
```

Sources: `src/search/search.h:46-87`(), `src/search/classic/wrapper.cc:53-80`(), `src/search/dag_classic/wrapper.cc:53-83`(), `src/search/instamove/instamove.cc:42-87`(), `src/search/register.h:40-61`()

## Node and Edge Data Structures

### Classic Search Nodes

In the classic search implementation, nodes form a tree where each `Node` contains visit statistics (`n_`, `n_in_flight_`), evaluation values (`wl_`, `d_`, `m_`), and pointers to child edges.

**Classic Node Structure**

```mermaid
graph LR
    Node["Node<br/>(src/search/classic/node.h)<br/>-----<br/>wl_: float<br/>d_: float<br/>m_: float<br/>n_: uint32_t<br/>n_in_flight_: atomic"]
    Edge["Edge<br/>(src/search/classic/node.h)<br/>-----<br/>move_: Move<br/>p_: uint16_t"]
    
    Node -->|"owns array"| EdgeArray["Edge[] edges_"]
    EdgeArray -->|"contains"| Edge
    
    Parent["Parent Node"] -->|"edge_"| Node
```

Sources: `src/search/classic/node.h:85-112`(), `src/search/classic/node.h:127-186`()

### DAG Search Nodes

The DAG search uses a two-level node structure to enable transposition sharing. Multiple `Node` objects can point to the same `LowNode` via `shared_ptr`, allowing different paths in the tree to share the same position evaluation.

**DAG Node Structure**

```mermaid
graph TB
    Node1["Node<br/>(src/search/dag_classic/node.h)<br/>-----<br/>low_node_: shared_ptr"]
    Node2["Node<br/>(src/search/dag_classic/node.h)<br/>-----<br/>low_node_: shared_ptr"]
    
    LowNode["LowNode<br/>(src/search/dag_classic/node.h)<br/>-----<br/>wl_, d_, m_, n_<br/>edges_: unique_ptr<br/>num_parents_: atomic"]
    
    Node1 -->|"shared_ptr"| LowNode
    Node2 -->|"shared_ptr"| LowNode
    
    TT["TranspositionTable<br/>(src/search/dag_classic/search.h)"]
    TT -.->|"lookup"| LowNode
```

Sources: `src/search/dag_classic/node.h:54-94`(), `src/search/dag_classic/node.h:249-479`()

## Search Iteration Details

### Selection Phase: PUCT Formula

During tree traversal, each child edge is scored using the PUCT formula:
**Score = Q + U + M**

- **Q**: Expected value (`WL + draw_score * D`).
- **U**: Exploration bonus based on policy prior `P` and visit counts.
- **M**: Moves-left utility (optional), calculated by `MEvaluator` to favor shorter wins and longer losses.

Sources: `src/search/dag_classic/search.cc:80-150`(), `src/search/classic/search.cc:78-148`()

### Virtual Loss and Parallelization

To coordinate parallel workers:
- When selecting a node, `n_in_flight_` is incremented (virtual loss), making it less attractive to other threads until the evaluation returns.
- Workers gather nodes into a minibatch before calling `Backend::EvaluateBatch`.

Sources: `src/search/dag_classic/search.cc:1349-1391`(), `src/search/classic/search.cc:890-933`()

## Search Worker Parallelization

Each search spawns multiple `SearchWorker` threads that independently execute MCTS iterations.

**Search Worker Architecture**

```mermaid
graph TB
    Search["Search<br/>(src/search/classic/search.h)"]
    Watchdog["WatchdogThread<br/>(src/search/classic/search.cc)"]
    Worker1["SearchWorker 1"]
    WorkerN["SearchWorker N"]
    
    Search -->|"spawns"| Watchdog
    Search -->|"spawns"| Worker1
    Search -->|"spawns"| WorkerN
    
    Tree["Search Tree<br/>(shared)"]
    Backend["Backend<br/>(NN evaluation)"]
    
    Worker1 -->|"reads/writes"| Tree
    WorkerN -->|"reads/writes"| Tree
    Worker1 -->|"queries"| Backend
```

Sources: `src/search/classic/search.h:50-176`(), `src/search/dag_classic/search.h:55-174`()

## Temperature and Best Move Selection

After search completes, `GetBestMove` selects the move. If temperature `T > 0` is enabled (common in self-play), it samples from a distribution weighted by `N^(1/T)`. Otherwise, it picks the move with the highest visit count.

Sources: `src/search/classic/search.cc:814-874`(), `src/search/dag_classic/search.cc:893-953`()

## WDL Rescaling and Contempt

The search can apply WDL (Win-Draw-Loss) rescaling to account for contempt. This involves mapping the neural network's `v` and `d` outputs through logistic functions to adjust the engine's bias toward winning vs. drawing.

Sources: `src/search/classic/search.cc:178-210`(), `src/search/dag_classic/search.cc:178-210`()

## Statistics and UCI Output

During search, statistics are periodically sent to the GUI via `SendUciInfo`. This includes `depth`, `seldepth`, `nodes`, `nps`, `score`, and the `pv` (Principal Variation).

Sources: `src/search/classic/search.cc:261-381`(), `src/search/dag_classic/search.cc:311-432`()

## Synchronization and Thread Safety

The search uses `Mutex` and `std::atomic` variables to coordinate parallel workers. `stop_` is an atomic flag monitored by the `WatchdogThread` to terminate search when time or node limits are reached.

Sources: `src/search/classic/search.h:143-157`(), `src/search/dag_classic/search.h:150-166`()

## Integration Points

The search system integrates with other subsystems:
- **Neural Network**: Via the `Backend` interface for position evaluation.
- **Tablebases**: Via `SyzygyTablebase` for root probing and terminal node detection.
- **UCI**: Via `UciResponder` for communicating with the chess GUI.

Sources: `src/search/search.h:46-87`(), `src/search/classic/search.cc:53-76`(), `src/search/dag_classic/search.cc:55-78`()

---

# Page: Fast Mathematical Functions

# Fast Mathematical Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/xla/onnx2hlo.h](src/neural/xla/onnx2hlo.h)
- [src/neural/xla/print_hlo.h](src/neural/xla/print_hlo.h)
- [src/neural/xla/xla_tensor.cc](src/neural/xla/xla_tensor.cc)
- [src/neural/xla/xla_tensor.h](src/neural/xla/xla_tensor.h)
- [src/utils/fastmath.h](src/utils/fastmath.h)
- [src/utils/fp16_utils.h](src/utils/fp16_utils.h)
- [src/utils/fp16_utils_test.cc](src/utils/fp16_utils_test.cc)
- [src/utils/fp8_utils.h](src/utils/fp8_utils.h)

</details>



## Purpose and Scope

This document describes the fast mathematical approximation functions provided in `src/utils/fastmath.h`. These functions sacrifice mathematical precision for computational speed, making them ideal for the Monte Carlo Tree Search (MCTS) algorithm where millions of evaluations require good-enough approximations rather than exact results.

Additionally, this page covers floating-point conversion utilities for reduced precision formats (FP16, BF16, FP8) used in neural network backends and data serialization.

**Sources:** [src/utils/fastmath.h:1-108](), [src/utils/fp16_utils.h:1-123](), [src/utils/fp8_utils.h:1-157]()

---

## Overview

The `fastmath.h` header provides six inline functions implementing fast approximations of common mathematical operations:

| Function | Standard Equivalent | Primary Use Case |
|----------|-------------------|------------------|
| `FastLog2(float)` | `std::log2(x)` | Base-2 logarithm for Q-value calculations |
| `FastExp2(float)` | `std::exp2(x)` | Base-2 exponentiation |
| `FastLog(float)` | `std::log(x)` | Natural logarithm |
| `FastExp(float)` | `std::exp(x)` | Natural exponentiation |
| `FastLogistic(float)` | `1.0/(1.0+exp(-x))` | Sigmoid activation for neural network outputs |
| `FastSign(float)` | `std::copysign(1.0, x)` | Sign extraction with platform optimization |

These functions are critical to the search system's performance, with `FastLogistic` being the most frequently used function during MCTS tree traversal for converting neural network value outputs to Q-values.

**Sources:** [src/utils/fastmath.h:37-106]()

---

## Function Dependency Graph

The fast math functions form a hierarchy where higher-level functions build upon lower-level primitives:

```mermaid
graph TB
    ["FastLog2(float)"] -- "ln(2) * FastLog2(x)" --> ["FastLog(float)"]
    ["FastExp2(float)"] -- "FastExp2(x * 1.4427)" --> ["FastExp(float)"]
    ["FastExp(float)"] -- "1/(1+FastExp(-a))" --> ["FastLogistic(float)"]
    
    subgraph "Bit Manipulation Primitives"
    ["FastLog2(float)"]
    ["FastExp2(float)"]
    end

    subgraph "Platform Specific"
    ["FastSign(float)"]
    end
```

**Diagram: Fast Math Function Dependencies**

The two foundational functions (`FastLog2` and `FastExp2`) use direct IEEE 754 bit manipulation, while `FastLog` and `FastExp` are simple conversions between natural and base-2 logarithms/exponentials. `FastLogistic` is the most complex, adding safeguards to prevent numerical instability.

**Sources:** [src/utils/fastmath.h:42-93]()

---

## Implementation Techniques

### IEEE 754 Bit Manipulation

The core fast math functions (`FastLog2` and `FastExp2`) exploit the IEEE 754 floating point representation, where a 32-bit float is structured as:

```
| Sign (1 bit) | Exponent (8 bits) | Mantissa (23 bits) |
```

The value is computed as: `(-1)^sign × 2^(exponent-127) × (1.mantissa)`

Both functions use `std::memcpy` to safely reinterpret the bit pattern of a float as a `uint32_t` or `int32_t`, avoiding undefined behavior from type punning.

**Sources:** [src/utils/fastmath.h:42-78]()

### Polynomial Approximations

After extracting the exponent and mantissa through bit manipulation, polynomial approximations refine the result:

- **FastLog2**: Uses `out * (1.3465552f - 0.34655523f * out)` to approximate `log2(1 + f)` where `out` is the normalized mantissa [src/utils/fastmath.h:51]().
- **FastExp2**: Uses `1.0f + out * (0.6602339f + 0.33976606f * out)` to approximate `2^f` for the fractional part [src/utils/fastmath.h:72]().

These polynomial coefficients were tuned to minimize maximum absolute error (for `FastLog2`) and maximum relative error (for `FastExp2`).

**Sources:** [src/utils/fastmath.h:38-78]()

---

## FastLog2: Fast Base-2 Logarithm

### Implementation

```
Function: FastLog2(const float a) → float
Location: src/utils/fastmath.h:42-52
```

**Algorithm:**
1. Extract the exponent bits by shifting right 23 positions: `expb = tmp >> 23` [src/utils/fastmath.h:45]().
2. Isolate the mantissa bits and normalize to [1.0, 2.0) range by setting exponent to 127 (bias for exponent=0) [src/utils/fastmath.h:46]().
3. Subtract 1.0 to get the fractional part `out` in [0.0, 1.0) [src/utils/fastmath.h:49]().
4. Apply polynomial approximation: `out * (1.3465552f - 0.34655523f * out)` [src/utils/fastmath.h:51]().
5. Add back the true exponent (minus the bias of 127) [src/utils/fastmath.h:51]().

**Approximation Formula:**
```
log2(2^N × (1+f)) ≈ N + f × (1+k - k×f)
```

Where `N` is the exponent, `f` is the mantissa fraction, and `k` is the tuning constant (approximately 0.3466 after optimization).

**Range:** No explicit range checking. Negative inputs or zero will produce undefined results.

**Sources:** [src/utils/fastmath.h:37-52]()

---

## FastExp2: Fast Base-2 Exponentiation

### Implementation

```
Function: FastExp2(const float a) → float
Location: src/utils/fastmath.h:59-78
```

**Algorithm:**
1. Split input into integer part `exp` and fractional part `out` [src/utils/fastmath.h:60-70]().
   - For negative inputs less than -126, return 0.0 to prevent underflow [src/utils/fastmath.h:62]().
   - For negative inputs, use `(a-1)` to round down, since not all compilers optimize `floor` [src/utils/fastmath.h:66]().
2. Apply polynomial approximation to fractional part: `1.0f + out * (0.6602339f + 0.33976606f * out)` [src/utils/fastmath.h:72]().
3. Add the integer exponent by manipulating the IEEE 754 exponent bits [src/utils/fastmath.h:75]().

**Approximation Formula:**
```
2^(N+f) ≈ 2^N × (1 + f × (1-k + k×f))
```

Where `k` is approximately 0.3398 after optimization to minimize maximum relative error.

**Range:** Limited checking. Values below -126 return 0.0. Large positive values may overflow.

**Sources:** [src/utils/fastmath.h:54-78]()

---

## FastLogistic: Safeguarded Sigmoid Function

### Implementation

```
Function: FastLogistic(const float a) → float
Location: src/utils/fastmath.h:89-93
```

Implements the logistic sigmoid function `σ(x) = 1 / (1 + e^(-x))` with critical safeguards to prevent numerical instability:

1. **Upper bound check:** If `a > 20.0f`, return `1.0f` directly [src/utils/fastmath.h:90]().
   - Avoids underflow in `exp(-20)` which would be approximately 2×10^-9.
2. **Lower bound check:** If `a < -20.0f`, return `0.0f` directly [src/utils/fastmath.h:91]().
   - Avoids overflow in `exp(20)` computation.
3. **Normal range:** Compute `1.0f / (1.0f + FastExp(-a))` for values in [-20, 20] [src/utils/fastmath.h:92]().

### Usage in Search System

`FastLogistic` is the most performance-critical function in the fast math library, called millions of times during MCTS search. It is primarily used to convert neural network value outputs (which are typically in logit space) to probabilities in the [0, 1] range for Q-value calculations.

```mermaid
graph LR
    ["Neural Network Value (logit)"] --> ["FastLogistic()"]
    ["FastLogistic()"] --> ["Q-value [0.0, 1.0]"]
    ["Q-value [0.0, 1.0]"] --> ["Node::Backup()"]
```

**Diagram: FastLogistic in Search Pipeline**

**Sources:** [src/utils/fastmath.h:88-93]()

---

## Reduced Precision Utilities

Lc0 supports several reduced precision formats for weights and activations, primarily used in the XLA backend and for model compression.

### FP16 (Half Precision)
The engine provides `FP32toFP16` and `FP16toFP32` utilities. On supported x86 hardware, these use F16C intrinsics (`_mm_cvtps_ph`, `_mm_cvtph_ps`) [src/utils/fp16_utils.h:59-66](). On other platforms, a software implementation handles subnormals, NaNs, and infinities [src/utils/fp16_utils.h:72-118]().

### FP8 (8-bit Floating Point)
Support for E5M2 and E4M3 formats is provided in `src/utils/fp8_utils.h`:
*   **E5M2:** 1 sign bit, 5 exponent bits, 2 mantissa bits. Used for weights where range is more important than precision [src/utils/fp8_utils.h:44-73]().
*   **E4M3:** 1 sign bit, 4 exponent bits, 3 mantissa bits. Used for activations [src/utils/fp8_utils.h:111-138]().

### BF16 (Brain Floating Point)
Bfloat16 utilities are used for casting within the `XlaMutableTensor` class [src/neural/xla/xla_tensor.cc:128-144]().

```mermaid
classDiagram
    class XlaMutableTensor {
        +Cast(new_type)
        +Reshape(new_shape)
    }
    class FP16_Utils {
        +FP32toFP16(float)
        +FP16toFP32(uint16_t)
    }
    class FP8_Utils {
        +FP32toFP8E5M2(float)
        +FP8E5M2toFP32(uint8_t)
    }
    XlaMutableTensor ..> FP16_Utils : calls
    XlaMutableTensor ..> FP8_Utils : calls
```

**Diagram: Precision Conversion in XLA Tensors**

**Sources:** [src/utils/fp16_utils.h:42-120](), [src/utils/fp8_utils.h:42-155](), [src/neural/xla/xla_tensor.cc:95-156]()

---

## Performance Characteristics

### Accuracy Tradeoffs
The polynomial approximations introduce small errors:
*   **FastLog2/FastExp2:** Maximum relative error typically < 0.5% within normal ranges.
*   **FastLogistic:** Combined error from `FastExp` plus safeguard truncation.

The search algorithm is robust to these approximations because relative comparisons between nodes matter more than absolute precision, and the neural network's own output uncertainty dominates any approximation error.

### Hardware Acceleration
The conversion utilities automatically detect and use hardware features:
*   **F16C:** x86 instructions for FP16 conversion [src/utils/fp16_utils.h:35-40]().
*   **ARM NEON:** Uses `_Float16` native types on `__aarch64__` if available [src/utils/fp16_utils.h:44-52]().

**Sources:** [src/utils/fastmath.h:38-93](), [src/utils/fp16_utils.h:33-70]()

---

# Page: Classic Search Implementation

# Classic Search Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/search/classic/node.cc](src/search/classic/node.cc)
- [src/search/classic/node.h](src/search/classic/node.h)
- [src/search/classic/params.cc](src/search/classic/params.cc)
- [src/search/classic/params.h](src/search/classic/params.h)
- [src/search/classic/search.cc](src/search/classic/search.cc)
- [src/search/classic/search.h](src/search/classic/search.h)
- [src/search/classic/stoppers/stoppers.cc](src/search/classic/stoppers/stoppers.cc)
- [src/search/classic/wrapper.cc](src/search/classic/wrapper.cc)
- [src/search/dag_classic/node.cc](src/search/dag_classic/node.cc)
- [src/search/dag_classic/node.h](src/search/dag_classic/node.h)
- [src/search/dag_classic/search.cc](src/search/dag_classic/search.cc)
- [src/search/dag_classic/search.h](src/search/dag_classic/search.h)
- [src/search/dag_classic/wrapper.cc](src/search/dag_classic/wrapper.cc)
- [src/utils/mutex.h](src/utils/mutex.h)
- [src/utils/spinhelper.h](src/utils/spinhelper.h)

</details>



## Purpose and Scope

This page documents the **classic tree-based MCTS search implementation** in lc0. The classic search maintains a game tree where nodes represent board positions and edges represent moves. Unlike the DAG search variant (see [5.3]()), classic search does not use transposition tables and represents each position uniquely in the tree.

The page covers:
- Node and Edge data structures for tree representation.
- Search and SearchWorker architecture.
- The MCTS iteration lifecycle.
- Task-based parallelization for tree traversal.
- Score update and backpropagation mechanisms.

For the mathematical functions used in search (FastLog, FastLogistic, etc.), see [5.1](). For search stopping conditions and time management, see [5.4]().

**Sources:** [src/search/classic/search.h:1-48](), [src/search/classic/search.cc:1-48](), [src/search/classic/node.h:1-53]()

## Architecture Overview

The classic search uses a two-tier architecture: a `Search` object coordinates the overall search, while multiple `SearchWorker` objects execute MCTS iterations in parallel threads.

```mermaid
graph TB
    subgraph "Search Coordination"
        Search["Search<br/>(search/classic/search.h)"]
        RootNode["root_node_<br/>(Node*)"]
        Backend["backend_<br/>(Backend*)"]
        Stopper["stopper_<br/>(SearchStopper)"]
        UciResponder["uci_responder_<br/>(UciResponder)"]
    end
    
    subgraph "Worker Threads"
        Worker1["SearchWorker 1"]
        Worker2["SearchWorker 2"]
        WorkerN["SearchWorker N"]
    end
    
    subgraph "Task Workers (per SearchWorker)"
        TW1["Task Worker 1"]
        TW2["Task Worker 2"]
        TWM["Task Worker M"]
    end
    
    subgraph "Shared State"
        NodeTree["NodeTree<br/>(game tree)"]
        Stats["IterationStats<br/>(nodes_mutex_)"]
        SyzygyTb["syzygy_tb_<br/>(SyzygyTablebase*)"]
    end
    
    Search --> RootNode
    Search --> Backend
    Search --> Stopper
    Search --> UciResponder
    Search --> NodeTree
    Search --> Stats
    Search --> SyzygyTb
    
    Search --> Worker1
    Search --> Worker2
    Search --> WorkerN
    
    Worker1 --> TW1
    Worker1 --> TW2
    Worker1 --> TWM
    
    Worker1 --> NodeTree
    Worker2 --> NodeTree
    WorkerN --> NodeTree
    
    Worker1 --> Backend
    Worker2 --> Backend
    WorkerN --> Backend
```

**Key Components:**

| Component | Type | Purpose |
|-----------|------|---------|
| `Search` | Class | Manages search lifecycle, worker threads, stopping conditions, and UCI output |
| `SearchWorker` | Class | Executes MCTS iterations: node selection, NN evaluation, backpropagation |
| `Node` | Class | Represents a position in the tree with visit counts and evaluations |
| `Edge` | Class | Represents a move with policy prior probability |
| `NodeTree` | Class | Manages the game tree root and position history |

**Sources:** [src/search/classic/search.h:50-176](), [src/search/classic/search.cc:152-199](), [src/search/classic/node.h:177-323]()

## Node and Edge Data Structures

The tree is represented using `Node` and `Edge` classes. Each node stores edges (moves) as an array, while child nodes form either a linked list or a contiguous array.

### Node Structure

```mermaid
graph LR
    subgraph "Node Fields"
        WL["wl_<br/>(double)<br/>W-L value"]
        D["d_<br/>(float)<br/>draw probability"]
        M["m_<br/>(float)<br/>moves left"]
        N["n_<br/>(uint32_t)<br/>visit count"]
        NInFlight["n_in_flight_<br/>(uint32_t)<br/>virtual loss"]
        Edges["edges_<br/>(Edge[])<br/>move array"]
        Child["child_<br/>(unique_ptr&lt;Node&gt;)<br/>first child"]
        Sibling["sibling_<br/>(unique_ptr&lt;Node&gt;)<br/>next sibling"]
        Parent["parent_<br/>(Node*)<br/>parent node"]
        Index["index_<br/>(uint16_t)<br/>edge index"]
        TerminalType["terminal_type_<br/>(Terminal)<br/>terminal status"]
        Bounds["bounds<br/>(GameResult)<br/>min/max outcome"]
    end
```

**Node Memory Layout:**

| Field | Size | Purpose |
|-------|------|---------|
| `wl_` | 8 bytes | Win minus loss value (from player who just moved) |
| `edges_` | 8 bytes (ptr) | Array of edges (possible moves) |
| `parent_` | 8 bytes (ptr) | Pointer to parent node |
| `child_` | 8 bytes (ptr) | First child node (or solid array) |
| `sibling_` | 8 bytes (ptr) | Next sibling node |
| `d_` | 4 bytes | Draw probability (0 to 1) |
| `m_` | 4 bytes | Estimated moves left until game end |
| `n_` | 4 bytes | Number of completed visits |
| `n_in_flight_` | 4 bytes | Number of visits in progress (virtual loss) |
| `index_` | 2 bytes | Index in parent's edge array |
| `num_edges_` | 1 byte | Number of edges (moves) |
| `terminal_type_` | 2 bits | NonTerminal, EndOfGame, Tablebase, or TwoFold |
| `lower_bound_` | 2 bits | Minimum possible outcome |
| `upper_bound_` | 2 bits | Maximum possible outcome |
| `solid_children_` | 1 bit | Whether children are stored contiguously |

**Sources:** [src/search/classic/node.h:127-323](), [src/search/classic/node.cc:123-142](), [src/search/classic/node.cc:180-202]()

### Edge Structure

Edges represent potential moves with their policy prior probabilities from the neural network.

```mermaid
graph LR
    subgraph "Edge Fields"
        Move["move_<br/>(Move)<br/>chess move"]
        P["p_<br/>(uint16_t)<br/>compressed policy"]
    end
    
    subgraph "Compression"
        Float32["32-bit float<br/>policy value"]
        Arrow["compress"]
        Uint16["16-bit uint<br/>5 exp + 11 sig"]
    end
    
    Float32 --> Arrow
    Arrow --> Uint16
```

**Policy Prior Compression:**

The policy prior `p_` is stored in compressed 16-bit format to save memory:
- Bits 31 and 30 are assumed to be 0 (values are in [0,1]).
- Bits 29-28 are assumed to be 1 (exponent bits).
- Only bits 27-12 of the 32-bit float are stored.
- Provides 11 bits of significand precision.

**Sources:** [src/search/classic/node.h:85-112](), [src/search/classic/node.cc:88-103](), [src/search/classic/node.cc:51-56]()

### Tree Organization

Nodes can be organized in two ways:

**Linked List Mode (Default):**
```
Parent Node
├── edges_[] → [Edge0, Edge1, Edge2, Edge3]
└── child_ → Node(index=1) → sibling_ → Node(index=3) → sibling_ → nullptr
```

**Solid Mode (Optimized):**
```
Parent Node
├── edges_[] → [Edge0, Edge1, Edge2, Edge3]
└── child_ → Node[4] contiguous array
```

Solid mode is enabled by `MakeSolid()` when safe, providing better cache locality.

**Sources:** [src/search/classic/node.h:46-82](), [src/search/classic/node.cc:245-289]()

## Search Lifecycle

The search lifecycle from initialization to completion involves several phases coordinated by the `Search` class.

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> StartThreads
    StartThreads --> WorkerLoop
    WorkerLoop --> CheckStop
    CheckStop --> WorkerLoop: continue
    CheckStop --> SendBestMove: stop condition
    SendBestMove --> Wait
    Wait --> [*]
    
    note right of Initialization
        Search constructor:
        - Create stopper
        - Initialize root_node_
        - Apply Dirichlet noise
        - Setup root move filter
    end note
    
    note right of WorkerLoop
        Each SearchWorker:
        - ExecuteOneIteration()
        - GatherMinibatch()
        - RunNNComputation()
        - DoBackupUpdate()
    end note
    
    note right of CheckStop
        MaybeTriggerStop():
        - Check time limits
        - Check node limits
        - Check smart pruning
        - Check mate found
    end note
```

**Initialization Phase:**

The `Search` constructor [src/search/classic/search.cc:152-199]() performs:
1. Store root node, backend, search parameters.
2. Initialize root move filter (searchmoves or Syzygy tablebase).
3. Apply Dirichlet noise to root if configured.
4. Set contempt mode based on player color.
5. Initialize stoppers (time, nodes, depth, etc.).

**Thread Startup:**

`StartThreads()` [src/search/classic/search.cc:1139-1146]() creates worker threads:
```cpp
Search::StartThreads(size_t how_many)
  └── for each thread:
      ├── thread_count_.increment()
      └── thread([this]() { SearchWorker worker(this); worker.RunBlocking(); })
```

**Worker Loop:**

Each `SearchWorker::RunBlocking()` [src/search/classic/search.h:254-267]() executes:
```cpp
do {
    ExecuteOneIteration();
} while (search_->IsSearchActive());
```

**Sources:** [src/search/classic/search.cc:152-199](), [src/search/classic/search.cc:1139-1157](), [src/search/classic/search.h:254-267]()

## MCTS Iteration Flow

Each MCTS iteration performed by `SearchWorker::ExecuteOneIteration()` consists of seven stages.

```mermaid
graph TB
    Init["1. InitializeIteration<br/>Create BackendComputation"]
    Gather["2. GatherMinibatch<br/>Select nodes to evaluate"]
    Collide["2b. CollectCollisions<br/>Handle concurrent access"]
    Prefetch["3. MaybePrefetchIntoCache<br/>Warm up NN cache"]
    Compute["4. RunNNComputation<br/>Batch NN evaluation"]
    Fetch["5. FetchMinibatchResults<br/>Retrieve NN outputs"]
    Backup["6. DoBackupUpdate<br/>Propagate values up tree"]
    Update["7. UpdateCounters<br/>Statistics and stopping"]
    
    Init --> Gather
    Gather --> Collide
    Collide --> Prefetch
    Prefetch --> Compute
    Compute --> Fetch
    Fetch --> Backup
    Backup --> Update
    Update --> Init
    
    style Init fill:#e1f5ff
    style Gather fill:#fff4e1
    style Compute fill:#ffe1e1
    style Backup fill:#e1ffe1
```

### Stage 1: Initialize Iteration

Creates a new `BackendComputation` object for batching neural network evaluations.

**Sources:** [src/search/classic/search.cc:1158-1165]()

### Stage 2: Gather Minibatch

Selects nodes to evaluate by traversing the tree using PUCT (Polynomial Upper Confidence Trees) formula. The `GatherMinibatch()` method [src/search/classic/search.cc:1167-1260]() repeatedly calls `PickNodeToExtend()` until the minibatch is full or out-of-order limit is reached.

**Node Selection Algorithm:**

```mermaid
graph TD
    Start["Start at root_node_"]
    CheckTerm["Node terminal?"]
    CheckExp["Node expanded?"]
    SelectBest["Select best child<br/>by Q + U + M"]
    AtLeaf["At leaf node"]
    AddBatch["Add to minibatch_"]
    
    Start --> CheckTerm
    CheckTerm -->|Yes| AddBatch
    CheckTerm -->|No| CheckExp
    CheckExp -->|No| AddBatch
    CheckExp -->|Yes| SelectBest
    SelectBest --> CheckTerm
    AddBatch --> AtLeaf
```

**Selection Criteria per Edge:**

| Component | Formula | Purpose |
|-----------|---------|---------|
| Q (Quality) | `(wl + draw_score * d)` | Expected outcome value |
| U (Uncertainty) | `cpuct * P * sqrt(N_parent) / (1 + N)` | Exploration bonus |
| M (Moves-left) | `m_utility` from MLH head | Prefer shorter wins, longer losses |
| Score | `Q + U + M` | Combined selection score |

**Sources:** [src/search/classic/search.cc:1167-1260](), [src/search/classic/search.cc:1371-1597](), [src/search/classic/search.cc:78-148]() (MEvaluator)

### Stage 3: Prefetch Into Cache

`MaybePrefetchIntoCache()` [src/search/classic/search.cc:1290-1342]() optionally prefetches positions into the neural network cache to improve GPU utilization.

### Stage 4: Run NN Computation

`RunNNComputation()` [src/search/classic/search.cc:1344-1369]() submits the batched positions to the neural network backend. It encodes the position history and adds it to the computation batch.

**Sources:** [src/search/classic/search.cc:1344-1369]()

### Stage 5: Fetch Minibatch Results

`FetchMinibatchResults()` [src/search/classic/search.cc:1599-1691]() retrieves neural network outputs and handles various cases like collisions, terminal nodes, and cache hits.

**Node Extension:**

`ExtendNode()` [src/search/classic/search.cc:1710-1752]() creates edges from NN policy output, generates legal moves, and applies Dirichlet noise at the root if configured.

**Sources:** [src/search/classic/search.cc:1599-1691](), [src/search/classic/search.cc:1710-1752]()

### Stage 6: Backpropagation

`DoBackupUpdate()` [src/search/classic/search.cc:1754-1948]() propagates values from evaluated nodes up to the root, flipping signs for the opponent and updating visit counts.

**Sources:** [src/search/classic/search.cc:1754-1948](), [src/search/classic/node.cc:356-366]()

### Stage 7: Update Counters

`UpdateCounters()` [src/search/classic/search.cc:1950-1984]() updates search statistics and checks stopping conditions.

**Sources:** [src/search/classic/search.cc:1950-1984](), [src/search/classic/search.cc:617-646]()

## Worker Threading Architecture

The search uses a two-level parallelization strategy: search workers for independent MCTS iterations and task workers for parallelizing tree traversal within a single iteration.

**Task Worker Auto-Detection Logic:**

From [src/search/classic/search.h:216-226]():
```cpp
if (backend runs on CPU):
    task_workers = 0  // Don't parallelize on CPU
else:
    working_threads = max(thread_count - 1, 1)
    task_workers = min(hardware_concurrency / working_threads - 1, 4)
```

**Sources:** [src/search/classic/search.h:216-239](), [src/search/classic/search.cc:1139-1157]()

## Task-Based Parallelization

Task workers parallelize the node selection phase (`GatherMinibatch()`) by splitting tree traversal across multiple threads.

### Task Execution Flow

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Queue as Task Queue
    participant TW1 as Task Worker 1
    participant TW2 as Task Worker 2
    participant Tree as Game Tree
    
    Main->>Queue: Add kGathering tasks
    Main->>Queue: Notify task_added_
    
    TW1->>Queue: Take task
    TW2->>Queue: Take task
    
    par Parallel Traversal
        TW1->>Tree: PickNodesToExtendTask()
        TW2->>Tree: PickNodesToExtendTask()
    end
    
    TW1->>Queue: Mark complete
    TW2->>Queue: Mark complete
    
    Main->>Queue: WaitForTasks()
    Main->>Main: Merge results
    Main->>Queue: Add kProcessing tasks
    
    par Parallel Processing
        TW1->>Main: ProcessPickedTask()
        TW2->>Main: ProcessPickedTask()
    end
```

**Task Distribution:**

From `PickNodesToExtend()` [src/search/classic/search.cc:1409-1502]():
1. Start with root node.
2. Select children with high scores.
3. Create gathering tasks for subtrees.
4. Task workers traverse subtrees independently.
5. Results are merged back into `minibatch_`.

**Sources:** [src/search/classic/search.cc:1409-1502](), [src/search/classic/search.h:373-399]()

## Node Lifecycle and Memory Management

### Virtual Loss Mechanism

The `n_in_flight_` field implements "virtual loss" to prevent multiple threads from exploring the same node simultaneously.

**Virtual Loss Functions:**

| Function | Purpose |
|----------|---------|
| `TryStartScoreUpdate()` | Atomically increment `n_in_flight_` if not colliding |
| `CancelScoreUpdate(multivisit)` | Decrement `n_in_flight_` if selection fails |
| `IncrementNInFlight(multivisit)` | Add extra virtual loss for multivisit |
| `FinalizeScoreUpdate(v,d,m,mv)` | Update Q/D/M, increment n, decrement `n_in_flight_` |

**Sources:** [src/search/classic/node.cc:348-393](), [src/search/classic/node.h:199-219]()

### Garbage Collection

Node deallocation happens asynchronously in a dedicated GC thread to avoid blocking search threads. The `NodeGarbageCollector` [src/search/classic/node.cc:55-118]() maintains a queue of node subtrees to delete.

**Sources:** [src/search/classic/node.cc:50-118](), [src/search/classic/node.cc:409-449]()

## Score Computation and Best Move Selection

### Best Move Selection

The search selects the best move based on visit counts and optionally temperature. When temperature T > 0, moves are sampled probabilistically: `P(edge_i) ∝ (N_i + offset)^(1/T)`.

**Sources:** [src/search/classic/search.cc:665-724](), [src/search/classic/search.cc:726-883]()

### UCI Info Output

The search periodically sends "info" commands to the UCI interface. Score conversion from WL to centipawns uses various formulas like centipawn (tan-based) or centipawn_2019.

**Sources:** [src/search/classic/search.cc:261-381](), [src/search/classic/search.cc:385-407]()

---

# Page: DAG Search with Transposition Tables

# DAG Search with Transposition Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/search/classic/node.cc](src/search/classic/node.cc)
- [src/search/classic/node.h](src/search/classic/node.h)
- [src/search/classic/params.cc](src/search/classic/params.cc)
- [src/search/classic/params.h](src/search/classic/params.h)
- [src/search/classic/search.cc](src/search/classic/search.cc)
- [src/search/classic/search.h](src/search/classic/search.h)
- [src/search/classic/stoppers/stoppers.cc](src/search/classic/stoppers/stoppers.cc)
- [src/search/dag_classic/node.cc](src/search/dag_classic/node.cc)
- [src/search/dag_classic/node.h](src/search/dag_classic/node.h)
- [src/search/dag_classic/params.h](src/search/dag_classic/params.h)
- [src/search/dag_classic/search.cc](src/search/dag_classic/search.cc)
- [src/search/dag_classic/search.h](src/search/dag_classic/search.h)

</details>



## Purpose and Scope

This page documents the DAG (Directed Acyclic Graph) search implementation in Leela Chess Zero, which extends the classic tree-based MCTS algorithm with transposition table support. The DAG search allows multiple paths in the search tree to converge to the same position, sharing evaluations and visit counts across transpositions.

For the classic tree-based MCTS implementation without transposition tables, see [Classic Search Implementation](#5.2). For general search parameters and stopping conditions that apply to both variants, see [Search Parameters and Stopping Conditions](#5.4).

**Sources:** [src/search/dag_classic/search.h:1-515](), [src/search/dag_classic/search.cc:1-2077](), [src/search/dag_classic/node.h:1-764]()

## Architectural Overview

The DAG search variant introduces a two-level node architecture where positions can be reached via multiple move sequences (transpositions). Instead of duplicating position evaluations across different paths, the DAG search shares the underlying position data while maintaining separate edge statistics for each approach path.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `Node` | High-level edge wrapper tracking visits and values for a specific path | [src/search/dag_classic/node.h:249-479]() |
| `LowNode` | Shared position data with edges, visits, and neural network evaluation | [src/search/dag_classic/node.h:484-764]() |
| `TranspositionTable` | Hash map from position hash to `LowNode` shared pointers | [src/search/dag_classic/search.h:172]() |
| `NodeGarbageCollector` | Asynchronous memory reclamation for deleted nodes | [src/search/dag_classic/node.h:144-151]() |
| `Edge` | Move with policy prior, stored in `LowNode` | [src/search/dag_classic/node.h:178-207]() |

**Sources:** [src/search/dag_classic/node.h:54-94](), [src/search/dag_classic/search.h:55-212]()

## Two-Level Node Architecture

### Node vs LowNode Structure

```mermaid
graph TB
    subgraph "Move Sequence 1: e2e4->e7e5->Nf3"
        N1["Node<br/>Move: e2e4<br/>N=100<br/>Q=0.2"]
        N2["Node<br/>Move: e7e5<br/>N=50<br/>Q=-0.1"]
        N3["Node<br/>Move: Nf3<br/>N=30<br/>Q=0.15"]
    end
    
    subgraph "Move Sequence 2: Nf3->e7e5->e2e4"
        N4["Node<br/>Move: Nf3<br/>N=80<br/>Q=0.18"]
        N5["Node<br/>Move: e7e5<br/>N=60<br/>Q=-0.12"]
        N6["Node<br/>Move: e2e4<br/>N=40<br/>Q=0.13"]
    end
    
    subgraph "Shared LowNode"
        LN["LowNode<br/>Position: after e4,e5,Nf3<br/>N=70 (total)<br/>WL=0.14<br/>edges_=[...]<br/>num_parents_=2"]
    end
    
    N1 --> N2
    N2 --> N3
    N3 -.shared_ptr.-> LN
    
    N4 --> N5
    N5 --> N6
    N6 -.shared_ptr.-> LN
```

**Diagram: Transposition Sharing via Two-Level Architecture**

The two-level architecture separates:
- **Node**: Path-specific statistics (N, Q, bounds) for reaching a position via a specific edge. [src/search/dag_classic/node.h:54-94]()
- **LowNode**: Position-specific data (edges, aggregate visits, neural network evaluation) shared across all paths. [src/search/dag_classic/node.h:54-94]()

**Sources:** [src/search/dag_classic/node.h:54-94](), [src/search/dag_classic/node.h:249-479](), [src/search/dag_classic/node.h:484-764]()

### Node Class Structure

The `Node` class represents a single edge in the search graph with path-specific statistics:

| Field | Type | Purpose |
|-------|------|---------|
| `low_node_` | `std::shared_ptr<LowNode>` | Pointer to shared position data |
| `wl_` | `double` | Win-loss value from this node's perspective |
| `d_` | `double` | Draw probability |
| `m_` | `float` | Moves-left estimate |
| `n_` | `uint32_t` | Completed visits via this edge |
| `n_in_flight_` | `std::atomic<uint32_t>` | Threads currently processing this node |
| `sibling_` | `atomic_unique_ptr<Node>` | Next sibling in parent's child list |
| `edge_` | `Edge` | Move and policy for this edge |
| `index_` | `uint16_t` | Index in parent's edge array |
| `terminal_type_` | `Terminal` | Whether node is terminal |

**Sources:** [src/search/dag_classic/node.h:249-479]()

### LowNode Class Structure

The `LowNode` class represents the actual chess position with data shared across all transpositions:

| Field | Type | Purpose |
|-------|------|---------|
| `edges_` | `std::unique_ptr<Edge[]>` | Array of legal moves with policy priors |
| `child_` | `atomic_unique_ptr<Node>` | Head of child node linked list |
| `wl_`, `d_`, `m_` | `double/float` | Aggregate position evaluation |
| `n_` | `uint32_t` | Total visits to this position |
| `num_edges_` | `uint8_t` | Number of legal moves |
| `num_parents_` | `std::atomic<uint32_t>` | Reference count for shared ownership |

**Sources:** [src/search/dag_classic/node.h:484-764]()

### Memory Layout Example

```mermaid
graph LR
    subgraph "Parent LowNode"
        PLN["LowNode<br/>edges_=[e2e4,d2d4,...]<br/>child_=ptr"]
    end
    
    subgraph "Sibling Chain"
        N1["Node idx=0<br/>move=e2e4<br/>low_node_=L1"]
        N2["Node idx=1<br/>move=d2d4<br/>low_node_=L2"]
        N3["Node idx=2<br/>move=Nf3<br/>low_node_=L3"]
    end
    
    subgraph "Child LowNodes"
        L1["LowNode<br/>after e2e4"]
        L2["LowNode<br/>after d2d4"]
        L3["LowNode<br/>after Nf3"]
    end
    
    PLN --> N1
    N1 --> N2
    N2 --> N3
    N3 --> NullPtr["nullptr"]
    
    N1 -.-> L1
    N2 -.-> L2
    N3 -.-> L3
```

**Diagram: Node Sibling Chain and LowNode References**

Children of a `LowNode` are stored as a linked list of `Node` objects (via `sibling_` pointers), where each `Node` may reference its own `LowNode` for the resulting position. [src/search/dag_classic/node.h:63-93]()

**Sources:** [src/search/dag_classic/node.h:63-93]()

## Transposition Table Integration

### TranspositionTable Structure

The transposition table is a hash map that enables position sharing. It is defined in `src/search/dag_classic/search.h` as:

```cpp
typedef absl::flat_hash_map<uint64_t, std::weak_ptr<LowNode>> TranspositionTable;
```

The table maps 64-bit position hashes to weak pointers to `LowNode` objects. Weak pointers allow the garbage collector to reclaim nodes when no search paths reference them. [src/search/dag_classic/search.h:172]()

**Sources:** [src/search/dag_classic/node.h:30](), [src/search/dag_classic/search.h:172]()

### Transposition Lookup Flow

```mermaid
sequenceDiagram
    participant SW as SearchWorker
    participant TT as TranspositionTable
    participant N as Node
    participant LN as LowNode
    participant GC as NodeGarbageCollector
    
    SW->>SW: PickNodeToExtend()
    SW->>TT: Lookup position hash
    
    alt TT Hit (position exists)
        TT-->>SW: weak_ptr<LowNode>
        SW->>SW: Lock weak_ptr
        alt LowNode still alive
            SW->>N: SetLowNode(shared_ptr)
            SW->>LN: AddParent()
        else LowNode expired
            SW->>TT: Erase expired entry
        end
    else TT Miss (new position)
        SW->>LN: Create new LowNode
        SW->>TT: Insert(hash, weak_ptr)
        SW->>N: SetLowNode(shared_ptr)
    end
    
    SW->>N: UnsetLowNode() when trimming
    N->>LN: RemoveParent()
    alt num_parents_ reaches 0
        LN->>GC: AddToGcQueue()
    end
```

**Diagram: Transposition Table Lookup and Lifecycle**

**Sources:** [src/search/dag_classic/search.cc:215-220](), [src/search/dag_classic/node.cc:144-151](), [src/search/dag_classic/node.cc:433-441]()

## Node Garbage Collection

### Why Garbage Collection is Needed

In the DAG search, nodes cannot be deleted immediately when removed from the search tree because:
1. Multiple `Node` objects may reference the same `LowNode` via `shared_ptr`. [src/search/dag_classic/node.h:60-66]()
2. Deleting a node recursively deletes its children via destructors. [src/search/dag_classic/node.cc:144-151]()
3. Deep recursion can overflow the stack with large subtrees.

The `NodeGarbageCollector` (implemented as a singleton) solves this by performing asynchronous reclamation. [src/search/dag_classic/node.cc:144-151]()

### Garbage Collection Flow

When a `LowNode` or `Node` is destroyed, it adds its child or sibling to the GC queue rather than deleting them directly:
- `LowNode::~LowNode()` calls `NodeGarbageCollector::Instance().AddToGcQueue(child_)`. [src/search/dag_classic/node.cc:144-146]()
- `Node::~Node()` calls `NodeGarbageCollector::Instance().AddToGcQueue(sibling_)`. [src/search/dag_classic/node.cc:148-151]()

This prevents deep recursive destruction calls on the search threads.

**Sources:** [src/search/dag_classic/node.cc:144-151]()

## Implementation Details

### Edge Policy Compression
Policy priors (P) are stored in a compressed 16-bit format to save memory. `Edge::SetP` rounds the 32-bit float to 16 bits, and `Edge::GetP` restores it by reshifting and setting assumed-on exponent bits. [src/search/dag_classic/node.cc:88-103]()

### M-Value Utility (MLH)
The `MEvaluator` class calculates utility adjustments to favor shorter wins and longer losses. It uses the `m_` (moves-left) field from nodes to adjust the Q-value during selection. [src/search/dag_classic/search.cc:80-150]()

### Atomic Task Management
To prevent races between task workers and the main thread during task resets, `ReadTaskCount` packs `task_count` and `tasks_taken` into a single atomic integer. [src/search/dag_classic/search.cc:163-180]()

**Sources:** [src/search/dag_classic/node.cc:88-103](), [src/search/dag_classic/search.cc:80-150](), [src/search/dag_classic/search.cc:163-180]()

---

# Page: Search Parameters and Stopping Conditions

# Search Parameters and Stopping Conditions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/search/classic/params.cc](src/search/classic/params.cc)
- [src/search/classic/params.h](src/search/classic/params.h)
- [src/search/classic/stoppers/alphazero.cc](src/search/classic/stoppers/alphazero.cc)
- [src/search/classic/stoppers/common.cc](src/search/classic/stoppers/common.cc)
- [src/search/classic/stoppers/common.h](src/search/classic/stoppers/common.h)
- [src/search/classic/stoppers/factory.cc](src/search/classic/stoppers/factory.cc)
- [src/search/classic/stoppers/legacy.cc](src/search/classic/stoppers/legacy.cc)
- [src/search/classic/stoppers/simple.cc](src/search/classic/stoppers/simple.cc)
- [src/search/classic/stoppers/simple.h](src/search/classic/stoppers/simple.h)
- [src/search/classic/stoppers/smooth.cc](src/search/classic/stoppers/smooth.cc)
- [src/search/classic/stoppers/stoppers.h](src/search/classic/stoppers/stoppers.h)
- [src/search/classic/stoppers/timemgr.h](src/search/classic/stoppers/timemgr.h)
- [src/search/dag_classic/node.cc](src/search/dag_classic/node.cc)
- [src/search/dag_classic/node.h](src/search/dag_classic/node.h)

</details>



This document covers the configurable parameters that control Leela Chess Zero's Monte Carlo Tree Search (MCTS) behavior and the various conditions that determine when search should terminate. This includes exploration vs exploitation balance, move selection temperature, time management, and resource constraints.

## Overview

The search system provides two main categories of control mechanisms:

1.  **Search Parameters** - Configuration values that influence how the MCTS algorithm explores and evaluates positions.
2.  **Stopping Conditions** - Criteria that determine when search should terminate and return the best move.

Both classic and DAG search variants share the same parameter and stopping condition infrastructure, implemented through the `BaseSearchParams` class and the `SearchStopper` interface hierarchy.

## Search Parameter Categories

Search parameters are managed by the `BaseSearchParams` class, which handles the mapping between UCI options and internal search variables.

### Parameter Mapping to Code Entities

The following diagram bridges the UCI/Command-line configuration space to the internal `BaseSearchParams` implementation.

```mermaid
graph TD
    subgraph "UCI Options (OptionsParser)"
        UCI_CPUCT["'Cpuct'"]
        UCI_TEMP["'Temperature'"]
        UCI_FPU["'FpuValue'"]
        UCI_CONT["'ContemptMode'"]
    end

    subgraph "BaseSearchParams (src/search/classic/params.h)"
        kCpuctId["kCpuctId"]
        kTemperatureId["kTemperatureId"]
        kFpuValueId["kFpuValueId"]
        kContemptModeId["kContemptModeId"]
        
        GetCpuct["GetCpuct()"]
        GetTemperature["GetTemperature()"]
        GetFpuValue["GetFpuValue()"]
        GetContemptMode["GetContemptMode()"]
    end

    UCI_CPUCT --> kCpuctId
    UCI_TEMP --> kTemperatureId
    UCI_FPU --> kFpuValueId
    UCI_CONT --> kContemptModeId

    kCpuctId -.-> GetCpuct
    kTemperatureId -.-> GetTemperature
    kFpuValueId -.-> GetFpuValue
    kContemptModeId -.-> GetContemptMode
```
**Sources:** [src/search/classic/params.h:59-124](), [src/search/classic/params.h:168-179]()

### CPUCT and Exploration Control
The CPUCT parameters control the exploration vs exploitation balance. The engine supports separate values for the root node and internal nodes.

| Parameter | Function | Description |
| :--- | :--- | :--- |
| `Cpuct` | `GetCpuct(false)` | Base exploration constant for internal nodes. |
| `CpuctAtRoot` | `GetCpuct(true)` | Base exploration constant for the root node. |
| `CpuctBase` | `GetCpuctBase()` | Denominator in the logarithmic CPUCT scaling formula. |
| `CpuctFactor` | `GetCpuctFactor()` | Multiplier for the logarithmic scaling of CPUCT. |

**Sources:** [src/search/classic/params.h:59-65](), [src/search/classic/params.cc:200-218]()

### Contempt and WDL Rescaling
Lc0 uses sophisticated WDL (Win/Draw/Loss) rescaling to handle contempt (playing for a win against weaker opponents or for a draw against stronger ones).

*   **Accurate WDL Model:** Uses `AccurateWDLRescaleParams` to calculate ratio and diff based on book exit bias and draw rate targets [src/search/classic/params.cc:92-116]().
*   **Simplified Model:** Uses `SimplifiedWDLRescaleParams` which fits a sigmoid to estimate draw rates based on absolute Elo levels [src/search/classic/params.cc:138-196]().

## Stopping Conditions Architecture

The stopping condition system uses a `ChainedSearchStopper` to combine multiple termination criteria. Each stopper implements the `SearchStopper` interface.

### Stopper Class Hierarchy

```mermaid
classDiagram
    class SearchStopper {
        <<interface>>
        +ShouldStop(IterationStats, StoppersHints) bool
        +OnSearchDone(IterationStats)
    }
    class ChainedSearchStopper {
        -vector<SearchStopper> stoppers_
        +AddStopper(SearchStopper)
    }
    class TimeLimitStopper {
        -int64_t time_limit_ms_
    }
    class VisitsStopper {
        -int64_t nodes_limit_
    }
    class SmartPruningStopper {
        -double smart_pruning_factor_
    }
    class KldGainStopper {
        -double min_gain_
    }

    SearchStopper <|-- ChainedSearchStopper
    SearchStopper <|-- TimeLimitStopper
    SearchStopper <|-- VisitsStopper
    SearchStopper <|-- SmartPruningStopper
    SearchStopper <|-- KldGainStopper
    TimeLimitStopper <|-- LegacyStopper
    VisitsStopper <|-- MemoryWatchingStopper
```
**Sources:** [src/search/classic/stoppers/stoppers.h:39-154](), [src/search/classic/stoppers/legacy.cc:57-67]()

### Concrete Stopper Types

1.  **Visits & Playouts:** `VisitsStopper` monitors the total node count, while `PlayoutsStopper` monitors nodes added in the current search [src/search/classic/stoppers/stoppers.h:54-79]().
2.  **Memory Watching:** `MemoryWatchingStopper` estimates the maximum allowed visits based on the `RamLimitMb` UCI option. It assumes an average of 30 moves per position for its "rough" estimation [src/search/classic/stoppers/common.cc:36-45](), [src/search/classic/stoppers/stoppers.h:83-90]().
3.  **KLD Gain:** `KldGainStopper` aborts the search if the policy (Kullback–Leibler divergence) gain per node falls below a threshold, indicating search convergence [src/search/classic/stoppers/common.cc:46-59](), [src/search/classic/stoppers/stoppers.h:126-137]().
4.  **Smart Pruning:** `SmartPruningStopper` saves time by stopping search when no other move can mathematically overtake the current best move given the remaining time budget [src/search/classic/stoppers/common.cc:60-70](), [src/search/classic/stoppers/stoppers.h:143-153]().

## Time Management

Lc0 supports multiple time management strategies via the `TimeManager` interface. The specific manager is selected via the `TimeManager` UCI option (default: `legacy`).

### Time Manager Variants

| Type | Class/Factory | Logic Description |
| :--- | :--- | :--- |
| **Legacy** | `LegacyTimeManager` | Uses a log-logistic distribution to estimate moves remaining based on current ply [src/search/classic/stoppers/legacy.cc:37-53](). |
| **Simple** | `SimpleTimeManager` | Uses a fixed percentage of remaining time, adjusted by ply count and increment ratio [src/search/classic/stoppers/simple.cc:35-72](). |
| **Smooth** | `SmoothTimeManager` | A complex manager that tracks NPS trends, tree reuse, and uses a "piggybank" for saved time [src/search/classic/stoppers/smooth.cc:43-128](). |
| **AlphaZero**| `AlphazeroTimeManager`| Implementation based on the original AlphaZero paper's time allocation. |

### The Chained Initialization Flow

When a search starts (e.g., via UCI `go`), the `MakeTimeManager` factory constructs the selected manager and wraps it in a `CommonTimeManager` to handle global constraints like `MoveOverhead` and `RamLimitMb`.

```mermaid
sequenceDiagram
    participant UCI as UCI Loop
    participant Factory as stoppers/factory.cc
    participant TM as TimeManager (Legacy/Smooth)
    participant Chain as ChainedSearchStopper

    UCI->>Factory: MakeTimeManager(options)
    Factory->>TM: Create specific manager
    Factory->>TM: MakeCommonTimeManager wrapper
    UCI->>TM: GetStopper(GoParams, Position)
    TM->>Chain: new ChainedSearchStopper()
    TM->>Chain: AddStopper(TimeLimitStopper)
    TM->>Chain: AddStopper(VisitsStopper)
    TM->>Chain: AddStopper(SmartPruningStopper)
    Chain-->>UCI: Return Stopper to Search
```
**Sources:** [src/search/classic/stoppers/factory.cc:75-116](), [src/search/classic/stoppers/common.cc:118-165]()

## Configuration Options

Common stopper options are populated via `PopulateCommonStopperOptions` and `PopulateTimeManagementOptions`.

*   **MoveOverheadMs:** Time subtracted from total budget to compensate for network/GUI lag [src/search/classic/stoppers/factory.cc:44-51]().
*   **Slowmover:** Multiplier for budgeted time (default 1.0). Values > 1.0 make the engine think longer [src/search/classic/stoppers/factory.cc:59-65]().
*   **NodesAsPlayouts:** If true, `go nodes` refers to new nodes rather than total tree nodes [src/search/classic/stoppers/common.cc:79-84]().

**Sources:** [src/search/classic/stoppers/common.cc:88-96](), [src/search/classic/stoppers/factory.cc:68-73]()

---

# Page: Neural Network System

# Neural Network System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backend.cc](src/neural/backend.cc)
- [src/neural/backend.h](src/neural/backend.h)
- [src/neural/backends/network_demux.cc](src/neural/backends/network_demux.cc)
- [src/neural/backends/xla/network_xla.cc](src/neural/backends/xla/network_xla.cc)
- [src/neural/backends/xla/xla_runner.cc](src/neural/backends/xla/xla_runner.cc)
- [src/neural/backends/xla/xla_runner.h](src/neural/backends/xla/xla_runner.h)
- [src/neural/batchsplit.cc](src/neural/batchsplit.cc)
- [src/neural/factory.cc](src/neural/factory.cc)
- [src/neural/factory.h](src/neural/factory.h)
- [src/neural/loader.cc](src/neural/loader.cc)
- [src/neural/loader.h](src/neural/loader.h)
- [src/neural/memcache.cc](src/neural/memcache.cc)
- [src/neural/memcache.h](src/neural/memcache.h)
- [src/neural/network.h](src/neural/network.h)
- [src/neural/register.cc](src/neural/register.cc)
- [src/neural/register.h](src/neural/register.h)
- [src/neural/wrapper.cc](src/neural/wrapper.cc)
- [src/neural/wrapper.h](src/neural/wrapper.h)

</details>



## Purpose and Scope

The Neural Network System provides the infrastructure for neural network inference in Leela Chess Zero. This system abstracts neural network evaluation across multiple hardware backends (CUDA, cuDNN, ONNX variants, BLAS, Metal, OpenCL, XLA) and provides weight loading, caching, batching, and performance optimization capabilities. The system bridges between the chess search algorithm and the underlying neural network implementations.

This page provides an overview of the neural network system architecture, the dual abstraction layers (`Network` and `Backend`), and the evaluation pipeline. For detailed information:

- **Network registration and backend selection**: See [Network Factory and Backend Architecture](#6.1)
- **Weight file loading and protocol buffers**: See [Weights Loading and Protocol Buffers](#6.2)
- **CUDA/cuDNN implementations**: See [CUDA and cuDNN Backends](#6.3)
- **CPU and alternative backends**: See [CPU and Alternative Backends](#6.4)
- **ONNX model support**: See [ONNX Model Integration](#6.5)
- **XLA/HLO compilation**: See [XLA and HLO Compilation](#6.6)
- **Caching mechanisms**: See [Neural Network Caching](#6.7)

For search algorithm integration, see page 5 Search Algorithm.

## System Architecture

The neural network system is organized in multiple abstraction layers, each providing specific functionality while maintaining clean separation of concerns.

### Component Overview

```mermaid
graph TB
    subgraph "Application Layer"
        Search["Search<br/>(Search class)"]
        SelfPlay["SelfPlayTournament"]
        Benchmark["Benchmark Tools"]
    end
    
    subgraph "Weight Loading System"
        WeightsFile["WeightsFile<br/>(pblczero::Net protobuf)"]
        LoadWeights["LoadWeights()<br/>loader.cc"]
        LayerAdapter["LayerAdapter<br/>(LINEAR16/FLOAT16/BFLOAT16/FLOAT32)"]
    end
    
    subgraph "Factory and Registration"
        NetworkFactory["NetworkFactory<br/>(singleton)"]
        REGISTER_NETWORK["REGISTER_NETWORK macro<br/>(static registration)"]
        BackendManager["BackendManager<br/>(singleton)"]
    end
    
    subgraph "Backend Enhancement Layers"
        Backend["Backend interface"]
        MemCache["MemCache<br/>(CachingBackend)"]
        BatchSplit["BatchSplittingBackend"]
        NetworkAsBackend["NetworkAsBackend"]
    end
    
    subgraph "Network Interface Layer"
        Network["Network interface"]
        NetworkComputation["NetworkComputation"]
        NetworkCapabilities["NetworkCapabilities"]
    end
    
    subgraph "Hardware Implementations"
        CudaNetwork["CudaNetwork"]
        CudnnNetwork["CudnnNetwork"]
        ONNXBackends["ONNX Backends"]
        BlasNetwork["BlasNetwork"]
        XlaRunner["XlaRunner"]
    end
    
    LoadWeights --> WeightsFile
    WeightsFile --> LayerAdapter
    LayerAdapter --> NetworkFactory
    
    REGISTER_NETWORK -.->|"registers"| NetworkFactory
    NetworkFactory --> BackendManager
    
    Search --> Backend
    SelfPlay --> Backend
    Benchmark --> Backend
    
    Backend --> MemCache
    MemCache --> BatchSplit
    BatchSplit --> NetworkAsBackend
    
    NetworkAsBackend --> Network
    Network --> NetworkComputation
    Network --> NetworkCapabilities
    
    NetworkFactory --> CudaNetwork
    NetworkFactory --> CudnnNetwork
    NetworkFactory --> ONNXBackends
    NetworkFactory --> BlasNetwork
    NetworkFactory --> XlaRunner
```

**System Architecture: Neural Network Evaluation Pipeline**

Sources: [src/neural/backend.h:89-125](), [src/neural/network.h:116-126](), [src/neural/factory.h:42-109](), [src/neural/loader.h:38-60](), [src/neural/memcache.cc:60-98]()

### Dual Abstraction Layers

The system provides two primary interfaces that serve different purposes:

| Interface | Purpose | Used By | Key Methods | Implementation Location |
|-----------|---------|---------|-------------|------------------------|
| `Network` | Raw neural network inference | Backend adapters | `NewComputation()`, `GetCapabilities()` | [src/neural/network.h:116-126]() |
| `Backend` | High-level evaluation interface | Search algorithms | `CreateComputation()`, `GetCachedEvaluation()` | [src/neural/backend.h:89-125]() |

The `Backend` interface provides additional functionality like caching, configuration management, and batch optimization that the search algorithm requires, while `Network` focuses purely on neural network inference.

**Design Rationale**: The dual-layer architecture allows backends to wrap `Network` implementations with performance enhancements (caching, batching) while keeping the core neural network inference logic separate. This is implemented through the `NetworkAsBackend` adapter class that bridges the two interfaces.

Sources: [src/neural/backend.h:89-125](), [src/neural/network.h:116-126](), [src/neural/wrapper.cc:49-97]()

## Weight File Format and Loading

The neural network weights are stored in Protocol Buffer format, compressed with gzip.

### Weight File Structure

The weight file format is defined as the `pblczero::Net` message, which is aliased as `WeightsFile` in the engine code [src/neural/loader.h:44]().

| Field | Purpose |
|-------|---------|
| `magic` | Magic number `0x1c0` for validation [src/neural/loader.cc:57]() |
| `min_version` | Minimum engine version required for compatibility [src/neural/loader.cc:168-171]() |
| `format` | Network architecture and encoding information [src/neural/loader.cc:109-111]() |
| `weights` | Network layer weights (for native formats) |

### Weight Loading Process

```mermaid
graph TB
    Discovery["DiscoverWeightsFile()<br/>Search directories"]
    Location["LoadWeights(location)<br/>(path, &lt;autodiscover&gt;, &lt;embed&gt;)"]
    Decompress["DecompressGzip()<br/>zlib decompression"]
    Parse["ParseWeightsProto()<br/>Protobuf parsing"]
    Validate["Validation<br/>(magic, version check)"]
    FixOlder["FixOlderWeightsFile()<br/>Compatibility fixes"]
    WeightsFile["WeightsFile object<br/>(pblczero::Net)"]
    
    Location --> Discovery
    Discovery --> Decompress
    Decompress --> Parse
    Parse --> Validate
    Validate --> FixOlder
    FixOlder --> WeightsFile
```

**Weight File Loading Pipeline**

The loading process handles three scenarios via `LoadWeights()` [src/neural/loader.h:54]():
- **File path**: Direct loading from specified file.
- **`<autodiscover>`**: Searches directories for the newest compatible weights file [src/neural/loader.h:59]().
- **`<embed>`**: Extracts weights appended to the `lc0` executable binary [src/neural/loader.cc:70-80]().

Sources: [src/neural/loader.cc:59-106](), [src/neural/loader.cc:108-158](), [src/neural/loader.cc:160-191](), [src/neural/loader.h:47-60]()

## Evaluation Pipeline

The neural network evaluation follows a structured pipeline from chess positions to evaluation results.

### Evaluation Flow

```mermaid
graph TB
    subgraph "Input Preparation"
        Position["Position<br/>(chess position)"]
        LegalMoves["Legal Moves<br/>(move list)"]
        EncodeInput["EncodePositionForNN()<br/>(encoder.cc)"]
        InputPlanes["InputPlanes<br/>(112 planes × 64 squares)"]
    end
    
    subgraph "Backend Computation"
        CreateComp["CreateComputation()<br/>(Backend interface)"]
        AddInput["AddInput(pos, result)<br/>(BackendComputation)"]
        CacheCheck["MemCache lookup<br/>(HashKeyedCache)"]
    end
    
    subgraph "Network Inference"
        CacheHit{Cache Hit?}
        NetworkComp["NetworkComputation<br/>(hardware backend)"]
        NNInference["ComputeBlocking()<br/>(hardware execution)"]
    end
    
    subgraph "Output Processing"
        RawOutput["Raw NN Output<br/>{Q, D, M, Policy}"]
        SoftmaxPolicy["SoftmaxPolicy()<br/>(wrapper.cc)"]
        GetEvalResult["EvalResultPtr populated"]
    end
    
    Position --> EncodeInput
    LegalMoves --> EncodeInput
    EncodeInput --> InputPlanes
    InputPlanes --> CreateComp
    CreateComp --> AddInput
    AddInput --> CacheCheck
    CacheCheck --> CacheHit
    CacheHit -->|Miss| NetworkComp
    NetworkComp --> NNInference
    NNInference --> RawOutput
    CacheHit -->|Hit| RawOutput
    RawOutput --> SoftmaxPolicy
    SoftmaxPolicy --> GetEvalResult
```

**Neural Network Evaluation Pipeline**

Sources: [src/neural/backend.h:75-87](), [src/neural/network.h:56-71](), [src/neural/wrapper.cc:100-133](), [src/neural/memcache.cc:100-150]()

### Input and Output Data Structures

The system processes chess positions through standardized data structures:

**Backend Input Format**

The `BackendComputation::AddInput()` method accepts positions through the `EvalPosition` structure [src/neural/backend.h:70-73]():

```cpp
struct EvalPosition {
  std::span<const Position> pos;
  std::span<const Move> legal_moves;
};
```

**Network Input Format**

The `NetworkComputation::AddInput()` method receives encoded positions as `InputPlanes` [src/neural/network.h:53]():

- 112 input planes (`kInputPlanes`) [src/neural/network.h:38]().
- Each plane is a 64-bit mask plus a float value for memory efficiency [src/neural/network.h:43-52]().

**Network Output Format**

The `NetworkComputation` returns evaluation components via specific getters [src/neural/network.h:65-69]():

| Method | Return Type | Description |
|--------|-------------|-------------|
| `GetQVal(sample)` | `float` | Win/Loss expectation (Q-value) |
| `GetDVal(sample)` | `float` | Draw probability (D-value) |
| `GetMVal(sample)` | `float` | Moves-left expectation (M-value) |
| `GetPVal(sample, move_id)` | `float` | Policy logit for a specific move |

Sources: [src/neural/backend.h:52-73](), [src/neural/network.h:38-71]()

## Network Factory and Backend Registration

The `NetworkFactory` singleton manages backend registration and creation. Backends register themselves at program startup using the `REGISTER_NETWORK` macro [src/neural/factory.h:141-142]().

### Factory Registration System

```mermaid
graph TB
    subgraph "Static Registration"
        REGISTER_NETWORK["REGISTER_NETWORK macro"]
        NetworkReg["NetworkFactory::Register<br/>constructor"]
        BackendReg["BackendManager::Register<br/>constructor"]
    end
    
    subgraph "NetworkFactory Singleton"
        Singleton["NetworkFactory::Get()"]
        FactoryList["vector&lt;Factory&gt; factories_"]
    end
    
    subgraph "Backend Creation"
        LoadNetwork["LoadNetwork(options)"]
        CreateNetwork["Create(name, weights, options)"]
    end
    
    REGISTER_NETWORK --> NetworkReg
    REGISTER_NETWORK --> BackendReg
    NetworkReg --> Singleton
    Singleton --> FactoryList
    LoadNetwork --> CreateNetwork
    CreateNetwork --> FactoryList
```

**Network Factory Registration and Creation Process**

Sources: [src/neural/factory.h:42-109](), [src/neural/factory.cc:40-80](), [src/neural/register.h:37-72]()

### Priority-Based Backend Selection

The factory maintains backends sorted by priority. The backend with the highest priority is used as the default if none is specified [src/neural/factory.h:52-53](). Priority logic is handled in `NetworkFactory::RegisterNetwork()` [src/neural/factory.cc:50-54]().

## Neural Network Caching

The `MemCache` layer [src/neural/memcache.cc:60-98]() provides hash-based caching of neural network evaluations to avoid redundant computation.

**Cache Architecture**:
- Uses `HashKeyedCache<CachedValue>` [src/neural/memcache.cc:95]().
- Keys are generated from position hashes via `ComputeEvalPositionHash()` [src/neural/memcache.cc:41-43]().
- Evaluations are fetched immediately if present, returning `FETCHED_IMMEDIATELY` [src/neural/memcache.cc:126]().
- Cache size is configurable via `kNNCacheSizeId` [src/neural/memcache.cc:64]().

For detailed caching implementation, see [Neural Network Caching](#6.7).

Sources: [src/neural/memcache.cc:36-185](), [src/neural/memcache.h:34-45]()

## XLA and Hardware Runners

Modern backends like XLA utilize specialized runners such as `XlaRunner` [src/neural/backends/xla/xla_runner.h]().

**XLA Runner Features**:
- Manages `PjrtClient` for hardware interaction [src/neural/backends/xla/xla_runner.cc:111]().
- Compiles HLO modules for specific batch sizes [src/neural/backends/xla/xla_runner.cc:122-141]().
- Handles device memory transfers for frozen inputs (weights) and activation buffers [src/neural/backends/xla/xla_runner.cc:143-170]().

Sources: [src/neural/backends/xla/xla_runner.cc:110-195]()

---

# Page: Network Factory and Backend Architecture

# Network Factory and Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backend.cc](src/neural/backend.cc)
- [src/neural/backend.h](src/neural/backend.h)
- [src/neural/backends/network_demux.cc](src/neural/backends/network_demux.cc)
- [src/neural/backends/xla/network_xla.cc](src/neural/backends/xla/network_xla.cc)
- [src/neural/backends/xla/xla_runner.cc](src/neural/backends/xla/xla_runner.cc)
- [src/neural/backends/xla/xla_runner.h](src/neural/backends/xla/xla_runner.h)
- [src/neural/batchsplit.cc](src/neural/batchsplit.cc)
- [src/neural/batchsplit.h](src/neural/batchsplit.h)
- [src/neural/factory.cc](src/neural/factory.cc)
- [src/neural/factory.h](src/neural/factory.h)
- [src/neural/memcache.cc](src/neural/memcache.cc)
- [src/neural/memcache.h](src/neural/memcache.h)
- [src/neural/network.h](src/neural/network.h)
- [src/neural/register.cc](src/neural/register.cc)
- [src/neural/register.h](src/neural/register.h)
- [src/neural/wrapper.cc](src/neural/wrapper.cc)
- [src/neural/wrapper.h](src/neural/wrapper.h)

</details>



## Purpose and Scope

This document describes the `NetworkFactory` and `BackendManager` systems that enable lc0 to support multiple neural network inference backends (CUDA, cuDNN, ONNX, OpenBLAS, XLA, etc.). It covers:

- The factory pattern implementation for creating backend and network instances.
- The `REGISTER_NETWORK` macro used for static registration.
- The priority-based backend selection mechanism.
- The wrapper system that bridges the legacy `Network` interface to the modern `Backend` architecture.
- Performance optimization layers like `MemCache` and `BatchSplittingBackend`.

## Overview

The neural network backend system uses a factory pattern with static registration to support multiple inference engines without compile-time coupling. The codebase currently maintains two parallel registration systems as it transitions to a more robust `Backend` interface:
1. **NetworkFactory**: The legacy system managing `Network` objects. [src/neural/factory.h:42-109]()
2. **BackendManager**: The modern system managing `Backend` objects. [src/neural/register.h:37-72]()

The system supports:
- **Priority-based selection**: Higher priority backends are selected first when available. [src/neural/factory.cc:50-54]()
- **Default backend**: Compile-time default specified via `DEFAULT_BACKEND` macro. [src/neural/factory.cc:58-60]()
- **Dynamic creation**: Backends are instantiated only when needed. [src/neural/factory.cc:70-80]()
- **Layered Wrappers**: Features like caching and batch splitting are implemented as decorators around core backends. [src/neural/memcache.cc:60-98](), [src/neural/batchsplit.cc:33-57]()

Sources: [src/neural/factory.h:1-144](), [src/neural/register.h:1-80](), [src/neural/factory.cc:1-116]()

## Core Entities and Interfaces

The architecture distinguishes between the low-level `Network` (computational engine) and the high-level `Backend` (search-facing evaluator).

### Entity Association Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        eval["Neural Evaluator"]
        cache["Result Cache"]
        split["Batch Manager"]
    end

    subgraph "Code Entity Space"
        eval --> B["Backend (Interface)"]
        eval --> N["Network (Legacy Interface)"]
        B -- "wrapped by" --> MC["MemCache (CachingBackend)"]
        B -- "wrapped by" --> BS["BatchSplittingBackend"]
        N -- "adapted by" --> NAB["NetworkAsBackend"]
    end

    B --- [src/neural/backend.h:89-125]
    N --- [src/neural/network.h:116-126]
    NAB --- [src/neural/wrapper.cc:49-98]
    MC --- [src/neural/memcache.cc:60-98]
```
Sources: [src/neural/backend.h:89-125](), [src/neural/network.h:116-126](), [src/neural/wrapper.cc:49-98](), [src/neural/memcache.cc:60-98]()

### Key Interfaces

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `Network` | Legacy interface for NN computation. | `NewComputation()`, `GetCapabilities()` |
| `NetworkComputation` | Per-thread computation state for `Network`. | `AddInput()`, `ComputeBlocking()` |
| `Backend` | Modern evaluator interface. | `CreateComputation()`, `GetAttributes()` |
| `BackendComputation` | Batching state for `Backend`. | `AddInput()`, `ComputeBlocking()`, `UsedBatchSize()` |

Sources: [src/neural/network.h:56-126](), [src/neural/backend.h:43-125]()

## Registration and Factory System

### The REGISTER_NETWORK Macro

Backends register themselves using the `REGISTER_NETWORK` macro. This macro performs a dual registration to both the legacy `NetworkFactory` and the modern `BackendManager`.

```cpp
#define REGISTER_NETWORK(name, func, priority) \
  REGISTER_NETWORK_WITH_COUNTER(name, func, priority, __LINE__)
```

The macro expands to create two static registration objects:
1. `NetworkFactory::Register`: Adds the backend to the `NetworkFactory` singleton. [src/neural/factory.cc:45-49]()
2. `BackendManager::Register`: Wraps the `Network` factory function into a `NetworkAsBackendFactory` and adds it to `BackendManager`. [src/neural/factory.h:120-126]()

Sources: [src/neural/factory.h:111-143](), [src/neural/register.h:62-67]()

### Registration Sequence

```mermaid
sequenceDiagram
    participant SI as "Static Initialization"
    participant M as "REGISTER_NETWORK Macro"
    participant NF as "NetworkFactory Singleton"
    participant BM as "BackendManager Singleton"
    
    SI->>M: "Expansion at __LINE__"
    M->>NF: "RegisterNetwork(name, factory, priority)"
    NF->>NF: "factories_.emplace_back()"
    NF->>NF: "std::sort(factories_)"
    M->>BM: "AddBackend(NetworkAsBackendFactory)"
    BM->>BM: "algorithms_.push_back()"
```
Sources: [src/neural/factory.cc:50-54](), [src/neural/register.cc:37-41]()

## Backend Selection and Priority

The system selects backends based on a priority integer. Higher values indicate more specialized/performant backends.

| Backend Type | Typical Priority |
|--------------|------------------|
| cuDNN        | 120              |
| CUDA         | 104              |
| XLA          | 100              |
| DNNL/oneDNN  | 50-60            |
| OpenBLAS     | 40               |

The `GetBackendNames()` method returns backends sorted by priority. If a `DEFAULT_BACKEND` is defined at compile-time, it is moved to the front of the list. [src/neural/register.cc:42-63]()

Sources: [src/neural/register.cc:42-63](), [src/neural/factory.cc:56-68]()

## Backend Wrappers and Optimizations

### NetworkAsBackend Wrapper
This class bridges the gap between the old `Network` interface and the new `Backend` interface. It handles:
- **Position Encoding**: Converts `EvalPosition` to `InputPlanes` using `EncodePositionForNN`. [src/neural/wrapper.cc:112-114]()
- **Softmax Policy**: Applies temperature-scaled softmax to the raw policy output from the network. [src/neural/wrapper.cc:135-156]()
- **History Management**: Handles `fill_empty_history` options (`fen_only`, `always`, `no`). [src/neural/wrapper.cc:42-47]()

Sources: [src/neural/wrapper.cc:49-169]()

### MemCache (Neural Network Caching)
The `MemCache` is a `CachingBackend` wrapper that uses a `HashKeyedCache` to store evaluation results.
- **Key**: Computed from the current position hash. [src/neural/memcache.cc:41-43]()
- **Behavior**: `AddInput` first checks the cache. If a hit occurs, it returns `FETCHED_IMMEDIATELY`. Otherwise, it enqueues the request to the wrapped backend and caches the result after `ComputeBlocking`. [src/neural/memcache.cc:112-149]()

Sources: [src/neural/memcache.cc:60-160]()

### BatchSplittingBackend
This wrapper ensures that batches do not exceed the `maximum_batch_size` reported by the underlying backend. If `AddInput` would exceed the limit, it triggers an immediate `ComputeBlocking` on the current batch before starting a new one. [src/neural/batchsplit.cc:72-76]()

Sources: [src/neural/batchsplit.cc:59-89]()

## Execution Flow: Evaluating a Position

```mermaid
graph TD
    S["Search Algorithm"] --> B["Backend::CreateComputation()"]
    B --> MC["MemCache::AddInput(pos)"]
    MC -- "Cache Hit" --> R["Return FETCHED_IMMEDIATELY"]
    MC -- "Cache Miss" --> BS["BatchSplitting::AddInput(pos)"]
    BS --> NAB["NetworkAsBackend::AddInput(pos)"]
    NAB --> E["EncodePositionForNN()"]
    NAB --> NC["NetworkComputation::AddInput(planes)"]
    
    S --> CB["BackendComputation::ComputeBlocking()"]
    CB --> NCC["NetworkComputation::ComputeBlocking()"]
    NCC --> SP["SoftmaxPolicy()"]
    SP --> MCC["MemCache::Insert(result)"]
```
Sources: [src/neural/wrapper.cc:100-134](), [src/neural/memcache.cc:100-150](), [src/neural/batchsplit.cc:59-89]()

## Configuration Management

The `BackendConfiguration` struct uniquely identifies a backend setup by its weights path, backend name, and backend-specific options string. [src/neural/factory.h:71-85]()

The `LoadNetwork` static method:
1. Loads weights via `LoadWeights(net_path)`. [src/neural/factory.cc:105]()
2. Parses backend-specific options into a sub-dictionary. [src/neural/factory.cc:107]()
3. Instantiates the backend via the factory. [src/neural/factory.cc:109]()
4. Validates that all provided options were consumed. [src/neural/factory.cc:111]()

Sources: [src/neural/factory.cc:82-113](), [src/neural/factory.h:71-85]()

---

# Page: Weights Loading and Protocol Buffers

# Weights Loading and Protocol Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto/hlo.proto](proto/hlo.proto)
- [proto/net.proto](proto/net.proto)
- [proto/onnx.proto](proto/onnx.proto)
- [scripts/compile_proto.py](scripts/compile_proto.py)
- [src/neural/loader.cc](src/neural/loader.cc)
- [src/neural/loader.h](src/neural/loader.h)
- [src/neural/network_legacy.cc](src/neural/network_legacy.cc)
- [src/neural/network_legacy.h](src/neural/network_legacy.h)
- [src/utils/protomessage.cc](src/utils/protomessage.cc)
- [src/utils/protomessage.h](src/utils/protomessage.h)
- [src/utils/weights_adapter.cc](src/utils/weights_adapter.cc)
- [src/utils/weights_adapter.h](src/utils/weights_adapter.h)

</details>



## Purpose and Scope

This document describes the system for loading neural network weights from disk and the Protocol Buffer definitions that structure them. It covers weight file discovery, decompression, protobuf parsing, the `FixOlderWeightsFile` compatibility logic, and the `LayerAdapter` system that handles different weight encodings.

---

## Weight File Format Overview

Lc0 stores neural network weights in a custom Protocol Buffer format, typically compressed with gzip. Each weight file is a serialized `pblczero::Net` protobuf message containing metadata and hierarchical weight data.

**Weight File Structure**

```mermaid
graph TB
    WeightFile["Weight File<br/>.pb.gz"]
    GzipDecompress["Gzip Decompression"]
    ProtobufData["Protobuf Binary Data"]
    NetMessage["pblczero::Net Message"]
    
    WeightFile --> GzipDecompress
    GzipDecompress --> ProtobufData
    ProtobufData --> NetMessage
    
    subgraph "Net Message Contents"
        Magic["magic: 0x1c0"]
        MinVersion["min_version: EngineVersion"]
        Format["format: Format"]
        Weights["weights: Weights"]
        OnnxModel["onnx_model: OnnxModel (optional)"]
    end
    
    NetMessage --> Magic
    NetMessage --> MinVersion
    NetMessage --> Format
    NetMessage --> Weights
    NetMessage --> OnnxModel
    
    subgraph "Format Message"
        NetworkFormat["network_format: NetworkFormat"]
        WeightsEncoding["weights_encoding: LINEAR16/FLOAT16/etc"]
    end
    
    Format --> NetworkFormat
    Format --> WeightsEncoding
    
    subgraph "Weights Message"
        InputConv["input: ConvBlock"]
        Residuals["residual: repeated Residual"]
        PolicyHead["policy/policy_heads: PolicyHead(s)"]
        ValueHead["value/value_heads: ValueHead(s)"]
        Encoders["encoder: repeated EncoderLayer"]
    end
    
    Weights --> InputConv
    Weights --> Residuals
    Weights --> PolicyHead
    Weights --> ValueHead
    Weights --> Encoders
```

Sources: [proto/net.proto:402-411](), [src/neural/loader.cc:57]()

---

## Weight File Discovery

### Auto-Discovery Algorithm

When the weight location is set to `<autodiscover>`, lc0 searches for weight files in multiple directories (binary path, user data, and system data) [src/neural/loader.cc:230-278](). It filters files by size (≥500KB) and modification time, attempting to parse candidates from newest to oldest until a valid weight file is found [src/neural/loader.cc:246-270]().

### Embedded Weights

Lc0 supports embedding weight files directly into the executable. When `<embed>` is specified, the loader reads from the end of the binary:

1. Seeks to 8 bytes from end of file [src/neural/loader.cc:74]().
2. Reads 4-byte size and 4-byte magic (`0x2130634c` = "Lc0!") [src/neural/loader.cc:74-75]().
3. Seeks back `size + 8` bytes from end [src/neural/loader.cc:79]().
4. Decompresses gzip data starting at that position [src/neural/loader.cc:82]().

Sources: [src/neural/loader.cc:70-80](), [src/neural/loader.cc:218-220]()

---

## Loading and Decompression

### Main Loading Functions

The loading system provides primary entry points in `loader.cc`:
- `LoadWeights(location)`: Dispatches between autodiscover, embedded, or direct file path [src/neural/loader.cc:214-228]().
- `LoadWeightsFromFile(filename)`: Coordinates decompression and protobuf parsing [src/neural/loader.cc:195-212]().

**LoadWeights Function Dispatch**

```mermaid
flowchart LR
    LoadWeights["LoadWeights(location)"]
    
    CheckLocation{"location value?"}
    LoadWeights --> CheckLocation
    
    AutoDiscover["<autodiscover>"]
    Embed["<embed>"]
    FilePath["Filename"]
    
    CheckLocation --> AutoDiscover
    CheckLocation --> Embed
    CheckLocation --> FilePath
    
    DiscoverWeightsFile["DiscoverWeightsFile()"]
    BinaryName["CommandLine::BinaryName()"]
    DirectPath["Use location as path"]
    
    AutoDiscover --> DiscoverWeightsFile
    Embed --> BinaryName
    FilePath --> DirectPath
    
    LoadWeightsFromFile["LoadWeightsFromFile(path)"]
    
    DiscoverWeightsFile --> LoadWeightsFromFile
    BinaryName --> LoadWeightsFromFile
    DirectPath --> LoadWeightsFromFile
    
    DecompressGzip["DecompressGzip(filename)"]
    LoadWeightsFromFile --> DecompressGzip
    
    ParseWeightsProto["ParseWeightsProto(buffer)"]
    DecompressGzip --> ParseWeightsProto
    
    WeightsFile["Return WeightsFile"]
    ParseWeightsProto --> WeightsFile
```

Sources: [src/neural/loader.cc:214-228](), [src/neural/loader.h:49-54]()

### Gzip Decompression

The `DecompressGzip` function uses `zlib` to decompress weight files. It starts with an 8MB buffer and doubles it as needed to accommodate the uncompressed data [src/neural/loader.cc:59-106]().

---

## Protocol Buffer Structure

The `pblczero::Net` message is the top-level container defined in `proto/net.proto`.

### Weights and Layer Structure

The `Weights` message contains components like `ConvBlock`, `Residual`, and `EncoderLayer` [proto/net.proto:37-123](). Each of these contains `Layer` messages which store the actual numeric parameters.

| Component | Protobuf Message | Description |
|-----------|------------------|-------------|
| `ConvBlock` | `Weights::ConvBlock` | Weights, biases, and Batch Norm parameters [proto/net.proto:53-60]() |
| `Residual` | `Weights::Residual` | Two `ConvBlock` messages and an optional `SEunit` [proto/net.proto:71-75]() |
| `EncoderLayer`| `Weights::EncoderLayer`| Multi-head attention (`MHA`) and feed-forward (`FFN`) [proto/net.proto:116-123]() |
| `Layer` | `Weights::Layer` | The base storage for tensor data [proto/net.proto:38-51]() |

Sources: [proto/net.proto:37-264]()

---

## Layer Encoding and Adapter System

### Layer Encodings

The `Weights::Layer` message supports several encoding formats [proto/net.proto:42-48]():
- `LINEAR16`: 16-bit linearly quantized values with `min_val` and `max_val` range.
- `FLOAT16`: IEEE half-precision floating point.
- `BFLOAT16`: Brain floating point format.
- `FLOAT32`: Full precision floating point.

### LayerAdapter Class

The `LayerAdapter` class (defined in `src/utils/weights_adapter.h`) provides a unified interface for reading weight data regardless of encoding. It implements a random-access iterator that transparently decodes values on access [src/utils/weights_adapter.cc:40-62]().

**LayerAdapter Entity Association**

```mermaid
graph TB
    subgraph "Code Entity Space"
        LA["LayerAdapter"]
        LAI["LayerAdapter::Iterator"]
        EV["ExtractValue()"]
    end
    
    subgraph "Data/Logic Space"
        ENC["pblczero::Weights::Layer::Encoding"]
        L16["LINEAR16 Interpolation"]
        F16["FP16toFP32"]
        BF16["BF16toFP32"]
    end
    
    LA -- "uses" --> LAI
    LAI -- "calls" --> EV
    EV -- "switches on" --> ENC
    ENC -- "case 1" --> L16
    ENC -- "case 2" --> F16
    ENC -- "case 3" --> BF16
```

Sources: [src/utils/weights_adapter.h:38-98](), [src/utils/weights_adapter.cc:40-62]()

---

## Backward Compatibility

### FixOlderWeightsFile Function

The `FixOlderWeightsFile` function ensures older weight files are upgraded to the current format metadata requirements. It populates missing fields like `policyFormat` and `valueFormat` for older `NETWORK_CLASSICAL` or `NETWORK_SE` files [src/neural/loader.cc:108-158]().

**FixOlderWeightsFile Logic Flow**

```mermaid
flowchart TD
    Start["FixOlderWeightsFile(WeightsFile*)"]
    CheckFormat{"has_network_format()?"}
    Start --> CheckFormat
    
    SetClassical["Set Classical defaults:<br/>INPUT_CLASSICAL_112_PLANE<br/>OUTPUT_CLASSICAL<br/>NETWORK_CLASSICAL_WITH_HEADFORMAT"]
    CheckFormat -- "No" --> SetClassical
    
    CheckType{"network_format.network()"}
    CheckFormat -- "Yes" --> CheckType
    
    CaseClassical["NETWORK_CLASSICAL"]
    CaseSE["NETWORK_SE"]
    CaseSEHead["NETWORK_SE_WITH_HEADFORMAT"]
    
    CheckType -- "matches" --> CaseClassical
    CheckType -- "matches" --> CaseSE
    CheckType -- "matches" --> CaseSEHead
    
    UpgradeClassical["Set NETWORK_CLASSICAL_WITH_HEADFORMAT<br/>Set VALUE_CLASSICAL, POLICY_CLASSICAL"]
    CaseClassical --> UpgradeClassical
    
    UpgradeSE["Set NETWORK_SE_WITH_HEADFORMAT<br/>Set VALUE_CLASSICAL, POLICY_CLASSICAL"]
    CaseSE --> UpgradeSE
    
    CheckEncoder{"weights.encoder().size() > 0?"}
    CaseSEHead --> CheckEncoder
    
    UpgradeAttention["Set NETWORK_ATTENTIONBODY_WITH_HEADFORMAT"]
    CheckEncoder -- "Yes" --> UpgradeAttention
```

Sources: [src/neural/loader.cc:108-158]()

### Version Validation

`ParseWeightsProto` validates the file's `magic` number (0x1c0) and checks the `min_version` field against the current engine version to ensure compatibility [src/neural/loader.cc:160-191]().

---

## Legacy Weights Structures

The `BaseWeights`, `LegacyWeights`, and `MultiHeadWeights` structures in `src/neural/network_legacy.h` provide C++ containers for the loaded protobuf data.

- `BaseWeights`: Common weights for input layers, residual towers, and encoders [src/neural/network_legacy.cc:33-64]().
- `ConvBlock`: Constructor folds Batch Normalization parameters (means, stddivs, gammas, betas) into the weights and biases to optimize inference [src/neural/network_legacy.cc:78-133]().
- `MultiHeadWeights`: Supports multiple named policy and value heads using `std::unordered_map` [src/neural/network_legacy.h:227-228]().

Sources: [src/neural/network_legacy.h:28-230](), [src/neural/network_legacy.cc:33-176]()

---

# Page: CUDA and cuDNN Backends

# CUDA and cuDNN Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.cmd](build.cmd)
- [src/neural/backends/cuda/common_kernels.cu](src/neural/backends/cuda/common_kernels.cu)
- [src/neural/backends/cuda/cuda_common.h](src/neural/backends/cuda/cuda_common.h)
- [src/neural/backends/cuda/cutlass_kernels.cu](src/neural/backends/cuda/cutlass_kernels.cu)
- [src/neural/backends/cuda/fp16_kernels.cu](src/neural/backends/cuda/fp16_kernels.cu)
- [src/neural/backends/cuda/inputs_outputs.h](src/neural/backends/cuda/inputs_outputs.h)
- [src/neural/backends/cuda/kernels.h](src/neural/backends/cuda/kernels.h)
- [src/neural/backends/cuda/layers.cc](src/neural/backends/cuda/layers.cc)
- [src/neural/backends/cuda/layers.h](src/neural/backends/cuda/layers.h)
- [src/neural/backends/cuda/network_cuda.cc](src/neural/backends/cuda/network_cuda.cc)
- [src/neural/backends/cuda/network_cudnn.cc](src/neural/backends/cuda/network_cudnn.cc)
- [src/neural/backends/cuda/winograd_helper.inc](src/neural/backends/cuda/winograd_helper.inc)
- [src/utils/bit.h](src/utils/bit.h)
- [subprojects/cutlass.wrap](subprojects/cutlass.wrap)
- [subprojects/packagefiles/cutlass/meson.build](subprojects/packagefiles/cutlass/meson.build)
- [third_party/fused_multi_head_attention/CMakeLists.txt](third_party/fused_multi_head_attention/CMakeLists.txt)
- [third_party/fused_multi_head_attention/debug_utils.h](third_party/fused_multi_head_attention/debug_utils.h)

</details>



## Overview

The CUDA and cuDNN backends provide GPU-accelerated neural network inference on NVIDIA hardware. The codebase includes two distinct implementations:

- **CUDA Backend** ([src/neural/backends/cuda/network_cuda.cc:58]()): Custom implementation using CUDA runtime and cuBLAS, with custom Winograd convolutions and optimized residual block fusion.
- **cuDNN Backend** ([src/neural/backends/cuda/network_cudnn.cc:50]()): Implementation using NVIDIA's cuDNN library for standard convolution operations.

Both backends share common infrastructure including memory management via `InputsOutputs` ([src/neural/backends/cuda/inputs_outputs.h:73]()), CUDA stream handling, and CUDA Graph optimization for repeated inference operations.

## Backend Registration and Priority

Both backends register multiple variants with the `NetworkFactory`. The priority system determines which backend is selected by default when multiple are available.

| Backend Name | Priority | Data Type | Implementation |
|--------------|----------|-----------|----------------|
| `cudnn-auto` | 120 | Auto-detected (fp16/fp32) | `CudnnNetwork` |
| `cudnn` | 110 | `float` | `CudnnNetwork` |
| `cudnn-fp16` | 105 | `half` | `CudnnNetwork` |
| `cuda-auto` | 104 | Auto-detected (fp16/fp32) | `CudaNetwork` |
| `cuda` | 103 | `float` | `CudaNetwork` |
| `cuda-fp16` | 102 | `half` | `CudaNetwork` |

The `-auto` variants automatically select FP16 on GPUs with compute capability ≥7.0 (Volta and newer), SM 6.0 (GP100), or SM 5.3/6.2 (Jetson devices). The cuDNN backend has higher priority than the CUDA backend.

Sources: [src/neural/backends/cuda/network_cuda.cc:1350-1352](), [src/neural/backends/cuda/network_cudnn.cc:1284-1286]()

### Backend Selection Flow

```mermaid
graph TB
    Factory["NetworkFactory::Create()"]
    Auto1["MakeCudnnNetworkAuto()"]
    Auto2["MakeCudaNetworkAuto()"]
    FP16_Check{"GPU supports FP16?"}
    Cudnn16["CudnnNetwork&lt;half&gt;"]
    Cudnn32["CudnnNetwork&lt;float&gt;"]
    Cuda16["CudaNetwork&lt;half&gt;"]
    Cuda32["CudaNetwork&lt;float&gt;"]
    
    Factory -->|"Priority 120"| Auto1
    Factory -->|"Priority 104"| Auto2
    Auto1 --> FP16_Check
    Auto2 --> FP16_Check
    FP16_Check -->|"SM ≥ 7.0 or 6.0 or 5.3"| Cudnn16
    FP16_Check -->|"Otherwise"| Cudnn32
    FP16_Check -->|"SM ≥ 7.0 or 6.0 or 5.3"| Cuda16
    FP16_Check -->|"Otherwise"| Cuda32
```
Sources: [src/neural/backends/cuda/network_cuda.cc:1332-1353](), [src/neural/backends/cuda/network_cudnn.cc:1266-1286]()

## Class Hierarchy and Core Components

### Network and Computation Classes

```mermaid
graph TB
    Network["Network interface"]
    CudaNet["CudaNetwork&lt;DataType&gt;"]
    CudnnNet["CudnnNetwork&lt;DataType&gt;"]
    CudaComp["CudaNetworkComputation&lt;DataType&gt;"]
    CudnnComp["CudnnNetworkComputation&lt;DataType&gt;"]
    NetComp["NetworkComputation interface"]
    IO["InputsOutputs&lt;DataType&gt;"]
    
    Network -->|"inherits"| CudaNet
    Network -->|"inherits"| CudnnNet
    NetComp -->|"inherits"| CudaComp
    NetComp -->|"inherits"| CudnnComp
    CudaNet -->|"creates"| CudaComp
    CudnnNet -->|"creates"| CudnnComp
    CudaComp -->|"owns"| IO
    CudnnComp -->|"owns"| IO
```

- **`CudaNetwork<DataType>`** ([src/neural/backends/cuda/network_cuda.cc:203]()): Manages the lifetime of layers and global GPU resources. It handles weight loading into `WeightsFile` structures and distributes them to specialized layers.
- **`CudaNetworkComputation<DataType>`** ([src/neural/backends/cuda/network_cuda.cc:130]()): Encapsulates a single inference task. It uses `AddInput()` ([src/neural/backends/cuda/network_cuda.cc:136]()) to buffer chess positions and `ComputeBlocking()` ([src/neural/backends/cuda/network_cuda.cc:152]()) to trigger the GPU pipeline.
- **`InputsOutputs<DataType>`** ([src/neural/backends/cuda/inputs_outputs.h:73]()): A container for pooled memory. It allocates pinned host memory (`cudaHostAlloc`) and device memory (`cudaMalloc`) to minimize allocation overhead during search.

Sources: [src/neural/backends/cuda/network_cuda.cc:129-200](), [src/neural/backends/cuda/network_cudnn.cc:88-158](), [src/neural/backends/cuda/inputs_outputs.h:73-160]()

### Memory Management and Pooling

The `InputsOutputs` structure is critical for performance, managing both input bitboards and output logits:

- **Input Buffers**: `input_masks_mem_` and `input_val_mem_` are allocated as mapped host memory ([src/neural/backends/cuda/inputs_outputs.h:77-86]()) for fast transfer.
- **Output Buffers**: Policy logits (`op_policy_mem_`), value/WDL (`op_value_mem_`), and moves-left predictions are handled via dedicated GPU-to-Host transfers ([src/neural/backends/cuda/inputs_outputs.h:91-106]()).
- **Intermediate Tensors**: In multi-stream mode, `tensor_mem_` buffers are pre-allocated to avoid dynamic memory pressure during search ([src/neural/backends/cuda/inputs_outputs.h:147-151]()).

Sources: [src/neural/backends/cuda/inputs_outputs.h:73-160]()

## Implementation Details

### Data Type Support
Lc0 supports three primary data types for CUDA/cuDNN:
1.  **Float (FP32)**: Standard precision.
2.  **Half (FP16)**: Used for Tensor Core acceleration on Volta+ GPUs. Utility functions `ToType` and `FromType` handle conversions ([src/neural/backends/cuda/inputs_outputs.h:40-50]()).
3.  **BFloat16**: Supported in specific kernels for newer architectures.

### CUDA Kernels
Custom kernels are used for operations not efficiently covered by cuDNN/cuBLAS:
- **`expandPlanes_NHWC`**: Unpacks the compressed bitboard representation into neural network input planes ([src/neural/backends/cuda/kernels.h:84]()).
- **`addBiasBatched`**: Optimized kernel for bias addition and activation (ReLU, Mish, Swish, etc.) ([src/neural/backends/cuda/common_kernels.cu:158]()).
- **`PolicyMap`**: Maps the raw policy head output to the standard UCI move format ([src/neural/backends/cuda/kernels.h:111]()).

Sources: [src/neural/backends/cuda/common_kernels.cu:47-203](), [src/neural/backends/cuda/kernels.h:38-160]()

### CUDA Graph Optimization
To eliminate CPU launch overhead, Lc0 uses CUDA Graphs ([src/neural/backends/cuda/inputs_outputs.h:56]()).
1.  **Capture**: During the first few iterations, `CaptureGraph()` records the sequence of kernel launches ([src/neural/backends/cuda/network_cuda.cc:1225]()).
2.  **Execution**: Subsequent calls with the same batch size launch the pre-instantiated graph using `cudaGraphLaunch` ([src/neural/backends/cuda/inputs_outputs.h:67]()).

Sources: [src/neural/backends/cuda/network_cuda.cc:1225-1241](), [src/neural/backends/cuda/inputs_outputs.h:55-70]()

## Build Integration

The backend is selected at compile-time via Meson options. The `build.cmd` script demonstrates the Windows configuration:
- `-Dplain_cuda=true` enables the CUDA backend ([build.cmd:69]()).
- `-Dcudnn=true` enables the cuDNN backend ([build.cmd:69]()).
- `-Dcutlass=true` enables NVIDIA CUTLASS integration for high-performance GEMM operations ([build.cmd:75]()).

Sources: [build.cmd:1-86](), [subprojects/cutlass.wrap:1-8]()

---

# Page: CPU and Alternative Backends

# CPU and Alternative Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backends/blas/blas.h](src/neural/backends/blas/blas.h)
- [src/neural/backends/blas/convolution1.cc](src/neural/backends/blas/convolution1.cc)
- [src/neural/backends/blas/fully_connected_layer.cc](src/neural/backends/blas/fully_connected_layer.cc)
- [src/neural/backends/blas/network_blas.cc](src/neural/backends/blas/network_blas.cc)
- [src/neural/backends/blas/winograd_convolution3.cc](src/neural/backends/blas/winograd_convolution3.cc)
- [src/neural/backends/metal/metal_common.h](src/neural/backends/metal/metal_common.h)
- [src/neural/backends/metal/mps/MetalNetworkBuilder.h](src/neural/backends/metal/mps/MetalNetworkBuilder.h)
- [src/neural/backends/metal/mps/MetalNetworkBuilder.mm](src/neural/backends/metal/mps/MetalNetworkBuilder.mm)
- [src/neural/backends/metal/mps/NetworkGraph.h](src/neural/backends/metal/mps/NetworkGraph.h)
- [src/neural/backends/metal/mps/NetworkGraph.mm](src/neural/backends/metal/mps/NetworkGraph.mm)
- [src/neural/backends/metal/network_metal.cc](src/neural/backends/metal/network_metal.cc)
- [src/neural/backends/onednn/network_onednn.cc](src/neural/backends/onednn/network_onednn.cc)
- [src/neural/backends/opencl/OpenCL.h](src/neural/backends/opencl/OpenCL.h)
- [src/neural/backends/opencl/network_opencl.cc](src/neural/backends/opencl/network_opencl.cc)
- [src/neural/backends/sycl/common_kernels.dp.cpp](src/neural/backends/sycl/common_kernels.dp.cpp)
- [src/neural/backends/sycl/fp16_kernels.dp.cpp](src/neural/backends/sycl/fp16_kernels.dp.cpp)
- [src/neural/backends/sycl/kernels.h](src/neural/backends/sycl/kernels.h)
- [src/neural/backends/sycl/layers.cc.dp.cpp](src/neural/backends/sycl/layers.cc.dp.cpp)
- [src/neural/backends/sycl/layers.h](src/neural/backends/sycl/layers.h)
- [src/neural/backends/sycl/network_sycl.cc.dp.cpp](src/neural/backends/sycl/network_sycl.cc.dp.cpp)
- [src/neural/backends/sycl/sycl_common.h](src/neural/backends/sycl/sycl_common.h)
- [src/neural/backends/sycl/winograd_helper.h](src/neural/backends/sycl/winograd_helper.h)
- [third_party/opencl.hpp](third_party/opencl.hpp)

</details>



## Purpose and Scope

This page documents the CPU and alternative backend implementations in lc0. These backends enable neural network evaluation on systems without NVIDIA GPUs or when GPU acceleration is unavailable. The covered backends include:

- **BLAS-based backends**: OpenBLAS, Intel MKL, DNNL (BLAS mode), Apple Accelerate.
- **OpenCL backend**: GPU acceleration via OpenCL for AMD, Intel, and other GPUs.
- **oneDNN backend**: Optimized CPU backend using Intel oneDNN library.
- **Metal backend**: Apple GPU acceleration on macOS.
- **SYCL backend**: Cross-platform GPU backend supporting Intel, AMD, and NVIDIA hardware.

For NVIDIA GPU backends (CUDA/cuDNN), see [CUDA and cuDNN Backends](#6.3). For the general backend factory system, see [Network Factory and Backend Architecture](#6.1).

---

## Backend Overview

```mermaid
graph TB
    Factory["NetworkFactory<br/>src/neural/factory.h"]
    
    subgraph "BLAS-Based CPU Backends"
        BlasBackend["BlasNetwork<br/>network_blas.cc"]
        OpenBLAS["OpenBLAS"]
        MKL["Intel MKL"]
        DNNL_BLAS["DNNL (BLAS mode)"]
        Accelerate["Apple Accelerate"]
    end
    
    subgraph "Alternative GPU Backends"
        OpenCL["OpenCL_Network<br/>network_opencl.cc"]
        Metal["MetalNetwork<br/>network_metal.cc"]
        SYCL["SyclNetwork<br/>network_sycl.cc.dp.cpp"]
    end
    
    subgraph "Optimized CPU Backend"
        OneDNN["OneDnnNetwork<br/>network_onednn.cc"]
    end
    
    Factory --> BlasBackend
    Factory --> OpenCL
    Factory --> Metal
    Factory --> SYCL
    Factory --> OneDNN
```

**Backend Registration**
Backends are registered via the `REGISTER_NETWORK` macro. The `BlasNetwork` is registered as a CPU-only backend, returning `true` for `IsCpu()` [src/neural/backends/blas/network_blas.cc:175](). Alternative GPU backends like `SyclNetwork` [src/neural/backends/sycl/network_sycl.cc.dp.cpp:186]() and `MetalNetwork` [src/neural/backends/metal/network_metal.cc:88]() provide specific device-level acceleration.

**Sources**: [src/neural/backends/blas/network_blas.cc:156-216](), [src/neural/backends/sycl/network_sycl.cc.dp.cpp:186-213](), [src/neural/backends/metal/network_metal.cc:88-168]()

---

## BLAS-Based Backends

The BLAS backend implements neural network operations using standard linear algebra routines. It supports multiple libraries (OpenBLAS, MKL, etc.) through a unified `BlasNetwork` class.

### Implementation Detail
- **Data Flow**: The `BlasComputation` class handles the execution of the network. It manages a batch of `InputPlanes` [src/neural/backends/blas/network_blas.cc:77]() and performs the forward pass in `ComputeBlocking()` [src/neural/backends/blas/network_blas.cc:80]().
- **Memory Management**: To reduce allocation overhead, the backend uses a `Buffers` struct and a pooling mechanism (`GetBuffers`/`ReleaseBuffers`) [src/neural/backends/blas/network_blas.cc:179-193]().
- **ISPC**: If `USE_ISPC` is defined, the backend utilizes kernels from `activation_ispc.h` for performance [src/neural/backends/blas/network_blas.cc:43-45]().

**Sources**: [src/neural/backends/blas/network_blas.cc:50-216]()

---

## SYCL Backend

The SYCL backend targets a wide range of hardware (Intel, AMD, NVIDIA) using the DPC++ compiler.

### Core Classes
- `SyclNetwork`: Manages the SYCL context, device selection, and weight loading [src/neural/backends/sycl/network_sycl.cc.dp.cpp:186]().
- `SyclNetworkComputation`: Implements the `NetworkComputation` interface, managing the `InputsOutputs` memory for a specific batch [src/neural/backends/sycl/network_sycl.cc.dp.cpp:121-183]().
- `BaseLayer`: The foundation for SYCL-based layers (e.g., `SELayer`), holding a reference to the `sycl::queue` [src/neural/backends/sycl/layers.cc.dp.cpp:79-91]().

### Kernel Operations
The SYCL backend relies on custom kernels for performance-critical operations:
- **Winograd**: `FilterTransform`, `InputTransform`, and `OutputTransform` are implemented to optimize 3x3 convolutions [src/neural/backends/sycl/kernels.h:108-118]().
- **Squeeze-and-Excitation (SE)**: A fused kernel `Se_Fp16_NHWC` is provided to perform the entire SE operation in a single pass [src/neural/backends/sycl/fp16_kernels.dp.cpp:134-160]().
- **Bias and Activation**: `addBiasBatched` combines bias addition and activation functions into one kernel [src/neural/backends/sycl/common_kernels.dp.cpp:167-181]().

```mermaid
graph LR
    subgraph "SYCL Code Space"
        SN["SyclNetwork"]
        SC["SyclNetworkComputation"]
        IO["InputsOutputs"]
        L["BaseLayer"]
    end
    
    SN -- "creates" --> SC
    SC -- "owns" --> IO
    SN -- "contains" --> L
    L -- "submits to" --> Q["sycl::queue"]
```

**Sources**: [src/neural/backends/sycl/network_sycl.cc.dp.cpp:121-213](), [src/neural/backends/sycl/layers.cc.dp.cpp:79-126](), [src/neural/backends/sycl/kernels.h:29-152](), [src/neural/backends/sycl/fp16_kernels.dp.cpp:35-160]()

---

## Metal Backend

The Metal backend is optimized for Apple hardware, utilizing the `MPSGraph` framework.

### Architecture
- **Initialization**: `MetalNetwork` initializes the `MetalNetworkBuilder` and sets up the GPU device [src/neural/backends/metal/network_metal.cc:92-101]().
- **Graph Construction**: The `MetalNetworkBuilder` constructs a computational graph using `MPSGraph` [src/neural/backends/metal/network_metal.cc:165-167]().
- **Execution**: Evaluation is performed via `forwardEval`, which is synchronized using a mutex `lock_` as Metal command submission is not thread-safe [src/neural/backends/metal/network_metal.cc:170-172]().
- **Memory**: The `InputsOutputs` struct manages host-side vectors for inputs and results [src/neural/backends/metal/metal_common.h:36-68]().

### Parallelism
The `Lc0NetworkGraph` implementation splits batches into sub-batches to run across multiple GPU command buffers, limited by `kMaxInflightBuffers` [src/neural/backends/metal/mps/NetworkGraph.mm:52-147]().

```mermaid
graph TB
    subgraph "Metal Entities"
        MN["MetalNetwork"]
        MC["MetalNetworkComputation"]
        MB["MetalNetworkBuilder"]
        LG["Lc0NetworkGraph"]
    end
    
    MN -- "uses" --> MB
    MC -- "calls" --> MN
    MB -- "manages" --> LG
    LG -- "submits to" --> MQ["MTLCommandQueue"]
```

**Sources**: [src/neural/backends/metal/network_metal.cc:48-184](), [src/neural/backends/metal/metal_common.h:36-68](), [src/neural/backends/metal/mps/NetworkGraph.mm:87-154]()

---

## OpenCL Backend

The OpenCL backend provides a cross-vendor solution for GPU acceleration.

### Components
- **Network Structure**: `OpenCL_Network` manages a collection of `Layer` objects, including input convolutions, residual blocks, and policy/value heads [src/neural/backends/opencl/OpenCL.h:82-205]().
- **Layer Types**: Supported layers include `is_residual_block`, `is_se_unit`, and `is_conv_policy` [src/neural/backends/opencl/OpenCL.h:73-76]().
- **Winograd**: The backend uses Winograd constants such as `WINOGRAD_P` (16) and `WINOGRAD_TILE` (16) for convolution optimization [src/neural/backends/opencl/OpenCL.h:55-56]().

**Sources**: [src/neural/backends/opencl/OpenCL.h:55-205]()

---

# Page: ONNX Model Integration

# ONNX Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backends/onnx/network_onnx.cc](src/neural/backends/onnx/network_onnx.cc)
- [src/neural/backends/onnx/onnx_kernels.cu](src/neural/backends/onnx/onnx_kernels.cu)
- [src/neural/backends/onnx/onnx_kernels.h](src/neural/backends/onnx/onnx_kernels.h)
- [src/neural/onnx/adapters.cc](src/neural/onnx/adapters.cc)
- [src/neural/onnx/adapters.h](src/neural/onnx/adapters.h)
- [src/neural/onnx/builder.cc](src/neural/onnx/builder.cc)
- [src/neural/onnx/builder.h](src/neural/onnx/builder.h)
- [src/neural/onnx/converter.cc](src/neural/onnx/converter.cc)
- [src/neural/onnx/converter.h](src/neural/onnx/converter.h)
- [src/selfplay/multigame.cc](src/selfplay/multigame.cc)
- [src/selfplay/multigame.h](src/selfplay/multigame.h)
- [src/tools/leela2onnx.cc](src/tools/leela2onnx.cc)

</details>



## Purpose and Scope

This document describes the system for converting Lc0's native weight format (`.pb.gz` files) to ONNX (Open Neural Network Exchange) format and the subsequent execution of these models via ONNX Runtime. The ONNX integration enables Lc0 networks to run on diverse backends including TensorRT, DirectML, and various CPU execution providers. This system bridges the gap between Lc0's internal representation and the standardized ONNX format.

For information about loading native weight files, see [Weights Loading and Protocol Buffers](6.2). For details on XLA/HLO compilation from ONNX models, see [XLA and HLO Compilation](6.6). For backend-specific ONNX execution, see [CPU and Alternative Backends](6.4).

---

## System Overview

The ONNX integration consists of three main layers:

1.  **Converter Infrastructure**: Logic that translates Lc0's `pblczero::Net` protobuf format into ONNX graph representation [src/neural/onnx/converter.cc:53-71]().
2.  **Builder API**: A fluent interface (`OnnxBuilder`) for constructing ONNX graphs with proper operator definitions and data flow [src/neural/onnx/builder.h:46-139]().
3.  **Backend Execution**: The `OnnxNetwork` class which wraps the ONNX Runtime (ORT) to execute models across different hardware providers [src/neural/backends/onnx/network_onnx.cc:138-212]().

### Code Entity Relationship Diagram

This diagram maps the logical conversion and execution components to their specific implementation classes and files.

```mermaid
graph TB
    subgraph "Conversion (Natural to Code)"
        Converter["Converter Class<br/>src/neural/onnx/converter.cc"]
        Builder["OnnxBuilder<br/>src/neural/onnx/builder.cc"]
        Adapters["OnnxConst / Adapters<br/>src/neural/onnx/adapters.h"]
    end
    
    subgraph "Execution (Natural to Code)"
        Network["OnnxNetwork<br/>src/neural/backends/onnx/network_onnx.cc"]
        Computation["OnnxComputation<br/>src/neural/backends/onnx/network_onnx.cc"]
        IO["InputsOutputs<br/>src/neural/backends/onnx/network_onnx.cc"]
        Kernels["expandPlanesOnnx<br/>src/neural/backends/onnx/onnx_kernels.cu"]
    end
    
    Converter -- "uses" --> Builder
    Builder -- "uses" --> Adapters
    Network -- "manages" --> Computation
    Computation -- "uses" --> IO
    IO -- "calls" --> Kernels
```

**Sources:** [src/neural/onnx/converter.cc:53-71](), [src/neural/onnx/builder.h:46-139](), [src/neural/backends/onnx/network_onnx.cc:65-160](), [src/neural/backends/onnx/onnx_kernels.h:34-49]()

---

## Converter Architecture

### WeightsToOnnxConverterOptions

The `WeightsToOnnxConverterOptions` structure controls all aspects of the conversion process, including data types, opset versions, and behavioral flags.

| Option | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `data_type` | `DataType` | `kFloat32` | Output precision (float32, float16, bfloat16) [src/neural/onnx/converter.h:40]() |
| `opset` | `int` | 17 | ONNX opset version (7-22 supported) [src/neural/onnx/converter.h:47]() |
| `batch_size` | `int` | -1 | Fixed batch size (-1 for dynamic) [src/neural/onnx/converter.h:46]() |
| `alt_mish` | `bool` | false | Use alternative Mish approximation [src/neural/onnx/converter.h:49]() |
| `alt_layernorm` | `bool` | false | Discrete "LayerNormalization" implementation [src/neural/onnx/converter.h:51]() |

**Sources:** [src/neural/onnx/converter.h:38-59]()

### Converter Implementation

The `Converter` class transforms the `pblczero::Net` into an ONNX model. It handles the construction of convolutional blocks, residual blocks, and transformer attention bodies.

- **`MakeConvBlock`**: Constructs a convolution node, followed by optional Squeeze-and-Excite (SE) units and activation functions [src/neural/onnx/converter.cc:83-89]().
- **`MakeResidualBlock`**: Composes two convolutional blocks with a skip connection [src/neural/onnx/converter.cc:91-94]().
- **`MakeAttentionBody`**: Constructs the transformer encoder stack for modern networks [src/neural/onnx/converter.cc:104-105]().

**Sources:** [src/neural/onnx/converter.cc:72-168]()

---

## OnnxBuilder API

The `OnnxBuilder` class provides a wrapper around the ONNX protobuf to simplify graph construction. It handles version-specific logic, such as the change in `Squeeze` operator signature between opset 12 and 13 [src/neural/onnx/builder.cc:182-188]().

### Supported Operators

| Method | ONNX Operator | Description |
| :--- | :--- | :--- |
| `Conv` | `Conv` | Convolution with weights and bias [src/neural/onnx/builder.cc:141]() |
| `Add` | `Add` | Element-wise addition [src/neural/onnx/builder.cc:155]() |
| `GlobalAveragePool` | `GlobalAveragePool` | Used for SE units [src/neural/onnx/builder.cc:171]() |
| `LayerNormalization` | `LayerNormalization` | Normalization for transformers [src/neural/onnx/builder.cc:327]() |
| `Mish` | `Mish` | Native Mish activation (opset 18+) [src/neural/onnx/builder.cc:424]() |

**Sources:** [src/neural/onnx/builder.h:46-135](), [src/neural/onnx/builder.cc:141-487]()

---

## ONNX Runtime Execution (`OnnxNetwork`)

The `OnnxNetwork` class implements the `Network` interface to run inference using ONNX Runtime. It supports multiple execution providers including CPU, CUDA, TensorRT, and CoreML [src/neural/backends/onnx/network_onnx.cc:63]().

### Data Flow and Memory Management

The `InputsOutputs` struct manages the memory buffers required for inference. On CUDA-capable providers, it uses `cudaEvent_t` for asynchronous execution and synchronization [src/neural/backends/onnx/network_onnx.cc:69-114]().

```mermaid
graph LR
    subgraph "Inference Pipeline"
        Input["InputPlanes<br/>(Chess Position)"]
        Kernel["expandPlanesOnnx<br/>(Bitmask to Tensor)"]
        ORT["Ort::Session::Run<br/>(Inference)"]
        Output["Policy/Value/WDL<br/>(Tensors)"]
    end
    
    Input --> Kernel
    Kernel --> ORT
    ORT --> Output
```

**Key Execution Components:**
- **`OnnxComputation`**: Manages a single batch of inference. It prepares inputs via `Ort::IoBinding` to avoid unnecessary copies [src/neural/backends/onnx/network_onnx.cc:117-136]().
- **`expandPlanesOnnx`**: A specialized CUDA kernel (or CPU equivalent) that expands Lc0's compact bitmask input into the floating-point tensors required by the ONNX model [src/neural/backends/onnx/onnx_kernels.h:39-41]().

**Sources:** [src/neural/backends/onnx/network_onnx.cc:63-160](), [src/neural/backends/onnx/onnx_kernels.cu:60-75]()

---

## Policy and Value Head Variants

The converter must handle various network head architectures defined in the weights file:

### Policy Heads
- **`MakeAttentionPolicy`**: Uses a transformer-based attention mechanism to generate move probabilities [src/neural/onnx/converter.cc:149-152]().
- **`MakePolicyHead`**: The standard convolutional policy head [src/neural/onnx/converter.cc:154-156]().

### Value and Auxiliary Heads
- **`MakeValueHead`**: Generates Win/Draw/Loss (WDL) or scalar value outputs [src/neural/onnx/converter.cc:158-159]().
- **`MakeMovesLeftHead`**: Constructs the head for predicting the remaining game length [src/neural/onnx/converter.cc:161-163]().

**Sources:** [src/neural/onnx/converter.cc:149-163]()

---

## Tools: leela2onnx and onnx2leela

The project provides command-line utilities for weight format conversion.

### leela2onnx
This tool loads a standard Leela weights file and uses `ConvertWeightsToOnnx` to generate an ONNX file [src/tools/leela2onnx.cc:132-159]().
- Supports specifying the target data type (`f32`, `f16`, `bf16`) [src/tools/leela2onnx.cc:104-105]().
- Allows configuring the ONNX opset and IR versions [src/tools/leela2onnx.cc:101-102]().

### Weight Adapters
The `FloatOnnxWeightsAdapter` and its variants (`Float16OnnxWeightsAdapter`, `BFloat16OnnxWeightsAdapter`) handle the transposition and precision conversion of raw weight vectors into ONNX-compatible `TensorProto` data [src/neural/onnx/adapters.h:41-92]().

**Sources:** [src/tools/leela2onnx.cc:42-128](), [src/neural/onnx/adapters.cc:54-92]()

---

# Page: XLA and HLO Compilation

# XLA and HLO Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/xla/hlo_builder.cc](src/neural/xla/hlo_builder.cc)
- [src/neural/xla/hlo_builder.h](src/neural/xla/hlo_builder.h)
- [src/neural/xla/onnx2hlo.cc](src/neural/xla/onnx2hlo.cc)
- [src/neural/xla/onnx2hlo.h](src/neural/xla/onnx2hlo.h)
- [src/neural/xla/print_hlo.cc](src/neural/xla/print_hlo.cc)
- [src/neural/xla/print_hlo.h](src/neural/xla/print_hlo.h)
- [src/neural/xla/xla_tensor.cc](src/neural/xla/xla_tensor.cc)
- [src/neural/xla/xla_tensor.h](src/neural/xla/xla_tensor.h)
- [src/tools/onnx2leela.cc](src/tools/onnx2leela.cc)
- [src/utils/fp8_utils.h](src/utils/fp8_utils.h)
- [third_party/pjrt_c_api.h](third_party/pjrt_c_api.h)

</details>



This document covers the ONNX to HLO (High Level Operations) compilation system in Leela Chess Zero. The system converts ONNX neural network models into XLA's HLO intermediate representation, enabling compilation for various hardware accelerators through Google's XLA (Accelerated Linear Algebra) compiler infrastructure.

For ONNX model creation, see [ONNX Model Integration](#6.5). For general backend architecture, see [Network Factory and Backend Architecture](#6.1).

## System Overview

The ONNX-to-HLO compilation system transforms ONNX neural network models into XLA's HLO format. The system consists of the `Onnx2HloConverter` class for graph translation, the `HloBuilder` API for constructing HLO instructions, and the `onnx2hlo` command-line tool for standalone conversion.

**ONNX to HLO Compilation Pipeline**
```mermaid
graph TB
    subgraph "Input"
        OnnxModel["pblczero::ModelProto<br/>(ONNX format)"]
        Onnx2HloOptions["Onnx2HloOptions<br/>batch_size<br/>io_type<br/>max_inline_constant_size"]
    end

    subgraph "Onnx2HloConverter"
        Converter["Onnx2HloConverter class<br/>src/neural/xla/onnx2hlo.cc:462-506"]
        BuildInitializer["BuildInitializerMapping()<br/>Populate ONNX constants"]
        BuildInputs["BuildInputs()<br/>Create HLO parameters"]
        BuildGraph["BuildGraph()<br/>Convert ONNX nodes"]
        BuildOutputs["BuildOutputs()<br/>Create result tuple"]
    end

    subgraph "HloBuilder API"
        HloBuilder["HloBuilder class<br/>src/neural/xla/hlo_builder.h:100-150"]
        MakeInstruction["MakeInstruction()<br/>Creates HloInstructionProto"]
        EntryComputation["entry_computation_<br/>InstructionList"]
        NextInstructionId["next_instruction_id_"]
    end

    subgraph "Output"
        Onnx2HloResult["Onnx2HloResult struct"]
        HloModuleProto["hlo_module<br/>pblczero::HloModuleProto"]
        NamedTensors["inputs/outputs/constants<br/>vector<NamedTensor>"]
    end

    OnnxModel --> Converter
    Onnx2HloOptions --> Converter
    
    Converter --> BuildInitializer
    BuildInitializer --> BuildInputs
    BuildInputs --> BuildGraph
    BuildGraph --> BuildOutputs
    
    BuildGraph --> HloBuilder
    BuildOutputs --> HloBuilder
    
    HloBuilder --> MakeInstruction
    MakeInstruction --> EntryComputation
    MakeInstruction --> NextInstructionId
    
    Converter --> Onnx2HloResult
    Onnx2HloResult --> HloModuleProto
    Onnx2HloResult --> NamedTensors
```

Sources: [src/neural/xla/onnx2hlo.cc:462-536](), [src/neural/xla/hlo_builder.h:99-150](), [src/neural/xla/onnx2hlo.h:70-78]()

## Onnx2HloConverter Class

The `Onnx2HloConverter` class implements the translation from ONNX graph format to HLO instruction sequences. The converter is initialized with `Onnx2HloOptions` and maintains an internal `HloBuilder` for constructing the HLO module.

### Converter Initialization and Structure

The converter constructor [src/neural/xla/onnx2hlo.cc:464-506]() registers ONNX operation handlers in the `onnx_op_to_builder_` map:

```cpp
onnx_op_to_builder_["Add"] = &Onnx2HloConverter::OpAdd;
onnx_op_to_builder_["Conv"] = &Onnx2HloConverter::OpConv;
onnx_op_to_builder_["MatMul"] = &Onnx2HloConverter::OpMatMul;
// ... 40+ operations total
```

Each handler method processes ONNX attributes, retrieves operands using `GetInput()`, and generates HLO instructions via the `HloBuilder`.

Sources: [src/neural/xla/onnx2hlo.cc:462-506]()

### Conversion Process

**Onnx2HloConverter::Convert() Pipeline**
```mermaid
graph TB
    Convert["Convert()<br/>src/neural/xla/onnx2hlo.cc:508-536"]
    
    subgraph "Initialization"
        SetBatchSize["batch_size_ = minibatch_size"]
        SetOpsetVersion["opset_version_ = onnx_model.opset_import(0).version()"]
    end
    
    subgraph "Graph Construction"
        BuildInitializer["BuildInitializerMapping()<br/>Populate initializers_ map"]
        BuildInputs["BuildInputs()<br/>Create HLO parameters from ONNX inputs"]
        BuildGraph["BuildGraph()<br/>Process ONNX nodes sequentially"]
        BuildOutputs["BuildOutputs()<br/>Create tuple of output tensors"]
    end
    
    subgraph "Per-Node Processing"
        GetNodeName["node.op_type()"]
        LookupHandler["onnx_op_to_builder_[op_type]"]
        InvokeHandler["(this->*handler)(node)"]
        StoreResult["onnx_name_to_hlo_flow_[output] = flow"]
    end
    
    subgraph "Result Assembly"
        BuildModule["builder_.BuildModule('onnx_model')"]
        PopulateResult["result.hlo_module<br/>result.inputs<br/>result.outputs<br/>result.constants"]
    end
    
    Convert --> SetBatchSize
    Convert --> SetOpsetVersion
    Convert --> BuildInitializer
    BuildInitializer --> BuildInputs
    BuildInputs --> BuildGraph
    BuildGraph --> GetNodeName
    GetNodeName --> LookupHandler
    LookupHandler --> InvokeHandler
    InvokeHandler --> StoreResult
    StoreResult --> BuildGraph
    BuildGraph --> BuildOutputs
    BuildOutputs --> BuildModule
    BuildModule --> PopulateResult
```

Sources: [src/neural/xla/onnx2hlo.cc:508-536]()

### Input and Initializer Handling

The converter distinguishes between model inputs (parameters) and initializers (constants):

- **`BuildInitializerMapping()`** [src/neural/xla/onnx2hlo.cc:571-575](): Populates `initializers_` map from `onnx_model.graph().initializer()`.
- **`GetFlowByName()`** [src/neural/xla/onnx2hlo.cc:595-618](): Lazily converts initializers to either HLO constants (if small) or HLO parameters (if large), based on `max_inline_constant_size` [src/neural/xla/onnx2hlo.h:43]().
- **`MakeParameter()`**: Creates HLO parameter instructions and tracks them in `params_` vector.

Large weight tensors are converted to HLO parameters rather than constants to avoid excessive instruction size. The threshold is controlled by `Onnx2HloOptions::max_inline_constant_size` [src/neural/xla/onnx2hlo.h:43]().

Sources: [src/neural/xla/onnx2hlo.cc:571-618](), [src/neural/xla/onnx2hlo.h:40-53]()

### ONNX Operation Handlers

The converter implements 40+ ONNX operations as member functions. Key operations:

| ONNX Op | HLO Instructions | Handler Method | Key Features |
|---------|------------------|----------------|--------------|
| Conv | `convolution` | `OpConv()` [src/neural/xla/onnx2hlo.cc:771-815]() | Padding, kernel shape, optional bias |
| MatMul | `dot` | `OpMatMul()` [src/neural/xla/onnx2hlo.cc:1296-1312]() | Matrix multiplication with batch dims |
| Add/Sub/Mul/Div | `add`, `subtract`, `multiply`, `divide` | `OpAdd()`, etc. [src/neural/xla/onnx2hlo.cc:1241-1267]() | Element-wise binary ops |
| Relu | `maximum` | `OpRelu()` [src/neural/xla/onnx2hlo.cc:817-823]() | Max with broadcasted zero |
| Softmax | `subtract`, `exponential`, `reduce`, `divide` | `OpSoftmax()` [src/neural/xla/onnx2hlo.cc:880-907]() | Numerically stable implementation |
| BatchNormalization | `subtract`, `rsqrt`, `multiply`, `add` | `OpBatchNormalization()` [src/neural/xla/onnx2hlo.cc:1073-1130]() | Fused normalization |
| LayerNormalization | `reduce`, `rsqrt`, `multiply`, `add` | `OpLayerNormalization()` [src/neural/xla/onnx2hlo.cc:1132-1172]() | Axis-specific normalization |
| Reshape | `reshape` | `OpReshape()` [src/neural/xla/onnx2hlo.cc:1408-1485]() | Dynamic shape computation |
| Transpose | `transpose` | `OpTranspose()` [src/neural/xla/onnx2hlo.cc:852-857]() | Dimension permutation |
| Gather | `gather` | `OpGather()` [src/neural/xla/onnx2hlo.cc:909-931]() | Index-based selection |

Each handler uses helper methods:
- **`GetInput(node, idx)`**: Retrieves HLO flow for operand.
- **`GetAttribute(node, name)`**: Extracts ONNX attribute value.
- **`CheckKnownAttributes()`**: Validates attribute names.
- **`NormalizeDimension()`**: Handles negative dimension indices.

Sources: [src/neural/xla/onnx2hlo.cc:465-506](), [src/neural/xla/onnx2hlo.cc:771-1690]()

### Example: Convolution Operation

The `OpConv()` handler [src/neural/xla/onnx2hlo.cc:771-815]() demonstrates the conversion pattern:

1. Extract ONNX attributes: `pads`, `kernel_shape`.
2. Retrieve operands: input, kernel, optional bias.
3. Construct `XlaConvolutionDimensionNumbers` proto.
4. Build `XlaWindow` proto with padding.
5. Call `builder_.Convolution()` to generate HLO instruction [src/neural/xla/hlo_builder.cc:131-155]().
6. Optionally add bias with `Broadcast()` + `Add()`.

Sources: [src/neural/xla/onnx2hlo.cc:771-815](), [src/neural/xla/hlo_builder.cc:131-155]()

## HloBuilder API

The `HloBuilder` class [src/neural/xla/hlo_builder.h:100-150]() provides the low-level API for constructing HLO graphs. It maintains an instruction list (`entry_computation_`) and assigns unique IDs to each instruction.

### Core Builder Methods

**HloBuilder Instruction Creation**
```mermaid
graph TB
    subgraph "HloBuilder State"
        NextId["next_instruction_id_<br/>size_t"]
        EntryComputation["entry_computation_<br/>InstructionList"]
        DependentComputations["dependent_computations_<br/>vector<HloComputationProto>"]
        Metadata["metadata_<br/>XlaOpMetadata"]
    end
    
    subgraph "Instruction Creation"
        MakeInstruction["MakeInstruction(opcode, shape, operands)<br/>src/neural/xla/hlo_builder.cc:80-96"]
        CreateProto["new HloInstructionProto"]
        SetOpcode["set_opcode(opcode)"]
        SetShape["set_shape(shape)"]
        SetId["set_id(next_instruction_id_++)"]
        SetOperands["add_operand_ids() for each operand"]
        AppendToList["entry_computation_.push_back()"]
    end
    
    subgraph "High-Level Operations"
        Parameter["Parameter(shape)"]
        Constant["Constant(literal)"]
        Convolution["Convolution(input, filter, window, dn)"]
        Dot["Dot(lhs, rhs, dn)"]
        Add["Add(lhs, rhs)"]
        Multiply["Multiply(lhs, rhs)"]
        Reshape["Reshape(input, new_shape)"]
        Transpose["Transpose(input, permutation)"]
    end
    
    MakeInstruction --> CreateProto
    CreateProto --> SetOpcode
    SetOpcode --> SetShape
    SetShape --> SetId
    SetId --> SetOperands
    SetOperands --> AppendToList
    
    NextId --> SetId
    AppendToList --> EntryComputation
    Metadata --> SetOpcode
    
    Parameter --> MakeInstruction
    Constant --> MakeInstruction
    Convolution --> MakeInstruction
    Dot --> MakeInstruction
    Add --> MakeInstruction
    Multiply --> MakeInstruction
    Reshape --> MakeInstruction
    Transpose --> MakeInstruction
```

Sources: [src/neural/xla/hlo_builder.h:99-150](), [src/neural/xla/hlo_builder.cc:80-96]()

### HLO Instruction Types

The builder provides methods for all major HLO opcodes:

| Instruction | Builder Method | Signature | Description |
|-------------|----------------|-----------|-------------|
| `parameter` | `Parameter()` [src/neural/xla/hlo_builder.cc:112-114]() | `(HloType shape) -> HloFlow` | Input parameter |
| `constant` | `Constant()` [src/neural/xla/hlo_builder.cc:125-129]() | `(XlaLiteralProto) -> HloFlow` | Constant value |
| `convert` | `Convert()` [src/neural/xla/hlo_builder.cc:117-123]() | `(HloFlow, Type) -> HloFlow` | Type conversion |
| `convolution` | `Convolution()` [src/neural/xla/hlo_builder.cc:131-155]() | `(HloFlow input, HloFlow filter, XlaWindow, XlaConvolutionDimensionNumbers) -> HloFlow` | Convolution operation |
| `broadcast` | `Broadcast()` [src/neural/xla/hlo_builder.cc:157-179]() | `(HloFlow, HloTensorType, vector<int64_t> dims) -> HloFlow` | Broadcast to shape |
| `reduce` | `Reduce()` [src/neural/xla/hlo_builder.cc:181-197]() | `(HloFlow, HloFlow init, HloComputation, vector<int64_t> dims) -> HloFlow` | Reduction operation |
| `dot` | `Dot()` [src/neural/xla/hlo_builder.cc:292-346]() | `(HloFlow lhs, HloFlow rhs, XlaDotDimensionNumbers) -> HloFlow` | Matrix multiplication |
| `add`, `subtract`, `multiply`, `divide` | `Add()`, `Subtract()`, `Multiply()`, `Divide()` [src/neural/xla/hlo_builder.cc:210-224]() | `(HloFlow, HloFlow) -> HloFlow` | Binary operations |
| `maximum` | `Maximum()` [src/neural/xla/hlo_builder.cc:226-228]() | `(HloFlow, HloFlow) -> HloFlow` | Element-wise max |
| `reshape` | `Reshape()` [src/neural/xla/hlo_builder.cc:230-240]() | `(HloFlow, HloTensorType) -> HloFlow` | Reshape tensor |
| `transpose` | `Transpose()` [src/neural/xla/hlo_builder.cc:199-208]() | `(HloFlow, vector<int64_t>) -> HloFlow` | Permute dimensions |
| `gather` | `Gather()` [src/neural/xla/hlo_builder.cc:242-290]() | `(HloFlow input, HloFlow indices, ...) -> HloFlow` | Gather operation |
| `slice` | `Slice()` [src/neural/xla/hlo_builder.cc:446-472]() | `(HloFlow, vector<SliceDimensions>) -> HloFlow` | Slice tensor |
| `concatenate` | `Concatenate()` [src/neural/xla/hlo_builder.cc:414-444]() | `(vector<HloFlow>, int64_t dim) -> HloFlow` | Concatenate tensors |
| `select` | `Select()` [src/neural/xla/hlo_builder.cc:379-395]() | `(HloFlow pred, HloFlow true, HloFlow false) -> HloFlow` | Conditional select |
| `compare` | `Compare()` [src/neural/xla/hlo_builder.cc:367-377]() | `(HloFlow, HloFlow, string dir) -> HloFlow` | Comparison operation |
| `tuple` | `Tuple()` [src/neural/xla/hlo_builder.cc:405-412]() | `(vector<HloFlow>) -> HloFlow` | Pack into tuple |

The `HloFlow` type is an alias for `const pblczero::HloInstructionProto*` [src/neural/xla/hlo_builder.h:43](), allowing instruction chaining.

Sources: [src/neural/xla/hlo_builder.h:102-142](), [src/neural/xla/hlo_builder.cc:112-472]()

### Module Building

The `BuildModule()` method [src/neural/xla/hlo_builder.cc:601-616]() finalizes the HLO graph:

1. Assigns unique names to all instructions via `AssignInstructionNames()` [src/neural/xla/hlo_builder.cc:515-527]().
2. Creates `HloComputationProto` for the entry computation.
3. Assembles `HloModuleProto` with entry computation and dependent computations.
4. Sets `entry_computation_id` and `host_program_shape`.

The resulting `HloModuleProto` is a complete XLA module ready for compilation.

Sources: [src/neural/xla/hlo_builder.cc:601-616](), [src/neural/xla/hlo_builder.cc:515-527]()

## Constant Folding Optimization

The converter implements constant folding for operations where all inputs are compile-time constants. This optimization evaluates operations during conversion rather than deferring to runtime, reducing HLO graph complexity.

### Constant Folding Architecture

**Constant Evaluation Functions**
```mermaid
graph TB
    subgraph "Detection"
        AllInputsConstant["AllInputsConstant(node)<br/>src/neural/xla/onnx2hlo.cc:658-670"]
        CheckInitializers["Check initializers_ map"]
        CheckFlowOpcode["Check onnx_name_to_hlo_flow_[name]->opcode()"]
    end
    
    subgraph "Type-Safe Evaluation"
        FetchConstForType["FetchConstForType(literal, type, func)<br/>src/neural/xla/onnx2hlo.cc:58-78"]
        FetchMutableForType["FetchMutableForType(literal, type, func)<br/>src/neural/xla/onnx2hlo.cc:81-101"]
        LiteralOutInOp["LiteralOutInOp(dst, operand, func)<br/>src/neural/xla/onnx2hlo.cc:113-119"]
        LiteralOutInInOp["LiteralOutInInOp(dst, lhs, rhs, func)<br/>src/neural/xla/onnx2hlo.cc:122-132"]
    end
    
    subgraph "Constant Operations"
        ConstOpConvert["ConstOpConvert(input, to_type)<br/>src/neural/xla/onnx2hlo.cc:146-159"]
        ConstOpConcat["ConstOpConcat(inputs, axis)<br/>src/neural/xla/onnx2hlo.cc:161-188"]
        ConstOpSlice["ConstOpSlice(input, slice)<br/>src/neural/xla/onnx2hlo.cc:190-209"]
        ConstOpGather["ConstOpGather(input, indices, axis)<br/>src/neural/xla/onnx2hlo.cc:211-236"]
        ConstOpMul["ConstOpMul(lhs, rhs)<br/>src/neural/xla/onnx2hlo.cc:250-261"]
        ConstOpReduceProd["ConstOpReduceProd(input, dimensions)<br/>src/neural/xla/onnx2hlo.cc:279-300"]
    end
    
    AllInputsConstant --> CheckInitializers
    AllInputsConstant --> CheckFlowOpcode
    
    ConstOpConvert --> LiteralOutInOp
    ConstOpConcat --> LiteralOutInOp
    ConstOpSlice --> LiteralOutInOp
    ConstOpGather --> LiteralOutInInOp
    ConstOpMul --> LiteralOutInInOp
    ConstOpReduceProd --> LiteralOutInOp
    
    LiteralOutInOp --> FetchConstForType
    LiteralOutInOp --> FetchMutableForType
    LiteralOutInInOp --> FetchConstForType
    LiteralOutInInOp --> FetchMutableForType
```

Sources: [src/neural/xla/onnx2hlo.cc:58-300](), [src/neural/xla/onnx2hlo.cc:658-670]()

### Supported Constant Operations

Operations with constant folding support:

| Operation | Function | Supported Types |
|-----------|----------|-----------------|
| Type conversion | `ConstOpConvert()` | F32, F64, S32, S64 |
| Concatenation | `ConstOpConcat()` | All numeric types |
| Slicing | `ConstOpSlice()` | All numeric types |
| Gather | `ConstOpGather()` | All numeric types |
| Multiplication | `ConstOpMul()` | All numeric types |
| Maximum | `ConstOpMax()` | All numeric types |
| ReduceProd | `ConstOpReduceProd()` | All numeric types |
| Reshape | `ConstReshape()` | All types (shape-only) |

The `FetchConstForType()` and `FetchMutableForType()` template functions [src/neural/xla/onnx2hlo.cc:58-101]() provide type-safe access to literal data for F32, F64, S32, and S64 types.

### Example: Constant Gather

The `OpGather()` handler [src/neural/xla/onnx2hlo.cc:909-931]() checks `AllInputsConstant()` before deciding whether to fold:

```cpp
if (AllInputsConstant(node)) {
  return {builder_.Constant(ConstOpGather(
      *GetConstantInput(node, 0), *GetConstantInput(node, 1), axis))};
}
```

If all inputs are constant, `ConstOpGather()` [src/neural/xla/onnx2hlo.cc:211-236]() evaluates the gather at conversion time, producing a constant HLO instruction instead of a runtime gather operation.

Sources: [src/neural/xla/onnx2hlo.cc:909-931](), [src/neural/xla/onnx2hlo.cc:211-236]()

## Integration with Neural Network Backend

The XLA system integrates with the broader neural network backend architecture through the standard `Network` and `Backend` interfaces. The conversion from ONNX to HLO happens during model loading, with the resulting HLO module used for all subsequent inference operations.

**Backend Integration Flow**
```mermaid
graph LR
    subgraph "Model Loading"
        OnnxWeights["ONNX Weights"]
        ConvertOnnxToHlo["ConvertOnnxToHlo()"]
        HloModule["HLO Module"]
    end

    subgraph "XLA Backend"
        XlaNetwork["XLA Network"]
        XlaComputation["XLA Computation"]
        XlaExecutable["XLA Executable"]
    end

    subgraph "Inference Pipeline"
        InputTensors["Input Tensors"]
        XlaInference["XLA Inference"]
        OutputTensors["Output Tensors"]
    end

    OnnxWeights --> ConvertOnnxToHlo
    ConvertOnnxToHlo --> HloModule
    HloModule --> XlaNetwork
    XlaNetwork --> XlaComputation
    XlaComputation --> XlaExecutable
    
    InputTensors --> XlaInference
    XlaExecutable --> XlaInference
    XlaInference --> OutputTensors
```

Sources: [src/neural/xla/onnx2hlo.h:70-78](), [src/neural/xla/onnx2hlo.cc:510-538]()

The XLA backend provides optimized inference through Google's XLA compiler, which can target various hardware platforms including CPUs, GPUs, and TPUs. The HLO intermediate representation enables advanced optimizations like operator fusion, memory layout optimization, and platform-specific code generation.

---

# Page: Neural Network Caching

# Neural Network Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [src/neural/backend.cc](src/neural/backend.cc)
- [src/neural/backend.h](src/neural/backend.h)
- [src/neural/batchsplit.cc](src/neural/batchsplit.cc)
- [src/neural/memcache.cc](src/neural/memcache.cc)
- [src/neural/memcache.h](src/neural/memcache.h)
- [src/neural/wrapper.cc](src/neural/wrapper.cc)
- [src/utils/cache-old.h](src/utils/cache-old.h)
- [src/utils/cache.h](src/utils/cache.h)

</details>



## Purpose and Scope

Neural network caching is a critical performance optimization in lc0 that stores the results of neural network evaluations to avoid redundant computation. When the search system encounters a position that has been evaluated before, the cached result (policy probabilities, value estimate, and moves-left prediction) can be retrieved instantly instead of re-running the expensive neural network inference.

This page covers the `HashKeyedCache` implementation, the `MemCache` wrapper that integrates caching into the backend pipeline, and the pinning mechanism that ensures memory safety during concurrent access.

**Sources:** [src/utils/cache.h:39-51](), [src/neural/memcache.h:41-45]()

---

## Cache Architecture Overview

The neural network caching system consists of three layers:

```mermaid
graph TB
    subgraph "Backend Layer"
        Backend["Backend Interface"]
        CUDA["CudaNetwork"]
        CuDNN["CudnnNetwork"]
    end
    
    subgraph "Cache Wrapper Layer"
        MemCache["MemCache : CachingBackend"]
        MemComp["MemCacheComputation"]
    end
    
    subgraph "Core Cache Layer"
        HashCache["HashKeyedCache&lt;CachedValue&gt;"]
        SpinMutex["SpinMutex"]
        InsertionOrder["insertion_order_ (FIFO)"]
    end
    
    subgraph "Helper Classes"
        CacheLock["HashKeyedCacheLock&lt;V&gt;"]
    end
    
    CUDA --|> Backend
    CuDNN --|> Backend
    
    MemCache --"wraps"--> Backend
    MemCache --> HashCache
    MemComp --"wraps"--> BackendComputation
    
    HashCache --> SpinMutex
    HashCache --> InsertionOrder
    
    CacheLock -.->|"pins/unpins"| HashCache
```

**Diagram: Neural Network Cache System Architecture**

The cache operates at three conceptual levels:
1. **Backend Layer**: The actual engine that performs inference (e.g., CUDA).
2. **Cache Wrapper Layer**: `MemCache` (implementing `CachingBackend`) intercepts calls to the underlying backend to check the cache [src/neural/memcache.cc:60-65]().
3. **Core Cache Layer**: `HashKeyedCache` provides the low-level hash table and eviction logic [src/utils/cache.h:49-51]().

**Sources:** [src/neural/memcache.cc:60-98](), [src/neural/memcache.h:34-45](), [src/utils/cache.h:49-56]()

---

## MemCache Integration

`MemCache` acts as a decorator for any `Backend`. It overrides `CreateComputation` to return a `MemCacheComputation` which handles the logic of checking the cache before enqueuing a position for neural network evaluation.

### Data Flow in MemCacheComputation

When search requests an evaluation via `AddInput`, the following flow occurs:

```mermaid
sequenceDiagram
    participant S as Search
    participant MC as MemCacheComputation
    participant HC as HashKeyedCache
    participant WB as WrappedBackend
    
    S->>MC: AddInput(pos, result_ptr)
    MC->>HC: HashKeyedCacheLock(hash)
    alt Cache Hit
        HC-->>MC: CachedValue found
        MC->>MC: CachedValueToEvalResult()
        MC-->>S: FETCHED_IMMEDIATELY
    else Cache Miss
        MC->>WB: AddInput(pos, internal_ptr)
        WB-->>MC: ENQUEUED_FOR_EVAL
        MC-->>S: ENQUEUED_FOR_EVAL
    end
    
    S->>MC: ComputeBlocking()
    MC->>WB: ComputeBlocking()
    WB-->>MC: Results ready
    MC->>HC: Insert(hash, result)
```

**Diagram: MemCache Evaluation Flow**

- **Immediate Fetch**: If the position hash exists in the cache, `AddInput` returns `FETCHED_IMMEDIATELY` and populates the result pointers directly [src/neural/memcache.cc:112-128]().
- **Batching and Insertion**: If it's a miss, the position is passed to the real backend. Once `ComputeBlocking()` is called, the results are retrieved from the backend and then inserted into the cache for future use [src/neural/memcache.cc:142-149]().

**Sources:** [src/neural/memcache.cc:100-160](), [src/neural/backend.h:79-87]()

---

## HashKeyedCache Implementation

### Core Data Structure

The `HashKeyedCache<V>` class is a generic, thread-safe hash table with FIFO eviction and pinning support:

```mermaid
classDiagram
    class HashKeyedCache~V~ {
        -atomic~int~ capacity_
        -int size_
        -int allocated_
        -deque~uint64_t~ insertion_order_
        -vector~Entry~ hash_
        -SpinMutex mutex_
        +Insert(key, value)
        +LookupAndPin(key) V*
        +Unpin(key, value)
        +SetCapacity(capacity)
    }
    
    class Entry {
        +uint64_t key
        +unique_ptr~V~ value
        +int pins
        +bool in_use
    }
    
    class CachedValue {
        +float q
        +float d
        +float m
        +unique_ptr~float[]~ p
    }
    
    HashKeyedCache~V~ *-- Entry : "contains"
    Entry *-- CachedValue : "V is CachedValue"
```

**Diagram: HashKeyedCache and CachedValue Structure**

**Sources:** [src/utils/cache.h:49-56](), [src/utils/cache.h:213-221](), [src/neural/memcache.cc:45-51]()

### FIFO Eviction Policy

Unlike the older `LruCache` (see [src/utils/cache-old.h]()), `HashKeyedCache` uses **FIFO (First-In-First-Out) eviction** for simplicity and performance. It does not update the order of an element when it is accessed [src/utils/cache.h:43-46]().

1. **Insertion**: New keys are pushed to the back of `insertion_order_` [src/utils/cache.h:85]().
2. **Eviction**: When capacity is exceeded, the oldest key is popped from the front of the deque [src/utils/cache.h:225-230]().
3. **Pinning Safety**: If an entry is being evicted but its `pins` count is greater than zero, it is moved to an `evicted_` list until it is fully unpinned [src/utils/cache.h:235-244]().

**Sources:** [src/utils/cache.h:43-46](), [src/utils/cache.h:85-90](), [src/utils/cache.h:223-244]()

---

## Pinning Mechanism

The pinning system prevents eviction of cache entries currently in use by search threads.

### RAII Cache Lock Helper

The `HashKeyedCacheLock<V>` class provides RAII-style automatic pinning/unpinning:

```cpp
// From src/neural/memcache.cc:117
HashKeyedCacheLock<CachedValue> lock(&memcache_->cache_, hash);
if (lock.holds_value()) {
    // Value is pinned and safe to use
    CachedValueToEvalResult(**lock, result);
    return AddInputResult::FETCHED_IMMEDIATELY;
}
// lock goes out of scope and calls Unpin()
```

**Key Pinning Logic:**
- **LookupAndPin**: Increments the `pins` counter for the entry [src/utils/cache.h:122]().
- **Unpin**: Decrements the counter. If the entry was previously evicted (moved to the `evicted_` list) and the count reaches zero, the memory is finally freed [src/utils/cache.h:133-148]().

**Sources:** [src/utils/cache.h:113-161](), [src/utils/cache.h:287-328](), [src/neural/memcache.cc:112-128]()

---

## Cache Configuration and Management

### Capacity and Lifecycle

- **Capacity**: Defined by the `nn-cache-size` option [src/neural/memcache.cc:64]().
- **Clearing**: The cache is cleared when `UpdateConfiguration` detects a change that would invalidate evaluations (e.g., loading different weights) [src/neural/memcache.cc:75-85]().
- **Hashing**: Position hashes for the cache are derived from the `Position` object's internal hash [src/neural/memcache.cc:41-43]().

### Comparison with LRU Cache

| Feature | LruCache (Old) | HashKeyedCache (Current) |
|---------|---------------|-------------------------|
| **Policy** | Least Recently Used | First-In-First-Out |
| **Complexity** | O(1) with list splices | O(1) with simple deque |
| **Locking** | `std::mutex` | `SpinMutex` |
| **Replacement** | Supported | **Not Supported** (Inserts ignored if key exists) |

The current implementation assumes that "eviction while pinned is rare enough to not need to optimize unpin for that case" [src/utils/cache.h:47-48]().

**Sources:** [src/utils/cache.h:39-48](), [src/utils/cache-old.h:41-50](), [src/neural/memcache.cc:62-65]()

---

# Page: Self-Play System

# Self-Play System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/backends/onnx/network_onnx.cc](src/neural/backends/onnx/network_onnx.cc)
- [src/selfplay/game.cc](src/selfplay/game.cc)
- [src/selfplay/game.h](src/selfplay/game.h)
- [src/selfplay/loop.cc](src/selfplay/loop.cc)
- [src/selfplay/loop.h](src/selfplay/loop.h)
- [src/selfplay/multigame.cc](src/selfplay/multigame.cc)
- [src/selfplay/multigame.h](src/selfplay/multigame.h)
- [src/selfplay/tournament.cc](src/selfplay/tournament.cc)
- [src/selfplay/tournament.h](src/selfplay/tournament.h)

</details>



## Purpose and Scope

The Self-Play System orchestrates the generation of training data by playing chess games where the engine plays against itself. This system manages multiple parallel games, configures player options, handles opening books, implements game adjudication rules, and outputs training data in compressed V6 format for neural network training.

For details on neural network backend configuration, see [Neural Network System](#6). For search algorithm details, see [Search Algorithm](#5). For training data format and writing, see [Training Data Generation and Adjudication](#7.2).

**Sources:** [src/selfplay/tournament.h:1-118](), [src/selfplay/game.h:1-130]()

## System Architecture

The self-play system consists of two main layers: tournament orchestration and individual game execution. The `SelfPlayTournament` class manages parallel game execution across multiple worker threads, while `SelfPlayGame` handles individual game play with tree search and move generation.

```mermaid
graph TB
    subgraph "Tournament Layer"
        SPT["SelfPlayTournament"]
        Worker1["Worker Thread 1"]
        Worker2["Worker Thread 2"]
        WorkerN["Worker Thread N"]
        OpeningBook["Opening Book vector&lt;Opening&gt;"]
        DiscardPile["Discard Pile vector&lt;Opening&gt;"]
    end
    
    subgraph "Game Layer"
        SPG1["SelfPlayGame"]
        SPG2["SelfPlayGame"]
        MSPG["MultiSelfPlayGames (Policy/Value Mode)"]
    end
    
    subgraph "Player Configuration"
        P1W["Player1 White OptionsDict"]
        P1B["Player1 Black OptionsDict"]
        P2W["Player2 White OptionsDict"]
        P2B["Player2 Black OptionsDict"]
    end
    
    subgraph "Backend Management"
        Backend1["Backend Instance 1 shared_ptr&lt;Backend&gt;"]
        Backend2["Backend Instance 2 shared_ptr&lt;Backend&gt;"]
        BackendShared["Shared Backend if same config"]
    end
    
    subgraph "Search Execution"
        Tree1["NodeTree Player 1 shared_ptr"]
        Tree2["NodeTree Player 2 shared_ptr"]
        TreeShared["Shared Tree if kShareTree=true"]
        Search["classic::Search"]
    end
    
    subgraph "Output"
        TrainingWriter["TrainingDataWriter"]
        GZFiles["training-*.gz"]
        GameInfo["GameInfo Callback"]
        TournamentInfo["TournamentInfo Callback"]
    end
    
    SPT --> Worker1
    SPT --> Worker2
    SPT --> WorkerN
    SPT --> OpeningBook
    SPT --> DiscardPile
    
    Worker1 --> SPG1
    Worker2 --> SPG2
    WorkerN --> MSPG
    
    SPT --> P1W
    SPT --> P1B
    SPT --> P2W
    SPT --> P2B
    
    P1W --> Backend1
    P1B --> Backend1
    P2W --> Backend2
    P2B --> Backend2
    Backend1 -.->|"IsSameConfiguration"| BackendShared
    Backend2 -.->|"IsSameConfiguration"| BackendShared
    
    SPG1 --> Tree1
    SPG1 --> Tree2
    Tree1 -.->|"if kShareTree"| TreeShared
    Tree2 -.->|"if kShareTree"| TreeShared
    
    SPG1 --> Search
    Search --> Backend1
    Search --> Backend2
    
    SPG1 --> TrainingWriter
    TrainingWriter --> GZFiles
    SPG1 --> GameInfo
    SPT --> TournamentInfo
```

**Sources:** [src/selfplay/tournament.h:44-115](), [src/selfplay/game.h:66-127](), [src/selfplay/tournament.cc:160-273]()

## Core Components

### SelfPlayTournament

The `SelfPlayTournament` class manages parallel execution of self-play games across multiple worker threads. It handles backend initialization, opening book management, and game orchestration.

| Member Variable | Type | Purpose |
|----------------|------|---------|
| `backends_[2][2]` | `shared_ptr<Backend>` | Neural network backends indexed by `[player][color]` [src/selfplay/tournament.h:98]() |
| `player_options_[2][2]` | `OptionsDict` | Configuration options for each player and color [src/selfplay/tournament.h:99]() |
| `search_limits_[2][2]` | `SelfPlayLimits` | Search constraints (visits, playouts, movetime) [src/selfplay/tournament.h:100]() |
| `games_` | `std::list<std::unique_ptr<SelfPlayGame>>` | Active games for abortion support [src/selfplay/tournament.h:89]() |
| `multigames_` | `std::list<std::unique_ptr<MultiSelfPlayGames>>` | Active policy/value mode games [src/selfplay/tournament.h:90]() |
| `openings_` | `std::vector<Opening>` | Opening book loaded from PGN [src/selfplay/tournament.h:85]() |
| `discard_pile_` | `std::vector<Opening>` | Positions discarded due to low visits [src/selfplay/tournament.h:81]() |
| `tournament_info_` | `TournamentInfo` | Aggregated tournament statistics [src/selfplay/tournament.h:92]() |

**Sources:** [src/selfplay/tournament.h:71-114](), [src/selfplay/tournament.cc:160-273]()

### SelfPlayGame

The `SelfPlayGame` class executes a single game between two players (which may be the same engine with different configurations). It manages the game tree, performs searches, handles adjudication, and captures training data.

| Member Variable | Type | Purpose |
|----------------|------|---------|
| `options_[2]` | `PlayerOptions` | White and black player configurations [src/selfplay/game.h:101]() |
| `tree_[2]` | `std::shared_ptr<classic::NodeTree>` | Search trees (shared if `kShareTree=true`) [src/selfplay/game.h:104]() |
| `search_` | `std::unique_ptr<classic::Search>` | Active search instance [src/selfplay/game.h:110]() |
| `training_data_` | `V6TrainingDataArray` | Captured training data [src/selfplay/game.h:124]() |
| `game_result_` | `GameResult` | Final game outcome [src/selfplay/game.h:112]() |
| `min_eval_[2]` | `float[2]` | Minimum evaluation per player for resign tracking [src/selfplay/game.h:116]() |

**Sources:** [src/selfplay/game.h:66-127](), [src/selfplay/game.cc:82-129]()

### PlayerOptions

The `PlayerOptions` structure configures a single player's behavior during self-play.

```cpp
struct PlayerOptions {
  Backend* backend;                                    // Neural network backend
  CallbackUciResponder::BestMoveCallback best_move_callback;
  CallbackUciResponder::ThinkingCallback info_callback;
  OpeningCallback discarded_callback;                  // Called when move discarded
  const OptionsDict* uci_options;                      // UCI parameters
  SelfPlayLimits search_limits;                        // Search constraints
};
```

**Sources:** [src/selfplay/game.h:49-63]()

### SelfPlayLimits

The `SelfPlayLimits` structure defines search termination criteria for each move.

```cpp
struct SelfPlayLimits {
  std::int64_t visits = -1;    // Number of visits (-1 = unlimited)
  std::int64_t playouts = -1;  // Number of playouts (-1 = unlimited)
  std::int64_t movetime = -1;  // Time per move in milliseconds (-1 = unlimited)
  
  std::unique_ptr<classic::ChainedSearchStopper> MakeSearchStopper() const;
};
```

**Sources:** [src/selfplay/game.h:41-47](), [src/selfplay/game.cc:355-370]()

## Execution Flow

The following sequence diagram shows how a tournament executes games across worker threads:

```mermaid
sequenceDiagram
    participant Main
    participant SPT as SelfPlayTournament
    participant Worker as Worker Thread
    participant SPG as SelfPlayGame
    participant Search as classic::Search
    participant Backend
    participant Writer as TrainingDataWriter
    
    Main->>SPT: PopulateOptions(options)
    SPT->>SPT: Load opening book from PGN
    SPT->>SPT: Initialize backends_[2][2]
    Note over SPT: Reuse backend if configs match
    
    Main->>SPT: RunBlocking()
    SPT->>Worker: Start kParallelism threads
    
    loop Worker Loop
        Worker->>SPT: Request game_id
        SPT-->>Worker: Assign game_id, increment games_count_
        Worker->>Worker: Select opening from openings_
        
        Worker->>SPG: Constructor(white_opts, black_opts, shared_tree, opening)
        SPG->>SPG: Create tree_[0], tree_[1]
        SPG->>SPG: Apply opening moves
        
        Worker->>SPG: Play(white_threads, black_threads, training=true)
        
        loop Game Loop
            SPG->>SPG: Check game_result_ != UNDECIDED
            SPG->>SPG: Check ply < 450
            SPG->>Search: Constructor(tree, backend, stoppers)
            SPG->>Search: RunBlocking(threads)
            
            Search->>Backend: GetEvaluation(position)
            Search-->>SPG: Best move found
            
            SPG->>SPG: Check resign conditions
            SPG->>SPG: Check minimum visits threshold
            
            alt training == true
                SPG->>SPG: training_data_.Add()
            end
            
            SPG->>SPG: tree_[0]->MakeMove(move)
            SPG->>SPG: tree_[1]->MakeMove(move)
        end
        
        alt game_result_ != UNDECIDED
            SPG->>Writer: WriteTrainingData(writer)
            Worker->>SPT: game_callback_(GameInfo)
            Worker->>SPT: Update tournament_info_
        end
    end
    
    Worker->>SPT: Thread exits
    SPT->>Main: All workers finished
```

**Sources:** [src/selfplay/tournament.cc:537-584](), [src/selfplay/tournament.cc:275-437](), [src/selfplay/game.cc:131-307]()

## Configuration Options

The self-play system exposes configuration options through the `OptionsParser` system:

### Tournament-Level Options

| Option ID | Type | Default | Description |
|-----------|------|---------|-------------|
| `kShareTreesId` | Bool | `true` | Share search tree between players [src/selfplay/tournament.cc:44]() |
| `kTotalGamesId` | Int | `-1` | Number of games (-1=infinite, -2=book length) [src/selfplay/tournament.cc:47]() |
| `kParallelGamesId` | Int | `8` | Parallel game count [src/selfplay/tournament.cc:51]() |
| `kThreadsId` | Int | `1` | Worker threads per game [src/selfplay/tournament.cc:53]() |
| `kTrainingId` | Bool | `false` | Enable training data generation [src/selfplay/tournament.cc:62]() |
| `kResignPlaythroughId` | Float | `0.0` | Percentage of games ignoring resign [src/selfplay/tournament.cc:79]() |
| `kPolicyModeSizeId` | Int | `0` | Games per thread in policy-only mode [src/selfplay/tournament.cc:68]() |
| `kValueModeSizeId` | Int | `0` | Games per thread in value-only mode [src/selfplay/tournament.cc:71]() |

**Sources:** [src/selfplay/tournament.cc:44-100](), [src/selfplay/tournament.cc:103-158]()

### Game-Level Options

| Option ID | Type | Default | Description |
|-----------|------|---------|-------------|
| `kReuseTreeId` | Bool | `false` | Reuse search tree between moves [src/selfplay/game.cc:39]() |
| `kResignPercentageId` | Float | `0.0` | Win percentage threshold for resignation [src/selfplay/game.cc:41]() |
| `kResignWDLStyleId` | Bool | `false` | Use WDL-style resign logic [src/selfplay/game.cc:44]() |
| `kResignEarliestMoveId` | Int | `0` | Earliest move number for resignation [src/selfplay/game.cc:48]() |
| `kMinimumAllowedVistsId` | Int | `0` | Minimum visits for move selection [src/selfplay/game.cc:51]() |
| `kOpeningStopProbId` | Float | `0.0` | Probability to exit opening early [src/selfplay/game.cc:64]() |

**Sources:** [src/selfplay/game.cc:39-67](), [src/selfplay/game.cc:70-79]()

## Backend Sharing Optimization

The self-play system implements an important optimization: backend instances are shared when player configurations match. This significantly reduces memory usage when the same network is used for multiple player configurations.

```mermaid
graph LR
    subgraph "Configuration Check"
        P1W["Player1 White Config"]
        P1B["Player1 Black Config"]
        P2W["Player2 White Config"]
        P2B["Player2 Black Config"]
    end
    
    subgraph "Backend Creation"
        Check1{"IsSameConfiguration?"}
        Check2{"IsSameConfiguration?"}
        Create1["BackendManager::CreateFromParams"]
        Create2["BackendManager::CreateFromParams"]
    end
    
    subgraph "Backend Storage"
        B00["backends_[0][0]"]
        B01["backends_[0][1]"]
        B10["backends_[1][0]"]
        B11["backends_[1][1]"]
    end
    
    P1W --> Check1
    Check1 -->|"No match"| Create1
    Check1 -->|"Match"| B00
    Create1 --> B00
    
    P1B --> Check2
    Check2 -->|"Match P1W"| B00
    Check2 -->|"No match"| Create2
    Create2 --> B01
    
    P2W --> B10
    P2B --> B11
```

**Sources:** [src/selfplay/tournament.cc:217-236]()

## Opening Book Management

The tournament supports loading openings from PGN files with three selection modes: `sequential`, `shuffled`, or `random` [src/selfplay/tournament.cc:134-136]().

When `kOpeningsMirroredId` is enabled, each opening is played twice (once with each player as white), which is critical for fair evaluation [src/selfplay/tournament.cc:89-92]().

**Sources:** [src/selfplay/tournament.cc:86-94](), [src/selfplay/tournament.cc:275-300]()

## Execution Flow to Code Entities

The following diagram maps the logical self-play flow to the specific classes and methods in the codebase.

```mermaid
graph TD
    Loop["SelfPlayLoop::Run()"] --> SPT_C["SelfPlayTournament::SelfPlayTournament()"]
    SPT_C --> InitB["BackendManager::CreateFromParams()"]
    Loop --> SPT_R["SelfPlayTournament::RunBlocking()"]
    SPT_R --> Worker["SelfPlayTournament::Worker()"]
    Worker --> SPG_C["SelfPlayGame::SelfPlayGame()"]
    Worker --> SPG_P["SelfPlayGame::Play()"]
    SPG_P --> Search["classic::Search::RunBlocking()"]
    SPG_P --> Adjudicate["SelfPlayGame::GetPositionHistory().ComputeGameResult()"]
    SPG_P --> TrainAdd["V6TrainingDataArray::Add()"]
    SPG_P --> TrainWrite["SelfPlayGame::WriteTrainingData()"]
    TrainWrite --> TDW["TrainingDataWriter::Write()"]
```

**Sources:** [src/selfplay/loop.cc:49-67](), [src/selfplay/tournament.cc:537-584](), [src/selfplay/game.cc:131-307](), [src/selfplay/game.h:88-90]()

## Game Execution Modes

The self-play system supports multiple execution modes:

### Standard Search-Based Games
In standard mode, each move involves full MCTS search with the configured `SelfPlayLimits`. This produces high-quality training data but is computationally expensive.

**Sources:** [src/selfplay/tournament.cc:275-437](), [src/selfplay/game.cc:131-307]()

### Policy/Value Multi-Games Mode
When `kPolicyModeSizeId` or `kValueModeSizeId` is non-zero, the system uses `MultiSelfPlayGames` [src/selfplay/multigame.h:54]() for deterministic, fast data generation. This mode:
- Uses 1-node searches (policy-only or value-only evaluation) via `PolicyEvaluator` or `ValueEvaluator` [src/selfplay/multigame.cc:36-99]().
- Plays multiple games simultaneously per worker thread.

**Sources:** [src/selfplay/tournament.cc:439-535](), [src/selfplay/multigame.cc:103-123]()

## Game Adjudication

Games terminate through natural means (checkmate, stalemate, repetition) or adjudication:

- **Resignation**: Win percentage drops below `kResignPercentageId` [src/selfplay/game.cc:41]().
- **Move Limit**: Game reaches 450 plies [src/selfplay/game.cc:152]().
- **Tablebase**: Syzygy positions are probed via `syzygy_tb_->probe_wdl` [src/selfplay/game.cc:139-145]().

**Sources:** [src/selfplay/game.cc:148-229]()

---

# Page: Tournament Organization and Game Management

# Tournament Organization and Game Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/chess/pgn.h](src/chess/pgn.h)
- [src/selfplay/game.cc](src/selfplay/game.cc)
- [src/selfplay/game.h](src/selfplay/game.h)
- [src/selfplay/loop.cc](src/selfplay/loop.cc)
- [src/selfplay/loop.h](src/selfplay/loop.h)
- [src/selfplay/tournament.cc](src/selfplay/tournament.cc)
- [src/selfplay/tournament.h](src/selfplay/tournament.h)
- [src/utils/cppattributes.h](src/utils/cppattributes.h)
- [src/utils/random.cc](src/utils/random.cc)
- [src/utils/random.h](src/utils/random.h)

</details>



## Purpose and Scope

This document describes the tournament orchestration system used for self-play game generation in Leela Chess Zero. The `SelfPlayTournament` class manages multiple concurrent games between configured players, handles backend sharing optimization, and coordinates parallel execution. The `SelfPlayGame` class manages individual game execution, including move selection, search coordination, and tree management.

For information about training data generation and game adjudication details, see [Training Data Generation and Adjudication](#7.2). For search implementation details, see [Classic Search Implementation](#5.2).

## Core Classes and Structures

### SelfPlayTournament

The `SelfPlayTournament` class [src/selfplay/tournament.h:44-115]() orchestrates multiple self-play games, managing worker threads, backend allocation, and statistics aggregation.

**Key responsibilities:**
- Creating and managing worker threads for parallel game execution
- Backend sharing optimization across player configurations
- Opening book management and distribution
- Tournament statistics tracking and reporting
- Game lifecycle coordination (start, abort, wait)

### SelfPlayGame

The `SelfPlayGame` class [src/selfplay/game.h:66-127]() represents a single game between two players (which may use the same or different configurations).

**Key responsibilities:**
- Executing individual moves with search
- Managing separate or shared search trees between players
- Applying opening book positions
- Handling resign logic and adjudication
- Coordinating with training data capture

### PlayerOptions Structure

The `PlayerOptions` structure [src/selfplay/game.h:49-63]() encapsulates all configuration needed for one player in a game.

```cpp
struct PlayerOptions {
  Backend* backend;                                  // Neural network backend
  CallbackUciResponder::BestMoveCallback best_move_callback;
  CallbackUciResponder::ThinkingCallback info_callback;
  OpeningCallback discarded_callback;
  const OptionsDict* uci_options;                   // UCI parameter dictionary
  SelfPlayLimits search_limits;                     // Visits/playouts/time limits
};
```

### SelfPlayLimits Structure

The `SelfPlayLimits` structure [src/selfplay/game.h:41-47]() defines search termination conditions for each move.

```cpp
struct SelfPlayLimits {
  std::int64_t visits = -1;      // Maximum visits per move (-1 = unlimited)
  std::int64_t playouts = -1;    // Maximum playouts per move (-1 = unlimited)
  std::int64_t movetime = -1;    // Time per move in milliseconds (-1 = unlimited)
};
```

**Sources:** [src/selfplay/tournament.h:1-118](), [src/selfplay/game.h:1-130]()

## Tournament Architecture

### Class Relationship Diagram

```mermaid
graph TB
    subgraph "Tournament Orchestration"
        Tournament["SelfPlayTournament"]
        Worker["Worker Thread Pool"]
        GameList["std::list&lt;unique_ptr&lt;SelfPlayGame&gt;&gt;"]
        MultiGameList["std::list&lt;unique_ptr&lt;MultiSelfPlayGames&gt;&gt;"]
    end
    
    subgraph "Player Configuration"
        PlayerOpts["PlayerOptions[2][2]<br/>player1/2 × white/black"]
        SearchLimits["SelfPlayLimits[2][2]"]
        Backend1["backends_[0][0]<br/>player1 white"]
        Backend2["backends_[0][1]<br/>player1 black"]
        Backend3["backends_[1][0]<br/>player2 white"]
        Backend4["backends_[1][1]<br/>player2 black"]
    end
    
    subgraph "Game Execution"
        Game["SelfPlayGame"]
        Tree1["NodeTree tree_[0]<br/>white/shared"]
        Tree2["NodeTree tree_[1]<br/>black/shared"]
        Search["classic::Search"]
    end
    
    subgraph "Opening Book"
        Openings["std::vector&lt;Opening&gt; openings_"]
        DiscardPile["std::vector&lt;Opening&gt; discard_pile_"]
        OpeningMode["OpeningsMode:<br/>sequential/shuffled/random"]
    end
    
    Tournament --> Worker
    Tournament --> GameList
    Tournament --> MultiGameList
    Tournament --> PlayerOpts
    Tournament --> Openings
    
    PlayerOpts --> Backend1
    PlayerOpts --> Backend2
    PlayerOpts --> Backend3
    PlayerOpts --> Backend4
    PlayerOpts --> SearchLimits
    
    Worker --> Game
    Game --> Tree1
    Game --> Tree2
    Game --> Search
    Game --> Backend1
    
    Tournament --> DiscardPile
    Openings --> OpeningMode
```

**Sources:** [src/selfplay/tournament.h:44-115](), [src/selfplay/game.h:66-127]()

## Configuration System

### Hierarchical Player Configuration

The tournament uses a hierarchical configuration structure with four option contexts:

| Context Level | Hierarchy | Purpose |
|--------------|-----------|---------|
| `player1` | Top level | Options specific to player 1 |
| `player2` | Top level | Options specific to player 2 |
| `white` | Sub-context of player1/player2 | Options when playing white |
| `black` | Sub-context of player1/player2 | Options when playing black |

This creates a 2×2 configuration matrix: `player_options_[player_idx][color_idx]` where indices 0/1 represent player1/player2 and white/black respectively.

**Configuration setup** [src/selfplay/tournament.cc:103-112]():
```cpp
// Creates contexts: player1, player2, white, black
options->AddContext("player1");
options->AddContext("player2");
options->AddContext("white");
options->AddContext("black");

// Each player context has white/black subdicts as aliases
for (const auto context : {"player1", "player2"}) {
  auto* dict = options->GetMutableOptions(context);
  dict->AddSubdict("white")->AddAliasDict(&options->GetOptionsDict("white"));
  dict->AddSubdict("black")->AddAliasDict(&options->GetOptionsDict("black"));
}
```

### Key Configuration Options

| Option ID | Type | Default | Description |
|-----------|------|---------|-------------|
| `kShareTreesId` | bool | true | Share search tree between players |
| `kTotalGamesId` | int | -1 | Total games to play (-1=forever, -2=book length) |
| `kParallelGamesId` | int | 8 | Number of parallel games |
| `kThreadsId` | int | 1 | CPU threads per player per game |
| `kPlayoutsId` | int | -1 | Playouts per move |
| `kVisitsId` | int | -1 | Visits per move |
| `kTimeMsId` | int | -1 | Milliseconds per move |
| `kTrainingId` | bool | false | Enable training data generation |
| `kResignPlaythroughId` | float | 0.0 | % of games ignoring resign |
| `kPolicyModeSizeId` | int | 0 | Games per thread in policy-only mode |
| `kValueModeSizeId` | int | 0 | Games per thread in value-only mode |

**Sources:** [src/selfplay/tournament.cc:44-158]()

## Backend Sharing Optimization

The tournament implements an important optimization: if multiple player/color combinations use identical backend configurations, they share a single backend instance to conserve memory.

### Backend Sharing Algorithm

```mermaid
graph TB
    Start["Initialize backends_[2][2] array"]
    Loop["For each (player, color) pair"]
    CheckExisting{"Backend with same<br/>configuration exists?"}
    ReuseBackend["Reuse existing backend<br/>from backend_list"]
    CreateNew["Create new backend<br/>BackendManager::CreateFromParams"]
    WrapMemCache["Wrap in MemCache"]
    AddToList["Add to backend_list"]
    AssignBackend["Assign to backends_[player][color]"]
    
    Start --> Loop
    Loop --> CheckExisting
    CheckExisting -->|Yes| ReuseBackend
    CheckExisting -->|No| CreateNew
    CreateNew --> WrapMemCache
    WrapMemCache --> AddToList
    AddToList --> AssignBackend
    ReuseBackend --> AssignBackend
    AssignBackend --> Loop
```

**Implementation** [src/selfplay/tournament.cc:217-236]():

The algorithm iterates through all four player/color combinations and uses `backend->IsSameConfiguration(opts)` to check if an existing backend can be reused. This comparison checks that weights files, network parameters, and other backend settings match exactly.

```cpp
std::vector<std::shared_ptr<Backend>> backend_list;
for (int name_idx : {0, 1}) {
  for (int color_idx : {0, 1}) {
    const auto& opts = options.GetSubdict(name).GetSubdict(color);
    
    // Check if any existing backend has same configuration
    for (const auto& backend : backend_list) {
      if (backend->IsSameConfiguration(opts)) {
        backends_[name_idx][color_idx] = backend;
        break;
      }
    }
    
    // Create new backend if no match found
    if (!backends_[name_idx][color_idx]) {
      backends_[name_idx][color_idx] = 
          CreateMemCache(BackendManager::Get()->CreateFromParams(opts),
                        options.GetSubdict(name));
      backend_list.emplace_back(backends_[name_idx][color_idx]);
    }
  }
}
```

### Common Sharing Scenarios

| Scenario | Shared Backends | Memory Savings |
|----------|----------------|----------------|
| Same network for both players | All 4 slots share 1 backend | 75% |
| Player uses same network for both colors | 2 backends (1 per player) | 50% |
| Each slot has different network | 4 separate backends | 0% |

**Sources:** [src/selfplay/tournament.cc:216-236]()

## Game Execution Flow

### Tournament Worker Thread

Each worker thread executes the following loop [src/selfplay/tournament.cc:537-584]():

```mermaid
sequenceDiagram
    participant Worker as "Worker Thread"
    participant Mutex as "mutex_"
    participant Tournament as "SelfPlayTournament"
    participant Game as "SelfPlayGame"
    
    loop Until games_count_ >= kTotalGames or abort_
        Worker->>Mutex: Lock
        
        alt abort_ == true
            Mutex-->>Worker: Break loop
        end
        
        alt multi_games_size_ > 0
            Note over Worker: Multi-game mode
            Worker->>Tournament: Calculate game batch size
            Worker->>Tournament: games_count_ += batch_size
        else Standard mode
            Note over Worker: Single game mode
            Worker->>Tournament: game_id = games_count_++
        end
        
        Mutex->>Worker: Unlock
        
        alt multi_games_size_ > 0
            Worker->>Tournament: PlayMultiGames(game_id, count)
        else
            Worker->>Tournament: PlayOneGame(game_id)
        end
    end
```

### Single Game Execution (PlayOneGame)

The `PlayOneGame` method [src/selfplay/tournament.cc:275-437]() orchestrates a single game:

**Steps:**
1. **Determine player colors** - Based on game number and `first_game_black_` randomization
2. **Select opening** - From opening book using sequential, shuffled, or random mode
3. **Configure player options** - Set up callbacks, backends, limits for both players
4. **Create game** - Instantiate `SelfPlayGame` with white/black options and opening
5. **Execute game** - Call `game.Play()` which blocks until completion
6. **Process results** - Update tournament statistics and write training data
7. **Cleanup** - Remove game from active games list

**Opening selection logic** [src/selfplay/tournament.cc:278-300]():
- **Mirrored mode**: `openings_[(game_number / 2) % openings_.size()]` - Each opening played twice
- **Random mode**: Random selection from book
- **Sequential/Shuffled**: `openings_[game_number % openings_.size()]`
- **Discard pile**: Random chance to start from previously discarded position

**Sources:** [src/selfplay/tournament.cc:275-437]()

### Game Play Loop

The core game loop in `SelfPlayGame::Play` [src/selfplay/game.cc:131-307]():

```mermaid
stateDiagram-v2
    [*] --> InitializeGame
    InitializeGame --> CheckGameEnd
    
    CheckGameEnd --> GameOver: GameResult != UNDECIDED
    CheckGameEnd --> CheckPlyLimit: GameResult == UNDECIDED
    CheckPlyLimit --> GameOver: Ply >= 450
    CheckPlyLimit --> SelectPlayer: Ply < 450
    
    SelectPlayer --> TrimTree: !kReuseTreeId
    SelectPlayer --> CreateSearch: kReuseTreeId
    TrimTree --> CreateSearch
    
    CreateSearch --> RunSearch
    RunSearch --> CheckAbort
    CheckAbort --> GameOver: abort_ == true
    CheckAbort --> ProcessMove: abort_ == false
    
    ProcessMove --> CheckResign
    CheckResign --> GameOver: Resign triggered
    CheckResign --> ValidateMove: No resign
    ValidateMove --> CaptureTraining
    CaptureTraining --> ApplyMove
    ApplyMove --> SwitchPlayer
    SwitchPlayer --> CheckGameEnd
    
    GameOver --> [*]
```

**Key decision points:**
1. **Tree reuse** - If `kReuseTreeId` is false, call `tree_[idx]->TrimTreeAtHead()` to discard subtrees [src/selfplay/game.cc:158-160]()
2. **Search creation** - Create `classic::Search` with player's backend, options, and stoppers [src/selfplay/game.cc:172-176]()
3. **Move validation** - Retry temperature-based selection if move has insufficient visits [src/selfplay/game.cc:234-268]()
4. **Resign check** - Evaluate if position meets resign threshold based on WDL or win% [src/selfplay/game.cc:198-229]()

**Sources:** [src/selfplay/game.cc:131-307]()

## Parallel Execution Architecture

### Worker Thread Management

```mermaid
graph LR
    subgraph "SelfPlayTournament"
        Main["Main Thread"]
        ThreadMutex["threads_mutex_"]
        GameMutex["mutex_"]
    end
    
    subgraph "Worker Pool"
        W1["Worker Thread 1"]
        W2["Worker Thread 2"]
        W3["Worker Thread N"]
    end
    
    subgraph "Active Games"
        G1["Game 1<br/>games_ list"]
        G2["Game 2"]
        G3["Game 3"]
        MG1["MultiGame 1<br/>multigames_ list"]
    end
    
    Main -->|"StartAsync()"| ThreadMutex
    ThreadMutex --> W1
    ThreadMutex --> W2
    ThreadMutex --> W3
    
    W1 -->|"Lock mutex_"| GameMutex
    W2 -->|"Lock mutex_"| GameMutex
    W3 -->|"Lock mutex_"| GameMutex
    
    GameMutex --> G1
    GameMutex --> G2
    GameMutex --> G3
    GameMutex --> MG1
```

### Synchronization Points

The tournament uses two mutexes for different purposes:

| Mutex | Protected Resources | Lock Scope |
|-------|-------------------|------------|
| `mutex_` | `games_`, `multigames_`, `games_count_`, `abort_`, `openings_`, `discard_pile_`, `tournament_info_` | Short critical sections during game creation/destruction and counter updates |
| `threads_mutex_` | `threads_` vector | Only during thread creation (`StartAsync`) and joining (`Wait`) |

**Thread lifecycle** [src/selfplay/tournament.cc:586-625]():

**StartAsync** [src/selfplay/tournament.cc:586-591]():
```cpp
void SelfPlayTournament::StartAsync() {
  Mutex::Lock lock(threads_mutex_);
  while (threads_.size() < kParallelism) {
    threads_.emplace_back([&]() { Worker(); });
  }
}
```

**Wait** [src/selfplay/tournament.cc:609-625]():
```cpp
void SelfPlayTournament::Wait() {
  {
    Mutex::Lock lock(threads_mutex_);
    while (!threads_.empty()) {
      threads_.back().join();    // Block until thread completes
      threads_.pop_back();
    }
  }
  {
    Mutex::Lock lock(mutex_);
    if (!abort_) {
      SaveResults();
      tournament_info_.finished = true;
      tournament_callback_(tournament_info_);
    }
  }
}
```

**Abort** [src/selfplay/tournament.cc:627-634]():
```cpp
void SelfPlayTournament::Abort() {
  Mutex::Lock lock(mutex_);
  abort_ = true;
  for (auto& game : games_)
    if (game) game->Abort();          // Signal each game to abort
  for (auto& game : multigames_)
    if (game) game->Abort();
}
```

**Sources:** [src/selfplay/tournament.cc:537-643]()

## Multi-Game Mode (Policy/Value)

For fast training data generation, the tournament supports deterministic "multi-game" modes using `MultiSelfPlayGames` [src/selfplay/tournament.cc:439-535]().

### Mode Selection

| Option | Value | Behavior |
|--------|-------|----------|
| `kPolicyModeSizeId` | > 0 | Policy-only mode: select moves deterministically from policy head |
| `kValueModeSizeId` | > 0 | Value-only mode: select moves deterministically from value head |
| Both set to 0 | - | Standard search-based mode |

**Restrictions** [src/selfplay/tournament.cc:191-207]():
- Cannot enable both policy and value modes simultaneously
- Requires opening book (deterministic play needs variety)
- Must not exceed opening book size to avoid duplicate data
- Only supports mirrored openings mode
- Does not use `--visits`, `--playouts`, or `--movetime` (fixed 1-node behavior)

### Multi-Game Execution Flow

```mermaid
sequenceDiagram
    participant Worker as "Worker Thread"
    participant Tournament as "SelfPlayTournament"
    participant MG1 as "MultiSelfPlayGames<br/>(player1 white)"
    participant MG2 as "MultiSelfPlayGames<br/>(player2 white)"
    
    Worker->>Tournament: PlayMultiGames(game_id, count)
    
    Note over Tournament: Collect batch of openings
    Tournament->>Tournament: openings = openings_[(game_id/2 + i) % size]
    
    Note over Tournament: Create first multi-game batch
    Tournament->>MG1: Create with player1=white, player2=black
    Tournament->>MG1: Play()
    Note over MG1: Plays all openings with player1 as white
    
    Note over Tournament: Create reverse multi-game batch
    Tournament->>MG2: Create with player2=white, player1=black
    Tournament->>MG2: Play()
    Note over MG2: Plays same openings with player2 as white
    
    loop For each opening
        MG1->>Tournament: GetGameResult(i)
        Tournament->>Tournament: Update tournament_info_
        Tournament->>Tournament: Call game_callback_
        
        MG2->>Tournament: GetGameResult(i)
        Tournament->>Tournament: Update tournament_info_
        Tournament->>Tournament: Call game_callback_
    end
    
    Tournament->>Worker: Return
```

**Key characteristics:**
- Processes `2 * multi_games_size_` games per batch
- Plays each opening twice (once with each player as white)
- Uses only backends for the starting color (no switching during game)
- Much faster than search-based games (single evaluation per move)

**Sources:** [src/selfplay/tournament.cc:439-535]()

## Opening Book Management

### Opening Structure

The `Opening` structure [src/chess/pgn.h:45-49]() contains:
```cpp
struct Opening {
  std::string start_fen = ChessBoard::kStartposFen;
  MoveList moves;
};
```

### Opening Distribution Modes

The tournament supports three modes for distributing openings [src/selfplay/tournament.cc:182-189]():

**Sequential**: Openings distributed in order
```cpp
opening = openings_[game_number % openings_.size()];
```

**Shuffled**: Openings shuffled once at initialization using `Random::Shuffle` [src/utils/random.h:48]().
```cpp
Random::Get().Shuffle(openings_.begin(), openings_.end());
opening = openings_[game_number % openings_.size()];
```

**Random**: Each game selects random opening using `Random::GetInt` [src/utils/random.cc:40-44]().
```cpp
opening = openings_[Random::Get().GetInt(0, openings_.size() - 1)];
```

### Mirrored Openings

When `kOpeningsMirroredId` is true, openings are played in pairs:
```cpp
opening = openings_[(game_number / 2) % openings_.size()];
```
Game N and game N+1 use the same opening but with reversed colors.

### Discard Pile Mechanism

The discard pile [src/selfplay/tournament.cc:291-299]() implements a probabilistic restart from positions that were discarded during move selection (when a temperature-selected move had insufficient visits).

**Discard pile behavior:**
- With probability `kDiscardedStartChance`, select opening from `discard_pile_` instead of book
- Maximum 10,000 positions retained to avoid memory growth [src/selfplay/game.cc:354-369]()
- Random element swapped to end and popped when limit exceeded
- Positions added via `PlayerOptions::discarded_callback` [src/selfplay/game.cc:264-266]()

**Sources:** [src/selfplay/tournament.cc:182-300](), [src/selfplay/game.cc:354-369](), [src/chess/pgn.h:45-49](), [src/utils/random.h:47-61]()

## Statistics and Callbacks

### TournamentInfo Structure

The tournament maintains aggregate statistics in `tournament_info_` [src/selfplay/tournament.h:92]():

```cpp
struct TournamentInfo {
  int results[3][2];          // [result][is_black] where result: 0=white_won, 1=draw, 2=black_won
  int move_count_;            // Total moves across all games
  uint64_t nodes_total_;      // Total nodes searched across all games
  bool finished;              // Tournament completed
};
```

### GameInfo Callback

After each game completes, `game_callback_` is invoked [src/selfplay/tournament.cc:398-417]():

```cpp
GameInfo game_info;
game_info.game_result = game.GetGameResult();
game_info.is_black = player1_black;
game_info.game_id = game_number;
game_info.initial_fen = opening.start_fen;
game_info.moves = game.GetMoves();
game_info.play_start_ply = game.GetStartPly();
game_info.min_false_positive_threshold = game.GetWorstEvalForWinnerOrDraw();
game_info.training_filename = writer.GetFileName();  // If training enabled
```

### Results File Output

If `kTournamentResultsFile` is specified, results are appended in PGN-like format [src/selfplay/tournament.cc:646-666]():

```
[White "player1_weights"]
[Black "player2_weights"]
[Results "player1_white_wins player1_white_losses player1_draws"]

[White "player2_weights"]
[Black "player1_weights"]
[Results "player2_white_wins player2_white_losses player2_draws"]
```

**Sources:** [src/selfplay/tournament.cc:398-437](), [src/selfplay/tournament.cc:646-666]()

## Search Limits and Stoppers

### Limit Specification

Each player/color combination has independent search limits stored in `search_limits_[player_idx][color_idx]` [src/selfplay/tournament.cc:238-261]().

**Validation rules:**
- Standard mode: At least one of `playouts`, `visits`, or `movetime` must be specified (not -1)
- Multi-game mode: All limits must be -1 (games use fixed 1-node behavior)

### Search Stopper Construction

The `SelfPlayLimits::MakeSearchStopper` method [src/selfplay/game.cc:355-370]() creates a `ChainedSearchStopper` with:

```cpp
auto result = std::make_unique<classic::ChainedSearchStopper>();

// Always add VisitsStopper to prevent exceeding internal limit
result->AddStopper(std::make_unique<classic::VisitsStopper>(visits, false));

if (playouts >= 0) {
  result->AddStopper(std::make_unique<classic::PlayoutsStopper>(playouts, false));
}

if (movetime >= 0) {
  result->AddStopper(std::make_unique<classic::TimeLimitStopper>(movetime));
}
```

Additional stoppers are added by `classic::PopulateIntrinsicStoppers` [src/selfplay/game.cc:165-166](), which includes mate detection, smart pruning, and other search-termination logic.

**Sources:** [src/selfplay/tournament.cc:238-261](), [src/selfplay/game.cc:355-370]()

## Tree Management

### Shared vs. Separate Trees

The `SelfPlayGame` constructor [src/selfplay/game.cc:82-129]() initializes search trees based on the `shared_tree` parameter:

**Shared tree mode** (`shared_tree == true`):
```cpp
tree_[0] = std::make_shared<classic::NodeTree>();
tree_[0]->ResetToPosition(orig_fen_, {});
tree_[1] = tree_[0];  // Both players share the same tree
```

**Separate tree mode** (`shared_tree == false`):
```cpp
tree_[0] = std::make_shared<classic::NodeTree>();
tree_[0]->ResetToPosition(orig_fen_, {});
tree_[1] = std::make_shared<classic::NodeTree>();
tree_[1]->ResetToPosition(orig_fen_, {});  // Independent trees
```

### Advantages and Trade-offs

| Mode | Memory Usage | Search Efficiency | Use Case |
|------|--------------|-------------------|----------|
| Shared tree | Lower (single tree) | Higher (accumulated knowledge) | Training games with same network |
| Separate trees | Higher (two trees) | Independent evaluation | Testing different networks |

### Tree Reuse Between Moves

The `kReuseTreeId` option [src/selfplay/game.cc:158-160]() controls whether to preserve subtrees after each move:

**Reuse enabled** (default for self-play):
- Tree grows continuously throughout the game
- Previous search knowledge retained
- Must call `tree_[idx]->MakeMove(move)` to advance tree position

**Reuse disabled**:
- Tree trimmed to just the current position: `tree_[idx]->TrimTreeAtHead()`
- Each move searches from scratch
- Reduces memory but loses accumulated search knowledge

**Sources:** [src/selfplay/game.cc:82-129](), [src/selfplay/game.cc:158-160]()

## Move Selection and Validation

### Temperature-Based Selection with Minimum Visits

The move selection loop [src/selfplay/game.cc:234-268]() implements a retry mechanism to ensure selected moves meet quality thresholds:

```mermaid
flowchart TD
    GetBestMove["search_->GetBestMove()"]
    FindMaxN["Find max N across all edges"]
    CheckCurrent["Check current move N"]
    
    CompareN{"cur_n == max_n<br/>OR<br/>cur_n >= MinimumAllowedVisits?"}
    Accept["Accept move<br/>Break loop"]
    CheckUndecided{"Position<br/>undecided?"}
    Discard["Add to discard_pile_<br/>via discarded_callback"]
    Reset["search_->ResetBestMove()"]
    
    GetBestMove --> FindMaxN
    FindMaxN --> CheckCurrent
    CheckCurrent --> CompareN
    CompareN -->|Yes| Accept
    CompareN -->|No| CheckUndecided
    CheckUndecided -->|Yes| Discard
    CheckUndecided -->|No| Reset
    Discard --> Reset
    Reset --> GetBestMove
```

This ensures temperature-based exploration doesn't select moves with very low visit counts, which could produce poor training data.

**Sources:** [src/selfplay/game.cc:234-268]()

## Opening Stop Probability

The tournament supports early exit from opening book positions using probabilistic stopping [src/selfplay/game.cc:101-128]().

**Configuration:**
- `kOpeningStopProbId` set independently for white and black players
- If both are zero: use full opening
- If equal and non-zero: probabilistic exit allowed
- If different and both non-zero: throws exception

**Exit probability calculation:**
```cpp
int positions = opening.moves.size() - ply + 1;
auto exit_threshold = std::max(
    exit_prob_now,
    exit_prob_now / (exit_prob_now * ((positions + 1) / 2) +
                     exit_prob_next * (positions / 2))
);

if (Random::Get().GetFloat(1.0f) < exit_threshold) {
  break;  // Exit opening book at this position
}
```

This formula adjusts the probability to avoid bias toward later positions in the opening.

**Sources:** [src/selfplay/game.cc:101-128]()

---

# Page: Training Data Generation and Adjudication

# Training Data Generation and Adjudication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_rescorer.cmd](build_rescorer.cmd)
- [src/neural/decoder.cc](src/neural/decoder.cc)
- [src/rescorer_main.cc](src/rescorer_main.cc)
- [src/selfplay/game.cc](src/selfplay/game.cc)
- [src/selfplay/game.h](src/selfplay/game.h)
- [src/selfplay/loop.cc](src/selfplay/loop.cc)
- [src/selfplay/loop.h](src/selfplay/loop.h)
- [src/selfplay/tournament.cc](src/selfplay/tournament.cc)
- [src/selfplay/tournament.h](src/selfplay/tournament.h)
- [src/trainingdata/reader.cc](src/trainingdata/reader.cc)
- [src/trainingdata/reader.h](src/trainingdata/reader.h)
- [src/trainingdata/rescorer.cc](src/trainingdata/rescorer.cc)
- [src/trainingdata/rescorer.h](src/trainingdata/rescorer.h)
- [src/trainingdata/trainingdata.cc](src/trainingdata/trainingdata.cc)
- [src/trainingdata/trainingdata.h](src/trainingdata/trainingdata.h)
- [src/trainingdata/trainingdata_v6.h](src/trainingdata/trainingdata_v6.h)
- [src/trainingdata/trainingdata_v7.h](src/trainingdata/trainingdata_v7.h)
- [src/trainingdata/writer.cc](src/trainingdata/writer.cc)
- [src/trainingdata/writer.h](src/trainingdata/writer.h)
- [subprojects/packagefiles/gaviotatb/meson.build](subprojects/packagefiles/gaviotatb/meson.build)

</details>



This page documents the systems responsible for generating training data during self-play and determining when games should be adjudicated (terminated early) based on evaluation thresholds or game length limits. These systems are critical for the self-play training pipeline that produces data for neural network training.

For information about the overall self-play tournament organization and game execution, see [Tournament Organization and Game Management](#7.1). For information about how the neural network evaluations are cached and managed, see [Neural Network Caching](#6.7).

---

## System Overview

The training data generation and adjudication systems operate during self-play games. As games progress, position evaluations and search statistics are collected into training data structures. Simultaneously, adjudication logic monitors game state to determine when games should be terminated early, either due to one side having an overwhelming advantage (resignation) or due to excessive game length.

The system produces training data in the V6 format, stored in compressed `.gz` files. Each training data record contains the position encoding, policy targets (visit distributions), value targets (win/draw/loss probabilities), and the final game outcome.

---

## Training Data Structure

### V6TrainingDataArray

The `V6TrainingDataArray` class is the primary data structure for accumulating training samples during a game. It is instantiated per game and collects data for each move position.

```mermaid
classDiagram
    class V6TrainingDataArray {
        +Add(node, position_history, best_eval, played_eval, is_proof, best_move, played_move, legal_moves, nn_eval, policy_temp)
        +Write(writer, game_result, adjudicated)
        -std::vector~V6TrainingData~ training_data_
        -FillEmptyHistory fill_empty_history_[2]
        -InputFormat input_format_
    }
    
    class V6TrainingData {
        +uint32_t version
        +uint32_t input_format
        +float probabilities[1858]
        +uint64_t planes[104]
        +float root_q
        +float best_q
        +float root_d
        +float best_d
        +float result_q
        +float result_d
        +float plies_left
        +uint8_t invariance_info
    }
    
    class TrainingDataWriter {
        +WriteChunk(chunk_data)
        +Finalize()
    }
    
    V6TrainingDataArray "1" *-- "many" V6TrainingData
    V6TrainingDataArray --> TrainingDataWriter : writes to
```

**Sources:** [src/trainingdata/trainingdata.h:37-60](), [src/trainingdata/trainingdata_v6.h:37-86]()

The `V6TrainingData` struct is packed with a fixed size of 8356 bytes to ensure consistent binary serialization. It stores:
- **Position encoding**: 104 `uint64_t` bitmasks representing the board state [src/trainingdata/trainingdata_v6.h:41]().
- **Policy target**: Visit distribution from the MCTS search in `probabilities[1858]` [src/trainingdata/trainingdata_v6.h:40]().
- **Value targets**: Search-based `root_q`/`root_d` and final game outcome `result_q`/`result_d` [src/trainingdata/trainingdata_v6.h:62-70]().
- **MLH target**: `plies_left` which estimates the remaining moves in the game [src/trainingdata/trainingdata_v6.h:68]().

---

## Training Data Collection During Self-Play

Training data is collected during the main game loop in `SelfPlayGame::Play()`. After each search completes, the position and search statistics are added to the training data array.

### Data Collection Flow

```mermaid
sequenceDiagram
    participant Game as SelfPlayGame::Play()
    participant Search as classic::Search
    participant Node as classic::Node
    participant TData as V6TrainingDataArray
    participant Backend as Backend
    
    Game->>Game: Initialize position
    loop Each move until game ends
        Game->>Search: RunBlocking()
        Search-->>Game: Best move + eval
        
        alt Training enabled
            Game->>TData: Add(node, history, evals, moves, legal_moves, nn_eval)
            TData->>TData: EncodePositionForNN()
            TData->>TData: Calculate Policy KLD
            TData->>TData: ReverseBitsInBytes(planes)
        end
        
        Game->>Game: MakeMove()
        Game->>Game: Check Adjudication
    end
```

**Sources:** [src/selfplay/game.cc:131-307](), [src/trainingdata/trainingdata.cc:114-220]()

### Policy and Value Capture

The `Add` function calculates the Kullback-Leibler divergence (`policy_kld`) between the visit distribution and the neural network's original policy to measure search "surprise" [src/trainingdata/trainingdata.cc:148-172](). It also captures the castling rights as bitmasks if the network format supports Chess960 [src/trainingdata/trainingdata.cc:182-192]().

---

## Training Data Writing and Rescoring

### Writing to Disk

When a game completes, `V6TrainingDataArray::Write` updates every chunk with the final `GameResult` and sets adjudication flags in `invariance_info` before passing them to the `TrainingDataWriter` [src/trainingdata/trainingdata.cc:80-112]().

### Rescoring System

The `Rescorer` is a separate utility (often used via `RunRescorer`) that can post-process training data files.

```mermaid
graph TD
    Input[.gz Training Files] --> Reader[TrainingDataReader]
    Reader --> RescoreFn[RescoreTrainingData]
    
    subgraph "Rescoring Logic"
        RescoreFn --> TB[SyzygyTablebase Probe]
        RescoreFn --> DB[Deblunder Check]
        RescoreFn --> PS[Policy Substitution]
    end
    
    TB --> Output[Rescored .gz Files]
    DB --> Output
    PS --> Output
```

**Sources:** [src/trainingdata/rescorer.cc:446-530](), [src/trainingdata/rescorer.h:46-52]()

Key rescoring features:
- **Deblunder**: Uses move Q-values to detect if the played move was a blunder, potentially adjusting the Z-value target [src/trainingdata/rescorer.cc:70-80]().
- **Tablebase Injection**: Injects perfect WDL/DTZ information from Syzygy or Gaviota tablebases into the training samples [src/trainingdata/rescorer.cc:38-49]().

---

## Adjudication System

Adjudication terminates games early to save computation time.

### Adjudication Logic

| Type | Condition | Result |
| :--- | :--- | :--- |
| **Ply Limit** | Game ply >= 450 | Draw [src/selfplay/game.cc:152-155]() |
| **Resign (Win%)** | Eval < `resign-percentage` | Opponent Wins [src/selfplay/game.cc:222-228]() |
| **Resign (WDL)** | `best_w/l/d` > `1.0 - resignpct` | Specific W/D/L [src/selfplay/game.cc:202-220]() |
| **Repetition** | 3-fold repetition detected | Draw [src/selfplay/game.cc:148]() |

### Adjudication Flow in Code

```mermaid
graph TB
    CheckEnd["SelfPlayGame::Play() loop"]
    
    CheckEnd --> ResultCheck{"ComputeGameResult()"}
    ResultCheck -->|UNDECIDED| PlyCheck{"Ply >= 450?"}
    ResultCheck -->|DECIDED| End["Natural End"]
    
    PlyCheck -->|Yes| AdjDraw["adjudicated_ = true (Draw)"]
    PlyCheck -->|No| ResignCheck{"Resign Enabled?"}
    
    ResignCheck -->|Yes| StyleCheck{"WDL Style?"}
    ResignCheck -->|No| Continue["Next Move"]
    
    StyleCheck -->|No| WinPct["eval < resignpct"]
    StyleCheck -->|Yes| WDL["best_w/l/d > threshold"]
    
    WinPct -->|True| AdjResign["adjudicated_ = true (Loss)"]
    WDL -->|True| AdjResign
```

**Sources:** [src/selfplay/game.cc:146-229]()

### Resign Playthrough

To validate resignation thresholds, a percentage of games (defined by `resign-playthrough`) ignore the resignation trigger but still report the "false positive" threshold to the UCI responder as `resign_report` [src/selfplay/tournament.cc:79-81](), [src/selfplay/loop.cc:74-79]().

---

## Configuration Summary

### UCI Options for Training and Adjudication

| Option | File:Line | Default | Purpose |
| :--- | :--- | :--- | :--- |
| `training` | [tournament.cc:62]() | `false` | Enables writing `.gz` training data |
| `resign-percentage` | [game.cc:42]() | `0.0f` | Threshold for adjudication |
| `resign-wdlstyle` | [game.cc:44]() | `false` | Use WDL instead of Win% for resignation |
| `minimum-allowed-visits`| [game.cc:51]() | `0` | Min visits for non-best move selection |
| `opening-stop-prob` | [game.cc:64]() | `0.0f` | Probability to start self-play from opening ply |

**Sources:** [src/selfplay/tournament.cc:43-100](), [src/selfplay/game.cc:38-80]()

---

# Page: Utilities and Infrastructure

# Utilities and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/utils/exception.h](src/utils/exception.h)
- [src/utils/filesystem.h](src/utils/filesystem.h)
- [src/utils/filesystem.posix.cc](src/utils/filesystem.posix.cc)
- [src/utils/filesystem.win32.cc](src/utils/filesystem.win32.cc)
- [src/utils/logging.cc](src/utils/logging.cc)
- [src/utils/logging.h](src/utils/logging.h)
- [src/utils/string.cc](src/utils/string.cc)
- [src/utils/string.h](src/utils/string.h)

</details>



This page documents the core utilities, filesystem abstractions, logging systems, mathematical functions, and threading primitives that provide foundational support across the Leela Chess Zero codebase. These components are designed for high-performance execution, cross-platform compatibility, and thread-safe operation.

## Overview

The `lczero` utility layer bridges the gap between the operating system and the engine's high-level logic. It provides standardized interfaces for filesystem access, string manipulation, and logging that behave consistently across Linux, macOS, and Windows.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Filesystem["Filesystem Management"]
        Diagnostics["Logging & Diagnostics"]
        Concurrency["Thread Synchronization"]
        DataHandling["String & Data Utilities"]
    end

    subgraph "Code Entity Space"
        FS_API["utils/filesystem.h<br/>CreateDirectory()<br/>GetFileList()"]
        LOG_API["utils/logging.h<br/>LogMessage<br/>LOGFILE/CERR/COUT"]
        SYNC_API["utils/mutex.h<br/>Mutex<br/>SpinMutex"]
        STR_API["utils/string.h<br/>StrJoin()<br/>Trim()"]
    end

    Filesystem -.-> FS_API
    Diagnostics -.-> LOG_API
    Concurrency -.-> SYNC_API
    DataHandling -.-> STR_API

    FS_API --- LOG_API
    SYNC_API --- LOG_API
```

Sources: [src/utils/filesystem.h:35-68](), [src/utils/logging.h:41-93](), [src/utils/string.h:30-64](), [src/utils/mutex.h:42-171]()

## Filesystem Abstraction

Lc0 uses a platform-agnostic filesystem API to manage configuration files, neural network weights, and cache directories. The implementation is split into POSIX-compliant [src/utils/filesystem.posix.cc:38-175]() and Windows-specific [src/utils/filesystem.win32.cc:36-95]() backends.

### Directory and File Operations
The engine provides wrappers for common tasks:
*   `CreateDirectory(path)`: Creates a directory, handling "already exists" errors silently [src/utils/filesystem.h:39]().
*   `GetFileList(directory)`: Returns regular files within a directory, filtering out special files or broken symlinks [src/utils/filesystem.h:43]().
*   `GetFileSize(filename)` and `GetFileTime(filename)`: Retrieve metadata using `stat` (POSIX) or `GetFileAttributesExA` (Windows) [src/utils/filesystem.h:46-49]().

### Standard Paths
The system automatically locates user-specific and system-wide directories for different OS architectures:

| Function | POSIX (Linux/macOS) Behavior | Windows Behavior |
| :--- | :--- | :--- |
| `GetUserCacheDirectory()` | Checks `XDG_CACHE_HOME` or `~/.cache/` [src/utils/filesystem.posix.cc:96-111]() | Returns empty string [src/utils/filesystem.win32.cc:74-76]() |
| `GetUserConfigDirectory()` | Checks `XDG_CONFIG_HOME` or `~/.config/` [src/utils/filesystem.posix.cc:113-128]() | Returns empty string [src/utils/filesystem.win32.cc:78-80]() |
| `GetSystemDataDirectoryList()` | Returns `/usr/local/share/` and `/usr/share/` [src/utils/filesystem.posix.cc:161-173]() | Returns empty list [src/utils/filesystem.win32.cc:90-92]() |

Sources: [src/utils/filesystem.h:30-68](), [src/utils/filesystem.posix.cc:38-175](), [src/utils/filesystem.win32.cc:36-95]()

## Logging and Diagnostics

The logging system provides thread-safe output to files, `stdout`, and `stderr`. It uses a singleton `Logging` class to manage the destination file and an internal buffer for messages generated before a log file is initialized.

### Core Logging Entities
```mermaid
classDiagram
    class Logging {
        +Get()$ Logging
        +SetFilename(string)
        -WriteLineRaw(string)
        -Mutex mutex_
        -deque buffer_
    }
    class LogMessage {
        +LogMessage(file, line)
        ~LogMessage()
    }
    class StderrLogMessage {
        -LogMessage log_
    }
    class StdoutLogMessage {
        -LogMessage log_
    }

    LogMessage --|> ostringstream
    StderrLogMessage --|> ostringstream
    StdoutLogMessage --|> ostringstream
    LogMessage ..> Logging : calls WriteLineRaw()
```

*   **`LogMessage`**: Captures file and line information, prepends a timestamp and thread ID, and flushes to the `Logging` singleton upon destruction [src/utils/logging.cc:72-78]().
*   **Macros**: Developers use `LOGFILE`, `CERR`, and `COUT` macros which instantiate these classes [src/utils/logging.h:91-93]().
*   **Buffer**: If no log file is set, the system maintains a circular buffer of the last 200 lines [src/utils/logging.cc:37-50]().

Sources: [src/utils/logging.h:41-93](), [src/utils/logging.cc:41-86]()

## String Manipulation

The `string.h` utility provides specialized functions for parsing UCI commands and processing chess data.
*   **Trimming**: `LeftTrim`, `RightTrim`, and `Trim` handle whitespace removal [src/utils/string.cc:75-91]().
*   **Splitting/Joining**: `StrSplit` and `StrJoin` facilitate parsing comma-separated lists or whitespace-delimited UCI tokens [src/utils/string.cc:37-65]().
*   **FlowText**: Wraps long strings to a specific width, used for formatting help text or console output [src/utils/string.cc:99-119]().

Sources: [src/utils/string.h:30-64](), [src/utils/string.cc:37-121]()

## Thread Synchronization Utilities

Lc0 implements several thread synchronization primitives to handle concurrent access to shared resources. These are critical for ensuring thread safety in a high-performance chess engine.

### Mutex Implementations
The codebase provides several mutex implementations with different characteristics:
- **Mutex**: Wrapper around `std::mutex` with clang thread safety annotations [src/utils/mutex.h:42]().
- **SharedMutex**: Wrapper around `std::shared_timed_mutex` for reader-writer lock functionality [src/utils/mutex.h:73]().
- **RpSharedMutex**: Reader-preference shared mutex based on fair shared mutex [src/utils/mutex.h:139]().
- **SpinMutex**: Low-overhead mutex for short critical sections, using atomic operations [src/utils/mutex.h:120]().

Sources: [src/utils/mutex.h:42-171]()

## Specialized Infrastructure Components

The following topics cover high-performance data structures and mathematical utilities used in the search and neural network evaluation pipelines.

### Tensor Operations and Utilities
This system handles multi-dimensional array manipulation, specifically for neural network inputs and outputs. It includes the `TransposeTensor` implementation for transforming data layouts between different backend requirements.
For details, see [Tensor Operations and Utilities](#8.1).

### General Cache System
The engine relies on a sophisticated caching layer to avoid redundant neural network evaluations and search computations. This includes the `HashKeyedCache` which features FIFO eviction and pinning mechanics.
For details, see [General Cache System](#8.2).

## Error Handling
Lc0 uses a custom `Exception` class derived from `std::runtime_error`. When an exception is thrown, it automatically logs the error message to the active log file before propagating [src/utils/exception.h:36-41]().

Sources: [src/utils/exception.h:30-43]()

---

# Page: Tensor Operations and Utilities

# Tensor Operations and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/neural/xla/onnx2hlo.h](src/neural/xla/onnx2hlo.h)
- [src/neural/xla/print_hlo.h](src/neural/xla/print_hlo.h)
- [src/neural/xla/xla_tensor.cc](src/neural/xla/xla_tensor.cc)
- [src/neural/xla/xla_tensor.h](src/neural/xla/xla_tensor.h)
- [src/utils/fp16_utils.h](src/utils/fp16_utils.h)
- [src/utils/fp16_utils_test.cc](src/utils/fp16_utils_test.cc)
- [src/utils/fp8_utils.h](src/utils/fp8_utils.h)
- [src/utils/hashcat.h](src/utils/hashcat.h)
- [src/utils/hashcat_test.cc](src/utils/hashcat_test.cc)
- [src/utils/transpose.h](src/utils/transpose.h)

</details>



## Purpose and Scope

This document describes the tensor manipulation utilities provided by the lc0 codebase, specifically focusing on multi-dimensional array transposition and floating-point conversion utilities. These utilities are essential for converting between different tensor layouts and numeric formats when loading neural network weights, preparing data for various backends, and converting between model formats.

For neural network backend architecture and weight loading, see [Network Factory and Backend Architecture](#6.1) and [Weights Loading and Protocol Buffers](#6.2). For model conversion tools that utilize these utilities, see [ONNX Model Integration](#6.5) and [XLA and HLO Compilation](#6.6).

**Sources:** [src/utils/transpose.h:1-68](), [src/utils/fp16_utils.h:1-123]()

---

## Tensor Transposition Overview

Neural network models store weights as multi-dimensional tensors. Different frameworks and backends use different memory layout conventions for these tensors. The lc0 codebase must convert between these layouts when:
- Loading weights from protocol buffer files (.pb.gz format).
- Converting models to ONNX format.
- Preparing inputs for different neural network backends.
- Compiling models to XLA HLO format.

**Sources:** [src/utils/transpose.h:36-40]()

### TransposeTensor Function

The core tensor transposition utility is a template function defined in `src/utils/transpose.h` [src/utils/transpose.h:40-42]().

#### Function Signature
```cpp
template <class T>
void TransposeTensor(const std::vector<int>& dims, 
                     std::vector<int> order,
                     const std::vector<T> from, 
                     T* to)
```

#### Parameters
| Parameter | Type | Description |
|-----------|------|-------------|
| `dims` | `const std::vector<int>&` | Dimensions of the source tensor. Example: `{120, 60, 3, 3}`. |
| `order` | `std::vector<int>` | Permutation mapping from new dimension indices to old dimension indices. Empty vector defaults to complete reversal [src/utils/transpose.h:45-48](). |
| `from` | `const std::vector<T>` | Source tensor data in flattened (1D) form. |
| `to` | `T*` | Destination pointer for transposed data. |

**Sources:** [src/utils/transpose.h:40-48]()

#### Algorithm Details
The function uses an "odometer-style" counter (`cur_idx`) to track the current position in the output tensor's multi-dimensional space [src/utils/transpose.h:49-65]().

```mermaid
graph TB
    Input["Input: Flattened tensor<br/>dims = [D0, D1, D2, ...]<br/>order = [O0, O1, O2, ...]"]
    
    InitIdx["Initialize cur_idx = [0, 0, 0, ...]<br/>for output position tracking"]
    
    Loop["For each output element<br/>(iterate from.size() times)"]
    
    Compute["Compute source index:<br/>from_idx = 0<br/>for i in order:<br/>  from_idx *= dims[i]<br/>  from_idx += cur_idx[i]"]
    
    Copy["Copy element:<br/>to[output_pos] = from[from_idx]"]
    
    Increment["Increment cur_idx<br/>(odometer-style):<br/>rightmost dimension first"]
    
    Check{"All elements<br/>processed?"}
    
    Done["Done: Transposed tensor in 'to'"]
    
    Input --> InitIdx
    InitIdx --> Loop
    Loop --> Compute
    Compute --> Copy
    Copy --> Increment
    Increment --> Check
    Check -->|No| Loop
    Check -->|Yes| Done
```
**Diagram: TransposeTensor Algorithm Flow**
**Sources:** [src/utils/transpose.h:43-65]()

---

## Floating Point Conversion Utilities

Lc0 supports multiple floating-point formats for neural network weights and activations, including FP32, FP16, BF16, and various FP8 formats. These are critical for backends that support reduced precision (e.g., CUDA, XLA).

### Half-Precision (FP16)
The engine provides `FP32toFP16` and `FP16toFP32` functions. On x86/x64 and AArch64 platforms, these utilize hardware intrinsics (F16C) [src/utils/fp16_utils.h:44-69](). If hardware support is missing, a software fallback implementation is used [src/utils/fp16_utils.h:72-120]().

### 8-Bit Floating Point (FP8)
Support for FP8 formats is primarily used in the XLA backend:
- **E5M2**: 5-bit exponent, 2-bit mantissa. `FP32toFP8E5M2` and `FP8E5M2toFP32` [src/utils/fp8_utils.h:44-109]().
- **E4M3FN**: 4-bit exponent, 3-bit mantissa. `FP32toFP8E4M3FN` and `FP8E4M3FNtoFP32` [src/utils/fp8_utils.h:111-155]().

**Sources:** [src/utils/fp16_utils.h:42-122](), [src/utils/fp8_utils.h:42-157]()

---

## XLA Tensor Infrastructure

The XLA backend introduces a specialized hierarchy for managing tensors in host memory before they are passed to the XLA compiler or after they are received as results.

### XlaTensor Hierarchy
- `XlaTensor`: Abstract interface for host-memory tensors in XLA format [src/neural/xla/xla_tensor.h:66-80]().
- `XlaTensorNotOwned`: A wrapper for existing memory (e.g., ONNX buffers) to avoid copies [src/neural/xla/xla_tensor.h:84-100]().
- `XlaMutableTensor`: A tensor that owns its memory buffer and supports `Reshape` and `Cast` operations [src/neural/xla/xla_tensor.h:103-137]().

### Type Casting
`XlaMutableTensor::Cast` supports converting tensors between FP32 and reduced formats (FP16, BF16, FP8E5M2) using the conversion utilities described above [src/neural/xla/xla_tensor.cc:95-156]().

```mermaid
graph LR
    subgraph "Natural Language"
        FP32["32-bit Float"]
        FP16["16-bit Float"]
        BF16["Brain Float"]
        FP8["8-bit Float"]
    end

    subgraph "Code Entity Space"
        XMT["XlaMutableTensor::Cast"]
        F16U["FP32toFP16"]
        BF16U["FP32toBF16"]
        FP8U["FP32toFP8E5M2_Saturate"]
    end

    FP32 -- "Convert to" --> XMT
    XMT -- "calls" --> F16U
    XMT -- "calls" --> BF16U
    XMT -- "calls" --> FP8U
```
**Diagram: Floating Point Casting Pipeline**
**Sources:** [src/neural/xla/xla_tensor.cc:123-137](), [src/neural/xla/xla_tensor.h:123-124]()

---

## Utility Integration

The following diagram illustrates how these utilities bridge the gap between high-level model definitions (ONNX) and low-level backend execution (XLA).

```mermaid
graph TD
    subgraph "Model Loading"
        ONNX["pblczero::ModelProto"]
        O2X["OnnxTensorToXlaTensor"]
    end

    subgraph "Tensor Management"
        XT["XlaTensor Interface"]
        XMT["XlaMutableTensor"]
        TT["TransposeTensor"]
    end

    subgraph "XLA Backend"
        O2H["ConvertOnnxToHlo"]
        HLO["pblczero::HloModuleProto"]
    end

    ONNX --> O2X
    O2X --> XT
    XT --> XMT
    XMT --> TT
    TT --> O2H
    O2H --> HLO
```
**Diagram: Tensor Data Flow for XLA Compilation**
**Sources:** [src/neural/xla/onnx2hlo.h:71-79](), [src/neural/xla/xla_tensor.h:66-137](), [src/utils/transpose.h:41-42]()

---

## Hashing Utilities

Lc0 includes `HashCat` for combining multiple 64-bit values into a single hash, which is used extensively in the engine for position and state identification.

- `Hash(uint64_t val)`: Scrambles a single 64-bit value [src/utils/hashcat.h:35-38]().
- `HashCat(uint64_t hash, uint64_t x)`: Appends a value to an existing hash [src/utils/hashcat.h:41-44]().
- `HashCat(std::initializer_list<uint64_t> args)`: Combines a list of values [src/utils/hashcat.h:47-51]().

**Sources:** [src/utils/hashcat.h:32-53]()

---

# Page: General Cache System

# General Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sh](build.sh)
- [src/utils/atomic_vector.h](src/utils/atomic_vector.h)
- [src/utils/cache-old.h](src/utils/cache-old.h)
- [src/utils/cache.h](src/utils/cache.h)
- [src/utils/mutex.h](src/utils/mutex.h)
- [src/utils/smallarray.h](src/utils/smallarray.h)
- [src/utils/spinhelper.h](src/utils/spinhelper.h)

</details>



## Purpose and Scope

This document describes the general-purpose cache infrastructure used throughout the Leela Chess Zero codebase, specifically the `HashKeyedCache` template class and its associated utilities. This cache system provides thread-safe, hash-based storage with pinning support and FIFO eviction.

The primary use case for this cache is neural network evaluation caching (see [Neural Network Caching]() for specific NN integration details). However, the implementation is generic and can cache any type of value.

This document covers:
- `HashKeyedCache<V>` implementation and data structures
- Pinning mechanism for preventing premature eviction
- FIFO eviction policy and capacity management
- Thread synchronization using `SpinMutex`
- Comparison with the older `LruCache` implementation

**Sources:** [src/utils/cache.h:1-49]()

---

## Cache Architecture Overview

The cache system consists of two primary components:

| Component | Purpose | Thread-Safe |
|-----------|---------|-------------|
| `HashKeyedCache<V>` | Core cache implementation with pinning | Yes |
| `HashKeyedCacheLock<V>` | RAII wrapper for automatic pin management | N/A |

The `HashKeyedCache` uses a hash table with open addressing (linear probing) for lookups, combined with a FIFO queue for eviction ordering. Keys are 64-bit unsigned integers (`uint64_t`).

**Sources:** [src/utils/cache.h:39-50](), [src/utils/cache.h:287-290]()

### HashKeyedCache Data Structure Layout

```mermaid
graph TB
    subgraph "HashKeyedCache<V>"
        Capacity["capacity_ (atomic<int>)<br/>Max elements allowed"]
        Size["size_ (int)<br/>Current elements in cache"]
        Allocated["allocated_ (int)<br/>Elements in memory<br/>(includes pinned evicted)"]
        InsertOrder["insertion_order_ (deque<uint64_t>)<br/>FIFO queue of keys"]
        Evicted["evicted_ (vector<Entry>)<br/>Pinned but evicted entries"]
        Hash["hash_ (vector<Entry>)<br/>Open-addressed hash table"]
        Mutex["mutex_ (SpinMutex)<br/>Protects all state"]
    end
    
    subgraph "Entry Structure"
        Key["key (uint64_t)"]
        Value["value (unique_ptr<V>)"]
        Pins["pins (int)<br/>Pin reference count"]
        InUse["in_use (bool)<br/>Slot occupied"]
    end
    
    Hash -->|"contains"| Entry
    Evicted -->|"contains"| Entry
    InsertOrder -->|"tracks insertion order"| Key
    
    Capacity -.->|"triggers eviction"| InsertOrder
    Size -.->|"count of valid entries"| Hash
    Allocated -.->|"includes"| Hash
    Allocated -.->|"includes"| Evicted
```

**Sources:** [src/utils/cache.h:213-221](), [src/utils/cache.h:276-284]()

---

## Core Operations

### Insert Operation

The `Insert()` method adds a new entry to the cache or silently ignores the operation if the key already exists. This "insert-only" semantic prevents accidental overwrites.

**Method Signature:**
```cpp
void Insert(uint64_t key, std::unique_ptr<V> val)
```

**Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant HashKeyedCache
    participant Hash as "hash_ (vector)"
    participant InsertOrder as "insertion_order_"
    participant EvictItem
    
    Client->>HashKeyedCache: Insert(key, val)
    HashKeyedCache->>HashKeyedCache: Check capacity == 0
    alt capacity is 0
        HashKeyedCache-->>Client: Return immediately
    end
    
    HashKeyedCache->>HashKeyedCache: Acquire mutex lock
    HashKeyedCache->>Hash: Find slot via linear probing
    
    alt Key already exists
        HashKeyedCache-->>Client: Silently return (no-op)
    end
    
    alt Key is new
        HashKeyedCache->>Hash: Store key, value, pins=0, in_use=true
        HashKeyedCache->>InsertOrder: push_back(key)
        HashKeyedCache->>HashKeyedCache: Increment size_, allocated_
        HashKeyedCache->>EvictItem: EvictToCapacity(capacity_)
        HashKeyedCache-->>Client: Return
    end
```

**Sources:** [src/utils/cache.h:66-90]()

### Lookup and Pinning

The `LookupAndPin()` method retrieves a value by key and increments its pin count. Pinned entries cannot be deallocated during eviction, ensuring safe concurrent access.

**Method Signature:**
```cpp
V* LookupAndPin(uint64_t key)
```

**Implementation Details:**
- Uses linear probing to locate the entry: `idx = key % hash_.size()` [src/utils/cache.h:118]()
- On cache hit: increments `pins` and returns raw pointer [src/utils/cache.h:122-123]()
- On cache miss: returns `nullptr` [src/utils/cache.h:128]()
- Thread-safe via `SpinMutex::Lock` [src/utils/cache.h:116]()

**Sources:** [src/utils/cache.h:113-129]()

### Unpinning Mechanism

The `Unpin()` method decrements the pin count of a previously pinned entry. Entries with zero pins can be deallocated.

**Unpin Search Order:**

```mermaid
graph TB
    Start["Unpin(key, value)"]
    Start --> LockMutex["Acquire SpinMutex lock"]
    LockMutex --> CheckEvicted["Search evicted_ list"]
    
    CheckEvicted -->|"Found in evicted_"| DecPins1["Decrement pins"]
    DecPins1 --> CheckZero1{"pins == 0?"}
    CheckZero1 -->|"Yes"| Dealloc["Decrement allocated_<br/>erase from evicted_"]
    CheckZero1 -->|"No"| Return1["Return"]
    Dealloc --> Return1
    
    CheckEvicted -->|"Not found"| CheckHash["Search hash_ table<br/>using linear probing"]
    CheckHash --> DecPins2["Decrement pins"]
    DecPins2 --> Return2["Return"]
    
    Return1 --> End["Release lock"]
    Return2 --> End
```

**Why check `evicted_` first?** Entries in the `evicted_` list are pinned entries that have been evicted from the hash table but are still in memory. They must be checked before the main hash table to correctly handle references to evicted-but-pinned entries.

**Sources:** [src/utils/cache.h:133-161]()

---

## FIFO Eviction Policy

The cache uses a strict **First-In-First-Out (FIFO)** eviction policy, implemented via the `insertion_order_` deque. This is simpler and faster than LRU, as it requires no updates on cache hits.

### Eviction Process

```mermaid
graph TD
    EvictItem["EvictItem()"]
    EvictItem --> DecSize["Decrement size_"]
    EvictItem --> GetOldest["Pop front from insertion_order_"]
    GetOldest --> FindInHash["Locate entry in hash_ using key"]
    
    FindInHash --> CheckPins{"Entry pins == 0?"}
    
    CheckPins -->|"Yes (unpinned)"| Deallocate["Decrement allocated_<br/>Reset value (calls destructor)<br/>Set in_use = false"]
    
    CheckPins -->|"No (pinned)"| MoveToEvicted["Move to evicted_ list<br/>Set hash_ entry in_use = false"]
    
    Deallocate --> Rehash["Rehash following entries<br/>to maintain probe chain"]
    MoveToEvicted --> Rehash
    
    Rehash --> End["Return"]
```

**Linear Probing Rehash:** After removing an entry, subsequent entries in the probe chain must be checked and potentially moved backward to maintain lookup correctness. The `InRange()` helper determines if a rehashed entry should move.

**Sources:** [src/utils/cache.h:223-267]()

### Capacity Management

The `SetCapacity()` method dynamically resizes the cache and triggers eviction if needed:

1. Evict entries to meet new capacity: `EvictToCapacity(capacity)` [src/utils/cache.h:175]()
2. Rebuild hash table with new size: `capacity * kLoadFactor + 1` [src/utils/cache.h:178-179]()
3. Rehash all remaining entries into the new table [src/utils/cache.h:182-194]()

The load factor of **1.9** provides a balance between space efficiency and probe chain length.

**Sources:** [src/utils/cache.h:166-197](), [src/utils/cache.h:51]()

---

## Thread Safety with SpinMutex

All operations acquire a `SpinMutex` lock for exclusive access to the cache state. `SpinMutex` is a lightweight spinlock suitable for short critical sections.

**SpinMutex Implementation:**
- Uses `std::atomic<int>` with `compare_exchange_weak` [src/utils/mutex.h:154-170]()
- Implements exponential backoff via `SpinloopPause()` [src/utils/mutex.h:127-135]()
- Yields the thread after 512 spins to avoid starvation [src/utils/mutex.h:160-164]()

**Guarded Members:**
- `size_` - Current number of valid entries
- `allocated_` - Total entries in memory (including evicted but pinned)
- `insertion_order_` - FIFO queue
- `evicted_` - List of pinned but evicted entries
- `hash_` - Main hash table

**Sources:** [src/utils/cache.h:276-284](), [src/utils/mutex.h:138-171]()

---

## HashKeyedCacheLock RAII Wrapper

The `HashKeyedCacheLock<V>` class provides automatic pin management using RAII (Resource Acquisition Is Initialization) principles.

**Usage Pattern:**
```cpp
HashKeyedCache<NetworkResult> cache;
uint64_t position_hash = /* ... */;

{
    HashKeyedCacheLock<NetworkResult> lock(&cache, position_hash);
    if (lock) {
        // Cache hit - use the value
        NetworkResult* result = *lock;
        // ... use result ...
    } else {
        // Cache miss - compute and insert
    }
} // Automatic Unpin() on destruction
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| Constructor | Calls `LookupAndPin()` on the cache [src/utils/cache.h:292-293]() |
| Destructor | Calls `Unpin()` if value was found [src/utils/cache.h:296-298]() |
| `operator bool()` | Check if lookup succeeded [src/utils/cache.h:301]() |
| `operator->()` / `operator*()` | Access the cached value [src/utils/cache.h:304-305]() |
| Move constructor/assignment | Transfer ownership without unpinning [src/utils/cache.h:311-321]() |

**Sources:** [src/utils/cache.h:287-327]()

---

## Comparison with LruCache

The codebase contains an older `LruCache` implementation in [src/utils/cache-old.h](). The current `HashKeyedCache` was introduced to address performance limitations.

### Key Differences

| Feature | LruCache | HashKeyedCache |
|---------|----------|----------------|
| **Eviction Policy** | Least Recently Used [src/utils/cache-old.h:41]() | First-In-First-Out [src/utils/cache.h:46]() |
| **Lookup Overhead** | Updates LRU order (splice) [src/utils/cache-old.h:75]() | No update needed [src/utils/cache.h:43]() |
| **Data Structure** | `std::list` + `std::unordered_map` [src/utils/cache-old.h:148-150]() | `std::vector` (open addressing) [src/utils/cache.h:283]() |
| **Lock Type** | `std::mutex` [src/utils/cache-old.h:158]() | `SpinMutex` [src/utils/cache.h:276]() |
| **Replace Support** | Yes (updates value) [src/utils/cache-old.h:58]() | No (insert ignored) [src/utils/cache.h:45]() |

**Sources:** [src/utils/cache-old.h:40-159](), [src/utils/cache.h:39-46]()

---

## Implementation Details

### Entry Struct

The `Entry` struct is the fundamental storage unit:

```cpp
struct Entry {
    uint64_t key;              // Hash key
    std::unique_ptr<V> value;  // Owned value
    int pins = 0;              // Reference count
    bool in_use = false;       // Slot occupied flag
};
```

**Memory Ownership:** The cache takes ownership of values via `std::unique_ptr<V>`, ensuring automatic cleanup when entries are deallocated.

**Sources:** [src/utils/cache.h:213-221]()

### Linear Probing Implementation

The cache uses open addressing with linear probing for collision resolution:

1. Compute initial index: `idx = key % hash_.size()` [src/utils/cache.h:71]()
2. If slot occupied and key doesn't match, increment: `idx = (idx + 1) % hash_.size()` [src/utils/cache.h:78-79]()
3. Continue until empty slot found or key matched [src/utils/cache.h:72-80]()

**Sources:** [src/utils/cache.h:71-80](), [src/utils/cache.h:118-127]()

### Performance Characteristics

| Operation | Time Complexity | Notes |
|-----------|----------------|-------|
| `Insert()` | O(1) average | Linear probing with load factor 1.9 [src/utils/cache.h:51]() |
| `LookupAndPin()` | O(1) average | Uses linear probing [src/utils/cache.h:118]() |
| `Unpin()` | O(1) average | Checks `evicted_` vector then `hash_` [src/utils/cache.h:137-159]() |
| `SetCapacity()` | O(n) | Full rehash of all elements [src/utils/cache.h:182-194]() |

**Sources:** [src/utils/cache.h:51-210]()

---

# Page: Continuous Integration and Deployment

# Continuous Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/Dockerfile](.circleci/Dockerfile)
- [.circleci/config.yml](.circleci/config.yml)
- [.clang-format](.clang-format)
- [.gitmodules](.gitmodules)
- [appveyor.yml](appveyor.yml)
- [cross-files/aarch64-darwin](cross-files/aarch64-darwin)
- [cross-files/aarch64-linux-android](cross-files/aarch64-linux-android)
- [cross-files/armv7a-linux-android](cross-files/armv7a-linux-android)
- [cross-files/x86_64-darwin](cross-files/x86_64-darwin)
- [scripts/appveyor_android_build.cmd](scripts/appveyor_android_build.cmd)
- [scripts/appveyor_android_package.cmd](scripts/appveyor_android_package.cmd)
- [scripts/appveyor_win_build.cmd](scripts/appveyor_win_build.cmd)
- [subprojects/protobuf.wrap](subprojects/protobuf.wrap)

</details>



This document describes the automated build, test, and deployment infrastructure for lc0. The system uses AppVeyor for Windows/Android builds and CircleCI for Linux/macOS builds, handling multiple backend configurations, dependency management, optimization passes, and automated release packaging.

For information about the build system itself (Meson configuration and backend detection), see [Build System Architecture](#2.1). For backend compilation details, see [Neural Network System](#6).

## Overview

The CI/CD system orchestrates builds across multiple neural network backends (CUDA, cuDNN, ONNX, OpenBLAS, DNNL, DirectX12, OpenCL, Android), manages third-party dependencies through caching, applies Profile-Guided Optimization (PGO) for release builds, executes test suites, packages executables with required runtime libraries, and deploys release artifacts to GitHub.

The primary CI/CD platforms are:
*   **AppVeyor**: Windows and Android builds, configured via [appveyor.yml:1-198]().
*   **CircleCI**: Linux (Ubuntu) and macOS (Intel/ARM universal) builds, configured via [.circleci/config.yml:1-137]().

**Sources:** [appveyor.yml:1-198](), [.circleci/config.yml:1-137]()

## CI/CD Pipeline Architecture

```mermaid
flowchart TB
    subgraph Trigger["Trigger Events"]
        Push["Git Push"]
        Tag["Git Tag"]
    end
    
    subgraph Platforms["CI Platforms"]
        AppVeyor["AppVeyor (Windows/Android)"]
        CircleCI["CircleCI (Linux/macOS)"]
    end

    subgraph Matrix["Build Matrix Dispatch"]
        MatrixConfig["appveyor.yml matrix"]
        CuDNN["gpu-nvidia-cudnn"]
        CUDA12["gpu-nvidia-cuda12"]
        CPUDNNL["cpu-dnnl"]
        ONNX["onnx"]
        Android["android"]
        LinuxGCC["Linux GCC (CircleCI)"]
        MacUniversal["macOS Universal (CircleCI)"]
    end
    
    subgraph Install["Dependency Installation"]
        CheckCache["Check C:\cache (AppVeyor)"]
        AptInstall["apt-get install (Linux)"]
        DownloadDeps["Download Dependencies"]
        InstallCUDA["Install CUDA Toolkit"]
        InstallONNX["Install ONNX Runtime"]
    end
    
    subgraph Build["Build Process"]
        MesonConfig["meson build"]
        MSBuild["msbuild lc0.sln (Win)"]
        Ninja["ninja (Linux/Mac)"]
        PGO["PGO (Release Only)"]
    end
    
    subgraph Package["Packaging & Deployment"]
        CollectArtifacts["Collect Executables"]
        CreateZip["Create Archives"]
        AndroidAPK["Create .apk"]
        UploadGitHub["Upload to GitHub Releases"]
    end
    
    Push --> Platforms
    Tag --> Platforms
    
    Platforms --> MatrixConfig
    MatrixConfig --> CuDNN
    MatrixConfig --> CUDA12
    MatrixConfig --> ONNX
    MatrixConfig --> Android
    MatrixConfig --> LinuxGCC
    MatrixConfig --> MacUniversal
    
    CuDNN --> CheckCache
    LinuxGCC --> AptInstall
    
    CheckCache --> DownloadDeps
    AptInstall --> DownloadDeps
    
    DownloadDeps --> MesonConfig
    MesonConfig --> MSBuild
    MesonConfig --> Ninja
    
    MSBuild --> PGO
    PGO --> CollectArtifacts
    Ninja --> CollectArtifacts
    
    CollectArtifacts --> CreateZip
    CollectArtifacts --> AndroidAPK
    CreateZip --> UploadGitHub
    AndroidAPK --> UploadGitHub
```

**Sources:** [appveyor.yml:1-198](), [.circleci/config.yml:1-137](), [scripts/appveyor_win_build.cmd:1-31]()

## Build Matrix Configuration

The CI system defines a build matrix in [appveyor.yml:7-17]() and jobs in [.circleci/config.yml:2-100]() that spawn parallel build jobs for different backend configurations.

| Configuration Name | Platform | Backend Type | Key Libraries | Tag-Only Build |
|-------------------|----------|--------------|---------------|----------------|
| `gpu-nvidia-cudnn` | Windows | GPU | CUDA 10.1, cuDNN | Yes |
| `gpu-nvidia-cuda12`| Windows | GPU | CUDA 12.9, CUTLASS | No |
| `cpu-dnnl`        | Windows | CPU | DNNL 1.5.0 | Yes |
| `onnx`            | Windows | GPU/Multi | ONNX Runtime 1.22.1 | No |
| `android`         | Android  | Mobile | OpenBLAS (ARM) | No |
| `build`           | Linux    | GPU/ONNX | CUDA 11.6, ONNX 1.22 | No |
| `mac`             | macOS    | Metal/CPU | ISPC 1.21.0 | Tag-Only |

**Sources:** [appveyor.yml:7-27](), [.circleci/config.yml:2-41](), [.circleci/config.yml:42-81]()

## Dependency Management and Caching

### Windows (AppVeyor)
The system maintains a persistent cache at `C:\cache` [appveyor.yml:125-131]() to avoid re-downloading dependencies. It manages specific versions of:
*   **CUDA/cuDNN**: Versions 10.1, 11.1, and 12.9 [appveyor.yml:76-96]().
*   **ONNX Runtime**: Version 1.22.1 (DirectML and GPU variants) [appveyor.yml:62-67]().
*   **Libraries**: mimalloc v1.8.7 [appveyor.yml:101-104](), Abseil [appveyor.yml:105-108](), and OpenBLAS [appveyor.yml:68-69]().

### Linux/macOS (CircleCI)
CircleCI uses Docker images for Linux builds (e.g., `nvidia/cuda:11.6.1-cudnn8-devel-ubuntu20.04`) [.circleci/config.yml:5](). For macOS, it installs tools like `ispc` and `meson` via `pip3` and `curl` [.circleci/config.yml:49-54]().

**Sources:** [appveyor.yml:56-131](), [.circleci/config.yml:8-19]()

## Build Process

### Windows MSVC Build
Windows builds utilize `msbuild` against the generated `.sln` file [scripts/appveyor_win_build.cmd:3](). Release builds for tagged versions often use Profile-Guided Optimization (PGO):
1.  **PGInstrument**: Build instrumented binary [scripts/appveyor_win_build.cmd:5]().
2.  **Profile**: Run `lc0 benchmark` to generate profile data [scripts/appveyor_win_build.cmd:18]().
3.  **PGOptimize**: Re-compile using the profile for performance [scripts/appveyor_win_build.cmd:21]().

### Linux and macOS Ninja Build
Linux and macOS builds use `meson` and `ninja` directly [.circleci/config.yml:33-41](). macOS builds are unique as they produce a universal binary by building for both `x86_64` and `arm64` and merging them with `lipo` [.circleci/config.yml:68-69]().

```mermaid
graph LR
    subgraph macOS_Build["macOS Universal Binary"]
        M_X86["Build x86_64<br/>(cross-files/x86_64-darwin)"]
        M_ARM["Build arm64<br/>(native/cross)"]
        Lipo["lipo -create"]
        Universal["lc0-macos_universal"]
    end
    M_X86 --> Lipo
    M_ARM --> Lipo
    Lipo --> Universal
```

**Sources:** [scripts/appveyor_win_build.cmd:1-21](), [.circleci/config.yml:58-69](), [cross-files/x86_64-darwin:1-28]()

## Testing Infrastructure

Tests are primarily executed for the `onnx` build on Windows [appveyor.yml:50]().
*   **Environment**: Requires Syzygy tablebases downloaded to `C:\cache\syzygy` [appveyor.yml:116-123]().
*   **Execution**: Uses `meson test` [appveyor.yml:191]().
*   **Reporting**: Test results in JUnit XML format are uploaded to the AppVeyor API [appveyor.yml:194-196]().

**Sources:** [appveyor.yml:188-197]()

## Packaging and Deployment

### Release Artifacts
The packaging process [scripts/appveyor_win_package.cmd:1-72]() bundles the executable with:
*   Neural network weights (`.pb.gz`) [appveyor.yml:51-54]().
*   Runtime DLLs (mimalloc, CUDA, OpenBLAS, etc.) [scripts/appveyor_win_build.cmd:8-17]().
*   Installation scripts like `install-trt.cmd` [dist/install-trt.cmd:1-100]() or `install-dml.cmd` [dist/install-dml.cmd:1-25]().

### Deployment Logic
Deployment to GitHub Releases is triggered by tags:
*   **AppVeyor**: Deploys `.zip` and `.apk` files using an encrypted auth token [appveyor.yml:178-187]().
*   **CircleCI**: Uses the GitHub CLI (`gh`) to upload the macOS universal binary [.circleci/config.yml:105-118]().

For details on Windows packaging, see [AppVeyor Windows CI/CD](#9.1).

**Sources:** [appveyor.yml:160-187](), [.circleci/config.yml:112-118](), [scripts/appveyor_win_package.cmd:1-72]()

## Android Deployment

Android builds generate `.so` libraries for `arm64-v8a` and `armeabi-v7a` [scripts/appveyor_android_package.cmd:6-7](). These are bundled into an APK using the `chessenginesupport-androidlib` wrapper [scripts/appveyor_android_package.cmd:1](). The process includes:
1.  Building `lc0` binaries for Android using cross-files [cross-files/aarch64-linux-android:1-25]().
2.  Stripping symbols [scripts/appveyor_android_build.cmd:3]().
3.  Assembling the APK via `gradlew assemble` [scripts/appveyor_android_package.cmd:16]().

**Sources:** [scripts/appveyor_android_package.cmd:1-18](), [cross-files/aarch64-linux-android:1-25]()

---

# Page: AppVeyor Windows CI/CD

# AppVeyor Windows CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [appveyor.yml](appveyor.yml)
- [dist/README-cuda.txt](dist/README-cuda.txt)
- [dist/README-onnx-dml.txt](dist/README-onnx-dml.txt)
- [dist/README-onnx-trt.txt](dist/README-onnx-trt.txt)
- [dist/install-cuda_12_9.cmd](dist/install-cuda_12_9.cmd)
- [dist/install-dml.cmd](dist/install-dml.cmd)
- [dist/install-trt.cmd](dist/install-trt.cmd)
- [scripts/appveyor_android_package.cmd](scripts/appveyor_android_package.cmd)
- [scripts/appveyor_win_build.cmd](scripts/appveyor_win_build.cmd)
- [scripts/appveyor_win_package.cmd](scripts/appveyor_win_package.cmd)
- [scripts/check_dx.bat](scripts/check_dx.bat)
- [scripts/check_opencl.bat](scripts/check_opencl.bat)

</details>



## Purpose and Scope

This page documents the AppVeyor continuous integration and deployment pipeline for building lc0 on Windows. AppVeyor handles compilation of multiple backend variants, Profile-Guided Optimization (PGO), dependency packaging, and creation of release artifacts distributed to end users.

For general build system architecture and Meson configuration, see [Build System Architecture](). For Linux/macOS CI pipelines, see GitHub Actions documentation.

## Build Pipeline Overview

```mermaid
flowchart TB
    subgraph "Source Input"
        Source["Source Code<br/>from Git"]
        Config["Environment Variables<br/>NAME, CUDA, CUDNN, ONNX, DX, OPENCL"]
    end
    
    subgraph "Build Phase"
        Meson["Meson Configure<br/>Backend Detection"]
        MSBuild1["MSBuild<br/>Initial Compilation"]
        PGOCheck{"PGO Enabled?<br/>Tag && !DX && !ONNX"}
        MSBuildPGI["MSBuild<br/>PGInstrument"]
        Benchmark["lc0 benchmark<br/>--num-positions=1"]
        MSBuildPGO["MSBuild<br/>PGOptimize"]
    end
    
    subgraph "Special ONNX Build"
        ONNXCheck{"NAME == onnx?"}
        TRTBuild["Build lc0-trt.exe<br/>TensorRT Backend"]
        Reconfigure["Reconfigure<br/>Remove CUDNN"]
        DMLBuild["Build lc0-dml.exe<br/>DirectML Backend"]
    end
    
    subgraph "Packaging Phase"
        CopyDLLs["Copy Backend DLLs<br/>CUDA, cuDNN, OpenBLAS, etc."]
        CreateZip["7z Archive Creation<br/>lc0-VERSION-windows-NAME.zip"]
        AddLicenses["Add License Files<br/>COPYING, CUDA.txt, etc."]
        AddScripts["Add Helper Scripts<br/>install.cmd, check_*.bat"]
    end
    
    subgraph "Artifacts"
        StandardZip["Standard Release<br/>lc0-VERSION-windows-NAME.zip"]
        NoDLLZip["No-DLL Variant<br/>*-nodll.zip"]
        TRTZip["TensorRT Package<br/>*-trt.zip"]
        DMLZip["DirectML Package<br/>*-dml.zip"]
    end
    
    Source --> Meson
    Config --> Meson
    Meson --> MSBuild1
    MSBuild1 --> PGOCheck
    
    PGOCheck -->|"No"| ONNXCheck
    PGOCheck -->|"Yes"| MSBuildPGI
    MSBuildPGI --> Benchmark
    Benchmark --> MSBuildPGO
    MSBuildPGO --> ONNXCheck
    
    ONNXCheck -->|"No"| CopyDLLs
    ONNXCheck -->|"Yes"| TRTBuild
    TRTBuild --> Reconfigure
    Reconfigure --> DMLBuild
    DMLBuild --> CopyDLLs
    
    CopyDLLs --> CreateZip
    CreateZip --> AddLicenses
    AddLicenses --> AddScripts
    
    AddScripts --> StandardZip
    AddScripts --> NoDLLZip
    AddScripts --> TRTZip
    AddScripts --> DMLZip
```

Sources: [scripts/appveyor_win_build.cmd:1-31](), [scripts/appveyor_win_package.cmd:1-72]()

## Build Variants and Environment Variables

AppVeyor builds multiple variants of lc0, each targeting different hardware backends. The build behavior is controlled by environment variables defined in the matrix:

| Variable | Values | Purpose |
|----------|--------|---------|
| `NAME` | `cpu-openblas`, `cpu-dnnl`, `onednn`, `gpu-nvidia-cuda11`, `gpu-nvidia-cuda12`, `onnx`, `gpu-dx12`, `android` | Identifies the build variant [appveyor.yml:7-17]() |
| `CUDA` | `true`/`false` | Includes CUDA runtime support [appveyor.yml:41-43]() |
| `CUDNN` | `true`/`false` | Includes cuDNN library support [appveyor.yml:40]() |
| `ONNX` | `true`/`false` | Builds ONNX Runtime backends [appveyor.yml:49]() |
| `DX` | `true`/`false` | Builds DirectX 12 backend [appveyor.yml:44]() |
| `OPENCL` | `true`/`false` | Builds OpenCL backend [appveyor.yml:45]() |
| `APPVEYOR_REPO_TAG` | `true`/`false` | Indicates if building from a Git tag [scripts/appveyor_win_build.cmd:2]() |
| `APPVEYOR_REPO_TAG_NAME` | version string | Git tag name for releases [scripts/appveyor_win_package.cmd:1]() |

Sources: [appveyor.yml:7-50](), [scripts/appveyor_win_build.cmd:1-31](), [scripts/appveyor_win_package.cmd:1-72]()

## Build Process

### Standard Build Path

The standard build process invokes MSBuild with whole program optimization enabled:

```mermaid
flowchart LR
    MesonSetup["Meson Setup<br/>C:\projects\lc0\build"]
    MSBuild["MSBuild lc0.sln<br/>/p:WholeProgramOptimization=true"]
    Output["lc0.exe<br/>in build directory"]
    
    MesonSetup --> MSBuild
    MSBuild --> Output
```

The build command at [scripts/appveyor_win_build.cmd:3]() compiles the solution with optimization enabled and uses the AppVeyor MSBuild logger for CI integration.

Sources: [scripts/appveyor_win_build.cmd:3]()

### Profile-Guided Optimization (PGO)

PGO is enabled for tagged releases of non-DirectX and non-ONNX builds:

```mermaid
sequenceDiagram
    participant Check as PGO Check
    participant MSBuildPGI as MSBuild PGInstrument
    participant CopyDLLs as Copy Runtime DLLs
    participant Benchmark as lc0 benchmark
    participant MSBuildPGO as MSBuild PGOptimize
    
    Check->>Check: APPVEYOR_REPO_TAG==true?
    Check->>Check: DX==false?
    Check->>Check: ONNX==false?
    Check->>MSBuildPGI: All checks pass
    
    Note over MSBuildPGI: /p:WholeProgramOptimization=PGInstrument
    MSBuildPGI->>CopyDLLs: Compile with instrumentation
    
    alt OPENCL==true
        CopyDLLs->>Benchmark: Copy OpenCL.dll
    end
    alt CUDA==true
        CopyDLLs->>Benchmark: Copy CUDA DLLs
    end
    alt CUDNN==true
        CopyDLLs->>Benchmark: Copy cudnn64_7.dll
    end
    
    Benchmark->>Benchmark: Run benchmark for profiling data
    Note over Benchmark: --num-positions=1<br/>--backend=trivial<br/>--movetime=10000
    
    Benchmark->>MSBuildPGO: Generate .pgd profile
    Note over MSBuildPGO: /p:WholeProgramOptimization=PGOptimize<br/>/p:DebugInformationFormat=ProgramDatabase
    MSBuildPGO->>MSBuildPGO: Optimized binary
```

The PGO check occurs at [scripts/appveyor_win_build.cmd:2](), instrumented build at [scripts/appveyor_win_build.cmd:5](), profiling run at [scripts/appveyor_win_build.cmd:18](), and optimized build at [scripts/appveyor_win_build.cmd:21]().

Sources: [scripts/appveyor_win_build.cmd:1-21]()

### ONNX Dual-Backend Build

The ONNX variant produces two executables in a single build:

1. **lc0-trt.exe**: ONNX with TensorRT execution provider (NVIDIA GPUs)
2. **lc0-dml.exe**: ONNX with DirectML execution provider (Windows GPUs)

```mermaid
flowchart TB
    InitialBuild["Initial Build<br/>cuDNN + TensorRT"]
    RenameToTRT["Rename lc0.exe<br/>→ lc0-trt.exe"]
    ReconfigMeson["Meson Reconfigure<br/>-Ddefault_backend=<br/>-Dcudnn_libdirs="]
    RegenerateSln["MSBuild /target:REGEN<br/>Regenerate Solution"]
    SecondBuild["Second Build<br/>DirectML Only"]
    RenameToDML["Rename lc0.exe<br/>→ lc0-dml.exe"]
    
    InitialBuild --> RenameToTRT
    RenameToTRT --> ReconfigMeson
    ReconfigMeson --> RegenerateSln
    RegenerateSln --> SecondBuild
    SecondBuild --> RenameToDML
```

This dual-build process is implemented at [scripts/appveyor_win_build.cmd:22-30]():
- Line 23: Rename first build to `lc0-trt.exe`
- Line 24: Reconfigure to remove cuDNN backend
- Line 26: Regenerate solution with new configuration
- Lines 27-28: Build second executable with or without PGO
- Line 29: Rename second build to `lc0-dml.exe`

Sources: [scripts/appveyor_win_build.cmd:22-30]()

## Packaging System

### Dependency Bundling Strategy

The packaging system bundles backend-specific runtime dependencies to create self-contained distributions:

```mermaid
graph TB
    subgraph "Core Components"
        LC0["lc0.exe<br/>Main Executable"]
        Mimalloc1["mimalloc-override.dll<br/>Memory Allocator"]
        Mimalloc2["mimalloc-redirect.dll<br/>Memory Redirector"]
        License["COPYING<br/>GPL License"]
        Network["Network Weights<br/>.pb.gz file"]
    end
    
    subgraph "CPU Backend Dependencies"
        OpenBLAS["libopenblas.dll<br/>Linear Algebra"]
        DNNL["dnnl.dll<br/>Intel oneDNN"]
        DNNLLicense["DNNL-LICENSE<br/>DNNL-THIRD-PARTY-PROGRAMS"]
    end
    
    subgraph "GPU Backend Dependencies"
        OpenCL["OpenCL.dll<br/>Generic GPU"]
        CheckOpenCL["check_opencl.bat<br/>Verification Script"]
        
        CUDA["cudart64_*.dll<br/>cublas64_*.dll<br/>cublasLt64_*.dll"]
        CUDALicense["CUDA.txt<br/>EULA License"]
        InstallCUDA["install.cmd<br/>CUDA Installer"]
        
        CuDNN["cudnn64_7.dll<br/>Deep Learning"]
        CuDNNLicense["CUDNN.txt<br/>SLA License"]
        
        DX12["Windows Native<br/>No DLL Needed"]
        CheckDX["check_dx.bat<br/>Verification Script"]
    end
    
    subgraph "ONNX Backend Dependencies"
        ONNXRuntime["onnxruntime.dll<br/>Core Runtime"]
        ONNXLicense["ONNX-LICENSE<br/>ONNX-ThirdPartyNotices.txt"]
        
        TRTProviders["onnxruntime_providers_shared.dll<br/>onnxruntime_providers_cuda.dll<br/>onnxruntime_providers_tensorrt.dll"]
        TRTDeps["cudart64_12.dll<br/>cublas64_12.dll<br/>cufft64_11.dll<br/>cudnn64_9.dll<br/>nvinfer_10.dll<br/>nvonnxparser_10.dll"]
        InstallTRT["install-trt.cmd<br/>TensorRT Installer"]
        ReadmeTRT["README.txt<br/>TRT Instructions"]
        
        DMLLib["DirectML.dll<br/>Windows ML"]
        InstallDML["install-dml.cmd<br/>DirectML Installer"]
        ReadmeDML["README.txt<br/>DML Instructions"]
    end
    
    LC0 -.->|"All Builds"| Mimalloc1
    LC0 -.->|"All Builds"| Mimalloc2
    LC0 -.->|"All Builds"| License
    LC0 -.->|"All Builds"| Network
    
    LC0 -.->|"NAME=cpu-openblas"| OpenBLAS
    LC0 -.->|"NAME=cpu-dnnl"| DNNL
    LC0 -.->|"NAME=cpu-dnnl"| DNNLLicense
    LC0 -.->|"NAME=onednn"| DNNL
    LC0 -.->|"NAME=onednn"| DNNLLicense
    
    LC0 -.->|"OPENCL=true"| OpenCL
    LC0 -.->|"OPENCL=true"| CheckOpenCL
    
    LC0 -.->|"CUDA=true"| CUDA
    LC0 -.->|"CUDA=true"| CUDALicense
    LC0 -.->|"CUDA=true"| InstallCUDA
    
    LC0 -.->|"CUDNN=true"| CuDNN
    LC0 -.->|"CUDNN=true"| CuDNNLicense
    
    LC0 -.->|"DX=true"| DX12
    LC0 -.->|"DX=true"| CheckDX
    
    LC0 -.->|"ONNX=true (DML)"| ONNXRuntime
    LC0 -.->|"ONNX=true (DML)"| ONNXLicense
    LC0 -.->|"ONNX=true (DML)"| DMLLib
    LC0 -.->|"ONNX=true (DML)"| InstallDML
    LC0 -.->|"ONNX=true (DML)"| ReadmeDML
    
    LC0 -.->|"ONNX=true (TRT)"| ONNXRuntime
    LC0 -.->|"ONNX=true (TRT)"| ONNXLicense
    LC0 -.->|"ONNX=true (TRT)"| TRTProviders
    LC0 -.->|"ONNX=true (TRT)"| TRTDeps
    LC0 -.->|"ONNX=true (TRT)"| InstallTRT
    LC0 -.->|"ONNX=true (TRT)"| ReadmeTRT
```

Sources: [scripts/appveyor_win_package.cmd:1-72]()

### Packaging Commands

The packaging script [scripts/appveyor_win_package.cmd]() uses 7-Zip to create release archives. Key packaging operations:

**Base Package Creation** ([scripts/appveyor_win_package.cmd:1]())
```
7z a lc0-%APPVEYOR_REPO_TAG_NAME%-windows-%NAME%.zip build\lc0.exe
```

**Core Dependencies** ([scripts/appveyor_win_package.cmd:4-12]())
- License files: `COPYING`, mimalloc licenses
- Mimalloc DLLs: `mimalloc-override.dll`, `mimalloc-redirect.dll`
- Neural network: Default weights file identified by `%NET%` [appveyor.yml:51]()

**Backend-Specific DLLs**:
- OpenBLAS: [scripts/appveyor_win_package.cmd:14]()
- DNNL/oneDNN: [scripts/appveyor_win_package.cmd:15-16]()
- OpenCL: [scripts/appveyor_win_package.cmd:17]()
- cuDNN CUDA 10: [scripts/appveyor_win_package.cmd:18-19]()
- CUDA 11: [scripts/appveyor_win_package.cmd:20]()
- CUDA 12: [scripts/appveyor_win_package.cmd:21-25]()

**ONNX Special Packaging** ([scripts/appveyor_win_package.cmd:38-61]())

For ONNX builds, two separate packages are created:
1. **DirectML Package** (lines 45-51): Contains `lc0-dml.exe` (renamed to `lc0.exe` in zip), DirectML installer, and specific README.
2. **TensorRT Package** (lines 52-60): Contains `lc0-trt.exe` (renamed to `lc0.exe` in zip), CUDA/TensorRT providers, and TensorRT installer.

Sources: [scripts/appveyor_win_package.cmd:1-72]()

## Dependency Installation Scripts

End users often need runtime libraries not present on their systems. The packaging includes automated installation scripts.

### CUDA 12.9 Installer

The [dist/install-cuda_12_9.cmd]() script automates CUDA runtime installation for non-ONNX CUDA builds:

```mermaid
sequenceDiagram
    participant User
    participant Script as install-cuda_12_9.cmd
    participant NVIDIA as NVIDIA CDN
    participant System as Local System
    
    User->>Script: Run install.cmd
    Script->>Script: Check tar.exe availability
    
    Script->>User: Display progress (1/4)
    Script->>NVIDIA: Download cuda_cudart ZIP
    Note over NVIDIA: cudart-12.9.37
    
    Script->>User: Display progress (2/4)
    Script->>Script: Extract cudart64_12.dll
    Script->>Script: Extract LICENSE → CUDA.txt
    
    Script->>User: Display progress (3/4)
    Script->>NVIDIA: Download libcublas ZIP
    Note over NVIDIA: libcublas-12.9.0.13
    
    Script->>User: Display progress (4/4)
    Script->>Script: Extract cublas64_12.dll
    Script->>Script: Extract cublasLt64_12.dll
    
    Script->>System: DLLs ready in current directory
    Script->>User: Installation successful
```

The script downloads from NVIDIA's redistribution CDN ([dist/install-cuda_12_9.cmd:11](), [dist/install-cuda_12_9.cmd:23]()):
- `cuda_cudart-windows-x86_64-12.9.37-archive.zip`
- `libcublas-windows-x86_64-12.9.0.13-archive.zip`

It uses Windows built-in `tar.exe` for extraction ([dist/install-cuda_12_9.cmd:15](), [dist/install-cuda_12_9.cmd:27-30]()).

Sources: [dist/install-cuda_12_9.cmd:1-43]()

### TensorRT Installer

The [dist/install-trt.cmd]() script is more comprehensive, installing CUDA, cuDNN, and TensorRT components required by the ONNX-TensorRT backend:

| Component | Files | Purpose |
|-----------|-------|---------|
| **CUDA Runtime** | `cudart64_12.dll`, `cublas64_12.dll`, `cublasLt64_12.dll`, `cufft64_11.dll` | CUDA execution environment [dist/install-trt.cmd:22,34,37,47]() |
| **cuDNN** | `cudnn64_9.dll`, `cudnn_graph64_9.dll` | Deep neural network primitives [dist/install-trt.cmd:59,62]() |
| **TensorRT** | `nvinfer_10.dll`, `nvinfer_builder_resource_10.dll`, `nvinfer_plugin_10.dll`, `nvonnxparser_10.dll` | ONNX model optimization and execution [dist/install-trt.cmd:76-85]() |

The script downloads approximately 3 GB of data, which it warns users about ([dist/install-trt.cmd:9-13]()):

```
This script will download and install the CUDA/cuDNN/tensorRT dlls...
If you are using a metered internet connection, be aware the download will be around 3 Gb.
```

Download URLs ([dist/install-trt.cmd:18](), [dist/install-trt.cmd:30](), [dist/install-trt.cmd:43](), [dist/install-trt.cmd:55](), [dist/install-trt.cmd:72]()):
- CUDA runtime: `cuda_cudart-windows-x86_64-12.9.79-archive.zip`
- cuBLAS: `libcublas-windows-x86_64-12.9.1.4-archive.zip`
- cuFFT: `libcufft-windows-x86_64-11.4.1.4-archive.zip`
- cuDNN: `cudnn-windows-x86_64-9.11.0.98_cuda12-archive.zip`
- TensorRT: `TensorRT-10.12.0.36.Windows.win10.cuda-12.9.zip`

Sources: [dist/install-trt.cmd:1-100](), [dist/README-onnx-trt.txt:1-89]()

### DirectML Installer

The [dist/install-dml.cmd]() script downloads the DirectML library from NuGet:

```
curl --ssl-no-revoke -o tmp_directml.zip https://globalcdn.nuget.org/packages/microsoft.ai.directml.1.15.4.nupkg
tar -xzOf tmp_directml.zip bin/x64-win/DirectML.dll >DirectML.dll
```

The NuGet package format (.nupkg) is a renamed ZIP file, which the script extracts using `tar` ([dist/install-dml.cmd:9-15]()).

Sources: [dist/install-dml.cmd:1-25](), [dist/README-onnx-dml.txt:1-39]()

## Android Packaging

AppVeyor also handles Android builds via a specialized script. It clones the `chessenginesupport-androidlib` repository and bundles the engine with weights:

1. **Weight Bundling** ([scripts/appveyor_android_package.cmd:5-7]()): Uses `perl` to create a binary tail with weight size and appends weights to the engine binary.
2. **APK Assembly** ([scripts/appveyor_android_package.cmd:16]()): Invokes `gradlew.bat assemble` to build the final APK.
3. **Resource Injection** ([scripts/appveyor_android_package.cmd:13-15]()): Uses `sed` to update version codes and network IDs in Android resource files.

Sources: [scripts/appveyor_android_package.cmd:1-18]()

## DLL Copying During Build

During the build phase, certain DLLs are copied into the build directory to enable execution for PGO or testing:

```mermaid
flowchart LR
    subgraph "Source Locations"
        OpenBLASCache["C:\cache\OpenBLAS\dist64\bin\"]
        DNNLCache["C:\cache\%DNNL_NAME%\bin\"]
        MimallocPath["%MIMALLOC_PATH%\out\msvc-x64\Release\"]
        OpenCLCache["C:\cache\opencl-nug.0.777.77\build\native\bin\"]
        CUDAPath["%CUDA_PATH%\bin\"]
        CuDNNPath["%CUDA_PATH%\cuda\bin\"]
    end
    
    subgraph "Build Directory"
        BuildDir["C:\projects\lc0\build\"]
    end
    
    OpenBLASCache -->|"cpu-openblas"| BuildDir
    DNNLCache -->|"cpu-dnnl, onednn"| BuildDir
    MimallocPath -->|"All builds"| BuildDir
    OpenCLCache -->|"PGO + OPENCL"| BuildDir
    CUDAPath -->|"PGO + CUDA"| BuildDir
    CuDNNPath -->|"PGO + CUDNN"| BuildDir
```

The build script copies runtime dependencies ([scripts/appveyor_win_build.cmd:8-17]()):
- Line 8: OpenBLAS for CPU builds.
- Lines 9-10: DNNL for Intel CPU builds.
- Lines 12-13: Mimalloc for all builds.
- Lines 15-17: Runtime DLLs (OpenCL, CUDA, cuDNN) for the PGO profiling run if PGO is enabled.

Sources: [scripts/appveyor_win_build.cmd:7-19]()

## Integration with Build System

The AppVeyor scripts interact with the Meson build system through specific configuration points:

**ONNX Reconfiguration** ([scripts/appveyor_win_build.cmd:24]()):
```
meson configure build -Ddefault_backend= -Dcudnn_libdirs= -Dgtest=%GTEST%
```
This removes the cuDNN backend for the second phase of the ONNX build, allowing the production of a DirectML-specific executable.

**Solution Regeneration** ([scripts/appveyor_win_build.cmd:26]()):
```
msbuild "C:\projects\lc0\build\lc0.sln" /target:REGEN
```
After Meson reconfiguration, the Visual Studio solution file must be regenerated to reflect the new configuration before the next MSBuild invocation.

Sources: [scripts/appveyor_win_build.cmd:24-26]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [changelog.txt](changelog.txt)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [scripts/bumpversion.py](scripts/bumpversion.py)
- [src/chess/board.cc](src/chess/board.cc)
- [src/chess/board.h](src/chess/board.h)
- [src/chess/board_test.cc](src/chess/board_test.cc)
- [src/chess/callbacks.h](src/chess/callbacks.h)
- [src/chess/position_test.cc](src/chess/position_test.cc)
- [src/chess/uciloop.cc](src/chess/uciloop.cc)
- [src/chess/uciloop.h](src/chess/uciloop.h)
- [src/engine.cc](src/engine.cc)
- [src/engine.h](src/engine.h)
- [src/neural/decoder.cc](src/neural/decoder.cc)
- [src/neural/onnx/adapters.cc](src/neural/onnx/adapters.cc)
- [src/neural/onnx/adapters.h](src/neural/onnx/adapters.h)
- [src/neural/onnx/builder.cc](src/neural/onnx/builder.cc)
- [src/neural/onnx/builder.h](src/neural/onnx/builder.h)
- [src/neural/onnx/converter.cc](src/neural/onnx/converter.cc)
- [src/neural/onnx/converter.h](src/neural/onnx/converter.h)
- [src/search/classic/node.cc](src/search/classic/node.cc)
- [src/search/classic/node.h](src/search/classic/node.h)
- [src/search/classic/search.cc](src/search/classic/search.cc)
- [src/search/classic/search.h](src/search/classic/search.h)
- [src/search/classic/stoppers/stoppers.cc](src/search/classic/stoppers/stoppers.cc)
- [src/search/dag_classic/search.cc](src/search/dag_classic/search.cc)
- [src/search/dag_classic/search.h](src/search/dag_classic/search.h)
- [src/selfplay/game.cc](src/selfplay/game.cc)
- [src/selfplay/game.h](src/selfplay/game.h)
- [src/selfplay/loop.cc](src/selfplay/loop.cc)
- [src/selfplay/loop.h](src/selfplay/loop.h)
- [src/selfplay/tournament.cc](src/selfplay/tournament.cc)
- [src/selfplay/tournament.h](src/selfplay/tournament.h)
- [src/trainingdata/reader.cc](src/trainingdata/reader.cc)
- [src/trainingdata/reader.h](src/trainingdata/reader.h)
- [src/trainingdata/trainingdata.cc](src/trainingdata/trainingdata.cc)
- [src/trainingdata/trainingdata.h](src/trainingdata/trainingdata.h)
- [src/trainingdata/trainingdata_v6.h](src/trainingdata/trainingdata_v6.h)
- [src/trainingdata/trainingdata_v7.h](src/trainingdata/trainingdata_v7.h)
- [src/version.cc](src/version.cc)
- [src/version.h](src/version.h)
- [src/version.inc](src/version.inc)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used within the Leela Chess Zero (Lc0) project. It is intended to help onboarding engineers navigate the intersection of Monte Carlo Tree Search (MCTS), neural network evaluation, and chess engine protocols.

## 1. Search & MCTS Terminology

Lc0 uses a variant of Monte Carlo Tree Search. Unlike traditional Alpha-Beta engines, it relies on probabilistic simulations and neural network evaluations.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Playout / Visit** | A single iteration of the MCTS algorithm, starting from the root and descending to a leaf for evaluation. | [src/search/classic/search.cc:180-200]() |
| **Q-Value** | The average value (win/loss/draw) of a node based on neural network evaluations and search results from its subtree. | [src/search/dag_classic/node.h:50-70]() |
| **U-Value** | The "Upper Confidence Bound" component, representing the exploration bonus based on the move's prior probability and visit count. | [src/search/classic/node.cc:110-130]() |
| **Policy (P)** | The neural network's suggested probability distribution over all legal moves in a given position. | [src/neural/decoder.cc:45-60]() |
| **Value (V)** | The neural network's evaluation of a position, typically a single scalar representing the expected game outcome. | [src/neural/decoder.cc:65-80]() |
| **WDL** | Win, Draw, Loss. Modern Lc0 networks often output a 3-element vector (WDL) instead of a single scalar value. | [src/chess/uciloop.cc:53-56]() |
| **Pondering** | Searching on the opponent's time based on the "ponder move" (the move Lc0 expects the opponent to play). | [src/engine.cc:91-145]() |

### Search Flow and Code Entities
The following diagram illustrates how the `Search` class interacts with the tree structure and backend during a search iteration.

**Search Iteration Logic**
```mermaid
graph TD
    subgraph "Search Control"
        A["Search::DoSearchIteration()"] --> B["Search::SelectLeaf()"]
        B --> C["classic::NodeTree"]
    end

    subgraph "Evaluation Pipeline"
        C --> D["Search::EvaluateNode()"]
        D --> E["Backend::Enqueue()"]
        E --> F["Neural Network Backend"]
        F --> G["Backend::FetchResults()"]
    end

    subgraph "Backpropagation"
        G --> H["Search::UpdateTree()"]
        H --> I["Node::UpdateQ()"]
    end
```
**Sources:** [src/search/classic/search.cc:35-100](), [src/search/classic/node.cc:40-80](), [src/neural/backend.cc:20-50]()

---

## 2. Neural Network & Backend Concepts

Lc0 supports multiple hardware backends for neural network inference.

*   **Backend**: An abstraction layer (`Backend` class) that implements neural network inference for specific hardware (CUDA, OpenCL, OneDNN, etc.).
    *   *Source*: [src/neural/backend.h:30-60]()
*   **LayerAdapter**: A utility used during network loading to transform raw weights from the protobuf format into a layout suitable for the specific backend.
    *   *Source*: [src/neural/onnx/adapters.h:30-50]()
*   **OnnxBuilder**: A system for converting Lc0's internal `.pb.gz` weights into the ONNX (Open Neural Network Exchange) format for use with TensorRT or other ONNX-compatible runtimes.
    *   *Source*: [src/neural/onnx/builder.cc:40-100]()
*   **MemCache**: A specialized cache that stores neural network evaluations to avoid redundant GPU/CPU inference for previously seen positions.
    *   *Source*: [src/neural/memcache.cc:20-60]()

### Backend Hierarchy
```mermaid
graph BT
    subgraph "Abstract Layer"
        Base["Backend (base class)"]
    end

    subgraph "Implementations"
        CUDA["CudaNetwork"] -- "inherits" --> Base
        Cudnn["CudnnNetwork"] -- "inherits" --> Base
        ONNX["OnnxNetwork"] -- "inherits" --> Base
        BLAS["BlasNetwork"] -- "inherits" --> Base
    end

    subgraph "Management"
        Factory["NetworkFactory"] -- "Creates" --> Base
    end
```
**Sources:** [src/neural/factory.cc:20-50](), [src/neural/backend.cc:10-40](), [meson_options.txt:80-140]()

---

## 3. Chess Representation & Protocol

*   **Bitboard**: A 64-bit integer (`uint64_t`) where each bit represents a square on the chessboard. Lc0 uses these for high-performance move generation and position analysis.
    *   *Source*: [src/chess/board.cc:53-100]()
*   **UCI (Universal Chess Interface)**: The standard communication protocol between the engine and a GUI.
    *   *Source*: [src/chess/uciloop.cc:67-83]()
*   **Syzygy Tablebases**: Pre-calculated endgame databases. Lc0 probes these at the root and during search to find perfect play in positions with few pieces.
    *   *Source*: [src/syzygy/syzygy.cc:30-100]()
*   **Chess960 (FRC)**: A chess variant where the starting position is randomized. Lc0 supports this via the `UCI_Chess960` option, which changes how castling moves are encoded.
    *   *Source*: [src/chess/uciloop.cc:48-52]()

---

## 4. Self-Play & Training Data

Lc0 generates its own training data through a self-play process.

*   **TrainingDataWriter**: A class responsible for serializing game positions, search statistics (visit distributions), and outcomes into the V6 or V7 training data format.
    *   *Source*: [src/trainingdata/writer.cc:30-70]()
*   **Adjudication**: The process of ending a self-play game early if the outcome is certain (e.g., win/loss via resignation or draw via the 50-move rule/repetition).
    *   *Source*: [src/selfplay/game.cc:148-155]()
*   **Rescorer**: A tool used to update the "result" field of historical training data based on more modern or stronger engine evaluations.
    *   *Source*: [changelog.txt:16-17]()

---

## 5. Build System & Versioning

*   **Meson**: The primary build system used by Lc0. Configuration is defined in `meson.build` and `meson_options.txt`.
    *   *Source*: [meson.build:17-40]()
*   **Build Identifier**: A string generated during compilation that includes the git commit hash (e.g., `git.1234abc`).
    *   *Source*: [meson.build:96-105]()
*   **vscrt**: A Meson option (`b_vscrt`) used on Windows to specify which Visual C++ Runtime library to link against (static vs. dynamic).
    *   *Source*: [meson.build:108-113]()

**Sources:**
- Search/MCTS: [src/search/classic/search.cc:180-200](), [src/search/dag_classic/node.h:50-70](), [src/search/classic/node.cc:110-130](), [src/neural/decoder.cc:45-80](), [src/engine.cc:91-145]()
- Backends: [src/neural/backend.h:30-60](), [src/neural/onnx/adapters.h:30-50](), [src/neural/onnx/builder.cc:40-100](), [src/neural/memcache.cc:20-60](), [src/neural/factory.cc:20-50](), [meson_options.txt:80-140]()
- Chess: [src/chess/board.cc:53-100](), [src/chess/uciloop.cc:48-83](), [src/syzygy/syzygy.cc:30-100]()
- Self-Play: [src/trainingdata/writer.cc:30-70](), [src/selfplay/game.cc:148-155](), [changelog.txt:16-17]()
- Build: [meson.build:17-105]()