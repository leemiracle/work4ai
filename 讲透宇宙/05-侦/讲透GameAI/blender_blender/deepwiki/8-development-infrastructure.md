<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 8 Development Infrastructure · fetched 2026-11-12 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitea/CODEOWNERS
- CMakeLists.txt
- build_files/cmake/macros.cmake
- build_files/cmake/platform/platform_apple.cmake
- build_files/cmake/platform/platform_unix.cmake
- build_files/cmake/platform/platform_win32.cmake
- build_files/cmake/testing.cmake
- intern/cycles/CMakeLists.txt
- intern/cycles/device/CMakeLists.txt
- intern/cycles/kernel/device/cpu/CMakeLists.txt
- intern/cycles/kernel/device/cpu/kernel_arch_impl.h
- intern/cycles/kernel/device/gpu/parallel_active_index.h
- intern/cycles/kernel/device/gpu/parallel_sorted_index.h
- intern/cycles/kernel/device/metal/context_end.h
- intern/cycles/kernel/device/oneapi/CMakeLists.txt
- intern/cycles/kernel/device/oneapi/context_begin.h
- intern/cycles/kernel/device/oneapi/context_end.h
- intern/cycles/kernel/image.h
- intern/cycles/kernel/util/image.h
- intern/draco_bridge/CMakeLists.txt
- intern/meshoptimizer_bridge/CMakeLists.txt
- intern/meshoptimizer_bridge/intern/common.cpp
- intern/meshoptimizer_bridge/intern/common.h
- intern/meshoptimizer_bridge/intern/decoder.cpp
- intern/meshoptimizer_bridge/intern/decoder.h
- intern/meshoptimizer_bridge/intern/encoder.cpp
- intern/meshoptimizer_bridge/intern/encoder.h
- intern/opensubdiv/CMakeLists.txt
- scripts/addons_core/io_scene_gltf2/blender/imp/draco_compression_extension.py
- scripts/addons_core/io_scene_gltf2/io/com/library.py
- scripts/addons_core/io_scene_gltf2/io/exp/draco.py
- source/blender/python/intern/CMakeLists.txt
- source/creator/CMakeLists.txt
- source/creator/creator_intern.h
- source/creator/creator_signals.cc
- tests/CMakeLists.txt
- tests/python/modules/test_utils.py

</details>



This page documents Blender's development infrastructure, including the CMake build system, Python-based testing framework, UI simulation testing, build-time tools, and documentation generation. 

