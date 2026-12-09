<!-- source: DeepWiki mcp.deepwiki.com · repo iree-org/iree · page 2 Build System and Infrastructure · fetched 2026-11-28 -->

# Build System and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazel_to_cmake.cfg.py](.bazel_to_cmake.cfg.py)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [build_tools/bazel/build_defs.oss.bzl](build_tools/bazel/build_defs.oss.bzl)
- [build_tools/bazel/cc_binary_benchmark.bzl](build_tools/bazel/cc_binary_benchmark.bzl)
- [build_tools/bazel/iree.bazelrc](build_tools/bazel/iree.bazelrc)
- [build_tools/bazel/iree_bitcode_library.bzl](build_tools/bazel/iree_bitcode_library.bzl)
- [build_tools/bazel/iree_bytecode_module.bzl](build_tools/bazel/iree_bytecode_module.bzl)
- [build_tools/bazel/iree_c_module.bzl](build_tools/bazel/iree_c_module.bzl)
- [build_tools/bazel/iree_cc_fuzz.bzl](build_tools/bazel/iree_cc_fuzz.bzl)
- [build_tools/bazel/iree_check_test.bzl](build_tools/bazel/iree_check_test.bzl)
- [build_tools/bazel/workspace.bzl](build_tools/bazel/workspace.bzl)
- [build_tools/bazel_to_cmake/bazel_to_cmake.py](build_tools/bazel_to_cmake/bazel_to_cmake.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_converter.py](build_tools/bazel_to_cmake/bazel_to_cmake_converter.py)
- [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py](build_tools/bazel_to_cmake/bazel_to_cmake_targets.py)
- [build_tools/bin/iree-bazel-cquery](build_tools/bin/iree-bazel-cquery)
- [build_tools/cmake/iree_bitcode_library.cmake](build_tools/cmake/iree_bitcode_library.cmake)
- [build_tools/cmake/iree_bytecode_module.cmake](build_tools/cmake/iree_bytecode_module.cmake)
- [build_tools/cmake/iree_c_module.cmake](build_tools/cmake/iree_c_module.cmake)
- [build_tools/cmake/iree_cc_binary.cmake](build_tools/cmake/iree_cc_binary.cmake)
- [build_tools/cmake/iree_cc_binary_benchmark.cmake](build_tools/cmake/iree_cc_binary_benchmark.cmake)
- [build_tools/cmake/iree_cc_fuzz.cmake](build_tools/cmake/iree_cc_fuzz.cmake)
- [build_tools/cmake/iree_cc_library.cmake](build_tools/cmake/iree_cc_library.cmake)
- [build_tools/cmake/iree_cc_test.cmake](build_tools/cmake/iree_cc_test.cmake)
- [build_tools/cmake/iree_check_test.cmake](build_tools/cmake/iree_check_test.cmake)
- [build_tools/cmake/iree_copts.cmake](build_tools/cmake/iree_copts.cmake)
- [build_tools/cmake/iree_e2e_generated_runner_test.cmake](build_tools/cmake/iree_e2e_generated_runner_test.cmake)
- [build_tools/cmake/iree_hal_cts_test_suite.cmake](build_tools/cmake/iree_hal_cts_test_suite.cmake)
- [build_tools/cmake/iree_lit_test.cmake](build_tools/cmake/iree_lit_test.cmake)
- [build_tools/cmake/iree_macros.cmake](build_tools/cmake/iree_macros.cmake)
- [build_tools/cmake/iree_native_test.cmake](build_tools/cmake/iree_native_test.cmake)
- [build_tools/cmake/iree_python.cmake](build_tools/cmake/iree_python.cmake)
- [build_tools/cmake/iree_static_linker_test.cmake](build_tools/cmake/iree_static_linker_test.cmake)
- [build_tools/cmake/iree_wasm_library.cmake](build_tools/cmake/iree_wasm_library.cmake)
- [build_tools/scripts/git/runtime_submodules.txt](build_tools/scripts/git/runtime_submodules.txt)
- [compiler/src/CMakeLists.txt](compiler/src/CMakeLists.txt)
- [compiler/src/iree/compiler/CMakeLists.txt](compiler/src/iree/compiler/CMakeLists.txt)
- [compiler/src/iree/compiler/Codegen/Utils/SliceUtils.cpp](compiler/src/iree/compiler/Codegen/Utils/SliceUtils.cpp)
- [compiler/src/iree/compiler/Codegen/Utils/SliceUtils.h](compiler/src/iree/compiler/Codegen/Utils/SliceUtils.h)
- [docs/website/docs/developers/debugging/fuzzing.md](docs/website/docs/developers/debugging/fuzzing.md)
- [runtime/src/CMakeLists.txt](runtime/src/CMakeLists.txt)
- [runtime/src/iree/CMakeLists.txt](runtime/src/iree/CMakeLists.txt)
- [runtime/src/iree/builtins/device/CMakeLists.txt](runtime/src/iree/builtins/device/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/BUILD.bazel](runtime/src/iree/builtins/ukernel/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/CMakeLists.txt](runtime/src/iree/builtins/ukernel/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/arm_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/arm_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel](runtime/src/iree/builtins/ukernel/arch/x86_64/BUILD.bazel)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt](runtime/src/iree/builtins/ukernel/arch/x86_64/CMakeLists.txt)
- [runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h](runtime/src/iree/builtins/ukernel/arch/x86_64/common_x86_64.h)
- [runtime/src/iree/schemas/BUILD.bazel](runtime/src/iree/schemas/BUILD.bazel)
- [runtime/src/iree/schemas/CMakeLists.txt](runtime/src/iree/schemas/CMakeLists.txt)

