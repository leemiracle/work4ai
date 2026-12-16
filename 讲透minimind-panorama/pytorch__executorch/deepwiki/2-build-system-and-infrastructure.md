<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/executorch · page 2 Build System and Infrastructure · fetched 2026-11-26 -->

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bandit.yaml](.bandit.yaml)
- [.ci/scripts/test-native.sh](.ci/scripts/test-native.sh)
- [.ci/scripts/test_native_llm_runner.py](.ci/scripts/test_native_llm_runner.py)
- [.ci/scripts/tests/test_torch_cpu_library_cmake.py](.ci/scripts/tests/test_torch_cpu_library_cmake.py)
- [.ci/scripts/wheel/test_clean_install.py](.ci/scripts/wheel/test_clean_install.py)
- [.ci/scripts/wheel/test_cpp_sdk.py](.ci/scripts/wheel/test_cpp_sdk.py)
- [.ci/scripts/wheel/test_cuda_linux.py](.ci/scripts/wheel/test_cuda_linux.py)
- [.ci/scripts/wheel/test_shared_libraries.py](.ci/scripts/wheel/test_shared_libraries.py)
- [.github/workflows/test-native.yml](.github/workflows/test-native.yml)
- [.lintrunner.toml](.lintrunner.toml)
- [.mypy.ini](.mypy.ini)
- [CMakeLists.txt](CMakeLists.txt)
- [backends/native/README.md](backends/native/README.md)
- [backends/native/examples/CMakeLists.txt](backends/native/examples/CMakeLists.txt)
- [backends/native/examples/hf_llm/runtime/CMakeLists.txt](backends/native/examples/hf_llm/runtime/CMakeLists.txt)
- [backends/native/examples/vision/BUCK](backends/native/examples/vision/BUCK)
- [backends/native/examples/vision/CMakeLists.txt](backends/native/examples/vision/CMakeLists.txt)
- [backends/native/examples/vision/ClassificationRunner.cpp](backends/native/examples/vision/ClassificationRunner.cpp)
- [backends/native/examples/vision/ClassificationRunner.h](backends/native/examples/vision/ClassificationRunner.h)
- [backends/native/examples/vision/run_classification.cpp](backends/native/examples/vision/run_classification.cpp)
- [backends/native/examples/vision/run_classification_cpu.cpp](backends/native/examples/vision/run_classification_cpu.cpp)
- [backends/native/examples/vision/run_classification_ggml_cpu.cpp](backends/native/examples/vision/run_classification_ggml_cpu.cpp)
- [backends/qualcomm/CMakeLists.txt](backends/qualcomm/CMakeLists.txt)
- [codegen/tools/CMakeLists.txt](codegen/tools/CMakeLists.txt)
- [codegen/tools/selective_build.cpp](codegen/tools/selective_build.cpp)
- [codegen/tools/selective_build.pyi](codegen/tools/selective_build.pyi)
- [docs/source/using-executorch-cpp.md](docs/source/using-executorch-cpp.md)
- [examples/qualcomm/oss_scripts/mobilevit_v2.py](examples/qualcomm/oss_scripts/mobilevit_v2.py)
- [examples/qualcomm/scripts/mobilebert_fine_tune.py](examples/qualcomm/scripts/mobilebert_fine_tune.py)
- [extension/llm/custom_ops/CMakeLists.txt](extension/llm/custom_ops/CMakeLists.txt)
- [extension/llm/runner/CMakeLists.txt](extension/llm/runner/CMakeLists.txt)
- [extension/training/CMakeLists.txt](extension/training/CMakeLists.txt)
- [install_executorch.py](install_executorch.py)
- [profiler/parse_profiler_results.py](profiler/parse_profiler_results.py)
- [profiler/profiler_results_cli.py](profiler/profiler_results_cli.py)
- [pyproject.toml](pyproject.toml)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-lintrunner.txt](requirements-lintrunner.txt)
- [setup.py](setup.py)
- [tools/cmake/Codegen.cmake](tools/cmake/Codegen.cmake)
- [tools/cmake/Utils.cmake](tools/cmake/Utils.cmake)
- [tools/cmake/executorch-config.cmake](tools/cmake/executorch-config.cmake)
- [tools/cmake/executorch-wheel-config.cmake](tools/cmake/executorch-wheel-config.cmake)
- [tools/cmake/preset/default.cmake](tools/cmake/preset/default.cmake)
- [tools/cmake/preset/pybind.cmake](tools/cmake/preset/pybind.cmake)
- [util/python_profiler.py](util/python_profiler.py)

