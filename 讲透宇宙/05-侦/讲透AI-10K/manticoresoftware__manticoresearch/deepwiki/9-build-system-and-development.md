<!-- source: DeepWiki mcp.deepwiki.com · repo manticoresoftware/manticoresearch · page 9 Build System and Development · fetched 2026-11-19 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/CommonInfo.cmake](cmake/CommonInfo.cmake)
- [cmake/FindMysql.cmake](cmake/FindMysql.cmake)
- [cmake/FindZSTD.cmake](cmake/FindZSTD.cmake)
- [cmake/builds/CommonDeb.cmake](cmake/builds/CommonDeb.cmake)
- [cmake/builds/CommonRpm.cmake](cmake/builds/CommonRpm.cmake)
- [cmake/builds/VersionDeps.cmake](cmake/builds/VersionDeps.cmake)
- [cmake/builds/build_bionic.cmake](cmake/builds/build_bionic.cmake)
- [cmake/builds/build_buster.cmake](cmake/builds/build_buster.cmake)
- [cmake/builds/build_focal.cmake](cmake/builds/build_focal.cmake)
- [cmake/builds/build_macosbrew.cmake](cmake/builds/build_macosbrew.cmake)
- [cmake/builds/build_stretch.cmake](cmake/builds/build_stretch.cmake)
- [cmake/builds/build_windows.cmake](cmake/builds/build_windows.cmake)
- [cmake/builds/build_xenial.cmake](cmake/builds/build_xenial.cmake)
- [cmake/helpers.cmake](cmake/helpers.cmake)
- [config/config_cmake.h.in](config/config_cmake.h.in)
- [dist/CPackOptions.cmake.in](dist/CPackOptions.cmake.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)

</details>



