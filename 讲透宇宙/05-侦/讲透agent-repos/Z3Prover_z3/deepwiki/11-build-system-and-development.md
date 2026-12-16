<!-- source: DeepWiki mcp.deepwiki.com · repo Z3Prover/z3 · page 11 Build System and Development · fetched 2026-11-19 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [README-CMake.md](README-CMake.md)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [cmake/target_arch_detect.cmake](cmake/target_arch_detect.cmake)
- [cmake/z3_add_component.cmake](cmake/z3_add_component.cmake)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [examples/ml/ml_example.ml](examples/ml/ml_example.ml)
- [examples/python/CMakeLists.txt](examples/python/CMakeLists.txt)
- [scripts/mk_make.py](scripts/mk_make.py)
- [scripts/mk_project.py](scripts/mk_project.py)
- [scripts/mk_util.py](scripts/mk_util.py)
- [scripts/tests/test_update_api.py](scripts/tests/test_update_api.py)
- [scripts/update_api.py](scripts/update_api.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/api/CMakeLists.txt](src/api/CMakeLists.txt)
- [src/api/java/CMakeLists.txt](src/api/java/CMakeLists.txt)
- [src/api/julia/CMakeLists.txt](src/api/julia/CMakeLists.txt)
- [src/api/ml/CMakeLists.txt](src/api/ml/CMakeLists.txt)
- [src/api/ml/z3.ml](src/api/ml/z3.ml)
- [src/api/ml/z3.mli](src/api/ml/z3.mli)
- [src/api/python/CMakeLists.txt](src/api/python/CMakeLists.txt)
- [src/ast/pattern/CMakeLists.txt](src/ast/pattern/CMakeLists.txt)
- [src/opt/CMakeLists.txt](src/opt/CMakeLists.txt)
- [src/opt/opt_lns.cpp](src/opt/opt_lns.cpp)
- [src/opt/opt_lns.h](src/opt/opt_lns.h)
- [src/shell/CMakeLists.txt](src/shell/CMakeLists.txt)

</details>



This document describes Z3's build infrastructure, component system, API generation pipeline, and CI/CD workflows. It covers the build orchestration scripts, component dependency management, cross-platform compilation, and automated testing and packaging infrastructure.

