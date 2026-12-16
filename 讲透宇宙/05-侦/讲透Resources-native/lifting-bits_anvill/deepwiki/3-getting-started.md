<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/anvill · page 3 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/options.cmake](cmake/options.cmake)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)

</details>



This page provides practical instructions for installing and running Anvill for the first time. It covers the prerequisites, an overview of installation methods, and a basic workflow to perform your first decompilation. For detailed build instructions, see [Building from Source](#3.1). For Docker usage, see [Using Docker Images](#3.2). For package installation, see [Installation and Distribution](#3.3).

## Purpose and Scope

Anvill is a specification-based binary decompiler that lifts machine code to LLVM IR. To use Anvill, you need to:

1. Install the system (either by building from source, using Docker, or installing pre-built packages)
2. Generate a specification from a binary using a reverse engineering platform (Binary Ninja or Ghidra)
3. Run the decompiler to produce LLVM IR from the specification

This page focuses on installation and the end-to-end workflow. For details on the specification generation process, see [Specification Generation](#4.1). For information on the Python frontend and platform integrations, see [Python Frontend](#5).

Sources: [README.md:1-132]()

## Prerequisites

Before installing Anvill, ensure the following dependencies are available:

| Dependency | Version | Purpose |
|-----------|---------|---------|
| Git | Latest | Source code management and submodules |
| CMake | 3.19+ | Build system configuration |
| Python | 3.8+ | Specification generation frontend |
| LLVM | 14 or 15 | IR generation and optimization |
| Clang | 12.0+ | C++ compiler |
| Remill | Latest | Instruction semantics library |
| Ninja | Latest | Build execution |

Additional dependencies are provided by the [cxx-common](https://github.com/lifting-bits/cxx-common) repository, which includes pre-built packages of XED, gflags, glog, Z3, doctest, and other libraries for supported platforms.

### Supported Platforms

- **Linux**: Ubuntu 20.04 (primary support)
- **macOS**: macOS 11 Big Sur (tested with Xcode 13.0)
- **Architectures**: x86_64 (amd64), ARM64 (aarch64)

Sources: [README.md:31-43](), [CMakeLists.txt:9-34](), [.github/workflows/build.yml:50-58]()

## Installation Methods

```mermaid
graph TB
    USER[User]
    
    subgraph "Installation Options"
        SOURCE["Build from Source<br/>(Section 3.1)"]
        DOCKER["Use Docker Images<br/>(Section 3.2)"]
        PACKAGES["Install Packages<br/>(Section 3.3)"]
    end
    
    subgraph "Source Build Path"
        CLONE["git clone<br/>git submodule update"]
        DEPS["Download cxx-common<br/>vcpkg packages"]
        BUILD_REMILL["cmake + ninja<br/>build remill"]
        BUILD_ANVILL["cmake + ninja<br/>build anvill"]
        INSTALL["make install or<br/>cpack packaging"]
    end
    
    subgraph "Docker Path"
        PULL["docker pull OR<br/>docker build"]
        RUN["docker run with<br/>volume mounts"]
    end
    
    subgraph "Package Path"
        DOWNLOAD["Download .deb/.rpm/.tar.gz<br/>from GitHub Releases"]
        PKG_INSTALL["dpkg -i / rpm -i / tar xzf"]
    end
    
    subgraph "Result"
        BINARY["anvill-decompile-spec<br/>command available"]
        PYTHON["Python modules<br/>in site-packages"]
    end
    
    USER --> SOURCE
    USER --> DOCKER
    USER --> PACKAGES
    
    SOURCE --> CLONE
    CLONE --> DEPS
    DEPS --> BUILD_REMILL
    BUILD_REMILL --> BUILD_ANVILL
    BUILD_ANVILL --> INSTALL
    
    DOCKER --> PULL
    PULL --> RUN
    
    PACKAGES --> DOWNLOAD
    DOWNLOAD --> PKG_INSTALL
    
    INSTALL --> BINARY
    INSTALL --> PYTHON
    RUN --> BINARY
    PKG_INSTALL --> BINARY
    PKG_INSTALL --> PYTHON
```

**Diagram: Installation Pathways**

Anvill offers three primary installation methods:

### 1. Building from Source

Recommended for development or when targeting unsupported platforms. Requires manual dependency management and compilation. See [Building from Source](#3.1) for complete instructions.

**Key files**: [scripts/build.sh:1-472](), [scripts/build-preset.sh:1-160](), [CMakeLists.txt:1-75]()

### 2. Using Docker Images

Recommended for quick evaluation or containerized deployments. Pre-built Docker images include all dependencies and are available for multiple LLVM versions.

**Key files**: [Dockerfile:1-137]()

### 3. Installing Packages

Recommended for production use on supported platforms. Pre-compiled packages (.deb, .rpm, .tar.gz) are available from GitHub Releases and include both native binaries and Python modules.

**Key files**: [.github/workflows/build.yml:338-402]()

Sources: [README.md:44-116](), [Dockerfile:1-137](), [.github/workflows/build.yml:27-667]()

## Quick Start: Local Build

This section provides a minimal example for building and installing Anvill on Ubuntu 20.04.

### Step 1: Install System Dependencies

```bash
# Update package lists
sudo apt-get update

# Install baseline dependencies
sudo apt-get install -y \
    git \
    python3.8 \
    python3-pip \
    python3.8-venv \
    wget \
    curl \
    build-essential \
    cmake \
    ninja-build \
    ccache \
    lsb-release \
    zlib1g-dev
```

Sources: [README.md:47-73](), [.github/workflows/build.yml:118-128]()

### Step 2: Clone Repository and Submodules

```bash
# Clone Anvill
git clone https://github.com/lifting-bits/anvill.git
cd anvill

# Initialize submodules (includes Remill and lifting-tools-ci)
git submodule update --init --recursive
```

The repository includes two submodules defined in [.gitmodules:1-8]():
- `remill` - Instruction semantics library
- `libraries/lifting-tools-ci` - CI testing infrastructure

Sources: [README.md:78-82](), [.gitmodules:1-8](), [.github/workflows/build.yml:130-136]()

### Step 3: Build Using Presets

The recommended build method uses CMake presets, which require setting environment variables:

```bash
# Set required environment variables
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/opt/anvill
export VCPKG_TARGET_TRIPLET=x64-linux-rel

# Build using preset script (builds Remill, then Anvill)
./scripts/build-preset.sh debug

# Or for release build
./scripts/build-preset.sh release
```

The preset system uses configuration defined in [CMakePresets.json:1-135](), which provides named configurations for different architectures (x64, arm64) and build types (debug, release).

Sources: [scripts/build-preset.sh:1-160](), [CMakePresets.json:8-94](), [.github/workflows/build.yml:262-327]()

### Step 4: Alternative - Manual Build

For more control, you can manually configure and build:

```bash
# Download cxx-common dependencies
# (This step is automated by scripts/build.sh)
LLVM_VERSION=15
CXX_COMMON_VERSION=0.2.16
wget https://github.com/lifting-bits/cxx-common/releases/download/v${CXX_COMMON_VERSION}/vcpkg_ubuntu-20.04_llvm-${LLVM_VERSION}_amd64.tar.xz
tar xf vcpkg_ubuntu-20.04_llvm-${LLVM_VERSION}_amd64.tar.xz

# Build Remill first
mkdir remill-build && cd remill-build
cmake ../remill \
    -G Ninja \
    -DCMAKE_TOOLCHAIN_FILE=$(pwd)/../vcpkg_ubuntu-20.04_llvm-15_amd64/scripts/buildsystems/vcpkg.cmake \
    -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
    -DCMAKE_INSTALL_PREFIX=/usr/local
cmake --build . --target install
cd ..

# Build Anvill
mkdir anvill-build && cd anvill-build
cmake .. \
    -G Ninja \
    -DCMAKE_TOOLCHAIN_FILE=$(pwd)/../vcpkg_ubuntu-20.04_llvm-15_amd64/scripts/buildsystems/vcpkg.cmake \
    -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
    -Dremill_DIR=/usr/local/lib/cmake/remill \
    -DANVILL_ENABLE_TESTS=true \
    -DANVILL_ENABLE_INSTALL=true \
    -DCMAKE_INSTALL_PREFIX=/usr/local
cmake --build . --target install
```

Sources: [scripts/build.sh:105-254](), [.github/workflows/build.yml:221-316]()

## Quick Start: Docker

For the fastest setup, use the pre-built Docker images:

```bash
# Build the Docker image (or pull from registry)
docker build . \
    -t anvill-llvm15-ubuntu20.04-amd64 \
    -f Dockerfile \
    --target=dist \
    --build-arg UBUNTU_VERSION=20.04 \
    --build-arg ARCH=amd64 \
    --build-arg LLVM_VERSION=15

# Run Anvill in a container
docker run -it \
    -v /path/to/specifications:/anvill/local \
    anvill-llvm15-ubuntu20.04-amd64 \
    --spec /anvill/local/program.json \
    --bc_out /anvill/local/program.bc
```

The Dockerfile defines multiple stages and targets:

```mermaid
graph LR
    BASE["base stage<br/>FROM ubuntu:20.04<br/>runtime deps"]
    DEPS["deps stage<br/>FROM cxx-common-vcpkg-builder<br/>build deps + vcpkg"]
    BUILD["build stage<br/>COPY source<br/>cmake + build"]
    DIST["dist target<br/>final image<br/>ENTRYPOINT anvill-decompile-spec"]
    BINJA["binja target<br/>dist + Binary Ninja<br/>spec-entrypoint.sh"]
    
    BASE --> DEPS
    DEPS --> BUILD
    BUILD --> DIST
    DIST --> BINJA
```

**Diagram: Docker Build Stages**

Sources: [Dockerfile:1-137](), [README.md:104-116](), [.github/workflows/build.yml:736-754]()

## CMake Build Options

The build system provides several configuration options via [cmake/options.cmake:1-29]():

| Option | Default | Description |
|--------|---------|-------------|
| `ANVILL_ENABLE_INSTALL` | ON | Enable install targets for native and Python components |
| `ANVILL_ENABLE_PYTHON3_LIBS` | ON | Build Python 3 libraries |
| `ANVILL_INSTALL_PYTHON3_LIBS` | OFF | Install Python libs to local machine at build time |
| `ANVILL_ENABLE_TESTS` | ON | Build and enable unit tests |
| `ANVILL_ENABLE_SANITIZERS` | OFF | Enable sanitizers (may not work with vcpkg) |
| `CMAKE_BUILD_TYPE` | RelWithDebInfo | Build configuration (Debug/Release/RelWithDebInfo) |

Example usage:

```bash
cmake .. \
    -DANVILL_ENABLE_TESTS=true \
    -DCMAKE_BUILD_TYPE=Debug \
    -DANVILL_ENABLE_SANITIZERS=true
```

Sources: [cmake/options.cmake:1-29](), [CMakeLists.txt:62-74]()

## Running Tests

After building with `ANVILL_ENABLE_TESTS=true`, run the test suite:

```bash
# From the build directory
cd anvill-build
ctest -V

# Or with CTest output on failure
CTEST_OUTPUT_ON_FAILURE=1 ctest -V
```

The test suite includes:
- Unit tests using doctest framework ([CMakeLists.txt:29]())
- Integration tests in `tests/` directory
- Roundtrip tests with AnghaBench-1K and AMP Challenge Binaries (when available)

Sources: [CMakeLists.txt:62-74](), [README.md:99-102](), [.github/workflows/build.yml:328-336]()

## First Decompilation Example

```mermaid
graph LR
    BINARY["Binary Executable<br/>example.elf"]
    GHIDRA["Ghidra + irene3 plugin<br/>OR<br/>Binary Ninja"]
    SPEC["Specification JSON<br/>example.json"]
    ANVILL["anvill-decompile-spec"]
    BC["LLVM Bitcode<br/>example.bc"]
    LL["LLVM IR<br/>example.ll"]
    
    BINARY --> GHIDRA
    GHIDRA --> SPEC
    SPEC --> ANVILL
    ANVILL --> BC
    ANVILL --> LL
```

**Diagram: End-to-End Decompilation Workflow**

### Generate Specification (Using Ghidra)

```bash
# Assuming Ghidra is installed and irene3 plugin is configured
# Use Ghidra to analyze binary and export specification
ghidra-headless /path/to/project ProjectName \
    -import /path/to/binary \
    -postScript ExportAnvillSpec.java output_spec.json
```

Note: The main branch requires Ghidra with the irene3 plugin for specification generation. For Binary Ninja support, see the `binja-final-version` tag.

Sources: [README.md:18-21](), [.github/workflows/build.yml:157-182]()

### Decompile the Specification

```bash
# Basic usage
anvill-decompile-spec \
    --spec output_spec.json \
    --bc_out lifted.bc \
    --ir_out lifted.ll

# With additional options
anvill-decompile-spec \
    --spec output_spec.json \
    --bc_out lifted.bc \
    --ir_out lifted.ll \
    --entry_point main \
    --add_reg_tracer
```

The `anvill-decompile-spec` binary is the main command-line tool, defined as the Docker entrypoint in [Dockerfile:119]() and built from sources in `bin/` directory.

For complete command-line reference, see [Command-Line Tools](#9.1).

Sources: [Dockerfile:119](), [README.md:1-11]()

## Verification

After installation, verify that Anvill is working:

```bash
# Check that the binary is in PATH
which anvill-decompile-spec

# Verify version and build info
anvill-decompile-spec --version

# Check Python module installation
python3 -c "import anvill; print(anvill.__file__)"

# Run a simple test (if built with tests enabled)
cd anvill-build && ctest -R simple
```

Sources: [.github/workflows/build.yml:362-365](), [Dockerfile:108-110]()

## Troubleshooting Common Issues

### CMake Cannot Find Remill

Ensure the `remill_DIR` variable points to the correct installation:

```bash
cmake .. -Dremill_DIR=/usr/local/lib/cmake/remill
```

Sources: [README.md:97](), [CMakeLists.txt:34]()

### VCPKG Dependency Issues

The build system relies heavily on vcpkg packages from cxx-common. Ensure:
1. The correct cxx-common version is downloaded for your platform
2. `CMAKE_TOOLCHAIN_FILE` points to the vcpkg toolchain
3. `VCPKG_TARGET_TRIPLET` matches your platform (e.g., `x64-linux-rel`)

Sources: [scripts/build.sh:106-227](), [Dockerfile:43-48]()

### Python Module Import Errors

If the Python module is not found, ensure it was installed:

```bash
# Install Python components manually
cd anvill-build
cmake --build . --target install

# Or set PYTHONPATH
export PYTHONPATH=/usr/local/lib/python3.8/site-packages:$PYTHONPATH
```

Sources: [cmake/options.cmake:20-22]()

## Next Steps

After successfully installing Anvill:

1. **Learn the specification format**: See [Specification Format](#4.2) to understand the JSON schema
2. **Explore platform integrations**: See [Binary Ninja Integration](#5.5) or [IDA Pro Integration](#5.6)
3. **Understand the decompilation pipeline**: See [Decompilation Pipeline](#4) for the complete workflow
4. **Configure optimization**: See [Optimization Pipeline](#4.4) for customization options
5. **Develop custom passes**: See [Custom LLVM Passes](#7.2) for advanced usage

For help and support, visit the #binary-lifting channel on the [Empire Hacking Slack](https://slack.empirehacking.nyc/).

Sources: [README.md:23-25]()

---

