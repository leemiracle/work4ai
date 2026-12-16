<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 10 Building and Integration · fetched 2026-11-12 -->

# Building and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- CMakeLists.txt
- src/CMakeLists.txt
- src/broad_phase.c
- src/contact_solver.c

</details>



This guide covers how to build Box2D from source and integrate it into your projects. Box2D uses CMake as its build system and supports Windows, macOS, Linux, and WebAssembly (Emscripten). The core library is written in portable C17 with no external dependencies, while the samples and tests utilize C++20.

For detailed information on specific topics:
- [Build System](#10.1) — CMake configuration options (SIMD, precision, validation) and compiler settings.
- [Integration Methods](#10.2) — Using `FetchContent`, package managers, and migrating from v2.4.
- [CI/CD Pipeline](#10.3) — Continuous integration setup, sanitizers, and multi-compiler matrix.
- [Testing](#10.4) — Unit test suite and internal validation.

## Building Box2D

Box2D uses CMake 3.22+ as its build system. The project is structured to hide internal implementation details while exposing a clean public API.

### Prerequisites

**Required:**
- [CMake](https://cmake.org/) 3.22 or higher [CMakeLists.txt:1-1]()
- C17-compliant compiler for the core library [src/CMakeLists.txt:111-112]()
- C++20-compliant compiler for samples and tests [README.md:163-163]()

**Build Environment Matrix:**
The CI pipeline ensures compatibility across the following environments:
- **Ubuntu**: GCC and Clang (including MSan/ASan/UBSan builds) [.github/workflows/build.yml:23-34]()
- **macOS**: Apple Clang [.github/workflows/build.yml:36-39]()
- **Windows**: MSVC and Clang-cl (including AVX2 and ARM64) [.github/workflows/build.yml:40-55]()
- **MinGW**: GCC via MSYS2 [.github/workflows/build.yml:104-131]()

Sources: [README.md:160-163](), [.github/workflows/build.yml:20-75]()

### Core Build Options

You can configure the build using standard CMake `-D` flags.

| Option | Description | Default |
| :--- | :--- | :--- |
| `BOX2D_DOUBLE_PRECISION` | Enable double precision for large worlds [CMakeLists.txt:66-66]() | `OFF` |
| `BOX2D_DISABLE_SIMD` | Disable SIMD math (slower) [CMakeLists.txt:64-64]() | `OFF` |
| `BOX2D_VALIDATE` | Enable heavy internal validation [CMakeLists.txt:86-86]() | `ON` |
| `BOX2D_PROFILE` | Enable profiling with Tracy [CMakeLists.txt:85-85]() | `OFF` |
| `BOX2D_SANITIZE` | Enable Address/Undefined sanitizers [CMakeLists.txt:23-23]() | `OFF` |
| `BOX2D_COMPILE_WARNING_AS_ERROR` | Treat compiler warnings as errors [CMakeLists.txt:65-65]() | `OFF` |

Sources: [CMakeLists.txt:23-87](), [src/CMakeLists.txt:119-152]()

### Quick Start Commands

Box2D provides CMake presets for common platforms.

**Build Library and Samples (Linux):**
```bash
cmake --preset linux-release
cmake --build --preset linux-release
```

**Build for Large Worlds (Double Precision):**
```bash
cmake -B build -DBOX2D_DOUBLE_PRECISION=ON
cmake --build build
```

Sources: [README.md:59-59](), [README.md:60-60](), [src/CMakeLists.txt:149-152]()

For more detailed build instructions, including platform-specific steps and the Zig build system, see [Build System](#10.1).

## Integration Overview

Box2D is designed to be consumed primarily via CMake. The project defines a `box2d::box2d` alias target for easy linking.

### System Mapping: Code to Integration

The following diagram bridges the physical file structure to the logical integration points used by external developers.

```mermaid
graph TD
    subgraph "Box2D Repository Structure"
        API_H["include/box2d/*.h<br/>(Public API)"]
        SRC_C["src/*.c<br/>(Implementation)"]
        SHR_H["shared/*.h<br/>(Common Utilities)"]
    end

    subgraph "CMake Build Targets"
        B2_LIB["Target: box2d<br/>(Static/Shared Lib)"]
        B2_ALIAS["Alias: box2d::box2d"]
        SHR_LIB["Target: shared"]
    end

    subgraph "Consumer Integration"
        FC["FetchContent_Declare"]
        FP["find_package(box2d)"]
        LINK["target_link_libraries(...)"]
        ZIG["zig fetch --save git+https://github.com/erincatto/box2d"]
        SWIFT["Package.swift: .package(url: ..., from: ...)"]
    end

    API_H --> B2_LIB
    SRC_C --> B2_LIB
    B2_LIB --> B2_ALIAS
    
    B2_ALIAS --> LINK
    FC --> B2_ALIAS
    FP --> B2_ALIAS
    ZIG --> B2_ALIAS
    SWIFT --> B2_ALIAS
    
    style B2_ALIAS stroke-width:4px
```

Sources: [src/CMakeLists.txt:96-96](), [src/CMakeLists.txt:206-206](), [README.md:96-105](), [README.md:120-124]()

### Library Artifacts

When building Box2D, the following outputs are generated in `build/bin/`:

| Artifact | Description | Source Files |
| :--- | :--- | :--- |
| `libbox2d.a` / `box2d.lib` | The core physics engine library. | [src/CMakeLists.txt:4-76]() |
| `box2d.dll` | Shared library (if `BUILD_SHARED_LIBS=ON`). | [src/CMakeLists.txt:161-164]() |
| `box2dConfig.cmake` | CMake package configuration for installation. | [src/CMakeLists.txt:222-225]() |
| `box2dConfigVersion.cmake` | CMake package version file. | [src/CMakeLists.txt:240-244]() |
| `box2d.pc` | pkg-config file for Unix-like systems. | [src/CMakeLists.txt:247-297]() |

Sources: [CMakeLists.txt:130-131](), [src/CMakeLists.txt:96-96](), [src/CMakeLists.txt:161-164](), [src/CMakeLists.txt:213-297]()

For detailed integration instructions, including CMake `FetchContent`, `pkg-config`, Swift Package Manager, and manual installation, see [Integration Methods](#10.2).

## Samples and Dependencies

While the core library is dependency-free, the samples application (`BOX2D_SAMPLES=ON`) integrates several external libraries via `FetchContent`:

*   **GLFW**: Windowing and input [samples/CMakeLists.txt:20-27]()
*   **ImGui**: Debug UI and performance overlays [samples/CMakeLists.txt:30-37]()
*   **ImPlot**: Real-time performance plotting [samples/CMakeLists.txt:67-74]()
*   **Native File Dialog (NFD)**: Replay file selection [samples/CMakeLists.txt:89-96]()

The samples also include a custom shader embedding pipeline that converts `.vs` and `.fs` files into C headers (`shaders_embedded.h`) to eliminate runtime file dependencies.

Sources: [samples/CMakeLists.txt:98-123]()

## Testing and Validation

Box2D includes an extensive unit test suite located in the `test/` directory. These tests are unique because they link against the library and have private access to internal headers in `src/` to verify low-level data structures like the `b2DynamicTree` or `b2Bitset`.

```mermaid
graph LR
    subgraph "Unit Test Suite"
        T_MATH["test_math.c"]
        T_TREE["test_dynamic_tree.c"]
        T_DET["test_determinism.c"]
        T_WORLD["test_world.c"]
        T_COLLISION["test_collision.c"]
        T_SHAPE["test_shape.c"]
        T_CONTAINER["test_container.c"]
        T_TABLE["test_table.c"]
        T_RECORDING["test_recording.c"]
        T_SNAPSHOT["test_snapshot.c"]
        T_RESTITUTION["test_restitution.c"]
    end

    subgraph "Internal Access"
        B2_SRC["src/*.h<br/>(Private Headers)"]
    end

    T_MATH --> B2_SRC
    T_TREE --> B2_SRC
    T_DET --> B2_SRC
    T_WORLD --> B2_SRC
    T_COLLISION --> B2_SRC
    T_SHAPE --> B2_SRC
    T_CONTAINER --> B2_SRC
    T_TABLE --> B2_SRC
    T_RECORDING --> B2_SRC
    T_SNAPSHOT --> B2_SRC
    T_RESTITUTION --> B2_SRC
```

Sources: [test/CMakeLists.txt:3-21](), [test/CMakeLists.txt:36-36]()

For more information on running tests, see [Testing](#10.4).

---

