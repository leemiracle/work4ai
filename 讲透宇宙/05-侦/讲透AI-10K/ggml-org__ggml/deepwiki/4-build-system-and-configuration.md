<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/ggml · page 4 Build System and Configuration · fetched 2026-11-19 -->

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [cmake/common.cmake](cmake/common.cmake)
- [include/ggml-webgpu.h](include/ggml-webgpu.h)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ggml-backend-reg.cpp](src/ggml-backend-reg.cpp)
- [src/ggml-cuda/CMakeLists.txt](src/ggml-cuda/CMakeLists.txt)
- [src/ggml-hip/CMakeLists.txt](src/ggml-hip/CMakeLists.txt)
- [src/ggml-musa/CMakeLists.txt](src/ggml-musa/CMakeLists.txt)

</details>



This page provides a high-level overview of GGML's CMake-based build system, backend configuration, compilation options, and release/packaging architecture `[CMakeLists.txt:1-182]`, `[src/CMakeLists.txt:1-195]`. 

GGML uses CMake 3.14+ to support cross-platform compilation, selective hardware acceleration `[CMakeLists.txt:95-103]`, dynamic library loading `[CMakeLists.txt:86-87]`, and fine-grained CPU instruction set targeting `[CMakeLists.txt:154-181]`.

For detailed technical specifications, target hierarchies, compiler flags, and CI/release workflows, refer to the child pages:
- [CMake Structure and Backend Options](#4.1) — Detailed breakdown of CMake targets (`ggml-base`, `ggml`), backend registration helpers, CPU variant generation, and packaging.
- [Release, CI and Packaging Workflows](#4.2) — CI pipelines, release scripts, and automated validation tooling.

---

## CMake Structure and Backend Options

GGML's build configuration centers around root settings in `[CMakeLists.txt:1-182]` and target definitions in `[src/CMakeLists.txt:1-195]`. The build system manages optional hardware backends (CUDA, Metal, Vulkan, SYCL, etc.) either as statically linked components or as dynamically loaded shared modules via `GGML_BACKEND_DL` `[CMakeLists.txt:86-87]`. Build flags and architecture detection logic are handled by shared helper functions defined in `[cmake/common.cmake:1-57]`.

### Backend Registration Architecture

The backend registration mechanism initializes available hardware devices at runtime through the global registry implemented by `ggml_backend_registry` in `[src/ggml-backend-reg.cpp:115-174]`, invoking backend registration functions such as `ggml_backend_cuda_reg()` and `ggml_backend_cpu_reg()`.

Title: "Backend Registration and Initialization Flow"
```mermaid
graph TD
    User["User CMake Flag"] -- "GGML_CUDA=ON" --> CMakeOpt["add_compile_definitions(GGML_USE_CUDA)"]
    CMakeOpt -- "Compiles" --> RegCode["struct ggml_backend_registry in src/ggml-backend-reg.cpp"]
    
    subgraph "Registry Code Space"
        RegCode --> Init["ggml_backend_registry()"]
        Init -- "Calls" --> CudaReg["ggml_backend_cuda_reg()"]
        CudaReg --> Register["register_backend()"]
        Register --> Store["devices vector"]
    end
```
Sources: [CMakeLists.txt:86-103](), [src/CMakeLists.txt:1-195](), [src/ggml-backend-reg.cpp:115-174]()

For details on target definitions, helper functions like `ggml_add_backend_library`, architecture-specific flags, and packaging rules, see [CMake Structure and Backend Options](#4.1).

---

## Release, CI and Packaging Workflows

GGML relies on continuous integration (CI) pipelines, automated packaging scripts, and cross-platform verification to maintain API/ABI compatibility and robust releases across multiple target architectures. Backends like CUDA (`[src/ggml-cuda/CMakeLists.txt:130-133]()`) and HIP (`[src/ggml-hip/CMakeLists.txt:76-79]()`) utilize specialized compilation passes to package compiled libraries cleanly.

### Packaging and Distribution Overview

The build infrastructure supports integration into downstream consumers via generated CMake configuration files, `pkg-config` (`ggml.pc`), and the Swift Package Manager for Apple ecosystems.

Title: "Build Packaging and Distribution Pipeline"
```mermaid
graph LR
    subgraph "Build Outputs"
        Base["ggml-base"]
        Core["ggml"]
        Backends["ggml-cuda / ggml-metal / ggml-cpu"]
    end
    
    subgraph "Packaging Interfaces"
        Base & Core & Backends --> CMakeConfig["find_package(ggml)"]
        Base & Core & Backends --> PkgConfig["ggml.pc"]
        Base & Core & Backends --> SPM["Swift Package Manager"]
    end
```
Sources: [CMakeLists.txt:1-182](), [src/CMakeLists.txt:1-195](), [src/ggml-cuda/CMakeLists.txt:130-133]()

For details on GitHub Actions workflows, test runner scripts, and packaging tooling, see [Release, CI and Packaging Workflows](#4.2).

---

