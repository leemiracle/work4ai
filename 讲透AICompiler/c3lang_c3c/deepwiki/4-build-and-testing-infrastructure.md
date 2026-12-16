<!-- source: DeepWiki mcp.deepwiki.com · repo c3lang/c3c · page 4 Build and Testing Infrastructure · fetched 2026-11-17 -->

# Build and Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [resources/testproject/lib/clib.c3l/manifest.json](resources/testproject/lib/clib.c3l/manifest.json)
- [resources/testproject/lib/clib2.c3l/manifest.json](resources/testproject/lib/clib2.c3l/manifest.json)
- [scripts/tools/ci_tests.sh](scripts/tools/ci_tests.sh)
- [src/utils/file_utils.c](src/utils/file_utils.c)
- [src/utils/lib.h](src/utils/lib.h)
- [src/utils/stringutils.c](src/utils/stringutils.c)

</details>



This page provides a high-level overview of the build system, continuous integration (CI) pipeline, and testing framework used by the C3 compiler (`c3c`). It describes how the project is configured, how builds are automated across platforms, and how the test suite ensures compiler correctness.

## Build System Overview

The C3 compiler utilizes **CMake** as its primary build system. The configuration is centralized in `CMakeLists.txt`, which handles dependency resolution, platform-specific compiler flags, and build target definitions.

```mermaid
graph TD
    subgraph "Build System Entry (CMakeLists.txt)"
        Config["Project Configuration"]
        Deps["Dependency Management"]
        Targets["Build Targets"]
    end

    Config --> |"src/version.h"| Version["COMPILER_VERSION"]
    Deps --> |"FetchContent"| LLVM["LLVM/LLD Libraries"]
    Deps --> |"C3_USE_MIMALLOC"| Mimalloc["Mimalloc Allocator"]

    Targets --> C3C["c3c (Executable)"]
    Targets --> C3RT["c3c_rt (Runtime Libs)"]

    subgraph "Code Entities"
        C3C_Main["src/compiler/compiler.c"]
        BuildOpts["src/build/build_options.c"]
        ProjectConfig["src/build/project.c"]
    end

    C3C -.-> C3C_Main
    C3C -.-> BuildOpts
    C3C -.-> ProjectConfig
```
Sources: [CMakeLists.txt:1-18](), [CMakeLists.txt:100-113](), [src/compiler/compiler.c:21-36](), [src/build/project.c:9-84]()

### Key Build Features
*   **LLVM Integration**: The build system supports LLVM versions 19 through 24, with version 23 as the default [CMakeLists.txt:3-5](). It can automatically download LLVM artifacts for Windows, Linux, and macOS using `C3_FETCH_LLVM` [CMakeLists.txt:117]() and `FetchContent_Declare` [CMakeLists.txt:540-545]().
*   **Optimization Levels**: The compiler's own build can be configured for various optimization settings (O0 to Oz). Internally, the `update_build_target_with_opt_level` function maps these to specific `OptimizationSetting` values, controlling safety levels, function merging, and loop vectorization [src/build/builder.c:178-237]().
*   **Cross-Platform Support**: Specific logic exists for MSVC on Windows, including runtime library selection (`MultiThreaded` vs `MultiThreadedDLL`) and handling of debug symbol formats like DWARF-3 on non-Windows platforms [CMakeLists.txt:59-98]().
*   **Linker Selection**: The build system and compiler support multiple linkers, including a built-in linker, system `cc`, or custom paths [src/build/project.c:33-33]().

For details on how to build the compiler manually, see [Building from Source](#1.2).

## CI/CD Pipeline

The C3 project uses **GitHub Actions** for its CI/CD pipeline. The workflow is defined to trigger on pushes to major branches and pull requests, excluding documentation-only changes [ .github/workflows/main.yml:1-17]().

### Platform Matrix
The pipeline executes a comprehensive matrix of builds:
*   **Windows**: MSVC-based builds on `windows-2025` and MSYS2/MinGW environments, including `x64` and `aarch64` architectures [ .github/workflows/main.yml:31-199]().
*   **Linux**: Ubuntu-based builds, including specialized QEMU tests for RISC-V targets [ .github/workflows/main.yml:202-246]().
*   **Artifact Management**: The pipeline uses `scripts/tools/package_build.sh` to bundle the compiler executable into zip or tar archives [ .github/workflows/main.yml:83-84]().

For details, see [CI/CD Pipeline](#4.1).

## Testing Framework

The C3 compiler features an integrated testing infrastructure that handles unit tests, compiler fragments, and regression tests.

```mermaid
graph LR
    subgraph "Test Execution"
        Cmd["c3c command"] --> |"COMMAND_COMPILE_TEST"| Unit["Unit Tests"]
        Cmd --> |"COMMAND_TEST"| Suite["Test Suite (.c3t)"]
    end

    subgraph "Code Logic"
        Builder["src/build/builder.c"]
        CompilerMain["src/compiler/compiler.c"]
        LinkerLogic["src/compiler/linker.c"]
    end

    Unit --> Builder
    Suite --> LinkerLogic
    Builder --> CompilerMain
```
Sources: [src/build/build.h:22-48](), [src/build/builder.c:110-123](), [src/compiler/compiler.c:75-86]()

### Test Categories
1.  **Unit Tests**: Internal compiler logic tests, often invoked via `c3c compile-test` or `c3c unit-test` [src/build/build.h:28-43]().
2.  **Test Fragments (`.c3t`)**: Specialized C3 files containing code fragments used to verify specific language features. These are recognized as a standard C3 source suffix [src/compiler/compiler.c:36-36]().
3.  **Benchmark Infrastructure**: Performance tracking for compiler passes (init, parsing, sema, codegen, link) [src/compiler/compiler.c:29-34]().
4.  **Project Management Testing**: The infrastructure verifies that `project.json` configurations (like `targets`, `dependencies`, and `c-sources`) are correctly parsed by the `Builder` [src/build/project.c:89-116](). The `scripts/tools/ci_tests.sh` script includes tests for `c3c init` and `c3c vendor-fetch` commands, demonstrating project setup and dependency management [scripts/tools/ci_tests.sh:145-177]().

For details, see [Test Suite Organization](#4.2).

## Build and Target Utilities

The codebase includes several utility modules to support the build and test infrastructure:
*   **`file_utils.c`**: Handles cross-platform path manipulation, directory recursion, and file I/O, including functions like `dir_make_temp_dir` for creating temporary directories for isolated test environments [src/utils/file_utils.c:86-151]().
*   **`linker.c`**: Manages the invocation of system linkers (like MSVC `link.exe` or LLVM `lld`) and the assembly of complex linker arguments for different architectures [src/compiler/linker.c:33-51]().
*   **`target.c`**: Provides CPU feature detection for x86, ARM, AArch64, RISC-V, and WASM [src/compiler/target.c:37-107]().
*   **`build_options.c`**: Implements the command-line interface for the compiler, defining all supported commands and flags [src/build/build_options.c:50-114]().

Sources: [src/utils/file_utils.c:1-200](), [src/compiler/linker.c:1-50](), [src/compiler/target.c:1-107](), [src/build/build_options.c:1-114]()

---

