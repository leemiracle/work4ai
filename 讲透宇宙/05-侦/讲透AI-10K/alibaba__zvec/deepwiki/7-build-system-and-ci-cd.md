<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/zvec · page 7 Build System and CI/CD · fetched 2026-11-19 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/01-ci-pipeline.yml](.github/workflows/01-ci-pipeline.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/bazel.cmake](cmake/bazel.cmake)
- [cmake/version.cmake](cmake/version.cmake)
- [examples/c++/CMakeLists.txt](examples/c++/CMakeLists.txt)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ailego/CMakeLists.txt](src/ailego/CMakeLists.txt)
- [src/ailego/math/inner_product_matrix_fp16_avx.cc](src/ailego/math/inner_product_matrix_fp16_avx.cc)
- [src/ailego/math/inner_product_matrix_fp16_avx512fp16.cc](src/ailego/math/inner_product_matrix_fp16_avx512fp16.cc)
- [src/ailego/math/inner_product_matrix_fp32_sse.cc](src/ailego/math/inner_product_matrix_fp32_sse.cc)
- [src/ailego/math/mips_euclidean_distance_matrix_fp32_sse.cc](src/ailego/math/mips_euclidean_distance_matrix_fp32_sse.cc)
- [src/binding/CMakeLists.txt](src/binding/CMakeLists.txt)
- [src/binding/c/CMakeLists.txt](src/binding/c/CMakeLists.txt)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)

</details>



This section provides an overview of the infrastructure used to build, package, and distribute the `zvec` engine. The system is designed to handle a complex C++ core with SIMD optimizations, provide Python bindings via `pybind11`, and ensure cross-platform compatibility across Linux (x86_64/ARM64), macOS (ARM64), Windows (x64), and mobile/embedded platforms like Android, iOS, and RISC-V.

## Architecture Overview

The `zvec` build and distribution pipeline bridges high-performance C++ code with the Python ecosystem. It uses CMake as the primary build engine, augmented by a Bazel-like macro layer for target definition, and `scikit-build-core` for Python integration.

### Build and Distribution Flow

The following diagram illustrates the relationship between source code entities (`CPP`, `PY`, `CM`, `PJ`, `MAP`), build system components (`BZ`, `SK`, `CBW`, `PB`), and generated artifacts (`BIN`, `WHL`, `SO`, `C_API`):

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        CPP["C++ Source src/"]
        PY["Python Source python/zvec/"]
        CM["CMakeLists.txt"]
        PJ["pyproject.toml"]
        MAP["exports.map / exports.mac"]
    end

    subgraph "Build_System"
        BZ["bazel.cmake macros"]
        SK["scikit-build-core"]
        CBW["cibuildwheel"]
        PB["pybind11_add_module"]
    end

    subgraph "Artifacts"
        BIN["Binary Tools local_builder, bench"]
        WHL["Python Wheels .whl"]
        SO["_zvec.so / .dylib / .pyd"]
        C_API["zvec_c_api"]
    end

    CPP --> BZ
    CM --> BZ
    BZ --> BIN
    BZ --> C_API
    
    PY --> SK
    PJ --> SK
    MAP --> PB
    SK --> CBW
    CBW --> WHL
    SO -- "Bundled_in" --> WHL
    PB --> SO
