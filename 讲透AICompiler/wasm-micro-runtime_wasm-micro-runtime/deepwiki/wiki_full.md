# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ATTRIBUTIONS.md](ATTRIBUTIONS.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [SECURITY.md](SECURITY.md)
- [TSC_Charter.md](TSC_Charter.md)
- [build-scripts/version.cmake](build-scripts/version.cmake)
- [core/shared/utils/bh_log.c](core/shared/utils/bh_log.c)
- [core/shared/utils/bh_log.h](core/shared/utils/bh_log.h)
- [core/version.h](core/version.h)
- [core/version.h.in](core/version.h.in)
- [doc/build_wasm_app.md](doc/build_wasm_app.md)
- [doc/pics/vgl_demo2.png](doc/pics/vgl_demo2.png)
- [doc/release_ack.md](doc/release_ack.md)
- [doc/roadmap.md](doc/roadmap.md)
- [doc/security_issue_runbook.md](doc/security_issue_runbook.md)
- [doc/security_need_to_know.md](doc/security_need_to_know.md)
- [doc/stability_release.md](doc/stability_release.md)
- [gitbook/basics/introduction/wamr_project.md](gitbook/basics/introduction/wamr_project.md)
- [gitbook/home_page.md](gitbook/home_page.md)

</details>



## Purpose and Scope

WebAssembly Micro Runtime (WAMR) is a lightweight, standalone WebAssembly runtime designed with a small footprint, high performance, and flexible configuration options for environments ranging from microcontrollers and IoT devices to edge computing and Trusted Execution Environments (TEEs) [`README.md:30`]. This wiki page provides a high-level architecture overview of WAMR, its repository layout, and its core runtime subsystems. 

For detailed configuration instructions, build flags, and environment setups, see [Getting Started and Building](#1.1). For details on execution engines, running modes, and WebAssembly proposal compliance tiers, see [Running Modes and Wasm Proposal Support](#1.2).

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_VMCORE["VMcore Runtime Engine"]
        NL_IWASM["iwasm CLI Product"]
        NL_WAMRC["AOT Compiler Tool"]
    end
    subgraph "Code_Entity_Space"
        CE_CORE["core/iwasm/"]
        CE_PRODUCT["product-mini/"]
        CE_COMPILER["wamr-compiler/"]
    end
    NL_VMCORE --> CE_CORE
    NL_IWASM --> CE_PRODUCT
    NL_WAMRC --> CE_COMPILER
```

Sources: `README.md:30-33`, `core/version.h:19-21`

---

## High-Level Architecture and Components

WAMR is organized into three primary architectural components: **VMcore**, **iwasm**, and **wamrc** [`README.md:30-33`]. Together, they handle module loading, validation, compilation, and execution across diverse hardware architectures and operating systems.

The core runtime components interact to provide multiple execution modalities, memory management abstractions, and host integration points. The current release version of the runtime is defined as version 2.4.3 [`core/version.h:19-21`].

```mermaid
graph TD
    subgraph "Execution_Modes"
        EM_INTERP["Interpreters"]
        EM_AOT["AOT Runtime"]
        EM_JIT["Fast JIT Engine"]
    end
    subgraph "Implementation_Modules"
        CE_INTERP["wasm_interp.c"]
        CE_AOT["aot_runtime.c"]
        CE_JIT["jit_compiler.c"]
    end
    EM_INTERP --> CE_INTERP
    EM_AOT --> CE_AOT
    EM_JIT --> CE_JIT
```

Sources: `README.md:31`, `core/version.h:19-21`

---

## Repository Layout

The WAMR repository structure separates core runtime logic, embedder applications, compilation pipelines, platform abstraction layers, and testing suites:

| Directory Path | Description |
| --- | --- |
| `core/iwasm/` | VMcore runtime engine (loader, interpreters, AOT runtime, execution environments) [`README.md:30`] |
| `product-mini/` | Reference embedder binary (`iwasm`) providing a command-line interface and WASI support [`README.md:32`] |
| `wamr-compiler/` | Ahead-of-Time (AOT) compiler tool (`wamrc`) targeting LLVM IR generation [`README.md:33`] |
| `core/shared/` | Platform Abstraction Layer (PAL), shared utilities (`bh_*`), and math libraries [`ATTRIBUTIONS.md:7`] |
| `samples/` | Embedding examples, native library integrations, multi-module workloads, and socket applications [`README.md:51-54`] |
| `tests/` | Unit tests, spec test suites, fuzzing harnesses, and performance benchmarks |

Sources: `README.md:30-33`, `ATTRIBUTIONS.md:7`

---

## Subsystem Overviews and Child Page Links

### 1.1 Getting Started and Building
The build system relies on CMake configurations, common flags managed in `build-scripts/config_common.cmake`, and macro defaults configured in `core/config.h` [`CONTRIBUTING.md:30-31`]. Developers can utilize LLVM setup scripts and containerized development configurations to compile the runtime and compiler toolchain.
* **For details, see [Getting Started and Building](#1.1).**

Sources: `CONTRIBUTING.md:30-31`, `README.md:28`

### 1.2 Running Modes and Wasm Proposal Support
WAMR supports classic and fast interpreters, Ahead-of-Time (AOT) compilation, and multi-tier JIT engines (Fast JIT and LLVM JIT) [`README.md:31`]. It provides varying degrees of compliance for post-MVP WebAssembly proposals such as 128-bit SIMD, reference types, bulk memory operations, shared memory, and garbage collection [`README.md:63-68`].
* **For details, see [Running Modes and Wasm Proposal Support](#1.2).**

Sources: `README.md:31,63-68`

---

# Page: Getting Started and Building

# Getting Started and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/README.md](.devcontainer/README.md)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/finalize.sh](.devcontainer/finalize.sh)
- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.devcontainer/setup_llvm.sh](.devcontainer/setup_llvm.sh)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [build-scripts/build_llvm.py](build-scripts/build_llvm.py)
- [build-scripts/config_common.cmake](build-scripts/config_common.cmake)
- [build-scripts/runtime_lib.cmake](build-scripts/runtime_lib.cmake)
- [ci/build_wamr.sh](ci/build_wamr.sh)
- [core/config.h](core/config.h)
- [core/iwasm/common/arch/invokeNative_ia32.asm](core/iwasm/common/arch/invokeNative_ia32.asm)
- [core/iwasm/common/wasm_native.c](core/iwasm/common/wasm_native.c)
- [core/shared/platform/cosmopolitan/platform_init.c](core/shared/platform/cosmopolitan/platform_init.c)
- [core/shared/platform/cosmopolitan/platform_internal.h](core/shared/platform/cosmopolitan/platform_internal.h)
- [core/shared/platform/cosmopolitan/shared_platform.cmake](core/shared/platform/cosmopolitan/shared_platform.cmake)
- [core/shared/platform/windows/win_time.c](core/shared/platform/windows/win_time.c)
- [core/shared/utils/uncommon/bh_read_file.c](core/shared/utils/uncommon/bh_read_file.c)
- [doc/build_wamr.md](doc/build_wamr.md)
- [doc/multi_module.md](doc/multi_module.md)
- [product-mini/README.md](product-mini/README.md)
- [product-mini/platforms/android/CMakeLists.txt](product-mini/platforms/android/CMakeLists.txt)
- [product-mini/platforms/android/build_llvm.sh](product-mini/platforms/android/build_llvm.sh)
- [product-mini/platforms/cosmopolitan/build_cosmocc.sh](product-mini/platforms/cosmopolitan/build_cosmocc.sh)
- [product-mini/platforms/cosmopolitan/main.c](product-mini/platforms/cosmopolitan/main.c)
- [product-mini/platforms/darwin/CMakeLists.txt](product-mini/platforms/darwin/CMakeLists.txt)
- [product-mini/platforms/darwin/build_llvm.sh](product-mini/platforms/darwin/build_llvm.sh)
- [product-mini/platforms/freebsd/build_llvm.sh](product-mini/platforms/freebsd/build_llvm.sh)
- [product-mini/platforms/linux-sgx/CMakeLists_minimal.txt](product-mini/platforms/linux-sgx/CMakeLists_minimal.txt)
- [product-mini/platforms/linux/CMakeLists.txt](product-mini/platforms/linux/CMakeLists.txt)
- [product-mini/platforms/linux/build_llvm.sh](product-mini/platforms/linux/build_llvm.sh)
- [product-mini/platforms/vxworks/CMakeLists.txt](product-mini/platforms/vxworks/CMakeLists.txt)
- [product-mini/platforms/windows/CMakeLists.txt](product-mini/platforms/windows/CMakeLists.txt)
- [samples/debug-tools-optimized/verify.py](samples/debug-tools-optimized/verify.py)
- [samples/debug-tools/verify.py](samples/debug-tools/verify.py)
- [samples/shared-heap/CMakeLists.txt](samples/shared-heap/CMakeLists.txt)
- [samples/shared-heap/README.md](samples/shared-heap/README.md)
- [samples/shared-heap/src/shared_heap_chain.c](samples/shared-heap/src/shared_heap_chain.c)
- [samples/shared-heap/wasm-apps/CMakeLists.txt](samples/shared-heap/wasm-apps/CMakeLists.txt)
- [tests/benchmarks/README.md](tests/benchmarks/README.md)
- [wamr-compiler/CMakeLists.txt](wamr-compiler/CMakeLists.txt)
- [wamr-compiler/README.md](wamr-compiler/README.md)
- [wamr-compiler/build_llvm.py](wamr-compiler/build_llvm.py)
- [wamr-compiler/build_llvm.sh](wamr-compiler/build_llvm.sh)
- [wamr-compiler/build_llvm_arc.sh](wamr-compiler/build_llvm_arc.sh)
- [wamr-compiler/build_llvm_xtensa.sh](wamr-compiler/build_llvm_xtensa.sh)

</details>



## Purpose and Scope

This page covers the build infrastructure, configuration system, compilation flags, default headers, LLVM dependency scripts, and containerized development environments for the WebAssembly Micro Runtime (WAMR). WAMR is structured around a modular CMake build system that targets embedded devices, desktop runtimes (`iwasm`), and ahead-of-time compilation tools (`wamrc`).

---

## CMake Configuration System and Build Integration

WAMR provides a core runtime library (`vmlib`) that can be embedded into external CMake projects by including `build-scripts/runtime_lib.cmake` [doc/build_wamr.md:12-16](). The build system relies on platform-specific directories (such as `product-mini/platforms/linux/CMakeLists.txt` and `product-mini/platforms/windows/CMakeLists.txt`) to configure executables, compiler flags, and target architectures.

### CMake Inclusion Hierarchy

```mermaid
graph TD
    "EmbedderCMakeLists" -->|"include(${WAMR_ROOT_DIR}/build-scripts/runtime_lib.cmake)"| runtime_lib["build-scripts/runtime_lib.cmake"]
    runtime_lib -->|"include(iwasm_interp.cmake)"| interp["core/iwasm/interpreter/iwasm_interp.cmake"]
    runtime_lib -->|"include(iwasm_aot.cmake)"| aot["core/iwasm/aot/iwasm_aot.cmake"]
    runtime_lib -->|"include(config_common.cmake)"| config["build-scripts/config_common.cmake"]
    runtime_lib -->|"include(shared_platform.cmake)"| platform["core/shared/platform/${WAMR_BUILD_PLATFORM}/shared_platform.cmake"]
    runtime_lib -->|"include(mem_alloc.cmake)"| mem["core/shared/mem-alloc/mem_alloc.cmake"]
```
Sources: [build-scripts/runtime_lib.cmake:1-205](), [doc/build_wamr.md:10-31]()

---

## Build Flags and Feature Configuration System

The CMake configuration system exposes options that govern runtime capabilities, security enhancements, feature proposals, and memory models. These flags are translated into preprocessor definitions via `build-scripts/config_common.cmake` and validated against dependencies in `build-scripts/runtime_lib.cmake`.

| Flag Name | Default | Description |
| :--- | :--- | :--- |
| `WAMR_BUILD_INTERP` | `1` | Enable the core Wasm execution interpreter [doc/build_wamr.md:65](), [CMakeLists.txt:52-55]() |
| `WAMR_BUILD_FAST_INTERP` | `1` | Enable fast interpreter preprocessing with direct threaded code [doc/build_wamr.md:56](), [CMakeLists.txt:82-85]() |
| `WAMR_BUILD_AOT` | `1` | Enable Ahead-Of-Time compilation and execution support [doc/build_wamr.md:42-43](), [CMakeLists.txt:57-60]() |
| `WAMR_BUILD_JIT` | `0` | Enable LLVM ORC JIT compilation backend [doc/build_wamr.md:67](), [CMakeLists.txt:62-65]() |
| `WAMR_BUILD_FAST_JIT` | `0` | Enable lightweight Fast JIT compilation engine [doc/build_wamr.md:57](), [CMakeLists.txt:67-70]() |
| `WAMR_BUILD_SIMD` | `1` | Enable WebAssembly SIMD (v128) instructions [CMakeLists.txt:112-115]() |
| `WAMR_BUILD_REF_TYPES` | `1` | Enable WebAssembly reference types (`externref`, `funcref`) [CMakeLists.txt:117-120]() |
| `WAMR_BUILD_GC` | `0` | Enable WebAssembly Garbage Collection proposal [doc/build_wamr.md:59]() |
| `WAMR_BUILD_LIBC_WASI` | `1` | Enable standard WASI system call support [doc/build_wamr.md:72](), [CMakeLists.txt:77-80]() |
| `WAMR_BUILD_LIB_PTHREAD` | `0` | Enable POSIX thread abstraction library [doc/build_wamr.md:73](), [CMakeLists.txt:92-95]() |

Sources: [build-scripts/config_common.cmake:1-110](), [doc/build_wamr.md:33-76](), [CMakeLists.txt:48-121]()

---

## `config.h` Defaults and Target Architecture Detection

The core configuration header `core/config.h` inspects compiler-defined macros to determine the host or cross-compilation target architecture (`BUILD_TARGET_X86_64`, `BUILD_TARGET_AARCH64`, `BUILD_TARGET_RISCV64_LP64D`, etc.) if not explicitly supplied by CMake. It also establishes memory allocator defaults and fallback values for runtime subsystems.

### Target Architecture Evaluation Flow

```mermaid
graph TD
    compiler_macros["Compiler Macros (__x86_64__, __aarch64__, __riscv)"] -->|"evaluated in"| config_h["core/config.h"]
    config_h -->|"defines target"| target_def["BUILD_TARGET_X86_64 / BUILD_TARGET_AARCH64"]
    target_def -->|"sets defaults"| memory_alloc["DEFAULT_MEM_ALLOCATOR (MEM_ALLOCATOR_EMS)"]
    config_h -->|"defaults feature flags"| feature_defaults["WASM_ENABLE_INTERP=0 / WASM_ENABLE_AOT=0"]
```
Sources: [core/config.h:10-125]()

---

## LLVM Setup Scripts and Toolchain Integration

For AOT compilation (`wamrc`) and LLVM JIT execution, WAMR requires an LLVM distribution. The python script `build-scripts/build_llvm.py` automates cloning, patching, and building the required subset of LLVM (`llvm-project`).

### LLVM Build Automation Pipeline

```mermaid
graph TD
    script["build-scripts/build_llvm.py"] -->|"clone_llvm()"| clone["Clone llvm-project repo"]
    clone -->|"build_llvm()"| cmake_cfg["Configure CMake: -DLLVM_TARGETS_TO_BUILD"]
    cmake_cfg -->|"cmake --build"| compile["Compile LLVM Static Libraries"]
    compile -->|"repackage_llvm()"| archive["Generate LLVM Distribution Package"]
```
Sources: [build-scripts/build_llvm.py:19-185]()

---

## Development Container Environment

The `.devcontainer/Dockerfile` implements a multi-stage container build optimized for WAMR development. The first stage (`llvm-builder`) compiles prebuilt LLVM libraries, while the second stage sets up the comprehensive development sysroot containing Wasm-SDK, WABT, `wasm-tools`, and `ccache`.

Sources: [.devcontainer/Dockerfile:1-116]()

---

# Page: Running Modes and Wasm Proposal Support

# Running Modes and Wasm Proposal Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
- [core/iwasm/common/wasm_runtime_common.c](core/iwasm/common/wasm_runtime_common.c)
- [core/iwasm/common/wasm_runtime_common.h](core/iwasm/common/wasm_runtime_common.h)
- [core/iwasm/include/wasm_export.h](core/iwasm/include/wasm_export.h)
- [core/iwasm/interpreter/wasm.h](core/iwasm/interpreter/wasm.h)
- [core/iwasm/interpreter/wasm_interp_classic.c](core/iwasm/interpreter/wasm_interp_classic.c)
- [core/iwasm/interpreter/wasm_interp_fast.c](core/iwasm/interpreter/wasm_interp_fast.c)
- [core/iwasm/interpreter/wasm_loader.c](core/iwasm/interpreter/wasm_loader.c)
- [core/iwasm/interpreter/wasm_mini_loader.c](core/iwasm/interpreter/wasm_mini_loader.c)
- [core/iwasm/interpreter/wasm_runtime.c](core/iwasm/interpreter/wasm_runtime.c)
- [core/iwasm/interpreter/wasm_runtime.h](core/iwasm/interpreter/wasm_runtime.h)
- [doc/stability_wasm_proposals.md](doc/stability_wasm_proposals.md)
- [doc/tiered_support.md](doc/tiered_support.md)
- [product-mini/platforms/common/wasm_proposal.c](product-mini/platforms/common/wasm_proposal.c)
- [tests/regression/ba-issues/issues/issue-980002/branch_hint_invalid_free.wasm](tests/regression/ba-issues/issues/issue-980002/branch_hint_invalid_free.wasm)
- [tests/regression/ba-issues/issues/issue-980002/create_samples.py](tests/regression/ba-issues/issues/issue-980002/create_samples.py)
- [tests/regression/ba-issues/issues/issue-980003/branch_hint_null_deref.wasm](tests/regression/ba-issues/issues/issue-980003/branch_hint_null_deref.wasm)

</details>



## Purpose and Scope
This page documents the execution engines and running modes supported by the WebAssembly Micro Runtime (WAMR), alongside its WebAssembly feature proposal support matrix and stability tiers. It details how WAMR switches between interpreters, Ahead-Of-Time (AOT) compilation, and Just-In-Time (JIT) execution tiers, and maps out the underlying implementation files and configuration flags.

---

## 1. Execution and Running Modes

WAMR supports multiple execution engines to trade off binary size, memory footprint, startup time, and peak execution performance. The runtime manages these choices through the `RunningMode` enumeration defined in the public API headers [core/iwasm/include/wasm_export.h:210-216]().

```c
typedef enum RunningMode {
    Mode_Interp = 1,
    Mode_Fast_JIT,
    Mode_LLVM_JIT,
    Mode_Multi_Tier_JIT,
} RunningMode;
```

### 1.1 Interpreter Modes (Classic and Fast)
The interpreter is the most portable execution mode, requiring no native compiler backend at runtime. WAMR offers two interpreter variations:
- **Classic Interpreter**: Implemented in [core/iwasm/interpreter/wasm_interp_classic.c:1-35](), this mode provides complete support for debugging (`WASM_ENABLE_DEBUG_INTERP`), watchpoints, and instruction metering. It uses a straightforward instruction dispatch loop.
- **Fast Interpreter**: Implemented in [core/iwasm/interpreter/wasm_interp_fast.c:1-30](), this mode optimizes bytecode execution via direct threading or jump-table dispatch where supported by the compiler, removing dispatch overhead at the cost of less granular debug hooks.

### 1.2 Ahead-of-Time (AOT) Mode
Pre-compiled Wasm modules (`.aot` files generated by `wamrc`) bypass runtime interpretation entirely. 
- **Loader & Relocation**: AOT modules are loaded via [core/iwasm/aot/aot_loader.c:1-50]() and relocated using target-specific relocation engines.
- **Runtime Execution**: The runtime executes AOT functions directly via function pointers stored in `AOTModuleInstance`, leveraging native calling conventions [core/iwasm/aot/aot_runtime.c:45-58]().

### 1.3 Fast JIT and LLVM JIT Modes
- **Fast JIT**: Translates WebAssembly bytecode into native machine code on-the-fly with low compilation overhead. It is integrated via [core/iwasm/interpreter/wasm_loader.c:21-24]() and [core/fast-jit/jit_compiler.h]().
- **LLVM JIT**: Utilizes LLVM backend passes to compile Wasm bytecode at runtime with full optimization (`-O3`), matching AOT performance profiles [core/iwasm/common/wasm_runtime_common.c:166-170]().
- **Multi-Tier JIT**: Combines Fast JIT for rapid startup with LLVM JIT promotion for hot functions.

### Diagram: Running Mode Selection and Execution Flow

```mermaid
graph TD
    subcode["Natural Language & Public API Space"]
    API["wasm_runtime_set_running_mode()"] --> ModeEnum["RunningMode enum (wasm_export.h)"]
    
    subcode2["Code Entity Space"]
    ModeEnum -->|Mode_Interp| ClassicInterp["wasm_interp_classic.c"]
    ModeEnum -->|Mode_Interp (Fast)| FastInterp["wasm_interp_fast.c"]
    ModeEnum -->|Mode_Fast_JIT| FastJit["jit_compiler.h"]
    ModeEnum -->|Mode_LLVM_JIT| LlvmJit["aot_llvm.h"]
    
    ClassicInterp --> ExecEnv["WASMExecEnv (wasm_exec_env.h)"]
    FastInterp --> ExecEnv
    FastJit --> CodeCache["jit_codecache.h"]
    LlvmJit --> AotRuntime["aot_runtime.c"]
```
*Sources: [core/iwasm/include/wasm_export.h:210-216](), [core/iwasm/interpreter/wasm_interp_classic.c:1-12](), [core/iwasm/interpreter/wasm_interp_fast.c:1-12](), [core/iwasm/aot/aot_runtime.c:1-19]() *

---

## 2. Wasm Proposals and Feature Support Matrix

WAMR tracks standardized WebAssembly proposals and experimental features through feature flags defined in `aot_runtime.h` and conditional compilation blocks across `wasm_loader.c` and `wasm_mini_loader.c`.

### 2.1 Feature Flag Definitions
The runtime and AOT compiler coordinate feature support using bitmasks defined in [core/iwasm/aot/aot_runtime.h:21-38]():

```c
#define WASM_FEATURE_SIMD_128BIT (1 << 0)
#define WASM_FEATURE_BULK_MEMORY (1 << 1)
#define WASM_FEATURE_MULTI_THREAD (1 << 2)
#define WASM_FEATURE_REF_TYPES (1 << 3)
#define WASM_FEATURE_GARBAGE_COLLECTION (1 << 4)
#define WASM_FEATURE_EXCEPTION_HANDLING (1 << 5)
#define WASM_FEATURE_TINY_STACK_FRAME (1 << 6)
#define WASM_FEATURE_MULTI_MEMORY (1 << 7)
#define WASM_FEATURE_DYNAMIC_LINKING (1 << 8)
#define WASM_FEATURE_COMPONENT_MODEL (1 << 9)
#define WASM_FEATURE_RELAXED_SIMD (1 << 10)
#define WASM_FEATURE_FLEXIBLE_VECTORS (1 << 11)
```

### 2.2 Proposal Stability Tiers

| Wasm Proposal / Feature | CMake Build Flag | Stability Tier | Key Implementation Files |
| :--- | :--- | :--- | :--- |
| **SIMD (128-bit)** | `WAMR_BUILD_SIMD=1` | Production | [core/iwasm/interpreter/wasm_interp_fast.c](), [core/iwasm/compilation/simd/] |
| **Bulk Memory Operations** | `WAMR_BUILD_BULK_MEMORY=1` | Production | [core/iwasm/interpreter/wasm_loader.c](), [core/iwasm/interpreter/wasm_mini_loader.c]() |
| **Reference Types** | `WAMR_BUILD_REF_TYPES=1` | Production | [core/iwasm/common/wasm_runtime_common.c](), [core/iwasm/interpreter/wasm_loader.c]() |
| **Garbage Collection (GC)** | `WAMR_BUILD_GC=1` | Experimental / Beta | [core/iwasm/common/gc/gc_object.h](), [core/iwasm/common/gc/gc_type.h]() |
| **Memory64** | `WAMR_BUILD_MEMORY64=1` | Experimental | [core/iwasm/interpreter/wasm_loader.c:39-67]() |
| **Multi-Memory** | `WAMR_BUILD_MULTI_MEMORY=1` | Beta | [core/iwasm/interpreter/wasm_loader.c:144-153]() |
| **Threads (wasi-threads)** | `WAMR_BUILD_THREAD_MGR=1` | Production | [core/iwasm/libraries/thread-mgr/thread_manager.h]() |

### Diagram: Proposal Validation and Feature Flag Flow

```mermaid
graph TD
    subcode["Natural Language & Config Space"]
    CMake["CMake Build Flags (WAMR_BUILD_*)"] --> HeaderConfig["Feature Macros (aot_runtime.h / wasm_export.h)"]
    
    subcode2["Code Entity Space"]
    HeaderConfig --> Loader["wasm_loader.c / wasm_mini_loader.c"]
    Loader --> CheckFlags["Feature Flag Bitmask Check (feature_flags)"]
    CheckFlags -->|Supported| Inst["wasm_runtime.c / aot_runtime.c"]
    CheckFlags -->|Unsupported| Err["Reject Module / Load Error"]
```
*Sources: [core/iwasm/aot/aot_runtime.h:21-38](), [core/iwasm/interpreter/wasm_loader.c:14-28](), [core/iwasm/interpreter/wasm_mini_loader.c:15-22]() *

---

## 3. Configuration & Stability Management
Developers embedding WAMR configure these running modes and proposal flags via `RuntimeInitArgs` [core/iwasm/include/wasm_export.h:219-237]() or CMake definitions during build time. Unstable or experimental proposals require explicit opt-in via their respective `WAMR_BUILD_*` flags to minimize code size overhead on constrained embedded targets.

*Sources: [core/iwasm/include/wasm_export.h:210-237]()*

---

# Page: VMcore Runtime Architecture

# VMcore Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
- [core/iwasm/common/wasm_application.c](core/iwasm/common/wasm_application.c)
- [core/iwasm/common/wasm_runtime_common.c](core/iwasm/common/wasm_runtime_common.c)
- [core/iwasm/common/wasm_runtime_common.h](core/iwasm/common/wasm_runtime_common.h)
- [core/iwasm/include/wasm_export.h](core/iwasm/include/wasm_export.h)
- [core/iwasm/interpreter/wasm.h](core/iwasm/interpreter/wasm.h)
- [core/iwasm/interpreter/wasm_interp_classic.c](core/iwasm/interpreter/wasm_interp_classic.c)
- [core/iwasm/interpreter/wasm_interp_fast.c](core/iwasm/interpreter/wasm_interp_fast.c)
- [core/iwasm/interpreter/wasm_loader.c](core/iwasm/interpreter/wasm_loader.c)
- [core/iwasm/interpreter/wasm_mini_loader.c](core/iwasm/interpreter/wasm_mini_loader.c)
- [core/iwasm/interpreter/wasm_runtime.c](core/iwasm/interpreter/wasm_runtime.c)
- [core/iwasm/interpreter/wasm_runtime.h](core/iwasm/interpreter/wasm_runtime.h)

</details>



## Purpose and Scope

The `core/iwasm` subsystem constitutes the core execution engine of the WebAssembly Micro Runtime (WAMR). It is responsible for parsing WebAssembly binary modules, validating types and structure, instantiating modules into isolated execution contexts, managing linear memories and global states, and executing bytecode or compiled machine code via interpreters or Ahead-of-Time (AOT) engines [core/iwasm/interpreter/wasm_runtime.c:58-70](), [core/iwasm/aot/aot_runtime.c:6-18](). 

This page provides a high-level overview of the WAMR core runtime architecture, connecting module loading, memory structures, execution environments, and runtime modes. For in-depth technical details, refer to the child pages linked throughout this document.

Sources: `core/iwasm/interpreter/wasm_runtime.c:58-70`, `core/iwasm/aot/aot_runtime.c:6-18`

---

## Runtime Architecture Overview

The core runtime manages the full lifecycle of a WebAssembly module—from binary ingestion to function invocation and resource cleanup. The architecture bridges embedder-facing C APIs with internal representation structures like `WASMModule`, `WASMModuleInstance`, and `WASMExecEnv`.

```mermaid
graph TD
    subgraph "Loading Phase"
        BW["Binary / AOT File"] --> WL["wasm_load() / wasm_loader_load() \n core/iwasm/interpreter/wasm_loader.c"]
        WL --> WM["WASMModule struct \n core/iwasm/interpreter/wasm_loader.h"]
    end

    subgraph "Instantiation Phase"
        WM --> INST["wasm_runtime_instantiate() \n core/iwasm/common/wasm_runtime_common.c"]
        INST --> MINST["WASMModuleInstance struct \n core/iwasm/interpreter/wasm_runtime.h"]
    end

    subgraph "Execution Phase"
        MINST --> ENV["WASMExecEnv \n core/iwasm/common/wasm_exec_env.h"]
        ENV --> IC["Classic Interpreter \n core/iwasm/interpreter/wasm_interp_classic.c"]
        ENV --> IF["Fast Interpreter \n core/iwasm/interpreter/wasm_interp_fast.c"]
        ENV --> AOT["AOT Runtime Engine \n core/iwasm/aot/aot_runtime.c"]
    end
```
*Sources: `core/iwasm/interpreter/wasm_loader.c:6-27`, `core/iwasm/interpreter/wasm_runtime.h:22-50`, `core/iwasm/common/wasm_runtime_common.c:115-132`, `core/iwasm/aot/aot_runtime.c:6-44`*

---

## Core Sub-Topics and Child Links

### 2.1 Module Loading and Validation
The module loading stage ingests raw WebAssembly binary buffers or section lists, parsing sections (type, import, function, table, memory, global, export, code, data) and populating the `WASMModule` data structure [core/iwasm/interpreter/wasm_loader.c:6-11](). WAMR supports both a full loader with comprehensive validation and a memory-constrained "mini loader" (`wasm_mini_loader.c`) optimized for small embedded targets.

For details, see [Module Loading and Validation](#2.1).

Sources: `core/iwasm/interpreter/wasm_loader.c:6-11`, `core/iwasm/interpreter/wasm_mini_loader.c:1-25`

### 2.2 Interpreters (Classic and Fast)
WAMR provides two interpreter implementations:
- **Classic Interpreter** (`wasm_interp_classic.c`): A stack-based interpreter using a switch-case or direct threaded dispatch loop, supporting debugging engine hooks and watchpoints [core/iwasm/interpreter/wasm_interp_classic.c:1-35]().
- **Fast Interpreter** (`wasm_interp_fast.c`): Performs bytecode preprocessing to replace raw instruction streams with optimized virtual opcodes or cached operands, significantly improving execution throughput [core/iwasm/interpreter/wasm_interp_fast.c:1-32]().

For details, see [Interpreters (Classic and Fast)](#2.2).

Sources: `core/iwasm/interpreter/wasm_interp_classic.c:1-35`, `core/iwasm/interpreter/wasm_interp_fast.c:1-32`

### 2.3 AOT Runtime and Relocation
The AOT runtime (`aot_runtime.c`) executes compiled native binaries generated by `wamrc`. It handles ELF-formatted AOT module loading, symbol resolution, architecture-specific relocations, and jump table bindings [core/iwasm/aot/aot_loader.c:1-21](), [core/iwasm/aot/aot_runtime.c:118-136](). It also supports Execute-In-Place (XIP) for running code directly from flash memory without copying text sections.

For details, see [AOT Runtime and Relocation](#2.3).

Sources: `core/iwasm/aot/aot_loader.c:1-21`, `core/iwasm/aot/aot_runtime.c:118-136`

### 2.4 Memory Management
Memory management encompasses linear memories (`WASMMemoryInstance`), shared memories across threads, shared heaps, and pluggable memory allocators (`ems`) [core/iwasm/interpreter/wasm_runtime.h:113-166](). Bounds checking is enforced via explicit checks or hardware-accelerated guard pages (`OS_ENABLE_HW_BOUND_CHECK`) utilizing POSIX signal handlers or platform memory protection [core/iwasm/common/wasm_runtime_common.c:178-218]().

For details, see [Memory Management](#2.4).

Sources: `core/iwasm/interpreter/wasm_runtime.h:113-166`, `core/iwasm/common/wasm_runtime_common.c:178-218`

### 2.5 Threads and Execution Environments
The execution environment (`WASMExecEnv`) encapsulates stack boundaries, frame pointers, local execution state, and exception buffers [core/iwasm/aot/aot_runtime.c:25-44](). Strict field offset assertions are maintained between interpreter and AOT frames to allow seamless context sharing [core/iwasm/aot/aot_runtime.c:25-88](). The thread manager coordinates multi-threading clusters, `lib-pthread`, and `wasi-threads`.

For details, see [Threads and Execution Environments](#2.5).

Sources: `core/iwasm/aot/aot_runtime.c:25-88`

### 2.6 Garbage Collection and Reference Types
WAMR implements WebAssembly GC and Reference Types proposals when enabled (`WASM_ENABLE_GC != 0`) [core/iwasm/interpreter/wasm_loader.c:14-17](). This includes internal type representations (`gc_type.h`), managed heap object allocation (`gc_object.h`), reference type tracking, and embedder export bindings (`gc_export.h`) [core/iwasm/common/wasm_runtime_common.c:22-24](), [core/iwasm/aot/aot_runtime.h:13-16]().

For details, see [Garbage Collection and Reference Types](#2.6).

Sources: `core/iwasm/interpreter/wasm_loader.c:14-17`, `core/iwasm/common/wasm_runtime_common.c:22-24`, `core/iwasm/aot/aot_runtime.h:13-16`

---

# Page: Module Loading and Validation

# Module Loading and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
- [core/iwasm/common/wasm_loader_common.c](core/iwasm/common/wasm_loader_common.c)
- [core/iwasm/common/wasm_loader_common.h](core/iwasm/common/wasm_loader_common.h)
- [core/iwasm/common/wasm_runtime_common.c](core/iwasm/common/wasm_runtime_common.c)
- [core/iwasm/common/wasm_runtime_common.h](core/iwasm/common/wasm_runtime_common.h)
- [core/iwasm/include/wasm_export.h](core/iwasm/include/wasm_export.h)
- [core/iwasm/interpreter/wasm.h](core/iwasm/interpreter/wasm.h)
- [core/iwasm/interpreter/wasm_interp_classic.c](core/iwasm/interpreter/wasm_interp_classic.c)
- [core/iwasm/interpreter/wasm_interp_fast.c](core/iwasm/interpreter/wasm_interp_fast.c)
- [core/iwasm/interpreter/wasm_loader.c](core/iwasm/interpreter/wasm_loader.c)
- [core/iwasm/interpreter/wasm_mini_loader.c](core/iwasm/interpreter/wasm_mini_loader.c)
- [core/iwasm/interpreter/wasm_opcode.h](core/iwasm/interpreter/wasm_opcode.h)
- [core/iwasm/interpreter/wasm_runtime.c](core/iwasm/interpreter/wasm_runtime.c)
- [core/iwasm/interpreter/wasm_runtime.h](core/iwasm/interpreter/wasm_runtime.h)

</details>



## Purpose and Scope
This page details the implementation of module loading and binary parsing in the WebAssembly Micro Runtime (WAMR). It covers the core loader (`core/iwasm/interpreter/wasm_loader.c`), the memory-constrained mini loader (`core/iwasm/interpreter/wasm_mini_loader.c`), shared loader utilities and LEB128 decoders (`core/iwasm/common/wasm_loader_common.h`), section parsing routines, and format validation mechanisms used to transform raw WebAssembly binary streams into internal runtime structures such as `WASMModule`.

Sources: `core/iwasm/interpreter/wasm_loader.c:1-30()`, `core/iwasm/interpreter/wasm_runtime.c:58-79()`

---

## Architecture and Loading Data Flow

When an embedder calls `wasm_load()`, the runtime delegates raw binary processing to the loader subsystem. The loader parses the WebAssembly magic number (`\0asm`), the version field, and iterates through standard and custom sections to build a complete `WASMModule` representation.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["wasm_load() core/iwasm/interpreter/wasm_runtime.c"] --> B["wasm_loader_load() core/iwasm/interpreter/wasm_loader.c"]
        B --> C["wasm_loader_load_from_sections() core/iwasm/common/wasm_loader_common.c"]
        B --> D["parse_types() core/iwasm/interpreter/wasm_loader.c"]
        B --> E["parse_imports() core/iwasm/interpreter/wasm_loader.c"]
        B --> F["parse_functions() core/iwasm/interpreter/wasm_loader.c"]
        B --> G["parse_code() core/iwasm/interpreter/wasm_loader.c"]
    end
    subnl["Natural Language Space"]
        H["Embedder API Entry"] --> I["Binary Module Parsing"]
        I --> J["Section Iteration"]
        J --> K["Type/Import Resolution"]
    end
    H -.-> A
    I -.-> B
    J -.-> C
    K -.-> D
```
*Figure 1: Natural Language to Code Entity Mapping for Module Loading.*

Sources: `core/iwasm/interpreter/wasm_runtime.c:58-79()`, `core/iwasm/interpreter/wasm_loader.c:1-50()`

---

## Section Parsing and Validation

The WebAssembly binary format is organized into numbered sections. `wasm_loader.c` iterates through the binary buffer, reading section IDs and payloads while ensuring that all reads remain within buffer bounds.

### Buffer Bounds Checking
To prevent buffer overflow exploits during malformed binary parsing, every read operation validates pointer positions against the buffer end using `check_buf` and `check_buf1` macros [core/iwasm/interpreter/wasm_loader.c:100-136]().

```c
static bool
check_buf(const uint8 *buf, const uint8 *buf_end, uint32 length,
          char *error_buf, uint32 error_buf_size)
{
    if ((uintptr_t)buf + length < (uintptr_t)buf
        || (uintptr_t)buf + length > (uintptr_t)buf_end) {
        set_error_buf(error_buf, error_buf_size,
                      "unexpected end of section or function");
        return false;
    }
    return true;
}
```
Sources: `core/iwasm/interpreter/wasm_loader.c:100-110()`

### Supported Standard Sections
The parser extracts the following sections during loading:
* **Type Section (`1`)**: Function signatures (`WASMFuncType`).
* **Import Section (`2`)**: Imported functions, tables, memories, and globals.
* **Function Section (`3`)**: Mapping of function indices to type indices.
* **Table Section (`4`)**: Table definitions.
* **Memory Section (`5`)**: Linear memory configurations.
* **Global Section (`6`)**: Global variable declarations.
* **Export Section (`7`)**: Exported entities.
* **Start Section (`8`)**: Optional module start function.
* **Element Section (`9`)**: Table initialization segments.
* **Code Section (`10`)**: Function bodies, local variables, and bytecode instructions.
* **Data Section (`11`)**: Linear memory initialization segments.

Sources: `core/iwasm/interpreter/wasm_loader.c:1-185()`

---

## The Mini Loader (`wasm_mini_loader.c`)

For resource-constrained embedded systems where footprint optimization is critical, WAMR provides an alternative loader implementation: `core/iwasm/interpreter/wasm_mini_loader.c`.

```mermaid
graph TD
    subgraph "Loader Selection"
        LoadReq["wasm_load()"] --> CheckMini{"WASM_ENABLE_MINI_LOADER"}
        CheckMini -- "Enabled" --> MiniLoader["wasm_mini_loader.c: load_mini_module()"]
        CheckMini -- "Disabled" --> FullLoader["wasm_loader.c: wasm_loader_load()"]
    end
    subgraph "Execution Target"
        MiniLoader --> InterpOnly["Optimized for Interpreter-only Footprint"]
        FullLoader --> FullRuntime["Supports JIT, AOT, and Interp"]
    end
```
*Figure 2: Execution path between standard loader and mini loader.*

The mini loader strips out heavy validation logic and structures required exclusively by AOT or JIT compilers, parsing only what is strictly necessary to run the classic or fast interpreter.

Sources: `core/iwasm/interpreter/wasm_mini_loader.c:1-63()`, `core/iwasm/interpreter/wasm_runtime.c:58-70()`

---

## Loader Common Utilities and LEB128 Decoding

Variable-length quantity encodings (LEB128) are heavily used in WebAssembly binaries for indices, type lengths, and immediate numeric operands. `core/iwasm/common/wasm_loader_common.h` and its implementation supply shared decoding helpers.

### LEB128 Macros
* `read_leb_int32`: Decodes a signed 32-bit integer.
* `read_leb_uint32`: Decodes an unsigned 32-bit integer.
* `read_leb_int64`: Decodes a signed 64-bit integer.
* `skip_leb`: Advances the pointer past an LEB128 field without parsing its value.

```c
#define read_leb_uint32(p, p_end, res)                                   \
    do {                                                                 \
        uint64 res64;                                                    \
        if (!read_leb((uint8 **)&p, p_end, 32, false, &res64, error_buf, \
                      error_buf_size))                                   \
            goto fail;                                                   \
        res = (uint32)res64;                                             \
    } while (0)
```
Sources: `core/iwasm/interpreter/wasm_loader.c:182-188()`, `core/iwasm/common/wasm_loader_common.h:1-30()`

---

## Opcode Tables and Bytecode Preparation

During code section parsing (`parse_code`), instructions are read from the binary stream. If the fast interpreter or JIT compilation tiers are enabled, raw opcodes may undergo preprocessing or verification against `wasm_opcode.h` definitions.

| Opcode Category | Range / Examples | Description |
|-----------------|------------------|-------------|
| Control Flow    | `0x00` - `0x0c`  | `unreachable`, `nop`, `block`, `loop`, `if`, `else`, `end`, `br` |
| Variable Access | `0x20` - `0x24`  | `local.get`, `local.set`, `local.tee`, `global.get`, `global.set` |
| Memory Ops      | `0x28` - `0x3e`  | `i32.load`, `i64.store`, etc. |
| Numeric Ops     | `0x41` - `0xc4`  | Constants, comparisons, and arithmetic operations |

Sources: `core/iwasm/interpreter/wasm_loader.c:1-50()`, `core/iwasm/interpreter/wasm_mini_loader.c:1-40()`

---

# Page: Interpreters (Classic and Fast)

# Interpreters (Classic and Fast)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
- [core/iwasm/common/wasm_runtime_common.c](core/iwasm/common/wasm_runtime_common.c)
- [core/iwasm/common/wasm_runtime_common.h](core/iwasm/common/wasm_runtime_common.h)
- [core/iwasm/include/wasm_export.h](core/iwasm/include/wasm_export.h)
- [core/iwasm/interpreter/wasm.h](core/iwasm/interpreter/wasm.h)
- [core/iwasm/interpreter/wasm_interp_classic.c](core/iwasm/interpreter/wasm_interp_classic.c)
- [core/iwasm/interpreter/wasm_interp_fast.c](core/iwasm/interpreter/wasm_interp_fast.c)
- [core/iwasm/interpreter/wasm_loader.c](core/iwasm/interpreter/wasm_loader.c)
- [core/iwasm/interpreter/wasm_mini_loader.c](core/iwasm/interpreter/wasm_mini_loader.c)
- [core/iwasm/interpreter/wasm_opcode.h](core/iwasm/interpreter/wasm_opcode.h)
- [core/iwasm/interpreter/wasm_runtime.c](core/iwasm/interpreter/wasm_runtime.c)
- [core/iwasm/interpreter/wasm_runtime.h](core/iwasm/interpreter/wasm_runtime.h)

</details>



## Purpose and Scope

Section 2.2 covers the core bytecode interpreter engines in the WebAssembly Micro Runtime (WAMR): the classic interpreter (`wasm_interp_classic.c`) and the fast interpreter (`wasm_interp_fast.c`). It details their architectural designs, stack frame layouts, operand stack management, opcode dispatch strategies, and the fast-interpreter preprocessing phase that optimizes bytecode execution.

Sources: `core/iwasm/interpreter/wasm_interp_classic.c:1-30` [core/iwasm/interpreter/wasm_interp_classic.c](), `core/iwasm/interpreter/wasm_interp_fast.c:1-30` [core/iwasm/interpreter/wasm_interp_fast.c]()

---

## 1. Interpreter Architecture and Design Overview

WAMR provides two interpreter modes for executing WebAssembly bytecode without prior compilation to native machine code:

1. **Classic Interpreter (`wasm_interp_classic.c`)**: Designed for maximum compatibility, ease of debugging, and support for advanced features like remote debugging, watchpoints, and instruction metering. It uses a clean, standard switch-case dispatch loop.
2. **Fast Interpreter (`wasm_interp_fast.c`)**: Designed for higher execution throughput. It utilizes bytecode preprocessing to fuse instructions, precalculate offsets, and eliminate redundant stack operations, significantly reducing dispatch overhead.

Both interpreters share common definitions for modules, instances, and execution environments managed via `WASMExecEnv` [core/iwasm/common/wasm_exec_env.h]().

Sources: `core/iwasm/interpreter/wasm_interp_classic.c:1-50` [core/iwasm/interpreter/wasm_interp_classic.c](), `core/iwasm/interpreter/wasm_interp_fast.c:1-50` [core/iwasm/interpreter/wasm_interp_fast.c]()

---

## 2. Execution Frames and Operand Stack

Interpreter execution is frame-based. Each function call pushes a new frame onto the WAMR execution stack, tracking local variables, parameters, and the operand stack.

### Stack Layout and Pointers
Within an interpreter frame:
* **`lp` (Local Pointer)**: Points to the base of the function's local variables and parameters.
* **`sp` (Stack Pointer)**: Points to the current top of the operand stack.
* **`ip` (Instruction Pointer)**: Points to the current bytecode instruction being executed.

```mermaid
graph TD
    subgraph WASMExecEnv [WASMExecEnv]
        EE_Env["cur_frame / wasm_stack"]
    end
    subgraph WASMInterpFrame [Interpreter Frame]
        LP["lp (Local Pointer)"]
        SP["sp (Operand Stack Pointer)"]
        IP["ip (Instruction Pointer)"]
    end
    EE_Env --> WASMInterpFrame
    LP --> Locals["Local Variables & Parameters"]
    SP --> Operands["Operand Stack Growth"]
    IP --> Bytecode["WASM Bytecode Stream"]
```
Sources: `core/iwasm/common/wasm_exec_env.h:1-80` [core/iwasm/common/wasm_exec_env.h](), `core/iwasm/interpreter/wasm_interp_classic.c:1-40` [core/iwasm/interpreter/wasm_interp_classic.c]()

---

## 3. Classic Interpreter Implementation (`wasm_interp_classic.c`)

The classic interpreter processes WebAssembly opcodes via a large `switch` statement enclosed in an execution loop. 

### Opcode Dispatch and Execution Flow
* **Fetch-Decode-Execute**: The loop fetches the opcode at `ip`, advances `ip`, and enters the corresponding `case` branch.
* **Bounds Checking**: Memory accesses (`CHECK_MEMORY_OVERFLOW`) dynamically verify offset and length against the linear memory size (`get_linear_mem_size()`) unless hardware-assisted boundary checks (`OS_ENABLE_HW_BOUND_CHECK`) are active.
* **Watchpoints and Debugging**: When `WASM_ENABLE_DEBUG_INTERP` is enabled, watchpoints are checked on memory operations via macros like `CHECK_WATCHPOINT`.

```mermaid
graph TD
    Fetch["Fetch Opcode from ip"] --> Switch["Switch on Opcode"]
    Switch --> CaseMath["Arithmetic / Numeric Ops"]
    Switch --> CaseMem["Memory Load / Store (CHECK_MEMORY_OVERFLOW)"]
    Switch --> CaseControl["Control Flow (br, call, return)"]
    CaseMath --> Next["Advance ip & Loop"]
    CaseMem --> Next
    CaseControl --> Next
```
Sources: `core/iwasm/interpreter/wasm_interp_classic.c:50-148` [core/iwasm/interpreter/wasm_interp_classic.c]()

---

## 4. Fast Interpreter (`wasm_interp_fast.c`) and Preprocessing

The fast interpreter optimizes execution by transforming standard WAMR bytecodes during module loading or instantiation into an optimized intermediate format.

### Key Optimization Strategies
1. **Instruction Fusion**: Frequently occurring sequences (e.g., loading a local variable followed immediately by an addition) are combined into specialized fused opcodes.
2. **Direct Indexing**: Variable indices and constant offsets are resolved to direct pointers during preprocessing, removing runtime symbol/index lookup overhead.
3. **Instruction Metering**: Integrated directly into the fast dispatch loop via `CHECK_INSTRUCTION_LIMIT()` to support deterministic execution limits.

Sources: `core/iwasm/interpreter/wasm_interp_fast.c:1-104` [core/iwasm/interpreter/wasm_interp_fast.c](), `core/iwasm/interpreter/wasm_mini_loader.c:1-80` [core/iwasm/interpreter/wasm_mini_loader.c]()

---

## 5. Runtime State Transitions and Error Handling

Both classic and fast interpreters handle traps and exceptions uniformly by updating the instance exception state in `WASMModuleInstance` and unwinding the interpreter stack frames.

* **Exception IDs**: Traps such as integer division by zero (`EXCE_INTEGER_DIVIDE_BY_ZERO`), out-of-bounds memory access (`EXCE_OUT_OF_BOUNDS_MEMORY_ACCESS`), or stack overflow (`EXCE_OPERAND_STACK_OVERFLOW`) set explicit exception codes.
* **Multi-threading Support**: In multi-threading modes (`WASM_ENABLE_THREAD_MGR`), linear memory size checks fetch dynamically updated boundaries on each access to safely handle concurrent `memory.grow` operations.

Sources: `core/iwasm/interpreter/wasm_runtime.h:51-88` [core/iwasm/interpreter/wasm_runtime.h](), `core/iwasm/interpreter/wasm_interp_classic.c:38-47` [core/iwasm/interpreter/wasm_interp_classic.c]()

---

# Page: AOT Runtime and Relocation

# AOT Runtime and Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/aot_intrinsic.c](core/iwasm/aot/aot_intrinsic.c)
- [core/iwasm/aot/aot_intrinsic.h](core/iwasm/aot/aot_intrinsic.h)
- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_reloc.h](core/iwasm/aot/aot_reloc.h)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
- [core/iwasm/aot/arch/aot_reloc_aarch64.c](core/iwasm/aot/arch/aot_reloc_aarch64.c)
- [core/iwasm/aot/arch/aot_reloc_arm.c](core/iwasm/aot/arch/aot_reloc_arm.c)
- [core/iwasm/aot/arch/aot_reloc_riscv.c](core/iwasm/aot/arch/aot_reloc_riscv.c)
- [core/iwasm/aot/arch/aot_reloc_thumb.c](core/iwasm/aot/arch/aot_reloc_thumb.c)
- [core/iwasm/common/wasm_runtime_common.c](core/iwasm/common/wasm_runtime_common.c)
- [core/iwasm/common/wasm_runtime_common.h](core/iwasm/common/wasm_runtime_common.h)
- [core/iwasm/compilation/aot_emit_compare.c](core/iwasm/compilation/aot_emit_compare.c)
- [core/iwasm/compilation/aot_emit_compare.h](core/iwasm/compilation/aot_emit_compare.h)
- [core/iwasm/compilation/aot_emit_const.c](core/iwasm/compilation/aot_emit_const.c)
- [core/iwasm/compilation/aot_emit_conversion.c](core/iwasm/compilation/aot_emit_conversion.c)
- [core/iwasm/compilation/aot_emit_numberic.c](core/iwasm/compilation/aot_emit_numberic.c)
- [core/iwasm/include/wasm_export.h](core/iwasm/include/wasm_export.h)
- [core/iwasm/interpreter/wasm.h](core/iwasm/interpreter/wasm.h)
- [core/iwasm/interpreter/wasm_interp_classic.c](core/iwasm/interpreter/wasm_interp_classic.c)
- [core/iwasm/interpreter/wasm_interp_fast.c](core/iwasm/interpreter/wasm_interp_fast.c)
- [core/iwasm/interpreter/wasm_loader.c](core/iwasm/interpreter/wasm_loader.c)
- [core/iwasm/interpreter/wasm_mini_loader.c](core/iwasm/interpreter/wasm_mini_loader.c)
- [core/iwasm/interpreter/wasm_runtime.c](core/iwasm/interpreter/wasm_runtime.c)
- [core/iwasm/interpreter/wasm_runtime.h](core/iwasm/interpreter/wasm_runtime.h)
- [core/shared/platform/zephyr/zephyr_socket.c](core/shared/platform/zephyr/zephyr_socket.c)
- [zephyr/CMakeLists.txt](zephyr/CMakeLists.txt)
- [zephyr/Kconfig](zephyr/Kconfig)
- [zephyr/module.yml](zephyr/module.yml)

</details>



## Purpose and Scope

This page documents the Ahead-of-Time (AOT) execution subsystem in WAMR (`core/iwasm/aot/`), which allows compiled WebAssembly modules (`.aot` files) to run with near-native performance. It details the AOT loader and runtime structures, per-architecture relocation handling, execution intrinsics, and Execute-In-Place (XIP) capabilities for constrained embedded targets.

---

## 1. AOT Module Loading and Data Structures

The AOT runtime environment parses custom binary packages containing compiled native machine code and metadata. Unlike interpreted Wasm modules, an AOT module combines target architecture specifications, text sections containing machine instructions, relocation tables, and initialization data.

The core data structures governing AOT modules and their instantiation are defined in `[core/iwasm/aot/aot_runtime.h]()`. The `AOTModule` structure holds parsed section data, types, import/export tables, and pointers to compiled functions [core/iwasm/aot/aot_runtime.h:163-229]().

```
AOT Section Parsing and Module Loading Flow
```
```mermaid
graph TD
    A["wasm_binary_file"] --> B["aot_loader.c:aot_loader_load"]
    B --> C["AOTSectionType (AOT_SECTION_TYPE_TARGET_INFO)"]
    B --> D["AOTSectionType (AOT_SECTION_TYPE_TEXT)"]
    B --> E["AOTSectionType (AOT_SECTION_TYPE_RELOCATION)"]
    C --> F["AOTModule structure"]
    D --> F
    E --> F
    F --> G["aot_runtime.c:aot_instantiate"]
    G --> H["AOTModuleInstanceExtra"]

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
```
Sources: `[core/iwasm/aot/aot_loader.c:1-120](), [core/iwasm/aot/aot_runtime.h:39-147]()`

The loader reads specific section types designated by `AOTSectionType` enum values (`AOT_SECTION_TYPE_TARGET_INFO`, `AOT_SECTION_TYPE_INIT_DATA`, `AOT_SECTION_TYPE_TEXT`, `AOT_SECTION_TYPE_FUNCTION`, `AOT_SECTION_TYPE_EXPORT`, and `AOT_SECTION_TYPE_RELOCATION`) [core/iwasm/aot/aot_runtime.h:39-52](). 

During instantiation (`aot_runtime.c`), runtime environments bind execution contexts (`WASMExecEnv`) with stack frames and memory maps. Static assertions enforce precise layout alignment between `WASMExecEnv` fields and hardcoded offsets expected by the compiler backend [core/iwasm/aot/aot_runtime.c:25-44]().

Sources: `[core/iwasm/aot/aot_loader.c:1-218](), [core/iwasm/aot/aot_runtime.c:25-92]()`

---

## 2. Per-Architecture Relocation Handling

AOT compiled objects contain unresolved symbol references and relative addresses that must be adjusted when loaded into memory. The relocation layer (`aot_reloc.h` and target-specific handlers in `arch/`) processes these entries based on the host target architecture.

Relocation metadata is organized via `AOTRelocation` and `AOTRelocationGroup` structures, storing offsets, addends, relocation types, and symbol indices [core/iwasm/aot/aot_runtime.h:73-95]().

```
Architecture Relocation Binding Flow
```
```mermaid
graph TD
    A["AOTRelocationGroup"] --> B["aot_loader.c:apply_relocations"]
    B --> C{"Target Architecture"}
    C -->|"ARM"| D["aot_reloc_arm.c"]
    C -->|"AArch64"| E["aot_reloc_aarch64.c"]
    C -->|"X86_64"| F["aot_reloc_x86_64.c"]
    C -->|"RISCV"| G["aot_reloc_riscv.c"]
    C -->|"Thumb"| H["aot_reloc_thumb.c"]
    D --> I["Resolved Memory Addresses"]
    E --> I
    F --> I
    G --> I
    H --> I

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:none
```
Sources: `[core/iwasm/aot/aot_loader.c:1-50](), [core/iwasm/aot/aot_reloc.h:1-80](), [core/iwasm/aot/arch/aot_reloc_arm.c:1-30]()`

Supported relocation architectures include:
- **ARM & Thumb**: Handles thumb-specific branching and relative offset adjustments (`[core/iwasm/aot/arch/aot_reloc_arm.c](), [core/iwasm/aot/arch/aot_reloc_thumb.c]()`).
- **AArch64**: Processes 64-bit data/instruction address patching (`[core/iwasm/aot/arch/aot_reloc_aarch64.c]()`).
- **RISC-V**: Manages `R_RISCV_HI20`, `R_RISCV_LO12_I`, and branch targets (`[core/iwasm/aot/arch/aot_reloc_riscv.c]()`).

Sources: `[core/iwasm/aot/aot_reloc.h:1-100](), [core/iwasm/aot/aot_loader.c:1-100]()`

---

## 3. AOT Intrinsics

AOT-compiled code cannot rely directly on complex virtual machine dispatch loops, so it invokes runtime helper functions known as **intrinsics**. These routines handle operations that require runtime checks or state updates, such as bounds checking, memory growth, floating-point emulation, and garbage collection object allocations.

Intrinsics are declared in `[core/iwasm/aot/aot_intrinsic.h]()` and implemented in `[core/iwasm/aot/aot_intrinsic.c]()`. They are linked during the relocation phase when absolute symbols pointing to runtime helper functions are resolved.

Key categories of intrinsics include:
- **Memory Operations**: Bounds validation and multi-memory access helpers.
- **Exception Raising**: Setting trap codes (e.g., division by zero, null reference) inside `WASMExecEnv`.
- **GC Integration**: Object creation, type checks, and barriers when `WASM_ENABLE_GC` is active.

Sources: `[core/iwasm/aot/aot_intrinsic.h:1-50](), [core/iwasm/aot/aot_intrinsic.c:1-100]()`

---

## 4. Execute-In-Place (XIP) Support

Execute-In-Place (XIP) allows memory-constrained embedded platforms (such as microcontrollers running Zephyr or NuttX) to execute AOT-compiled Wasm modules directly from non-volatile storage (Flash memory) without copying the text segment into RAM.

To support XIP, the AOT loader distinguishes between read-only sections (text and target metadata) and writeable sections (data segments, globals, and instance states):
1. **Flash Resident Text**: Machine code sections remain in Flash. Relocations are calculated relative to fixed Flash base addresses or using position-independent code (PIC) generation.
2. **RAM Relocation Data**: Dynamic allocations, global variables, and instance contexts are allocated in RAM.
3. **Pointer Adjustments**: `AOTModuleInstanceExtra` manages pointers like `shared_heap_base_addr_adj` to simplify address translation within compiled code blocks [core/iwasm/aot/aot_runtime.h:119-147]().

Sources: `[core/iwasm/common/wasm_runtime_common.c:90-100](), [core/iwasm/aot/aot_runtime.h:119-147]()`

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/common/wasm_memory.c](core/iwasm/common/wasm_memory.c)
- [core/iwasm/common/wasm_memory.h](core/iwasm/common/wasm_memory.h)
- [core/iwasm/common/wasm_shared_memory.c](core/iwasm/common/wasm_shared_memory.c)
- [core/iwasm/common/wasm_shared_memory.h](core/iwasm/common/wasm_shared_memory.h)
- [core/shared/mem-alloc/ems/ems_alloc.c](core/shared/mem-alloc/ems/ems_alloc.c)
- [core/shared/mem-alloc/ems/ems_gc.h](core/shared/mem-alloc/ems/ems_gc.h)
- [core/shared/mem-alloc/ems/ems_gc_internal.h](core/shared/mem-alloc/ems/ems_gc_internal.h)
- [core/shared/mem-alloc/ems/ems_hmu.c](core/shared/mem-alloc/ems/ems_hmu.c)
- [core/shared/mem-alloc/ems/ems_kfc.c](core/shared/mem-alloc/ems/ems_kfc.c)
- [core/shared/mem-alloc/mem_alloc.c](core/shared/mem-alloc/mem_alloc.c)
- [core/shared/mem-alloc/mem_alloc.h](core/shared/mem-alloc/mem_alloc.h)
- [tests/unit/linear-memory-wasm/linear_memory_wasm_test.cc](tests/unit/linear-memory-wasm/linear_memory_wasm_test.cc)
- [tests/unit/mem-alloc/CMakeLists.txt](tests/unit/mem-alloc/CMakeLists.txt)
- [tests/unit/mem-alloc/mem_alloc_test.c](tests/unit/mem-alloc/mem_alloc_test.c)
- [tests/unit/mem-alloc/test_runner.c](tests/unit/mem-alloc/test_runner.c)
- [tests/unit/shared-heap/CMakeLists.txt](tests/unit/shared-heap/CMakeLists.txt)
- [tests/unit/shared-heap/shared_heap_test.cc](tests/unit/shared-heap/shared_heap_test.cc)
- [tests/unit/shared-heap/wasm-apps/CMakeLists.txt](tests/unit/shared-heap/wasm-apps/CMakeLists.txt)
- [tests/unit/shared-heap/wasm-apps/additional/test_runtime.wat](tests/unit/shared-heap/wasm-apps/additional/test_runtime.wat)
- [tests/unit/shared-heap/wasm-apps/additional/test_sandbox.wat](tests/unit/shared-heap/wasm-apps/additional/test_sandbox.wat)
- [tests/unit/shared-heap/wasm-apps/test.c](tests/unit/shared-heap/wasm-apps/test.c)
- [tests/unit/shared-heap/wasm-apps/test_addr_conv.c](tests/unit/shared-heap/wasm-apps/test_addr_conv.c)

</details>



This page details the memory management architecture of the WebAssembly Micro Runtime (WAMR). It covers linear memory allocation, thread-shared memory synchronization, multi-instance shared heaps, the Embedded Memory System (EMS) allocator, and bounds-checking enforcement strategies.

---

## 2.4.1 Linear Memory Architecture and Lifecycle

Linear memory in WAMR provides the flat address space required by WebAssembly modules. It is managed via runtime APIs that handle memory instantiation, page resizing, and deallocation.

The core interface for linear memory allocation is defined in `core/iwasm/common/wasm_memory.h` and implemented in `core/iwasm/common/wasm_memory.c`. When a module instance requests linear memory, the runtime invokes `wasm_allocate_linear_memory()` to reserve address space based on initial and maximum page constraints [core/iwasm/common/wasm_memory.h:148-151]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["wasm_runtime_memory_init()"] --> B["wasm_allocate_linear_memory()"]
        B --> C["wasm_deallocate_linear_memory()"]
        B --> D["wasm_runtime_set_mem_bound_check_bytes()"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```

*Figure 1: Linear Memory API Flow*

The macro `GET_LINEAR_MEMORY_SIZE` and `SET_LINEAR_MEMORY_SIZE` abstract memory size retrieval and mutation, handling atomic operations when shared memory is enabled across threads [core/iwasm/common/wasm_memory.h:19-42]().

Sources:
- `core/iwasm/common/wasm_memory.h` [core/iwasm/common/wasm_memory.h:1-157]()
- `core/iwasm/common/wasm_memory.c` [core/iwasm/common/wasm_memory.c:1-242]()

---

## 2.4.2 Shared Memory and Atomics

When WebAssembly threads and shared memory proposals are enabled, multiple execution environments can access the same linear memory instance. WAMR coordinates this using reference counting and a global shared memory lock `g_shared_memory_lock` [core/iwasm/common/wasm_shared_memory.c:24-24]().

Reference management is handled by `shared_memory_inc_reference()` and `shared_memory_dec_reference()` [core/iwasm/common/wasm_shared_memory.c:80-111](). Atomic wait and notify operations (`wasm_runtime_atomic_wait` and `wasm_runtime_atomic_notify`) use an internal hash map (`wait_map`) to park and wake threads waiting on specific memory addresses [core/iwasm/common/wasm_shared_memory.c:47-57, 120-174]().

```mermaid
graph TD
    subcode2["Code Entity Space"]
        A2["wasm_shared_memory_init()"] --> B2["shared_memory_inc_reference()"]
        A2 --> C2["wasm_runtime_atomic_wait()"]
        A2 --> D2["wasm_runtime_atomic_notify()"]
        B2 --> E2["shared_memory_dec_reference()"]
    end

    style A2 fill:none,stroke:#000,stroke-width:1px
    style B2 fill:none,stroke:#000,stroke-width:1px
    style C2 fill:none,stroke:#000,stroke-width:1px
    style D2 fill:none,stroke:#000,stroke-width:1px
    style E2 fill:none,stroke:#000,stroke-width:1px
```

*Figure 2: Shared Memory and Atomics Subsystem*

Sources:
- `core/iwasm/common/wasm_shared_memory.h` [core/iwasm/common/wasm_shared_memory.h:1-63]()
- `core/iwasm/common/wasm_shared_memory.c` [core/iwasm/common/wasm_shared_memory.c:1-263]()

---

## 2.4.3 Shared Heap Architecture

WAMR supports a **Shared Heap** feature (`WASMSharedHeap`), allowing distinct module instances to allocate from and share a common heap pool outside their isolated linear memories [core/iwasm/common/wasm_memory.h:84-124]().

Shared heaps are created via `wasm_runtime_create_shared_heap()` and can be chained or attached to module instances using `wasm_runtime_attach_shared_heap()` [core/iwasm/common/wasm_memory.h:89-103](). Under hardware bound-check configurations, the runtime maps an 8GB virtual address region to safely trap out-of-bounds accesses within the shared heap [core/iwasm/common/wasm_memory.c:184-216]().

```mermaid
graph TD
    SH_Init["wasm_runtime_create_shared_heap"] --> SH_Create["create_runtime_managed_shared_heap"]
    SH_Create --> SH_Attach["wasm_runtime_attach_shared_heap"]
    SH_Attach --> SH_Malloc["wasm_runtime_shared_heap_malloc"]
    SH_Malloc --> SH_Free["wasm_runtime_shared_heap_free"]
    SH_Attach --> SH_Detach["wasm_runtime_detach_shared_heap"]
    SH_Detach --> SH_Destroy["destroy_runtime_managed_shared_heap"]

    style SH_Init fill:none,stroke:#000,stroke-width:1px
    style SH_Create fill:none,stroke:#000,stroke-width:1px
    style SH_Attach fill:none,stroke:#000,stroke-width:1px
    style SH_Malloc fill:none,stroke:#000,stroke-width:1px
    style SH_Free fill:none,stroke:#000,stroke-width:1px
    style SH_Detach fill:none,stroke:#000,stroke-width:1px
    style SH_Destroy fill:none,stroke:#000,stroke-width:1px
```

*Figure 3: Shared Heap Lifecycle Flow*

Sources:
- `core/iwasm/common/wasm_memory.c` [core/iwasm/common/wasm_memory.c:144-242]()
- `core/iwasm/common/wasm_memory.h` [core/iwasm/common/wasm_memory.h:84-124]()
- `tests/unit/shared-heap/shared_heap_test.cc` [tests/unit/shared-heap/shared_heap_test.cc:113-153]()

---

## 2.4.4 Memory Allocators: Embedded Memory System (EMS)

When configured as the default allocator (`DEFAULT_MEM_ALLOCATOR == MEM_ALLOCATOR_EMS`), WAMR uses the EMS heap implementation for internal runtime allocations and garbage-collected heaps [core/shared/mem-alloc/mem_alloc.c:9-11]().

### Heap Initialization and Structure
EMS separates the heap control structure from the memory pool. It supports pool initialization via `gc_init_with_pool()` and split structure/pool initialization via `gc_init_with_struct_and_pool()` [core/shared/mem-alloc/ems/ems_kfc.c:60-91]().

```mermaid
graph TD
    GC_Init["gc_init_with_pool / gc_init_with_struct_and_pool"] --> EMS_Internal["gc_init_internal"]
    EMS_Internal --> AllocVO["gc_alloc_vo / gc_alloc_wo"]
    AllocVO --> AllocAligned["gc_alloc_vo_aligned"]
    AllocAligned --> FreeVO["gc_free_vo"]
    FreeVO --> GC_Destroy["gc_destroy_with_pool"]

    style GC_Init fill:none,stroke:#000,stroke-width:1px
    style EMS_Internal fill:none,stroke:#000,stroke-width:1px
    style AllocVO fill:none,stroke:#000,stroke-width:1px
    style AllocAligned fill:none,stroke:#000,stroke-width:1px
    style FreeVO fill:none,stroke:#000,stroke-width:1px
    style GC_Destroy fill:none,stroke:#000,stroke-width:1px
```

*Figure 4: EMS Allocator Code Entity Pipeline*

### Aligned Memory Allocation Layout
EMS implements aligned allocations (e.g., for SIMD or hardware requirements) through over-allocation and metadata embedding [core/shared/mem-alloc/ems/ems_gc_internal.h:97-172](). A magic marker and offset are stored immediately preceding the aligned user pointer.

| HMU Header (4 bytes) | Padding (variable) | Offset (4 bytes) | Magic Marker (4 bytes) | Aligned Data (size) | Padding (overhead) |
|---|---|---|---|---|---|

Sources:
- `core/shared/mem-alloc/ems/ems_alloc.c` [core/shared/mem-alloc/ems/ems_alloc.c:1-209]()
- `core/shared/mem-alloc/ems/ems_kfc.c` [core/shared/mem-alloc/ems/ems_kfc.c:1-178]()
- `core/shared/mem-alloc/ems/ems_gc.h` [core/shared/mem-alloc/ems/ems_gc.h:1-263]()
- `core/shared/mem-alloc/mem_alloc.c` [core/shared/mem-alloc/mem_alloc.c:1-127]()

---

## 2.4.5 Bounds Checks and Memory Protection

To guarantee sandboxing, WAMR validates every load and store operation against the linear memory bounds. Bounds checking can be enabled or configured dynamically via `is_bounds_checks_enabled()` [core/iwasm/common/wasm_memory.c:130-142]().

Depending on platform capabilities (`OS_ENABLE_HW_BOUND_CHECK`), WAMR can leverage hardware memory management units (MMUs) by mapping guard pages or wide address ranges (e.g., 8GB virtual mappings) so that invalid load/store offsets naturally trigger segmentation faults that the runtime catches and converts into WebAssembly traps [core/iwasm/common/wasm_memory.c:195-204](). When hardware bound checks are disabled, explicit software checks are injected during compilation or interpretation.

Sources:
- `core/iwasm/common/wasm_memory.c` [core/iwasm/common/wasm_memory.c:130-208]()

---

# Page: Threads and Execution Environments

# Threads and Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/common/wasm_exec_env.c](core/iwasm/common/wasm_exec_env.c)
- [core/iwasm/common/wasm_exec_env.h](core/iwasm/common/wasm_exec_env.h)
- [core/iwasm/libraries/lib-pthread/lib_pthread_wrapper.c](core/iwasm/libraries/lib-pthread/lib_pthread_wrapper.c)
- [core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads_wrapper.c](core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads_wrapper.c)
- [core/iwasm/libraries/lib-wasi-threads/test/common.h](core/iwasm/libraries/lib-wasi-threads/test/common.h)
- [core/iwasm/libraries/lib-wasi-threads/test/create_threads_until_limit.c](core/iwasm/libraries/lib-wasi-threads/test/create_threads_until_limit.c)
- [core/iwasm/libraries/lib-wasi-threads/test/global_atomic.c](core/iwasm/libraries/lib-wasi-threads/test/global_atomic.c)
- [core/iwasm/libraries/lib-wasi-threads/test/global_lock.c](core/iwasm/libraries/lib-wasi-threads/test/global_lock.c)
- [core/iwasm/libraries/lib-wasi-threads/test/sync_primitives.h](core/iwasm/libraries/lib-wasi-threads/test/sync_primitives.h)
- [core/iwasm/libraries/lib-wasi-threads/test/trap_after_main_thread_finishes.c](core/iwasm/libraries/lib-wasi-threads/test/trap_after_main_thread_finishes.c)
- [core/iwasm/libraries/lib-wasi-threads/test/update_shared_data_and_alloc_heap.c](core/iwasm/libraries/lib-wasi-threads/test/update_shared_data_and_alloc_heap.c)
- [core/iwasm/libraries/thread-mgr/thread_manager.c](core/iwasm/libraries/thread-mgr/thread_manager.c)
- [core/iwasm/libraries/thread-mgr/thread_manager.h](core/iwasm/libraries/thread-mgr/thread_manager.h)
- [doc/pthread_impls.md](doc/pthread_impls.md)
- [doc/pthread_library.md](doc/pthread_library.md)
- [samples/wasi-threads/wasm-apps/no_pthread.c](samples/wasi-threads/wasm-apps/no_pthread.c)
- [samples/wasi-threads/wasm-apps/wasi_thread_start.h](samples/wasi-threads/wasm-apps/wasi_thread_start.h)
- [samples/wasm-c-api-imports/CMakeLists.txt](samples/wasm-c-api-imports/CMakeLists.txt)
- [samples/wasm-c-api-imports/README.md](samples/wasm-c-api-imports/README.md)
- [samples/wasm-c-api-imports/host/example1.c](samples/wasm-c-api-imports/host/example1.c)
- [samples/wasm-c-api-imports/wasm/CMakeLists.txt](samples/wasm-c-api-imports/wasm/CMakeLists.txt)
- [samples/wasm-c-api-imports/wasm/send_recv.c](samples/wasm-c-api-imports/wasm/send_recv.c)

</details>



This section covers the architecture of thread management, execution contexts, and multithreading support within WebAssembly Micro Runtime (WAMR). It details the core execution environment structure (`WASMExecEnv`), thread manager clusters (`WASMCluster`), and the two available multithreading models: the legacy custom library (`lib-pthread`) and the standards-compliant proposal implementation (`wasi-threads`).

---

## 2.5.1 Execution Environment (`WASMExecEnv`)

The `WASMExecEnv` structure acts as the per-thread execution context in WAMR. It maintains state across interpreter frames or AOT execution, including stack bounds, module instance references, suspend flags, and debugging variables.

Each thread running WebAssembly code requires its own `WASMExecEnv`, which is allocated via `wasm_exec_env_create()` and freed via `wasm_exec_env_destroy()` [core/iwasm/common/wasm_exec_env.c:137-220]().

Key fields within `WASMExecEnv` include:
- `module_inst`: Points to the active `WASMModuleInstanceCommon` for the thread [core/iwasm/common/wasm_exec_env.h:50]().
- `cur_frame`: Points to the current interpreter or AOT frame (`WASMInterpFrame`) [core/iwasm/common/wasm_exec_env.h:42]().
- `wasm_stack`: Defines the bottom, top, and top boundary of the WebAssembly evaluation stack [core/iwasm/common/wasm_exec_env.h:81-88]().
- `aux_stack_bottom` and `aux_stack_boundary`: Establish the boundaries of the auxiliary stack (C shadow stack) used for local variables and native function frames [core/iwasm/common/wasm_exec_env.h:64-68]().
- `suspend_flags`: Used for asynchronous thread suspension, termination, and debugging [core/iwasm/common/wasm_exec_env.h:62]().
- `cluster`: A pointer to the parent `WASMCluster` when thread management is enabled [core/iwasm/common/wasm_exec_env.h:115]().

```mermaid
graph TD
    subcode ["Code Entity Space"]
        EE["WASMExecEnv"] --> MI["WASMModuleInstanceCommon"]
        EE --> CF["WASMInterpFrame"]
        EE --> WS["wasm_stack"]
        EE --> AS["aux_stack_bottom"]
        EE --> CL["WASMCluster"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

*Sources: [core/iwasm/common/wasm_exec_env.h:37-174](), [core/iwasm/common/wasm_exec_env.c:137-220]()*

---

## 2.5.2 Thread Manager and Clusters (`WASMCluster`)

When thread management is enabled (`WASM_ENABLE_THREAD_MGR != 0`), WAMR groups threads sharing the same module instance and linear memory into a coordination structure called `WASMCluster` [core/iwasm/libraries/thread-mgr/thread_manager.h:26-64]().

### Cluster Architecture
The `WASMCluster` structure manages:
- `lock`: A `korp_mutex` protecting the cluster state [core/iwasm/libraries/thread-mgr/thread_manager.h:29]().
- `exec_env_list`: A linked list of all `WASMExecEnv` execution environments belonging to the cluster [core/iwasm/libraries/thread-mgr/thread_manager.h:30]().
- Auxiliary stack segmentation: When heap auxiliary stack allocation is disabled, the cluster partitions the linear memory stack space into segments capped by `CLUSTER_MAX_THREAD_NUM` [core/iwasm/libraries/thread-mgr/thread_manager.h:32-41]().

```mermaid
graph TD
    TM["thread_manager_init"] --> CL["WASMCluster"]
    CL --> EL["exec_env_list"]
    EL --> EE1["WASMExecEnv Thread 1"]
    EL --> EE2["WASMExecEnv Thread 2"]
    CL --> STK["wasm_cluster_allocate_aux_stack"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

### Auxiliary Stack Management
Functions like `wasm_cluster_allocate_aux_stack()` and `wasm_cluster_free_aux_stack()` handle the allocation and release of shadow stacks for spawned threads [core/iwasm/libraries/thread-mgr/thread_manager.c:135-213](). If `WASM_ENABLE_HEAP_AUX_STACK_ALLOCATION` is enabled, shadow stacks are dynamically allocated from the WAMR heap instead of predefined linear memory segments [core/iwasm/libraries/thread-mgr/thread_manager.c:139-149]().

*Sources: [core/iwasm/libraries/thread-mgr/thread_manager.h:26-64](), [core/iwasm/libraries/thread-mgr/thread_manager.c:45-213]() *

---

## 2.5.3 Pthread Library Implementation (`lib-pthread`)

The legacy `lib-pthread` implementation (`WAMR_BUILD_LIB_PTHREAD`) maps POSIX thread APIs (`pthread_create`, `pthread_mutex_*`, etc.) directly to host routines via a custom WAMR ABI [doc/pthread_impls.md:12-42]().

### Data Structures
- `ClusterInfoNode`: Links a `WASMCluster` with a thread-info map, thread-specific key storage, and thread lists [core/iwasm/libraries/lib-pthread/lib_pthread_wrapper.c:90-100]().
- `ThreadInfoNode`: Tracks individual thread states, handles, join status, and underlying synchronization primitives (`korp_tid`, `korp_mutex`, `korp_cond`, `korp_sem`) [core/iwasm/libraries/lib-pthread/lib_pthread_wrapper.c:102-123]().

### Build Constraints
`lib-pthread` expects WebAssembly modules not to link the standard `wasi-libc` pthread stubs, requiring compilation with WAMR's builtin libc sysroot or explicit handling of undefined symbols [doc/pthread_library.md:38-68]().

*Sources: [core/iwasm/libraries/lib-pthread/lib_pthread_wrapper.c:90-206](), [doc/pthread_impls.md:12-42]()*

---

## 2.5.4 WASI Threads (`wasi-threads`)

The modern multi-threading standard supported by WAMR is based on the WebAssembly `wasi-threads` and `threads` proposals (`WAMR_BUILD_LIB_WASI_THREADS`) [doc/pthread_impls.md:43-75]().

### Spawning Flow
When an application invokes `wasi_thread_spawn`, WAMR intercepts the call via `thread_spawn_wrapper()` [core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads_wrapper.c:73-143]().

```mermaid
graph TD
    TSW["thread_spawn_wrapper"] --> INS["wasm_runtime_instantiate_internal"]
    INS --> DUP["wasm_cluster_dup_c_api_imports"]
    DUP --> LKP["wasm_runtime_lookup_function"]
    LKP --> CCT["wasm_cluster_create_thread"]
    CCT --> TSTART["thread_start"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

1. **Instantiation**: A new module instance (`new_module_inst`) is instantiated sharing linear memory with the parent instance [core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads_wrapper.c:94-96]().
2. **Context Duplication**: C-API imports and native contexts are inherited using `wasm_cluster_dup_c_api_imports()` and `wasm_native_inherit_contexts()` [core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads_wrapper.c:98-101]().
3. **Routine Lookup**: The runtime resolves the `wasi_thread_start` function inside the new module instance [core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads_wrapper.c:103-109]().
4. **Thread Creation**: `wasm_cluster_create_thread()` spawns the host thread, which executes `thread_start()` to enter WebAssembly execution [core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads_wrapper.c:49-70, 124-125]().

*Sources: [core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads_wrapper.c:49-172](), [doc/pthread_impls.md:43-75]()*

---

# Page: Garbage Collection and Reference Types

# Garbage Collection and Reference Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/common/gc/gc_common.c](core/iwasm/common/gc/gc_common.c)
- [core/iwasm/common/gc/gc_object.c](core/iwasm/common/gc/gc_object.c)
- [core/iwasm/common/gc/gc_object.h](core/iwasm/common/gc/gc_object.h)
- [core/iwasm/common/gc/gc_type.h](core/iwasm/common/gc/gc_type.h)
- [core/iwasm/include/gc_export.h](core/iwasm/include/gc_export.h)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation of the WebAssembly Garbage Collection (GC) and Reference Types proposals within WAMR (wasm-micro-runtime). It describes how reference types, defined types (structs, arrays, functions), object headers, heap allocations, and garbage collection rooting mechanisms are implemented across `core/iwasm/include/gc_export.h`, `core/iwasm/common/gc/gc_type.h`, `core/iwasm/common/gc/gc_object.h`, and associated source files.

---

## 1. Reference Types and Type System

The WAMR type system supports both primitive types and rich WebAssembly reference and GC types. Reference types include abstract references (`funcref`, `externref`, `anyref`, `eqref`, `i31ref`, `structref`, `arrayref`), concrete heap types (`(ref ht)`, `(ref null ht)`), and string reference types (`stringref`, `stringview_wtf8`, etc.).

### Type Representation and Normalization
Value and heap types are enumerated in `core/iwasm/include/gc_export.h:23-69` using `wasm_value_type_enum` and `wasm_heap_type_enum`. The runtime normalizes reference types via `wasm_ref_type_normalize` [core/iwasm/common/gc/gc_common.c:16-63](), which validates value types, extracts nullability flags, and maps heap type parameters.

Defined types—such as function types (`WASMFuncType`), struct types (`WASMStructType`), and array types (`WASMArrayType`)—are queried using routines like `wasm_get_defined_type_count` and `wasm_get_defined_type` [core/iwasm/common/gc/gc_common.c:65-109](). Subtyping relationships, equality checks, and type flag inspections are provided via `gc_type.h` [core/iwasm/common/gc/gc_type.h:27-111]().

```mermaid
graph TD
    subgraph "Natural Language: Type System Entities"
        A["Wasm Value Type"] --> B["wasm_value_type_enum"]
        C["Heap Type"] --> D["wasm_heap_type_enum"]
        E["Reference Type Descriptor"] --> F["wasm_ref_type_t"]
        G["Defined Type"] --> H["WASMFuncType / WASMStructType / WASMArrayType"]
    end

    subgraph "Code Entity Space"
        B --> I["core/iwasm/include/gc_export.h:23"]
        D --> J["core/iwasm/include/gc_export.h:53"]
        F --> K["core/iwasm/include/gc_export.h:115"]
        H --> L["core/iwasm/common/gc/gc_type.h:93"]
    end
```
*Diagram 1: Type System Code Entity Map*

Sources:
- `core/iwasm/include/gc_export.h` [core/iwasm/include/gc_export.h:23-69]()
- `core/iwasm/common/gc/gc_common.c` [core/iwasm/common/gc/gc_common.c:16-109]()
- `core/iwasm/common/gc/gc_type.h` [core/iwasm/common/gc/gc_type.h:27-111]()

---

## 2. GC Object Layout and Header Tagging

All runtime-managed heap objects share a common memory layout headed by `WASMObjectHeader` [core/iwasm/common/gc/gc_object.h:26-39](). Because allocated memory addresses are 8-byte aligned, the lowest 3 bits of the header pointer are utilized as flags:

- **Bit 0 (`WASM_OBJ_EXTERNREF_OBJ_FLAG`)**: Indicates an externref object wrapper [core/iwasm/common/gc/gc_object.h:19-30]().
- **Bit 1 (`WASM_OBJ_ANYREF_OBJ_FLAG`)**: Indicates an anyref object wrapping a host reference [core/iwasm/common/gc/gc_object.h:20-32]().
- **Bit 2 (`WASM_OBJ_EXTRA_INFO_FLAG`)**: Denotes extra metadata presence [core/iwasm/common/gc/gc_object.h:21-34]().
- **Bits [0..2] Clear**: The header functions as a `WASMRttTypeRef` pointer indicating a struct, array, or function object [core/iwasm/common/gc/gc_object.h:22-24]().

### Object Representations and Allocation
- **Struct Objects (`WASMStructObject`)**: Contain a header followed by inline field data [core/iwasm/common/gc/gc_object.h:76-81](). Created via `wasm_struct_obj_new` [core/iwasm/common/gc/gc_object.h:150-150]() and `wasm_struct_obj_new_internal` [core/iwasm/common/gc/gc_object.c:85-101]().
- **Array Objects (`WASMArrayObject`)**: Contain a header, a packed length/element-size field (`length`), and contiguous element data [core/iwasm/common/gc/gc_object.h:83-93](). Created via `wasm_array_obj_new` [core/iwasm/common/gc/gc_object.h:175-176]() and `wasm_array_obj_new_internal` [core/iwasm/common/gc/gc_object.c:203-225]().
- **I31 Objects (`WASMI31ObjectRef`)**: Tagged integer values where the lowest bit is `1` and bits `[1..31]` store the actual scalar value [core/iwasm/common/gc/gc_object.h:70-74]().

```mermaid
graph TD
    subgraph "Natural Language: Heap Objects"
        O1["WASMObject"] --> O2["WASMObjectHeader"]
        O2 -->|Bit 0 set| O3["WASMExternrefObject"]
        O2 -->|Bit 1 set| O4["WASMAnyrefObject"]
        O2 -->|Bits 0-2 clear| O5["WASMRttTypeRef"]
        O5 --> O6["WASMStructObject"]
        O5 --> O7["WASMArrayObject"]
        O5 --> O8["WASMFuncObject"]
    end

    subgraph "Code Entity Space"
        O3 --> C1["core/iwasm/common/gc/gc_object.h:52"]
        O4 --> C2["core/iwasm/common/gc/gc_object.h:63"]
        O6 --> C3["core/iwasm/common/gc/gc_object.h:77"]
        O7 --> C4["core/iwasm/common/gc/gc_object.h:84"]
        O8 --> C5["core/iwasm/common/gc/gc_object.h:99"]
    end
```
*Diagram 2: GC Object Layout Code Entity Map*

Sources:
- `core/iwasm/common/gc/gc_object.h` [core/iwasm/common/gc/gc_object.h:16-126]()
- `core/iwasm/common/gc/gc_object.c` [core/iwasm/common/gc/gc_object.c:19-108]()

---

## 3. Exported GC APIs and Root Tracing

WAMR provides embedder APIs in `gc_export.h` to inspect types, retrieve object descriptors, and manage GC roots.

### Defined Type Inspection APIs
Embedders can query type definitions from modules and objects using functions defined in `gc_export.h` and implemented in `gc_common.c`:
- `wasm_get_defined_type_count(module)` [core/iwasm/include/gc_export.h:172-173]()
- `wasm_get_defined_type(module, index)` [core/iwasm/include/gc_export.h:183-184]()
- `wasm_obj_get_defined_type(obj)` [core/iwasm/include/gc_export.h:194-195]()
- `wasm_obj_get_defined_type_idx(module, obj)` [core/iwasm/include/gc_export.h:205-206]()

### Local Object References (`WASMLocalObjectRef`)
To protect native stack references from being collected during a garbage collection cycle, native functions hold objects using `WASMLocalObjectRef` (also aliased as `wasm_local_obj_ref_t`) [core/iwasm/include/gc_export.h:131-135](). These variables form a linked list stack that is traversed by the GC tracing mechanism when scanning root sets.

Sources:
- `core/iwasm/include/gc_export.h` [core/iwasm/include/gc_export.h:131-135](), [core/iwasm/include/gc_export.h:172-206]()
- `core/iwasm/common/gc/gc_common.c` [core/iwasm/common/gc/gc_common.c:65-120]()

---

# Page: Compilation Pipelines

# Compilation Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/compilation/aot_compiler.c](core/iwasm/compilation/aot_compiler.c)
- [core/iwasm/compilation/aot_compiler.h](core/iwasm/compilation/aot_compiler.h)
- [core/iwasm/compilation/aot_emit_aot_file.c](core/iwasm/compilation/aot_emit_aot_file.c)
- [core/iwasm/compilation/aot_emit_control.c](core/iwasm/compilation/aot_emit_control.c)
- [core/iwasm/compilation/aot_emit_function.c](core/iwasm/compilation/aot_emit_function.c)
- [core/iwasm/compilation/aot_emit_memory.c](core/iwasm/compilation/aot_emit_memory.c)
- [core/iwasm/compilation/aot_llvm.c](core/iwasm/compilation/aot_llvm.c)
- [core/iwasm/compilation/aot_llvm.h](core/iwasm/compilation/aot_llvm.h)
- [core/iwasm/compilation/aot_llvm_extra.cpp](core/iwasm/compilation/aot_llvm_extra.cpp)
- [core/iwasm/compilation/aot_llvm_extra2.cpp](core/iwasm/compilation/aot_llvm_extra2.cpp)
- [core/iwasm/compilation/aot_llvm_extra2.h](core/iwasm/compilation/aot_llvm_extra2.h)
- [core/iwasm/compilation/aot_orc_extra.cpp](core/iwasm/compilation/aot_orc_extra.cpp)
- [core/iwasm/compilation/aot_orc_extra.h](core/iwasm/compilation/aot_orc_extra.h)
- [core/iwasm/compilation/aot_orc_extra2.cpp](core/iwasm/compilation/aot_orc_extra2.cpp)
- [core/iwasm/include/aot_export.h](core/iwasm/include/aot_export.h)
- [wamr-compiler/main.c](wamr-compiler/main.c)

</details>



The compilation pipelines subsystem in WAMR provides Ahead-Of-Time (AOT) compilation via `wamrc` and LLVM, as well as runtime Just-In-Time (JIT) compilation capabilities. These pipelines translate WebAssembly bytecode into optimized native machine code for various target architectures. The compilation workflow is coordinated via public header definitions in `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:1-110]() and compiler implementation logic in `core/iwasm/compilation/aot_compiler.c` [core/iwasm/compilation/aot_compiler.c:1-189]().

Title: WAMR Compilation Architecture and Code Entity Flow
```mermaid
graph TD
    A["WasmFile"] --> B["wamr-compiler/main.c"]
    B --> C["aot_create_comp_context"]
    C --> D["core/iwasm/compilation/aot_compiler.c"]
    D --> E["aot_apply_llvm_new_pass_manager"]
    E --> F["core/iwasm/compilation/aot_emit_aot_file.c"]
    F --> G["AOTFile"]
```
Sources: `wamr-compiler/main.c` [wamr-compiler/main.c:1-148](), `core/iwasm/compilation/aot_compiler.c` [core/iwasm/compilation/aot_compiler.c:1-35](), `core/iwasm/compilation/aot_llvm_extra.cpp` [core/iwasm/compilation/aot_llvm_extra.cpp:191-209](), `core/iwasm/compilation/aot_emit_aot_file.c` [core/iwasm/compilation/aot_emit_aot_file.c:1-85](), `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:33-110]().

---

## 3.1. wamrc AOT Compiler and LLVM Backend

The `wamrc` compiler tool acts as the primary offline translation utility, parsing command-line flags (such as target architecture, optimization levels, and code models) in `wamr-compiler/main.c` [wamr-compiler/main.c:110-148]() and initializing compiler contexts (`AOTCompContext`). It leverages the LLVM C/C++ APIs via helper integrations like `core/iwasm/compilation/aot_llvm_extra2.cpp` [core/iwasm/compilation/aot_llvm_extra2.cpp:134-179]() to set up target machines, emit LLVM IR modules, apply optimization pass pipelines (`aot_apply_llvm_new_pass_manager`), and serialize compiled object code into WAMR AOT binary files (`.aot`) using `core/iwasm/compilation/aot_emit_aot_file.c` [core/iwasm/compilation/aot_emit_aot_file.c:1-85]().

For details, see [wamrc AOT Compiler and LLVM Backend](#3.1).

Sources: `wamr-compiler/main.c` [wamr-compiler/main.c:1-148](), `core/iwasm/compilation/aot_llvm_extra2.cpp` [core/iwasm/compilation/aot_llvm_extra2.cpp:1-196](), `core/iwasm/compilation/aot_emit_aot_file.c` [core/iwasm/compilation/aot_emit_aot_file.c:1-85]().

---

## 3.2. SIMD and Numeric Emission

To support comprehensive WebAssembly instruction sets across diverse hardware, the compilation subsystem lowers Wasm numeric operations, type conversions, floating-point math, comparisons, and 128-bit SIMD vector instructions into corresponding LLVM IR operations. Lowering modules in `core/iwasm/compilation/simd/` handle lane accesses, bitmask extracts, bit shifts, reductions, and saturating arithmetic, falling back to runtime runtime intrinsics (`aot_intrinsic.h`) when direct hardware translation is unavailable or complex.

For details, see [SIMD and Numeric Emission](#3.2).

Title: LLVM IR Generation Flow and Object Emission
```mermaid
graph TD
    A["aot_compile_wasm"] --> B["wasm_type_to_llvm_type"]
    B --> C["AOTFuncContext"]
    C --> D["LLVMCreateTargetMachineWithOpts"]
    D --> E["aot_emit_object_file"]
```
Sources: `core/iwasm/compilation/aot_llvm.c` [core/iwasm/compilation/aot_llvm.c:28-79](), `core/iwasm/compilation/aot_llvm.h` [core/iwasm/compilation/aot_llvm.h:227-250](), `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:53-92](), `core/iwasm/compilation/aot_llvm_extra2.cpp` [core/iwasm/compilation/aot_llvm_extra2.cpp:134-179]().

Sources: `core/iwasm/compilation/aot_llvm.c` [core/iwasm/compilation/aot_llvm.c:28-79](), `core/iwasm/compilation/aot_llvm.h` [core/iwasm/compilation/aot_llvm.h:1-240](), `core/iwasm/compilation/aot_compiler.c` [core/iwasm/compilation/aot_compiler.c:1-35](), `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:1-110]().

---

## 3.3. Fast JIT Engine

In addition to offline AOT compilation, WAMR features lightweight runtime JIT execution pipelines. The Fast JIT engine uses a dedicated `fast-jit` intermediate representation and frontend emitters to translate Wasm bytecode blocks into native machine instructions (primarily optimized for x86-64 targets) dynamically at runtime. This enables multi-tier execution models where frequently executed functions are promoted from the interpreter to JIT-compiled native code.

For details, see [Fast JIT Engine](#3.3).

Sources: `core/iwasm/compilation/aot_compiler.h` [core/iwasm/compilation/aot_compiler.h:1-260]().

---

## 3.4. Debug Info and DWARF

For developer troubleshooting and source-level debugging of compiled WebAssembly modules, the AOT compilation pipeline extracts DWARF debugging information. Using components like `dwarf_extractor`, the compiler maps native instruction offsets back to original WebAssembly source locations, line numbers, and variable scopes, embedding this metadata into the AOT output for consumption by debuggers and profiling tools.

For details, see [Debug Info and DWARF](#3.4).

Sources: `core/iwasm/include/aot_export.h` [core/iwasm/include/aot_export.h:40-44](), `core/iwasm/compilation/aot_compiler.c` [core/iwasm/compilation/aot_compiler.c:37-39]().

---

# Page: wamrc AOT Compiler and LLVM Backend

# wamrc AOT Compiler and LLVM Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/compilation/aot.c](core/iwasm/compilation/aot.c)
- [core/iwasm/compilation/aot.h](core/iwasm/compilation/aot.h)
- [core/iwasm/compilation/aot_compiler.c](core/iwasm/compilation/aot_compiler.c)
- [core/iwasm/compilation/aot_compiler.h](core/iwasm/compilation/aot_compiler.h)
- [core/iwasm/compilation/aot_emit_aot_file.c](core/iwasm/compilation/aot_emit_aot_file.c)
- [core/iwasm/compilation/aot_emit_control.c](core/iwasm/compilation/aot_emit_control.c)
- [core/iwasm/compilation/aot_emit_function.c](core/iwasm/compilation/aot_emit_function.c)
- [core/iwasm/compilation/aot_emit_memory.c](core/iwasm/compilation/aot_emit_memory.c)
- [core/iwasm/compilation/aot_llvm.c](core/iwasm/compilation/aot_llvm.c)
- [core/iwasm/compilation/aot_llvm.h](core/iwasm/compilation/aot_llvm.h)
- [core/iwasm/compilation/aot_llvm_extra.cpp](core/iwasm/compilation/aot_llvm_extra.cpp)
- [core/iwasm/compilation/aot_llvm_extra2.cpp](core/iwasm/compilation/aot_llvm_extra2.cpp)
- [core/iwasm/compilation/aot_llvm_extra2.h](core/iwasm/compilation/aot_llvm_extra2.h)
- [core/iwasm/compilation/aot_orc_extra.cpp](core/iwasm/compilation/aot_orc_extra.cpp)
- [core/iwasm/compilation/aot_orc_extra.h](core/iwasm/compilation/aot_orc_extra.h)
- [core/iwasm/compilation/aot_orc_extra2.cpp](core/iwasm/compilation/aot_orc_extra2.cpp)
- [core/iwasm/include/aot_export.h](core/iwasm/include/aot_export.h)
- [wamr-compiler/main.c](wamr-compiler/main.c)

</details>



## Purpose and Scope
This document details the internal architecture, data structures, compilation passes, and code emission pipeline of the `wamrc` Ahead-Of-Time (AOT) compiler and its integration with the LLVM backend in WebAssembly Micro Runtime (WAMR). It covers command-line option processing, compilation context management (`AOTCompContext`), translation of WebAssembly bytecode into LLVM IR via specialized emission modules, LLVM optimization passes, and final serialization into WAMR AOT binary files.

---

## 1. CLI and Options Architecture

The `wamrc` compiler entry point parses command-line flags to configure target architectures, optimization levels, code models, and runtime security features (such as memory bounds checks and SGX support). 

The command-line options configure target triples, ABI variants, CPU feature flags, optimization tiers (`--opt-level=0-3`), and code size configurations. These options are collected into an `aot_comp_option_t` structure before initializing the compiler context.

```
Sources: [wamr-compiler/main.c:110-148]()
```

---

## 2. Compilation Context and Data Management

The compilation pipeline relies on two primary state structures: `AOTCompData` (which holds parsed module structures, memory metadata, and functions) and `AOTCompContext` (which manages the LLVM context, builder, target machine, and options).

The compilation workflow starts by creating a compilation data handle via `aot_create_comp_data`, followed by `aot_create_comp_context`, execution of `aot_compile_wasm`, and object emission or AOT file serialization.

```c
aot_comp_data_t aot_create_comp_data(void *wasm_module, const char *target_arch, bool gc_enabled);
aot_comp_context_t aot_create_comp_context(aot_comp_data_t comp_data, aot_comp_option_t option);
bool aot_compile_wasm(aot_comp_context_t comp_ctx);
```

The underlying data layout stores imports, functions, globals, memory init data, and table entries.

```
Sources: [core/iwasm/include/aot_export.h:33-63](), [core/iwasm/compilation/aot.h:225-270]()
```

---

## 3. IR Emission Modules and Translation Pipeline

The translation of WebAssembly bytecode to LLVM IR is partitioned into functional emitter modules. The core driver (`aot_compiler.c`) iterates over Wasm functions, initializes local and operand value stacks (`AOTValue`, `AOTValueStack`), and dispatches opcodes to specialized emission handlers (`aot_emit_control.c`, `aot_emit_memory.c`, `aot_emit_function.c`, etc.).

### Compilation Pipeline Architecture

```mermaid
graph TD
    subgraph "CLI Space"
        A["main"] --> B["aot_create_comp_data"]
    end
    subgraph "Context Management"
        B --> C["aot_create_comp_context"]
        C --> D["aot_compile_wasm"]
    end
    subgraph "IR Emission Space"
        D --> E["aot_compile_func"]
        E --> F["aot_emit_control"]
        E --> G["aot_emit_memory"]
        E --> H["aot_emit_numberic"]
    end
    subgraph "Backend Space"
        F --> I["aot_apply_llvm_new_pass_manager"]
        G --> I
        H --> I
        I --> J["aot_emit_object_file"]
    end
    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style I fill:none,stroke:#000,stroke-width:2px
```
*Diagram 1: Bridge from compilation entry point (`main`) to LLVM pass application (`aot_apply_llvm_new_pass_manager`) and object emission.*

```
Sources: [core/iwasm/compilation/aot_compiler.c:135-167](), [core/iwasm/compilation/aot_llvm.h:86-104](), [core/iwasm/compilation/aot_emit_function.c:40-70]()
```

---

## 4. Optimization Passes and LLVM Backend Pipeline

Once LLVM IR is generated for all functions in the module, optimization passes are executed using LLVM's New Pass Manager (`aot_apply_llvm_new_pass_manager`). 

The backend supports pipeline tuning options such as loop vectorization, SLP vectorization, loop unrolling, and Profile-Guided Optimization (PGO). Additionally, custom optimization passes like `ExpandMemoryOpPass` convert high-level memory intrinsics (`memcpy`, `memmove`, `memset`) into explicit loops based on `TargetTransformInfo` (`TTI`).

```cpp
class ExpandMemoryOpPass : public PassInfoMixin<ExpandMemoryOpPass> {
  public:
    PreservedAnalyses run(Function &F, FunctionAnalysisManager &AM);
};
```

Target compatibility for SIMD instructions is verified via `aot_check_simd_compatibility`, which inspects subtarget features (e.g., `+sse4.1` on x86-64 or `+neon` on AArch64).

```
Sources: [core/iwasm/compilation/aot_llvm_extra.cpp:89-151](), [core/iwasm/compilation/aot_llvm_extra.cpp:192-209]()
```

---

## 5. AOT Binary File Emission

After compilation and linking of the object code, the binary data must be serialized into the custom WAMR AOT file format (`.aot`). This is managed by `aot_emit_aot_file.c`, which packages target information, memory initialization segments, relocation groups, function offsets, and debug metadata.

### Object Data and File Serialization

```mermaid
graph TD
    subgraph "Code Entity Space"
        K["AOTObjectData"] --> L["aot_obj_data_create"]
        L --> M["aot_get_aot_file_size"]
        M --> N["aot_emit_aot_file_buf_ex"]
        N --> O["aot_emit_aot_file"]
    end
    style K fill:none,stroke:#000,stroke-width:2px
    style N fill:none,stroke:#000,stroke-width:2px
```
*Diagram 2: Code entity mapping for AOT object buffer creation, sizing, and file emission.*

Key structures and functions involved in binary emission:
- `AOTObjectData`: Maintains LLVM memory buffer handles, binary representations, text section bounds, literal sizes, and symbol lists `[core/iwasm/compilation/aot_emit_aot_file.c:51-85]()`.
- `aot_emit_aot_file_buf`: Allocates and returns a buffer containing the serialized AOT binary `[core/iwasm/include/aot_export.h:79-80]()`.
- `aot_emit_aot_file`: Writes the generated AOT binary directly to disk `[core/iwasm/include/aot_export.h:94-95]()`.

```
Sources: [core/iwasm/compilation/aot_emit_aot_file.c:51-85](), [core/iwasm/include/aot_export.h:75-96]()
```

---

# Page: SIMD and Numeric Emission

# SIMD and Numeric Emission

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/aot_intrinsic.c](core/iwasm/aot/aot_intrinsic.c)
- [core/iwasm/aot/aot_intrinsic.h](core/iwasm/aot/aot_intrinsic.h)
- [core/iwasm/aot/aot_reloc.h](core/iwasm/aot/aot_reloc.h)
- [core/iwasm/compilation/aot_emit_compare.c](core/iwasm/compilation/aot_emit_compare.c)
- [core/iwasm/compilation/aot_emit_compare.h](core/iwasm/compilation/aot_emit_compare.h)
- [core/iwasm/compilation/aot_emit_const.c](core/iwasm/compilation/aot_emit_const.c)
- [core/iwasm/compilation/aot_emit_conversion.c](core/iwasm/compilation/aot_emit_conversion.c)
- [core/iwasm/compilation/aot_emit_numberic.c](core/iwasm/compilation/aot_emit_numberic.c)
- [core/iwasm/compilation/simd/simd_access_lanes.c](core/iwasm/compilation/simd/simd_access_lanes.c)
- [core/iwasm/compilation/simd/simd_bitmask_extracts.c](core/iwasm/compilation/simd/simd_bitmask_extracts.c)
- [core/iwasm/compilation/simd/simd_bool_reductions.c](core/iwasm/compilation/simd/simd_bool_reductions.c)
- [core/iwasm/compilation/simd/simd_comparisons.c](core/iwasm/compilation/simd/simd_comparisons.c)
- [core/iwasm/compilation/simd/simd_conversions.c](core/iwasm/compilation/simd/simd_conversions.c)
- [core/iwasm/compilation/simd/simd_conversions.h](core/iwasm/compilation/simd/simd_conversions.h)
- [core/iwasm/compilation/simd/simd_floating_point.c](core/iwasm/compilation/simd/simd_floating_point.c)
- [core/iwasm/compilation/simd/simd_floating_point.h](core/iwasm/compilation/simd/simd_floating_point.h)
- [core/iwasm/compilation/simd/simd_int_arith.c](core/iwasm/compilation/simd/simd_int_arith.c)
- [core/iwasm/compilation/simd/simd_int_arith.h](core/iwasm/compilation/simd/simd_int_arith.h)
- [core/iwasm/compilation/simd/simd_sat_int_arith.c](core/iwasm/compilation/simd/simd_sat_int_arith.c)
- [core/iwasm/compilation/simd/simd_sat_int_arith.h](core/iwasm/compilation/simd/simd_sat_int_arith.h)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of numeric instruction emission, type conversions, comparisons, and 128-bit SIMD vector lowering within WAMR's Ahead-Of-Time (AOT) and JIT compilation pipelines. It explains how WebAssembly numeric primitives are translated into LLVM IR, how vector instructions from the SIMD proposal are lowered to LLVM vector types or platform-specific intrinsics, and how software intrinsics handle fallbacks when hardware acceleration or direct LLVM lowering is disabled.

---

## 1. Numeric and Constant Emission

The emission of numeric constants and primitive arithmetic operations is handled primarily by `core/iwasm/compilation/aot_emit_const.c` and `core/iwasm/compilation/aot_emit_numberic.c`.

### Constant Emitters
Constants are pushed onto the internal compiler stack (`comp_ctx` / `func_ctx`). For integer constants (`i32.const`, `i64.const`), the compiler emits direct LLVM integer constants or loads them from a symbol table when operating in indirect/embedded table modes (`core/iwasm/compilation/aot_emit_const.c:10-63`)(). For floating-point constants (`f32.const`, `f64.const`), special NaN handling is performed via bitcasting or alloca stores to ensure correct representation across targets (`core/iwasm/compilation/aot_emit_const.c:66-170`)().

### Numeric and Arithmetic Builders
`core/iwasm/compilation/aot_emit_numberic.c` implements macros and functions for unary, binary, and bitwise arithmetic operations. Macros such as `LLVM_BUILD_OP` and `LLVM_BUILD_OP_OR_INTRINSIC` wrap LLVM builder calls while checking for error conditions and evaluating whether a software intrinsic fallback is necessary (`core/iwasm/compilation/aot_emit_numberic.c:23-43`)(). Integer overflow checks for division and remainder operations are injected via `CHECK_INT_OVERFLOW` and runtime exception emission (`core/iwasm/compilation/aot_emit_numberic.c:61-70`)().

```mermaid
graph TD
    A["Wasm Constant Opcode"] -->|i32.const / f32.const| B["core/iwasm/compilation/aot_emit_const.c"]
    C["Wasm Numeric Opcode"] -->|i32.add / f32.mul| D["core/iwasm/compilation/aot_emit_numberic.c"]
    B --> E["LLVM IR Constant Value"]
    D -->|LLVM_BUILD_OP| F["LLVM IR Instruction Builder"]
    D -->|disable_llvm_intrinsics| G["Runtime Intrinsic Fallback"]
```
*Sources: [core/iwasm/compilation/aot_emit_const.c:1-170](), [core/iwasm/compilation/aot_emit_numberic.c:1-70]()*

---

## 2. Conversion and Comparison Emitters

### Type Conversions and Saturation
Type conversions, particularly floating-point to integer truncations (`i32.trunc_f32_s`, etc.), require handling of potential out-of-range inputs, NaN values, and integer overflows. These are implemented in `core/iwasm/compilation/aot_emit_conversion.c`.
* **Standard Truncation**: `trunc_float_to_int` validates NaN conditions using `call_fcmp_intrinsic` with `FLOAT_UNO`, checks range boundaries, and triggers traps (`EXCE_INVALID_CONVERSION_TO_INTEGER` or `EXCE_INTEGER_OVERFLOW`) before issuing `LLVMBuildFPToSI` or `LLVMBuildFPToUI` (`core/iwasm/compilation/aot_emit_conversion.c:43-137`)().
* **Saturating Truncation**: `trunc_sat_float_to_int` avoids trapping on overflow or NaN, producing saturated limit values or zero instead via multi-block conditional branches (`core/iwasm/compilation/aot_emit_conversion.c:151-178`)().

### Comparisons
Comparison operations for integers and floating-point types are handled in `core/iwasm/compilation/aot_emit_compare.c`:
* **Integer Comparisons**: `int_cond_to_llvm_op` maps WAMR condition codes (`INT_EQ`, `INT_LT_S`, `INT_GT_U`, etc.) to LLVM predicates (`LLVMIntEQ`, `LLVMIntSLT`, `LLVMIntUGT`) and constructs comparisons via `LLVMBuildICmp` (`core/iwasm/compilation/aot_emit_compare.c:10-52`)().
* **Floating-Point Comparisons**: `float_cond_to_llvm_op` maps float conditions to `LLVMRealPredicate` (`core/iwasm/compilation/aot_emit_compare.c:55-84`)(). If intrinsics are disabled, floating-point comparisons use `LLVMBuildFCmp` or call `f32_cmp` / `f64_cmp` runtime functions (`core/iwasm/compilation/aot_emit_compare.c:147-232`)().
* **Reference Equality**: `aot_compile_op_ref_eq` compares GC reference pointers using `LLVMBuildICmp` (`core/iwasm/compilation/aot_emit_compare.c:235-256`)().

```mermaid
graph TD
    A["Wasm Compare Opcode"] -->|i32.eq / f32.lt| B["core/iwasm/compilation/aot_emit_compare.c"]
    B -->|int_cond_to_llvm_op| C["LLVMIntPredicate"]
    B -->|float_cond_to_llvm_op| D["LLVMRealPredicate"]
    C --> E["LLVMBuildICmp"]
    D --> F["LLVMBuildFCmp / f32_cmp intrinsic"]
    E --> G["Push Condition to Stack"]
    F --> G
```
*Sources: [core/iwasm/compilation/aot_emit_conversion.c:12-178](), [core/iwasm/compilation/aot_emit_compare.c:9-256]()*

---

## 3. SIMD Lowering Infrastructure

The WebAssembly 128-bit SIMD proposal is lowered through modules residing in `core/iwasm/compilation/simd/`. The infrastructure maps 128-bit vector types (`V128_i8x16_TYPE`, `V128_f32x4_TYPE`, etc.) and lowers operations using LLVM vector instructions or architecture-specific vector intrinsics.

### Key SIMD Sub-Modules
* **Integer Arithmetic (`simd_int_arith.c`)**: Lowers vector addition, subtraction, negation, and population counts (`llvm.ctpop.v16i8`), as well as vector minimum/maximum selections (`core/iwasm/compilation/simd/simd_int_arith.c:12-212`)().
* **Floating-Point Operations (`simd_floating_point.c`)**: Lowers V128 float arithmetic (`LLVMBuildFAdd`, etc.), negation, absolute value (`llvm.fabs.*`), square root (`llvm.sqrt.*`), rounding (`llvm.ceil.*`, `llvm.floor.*`, `llvm.trunc.*`, `llvm.rint.*`), and demote/promote conversions (`core/iwasm/compilation/simd/simd_floating_point.c:13-211`)().
* **Conversions and Saturation (`simd_conversions.c`)**: Handles integer-to-integer narrowing, saturation helpers (`simd_saturate` using `llvm.smin.*` / `llvm.umax.*`), and vector truncations (`core/iwasm/compilation/simd/simd_conversions.c:13-190`)().
* **Lane Access and Swizzling (`simd_access_lanes.c`)**: Implements `v128.load/store`, lane extraction/insertion, `i8x16.swizzle`, and `v128.shuffle` using `LLVMBuildShuffleVector` or x86 SSSE3 intrinsics (`llvm.x86.ssse3.pshuf.b.128`) with fallback scalar emulation loops (`core/iwasm/compilation/simd/simd_access_lanes.c:11-202`)().

```mermaid
graph TD
    A["SIMD Wasm Opcode"] --> B["core/iwasm/compilation/simd/"]
    B -->|v128.add / i32x4.add| C["simd_int_arith.c"]
    B -->|f32x4.add / f64x2.sqrt| D["simd_floating_point.c"]
    B -->|i16x8.narrow / sat| E["simd_conversions.c"]
    B -->|v128.shuffle / swizzle| F["simd_access_lanes.c"]
    C --> G["LLVM Vector IR / Intrinsics"]
    D --> G
    E --> G
    F --> G
```
*Sources: [core/iwasm/compilation/simd/simd_conversions.c:13-190](), [core/iwasm/compilation/simd/simd_floating_point.c:13-63](), [core/iwasm/compilation/simd/simd_int_arith.c:11-45](), [core/iwasm/compilation/simd/simd_access_lanes.c:11-202]()*

---

## 4. Intrinsics Fallback and Relocation

When direct LLVM instructions are disabled via configuration flags (e.g., `disable_llvm_intrinsics`) or target constraints, WAMR falls back to software runtime intrinsics.

### Intrinsic Definitions and Capabilities
* **Definition (`aot_intrinsic.c` & `aot_intrinsic.h`)**: Provides C fallback implementations for math functions (`aot_intrinsic_ceil_f32`, `aot_intrinsic_sqrt_f64`), bit-manipulation (`aot_intrinsic_clz_i32`, `aot_intrinsic_popcnt_i32`), type conversions, and float comparisons (`aot_intrinsic_f32_cmp`) (`core/iwasm/aot/aot_intrinsic.c:8-379`, `core/iwasm/aot/aot_intrinsic.h:108-183`)().
* **Capability Masks (`aot_intrinsic.h`)**: Uses a 64-bit flag container divided into group numbers (upper 16 bits) and capability masks (lower 48 bits) to track and check supported intrinsic sets (`core/iwasm/aot/aot_intrinsic.h:20-32`)().

### Relocation Registration
During module loading or JIT instantiation, internal intrinsic symbols must be resolved and linked to compiled code. `core/iwasm/aot/aot_reloc.h` defines macro registration blocks (`REG_INTRINSIC_SYM()`) that map symbol names to their corresponding runtime function pointers in `aot_intrinsic.c` (`core/iwasm/aot/aot_reloc.h:65-135`)().

```mermaid
graph TD
    subgraph "Compilation Pipeline"
    A["AOT Compiler Context"] -->|disable_llvm_intrinsics check| B["aot_intrinsic_check_capability"]
    B -->|Fallback Required| C["aot_call_llvm_intrinsic"]
    end
    subgraph "Runtime & Relocation"
    C --> D["core/iwasm/aot/aot_intrinsic.c"]
    D -->|Symbol Resolution| E["core/iwasm/aot/aot_reloc.h"]
    E --> F["SymbolMap Registration"]
    end
```
*Sources: [core/iwasm/aot/aot_intrinsic.c:8-379](), [core/iwasm/aot/aot_intrinsic.h:20-106](), [core/iwasm/aot/aot_reloc.h:65-135]()*

---

# Page: Fast JIT Engine

# Fast JIT Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-scripts/warnings.cmake](build-scripts/warnings.cmake)
- [core/iwasm/compilation/aot_emit_table.c](core/iwasm/compilation/aot_emit_table.c)
- [core/iwasm/compilation/aot_emit_variable.c](core/iwasm/compilation/aot_emit_variable.c)
- [core/iwasm/compilation/simd/simd_common.c](core/iwasm/compilation/simd/simd_common.c)
- [core/iwasm/fast-jit/cg/x86-64/jit_codegen_x86_64.cpp](core/iwasm/fast-jit/cg/x86-64/jit_codegen_x86_64.cpp)
- [core/iwasm/fast-jit/fe/jit_emit_compare.c](core/iwasm/fast-jit/fe/jit_emit_compare.c)
- [core/iwasm/fast-jit/fe/jit_emit_control.c](core/iwasm/fast-jit/fe/jit_emit_control.c)
- [core/iwasm/fast-jit/fe/jit_emit_function.c](core/iwasm/fast-jit/fe/jit_emit_function.c)
- [core/iwasm/fast-jit/fe/jit_emit_memory.c](core/iwasm/fast-jit/fe/jit_emit_memory.c)
- [core/iwasm/fast-jit/fe/jit_emit_memory.h](core/iwasm/fast-jit/fe/jit_emit_memory.h)
- [core/iwasm/fast-jit/fe/jit_emit_numberic.c](core/iwasm/fast-jit/fe/jit_emit_numberic.c)
- [core/iwasm/fast-jit/fe/jit_emit_table.c](core/iwasm/fast-jit/fe/jit_emit_table.c)
- [core/iwasm/fast-jit/fe/jit_emit_variable.c](core/iwasm/fast-jit/fe/jit_emit_variable.c)
- [core/iwasm/fast-jit/jit_codecache.c](core/iwasm/fast-jit/jit_codecache.c)
- [core/iwasm/fast-jit/jit_compiler.c](core/iwasm/fast-jit/jit_compiler.c)
- [core/iwasm/fast-jit/jit_dump.c](core/iwasm/fast-jit/jit_dump.c)
- [core/iwasm/fast-jit/jit_frontend.c](core/iwasm/fast-jit/jit_frontend.c)
- [core/iwasm/fast-jit/jit_frontend.h](core/iwasm/fast-jit/jit_frontend.h)
- [core/iwasm/fast-jit/jit_ir.c](core/iwasm/fast-jit/jit_ir.c)
- [core/iwasm/fast-jit/jit_ir.def](core/iwasm/fast-jit/jit_ir.def)
- [core/iwasm/fast-jit/jit_ir.h](core/iwasm/fast-jit/jit_ir.h)
- [core/iwasm/fast-jit/jit_regalloc.c](core/iwasm/fast-jit/jit_regalloc.c)

</details>



The Fast JIT Engine is a lightweight, low-latency Just-In-Time compilation subsystem located in `core/iwasm/fast-jit/`. Unlike the LLVM-based AOT compiler (`wamrc`) or LLVM JIT backend, the Fast JIT is engineered for extremely fast startup times, minimal memory overhead, and efficient execution on resource-constrained or rapid-deployment environments. It supports multi-tier execution strategies, transitioning dynamically between interpretation and native execution, and features a modular compiler pass pipeline targeting architectures like x86-64.

---

## 1. Fast JIT IR and Register Model

The core of the Fast JIT engine is its custom intermediate representation (IR), defined by `JitReg` and `JitInsn`. Registers in the Fast JIT IR use a compact `uint32` encoding that splits the bitfield into a 4-bit register kind and a 28-bit register number/constant payload [core/iwasm/fast-jit/jit_ir.h:72-126]().

```mermaid
graph TD
    subgraph "JitReg Bitfield"
        A["4-bit Kind (_JIT_REG_KIND_MASK)"] --> B["28-bit Register Number / Constant Payload (_JIT_REG_NO_MASK)"]
    end
    subgraph "Register Kinds"
        C["JitRegKind::JIT_REG_KIND_I32"]
        D["JitRegKind::JIT_REG_KIND_I64"]
        E["JitRegKind::JIT_REG_KIND_F32"]
        F["JitRegKind::JIT_REG_KIND_F64"]
        G["JitRegKind::JIT_REG_KIND_L32"]
    end
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Fast JIT Register Encoding and Classification.*

Sources: `core/iwasm/fast-jit/jit_ir.h:72-126`

Values can represent standard variables, immediate constants via `_JIT_REG_CONST_VAL_FLAG`, constant table indices via `_JIT_REG_CONST_IDX_FLAG`, or basic block labels (`JIT_REG_KIND_L32`) [core/iwasm/fast-jit/jit_ir.h:61-120](). Instructions (`JitInsn`) are created via specialized allocation macros and support hashing and equality checks for optimization passes [core/iwasm/fast-jit/jit_ir.c:22-44, 220-261]().

---

## 2. Compiler Pass Pipeline

Compilation in the Fast JIT engine is structured as a sequence of deterministic compiler passes managed by `apply_compiler_passes()` in `core/iwasm/fast-jit/jit_compiler.c` [core/iwasm/fast-jit/jit_compiler.c:20-78]().

```mermaid
flowchart TD
    Start["jit_compiler_compile"] --> Init["jit_cc_init"]
    Init --> Pass1["jit_pass_update_cfg"]
    Pass1 --> Pass2["jit_pass_frontend"]
    Pass2 --> Pass3["jit_pass_lower_cg"]
    Pass3 --> Pass4["jit_pass_regalloc"]
    Pass4 --> Pass5["jit_pass_codegen"]
    Pass5 --> Pass6["jit_pass_register_jitted_code"]
    Pass6 --> End["Compilation Success"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Fast JIT Compiler Passes Pipeline (`compiler_passes`).*

Sources: `core/iwasm/fast-jit/jit_compiler.c:20-78`

The standard compiler pass sequence includes:
- **`update_cfg`**: Analyzes basic block control flow structures [core/iwasm/fast-jit/jit_compiler.c:20-31]().
- **`frontend`**: Translates WAMR interpreter bytecode into Fast JIT IR via `jit_frontend_translate_func()` [core/iwasm/fast-jit/jit_frontend.h:148-149]().
- **`lower_cg`**: Lowers high-level JIT IR operations into target-independent codegen primitives [core/iwasm/fast-jit/jit_compiler.c:20-31]().
- **`regalloc`**: Performs register allocation, mapping virtual registers to physical hardware registers [core/iwasm/fast-jit/jit_compiler.c:20-31]().
- **`codegen`**: Emits native machine code using backend assemblers [core/iwasm/fast-jit/jit_compiler.c:20-31]().
- **`register_jitted_code`**: Registers the generated native buffer with the runtime execution environment [core/iwasm/fast-jit/jit_compiler.c:20-31]().

Sources: `core/iwasm/fast-jit/jit_compiler.c:20-31`

---

## 3. Frontend Emitters

The frontend subsystem maps Wasm bytecode blocks and individual opcodes to Fast JIT IR instructions. It relies on specialized emitter modules for functions, numeric operations, control flow, memory, and comparisons [core/iwasm/fast-jit/jit_frontend.c:6-18]().

| Emitter Header Module | Primary Responsibility |
| :--- | :--- |
| `fe/jit_emit_function.h` | Function prologue/epilogue, parameter pushing, and native/Wasm call handling [core/iwasm/fast-jit/fe/jit_emit_function.c:17-190]() |
| `fe/jit_emit_numberic.h` | Integer and floating-point arithmetic, bitwise shifts, clz, ctz, popcnt operations [core/iwasm/fast-jit/fe/jit_emit_numberic.c:170-271]() |
| `fe/jit_emit_control.h` | Control flow blocks, conditional/unconditional branches, and block parameter loading [core/iwasm/fast-jit/fe/jit_emit_control.c:56-166]() |
| `fe/jit_emit_memory.h` | Linear memory bounds checks, load/store lowering, and atomic operations [core/iwasm/fast-jit/fe/jit_emit_memory.h](), [core/iwasm/fast-jit/fe/jit_emit_memory.c:135-216]() |
| `fe/jit_emit_compare.h` | Integer and floating-point comparison operators [core/iwasm/fast-jit/jit_frontend.c:8]() |

Sources: `core/iwasm/fast-jit/jit_frontend.c:6-18`, `core/iwasm/fast-jit/fe/jit_emit_function.c:17-190`, `core/iwasm/fast-jit/fe/jit_emit_numberic.c:170-271`, `core/iwasm/fast-jit/fe/jit_emit_control.c:56-166`, `core/iwasm/fast-jit/fe/jit_emit_memory.c:135-216`

Memory operations handled by `jit_emit_memory.c` include bounds checking via `check_and_seek()`, validating 32-bit or 64-bit platform offsets against runtime memory boundaries [core/iwasm/fast-jit/fe/jit_emit_memory.c:73-182]().

Sources: `core/iwasm/fast-jit/fe/jit_emit_memory.c:73-182`

---

## 4. x86-64 Codegen Backend

The x86-64 backend uses **AsmJit** to emit native instructions directly from JIT IR [core/iwasm/fast-jit/cg/x86-64/jit_codegen_x86_64.cpp:12-21](). 

```mermaid
graph TD
    A["JitCompContext (IR)"] --> B["jit_codegen_x86_64.cpp"]
    B --> C["AsmJit Assembler"]
    C --> D["regs_i64 / regs_float (Physical Mapping)"]
    D --> E["Native Machine Code Buffer"]
    F["jit_codegen_interp_jitted_glue"] --> E

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: x86-64 Code Generation Flow with AsmJit.*

Sources: `core/iwasm/fast-jit/cg/x86-64/jit_codegen_x86_64.cpp:12-147`

### Physical Register Mapping
The backend maps virtual registers to architectural x86-64 general-purpose and XMM vector registers:
- **General Purpose 8-bit/16-bit/32-bit/64-bit**: Managed through arrays such as `regs_i64` spanning from `rax`, `rbx`, `rcx`, `rdx`, `rsi`, `rdi`, `rbp`, `rsp`, up to `r15` [core/iwasm/fast-jit/cg/x86-64/jit_codegen_x86_64.cpp:83-110]().
- **Floating Point / Vector**: Managed through `regs_float` mapping onto `xmm0` through `xmm15` [core/iwasm/fast-jit/cg/x86-64/jit_codegen_x86_64.cpp:114-131]().

### Interp-Jitted Glue
Interoperability between the classic WAMR interpreter and fast-jitted code is handled by glue trampolines. The function `jit_codegen_interp_jitted_glue()` sets up execution environments and bridges frame contexts when entering jitted code from the interpreter [core/iwasm/fast-jit/cg/x86-64/jit_codegen_x86_64.cpp:134-147]().

Sources: `core/iwasm/fast-jit/cg/x86-64/jit_codegen_x86_64.cpp:12-147`

---

## 5. Multi-Tier JIT and Lazy Compilation

To balance compilation overhead and peak execution performance, the Fast JIT engine supports multi-tier execution and lazy compilation modes governed by build configurations (`WASM_ENABLE_LAZY_JIT`, `WASM_ENABLE_JIT`) [core/iwasm/fast-jit/jit_compiler.c:54-56, 218-235]().

When lazy JIT is enabled, uncompiled functions are initially assigned a stub pointer (`compile_fast_jit_and_then_call`). Upon first invocation, the runtime triggers `jit_compiler_compile()` to compile the target function on-demand [core/iwasm/fast-jit/jit_compiler.c:124-183, 210-216](). Thread safety during concurrent compilation is maintained via per-module thread locks (`fast_jit_thread_locks`) [core/iwasm/fast-jit/jit_compiler.c:132-133]().

Sources: `core/iwasm/fast-jit/jit_compiler.c:54-56, 124-183, 210-235`

---

# Page: Debug Info and DWARF

# Debug Info and DWARF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/debug/elf_parser.h](core/iwasm/aot/debug/elf_parser.h)
- [core/iwasm/compilation/debug/dwarf_extractor.cpp](core/iwasm/compilation/debug/dwarf_extractor.cpp)
- [core/iwasm/compilation/debug/dwarf_extractor.h](core/iwasm/compilation/debug/dwarf_extractor.h)
- [core/iwasm/libraries/debug-engine/debug_engine.c](core/iwasm/libraries/debug-engine/debug_engine.c)
- [core/iwasm/libraries/debug-engine/debug_engine.h](core/iwasm/libraries/debug-engine/debug_engine.h)
- [core/iwasm/libraries/debug-engine/gdbserver.c](core/iwasm/libraries/debug-engine/gdbserver.c)
- [core/iwasm/libraries/debug-engine/gdbserver.h](core/iwasm/libraries/debug-engine/gdbserver.h)
- [core/iwasm/libraries/debug-engine/handler.c](core/iwasm/libraries/debug-engine/handler.c)
- [core/iwasm/libraries/debug-engine/handler.h](core/iwasm/libraries/debug-engine/handler.h)
- [core/iwasm/libraries/debug-engine/packets.c](core/iwasm/libraries/debug-engine/packets.c)
- [core/iwasm/libraries/debug-engine/packets.h](core/iwasm/libraries/debug-engine/packets.h)
- [doc/source_debugging.md](doc/source_debugging.md)

</details>



## Purpose and Scope

This page documents the implementation of source-level debugging support and DWARF information extraction within the WebAssembly Micro Runtime (WAMR) Ahead-Of-Time (AOT) compiler and execution engine. WAMR supports debugging Wasm applications using standard debugging tools (such as LLDB and GDB) via a Remote Serial Protocol (RSP) debug server embedded in the runtime. The compilation pipeline extracts DWARF debugging metadata from input WebAssembly modules using `dwarf_extractor` and emits corresponding LLVM debug metadata into the AOT output object.

---

## 1. DWARF Extraction and LLVM Metadata Generation (`dwarf_extractor`)

When compiling an AOT module with debug information enabled, the WAMR compiler utilizes LLDB's C++ API wrappers (`dwarf_extractor.cpp`) to parse the DWARF debug sections embedded in the input WebAssembly module (generated via compilers like `wasi-sdk` with `-g`).

The core interface is defined around `dwarf_extractor_handle_t`, which wraps an LLDB target, module, and debugger instance. The initialization and extraction functions query the underlying compile units to recreate debug metadata (`LLVMDIBuilder`) during LLVM IR generation.

### Key Data Structures and Functions

- `create_dwarf_extractor()`: Initializes the LLDB subsystem (`SBDebugger`), creates a target and module from the input file, and returns an extractor handle.
- `dwarf_gen_file_info()`: Retrieves the primary compilation unit's file and directory specifiers to create LLVM file metadata.
- `dwarf_gen_comp_unit_info()`: Creates the LLVM compile unit metadata node using the source language type mapped from LLDB.

```
+---------------------------------------------------------+
|                  Compilation Pipeline                   |
+---------------------------------------------------------+
                             |
                             v
         [core/iwasm/compilation/debug/dwarf_extractor.cpp:45-102]()
                             |
                             v
+---------------------------------------------------------+
|                dwarf_extractor struct                   |
|  - SBDebugger debugger                                  |
|  - SBTarget    target                                   |
|  - SBModule    module                                   |
+---------------------------------------------------------+
                             |
          +------------------+------------------+
          v                                     v
[core/iwasm/compilation/debug/dwarf_extractor.cpp:117-144]() [core/iwasm/compilation/debug/dwarf_extractor.cpp:195-217]()
          |                                     |
          v                                     v
   dwarf_gen_file_info()             dwarf_gen_comp_unit_info()
```

### Diagram: DWARF Extractor Code Entities

Sources: `core/iwasm/compilation/debug/dwarf_extractor.cpp`, `core/iwasm/compilation/debug/dwarf_extractor.h`, `doc/source_debugging.md`

---

## 2. Debug Engine and Control Thread (`debug_engine.c`)

At runtime, WAMR manages debugging sessions through the debug engine library (`core/iwasm/libraries/debug-engine/`). When a debug session starts, a `WASMDebugInstance` is bound to a `WASMCluster` (representing the execution environment and threads).

A dedicated control thread (`control_thread_routine`) initializes a GDB server instance and listens for incoming connections from debuggers like LLDB.

### Key Control Structures

- `WASMDebugEngine`: Global singleton managing debug configuration, port ranges, and active debug instances.
- `WASMDebugInstance`: Represents an active debugging session attached to a Wasm cluster, tracking breakpoints, watchpoints, execution state (`debug_state_t`), and the currently stopped thread.
- `WASMDebugControlThread`: Manages the socket server socket, thread synchronization locks, and connection status (`RUNNING`, `DETACHED`, `STOPPED`).

```
+---------------------------------------------------------------+
|                       WASMDebugEngine                         |
+---------------------------------------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|                      WASMDebugInstance                        |
|  - WASMCluster *cluster                                       |
|  - bh_list break_point_list                                   |
|  - volatile debug_state_t current_state                       |
|  - WASMExecEnv *volatile stopped_thread                       |
+---------------------------------------------------------------+
                                |
                                v
+---------------------------------------------------------------+
|                   WASMDebugControlThread                      |
|  - WASMGDBServer *server                                      |
|  - WASMDebugControlThreadStatus status                        |
+---------------------------------------------------------------+
```

### Diagram: Debug Instance and Control Thread Architecture

Sources: `core/iwasm/libraries/debug-engine/debug_engine.c`, `core/iwasm/libraries/debug-engine/debug_engine.h`

---

## 3. Remote Serial Protocol (RSP) Handlers and Packet Dispatch

The communication between the external debugger client (LLDB/GDB) and WAMR is handled by `gdbserver.c` and `handler.c`. The server listens on a configured TCP port, accepts incoming debugger connections, and processes Remote Serial Protocol (RSP) packets via a packet handler table.

### Packet Processing Workflow

1. **Incoming Byte Stream**: Bytes are read and buffered via `on_rsp_byte_arrive()` until a complete packet (`'$' ... '#' + checksum`) or an interrupt (`0x03`) is received.
2. **Dispatch**: `process_packet()` inspects the request command character and dispatches it using `packet_handler_table`.
3. **Query & Xfer Handling**: General queries (`qSupported`, `qXfer:libraries:read`) and debugging requests (local variable inspection, memory reads/writes, breakpoints) are processed by `handler.c`.

| Request Prefix | Handler Function (`handler.c` / `gdbserver.c`) | Description |
| :--- | :--- | :--- |
| `Q` | `handle_general_set` | Sets general debugger configurations (e.g., `StartNoAckMode`). |
| `q` | `handle_general_query` | Queries capabilities (`qSupported`, `C` thread info, `qXfer`). |
| `?` | `handle_threadstop_request` | Reports the stop reason and signal status of the current thread. |
| `m` / `M` | `handle_get_read_memory` / `handle_get_write_memory` | Reads or writes target memory space. |
| `Z` / `z` | `handle_add_break` / `handle_remove_break` | Adds or removes software/hardware breakpoints. |
| `c` | `handle_continue_request` | Resumes execution of the Wasm application. |

Sources: `core/iwasm/libraries/debug-engine/gdbserver.c`, `core/iwasm/libraries/debug-engine/gdbserver.h`, `core/iwasm/libraries/debug-engine/handler.c`, `core/iwasm/libraries/debug-engine/packets.c`

---

## 4. End-to-End Source Debugging Flow

The complete pipeline from source compilation to runtime debugging integration is illustrated below, emphasizing the bridge between compilation tools, runtime structures, and debuggers.

```
+-------------------------+
|   Source Code (.c/.rs)  |
+-------------------------+
             |
             | Compiling with "-g" (wasi-sdk / clang)
             v
+-------------------------+
| WebAssembly Module (.wasm)| --- (DWARF Sections Embedded) ---+
+-------------------------+                                   |
             |                                                v
             | WAMR AOT Compiler (`wamrc`)           +--------------------+
             v                                       | dwarf_extractor.cpp|
+-------------------------+                          | - SBDebugger       |
| AOT Object / Binary     |<-- (LLVM DIBuilder) -----| - SBModule         |
+-------------------------+                          +--------------------+
             |
             | Execution via `iwasm`
             v
+-------------------------------------------------+
| WAMR Runtime Execution Engine                   |
|  - WASMCluster                                  |
|  - WASMDebugInstance (`debug_engine.c`)         |
|  - WASMGDBServer     (`gdbserver.c`)            |
+-------------------------------------------------+
             |
             | TCP Socket (RSP Protocol)
             v
+-------------------------------------------------+
| External Debugger Client (LLDB / GDB)           |
+-------------------------------------------------+
```

### Diagram: End-to-End Debugging Integration

Sources: `doc/source_debugging.md`, `core/iwasm/compilation/debug/dwarf_extractor.cpp`, `core/iwasm/libraries/debug-engine/debug_engine.c`, `core/iwasm/libraries/debug-engine/gdbserver.c`

---

# Page: Host Interfaces and Embedding APIs

# Host Interfaces and Embedding APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build-scripts/runtime_lib.cmake](build-scripts/runtime_lib.cmake)
- [core/iwasm/common/wasm_native.c](core/iwasm/common/wasm_native.c)
- [doc/embed_wamr.md](doc/embed_wamr.md)
- [doc/embed_wamr_spawn_api.md](doc/embed_wamr_spawn_api.md)
- [product-mini/platforms/android/CMakeLists.txt](product-mini/platforms/android/CMakeLists.txt)
- [product-mini/platforms/darwin/CMakeLists.txt](product-mini/platforms/darwin/CMakeLists.txt)
- [product-mini/platforms/linux-sgx/CMakeLists_minimal.txt](product-mini/platforms/linux-sgx/CMakeLists_minimal.txt)
- [product-mini/platforms/linux/CMakeLists.txt](product-mini/platforms/linux/CMakeLists.txt)
- [product-mini/platforms/vxworks/CMakeLists.txt](product-mini/platforms/vxworks/CMakeLists.txt)
- [product-mini/platforms/windows/CMakeLists.txt](product-mini/platforms/windows/CMakeLists.txt)
- [wamr-compiler/CMakeLists.txt](wamr-compiler/CMakeLists.txt)
- [wamr-sdk/README.md](wamr-sdk/README.md)

</details>



## Purpose and Scope
This section provides a high-level overview of how host applications embed and interact with the WebAssembly Micro Runtime (WAMR). WAMR provides multiple host interfaces and embedding APIs, including the native C runtime API (`wasm_export.h`), the standard WebAssembly C API (`wasm_c_api.h`), native function registration mechanisms (`wasm_native.c`), and foreign function interface (FFI) bindings for higher-level languages such as Python, Go, and Rust. 

As a parent page, this document summarizes the primary embedding surfaces. For granular technical details, implementation specifics, and code samples, refer to the respective child pages.

Sources: [doc/embed_wamr.md:1-7](), [core/iwasm/include/wasm_export.h:1-50]()

---

## 4.1. wasm_export.h Runtime API

The core embedder API defined in `core/iwasm/include/wasm_export.h` governs the primary lifecycle management of WAMR runtime instances. Host applications use these routines to initialize the runtime engine (`wasm_runtime_init` or `wasm_runtime_full_init`), parse and load binary WebAssembly modules (`wasm_runtime_load`), instantiate modules into isolated memory spaces (`wasm_runtime_instantiate`), manage execution environments (`wasm_exec_env_t`), resolve functions (`wasm_runtime_lookup_function`), and execute WAMR workloads (`wasm_runtime_call_wasm`).

```mermaid
graph TD
    Init["wasm_runtime_init()"] --> Load["wasm_runtime_load()"]
    Load --> Inst["wasm_runtime_instantiate()"]
    Inst --> Lookup["wasm_runtime_lookup_function()"]
    Lookup --> ExecEnv["wasm_runtime_create_exec_env()"]
    ExecEnv --> Call["wasm_runtime_call_wasm()"]
```
*Figure 4.1: Core Embedding Life Cycle API Execution Flow*

Sources: [doc/embed_wamr.md:36-117](), [core/iwasm/include/wasm_export.h:1-100]()

For details, see [wasm_export.h Runtime API](#4.1).

---

## 4.2. Standard wasm-c-api Implementation

WAMR implements the W3C standard WebAssembly C API via `core/iwasm/include/wasm_c_api.h` and its internal translation layer. This interface allows embedders to write portable host applications conforming to the official WebAssembly C API specification. It abstracts WAMR internals into standard abstractions such as `wasm_engine_t`, `wasm_store_t`, `wasm_module_t`, `wasm_instance_t`, and `wasm_func_t`, managing strict object ownership and memory lifetimes according to the specification.

Sources: [CMakeLists.txt:168-172](), [product-mini/platforms/linux/CMakeLists.txt:170-174]()

For details, see [Standard wasm-c-api Implementation](#4.2).

---

## 4.3. Native API Export and Registration

Host applications can expose native C functions to executing WebAssembly modules using the native symbol registration subsystem managed by `core/iwasm/common/wasm_native.c`. Host functions are defined using the `NativeSymbol` structure, mapped with type signature strings (e.g., via `EXPORT_WASM_API_WITH_SIG`), and registered into the runtime using `wasm_runtime_register_natives`. The runtime resolves and verifies symbol signatures during module linking.

```mermaid
graph TD
    NativeSym["NativeSymbol struct"] --> Reg["wasm_runtime_register_natives()"]
    Reg --> List["g_native_symbols_list"]
    List --> Resolve["wasm_native_resolve_symbol()"]
    Resolve --> Inv["invokeNative assembly handler"]
```
*Figure 4.2: Native Symbol Registration and Resolution Path*

Sources: [core/iwasm/common/wasm_native.c:22-40](), [core/iwasm/common/wasm_native.c:205-235](), [doc/embed_wamr.md:73-103]()

For details, see [Native API Export and Registration](#4.3).

---

## 4.4. Language Bindings (Go, Python, Rust)

To support integration beyond C/C++, WAMR provides language bindings and FFI wrapper generators. Located under the language binding packages, these wrappers translate high-level language structures into native C calls compatible with `wasm_export.h`. They package the runtime libraries, build configurations, and packaging scripts required to embed execution engines natively into Go, Python, and Rust applications.

Sources: [doc/embed_wamr.md:4-5]()

For details, see [Language Bindings (Go, Python, Rust)](#4.4).

---

# Page: wasm_export.h Runtime API

# wasm_export.h Runtime API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
- [core/iwasm/common/wasm_application.c](core/iwasm/common/wasm_application.c)
- [core/iwasm/common/wasm_runtime_common.c](core/iwasm/common/wasm_runtime_common.c)
- [core/iwasm/common/wasm_runtime_common.h](core/iwasm/common/wasm_runtime_common.h)
- [core/iwasm/include/wasm_export.h](core/iwasm/include/wasm_export.h)
- [core/iwasm/interpreter/wasm.h](core/iwasm/interpreter/wasm.h)
- [core/iwasm/interpreter/wasm_interp_classic.c](core/iwasm/interpreter/wasm_interp_classic.c)
- [core/iwasm/interpreter/wasm_interp_fast.c](core/iwasm/interpreter/wasm_interp_fast.c)
- [core/iwasm/interpreter/wasm_loader.c](core/iwasm/interpreter/wasm_loader.c)
- [core/iwasm/interpreter/wasm_mini_loader.c](core/iwasm/interpreter/wasm_mini_loader.c)
- [core/iwasm/interpreter/wasm_runtime.c](core/iwasm/interpreter/wasm_runtime.c)
- [core/iwasm/interpreter/wasm_runtime.h](core/iwasm/interpreter/wasm_runtime.h)

</details>



## Purpose and Scope

The `wasm_export.h` header serves as the core public C embedding API facade for the WebAssembly Micro Runtime (WAMR). It exposes the essential data structures, type definitions, and function declarations required for host applications to embed the WAMR engine, initialize runtime environments, load WebAssembly (Wasm) binary modules or Ahead-Of-Time (AOT) compiled binaries, instantiate modules into isolated memory and execution contexts, invoke exported functions, manage execution environments (`WASMExecEnv`), and safely interact with linear memory and native bindings.

Sources: `core/iwasm/include/wasm_export.h:1-2524`

---

## Runtime Initialization and Termination

Embedding applications must initialize the WAMR runtime environment before invoking any other runtime services, and destroy it upon shutdown. Initialization configures memory allocation strategies (system allocator, user pool, or custom allocator) and registers built-in or custom native symbols.

### Key API Functions and Structures

- `wasm_runtime_full_init()`: Initializes the entire WAMR runtime subsystem using configuration parameters specified in `RuntimeInitArgs`.
- `wasm_runtime_destroy()`: Shuts down the runtime, releasing global resources, registered module lists, and allocator pools.
- `RuntimeInitArgs`: Struct containing configuration options such as memory allocation type (`mem_alloc_type_t`), pointer to custom native symbols (`NativeSymbol`), thread management limits, and debug settings [core/iwasm/include/wasm_export.h:219-250]().

```mermaid
graph TD
    sub5["Embedding App"] -->|"Configures"| sub4["RuntimeInitArgs"]
    sub4 -->|"Passes to"| sub3["wasm_runtime_full_init()"]
    sub3 -->|"Initializes"| sub2["wasm_runtime_malloc / mem_alloc"]
    sub3 -->|"Registers"| sub1["NativeSymbol"]
    sub2 -->|"Ready"| sub0["wasm_runtime_destroy()"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: WAMR Runtime Initialization Lifecycle linking embedder setup to core routines.*

Sources: `core/iwasm/include/wasm_export.h:219-250()`, `core/iwasm/common/wasm_runtime_common.c:1-218()`

---

## Module Loading and Unloading

Once the runtime is initialized, host applications load Wasm binary files or AOT compiled objects into an uninstantiated module representation (`wasm_module_t`).

### Key API Functions

- `wasm_runtime_load()`: Parses a byte buffer containing either a WASM binary bytecode file or an AOT binary, verifies sections, resolves internal layouts, and returns a `wasm_module_t` (internally `WASMModuleCommon`) [core/iwasm/include/wasm_export.h:62-68]().
- `wasm_runtime_load_from_sections()`: Loads a module directly from a pre-parsed list of Wasm sections [core/iwasm/interpreter/wasm_runtime.h:1-40]().
- `wasm_runtime_unload()`: Unloads a previously loaded module, freeing associated compilation, section, and type metadata.

```mermaid
graph TD
    sub2["Raw Buffer (Wasm/AOT bytes)"] -->|"wasm_runtime_load()"| sub1["WASMModuleCommon (wasm_module_t)"]
    sub1 -->|"wasm_runtime_unload()"| sub0["Freed Resources"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Module loading pipeline mapping embedding calls to internal module structs.*

Sources: `core/iwasm/include/wasm_export.h:62-68()`, `core/iwasm/interpreter/wasm_runtime.c:58-84()`

---

## Module Instantiation and Deinstantiation

Instantiation transforms an uninstantiated `wasm_module_t` into a running `wasm_module_instance_t`, allocating linear memories, tables, globals, and establishing execution contexts.

### Key API Functions

- `wasm_runtime_instantiate()`: Allocates instance memory, initializes global variables, creates table instances, resolves imports/exports, and executes the module's `start` function if present. Takes parameters for stack size, heap size, and error output buffers.
- `wasm_runtime_deinstantiate()`: Destroys the module instance, freeing all linear memory buffers, active shared heaps, and instantiated structures.

| API Function | Description | Return Type |
| :--- | :--- | :--- |
| `wasm_runtime_instantiate` | Instantiates a loaded Wasm module | `wasm_module_inst_t` |
| `wasm_runtime_deinstantiate` | Tears down a Wasm module instance | `void` |
| `wasm_runtime_is_module_inst` | Validates a module instance pointer | `bool` |

Sources: `core/iwasm/include/wasm_export.h:117-120()`, `core/iwasm/interpreter/wasm_runtime.c:1-217()`

---

## Function Execution and Invocation

To execute WebAssembly functions from the host environment, WAMR provides lookup and invocation APIs backed by execution environments (`WASMExecEnv`).

### Key API Functions and Types

- `wasm_runtime_lookup_function()`: Searches an instantiated module for an exported function by name and expected signature, returning a `wasm_function_inst_t`.
- `wasm_runtime_call_wasm()`: Invokes a WebAssembly function instance using an execution environment, passing arguments through an array of `wasm_val_t` or raw argument buffers.
- `wasm_exec_env_t`: Represents the thread-local execution context, encapsulating the current stack frame, module instance pointer, native stack boundaries, and auxiliary stack pointers [core/iwasm/include/wasm_export.h:153-156]().

```mermaid
graph TD
    sub3["wasm_module_inst_t"] -->|"wasm_runtime_lookup_function()"| sub2["wasm_function_inst_t"]
    sub2 -->|"wasm_runtime_call_wasm()"| sub1["WASMExecEnv"]
    sub1 -->|"Executes via Interpreter/AOT"| sub0["Function Output / Trap"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 3: Function execution flow mapping lookup and invocation APIs to execution environments.*

Sources: `core/iwasm/include/wasm_export.h:121-156()`, `core/iwasm/common/wasm_runtime_common.c:1-218()`

---

## Execution Environments and Instance Contexts

Native extensions and host bindings frequently need to translate application (Wasm guest) memory pointers to host-accessible pointers and check access bounds. `wasm_export.h` defines macros and helper functions to manage this mapping safely.

### Key Memory Validation and Translation Macros

- `get_module_inst(exec_env)`: Retrieves the `wasm_module_inst_t` associated with the current `wasm_exec_env_t` [core/iwasm/include/wasm_export.h:37]().
- `validate_app_addr(offset, size)`: Checks whether a given Wasm linear memory offset and length fall within valid memory boundaries [core/iwasm/include/wasm_export.h:39-40]().
- `addr_app_to_native(offset)`: Converts a WebAssembly linear memory relative offset into a direct host pointer [core/iwasm/include/wasm_export.h:45-46]().
- `addr_native_to_app(ptr)`: Converts a host pointer back to a Wasm linear memory offset [core/iwasm/include/wasm_export.h:48-49]().
- `module_malloc(size, p_native_addr)` / `module_free(offset)`: Allocates and frees memory from the Wasm application's internal heap space [core/iwasm/include/wasm_export.h:51-54]().

Sources: `core/iwasm/include/wasm_export.h:37-55()`

---

# Page: Standard wasm-c-api Implementation

# Standard wasm-c-api Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/common/wasm_c_api.c](core/iwasm/common/wasm_c_api.c)
- [core/iwasm/common/wasm_c_api_internal.h](core/iwasm/common/wasm_c_api_internal.h)
- [core/iwasm/include/wasm_c_api.h](core/iwasm/include/wasm_c_api.h)
- [core/shared/utils/bh_vector.c](core/shared/utils/bh_vector.c)
- [core/shared/utils/bh_vector.h](core/shared/utils/bh_vector.h)
- [doc/wasm_c_api.md](doc/wasm_c_api.md)
- [samples/wasm-c-api/src/callback.c](samples/wasm-c-api/src/callback.c)
- [samples/wasm-c-api/src/callback_chain.c](samples/wasm-c-api/src/callback_chain.c)
- [samples/wasm-c-api/src/empty_imports.c](samples/wasm-c-api/src/empty_imports.c)
- [samples/wasm-c-api/src/empty_imports.wat](samples/wasm-c-api/src/empty_imports.wat)
- [samples/wasm-c-api/src/global.c](samples/wasm-c-api/src/global.c)
- [samples/wasm-c-api/src/globalexportimport.c](samples/wasm-c-api/src/globalexportimport.c)
- [samples/wasm-c-api/src/hello.c](samples/wasm-c-api/src/hello.c)
- [samples/wasm-c-api/src/hostref.c](samples/wasm-c-api/src/hostref.c)
- [samples/wasm-c-api/src/memory.c](samples/wasm-c-api/src/memory.c)
- [samples/wasm-c-api/src/multi.c](samples/wasm-c-api/src/multi.c)
- [samples/wasm-c-api/src/reflect.c](samples/wasm-c-api/src/reflect.c)
- [samples/wasm-c-api/src/table.c](samples/wasm-c-api/src/table.c)
- [samples/wasm-c-api/src/trap.c](samples/wasm-c-api/src/trap.c)

</details>



## Purpose and Scope

This page details WAMR's implementation of the standard WebAssembly C API (`wasm-c-api`), defined in `core/iwasm/include/wasm_c_api.h` and implemented in `core/iwasm/common/wasm_c_api.c`. It covers the mapping between standard C API opaque types and WAMR's internal runtime representations (`wasm_export.h`, `wasm_runtime.h`), ownership and memory management rules, threading constraints, and embedder code patterns derived from the official sample suite.

Sources: `core/iwasm/include/wasm_c_api.h:1-10()`, `core/iwasm/common/wasm_c_api.c:1-30()`, `doc/wasm_c_api.md:1-10()`

---

## 1. Architecture and Data Mapping (`wasm_c_api.c` & `wasm_c_api_internal.h`)

The standard WebAssembly C API abstracts engine-specific mechanics behind structured handles. WAMR implements these handles as proxy structs that wrap internal runtime components.

- `wasm_engine_t` manages global process resources, including a vector of loaded modules (`wasm_module_ex_t`) and stores grouped by thread IDs (`core/iwasm/common/wasm_c_api_internal.h:27-33()`).
- `wasm_store_t` acts as a logical container for local WAMR objects (modules, instances, foreign objects) accessed within a single execution thread (`core/iwasm/common/wasm_c_api_internal.h:35-40()`).
- `wasm_module_ex_t` wraps WAMR's core module structure `WASMModuleCommon` alongside reference counts and optional cryptographic cache hashes (`core/iwasm/common/wasm_c_api.c:42-52()`).
- `wasm_instance_t` encapsulates `WASMModuleInstanceCommon` and exposes exported symbols through an array of `wasm_extern_t` handles (`core/iwasm/common/wasm_c_api_internal.h:212-217()`).

```mermaid
graph TD
    sub:Engine["wasm_engine_t"] -->|Manages| ModEx["wasm_module_ex_t"]
    sub:Engine -->|Groups| Store["wasm_store_t"]
    ModEx -->|Wraps| ModuleCommon["WASMModuleCommon"]
    Store -->|Owns| Instance["wasm_instance_t"]
    Instance -->|Wraps| InstCommon["WASMModuleInstanceCommon"]
    Instance -->|Exposes| Exports["wasm_extern_vec_t"]
```
*Figure 1: Mapping standard C API structures to WAMR core runtime entities.*

Sources: `core/iwasm/common/wasm_c_api.c:42-52()`, `core/iwasm/common/wasm_c_api_internal.h:27-40()`, `core/iwasm/common/wasm_c_api_internal.h:212-217()`

---

## 2. Ownership Rules and Memory Lifecycle

The C API uses the `own` macro annotation to explicitly document ownership transfer semantics (`core/iwasm/include/wasm_c_api.h:68-90()`):
- `own wasm_xxx_t*` indicates that the caller or callee assumes ownership of the allocated structure and must free it using `wasm_xxx_delete`.
- `own wasm_xxx_vec_t` transfers ownership of both the vector container and all contained elements (`core/iwasm/include/wasm_c_api.h:75()`).
- Output parameters named `out` are copy-back pointers transferring ownership from the callee back to the caller (`core/iwasm/include/wasm_c_api.h:78-79()`).

Memory allocation within `wasm_c_api.c` leverages WAMR internal allocators (`wasm_runtime_malloc`) wrapped by `malloc_internal` (`core/iwasm/common/wasm_c_api.c:93-103()`). Vectors are initialized using shared utility helpers (`bh_vector_init`) configured with optional thread-safety mutexes (`core/shared/utils/bh_vector.c:54-96()`).

```mermaid
graph TD
    Alloc["wasm_xxx_new / wasm_byte_vec_new_uninitialized"] -->|Calls| Malloc["malloc_internal / wasm_runtime_malloc"]
    Malloc -->|Allocates| Struct["wasm_xxx_t struct with own data"]
    Struct -->|Passed to Callee / Returned to Embedder| Owner["Embedder / Runtime"]
    Owner -->|Invokes| Delete["wasm_xxx_delete"]
    Delete -->|Frees Memory via| Free["wasm_runtime_free / bh_vector_destroy"]
```
*Figure 2: Object lifecycle, allocation via `malloc_internal`, and cleanup via `wasm_xxx_delete`.*

Sources: `core/iwasm/include/wasm_c_api.h:68-90()`, `core/iwasm/common/wasm_c_api.c:93-103()`, `core/iwasm/common/wasm_c_api.c:140-178()`, `core/shared/utils/bh_vector.c:54-96()`

---

## 3. Thread Model and Concurrency Constraints

The WAMR implementation of `wasm-c-api` enforces strict concurrency limits to maintain safety across embedded environments:
- **Engine Constraint**: Exactly one `wasm_engine_t` should be created per process (`core/iwasm/common/wasm_c_api.c:32()`, `doc/wasm_c_api.md:22()`).
- **Store Constraint**: A `wasm_store_t` and all associated runtime objects (instances, functions, memories) are strictly thread-affine and may only be accessed by a single thread (`core/iwasm/common/wasm_c_api.c:33-34()`, `doc/wasm_c_api.md:23()`).
- **Module Sharing**: `wasm_module_t` instances are thread-safe and can be shared across multiple threads and stores (`core/iwasm/common/wasm_c_api.c:35()`).
- **Instance Isolation**: `wasm_instance_t` cannot be shared across threads directly (`core/iwasm/common/wasm_c_api.c:36()`).

Sources: `core/iwasm/common/wasm_c_api.c:31-37()`, `doc/wasm_c_api.md:20-28()`

---

## 4. Embedding Samples and Conformance Patterns

WAMR provides a test bed of standard `wasm-c-api` conformance samples under `samples/wasm-c-api/src/`. These samples validate interoperability with the engine:

- **`hello.c`**: Demonstrates the foundational lifecycle: engine/store creation (`wasm_engine_new`, `wasm_store_new`), binary loading into a `wasm_byte_vec_t`, module compilation (`wasm_module_new`), import creation via `wasm_func_new`, instantiation (`wasm_instance_new`), export extraction, and function execution (`wasm_func_call`) (`samples/wasm-c-api/src/hello.c:21-142()`).
- **`callback.c`**: Shows host callback registration and environment closure binding using `wasm_func_new_with_env` (`samples/wasm-c-api/src/callback.c:36-60()`).
- **`trap.c`**: Illustrates error handling, trap creation (`wasm_trap_new`), and stack trace inspection via `wasm_trap_trace` and `wasm_frame_t` helper queries (`samples/wasm-c-api/src/trap.c:11-30()` and `samples/wasm-c-api/src/trap.data`).
- **`reflect.c`**: Uses reflection APIs (`wasm_module_exports`, `wasm_externtype_kind`, `wasm_func_param_arity`) to inspect module signatures and type definitions at runtime (`samples/wasm-c-api/src/reflect.c:50-192()`).
- **`global.c`**: Exercises global variable creation, mutation (`wasm_global_set`), and retrieval (`wasm_global_get`) across host and Wasm boundaries (`samples/wasm-c-api/src/global.c:33-55()`, `samples/wasm-c-api/src/global.c:117-151()`).
- **`callback_chain.c`**: Implements bidirectional invocation chains where host callbacks call back into WebAssembly exports and inspect shared linear memory via `wasm_memory_data` (`samples/wasm-c-api/src/callback_chain.c:61-125()`).

Sources: `samples/wasm-c-api/src/hello.c:21-142()`, `samples/wasm-c-api/src/callback.c:36-60()`, `samples/wasm-c-api/src/trap.c:11-30()`, `samples/wasm-c-api/src/reflect.c:50-192()`, `samples/wasm-c-api/src/global.c:33-151()`, `samples/wasm-c-api/src/callback_chain.c:61-125()`

---

# Page: Native API Export and Registration

# Native API Export and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build-scripts/runtime_lib.cmake](build-scripts/runtime_lib.cmake)
- [core/iwasm/common/arch/fneh.txt](core/iwasm/common/arch/fneh.txt)
- [core/iwasm/common/arch/invokeNative_aarch64.s](core/iwasm/common/arch/invokeNative_aarch64.s)
- [core/iwasm/common/arch/invokeNative_aarch64_simd.s](core/iwasm/common/arch/invokeNative_aarch64_simd.s)
- [core/iwasm/common/arch/invokeNative_arc.s](core/iwasm/common/arch/invokeNative_arc.s)
- [core/iwasm/common/arch/invokeNative_arm.s](core/iwasm/common/arch/invokeNative_arm.s)
- [core/iwasm/common/arch/invokeNative_arm_vfp.s](core/iwasm/common/arch/invokeNative_arm_vfp.s)
- [core/iwasm/common/arch/invokeNative_em64.s](core/iwasm/common/arch/invokeNative_em64.s)
- [core/iwasm/common/arch/invokeNative_em64_simd.s](core/iwasm/common/arch/invokeNative_em64_simd.s)
- [core/iwasm/common/arch/invokeNative_ia32.s](core/iwasm/common/arch/invokeNative_ia32.s)
- [core/iwasm/common/arch/invokeNative_mips.s](core/iwasm/common/arch/invokeNative_mips.s)
- [core/iwasm/common/arch/invokeNative_osx_universal.s](core/iwasm/common/arch/invokeNative_osx_universal.s)
- [core/iwasm/common/arch/invokeNative_thumb.s](core/iwasm/common/arch/invokeNative_thumb.s)
- [core/iwasm/common/arch/invokeNative_thumb_vfp.s](core/iwasm/common/arch/invokeNative_thumb_vfp.s)
- [core/iwasm/common/wasm_native.c](core/iwasm/common/wasm_native.c)
- [doc/export_native_api.md](doc/export_native_api.md)
- [doc/perf_tune.md](doc/perf_tune.md)
- [product-mini/platforms/android/CMakeLists.txt](product-mini/platforms/android/CMakeLists.txt)
- [product-mini/platforms/darwin/CMakeLists.txt](product-mini/platforms/darwin/CMakeLists.txt)
- [product-mini/platforms/linux-sgx/CMakeLists_minimal.txt](product-mini/platforms/linux-sgx/CMakeLists_minimal.txt)
- [product-mini/platforms/linux/CMakeLists.txt](product-mini/platforms/linux/CMakeLists.txt)
- [product-mini/platforms/vxworks/CMakeLists.txt](product-mini/platforms/vxworks/CMakeLists.txt)
- [product-mini/platforms/windows/CMakeLists.txt](product-mini/platforms/windows/CMakeLists.txt)
- [wamr-compiler/CMakeLists.txt](wamr-compiler/CMakeLists.txt)

</details>



## Purpose and Scope

The Native API Export and Registration subsystem in WAMR provides the bridge between WebAssembly (Wasm) applications and host native libraries (C/C++ functions). It allows Wasm modules running inside the runtime sandbox to invoke host functions seamlessly, with automatic or manual signature verification, memory address translation, and sandbox boundary protection. This page details the internal data structures (`NativeSymbol`), signature strings, registration and lookup mechanisms in `wasm_native.c`, architecture-specific assembly stubs (`invokeNative`), and command-line usage via `iwasm --native-lib`.

Sources: `core/iwasm/common/wasm_native.c:1-239](), [doc/export_native_api.md:1-193]()`

---

## NativeSymbol Structure and Signatures

The core entity for exporting functions is the `NativeSymbol` structure, which maps a Wasm function name to a native function pointer along with a type signature string.

- **`symbol`**: The name of the function as imported or resolved in the Wasm module.
- **`func_ptr`**: Pointer to the host native function. Must accept `wasm_exec_env_t` as its first parameter.
- **`signature`**: A string representing parameter and return types.
- **`attachment`**: Optional private data attached to the symbol.

### Signature Encoding Rules
The signature string format defines the exact function prototype expected by the runtime during verification:
- `(` and `)` enclose parameters.
- Basic types: `i` (`i32`), `I` (`i64`), `f` (`f32`), `F` (`f64`), `r` (`externref` or GC reference types).
- Special buffer and string modifiers:
  - `*`: Indicates a buffer address pointer (passed as an `i32` offset in Wasm linear memory).
  - `~`: Indicates the byte length of the preceding `*` buffer. Must immediately follow `*`.
  - `$`: Indicates a null-terminated string pointer in Wasm linear memory.

The macro `EXPORT_WASM_API_WITH_SIG` simplifies definition when the native function name matches the Wasm symbol name `[doc/export_native_api.md:1-108]()`.

Sources: `core/iwasm/common/wasm_native.c:78-174](), [doc/export_native_api.md:1-108]()`

---

## Registration and Resolution Architecture

Native APIs are registered into global or module-specific link lists maintained by `wasm_native.c`. When a module is instantiated, unresolved imports are matched against registered native symbols.

```mermaid
graph TD
  EmbedderApp["Embedder Application"] -->|wasm_runtime_register_natives| GlobalList["g_native_symbols_list (wasm_native.c)"]
  ModuleLoad["wasm_runtime_load / Instantiate"] -->|wasm_native_resolve_symbol| Lookup["lookup_symbol (Binary Search)"]
  Lookup -->|check_symbol_signature| SigCheck["check_symbol_signature (WASMFuncType)"]
  SigCheck -->|Validates types & modifiers| ResolvedPtr["Native Function Pointer"]
```
*Figure 1: Native API registration and symbol resolution data flow.*

### Key Functions
- `wasm_runtime_register_natives()`: Registers an array of `NativeSymbol` structs under a specific module name (typically `"env"`).
- `wasm_native_resolve_symbol()`: Searches `g_native_symbols_list` for a matching module and field name, invoking `lookup_symbol()` and validating signatures via `check_symbol_signature()` [core/iwasm/common/wasm_native.c:183-239]().

Sources: `core/iwasm/common/wasm_native.c:205-239](), [doc/export_native_api.md:45-80]()`

---

## Buffer Address Conversion and Boundary Check

Because WebAssembly sandboxing isolates linear memory, pointers passed from Wasm to host are relative integer offsets (`uint32`). The runtime offers automatic translation and boundary validation when using `*`, `~`, or `$` signature modifiers.

When raw `i` signatures are used instead, the native function must manually translate app offsets to host pointers and validate boundaries:
- `wasm_runtime_validate_app_addr()`: Verifies memory range accessibility.
- `wasm_runtime_addr_app_to_native()`: Converts a Wasm linear memory offset to a host virtual address [doc/export_native_api.md:155-182]().

Sources: `doc/export_native_api.md:142-183]()`

---

## Dynamic Invocation via `invokeNative` Assembly Stubs

To invoke host native functions with arbitrary numbers and types of arguments from the interpreter or execution engine, WAMR utilizes architecture-specific assembly routines named `invokeNative`.

```mermaid
graph TD
  RuntimeEngine["Interpreter / Execution Engine"] -->|Passes func_ptr, argv, argc| InvokeNativeStub["invokeNative (invokeNative_thumb.s / aarch64.s)"]
  InvokeNativeStub -->|Packs registers r0-r3 & stack space| StackAlignment["8-Byte Stack Alignment"]
  StackAlignment -->|blx / br instruction| HostFunction["Target Native Function (func_ptr)"]
  HostFunction -->|Returns result| InvokeNativeStub
  InvokeNativeStub -->|Restores registers & stack| RuntimeEngine
```
*Figure 2: Control flow of dynamic native invocation through assembly stubs.*

### Architecture Implementation Details
- **ARM / Thumb**: `invokeNative` handles integer registers (`r0`-(`r3`), stack arguments for excess parameters, and 8-byte stack alignment requirements (`core/iwasm/common/arch/invokeNative_thumb.s`, `core/iwasm/common/arch/invokeNative_thumb_vfp.s`).
- **AArch64 / x86_64 / x86_32**: Separate assembly implementations handle calling conventions, float/vector register passing (VFP/SIMD), and return value propagation.

Sources: `core/iwasm/common/arch/invokeNative_thumb.s:1-103](), [core/iwasm/common/arch/invokeNative_thumb_vfp.s:1-111]()`

---

## Native Library Samples and Command-Line Integration

Developers can package native libraries as shared objects and load them dynamically at runtime via the `iwasm` command-line interface using the `--native-lib` flag:

```bash
iwasm --native-lib=<path_to_shared_lib> <wasm_file>
```

This loads the shared library, extracts exported native symbol registrations, and binds them during module instantiation [doc/export_native_api.md:132-139]().

Sources: `doc/export_native_api.md:132-139]()`

---

# Page: Language Bindings (Go, Python, Rust)

# Language Bindings (Go, Python, Rust)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/common/gc/gc_type.c](core/iwasm/common/gc/gc_type.c)
- [doc/ref_types.md](doc/ref_types.md)
- [language-bindings/go/README.md](language-bindings/go/README.md)
- [language-bindings/go/build.sh](language-bindings/go/build.sh)
- [language-bindings/go/go.mod](language-bindings/go/go.mod)
- [language-bindings/go/go.sum](language-bindings/go/go.sum)
- [language-bindings/go/samples/run.sh](language-bindings/go/samples/run.sh)
- [language-bindings/go/samples/test.go](language-bindings/go/samples/test.go)
- [language-bindings/go/wamr/cgo.go](language-bindings/go/wamr/cgo.go)
- [language-bindings/go/wamr/instance.go](language-bindings/go/wamr/instance.go)
- [language-bindings/go/wamr/module.go](language-bindings/go/wamr/module.go)
- [language-bindings/go/wamr/packaged/lib/darwin-aarch64/dummy.go](language-bindings/go/wamr/packaged/lib/darwin-aarch64/dummy.go)
- [language-bindings/python/MANIFEST.in](language-bindings/python/MANIFEST.in)
- [language-bindings/python/README.md](language-bindings/python/README.md)
- [language-bindings/python/setup.py](language-bindings/python/setup.py)
- [language-bindings/python/src/wamr/__init__.py](language-bindings/python/src/wamr/__init__.py)
- [language-bindings/python/src/wamr/libs/.placeholder](language-bindings/python/src/wamr/libs/.placeholder)
- [language-bindings/python/src/wamr/wamrapi/__init__.py](language-bindings/python/src/wamr/wamrapi/__init__.py)
- [language-bindings/python/src/wamr/wasmcapi/__init__.py](language-bindings/python/src/wamr/wasmcapi/__init__.py)
- [language-bindings/python/src/wamr/wasmcapi/binding.py](language-bindings/python/src/wamr/wasmcapi/binding.py)
- [language-bindings/python/src/wamr/wasmcapi/ffi.py](language-bindings/python/src/wamr/wasmcapi/ffi.py)
- [language-bindings/python/wamr-api/README.md](language-bindings/python/wamr-api/README.md)
- [language-bindings/python/wasm-c-api/docs/design.md](language-bindings/python/wasm-c-api/docs/design.md)
- [language-bindings/python/wasm-c-api/tests/test_basic.py](language-bindings/python/wasm-c-api/tests/test_basic.py)

</details>



## Purpose and Scope
This page covers the technical layout, architecture, build pipelines, and packaging mechanisms of WAMR's language bindings (specifically Go and Python). WAMR provides foreign function interface (FFI) wrappers that enable host applications written in managed languages to load, instantiate, inspect, and execute WebAssembly modules using the core WAMR runtime engine (`libiwasm`) without writing raw C code.

---

## 1. Repository Layout and Organization
The language bindings reside under the `language-bindings/` directory at the root of the repository. Each language implementation maintains its own build scripts, wrapper packages, test suites, and sample applications.

The layout is structured as follows:
- `language-bindings/go/`: Go package (`wamr`), Cgo bridge layer, packaged includes/libraries, and test/sample scripts [language-bindings/go/wamr/cgo.go:8-17](), [language-bindings/go/build.sh:8-27]().
- `language-bindings/python/`: Python package (`wamr-python`), split into high-level bindings (`wamr.wamrapi`) and raw WASM-C-API bindings (`wamr.wasmcapi`) via `ctypes` [language-bindings/python/README.md:1-36](), [language-bindings/python/src/wamr/wasmcapi/ffi.py:11-50]().

```mermaid
graph TD
    Root["wasm-micro-runtime"] --> LB["language-bindings/"]
    LB --> Go["go/"]
    LB --> Py["python/"]
    Go --> GoPkg["wamr/ (Cgo Package)"]
    Go --> GoPack["packaged/ (libiwasm.a & Headers)"]
    Py --> PyRoot["src/wamr/"]
    PyRoot --> PyApi["wamrapi/ (High-Level API)"]
    PyRoot --> PyCapi["wasmcapi/ (ctypes FFI Bindings)"]
    
    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Directory layout and architectural separation of language bindings.*

Sources: `language-bindings/python/README.md:1-37]`, `language-bindings/go/wamr/cgo.go:8-17]`

---

## 2. Go Bindings and Cgo Integration
The Go bindings (`github.com/bytecodealliance/wasm-micro-runtime/language-bindings/go`) utilize Cgo to interface directly with WAMR's public C runtime APIs defined in `wasm_export.h`.

### Cgo Configuration and Header Binding
The Cgo header (`cgo.go`) establishes compilation flags (`CFLAGS`), linker directives (`LDFLAGS`), dynamic library search paths (`-rpath`), and includes the primary WAMR header [language-bindings/go/wamr/cgo.go:8-17]():
```go
// #cgo CFLAGS: -I${SRCDIR}/packaged/include
// #cgo LDFLAGS: -liwasm -lm
// ...
// #include <wasm_export.h>
import "C"
```

### Module and Instance Management
- **`NewModule`**: Wraps `wasm_runtime_load` to parse WebAssembly bytecode buffers into a `*Module` struct [language-bindings/go/wamr/module.go:21-47]().
- **`NewInstance`**: Wraps `wasm_runtime_instantiate` and `wasm_runtime_create_exec_env` to allocate linear memory, global heaps, and execution environments for a module instance [language-bindings/go/wamr/instance.go:76-110]().
- **Function Execution**: `CallFunc` and `CallFuncV` look up exported functions via `wasm_runtime_lookup_function` and invoke them using `wasm_runtime_call_wasm` [language-bindings/go/wamr/instance.go:125-160]().

```mermaid
graph TD
    GoApp["Go Application"] -->|Calls| NewMod["wamr.NewModule()"]
    NewMod -->|Cgo Invocation| CLoad["C.wasm_runtime_load()"]
    CLoad --> WasmMod["C.wasm_module_t"]
    
    GoApp -->|Calls| NewInst["wamr.NewInstance()"]
    NewInst -->|Cgo Invocation| CInstantiate["C.wasm_runtime_instantiate()"]
    CInstantiate --> CEnv["C.wasm_runtime_create_exec_env()"]
    CEnv --> WasmInst["C.wasm_module_inst_t"]

    GoApp -->|Calls| CallF["Instance.CallFunc()"]
    CallF --> CCall["C.wasm_runtime_call_wasm()"]
    
    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 2: Go Cgo execution flow from high-level Go wrappers to `libiwasm` routines.*

Sources: `language-bindings/go/wamr/module.go:21-47]`, `language-bindings/go/wamr/instance.go:76-110]`, `language-bindings/go/wamr/cgo.go:8-17]`

---

## 3. Python Bindings and ctypes Integration
The Python package (`wamr-python`) supports Python $\ge$ `3.10` and exposes two distinct interface layers:
1. **`wamr.wamrapi`**: Object-oriented high-level bindings (`Engine`, `Module`, `Instance`, `ExecEnv`) [language-bindings/python/README.md:21-25]().
2. **`wamr.wasmcapi`**: Low-level Foreign Function Interface (FFI) bindings built on Python's `ctypes` module [language-bindings/python/src/wamr/wasmcapi/ffi.py:11-50]().

### Dynamic Library Loading
The `ffi.py` module inspects `sys.platform` to locate the appropriate precompiled shared library (`libiwasm.so`, `iwasm.dll`, or `libiwasm.dylib`), resolves paths relative to the repository root, and loads it via `ctypes.cdll.LoadLibrary` [language-bindings/python/src/wamr/wasmcapi/ffi.py:22-50]():
```python
if sys.platform == "linux":
    BUILDING_DIR = "product-mini/platforms/linux/build"
    LIBRARY_NAME = "libiwasm.so"
...
libiwasm = c.cdll.LoadLibrary(libpath)
```

### C-API Struct and Union Mappings
`ffi.py` mirrors the WebAssembly C API structures, including `wasm_val_t` and its underlying union type `wasm_val_union`, allowing direct manipulation of WAMR values from Python [language-bindings/python/src/wamr/wasmcapi/ffi.py:57-74]():
```python
class wasm_val_union(c.Union):
    _fields_ = [
        ("i32", c.c_int32),
        ("i64", c.c_int64),
        ("f32", c.c_float),
        ("f64", c.c_double),
        ("ref", c.POINTER(wasm_ref_t)),
    ]

class wasm_val_t(c.Structure):
    _fields_ = [
        ("kind", c.c_uint8),
        ("of", wasm_val_union),
    ]
```

Sources: `language-bindings/python/README.md:21-25]`, `language-bindings/python/src/wamr/wasmcapi/ffi.py:22-74]`

---

## 4. Build and Packaging Pipelines
Both Go and Python bindings rely on out-of-tree or pre-built static/shared binaries of `libiwasm` generated from the `product-mini` platform CMake build system [language-bindings/go/build.sh:19-25](), [language-bindings/python/src/wamr/wasmcapi/ffi.py:22-30]().

### Go Packaging Script (`build.sh`)
The Go build script (`language-bindings/go/build.sh`) performs the following operations:
1. Detects the host operating system (`PLATFORM`) and architecture (`ARCH`) [language-bindings/go/build.sh:6-15]().
2. Copies public C headers (`*.h`) into `language-bindings/go/wamr/packaged/include` [language-bindings/go/build.sh:17]().
3. Invokes CMake inside `product-mini/platforms/${PLATFORM}` with threading, call stack dumping, and memory profiling flags enabled [language-bindings/go/build.sh:19-22]().
4. Compiles `libiwasm.a` and copies it into the appropriate target folder under `packaged/lib/` [language-bindings/go/build.sh:23-24]().
5. Executes the Go test suite (`go test`) [language-bindings/go/build.sh:26-27]().

### Python Packaging and Setup Hook (`setup.py`)
The Python setuptools configuration (`setup.py`) registers custom setuptools command hooks (`PreDevelopCommand`, `PreInstallCommand`, `PreEggInfoCommand`) that trigger `utils/create_lib.sh` prior to package installation or editable link creation [language-bindings/python/setup.py:19-40]():
```python
def build_library():
    cur_path = pathlib.Path(__file__).parent
    check_call(f"{cur_path}/utils/create_lib.sh".split())

class PreInstallCommand(install):
    def run(self):
        build_library()
        install.run(self)
```

Sources: `language-bindings/go/build.sh:6-27]`, `language-bindings/python/setup.py:19-40]`

---

# Page: Built-in Libraries (libc, WASI, extensions)

# Built-in Libraries (libc, WASI, extensions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c](core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c)

</details>



The `core/iwasm/libraries/` directory within WAMR provides standard C library implementations, sandboxed system interfaces (WASI), networking extensions, machine learning backends (`wasi-nn`), and debugging or attestation protocols. These built-in libraries bridge WebAssembly modules running inside the interpreter or AOT engine to host environments without requiring a full OS-level user space, maintaining safety, determinism, and sandboxing guarantees.

For full architectural breakdown, refer to the child pages:
- [libc-builtin, libc-emcc, uvwasi](#5.1)
- [libc-wasi and Sandboxed System Primitives](#5.2)
- [Socket API (lib-socket)](#5.3)
- [wasi-nn Machine Learning Backends](#5.4)
- [Debug Engine and lib-rats](#5.5)

```mermaid
graph TD
    subgraph "Natural Language Space: Built-in Libraries"
        A["Built-in C Library"]
        B["WASI System Primitives"]
        C["Socket Extensions"]
        D["Machine Learning (wasi-nn)"]
        E["Debug Engine & Attestation"]
    end

    subgraph "Code Entity Space: WAMR Library Modules"
        F["core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c"]
        G["core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c"]
        H["core/iwasm/libraries/lib-socket/lib_socket.c"]
        I["core/iwasm/libraries/wasi-nn/wasi_nn.c"]
        J["core/iwasm/libraries/debug/gdb_server.c"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:1-194]()*

---

## 5.1. libc-builtin, libc-emcc, uvwasi

The `libc-builtin` component supplies a minimal set of standard C library functions (such as memory manipulation, string operations, and formatted printing like `_vprintf_wa`) directly within WAMR for embedded environments that lack external sysroots [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:110-120](). Alongside this, `libc-emcc` implements Emscripten-specific environment support to run modules compiled with the Emscripten toolchain, while `uvwasi` provides an alternative system-call backend leveraging libuv.

For detailed documentation on minimal libc wrappers, emscripten compatibility layers, alternative backends, and the `wamr-sdk` sysroot layout, see [libc-builtin, libc-emcc, uvwasi](#5.1).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:1-194]()*

---

## 5.2. libc-wasi and Sandboxed System Primitives

The `libc-wasi` module implements the WebAssembly System Interface (WASI), offering capability-based sandboxing for file I/O, clocks, environment variables, and command-line arguments. Sandboxed System Primitives (`ssp_config`) enforce strict capability rights on file descriptor tables (`fd tables`) and preopened directories (`preopens`), preventing untrusted Wasm modules from escaping their designated virtual root directories.

For a thorough examination of WASI wrapper structures, fd mapping, capability rights enforcement, and configuration primitives, see [libc-wasi and Sandboxed System Primitives](#5.2).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:6-48]()*

---

## 5.3. Socket API (lib-socket)

To support networked applications, the `lib-socket` library extends WASI functionality by providing Berkeley socket-compatible network operations within WebAssembly. It maps network requests down to the host platform via the `os_socket` abstraction layer, enabling TCP and UDP socket creation, binding, listening, and data transmission.

For code examples, test suites, and detailed usage of socket extensions and platform network abstractions, see [Socket API (lib-socket)](#5.3).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:6-15]()*

---

## 5.4. wasi-nn Machine Learning Backends

The `wasi-nn` library implements the proposed WebAssembly Neural Network standard interface, allowing Wasm guests to execute high-performance machine learning inference. It acts as an abstraction layer over native ML backends such as OpenVINO, TensorFlow Lite (`TFLite`), and `llama.cpp`, managing tensor data allocation and model execution contexts.

For container setups, compilation recipes, backend implementations, and integration tests, see [wasi-nn Machine Learning Backends](#5.4).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:8-17]()*

---

## 5.5. Debug Engine and lib-rats

The debugging engine (`debug`) implements a GDB-compatible remote debugging server protocol, enabling step-through debugging, breakpoint management, and variable inspection for running WebAssembly instances. Additionally, `lib-rats` provides remote attestation functionalities tailored for secure enclaves (such as Intel SGX).

For protocol handshakes, debug server message routing, and remote attestation libraries, see [Debug Engine and lib-rats](#5.5).

*Sources: [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:16-22]()*

---

# Page: libc-builtin, libc-emcc, uvwasi

# libc-builtin, libc-emcc, uvwasi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/iwasm_aot.cmake](core/iwasm/aot/iwasm_aot.cmake)
- [core/iwasm/fast-jit/iwasm_fast_jit.cmake](core/iwasm/fast-jit/iwasm_fast_jit.cmake)
- [core/iwasm/libraries/lib-rats/lib_rats.cmake](core/iwasm/libraries/lib-rats/lib_rats.cmake)
- [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c](core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c)
- [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c](core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c)
- [core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake](core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake)
- [core/iwasm/libraries/libc-uvwasi/libc_uvwasi_wrapper.c](core/iwasm/libraries/libc-uvwasi/libc_uvwasi_wrapper.c)
- [core/iwasm/libraries/simde/simde.cmake](core/iwasm/libraries/simde/simde.cmake)
- [samples/workload/tensorflow/README.md](samples/workload/tensorflow/README.md)
- [samples/workload/tensorflow/build.sh](samples/workload/tensorflow/build.sh)
- [samples/workload/tensorflow/tf_lite.patch](samples/workload/tensorflow/tf_lite.patch)
- [samples/workload/wasm-av1/build.sh](samples/workload/wasm-av1/build.sh)
- [tests/regression/ba-issues/issues/issue-980004/poll_oneoff_out_of_bounds_write.wasm](tests/regression/ba-issues/issues/issue-980004/poll_oneoff_out_of_bounds_write.wasm)
- [tests/regression/ba-issues/issues/issue-980004/poll_oneoff_out_of_bounds_write.wat](tests/regression/ba-issues/issues/issue-980004/poll_oneoff_out_of_bounds_write.wat)
- [tests/regression/ba-issues/issues/issue-980005/poll_oneoff_out_of_bounds_read.wasm](tests/regression/ba-issues/issues/issue-980005/poll_oneoff_out_of_bounds_read.wasm)
- [tests/regression/ba-issues/issues/issue-980005/poll_oneoff_out_of_bounds_read.wat](tests/regression/ba-issues/issues/issue-980005/poll_oneoff_out_of_bounds_read.wat)

</details>



## Purpose and Scope

This section documents the built-in library subsystems and alternative runtime backends provided by WAMR in `core/iwasm/libraries/`. These components bridge WebAssembly guest applications and host system resources without requiring a full operating system inside the sandbox. Specifically, this page covers:
- **`libc-builtin`**: A lightweight, minimal C library wrapper designed for small-footprint standalone WebAssembly applications.
- **`libc-emcc`**: An Emscripten compatibility layer that routes emscripten system calls and indirect invocation stubs to native host implementations.
- **`uvwasi`**: An alternative WASI execution backend utilizing Node.js `uvwasi` and `libuv` libraries for robust filesystem and system primitive handling.
- **`wamr-sdk` Sysroot**: The integration mechanism for compiling complex workloads (such as TensorFlow Lite) using customized SDK sysroots and symbol patching.

Sources:
- `core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:1-47` [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c]()
- `core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:1-43` [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c]()
- `core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake:1-59` [core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake]()
- `samples/workload/tensorflow/build.sh:1-55` [samples/workload/tensorflow/build.sh]()

---

## 1. libc-builtin (Minimal Libc Wrappers)

The `libc-builtin` component provides basic C library routines (such as formatted printing, memory management wrappers, and string operations) for WebAssembly modules that do not link against full WASI libc implementations. 

### Implementation and Memory Safety

Because WebAssembly modules operate within a restricted linear memory space, host wrappers must validate all pointers passed from the guest before dereferencing them. `core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c` defines helper macros that bind guest execution environments to runtime memory validation functions:
- `get_module_inst(exec_env)` retrieves the active `wasm_module_inst_t` via `wasm_runtime_get_module_inst` [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:24-25]().
- `validate_app_addr(offset, size)` checks whether a guest buffer falls within valid linear memory bounds [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:27-28]().
- `addr_app_to_native(offset)` translates guest offsets into host pointers [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:36-37]().

The internal formatting engine `_vprintf_wa` handles variable argument lists (`_va_list`) safely across the WebAssembly boundary [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:110-120](). It validates native address ranges for variable arguments (`CHECK_VA_ARG`) to prevent out-of-bounds reads during string formatting [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:55-63]().

### Diagram: libc-builtin Data Flow and Validation

```mermaid
graph TD
    A["GuestModule"] -->|"Calls printf/fprintf"| B["_vprintf_wa"]
    B -->|"wasm_runtime_get_native_addr_range"| C["MemoryValidator"]
    C -->|"Checks bounds"| D{"Valid?"}
    D -->|Yes| E["Host Output Function out()"]
    D -->|No| F["Trigger Exception / Fail"]

    sub-graph Code-Entity-Space
        B
        C
        E
    end
```
Sources:
- `core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c:1-120` [core/iwasm/libraries/libc-builtin/libc_builtin_wrapper.c]()

---

## 2. libc-emcc (Emscripten Compatibility Layer)

The `libc-emcc` library enables WebAssembly binaries compiled with the Emscripten toolchain (`emcc`) to execute directly within WAMR. Emscripten modules rely on specific internal JavaScript/system call interfaces (such as `__sys_read`, `__sys_stat64`, and indirect function invocation stubs) that must be resolved by the host runtime.

### Key Functions and Data Structures

- **Indirect Call Wrappers**: Emscripten generates dynamic dispatch stubs that invoke functions via table indices. `core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c` implements signature-specific wrappers like `invoke_viiii_wrapper`, `invoke_iii_wrapper`, and `invoke_ii_wrapper` which translate host arguments into WASM `argv` arrays and delegate execution to `wasm_runtime_call_indirect` [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:46-120]().
- **Filesystem and Stat Translation**: Emscripten expects specific struct layouts for file metadata. The `struct stat_emcc` structure matches Emscripten's ABI expectations [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:127-144](). The helper function `statbuf_native2app` converts host `struct stat` fields into the emscripten-compatible `struct stat_emcc` format [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:162-191]().
- **System Call Interception**: Functions like `__sys_stat64_wrapper` and `__sys_fstat64_wrapper` validate host pointers using `validate_native_addr` before populating app-space stat buffers [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:193-228]().

### Diagram: libc-emcc System Call Routing

```mermaid
graph TD
    A["EmscriptenModule"] -->|"__sys_stat64"| B["__sys_stat64_wrapper"]
    B -->|"validate_native_addr"| C["MemoryCheck"]
    C -->|Valid| D["Host stat() syscall"]
    D -->|Result| E["statbuf_native2app"]
    E -->|"Populate struct stat_emcc"| F["Guest Memory"]

    sub-graph Code-Entity-Space
        B
        D
        E
    end
```
Sources:
- `core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:1-228` [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c]()

---

## 3. uvwasi (Alternative WASI Backend)

While WAMR provides a native implementation of WASI (`libc-wasi`), it also supports an alternative backend based on Node.js `uvwasi` and `libuv`. This backend delegates WASI system calls to `uvwasi`, providing cross-platform file, directory, and environment management backed by `libuv`.

### CMake Integration

The build system configuration in `core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake` uses CMake's `FetchContent` module to automatically download and build `libuv` and `uvwasi` if they are not found via `find_package`:
- Fetches `libuv` (`v1.51.0`) [core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake:13-36]().
- Fetches `uvwasi` (pinned git commit) [core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake:38-52]().
- Defines compilation flags `-DWASM_ENABLE_LIBC_WASI=1 -DWASM_ENABLE_UVWASI=1` [core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake:15]().

### Wrapper Implementation

`core/iwasm/libraries/libc-uvwasi/libc_uvwasi_wrapper.c` bridges WAMR execution environments with `uvwasi_t` contexts [core/iwasm/libraries/libc-uvwasi/libc_uvwasi_wrapper.c:81-97](). 
- **Error Code Normalization**: `uvwasi_errno_t` is defined as `uint32_t` instead of `uint16_t` to avoid garbage upper bits in WebAssembly return values [core/iwasm/libraries/libc-uvwasi/libc_uvwasi_wrapper.c:33-42]().
- **Argument Handling**: `wasi_args_get` queries argument sizes via `uvwasi_args_sizes_get`, validates pointers, allocates host memory, and translates native argument string pointers back into WebAssembly app offsets using `addr_native_to_app` [core/iwasm/libraries/libc-uvwasi/libc_uvwasi_wrapper.c:100-139]().

### Diagram: uvwasi Backend Architecture

```mermaid
graph TD
    A["WasmModuleInstance"] -->|"wasm_runtime_get_wasi_ctx"| B["WASIContext"]
    B -->|"uvwasi"| C["uvwasi_t Instance"]
    C -->|"wasi_args_get"| D["uvwasi_args_get()"]
    D -->|"libuv filesystem/os"| E["Host OS Kernel"]

    sub-graph Code-Entity-Space
        B
        C
        D
    end
```
Sources:
- `core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake:1-59` [core/iwasm/libraries/libc-uvwasi/libc_uvwasi.cmake]()
- `core/iwasm/libraries/libc-uvwasi/libc_uvwasi_wrapper.c:1-139` [core/iwasm/libraries/libc-uvwasi/libc_uvwasi_wrapper.c]()

---

## 4. wamr-sdk Sysroot and Workload Integration

When building advanced workloads like TensorFlow Lite for WebAssembly, standard system libraries often need adjustment to avoid symbol collisions or missing implementations. 

### SDK Patching Workflow

The TensorFlow Lite workload build script (`samples/workload/tensorflow/build.sh`) demonstrates how the emsdk/wamr-sdk sysroot is prepared and patched:
1. **Emscripten SDK Setup**: Clones and activates Emscripten (`2.0.26`) under `core/deps/emsdk` [samples/workload/tensorflow/build.sh:35-42]().
2. **Libc Archival Hacking**: Modifies Emscripten's pre-compiled `libc.a` by removing conflicting object files (`open.o`, `mmap.o`, `munmap.o`, `library_pthread_stub.o`, `pthread_self.o`) using `emar` and recreating the index with `emranlib` [samples/workload/tensorflow/build.sh:44-54]().
3. **Compilation and Linking**: Applies `tf_lite.patch` to configure compiler flags (`-msimd128`, `-mbulk-memory`, `-matomics`) and linker options (`--shared-memory`, `--export=__heap_base`) [samples/workload/tensorflow/tf_lite.patch:21-30]() before invoking `iwasm` with `-DWAMR_BUILD_LIB_PTHREAD=1 -DWAMR_BUILD_LIBC_EMCC=1` [samples/workload/tensorflow/build.sh:131]().

Sources:
- `samples/workload/tensorflow/build.sh:1-133` [samples/workload/tensorflow/build.sh]()
- `samples/workload/tensorflow/tf_lite.patch:1-63` [samples/workload/tensorflow/tf_lite.patch]()

---

# Page: libc-wasi and Sandboxed System Primitives

# libc-wasi and Sandboxed System Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/lib-socket/inc/wasi_socket_ext.h](core/iwasm/libraries/lib-socket/inc/wasi_socket_ext.h)
- [core/iwasm/libraries/lib-socket/src/wasi/wasi_socket_ext.c](core/iwasm/libraries/lib-socket/src/wasi/wasi_socket_ext.c)
- [core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c](core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/include/wasmtime_ssp.h](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/include/wasmtime_ssp.h)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/locking.h](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/locking.h)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/posix.c](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/posix.c)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/queue.h](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/queue.h)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/random.c](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/random.c)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/random.h](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/random.h)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/refcount.h](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/refcount.h)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/ssp_config.h](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/ssp_config.h)
- [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/str.c](core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/str.c)
- [core/shared/platform/common/posix/posix_socket.c](core/shared/platform/common/posix/posix_socket.c)
- [core/shared/platform/include/platform_api_extension.h](core/shared/platform/include/platform_api_extension.h)
- [core/shared/platform/linux-sgx/sgx_socket.c](core/shared/platform/linux-sgx/sgx_socket.c)
- [core/shared/platform/linux-sgx/sgx_socket.h](core/shared/platform/linux-sgx/sgx_socket.h)
- [core/shared/platform/windows/win_socket.c](core/shared/platform/windows/win_socket.c)
- [doc/socket_api.md](doc/socket_api.md)
- [product-mini/platforms/common/libc_wasi.c](product-mini/platforms/common/libc_wasi.c)

</details>



## Purpose and Scope

The `libc-wasi` component in the Wasm-Micro-Runtime (WAMR) implements the WebAssembly System Interface (WASI) specification (specifically WASIp1 preview1) alongside a port of Wasmtime's Sandboxed System Primitives (SSP). It provides a secure, capability-based host interface for WebAssembly modules to interact with system resources such as files, directories, clocks, environment variables, command-line arguments, and networking—without granting unbounded access to the host operating system.

---

## 1. WASI Context and Wrapper Architecture

The integration between WAMR's core virtual machine instance (`wasm_module_inst_t`) and the WASI runtime is managed through a per-instance WASI context (`wasi_ctx_t`) defined and handled in `core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c` and `core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/include/wasmtime_ssp.h`. 

When a Wasm application invokes a WASI import (e.g., `args_get`, `clock_time_get`), the wrapper retrieves the execution environment's module instance and extracts its associated `wasi_ctx_t` using `wasm_runtime_get_wasi_ctx` [core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c:23-24](). Validation macros ensure that memory accesses and pointer offsets passed from the guest application stay within bounds before translating them to native host pointers.

### Diagram: WASI Wrapper Data Flow

```mermaid
graph TD
    subgraph "Guest Space"
        A["Wasm Application Call"] --> B["__imported_wasi_snapshot_preview1_*"]
    end
    subgraph "Host Space WAMR Core"
        B --> C["libc_wasi_wrapper.c"]
        C --> D["wasm_runtime_get_wasi_ctx()"]
        D --> E["WASIContext Structure"]
        C --> F["wasm_runtime_validate_app_addr()"]
    end
    subgraph "SSP / Underlying OS"
        C --> G["wasmtime_ssp_* functions"]
        G --> H["posix.c / os_* routines"]
    end

    title "WASI Wrapper and SSP Data Flow"
```
Sources: `core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c:16-43`, `core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c:114-156`

---

## 2. File Descriptor Tables, Preopens, and Capability Rights

WASI enforces capability-based security by restricting file system access to preopened directories (`prestats`) and tracking open descriptors inside a private file descriptor table (`curfds`). 

### File Descriptor Management
- **`curfds`**: Represents the table of currently open files and sockets mapped to specific capability rights (`wasmtime_ssp.h:65-68`).
- **`prestats`**: Manages preopened directories injected via host CLI flags (e.g., `--dir` or `--map-dir`) [product-mini/platforms/common/libc_wasi.c:85-105](). Functions such as `wasmtime_ssp_fd_prestat_get` and `wasmtime_ssp_fd_prestat_dir_name` query these preopens [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/include/wasmtime_ssp.h:55-63]().
- **Rights Enforcement**: Every file descriptor operation validates base and inheriting rights [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/include/wasmtime_ssp.h:122-126]() defined in `core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/rights.h`.

Sources: `core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/include/wasmtime_ssp.h:55-138`, `core/iwasm/libraries/libc-wasi/libc_wasi_wrapper.c:74-96`

---

## 3. Sandboxed System Primitives (SSP) Configuration & Platform Adaptation

The SSP layer sits beneath `libc-wasi` and maps WASI system calls to host platform interfaces. Platform-specific conditional compilation flags are governed by `ssp_config.h` [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/ssp_config.h:14-115]().

### Configuration Parameters
- **`CONFIG_HAS_GETRANDOM`**: Decides whether to use `getrandom()` or fallback mechanisms for entropy collection (`random.c`) on Linux and NuttX [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/ssp_config.h:35-43]().
- **`CONFIG_HAS_CAP_ENTER`**: Enables capability modes on supporting operating systems like CloudABI, FreeRTOS, or Zephyr [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/ssp_config.h:45-50]().
- **Clock and Sleep Management**: Manages nanosecond sleep configurations via `CONFIG_HAS_CLOCK_NANOSLEEP` [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/ssp_config.h:52-58]() and monotonic/realtime clock mapping in `posix.c` [core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/posix.c:97-122]().

Sources: `core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/ssp_config.h:1-115`, `core/iwasm/libraries/libc-wasi/sandboxed-system-primitives/src/posix.c:97-122`

---

## 4. Socket Extensions (`lib-socket`) and Network Capability Controls

While standard WASIp1 preview1 intentionally omits client socket creation (`socket()`), `connect()`, and `listen()` to preserve strict capability containment [doc/socket_api.md:92-108](), WAMR provides an optional socket extension library (`lib-socket`) to support standard Berkeley/POSIX socket APIs [doc/socket_api.md:109-120]().

### Network Capability Controls
- **`--addr-pool`**: Restricts network operations by enforcing CIDR address ranges. Applications may only `bind()` or `connect()` to IP addresses previously registered in the host address pool [doc/socket_api.md:59-66]().
- **`--allow-resolve`**: Restricts domain name lookups via whitelist patterns and wildcards [doc/socket_api.md:68-75]().

### Diagram: Cross-Platform Socket Abstraction

```mermaid
graph TD
    subgraph "Wasm Application"
    A["socket() / connect() / bind()"] --> B["wasi_socket_ext.c"]
    end

    subgraph "Host OS Abstraction Layer"
    B --> C["posix_socket.c"]
    B --> D["win_socket.c"]
    B --> E["sgx_socket.c"]
    end

    subgraph "Underlying System Calls"
    C --> F["socket() / connect() / bind() (POSIX)"]
    D --> G["Winsock2 API (Windows)"]
    E --> H["ocall_* (Intel SGX Enclave)"]
    end

    title "Socket API Abstraction and Call Routing"
```
Sources: `core/iwasm/libraries/lib-socket/src/wasi/wasi_socket_ext.c:168-218`, `core/shared/platform/common/posix/posix_socket.c:119-150`, `core/shared/platform/windows/win_socket.c:62-122`, `core/shared/platform/linux-sgx/sgx_socket.c:16-78`

---

# Page: Socket API (lib-socket)

# Socket API (lib-socket)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/lib-socket/test/build.sh](core/iwasm/libraries/lib-socket/test/build.sh)
- [core/iwasm/libraries/lib-socket/test/nslookup.c](core/iwasm/libraries/lib-socket/test/nslookup.c)
- [core/iwasm/libraries/lib-socket/test/tcp_udp.c](core/iwasm/libraries/lib-socket/test/tcp_udp.c)
- [core/iwasm/libraries/lib-wasi-threads/test/build.sh](core/iwasm/libraries/lib-wasi-threads/test/build.sh)
- [core/iwasm/libraries/lib-wasi-threads/test/linear_memory_size_update.c](core/iwasm/libraries/lib-wasi-threads/test/linear_memory_size_update.c)
- [samples/socket-api/CMakeLists.txt](samples/socket-api/CMakeLists.txt)
- [samples/socket-api/README.md](samples/socket-api/README.md)
- [samples/socket-api/wasm-src/CMakeLists.txt](samples/socket-api/wasm-src/CMakeLists.txt)
- [samples/socket-api/wasm-src/send_recv.c](samples/socket-api/wasm-src/send_recv.c)
- [samples/socket-api/wasm-src/socket_opts.c](samples/socket-api/wasm-src/socket_opts.c)
- [samples/socket-api/wasm-src/tcp_client.c](samples/socket-api/wasm-src/tcp_client.c)
- [samples/socket-api/wasm-src/tcp_server.c](samples/socket-api/wasm-src/tcp_server.c)
- [samples/socket-api/wasm-src/udp_client.c](samples/socket-api/wasm-src/udp_client.c)
- [samples/socket-api/wasm-src/udp_server.c](samples/socket-api/wasm-src/udp_server.c)
- [samples/workload/CMakeLists.txt](samples/workload/CMakeLists.txt)
- [tests/wamr-test-suites/wasi-test-script/pipe.py](tests/wamr-test-suites/wasi-test-script/pipe.py)
- [tests/wamr-test-suites/wasi-test-script/run_wasi_tests.sh](tests/wamr-test-suites/wasi-test-script/run_wasi_tests.sh)

</details>



## Purpose and Scope
This page details the Socket API (`lib-socket`) extension in WAMR (WebAssembly Micro Runtime). It covers the WASI socket extension interface, the underlying operating system socket abstractions (`os_socket`), domain name resolution (`getaddrinfo`), socket options management, and the companion sample applications and test suites.

---

## 1. Architecture and Component Overview
The `lib-socket` subsystem allows WebAssembly applications compiled with WASI to perform network operations (TCP, UDP, DNS resolution, multicast, and socket configuration) securely. It bridges standard POSIX-like socket calls made inside Wasm modules to the host runtime environment through WASI socket extensions (`wasi_socket_ext.h` and `wasi_socket_ext.c`).

```mermaid
graph TD
  subgraph "Wasm Application Space"
    A["tcp_client.c"] -->|Calls| B["wasi_socket_ext.h"]
    C["tcp_server.c"] -->|Calls| B
    D["addr_resolve.c"] -->|Calls| B
  end
  subgraph "lib-socket Library"
    B --> E["wasi_socket_ext.c"]
    E --> F["lib_socket_wasi.cmake"]
  end
  subgraph "Runtime & Host"
    E --> G["iwasm Runtime"]
    G --> H["Host OS Kernel"]
  end
```
*Sources: [samples/socket-api/wasm-src/tcp_server.c:1-20](), [samples/socket-api/wasm-src/tcp_client.c:1-17](), [samples/socket-api/wasm-src/CMakeLists.txt:13-36]()*

---

## 2. WASI Socket Extensions and API Surface
The socket extension library provides standard POSIX socket APIs inside Wasm modules by linking against `socket_wasi_ext` defined in `lib_socket_wasi.cmake`. 

Key operations supported include:
* **Socket Creation**: `socket(int domain, int type, int protocol)` [samples/socket-api/wasm-src/tcp_client.c:58-62]()
* **Connection Management**: `connect()`, `bind()`, `listen()`, `accept()` [samples/socket-api/wasm-src/tcp_server.c:93-109]()
* **Data Transmission**: `send()`, `recv()`, `sendto()`, `recvfrom()`, `sendmsg()`, `recvmsg()` [samples/socket-api/wasm-src/send_recv.c:103-108](), [samples/socket-api/wasm-src/udp_server.c:77-98]()
* **Socket Options**: `setsockopt()` and `getsockopt()` for configuring timeouts (`SO_RCVTIMEO`, `SO_SNDTIMEO`), buffer sizes (`SO_SNDBUF`, `SO_RCVBUF`), keepalives (`SO_KEEPALIVE`), and reuse flags (`SO_REUSEADDR`) [samples/socket-api/wasm-src/socket_opts.c:91-204]()
* **Address Resolution**: `getaddrinfo()` and `freeaddrinfo()` for DNS lookups [core/iwasm/libraries/lib-socket/test/nslookup.c:23-51]()

```mermaid
sequenceDiagram
  participant WasmApp as "tcp_client.c"
  participant WASIExt as "wasi_socket_ext.c"
  participant Runtime as "iwasm"
  participant HostOS as "Host OS"

  WasmApp->>WASIExt: socket(AF_INET, SOCK_STREAM, 0)
  WASIExt->>Runtime: WASI socket request
  Runtime->>HostOS: socket() syscall
  HostOS-->>Runtime: socket descriptor (fd)
  Runtime-->>WASIExt: translated descriptor
  WASIExt-->>WasmApp: return fd

  WasmApp->>WASIExt: connect(fd, &server_address, len)
  WASIExt->>Runtime: WASI connect request
  Runtime->>HostOS: connect() syscall
  HostOS-->>Runtime: 0 on success
  Runtime-->>WASIExt: 0
  WASIExt-->>WasmApp: 0
```
*Sources: [samples/socket-api/wasm-src/tcp_client.c:57-69](), [core/iwasm/libraries/lib-socket/test/nslookup.c:20-52]()

---

## 3. Samples and Example Workloads
The `samples/socket-api` directory provides comprehensive multi-language and multi-threaded examples demonstrating TCP, UDP, multicast, timeouts, and DNS resolution [samples/socket-api/README.md:1-220]().

### Sample Applications List
| Sample Source File | Description | Key Functions |
| :--- | :--- | :--- |
| `tcp_server.c` / `tcp_client.c` | TCP echo/greeting server and multi-threaded connection handling | `socket()`, `bind()`, `listen()`, `accept()`, `connect()`, `recv()` [samples/socket-api/wasm-src/tcp_server.c:64-152](), [samples/socket-api/wasm-src/tcp_client.c:36-106]() |
| `udp_server.c` / `udp_client.c` | Datagram packet send and receive | `recvfrom()`, `sendto()` [samples/socket-api/wasm-src/udp_server.c:39-122]() |
| `send_recv.c` | Multi-threaded client-server running within a single Wasm instance using `pthread` | `pthread_create()`, `sendmsg()`, `recvmsg()` [samples/socket-api/wasm-src/send_recv.c:25-178]() |
| `socket_opts.c` | Getsockopt/setsockopt verification for timeouts and buffer sizes | `setsockopt()`, `getsockopt()` [samples/socket-api/wasm-src/socket_opts.c:38-204]() |
| `addr_resolve.c` | Domain name lookup | `getaddrinfo()` [samples/socket-api/README.md:171-182]() |

### Building and Running Samples
To build the socket samples using CMake and the WASI SDK:
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build
```
[samples/socket-api/README.md:15-20]()

To run the TCP server inside `iwasm` with restricted address pools:
```bash
cd build
./iwasm --addr-pool=0.0.0.0/15 tcp_server.wasm
```
[samples/socket-api/README.md:47-49]()

*Sources: [samples/socket-api/CMakeLists.txt:1-175](), [samples/socket-api/README.md:1-220](), [samples/socket-api/wasm-src/CMakeLists.txt:1-64]()*

---

## 4. Testing Infrastructure
Socket functionality is verified via automated integration tests and unit test suites:
* **CTest Integration**: Defined in `samples/socket-api/CMakeLists.txt`, running tests like `socket_api_send_recv`, `socket_api_socket_opts`, `socket_api_tcp`, and `socket_api_udp` [samples/socket-api/CMakeLists.txt:152-175]().
* **WASI Test Suite Runner**: `tests/wamr-test-suites/wasi-test-script/run_wasi_tests.sh` executes socket tests against `iwasm` compiled with `--allow-resolve` and `--addr-pool` restrictions [tests/wamr-test-suites/wasi-test-script/run_wasi_tests.sh:30-43]().
* **Unit Tests**: Found in `core/iwasm/libraries/lib-socket/test/`, including `nslookup.c` for asynchronous/threaded DNS resolution and `tcp_udp.c` for socket primitives [core/iwasm/libraries/lib-socket/test/nslookup.c:20-78](), [core/iwasm/libraries/lib-socket/test/build.sh:8-25]().

*Sources: [tests/wamr-test-suites/wasi-test-script/run_wasi_tests.sh:30-120](), [core/iwasm/libraries/lib-socket/test/nslookup.c:1-78](), [core/iwasm/libraries/lib-socket/test/build.sh:1-25]()*

---

# Page: wasi-nn Machine Learning Backends

# wasi-nn Machine Learning Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [core/iwasm/libraries/wasi-nn/README.md](core/iwasm/libraries/wasi-nn/README.md)
- [core/iwasm/libraries/wasi-nn/cmake/Findcjson.cmake](core/iwasm/libraries/wasi-nn/cmake/Findcjson.cmake)
- [core/iwasm/libraries/wasi-nn/cmake/Findllamacpp.cmake](core/iwasm/libraries/wasi-nn/cmake/Findllamacpp.cmake)
- [core/iwasm/libraries/wasi-nn/cmake/Findtensorflow_lite.cmake](core/iwasm/libraries/wasi-nn/cmake/Findtensorflow_lite.cmake)
- [core/iwasm/libraries/wasi-nn/cmake/add_telemetry.patch](core/iwasm/libraries/wasi-nn/cmake/add_telemetry.patch)
- [core/iwasm/libraries/wasi-nn/cmake/wasi_nn.cmake](core/iwasm/libraries/wasi-nn/cmake/wasi_nn.cmake)
- [core/iwasm/libraries/wasi-nn/include/wasi_nn.h](core/iwasm/libraries/wasi-nn/include/wasi_nn.h)
- [core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h](core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h)
- [core/iwasm/libraries/wasi-nn/src/utils/logger.h](core/iwasm/libraries/wasi-nn/src/utils/logger.h)
- [core/iwasm/libraries/wasi-nn/src/utils/wasi_nn_app_native.c](core/iwasm/libraries/wasi-nn/src/utils/wasi_nn_app_native.c)
- [core/iwasm/libraries/wasi-nn/src/utils/wasi_nn_app_native.h](core/iwasm/libraries/wasi-nn/src/utils/wasi_nn_app_native.h)
- [core/iwasm/libraries/wasi-nn/src/wasi_nn.c](core/iwasm/libraries/wasi-nn/src/wasi_nn.c)
- [core/iwasm/libraries/wasi-nn/src/wasi_nn_backend.h](core/iwasm/libraries/wasi-nn/src/wasi_nn_backend.h)
- [core/iwasm/libraries/wasi-nn/src/wasi_nn_llamacpp.c](core/iwasm/libraries/wasi-nn/src/wasi_nn_llamacpp.c)
- [core/iwasm/libraries/wasi-nn/src/wasi_nn_openvino.c](core/iwasm/libraries/wasi-nn/src/wasi_nn_openvino.c)
- [core/iwasm/libraries/wasi-nn/src/wasi_nn_private.h](core/iwasm/libraries/wasi-nn/src/wasi_nn_private.h)
- [core/iwasm/libraries/wasi-nn/src/wasi_nn_tensorflowlite.cpp](core/iwasm/libraries/wasi-nn/src/wasi_nn_tensorflowlite.cpp)
- [core/iwasm/libraries/wasi-nn/test/Dockerfile.compile](core/iwasm/libraries/wasi-nn/test/Dockerfile.compile)
- [core/iwasm/libraries/wasi-nn/test/Dockerfile.cpu](core/iwasm/libraries/wasi-nn/test/Dockerfile.cpu)
- [core/iwasm/libraries/wasi-nn/test/Dockerfile.nvidia-gpu](core/iwasm/libraries/wasi-nn/test/Dockerfile.nvidia-gpu)
- [core/iwasm/libraries/wasi-nn/test/Dockerfile.tpu](core/iwasm/libraries/wasi-nn/test/Dockerfile.tpu)
- [core/iwasm/libraries/wasi-nn/test/Dockerfile.vx-delegate](core/iwasm/libraries/wasi-nn/test/Dockerfile.vx-delegate)
- [core/iwasm/libraries/wasi-nn/test/Dockerfile.wasi-nn-smoke](core/iwasm/libraries/wasi-nn/test/Dockerfile.wasi-nn-smoke)
- [core/iwasm/libraries/wasi-nn/test/build.sh](core/iwasm/libraries/wasi-nn/test/build.sh)
- [core/iwasm/libraries/wasi-nn/test/requirements.txt](core/iwasm/libraries/wasi-nn/test/requirements.txt)
- [core/iwasm/libraries/wasi-nn/test/run_smoke_test.py](core/iwasm/libraries/wasi-nn/test/run_smoke_test.py)
- [core/iwasm/libraries/wasi-nn/test/test_tensorflow.c](core/iwasm/libraries/wasi-nn/test/test_tensorflow.c)
- [core/iwasm/libraries/wasi-nn/test/utils.c](core/iwasm/libraries/wasi-nn/test/utils.c)
- [core/iwasm/libraries/wasi-nn/test/utils.h](core/iwasm/libraries/wasi-nn/test/utils.h)
- [wamr-wasi-extensions/build_libs.sh](wamr-wasi-extensions/build_libs.sh)
- [wamr-wasi-extensions/build_samples.sh](wamr-wasi-extensions/build_samples.sh)
- [wamr-wasi-extensions/samples/nn-cli/CMakeLists.txt](wamr-wasi-extensions/samples/nn-cli/CMakeLists.txt)
- [wamr-wasi-extensions/samples/nn-cli/fileio.c](wamr-wasi-extensions/samples/nn-cli/fileio.c)
- [wamr-wasi-extensions/samples/nn-cli/fileio.h](wamr-wasi-extensions/samples/nn-cli/fileio.h)
- [wamr-wasi-extensions/samples/nn-cli/main.c](wamr-wasi-extensions/samples/nn-cli/main.c)
- [wamr-wasi-extensions/samples/nn-cli/map.c](wamr-wasi-extensions/samples/nn-cli/map.c)
- [wamr-wasi-extensions/samples/nn-cli/map.h](wamr-wasi-extensions/samples/nn-cli/map.h)
- [wamr-wasi-extensions/test.sh](wamr-wasi-extensions/test.sh)

</details>



## Purpose and Scope
The `wasi-nn` library in WebAssembly Micro Runtime (WAMR) implements the WASI-NN (WebAssembly System Interface - Neural Network) standard specification. It enables sandboxed WebAssembly applications to execute machine learning inference workloads by delegating computation to native hardware-accelerated backends such as OpenVINO, TensorFlow Lite, Llama.cpp (GGML), and ONNX Runtime. This page details the core architecture, backend abstractions, type definitions, compilation flags, and testing infrastructure.

Sources: `core/iwasm/libraries/wasi-nn/README.md:1-30`, `core/iwasm/libraries/wasi-nn/src/wasi_nn.c:1-50`

---

## 1. Core Architecture and API Dispatch Layer

The core `wasi-nn` implementation manages instance-specific execution contexts and dynamically loads backend shared libraries using POSIX dynamic linking (`dlopen`/`dlsym`). 

### Context Management and Initialization
WAMR tracks per-instance state using context keys created via `wasm_runtime_create_context_key()` [core/iwasm/libraries/wasi-nn/src/wasi_nn.c:90-108](). When a Wasm module instance invokes a WASI-NN import, the runtime fetches or lazily initializes a `WASINNContext` structure bound to that instance [core/iwasm/libraries/wasi-nn/src/wasi_nn.c:132-154]().

The `WASINNContext` struct maintains concurrency locks, execution busy flags, and backend-specific runtime handles [core/iwasm/libraries/wasi-nn/src/wasi_nn_private.h:14-20]():
```c
typedef struct {
    korp_mutex lock;
    bool busy;
    bool is_backend_ctx_initialized;
    graph_encoding backend;
    void *backend_ctx;
} WASINNContext;
```

### Backend Function Dispatch Table
Backends expose a standardized vtable structure (`api_function`) containing function pointers for model loading, execution context creation, input setting, inference computation, and output extraction [core/iwasm/libraries/wasi-nn/src/wasi_nn_private.h:39-49](). A global lookup table maps graph encodings to loaded backend libraries [core/iwasm/libraries/wasi-nn/src/wasi_nn.c:47-50]():

```c
struct backends_api_functions {
    void *backend_handle;
    api_function functions;
} lookup[autodetect + 1] = { 0 };
```

### Diagram: WASI-NN Core Dispatch Architecture
```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["WasmModuleInstance" style="stroke:black"] -->|Calls Import| B["wasm_runtime_get_wasi_nn_ctx" style="stroke:black"]
    B -->|Fetches Context| C["WASINNContext" style="stroke:black"]
    C -->|Dispatches via Macro| D["call_wasi_nn_func" style="stroke:black"]
    D -->|Indexes Table| E["struct backends_api_functions lookup[]" style="stroke:black"]
    E -->|Invokes vtable| F["api_function functions" style="stroke:black"]
    F -->|Executes Backend| G["Backend Shared Library (.so/.dylib)" style="stroke:black"]
    end
```
Sources: `core/iwasm/libraries/wasi-nn/src/wasi_nn.c:47-154`, `core/iwasm/libraries/wasi-nn/src/wasi_nn_private.h:14-49`

---

## 2. API Specifications and Type System

WAMR supports two generations of the WASI-NN ABI, controlled by the compilation flag `WASM_ENABLE_WASI_EPHEMERAL_NN` [core/iwasm/libraries/wasi-nn/README.md:24-35]:
1. **Legacy ABI (`wasi_nn`)**: Uses import module name `wasi_nn` and a restricted tensor type enumeration (`fp16`, `fp32`, `up8`, `ip32`) [core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h:85-92, core/iwasm/libraries/wasi-nn/include/wasi_nn.h:22-24]().
2. **Ephemeral ABI (`wasi_ephemeral_nn`)**: Uses import module name `wasi_ephemeral_nn` and an expanded tensor type set (`fp16`, `fp32`, `fp64`, `u8`, `i32`, `i64`) [core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h:73-84, core/iwasm/libraries/wasi-nn/include/wasi_nn.h:18-20]().

### Core Data Structures
- **`tensor_dimensions`**: Describes tensor rank and shape via a buffer of dimension sizes [core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h:68-71]().
- **`tensor`**: Combines dimensions, element type (`uint8_t`), and raw buffer payload (`tensor_data`) [core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h:111-126]().
- **`graph_encoding`**: Enumerates supported backend formats (`openvino`, `onnx`, `tensorflow`, `pytorch`, `tensorflowlite`, `ggml`, `autodetect`) [core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h:156-165]().
- **`execution_target`**: Specifies target hardware (`cpu`, `gpu`, `tpu`) [core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h:167-172]().

Sources: `core/iwasm/libraries/wasi-nn/include/wasi_nn.h:1-121`, `core/iwasm/libraries/wasi-nn/include/wasi_nn_types.h:1-180`

---

## 3. Backend Implementations

Backends are compiled as separate shared libraries (`libwasi_nn_openvino.so`, `libwasi_nn_tflite.so`, `libwasi_nn_llamacpp.so`) and loaded dynamically [core/iwasm/libraries/wasi-nn/src/wasi_nn.c:28-36].

### OpenVINO Backend
Implemented in `core/iwasm/libraries/wasi-nn/src/wasi_nn_openvino.c`, the OpenVINO backend interfaces with the OpenVINO C API (`openvino/c/openvino.h`) [core/iwasm/libraries/wasi-nn/src/wasi_nn_openvino.c:10](). 
- **`OpenVINOContext`**: Manages the OpenVINO core instance, loaded graphs (`OpenVINOGraph`), and execution contexts (`OpenVINOExecutionContext`) [core/iwasm/libraries/wasi-nn/src/wasi_nn_openvino.c:36-51]().
- **Workflow**: Creates an OpenVINO runtime core, compiles models from intermediate representation (IR) XML/bin files, allocates inference requests (`ov_infer_request_t`), sets input tensors, and executes inference [core/iwasm/libraries/wasi-nn/src/wasi_nn_openvino.c:16-30]().

### TensorFlow Lite Backend
Implemented in `core/iwasm/libraries/wasi-nn/src/wasi_nn_tensorflowlite.cpp`, the TFLite backend utilizes the TensorFlow Lite C++ API and FlatBuffers [core/iwasm/libraries/wasi-nn/src/wasi_nn_tensorflowlite.cpp:12-16]().
- **`TFLiteContext`**: Maintains arrays of loaded models (`Model`) and interpreters (`Interpreter`), guarded by a mutex `g_lock`, along with optional GPU/TPU hardware delegates (`TfLiteDelegate`) [core/iwasm/libraries/wasi-nn/src/wasi_nn_tensorflowlite.cpp:32-49]().
- **Workflow**: Builds flatbuffer models from memory builders (`tflite::FlatBufferModel::BuildFromBuffer`), resolves builtin operators (`tflite::ops::builtin::BuiltinOpResolver`), and instantiates interpreters [core/iwasm/libraries/wasi-nn/src/wasi_nn_tensorflowlite.cpp:113-210]().

### Llama.cpp (GGML) Backend
Implemented in `core/iwasm/libraries/wasi-nn/src/wasi_nn_llamacpp.c`, this backend supports Large Language Models using GGML structures (`llama.h`, `ggml.h`) [core/iwasm/libraries/wasi-nn/src/wasi_nn_llamacpp.c:10-11]().
- **`wasi_nn_llama_config`**: Parses JSON-based configuration parameters for context size, token prediction limits, GPU offloading layers (`n_gpu_layers`), and sampling heuristics (temperature, top-P) [core/iwasm/libraries/wasi-nn/src/wasi_nn_llamacpp.c:27-64]().
- **`LlamaContext`**: Encapsulates `llama_context`, `llama_model`, prompt buffers, and active configuration settings [core/iwasm/libraries/wasi-nn/src/wasi_nn_llamacpp.c:66-74]().

### Diagram: Backend vtable and Implementation Mapping
```mermaid
graph TD
    subcode ["Code Entity Space"]
    A["api_function (wasi_nn_private.h)" style="stroke:black"] -->|Resolved via dlsym| B["OpenVINO Backend (wasi_nn_openvino.c)" style="stroke:black"]
    A -->|Resolved via dlsym| C["TFLite Backend (wasi_nn_tensorflowlite.cpp)" style="stroke:black"]
    A -->|Resolved via dlsym| D["Llama.cpp Backend (wasi_nn_llamacpp.c)" style="stroke:black"]
    B -->|Calls| E["ov_core_t & ov_infer_request_t" style="stroke:black"]
    C -->|Calls| F["tflite::Interpreter & FlatBufferModel" style="stroke:black"]
    D -->|Calls| G["llama_context & llama_model" style="stroke:black"]
    end
```
Sources: `core/iwasm/libraries/wasi-nn/src/wasi_nn_private.h:39-49`, `core/iwasm/libraries/wasi-nn/src/wasi_nn_openvino.c:36-51`, `core/iwasm/libraries/wasi-nn/src/wasi_nn_tensorflowlite.cpp:32-49`, `core/iwasm/libraries/wasi-nn/src/wasi_nn_llamacpp.c:27-74`

---

## 4. Build Configuration and CMake Integration

To build WAMR with WASI-NN support, specific CMake flags must be passed during configuration [core/iwasm/libraries/wasi-nn/README.md:7-17]:
- `WAMR_BUILD_WASI_NN=1`: Enables core WASI-NN support [core/iwasm/libraries/wasi-nn/README.md:24].
- `WAMR_BUILD_WASI_EPHEMERAL_NN=1`: Enables the modern ephemeral ABI [core/iwasm/libraries/wasi-nn/README.md:25].
- `WAMR_BUILD_WASI_NN_TFLITE=1`: Builds the TensorFlow Lite backend [core/iwasm/libraries/wasi-nn/README.md:26].
- `WAMR_BUILD_WASI_NN_OPENVINO=1`: Builds the OpenVINO backend [core/iwasm/libraries/wasi-nn/README.md:27].
- `WAMR_BUILD_WASI_NN_LLAMACPP=1`: Builds the Llama.cpp backend [core/iwasm/libraries/wasi-nn/README.md:28].
- `WAMR_BUILD_WASI_NN_ONNX=1`: Builds the ONNX Runtime backend [core/iwasm/libraries/wasi-nn/README.md:29].

> [!CAUTION]
> Enabling `WAMR_BUILD_WASI_NN` forces `iwasm` to link against a shared WAMR library rather than a static binary. Built backend shared libraries must be accessible in `LD_LIBRARY_PATH` at runtime [core/iwasm/libraries/wasi-nn/README.md:19-21].

Sources: `core/iwasm/libraries/wasi-nn/README.md:1-30`

---

## 5. Testing Infrastructure and Docker Images

WAMR provides robust test suites and containerized environments to validate WASI-NN backends across various hardware targets [core/iwasm/libraries/wasi-nn/README.md:55-150].

### Test Artifacts and Scripts
- **`build.sh`**: Compiles test Wasm applications (`test_tensorflow.wasm`, `test_tensorflow_quantized.wasm`) using `wasi-sdk` and generates reference model inputs via Python scripts [core/iwasm/libraries/wasi-nn/test/build.sh:1-54]().
- **`run_smoke_test.py`**: Executes end-to-end smoke tests comparing WAMR outputs against reference runtimes (such as WasmEdge) for classification, object detection, and LLM inference tasks [core/iwasm/libraries/wasi-nn/test/run_smoke_test.py:1-160]().

### Execution Target Docker Environments
Dockerfiles are provided for multiple execution targets under `core/iwasm/libraries/wasi-nn/test/`:
- `Dockerfile.cpu`: Standard CPU execution environment.
- `Dockerfile.nvidia-gpu`: NVIDIA GPU environment utilizing CUDA/TensorRT delegates.
- `Dockerfile.vx-delegate`: NPU simulation via OpenVX.
- `Dockerfile.tpu`: Google Coral TPU USB accelerator environment.
- `Dockerfile.wasi-nn-smoke`: Comprehensive smoke test container compiling OpenVINO, TFLite, and Llama.cpp models [core/iwasm/libraries/wasi-nn/test/Dockerfile.wasi-nn-smoke:1-123]().

Sources: `core/iwasm/libraries/wasi-nn/README.md:55-194`, `core/iwasm/libraries/wasi-nn/test/build.sh:1-55`, `core/iwasm/libraries/wasi-nn/test/run_smoke_test.py:1-160`, `core/iwasm/libraries/wasi-nn/test/Dockerfile.wasi-nn-smoke:1-124`

---

# Page: Debug Engine and lib-rats

# Debug Engine and lib-rats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/debug/elf_parser.h](core/iwasm/aot/debug/elf_parser.h)
- [core/iwasm/libraries/debug-engine/debug_engine.c](core/iwasm/libraries/debug-engine/debug_engine.c)
- [core/iwasm/libraries/debug-engine/debug_engine.h](core/iwasm/libraries/debug-engine/debug_engine.h)
- [core/iwasm/libraries/debug-engine/gdbserver.c](core/iwasm/libraries/debug-engine/gdbserver.c)
- [core/iwasm/libraries/debug-engine/gdbserver.h](core/iwasm/libraries/debug-engine/gdbserver.h)
- [core/iwasm/libraries/debug-engine/handler.c](core/iwasm/libraries/debug-engine/handler.c)
- [core/iwasm/libraries/debug-engine/handler.h](core/iwasm/libraries/debug-engine/handler.h)
- [core/iwasm/libraries/debug-engine/packets.c](core/iwasm/libraries/debug-engine/packets.c)
- [core/iwasm/libraries/debug-engine/packets.h](core/iwasm/libraries/debug-engine/packets.h)
- [core/iwasm/libraries/lib-rats/lib_rats_common.h](core/iwasm/libraries/lib-rats/lib_rats_common.h)
- [core/iwasm/libraries/lib-rats/lib_rats_wrapper.c](core/iwasm/libraries/lib-rats/lib_rats_wrapper.c)
- [core/iwasm/libraries/lib-rats/lib_rats_wrapper.h](core/iwasm/libraries/lib-rats/lib_rats_wrapper.h)
- [doc/source_debugging.md](doc/source_debugging.md)
- [samples/sgx-ra/CMakeLists.txt](samples/sgx-ra/CMakeLists.txt)
- [samples/sgx-ra/README.md](samples/sgx-ra/README.md)
- [samples/sgx-ra/wasm-app/main.c](samples/sgx-ra/wasm-app/main.c)

</details>



## Purpose and Scope
This page details the implementation of WAMR's Debug Engine—which provides source-level debugging via a built-in GDB/LLDB Remote Serial Protocol (RSP) server—and `lib-rats`, the extension library supporting Intel SGX remote attestation via `librats`.

---

## 1. WAMR Debug Engine Architecture & GDB Server Protocol

The WAMR Debug Engine coordinates debugging sessions for WebAssembly interpreter and AOT instances. It runs a background control thread that hosts a GDB-compatible server over TCP sockets, translating incoming Remote Serial Protocol (RSP) packets into runtime inspection, breakpoint control, and execution state alterations.

### Key Data Structures
* `WASMDebugEngine`: Global singleton managing debug instances and network ports [core/iwasm/libraries/debug-engine/debug_engine.c:16-23]().
* `WASMDebugControlThread`: Represents the worker thread listening for debugger connections [core/iwasm/libraries/debug-engine/debug_engine.h:22-31]().
* `WASMGDBServer`: Manages socket file descriptors, packet receive contexts, and acknowledgement modes [core/iwasm/libraries/debug-engine/gdbserver.h:44-51]().

### Packet Dispatching
Incoming RSP packets are parsed byte-by-byte (`on_rsp_byte_arrive`) and dispatched via `packet_handler_table` in `gdbserver.c`:

```mermaid
graph TD
    Client[""LLDB/GDB Client""] -->|RSP Packet over TCP| Socket[""WASMGDBServer socket_fd""]
    Socket -->|Byte stream| Parser[""on_rsp_byte_arrive core/iwasm/libraries/debug-engine/gdbserver.c""]
    Parser -->|Complete Packet| Proc[""process_packet core/iwasm/libraries/debug-engine/gdbserver.c""]
    Proc -->|Dispatch by Request Char| Table[""packet_handler_table core/iwasm/libraries/debug-engine/gdbserver.c""]
    Table -->|'q' / 'Q'| GenQuery[""handle_general_query core/iwasm/libraries/debug-engine/handler.c""]
    Table -->|'m' / 'M'| MemQuery[""handle_get_read_memory core/iwasm/libraries/debug-engine/handler.c""]
    Table -->|'p'| RegQuery[""handle_get_register core/iwasm/libraries/debug-engine/handler.c""]
    Table -->|'c'| ContReq[""handle_continue_request core/iwasm/libraries/debug-engine/handler.c""]
```
*Sources: [core/iwasm/libraries/debug-engine/gdbserver.c:21-38](), [core/iwasm/libraries/debug-engine/gdbserver.c:218-252](), [core/iwasm/libraries/debug-engine/handler.c:68-93]()*.

---

## 2. Execution Control and Inspection APIs

When the debugger halts execution (via breakpoint, watchpoint, or signal), the debug instance stores the stopped thread context (`stopped_thread`) and notifies the control thread.

### Local and Global Inspection
LLDB queries local variables and global variables via custom packet handlers that invoke runtime reflection APIs:
* `process_wasm_local`: Reads frame-local Wasm variables [core/iwasm/libraries/debug-engine/handler.c:132-152]().
* `process_wasm_global`: Accesses module-level global variables [core/iwasm/libraries/debug-engine/handler.c:155-176]().

```mermaid
graph TD
    Sub[""process_wasm_local core/iwasm/libraries/debug-engine/handler.c""] -->|Extracts frame & local index| GetLocal[""wasm_debug_instance_get_local core/iwasm/libraries/debug-engine/debug_engine.c""]
    GetLocal -->|Reads Wasm stack/frame| Interp[""wasm_interp.c runtime state""]
    Interp -->|Returns raw bytes| GetLocal
    GetLocal -->|Hex encode buffer| Mem2Hex[""mem2hex utils.c""]
    Mem2Hex -->|Write RSP packet| Send[""write_packet packets.c""]
```
*Sources: [core/iwasm/libraries/debug-engine/handler.c:132-152](), [core/iwasm/libraries/debug-engine/debug_engine.c:1-254]()*.

---

## 3. SGX Remote Attestation (`lib-rats`)

The `lib-rats` library provides an API wrapper allowing WebAssembly applications running inside Intel SGX enclaves to generate, parse, and verify remote attestation evidence via the underlying `librats` framework.

### Native Exported Functions
The library registers several functions into WAMR's native symbol table (`native_symbols_lib_rats`):
* `librats_collect`: Collects attestation evidence, incorporating a SHA-256 hash of the Wasm module and optional user buffers [core/iwasm/libraries/lib-rats/lib_rats_wrapper.c:19-54]().
* `librats_verify`: Verifies evidence JSON against a target hash [core/iwasm/libraries/lib-rats/lib_rats_wrapper.c:56-62]().
* `librats_parse_evidence`: Unpacks SGX quote structures (MRENCLAVE, MRSIGNER, Product ID, Security Version) [core/iwasm/libraries/lib-rats/lib_rats_wrapper.c:64-97]().
* `librats_dispose_evidence_json`: Frees memory allocated for evidence JSON strings [core/iwasm/libraries/lib-rats/lib_rats_wrapper.c:99-106]().

### Evidence Collection Flow

```mermaid
graph TD
    App[""Wasm Application main.c""] -->|Calls API| Wrapper[""librats_collect_wrapper core/iwasm/libraries/lib-rats/lib_rats_wrapper.c""]
    Wrapper -->|Get Module Hash| Runtime[""wasm_runtime_get_module_hash wasm_runtime.c""]
    Wrapper -->|Compute SHA-256 digest| SHA[""SHA256_Update openssl/sha.h""]
    SHA -->|Final Hash| Rats[""librats_collect_evidence_to_json librats/api.h""]
    Rats -->|JSON Evidence String| Alloc[""module_malloc iwasm runtime""]
    Alloc -->|Returns string offset| App
```
*Sources: [core/iwasm/libraries/lib-rats/lib_rats_wrapper.c:19-54](), [samples/sgx-ra/wasm-app/main.c:58-131]()*.

---

# Page: Platform Abstraction Layer

# Platform Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/lib-socket/test/manifest.json](core/iwasm/libraries/lib-socket/test/manifest.json)
- [core/shared/platform/common/memory/mremap.c](core/shared/platform/common/memory/mremap.c)
- [core/shared/platform/common/posix/platform_api_posix.cmake](core/shared/platform/common/posix/platform_api_posix.cmake)
- [core/shared/platform/common/posix/posix_blocking_op.c](core/shared/platform/common/posix/posix_blocking_op.c)
- [core/shared/platform/common/posix/posix_clock.c](core/shared/platform/common/posix/posix_clock.c)
- [core/shared/platform/common/posix/posix_file.c](core/shared/platform/common/posix/posix_file.c)
- [core/shared/platform/esp-idf/espidf_file.c](core/shared/platform/esp-idf/espidf_file.c)
- [core/shared/platform/include/platform_common.h](core/shared/platform/include/platform_common.h)
- [core/shared/platform/linux-sgx/shared_platform.cmake](core/shared/platform/linux-sgx/shared_platform.cmake)
- [core/shared/platform/rt-thread/rtt_file.c](core/shared/platform/rt-thread/rtt_file.c)
- [core/shared/platform/windows/win_clock.c](core/shared/platform/windows/win_clock.c)
- [core/shared/platform/windows/win_file.c](core/shared/platform/windows/win_file.c)
- [core/shared/platform/windows/win_util.c](core/shared/platform/windows/win_util.c)
- [core/shared/platform/windows/win_util.h](core/shared/platform/windows/win_util.h)
- [product-mini/platforms/windows/wasi_filtered_tests.json](product-mini/platforms/windows/wasi_filtered_tests.json)

</details>



The **Platform Abstraction Layer (PAL)** serves as the portability boundary of the WebAssembly Micro Runtime (WAMR). It decouples core runtime logic (`vmcore`) and libraries from target operating systems, real-time operating systems (RTOS), bare-metal hardware, and specialized secure environments (such as Intel SGX). By defining uniform interfaces for threading, memory management, file systems, clocks, and synchronization, the PAL allows WAMR to run seamlessly across POSIX-compliant systems, Windows, microcontrollers, and enclaves.

For detailed architecture and reference, refer to the child pages covering specific platform implementations, embedded RTOS ports, SGX enclaves, and shared utilities.

---

## 6.1. Platform API Surface and POSIX Implementation

The PAL splits its contracts into distinct abstraction headers: core engine requirements (`platform_api_vmcore`) and extended system service APIs (`platform_api_extension`) required by WASI and built-in libraries [core/shared/platform/include/platform_common.h:13-14](), [core/shared/platform/windows/win_file.c:6](). 

On POSIX-compliant environments (Linux, macOS, BSD), system calls and standard runtime requirements are mapped directly using POSIX primitives (`posix_file.c`, `posix_clock.c`). Similarly, Windows and ESP-IDF provide native translations to bridge WASI system calls and threading primitives to platform-specific APIs (`win_file.c`, `win_clock.c`, `espidf_file.c`).

```mermaid
graph TD
    subcode[Code Entity Space]
    A["platform_common.h"] -->|Defines API Contract| B["platform_internal.h"]
    B --> C["posix_file.c"]
    B --> D["win_file.c"]
    B --> E["espidf_file.c"]
    C -->|Maps to| F["fstat() / fstatat()"]
    D -->|Maps to| G["GetFileInformationByHandleEx()"]
    E -->|Maps to| H["ESP-IDF VFS"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 6.1: File and system API mapping across platform backends.*

For deep technical details, implementation specifics, and platform call signatures, see [Platform API Surface and POSIX Implementation](#6.1).

**Sources:**
- `core/shared/platform/include/platform_common.h:1-210`
- `core/shared/platform/windows/win_file.c:1-50`
- `core/shared/platform/common/posix/posix_file.c:1-45`
- `core/shared/platform/windows/win_clock.c:1-55`

---

## 6.2. RTOS and Embedded Platforms

Resource-constrained environments and microcontrollers require minimal footprint and lightweight threading models. WAMR provides native ports for several popular RTOS and embedded platforms, including Zephyr, NuttX, ESP-IDF, RIOT, RT-Thread, AliOS Things, and VxWorks.

These ports adapt the PAL synchronization primitives (mutexes, semaphores, condition variables) and dynamic memory allocation routines to match the scheduling and memory constraints of the underlying kernel.

```mermaid
graph TD
    subcode2[Embedded Runtime Space]
    A["Platform Abstraction Layer"] --> B["Zephyr Port"]
    A --> C["NuttX Port"]
    A --> D["ESP-IDF Port"]
    A --> E["RT-Thread Port"]
    B -->|Uses| F["k_mutex / k_sem"]
    C -->|Uses| G["pthread / sem_t"]
    D -->|Uses| H["FreeRTOS Primitives"]
    E -->|Uses| I["rt_mutex / rt_sem"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 6.2: Integration hierarchy for RTOS and embedded target platforms.*

For configuration flags, board-specific integration guides, and build scripts, see [RTOS and Embedded Platforms](#6.2).

**Sources:**
- `core/shared/platform/rt-thread/rtt_file.c:1-40`
- `core/shared/platform/esp-idf/espidf_file.c:1-35`

---

## 6.3. Intel SGX Platform

To support secure multi-tenancy and trusted execution environments (TEE), WAMR provides a specialized port for Intel Software Guard Extensions (SGX). This environment separates untrusted host code from the trusted enclave runtime via Enclave Definition Language (EDL) interfaces (`linux-sgx`).

The SGX platform adaptation layer implements protected file I/O, socket operations, thread management, and remote attestation libraries within the memory-encrypted enclave boundary.

For architecture specifics, EDL configurations, and enclave application samples, see [Intel SGX Platform](#6.3).

**Sources:**
- `core/shared/platform/linux-sgx/shared_platform.cmake:1-46`

---

## 6.4. Shared Utilities (`bh_*`)

The `bh_*` (Blinkenlights / ByteCode Heater utility) namespace supplies fundamental data structures and common helper functions used across the entire WAMR codebase. These utilities operate independently of any specific host operating system or hardware architecture.

Key modules include:
- **Logging & Diagnostics**: `bh_log` for formatted runtime logging (`platform_common.h`) [core/shared/platform/include/platform_common.h:59-67]().
- **Collections**: Dynamic vectors (`bh_vector`), hash maps (`bh_hashmap`), and queues (`bh_queue`).
- **Concurrency & Memory**: Atomic operations (`bh_atomic`) and memory allocation wrappers (`BH_MALLOC`, `BH_FREE`) [core/shared/platform/include/platform_common.h:28-57]().
- **Timing**: Cross-platform timer abstractions.

For API definitions, container usage examples, and utility functions, see [Shared Utilities (bh_*)](#6.4).

**Sources:**
- `core/shared/platform/include/platform_common.h:1-210`

---

# Page: Platform API Surface and POSIX Implementation

# Platform API Surface and POSIX Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/lib-socket/test/manifest.json](core/iwasm/libraries/lib-socket/test/manifest.json)
- [core/shared/platform/android/platform_init.c](core/shared/platform/android/platform_init.c)
- [core/shared/platform/android/platform_internal.h](core/shared/platform/android/platform_internal.h)
- [core/shared/platform/common/memory/mremap.c](core/shared/platform/common/memory/mremap.c)
- [core/shared/platform/common/posix/platform_api_posix.cmake](core/shared/platform/common/posix/platform_api_posix.cmake)
- [core/shared/platform/common/posix/posix_blocking_op.c](core/shared/platform/common/posix/posix_blocking_op.c)
- [core/shared/platform/common/posix/posix_clock.c](core/shared/platform/common/posix/posix_clock.c)
- [core/shared/platform/common/posix/posix_file.c](core/shared/platform/common/posix/posix_file.c)
- [core/shared/platform/common/posix/posix_thread.c](core/shared/platform/common/posix/posix_thread.c)
- [core/shared/platform/darwin/platform_init.c](core/shared/platform/darwin/platform_init.c)
- [core/shared/platform/darwin/platform_internal.h](core/shared/platform/darwin/platform_internal.h)
- [core/shared/platform/esp-idf/espidf_file.c](core/shared/platform/esp-idf/espidf_file.c)
- [core/shared/platform/esp-idf/platform_internal.h](core/shared/platform/esp-idf/platform_internal.h)
- [core/shared/platform/freebsd/platform_internal.h](core/shared/platform/freebsd/platform_internal.h)
- [core/shared/platform/include/platform_common.h](core/shared/platform/include/platform_common.h)
- [core/shared/platform/linux-sgx/platform_internal.h](core/shared/platform/linux-sgx/platform_internal.h)
- [core/shared/platform/linux-sgx/shared_platform.cmake](core/shared/platform/linux-sgx/shared_platform.cmake)
- [core/shared/platform/linux/platform_init.c](core/shared/platform/linux/platform_init.c)
- [core/shared/platform/linux/platform_internal.h](core/shared/platform/linux/platform_internal.h)
- [core/shared/platform/nuttx/platform_internal.h](core/shared/platform/nuttx/platform_internal.h)
- [core/shared/platform/rt-thread/rtt_file.c](core/shared/platform/rt-thread/rtt_file.c)
- [core/shared/platform/vxworks/platform_init.c](core/shared/platform/vxworks/platform_init.c)
- [core/shared/platform/vxworks/platform_internal.h](core/shared/platform/vxworks/platform_internal.h)
- [core/shared/platform/windows/platform_internal.h](core/shared/platform/windows/platform_internal.h)
- [core/shared/platform/windows/win_clock.c](core/shared/platform/windows/win_clock.c)
- [core/shared/platform/windows/win_file.c](core/shared/platform/windows/win_file.c)
- [core/shared/platform/windows/win_thread.c](core/shared/platform/windows/win_thread.c)
- [core/shared/platform/windows/win_util.c](core/shared/platform/windows/win_util.c)
- [core/shared/platform/windows/win_util.h](core/shared/platform/windows/win_util.h)
- [product-mini/platforms/nuttx/CMakeLists.txt](product-mini/platforms/nuttx/CMakeLists.txt)
- [product-mini/platforms/nuttx/wamr.mk](product-mini/platforms/nuttx/wamr.mk)
- [product-mini/platforms/windows/wasi_filtered_tests.json](product-mini/platforms/windows/wasi_filtered_tests.json)

</details>



## Purpose and Scope
This page documents the Platform Abstraction Layer (PAL) of WAMR, focusing on the API contracts defined for vmcore and extensions, and the reference POSIX implementations covering threads (`core/shared/platform/common/posix/posix_thread.c`()), file I/O (`core/shared/platform/common/posix/posix_file.c`()), time/clock management (`core/shared/platform/common/posix/posix_clock.c`()), and memory mapping.

---

## 1. Platform Abstraction Layer Architecture and Contracts
WAMR isolates OS-specific system calls through the Platform Abstraction Layer (PAL). The API contracts are split into two primary header definitions:
- `platform_api_vmcore.h`: Essential OS services required by the WAMR virtual machine core (memory allocation, basic threading primitives, logging, atomic operations).
- `platform_api_extension.h`: Extended services for I/O, file systems, sockets, and advanced environment interactions used by built-in libraries like `libc-wasi` and `lib-socket`.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        VMCORE["iwasm vmcore"] -->|includes| PAV["platform_api_vmcore.h"]
        EXT["iwasm libraries (WASI/Socket)"] -->|includes| PAE["platform_api_extension.h"]
        PAV -->|implemented by| POSIX_T["posix_thread.c"]
        PAE -->|implemented by| POSIX_F["posix_file.c"]
        PAV -->|implemented by| WIN_T["win_thread.c"]
    end
```
*Figure 1: PAL Contracts and OS Mapping Architecture*
Sources: `core/shared/platform/common/posix/posix_thread.c:11-13()`, `core/shared/platform/common/posix/posix_file.c:6-7()`

---

## 2. Threading and Synchronization Implementation
The POSIX threading layer maps WAMR's task abstraction (`korp_tid`, `korp_mutex`, `korp_cond`, `korp_sem`) directly to `pthreads` and POSIX semaphores.

### Thread Creation and Management
`os_thread_create_with_prio` (`core/shared/platform/common/posix/posix_thread.c:67-107()`) initializes a `pthread_attr_t`, sets the stack size, allocates a `thread_wrapper_arg` struct, and spawns the thread using `pthread_create`.

```mermaid
sequenceDiagram
    participant Caller as "wasm_runtime"
    participant OSThread as "os_thread_create_with_prio"
    participant Wrapper as "os_thread_wrapper"
    participant Target as "thread_start_routine_t"

    Caller->>OSThread: "os_thread_create_with_prio(tid, start, arg, stack_size, prio)"
    OSThread->>OSThread: "pthread_attr_setstacksize(&tattr, stack_size)"
    OSThread->>Wrapper: "pthread_create(tid, &tattr, os_thread_wrapper, targ)"
    Note over Wrapper: "Allocates thread-local state / signal handler"
    Wrapper->>Target: "start_func(thread_arg)"
```
*Figure 2: POSIX Thread Creation Flow*
Sources: `core/shared/platform/common/posix/posix_thread.c:67-107()`, `core/shared/platform/common/posix/posix_thread.c:31-64()`

### Synchronization Primitives
- **Mutexes**: `os_mutex_init` (`core/shared/platform/common/posix/posix_thread.c:124-127()`) and `os_recursive_mutex_init` (`core/shared/platform/common/posix/posix_thread.c:130-146()`) use `pthread_mutex_init` with default or recursive attributes.
- **Condition Variables**: Wrapped via `pthread_cond_init`, `pthread_cond_wait` (`core/shared/platform/common/posix/posix_thread.c:182-213()`).
- **Semaphores**: Managed via `sem_open`, `sem_wait`, `sem_post` (`core/shared/platform/common/posix/posix_thread.c:215-265()`).

Sources: `core/shared/platform/common/posix/posix_thread.c:124-265()`

---

## 3. POSIX File and I/O Implementation
File system operations are implemented in `core/shared/platform/common/posix/posix_file.c`(), translating WASI file descriptors and system calls to POSIX equivalents.

### File Metadata and Stat Conversion
`os_fstat` and `os_fstatat` utilize standard `fstat` and `fstatat` calls, converting POSIX `struct stat` fields into WASI `__wasi_filestat_t` structures via `convert_stat` (`core/shared/platform/common/posix/posix_file.c:82-145()`).

```mermaid
graph TD
    OS_FStat["os_fstat"] -->|calls| FStat["fstat(handle, stat_buf)"]
    FStat -->|passes struct stat| ConvStat["convert_stat"]
    ConvStat -->|maps fields| WASIStat["__wasi_filestat_t"]
    ConvStat -->|determines filetype| FileTypes["S_ISREG / S_ISDIR / getsockopt"]
```
*Figure 3: File Stat Conversion Pipeline*
Sources: `core/shared/platform/common/posix/posix_file.c:82-202()`

Sources: `core/shared/platform/common/posix/posix_file.c:6-235()`

---

## 4. Clock, Time, and Memory Management
Time functions (`os_time_get_current_res`, `os_clock_gettime`) are implemented in `posix_clock.c`, mapping to `clock_gettime` with high-resolution monotonic and realtime clock sources.
Memory mapping primitives leverage `mmap`, `munmap`, and `mremap` (`core/shared/platform/common/memory/mremap.c()`) for linear memory growth and memory sharing across instances.

Sources: `core/shared/platform/common/posix/posix_clock.c:1-100()`, `core/shared/platform/common/memory/mremap.c:1-50()`

---

## 5. Platform-Specific Variations
Different platforms define internal configuration headers that adapt the POSIX or custom OS layers to WAMR expectations:
- **Linux**: `core/shared/platform/linux/platform_internal.h` defines `os_thread_local_attribute` as `__thread` and provides hardware-bound check signal handlers (`os_thread_signal_init`) (`core/shared/platform/linux/platform_internal.h:63-115()`).
- **NuttX**: `core/shared/platform/nuttx/platform_internal.h` defines thread/mutex type aliases and handles missing POSIX extensions (e.g., `openat` family emulation when `AT_FDCWD` is absent) (`core/shared/platform/nuttx/platform_internal.h:40-120()`).
- **Windows**: `core/shared/platform/windows/platform_internal.h` provides native Win32 API wrappers (`win_thread.c`, `win_file.c`) emulating POSIX semantics for Windows environments (`core/shared/platform/windows/platform_internal.h:60-190()`).

Sources: `core/shared/platform/linux/platform_internal.h:1-143()`, `core/shared/platform/nuttx/platform_internal.h:1-154()`, `core/shared/platform/windows/platform_internal.h:1-217()`

---

# Page: RTOS and Embedded Platforms

# RTOS and Embedded Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build-scripts/SConscript_config](build-scripts/SConscript_config)
- [build-scripts/esp-idf/README.md](build-scripts/esp-idf/README.md)
- [build-scripts/esp-idf/wamr/CMakeLists.txt](build-scripts/esp-idf/wamr/CMakeLists.txt)
- [core/iwasm/aot/arch/aot_reloc_x86_32.c](core/iwasm/aot/arch/aot_reloc_x86_32.c)
- [core/iwasm/aot/arch/aot_reloc_x86_64.c](core/iwasm/aot/arch/aot_reloc_x86_64.c)
- [core/iwasm/aot/arch/aot_reloc_xtensa.c](core/iwasm/aot/arch/aot_reloc_xtensa.c)
- [core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads.cmake](core/iwasm/libraries/lib-wasi-threads/lib_wasi_threads.cmake)
- [core/iwasm/libraries/lib-wasi-threads/tid_allocator.c](core/iwasm/libraries/lib-wasi-threads/tid_allocator.c)
- [core/iwasm/libraries/lib-wasi-threads/tid_allocator.h](core/iwasm/libraries/lib-wasi-threads/tid_allocator.h)
- [core/iwasm/libraries/lib-wasi-threads/unit-test/lib_wasi_threads_unit_tests.cmake](core/iwasm/libraries/lib-wasi-threads/unit-test/lib_wasi_threads_unit_tests.cmake)
- [core/iwasm/libraries/lib-wasi-threads/unit-test/test_tid_allocator.cpp](core/iwasm/libraries/lib-wasi-threads/unit-test/test_tid_allocator.cpp)
- [core/shared/platform/alios/alios_platform.c](core/shared/platform/alios/alios_platform.c)
- [core/shared/platform/alios/alios_thread.c](core/shared/platform/alios/alios_thread.c)
- [core/shared/platform/alios/platform_internal.h](core/shared/platform/alios/platform_internal.h)
- [core/shared/platform/common/math/math.c](core/shared/platform/common/math/math.c)
- [core/shared/platform/common/posix/posix_memmap.c](core/shared/platform/common/posix/posix_memmap.c)
- [core/shared/platform/esp-idf/espidf_memmap.c](core/shared/platform/esp-idf/espidf_memmap.c)
- [core/shared/platform/esp-idf/espidf_platform.c](core/shared/platform/esp-idf/espidf_platform.c)
- [core/shared/platform/esp-idf/espidf_thread.c](core/shared/platform/esp-idf/espidf_thread.c)
- [core/shared/platform/esp-idf/shared_platform.cmake](core/shared/platform/esp-idf/shared_platform.cmake)
- [core/shared/platform/include/platform_api_vmcore.h](core/shared/platform/include/platform_api_vmcore.h)
- [core/shared/platform/linux-sgx/sgx_platform.c](core/shared/platform/linux-sgx/sgx_platform.c)
- [core/shared/platform/linux-sgx/sgx_thread.c](core/shared/platform/linux-sgx/sgx_thread.c)
- [core/shared/platform/nuttx/nuttx_platform.c](core/shared/platform/nuttx/nuttx_platform.c)
- [core/shared/platform/riot/platform_internal.h](core/shared/platform/riot/platform_internal.h)
- [core/shared/platform/riot/riot_platform.c](core/shared/platform/riot/riot_platform.c)
- [core/shared/platform/riot/riot_thread.c](core/shared/platform/riot/riot_thread.c)
- [core/shared/platform/riot/riot_time.c](core/shared/platform/riot/riot_time.c)
- [core/shared/platform/riot/shared_platform.cmake](core/shared/platform/riot/shared_platform.cmake)
- [core/shared/platform/rt-thread/platform_internal.h](core/shared/platform/rt-thread/platform_internal.h)
- [core/shared/platform/rt-thread/rtt_platform.c](core/shared/platform/rt-thread/rtt_platform.c)
- [core/shared/platform/windows/win_memmap.c](core/shared/platform/windows/win_memmap.c)
- [core/shared/platform/zephyr/platform_internal.h](core/shared/platform/zephyr/platform_internal.h)
- [core/shared/platform/zephyr/zephyr_file.c](core/shared/platform/zephyr/zephyr_file.c)
- [core/shared/platform/zephyr/zephyr_platform.c](core/shared/platform/zephyr/zephyr_platform.c)
- [core/shared/platform/zephyr/zephyr_thread.c](core/shared/platform/zephyr/zephyr_thread.c)
- [idf_component.yml](idf_component.yml)
- [product-mini/platforms/esp-idf/.gitignore](product-mini/platforms/esp-idf/.gitignore)
- [product-mini/platforms/esp-idf/CMakeLists.txt](product-mini/platforms/esp-idf/CMakeLists.txt)
- [product-mini/platforms/esp-idf/README.md](product-mini/platforms/esp-idf/README.md)
- [product-mini/platforms/esp-idf/build_and_run.sh](product-mini/platforms/esp-idf/build_and_run.sh)
- [product-mini/platforms/esp-idf/main/CMakeLists.txt](product-mini/platforms/esp-idf/main/CMakeLists.txt)
- [product-mini/platforms/esp-idf/main/idf_component.yml](product-mini/platforms/esp-idf/main/idf_component.yml)
- [product-mini/platforms/esp-idf/main/main.c](product-mini/platforms/esp-idf/main/main.c)
- [product-mini/platforms/riot/Makefile](product-mini/platforms/riot/Makefile)
- [product-mini/platforms/riot/test_wasm.h](product-mini/platforms/riot/test_wasm.h)
- [wamr-sdk/app/libc-builtin-sysroot/include/pthread.h](wamr-sdk/app/libc-builtin-sysroot/include/pthread.h)
- [wamr-sdk/app/libc-builtin-sysroot/include/stdarg.h](wamr-sdk/app/libc-builtin-sysroot/include/stdarg.h)
- [wamr-sdk/app/libc-builtin-sysroot/share/defined-symbols.txt](wamr-sdk/app/libc-builtin-sysroot/share/defined-symbols.txt)

</details>



The WebAssembly Micro Runtime (WAMR) provides robust support for Real-Time Operating Systems (RTOS) and resource-constrained embedded platforms through its Platform Abstraction Layer (PAL). This page details how WAMR is integrated into various embedded operating systems—including Zephyr, NuttX, ESP-IDF (FreeRTOS), RIOT, RT-Thread, AliOS, and VxWorks—bridging high-level WebAssembly workloads with low-level kernel APIs, memory protection units (MPUs), caching subsystems, and hardware-specific architectures.

---

## 1. Architectural Overview of RTOS Integration

WAMR's runtime core (`vmcore` and `iwasm`) interacts with underlying RTOS targets by mapping OS-agnostic primitives (threads, mutexes, memory allocation, caching, and file I/O) to specific kernel APIs. 

The following diagram illustrates the relationship between WAMR runtime components and the various RTOS target ports within the codebase:

```mermaid
graph TD
    subgraph "WAMR Core"
        A["vmcore API"] --> B["Platform API Surface (platform_api_vmcore.h)"]
    end
    
    subgraph "RTOS Platform Ports"
        B --> C["Zephyr (zephyr_platform.c)"]
        B --> D["NuttX (nuttx_platform.c)"]
        B --> E["ESP-IDF / FreeRTOS (espidf_platform.c)"]
        B --> F["RIOT / RT-Thread / AliOS / VxWorks"]
    end
    
    subgraph "Kernel Primitives"
        C --> G["k_thread / k_mutex / sys_cache"]
        D --> H["up_textheap / posix_memalign"]
        E --> I["FreeRTOS Tasks / lwIP / Newlib"]
    end
```
*Sources: `core/shared/platform/zephyr/zephyr_platform.c:1-271` [core/shared/platform/nuttx/nuttx_platform.c:1-125](), `core/shared/platform/esp-idf/espidf_platform.c:1-100`()*

---

## 2. Zephyr RTOS Port

The Zephyr port integrates WAMR as a native library supporting both supervisor and usermode execution, POSIX-like file descriptor virtualizations, and hardware instruction/data cache flushing for AOT compiled modules.

### Initialization and Caching
During platform startup via `bh_platform_init()`, Zephyr installs a stdout hook for minimal libc environments and disables MPU restrictions on execution regions if ARM MPU is enabled (`core/shared/platform/zephyr/zephyr_platform.c:62-78`). Cache maintenance functions such as `os_dcache_flush()` and `os_icache_flush()` map directly to Zephyr v3.3+ cache APIs (`core/shared/platform/zephyr/zephyr_platform.c:230-256`).

### File System Virtualization
Zephyr lacks a complete POSIX file subsystem in some configurations, so WAMR implements a virtual file descriptor wrapper in `zephyr_file.c`. This layer maps file requests to Zephyr's `fs_file_t` and `littlefs` structures using a managed descriptor table (`core/shared/platform/zephyr/zephyr_file.c:49-88`).

```mermaid
graph TD
    A["WASI File Request (os_fstat / open)"] --> B["zephyr_file.c: GET_FILE_SYSTEM_DESCRIPTOR"]
    B --> C{"Is Virtual FD?"}
    C -->|Yes| D["Return Stdin/Stdout/Stderr Device"]
    C -->|No| E["Lookup desc_array with mutex lock"]
    E --> F["Invoke Zephyr fs_stat / fs_open"]
```
*Sources: `core/shared/platform/zephyr/zephyr_platform.c:62-256` [core/shared/platform/zephyr/zephyr_file.c:49-195]()*

---

## 3. NuttX RTOS Port

The NuttX port provides specialized memory mapping and text heap support required for Execute-In-Place (XIP) and Ahead-Of-Time (AOT) execution.

### Memory Mapping (`os_mmap`)
In `nuttx_platform.c`, `os_mmap()` handles executable memory allocations via NuttX text heaps when `CONFIG_ARCH_USE_TEXT_HEAP` is active (`core/shared/platform/nuttx/nuttx_platform.c:50-93`). If dual-bus mirroring is enabled (`WASM_MEM_DUAL_BUS_MIRROR`), instruction and data addresses are synchronized and flushed (`core/shared/platform/nuttx/nuttx_platform.c:59-65`).

### POSIX and Network Stubs
NuttX environments lacking specific networking features or `AT_FDCWD`-relative directory operations are stubbed out with `ENOSYS` or `ENOTSUP` to ensure clean compilation without requiring a full POSIX networking stack (`core/shared/platform/nuttx/nuttx_platform.c:147-324`).

```mermaid
graph TD
    A["os_mmap(hint, size, prot, flags, file)"] --> B{"Prot has MMAP_PROT_EXEC?"}
    B -->|Yes| C["up_textheap_memalign()"]
    B -->|No| D["posix_memalign(..., 32, size)"]
    C --> E{"WASM_MEM_DUAL_BUS_MIRROR?"}
    E -->|Yes| F["os_get_dbus_mirror() & os_dcache_flush()"]
    E -->|No| G["memset(p, 0, size)"]
```
*Sources: `core/shared/platform/nuttx/nuttx_platform.c:50-124`()*

---

## 4. ESP-IDF (FreeRTOS) Port

The ESP-IDF component structure integrates WAMR into Espressif's FreeRTOS-based ecosystem for ESP32, ESP32-C, and ESP32-P4 chips.

### Build and Kconfig Integration
The build system maps ESP-IDF target architectures (`CONFIG_IDF_TARGET_ARCH_RISCV` and `CONFIG_IDF_TARGET_ARCH_XTENSA`) to WAMR build configurations (`build-scripts/esp-idf/wamr/CMakeLists.txt:7-17`). The component registers dependencies on `pthread`, `lwip`, and `esp_timer` (`build-scripts/esp-idf/wamr/CMakeLists.txt:92-95`).

### System Call Extensions
Because minimal Newlib or FreeRTOS setups on ESP-IDF lack advanced vector I/O or directory operations, `espidf_platform.c` implements custom `readv`, `writev`, and `openat` functions ported from NuttX standards (`core/shared/platform/esp-idf/espidf_platform.c:102-241`).

```mermaid
graph TD
    A["ESP-IDF CMake Build"] --> B["CMakeLists.txt: idf_component_register"]
    B --> C["Configure Architecture Flags (RISCV32 / XTENSA)"]
    C --> D["Compile wamr runtime library & espidf_platform.c"]
    D --> E["Link with FreeRTOS, lwip, and Newlib"]
```
*Sources: `build-scripts/esp-idf/wamr/CMakeLists.txt:1-120` [core/shared/platform/esp-idf/espidf_platform.c:100-241]()*

---

## 5. Other Embedded Platforms (RIOT, RT-Thread, AliOS, VxWorks)

WAMR maintains abstraction layers for additional lightweight and enterprise RTOS platforms:

* **RIOT:** Integrates via lightweight thread synchronization (`riot_thread.c`) and custom microsecond time counters (`riot_time.c`).
* **RT-Thread:** Maps OS threads, semaphores, and mutexes to RT-Thread kernel primitives in `rtt_platform.c`.
* **AliOS Things:** Provides task management and memory allocators tailored for IoT devices in `alios_platform.c`.
* **VxWorks:** Implements POSIX-compliant system wrappers suitable for aerospace and industrial real-time applications.

---

## 6. AOT Relocation Across Embedded Architectures

For Ahead-of-Time (AOT) compiled modules running on embedded targets (such as Xtensa on ESP32 or x86_64/RISCV for host testing), target-specific relocation handlers resolve symbol references and instruction slots.

### Xtensa Relocation Handling
ESP32 chips utilizing Xtensa architecture require word-aligned memory reads and writes for instruction memory. `aot_reloc_xtensa.c` implements `put_imm16_to_addr()` to safely modify instruction bytes without triggering CPU bus exceptions (`core/iwasm/aot/arch/aot_reloc_xtensa.c:159-179`).

```mermaid
graph TD
    A["apply_relocation()"] --> B{"Relocation Type?"}
    B -->|R_XTENSA_32| C["Check 4-byte alignment & Apply direct offset"]
    B -->|R_XTENSA_SLOT0_OP| D["Extract l32r instruction & compute relative offset"]
    D --> E["put_imm16_to_addr() with 32-bit word alignment"]
```
*Sources: `core/iwasm/aot/arch/aot_reloc_xtensa.c:210-246`()*

---

# Page: Intel SGX Platform

# Intel SGX Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/install_sgx_for_applicaiton_developer.sh](ci/install_sgx_for_applicaiton_developer.sh)
- [core/shared/platform/linux-sgx/sgx_file.c](core/shared/platform/linux-sgx/sgx_file.c)
- [core/shared/platform/linux-sgx/sgx_file.h](core/shared/platform/linux-sgx/sgx_file.h)
- [core/shared/platform/linux-sgx/sgx_ipfs.c](core/shared/platform/linux-sgx/sgx_ipfs.c)
- [core/shared/platform/linux-sgx/sgx_ipfs.h](core/shared/platform/linux-sgx/sgx_ipfs.h)
- [core/shared/platform/linux-sgx/sgx_pthread.c](core/shared/platform/linux-sgx/sgx_pthread.c)
- [core/shared/platform/linux-sgx/sgx_pthread.h](core/shared/platform/linux-sgx/sgx_pthread.h)
- [core/shared/platform/linux-sgx/sgx_signal.c](core/shared/platform/linux-sgx/sgx_signal.c)
- [core/shared/platform/linux-sgx/sgx_time.c](core/shared/platform/linux-sgx/sgx_time.c)
- [core/shared/platform/linux-sgx/sgx_wamr.edl](core/shared/platform/linux-sgx/sgx_wamr.edl)
- [core/shared/platform/linux-sgx/untrusted/file.c](core/shared/platform/linux-sgx/untrusted/file.c)
- [core/shared/platform/linux-sgx/untrusted/socket.c](core/shared/platform/linux-sgx/untrusted/socket.c)
- [doc/linux_sgx.md](doc/linux_sgx.md)
- [product-mini/platforms/linux-sgx/CMakeLists.txt](product-mini/platforms/linux-sgx/CMakeLists.txt)
- [product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp](product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp)
- [product-mini/platforms/linux-sgx/enclave-sample/App/README.md](product-mini/platforms/linux-sgx/enclave-sample/App/README.md)
- [product-mini/platforms/linux-sgx/enclave-sample/App/pal_api.h](product-mini/platforms/linux-sgx/enclave-sample/App/pal_api.h)
- [product-mini/platforms/linux-sgx/enclave-sample/App/wamr-bundle.md](product-mini/platforms/linux-sgx/enclave-sample/App/wamr-bundle.md)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl)
- [product-mini/platforms/linux-sgx/enclave-sample/Makefile](product-mini/platforms/linux-sgx/enclave-sample/Makefile)
- [product-mini/platforms/posix/main.c](product-mini/platforms/posix/main.c)
- [product-mini/platforms/windows/main.c](product-mini/platforms/windows/main.c)

</details>



This page documents the Intel Software Guard Extensions (SGX) platform abstraction layer and runtime integration within WebAssembly Micro Runtime (WAMR). It details the Enclave Definition Language (EDL) interfaces, the secure subsystem implementations (file I/O, sockets, IPFS protected files, and pthreads), and the structure of the enclave sample application used for hardware-enforced isolation.

---

## 1. SGX Enclave EDL and Boundary Architecture

The Intel SGX platform separates execution into trusted enclaves and untrusted host applications. WAMR bridges this boundary using Enclave Definition Language (`.edl`) files, defining **ECALLs** (calls from untrusted host to trusted enclave) and **OCALLs** (calls from trusted enclave to untrusted host for system services).

The primary EDL interface file provided by WAMR is `core/shared/platform/linux-sgx/sgx_wamr.edl`, which declares untrusted OCALL wrappers for POSIX primitives such as file operations, time management, signal handling, and networking [core/shared/platform/linux-sgx/sgx_wamr.edl:1-138](). The sample enclave imports these standard SGX libraries alongside WAMR's extensions in `product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl` [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl:1-35]().

```mermaid
graph TD
    subgraph "Untrusted Host Space"
        A["App.cpp"] -->|sgx_create_enclave| B["enclave.signed.so"]
        A -->|ocall_print| C["stdout / Host OS"]
        A -->|ocall_open / ocall_read| D["Host File System"]
    end

    subgraph "Trusted Enclave Space"
        B -->|"ecall_handle_command()"| E["Enclave.cpp"]
        E -->|"wasm_runtime_load()"| F["vmlib (libvmlib.a)"]
        F -->|"sgx_wamr.edl OCALLs"| A
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 1: SGX Enclave Boundary and Communication Architecture linking `App.cpp`, `Enclave.cpp`, and `sgx_wamr.edl`.*

Sources: `core/shared/platform/linux-sgx/sgx_wamr.edl`, `product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl` [core/shared/platform/linux-sgx/sgx_wamr.edl:1-138](), [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl:1-35]()

---

## 2. SGX Platform Subsystems (Files, Sockets, IPFS, and Threads)

Because enclaves cannot directly execute system calls, WAMR routes necessary OS operations through OCALLs via the platform abstraction layer implemented under `core/shared/platform/linux-sgx/`.

- **File I/O (`sgx_file.c`)**: Maps standard file operations (`open`, `read`, `write`, `lseek`, `close`) to untrusted OCALL equivalents (`ocall_open`, `ocall_read`, `ocall_write`, etc.) declared in `sgx_wamr.edl`.
- **Sockets (`socket.c`)**: Implements network operations (`socket`, `bind`, `connect`, `accept`, `recv`, `send`) inside the enclave by routing them through untrusted OCALL socket stubs.
- **IPFS Protected FS (`sgx_ipfs.c`)**: When enabled via `WAMR_BUILD_SGX_IPFS`, WAMR integrates Intel's Protected Files Library (`sgx_tprotected_fs.h`) to provide authenticated, encrypted file storage [core/shared/platform/linux-sgx/sgx_ipfs.c:1-229](). SGX error codes from file status or integrity checks are mapped to standard POSIX/WASI error numbers (`__wasi_errno_t`) via `convert_sgx_errno()` [core/shared/platform/linux-sgx/sgx_ipfs.c:28-72]().
- **Threads (`sgx_pthread.c`)**: Adapts POSIX thread APIs using Intel's SGX pthread library (`sgx_pthread.edl`), supporting multi-threaded Wasm workloads inside the enclave.

```mermaid
graph TD
    subgraph "Wasm Runtime Execution"
        W["Wasm Application / WASI"] -->|libc-wasi calls| P["Platform API Layer"]
    end

    subgraph "SGX Enclave Subsystems"
        P -->|File Ops| SF["core/shared/platform/linux-sgx/sgx_file.c"]
        P -->|Socket Ops| SO["core/shared/platform/linux-sgx/untrusted/socket.c"]
        P -->|IPFS Encrypted FS| IP["core/shared/platform/linux-sgx/sgx_ipfs.c"]
        P -->|Threads| PT["core/shared/platform/linux-sgx/sgx_pthread.c"]
    end

    subgraph "Untrusted OCALL Boundary"
        SF -->|ocall_open/read| OS["Host OS Kernel"]
        SO -->|ocall_socket/connect| OS
        IP -->|sgx_tprotected_fs| OS
        PT -->|sgx_pthread.edl| OS
    end

    classDef default stroke:#333,stroke-width:2px;
```
*Figure 2: Subsystem routing from Wasm runtime execution to untrusted OS via SGX platform abstractions.*

Sources: `core/shared/platform/linux-sgx/sgx_ipfs.c`, `core/shared/platform/linux-sgx/sgx_wamr.edl` [core/shared/platform/linux-sgx/sgx_ipfs.c:1-229](), [core/shared/platform/linux-sgx/sgx_wamr.edl:1-138]()

---

## 3. Enclave Sample Application and Build Pipeline

The `enclave-sample` directory (`product-mini/platforms/linux-sgx/enclave-sample/`) provides a reference implementation demonstrating how to embed WAMR into an SGX application.

### Key Components

- **`App/App.cpp`**: The untrusted host application. It initializes the SGX enclave using `sgx_create_enclave()`, loads Wasm/AOT binary buffers, and invokes ECALLs [product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp:35-167]().
- **`Enclave/Enclave.cpp`**: The trusted enclave entry point. It implements `ecall_handle_command()` which routes control commands (`EcallCmd`) to core WAMR runtime APIs (`wasm_runtime_init`, `wasm_runtime_load`, `wasm_runtime_instantiate`, `wasm_runtime_call_wasm`) [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-56]().
- **Handle Tables**: To prevent direct pointer exposure across the untrusted/trusted boundary, `Enclave.cpp` maintains secure handle tables (`module_table` and `instance_table`) mapping integer IDs to internal `EnclaveModule` and `wasm_module_inst_t` references [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:58-230]().
- **`Enclave/Enclave.config.xml`**: Configures enclave resource limits including stack size (`StackMaxSize`), heap size (`HeapMaxSize`), reserved memory (`ReservedMemMaxSize`), and thread context count (`TCSNum`) [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml:1-15]().

### Build Configuration

The build system compiles two static libraries from `product-mini/platforms/linux-sgx/CMakeLists.txt`:
1. `libvmlib.a` linked into the trusted enclave (`enclave.so`).
2. `libvmlib_untrusted.a` linked into the untrusted host binary (`iwasm`) [product-mini/platforms/linux-sgx/CMakeLists.txt:109-119]().

```makefile
Enclave_Link_Flags := $(SGX_COMMON_CFLAGS) -Wl,--no-undefined -nostdlib -nodefaultlibs -nostartfiles \
    -Wl,--whole-archive -l$(Trts_Library_Name) $(Intel_Ipfs_Trusted_Flag) -Wl,--no-whole-archive \
    -Wl,--start-group -lsgx_tstdc -lsgx_tcxx -lsgx_pthread -l$(Crypto_Library_Name) -l$(Service_Library_Name) -Wl,--end-group
```
*(Reference: `product-mini/platforms/linux-sgx/enclave-sample/Makefile`)* [product-mini/platforms/linux-sgx/enclave-sample/Makefile:163-166]()

Sources: `product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp`, `product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp`, `product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml`, `product-mini/platforms/linux-sgx/CMakeLists.txt` [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:1-231](), [product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp:35-167](), [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml:1-15](), [product-mini/platforms/linux-sgx/CMakeLists.txt:1-188]()

---

# Page: Shared Utilities (bh_*)

# Shared Utilities (bh_*)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_NOTES.md](RELEASE_NOTES.md)
- [build-scripts/version.cmake](build-scripts/version.cmake)
- [core/iwasm/common/wasm_suspend_flags.h](core/iwasm/common/wasm_suspend_flags.h)
- [core/shared/utils/bh_atomic.h](core/shared/utils/bh_atomic.h)
- [core/shared/utils/bh_common.c](core/shared/utils/bh_common.c)
- [core/shared/utils/bh_common.h](core/shared/utils/bh_common.h)
- [core/shared/utils/bh_hashmap.c](core/shared/utils/bh_hashmap.c)
- [core/shared/utils/bh_hashmap.h](core/shared/utils/bh_hashmap.h)
- [core/shared/utils/bh_log.c](core/shared/utils/bh_log.c)
- [core/shared/utils/bh_log.h](core/shared/utils/bh_log.h)
- [core/shared/utils/bh_platform.h](core/shared/utils/bh_platform.h)
- [core/shared/utils/bh_queue.c](core/shared/utils/bh_queue.c)
- [core/shared/utils/bh_queue.h](core/shared/utils/bh_queue.h)
- [core/shared/utils/gnuc.h](core/shared/utils/gnuc.h)
- [core/shared/utils/runtime_timer.c](core/shared/utils/runtime_timer.c)
- [core/shared/utils/runtime_timer.h](core/shared/utils/runtime_timer.h)
- [core/version.h](core/version.h)
- [core/version.h.in](core/version.h.in)
- [doc/stability_release.md](doc/stability_release.md)

</details>



## Purpose and Scope

The `bh_*` (Byte_Host) shared utilities provide a lightweight, portable foundation of data structures, synchronization primitives, logging mechanisms, atomic operations, and timing routines. These utilities reside in `core/shared/utils/` and are utilized across both the core WAMR runtime (`vmcore`), AOT/JIT compilers, and embedding products (`iwasm`) [core/shared/utils/bh_platform.h:1-38](). They are designed for resource-constrained embedded environments, avoiding external dependencies or heavy C++ standard libraries.

---

## 1. Logging Subsystem (`bh_log`)

The logging subsystem (`bh_log.h`, `bh_log.c`) provides verbosity-filtered logging with minimal runtime overhead, supporting microsecond-precision timestamps and thread ID identification [core/shared/utils/bh_log.c:22-60]().

### Key Functions and Macros
- `bh_log_set_verbose_level(uint32 level)`: Sets the global verbosity threshold [core/shared/utils/bh_log.c:14-18]().
- `LogLevel`: Enum defining verbosity tiers (`BH_LOG_LEVEL_FATAL`, `BH_LOG_LEVEL_ERROR`, `BH_LOG_LEVEL_WARNING`, `BH_LOG_LEVEL_DEBUG`, `BH_LOG_LEVEL_VERBOSE`) [core/shared/utils/bh_log.h:30-36]().
- Logging macros (`LOG_FATAL`, `LOG_ERROR`, `LOG_WARNING`, `LOG_DEBUG`, `LOG_VERBOSE`): Automatically capture source file names and line numbers when debugging is enabled (`BH_DEBUG != 0`) [core/shared/utils/bh_log.h:60-77]().
- Memory monitoring helpers: `bh_print_proc_mem(const char *prompt)` and `bh_log_proc_mem(const char *function, uint32 line)` query host platform memory usage statistics via `os_dumps_proc_mem_info` [core/shared/utils/bh_log.c:88-111]().

```mermaid
graph TD
    A["Caller Macro (LOG_DEBUG / LOG_ERROR)"] --> B["bh_log(...) in bh_log.c"]
    B --> C{"log_level <= log_verbose_level?"}
    C -- "No" --> D["Return Immediately"]
    C -- "Yes" --> E["os_self_thread() & os_time_get_boot_us()"]
    E --> F["Format Timestamp & Thread ID"]
    F --> G["os_vprintf(...) Output"]
```
*Figure 1: Logging Execution Flow (`bh_log.c`) [core/shared/utils/bh_log.c:22-60]()*

Sources: [core/shared/utils/bh_log.h:1-94](), [core/shared/utils/bh_log.c:1-111]()

---

## 2. Core Data Structures (`bh_vector`, `bh_hashmap`, `bh_queue`)

WAMR implements custom, highly portable data structures to manage collections without relying on standard template libraries.

### Queue (`bh_queue`)
The message queue (`bh_queue.c`, `bh_queue.h`) handles thread-safe producer-consumer messaging with built-in synchronization locks and condition variables [core/shared/utils/bh_queue.c:17-27]().

- `bh_queue *bh_queue_create()`: Allocates and initializes queue mutexes and condition variables [core/shared/utils/bh_queue.c:47-72]().
- `bool bh_post_msg(bh_queue *queue, unsigned short tag, void *body, unsigned int len)`: Wraps payload into a `bh_queue_node` and appends it to the queue tail [core/shared/utils/bh_queue.c:131-149]().
- `bh_message_t bh_get_msg(bh_queue *queue, uint64 timeout_us)`: Retrieves and dequeues a message, blocking up to `timeout_us` if the queue is empty [core/shared/utils/bh_queue.c:185-224]().
- `void bh_queue_enter_loop_run(bh_queue *queue, bh_queue_handle_msg_callback handle_cb, void *arg)`: Enters an event processing loop that dispatches incoming messages to `handle_cb` [core/shared/utils/bh_queue.c:236-250]().

```mermaid
graph TD
    subcode["Natural Language Space to Code Entity Space"]
    producer["Producer Thread"] -->|bh_post_msg| postFn["bh_post_msg2(...) in bh_queue.c"]
    postFn --> lockQ["bh_queue_mutex_lock(&queue->queue_lock)"]
    lockQ --> appendNode["Append bh_queue_node to tail"]
    appendNode --> sigCond["bh_queue_cond_signal(&queue->queue_wait_cond)"]
    sigCond --> consumer["Consumer Thread"]
    consumer -->|bh_get_msg| getFn["bh_get_msg(...) in bh_queue.c"]
    getFn --> waitCond["bh_queue_cond_timedwait(...)"]
```
*Figure 2: Queue Messaging Architecture (`bh_queue.c`) [core/shared/utils/bh_queue.c:96-128](), [core/shared/utils/bh_queue.c:185-224]()*

Sources: [core/shared/utils/bh_queue.h](), [core/shared/utils/bh_queue.c:1-259](), [core/shared/utils/bh_hashmap.h](), [core/shared/utils/bh_hashmap.c]()

---

## 3. Concurrency and Atomics (`bh_atomic`)

The atomic utilities (`bh_atomic.h`) provide compiler-agnostic atomic accessors (`bh_atomic_32_t`, `bh_atomic_64_t`, `bh_atomic_16_t`) maintaining exact base-type sizes required by AOT conventions [core/shared/utils/bh_atomic.h:20-51]().

### Implementation Mechanics
- **Compiler Builtins**: Utilizes GCC/Clang atomic builtins (`__atomic_load_n`, `__atomic_store_n`, `__atomic_fetch_add`) when `CLANG_GCC_HAS_ATOMIC_BUILTIN` is defined [core/shared/utils/bh_atomic.h:71-140]().
- **Fallback Implementation**: If hardware atomic support is absent (`BH_ATOMIC_32_IS_ATOMIC == 0`), it falls back to non-atomic inline operations requiring external locking by the embedder [core/shared/utils/bh_atomic.h:30-46](), [core/shared/utils/bh_atomic.h:196-228]().
- **Platform Restrictions**: Explicitly disables 16-bit atomics on bare-metal RISC-V targets and 64-bit atomics on certain 32-bit architectures to prevent undefined linker references (`__atomic_fetch_add_2`, `__atomic_load_8`) [core/shared/utils/bh_atomic.h:101-126]().

Sources: [core/shared/utils/bh_atomic.h:1-300]()

---

## 4. Timers and Clocks (`runtime_timer`)

The runtime timer subsystem (`runtime_timer.h`, `runtime_timer.c`) implements tick calculations, elapsed time tracking across clock overruns, and event-driven application timers [core/shared/utils/runtime_timer.c:38-63]().

### Key Functions
- `uint64 bh_get_tick_ms()`: Returns current boot time in milliseconds derived from `os_time_get_boot_us()` [core/shared/utils/runtime_timer.c:38-42]().
- `uint32 bh_get_elpased_ms(uint32 *last_system_clock)`: Computes elapsed time since the last check, safely handling 32-bit system clock rollovers/overruns [core/shared/utils/runtime_timer.c:44-63]().
- `timer_ctx_t create_timer_ctx(...)`: Creates a timer context pool supporting pre-allocated timer nodes, thread synchronization mutexes, and expiry callbacks [core/shared/utils/runtime_timer.c:214-261]().

Sources: [core/shared/utils/runtime_timer.h](), [core/shared/utils/runtime_timer.c:1-469]()

---

## 5. Common Utilities (`bh_common`)

Common string and memory utilities (`bh_common.h`, `bh_common.c`) provide safety-checked wrappers and cross-platform helpers.

### Key Functions
- `b_memcpy_wa(...)`: Word-aligned memory copy routine optimizing word-granularity transfers for embedded platforms [core/shared/utils/bh_common.c:20-77]().
- Safe String/Memory Operations: `b_memcpy_s`, `b_memmove_s`, `b_strcpy_s`, `b_strcat_s` enforce boundary checks and zero out buffers on failure [core/shared/utils/bh_common.c:80-140]().
- Duplication and Tokenization: `bh_strdup` (allocated via `BH_MALLOC`), `wa_strdup` (allocated via `WA_MALLOC`), and `bh_strtok_r` [core/shared/utils/bh_common.c:141-177]().
- Compilation Helpers: `bh_system` and `bh_mkstemp` provide command execution and secure temporary file generation during AOT compilation stages (`WASM_ENABLE_WAMR_COMPILER`) [core/shared/utils/bh_common.c:179-227]().

Sources: [core/shared/utils/bh_common.h:1-86](), [core/shared/utils/bh_common.c:1-227]()

---

# Page: Products and Deployment (iwasm)

# Products and Deployment (iwasm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/install_sgx_for_applicaiton_developer.sh](ci/install_sgx_for_applicaiton_developer.sh)
- [product-mini/platforms/linux-sgx/CMakeLists.txt](product-mini/platforms/linux-sgx/CMakeLists.txt)
- [product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp](product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl)
- [product-mini/platforms/linux-sgx/enclave-sample/Makefile](product-mini/platforms/linux-sgx/enclave-sample/Makefile)
- [product-mini/platforms/posix/main.c](product-mini/platforms/posix/main.c)
- [product-mini/platforms/windows/main.c](product-mini/platforms/windows/main.c)

</details>



## Purpose and Scope

The `product-mini` directory houses the reference runtime binary for WAMR, known as **`iwasm`**. It provides a lightweight, embeddable execution environment across various operating systems, real-time operating systems (RTOS), and trusted execution environments (TEE). This page offers a high-level overview of `iwasm` binaries, multi-platform deployments, and packaging SDKs. 

For comprehensive technical details, implementation mechanics, and usage instructions, refer to the respective child pages linked below.

Sources: [product-mini/platforms/posix/main.c:1-30](), [product-mini/platforms/linux-sgx/CMakeLists.txt:1-25]()

---

```mermaid
graph TD
    sub5["Product Deployment Space"]
    sub5 --> iwasmPosix["POSIX / Windows iwasm"]
    sub5 --> iwasmZephyr["Zephyr Integration"]
    sub5 --> iwasmSgx["Linux SGX Enclave iwasm"]
    sub5 --> wamrSdk["wamr-sdk & Extensions"]

    iwasmPosix --> CodePosix["product-mini/platforms/posix/main.c"]
    iwasmZephyr --> CodeZephyr["product-mini/platforms/zephyr/"]
    iwasmSgx --> CodeSgx["product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp"]
    wamrSdk --> CodeSdk["wamr-sdk/"]

    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for WAMR products and deployment targets.*

Sources: [product-mini/platforms/posix/main.c:1-30](), [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-56]()

---

## 7.1. iwasm CLI on POSIX/Windows

The `iwasm` command-line interface (CLI) acts as the primary standalone execution vehicle for WAMR on POSIX-compliant operating systems and Windows. It handles argument parsing, runtime initialization, running mode configuration (interpreter, fast JIT, LLVM JIT, multi-tier JIT), WASI capability setup, and module execution.

```mermaid
graph TD
    CLI["User Command iwasm"] --> ParseArgs["posix/main.c:print_help"]
    ParseArgs --> InitRuntime["wasm_runtime_init"]
    InitRuntime --> LoadModule["wasm_runtime_load"]
    LoadModule --> Instantiate["wasm_runtime_instantiate"]
    Instantiate --> Exec["wasm_application_execute_main / func"]

    Sources["Sources: product-mini/platforms/posix/main.c:31-142"]
```
*Diagram 2: Execution pipeline of the POSIX `iwasm` binary.*

For complete documentation on command-line options, WASI configuration parameters, running mode flags, and REPL execution, see [iwasm CLI on POSIX/Windows](#7.1).

Sources: [product-mini/platforms/posix/main.c:31-142](), [product-mini/platforms/windows/main.c:23-89]()

---

## 7.2. Zephyr Product Integration

WAMR integrates tightly with the Zephyr RTOS, providing low-footprint WebAssembly execution on microcontroller units (MCUs). The integration includes sample applications (`simple`, `simple-http`, `simple-file`), user-mode library support, automated `build_and_run` scripts, and Zephyr-specific test suites.

For implementation guides, sample configuration files, and memory footprint tuning on Zephyr, see [Zephyr Product Integration](#7.2).

Sources: [product-mini/platforms/linux-sgx/CMakeLists.txt:1-50]()

---

## 7.3. wamr-sdk and wamr-wasi-extensions

To facilitate application development for WAMR, `wamr-sdk` provides a complete sysroot supporting `libc-builtin` and `libc-wasi` workloads. Additionally, `wamr-wasi-extensions` packages extended WASI APIs and custom host libraries, enabling WebAssembly applications to interact seamlessly with advanced platform peripherals and extension modules.

For details on setting up the toolchain sysroot and packaging custom extensions, see [wamr-sdk and wamr-wasi-extensions](#7.3).

Sources: [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-77]()

---

## Linux SGX Secure Enclave Deployment

In addition to standard POSIX and RTOS environments, `iwasm` supports Intel Software Guard Extensions (`linux-sgx`), allowing WebAssembly modules to execute inside a protected secure enclave. 

```mermaid
graph TD
    App["App.cpp (Untrusted Host)"] -->|"ECALL ecall_handle_command"| Enclave["Enclave.cpp (Trusted Execution)"]
    Enclave -->|"wasm_runtime_instantiate"| Runtime["WAMR vmlib Core"]
    Enclave -->|"OCALL ocall_print"| App

    Sources["Sources: product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-56"]
```
*Diagram 3: SGX Enclave architecture bridge for `iwasm`.*

The SGX product integration splits execution between an untrusted host loader (`App.cpp`) and a trusted enclave container (`Enclave.cpp`) which manages secure handle tables (`EnclaveModule`, `InstanceTableEntry`) and communicates via ECALLs and OCALLs defined in `Enclave.edl`.

Sources: [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp:36-95](), [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl:22-35]()

---

# Page: iwasm CLI on POSIX/Windows

# iwasm CLI on POSIX/Windows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SConscript](SConscript)
- [build-scripts/SConscript](build-scripts/SConscript)
- [ci/install_sgx_for_applicaiton_developer.sh](ci/install_sgx_for_applicaiton_developer.sh)
- [core/iwasm/aot/SConscript](core/iwasm/aot/SConscript)
- [core/iwasm/common/SConscript](core/iwasm/common/SConscript)
- [product-mini/platforms/cosmopolitan/CMakeLists.txt](product-mini/platforms/cosmopolitan/CMakeLists.txt)
- [product-mini/platforms/darwin/main.c](product-mini/platforms/darwin/main.c)
- [product-mini/platforms/freebsd/CMakeLists.txt](product-mini/platforms/freebsd/CMakeLists.txt)
- [product-mini/platforms/ios/CMakeLists.txt](product-mini/platforms/ios/CMakeLists.txt)
- [product-mini/platforms/ios/generate_xcodeproj.sh](product-mini/platforms/ios/generate_xcodeproj.sh)
- [product-mini/platforms/linux-sgx/CMakeLists.txt](product-mini/platforms/linux-sgx/CMakeLists.txt)
- [product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp](product-mini/platforms/linux-sgx/enclave-sample/App/App.cpp)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.config.xml)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.cpp)
- [product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl](product-mini/platforms/linux-sgx/enclave-sample/Enclave/Enclave.edl)
- [product-mini/platforms/linux-sgx/enclave-sample/Makefile](product-mini/platforms/linux-sgx/enclave-sample/Makefile)
- [product-mini/platforms/linux/main.c](product-mini/platforms/linux/main.c)
- [product-mini/platforms/nuttx/main.c](product-mini/platforms/nuttx/main.c)
- [product-mini/platforms/posix/main.c](product-mini/platforms/posix/main.c)
- [product-mini/platforms/riot/CMakeLists.txt](product-mini/platforms/riot/CMakeLists.txt)
- [product-mini/platforms/riot/iwasmt.c](product-mini/platforms/riot/iwasmt.c)
- [product-mini/platforms/rt-thread/SConscript](product-mini/platforms/rt-thread/SConscript)
- [product-mini/platforms/rt-thread/iwasm.c](product-mini/platforms/rt-thread/iwasm.c)
- [product-mini/platforms/rt-thread/iwasm.cmake](product-mini/platforms/rt-thread/iwasm.cmake)
- [product-mini/platforms/vxworks/main.c](product-mini/platforms/vxworks/main.c)
- [product-mini/platforms/windows/main.c](product-mini/platforms/windows/main.c)

</details>



## Purpose and Scope
This section covers the technical architecture and implementation of the `iwasm` command-line interface (CLI) for POSIX and Windows environments. The entry point implementation (`main.c`) is responsible for parsing command-line flags, initializing the WAMR runtime (`RuntimeInitArgs`), configuring execution modes (Interpreter, Fast JIT, LLVM JIT, and Multi-tier JIT), setting up WASI environments, loading WebAssembly modules, and dispatching execution via `app_instance_main`, `app_instance_func`, or the Read-Eval-Print Loop (REPL) [product-mini/platforms/posix/main.c:1-172](), [product-mini/platforms/windows/main.c:1-193]().

---

## Command-Line Argument Parsing and Help Structure
The `print_help()` function defines all supported options for the `iwasm` binary [product-mini/platforms/posix/main.c:31-121](), [product-mini/platforms/windows/main.c:23-90](). Depending on compile-time feature flags (`WASM_ENABLE_INTERP`, `WASM_ENABLE_FAST_JIT`, `WASM_ENABLE_JIT`, `WASM_ENABLE_LIBC_WASI`, etc.), the CLI conditionally exposes flags controlling heap sizes, stack sizes, bounds checks, and debugging endpoints.

### Key Command-Line Flags
| Flag / Option | Description | Code Condition / Reference |
| :--- | :--- | :--- |
| `-f`, `--function name` | Specifies a specific export function to execute instead of `main` | [product-mini/platforms/posix/main.c:36-37]() |
| `-v=n` | Sets the runtime log verbose level (`0` to `5`) | [product-mini/platforms/posix/main.c:38-41]() |
| `--interp` | Forces execution using the classic or fast interpreter mode | [product-mini/platforms/posix/main.c:42-44]() |
| `--fast-jit` | Executes using the Fast JIT compiler engine | [product-mini/platforms/posix/main.c:45-47]() |
| `--llvm-jit` | Executes using the LLVM JIT engine | [product-mini/platforms/posix/main.c:48-50]() |
| `--multi-tier-jit` | Enables multi-tier JIT execution | [product-mini/platforms/posix/main.c:51-53]() |
| `--stack-size=n` | Sets the maximum runtime stack size in bytes (default: 64 KB) | [product-mini/platforms/posix/main.c:54-54]() |
| `--heap-size=n` | Sets the maximum application heap size in bytes | [product-mini/platforms/posix/main.c:55-59]() |
| `--native-lib=<lib>` | Dynamically registers native shared libraries (`.so` / `.dll`) | [product-mini/platforms/posix/main.c:95-99]() |
| `--repl` | Starts an interactive shell executing `FUNC ARG...` commands | [product-mini/platforms/posix/main.c:87-88](), [product-mini/platforms/windows/main.c:155-193]() |

```mermaid
graph TD
    A["main()"] --> B["print_help()"]
    A --> C["Parse Options"]
    C --> D["split_string()"]
    C --> E["Load Wasm File"]
    
    sub5["Code Entities"]
    style sub5 fill:none,stroke:none
```
Sources: [product-mini/platforms/posix/main.c:31-172](), [product-mini/platforms/windows/main.c:23-193]()

---

## Running Modes Selection
The CLI supports multiple execution engines determined by compile-time options and runtime arguments:
1. **Interpreter Mode (`--interp`)**: Uses stack-based instruction dispatch (`wasm_interp_classic` or `wasm_interp_fast`) [product-mini/platforms/posix/main.c:42-44]().
2. **Fast JIT (`--fast-jit`)**: Translates Wasm bytecodes into optimized native code via a lightweight compiler [product-mini/platforms/posix/main.c:45-47]().
3. **LLVM JIT (`--llvm-jit`)**: Invokes LLVM compilation pipelines inside the runtime wrapper [product-mini/platforms/posix/main.c:48-50]().
4. **Multi-Tier JIT (`--multi-tier-jit`)**: Dynamically shifts between interpretation and JIT compilation based on hot-spot counters [product-mini/platforms/posix/main.c:51-53]().

Sources: [product-mini/platforms/posix/main.c:31-121]()

---

## Module Execution and Dispatch Flow
Once the WebAssembly binary file is read into memory via file utilities, `iwasm` instantiates the module and invokes either `main` or a targeted export function.

### Execution Functions
- `app_instance_main`: Calls the Wasm module's `main` entry point with `app_argc` and `app_argv` [product-mini/platforms/posix/main.c:124-132](), [product-mini/platforms/windows/main.c:92-100]().
- `app_instance_func`: Looks up and invokes a user-specified function name via `wasm_application_execute_func` [product-mini/platforms/posix/main.c:134-142](), [product-mini/platforms/windows/main.c:102-110]().
- `app_instance_repl`: Provides an interactive REPL shell on Windows and POSIX platforms for iterative function testing [product-mini/platforms/windows/main.c:155-193]().

```mermaid
graph TD
    subgraph "Execution Flow"
    F["Module Instantiation"] --> G{"Run Mode"}
    G -->|"Default/--function"| H["app_instance_func()"]
    G -->|"No function specified"| I["app_instance_main()"]
    G -->|"--repl"| J["app_instance_repl()"]
    H --> K["wasm_application_execute_func()"]
    I --> L["wasm_application_execute_main()"]
    J --> K
    end
```
Sources: [product-mini/platforms/posix/main.c:124-142](), [product-mini/platforms/windows/main.c:92-193]()

---

# Page: Zephyr Product Integration

# Zephyr Product Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/shared/platform/zephyr/zephyr_time.c](core/shared/platform/zephyr/zephyr_time.c)
- [product-mini/platforms/zephyr/Dockerfile](product-mini/platforms/zephyr/Dockerfile)
- [product-mini/platforms/zephyr/README.md](product-mini/platforms/zephyr/README.md)
- [product-mini/platforms/zephyr/build_and_run.py](product-mini/platforms/zephyr/build_and_run.py)
- [product-mini/platforms/zephyr/cmake/bin_to_header.cmake](product-mini/platforms/zephyr/cmake/bin_to_header.cmake)
- [product-mini/platforms/zephyr/simple-file/CMakeLists.txt](product-mini/platforms/zephyr/simple-file/CMakeLists.txt)
- [product-mini/platforms/zephyr/simple-file/README.md](product-mini/platforms/zephyr/simple-file/README.md)
- [product-mini/platforms/zephyr/simple-file/prj.conf](product-mini/platforms/zephyr/simple-file/prj.conf)
- [product-mini/platforms/zephyr/simple-file/src/main.c](product-mini/platforms/zephyr/simple-file/src/main.c)
- [product-mini/platforms/zephyr/simple-file/wasm-app/CMakeLists.txt](product-mini/platforms/zephyr/simple-file/wasm-app/CMakeLists.txt)
- [product-mini/platforms/zephyr/simple-file/wasm-app/file.c](product-mini/platforms/zephyr/simple-file/wasm-app/file.c)
- [product-mini/platforms/zephyr/simple-http/CMakeLists.txt](product-mini/platforms/zephyr/simple-http/CMakeLists.txt)
- [product-mini/platforms/zephyr/simple-http/README.md](product-mini/platforms/zephyr/simple-http/README.md)
- [product-mini/platforms/zephyr/simple-http/prj.conf](product-mini/platforms/zephyr/simple-http/prj.conf)
- [product-mini/platforms/zephyr/simple-http/src/main.c](product-mini/platforms/zephyr/simple-http/src/main.c)
- [product-mini/platforms/zephyr/simple-http/wasm-app/CMakeLists.txt](product-mini/platforms/zephyr/simple-http/wasm-app/CMakeLists.txt)
- [product-mini/platforms/zephyr/simple-http/wasm-app/http_get.c](product-mini/platforms/zephyr/simple-http/wasm-app/http_get.c)
- [product-mini/platforms/zephyr/simple-http/zephyr_4.3_plus.conf](product-mini/platforms/zephyr/simple-http/zephyr_4.3_plus.conf)
- [product-mini/platforms/zephyr/simple/CMakeLists.txt](product-mini/platforms/zephyr/simple/CMakeLists.txt)
- [product-mini/platforms/zephyr/simple/README.md](product-mini/platforms/zephyr/simple/README.md)
- [product-mini/platforms/zephyr/simple/boards/nucleo_f767zi.conf](product-mini/platforms/zephyr/simple/boards/nucleo_f767zi.conf)
- [product-mini/platforms/zephyr/simple/boards/qemu_cortex_a53.conf](product-mini/platforms/zephyr/simple/boards/qemu_cortex_a53.conf)
- [product-mini/platforms/zephyr/simple/build_and_run.sh](product-mini/platforms/zephyr/simple/build_and_run.sh)
- [product-mini/platforms/zephyr/simple/prj.conf](product-mini/platforms/zephyr/simple/prj.conf)
- [product-mini/platforms/zephyr/simple/src/main.c](product-mini/platforms/zephyr/simple/src/main.c)
- [product-mini/platforms/zephyr/simple/wasm-app/CMakeLists.txt](product-mini/platforms/zephyr/simple/wasm-app/CMakeLists.txt)
- [product-mini/platforms/zephyr/simple/wasm-app/main.c](product-mini/platforms/zephyr/simple/wasm-app/main.c)
- [product-mini/platforms/zephyr/tests/common/runtime_user_workflow.c](product-mini/platforms/zephyr/tests/common/runtime_user_workflow.c)
- [product-mini/platforms/zephyr/tests/common/runtime_user_workflow.h](product-mini/platforms/zephyr/tests/common/runtime_user_workflow.h)
- [product-mini/platforms/zephyr/tests/common/wasm_fixtures.h](product-mini/platforms/zephyr/tests/common/wasm_fixtures.h)
- [product-mini/platforms/zephyr/tests/platform-api/CMakeLists.txt](product-mini/platforms/zephyr/tests/platform-api/CMakeLists.txt)
- [product-mini/platforms/zephyr/tests/platform-api/Kconfig](product-mini/platforms/zephyr/tests/platform-api/Kconfig)
- [product-mini/platforms/zephyr/tests/platform-api/prj.conf](product-mini/platforms/zephyr/tests/platform-api/prj.conf)
- [product-mini/platforms/zephyr/tests/platform-api/src/test_common.h](product-mini/platforms/zephyr/tests/platform-api/src/test_common.h)
- [product-mini/platforms/zephyr/tests/platform-api/src/test_memory.c](product-mini/platforms/zephyr/tests/platform-api/src/test_memory.c)
- [product-mini/platforms/zephyr/tests/platform-api/src/test_sync.c](product-mini/platforms/zephyr/tests/platform-api/src/test_sync.c)
- [product-mini/platforms/zephyr/tests/platform-api/src/test_thread.c](product-mini/platforms/zephyr/tests/platform-api/src/test_thread.c)
- [product-mini/platforms/zephyr/tests/platform-api/src/test_time.c](product-mini/platforms/zephyr/tests/platform-api/src/test_time.c)
- [product-mini/platforms/zephyr/tests/platform-api/testcase.yaml](product-mini/platforms/zephyr/tests/platform-api/testcase.yaml)
- [product-mini/platforms/zephyr/tests/runtime/CMakeLists.txt](product-mini/platforms/zephyr/tests/runtime/CMakeLists.txt)
- [product-mini/platforms/zephyr/tests/runtime/Kconfig](product-mini/platforms/zephyr/tests/runtime/Kconfig)
- [product-mini/platforms/zephyr/tests/runtime/prj.conf](product-mini/platforms/zephyr/tests/runtime/prj.conf)
- [product-mini/platforms/zephyr/tests/runtime/src/runtime_fixture.h](product-mini/platforms/zephyr/tests/runtime/src/runtime_fixture.h)
- [product-mini/platforms/zephyr/tests/runtime/src/test_runtime.c](product-mini/platforms/zephyr/tests/runtime/src/test_runtime.c)
- [product-mini/platforms/zephyr/tests/runtime/src/test_runtime_usermode.c](product-mini/platforms/zephyr/tests/runtime/src/test_runtime_usermode.c)
- [product-mini/platforms/zephyr/tests/runtime/testcase.yaml](product-mini/platforms/zephyr/tests/runtime/testcase.yaml)
- [product-mini/platforms/zephyr/tests/test_build_and_run.py](product-mini/platforms/zephyr/tests/test_build_and_run.py)
- [product-mini/platforms/zephyr/tests/usermode-faults/CMakeLists.txt](product-mini/platforms/zephyr/tests/usermode-faults/CMakeLists.txt)
- [product-mini/platforms/zephyr/tests/usermode-faults/Kconfig](product-mini/platforms/zephyr/tests/usermode-faults/Kconfig)
- [product-mini/platforms/zephyr/tests/usermode-faults/prj.conf](product-mini/platforms/zephyr/tests/usermode-faults/prj.conf)
- [product-mini/platforms/zephyr/tests/usermode-faults/src/expected_fault.c](product-mini/platforms/zephyr/tests/usermode-faults/src/expected_fault.c)
- [product-mini/platforms/zephyr/tests/usermode-faults/src/expected_fault.h](product-mini/platforms/zephyr/tests/usermode-faults/src/expected_fault.h)
- [product-mini/platforms/zephyr/tests/usermode-faults/src/fault_fixture.c](product-mini/platforms/zephyr/tests/usermode-faults/src/fault_fixture.c)
- [product-mini/platforms/zephyr/tests/usermode-faults/src/fault_fixture.h](product-mini/platforms/zephyr/tests/usermode-faults/src/fault_fixture.h)
- [product-mini/platforms/zephyr/user-mode/CMakeLists.txt](product-mini/platforms/zephyr/user-mode/CMakeLists.txt)
- [product-mini/platforms/zephyr/user-mode/README.md](product-mini/platforms/zephyr/user-mode/README.md)
- [product-mini/platforms/zephyr/user-mode/lib-wamr-zephyr/CMakeLists.txt](product-mini/platforms/zephyr/user-mode/lib-wamr-zephyr/CMakeLists.txt)
- [product-mini/platforms/zephyr/user-mode/lib-wamr-zephyr/wamr_lib.c](product-mini/platforms/zephyr/user-mode/lib-wamr-zephyr/wamr_lib.c)
- [product-mini/platforms/zephyr/user-mode/prj.conf](product-mini/platforms/zephyr/user-mode/prj.conf)
- [product-mini/platforms/zephyr/user-mode/src/main.c](product-mini/platforms/zephyr/user-mode/src/main.c)
- [product-mini/platforms/zephyr/west.yml](product-mini/platforms/zephyr/west.yml)

</details>



## Purpose and Scope

This page documents the integration of the WebAssembly Micro Runtime (WAMR) with the [Zephyr](https://www.zephyrproject.org/) real-time operating system (RTOS). It covers the Zephyr module layout, sample applications (`simple`, `simple-http`, `simple-file`), the user-mode execution model with memory isolation (`lib-wamr-zephyr`), build automation scripts (`build_and_run.py`), and test suite orchestration using Zephyr's `twister` tool (`tests/runtime`, `tests/platform-api`, `tests/usermode-faults`).

---

## 1. Zephyr Integration Architecture and Workspace Layout

WAMR is packaged as a standard Zephyr module, enabling applications to include the runtime by declaring dependency flags in Kconfig (`[product-mini/platforms/zephyr/README.md:1-8]()`). The Zephyr workspace follows a manifest repository structure using `west` where WAMR is fetched as an external module or pointed to via local paths (`[product-mini/platforms/zephyr/README.md:84-110]()`).

```mermaid
graph TD
    subgraph "Workspace Root"
        WestConfig[".west/config"]
        ZephyrBase["zephyr/"]
        ZephyrSdk["zephyr-sdk/"]
        Modules["modules/"]
        App["application/"]
    end

    subgraph "Modules Directory"
        LittleFS["modules/fs/littlefs"]
        WAMRMod["modules/wasm-micro-runtime"]
    end

    subgraph "WAMR Module"
        ModuleYml["zephyr/module.yml"]
        KConfig["zephyr/Kconfig"]
        CMakeZephyr["zephyr/CMakeLists.txt"]
    end

    subgraph "Application Directory"
        AppWest["west.yml"]
        SampleDir["<sample>/"]
        SampleCMake["CMakeLists.txt"]
        SamplePrj["prj.conf"]
        SampleMain["src/main.c"]
    end

    Modules --> WAMRMod
    WAMRMod --> ModuleYml
    WAMRMod --> KConfig
    WAMRMod --> CMakeZephyr
    App --> SampleDir
    SampleDir --> SampleCMake
    SampleDir --> SamplePrj
    SampleDir --> SampleMain

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Zephyr Workspace and Module Layout Mapping.*

**Sources:** `[product-mini/platforms/zephyr/README.md:84-110]()`

---

## 2. Zephyr Samples: Simple, HTTP, and File

The Zephyr platform port provides several sample applications demonstrating different runtime capabilities:
- **`simple`**: Runs a minimal Wasm module compiled via `wasi-sdk`, embedded into the Zephyr image as a C byte array (`[product-mini/platforms/zephyr/README.md:10-18](), [product-mini/platforms/zephyr/simple/src/main.c:97-180]()`).
- **`simple-http`**: Demonstrates WASI socket integration mapped onto Zephyr network sockets (`[product-mini/platforms/zephyr/README.md:10-18](), [product-mini/platforms/zephyr/simple-http/prj.conf:1-75]()`).
- **`simple-file`**: Demonstrates WASI file system operations backed by Zephyr file system APIs (`[product-mini/platforms/zephyr/README.md:10-18]()`).

In the `simple` sample, `iwasm_main` initializes the WAMR heap and runtime environment, loads the module from `wasm_test_file`, instantiates it, and invokes its entry point function (`[product-mini/platforms/zephyr/simple/src/main.c:97-180]()`).

```mermaid
sequenceDiagram
    participant Main as "main (Zephyr Thread)"
    participant WAMRInit as "wasm_runtime_full_init"
    participant Loader as "wasm_runtime_load"
    participant Inst as "wasm_runtime_instantiate"
    participant Exec as "app_instance_main"

    Main->>WAMRInit: "Initialize RuntimeInitArgs & Pool"
    WAMRInit-->>Main: "Runtime Ready"
    Main->>Loader: "Load wasm_test_file buffer"
    Loader-->>Main: "wasm_module_t"
    Main->>Inst: "wasm_runtime_instantiate (Stack/Heap)"
    Inst-->>Main: "wasm_module_inst_t"
    Main->>Exec: "app_instance_main(module_inst)"
    Exec->>Exec: "wasm_runtime_lookup_function('main')"
    Exec->>Exec: "wasm_runtime_create_exec_env()"
    Exec->>Exec: "wasm_runtime_call_wasm()"
    Exec-->>Main: "Exit Code / Status"
    Main->>Inst: "wasm_runtime_deinstantiate()"
    Main->>WAMRInit: "wasm_runtime_destroy()"
```
*Figure 2: Execution Flow in the Zephyr `simple` Sample.*

**Sources:** `[product-mini/platforms/zephyr/README.md:10-18]()`, `[product-mini/platforms/zephyr/simple/src/main.c:97-180]()`, `[product-mini/platforms/zephyr/simple-http/prj.conf:1-75]()`

---

## 3. Zephyr User-Mode Integration and Memory Partitions

To support secure execution, WAMR can run inside a Zephyr user-mode thread (`[product-mini/platforms/zephyr/user-mode/lib-wamr-zephyr/CMakeLists.txt:1-121]()`). The library `wamr_lib` is assigned to a specific memory partition (`wamr_partition`) to isolate runtime allocations, global heaps, and loaded bytecode from kernel memory spaces (`[product-mini/platforms/zephyr/user-mode/lib-wamr-zephyr/CMakeLists.txt:57-86]()`).

```mermaid
graph TD
    subgraph "Zephyr Kernel Space"
        KernelData["Kernel Structures & Drivers"]
    end

    subgraph "Memory Domain: wamr_domain"
        subgraph "Partition: wamr_partition"
            LibWAMR["wamr_lib (Static/Global Data)"]
            HeapBuf["Global Heap Pool (small_pool / global_heap_buf)"]
            RuntimeStruct["struct loaded_runtime / user_runtime"]
        end
    end

    subgraph "User-Mode Thread Execution"
        ThreadCreate["k_thread_create(..., K_USER)"]
        DomainAdd["k_mem_domain_add_thread(&wamr_domain, tid)"]
        WorkerEntry["valid_worker() -> run_add_lifecycle()"]
    end

    ThreadCreate --> DomainAdd
    DomainAdd --> WorkerEntry
    WorkerEntry --> RuntimeStruct
    RuntimeStruct --> HeapBuf
    RuntimeStruct --> LibWAMR

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 3: Zephyr User-Mode Thread Isolation and Memory Domains.*

**Sources:** `[product-mini/platforms/zephyr/user-mode/lib-wamr-zephyr/CMakeLists.txt:57-86]()`, `[product-mini/platforms/zephyr/tests/runtime/src/test_runtime_usermode.c:35-210]()`

---

## 4. Build Automation and Twister Test Suites

Build operations and automated simulation tests are managed by `build_and_run.py`, which coordinates Docker container environments, `west` workspace configurations, and Zephyr's `twister` test runner (`[product-mini/platforms/zephyr/build_and_run.py:6-66]()`).

Test suites located under `tests/` validate runtime APIs, platform abstractions, and usermode fault isolation:
- **`tests/runtime`**: Verifies core lifecycle management, instantiations, and user-mode execution boundaries (`[product-mini/platforms/zephyr/tests/runtime/src/test_runtime_usermode.c:1-210]()`).
- **`tests/platform-api`**: Validates underlying OS abstraction functions (threading, synchronization, memory mapping, clocks).
- **`tests/usermode-faults`**: Asserts proper fault trapping and recovery when user-mode sandboxes violate memory access rights.

**Sources:** `[product-mini/platforms/zephyr/README.md:21-55]()`, `[product-mini/platforms/zephyr/build_and_run.py:6-66]()`, `[product-mini/platforms/zephyr/tests/runtime/src/test_runtime_usermode.c:1-210]()`, `[product-mini/platforms/zephyr/tests/test_build_and_run.py:21-36]()`

---

# Page: wamr-sdk and wamr-wasi-extensions

# wamr-sdk and wamr-wasi-extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/embed_wamr.md](doc/embed_wamr.md)
- [doc/embed_wamr_spawn_api.md](doc/embed_wamr_spawn_api.md)
- [wamr-sdk/README.md](wamr-sdk/README.md)
- [wamr-wasi-extensions/build_libs.sh](wamr-wasi-extensions/build_libs.sh)
- [wamr-wasi-extensions/build_samples.sh](wamr-wasi-extensions/build_samples.sh)
- [wamr-wasi-extensions/samples/nn-cli/CMakeLists.txt](wamr-wasi-extensions/samples/nn-cli/CMakeLists.txt)
- [wamr-wasi-extensions/samples/nn-cli/fileio.c](wamr-wasi-extensions/samples/nn-cli/fileio.c)
- [wamr-wasi-extensions/samples/nn-cli/fileio.h](wamr-wasi-extensions/samples/nn-cli/fileio.h)
- [wamr-wasi-extensions/samples/nn-cli/main.c](wamr-wasi-extensions/samples/nn-cli/main.c)
- [wamr-wasi-extensions/samples/nn-cli/map.c](wamr-wasi-extensions/samples/nn-cli/map.c)
- [wamr-wasi-extensions/samples/nn-cli/map.h](wamr-wasi-extensions/samples/nn-cli/map.h)
- [wamr-wasi-extensions/test.sh](wamr-wasi-extensions/test.sh)

</details>



This page covers the architecture, build workflows, and integration details of `wamr-sdk` and `wamr-wasi-extensions`. The SDK provides sysroot headers and libraries tailored for building lightweight WebAssembly applications targeting WAMR's built-in runtimes, while `wamr-wasi-extensions` packages advanced, extended WASI-compatible interfaces (such as `wasi-nn` and networking socket APIs) for consumption via standard toolchains like `wasi-sdk`.

---

## 1. wamr-sdk Architecture and Sysroot

The `wamr-sdk` directory historically provided a complete toolchain sysroot for compiling WebAssembly applications designed to run inside WAMR, particularly supporting `libc-builtin` configurations. Parts of `wamr-sdk` have been migrated to external repositories such as `wamr-app-framework`, retaining essential headers required by Wasm applications directly within the WAMR repository ecosystem.

```
[wamr-sdk/README.md:1-3]()
```

For applications utilizing built-in libraries (`libc-builtin`), the SDK provides simplified headers that bypass full WASI dependency trees, making it suitable for resource-constrained microcontrollers and embedded RTOS environments.

### Diagram: SDK Sysroot and Compilation Target
```mermaid
graph TD
    subgraph "SDK & Toolchain Space"
    WasmApp["Wasm Source Application"] --> ClangCompiler["Clang / wasi-sdk Compiler"]
    WamrSdk["wamr-sdk sysroot / headers"] --> ClangCompiler
    WasiSdk["WASI SDK toolchain.cmake"] --> ClangCompiler
    end
    ClangCompiler --> WasmBinary["Compiled .wasm Binary"]

    classDef default stroke:#000,fill:none;
```
*Sources: [wamr-sdk/README.md:1-3](), [doc/embed_wamr.md:10-32]()*

---

## 2. wamr-wasi-extensions Framework

`wamr-wasi-extensions` provides packaging and build infrastructure for non-standard or emerging WASI proposals and extensions that are not yet part of the stable WASI core specification, or which require specific host-side integrations in WAMR. 

Key extension components include:
* **`wasi-nn`**: Machine learning inference bindings (`wasi_ephemeral_nn`), enabling Wasm modules to load neural network graphs, initialize execution contexts, and evaluate tensors [wamr-wasi-extensions/samples/nn-cli/main.c:18-129]().
* **Socket Extensions**: Extended socket operations for TCP, UDP, and name resolution (`nslookup`), leveraging pthread-enabled WASI SDK variants [wamr-wasi-extensions/build_samples.sh:23-33]().

### Extension Libraries Packaging Flow
The libraries are built using CMake combined with the `wasi-sdk` toolchain file, configuring installation prefixes to package header files and static/shared libraries for downstream consumer applications [wamr-wasi-extensions/build_libs.sh:9-15]().

### Diagram: Extension Library Integration
```mermaid
graph TD
    subgraph "Code Entity Space"
    BuildLibsScript["wamr-wasi-extensions/build_libs.sh"] --> CMakeLib["CMake Toolchain wasi-sdk.cmake"]
    CMakeLib --> InstallPrefix["Install Prefix /tmp/wamr"]
    InstallPrefix --> FindPackage["find_package(wamr-wasi-nn)"]
    FindPackage --> TargetLink["target_link_libraries(nn-cli wamr-wasi-nn)"]
    TargetLink --> MainApp["wamr-wasi-extensions/samples/nn-cli/main.c"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: [wamr-wasi-extensions/build_libs.sh:9-15](), [wamr-wasi-extensions/samples/nn-cli/CMakeLists.txt:1-12](), [wamr-wasi-extensions/samples/nn-cli/main.c:18-129]()*

---

## 3. Build and Test Pipelines

The extension subsystem provides automation scripts to compile both the extension libraries and reference sample workloads. 

### Orchestration Scripts
* **`test.sh`**: The top-level test orchestrator which initializes the installation prefix (defaulting to `/tmp/wamr`) and sequentially invokes library builds and sample builds [wamr-wasi-extensions/test.sh:8-11]().
* **`build_libs.sh`**: Configures the CMake project with `-DCMAKE_TOOLCHAIN_FILE=${WASI_SDK}/share/cmake/wasi-sdk.cmake` and performs an install target build [wamr-wasi-extensions/build_libs.sh:11-15]().
* **`build_samples.sh`**: Compiles various sample applications including neural network CLI tools and network utilities using standard or pthread-enabled WASI SDK toolchain files [wamr-wasi-extensions/build_samples.sh:11-33]().

### Diagram: Test Script Execution Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
    TestScript["wamr-wasi-extensions/test.sh"] --> BuildLibs["wamr-wasi-extensions/build_libs.sh"]
    TestScript --> BuildSamples["wamr-wasi-extensions/build_samples.sh"]
    BuildLibs --> CMakeConfigure["cmake -B build-lib -DCMAKE_TOOLCHAIN_FILE=wasi-sdk.cmake"]
    BuildSamples --> BuildNN["samples/nn and samples/nn-cli"]
    BuildSamples --> BuildSocket["samples/socket-nslookup and samples/socket-tcp-udp"]
    end

    classDef default stroke:#000,fill:none;
```
*Sources: [wamr-wasi-extensions/test.sh:8-11](), [wamr-wasi-extensions/build_libs.sh:11-15](), [wamr-wasi-extensions/build_samples.sh:11-33]()*

---

## 4. Sample Applications & Integration

Sample applications within `wamr-wasi-extensions/samples/` demonstrate how Wasm apps interact with host extensions. For instance, the `nn-cli` sample utilizes `wasi_ephemeral_nn` APIs to parse CLI arguments, map model graph files, set up input tensors, and execute inference [wamr-wasi-extensions/samples/nn-cli/main.c:27-129]().

```c
wasi_ephemeral_nn_error nnret;
wasi_ephemeral_nn_graph g;
nnret = wasi_ephemeral_nn_load(builders, nbuilders, encoding, target, &g);
```
*Sources: [wamr-wasi-extensions/samples/nn-cli/main.c:116-117](), [wamr-wasi-extensions/samples/nn-cli/CMakeLists.txt:10-12]()*

---

# Page: Samples and Example Workloads

# Samples and Example Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)
- [samples/custom-section/.gitignore](samples/custom-section/.gitignore)
- [samples/custom-section/CMakeLists.txt](samples/custom-section/CMakeLists.txt)
- [samples/custom-section/README.md](samples/custom-section/README.md)
- [samples/custom-section/src/native_impl.c](samples/custom-section/src/native_impl.c)

</details>



The `samples/` directory provides standalone, self-contained example projects demonstrating how to embed the WebAssembly Micro Runtime (WAMR) API, configure `iwasm`, implement custom native libraries, use threading and sockets, and compile complex real-world workloads [samples/README.md:1-5](). 

Each sample functions as an independent CMake project that builds both a host embedding binary and its target Wasm application [samples/README.md:3-5](). Wasm applications are compiled in isolated standalone CMake sub-projects (`wasm-apps/CMakeLists.txt`) driven by helper macros such as `samples_build_wasm_app()` in `samples/samples_common.cmake` [samples/README.md:39-67]().

```mermaid
graph TD
    A["RootSamplesDir"] --> B["samples/README.md"]
    A --> C["samples/samples_common.cmake"]
    C --> D["samples_build_wasm_app()"]
    D --> E["wasm-apps/CMakeLists.txt"]
    E --> F["Wasm Bytecode / AOT Binary"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [samples/README.md:1-67]()*

## Embedding Samples

Embedding samples illustrate the core runtime lifecycle operations—such as module loading, instantiation, function invocation, custom sections, instance contexts, and memory management—using `wasm_export.h` [samples/README.md:11-31]().

For detailed implementations of basic embedding, native libraries, multi-module loading, instance contexts (`wasm_runtime_get_module_inst`), shared heaps, termination semantics, and native stack overflow protection, see [Embedding Samples](#8.1).

As an example of custom embedding capabilities, the `custom-section` sample demonstrates embedding read-only binary payloads into Wasm custom sections. The host resolves section identifiers using `wasm_runtime_get_custom_section()` without duplicating data on the Wasm linear heap [samples/custom-section/README.md:23-34]().

```mermaid
graph TD
    subgraph "Host Embedding"
        A["custom_section (main.c)"] -->|calls| B["get_custom_section_handle (native_impl.c)"]
        B -->|invokes| C["wasm_runtime_get_custom_section()"]
        C -->|returns payload| D["CustomSectionHandle[]"]
    end
    subgraph "Wasm Module"
        E[".custom_section.demo"] -->|emitted as| F["Wasm Custom Section 'demo'"]
    end
    C -.->|reads from| F

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [samples/custom-section/README.md:1-35](), [samples/custom-section/src/native_impl.c:27-68]()*

Sources: [samples/README.md:11-31](), [samples/custom-section/README.md:1-62](), [samples/custom-section/src/native_impl.c:1-95]()

## Threading and Socket Samples

Threading and networking samples exercise WAMR's concurrency and I/O primitives. They demonstrate POSIX thread interoperability inside Wasm instances, `wasi-threads` (`thread-spawn`) support, and non-blocking TCP/UDP socket interactions [samples/README.md:16-30]().

For detailed code structures involving multi-threading, mutex/condition variables, spawn-thread primitives, and WASI socket APIs, see [Threading and Socket Samples](#8.2).

Sources: [samples/README.md:16-30]()

## Real-world Workloads

The `samples/workload/` directory holds integration recipes and build scripts for complex, compute-intensive workloads ported to WebAssembly via WAMR [samples/README.md:37](). These include machine learning runtimes and high-performance libraries like XNNPACK, TensorFlow Lite, BWA (Burrows-Wheeler Aligner), meshoptimizer, and `wasm-av1` [samples/README.md:37]().

For step-by-step build configurations, sysroot setups, and execution parameters for these complex packages, see [Real-world Workloads](#8.3).

Sources: [samples/README.md:37]()

---

# Page: Embedding Samples

# Embedding Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/lib-pthread/lib_pthread.cmake](core/iwasm/libraries/lib-pthread/lib_pthread.cmake)
- [samples/README.md](samples/README.md)
- [samples/basic/CMakeLists.txt](samples/basic/CMakeLists.txt)
- [samples/basic/README.md](samples/basic/README.md)
- [samples/basic/src/main.c](samples/basic/src/main.c)
- [samples/custom-section/.gitignore](samples/custom-section/.gitignore)
- [samples/custom-section/CMakeLists.txt](samples/custom-section/CMakeLists.txt)
- [samples/custom-section/README.md](samples/custom-section/README.md)
- [samples/custom-section/src/native_impl.c](samples/custom-section/src/native_impl.c)
- [samples/file/README.md](samples/file/README.md)
- [samples/file/src/main.c](samples/file/src/main.c)
- [samples/inst-context-threads/src/main.c](samples/inst-context-threads/src/main.c)
- [samples/inst-context/src/main.c](samples/inst-context/src/main.c)
- [samples/multi-module/CMakeLists.txt](samples/multi-module/CMakeLists.txt)
- [samples/multi-module/README.md](samples/multi-module/README.md)
- [samples/multi-thread/CMakeLists.txt](samples/multi-thread/CMakeLists.txt)
- [samples/multi-thread/wasm-apps/main.c](samples/multi-thread/wasm-apps/main.c)
- [samples/native-lib/CMakeLists.txt](samples/native-lib/CMakeLists.txt)
- [samples/native-lib/README.md](samples/native-lib/README.md)
- [samples/native-lib/test_add.c](samples/native-lib/test_add.c)
- [samples/native-lib/test_hello2.c](samples/native-lib/test_hello2.c)
- [samples/native-lib/test_sqrt.c](samples/native-lib/test_sqrt.c)
- [samples/native-stack-overflow/.gitignore](samples/native-stack-overflow/.gitignore)
- [samples/native-stack-overflow/CMakeLists.txt](samples/native-stack-overflow/CMakeLists.txt)
- [samples/native-stack-overflow/README.md](samples/native-stack-overflow/README.md)
- [samples/native-stack-overflow/src/main.c](samples/native-stack-overflow/src/main.c)
- [samples/native-stack-overflow/src/native_impl.c](samples/native-stack-overflow/src/native_impl.c)
- [samples/native-stack-overflow/wasm-apps/testapp.c](samples/native-stack-overflow/wasm-apps/testapp.c)
- [samples/ref-types/CMakeLists.txt](samples/ref-types/CMakeLists.txt)
- [samples/ref-types/src/hello.c](samples/ref-types/src/hello.c)
- [samples/spawn-thread/CMakeLists.txt](samples/spawn-thread/CMakeLists.txt)
- [samples/spawn-thread/src/main.c](samples/spawn-thread/src/main.c)
- [samples/wasm-c-api/CMakeLists.txt](samples/wasm-c-api/CMakeLists.txt)
- [samples/wasm-c-api/README.md](samples/wasm-c-api/README.md)

</details>



## Purpose and Scope

This document provides a comprehensive technical reference for the embedding samples located in the `samples/` directory of the WebAssembly Micro Runtime (WAMR) codebase. These samples illustrate how host applications integrate WAMR's core embedding API (`wasm_export.h`), manage lifecycle phases (initialization, loading, instantiation, execution, deinstantiation), register native functions, handle multi-module linking, configure instance contexts, share heaps, enforce termination semantics, and detect native stack overflows.

---

## 1. Basic Embedding (`samples/basic`)

The basic embedding sample demonstrates the foundational lifecycle of a WAMR embedder application. It initializes the WAMR runtime environment using `wasm_runtime_full_init()`, loads a binary WebAssembly file into a `wasm_module_t` structure, instantiates it into a `wasm_module_inst_t`, creates an execution environment (`wasm_exec_env_t`), looks up exported WebAssembly functions, passes arguments, and retrieves results [samples/basic/src/main.c:50-211]().

### Key Functions and Lifecycle Data Flow

```mermaid
graph TD
    A["Host Main Entry"] --> B["wasm_runtime_full_init"]
    B --> C["bh_read_file_to_buffer"]
    C --> D["wasm_runtime_load"]
    D --> E["wasm_runtime_instantiate"]
    E --> F["wasm_runtime_create_exec_env"]
    F --> G["wasm_runtime_lookup_function"]
    G --> H["wasm_runtime_call_wasm_a"]
    H --> I["wasm_runtime_deinstantiate"]
    I --> J["wasm_runtime_destroy"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `samples/basic/src/main.c` [samples/basic/src/main.c:50-216](), `samples/basic/CMakeLists.txt` [samples/basic/CMakeLists.txt:73-119]()*

The sample also registers native symbols (`NativeSymbol`) so that WebAssembly bytecode can invoke host-implemented functions (e.g., `intToStr`, `get_pow`, `calculate_native`) [samples/basic/src/main.c:94-108](). Memory passed between host and WAMR instance must be allocated from the WAMR instance space via `wasm_runtime_module_malloc()` rather than raw host pointers [samples/basic/src/main.c:189-190]().

*Sources: `samples/basic/src/main.c` [samples/basic/src/main.c:50-211](), `samples/basic/CMakeLists.txt` [samples/basic/CMakeLists.txt:1-119]()*

---

## 2. Native Library Registration (`samples/native-lib`)

The `native-lib` sample demonstrates how to package native extensions into dynamic shared libraries (`.so` on Linux, `.dylib` on macOS) and load them dynamically into the `iwasm` product runtime via the `--native-lib` command-line argument [samples/native-lib/README.md:1-59]().

### Native Library Interface Contract

Each native shared library must export a `get_native_lib()` function adhering to the following signature:

```c
uint32_t
get_native_lib(char **p_module_name, NativeSymbol **p_native_symbols)
{
    *p_module_name = "env";
    *p_native_symbols = native_symbols;
    return sizeof(native_symbols) / sizeof(NativeSymbol);
}
```
*Sources: `samples/native-lib/README.md` [samples/native-lib/README.md:1-31]()*

The runtime (`libiwasm`) is built as a shared library (`add_library(libiwasm SHARED ...)`) so that external native library plugins (such as `test_hello2.c`) can link directly against internal WAMR APIs and access `wasm_module_inst_t` pointers at runtime [samples/native-lib/CMakeLists.txt:60-88]().

```mermaid
graph TD
    A["iwasm CLI Entrypoint"] -->|"--native-lib=libtest_add.so"| B["os_load_native_lib"]
    B --> C["dlsym: get_native_lib"]
    C --> D["wasm_native_register_natives"]
    D --> E["Wasm Execution Engine"]
    E -->|"Import Resolution"| F["Native Symbol Table"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Sources: `samples/native-lib/README.md` [samples/native-lib/README.md:1-84](), `samples/native-lib/CMakeLists.txt` [samples/native-lib/CMakeLists.txt:60-115]()*

*Sources: `samples/native-lib/README.md` [samples/native-lib/README.md:1-84](), `samples/native-lib/CMakeLists.txt` [samples/native-lib/CMakeLists.txt:56-115]()*

---

## 3. Multi-Module Linking (`samples/multi-module`)

The `multi-module` sample demonstrates load-time dynamic linking where multiple WebAssembly modules (`mA.wasm`, `mB.wasm`, `mC.wasm`) are loaded and linked together, enabling cross-module function calls (e.g., module `mC` calling functions exported by `mB` and `mA`) [samples/multi-module/CMakeLists.txt:80-118]().

### Compilation and Linking Data Flow

- The host application uses multi-module utility functions located in `src/utils/multi_module_utils.c` to register loaded modules into a module registry context [samples/multi-module/CMakeLists.txt:122-124]().
- `WAMR_BUILD_MULTI_MODULE` must be defined to `1` in the build configuration to enable module registry lookups and symbol resolution across instance boundaries [samples/multi-module/CMakeLists.txt:64]().

*Sources: `samples/multi-module/CMakeLists.txt` [samples/multi-module/CMakeLists.txt:1-152]()*

---

## 4. Instance Context and Shared Heap Samples (`samples/inst-context`, `samples/shared-heap`)

### Instance Context (`samples/inst-context`)
The instance context sample demonstrates associating custom user-defined data structures with a specific `wasm_module_inst_t`. This acts as a thread-local or instance-local storage mechanism accessible from native wrapper functions via execution environment parameters (`wasm_exec_env_t`).

### Shared Heap (`samples/shared-heap`)
The shared heap sample showcases how multiple WebAssembly module instances can share a common memory heap space, allowing direct pointer passing and zero-copy data exchange across instance boundaries.

*Sources: `samples/README.md` [samples/README.md:14-25]()*

---

## 5. Termination Semantics (`samples/terminate`)

The `terminate` sample tests asynchronous or forced execution termination using `wasm_runtime_terminate()`. When multiple instances or threads execute concurrently, the host can trigger termination on a target `wasm_exec_env_t` or `wasm_module_inst_t`, causing running WAMR loops to safely unwind, abort execution, and return control back to the host embedding layer without crashing the host process.

*Sources: `samples/README.md` [samples/README.md:27-28]()*

---

## 6. Native Stack Overflow Detection (`samples/native-stack-overflow`)

The `native-stack-overflow` sample demonstrates how WAMR detects stack overflows when native functions called from WebAssembly consume excessive host stack space. It exercises hardware-based bound checks using guard pages and stack boundaries [samples/native-stack-overflow/src/main.c:23-49]().

### Stack Boundary and Canary Verification

```c
void *
canary_addr()
{
    uint8_t *p = os_thread_get_stack_boundary();
#if defined(OS_ENABLE_HW_BOUND_CHECK) && WASM_DISABLE_STACK_HW_BOUND_CHECK == 0
    uint32_t page_size = os_getpagesize();
    uint32_t guard_page_count = STACK_OVERFLOW_CHECK_GUARD_PAGE_COUNT;
    return p + page_size * guard_page_count;
#else
    return p;
#endif
}
```
*Sources: `samples/native-stack-overflow/src/main.c` [samples/native-stack-overflow/src/main.c:23-34]()*

The sample iterates through varying stack depths to test boundary limits, verifies canary values (`0xaabbccdd`) to detect silent stack overruns, and ensures that exceptions are properly reported via `wasm_runtime_get_exception()` [samples/native-stack-overflow/src/main.c:36-173]().

*Sources: `samples/native-stack-overflow/src/main.c` [samples/native-stack-overflow/src/main.c:1-217]()*

---

# Page: Threading and Socket Samples

# Threading and Socket Samples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/lib-wasi-threads/test/common.h](core/iwasm/libraries/lib-wasi-threads/test/common.h)
- [core/iwasm/libraries/lib-wasi-threads/test/create_threads_until_limit.c](core/iwasm/libraries/lib-wasi-threads/test/create_threads_until_limit.c)
- [core/iwasm/libraries/lib-wasi-threads/test/global_atomic.c](core/iwasm/libraries/lib-wasi-threads/test/global_atomic.c)
- [core/iwasm/libraries/lib-wasi-threads/test/global_lock.c](core/iwasm/libraries/lib-wasi-threads/test/global_lock.c)
- [core/iwasm/libraries/lib-wasi-threads/test/sync_primitives.h](core/iwasm/libraries/lib-wasi-threads/test/sync_primitives.h)
- [core/iwasm/libraries/lib-wasi-threads/test/trap_after_main_thread_finishes.c](core/iwasm/libraries/lib-wasi-threads/test/trap_after_main_thread_finishes.c)
- [core/iwasm/libraries/lib-wasi-threads/test/update_shared_data_and_alloc_heap.c](core/iwasm/libraries/lib-wasi-threads/test/update_shared_data_and_alloc_heap.c)
- [samples/multi-thread/wasm-apps/CMakeLists.txt](samples/multi-thread/wasm-apps/CMakeLists.txt)
- [samples/socket-api/CMakeLists.txt](samples/socket-api/CMakeLists.txt)
- [samples/socket-api/README.md](samples/socket-api/README.md)
- [samples/socket-api/wasm-src/CMakeLists.txt](samples/socket-api/wasm-src/CMakeLists.txt)
- [samples/socket-api/wasm-src/send_recv.c](samples/socket-api/wasm-src/send_recv.c)
- [samples/spawn-thread/wasm-apps/CMakeLists.txt](samples/spawn-thread/wasm-apps/CMakeLists.txt)
- [samples/spawn-thread/wasm-apps/sum.c](samples/spawn-thread/wasm-apps/sum.c)
- [samples/wasi-threads/wasm-apps/no_pthread.c](samples/wasi-threads/wasm-apps/no_pthread.c)
- [samples/wasi-threads/wasm-apps/wasi_thread_start.h](samples/wasi-threads/wasm-apps/wasi_thread_start.h)
- [samples/workload/CMakeLists.txt](samples/workload/CMakeLists.txt)

</details>



## Purpose and Scope

This section covers the sample applications and integration test workloads located under the `samples/` directory of the WAMR repository that demonstrate concurrent execution, thread management, and networking capabilities. Specifically, it examines multi-threading (`samples/multi-thread`), custom thread spawning (`samples/spawn-thread`), low-level WASI-threads proposal compliance (`samples/wasi-threads` and `core/iwasm/libraries/lib-wasi-threads`), and full-featured network communication (`samples/socket-api`). These samples illustrate how WAMR supports POSIX threads (`lib-pthread`), linear memory sharing, atomic instructions, and socket system calls inside WebAssembly modules running on `iwasm`.

Sources: `samples/socket-api/README.md` [samples/socket-api/README.md:1-220](), `samples/multi-thread/wasm-apps/CMakeLists.txt` [samples/multi-thread/wasm-apps/CMakeLists.txt:1-38]()

---

## 8.2.1 Multi-Threading and Spawn-Thread Workloads

The `multi-thread` and `spawn-thread` sample applications demonstrate how WAMR handles shared-memory multithreading using standard threading constructs compiled with the WASI SDK or `libc-builtin-sysroot`. 

### Implementation and Build Configuration

The `multi-thread` sample compiles multiple WebAssembly binaries (`test.wasm`, `main_thread_exception.wasm`, `main_global_atomic.wasm`) using Clang with `-pthread` and `-nostdlib` flags [samples/multi-thread/wasm-apps/CMakeLists.txt:18-32](). Shared memory configuration is explicitly passed to the linker via `--shared-memory` and `--max-memory=131072` [samples/multi-thread/wasm-apps/CMakeLists.txt:24]().

Similarly, the `spawn-thread` sample compiles `test.wasm` from `sum.c` [samples/spawn-thread/wasm-apps/CMakeLists.txt:18-31](), exporting specific functions like `sum` and `return_bss` [samples/spawn-thread/wasm-apps/CMakeLists.txt:26-27](). It relies on the `libc-builtin-sysroot` defined symbols file [samples/spawn-thread/wasm-apps/CMakeLists.txt:31]().

### Diagram: Multi-Thread & Spawn-Thread Compilation and Execution Pipeline

```mermaid
graph TD
    sub0["CMake Build System"] -->|"Invokes Clang"| sub1["samples/multi-thread/wasm-apps/CMakeLists.txt"]
    sub1 -->|"Outputs"| sub2["test.wasm"]
    sub1 -->|"Outputs"| sub3["main_thread_exception.wasm"]
    sub0 -->|"Invokes Clang"| sub4["samples/spawn-thread/wasm-apps/CMakeLists.txt"]
    sub4 -->|"Outputs"| sub5["test.wasm (sum.c)"]
    sub2 -->|"Executed by"| sub6["product-mini/platforms/linux/main.c (iwasm)"]
    sub5 -->|"Executed by"| sub6
    sub6 -->|"Manages via"| sub7["core/iwasm/include/wasm_exec_env.h"]
```
Sources: `samples/multi-thread/wasm-apps/CMakeLists.txt` [samples/multi-thread/wasm-apps/CMakeLists.txt:1-38](), `samples/spawn-thread/wasm-apps/CMakeLists.txt` [samples/spawn-thread/wasm-apps/CMakeLists.txt:1-33]()

---

## 8.2.2 WASI-Threads and Low-Level Concurrency

The `wasi-threads` implementation and associated tests (`core/iwasm/libraries/lib-wasi-threads`) showcase how threads are spawned directly via the `__wasi_thread_spawn` API without relying on traditional POSIX pthreads wrappers, or by integrating with lower-level entry points.

### Core Primitives and Entry Points

Applications targeting `wasi-threads` define a start function `__wasi_thread_start_C` which acts as the entry point for newly spawned threads [samples/wasi-threads/wasm-apps/no_pthread.c:25-38](). Thread synchronization utilizes atomic builtins such as `__builtin_wasm_memory_atomic_wait32` and `__builtin_wasm_memory_atomic_notify` [samples/wasi-threads/wasm-apps/no_pthread.c:37-55]().

Heap allocation and shared data updates across multiple threads are validated in test applications like `update_shared_data_and_alloc_heap.c`, where threads concurrently increment a shared counter using atomic fetch-and-add instructions (`__atomic_fetch_add`) [core/iwasm/libraries/lib-wasi-threads/test/update_shared_data_and_alloc_heap.c:42]() while coordinating with mutexes [core/iwasm/libraries/lib-wasi-threads/test/update_shared_data_and_alloc_heap.c:58]().

### Diagram: WASI-Threads Spawning and Synchronization Flow

```mermaid
sequenceDiagram
    participant Main as "main() [no_pthread.c]"
    participant Runtime as "lib-wasi-threads [iwasm]"
    participant NewThread as "__wasi_thread_start_C() [no_pthread.c]"

    Main->>Runtime: "__wasi_thread_spawn(&data)"
    Runtime->>NewThread: "Spawn execution environment & invoke entry"
    NewThread->>NewThread: "Perform atomic update (__atomic_store_n)"
    NewThread->>Runtime: "__builtin_wasm_memory_atomic_notify(&data.th_ready, 1)"
    Runtime-->>Main: "Wake up waiting thread"
    Main->>Main: "__builtin_wasm_memory_atomic_wait32() returns"
```
Sources: `samples/wasi-threads/wasm-apps/no_pthread.c` [samples/wasi-threads/wasm-apps/no_pthread.c:25-68](), `core/iwasm/libraries/lib-wasi-threads/test/update_shared_data_and_alloc_heap.c` [core/iwasm/libraries/lib-wasi-threads/test/update_shared_data_and_alloc_heap.c:36-48]()

---

## 8.2.3 Socket API and Network Applications

The `samples/socket-api` directory provides comprehensive networking samples demonstrating TCP clients/servers, UDP communication, DNS resolution (`addr_resolve`), multicast messaging, socket options (`socket_opts`), and threaded socket send/receive pipelines (`send_recv`) [samples/socket-api/README.md:23-29]().

### Implementation of Threaded Socket Operations

In `samples/socket-api/wasm-src/send_recv.c`, a single WebAssembly module spawns two threads: one acting as a TCP server (`run_as_server`) and the other as a client (`run_as_client`) communicating over the loopback interface (`127.0.0.1:1234`) [samples/socket-api/wasm-src/send_recv.c:25-178]().

1. **Server Initialization**: The server thread creates an IPv4 socket (`socket(AF_INET, SOCK_STREAM, 0)`), binds to `INADDR_LOOPBACK` on port `1234`, listens for connections, and signals readiness via POSIX condition variables (`pthread_cond_signal`) [samples/socket-api/wasm-src/send_recv.c:49-92]().
2. **Client Connection**: The client thread waits on the condition variable, connects to the server socket, and receives data payloads using `recvmsg` [samples/socket-api/wasm-src/send_recv.c:130-162]().
3. **WASI Socket Extension**: When compiled for WASI, it incorporates headers from `<wasi_socket_ext.h>` [samples/socket-api/wasm-src/send_recv.c:16-17]() and links against `socket_wasi_ext` [samples/socket-api/wasm-src/CMakeLists.txt:26]().

### Diagram: Socket API Sample Architecture and Component Interaction

```mermaid
graph TD
    sub0["samples/socket-api/CMakeLists.txt"] -->|"Builds Target"| sub1["iwasm (product-mini/platforms/linux/main.c)"]
    sub0 -->|"Builds Wasm via ExternalProject"| sub2["samples/socket-api/wasm-src/CMakeLists.txt"]
    sub2 -->|"Produces"| sub3["send_recv.wasm"]
    sub2 -->|"Produces"| sub4["tcp_server.wasm & tcp_client.wasm"]
    sub3 -->|"Executes Thread 1"| sub5["run_as_server() [send_recv.c]"]
    sub3 -->|"Executes Thread 2"| sub6["run_as_client() [send_recv.c]"]
    sub5 -->|"bind() / listen() / accept()"| sub7["core/iwasm/libraries/lib-socket/lib_socket_wasi.c"]
    sub6 -->|"connect() / recvmsg()"| sub7
    sub7 -->|"Platform OS Calls"| sub8["OS Network Stack / POSIX Sockets"]
```
Sources: `samples/socket-api/CMakeLists.txt` [samples/socket-api/CMakeLists.txt:26-48](), `samples/socket-api/wasm-src/send_recv.c` [samples/socket-api/wasm-src/send_recv.c:25-178](), `samples/socket-api/wasm-src/CMakeLists.txt` [samples/socket-api/wasm-src/CMakeLists.txt:13-35]()

---

# Page: Real-world Workloads

# Real-world Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c](core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c)
- [samples/workload/README.md](samples/workload/README.md)
- [samples/workload/XNNPACK/CMakeLists.txt](samples/workload/XNNPACK/CMakeLists.txt)
- [samples/workload/XNNPACK/README.md](samples/workload/XNNPACK/README.md)
- [samples/workload/XNNPACK/xnnpack.patch](samples/workload/XNNPACK/xnnpack.patch)
- [samples/workload/bwa/CMakeLists.bwa_wasm.txt](samples/workload/bwa/CMakeLists.bwa_wasm.txt)
- [samples/workload/bwa/CMakeLists.txt](samples/workload/bwa/CMakeLists.txt)
- [samples/workload/bwa/README.md](samples/workload/bwa/README.md)
- [samples/workload/meshoptimizer/CMakeLists.txt](samples/workload/meshoptimizer/CMakeLists.txt)
- [samples/workload/meshoptimizer/README.md](samples/workload/meshoptimizer/README.md)
- [samples/workload/meshoptimizer/codecbench.patch](samples/workload/meshoptimizer/codecbench.patch)
- [samples/workload/preparation.sh](samples/workload/preparation.sh)
- [samples/workload/tensorflow/README.md](samples/workload/tensorflow/README.md)
- [samples/workload/tensorflow/build.sh](samples/workload/tensorflow/build.sh)
- [samples/workload/tensorflow/tf_lite.patch](samples/workload/tensorflow/tf_lite.patch)
- [samples/workload/wasm-av1/CMakeLists.avx_wasm.txt](samples/workload/wasm-av1/CMakeLists.avx_wasm.txt)
- [samples/workload/wasm-av1/CMakeLists.txt](samples/workload/wasm-av1/CMakeLists.txt)
- [samples/workload/wasm-av1/README.md](samples/workload/wasm-av1/README.md)
- [samples/workload/wasm-av1/build.sh](samples/workload/wasm-av1/build.sh)

</details>



## Purpose and Scope

The `samples/workload/` directory in WAMR provides complete build recipes, patches, and integration pipelines for porting and executing complex, resource-intensive, real-world C/C++ applications as WebAssembly modules. Unlike minimal embedding examples, these workloads exercise advanced WAMR features including bulk memory, threads, SIMD (`-msimd128`), and the Emscripten compatibility layer (`libc-emcc`). 

This document details the build processes, toolchain requirements, patching strategies, and runtime integration for five major real-world domains: machine learning (TensorFlow Lite, XNNPACK), bioinformatics (BWA), graphics compression (Meshoptimizer), and multimedia (WASM-AV1).

---

## 1. Workload Build Infrastructure and Toolchain Setup

Real-world workloads rely on sophisticated build environments combining host-side package managers, WebAssembly system interfaces (WASI SDK), and Emscripten (`emsdk`). The setup script `samples/workload/preparation.sh` automates the installation of foundational tools like CMake, Bazel, Binaryen (`wasm-opt`), and WABT [samples/workload/preparation.sh:23-85]().

```mermaid
graph TD
    A["Host Environment"] --> B["samples/workload/preparation.sh"]
    B --> C["install_bazel"]
    B --> D["install_binaryen"]
    B --> E["install_cmake"]
    B --> F["install_emsdk"]
    B --> G["install_wabt"]
    
    C --> H["Bazel Build System"]
    D --> I["wasm-opt Optimizer"]
    F --> J["Emscripten Toolchain"]
    
    J --> K["tensorflow build.sh"]
    J --> L["XNNPACK CMakeLists.txt"]
    I --> M["meshoptimizer codecbench.patch"]

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
```

*Sources: [samples/workload/preparation.sh:23-85]()*

---

## 2. Machine Learning Workloads: TensorFlow Lite and XNNPACK

Machine learning workloads exercise heavy floating-point arithmetic, vector instructions (SIMD), and memory-intensive execution graphs under WAMR.

### TensorFlow Lite Integration

The TensorFlow Lite benchmark pipeline (`samples/workload/tensorflow/build.sh`) downloads and patches TensorFlow Lite, compiles it using Emscripten (`emcc`), strips conflicting stubs from Emscripten's `libc.a`, translates the resulting `.wasm` binary into an AOT `.aot` module via `wamrc`, and executes it using `iwasm` [samples/workload/tensorflow/build.sh:35-157]().

To reconcile Emscripten runtime assumptions with WAMR's execution model, `tf_lite.patch` configures stack sizes, export symbols, and memory bounds [samples/workload/tensorflow/tf_lite.patch:21-31]():

```makefile
LIBFLAGS += -s TOTAL_STACK=1048576 -s MALLOC="none" \
            -s INITIAL_MEMORY=16777216 \
            -s MAXIMUM_MEMORY=167772160 \
            -s ALLOW_MEMORY_GROWTH=1 \
            -Wl,--export=__data_end -Wl,--export=__heap_base,--shared-memory,--no-check-features \
            -s ERROR_ON_UNDEFINED_SYMBOLS=0
```

```mermaid
graph TD
    A["tensorflow/git"] --> B["tf_lite.patch"]
    B --> C["samples/workload/tensorflow/build.sh"]
    C --> D["emcc Benchmark Build"]
    D --> E["benchmark_model.wasm"]
    E --> F["wamrc AOT Compiler"]
    F --> G["benchmark_model.aot"]
    G --> H["iwasm Runtime Execution"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

*Sources: [samples/workload/tensorflow/build.sh:35-157](), [samples/workload/tensorflow/tf_lite.patch:21-31]()*

### XNNPACK Integration

XNNPACK provides optimized floating-point and quantized neural network operator primitives. Its integration relies on Bazel combined with Emscripten standalone rules (`wasm_cc_binary`) defined in `samples/workload/XNNPACK/CMakeLists.txt` and `xnnpack.patch` [samples/workload/XNNPACK/CMakeLists.txt:146-200](), [samples/workload/XNNPACK/xnnpack.patch:103-112]():

```python
wasm_cc_binary(
    name = name + "-wasm",
    cc_target = ":" + name,
    threads = "off",
    simd = True,
    standalone= True,
    outputs = [
        name + ".wasm",
    ]
)
```

| Benchmark Category | Target Examples | Key Optimizations |
| :--- | :--- | :--- |
| **GEMM / Convolution** | `qs8_gemm_bench`, `f32_gemm_bench` | SIMD 128-bit vectorization (`-msimd128`) |
| **Elementwise Operations** | `qs8_vadd_bench`, `f32_velu_bench` | Unrolled vector loops |
| **End-to-End Evaluation** | `f32_gemm_e2e_bench`, `end2end_bench` | Integrated memory allocation & execution |

*Sources: [samples/workload/XNNPACK/CMakeLists.txt:15-143](), [samples/workload/XNNPACK/xnnpack.patch:103-112]()*

---

## 3. Bioinformatics and Compression Workloads: BWA and Meshoptimizer

### BWA (Burrows-Wheeler Aligner)

The BWA workload (`samples/workload/bwa/CMakeLists.txt`) compiles `lh3/bwa` and `zlib` via the WASI SDK toolchain [samples/workload/bwa/CMakeLists.txt:21-55](). It leverages external project configurations to download genomic reference data (`hs38DH-extra.fa`) and executes sequence alignment inside WAMR under WASI preopen constraints.

```mermaid
graph TD
    A["ExternalProject_Add(libz_src)"] --> C["ExternalProject_Add(bwa)"]
    B["ExternalProject_Add(bwa-kit)"] --> C
    C --> D["CMakeLists.bwa_wasm.txt"]
    D --> E["bwa.opt.wasm"]
    E --> F["WASI SDK Toolchain"]

    style A fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```

*Sources: [samples/workload/bwa/CMakeLists.txt:21-73]()*

### Meshoptimizer Codec Benchmark

The meshoptimizer workload (`samples/workload/meshoptimizer/CMakeLists.txt`) compiles `codecbench` targeting WebAssembly with SIMD acceleration (`-msimd128`), and passes the output through Binaryen's `wasm-opt` for size and performance optimization [samples/workload/meshoptimizer/CMakeLists.txt:21-39](), [samples/workload/meshoptimizer/codecbench.patch:13-48]():

```cmake
add_custom_target(codecbench.opt ALL
  COMMAND
    ${WASM_OPT} -Oz --enable-simd -o codecbench.opt.wasm codecbench.wasm
  BYPRODUCTS
    ${CMAKE_CURRENT_BINARY_DIR}/codecbench.opt.wasm
  WORKING_DIRECTORY
    ${CMAKE_CURRENT_BINARY_DIR}
)
```

*Sources: [samples/workload/meshoptimizer/CMakeLists.txt:21-39](), [samples/workload/meshoptimizer/codecbench.patch:13-48]()*

---

## 4. Multimedia Workload: WASM-AV1

The WASM-AV1 workload (`samples/workload/wasm-av1/CMakeLists.txt`) compiles the GoogleChromeLabs `wasm-av1` decoder project using the WASI SDK [samples/workload/wasm-av1/CMakeLists.txt:22-45](). It copies SSE emulation headers (`-isystem include/sse`) and MUSL libc system headers to satisfy compilation requirements of low-level video decoding intrinsics.

*Sources: [samples/workload/wasm-av1/CMakeLists.txt:22-45]()*

---

## 5. Runtime Support for Real-World Workloads (`libc-emcc`)

Real-world workloads compiled via Emscripten rely heavily on WAMR's `libc-emcc` built-in library (`core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c`) to bridge Emscripten-specific system calls and memory management conventions [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:1-43]().

The wrapper layer provides essential translation macros and system call implementations such as `open_wrapper`, `__sys_read_wrapper`, and `__sys_stat64_wrapper`:

```c
#define get_module_inst(exec_env) \
    wasm_runtime_get_module_inst(exec_env)

#define validate_native_addr(addr, size) \
    wasm_runtime_validate_native_addr(module_inst, addr, size)
```

*Sources: [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:20-43](), [core/iwasm/libraries/libc-emcc/libc_emcc_wrapper.c:146-228]()*

---

# Page: Testing, Benchmarking and CI

# Testing, Benchmarking and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/wamr-test-suites/spec-test-script/all.py](tests/wamr-test-suites/spec-test-script/all.py)
- [tests/wamr-test-suites/spec-test-script/runtest.py](tests/wamr-test-suites/spec-test-script/runtest.py)
- [tests/wamr-test-suites/test_wamr.sh](tests/wamr-test-suites/test_wamr.sh)

</details>



The validation infrastructure of WAMR encompasses automated correctness validation across official WebAssembly specification test suites, platform-specific unit testing, fuzzing harnesses, performance benchmarking suites, and comprehensive GitHub Actions continuous integration (CI) pipelines. This page provides a high-level overview of these testing methodologies and links to detailed child pages for specific components.

---

## Spec Test Suites and `test_wamr.sh`

The core correctness verification of WAMR relies on executing the official WebAssembly specification test suites, standalone tests, WASI compliance tests, and regression cases across multiple execution modes (classic interpreter, fast interpreter, AOT, JIT, and multi-tier JIT) and hardware targets [tests/wamr-test-suites/test_wamr.sh:1-55](). Orchestration is driven by shell scripts and Python runners such as `tests/wamr-test-suites/test_wamr.sh` and `tests/wamr-test-suites/spec-test-script/all.py` [tests/wamr-test-suites/spec-test-script/all.py:1-70]().

```mermaid
graph TD
    A["test_wamr.sh"] --> B["all.py"]
    B --> C["runtest.py"]
    C --> D["iwasm"]
    C --> E["wamrc"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: Orchestration pipeline from test driver script to runtime execution.*

For details, see [Spec Test Suites and test_wamr.sh](#9.1).

**Sources:** `tests/wamr-test-suites/test_wamr.sh`, `tests/wamr-test-suites/spec-test-script/all.py`, `tests/wamr-test-suites/spec-test-script/runtest.py`

---

## Unit Tests and Fuzzing

Component-level verification uses Google Test (`gtest`) frameworks located under the `tests/unit` directory. These tests target isolated subsystems such as the loader, memory allocators, core execution primitives, and atomic operations. Additionally, fuzzing harnesses integrated with sanitizers (such as AddressSanitizer, UndefinedBehaviorSanitizer, and ThreadSanitizer) continuously stress-test parser boundaries, loading logic, and interpreter states.

For details, see [Unit Tests and Fuzzing](#9.2).

**Sources:** `tests/wamr-test-suites/test_wamr.sh`

---

## Benchmarks and Performance Tuning

To track performance regressions and optimize execution overhead, WAMR maintains benchmarking suites under `tests/benchmarks`. These suites evaluate compute-heavy workloads, memory footprint, startup latency, and throughput across interpreter and AOT modes. Profile-Guided Optimization (PGO) scripts and documentation guide developers in tuning performance and memory limits for resource-constrained embedded systems.

For details, see [Benchmarks and Performance Tuning](#9.3).

**Sources:** `tests/wamr-test-suites/test_wamr.sh`

---

## GitHub Actions CI Pipelines

Automated gatekeeping and validation are enforced through GitHub Actions workflows located in `.github/workflows`. These pipelines handle pull request gate checks, cross-platform compilation matrices (Linux, macOS, Windows, RTOS targets), security analysis via CodeQL, supply chain verification, release packaging, and automated style/coding guideline checks.

```mermaid
graph TD
    GH["GitHub Actions Trigger"] --> CI1["Gate Workflow"]
    GH --> CI2["Platform Compilation Workflows"]
    GH --> CI3["CodeQL & Security Scans"]
    GH --> CI4["Release Workflows"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: Overview of GitHub Actions CI pipelines.*

For details, see [GitHub Actions CI Pipelines](#9.4).

**Sources:** `tests/wamr-test-suites/test_wamr.sh`

---

# Page: Spec Test Suites and test_wamr.sh

# Spec Test Suites and test_wamr.sh

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/regression/ba-issues/README.md](tests/regression/ba-issues/README.md)
- [tests/regression/ba-issues/build_run.py](tests/regression/ba-issues/build_run.py)
- [tests/regression/ba-issues/issues/issue-5060/test.wasm](tests/regression/ba-issues/issues/issue-5060/test.wasm)
- [tests/regression/ba-issues/issues/issue-5060/test.wat](tests/regression/ba-issues/issues/issue-5060/test.wat)
- [tests/regression/ba-issues/issues/issue-980000/frame_offset_overflow.wasm](tests/regression/ba-issues/issues/issue-980000/frame_offset_overflow.wasm)
- [tests/regression/ba-issues/issues/issue-980000/frame_offset_overflow.wat](tests/regression/ba-issues/issues/issue-980000/frame_offset_overflow.wat)
- [tests/regression/ba-issues/running_config.json](tests/regression/ba-issues/running_config.json)
- [tests/wamr-test-suites/README.md](tests/wamr-test-suites/README.md)
- [tests/wamr-test-suites/spec-test-script/all.py](tests/wamr-test-suites/spec-test-script/all.py)
- [tests/wamr-test-suites/spec-test-script/runtest.py](tests/wamr-test-suites/spec-test-script/runtest.py)
- [tests/wamr-test-suites/test_wamr.sh](tests/wamr-test-suites/test_wamr.sh)

</details>



## Purpose and Scope
This page details the verification and test orchestration infrastructure of the WebAssembly Micro Runtime (WAMR). It focuses on `tests/wamr-test-suites/test_wamr.sh` [tests/wamr-test-suites/test_wamr.sh:1-193](), which serves as the primary entry point for orchestrating official WebAssembly specification tests, standalone tests, unit tests, and binary analysis regression suites across various execution modes and target architectures.

---

## 1. Orchestration Architecture and `test_wamr.sh`

The shell script `test_wamr.sh` parses command-line arguments to configure targets, compilation types, optional WebAssembly proposals (such as SIMD, GC, memory64, multi-memory, and exception handling), and testing suites [tests/wamr-test-suites/test_wamr.sh:15-55](). 

Supported execution modes (set via `-t`) include `classic-interp`, `fast-interp`, `jit` (mapping to LLVM JIT), `aot`, `fast-jit`, and `multi-tier-jit` [tests/wamr-test-suites/test_wamr.sh:24](). Supported target architectures (set via `-m`) include `x86_64`, `x86_32`, `aarch64`, `armv7`, `riscv32`, `riscv64`, and others [tests/wamr-test-suites/test_wamr.sh:21-23]().

```mermaid
graph TD
    CLI["User Command: test_wamr.sh"] --> ParseOpts["getopts Argument Parser"]
    ParseOpts --> SetSuite["Suite Selection (-s spec|unit|regression|...)"]
    ParseOpts --> SetTarget["Target Arch (-m x86_64|aarch64|...)"]
    ParseOpts --> SetMode["Execution Mode (-t aot|fast-interp|...)"]
    
    SetSuite --> RunSpec["tests/wamr-test-suites/spec-test-script/all.py"]
    SetSuite --> RunUnit["Workspace Unit Test Builds"]
    SetSuite --> RunRegr["tests/regression/ba-issues/build_run.py"]

    RunSpec --> RunTestPy["runtest.py (.wast execution)"]
    RunRegr --> RunConfig["running_config.json validation"]
```
*Sources: [tests/wamr-test-suites/test_wamr.sh:15-101](), [tests/wamr-test-suites/spec-test-script/all.py:183-251](), [tests/regression/ba-issues/running_config.json:1-54]() *

---

## 2. Spec Test Suite Execution Pipeline (`all.py` and `runtest.py`)

When the spec test suite is invoked, `test_wamr.sh` delegates execution to `tests/wamr-test-suites/spec-test-script/all.py`, which coordinates individual `.wast` test files located under the official spec test directory [tests/wamr-test-suites/spec-test-script/all.py:36-50]().

### Case Filtering and Preflight
`all.py` performs preflight checks and applies `ignore_the_case()` to skip test files or individual assertions that rely on unimplemented proposals, platform limitations (e.g., float constraints on 32-bit x86), or multi-module requirements when disabled [tests/wamr-test-suites/spec-test-script/all.py:72-158]().

```mermaid
graph TD
    Start["all.py: test_case()"] --> BuildCmd["Construct runtest.py Command"]
    BuildCmd --> CheckWasm["wast2wasm / spec interpreter"]
    BuildCmd --> CheckIwasm["iwasm / iwasm-sgx / iwasm-qemu"]
    BuildCmd --> CheckAot["wamrc AOT Compiler"]
    
    BuildCmd --> ExecRunTest["runtest.py Subprocess"]
    ExecRunTest --> AsyncRead["AsyncStreamReader / pty Output"]
    AsyncRead --> AssertVerify["Assert Expected Exit Code & Stdout"]
```
*Sources: [tests/wamr-test-suites/spec-test-script/all.py:145-251](), [tests/wamr-test-suites/spec-test-script/runtest.py:100-190]() *

### Low-level Execution via `runtest.py`
`tests/wamr-test-suites/spec-test-script/runtest.py` drives the translation of WebAssembly text format (`.wat` / `.wast`) files into binary format via `wat2wasm`, compiles them to AOT format (`.aot`) using `wamrc` if AOT mode is selected, and executes them inside `iwasm` [tests/wamr-test-suites/spec-test-script/all.py:17-29](). It manages pseudo-terminals (`pty`) or standard pipe streams via `AsyncStreamReader` to capture runtime output and verify return codes against expected behavior [tests/wamr-test-suites/spec-test-script/runtest.py:100-190]().

*Sources: [tests/wamr-test-suites/spec-test-script/all.py:17-29](), [tests/wamr-test-suites/spec-test-script/runtest.py:100-190]()*

---

## 3. Regression Testing Framework (`ba-issues`)

Regression testing validates fixed binary analysis (BA) and fuzzer-reported issues. It is orchestrated via `tests/regression/ba-issues/build_run.py` in conjunction with `tests/regression/ba-issues/running_config.json` [tests/regression/ba-issues/running_config.json:1-54](), [tests/regression/ba-issues/build_run.py:8-33]().

### Configuration and Build Integration
Each test case entry in `running_config.json` specifies the issue ID, target runtime configuration name, execution mode, `.wasm` test file, runtime options, arguments, and expected return code or stdout content [tests/regression/ba-issues/running_config.json:1-70](). 

`build_run.py` maintains a mapping of runtime names to CMake build flags (`RUNTIME_BUILD_FLAGS`), automatically configuring and building `iwasm` and `wamrc` binaries prior to execution [tests/regression/ba-issues/build_run.py:59-100]().

```mermaid
graph TD
    Config["running_config.json"] --> ReadJSON["build_run.py: read_json_file()"]
    ReadJSON --> ParseCases["Filter Issue IDs & Modes"]
    ParseCases --> CheckRuntime["Lookup RUNTIME_BUILD_FLAGS"]
    
    CheckRuntime --> BuildCMake["CMake Configure & Build iwasm/wamrc"]
    BuildCMake --> ExecWasm["Execute Test Binary via TEST_WASM_COMMAND"]
    ExecWasm --> VerifyResult["Compare Exit Code & Stdout Content"]
    VerifyResult --> LogResult["Record Pass/Fail to issues_tests.log"]
```
*Sources: [tests/regression/ba-issues/running_config.json:1-70](), [tests/regression/ba-issues/build_run.py:35-100](), [tests/regression/ba-issues/build_run.py:124-158]() *

---

## 4. Summary of Test Suites and Options

| Suite Name | Runner Script | Description | Key CLI / Configuration Flags |
| :--- | :--- | :--- | :--- |
| **spec** | `spec-test-script/all.py` | Official W3C WebAssembly specification test suite (`.wast`) | `-s spec`, `-t <mode>`, `-m <target>`, `-S`, `-G` |
| **unit** | CMake / GTest | Core C unit tests under `tests/unit/` | `-s unit`, `-t <mode>`, `-U`, `-C` |
| **regression** | `regression/ba-issues/build_run.py` | Fuzz and issue regression tests | `-s regression`, `-t <mode>` |
| **standalone** | `test_wamr.sh` internal | Standalone feature and extension validation tests | `-s standalone`, `-t <mode>` |

*Sources: [tests/wamr-test-suites/test_wamr.sh:15-55](), [tests/wamr-test-suites/README.md:1-98]()*

---

# Page: Unit Tests and Fuzzing

# Unit Tests and Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/common/arch/invokeNative_armasm64.asm](core/iwasm/common/arch/invokeNative_armasm64.asm)
- [core/iwasm/common/arch/invokeNative_armasm64_simd.asm](core/iwasm/common/arch/invokeNative_armasm64_simd.asm)
- [core/iwasm/common/iwasm_common.cmake](core/iwasm/common/iwasm_common.cmake)
- [tests/fuzz/wasm-mutator-fuzz/CMakeLists.txt](tests/fuzz/wasm-mutator-fuzz/CMakeLists.txt)
- [tests/fuzz/wasm-mutator-fuzz/README.md](tests/fuzz/wasm-mutator-fuzz/README.md)
- [tests/fuzz/wasm-mutator-fuzz/aot-compiler/CMakeLists.txt](tests/fuzz/wasm-mutator-fuzz/aot-compiler/CMakeLists.txt)
- [tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc](tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc)
- [tests/fuzz/wasm-mutator-fuzz/clang_toolchain.cmake](tests/fuzz/wasm-mutator-fuzz/clang_toolchain.cmake)
- [tests/fuzz/wasm-mutator-fuzz/common/fuzzer_common.cc](tests/fuzz/wasm-mutator-fuzz/common/fuzzer_common.cc)
- [tests/fuzz/wasm-mutator-fuzz/common/fuzzer_common.h](tests/fuzz/wasm-mutator-fuzz/common/fuzzer_common.h)
- [tests/fuzz/wasm-mutator-fuzz/sanitizer_flags.cmake](tests/fuzz/wasm-mutator-fuzz/sanitizer_flags.cmake)
- [tests/fuzz/wasm-mutator-fuzz/smith_wasm.sh](tests/fuzz/wasm-mutator-fuzz/smith_wasm.sh)
- [tests/fuzz/wasm-mutator-fuzz/wasm-mutator/CMakeLists.txt](tests/fuzz/wasm-mutator-fuzz/wasm-mutator/CMakeLists.txt)
- [tests/fuzz/wasm-mutator-fuzz/wasm-mutator/wasm_mutator_fuzz.cc](tests/fuzz/wasm-mutator-fuzz/wasm-mutator/wasm_mutator_fuzz.cc)
- [tests/unit/CMakeLists.txt](tests/unit/CMakeLists.txt)
- [tests/unit/README.md](tests/unit/README.md)
- [tests/unit/aot-stack-frame/CMakeLists.txt](tests/unit/aot-stack-frame/CMakeLists.txt)
- [tests/unit/aot/CMakeLists.txt](tests/unit/aot/CMakeLists.txt)
- [tests/unit/compilation/CMakeLists.txt](tests/unit/compilation/CMakeLists.txt)
- [tests/unit/custom-section/CMakeLists.txt](tests/unit/custom-section/CMakeLists.txt)
- [tests/unit/exception-handling/CMakeLists.txt](tests/unit/exception-handling/CMakeLists.txt)
- [tests/unit/exception-handling/exception_handling_test.cc](tests/unit/exception-handling/exception_handling_test.cc)
- [tests/unit/linux-perf/CMakeLists.txt](tests/unit/linux-perf/CMakeLists.txt)
- [tests/unit/memory64/CMakeLists.txt](tests/unit/memory64/CMakeLists.txt)
- [tests/unit/running-modes/CMakeLists.txt](tests/unit/running-modes/CMakeLists.txt)
- [tests/unit/runtime-common/CMakeLists.txt](tests/unit/runtime-common/CMakeLists.txt)
- [tests/unit/wasm-c-api/CMakeLists.txt](tests/unit/wasm-c-api/CMakeLists.txt)
- [tests/unit/wasm-vm/CMakeLists.txt](tests/unit/wasm-vm/CMakeLists.txt)

</details>



## Purpose and Scope
This section details the validation and testing infrastructure of the WebAssembly Micro Runtime (WAMR), focusing on the Google Test (`gtest`) framework layout under `tests/unit/`, its CMake configuration system, fixture compilation mechanisms, libFuzzer-based fuzz harnesses under `tests/fuzz/wasm-mutator-fuzz/`, custom bytecode mutators, and sanitizer configurations.

---

## 1. Unit Test Architecture and Google Test Layout (`tests/unit`)

The WAMR unit testing infrastructure is orchestrated by the root CMake script located at `tests/unit/CMakeLists.txt`. It governs compiler flags for testing targets, architecture detection (supporting `X86_64`, `X86_32`, `AARCH64`, `RISCV64`), and dynamic dependency fetching for testing frameworks [tests/unit/CMakeLists.txt:34-55]().

Dependencies such as GoogleTest (`googletest`) and CMocka (`cmocka`) are retrieved automatically using CMake's `FetchContent` mechanism [tests/unit/CMakeLists.txt:72-108]():
- **GoogleTest**: Powers C++ unit test suites (e.g., `wasm-vm`, `interpreter`, `wasm-c-api`).
- **CMocka**: Available for C-level unit testing modules.

The unit test suite directories registered in the root configuration include core virtual machine verification, linear memory behavior across execution modes, exception handling, and garbage collection [tests/unit/CMakeLists.txt:121-160]():
- `wasm-vm`: Core module loading, instance management, and function execution checks.
- `interpreter`: Classic and advanced interpreter bytecode execution tests.
- `wasm-c-api`: Standard Wasm C API compliance tests.
- `libc-builtin`: Built-in C library wrappers and symbol resolution.
- `running-modes`: Cross-execution-mode validation (classic-interp, fast-interp, llvm-jit).
- `gc`: Garbage collection and reference types verification.
- `exception-handling`: Try-catch and throw exception semantics.

```mermaid
graph TD
  RootCMake["tests/unit/CMakeLists.txt"] --> FetchGtest["FetchContent: googletest"]
  RootCMake --> FetchCmocka["FetchContent: cmocka"]
  RootCMake --> UnitCommon["unit_common.cmake"]
  
  RootCMake --> SuiteVM["tests/unit/wasm-vm"]
  RootCMake --> SuiteInterp["tests/unit/interpreter"]
  RootCMake --> SuiteCApi["tests/unit/wasm-c-api"]
  RootCMake --> SuiteRunning["tests/unit/running-modes"]
  RootCMake --> SuiteGC["tests/unit/gc"]
  RootCMake --> SuiteExcep["tests/unit/exception-handling"]

  subclass SuiteVM,SuiteInterp,SuiteCApi,SuiteRunning,SuiteGC,SuiteExcep test_suite_node
```

Sources: `tests/unit/CMakeLists.txt`

---

## 2. Fixture Generation and Runtime Mode Matrix

Unit test suites often rely on compiling WebAssembly Text format (`.wat`) fixtures into binary WebAssembly (`.wasm`) modules during the build configuration phase. 

### WAT-to-WASM Compilation in Test Suites
For instance, the `wasm-vm` unit test suite utilizes `wamr_unit_test_compile_wat_to_wasm` to translate source fixtures (`m1.wat`, `m2.wat`, `m3.wat`) into compiled bytecode targets linked to `wasm_vm_test` [tests/unit/wasm-vm/CMakeLists.txt:41-56]():

```cmake
wamr_unit_test_compile_wat_to_wasm(
    TARGET wasm_vm_test
    SOURCE ${_fixture_source}
    OUTPUT ${_fixture_output}
)
```

### Multi-Mode Execution Suites
The `running-modes` test suite exercises runtime parity across multiple execution backends (`classic-interp`, `fast-interp`, `llvm-jit`) [tests/unit/running-modes/CMakeLists.txt:4-6](). It integrates external WebAssembly workloads via an `ExternalProject_Add` construct pointing to the WASI-SDK toolchain [tests/unit/running-modes/CMakeLists.txt:24-34]():

```mermaid
graph LR
  WatSrc["wasm-apps/*.wat"] -->|wamr_unit_test_compile_wat_to_wasm| WasmBin["Binary .wasm Fixture"]
  WasmBin -->|wasm_runtime_load| WasmVmTest["wasm_vm_test (gtest)"]
  
  WasiSdk["WASISDK_HOME"] -->|ExternalProject_Add| WasmApps["test-running-modes-wasm-apps"]
  WasmApps -->|Compiled Executables| RunningModesTest["wasm_running_modes_test"]
  RunningModesTest -->|Execution Modes| ModesEval["classic-interp / fast-interp / llvm-jit"]

  subclass WasmVmTest,RunningModesTest test_exec_node
```

Sources: `tests/unit/CMakeLists.txt`, `tests/unit/wasm-vm/CMakeLists.txt`, `tests/unit/running-modes/CMakeLists.txt`

---

## 3. Fuzzing Framework and Harnesses (`tests/fuzz/wasm-mutator-fuzz`)

The `tests/fuzz/wasm-mutator-fuzz` directory contains specialized fuzzing harnesses integrated with LLVM's `libFuzzer` [tests/fuzz/wasm-mutator-fuzz/CMakeLists.txt:1-190](). The build system enforces the use of Clang as the compiler and verifies sanitizer capabilities [tests/fuzz/wasm-mutator-fuzz/CMakeLists.txt:11-34]().

### AOT Compiler Fuzz Harness
The AOT compiler fuzzer (`aot_compiler_fuzz.cc`) tests the robustness of the WAMR Ahead-Of-Time compilation pipeline. Its entry point `LLVMFuzzerTestOneInput` performs the following validation flow [tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc:27-130]():
1. Copies the input buffer to prevent modifying `libFuzzer`'s read-only memory [tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc:42-44]().
2. Validates the Wasm magic header via `get_package_type()` [tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc:46-51]().
3. Loads the module using `wasm_runtime_load()` [tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc:55-56]().
4. Compiles the module using `aot_create_comp_data()`, `aot_create_comp_context()`, and `aot_compile_wasm()` [tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc:73-89]().
5. Emits an AOT binary buffer using `aot_emit_aot_file_buf()` [tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc:91-95]().
6. Instantiates and executes the resulting AOT module to ensure runtime stability [tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc:97-111]().

### Custom Mutator with `wasm-tools`
The Wasm mutator harness (`wasm_mutator_fuzz.cc`) supports a custom mutator implementation (`LLVMFuzzerCustomMutator`) that leverages external `wasm-tools mutate` utilities to perform semantically valid structural mutations on Wasm binaries [tests/fuzz/wasm-mutator-fuzz/wasm-mutator/wasm_mutator_fuzz.cc:59-130]():

```mermaid
sequenceDiagram
  participant Fuzzer as "libFuzzer"
  participant Mutator as "LLVMFuzzerCustomMutator"
  participant WasmTools as "wasm-tools mutate"
  participant Runtime as "wasm_runtime_instantiate"

  Fuzzer->>Mutator: "LLVMFuzzerCustomMutator(Data, Size, MaxSize, Seed)"
  Mutator->>Mutator: "Write Data to ./cur.wasm"
  Mutator->>WasmTools: "wasm-tools mutate cur.wasm --seed Seed -o modified.wasm"
  WasmTools-->>Mutator: "Mutated Wasm Binary"
  Mutator->>Mutator: "Read modified.wasm into buffer"
  Mutator->>Fuzzer: "Return mutated data size"
  Fuzzer->>Runtime: "LLVMFuzzerTestOneInput(MutatedData)"
  Runtime->>Runtime: "wasm_runtime_load & execute_export_functions"
```

### Corpus Generation (`smith_wasm.sh`)
Initial fuzzing corpuses are generated using `smith_wasm.sh`, which invokes `wasm-tools smith` with parameterized shapes (fuel, minimum functions, max instructions) and tiered Wasm proposal flags (bulk memory, memory64, SIMD, reference types, threads) [tests/fuzz/wasm-mutator-fuzz/smith_wasm.sh:30-65]().

Sources: `tests/fuzz/wasm-mutator-fuzz/CMakeLists.txt`, `tests/fuzz/wasm-mutator-fuzz/aot-compiler/aot_compiler_fuzz.cc`, `tests/fuzz/wasm-mutator-fuzz/wasm-mutator/wasm_mutator_fuzz.cc`, `tests/fuzz/wasm-mutator-fuzz/smith_wasm.sh`

---

## 4. Sanitizer Integration

To detect memory corruption, buffer overflows, and undefined behaviors during unit testing and fuzzing, WAMR integrates compiler sanitizers via `tests/fuzz/wasm-mutator-fuzz/sanitizer_flags.cmake`.

The CMake configuration checks and applies the following sanitizer flags when supported by Clang [tests/fuzz/wasm-mutator-fuzz/CMakeLists.txt:29-34]():
- **AddressSanitizer (ASan)**: `-fsanitize=address` detects use-after-free, double-free, and heap/stack buffer overflows.
- **MemorySanitizer (MSan)**: `-fsanitize=memory` detects the use of uninitialized memory.
- **UndefinedBehaviorSanitizer (UBSan)**: `-fsanitize=undefined` captures integer overflows, misaligned pointers, and invalid type conversions.

Detection of OSS-Fuzz environments checks for the `FUZZING_BUILD_MODE_UNSAFE_FOR_PRODUCTION` compilation definition to adapt logging and assertion behaviors accordingly [tests/fuzz/wasm-mutator-fuzz/CMakeLists.txt:175-182]().

Sources: `tests/fuzz/wasm-mutator-fuzz/CMakeLists.txt`

---

# Page: Benchmarks and Performance Tuning

# Benchmarks and Performance Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/export_native_api.md](doc/export_native_api.md)
- [doc/perf_tune.md](doc/perf_tune.md)
- [tests/benchmarks/coremark/README.md](tests/benchmarks/coremark/README.md)
- [tests/benchmarks/coremark/build.sh](tests/benchmarks/coremark/build.sh)
- [tests/benchmarks/coremark/run.sh](tests/benchmarks/coremark/run.sh)
- [tests/benchmarks/coremark/test_pgo.sh](tests/benchmarks/coremark/test_pgo.sh)
- [tests/benchmarks/dhrystone/test_pgo.sh](tests/benchmarks/dhrystone/test_pgo.sh)
- [tests/benchmarks/jetstream/README.md](tests/benchmarks/jetstream/README.md)
- [tests/benchmarks/jetstream/build.sh](tests/benchmarks/jetstream/build.sh)
- [tests/benchmarks/jetstream/jetstream.patch](tests/benchmarks/jetstream/jetstream.patch)
- [tests/benchmarks/jetstream/run_aot.sh](tests/benchmarks/jetstream/run_aot.sh)
- [tests/benchmarks/jetstream/test_pgo.sh](tests/benchmarks/jetstream/test_pgo.sh)
- [tests/benchmarks/libsodium/README.md](tests/benchmarks/libsodium/README.md)
- [tests/benchmarks/libsodium/build.sh](tests/benchmarks/libsodium/build.sh)
- [tests/benchmarks/libsodium/run_aot.sh](tests/benchmarks/libsodium/run_aot.sh)
- [tests/benchmarks/libsodium/test_pgo.sh](tests/benchmarks/libsodium/test_pgo.sh)
- [tests/benchmarks/polybench/README.md](tests/benchmarks/polybench/README.md)
- [tests/benchmarks/polybench/build.sh](tests/benchmarks/polybench/build.sh)
- [tests/benchmarks/polybench/run_aot.sh](tests/benchmarks/polybench/run_aot.sh)
- [tests/benchmarks/polybench/run_interp.sh](tests/benchmarks/polybench/run_interp.sh)
- [tests/benchmarks/polybench/test_pgo.sh](tests/benchmarks/polybench/test_pgo.sh)
- [tests/benchmarks/sightglass/README.md](tests/benchmarks/sightglass/README.md)
- [tests/benchmarks/sightglass/build.sh](tests/benchmarks/sightglass/build.sh)
- [tests/benchmarks/sightglass/run_aot.sh](tests/benchmarks/sightglass/run_aot.sh)
- [tests/benchmarks/sightglass/run_interp.sh](tests/benchmarks/sightglass/run_interp.sh)
- [tests/benchmarks/sightglass/test_pgo.sh](tests/benchmarks/sightglass/test_pgo.sh)

</details>



## Purpose and Scope
This page documents the benchmarking infrastructure and performance tuning mechanisms available in the WebAssembly Micro Runtime (WAMR). It details the evaluation suites located under `tests/benchmarks/`, the AOT static Profile-Guided Optimization (PGO) pipeline, compilation/runtime optimization flags (such as Segue and SIMD), and profiling workflows using Linux `perf`.

---

## 1. WAMR Benchmark Suites
WAMR maintains a robust set of standard benchmarking suites under `tests/benchmarks/` to measure interpreter, AOT compiler, and JIT performance relative to native execution binaries. 

The primary benchmark suites include:
- **CoreMark** (`tests/benchmarks/coremark/`): Evaluates core processor performance through loops, matrix manipulation, state machines, and CRC algorithms [`tests/benchmarks/coremark/README.md:1-6`].
- **PolyBench** (`tests/benchmarks/polybench/`): Numerical computations with static control flow covering linear algebra, image processing, and physics simulations [`tests/benchmarks/polybench/README.md:1-5`].
- **JetStream 2** (`tests/benchmarks/jetstream/`): Advanced WebAssembly/JS workloads including `gcc-loops`, `quicksort`, `HashSet`, `float-mm`, and `TSF` [`tests/benchmarks/jetstream/build.sh:36-120`].
- **Libsodium** (`tests/benchmarks/libsodium/`): Cryptographic algorithms used for evaluating high-throughput operations [`tests/benchmarks/libsodium/build.sh:6-17`].
- **Sightglass** (`tests/benchmarks/sightglass/`): Bytecode Alliance benchmarking harness for WebAssembly runtimes [`tests/benchmarks/sightglass/README.md:1-5`].

Each benchmark suite contains compilation scripts (`build.sh`) that cross-compile workloads using `wasi-sdk` or `emsdk`, generate Wasm binaries, and compile them into AOT artifacts via `wamrc` [`tests/benchmarks/jetstream/build.sh:1-49`, `tests/benchmarks/polybench/build.sh:34-45`].

```mermaid
graph TD
    subcode["Source Code / C Files"] -->|wasi-sdk / emcc| wasm["Wasm Binary (.wasm)"]
    wasm -->|wamrc Compiler| aot["AOT Artifact (.aot)"]
    aot -->|iwasm Execution Engine| exec["Runtime Execution"]
    exec -->|Report Generation| rep["report.txt"]
```
Sources: `tests/benchmarks/coremark/README.md:1-26`, `tests/benchmarks/jetstream/build.sh:1-54`, `tests/benchmarks/polybench/build.sh:1-52`

---

## 2. AOT Static Profile-Guided Optimization (PGO) Pipeline
LLVM PGO allows the AOT compiler (`wamrc`) to optimize generated machine code based on execution profiles collected during runtime.

### PGO Workflow Execution Steps
1. **Instrumented Compilation**: Compile the Wasm source with instrumentation enabled using `wamrc --enable-llvm-pgo` [`doc/perf_tune.md:55-59`, `tests/benchmarks/coremark/test_pgo.sh:27-28`].
2. **Profile Generation**: Run the instrumented AOT binary via `iwasm` with the `--gen-prof-file` flag to produce a raw profile (`.profraw`) [`doc/perf_tune.md:60-61`, `tests/benchmarks/coremark/test_pgo.sh:31-32`].
   - Alternatively, for embedded environments without direct file system access, profile data can be dumped to an in-memory buffer using runtime APIs:
     - `wasm_runtime_get_pgo_prof_data_size()` [`doc/perf_tune.md:66-67`]
     - `wasm_runtime_dump_pgo_prof_data_to_buf()` [`doc/perf_tune.md:69-71`]
3. **Profile Merging**: Merge the raw profile using `llvm-profdata merge` into a structured `.profdata` file [`doc/perf_tune.md:73-75`, `tests/benchmarks/coremark/test_pgo.sh:35-36`].
4. **Optimized Compilation**: Recompile the Wasm module using `--use-prof-file=<profile_file>` to produce the final optimized AOT binary [`doc/perf_tune.md:76-78`, `tests/benchmarks/coremark/test_pgo.sh:39-40`].

```mermaid
graph TD
    WasmSource["wasm_file.wasm"] -->|wamrc --enable-llvm-pgo| InstAOT["Instrumented AOT Binary"]
    InstAOT -->|iwasm --gen-prof-file| RawProf["Raw Profile (.profraw)"]
    RawProf -->|llvm-profdata merge| MergedProf["Indexed Profile (.profdata)"]
    WasmSource -->|wamrc --use-prof-file| OptAOT["Optimized AOT Binary"]
    MergedProf --> OptAOT
    OptAOT -->|iwasm Execution| FinalExec["High-Performance Execution"]
```
Sources: `doc/perf_tune.md:55-82`, `tests/benchmarks/coremark/test_pgo.sh:1-53`, `tests/benchmarks/libsodium/test_pgo.sh:48-75`

---

## 3. Compilation and Execution Performance Tuning Flags
Performance can be systematically tuned using specialized compilation flags and optimization tools:

- **Binaryen `wasm-opt`**: Optimize Wasm bytecode prior to compilation or interpretation using optimization levels such as `-O4` [`doc/perf_tune.md:5-12`].
- **128-bit SIMD (`-msimd128`)**: Enable vector instructions via `wasi-sdk` or `emcc` on x86-64 and AArch64 targets [`doc/perf_tune.md:13-22`].
- **Segue Optimization (`--enable-segue`)**: Uses x86 segment registers to store the Wasm linear memory base address. This removes Software-based Fault Isolation (SFI) base addition overhead, frees a general-purpose register, reduces AOT code size, and speeds up compilation [`doc/perf_tune.md:23-42`]. Flags can be targeted explicitly (e.g., `--enable-segue=i32.load,i64.store`) [`doc/perf_tune.md:39-42`].
- **Configurable Bounds Checks**: For trusted applications, memory bounds checks can be disabled by building WAMR with `-DWAMR_CONFIGURABLE_BOUNDS_CHECKS=1`, compiling with `--bounds-check=0`, and running with `--disable-bounds-checks` [`doc/perf_tune.md:83-97`].

Sources: `doc/perf_tune.md:1-97`, `tests/benchmarks/jetstream/build.sh:17-54`

---

## 4. Profiling with Linux Perf
WAMR integrates with Linux `perf` to profile hot functions in AOT and LLVM JIT execution modes [`doc/perf_tune.md:98-103`].

### Profiling Procedure
1. Execute `iwasm` with `--enable-linux-perf` wrapped under `perf record` [`doc/perf_tune.md:105-109`]:
   ```bash
   perf record --output=perf.data.raw -- iwasm --enable-linux-perf foo.wasm
   ```
2. For LLVM JIT mode, inject JIT symbol maps into the performance data file using `perf inject` [`doc/perf_tune.md:118-122`]:
   ```bash
   perf inject --jit --input=perf.data.raw --output=perf.data
   ```
3. Analyze hotspots using `perf report` [`doc/perf_tune.md:129-133`]:
   ```bash
   perf report --input=perf.data
   ```
*(Note: Use debug builds of LLVM and WAMR to prevent frame pointer removal and avoid `[unknown]` function symbols in the call graph) [`doc/perf_tune.md:135-139`].*

```mermaid
graph TD
    PerfRun["perf record -- iwasm --enable-linux-perf"] --> RawData["perf.data.raw & jit-xxx.dump"]
    RawData -->|perf inject --jit| PerfInjected["perf.data (ELF JIT Images)"]
    PerfInjected --> PerfReport["perf report"]
```
Sources: `doc/perf_tune.md:98-139`

---

# Page: GitHub Actions CI Pipelines

# GitHub Actions CI Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/install-wasi-sdk-wabt/action.yml](.github/actions/install-wasi-sdk-wabt/action.yml)
- [.github/codeql/codeql_config.yml](.github/codeql/codeql_config.yml)
- [.github/scripts/codeql_buildscript.sh](.github/scripts/codeql_buildscript.sh)
- [.github/scripts/codeql_fail_on_error.py](.github/scripts/codeql_fail_on_error.py)
- [.github/scripts/extract_from_release_notes.py](.github/scripts/extract_from_release_notes.py)
- [.github/scripts/fetch_and_compare_version.py](.github/scripts/fetch_and_compare_version.py)
- [.github/workflows/README.md](.github/workflows/README.md)
- [.github/workflows/build_docker_images.yml](.github/workflows/build_docker_images.yml)
- [.github/workflows/build_iwasm_release.yml](.github/workflows/build_iwasm_release.yml)
- [.github/workflows/build_llvm_libraries.yml](.github/workflows/build_llvm_libraries.yml)
- [.github/workflows/build_wamr_lldb.yml](.github/workflows/build_wamr_lldb.yml)
- [.github/workflows/build_wamr_sdk.yml](.github/workflows/build_wamr_sdk.yml)
- [.github/workflows/build_wamr_vscode_ext.yml](.github/workflows/build_wamr_vscode_ext.yml)
- [.github/workflows/build_wamrc.yml](.github/workflows/build_wamrc.yml)
- [.github/workflows/ci_cache_warmup.yml](.github/workflows/ci_cache_warmup.yml)
- [.github/workflows/codeql.yml](.github/workflows/codeql.yml)
- [.github/workflows/coding_guidelines.yml](.github/workflows/coding_guidelines.yml)
- [.github/workflows/compilation_on_android.yml](.github/workflows/compilation_on_android.yml)
- [.github/workflows/compilation_on_macos.yml](.github/workflows/compilation_on_macos.yml)
- [.github/workflows/compilation_on_nuttx.yml](.github/workflows/compilation_on_nuttx.yml)
- [.github/workflows/compilation_on_sgx.yml](.github/workflows/compilation_on_sgx.yml)
- [.github/workflows/compilation_on_ubuntu.yml](.github/workflows/compilation_on_ubuntu.yml)
- [.github/workflows/compilation_on_windows.yml](.github/workflows/compilation_on_windows.yml)
- [.github/workflows/compilation_on_zephyr.yml](.github/workflows/compilation_on_zephyr.yml)
- [.github/workflows/create_tag.yml](.github/workflows/create_tag.yml)
- [.github/workflows/gate.yml](.github/workflows/gate.yml)
- [.github/workflows/nightly_run.yml](.github/workflows/nightly_run.yml)
- [.github/workflows/release_process.yml](.github/workflows/release_process.yml)
- [.github/workflows/spec_test_on_nuttx.yml](.github/workflows/spec_test_on_nuttx.yml)
- [.github/workflows/supply_chain.yml](.github/workflows/supply_chain.yml)
- [.github/workflows/wamr_wasi_extensions.yml](.github/workflows/wamr_wasi_extensions.yml)
- [build-scripts/unsupported_combination.cmake](build-scripts/unsupported_combination.cmake)
- [ci/clang_tidy_diff_check.py](ci/clang_tidy_diff_check.py)
- [ci/coding_guidelines_check.py](ci/coding_guidelines_check.py)
- [ci/pre_commit_hook_sample](ci/pre_commit_hook_sample)
- [ci/setup_pre_commit.sh](ci/setup_pre_commit.sh)
- [doc/memory_tune.md](doc/memory_tune.md)
- [doc/pics/wamr_memory_model.png](doc/pics/wamr_memory_model.png)
- [test-tools/wamr-ide/README.md](test-tools/wamr-ide/README.md)
- [test-tools/wamr-ide/VSCode-Extension/README.md](test-tools/wamr-ide/VSCode-Extension/README.md)
- [test-tools/wamr-ide/VSCode-Extension/resource/debug/README.md](test-tools/wamr-ide/VSCode-Extension/resource/debug/README.md)
- [tests/unit/unsupported-features/CMakeLists.txt](tests/unit/unsupported-features/CMakeLists.txt)

</details>



## Purpose and Scope

The WebAssembly Micro Runtime (WAMR) project uses GitHub Actions to enforce code quality, validate cross-platform compilation, run static security analysis, track supply chain posture, and orchestrate comprehensive test suites (such as WebAssembly spec tests, WASI certification, and platform-specific embedded checks). 

The CI infrastructure is architected to optimize resource utilization across fork and upstream repositories, employing path-filtering approval gates [.github/workflows/gate.yml](), caching layers for heavy dependencies like LLVM libraries [.github/workflows/build_llvm_libraries.yml](), and matrix strategies spanning multiple operating systems, instruction set architectures, and runtime running modes.

---

## 1. Approval Gate and Workflow Orchestration

To prevent unnecessary consumption of upstream CI minutes on pull requests, WAMR utilizes a centralized reusable workflow gate [.github/workflows/gate.yml]() called by primary validation pipelines.

```mermaid
graph TD
    subgraph "Event Dispatch"
        A["pull_request"] --> B["gate.yml"]
        C["push"] --> B
        D["pull_request_review"] --> B
    end

    subgraph "Gate Evaluation"
        B --> E{"Check changed paths"}
        E -->|Match filter paths| F["Set outputs.run = true"]
        E -->|No match| G["Set outputs.run = false"]
    end

    subgraph "Downstream Workflow Jobs"
        F --> H["build_iwasm"]
        F --> I["spec_test_on_qemu"]
        F --> J["Analyze (CodeQL)"]
    end

    style B fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
*Diagram 1: Approval Gate Data Flow and Job Dependency Graph*

Sources: [.github/workflows/codeql.yml:45-56](), [.github/workflows/gate.yml]()

The gate workflow inspects the git diff paths against a caller-defined inclusion list (e.g., `core/**`, `wamr-compiler/**`, or specific workflow configuration files). For fork pushes, it runs unconditionally, whereas upstream PRs execute only upon initial submission or specific review approvals [.github/workflows/codeql.yml:20-31]().

---

## 2. Platform Compilation Workflows

WAMR supports diverse target environments ranging from POSIX systems (Linux, macOS, Windows) to real-time operating systems (NuttX, Zephyr) and trusted execution environments (Intel SGX).

### Linux, macOS, and Windows Compilations
The primary desktop compilation workflows build both the embedder CLI runtime (`iwasm`) and the ahead-of-time compiler (`wamrc`) using CMake matrices.
* **Ubuntu (`compilaton_on_ubuntu.yml`)**: Compiles `wamrc` and `iwasm` across all running modes (Classic Interpreter, Fast Interpreter, AOT, Fast JIT, LLVM Eager/Lazy JIT, Multi-tier JIT) and executes core test suites [.github/workflows/compilation_on_ubuntu.yml:43-63]().
* **macOS (`compilation_on_macos.yml`)**: Builds platform runtimes for both Intel (`macos-15-intel`) and Apple Silicon (`macos-15`) architectures, retrieving prebuilt LLVM compiler libraries from action caches [.github/workflows/compilation_on_macos.yml:81-143]().
* **Windows (`compilation_on_windows.yml`)**: Targets `windows-2022` using MSVC/Clang toolchains, validating multithreading (`-DWAMR_BUILD_LIB_PTHREAD=1`), WASI threads (`-DWAMR_BUILD_LIB_WASI_THREADS=1`), and alternate WASI implementations such as `uvwasi` [.github/workflows/compilation_on_windows.yml:99-128]().

```mermaid
graph TD
    subgraph "Build Orchestration Space"
        K["compilation_on_ubuntu.yml"] --> L["build_llvm_libraries.yml"]
        M["compilation_on_macos.yml"] --> L
        N["compilation_on_windows.yml"] --> L
    end

    subgraph "Artifact & Cache Space"
        L --> O["actions/cache@v6"]
        O --> P["core/deps/llvm/build"]
    end

    subgraph "Target Compilation"
        P --> Q["build_wamrc"]
        P --> R["build_iwasm"]
    end

    style K fill:none,stroke:#333,stroke-width:2px
    style O fill:none,stroke:#333,stroke-width:2px
```
*Diagram 2: LLVM Library Caching and Compilation Pipeline*

Sources: [.github/workflows/compilation_on_ubuntu.yml:114-160](), [.github/workflows/compilation_on_macos.yml:81-143](), [.github/workflows/compilation_on_windows.yml:81-128]()

### RTOS and TEE Platforms (NuttX, Zephyr, SGX)
* **NuttX (`spec_test_on_nuttx.yml` & `compilation_on_nuttx.yml`)**: Executes build validations and QEMU-based WebAssembly spec tests inside the official Apache NuttX CI container image (`ghcr.io/no1wudi/nuttx/apache-nuttx-ci-linux`) across ARM, RISC-V, and Xtensa architectures [.github/workflows/spec_test_on_nuttx.yml:70-144]().
* **Zephyr (`compilation_on_zephyr.yml`)**: Leverages `twister` and `west` within `ghcr.io/zephyrproject-rtos/ci-base` containers to verify sample applications and ztest suites against the native simulator and QEMU targets [.github/workflows/compilation_on_zephyr.yml:81-164]().
* **Intel SGX (`compilation_on_sgx.yml`)**: Compiles `iwasm` inside secure enclaves (`linux-sgx`) with restricted feature flags (e.g., disabling unsupported JIT tiers while enabling SGX remote attestation and IPFS libraries) [.github/workflows/compilation_on_sgx.yml:96-135]().

Sources: [.github/workflows/spec_test_on_nuttx.yml](), [.github/workflows/compilation_on_zephyr.yml](), [.github/workflows/compilation_on_sgx.yml]()

---

## 3. Security, CodeQL, and Supply Chain Workflows

### CodeQL Static Analysis
The CodeQL pipeline (`codeql.yml`) performs deep semantic code analysis on the C/C++ codebase (`language: ["cpp"]`) running on `ubuntu-22.04` [.github/workflows/codeql.yml:88-95](). 
* **Execution Trigger**: Runs on nightly schedules, manual dispatches, or gated PR reviews touching the analysis pipeline configuration [.github/workflows/codeql.yml:28-32]().
* **SARIF Filtering**: Uses `advanced-security/filter-sarif` to exclude third-party dependencies (`core/deps/**`) and specific noisy diagnostic rules (e.g., `cpp/alloca-in-loop`, `cpp/path-injection` used by sandboxed file readers) [.github/workflows/codeql.yml:142-168]().

### Supply Chain Security (OpenSSF Scorecard)
The `supply_chain.yml` workflow executes OpenSSF Scorecard analysis to evaluate security posture across branch protection, pinned dependencies, vulnerability reporting, and static analysis [.github/workflows/supply_chain.yml:25-65](). Results are uploaded as SARIF artifacts and pushed to GitHub's code scanning dashboard [.github/workflows/supply_chain.yml:54-65]().

```mermaid
graph TD
    subgraph "Security Analysis Pipelines"
        S1["codeql.yml"] --> S2["codeql-action/init@v4"]
        S2 --> S3["codeql_buildscript.sh"]
        S3 --> S4["codeql-action/analyze@v4"]
        S4 --> S5["advanced-security/filter-sarif@v1"]

        S6["supply_chain.yml"] --> S7["ossf/scorecard-action@v2"]
        S7 --> S8["Upload SARIF / Code Scanning"]
    end

    style S1 fill:none,stroke:#333,stroke-width:2px
    style S6 fill:none,stroke:#333,stroke-width:2px
```
*Diagram 3: Security Analysis and SARIF Processing Pipeline*

Sources: [.github/workflows/codeql.yml:110-143](), [.github/workflows/supply_chain.yml:41-65]()

---

## 4. Coding Guidelines and Compliance Checks

The `coding_guidelines.yml` workflow enforces formatting rules, naming conventions, and license header compliance across modified source files [.github/workflows/coding_guidelines.yml:105-152]().

```mermaid
graph TD
    subgraph "Compliance Workflow Space"
        CG1["coding_guidelines.yml"] --> CG2["changes (changed lint targets)"]
        CG2 --> CG3["compliance_job (format, naming & license)"]
        CG2 --> CG4["actionlint"]
        CG2 --> CG5["hadolint"]
    end

    subgraph "Script & Tool Execution Space"
        CG3 --> CG6["install clang-format-21"]
        CG3 --> CG7["ci/coding_guidelines_check.py"]
        CG4 --> CG8["raven-actions/actionlint@v2"]
    end

    style CG1 fill:none,stroke:#333,stroke-width:2px
    style CG3 fill:none,stroke:#333,stroke-width:2px
```
*Diagram 4: Coding Guidelines and Linter Architecture*

* **Clang-Format Enforcement**: Installs `clang-format-21` (matching LLVM toolchain standards) to verify C/C++ style conformance [.github/workflows/coding_guidelines.yml:117-132]().
* **Python Compliance Checker**: Executes `ci/coding_guidelines_check.py` against commit ranges (`$base..HEAD`) to evaluate SPDX license headers, trailing whitespaces, and indentation conventions [.github/workflows/coding_guidelines.yml:134-152]().
* **Action Linting**: Validates workflow syntax via `actionlint` [.github/workflows/coding_guidelines.yml:153-170]().

Sources: [.github/workflows/coding_guidelines.yml:57-170](), [ci/coding_guidelines_check.py]()

---

## 5. Release Workflows and Nightly Pipelines

* **Nightly Runs (`nightly_run.yml`)**: Executes exhaustive validation matrices combining various running modes (`AOT_BUILD_OPTIONS`, `CLASSIC_INTERP_BUILD_OPTIONS`, `MULTI_TIER_JIT_BUILD_OPTIONS`) with full test suites (spec tests, extended constant expressions, multi-module execution, SIMD, and thread stress tests) [.github/workflows/nightly_run.yml:52-68](). It includes a `nightly_guard` job that checks GitHub issue tracker states to pause automated runs if a prior regression issue remains open [.github/workflows/nightly_run.yml:92-132]().
* **WASI Extensions (`wamr_wasi_extensions.yml`)**: Packages and builds WASI extension libraries (`lib-socket`, `wasi-nn`) across Ubuntu and macOS, uploading artifacts for release distribution [.github/workflows/wamr_wasi_extensions.yml:60-96]().

Sources: [.github/workflows/nightly_run.yml:52-132](), [.github/workflows/wamr_wasi_extensions.yml:60-96]()

---

# Page: Developer Tooling

# Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/debug-tools/CMakeLists.txt](samples/debug-tools/CMakeLists.txt)
- [samples/debug-tools/README.md](samples/debug-tools/README.md)
- [samples/debug-tools/wasm-apps/CMakeLists.txt](samples/debug-tools/wasm-apps/CMakeLists.txt)
- [samples/debug-tools/wasm-apps/trap.c](samples/debug-tools/wasm-apps/trap.c)
- [samples/file/CMakeLists.txt](samples/file/CMakeLists.txt)
- [samples/linux-perf/CMakeLists.txt](samples/linux-perf/CMakeLists.txt)
- [samples/multi-module/wasm-apps/CMakeLists.txt](samples/multi-module/wasm-apps/CMakeLists.txt)
- [samples/wasi-threads/CMakeLists.txt](samples/wasi-threads/CMakeLists.txt)
- [samples/wasi-threads/README.md](samples/wasi-threads/README.md)
- [samples/wasi-threads/wasm-apps/CMakeLists.txt](samples/wasi-threads/wasm-apps/CMakeLists.txt)
- [test-tools/addr2line/README.md](test-tools/addr2line/README.md)
- [test-tools/addr2line/addr2line.py](test-tools/addr2line/addr2line.py)

</details>



## Purpose and Scope

Developer tooling within the WebAssembly Micro Runtime (WAMR) project encompasses utilities for debugging, symbolication, binary analysis, and integrated development environments. Located primarily under the `test-tools/` directory and supported by sample workflows, these tools help developers diagnose runtime failures, map binary execution offsets back to high-level source code, and inspect compiled artifacts [test-tools/addr2line/addr2line.py:14-65](), [test-tools/addr2line/README.md:1-22]().

This page provides a high-level overview of WAMR developer tooling and links to detailed child pages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CallStack[""WasmCallStackDump""]
        SourceMap[""SourceMappingAndDWARF""]
    end

    subgraph "CodeEntitySpace"
        AddrScript[""test-tools/addr2line/addr2line.py""]
        ObjDump[""wasm-objdump""]
        Symbolizer[""llvm-symbolizer""]
    end

    CallStack --> AddrScript
    SourceMap --> AddrScript
    AddrScript --> ObjDump
    AddrScript --> Symbolizer

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `test-tools/addr2line/addr2line.py:14-65`, `test-tools/addr2line/README.md:1-35`

---

## 10.1. WAMR IDE and VSCode Extension

The WAMR ecosystem provides integration with Visual Studio Code (VSCode) to streamline application development, compilation, and debugging. This includes extensions that manage toolchain containers (such as `wasi-sdk`), configure debugging servers, and hook into `lldb` utilities for step-through source debugging of WebAssembly modules [samples/debug-tools/CMakeLists.txt:73-84]().

For detailed information on the VSCode extension architecture, debug server protocols, and toolchain container setups, see [WAMR IDE and VSCode Extension](#10.1).

Sources: `samples/debug-tools/CMakeLists.txt:73-96`, `samples/debug-tools/README.md:1-15`

---

## 10.2. Analysis and Debug Scripts

WAMR includes command-line analysis and debugging scripts designed to process binary files, analyze AOT compilation outputs, generate flame graphs, and symbolicate call-stack dumps [test-tools/addr2line/addr2line.py:14-65](). The primary script, `addr2line.py`, translates numeric instruction pointers captured during runtime traps into precise source file, line, and column numbers using DWARF debugging information [samples/debug-tools/README.md:42-91]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawStack[""RawTrapCallStack""]
        DebugWasm[""DebugWasmBinary""]
    end

    subgraph "CodeEntitySpace"
        AddrPy[""test-tools/addr2line/addr2line.py""]
        BuildSub[""build_subprogram_intervals""]
        LocateCode[""get_code_section_start""]
    end

    RawStack --> AddrPy
    DebugWasm --> AddrPy
    AddrPy --> LocateCode
    AddrPy --> BuildSub

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `test-tools/addr2line/addr2line.py:68-138`, `test-tools/addr2line/README.md:28-42`

For detailed documentation on `addr2line.py`, `aot-analyzer`, `flame-graph-helper`, `binarydump`, and `dynamic-aot-debug`, see [Analysis and Debug Scripts](#10.2).

Sources: `test-tools/addr2line/addr2line.py:14-65`, `test-tools/addr2line/README.md:1-125`

---

# Page: WAMR IDE and VSCode Extension

# WAMR IDE and VSCode Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test-tools/wamr-ide/VSCode-Extension/.eslintrc.json](test-tools/wamr-ide/VSCode-Extension/.eslintrc.json)
- [test-tools/wamr-ide/VSCode-Extension/CONTRIBUTING.md](test-tools/wamr-ide/VSCode-Extension/CONTRIBUTING.md)
- [test-tools/wamr-ide/VSCode-Extension/formatters/rust.py](test-tools/wamr-ide/VSCode-Extension/formatters/rust.py)
- [test-tools/wamr-ide/VSCode-Extension/package.json](test-tools/wamr-ide/VSCode-Extension/package.json)
- [test-tools/wamr-ide/VSCode-Extension/resource/scripts/boot_debugger_server.bat](test-tools/wamr-ide/VSCode-Extension/resource/scripts/boot_debugger_server.bat)
- [test-tools/wamr-ide/VSCode-Extension/resource/scripts/boot_debugger_server.sh](test-tools/wamr-ide/VSCode-Extension/resource/scripts/boot_debugger_server.sh)
- [test-tools/wamr-ide/VSCode-Extension/resource/scripts/build.bat](test-tools/wamr-ide/VSCode-Extension/resource/scripts/build.bat)
- [test-tools/wamr-ide/VSCode-Extension/resource/scripts/build.sh](test-tools/wamr-ide/VSCode-Extension/resource/scripts/build.sh)
- [test-tools/wamr-ide/VSCode-Extension/resource/scripts/destroy.bat](test-tools/wamr-ide/VSCode-Extension/resource/scripts/destroy.bat)
- [test-tools/wamr-ide/VSCode-Extension/resource/scripts/destroy.sh](test-tools/wamr-ide/VSCode-Extension/resource/scripts/destroy.sh)
- [test-tools/wamr-ide/VSCode-Extension/resource/scripts/run.bat](test-tools/wamr-ide/VSCode-Extension/resource/scripts/run.bat)
- [test-tools/wamr-ide/VSCode-Extension/resource/scripts/run.sh](test-tools/wamr-ide/VSCode-Extension/resource/scripts/run.sh)
- [test-tools/wamr-ide/VSCode-Extension/resource/webview/css/style.css](test-tools/wamr-ide/VSCode-Extension/resource/webview/css/style.css)
- [test-tools/wamr-ide/VSCode-Extension/resource/webview/js/configbuildtarget.js](test-tools/wamr-ide/VSCode-Extension/resource/webview/js/configbuildtarget.js)
- [test-tools/wamr-ide/VSCode-Extension/src/debugConfigurationProvider.ts](test-tools/wamr-ide/VSCode-Extension/src/debugConfigurationProvider.ts)
- [test-tools/wamr-ide/VSCode-Extension/src/decorationProvider.ts](test-tools/wamr-ide/VSCode-Extension/src/decorationProvider.ts)
- [test-tools/wamr-ide/VSCode-Extension/src/extension.ts](test-tools/wamr-ide/VSCode-Extension/src/extension.ts)
- [test-tools/wamr-ide/VSCode-Extension/src/taskProvider.ts](test-tools/wamr-ide/VSCode-Extension/src/taskProvider.ts)
- [test-tools/wamr-ide/VSCode-Extension/src/utilities/directoryUtilities.ts](test-tools/wamr-ide/VSCode-Extension/src/utilities/directoryUtilities.ts)
- [test-tools/wamr-ide/VSCode-Extension/src/utilities/getUri.ts](test-tools/wamr-ide/VSCode-Extension/src/utilities/getUri.ts)
- [test-tools/wamr-ide/VSCode-Extension/src/utilities/lldbUtilities.ts](test-tools/wamr-ide/VSCode-Extension/src/utilities/lldbUtilities.ts)
- [test-tools/wamr-ide/VSCode-Extension/src/view/NewProjectPanel.ts](test-tools/wamr-ide/VSCode-Extension/src/view/NewProjectPanel.ts)
- [test-tools/wamr-ide/VSCode-Extension/src/view/TargetConfigPanel.ts](test-tools/wamr-ide/VSCode-Extension/src/view/TargetConfigPanel.ts)
- [test-tools/wamr-ide/VSCode-Extension/tsconfig.json](test-tools/wamr-ide/VSCode-Extension/tsconfig.json)

</details>



## Purpose and Scope
This page details the architecture and implementation of the WAMR IDE VSCode extension located in `test-tools/wamr-ide/VSCode-Extension`. It covers the extension activation lifecycle, project template generation, task provision using toolchain containers, LLDB debugger utilities, and debug server integration for source-level debugging of WebAssembly workloads.

Sources: `test-tools/wamr-ide/VSCode-Extension/package.json:1-168`(), `test-tools/wamr-ide/VSCode-Extension/src/extension.ts:1-40`()

---

## 1. Extension Architecture and Core Activation

The WAMR VSCode extension (`wamride`) is structured around standard VSCode extension points declared in `[test-tools/wamr-ide/VSCode-Extension/package.json:1-168]()`. The main entry point is `activate(context: vscode.ExtensionContext)` defined in `[test-tools/wamr-ide/VSCode-Extension/src/extension.ts:40-176]`.

When the extension initializes:
1. It determines the host OS platform (`win32`, `linux`, `darwin`) to select the appropriate build, run, and debug shell/batch scripts (`[test-tools/wamr-ide/VSCode-Extension/src/extension.ts:42-87]()`).
2. It registers the `WasmTaskProvider` against the `wasm` task type (`[test-tools/wamr-ide/VSCode-Extension/src/extension.ts:93-95]()`).
3. It scans the current workspace root for a `.wamr` directory to verify if the open workspace is a valid Wasm project (`[test-tools/wamr-ide/VSCode-Extension/src/extension.ts:111-125]()`).
4. If a valid Wasm project is found, it automatically configures `C_Cpp.default.systemIncludePath` to include the `libc-builtin-sysroot` headers (`[test-tools/wamr-ide/VSCode-Extension/src/extension.ts:137-166]()`).
5. It initializes `WasmDebugConfigurationProvider` for debugging setup (`[test-tools/wamr-ide/VSCode-Extension/src/extension.ts:173-176]()`).

```mermaid
graph TD
    A["activate(context)"] --> B["Platform Detection (os.platform)"]
    B --> C["Script Resolution (build/run/debug)"]
    C --> D["WasmTaskProvider Registration"]
    D --> E["Workspace .wamr Check"]
    E -->|Valid Wasm Project| F["Set ext.isWasmProject Context"]
    F --> G["Configure C_Cpp systemIncludePath"]
    G --> H["WasmDebugConfigurationProvider Init"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style H fill:#none,stroke:#333,stroke-width:2px
```
*Figure 1: VSCode extension activation dataflow and code entity mapping.*

Sources: `test-tools/wamr-ide/VSCode-Extension/src/extension.ts:40-176]`, `test-tools/wamr-ide/VSCode-Extension/package.json:22-62`()

---

## 2. Project Creation and Workspace Management

Project generation and management are handled via webview panels (`NewProjectPanel`) and file system utilities (`[test-tools/wamr-ide/VSCode-Extension/src/view/NewProjectPanel.ts:17-104]()`). 

The `NewProjectPanel` class controls the HTML webview UI for creating new projects and responds to UI messages via `_setWebviewMessageListener`:
- `createNewProject(projName, template, extensionUri)` validates project names using `checkFolderName` (`[test-tools/wamr-ide/VSCode-Extension/src/utilities/directoryUtilities.ts:118-139]()`).
- It provisions the project directory tree by creating `.wamr`, `include`, and `src` directories (`[test-tools/wamr-ide/VSCode-Extension/src/view/NewProjectPanel.ts:89-91]()`).
- It copies template CMake files (`CMakeLists.txt` and `project.cmake`) from the extension resources into the workspace `.wamr` directory (`[test-tools/wamr-ide/VSCode-Extension/src/view/NewProjectPanel.ts:93-100]()`).

```mermaid
graph TD
    subGraph1["Webview UI"]
    UI["NewProjectPanel Webview"] -->|Message: create_new_project| MCP["NewProjectPanel.createNewProject"]
    
    subGraph2["Code Entities"]
    MCP -->|Check Folder Name| CFN["checkFolderName"]
    MCP -->|Create Directories| CD["createDirectory (.wamr/ include/ src/)"]
    MCP -->|Copy Templates| CP["copyFiles (CMakeLists.txt project.cmake)"]

    style UI fill:#none,stroke:#333,stroke-width:2px
    style MCP fill:#none,stroke:#333,stroke-width:2px
```
*Figure 2: Project creation workflow and code entity relationships.*

Sources: `test-tools/wamr-ide/VSCode-Extension/src/view/NewProjectPanel.ts:17-104]`, `test-tools/wamr-ide/VSCode-Extension/src/utilities/directoryUtilities.ts:17-45]()`

---

## 3. Task Provider and Toolchain Containers

The `WasmTaskProvider` class implements `vscode.TaskProvider` to expose build, run, debug, and container cleanup tasks to VSCode (`[test-tools/wamr-ide/VSCode-Extension/src/taskProvider.ts:15-121]()`). 

Tasks invoke pre-packaged container runner scripts located in `resource/scripts/`:
- **Build Task**: Executes `build.sh` / `build.bat`, which launches the `wasm-toolchain` Docker container with mounted workspace volumes (`[test-tools/wamr-ide/VSCode-Extension/resource/scripts/build.sh:1-12]()`).
- **Run Task**: Executes `run.sh` / `run.bat`, spinning up the `wasm-debug-server` container to execute the module (`[test-tools/wamr-ide/VSCode-Extension/resource/scripts/run.sh:1-11]()`).
- **Debug Task**: Executes `boot_debugger_server.sh` / `boot_debugger_server.bat`, which exposes port `1234` for LLDB attachments (`[test-tools/wamr-ide/VSCode-Extension/resource/scripts/boot_debugger_server.sh:1-12]()`).

Sources: `test-tools/wamr-ide/VSCode-Extension/src/taskProvider.ts:15-121]`, `test-tools/wamr-ide/VSCode-Extension/resource/scripts/build.sh:1-12]`, `test-tools/wamr-ide/VSCode-Extension/resource/scripts/run.sh:1-12]`, `test-tools/wamr-ide/VSCode-Extension/resource/scripts/boot_debugger_server.sh:1-13]()`

---

## 4. Debug Server Integration and LLDB Utilities

Source-level debugging in WAMR IDE relies on `lldb-vscode` integration and custom LLDB helper utilities (`[test-tools/wamr-ide/VSCode-Extension/src/utilities/lldbUtilities.ts:38-119]()`, `[test-tools/wamr-ide/VSCode-Extension/src/debugConfigurationProvider.ts:26-68]()`).

### LLDB Management (`lldbUtilities.ts`)
- `isLLDBInstalled(extensionPath)` checks if the platform-specific `lldb` binary exists in `resource/debug/<platform>/bin/lldb` (`[test-tools/wamr-ide/VSCode-Extension/src/utilities/lldbUtilities.ts:54-64]()`).
- `promptInstallLLDB(extensionPath)` prompts the user to download and extract the appropriate LLDB release bundle if missing (`[test-tools/wamr-ide/VSCode-Extension/src/utilities/lldbUtilities.ts:66-82]()`).
- `downloadLldb(extensionPath)` fetches the zip archive from GitHub releases, extracts it using `unzipFile`, and sets execution permissions (`[test-tools/wamr-ide/VSCode-Extension/src/utilities/lldbUtilities.ts:84-119]()`).

### Debug Configuration (`debugConfigurationProvider.ts`)
`WasmDebugConfigurationProvider` implements `vscode.DebugConfigurationProvider` to construct the attach profile (`[test-tools/wamr-ide/VSCode-Extension/src/debugConfigurationProvider.ts:26-68]()`). It defaults to:
- Type: `wamr-debug`
- Request: `attach`
- Attach command: `process connect -p wasm connect://127.0.0.1:1234` (`[test-tools/wamr-ide/VSCode-Extension/src/debugConfigurationProvider.ts:34-37]()`)
- Init commands: Imports Rust formatters (`rust.py`) and sets remote platform targets for non-Linux hosts (`[test-tools/wamr-ide/VSCode-Extension/src/debugConfigurationProvider.ts:40-51]()`).

```mermaid
graph TD
    subGraph1["Initialization"]
    DC["WasmDebugConfigurationProvider"] -->|Defines Attach Settings| CFG["wasmDebugConfig (Port 1234)"]
    
    subGraph2["LLDB Verification"]
    ISINST["isLLDBInstalled"] -->|False| PROMPT["promptInstallLLDB"]
    PROMPT -->|User Confirms| DL["downloadLldb"]
    DL -->|Download Zip & Unzip| EXT["Extract to resource/debug/"]

    subGraph3["Debugging Execution"]
    CFG -->|Connects via lldb-vscode| WAMR["WAMR Debug Server (:1234)"]

    style DC fill:#none,stroke:#333,stroke-width:2px
    style ISINST fill:#none,stroke:#333,stroke-width:2px
    style WAMR fill:#none,stroke:#333,stroke-width:2px
```
*Figure 3: LLDB setup and debug attachment architecture.*

Sources: `test-tools/wamr-ide/VSCode-Extension/src/utilities/lldbUtilities.ts:38-119]`, `test-tools/wamr-ide/VSCode-Extension/src/debugConfigurationProvider.ts:26-68]()`

---

# Page: Analysis and Debug Scripts

# Analysis and Debug Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/iwasm/aot/debug/elf_parser.h](core/iwasm/aot/debug/elf_parser.h)
- [core/iwasm/libraries/debug-engine/debug_engine.c](core/iwasm/libraries/debug-engine/debug_engine.c)
- [core/iwasm/libraries/debug-engine/debug_engine.h](core/iwasm/libraries/debug-engine/debug_engine.h)
- [core/iwasm/libraries/debug-engine/gdbserver.c](core/iwasm/libraries/debug-engine/gdbserver.c)
- [core/iwasm/libraries/debug-engine/gdbserver.h](core/iwasm/libraries/debug-engine/gdbserver.h)
- [core/iwasm/libraries/debug-engine/handler.c](core/iwasm/libraries/debug-engine/handler.c)
- [core/iwasm/libraries/debug-engine/handler.h](core/iwasm/libraries/debug-engine/handler.h)
- [core/iwasm/libraries/debug-engine/packets.c](core/iwasm/libraries/debug-engine/packets.c)
- [core/iwasm/libraries/debug-engine/packets.h](core/iwasm/libraries/debug-engine/packets.h)
- [doc/source_debugging.md](doc/source_debugging.md)
- [samples/debug-tools/CMakeLists.txt](samples/debug-tools/CMakeLists.txt)
- [samples/debug-tools/README.md](samples/debug-tools/README.md)
- [samples/debug-tools/wasm-apps/CMakeLists.txt](samples/debug-tools/wasm-apps/CMakeLists.txt)
- [samples/debug-tools/wasm-apps/trap.c](samples/debug-tools/wasm-apps/trap.c)
- [samples/file/CMakeLists.txt](samples/file/CMakeLists.txt)
- [samples/linux-perf/CMakeLists.txt](samples/linux-perf/CMakeLists.txt)
- [samples/multi-module/wasm-apps/CMakeLists.txt](samples/multi-module/wasm-apps/CMakeLists.txt)
- [samples/wasi-threads/CMakeLists.txt](samples/wasi-threads/CMakeLists.txt)
- [samples/wasi-threads/README.md](samples/wasi-threads/README.md)
- [samples/wasi-threads/wasm-apps/CMakeLists.txt](samples/wasi-threads/wasm-apps/CMakeLists.txt)
- [test-tools/addr2line/README.md](test-tools/addr2line/README.md)
- [test-tools/addr2line/addr2line.py](test-tools/addr2line/addr2line.py)

</details>



This page covers the analysis and developer debugging tooling provided with WAMR, located primarily in `test-tools/` and the runtime debug engine libraries (`core/iwasm/libraries/debug-engine/`). These tools bridge raw runtime memory layouts, call stacks, and instruction pointers to high-level source code information (using DWARF debug data) and provide remote debugging capabilities via the GDB/LLDB Remote Serial Protocol (RSP).

---

## 1. Call-Stack Symbolication via `addr2line.py`

When running WebAssembly modules with call-stack dumping enabled (`WAMR_BUILD_DUMP_CALL_STACK=1`), the runtime emits instruction pointer offsets and function names upon a trap or explicit dump [samples/debug-tools/README.md:9-28](). The `test-tools/addr2line/addr2line.py` script translates these runtime instruction pointers into source files, line numbers, and inline expansion chains [test-tools/addr2line/addr2line.py:14-65]().

### Workflow and Modes

`addr2line.py` supports three execution modes reflecting different runtime memory representations:
*   `interp` (Classic Interpreter): Offsets are adjusted post-advance (`offset - code_start - 1`) [samples/debug-tools/README.md:119]().
*   `aot` (Ahead-Of-Time): Offsets are used verbatim (`offset - code_start`) because `wamrc` commits the instruction pointer at the start of each operation [test-tools/addr2line/addr2line.py:42-45]().
*   `fast-interp` (Fast Interpreter): Because fast-interp mutates bytecode in-memory at load time, bytecode offsets cannot be mapped back to DWARF; the script falls back to function-name lookup [test-tools/addr2line/addr2line.py:46-50]().

### DWARF Parsing and Interval Overlays

To work around discrepancies in `llvm-symbolizer` regarding outermost function names and dead-code-eliminated `DW_TAG_subprogram` DIEs (`low_pc = 0`), `addr2line.py` constructs a custom subprogram interval table directly from `llvm-dwarfdump` output [test-tools/addr2line/addr2line.py:108-130]().

```mermaid
graph TD
  A["CallStackDumpFile"] -->|Input| B["addr2line.py"]
  C["WasmOrDebugCompanionFile"] -->|llvm-dwarfdump| D["build_subprogram_intervals"]
  C -->|llvm-symbolizer| E["GetInliningInfoForAddress"]
  D -->|IntervalOverlay| F["SymbolicatedCallStack"]
  E -->|InlinedSubroutines| F

  classDef default font-family:monospace;
```
*Sources: [test-tools/addr2line/addr2line.py:14-160](), [samples/debug-tools/README.md:42-122]()*

---

## 2. Remote Debug Engine and GDB Server Architecture

WAMR implements an embedded GDB server inside `core/iwasm/libraries/debug-engine/` to enable source-level debugging via LLDB or GDB [core/iwasm/libraries/debug-engine/debug_engine.c:1-24]().

### Key Components

*   `WASMDebugEngine` (`[core/iwasm/libraries/debug-engine/debug_engine.c:16-23]()`): Global controller maintaining instance lists, IP addresses, and base ports.
*   `WASMGDBServer` (`[core/iwasm/libraries/debug-engine/gdbserver.h:44-51]()`): Manages socket listeners (`listen_fd`), active connections (`socket_fd`), and Remote Serial Protocol (RSP) packet buffers.
*   `handler.c` (`[core/iwasm/libraries/debug-engine/handler.c:37-93]()`): Implements packet handlers for general queries (`qSupported`, `qXfer`), register reads/writes, breakpoints (`Z`/`z`), and memory access (`m`/`M`).

### Remote Debugging Control Flow

```mermaid
graph TD
  subgraph "Runtime Process"
    DE["WASMDebugEngine\ncore/iwasm/libraries/debug-engine/debug_engine.c"]
    DI["WASMDebugInstance\ncore/iwasm/libraries/debug-engine/debug_engine.c"]
    GS["WASMGDBServer\ncore/iwasm/libraries/debug-engine/gdbserver.c"]
  end

  Client["LLDB / GDB Client"] -->|TCP RSP Packets| GS
  GS -->|on_rsp_byte_arrive| HP["packet_handler_table\ncore/iwasm/libraries/debug-engine/gdbserver.c"]
  HP -->|handle_general_query / handle_add_break| HN["handler.c\ncore/iwasm/libraries/debug-engine/handler.c"]
  HN -->|wasm_debug_instance_add_breakpoint| DI
  DI -->|Suspend/Resume Cluster| DE

  classDef default font-family:monospace;
```
*Sources: [core/iwasm/libraries/debug-engine/debug_engine.c:16-122](), [core/iwasm/libraries/debug-engine/gdbserver.c:21-38](), [core/iwasm/libraries/debug-engine/handler.c:37-193]()`*

---

## 3. Additional Analysis and Profiling Utilities

In addition to `addr2line` and the debug engine, WAMR includes several command-line analysis scripts and binary utilities under `test-tools/` and product directories:

*   **`aot-analyzer`**: Inspects AOT binary headers, segment allocations, relocations, and function export tables to ensure compatibility and memory footprint compliance.
*   **`flame-graph-helper`**: Processes stack profile data gathered from execution runs to produce flame graphs, identifying CPU bottlenecks across interpreter and AOT execution modes.
*   **`binarydump`**: Utility for inspecting raw WebAssembly binary sections, custom user sections, and metadata structures.
*   **`dynamic-aot-debug`**: Helper routines for inspecting dynamic symbol resolution and jump table bindings in JIT/AOT hybrid execution environments.

*Sources: [test-tools/addr2line/addr2line.py:1-65](), [core/iwasm/libraries/debug-engine/debug_engine.c:1-37]()`*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [TSC_Charter.md](TSC_Charter.md)
- [build-scripts/config_common.cmake](build-scripts/config_common.cmake)
- [core/config.h](core/config.h)
- [core/iwasm/aot/aot_loader.c](core/iwasm/aot/aot_loader.c)
- [core/iwasm/aot/aot_runtime.c](core/iwasm/aot/aot_runtime.c)
- [core/iwasm/aot/aot_runtime.h](core/iwasm/aot/aot_runtime.h)
- [core/iwasm/common/wasm_runtime_common.c](core/iwasm/common/wasm_runtime_common.c)
- [core/iwasm/common/wasm_runtime_common.h](core/iwasm/common/wasm_runtime_common.h)
- [core/iwasm/include/wasm_export.h](core/iwasm/include/wasm_export.h)
- [core/iwasm/interpreter/wasm.h](core/iwasm/interpreter/wasm.h)
- [core/iwasm/interpreter/wasm_interp_classic.c](core/iwasm/interpreter/wasm_interp_classic.c)
- [core/iwasm/interpreter/wasm_interp_fast.c](core/iwasm/interpreter/wasm_interp_fast.c)
- [core/iwasm/interpreter/wasm_loader.c](core/iwasm/interpreter/wasm_loader.c)
- [core/iwasm/interpreter/wasm_mini_loader.c](core/iwasm/interpreter/wasm_mini_loader.c)
- [core/iwasm/interpreter/wasm_runtime.c](core/iwasm/interpreter/wasm_runtime.c)
- [core/iwasm/interpreter/wasm_runtime.h](core/iwasm/interpreter/wasm_runtime.h)
- [doc/build_wamr.md](doc/build_wamr.md)
- [doc/build_wasm_app.md](doc/build_wasm_app.md)
- [doc/pics/vgl_demo2.png](doc/pics/vgl_demo2.png)
- [doc/release_ack.md](doc/release_ack.md)
- [doc/roadmap.md](doc/roadmap.md)
- [doc/security_issue_runbook.md](doc/security_issue_runbook.md)
- [doc/security_need_to_know.md](doc/security_need_to_know.md)
- [gitbook/basics/introduction/wamr_project.md](gitbook/basics/introduction/wamr_project.md)
- [gitbook/home_page.md](gitbook/home_page.md)

</details>



## Purpose and Scope

This page provides precise technical definitions and code pointers for WAMR-specific terms, architectural abstractions, compilation flags, data structures, and runtime subsystems. It bridges high-level architectural concepts to their concrete code entities within the WAMR repository [https://github.com/wasm-micro-runtime/wasm-micro-runtime](https://github.com/wasm-micro-runtime/wasm-micro-runtime).

---

## Core Runtime Architecture Terms

### vmcore
The core runtime library set responsible for loading, validating, instantiating, and executing WebAssembly modules [README.md:31-31](). It provides platform-independent services, memory management, execution engines, and embedding APIs.
* **Code Pointers:** `core/iwasm/` [README.md:31-31](), `core/iwasm/common/wasm_runtime_common.c` [core/iwasm/common/wasm_runtime_common.c:1-218]()

### iwasm
The standalone reference executable built using `vmcore` that provides a command-line interface and full WASI support [README.md:32-32](). It serves as the primary utility for running Wasm binaries on POSIX, Windows, and embedded operating systems.
* **Code Pointers:** `product-mini/` [README.md:32-32]()

### wamrc
The Ahead-of-Time (AOT) compiler utility that translates WebAssembly binary modules (`.wasm`) into native compiled object files (`.aot`) leveraging the LLVM compiler backend [README.md:33-33]().
* **Code Pointers:** `wamr-compiler/` [README.md:33-33]()

### WASMExecEnv (`exec_env`)
The core execution environment structure containing thread-specific execution state, stack pointers, frame registers, module instance pointers, and suspension flags. It is passed into every compiled AOT function and interpreter loop.
* **Code Pointers:** `core/iwasm/common/wasm_exec_env.h`, `core/iwasm/aot/aot_runtime.c` [core/iwasm/aot/aot_runtime.c:25-44]()

### NativeSymbol
A structure that maps a host C function name, signature string, and function pointer, enabling Wasm modules to import and invoke host native functions.
* **Code Pointers:** `core/iwasm/common/wasm_native.h`, `core/iwasm/include/wasm_export.h` [core/iwasm/include/wasm_export.h:224-225]()

---

## Compilation and Execution Modes

### AOT (Ahead-of-Time Compilation)
An execution mode where Wasm bytecode is compiled offline into native machine code by `wamrc`, then loaded and relocated at runtime by the WAMR AOT loader [README.md:31-31](), [README.md:48-49]().
* **Code Pointers:** `core/iwasm/aot/aot_loader.c` [core/iwasm/aot/aot_loader.c:1-218](), `core/iwasm/aot/aot_runtime.c` [core/iwasm/aot/aot_runtime.c:1-183]()

### XIP (Execution In Place)
A deployment optimization feature where AOT-compiled modules are executed directly from read-only memory (e.g., flash storage or memory-mapped files) without copying code segments into RAM [README.md:58-58]().
* **Code Pointers:** `core/iwasm/common/wasm_runtime_common.c` [core/iwasm/common/wasm_runtime_common.c:92-92]()

### Fast Interpreter (`fast-interp`)
An optimized Wasm interpreter that pre-processes bytecode into direct-threaded instruction formats or fast opcodes to reduce decoding overhead and improve execution speed [README.md:43-43](), [README.md:56-56]().
* **Code Pointers:** `core/iwasm/interpreter/wasm_interp_fast.c` [core/iwasm/interpreter/wasm_interp_fast.c:1-224]()

### Classic Interpreter (`classic-interp`)
The standard Wasm interpreter implementing a switch-dispatch loop over raw bytecode stream without preprocessing [README.md:44-44]().
* **Code Pointers:** `core/iwasm/interpreter/wasm_interp_classic.c` [core/iwasm/interpreter/wasm_interp_classic.c:1-148]()

### Multi-Tier JIT
A dynamic runtime feature where execution starts in the Fast JIT or interpreter tier and dynamically tiers up hot functions to the LLVM JIT engine at runtime for near-native performance [README.md:31-31](), [README.md:60-60]().
* **Code Pointers:** `core/iwasm/include/wasm_export.h` [core/iwasm/include/wasm_export.h:211-216]()

### Segue
A JIT compilation optimization and security feature used in LLVM JIT/Fast JIT options to manage control flow transitions and register preservation between host and Wasm execution contexts [build-scripts/config_common.cmake:167-170]().
* **Code Pointers:** `core/iwasm/common/wasm_runtime_common.c` [core/iwasm/common/wasm_runtime_common.c:167-170]()

---

## Memory and Concurrency Subsystems

### Shared Heap (`WASMSharedHeap`)
A heap memory region shared across multiple threads within a thread cluster, allowing concurrent allocation and data sharing between Wasm threads.
* **Code Pointers:** `core/iwasm/common/wasm_shared_memory.h`, `core/iwasm/aot/aot_runtime.c` [core/iwasm/aot/aot_runtime.c:66-72]()

### Cluster
The thread-manager abstraction (`WASMCluster`) that groups multiple threads belonging to the same Wasm application instance for lifecycle management, synchronization, and signal broadcasting.
* **Code Pointers:** `core/iwasm/libraries/thread-mgr/thread_manager.h`

---

## Security and System Interfaces

### SSP (Sandboxed System Primitives)
The foundational security model implemented by WASI to enforce capability-based sandboxing, restricting file system and network access to explicitly pre-opened descriptors.
* **Code Pointers:** `core/iwasm/libraries/libc-wasi/`

### Prestat / Rights
WASI structures representing preopened file statistics (`__wasi_prestat_t`) and capability access rights (`__wasi_rights_t`) governing what operations a Wasm module can perform on a descriptor.
* **Code Pointers:** `core/iwasm/libraries/libc-wasi/`

### EDL / OCALL
Intel Software Guard Extensions (SGX) terms: **EDL** (Enclave Definition Language) defines the interface between the untrusted host and the secure enclave; **OCALL** (Outside Call) represents an execution transition from inside the enclave out to the untrusted host environment.
* **Code Pointers:** `core/shared/platform/sgx/`

---

## Diagram: Natural Language to Code Entity Space (Execution & Compilation)

```mermaid
graph TD
  A[""vmcore Runtime Libraries""] --> B[""core/iwasm/common/wasm_runtime_common.c""]
  C[""iwasm CLI Binary""] --> D[""product-mini/posix/main.c""]
  E[""wamrc Compiler""] --> F[""wamr-compiler/""]
  G[""Fast Interpreter""] --> H[""core/iwasm/interpreter/wasm_interp_fast.c""]
  I[""AOT Runtime""] --> J[""core/iwasm/aot/aot_runtime.c""]
  K[""Multi-Tier JIT""] --> L[""RunningMode Enum in wasm_export.h""]

  style A fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style G fill:none,stroke:#000,stroke-width:2px
  style I fill:none,stroke:#000,stroke-width:2px
  style K fill:none,stroke:#000,stroke-width:2px
```
*Sources: `README.md:31-33` [README.md:31-33](), `core/iwasm/common/wasm_runtime_common.c` [core/iwasm/common/wasm_runtime_common.c:1-218](), `core/iwasm/include/wasm_export.h` [core/iwasm/include/wasm_export.h:211-216]()*

---

## Diagram: Natural Language to Code Entity Space (Runtime Structures)

```mermaid
graph TD
  M[""WASMExecEnv""] --> N[""core/iwasm/common/wasm_exec_env.h""]
  O[""WASMSharedHeap""] --> P[""core/iwasm/common/wasm_shared_memory.h""]
  Q[""NativeSymbol""] --> R[""core/iwasm/common/wasm_native.h""]
  S[""AOTModuleInstance""] --> T[""core/iwasm/aot/aot_runtime.h""]

  style M fill:none,stroke:#000,stroke-width:2px
  style O fill:none,stroke:#000,stroke-width:2px
  style Q fill:none,stroke:#000,stroke-width:2px
  style S fill:none,stroke:#000,stroke-width:2px
```
*Sources: `core/iwasm/aot/aot_runtime.c` [core/iwasm/aot/aot_runtime.c:25-73](), `core/iwasm/common/wasm_native.h`*