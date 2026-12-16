# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-format-ignore](.clang-format-ignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [nccl_ep/LICENSE.txt](nccl_ep/LICENSE.txt)
- [nccl_ep/README.md](nccl_ep/README.md)
- [nccl_ep/ThirdPartyNotices.txt](nccl_ep/ThirdPartyNotices.txt)
- [nccl_ep/device/cft.cuh](nccl_ep/device/cft.cuh)
- [nccl_ep/nccl_ep_env.cc](nccl_ep/nccl_ep_env.cc)
- [nccl_ep/nccl_ep_env.h](nccl_ep/nccl_ep_env.h)
- [nccl_m2n/README.md](nccl_m2n/README.md)
- [nccl_m2n/src/reshard_staging.cu](nccl_m2n/src/reshard_staging.cu)
- [nccl_m2n/tests/basic_api_test_core.h](nccl_m2n/tests/basic_api_test_core.h)
- [python/pyproject.toml](python/pyproject.toml)

</details>



`nccl-extensions` is a repository of high-performance tensor communication patterns for advanced AI workloads, implemented on top of the NCCL host and device APIs [README.md:1-5](). The codebase provides two specialized C/C++ communication add-on libraries alongside a unified Python package:

* **`nccl_ep`**: An Expert Parallelism (EP) communication library optimized for token dispatch and combine operations in Mixture-of-Experts (MoE) neural network architectures [nccl_ep/README.md:1-5]().
* **`nccl_m2n`**: A Mesh-to-Mesh (M2N) tensor resharding library designed to redistribute distributed tensors across disjoint groups of GPU processes (e.g., trainer ranks and inference ranks) [nccl_m2n/README.md:3-8]().
* **Python Bindings (`python/`)**: A unified Python package (`nccl-extensions`) exposing `nccl.ep` and `nccl.m2n` facades built on top of `nccl4py` and Cython [README.md:22-25](), [python/pyproject.toml:9-11]().

```mermaid
graph TD
    subgraph PythonNamespace["Python Package (nccl-extensions)"]
        PyEp["nccl.ep Facade [python/pyproject.toml:84-92]()"]
        PyM2n["nccl.m2n Facade [python/pyproject.toml:93-97]()"]
    end

    subgraph NativeLibraries["Native C/C++ Add-on Libraries"]
        LibEp["libnccl_ep.so [nccl_ep/README.md:1-5]()"]
        LibM2n["libnccl_m2n.so [nccl_m2n/README.md:9-13]()"]
    end

    subgraph CoreNCCL["NCCL Underlying Runtime"]
        NcclDevice["NCCL Device API (LSA & GIN) [nccl_ep/README.md:63-64]()"]
        NcclWindow["NCCL Window API [nccl_m2n/README.md:17-20]()"]
    end

    PyEp --> LibEp
    PyM2n --> LibM2n
    LibEp --> NcclDevice
    LibM2n --> NcclWindow
```

Sources: [README.md:1-25](), [nccl_ep/README.md:1-5](), [nccl_m2n/README.md:3-20](), [python/pyproject.toml:84-97]()

---

## 1.1. Getting Started and Build Systems

The repository vendors NCCL as a git submodule located under `third_party/nccl` [README.md:73-77](). Building the project requires a compatible CUDA toolkit (CUDA 12 or CUDA 13) and matching NCCL headers [README.md:38-54](). 

The top-level `Makefile` orchestrates builds for both extensions. By default, running `make` or specific targets initializes the vendored NCCL submodule and places compiled libraries under `build/lib` and headers under `build/include` [README.md:81-95]() at the repository root. Users can customize build paths using environment variables such as `NCCL_HOME`, `NCCL_BUILDDIR`, and `BUILDDIR` [README.md:97-107]().