```

This diagram shows C++ and Python source repositories feeding into CMake with Bazel-like macros and `scikit-build-core`, resulting in native binaries, shared libraries, and Python wheel packages.

Sources: [CMakeLists.txt:8-112](), [src/binding/c/CMakeLists.txt:52-55](), [cmake/bazel.cmake:14-130]()

---

## CMake Build System

The core C++ engine and tools are managed by CMake, enhanced by a custom macro layer defined in `cmake/bazel.cmake` that models Bazel-style targets. This design simplifies managing multiple internal libraries, subprojects, and targets with consistent compiler flags and dependencies.

### Key Build Features

- **Bazel-like Macros for Target Definitions:**  
  The macros `cc_library`, `cc_binary`, `cc_test`, `cc_proto_library` (among others) encapsulate C++ and CUDA compilation, linking, headers, and dependencies into concise target declarations [cmake/bazel.cmake:14-133]().

- **Hardware Feature Detection and Compile Flags:**  
  The build system auto-detects CPU capabilities (e.g., SSE, AVX2, AVX512, AVX512FP16 for x86_64; NEON for ARM) and applies related `-march` or MSVC `/arch` compiler flags per file or submodule to produce optimized SIMD kernels [CMakeLists.txt:109-112](), [src/ailego/CMakeLists.txt:20-117]().

- **Conditional Compilation for Algorithm Support:**  
  Support for algorithms like RaBitQ and DiskANN is toggled based on CPU/OS detection, filtering out unsupported architecture files [src/core/CMakeLists.txt:33-50](). The `ZVEC_ON_MUSL` flag is also detected to adjust for smaller stack sizes on musl libc [CMakeLists.txt:59-70](), affecting memory allocation in sparse vector operations [src/ailego/math/inner_product_matrix_fp32_sse.cc:169-176](), [src/ailego/math/inner_product_matrix_fp16_avx.cc:169-176]().

- **Shared Library and Static Library Configuration:**  
  Options control whether the build outputs single all-in-one shared libraries (`libzvec.so`) or static component libraries [src/CMakeLists.txt:18-171](). The C API library `zvec_c_api` is built as a shared library and can statically link internal `zvec` components [src/binding/c/CMakeLists.txt:52-55]().

- **MSVC Compilation Defaults:**  
  On Windows, the build uses `/Z7` embedded debug info instead of `/Zi` to improve compatibility with `sccache`, alongside warning suppressions for cleaner build logs [CMakeLists.txt:10-40]().

For full details on toggles, hardware detection, and all CMake macros, see the child page [CMake Build Configuration](#7.1).

Sources: [CMakeLists.txt:1-137](), [cmake/bazel.cmake:1-133](), [src/ailego/CMakeLists.txt:20-117](), [src/CMakeLists.txt:18-171](), [src/binding/c/CMakeLists.txt:52-55]()

---

## Third-Party Dependencies

The project vendor-manages third-party dependencies under the `thirdparty/` directory using submodules and CMake's `ExternalProject_Add`. Managed components include Apache Arrow, RocksDB, antlr4, lz4, CRoaring, FastPFOR (with SIMDe/RISC-V patches), snowball stemmer codegen, cppjieba, utf8proc, yaml-cpp, googletest, glog, gflags, magic_enum, and RaBitQ-Library.

Dependencies are patched for compatibility and performance, and integration is controlled via CMake options to balance build reproducibility with modern C++ standards and ABI compatibility.

For detailed third-party dependency management and patching strategies, see [Third-Party Dependencies](#7.2).

Sources: [CMakeLists.txt:1-137]()

---

## Python Packaging and Wheel Distribution

`zvec` integrates with the Python packaging ecosystem via `scikit-build-core`, which uses CMake machinery for native extension compilation plus standardized setup via `pyproject.toml`.

- **Scikit-build-core and cibuildwheel:**  
  The Python package build pipeline supports multiple Python versions and platforms (Linux x86_64/ARM64, manylinux/musllinux, macOS ARM64, and Windows AMD64). `cibuildwheel` standardizes cross-platform wheel building with appropriate ABI tags and auditwheel fixes for Linux compatibility [src/binding/python/CMakeLists.txt:38-79]().

- **Versioning and Symbol Visibility:**  
  Linking uses linker version scripts (`exported_symbols_cpp.lds` on Linux, `exported_symbols_cpp.txt` on macOS) for symbol control, reducing final binary size and hiding internal symbols [src/CMakeLists.txt:152-167](). On musl libc environments, static linking of libstdc++ and libgcc is employed [src/CMakeLists.txt:121-143]().

- **Smoke Tests Post-Publish:**  
  After deployment, separate smoke tests ensure the wheel imports correctly and passes basic API version checks across different environments [.github/cmake/sdk-smoke/smoke.c:1-22](), [.github/cmake/sdk-smoke/CMakeLists.txt:1-64]().

For comprehensive Python packaging details, see [Python Packaging and Wheel Distribution](#7.3).

Sources: [src/binding/python/CMakeLists.txt:38-79](), [src/CMakeLists.txt:121-167]()

---

## CI/CD Pipelines

`zvec` employs GitHub Actions workflows for continuous integration, testing, and automated package release processes. The pipeline spans multiple OSes and architectures, including Linux, macOS, Windows, Android, iOS, and RISC-V cross-compilation.

### Pipeline Overview

- **Main Build and Test:**  
  The main CI pipeline, defined in `.github/workflows/01-ci-pipeline.yml`, orchestrates builds and tests across platforms including macOS, Linux, Windows, Android, iOS, and musllinux [01-ci-pipeline.yml:55-142]().
- **Nightly Coverage Reports & Quality Gates:**  
  Nightly jobs generate coverage reports via Codecov [.github/workflows/nightly_coverage.yml:1-102](), while `lint` and `clang-tidy` jobs act as automated PR quality gates [01-ci-pipeline.yml:39-53]().

### CI Workflow Coordination Diagram

```mermaid
graph TD
    subgraph "Triggers"
        PUSH["Push_to_main"]
        PR["Pull_Request"]
        SCHED["Nightly_Schedule"]
        WD["Workflow_Dispatch"]
    end

    subgraph "Quality_Gates"
        LINT_WF["02-lint-check.yml"]
        CLANG_TIDY_WF["clang_tidy.yml"]
        COV_WF["nightly_coverage.yml"]
        CMAKE_SUB_WF["08-cmake-subproject-integration.yml"]
    end

    subgraph "Build_&_Test_Matrix"
        MACOS_LINUX_BUILD["03-macos-linux-build.yml"]
        WINDOWS_BUILD["05-windows-build.yml"]
        ANDROID_BUILD["04-android-build.yml"]
        IOS_BUILD["06-ios-build.yml"]
        MUSLLINUX_BUILD["09-musllinux-build.yml"]
    end

    subgraph "Artifacts_&_Reports"
        CODECOV["Codecov_Upload"]
        WHEELS["Python_Wheels"]
        SUBPROJECT_BIN["Subproject_Examples"]
    end

    PUSH --> LINT_WF
    PR --> LINT_WF
    PUSH --> CLANG_TIDY_WF
    PR --> CLANG_TIDY_WF

    LINT_WF --> MACOS_LINUX_BUILD
    CLANG_TIDY_WF --> MACOS_LINUX_BUILD

    LINT_WF --> WINDOWS_BUILD
    CLANG_TIDY_WF --> WINDOWS_BUILD

    LINT_WF --> ANDROID_BUILD
    CLANG_TIDY_WF --> ANDROID_BUILD

    LINT_WF --> IOS_BUILD
    CLANG_TIDY_WF --> IOS_BUILD

    LINT_WF --> MUSLLINUX_BUILD
    CLANG_TIDY_WF --> MUSLLINUX_BUILD

    SCHED --> COV_WF
    COV_WF --> CODECOV
    SCHED --> CMAKE_SUB_WF
    CMAKE_SUB_WF --> SUBPROJECT_BIN

    WD --> WHEELS
```

For a detailed description of the workflows, matrix build configurations, and quality gates, see [CI Pipelines and Code Quality](#7.4).

Sources: [.github/workflows/01-ci-pipeline.yml:39-141]()

---

## Child Pages

| Section | Title | Description |
|---|---|---|
| 7.1 | [CMake Build Configuration](#7.1) | Detailed build macros, hardware flags, shared/static library targets, and versioning. |
| 7.2 | [Third-Party Dependencies](#7.2) | Management of thirdparty submodules, patches, and integration strategy. |
| 7.3 | [Python Packaging and Wheel Distribution](#7.3) | Python integration via scikit-build-core, cibuildwheel, symbol visibility, and packaging.|
| 7.4 | [CI Pipelines and Code Quality](#7.4) | GitHub Actions workflows for cross-platform builds, tests, coverage, linting, and releases.|

---