</details>



This page provides a high-level overview of IREE's build system infrastructure, covering its dual CMake and Bazel build architectures, dependency management strategies, and configuration options. 

IREE employs a dual build system approach: **CMake** serves as the primary build system for local development, packaging, and distribution, while **Bazel** is used for continuous integration (CI) workflows and hermetic builds.

- For detailed coverage of root CMake options, build macros (`iree_cc_library`, `iree_cc_binary`, `iree_cc_test`, `iree_lit_test`), global compilation flags, and the Bazel-to-CMake translation engine, see [CMake and Bazel Build Configuration](#2.1).
- For details on third-party Git submodules (`llvm-project`, `stablehlo`, `torch-mlir`), branch pinning, version tracking files, and Bazel workspace configurations, see [LLVM Dependencies and Submodule Management](#2.2).

## Dual Build System Architecture

The IREE build infrastructure is designed to maintain parity between CMake and Bazel. Bazel BUILD files serve as the source of truth for target definitions and dependencies, while an automated translation script (`bazel_to_cmake.py`) generates and maintains CMakeLists.txt integration or mirrors configurations via `TargetConverter` [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:11-15]().

```mermaid
graph TD
    subgraph "Source Definitions"
        BF["BUILD.bazel Files"]
        RC["iree.bazelrc"]
    end
    
    subgraph "Build Systems"
        BAZEL["Bazel Build System"]
        CMAKE["CMake Build System<br/>CMakeLists.txt"]
    end
    
    subgraph "Translation & Compatibility"
        B2C["bazel_to_cmake.py"]
        TGT["bazel_to_cmake_targets.py<br/>TargetConverter"]
    end
    
    BF --> BAZEL
    BF --> B2C
    RC --> BAZEL
    B2C --> TGT
    TGT --> CMAKE
    
    style BF fill:none
    style RC fill:none
    style BAZEL fill:none
    style CMAKE fill:none
    style B2C fill:none
    style TGT fill:none
```

**Sources:** [build_tools/bazel/iree.bazelrc:1-60](), [build_tools/bazel_to_cmake/bazel_to_cmake_targets.py:11-50]()

## CMake Build Infrastructure

CMake is the primary build system for developers building IREE locally, embedding IREE into other projects, or producing Python wheels and distribution packages.

### Configuration Options and Macros

The root `CMakeLists.txt` defines global configurations for compiler standards (`CMAKE_CXX_STANDARD 17`), target architectures, and optional subsystem inclusions such as compiler building, unit tests, and runtime tracing [CMakeLists.txt:22-86](). Project-wide compilation options are standardized in `build_tools/cmake/iree_copts.cmake`, which applies visibility controls, warning flags, and platform-specific definitions across all targets [build_tools/cmake/iree_copts.cmake:1-82]().

Custom CMake macros enforce structure and consistency across libraries and tests:
- `iree_cc_library` and `iree_cc_binary` manage library compilation and binary output.
- `iree_cc_test` and `iree_lit_test` handle unit and integration testing execution.

For detailed configuration parameters (HAL drivers, compiler backends, sanitizers, and plugins) and macro internals, see [CMake and Bazel Build Configuration](#2.1).

**Sources:** [CMakeLists.txt:22-110](), [build_tools/cmake/iree_copts.cmake:1-82]()

## Bazel Build Infrastructure

Bazel is utilized extensively within IREE's GitHub Actions CI pipeline to ensure hermetic builds and leverage robust remote caching capabilities.

### Bazel Configuration and Bzlmod

Bazel builds are configured via `.bazelrc`, which establishes default compiler modes (`build --compilation_mode=opt`), warning diagnostics (`build:generic_clang --copt=-Wall`), and flag aliases mapping user-facing options to internal build settings (e.g., `iree_drivers`, `iree_compiler_plugins`) [build_tools/bazel/iree.bazelrc:20-55](). Bzlmod is enabled to manage external dependencies such as LLVM and MLIR cleanly [build_tools/bazel/iree.bazelrc:13]().

For further details on workspace definitions and target mapping rules, see [CMake and Bazel Build Configuration](#2.1) and [LLVM Dependencies and Submodule Management](#2.2).

**Sources:** [build_tools/bazel/iree.bazelrc:1-60]()

## Dependency Management and Submodules

IREE integrates tightly with the LLVM project and various MLIR dialects (such as StableHLO and Torch-MLIR) via Git submodules. 

```mermaid
graph TD
    subgraph "IREE Repository Root"
        ROOT["IREE Core Source Code"]
        SUBMODULES[".gitmodules"]
    end
    
    subgraph "Third-Party Submodules"
        LLVM["third_party/llvm-project"]
        STABLEHLO["third_party/stablehlo"]
        TORCH["third_party/torch-mlir"]
        TRACY["third_party/tracy"]
    end
    
    ROOT --> SUBMODULES
    SUBMODULES --> LLVM
    SUBMODULES --> STABLEHLO
    SUBMODULES --> TORCH
    SUBMODULES --> TRACY
    
    style ROOT fill:none
    style SUBMODULES fill:none
    style LLVM fill:none
    style STABLEHLO fill:none
    style TORCH fill:none
    style TRACY fill:none
```

For complete documentation on pinning strategies, version tracking files (`SUBMODULE_VERSIONS.txt`), automated submodule update workflows, and Bazel `workspace.bzl` configurations, see [LLVM Dependencies and Submodule Management](#2.2).

**Sources:** [.gitmodules:1-39]()

---