For detailed instructions on cloning with submodules, target options for Make and CMake, environment variables, and the final installation layout, see [Getting Started and Build Systems](#1.1).

Sources: [README.md:71-110]()

---

## 1.2. Repository Conventions and Docs

The codebase follows strict structural and coding standards. C and CUDA source files adhere to K&R brace formatting with 2-space indentation, camelCase function naming (`ncclCamelCase`), and UPPER_CASE macro conventions [CONTRIBUTING.md:76-90](). Public entry points return `ncclResult_t` and wrap external calls with appropriate error-checking macros [CONTRIBUTING.md:97-100]().

Documentation, developer guides, and release notes are maintained within subproject trees (e.g., `nccl_ep/docs/documentation/`) [nccl_ep/README.md:38-50](). Contributions are governed by the Developer Certificate of Origin (DCO) and the Apache-2.0 license, with specific third-party components (such as DeepSeek DP elements or NVTX) tracked separately [CONTRIBUTING.md:142-155](), [nccl_ep/ThirdPartyNotices.txt:1-5]().

For the full documentation tree layout, coding conventions, contributing workflows, security policies, and third-party notices, see [Repository Conventions and Docs](#1.2).

Sources: [CONTRIBUTING.md:1-166](), [nccl_ep/README.md:38-50](), [nccl_ep/ThirdPartyNotices.txt:1-5]()

---

# Page: Getting Started and Build Systems

# Getting Started and Build Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [Makefile](Makefile)
- [makefiles/common.mk](makefiles/common.mk)
- [nccl_ep/CMakeLists.txt](nccl_ep/CMakeLists.txt)
- [nccl_ep/Makefile](nccl_ep/Makefile)
- [nccl_m2n/CMakeLists.txt](nccl_m2n/CMakeLists.txt)
- [nccl_m2n/Makefile.common](nccl_m2n/Makefile.common)
- [nccl_m2n/benchmarks/CMakeLists.txt](nccl_m2n/benchmarks/CMakeLists.txt)
- [nccl_m2n/cmake/NCCLM2NConfig.cmake.in](nccl_m2n/cmake/NCCLM2NConfig.cmake.in)
- [nccl_m2n/tests/basic_api_test_local.cc](nccl_m2n/tests/basic_api_test_local.cc)

</details>



This page documents the repository layout, prerequisite initialization via Git submodules (`third_party/nccl`, `third_party/googletest`), shared compilation configurations (`makefiles/common.mk`), the top-level orchestration `Makefile`, and the respective GNU Make and CMake build systems for both `nccl_ep` and `nccl_m2n`. It also details the unified install layout under the shared `build/` directory.

Sources: [.gitmodules:1-6](), [Makefile:1-52](), [makefiles/common.mk:1-40]()

---

## 1. Submodule Management and Prerequisite Checkout

The repository depends on external components vendored as Git submodules under `third_party/`. Specifically, `third_party/nccl` provides the core NCCL runtime and Device API headers, while `third_party/googletest` supports the testing harnesses.

Submodules must be initialized before building against the vendored NCCL codebase:
```bash
git submodule update --init third_party/nccl
git submodule update --init third_party/googletest
```

The top-level orchestration Makefile automates this check if `NCCL_HOME` is not explicitly set, invoking `git submodule update` if `.git` markers are missing in `third_party/nccl` [Makefile:47-50]().

### Submodule Configuration
| Submodule Path | Upstream Repository | Purpose |
| :--- | :--- | :--- |
| `third_party/nccl` | `https://github.com/NVIDIA/nccl.git` | Core NCCL library and device headers (`nccl_device.h`) [.gitmodules:1-3]() |
| `third_party/googletest` | `https://github.com/google/googletest.git` | Unit testing framework for EP and M2N test suites [.gitmodules:4-6]() |

Sources: [.gitmodules:1-6](), [Makefile:47-50]()

---

## 2. Environment Variables and Common Configuration

Build behavior across both extensions is controlled by standard environment variables processed by `makefiles/common.mk` and component Makefiles.

### Key Environment Variables
* `NCCL_HOME`: Path to the NCCL build or install prefix containing `include/nccl.h`, `include/nccl_device.h`, and `lib/libnccl.so`. If undefined, it defaults to the vendored submodule build output (`third_party/nccl/build`) [nccl_ep/Makefile:14](), [nccl_m2n/Makefile.common:28]().
* `CUDA_HOME`: Path to the CUDA toolkit installation (defaults to `/usr/local/cuda`) [makefiles/common.mk:8]().
* `NVCC_GENCODE`: Target GPU architectures (e.g., `-gencode=arch=compute_90,code=sm_90`). Auto-detected based on the detected CUDA major/minor version if left unset [makefiles/common.mk:78-95]().
* `DEBUG`: Enables debug symbols and disables optimizations when set to `1` or `full` [makefiles/common.mk:12](), [makefiles/common.mk:134-140]().
* `ASAN`, `UBSAN`, `TSAN`: Sanitizer flags for memory, undefined behavior, and thread analysis [makefiles/common.mk:13-15](), [makefiles/common.mk:142-162]().

```mermaid
graph TD
    A["User Environment"] --> B["CUDA_HOME"]
    A --> C["NCCL_HOME"]
    A --> D["NVCC_GENCODE"]
    B --> E["makefiles/common.mk"]
    C --> E
    D --> E
    E --> F["NVCUFLAGS / CXXFLAGS"]
    
    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Figure 1: Environment variable propagation through `makefiles/common.mk`.*

Sources: [nccl_ep/Makefile:14](), [nccl_m2n/Makefile.common:28](), [makefiles/common.mk:1-40](), [makefiles/common.mk:78-95]()

---

## 3. Top-Level Orchestration Makefile

The repository root contains a top-level `Makefile` that acts as the entry point for building all extensions (`nccl_ep` and `nccl_m2n`) and managing the vendored NCCL submodule [Makefile:10-33]().

### Build Targets
* `all`: Default goal. Triggers builds for all configured extensions [Makefile:8](), [Makefile:32]().
* `clean`: Delegates cleanup rules to each extension [Makefile:33]().
* `nccl-submodule`: Initializes the NCCL git submodule if missing and runs `make -C third_party/nccl -j src.build` [Makefile:47-52]().

```mermaid
graph TD
    Root[make] --> TopMakefile["Makefile"]
    TopMakefile --> CheckSubmodule{"NCCL_HOME set?"}
    CheckSubmodule -- "No" --> SubTarget["nccl-submodule"]
    SubTarget --> BuildNCCL["third_party/nccl (make src.build)"]
    CheckSubmodule -- "Yes" --> EpBuild["nccl_ep.build"]
    SubTarget --> EpBuild
    EpBuild --> MakeEp["make -C nccl_ep all"]
    TopMakefile --> M2nBuild["nccl_m2n.build"]
    M2nBuild --> MakeM2n["make -C nccl_m2n all"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Figure 2: Top-level build orchestration mapping to component make targets.*

Sources: [Makefile:1-52]()

---

## 4. NCCL EP Build Systems (Make & CMake)

The Expert Parallelism (`nccl_ep`) library compiles host adapters, JIT runtime utilities, and device kernels requiring CUDA 11.8+ and Compute Capability `sm_90+` (Hopper and newer) [nccl_ep/Makefile:25-46](), [nccl_ep/CMakeLists.txt:6-24]().

### GNU Make Build (`nccl_ep/Makefile`)
* Resolves version information by parsing `include/nccl_ep.h` [nccl_ep/Makefile:154-156]().
* Stages JIT kernel headers (`device/*.cuh`, `include/common.hpp`) into `build/include/nccl_ep/` [nccl_ep/Makefile:63-95]().
* Compiles host sources (`nccl_ep.cc`, `nccl_ep_cft.cc`, `nccl_ep_env.cc`, and JIT compiler drivers under `device/jit/`) and device adapters (`device/ll_ep_adapter.cu`, `device/ht_ep_adapter.cu`) [nccl_ep/Makefile:136-142]().

### CMake Build (`nccl_ep/CMakeLists.txt`)
* Defines `nccl_ep_shared` and `nccl_ep_static` targets with `OUTPUT_NAME "nccl_ep"` [nccl_ep/CMakeLists.txt:85-98]().
* Enforces `CUDA_SEPARABLE_COMPILATION ON` and `CUDA_RESOLVE_DEVICE_SYMBOLS ON` [nccl_ep/CMakeLists.txt:99-100]().
* Configures shared library versioning (`SOVERSION` set to major version) [nccl_ep/CMakeLists.txt:113-116]().

Sources: [nccl_ep/Makefile:1-156](), [nccl_ep/CMakeLists.txt:1-174]()

---

## 5. NCCL M2N Build Systems (Make & CMake)

The Cross-Group Resharding (`nccl_m2n`) library (`libnccl_m2n.so`) implements tensor placements, meshes, and resharding engines [nccl_m2n/Makefile.common:67]().

### GNU Make Build (`nccl_m2n/Makefile.common`)
* Includes `makefiles/common.mk` and verifies `nccl_device.h` presence in `NCCL_HOME` [nccl_m2n/Makefile.common:23](), [nccl_m2n/Makefile.common:35-37]().
* Separates host-only C++ translation units (`LIB_CC_SRCS`, such as `m2n_config.cc`, `m2n_group.cc`, `reshard_call_setup.cc`) from CUDA translation units (`LIB_CU_SRCS`) [nccl_m2n/Makefile.common:145-155]().
* Links against `libnccl.so` using explicit path resolution (`NCCL_LIB_FILE`) to bypass unversioned symlink requirements [nccl_m2n/Makefile.common:43-49](), [nccl_m2n/Makefile.common:120-121]().

### CMake Build (`nccl_m2n/CMakeLists.txt`)
* Supports both standalone builds and consumption via `add_subdirectory()` [nccl_m2n/CMakeLists.txt:5-6]().
* Validates CUDA toolkit availability, CCCL header paths (`cuda/std/cstdint`), and NCCL Device API headers [nccl_m2n/CMakeLists.txt:36-138]().

Sources: [nccl_m2n/Makefile.common:1-155](), [nccl_m2n/CMakeLists.txt:1-167]()

---

## 6. Install Layout and Output Architecture

Both build systems converge on a shared repository-level `build/` directory structure.

### Directory Layout
* `build/lib/`: Output location for shared and static libraries (`libnccl_ep.so`, `libnccl_m2n.so`) [nccl_ep/Makefile:60](), [nccl_m2n/Makefile.common:63]().
* `build/include/`: Public headers (`nccl_ep.h`, `nccl_m2n.h`) [nccl_ep/Makefile:61](), [nccl_m2n/Makefile.common:66]().
* `build/include/nccl_ep/`: Staged JIT device headers (`config.h`, `ht_ep.cuh`, `ll_ep.cuh`, etc.) [nccl_ep/Makefile:63-95]().
* `build/obj/`: Component-specific object files (`obj/nccl_ep/`, `obj/nccl_m2n/`) [nccl_ep/Makefile:59](), [nccl_m2n/Makefile.common:65]().
* `build/bin/`: Compiled binaries, tests, and benchmark executables [nccl_m2n/Makefile.common:64]().

```mermaid
graph TD
    BuildRoot["build/"] --> LibDir["lib/"]
    BuildRoot --> IncDir["include/"]
    BuildRoot --> ObjDir["obj/"]
    BuildRoot --> BinDir["bin/"]

    LibDir --> EpSo["libnccl_ep.so"]
    LibDir --> M2nSo["libnccl_m2n.so"]

    IncDir --> EpH["nccl_ep.h"]
    IncDir --> M2nH["nccl_m2n.h"]
    IncDir --> JitSub["nccl_ep/ (config.h, ht_ep.cuh, ll_ep.cuh)"]

    ObjDir --> ObjEp["nccl_ep/ (*.o)"]
    ObjDir --> ObjM2n["nccl_m2n/ (*.o)"]

    BinDir --> TestBins["Test and Benchmark Executables"]

    classDef default fill:#FFFFFF,stroke:#000000,stroke-width:1px;
```
*Figure 3: Shared artifact layout under the top-level `build/` directory.*

Sources: [nccl_ep/Makefile:57-65](), [nccl_m2n/Makefile.common:61-69]()

---

# Page: Repository Conventions and Docs

# Repository Conventions and Docs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-format-ignore](.clang-format-ignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.txt](LICENSE.txt)
- [SECURITY.md](SECURITY.md)
- [nccl_ep/LICENSE.txt](nccl_ep/LICENSE.txt)
- [nccl_ep/ThirdPartyNotices.txt](nccl_ep/ThirdPartyNotices.txt)
- [nccl_ep/docs/agents/CODING_SKILL.md](nccl_ep/docs/agents/CODING_SKILL.md)
- [nccl_ep/docs/release/RELEASE_NOTES_v0.2.md](nccl_ep/docs/release/RELEASE_NOTES_v0.2.md)
- [nccl_ep/docs/release/RELEASE_NOTES_v0.3.md](nccl_ep/docs/release/RELEASE_NOTES_v0.3.md)
- [nccl_ep/ep_bench_recv_budget.hpp](nccl_ep/ep_bench_recv_budget.hpp)
- [nccl_ep/nccl_ep_test_internal.h](nccl_ep/nccl_ep_test_internal.h)
- [nccl_ep/tests/test_ep_bench_recv_budget.cpp](nccl_ep/tests/test_ep_bench_recv_budget.cpp)
- [nccl_ep/tests/test_public_struct_abi.cu](nccl_ep/tests/test_public_struct_abi.cu)

</details>



## Purpose and Scope

This page outlines the repository structure, documentation tree layout, release tracking, code style guidelines, contribution workflows, security policies, and third-party licensing notices for the `nccl-extensions` codebase (`nccl_ep` and `nccl_m2n`). Adherence to these conventions ensures architectural consistency, ABI stability across versions, maintainable high-performance CUDA/C++ code, and clear legal provenance.

---

## Documentation Tree and Release Notes Layout

The repository organizes architectural documentation, API specifications, and historical release tracking under dedicated directories within `nccl_ep/docs/`. Release notes follow a versioned structure (`RELEASE_NOTES_v0.2.md`, `RELEASE_NOTES_v0.3.md`) documenting feature sets, default behaviors (such as HT flow selection and communication SM defaults), resource usage adjustments, and backward compatibility constraints.

```mermaid
graph TD
    RepoRoot["Root Directory"] --> DocsDir["nccl_ep/docs/"]
    DocsDir --> DocTree["documentation/"]
    DocsDir --> ReleaseDir["release/"]
    ReleaseDir --> RelV2["RELEASE_NOTES_v0.2.md"]
    ReleaseDir --> RelV3["RELEASE_NOTES_v0.3.md"]
    DocsDir --> AgentDir["agents/"]
    AgentDir --> CodingSkill["CODING_SKILL.md"]

    subCode["Code Entity Mapping"]
    RelV3 -.->|"Documents features"| AfDispatch["ncclEpAfDispatch"]
    RelV3 -.->|"Configures recipe"| MxFP8["NCCL_EP_COMB_QUANT_MXFP8"]
    CodingSkill -.->|"Enforces style"| DevPrimitives["device_primitives.cuh"]
```
*Diagram 1: Documentation layout and code entity mapping.*

Sources: `nccl_ep/docs/release/RELEASE_NOTES_v0.2.md:1-141`, `nccl_ep/docs/release/RELEASE_NOTES_v0.3.md:1-134`

---

## Coding and Formatting Conventions

All C++ and CUDA code within `nccl_ep` and `nccl_m2n` adheres to strict formatting rules enforced by `.clang-format` and internal developer guidelines (`nccl_ep/docs/agents/CODING_SKILL.md`). 

### Core Style Rules
* **No default parameter values**: Every parameter must be passed explicitly at every function, method, `__device__`, and `__global__` call site [nccl_ep/docs/agents/CODING_SKILL.md:12-28].
* **No nested or chained ternaries**: Use `if`/`else` or `switch` when choosing among three or more values [nccl_ep/docs/agents/CODING_SKILL.md:30-47].
* **Braced single-statement bodies**: Never write one-line control flow statements (`if`, `goto`, `return`, `continue`, `break`); bodies must be enclosed in braces on their own line [nccl_ep/docs/agents/CODING_SKILL.md:61-76].
* **No inline assembly outside `device_primitives.cuh`**: All hardware-specific inline PTX/SASS (`asm`, `__asm__`), fences, scoped loads/stores, atomics, mbarriers, and async copies must be wrapped as `__device__ __forceinline__` functions in `nccl_ep/device/device_primitives.cuh` [nccl_ep/docs/agents/CODING_SKILL.md:98-120].
* **Helper reuse**: Common arithmetic utilities (`ceil_div`, `align`, bitmap operations) must use shared helpers from `nccl_ep/include/common.hpp` rather than hand-rolled inline arithmetic [nccl_ep/docs/agents/CODING_SKILL.md:121-133].
* **Function size and modularity**: Keep functions readable and concise (guideline ~60 lines max). Extract complex phases into named `__device__ __forceinline__` helpers [nccl_ep/docs/agents/CODING_SKILL.md:147-156].
* **Fixes as new commits**: Address review feedback using new commits rather than rebasing, squashing, or amending unpushed work [nccl_ep/docs/agents/CODING_SKILL.md:157-166].

```mermaid
graph TD
    CodeChange["Code Contribution"] --> FormatCheck[".clang-format Style Check"]
    FormatCheck --> Rule1["No Default Parameters"]
    FormatCheck --> Rule2["No Nested Ternaries"]
    FormatCheck --> Rule3["Braced Single Statements"]
    
    CodeChange --> HWCheck["Hardware Primitive Check"]
    HWCheck --> InlineAsm["Inline ASM restricted to device_primitives.cuh"]
    HWCheck --> CommonUtils["Arithmetic helpers from common.hpp"]
```
*Diagram 2: Code quality and architectural constraint validation flow.*

Sources: `nccl_ep/docs/agents/CODING_SKILL.md:1-170`, `.clang-format:1-113`, `CONTRIBUTING.md:76-113`

---

## Contributing Process and Security Policy

### Contributing Workflow
Contributions are welcomed via pull requests. Contributors must follow a structured workflow and adhere to quality standards:
1. **Open an Issue**: Discuss significant changes or new features before investing implementation effort [CONTRIBUTING.md:5-11].
2. **Branching & Commits**: Create feature branches. Commit messages must use the imperative mood, include a concise first-line summary, and provide a detailed explanation covering the Problem, Solution, and Limitations/Caveats [CONTRIBUTING.md:12-27, 120-140].
3. **Developer Certificate of Origin (DCO)**: All commits must be signed off using `git commit -s` to certify compliance with the DCO [CONTRIBUTING.md:147-166].
4. **Code Quality**: Ensure clean compilation without warnings and test thoroughly on target hardware configurations [CONTRIBUTING.md:46-51].

### Security Policy
Security vulnerabilities must **not** be reported publicly via GitHub issues or pull requests [SECURITY.md:1-5]. Potential vulnerabilities must be reported through official NVIDIA product security channels:
* **Web**: [Security Vulnerability Submission Form](https://www.nvidia.com/object/submit-security-vulnerability.html) [SECURITY.md:7-10]
* **Email**: `psirt@nvidia.com` (encouraged to use the NVIDIA public PGP key) [SECURITY.md:11-12]

Reports should include product/driver version, vulnerability type, reproduction instructions, proof-of-concept code, and potential impact assessment [SECURITY.md:13-19].

Sources: `CONTRIBUTING.md:1-166`, `SECURITY.md:1-25`

---

## Third-Party Notices and Licensing

Most project source files are licensed under the Apache License, Version 2.0 (`LICENSE.txt`) [LICENSE.txt:1-129]. 

Files borrowed or derived from external projects carry their own license terms, documented in `nccl_ep/ThirdPartyNotices.txt`:
* **DeepSeek DeepEP**: Portions licensed under the MIT License (Copyright (c) 2025 DeepSeek) [nccl_ep/ThirdPartyNotices.txt:1-29].
* **NVTX**: Licensed under the Apache License v2.0 with LLVM Exceptions [nccl_ep/ThirdPartyNotices.txt:30-132].

Sources: `LICENSE.txt:1-129`, `nccl_ep/ThirdPartyNotices.txt:1-132`

---

# Page: NCCL EP: Expert Parallelism Library

# NCCL EP: Expert Parallelism Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/README.md](nccl_ep/README.md)
- [nccl_ep/ep_bench.cu](nccl_ep/ep_bench.cu)
- [nccl_ep/include/nccl_ep.h](nccl_ep/include/nccl_ep.h)
- [nccl_ep/nccl_ep.cc](nccl_ep/nccl_ep.cc)
- [nccl_ep/nccl_ep_env.cc](nccl_ep/nccl_ep_env.cc)
- [nccl_ep/nccl_ep_env.h](nccl_ep/nccl_ep_env.h)

</details>



## Purpose and Scope

The NCCL EP (Expert Parallelism) library is a specialized extension built on top of the NCCL Device API designed to accelerate Mixture-of-Experts (MoE) communication workloads in distributed deep learning systems [`nccl_ep/README.md:1-5`](). It provides optimized, hardware-aware primitives for token "dispatch" (routing tokens from attention/MLP layers to designated expert ranks) and "combine" (gathering expert outputs back to source token layouts) [`nccl_ep/README.md:53-56`](). 

As a parent overview page, this document introduces the core architectural pillars of NCCL EP—including its dual execution paths, routing metadata layouts, and lifecycle APIs—while deferring granular technical deep-dives to its dedicated child pages.

Sources: `nccl_ep/README.md:1-5`, `nccl_ep/README.md:53-56`

---

## Core Architecture and Execution Pillars

NCCL EP bridges distributed token routing by exposing two distinct communication engines tailored for specific operational regimes: the **Low-Latency (LL)** path and the **High-Throughput (HT)** path [`nccl_ep/README.md:57-61`]. 

```mermaid
graph TD
    UserApp["User Application"] -->|Calls API| PublicAPI["Public API Runtime\nncclEpCreateGroup / ncclEpDispatch"]
    PublicAPI -->|Selects Engine| Decision{Algorithm Mode}
    Decision -->|LL Mode| LLPath["Low-Latency Engine\nll_ep.cuh / LSA / GIN"]
    Decision -->|HT Mode| HTPath["High-Throughput Engine\nht_ep.cuh / TMA / NVLink"]
    LLPath --> DeviceExecution["GPU Device Execution"]
    HTPath --> DeviceExecution
```
*Diagram 1: Natural Language to Code Entity Space for NCCL EP Dispatch Routing.*
Sources: `nccl_ep/README.md:53-64`

### Algorithms: Low-Latency vs. High-Throughput
- **Low-Latency (LL):** Tailored for latency-sensitive workloads such as auto-regressive LLM inference with small batch sizes [`nccl_ep/README.md:57-59`]. It utilizes direct point-to-point communication channels, Load-Store Accessible (LSA) primitives over NVLink, and GPU-Initiated Networking (GIN) `put`/`signal` operations over RDMA fabrics [`nccl_ep/README.md:5-6`, `nccl_ep/README.md:59`].
- **High-Throughput (HT):** Tailored for training and large-batch prefilling workloads [`nccl_ep/README.md:60`]. HT employs hierarchical communication strategies (NVLink intra-node aggregation combined with RDMA inter-node transport) while leveraging advanced Hopper hardware primitives including warp-specialized execution pipelines and Tensor Memory Accelerator (TMA) units [`nccl_ep/README.md:60-61`].

---

## Sub-Topics and Child Pages

### 2.1 Public API and Host Runtime

The host runtime manages group initialization, tensor descriptors, routing metadata lifecycle, and execution sequencing. Host-side entry points such as `ncclEpCreateGroup` and `ncclEpGroupDestroy` handle cluster topology and memory allocator configuration, while handle management functions (`ncclEpCreateHandle`, `ncclEpUpdateHandle`) cache static token routing maps [`nccl_ep/README.md:76-90`]. Communication is executed via `ncclEpDispatch`, `ncclEpCombine`, and `ncclEpComplete` [`nccl_ep/README.md:96-98`]. The runtime also incorporates environment variable parsing for operational toggles via `nccl_ep_env_init` [`nccl_ep/nccl_ep_env.cc:87-127`].

For details, see [Public API and Host Runtime](#2.1).

Sources: `nccl_ep/README.md:76-98`, `nccl_ep/nccl_ep_env.cc:87-127`

### 2.2 High-Throughput (HT) Path

The High-Throughput subsystem implements hierarchical data movement designed for maximum bandwidth utilization during large-batch training and prefill phases. It orchestrates pull-push transfer pipelines, local expert permutations, and metadata preprocessing via scan kernels that dynamically construct expert routing tables (`scan_impl_flat`, `scan_impl_em`) [`nccl_ep/README.md:60-61`].

For details, see [High-Throughput (HT) Path](#2.2).

Sources: `nccl_ep/README.md:60-61`

### 2.3 Low-Latency (LL) Path

The Low-Latency path minimizes CPU overhead and synchronization delays for inference queries. It manages epoch-based ring/all-to-all buffers, Low-Latency layouts, and LSA/GIN transport primitives [`nccl_ep/README.md:5-6`, `nccl_ep/README.md:57-59`]. Host adapters (`call_dispatch`, `call_combine`) resolve SM and warp geometry at runtime to dispatch optimized LSA or TMA execution kernels [`nccl_ep/include/nccl_ep.h:1-164`].

For details, see [Low-Latency (LL) Path](#2.3).

Sources: `nccl_ep/README.md:5-6`, `nccl_ep/README.md:57-59`, `nccl_ep/include/nccl_ep.h:1-164`

### 2.4 JIT Compilation Subsystem

To accommodate varying token counts, hardware configurations, and quantization recipes without incurring massive binary static compilation bloat, NCCL EP features a runtime JIT compilation subsystem (`jit_runtime`). It leverages the `nvcc` compiler driver to compile source literals dynamically, staging generated headers (`config.h`) and caching specialized per-operation kernels.

For details, see [JIT Compilation Subsystem](#2.4).

Sources: `nccl_ep/README.md:41`

### 2.5 Quantization Recipes

To support lower-precision tensor representations efficiently, NCCL EP implements multiple dispatch and combine quantization schemes (including `NONE`, `FWD`, `DS_FP8E3M4`, `NVFP4`, and `MXFP8`). Host-side recipe resolution coordinates with device-side conversion paths to pack and unpack token features during transit.

For details, see [Quantization Recipes](#2.5).

Sources: `nccl_ep/README.md:42`

### 2.6 EP Testing and Benchmarking

Validation and performance profiling are driven by a comprehensive test suite (`tests/` directory) and benchmarking binaries like `ep_bench.cu` [`nccl_ep/README.md:119`]. These drivers execute rank-spawning, UID bootstrapping, receive-budget calculations, and CUDA graph capture validation under various chunk configurations and overflow policies [`nccl_ep/ep_bench.cu:6-40`].

For details, see [EP Testing and Benchmarking](#2.6).

```mermaid
graph TD
    TestHarness["run_tests.sh Shell Orchestration"] -->|Spawns MPI Ranks| GTestSuites["GTest Suites & Drivers\nep_test.cu / ep_bench.cu"]
    GTestSuites -->|Exercises| HostRuntime["ncclEpDispatch / ncclEpCombine"]
    HostRuntime -->|Validates| CoreEngines["HT & LL Communication Kernels"]
```
*Diagram 2: Verification and Testing Flow across Code Entities.*
Sources: `nccl_ep/README.md:119`, `nccl_ep/ep_bench.cu:6-40`

---

# Page: Public API and Host Runtime

# Public API and Host Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/docs/documentation/api_reference.md](nccl_ep/docs/documentation/api_reference.md)
- [nccl_ep/docs/documentation/quantization.md](nccl_ep/docs/documentation/quantization.md)
- [nccl_ep/docs/documentation/zero_copy.md](nccl_ep/docs/documentation/zero_copy.md)
- [nccl_ep/ep_bench.cu](nccl_ep/ep_bench.cu)
- [nccl_ep/ep_test.cu](nccl_ep/ep_test.cu)
- [nccl_ep/ep_test.py](nccl_ep/ep_test.py)
- [nccl_ep/include/ep_enums.h](nccl_ep/include/ep_enums.h)
- [nccl_ep/include/nccl_ep.h](nccl_ep/include/nccl_ep.h)
- [nccl_ep/nccl_ep.cc](nccl_ep/nccl_ep.cc)
- [nccl_ep/tests/test_zero_copy.cu](nccl_ep/tests/test_zero_copy.cu)

</details>



## Purpose and Scope

This page covers the public C Application Programming Interface (API) and host runtime architecture of `libnccl_ep.so` (`nccl_ep`). The host runtime manages the entire lifecycle of Expert Parallelism (EP) execution, including group creation, tensor descriptor management, handle initialization, update and import, collective dispatch and combine operations, Attention-FFN Disaggregation (AFD) workflows, active-mask fault tolerance, and ABI versioning.

For detailed configuration flags, environment variables, and memory policies, see [Configuration: Environment Variables and Policies](#2.1.1). For details on memory layouts, expert-major/rank-major/flat routing maps, and handle sizing, see [Layouts, Handles and Routing Metadata](#2.1.2).

Sources: `nccl_ep/include/nccl_ep.h:1-164](), [nccl_ep/docs/documentation/api_reference.md:1-20]()`

---

## ABI Versioning and Struct Safety

The public API enforces strict binary compatibility via append-only configuration structures. Every public structure begins with `size` and `magic` fields validated by internal inspection routines [nccl_ep/include/nccl_ep.h:33-45](), [nccl_ep/nccl_ep.cc:89-132]().

- **`NCCL_EP_API_VERSION`**: Defines the current feature-level interface version (`4`) [nccl_ep/include/nccl_ep.h:65]().
- **`NCCL_EP_MAGIC`**: Initialization cookie (`0xC00FFFEEu`) verified during structure validation [nccl_ep/include/nccl_ep.h:66](), [nccl_ep/nccl_ep.cc:109-117]().
- **`epValidateStruct`**: Validates pointer non-nullness, minimum byte size boundaries, and magic numbers, ignoring unknown tail fields from newer callers to maintain backward compatibility [nccl_ep/nccl_ep.cc:89-119]().

```mermaid
graph TD
    sub-title["ABI Structure Validation Flow"]
    Start[Call_Public_API] --> Validate["epValidateStruct()"]
    Validate --> CheckNull{"ptr == nullptr?"}
    CheckNull -- Yes --> ErrNull[Return_ncclInvalidArgument]
    CheckNull -- No --> CheckSize{"size < min_size?"}
    CheckSize -- Yes --> ErrSize[Return_ncclInvalidArgument]
    CheckSize -- No --> CheckMagic{"magic == NCCL_EP_MAGIC?"}
    CheckMagic -- No --> ErrMagic[Return_ncclInvalidArgument]
    CheckMagic -- Yes --> Success[Return_ncclSuccess]
```
Sources: `nccl_ep/include/nccl_ep.h:31-122](), [nccl_ep/nccl_ep.cc:89-132]()`

---

## Group Lifecycle and Tensor Descriptors

The host runtime manages groups built over underlying NCCL communicators and lightweight N-dimensional tensor descriptors (`ncclEpTensor_t`) [nccl_ep/docs/documentation/api_reference.md:43-80](), [nccl_ep/include/nccl_ep.h:133-164]().

- **`ncclEpCreateGroup()`**: Collective call initializing an EP group using an existing `ncclComm_t` and `ncclEpGroupConfig_t` [nccl_ep/docs/documentation/api_reference.md:43-64](). Custom device allocators can be provided via group configuration hooks [nccl_ep/docs/documentation/api_reference.md:47-49]().
- **`ncclEpGroupDestroy()`**: Releases group-level staging buffers, work queues, and communication structures [nccl_ep/docs/documentation/api_reference.md:66-80]().
- **`ncclEpTensor_t`**: Lightweight stack- or heap-allocated descriptor specifying ndim, datatype, dimensions (`sizes`), raw pointers (`data`), or registered NCCL windows (`win_hdl`, `win_offset`) [nccl_ep/include/nccl_ep.h:133-164]().
- **`ncclEpTensorAlloc()` / `ncclEpTensorDestroy()`**: Library-managed allocation and teardown routines for tensor descriptors [nccl_ep/docs/documentation/api_reference.md:16]()].

```mermaid
graph TD
    sub-title["Group and Tensor Lifecycle"]
    App[Application_Code] -->|ncclEpCreateGroup| Group[ncclEpGroup_t]
    App -->|ncclEpTensorAlloc| Tensor[ncclEpTensor_t]
    Group --> Ops[ncclEpDispatch / ncclEpCombine]
    Tensor --> Ops
    Ops -->|ncclEpGroupDestroy| CleanupGroup[Release_Group_Resources]
    Tensor -->|ncclEpTensorDestroy| CleanupTensor[Release_Tensor_Descriptor]
```
Sources: `nccl_ep/include/nccl_ep.h:133-164](), [nccl_ep/docs/documentation/api_reference.md:43-80]()`

---

## Handle Management: Init, Update, and Import

Handles encapsulate routing metadata and execution state for dispatch and combine operations, supporting multiple concurrent handles for schedules like 1F1B [nccl_ep/docs/documentation/api_reference.md:84-93]().

- **`ncclEpCreateHandle()`**: Fused helper executing initialization and initial routing registration [nccl_ep/docs/documentation/api_reference.md:95-132]().
- **`ncclEpInitHandle()`**: Allocates handle metadata buffers without collectives. Supports internal allocation (`handle_mem == NULL`) or wrapping a caller-owned 1D tensor buffer (`handle_mem != NULL`) [nccl_ep/docs/documentation/api_reference.md:149-182]().
- **`ncclEpUpdateHandle()`**: Refreshes routing maps (`topk_idx`) on an existing handle.
- **`ncclEpImportHandle()`**: Imports serialized handle metadata across ranks or nodes.
- **`ncclEpHandleMemSize()`**: Computes required byte sizing for caller-provided handle memory.
- **`ncclEpHandleDestroy()`**: Frees handle resources [nccl_ep/docs/documentation/api_reference.md:134-147]().

For details on handle memory sizing and routing metadata maps, see [Layouts, Handles and Routing Metadata](#2.1.2).

Sources: `nccl_ep/docs/documentation/api_reference.md:82-183()`

---

## Communication Operations and AFD

The core data-movement APIs execute token routing, permutation, and reduction between model parallel ranks [nccl_ep/docs/documentation/api_reference.md:18-18]()].

- **`ncclEpDispatch()`**: Distributes tokens from source ranks to designated expert ranks based on routing configuration [nccl_ep/docs/documentation/api_reference.md:18]()].
- **`ncclEpCombine()`**: Reduces and returns expert-processed outputs back to originating token ranks [nccl_ep/docs/documentation/api_reference.md:18]()].
- **`ncclEpComplete()`**: Synchronizes asynchronous dispatch and combine work streams.
- **Attention-FFN Disaggregation (AFD) APIs**: `ncclEpAfDispatch`, `ncclEpAfRecv`, `ncclEpAfCombine`, and `ncclEpAfReturn` manage decoupled Attention (A-ranks) and FFN (F-ranks) execution phases [nccl_ep/docs/documentation/api_reference.md:18]()].

```mermaid
graph TD
    sub-title["Dispatch and Combine Execution Flow"]
    Src[Source_Tokens] -->|ncclEpDispatch| DispatchKernel[Dispatch_Engine]
    DispatchKernel --> Expert[Expert_Computation]
    Expert -->|ncclEpCombine| CombineKernel[Combine_Reduction_Engine]
    CombineKernel --> Output[Combined_Output_Tokens]
```
Sources: `nccl_ep/docs/documentation/api_reference.md:18-18()`

---

## Active Mask Fault Tolerance

The runtime provides fault tolerance and failure recovery mechanisms through active mask interfaces [nccl_ep/docs/documentation/api_reference.md:19-19]()].

- **`ncclEpMaskQuery()`**: Queries current active rank mask states.
- **`ncclEpMaskUpdate()`**: Updates active communication masks to isolate failed or dead ranks dynamically.
- **`ncclEpMaskClean()`**: Cleans up mask tracking state.
- **`ncclEpGetAsyncError()` / `ncclEpErrorClear()`**: Asynchronous error retrieval and clearing helpers for host runtime exception handling [nccl_ep/docs/documentation/api_reference.md:19-19]()].

Sources: `nccl_ep/docs/documentation/api_reference.md:19-19()`

---

# Page: Configuration: Environment Variables and Policies

# Configuration: Environment Variables and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/README.md](nccl_ep/README.md)
- [nccl_ep/docs/documentation/custom_allocators.md](nccl_ep/docs/documentation/custom_allocators.md)
- [nccl_ep/docs/documentation/eager_mode.md](nccl_ep/docs/documentation/eager_mode.md)
- [nccl_ep/docs/documentation/elastic_buffers.md](nccl_ep/docs/documentation/elastic_buffers.md)
- [nccl_ep/docs/documentation/execution_modes.md](nccl_ep/docs/documentation/execution_modes.md)
- [nccl_ep/docs/documentation/jit.md](nccl_ep/docs/documentation/jit.md)
- [nccl_ep/docs/documentation/overflow_policy.md](nccl_ep/docs/documentation/overflow_policy.md)
- [nccl_ep/docs/documentation/usage_examples.md](nccl_ep/docs/documentation/usage_examples.md)
- [nccl_ep/examples/nccl_ep_elastic_buffer.h](nccl_ep/examples/nccl_ep_elastic_buffer.h)
- [nccl_ep/ht_sm_policy.hpp](nccl_ep/ht_sm_policy.hpp)
- [nccl_ep/nccl_ep_env.cc](nccl_ep/nccl_ep_env.cc)
- [nccl_ep/nccl_ep_env.h](nccl_ep/nccl_ep_env.h)
- [nccl_ep/tests/test_elastic_buffer.cu](nccl_ep/tests/test_elastic_buffer.cu)
- [nccl_ep/tests/test_ht_dispatch_async.cu](nccl_ep/tests/test_ht_dispatch_async.cu)

</details>



## Purpose and Scope
This page covers the configuration subsystems of NCCL EP, detailing how runtime environment variables are parsed, validated, and stored via `ncclEpEnvConfig` [nccl_ep/nccl_ep_env.h:52-112](); how hardware streaming multi-processor (SM) counts and chunk sizes are allocated via SM policies [nccl_ep/ht_sm_policy.hpp:1-31](); overflow handling strategies (`NCCL_EP_OVERFLOW_TRAP` vs `NCCL_EP_OVERFLOW_DROP`) [nccl_ep/docs/documentation/overflow_policy.md:1-141](); eager mode per-iteration sizing [nccl_ep/docs/documentation/eager_mode.md:1-43](); zero-copy constraints and elastic GPU+CPU receive buffers [nccl_ep/docs/documentation/elastic_buffers.md:1-60](); and custom host memory allocators [nccl_ep/docs/documentation/custom_allocators.md:1-44]().

---

## 1. Environment Variable Parsing and Configuration Architecture

NCCL EP initializes runtime options once per EP group through `nccl_ep_env_init()`, reading process environment variables into a structured configuration object `ncclEpEnvConfig`. Individual handles read their group's configuration directly (`handle->group->env`) [nccl_ep/nccl_ep_env.h:10-18]. 

Variables are encapsulated using the `ncclEpEnvVar` struct, which tracks whether a variable was set (`is_set`), its variable name, its data type (`ncclEpEnvType::flag`, `ncclEpEnvType::ulong`, or `ncclEpEnvType::choice`), valid string choices, and a union holding the parsed value [nccl_ep/nccl_ep_env.h:28-50].

```mermaid
graph TD
    subgraph NaturalLanguage["Configuration Space"]
        Env[/"Process Environment Variables (std::getenv)"/]
    end

    subgraph CodeSpace["Code Entity Space"]
        Env --> Parse["nccl_ep_env.cc: parse_flag / parse_ulong / parse_choice"]
        Parse --> Var["ncclEpEnvVar struct (nccl_ep_env.h)"]
        Var --> Cfg["ncclEpEnvConfig struct (nccl_ep_env.h)"]
        Cfg --> Init["nccl_ep_env_init()"]
        Init --> Print["nccl_ep_env_print()"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Environment parsing flow mapping process environment strings to `ncclEpEnvConfig` through `nccl_ep_env_init`.*

Sources: `nccl_ep/nccl_ep_env.h` [nccl_ep/nccl_ep_env.h:28-112](), `nccl_ep/nccl_ep_env.cc` [nccl_ep/nccl_ep_env.cc:21-127]()

---

## 2. Core `NCCL_EP_*` Flags and Modifiers

The configuration subsystem supports boolean toggles, numeric parameters, and string-indexed choice settings:

* **Boolean Flags (`ncclEpEnvType::flag`)**: Case-insensitive parsing accepts `"1"`, `"on"`, or `"true"` for enabled, and `"0"`, `"off"`, or `"false"` for disabled [nccl_ep/nccl_ep_env.cc:21-33]. Key flags include `NCCL_EP_ENV_VERBOSE` (`cfg.verbose`), `NCCL_EP_DEBUG` (`cfg.debug`), duplication controls (`NCCL_EP_HT_EM_LOCAL_DUP`, `NCCL_EP_HT_EM_NVLINK_DUP`), pull-push scheduling (`NCCL_EP_HT_PULL_PUSH`), and counted fabric transport (`NCCL_EP_LL_CFT`) [nccl_ep/nccl_ep_env.h:52-112].
* **Choice Options (`ncclEpEnvType::choice`)**: String choices mapped to zero-based indices. For instance, `NCCL_EP_HT_RECV_TOPK_ORDER` accepts `"source-compact"` (default) or `"expert-ascend"` [nccl_ep/nccl_ep_env.h:73-76]; `NCCL_EP_DISPATCH_COPY_MODE` accepts `"CE"`, `"SIMT"`, or `"TMA"` [nccl_ep/nccl_ep_env.h:77-78]; and `NCCL_EP_DISPATCH_LSA` selects among `"simt"`, `"tma"`, or `"universal"` [nccl_ep/nccl_ep_env.h:103-107].
* **Numeric Parameters (`ncclEpEnvType::ulong`)**: Unsigned long integers configuring resource allocations such as `NCCL_EP_COMM_SMS`, `NCCL_EP_DISPATCH_SMS`, `NCCL_EP_COMBINE_SMS`, chunk budgets (`NCCL_EP_TOKENS_PER_CHUNK`), and pipeline stages (`NCCL_EP_DISPATCH_NUM_STAGES`) [nccl_ep/nccl_ep_env.h:81-92].

Sources: `nccl_ep/nccl_ep_env.h` [nccl_ep/nccl_ep_env.h:52-112](), `nccl_ep/nccl_ep_env.cc` [nccl_ep/nccl_ep_env.cc:87-177]()

---

## 3. High-Throughput (HT) SM and Chunk Policies

High-Throughput (HT) kernels dynamically resolve streaming multiprocessor (SM) geometry and chunk boundaries depending on the hardware architecture and layout configuration via policies defined in `ht_sm_policy.hpp` [nccl_ep/ht_sm_policy.hpp:1-31].

```mermaid
graph TD
    subgraph CodeSpace["ht_sm_policy.hpp Logic"]
        CheckDev{{"device_sm and expert_major?"}}
        CheckDev -- "Rubin (SM107) & Expert-Major" --> RubinSM["kHtRubinsExpertMajorSms (32 SMs)"]
        CheckDev -- "Expert-Major (Other)" --> EMDefault["kHtExpertMajorDefaultSms (24 SMs)"]
        CheckDev -- "Flat Layout" --> FlatDefault["kHtFlatDefaultSms (16 SMs)"]
        
        CheckBatch{{"max_dispatch_tokens >= kHtLargeBatchTokens (8192)?"}}
        CheckBatch -- "Yes" --> LargeBatch["kHtFlatCombineLargeBatchSms (32 SMs)"]
        CheckBatch -- "No" --> SmallBatch["kHtFlatDefaultSms (16 SMs)"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Hardware SM resolution paths implemented in `ht_sm_policy.hpp` (`ht_default_comm_sms` and `ht_flat_combine_default_sms`).*

Key constants and helper functions:
* `ht_default_comm_sms(unsigned int device_sm, bool expert_major)`: Returns `kHtRubinExpertMajorSms` (32) for SM107 expert-major paths, `kHtExpertMajorDefaultSms` (24) for standard expert-major, and `kHtFlatDefaultSms` (16) for flat layouts [nccl_ep/ht_sm_policy.hpp:9-21].
* `ht_flat_combine_default_sms(unsigned int max_dispatch_tokens_per_rank)`: Scales combine SMs to `kHtFlatCombineLargeBatchSms` (32) when tokens exceed `kHtLargeBatchTokens` (8192) [nccl_ep/ht_sm_policy.hpp:22-29].

Sources: `nccl_ep/ht_sm_policy.hpp` [nccl_ep/ht_sm_policy.hpp:1-31]()

---

## 4. Recv Overflow Policies

Because routing is data-dependent, a target rank can receive more tokens than its allocated `max_recv_tokens_per_rank` budget [nccl_ep/docs/documentation/overflow_policy.md:1-5]. Overflow checks occur inside handle creation/update metadata scans by validating staging buffers and output layouts [nccl_ep/docs/documentation/overflow_policy.md:10-36].

* **`NCCL_EP_OVERFLOW_TRAP` (Default)**: Executes `__trap()` on the device when an overflow occurs, aborting the process and tearing down the CUDA context after printing a diagnostic [nccl_ep/docs/documentation/overflow_policy.md:40-44].
* **`NCCL_EP_OVERFLOW_DROP`**: Discards overflowing tokens, clamping per-expert counts while allowing the pipeline to continue successfully (`ncclSuccess`) [nccl_ep/docs/documentation/overflow_policy.md:45-48]. Under this policy, `ncclEpLayoutInfo_t::recv_total_counter` reflects the true pre-drop token count, allowing callers to detect packet loss [nccl_ep/docs/documentation/overflow_policy.md:49-54].

Sources: `nccl_ep/docs/documentation/overflow_policy.md` [nccl_ep/docs/documentation/overflow_policy.md:1-141]()

---

## 5. Eager Mode and Execution Modes

### Eager Mode
Instead of reserving a fixed worst-case per-rank receive buffer (`max_recv_tokens_per_rank`), **Eager Mode** enables dynamic per-iteration sizing [nccl_ep/docs/documentation/eager_mode.md:1-10]. By initializing the group with `NCCL_EP_AUTO`, the host inspects `ncclEpLayoutInfo_t::recv_total_counter` after metadata evaluation to size dispatch recv buffers to the exact count required for the current iteration [nccl_ep/docs/documentation/eager_mode.md:15-20]. Eager mode requires `num_topk` specification for `NCCL_EP_LAYOUT_EXPERT_MAJOR`, disallows CUDA graph capture of dispatch, and excludes `NCCL_EP_OVERFLOW_DROP` [nccl_ep/docs/documentation/eager_mode.md:29-43].

### Synchronous vs. Staged Execution Modes
* **Synchronous Mode (Default)**: Allocates GPU resources for the duration of the call, waiting for data receipt without supporting compute-communication overlap [nccl_ep/docs/documentation/execution_modes.md:5-16].
* **Staged Mode (Low Latency Only)**: Splits dispatch/combine into send and receive phases using `send_only = true` in `ncclEpDispatchConfig_t` [nccl_ep/docs/documentation/execution_modes.md:18-24]. Resources are released immediately after initiating transfers, enabling overlap with local computation until final completion via `ncclEpComplete()` [nccl_ep/docs/documentation/execution_modes.md:20-41].

Sources: `nccl_ep/docs/documentation/eager_mode.md` [nccl_ep/docs/documentation/eager_mode.md:1-43](), `nccl_ep/docs/documentation/execution_modes.md` [nccl_ep/docs/documentation/execution_modes.md:1-41]()

---

## 6. Zero-Copy Modes and Elastic Receive Buffers

### Zero-Copy Access
Zero-copy modes bypass staging buffers by mapping caller-owned memory directly for peer access, eliminating internal memory copy overheads.

### Elastic Receive Buffers
An **elastic buffer** combines a GPU segment for common-case token volume with a CPU (HOST_NUMA) segment mapped via CUDA Virtual Memory Management (`cuMem*`) APIs to absorb rare tail-outliers [nccl_ep/docs/documentation/elastic_buffers.md:1-4]. 

* **Supported Configuration**: Only supported under `NCCL_EP_LAYOUT_EXPERT_MAJOR` with local-dup and NVLink-dup options disabled [nccl_ep/docs/documentation/elastic_buffers.md:7-14]. This forces the pipeline to use kernel SASS stores/loads (`ncclEpElasticAlloc`) rather than `cudaMemcpy`/`cudaMemset`, which fault on `cuMem` HOST_NUMA pointers [nccl_ep/docs/documentation/elastic_buffers.md:15-28].
* **API Reference**: Implemented via reference helpers in `nccl_ep_elastic_buffer.h` (`ncclEpElasticAlloc`, `ncclEpElasticFree`, `ncclEpElasticTotalBytes`) [nccl_ep/examples/nccl_ep_elastic_buffer.h:67-147]().

Sources: `nccl_ep/docs/documentation/elastic_buffers.md` [nccl_ep/docs/documentation/elastic_buffers.md:1-60](), `nccl_ep/examples/nccl_ep_elastic_buffer.h` [nccl_ep/examples/nccl_ep_elastic_buffer.h:1-147]()

---

## 7. Custom Memory Allocators

NCCL EP permits custom memory management strategies through callback configuration (`ncclEpAllocConfig_t`), allowing integration with framework allocators or custom memory pools [nccl_ep/docs/documentation/custom_allocators.md:1-4].

```c
typedef cudaError_t (*ncclEpAllocFn_t)(void** ptr, size_t size, void* context);
typedef cudaError_t (*ncclEpFreeFn_t)(void* ptr, void* context);

typedef struct {
    ncclEpAllocFn_t alloc_fn;  // NULL -> default cudaMalloc
    ncclEpFreeFn_t  free_fn;   // NULL -> default cudaFree
    void*           context;   // opaque pointer forwarded to every call
} ncclEpAllocConfig_t;
```
If `alloc_fn` or `free_fn` are left `NULL` (the default via `NCCL_EP_GROUP_CONFIG_INIT`), the runtime falls back to standard `cudaMalloc` and `cudaFree` [nccl_ep/docs/documentation/custom_allocators.md:44-45].

Sources: `nccl_ep/docs/documentation/custom_allocators.md` [nccl_ep/docs/documentation/custom_allocators.md:1-44]()

---

# Page: Layouts, Handles and Routing Metadata

# Layouts, Handles and Routing Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/ep_test.cu](nccl_ep/ep_test.cu)
- [nccl_ep/ep_test.py](nccl_ep/ep_test.py)
- [nccl_ep/include/ep_enums.h](nccl_ep/include/ep_enums.h)
- [nccl_ep/nccl_ep_cft.cc](nccl_ep/nccl_ep_cft.cc)
- [nccl_ep/nccl_ep_cft.h](nccl_ep/nccl_ep_cft.h)
- [nccl_ep/tests/test_handle_maps.cu](nccl_ep/tests/test_handle_maps.cu)
- [nccl_ep/tests/test_ht_bwd.cu](nccl_ep/tests/test_ht_bwd.cu)
- [nccl_ep/tests/test_lifecycle.cu](nccl_ep/tests/test_lifecycle.cu)
- [nccl_ep/tests/test_output_layout.cu](nccl_ep/tests/test_output_layout.cu)
- [nccl_ep/tests/test_zero_copy.cu](nccl_ep/tests/test_zero_copy.cu)

</details>



This section details the internal data layouts (`EXPERT_MAJOR`, `RANK_MAJOR`, `FLAT`), routing maps (`topk_idx` and sparse-to-dense S2D tables), handle sizing, initialization, import mechanics, and Counted Fabric (CFT) host support in NCCL Expert Parallelism (`nccl_ep`).

Sources: `nccl_ep/include/ep_enums.h:53-146]`, `nccl_ep/nccl_ep_cft.h:25-72]()`

---

## 1. Dispatch Output Layouts

The `ncclEpLayout_t` enumeration defines how tokens, top-k weights, and expert routing indices are arranged in memory following a dispatch operation. The library supports three primary layouts, each tailored to specific communication algorithms (High-Throughput HT vs. Low-Latency LL) and computational requirements.

```
Diagram: Layout Architecture to Code Enums
```
```mermaid
graph TD
    Root["ncclEpLayout_t Enumeration"] --> EM["NCCL_EP_LAYOUT_EXPERT_MAJOR<br/>nccl_ep/include/ep_enums.h:93"]
    Root --> RM["NCCL_EP_LAYOUT_RANK_MAJOR<br/>nccl_ep/include/ep_enums.h:113"]
    Root --> FL["NCCL_EP_LAYOUT_FLAT<br/>nccl_ep/include/ep_enums.h:145"]

    EM -->|LL Mode| EMTokens3D["Tokens: 3D [num_local_experts, tokens_per_rank*nRanks, hidden]<br/>nccl_ep/include/ep_enums.h:69"]
    EM -->|HT Mode| EMTokens2D["Tokens: 2D [num_recv_slots, hidden]<br/>Weights: 1D [num_recv_slots]<br/>nccl_ep/include/ep_enums.h:74-75"]

    RM -->|LL Mode Only| RMTokens["Tokens: 3D [nRanks, max_tokens, hidden]<br/>Weights/Idx: 3D [nRanks, max_tokens, num_topk]<br/>nccl_ep/include/ep_enums.h:99-101"]

    FL -->|HT Mode Only| FLTokens["Tokens: 2D [num_recv_slots, hidden]<br/>Weights/Idx: 2D [num_recv_slots, num_topk]<br/>nccl_ep/include/ep_enums.h:120-121"]
```

Sources: `nccl_ep/include/ep_enums.h:53-146]`, `nccl_ep/tests/test_output_layout.cu:5-20]()`

### Expert-Major (`NCCL_EP_LAYOUT_EXPERT_MAJOR`)
* **Low-Latency (LL)**: Tensors are shaped as `3D [num_local_experts, max_dispatch_tokens_per_rank * num_ranks, hidden]`. Top-k weights and indices are implicit (`nullptr`), as slot ordering and indices directly encode the expert assignment `[nccl_ep/include/ep_enums.h:69-71]()`.
* **High-Throughput (HT)**: Tokens are shaped as `2D [num_recv_slots, hidden]`, with weights as `1D [num_recv_slots]` `[nccl_ep/include/ep_enums.h:74-75]()`. Per-expert zones are padded according to `dispatch_output_per_expert_alignment` to ensure cache-aligned starts for each expert `[nccl_ep/include/ep_enums.h:79-81]()`.

### Rank-Major (`NCCL_EP_LAYOUT_RANK_MAJOR`)
* **Low-Latency (LL) Only**: Tensors are organized by source rank rather than expert. Tokens, top-k weights, and indices share the shape `[num_ranks, max_dispatch_tokens_per_rank, hidden]` or `[num_ranks, max_dispatch_tokens_per_rank, num_topk]` `[nccl_ep/include/ep_enums.h:99-101]()`. The host pre-reduces local expert outputs before combining.

### Flat Layout (`NCCL_EP_LAYOUT_FLAT`)
* **High-Throughput (HT) Only**: Tokens form a single contiguous 2D sequence `[num_recv_slots, hidden]`, accompanied by `2D` weights and indices `[num_recv_slots, num_topk]` `[nccl_ep/include/ep_enums.h:120-121]()`. Callers use `recv_topk_idx` to map slots to local experts.

Sources: `nccl_ep/include/ep_enums.h:53-146]`, `nccl_ep/tests/test_output_layout.cu:5-72]()`

---

## 2. Sparse-to-Dense Routing Maps and Layout Info Counters

Routing metadata translates sparse token assignments into dense tensor slots. The sparse-to-dense (S2D) map structure varies depending on whether a rank-major or expert-major layout is active.

### Sparse-to-Dense (S2D) Map Structure
* **Rank-Major S2D**: Stored as an `int32_t[max_tokens_per_rank][n_ranks_per_node]` array where `s2d[t][d]` maps token `t` to a receive slot at destination rank `d`, or `-1` if unrouted `[nccl_ep/tests/test_handle_maps.cu:10-15]()`.
* **Expert-Major S2D**: Stored as an `int32_t[max_tokens_per_rank][num_topk]` array. Entries are bit-packed (`rank_id << 22 | slot_index`), utilizing `kEmS2dSlotBits = 22` to encode both the destination rank and local slot index `[nccl_ep/tests/test_handle_maps.cu:10-110]()`.

```
Diagram: S2D Map Inspection and Unpacking
```
```mermaid
graph TD
    Inspector["NcclEpHandleInspector<br/>nccl_ep/tests/test_handle_maps.cu:60"] --> S2DHost["s2d_host() Copy<br/>nccl_ep/tests/test_handle_maps.cu:82"]
    S2DHost --> CheckType{Expert Major?}
    
    CheckType -->|Yes| UnpackEM["em_unpack_rank / em_unpack_slot<br/>nccl_ep/tests/test_handle_maps.cu:105-109"]
    CheckType -->|No| RMRow["Rank-Major s2d[t][d]<br/>nccl_ep/tests/test_handle_maps.cu:11-15"]
    
    UnpackEM --> BitPacked["Packed Bits: [31:22] Rank ID, [21:0] Slot Index<br/>nccl_ep/tests/test_handle_maps.cu:103-104"]
```

Sources: `nccl_ep/tests/test_handle_maps.cu:1-115]()`

### Layout Info Counters and Query-Then-Allocate
To prevent static over-allocation of receive buffers, the library supports query-then-allocate workflows via `ncclEpLayoutInfo_t`.
* **`recv_total_counter`**: Populated by metadata scan kernels to report the exact number of incoming tokens prior to memory allocation `[nccl_ep/include/ep_enums.h:130-136]()`.
* **Overflow Handling**: Governed by `ncclEpOverflowPolicy_t`, which dictates whether excess tokens trigger a device trap (`NCCL_EP_OVERFLOW_TRAP`) or are silently dropped (`NCCL_EP_OVERFLOW_DROP`) while updating `recv_total_counter` `[nccl_ep/include/ep_enums.h:33-41]()`.

Sources: `nccl_ep/include/ep_enums.h:20-42]`, `nccl_ep/tests/test_output_layout.cu:16-19]()`

---

## 3. Handle Memory Sizing, Initialization, and Import

Handles manage communication state, routing tables, and device-side workspace memory. Their lifecycle transitions through sizing, initialization, updates, and cross-address-space imports.

```
Diagram: Handle Lifecycle and Memory Flow
```
```mermaid
graph LR
    Size["ncclEpHandleMemSize()<br/>Calculates bytes"] --> Alloc["Caller Allocates<br/>handle_mem buffer"]
    Alloc --> Init["ncclEpInitHandle()<br/>Binds group & config"]
    Init --> Update["ncclEpUpdateHandle()<br/>Refreshes routing"]
    Update --> Import["ncclEpImportHandle()<br/>Relocates snapshot"]
    Import --> Destroy["ncclEpHandleDestroy()<br/>Releases handles"]
```

Sources: `nccl_ep/tests/test_lifecycle.cu:5-24]()`

### Key Lifecycle Operations
* **Memory Sizing**: `ncclEpHandleMemSize()` determines the byte footprint required for routing tables and auxiliary scratchpads based on group parameters `[nccl_ep/tests/test_lifecycle.cu:9-11]()`.
* **Initialization & Updates**: `ncclEpInitHandle()` attaches a caller-provided or library-allocated buffer to an `ncclEpHandle_t`. `ncclEpUpdateHandle()` refreshes internal sparse-to-dense maps when routing metadata changes between iterations without reallocating state `[nccl_ep/tests/test_lifecycle.cu:6-8]()`.
* **Import & Relocatability**: `ncclEpImportHandle()` allows a handle snapshot (`handle_mem`) to be imported at a different virtual address space. This supports asynchronous worker threads or relocated graph buffers while maintaining valid routing resolution `[nccl_ep/tests/test_lifecycle.cu:12-18]()`.

Sources: `nccl_ep/tests/test_lifecycle.cu:1-24]()`

---

## 4. Counted Fabric (CFT) Host Support

For advanced Low-Latency (LL) transport across network fabrics, `nccl_ep` implements Counted Fabric (CFT) support using driver-level logical endpoints (`CUlogicalEndpoint`).

### Platform Facts and Validation
Before establishing CFT bindings, host logic collects `ncclEpCftPlatformFacts` and allgathers them across ranks to evaluate compatibility against `ncclEpCftPlatformFloors` (e.g., Blackwell architecture, CUDA 13.3+, driver API level 13030) `[nccl_ep/nccl_ep_cft.h:88-124]()`.

### Driver API Loading and Binding
Dynamic entry points for logical endpoints (`cuLogicalEndpointIdReserve`, `cuLogicalEndpointCreate`, `cuLogicalEndpointBindAddr`, etc.) are resolved at runtime via `cudaGetDriverEntryPointByVersion` `[nccl_ep/nccl_ep_cft.cc:28-68]()`.

```
Diagram: CFT Endpoint Initialization Flow
```
```mermaid
graph TD
    Query["Load CftDriverApi<br/>nccl_ep/nccl_ep_cft.cc:56"] --> Facts["Gather ncclEpCftPlatformFacts<br/>nccl_ep/nccl_ep_cft.h:91"]
    Facts --> Validate["Validate against ncclEpCftPlatformFloors<br/>nccl_ep/nccl_ep_cft.h:117"]
    Validate --> Reserve["cuLogicalEndpointIdReserve()<br/>nccl_ep/nccl_ep_cft.cc:44"]
    Reserve --> Create["cuLogicalEndpointCreate()<br/>nccl_ep/nccl_ep_cft.cc:46"]
    Create --> Bind["cuLogicalEndpointBindAddr()<br/>nccl_ep/nccl_ep_cft.cc:52"]
    Bind --> Buffers["Populate ncclEpLlCftBuffers<br/>nccl_ep/nccl_ep_cft.h:25"]
```

Sources: `nccl_ep/nccl_ep_cft.h:25-132]`, `nccl_ep/nccl_ep_cft.cc:25-144]()`

* **`ncclEpLlCftBuffers` Structure**: Embeds fabric memory mappings (`recv_base`, `recv_va`, `recv_mem_handle`), parity tracking (`dispatch_parity`), and cumulative byte expectation counters (`cumul_byte_expect_dev`) used by device kernels to verify transaction arrivals via hardware byte counters `[nccl_ep/nccl_ep_cft.h:25-72]()`.

Sources: `nccl_ep/nccl_ep_cft.h:25-72]`, `nccl_ep/nccl_ep_cft.cc:100-176]()`

---

# Page: High-Throughput (HT) Path

# High-Throughput (HT) Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/ht_ep.cuh](nccl_ep/device/ht_ep.cuh)
- [nccl_ep/device/ht_ep_adapter.cu](nccl_ep/device/ht_ep_adapter.cu)
- [nccl_ep/device/ht_ep_adapter.cuh](nccl_ep/device/ht_ep_adapter.cuh)
- [nccl_ep/device/ht_ep_configs.cuh](nccl_ep/device/ht_ep_configs.cuh)
- [nccl_ep/device/jit/ht_combine_jit.cuh](nccl_ep/device/jit/ht_combine_jit.cuh)
- [nccl_ep/device/jit/ht_dispatch_jit.cuh](nccl_ep/device/jit/ht_dispatch_jit.cuh)

</details>



## Purpose and Scope

The High-Throughput (HT) path provides optimized, pipelined dispatch and combine operations for Mixture-of-Experts (MoE) layers within `nccl-extensions`. It implements expert-major (EM), rank-major (FLAT), and advanced pull-push routing protocols designed to saturate high-bandwidth interconnects using asynchronous Tensor Memory Accelerator (`TMA`) operations and GPU-Initiated Network (`GIN`) primitives. 

This page serves as a high-level overview of the HT pipeline architecture, host adapters, chunking strategies, and metadata flows. For deep technical details on device routines, see [HT Dispatch and Combine Kernels](#2.2.1) and [HT Metadata Preprocessing and Scan Kernels](#2.2.2).

Sources: `nccl_ep/device/ht_ep.cuh:1-60` [nccl_ep/device/ht_ep.cuh:1-60](), `nccl_ep/device/ht_ep_configs.cuh:1-25` [nccl_ep/device/ht_ep_configs.cuh:1-25]()

---

## Core Pipeline Architecture and Chunking

The HT path divides token routing into discrete chunk-based transfer phases. Host-configured chunk sizes—such as the default RDMA chunk size defined by `HT_TOKENS_PER_CHUNK_RDMA_DEFAULT` [nccl_ep/device/ht_ep_configs.cuh:22]()—govern how tokens are batched for network traversal. The pipeline utilizes dedicated warp groups for cross-LSA network transport (`GIN_GROUP`), local LSA gather/scatter (`LSA_G2S_GROUP`, `LSA_S2G_GROUP`), and receiver table mapping (`MAP_GROUP`), managed dynamically via JIT compilation launchers [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-81]().

```mermaid
graph TD
    subgraph "Host Runtime & JIT Layer"
        A["convert_topk_to_routing_map"] --> B["build_count_metadata"]
        B --> C["compute_layout_info"]
        C --> D["launch_dispatch"]
        C --> E["launch_combine"]
    end

    subgraph "Device Kernel Execution"
        D --> F["nccl_ep_jit_ht_dispatch_kernel"]
        E --> G["nccl_ep_jit_ht_combine_kernel"]
        F --> H["PullTmaStage"]
        G --> I["combine_kernel_impl"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: High-Throughput path control and dataflow spanning host adapter APIs to JIT-compiled device kernels.*

Sources: `nccl_ep/device/ht_ep_adapter.cuh:57-126` [nccl_ep/device/ht_ep_adapter.cuh:57-126](), `nccl_ep/device/jit/ht_dispatch_jit.cuh:32-81` [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-81]()

---

## Metadata Preprocessing and Scan Operations

Before launching dispatch or combine kernels, the HT path executes preprocessing routines to convert sparse token routing maps into dense bitmasks and histograms. Host adapters invoke `convert_topk_to_routing_map` [nccl_ep/device/ht_ep_adapter.cuh:57-68]() to map sparse `topk_idx` tensor entries into LSA-team-padded byte bitmaps, while `build_count_metadata` [nccl_ep/device/ht_ep_adapter.cuh:78-99]() computes destination rank and expert frequency histograms.

For full architectural documentation on scan implementation variants and sparse-to-dense table construction, refer to [HT Metadata Preprocessing and Scan Kernels](#2.2.2).

```mermaid
graph TD
    TopkInput["topk_idx"] --> MapKernel["convert_topk_to_routing_map_kernel"]
    MapKernel --> BitMap["routing_bitmap"]
    TopkInput --> CountKernel["build_count_metadata"]
    CountKernel --> RankCnt["cnt_rank"]
    CountKernel --> ExpCnt["cnt_expert"]
    RankCnt --> LayoutInfo["compute_layout_info"]
    ExpCnt --> LayoutInfo

    style TopkInput fill:none,stroke:#000,stroke-width:1px
    style MapKernel fill:none,stroke:#000,stroke-width:1px
    style BitMap fill:none,stroke:#000,stroke-width:1px
    style CountKernel fill:none,stroke:#000,stroke-width:1px
    style RankCnt fill:none,stroke:#000,stroke-width:1px
    style ExpCnt fill:none,stroke:#000,stroke-width:1px
    style LayoutInfo fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Metadata preprocessing and routing map derivation pipeline.*

Sources: `nccl_ep/device/ht_ep_adapter.cu:39-140` [nccl_ep/device/ht_ep_adapter.cu:39-140](), `nccl_ep/device/ht_ep_adapter.cuh:57-126` [nccl_ep/device/ht_ep_adapter.cuh:57-126]()

---

## Dispatch and Combine Kernel Execution

The HT dispatch and combine kernels are dynamically specialized via JIT wrappers (`dispatch_jit_source` [nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159]() and `combine_jit_source` [nccl_ep/device/jit/ht_combine_jit.cuh:71-130]()). The dispatch kernel implements asynchronous TMA pull staging (`PullTmaStage`) to ingest remote rows and scatter them into expert-major (EM) memory slots [nccl_ep/device/ht_ep.cuh:75-130](). The combine kernel processes token reduction loops using register-resident accumulators bounded by `NCCL_EP_COMBINE_MAX_ACC` [nccl_ep/device/ht_ep.cuh:25-27]().

For detailed breakdowns of warp geometry layouts, mbarrier synchronization protocols, and local reduction phases, see [HT Dispatch and Combine Kernels](#2.2.1).

| Kernel Component | Associated Code Structure / Function | Role in Pipeline |
| :--- | :--- | :--- |
| **Pull Stage** | `ht_ep::PullTmaStage<kRowBytes>` [nccl_ep/device/ht_ep.cuh:75-130]() | Ingests remote rows via `cp.async.bulk` and scatters across K local EM slots. |
| **Dispatch JIT** | `nccl_ep::jit::compute_dispatch_warp_layout` [nccl_ep/device/jit/ht_dispatch_jit.cuh:54-81]() | Allocates warp groups for GIN, LSA G2S/S2G, mapping, and padding. |
| **Combine JIT** | `nccl_ep::jit::compute_combine_warp_layout` [nccl_ep/device/jit/ht_combine_jit.cuh:46-69]() | Configures warp groups for local and cross-LSA reduction pipelines. |

Sources: `nccl_ep/device/ht_ep.cuh:75-130` [nccl_ep/device/ht_ep.cuh:75-130](), `nccl_ep/device/jit/ht_dispatch_jit.cuh:54-81` [nccl_ep/device/jit/ht_dispatch_jit.cuh:54-81](), `nccl_ep/device/jit/ht_combine_jit.cuh:46-69` [nccl_ep/device/jit/ht_combine_jit.cuh:46-69]()

---

# Page: HT Dispatch and Combine Kernels

# HT Dispatch and Combine Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/ht_ep.cuh](nccl_ep/device/ht_ep.cuh)
- [nccl_ep/device/ht_ep_adapter.cu](nccl_ep/device/ht_ep_adapter.cu)
- [nccl_ep/device/ht_ep_adapter.cuh](nccl_ep/device/ht_ep_adapter.cuh)
- [nccl_ep/device/ht_ep_configs.cuh](nccl_ep/device/ht_ep_configs.cuh)
- [nccl_ep/device/jit/ht_combine_jit.cuh](nccl_ep/device/jit/ht_combine_jit.cuh)
- [nccl_ep/device/jit/ht_dispatch_jit.cuh](nccl_ep/device/jit/ht_dispatch_jit.cuh)
- [nccl_ep/tests/test_ht_combine_pp_interleave.cu](nccl_ep/tests/test_ht_combine_pp_interleave.cu)
- [nccl_ep/tests/test_ht_dispatch_pp_interleave.cu](nccl_ep/tests/test_ht_dispatch_pp_interleave.cu)

</details>



This page documents the High-Throughput (HT) expert parallelism dispatch and combine kernels, device-side structures, TMA-based pull/push stages, warp-specialized pipeline layouts, and local reduction/duplication primitives implemented in `nccl_ep/device/ht_ep.cuh` [nccl_ep/device/ht_ep.cuh:1-163]() and its associated JIT launchers and configurations [nccl_ep/device/jit/ht_dispatch_jit.cuh:1-165](), [nccl_ep/device/jit/ht_combine_jit.cuh:1-163](), [nccl_ep/device/ht_ep_configs.cuh:1-84]().

---

## 1. HT Core Device Structures and Constants

The HT architecture relies on compile-time configurable warp groups, memory region descriptors, and register-resident accumulator bounds defined in `ht_ep.cuh` and `ht_ep_configs.cuh`.

- **Accumulator Budget**: `NCCL_EP_COMBINE_MAX_ACC` defines the maximum number of register-resident `float2` accumulators (`acc_token_fp32[NUM_ACC]`) per thread, defaulting to `64` to fit within the `255`-register-per-thread budget while avoiding local memory spills for hidden dimensions up to `7168` [nccl_ep/device/ht_ep.cuh:14-27]().
- **Warp Specialization (`warp_group`)**: Cooperative work is divided among specialized warp groups (`GIN_GROUP`, `LSA_G2S_GROUP`, `LSA_S2G_GROUP`, `MAP_GROUP`, `PAD_GROUP`, `HEAD_EXTRA_GROUP`) parameterized by their warp count and starting warp rank [nccl_ep/device/ht_ep.cuh:141-157](), [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-47]().
- **Configuration Defaults**: Global pipeline counts, stage depths, and SM allocations (e.g., `NCCL_EP_HT_DISPATCH_STAGES = 12`, `NCCL_EP_HT_COMBINE_RED_WARPS = 4`) govern the staging queues and ring buffers [nccl_ep/device/ht_ep_configs.cuh:17-59]().

Sources: [nccl_ep/device/ht_ep.cuh:14-163](), [nccl_ep/device/ht_ep_configs.cuh:1-84](), [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-47]()

---

## 2. TMA Pull Stages and Ingest Pipelines

The pull dispatch path uses a read-once-scatter-many pattern mediated by `PullTmaStage`. A remote row is fetched via asynchronous bulk tensor memory access (`cp.async.bulk`) into per-warp shared memory and subsequently scattered to multiple Expert Memory (EM) slots.

### Data Flow and Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["RemoteGlobalMemory"] -->|"Remote Row Fetch"| B["PerWarpSmemBuffer"]
      B -->|"Scatter Store"| C["LocalEMSlots"]
    end
    subgraph "Code Entity Space"
      D["PullTmaStage<kRowBytes>"] -->|"issue() / load()"| E["cp.async.bulk"]
      E -->|"mbarrier arrival"| F["mbarrier_try_wait_parity"]
      F -->|"store()"| G["cp.async.bulk_commit_group"]
    end
```

- **`PullTmaStage::init`**: Initializes the 16B-aligned row buffer and per-warp `mbarrier` structure [nccl_ep/device/ht_ep.cuh:75-93]().
- **`PullTmaStage::issue` and `wait`**: Issues an asynchronous bulk copy from global to shared memory and blocks on `mbarrier_try_wait_parity` until transaction arrival [nccl_ep/device/ht_ep.cuh:103-121]().
- **`PullTmaStage::store`**: Commits asynchronous bulk stores from shared memory back to global EM target rows [nccl_ep/device/ht_ep.cuh:123-129]().
- **Flow Synchronization**: `bulk_wait_reads()` and `bulk_drain()` coordinate completion tracking without stalling the streaming pipeline [nccl_ep/device/ht_ep.cuh:63-71]().

Sources: [nccl_ep/device/ht_ep.cuh:43-130]()

---

## 3. Combine Reduce and Push Pipelines

Combine kernels (`combine_kernel_impl`) perform expert reduction and push-back of token partials. The warp allocation and pipeline geometry are orchestrated via `compute_combine_warp_layout` [nccl_ep/device/jit/ht_combine_jit.cuh:31-69]().

### Warp Group Organization in Combine

```mermaid
graph TD
    subgraph "Natural Language Space"
      A["Intra-LSA Reduction"] --> B["Cross-LSA Reduction"]
      B --> C["G2S Staging Pipeline"]
      C --> D["RDMA Push Transport"]
    end
    subgraph "Code Entity Space"
      E["LSA_RED_GROUP"] --> F["CROSS_LSA_RED_GROUP"]
      F --> G["LSA_G2S_GROUP"]
      G --> H["CROSS_LSA_G2S_GROUP"]
      H --> I["GIN_GROUP"]
    end
```

- **Accumulation Loops**: Reduction warps process token partials into thread-local float registers (`acc_token_fp32`), constrained by `NCCL_EP_COMBINE_MAX_ACC` [nccl_ep/device/ht_ep.cuh:14-27]().
- **Pipeline Stage Allocation**: Single-LSA teams prioritize deep G2S queues (`NCCL_EP_HT_COMBINE_LSA_STAGES_G2S = 12`), whereas multi-LSA RDMA configurations employ shallower pipelines (`NCCL_EP_HT_COMBINE_CROSS_LSA_STAGES_G2S = 4`) with dedicated cross-LSA RDMA warps (`CROSS_LSA_RDMA_GROUP_WARPS`) [nccl_ep/device/ht_ep_configs.cuh:41-52]().

Sources: [nccl_ep/device/ht_ep.cuh:14-27](), [nccl_ep/device/jit/ht_combine_jit.cuh:31-130](), [nccl_ep/device/ht_ep_configs.cuh:39-60]()

---

## 4. Local Permute, Duplicate, and Reduce Operations

When expert fanout requires local duplication or reduction (`NCCL_EP_HT_EM_LOCAL_DUP=1`), specialized pipelines handle intra-rank routing without traversing external interconnects [nccl_ep/device/ht_ep_configs.cuh:73-79]().

- **`local_dup` & `local_reduce`**: Configured with pipeline depths (`NCCL_EP_HT_LOCAL_DUP_PIPE_DEPTH = 8`, `NCCL_EP_HT_LOCAL_REDUCE_PIPE_DEPTH = 8`) [nccl_ep/device/ht_ep_configs.cuh:76-78]().
- **Warp Shuffle Broadcast**: `local_reduce` leverages `__shfl_sync` across lanes `0..PIPE_DEPTH-1` to broadcast cooperative G2S source lists directly within the warp, restricted to `PIPE_DEPTH <= 32` [nccl_ep/device/ht_ep_configs.cuh:80-84]().

Sources: [nccl_ep/device/ht_ep_configs.cuh:73-84]()

---

## 5. Warp Timing and JIT Launch Geometry

Runtime dispatch and combine execution paths are specialized via Just-In-Time compilation wrappers (`ht_dispatch_jit.cuh` and `ht_combine_jit.cuh`) [nccl_ep/device/jit/ht_dispatch_jit.cuh:1-165](), [nccl_ep/device/jit/ht_combine_jit.cuh:1-163]().

- **Dispatch Warp Layout (`compute_dispatch_warp_layout`)**: Calculates group warps for cross-LSA N2N, LSA G2S, LSA S2G, MAP tables, and PAD warps, ensuring a minimum of `kDispatchHeadWarps = 3` for barrier initialization and RDMA guarding [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-81]().
- **Kernel Launchers (`launch_dispatch` / `launch_combine`)**: Assemble template instantiations matching the exact `lsa_team_size`, `hidden_dim`, quantization recipe, and layout (`NCCL_EP_LAYOUT_EXPERT_MAJOR`, `RANK_MAJOR`, `FLAT`) before invoking the compiled PTX entry point [nccl_ep/device/jit/ht_dispatch_jit.cuh:161-165](), [nccl_ep/device/jit/ht_combine_jit.cuh:132-145]().

Sources: [nccl_ep/device/jit/ht_dispatch_jit.cuh:32-165](), [nccl_ep/device/jit/ht_combine_jit.cuh:31-145]()

---

# Page: HT Metadata Preprocessing and Scan Kernels

# HT Metadata Preprocessing and Scan Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/count_kernel.cuh](nccl_ep/device/count_kernel.cuh)
- [nccl_ep/device/ht_compact_prob.cuh](nccl_ep/device/ht_compact_prob.cuh)
- [nccl_ep/device/jit/ht_compact_prob_jit.cuh](nccl_ep/device/jit/ht_compact_prob_jit.cuh)
- [nccl_ep/device/jit/preprocess_jit.cuh](nccl_ep/device/jit/preprocess_jit.cuh)
- [nccl_ep/device/scan_kernel.cuh](nccl_ep/device/scan_kernel.cuh)
- [nccl_ep/ht_compact_prob.h](nccl_ep/ht_compact_prob.h)

</details>



## Purpose and Scope

This page documents the High-Throughput (HT) metadata preprocessing and prefix scan pipelines within `nccl_ep`. The HT path relies on fine-grained metadata processing to calculate expert and rank token distribution histograms, resolve sparse-to-dense mappings, execute parallel prefix scans (`scan_impl_flat` and `scan_impl_em`), construct rank masks (`rank_mask_t`), and handle compact probability payloads. These preprocessing stages execute prior to TMA pull-push data movement, establishing the routing offsets and buffer allocations required by the communication primitives.

---

## 1. Count Metadata and Histogram Construction

The count-exchange pipeline builds per-destination-rank and per-expert token frequency histograms from routing tokens. The host passes configuration parameters via `build_count_metadata_param_t`, and device execution is handled by `build_count_metadata_impl`.

The kernel processes tokens across a grid-strided loop, reading routing indices from `topk_idx`, caching them into `cached_topk_idx` for dense probability reconstruction, and building destination rank bitmaps (`token_dst_rank_bitmap`) alongside atomic increments for expert counts (`cnt_expert`) and rank counts (`cnt_rank`).

```
[build_count_metadata_param_t] --> [build_count_metadata_impl]
                                         |
         +-------------------------------+-------------------------------+
         |                               |                               |
         v                               v                               v
[cnt_expert histogram]         [cnt_rank histogram]           [token_dst_rank_bitmap]
```

Key symbols involved in count metadata preprocessing:
- `build_count_metadata_param_t`: Configuration structure defining input expert indices, output counters, and LSA team sizing [nccl_ep/device/count_kernel.cuh:15-29]().
- `build_count_metadata_impl`: Template device function performing token frequency histograms, rank deduplication via bitsets, and LSA gate generation [nccl_ep/device/count_kernel.cuh:31-94]().

Sources: [nccl_ep/device/count_kernel.cuh:15-94]()

---

## 2. Shared-Memory Layout and Geometry (`scan_flat_smem_t` & `scan_geometry_t`)

Prefix scan kernels allocate dynamic shared memory using `scan_flat_smem_t`. This structure defines mutually exclusive memory layouts for FLAT rank-scan regions and Expert-Major (EM) permute regions, ensuring proper byte alignment and bounds verification without overlapping sub-regions [nccl_ep/device/scan_kernel.cuh:48-53]().

```
+-------------------------------------------------------------------------+
| scan_flat_smem_t::from_raw()                                            |
|   ├── warp_rank_sums      [num_warps * num_ranks]                       |
|   ├── block_prefix        [num_ranks]                                   |
|   ├── warp_prefix         [num_warps * num_ranks]                       |
|   ├── expert_counts       [experts_per_rank] (if ENABLE_PER_EXPERT_COUNTS)|
|   └── EM-permute region   (if ENABLE_EM_PERMUTE)                        |
|       ├── expert_warp_sums                                              |
|       ├── expert_block_prefix                                           |
|       └── overflow_flag                                                 |
+-------------------------------------------------------------------------+
```

The shared geometry for scan kernels is encapsulated by `scan_geometry_t`, which tracks token counts per thread, warp, and block, as well as LSA team team parameters and thread offsets [nccl_ep/device/scan_kernel.cuh:107-119]().

- `scan_flat_smem_t`: Manages shared memory offsets, integer requirements (`num_ints`), and byte sizing (`byte_size`) for scan primitives [nccl_ep/device/scan_kernel.cuh:53-103]().
- `scan_geometry_t`: Geometry descriptor passed by reference to scan helper routines [nccl_ep/device/scan_kernel.cuh:107-119]().

Sources: [nccl_ep/device/scan_kernel.cuh:53-119]()

---

## 3. Flat and EM Scan Kernels and JIT Integration

Rank masks and prefix scan kernels determine token routing boundaries across ranks and experts. `rank_mask_t` provides fixed-size bit vectors for tracking rank membership [nccl_ep/device/scan_kernel.cuh:26-46]().

JIT compilation wrappers generate specialized scan kernels at runtime based on block sizing, LSA team geometry, and expert counts.

```
[jit_runtime] ---> [scan_flat_jit_source()] ---> [kScanFlatJitEntryName] ---> [ht_ep::scan_impl_flat]
[jit_runtime] ---> [scan_em_jit_source()]   ---> [kScanEmJitEntryName]   ---> [ht_ep::scan_impl_em]
```

Key JIT and scan kernel management symbols:
- `rank_mask_t`: Template structure managing 64-bit word arrays with device inline methods (`test`, `set`, `any`, `clear`) [nccl_ep/device/scan_kernel.cuh:26-46]().
- `kScanFlatJitEntryName` / `kScanEmJitEntryName`: Entry point strings for flat and EM JIT kernels [nccl_ep/device/jit/preprocess_jit.cuh:25-26]().
- `scan_flat_jit_source()` / `scan_em_jit_source()`: Source generators building specialized CUDA C++ source text for JIT compilation [nccl_ep/device/jit/preprocess_jit.cuh:28-98]().
- `launch_scan_flat()`: Host launcher handling variant hashing, caching, and stream dispatch [nccl_ep/device/jit/preprocess_jit.cuh:100-154]().

Sources: [nccl_ep/device/scan_kernel.cuh:26-46](), [nccl_ep/device/jit/preprocess_jit.cuh:28-154]()

---

## 4. Compact Probability Path and Sparse-to-Dense Maps

When payloads are transmitted in compact format, the communication path avoids transferring sparse weight matrices by packing weights and global expert identifiers into fixed-width rows.

The compact row format stores floating-point weights followed by packed 16-bit expert IDs, aligned to 16-byte boundaries [nccl_ep/ht_compact_prob.h:13-22]().

```
+-----------------------------------------------------------------+
| compact_prob_output_param_t                                     |
|   ├── wire_prob           (opaque wire payload)                 |
|   ├── local_expert_routing_map (LERM bitmap / array)            |
|   └── recv_topk_weights / recv_topk_idx                         |
+-----------------------------------------------------------------+
                                 |
                                 v
[compact_prob_to_output()] ---> [compact_find_pos()] ---> [sparse-to-dense map]
```

Key symbols for the compact probability path:
- `compact_prob_output_param_t`: Parameter structure configuring wire probability inputs, LERM routing maps, and output weight/index buffers [nccl_ep/device/ht_compact_prob.cuh:18-36]().
- `compact_find_pos()`: Helper function performing bit-preserving searches over wire probability rows to locate target global expert indices [nccl_ep/device/ht_compact_prob.cuh:38-52]().
- `compact_prob_to_output()`: Template device kernel mapping compact wire probabilities back to dense expert routing positions for downstream consumption [nccl_ep/device/ht_compact_prob.cuh:55-164]().
- `launch_compact_prob_output()`: JIT launcher managing specialization for position widths (`u8` vs `u16`) and sorted top-k configurations [nccl_ep/device/jit/ht_compact_prob_jit.cuh:36-62]().

Sources: [nccl_ep/ht_compact_prob.h:13-56](), [nccl_ep/device/ht_compact_prob.cuh:18-164](), [nccl_ep/device/jit/ht_compact_prob_jit.cuh:36-62]()

---

# Page: Low-Latency (LL) Path

# Low-Latency (LL) Path

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/jit/ll_dispatch_jit.cuh](nccl_ep/device/jit/ll_dispatch_jit.cuh)
- [nccl_ep/device/ll_ep.cuh](nccl_ep/device/ll_ep.cuh)
- [nccl_ep/include/common.hpp](nccl_ep/include/common.hpp)
- [nccl_ep/tests/test_quantization_recipe.cu](nccl_ep/tests/test_quantization_recipe.cu)

</details>



## Purpose and Scope
The Low-Latency (LL) path in `nccl_ep` implements highly optimized, low-overhead dispatch and combine pipelines designed for Mixture-of-Experts (MoE) routing. By utilizing direct NVLink peer-to-peer operations (LSA — Local Sub-Agent/Access) and NCCL GIN (Group Inter-Node) transports, the LL path minimizes kernel launch latencies and communication overheads for both intra-node and inter-node expert parallelism. 

This parent page provides a high-level overview of the LL dispatch and combine subsystems, epoch-based synchronization, hardware transport mechanisms, and host adapter dispatch logic. For deep technical details, refer to the linked child pages.

Sources: `nccl_ep/device/ll_ep.cuh:1-52`(), `nccl_ep/include/common.hpp:1-51`()

---

## Architecture Overview

```mermaid
graph TD
    Host["Host Runtime API"] --> Adapter["ll_ep_adapter.cuh / call_dispatch"]
    Adapter --> Selector["ll_dispatch_select_algo"]
    Selector --> JIT["jit_runtime.hpp / JIT Compilation"]
    JIT --> Kernels["ll_ep.cuh / dispatch_kernel_impl"]
    Kernels --> LSA["ll_dispatch_lsa.cuh / LSA Transport"]
    Kernels --> GIN["ll_gin.cuh / GIN Transport"]
```
*Figure 1: High-level architectural flow of the LL dispatch path, mapping host runtime adapters to JIT-compiled device kernels and underlying LSA/GIN transports.*

Sources: `nccl_ep/device/ll_ep.cuh:1-35`(), `nccl_ep/device/jit/ll_dispatch_jit.cuh:48-95`()

---

## 1. LL Kernels and Layout (#2.3.1)

The LL subsystem organizes communication buffers using structured layouts (`LowLatencyLayout`) such as rank-major and expert-major formats. Kernels like `dispatch_kernel_impl` and `combine_kernel_impl` utilize the `DispatchHdr` wire format and epoch-based synchronization protocols to safely stream tokens across ranks. Mask kernels and GIN helpers manage peer active-mask states and context lookups.

For details, see [LL Kernels and Layout](#2.3.1).

Sources: `nccl_ep/device/ll_ep.cuh:60-162`(), `nccl_ep/device/jit/ll_dispatch_jit.cuh:28-50`()

---

## 2. LSA Primitives and TMA Pipelines (#2.3.2)

Intra-node data movement relies on Local Sub-Agent (LSA) primitives defined in `device_primitives.cuh`. The LL path implements specialized 1-sided and 2-sided kernels (`ll_dispatch_lsa`, `ll_combine_lsa`) that leverage asynchronous hardware features including Tensor Memory Accelerator (TMA) copy engines, `mbarrier` synchronization objects, and shared-memory budgeting.

For details, see [LSA Primitives and TMA Pipelines](#2.3.2).

Sources: `nccl_ep/device/ll_ep.cuh:18-30`(), `nccl_ep/device/jit/ll_dispatch_jit.cuh:75-90`()

---

## 3. LL Host Adapters and Kernel Selection (#2.3.3)

Host-side invocation relies on adapter functions (`call_dispatch`, `call_combine`, `call_clean`) that unpack configuration parameter structs, resolve Streaming Multiprocessor (SM) and warp geometry, evaluate kernel eligibility recipes, and manage the Custom Fabric Transport (CFT) device path.

For details, see [LL Host Adapters and Kernel Selection](#2.3.3).

Sources: `nccl_ep/device/jit/ll_dispatch_jit.cuh:52-105`()

---

```mermaid
graph TD
    SubDispatch["ll_dispatch_select_algo"] --> AlgDefault["LlDispatchAlgo::kDefault"]
    SubDispatch --> Alg2Sided["LlDispatchAlgo::k2SidedRmLsa"]
    SubDispatch --> AlgTma["LlDispatchAlgo::k2SidedRmLsaTma"]
    SubDispatch --> AlgCft["LlDispatchAlgo::kCftRmLsa"]
```
*Figure 2: Kernel selection algorithms mapped to code enumerations in `ll_dispatch_jit.cuh`.*

Sources: `nccl_ep/device/jit/ll_dispatch_jit.cuh:48-94`()

---

# Page: LL Kernels and Layout

# LL Kernels and Layout

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/jit/ll_dispatch_jit.cuh](nccl_ep/device/jit/ll_dispatch_jit.cuh)
- [nccl_ep/device/ll/ll_common.cuh](nccl_ep/device/ll/ll_common.cuh)
- [nccl_ep/device/ll/ll_gin.cuh](nccl_ep/device/ll/ll_gin.cuh)
- [nccl_ep/device/ll/ll_logfmt.cuh](nccl_ep/device/ll/ll_logfmt.cuh)
- [nccl_ep/device/ll/ll_mask.cuh](nccl_ep/device/ll/ll_mask.cuh)
- [nccl_ep/device/ll_ep.cuh](nccl_ep/device/ll_ep.cuh)
- [nccl_ep/include/common.hpp](nccl_ep/include/common.hpp)
- [nccl_ep/tests/test_ll_epoch_protocol.cu](nccl_ep/tests/test_ll_epoch_protocol.cu)
- [nccl_ep/tests/test_quantization_recipe.cu](nccl_ep/tests/test_quantization_recipe.cu)

</details>



## Purpose and Scope

This page provides full technical documentation for the Low-Latency (LL) path within `nccl-extensions` (`nccl_ep`), focusing on dispatch and combine kernel implementations (`dispatch/combine_kernel_impl`), low-latency layouts, buffer architectures, wire formats (`DispatchHdr`), epoch protocols, active-rank masking, LogFMT compression, and GIN (GPU Initiated Network) communication helpers.

Sources: `nccl_ep/device/ll_ep.cuh:1-162`, `nccl_ep/include/common.hpp:1-52`

---

## Low-Latency Layouts and Buffer Architecture

The low-latency subsystem organizes communication buffers into double-buffered epochs, maintaining strict 128-byte alignment (`NUM_BUFFER_ALIGNMENT_BYTES = 128`) to facilitate efficient vector loads and stores (`int4`) [nccl_ep/include/common.hpp:21()]. Tokens are routed via two primary transport paths depending on peer topology:
1. **Intra-LSA (NVLink Direct Path):** Peers reachable via NVLink bypass receive staging buffers by writing directly into the target rank's receive window (`recvBuf`) using split layouts. Headers and payloads are written independently [nccl_ep/device/ll_ep.cuh:66-138].
2. **Cross-LSA (RDMA Path):** Peers across network boundaries utilize `gin.put` transactions to transmit interleaved message slots containing headers, payloads, and optional scales [nccl_ep/device/ll_ep.cuh:74-75, nccl_ep/device/ll/ll_gin.cuh:31-54()].

```mermaid
graph TD
    subcode["Code Entity Space"]
        ST["sendToken()"] --> P2P{"dstSrcRankP2pPtr != 0"}
        P2P -->|Yes NVLink| NV["st_na_global() -> Split Layout"]
        P2P -->|No RDMA| RD["ginPut() -> Interleaved Slot"]
        NV --> RW["recvDataWindow / rcvScalesWin"]
        RD --> SW["syncWindow / GIN Net"]
    end
```
*Figure 1: Natural Language to Code Entity Space mapping for low-latency token dispatch routing.*

Sources: `nccl_ep/device/ll_ep.cuh:66-158`, `nccl_ep/include/common.hpp:18-22`, `nccl_ep/device/ll/ll_gin.cuh:31-54`

---

## DispatchHdr Wire Format and Token Routing Metadata

Messages transferred over the LL path are prefixed with a `DispatchHdr` structure that dictates routing, token identifiers, and top-k expert selection indices (`rtr`) [nccl_ep/device/ll/ll_common.cuh:99-137()]. 

When tokens arrive at a destination rank under the rank-major layout (`NCCL_EP_LAYOUT_RANK_MAJOR`), the `recordRankMajorRecvTokenMetadata` helper processes the wire header cooperatively across warp lanes [nccl_ep/device/ll/ll_common.cuh:99-137()]:

```cpp
__device__ __forceinline__ void recordRankMajorRecvTokenMetadata(
    const DispatchHdr<NCCL_EP_LAYOUT_RANK_MAJOR>* recvHdr,
    int slot, int numTopk, int numLocalExperts, int currRank,
    int laneId, int* recvSrcInfo, int32_t* outRecvTopkIdx,
    float* outRecvTopkWeights, ncclEpExpertIdKind_t recvTopkIdxKind)
```

- **Lane 0 Actions:** Records the `token_id` and staging `slot` into `recvSrcInfo` [nccl_ep/device/ll/ll_common.cuh:113-115()].
- **Top-K Evaluation:** Evaluates expert routing IDs against local expert ranges (`globalExpertStartIdx`) and populates global or local expert indices into output tensors [nccl_ep/device/ll/ll_common.cuh:116-136()].

Sources: `nccl_ep/device/ll/ll_common.cuh:99-137`, `nccl_ep/device/ll_ep.cuh:126-140`

---

## Epoch Protocol and Double-Buffering Mechanics

Low-latency communications rely on an epoch state machine (`LowLatencyEpochState`) to alternate between buffer banks without synchronization hazards [nccl_ep/device/ll/ll_common.cuh:18-72()]. Split-phase operations allow send and receive actions to be invoked independently or combined [nccl_ep/tests/test_ll_epoch_protocol.cu:23-45()].

```mermaid
graph TD
    Start["selectLowLatencyEpoch()"] --> CheckPhases{"phases & SEND_PHASE"}
    CheckPhases -->|Send Only| SetPending["epochState->pending_epoch = epoch; send_in_flight = 1"]
    CheckPhases -->|Full Op| IncEpoch["epochState->epoch++"]
    SetPending --> RecvCall["recvOnly() / completeFullLowLatencyEpoch()"]
    RecvCall --> IncEpochRecv["epochState->epoch++ ; send_in_flight = 0"]
```
*Figure 2: State transitions in `selectLowLatencyEpoch` and epoch advancement.*

Key functions governing epoch transitions:
- `selectLowLatencyEpoch`: Determines the active send buffer bank and tracks in-flight split-phase transactions [nccl_ep/device/ll/ll_common.cuh:18-40()].
- `completeFullLowLatencyEpoch`: Advances the epoch counter at grid-wide synchronization points or elected CTA boundaries [nccl_ep/device/ll/ll_common.cuh:59-72()].

Sources: `nccl_ep/device/ll/ll_common.cuh:18-72`, `nccl_ep/tests/test_ll_epoch_protocol.cu:23-45`

---

## Mask Kernels and Hybrid Synchronization Barriers

Active-rank fault tolerance utilizes rank bitmasks where `1` indicates an active rank and `0` signifies a failed or masked rank (`rankMask == nullptr` disables masking) [nccl_ep/device/ll/ll_mask.cuh:18-29()].

The `maskAwareBarrier` implementation coordinates synchronization across mixed NVLink and RDMA topologies [nccl_ep/device/ll/ll_mask.cuh:44-151()]:
- **NVLink Peers:** Exchange state via direct P2P atomic updates and acquire loads (`st_release_sys_global` / `ld_acquire_sys_global`) [nccl_ep/device/ll/ll_mask.cuh:89, 112()].
- **RDMA Peers:** Utilize asynchronous GIN signals via `sendGinBarrierSignal` (a 0-byte put carrying `ncclGin_SignalAdd`) [nccl_ep/device/ll/ll_mask.cuh:86(), nccl_ep/device/ll/ll_gin.cuh:79-88()].
- **Timeouts:** Bounded by `timeoutCycles` (derived from `NUM_TIMEOUT_CYCLES`), exceeding which forces the unresponsive peer's mask bit to `0` [nccl_ep/include/common.hpp:44(), nccl_ep/device/ll/ll_mask.cuh:110-117()].

Sources: `nccl_ep/device/ll/ll_mask.cuh:19-151`, `nccl_ep/device/ll/ll_gin.cuh:79-88`, `nccl_ep/include/common.hpp:42-48`

---

## LogFMT Compression and GIN Transport Helpers

### LogFMT-10 Compression
The LL path supports LogFMT-10 compression to reduce bandwidth consumption for float16/bfloat16 payloads [nccl_ep/device/ll/ll_logfmt.cuh:15-104()]:
- `logfmtEncode`: Computes per-128-channel amax/amin values, converts values into 10-bit logarithmic representations packed into 160-bit words, and preserves sign bits [nccl_ep/device/ll/ll_logfmt.cuh:16-92()].
- `logfmtCheckAmaxmin` & `logfmtDecodeAccumulate`: Verify scaling factors and reconstruct floating-point accumulations during receive operations [nccl_ep/device/ll/ll_logfmt.cuh:107-148()].

### GIN Transport Helpers
Network operations interface with NCCL's GIN transport layer using specialized context extractors and put primitives [nccl_ep/device/ll/ll_gin.cuh:18-75()]:
- `getCommId(int hashKey)` and `getCtxId(int hashKey)`: Decompose launch hash keys into communicator and context IDs based on `MAX_NCCL_GIN_CTX_PER_COMM` [nccl_ep/device/ll/ll_gin.cuh:16-24()].
- `ginPut`: Wraps `ncclGin::put` across world teams with zero-counter configurations [nccl_ep/device/ll/ll_gin.cuh:31-54()].
- `waitGinSignal`: Polls signal slots until receipt thresholds are satisfied or timeouts occur [nccl_ep/device/ll/ll_gin.cuh:60-75()].

Sources: `nccl_ep/device/ll/ll_logfmt.cuh:15-148`, `nccl_ep/device/ll/ll_gin.cuh:18-88`

---

## Kernel Implementation Dispatch

Kernel variants are selected dynamically at runtime via `ll_dispatch_select_algo` based on hardware features, quantization recipes, layout specifications, and CFT (Custom Fabric Transport) configurations [nccl_ep/device/jit/ll_dispatch_jit.cuh:30-94()].

| `LlDispatchAlgo` Enum | Target Implementation / Role | Key Constraints & Eligibility |
| :--- | :--- | :--- |
| `kDefault` | General umbrella dispatch kernel | Universal fallback for complex layouts, expert-major modes, or partial tiles [nccl_ep/device/jit/ll_dispatch_jit.cuh:33-35()]. |
| `k2SidedRmLsa` | STORE LSA-only rank-major SIMT kernel | NVLink-only, rank-major layout, full warp-sized vector tiles, recipes: NONE, FWD, DS_FP8E3M4 [nccl_ep/device/jit/ll_dispatch_jit.cuh:36-38()]. |
| `kCftRmLsa` | CFT LSA-only rank-major kernel | Enabled when CFT is active and recipe is `NONE` [nccl_ep/device/jit/ll_dispatch_jit.cuh:39-42()]. |
| `k2SidedRmLsaTma` | TMA-pipelined SEND LSA kernel | Selected when `lsaMode == NcclEpDispatchLsaMode::kTma` and eligibility criteria are met [nccl_ep/device/jit/ll_dispatch_jit.cuh:43-47()]. |

Sources: `nccl_ep/device/jit/ll_dispatch_jit.cuh:30-94`

---

# Page: LSA Primitives and TMA Pipelines

# LSA Primitives and TMA Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/cuda_compat_shims.cuh](nccl_ep/device/cuda_compat_shims.cuh)
- [nccl_ep/device/device_primitives.cuh](nccl_ep/device/device_primitives.cuh)
- [nccl_ep/device/ll/ll_combine_lsa.cuh](nccl_ep/device/ll/ll_combine_lsa.cuh)
- [nccl_ep/device/ll/ll_common.cuh](nccl_ep/device/ll/ll_common.cuh)
- [nccl_ep/device/ll/ll_dispatch_lsa.cuh](nccl_ep/device/ll/ll_dispatch_lsa.cuh)
- [nccl_ep/device/ll/ll_ep_smem.cuh](nccl_ep/device/ll/ll_ep_smem.cuh)
- [nccl_ep/device/macros.cuh](nccl_ep/device/macros.cuh)

</details>



## Purpose and Scope

This page provides full technical documentation for the Low-Latency (LL) Local Sub-Agent (LSA) primitives, data movement kernels, shared-memory budgeting, and TMA (Tensor Memory Accelerator) pipelines implemented in `nccl_ep/device/ll/ll_dispatch_lsa.cuh`, `nccl_ep/device/ll/ll_combine_lsa.cuh`, and `nccl_ep/device/device_primitives.cuh`. 

Unlike the general LL dispatch and combine paths which include fallback routes via GIN (Global Inter-Node) RDMA transport, the LSA path assumes all destination ranks are NVLink-reachable within the same local team. This specialized scope enables streamlined, high-performance execution using direct P2P stores, hardware atomics, `mbarrier` objects, and TMA asynchronous bulk copies.

---

## 1. Device Primitives and Wire-Type Helpers (`device_primitives.cuh`)

The LSA and LL data paths rely on specialized device-level primitives for warp-unrolled copying, type casting, wire-format mapping, and atomic signaling.

### Warp-Level Copying and Wire Types
Vectorized copies across warp lanes are managed by compile-time unrolled macros and type-trait templates defined in `nccl_ep/device/device_primitives.cuh`:
* `UNROLLED_WARP_COPY`: A macro that unrolls loops over warp lanes (`LANE_ID < 32` multiplied by an unroll factor) to load and store data blocks using customizable load/store functions [nccl_ep/device/device_primitives.cuh:23-48]().
* `wire_type`: A template mapping NCCL data types (`ncclDataType_t`) to their corresponding unsigned integer wire representations (e.g., `ncclFloat32` $\to$ `uint32_t`, `ncclFloat16`/`ncclBfloat16` $\to$ `uint16_t`, and 8-bit types $\to$ `uint8_t`) [nccl_ep/device/device_primitives.cuh:115-142]().
* Token Pair Converters: `ld_token_pair` and `st_token_pair` handle per-dtype conversions (such as `__half22float2` and `__float22half2_rn`) between raw buffer bases and `float2` accumulator pairs [nccl_ep/device/device_primitives.cuh:150-177]().

### Atomics, Fences, and Compatibility Shims
* `compiler_fence`: Emits a compiler barrier memory clobber (`asm volatile("" ::: "memory");`) without issuing a hardware fence [nccl_ep/device/device_primitives.cuh:56-58]().
* `ld_read_only_global`: Wraps `__ldg` for read-only global memory cache loads [nccl_ep/device/device_primitives.cuh:60-63]().
* `atomic_add_relaxed_global` and `atomic_or_relaxed_shared`: Provide relaxed atomic updates for counters and masks [nccl_ep/device/device_primitives.cuh:65-72]().
* CUDA Compatibility Shims (`nccl_ep/device/cuda_compat_shims.cuh`): Provide fallback implementations for CUDA 13+ features (such as `cuda::ptx::elect_sync` for warp leader election and `cp_async_bulk` for shared-to-global asynchronous bulk copies with `mbarrier` completion tracking) when compiling on earlier CUDA toolchains [nccl_ep/device/cuda_compat_shims.cuh:34-93]().

Sources: `nccl_ep/device/device_primitives.cuh`, `nccl_ep/device/cuda_compat_shims.cuh`

---

## 2. LSA Kernels: 1-Sided vs 2-Sided Execution

The LSA dispatch and combine operations remove RDMA/GIN fallbacks, operating entirely over NVLink direct peer-to-peer (P2P) memory accesses.

### LSA Dispatch Pipeline (`ll_dispatch_lsa.cuh`)
The LSA dispatch kernel splits token routing into header copying and payload writing:
* `lsaDispatchScaleBytes`: Computes per-token scale byte requirements for unquantized, forwarded scales (`NCCL_EP_DISP_QUANT_FWD`), or fused DS-FP8E3M4 payloads [nccl_ep/device/ll/ll_dispatch_lsa.cuh:32-42]().
* `sendTokenHeaderLsa`: Copies the split-layout routing header (`DispatchHdr`) into the destination rank's slot and computes the peer payload destination address [nccl_ep/device/ll/ll_dispatch_lsa.cuh:46-67]().
* `sendTokenLsa`: Executes direct NVLink vector copies of token data and optional scales into peer buffers or zero-copy output windows [nccl_ep/device/ll/ll_dispatch_lsa.cuh:74-116]().
* `sendTokenDsFp8Lsa`: Handles pre-quantized or on-the-fly DS-FP8E3M4 quantization and scale writing across NVLink [nccl_ep/device/ll/ll_dispatch_lsa.cuh:119-157]().

```mermaid
graph TD
    A["InputTokenData(srcData)"] --> B["sendTokenHeaderLsa"]
    B --> C["PeerHeaderSlot(dstHdrInt4)"]
    B --> D["ComputePayloadDest(payloadDst)"]
    D --> E["ZeroCopyWindowResolve(resolveLsaRecvPointer)"]
    E --> F["VectorStoreNVLink(dstDataVec)"]
    
    sub_sources[Sources: nccl_ep/device/ll/ll_dispatch_lsa.cuh]
```
Sources: `nccl_ep/device/ll/ll_dispatch_lsa.cuh`

### LSA Combine Pipeline (`ll_combine_lsa.cuh`)
The LSA combine kernel executes a rank-major 2-sided reduction flow:
* `sendRankFinishFlagLsa`: Publishes a ready/finish flag into the target rank's receive flag buffer via relaxed system atomics (`st_relaxed_sys_global`) [nccl_ep/device/ll/ll_combine_lsa.cuh:84-97]().
* `waitForAllRanksFinishLsa`: Each thread independently polls peer completion flags with timeout tracking (`clock64()`), using warp-parallel checks and `__syncthreads()` propagation to synchronize access without grid-wide barriers [nccl_ep/device/ll/ll_combine_lsa.cuh:119-140]().

Sources: `nccl_ep/device/ll/ll_combine_lsa.cuh`

---

## 3. Shared-Memory Budgeting and TMA Pipelines (`ll_ep_smem.cuh`)

Dynamic shared-memory allocation and asynchronous TMA transfers are governed by layout formulas in `nccl_ep/device/ll/ll_ep_smem.cuh`.

### Layout and Unroll Calculations
* `send_unrolls`: Determines the warp unroll factor (`kMaxSendUnrolls` = 4 or `kMinSendUnrolls` = 2) based on hidden dimension alignment [nccl_ep/device/ll/ll_ep_smem.cuh:60-63]().
* `recv_unrolls`: Selects the smallest receive unroll factor where the receive group (decode warps plus TMA management warps) fits within the maximum CTA warp limit (`kMaxCtaWarps` = 32) [nccl_ep/device/ll/ll_ep_smem.cuh:88-93]().
* `send_warp_smem_bytes` / `send_smem_bytes`: Computes per-warp shared memory required for multi-stage (`kNumStages` = 3) TMA buffers and metadata tails [nccl_ep/device/ll/ll_ep_smem.cuh:128-138]().
* `recv_tma_buffer_bytes`: Calculates buffer sizes for receive groups, including TMA barriers (`kRecvTmaBarriers` = 2 `mbarrier` objects) and padded token payloads [nccl_ep/device/ll/ll_ep_smem.cuh:140-143]().

```mermaid
graph TD
    A["HiddenDimensionAndDtype(hidden, elem_bytes)"] --> B["recv_unrolls"]
    B --> C["recv_padded_hidden_int4"]
    C --> D["recv_tma_buffer_bytes"]
    D --> E["mbarrierAndPayloadAllocation(kRecvTmaBarriers)"]
    E --> F["TMAAsyncBulkCopyAndPipeline"]

    sub_sources[Sources: nccl_ep/device/ll/ll_ep_smem.cuh]
```
Sources: `nccl_ep/device/ll/ll_ep_smem.cuh`

---

## Summary Table of Key LSA and TMA Functions

| Component / File | Symbol / Function Name | Role / Description |
| :--- | :--- | :--- |
| `device_primitives.cuh` | `UNROLLED_WARP_COPY` | Warp-unrolled memory copy macro across 32 lanes [nccl_ep/device/device_primitives.cuh:23-48]() |
| `device_primitives.cuh` | `wire_type` / `wire_t` | Compile-time wire datatype mapping for token transfers [nccl_ep/device/device_primitives.cuh:115-142]() |
| `ll_dispatch_lsa.cuh` | `sendTokenHeaderLsa` | Copies routing headers and computes peer slot addresses [nccl_ep/device/ll/ll_dispatch_lsa.cuh:46-67]() |
| `ll_dispatch_lsa.cuh` | `sendTokenLsa` | Executes direct NVLink token and scale transfers [nccl_ep/device/ll/ll_dispatch_lsa.cuh:74-116]() |
| `ll_combine_lsa.cuh` | `sendRankFinishFlagLsa` | Publishes 2-sided rank finish flags via system atomics [nccl_ep/device/ll/ll_combine_lsa.cuh:84-97]() |
| `ll_combine_lsa.cuh` | `waitForAllRanksFinishLsa` | Parallel peer readiness poll with timeout enforcement [nccl_ep/device/ll/ll_combine_lsa.cuh:119-140]() |
| `ll_ep_smem.cuh` | `recv_unrolls` | Computes optimal decode warp unrolling under CTA limits [nccl_ep/device/ll/ll_ep_smem.cuh:88-93]() |
| `ll_ep_smem.cuh` | `recv_tma_buffer_bytes` | Sizes TMA staging buffers and `mbarrier` storage [nccl_ep/device/ll/ll_ep_smem.cuh:140-143]() |

Sources: `nccl_ep/device/device_primitives.cuh`, `nccl_ep/device/ll/ll_dispatch_lsa.cuh`, `nccl_ep/device/ll/ll_combine_lsa.cuh`, `nccl_ep/device/ll/ll_ep_smem.cuh`

---

# Page: LL Host Adapters and Kernel Selection

# LL Host Adapters and Kernel Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/ll/ll_dispatch_recipe.cuh](nccl_ep/device/ll/ll_dispatch_recipe.cuh)
- [nccl_ep/device/ll/ll_lsa_primitives.cuh](nccl_ep/device/ll/ll_lsa_primitives.cuh)
- [nccl_ep/device/ll_ep_adapter.cu](nccl_ep/device/ll_ep_adapter.cu)
- [nccl_ep/device/ll_ep_adapter.cuh](nccl_ep/device/ll_ep_adapter.cuh)
- [nccl_ep/device/ll_ep_cft.cuh](nccl_ep/device/ll_ep_cft.cuh)
- [nccl_ep/tests/test_ll_kernel_selection.cu](nccl_ep/tests/test_ll_kernel_selection.cu)

</details>



## Purpose and Scope
This page details the host-side infrastructure supporting the Low-Latency (LL) Expert Parallelism (EP) path in `nccl-extensions`. Specifically, it covers the host adapters (`call_dispatch`, `call_combine`, and `call_clean`), parameter structures, dynamic SM and warp geometry resolution, runtime kernel eligibility and recipe selection (`ll_dispatch_select_algo`, `ll_combine_select_kernel`), and the Compressed Fabric Transport (CFT) device path (`cftPairUsesCft`, `CftTileGeometry`).

---

## 1. Host Adapters: `call_dispatch`, `call_combine`, and `call_clean`

The host runtime coordinates low-latency operations by validating workspace geometry, configuring shared memory limits, setting up quantization recipes, and marshaling parameters into device-bound argument structures (`dispatch_kernel_args_t`). 

The primary adapter function for dispatch is `call_dispatch`, defined in `nccl_ep/device/ll_ep_adapter.cu` [nccl_ep/device/ll_ep_adapter.cu:92-149](). It performs the following orchestration tasks:
1. Validates that CFT zero-copy requests are paired with an LSA dispatch kernel and that peer IDs are correctly bound [nccl_ep/device/ll_ep_adapter.cu:97-101]().
2. Verifies that top-$k$ routing constraints fall within `[1, MAX_NUM_TOPK]` [nccl_ep/device/ll_ep_adapter.cu:103-106]().
3. Computes warp group and SM allocations based on the active expert and device SM counts [nccl_ep/device/ll_ep_adapter.cu:107-135]().
4. Constructs `dispatch_kernel_args_t` parameters (input/output pointers, scale buffers, rank masks, error flags) and invokes the JIT compiler launcher [nccl_ep/device/ll_ep_adapter.cu:137-149]().

For CFT-backed operations, shared memory budgeting is dynamically evaluated via `cft_dispatch_smem_bytes` [nccl_ep/device/ll_ep_adapter.cu:46-79](), which accounts for multi-slot stage sizing, metadata headers, destination scratch regions, and LSA-CFT list headers. Small payloads also evaluate adaptive put forms via `cft_counted_payload` [nccl_ep/device/ll_ep_adapter.cu:34-44]().

```mermaid
graph TD
    subgraph HostAdapterSpace
        A["call_dispatch"] --> B["cft_dispatch_smem_bytes"]
        A --> C["ll_cft_zero_copy_supported"]
        A --> D["Geometry Resolution"]
        D --> E["dispatch_kernel_args_t"]
        E --> F["launch_ll_dispatch"]
    end
    subgraph JITRuntimeSpace
        F --> G["ll_dispatch_jit_source"]
        G --> H["Compiled LL Kernel"]
    end
```
*Diagram 1: Control flow from `call_dispatch` host adapter to JIT compilation and kernel launch.*

**Sources:** `nccl_ep/device/ll_ep_adapter.cu` [nccl_ep/device/ll_ep_adapter.cu:25-149](), `nccl_ep/device/ll_ep_adapter.cuh` [nccl_ep/device/ll_ep_adapter.cuh:23-83]()

---

## 2. SM and Warp Geometry Resolution

Low-latency kernels rely on structured threadblock and warp geometry to overlap compute, communication, and quantization. The host adapter determines the execution grid dimensions using expert counts, maximum dynamic shared memory limits, and target hidden dimensions.

- **Warp Groups & Warps per Group**: The number of warp groups is calculated as `ceil_div(params.numExperts, params.numDeviceSms)` [nccl_ep/device/ll_ep_adapter.cu:107](). Each group's warp allocation is bounded by `combine_smem::kWarpSize / numWarpGroups` [nccl_ep/device/ll_ep_adapter.cu:108]().
- **Shared Quantization Staging**: When shared quantization (`DS_FP8E3M4`) is active under rank-major layouts, `ll_dispatch_stage_quant` checks whether the hidden dimension fits within shared memory limits (`kLlDsFp8SharedHiddenLimit = 16384`, bounded to 48 KiB) [nccl_ep/device/ll_ep_adapter.cuh:53-62]() and scales forwarding warps accordingly (`kLlDsFp8CompactWarps = 16`) [nccl_ep/device/ll_ep_adapter.cu:109-121]().
- **Control Warps**: The total warp count must satisfy `params.numTopk + kLlDispatchControlWarps <= numWarps`, ensuring sufficient control and forwarding warps exist to process all top-$k$ slots [nccl_ep/device/ll_ep_adapter.cu:131-135]().

**Sources:** `nccl_ep/device/ll_ep_adapter.cu` [nccl_ep/device/ll_ep_adapter.cu:92-149](), `nccl_ep/device/ll_ep_adapter.cuh` [nccl_ep/device/ll_ep_adapter.cuh:49-76]()

---

## 3. Kernel Eligibility and Recipe Selection

Runtime selection of low-latency algorithms is mediated by enums and selector functions defined in `ll_ep_adapter.cuh` and specialized JIT headers.

### Dispatch Modes and Combine Kernel Enums
- `NcclEpDispatchLsaMode`: Configures LSA dispatch behavior via `NCCL_EP_DISPATCH_LSA` (`kSimt`, `kTma`, or `kUniversal`) [nccl_ep/device/ll_ep_adapter.cuh:23-31]().
- `LlCombineKernel`: Resolves combine operations to specific execution paths (`kNone`, `kDefault`, `k2SidedRmLsa`, `k1SidedRmLsa`, `kAutoRmLsa`, `kInvalid`) [nccl_ep/device/ll_ep_adapter.cuh:33-47]().

### Algorithm Selection Logic
Kernel eligibility is determined by checking structural constraints such as layout types, quantization recipes, hidden dimension tile alignments, and NVLink-only flags. For instance:
- `ll_dispatch_select_algo` evaluates whether an operation qualifies for optimized TMA or SIMT LSA paths versus falling back to `LlDispatchAlgo::kDefault` [nccl_ep/tests/test_ll_kernel_selection.cu:29-37]().
- Partial input warp tiles or mismatched tensor element alignments automatically fall back to universal/default paths [nccl_ep/tests/test_ll_kernel_selection.cu:14-38]().
- `ll_combine_select_kernel` and `ll_combine_lsa_eligible` verify that receive buffers satisfy full tile requirements before enabling optimized LSA combine kernels [nccl_ep/tests/test_ll_kernel_selection.cu:102-137]().

```mermaid
graph TD
    subgraph SelectionLogic
        X["LL Request"] --> Y{"ll_dispatch_select_algo"}
        Y -->| "NVLink + Rank-Major + Full Tile" | Z1["kTma / kSimt LSA Kernel"]
        Y -->| "Partial Tile / Non-NVLink / Universal" | Z2["kDefault General Kernel"]
    end
```
*Diagram 2: Algorithm selection flow for low-latency dispatch operations.*

**Sources:** `nccl_ep/device/ll_ep_adapter.cuh` [nccl_ep/device/ll_ep_adapter.cuh:23-48](), `nccl_ep/tests/test_ll_kernel_selection.cu` [nccl_ep/tests/test_ll_kernel_selection.cu:14-139]()

---

## 4. CFT Device Path and Zero-Copy

The Compressed Fabric Transport (CFT) path provides accelerated peer-to-peer data movement for rank-major dispatches. 

- **Pair Transport Predicate**: `cftPairUsesCft` determines whether a given source and destination rank pair utilizes CFT fabrics (active when CFT is enabled and `srcRank != dstRank`) [nccl_ep/device/ll_ep_cft.cuh:70-74](). Self-sends always fall back to local stores because fabric loopback puts are unsupported [nccl_ep/device/ll_ep_cft.cuh:72]().
- **Tile Geometry**: `CftTileGeometry` defines ring buffering (`kRingDepth = 2`), header alignment (`kTileHdrBytes` aligned to 128 bytes), and payload offsets [nccl_ep/device/ll_ep_cft.cuh:80-100]().
- **Error Handling & Fault Tolerance**: `cftReportSendFailure` and `cftReportRecvFailure` monitor fabric completion and receive polling timeouts. Upon expiry, they atomically update the `asyncErrorFlag` in pinned host memory and trigger a device trap to safeguard against uncancelled asynchronous fabric writes [nccl_ep/device/ll_ep_cft.cuh:43-62]().
- **Zero-Copy Support**: `ll_cft_zero_copy_supported` checks compatibility with peer LSA windows and recipe constraints [nccl_ep/device/ll_ep_adapter.cu:25-30](), allowing direct remote pointer resolution via `resolveLsaRecvPointer` [nccl_ep/device/ll/ll_lsa_primitives.cuh:40-51]() and `ncclGetP2pPtr` [nccl_ep/device/ll/ll_lsa_primitives.cuh:53-80]().

**Sources:** `nccl_ep/device/ll_ep_adapter.cu` [nccl_ep/device/ll_ep_adapter.cu:25-30](), `nccl_ep/device/ll_ep_cft.cuh` [nccl_ep/device/ll_ep_cft.cuh:43-140](), `nccl_ep/device/ll/ll_lsa_primitives.cuh` [nccl_ep/device/ll/ll_lsa_primitives.cuh:40-80]()

---

# Page: JIT Compilation Subsystem

# JIT Compilation Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/jit/ht_lsa_sync_jit.cuh](nccl_ep/device/jit/ht_lsa_sync_jit.cuh)
- [nccl_ep/device/jit/jit_cache.cc](nccl_ep/device/jit/jit_cache.cc)
- [nccl_ep/device/jit/jit_cache.hpp](nccl_ep/device/jit/jit_cache.hpp)
- [nccl_ep/device/jit/jit_compiler.hpp](nccl_ep/device/jit/jit_compiler.hpp)
- [nccl_ep/device/jit/jit_runtime.cc](nccl_ep/device/jit/jit_runtime.cc)
- [nccl_ep/device/jit/jit_runtime.hpp](nccl_ep/device/jit/jit_runtime.hpp)
- [nccl_ep/device/jit/jit_source_literals.hpp](nccl_ep/device/jit/jit_source_literals.hpp)
- [nccl_ep/device/jit/jit_utils.cc](nccl_ep/device/jit/jit_utils.cc)
- [nccl_ep/device/jit/jit_utils.hpp](nccl_ep/device/jit/jit_utils.hpp)
- [nccl_ep/device/jit/ll_clean_jit.cuh](nccl_ep/device/jit/ll_clean_jit.cuh)
- [nccl_ep/device/jit/ll_combine_jit.cuh](nccl_ep/device/jit/ll_combine_jit.cuh)
- [nccl_ep/device/jit/nvcc_compiler.cc](nccl_ep/device/jit/nvcc_compiler.cc)

</details>



## Purpose and Scope
The Just-In-Time (JIT) compilation subsystem in `nccl_ep` provides runtime kernel specialization for Mixture of Experts (MoE) dispatch and combine operations. Because MoE workloads depend heavily on runtime parameters such as top-$k$ count, hidden dimensions, memory layouts (`EXPERT_MAJOR`, `RANK_MAJOR`, `FLAT`), data types, and quantization recipes (`NONE`, `NVFP4`, `MXFP8`), static compilation cannot cover every optimal parameter combination without excessive binary size or scheduling overhead. The JIT subsystem dynamically builds, compiles via `nvcc`, caches, and loads highly specialized CUDA kernels on demand.

Sources: `[nccl_ep/device/jit/jit_runtime.hpp:30-57]()`, `[nccl_ep/device/jit/jit_runtime.cc:1-12]()`

---

## 1. JIT Architecture and Data Flow
The subsystem revolves around the `JitKernelVariant` structure, which defines the metadata, source text, entry function name, and execution configurations (`num_blocks`, `block_dim`, `dynamic_smem_bytes`, `nucs`, `cooperative`) needed to invoke a specialized kernel. 

When a per-op launcher executes, it first attempts a fast in-process lookup using a runtime cache key (`runtime_key`). If missed, it compiles the generated source via the `NvccCompiler` driver, loads the resulting cubin into a CUDA module using driver APIs, and caches the resulting `CUfunction`.

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["Host Dispatch/Combine Call"] --> B["Build JitKernelVariant Struct" --> C["launch_jit_kernel_cached"]]
        C -->|Cache Hit| D["Execute CUfunction"]
        C -->|Cache Miss| E["Generate Source Literals" --> F["NvccCompiler::compile_to_cubin"]]
        F --> G["JitCache On-Disk Storage"]
        G --> H["cuModuleLoadData / cuModuleGetFunction"]
        H --> D
    end
```
*Diagram 1: Data flow and execution path from host requests to specialized kernel dispatch, bridging host control structures to driver-level execution entities.*

Sources: `[nccl_ep/device/jit/jit_runtime.hpp:30-57]`, `[nccl_ep/device/jit/jit_runtime.cc:87-105]()`

---

## 2. The `nvcc` Compiler Driver and Compilation Process
Compilation is handled by implementations of the `JitCompiler` interface, primarily `NvccCompiler`. 

### Compiler Discovery and Options
The compiler driver locates the `nvcc` executable by inspecting environment variables (`NCCL_EP_JIT_NVCC`, `NVCC`, `CUDA_HOME`, `CUDA_PATH`) before falling back to the system path. It constructs compilation options enforcing C++17 standards, extended lambdas, relaxed constexpr, and target architectures (either explicit `-arch` flags or derived from device capabilities).

```cpp
// Example configuration structures for JIT compilation
struct JitCompileConfig {
    int sm = 0;
    std::string target_arch;
    std::filesystem::path source_dir;
    std::filesystem::path build_include_dir;
    std::filesystem::path cuda_include_dir;
};
```

### Process Execution
Compilation is performed by forking a child process, setting up pipes for stdout/stderr capturing, and executing `nvcc` via `execvp`. Output streams and exit codes are verified to ensure successful cubin generation.

Sources: `[nccl_ep/device/jit/jit_compiler.hpp:16-45]()`, `[nccl_ep/device/jit/nvcc_compiler.cc:30-162]()`

---

## 3. Source Literals and Kernel Specialization
To embed runtime parameters into C++ template instantiations, `jit_source_literals.hpp` provides conversion helpers that map host-side enums and flags into valid C++ source literals and cache-key name tags.

| Host Enum / Parameter | Conversion Helper Function | Emitted Source Literal / Tag |
| :--- | :--- | :--- |
| `bool` | `bool_literal()` | `"true"` / `"false"` |
| `ncclDataType_t` | `token_dtype_literal()` | `"ncclBfloat16"`, `"ncclFloat32"`, etc. |
| `ncclDataType_t` | `token_dtype_name_tag()` | `"_tbf16"`, `"_tfp32"`, `"_te4m3"`, etc. |
| `ncclEpLayout_t` | `layout_literal()` | `"NCCL_EP_LAYOUT_RANK_MAJOR"`, etc. |
| `ncclEpLayout_t` | `layout_name_tag()` | `"_rm"`, `"_em"`, `"_fl"` |
| `ncclEpCombQuant_t` | `combine_recipe_literal()` | `"NCCL_EP_COMB_QUANT_NONE"`, `"NCCL_EP_COMB_QUANT_NVFP4"`, etc. |
| `ncclEpDispQuant_t` | `dispatch_recipe_literal()` | `"NCCL_EP_DISP_QUANT_FWD"`, `"NCCL_EP_DISP_QUANT_NONE"` |

```mermaid
graph TD
    subgraph "Literal Generation Flow"
        HParam["Host Runtime Parameters (ncclEpLayout_t, ncclDataType_t, etc.)"] --> SL["jit_source_literals.hpp Helpers"]
        SL --> TL["C++ Source Template Arguments (layout_literal, token_dtype_literal)"]
        SL --> NT["Cache-Key Variant Name Tags (layout_name_tag, token_dtype_name_tag)"]
        TL --> SrcGen["Generated Kernel Source String"]
        NT --> CacheKey["InMemory / Disk Cache Key"]
    end
```
*Diagram 2: Translation of host-side enums and configuration parameters into source-level template arguments and cache suffixes.*

Sources: `[nccl_ep/device/jit/jit_source_literals.hpp:26-150]()`

---

## 4. Caching Mechanism and Fast Paths
To avoid the substantial latency overhead of invoking `nvcc` on every collective operation, the subsystem maintains a multi-tier caching architecture:

1. **Thread-Local and Fast In-Memory Cache**: `launch_jit_kernel_cached()` checks a shared concurrent map (`g_fast_cache`) and a per-thread cache (`g_thread_cache`) keyed by `FastCacheKey` (`identity`, `runtime_key`, `context`, `device`). Warm-path launches bypass file I/O and fingerprint generation entirely.
2. **On-Disk Cache and File Locking**: Persistent storage uses `JitCache` rooted at `NCCL_EP_JIT_CACHE_DIR` (defaulting to `/tmp/nccl_ep/jit`). Concurrent compilation across multiple processes or ranks is synchronized using `ScopedFileLock` with exclusive file locking (`flock`).

Sources: `[nccl_ep/device/jit/jit_runtime.cc:82-135]()`, `[nccl_ep/device/jit/jit_cache.hpp:17-32]()`, `[nccl_ep/device/jit/jit_utils.hpp:29-40]()`

---

## 5. Per-Op JIT Launchers
Several subsystems instantiate specific JIT launchers to manage specialized kernels:

### LL Combine JIT (`ll_combine_jit.cuh`)
Handles runtime kernel selection (`ll_combine_select_kernel`) and eligibility checks (`ll_combine_lsa_eligible`) for Low-Latency combine variants (`kDefault`, `k2SidedRmLsa`, `k1SidedRmLsa`, `kAutoRmLsa`). It injects unroll factors, top-$k$ limits, and recipe macros into source generation.

### LL Clean JIT (`ll_clean_jit.cuh`)
Compiles and launches low-latency buffer clearing kernels via `launch_ll_clean_low_latency_buffer()`, configuring 256 threads (`kLlCleanNumThreads`) and cooperative grid parameters.

### HT LSA Sync JIT (`ht_lsa_sync_jit.cuh`)
Manages synchronization kernels for High-Throughput Load/Store Architecture (LSA) pipelines, compiling head and tail gate synchronization functions (`launch_lsa_head_sync` and `launch_lsa_tail_sync`).

Sources: `[nccl_ep/device/jit/ll_combine_jit.cuh:58-129]()`, `[nccl_ep/device/jit/ll_clean_jit.cuh:25-82]()`, `[nccl_ep/device/jit/ht_lsa_sync_jit.cuh:25-88]()`

---

# Page: Quantization Recipes

# Quantization Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/device/ll/ll_gin.cuh](nccl_ep/device/ll/ll_gin.cuh)
- [nccl_ep/device/ll/ll_logfmt.cuh](nccl_ep/device/ll/ll_logfmt.cuh)
- [nccl_ep/quantization_recipe.hpp](nccl_ep/quantization_recipe.hpp)
- [nccl_ep/tests/test_mxfp8_combine.cu](nccl_ep/tests/test_mxfp8_combine.cu)
- [nccl_ep/tests/test_mxfp8_combine_conversion.cu](nccl_ep/tests/test_mxfp8_combine_conversion.cu)

</details>



## Purpose and Scope
This document covers the quantization subsystem within `nccl_ep`, detailing dispatch and combine quantization modes (`NONE`, `FWD`, `DS_FP8E3M4`, `NVFP4`, and `MXFP8`), host-side recipe resolution mechanisms, device-side numeric conversion and compression paths (such as LogFMT-10 and block-scaled formats like E4M3/E8M0), and the validation/testing suites used to ensure numerical accuracy.

Sources: `nccl_ep/quantization_recipe.hpp:1-122`, `nccl_ep/tests/test_mxfp8_combine.cu:1-32`

---

## 1. Host Recipe Resolution & Kernel Specification

Host-side recipe resolution maps abstract quantization configurations (`ncclEpDispQuant_t`) and tensor data types onto concrete wire specifications, payload sizes, and compiler/cache tags. The primary entry point for this resolution process is `resolveDispatchKernelSpec` defined in `nccl_ep/quantization_recipe.hpp`.

```mermaid
graph TD
    A["User Request: ncclEpDispQuant_t recipe, ncclDataType_t token_dtype, scale_dtype"] --> B["resolveDispatchKernelSpec() [nccl_ep/quantization_recipe.hpp:32-119]"]
    B --> C{Recipe Switch}
    C -->|NCCL_EP_DISP_QUANT_NONE| D["resolve_byte_copy_payload() [nccl_ep/quantization_recipe.hpp:45-80]"]
    C -->|NCCL_EP_DISP_QUANT_FWD| E["Resolve Scale DType [nccl_ep/quantization_recipe.hpp:90-101] & Payload"]
    C -->|NCCL_EP_DISP_QUANT_DS_FP8E3M4| F["Hardwire to ncclFloat8e4m3 / fp32 [nccl_ep/quantization_recipe.hpp:103-113]"]
    D --> G["DispatchKernelSpec Populated"]
    E --> G
    F --> G
```
*Figure 1: Natural Language to Code Space mapping for host recipe resolution via `resolveDispatchKernelSpec`.*

The `DispatchKernelSpec` structure captures literals and byte layouts required for JIT compilation and kernel launch configuration:

```cpp
struct DispatchKernelSpec {
    ncclDataType_t wire_token_dtype;
    unsigned int payload_bytes;
    const char* wire_dtype_literal;
    const char* payload_type_literal;
    const char* payload_cache_tag;
    const char* scale_type_literal;
    const char* scale_cache_tag;
    const char* recipe_source_literal;
    const char* recipe_cache_tag;
};
```
*(See `nccl_ep/quantization_recipe.hpp:20-30`)*

Sources: `nccl_ep/quantization_recipe.hpp:1-122`

---

## 2. Dispatch and Combine Quantization Modes

The library supports multiple dispatch and combine quantization schemes to optimize throughput over NVLink and RDMA rails without sacrificing convergence quality in Mixture-of-Experts (MoE) workloads.

| Recipe Enum | Scope | Description | Payload Type / Scale Type |
| :--- | :--- | :--- | :--- |
| `NCCL_EP_DISP_QUANT_NONE` | Dispatch | Standard unquantized byte copy. | `ncclFloat16`, `ncclBfloat16`, `ncclFloat32` / `none` [nccl_ep/quantization_recipe.hpp:83-86] |
| `NCCL_EP_DISP_QUANT_FWD` | Dispatch | Forward quantization passing scale multipliers. | FP8/BF16/FP32 token, configurable scale dtypes [nccl_ep/quantization_recipe.hpp:87-102] |
| `NCCL_EP_DISP_QUANT_DS_FP8E3M4` | Dispatch | DeepSpeed FP8 E4M3 quantization scheme. | `ncclFloat8e4m3` / `float` (FP32 scales) [nccl_ep/quantization_recipe.hpp:103-113] |
| `NCCL_EP_COMB_QUANT_MXFP8` | Combine | Microscaling Formats (MXFP8) block quantization. | FP8 E4M3 payload, E8M0 block scale [nccl_ep/tests/test_mxfp8_combine.cu:22-27] |

### Combine Traits and Block Alignment
For microscaling formats like MXFP8, the wire representation imposes strict alignment and block-sizing constraints defined via `combine_recipe_traits`:
* **Wire Elements**: 1 byte per element (`ncclFloat8e4m3`) [nccl_ep/tests/test_mxfp8_combine.cu:22-23].
* **Scale Block**: 32 elements per scale block, using an E8M0 exponent format (`kScaleBlock = 32`) [nccl_ep/tests/test_mxfp8_combine.cu:24-25].
* **Alignment**: Hidden dimensions must align with the block structure (`NCCL_EP_MXFP8_HIDDEN_ALIGN = 16 * NCCL_EP_MXFP8_SCALE_BLOCK`) [nccl_ep/tests/test_mxfp8_combine.cu:26-27].

Sources: `nccl_ep/quantization_recipe.hpp:82-113`, `nccl_ep/tests/test_mxfp8_combine.cu:22-31`

---

## 3. Device Conversion Paths and Numeric Formats

Device-side conversion routines handle compression, scaling, and bit-level packing. A primary example is the LogFMT-10 compression pipeline, which encodes `nv_bfloat16` values into a compact log-domain representation.

```mermaid
graph TD
    A["Raw Buffer Load [nccl_ep/device/ll/ll_logfmt.cuh:28-29]"] --> B["Compute Local Signs & Amax/Amin [nccl_ep/device/ll/ll_logfmt.cuh:38-46]"]
    B --> C["Warp-Level Reduction: warp_reduce_max / min [nccl_ep/device/ll/ll_logfmt.cuh:52-53]"]
    C --> D["Logarithmic Transform: log2f_approx [nccl_ep/device/ll/ll_logfmt.cuh:60-61]"]
    D --> E{Enable Cast? [nccl_ep/device/ll/ll_logfmt.cuh:62]}
    E -->|Yes| F["Quantize & Pack 256-bit to 160-bit [nccl_ep/device/ll/ll_logfmt.cuh:75-92]"]
    E -->|No| G["Fallback Uncompressed Payload [nccl_ep/device/ll/ll_logfmt.cuh:101-103]"]
    F --> H["TMA Store Fence & Publish [nccl_ep/device/ll/ll_logfmt.cuh:98-99]"]
    G --> H
```
*Figure 2: Natural Language to Code Space mapping for LogFMT-10 encoding logic inside `logfmtEncode`.*

### Key Device Primitives for Compression
* `logfmtEncode`: Compresses unrolls of `int4` data, extracting signs, computing block amax/amin, and packing values into 10-bit log-quantized integers (`nccl_ep/device/ll/ll_logfmt.cuh:16-104`).
* `logfmtCheckAmaxmin`: Validates and analyzes dynamic range bounds across warp lanes to determine safe casting eligibility (`nccl_ep/device/ll/ll_logfmt.cuh:106-141`).
* `logfmtDecodeAccumulate`: Reverses the logarithmic transformation and accumulates weighted contributions during combine phases (`nccl_ep/device/ll/ll_logfmt.cuh:146-148`).

Sources: `nccl_ep/device/ll/ll_logfmt.cuh:1-148`

---

## 4. Validation Tests and Numerical Verification

Numerical correctness of quantization recipes is verified through dedicated test suites (`test_mxfp8_combine.cu` and `test_mxfp8_combine_conversion.cu`). 

```mermaid
graph TD
    A["Test Initialization: make_mxfp8_ht_group [nccl_ep/tests/test_mxfp8_combine.cu:36-51]"] --> B["Fill BF16 Expert Rows: fill_bf16_expert_rows [nccl_ep/tests/test_mxfp8_combine.cu:62-66]"]
    B --> C["Forward Dispatch / Combine Execution [nccl_ep/tests/test_mxfp8_combine.cu:71-133]"]
    C --> D["Host Model Reference Check [nccl_ep/tests/test_mxfp8_combine_conversion.cu:77-141]"]
    D --> E["Bit-Exact & Tolerance Validation [nccl_ep/tests/test_mxfp8_combine.cu:136-138]"]
```
*Figure 3: MXFP8 combine and conversion test execution flow.*

### Verification Methodology
1. **Independent Host Models**: Test suites maintain a separate host-side implementation of E4M3 rounding (`host_e4m3_round`) and E8M0 exponent derivation (`host_e8m0_from_amax`) to avoid shared implementation bugs with device kernels (`nccl_ep/tests/test_mxfp8_combine_conversion.cu:97-141`).
2. **Same-Rank vs. Cross-Rank Accumulation**: Validates that contributions sharing a rank are summed in FP32 before being quantized once (`Q(a + b)`), whereas cross-rank contributions are quantized separately and summed post-dequantization (`Q(a) + Q(b)`).

Sources: `nccl_ep/tests/test_mxfp8_combine.cu:1-138`, `nccl_ep/tests/test_mxfp8_combine_conversion.cu:1-153`

---

# Page: EP Testing and Benchmarking

# EP Testing and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/ep_test.cu](nccl_ep/ep_test.cu)
- [nccl_ep/ep_test.py](nccl_ep/ep_test.py)
- [nccl_ep/include/ep_enums.h](nccl_ep/include/ep_enums.h)
- [nccl_ep/tests/Makefile](nccl_ep/tests/Makefile)
- [nccl_ep/tests/run_tests.sh](nccl_ep/tests/run_tests.sh)
- [nccl_ep/tests/test_ht_chunk_config.cu](nccl_ep/tests/test_ht_chunk_config.cu)
- [nccl_ep/tests/test_zero_copy.cu](nccl_ep/tests/test_zero_copy.cu)

</details>



The EP testing and benchmarking infrastructure provides a comprehensive validation surface for the `nccl_ep` (Expert Parallelism) library. It includes automated multi-rank orchestration scripts, GoogleTest-based unit test suites covering edge cases and configuration policies, and standalone driver/benchmark binaries (`ep_test`, `ep_bench`) used to verify correctness, throughput, and latency across both Low-Latency (LL) and High-Throughput (HT) paths.

```mermaid
graph TD
    subgraph "Orchestration & Harness"
        RS["run_tests.sh"] -->|Spawns Rank Processes| TB["GoogleTest Binaries"]
        TB -->|Shared UID Bootstrap| TC["test_common.h"]
        MK["Makefile"] -->|Compiles via nvcc| TB
    end
    subgraph "Drivers & Benchmarks"
        PY["ep_test.py"] -->|Python Binding API| EP["nccl.ep"]
        CU["ep_test.cu"] -->|C++ API| LIB["libnccl_ep.so"]
        BENCH["ep_bench.cu"] -->|Performance Analysis| LIB
    end
    TB -.->|Validates| LIB
```
Sources: `nccl_ep/tests/run_tests.sh:1-177`, `nccl_ep/tests/Makefile:1-131`, `nccl_ep/ep_test.py:1-40`, `nccl_ep/ep_test.cu:1-196`.

---

## Test Suites and Harness

The unit testing framework resides primarily in `nccl_ep/tests/`, orchestrated by `run_tests.sh` and built using a dedicated `Makefile`. The test harness uses a shared-file UID bootstrap mechanism defined in `test_common.h` to coordinate multiple independent rank processes without requiring an external MPI runtime for standard unit tests. 

The test suite covers critical correctness dimensions such as chunk configuration boundary conditions, overflow drop behaviors, object lifecycle management, zero-copy memory registrations, and public struct ABI stability.

For details on test directory layouts, shared helpers, rank spawning, build targets, and coverage specifics, see [Test Suites and Harness](#2.6.1).

Sources: `nccl_ep/tests/run_tests.sh:1-177`, `nccl_ep/tests/Makefile:1-131`, `nccl_ep/tests/test_zero_copy.cu:1-165`, `nccl_ep/tests/test_ht_chunk_config.cu:1-156`.

---

## `ep_test` and `ep_bench` Drivers

In addition to GoogleTest unit suites, the repository supplies functional drivers and benchmarking tools to stress-test the library under realistic workloads. `ep_test.cu` (along with its Pythonic counterpart `ep_test.py`) implements end-to-end dispatch and combine validation supporting various layout modes (`em`, `rm`, `fl`), quantization smoke tests, and active-mask APIs. 

Meanwhile, `ep_bench.cu` provides a high-performance benchmarking harness designed to measure kernel execution time, effective bandwidth, receive-budget calculations, and CUDA graph capture compatibility.

For details on CLI flags, receive-budget arithmetic, random traffic patterns, and benchmark execution modes, see [ep_test and ep_bench Drivers](#2.6.2).

Sources: `nccl_ep/ep_test.py:1-40`, `nccl_ep/ep_test.cu:1-196`, `nccl_ep/tests/Makefile:39-64`.

---

# Page: Test Suites and Harness

# Test Suites and Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/docs/release/RELEASE_NOTES_v0.2.md](nccl_ep/docs/release/RELEASE_NOTES_v0.2.md)
- [nccl_ep/ep_bench_recv_budget.hpp](nccl_ep/ep_bench_recv_budget.hpp)
- [nccl_ep/nccl_ep_test_internal.h](nccl_ep/nccl_ep_test_internal.h)
- [nccl_ep/tests/Makefile](nccl_ep/tests/Makefile)
- [nccl_ep/tests/run_tests.sh](nccl_ep/tests/run_tests.sh)
- [nccl_ep/tests/test_common.h](nccl_ep/tests/test_common.h)
- [nccl_ep/tests/test_ep_bench_recv_budget.cpp](nccl_ep/tests/test_ep_bench_recv_budget.cpp)
- [nccl_ep/tests/test_ht_bwd.cu](nccl_ep/tests/test_ht_bwd.cu)
- [nccl_ep/tests/test_ht_chunk_config.cu](nccl_ep/tests/test_ht_chunk_config.cu)
- [nccl_ep/tests/test_ht_compact_prob.cu](nccl_ep/tests/test_ht_compact_prob.cu)
- [nccl_ep/tests/test_ht_overflow_drop.cu](nccl_ep/tests/test_ht_overflow_drop.cu)
- [nccl_ep/tests/test_ht_stale_routing_map.cu](nccl_ep/tests/test_ht_stale_routing_map.cu)
- [nccl_ep/tests/test_lifecycle.cu](nccl_ep/tests/test_lifecycle.cu)
- [nccl_ep/tests/test_output_layout.cu](nccl_ep/tests/test_output_layout.cu)
- [nccl_ep/tests/test_public_struct_abi.cu](nccl_ep/tests/test_public_struct_abi.cu)
- [nccl_ep/tests/test_tensor_create.cu](nccl_ep/tests/test_tensor_create.cu)

</details>



## Purpose and Scope

This section details the validation infrastructure and test suites for the `nccl_ep` expert parallelism library. It covers the `tests/` directory layout, the Makefile build rules, the orchestrating shell script `run_tests.sh`, shared test helpers in `test_common.h`, and specific test implementations verifying chunk configuration policies, overflow drop semantics, handle lifecycles, zero-copy guarantees, and public structure ABI compatibility.

Sources: `nccl_ep/tests/run_tests.sh:1-17`, `nccl_ep/tests/Makefile:1-10`

---

## 1. Test Directory Layout and Makefile Targets

The test suite resides in the `nccl_ep/tests/` directory and is built using a dedicated `Makefile` that integrates with GoogleTest (`third_party/googletest`) and the compiled `libnccl_ep` library [nccl_ep/tests/Makefile:1-21]().

The Makefile defines compilation flags (`NVCUFLAGS`), link flags (`NVLDFLAGS`), and a comprehensive registry of test binaries assigned to `TEST_BINARIES` [nccl_ep/tests/Makefile:26-64]. Host-only tests (such as `test_ep_bench_recv_budget` and `test_ht_chunk_config`) compile with standard host compilers without requiring CUDA runtime initialization or active GPUs [nccl_ep/tests/Makefile:39-44, 69-88]. GPU-bound integration tests link against `libnccl_ep.so` and `googletest` static libraries (`gtest.a`, `gtest_main.a`) [nccl_ep/tests/Makefile:18-20, 125-127].

```
graph TD
    subgraph "Makefile Targets"
        A[all] --> B[test_ht_chunk_config]
        A --> C[test_lifecycle]
        A --> D[test_public_struct_abi]
        A --> E[test_ht_overflow_drop]
        A --> F[test_zero_copy]
        A --> G[test_ep_bench_recv_budget]
    end
    subgraph "Source Files"
        B --> H[test_ht_chunk_config.cu]
        C --> I[test_lifecycle.cu]
        D --> J[test_public_struct_abi.cu]
        E --> K[test_ht_overflow_drop.cu]
    end
    subgraph "Libraries"
        C --> L[libnccl_ep.so]
        D --> L
        E --> L
        B --> M[googletest]
        C --> M
    end
```
Sources: `nccl_ep/tests/Makefile:1-131`

---

## 2. Harness Orchestration and UID Bootstrap (`run_tests.sh`)

Multi-GPU test execution is orchestrated by `run_tests.sh`, which spawns individual rank processes in the background without requiring an external MPI runtime [nccl_ep/tests/run_tests.sh:1-11].

```
graph TD
    subgraph "Process Spawning"
        R0["Rank 0 Process<br>test_bin --rank=0 --uid-file=UID"] -->|Writes UID| U["Shared UID File<br>te_ep_uid_*"]
        R1["Rank 1 Process<br>test_bin --rank=1 --uid-file=UID"] -->|Polls UID| U
        R2["Rank 2 Process<br>test_bin --rank=2 --uid-file=UID"] -->|Polls UID| U
        R3["Rank 3 Process<br>test_bin --rank=3 --uid-file=UID"] -->|Polls UID| U
    end
    subgraph "Device Binding"
        R0 --> D0["cudaSetDevice(0)"]
        R1 --> D1["cudaSetDevice(1)"]
        R2 --> D2["cudaSetDevice(2)"]
        R3 --> D3["cudaSetDevice(3)"]
    end
```

The orchestration workflow proceeds as follows:
1. **Host-Only Checks**: Runs `test_ep_bench_recv_budget`, `test_ht_chunk_config`, and driver API validation (`test_cft_driver_api`) [nccl_ep/tests/run_tests.sh:32-62].
2. **Rank Spawning**: Determines GPU count via `nvidia-smi` or command-line arguments, then launches $N$ background processes of the target test binary [nccl_ep/tests/run_tests.sh:64, 116-124].
3. **UID Bootstrap**: Rank 0 generates a NCCL unique ID via `ncclGetUniqueId` and writes it to a temporary file (`UID_FILE`); all other ranks poll the file until the UID becomes available [nccl_ep/tests/run_tests.sh:5-7, nccl_ep/tests/test_common.h:164-180].
4. **Device Assignment**: Each test binary initializes its local rank and binds to a GPU using `cudaSetDevice(rank % device_count)` [nccl_ep/tests/run_tests.sh:4-7].
5. **Log Collection**: Stderr and stdout for each rank are redirected to individual log files (`rank_${i}.log`), inspected upon failure, and cleaned up on exit [nccl_ep/tests/run_tests.sh:100-144].

Sources: `nccl_ep/tests/run_tests.sh:1-177`, `nccl_ep/tests/test_common.h:164-180`

---

## 3. Shared Test Infrastructure (`test_common.h`)

`test_common.h` supplies shared fixtures, environment wrappers, and tensor allocation helpers included across translation units [nccl_ep/tests/test_common.h:1-15].

* **Environment Scoping**: `ScopedEnvVar` saves and sets environment variables for test isolation [nccl_ep/tests/test_common.h:43-70], while `env_flag_active` parses truthy boolean values (`1`, `on`, `true`) case-insensitively [nccl_ep/tests/test_common.h:35-41].
* **Policy Helpers**: Inline functions such as `ht_pull_push_active()`, `ht_ag_scan_mode_active()`, and `ht_count_mode_active()` inspect active modes to adapt test assertions [nccl_ep/tests/test_common.h:73-114].
* **Tensor Allocation Helper**: `epTensorCreate` wraps `ncclEpTensorAlloc` and binds caller-allocated device memory to the tensor descriptor [nccl_ep/tests/test_common.h:116-125]:
  ```cpp
  template <typename... Dims>
  static inline ncclResult_t
  epTensorCreate(ncclEpTensor_t** t, unsigned int ndim, ncclDataType_t dtype, void* data, Dims... dims) {
      const size_t sizes[] = {static_cast<size_t>(dims)...};
      ncclResult_t r = ncclEpTensorAlloc(t, ndim, dtype, sizes, nullptr);
      if (r != ncclSuccess) return r;
      (*t)->data = data;
      return ncclSuccess;
  }
  ```

Sources: `nccl_ep/tests/test_common.h:1-180`

---

## 4. Core Test Suite Coverage

### Chunk Configuration Coverage (`test_ht_chunk_config.cu`)
This test suite validates host chunk sizing policies for high-throughput dispatch and combine paths [nccl_ep/tests/test_ht_chunk_config.cu:1-156]. It checks that:
* `nccl_ep_resolve_combine_chunk` preserves defaults and respects explicit overrides clamped to integer limits [nccl_ep/tests/test_ht_chunk_config.cu:12-50].
* `HtDispatchChunkPolicy` correctly evaluates dynamic chunk boundaries based on active SM counts and token volumes [nccl_ep/tests/test_ht_chunk_config.cu:88-136].

Sources: `nccl_ep/tests/test_ht_chunk_config.cu:1-156`

### Overflow Drop Semantics (`test_ht_overflow_drop.cu`)
Verifies receive-buffer overflow policies (`ncclEpGroupConfig_t::overflow_policy`) [nccl_ep/tests/test_ht_overflow_drop.cu:1-137]. When `NCCL_EP_OVERFLOW_DROP` is selected, incoming tokens exceeding `max_recv_tokens_per_rank` are dropped rather than triggering a device trap [nccl_ep/tests/test_ht_overflow_drop.cu:5-24]. The test ensures that:
* `ncclEpUpdateHandle` completes successfully without crashing [nccl_ep/tests/test_ht_overflow_drop.cu:95-99].
* `recv_total_counter` accurately records the true pre-drop incoming token count [nccl_ep/tests/test_ht_overflow_drop.cu:115-119].
* Internal receive counts are properly clamped to the configured budget [nccl_ep/tests/test_ht_overflow_drop.cu:121-127].

Sources: `nccl_ep/tests/test_ht_overflow_drop.cu:1-137`

### Lifecycle & Shared Memory Limits (`test_lifecycle.cu`)
Covers handle initialization (`ncclEpInitHandle`), update (`ncclEpUpdateHandle`), and multi-iteration buffer reuse [nccl_ep/tests/test_lifecycle.cu:1-24]. It also tests shared memory budgeting and partitioning constraints for low-latency and high-throughput adapter paths [nccl_ep/tests/test_lifecycle.cu:31-89].

Sources: `nccl_ep/tests/test_lifecycle.cu:1-149`

### Public Structure ABI Compatibility (`test_public_struct_abi.cu`)
Freezes struct offsets and sizes for the 64-bit NCCL EP ABI using compile-time `static_assert` checks [nccl_ep/tests/test_public_struct_abi.cu:1-20]. It validates layout stability across public data structures such as `ncclEpTensor_t`, `ncclEpGroupConfig_t`, `ncclEpLayoutInfo_t`, and `ncclEpDispatchInputs_t` [nccl_ep/tests/test_public_struct_abi.cu:20-135].

```
graph TD
    subgraph "ABI Validation"
        ABI[test_public_struct_abi.cu] -->|static_assert offsetof| T[ncclEpTensor_t size: 48]
        ABI -->|static_assert offsetof| G[ncclEpGroupConfig_t size: 136]
        ABI -->|static_assert offsetof| L[ncclEpLayoutInfo_t size: 48]
        ABI -->|static_assert offsetof| D[ncclEpDispatchInputs_t size: 32]
    end
```
Sources: `nccl_ep/tests/test_public_struct_abi.cu:1-139`

---

## 5. Summary of Test Binaries

| Binary Name | Target Component / Coverage | Execution Mode |
| :--- | :--- | :--- |
| `test_ht_chunk_config` | High-throughput chunk sizing and SM policy [nccl_ep/tests/Makefile:44] | Host-only (No GPU) [nccl_ep/tests/Makefile:83-88] |
| `test_ep_bench_recv_budget` | Benchmark capacity arithmetic [nccl_ep/tests/Makefile:39] | Host-only (No GPU) [nccl_ep/tests/Makefile:69-71] |
| `test_cft_driver_api` | Optional CUDA/driver API resolution [nccl_ep/tests/Makefile:40, 89-94] | Mocked / Host [nccl_ep/tests/Makefile:89-94] |
| `test_lifecycle` | Handle init/update, multi-iteration reuse [nccl_ep/tests/Makefile:52] | Multi-GPU (Rank-spawned) [nccl_ep/tests/run_tests.sh:148-176] |
| `test_output_layout` | Rank-major vs expert-major layouts [nccl_ep/tests/Makefile:59] | Multi-GPU (Rank-spawned) [nccl_ep/tests/run_tests.sh:148-176] |
| `test_ht_overflow_drop` | Overflow policy and token dropping [nccl_ep/tests/Makefile:50] | Multi-GPU (Rank-spawned) [nccl_ep/tests/run_tests.sh:148-176] |
| `test_public_struct_abi` | ABI compatibility and struct offsets [nccl_ep/tests/Makefile:60] | Multi-GPU (Rank-spawned) [nccl_ep/tests/run_tests.sh:148-176] |

Sources: `nccl_ep/tests/Makefile:38-64`, `nccl_ep/tests/run_tests.sh:32-176`

---

# Page: ep_test and ep_bench Drivers

# ep_test and ep_bench Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/docs/release/RELEASE_NOTES_v0.2.md](nccl_ep/docs/release/RELEASE_NOTES_v0.2.md)
- [nccl_ep/ep_bench.cu](nccl_ep/ep_bench.cu)
- [nccl_ep/ep_bench_recv_budget.hpp](nccl_ep/ep_bench_recv_budget.hpp)
- [nccl_ep/ep_test.cu](nccl_ep/ep_test.cu)
- [nccl_ep/ep_test.py](nccl_ep/ep_test.py)
- [nccl_ep/include/ep_enums.h](nccl_ep/include/ep_enums.h)
- [nccl_ep/include/nccl_ep.h](nccl_ep/include/nccl_ep.h)
- [nccl_ep/nccl_ep.cc](nccl_ep/nccl_ep.cc)
- [nccl_ep/nccl_ep_test_internal.h](nccl_ep/nccl_ep_test_internal.h)
- [nccl_ep/tests/test_ep_bench_recv_budget.cpp](nccl_ep/tests/test_ep_bench_recv_budget.cpp)
- [nccl_ep/tests/test_public_struct_abi.cu](nccl_ep/tests/test_public_struct_abi.cu)
- [nccl_ep/tests/test_zero_copy.cu](nccl_ep/tests/test_zero_copy.cu)

</details>



This page documents the architecture, CLI options, receive-budget calculations, and profiling instrumentation of the `nccl_ep` validation and benchmarking drivers: `ep_test.py`, `ep_test.cu`, and `ep_bench.cu`. These drivers provide test suites covering algorithm correctness, layout variations, quantization recipes, overflow policies, and performance measurements.

---

## 1. Overview of Test and Benchmark Drivers

The NCCL Expert Parallelism repository provides three principal driver executables to validate correctness and measure throughput across high-throughput (`HT`) and low-latency (`LL`) paths:
* `ep_test.cu`: C++ unit and integration driver coordinating rank spawning, tensor allocation, and round-trip verification across multiple MPI ranks [nccl_ep/ep_test.cu:7-196]().
* `ep_test.py`: Pythonic mirror of `ep_test.cu` implemented using `nccl.ep` bindings and `mpi4py` [nccl_ep/ep_test.py:6-40]().
* `ep_bench.cu`: High-performance benchmarking harness aligned with DeepEP methodologies [nccl_ep/ep_bench.cu:6-40](), featuring per-kernel CUPTI timing instrumentation [nccl_ep/ep_bench.cu:82-190]() and dynamic receive-budget resolution [nccl_ep/ep_bench_recv_budget.hpp:18-49]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PythonTestSuite"] -->|"InvokesPythonFacade"| B["nccl.ep"]
        C["CppIntegrationTest"] -->|"ExecutesBinary"| D["ep_test.cu"]
        E["BenchmarkHarness"] -->|"MeasuresThroughput"| F["ep_bench.cu"]
    end

    subgraph "CodeEntitySpace"
        B --> G["ep_test.py"]
        D --> H["epMakeTensor"]
        F --> I["KernelTimer"]
        F --> J["ep_bench_recv_budget"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
```

Sources: `nccl_ep/ep_test.py:6-40](), [nccl_ep/ep_test.cu:52-85](), [nccl_ep/ep_bench.cu:82-190](), [nccl_ep/ep_bench_recv_budget.hpp:18-49]()`

---

## 2. CLI Flags and Operational Modes

Both `ep_test.py` and `ep_bench.cu` accept a comprehensive set of command-line arguments to configure algorithms, layouts, flow directions, and special test modes.

| Flag / Option | Description | Supported Values |
| :--- | :--- | :--- |
| `-a` / `--algo` | Communication algorithm mode | `ll` (Low-Latency), `ht` (High-Throughput) [nccl_ep/ep_test.py:12]() |
| `-L` / `--layout` | Dispatch output layout | `em` (Expert-Major), `rm` (Rank-Major), `fl` (Flat) [nccl_ep/ep_test.py:13]() |
| `-s` / `--send-only` | Send-only / partial test mode | `none`, `dispatch`, `combine`, `both` [nccl_ep/ep_test.py:15]() |
| `-c` / `--cached` | Enable cached handle mode | HT only [nccl_ep/ep_test.py:16]() |
| `--backward` | Exercise backward dispatch/combine | Flag [nccl_ep/ep_test.py:17]() |
| `--update` | Refresh handle with changed routing | Flag [nccl_ep/ep_test.py:18]() |
| `--overflow-drop` | Exercise HT overflow DROP policy | Flag [nccl_ep/ep_test.py:19]() |
| `--ht-flow` | HT dispatch/combine flow transport | `auto`, `push-pull`, `pull-push` [nccl_ep/ep_test.py:20]() |
| `-r` / `--random` | Enable random routing mode | Flag [nccl_ep/ep_test.py:26]() |
| `-t` / `--tokens` | Number of tokens per rank | Integer (default: `50` or `128`) [nccl_ep/ep_test.py:27]() |
| `-d` / `--hidden` | Hidden dimension size | Integer (default: `7168`) [nccl_ep/ep_test.py:28]() |
| `-Q` / `--quant` | Quantization smoke test (scales-forward) | Flag [nccl_ep/ep_test.py:29-39]() |

Sources: `nccl_ep/ep_test.py:11-40]()`

---

## 3. Benchmark Harness (`ep_bench.cu`) and CUPTI Timing

The benchmark harness `ep_bench.cu` integrates CUPTI (CUDA Profiling Tools Interface) to capture precise, per-kernel execution times without perturbing production code paths in `nccl_ep`.

### CUPTI Instrumentation Architecture

When `HAVE_CUPTI` is defined, `KernelTimer` registers activity callback buffers to intercept concurrent kernel records (`CUPTI_ACTIVITY_KIND_CONCURRENT_KERNEL`), accumulating total nanoseconds and launch counts mapped by mangled kernel name [nccl_ep/ep_bench.cu:105-185](). Without CUPTI, `KernelTimer` falls back to a zero-overhead no-op stub [nccl_ep/ep_bench.cu:194-208]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BenchmarkIteration"] -->|"LaunchesKernels"| B["ncclEpDispatch"]
        B -->|"ExecutesOnGPU"| C["CUDADeviceKernels"]
    end

    subgraph "CodeEntitySpace"
        C -->|"ActivityRecord"| D["cuptiBufferCompleted"]
        D -->|"Accumulates"| E["g_kernel_stats"]
        E -->|"Queries"| F["KernelTimer::get_avg_us"]
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```

Sources: `nccl_ep/ep_bench.cu:92-208]()`

---

## 4. Receive-Budget Computation

In random routing modes, ranks cannot predict exact token destinations in advance. The header `ep_bench_recv_budget.hpp` provides `ep_bench_recv_budget()` to compute safe receive slot capacities (`max_recv_tokens_per_rank`) for testing [nccl_ep/ep_bench_recv_budget.hpp:13-49]().

### Implementation Logic

The function applies a 15% headroom factor over expected token counts (`tokens * topk`), accounts for legacy staging rank expansions, and adds slot alignment slack per local expert while guarding against 32-bit integer overflows [nccl_ep/ep_bench_recv_budget.hpp:24-48]():

```cpp
inline std::optional<unsigned int> ep_bench_recv_budget(
    unsigned int requested, unsigned int tokens, unsigned int topk, unsigned int local_experts,
    size_t alignment, unsigned int staging_ranks) {
    if (requested != std::numeric_limits<unsigned int>::max()) {
        return requested;
    }
    constexpr uint64_t limit = std::numeric_limits<int>::max();
    const uint64_t expected = static_cast<uint64_t>(tokens) * topk;
    if (expected == 0 || expected > limit) {
        return std::nullopt;
    }

    // ceil(expected * 1.15), using integer arithmetic
    uint64_t budget = expected + (expected * 3 + 19) / 20;
    if (staging_ranks != 0) {
        budget = std::max(budget, expected * staging_ranks);
    }
    if (local_experts != 0 && alignment > 1) {
        const size_t slack_per_expert = alignment - 1;
        budget += static_cast<uint64_t>(local_experts) * slack_per_expert;
    }
    if (budget > limit) {
        return std::nullopt;
    }
    return static_cast<unsigned int>(budget);
}
```

Sources: `nccl_ep/ep_bench_recv_budget.hpp:18-49]()`

---

## 5. CUDA Graph Capture and Random Modes

To evaluate performance under realistic serving workloads, `ep_bench.cu` and `ep_test.py` support CUDA Graph capture and randomized token routing.

* **Random Modes (`-r`)**: Populates `topk_idx` and weights with randomized expert assignments distributed across ranks. When routing exceeds allocated capacities, the group's `overflow_policy` dictates behavior: either triggering a device trap (`NCCL_EP_OVERFLOW_TRAP`) or dropping excess tokens (`NCCL_EP_OVERFLOW_DROP`) [nccl_ep/include/ep_enums.h:33-41]().
* **CUDA Graph Compatibility**: Requires static receive sizing (`num_recv_slots` fixed to worst-case or budget-computed caps rather than dynamic query-then-allocate) to ensure memory descriptor addresses remain invariant across graph instantiations and replays.

Sources: `nccl_ep/include/ep_enums.h:33-41](), [nccl_ep/ep_test.py:26]()`

---

# Page: NCCL M2N: Cross-Group Reshard Library

# NCCL M2N: Cross-Group Reshard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_m2n/README.md](nccl_m2n/README.md)
- [nccl_m2n/src/m2n_init.cc](nccl_m2n/src/m2n_init.cc)
- [nccl_m2n/src/nccl_m2n.h](nccl_m2n/src/nccl_m2n.h)
- [nccl_m2n/src/reshard_cache.cc](nccl_m2n/src/reshard_cache.cc)
- [nccl_m2n/src/reshard_call_setup.h](nccl_m2n/src/reshard_call_setup.h)
- [nccl_m2n/src/reshard_staging.cu](nccl_m2n/src/reshard_staging.cu)
- [nccl_m2n/tests/basic_api_test_core.h](nccl_m2n/tests/basic_api_test_core.h)

</details>



## Purpose and Scope

NCCL M2N (`libnccl_m2n`) is a standalone NCCL-based extension library designed for cross-group GPU data movement [nccl_m2n/README.md:3-13](). Its primary capability is the **reshard** operation, which allows an application to redistribute a global distributed tensor between two disjoint groups of GPU processes—such as trainer ranks and generator/inference ranks—where each group maintains a different sharding or replication layout [nccl_m2n/README.md:4-13](). 

This page provides a high-level overview of the library's core abstractions, public entry points, and architectural structure. For exhaustive technical details, consult the child pages linked below:
- [M2N Public API and Initialization](#3.1) — C types, initialization routines, configuration management, and environment variables.
- [Reshard Engine Internals](#3.2) — Mesh geometry derivation, staging buffers, kernel pipelines, and memory transports.
- [M2N Tests and Benchmarks](#3.3) — Test matrices, validation suites, and performance benchmarking harnesses.

---

## Core Abstractions: Meshes and Distributed Tensors

The reshard library models distributed tensor layouts using two primary host-side descriptors defined in `nccl_m2n.h`:

1. **Mesh Descriptor (`ncclMesh_t`)**: Pure topology representing a multidimensional grid of ranks (analogous to PyTorch DTensor's `DeviceMesh` or JAX's `Mesh`) [nccl_m2n/src/nccl_m2n.h:68-91](). It defines the rank interval starting at `startRank` with dimensions specified by `dims` [nccl_m2n/src/nccl_m2n.h:79-91]().
2. **Distributed Tensor Descriptor (`ncclDistTensor_t`)**: Combines a local rank buffer pointer (`dataPtr`), local tensor shape (`localShape`), data type (`dtype`), a reference to an `ncclMesh_t`, and an array of per-axis **placements** [nccl_m2n/src/nccl_m2n.h:123-158]().

Placements map mesh axes onto tensor dimensions using two helper macros:
- `NCCL_RESHARD_REPLICATE` (`-1`): The mesh axis replicates the tensor slice [nccl_m2n/src/nccl_m2n.h:103-104]().
- `NCCL_RESHARD_SHARD(d)` (`d`): The mesh axis shards tensor dimension `d` (`0 <= d < ndims`) [nccl_m2n/src/nccl_m2n.h:103-107]()`.

### Diagram: Natural Language Concepts to Code Entities (Meshes & Tensors)

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        DeviceMesh["Device Mesh (Topology)"]
        TensorPlacement["Per-Axis Tensor Placement"]
        LocalTile["Rank Local Buffer & Shape"]
    end

    subgraph CodeSpace["Code Entity Space (`nccl_m2n.h`)"]
        MeshStruct["ncclMesh_t\n(dims, ndims, startRank)"]
        DistTensorStruct["ncclDistTensor_t\n(dataPtr, localShape, dtype, mesh, placements)"]
        PlacementMacro["NCCL_RESHARD_REPLICATE\nNCCL_RESHARD_SHARD(d)"]
    end

    DeviceMesh -->|Mapped to| MeshStruct
    TensorPlacement -->|Configured via| PlacementMacro
    PlacementMacro -->|Referenced by| DistTensorStruct
    LocalTile -->|Stored in| DistTensorStruct
    MeshStruct -->|Embedded in| DistTensorStruct
```
Sources: `nccl_m2n/src/nccl_m2n.h:79-158](), [nccl_m2n/README.md:53-62`

---

## Public Entry Points

Applications invoke reshard operations through two primary entry points that accept source and destination distributed tensors within an NCCL communicator [nccl_m2n/README.md:9-13]():

- `ncclReshard`: Utilizes internal staging buffers managed automatically by the library, requiring no pre-registered symmetric memory window [nccl_m2n/src/reshard_staging.cu:11-25]().
- `ncclReshardWithWindow`: Optimized for callers supplying a pre-registered user window via `ncclCommWindowRegister` [nccl_m2n/tests/basic_api_test_core.h:56-64]().

Every rank in the communicator—including those outside both source and destination meshes—must participate collectively and supply both descriptors (passing `dataPtr = NULL` on non-participating sides) so that every rank derives identical transfer geometry [nccl_m2n/README.md:63-68]().

### Diagram: Reshard Execution and Call Setup Flow

```mermaid
graph TD
    subgraph API["Public C API Layer"]
        ReshardCall["ncclReshard(...)"]
        WindowCall["ncclReshardWithWindow(...)"]
    end

    subgraph Setup["Call Setup & Validation (`reshard_call_setup.h`)"]
        PrepTensor["reshardPrepareTensorSetup()\n(Canonicalizes 1D/2D layouts)"]
        ValBuffers["reshardValidateActiveBuffers()"]
        GetComm["reshardGetOrCreateDevComm()\n(Caches device communicators)"]
    end

    subgraph Transports["Execution Engine (`reshard_staging.cu`)"]
        DirectAlgo["DIRECT Transport\n(Direct RDMA/P2P)"]
        PackAlgo["PACK Staging Transport\n(Default ring/staging path)"]
        PipeAlgo["PIPE Staging Transport\n(TMA pipeline path)"]
    end

    ReshardCall --> PrepTensor
    WindowCall --> PrepTensor
    PrepTensor --> ValBuffers
    ValBuffers --> GetComm
    GetComm --> DirectAlgo
    GetComm --> PackAlgo
    GetComm --> PipeAlgo
```
Sources: `nccl_m2n/src/reshard_staging.cu:11-25](), [nccl_m2n/src/reshard_call_setup.h:27-78`

---

## Child Pages & Detailed Architecture

The documentation for NCCL M2N is divided into the following child pages:

### 3.1 M2N Public API and Initialization
Covers the complete type definitions in `nccl_m2n.h`, library initialization (`ncclM2nInit`), configuration structures (`ncclM2nConfig_t`), group management (`ncclM2nGroupStart`/`End`), reshard call setup, the reshard cache layer, and environment variable parsing [nccl_m2n/src/nccl_m2n.h:79-158]().
- For details, see [M2N Public API and Initialization](#3.1).

### 3.2 Reshard Engine Internals
Examines mesh geometry derivation, tensor setup preparation, load-balancing heuristics, split-communicator and user-window transports, staging buffer pools, packing kernels, and profiling utilities [nccl_m2n/src/reshard_staging.cu:11-25](), [nccl_m2n/src/reshard_call_setup.h:27-77]().
- For details, see [Reshard Engine Internals](#3.2).

### 3.3 M2N Tests and Benchmarks
Details the testing surface including basic API tests [nccl_m2n/tests/basic_api_test_core.h:9-26](), pipe-graph regression tests, CTA count restrictions, CI scripts, and performance benchmarking drivers with model and system JSON configurations.
- For details, see [M2N Tests and Benchmarks](#3.3).

---

# Page: M2N Public API and Initialization

# M2N Public API and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_m2n/ci/run_nccl_m2n_mpi_tests.sh](nccl_m2n/ci/run_nccl_m2n_mpi_tests.sh)
- [nccl_m2n/ci/run_nccl_m2n_tests.sh](nccl_m2n/ci/run_nccl_m2n_tests.sh)
- [nccl_m2n/src/m2n_checks.h](nccl_m2n/src/m2n_checks.h)
- [nccl_m2n/src/m2n_config.cc](nccl_m2n/src/m2n_config.cc)
- [nccl_m2n/src/m2n_env_parse.h](nccl_m2n/src/m2n_env_parse.h)
- [nccl_m2n/src/m2n_group.cc](nccl_m2n/src/m2n_group.cc)
- [nccl_m2n/src/m2n_init.cc](nccl_m2n/src/m2n_init.cc)
- [nccl_m2n/src/nccl_m2n.h](nccl_m2n/src/nccl_m2n.h)
- [nccl_m2n/src/reshard_cache.cc](nccl_m2n/src/reshard_cache.cc)
- [nccl_m2n/src/reshard_call_setup.h](nccl_m2n/src/reshard_call_setup.h)
- [nccl_m2n/src/reshard_prepare.cc](nccl_m2n/src/reshard_prepare.cc)
- [nccl_m2n/src/reshard_types.h](nccl_m2n/src/reshard_types.h)
- [nccl_m2n/src/staging_buffer.cc](nccl_m2n/src/staging_buffer.cc)
- [nccl_m2n/src/staging_kernel.cu](nccl_m2n/src/staging_kernel.cu)
- [nccl_m2n/src/staging_prepare.cc](nccl_m2n/src/staging_prepare.cc)

</details>



This page covers the public API, configuration mechanics, handle and group lifecycles, and caching infrastructure of `nccl_m2n` (Cross-Group Reshard Library). It details how distributed tensors and multidimensional meshes are declared, how runtime configurations and environment variables are resolved, and how reshard operations are set up and cached across devices.

---

## 1. Public C API Types and Descriptors

The public C interface of `nccl_m2n` is exposed through `nccl_m2n.h`. It defines version macros, mesh specifications, and distributed tensor descriptors modeled after modern distributed tensor frameworks (such as PyTorch `DTensor` and JAX `NamedSharding`) [nccl_m2n/src/nccl_m2n.h:9-122].

### Version Macros and ABI Guarding
The library defines release version codes alongside a distinct public struct ABI version (`NCCL_M2N_API_VERSION`) to guard struct layouts [nccl_m2n/src/nccl_m2n.h:26-38]:
* `NCCL_M2N_MAJOR`, `NCCL_M2N_MINOR`, `NCCL_M2N_PATCH`: Release version numbers [nccl_m2n/src/nccl_m2n.h:29-31].
* `NCCL_M2N_VERSION_CODE`: Packed macro calculated as `MAJOR*10000 + MINOR*100 + PATCH` [nccl_m2n/src/nccl_m2n.h:33-34].
* `NCCL_M2N_API_VERSION`: Set to `2u`, guarding the ABI layout of public configuration and descriptor structs [nccl_m2n/src/nccl_m2n.h:37].
* `NCCL_M2N_MIN_NCCL_VERSION_CODE`: Requires NCCL `2.30.5` or newer [nccl_m2n/src/nccl_m2n.h:40].

### Mesh Specification (`ncclMesh_t`)
The `ncclMesh_t` struct represents an $N$-dimensional logical device mesh (pure topology, independent of tensor placement) [nccl_m2n/src/nccl_m2n.h:68-91]:
* `size`: Struct size, initialized via `NCCL_M2N_MESH_INITIALIZER` [nccl_m2n/src/nccl_m2n.h:80-81].
* `version`: ABI version [nccl_m2n/src/nccl_m2n.h:83].
* `ndims`: Number of active mesh dimensions (currently up to `NCCL_RESHARD_MAX_MESH_DIMS` = 2) [nccl_m2n/src/nccl_m2n.h:63, 85].
* `dims`: Caller-owned array of positive mesh dimensions [nccl_m2n/src/nccl_m2n.h:86-87].
* `startRank`: First world rank in the contiguous rank interval owned by this mesh side [nccl_m2n/src/nccl_m2n.h:88-90].

### Distributed Tensor Descriptor (`ncclDistTensor_t`)
The `ncclDistTensor_t` struct combines local memory pointers, local tensor shapes, element types, topology (`mesh`), and placement specifications across mesh axes [nccl_m2n/src/nccl_m2n.h:123-158]:
* `dataPtr`: Local tensor buffer pointer on the rank [nccl_m2n/src/nccl_m2n.h:128-129].
* `localShape`: Per-axis element counts on the local rank across `ndims` dimensions (up to `NCCL_RESHARD_MAX_TENSOR_DIMS` = 3) [nccl_m2n/src/nccl_m2n.h:114, 133-136].
* `dtype`: Element data type (`ncclFloat16`, `ncclBfloat16`, `ncclFloat32`, etc.) [nccl_m2n/src/nccl_m2n.h:137-140].
* `mesh`: Pointer to the associated `ncclMesh_t` topology [nccl_m2n/src/nccl_m2n.h:141-144].
* `placements`: Array of size `mesh->ndims` mapping mesh axes to tensor dimensions using `NCCL_RESHARD_REPLICATE` (-1) or `NCCL_RESHARD_SHARD(d)` macros [nccl_m2n/src/nccl_m2n.h:145-157].

Sources: `nccl_m2n/src/nccl_m2n.h:9-162`

---

## 2. Library Initialization, Configuration, and Handle Lifecycle

Library initialization manages process-global runtime contexts, configuration hierarchies, and explicit handle tables (`ncclM2nHandle_t`) [nccl_m2n/src/m2n_init.cc:24-31].

### Configuration Precedence
Library configuration parameters are resolved in increasing precedence [nccl_m2n/src/m2n_config.cc:9-18]:
1. **Built-in Defaults**: Inline initializers defined in internal headers.
2. **Handle Configuration**: Values supplied via `ncclM2nConfig_t` passed to the first initialization call in a process-lifetime epoch [nccl_m2n/src/m2n_config.cc:11-13].
3. **Environment Variables**: Environment variables override all programmatic settings (`NCCL_RESHARD_*`), adhering to NCCL conventions [nccl_m2n/src/m2n_config.cc:13-15].

### Initialization Flow
When `ncclM2nInit` is invoked (via explicit handle creation or default handle binding), the runtime attaches or creates a shared `ncclM2nRuntime` state [nccl_m2n/src/m2n_init.cc:116-132]:
* `resetReshardRuntimeConfig()` resets all internal tuning parameters (`gReshardAlgorithm`, `gReshardLbMode`, `gReshardCopyAlgorithm`, etc.) to default values [nccl_m2n/src/m2n_config.cc:137-176].
* `applyReshardConfig()` copies user-supplied configuration options (such as `maxCta`) [nccl_m2n/src/m2n_config.cc:128-135].
* `applyReshardEnv()` parses and applies environment overrides.

Sources: `nccl_m2n/src/m2n_config.cc:9-18`, `nccl_m2n/src/m2n_init.cc:24-132`

---

## 3. Group Management and Call Setup

Group management APIs (`ncclM2nGroupStart` and `ncclM2nGroupEnd`) allow multiple reshard operations to be recorded and launched together, amortizing control overhead.

### Tensor Preparation and Validation
Before kernel generation, public tensor descriptors undergo canonicalization and validation via `reshardPrepareTensorSetup()` [nccl_m2n/src/reshard_call_setup.h:27-56]:
* 1-D and 2-D public descriptors are canonicalized into private 2-D/3-D layouts [nccl_m2n/src/reshard_call_setup.h:27-29].
* `reshardValidateActiveBuffers()` checks pointer validity and shape consistency across participating ranks [nccl_m2n/src/reshard_call_setup.h:58-59].
* `reshardComputeLocalBytes()` verifies local tensor buffer sizes against expected dimension footprints [nccl_m2n/src/reshard_call_setup.h:60-62].

### Work Stream Acquisition
Reshard operations acquire asynchronous CUDA execution streams and events from an internal pool to prevent blocking caller streams [nccl_m2n/src/reshard_call_setup.h:99-111]:
* `reshardSetupWorkStream()` acquires a stream and records a ready event [nccl_m2n/src/reshard_call_setup.h:121-125].
* `reshardCompleteWorkStream()` synchronizes completion events back to the user-provided caller stream [nccl_m2n/src/reshard_call_setup.h:128-134].
* Graph capture is explicitly rejected via `reshardRejectGraphCapture()` [nccl_m2n/src/reshard_call_setup.h:79-86].

Sources: `nccl_m2n/src/reshard_call_setup.h:21-135`

---

## 4. Reshard Cache Subsystem

To optimize repeated reshard calls across identical communicators and topologies, the library maintains device communicator and window caches (`reshard_cache.cc`) [nccl_m2n/src/reshard_cache.cc:27-61].

### Key Caching Structures
* **`DevCommCacheEntry`**: Caches resolved `ncclDevComm` objects indexed by a `ReshardDevCommCacheKey`. It tracks validity, reservation status, completion events (`cudaEvent_t`), and use states (`ReshardDevCommUseState`) [nccl_m2n/src/reshard_cache.cc:27-37].
* **`StreamPoolEntry`**: Pairs `ncclComm_t` and CUDA device IDs with non-blocking streams and reusable `readyEvent`/`doneEvent` synchronization primitives [nccl_m2n/src/reshard_cache.cc:43-49].
* **Window Cache**: Internal tracking of registered user buffers (`ncclWindow_t`) to avoid redundant registration overhead across calls [nccl_m2n/src/reshard_cache.cc:51]. Retired entries are reclaimed safely when no public calls are in flight (`reclaimRetiredWindowEntriesIfIdle`) [nccl_m2n/src/reshard_cache.cc:175-190].

### Resource Quarantine
When unexpected completion or synchronization failures occur, `gReshardResourceQuarantineRequired` is set to true, isolating cached GPU resources to prevent corruption from in-flight work before teardown [nccl_m2n/src/reshard_cache.cc:71, 123, 146-156].

Sources: `nccl_m2n/src/reshard_cache.cc:27-190`

---

## 5. Architectural Diagrams

### Diagram 1: M2N Initialization and Configuration Flow
The following diagram illustrates how configuration sources interact with initialization routines in `m2n_init.cc` and `m2n_config.cc`.

```mermaid
graph TD
    UserAPI["ncclM2nInit(config)"] --> AttachRuntime["attachRuntime()"]
    AttachRuntime --> CheckRuntime{Runtime Exists?}
    CheckRuntime -- No --> CreateRuntime["createRuntime()"]
    CreateRuntime --> InitFirst["initializeRuntimeForFirstHandle()"]
    CheckRuntime -- Yes --> AttachExisting["Bind Handle to Existing Runtime"]
    
    InitFirst --> ResetConfig["resetReshardRuntimeConfig()"]
    ResetConfig --> ApplyStruct["applyReshardConfig()"]
    ApplyStruct --> ApplyEnv["applyReshardEnv()"]
    ApplyEnv --> ResolveCtas["resolveNumCtas()"]

    subgraph "Code Entities"
        AttachRuntime --> AttachRuntimeCode["nccl_m2n/src/m2n_init.cc:attachRuntime"]
        ResetConfig --> ResetCode["nccl_m2n/src/m2n_config.cc:resetReshardRuntimeConfig"]
        ApplyStruct --> ApplyConfigCode["nccl_m2n/src/m2n_config.cc:applyReshardConfig"]
    end
```
Sources: `nccl_m2n/src/m2n_init.cc:116-132`, `nccl_m2n/src/m2n_config.cc:128-176`

### Diagram 2: Reshard Call Setup and Caching Architecture
This diagram bridges the natural language concepts of reshard call setup, tensor preparation, and resource caching to their corresponding code entities.

```mermaid
graph TD
    ReshardCall["ncclReshard / ncclReshardWithWindow"] --> PrepSetup["reshardPrepareTensorSetup()"]
    PrepSetup --> Validate["reshardValidateActiveBuffers()"]
    Validate --> GetDevComm["reshardGetOrCreateDevComm()"]
    GetDevComm --> StreamAcquire["reshardSetupWorkStream()"]
    
    StreamAcquire --> DevCommCache["DevCommCacheEntry (reshard_cache.cc)"]
    StreamAcquire --> StreamPool["StreamPoolEntry (gStreamPool)"]
    
    subgraph "Code Entities"
        PrepSetup --> PrepCode["nccl_m2n/src/reshard_call_setup.h:reshardPrepareTensorSetup"]
        GetDevComm --> DevCommCode["nccl_m2n/src/reshard_call_setup.h:reshardGetOrCreateDevComm"]
        StreamAcquire --> StreamCode["nccl_m2n/src/reshard_call_setup.h:reshardSetupWorkStream"]
        DevCommCache --> CacheCode["nccl_m2n/src/reshard_cache.cc:DevCommCacheEntry"]
    end
```
Sources: `nccl_m2n/src/reshard_call_setup.h:55-126`, `nccl_m2n/src/reshard_cache.cc:27-49`

---

# Page: Reshard Engine Internals

# Reshard Engine Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_m2n/README.md](nccl_m2n/README.md)
- [nccl_m2n/src/reshard_call_setup.cc](nccl_m2n/src/reshard_call_setup.cc)
- [nccl_m2n/src/reshard_internal.h](nccl_m2n/src/reshard_internal.h)
- [nccl_m2n/src/reshard_limits.h](nccl_m2n/src/reshard_limits.h)
- [nccl_m2n/src/reshard_loadbalance.cc](nccl_m2n/src/reshard_loadbalance.cc)
- [nccl_m2n/src/reshard_mesh.cc](nccl_m2n/src/reshard_mesh.cc)
- [nccl_m2n/src/reshard_split.h](nccl_m2n/src/reshard_split.h)
- [nccl_m2n/src/reshard_split_comm.cu](nccl_m2n/src/reshard_split_comm.cu)
- [nccl_m2n/src/reshard_split_prepare.cc](nccl_m2n/src/reshard_split_prepare.cc)
- [nccl_m2n/src/reshard_split_user_window.cu](nccl_m2n/src/reshard_split_user_window.cu)
- [nccl_m2n/src/reshard_staging.cu](nccl_m2n/src/reshard_staging.cu)
- [nccl_m2n/src/reshard_user_window.cu](nccl_m2n/src/reshard_user_window.cu)
- [nccl_m2n/src/staging_buffer.h](nccl_m2n/src/staging_buffer.h)
- [nccl_m2n/src/staging_primitives.cuh](nccl_m2n/src/staging_primitives.cuh)
- [nccl_m2n/src/staging_profile.cc](nccl_m2n/src/staging_profile.cc)
- [nccl_m2n/src/staging_profile.h](nccl_m2n/src/staging_profile.h)
- [nccl_m2n/src/staging_types.h](nccl_m2n/src/staging_types.h)
- [nccl_m2n/tests/basic_api_test_core.h](nccl_m2n/tests/basic_api_test_core.h)

</details>



## Purpose and Scope
This document details the internal architecture, algorithms, and execution paths of the `nccl_m2n` cross-group resharding engine. The reshard engine redistributes distributed tensors (`ncclDistTensor_t`) between disjoint groups of GPU ranks mapped across topological meshes (`ncclMesh_t`). It covers mesh and geometry derivation, host preparation phases, load balancing modes, split-communicator formations, user-window/ring transports, staging buffers, pack staging, and kernel profiling mechanisms.

Sources: `nccl_m2n/README.md:1-88`, `nccl_m2n/src/reshard_internal.h:1-52`

---

## 1. Mesh and Geometry Derivation
Before any transfer plan can be calculated, input mesh descriptors and tensor placements must be validated and normalized into uniform structures. The host-side geometry parser evaluates global dimensions, rank offsets, and local tensor shapes.

The fundamental validation is handled by `computeReshardMeshInterval`, which computes start and end ranks for a given `ncclMesh_t`, ensuring sizes do not overflow integer or rank bounds.

```mermaid
graph TD
    Start["ncclReshard Entry"] --> CheckMesh["computeReshardMeshInterval"]
    CheckMesh --> ValidateDims["validateReshardMeshDims"]
    ValidateDims --> CheckBounds["validateReshardMeshBounds"]
    CheckBounds --> GroupInfo["computeMeshGroupInfo"]
    
    sub:GroupInfo["computeMeshGroupInfo"]
    
    style Start fill:#fff,stroke:#333,stroke-width:2px
    style CheckMesh fill:#fff,stroke:#333,stroke-width:2px
    style ValidateDims fill:#fff,stroke:#333,stroke-width:2px
    style CheckBounds fill:#fff,stroke:#333,stroke-width:2px
    style GroupInfo fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 1: Mesh derivation and validation code entity flow.*

Sources: `nccl_m2n/src/reshard_mesh.cc:18-44`, `nccl_m2n/src/reshard_mesh.cc:120-139`

---

## 2. Prepare Phase and Load Balancing
The prepare phase standardizes tensor descriptors and constructs transfer plans mapping source tiles to destination shards. Handled via `reshardPrepareTensorSetup`, it guarantees dimension matches, type alignments, and resolves fully-replicated edge cases.

| Parameter Struct / Function | File Path | Role |
| :--- | :--- | :--- |
| `ReshardTensorSetup` | `nccl_m2n/src/reshard_call_setup.h` | Container for normalized source/destination tensors and dimensions. |
| `reshardPrepareTensorSetup` | `nccl_m2n/src/reshard_call_setup.cc:68-92` | Validates API versions, copies public descriptors, and maps placements. |
| `reshardComputeLocalBytes` | `nccl_m2n/src/reshard_call_setup.cc:105-119` | Computes local memory footprint with checked multiplication. |

Sources: `nccl_m2n/src/reshard_call_setup.cc:68-119`, `nccl_m2n/src/reshard_internal.h:121-165`

---

## 3. Split-Communicator Formation (QP-Scalability)
Under `NODE_AWARE` load balancing and the `RING` algorithm, a single full all-to-all communicator spanning all trainer and generator ranks incurs $O(N^2)$ queue pair pressure. To mitigate this, `nccl_m2n` constructs and caches two narrower sub-communicators (`commA` and `commB`).

- **`commB` (RAIL)**: Formed first among all generator ranks. Probed via its `devComm` to discover the NVL-domain size (`lsaSize`).
- **`commA` (FULL)**: Formed second, uniting trainer ranks with the first $K$ generator NVL domains.

```mermaid
graph TD
    ParentComm["Parent Communicator"] --> BuildCommB["Form commB RAIL"]
    BuildCommB --> ProbeLsa["Probe generator lsaSize"]
    ProbeLsa --> BroadcastSize["AllReduce lsaSize across parent"]
    BroadcastSize --> BuildCommA["Form commA FULL (Trainers + first K domains)"]
    
    sub:BuildCommB["reshardShouldAttemptPipeSplitComms"]
    
    style ParentComm fill:#fff,stroke:#333,stroke-width:2px
    style BuildCommB fill:#fff,stroke:#333,stroke-width:2px
    style ProbeLsa fill:#fff,stroke:#333,stroke-width:2px
    style BroadcastSize fill:#fff,stroke:#333,stroke-width:2px
    style BuildCommA fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 2: Split communicator derivation sequence across code entities.*

Sources: `nccl_m2n/src/reshard_split_comm.cu:82-126`, `nccl_m2n/src/reshard_split.h:70-126`

---

## 4. User-Window and Ring Transports
The PACK path relies on hierarchical ring kernels that utilize global/user windows for local-buffer access and LSA fan-out. 

- `reshardKernelUserWindow`: Standard ring transport executing on a single `ncclDevComm`. Reads initial signals, synchronizes through `ncclBarrierSession`, and issues GIN puts or strided chunks across target ranks [nccl_m2n/src/reshard_user_window.cu:64-148]().
- `reshardKernelUserWindowSplit`: Dual-DevComm variant utilized when the split-comm path is active. Executes in two distinct phases: Phase A over `devCommA` (trainer-to-leader GIN puts) and Phase B over `devCommB` (inter-NVL ring forward and LSA fan-out) [nccl_m2n/src/reshard_split_user_window.cu:68-124]().

Sources: `nccl_m2n/src/reshard_user_window.cu:64-148`, `nccl_m2n/src/reshard_split_user_window.cu:68-124`

---

## 5. Staging Buffers, Pack Staging, and Pipelines
For callers using `ncclReshard` without a pre-registered symmetric window, the library allocates and manages a per-communicator staging buffer pool (`StagingBufferPoolEntry`) backed by event-based cross-stream synchronization [nccl_m2n/src/reshard_staging.cu:14-25]().

The flow control and credit-based mechanism relies on `StagingFlowCtrl`, which coordinates producer-consumer indices across three variants:
1. Remote RDMA peers (`isLocal=false`, `useGinSignal=true`) [nccl_m2n/src/staging_types.h:81-98]()
2. Remote LSA peers (`isLocal=false`, `useGinSignal=false`) [nccl_m2n/src/staging_types.h:81-89]()
3. Local inter-warp pipelines (`isLocal=true`, `useGinSignal=false`) [nccl_m2n/src/staging_types.h:81-89]()

Sources: `nccl_m2n/src/reshard_staging.cu:14-63`, `nccl_m2n/src/staging_types.h:81-128`

---

## 6. Profiling and Diagnostics
Reshard executions are tracked via atomic epoch counters (`gStagingEpoch`) to correlate kernel launches with performance metrics and trace logs [nccl_m2n/src/reshard_staging.cu:54-55](). Trace-gated bounds guards inside the kernels verify window offsets and log anomalies when payloads exceed buffer allocations [nccl_m2n/src/reshard_split_user_window.cu:140-149]().

Sources: `nccl_m2n/src/reshard_staging.cu:54-55`, `nccl_m2n/src/reshard_split_user_window.cu:140-149`, `nccl_m2n/src/staging_profile.h`

---

# Page: M2N Tests and Benchmarks

# M2N Tests and Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_m2n/Makefile](nccl_m2n/Makefile)
- [nccl_m2n/benchmarks/Makefile](nccl_m2n/benchmarks/Makefile)
- [nccl_m2n/benchmarks/bench_common.h](nccl_m2n/benchmarks/bench_common.h)
- [nccl_m2n/benchmarks/bench_metrics.h](nccl_m2n/benchmarks/bench_metrics.h)
- [nccl_m2n/benchmarks/configs/model_configs/generate_qwen3_32b.py](nccl_m2n/benchmarks/configs/model_configs/generate_qwen3_32b.py)
- [nccl_m2n/benchmarks/configs/model_configs/qwen3-32b.model.json](nccl_m2n/benchmarks/configs/model_configs/qwen3-32b.model.json)
- [nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-dp1-tp1-to-dp1-tp1.json](nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-dp1-tp1-to-dp1-tp1.json)
- [nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-dp1-tp2-to-dp1-tp2.json](nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-dp1-tp2-to-dp1-tp2.json)
- [nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-dp1-tp4-to-dp1-tp4.json](nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-dp1-tp4-to-dp1-tp4.json)
- [nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-tp2pp4dp2-to-tp1dp16-32gpus-gb200.json](nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-tp2pp4dp2-to-tp1dp16-32gpus-gb200.json)
- [nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-tp4pp4dp2-to-tp4dp8-64gpus-h100.json](nccl_m2n/benchmarks/configs/system_configs/qwen3-32b-tp4pp4dp2-to-tp4dp8-64gpus-h100.json)
- [nccl_m2n/benchmarks/reshard_batch_bench_user_window.cu](nccl_m2n/benchmarks/reshard_batch_bench_user_window.cu)
- [nccl_m2n/benchmarks/reshard_bench.cc](nccl_m2n/benchmarks/reshard_bench.cc)
- [nccl_m2n/benchmarks/reshard_model_bench.cu](nccl_m2n/benchmarks/reshard_model_bench.cu)
- [nccl_m2n/ci/run_nccl_m2n_mpi_tests.sh](nccl_m2n/ci/run_nccl_m2n_mpi_tests.sh)
- [nccl_m2n/ci/run_nccl_m2n_tests.sh](nccl_m2n/ci/run_nccl_m2n_tests.sh)
- [nccl_m2n/src/m2n_checks.h](nccl_m2n/src/m2n_checks.h)
- [nccl_m2n/src/staging_buffer.cc](nccl_m2n/src/staging_buffer.cc)
- [nccl_m2n/src/staging_kernel.cu](nccl_m2n/src/staging_kernel.cu)
- [nccl_m2n/src/staging_prepare.cc](nccl_m2n/src/staging_prepare.cc)
- [nccl_m2n/tests/CMakeLists.txt](nccl_m2n/tests/CMakeLists.txt)
- [nccl_m2n/tests/Makefile](nccl_m2n/tests/Makefile)
- [nccl_m2n/tests/README.md](nccl_m2n/tests/README.md)
- [nccl_m2n/tests/basic_api_test_mpi.cc](nccl_m2n/tests/basic_api_test_mpi.cc)
- [nccl_m2n/tests/gtest.mk](nccl_m2n/tests/gtest.mk)
- [nccl_m2n/tests/pipe_graph_path_test.cc](nccl_m2n/tests/pipe_graph_path_test.cc)
- [nccl_m2n/tests/run_cta_count_regression.sh](nccl_m2n/tests/run_cta_count_regression.sh)
- [nccl_m2n/tests/test_helpers.h](nccl_m2n/tests/test_helpers.h)

</details>



## Purpose and Scope

This page documents the validation, testing, and benchmarking infrastructure for `libnccl_m2n` (cross-group tensor resharding). It covers correctness test harnesses (`basic_api_test_mpi`, `basic_api_test_local`), specialized validation routines like pipe-graph path checks and CTA count regressions, CI automation scripts, reshard performance microbenchmarks, and end-to-end model transfer benchmarks driven by HuggingFace-style model and system JSON configuration files.

---

## 1. Test Suites and Harness Architecture

The correctness validation surface for `libnccl_m2n` is structured around a parametrized Google Test (GTest) matrix that mirrors an upstream Python/pytest reference framework. The suite is divided into two primary runtime runners sharing a common test descriptor table and test logic defined in `basic_api_test_core.h`:

*   `basic_api_test_mpi`: Multi-process MPI driver utilizing `ncclGetUniqueId`, `MPI_Bcast`, and `ncclCommInitRank` for multi-host topology execution [nccl_m2n/tests/basic_api_test_mpi.cc:1-190]().
*   `basic_api_test_local`: Single-process pthreads driver initializing ranks via `ncclCommInitAll` for local developer workstation verification [nccl_m2n/tests/README.md:1-12]().

The test suites are built via standalone Makefiles [nccl_m2n/tests/Makefile:1-153]() or integrated CMake configurations [nccl_m2n/tests/CMakeLists.txt:1-169]() which dynamically detect `googletest` submodules or external directories.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Test & Validation Concepts"]
        NL_MPI["Multi-Host MPI Test Suite"]
        NL_Local["Single-Process Local Test Suites"]
        NL_Core["Parameterized Test Matrix"]
    end

    subgraph CodeEntitySpace ["Code Entities & Binaries"]
        CE_MPI["basic_api_test_mpi.cc"]
        CE_Local["basic_api_test_local.cc"]
        CE_Core["basic_api_test_core.h"]
        CE_Helpers["test_helpers.cu"]
    end

    NL_MPI --> CE_MPI
    NL_Local --> CE_Local
    NL_Core --> CE_Core
    CE_MPI --> CE_Helpers
    CE_Local --> CE_Helpers
    CE_Core --> CE_MPI
    CE_Core --> CE_Local
```
*Sources: [nccl_m2n/tests/basic_api_test_mpi.cc:1-190](), [nccl_m2n/tests/CMakeLists.txt:1-169](), [nccl_m2n/tests/Makefile:1-153](), [nccl_m2n/tests/README.md:1-135]()*

---

## 2. Specialized Path Tests and Regressions

Beyond the general basic API matrix, specialized test binaries and scripts isolate complex pipeline interactions, resource exhaustion limits, and thread/CTA count sensitivities.

### Pipe Graph Paths and Resource Allocation
*   `pipe_graph_path_test.cc`: Exercises multi-stage pipelined communication topologies and graph structures in `basic_api_test_mpi` [nccl_m2n/tests/CMakeLists.txt:162-166]().
*   `pipe_commb_resources_test.cc`: A host-only verification utility testing stable PIPE parent namespace IDs, channel slot exhaustion without wrapping, control-slot bounds, and resource sizing without requiring active CUDA/NCCL runtimes [nccl_m2n/tests/README.md:15-27]().

### CTA Count Regression Sweeps
The `run_cta_count_regression.sh` script executes process sweeps over cooperative thread array (CTA) counts, including non-uniform counts that do not divide evenly by GIN context counts [nccl_m2n/tests/README.md:109-115](). This guards against synchronization lockups or grid sizing faults in sharded kernel paths.

Sources: [nccl_m2n/tests/CMakeLists.txt:43-48](), [nccl_m2n/tests/README.md:15-115]()

---

## 3. CI Orchestration Scripts

Continuous integration runs are orchestrated via Slurm-backed allocation scripts such as `run_nccl_m2n_mpi_tests.sh` [nccl_m2n/ci/run_nccl_m2n_mpi_tests.sh:1-94](). The runner enforces strict environment validation and executes tests under designated scaling profiles (`four_rank` or `eight_rank`) [nccl_m2n/ci/run_nccl_m2n_mpi_tests.sh:14-65]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["CI Orchestration Concepts"]
        CI_Profile["Slurm MPI Profile Selection"]
        CI_Runner["Process Spawning & Timeout Guard"]
        CI_Split["PACK Split & Cross-Dim Gates"]
    end

    subgraph CodeEntitySpace ["CI Code Assets & Scripts"]
        CS_Script["run_nccl_m2n_mpi_tests.sh"]
        CS_Binary["basic_api_test_mpi"]
        CS_MultiDim["multi_dim_test_mpi"]
        CS_Bench["reshard_bench"]
    end

    CI_Profile --> CS_Script
    CI_Runner --> CS_Script
    CS_Script --> CS_Binary
    CS_Script --> CS_MultiDim
    CS_Script --> CS_Bench
```
*Sources: [nccl_m2n/ci/run_nccl_m2n_mpi_tests.sh:1-185]()*

---

## 4. Reshard Benchmarks and JSON Configs

The benchmarking suite provides granular performance profiling of tensor resharding operations across synthetic microbenchmarks and real model topologies.

### Benchmark Executables
*   `reshard_bench.cc`: Measures raw single-tensor reshard bandwidth and latency across configurable mesh geometries, sharding dimensions, iterations, and copy algorithms (`pack`, `pipe`, `direct`) [nccl_m2n/benchmarks/reshard_bench.cc:9-74]().
*   `reshard_batch_bench_user_window.cu`: Evaluates batched transfer mechanics using `ncclReshardWithWindow`, comparing sequential execution against concurrent multi-stream execution over caller-managed communication windows [nccl_m2n/benchmarks/reshard_batch_bench_user_window.cu:9-40]().
*   `reshard_model_bench.cu`: Simulates disaggregated transformer model resharding by reading HuggingFace-style model configuration JSONs alongside system cluster configs (TP/PP/EP/DP topologies) [nccl_m2n/benchmarks/reshard_model_bench.cu:9-35](). It maps parameter tensors to placement rules, groups expert weights into 3D structures, and reports per-pattern and aggregate communication bandwidth [nccl_m2n/benchmarks/reshard_model_bench.cu:17-29]().

### Configuration Layouts
Model and system configs reside under `benchmarks/configs/`:
*   Model configs define layer counts, hidden dimensions, and attention head layouts (e.g., `qwen3-32b.model.json`).
*   System configs describe multi-node GPU cluster topologies, interconnects, and parallelism stage distributions (e.g., `qwen3-32b-tp2pp4dp2-to-tp1dp16-32gpus-gb200.json`).

Sources: [nccl_m2n/benchmarks/reshard_bench.cc:1-165](), [nccl_m2n/benchmarks/reshard_batch_bench_user_window.cu:1-40](), [nccl_m2n/benchmarks/reshard_model_bench.cu:1-35]()

---

# Page: Python Bindings (nccl namespace)

# Python Bindings (nccl namespace)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/nccl/_extensions/_runtime.py](python/nccl/_extensions/_runtime.py)
- [python/nccl/_extensions/bindings/_internal/nccl_m2n_linux.pyx](python/nccl/_extensions/bindings/_internal/nccl_m2n_linux.pyx)
- [python/nccl/ep/group.py](python/nccl/ep/group.py)
- [python/setup.py](python/setup.py)
- [python/tests/test_api_parity.py](python/tests/test_api_parity.py)

</details>



## Purpose and Scope

The `python/` package provides unified Python bindings for the `nccl-extensions` libraries, exposing `nccl_ep` (Expert Parallelism for MoE) and `nccl_m2n` (cross-group resharding) under a shared namespace [python/README.md:1-14](). 

This page serves as a high-level overview of the package layout, wheel and CUDA-variant packaging mechanisms, and the public facades. Detailed technical specifications for individual facades and build assets are delegated to child pages:
- [nccl.ep Python Facade](#4.1)
- [nccl.m2n Python Facade](#4.2)
- [Cython Bindings and Build Assets](#4.3)

---

## Namespace Layout and Package Architecture

The Python package installs directly into the `nccl` namespace without contributing a root `nccl/__init__.py` file [python/README.md:8-17](). It partitions functionality into three core sub-packages: `nccl.ep`, `nccl.m2n`, and `nccl._extensions` [python/README.md:19-24]().

```mermaid
graph TD
    Namespace["nccl Namespace"] --> EP["nccl.ep (Expert Parallelism Facade)"]
    Namespace --> M2N["nccl.m2n (Cross-Group Reshard Facade)"]
    Namespace --> Ext["nccl._extensions (Shared Bindings & Runtime)"]

    EP --> LibEP["python/nccl/ep/lib/cu{12,13}/libnccl_ep.so.0"]
    M2N --> LibM2N["python/nccl/m2n/lib/cu{12,13}/libnccl_m2n.so"]
    Ext --> CythonLayers["nccl._extensions.bindings.*"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Architectural mapping of the `nccl` Python namespace to internal package directories and shared libraries.*

Sources: [python/README.md:8-24]()

---

## Wheel Packaging and CUDA-Variant Selection

Packaging supports mutually exclusive CUDA variants (`cu12` or `cu13`) matching the installed `cuda.bindings` version [python/README.md:63-64](). During wheel construction, `setup.py` validates the presence of staged shared libraries under `nccl/ep/lib/` and `nccl/m2n/lib/` [python/setup.py:21-45]().

```mermaid
graph TD
    PipInstall["pip install python/"] --> SetupPy["python/setup.py"]
    SetupPy --> CheckLibs["_check_staged_libraries()"]
    CheckLibs --> Cythonize["cythonize() extensions"]
    
    RuntimeExec["Python Runtime Execution"] --> RuntimeMod["nccl._extensions._runtime.py"]
    RuntimeBindings["nccl._extensions.bindings._internal.*"] --> FindLib["_candidate_library_paths()"]
    FindLib --> Bundled["bundled_library() (cu12 / cu13)"]
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Build-time verification and runtime library resolution flow connecting `setup.py` and `_runtime.py`.*

At runtime, `nccl._extensions._runtime` inspects `cuda.bindings` to dynamically select the correct bundled CUDA version directory [python/nccl/_extensions/_runtime.py:18-32](). Fallback logic in Cython loader layers (such as `nccl_m2n_linux.pyx`) checks explicit environment overrides like `NCCL_M2N_LIBRARY` or `NCCL_M2N_HOME` before defaulting to the bundled shared library [python/nccl/_extensions/bindings/nccl_m2n_linux.pyx:34-60]().

Sources: [python/README.md:63-74](), [python/setup.py:21-45](), [python/nccl/_extensions/_runtime.py:18-32](), [python/nccl/_extensions/bindings/nccl_m2n_linux.pyx:34-60]()

---

## Facades for EP and M2N

The package exposes high-level Pythonic wrappers over the underlying C/C++ native functions:

- **`nccl.ep`**: Provides classes for `Group`, `GroupConfig`, `Handle`, `Tensor`, and quantization enums [python/nccl/ep/group.py:40-145](). It handles handle lifecycles (init, update, import) and active-mask fault tolerance mechanisms [python/README.md:79-155](). For details, see [nccl.ep Python Facade](#4.1).
- **`nccl.m2n`**: Provides Python objects for meshes, placements, distributed tensors, configurations, and the `reshard` API alongside JAX examples [python/README.md:22](). For details, see [nccl.m2n Python Facade](#4.2).
- **Cython Bindings & Build Assets**: Manages the generated `.pxd`/`.pyx` compilation layers, template configurations, and package manifests [python/README.md:156-159](). For details, see [Cython Bindings and Build Assets](#4.3).

Sources: [python/README.md:21-23](), [python/README.md:79-155](), [python/nccl/ep/group.py:40-145]()

---

# Page: nccl.ep Python Facade

# nccl.ep Python Facade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/README.md](python/README.md)
- [python/nccl/ep/__init__.py](python/nccl/ep/__init__.py)
- [python/nccl/ep/allocator.py](python/nccl/ep/allocator.py)
- [python/nccl/ep/enums.py](python/nccl/ep/enums.py)
- [python/nccl/ep/group.py](python/nccl/ep/group.py)
- [python/nccl/ep/handle.py](python/nccl/ep/handle.py)
- [python/tests/test_api_parity.py](python/tests/test_api_parity.py)

</details>



## Purpose and Scope

The `nccl.ep` module provides a Pythonic wrapper layer over the low-level Cython bindings (`nccl._extensions.bindings.nccl_ep`), exposing the Expert Parallelism (EP) library capabilities (`libnccl_ep.so`) to Python workflows. It handles object-oriented lifecycles, structured configurations via dataclasses, memory allocator management through `ctypes`, active-mask fault tolerance workflows, and fine-grained handle management (split and imported handle states) for CUDA graph capture and zero-copy routing.

Sources: [python/README.md:1-159](), [python/nccl/ep/__init__.py:1-110]()

---

## Core Classes and Enumerations

The Python facade organizes EP primitives into strongly typed classes and enumerations that map directly to the underlying C structures (`ncclEpGroupConfig_t`, `ncclEpHandleConfig_t`, `ncclEpHandleState_t`, etc.).

### Enums and Configurations
- **`Algorithm`**: Selects between `LOW_LATENCY` (0) and `HIGH_THROUGHPUT` (1) algorithms [python/nccl/ep/enums.py:31-43]().
- **`Layout`**: Defines receive buffer layouts: `UNSET`, `EXPERT_MAJOR`, `RANK_MAJOR`, and `FLAT` [python/nccl/ep/enums.py:45-78]().
- **`GroupConfig`**: A dataclass mirroring `ncclEpGroupConfig_t` containing global execution parameters such as `num_experts`, `max_dispatch_tokens_per_rank`, `max_token_bytes`, and hardware allocation knobs (`num_qp_per_rank`, `dispatch_num_sms`, `combine_num_sms`) [python/nccl/ep/group.py:40-140]().
- **`HandleConfig` & `HandleState`**: Configure per-step routing execution and host metadata required when importing a pre-allocated/serialized HT handle buffer [python/nccl/ep/handle.py:50-87]().

```mermaid
graph TD
    A["GroupConfig"] -->|configures| B["Group"]
    C["Communicator"] -->|wraps| B
    D["HandleConfig"] -->|configures| E["Handle"]
    F["HandleState"] -->|suppliesMetadata| E
    G["AllocConfig"] -->|hooksAllocator| B

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Object Relationships and Configuration Mappings in `nccl.ep`.*

Sources: [python/nccl/ep/group.py:40-140](), [python/nccl/ep/handle.py:50-87](), [python/nccl/ep/enums.py:31-195]()

### Allocator Integration (`AllocConfig`)
Custom memory allocators are integrated via `AllocConfig`, which accepts machine-code stub addresses for custom allocation and deallocation routines (`ncclEpAllocFn_t`, `ncclEpFreeFn_t`) wrapped via `ctypes.CFUNCTYPE` (`AllocFn` and `FreeFn`) [python/nccl/ep/allocator.py:70-104](). 

```mermaid
graph TD
    A["AllocFn"] -->|wrapsPythonCallback| B["AllocConfig"]
    C["FreeFn"] -->|wrapsPythonCallback| B
    B -->|passedTo| D["GroupConfig"]
    D -->|allocatedVia| E["Group.create"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Custom Allocator Architecture using `AllocConfig` and `ctypes`.*

Sources: [python/nccl/ep/allocator.py:70-104]()

---

## Handle Lifecycle: Init, Update, and Import

While `Group.create_handle()` serves as the fused default route, the facade exposes split and imported-handle C APIs. These enable applications to allocate routing memory prior to CUDA graph capture or restore a pre-prepared HT routing buffer.

### Split Handle Workflow
1. **Size Query**: Compute memory requirements using `Group.handle_mem_size()`.
2. **Allocation**: Allocate a device tensor (`Tensor`) of the required byte size.
3. **Initialization**: Invoke `Group.init_handle()` using the layout, configuration, and preallocated memory tensor.
4. **Update**: Populate routing maps using `Handle.update()` with `topk_idx`, `layout_info`, and execution streams [python/README.md:87-112]().
5. **Import**: Restore a prepared HT handle buffer via `Group.import_handle()` with a `HandleState` descriptor [python/README.md:102-112]().

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Group as "Group"
    participant Handle as "Handle"

    App->>Group: "handle_mem_size(Layout.EXPERT_MAJOR, ...)"
    Group-->>App: "num_bytes"
    App->>Group: "init_handle(Layout.EXPERT_MAJOR, handle_mem=tensor)"
    Group-->>Handle: "returns Handle instance"
    App->>Handle: "update(topk_idx, layout_info, stream)"
    Note over App,Handle: "Alternative: import_handle() with HandleState"

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Split Handle Lifecycle Sequence.*

Sources: [python/README.md:79-112](), [python/nccl/ep/group.py:1-393](), [python/nccl/ep/handle.py:1-596]()

---

## Active-Mask Fault Tolerance and Mask APIs

For Low-Latency (LL) groups, active-mask fault tolerance can be activated by setting `GroupConfig(enable_mask=True)` [python/README.md:121-144](). This allocates a per-rank mask buffer that allows remote ranks timing out during dispatch or combine operations to be skipped gracefully rather than triggering a GPU trap.

### Mask Control Methods
- **`Group.mask_query()`**: Fills a preallocated `ep.Tensor` over device memory (`int32[num_ranks]`) with current mask statuses without synchronizing or blocking graph capture [python/README.md:128-130]().
- **`Group.mask_update()`**: Updates active ranks from CPU host arrays (`1` = active, `0` = masked) [python/README.md:132-135]().
- **`Group.get_async_error()`**: Polls the host-visible error flag (e.g. `1` if a rank timed out) without GPU synchronization [python/README.md:137]().
- **`Group.mask_clean()`**: Collective operation called by surviving ranks to reset RDMA buffers and re-admit delayed ranks [python/README.md:139-142]().
- **`Group.error_clear()`**: Clears the asynchronous timeout flag [python/README.md:143]().

```mermaid
graph TD
    A["GroupConfig(enable_mask=True)"] -->|initializes| B["Group"]
    B -->|mask_query| C["Tensor(int32[num_ranks])"]
    B -->|mask_update| D["CPU NumPy Array"]
    B -->|get_async_error| E["Host Error Flag"]
    B -->|mask_clean| F["Collective RDMA Reset"]
    F -->|error_clear| G["Reset Timeout State"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 4: Active-Mask Fault Tolerance and Host Polling Data Flow.*

Sources: [python/README.md:121-155](), [python/nccl/ep/group.py:1-393]()

---

## API Parity and Validation Tests

To guarantee that the hand-written Python facade [python/nccl/ep/]() remains in exact synchronization with the generated low-level bindings (`nccl._extensions.bindings.nccl_ep`), CPU-only test suites are executed via `tests/test_api_parity.py` [python/tests/test_api_parity.py:1-191]().

The test suite validates:
1. **Enum Consistency**: Verifies that all public enum members in `nccl.ep.enums` match generated C binding values identically, accounting for explicit alias transformations [python/tests/test_api_parity.py:21-91]().
2. **Dataclass Synchronization**: Ensures every attribute field defined in facade dataclasses (`AllocConfig`, `GroupConfig`, `HandleConfig`, `HandleState`, `DispatchConfig`, `CombineConfig`, `LayoutInfo`, etc.) maps to a valid underlying low-level struct attribute [python/tests/test_api_parity.py:92-128]().
3. **Entry Point Completeness**: Asserts the presence of all required base functions (`get_version`, `create_group`, `init_handle`, `dispatch`, `combine`, `mask_query`, etc.) in `ep_bindings` [python/tests/test_api_parity.py:129-154]().

Sources: [python/tests/test_api_parity.py:1-191]()

---

# Page: nccl.m2n Python Facade

# nccl.m2n Python Facade

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ci/verify_m2n_package.sh](python/ci/verify_m2n_package.sh)
- [python/nccl/m2n/README.md](python/nccl/m2n/README.md)
- [python/nccl/m2n/__init__.py](python/nccl/m2n/__init__.py)
- [python/nccl/m2n/config.py](python/nccl/m2n/config.py)
- [python/nccl/m2n/examples/reshard_jax.py](python/nccl/m2n/examples/reshard_jax.py)
- [python/nccl/m2n/mesh.py](python/nccl/m2n/mesh.py)
- [python/nccl/m2n/placement.py](python/nccl/m2n/placement.py)
- [python/nccl/m2n/tensor.py](python/nccl/m2n/tensor.py)

</details>



## Purpose and Scope

The `nccl.m2n` package provides Python access to the NCCL M2N cross-group resharding library (`libnccl_m2n.so`). It wraps the underlying C API (`nccl_m2n.h`) while integrating with NCCL4Py communication primitives, PyTorch tensors, CUDA Array Interface (`__cuda_array_interface__`), and zero-copy raw pointers. 

This page details the Pythonic object wrappers (`Mesh`, `Replicate`, `Shard`, `Config`, `DistTensor`), the resharding invocation APIs (`reshard`, `reshard_with_window`), group management context managers, the JAX row-to-column weight transfer example, and the packaging verification pipeline.

Sources:
- `python/nccl/m2n/README.md:1-29` [python/nccl/m2n/README.md:1-29]()
- `python/nccl/m2n/__init__.py:1-57` [python/nccl/m2n/__init__.py:1-56]()

---

## Core Pythonic Objects: Mesh, Placements, Config, and DistTensor

The Python facade abstracts raw C structures into type-checked dataclasses and helper classes that translate high-level Python layouts into native bindings (`nccl._extensions.bindings.nccl_m2n`).

### Topology and Mesh (`Mesh`)
The `Mesh` class defines multi-dimensional process grids (supporting 1-D flat rank lists or 2-D nested rank grids up to `MESH_NDIMS` dimensions) [python/nccl/m2n/mesh.py:43-69](). A 1-D flat list maintains a padded Python view while emitting a native 1-D C descriptor [python/nccl/m2n/mesh.py:31-34]().
- `Mesh(dims, start_rank)`: Accepts rank dimension sequences and an initial world rank offset [python/nccl/m2n/mesh.py:55-69]().
- `Mesh.from_ranks(ranks)`: Validates row-major contiguous rank intervals from nested rank lists [python/nccl/m2n/mesh.py:71-82]().
- `Mesh.from_device_mesh(device_mesh)`: Extracts `.mesh` attributes from PyTorch/JAX device mesh objects [python/nccl/m2n/mesh.py:84-90]().

### Placement Helpers (`Replicate` and `Shard`)
Placements define how distributed tensors are partitioned or replicated across mesh axes [python/nccl/m2n/placement.py:6-23]().
- `Replicate()`: Replicates the tensor slice along a mesh dimension [python/nccl/m2n/placement.py:17-20]().
- `Shard(dim)`: Shards the tensor along tensor dimension `dim` on a mesh axis [python/nccl/m2n/placement.py:22-30]().
- `normalize_placements(placements)`: Converts heterogeneous placement specs (PyTorch/NCCL Replicate/Shard objects or integers) into normalized C integers (`REPLICATE` or encoded shard dimensions) [python/nccl/m2n/placement.py:61-66]().

### Configuration (`Config`)
The `Config` dataclass wraps `ncclM2nConfig_t` [python/nccl/m2n/config.py:6-24](). 
- `max_cta`: Controls maximum CTA count. Setting `max_cta=None` forwards `NCCL_M2N_CONFIG_UNDEF_INT` to allow library defaults or environment overrides (`NCCL_RESHARD_NUM_CTAS`) to take effect [python/nccl/m2n/config.py:22-27]().

### Distributed Tensor Descriptors (`DistTensor`)
`DistTensor` wraps `ncclDistTensor_t` [python/nccl/m2n/tensor.py:169-175](). It resolves buffer pointers and metadata from multiple sources:
- Raw integer device pointers (`int`) [python/nccl/m2n/tensor.py:117-120]()
- PyTorch tensors (`torch.Tensor` via `.data_ptr()`, shape, and contiguous check) [python/nccl/m2n/tensor.py:122-135]()
- CUDA Array Interface (`__cuda_array_interface__`) objects [python/nccl/m2n/tensor.py:137-155]()
- `None` (representing non-participating ranks on one side of the reshard) [python/nccl/m2n/tensor.py:114-116]()

```mermaid
graph TD
    PythonObjects["Python Facade Objects"] --> MeshClass["Mesh(dims, start_rank)"]
    PythonObjects --> PlacementClass["Replicate() / Shard(dim)"]
    PythonObjects --> ConfigClass["Config(max_cta)"]
    PythonObjects --> TensorClass["DistTensor(buffer, shape, dtype, mesh, placements)"]

    MeshClass --> BindingsMesh["_m2n_bindings.Mesh"]
    PlacementClass --> BindingsNorm["normalize_placements()"]
    ConfigClass --> BindingsConfig["_m2n_bindings.Config"]
    TensorClass --> BindingsTensor["_m2n_bindings.DistTensor"]

    BindingsMesh --> C_API["libnccl_m2n.so C ABI"]
    BindingsNorm --> C_API
    BindingsConfig --> C_API
    BindingsTensor --> C_API

    subclass PythonObjects [Python Space]
    subclass BindingsMesh [Binding Space]
    subclass C_API [C Library Space]
```
*Figure 1: Translation flow from Python facade objects to native C bindings.*

Sources:
- `python/nccl/m2n/config.py:1-39` [python/nccl/m2n/config.py:1-39]()
- `python/nccl/m2n/mesh.py:1-103` [python/nccl/m2n/mesh.py:1-102]()
- `python/nccl/m2n/placement.py:1-68` [python/nccl/m2n/placement.py:1-68]()
- `python/nccl/m2n/tensor.py:1-191` [python/nccl/m2n/tensor.py:1-191]()

---

## Reshard API and Group Execution

The primary entry points for executing cross-group resharding operations are exposed in `nccl.m2n`:
- `reshard(...)`: Staging-backed reshard operation [python/nccl/m2n/README.md:9-9]()
- `reshard_with_window(...)`: Compatibility alias that accepts a user window parameter (though providing one does not guarantee zero-copy execution) [python/nccl/m2n/README.md:10-11]()

### Grouped Submissions
To batch multiple reshard calls, the package provides context managers and explicit lifecycle functions:
- `with m2n.init() as handle:`: Initializes an M2N handle [python/nccl/m2n/README.md:97-97]()
- `with m2n.group():`: Context manager that automatically handles group startup, execution, completion (`group_end()`), and failure cleanup (`group_abort()`) [python/nccl/m2n/README.md:85-90]()
- Low-level explicit control functions: `group_start()`, `group_end()`, and `group_abort()` [python/nccl/m2n/__init__.py:20-23]()

```python
import nccl.m2n as m2n

with m2n.init() as handle:
    with m2n.group():
        handle.reshard(comm, src0, dst0, stream=stream)
        handle.reshard(comm, src1, dst1, stream=stream)
    stream.synchronize()
```

Sources:
- `python/nccl/m2n/README.md:1-28,83-120` [python/nccl/m2n/README.md:1-28,83-120]()
- `python/nccl/m2n/__init__.py:14-35` [python/nccl/m2n/__init__.py:14-35]()

---

## JAX Interoperability and Example Workflow

The package includes an end-to-end example (`reshard_jax.py`) demonstrating a BF16 weight transfer from row sharding to column sharding across distinct source and destination rank sets [python/nccl/m2n/examples/reshard_jax.py:1-134]().

### Workflow Execution Steps
1. **Process Spawning**: The launcher starts one local Python process per rank spanning both source and destination groups [python/nccl/m2n/README.md:124-128]().
2. **Communicator Bootstrap**: Each worker establishes an independent `nccl.Communicator` using a shared unique ID [python/nccl/m2n/examples/reshard_jax.py:141-145]().
3. **JAX Distributed Init**: `jax.distributed.initialize()` binds each process to its designated local CUDA device [python/nccl/m2n/examples/reshard_jax.py:156-161]().
4. **Buffer Exchange**: Source ranks prepare expected sharded weight data, while destination ranks allocate mutable destination buffers (`Ref`) [python/nccl/m2n/README.md:126-127]().
5. **Eager Interop Reshard**: Raw device pointers are passed to M2N with explicit CUDA stream synchronization, bypassing JAX's internal execution graph model [python/nccl/m2n/README.md:131-134]().

```mermaid
graph TD
    Launcher["reshard_jax.py Launcher"] --> Spawn["Spawn Worker Processes"]
    Spawn --> WorkerRank["_run_worker(rank)"]
    
    WorkerRank --> InitNCCL["nccl.Communicator.init()"]
    WorkerRank --> InitJAX["jax.distributed.initialize()"]
    
    InitNCCL --> SetupBuffers["Prepare Sharded Buffers"]
    InitJAX --> SetupBuffers
    
    SetupBuffers --> ExecuteReshard["m2n.reshard(src, dst, comm, ...)"]
    ExecuteReshard --> SyncStream["Stream Synchronization"]
    SyncStream --> Validate["_validate_destination()"]

    subclass Launcher [Python CLI Space]
    subclass WorkerRank [Worker Process Space]
    subclass ExecuteReshard [M2N Binding Space]
```
*Figure 2: Execution flow of the JAX reshard interoperability sample.*

Sources:
- `python/nccl/m2n/README.md:121-149` [python/nccl/m2n/README.md:121-149]()
- `python/nccl/m2n/examples/reshard_jax.py:1-194` [python/nccl/m2n/examples/reshard_jax.py:1-194]()

---

## Packaging Verification and Native Library Resolution

### Packaging Verification Script (`verify_m2n_package.sh`)
The CI script `python/ci/verify_m2n_package.sh` validates the public wheel packaging boundary [python/ci/verify_m2n_package.sh:5-7]():
- Copies pre-built native libraries (`libnccl_m2n.so`) and headers (`nccl_m2n.h`) into the package source tree [python/ci/verify_m2n_package.sh:45-47]()
- Bootstraps `uv` into an isolated virtual environment to build both wheel (`.whl`) and source distribution (`.sdist`) artifacts [python/ci/verify_m2n_package.sh:55-66]()
- Inspects wheel zip contents to verify inclusion of native artifacts and metadata (`Provides-Extra: bench`) [python/ci/verify_m2n_package.sh:73-88]()
- Confirms that source distributions do not contain compiled shared objects (`.so`) [python/ci/verify_m2n_package.sh:91-94]()
- Installs the built wheel with benchmark extras and executes smoke tests and help CLI commands [python/ci/verify_m2n_package.sh:96-103]()

### Native Library Loading Fallbacks
The M2N loader resolves `libnccl_m2n.so` using the following search order:
1. `NCCL_M2N_LIBRARY` environment variable [python/nccl/m2n/README.md:161-162]()
2. Bundled wheel path (`nccl/m2n/lib/cu12` or `lib/cu13` based on active `cuda.bindings` major version) [python/nccl/m2n/README.md:162-165]()
3. Fallbacks to `NCCL_M2N_HOME`, Conda environments, CUDA paths, and system SONAME lookups [python/nccl/m2n/README.md:165-166]()

Sources:
- `python/ci/verify_m2n_package.sh:1-104` [python/ci/verify_m2n_package.sh:1-103]()
- `python/nccl/m2n/README.md:161-167` [python/nccl/m2n/README.md:161-166]()

---

# Page: Cython Bindings and Build Assets

# Cython Bindings and Build Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/MANIFEST.in](python/MANIFEST.in)
- [python/build_assets/README.md](python/build_assets/README.md)
- [python/build_assets/cybind/configs/nccl_ep.cybind.yaml](python/build_assets/cybind/configs/nccl_ep.cybind.yaml)
- [python/build_assets/cybind/configs/nccl_m2n.cybind.yaml](python/build_assets/cybind/configs/nccl_m2n.cybind.yaml)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/__init__.py](python/build_assets/cybind/templates/nccl/_extensions/bindings/__init__.py)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/__init__.py](python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/__init__.py)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/nccl_ep.pxd](python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/nccl_ep.pxd)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx](python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/nccl_m2n.pxd](python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/nccl_m2n.pxd)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/nccl_m2n_linux.pyx](python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/nccl_m2n_linux.pyx)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/utils.pxd](python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/utils.pxd)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/utils.pyx](python/build_assets/cybind/templates/nccl/_extensions/bindings/_internal/utils.pyx)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/nccl_m2n.pxd](python/build_assets/cybind/templates/nccl/_extensions/bindings/nccl_m2n.pxd)
- [python/build_assets/cybind/templates/nccl/_extensions/bindings/nccl_m2n.pyx](python/build_assets/cybind/templates/nccl/_extensions/bindings/nccl_m2n.pyx)
- [python/build_assets/generate_cython.py](python/build_assets/generate_cython.py)
- [python/nccl/_extensions/_runtime.py](python/nccl/_extensions/_runtime.py)
- [python/nccl/_extensions/_version.py](python/nccl/_extensions/_version.py)
- [python/nccl/_extensions/bindings/_internal/nccl_ep.pxd](python/nccl/_extensions/bindings/_internal/nccl_ep.pxd)
- [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx](python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx)
- [python/nccl/_extensions/bindings/_internal/nccl_m2n.pxd](python/nccl/_extensions/bindings/_internal/nccl_m2n.pxd)
- [python/nccl/_extensions/bindings/_internal/nccl_m2n_linux.pyx](python/nccl/_extensions/bindings/_internal/nccl_m2n_linux.pyx)
- [python/nccl/_extensions/bindings/_internal/utils.pxd](python/nccl/_extensions/bindings/_internal/utils.pxd)
- [python/nccl/_extensions/bindings/cynccl_ep.pxd](python/nccl/_extensions/bindings/cynccl_ep.pxd)
- [python/nccl/_extensions/bindings/cynccl_ep.pyx](python/nccl/_extensions/bindings/cynccl_ep.pyx)
- [python/nccl/_extensions/bindings/cynccl_m2n.pxd](python/nccl/_extensions/bindings/cynccl_m2n.pxd)
- [python/nccl/_extensions/bindings/cynccl_m2n.pyx](python/nccl/_extensions/bindings/cynccl_m2n.pyx)
- [python/nccl/_extensions/bindings/nccl_ep.pxd](python/nccl/_extensions/bindings/nccl_ep.pxd)
- [python/nccl/_extensions/bindings/nccl_ep.pyx](python/nccl/_extensions/bindings/nccl_ep.pyx)
- [python/nccl/_extensions/bindings/nccl_m2n.pxd](python/nccl/_extensions/bindings/nccl_m2n.pxd)
- [python/nccl/_extensions/bindings/nccl_m2n.pyx](python/nccl/_extensions/bindings/nccl_m2n.pyx)
- [python/nccl/m2n/api.py](python/nccl/m2n/api.py)
- [python/setup.py](python/setup.py)

</details>



This section details the Cython binding generation subsystem, multi-tier binding architectures for `nccl_ep` and `nccl_m2n`, dynamic runtime library loading, and build/packaging infrastructure (`setup.py` and `MANIFEST.in`).

---

## 1. Cython Generation Subsystem and Templates (`cybind`)

The Python namespace `nccl._extensions.bindings` relies on automatically generated Cython layers (`.pxd` and `.pyx`) rather than hand-written wrappers. These are compiled from templates using YAML configuration files via the internal `cybind` tooling [python/setup.py:73-89]().

The codebase divides bindings into three discrete compilation units per library (`nccl_ep` and `nccl_m2n`):
1. **Public Facade** (`nccl_ep.pyx` / `nccl_m2n.pyx`): Exposes Python-friendly classes (e.g., `Tensor`, `Mesh`) and `cpdef` functions backed by memory buffers and NumPy integration [python/nccl/_extensions/bindings/nccl_ep.pyx:109-178](), [python/nccl/_extensions/bindings/nccl_m2n.pyx:91-114]().
2. **Low-level C API Declarations** (`cynccl_ep.pxd` / `cynccl_m2n.pxd`): Declares external structs, enums, and native C function signatures [python/nccl/_extensions/bindings/cynccl_ep.pxd:24-208](), [python/nccl/_extensions/bindings/cynccl_m2n.pxd:16-88]().
3. **Internal Loader / Dispatcher** (`_internal/nccl_ep_linux.pyx` / `_internal/nccl_m2n_linux.pyx`): Implements dynamic loading via `dlopen`/`dlsym` and thread-safe function pointer resolution [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:42-185]().

### Diagram: Binding Architecture and Code Entity Mapping

```mermaid
graph TD
    subgraph "Python Namespace Space"
        PY_FACADE["nccl.ep.Tensor / nccl.m2n.Mesh"]
    end

    subgraph "Cython Translation Space"
        CY_PUBLIC["nccl_ep.pyx\npython/nccl/_extensions/bindings/nccl_ep.pyx"]
        CY_DECL["cynccl_ep.pxd\npython/nccl/_extensions/bindings/cynccl_ep.pxd"]
        CY_INT["_internal/nccl_ep_linux.pyx\npython/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx"]
    end

    subgraph "Native Runtime Space"
        DL["dlsym / dlopen"]
        SO["libnccl_ep.so.0"]
    end

    PY_FACADE --> CY_PUBLIC
    CY_PUBLIC --> CY_DECL
    CY_PUBLIC --> CY_INT
    CY_INT --> DL
    DL --> SO

    classDef default font-family:monospace;
```

*Sources: [python/nccl/_extensions/bindings/nccl_ep.pyx:109-178](), [python/nccl/_extensions/bindings/cynccl_ep.pxd:24-208](), [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:42-185]()*, setup.py:73-89

---

## 2. Generated Binding Layers (`nccl_ep` & `nccl_m2n`)

The generated layers provide zero-copy conversions between Python buffer-protocol objects (such as NumPy arrays) and native C structures (`ncclEpTensor_t`, `ncclMesh_t`, `ncclDistTensor_t`).

### Plain Old Data (POD) and Memory Views
- **`Tensor` (`nccl_ep`)**: Manages `ncclEpTensor_t` lifecycle, wrapping pointers with `__getbuffer__` and `__setitem__` to allow direct interaction with device pointers or NumPy arrays [python/nccl/_extensions/bindings/nccl_ep.pyx:109-178]().
- **`Mesh` (`nccl_m2n`)**: Manages `ncclMesh_t` instances, validating shape dimensions against `NCCL_RESHARD_MAX_MESH_DIMS` and initializing API versioning constants (`NCCL_M2N_API_VERSION`) [python/nccl/_extensions/bindings/cynccl_m2n.pxd:16-36](), [python/nccl/_extensions/bindings/nccl_m2n.pyx:91-114]().

### Sources: [python/nccl/_extensions/bindings/nccl_ep.pyx:109-178](), [python/nccl/_extensions/bindings/cynccl_m2n.pxd:16-36](), [python/nccl/_extensions/bindings/nccl_m2n.pyx:91-114]()

---

## 3. Runtime Library Loading and Versioning

Native libraries (`libnccl_ep.so.0` and `libnccl_m2n.so`) are dynamically loaded at runtime rather than linked at compile time. This allows wheels to ship without hard dependencies on specific CUDA driver versions.

### Dynamic Symbol Resolution (`dlsym`)
When a native function is first invoked, `_init_nccl_ep()` checks a global initialization flag (`_cyb___py_nccl_ep_init`) under a thread lock (`_cyb_symbol_lock`) [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:48-52](), [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:143-147](). Symbols are initially resolved from `RTLD_DEFAULT`. If missing, `load_library()` opens the shared object explicitly [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:149-155]().

### Library Search Path Resolution
The helper `_resolve_library_path()` searches for the shared object in a specific fallback order [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:86-112]():
1. **Bundled Package Path**: Checked via `bundled_library("nccl_ep")` inside the installed wheel structure [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:88-89](), [python/nccl/_extensions/_runtime.py:26-32]().
2. **Conda Prefix**: `CONDA_PREFIX/lib` or `CONDA_PREFIX/lib64` [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:92-98]().
3. **CUDA Home/Path**: `CUDA_HOME/lib64` or `CUDA_PATH/lib64` [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:100-107]().
4. **SONAME Fallback**: Plain `libnccl_ep.so` relying on system dynamic linker search paths (`LD_LIBRARY_PATH`, `/etc/ld.so.cache`) [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:109-112]().

### Diagram: Runtime Library Resolution Flow

```mermaid
graph TD
    START["Call Native API Function"] --> CHECK_INIT{"Is Initialized?\n_cyb___py_nccl_ep_init"}
    CHECK_INIT -- Yes --> EXEC["Execute Native Function Pointer"]
    CHECK_INIT -- No --> LOCK["Acquire _cyb_symbol_lock"]
    
    LOCK --> TRY_DEFAULT["_cyb_dlsym(RTLD_DEFAULT, symbol)"]
    TRY_DEFAULT --> FOUND_DEFAULT{"Found?"}
    FOUND_DEFAULT -- Yes --> CACHE["Cache Function Pointer"]
    FOUND_DEFAULT -- No --> RESOLVE_PATH["Call _resolve_library_path()"]

    RESOLVE_PATH --> P1["1. bundled_library()"]
    RESOLVE_PATH --> P2["2. CONDA_PREFIX/lib"]
    RESOLVE_PATH --> P3["3. CUDA_HOME/lib64"]
    RESOLVE_PATH --> P4["4. SONAME 'libnccl_ep.so'"]

    P1 --> DLOPEN["dlopen() & dlsym()"]
    P2 --> DLOPEN
    P3 --> DLOPEN
    P4 --> DLOPEN

    DLOPEN --> CACHE
    CACHE --> EXEC

    classDef default font-family:monospace;
```

*Sources: [python/nccl/_extensions/bindings/_internal/nccl_ep_linux.pyx:42-185](), [python/nccl/_extensions/_runtime.py:26-32]()*, nccl_ep_linux.pyx:86-112

---

## 4. Build and Packaging Infrastructure (`setup.py` & `MANIFEST.in`)

The `python/setup.py` script builds the Cython extension modules and verifies that required native libraries are present or properly staged [python/setup.py:10-45]().

### Extension Configuration
`libname_extensions()` constructs three separate `Extension` targets for each library (`nccl_ep` and `nccl_m2n`) [python/setup.py:73-89]():
- **Public Module**: `nccl._extensions.bindings.nccl_ep`
- **Cython Wrapper Module**: `nccl._extensions.bindings.cynccl_ep`
- **Internal Linux Loader**: `nccl._extensions.bindings._internal.nccl_ep`

Extensions are compiled with C++14 support (`-std=c++14`) and link against `dl` for dynamic loading [python/setup.py:62-70](). The `cythonize` call enables `embedsignature`, `show_performance_hints`, and `freethreading_compatible` flags under language level 3 [python/setup.py:103-112]().

### Source Distribution (`sdist`) and Manifest Rules
The `python/MANIFEST.in` file controls packaging rules for source distributions:
- Includes portable sources (`.py`, `.pxd`, `.pyx`) recursively [python/MANIFEST.in:4]()
- Prunes pre-built native libraries (`lib/`) and installed headers (`include/`) from `nccl/ep` and `nccl/m2n` to ensure wheels are built against target environments [python/MANIFEST.in:8-11]()
- Excludes local build artefacts, shared objects (`.so`), and generated C++ files (`.cpp`) [python/MANIFEST.in:12-15]()

### Sources: [python/setup.py:10-118](), [python/MANIFEST.in:1-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nccl_ep/README.md](nccl_ep/README.md)
- [nccl_ep/device/ht_ep.cuh](nccl_ep/device/ht_ep.cuh)
- [nccl_ep/device/ht_ep_adapter.cu](nccl_ep/device/ht_ep_adapter.cu)
- [nccl_ep/device/ht_ep_adapter.cuh](nccl_ep/device/ht_ep_adapter.cuh)
- [nccl_ep/device/ht_ep_configs.cuh](nccl_ep/device/ht_ep_configs.cuh)
- [nccl_ep/device/jit/ht_combine_jit.cuh](nccl_ep/device/jit/ht_combine_jit.cuh)
- [nccl_ep/device/jit/ht_dispatch_jit.cuh](nccl_ep/device/jit/ht_dispatch_jit.cuh)
- [nccl_ep/device/jit/ll_dispatch_jit.cuh](nccl_ep/device/jit/ll_dispatch_jit.cuh)
- [nccl_ep/device/ll_ep.cuh](nccl_ep/device/ll_ep.cuh)
- [nccl_ep/include/common.hpp](nccl_ep/include/common.hpp)
- [nccl_ep/nccl_ep_env.cc](nccl_ep/nccl_ep_env.cc)
- [nccl_ep/nccl_ep_env.h](nccl_ep/nccl_ep_env.h)
- [nccl_ep/tests/test_quantization_recipe.cu](nccl_ep/tests/test_quantization_recipe.cu)
- [nccl_m2n/src/m2n_init.cc](nccl_m2n/src/m2n_init.cc)
- [nccl_m2n/src/nccl_m2n.h](nccl_m2n/src/nccl_m2n.h)
- [nccl_m2n/src/reshard_cache.cc](nccl_m2n/src/reshard_cache.cc)
- [nccl_m2n/src/reshard_call_setup.h](nccl_m2n/src/reshard_call_setup.h)
- [python/README.md](python/README.md)
- [python/nccl/ep/group.py](python/nccl/ep/group.py)
- [python/tests/test_api_parity.py](python/tests/test_api_parity.py)

</details>



This page serves as the comprehensive technical glossary for the `nccl-extensions` codebase (`nccl_ep` for Expert Parallelism and `nccl_m2n` for cross-group resharding). It defines the domain-specific jargon, architectural concepts, communication protocols, memory layout strategies, and runtime features used throughout the repository, tying each term directly to its code implementation and files.

---

## Term Definitions

### EP (Expert Parallelism)
A form of distributed parallelism for Mixture-of-Experts (MoE) models where different transformer layers' expert networks are distributed across multiple GPUs. Tokens from a batch are dynamically routed to the ranks hosting their selected top-$k$ experts.
* **Code pointers:** `nccl_ep/README.md:1-142` [nccl_ep/README.md:1-142](), `nccl_ep/device/ht_ep.cuh:1-163` [nccl_ep/device/ht_ep.cuh:1-163]()

### MoE (Mixture of Experts)
A neural network architecture layer where the feed-forward network (FFN) is replaced by a sparse router and multiple "expert" subnetworks. Only a subset of experts ($K$ out of $N$) process each token.
* **Code pointers:** `nccl_ep/README.md:1-142` [nccl_ep/README.md:1-142]()

### HT (High-Throughput Path)
An execution pathway optimized for training and large-batch inference prefilling. It uses hierarchical communication structures, leveraging NVLink for intra-node aggregation and RDMA for inter-node transport.
* **Code pointers:** `nccl_ep/README.md:57-64` [nccl_ep/README.md:57-64](), `nccl_ep/device/jit/ht_dispatch_jit.cuh:1-165` [nccl_ep/device/jit/ht_dispatch_jit.cuh:1-165]()

### LL (Low-Latency Path)
An execution pathway optimized for small-batch inference where latency is critical. It bypasses hierarchical aggregation in favor of direct point-to-point all-to-all communication across expert ranks.
* **Code pointers:** `nccl_ep/README.md:57-64` [nccl_ep/README.md:57-64](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:1-153` [nccl_ep/device/jit/ll_dispatch_jit.cuh:1-153]()

### LSA (Load-Store Accessible)
Communication primitives that rely on direct GPU load and store operations (such as via NVLink peer-to-peer memory mapping), eliminating CPU involvement and software queue overhead in the critical path.
* **Code pointers:** `nccl_ep/README.md:63-64` [nccl_ep/README.md:63-64](), `nccl_ep/device/ll/ll_lsa_primitives.cuh`

### GIN (GPU-Initiated Networking)
Networking operations initiated directly from the GPU (using instructions like `put`/`signal` over RDMA fabrics) without host CPU intervention.
* **Code pointers:** `nccl_ep/README.md:63-64` [nccl_ep/README.md:63-64](), `nccl_ep/device/ll/ll_gin.cuh`

### RDMA Rail
A dedicated physical network interface card (NIC) or link path used for remote direct memory access across nodes in a cluster.
* **Code pointers:** `nccl_ep/device/ht_ep_adapter.cuh:37-40` [nccl_ep/device/ht_ep_adapter.cuh:37-40]()

### TMA (Tensor Memory Accelerator)
A hardware engine found on NVIDIA Hopper and newer architectures that enables asynchronous bulk data transfers between global memory and shared memory with multi-dimensional tensor layout formatting.
* **Code pointers:** `nccl_ep/device/ht_ep.cuh:73-130` [nccl_ep/device/ht_ep.cuh:73-130](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:84-91` [nccl_ep/device/jit/ll_dispatch_jit.cuh:84-91]()

### mbarrier (hardware managed barrier)
A hardware-accelerated synchronization object in CUDA used in conjunction with TMA transfers to track asynchronous transaction arrivals and coordinate consumer/producer warp pipelines in shared memory.
* **Code pointers:** `nccl_ep/device/ht_ep.cuh:80-117` [nccl_ep/device/ht_ep.cuh:80-117]()

### CFT (Counted Fabric Transport)
An opt-in fabric transport protocol utilizing Blackwell+ architecture and driver features to manage counted payload transfers and guarantees within an NVLink domain.
* **Code pointers:** `nccl_ep/nccl_ep_env.h:93-100` [nccl_ep/nccl_ep_env.h:93-100](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:39-44` [nccl_ep/device/jit/ll_dispatch_jit.cuh:39-44]()

### AFD (Asynchronous Flow Disaggregation / Attention-Feedforward Decoupling)
An architectural configuration that decouples attention ranks from expert (feedforward) ranks, allowing asymmetric workload distribution where specialized ranks handle token generation versus expert execution.
* **Code pointers:** `nccl_ep/device/ll_ep.cuh:45-51` [nccl_ep/device/ll_ep.cuh:45-51]()

### LERM
Low-latency execution and routing mechanisms that optimize token-to-expert mapping metadata exchanges.

### EM / RM / FLAT Layouts
Data ordering conventions for tokens and metadata:
* **EM (Expert Major):** Tokens are grouped contiguously by their target expert.
* **RM (Rank Major):** Tokens are grouped contiguously by their destination rank.
* **FLAT:** A flattened rank-level layout sequence without expert padding boundaries.
* **Code pointers:** `nccl_ep/device/ht_ep_adapter.cuh:107-125` [nccl_ep/device/ht_ep_adapter.cuh:107-125](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:32-48` [nccl_ep/device/jit/ll_dispatch_jit.cuh:32-48]()

### Eager Mode
An execution mode where receive buffer allocation sizing is dynamically determined per routing pass rather than pre-allocated to maximum static limits.
* **Code pointers:** `nccl_ep/README.md:45` [nccl_ep/README.md:45]()

### Zero-Copy
An optimization strategy where dispatch and combine operations write directly into caller-provided peer buffers or window regions, avoiding staging buffers or internal copy overhead.
* **Code pointers:** `nccl_ep/README.md:43` [nccl_ep/README.md:43](), `nccl_ep/device/ll_ep.cuh:107-110` [nccl_ep/device/ll_ep.cuh:107-110]()

### Elastic Buffers
Receive buffers backed jointly by GPU and CPU memory spaces to handle memory pressure and overflow safely.
* **Code pointers:** `nccl_ep/README.md:33,49` [nccl_ep/README.md:33,49]()

### Overflow Policy
The rule governing behavior when incoming tokens exceed receive buffer capacity (e.g., dropping excess tokens via trap mechanisms vs. retaining them).
* **Code pointers:** `nccl_ep/README.md:44` [nccl_ep/README.md:44]()

### Quantization Recipes (`NONE`, `FWD`, `DS_FP8E3M4`, `NVFP4`, `MXFP8`)
Compression and formatting configurations applied to token payloads and scaling factors during dispatch and combine:
* `NONE`: Unquantized raw data.
* `FWD`: Forward scaling factors passed alongside.
* `DS_FP8E3M4`: DeepSeek FP8 format.
* `NVFP4` / `MXFP8`: Block-scaled FP4/FP8 micro-scaling formats.
* **Code pointers:** `nccl_ep/README.md:42` [nccl_ep/README.md:42](), `nccl_ep/include/common.hpp:121-148` [nccl_ep/include/common.hpp:121-148](), `nccl_ep/tests/test_quantization_recipe.cu:125-136` [nccl_ep/tests/test_quantization_recipe.cu:125-136]()

### JIT (Just-In-Time Compilation)
Runtime specialization subsystem that compiles custom CUDA kernel variants using `nvcc` based on runtime dimensions like hidden size, token dtype, and warp layouts.
* **Code pointers:** `nccl_ep/README.md:41` [nccl_ep/README.md:41](), `nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159` [nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:106-153` [nccl_ep/device/jit/ll_dispatch_jit.cuh:106-153]()

### Device Glue
The runtime header files and glue infrastructure binding host parameters into device-compatible kernel parameter structs.
* **Code pointers:** `nccl_ep/device/ht_ep_adapter.cuh:1-133` [nccl_ep/device/ht_ep_adapter.cuh:1-133]()

### M2N (Many-to-Many Resharding Library)
A separate library (`libnccl_m2n`) within `nccl-extensions` designed for cross-group tensor resharding across different communicator meshes.
* **Code pointers:** `nccl_m2n/src/nccl_m2n.h`

### Reshard
The operation of redistributing distributed tensors across different logical process meshes or layout geometries.
* **Code pointers:** `nccl_m2n/src/nccl_m2n.h`

### Mesh
A topological grid abstraction defining the dimensions and rank coordinates for M2N reshard operations.
* **Code pointers:** `nccl_m2n/src/nccl_m2n.h`

### Placement
The specific layout mapping specifying how tensor shards are assigned to ranks within a mesh.
* **Code pointers:** `nccl_m2n/src/nccl_m2n.h`

### Staging / Pack Transports
Intermediate memory buffers and transport routines used to pack, unpack, and route non-contiguous tensor segments during resharding.
* **Code pointers:** `nccl_m2n/src/m2n_init.cc`

### User Window
A memory window registered by the application that allows direct remote access via transport layers without intermediate copying.
* **Code pointers:** `nccl_ep/device/ll_ep.cuh:107-110` [nccl_ep/device/ll_ep.cuh:107-110]()

### SONAME
The shared object name used for versioning shared libraries (e.g., `libnccl_ep.so`, `libnccl_m2n.so`).

### cybind
A template and codegen tool used to generate Cython binding layers (`.pxd`/`.pyx`) from C/C++ APIs for Python integration.
* **Code pointers:** `python/README.md`

---

## Architectural Mapping: Glossary to Code Entities

The following diagrams bridge the natural language definitions of core glossary components to their concrete implementation classes and compilation entry points in the codebase.

### Diagram 1: EP Execution Paths & Code Entities

```mermaid
graph TD
    A[""User Dispatch Call""] --> B[""ll_dispatch_select_algo""]
    B --> C[""LlDispatchAlgo::kDefault""]
    B --> D[""LlDispatchAlgo::k2SidedRmLsa""]
    B --> E[""LlDispatchAlgo::kCftRmLsa""]
    
    C --> F[""ll_dispatch_jit_source""]
    D --> F
    E --> F
    
    F --> G[""nccl_ep_jit_ll_dispatch_kernel""]
    
    subgraph "HT Path Components"
        H[""ht_ep::dispatch_kernel_impl""] --> I[""PullTmaStage""]
        J[""ht_ep::combine_kernel_impl""] --> K[""acc_prob_storage_t""]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
**Sources:** `nccl_ep/device/jit/ll_dispatch_jit.cuh:52-94` [nccl_ep/device/jit/ll_dispatch_jit.cuh:52-94](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:106-153` [nccl_ep/device/jit/ll_dispatch_jit.cuh:106-153](), `nccl_ep/device/ht_ep.cuh:75-139` [nccl_ep/device/ht_ep.cuh:75-139]()

### Diagram 2: Environment Config and JIT Subsystem

```mermaid
graph TD
    AA[""std::getenv""] --> BB[""nccl_ep_env_init""]
    BB --> CC[""ncclEpEnvConfig""]
    CC --> DD[""handle->group->env""]
    
    DD --> EE[""dispatch_jit_source""]
    EE --> FF[""kDispatchJitEntryName""]
    
    GG[""Quantization Recipes""] --> HH[""DispatchRecipeDeviceTypes""]
    HH --> II[""size_u8""]
    
    style AA fill:#fff,stroke:#000,stroke-width:1px
    style CC fill:#fff,stroke:#000,stroke-width:1px
    style FF fill:#fff,stroke:#000,stroke-width:1px
```
**Sources:** `nccl_ep/nccl_ep_env.cc:87-127` [nccl_ep/nccl_ep_env.cc:87-127](), `nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159` [nccl_ep/device/jit/ht_dispatch_jit.cuh:83-159](), `nccl_ep/include/common.hpp:156-198` [nccl_ep/include/common.hpp:156-198]()

---
## Summary Table of Key Concepts

| Term | Category | Primary Code File / Header | Core Role |
| :--- | :--- | :--- | :--- |
| **HT** | Algorithm | `nccl_ep/device/ht_ep.cuh` [nccl_ep/device/ht_ep.cuh:1-163]() | High-throughput hierarchical dispatch/combine |
| **LL** | Algorithm | `nccl_ep/device/ll_ep.cuh` [nccl_ep/device/ll_ep.cuh:1-35]() | Low-latency point-to-point dispatch/combine |
| **TMA** | Hardware | `nccl_ep/device/ht_ep.cuh` [nccl_ep/device/ht_ep.cuh:73-130]() | Asynchronous tensor memory bulk transfers |
| **CFT** | Fabric | `nccl_ep/nccl_ep_env.h` [nccl_ep/nccl_ep_env.h:93-98]() | Counted fabric transport optimization |
| **JIT** | Runtime | `nccl_ep/device/jit/ll_dispatch_jit.cuh` [nccl_ep/device/jit/ll_dispatch_jit.cuh:26-105]() | Runtime kernel specialization and compilation |
| **M2N** | Library | `nccl_m2n/src/nccl_m2n.h` | Cross-group resharding and mesh management |

**Sources:** `nccl_ep/README.md:57-64` [nccl_ep/README.md:57-64](), `nccl_ep/device/ht_ep.cuh:73-130` [nccl_ep/device/ht_ep.cuh:73-130](), `nccl_ep/device/jit/ll_dispatch_jit.cuh:26-105` [nccl_ep/device/jit/ll_dispatch_jit.cuh:26-105](), `nccl_ep/nccl_ep_env.h:93-98` [nccl_ep/nccl_ep_env.h:93-98]()