<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/remill · page 7 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [cmake/ccache.cmake](cmake/ccache.cmake)
- [cmake/remillConfig.cmake.in](cmake/remillConfig.cmake.in)
- [scripts/build-preset.sh](scripts/build-preset.sh)
- [scripts/build.sh](scripts/build.sh)
- [scripts/docker-lifter-entrypoint.sh](scripts/docker-lifter-entrypoint.sh)

</details>



Remill's build system is based on CMake and manages the compilation of architecture-specific semantics into LLVM bitcode, dependency resolution through vcpkg, and the creation of the main `remill` library. The system supports cross-platform builds on Linux, macOS, and experimentally on Windows.

This page provides an overview of the build system architecture. For detailed information on specific components, see:
- [CMake Configuration](#7.1) - Details on `CMakeLists.txt` structure and build targets
- [Dependency Management](#7.2) - How vcpkg and cxx-common packages are integrated
- [Bitcode Compilation](#7.3) - The `BCCompiler.cmake` system for compiling semantics
- [Docker and CI/CD](#7.4) - Containerized builds and continuous integration

## Overview

The build system orchestrates several key processes:

1. **Dependency Resolution**: Downloads pre-built libraries (LLVM, XED, gflags, glog, Sleigh) via vcpkg
2. **CMake Configuration**: Sets up compiler flags, finds packages, and defines build targets
3. **Bitcode Compilation**: Compiles instruction semantics (`.cpp` files) into LLVM bitcode (`.bc` files)
4. **Library Building**: Creates the `remill` library and associated tools
5. **Testing**: Builds and runs test executables that validate lifted semantics
6. **Installation**: Installs headers, libraries, semantics bitcode, and tools

### Build System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        BuildSh["scripts/build.sh"]
        PresetSh["scripts/build-preset.sh"]
        DockerFile["Dockerfile"]
        DirectCMake["cmake command"]
    end

    subgraph "Dependency Management"
        CxxCommon["cxx-common GitHub Releases"]
        VcpkgToolchain["CMAKE_TOOLCHAIN_FILE<br/>vcpkg.cmake"]
        LibraryVersion["LIBRARY_VERSION<br/>(OS + LLVM + Arch)"]
    end

    subgraph "CMake Configuration (CMakeLists.txt)"
        Settings["cmake/settings.cmake<br/>cmake/options.cmake"]
        FindPackages["find_package(LLVM)<br/>find_package(XED)<br/>find_package(glog, gflags)<br/>find_package(sleigh)"]
        RemillSettings["remill_settings<br/>INTERFACE target"]
    end

    subgraph "Build Targets"
        RemillArch["remill_arch<br/>(lib/Arch)"]
        RemillBC["remill_bc<br/>(lib/BC)"]
        RemillOS["remill_os<br/>(lib/OS)"]
        RemillVersion["remill_version<br/>(lib/Version)"]
        RemillTarget["remill<br/>INTERFACE target"]
        Semantics["Architecture Semantics<br/>(.bc files)"]
    end

    subgraph "Build Outputs"
        BCFiles["REMILL_BUILD_SEMANTICS_DIR_*<br/>*.bc files"]
        Headers["include/remill/"]
        RemillLib["remill library"]
        RemillLift["remill-lift tool"]
        Tests["lift-*-tests<br/>run-*-tests"]
    end

    BuildSh --> LibraryVersion
    PresetSh --> VcpkgToolchain
    DockerFile --> BuildSh
    DirectCMake --> VcpkgToolchain
    
    LibraryVersion --> CxxCommon
    CxxCommon --> VcpkgToolchain
    
    VcpkgToolchain --> Settings
    Settings --> FindPackages
    FindPackages --> RemillSettings
    
    RemillSettings --> RemillArch
    RemillSettings --> RemillBC
    RemillSettings --> RemillOS
    RemillSettings --> RemillVersion
    
    RemillArch --> Semantics
    RemillBC --> RemillTarget
    RemillOS --> RemillTarget
    RemillVersion --> RemillTarget
    RemillArch --> RemillTarget
    
    Semantics --> BCFiles
    RemillTarget --> RemillLib
    RemillTarget --> RemillLift
    RemillTarget --> Tests
    RemillLib --> Headers
```

The central file is `CMakeLists.txt`, which:
- Includes configuration from `cmake/settings.cmake` and `cmake/options.cmake`
- Uses `cmake/BCCompiler.cmake` to compile semantics to bitcode
- Creates the `remill_settings` INTERFACE target with common compile flags
- Builds architecture-specific subdirectories (`lib/Arch/X86`, `lib/Arch/AArch64`, etc.)
- Creates the final `remill` INTERFACE target that links all components

Sources: [CMakeLists.txt:15-26](), [CMakeLists.txt:139-213](), [CMakeLists.txt:252-272]()

## Build Entry Points

Remill provides multiple ways to initiate a build, each suited to different use cases.

### scripts/build.sh

The `scripts/build.sh` script is the primary user-friendly entry point. It automates platform detection, dependency downloading, and CMake invocation.

**Key Functions:**

| Function | Purpose | Lines |
|----------|---------|-------|
| `GetOSVersion()` | Detects OS (Ubuntu, macOS, etc.) and sets `OS_VERSION` | [scripts/build.sh:120-150]() |
| `GetArchVersion()` | Detects architecture (amd64, arm64) and sets `ARCH_VERSION` | [scripts/build.sh:62-86]() |
| `DownloadLibraries()` | Computes `LIBRARY_VERSION` and downloads cxx-common package | [scripts/build.sh:154-221]() |
| `Configure()` | Runs `cmake` with appropriate toolchain file | [scripts/build.sh:224-240]() |
| `Build()` | Runs `cmake --build` | [scripts/build.sh:243-257]() |
| `Package()` | Creates installable packages using `cpack` | [scripts/build.sh:273-301]() |

**Command-Line Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--prefix` | `CMAKE_INSTALL_PREFIX` | `/usr/local` |
| `--llvm-version` | LLVM version (15, 16, 17) | 17 |
| `--build-dir` | Build directory | `./remill-build` |
| `--debug` | Sets `CMAKE_BUILD_TYPE=Debug` | Off |
| `--disable-package` | Skips package creation | Off |
| `--install` | Runs install target only | Off |
| `--extra-cmake-args` | Additional CMake flags | None |

**Build Process Flow:**

```mermaid
flowchart TD
    Main["main()"]
    ParseArgs["Parse Arguments<br/>(--prefix, --llvm-version, etc.)"]
    GetOS["GetOSVersion()<br/>Sets OS_VERSION"]
    GetArch["GetArchVersion()<br/>Sets ARCH_VERSION"]
    ComputeLib["Compute LIBRARY_VERSION<br/>vcpkg_{OS}_{LLVM}_{ARCH}"]
    Download["DownloadVcpkgLibraries()<br/>curl from cxx-common<br/>GitHub releases"]
    Configure["Configure()<br/>cmake -DCMAKE_TOOLCHAIN_FILE=<br/>vcpkg.cmake"]
    Build["Build()<br/>cmake --build ."]
    InstallQ{"INSTALL_ONLY?"}
    Install["Install()<br/>cmake --build .<br/>--target install"]
    Package["Package()<br/>cpack -D REMILL_DATA_PATH"]
    
    Main --> ParseArgs
    ParseArgs --> GetOS
    GetOS --> GetArch
    GetArch --> ComputeLib
    ComputeLib --> Download
    Download --> Configure
    Configure --> Build
    Build --> InstallQ
    InstallQ -->|Yes| Install
    InstallQ -->|No| Package
```

Sources: [scripts/build.sh:344-463](), [scripts/build.sh:154-221](), [scripts/build.sh:224-257]()

### scripts/build-preset.sh

The `scripts/build-preset.sh` script uses CMake presets defined in `CMakePresets.json`. It requires the `CMAKE_TOOLCHAIN_FILE` and `INSTALL_DIR` environment variables to be set.

**Usage:**
```bash
export CMAKE_TOOLCHAIN_FILE=/path/to/vcpkg/scripts/buildsystems/vcpkg.cmake
export INSTALL_DIR=/path/to/install
./scripts/build-preset.sh release
```

The script:
1. Detects architecture (x64 or arm64) via `set_arch()`
2. Detects OS (linux or osx) via `set_os()`
3. Sets `VCPKG_TARGET_TRIPLET` (e.g., `x64-linux-rel`)
4. Runs `cmake --preset vcpkg-${ARCH}-${BUILD_TYPE}`
5. Runs `cmake --build --preset ${ARCH}-${BUILD_TYPE}`
6. Runs `cmake --build --target install`

Sources: [scripts/build-preset.sh:1-160](), [CMakePresets.json:1-131]()

### Direct CMake Invocation

Advanced users can invoke CMake directly for full control:

```bash
cmake -G Ninja \
  -DCMAKE_TOOLCHAIN_FILE=/path/to/vcpkg.cmake \
  -DVCPKG_TARGET_TRIPLET=x64-linux-rel \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/usr/local \
  /path/to/remill

cmake --build . --parallel
cmake --build . --target install
```

Sources: [README.md:84-134]()

## Key Build Targets and Outputs

The CMakeLists.txt defines several important targets and builds multiple types of outputs.

### Primary CMake Targets

| Target | Type | Purpose | Defined |
|--------|------|---------|---------|
| `remill_settings` | INTERFACE | Provides common compile flags and include directories | [CMakeLists.txt:139-223]() |
| `remill_arch` | Library | Architecture-specific code (decoders, semantics) | [CMakeLists.txt:252]() |
| `remill_bc` | Library | Bitcode lifting utilities | [CMakeLists.txt:253]() |
| `remill_os` | Library | OS-specific abstractions | [CMakeLists.txt:254]() |
| `remill_version` | Library | Version information | [CMakeLists.txt:255]() |
| `remill` | INTERFACE | Main library combining all components | [CMakeLists.txt:257-272]() |
| `semantics` | Custom | Meta-target for building all architecture semantics | [CMakeLists.txt:286]() |
| `ext_clang` | Install | Installs renamed clang as `remill-clang-${LLVM_VERSION}` | [CMakeLists.txt:280]() |
| `ext_llvmlink` | Install | Installs renamed llvm-link as `remill-llvm-link-${LLVM_VERSION}` | [CMakeLists.txt:282]() |

**Target Dependency Graph:**

```mermaid
graph TB
    RemillSettings["remill_settings<br/>INTERFACE target"]
    
    RemillArch["remill_arch<br/>lib/Arch"]
    RemillBC["remill_bc<br/>lib/BC"]
    RemillOS["remill_os<br/>lib/OS"]
    RemillVersion["remill_version<br/>lib/Version"]
    
    Remill["remill<br/>INTERFACE target"]
    
    LLVM["LLVM libraries<br/>(llvm_libs)"]
    XED["XED::XED"]
    Glog["glog::glog"]
    Gflags["gflags::gflags"]
    Sleigh["sleigh::sla<br/>sleigh::decomp<br/>sleigh::support"]
    
    RemillSettings --> LLVM
    RemillSettings --> XED
    RemillSettings --> Glog
    RemillSettings --> Gflags
    RemillSettings --> Sleigh
    
    RemillArch --> RemillSettings
    RemillBC --> RemillSettings
    RemillOS --> RemillSettings
    RemillVersion --> RemillSettings
    
    Remill --> LLVM
    Remill --> XED
    Remill --> Glog
    Remill --> Gflags
    Remill --> Sleigh
    Remill --> RemillArch
    Remill --> RemillBC
    Remill --> RemillOS
    Remill --> RemillVersion
```

Sources: [CMakeLists.txt:139-272]()

### Build Output Directories

The build system generates several types of outputs in specific directories:

| Output Type | Directory Variable | Example Path |
|-------------|-------------------|--------------|
| X86 Semantics | `REMILL_BUILD_SEMANTICS_DIR_X86` | `build/lib/Arch/X86/Runtime/*.bc` |
| AArch32 Semantics | `REMILL_BUILD_SEMANTICS_DIR_AARCH32` | `build/lib/Arch/AArch32/Runtime/*.bc` |
| AArch64 Semantics | `REMILL_BUILD_SEMANTICS_DIR_AARCH64` | `build/lib/Arch/AArch64/Runtime/*.bc` |
| SPARC32 Semantics | `REMILL_BUILD_SEMANTICS_DIR_SPARC32` | `build/lib/Arch/SPARC32/Runtime/*.bc` |
| SPARC64 Semantics | `REMILL_BUILD_SEMANTICS_DIR_SPARC64` | `build/lib/Arch/SPARC64/Runtime/*.bc` |
| PPC Semantics | `REMILL_BUILD_SEMANTICS_DIR_PPC64_32ADDR` | `build/lib/Arch/PPC/Runtime/*.bc` |
| Install Semantics | `REMILL_INSTALL_SEMANTICS_DIR` | `${PREFIX}/share/remill/${LLVM_VERSION}/semantics/*.bc` |

These directory variables are defined as CMake cache variables and compiled into the remill library, allowing runtime code to locate the semantics bitcode files.

Sources: [CMakeLists.txt:72-78](), [CMakeLists.txt:215-223]()

### Installation Layout

When installed, Remill's files are organized as follows:

```
${CMAKE_INSTALL_PREFIX}/
├── bin/
│   ├── remill-lift-${LLVM_VERSION}
│   ├── remill-clang-${LLVM_VERSION}
│   └── remill-llvm-link-${LLVM_VERSION}
├── include/
│   └── remill/
│       ├── Arch/
│       ├── BC/
│       ├── OS/
│       └── Version/
├── lib/
│   └── cmake/
│       └── remill/
│           ├── remillConfig.cmake
│           └── remillTargets.cmake
└── share/
    └── remill/
        └── ${LLVM_VERSION}/
            └── semantics/
                ├── aarch32.bc
                ├── aarch64.bc
                ├── x86.bc
                ├── x86_avx.bc
                ├── x86_avx512.bc
                ├── sparc32.bc
                ├── sparc64.bc
                └── ppc.bc
```

Sources: [CMakeLists.txt:294-318](), [cmake/remillConfig.cmake.in:1-31]()

## CMake Configuration Details

The CMake configuration is split across several files for organization.

### Compiler and Linker Settings

The `remill_settings` INTERFACE target defines all common compile flags:

**Platform-Specific Flags:**

| Platform | Key Flags | Lines |
|----------|-----------|-------|
| Windows (MSVC) | `/MD`, `/EHsc`, `/wd*` (disable warnings) | [CMakeLists.txt:149-169]() |
| Unix (GCC/Clang) | `-Wall -Wextra`, `-fno-omit-frame-pointer`, `-fvisibility-inlines-hidden` | [CMakeLists.txt:173-185]() |
| Clang-specific | `-Wgnu-*`, `-fno-aligned-allocation` | [CMakeLists.txt:188-194]() |

**Build Type Definitions:**

| Build Type | Flags | Symbols |
|------------|-------|---------|
| Debug | `-g3` | `DEBUG` defined |
| Release/RelWithDebInfo | (optimized) | `NDEBUG` defined |

Sources: [CMakeLists.txt:139-213]()

### Include Directories and Definitions

The `remill_settings` target provides include directories and preprocessor definitions:

```cmake
target_include_directories(remill_settings INTERFACE
  $<BUILD_INTERFACE:${REMILL_INCLUDE_DIR}>        # include/
  $<INSTALL_INTERFACE:include>                    # installed include/
  $<BUILD_INTERFACE:${LLVM_INCLUDE_DIR}>          # LLVM headers
)

target_compile_definitions(remill_settings INTERFACE
  "REMILL_INSTALL_SEMANTICS_DIR=\"${REMILL_INSTALL_SEMANTICS_DIR}\""
  "REMILL_BUILD_SEMANTICS_DIR_X86=\"${REMILL_BUILD_SEMANTICS_DIR_X86}\""
  "REMILL_BUILD_SEMANTICS_DIR_AARCH32=\"${REMILL_BUILD_SEMANTICS_DIR_AARCH32}\""
  "REMILL_BUILD_SEMANTICS_DIR_AARCH64=\"${REMILL_BUILD_SEMANTICS_DIR_AARCH64}\""
  "REMILL_BUILD_SEMANTICS_DIR_SPARC32=\"${REMILL_BUILD_SEMANTICS_DIR_SPARC32}\""
  "REMILL_BUILD_SEMANTICS_DIR_SPARC64=\"${REMILL_BUILD_SEMANTICS_DIR_SPARC64}\""
  "REMILL_BUILD_SEMANTICS_DIR_PPC64_32ADDR=\"${REMILL_BUILD_SEMANTICS_DIR_PPC64_32ADDR}\""
)
```

These definitions allow C++ code to locate semantics bitcode files at runtime using `REMILL_BUILD_SEMANTICS_DIR_*` during development and `REMILL_INSTALL_SEMANTICS_DIR` after installation.

Sources: [CMakeLists.txt:143-147](), [CMakeLists.txt:215-223]()

### External Dependencies

The CMakeLists.txt uses `find_package()` to locate required dependencies:

```cmake
find_package(LLVM CONFIG REQUIRED)          # Line 38
find_package(XED CONFIG REQUIRED)           # Line 84
find_package(glog CONFIG REQUIRED)          # Line 87
find_package(gflags CONFIG REQUIRED)        # Line 91
```

For LLVM, the build system determines which libraries to link:

```cmake
if(LLVM_LINK_LLVM_DYLIB)
  set(llvm_libs LLVM)  # Link against single shared library
else()
  llvm_map_components_to_libnames(llvm_libs
    support core irreader bitreader bitwriter
    passes asmprinter
    aarch64info aarch64desc aarch64codegen aarch64asmparser
    armcodegen armasmparser
    interpreter mcjit nvptxdesc
    x86info x86codegen x86asmparser
    sparccodegen sparcasmparser webassemblydesc)
endif()
```

Sources: [CMakeLists.txt:38-92]()

### Sleigh Integration

Remill uses the Sleigh decompiler from Ghidra for additional architecture support (PowerPC). The build system:

1. Fetches Sleigh via `FetchContent` from GitHub
2. Applies patches from `patches/sleigh/*.patch`
3. Compiles a custom PowerPC `.sla` specification file
4. Links against `sleigh::sla`, `sleigh::decomp`, and `sleigh::support`

```cmake
FetchContent_Declare(sleigh
  GIT_REPOSITORY https://github.com/lifting-bits/sleigh.git
  GIT_TAG 7c6b742
)
FetchContent_MakeAvailable(sleigh)

sleigh_compile(
  TARGET ppc_e200_spec
  COMPILER "${sleigh_compiler}"
  SLASPEC "${ghidrasource_SOURCE_DIR}/Ghidra/Processors/PowerPC/data/languages/ppc_32_e200_be.slaspec"
  OUT_FILE "${sleigh_BINARY_DIR}/specfiles/.../ppc_32_e200_be.sla"
)
```

Sources: [CMakeLists.txt:94-240]()

### Platform Support

| Platform | OS Version | LLVM Version | Toolchain |
|----------|------------|--------------|-----------|
| Ubuntu | 22.04 | 15, 16, 17 | GCC, Clang |
| macOS | 12+ (Monterey, Ventura) | 15, 16, 17 | AppleClang |
| Windows | 10+ | 17 | clang-cl (experimental) |

**Architecture Support:**

| Architecture | Support | Notes |
|--------------|---------|-------|
| x86_64 (amd64) | Full | Primary development platform |
| arm64 (aarch64) | Full | Tested in CI |
| i386 (x86 32-bit) | Partial | For SPARC32 runtime compilation only |

Sources: [scripts/build.sh:36-60](), [scripts/build.sh:156-190](), [README.md:48-50]()

## Docker Build System

The Dockerfile provides a multi-stage build for containerized Remill deployments.

### Docker Build Stages

```mermaid
graph LR
    Base["base stage<br/>ubuntu:{UBUNTU_VERSION}"]
    Deps["deps stage<br/>cxx-common/vcpkg-builder"]
    Build["build stage<br/>Compile Remill"]
    Install["install stage<br/>Minimal runtime image"]
    
    Base --> Deps
    Deps --> Build
    Build --> Install
```

**Stage Breakdown:**

| Stage | Base Image | Purpose | Key Actions |
|-------|------------|---------|-------------|
| `base` | `ubuntu:${UBUNTU_VERSION}` | Runtime dependencies | Minimal Ubuntu base |
| `deps` | `ghcr.io/lifting-bits/cxx-common/vcpkg-builder-ubuntu-v2` | Build dependencies | Includes compilers, CMake, vcpkg |
| `build` | `deps` | Compilation | Runs `./scripts/build.sh`, builds tests, installs to `/opt/trailofbits` |
| `install` | `base` | Final image | Copies from `build` stage, sets up entrypoint |

Sources: [Dockerfile:10-47]()

### Docker Build Arguments

| Argument | Default | Purpose |
|----------|---------|---------|
| `LLVM_VERSION` | 17 | LLVM version to build against |
| `UBUNTU_VERSION` | 22.04 | Ubuntu base version |
| `DISTRO_BASE` | `ubuntu${UBUNTU_VERSION}` | Distribution identifier |
| `BUILD_BASE` | `ubuntu:${UBUNTU_VERSION}` | Base image for compilation |
| `LIBRARIES` | `/opt/trailofbits` | Installation prefix |

**Build Command:**
```bash
docker build . -t remill \
  --build-arg UBUNTU_VERSION=22.04 \
  --build-arg LLVM_VERSION=17
```

Sources: [Dockerfile:1-8]()

### Docker Entrypoint

The installed image uses `scripts/docker-lifter-entrypoint.sh` as its entrypoint, which:
1. Reads the `LLVM_VERSION` environment variable
2. Maps it to the appropriate `remill-lift-${VERSION}` binary
3. Passes all arguments to the lifter tool

**Usage Example:**
```bash
docker run --rm remill \
  --arch amd64 \
  --ir_out /dev/stdout \
  --bytes c704ba01000000
```

Sources: [Dockerfile:49-56](), [scripts/docker-lifter-entrypoint.sh:1-17]()

### Docker Build Process

The `build` stage executes:

```bash
./scripts/build.sh \
    --llvm-version ${LLVM_VERSION} \
    --prefix /opt/trailofbits \
    --extra-cmake-args "-DCMAKE_BUILD_TYPE=Release" \
    --disable-package
```

Then runs tests (on x86_64 only) and installs:

```bash
cd remill-build
cmake --build . --target test_dependencies
CTEST_OUTPUT_ON_FAILURE=1 cmake --build . --target test
cmake --build . --target install
```

Sources: [Dockerfile:34-46]()

## Continuous Integration

Remill uses GitHub Actions for continuous integration, testing the build on various platforms and configurations.

### CI Workflow

The CI workflow:
1. Builds Remill on Linux (Ubuntu 22.04) with multiple compilers
2. Builds Remill on macOS
3. Runs the test suite
4. Creates and publishes Docker images
5. Creates release packages when tags are pushed

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        A["Git Push/PR"]
        B1["Linux Build Job"]
        B2["macOS Build Job"]
        B3["Docker Build Job"]
        C["Release Packages Job"]
    end
    
    subgraph "Linux Build Steps"
        D1["Build with build.sh"]
        D2["Build with build-preset.sh"]
        D3["Run Tests"]
        D4["Create Packages"]
    end
    
    subgraph "macOS Build Steps"
        E1["Build with build.sh"]
        E2["Build with build-preset.sh"]
        E3["Run Tests"]
        E4["Create Packages"]
    end
    
    subgraph "Release Step"
        F["Create GitHub Release"]
    end
    
    A --> B1
    A --> B2
    A --> B3
    B1 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    B2 --> E1
    E1 --> E2
    E2 --> E3
    E3 --> E4
    B1 --> C
    B2 --> C
    C --> F
```

The CI workflow tests Remill with multiple compilers (GCC and Clang) and LLVM versions to ensure broad compatibility.

Sources: [.github/workflows/ci.yml:1-257]()

## Build Customization

### CMake Settings

The core CMake settings are defined in `cmake/settings.cmake`, which sets up:

1. Default build type (Release or RelWithDebInfo)
2. Default install prefix
3. C++ standard (C++20)
4. Platform-specific configurations

To customize the build beyond what the `build.sh` script offers, you can:

1. Use the `--extra-cmake-args` option with `build.sh`
2. Invoke CMake directly with your desired options
3. Create a custom build script using the Remill CMake files

Sources: [cmake/settings.cmake:1-54]()

### Compiler Acceleration with ccache

Remill's build system automatically integrates with ccache when available, speeding up repeated builds by caching compiled objects:

```mermaid
flowchart LR
    A["Source Files"] --> B{"ccache<br>Available?"}
    B -->|Yes| C["ccache"]
    B -->|No| D["Direct Compilation"]
    C --> E["Compiler"]
    D --> E
    E --> F["Object Files"]
```

ccache integration is particularly useful for CI environments and development workflows where the same code is compiled multiple times.

Sources: [cmake/ccache.cmake:1-29]()

## Building from Scratch

While most users should use the `build.sh` script or Docker-based build, it's also possible to build Remill directly using CMake:

```bash
mkdir build
cd build
cmake  \
  -DCMAKE_INSTALL_PREFIX="<install_path>" \
  -DCMAKE_TOOLCHAIN_FILE="<cxx-common>/vcpkg/scripts/buildsystems/vcpkg.cmake"  \
  -G Ninja  \
  ..
cmake --build .
cmake --build . --target install
```

This approach gives more control over the build process but requires manually setting up dependencies.

Sources: [README.md:152-166]()

## Common Build Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Missing `bits/c++config.h` | Missing 32-bit development libraries | Install `libc6-dev:i386 libstdc++-XX-dev:i386 g++-multilib` |
| ARM64 build errors | Missing armhf libraries | Install required ARM32 development libraries |
| SPARC32 build issues | Architecture compatibility | Disable with `-DREMILL_BUILD_SPARC32_RUNTIME=False` |

Sources: [README.md:170-190]()

---

