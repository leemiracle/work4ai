<!-- source: DeepWiki mcp.deepwiki.com · repo leanprover/lean4 · page 7 Build System and Tooling · fetched 2026-11-19 -->

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/lake/Lake.lean](src/lake/Lake.lean)
- [src/lake/Lake/Util.lean](src/lake/Lake/Util.lean)
- [src/lakefile.toml.in](src/lakefile.toml.in)
- [src/lean.mk.in](src/lean.mk.in)
- [src/shell/CMakeLists.txt](src/shell/CMakeLists.txt)
- [src/stdlib.make.in](src/stdlib.make.in)
- [stage0/src/CMakeLists.txt](stage0/src/CMakeLists.txt)
- [stage0/src/lean.mk.in](stage0/src/lean.mk.in)
- [stage0/src/runtime/platform.cpp](stage0/src/runtime/platform.cpp)
- [stage0/src/shell/CMakeLists.txt](stage0/src/shell/CMakeLists.txt)
- [stage0/src/stdlib.make.in](stage0/src/stdlib.make.in)
- [stage0/stdlib/Lean/Compiler/LCNF/ExplicitBoxing.c](stage0/stdlib/Lean/Compiler/LCNF/ExplicitBoxing.c)
- [stage0/stdlib/Lean/Data/Position.c](stage0/stdlib/Lean/Data/Position.c)
- [stage0/stdlib/Lean/Meta/InferType.c](stage0/stdlib/Lean/Meta/InferType.c)
- [stage0/stdlib/Lean/Meta/LetToHave.c](stage0/stdlib/Lean/Meta/LetToHave.c)

</details>



This document provides an overview of Lean 4's build infrastructure and developer tooling. It covers the interaction between different build systems (CMake, Make, Lake), the artifacts they produce, and the primary toolchain components. For detailed information on specific aspects, see the child pages: multi-stage bootstrap ([Multi-Stage Bootstrap](#7.1)), CI/CD processes ([CI/CD and Release Process](#7.2)), Lake package manager ([Lake Package Manager](#7.3)), and LSP server architecture ([LSP Server and IDE Support](#7.4)).

---

## Build System Architecture

