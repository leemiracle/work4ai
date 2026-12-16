<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 2 Build System and Configuration · fetched 2026-11-17 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [README.md](README.md)
- [apps/CMakeLists.txt](apps/CMakeLists.txt)
- [apps/cuda_mat_mul/CMakeLists.txt](apps/cuda_mat_mul/CMakeLists.txt)
- [apps/hannk/cmake/superbuild/CMakeLists.txt](apps/hannk/cmake/superbuild/CMakeLists.txt)
- [cmake/BundleStatic.cmake](cmake/BundleStatic.cmake)
- [cmake/FindNodeJS.cmake](cmake/FindNodeJS.cmake)
- [cmake/FindV8.cmake](cmake/FindV8.cmake)
- [cmake/HalideGeneratorHelpers.cmake](cmake/HalideGeneratorHelpers.cmake)
- [cmake/HalideTargetHelpers.cmake](cmake/HalideTargetHelpers.cmake)
- [packaging/CMakeLists.txt](packaging/CMakeLists.txt)
- [python_bindings/src/halide/halide_/PyEnums.cpp](python_bindings/src/halide/halide_/PyEnums.cpp)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/CodeGen_WebAssembly.cpp](src/CodeGen_WebAssembly.cpp)
- [src/LLVM_Runtime_Linker.cpp](src/LLVM_Runtime_Linker.cpp)
- [src/Lower.cpp](src/Lower.cpp)
- [src/Target.cpp](src/Target.cpp)
- [src/Target.h](src/Target.h)
- [src/WasmExecutor.cpp](src/WasmExecutor.cpp)
- [src/autoschedulers/CMakeLists.txt](src/autoschedulers/CMakeLists.txt)
- [src/runtime/CMakeLists.txt](src/runtime/CMakeLists.txt)
- [src/runtime/HalideRuntime.h](src/runtime/HalideRuntime.h)
- [src/runtime/wasm_math.ll](src/runtime/wasm_math.ll)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/generator/CMakeLists.txt](test/generator/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tutorial/CMakeLists.txt](tutorial/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes Halide's build infrastructure, covering how the compiler library, runtime modules, and supporting tools are compiled and configured for different target platforms. It explains the target architecture system, runtime module compilation process, and the various build options available. For information about using Halide's CMake helpers to build user code with generators, see [CMake Build System](#2.1). For details about runtime execution, see [Runtime System](#7).

---

## Build System Overview

Halide supports two build systems: a legacy Makefile-based system and a modern CMake-based system. The CMake system is the recommended and actively maintained approach.

### Makefile Build System (Legacy)

The Makefile-based system provides rules for building `libHalide.a` (static library) and `libHalide.$(SHARED_EXT)` (shared library), along with internal tests. Key characteristics:

- Directly invokes compiler and LLVM tools
- Requires manual LLVM configuration via `llvm-config`
- Supports cross-compilation through target flags
- Used primarily for backward compatibility

```mermaid
graph TD
    MAKEFILE["Makefile"]
    LLVMCFG["llvm-config"]
    OBJECTS["Object Files<br/>(BUILD_DIR/*.o)"]
    INITMOD["Initial Modules<br/>(Runtime Components)"]
    LIBSTATIC["libHalide.a"]
    LIBSHARED["libHalide.so/dylib"]
    
    MAKEFILE --> |"queries LLVM paths"| LLVMCFG
    MAKEFILE --> |"compiles sources"| OBJECTS
    MAKEFILE --> |"compiles runtime"| INITMOD
    OBJECTS --> LIBSTATIC
    INITMOD --> LIBSTATIC
    OBJECTS --> LIBSHARED
    INITMOD --> LIBSHARED
    LLVMCFG --> |"provides flags"| OBJECTS
```

**Sources:** [Makefile:1-1200]()

### CMake Build System (Current)

The CMake system provides a modern, cross-platform build configuration with better integration into larger projects:

- Automatic dependency management through `find_package()`
- Support for both standalone and embedded builds
- Generator helpers for AOT compilation workflows
- Package configuration for downstream projects

```mermaid
graph TD
    CMAKE["CMakeLists.txt"]
    SRCCMAKE["src/CMakeLists.txt"]
    RTCMAKE["src/runtime/CMakeLists.txt"]
    HALIDE["Halide library target"]
    INITMOD["Halide::initmod"]
    RUNTIME["Halide::Runtime"]
    TOOLS["Halide tools"]
    
    CMAKE --> |"adds subdirectory"| SRCCMAKE
    SRCCMAKE --> |"defines target"| HALIDE
    SRCCMAKE --> |"adds subdirectory"| RTCMAKE
    RTCMAKE --> |"builds runtime modules"| INITMOD
    INITMOD --> |"links into"| HALIDE
    RUNTIME --> |"interface dependency"| HALIDE
    CMAKE --> |"adds subdirectory"| TOOLS
```

**Sources:** [CMakeLists.txt:1-284](), [src/CMakeLists.txt:1-703]()

---

## Target Architecture System

Halide uses a `Target` structure to describe the compilation target, including OS, architecture, bit-width, processor tuning, and feature flags. This system allows cross-compilation and fine-grained control over code generation.

### Target Structure

The `Target` class encapsulates platform information:

```mermaid
graph LR
    TARGET["Target"]
    OS["OS<br/>Linux, Windows, OSX,<br/>Android, iOS, etc."]
    ARCH["Arch<br/>X86, ARM, Hexagon,<br/>PowerPC, WebAssembly, RISCV"]
    BITS["bits<br/>32 or 64"]
    VBITS["vector_bits<br/>SIMD width override"]
    PROC["Processor<br/>ProcessorGeneric,<br/>K8, ZnVer4, etc."]
    FEATURES["Feature flags<br/>SSE41, AVX512, CUDA,<br/>OpenCL, Metal, etc."]
    
    TARGET --> OS
    TARGET --> ARCH
    TARGET --> BITS
    TARGET --> VBITS
    TARGET --> PROC
    TARGET --> FEATURES
```

**Target Triple Format:** `os-arch-bits-features`, e.g., `linux-x86-64-avx2-cuda`

**Sources:** [src/Target.h:18-227](), [src/Target.cpp:1-1200]()

### Host Target Detection

The `get_host_target()` function automatically detects the build machine's capabilities:

```mermaid
graph TD
    START["get_host_target()"]
    CACHED["Static cached Target"]
    CALCULATE["calculate_host_target()"]
    DETECT_OS["Detect OS<br/>__linux__, _WIN32, __APPLE__"]
    DETECT_ARCH["Detect Architecture<br/>__x86_64__, __arm__, __aarch64__"]
    CPUID["CPU Feature Detection<br/>cpuid, getauxval, sysctl"]
    TARGET["Target object"]
    
    START --> CACHED
    CACHED --> |"first call"| CALCULATE
    CALCULATE --> DETECT_OS
    CALCULATE --> DETECT_ARCH
    CALCULATE --> CPUID
    CPUID --> |"SSE41, AVX2, AVX512, etc."| TARGET
    DETECT_OS --> TARGET
    DETECT_ARCH --> TARGET
```

**Key Detection Functions:**
- **x86/x64:** Uses `cpuid` instruction to query CPU features ([src/Target.cpp:70-84]())
- **ARM/AArch64:** Uses `getauxval(AT_HWCAP)` on Linux, `sysctl` on macOS ([src/Target.cpp:260-310]())
- **PowerPC:** Uses `getauxval()` or `elf_aux_info()` ([src/Target.cpp:318-327]())

**Sources:** [src/Target.cpp:220-528]()

### Feature Flags

Feature flags control optional code generation capabilities. They are defined in the `Target::Feature` enum and map directly to `halide_target_feature_*` constants:

| Category | Examples | Purpose |
|----------|----------|---------|
| **SIMD Extensions** | `SSE41`, `AVX`, `AVX2`, `AVX512`, `NEON`, `SVE`, `HVX` | Enable vector instructions |
| **GPU APIs** | `CUDA`, `OpenCL`, `Metal`, `Vulkan`, `D3D12Compute`, `WebGPU` | Enable device offload |
| **Debug/Profile** | `Debug`, `Profile`, `TraceLoads`, `TraceStores` | Instrumentation |
| **ABI/Safety** | `NoAsserts`, `NoRuntime`, `UserContext`, `MSAN`, `ASAN` | Runtime behavior |

**Sources:** [src/Target.h:84-188]()

---

## Runtime Module Compilation

Halide's runtime is compiled into the compiler as embedded bitcode and binary data. This allows the compiler to link the appropriate runtime components into generated code without external dependencies.

### Runtime Components

The runtime consists of two types of modules:

1. **C++ Runtime Modules** (`.cpp` files): Platform-specific implementations compiled to bitcode
2. **LLVM Bitcode Modules** (`.ll` files): Hand-written LLVM IR for performance-critical functions

```mermaid
graph TD
    RTCPP["Runtime C++ Sources<br/>src/runtime/*.cpp"]
    RTLL["Runtime LLVM Sources<br/>src/runtime/*.ll"]
    CLANG["Clang Compiler"]
    LLVMAS["llvm-as"]
    BC32["Bitcode 32-bit<br/>debug & release"]
    BC64["Bitcode 64-bit<br/>debug & release"]
    BCLL["LLVM Bitcode"]
    BINARY2CPP["binary2cpp tool"]
    INITMOD["initmod_*.cpp<br/>C++ byte arrays"]
    HALIDELIB["libHalide"]
    
    RTCPP --> |"compile with specific flags"| CLANG
    CLANG --> BC32
    CLANG --> BC64
    RTLL --> LLVMAS
    LLVMAS --> BCLL
    BC32 --> BINARY2CPP
    BC64 --> BINARY2CPP
    BCLL --> BINARY2CPP
    BINARY2CPP --> |"generates"| INITMOD
    INITMOD --> |"links into"| HALIDELIB
```

**Sources:** [src/runtime/CMakeLists.txt:1-400](), [Makefile:949-1150]()

### Compilation Process

**Step 1: Compile Runtime C++ to Bitcode**

Runtime C++ files are compiled with special flags for multiple configurations:

- **Target Triples:** Generic 32-bit (`i386-unknown-unknown`) and 64-bit (`x86_64-unknown-unknown`)
- **Build Types:** Debug (with assertions) and Release (optimized)
- **Special Flags:** `-ffreestanding`, `-fno-exceptions`, `-fno-rtti`, `-fno-threadsafe-statics`

Example from CMake:
```
RUNTIME_CXX_FLAGS = -O3 -std=c++17 -ffreestanding -fno-blocks 
                    -fno-exceptions -fno-unwind-tables -fno-vectorize
                    -fno-threadsafe-statics -fno-rtti
```

**Step 2: Convert to C++ Arrays with binary2cpp**

The `binary2cpp` tool converts binary bitcode files into C++ source files with byte arrays:

```cpp
// Generated by binary2cpp
extern "C" unsigned char halide_internal_initmod_module_name[];
extern "C" int halide_internal_initmod_module_name_length;
```

This allows embedding runtime bitcode directly in the compiler executable.

**Sources:** [tools/CMakeLists.txt:8-9](), [src/runtime/CMakeLists.txt:137-203]()

### Runtime Linking via LLVM_Runtime_Linker

The `LLVM_Runtime_Linker` system provides access to embedded runtime modules during code generation. It uses preprocessor macros to declare module accessors:

```mermaid
graph LR
    CODEGEN["CodeGen_LLVM"]
    LINKER["get_initmod_*()"]
    INITMOD["Embedded Bitcode<br/>halide_internal_initmod_*"]
    PARSEBC["parse_bitcode_file()"]
    MODULE["llvm::Module"]
    
    CODEGEN --> |"requests module"| LINKER
    LINKER --> |"accesses"| INITMOD
    INITMOD --> PARSEBC
    PARSEBC --> MODULE
    MODULE --> |"linked into"| CODEGEN
```

**Key Macros:**
- `DECLARE_INITMOD(mod)`: Declares external symbols for a runtime module
- `DECLARE_CPP_INITMOD(mod)`: Creates getter function for 32/64-bit, debug/release variants
- `DECLARE_LL_INITMOD(mod)`: Creates getter for LLVM bitcode modules

Example module list:
- **Universal CPP:** `alignment_32`, `alignment_64`, `allocation_cache`, `cache`, `cuda`, `device_interface`, `errors`, `opencl`, `metal`, `vulkan`, `posix_threads`, `windows_threads`, etc.
- **Universal LL:** `posix_math`, `win32_math`, `ptx_dev`, `x86`, `arm`, `aarch64`, `hvx_128`, etc.

**Sources:** [src/LLVM_Runtime_Linker.cpp:13-700]()

### Platform-Specific Runtime Modules

Some runtime modules are conditionally compiled based on target architecture:

| Architecture | Modules | Purpose |
|--------------|---------|---------|
| **x86/x64** | `x86`, `x86_sse41`, `x86_avx`, `x86_avx2`, `x86_avx512`, `x86_amx` | Vector intrinsics |
| **ARM** | `arm`, `arm_no_neon`, `arm_cpu_features` | ARM-specific code |
| **AArch64** | `aarch64`, `aarch64_cpu_features` | 64-bit ARM |
| **Hexagon** | `hvx_128`, `hexagon_host`, `hexagon_dma`, `qurt_*` | DSP support |
| **PowerPC** | `powerpc`, `powerpc_cpu_features` | PowerPC support |
| **RISC-V** | `riscv_cpu_features` | RISC-V detection |
| **WebAssembly** | `wasm_math`, `wasm_cpu_features` | WebAssembly runtime |

**Sources:** [src/LLVM_Runtime_Linker.cpp:217-273](), [src/runtime/CMakeLists.txt:8-127]()

---

## Build Configuration Options

CMake provides numerous options to customize the Halide build. These are categorized into feature flags, backend selection, and tooling options.

### Core Build Options

```mermaid
graph TD
    BUILD["Build Configuration"]
    
    SHARED["BUILD_SHARED_LIBS<br/>Default: ON"]
    BUNDLE["Halide_BUNDLE_STATIC<br/>Bundle static deps"]
    
    RTTI["Halide_ENABLE_RTTI<br/>Default: ON"]
    EXCEPT["Halide_ENABLE_EXCEPTIONS<br/>Default: ON"]
    
    AUTOSCHED["WITH_AUTOSCHEDULERS<br/>Build schedulers"]
    TESTS["WITH_TESTS<br/>Build test suite"]
    TUTORIALS["WITH_TUTORIALS<br/>Build tutorials"]
    PYTHON["WITH_PYTHON_BINDINGS<br/>Python module"]
    SERIAL["WITH_SERIALIZATION<br/>Serialization support"]
    
    BUILD --> SHARED
    BUILD --> BUNDLE
    BUILD --> RTTI
    BUILD --> EXCEPT
    BUILD --> AUTOSCHED
    BUILD --> TESTS
    BUILD --> TUTORIALS
    BUILD --> PYTHON
    BUILD --> SERIAL
```

**Key Options:**
- `BUILD_SHARED_LIBS`: Build Halide as shared library (default: `ON`)
- `Halide_ENABLE_RTTI`: Enable C++ RTTI (required for Python bindings)
- `Halide_ENABLE_EXCEPTIONS`: Enable C++ exceptions
- `Halide_BUNDLE_STATIC`: Bundle LLVM and other static dependencies into `libHalide.a`
- `WITH_SERIALIZATION`: Include experimental serialization code (requires flatbuffers)

**Sources:** [CMakeLists.txt:56-253](), [src/CMakeLists.txt:12-695]()

### LLVM Backend Selection

Halide automatically detects which LLVM backends are available and enables corresponding target support:

```mermaid
graph LR
    FINDLLVM["find_package(Halide_LLVM)"]
    COMPONENTS["LLVM_COMPONENTS"]
    
    X86["X86"]
    ARM["ARM"]
    AARCH64["AArch64"]
    HEXAGON["Hexagon"]
    NVPTX["NVPTX"]
    WASM["WebAssembly"]
    RISCV["RISCV"]
    POWERPC["PowerPC"]
    
    DEFINES["Compile Definitions"]
    
    FINDLLVM --> COMPONENTS
    COMPONENTS --> X86
    COMPONENTS --> ARM
    COMPONENTS --> AARCH64
    COMPONENTS --> HEXAGON
    COMPONENTS --> NVPTX
    COMPONENTS --> WASM
    COMPONENTS --> RISCV
    COMPONENTS --> POWERPC
    
    X86 --> |"WITH_X86"| DEFINES
    ARM --> |"WITH_ARM"| DEFINES
    AARCH64 --> |"WITH_AARCH64"| DEFINES
    HEXAGON --> |"WITH_HEXAGON"| DEFINES
    NVPTX --> |"WITH_NVPTX"| DEFINES
    WASM --> |"WITH_WEBASSEMBLY"| DEFINES
```

The Makefile equivalents:
```makefile
WITH_X86 ?= $(findstring x86, $(LLVM_COMPONENTS))
WITH_ARM ?= $(findstring arm, $(LLVM_COMPONENTS))
WITH_HEXAGON ?= $(findstring hexagon, $(LLVM_COMPONENTS))
```

**Sources:** [CMakeLists.txt:207-209](), [Makefile:122-138](), [src/CMakeLists.txt:498-507]()

### GPU Backend Configuration

GPU backends (OpenCL, Metal, Vulkan, etc.) are always available in Halide, but require runtime libraries:

```mermaid
graph TD
    GPU["GPU Backend Configuration"]
    
    OPENCL["WITH_OPENCL<br/>OpenCL support"]
    METAL["WITH_METAL<br/>Metal support"]
    VULKAN["WITH_VULKAN<br/>Vulkan/SPIRV support"]
    D3D12["WITH_D3D12<br/>D3D12 Compute"]
    WEBGPU["WITH_WEBGPU<br/>WebGPU support"]
    SPIRV["WITH_SPIRV<br/>SPIRV codegen"]
    
    SPIRVHDR["SPIRV-Headers<br/>dependency"]
    VULKANHDR["VulkanHeaders<br/>dependency"]
    
    GPU --> OPENCL
    GPU --> METAL
    GPU --> VULKAN
    GPU --> D3D12
    GPU --> WEBGPU
    GPU --> SPIRV
    
    SPIRV --> SPIRVHDR
    VULKAN --> VULKANHDR
```

Unlike CPU backends, GPU support is not conditional on LLVM components. Instead:
- Compile-time definitions are always set (`WITH_OPENCL`, `WITH_METAL`, etc.)
- Runtime libraries are loaded dynamically or linked by user code
- Header-only dependencies (SPIRV-Headers, VulkanHeaders) are fetched if needed

**Sources:** [src/CMakeLists.txt:509-524](), [Makefile:130-184]()

### WebAssembly Executor Backend

For testing WebAssembly output, Halide can use either WABT or V8:

```mermaid
graph LR
    WASM["Halide_WASM_BACKEND"]
    
    WABT["wabt<br/>WebAssembly Binary Toolkit"]
    V8["V8<br/>JavaScript Engine"]
    OFF["OFF<br/>No Wasm testing"]
    
    WASM --> WABT
    WASM --> V8
    WASM --> OFF
    
    WABT --> WABTLIB["wabt::wabt library"]
    V8 --> V8LIB["V8::V8 library"]
```

Configuration: `set(Halide_WASM_BACKEND "wabt" CACHE STRING "...")`

**Sources:** [src/CMakeLists.txt:591-627](), [src/WasmExecutor.cpp:1-1800]()

---

## Build Process Flow Diagrams

### Library Build Process

```mermaid
graph TD
    SOURCES["Halide C++ Sources<br/>src/*.cpp"]
    HEADERS["Halide Headers<br/>src/*.h"]
    TEMPLATES["C/HTML Templates"]
    RUNTIME["Runtime Modules"]
    
    COMPILE["Compile Object Files<br/>$(BUILD_DIR)/*.o"]
    BINARY2CPP["binary2cpp<br/>Template Embedding"]
    INITMOD_GEN["Generate initmod files"]
    
    BUILD_HALIDE_H["build_halide_h<br/>Merge Headers"]
    HALIDE_H["include/Halide.h"]
    
    OBJECTS["Object Files"]
    INITMOD_OBJ["initmod Objects"]
    TEMPLATE_OBJ["Template Objects"]
    
    ARCHIVE["Archive or Link"]
    
    STATIC["libHalide.a"]
    SHARED["libHalide.so/dylib/dll"]
    
    SOURCES --> COMPILE
    COMPILE --> OBJECTS
    
    TEMPLATES --> BINARY2CPP
    BINARY2CPP --> TEMPLATE_OBJ
    
    RUNTIME --> INITMOD_GEN
    INITMOD_GEN --> INITMOD_OBJ
    
    HEADERS --> BUILD_HALIDE_H
    BUILD_HALIDE_H --> HALIDE_H
    
    OBJECTS --> ARCHIVE
    INITMOD_OBJ --> ARCHIVE
    TEMPLATE_OBJ --> ARCHIVE
    
    ARCHIVE --> STATIC
    ARCHIVE --> SHARED
```

**Sources:** [Makefile:816-1038](), [src/CMakeLists.txt:5-492]()

### Generator Workflow

The generator workflow allows ahead-of-time (AOT) compilation of Halide pipelines:

```mermaid
graph TD
    GENSRC["Generator Source<br/>my_generator.cpp"]
    
    ADDGEN["add_halide_generator()"]
    GENEXE["Generator Executable<br/>my_generator"]
    
    ADDLIB["add_halide_library()"]
    GENTARGET["Run Generator<br/>my_generator -g ... -o ..."]
    
    GENFILES["Generated Files<br/>*.h, *.a/.o, *.stmt, *.schedule.h"]
    
    USERCODE["User Application<br/>main.cpp"]
    LINK["Link Generated Library"]
    APP["Application Executable"]
    
    GENSRC --> ADDGEN
    ADDGEN --> GENEXE
    GENEXE --> ADDLIB
    ADDLIB --> GENTARGET
    GENTARGET --> GENFILES
    
    GENFILES --> LINK
    USERCODE --> LINK
    LINK --> APP
```

**CMake Functions:**
- `add_halide_generator(target ...)`: Creates generator executable
- `add_halide_library(output FROM generator ...)`: Runs generator, produces library

**Sources:** [cmake/HalideGeneratorHelpers.cmake:33-500]()

### Cross-Compilation Flow

```mermaid
graph LR
    HOST["Host Platform"]
    TARGET["Target Platform"]
    
    HOSTGEN["Build Generator<br/>for Host"]
    GENEXE["my_generator<br/>(host executable)"]
    
    RUNGEN["Run Generator<br/>with target=arm-64-linux"]
    
    TARGETLIB["Generated Library<br/>(ARM code)"]
    RUNTIME["Halide Runtime<br/>(ARM)"]
    
    TARGETAPP["Target Application<br/>(ARM)"]
    
    HOST --> HOSTGEN
    HOSTGEN --> GENEXE
    GENEXE --> RUNGEN
    RUNGEN --> |"cross-compile"| TARGET
    TARGET --> TARGETLIB
    TARGET --> RUNTIME
    TARGETLIB --> TARGETAPP
    RUNTIME --> TARGETAPP
```

**Key Insight:** Generators are always built for the host platform, then executed to produce code for any target platform. This is managed through CMake's crosscompiling support and separate build directories.

**Sources:** [cmake/HalideGeneratorHelpers.cmake:33-92](), [apps/hannk/cmake/superbuild/CMakeLists.txt:1-100]()

---

## Packaging and Installation

The packaging system allows Halide to be installed system-wide or included in projects via `find_package()`.

### Install Targets

```mermaid
graph TD
    INSTALL["CMake Install"]
    
    RUNTIME["Halide_Runtime<br/>Runtime libraries"]
    DEV["Halide_Development<br/>Headers, static libs"]
    DOC["Halide_Documentation<br/>Docs, tutorials"]
    
    LIBDIR["lib/<br/>Libraries"]
    INCDIR["include/<br/>Headers"]
    BINDIR["bin/<br/>Executables"]
    CMAKEDIR["lib/cmake/Halide/<br/>CMake configs"]
    TOOLSDIR["share/tools/<br/>Build tools"]
    DOCDIR["share/doc/<br/>Documentation"]
    
    INSTALL --> RUNTIME
    INSTALL --> DEV
    INSTALL --> DOC
    
    RUNTIME --> LIBDIR
    DEV --> LIBDIR
    DEV --> INCDIR
    DEV --> BINDIR
    DEV --> CMAKEDIR
    DEV --> TOOLSDIR
    DOC --> DOCDIR
```

**Install Components:**
- **Halide_Runtime**: Shared libraries needed at runtime
- **Halide_Development**: Headers, static libraries, CMake configs for development
- **Halide_Documentation**: README, LICENSE, tutorials

**Sources:** [packaging/CMakeLists.txt:1-284]()

### Package Configuration Files

Installed CMake configuration enables `find_package(Halide)`:

| File | Purpose |
|------|---------|
| `HalideConfig.cmake` | Main config, defines `Halide::Halide` target |
| `HalideConfigVersion.cmake` | Version compatibility checking |
| `HalideHelpersConfig.cmake` | Generator helper functions |
| `Halide-Interfaces.cmake` | Interface targets (Runtime, Tools, etc.) |
| `Halide-{static,shared}-targets.cmake` | Actual library targets |

**Sources:** [packaging/CMakeLists.txt:169-213]()

---

## Key Build Artifacts

### Directory Structure (Build Output)

```
build/
├── bin/
│   ├── libHalide.so           # Shared library (Linux)
│   ├── Halide_GenRT           # Runtime generator utility
│   └── build/                 # Intermediate files
│       ├── *.o                # Object files
│       └── initmod.*.cpp      # Generated runtime modules
├── lib/
│   ├── libHalide.a            # Static library
│   ├── libHalide_Adams2019.so # Autoscheduler plugins
│   └── cmake/
│       └── Halide/            # CMake package configs
└── include/
    ├── Halide.h               # Merged header
    └── HalideRuntime*.h       # Runtime headers
```

**Sources:** [Makefile:424-434](), [CMakeLists.txt:67-75]()

### Generated Files During Build

1. **Runtime Modules:** `initmod_*.cpp` - Embedded bitcode arrays
2. **Template Files:** `c_template_*.cpp`, `html_template_*.cpp` - Embedded resources
3. **Merged Header:** `Halide.h` - All public headers combined
4. **CMake Configs:** Package configuration for installation

**Sources:** [src/CMakeLists.txt:440-480]()

---

## Build System Dependencies

### Required Dependencies

```mermaid
graph TD
    HALIDE["Halide Build"]
    
    CXX["C++17 Compiler<br/>GCC 9+, Clang 9+, MSVC 2022"]
    CMAKE["CMake 3.28+"]
    LLVM["LLVM 20-22<br/>with backends"]
    CLANG["Clang<br/>(for runtime)"]
    
    HALIDE --> CXX
    HALIDE --> CMAKE
    HALIDE --> LLVM
    HALIDE --> CLANG
```

### Optional Dependencies

```mermaid
graph TD
    OPT["Optional Features"]
    
    FLATBUF["flatbuffers<br/>Serialization"]
    WABT["wabt<br/>Wasm testing"]
    V8["V8<br/>Wasm testing"]
    SPIRV["SPIRV-Headers<br/>Vulkan codegen"]
    VULKAN["VulkanHeaders<br/>Vulkan runtime"]
    PNG["libpng<br/>Image I/O"]
    JPEG["libjpeg<br/>Image I/O"]
    PYTHON["Python 3.8+<br/>Python bindings"]
    
    OPT --> FLATBUF
    OPT --> WABT
    OPT --> V8
    OPT --> SPIRV
    OPT --> VULKAN
    OPT --> PNG
    OPT --> JPEG
    OPT --> PYTHON
```

**Sources:** [CMakeLists.txt:200-253](), [README.md:150-190]()

---

## Configuration Examples

### Basic CMake Configuration

```cmake
# Minimum configuration
find_package(Halide REQUIRED)

add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE Halide::Halide)
```

### Using Generators

```cmake
# Define generator
add_halide_generator(my_gen SOURCES my_gen.cpp)

# Generate library for specific target
add_halide_library(my_func FROM my_gen
                   TARGETS x86-64-linux-avx2)

# Use generated library
add_executable(my_app main.cpp)
target_link_libraries(my_app PRIVATE my_func)
```

**Sources:** [cmake/HalideGeneratorHelpers.cmake:33-600]()

### Custom Build Configuration

```bash
# Configure with specific options
cmake -G Ninja -S . -B build \
      -DCMAKE_BUILD_TYPE=Release \
      -DBUILD_SHARED_LIBS=ON \
      -DWITH_SERIALIZATION=ON \
      -DWITH_AUTOSCHEDULERS=ON \
      -DWITH_PYTHON_BINDINGS=ON \
      -DHalide_WASM_BACKEND=wabt

# Build
cmake --build build

# Install
cmake --install build --prefix /usr/local
```

**Sources:** [README.md:177-192](), [CMakeLists.txt:230-253]()

---

