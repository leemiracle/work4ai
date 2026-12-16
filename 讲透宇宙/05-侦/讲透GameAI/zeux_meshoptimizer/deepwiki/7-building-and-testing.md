<!-- source: DeepWiki mcp.deepwiki.com · repo zeux/meshoptimizer · page 7 Building and Testing · fetched 2026-11-12 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- .github/workflows/cifuzz.yml
- .github/workflows/release.yml
- CMakeLists.txt
- Makefile

</details>



This document provides an overview of how to build and test the meshoptimizer library. It covers the available build systems, configuration options, testing approaches, and compilation of various components including the core library, tools, and WebAssembly modules.

## Build System Overview

Meshoptimizer provides flexible build options to accommodate different integration needs and development workflows. It maintains a dual build system: a standard `Makefile` for Unix-like environments and WebAssembly compilation, and `CMakeLists.txt` for cross-platform support (including Windows/MSVC).

### Build System Architecture
```mermaid
graph TD
    subgraph "Build Systems"
        "CMakeLists.txt"["CMake Build System"] --> "meshoptimizer"["meshoptimizer Library"]
        "CMakeLists.txt" --> "demo"["demo (meshoptdemo)"]
        "CMakeLists.txt" --> "gltfpack"["gltfpack Tool"]
        
        "Makefile"["Makefile Build System"] --> "libmeshoptimizer.a"["libmeshoptimizer.a"]
        "Makefile" --> "meshoptdemo"["meshoptdemo"]
        "Makefile" --> "gltfpack_make"["gltfpack"]
        "Makefile" --> "js"["JavaScript Modules"]
        "Makefile" --> "wasm"["WebAssembly Modules"]
        
        "DirectSource"["Direct Source Integration"] --> "ProjectBuild"["Project Build System"]
    end
    
    "meshoptimizer" --> "LibOutput"["Static/Shared Library"]
    "libmeshoptimizer.a" --> "LibOutput"
    "ProjectBuild" --> "ApplicationOutput"["Application with Embedded Library"]
```

Sources: [CMakeLists.txt:1-176](), [Makefile:1-125]()

## Building the Core Library

The library can be built using three main approaches:

### Using CMake
CMake is the recommended approach for most users, especially on Windows.

```bash
cmake -B build
cmake --build build
```

Key CMake configuration options defined in `CMakeLists.txt`:

| Option | Description | Default |
|--------|-------------|---------|
| `MESHOPT_BUILD_DEMO` | Build the demo application | OFF |
| `MESHOPT_BUILD_GLTFPACK` | Build the gltfpack tool | OFF |
| `MESHOPT_BUILD_SHARED_LIBS` | Build shared libraries | OFF |
| `MESHOPT_WERROR` | Treat warnings as errors | OFF |
| `MESHOPT_INSTALL` | Install the library | ON |