This page provides an overview of building Manticore Search from source and understanding the development workflow. It covers the build system architecture, basic build procedures, and development tools. For detailed CMake configuration options, see [CMake Build Configuration](#9.1). For dependency management, see [Dependency Management](#9.2). For information about installing pre-built packages, see [Installation and Configuration](#1.2).

## Build System Overview

Manticore Search uses **CMake** (minimum version 3.17) as its build system, supporting Linux, macOS, Windows, and FreeBSD platforms [CMakeLists.txt:1-1](). The build system is organized around a root [CMakeLists.txt:17-30]() that orchestrates multiple subdirectories and feature detections.

### Build System Architecture

The following diagram illustrates the relationship between the high-level build configuration and the specific code entities (libraries and executables) they produce.

**Build Logic to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space (Build Logic)"
        A["Root CMake Configuration"]
        B["Source Tree Orchestration"]
        C["Feature Detection (WITH_*)"]
    end

    subgraph "Code Entity Space (Targets)"
        D["lextra (Interface Library)"]
        E["lmanticore (Core Static Lib)"]
        F["lmanticore_coro (Object Lib)"]
        G["searchd (Executable)"]
        H["indexer (Executable)"]
        I["indextool (Executable)"]
    end

    A -- "defines project" --> D
    B -- "adds subdirectory" --> E
    B -- "adds subdirectory" --> F
    C -- "links dependencies to" --> E
    E -- "linked into" --> G
    E -- "linked into" --> H
    E -- "linked into" --> I
    F -- "linked into" --> E
```

**Key Build Components**:
- **lextra**: An interface library that acts as a container for global include directories, compile definitions, and mandatory dependencies like Boost [src/CMakeLists.txt:22-24](), [src/CMakeLists.txt:129-136]().
- **config.h generation**: Platform and feature configuration compiled from [config/config_cmake.h.in:1-181]() into the generated `config.h` used by the C++ source [src/CMakeLists.txt:29-40]().
- **lmanticore**: The primary static library containing the bulk of search engine logic, including `sphinx.cpp`, `sphinxexpr.cpp`, and `columnarlib.cpp` [src/CMakeLists.txt:57-73]().
- **lmanticore_coro**: A specialized object library for asynchronous task management and coroutines [src/CMakeLists.txt:42-43]().

Sources: [CMakeLists.txt:1-30](), [src/CMakeLists.txt:22-85](), [config/config_cmake.h.in:1-181]()

## Prerequisites

### Required Software

- **CMake 3.17+**: Build system generator [CMakeLists.txt:1-1]().
- **C++ Compiler**: C++17 compliant compiler (GCC, Clang, or MSVC) [CMakeLists.txt:24-24]().
- **Bison & Flex**: Required for generating parsers from `.y` and `.l` files. For details, see [Parser and Lexer Generation](#9.3).

### Core Dependencies

Manticore relies on several mandatory and optional libraries managed through CMake's `find_package` or internal `with_get` helpers [cmake/helpers.cmake:83-106]().

| Dependency | Purpose | Code Pointer |
|------------|---------|--------------|
| **Boost** | Context, Filesystem, and Fibers | [src/CMakeLists.txt:120-136]() |
| **ICU** | Unicode and morphology support | [src/CMakeLists.txt:87-95]() |
| **Stemmer** | Snowball stemming algorithms | [src/CMakeLists.txt:104-106]() |
| **RE2** | Fast regular expression matching | [src/CMakeLists.txt:107-109]() |
| **Roaring** | Compressed bitsets (via `GetRBitmap`) | [src/CMakeLists.txt:79-82]() |

Sources: [src/CMakeLists.txt:79-136](), [cmake/helpers.cmake:83-106]()

## Building from Source

### Basic Build Commands

```bash
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo ..
cmake --build .
```

The build system defaults to `RelWithDebInfo` if no type is provided [CMakeLists.txt:32-37]().

### Configuration Flow

The configuration process translates high-level user options into code-level macros.

**Configuration to Macro Mapping**
```mermaid
flowchart LR
    subgraph "Input Options"
        opt1["-DWITH_ICU=ON"]
        opt2["-DWITH_STEMMER=ON"]
        opt3["-DPACK_BUNDLE=ON"]
    end

    subgraph "Generated config.h"
        m1["#define WITH_ICU 1"]
        m2["#define WITH_STEMMER 1"]
    end

    subgraph "Source Files"
        S1["src/icu.cpp"]
        S2["src/sphinx.cpp"]
    end

    opt1 --> m1
    opt2 --> m2
    m1 -- "enables" --> S1
    m2 -- "enables snowball in" --> S2
```

Sources: [src/CMakeLists.txt:29-37](), [config/config_cmake.h.in:128-132]()

## Build Targets and Output

The build system produces a modular set of libraries and executables.

### Primary Libraries
- **`lmanticore`**: The core engine. Links against `lextra`, `indexcheck`, `conversion`, `manticore_std`, `stripper`, `tokenizer`, `schema`, `dict`, `sphinxquery`, and `lmanticore_coro` [src/CMakeLists.txt:84-86]().
- **`lcjk`**: Preprocessor for CJK languages, conditionally built with ICU or Jieba [src/CMakeLists.txt:87-89]().

### Executables
- **`searchd`**: The main daemon.
- **`indexer`**: Tool for creating plain indexes.
- **`indextool`**: Utility for index maintenance.

Sources: [src/CMakeLists.txt:42-102]()

## Platform-Specific Logic

Manticore includes extensive logic for cross-platform compatibility:
- **Windows**: Links against `dbghelp`, `AdvAPI32`, and `ShLwApi`. Uses `/bigobj` for the core library [src/CMakeLists.txt:75-77](), [src/CMakeLists.txt:111-115]().
- **macOS**: Specific path handling for Homebrew environments, including `HOMEBREW_PREFIX` detection for Apple Silicon (`arm64`) vs Intel [cmake/builds/build_macosbrew.cmake:8-12]().
- **Linux**: Supports various distributions (Debian Stretch, Ubuntu Xenial/Bionic/Focal) with specific dependency versions defined in `CommonDeb.cmake` and `CommonRpm.cmake` [cmake/builds/CommonDeb.cmake:66-111](), [cmake/builds/CommonRpm.cmake:72-105]().

Sources: [src/CMakeLists.txt:75-127](), [cmake/builds/build_macosbrew.cmake:1-40](), [cmake/builds/CommonDeb.cmake:1-111]()

## Packaging System

Manticore uses **CPack** to generate distribution-ready packages [cmake/builds/CommonDeb.cmake:33-33](), [cmake/builds/CommonRpm.cmake:51-51]().
- **Bundling**: The `PACK_BUNDLE` option allows creating a "fat" package containing the daemon and all dependencies [CMakeLists.txt:55-66]().
- **DEB/RPM**: Specialized logic in `CommonDeb.cmake` and `CommonRpm.cmake` handles service scripts, user creation (`manticore` user), and directory permissions [cmake/builds/CommonDeb.cmake:116-145](), [cmake/builds/CommonRpm.cmake:153-157]().

Sources: [CMakeLists.txt:55-175](), [cmake/builds/CommonDeb.cmake:116-145](), [cmake/builds/CommonRpm.cmake:153-157]()

## Development Workflow

1. **Modify Grammar**: If changing SQL syntax, edit `sphinxql.y` or `ddl.y`. For details, see [Parser and Lexer Generation](#9.3).
2. **Add Features**: Use `WITH_*` flags to wrap new optional dependencies. Add detection logic in `cmake/Get*.cmake` files [cmake/helpers.cmake:83-106]().
3. **Configure Headers**: If adding a new system-wide constant or detection result, update [config/config_cmake.h.in:1-181]().
4. **Testing**: Use the `ctest` infrastructure and `ubertest.php`. For details, see [Testing and CI/CD](#10).

For more details on specific subsystems, refer to the child pages:
- [CMake Build Configuration](#9.1) — Feature flags and platform builds.
- [Dependency Management](#9.2) — External libraries and dynamic loading.
- [Parser and Lexer Generation](#9.3) — Bison/Flex workflow.

Sources: [src/CMakeLists.txt:29-40](), [cmake/helpers.cmake:83-106](), [config/config_cmake.h.in:1-181]()

---

