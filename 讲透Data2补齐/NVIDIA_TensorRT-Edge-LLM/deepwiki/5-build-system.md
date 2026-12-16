<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-Edge-LLM · page 5 Build System · fetched 2026-11-22 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)

</details>



This document provides a comprehensive high-level overview of the CMake-based build system for `tensorrt_edgellm_sdk` [CMakeLists.txt:31-34](). The build system manages project configuration, C++17 and CUDA standards enforcement, dependency resolution, cross-compilation for edge platforms, and target generation.

For deep technical details, refer to the child pages:
- [CMake Configuration](#5.1)
- [Cross-Compilation for ARM64](#5.2)
- [Dependencies Management](#5.3)
- [Build Targets](#5.4)
- [Packaging and Distribution](#5.5)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    A["RootBuildProject"] --> B["CrossCompilationSetup"]
    B --> C["DependencyResolver"]
    C --> D["TargetGenerator"]
    end

    subgraph "CodeEntitySpace"
    A --> E["CMakeLists.txt:tensorrt_edgellm_sdk"]
    B --> F["cmake/aarch64_linux_toolchain.cmake"]
    C --> G["CMakeLists.txt:CUDAToolkit"]
    D --> H["cpp/CMakeLists.txt:edgellmCore"]
    end
```
**Sources:** [CMakeLists.txt:1-191]()

## 5.1 CMake Configuration

The root `CMakeLists.txt` initializes the project `tensorrt_edgellm_sdk` at version `0.11.1` [CMakeLists.txt:31-34]() and configures C++17 and CUDA standards [CMakeLists.txt:40-43](). It exposes configuration options such as `EDGELLM_PYTHON_ONLY_WHEEL` [CMakeLists.txt:18-19](), `BUILD_UNIT_TESTS` [CMakeLists.txt:90](), and `ENABLE_CUTEDSL_MODULE_TEST_HOOK` [CMakeLists.txt:91-92]().

Helper macros like `set_ifndef` [CMakeLists.txt:98-103]() and `add_cross_build_link_options` [CMakeLists.txt:105-121]() handle fallback defaults and cross-compilation link paths. Warning flags are strictly enforced via `-Wall -Werror` on Linux [CMakeLists.txt:51-53]() and `/W4` on MSVC [CMakeLists.txt:47](), alongside platform-specific QNX warning suppressions via `edgellm_apply_qnx_warning_suppressions` [CMakeLists.txt:61-82]().

For detailed documentation on configuration variables, root structure, and build flags, see [CMake Configuration](#5.1).

**Sources:** [CMakeLists.txt:16-121]()

## 5.2 Cross-Compilation for ARM64

When targeting edge platforms such as Jetson and DRIVE systems, the build system invokes cross-compilation toolchains configured via `EMBEDDED_TARGET` [CMakeLists.txt:161-163](). Target platforms include `auto-thor`, `jetson-thor`, `jetson-orin`, and `gb10`. 

Platform-specific adaptations—such as `TRT_EDGELLM_CUDA_LIBRARY_T_COMPAT` for `jetson-orin` [CMakeLists.txt:161-163]() and stub directory linking via `add_cross_build_link_options` [CMakeLists.txt:105-121]—ensure proper compilation against target sysroots.

For architecture-specific toolchain setups and target flags, see [Cross-Compilation for ARM64](#5.2).

**Sources:** [CMakeLists.txt:105-121](), [CMakeLists.txt:161-163]()

## 5.3 Dependencies Management

External dependencies are located and integrated through standard CMake finder modules and custom scripts. These include the CUDA Toolkit (`CUDA_CTK_VERSION` defaulting to `12.8` [CMakeLists.txt:138](), with `CUDA_DIR` [CMakeLists.txt:139]()), TensorRT, NVRTC, ONNX parser, xgrammar, and third-party libraries. 

The build system handles CUDA architecture presets (`CMAKE_CUDA_ARCHITECTURES`) automatically based on the detected CUDA Toolkit version, supporting Ampere, Ada Lovelace, and Blackwell architectures (`80;86;89;90;100a;120`) [CMakeLists.txt:142-157]().

For detailed instructions on managing external libraries and finding CUDA/TensorRT packages, see [Dependencies Management](#5.3).

**Sources:** [CMakeLists.txt:123-191]()

## 5.4 Build Targets

The project builds several core static libraries (`edgellmCore`, `edgellmKernels`, `edgellmBuilder`), shared plugins (`NvInfer_edgellm_plugin.so`), executables, and optional unit tests [CMakeLists.txt:90](). 

It also supports CuTe DSL artifact generation (controlled via `ENABLE_CUTE_DSL`) and experimental model compilation via the `BUILD_EXPERIMENTAL_MODELS` flag.

```mermaid
graph TB
    subgraph "TargetArchitecture"
    RT["tensorrt_edgellm_sdk"] --> CORE["edgellmCore"]
    RT --> KERNELS["edgellmKernels"]
    RT --> BUILDER["edgellmBuilder"]
    RT --> PLUGIN["NvInfer_edgellm_plugin"]
    end

    subgraph "CodeSymbols"
    CORE -->|DefinedIn| C1["cpp/core/"]
    KERNELS -->|DefinedIn| C2["cpp/kernels/"]
    BUILDER -->|DefinedIn| C3["cpp/builder/"]
    PLUGIN -->|DefinedIn| C4["cpp/plugins/"]
    end
```
**Sources:** [CMakeLists.txt:31-34]()

For a complete breakdown of libraries, executables, test targets, and flag combinations, see [Build Targets](#5.4).

**Sources:** [CMakeLists.txt:31-34]()

## 5.5 Packaging and Distribution

The `packaging/` directory houses scripts, Dockerfiles, and packaging metadata (including `MANIFEST.in` and Python wheel construction via `wheellib`) to bundle the compiled binaries, plugins, and Python frontend into redistributable release artifacts.

For details on packaging pipelines, Docker environments, and wheel generation, see [Packaging and Distribution](#5.5).

**Sources:** [CMakeLists.txt:1-191]()

---