As a parent page, this section provides a high-level overview. For detailed technical information, refer to the following child pages:
- [Testing Framework](#8.1) — Detailed documentation on the Python-based testing infrastructure, UI simulation tests, render regression tests, performance benchmarks, and CMake test orchestration.
- [Build System and Tools](#8.2) — In-depth guide to CMake build configuration, platform files, precompiled libraries, and development utilities in `tools/`.
- [Documentation and Localization](#8.3) — Coverage of Python API documentation generation (`sphinx_doc_gen`), Doxygen configuration, and translation catalogs.

---

## Build System Architecture

Blender uses CMake as its primary build system orchestrator, with specialized platform files for Windows, Linux, and macOS to handle compiler checks and external dependency paths.

### CMake Build Organization

The build system starts from the root `CMakeLists.txt`, which establishes global policies, minimum toolchain requirements, and prohibits in-source builds to prevent `CMakeCache.txt` pollution [CMakeLists.txt:11-30](). Common path manipulation, target inclusion, and compiler wrappers are defined in `build_files/cmake/macros.cmake` [build_files/cmake/macros.cmake:9-224]().

**Natural Language to Code Entity Space: Build System Orchestration**

```mermaid
graph TB
    Root["Root Configuration<br/>'CMakeLists.txt'"]
    Macros["Macro Library<br/>'macros.cmake'"]
    
    subgraph "Platform Specifics"
        Win["'platform_win32.cmake'"]
        Unix["'platform_unix.cmake'"]
        Apple["'platform_apple.cmake'"]
    end

    subgraph "Core Build Targets"
        Creator["Creator Executable<br/>'source/creator/CMakeLists.txt'"]
        Testing["Testing Orchestration<br/>'build_files/cmake/testing.cmake'"]
    end

    Root --> Macros
    Root --> Win
    Root --> Unix
    Root --> Apple
    
    Win --> Creator
    Unix --> Creator
    Apple --> Creator
    Root --> Testing
```

**Sources:** [CMakeLists.txt:11-30](), [build_files/cmake/macros.cmake:9-224](), [source/creator/CMakeLists.txt:1-150]()

### Platform Support and Compiler Requirements
Blender enforces strict compiler versions across all platforms to support modern C++ standards:
*   **GCC**: Minimum version 14.0.0 [CMakeLists.txt:104-110]().
*   **Clang**: Minimum version 17.0 (excluding Apple Clang) [CMakeLists.txt:117-124]().
*   **MSVC**: Minimum Visual Studio 2019 (16.9.16) [CMakeLists.txt:131-139](), with Windows builds requiring MSVC 2022 17.14.14 or newer [build_files/cmake/platform/platform_win32.cmake:42-46](), and ARM64 requiring VS2022 17.14.23+ [build_files/cmake/platform/platform_win32.cmake:50-71]().

**Sources:** [CMakeLists.txt:104-139](), [build_files/cmake/platform/platform_win32.cmake:42-71]()

---

## Testing Framework

Blender's test suite integrates CTest with Python-based test runners to execute unit tests, regression tests, and interactive UI simulations.

**Natural Language to Code Entity Space: Testing Orchestration**

```mermaid
graph LR
    TestingCMake["'build_files/cmake/testing.cmake'"]
    
    subgraph "Test Execution Entities"
        BSE["blender_test_set_envvars()"]
        BSG["blender_src_gtest_ex()"]
        BAC["blender_add_ctests()"]
    end

    subgraph "Validation Outputs"
        ASAN["ASAN/LSAN Options"]
        Cov["Code Coverage Profiles"]
    end

    TestingCMake --> BSE
    TestingCMake --> BSG
    TestingCMake --> BAC
    
    BSE --> ASAN
    BSE --> Cov
```

For full details on test categories, UI simulation pipelines, and sandbox orchestration, see [Testing Framework](#8.1).

**Sources:** [build_files/cmake/testing.cmake:1-167]()

---

## Build-Time Tools and Generation

The build system relies on several standalone generators and utilities to process assets and generate bindings:
*   **makesdna / makesrna**: Parse C headers to construct data structures for `.blend` serialization and expose types to the `bpy` Python API.
*   **Build Information**: `source/creator/CMakeLists.txt` configures a custom target that embeds build metadata, Git hashes, and compilation flags into `buildinfo.h` [source/creator/CMakeLists.txt:184-213]().

For detailed coverage of build utilities, dependency management via precompiled `lib/` packages, and maintenance tools in `tools/`, see [Build System and Tools](#8.2).

**Sources:** [source/creator/CMakeLists.txt:184-213]()

---

## Documentation and Localization

Blender provides automated generation tools for the Python API reference and manages translation catalogs for internationalization.

*   **Python API Docs**: Generated via Sphinx extensions located in `doc/python_api`.
*   **Localization**: Uses GNU gettext `.po` files located in `locale/` extracted via translation utilities.

For comprehensive instructions on generating documentation and updating translation templates, see [Documentation and Localization](#8.3).

---

## Related Child Pages
*   [Testing Framework](#8.1) — Detailed documentation on Python tests, UI simulation, and test orchestration.
*   [Build System and Tools](#8.2) — Deep dive into CMake configuration, platform files, and build-time utilities.
*   [Documentation and Localization](#8.3) — Overview of Python API doc generation and translation workflows.

Sources: [CMakeLists.txt:1-140](), [build_files/cmake/macros.cmake:9-224](), [build_files/cmake/platform/platform_win32.cmake:40-75](), [build_files/cmake/testing.cmake:1-167](), [source/creator/CMakeLists.txt:1-215]().

---

