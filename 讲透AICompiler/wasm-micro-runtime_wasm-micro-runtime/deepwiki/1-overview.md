<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 1 Overview · fetched 2026-11-17 -->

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