Lean 4 employs a hybrid build system where CMake orchestrates the overall build, delegating standard library compilation to either Make (via `lean.mk`) or Lake (Lean's native build tool). This design accommodates both bootstrapping requirements and modern package management.

### Build System Interaction

```mermaid
graph TB
    subgraph "Orchestration Space"
        CMake["CMakeLists.txt<br/>(Root Orchestrator)"]
        Stage0["ExternalProject_Add(stage0)"]
        Stage1["ExternalProject_Add(stage1)"]
        Stage2["ExternalProject_Add(stage2)"]
    end

    subgraph "Logic Space"
        StdlibMake["stdlib.make.in<br/>(Makefile Template)"]
        LeanMk["lean.mk.in<br/>(Package Rules)"]
        Lakefile["lakefile.toml.in<br/>(Lake Configuration)"]
    end
    
    subgraph "Code Entities"
        LeanBin["lean executable"]
        LakeBin["lake executable"]
        LeancBin["leanc executable"]
        Olean[".olean files"]
    end
    
    CMake --> Stage0
    Stage0 --> Stage1
    Stage1 --> Stage2
    
    Stage1 -- "delegates to" --> StdlibMake
    StdlibMake -- "USE_LAKE=ON" --> Lakefile
    StdlibMake -- "USE_LAKE=OFF" --> LeanMk
    
    Lakefile --> LakeBin
    LeanMk --> LeanBin
    LeanBin --> Olean
```

**Sources:** [CMakeLists.txt:139-183](), [src/CMakeLists.txt:1-128](), [src/stdlib.make.in:53-91](), [src/lakefile.toml.in:1-11]()

### Build System Responsibilities

| Component | Purpose | Key Configuration |
|-----------|---------|-------------------|
| **CMake** | Top-level orchestration, compiler building, stage management | [CMakeLists.txt](), [src/CMakeLists.txt]() |
| **Make/lean.mk** | Standard library compilation (traditional path) | [src/lean.mk.in](), [src/stdlib.make.in]() |
| **Lake** | Standard library compilation (modern path), package management | [src/lakefile.toml.in]() |

The build system selection is controlled by the `USE_LAKE` CMake option ([src/CMakeLists.txt:116]()):

```cmake
option(USE_LAKE "Use Lake instead of lean.mk for building core libs" ON)
```

**Sources:** [CMakeLists.txt:1-38](), [src/CMakeLists.txt:116-118](), [src/stdlib.make.in:53-61]()

---

## Build Artifacts and File Types

Lean's build process produces several types of artifacts, each serving a specific purpose in the compilation pipeline or development tooling.

### Artifact Types

| File Type | Purpose | Generation |
|-----------|---------|------------|
| **`.olean`** | Compiled Lean modules (object files + metadata) | Produced by `lean` with `-o` flag ([src/lean.mk.in:81]()) |
| **`.ilean`** | IDE metadata (references, declarations, types) | Produced by `lean` with `-i` flag ([src/lean.mk.in:81]()) |
| **`.trace`** | Build traces for incremental compilation | Used by Lake for rebuild decisions ([src/stdlib.make.in:98-107]()) |
| **`.c`** | Generated C code from Lean | Produced via `--c` flag in compiler ([src/lean.mk.in:81]()) |
| **`.o`** / **`.o.export`** | Compiled object files | Produced by `leanc` wrapper ([src/lean.mk.in:108]()) |

**Sources:** [src/lean.mk.in:67-127](), [src/lakefile.toml.in:34-42](), [src/stdlib.make.in:98-107]()

### Library Build Targets

The build system produces both static and shared libraries for the standard library components. On Windows, libraries are split to avoid symbol limits ([src/stdlib.make.in:125-147]()).

```mermaid
graph LR
    subgraph "Static Libs (lib/*.a)"
        InitA["libInit.a.export"]
        StdA["libStd.a.export"]
        LeanA["libLean.a.export"]
        LakeA["libLake.a.export"]
    end
    
    subgraph "Shared Libs (bin/*.so|dll)"
        InitSO["libInit_shared"]
        LeanSO["libleanshared"]
        LakeSO["libLake_shared"]
    end
    
    InitA --> InitSO
    StdA --> InitSO
    LeanA --> LeanSO
    LakeA --> LakeSO
    InitSO --> LeanSO
```

**Sources:** [src/stdlib.make.in:110-158](), [src/lakefile.toml.in:56-104]()

---

## Toolchain Components

The Lean toolchain consists of three primary executables that developers interact with:

### lean - The Compiler

The main Lean compiler binary that processes `.lean` source files and produces compiled artifacts.

**Key Responsibilities:**
- Parsing and elaboration of Lean code
- Type checking and kernel validation
- Code generation via LCNF IR
- Production of `.olean` and `.ilean` files

**Build Configuration:** Defined in [src/shell/CMakeLists.txt](), it depends on `leanshared` and `leanmain` ([src/shell/CMakeLists.txt:41]()).

### lake - The Package Manager

Lean's native build system and package manager, implemented entirely in Lean.

**Key Responsibilities:**
- Dependency resolution and fetching
- Incremental compilation with caching ([src/lakefile.toml.in:21]())
- Multi-package workspace management
- Integration with artifact caches

**Build Target:** The `lake` executable is linked using `LakeMain.c.o.export` ([src/stdlib.make.in:103]()).

### leanc - C Compilation Wrapper

A wrapper script (`leanc.sh`) that invokes the C compiler with appropriate flags for linking against Lean libraries.

**Key Responsibilities:**
- Setting correct include paths for Lean headers
- Linking against Lean runtime libraries (e.g., `libleanrt_initial-exec.a`)
- Managing platform-specific flags like `-shared` or `-Wl,--whole-archive`

**Sources:** [src/stdlib.make.in:12-22](), [src/stdlib.make.in:110-119]()

---

## Build Configuration System

Lean's build system uses CMake as the primary configuration layer, with extensive options for customization.

### Key CMake Options

| Option | Default | Description |
|-----------|---------|-------------|
| `CMAKE_BUILD_TYPE` | Release | Build optimization level ([src/CMakeLists.txt:71]()) |
| `USE_MIMALLOC` | ON | Use mimalloc memory allocator ([src/CMakeLists.txt:111]()) |
| `LLVM` | OFF | Enable LLVM support/backend ([src/CMakeLists.txt:82]()) |
| `MULTI_THREAD` | ON | Enable multi-threading ([src/CMakeLists.txt:78]()) |
| `WFAIL` | ON | Fail build on Lean warnings ([src/CMakeLists.txt:133]()) |

**Sources:** [src/CMakeLists.txt:69-137](), [CMakeLists.txt:9-36]()

### Version Management

Lean's version is defined in `src/CMakeLists.txt` and `stage0/src/CMakeLists.txt`:

```cmake
set(LEAN_VERSION_MAJOR 4)
set(LEAN_VERSION_MINOR 34)
set(LEAN_VERSION_PATCH 0)
```

**Sources:** [src/CMakeLists.txt:10-21](), [stage0/src/CMakeLists.txt:10-21]()

---

## Development Workflow Integration

The build system is designed to support efficient iterative development with minimal rebuild times.

### Common Build Targets

In the `src/stdlib.make.in` file, the following phony targets are defined for parallel builds:
- `Init`: Builds the foundational library.
- `Std`: Builds the standard library.
- `Lean`: Builds the compiler library.
- `Lake`: Builds the package manager.

**Sources:** [src/stdlib.make.in:51-91]()

### Incremental Build Support

1. **Lake Artifact Cache:** Enabled via `USE_LAKE_CACHE` to speed up stage 1 builds ([src/CMakeLists.txt:117]()).
2. **Trace Files:** Lake uses `.trace` files for rebuild decisions ([src/stdlib.make.in:98-107]()).
3. **Thin Archives:** On Windows, `ar rcsT` is used to preserve paths in static libraries ([src/lean.mk.in:149]()).

---

## Cross-References

- **[Multi-Stage Bootstrap](#7.1):** Detailed explanation of the `stage0`, `stage1`, and `stage2` process defined in [CMakeLists.txt:139-183]().
- **[CI/CD and Release Process](#7.2):** GitHub Actions workflows and release strategy.
- **[Lake Package Manager](#7.3):** Detailed Lake configuration and usage as defined in [src/lakefile.toml.in]().
- **[LSP Server and IDE Support](#7.4):** Language Server Protocol implementation and integration.
- **[Performance Benchmarking](#7.5):** Speedcenter and performance testing infrastructure.

---