</details>



## Purpose and Scope

This document describes the CMake-based build system for ExecuTorch, covering the configuration, compilation, and installation of core runtime libraries, kernel libraries, backend delegates, extensions, and Python bindings. The build system orchestrates schema generation, selective builds for binary size optimization, and manages dependencies across multiple third-party libraries.

For detailed information on specific subsystems, see the following child pages:
- **[CMake Configuration and Targets](#2.1)**: Deep dive into the root `CMakeLists.txt` structure, build flags, and library targets.
- **[Kernel Libraries and Selective Build](#2.2)**: Details on portable/optimized kernels and the operator filtering system.
- **[Schema Generation and FlatBuffers](#2.3)**: Documentation of the FlatBuffers compilation pipeline and program schema.
- **[Python Bindings and Dependencies](#2.4)**: Explanation of `pybind11` integration and PyTorch dependency management.
- **[Buck2 and Shim Build Layer](#2.5)**: Documentation of Buck2 integration, shim macros, and parallel build targets.

---

## CMake Build System Architecture

### Root Build Orchestration

The ExecuTorch build system is anchored by `CMakeLists.txt` [CMakeLists.txt:1-221](), which orchestrates compilation of all components. The system requires CMake 3.24+ and defaults to C++17 [CMakeLists.txt:48-131](). It supports cross-compilation for various processors including Hexagon [CMakeLists.txt:89-96](). The build utilizes `ccache` when available to speed up compilation cycles [tools/cmake/Utils.cmake:23-46]().

Title: ExecuTorch Build Orchestration
```mermaid
graph TB
    subgraph "Root Build Logic"
        "CMakeLists.txt"[CMakeLists.txt]
        "version.txt"[version.txt]
        "Codegen.cmake"[Codegen.cmake]
        "Utils.cmake"[Utils.cmake]
    end
    
    subgraph "Core Targets"
        "executorch_core"[executorch_core]
        "executorch"[executorch]
        "program_schema"[program_schema]
    end
    
    subgraph "Kernel & Backend Targets"
        "portable_ops_lib"[portable_ops_lib]
        "optimized_native_cpu_ops_lib"[optimized_native_cpu_ops_lib]
        "xnnpack_backend"[xnnpack_backend]
        "qnn_executorch_backend"[qnn_executorch_backend]
    end
    
    subgraph "Python Integration"
        "setup.py"[setup.py]
        "_portable_lib"[portable_lib.so]
    end
    
    "CMakeLists.txt" --> "version.txt"
    "CMakeLists.txt" --> "Codegen.cmake"
    "CMakeLists.txt" --> "Utils.cmake"
    
    "CMakeLists.txt" --> "executorch_core"
    "executorch_core" --> "executorch"
    "program_schema" --> "executorch"
    
    "CMakeLists.txt" --> "portable_ops_lib"
    "CMakeLists.txt" --> "xnnpack_backend"
    
    "setup.py" -- "invokes" --> "CMakeLists.txt"
    "executorch" --> "_portable_lib"
```
**Sources:** [CMakeLists.txt:48-131](), [CMakeLists.txt:104-107](), [tools/cmake/Codegen.cmake:1-13]()

### Version Management
Version information is read from `version.txt` [CMakeLists.txt:54-55]() and parsed to extract major, minor, and patch components [CMakeLists.txt:58-64](). A header file is generated from `runtime/core/version.h.in` [CMakeLists.txt:104-107](). For Python packaging, `setup.py` reads the same file to maintain a single source of truth [setup.py:50-80]().

**Sources:** [CMakeLists.txt:54-107](), [setup.py:50-80]()

---

## Build Configuration System

### Configuration Presets and Options
Build options are defined in `tools/cmake/preset/default.cmake` [tools/cmake/preset/default.cmake:19-198]() using the `define_overridable_option()` macro. These options control features like logging, verification, and backend inclusion. Users can also utilize specialized presets like `pybind.cmake` for managing Python wheel distributions [tools/cmake/preset/pybind.cmake:1-139]().

**Key Build Options:**
| Option | Default | Purpose |
|--------|---------|---------|
| `EXECUTORCH_ENABLE_LOGGING` | Debug: ON | Enable `ET_LOG` macros [tools/cmake/preset/default.cmake:19-22]() |
| `EXECUTORCH_BUILD_XNNPACK` | OFF | Build XNNPACK backend [tools/cmake/preset/default.cmake:179-180]() |
| `EXECUTORCH_BUILD_PYBIND` | OFF | Build Python bindings [tools/cmake/preset/default.cmake:145-146]() |
| `EXECUTORCH_OPTIMIZE_SIZE` | OFF | Optimize for binary size (-Os) [tools/cmake/preset/default.cmake:59-61]() |
| `EXECUTORCH_BUILD_QNN` | OFF | Build Qualcomm QNN backend [tools/cmake/preset/default.cmake:148-149]() |

**Sources:** [tools/cmake/preset/default.cmake:19-198](), [tools/cmake/preset/pybind.cmake:1-139]()

---

## Core and Kernel Libraries

### Library Hierarchy
The build system produces a tiered set of libraries starting from a minimal runtime (`executorch_core`) to specialized operator libraries. It also includes support for LLM-specific kernels and extensions via `EXECUTORCH_BUILD_KERNELS_LLM` [tools/cmake/preset/default.cmake:75-76]() and `EXECUTORCH_BUILD_EXTENSION_LLM` [tools/cmake/preset/default.cmake:104-105]().

Title: Operator Library Dependencies
```mermaid
graph LR
    subgraph "Base Runtime"
        "executorch_core"[executorch_core]
    end
    
    subgraph "Kernels"
        "portable_kernels"[portable_kernels]
        "optimized_kernels"[optimized_kernels]
        "quantized_kernels"[quantized_kernels]
    end
    
    subgraph "Registration"
        "portable_ops_lib"[portable_ops_lib]
        "optimized_ops_lib"[optimized_native_cpu_ops_lib]
    end
    
    "executorch_core" --> "portable_ops_lib"
    "portable_kernels" --> "portable_ops_lib"
    "optimized_kernels" --> "optimized_ops_lib"
    "portable_ops_lib" --> "optimized_ops_lib"
```
**Sources:** [tools/cmake/preset/default.cmake:158-163](), [tools/cmake/executorch-config.cmake:66-72]()

---

## Python and CI Infrastructure

### Python Packaging and Dependencies
`setup.py` manages the creation of the `executorch` wheel by invoking CMake [setup.py:81-85](). Dependency management is handled via `pyproject.toml` [pyproject.toml:1-14](), `install_requirements.py`, and `install_executorch.py` [install_executorch.py:175-180](). Tooling and linting conform to `.lintrunner.toml` standards [🕊️ .lintrunner.toml:1-110]().

### CI/CD Infrastructure
ExecuTorch uses a robust testing and continuous integration infrastructure spanning lint validation, wheel packaging, backend checks, and device farm testing [requirements-dev.txt:1-28](), [.lintrunner.toml:1-110]().

**Sources:** [setup.py:81-85](), [pyproject.toml:1-14](), [.lintrunner.toml:1-110]()

---

## Platform-Specific Infrastructure

### Apple and Mobile
Apple builds are supported through presets and environment configuration, integrating Metal, CoreML, and MLX backends on macOS and iOS systems [tools/cmake/preset/pybind.cmake:44-83]().

### Embedded Systems and Other Targets
The build system supports cross-compilation across multiple target platforms including Android, Zephyr RTOS, WebAssembly, and embedded microcontrollers using configurable toolchain files and CMake presets.

**Sources:** [tools/cmake/preset/pybind.cmake:44-139]()

---