For details, see [Build System](#7.1).

Sources: [CMakeLists.txt:17-22](), [CMakeLists.txt:80-86](), [CMakeLists.txt:119-126]()

### Using Makefile
The `Makefile` supports various configurations via the `config` variable:

```bash
make config=release
```

| Config | Description |
|--------|-------------|
| `debug` | Debug build with `-g` (default) |
| `release` | Optimized build with `-O3 -DNDEBUG` |
| `coverage` | Code coverage instrumentation |
| `sanitize` | Address and UB sanitizers |
| `release-avx2` | Release build with AVX2 support |
| `release-avx512` | Release build with AVX-512 support |
| `release-scalar` | Release build without SIMD (`MESHOPTIMIZER_NO_SIMD`) |

Sources: [Makefile:3-6](), [Makefile:83-102](), [Makefile:109-112]()

### Direct Inclusion
For simpler projects, you can directly include the source files listed in the `SOURCES` variable of `CMakeLists.txt` [CMakeLists.txt:28-50]() into your own build system.

## Building Tools and Applications

### Demo Application
The demo application (built from `demo/main.cpp`, `demo/nanite.cpp`, and `demo/tests.cpp`) serves as both a reference implementation and a test runner.

*   **CMake**: Enable `MESHOPT_BUILD_DEMO`.
*   **Makefile**: Run `make all` or `make meshoptdemo`.

Sources: [CMakeLists.txt:119-124](), [Makefile:20-21](), [Makefile:127]()

### Building gltfpack
`gltfpack` is a command-line tool for optimizing glTF files. It can be linked against optional dependencies like `basis_universal` and `libwebp` for advanced texture compression.

*   **CMake**: Set `MESHOPT_GLTFPACK_BASISU_PATH` or `MESHOPT_GLTFPACK_LIBWEBP_PATH`.
*   **Makefile**: Use `BASISU=/path/to/basisu` variable.

Sources: [CMakeLists.txt:25-26](), [CMakeLists.txt:136-172](), [Makefile:30-34]()

### Building WebAssembly/JavaScript Modules
The `Makefile` contains specialized targets for building WASM modules using `wasi-sdk`.

```bash
make js
```

This generates modules like `meshopt_decoder.js`, `meshopt_encoder.js`, and `meshopt_simplifier.js` by compiling specific source subsets (e.g., `WASM_DECODER_SOURCES`) with targeted exports.

Sources: [Makefile:48-61](), [Makefile:147](), [Makefile:171-193]()

## Testing Framework

Meshoptimizer includes a multi-layered testing infrastructure.

### Test Suite Components
```mermaid
graph TD
    subgraph "Testing Entities"
        "tests.cpp"["demo/tests.cpp"] -- "Unit Tests" --> "meshoptdemo"
        "codectest.cpp"["tools/codectest.cpp"] -- "Compatibility" --> "codectest"
        "codecfuzz.cpp"["tools/codecfuzz.cpp"] -- "Fuzzing" --> "codecfuzz"
        "gltfpack" -- "Validation" --> "gltfpack -test"
    end

    subgraph "CI/CD (GitHub Actions)"
        "build.yml"["build.yml"] -- "Platform matrix" --> "Unix/Windows/NodeJS"
        "cifuzz.yml"["cifuzz.yml"] -- "Continuous Fuzzing" --> "OSS-Fuzz"
        "release.yml"["release.yml"] -- "Artifacts" --> "NPM/Binaries"
    end
```

Sources: [Makefile:129-133](), [.github/workflows/build.yml:13-150](), [.github/workflows/cifuzz.yml:1-34]()

### Running Tests
*   **Basic Check**: `make check` runs the unit tests in `demo/tests.cpp`.
*   **Model Test**: `make test files=path/to/model.obj` runs the optimization pipeline on a specific asset.
*   **gltfpack Test**: `gltfpack -test` validates optimized files against the original input.
*   **Node.js Tests**: CI runs specific JS tests like `node js/meshopt_decoder.test.js`.

For details, see [Test Suite](#7.2).

Sources: [Makefile:129-133](), [.github/workflows/build.yml:82-91](), [.github/workflows/build.yml:113]()

## Continuous Integration (CI/CD)

The project uses GitHub Actions to automate building and testing across a wide matrix of environments:
*   **Unix**: Ubuntu (x64, ARM), macOS.
*   **Windows**: x64, x86, ARM64 via MSVC.
*   **Web**: Node.js tests for WASM/JS modules.
*   **Fuzzing**: Integration with OSS-Fuzz via `cifuzz.yml`.

For details, see [CI/CD Workflows](#7.3).

Sources: [.github/workflows/build.yml:14-62](), [.github/workflows/cifuzz.yml:11-27]()

## Code Formatting

Consistency is maintained via automated formatting:
*   **C++**: `make format` uses `clang-format`.
*   **JavaScript**: `make formatjs` uses `prettier`.

Sources: [Makefile:141-145]()

---