For information about the generated API bindings themselves, see [API Architecture and Language Bindings](#5). For the core solver architecture, see [Core Solver Architecture](#2).

## Build System Overview

Z3 provides two primary build systems: a legacy Python-based build system and a modern CMake-based system. The Python build system (`mk_util.py`, `mk_project.py`, `mk_make.py`) offers fine-grained control and is required for building OCaml bindings. The CMake system is recommended for most use cases and provides better IDE integration.

Both systems share:
- Component-based architecture with explicit dependencies [scripts/mk_project.py:27-102]()
- Cross-platform support (Windows, Linux, macOS, BSD, Emscripten) [scripts/mk_util.py:68-79]()
- Cross-architecture support (x86, x64, ARM64, WASM) [scripts/mk_util.py:83-85]()
- Automated API binding generation [scripts/update_api.py:11-17]()
- Multi-language support (C, C++, Python, Java, .NET, OCaml, Julia, Go, JS) [scripts/mk_util.py:91-97]()

The build infrastructure is maintained by scripts in the `scripts/` directory and uses `update_api.py` to auto-generate language bindings from C API headers.

**Key Components:**
| Component | File | Purpose |
|-----------|------|---------|
| Build Utilities | `mk_util.py` | Compiler detection, platform detection, file operations [scripts/mk_util.py:28-267]() |
| Project Definition | `mk_project.py` | Component hierarchy and dependencies [scripts/mk_project.py:27-109]() |
| Python Build | `mk_make.py` | Entry point for Python build system [scripts/mk_make.py:1-21]() |
| CMake Build | `CMakeLists.txt` | Modern declarative build configuration [CMakeLists.txt:1-163]() |
| API Generator | `update_api.py` | Binding generation from C headers [scripts/update_api.py:117-149]() |

Sources: [scripts/mk_util.py:1-267](), [scripts/mk_project.py:1-109](), [scripts/mk_make.py:1-21](), [CMakeLists.txt:1-163](), [scripts/update_api.py:1-149]()

## Build System Architecture (Python-Based)

```mermaid
graph TB
    subgraph "Build Entry Points"
        MkMake["mk_make.py<br/>Entry point"]
        MkWinDist["mk_win_dist.py<br/>Windows packaging"]
        MkUnixDist["mk_unix_dist.py<br/>Unix packaging"]
    end
    
    subgraph "Core Build Infrastructure"
        MkUtil["mk_util.py<br/>Build utilities"]
        MkProject["mk_project.py<br/>Component definitions"]
        
        subgraph "MkUtil Functions"
            CompilerDetect["Compiler Detection<br/>test_cxx_compiler()<br/>test_c_compiler()"]
            PlatformDetect["Platform Detection<br/>is_windows()<br/>is_linux()<br/>is_osx()"]
            VersionMgmt["Version Management<br/>init_version()<br/>set_version()"]
            TestingFns["Testing Functions<br/>test_cxx_compiler()<br/>test_gmp()"]
        end
        
        subgraph "Component System"
            InitProjectDef["init_project_def()"]
            AddLib["add_lib()<br/>add_exe()<br/>add_dll()"]
        end
    end
    
    subgraph "Build Outputs"
        Makefile["Makefile<br/>(Unix)"]
        VSProj["Visual Studio<br/>Project Files"]
        APIBindings["API Bindings<br/>Generated Code"]
    end
    
    MkMake --> MkUtil
    MkMake --> MkProject
    
    MkUtil --> CompilerDetect
    MkUtil --> PlatformDetect
    MkUtil --> VersionMgmt
    MkUtil --> TestingFns
    
    MkProject --> InitProjectDef
    InitProjectDef --> AddLib
    
    MkMake --> Makefile
    MkMake --> VSProj
    MkMake --> APIBindings
```

The Python build system is orchestrated by `mk_make.py`, which imports `mk_util.py` for build utilities and `mk_project.py` for component definitions. The system performs:

1. **Platform Detection**: [scripts/mk_util.py:143-175]() detects the operating system using helper functions like `is_windows()` and `is_osx()`.
2. **Compiler Detection**: [scripts/mk_util.py:260-275]() tests C++ and C compilers using `test_cxx_compiler()` and `test_c_compiler()`.
3. **Dependency Resolution**: [scripts/mk_project.py:27-102]() explicitly defines the library hierarchy using `add_lib()`.
4. **Build Generation**: Creates Makefiles or Visual Studio projects based on platform configuration.

**Version Management**: [scripts/mk_project.py:10-25]() reads the version from `scripts/VERSION.txt` and initializes it via `init_version()`.

For details, see [Build System Architecture](#11.1).

Sources: [scripts/mk_util.py:143-275](), [scripts/mk_project.py:10-102](), [scripts/mk_make.py:1-21]()

## CMake Build System

```mermaid
graph TB
    subgraph "CMake Entry Points"
        RootCMake["CMakeLists.txt<br/>Root configuration"]
        SrcCMake["src/CMakeLists.txt<br/>Component traversal"]
    end
    
    subgraph "CMake Modules"
        Z3AddComponent["cmake/z3_add_component.cmake<br/>z3_add_component()"]
        GitUtils["cmake/git_utils.cmake<br/>get_git_head_hash()"]
    end
    
    subgraph "Version Management"
        VersionFile["scripts/VERSION.txt<br/>4.15.4.0"]
        GitHash["Git Hash<br/>Z3GITHASH"]
    end
    
    subgraph "Component CMakeLists"
        UtilCMake["src/util/CMakeLists.txt"]
        APICMake["src/api/CMakeLists.txt"]
    end
    
    subgraph "Build Targets"
        LibZ3["libz3<br/>Shared/Static Library"]
        Z3Exe["z3<br/>Command-line tool"]
        Bindings["Language Bindings<br/>Python, Java, .NET, ML"]
    end
    
    RootCMake --> VersionFile
    RootCMake --> Z3AddComponent
    RootCMake --> GitUtils
    
    RootCMake --> SrcCMake
    SrcCMake --> UtilCMake
    SrcCMake --> APICMake
    
    APICMake --> LibZ3
    APICMake --> Z3Exe
    APICMake --> Bindings
```

The CMake build system provides a modern, declarative approach to building Z3. Key features:

**Version Management**: [CMakeLists.txt:6-16]() reads the version from `scripts/VERSION.txt` and sets `Z3_VERSION`. Git integration [CMakeLists.txt:46-106]() optionally includes git hash and description in the version string.

**Build Configuration**: [CMakeLists.txt:126-152]() supports multiple build types including `Debug`, `Release`, and `RelWithDebInfo`.

**Component System**: The `add_subdirectory` calls in `src/CMakeLists.txt` mirror the dependency order in `mk_project.py` [src/CMakeLists.txt:4-79]().

**Library Versioning**: The `libz3` target sets `VERSION` and `SOVERSION` properties for proper shared library naming [src/CMakeLists.txt:126-127]().

For details, see [Build System Architecture](#11.1).

Sources: [CMakeLists.txt:6-152](), [src/CMakeLists.txt:4-127](), [README-CMake.md:1-74]()

## Component System and Dependencies

The component system is defined in `init_project_def()` [scripts/mk_project.py:27-109](). Each component is added using helper functions:

**Component Types**:
- `add_lib(name, deps, path)`: Creates a library component.
- `add_exe(name, deps, exe_name)`: Creates an executable like `z3` shell [scripts/mk_project.py:102]().
- `add_dll(name, deps, path, dll_name)`: Creates a shared library like `libz3` [scripts/mk_project.py:104]().

**Core Component Hierarchy**:

| Layer | Components | Dependencies |
|-------|------------|--------------|
| Foundation | `util`, `polynomial`, `interval` | Minimal [scripts/mk_project.py:29-31]() |
| AST | `ast`, `params`, `rewriter`, `model` | Foundation [scripts/mk_project.py:37-45]() |
| SAT | `sat`, `nlsat` | AST, params [scripts/mk_project.py:48-49]() |
| SMT | `smt`, `sat_smt` | SAT, AST, Model [scripts/mk_project.py:71-73]() |
| Muz (Fixedpoint) | `muz`, `spacer`, `fp` | SMT, SAT, QE [scripts/mk_project.py:83-92]() |
| API | `api`, `api_dll` | Portfolio, Opt, Solver [scripts/mk_project.py:100-104]() |

Sources: [scripts/mk_project.py:27-109]()

## API Generation System

The API generation system is implemented in `update_api.py` [scripts/update_api.py:1-35](). It parses C API header files to generate bindings for multiple languages.

**Type Mapping**: [scripts/update_api.py:75-96]() defines how C types map to Python (`Type2PyStr`), .NET (`Type2Dotnet`), and ML (`Type2ML`).

**Function Metadata**: [scripts/update_api.py:37-44]() uses constants like `IN`, `OUT`, and `IN_ARRAY` to describe parameter directions and types for the generator.

**Language Specific Generation**:
- **Java**: Generates `Native.java` and bridge `Native.cpp` code [src/api/java/CMakeLists.txt:16-34]().
- **ML/OCaml**: Generates native wrappers used in `z3.ml` and `z3.mli` [src/api/ml/z3.ml:13-206]().

For details, see [API Generation System](#11.3).

Sources: [scripts/update_api.py:11-149](), [src/api/java/CMakeLists.txt:16-34](), [src/api/ml/z3.ml:1-206]()

## CI/CD and Testing

Z3 maintains extensive CI/CD pipelines for cross-platform validation and release management.

**Testing Infrastructure**:
- **Native Tests**: The `test` executable [scripts/mk_project.py:103]() exercises core logic.
- **API Examples**: Multi-language examples like `ml_example.ml` [examples/ml/ml_example.ml:27-201]() serve as integration tests.
- **GitHub Actions**: Workflows handle multi-platform builds and testing strategies.

**Release Process**:
- **Release Notes**: Maintained in `RELEASE_NOTES.md` [RELEASE_NOTES.md:1-100]().
- **Artifact Generation**: Packaging scripts for Windows and Unix distributions.

For details, see [CI/CD Pipeline](#11.2).

Sources: [scripts/mk_project.py:103](), [examples/ml/ml_example.ml:1-201](), [RELEASE_NOTES.md:1-100]()

---

