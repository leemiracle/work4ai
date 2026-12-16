<!-- source: DeepWiki mcp.deepwiki.com · repo wwwg/wasmdec · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [Makefile](Makefile)
- [mkrelease.sh](mkrelease.sh)
- [release/install.sh](release/install.sh)

</details>



This document covers wasmdec's build configuration, compilation targets, dependency management, and distribution mechanisms. The build system supports both native executable compilation and WebAssembly module generation for web deployment.

For information about using the compiled interfaces, see [Command Line Interface](#5.1) and [JavaScript/WebAssembly Interface](#5.2).

## Build Architecture Overview

The build system orchestrates compilation of wasmdec into multiple deployment targets through a unified Makefile-based approach.

### Build Target Architecture

```mermaid
graph TB
    subgraph "Source Files"
        CORE_SRC["Core Sources<br/>SRC variable<br/>src/*.cc src/**/*.cc"]
        EMCC_SRC["WebAssembly Sources<br/>EMCC_SRC variable<br/>excludes wasmdec.cc"]
        CLI_ENTRY["CLI Entry Point<br/>wasmdec.cc"]
        API_ENTRY["WASM API Entry<br/>wasm_api.cc"]
    end
    
    subgraph "Build Targets"
        NATIVE_TARGET["Native Build<br/>wasmdec executable"]
        WASM_TARGET["WebAssembly Build<br/>wasmdec.js + wasmdec.wasm"]
    end
    
    subgraph "Dependencies"
        BINARYEN["Binaryen Library<br/>libbinaryen.so/dylib"]
        CXXOPTS["CxxOpts Headers<br/>command line parsing"]
    end
    
    CORE_SRC --> NATIVE_TARGET
    EMCC_SRC --> WASM_TARGET
    CLI_ENTRY --> NATIVE_TARGET
    API_ENTRY --> WASM_TARGET
    
    BINARYEN --> NATIVE_TARGET
    BINARYEN --> WASM_TARGET
    CXXOPTS --> NATIVE_TARGET
    CXXOPTS --> WASM_TARGET
```

Sources: [Makefile:1-8]()

## External Dependencies

Wasmdec relies on three external libraries managed as git submodules:

| Dependency | Purpose | Source |
|------------|---------|---------|
| `binaryen` | WebAssembly parsing and manipulation | https://github.com/WebAssembly/binaryen.git |
| `cxxopts` | Command line argument parsing | https://github.com/jarro2783/cxxopts.git |
| `testsuite` | WebAssembly test cases | https://github.com/webassembly/testsuite |

### Dependency Build Process

```mermaid
graph LR
    subgraph "Binaryen Build Chain"
        BINARYEN_SRC["binaryen sources<br/>external/binaryen/src"]
        CMAKE_BUILD["CMake Build<br/>cmake . && make"]
        NATIVE_LIB["Native Library<br/>libbinaryen.so"]
        WASM_LIB["WASM Library<br/>libbinaryen.bc"]
    end
    
    BINARYEN_SRC --> CMAKE_BUILD
    CMAKE_BUILD --> NATIVE_LIB
    BINARYEN_SRC --> WASM_LIB
    
    subgraph "Integration"
        MAKEFILE_TARGETS["Makefile Targets<br/>binaryen, wasmBinaryen"]
        INSTALL_TARGETS["Install Targets<br/>installBinaryen*"]
    end
    
    CMAKE_BUILD --> MAKEFILE_TARGETS
    WASM_LIB --> MAKEFILE_TARGETS
    NATIVE_LIB --> INSTALL_TARGETS
```

Sources: [.gitmodules:1-9](), [Makefile:41-46]()

## Native Build Configuration

The native build produces a standalone `wasmdec` executable using standard C++ compilation.

### Compiler Configuration

The native build uses `g++` with the following configuration:

```
CC=g++
CCOPTS=-std=c++14 -Iexternal/binaryen/src -Iexternal/cxxopts/include -c -Wall -g
RELEASE_CCOPTS=-std=c++14 -Iexternal/binaryen/src -c -Wall -O3
LDOPTS=-Lexternal/binaryen/lib -lbinaryen -lpthread
```

### Source File Selection

The native build includes all source files except the WebAssembly API:

```
SRC=$(wildcard src/*.cc src/**/*.cc !(src/wasm_api.cc))
```

### Native Build Process

```mermaid
graph TD
    subgraph "Compilation Phase"
        SRC_FILES["Source Files<br/>SRC variable"]
        CC_COMPILE["g++ Compilation<br/>CCOPTS flags"]
        OBJ_FILES["Object Files<br/>OBJS variable"]
    end
    
    subgraph "Linking Phase"
        LINK_STEP["Linker<br/>g++ with LDOPTS"]
        BINARYEN_LIB["libbinaryen<br/>-lbinaryen"]
        PTHREAD_LIB["POSIX Threads<br/>-lpthread"]
        EXECUTABLE["wasmdec<br/>final executable"]
    end
    
    SRC_FILES --> CC_COMPILE
    CC_COMPILE --> OBJ_FILES
    OBJ_FILES --> LINK_STEP
    BINARYEN_LIB --> LINK_STEP
    PTHREAD_LIB --> LINK_STEP
    LINK_STEP --> EXECUTABLE
```

Sources: [Makefile:1-20]()

## WebAssembly Build Configuration

The WebAssembly build uses Emscripten to compile wasmdec into a JavaScript module with WebAssembly backend.

### Emscripten Configuration

```mermaid
graph TB
    subgraph "Source Configuration"
        EMCC_SRC_SET["EMCC_SRC<br/>excludes wasmdec.cc<br/>includes wasm_api.cc"]
        BINARYEN_WASM["libbinaryen.so<br/>WebAssembly library"]
    end
    
    subgraph "Emscripten Build"
        EMCC_COMPILER["em++ Compiler<br/>EMCC_DEBUG=1"]
        BUILD_FLAGS["Build Flags<br/>-std=c++14 -O3 -Wall"]
        INCLUDE_PATHS["Include Paths<br/>binaryen/src cxxopts/include"]
    end
    
    subgraph "Export Configuration"
        EXPORTED_FUNCS["Exported Functions<br/>wasmdec_* API"]
        RUNTIME_METHODS["Runtime Methods<br/>ccall, cwrap, addOnPostRun"]
        DEBUG_FLAGS["Debug Options<br/>ASSERTIONS=1 SAFE_HEAP=1"]
    end
    
    subgraph "Output Processing"
        RAW_OUTPUT["emcc_out/wasmdec.js<br/>emcc_out/wasmdec.wasm"]
        JS_WRAPPER["wasmdec.js/wasmdec.wasm.js<br/>wrapped with window.Wasmdec"]
        FINAL_WASM["wasmdec.js/wasmdec.wasm<br/>final WebAssembly module"]
    end
    
    EMCC_SRC_SET --> EMCC_COMPILER
    BINARYEN_WASM --> EMCC_COMPILER
    BUILD_FLAGS --> EMCC_COMPILER
    INCLUDE_PATHS --> EMCC_COMPILER
    
    EXPORTED_FUNCS --> EMCC_COMPILER
    RUNTIME_METHODS --> EMCC_COMPILER
    DEBUG_FLAGS --> EMCC_COMPILER
    
    EMCC_COMPILER --> RAW_OUTPUT
    RAW_OUTPUT --> JS_WRAPPER
    RAW_OUTPUT --> FINAL_WASM
```

The WebAssembly build exports these C API functions:
- `_wasmdec_create_decompiler`
- `_wasmdec_decompile` 
- `_wasmdec_get_decompiled_code`
- `_wasmdec_destroy_decompiler`

Sources: [Makefile:21-34]()

## Installation System

The build system provides platform-specific installation targets for both the wasmdec executable and its dependencies.

### Installation Architecture

```mermaid
graph TB
    subgraph "Platform Detection"
        UNAME_CMD["uname -s command<br/>platform detection"]
        LINUX_PLATFORM["Linux Platform<br/>installLinux target"]
        DARWIN_PLATFORM["Darwin Platform<br/>installDarwin target"]
    end
    
    subgraph "Library Installation"
        BINARYEN_INSTALL["installBinaryen target<br/>platform dispatch"]
        LINUX_LIB64["Linux /usr/lib64<br/>or /usr/lib"]
        DARWIN_LIB["Darwin /usr/local/lib<br/>dylib installation"]
    end
    
    subgraph "Executable Installation"
        WASMDEC_INSTALL["install target<br/>platform dispatch"]
        LINUX_BIN["/usr/bin<br/>Linux installation"]
        DARWIN_BIN["/usr/local/bin<br/>Darwin installation"]
    end
    
    UNAME_CMD --> LINUX_PLATFORM
    UNAME_CMD --> DARWIN_PLATFORM
    
    BINARYEN_INSTALL --> LINUX_LIB64
    BINARYEN_INSTALL --> DARWIN_LIB
    
    WASMDEC_INSTALL --> LINUX_BIN
    WASMDEC_INSTALL --> DARWIN_BIN
```

### Installation Commands

| Target | Purpose | Platform |
|--------|---------|----------|
| `installBinaryenLinux` | Install libbinaryen.so to /usr/lib64 or /usr/lib | Linux |
| `installBinaryenDarwin` | Install libbinaryen.dylib to /usr/local/lib | macOS |
| `installLinux` | Install wasmdec to /usr/bin | Linux |
| `installDarwin` | Install wasmdec to /usr/local/bin | macOS |

Sources: [Makefile:47-63]()

## Release Packaging

The release system automates the creation of distributable packages containing the wasmdec executable and required libraries.

### Release Build Process

```mermaid
graph LR
    subgraph "Build Phase"
        MKRELEASE_SCRIPT["mkrelease.sh<br/>root permissions required"]
        BINARYEN_BUILD["make binaryen<br/>build dependency"]
        WASMDEC_BUILD["make default<br/>build executable"]
    end
    
    subgraph "Package Assembly"
        RELEASE_DIR["release/ directory<br/>package staging"]
        COPY_BINARY["cp wasmdec<br/>executable copy"]
        COPY_LIB["cp libbinaryen.so<br/>library copy"]
    end
    
    subgraph "Distribution"
        TAR_PACKAGE["release.tar.gz<br/>compressed package"]
        INSTALL_SCRIPT["install.sh<br/>installation automation"]
    end
    
    MKRELEASE_SCRIPT --> BINARYEN_BUILD
    MKRELEASE_SCRIPT --> WASMDEC_BUILD
    BINARYEN_BUILD --> RELEASE_DIR
    WASMDEC_BUILD --> RELEASE_DIR
    
    RELEASE_DIR --> COPY_BINARY
    RELEASE_DIR --> COPY_LIB
    COPY_BINARY --> TAR_PACKAGE
    COPY_LIB --> TAR_PACKAGE
    
    TAR_PACKAGE --> INSTALL_SCRIPT
```

### Release Installation Script

The [release/install.sh:1-20]() script provides automated installation:

1. **Root Permission Check**: Validates script runs with root privileges
2. **Binary Verification**: Confirms wasmdec executable exists
3. **Library Installation**: Copies `libbinaryen.so` to appropriate system library directory
4. **Executable Installation**: Copies `wasmdec` to `/usr/bin`

Sources: [mkrelease.sh:1-18](), [release/install.sh:1-20]()

## Build Target Summary

| Target | Command | Output | Purpose |
|--------|---------|---------|---------|
| `default` | `make` | `wasmdec` executable | Native CLI tool |
| `wasm` | `make wasm` | `wasmdec.js` + `wasmdec.wasm` | Web/Node.js module |
| `binaryen` | `make binaryen` | `libbinaryen.so` | Build dependency library |
| `all` | `make all` | Complete installation | Build and install everything |
| `clean` | `make clean` | - | Remove build artifacts |

Sources: [Makefile:10-71]()

---

