# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CITATION.cff](CITATION.cff)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE.Apache-2.0](LICENSE.Apache-2.0)
- [LICENSE.COMMERCIAL](LICENSE.COMMERCIAL)
- [LICENSING.md](LICENSING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/COPYING](docs/COPYING)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/README.md](docs/README.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/env_variables.md](docs/env_variables.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/resources/0_fuzzing_process_overview.drawio.svg](docs/resources/0_fuzzing_process_overview.drawio.svg)
- [docs/resources/1_instrument_target.drawio.svg](docs/resources/1_instrument_target.drawio.svg)
- [docs/resources/2_prepare_campaign.drawio.svg](docs/resources/2_prepare_campaign.drawio.svg)
- [docs/resources/3_fuzz_target.drawio.svg](docs/resources/3_fuzz_target.drawio.svg)
- [docs/resources/4_manage_campaign.drawio.svg](docs/resources/4_manage_campaign.drawio.svg)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)

</details>



## Purpose and Scope

AFL++ (American Fuzzy Lop plus plus) is a high-performance, coverage-guided fuzzer designed to automatically discover security vulnerabilities and bugs in software. [README.md:1-2]() It operates by repeatedly executing a target program with mutated inputs while monitoring code execution paths via a shared memory bitmap to guide the fuzzing process toward discovering new program behaviors. [README.md:22-24]() AFL++ is a superior fork of Google's AFL, offering significantly enhanced performance, more sophisticated mutation strategies (such as MOpt, RedQueen, and FrameShift), broader instrumentation options (LLVM PCGUARD, LTO), and a modular custom mutator API. [README.md:22-24](), [docs/Changelog.md:22-33]()

This document provides a high-level overview of AFL++'s architecture and major components. For detailed information about specific subsystems:
- **Architecture Overview**: Explains the overall architecture showing how compilation, instrumentation, fuzzing core, and binary-only modes fit together. Covers the central `afl_state_t` structure, shared memory bitmap, and forkserver protocol. For details, see [Architecture Overview](#1.1).
- **Build System and Installation**: Documents the `GNUmakefile`-based build orchestration, installation process, and dependencies for different modes. Covers make targets (`all`, `distrib`, `source-only`), LLVM version detection, and system configuration scripts. For details, see [Build System and Installation](#1.2).

Sources: [README.md:1-26](), [docs/Changelog.md:22-33](), [include/config.h:26-31](), [docs/README.md:39-41]()

---

## Core Architecture

AFL++ consists of three primary operational paths that converge at a common fuzzing engine:

```mermaid
graph TB
    subgraph "Compilation Path"
        SRC["Source Code"]
        AFLCC["afl-cc.c wrapper"]
        LLVM_PASSES["LLVM Passes<br/>PCGUARD / LTO"]
        GCC_PLUGIN["GCC Plugin<br/>afl-gcc-pass.so"]
        RUNTIME["afl-compiler-rt.o.c<br/>Runtime Library"]
        INSTR_BIN["Instrumented Binary<br/>+ __afl_start_forkserver<br/>+ __afl_area_ptr"]
    end
    
    subgraph "Binary-Only Path"
        BIN["Binary Executable"]
        QEMU["afl-qemu-trace<br/>QEMU Mode (-Q)"]
        FRIDA["afl-frida-trace.so<br/>FRIDA Mode (-O)"]
        UNICORN["Unicorn Mode<br/>CPU Emulation (-U)"]
        NYX["Nyx Mode<br/>KVM Snapshots (-X)"]
    end
    
    subgraph "Fuzzing Core (afl-fuzz)"
        FUZZER["Main Orchestrator<br/>afl_state_t"]
        FSRV["Forkserver<br/>afl_forkserver_t<br/>afl_fsrv_run_target"]
        SHM["Shared Memory<br/>trace_bits<br/>Coverage Bitmap"]
        MUTATE["Mutation Engine<br/>fuzz_one_original<br/>havoc/splice/deterministic"]
        QUEUE["Test Queue<br/>queue_entry<br/>perf_score calculation"]
    end
    
    SRC --> AFLCC
    AFLCC --> LLVM_PASSES
    AFLCC --> GCC_PLUGIN
    LLVM_PASSES --> RUNTIME
    GCC_PLUGIN --> RUNTIME
    RUNTIME --> INSTR_BIN
    
    BIN --> QEMU
    BIN --> FRIDA
    BIN --> UNICORN
    BIN --> NYX
    
    INSTR_BIN --> FSRV
    QEMU --> FSRV
    FRIDA --> FSRV
    UNICORN --> FSRV
    NYX --> FSRV
    
    FSRV <--- SHM
    FSRV <---> FUZZER
    FUZZER --> MUTATE
    MUTATE --> QUEUE
    QUEUE --> FUZZER
```

**Diagram: AFL++ High-Level Component Architecture**

Sources: [docs/README.md:39-41](), [src/afl-cc.c:1-105](), [instrumentation/afl-compiler-rt.o.c:201-206]()

---

## Major Components

### Compiler Instrumentation (`afl-cc`)

The `afl-cc` compiler wrapper serves as the entry point for source-based fuzzing. It intercepts compilation commands and injects coverage instrumentation into the target binary. [src/afl-cc.c:1-18]() It automatically selects the best available instrumentation mode (LLVM, LTO, GCC plugin) based on environment variables like `AFL_CC_COMPILER` or the call name. [src/afl-cc.c:289-291](), [docs/env_variables.md:24-30]()

**Key Modes**:
- **LLVM Mode**: Uses `PCGUARD` or `LTO` instrumentation passes. Recommended for LLVM 14+. [src/afl-cc.c:81-83](), [docs/INSTALL.md:23-25]()
- **GCC Plugin Mode**: Uses `GCC_PLUGIN` to instrument at the compiler level. [src/afl-cc.c:98]()
- **Persistent Mode**: In-process fuzzing via `__AFL_LOOP()` which significantly reduces fork overhead. [docs/Changelog.md:48-50](), [instrumentation/afl-compiler-rt.o.c:149-151]()

Sources: [src/afl-cc.c:77-105](), [docs/env_variables.md:14-30](), [docs/INSTALL.md:23-25](), [docs/Changelog.md:48-50]()

### Fuzzing Engine (`afl-fuzz`)

The `afl-fuzz` binary is the core orchestrator. It maintains global state including the execution queue and bitmap coverage. [src/afl-fuzz-redqueen.c:30]()

**Central Data Entities**:
```mermaid
classDiagram
    class aflcc_state_t {
        +u8 compiler_mode
        +u8 instrument_mode
        +u8 lto_mode
        +u8** cc_params
    }
    class afl_state_t {
        +afl_forkserver_t fsrv
        +u8* trace_bits
        +struct queue_entry* queue_buf
        +u32 map_size
    }
    class afl_forkserver_t {
        +int child_pid
        +u8* trace_bits
        +u32 map_size
    }
    afl_state_t *-- afl_forkserver_t : fsrv
```
**Diagram: Central State Relationships**

Sources: [src/afl-cc.c:162-194](), [src/afl-fuzz-redqueen.c:30](), [include/config.h:45-46]()

---

### Forkserver and Execution

AFL++ uses a forkserver mechanism to avoid the high cost of `execve()`. The target process is started once, and then `afl-fuzz` communicates with it to trigger `fork()` calls for each new test case. [instrumentation/afl-compiler-rt.o.c:131-134]()

- **Shared Memory**: Coverage is tracked via a shared memory region (`__afl_area_ptr`) between the fuzzer and the target. [instrumentation/afl-compiler-rt.o.c:205]()
- **Map Size**: The default coverage map is 8MB (`DEFAULT_SHMEM_SIZE`), but can be overridden via `AFL_MAP_SIZE`. [include/config.h:45-46]()
- **Execution Protocol**: The fuzzer monitors for crashes and hangs, using an auto-scaled timeout mechanism. [include/config.h:169-173]()

Sources: [include/config.h:39-173](), [instrumentation/afl-compiler-rt.o.c:190-206]()

---

### Mutation and Scheduling

The fuzzer uses a sophisticated mutation engine and power schedules to prioritize interesting inputs.

| Component | Entity / Identifier | Purpose |
|-----------|-------------------|---------|
| **Mutation Engine** | `havoc` / `splice` | Core mutation strategies for generating new test cases. [include/config.h:213-216]() |
| **Havoc** | `HAVOC_CYCLES` | Stacked random mutations for path discovery. [include/config.h:215-216]() |
| **RedQueen / CmpLog** | `AFL_LLVM_CMPLOG` | Bypasses magic byte checks using comparison logging. [docs/fuzzing_in_depth.md:134-135](), [src/afl-fuzz-redqueen.c:1-32]() |
| **Adaptive MOpt** | `afl-fuzz-mopt-adaptive.c` | Enhanced mutation scheduler for better efficiency. [docs/Changelog.md:60-63]() |
| **Bug Pass** | `AFL_LLVM_BUG` | Runtime oracles for catching bugs ASan might miss. [docs/Changelog.md:113-116]() |

Sources: [include/config.h:211-216](), [docs/fuzzing_in_depth.md:134-144](), [docs/Changelog.md:60-63](), [docs/Changelog.md:113-116](), [src/afl-fuzz-redqueen.c:1-32]()

---

### Advanced Capabilities

- **CmpLog & RedQueen**: Instruments comparisons to extract values and solve "magic byte" constraints. [src/afl-fuzz-redqueen.c:1-49](), [include/config.h:84-93]()
- **IJON**: Allows users to guide the fuzzer using custom state-aware coverage. [instrumentation/afl-compiler-rt.o.c:238-242](), [docs/Changelog.md:130-132]()
- **Custom Mutators**: API for implementing domain-specific mutation logic via `AFL_CUSTOM_MUTATOR_LIBRARY`. [include/envs.h:41-43]()
- **Binary Modes**: Support for QEMU, FRIDA, Unicorn, and Nyx allows fuzzing without source code. [docs/README.md:65](), [include/envs.h:125-132]()

Sources: [src/afl-fuzz-redqueen.c:1-49](), [instrumentation/afl-compiler-rt.o.c:238-242](), [docs/README.md:65](), [include/envs.h:41-132](), [docs/Changelog.md:130-132](), [include/config.h:84-93]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/env_variables.md](docs/env_variables.md)
- [include/afl-fuzz.h](include/afl-fuzz.h)
- [include/common.h](include/common.h)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/forkserver.h](include/forkserver.h)
- [include/sharedmem.h](include/sharedmem.h)
- [include/types.h](include/types.h)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-analyze.c](src/afl-analyze.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-common.c](src/afl-common.c)
- [src/afl-forkserver.c](src/afl-forkserver.c)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [src/afl-sharedmem.c](src/afl-sharedmem.c)
- [src/afl-showmap.c](src/afl-showmap.c)
- [src/afl-tmin.c](src/afl-tmin.c)

</details>



## Purpose and Scope

This document explains the overall system architecture of AFL++, describing how its major components interact during compilation, fuzzing execution, and communication via shared memory. It provides a conceptual framework for understanding the relationships between the compiler wrapper, instrumentation modes, the fuzzing engine, and target execution mechanisms.

For detailed information about specific subsystems:
- Build system and installation procedures: see **Build System and Installation (1.2)**
- Compilation and instrumentation details: see **Compilation and Instrumentation (2)**
- Core fuzzing engine internals: see **Core Fuzzing Engine (3)**
- Binary-only fuzzing modes: see **Binary-only Fuzzing Modes (4)**

## System Overview

AFL++ implements a **dual-path architecture** that supports both source code instrumentation and binary-only fuzzing. The system operates in two distinct phases: a **compilation/instrumentation phase** (for source-available targets) and a **fuzzing execution phase** (for all targets). Coverage-guided fuzzing relies on three core mechanisms:

1.  **Instrumentation**: Coverage tracking via compile-time injection (LLVM/GCC) or runtime translation (QEMU/Frida/Unicorn/Nyx).
2.  **Forkserver**: Process forking pattern that eliminates `execve()` overhead by pausing the target at a "stable" point and forking children for each test case [src/afl-forkserver.c:1-29]().
3.  **Shared Memory**: High-performance IPC via `trace_bits` for sub-millisecond coverage feedback and optional in-memory testcase delivery via `shmem_fuzz` [src/afl-fuzz-run.c:143-260]().

Title: AFL++ Dual-Path Architecture
```mermaid
graph TB
    subgraph "Source-Based Path"
        SRC["Target Source"]
        AFLCC["afl-cc<br/>src/afl-cc.c"]
        LLVM_PASS["LLVM Passes<br/>e.g. AFLCoverage.cpp"]
        GCC_PLUGIN["GCC Plugin<br/>afl-gcc-pass.so.cc"]
        RT["afl-compiler-rt.o.c<br/>instrumentation/"]
        INSTR_BIN["Instrumented Binary"]
        
        SRC --> AFLCC
        AFLCC --> LLVM_PASS
        AFLCC --> GCC_PLUGIN
        LLVM_PASS --> RT
        GCC_PLUGIN --> RT
        RT --> INSTR_BIN
    end
    
    subgraph "Binary-Only Path"
        BIN["Closed-Source Binary"]
        QEMU["QEMU Mode<br/>afl-qemu-trace"]
        FRIDA["FRIDA Mode<br/>afl-frida-trace.so"]
        UNICORN["Unicorn Mode<br/>CPU Emulation"]
        NYX["Nyx Mode<br/>Hypervisor"]
        
        BIN --> QEMU
        BIN --> FRIDA
        BIN --> UNICORN
        BIN --> NYX
    end
    
    subgraph "Fuzzing Core"
        FUZZ["afl-fuzz<br/>src/afl-fuzz.c"]
        FSRV["afl_forkserver_t<br/>include/forkserver.h"]
        SHM["sharedmem_t<br/>include/sharedmem.h"]
        QUEUE["queue_entry array<br/>afl_state_t"]
        
        FUZZ --> FSRV
        FUZZ --> SHM
        FUZZ --> QUEUE
    end
    
    INSTR_BIN --> FSRV
    QEMU --> FSRV
    FRIDA --> FSRV
    UNICORN --> FSRV
    NYX --> FSRV
```
Sources: [src/afl-fuzz.c:23-27](), [src/afl-forkserver.c:1-29](), [include/afl-fuzz.h:42-53](), [src/afl-showmap.c:192-200](), [include/forkserver.h:1-20]()

The architecture converges at `afl_forkserver_t`, which abstracts the execution mechanism regardless of instrumentation path [include/forkserver.h:45-136](). Both source-based and binary-only targets communicate coverage through the same `trace_bits` shared memory interface [src/afl-showmap.c:202-230](). The `afl-fuzz` main loop orchestrates test case selection, mutation, and coverage analysis [src/afl-fuzz.c:23-27]().

## Central State Management (afl_state_t)

The fuzzer's entire operational context is encapsulated in the `afl_state_t` structure. This structure manages everything from the input queue to performance metrics and environment configurations.

| Component | Code Entity | Description |
|-----------|-------------|-------------|
| **Fuzzing Core** | `afl_state_t` | Main state container for the fuzzer instance [include/afl-fuzz.h:562-1144](). |
| **Execution** | `afl_forkserver_t` | Forkserver control, child PID management, and run status [include/forkserver.h:45-136](). |
| **Queue** | `queue_entry` | Metadata for each seed in the corpus, including coverage and scores [include/afl-fuzz.h:266-350](). |
| **Environment** | `afl_env_t` | Parsed AFL_* environment variables and operational flags [include/afl-fuzz.h:500-550](). |

The initialization of this state occurs in `afl-fuzz-state.c`, which handles the allocation of coverage bitmaps and state persistence [src/afl-fuzz-state.c:1-100](). Performance tracking for mutation strategies like MOpt is also integrated here [include/afl-fuzz.h:180-188]().

Sources: [include/afl-fuzz.h:562-1144](), [src/afl-fuzz-state.c:1-100](), [include/afl-fuzz.h:180-188](), [include/forkserver.h:45-136]()

## Fuzzing Runtime Architecture

The `afl-fuzz` execution loop implements a **continuous feedback-driven search**.

Title: Fuzzing Execution Flow and Code Entities
```mermaid
sequenceDiagram
    participant AFL as afl-fuzz [src/afl-fuzz.c]
    participant FS as afl_forkserver_t [src/afl-forkserver.c]
    participant RUN as fuzz_run_target [src/afl-fuzz-run.c]
    participant SHM as sharedmem_t [src/afl-sharedmem.c]
    
    Note over AFL,SHM: Initialization
    AFL->>AFL: afl_state_init() [src/afl-fuzz-state.c]
    AFL->>FS: afl_fsrv_start() [src/afl-forkserver.c]
    
    loop Main Fuzzing Loop
        AFL->>AFL: select_next_queue_entry() [src/afl-fuzz-queue.c]
        AFL->>AFL: fuzz_one_original() [src/afl-fuzz-one.c]
        AFL->>RUN: fuzz_run_target() [src/afl-fuzz-run.c]
        RUN->>FS: afl_fsrv_run_target() [src/afl-forkserver.c]
        FS->>SHM: trace_bits update
        AFL->>AFL: has_new_bits() [src/afl-fuzz-bitmap.c]
        alt New Coverage
            AFL->>AFL: add_to_queue() [src/afl-fuzz-queue.c]
        end
    end
```
Sources: [src/afl-fuzz-run.c:50-75](), [src/afl-fuzz-one.c:289-350](), [src/afl-forkserver.c:1-29](), [src/afl-fuzz-init.c:115-200]()

The main loop orchestrates:
1.  **Mutation**: `fuzz_one_original()` performs deterministic and havoc mutations, often utilizing the MOpt algorithm to select effective operators [src/afl-fuzz-one.c:289-350]().
2.  **Execution**: `fuzz_run_target()` calls `afl_fsrv_run_target()` to interact with the forkserver and monitor execution for timeouts or crashes [src/afl-fuzz-run.c:50-75]().
3.  **Analysis**: Coverage analysis in `afl-fuzz-bitmap.c` compares the `trace_bits` (current execution) against `virgin_bits` (cumulative coverage) to detect new edges or hit count changes.

## Shared Memory and Bitmaps

AFL++ uses shared memory segments for efficient communication. The `sharedmem_t` structure [include/sharedmem.h:35-64]() manages these regions, which are essential for low-latency feedback.

| Segment | Variable in `afl_forkserver_t` | Purpose |
|---------|----------|---------|
| **Coverage Map** | `trace_bits` | Stores edge hit counts reported by instrumentation [include/forkserver.h:55](). |
| **Fuzz Buffer** | `shmem_fuzz` | Optional in-memory testcase delivery to avoid filesystem I/O [include/forkserver.h:120](). |
| **CmpLog Map** | `cmp_map` | Comparison logging for RedQueen-style input-to-state solving [include/forkserver.h:116](). |

### Bitmap Classification
To handle hit counts, `classify_counts()` buckets values into logarithmic ranges (1, 2, 3, 4-7, 8-15, etc.) using `count_class_human` or `count_class_binary` [src/afl-showmap.c:134-154](). This allows the fuzzer to differentiate between a path taken once versus many times (e.g., inside a loop) without being overly sensitive to minor loop count variations. The fuzzer also tracks "NeverZero" counters to ensure hit counts don't wrap to zero [instrumentation/afl-compiler-rt.o.c:205-235]().

Sources: [src/afl-showmap.c:134-154](), [include/forkserver.h:45-136](), [instrumentation/afl-compiler-rt.o.c:205-235]()

## Forkserver Mechanism

The forkserver is a performance optimization that eliminates the overhead of repeatedly calling `execve()`. The target process performs expensive initialization once, then forks itself for every test case.

-   **Startup**: `afl_fsrv_start()` sets up control and status pipes, then executes the target to reach the forkserver handshake [src/afl-forkserver.c:1-29]().
-   **Protocol**:
    -   `afl-fuzz` writes a 4-byte trigger to the control pipe to request a new child.
    -   The forkserver in the target calls `fork()`.
    -   The parent (forkserver) writes the child's PID to the status pipe and waits for the child to finish or timeout.
-   **Nyx Integration**: For hypervisor-based fuzzing, Nyx replaces the standard forkserver mechanism via `afl_load_libnyx_plugin()`, providing fast snapshot-based execution [src/afl-forkserver.c:88-182]().
-   **Persistent Mode**: A further optimization where a single child process executes multiple test cases in a loop via `__AFL_LOOP`, reducing fork overhead [instrumentation/afl-compiler-rt.o.c:143-155]().

Sources: [src/afl-forkserver.c:1-29](), [src/afl-forkserver.c:88-182](), [include/forkserver.h:45-136](), [instrumentation/afl-compiler-rt.o.c:143-155]()

---

# Page: Build System and Installation

# Build System and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/container.yml](.github/workflows/container.yml)
- [.github/workflows/rust_custom_mutator.yml](.github/workflows/rust_custom_mutator.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [Dockerfile](Dockerfile)
- [GNUmakefile](GNUmakefile)
- [GNUmakefile.gcc_plugin](GNUmakefile.gcc_plugin)
- [GNUmakefile.llvm](GNUmakefile.llvm)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [test/test-nyx-mode.sh](test/test-nyx-mode.sh)

</details>



This document describes the AFL++ build system architecture, installation procedures, and configuration options. It covers the hierarchical GNUmakefile-based build orchestration, make targets, LLVM version detection, and system configuration scripts.

---

## Build System Architecture

AFL++ uses a hierarchical GNU Make-based build system with a main orchestrator and specialized sub-makefiles for different instrumentation modes and binary-only fuzzing components.

### Makefile Hierarchy

The build process starts at the root `GNUmakefile`, which detects the environment and delegates to specific subsystems.

```mermaid
graph TD
    GM["GNUmakefile<br/>(Main Orchestrator)"]
    LLVM["GNUmakefile.llvm<br/>(LLVM Passes)"]
    GCC["GNUmakefile.gcc_plugin<br/>(GCC Plugin)"]
    QEMU["qemu_mode/build_qemu_support.sh"]
    FRIDA["frida_mode/GNUmakefile"]
    UNICORN["unicorn_mode/build_unicorn_support.py"]
    NYX["nyx_mode/build_nyx_support.sh"]
    
    GM -->|"make llvm"| LLVM
    GM -->|"make gcc_plugin"| GCC
    GM -->|"Binary-only modes"| QEMU
    GM -->|"Binary-only modes"| FRIDA
    GM -->|"Binary-only modes"| UNICORN
    GM -->|"Binary-only modes"| NYX
    
    LLVM --> LLVM_OUT["LLVM Outputs:<br/>- afl-llvm-pass.so<br/>- afl-llvm-lto-instrumentation.so<br/>- afl-compiler-rt*.o"]
    GCC --> GCC_OUT["GCC Outputs:<br/>- afl-gcc-pass.so<br/>- afl-gcc-cmplog-pass.so<br/>- afl-compiler-rt*.o"]
    GM --> CORE_OUT["Core Outputs:<br/>- afl-fuzz<br/>- afl-showmap<br/>- afl-tmin<br/>- afl-cc"]
    
    QEMU --> QEMU_OUT["afl-qemu-trace"]
    FRIDA --> FRIDA_OUT["afl-frida-trace.so"]
    UNICORN --> UNICORN_OUT["unicornafl libs"]
    NYX --> NYX_OUT["libnyx.so"]
```

**Sources:** [GNUmakefile:1-42](), [GNUmakefile.llvm:1-30](), [docs/INSTALL.md:32-41]()

### Main Build Orchestrator

The primary `GNUmakefile` coordinates all build activities and defines global build targets. Key implementation details include:

- **Platform Detection**: Uses `uname -s` and `uname -m` to set `SYS` and `ARCH` variables [GNUmakefile:39-42]().
- **Compiler Detection**: Checks for GCC vs Clang and identifies if the compiler is from the Free Software Foundation to set specific warning flags like `-Wno-format-truncation` [GNUmakefile:124-128]().
- **LTO Capability**: Probes the compiler with test snippets to determine if `-flto=full`, `-flto=thin`, or `-flto` is supported by attempting to compile a dummy `main` function [GNUmakefile:76-90]().
- **Core Binary Compilation**: Compiles the primary toolset defined in `PROGS` (e.g., `afl-fuzz`, `afl-showmap`, `afl-tmin`) and shell scripts in `SH_PROGS` (e.g., `afl-cc`, `afl-cmin.py`, `afl-system-config`) [GNUmakefile:33-35]().

**Sources:** [GNUmakefile:30-130]()

---

## Build Targets

AFL++ provides multiple build targets to accommodate different fuzzing scenarios:

| Target | Description | Components Built |
|--------|-------------|------------------|
| `all` | Default target | Core binaries + LLVM mode + GCC plugin [docs/INSTALL.md:57]() |
| `source-only` | Source code fuzzing only | Core + LLVM + GCC + Nyx + libdislocator + libtokencap [docs/INSTALL.md:61-62]() |
| `binary-only` | Binary-only fuzzing | QEMU + FRIDA + Unicorn + Nyx + Coresight + libdislocator [docs/INSTALL.md:58-60]() |
| `distrib` | Complete distribution | Everything (source + binary modes) [docs/INSTALL.md:63]() |
| `man` | Documentation | Generates man pages from program help outputs [docs/INSTALL.md:64]() |
| `install` | Installation | Copies binaries to `PREFIX` (default `/usr/local`) [docs/INSTALL.md:65]() |
| `clean` / `deepclean` | Cleanup | Removes artifacts; `deepclean` also removes downloads [docs/INSTALL.md:66-67]() |

**Sources:** [docs/INSTALL.md:55-72](), [GNUmakefile:30-36]()

### Build Target Flow

The relationship between user-facing targets and the underlying code entities:

```mermaid
graph LR
    USER["User Target"]
    
    USER --> ALL["make all"]
    USER --> SOURCE["make source-only"]
    USER --> BINARY["make binary-only"]
    USER --> DISTRIB["make distrib"]
    
    ALL --> CORE["Core Programs:<br/>afl-fuzz.c, afl-showmap.c,<br/>afl-tmin.c, afl-gotcpu.c,<br/>afl-analyze.c, afl-cmin.py"]
    ALL --> LLVM_BUILD["GNUmakefile.llvm"]
    
    SOURCE --> CORE
    SOURCE --> LLVM_BUILD
    SOURCE --> NYX_SOURCE["nyx_mode"]
    
    BINARY --> CORE
    BINARY --> QEMU_BIN["qemu_mode"]
    BINARY --> FRIDA_BIN["frida_mode"]
    BINARY --> UNICORN_BIN["unicorn_mode"]
    BINARY --> NYX_BIN["nyx_mode"]
    
    DISTRIB --> ALL
    DISTRIB --> BINARY
```

**Sources:** [GNUmakefile:33-35](), [docs/INSTALL.md:55-65]()

---

## Dependencies and Detection

### LLVM Mode Dependencies

AFL++ requires a complete LLVM installation. The build system uses `llvm-config` to extract include paths and library locations.

- **Version Requirements**: Supports LLVM 14 through 21 recommended, with compatibility up to 23 [instrumentation/README.llvm.md:10](), [GNUmakefile.llvm:36-37]().
- **Detection Logic**: `GNUmakefile.llvm` searches for `llvm-config` versions from `LLVM_TOO_NEW_DEFAULT` (23) down to `LLVM_TOO_OLD_DEFAULT` (14) using the `detect_newest` helper function [GNUmakefile.llvm:36-50]().
- **LTO Capability**: LTO support (`afl-lto`) is enabled if LLVM version is 12 or higher [GNUmakefile.llvm:68](), [GNUmakefile.llvm:113-116]().

**Sources:** [GNUmakefile.llvm:36-120](), [docs/INSTALL.md:23-31](), [instrumentation/README.llvm.md:10]()

### GCC Plugin Dependencies

- **GCC Plugin Support**: GCC must be configured with plugin support. The build checks for headers in the directory returned by `gcc -print-file-name=plugin` [GNUmakefile.gcc_plugin:63-64]().
- **Headers**: Requires `gcc-X-plugin-dev` (the GCC plugin development headers) and `libstdc++-X-dev` [docs/INSTALL.md:31](), [GNUmakefile.gcc_plugin:135-136]().
- **Status**: GCC plugin mode (`afl-gcc-fast`) is an alternative to LLVM mode when Clang is unavailable [docs/fuzzing_in_depth.md:82-84]().

**Sources:** [docs/INSTALL.md:31-32](), [GNUmakefile.gcc_plugin:63-136](), [docs/fuzzing_in_depth.md:82-84]()

### Mode-Specific Requirements

| Mode | Dependencies | Purpose |
|------|--------------|---------|
| **QEMU** | `meson`, `ninja-build`, `libpixman-1-dev` | Build user-space emulation [docs/INSTALL.md:32]() |
| **Nyx** | `cpio`, `libcapstone-dev` | System-level snapshots [docs/INSTALL.md:33]() |
| **Frida** | `wget`, `curl` | Fetch Frida SDK [docs/INSTALL.md:34]() |
| **Unicorn** | `python3-pip`, `python3-dev`, `cargo` | Build Unicorn engine [docs/INSTALL.md:28-35]() |

**Sources:** [docs/INSTALL.md:28-36]()

---

## Build Process Detail

### Standard Build Sequence

```mermaid
sequenceDiagram
    participant User
    participant Make as GNUmakefile
    participant LLVM as GNUmakefile.llvm
    participant Core as src/afl-main.c
    
    User->>Make: make all
    Make->>Make: Platform & Arch detection (uname)
    Make->>Core: Compile Core Binaries (PROGS: afl-fuzz, afl-showmap, etc.)
    
    Make->>LLVM: make -f GNUmakefile.llvm
    LLVM->>LLVM: Detect LLVM version via llvm-config
    LLVM->>LLVM: Compile instrumentation/afl-compiler-rt.o.c
    LLVM->>LLVM: Compile LLVM Passes (instrumentation/*.so.cc)
    
    Make->>Make: test_build (verify instrumentation output)
```

**Sources:** [GNUmakefile:33-42](), [GNUmakefile.llvm:47-58](), [docs/INSTALL.md:57](), [GNUmakefile:209]()

### Pre-flight Checks
The build system performs several checks before starting:
- **SHM Check**: Tests if shared memory is working via a `shmget` test snippet; fallback to `mmap` via `USEMMAP=1` on systems like Haiku [GNUmakefile:203-204](), [GNUmakefile.gcc_plugin:70-75]().
- **LLVM Sanity**: Compares `clang --version` with `llvm-config --version` to ensure consistency [GNUmakefile.llvm:165-180]().
- **Architecture Check**: Sets `AFL_NO_X86=1` if compiling on non-Intel/AMD platforms (x86_64, i386, amd64, i86pc) [GNUmakefile:156-164]().

**Sources:** [GNUmakefile:156-204](), [GNUmakefile.llvm:165-180](), [GNUmakefile.gcc_plugin:70-75]()

---

## Installation and Configuration

### System Paths

AFL++ installs components to the following structure based on `PREFIX` (default: `/usr/local`) [GNUmakefile:22-28]():

- `BIN_PATH`: `$(PREFIX)/bin` (Main binaries like `afl-fuzz` and `afl-cc`)
- `HELPER_PATH`: `$(PREFIX)/lib/afl` (Instrumentation passes and runtime objects)
- `DOC_PATH`: `$(PREFIX)/share/doc/afl` (Documentation)
- `MISC_PATH`: `$(PREFIX)/share/afl` (Support files/dictionaries)
- `MAN_PATH`: `$(PREFIX)/share/man/man8` (Man pages)
- `INCLUDE_PATH`: `$(PREFIX)/include/afl` (Headers)

**Sources:** [GNUmakefile:22-28](), [GNUmakefile.llvm:22-28]()

### System Configuration Scripts

AFL++ includes scripts to tune the host OS for fuzzing performance.

#### afl-system-config
This script reconfigures the system to a high-performance state.
- **Linux**: Disables core dumps via `kernel.core_pattern`, tunes CPU frequency scaling (`scaling_governor`), and disables ASLR via `kernel.randomize_va_space` [docs/INSTALL.md:115-116]().
- **macOS (Darwin)**: Configures SYSV shared memory limits (`kern.sysv.shmmax`) and disables the `ReportCrash` daemon [docs/INSTALL.md:110-120]().
- **FreeBSD**: Disables ASLR via sysctl [docs/INSTALL.md:162]().

**Sources:** [docs/INSTALL.md:110-162](), [GNUmakefile:34]()

### Build Options (Environment Variables)

Users can modify the build via environment variables passed to `make`:

| Variable | Description | Implementation |
|----------|-------------|----------------|
| `PERFORMANCE` | Enable `-march=native` and `-mavx2` for local speed | [GNUmakefile:92-104]() |
| `ASAN_BUILD` | Compile AFL++ binaries with AddressSanitizer | [GNUmakefile:48-52]() |
| `UBSAN_BUILD` | Compile AFL++ with UndefinedBehaviorSanitizer | [GNUmakefile:53-57]() |
| `MSAN_BUILD` | Compile AFL++ with MemorySanitizer | [GNUmakefile:58-63]() |
| `STATIC` | Build static binaries (disables Python support) | [GNUmakefile:134-143]() |
| `DEBUG` | Compile with `-ggdb3 -O0` and `-Werror` | [GNUmakefile:166-172]() |
| `LLVM_CONFIG` | Specify path to `llvm-config` (e.g., `llvm-config-18`) | [GNUmakefile.llvm:49](), [docs/INSTALL.md:104]()

**Sources:** [GNUmakefile:44-172](), [docs/INSTALL.md:83-104](), [GNUmakefile.llvm:49]()

---

# Page: Compilation and Instrumentation

# Compilation and Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GNUmakefile](GNUmakefile)
- [GNUmakefile.gcc_plugin](GNUmakefile.gcc_plugin)
- [GNUmakefile.llvm](GNUmakefile.llvm)
- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/env_variables.md](docs/env_variables.md)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/README.instrument_list.md](instrumentation/README.instrument_list.md)
- [instrumentation/SanitizerCoverageLTO.so.cc](instrumentation/SanitizerCoverageLTO.so.cc)
- [instrumentation/SanitizerCoveragePCGUARD.so.cc](instrumentation/SanitizerCoveragePCGUARD.so.cc)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [instrumentation/afl-llvm-common.cc](instrumentation/afl-llvm-common.cc)
- [instrumentation/afl-llvm-common.h](instrumentation/afl-llvm-common.h)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)

</details>



## Purpose and Scope

This section describes AFL++'s compile-time instrumentation system, which modifies target programs to track code coverage during fuzzing. AFL++ uses compiler-based instrumentation to insert lightweight hooks into the target binary that report execution paths back to the fuzzer.

This page provides an overview of the instrumentation architecture. For detailed information about specific components, see:
- [Compiler Wrapper (afl-cc)](#2.1) — Documenting the `afl-cc` wrapper, mode selection logic, and backend dispatching.
- [LLVM-based Instrumentation](#2.2) — Explaining LLVM passes including PCGUARD, LTO, NGRAM, and CTX.
- [GCC Plugin Instrumentation](#2.3) — Documenting the GCC plugin-based alternative to LLVM.
- [Runtime Library and Coverage Hooks](#2.4) — Explaining the `afl-compiler-rt.o` library, shared memory, and forkserver protocol.

For binary-only fuzzing without source code, see [Binary-only Fuzzing Modes](#4).

## Overview

AFL++ instruments target programs by wrapping standard compilers (clang, gcc) and inserting instrumentation during compilation. The instrumentation adds lightweight hooks that execute when the program runs, recording which code paths (edges) were taken during execution. This coverage information enables the fuzzer to guide mutations toward unexplored program states.

The instrumentation process involves three main components:

1.  **Compiler Wrapper** (`afl-cc`): Dispatches to the appropriate instrumentation backend via the `aflcc_state_t` configuration [src/afl-cc.c:162-194]().
2.  **Instrumentation Pass**: Inserts coverage tracking code into the target binary (e.g., `SanitizerCoveragePCGUARD.so.cc`).
3.  **Runtime Library** (`afl-compiler-rt.o`): Provides the implementation of coverage tracking and the forkserver at runtime [instrumentation/afl-compiler-rt.o.c:1-16]().

## Compilation Pipeline

The following diagram maps the high-level compilation flow to the specific code entities responsible for each stage.

Title: Compilation Pipeline and Code Entities
```mermaid
graph LR
    SRC["Source Code"]
    AFLCC["afl-cc.c<br/>(aflcc_state_t)"]
    
    subgraph "Backend Selection"
        MODE["compiler_mode_id"]
        LLVM_M["LLVM"]
        LTO_M["LTO"]
        GCC_M["GCC_PLUGIN"]
    end
    
    subgraph "Instrumentation Passes"
        PCGUARD["SanitizerCoveragePCGUARD.so.cc<br/>(PCGUARD)"]
        LTOSO["SanitizerCoverageLTO.so.cc"]
    end
    
    RT["afl-compiler-rt.o.c<br/>(__afl_area_ptr)"]
    BIN["Instrumented Binary"]
    
    SRC --> AFLCC
    AFLCC --> MODE
    
    MODE -->|"LLVM"| LLVM_M
    MODE -->|"LTO"| LTO_M
    MODE -->|"GCC_PLUGIN"| GCC_M
    
    LLVM_M --> PCGUARD
    LTO_M --> LTOSO
    
    PCGUARD --> RT
    LTOSO --> RT
    
    RT --> BIN
```
Sources: [src/afl-cc.c:93-102](), [src/afl-cc.c:162-194](), [instrumentation/SanitizerCoveragePCGUARD.so.cc:130-143](), [instrumentation/SanitizerCoverageLTO.so.cc:182-195]()

## Instrumentation Modes

AFL++ provides multiple instrumentation modes optimized for different scenarios, defined in the `compiler_mode_id` and `instrument_mode_id` enums [src/afl-cc.c:67-102]().

| Mode | Compiler | Implementation | Best For | Map Collision |
|------|----------|----------------|----------|---------------|
| **PCGUARD** | Clang 13+ | LLVM SanitizerCoverage | Default choice, non-colliding edges | None |
| **LTO** | Clang 11+ | Link-time optimization | Whole-program optimization | None |
| **GCC Plugin** | GCC 5+ | GCC plugin infrastructure | When LLVM unavailable | Random |

Note: Classic AFL instrumentation (colliding coverage) was removed in version 5.03a in favor of `AFL_LLVM_PATH` and `AFL_LLVM_CALLER` [docs/Changelog.md:6-9]().

Sources: [src/afl-cc.c:76-102](), [docs/Changelog.md:6-9]()

### Mode Selection Logic

The `afl-cc` utility determines the instrumentation mode through a specific priority sequence:
1.  **Callname detection**: Checks `argv[0]` via `compiler_mode_by_callname()` for symlinks like `afl-clang-fast` [src/afl-cc.c:289]().
2.  **Environment variable**: Checks `AFL_CC_COMPILER` via `compiler_mode_by_environ()` [src/afl-cc.c:290]().
3.  **Command-line flag**: Checks for flags like `--afl-llvm` via `compiler_mode_by_cmdline()` [src/afl-cc.c:291]().

Title: Compiler Mode Selection Logic
```mermaid
graph TD
    START["compiler_mode_by_callname()"]
    ENV["compiler_mode_by_environ()"]
    CMD["compiler_mode_by_cmdline()"]
    CHECK["mode_final_checkout()"]
    
    SYMLINK{"argv0 matches?"}
    AFLCC["afl-cc"]
    CLANGFAST["afl-clang-fast"]
    CLANGLTO["afl-clang-lto"]
    GCCFAST["afl-gcc-fast"]
    
    SETLLVM["aflcc->compiler_mode = LLVM"]
    SETLTO["aflcc->compiler_mode = LTO"]
    SETGCC["aflcc->compiler_mode = GCC_PLUGIN"]
    
    ENVVAR{"AFL_CC_COMPILER?"}
    PARSEENV["Parse env string"]
    
    CMDOPT{"--afl-* flag?"}
    PARSECMD["Parse cmd flag"]
    
    VERIFY["Verify availability"]
    FINAL["Final compiler_mode"]
    
    START --> SYMLINK
    SYMLINK -->|"afl-clang-fast"| CLANGFAST
    SYMLINK -->|"afl-clang-lto"| CLANGLTO
    SYMLINK -->|"afl-gcc-fast"| GCCFAST
    SYMLINK -->|"afl-cc"| AFLCC
    
    CLANGFAST --> SETLLVM
    CLANGLTO --> SETLTO
    GCCFAST --> SETGCC
    
    SETLLVM --> ENV
    SETLTO --> ENV
    SETGCC --> ENV
    AFLCC --> ENV
    
    ENV --> ENVVAR
    ENVVAR -->|"Yes"| PARSEENV
    ENVVAR -->|"No"| CMD
    PARSEENV --> CMD
    
    CMD --> CMDOPT
    CMDOPT -->|"Yes"| PARSECMD
    CMDOPT -->|"No"| CHECK
    PARSECMD --> CHECK
    
    CHECK --> VERIFY
    VERIFY --> FINAL
```
Sources: [src/afl-cc.c:289-293](), [src/afl-cc.c:162-194]()

## Instrumentation Types

### Edge Coverage Instrumentation

The primary mechanism tracks control-flow edges. Each basic block transition is assigned a unique identifier, and the runtime increments a counter in a shared memory map.

The edge tracking uses hashing to map transitions to bitmap indices:
- `__afl_area_ptr` is the pointer to the shared memory coverage bitmap [instrumentation/afl-compiler-rt.o.c:205]().
- Instrumentation updates this area using "NeverZero" semantics to prevent 255->0 wrap-around, ensuring the fuzzer doesn't lose coverage information [instrumentation/SanitizerCoveragePCGUARD.so.cc:112]().

### Additional Instrumentation Features

Beyond basic edge coverage, AFL++ supports several advanced instrumentation options:

| Feature | Code/Env Variable | Purpose |
|---------|---------------------|---------|
| **N-gram coverage** | `AFL_LLVM_NGRAM_SIZE` | Track sequences of N edges [include/envs.h:104]() |
| **Context-sensitive** | `AFL_LLVM_CTX` | Include call stack in edge ID [include/envs.h:89]() |
| **CmpLog** | `AFL_LLVM_CMPLOG` | Log comparison operands for RedQueen solving [src/afl-fuzz-redqueen.c:31-32]() |
| **LAF-Intel** | `AFL_LLVM_LAF_*` | Split complex comparisons or switches into simpler ones [include/envs.h:100-102]() |
| **IJON** | `AFL_LLVM_IJON` | State-aware fuzzing using custom annotations [instrumentation/afl-compiler-rt.o.c:238-243]() |
| **Bug-Pass** | `AFL_LLVM_BUG` | Runtime oracles for arithmetic-bound bugs (SCALAR, BUDGET, etc.) [docs/Changelog.md:113-119]() |
| **C11 Complexity** | `AFL_LLVM_C11` | Scheduling signal based on local variable count [docs/Changelog.md:29-33]() |
| **Path Coverage** | `AFL_LLVM_PATH` | Ball-Larus per-function path coverage [docs/Changelog.md:104-107]() |

Sources: [src/afl-cc.c:87-91](), [instrumentation/afl-compiler-rt.o.c:238-243](), [docs/env_variables.md:129-142]()

## Runtime Instrumentation Components

### Shared Memory Setup

The instrumented binary communicates with the fuzzer through shared memory. The fuzzer creates the segment and the target attaches to it during initialization.

Key code entities:
- `__afl_area_ptr`: Pointer to the shared memory coverage map [instrumentation/afl-compiler-rt.o.c:205]().
- `__afl_map_size`: Variable storing the size of the coverage map, which can be configured via `AFL_MAP_SIZE` [instrumentation/afl-compiler-rt.o.c:228]().
- `__afl_area_initial`: A static buffer used before shared memory is attached [instrumentation/afl-compiler-rt.o.c:201]().

### Forkserver Protocol

The runtime library implements a forkserver to eliminate process startup overhead. The parent process stops at a specific point and forks children for each test case.

- `__afl_start_forkserver()`: Initializes the handshake with the fuzzer and enters the fork loop [instrumentation/afl-compiler-rt.o.c:234]().
- `__AFL_LOOP()`: Enables persistent mode, allowing multiple test cases to be executed within a single process fork [docs/Changelog.md:48-50]().

## Build System Integration

The AFL++ build system orchestrates the compilation of all instrumentation components using `GNUmakefile`.

Title: Build System Outputs and Entities
```mermaid
graph TD
    MAKE["GNUmakefile"]
    
    subgraph "Compilers"
        AFLCC_B["afl-cc<br/>(src/afl-cc.c)"]
    end
    
    subgraph "LLVM Components"
        LTO_PASSES["SanitizerCoverageLTO.so.cc"]
        PCGUARD_PASSES["SanitizerCoveragePCGUARD.so.cc"]
        RT_LIB["afl-compiler-rt.o<br/>(afl-compiler-rt.o.c)"]
    end
    
    subgraph "GCC Components"
        GCC_PLUGIN["afl-gcc-pass.so<br/>(afl-gcc-pass.so.cc)"]
    end
    
    MAKE --> AFLCC_B
    MAKE --> LTO_PASSES
    MAKE --> PCGUARD_PASSES
    MAKE --> RT_LIB
    MAKE --> GCC_PLUGIN
```
Sources: [GNUmakefile:33-35](), [src/afl-cc.c:258-276](), [instrumentation/SanitizerCoveragePCGUARD.so.cc:130-143](), [instrumentation/SanitizerCoverageLTO.so.cc:182-195]()

## Environment Variables

Instrumentation behavior is heavily influenced by environment variables, parsed during fuzzer and compiler execution.

| Variable | Subsystem | Purpose |
|----------|-----------|---------|
| `AFL_CC` | `afl-cc` | Specify the underlying compiler (clang/gcc) [docs/env_variables.md:47-49]() |
| `AFL_LLVM_NGRAM_SIZE` | LLVM Pass | Set the N-gram size for coverage [docs/env_variables.md:131]() |
| `AFL_USE_ASAN` | Runtime | Enable AddressSanitizer [docs/env_variables.md:105-107]() |
| `AFL_HARDEN` | `afl-cc` | Add stack protector and fortify source [docs/env_variables.md:70-74]() |
| `AFL_LLVM_DICT2FILE` | LLVM Pass | Automatically extract dictionary tokens [docs/env_variables.md:139-141]() |
| `AFL_LLVM_C11` | `afl-cc` | Enable C11 complexity-aware scheduling [docs/Changelog.md:29-33]() |

Sources: [docs/env_variables.md:12-142](), [include/envs.h:31-132]()

---

# Page: Compiler Wrapper (afl-cc)

# Compiler Wrapper (afl-cc)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GNUmakefile](GNUmakefile)
- [GNUmakefile.gcc_plugin](GNUmakefile.gcc_plugin)
- [GNUmakefile.llvm](GNUmakefile.llvm)
- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/env_variables.md](docs/env_variables.md)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)
- [src/afl-ld-lto.c](src/afl-ld-lto.c)

</details>



## Purpose and Scope

`afl-cc` is the single unified compiler wrapper for AFL++. Every instrumented build goes through it. It selects the appropriate instrumentation backend, injects the required compiler flags, locates runtime objects, and then invokes the real downstream compiler. This page covers the internals of `afl-cc` itself: its state structure, how it selects compiler and instrumentation modes, how it constructs the final argument list, and which environment variables control its behavior.

For details about what each instrumentation backend actually does at the LLVM level, see [LLVM-based Instrumentation](2.2). For the GCC plugin backend, see [GCC Plugin Instrumentation](2.3). For the runtime library that gets linked into the target, see [Runtime Library and Coverage Hooks](2.4).

---

## Position in the Build Pipeline

`afl-cc` is a compile-time tool invoked for every source file during fuzzing target compilation. It acts as a transparent wrapper that injects instrumentation into the build process. The wrapper itself does not implement LLVM passes or GCC plugins — instead, it constructs the appropriate compiler arguments to load external plugins, links the AFL++ runtime library, and then invokes the real downstream compiler via `execvp()`.

**Diagram: afl-cc compilation pipeline**

```mermaid
flowchart LR
    SRC["Source Files\n.c / .cpp"]
    AFLCC["afl-cc wrapper\nsrc/afl-cc.c"]
    
    subgraph LLVM_PATH["LLVM Mode"]
        CLANG["clang / clang++"]
        PCGUARD["SanitizerCoveragePCGUARD.so"]
        LTO_PASS["SanitizerCoverageLTO.so"]
        CMPLOG_LLVM["cmplog-instructions-pass.so\ncmplog-routines-pass.so\ncmplog-switches-pass.so"]
        LAF["split-compares-pass.so\nsplit-switches-pass.so\ncompare-transform-pass.so"]
    end
    
    subgraph GCC_PATH["GCC Plugin Mode"]
        GCC["gcc / g++"]
        GCC_PASS["afl-gcc-pass.so"]
        GCC_CMPLOG["afl-gcc-cmplog-pass.so"]
    end
    
    RT["afl-compiler-rt.o\nafl-llvm-rt-lto.o"]
    BIN["Instrumented Binary\n+ __afl_area_ptr\n+ forkserver\n+ edge coverage"]

    SRC --> AFLCC
    AFLCC -->|"compiler_mode=LLVM"| CLANG
    AFLCC -->|"compiler_mode=LTO"| CLANG
    AFLCC -->|"compiler_mode=GCC_PLUGIN"| GCC
    
    CLANG --> PCGUARD
    CLANG --> LTO_PASS
    CLANG --> CMPLOG_LLVM
    CLANG --> LAF
    
    GCC --> GCC_PASS
    GCC --> GCC_CMPLOG
    
    PCGUARD --> RT
    LTO_PASS --> RT
    CMPLOG_LLVM --> RT
    LAF --> RT
    GCC_PASS --> RT
    GCC_CMPLOG --> RT
    
    RT --> BIN
```

Sources: [src/afl-cc.c:1-50](), [instrumentation/afl-compiler-rt.o.c:1-114]()

---

## Core State Structure: `aflcc_state_t`

All per-invocation state is stored in a single `aflcc_state_t` struct defined at [src/afl-cc.c:162-194](). It is stack-allocated in `main` and passed by pointer to every helper function.

| Field | Type | Meaning |
|---|---|---|
| `cc_params` | `u8 **` | The rebuilt `argv` that will be passed to the real CC [src/afl-cc.c:164]() |
| `cc_par_cnt` | `u32` | Param count, including `argv0` [src/afl-cc.c:165]() |
| `argv0` | `u8 *` | The original `argv[0]` string [src/afl-cc.c:167]() |
| `callname` | `u8 *` | Executable file `argv0` indicated [src/afl-cc.c:168]() |
| `compiler_mode` | `u8` | One of the `compiler_mode_id` enum values [src/afl-cc.c:172]() |
| `instrument_mode` | `u8` | One of the `instrument_mode_id` enum values [src/afl-cc.c:176]() |
| `instrument_opt_mode` | `u8` | Bitmask of optional modifier flags (CTX, CALLER, etc.) [src/afl-cc.c:176]() |
| `plusplus_mode` | `u8` | Set if the callname indicates C++ mode [src/afl-cc.c:172]() |
| `lto_mode` | `u8` | Set when LTO instrumentation is active [src/afl-cc.c:172]() |
| `cmplog_mode` | `u8` | Set when CmpLog is active [src/afl-cc.c:178]() |
| `c11_mode` | `u8` | New C11 mode for local variable count signals [src/afl-cc.c:178]() |
| `passthrough` | `int` | When set, all AFL++ instrumentation is skipped [src/afl-cc.c:192]() |
| `debug` | `u8` | Verbose logging to stderr [src/afl-cc.c:170]() |

The struct is zeroed and initialized by `aflcc_state_init()` [src/afl-cc.c:196](), which extracts `callname` and detects `AFL_DEBUG` / `AFL_QUIET`.

Sources: [src/afl-cc.c:162-194](), [src/afl-cc.c:196]()

---

## Compiler Mode and Instrument Mode Enums

`compiler_mode_id` [src/afl-cc.c:93-102]() selects the downstream toolchain:

| Enum | Value | Downstream compiler | Activated by |
|---|---|---|---|
| `UNSET` | 0 | (auto-detect) | Default |
| `LTO` | 1 | `clang` with LTO linker | `afl-clang-lto` symlink, `AFL_CC_COMPILER=LTO` |
| `LLVM` | 2 | `clang` | `afl-clang-fast` symlink, `AFL_CC_COMPILER=LLVM` |
| `GCC_PLUGIN` | 3 | `gcc` | `afl-gcc-fast` symlink, `AFL_CC_COMPILER=GCC_PLUGIN` |
| `GCC` | 4 | `gcc` (assembly wrapper) | `afl-gcc` symlink |
| `CLANG` | 5 | `clang` (no LLVM passes) | `afl-clang` symlink |

`instrument_mode_id` [src/afl-cc.c:76-91]() controls the coverage granularity:

| Enum | Value | Description |
|---|---|---|
| `INSTRUMENT_DEFAULT` | 0 | Same as PCGUARD in LLVM mode |
| `INSTRUMENT_CLASSIC` | 1 | Original AFL-style (removed in v5.03a for LLVM) [docs/Changelog.md:8-9]() |
| `INSTRUMENT_PCGUARD` | 2 | AFL++ optimized PCGUARD (default) |
| `INSTRUMENT_CFG` | 3 | CFG-based instrumentation |
| `INSTRUMENT_LTO` | 4 | Collision-free LTO edge IDs |
| `INSTRUMENT_LLVMNATIVE` | 5 | LLVM's built-in sancov |
| `INSTRUMENT_OPT_CTX` | 8 | Context-sensitive modifier (bitmask) |
| `INSTRUMENT_OPT_CALLER` | 32 | Caller-based modifier (bitmask) |
| `INSTRUMENT_OPT_CODECOV` | 128 | Code coverage modifier (bitmask) |

Sources: [src/afl-cc.c:76-91](), [src/afl-cc.c:93-102](), [docs/Changelog.md:8-9]()

---

## Mode Selection: Three-Layer Priority

Compiler mode and instrument mode are determined by three independent mechanisms that are applied in order, each able to override the previous.

**Diagram: mode selection precedence**

```mermaid
flowchart TD
    A["1. compiler_mode_by_callname()\nsrc/afl-cc.c:289"]
    B["argv0 basename\ne.g. 'afl-clang-fast'"]
    C["2. compiler_mode_by_environ()\nsrc/afl-cc.c:290"]
    D["AFL_CC_COMPILER env\ne.g. 'LLVM'"]
    E["3. compiler_mode_by_cmdline()\nsrc/afl-cc.c:291"]
    F["--afl-MODE args\ne.g. '--afl-llvm'"]
    G["aflcc_state_t.compiler_mode"]

    H["instrument_mode_by_environ()\nsrc/afl-cc.c:292"]
    I["AFL_LLVM_USE_TRACE_PC / AFL_LLVM_CTX\nAFL_LLVM_NGRAM_SIZE etc."]
    J["AFL_LLVM_INSTRUMENT\ne.g. 'PCGUARD,CTX'"]
    L["aflcc_state_t.instrument_mode\n+ instrument_opt_mode"]

    M["mode_final_checkout()"]

    B --> A --> G
    D --> C --> G
    F --> E --> G
    I --> H
    J --> H --> L
    G --> M
    L --> M
```

Sources: [src/afl-cc.c:289-292](), [docs/env_variables.md:14-30]()

### Layer 1 — Callname (`compiler_mode_by_callname`)

`afl-cc` is installed as a single binary with many symlinks. The basename of `argv[0]` determines the initial `compiler_mode` value [src/afl-cc.c:289]().

| Callname prefix | `compiler_mode` set |
|---|---|
| `afl-clang-fast` | `LLVM` |
| `afl-clang-lto` / `afl-lto` | `LTO` |
| `afl-gcc-fast` / `afl-g++-fast` | `GCC_PLUGIN` |
| `afl-gcc` / `afl-g++` | `GCC` |
| `afl-clang` / `afl-clang++` | `CLANG` |

Sources: [src/afl-cc.c:289]()

### Layer 2 — Environment (`compiler_mode_by_environ`)

`AFL_CC_COMPILER` overrides the callname selection. Valid values include `GCC_PLUGIN`, `LLVM`, and `LTO` [docs/env_variables.md:24-29](). This layer also detects `AFL_PASSTHROUGH` and `AFL_NOOPT`, which set `passthrough = 1` [docs/env_variables.md:41]().

Sources: [docs/env_variables.md:24-29](), [docs/env_variables.md:41]()

### Layer 3 — Command line (`compiler_mode_by_cmdline`)

`--afl-MODE` arguments anywhere in the command line take highest priority for compiler mode [docs/env_variables.md:18-19](). They also set `instrument_mode` directly for combined tokens like `--afl-pcguard` or `--afl-classic` [src/afl-cc.c:291]().

Sources: [docs/env_variables.md:18-19](), [src/afl-cc.c:291]()

---

## Runtime Object and Plugin Lookup

Before constructing the final argument list, `find_built_deps()` [src/afl-cc.c:200]() probes the filesystem for compiled artifacts that determine which modes are actually available.

`find_object()` [src/afl-cc.c:198]() is the search function used by all of these probes. It checks paths in this order:

1. `$AFL_PATH/<obj>` [docs/env_variables.md:98-99]()
2. Same directory as `argv[0]` [src/afl-cc.c:167]()
3. `../lib/afl/` relative to `argv[0]` [GNUmakefile:24]()
4. Compile-time `AFL_INCLUDE_PATH` [src/afl-cc.c:26-28]()

**Diagram: find_object() search path**

```mermaid
flowchart TD
    Q["find_object(aflcc, obj)"]
    Q --> P1["1. $AFL_PATH/obj"]
    P1 -->|"found"| RET["return path"]
    P1 -->|"miss"| P2["2. dirname(argv0)/obj"]
    P2 -->|"found"| RET
    P2 -->|"miss"| P3["3. dirname(argv0)/../lib/afl/obj"]
    P3 -->|"found"| RET
    P4["4. compile-time AFL_INCLUDE_PATH/obj"]
    P3 -->|"miss"| P4
    P4 -->|"found"| RET
    P4 -->|"miss"| P6["5. return NULL"]
```

Sources: [src/afl-cc.c:26-28](), [src/afl-cc.c:198](), [src/afl-cc.c:200](), [docs/env_variables.md:98-99]()

---

## Argument List Construction

After mode selection, `afl-cc` builds a fresh `argv` stored in `cc_params` using a family of `insert_param()` / `insert_object()` / `load_llvm_pass()` helpers [src/afl-cc.c:214-282]().

**Diagram: cc_params argument construction pipeline**

```mermaid
flowchart TD
    START["main()\naflcc_state_init()"]
    START --> MODE_SEL["Mode selection:\ncompiler_mode_by_callname()\ncompiler_mode_by_environ()\ncompiler_mode_by_cmdline()\ninstrument_mode_by_environ()"]
    MODE_SEL --> DEPS["find_built_deps()"]
    DEPS --> ARG_START["cc_params array initialization"]
    
    ARG_START --> ARGV0["add_real_argv0()"]
    ARGV0 --> DEFS["add_defs_common()"]
    DEFS --> FORTIFY["add_defs_fortify()\nif AFL_HARDEN:\n-D_FORTIFY_SOURCE=2"]
    FORTIFY --> SAN["add_sanitizers()\nParse AFL_USE_ASAN/MSAN/UBSAN/etc."]
    SAN --> MISC["add_misc_params()\nAppend -O3 or AFL_OPT_LEVEL"]
    
    MISC --> MODE_SWITCH{"compiler_mode?"}
    
    MODE_SWITCH -->|"LLVM or LTO"| LLVM_INSTR["load_llvm_pass() plugins"]
    MODE_SWITCH -->|"GCC_PLUGIN"| GCC_INSTR["add_gcc_plugin()"]
    
    LLVM_INSTR --> RT
    GCC_INSTR --> RT
    
    RT["add_runtime()\ninsert_object('afl-compiler-rt.o')"]
    RT --> EXEC["execvp(cc_params[0], cc_params)"]
```

Sources: [src/afl-cc.c:214-282](), [docs/env_variables.md:104-121]()

### How LLVM Passes Are Loaded

`load_llvm_pass()` [src/afl-cc.c:258-277]() adapts to the LLVM version using compile-time `LLVM_MAJOR` detection:

- **LLVM ≥ 16**: No specific legacy flags needed [src/afl-cc.c:267]().
- **LLVM 15**: Prepends `-fexperimental-new-pass-manager` [src/afl-cc.c:271]().
- **LLVM < 15**: Prepends `-fno-legacy-pass-manager` [src/afl-cc.c:269]().
- **All LLVM versions**: Uses `-fpass-plugin=%s` [src/afl-cc.c:274]() to load the pass via `insert_object`.

If `AFL_LLVM_ONLY_FSRV` is set, coverage instrumentation is skipped and only the forkserver runtime is injected [src/afl-cc.c:260-265]().

Sources: [src/afl-cc.c:258-277]()

---

## Sanitizer Integration

`afl-cc` reads `AFL_USE_*` variables and appends the corresponding `-fsanitize=` flags [docs/env_variables.md:104-121]():

| Environment variable | Flag added |
|---|---|
| `AFL_USE_ASAN=1` | `-fsanitize=address` |
| `AFL_USE_MSAN=1` | `-fsanitize=memory` |
| `AFL_USE_UBSAN=1` | `-fsanitize=undefined` |
| `AFL_USE_TSAN=1` | `-fsanitize=thread` |
| `AFL_USE_LSAN=1` | `-fsanitize=leak` |
| `AFL_USE_CFISAN=1` | `-fsanitize=cfi` |
| `AFL_USE_RTSAN=1` | `-fsanitize=realtime` (clang 20+) |

Sources: [docs/env_variables.md:104-121]()

---

## Key Environment Variables Reference

| Variable | Default | Effect |
|---|---|---|
| `AFL_CC_COMPILER` | — | Selects `compiler_mode`: `LTO`, `LLVM`, `GCC_PLUGIN` [docs/env_variables.md:24-29]() |
| `AFL_LLVM_INSTRUMENT` | `PCGUARD` | Selects instrumentation mode; comma-separated list allowed [docs/env_variables.md:131]() |
| `AFL_NOOPT` / `AFL_PASSTHROUGH` | — | Activates transparent passthrough [docs/env_variables.md:41]() |
| `AFL_DEBUG` | — | Prints the reconstructed `argv` to stderr [docs/env_variables.md:57-59]() |
| `AFL_QUIET` | — | Suppresses the AFL++ banner during compilation [docs/env_variables.md:101-102]() |
| `AFL_HARDEN` | — | Adds `-D_FORTIFY_SOURCE=2 -fstack-protector-all` [docs/env_variables.md:69-73]() |
| `AFL_DONT_OPTIMIZE` | — | Suppresses the automatic `-O3` [docs/env_variables.md:60-66]() |
| `AFL_OPT_LEVEL` | `3` | Sets the `-O<N>` level (default is `3`) [docs/env_variables.md:67-68]() |
| `AFL_COMPILER_LAUNCHER` | — | Command prepended to compiler invocation (e.g., `ccache`) [docs/env_variables.md:50-55]() |
| `AFL_LLVM_C11` | — | Enables C11 mode for local variable count signals [docs/Changelog.md:30-33]() |

Sources: [docs/env_variables.md:1-131](), [include/envs.h:31-133](), [docs/Changelog.md:30-33]()

---

## LTO Linker Wrapper (`afl-ld-lto`)

When using `afl-clang-lto`, the compilation produces LLVM bitcode. The actual instrumentation happens at link-time via `afl-ld-lto` which acts as a wrapper for the linker (e.g., `ld.lld`).

The wrapper logic (found in `src/afl-ld-lto.c`) performs several critical tasks:
1. Detects the presence of `LLVMgold.so` plugin or appropriate LLVM LTO support.
2. Injects the LTO instrumentation pass using `-mllvm` flags.
3. Links the required runtime objects: `afl-compiler-rt.o` and `afl-llvm-rt-lto.o`.
4. Manages the collision-free edge ID assignment by communicating with the LLVM pass.

Sources: [src/afl-ld-lto.c:1-100](), [docs/env_variables.md:29]()

---

# Page: LLVM-based Instrumentation

# LLVM-based Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instrumentation/PathCoverage.h](instrumentation/PathCoverage.h)
- [instrumentation/README.instrument_list.md](instrumentation/README.instrument_list.md)
- [instrumentation/README.lto.md](instrumentation/README.lto.md)
- [instrumentation/SanitizerCoverageLTO.so.cc](instrumentation/SanitizerCoverageLTO.so.cc)
- [instrumentation/SanitizerCoveragePCGUARD.so.cc](instrumentation/SanitizerCoveragePCGUARD.so.cc)
- [instrumentation/afl-llvm-common.cc](instrumentation/afl-llvm-common.cc)
- [instrumentation/afl-llvm-common.h](instrumentation/afl-llvm-common.h)
- [instrumentation/afl-llvm-dict2file.so.cc](instrumentation/afl-llvm-dict2file.so.cc)
- [instrumentation/afl-llvm-ijon-pass.so.cc](instrumentation/afl-llvm-ijon-pass.so.cc)
- [instrumentation/afl-llvm-lto-instrumentlist.so.cc](instrumentation/afl-llvm-lto-instrumentlist.so.cc)
- [instrumentation/cmplog-instructions-pass.cc](instrumentation/cmplog-instructions-pass.cc)
- [instrumentation/cmplog-routines-pass.cc](instrumentation/cmplog-routines-pass.cc)
- [instrumentation/cmplog-switches-pass.cc](instrumentation/cmplog-switches-pass.cc)
- [instrumentation/compare-transform-pass.so.cc](instrumentation/compare-transform-pass.so.cc)
- [instrumentation/injection-pass.cc](instrumentation/injection-pass.cc)
- [instrumentation/split-compares-pass.so.cc](instrumentation/split-compares-pass.so.cc)
- [instrumentation/split-switches-pass.so.cc](instrumentation/split-switches-pass.so.cc)
- [test/test-llvm-lto-path.c](test/test-llvm-lto-path.c)
- [test/test-llvm-lto-path.sh](test/test-llvm-lto-path.sh)
- [test/test-llvm-pcguard-path.sh](test/test-llvm-pcguard-path.sh)

</details>



## Overview

AFL++ implements LLVM-based instrumentation through compiler passes that transform LLVM Intermediate Representation (IR) during compilation. These passes insert coverage tracking code into the target binary, enabling the fuzzer to observe execution paths through shared memory.

The LLVM instrumentation system consists of:
- **Instrumentation Passes**: Transform LLVM IR to insert coverage hooks ([instrumentation/SanitizerCoveragePCGUARD.so.cc:130-143](), [instrumentation/SanitizerCoverageLTO.so.cc:182-196]()).
- **Runtime Library**: Provides forkserver and coverage tracking implementation via `afl-compiler-rt.o`.
- **Enhancement Passes**: Optional transformations for improved fuzzing including CMPLOG ([instrumentation/cmplog-instructions-pass.cc:67-81](), [instrumentation/cmplog-routines-pass.cc:60-74]()), LAF-Intel ([instrumentation/split-compares-pass.so.cc:56-66]()), and dictionary extraction ([instrumentation/afl-llvm-dict2file.so.cc:77-91]()).

**Scope**: This page focuses on LLVM-specific instrumentation mechanisms including PC-GUARD mode, LTO mode, and LLVM instrumentation features. For the `afl-cc` compiler wrapper, see page 2.1. For GCC plugin instrumentation, see page 2.3. For runtime library details, see page 2.4.

**LLVM Version Support**: AFL++ supports LLVM versions up to 20+. LLVM 13+ is required for full PC-GUARD support, and LLVM 12+ is required for LTO support ([instrumentation/README.lto.md:5-13](), [instrumentation/SanitizerCoveragePCGUARD.so.cc:82-84]()).

Sources: [instrumentation/SanitizerCoveragePCGUARD.so.cc:1-100](), [instrumentation/README.lto.md:1-13]()

## Architecture Overview

LLVM instrumentation in AFL++ consists of multiple compiler passes that transform LLVM IR during compilation, inserting coverage tracking code. These passes integrate with a runtime library to communicate coverage data back to the fuzzer via shared memory.

### Compilation Flow

```mermaid
graph TD
    SRC["Source Code"]
    AFLCC["afl-cc wrapper"]
    CLANG["clang frontend"]
    
    subgraph "LLVM Pass Pipeline"
        PCGUARD["ModuleSanitizerCoverageAFL::run()<br/>SanitizerCoveragePCGUARD.so"]
        LTO["ModuleSanitizerCoverageLTO::run()<br/>SanitizerCoverageLTO.so"]
        CMPLOG["CmpLogInstructions::hookInstrs()<br/>cmplog-instructions-pass.so"]
        LAF["SplitComparesTransform::run()<br/>split-compares-pass.so"]
        DICT["AFLdict2filePass::run()<br/>afl-llvm-dict2file.so"]
    end
    
    RT["__afl_auto_init()<br/>__afl_map_shm()<br/>afl-compiler-rt.o"]
    BINARY["Instrumented Binary<br/>+ __afl_area_ptr<br/>+ __afl_prev_loc"]
    
    SRC --> AFLCC
    AFLCC --> CLANG
    CLANG --> PCGUARD
    CLANG --> LTO
    CLANG --> CMPLOG
    CLANG --> LAF
    CLANG --> DICT
    
    PCGUARD --> RT
    LTO --> RT
    
    RT --> BINARY
```

**Compilation Pipeline**: `afl-cc` invokes clang with flags to load LLVM passes. Each pass's `run()` method transforms LLVM IR by inserting calls to runtime functions ([instrumentation/SanitizerCoveragePCGUARD.so.cc:252-285](), [instrumentation/cmplog-instructions-pass.cc:76-77]()). The runtime library provides the shared memory setup and coverage tracking globals like `__afl_area_ptr` which is accessed via `hoistMapPointerLoad` ([instrumentation/afl-llvm-common.h:153-188]()).

Sources: [instrumentation/SanitizerCoveragePCGUARD.so.cc:252-285](), [instrumentation/cmplog-instructions-pass.cc:85-106](), [instrumentation/afl-llvm-common.h:153-188]()

### Instrumentation Mode Selection

AFL++ selects instrumentation mode based on LLVM version and toolchain capabilities:

| Mode | LLVM Version | Requirements | Pass Class | Default |
|------|--------------|--------------|-----------|---------|
| **LTO** | 12+ | `ld.lld`, `-flto=full\|thin` support | `ModuleSanitizerCoverageLTO` | If available |
| **PCGUARD** | 13+ | Standard clang | `ModuleSanitizerCoverageAFL` | Yes |

**Selection Logic**: 
- LLVM version detection is performed during build time to enable specific features.
- LTO mode provides collision-free coverage by instrumenting at link time when all files are pre-compiled ([instrumentation/README.lto.md:37-44]()).

Sources: [instrumentation/SanitizerCoveragePCGUARD.so.cc:116-122](), [instrumentation/SanitizerCoverageLTO.so.cc:186-190](), [instrumentation/README.lto.md:37-44]()

## Instrumentation Passes

### Coverage Instrumentation Passes

AFL++ provides primary coverage instrumentation passes targeting different LLVM versions and optimization scenarios.

#### PC-GUARD Mode (SanitizerCoveragePCGUARD.so)

PC-GUARD mode implements LLVM's SanitizerCoverage infrastructure using guard-based instrumentation. Each basic block receives a unique guard variable; the runtime uses guard callbacks to track coverage.

**Pass Registration**

The pass registers via `llvmGetPassPluginInfo()` ([instrumentation/SanitizerCoveragePCGUARD.so.cc:208-250]()):

```cpp
PassPluginLibraryInfo llvmGetPassPluginInfo() {
  return {LLVM_PLUGIN_API_VERSION, "SanitizerCoveragePCGUARD", "v0.2",
    [](PassBuilder &PB) {
      PB.registerOptimizerEarlyEPCallback(
        [](ModulePassManager &MPM, OptimizationLevel OL) {
          MPM.addPass(ModuleSanitizerCoverageAFL());
        });
    }};
}
```

**Class Structure**

`ModuleSanitizerCoverageAFL` ([instrumentation/SanitizerCoveragePCGUARD.so.cc:130-185]()):

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `run()` | Pass entry point, initializes environment | [instrumentation/SanitizerCoveragePCGUARD.so.cc:252-285]() |
| `instrumentModule()` | Iterates functions, filters by allowlist | [instrumentation/SanitizerCoveragePCGUARD.so.cc:287-450]() |
| `instrumentFunction()` | Splits critical edges, collects blocks | [instrumentation/SanitizerCoveragePCGUARD.so.cc:452-600]() |
| `InjectCoverage()` | Determines which blocks to instrument | [instrumentation/SanitizerCoveragePCGUARD.so.cc:724-900]() |
| `CreateFunctionLocalArrays()` | Creates `__sancov_gen_*` guard arrays | [instrumentation/SanitizerCoveragePCGUARD.so.cc:1102-1186]() |
| `InjectCoverageAtBlock()` | Inserts `__sanitizer_cov_trace_pc_guard()` call | [instrumentation/SanitizerCoveragePCGUARD.so.cc:1188-1300]() |

Sources: [instrumentation/SanitizerCoveragePCGUARD.so.cc:130-285](), [instrumentation/SanitizerCoveragePCGUARD.so.cc:1188-1300]()

#### LTO Mode (SanitizerCoverageLTO.so)

LTO mode instruments during link-time optimization, enabling whole-program analysis and collision-free edge coverage ([instrumentation/README.lto.md:1-26]()).

**Pass Registration**

Registers for the pass pipeline via `PassBuilder` callbacks ([instrumentation/SanitizerCoverageLTO.so.cc:327-350]()):

```cpp
PassPluginLibraryInfo llvmGetPassPluginInfo() {
  return {LLVM_PLUGIN_API_VERSION, "SanitizerCoverageLTO", "v0.1",
    [](PassBuilder &PB) {
      PB.registerFullLinkTimeOptimizationLastEPCallback(
        [](ModulePassManager &MPM, OptimizationLevel OL) {
          MPM.addPass(ModuleSanitizerCoverageLTO());
        });
    }};
}
```

**Coverage Implementation**

`InjectCoverage()` ([instrumentation/SanitizerCoverageLTO.so.cc:1005-1382]()) inserts edge coverage tracking. It uses sequential edge IDs assigned during the link phase to guarantee no collisions. The pass can be configured to use inline 8-bit counters or boolean flags via command line options `lto-coverage-inline-8bit-counters` and `lto-coverage-inline-bool-flag` ([instrumentation/SanitizerCoverageLTO.so.cc:112-125]()).

Sources: [instrumentation/SanitizerCoverageLTO.so.cc:327-350](), [instrumentation/SanitizerCoverageLTO.so.cc:112-125](), [instrumentation/README.lto.md:46-49]()

### CmpLog Instrumentation Passes

CmpLog passes instrument comparison operations to log operand values, enabling RedQueen-style solving of complex comparisons.

#### cmplog-instructions-pass

Instruments `ICmpInst` instructions to log their operands ([instrumentation/cmplog-instructions-pass.cc:225-235]()). It skips loop conditions using `LoopInfo` for robust detection via `IsLoopCondition` ([instrumentation/cmplog-instructions-pass.cc:126-141]()).

**Hook Functions:**
- `__cmplog_ins_hook2`: 16-bit comparisons ([instrumentation/cmplog-instructions-pass.cc:181-183]())
- `__cmplog_ins_hook4`: 32-bit comparisons ([instrumentation/cmplog-instructions-pass.cc:185-187]())
- `__cmplog_ins_hook8`: 64-bit comparisons ([instrumentation/cmplog-instructions-pass.cc:189-191]())

Sources: [instrumentation/cmplog-instructions-pass.cc:123-242]()

#### cmplog-routines-pass

Instruments calls to standard comparison functions like `strcmp`, `memcmp`, and `strncmp` ([instrumentation/cmplog-routines-pass.cc:208-225]()). It inserts hooks like `__cmplog_rtn_hook` and `__cmplog_rtn_hook_n` ([instrumentation/cmplog-routines-pass.cc:113-143]()).

Sources: [instrumentation/cmplog-routines-pass.cc:101-230]()

### LAF-Intel Transformation Passes

LAF-Intel transforms complex comparisons into simpler forms that are easier for evolutionary fuzzing to solve.

#### split-compares-pass.so

Recursively splits multi-byte integer comparisons into chains of byte-wise comparisons ([instrumentation/split-compares-pass.so.cc:81-92]()). It also handles floating-point comparisons by converting them to integer comparisons in `simplifyFPCompares` ([instrumentation/split-compares-pass.so.cc:184-250]()).

Sources: [instrumentation/split-compares-pass.so.cc:56-92](), [instrumentation/split-compares-pass.so.cc:184-250]()

#### compare-transform-pass.so

Transforms calls to comparison functions like `strcmp` and `memcmp` into byte-by-byte comparison loops ([instrumentation/compare-transform-pass.so.cc:183-250]()). It targets a wide variety of functions including `xmlStrcmp`, `curl_strequal`, and `g_strcmp0` ([instrumentation/compare-transform-pass.so.cc:183-187]()).

Sources: [instrumentation/compare-transform-pass.so.cc:74-121](), [instrumentation/compare-transform-pass.so.cc:183-250]()

#### split-switches-pass.so

Transforms `switch` statements into chains of binary comparisons ([instrumentation/split-switches-pass.so.cc:123-240]()). It recursively converts cases into node blocks that check individual bytes of the switch value ([instrumentation/split-switches-pass.so.cc:148-162]()).

Sources: [instrumentation/split-switches-pass.so.cc:58-90](), [instrumentation/split-switches-pass.so.cc:123-240]()

### Utility Passes

#### afl-llvm-dict2file.so

Extracts string and numeric constants to create fuzzing dictionaries ([instrumentation/afl-llvm-dict2file.so.cc:77-91]()). This implements the **AUTODICTIONARY** feature described in LTO mode documentation ([instrumentation/README.lto.md:135-143]()).

**Extraction Logic**:
- **CmpInst**: Extracts constant operands from integer comparisons ([instrumentation/afl-llvm-dict2file.so.cc:245-260]()).
- **CallInst**: Extracts string literals from calls to functions like `strcmp` or `memcmp` ([instrumentation/afl-llvm-dict2file.so.cc:242-243]()).
- **Memcpy**: Hooks `llvm.memcpy` to catch local array initializations ([instrumentation/afl-llvm-dict2file.so.cc:222-234]()).

Sources: [instrumentation/afl-llvm-dict2file.so.cc:157-260](), [instrumentation/README.lto.md:135-143]()

## Filtering and Common Utilities

AFL++ provides common utilities for instrumentation passes in `afl-llvm-common.cc`.

### Allowlist and Denylist Filtering

The `initInstrumentList` function reads environment variables to filter which functions or files are instrumented ([instrumentation/afl-llvm-common.cc:207-212]()).

| Variable | Purpose |
|----------|---------|
| `AFL_LLVM_ALLOWLIST` | List of files/functions to instrument ([instrumentation/afl-llvm-common.cc:213]()) |
| `AFL_LLVM_DENYLIST` | List of files/functions to exclude ([instrumentation/afl-llvm-common.cc:216]()) |

**Format**: Supports `fun:` for functions and `src:` for source files. It handles mangled names and strips Rust hashes for matching ([instrumentation/afl-llvm-common.cc:50-75](), [instrumentation/afl-llvm-common.cc:258-264]()).

Sources: [instrumentation/afl-llvm-common.cc:50-75](), [instrumentation/afl-llvm-common.cc:207-264](), [instrumentation/README.instrument_list.md:54-68]()

### Function Analysis

- **isIgnoreFunction**: Identifies internal functions (e.g., `asan.`, `llvm.`, `__afl`) that should never be instrumented ([instrumentation/afl-llvm-common.cc:158-205]()).
- **calcCyclomaticComplexity**: Calculates the complexity of a function ($V(G) = E - N + 2P$) to guide instrumentation ([instrumentation/afl-llvm-common.cc:77-132]()).

Sources: [instrumentation/afl-llvm-common.cc:77-205]()

### Shared Memory Access Helpers

AFL++ provides helper functions to handle the shared memory bitmap pointer within LLVM passes.

```mermaid
graph LR
    subgraph "Code Entity Space"
        HMPL["hoistMapPointerLoad()"]
        SAP["setNoSanitizeMetadata()"]
        MAP_PTR["__afl_area_ptr"]
        F["llvm::Function"]
    end

    subgraph "Instrumentation Action"
        PREAMBLE["Create BasicBlock 'afl.entry'"]
        LOAD["Create Load"]
        MARK["Mark Invariant"]
        EXCL["Exclude Sanitizers"]
    end

    F --> HMPL
    HMPL --> PREAMBLE
    PREAMBLE --> LOAD
    LOAD --> MAP_PTR
    LOAD --> MARK
    HMPL --> SAP
    SAP --> EXCL
```

**hoistMapPointerLoad**: Loads `__afl_area_ptr` once at the function entry to minimize overhead and avoid displacement by other passes ([instrumentation/afl-llvm-common.h:153-188]()). It creates a preamble basic block named `afl.entry` ([instrumentation/afl-llvm-common.h:159-171]()).

Sources: [instrumentation/afl-llvm-common.h:153-188]()

## Coverage Strategies

### Path Coverage (LTO/PCGUARD)

Setting `AFL_LLVM_LTO_PATH` or `AFL_LLVM_PATH` enables Ball-Larus per-function path coverage in addition to edge coverage ([instrumentation/README.lto.md:163-167]()).

| Mode | Behaviour |
|------|-----------|
| **Relaxed (1)** | Guard-only BBs collapse via `max()` instead of `sum()` ([instrumentation/README.lto.md:176]()). |
| **Restricted (2)** | Only collapse 2-successor guard-only BBs ([instrumentation/README.lto.md:177]()). |

Sources: [instrumentation/README.lto.md:163-180]()

### Advanced Variants

| Strategy | Environment Variable | Implementation |
|----------|----------------------|----------------|
| **N-Gram** | `AFL_LLVM_NGRAM_SIZE` | Tracks previous $n$ locations to differentiate paths. |
| **Context (CTX)** | `AFL_LLVM_CTX` | XORs the caller's ID into the edge ID for context sensitivity. |
| **NeverZero** | `AFL_LLVM_SKIP_NEVERZERO` | Ensures edge counters do not wrap to 0 (default behavior). |

Sources: [instrumentation/SanitizerCoveragePCGUARD.so.cc:112-115](), [instrumentation/README.lto.md:163-180]()

---

# Page: GCC Plugin Instrumentation

# GCC Plugin Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GNUmakefile](GNUmakefile)
- [GNUmakefile.gcc_plugin](GNUmakefile.gcc_plugin)
- [GNUmakefile.llvm](GNUmakefile.llvm)
- [instrumentation/README.cmplog.md](instrumentation/README.cmplog.md)
- [instrumentation/README.gcc_plugin.md](instrumentation/README.gcc_plugin.md)
- [instrumentation/README.laf-intel.md](instrumentation/README.laf-intel.md)
- [instrumentation/README.persistent_mode.md](instrumentation/README.persistent_mode.md)
- [instrumentation/afl-gcc-cmplog-pass.so.cc](instrumentation/afl-gcc-cmplog-pass.so.cc)
- [instrumentation/afl-gcc-cmptrs-pass.so.cc](instrumentation/afl-gcc-cmptrs-pass.so.cc)
- [instrumentation/afl-gcc-common.h](instrumentation/afl-gcc-common.h)
- [instrumentation/afl-gcc-pass.so.cc](instrumentation/afl-gcc-pass.so.cc)

</details>



This page covers the GCC-based instrumentation backend for AFL++: how it works, what passes it runs, and how to configure it. It describes the plugin shared objects built from the `instrumentation/` directory and invoked via the `afl-cc` compiler wrapper (aliased as `afl-gcc-fast`/`afl-g++-fast`).

For the LLVM-based equivalent, see [2.2. LLVM-based Instrumentation](). For how the compiler wrapper selects between backends, see [2.1. Compiler Wrapper (afl-cc)](). For the runtime library that these plugins instrument against, see [2.4. Runtime Library and Coverage Hooks]().

---

## Overview

AFL++ provides GCC-specific instrumentation through three GCC plugin shared objects, each implementing a GIMPLE-level optimization pass. All three share a common base class defined in `afl-gcc-common.h`. The plugins are loaded by the compiler wrapper and inject instrumentation code during compilation, before the final object file is produced.

**Plugin summary:**

| Plugin file | Pass name | Purpose |
|---|---|---|
| `afl-gcc-pass.so` | `afl` | Basic block edge-coverage instrumentation |
| `afl-gcc-cmplog-pass.so` | `aflcmplog` | Comparison operand logging (CMPLOG) |
| `afl-gcc-cmptrs-pass.so` | `aflcmptrs` | Comparison routine hook injection |

All three passes are registered after the SSA pass (`reference_pass_name = "ssa"`, `PASS_POS_INSERT_AFTER`).

Sources: [instrumentation/afl-gcc-pass.so.cc:141-153](), [instrumentation/afl-gcc-cmplog-pass.so.cc:38-51](), [instrumentation/afl-gcc-cmptrs-pass.so.cc:38-51](), [GNUmakefile.gcc_plugin:112-114]()

---

## Common Infrastructure: `afl_base_pass`

All three plugins include `afl-gcc-common.h`, which defines the `afl_base_pass` struct. This is a `gimple_opt_pass` subclass that all three plugin passes inherit from.

**Diagram: Pass inheritance and shared infrastructure**

Title: "GCC Plugin Class Hierarchy"
```mermaid
classDiagram
    class "gimple_opt_pass" {
    }
    class "afl_base_pass" {
        +bool "be_quiet"
        +bool "debug"
        +list "allowListFiles"
        +list "allowListFunctions"
        +list "denyListFiles"
        +list "denyListFunctions"
        +initInstrumentList()
        +isInInstrumentList(function)
        +isIgnoreFunction(function)
    }
    class "afl_pass" {
        +unsigned "inst_ratio"
        +bool "out_of_line"
        +bool "neverZero"
        +unsigned "inst_blocks"
        +execute(function)
        +instrument_block_p(function, basic_block)
    }
    class "afl_cmplog_pass" {
        +tree "t8u"
        +tree "cmplog_hooks[6]"
        +cmplog_hook(i)
        +insert_cmplog_call(gsi, code, lhs, rhs)
        +execute(function)
    }
    class "afl_cmptrs_pass" {
        +tree "tp8u"
        +tree "cmptrs_hooks[5]"
        +cmptrs_hook(i)
        +is_c_string(tree)
        +is_gxx_std_string(tree)
        +execute(function)
    }
    "gimple_opt_pass" <|-- "afl_base_pass"
    "afl_base_pass" <|-- "afl_pass"
    "afl_base_pass" <|-- "afl_cmplog_pass"
    "afl_base_pass" <|-- "afl_cmptrs_pass"
```

Sources: [instrumentation/afl-gcc-common.h:83-104](), [instrumentation/afl-gcc-pass.so.cc:155-184](), [instrumentation/afl-gcc-cmplog-pass.so.cc:53-68](), [instrumentation/afl-gcc-cmptrs-pass.so.cc:53-70]()

### Allow/Deny List Parsing

`afl_base_pass::initInstrumentList()` reads one of several environment variables to populate allow or deny lists of source files and function names. These control which functions the pass instruments.

The variable lookup order is:

**Allowlist variables** (checked in order, first match wins):
1. `AFL_GCC_ALLOWLIST` [instrumentation/afl-gcc-common.h:155-156]()
2. `AFL_GCC_INSTRUMENT_FILE` [instrumentation/afl-gcc-common.h:157-157]()
3. `AFL_GCC_WHITELIST` [instrumentation/afl-gcc-common.h:158-158]()
4. `AFL_LLVM_ALLOWLIST` [instrumentation/afl-gcc-common.h:159-159]()
5. `AFL_LLVM_INSTRUMENT_FILE` [instrumentation/afl-gcc-common.h:160-160]()
6. `AFL_LLVM_WHITELIST` [instrumentation/afl-gcc-common.h:161-161]()

**Denylist variables** (checked in order, first match wins):
1. `AFL_GCC_DENYLIST` [instrumentation/afl-gcc-common.h:162-162]()
2. `AFL_GCC_BLOCKLIST` [instrumentation/afl-gcc-common.h:163-163]()
3. `AFL_LLVM_DENYLIST` [instrumentation/afl-gcc-common.h:164-164]()
4. `AFL_LLVM_BLOCKLIST` [instrumentation/afl-gcc-common.h:165-165]()

Setting both an allowlist and a denylist simultaneously is a fatal error [instrumentation/afl-gcc-common.h:167-170]().

List file format:
- Lines starting with `fun:` or `function:` specify function names [instrumentation/afl-gcc-common.h:206-215]().
- Lines starting with `src:` or `source:` specify source file names [instrumentation/afl-gcc-common.h:216-226]().
- Lines with `/` or `.` are automatically classified as filenames [instrumentation/afl-gcc-common.h:237-240]().
- `#` begins a comment; whitespace is stripped [instrumentation/afl-gcc-common.h:187-192]().

Sources: [instrumentation/afl-gcc-common.h:154-258]()

### `isInInstrumentList`

`isInInstrumentList(function *F)` is called at the top of every `execute()` method. It returns `false` if the function:
- Matches an entry in `isIgnoreFunction` (internal AFL/sanitizer/fuzzer prefixes like `__afl_`, `asan.`, `__cmplog`, etc.) [instrumentation/afl-gcc-common.h:108-152]()
- Matches a denylist entry [instrumentation/afl-gcc-common.h:261-321]()
- Fails to match an allowlist entry when one is configured [instrumentation/afl-gcc-common.h:261-321]()

Sources: [instrumentation/afl-gcc-common.h:108-321]()

---

## Pass 1: `afl_pass` — Edge Coverage Instrumentation

Defined in `instrumentation/afl-gcc-pass.so.cc`. Implements basic block instrumentation that updates the AFL++ coverage bitmap on every edge transition.

### How Instrumentation Works

The pass iterates over all basic blocks in a function. For each block that passes `instrument_block_p`, it generates a random block identifier (`bid = AFL_R(MAP_SIZE)`) and inserts instrumentation code [instrumentation/afl-gcc-pass.so.cc:222-240]().

**Diagram: Instrumentation data flow at a single basic block**

Title: "Instrumentation Logic in afl_pass"
```mermaid
flowchart TD
    A["basic_block entered"] --> B["load __afl_prev_loc -> ploc"]
    B --> C["indx = (sizetype)ploc XOR bid"]
    C --> D["ntry = &map_ptr[indx]"]
    D --> E{"neverZero?"}
    E -- "yes" --> F["cntr = *ntry\ncntr += 1 with overflow check\nif overflow: cntr += overflow_flag\n*ntry = cntr"]
    E -- "no" --> G["atomic_fetch_add_1(ntry, 1)"]
    F --> H["__afl_prev_loc = bid >> 1"]
    G --> H
```

Sources: [instrumentation/afl-gcc-pass.so.cc:222-336]()

#### Inline Mode (default)

In inline mode (`out_of_line == false`), the pass expands the full `__afl_trace` logic directly into GIMPLE statements within the function. The variables involved are:

- `__afl_prev_loc` — thread-local `u32` variable tracking the previous block ID [instrumentation/afl-gcc-pass.so.cc:99-101]()
- `__afl_area_ptr` — global pointer to the coverage bitmap (shared memory) [instrumentation/afl-gcc-pass.so.cc:102-105]()

At function entry, `__afl_area_ptr` is loaded into a local `map_ptr` temporary on the entry edge [instrumentation/afl-gcc-pass.so.cc:537-570]().

Sources: [instrumentation/afl-gcc-pass.so.cc:224-336]()

#### Out-of-Line Mode

When `AFL_GCC_OUT_OF_LINE` is set, the pass emits a call to the `__afl_trace` runtime function instead of expanding inline [instrumentation/afl-gcc-pass.so.cc:160-164](). This is slower but simpler. The `__afl_trace` function is declared with signature `void __afl_trace(uint16_t)` [instrumentation/afl-gcc-pass.so.cc:522-535]().

Sources: [instrumentation/afl-gcc-pass.so.cc:214-220]()

### `instrument_block_p`

A block is skipped if:
1. `AFL_R(100) >= inst_ratio` — random sampling according to `AFL_INST_RATIO` [instrumentation/afl-gcc-pass.so.cc:75-77]()
2. All predecessors of the block have only a single successor (the block is not at a true branch target) [instrumentation/afl-gcc-pass.so.cc:79-80]()

Sources: [instrumentation/afl-gcc-pass.so.cc:470-500]()

### `returns_twice` / `setjmp` Handling

Blocks containing calls with the `ECF_RETURNS_TWICE` flag (such as `setjmp`) require special treatment. Normal instrumentation inserted before the call would be re-entered on `longjmp` returns, causing incorrect coverage. The pass handles this by splitting the block [instrumentation/afl-gcc-pass.so.cc:340-419]().

**Diagram: setjmp/returns_twice trampoline construction**

Title: "Handling ECF_RETURNS_TWICE Blocks"
```mermaid
flowchart LR
    subgraph "Before split"
        P1["pred (normal)"]
        P2["pred (longjmp / EDGE_ABNORMAL)"]
        BB["bb (setjmp call inside)"]
        P1 --> BB
        P2 --> BB
    end
    subgraph "After split"
        Q1["pred (normal)"]
        Q2["pred (longjmp / EDGE_ABNORMAL)"]
        TRAMP["trampoline bb\n(instrumentation inserted here)"]
        ORIG["original bb\n(setjmp call)"]
        Q1 --> TRAMP
        TRAMP --> ORIG
        Q2 --> ORIG
    end
```

Sources: [instrumentation/afl-gcc-pass.so.cc:340-419]()

### NeverZero Counter

By default (`AFL_GCC_SKIP_NEVERZERO` not set), the pass ensures the coverage counter never wraps back to zero. It uses GCC's `IFN_ADD_OVERFLOW` builtin: if adding 1 overflows, it adds the overflow flag again (resulting in 1 instead of 0) [instrumentation/afl-gcc-pass.so.cc:262-317]().

Sources: [instrumentation/afl-gcc-pass.so.cc:165-166](), [instrumentation/afl-gcc-pass.so.cc:262-317]()

---

## Pass 2: `afl_cmplog_pass` — Comparison Logging

Defined in `instrumentation/afl-gcc-cmplog-pass.so.cc`. Logs the operands of comparison operations into a separate shared memory region, enabling RedQueen mutation.

### What It Instruments

The pass scans basic block statements:

- **`GIMPLE_COND`**: Calls a `__cmplog_ins_hookN` function with the left and right operands of the condition and an `attr` byte encoding the comparison operator [instrumentation/afl-gcc-cmplog-pass.so.cc:296-320]().
- **`GIMPLE_SWITCH`**: For each case label, calls a hook with the switch index and the case value [instrumentation/afl-gcc-cmplog-pass.so.cc:322-352]().

Sources: [instrumentation/afl-gcc-cmplog-pass.so.cc:296-352]()

### Hook Selection by Operand Size

`cmplog_hook(i)` returns the correct runtime function declaration for the operand size:

| Index | Runtime function | Operand type |
|---|---|---|
| 0 | `__cmplog_ins_hookN` | Non-power-of-2 / 128-bit [instrumentation/afl-gcc-cmplog-pass.so.cc:88-97]() |
| 1 | `__cmplog_ins_hook1` | 8-bit [instrumentation/afl-gcc-cmplog-pass.so.cc:99-103]() |
| 2 | `__cmplog_ins_hook2` | 16-bit [instrumentation/afl-gcc-cmplog-pass.so.cc:105-109]() |
| 3 | `__cmplog_ins_hook4` | 32-bit [instrumentation/afl-gcc-cmplog-pass.so.cc:111-115]() |
| 4 | `__cmplog_ins_hook8` | 64-bit [instrumentation/afl-gcc-cmplog-pass.so.cc:117-121]() |
| 5 | `__cmplog_ins_hook16` | 128-bit [instrumentation/afl-gcc-cmplog-pass.so.cc:123-131]() |

Sources: [instrumentation/afl-gcc-cmplog-pass.so.cc:70-144]()

---

## Pass 3: `afl_cmptrs_pass` — Comparison Routine Hooks

Defined in `instrumentation/afl-gcc-cmptrs-pass.so.cc`. Intercepts calls to comparison routines.

### What It Instruments

The pass scans `GIMPLE_CALL` statements. It hooks calls where arguments are recognized string types [instrumentation/afl-gcc-cmptrs-pass.so.cc:240-320]():

| Hook index | Runtime function | Triggered when |
|---|---|---|
| 0 | `__cmplog_rtn_hook` | Generic pointer comparisons [instrumentation/afl-gcc-cmptrs-pass.so.cc:92-94]() |
| 1 | `__cmplog_rtn_gcc_stdstring_stdstring` | Two GCC `std::string` args [instrumentation/afl-gcc-cmptrs-pass.so.cc:96-98]() |
| 2 | `__cmplog_rtn_gcc_stdstring_cstring` | GCC `std::string` + `char*` [instrumentation/afl-gcc-cmptrs-pass.so.cc:100-102]() |
| 3 | `__cmplog_rtn_llvm_stdstring_stdstring` | Two LLVM `std::string` args [instrumentation/afl-gcc-cmptrs-pass.so.cc:104-106]() |
| 4 | `__cmplog_rtn_llvm_stdstring_cstring` | LLVM `std::string` + `char*` [instrumentation/afl-gcc-cmptrs-pass.so.cc:108-110]() |

Sources: [instrumentation/afl-gcc-cmptrs-pass.so.cc:90-115](), [instrumentation/afl-gcc-cmptrs-pass.so.cc:240-320]()

---

## Data Flow: All Three Passes Together

**Diagram: GCC plugin passes during compilation**

Title: "GCC Instrumentation Pipeline"
```mermaid
flowchart TD
    SRC["Source file (.c / .cpp)"]
    GCC["gcc / g++ (invoked via afl-cc / afl-gcc-fast)"]
    SSA["GCC SSA pass"]
    AFL["afl_pass\n(afl-gcc-pass.so)"]
    CMPLOG["afl_cmplog_pass\n(afl-gcc-cmplog-pass.so)"]
    CMPTRS["afl_cmptrs_pass\n(afl-gcc-cmptrs-pass.so)"]
    OBJ["instrumented .o"]
    RT["afl-compiler-rt.o\n(__afl_trace, __afl_area_ptr)"]
    CMPRT["compiler-rt hooks\n(__cmplog_ins_hookN)"]
    BIN["final binary"]

    SRC --> GCC
    GCC --> SSA
    SSA --> AFL
    SSA --> CMPLOG
    SSA --> CMPTRS
    AFL --> OBJ
    CMPLOG --> OBJ
    CMPTRS --> OBJ
    OBJ --> BIN
    RT --> BIN
    CMPRT --> BIN
```

Sources: [instrumentation/afl-gcc-pass.so.cc:64-70](), [instrumentation/afl-gcc-cmplog-pass.so.cc:48-51](), [instrumentation/afl-gcc-cmptrs-pass.so.cc:48-51](), [GNUmakefile.gcc_plugin:144-154]()

---

## Environment Variables Reference

| Variable | Effect |
|---|---|
| `AFL_INST_RATIO` | Probability (%) that any given block is instrumented [instrumentation/afl-gcc-pass.so.cc:60-62](). |
| `AFL_GCC_OUT_OF_LINE` | Use slow call-based instrumentation (`__afl_trace` calls) [instrumentation/afl-gcc-pass.so.cc:160-164](). |
| `AFL_GCC_SKIP_NEVERZERO` | Skip the NeverZero counter logic [instrumentation/afl-gcc-pass.so.cc:165-166](). |
| `AFL_GCC_CMPLOG` | Enable Redqueen/CMPLOG instrumentation [instrumentation/README.gcc_plugin.md:105-107](). |
| `AFL_GCC_ALLOWLIST` | File listing source files/functions to instrument [instrumentation/afl-gcc-common.h:155-156](). |
| `AFL_GCC_DENYLIST` | File listing source files/functions to skip [instrumentation/afl-gcc-common.h:162-162](). |

Sources: [instrumentation/afl-gcc-pass.so.cc:157-166](), [instrumentation/afl-gcc-common.h:154-170]()

---

## Persistent Mode and Deferred Forkserver

`afl-gcc-fast` supports persistent mode and deferred forkserver macros via the `afl-compiler-rt.o` library:

- `__AFL_LOOP(N)` — persistent mode loop; the target runs up to `N` iterations [instrumentation/README.persistent_mode.md:139-148]().
- `__AFL_INIT()` — deferred forkserver initialization point [instrumentation/README.persistent_mode.md:117-120]().
- `__AFL_FUZZ_TESTCASE_BUF` / `__AFL_FUZZ_TESTCASE_LEN` — shared memory input buffer [instrumentation/README.persistent_mode.md:181-197]().

Sources: [instrumentation/README.persistent_mode.md:1-200](), [GNUmakefile.gcc_plugin:144-154]()

---

# Page: Runtime Library and Coverage Hooks

# Runtime Library and Coverage Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/env_variables.md](docs/env_variables.md)
- [include/config.h](include/config.h)
- [include/coverage-32.h](include/coverage-32.h)
- [include/coverage-64.h](include/coverage-64.h)
- [include/envs.h](include/envs.h)
- [include/sharedmem.h](include/sharedmem.h)
- [include/snapshot-inl.h](include/snapshot-inl.h)
- [include/t1ha_bits.h](include/t1ha_bits.h)
- [include/types.h](include/types.h)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)
- [src/afl-sharedmem.c](src/afl-sharedmem.c)
- [src/hashmap.c](src/hashmap.c)
- [test-instr.c](test-instr.c)
- [utils/afl_network_proxy/afl-network-client.c](utils/afl_network_proxy/afl-network-client.c)
- [utils/afl_network_proxy/afl-network-server.c](utils/afl_network_proxy/afl-network-server.c)
- [utils/afl_untracer/afl-untracer.c](utils/afl_untracer/afl-untracer.c)

</details>



## Purpose and Scope

This page documents the AFL++ runtime library (`afl-compiler-rt.o`) and its coverage tracking implementation. The runtime library is compiled once and linked into all instrumented target binaries. It provides the essential infrastructure for coverage-guided fuzzing, including forkserver initialization, shared memory setup, and instrumentation hooks that record execution paths.

For information about how the compiler wrapper integrates this runtime, see [Compiler Wrapper (afl-cc)](./2.1). For details on the LLVM and GCC instrumentation passes that invoke these hooks, see [LLVM-based Instrumentation](./2.2) and [GCC Plugin Instrumentation](./2.3).

## Overview

The runtime library is implemented in [instrumentation/afl-compiler-rt.o.c:1-3500]() and serves as the execution-time component of AFL++ instrumentation. Every instrumented binary links against this object file, which provides:

1.  **Forkserver implementation** - Efficient process forking for fuzzing [instrumentation/afl-compiler-rt.o.c:2400-2700]()
2.  **Shared memory management** - Coverage bitmap allocation and attachment [instrumentation/afl-compiler-rt.o.c:450-700]()
3.  **Coverage tracking hooks** - Functions called by instrumented code to record edges [instrumentation/afl-compiler-rt.o.c:329-349]()
4.  **IJON and CMPLOG support** - Additional runtime features for advanced fuzzing [instrumentation/afl-compiler-rt.o.c:231-238](), [instrumentation/afl-compiler-rt.o.c:242-250]()
5.  **Persistent mode infrastructure** - Support for in-process fuzzing [instrumentation/afl-compiler-rt.o.c:1800-2200]()

The compiler wrapper automatically links this runtime into targets via the `insert_object` logic in [src/afl-cc.c:231-258]().

**Key Runtime Components:**

Title: AFL++ Runtime Component Interaction
```mermaid
graph TB
    TARGET["Instrumented Target Binary"]
    RUNTIME["afl-compiler-rt.o<br/>Runtime Library"]
    FORKSERVER["__afl_forkserver<br/>Process Management"]
    SHM["Shared Memory<br/>__afl_area_ptr"]
    HOOKS["Coverage Hooks<br/>__afl_trace, PC-GUARD"]
    
    TARGET -->|"links against"| RUNTIME
    RUNTIME -->|"initializes"| FORKSERVER
    RUNTIME -->|"attaches to"| SHM
    RUNTIME -->|"provides"| HOOKS
    HOOKS -->|"write to"| SHM
    FORKSERVER -->|"communicates via pipes"| FUZZER["afl-fuzz"]
    SHM -->|"shared with"| FUZZER
```

Sources: [instrumentation/afl-compiler-rt.o.c:1-100](), [src/afl-cc.c:231-258]()

## Initialization and Bootstrap

The runtime library uses GCC/Clang constructor attributes to initialize before `main()` executes. This ensures the forkserver is ready before any application code runs.

### Constructor Priority Ordering

Title: Runtime Initialization Priorities
```mermaid
graph LR
    CTOR3["Constructor Priority 3<br/>__afl_auto_early()"]
    CTOR5["Constructor Priority 5<br/>__afl_auto_init()"]
    MAIN["main()"]
    
    CTOR3 -->|"early initialization"| CTOR5
    CTOR5 -->|"forkserver ready"| MAIN
```

The initialization sequence is defined by priority constants in [instrumentation/afl-compiler-rt.o.c:143-144]():

*   `CTOR_PRIO 3` - Early constructor for initial setup.
*   `EARLY_FS_PRIO 5` - Forkserver initialization priority.

### Initialization Functions

| Function | Priority | Purpose | Location |
| :--- | :--- | :--- | :--- |
| `__afl_auto_early()` | 3 | Early runtime setup, IJON initialization | [instrumentation/afl-compiler-rt.o.c:2800-3000]() |
| `__afl_auto_init()` | 5 | Forkserver startup, shared memory attachment | [instrumentation/afl-compiler-rt.o.c:3100-3400]() |

The initialization guards prevent duplicate execution:
*   `__afl_already_initialized_early` - Early init marker [instrumentation/afl-compiler-rt.o.c:302]()
*   `__afl_already_initialized_init` - Main init marker [instrumentation/afl-compiler-rt.o.c:303]()

Sources: [instrumentation/afl-compiler-rt.o.c:143-145](), [instrumentation/afl-compiler-rt.o.c:296-303]()

## Shared Memory Setup

The coverage bitmap is shared between the fuzzer and target via POSIX shared memory (or System V shared memory on older systems). The `__afl_map_shm()` function handles attachment at runtime.

### Memory Attachment Process

Title: Shared Memory Attachment Protocol
```mermaid
sequenceDiagram
    participant Target as "Target Process"
    participant Runtime as "Runtime Library"
    participant Fuzzer as "afl-fuzz"
    
    Note over Fuzzer,Target: Initialization
    Fuzzer->>Fuzzer: Creates shared memory
    Fuzzer->>Fuzzer: Sets SHM_ENV_VAR (e.g., AFL_SHM_ID)
    Target->>Runtime: __afl_auto_init() called
    Runtime->>Runtime: __afl_map_shm()
    Runtime->>Runtime: Reads SHM_ENV_VAR
    alt Using mmap (USEMMAP)
        Runtime->>Runtime: shm_open(id_str)
        Runtime->>Runtime: mmap(__afl_map_addr)
    else Using shmget
        Runtime->>Runtime: shmat(shm_id)
    end
    Runtime->>Runtime: __afl_area_ptr = shared memory
    Note over Runtime: Coverage tracking ready
```

The implementation is in [instrumentation/afl-compiler-rt.o.c:450-700](). The `afl_shm_init` function in [src/afl-sharedmem.c:148-260]() is responsible for creating and configuring the shared memory segment on the fuzzer side.

**Key Global Variables:**

| Variable | Type | Purpose | Location |
| :--- | :--- | :--- | :--- |
| `__afl_area_ptr` | `u8*` | Pointer to coverage bitmap (shared memory) | [instrumentation/afl-compiler-rt.o.c:205]() |
| `__afl_area_initial` | `u8[]` | Initial local buffer before SHM attachment | [instrumentation/afl-compiler-rt.o.c:201]() |
| `__afl_map_size` | `u32` | Size of coverage map in bytes | [instrumentation/afl-compiler-rt.o.c:228]() |
| `__afl_final_loc` | `u32` | Highest edge ID seen (determines map size) | [instrumentation/afl-compiler-rt.o.c:227]() |

### Map Size Determination

The runtime can automatically determine the required map size based on `__afl_final_loc` [instrumentation/afl-compiler-rt.o.c:467-528]():

```c
if (__afl_final_loc) {
    __afl_map_size = __afl_final_loc + 1;  // Size based on highest edge
}
```

The map size can also be overridden via `AFL_MAP_SIZE` environment variable [instrumentation/afl-compiler-rt.o.c:556-578](). The default shared memory size is `DEFAULT_SHMEM_SIZE` (8MB) as defined in [include/config.h:46]().

Sources: [instrumentation/afl-compiler-rt.o.c:450-700](), [instrumentation/afl-compiler-rt.o.c:201-230](), [src/afl-sharedmem.c:148-260](), [include/config.h:46]()

## Coverage Tracking Implementation

AFL++ uses **edge coverage** rather than basic block coverage. Each instrumented location computes an edge ID by XORing the current location with the previous location, creating a unique identifier for each control flow transition.

### Edge Coverage Mechanism

Title: Edge Hashing and Trace Update
```mermaid
graph TB
    subgraph "Instrumented Code"
        BLOCK_A["Basic Block A<br/>ID = 0x1234"]
        BLOCK_B["Basic Block B<br/>ID = 0x5678"]
    end
    
    subgraph "Runtime Tracking"
        PREV["__afl_prev_loc<br/>(thread-local)"]
        MAP["__afl_area_ptr<br/>(coverage bitmap)"]
    end
    
    BLOCK_A -->|"executes"| HOOK1["edge = prev ^ cur<br/>__afl_area_ptr[edge]++"]
    HOOK1 -->|"update"| PREV
    HOOK1 -->|"increment"| MAP
    BLOCK_B -->|"executes"| HOOK2["edge = prev ^ cur<br/>__afl_area_ptr[edge]++"]
    HOOK2 -->|"update"| PREV
    HOOK2 -->|"increment"| MAP
```

### Edge Hashing Algorithm

The edge hash combines previous and current locations [instrumentation/afl-compiler-rt.o.c:329-349]():

```c
void __afl_trace(const u32 x) {
    PREV_LOC_T prev = __afl_prev_loc[0];
    __afl_prev_loc[0] = (x >> 1);  // Right shift for symmetry breaking
    
    u8 *p = &__afl_area_ptr[prev ^ x];  // XOR for edge ID
    
    // NeverZero increment
    u8 c = __builtin_add_overflow(*p, 1, p);
    *p += c;
}
```

**Why right shift?** The `(x >> 1)` ensures that `A->B` and `B->A` edges have different IDs, preventing collisions between forward and backward edges.

### Thread-Local Previous Location

Previous location storage uses thread-local or global storage depending on platform [instrumentation/afl-compiler-rt.o.c:264-272]():

```c
#if defined(__ANDROID__) || defined(__HAIKU__) || defined(NO_TLS)
    PREV_LOC_T __afl_prev_loc[NGRAM_SIZE_MAX];  // Global
#else
    __thread PREV_LOC_T __afl_prev_loc[NGRAM_SIZE_MAX];  // Thread-local
#endif
```

Sources: [instrumentation/afl-compiler-rt.o.c:329-349](), [instrumentation/afl-compiler-rt.o.c:264-272]()

## Hit Count Bucketing

AFL++ doesn't just track whether an edge was hit, but how many times. Hit counts are bucketed into power-of-two ranges to reduce noise from minor execution count variations.

### Bucketing Implementation

The fuzzer applies bucketing when reading the bitmap. The runtime itself performs raw counting, with an optional "NeverZero" feature [instrumentation/afl-compiler-rt.o.c:336-345]():

```c
#if 1  // NeverZero enabled
    u8 c = __builtin_add_overflow(*p, 1, p);
    *p += c;  // Increment by 1, or by 2 if overflow to avoid zero
#else
    ++*p;  // Simple increment
#endif
```

**NeverZero Feature:** Ensures bitmap values never wrap to zero after 256 hits, preserving the "hit" vs "not hit" distinction. When a counter overflows, it increments by 2 instead of wrapping to 0 [instrumentation/afl-compiler-rt.o.c:342-343](). Fuzzer-side bucketing logic is further optimized using lookup tables in the core fuzzer.

Sources: [instrumentation/afl-compiler-rt.o.c:336-345]()

## Forkserver Protocol

The forkserver eliminates the overhead of `execve()` by forking pre-initialized processes. The runtime implements the target side of this protocol.

### Forkserver Communication Flow

Title: Forkserver Control Protocol
```mermaid
sequenceDiagram
    participant Fuzzer as "afl-fuzz"
    participant Parent as "Forkserver<br/>(target parent)"
    participant Child as "Target Child"
    
    Note over Fuzzer,Parent: Initialization
    Fuzzer->>Parent: Start target with<br/>FORKSRV_FD pipes open
    Parent->>Parent: __afl_forkserver()
    Parent->>Fuzzer: Write status=0<br/>(ready signal)
    
    loop Each Execution
        Fuzzer->>Parent: Write 4 bytes<br/>(fork command)
        Parent->>Parent: fork()
        Parent->>Fuzzer: Write child_pid
        Child->>Child: Execute with input
        Child->>Child: Coverage to SHM
        Child->>Child: exit(status)
        Parent->>Parent: waitpid(child)
        Parent->>Fuzzer: Write status
    end
```

### Pipe File Descriptors

The forkserver communicates via two pipes. In the target's view, these are defined by `FORKSRV_FD` in `config.h`:

*   `FORKSRV_FD` (198) - Control pipe for reading commands.
*   `FORKSRV_FD + 1` (199) - Status pipe for writing results.

### Forkserver Main Loop

The implementation in the runtime library handles the target side of the handshake [instrumentation/afl-compiler-rt.o.c:2400-2700](). Recent versions also support a **futex-based handshake** for persistent mode on Linux and MacOS to reduce syscall overhead [instrumentation/afl-compiler-rt.o.c:75-103](), [docs/Changelog.md:91-93](). This protocol uses `AFL_CHILD_RUN` and `AFL_CHILD_DONE` states stored in a shared memory word [include/types.h:75-82]().

Sources: [instrumentation/afl-compiler-rt.o.c:2400-2700](), [instrumentation/afl-compiler-rt.o.c:75-103](), [docs/Changelog.md:91-93](), [include/types.h:75-82]()

## Coverage Hooks for Different Instrumentation Modes

The runtime provides different coverage tracking functions depending on the instrumentation mode used during compilation.

### Hook Function Summary

| Hook Function | Instrumentation Mode | Purpose |
| :--- | :--- | :--- |
| `__afl_trace()` | GCC Plugin / Classic | Standard edge tracking [instrumentation/afl-compiler-rt.o.c:329]() |
| `__sanitizer_cov_trace_pc_guard()` | PC-GUARD | LLVM PC-GUARD implementation [instrumentation/afl-compiler-rt.o.c:1500]() |
| `__sanitizer_cov_pcs_init()` | PC-GUARD | Module PC table initialization [instrumentation/afl-compiler-rt.o.c:1550]() |

### PC-GUARD Hooks

The LLVM PC-GUARD mode uses the SanitizerCoverage API [instrumentation/afl-compiler-rt.o.c:1500-1700]():

```c
void __sanitizer_cov_trace_pc_guard(uint32_t *guard) {
    if (unlikely(!*guard)) return;
    
    uint32_t index = *guard;
    __afl_area_ptr[index]++;
}
```

Sources: [instrumentation/afl-compiler-rt.o.c:329-349](), [instrumentation/afl-compiler-rt.o.c:1500-1700]()

## IJON and CMPLOG Runtime Support

### IJON Support
IJON (Input-to-State correspondence) allows custom feedback signals. The runtime manages an expanded map for these entries, defaulting to `MAP_SIZE_IJON_ENTRIES` [instrumentation/afl-compiler-rt.o.c:239](). The `__afl_ijon_bits` pointer is initialized to a local buffer before SHM attachment [instrumentation/afl-compiler-rt.o.c:240]().

### CMPLOG Support
CMPLOG captures comparison operands. The runtime provides shared memory regions to store operands for RedQueen-style analysis [instrumentation/afl-compiler-rt.o.c:44](). Comparison types (e.g., `IS_EQUAL`, `IS_FP`) are used to categorize captured data during the fuzzer's solving stage [src/afl-fuzz-redqueen.c:38-49]().

Title: Advanced Runtime Maps
```mermaid
graph LR
    SHM["Shared Memory Root"]
    COV_MAP["__afl_area_ptr<br/>(Coverage Bitmap)"]
    CMP_MAP["__afl_cmp_map<br/>(Comparison Operands)"]
    IJON_MAP["__afl_ijon_bits<br/>(IJON Max Feedback)"]
    
    SHM --> COV_MAP
    SHM --> CMP_MAP
    SHM --> IJON_MAP
```

Sources: [instrumentation/afl-compiler-rt.o.c:239-242](), [src/afl-fuzz-redqueen.c:38-49](), [instrumentation/afl-compiler-rt.o.c:44]()

## Shared Memory Fuzzing Support

AFL++ can pass test cases via shared memory instead of files for better performance. The runtime handles reading from this shared fuzzing memory.

### Shared Memory Input Setup

The `__afl_map_shm_fuzz()` function attaches to the fuzzing shared memory [instrumentation/afl-compiler-rt.o.c:364-446]():

```c
static void __afl_map_shm_fuzz() {
    char *id_str = getenv(SHM_FUZZ_ENV_VAR);
    // ... shm_open and mmap logic ...
    __afl_fuzz_len = (u32 *)map;           // First 4 bytes = length
    __afl_fuzz_ptr = map + sizeof(u32);    // Rest = input data
}
```

The environment variables like `AFL_MAP_SIZE` are used to communicate map configuration to the target [include/envs.h:118]().

Sources: [instrumentation/afl-compiler-rt.o.c:364-446](), [include/envs.h:118]()

## Key Global Variables Reference

| Variable | Type | Location | Purpose |
| :--- | :--- | :--- | :--- |
| `__afl_area_ptr` | `u8*` | [instrumentation/afl-compiler-rt.o.c:205]() | Pointer to coverage bitmap |
| `__afl_prev_loc` | `PREV_LOC_T[]` | [instrumentation/afl-compiler-rt.o.c:269]() | Previous location (edge tracking) |
| `__afl_map_size` | `u32` | [instrumentation/afl-compiler-rt.o.c:228]() | Coverage map size |
| `__afl_child_sync` | `u32*` | [instrumentation/afl-compiler-rt.o.c:207]() | Futex sync word for persistent mode |
| `__afl_fuzz_ptr` | `u8*` | [instrumentation/afl-compiler-rt.o.c:216]() | Pointer to shmem fuzz input |

Sources: [instrumentation/afl-compiler-rt.o.c:200-303]()

---

# Page: Core Fuzzing Engine

# Core Fuzzing Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/afl-fuzz.h](include/afl-fuzz.h)
- [include/common.h](include/common.h)
- [include/forkserver.h](include/forkserver.h)
- [src/afl-analyze.c](src/afl-analyze.c)
- [src/afl-common.c](src/afl-common.c)
- [src/afl-forkserver.c](src/afl-forkserver.c)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [src/afl-showmap.c](src/afl-showmap.c)
- [src/afl-tmin.c](src/afl-tmin.c)

</details>



## Purpose and Scope

This document describes the core fuzzing engine implemented by `afl-fuzz`, the central orchestrator of AFL++. The fuzzing engine is responsible for selecting inputs from the queue, mutating them through various strategies, executing the instrumented target, analyzing coverage feedback, and managing the corpus of test cases. It implements the evolutionary fuzzing algorithm that drives AFL++'s effectiveness.

For information about:
- [Main Fuzzing Loop and Mutation Strategies](#3.1) — Detailed mutation stages and logic.
- [Forkserver and Target Execution](#3.2) — Execution primitives and Nyx integration.
- [Coverage Tracking and Bitmap Management](#3.3) — Feedback analysis and hit count bucketing.
- [Queue Management and Input Scheduling](#3.4) — Scheduling, power schedules, and culling.
- [Statistics and Monitoring](#3.5) — Status screen, StatsD, and performance metrics.
- [Distributed Fuzzing and Synchronization](#3.6) — Parallel fuzzing and multi-instance sync.

## Architecture Overview

The `afl-fuzz` program implements a coverage-guided evolutionary fuzzing algorithm. It maintains a queue of interesting test cases, repeatedly selects inputs from this queue, applies mutations, executes the target program, and observes coverage feedback to determine whether mutated inputs are worth keeping.

### Primary Components

```mermaid
graph TB
    subgraph "afl-fuzz_Core_Components_[src/afl-fuzz.c]"
        STATE["afl_state_t (Main State)"]
        LOOP["fuzz_one_original (Fuzzing Loop)"]
        QUEUE["Queue Management (select_next_queue_entry)"]
        MUTATE["Mutation Engine (Deterministic + Havoc)"]
        EXEC["Target Execution (fuzz_run_target)"]
        COV["Coverage Analysis (has_new_bits)"]
    end
    
    subgraph "Execution_Layer_[src/afl-forkserver.c]"
        FSRV["afl_forkserver_t (Forkserver)"]
        SHM["sharedmem_t (Shared Memory)"]
        NYX["Nyx Integration (nyx_mode)"]
    end
    
    subgraph "Filesystem"
        DISK["queue/ crashes/ hangs/"]
    end
    
    STATE --> LOOP
    LOOP --> QUEUE
    QUEUE --> MUTATE
    MUTATE --> EXEC
    EXEC --> FSRV
    FSRV --> SHM
    EXEC --> COV
    COV --> STATE
    COV --> DISK
    STATE --> QUEUE
```
Sources: [src/afl-fuzz.c:23-27](), [include/afl-fuzz.h:29-53](), [src/afl-fuzz-run.c:50-68]()

**Main Fuzzing Loop**: The `fuzz_one_original()` function implements the core fuzzing cycle. It selects a queue entry, applies mutations through multiple stages (deterministic bit flips, arithmetic operations, dictionary insertions, havoc), executes each mutated input, and processes coverage feedback.
Sources: [src/afl-fuzz-one.c:289-293](), [src/afl-fuzz-one.c:1-34]()

**Queue Management**: The queue system maintains test cases as `struct queue_entry` objects. Entries are selected using weighted random sampling via an alias table for efficiency.
Sources: [src/afl-fuzz-queue.c:50-63](), [include/afl-fuzz.h:266-300]()

**Target Execution**: The forkserver mechanism enables efficient repeated execution. The fuzzer communicates with the target via pipes or shared memory (`shmem_fuzz`), sending execution requests and receiving status codes.
Sources: [src/afl-fuzz-run.c:50-68](), [src/afl-fuzz-run.c:136-255]()

**Coverage Analysis**: The bitmap management system tracks code coverage using an 8-bit hit count map. The system detects new coverage by comparing against `virgin_bits`.
Sources: [include/afl-fuzz.h:383-387](), [src/afl-fuzz-run.c:70-89]()

## Main State Structure

The entire fuzzer state is encapsulated in `afl_state_t`, a large structure containing all fuzzing parameters, statistics, and component states.

### Core State Components

| Component | Type | Description |
|-----------|------|-------------|
| `fsrv` | `afl_forkserver_t` | Forkserver state and communication [include/afl-fuzz.h:352]() |
| `shm` | `sharedmem_t` | Coverage map shared memory [include/afl-fuzz.h:50]() |
| `queue_buf` | `struct queue_entry**` | Array of all queue entries [include/afl-fuzz.h:345]() |
| `queued_items` | `u32` | Total number of queue entries [include/afl-fuzz.h:344]() |
| `virgin_bits` | `u8*` | Bitmap tracking unseen coverage [include/afl-fuzz.h:383]() |
| `stage_name` | `char*` | Current fuzzing stage identifier [include/afl-fuzz.h:444]() |
| `total_execs` | `u64` | Cumulative execution count [src/afl-fuzz-stats.c:266]() |

### Critical Buffers and Maps

```mermaid
graph LR
    subgraph "afl_state_t_Memory_Layout_[include/afl-fuzz.h]"
        INBUF["in_buf (Input Buffer)"]
        OUTBUF["out_buf (Mutation Buffer)"]
        VIRGIN["virgin_bits (Coverage Tracker)"]
        TOP["top_rated (Path Scoreboard)"]
    end
    
    subgraph "Shared_Memory_Control"
        AREA["trace_bits (Coverage Bitmap)"]
        CMPLOG["cmplog_map (Comparison Data)"]
    end
    
    INBUF -->|"load_testcase"| OUTBUF
    OUTBUF -->|"mutate"| OUTBUF
    OUTBUF -->|"fuzz_run_target"| AREA
    AREA -->|"has_new_bits"| VIRGIN
    VIRGIN -->|"update_bitmap_score"| TOP
```
Sources: [include/afl-fuzz.h:379-386](), [src/afl-fuzz-run.c:50-89]()

The fuzzer allocates several large buffers at startup via `afl_state_init()`. The `trace_bits` shared memory region is the primary feedback mechanism from the target, managed via the `afl_forkserver_t` structure.
Sources: [src/afl-fuzz-state.c:44-131](), [include/afl-fuzz.h:352](), [src/afl-fuzz-run.c:50-52]()

## The Fuzzing Cycle

The main fuzzing cycle is implemented as an infinite loop in `main()` that repeatedly calls `fuzz_one()` (which typically invokes `fuzz_one_original()`).

### Execution Flow

```mermaid
sequenceDiagram
    participant Main as main loop
    participant FO as fuzz_one_original
    participant MS as Mutation Stages
    participant EX as fuzz_run_target
    participant FS as afl_fsrv_run_target
    participant AN as has_new_bits
    
    Main->>FO: fuzz_one()
    FO->>FO: load testcase
    
    loop Mutation Stages
        FO->>MS: bitflip/arith/interest
        MS->>EX: mutated input
        EX->>FS: request execution
        FS-->>EX: return status
        EX->>AN: check for new coverage
    end
    
    loop Havoc/Splice Stage
        FO->>MS: stacked random mutations
        MS->>EX: mutated input
        EX->>FS: request execution
        FS-->>EX: return status
        EX->>AN: check for new coverage
    end
```
Sources: [src/afl-fuzz-one.c:1-34](), [src/afl-fuzz-run.c:50-68](), [src/afl-fuzz-run.c:70-89]()

**Stage Progression**: Each selected queue entry progresses through multiple fuzzing stages:

1.  **Deterministic Bit Flipping**: Patterns of 1, 2, 4, 8, 16, 32 bits using `could_be_bitflip` for redundancy checks.
    Sources: [src/afl-fuzz-one.c:47-79]()
2.  **Arithmetic Mutations**: Adding/subtracting small integers via `could_be_arith`.
    Sources: [src/afl-fuzz-one.c:84-180]()
3.  **Interesting Values**: Inserting edge-case integers (e.g., `interesting_8`, `interesting_16`, `interesting_32`) via `could_be_interest`.
    Sources: [src/afl-fuzz-one.c:188-256]()
4.  **Havoc Stage**: Stacked random mutations using `afl-mutations.h`.
    Sources: [src/afl-fuzz-one.c:33]()
5.  **CmpLog/RedQueen**: Comparison-guided mutation solving.
    Sources: [src/afl-fuzz-one.c:32](), [src/afl-fuzz-run.c:40]()

## Component Details

### 1. Main Fuzzing Loop and Mutation Strategies
Documents the `fuzz_one_original()` function, including deterministic stages, havoc, and the effector map optimization. For details, see [Main Fuzzing Loop and Mutation Strategies](#3.1).

### 2. Forkserver and Target Execution
Explains the forkserver mechanism and how it enables fast execution by avoiding `execve()` overhead. Covers the `fuzz_run_target` wrapper and `afl_fsrv_run_target`. For details, see [Forkserver and Target Execution](#3.2).
Sources: [src/afl-fuzz-run.c:50-68](), [src/afl-fuzz-run.c:75-75]()

### 3. Coverage Tracking and Bitmap Management
Covers the hit count classification (e.g., `count_class_lookup8`) and the shared memory bitmap used to track edge coverage. For details, see [Coverage Tracking and Bitmap Management](#3.3).
Sources: [src/afl-fuzz-run.c:70-89](), [src/afl-fuzz-bitmap.c:50-75]()

### 4. Queue Management and Input Scheduling
Details the testcase lifecycle, power schedules (e.g., `EXPLORE`, `FAST`, `MMOPT`), and how the fuzzer decides which inputs are "favored". For details, see [Queue Management and Input Scheduling](#3.4).
Sources: [src/afl-fuzz-queue.c:50-63](), [src/afl-fuzz-state.c:33-35]()

### 5. Statistics and Monitoring
Documents the UI, `fuzzer_stats` output, and StatsD integration for monitoring campaigns. For details, see [Statistics and Monitoring](#3.5).
Sources: [src/afl-fuzz-stats.c:86-114](), [src/afl-fuzz-stats.c:186-200]()

### 6. Distributed Fuzzing and Synchronization
Explains parallel fuzzing using `-M` (Main) and `-S` (Secondary) instances, and the CPU affinity locking mechanism via `.affinity_lock`. For details, see [Distributed Fuzzing and Synchronization](#3.6).
Sources: [src/afl-fuzz-init.c:172-199]()

## Configuration and Control

### Command Line Options
The fuzzer accepts numerous command-line options parsed in `main`. It tracks these in `fuzzer_setup`.
Sources: [src/afl-fuzz-stats.c:142-170]()

### Environment Variables
Critical variables are tracked in the `afl_environment_variables` array and read via `read_afl_environment`.
Sources: [src/afl-fuzz-stats.c:127-140](), [src/afl-fuzz-state.c:177-208]()

### Data Persistence
The fuzzer maintains state in the `-o` output directory, including the `queue/`, `crashes/`, and `hangs/` subdirectories. Stats are persisted in `fuzzer_stats`.
Sources: [src/afl-fuzz-stats.c:193-200]()

### Fast Resume Feature
The fast resume mechanism allows the fuzzer to skip initial calibration by loading saved coverage state. This is handled by `ck_gzread` and `ck_gzwrite` if ZLIB is enabled.
Sources: [src/afl-fuzz.c:55-69]()

Sources: [src/afl-fuzz-stats.c:41-177](), [src/afl-fuzz.c:48-120](), [include/afl-fuzz.h:29-53](), [src/afl-fuzz-state.c:44-131]()

---

# Page: Main Fuzzing Loop and Mutation Strategies

# Main Fuzzing Loop and Mutation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_mutators/aflpp/Makefile](custom_mutators/aflpp/Makefile)
- [custom_mutators/aflpp/README.md](custom_mutators/aflpp/README.md)
- [custom_mutators/aflpp/aflpp.c](custom_mutators/aflpp/aflpp.c)
- [custom_mutators/aflpp/standalone/Makefile](custom_mutators/aflpp/standalone/Makefile)
- [custom_mutators/aflpp/standalone/README.md](custom_mutators/aflpp/standalone/README.md)
- [custom_mutators/aflpp/standalone/aflpp-standalone.c](custom_mutators/aflpp/standalone/aflpp-standalone.c)
- [custom_mutators/autotokens/standalone/Makefile](custom_mutators/autotokens/standalone/Makefile)
- [custom_mutators/autotokens/standalone/README.md](custom_mutators/autotokens/standalone/README.md)
- [custom_mutators/autotokens/standalone/autotokens-standalone.c](custom_mutators/autotokens/standalone/autotokens-standalone.c)
- [custom_mutators/examples/custom_post_run.c](custom_mutators/examples/custom_post_run.c)
- [include/afl-fuzz.h](include/afl-fuzz.h)
- [include/afl-mutations.h](include/afl-mutations.h)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-extras.c](src/afl-fuzz-extras.c)
- [src/afl-fuzz-frameshift.c](src/afl-fuzz-frameshift.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-skipdet.c](src/afl-fuzz-skipdet.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz-statsd.c](src/afl-fuzz-statsd.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [src/afl-main.c](src/afl-main.c)

</details>



## Purpose and Scope

This page documents the core fuzzing loop and mutation strategies implemented in AFL++. It covers how `afl-fuzz` systematically mutates test cases through deterministic and non-deterministic stages to discover new execution paths. It details the implementation of `fuzz_one_original()`, the logic behind bit-level and arithmetic mutations, the havoc and splice engines, and the MOpt optimization strategy.

## Main Loop Architecture

The main fuzzing loop is the heart of AFL++, responsible for selecting queue entries, applying mutations, executing the target, and analyzing results. Each queue entry passes through multiple mutation stages, starting with deterministic bit-level operations and progressing to increasingly random transformations.

### fuzz_one() Entry Point

The entry point for fuzzing a single queue item is `fuzz_one()`, which dispatches to different fuzzing "flavors" based on configuration.

| Function | File | Description |
|----------|------|-------------|
| `fuzz_one()` | [src/afl-fuzz-one.c:451-460]() | Main dispatcher for fuzzing a selected queue entry. |
| `fuzz_one_original()` | [src/afl-fuzz-one.c:482-3801]() | The standard mutation pipeline containing deterministic, havoc, and splice stages. |

### Fuzzing Stage Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        S1["Deterministic Stage"]
        S2["Havoc Stage"]
        S3["Splice Stage"]
        S4["SkipDet Inference"]
    end

    subgraph "Code Entity Space (src/afl-fuzz-one.c)"
        F1["fuzz_one_original()"]
        
        ST1["STAGE_FLIP1...STAGE_EXTRAS_AI"]
        ST2["STAGE_HAVOC"]
        ST3["STAGE_SPLICE"]
        
        M1["could_be_bitflip()"]
        M2["could_be_arith()"]
        M3["could_be_interest()"]
    end
    
    subgraph "State Tracking (include/afl-fuzz.h)"
        AS["afl_state_t"]
        SN["afl->stage_name"]
    end

    F1 --> ST1
    F1 --> ST2
    F1 --> ST3
    
    ST1 -.-> M1
    ST1 -.-> M2
    ST1 -.-> M3
    
    F1 -- "updates" --> SN
    AS -- "contains" --> SN
    
    S1 --- F1
    S2 --- ST2
    S3 --- ST3
```

**Sources:** [src/afl-fuzz-one.c:451-3801](), [include/afl-fuzz.h:62-63](), [src/afl-fuzz-state.c:62-62]()

## Deterministic Mutation Stages

Deterministic stages are executed only once per queue entry (unless `AFL_DETERMINISTIC_FUZZ` is set). They systematically explore the local state space of the input.

### Bit Flip Stages
Bit flip stages systematically flip bits at various granularities.

*   **STAGE_FLIP1 (1/1):** Flips individual bits. Implementation at [src/afl-fuzz-one.c:832-1004]().
*   **STAGE_FLIP8 (8/8):** Flips entire bytes. This stage is also used to build the **effector map** [src/afl-fuzz-one.c:1134-1240](). If flipping a byte does not change the execution checksum, that byte is marked as a non-effector, allowing later stages to skip it.
*   **could_be_bitflip():** A helper at [src/afl-fuzz-one.c:47-79]() that checks if a change could be a product of deterministic bit flips to avoid duplicate executions.

### Arithmetic Mutation Stages
Arithmetic stages add and subtract small integers (up to `ARITH_MAX`, default 35) from 8, 16, and 32-bit values.

*   **could_be_arith():** A helper at [src/afl-fuzz-one.c:84-180]() that checks if a value is reachable through simple arithmetic to avoid redundant executions.
*   **Implementation:** 8-bit [src/afl-fuzz-one.c:1320-1425](), 16-bit [src/afl-fuzz-one.c:1435-1594](), and 32-bit [src/afl-fuzz-one.c:1605-1773]().

### Interesting Value Stages
These stages replace bytes/words with "interesting" constants (e.g., -1, 256, `INT_MAX`) defined in `afl-fuzz.h`.

*   **Constants:** `interesting_8`, `interesting_16`, and `interesting_32` are defined in [include/afl-fuzz.h:158-161]() and initialized in [include/afl-mutations.h:53-55]().
*   **Redundancy Check:** `could_be_interest()` at [src/afl-fuzz-one.c:188-256]() ensures that values already covered by bitflips or arithmetic are not re-tested.

### Dictionary (Extras) Stages
AFL++ uses both user-provided dictionaries and automatically discovered tokens.

*   **Auto-Dictionary:** During bitflip stages, if a change results in new coverage, the original bytes are saved as an "auto-extra" [src/afl-fuzz-one.c:1005-1077]().
*   **Dictionary Application:** Tokens are applied in "Overwrite" and "Insert" modes [src/afl-fuzz-one.c:2300-2700](). Automatic dictionary construction logic is handled in `load_extras()` [src/afl-fuzz-extras.c:295-310]() and `load_extras_file()` [src/afl-fuzz-extras.c:57-256]().

**Sources:** [src/afl-fuzz-one.c:47-2700](), [include/afl-fuzz.h:158-161](), [include/afl-mutations.h:53-55](), [src/afl-fuzz-extras.c:57-310]()

## Non-Deterministic Mutation Stages

### Havoc Stage
The havoc stage applies a sequence of random mutations to the input.

*   **Stacking:** It selects a random number of operations (stacking) to perform on a single input [src/afl-fuzz-one.c:3200-3250]().
*   **Operations:** Defined in `afl-mutations.h` [include/afl-mutations.h:57-99](), including `MUT_FLIPBIT`, `MUT_RAND8`, `MUT_DEL`, `MUT_SHUFFLE`, and dictionary insertions.
*   **Performance Score:** The number of havoc cycles is scaled by the `perf_score` of the queue entry. The `perf_score` is calculated based on execution time, bitmap size, and length in `calculate_score()` [src/afl-fuzz-queue.c:289-420]().

### Splice Stage
If havoc fails to find new paths, the splice stage combines the current entry with another random entry from the queue.

*   **Logic:** It locates differences between two files and picks a split point between the first and last difference [src/afl-fuzz-one.c:263-285]() (function `locate_diffs`). The splicing operation itself is performed in `fuzz_one_original()` [src/afl-fuzz-one.c:3801]().
*   **Post-Splice Havoc:** After splicing, the havoc engine is run again on the combined buffer.

**Sources:** [src/afl-fuzz-one.c:263-285](), [src/afl-fuzz-one.c:3000-3801](), [include/afl-mutations.h:57-99](), [src/afl-fuzz-queue.c:289-420]()

## MOpt: Mutation Optimizer

MOpt (Mutation Optimizer) is an alternative strategy that uses Particle Swarm Optimization (PSO) to find the most effective mutation operators for a given target.

```mermaid
graph TD
    subgraph "PSO Core (include/afl-fuzz.h)"
        XNOW["afl->probability_now[swarm][op]"]
        LBEST["afl->stage_finds_puppet[swarm][op]"]
        GBEST["afl->core_operator_finds_puppet"]
    end

    subgraph "Execution (src/afl-fuzz-one.c)"
        SEL["select_algorithm()"]
        MUT["afl_mutate() (via havoc)"]
    end

    SEL -- "Uses probability_now" --> MUT
    MUT -- "Update finds/execs" --> LBEST
    LBEST -- "Periodically update" --> GBEST
    GBEST -- "Recalculate" --> XNOW
```

*   **Swarm System:** It maintains multiple swarms of particles, where each particle represents the probability of choosing a specific mutation operator. Global state for MOpt is initialized in `mopt_adaptive_init()` [src/afl-fuzz-state.c:50-50]().
*   **Selection:** The engine picks the next mutation based on current swarm probabilities to maximize discovery.
*   **Modes:** It transitions between "Pilot" and "Core" phases to balance exploration and exploitation.

**Sources:** [src/afl-fuzz-state.c:50-50](), [include/afl-fuzz.h:518-552]()

## Mutation Helpers and Interfaces

### afl-mutations.h Interface
The `afl-mutations.h` file provides a standalone interface for the AFL++ mutation engine, primarily used by custom mutators and the havoc stage.

*   **afl_mutate():** The core function that applies `steps` number of random mutations to a buffer [include/afl-mutations.h:21-39]().
*   **MUT_MAX:** The total number of available mutation types, which must match `MOPT_OP_MAX` [src/afl-fuzz-one.c:36-36]().

### Data Flow in Mutation
When a mutation is generated, it follows a strict path to execution:

1.  **Mutation:** Applied to a buffer (often `afl->out_buf`).
2.  **Post-processing:** If custom mutators exist, `afl_custom_post_process` is called within `write_to_testcase()` [src/afl-fuzz-run.c:154-176]().
3.  **Writing:** `write_to_testcase()` writes the buffer to the target's input file or shared memory [src/afl-fuzz-run.c:143-270]().
4.  **Execution:** `fuzz_run_target()` triggers the forkserver and monitors the target [src/afl-fuzz-run.c:50-137]().
5.  **Coverage Analysis:** Results are analyzed via `has_new_bits()` [src/afl-fuzz-bitmap.c:234-267]().

**Sources:** [src/afl-fuzz-run.c:50-270](), [include/afl-mutations.h:21-39](), [src/afl-fuzz-bitmap.c:234-267](), [src/afl-fuzz-one.c:36-36]()

---

# Page: Forkserver and Target Execution

# Forkserver and Target Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/common.h](include/common.h)
- [include/debug.h](include/debug.h)
- [include/forkserver.h](include/forkserver.h)
- [include/sharedmem.h](include/sharedmem.h)
- [src/afl-analyze.c](src/afl-analyze.c)
- [src/afl-common.c](src/afl-common.c)
- [src/afl-forkserver.c](src/afl-forkserver.c)
- [src/afl-sharedmem.c](src/afl-sharedmem.c)
- [src/afl-showmap.c](src/afl-showmap.c)
- [src/afl-tmin.c](src/afl-tmin.c)

</details>



## Purpose and Scope

This page documents the **forkserver protocol** — the mechanism by which AFL++ starts, communicates with, and controls instrumented target programs. It covers the `afl_forkserver_t` data structure, the startup handshake and `FS_OPT_*` feature negotiation, test case delivery, per-run timing and crash detection, the target-side runtime implementation, the fauxserver fallback, and integration with specialized execution environments like Nyx.

For the shared memory coverage bitmap populated during each run, see [Coverage Tracking and Bitmap Management](3.3). For the compile-time instrumentation that installs the forkserver in target binaries, see [Runtime Library and Coverage Hooks](2.4). For QEMU, FRIDA, and other binary-only forkserver adaptations, see [Binary-only Fuzzing Modes](4).

---

## Design Rationale

Without a forkserver, every test case would require a fresh `execve()`. Process startup, dynamic linker work, and C++ global constructors impose significant overhead. The forkserver avoids this: the target runs once until its initialization completes, signals AFL++ that it is ready, then loops — forking a fresh child for each test case. The child inherits the parent's fully-initialized memory image and avoids redundant linking or constructor execution.

The implementation lives in `src/afl-forkserver.c` [[src/afl-forkserver.c:1-29]](), with the target-side counterpart in the instrumentation runtime library.

---

## Core Data Structure: `afl_forkserver_t`

`afl_forkserver_t` is the central object managing target interaction. It is defined in `include/forkserver.h` [[include/forkserver.h:107-200]]().

| Field | Type | Purpose |
|---|---|---|
| `fsrv_ctl_fd` | `s32` | Fuzzer write end of the control pipe [[include/forkserver.h:122]]() |
| `fsrv_st_fd` | `s32` | Fuzzer read end of the status pipe [[include/forkserver.h:123]]() |
| `child_pid` | `s32` | PID of the currently running child [[include/forkserver.h:114]]() |
| `trace_bits` | `u8 *` | Pointer to coverage shared memory [[include/forkserver.h:111]]() |
| `shmem_fuzz` | `u8 *` | Shared memory buffer for input delivery [[include/forkserver.h:185]]() |
| `nyx_mode` | `bool` | Flag for Nyx hypervisor execution [[include/forkserver.h:193]]() |
| `last_run_timed_out` | `u32` | Set if the last run exceeded `exec_tmout` [[include/forkserver.h:141]]() |

### Initialization: `afl_fsrv_init`

`afl_fsrv_init` [[src/afl-forkserver.c:265-342]]() zeroes the structure and establishes defaults, such as setting the `init_child_func` to `fsrv_exec_child` [[src/afl-forkserver.c:317]]() and appending the instance to the global `fsrv_list` [[src/afl-forkserver.c:338]]().

Sources: [[include/forkserver.h:107-200]](), [[src/afl-forkserver.c:265-342]]()

---

## Pipe Architecture and `FORKSRV_FD`

The fuzzer and target communicate via two pipes. The child process redirects these to fixed file descriptors before execution.

**Pipe assignment diagram — `afl_forkserver_t` to FD numbers:**

```mermaid
graph LR
    subgraph "Fuzzer_Process[afl-fuzz/afl-showmap/afl-analyze]"
        CTL["fsrv_ctl_fd"]
        ST["fsrv_st_fd"]
    end
    subgraph "Target_Forkserver_Parent"
        R_FD["FORKSRV_FD (198)"]
        W_FD["FORKSRV_FD + 1 (199)"]
    end
    CTL -- "Go Signal / Feature Ack" --> R_FD
    W_FD -- "Hello / Child PID / Status" --> ST
```
Sources: [[src/afl-forkserver.c:206-261]](), [[src/afl-forkserver.c:489-603]](), [[include/forkserver.h:122-123]]()

---

## Starting the Forkserver: `afl_fsrv_start`

`afl_fsrv_start` [[src/afl-forkserver.c:673-1002]]() handles the handshake. It forks the target, waits for a 4-byte "hello" message, and negotiates features using `FS_OPT_*` flags.

**Handshake sequence diagram:**

```mermaid
sequenceDiagram
    participant F as "afl_fsrv_start (Fuzzer)"
    participant T as "Target (__afl_start_forkserver)"

    F->>F: Create pipes
    F->>T: fork() + execve()
    T->>T: __afl_map_shm()
    T->>F: write(199, hello_status, 4)
    Note over F,T: hello_status includes FS_OPT_ENABLED
    F->>T: write(198, feature_ack, 4)
    Note over T: Enters fork() loop
```

### Feature Negotiation: `FS_OPT_*` Flags

The target reports capabilities in its hello message. AFL++ supports several extensions:

| Flag | Purpose |
|---|---|
| `FS_OPT_ENABLED` | Indicates a modern AFL++ forkserver [[include/forkserver.h:35]]() |
| `FS_OPT_MAPSIZE` | Allows the target to specify a custom map size [[include/forkserver.h:36]]() |
| `FS_OPT_SHDMEM_FUZZ` | Enables shared memory fuzzing (shmem_fuzz) [[include/forkserver.h:37]]() |
| `FS_OPT_AUTODICT` | Target provides a dictionary [[include/forkserver.h:38]]() |
| `FS_NEW_ERROR` | Error during startup [[include/forkserver.h:40]]() |

Sources: [[src/afl-forkserver.c:750-850]](), [[include/forkserver.h:34-45]]()

---

## Target Execution and Result Tracking

### `afl_fsrv_run_target`

This function [[src/afl-forkserver.c:1004-1144]]() triggers a single execution. It writes a "go" command to the control pipe, reads the child's PID, and then waits for the exit status.

1. **Input Delivery**: Test cases are written via `afl_fsrv_write_to_testcase` [[src/afl-forkserver.c:1146-1216]]().
2. **Timeout Handling**: `read_s32_timed` [[src/afl-forkserver.c:422-484]]() monitors the status pipe. If the target exceeds `fsrv->exec_tmout`, the fuzzer kills the child and sets `last_run_timed_out` [[src/afl-forkserver.c:1095]]().
3. **Crash Detection**: Results are classified into `fsrv_run_result_t` [[include/forkserver.h:203-214]](). A crash is detected if `WIFSIGNALED` is true or if the exit code matches `fsrv->crash_exitcode` [[src/afl-forkserver.c:1113]]().

### Shared Memory Fuzzing (`shmem_fuzz`)

If negotiated via `FS_OPT_SHDMEM_FUZZ`, AFL++ avoids file I/O by writing test cases directly into a shared memory region `fsrv->shmem_fuzz` [[src/afl-forkserver.c:1042-1051]](). The length is written to the location pointed to by `fsrv->shmem_fuzz_len` [[src/afl-forkserver.c:1048]](). Shared memory is initialized via `afl_shm_init` [[src/afl-sharedmem.c:148-275]]().

Sources: [[src/afl-forkserver.c:1004-1144]](), [[src/afl-forkserver.c:1146-1216]](), [[include/forkserver.h:107-200]](), [[src/afl-sharedmem.c:148-275]]()

---

## Advanced Execution Modes

### Fauxserver Fallback

If the target is not instrumented or if `AFL_DUMB_FORKSRV` is set, AFL++ uses `afl_fauxsrv_execv` [[src/afl-forkserver.c:489-603]](). This creates a "fake" forkserver loop within the fuzzer process that simply calls `execv` for every run. This is significantly slower but provides compatibility for uninstrumented binaries.

### Nyx Integration

AFL++ integrates with the Nyx hypervisor for snapshot-based fuzzing. 
- **Initialization**: `afl_load_libnyx_plugin` [[src/afl-forkserver.c:88-182]]() dynamically loads `libnyx.so` and populates the `nyx_plugin_handler_t` [[include/forkserver.h:67-101]]().
- **Execution**: `afl_fsrv_run_target` detects `fsrv->nyx_mode` and calls `fsrv->nyx_handlers->nyx_exec(fsrv->nyx_runner)` [[src/afl-forkserver.c:1020]]() instead of using the pipe protocol.
- **Cleanup**: `afl_nyx_runner_kill` [[src/afl-forkserver.c:184-210]]() ensures hypervisor resources are released.

Sources: [[src/afl-forkserver.c:88-210]](), [[src/afl-forkserver.c:489-603]](), [[src/afl-forkserver.c:1020]](), [[include/forkserver.h:67-101]]()

---

## Code Entity Space Mapping

**Execution Flow and Data Management:**

```mermaid
graph TD
    subgraph "Execution_Logic[src/afl-forkserver.c]"
        START["afl_fsrv_start()"]
        RUN["afl_fsrv_run_target()"]
        WRITE["afl_fsrv_write_to_testcase()"]
        FAUX["afl_fauxsrv_execv()"]
        NYX_LOAD["afl_load_libnyx_plugin()"]
        NYX_KILL["afl_nyx_runner_kill()"]
    end

    subgraph "Core_Structures[include/forkserver.h]"
        FSRV["afl_forkserver_t"]
        RESULT["fsrv_run_result_t"]
        NYX_HANDLER["nyx_plugin_handler_t"]
    end

    subgraph "Shared_Memory[src/afl-sharedmem.c]"
        SHM_INIT["afl_shm_init()"]
        SHM_DEINIT["afl_shm_deinit()"]
    end

    subgraph "Shared_Memory_Struct[include/sharedmem.h]"
        SHM_STRUCT["sharedmem_t"]
    end

    START -- "Initializes" --> FSRV
    START -- "Loads Nyx if enabled" --> NYX_LOAD
    RUN -- "Uses" --> FSRV
    RUN -- "Returns" --> RESULT
    RUN -- "Nyx Branch" --> NYX_HANDLER
    WRITE -- "Updates" --> SHM_STRUCT
    FAUX -- "Fallback for" --> FSRV
    NYX_LOAD -- "Populates" --> NYX_HANDLER
    NYX_KILL -- "Cleans up" --> NYX_HANDLER
    SHM_INIT -- "Creates" --> SHM_STRUCT
    SHM_DEINIT -- "Destroys" --> SHM_STRUCT
    FSRV -- "Contains" --> SHM_STRUCT
```
Sources: [[src/afl-forkserver.c:265-1144]](), [[include/forkserver.h:107-214]](), [[src/afl-forkserver.c:88-182]](), [[src/afl-forkserver.c:184-210]](), [[src/afl-sharedmem.c:148-275]](), [[include/sharedmem.h:37-68]]()

---

## Utility Integration

Standalone utilities utilize the forkserver for efficient processing:
- **afl-showmap**: Uses `afl_fsrv_run_target` (wrapped in a dummy call [[src/afl-showmap.c:192-200]]()) to collect coverage for specific inputs. It also handles bitmap classification via `classify_counts` [[src/afl-showmap.c:202-230]]().
- **afl-tmin**: Uses the forkserver to rapidly test minimized variants of a test case [[src/afl-tmin.c:189-197]]() and classifies counts [[src/afl-tmin.c:229-254]]().
- **afl-analyze**: Leverages the forkserver via `analyze_run_target` to determine the effect of byte-level mutations on execution paths [[src/afl-analyze.c:208-261]]().

Sources: [[src/afl-showmap.c:192-230]](), [[src/afl-tmin.c:189-254]](), [[src/afl-analyze.c:208-261]]()

---

# Page: Coverage Tracking and Bitmap Management

# Coverage Tracking and Bitmap Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.custom-format.py](.custom-format.py)
- [include/afl-fuzz.h](include/afl-fuzz.h)
- [include/coverage-32.h](include/coverage-32.h)
- [include/coverage-64.h](include/coverage-64.h)
- [include/hash.h](include/hash.h)
- [include/t1ha_bits.h](include/t1ha_bits.h)
- [include/xxhash.h](include/xxhash.h)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [src/afl-performance.c](src/afl-performance.c)
- [src/hashmap.c](src/hashmap.c)
- [utils/afl_network_proxy/afl-network-client.c](utils/afl_network_proxy/afl-network-client.c)
- [utils/afl_network_proxy/afl-network-server.c](utils/afl_network_proxy/afl-network-server.c)
- [utils/afl_untracer/afl-untracer.c](utils/afl_untracer/afl-untracer.c)

</details>



## Purpose and Scope

This page documents AFL++'s coverage tracking system and bitmap management mechanisms. It explains how execution path information flows from the instrumented target through shared memory to the fuzzer, how coverage is classified and deduplicated, and how the fuzzer uses this information to prioritize interesting inputs.

The core of AFL++'s feedback loop relies on a shared memory bitmap where each index represents the hit count of a specific edge in the target's control flow graph. The fuzzer maintains a global "virgin" bitmap to track undiscovered transitions and uses optimized comparison routines to detect new coverage in real-time.

## Coverage Map Architecture

### Shared Memory Structure

AFL++ uses shared memory to communicate coverage information between the target process and the fuzzer. The coverage map is a byte array where each index represents a unique edge (transition between basic blocks) in the target program.

Title: Coverage Data Flow and Entity Mapping
```mermaid
graph TB
    subgraph "Fuzzer Process (afl-fuzz)"
        FUZZ["afl_state_t (include/afl-fuzz.h)"]
        VIRGIN["afl->virgin_bits (include/afl-fuzz.h)"]
        TRACE["afl->fsrv.trace_bits (include/forkserver.h)"]
        TOP["afl->top_rated (include/afl-fuzz.h)"]
    end
    
    subgraph "Shared Memory Region (src/afl-sharedmem.c)"
        SHM["sharedmem_t (include/sharedmem.h)"]
        AREA["__afl_area_ptr (afl-compiler-rt.o.c)"]
        CMPLOG["__afl_cmp_map (include/cmplog.h)"]
    end
    
    subgraph "Target Process"
        RT["afl-compiler-rt.o.c"]
        PREV["__afl_prev_loc (Thread Local)"]
        INSTR["Instrumented Code"]
    end
    
    FUZZ --> SHM
    SHM --> AREA
    SHM --> CMPLOG
    RT --> AREA
    RT --> PREV
    INSTR --> RT
    AREA --> TRACE
    TRACE --> VIRGIN
    VIRGIN --> TOP
```
Sources: [include/afl-fuzz.h:50-51](), [include/afl-fuzz.h:85-85](), [src/afl-fuzz.c:132-135](), [src/afl-fuzz-run.c:48-53](), [src/afl-sharedmem.c:148-150]()

**Shared Memory Initialization**
The coverage map is allocated via `afl_shm_init` in the fuzzer and attached by the target during its initialization phase. The fuzzer exports the shared memory ID via the `__AFL_SHM_ID` environment variable (defined as `SHM_ENV_VAR` in `config.h`). 

Key global variables and functions:
- `virgin_bits`: A global array in `afl_state_t` tracking which edges/counts have never been seen [include/afl-fuzz.h:85-85]().
- `trace_bits`: The fuzzer-side pointer to the SHM region where the target writes coverage, stored within the `afl_forkserver_t` struct [include/forkserver.h:55-56]().
- `afl_shm_init`: Function responsible for setting up the shared memory segment and environment variables [src/afl-sharedmem.c:148-150]().
- `afl_shm_deinit`: Handles the cleanup and unlinking of shared memory segments [src/afl-sharedmem.c:69-72]().

Sources: [src/afl-fuzz-run.c:48-53](), [src/afl-sharedmem.c:148-265](), [src/afl-sharedmem.c:69-142]()

### Edge-Based Coverage Model

AFL++ tracks **edges** rather than basic blocks. An edge represents a transition from block A to block B. This provides more precise path information than simple block coverage.

Title: Edge Index Calculation Logic
```mermaid
graph LR
    A["Block A (__afl_prev_loc)"] -->|"Transition"| B["Block B (cur_loc)"]
    B -->|"XOR Logic"| EDGE["Index: (prev_loc >> 1) ^ cur_loc"]
    EDGE -->|"Update"| MAP["__afl_area_ptr[index]++"]
    MAP --> NZ["NeverZero Check"]
```
Sources: [src/afl-fuzz-bitmap.c:234-250]()

The right shift by 1 in `(prev_loc >> 1) ^ cur_loc` ensures that the edge `A -> B` results in a different index than `B -> A`, preventing collisions for reciprocal transitions.

### Map Size and Configuration

The default map size is `MAP_SIZE` (65536 bytes), but AFL++ supports dynamic map sizes [src/afl-fuzz-state.c:52-54]().
- **Auto-detection**: The fuzzer attempts to detect the required size from the target.
- **Environment**: `AFL_MAP_SIZE` can override the default, parsed during environment setup [src/afl-fuzz-state.c:177-206]().
- **Persistent Coverage**: In certain modes, a `persistent_trace_bits` map is allocated to accumulate coverage across multiple runs [src/afl-fuzz-run.c:78-87]().
- **Resizing**: If the map size changes during execution, AFL++ uses `afl_resize_map_buffers` to reallocate `virgin_bits`, `var_bytes`, and `top_rated` arrays [src/afl-fuzz-state.c:133-172]().

Sources: [src/afl-fuzz-run.c:78-87](), [src/afl-fuzz-state.c:133-172](), [src/afl-fuzz-state.c:52-54]()

## Instrumentation and Coverage Recording

### NeverZero Feature

A standard increment `*p++` would wrap from 255 back to 0, causing the fuzzer to lose coverage information. AFL++ implements "NeverZero" to prevent this.

**Implementation:**
The logic ensures that if the counter reaches 255, the next increment results in 1 (skipping 0). This is critical for the `has_new_bits` logic which relies on non-zero values to indicate execution [src/afl-fuzz-bitmap.c:253-258]().

Sources: [src/afl-fuzz-bitmap.c:234-267]()

## Coverage Classification

### Hit Count Bucketing

Raw hit counts are noisy. AFL++ groups hit counts into 8 buckets (classes) to ensure that small variations in loop iterations do not trigger "new" coverage unless they cross a power-of-two threshold.

| Raw Count | Bucket (Class) |
|-----------|----------------|
| 0         | 0              |
| 1         | 1              |
| 2-3       | 2              |
| 4-7       | 4              |
| 8-15      | 8              |
| 16-31     | 16             |
| 32-63     | 32             |
| 64-127    | 64             |
| 128-255   | 128            |

Sources: [src/afl-fuzz-bitmap.c:50-62]()

### Optimized Comparison Routines

To process these buckets efficiently, AFL++ uses `count_class_lookup8` (for single bytes) and `count_class_lookup16` (for 2-byte pairs) [src/afl-fuzz-bitmap.c:34-75]().

**`classify_counts` Function:**
This function iterates through the `trace_bits` and replaces raw hit counts with their bucket values. On 64-bit systems, it uses optimized word-level processing using the 16-bit lookup table [include/coverage-64.h:77-92]().

Sources: [include/coverage-64.h:30-43](), [include/coverage-64.h:77-92](), [src/afl-fuzz-bitmap.c:209-224]()

## New Coverage Detection: has_new_bits()

The fuzzer calls `has_new_bits()` after every execution to determine if the input should be saved to the queue.

Title: Coverage Comparison and Discovery Logic
```mermaid
graph TD
    START["has_new_bits(afl, virgin_map)"]
    LOOP["Iterate trace_bits (64-bit blocks)"]
    CHECK{"*current != 0?"}
    DISC["discover_word(ret, current, virgin)"]
    
    subgraph "discover_word() Logic"
        NEW_BIT{"*current & *virgin != 0?"}
        NEW_TUPLE{"Is it a new edge (virgin == 0xff)?"}
        SET_RET2["ret = 2 (New Tuple)"]
        SET_RET1["ret = 1 (New Count)"]
        UPDATE_VIRGIN["*virgin &= ~*current"]
    end
    
    START --> LOOP
    LOOP --> CHECK
    CHECK -->|Yes| DISC
    DISC --> NEW_BIT
    NEW_BIT -->|Yes| NEW_TUPLE
    NEW_TUPLE -->|Yes| SET_RET2
    NEW_TUPLE -->|No| SET_RET1
    SET_RET1 --> UPDATE_VIRGIN
    SET_RET2 --> UPDATE_VIRGIN
    UPDATE_VIRGIN --> LOOP
```
Sources: [src/afl-fuzz-bitmap.c:234-267](), [include/coverage-64.h:96-126]()

**Return Values:**
- **0**: No new coverage.
- **1**: New hit count bucket discovered for an existing edge.
- **2**: A completely new edge (tuple) was discovered.

### SIMD Acceleration (skim)

For very large bitmaps, AFL++ uses SIMD instructions (AVX-512, AVX2) via the `skim()` function to quickly skip over zeroed portions of the bitmap [include/coverage-64.h:130-191]().

Sources: [include/coverage-64.h:130-212]()

## Bitmap Management and Scoring

### write_bitmap()
The fuzzer can persist the current global `virgin_bits` to a file named `fuzz_bitmap` in the output directory. This is useful for analyzing coverage or using the `-B` option [src/afl-fuzz-bitmap.c:93-116]().

Sources: [src/afl-fuzz-bitmap.c:93-116]()

### count_bits() and count_bytes()
- `count_bits`: Counts set bits in a bitmap (using `__builtin_popcount` if available). Used for the UI to show total coverage [src/afl-fuzz-bitmap.c:121-153]().
- `count_bytes`: Counts non-zero bytes [src/afl-fuzz-bitmap.c:159-179]().
- `count_non_255_bytes`: Specifically used on the virgin map to count how many edges have been discovered [src/afl-fuzz-bitmap.c:184-207]().

Sources: [src/afl-fuzz-bitmap.c:121-207]()

### Trace Simplification
When detecting duplicate crashes or timeouts, hit counts are simplified. `simplify_trace` converts the bitmap into a binary state: `1` (not hit) or `128` (hit) [src/afl-fuzz-bitmap.c:40-44]().

Sources: [src/afl-fuzz-bitmap.c:40-44](), [include/coverage-64.h:45-75]()

## Queue Integration

When `has_new_bits` returns non-zero, the input is added to the queue. The fuzzer then updates the "top rated" entries for the bits that were just discovered.
- **`top_rated`**: An array where each entry points to the "best" (fastest/smallest) queue entry that covers a specific bit in the bitmap [include/afl-fuzz.h:89-89]().
- **Performance Scoring**: The fuzzer uses an internal scheduling logic to calculate the weight of queue entries, considering execution time, bitmap size, and length [src/afl-fuzz-queue.c:163-268]().

Sources: [src/afl-fuzz-queue.c:163-268](), [include/afl-fuzz.h:89-89](), [src/afl-fuzz-state.c:89-89]()

---

# Page: Queue Management and Input Scheduling

# Queue Management and Input Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [include/afl-fuzz.h](include/afl-fuzz.h)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)

</details>



## Purpose and Scope

This document explains how AFL++ manages its corpus of test cases (the "queue") and schedules which inputs to fuzz. The queue is the central data structure that stores all interesting inputs discovered during fuzzing. Input scheduling determines the order and frequency with which these inputs are selected for mutation.

This page covers the lifecycle of a `queue_entry`, the marking of favored and redundant inputs, performance score calculation, and the various power schedules (EXPLORE, FAST, COE, LIN, QUAD, MMOPT). It also details the implementation of the testcase cache and the alias method for O(1) input selection.

Sources: [src/afl-fuzz-queue.c:1-25](), [include/afl-fuzz.h:261-334]()

## Overview

AFL++'s queue management system maintains a collection of test cases that have triggered unique execution paths. Each queue entry stores metadata about the test case, including execution characteristics, coverage information, and scheduling priorities. The input scheduler uses this metadata to make informed decisions about which test cases to fuzz next, balancing exploration (finding new paths) with exploitation (triggering crashes).

The system implements several power schedules that compute performance scores for each queue entry, affecting how often it gets selected. A weighted random selection algorithm (alias method) provides efficient O(1) sampling from this distribution.

Sources: [include/afl-fuzz.h:261-334](), [src/afl-fuzz-queue.c:48-105]()

## Queue Entry Structure

Each input in the queue is represented by a `struct queue_entry` defined in `afl-fuzz.h`. It stores comprehensive metadata used for scheduling and mutation.

```mermaid
graph TB
    subgraph "struct_queue_entry [include/afl-fuzz.h]"
        IDENT["Identity<br/>fname, id, len"]
        EXEC["Execution Data<br/>exec_us, exec_cksum<br/>bitmap_size"]
        STATE["Fuzzing State<br/>was_fuzzed, passed_det<br/>fuzz_level, trim_done"]
        SCORING["Scoring<br/>perf_score, weight<br/>favored, handicap"]
        COV["Coverage<br/>has_new_cov, trace_mini<br/>tc_ref"]
        FLAGS["Flags<br/>disabled, fs_redundant<br/>var_behavior, is_ascii"]
        REFS["References<br/>mother, testcase_buf<br/>cmplog_colorinput"]
    end
    
    IDENT --> EXEC
    EXEC --> STATE
    STATE --> SCORING
    SCORING --> COV
    COV --> FLAGS
    FLAGS --> REFS
```

### Key Fields by Category

| Category | Field | Purpose |
|----------|-------|---------|
| **Identity** | `fname` | File name for the test case [include/afl-fuzz.h:268]() |
| | `id` | Entry number in `queue_buf` [include/afl-fuzz.h:270]() |
| | `len` | Input length in bytes [include/afl-fuzz.h:269]() |
| **Execution** | `exec_us` | Execution time in microseconds [include/afl-fuzz.h:289]() |
| | `exec_cksum` | Hash of the execution trace [include/afl-fuzz.h:323]() |
| | `bitmap_size` | Number of bits set in the bitmap [include/afl-fuzz.h:288]() |
| **Scheduling** | `perf_score` | Performance score for mutation counts [include/afl-fuzz.h:307]() |
| | `weight` | Normalized weight for the alias table [include/afl-fuzz.h:308]() |
| | `favored` | Boolean: is this entry favored? [include/afl-fuzz.h:281]() |
| | `handicap` | Cycles behind schedule [include/afl-fuzz.h:284]() |
| **State** | `was_fuzzed` | Has undergone havoc fuzzing [include/afl-fuzz.h:277]() |
| | `passed_det` | Completed deterministic stages [include/afl-fuzz.h:278]() |
| | `trim_done` | Has been successfully trimmed [include/afl-fuzz.h:276]() |
| | `disabled` | Excluded from selection (redundant) [include/afl-fuzz.h:282]() |

Sources: [include/afl-fuzz.h:261-334]()

## Power Schedules and Score Calculation

AFL++ implements multiple power schedules that compute a `perf_score` for each queue entry. This score determines how many mutations the fuzzer will attempt on that input during the havoc stage.

### The `calculate_score` Function
The core logic resides in `calculate_score(afl_state_t *afl, struct queue_entry *q)` in `src/afl-fuzz-queue.c`.

1.  **Base Score**: Starts with a base value derived from execution time and bitmap size [src/afl-fuzz-queue.c:1134-1150]().
2.  **Execution Time Adjustment**: Faster inputs get a higher score. If `q->exec_us` is significantly lower than `avg_exec_us`, the score is multiplied [src/afl-fuzz-queue.c:1152-1175]().
3.  **Bitmap Size Adjustment**: Inputs covering more edges get a higher score [src/afl-fuzz-queue.c:1177-1195]().
4.  **Handicap Adjustment**: Entries that haven't been fuzzed for many cycles receive a boost [src/afl-fuzz-queue.c:1197-1205]().
5.  **Depth Adjustment**: Shallow entries (closer to initial seeds) are often prioritized [src/afl-fuzz-queue.c:1207-1215]().

### Schedule Types
AFL++ supports several schedules defined in `include/afl-fuzz.h` and handled in `src/afl-fuzz-queue.c`. The `afl_state_t` struct holds the currently active schedule in `afl->schedule` [src/afl-fuzz-state.c:58]().

| Schedule | Characteristics | Identifier |
|----------|-----------------|----------------|
| **EXPLORE** | Balanced exploration (Default). | `EXPLORE` [src/afl-fuzz-state.c:58]() |
| **FAST** | Favors new, shallow entries. | `FAST` [src/afl-fuzz-queue.c:166]() |
| **COE** | Cut-off Exponential. | `COE` [src/afl-fuzz-queue.c:166]() |
| **LIN** | Linear increase with depth. | `LIN` [src/afl-fuzz-queue.c:166]() |
| **QUAD** | Quadratic increase with depth. | `QUAD` [src/afl-fuzz-queue.c:166]() |
| **MMOPT** | Modified MOpt schedule. | `MMOPT` [src/afl-fuzz-queue.c:310]() |

The available power schedule names are stored in the `power_names` array [src/afl-fuzz-state.c:33-35]().

Sources: [src/afl-fuzz-queue.c:149-300](), [src/afl-fuzz-queue.c:1115-1310](), [src/afl-fuzz-state.c:33-35](), [src/afl-fuzz-state.c:50-80]()

## Input Selection: The Alias Method

AFL++ uses the **Alias Method** to select the next queue entry in $O(1)$ time. This ensures that inputs with higher `perf_score` are picked more frequently without the $O(N)$ overhead of a standard weighted random selection.

### Table Construction
The function `create_alias_table(afl_state_t *afl)` builds the selection table:
1.  Allocates or reallocates memory for `alias_table` and `alias_probability` based on `queued_items` [src/afl-fuzz-queue.c:72-95]().
2.  Calculates weights for all active entries based on the current power schedule, execution time, length, and bitmap size [src/afl-fuzz-queue.c:116-290]().
3.  Normalizes weights and fills the alias table using `Small` and `Large` work arrays to allow weighted random sampling [src/afl-fuzz-queue.c:415-445]().

### Selection Logic
The function `select_next_queue_entry(afl_state_t *afl)` performs the $O(1)$ lookup:
```c
u32 s = rand_below(afl, afl->queued_items);
double p = rand_next_percent(afl);
return (p < afl->alias_probability[s] ? s : afl->alias_table[s]);
```
Sources: [src/afl-fuzz-queue.c:50-63](), [src/afl-fuzz-queue.c:67-105]()

## Queue Management Operations

### Favored Marking (`update_bitmap_score`)
AFL++ tries to find a minimal set of test cases that cover every edge seen so far. These are marked as `favored`.
- **Logic**: For every byte in the `virgin_bits` bitmap, AFL++ tracks the "top" entry that hits that edge with the best (lowest) `len * exec_us` product.
- **Top Rated**: The `top_rated` array in `afl_state_t` holds pointers to these winning entries [src/afl-fuzz-state.c:89]().

Sources: [src/afl-fuzz-state.c:89](), [src/afl-fuzz-queue.c:1320-1360]()

### Culling the Queue (`cull_queue`)
To keep the fuzzing loop efficient, AFL++ periodically "culls" the queue to identify redundant entries.
- **Function**: `cull_queue(afl_state_t *afl)` [src/afl-fuzz-queue.c:1320]().
- **Process**: It iterates through the entire bitmap. For each bit, it checks if it is already covered by a previously marked "favored" entry. If an entry doesn't provide any *unique* coverage compared to other favored entries, it is marked as `redundant`.
- **Result**: Redundant entries are not deleted but are skipped more often during the fuzzing loop to save time.

Sources: [src/afl-fuzz-queue.c:1315-1420](), [src/afl-fuzz-bitmap.c:234-267](), [src/afl-fuzz-state.c:89]()

## Testcase Cache

AFL++ maintains an in-memory cache of testcase data to avoid repeated disk I/O.

### Implementation Details
- **Structure**: Managed within `afl_state_t` using cache related fields [src/afl-fuzz-state.c:77-78]().
- **Access**: When `fuzz_one` or a mutation stage needs an input, it first checks if the data is cached in `q->testcase_buf` [include/afl-fuzz.h:296](). If not, it reads from disk and attempts to cache it if space allows.
- **Limits**: The cache size is controlled by `q_testcase_max_cache_size` (defaulting based on `TESTCASE_CACHE_SIZE`) and `q_testcase_max_cache_entries` [src/afl-fuzz-state.c:77-78]().

Sources: [include/afl-fuzz.h:296-300](), [src/afl-fuzz-state.c:77-78]()

## Data Flow: Queue Entry Lifecycle

The following diagram illustrates the lifecycle of an input from discovery to scheduling.

```mermaid
sequenceDiagram
    participant Target as "Target Execution"
    participant Bitmap as "Bitmap Management"
    participant Queue as "Queue Management"
    participant Sched as "Input Scheduler"

    Target->>Bitmap: Report Coverage (trace_bits)
    Bitmap->>Bitmap: has_new_bits() [src/afl-fuzz-bitmap.c:234]
    alt New Coverage Found
        Bitmap->>Queue: add_to_queue()
        Queue->>Queue: Initialize queue_entry [include/afl-fuzz.h:266]
        Queue->>Queue: calibrate_case()
    end
    
    Queue->>Queue: update_bitmap_score() (Mark Favored)
    Queue->>Queue: cull_queue() [src/afl-fuzz-queue.c:1320] (Mark Redundant)
    
    Sched->>Sched: create_alias_table() [src/afl-fuzz-queue.c:67]
    Sched->>Queue: select_next_queue_entry() [src/afl-fuzz-queue.c:50]
    Queue-->>Sched: Return queue_entry
    Sched->>Queue: calculate_score() [src/afl-fuzz-queue.c:1115]
    Sched->>Target: Mutate & Execute (Havoc)
```

Sources: [src/afl-fuzz-queue.c:50-67](), [src/afl-fuzz-queue.c:1115-1320](), [src/afl-fuzz-bitmap.c:234](), [include/afl-fuzz.h:266]()

## Code Entity Map

This diagram bridges the conceptual "Queue Management" logic to the specific functions and variables in the C source code.

```mermaid
graph LR
    subgraph "Logic_Space"
        PICK["Input Selection"]
        SCORE["Power Scoring"]
        MIN["Corpus Minimization"]
        ADD["New Seed Handling"]
    end

    subgraph "Code_Space_src/afl-fuzz-queue.c"
        PICK_FUNC["select_next_queue_entry()"]
        ALIAS_FUNC["create_alias_table()"]
        SCORE_FUNC["calculate_score()"]
        CULL_FUNC["cull_queue()"]
    end

    subgraph "Code_Space_src/afl-fuzz-bitmap.c"
        HAS_NEW["has_new_bits()"]
    end

    subgraph "Data_Structures_include/afl-fuzz.h"
        QE_STRUCT["struct queue_entry"]
        AF_STATE["afl_state_t->queue_buf"]
    end

    PICK --> PICK_FUNC
    PICK_FUNC --> ALIAS_FUNC
    SCORE --> SCORE_FUNC
    MIN --> CULL_FUNC
    ADD --> HAS_NEW
    HAS_NEW --> QE_STRUCT
    QE_STRUCT --> AF_STATE
```

Sources: [src/afl-fuzz-queue.c:50](), [src/afl-fuzz-queue.c:67](), [src/afl-fuzz-queue.c:1115](), [src/afl-fuzz-queue.c:1320](), [src/afl-fuzz-bitmap.c:234](), [include/afl-fuzz.h:266]()

---

# Page: Statistics and Monitoring

# Statistics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [afl-plot](afl-plot)
- [afl-whatsup](afl-whatsup)
- [benchmark/COMPARISON.md](benchmark/COMPARISON.md)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/benchmark-results.jsonl](benchmark/benchmark-results.jsonl)
- [benchmark/benchmark.ipynb](benchmark/benchmark.ipynb)
- [benchmark/benchmark.py](benchmark/benchmark.py)
- [docs/rpc_statsd.md](docs/rpc_statsd.md)
- [include/afl-fuzz.h](include/afl-fuzz.h)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-frameshift.c](src/afl-fuzz-frameshift.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-skipdet.c](src/afl-fuzz-skipdet.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz-statsd.c](src/afl-fuzz-statsd.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [src/afl-main.c](src/afl-main.c)
- [test/test-unittests.sh](test/test-unittests.sh)
- [test/unittests/unit_hash.c](test/unittests/unit_hash.c)
- [test/unittests/unit_list.c](test/unittests/unit_list.c)
- [test/unittests/unit_maybe_alloc.c](test/unittests/unit_maybe_alloc.c)
- [test/unittests/unit_preallocable.c](test/unittests/unit_preallocable.c)
- [test/unittests/unit_rand.c](test/unittests/unit_rand.c)

</details>



This page documents AFL++'s statistics collection, performance tracking, and monitoring systems. These components provide real-time visibility into the fuzzer's internal state, execution efficiency, and coverage progress.

## Purpose and Scope

AFL++ provides a multi-layered monitoring infrastructure designed for both human observation and automated metrics ingestion:

1.  **Terminal Status Screen**: A high-density dashboard generated by `show_stats()` [src/afl-fuzz-stats.c:750-1350]().
2.  **fuzzer_stats**: A machine-readable snapshot of current metrics [src/afl-fuzz-stats.c:324-478]().
3.  **plot_file**: Time-series CSV data (`plot_data`) for historical analysis and graphing [src/afl-fuzz-stats.c:480-594]().
4.  **StatsD Integration**: Real-time metric streaming to external monitoring stacks via UDP [src/afl-fuzz-statsd.c:1-260]().
5.  **fuzzer_setup**: A record of the campaign's initial environment and command line [src/afl-fuzz-stats.c:84-175]().

## Statistics Collection Architecture

The statistics system is deeply integrated into the main fuzzing loop. Metrics are updated after every execution and periodically flushed to disk or network sinks.

### Data Flow and Code Entities
The following diagram maps the flow from the execution core to monitoring outputs, highlighting key functions and data structures.

```mermaid
graph TB
    subgraph "Execution Core [src/afl-fuzz-run.c]"
        node_run["fuzz_run_target()"] -- "Update exec_us / total_execs" --> node_state["afl_state_t [include/afl-fuzz.h]"]
    end
    
    subgraph "Coverage Core [src/afl-fuzz-bitmap.c]"
        node_has_new["has_new_bits()"] -- "Update virgin_bits / queued_discovered" --> node_state
    end

    subgraph "Monitoring Logic [src/afl-fuzz-stats.c]"
        node_state -- "Read Metrics" --> node_show["show_stats()"]
        node_state -- "Atomic Write" --> node_write_stats["write_stats_file()"]
        node_state -- "Periodic Append" --> node_plot["maybe_update_plot_file()"]
    end

    subgraph "External Integration"
        node_show --> node_stdout["Terminal (STDOUT)"]
        node_write_stats --> node_fstats["out_dir/fuzzer_stats"]
        node_plot --> node_pdata["out_dir/plot_data"]
        node_state -- "statsd_send_metric()" --> node_statsd["StatsD UDP Sink [src/afl-fuzz-statsd.c]"]
    end
```
Sources: [src/afl-fuzz-run.c:50-137](), [src/afl-fuzz-bitmap.c:234-267](), [src/afl-fuzz-stats.c:1-30](), [src/afl-fuzz-statsd.c:185-260]()

## Core Statistics Data Model

Metrics are primarily stored within the `afl_state_t` structure [include/afl-fuzz.h:687-1000]().

### Execution and Timing Metrics
- **Total Executions**: Tracked in `afl->fsrv.total_execs` [src/afl-fuzz-stats.c:266]().
- **Campaign Timing**: `afl->start_time` marks the beginning of the current run, while `afl->prev_run_time` is loaded from previous `fuzzer_stats` when resuming [src/afl-fuzz-stats.c:45-46, 229]().
- **Subsystem Latency**: Microsecond-resolution timers for specific phases:
    - `calibration_time_us` [src/afl-fuzz-stats.c:242]().
    - `sync_time_us` [src/afl-fuzz-stats.c:247]().
    - `trim_time_us` [src/afl-fuzz-stats.c:258]().
    - `cmplog_time_us` [src/afl-fuzz-stats.c:253]().

### Mutation and Stage Profiling
AFL++ tracks the effectiveness of different mutation stages:
- **Havoc Profiling**: `havoc_profile` stores time spent and edges found during havoc stages [include/afl-fuzz.h:180-188]().
- **Inference Profiling**: `inf_profile` tracks bytes skipped and execution costs during the inference stage [include/afl-fuzz.h:172-177]().
- **Frameshift Stats**: Tracked for the frameshift mutation engine via `struct frameshift_stats` [include/afl-fuzz.h:233-240]().
- **SkipDet Stats**: Global skip deterministic metadata is stored in `skipdet_g` [include/afl-fuzz.h:252-264]().

Sources: [include/afl-fuzz.h:172-264](), [src/afl-fuzz-stats.c:225-270](), [src/afl-fuzz-skipdet.c:45-108](), [src/afl-fuzz-frameshift.c:179-201]()

## Terminal Status Screen

The `show_stats()` function renders the terminal UI. It uses ANSI escape codes to provide a color-coded view of the fuzzer's health.

### Fuzzing State Logic
The fuzzer's high-level state (e.g., "in progress", "final phase", "finished") is determined by `get_fuzzing_state()` based on the time elapsed since the last discovery [src/afl-fuzz-stats.c:37-82]().

```mermaid
graph TD
    A["get_fuzzing_state() [src/afl-fuzz-stats.c]"] --> B{"non_instrumented_mode?"}
    B -- "Yes" --> C["'in progress'"]
    B -- "No" --> D{"Run time < 5 min?"}
    D -- "Yes" --> E["'started :-)'"]
    D -- "No" --> F{"Finds/Time ratio?"}
    F -- "> 75% idle" --> G["'finished...'"]
    F -- "> 50% idle" --> H["'final phase'"]
    F -- "< 50% idle" --> C
```
Sources: [src/afl-fuzz-stats.c:37-82]()

### UI Components
- **Cycle Progress**: Displays `afl->queue_cycle` and the current `afl->stage_name` [src/afl-fuzz-state.c:58, 62]().
- **Stability**: Calculated by comparing coverage maps across multiple executions of the same input during calibration [src/afl-fuzz-stats.c:210]().
- **Power Schedule**: Displays the active schedule name from `power_names` [src/afl-fuzz-state.c:33-35]().

## Machine-Readable Outputs

### fuzzer_stats
This file is updated periodically (default every 5 seconds) via `write_stats_file()`. It provides a flat key-value format for tools like `afl-whatsup`.
- **Atomic Updates**: AFL++ writes to `.fuzzer_stats.tmp` and renames it to ensure the file is never partially written [src/afl-fuzz-stats.c:324-478]().
- **Resume Loading**: On startup, `load_stats_file()` parses the existing file to restore state like `prev_run_time` and `total_execs` [src/afl-fuzz-stats.c:186-322]().

### plot_data (CSV)
The `maybe_update_plot_file()` function appends time-series data [src/afl-fuzz-stats.c:480-594]().
| Column | Code Entity | Description |
| :--- | :--- | :--- |
| 1 | `unix_time` | Current timestamp |
| 2 | `afl->queue_cycle` | Number of queue cycles completed |
| 3 | `afl->cur_path` | Current queue entry index |
| 4 | `afl->queued_items` | Total items in queue |
| 8 | `afl->unique_crashes` | Unique crashes found |

Sources: [src/afl-fuzz-stats.c:186-594]()

## StatsD Integration

The `rpc_statsd` interface allows AFL++ to push metrics to a remote server. This is useful for large-scale distributed fuzzing [docs/rpc_statsd.md:1-22]().

- **Initialization**: `statsd_socket_init()` sets up the UDP connection [src/afl-fuzz-statsd.c:148-193]().
- **Tag Flavors**: Supports multiple formats (DogStatsD, Librato, InfluxDB, SignalFX) via `statsd_setup_format()` [src/afl-fuzz-statsd.c:102-146]().
- **Transmission**: `statsd_send_metric()` transmits values like `execs_per_sec` and `corpus_count` [src/afl-fuzz-statsd.c:195-260]().

Sources: [src/afl-fuzz-statsd.c:1-260](), [docs/rpc_statsd.md:54-81]()

## External Monitoring Utilities

### afl-whatsup
A status check tool for synchronized AFL++ instances [afl-whatsup:1-18]().
- **Liveness Check**: It uses `kill -0` on the `fuzzer_pid` found in `fuzzer_stats` to determine if an instance is alive [afl-whatsup:231-279]().
- **Summary**: Aggregates `TOTAL_EXECS`, `TOTAL_EPS`, and `TOTAL_CRASHES` [afl-whatsup:281-320]().

### afl-plot
Generates gnuplot images from `plot_data` [afl-plot:1-22]().
- **Output**: Produces PNG images (`high_freq.png`, `low_freq.png`, `exec_speed.png`, `edges.png`) [afl-plot:150-153]().
- **Multi-fuzzer Overlay**: Supports comparing multiple directories [afl-plot:58-117]().

Sources: [afl-whatsup:1-320](), [afl-plot:1-250]()

## Performance Benchmarking

AFL++ includes a `benchmark.py` script to evaluate fuzzer performance across different hardware and configurations [benchmark/benchmark.py:1-9]().

### Benchmark Components
- **Target Comparison**: Compares standard instrumentation vs. persistent mode with shared memory [benchmark/benchmark.py:51-57]().
- **Configuration Detection**: Records kernel mitigations, ASLR state, and CPU frequency [benchmark/benchmark.py:106-115, 162-175]().
- **Results Format**: Data is stored in JSONL format for automated analysis [benchmark/benchmark-results.jsonl:1-17]().

Sources: [benchmark/benchmark.py:1-175](), [benchmark/benchmark-results.jsonl:1-17](), [benchmark/COMPARISON.md:1-14]()

---

# Page: Distributed Fuzzing and Synchronization

# Distributed Fuzzing and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/afl-fuzz.h](include/afl-fuzz.h)
- [include/common.h](include/common.h)
- [include/forkserver.h](include/forkserver.h)
- [src/afl-analyze.c](src/afl-analyze.c)
- [src/afl-common.c](src/afl-common.c)
- [src/afl-forkserver.c](src/afl-forkserver.c)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [src/afl-showmap.c](src/afl-showmap.c)
- [src/afl-tmin.c](src/afl-tmin.c)

</details>



## Purpose and Scope

This document describes AFL++'s distributed fuzzing capabilities, which enable multiple fuzzer instances to run in parallel and share discovered test cases. This includes the main/secondary node architecture, foreign fuzzer synchronization, and the underlying file-based synchronization mechanism. It also covers CPU affinity management to ensure optimal performance in multi-core environments by preventing resource contention.

For information about the core fuzzing loop and test case execution, see [Main Fuzzing Loop and Mutation Strategies](3.1). For queue management details, see [Queue Management and Input Scheduling](3.4).

---

## Architecture Overview

AFL++ supports distributed fuzzing through a shared directory structure where multiple fuzzer instances coordinate by reading and writing test cases. The architecture supports both homogeneous AFL++ instances and heterogeneous foreign fuzzers.

### Distributed Fuzzing Topology

The diagram below illustrates the relationship between fuzzer instances and the synchronization directory.

```mermaid
graph TB
    subgraph SyncDir["Sync Directory (afl->sync_dir)"]
        MainNode1["Main Node 1<br/>(afl->is_main_node=1)<br/>ID: fuzzer1"]
        MainNode2["Main Node 2<br/>ID: fuzzer2"]
        Secondary1["Secondary Node 1<br/>(afl->is_secondary_node=1)<br/>ID: fuzzer3"]
        Secondary2["Secondary Node 2<br/>ID: fuzzer4"]
        Foreign1["Foreign Fuzzer Dir<br/>(afl->foreign_syncs[0])"]
    end
    
    subgraph MainNode1Out["fuzzer1/"]
        M1Queue["queue/"]
        M1Crashes["crashes/"]
        M1Stats["fuzzer_stats"]
    end
    
    subgraph MainNode2Out["fuzzer2/"]
        M2Queue["queue/"]
        M2Crashes["crashes/"]
    end
    
    subgraph Secondary1Out["fuzzer3/"]
        S1Queue["queue/"]
        S1Crashes["crashes/"]
    end
    
    subgraph ForeignOut["foreign_fuzzer/"]
        FQueue["queue/"]
    end
    
    SyncProcess["sync_fuzzers()<br/>[src/afl-fuzz-run.c:1164]"]
    ForeignSync["read_foreign_testcases()<br/>[src/afl-fuzz-init.c:646]"]
    
    MainNode1 --> MainNode1Out
    MainNode2 --> MainNode2Out
    Secondary1 --> Secondary1Out
    Foreign1 --> ForeignOut
    
    MainNode1 -.->|reads| M2Queue
    MainNode1 -.->|reads| S1Queue
    MainNode2 -.->|reads| M1Queue
    Secondary1 -.->|reads| M1Queue
    Secondary1 -.->|reads| M2Queue
    
    SyncProcess --> MainNode1
    SyncProcess --> Secondary1
    ForeignSync --> MainNode1
    ForeignSync -.->|only main nodes| Foreign1
```

**Sources:** [src/afl-fuzz.c:1400-1550](), [src/afl-fuzz-run.c:1164-1380](), [include/afl-fuzz.h:878-881](), [include/afl-fuzz.h:900-901]()

---

## Fuzzer Instance Roles

### Main Nodes (-M)

Main nodes are designated with the `-M` flag and have special responsibilities in a fuzzing campaign. They can perform deterministic fuzzing, synchronize with foreign fuzzers, and participate in job splitting.

**Command-line syntax:**
```bash
afl-fuzz -M <fuzzer_id>[:<node_id>/<node_max>] ...
```

**Key characteristics:**
- **Deterministic fuzzing enabled**: Unlike secondary nodes, main nodes do not skip deterministic stages by default.
- **Forced seed selection**: Sets `afl->old_seed_selection = 1` for sequential queue walking [src/afl-fuzz.c:1435]().
- **Trimming disabled**: Sets `afl->disable_trim = 1` [src/afl-fuzz.c:1436]().
- **Job splitting support**: When specified as `-M fuzzer1:1/3`, splits deterministic work across multiple main nodes [src/afl-fuzz.c:1442-1455]().
- **Foreign fuzzer sync**: Can use `-F` flag to import from non-AFL++ fuzzers [src/afl-fuzz.c:1515-1540]().

**Job splitting mechanism:**
When configured with `main_node_id` and `main_node_max`, deterministic stages are distributed based on the queue entry checksum. This check is performed in the main fuzzing loop `fuzz_one_original()` [src/afl-fuzz-one.c:1020-1030]().

**Sources:** [src/afl-fuzz.c:1400-1460](), [src/afl-fuzz-one.c:1020-1030]()

### Secondary Nodes (-S)

Secondary nodes are designated with the `-S` flag and focus on non-deterministic fuzzing. They are designed for scaling parallel fuzzing instances.

**Command-line syntax:**
```bash
afl-fuzz -S <fuzzer_id> ...
```

**Key characteristics:**
- **No deterministic fuzzing**: Skip deterministic stages, only perform havoc/splicing [src/afl-fuzz.c:1510]().
- **Import from all instances**: Read queue entries from all other fuzzers in the sync directory.
- **Faster throughput**: By skipping expensive deterministic stages, they achieve higher execution rates.

**Sources:** [src/afl-fuzz.c:1465-1510]()

### Foreign Fuzzer Integration (-F)

The `-F` flag enables importing test cases from non-AFL++ fuzzers (e.g., libFuzzer, Honggfuzz).

**Requirements:**
- Must be used with a main node (`-M`).
- Can specify up to `FOREIGN_SYNCS_MAX` foreign directories [include/config.h:200]().
- Foreign directory should contain a `queue/` subdirectory with test cases.

**Implementation details:**
The `foreign_syncs` array in `afl_state_t` stores each foreign fuzzer configuration [include/afl-fuzz.h:900-901](). Foreign test cases are imported via `read_foreign_testcases()`, which scans the directory for new files and executes them to check for interesting coverage [src/afl-fuzz-init.c:646-750]().

**Sources:** [src/afl-fuzz.c:1515-1540](), [src/afl-fuzz-init.c:646-750](), [include/afl-fuzz.h:878-901]()

---

## Synchronization Mechanism

### Sync Process Flow

The synchronization process is periodic and file-based, triggered by `sync_fuzzers()` at configurable intervals.

```mermaid
sequenceDiagram
    participant Main as "Main Fuzzing Loop<br/>[src/afl-fuzz.c]"
    participant MaybeSync as "maybe_sync_fuzzers()<br/>[src/afl-fuzz.c:1000]"
    participant Sync as "sync_fuzzers()<br/>[src/afl-fuzz-run.c:1164]"
    participant FS as "File System<br/>(sync_dir)"
    participant IsKnown as "is_known_case()<br/>[src/afl-fuzz-run.c:1050]"
    
    Main->>MaybeSync: Check if sync needed
    MaybeSync->>MaybeSync: cur_time > last_sync_time + sync_interval?
    alt Time to sync
        MaybeSync->>Sync: sync_fuzzers(afl)
        Sync->>FS: scandir(sync_dir)
        FS-->>Sync: List of fuzzer directories
        
        loop For each fuzzer instance
            Sync->>FS: scandir(instance/queue)
            FS-->>Sync: List of queue entries
            
            loop For each queue entry
                Sync->>IsKnown: is_known_case(name)
                IsKnown-->>Sync: true/false
                alt Not our own case
                    Sync->>Sync: lstat(file)
                    alt mtime > last_sync_time
                        Sync->>Sync: read file, execute, save if interesting
                        Sync->>Sync: Update afl->queued_imported
                    end
                end
            end
        end
        
        Sync->>Sync: Update afl->last_sync_time
        Sync->>Sync: Update afl->last_sync_cycle
    end
    MaybeSync-->>Main: Return
```

**Sources:** [src/afl-fuzz.c:1000-1050](), [src/afl-fuzz-run.c:1164-1380]()

### Deduplication Strategy

AFL++ implements multiple strategies to avoid importing duplicate test cases:

1.  **Origin tracking via filename pattern**: The `is_known_case()` function checks if a test case originated from the current instance by examining the filename for the `sync_id` [src/afl-fuzz-run.c:1050-1150]().
2.  **Coverage-based filtering**: During sync, each imported test case is executed via `fuzz_run_target()` [src/afl-fuzz-run.c:1320](). Only those providing new coverage are added to the queue via `save_if_interesting()` [src/afl-fuzz-run.c:1340]().
3.  **Modification time tracking**: Each fuzzer instance tracks the last sync time per instance to avoid re-scanning unchanged files [src/afl-fuzz-run.c:1280]().

**Sources:** [src/afl-fuzz-run.c:1050-1150](), [src/afl-fuzz-run.c:1164-1380]()

---

## Affinity Locking

To ensure that multiple fuzzer instances do not contend for the same CPU core, AFL++ uses an affinity locking mechanism.

When `afl->sync_id` is present, the fuzzer attempts to create a `.affinity_lock` file in the `sync_dir` [src/afl-fuzz-init.c:174-176](). This acts as a mutex for the CPU core scanning process:

1.  **Lock Acquisition**: The fuzzer waits for the lock file if it exists by attempting to `open()` with `O_CREAT | O_EXCL` [src/afl-fuzz-init.c:179-195]().
2.  **Core Scanning**: It scans `/proc` (on Linux) [src/afl-fuzz-init.c:201-258]() or uses `sysctl` (on BSD) [src/afl-fuzz-init.c:260-310]() to find cores not bound to other processes.
3.  **Binding**: Once a free core is found, it calls `bind_cpu()` [src/afl-fuzz-init.c:39-110]().
4.  **Lock Release**: The lock file is unlinked in the `at_exit()` handler [src/afl-fuzz.c:157-158]().

**Sources:** [src/afl-fuzz-init.c:115-332](), [src/afl-fuzz-init.c:39-110](), [src/afl-fuzz.c:157-158]()

---

## Configuration Reference

### Environment Variables

| Variable | Description |
| :--- | :--- |
| `AFL_IMPORT_FIRST` | Sync with other instances at startup before fuzzing [src/afl-fuzz.c:2150](). |
| `AFL_NO_AFFINITY` | Disable CPU binding [src/afl-fuzz-init.c:121](). |
| `AFL_TRY_AFFINITY` | Attempt affinity but do not fatal on failure [src/afl-fuzz-init.c:141](). |
| `AFL_SYNC_TIME` | Overrides the default sync interval [src/afl-fuzz-state.c:72](). |

### Sync Timing Logic

If `AFL_SYNC_TIME` is not set, the sync interval (`afl->sync_time`) defaults to `SYNC_TIME` (usually 30 seconds) [src/afl-fuzz-state.c:72](). It adaptively manages the timing in the main loop to ensure coordination doesn't bottleneck execution.

**Sources:** [src/afl-fuzz-state.c:72](), [src/afl-fuzz.c:1000-1050]()

---

## Core Entities and Functions

| Entity | Role | Location |
| :--- | :--- | :--- |
| `afl_state_t` | Central state structure containing sync parameters like `sync_dir` and `sync_id`. | [include/afl-fuzz.h:531-1033]() |
| `sync_fuzzers()` | Iterates through `sync_dir` to import test cases from other instances. | [src/afl-fuzz-run.c:1164-1380]() |
| `is_known_case()` | Deduplication logic based on filename metadata and `sync_id`. | [src/afl-fuzz-run.c:1050-1150]() |
| `bind_to_free_cpu()` | Orchestrates CPU affinity and core locking using `.affinity_lock`. | [src/afl-fuzz-init.c:115-332]() |
| `read_foreign_testcases()` | Imports test cases from foreign fuzzer queues (e.g., Honggfuzz). | [src/afl-fuzz-init.c:646-750]() |
| `bind_cpu()` | Platform-specific CPU affinity binding logic (Linux/BSD/Solaris). | [src/afl-fuzz-init.c:39-110]() |

**Sources:** [include/afl-fuzz.h:878-881](), [src/afl-fuzz-run.c:1164-1380](), [src/afl-fuzz-init.c:115-332](), [src/afl-fuzz-init.c:39-110]()

---

# Page: Binary-only Fuzzing Modes

# Binary-only Fuzzing Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/qemu_bridge.yml](.github/workflows/qemu_bridge.yml)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [qemu_bridge/IMPLEMENTATION_STATUS.md](qemu_bridge/IMPLEMENTATION_STATUS.md)
- [qemu_bridge/README.md](qemu_bridge/README.md)
- [qemu_bridge/fastexit/Makefile](qemu_bridge/fastexit/Makefile)
- [qemu_bridge/fastexit/README.md](qemu_bridge/fastexit/README.md)
- [qemu_mode/README.md](qemu_mode/README.md)
- [qemu_mode/README.persistent.md](qemu_mode/README.persistent.md)
- [qemu_mode/README.wine.md](qemu_mode/README.wine.md)
- [qemu_mode/fastexit/Makefile](qemu_mode/fastexit/Makefile)
- [qemu_mode/fastexit/README.md](qemu_mode/fastexit/README.md)
- [qemu_mode/fastexit/fastexit.c](qemu_mode/fastexit/fastexit.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)

</details>



## Purpose and Scope

This document provides a high-level overview of AFL++'s binary-only fuzzing capabilities for targets where source code is unavailable. Binary-only modes use dynamic instrumentation, binary rewriting, or emulation to provide coverage feedback, enabling the fuzzing of closed-source executables, cross-architecture binaries, and full-system snapshots.

For fuzzing targets with source code available, see [Compilation and Instrumentation](#2). For detailed implementation details, see the child pages: [QEMU Mode and QEMU Bridge](#4.1), [FRIDA Mode](#4.2), [Unicorn Mode](#4.3), and [Nyx Mode and Other Binary Modes](#4.4).

## Overview of Binary-only Modes

AFL++ provides several primary binary-only fuzzing modes, each optimized for different operating systems and performance requirements. These modes allow AFL++ to operate as a "graybox" fuzzer by injecting instrumentation at runtime or via emulation [docs/fuzzing_binary-only_targets.md:9-11]().

### Selection Logic and Architecture

The following diagram maps target characteristics to the appropriate AFL++ binary mode and the corresponding code entities involved in the execution.

Title: Binary-only Mode Selection and Code Integration
```mermaid
graph TB
    subgraph "Target_Context"
        [LINUX_USR] -- "Linux User-Space x86/ARM/MIPS" --> [QEMU_ENGINE]
        [MAC_IOS] -- "macOS/iOS/Android x86_64/AArch64" --> [FRIDA_ENGINE]
        [EMBEDDED] -- "Bare Metal/Blob Non-OS" --> [UNICORN_ENGINE]
        [SYSTEM] -- "Full System/Kernel x86_64 Snapshots" --> [NYX_ENGINE]
    end
    
    subgraph "AFL_Binary_Engines"
        [QEMU_ENGINE] -- "afl-qemu-trace / afl-qemu-bridge" --> [Q_FLAG]
        [FRIDA_ENGINE] -- "afl-frida-trace.so" --> [O_FLAG]
        [UNICORN_ENGINE] -- "unicornafl" --> [U_FLAG]
        [NYX_ENGINE] -- "libnyx.so" --> [X_FLAG]
    end
    
    subgraph "Fuzzer_Interface"
        [Q_FLAG] -- "afl-fuzz -Q" --> [CORE]
        [O_FLAG] -- "afl-fuzz -O" --> [CORE]
        [U_FLAG] -- "afl-fuzz -U" --> [CORE]
        [X_FLAG] -- "afl-fuzz -X/-Y" --> [CORE]
    end
    
    [CORE] -- "afl-fuzz core" --> [EXIT]
```
Sources: [docs/fuzzing_binary-only_targets.md:26-31](), [docs/fuzzing_binary-only_targets.md:93-97](), [docs/fuzzing_binary-only_targets.md:125-129](), [docs/fuzzing_binary-only_targets.md:135-142]()

### Mode Comparison

| Feature | QEMU Mode | FRIDA Mode | Unicorn Mode | Nyx Mode |
|---------|-----------|------------|--------------|----------|
| **Platform** | Linux [docs/features.md:87-87]() | Linux, macOS, Android [docs/features.md:86-86]() | Cross-platform [docs/fuzzing_binary-only_targets.md:143-144]() | Linux [docs/features.md:90-90]() |
| **Architecture** | x86, ARM, MIPS, etc. [qemu_mode/README.md:45-47]() | x86/64, AArch64 [docs/fuzzing_binary-only_targets.md:97-97]() | Arbitrary (CPU only) [docs/fuzzing_binary-only_targets.md:137-141]() | x86_64 [docs/features.md:90-90]() |
| **Speed** | 2-5x slower than native [qemu_mode/README.md:23-23]() | Slightly faster than QEMU [docs/fuzzing_binary-only_targets.md:95-96]() | Emulation speed [docs/fuzzing_binary-only_targets.md:141-142]() | High (Snapshot-based) [docs/fuzzing_binary-only_targets.md:127-128]() |
| **Persistent** | Yes [qemu_mode/README.md:104-107]() | Yes [docs/fuzzing_binary-only_targets.md:109-113]() | Yes [docs/features.md:15-15]() | Yes [docs/features.md:22-22]() |
| **CmpLog** | Yes [qemu_mode/README.md:160-167]() | Yes [docs/features.md:17-17]() | Yes [docs/features.md:17-17]() | No [docs/features.md:17-17]() |

Sources: [docs/features.md:11-24](), [docs/fuzzing_binary-only_targets.md:13-23](), [docs/fuzzing_binary-only_targets.md:62-65](), [docs/fuzzing_binary-only_targets.md:109-113]()

## QEMU Mode Overview

QEMU mode is the most common solution for Linux-based binary fuzzing. It uses a patched version of QEMU's user-space emulation to track edge coverage [docs/fuzzing_binary-only_targets.md:26-31]().

- **Core Component**: The `afl-qemu-trace` binary, built via `build_qemu_support.sh` [qemu_mode/README.md:29-33]().
- **Performance**: Supports **Persistent Mode** for a 3-8x speed increase over standard QEMU emulation and **Deferred Initialization** via `AFL_ENTRYPOINT` [qemu_mode/README.md:90-99]().
- **QEMU Bridge**: A newer backend based on QEMU 10.2 / `qemu-libafl-bridge` is available. It is recommended if the legacy `qemuafl` fails (e.g., for Risc-V) [qemu_mode/README.md:5-13]().
- **CompareCoverage**: Preload `libcompcov.so` and set `AFL_COMPCOV_LEVEL` to enable sub-instrumentation for comparisons, similar to LAF-Intel [qemu_mode/README.md:142-158]().

For details, see [QEMU Mode and QEMU Bridge](#4.1).

## FRIDA Mode Overview

FRIDA mode is the primary choice for macOS (Intel and M1) and Android fuzzing. It uses the FRIDA Stalker engine to instrument code blocks at runtime [docs/fuzzing_binary-only_targets.md:93-97]().

- **Build**: Compiled using `gmake` in the `frida_mode` directory [docs/fuzzing_binary-only_targets.md:99-104]().
- **Flexibility**: Highly scriptable via JavaScript API and TypeScript bindings, allowing users to define custom hooks and entrypoints.
- **Persistent Mode**: Supported on x86_64 and AArch64 [docs/fuzzing_binary-only_targets.md:109-113]().
- **Instrumentation**: Injects coverage hooks using Stalker to track edge transitions at runtime.

For details, see [FRIDA Mode](#4.2).

## Unicorn Mode Overview

Unicorn mode is designed for targets that cannot run as standard OS processes (e.g., bare-metal firmware). It emulates the CPU state and requires a custom harness to handle memory mapping and I/O [docs/fuzzing_binary-only_targets.md:135-142]().

- **Engine**: Built via `build_unicorn_support.py`, utilizing Rust and `maturin` for core components [docs/INSTALL.md:35-35]().
- **Harnessing**: Users write a harness (C or Python) using the `uc_afl_fuzz` API to load the binary and feed inputs via the `place_input_callback` pattern [docs/fuzzing_binary-only_targets.md:143-154]().

Title: Unicorn Mode Components and API Flow
```mermaid
graph LR
    subgraph "Build_System"
        [B_PY] -- "build_unicorn_support.py" --> [CARGO]
        [CARGO] -- "cargo / maturin" --> [CORE]
    end
    
    subgraph "Runtime_Entities"
        [CORE] -- "unicornafl (Rust/C)" --> [API]
        [API] -- "uc_afl_fuzz()" --> [CALLBACK]
        [CALLBACK] -- "place_input_callback" --> [TARGET]
    end
    
    subgraph "User_Space"
        [HARNESS] -- "User Harness (C/Python)" --> [API]
        [HARNESS] -- "Loads" --> [BLOB]
        [BLOB] -- "Target Binary Blob" --> [TARGET]
    end
```
Sources: [docs/fuzzing_binary-only_targets.md:146-154](), [docs/INSTALL.md:35-35](), [docs/INSTALL.md:99-100]()

For details, see [Unicorn Mode](#4.3).

## Nyx Mode and Other Binary Modes

### Nyx Mode
Nyx is a full-system emulation environment based on KVM and QEMU. It uses snapshots to achieve high-performance fuzzing of both user-space and kernel-space targets [docs/fuzzing_binary-only_targets.md:125-129]().
- **Requirement**: Only available on Linux x86_64 and requires a specific kernel (5.10) for binary-only fuzzing [docs/fuzzing_binary-only_targets.md:128-131]().
- **Integration**: Enabled via `nyx_mode/` dependencies (e.g., `libnyx`) and utilizes `nyx_packer` for target preparation [docs/INSTALL.md:33-33]().

### Specialized Modes
- **Coresight Mode**: Uses ARM hardware tracing (Coresight) for coverage. Faster than QEMU but restricted to AArch64 hardware and currently supports only one process [docs/fuzzing_binary-only_targets.md:169-173]().
- **afl-untracer**: A lightweight alternative for fuzzing shared libraries without the overhead of full QEMU emulation [docs/fuzzing_binary-only_targets.md:163-167]().
- **Static Rewriting**: AFL++ supports third-party rewriters like **ZAFL**, **RetroWrite**, and **Dyninst** which can be twice as fast as QEMU mode [docs/fuzzing_binary-only_targets.md:52-56]().

For details, see [Nyx Mode and Other Binary Modes](#4.4).

Sources: [docs/fuzzing_binary-only_targets.md:125-133](), [docs/features.md:11-24](), [docs/INSTALL.md:58-60]()

---

# Page: QEMU Mode and QEMU Bridge

# QEMU Mode and QEMU Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/qemu_bridge.yml](.github/workflows/qemu_bridge.yml)
- [custom_mutators/grammar_mutator/GRAMMAR_VERSION](custom_mutators/grammar_mutator/GRAMMAR_VERSION)
- [frida_mode/test/cmplog/cmplog.c](frida_mode/test/cmplog/cmplog.c)
- [qemu_bridge/IMPLEMENTATION_STATUS.md](qemu_bridge/IMPLEMENTATION_STATUS.md)
- [qemu_bridge/QEMU_BRIDGE_VERSION](qemu_bridge/QEMU_BRIDGE_VERSION)
- [qemu_bridge/README.md](qemu_bridge/README.md)
- [qemu_bridge/TODO.md](qemu_bridge/TODO.md)
- [qemu_bridge/build_qemu_bridge_support.sh](qemu_bridge/build_qemu_bridge_support.sh)
- [qemu_bridge/fastexit/Makefile](qemu_bridge/fastexit/Makefile)
- [qemu_bridge/fastexit/README.md](qemu_bridge/fastexit/README.md)
- [qemu_bridge/libaflqemubridge/afl_cmplog.c](qemu_bridge/libaflqemubridge/afl_cmplog.c)
- [qemu_bridge/libaflqemubridge/afl_compcov.c](qemu_bridge/libaflqemubridge/afl_compcov.c)
- [qemu_bridge/libaflqemubridge/afl_coverage.c](qemu_bridge/libaflqemubridge/afl_coverage.c)
- [qemu_bridge/libaflqemubridge/afl_forkserver.c](qemu_bridge/libaflqemubridge/afl_forkserver.c)
- [qemu_bridge/libaflqemubridge/afl_idtable.c](qemu_bridge/libaflqemubridge/afl_idtable.c)
- [qemu_bridge/libaflqemubridge/afl_ijon.c](qemu_bridge/libaflqemubridge/afl_ijon.c)
- [qemu_bridge/libaflqemubridge/afl_persistent.c](qemu_bridge/libaflqemubridge/afl_persistent.c)
- [qemu_bridge/libaflqemubridge/afl_qasan.c](qemu_bridge/libaflqemubridge/afl_qasan.c)
- [qemu_bridge/libaflqemubridge/afl_ranges.c](qemu_bridge/libaflqemubridge/afl_ranges.c)
- [qemu_bridge/libaflqemubridge/imported/config.h](qemu_bridge/libaflqemubridge/imported/config.h)
- [qemu_bridge/libaflqemubridge/imported/types.h](qemu_bridge/libaflqemubridge/imported/types.h)
- [qemu_mode/QEMUAFL_VERSION](qemu_mode/QEMUAFL_VERSION)
- [qemu_mode/README.md](qemu_mode/README.md)
- [qemu_mode/README.persistent.md](qemu_mode/README.persistent.md)
- [qemu_mode/README.wine.md](qemu_mode/README.wine.md)
- [qemu_mode/build_qemu_support.sh](qemu_mode/build_qemu_support.sh)
- [qemu_mode/fastexit/Makefile](qemu_mode/fastexit/Makefile)
- [qemu_mode/fastexit/README.md](qemu_mode/fastexit/README.md)
- [qemu_mode/fastexit/fastexit.c](qemu_mode/fastexit/fastexit.c)
- [qemu_mode/libcompcov/Makefile](qemu_mode/libcompcov/Makefile)
- [qemu_mode/libcompcov/compcovtest.cc](qemu_mode/libcompcov/compcovtest.cc)
- [qemu_mode/libcompcov/libcompcov.so.c](qemu_mode/libcompcov/libcompcov.so.c)
- [qemu_mode/libqasan/Makefile](qemu_mode/libqasan/Makefile)
- [qemu_mode/libqasan/dlmalloc.c](qemu_mode/libqasan/dlmalloc.c)
- [qemu_mode/libqasan/hooks.c](qemu_mode/libqasan/hooks.c)
- [qemu_mode/libqasan/libqasan.c](qemu_mode/libqasan/libqasan.c)
- [qemu_mode/libqasan/libqasan.h](qemu_mode/libqasan/libqasan.h)
- [qemu_mode/libqasan/malloc.c](qemu_mode/libqasan/malloc.c)
- [qemu_mode/libqasan/patch.c](qemu_mode/libqasan/patch.c)
- [qemu_mode/libqasan/string.c](qemu_mode/libqasan/string.c)
- [qemu_mode/libqasan/uninstrument.c](qemu_mode/libqasan/uninstrument.c)
- [qemu_mode/unsigaction/Makefile](qemu_mode/unsigaction/Makefile)
- [test/test-qemu-bridge.sh](test/test-qemu-bridge.sh)
- [unicorn_mode/UNICORNAFL_VERSION](unicorn_mode/UNICORNAFL_VERSION)

</details>



## Purpose and Scope

QEMU Mode enables AFL++ to fuzz closed-source binaries without access to source code by using a modified version of QEMU's user-mode emulator with custom instrumentation. When invoked with the `-Q` flag, `afl-fuzz` executes the target binary through a QEMU-based backend, which performs binary translation and injects coverage tracking hooks at the basic block level. [qemu_mode/README.md:16-21](), [qemu_bridge/README.md:18-21]()

The implementation supports two distinct backends:
1.  **Legacy QEMU Mode (qemuafl)**: A heavily patched fork of QEMU 5.2 providing high-performance binary instrumentation, persistent mode, and comparison logging. [qemu_mode/README.md:18-25](), [qemu_mode/build_qemu_support.sh:9-16]()
2.  **QEMU Bridge (qemu_bridge)**: A modern backend based on **QEMU 10.2** (tracked via `QEMU_BRIDGE_VERSION`) and the `qemu-libafl-bridge` project, offering improved architecture support (e.g., RISC-V) and integration with the modern QEMU plugin system. [qemu_bridge/README.md:23-27](), [qemu_bridge/QEMU_BRIDGE_VERSION:1]()

## Architecture Overview

QEMU Mode operates as an execution layer between `afl-fuzz` and the target binary. It translates guest instructions into host instructions via the Tiny Code Generator (TCG) and inserts instrumentation code during this translation process.

### QEMU Mode System Architecture

```mermaid
graph TB
    subgraph "AFL++ Core"
        FUZZ["afl-fuzz<br/>(main fuzzer)"]
        CONFIG["Mode Selection<br/>-Q flag"]
        BITMAP["__afl_area_ptr<br/>(coverage bitmap)"]
    end
    
    subgraph "QEMU Translation Layer"
        QTRACE["afl-qemu-trace<br/>(Legacy QEMU 5.2)"]
        QBRIDGE["afl-qemu-bridge<br/>(QEMU 10.2 + libafl-bridge)"]
        
        subgraph "QEMU Components"
            TCG["TCG Engine<br/>(Tiny Code Generator)"]
            TRANS["Binary Translation<br/>(guest to host)"]
            CHAIN["Block Chaining<br/>(optimization)"]
        end
        
        subgraph "Instrumentation"
            COV["Coverage Hooks<br/>(basic block edges)"]
            PERSIST["Persistent Mode Handler<br/>(AFL_QEMU_PERSISTENT_ADDR)"]
            SNAPSHOT["Snapshot Support<br/>(AFL_QEMU_SNAPSHOT)"]
        end
    end
    
    subgraph "Support Libraries"
        COMPCOV["libcompcov.so<br/>(comparison coverage)"]
        QASAN["libqasan.so<br/>(AddressSanitizer)"]
        UNSIG["unsigaction.so<br/>(signal handling)"]
        FAST["fastexit.so<br/>(fast exit)"]
    end
    
    subgraph "Target Binary"
        TARGET["Uninstrumented Binary<br/>(any architecture)"]
    end
    
    FUZZ --> CONFIG
    CONFIG --> QTRACE
    CONFIG --> QBRIDGE
    QTRACE --> TCG
    QBRIDGE --> TCG
    TCG --> TRANS
    TRANS --> CHAIN
    TRANS --> COV
    COV --> TARGET
    QTRACE --> PERSIST
    QBRIDGE --> PERSIST
    QTRACE --> SNAPSHOT
    QBRIDGE --> SNAPSHOT
    
    QTRACE -.->|"LD_PRELOAD"| COMPCOV
    QBRIDGE -.->|"LD_PRELOAD"| COMPCOV
    QTRACE -.->|"LD_PRELOAD"| QASAN
    QBRIDGE -.->|"LD_PRELOAD"| QASAN
    QTRACE -.->|"LD_PRELOAD"| UNSIG
    QBRIDGE -.->|"LD_PRELOAD"| UNSIG
    QTRACE -.->|"LD_PRELOAD"| FAST
    QBRIDGE -.->|"LD_PRELOAD"| FAST
    
    COV -->|"writes to"| BITMAP
    BITMAP -->|"feedback to"| FUZZ
    
    TARGET -->|"memory operations"| QASAN
```

**Sources:** [qemu_mode/README.md:16-42](), [qemu_mode/build_qemu_support.sh:1-30](), [qemu_bridge/README.md:18-40]()

### Backend Selection: qemu_mode vs. qemu_bridge

AFL++ allows selection between the two backends via environment variables and presence of binaries. [qemu_bridge/README.md:95-110]()

| Backend | Binary Name | QEMU Base | Best For |
| :--- | :--- | :--- | :--- |
| **Legacy (qemuafl)** | `afl-qemu-trace` | 5.2 | Performance on standard targets (x86, ARM). [qemu_mode/README.md:7-9]() |
| **Bridge** | `afl-qemu-bridge` | 10.2 | RISC-V, modern instruction sets, QEMU plugins. [qemu_bridge/README.md:10-13]() |

**Selection Logic:**
1.  If `afl-qemu-trace` is present, it is the default. [qemu_mode/README.md:35-37]()
2.  If absent, it falls back to `afl-qemu-bridge`. [qemu_bridge/README.md:101-102]()
3.  `AFL_QEMU_MODE=bridge` forces the bridge. [qemu_bridge/README.md:106-107]()
4.  `AFL_QEMU_MODE=trace` (or `qemuafl`) forces the legacy backend. [qemu_bridge/README.md:107-108]()

**Sources:** [qemu_mode/README.md:5-13](), [qemu_bridge/README.md:5-13](), [qemu_bridge/README.md:95-116]()

## Build System

### Legacy Mode Build (`build_qemu_support.sh`)
The legacy script clones the `qemuafl` submodule (version tracked in `QEMUAFL_VERSION`), applies configurations, and builds the emulator. [qemu_mode/build_qemu_support.sh:32-110](), [qemu_mode/QEMUAFL_VERSION:1]() It disables most QEMU features (audio, gui, etc.) to minimize the binary size and maximize fuzzing throughput. [qemu_mode/build_qemu_support.sh:140-205]()

### Bridge Mode Build (`build_qemu_bridge_support.sh`)
The bridge build targets the `qemu-libafl-bridge` submodule, pinned by `QEMU_BRIDGE_VERSION`. [qemu_bridge/QEMU_BRIDGE_VERSION:1](), [qemu_bridge/README.md:78-79]() It compiles the bridge logic with `CONFIG_AFL` enabled via the `--afl` switch. [qemu_bridge/README.md:25-27]()

**Sources:** [qemu_mode/build_qemu_support.sh:1-210](), [qemu_bridge/build_qemu_bridge_support.sh:1-50](), [qemu_bridge/README.md:41-83]()

## Coverage and Instrumentation

### Collision-Free Edge Coverage
Both modes prioritize **collision-free** edge coverage. Instead of the classic `prev_loc XOR cur_loc` hash, the bridge assigns unique IDs to each discovered `(src_block, dst_block)` edge at translation time. [qemu_bridge/README.md:137-141]() These IDs are managed via an ID table implementation (`afl_idtable.c`) to maintain stability across forked children. [qemu_bridge/libaflqemubridge/afl_idtable.c:1-10]()

**Map Sizing:**
The default map size is 64 KB (`65536` bytes). [qemu_bridge/README.md:154]() For large targets, this can be increased via `AFL_QEMU_MAP_SIZE` (up to 2^29 bytes). [qemu_bridge/README.md:159-163](), [qemu_mode/README.md:79-81]()

### libcompcov (Comparison Coverage)
`libcompcov.so` intercepts `strcmp`, `memcmp`, and similar routines to provide fine-grained feedback on multi-byte comparisons. [qemu_mode/libcompcov/libcompcov.so.c:16-18]() It uses `dlsym(RTLD_NEXT, ...)` to find the original libc symbols. [qemu_mode/libcompcov/libcompcov.so.c:106-110]()

| Level | `AFL_COMPCOV_LEVEL` | Scope |
| :--- | :--- | :--- |
| **1** | 1 | Comparisons with immediate/RO values. [qemu_mode/README.md:151]() |
| **2** | 2 | All comparison instructions + memory functions. [qemu_mode/README.md:152-154]() |
| **3** | 3 | Level 2 + floating-point comparisons (x86). [qemu_mode/README.md:155-156]() |

**Sources:** [qemu_mode/libcompcov/libcompcov.so.c:1-236](), [qemu_mode/README.md:142-159]()

### libqasan (QEMU AddressSanitizer)
`libqasan.so` provides memory sanitization for black-box binaries by wrapping allocation and string functions. [qemu_mode/libqasan/hooks.c:43-52]() It uses a shadow memory implementation and a custom `dlmalloc` to detect use-after-free and out-of-bounds accesses. [qemu_mode/libqasan/dlmalloc.c:1-15]()

```mermaid
graph LR
    subgraph "libqasan.so Hooks"
        MALLOC["malloc wrapper<br/>hooks.c:98"]
        FREE["free wrapper<br/>hooks.c:197"]
        MEMCPY["memcpy wrapper<br/>hooks.c:236"]
        READ["read syscall wrapper<br/>hooks.c:67"]
    end
    
    subgraph "libqasan Core Logic"
        Q_LOAD["QASAN_LOAD macro"]
        Q_STORE["QASAN_STORE macro"]
        DLMALLOC["dlmalloc.c implementation"]
    end
    
    MALLOC --> DLMALLOC
    FREE --> Q_STORE
    MEMCPY --> Q_LOAD
    MEMCPY --> Q_STORE
    READ --> Q_STORE
```

**Sources:** [qemu_mode/libqasan/hooks.c:43-246](), [qemu_mode/libqasan/libqasan.c:1-50](), [qemu_mode/libqasan/dlmalloc.c:6-20]()

## Persistent Mode

Persistent mode avoids the `fork()` overhead by looping the target execution between two specific addresses. [qemu_mode/README.persistent.md:5-7]()

### Configuration Parameters
- **`AFL_QEMU_PERSISTENT_ADDR`**: The start address of the loop. [qemu_mode/README.persistent.md:16-17]()
- **`AFL_QEMU_PERSISTENT_RET`**: The end address (optional, defaults to function return). [qemu_mode/README.persistent.md:42-45]()
- **`AFL_QEMU_PERSISTENT_GPR=1`**: Restores general-purpose registers at each iteration. [qemu_mode/README.persistent.md:82]()
- **`AFL_QEMU_PERSISTENT_HOOK`**: Path to a `.so` providing `afl_persistent_hook` for in-memory fuzzing. [qemu_mode/README.persistent.md:138-140]()

### Implementation in Bridge
The Bridge backend implements persistent mode logic in `afl_persistent.c`, handling the loop counter and register restoration. [qemu_bridge/libaflqemubridge/afl_persistent.c:1-20]()

### In-Memory Hook Interface
The hook allows users to manually inject the fuzzer input into the guest's memory space via the `afl_persistent_hook` function. [qemu_mode/README.persistent.md:128-131]()

```c
// Defined in qemuafl/api.h or libaflqemubridge
void afl_persistent_hook(struct ARCH_regs *regs, uint64_t guest_base, 
                         uint8_t *input_buf, uint32_t input_buf_len);
```
[qemu_mode/README.persistent.md:145-149]()

**Sources:** [qemu_mode/README.persistent.md:1-166](), [qemu_bridge/libaflqemubridge/afl_persistent.c:1-30]()

## Performance Characteristics

| Feature | Legacy Mode (`qemuafl`) | Bridge Mode (`qemu_bridge`) |
| :--- | :--- | :--- |
| **Base Overhead** | 2-5x [qemu_mode/README.md:23]() | 2-5x [qemu_bridge/README.md:37]() |
| **Persistent Mode** | Factor 2x-5x faster [qemu_mode/README.persistent.md:6-7]() | Dramatically faster than fork [qemu_bridge/README.md:38-39]() |
| **CmpLog** | x86, x86_64, arm, aarch64 [qemu_mode/README.md:165]() | Modern TCG-based [qemu_bridge/libaflqemubridge/afl_cmplog.c]() |
| **Snapshotting** | `AFL_QEMU_SNAPSHOT` [qemu_mode/README.md:118-120]() | Supported via LibAFL lineage [qemu_bridge/README.md:23-27]() |

**Sources:** [qemu_mode/README.md:23-26](), [qemu_bridge/README.md:37-40](), [qemu_mode/README.persistent.md:5-7]()

---

# Page: FRIDA Mode

# FRIDA Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frida_mode/GNUmakefile](frida_mode/GNUmakefile)
- [frida_mode/README.md](frida_mode/README.md)
- [frida_mode/frida.map](frida_mode/frida.map)
- [frida_mode/hook/frida_hook.c](frida_mode/hook/frida_hook.c)
- [frida_mode/hook/qemu_hook.c](frida_mode/hook/qemu_hook.c)
- [frida_mode/include/entry.h](frida_mode/include/entry.h)
- [frida_mode/include/frida_cmplog.h](frida_mode/include/frida_cmplog.h)
- [frida_mode/include/instrument.h](frida_mode/include/instrument.h)
- [frida_mode/include/js.h](frida_mode/include/js.h)
- [frida_mode/include/persistent.h](frida_mode/include/persistent.h)
- [frida_mode/include/prefetch.h](frida_mode/include/prefetch.h)
- [frida_mode/include/ranges.h](frida_mode/include/ranges.h)
- [frida_mode/include/seccomp.h](frida_mode/include/seccomp.h)
- [frida_mode/include/shm.h](frida_mode/include/shm.h)
- [frida_mode/include/stalker.h](frida_mode/include/stalker.h)
- [frida_mode/include/stats.h](frida_mode/include/stats.h)
- [frida_mode/src/asan/asan.c](frida_mode/src/asan/asan.c)
- [frida_mode/src/cmplog/cmplog.c](frida_mode/src/cmplog/cmplog.c)
- [frida_mode/src/cmplog/cmplog_arm64.c](frida_mode/src/cmplog/cmplog_arm64.c)
- [frida_mode/src/cmplog/cmplog_x64.c](frida_mode/src/cmplog/cmplog_x64.c)
- [frida_mode/src/cmplog/cmplog_x86.c](frida_mode/src/cmplog/cmplog_x86.c)
- [frida_mode/src/entry.c](frida_mode/src/entry.c)
- [frida_mode/src/instrument/instrument.c](frida_mode/src/instrument/instrument.c)
- [frida_mode/src/instrument/instrument_arm32.c](frida_mode/src/instrument/instrument_arm32.c)
- [frida_mode/src/instrument/instrument_arm64.c](frida_mode/src/instrument/instrument_arm64.c)
- [frida_mode/src/instrument/instrument_coverage.c](frida_mode/src/instrument/instrument_coverage.c)
- [frida_mode/src/instrument/instrument_debug.c](frida_mode/src/instrument/instrument_debug.c)
- [frida_mode/src/instrument/instrument_x64.c](frida_mode/src/instrument/instrument_x64.c)
- [frida_mode/src/instrument/instrument_x86.c](frida_mode/src/instrument/instrument_x86.c)
- [frida_mode/src/js/api.js](frida_mode/src/js/api.js)
- [frida_mode/src/js/js.c](frida_mode/src/js/js.c)
- [frida_mode/src/js/js_api.c](frida_mode/src/js/js_api.c)
- [frida_mode/src/lib/lib.c](frida_mode/src/lib/lib.c)
- [frida_mode/src/lib/lib_apple.c](frida_mode/src/lib/lib_apple.c)
- [frida_mode/src/main.c](frida_mode/src/main.c)
- [frida_mode/src/persistent/persistent.c](frida_mode/src/persistent/persistent.c)
- [frida_mode/src/persistent/persistent_arm32.c](frida_mode/src/persistent/persistent_arm32.c)
- [frida_mode/src/persistent/persistent_arm64.c](frida_mode/src/persistent/persistent_arm64.c)
- [frida_mode/src/persistent/persistent_x64.c](frida_mode/src/persistent/persistent_x64.c)
- [frida_mode/src/persistent/persistent_x86.c](frida_mode/src/persistent/persistent_x86.c)
- [frida_mode/src/prefetch.c](frida_mode/src/prefetch.c)
- [frida_mode/src/ranges.c](frida_mode/src/ranges.c)
- [frida_mode/src/seccomp/seccomp.c](frida_mode/src/seccomp/seccomp.c)
- [frida_mode/src/seccomp/seccomp_atomic.c](frida_mode/src/seccomp/seccomp_atomic.c)
- [frida_mode/src/seccomp/seccomp_callback.c](frida_mode/src/seccomp/seccomp_callback.c)
- [frida_mode/src/seccomp/seccomp_child.c](frida_mode/src/seccomp/seccomp_child.c)
- [frida_mode/src/seccomp/seccomp_event.c](frida_mode/src/seccomp/seccomp_event.c)
- [frida_mode/src/seccomp/seccomp_filter.c](frida_mode/src/seccomp/seccomp_filter.c)
- [frida_mode/src/seccomp/seccomp_print.c](frida_mode/src/seccomp/seccomp_print.c)
- [frida_mode/src/seccomp/seccomp_socket.c](frida_mode/src/seccomp/seccomp_socket.c)
- [frida_mode/src/seccomp/seccomp_syscall.c](frida_mode/src/seccomp/seccomp_syscall.c)
- [frida_mode/src/shm.c](frida_mode/src/shm.c)
- [frida_mode/src/stalker.c](frida_mode/src/stalker.c)
- [frida_mode/src/stats/stats.c](frida_mode/src/stats/stats.c)
- [frida_mode/src/stats/stats_arm64.c](frida_mode/src/stats/stats_arm64.c)
- [frida_mode/src/stats/stats_x86_64.c](frida_mode/src/stats/stats_x86_64.c)
- [frida_mode/test/cmplog/GNUmakefile](frida_mode/test/cmplog/GNUmakefile)
- [frida_mode/test/cmplog/Makefile](frida_mode/test/cmplog/Makefile)
- [frida_mode/test/js/GNUmakefile](frida_mode/test/js/GNUmakefile)
- [frida_mode/test/js/entry.js](frida_mode/test/js/entry.js)
- [frida_mode/test/js/fuzz.js](frida_mode/test/js/fuzz.js)
- [frida_mode/test/js/main.js](frida_mode/test/js/main.js)
- [frida_mode/test/persistent_ret/GNUmakefile](frida_mode/test/persistent_ret/GNUmakefile)
- [frida_mode/test/unstable/GNUmakefile](frida_mode/test/unstable/GNUmakefile)
- [frida_mode/ts/lib/afl.ts](frida_mode/ts/lib/afl.ts)

</details>



## Purpose and Scope

FRIDA mode provides an alternative binary-only fuzzer for AFL++, serving a similar role to QEMU mode but with cross-platform support for Linux, macOS, and Android on x86, x64, and AArch64 architectures [frida_mode/README.md:1-12](). It leverages the [frida-gum](https://github.com/frida/frida-gum) devkit and its **Stalker** engine to perform dynamic binary instrumentation (DBI) [frida_mode/README.md:113-122]().

The primary goal is to provide a seamless user experience for binary-only targets, often mimicking QEMU mode's environment variables (e.g., replacing `QEMU` with `FRIDA`) while adding unique capabilities like JavaScript/TypeScript scripting for fine-grained instrumentation control [frida_mode/README.md:68-77]().

## Architecture and Implementation

FRIDA mode is implemented as a shared library (`afl-frida-trace.so`) that is injected into the target process using `LD_PRELOAD` (Linux/Android) or `DYLD_INSERT_LIBRARIES` (macOS) [frida_mode/README.md:113-116]().

### Instrumentation Flow

The core of the instrumentation logic resides in `instrument.c`. It uses a `GumStalkerTransformer` to process basic blocks as they are executed [frida_mode/src/instrument/instrument.c:38-40]().

**Frida Stalker Instrumentation Pipeline**
```mermaid
graph TD
    subgraph "Initialization"
        A["main.c: afl_frida_start"] --> B["instrument.c: instrument_init"]
        B --> C["stalker.c: stalker_init"]
    end

    subgraph "Instrumentation Loop (Stalker)"
        D["Stalker Engine"] --> E["instrument_basic_block"]
        E --> F{"Is Address Excluded?"}
        F -- "No" --> G["Architecture-specific Optimization"]
        G --> H["instrument_coverage_optimize"]
        F -- "Yes" --> I["Execute Original Block"]
        H --> J["Generate ASM Hook"]
    end

    subgraph "Coverage Feedback"
        J --> K["Update __afl_area_ptr"]
        K --> L["afl-fuzz feedback loop"]
    end

    Sources["Sources: frida_mode/src/instrument/instrument.c:157-247, frida_mode/src/main.c:250-255"]
```

**Key Functions:**
- `instrument_basic_block`: The main iterator callback that inspects instructions and decides where to insert hooks [frida_mode/src/instrument/instrument.c:157-160]().
- `instrument_get_offset_hash`: Computes the AFL++ map index for a given instruction pointer using a 64-bit hash [frida_mode/src/instrument/instrument.c:75-82]().
- `on_basic_block`: The fallback C-based callout used when assembly optimizations are disabled [frida_mode/src/instrument/instrument.c:106-155]().

### Architecture-Specific Optimizations

To minimize the overhead of pushing/popping full register contexts, FRIDA mode uses hand-written assembly snippets for coverage logging on supported architectures [frida_mode/README.md:133-138]().

| Architecture | Implementation File | Strategy |
| :--- | :--- | :--- |
| **x86_64** | `instrument_x64.c` | Uses `lahf`/`sahf` and optimized `mov` templates [frida_mode/src/instrument/instrument_x64.c:191-218](). |
| **AArch64** | `instrument_arm64.c` | Uses `stp`/`ldp` for minimal register saving and `adrp` for PC-relative addressing [frida_mode/src/instrument/instrument_arm64.c:134-164](). |
| **ARM32** | `instrument_arm32.c` | Uses a template-based approach for 32-bit ARM [frida_mode/src/instrument/instrument_arm32.c:103-127](). |

### Code Entity Mapping: Instrumentation Templates

The following diagram maps the logical instrumentation steps to the specific assembly templates used in the code for x64 and ARM64.

**Architecture-Specific ASM Mapping**
```mermaid
graph LR
    subgraph "x64 Template (instrument_x64.c)"
        X1["afl_log_code_asm_t"] -- "Saves Flags" --> X2["lahf"]
        X1 -- "XORs PC" --> X3["xor_eax_curr_loc"]
        X1 -- "Updates Map" --> X4["add_bl_1"]
        X1 -- "Restores Flags" --> X5["sahf"]
    end

    subgraph "ARM64 Template (instrument_arm64.c)"
        A1["afl_log_code_asm_t"] -- "Saves Regs" --> A2["stp_x0_x1"]
        A1 -- "Loads Prev" --> A3["adrp_x0_prev_loc1"]
        A1 -- "Updates Map" --> A4["strb_w1_ptr_x0"]
        A1 -- "Restores Regs" --> A5["ldp_x0_x1"]
    end

    Sources["Sources: frida_mode/src/instrument/instrument_x64.c:77-129, frida_mode/src/instrument/instrument_arm64.c:28-77"]
```

## Persistent Mode

Persistent mode avoids the overhead of `fork()` by looping within the target process. It is implemented per-architecture to handle the necessary register state resets and loop control.

### Execution Flow in Persistent Mode
**Persistent Mode State Machine**
```mermaid
sequenceDiagram
    participant Target as Target Process
    participant Stalker as Frida Stalker
    participant Persist as persistent.c

    Target->>Stalker: Reach AFL_FRIDA_PERSISTENT_ADDR
    Stalker->>Persist: persistent_prologue()
    Note over Persist: Save Register State
    loop AFL_FRIDA_PERSISTENT_CNT times
        Persist->>Target: Execute Target Logic
        Target->>Stalker: Reach AFL_FRIDA_PERSISTENT_RET
        Stalker->>Persist: persistent_epilogue()
        Note over Persist: Restore State & Signal AFL++
    end
    Persist->>Target: Continue or Exit

    Sources["Sources: frida_mode/src/instrument/instrument.c:172-173, frida_mode/src/persistent/persistent.c"]
```

**Implementation Details:**
- **Prologues/Epilogues**: Functions like `persistent_prologue` and `persistent_epilogue` manage the transition into and out of the fuzzing loop [frida_mode/src/instrument/instrument.c:172-173]().
- **Architecture Support**: Currently supported on x86, x64, and AArch64 [frida_mode/README.md:21]().

## CmpLog Support

CmpLog (Comparison Logging) allows AFL++ to bypass complex magic value checks by logging the operands of comparison instructions [frida_mode/README.md:87-88]().

- **Hooking**: FRIDA mode hooks comparison instructions (e.g., `cmp`, `test`, `sub`) and routine calls (e.g., `strcmp`, `memcmp`) [frida_mode/src/cmplog/cmplog.c]().
- **Data Flow**: Logged values are written to a shared memory region accessible by `afl-fuzz`.
- **Architecture-specifics**: Optimized ASM handlers exist for x64 and ARM64 to log comparison operands efficiently [frida_mode/src/cmplog/cmplog_x64.c](), [frida_mode/src/cmplog/cmplog_arm64.c]().

## Scripting and Bindings

One of the most powerful features of FRIDA mode is the ability to configure and extend the fuzzer using JavaScript or TypeScript [frida_mode/README.md:91-94]().

### JavaScript API
The `js_api.c` file exports numerous functions to the Frida environment, allowing scripts to:
- Set entry points: `js_api_set_entrypoint` [frida_mode/src/js/js_api.c:30-41]().
- Configure persistent mode: `js_api_set_persistent_address`, `js_api_set_persistent_count` [frida_mode/src/js/js_api.c:43-76]().
- Define instrumentation ranges: `js_api_add_include_range`, `js_api_add_exclude_range` [frida_mode/src/js/js_api.c:90-104]().
- Enable/Disable optimizations: `js_api_set_instrument_no_optimize` [frida_mode/src/js/js_api.c:166-171]().

### Code Entity Mapping: JS API to Internal State

This diagram shows how the exported JavaScript API functions modify the internal configuration variables of FRIDA mode.

**JavaScript API Interaction**
```mermaid
graph LR
    subgraph "JavaScript API (js_api.c)"
        J1["js_api_set_entrypoint"] -- "Sets" --> S1["entry_point"]
        J2["js_api_set_persistent_address"] -- "Sets" --> S2["persistent_start"]
        J3["js_api_add_include_range"] -- "Calls" --> S3["ranges_add_include"]
        J4["js_api_set_instrument_no_optimize"] -- "Disables" --> S4["instrument_optimize"]
    end

    subgraph "Internal State"
        S1
        S2
        S3
        S4
    end

    Sources["Sources: frida_mode/src/js/js_api.c:30-171"]
```

### TypeScript Bindings
The project provides TypeScript definitions in `frida_mode/ts/lib/afl.ts` to enable type-safe script development, facilitating complex hooks and state management within the target [frida_mode/ts/lib/afl.ts:1-20]().

## Build System

The `GNUmakefile` orchestrates the build process, including fetching the Frida devkit if not present [frida_mode/GNUmakefile:193-195]().

**Key Build Targets:**
- `make all`: Builds the main `afl-frida-trace.so` and helper hooks like `frida_hook.so` [frida_mode/GNUmakefile:230]().
- `make 32`: Cross-compiles for 32-bit x86 by setting `ARCH="x86"` and `-m32` flags [frida_mode/GNUmakefile:232-233]().
- `make arm64`: Cross-compiles for AArch64 using `aarch64-linux-gnu-gcc` [frida_mode/GNUmakefile:238-239]().

The build system detects the host OS (Linux, macOS, Android) and architecture to download the correct `frida-gumjs-devkit` version [frida_mode/GNUmakefile:158-195]().

Sources: `frida_mode/GNUmakefile`.

## Seccomp Filtering

FRIDA mode includes a seccomp-based filtering mechanism to intercept and manage system calls made by the target [frida_mode/src/seccomp/seccomp.c]().

- **Configuration**: Enabled via `AFL_FRIDA_SECCOMP_FILE` or the `js_api_set_seccomp_file` function [frida_mode/src/js/js_api.c:208-213]().
- **Implementation**: Uses `seccomp_filter.c` to define allowed/denied syscalls and `seccomp_callback.c` to handle violations or logging via the Stalker engine [frida_mode/src/seccomp/seccomp_filter.c](), [frida_mode/src/seccomp/seccomp_callback.c]().

## Coverage Tracking Details

FRIDA mode tracks coverage via a shared memory bitmap (`__afl_area_ptr`).

- **Map Size**: Defaults to 64KB (`FRIDA_DEFAULT_MAP_SIZE`) but is configurable [frida_mode/src/instrument/instrument.c:23-24]().
- **Edge Calculation**: Computed as `current_pc ^ previous_pc` where `current_pc` is a hash of the current instruction pointer [frida_mode/src/instrument/instrument.c:123-125]().
- **Unstable Coverage**: Optional support for logging unstable edges to a file for analysis [frida_mode/src/instrument/instrument_coverage.c:61-63]().
- **Module Enumeration**: Automatically identifies executable memory ranges and modules to determine instrumentation boundaries [frida_mode/src/instrument/instrument_coverage.c:157-209]().

Sources: `frida_mode/src/instrument/instrument.c`, `frida_mode/src/instrument/instrument_coverage.c`.

## Summary of Environment Variables

| Variable | Description |
| :--- | :--- |
| `AFL_FRIDA_PERSISTENT_ADDR` | Address to start the persistent loop [frida_mode/README.md:81](). |
| `AFL_FRIDA_PERSISTENT_RET` | Address to return to at the end of the loop [frida_mode/README.md:84](). |
| `AFL_FRIDA_INST_RANGES` | Comma-separated list of address ranges to instrument [frida_mode/README.md:80](). |
| `AFL_FRIDA_EXCLUDE_RANGES` | Address ranges to ignore for instrumentation [frida_mode/README.md:79](). |
| `AFL_FRIDA_JS_SCRIPT` | Path to a JavaScript file for custom hooks [frida_mode/README.md:91-93](). |

Sources: `frida_mode/README.md:78-86`, `frida_mode/src/js/js_api.c`.

---

# Page: Unicorn Mode

# Unicorn Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_mutators/grammar_mutator/GRAMMAR_VERSION](custom_mutators/grammar_mutator/GRAMMAR_VERSION)
- [qemu_mode/QEMUAFL_VERSION](qemu_mode/QEMUAFL_VERSION)
- [unicorn_mode/README.md](unicorn_mode/README.md)
- [unicorn_mode/UNICORNAFL_VERSION](unicorn_mode/UNICORNAFL_VERSION)
- [unicorn_mode/build_unicorn_support.py](unicorn_mode/build_unicorn_support.py)
- [unicorn_mode/helper_scripts/unicorn_dumper_gdb.py](unicorn_mode/helper_scripts/unicorn_dumper_gdb.py)
- [unicorn_mode/helper_scripts/unicorn_dumper_ida.py](unicorn_mode/helper_scripts/unicorn_dumper_ida.py)
- [unicorn_mode/helper_scripts/unicorn_dumper_lldb.py](unicorn_mode/helper_scripts/unicorn_dumper_lldb.py)
- [unicorn_mode/helper_scripts/unicorn_dumper_pwndbg.py](unicorn_mode/helper_scripts/unicorn_dumper_pwndbg.py)
- [unicorn_mode/helper_scripts/unicorn_loader.py](unicorn_mode/helper_scripts/unicorn_loader.py)
- [unicorn_mode/samples/c/COMPILE.md](unicorn_mode/samples/c/COMPILE.md)
- [unicorn_mode/samples/c/Makefile](unicorn_mode/samples/c/Makefile)
- [unicorn_mode/samples/c/harness.c](unicorn_mode/samples/c/harness.c)
- [unicorn_mode/samples/c/persistent_target.c](unicorn_mode/samples/c/persistent_target.c)
- [unicorn_mode/samples/c/persistent_target_x86_64](unicorn_mode/samples/c/persistent_target_x86_64)
- [unicorn_mode/samples/compcov_x64/compcov_test_harness.py](unicorn_mode/samples/compcov_x64/compcov_test_harness.py)
- [unicorn_mode/samples/persistent/COMPILE.md](unicorn_mode/samples/persistent/COMPILE.md)
- [unicorn_mode/samples/persistent/Makefile](unicorn_mode/samples/persistent/Makefile)
- [unicorn_mode/samples/persistent/harness.c](unicorn_mode/samples/persistent/harness.c)
- [unicorn_mode/samples/persistent/persistent_target](unicorn_mode/samples/persistent/persistent_target)
- [unicorn_mode/samples/python_simple/simple_test_harness.py](unicorn_mode/samples/python_simple/simple_test_harness.py)
- [unicorn_mode/samples/python_simple/simple_test_harness_alt.py](unicorn_mode/samples/python_simple/simple_test_harness_alt.py)
- [unicorn_mode/samples/speedtest/.gitignore](unicorn_mode/samples/speedtest/.gitignore)
- [unicorn_mode/samples/speedtest/Makefile](unicorn_mode/samples/speedtest/Makefile)
- [unicorn_mode/samples/speedtest/README.md](unicorn_mode/samples/speedtest/README.md)
- [unicorn_mode/samples/speedtest/c/Makefile](unicorn_mode/samples/speedtest/c/Makefile)
- [unicorn_mode/samples/speedtest/c/harness.c](unicorn_mode/samples/speedtest/c/harness.c)
- [unicorn_mode/samples/speedtest/get_offsets.py](unicorn_mode/samples/speedtest/get_offsets.py)
- [unicorn_mode/samples/speedtest/python/Makefile](unicorn_mode/samples/speedtest/python/Makefile)
- [unicorn_mode/samples/speedtest/python/harness.py](unicorn_mode/samples/speedtest/python/harness.py)
- [unicorn_mode/samples/speedtest/rust/.gitignore](unicorn_mode/samples/speedtest/rust/.gitignore)
- [unicorn_mode/samples/speedtest/rust/Cargo.toml](unicorn_mode/samples/speedtest/rust/Cargo.toml)
- [unicorn_mode/samples/speedtest/rust/Makefile](unicorn_mode/samples/speedtest/rust/Makefile)
- [unicorn_mode/samples/speedtest/rust/src/main.rs](unicorn_mode/samples/speedtest/rust/src/main.rs)
- [utils/README.md](utils/README.md)
- [utils/afl_network_proxy/README.md](utils/afl_network_proxy/README.md)
- [utils/afl_untracer/README.md](utils/afl_untracer/README.md)
- [utils/afl_untracer/ida_get_patchpoints.py](utils/afl_untracer/ida_get_patchpoints.py)
- [utils/aflpp_driver/README.md](utils/aflpp_driver/README.md)
- [utils/autodict_ql/readme.md](utils/autodict_ql/readme.md)
- [utils/mutation_chain/mutation_chain.py](utils/mutation_chain/mutation_chain.py)
- [utils/qbdi_mode/README.md](utils/qbdi_mode/README.md)

</details>



Unicorn mode enables fuzzing of binary-only targets through full CPU emulation using the Unicorn Engine. This mode is designed for targets that cannot be fuzzed with QEMU mode (non-Linux binaries, embedded firmware) or require emulation of architectures different from the host system. It leverages the `unicornafl` library to provide a bridge between the Unicorn Engine's emulation and AFL++'s coverage-guided fuzzing logic.

## Purpose and Use Cases

Unicorn mode is the most flexible binary-only fuzzing mode in AFL++ but also carries a performance penalty compared to native execution. It should be used when:

- **Non-Linux binaries**: Fuzzing Windows PE files, macOS binaries, or other non-Linux executables [unicorn_mode/README.md:13-20]().
- **Cross-architecture fuzzing**: Emulating ARM binaries on x86_64 hosts, MIPS on ARM, etc [unicorn_mode/README.md:110-112]().
- **Partial binary fuzzing**: Instrumenting specific functions or code regions that have been extracted from a larger binary [unicorn_mode/README.md:58-71]().
- **Custom environments**: Fuzzing code that requires specialized memory layouts or runtime environments, such as embedded firmware [unicorn_mode/README.md:58-71]().

Sources: [unicorn_mode/README.md:13-20](), [unicorn_mode/README.md:58-71](), [unicorn_mode/README.md:110-112]()

## Architecture Overview

The following diagram illustrates how the Unicorn mode components bridge the gap between the AFL++ core and the emulated target binary.

### System Components and Code Entities

```mermaid
graph TB
    subgraph "Unicorn Mode Components"
        HARNESS["Harness<br/>(Python/C/Rust)"]
        UNICORNAFL_LIB["unicornafl Library<br/>(Rust Core)"]
        UNICORN_ENG["Unicorn Engine<br/>CPU Emulator"]
        BINARY["Target Binary<br/>(e.g., persistent_target_x86_64)"]
    end
    
    subgraph "AFL++ Core"
        FUZZ["afl-fuzz<br/>-U flag"]
        SHM["Shared Memory Map<br/>trace_bits"]
    end
    
    subgraph "Execution Flow"
        SETUP["1. Setup<br/>uc_mem_map()<br/>uc_reg_write()"]
        LOOP["2. Fuzzing Loop<br/>uc_afl_fuzz() / afl_fuzz_custom()"]
        EXEC["3. Execute<br/>uc_emu_start()"]
        COV["4. Coverage Hooks<br/>Block/Code Hooks"]
    end
    
    HARNESS --> SETUP
    SETUP --> UNICORNAFL_LIB
    UNICORNAFL_LIB --> UNICORN_ENG
    UNICORN_ENG --> BINARY
    SETUP --> LOOP
    LOOP --> EXEC
    EXEC --> COV
    COV --> SHM
    SHM --> FUZZ
    FUZZ --> LOOP
```

**Unicorn Mode Execution Architecture**

Unicorn mode operates through a custom harness (written in Python, C, or Rust) that:

1.  **Initializes the emulator**: Sets up memory regions via `uc_mem_map` [unicorn_mode/samples/c/harness.c:140-148](), registers via `uc_reg_write` [unicorn_mode/samples/c/harness.c:202](), and loads the target binary into the emulated address space [unicorn_mode/samples/c/harness.c:187-194]().
2.  **Registers with AFL++**: Calls `uc_afl_fuzz()` (C) [unicorn_mode/samples/persistent/harness.c:237]() or `afl_fuzz_custom()` (Rust) [unicorn_mode/samples/speedtest/rust/src/main.rs:124]() to start the forkserver and establish shared memory for coverage tracking.
3.  **Executes the target**: Uses the internal emulation loop to run the target code with fuzzer-provided input.
4.  **Tracks coverage**: Block execution hooks automatically update the AFL++ coverage bitmap based on the emulated CPU instructions.

Sources: [unicorn_mode/samples/c/harness.c:140-202](), [unicorn_mode/samples/persistent/harness.c:237](), [unicorn_mode/samples/speedtest/rust/src/main.rs:124]()

## Build Process

The build process is orchestrated by `build_unicorn_support.py`, which compiles the Rust-based `unicornafl` core and generates bindings for C/C++ and Python.

### Prerequisites

-   **Rust toolchain**: Minimum version 1.87.0 is required [unicorn_mode/build_unicorn_support.py:13-14]().
-   **Cargo**: For building the Rust components [unicorn_mode/build_unicorn_support.py:76-79]().
-   **Maturin**: For building Python bindings [unicorn_mode/build_unicorn_support.py:129-134]().
-   **Python 3**: With `setuptools` [unicorn_mode/build_unicorn_support.py:120-127]().

### Building Unicorn Mode

```mermaid
graph LR
    START["build_unicorn_support.py"]
    CHECK_RUSTC["detect_rustc_version()"]
    SUBMODULE_UPDATE["git submodule update --init --recursive<br/>(unicornafl)"]
    BUILD_PYTHON_BINDINGS["maturin develop --release<br/>(Python Bindings)"]
    TEST_PYTHON_HARNESS["afl-showmap -U ...<br/>(simple_test_harness.py)"]
    BUILD_C_BINDINGS["cargo build --release --features bindings<br/>(libunicornafl.a, libunicornafl.so)"]
    COPY_ARTIFACTS["Copy lib/ and include/"]
    
    START --> CHECK_RUSTC
    CHECK_RUSTC --> SUBMODULE_UPDATE
    SUBMODULE_UPDATE --> BUILD_PYTHON_BINDINGS
    BUILD_PYTHON_BINDINGS --> TEST_PYTHON_HARNESS
    TEST_PYTHON_HARNESS --> BUILD_C_BINDINGS
    BUILD_C_BINDINGS --> COPY_ARTIFACTS
```

**Unicorn Mode Build Pipeline**

To build:
```bash
cd unicorn_mode
./build_unicorn_support.py
```

The script `build_unicorn_support.py` performs these actions:
1.  **Rust Version Check**: Ensures the installed `rustc` meets the minimum version requirement [unicorn_mode/build_unicorn_support.py:50-55]().
2.  **Unicornafl Checkout**: Detects the `UNICORNAFL_VERSION` from `unicorn_mode/UNICORNAFL_VERSION` [unicorn_mode/build_unicorn_support.py:86-89]() and checks out the specified version of the `unicornafl` submodule [unicorn_mode/build_unicorn_support.py:101-102]().
3.  **Environment Setup**: Creates a Python virtual environment (`.venv`) unless `AFL_UCAFL_NO_VENV` is set [unicorn_mode/build_unicorn_support.py:105-113]().
4.  **Python Bindings**: Uses `maturin develop --release` to compile and install the `unicornafl` Python package into the environment [unicorn_mode/build_unicorn_support.py:136-140]().
5.  **Python Harness Test**: Runs a simple Python harness with `afl-showmap -U` to verify the Python bindings work [unicorn_mode/build_unicorn_support.py:143-152]().
6.  **C Bindings**: Executes `cargo build --release --features bindings` within the `unicornafl` directory to generate the static library `libunicornafl.a` and dynamic library `libunicornafl.so` (or `.dylib` on macOS) [unicorn_mode/build_unicorn_support.py:154-155]().
7.  **Artifact Distribution**: Copies generated headers to `unicorn_mode/include` and libraries to `unicorn_mode/lib` [unicorn_mode/build_unicorn_support.py:157-167]().

Sources: [unicorn_mode/build_unicorn_support.py:1-185](), [unicorn_mode/UNICORNAFL_VERSION:1]()

## Writing Harnesses

Harnesses must define the memory map, load the code, and implement the `place_input_callback` pattern.

### Python Harnesses

Python harnesses use the `unicornafl` package. The core API is `uc.afl_fuzz()`.

```python
# Based on unicorn_mode/samples/python_simple/simple_test_harness.py
def place_input_callback(uc, input_data, persistent_round, user_data):
    # Write input_data to emulated memory
    uc.mem_write(INPUT_ADDR, input_data)
    return True

# Initialize uc and then:
uc.afl_fuzz(input_file=sys.argv[1], 
            place_input_callback=place_input_callback, 
            exits=[END_ADDR])
```

Sources: [unicorn_mode/samples/python_simple/simple_test_harness.py:1-50](), [unicorn_mode/README.md:58-75]()

### C Harnesses

C harnesses provide higher performance. They require linking against `libunicornafl` and `libunicorn` [unicorn_mode/samples/persistent/Makefile:18-19]().

The `place_input_callback` in C [unicorn_mode/samples/persistent/harness.c:120-158]() is responsible for:
-   Validating input length [unicorn_mode/samples/persistent/harness.c:128-131]().
-   Writing the mutated data into the emulated memory space using `uc_mem_write` [unicorn_mode/samples/persistent/harness.c:152]().
-   Returning `true` to proceed with emulation or `false` to skip the testcase [unicorn_mode/samples/persistent/harness.c:157]().

Sources: [unicorn_mode/samples/persistent/harness.c:1-240](), [unicorn_mode/samples/persistent/Makefile:1-53]()

### Rust Harnesses

Rust harnesses use the `UnicornAflExecutorHook` trait to implement input placement and crash validation [unicorn_mode/samples/speedtest/rust/src/main.rs:93-121]().

-   `place_input`: Writes `afl_input` to `INPUT_ADDRESS` and appends a null terminator [unicorn_mode/samples/speedtest/rust/src/main.rs:106-108]().
-   `validate_crash`: Returns `true` if the emulation resulted in a `uc_error` [unicorn_mode/samples/speedtest/rust/src/main.rs:119]().

Sources: [unicorn_mode/samples/speedtest/rust/src/main.rs:91-121]()

## Advanced Features: CompCov and CmpLog

Unicorn mode supports sub-instruction based instrumentation to bypass complex comparisons, similar to LAF-Intel.

-   **CompCov**: Enabled via `UNICORN_AFL_CMPCOV=1`. It splits multi-byte comparisons into single-byte comparisons to provide incremental feedback [unicorn_mode/README.md:107-108]().
-   **CmpLog**: Supported for x86, x86_64, and ARM targets. It logs comparison values to assist AFL++'s RedQueen-style mutations [unicorn_mode/README.md:110-112]().

Sources: [unicorn_mode/README.md:104-112]()

## Helper Scripts for State Dumping

Unicorn mode includes scripts to dump state from real debuggers to initialize the emulator.

| Script | Purpose |
| :--- | :--- |
| `unicorn_dumper_gdb.py` | Dumps memory and registers from a GDB session |
| `unicorn_dumper_ida.py` | Dumps state from IDA Pro's database |
| `unicorn_dumper_pwndbg.py` | Dumps state from a pwndbg session |
| `unicorn_loader.py` | Loads dumped state into a `Unicorn` instance [unicorn_mode/helper_scripts/unicorn_loader.py:1-8](). |

The `UnicornSimpleHeap` class in `unicorn_loader.py` [unicorn_mode/helper_scripts/unicorn_loader.py:54-93]() provides a basic heap implementation for emulated environments, including guard-page capabilities to detect heap overflows [unicorn_mode/helper_scripts/unicorn_loader.py:185-195]().

Sources: [unicorn_mode/helper_scripts/unicorn_loader.py:1-195](), [unicorn_mode/README.md:92-97]()

## Data Flow: Input to Coverage

The following diagram tracks how a mutation generated by AFL++ reaches the emulated target and returns coverage data.

```mermaid
graph TD
    subgraph "AFL++ Process (afl-fuzz)"
        AF["afl-fuzz Engine"]
        FILE["Mutated Input File (@@)"]
    end
    
    subgraph "Harness Process"
        UC_AFL["uc_afl_fuzz() / afl_fuzz_custom()"]
        CB["place_input_callback()"]
        EMU["uc_emu_start() / Emulation Loop"]
        MAP["trace_bits (SHM)"]
    end
    
    AF -- "1. Write Mutation" --> FILE
    AF -- "2. Start Signal" --> UC_AFL
    UC_AFL -- "3. Read File" --> CB
    CB -- "4. uc_mem_write()" --> EMU
    EMU -- "5. Block Hook Updates" --> MAP
    MAP -- "6. Coverage Feedback" --> AF
```

**Unicorn Mode Data Flow**

1.  `afl-fuzz` writes a mutated test case to the input file.
2.  The `uc_afl_fuzz` loop in the harness receives a signal via the forkserver protocol.
3.  The `place_input_callback` is triggered, reading the file and writing it to emulated memory [unicorn_mode/samples/persistent/harness.c:120-158]().
4.  Emulation starts. As the emulator hits basic blocks, internal hooks update the shared memory bitmap.
5.  `afl-fuzz` reads the bitmap to determine if the input found new coverage.

Sources: [unicorn_mode/samples/persistent/harness.c:120-158](), [unicorn_mode/samples/speedtest/rust/src/main.rs:94-110](), [unicorn_mode/build_unicorn_support.py:143-152]()

---

# Page: Nyx Mode and Other Binary Modes

# Nyx Mode and Other Binary Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [include/coverage-32.h](include/coverage-32.h)
- [include/coverage-64.h](include/coverage-64.h)
- [include/t1ha_bits.h](include/t1ha_bits.h)
- [nyx_mode/LIBNYX_VERSION](nyx_mode/LIBNYX_VERSION)
- [nyx_mode/PACKER_VERSION](nyx_mode/PACKER_VERSION)
- [nyx_mode/QEMU_NYX_VERSION](nyx_mode/QEMU_NYX_VERSION)
- [nyx_mode/README.md](nyx_mode/README.md)
- [nyx_mode/build_nyx_support.sh](nyx_mode/build_nyx_support.sh)
- [nyx_mode/custom_harness/example.c](nyx_mode/custom_harness/example.c)
- [nyx_mode/custom_harness/fuzz.sh](nyx_mode/custom_harness/fuzz.sh)
- [nyx_mode/custom_harness/fuzz_no_pt.sh](nyx_mode/custom_harness/fuzz_no_pt.sh)
- [nyx_mode/update_ref.sh](nyx_mode/update_ref.sh)
- [src/hashmap.c](src/hashmap.c)
- [utils/afl_network_proxy/afl-network-client.c](utils/afl_network_proxy/afl-network-client.c)
- [utils/afl_network_proxy/afl-network-server.c](utils/afl_network_proxy/afl-network-server.c)
- [utils/afl_untracer/afl-untracer.c](utils/afl_untracer/afl-untracer.c)
- [utils/qbdi_mode/demo-so.c](utils/qbdi_mode/demo-so.c)
- [utils/qbdi_mode/template.cpp](utils/qbdi_mode/template.cpp)

</details>



This page documents AFL++'s specialized binary-only fuzzing modes: **Nyx mode**, which utilizes full virtual-machine snapshot fuzzing via KVM, and other lightweight or hardware-assisted modes like **CoreSight mode** (ARM hardware tracing), **QBDI mode**, and **afl-untracer**. These modes target scenarios where source-code instrumentation is unavailable and standard emulation (QEMU/FRIDA) is insufficient or carries too much overhead.

---

## Nyx Mode

Nyx is a full-system emulation fuzzing mode built upon KVM and a modified QEMU. It supports high-performance snapshotting and can be used for both source-code based instrumentation and binary-only targets. It is particularly recommended for targets that cannot be fuzzed in persistent mode (defaulting to expensive fork-mode fuzzing) [nyx_mode/README.md:3-8]().

### Architecture and Data Flow

Nyx executes the target inside a guest VM. After the guest reaches a "ready" state, a root snapshot is created. Subsequent fuzzing iterations restore this snapshot, inject the input, and execute until a completion signal or crash occurs.

**Nyx System Component Mapping:**

```mermaid
graph TB
    subgraph "Host_AFL_Space"
        AFL_FUZZ["afl-fuzz (with -X/-Y)"]
        LIBNYX_SO["libnyx.so (Rust FFI)"]
        QEMU_NYX_BIN["qemu-system-x86_64 (Nyx-patched)"]
    end
    
    subgraph "Guest_VM_Space"
        AGENT["Nyx_Agent (nyx.h)"]
        TARGET_BIN["Target_Binary"]
        GUEST_MEM["Guest_Memory (Payload_Buffer)"]
        GUEST_BITMAP["Guest_Trace_Buffer"]
    end

    AFL_FUZZ -->|"dlopen"| LIBNYX_SO
    LIBNYX_SO -->|"spawns"| QEMU_NYX_BIN
    QEMU_NYX_BIN -->|"KVM_RUN"| AGENT
    
    AGENT -- "kAFL_hypercall" --> QEMU_NYX_BIN
    
    QEMU_NYX_BIN -->|"Snapshot Restore"| GUEST_MEM
    AGENT -->|"Executes"| TARGET_BIN
    
    TARGET_BIN -->|"Coverage"| GUEST_BITMAP
    GUEST_BITMAP -->|"Shared Memory"| QEMU_NYX_BIN
    QEMU_NYX_BIN -->|"Bitmap Data"| LIBNYX_SO
    LIBNYX_SO -->|"trace_bits"| AFL_FUZZ
```
Sources: [nyx_mode/README.md:3-16](), [nyx_mode/build_nyx_support.sh:120-126](), [nyx_mode/README.md:98-127]()

### Implementation Details: The Nyx Agent

The guest side requires an "agent" to communicate with the hypervisor via specialized hypercalls. The agent defines the fuzzing loop inside the VM. For binary-only fuzzing, this is often coupled with Intel PT (Processor Trace) requiring a specific 5.10 kernel [nyx_mode/README.md:14-16]().

Key hypercalls used for coordination (referenced via `nyx.h` logic):
- `HYPERCALL_KAFL_GET_HOST_CONFIG`: Retrieves host capabilities like `payload_buffer_size`.
- `HYPERCALL_KAFL_SET_AGENT_CONFIG`: Registers the guest's coverage bitmap address (`trace_buffer_vaddr`) and size with the hypervisor.
- `HYPERCALL_KAFL_USER_FAST_ACQUIRE`: Triggers the creation of the root snapshot on the first call and acquires the next input.
- `HYPERCALL_KAFL_PANIC_EXTENDED`: Notifies the fuzzer of a crash.
- `HYPERCALL_KAFL_RELEASE`: Signals the end of an execution, triggering a snapshot restore.

### Build and Submodule Management

Nyx mode relies on three pinned submodules:
1. **QEMU-Nyx**: The modified hypervisor [nyx_mode/QEMU_NYX_VERSION:1-1]().
2. **packer**: Tools to create the VM image and configure the environment [nyx_mode/PACKER_VERSION:1-1]().
3. **libnyx**: The Rust library interface providing the glue between AFL++ and the hypervisor [nyx_mode/LIBNYX_VERSION:1-1]().

The build script `nyx_mode/build_nyx_support.sh` automates the compilation of these components, including the Rust-based `libnyx` and the static `QEMU-Nyx` binary [nyx_mode/build_nyx_support.sh:116-126](). It also handles the generation of the `init.cpio.gz` for the guest environment [nyx_mode/build_nyx_support.sh:116-117]().

Sources: [nyx_mode/build_nyx_support.sh:1-130](), [nyx_mode/README.md:1-18](), [nyx_mode/LIBNYX_VERSION:1-1](), [nyx_mode/PACKER_VERSION:1-1](), [nyx_mode/QEMU_NYX_VERSION:1-1](), [.gitmodules:16-24]()

---

## afl-untracer: Binary Library Fuzzing

`afl-untracer` is a high-performance alternative for fuzzing binary-only libraries on Linux. It avoids the overhead of full QEMU/Unicorn emulation by loading the target library directly and using a "launcher" skeleton that implements the AFL++ forkserver protocol.

### Implementation: Library Loading and Memory Mapping

The untracer works by:
1. Loading the target library via `dlopen` [utils/afl_untracer/afl-untracer.c:51-51]().
2. Parsing `/proc/self/maps` to identify executable segments for instrumentation [utils/afl_untracer/afl-untracer.c:127-181]().
3. Setting up a shared memory region (`__afl_area_ptr`) to store coverage [utils/afl_untracer/afl-untracer.c:116-116]().

**Untracer Code Entity Mapping:**

```mermaid
graph LR
    subgraph "afl_untracer_Process"
        MAIN["main()"]
        READ_LIB["read_library_information()"]
        FUZZ_LOOP["fuzz() while(1)"]
        TARGET_FUNC["o_function() (dlsym)"]
    end

    subgraph "AFL_Engine"
        AFL_F["afl-fuzz"]
        SHM["__afl_area_ptr (MAP_SIZE)"]
    end

    MAIN --> READ_LIB
    READ_LIB -->|"/proc/self/maps"| MAIN
    MAIN --> FUZZ_LOOP
    FUZZ_LOOP -->|"Execute"| TARGET_FUNC
    TARGET_FUNC -->|"Coverage"| SHM
    SHM -.->|"Feedback"| AFL_F
```
Sources: [utils/afl_untracer/afl-untracer.c:19-31](), [utils/afl_untracer/afl-untracer.c:127-181](), [utils/afl_untracer/afl-untracer.c:116-116]()

---

## Other Binary Modes

### CoreSight Mode (ARM)
CoreSight mode uses ARM hardware features (ETM - Embedded Trace Macrocell) to collect coverage. It requires specific ARM hardware and a kernel that exports CoreSight traces to userspace.
- **Components**: Includes a proxy (`afl-cs-proxy`) to bridge the hardware trace to AFL++'s shared memory bitmap [.gitignore:40-40]().
- **Submodules**: Utilizes the `coresight-trace` repository [.gitmodules:13-15]().

Sources: [.gitmodules:13-15](), [.gitignore:1-2]()

### QBDI Mode
QBDI (Quarkslaire's Binary Dynamic Instrumentation) is a modular DBI framework. AFL++ provides templates for using QBDI as an instrumentation backend [utils/qbdi_mode/template.cpp:1-10](). This mode allows for fine-grained instrumentation of binary-only libraries by wrapping the execution in a QBDI context.
- **Implementation**: The loader sets up the QBDI VM, allocates a virtual stack, and registers basic block entry callbacks to log coverage via `afl_maybe_log` [utils/qbdi_mode/template.cpp:161-187]().
- **Coverage**: Uses `INC_AFL_AREA(loc)` to increment hits in the shared memory bitmap, similar to standard AFL instrumentation [utils/qbdi_mode/template.cpp:26-35]().

Sources: [utils/qbdi_mode/template.cpp:1-10](), [utils/qbdi_mode/template.cpp:161-187](), [utils/qbdi_mode/template.cpp:26-35]()

### afl-as: Legacy Assembler Wrapper
The `afl-as` tool is a legacy wrapper for the system assembler (`as`). It instruments assembly files (`.s`) on the fly by injecting coverage code before the actual assembly process begins. This is used when source is available but the user prefers to instrument at the assembly level or when using compilers that do not support the AFL++ LLVM passes [.gitignore:20-21]().

---

## Performance Optimizations in Binary Modes

Across all binary modes, AFL++ uses optimized bitmap management to process coverage data efficiently.

### Bitmap Classification and Skimming
When the target (via Nyx, QEMU, or CoreSight) writes to the `trace_bits` shared memory, the fuzzer must classify hit counts into buckets (1, 2, 4, 8, 16, 32, 64, 128).

- `classify_counts(afl_forkserver_t *fsrv)`: Iterates through the bitmap and applies `classify_word` to group hit counts [include/coverage-64.h:77-92](), [include/coverage-32.h:67-82]().
- `skim(...)`: An optimized routine using SIMD (AVX2/AVX512) to quickly scan the bitmap for new bits without processing every byte individually [include/coverage-64.h:130-158](), [include/coverage-32.h:117-130]().
- `simplify_trace(...)`: Optimizes sparse bitmaps for faster processing by mapping hit counts to a simplified boolean-like representation [include/coverage-64.h:45-75](), [include/coverage-32.h:39-65]().

**Bitmap Processing Logic:**
```mermaid
graph TD
    subgraph "coverage_64_h"
        SKIM["skim() - SIMD Scan"]
        CLASS["classify_word() - Bucketing"]
        DISC["discover_word() - New Bits?"]
    end

    RAW_MAP["Raw fsrv->trace_bits"] --> SKIM
    SKIM -->|"If Non-Zero"| CLASS
    CLASS -->|"Grouped Counts"| DISC
    DISC -->|"Update"| VIRGIN_MAP["virgin_bits"]
```
Sources: [include/coverage-64.h:27-43](), [include/coverage-64.h:96-126](), [include/coverage-32.h:23-37](), [include/coverage-64.h:77-92](), [include/coverage-64.h:130-158](), [include/coverage-64.h:45-75]()

---

## Summary of Binary Mode Selection

| Mode | Technology | Target | Use Case |
|---|---|---|---|
| **Nyx** | KVM Snapshots | x86_64 Linux | Kernel, Drivers, targets with slow initialization [nyx_mode/README.md:3-9]() |
| **CoreSight** | ARM HW Trace | ARM64 | Hardware-assisted, low overhead for ARM targets [.gitmodules:13-15]() |
| **Untracer** | Library Wrapper | Linux (multi-arch) | Binary-only libraries (.so) without full QEMU overhead [utils/afl_untracer/afl-untracer.c:19-27]() |
| **QBDI** | DBI | x86/ARM/Android | Modular dynamic instrumentation alternative [utils/qbdi_mode/template.cpp:1-10]() |
| **afl-as** | ASM Wrapper | Assembly | Legacy assembly-level instrumentation [.gitignore:20-21]() |

Sources: [nyx_mode/README.md:1-18](), [utils/afl_untracer/afl-untracer.c:1-31](), [utils/qbdi_mode/template.cpp:1-10](), [.gitmodules:1-27]()

---

# Page: Custom Mutators and Extensions

# Custom Mutators and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_mutators/README.md](custom_mutators/README.md)
- [docs/custom_mutators.md](docs/custom_mutators.md)
- [src/afl-fuzz-mutators.c](src/afl-fuzz-mutators.c)
- [src/afl-fuzz-python.c](src/afl-fuzz-python.c)

</details>



This page introduces AFL++'s custom mutator system: its purpose, how it slots into the core fuzzing loop, and how the loading and lifecycle machinery works. For the complete API reference, see page [Custom Mutator API](#5.1). For walkthroughs of the bundled example mutators (autotokens, grammar mutator, symqemu, etc.), see page [Example Custom Mutators](#5.2). For the core fuzzing loop that invokes custom mutators, see page [Main Fuzzing Loop and Mutation Strategies](#3.1).

---

## What the Custom Mutator System Does

AFL++'s built-in mutation engine (bit flips, arithmetic, havoc, splice) treats test cases as opaque byte arrays. This works well for many formats but is insufficient when the target expects structured or grammar-constrained input. A custom mutator is a plugin that replaces or augments AFL++'s mutations with format-aware logic [docs/custom_mutators.md:1-5](), [docs/custom_mutators.md:16-20]().

Custom mutators can:

- Replace the main `fuzz` stage with structure-aware mutation (e.g., protobuf, ASN.1, grammar trees) [docs/custom_mutators.md:147-158]().
- Inject additional mutations into the `havoc` stage via a stacked mutation hook [docs/custom_mutators.md:166-172]().
- Post-process every test case before it reaches the target (e.g., fix checksums or convert from an internal representation to the wire format) [docs/custom_mutators.md:173-189]().
- Implement a custom trim routine that understands the input format [docs/custom_mutators.md:190-197]().
- Filter which queue entries the mutator is willing to handle [docs/custom_mutators.md:126-130]().
- Deliver test cases to the target through custom IPC instead of a file or stdin [docs/custom_mutators.md:61]().

---

## Integration Points in the Fuzzing Loop

Custom mutators are not called in a single place. They are invoked at several distinct points in `afl-fuzz`'s main loop.

**Custom Mutator Lifecycle and Hook Points**

```mermaid
flowchart TD
    A["afl-fuzz startup"] --> B["setup_custom_mutators()"]
    B --> C["load_custom_mutator() per .so"]
    B --> D["load_custom_mutator_py() if AFL_PYTHON_MODULE"]
    C --> E["dlopen + dlsym all symbols"]
    D --> F["Py_Initialize + import module"]
    E --> G["afl_custom_init()"]
    F --> G

    G --> H["Main fuzzing loop"]
    H --> I["afl_custom_queue_get() — skip entry?"]
    I --> J["afl_custom_fuzz_count() — how many iterations?"]
    J --> K["afl_custom_fuzz() — mutation stage"]
    K --> L["afl_custom_post_process() — transform before send"]
    L --> M["afl_custom_fuzz_send() — optional custom delivery"]
    M --> N["target execution"]
    N --> O["afl_custom_post_run() — after each run"]
    O --> P{"new queue entry?"}
    P -- yes --> Q["run_afl_custom_queue_new_entry()"]
    P -- no --> H

    H --> R["havoc stage"]
    R --> S["afl_custom_havoc_mutation() stacked in havoc"]

    H --> T["trim stage"]
    T --> U["afl_custom_init_trim()"]
    U --> V["afl_custom_trim() loop"]
    V --> W["afl_custom_post_trim()"]

    H --> X["shutdown"]
    X --> Y["destroy_custom_mutators() calls afl_custom_deinit()"]
```

Sources: [src/afl-fuzz-mutators.c:36-73](), [src/afl-fuzz-mutators.c:75-137](), [src/afl-fuzz-mutators.c:139-163](), [docs/custom_mutators.md:121-222]()

---

## How Mutators Are Loaded

`setup_custom_mutators()` in [src/afl-fuzz-mutators.c:75-137]() runs once at AFL++ startup. It reads two environment variables:

| Variable | Type | Purpose |
|---|---|---|
| `AFL_CUSTOM_MUTATOR_LIBRARY` | Path(s) to `.so` files | Loads C/C++ shared-library mutators [src/afl-fuzz-mutators.c:79]() |
| `AFL_PYTHON_MODULE` | Python module name | Loads a Python mutator via the embedded interpreter [src/afl-fuzz-mutators.c:118]() |

### C/C++ Loading (`load_custom_mutator`)

[src/afl-fuzz-mutators.c:165-276]() calls `dlopen` on the shared library, then uses `dlsym` to resolve each API symbol. `afl_custom_init` is required [src/afl-fuzz-mutators.c:191-196](); `afl_custom_fuzz` (or the legacy `afl_custom_mutator`) is also required for the mutation stage [src/afl-fuzz-mutators.c:199-220](). `afl_custom_deinit` is also required [src/afl-fuzz-mutators.c:250-255](). If any of the three trim symbols (`afl_custom_init_trim`, `afl_custom_trim`, `afl_custom_post_trim`) is absent, the entire trim API is disabled for that mutator [src/afl-fuzz-mutators.c:271-300]().

### Python Loading (`load_custom_mutator_py`)

[src/afl-fuzz-python.c:216-280]() (referenced in [src/afl-fuzz-mutators.c:122]()) calls `Py_Initialize`, imports the named module via `PyImport_Import`, then looks up each function name [src/afl-fuzz-python.c:233-251](). The resolved Python functions are wrapped in thin C shims (e.g., `fuzz_py` [src/afl-fuzz-python.c:79-156](), `custom_describe_py` [src/afl-fuzz-python.c:158-214]()) that handle argument marshalling between C types and Python `bytearray` or `bytes` objects.

**Symbol Resolution Flow (C/C++ mutator)**

```mermaid
flowchart LR
    so[".so file"]
    so --> init["dlsym: afl_custom_init — REQUIRED"]
    so --> fuzz["dlsym: afl_custom_fuzz — REQUIRED"]
    so --> deinit["dlsym: afl_custom_deinit — REQUIRED"]
    so --> count["dlsym: afl_custom_fuzz_count — optional"]
    so --> desc["dlsym: afl_custom_describe — optional"]
    so --> post["dlsym: afl_custom_post_process — optional"]
    so --> itrim["dlsym: afl_custom_init_trim — optional*"]
    so --> trim["dlsym: afl_custom_trim — optional*"]
    so --> ptrim["dlsym: afl_custom_post_trim — optional*"]
    so --> havoc["dlsym: afl_custom_havoc_mutation — optional"]
    so --> hprob["dlsym: afl_custom_havoc_mutation_probability — optional"]
    so --> qget["dlsym: afl_custom_queue_get — optional"]
    so --> send["dlsym: afl_custom_fuzz_send — optional"]
    so --> prun["dlsym: afl_custom_post_run — optional"]
    so --> qnew["dlsym: afl_custom_queue_new_entry — optional"]
    so --> splopt["dlsym: afl_custom_splice_optout — optional"]
    so --> intros["dlsym: afl_custom_introspection — optional"]

    note["* All three trim symbols must be present\nor all three are disabled"]
```

Sources: [src/afl-fuzz-mutators.c:165-300](), [src/afl-fuzz-python.c:216-280]()

---

## Multiple Mutators

AFL++ supports loading more than one custom mutator simultaneously. Multiple library paths are separated by `;`, `:`, or `,` in `AFL_CUSTOM_MUTATOR_LIBRARY` [src/afl-fuzz-mutators.c:84-112]():

```bash
export AFL_CUSTOM_MUTATOR_LIBRARY="full/path/to/mutator_first.so;full/path/to/mutator_second.so"
```

Each loaded mutator is appended to `afl->custom_mutator_list` (a linked list) [src/afl-fuzz-mutators.c:89](). When the engine calls a hook, it iterates over the entire list using `LIST_FOREACH` [src/afl-fuzz-mutators.c:43-55](). For example, `run_afl_custom_queue_new_entry` notifies every mutator when a new test case is added to the queue [src/afl-fuzz-mutators.c:36-73](). Each mutator maintains its own private state via the `data` pointer returned by `afl_custom_init` [docs/custom_mutators.md:49]().

---

## The `custom_mutator` Struct

Every loaded mutator (whether C/C++ or Python) is represented by `struct custom_mutator`. Key fields:

| Field | Type | Description |
|---|---|---|
| `data` | `void *` | Opaque state pointer returned by `afl_custom_init` [src/afl-fuzz-mutators.c:145-146]() |
| `dh` | `void *` | `dlopen` handle (C/C++ only) [src/afl-fuzz-mutators.c:185-188]() |
| `name_short` | `char *` | Truncated display name for the UI [src/afl-fuzz-mutators.c:170-180]() |
| `afl_custom_fuzz` | function pointer | Hook for the main mutation stage [src/afl-fuzz-mutators.c:199-220]() |
| `post_process_buf` | `u8 *` | Internal buffer for post-process output [src/afl-fuzz-mutators.c:150-155]() |

Sources: [src/afl-fuzz-mutators.c:165-300]()

---

## Key Environment Variables

| Variable | Effect |
|---|---|
| `AFL_CUSTOM_MUTATOR_LIBRARY` | List of `.so` paths to load [docs/custom_mutators.md:22-25]() |
| `AFL_PYTHON_MODULE` | Name of the Python module to import [src/afl-fuzz-mutators.c:118]() |
| `AFL_CUSTOM_MUTATOR_ONLY` | Disables all of AFL++'s built-in mutation stages; only custom mutators run [docs/custom_mutators.md:36-38]() |
| `AFL_DEBUG` | Combined with `afl->not_on_tty`, enables verbose custom mutator processing messages [src/afl-fuzz-mutators.c:98-99]() |

---

## Memory Management Contract

C/C++ mutators that need to grow an output buffer **must** use `afl_realloc()` if they want AFL++ to manage the memory, or maintain their own buffers within the `data` state struct [docs/custom_mutators.md:41-44](). Using plain `malloc` for buffers passed back to AFL++ can lead to crashes if AFL++ attempts to free them using its internal allocator logic.

---

## Mutator Incompatibilities

- **MOpt and custom mutators are mutually exclusive.** Enabling MOpt alongside custom mutators causes a fatal error in the core fuzzer initialization logic.
- **Trim API is all-or-nothing.** If any one of the three trim functions (`init_trim`, `trim`, `post_trim`) is missing, the custom trimming capability for that mutator is disabled [src/afl-fuzz-mutators.c:271-300]().
- **`afl_custom_splice_optout` is a signal.** Its presence in the symbol table tells the engine not to provide a second buffer (`add_buf`) to `afl_custom_fuzz`, saving time on splicing data preparation [docs/custom_mutators.md:140-146]().

---

For the complete description of each API function and its memory contract, continue to page [Custom Mutator API](#5.1). For concrete examples of how real mutators implement these hooks, see page [Example Custom Mutators](#5.2).

---

# Page: Custom Mutator API

# Custom Mutator API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_mutators/aflpp/Makefile](custom_mutators/aflpp/Makefile)
- [custom_mutators/aflpp/README.md](custom_mutators/aflpp/README.md)
- [custom_mutators/aflpp/aflpp.c](custom_mutators/aflpp/aflpp.c)
- [custom_mutators/aflpp/standalone/Makefile](custom_mutators/aflpp/standalone/Makefile)
- [custom_mutators/aflpp/standalone/README.md](custom_mutators/aflpp/standalone/README.md)
- [custom_mutators/aflpp/standalone/aflpp-standalone.c](custom_mutators/aflpp/standalone/aflpp-standalone.c)
- [custom_mutators/autotokens/standalone/Makefile](custom_mutators/autotokens/standalone/Makefile)
- [custom_mutators/autotokens/standalone/README.md](custom_mutators/autotokens/standalone/README.md)
- [custom_mutators/autotokens/standalone/autotokens-standalone.c](custom_mutators/autotokens/standalone/autotokens-standalone.c)
- [custom_mutators/examples/custom_post_run.c](custom_mutators/examples/custom_post_run.c)
- [custom_mutators/examples/custom_send.c](custom_mutators/examples/custom_send.c)
- [custom_mutators/examples/example.c](custom_mutators/examples/example.c)
- [custom_mutators/examples/post_library_gif.so.c](custom_mutators/examples/post_library_gif.so.c)
- [custom_mutators/examples/post_library_png.so.c](custom_mutators/examples/post_library_png.so.c)
- [custom_mutators/examples/simple_example.c](custom_mutators/examples/simple_example.c)
- [custom_mutators/rust/Cargo.toml](custom_mutators/rust/Cargo.toml)
- [custom_mutators/rust/README.md](custom_mutators/rust/README.md)
- [custom_mutators/rust/custom_mutator/src/lib.rs](custom_mutators/rust/custom_mutator/src/lib.rs)
- [custom_mutators/rust/example/src/example_mutator.rs](custom_mutators/rust/example/src/example_mutator.rs)
- [custom_mutators/rust/example_lain/Cargo.toml](custom_mutators/rust/example_lain/Cargo.toml)
- [custom_mutators/rust/example_lain/src/lain_mutator.rs](custom_mutators/rust/example_lain/src/lain_mutator.rs)
- [custom_mutators/rust/example_lain_post_process/Cargo.toml](custom_mutators/rust/example_lain_post_process/Cargo.toml)
- [custom_mutators/rust/example_lain_post_process/rust-toolchain](custom_mutators/rust/example_lain_post_process/rust-toolchain)
- [custom_mutators/rust/example_lain_post_process/src/lain_mutator.rs](custom_mutators/rust/example_lain_post_process/src/lain_mutator.rs)
- [docs/custom_mutators.md](docs/custom_mutators.md)
- [include/afl-mutations.h](include/afl-mutations.h)
- [src/afl-fuzz-mutators.c](src/afl-fuzz-mutators.c)
- [src/afl-fuzz-python.c](src/afl-fuzz-python.c)

</details>



## Purpose and Scope

This page documents the Custom Mutator API, which allows users to extend AFL++'s mutation capabilities by implementing custom mutation logic in C/C++, Python, or Rust. The API provides hooks at various stages of the fuzzing lifecycle, enabling fine-grained control over test case generation, post-processing, trimming, and queue management.

Custom mutators are essential for structure-aware fuzzing, where mutations must follow specific grammars or formats (e.g., protocol protocols, SQL, or image formats) to pass initial validation stages of the target [docs/custom_mutators.md:1-20]().

## Architecture Overview

Custom mutators are dynamically loaded components that integrate with `afl-fuzz`. AFL++ supports loading multiple custom mutators simultaneously, which are specified via environment variables and invoked in a chain [src/afl-fuzz-mutators.c:90-116]().

Title: Custom Mutator Integration Architecture
```mermaid
graph TB
    subgraph "AFL_Core" ["AFL++ Core (afl_state_t)"]
        FUZZ["afl-fuzz<br/>Main Fuzzer"]
        QUEUE["Queue Management"]
        MUTATE["Built-in Mutators"]
        EXEC["Target Execution"]
    end
    
    subgraph "Loading_Mechanism" ["Custom Mutator Loading"]
        ENV_C["AFL_CUSTOM_MUTATOR_LIBRARY"]
        ENV_PY["AFL_PYTHON_MODULE"]
        LOAD["setup_custom_mutators()"]
        DLOPEN["dlopen() / dlsym()"]
        PYLOAD["Python Import"]
    end
    
    subgraph "Mutator_Instances" ["Custom Mutator Instances"]
        CM1["custom_mutator struct"]
        CM2["custom_mutator struct"]
        CMLIST["custom_mutator_list"]
    end
    
    subgraph "API_Hooks" ["Custom Mutator API Hooks"]
        INIT["afl_custom_init()"]
        FUZZ_FUNC["afl_custom_fuzz()"]
        POST_PROC["afl_custom_post_process()"]
        TRIM["afl_custom_trim()"]
        QUEUE_NEW["afl_custom_queue_new_entry()"]
        DEINIT["afl_custom_deinit()"]
    end
    
    subgraph "User_Impl" ["User Implementation"]
        C_LIB["libcustom.so<br/>(C/C++)"]
        PY_MOD["custom_module.py<br/>(Python)"]
        RUST_LIB["libcustom.so<br/>(Rust)"]
    end
    
    ENV_C --> LOAD
    ENV_PY --> LOAD
    LOAD --> DLOPEN
    LOAD --> PYLOAD
    DLOPEN --> C_LIB
    DLOPEN --> RUST_LIB
    PYLOAD --> PY_MOD
    C_LIB --> CM1
    RUST_LIB --> CM1
    PY_MOD --> CM2
    CM1 --> CMLIST
    CM2 --> CMLIST
    
    CMLIST --> INIT
    CMLIST --> FUZZ_FUNC
    CMLIST --> POST_PROC
    CMLIST --> TRIM
    CMLIST --> QUEUE_NEW
    CMLIST --> DEINIT
    
    FUZZ --> LOAD
    FUZZ --> QUEUE
    QUEUE --> QUEUE_NEW
    FUZZ --> FUZZ_FUNC
    FUZZ --> POST_PROC
    FUZZ_FUNC --> EXEC
    POST_PROC --> EXEC
    FUZZ --> MUTATE
```

Sources: [src/afl-fuzz-mutators.c:75-152](), [src/afl-fuzz-mutators.c:180-284](), [docs/custom_mutators.md:7-9]()

## API Function Reference

The API consists of several hooks. While most are optional, at least one mutation hook (fuzz or havoc) is typically required for a mutator to be useful.

| Function | Required | Stage | Description |
|----------|----------|-------|-------------|
| `afl_custom_init` | **Yes** | Initialization | Initialize mutator state and RNG [docs/custom_mutators.md:121-125]() |
| `afl_custom_fuzz` | No | Mutation | Primary mutation function [docs/custom_mutators.md:147-158]() |
| `afl_custom_post_process` | No | Post-mutation | Fix checksums or transform formats [docs/custom_mutators.md:173-195]() |
| `afl_custom_init_trim` | No | Trimming | Analyze input for trimming [docs/custom_mutators.md:226-241]() |
| `afl_custom_trim` | No | Trimming | Perform structural trimming [docs/custom_mutators.md:243-258]() |
| `afl_custom_post_trim` | No | Trimming | Finalize trim iteration [docs/custom_mutators.md:260-267]() |
| `afl_custom_havoc_mutation` | No | Havoc | Stacked mutation in havoc stage [docs/custom_mutators.md:166-171]() |
| `afl_custom_queue_get` | No | Queue selection | Filter inputs for fuzzing [docs/custom_mutators.md:127-131]() |
| `afl_custom_queue_new_entry`| No | Queue addition | Notify mutator of new coverage [docs/custom_mutators.md:209-216]() |
| `afl_custom_post_run` | No | Post-Execution | Code executed after each target run [custom_mutators/examples/custom_post_run.c:40-45]() |
| `afl_custom_deinit` | No | Cleanup | Free allocated resources [docs/custom_mutators.md:222-224]() |

Sources: [docs/custom_mutators.md:46-65](), [src/afl-fuzz-mutators.c:180-284](), [custom_mutators/examples/custom_post_run.c:40-45]()

## C/C++ API Implementation

### Memory Management
**CRITICAL**: In C/C++, you must use `afl_realloc()` when resizing output buffers (`out_buf`). Using standard `realloc` or `malloc` will lead to crashes because `afl-fuzz` manages these buffers internally [docs/custom_mutators.md:41-44]().

### Core Mutation: afl_custom_fuzz
This is the primary entry point for generating new test cases.

```c
size_t afl_custom_fuzz(my_mutator_t *data, uint8_t *buf, size_t buf_size,
                       u8 **out_buf, uint8_t *add_buf, size_t add_buf_size,
                       size_t max_size) {
  if (max_size > data->buf_size) {
    u8 *ptr = afl_realloc(data->buf, max_size); 
    if (!ptr) return 0;
    data->buf = ptr;
    data->buf_size = max_size;
  }
  // ... mutation logic ...
  *out_buf = data->buf;
  return mutated_size;
}
```
Sources: [custom_mutators/aflpp/aflpp.c:43-77](), [docs/custom_mutators.md:147-158]()

### The afl-mutations.h Helper Interface
AFL++ provides `include/afl-mutations.h` to allow custom mutators to use the built-in AFL++ havoc engine. This is useful for "hybrid" mutators that perform structural changes followed by bit-level havoc [include/afl-mutations.h:14-19]().

The helper provides the `afl_mutate` function, which accepts the `afl_state_t` pointer and various parameters to perform standard AFL++ mutations like bit flips, arithmetic, and interesting value insertions [include/afl-mutations.h:21-39]().

```c
#include "afl-mutations.h"
// Inside afl_custom_fuzz:
out_buf_len = afl_mutate(data->afl, data->buf, buf_size, havoc_steps, 
                         false, true, add_buf, add_buf_size, max_size);
```
Sources: [custom_mutators/aflpp/aflpp.c:70-75](), [include/afl-mutations.h:57-99]()

## Python API Implementation

Python mutators use the same logic but follow Pythonic conventions. AFL++ uses the `USE_PYTHON` define and the CPython API to bridge the two [src/afl-fuzz-python.c:31-61]().

```python
def fuzz(buf, add_buf, max_size):
    # buf and add_buf are bytearrays
    # Perform mutations
    return mutated_bytearray
```
Sources: [docs/custom_mutators.md:79-80](), [src/afl-fuzz-python.c:79-156]()

### Python Buffer Management
The Python bridge handles the conversion between Python `bytes`/`bytearray` objects and C buffers. It uses `py_bytes` helper which checks `PyByteArray_Check` and `PyBytes_Check` to validate types before extraction [src/afl-fuzz-python.c:34-63](). The `init_py_module` function handles dynamic discovery of Python functions such as `init`, `fuzz`, and `post_process` [src/afl-fuzz-python.c:216-260]().

## Rust Bindings

AFL++ provides Rust bindings in `custom_mutators/rust/custom_mutator`. These bindings allow writing safe Rust code while exposing the required C symbols [custom_mutators/rust/custom_mutator/src/lib.rs:1-15]().

### Key Components
- **`RawCustomMutator` Trait**: Defines the methods a Rust mutator must implement, such as `init`, `fuzz`, and `post_process` [custom_mutators/rust/custom_mutator/src/lib.rs:35-84]().
- **`wrappers` Module**: Contains the internal bridging logic between the C API and the Rust trait, including panic handling which converts Rust panics into `abort()` to prevent unwinding into the C core [custom_mutators/rust/custom_mutator/src/lib.rs:89-160]().
- **`afl_internals` Feature**: Optional feature to access the raw `afl_state` structure from Rust via `custom_mutator_sys` [custom_mutators/rust/custom_mutator/src/lib.rs:22-31]().

```rust
impl RawCustomMutator for MyMutator {
    fn init(seed: u32) -> Self { ... }
    fn fuzz(&mut self, buffer: &mut [u8], ...) -> Option<&[u8]> { ... }
}
```
Sources: [custom_mutators/rust/custom_mutator/src/lib.rs:45-84](), [custom_mutators/rust/custom_mutator/src/lib.rs:146-159]()

## Data Flow and Integration Points

The following diagram maps fuzzer state transitions to Custom Mutator API calls and the underlying `custom_mutator` structure members.

Title: Fuzzer State to API Mapping
```mermaid
graph TD
    subgraph "Fuzzer_Lifecycle" ["AFL++ State Machine (afl_state_t)"]
        START["Start afl-fuzz"]
        Q_SEL["Queue Selection"]
        DET["Deterministic Stage"]
        CUSTOM["Custom Mutation Stage"]
        HAVOC["Havoc Stage"]
        EXEC["Execute Target"]
        NEW_COV["New Coverage Found"]
    end

    subgraph "API_Dispatch" ["Custom Mutator API Dispatch"]
        INIT["afl_custom_init()"]
        Q_GET["afl_custom_queue_get()"]
        C_FUZZ["afl_custom_fuzz()"]
        C_HAVOC["afl_custom_havoc_mutation()"]
        POST["afl_custom_post_process()"]
        Q_NEW["afl_custom_queue_new_entry()"]
    end

    subgraph "State_Struct" ["afl_state_t / custom_mutator"]
        CML["custom_mutator_list"]
        CMC["custom_mutators_count"]
    end

    START --> INIT
    Q_SEL --> Q_GET
    Q_GET -- "True" --> DET
    DET --> CUSTOM
    CUSTOM --> C_FUZZ
    C_FUZZ --> HAVOC
    HAVOC --> C_HAVOC
    C_HAVOC --> POST
    POST --> EXEC
    EXEC -- "New Path" --> NEW_COV
    NEW_COV --> Q_NEW

    INIT -.-> CML
    CML -.-> CMC
```

Sources: [src/afl-fuzz-mutators.c:36-73](), [docs/custom_mutators.md:33-34](), [src/afl-fuzz-mutators.c:75-152]()

## Advanced Integration: Trimming

Custom trimming allows mutators to reduce input size while maintaining structural integrity. Generic trimming often breaks grammars, making the input invalid [docs/custom_mutators.md:226-230]().

### Trimming Workflow
1. **`afl_custom_init_trim`**: Analyzes the buffer and returns the number of planned trimming steps [docs/custom_mutators.md:226-241]().
2. **`afl_custom_trim`**: Returns the next trimmed candidate [docs/custom_mutators.md:243-258]().
3. **`afl_custom_post_trim`**: Receives feedback on whether the last trim preserved coverage [docs/custom_mutators.md:260-267]().

Title: Custom Trimming Protocol
```mermaid
sequenceDiagram
    participant AFL as afl-fuzz
    participant CM as Custom Mutator (custom_mutator struct)
    
    AFL->>CM: afl_custom_init_trim(buf, len)
    CM-->>AFL: steps_count
    
    loop for each step
        AFL->>CM: afl_custom_trim()
        CM-->>AFL: trimmed_buf
        Note over AFL: Execute Target
        AFL->>CM: afl_custom_post_trim(success)
        CM-->>AFL: next_step_index
    end
```

Sources: [src/afl-fuzz-mutators.c:453-649](), [docs/custom_mutators.md:226-267]()

---

# Page: Example Custom Mutators

# Example Custom Mutators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_mutators/aflpp_tritondse/README.md](custom_mutators/aflpp_tritondse/README.md)
- [custom_mutators/aflpp_tritondse/aflpp_tritondse.py](custom_mutators/aflpp_tritondse/aflpp_tritondse.py)
- [custom_mutators/atnwalk/Makefile](custom_mutators/atnwalk/Makefile)
- [custom_mutators/atnwalk/README.md](custom_mutators/atnwalk/README.md)
- [custom_mutators/atnwalk/atnwalk.c](custom_mutators/atnwalk/atnwalk.c)
- [custom_mutators/autotokens/Makefile](custom_mutators/autotokens/Makefile)
- [custom_mutators/autotokens/README](custom_mutators/autotokens/README)
- [custom_mutators/autotokens/autotokens.cpp](custom_mutators/autotokens/autotokens.cpp)
- [custom_mutators/gramatron/README.md](custom_mutators/gramatron/README.md)
- [custom_mutators/gramatron/build_gramatron_mutator.sh](custom_mutators/gramatron/build_gramatron_mutator.sh)
- [custom_mutators/gramatron/gramfuzz-helpers.c](custom_mutators/gramatron/gramfuzz-helpers.c)
- [custom_mutators/gramatron/gramfuzz-mutators.c](custom_mutators/gramatron/gramfuzz-mutators.c)
- [custom_mutators/gramatron/gramfuzz-util.c](custom_mutators/gramatron/gramfuzz-util.c)
- [custom_mutators/gramatron/gramfuzz.c](custom_mutators/gramatron/gramfuzz.c)
- [custom_mutators/gramatron/gramfuzz.h](custom_mutators/gramatron/gramfuzz.h)
- [custom_mutators/gramatron/hashmap.c](custom_mutators/gramatron/hashmap.c)
- [custom_mutators/gramatron/json-parser.h](custom_mutators/gramatron/json-parser.h)
- [custom_mutators/gramatron/test.c](custom_mutators/gramatron/test.c)
- [custom_mutators/gramatron/uthash.h](custom_mutators/gramatron/uthash.h)
- [custom_mutators/grammar_mutator/README.md](custom_mutators/grammar_mutator/README.md)
- [custom_mutators/grammar_mutator/build_grammar_mutator.sh](custom_mutators/grammar_mutator/build_grammar_mutator.sh)
- [custom_mutators/grammar_mutator/update_grammar_ref.sh](custom_mutators/grammar_mutator/update_grammar_ref.sh)
- [custom_mutators/honggfuzz/Makefile](custom_mutators/honggfuzz/Makefile)
- [custom_mutators/honggfuzz/README.md](custom_mutators/honggfuzz/README.md)
- [custom_mutators/honggfuzz/honggfuzz.c](custom_mutators/honggfuzz/honggfuzz.c)
- [custom_mutators/honggfuzz/honggfuzz.h](custom_mutators/honggfuzz/honggfuzz.h)
- [custom_mutators/honggfuzz/input.h](custom_mutators/honggfuzz/input.h)
- [custom_mutators/honggfuzz/mangle.c](custom_mutators/honggfuzz/mangle.c)
- [custom_mutators/honggfuzz/mangle.h](custom_mutators/honggfuzz/mangle.h)
- [custom_mutators/libfuzzer/FuzzerDataFlowTrace.cpp](custom_mutators/libfuzzer/FuzzerDataFlowTrace.cpp)
- [custom_mutators/libfuzzer/FuzzerDefs.h](custom_mutators/libfuzzer/FuzzerDefs.h)
- [custom_mutators/libfuzzer/FuzzerDictionary.h](custom_mutators/libfuzzer/FuzzerDictionary.h)
- [custom_mutators/libfuzzer/FuzzerIO.cpp](custom_mutators/libfuzzer/FuzzerIO.cpp)
- [custom_mutators/libfuzzer/FuzzerLoop.cpp](custom_mutators/libfuzzer/FuzzerLoop.cpp)
- [custom_mutators/libfuzzer/FuzzerMutate.cpp](custom_mutators/libfuzzer/FuzzerMutate.cpp)
- [custom_mutators/libfuzzer/FuzzerMutate.h](custom_mutators/libfuzzer/FuzzerMutate.h)
- [custom_mutators/libfuzzer/FuzzerRandom.h](custom_mutators/libfuzzer/FuzzerRandom.h)
- [custom_mutators/libfuzzer/FuzzerTracePC.h](custom_mutators/libfuzzer/FuzzerTracePC.h)
- [custom_mutators/libfuzzer/Makefile](custom_mutators/libfuzzer/Makefile)
- [custom_mutators/libfuzzer/libfuzzer.cpp](custom_mutators/libfuzzer/libfuzzer.cpp)
- [custom_mutators/libprotobuf-mutator-example/Android.bp](custom_mutators/libprotobuf-mutator-example/Android.bp)
- [custom_mutators/libprotobuf-mutator-example/README.md](custom_mutators/libprotobuf-mutator-example/README.md)
- [custom_mutators/libprotobuf-mutator-example/lpm_aflpp_custom_mutator_input.cc](custom_mutators/libprotobuf-mutator-example/lpm_aflpp_custom_mutator_input.cc)
- [custom_mutators/libprotobuf-mutator-example/lpm_aflpp_custom_mutator_input.h](custom_mutators/libprotobuf-mutator-example/lpm_aflpp_custom_mutator_input.h)
- [custom_mutators/libprotobuf-mutator-example/test.proto](custom_mutators/libprotobuf-mutator-example/test.proto)
- [custom_mutators/libprotobuf-mutator-example/vuln.c](custom_mutators/libprotobuf-mutator-example/vuln.c)
- [custom_mutators/symcc/Makefile](custom_mutators/symcc/Makefile)
- [custom_mutators/symcc/README.md](custom_mutators/symcc/README.md)
- [custom_mutators/symcc/symcc.c](custom_mutators/symcc/symcc.c)
- [custom_mutators/symcc/test_examples/file_test.c](custom_mutators/symcc/test_examples/file_test.c)
- [custom_mutators/symcc/test_examples/stdin_test.c](custom_mutators/symcc/test_examples/stdin_test.c)
- [custom_mutators/symqemu/Makefile](custom_mutators/symqemu/Makefile)
- [custom_mutators/symqemu/README.md](custom_mutators/symqemu/README.md)
- [custom_mutators/symqemu/symqemu.c](custom_mutators/symqemu/symqemu.c)
- [frida_mode/test/unstable/unstable.c](frida_mode/test/unstable/unstable.c)
- [qemu_mode/libcompcov/README.md](qemu_mode/libcompcov/README.md)
- [utils/defork/defork.c](utils/defork/defork.c)
- [utils/persistent_mode/Makefile](utils/persistent_mode/Makefile)
- [utils/qemu_persistent_hook/test.c](utils/qemu_persistent_hook/test.c)

</details>



This page showcases example implementations of custom mutators included with AFL++ and demonstrates how the custom mutator API (see [Custom Mutator API]()) is used in practice. Each example illustrates different integration patterns and use cases, from symbolic execution to grammar-based fuzzing.

---

## TritonDSE: Symbolic Execution Integration

TritonDSE is a Python custom mutator that integrates dynamic symbolic execution (DSE) with AFL++. It uses the Triton symbolic execution framework to automatically solve path constraints and generate inputs that reach new program states.

### Implementation Overview

TritonDSE's integration relies on a feedback loop where AFL++ queue updates trigger symbolic exploration, and the resulting solved constraints are fed back into the AFL++ queue.

**TritonDSE Data Flow and Entity Mapping**

```mermaid
graph TB
    subgraph "AFL_FUZZ_SPACE [afl-fuzz C Core]"
        AFL_FUZZ["afl-fuzz"]
        AFL_STATE["afl_state_t"]
        QUEUE["Input Queue"]
    end
    
    subgraph "PYTHON_MUTATOR_SPACE [aflpp_tritondse.py]"
        INIT["init(seed)<br/>[custom_mutators/aflpp_tritondse/aflpp_tritondse.py:106-180]"]
        FUZZ_FN["fuzz(buf, add_buf, max_size)<br/>[custom_mutators/aflpp_tritondse/aflpp_tritondse.py:182-188]"]
        QUEUE_NEW["queue_new_entry(fn_new, fn_orig)<br/>[custom_mutators/aflpp_tritondse/aflpp_tritondse.py:191-212]"]
        PRE_EXEC["pre_exec_hook(se, state)<br/>[custom_mutators/aflpp_tritondse/aflpp_tritondse.py:29-51]"]
        
        subgraph "TRITONDSE_CLASSES [TritonDSE Library]"
            LOADER["CleLoader<br/>tritondse.CleLoader"]
            EXPLORATOR["SymbolicExplorator<br/>tritondse.SymbolicExplorator"]
            EXECUTOR["SymbolicExecutor<br/>tritondse.SymbolicExecutor"]
            SEED["Seed<br/>tritondse.Seed"]
        end
    end
    
    AFL_FUZZ -- "Calls" --> INIT
    AFL_FUZZ -- "Calls on New Seed" --> QUEUE_NEW
    AFL_FUZZ -- "Calls during Mutate" --> FUZZ_FN
    
    INIT -- "Loads Binary via AFL_CUSTOM_INFO_PROGRAM" --> LOADER
    INIT -- "Configures" --> EXPLORATOR
    
    QUEUE_NEW -- "Creates" --> SEED
    SEED -- "Adds to Worklist" --> EXPLORATOR
    
    FUZZ_FN -- "Triggers step()" --> EXPLORATOR
    EXPLORATOR -- "Spawns" --> EXECUTOR
    EXECUTOR -- "Calls" --> PRE_EXEC
    
    PRE_EXEC -- "Writes New Inputs to out_path" --> QUEUE
```

### Key Implementation Details

*   **Initialization** [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:106-180](): The `init` function parses environment variables like `AFL_CUSTOM_INFO_PROGRAM` [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:115]() to load the target via `CleLoader`. It configures the `SymbolicExplorator` [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:176]() with a `PATH` coverage strategy [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:167]() and a specific `SeedFormat` [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:174]() depending on whether the input is provided via stdin or a file.
*   **Seed Synchronization** [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:191-212](): When AFL++ discovers a new test case, `queue_new_entry` is called. The mutator reads the file [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:195](), calculates its MD5 hash [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:197](), and adds it to the `SymbolicExplorator` worklist [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:208]() if it hasn't been processed.
*   **Result Generation** [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:29-51](): The `pre_exec_hook` (registered as a callback [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:178]()) intercepts the execution of a `SymbolicExecutor`. If the executor generates a new unique seed (path constraint solution), it is written to the output path `out_path` [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:36-45](), effectively making it available for AFL++ to import.

**Sources:** [custom_mutators/aflpp_tritondse/aflpp_tritondse.py:29-212](), [custom_mutators/aflpp_tritondse/README.md:1-22]()

---

## Concolic Execution: SymCC and SymQEMU

SymQEMU and SymCC integrate concolic execution to solve complex edge constraints (e.g., multi-byte magic value comparisons) that random mutation struggles to bypass.

### SymCC Integration
The SymCC mutator [custom_mutators/symcc/symcc.c:33-300]() is designed for source-available targets compiled with the SymCC LLVM pass.

**SymCC Mutator Architecture**

```mermaid
graph LR
    subgraph "AFL_PROCESS [afl-fuzz Process]"
        AFL["afl-fuzz"]
        MUT_INIT["afl_custom_init<br/>[custom_mutators/symcc/symcc.c:33-100]"]
        MUT_NEW["afl_custom_queue_new_entry<br/>[custom_mutators/symcc/symcc.c:104-237]"]
        MUT_FUZZ_COUNT["afl_custom_fuzz_count<br/>[custom_mutators/symcc/symcc.c:239-272]"]
        MUT_FUZZ["afl_custom_fuzz<br/>[custom_mutators/symcc/symcc.c:275-300]"]
    end

    subgraph "EXTERNAL_EXECUTION [External Concolic Run]"
        SYM_BIN["SymCC Binary<br/>(SYMCC_TARGET)"]
        TMP_DIR["SYMCC_OUTPUT_DIR/tmp"]
        OUT_DIR["SYMCC_OUTPUT_DIR"]
    end

    MUT_INIT -- "Sets SYMCC_OUTPUT_DIR" --> TMP_DIR
    MUT_NEW -- "fork/execvp(data->target)" --> SYM_BIN
    SYM_BIN -- "Solves Constraints, writes to" --> TMP_DIR
    MUT_NEW -- "scandir(tmp_dir), rename(source, destination)" --> OUT_DIR
    MUT_FUZZ_COUNT -- "scandir(out_dir)" --> OUT_DIR
    MUT_FUZZ -- "Reads files from" --> OUT_DIR
```

**Key Features:**
*   **On-Discovery Execution**: It uses `afl_custom_queue_new_entry` [custom_mutators/symcc/symcc.c:104-237]() to trigger concolic execution immediately when a new seed is found. It forks a process to run the `SYMCC_TARGET` binary [custom_mutators/symcc/symcc.c:229]().
*   **Output Harvesting**: SymCC outputs solutions to a temporary directory `tmp_dir` [custom_mutators/symcc/symcc.c:65](). The mutator renames these files into the final output directory using `scandir` [custom_mutators/symcc/symcc.c:178]() and `rename` [custom_mutators/symcc/symcc.c:192]() to avoid filename collisions.
*   **Fuzz Loop Integration**: `afl_custom_fuzz_count` [custom_mutators/symcc/symcc.c:239-272]() returns the number of generated files in the output directory, and `afl_custom_fuzz` [custom_mutators/symcc/symcc.c:275-300]() reads them one by one to present them as mutations to AFL++.

### SymQEMU Integration
SymQEMU [custom_mutators/symqemu/symqemu.c:1-315]() provides similar concolic execution for binary-only targets by wrapping `symqemu-x86_64`.

*   **Initialization**: Locates the `symqemu` binary in `PATH` [custom_mutators/symqemu/symqemu.c:57-69]() and sets up the output directory structure under the AFL++ output path [custom_mutators/symqemu/symqemu.c:92-100]().
*   **Execution Logic**: Unlike SymCC which hooks `queue_new_entry`, SymQEMU triggers execution inside `afl_custom_fuzz_count` [custom_mutators/symqemu/symqemu.c:211-315](). It skips items that are not favored or have already been fuzzed unless `SYMQEMU_ALL` is set [custom_mutators/symqemu/symqemu.c:213-218]().

**Sources:** [custom_mutators/symcc/symcc.c:33-300](), [custom_mutators/symcc/README.md:1-20](), [custom_mutators/symqemu/symqemu.c:15-315]()

---

## Grammar-Based Mutators

AFL++ provides several mutators for structured/text-based inputs that use grammars or tokens.

### Gramatron
Gramatron uses a Pushdown Automaton (PDA) to generate and mutate inputs based on a provided grammar JSON.

*   **PDA Construction**: The `create_pda` function [custom_mutators/gramatron/gramfuzz.c:35-124]() parses a JSON file containing the grammar's state transitions, terminals, and triggers using `cJSON_GetObjectItem` [custom_mutators/gramatron/gramfuzz.c:70]().
*   **Mutation Strategies**: It implements several grammar-aware mutations in `afl_custom_fuzz` [custom_mutators/gramatron/gramfuzz.c:186-257]():
    1.  **Random Mutation**: `performRandomMutation` [custom_mutators/gramatron/gramfuzz.c:207]() on the PDA walk.
    2.  **Recursive Mutation**: `doMult` [custom_mutators/gramatron/gramfuzz.c:214]() for repeating recursive grammar features.
    3.  **Splice Mutation**: `performSpliceOne` [custom_mutators/gramatron/gramfuzz.c:230]() which combines the current walk with a walk from another queue entry.

**Sources:** [custom_mutators/gramatron/gramfuzz.c:35-257](), [custom_mutators/gramatron/build_gramatron_mutator.sh:1-121]()

### Autotokens
Autotokens is a "grammar fuzzer without a grammar," designed specifically for text-based inputs [custom_mutators/autotokens/README:5-6]().

*   **Token Learning**: It learns tokens from the `-x` dictionary, `CMPLOG` data, or by analyzing the seeds in the queue [custom_mutators/autotokens/autotokens.cpp:35](), [custom_mutators/autotokens/autotokens.cpp:113-218]().
*   **Heuristic Disabling**: If the seeds are not ASCII-based (determined in `first_run` [custom_mutators/autotokens/autotokens.cpp:113-177]()), the module can automatically disable itself to save performance [custom_mutators/autotokens/autotokens.cpp:64](), [custom_mutators/autotokens/autotokens.cpp:212]().
*   **Mutation Engine**: It performs mutations in `afl_custom_fuzz` [custom_mutators/autotokens/autotokens.cpp:257-290]() by identifying "structures" (tokens and whitespace) and replacing them with other known tokens or random whitespace strings.

**Sources:** [custom_mutators/autotokens/autotokens.cpp:35-290](), [custom_mutators/autotokens/README:5-6]()

### AFL++ Grammar Mutator
The AFL++ Grammar Mutator is a project integrated as a submodule. Its build script [custom_mutators/grammar_mutator/build_grammar_mutator.sh:1-141]() handles cloning the repository [custom_mutators/grammar_mutator/build_grammar_mutator.sh:116]() and setting up the environment for building using ANTLR [custom_mutators/grammar_mutator/build_grammar_mutator.sh:131]().

**Sources:** [custom_mutators/grammar_mutator/build_grammar_mutator.sh:1-141]()

### ATNwalk
ATNwalk acts as a client to an external grammar server.
*   **IPC**: It communicates via a Unix domain socket defined by `SOCKET_NAME` ("./atnwalk.socket") [custom_mutators/atnwalk/atnwalk.c:12]().
*   **Control Protocol**: It sends control bits like `SERVER_MUTATE_BIT` [custom_mutators/atnwalk/atnwalk.c:28]() or `SERVER_CROSSOVER_BIT` [custom_mutators/atnwalk/atnwalk.c:27]() to request specific mutation types from the grammar server.

**Sources:** [custom_mutators/atnwalk/atnwalk.c:12-240]()

---

## External Engine and Library Integrations

AFL++ can leverage the mutation engines of other fuzzers or specialized libraries like Protocol Buffers.

### Honggfuzz Mutator
This mutator brings Honggfuzz's mutation engine into AFL++.
*   **Mangle Core**: It uses Honggfuzz's `mangle_mangle()` logic. The `mangle_Bytes` [custom_mutators/honggfuzz/mangle.c:227-244]() and `mangle_ByteRepeat` [custom_mutators/honggfuzz/mangle.c:246-260]() functions demonstrate the low-level byte manipulation strategies.
*   **Integration**: The `afl_custom_fuzz` wrapper in `honggfuzz.c` provides the bridge between the AFL++ buffer and the Honggfuzz `run_t` structure.

**Sources:** [custom_mutators/honggfuzz/mangle.c:227-260](), [custom_mutators/honggfuzz/honggfuzz.c:1-100]()

### libprotobuf-mutator (LPM) Example
The LPM example demonstrates how to fuzz targets that expect structured Protocol Buffer data.

*   **LPM Custom Mutator**: Defines the `afl_custom_fuzz` function which uses `libprotobuf-mutator` to mutate a protobuf object [custom_mutators/libprotobuf-mutator-example/lpm_aflpp_custom_mutator_input.cc:1-100]().
*   **Post-Processing**: `afl_custom_post_process` is used to serialize the mutated protobuf into the specific format that the target application expects.

**Sources:** [custom_mutators/libprotobuf-mutator-example/lpm_aflpp_custom_mutator_input.cc:1-100](), [custom_mutators/libprotobuf-mutator-example/lpm_aflpp_custom_mutator_input.h:1-10]()

---

## Summary of Integration Strategies

| Strategy | Mutator Example | Primary API Hook | Key Files |
| :--- | :--- | :--- | :--- |
| **Symbolic Execution** | TritonDSE | `queue_new_entry` | `aflpp_tritondse/aflpp_tritondse.py` |
| **Concolic Execution** | SymCC / SymQEMU | `queue_new_entry` / `fuzz_count` | `symcc/symcc.c`, `symqemu/symqemu.c` |
| **Grammar PDA** | Gramatron | `afl_custom_fuzz` | `gramatron/gramfuzz.c` |
| **Token Learning** | Autotokens | `afl_custom_fuzz` | `autotokens/autotokens.cpp` |
| **Socket IPC** | ATNwalk | `afl_custom_fuzz` | `atnwalk/atnwalk.c` |
| **Engine Wrapping** | Honggfuzz | `afl_custom_fuzz` | `honggfuzz/mangle.c` |

**Sources:** [custom_mutators/autotokens/autotokens.cpp:1-290](), [custom_mutators/symcc/symcc.c:1-300](), [custom_mutators/symqemu/symqemu.c:1-315](), [custom_mutators/atnwalk/atnwalk.c:1-240]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/common.h](include/common.h)
- [include/forkserver.h](include/forkserver.h)
- [src/afl-analyze.c](src/afl-analyze.c)
- [src/afl-common.c](src/afl-common.c)
- [src/afl-forkserver.c](src/afl-forkserver.c)
- [src/afl-showmap.c](src/afl-showmap.c)
- [src/afl-tmin.c](src/afl-tmin.c)
- [unicorn_mode/README.md](unicorn_mode/README.md)
- [unicorn_mode/samples/c/COMPILE.md](unicorn_mode/samples/c/COMPILE.md)
- [unicorn_mode/samples/persistent/COMPILE.md](unicorn_mode/samples/persistent/COMPILE.md)
- [unicorn_mode/samples/speedtest/README.md](unicorn_mode/samples/speedtest/README.md)
- [unicorn_mode/samples/speedtest/c/harness.c](unicorn_mode/samples/speedtest/c/harness.c)
- [utils/README.md](utils/README.md)
- [utils/afl_network_proxy/README.md](utils/afl_network_proxy/README.md)
- [utils/afl_untracer/README.md](utils/afl_untracer/README.md)
- [utils/aflpp_driver/README.md](utils/aflpp_driver/README.md)
- [utils/autodict_ql/readme.md](utils/autodict_ql/readme.md)
- [utils/mutation_chain/mutation_chain.py](utils/mutation_chain/mutation_chain.py)
- [utils/qbdi_mode/README.md](utils/qbdi_mode/README.md)

</details>



This page documents AFL++'s utility programs that support corpus management, coverage analysis, testing, and system configuration. These tools complement the main fuzzer by helping prepare inputs, analyze coverage data, and minimize test cases.

For information about the core fuzzing engine, see [Core Fuzzing Engine](#3). For build and installation procedures, see [Build System and Installation](#1.2).

---

## Overview

AFL++ provides several standalone utilities that assist with various aspects of fuzzing campaigns. These are defined as core programs in the main build system:

| Utility | Purpose | Input | Output |
|---------|---------|-------|--------|
| `afl-showmap` | Display coverage bitmap | Test case(s) | Coverage map, edge counts |
| `afl-tmin` | Minimize test cases | Single test case | Minimized test case |
| `afl-cmin` | Minimize corpus | Corpus directory | Minimized corpus |
| `afl-analyze` | Analyze input structure | Test case | Structural analysis report |
| `afl-plot` | Performance visualization | Fuzzer stats | Gnuplot graphs |
| `afl-whatsup` | Campaign monitoring | Sync directory | Status summary |

All utilities share common infrastructure with the main fuzzer, including the forkserver mechanism and coverage tracking. They use the same `afl_forkserver_t` structure [include/forkserver.h:107-186]() and execution primitives.

**Sources**: [src/afl-showmap.c:25-32](), [src/afl-tmin.c:25-30](), [src/afl-analyze.c:22-27](), [include/forkserver.h:107-186]()

---

## [Corpus Management Tools](#6.1)

Corpus management is essential for maintaining a high-performance fuzzing campaign by ensuring the input set is both diverse and compact.

### afl-cmin: Corpus Minimization
`afl-cmin` reduces a large collection of test cases to the smallest subset that maintains the same edge coverage. It implements a greedy tuple-coverage algorithm. AFL++ provides multiple versions including a C implementation, a bash script (`afl-cmin.bash`), and a Python variant [utils/README.md:71-72](). For details, see [Corpus Management Tools](#6.1).

### afl-tmin: Test Case Minimization
`afl-tmin` focuses on reducing the size of a *single* test case [src/afl-tmin.c:25-30](). It uses a multi-stage process:
1. **Block normalization**: Replacing data with zeros.
2. **Block deletion**: Removing chunks of data, governed by `del_len_limit` [src/afl-tmin.c:112-112]().
3. **Alphabet minimization**: Reducing the variety of byte values.

It utilizes a dedicated `afl_forkserver_t` instance [src/afl-tmin.c:116]() to execute the target and compare coverage via `orig_cksum` [src/afl-tmin.c:101](). For details, see [Corpus Management Tools](#6.1).

### OptiMin
`OptiMin` provides advanced MaxSAT-based minimization as an alternative to the greedy approach used in `afl-cmin`. It aims for a more optimal global minimum for the corpus. For details, see [Corpus Management Tools](#6.1).

**Sources**: [src/afl-tmin.c:25-30](), [src/afl-tmin.c:101-116](), [utils/README.md:71-73]()

---

## [Coverage and Analysis Tools](#6.2)

These tools help developers understand how a target program processes inputs and how well the fuzzer is exploring the code.

### afl-showmap
`afl-showmap` runs a target and outputs the coverage bitmap [src/afl-showmap.c:25-27](). It supports a `streaming_mode` where it acts as a coverage proxy [src/afl-showmap.c:117-117](). It uses `classify_counts` to map edge hits to human-friendly buckets (1, 2, 4, 8, etc.) via `count_class_human` or `count_class_binary` [src/afl-showmap.c:134-154](). For details, see [Coverage and Analysis Tools](#6.2).

### afl-analyze
`afl-analyze` takes an input file and performs "walking byte" adjustments [src/afl-analyze.c:22-24](). By observing how path checksums change when specific bytes are modified, it classifies bytes into categories like `RESP_NONE` (no-op), `RESP_LEN` (length field), or `RESP_CKSUM` (checksum) [src/afl-analyze.c:88-96](). For details, see [Coverage and Analysis Tools](#6.2).

### afl-plot
`afl-plot` generates progress graphs from the performance metrics (like `plot_file`) tracked by the fuzzer [include/forkserver.h:137-138](). For details, see [Coverage and Analysis Tools](#6.2).

### Autodict-QL
`Autodict-QL` is a CodeQL-based plugin for generating dictionaries from source code [utils/autodict_ql/readme.md:5-9](). It uses scripts like `strcmp-str.ql` and `memcmp-str.ql` to extract tokens that can be passed to AFL++ via the `-x` flag [utils/autodict_ql/readme.md:32-45]().

**Sources**: [src/afl-showmap.c:117-117](), [src/afl-analyze.c:88-96](), [include/forkserver.h:137-138](), [utils/autodict_ql/readme.md:1-45]()

---

## [System Configuration Utilities](#6.3)

These utilities assist in preparing the system for optimal fuzzing performance and monitoring ongoing campaigns.

### afl-system-config
This shell script tunes the kernel for high-performance fuzzing. It handles `core_pattern` settings, CPU scaling governors, and ASLR configuration to ensure stable and fast execution. For details, see [System Configuration Utilities](#6.3).

### afl-persistent-config
This script makes permanent configuration changes, such as modifying kernel parameters via `/etc/sysctl.d/99-fuzzing.conf` or adjusting boot options to disable security mitigations. For details, see [System Configuration Utilities](#6.3).

### afl-gotcpu
This utility checks core availability and identifies if the system is oversubscribed, preventing performance degradation from CPU contention. For details, see [System Configuration Utilities](#6.3).

### afl-whatsup
This tool monitors the status of parallel fuzzing campaigns by scanning the output synchronization directories and summarizing the progress of all fuzzer instances. For details, see [System Configuration Utilities](#6.3).

**Sources**: [src/afl-common.c:83-179](), [utils/README.md:1-77]()

---

## [LibFuzzer Compatibility and aflpp_driver](#6.4)

AFL++ provides a bridge for targets written for LibFuzzer and network-based targets, allowing them to be fuzzed with AFL++.

### aflpp_driver
The `aflpp_driver` allows AFL++ to fuzz targets that use the `LLVMFuzzerTestOneInput` interface [utils/aflpp_driver/README.md:5-6](). It provides compatibility with AFL++'s shared-memory test case passing and persistent mode. For details, see [LibFuzzer Compatibility and aflpp_driver](#6.4).

### Binary Drivers and Proxies
- **aflpp_qemu_driver**: Used for binary-only `LLVMFuzzerTestOneInput` targets running in QEMU mode [utils/aflpp_driver/README.md:23-31](). For details, see [LibFuzzer Compatibility and aflpp_driver](#6.4).
- **afl_network_proxy**: Allows fuzzing network-based targets by proxying communication between `afl-fuzz` and `afl-network-server` [utils/README.md:8-9](). For details, see [LibFuzzer Compatibility and aflpp_driver](#6.4).
- **afl_proxy**: A skeleton file for custom coverage gathering, such as via hardware debuggers [utils/README.md:14-17](). For details, see [LibFuzzer Compatibility and aflpp_driver](#6.4).
- **afl-untracer**: Designed for binary-only library fuzzing, offering faster execution than QEMU mode but with potentially less coverage [utils/README.md:18-19](). For details, see [LibFuzzer Compatibility and aflpp_driver](#6.4).
- **qbdi_mode**: Provides QBDI-based binary-only instrumentation for Android native libraries [utils/qbdi_mode/README.md:1-12](). For details, see [LibFuzzer Compatibility and aflpp_driver](#6.4).
- **unicorn_mode**: Allows fuzzing anything that can be emulated in Unicorn, obtaining instrumentation for closed-source snippets [unicorn_mode/README.md:13-20](). For details, see [LibFuzzer Compatibility and aflpp_driver](#6.4).

**Sources**: [utils/aflpp_driver/README.md:1-43](), [utils/README.md:1-77](), [utils/qbdi_mode/README.md:1-12](), [unicorn_mode/README.md:1-20]()

---

## Architecture and Data Flow

The following diagram illustrates how these utilities interact with the instrumented target via the common `afl_forkserver_t` interface.

```mermaid
graph TB
    subgraph "Utility_Space"
        Showmap["afl-showmap.c"]
        Tmin["afl-tmin.c"]
        Analyze["afl-analyze.c"]
        AflCmin["afl-cmin"]
        AflPlot["afl-plot"]
        AflWhatsup["afl-whatsup"]
        AflppDriver["aflpp_driver"]
        AflppQemuDriver["aflpp_qemu_driver"]
        AflNetworkProxy["afl_network_proxy"]
        AflProxy["afl_proxy"]
        AflUntracer["afl-untracer"]
        QbdiMode["qbdi_mode"]
        AutodictQL["autodict-ql.py"]
        UnicornMode["unicorn_mode"]
    end
    
    subgraph "Core_Entity_Space"
        FSRV["afl_forkserver_t (include/forkserver.h)"]
        SHM["sharedmem_t (trace_bits)"]
        Common["afl-common.c"]
        AflFuzz["afl-fuzz"]
    end
    
    subgraph "Target_Execution"
        Binary["Instrumented Target"]
        Fork["__afl_start_forkserver"]
        LLVMFuzzerTestOneInput["LLVMFuzzerTestOneInput()"]
        UnicornCore["uc.afl_fuzz()"]
    end
    
    Showmap -- "initializes" --> FSRV
    Tmin -- "initializes" --> FSRV
    Analyze -- "initializes" --> FSRV
    AflCmin -- "uses" --> FSRV
    AflPlot -- "reads" --> AflFuzz
    AflWhatsup -- "monitors" --> AflFuzz
    AflppDriver -- "wraps" --> LLVMFuzzerTestOneInput
    AflppQemuDriver -- "wraps" --> LLVMFuzzerTestOneInput
    AflNetworkProxy -- "proxies" --> Binary
    AflProxy -- "custom coverage" --> Binary
    AflUntracer -- "fuzzes" --> Binary
    QbdiMode -- "instruments" --> Binary
    AutodictQL -- "extracts tokens" --> Binary
    UnicornMode -- "emulates" --> UnicornCore
    
    FSRV -- "calls" --> Binary
    Binary -- "starts" --> Fork
    Fork -- "updates" --> SHM
    SHM -- "read_by" --> Showmap
    SHM -- "read_by" --> Tmin
    SHM -- "read_by" --> Analyze
    
    Common -- "checks signatures" --> Binary
```

**Diagram: Utility Integration with Core Entities**

**Sources**: [src/afl-showmap.c:120](), [src/afl-tmin.c:116](), [src/afl-analyze.c:84](), [include/forkserver.h:107-186](), [utils/aflpp_driver/README.md:5-6](), [utils/aflpp_driver/README.md:27-31](), [utils/qbdi_mode/README.md:1-12](), [utils/autodict_ql/readme.md:114-118](), [unicorn_mode/README.md:58-61]()

### System Interaction Diagram

This diagram shows how system-level configuration utilities map high-level performance goals to code-level parameters and kernel interfaces.

```mermaid
graph LR
    subgraph "Natural_Language_Concepts"
        Perf["High Performance Fuzzing"]
        Sec["Security vs Speed Tradeoff"]
        CoreAvail["CPU Core Availability"]
        CampaignMonitor["Fuzzing Campaign Monitoring"]
    end
    
    subgraph "Code_Entity_Space"
        CP["kernel.core_pattern"]
        ASLR["kernel.randomize_va_space"]
        Gov["scaling_governor"]
        SanDefaults["set_sanitizer_defaults()"]
        SyncDir["sync_fuzzers() directory"]
        CheckSigs["check_binary_signatures()"]
    end
    
    subgraph "OS_Interface"
        Sysctl["sysctl -w"]
        ProcFS["/proc/sys/kernel/"]
        Envs["setenv()"]
        Filesystem["File System Operations"]
    end
    
    Perf --> CP
    Perf --> Gov
    Sec --> ASLR
    Perf --> SanDefaults
    CampaignMonitor --> SyncDir
    
    CP --> Sysctl
    ASLR --> Sysctl
    SanDefaults --> Envs
    SyncDir --> Filesystem
    CheckSigs --> Envs
    
    AflSystemConfig["afl-system-config"] -- "modifies" --> CP
    AflSystemConfig -- "modifies" --> Gov
    AflSystemConfig -- "modifies" --> ASLR
    AflPersistentConfig["afl-persistent-config"] -- "persists" --> Sysctl
    AflGotcpu["afl-gotcpu"] -- "reads" --> ProcFS
    AflWhatsup["afl-whatsup"] -- "reads" --> Filesystem
```

**Diagram: System Configuration Mapping**

**Sources**: [src/afl-common.c:83-179](), [src/afl-common.c:181-235]()

---

## Common Infrastructure Reference

Utilities leverage shared logic from `afl-common.c` and `afl-forkserver.c`:

| Function | Purpose | File |
|----------|---------|------|
| `afl_fsrv_run_target` | Primary execution wrapper for targets | `src/afl-forkserver.c` |
| `check_binary_signatures` | Detects persistent/deferred mode in binaries | `src/afl-common.c:181-235` |
| `set_sanitizer_defaults` | Configures ASAN/MSAN/UBSAN for fuzzing | `src/afl-common.c:83-179` |
| `detect_file_args` | Handles `@@` substitution in command lines | `src/afl-common.c:237-263` |

**Sources**: [src/afl-common.c:83-263](), [src/afl-forkserver.c:1-202]()

---

# Page: Corpus Management Tools

# Corpus Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [afl-cmin.awk](afl-cmin.awk)
- [afl-cmin.bash](afl-cmin.bash)
- [afl-cmin.py](afl-cmin.py)
- [afl-health](afl-health)
- [dictionaries/README.md](dictionaries/README.md)
- [dictionaries/regexp.dict](dictionaries/regexp.dict)
- [include/common.h](include/common.h)
- [include/forkserver.h](include/forkserver.h)
- [src/afl-analyze.c](src/afl-analyze.c)
- [src/afl-cmin.c](src/afl-cmin.c)
- [src/afl-common.c](src/afl-common.c)
- [src/afl-forkserver.c](src/afl-forkserver.c)
- [src/afl-showmap.c](src/afl-showmap.c)
- [src/afl-tmin.c](src/afl-tmin.c)
- [testcases/README.md](testcases/README.md)
- [utils/libdislocator/README.md](utils/libdislocator/README.md)
- [utils/libtokencap/README.md](utils/libtokencap/README.md)

</details>



This page documents AFL++'s utilities for managing and optimizing test case corpora. These tools help reduce storage requirements, improve fuzzing efficiency, and identify the minimal set of inputs needed to achieve comprehensive coverage.

## Overview

AFL++ provides three primary corpus management tools:

| Tool | Purpose | Typical Use Case |
|------|---------|------------------|
| `afl-cmin` | Corpus minimization | Reduce a corpus to minimal set covering same edges |
| `afl-tmin` | Test case minimization | Shrink individual files while preserving behavior |
| `afl-showmap` | Coverage mapping | Visualize coverage for analysis or use by other tools |

These tools share the same forkserver infrastructure used by `afl-fuzz`, ensuring consistent instrumentation and execution semantics. All three support multiple instrumentation modes (LLVM, QEMU, Frida, Unicorn, Nyx) and can work with both compile-time and binary-only instrumented targets.

**Sources:** [src/afl-cmin.c:1-18](), [src/afl-tmin.c:1-30](), [src/afl-showmap.c:1-32]()

## afl-cmin: Corpus Minimization

### Purpose and Algorithm

`afl-cmin` solves the set cover problem: given a corpus of test cases and their coverage maps, find the minimal subset that collectively covers all edges seen in the original corpus. This reduces disk usage and speeds up future fuzzing campaigns by eliminating functionally redundant inputs.

The tool implements a greedy set cover algorithm:
1. Collect all test cases and their coverage.
2. Iteratively select the test case covering the most uncovered edges.
3. Mark those edges as covered and repeat until all edges are covered.
4. Output only the selected test cases.

### Implementation Variants

AFL++ provides several implementations with different trade-offs:

| Implementation | Performance | Dependencies | Parallel Execution |
|----------------|-------------|--------------|-------------------|
| `afl-cmin.py` (Python) | Good | Python 3 | Yes (multiprocessing) |
| `afl-cmin.bash` (Bash) | Moderate | Standard Unix tools | Yes (via -T flag) |
| `afl-cmin` (C) | Excellent | None | Yes (pthreads) |
| `afl-cmin.awk` (Awk) | Basic | Awk | Yes (via -T flag) |

The Python version [afl-cmin.py:1-38]() is highly maintainable and supports a `workers` argument for parallel processing [afl-cmin.py:209-214](). The C implementation [src/afl-cmin.c:20-56]() provides the best performance for very large corpora using a sophisticated shared-memory queue system [src/afl-cmin.c:211-218]().

**Sources:** [afl-cmin.py:1-229](), [afl-cmin.bash:1-166](), [src/afl-cmin.c:1-112](), [afl-cmin.awk:1-145]()

### Core Data Structures and Logic Flow

**Diagram: afl-cmin.c Logic Flow**
```mermaid
graph TB
    subgraph "Corpus Collection Phase"
        "InputDirs"["Input Directories<br/>(multiple supported)"]
        "FileScanner"["File Scanner<br/>queue_add()"]
        "FileList"["cmin_file_t Array<br/>files[]"]
        
        "InputDirs" --> "FileScanner"
        "FileScanner" --> "FileList"
    end
    
    subgraph "Coverage Mapping Phase"
        "FileList" --> "Workers"["Worker Threads<br/>exec_worker()"]
        "Workers" --> "Showmap"["afl-showmap logic<br/>via afl_forkserver_t"]
        "Showmap" --> "TraceBits"["Coverage Bitmaps<br/>trace_bits"]
        "TraceBits" --> "DetectionMap"["Detection Map<br/>DETECTION_MAP_SIZE"]
    end
    
    subgraph "Set Cover Phase"
        "DetectionMap" --> "SetCover"["Greedy Set Cover<br/>find_minimal_set()"]
        "SetCover" --> "Dedup"["Deduplication<br/>(SHA1-based)"]
        "Dedup" --> "Output"["Output Directory<br/>out_dir"]
    end
    
    subgraph "Optional Crash Processing"
        "Workers" --> "CrashDetect"["Crash Detection"]
        "CrashDetect" --> "CrashDir"["Crash Directory<br/>crash_dir"]
    end
```

**Sources:** [src/afl-cmin.c:67-75](), [src/afl-cmin.c:130-151](), [src/afl-cmin.c:206-210](), [src/afl-cmin.c:61-61]()

### Key Configuration Options

The C implementation uses the following command-line options [src/afl-cmin.c:84-115]():

- `-i dir`: Input directory (can be specified multiple times) [src/afl-cmin.c:77]().
- `-o dir`: Output directory for minimized corpus [src/afl-cmin.c:79]().
- `-T workers`: Number of parallel execution workers [src/afl-cmin.c:89]().
- `-e`: Edge-only mode (ignore hit counts, faster) [src/afl-cmin.c:97]().
- `-C`: Keep only crashes [src/afl-cmin.c:95]().
- `-A`: Allow any termination status (crashes and timeouts) [src/afl-cmin.c:96]().
- `--crash-dir dir`: Move crashes to separate directory [src/afl-cmin.c:80]().
- `--no-dedup`: Skip SHA1-based deduplication [src/afl-cmin.c:98]().
- `--as_queue`: Output files with queue naming format [src/afl-cmin.c:99]().

**Sources:** [src/afl-cmin.c:77-115](), [afl-cmin.py:110-229]()

### Parallel Execution Architecture

The C implementation uses a producer-consumer pattern with a custom shared memory queue `cmin_queue_t` [src/afl-cmin.c:193-204]() for parallel corpus processing:

**Diagram: Parallel Worker Coordination**
```mermaid
graph LR
    subgraph "Collection Thread Pool"
        "DirQueue"["Directory Queue<br/>dir_queue_item_t"]
        "Collector1"["Collector Thread 1<br/>collect_worker()"]
        "Collector2"["Collector Thread 2"]
        
        "DirQueue" --> "Collector1"
        "DirQueue" --> "Collector2"
    end
    
    subgraph "Shared State"
        "FilesArray"["cmin_file_t **files"]
        "FilesMutex"["files_mutex"]
        
        "Collector1" --> "FilesMutex"
        "Collector2" --> "FilesMutex"
        "FilesMutex" --> "FilesArray"
    end
    
    subgraph "Execution Workers"
        "CminQueue"["cmin_queue_t<br/>(Shared Mem Queue)"]
        "ExecWorker1"["Exec Worker 1<br/>exec_worker()"]
        "ExecWorker2"["Exec Worker 2"]
        
        "FilesArray" --> "CminQueue"
        "CminQueue" --> "ExecWorker1"
        "CminQueue" --> "ExecWorker2"
    end
    
    subgraph "Target Execution"
        "Fsrv1"["afl_forkserver_t"]
        "Fsrv2"["afl_forkserver_t"]
        
        "ExecWorker1" --> "Fsrv1"
        "ExecWorker2" --> "Fsrv2"
    end
```

**Sources:** [src/afl-cmin.c:118-123](), [src/afl-cmin.c:130-151](), [src/afl-cmin.c:193-210]()

### Deduplication Strategy

Before running the set cover algorithm, `afl-cmin` can optionally deduplicate files based on SHA1 hashes [src/afl-cmin.c:72](). This is particularly useful for large corpora where many files may be bit-identical:

1. Calculate SHA1 for each file during collection [src/afl-cmin.c:72]().
2. Store hash in `cmin_file_t->sha1` field [src/afl-cmin.c:72]().
3. During set cover, skip files with duplicate hashes if `no_dedup` is false [src/afl-cmin.c:98]().

The Python implementation uses similar logic via the `hashlib` module [afl-cmin.py:24-25]().

**Sources:** [src/afl-cmin.c:67-75](), [afl-cmin.py:221-224]()

## afl-tmin: Test Case Minimization

### Purpose and Algorithm

`afl-tmin` minimizes individual test cases by removing bytes while preserving the original behavior (crash or coverage signature). This is useful for creating minimal crash reproducers and reducing corpus disk usage.

The minimization algorithm operates in multiple passes [src/afl-tmin.c:25-28]():

1.  **Block Normalization**: Replace blocks with '0' bytes.
2.  **Block Deletion**: Remove blocks of decreasing size.
3.  **Alphabet Minimization**: Reduce character set diversity.
4.  **Character Minimization**: Try removing individual characters.

The minimum block deletion length can be configured via `del_len_limit` [src/afl-tmin.c:112]().

### Execution Flow

**Diagram: afl-tmin Execution Pipeline**
```mermaid
graph TD
    "Start"["Read Input File<br/>read_initial_file()"]
    "InitFsrv"["Initialize Forkserver<br/>afl_fsrv_start()"]
    "FirstRun"["First Execution<br/>analyze_run_target()"]
    "DetectMode"["Detect Mode<br/>(crash_mode / hang_mode)"]
    
    "Start" --> "InitFsrv"
    "InitFsrv" --> "FirstRun"
    "FirstRun" --> "DetectMode"
    
    subgraph "Optional: Custom Mutator Trimming"
        "CustomTrim"["Custom Trimmer<br/>setup_custom_mutators()"]
        "TrimLoop"["Trim Loop<br/>afl_custom_trim()"]
        "TestTrim"["Test Trimmed Case"]
        "AcceptTrim"["Accept if Success<br/>afl_custom_post_trim()"]
        
        "DetectMode" --> "CustomTrim"
        "CustomTrim" --> "TrimLoop"
        "TrimLoop" --> "TestTrim"
        "TestTrim" --> "AcceptTrim"
        "AcceptTrim" --> "TrimLoop"
    end
    
    subgraph "Built-in Minimization Stages"
        "BlockNorm"["Stage 0: Block Normalization<br/>count_class_lookup[]"]
        "BlockDel"["Stage 1: Block Deletion<br/>del_len_limit"]
        "AlphaMini"["Stage 2: Alphabet Minimization"]
        "CharMini"["Stage 3: Character Minimization"]
        
        "AcceptTrim" --> "BlockNorm"
        "DetectMode" --> "BlockNorm"
        "BlockNorm" --> "BlockDel"
        "BlockDel" --> "AlphaMini"
        "AlphaMini" --> "CharMini"
    end
    
    "WriteOutput"["Write Minimized File"]
    "CharMini" --> "WriteOutput"
```

**Sources:** [src/afl-tmin.c:25-28](), [src/afl-tmin.c:81-85](), [src/afl-tmin.c:112](), [src/afl-tmin.c:127-139]()

### Custom Mutator Integration

`afl-tmin` supports custom mutators with trimming capabilities [src/afl-tmin.c:81-85]():

- `load_custom_mutator`: Loads external mutator libraries [src/afl-tmin.c:82]().
- `afl_custom_trim`: Perform one trim iteration.
- `afl_custom_post_trim`: Report result and get next step.

This allows grammar-aware or structure-aware minimization for complex file formats.

**Sources:** [src/afl-tmin.c:69-85](), [src/afl-tmin.c:285-291]()

## afl-showmap: Coverage Mapping

### Purpose

`afl-showmap` executes the target binary with a specific input and displays the resulting coverage bitmap. It serves as a building block for `afl-cmin` and `afl-tmin` and a debugging tool for understanding coverage.

**Sources:** [src/afl-showmap.c:25-30]()

### Coverage Classification

`afl-showmap` classifies hit counts into buckets using `count_class_human` or `count_class_binary` [src/afl-showmap.c:134-154]():

```c
static const u8 count_class_human[256] = {
    [0] = 0, [1] = 1, [2] = 2, [3] = 3,
    [4 ... 7] = 4, [8 ... 15] = 5, [16 ... 31] = 6, [32 ... 127] = 7,
    [128 ... 255] = 8
};
```

The `-e` flag enables `edges_only` mode [src/afl-showmap.c:100](), which treats all non-zero hit counts as 1 [src/afl-showmap.c:202-230]().

**Sources:** [src/afl-showmap.c:134-154](), [src/afl-showmap.c:202-230]()

## Shared Infrastructure

### Forkserver Architecture

All corpus management tools use the same forkserver mechanism defined in `afl_forkserver_t` [include/forkserver.h:107-252]():

**Diagram: Forkserver Protocol Coordination**
```mermaid
graph TB
    subgraph "Tool Process"
        "Tool"["afl-cmin / afl-tmin<br/>afl-showmap"]
        "FsrvStruct"["afl_forkserver_t<br/>fsrv"]
        "CtlPipe"["Control Pipe<br/>fsrv_ctl_fd"]
        "StPipe"["Status Pipe<br/>fsrv_st_fd"]
        "ShmBitmap"["Shared Memory<br/>trace_bits"]
        
        "Tool" --> "FsrvStruct"
        "FsrvStruct" --> "CtlPipe"
        "FsrvStruct" --> "StPipe"
        "FsrvStruct" --> "ShmBitmap"
    end
    
    subgraph "Forkserver Process"
        "FsrvMain"["Forkserver Loop"]
        "WaitCmd"["Wait for Command"]
        "ForkChild"["fork()"]
        "SendPID"["Send Child PID"]
        "WaitChild"["waitpid()"]
        "SendStatus"["Send Exit Status"]
        
        "FsrvMain" --> "WaitCmd"
        "WaitCmd" --> "ForkChild"
        "ForkChild" --> "SendPID"
        "SendPID" --> "WaitChild"
        "WaitChild" --> "SendStatus"
        "SendStatus" --> "WaitCmd"
    end
    
    "CtlPipe" -.->|"Command"| "WaitCmd"
    "SendPID" -.->|"PID"| "StPipe"
    "SendStatus" -.->|"Status"| "StPipe"
    "ForkChild" -.->|"Creates"| "TargetMain"["Target Process"]
```

**Sources:** [include/forkserver.h:107-252](), [src/afl-forkserver.c:1-30]()

### Common Configuration

All tools support the same execution control options [src/afl-common.c:48-55]():

| Option | Environment Variable | Description |
|--------|---------------------|-------------|
| `-m megs` | `AFL_MEM_LIMIT` | Memory limit for target process [src/afl-cmin.c:93]() |
| `-t msec` | `AFL_TIMEOUT` | Execution timeout in milliseconds [src/afl-cmin.c:94]() |
| `-Q` | `AFL_QEMU_MODE` | Use QEMU binary-only mode [src/afl-cmin.c:104]() |
| `-O` | `AFL_FRIDA_MODE` | Use FRIDA binary-only mode [src/afl-cmin.c:103]() |
| `-U` | `AFL_UNICORN_MODE` | Use Unicorn binary-only mode [src/afl-cmin.c:105]() |
| `-X` | `AFL_NYX_MODE` | Use Nyx snapshot fuzzing mode [src/afl-cmin.c:106]() |

**Sources:** [src/afl-common.c:48-55](), [src/afl-cmin.c:84-115](), [include/common.h:42-88]()

## OptiMin: Alternative MaxSAT-based Minimizer

While the standard `afl-cmin` uses a greedy algorithm, AFL++ research has introduced alternative approaches like MaxSAT-based minimization (referred to as OptiMin in community extensions) to find the absolute global minimum of a corpus. This is useful when the functional redundancy in the corpus is extremely high, and the greedy algorithm (which only guarantees a $(1 + \ln n)$ approximation) is insufficient.

The greedy logic in `afl-cmin` is essentially a heuristic for the NP-hard Set Cover problem. By modeling the problem as a MaxSAT instance—where clauses represent edges and variables represent test cases—solvers can find smaller corpora than the greedy approach.

**Sources:** [afl-cmin.bash:18-36](), [src/afl-cmin.c:16-18]()

---

# Page: Coverage and Analysis Tools

# Coverage and Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [afl-plot](afl-plot)
- [include/common.h](include/common.h)
- [include/forkserver.h](include/forkserver.h)
- [src/afl-analyze.c](src/afl-analyze.c)
- [src/afl-common.c](src/afl-common.c)
- [src/afl-forkserver.c](src/afl-forkserver.c)
- [src/afl-showmap.c](src/afl-showmap.c)
- [src/afl-tmin.c](src/afl-tmin.c)
- [test/test-int_cases.c](test/test-int_cases.c)
- [test/test-uint_cases.c](test/test-uint_cases.c)
- [unicorn_mode/helper_scripts/ida_context_loader.py](unicorn_mode/helper_scripts/ida_context_loader.py)
- [utils/autodict_ql/autodict-ql.py](utils/autodict_ql/autodict-ql.py)
- [utils/autodict_ql/build-codeql.sh](utils/autodict_ql/build-codeql.sh)
- [utils/autodict_ql/litan.py](utils/autodict_ql/litan.py)
- [utils/autodict_ql/memcmp-strings.py](utils/autodict_ql/memcmp-strings.py)
- [utils/autodict_ql/stan-strings.py](utils/autodict_ql/stan-strings.py)
- [utils/autodict_ql/strcmp-strings.py](utils/autodict_ql/strcmp-strings.py)
- [utils/autodict_ql/strncmp-strings.py](utils/autodict_ql/strncmp-strings.py)
- [utils/crash_triage/triage_crashes.sh](utils/crash_triage/triage_crashes.sh)

</details>



This page documents AFL++'s auxiliary tools for coverage visualization, input analysis, and performance monitoring. These tools help users understand coverage characteristics, analyze input structure, and monitor fuzzing campaigns. For corpus management tools like `afl-cmin` and `afl-tmin`, see [6.1 Corpus Management Tools](). For system configuration utilities, see [6.3 System Configuration Utilities]().

## Overview

AFL++ provides several standalone utilities that complement the main fuzzer:

| Tool | Purpose | Primary Use Case |
|------|---------|------------------|
| `afl-showmap` | Extract and visualize coverage maps | Corpus deduplication, coverage analysis, scripting |
| `afl-analyze` | Analyze input file structure | Understanding input format, debugging |
| `afl-plot` | Generate performance graphs | Campaign monitoring, reporting |
| `afl-whatsup` | Monitor parallel fuzzing instances | Multi-core fuzzing management |

These tools integrate with the forkserver infrastructure [src/afl-forkserver.c:26-27]() and share common execution logic with the main fuzzer, but operate independently to provide focused analysis capabilities.

Sources: [src/afl-showmap.c:25-32](), [src/afl-analyze.c:22-27]()

## afl-showmap Architecture

`afl-showmap` executes test cases and captures their coverage maps, providing detailed insight into which edges in the target program are executed. It serves as both a standalone analysis tool and as a backend for other utilities like `afl-cmin`.

### Core Execution Modes

```mermaid
graph TB
    subgraph "Input_Sources"
        SINGLE["Single_File<br/>-i_file"]
        DIR["Directory<br/>-i_dir"]
        FILELIST["File_List<br/>-I_list"]
        STDIN["Streaming_Mode<br/>-S_flag"]
    end
    
    subgraph "afl_showmap_Core"
        INIT["afl_state_t<br/>Initialize_state"]
        FSRV["afl_forkserver_t<br/>Start_forkserver"]
        
        subgraph "Execution_Paths"
            FORK["afl_fsrv_run_target<br/>Execute_with_forkserver"]
            STREAM["streaming_loop<br/>Protocol-based_I/O"]
        end
        
        CLASSIFY["classify_counts<br/>Normalize_coverage"]
    end
    
    subgraph "Output_Formats"
        TEXT["Text_Format<br/>edge:count_pairs"]
        BINARY["Binary_Map<br/>raw_bitmap"]
        STDOUT["Streaming_Output<br/>LV_protocol"]
    end
    
    SINGLE --> INIT
    DIR --> INIT
    FILELIST --> INIT
    STDIN --> STREAM
    
    INIT --> FSRV
    FSRV --> FORK
    
    FORK --> CLASSIFY
    STREAM --> CLASSIFY
    
    CLASSIFY --> TEXT
    CLASSIFY --> BINARY
    STREAM --> STDOUT
```

**Diagram: afl-showmap execution flow showing input sources, processing modes, and output formats**

The tool initializes an `afl_state_t` [src/afl-showmap.c:73]() and an `afl_forkserver_t` [src/afl-showmap.c:120]() to manage the target lifecycle. In streaming mode, it enters a loop reading length-prefixed data from `stdin` [src/afl-showmap.c:527-532]().

Sources: [src/afl-showmap.c:73-80](), [src/afl-showmap.c:117-120](), [src/afl-showmap.c:510-625]()

### Coverage Map Processing

The tool implements multiple classification strategies to normalize coverage data:

```mermaid
graph LR
    subgraph "Raw_Coverage"
        TRACE["trace_bits[]<br/>Raw_hit_counts"]
    end
    
    subgraph "Classification_Modes"
        EDGES["edges_only_mode<br/>Binary:_0_or_1"]
        HUMAN["Human-readable<br/>count_class_human"]
        BINARY_MODE["Binary_mode<br/>count_class_binary"]
        RAW["raw_instr_output<br/>No_normalization"]
    end
    
    subgraph "Output_Processing"
        CMIN["cmin_mode<br/>Format:_edge###count"]
        NORMAL["Normal_mode<br/>Format:_edge:count"]
        BIN["binary_mode<br/>Raw_bytes"]
    end
    
    TRACE --> EDGES
    TRACE --> HUMAN
    TRACE --> BINARY_MODE
    TRACE --> RAW
    
    EDGES --> CMIN
    HUMAN --> CMIN
    BINARY_MODE --> CMIN
    RAW --> CMIN
    
    EDGES --> NORMAL
    HUMAN --> NORMAL
    BINARY_MODE --> NORMAL
    RAW --> NORMAL
    
    EDGES --> BIN
    HUMAN --> BIN
    BINARY_MODE --> BIN
    RAW --> BIN
```

**Diagram: Coverage classification pipeline transforming raw hit counts to various output formats**

| Classification Mode | Bucket Values | Use Case |
|-------------------|---------------|----------|
| `edges_only` | `{0, 1}` | Edge coverage only, ignore frequency [src/afl-showmap.c:210-218]() |
| Human-readable | `{0, 1, 2, 3, 4, 5, 6, 7, 8}` | Visual inspection [src/afl-showmap.c:134-141]() |
| Binary mode | `{0, 1, 2, 4, 8, 16, 32, 64, 128}` | Corpus deduplication [src/afl-showmap.c:142-154]() |
| Raw output | Original hit counts | Debugging, special analysis [src/afl-showmap.c:219-228]() |

The classification logic is implemented in `classify_counts()` [src/afl-showmap.c:202-230]() using lookup tables `count_class_human` [src/afl-showmap.c:134-140]() and `count_class_binary` [src/afl-showmap.c:142-154]().

Sources: [src/afl-showmap.c:134-154](), [src/afl-showmap.c:202-230](), [src/afl-showmap.c:99-103]()

### Streaming Mode Protocol

Streaming mode (`-S` flag) enables `afl-showmap` to act as a coverage proxy via `stdin` and `stdout`.

**Protocol Specification:**

```
Input:  [u32 length][u8 data[length]]  (length=0 signals EOF)
Output: [u16 status][u32 edge_count][(u32 edge_idx, u8 hit_ctr)*]
        [u32 stdout_len][u8 stdout_data*]
        [u32 stderr_len][u8 stderr_data*]
```

Implementation details:
- `streaming_mode` variable controls the main loop [src/afl-showmap.c:117]().
- Uses `read(0, ...)` and `write(1, ...)` for the length-value protocol [src/afl-showmap.c:527-625]().
- Captures child status and signal information in the output status field [src/afl-showmap.c:573-585]().

Sources: [src/afl-showmap.c:510-625](), [src/afl-showmap.c:117-118]()

## afl-analyze: Input Analysis

`afl-analyze` systematically modifies each byte of an input file and observes the impact on execution paths via `analyze_run_target()` [src/afl-analyze.c:208-261]() to infer the structure of the input format.

### Analysis Algorithm

```mermaid
graph TB
    subgraph "Initialization"
        READ["read_initial_file()<br/>Load_test_case"]
        BASELINE["analyze_run_target()<br/>Get_orig_cksum"]
    end
    
    subgraph "Per-Byte_Analysis"
        LOOP["for_each_byte_position"]
        
        MODS["Systematic_Modifications<br/>XOR_0xFF,_XOR_0x01<br/>SUB_0x10,_ADD_0x10"]
        
        EXEC["analyze_run_target()<br/>afl_fsrv_run_target"]
        
        COMPARE["Compare_checksums<br/>Classify_response"]
    end
    
    subgraph "Response_Classification"
        NONE["RESP_NONE<br/>No_effect"]
        MINOR["RESP_MINOR<br/>Some_changes_no-op"]
        VARIABLE["RESP_VARIABLE<br/>Variable_paths"]
        FIXED["RESP_FIXED<br/>Fixed_patterns"]
    end
    
    READ --> BASELINE
    BASELINE --> LOOP
    
    LOOP --> MODS
    MODS --> EXEC
    EXEC --> COMPARE
    COMPARE --> NONE
    COMPARE --> MINOR
    COMPARE --> VARIABLE
    COMPARE --> FIXED
```

**Diagram: afl-analyze byte analysis algorithm with systematic modifications per byte**

Sources: [src/afl-analyze.c:208-261](), [src/afl-analyze.c:179-203]()

### Byte Classification System

Each byte is classified based on modification impact using `RESP_*` constants:

| Classification | Meaning | Code Identifier |
|----------------|---------|-----------------|
| `RESP_NONE` | Changing byte has no effect | `0x00` [src/afl-analyze.c:88]() |
| `RESP_MINOR` | Some changes have no effect | `0x01` [src/afl-analyze.c:89]() |
| `RESP_VARIABLE` | Changes produce variable paths | `0x02` [src/afl-analyze.c:90]() |
| `RESP_FIXED` | Changes produce fixed patterns | `0x03` [src/afl-analyze.c:91]() |
| `RESP_LEN` | Potential length field | `0x04` [src/afl-analyze.c:93]() |
| `RESP_CKSUM` | Potential checksum | `0x05` [src/afl-analyze.c:94]() |
| `RESP_SUSPECT` | Potential "suspect" blob | `0x06` [src/afl-analyze.c:95]() |

Sources: [src/afl-analyze.c:88-96]()

## Performance Plotting and Monitoring

### afl-plot

`afl-plot` is a shell script that generates gnuplot images from `plot_data` files generated by `afl-fuzz`.

**Key Components:**
- **Input Validation:** Checks for `plot_data` and minimum data points (3 lines) to ensure meaningful trend lines [afl-plot:73-117]().
- **Overlay Mode:** Supports multiple input directories to compare parallel fuzzers [afl-plot:67-117]().
- **Gnuplot Templates:** Defines styles for high-frequency (corpus count, pending items), low-frequency (crashes, hangs), and execution speed plots [afl-plot:153-238]().
- **Output:** Generates `index.html`, `high_freq.png`, `low_freq.png`, and `exec_speed.png` [afl-plot:50-52]().

Sources: [afl-plot:1-56](), [afl-plot:153-238]()

### Autodictionary Generation (AutoDict-QL)

AFL++ includes the `AutoDict-QL` suite to extract tokens via static analysis of CodeQL databases.

```mermaid
graph TD
    subgraph "Static_Analysis_Phase"
        DB["CodeQL_Database"]
        QL_PY["autodict-ql.py"]
        QUERY["codeql_query_run"]
    end
    
    subgraph "Extraction_Phase"
        LITAN["litan.py"]
        STRCMP["strcmp-strings.py"]
        STRNCMP["strncmp-strings.py"]
        MEMCMP["memcmp-strings.py"]
        STAN["stan-strings.py"]
    end
    
    subgraph "Output_Corpus"
        LITS["lits/"]
        STR_OUT["strcmp-strs/"]
        MEM_OUT["memcmp-strs/"]
        FINAL["Token_Directory"]
    end
    
    DB --> QL_PY
    QL_PY --> QUERY
    QUERY --> LITAN
    QUERY --> STRCMP
    QUERY --> STRNCMP
    QUERY --> MEMCMP
    QUERY --> STAN
    
    LITAN --> LITS
    STRCMP --> STR_OUT
    MEMCMP --> MEM_OUT
    
    LITS --> FINAL
    STR_OUT --> FINAL
    MEM_OUT --> FINAL
```

**Diagram: AutoDict-QL workflow for extracting tokens from CodeQL databases**

| Tool/Method | Logic | Source |
|-------------|-------|--------|
| `autodict-ql.py` | Orchestrates CodeQL query execution and token extraction | [utils/autodict_ql/autodict-ql.py:85-91]() |
| `static_analysis` | Executes CodeQL queries like `litool.ql` or `strcmp-str.ql` | [utils/autodict_ql/autodict-ql.py:49-56]() |
| `do_string_analysis` | Parses CodeQL output to generate seed tokens | [utils/autodict_ql/memcmp-strings.py:42-75]() |
| `copy_tokens` | Aggregates tokens from `strcmp`, `memcmp`, and `strncmp` analyses | [utils/autodict_ql/autodict-ql.py:58-83]() |

Sources: [utils/autodict_ql/autodict-ql.py:49-91](), [utils/autodict_ql/memcmp-strings.py:42-75]()

### Queue and Crash Inspection

For manual inspection of results, AFL++ provides utility scripts:
- `triage_crashes.sh`: Iterates through recorded crashes and runs them through `gdb` to capture backtraces and register states [utils/crash_triage/triage_crashes.sh:81-118]().
- `afl-whatsup`: Aggregates statistics across multiple fuzzer instances in a sync directory.

Sources: [utils/crash_triage/triage_crashes.sh:1-118]()

## Implementation Details

### Shared Execution Infrastructure

Both `afl-showmap` and `afl-analyze` leverage the common forkserver infrastructure defined in `include/forkserver.h`.

| Code Entity | Role | Source |
|-------------|------|--------|
| `afl_forkserver_t` | Primary state structure for target control | [include/forkserver.h:107-256]() |
| `afl_fsrv_start` | Launches the forkserver and performs handshake | [src/afl-forkserver.c:673-868]() |
| `afl_fsrv_run_target` | Signals the forkserver to execute a test case | [src/afl-forkserver.c:1387-1485]() |
| `afl_fsrv_write_to_testcase` | Prepares the input for the target (file or shared memory) | [src/afl-forkserver.c:1852-1926]() |

Sources: [src/afl-forkserver.c:26-27](), [include/forkserver.h:107-256]()

### Data Flow for Coverage Extraction

```mermaid
graph LR
    subgraph "Target_Process"
        INST["Instrumentation_Hooks"]
        SHM_MAP["Shared_Memory_Bitmap"]
    end
    
    subgraph "Analysis_Tool"
        FSRV_CTRL["afl_forkserver_t<br/>fsrv_ctl_fd"]
        TRACE_BITS["fsrv->trace_bits"]
        CLASSIFY["classify_counts()"]
        OUTPUT["Output_Map"]
    end
    
    FSRV_CTRL -- "Exec_Signal" --> INST
    INST -- "Update_Counts" --> SHM_MAP
    SHM_MAP -- "Shared_Access" --> TRACE_BITS
    TRACE_BITS --> CLASSIFY
    CLASSIFY --> OUTPUT
```

**Diagram: Coverage data flow from target instrumentation to analysis output**

The forkserver control pipe `fsrv_ctl_fd` [include/forkserver.h:122]() is used to signal the target. Coverage is captured via `trace_bits` [include/forkserver.h:111](), which points to shared memory.

Sources: [src/afl-showmap.c:202-230](), [include/forkserver.h:111-123](), [src/afl-forkserver.c:1387-1450]()

---

# Page: System Configuration Utilities

# System Configuration Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [afl-persistent-config](afl-persistent-config)
- [afl-system-config](afl-system-config)
- [afl-whatsup](afl-whatsup)
- [benchmark/COMPARISON.md](benchmark/COMPARISON.md)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/benchmark-results.jsonl](benchmark/benchmark-results.jsonl)
- [benchmark/benchmark.ipynb](benchmark/benchmark.ipynb)
- [benchmark/benchmark.py](benchmark/benchmark.py)
- [src/afl-gotcpu.c](src/afl-gotcpu.c)
- [test/test-unittests.sh](test/test-unittests.sh)
- [test/unittests/unit_hash.c](test/unittests/unit_hash.c)
- [test/unittests/unit_list.c](test/unittests/unit_list.c)
- [test/unittests/unit_maybe_alloc.c](test/unittests/unit_maybe_alloc.c)
- [test/unittests/unit_preallocable.c](test/unittests/unit_preallocable.c)
- [test/unittests/unit_rand.c](test/unittests/unit_rand.c)

</details>



System Configuration Utilities are tools that prepare the operating system environment for optimal fuzzing performance. These utilities configure system-level settings such as CPU core allocation, performance parameters, and crash reporting behavior to ensure AFL++ can operate efficiently in both single-instance and distributed fuzzing scenarios.

---

## Purpose and Scope

AFL++ provides several utilities and scripts to manage system state:

| Utility | Purpose | Typical Usage |
|---------|---------|---------------|
| `afl-system-config` | Configures system-wide settings for fuzzing (transient) | Run once with `sudo` before fuzzing sessions |
| `afl-persistent-config` | Sets permanent configuration options (e.g., via GRUB/sysctl.d) | One-time setup for dedicated fuzzing machines |
| `afl-gotcpu` | Checks CPU core availability and preemption | Query free cores before launching fuzzer instances |
| `afl-whatsup` | Summarizes the status of parallel fuzzing campaigns | Monitoring active `afl-fuzz` instances |

Sources: [afl-system-config:1-13](), [afl-persistent-config:12-16](), [src/afl-gotcpu.c:22-34](), [afl-whatsup:17-19]()

---

## afl-system-config

### Purpose
`afl-system-config` is a shell script that reconfigures the system to a high-performance fuzzing state by tuning kernel parameters. It prioritizes execution speed and deterministic behavior over system security features like ASLR [afl-system-config:9-10]().

### Platform-Specific Implementations

**Linux:**
- Disables core dump handlers and sets a simple `core` pattern via `kernel.core_pattern` [afl-system-config:35-38]().
- Disables Address Space Layout Randomization (ASLR) via `kernel.randomize_va_space=0` [afl-system-config:39]().
- Tunes the scheduler for fuzzing workloads (`sched_child_runs_first`, `sched_autogroup_enabled`) [afl-system-config:40-41]().
- Adjusts scheduler latency and migration costs (`kernel.sched_migration_cost_ns=50000000`) [afl-system-config:42-43]().
- Sets the CPU scaling governor to `performance` and enables turbo/boost modes if available [afl-system-config:46-51]().
- Disables Transparent Huge Pages (THP) [afl-system-config:45]().
- Disables task auditing via `auditctl` if present [afl-system-config:52]().

**macOS (Darwin):**
- Increases System V shared memory limits (`shmmax`, `shmall`, `shmseg`) to support AFL++ bitmaps [afl-system-config:113-116]().
- Unloads the default crash reporter (`com.apple.ReportCrash`) to prevent interference with fuzzer crash detection [afl-system-config:119-125]().

**Other Platforms:**
- **FreeBSD:** Disables ASLR via `kern.elf32.aslr.enable` and `kern.elf64.aslr.enable` [afl-system-config:67-68]().
- **NetBSD:** Enables user-set CPU affinity [afl-system-config:106]().
- **OpenBSD:** Disables `vm.malloc_conf` free-checks for performance [afl-system-config:85]().
- **Haiku:** Changes `debug_server` action to silently kill processes on crash [afl-system-config:136-138]().

Sources: [afl-system-config:33-142]()

---

## afl-persistent-config

`afl-persistent-config` makes permanent changes to the system configuration. This is intended for dedicated fuzzing hardware where security is less of a concern than performance [afl-persistent-config:12-13]().

### Key Operations
- **Linux:** Installs a persistent configuration file at `/etc/sysctl.d/99-fuzzing.conf` containing kernel tunables like `vm.swappiness` and `kernel.sched_latency_ns` [afl-persistent-config:114-125]().
- **Boot Parameters:** Attempts to modify `/etc/default/grub` (both `GRUB_CMDLINE_LINUX` and `GRUB_CMDLINE_LINUX_DEFAULT`) to disable CPU mitigations (e.g., `mitigations=off`, `nospectre_v2`, `kpti=off`, `tsx=on`) [afl-persistent-config:128-146]().
- **macOS:** Installs a LaunchDaemon (`/Library/LaunchDaemons/shm_setup.plist`) to set shared memory limits at boot and attempts to disable system-wide ASLR via `nvram boot-args="no_aslr=1"` on x86_64 [afl-persistent-config:60-93]().

Sources: [afl-persistent-config:60-146]()

---

## afl-gotcpu

### Purpose
`afl-gotcpu` provides an accurate measurement of CPU preemption rate. It determines if CPU cores are "available" (not heavily loaded by other tasks) before starting new fuzzer instances [src/afl-gotcpu.c:22-34]().

### Implementation Logic
The tool uses a `getrusage()`-based approach to measure how much CPU time a process actually receives compared to wall-clock time [src/afl-gotcpu.c:32-34]().

1. **Core Probing:** It identifies the number of online processors using `sysconf(_SC_NPROCESSORS_ONLN)` [src/afl-gotcpu.c:151]().
2. **Affinity Binding:** It forks a process for each core [src/afl-gotcpu.c:158-160](). Each child binds itself to a specific core using platform-specific APIs:
    - **Linux:** `sched_setaffinity` [src/afl-gotcpu.c:217-229]().
    - **FreeBSD/DragonFly:** `pthread_setaffinity_np` [src/afl-gotcpu.c:198-201]().
    - **NetBSD:** `pthread_setaffinity_np` with `cpuset_t` [src/afl-gotcpu.c:203-208]().
    - **macOS:** `thread_policy_set` with `THREAD_AFFINITY_POLICY` (on x86_64) [src/afl-gotcpu.c:179-189]().
    - **Solaris/Sun:** `pset_bind` [src/afl-gotcpu.c:210-214]().
3. **Preemption Measurement:** The `measure_preemption` function runs a busy loop using `CTEST_BUSY_CYCLES` and calls `sched_yield()` [src/afl-gotcpu.c:102-113](). It repeats until the target duration (`CTEST_CORE_TRG_MS`) is reached [src/afl-gotcpu.c:116-120]().
4. **Classification:**
   - **AVAILABLE (<110%):** Core is idle and ready for fuzzing [src/afl-gotcpu.c:233-236]().
   - **CAUTION (110-250%):** Core is moderately loaded [src/afl-gotcpu.c:238-241]().
   - **OVERBOOKED (>250%):** Core is heavily utilized [src/afl-gotcpu.c:245-247]().

Sources: [src/afl-gotcpu.c:79-248]()

---

## Monitoring with afl-whatsup

`afl-whatsup` is a status check tool that summarizes the progress of a parallel fuzzing campaign by parsing the `fuzzer_stats` files in a synchronization directory [afl-whatsup:17-19]().

### Data Aggregation
The tool iterates through all fuzzer instances found via `find . -maxdepth 2 -iname fuzzer_setup` [afl-whatsup:193-195](). It parses the `fuzzer_stats` file into temporary shell variables by using `sed` to convert the key-value pairs into shell-compatible assignments [afl-whatsup:202-203]().

### Key Metrics
- **Execution Speed:** Aggregates `execs_done` and calculates total executions per second (`TOTAL_EPS`) [afl-whatsup:281-284, 321]().
- **Coverage:** Tracks the highest bitmap coverage (`bitmap_cvg`) across all instances using `bc` for comparison [afl-whatsup:209-216]().
- **Path Discovery:** Summarizes `pending_favs` and `pending_total` across the entire campaign [afl-whatsup:313-314]().
- **Instance Vitality:** Checks if the PID recorded in `fuzzer_stats` is still alive using `kill -0` [afl-whatsup:231](). It differentiates between instances that are "dead" and those that are still "starting up" by checking if `fuzzer_setup` is newer than `fuzzer_stats` [afl-whatsup:233-241]().

Sources: [afl-whatsup:153-350]()

---

## System Performance Benchmarking

AFL++ includes a benchmarking suite in the `benchmark/` directory to evaluate the impact of these configuration utilities on execution speed.

### benchmark.py
The `benchmark.py` script automates the process of measuring `execs/s` under different configurations [benchmark/benchmark.py:1-4](). It tests two primary harnesses:
1. `test-instr`: Standard forkserver-based execution [benchmark/benchmark.py:54]().
2. `test-instr-persist-shmem`: High-performance persistent mode with shared memory testcase delivery [benchmark/benchmark.py:53]().

The script checks for the application of `afl-system-config` by querying `kernel.randomize_va_space` [benchmark/benchmark.py:110-115]() and `afl-persistent-config` by checking for `mitigations=off` in `/proc/cmdline` [benchmark/benchmark.py:106-108]().

Sources: [benchmark/benchmark.py:51-115](), [benchmark/README.md:8-36]()

---

## Code Entity Association

### System Configuration Flow
The following diagram illustrates how the system utilities interact with OS interfaces to prepare the environment.

Title: System Configuration and Hardware Interaction
```mermaid
graph LR
    subgraph "Shell_Space"
        A["afl-system-config"] -- "sysctl -w" --> K["Kernel_Parameters"]
        A -- "echo performance" --> C["CPU_Governor"]
        B["afl-persistent-config"] -- "write" --> G["/etc/sysctl.d/99-fuzzing.conf"]
        B -- "sed" --> GR["/etc/default/grub"]
    end

    subgraph "C_Code_Space_(afl-gotcpu.c)"
        D["main()"] -- "fork()" --> E["Child_Processes"]
        E -- "sched_setaffinity()" --> F["CPU_Cores"]
        E -- "measure_preemption()" --> H["getrusage()"]
        H -- "get_cpu_usage_us()" --> RU["RUSAGE_SELF"]
    end

    K --> OS["Operating_System"]
    C --> OS
    F --> OS
    RU --> OS
```
Sources: [afl-system-config:35-52](), [afl-persistent-config:114-146](), [src/afl-gotcpu.c:79-88, 158-229]()

### Monitoring and Stats Association
This diagram shows the relationship between the fuzzer output and the monitoring utility.

Title: Monitoring and Stats Data Flow
```mermaid
classDiagram
    class afl_fuzz {
        +fuzzer_stats file
        +fuzzer_setup file
        +write_stats()
    }
    class afl_whatsup {
        +DIR sync_dir
        +parse_stats()
        +fmt_duration()
        +summarize()
    }
    class OS_Filesystem {
        <<Interface>>
        "/out_dir/fuzzer_stats"
        "/out_dir/fuzzer_setup"
    }

    afl_fuzz --> OS_Filesystem : "Writes stats"
    afl_whatsup --> OS_Filesystem : "Reads via find/sed"
    afl_whatsup : +ALIVE_CNT
    afl_whatsup : +TOTAL_EXECS
    afl_whatsup : +TOTAL_COVERAGE
    afl_whatsup : +fmt_duration(last_find)
```
Sources: [afl-whatsup:153-179, 193-203, 279-317]()

---

# Page: LibFuzzer Compatibility and aflpp_driver

# LibFuzzer Compatibility and aflpp_driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dynamic_list.txt](dynamic_list.txt)
- [frida_mode/include/util.h](frida_mode/include/util.h)
- [frida_mode/src/util.c](frida_mode/src/util.c)
- [frida_mode/update_frida_version.sh](frida_mode/update_frida_version.sh)
- [include/coverage-32.h](include/coverage-32.h)
- [include/coverage-64.h](include/coverage-64.h)
- [include/t1ha_bits.h](include/t1ha_bits.h)
- [src/hashmap.c](src/hashmap.c)
- [utils/afl_network_proxy/afl-network-client.c](utils/afl_network_proxy/afl-network-client.c)
- [utils/afl_network_proxy/afl-network-server.c](utils/afl_network_proxy/afl-network-server.c)
- [utils/afl_proxy/afl-proxy.c](utils/afl_proxy/afl-proxy.c)
- [utils/afl_untracer/afl-untracer.c](utils/afl_untracer/afl-untracer.c)
- [utils/aflpp_driver/GNUmakefile](utils/aflpp_driver/GNUmakefile)
- [utils/aflpp_driver/aflpp_driver.c](utils/aflpp_driver/aflpp_driver.c)
- [utils/analysis_scripts/queue2csv.sh](utils/analysis_scripts/queue2csv.sh)
- [utils/argv_fuzzing/Makefile](utils/argv_fuzzing/Makefile)
- [utils/argv_fuzzing/README.md](utils/argv_fuzzing/README.md)
- [utils/argv_fuzzing/argv-fuzz-inl.h](utils/argv_fuzzing/argv-fuzz-inl.h)
- [utils/argv_fuzzing/argv_fuzz_demo.c](utils/argv_fuzzing/argv_fuzz_demo.c)
- [utils/argv_fuzzing/argv_fuzz_persistent_demo.c](utils/argv_fuzzing/argv_fuzz_persistent_demo.c)
- [utils/argv_fuzzing/argvfuzz.c](utils/argv_fuzzing/argvfuzz.c)
- [utils/libdislocator/Makefile](utils/libdislocator/Makefile)
- [utils/libdislocator/libdislocator.so.c](utils/libdislocator/libdislocator.so.c)
- [utils/libtokencap/Makefile](utils/libtokencap/Makefile)
- [utils/libtokencap/libtokencap.so.c](utils/libtokencap/libtokencap.so.c)
- [utils/persistent_mode/persistent_demo_new.c](utils/persistent_mode/persistent_demo_new.c)
- [utils/persistent_mode/test-instr.c](utils/persistent_mode/test-instr.c)

</details>



## Purpose and Scope

This page documents AFL++'s LibFuzzer compatibility layer, which allows fuzzing targets written for LLVM's LibFuzzer using AFL++. This is implemented through the `aflpp_driver` utility, compiler integration features, and support for binary-only targets.

LibFuzzer is LLVM's in-process, coverage-guided fuzzing engine that uses the `LLVMFuzzerTestOneInput` function interface. AFL++ provides full compatibility with this interface, enabling you to:

- Use existing LibFuzzer harnesses without modification.
- Leverage AFL++'s advanced mutation strategies on LibFuzzer targets.
- Combine LibFuzzer's in-process fuzzing with AFL++'s fork-server architecture.
- Fuzz LibFuzzer targets in binary-only modes (QEMU/FRIDA).

## LibFuzzer vs AFL++ Execution Model

The fundamental difference between LibFuzzer and AFL++ lies in their execution models. LibFuzzer typically runs in a single process, while AFL++ uses a forkserver. The `aflpp_driver` bridges these worlds by providing a `main()` that sets up the AFL++ persistent loop and calls the LibFuzzer entry points.

### Execution Flow Comparison

| Feature | LibFuzzer Native | AFL++ with `aflpp_driver` |
| :--- | :--- | :--- |
| **Entry Point** | `LLVMFuzzerRunDriver` | `main()` in `aflpp_driver.c` |
| **Initialization** | `LLVMFuzzerInitialize` | `LLVMFuzzerInitialize` called once |
| **Input Delivery** | In-memory buffer | Shared memory (`__afl_fuzz_ptr`) or `stdin` |
| **Persistence** | In-process loop | `__afl_persistent_loop` |

### Bridge Architecture

The following diagram illustrates how `aflpp_driver.c` maps LibFuzzer functions to the AFL++ persistent mode lifecycle.

**AFL++ Driver Entity Mapping**
```mermaid
graph TD
    subgraph "aflpp_driver.c [Driver Logic]"
        DRV_MAIN["main()"]
        DRV_INIT["LLVMFuzzerInitialize()"]
        DRV_LOOP["__afl_persistent_loop()"]
        DRV_SHM["__afl_sharedmem_fuzzing"]
    end

    subgraph "Target Harness [User Code]"
        USR_INPUT["LLVMFuzzerTestOneInput()"]
    end

    DRV_MAIN --> DRV_INIT
    DRV_INIT --> DRV_LOOP
    DRV_LOOP -->|"Fetch Input"| DRV_SHM
    DRV_SHM --> USR_INPUT
    USR_INPUT -->|"Return"| DRV_LOOP
```
**Sources:** [utils/aflpp_driver/aflpp_driver.c:125-130](), [utils/aflpp_driver/aflpp_driver.c:142-142]()

## The aflpp_driver Component

The `aflpp_driver` is a glue library. It implements the `main()` function, handles signal setup, manages the AFL++ shared memory for test cases, and invokes the user-defined `LLVMFuzzerTestOneInput`.

### Implementation Details

The driver supports several key features:
1.  **Shared Memory Fuzzing**: It sets `__afl_sharedmem_fuzzing = 1` [utils/aflpp_driver/aflpp_driver.c:113-113]() and uses `__afl_fuzz_ptr` [utils/aflpp_driver/aflpp_driver.c:115-115]() to receive inputs directly from `afl-fuzz` without disk I/O.
2.  **Persistent Loop**: It utilizes `__afl_persistent_loop` [utils/aflpp_driver/aflpp_driver.c:142-142]() to keep the process alive across multiple fuzzing iterations.
3.  **Deferred Forkserver**: It notifies AFL++ about deferred forkserver support via the `AFL_DEFER_FORKSVR` signature [utils/aflpp_driver/aflpp_driver.c:145-146]().
4.  **Sanitizer Integration**: It provides weak symbols for `__asan_poison_memory_region` and `__asan_unpoison_memory_region` [utils/aflpp_driver/aflpp_driver.c:134-137]() to support manual memory poisoning during fuzzing.

### Build System

The driver is compiled into two static libraries: `libAFLDriver.a` for source-based instrumentation and `libAFLQemuDriver.a` for binary-only QEMU mode.

**Build Products**
```mermaid
graph LR
    SRC["aflpp_driver.c"] -->|"CC"| OBJ["aflpp_driver.o"]
    OBJ -->|"AR"| LIB["libAFLDriver.a"]
    
    QEMU_SRC["aflpp_qemu_driver.c"] -->|"CC"| QEMU_OBJ["aflpp_qemu_driver.o"]
    QEMU_OBJ -->|"AR"| QEMU_LIB["libAFLQemuDriver.a"]
    
    HOOK_SRC["aflpp_qemu_driver_hook.c"] -->|"CC -shared"| HOOK_SO["aflpp_qemu_driver_hook.so"]
```
**Sources:** [utils/aflpp_driver/GNUmakefile:28-55]()

## Binary-only LibFuzzer Support

AFL++ provides mechanisms to run LibFuzzer harnesses against binaries using QEMU or specialized drivers.

### QEMU Mode: aflpp_qemu_driver
For targets where source code is unavailable, `aflpp_qemu_driver` allows running a binary that expects the LibFuzzer entry point inside QEMU mode.
- **libAFLQemuDriver.a**: A version of the driver compiled for binary targets [utils/aflpp_driver/GNUmakefile:47-49]().
- **aflpp_qemu_driver_hook.so**: A shared object using the QEMU API to hook execution. It is only built if the QEMU `api.h` is present [utils/aflpp_driver/GNUmakefile:51-55]().

### Argv Fuzzing for Binaries
The `argvfuzz` utility provides a way to fuzz command-line arguments for binaries without source code. When loaded via `LD_PRELOAD`, it hooks `__libc_start_main` and replaces `argv` using the same logic as `argv-fuzz-inl.h`.

**Sources:** [utils/argv_fuzzing/Makefile:50-61](), [utils/argv_fuzzing/argvfuzz.c:1-49]()

## Custom Coverage Sources: afl-proxy

The `afl-proxy.c` file provides a skeleton for fuzzing targets that cannot be easily instrumented. It acts as a bridge between the AFL++ forkserver protocol and a custom coverage source.

### Data Flow in afl-proxy

```mermaid
graph TD
    FSRV["afl-fuzz Forkserver"] <-->|"Pipe Protocol"| PROXY["afl-proxy.c"]
    PROXY -->|"__afl_map_shm()"| SHM["__afl_area_ptr"]
    PROXY -->|"__afl_next_testcase()"| BUF["buf"]
    BUF -->|"Custom Logic"| TARGET["Remote/Custom Target"]
    TARGET -->|"Manual Coverage"| SHM
```

Key functions in `afl-proxy.c`:
- `__afl_map_shm()`: Sets up the shared memory bitmap using the `SHM_ENV_VAR` environment variable [utils/afl_proxy/afl-proxy.c:68-165]().
- `__afl_start_forkserver()`: Performs the handshake with `afl-fuzz` [utils/afl_proxy/afl-proxy.c:169-183]().
- `__afl_next_testcase()`: Reads the next input from `stdin` and signals the fuzzer that the target is starting [utils/afl_proxy/afl-proxy.c:185-200]().
- `__afl_end_testcase()`: Reports the execution status (exit code) back to the fuzzer [utils/afl_proxy/afl-proxy.c:202-208]().

**Sources:** [utils/afl_proxy/afl-proxy.c:47-246]()

## Network Fuzzing: afl_network_proxy

The `afl_network_proxy` system allows AFL++ to fuzz targets over network sockets by proxying the forkserver signals and testcase data.

### Component Interaction
- **afl-network-server.c**: Acts as the local forkserver for `afl-fuzz`. It receives inputs, writes them to a temporary file, and executes a target (which could be a client) [utils/afl_network_proxy/afl-network-server.c:125-144]().
- **afl-network-client.c**: Connects to the server to receive testcase data or coverage information.

**Sources:** [utils/afl_network_proxy/afl-network-server.c:25-300](), [utils/afl_network_proxy/afl-network-client.c:1-100]()

## Argv Fuzzing Wrapper

The `argv-fuzz-inl.h` header provides macros to fuzz command-line arguments by reading NUL-delimited input from `stdin` or a persistent buffer and populating `argv[]`.

### Key Macros
- `AFL_INIT_ARGV()`: Standard initialization from `stdin` [utils/argv_fuzzing/argv-fuzz-inl.h:45-50]().
- `AFL_INIT_ARGV_PERSISTENT(buf)`: Initialization from an in-memory buffer for persistent mode [utils/argv_fuzzing/argv-fuzz-inl.h:61-66]().
- `afl_init_argv()`: Internal function that parses the input and returns a new `argv` array [utils/argv_fuzzing/argv-fuzz-inl.h:80-109]().
- `afl_init_argv_persistent()`: Similar to `afl_init_argv` but operates on an existing memory buffer [utils/argv_fuzzing/argv-fuzz-inl.h:111-135]().

**Sources:** [utils/argv_fuzzing/argv-fuzz-inl.h:45-135]()

## Driver Behavior Control

The behavior of `aflpp_driver` can be tuned using environment variables:

| Variable | Functionality | Code Reference |
| :--- | :--- | :--- |
| `AFL_DRIVER_DONT_DEFER` | Disables the deferred forkserver optimization. | [utils/aflpp_driver/aflpp_driver.c:161-161]() |
| `AFL_DRIVER_STDERR_DUPLICATE_FILENAME` | Redirects `stderr` to a specific file. | [utils/aflpp_driver/aflpp_driver.c:177-178]() |
| `AFL_DRIVER_CLOSE_FD_MASK` | Closes `stdout` (bit 1) and/or `stderr` (bit 2) for the target. | [utils/aflpp_driver/aflpp_driver.c:232-238]() |

**Sources:** [utils/aflpp_driver/aflpp_driver.c:159-238]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/env_variables.md](docs/env_variables.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)

</details>



This page introduces AFL++'s advanced fuzzing techniques that extend the basic coverage-guided fuzzing loop. Each feature addresses a specific weakness of plain edge-coverage fuzzing and is worth enabling in the right circumstances.

This page provides an overview and selection guidance. For detailed implementation documentation, see the child pages:
- CMPLOG and RedQueen → see [CmpLog and RedQueen](#7.1)
- LAF-Intel compare splitting → see [LAF-Intel and Compare Transformation](#7.2)
- Persistent mode and forkserver optimizations → see [Persistent Mode and Performance Optimizations](#7.3)
- Instrumentation coverage models → see [Coverage Variants](#7.4)
- IJON state-aware fuzzing → see [IJON and State-Aware Fuzzing](#7.5)
- Bug-Pass Oracles and Sanitizers → see [Bug-Pass Oracles and Sanitizer Integration](#7.6)

---

## Why Plain Edge Coverage Is Not Enough

Standard AFL++ instruments branches and tracks which edges are hit using a shared memory bitmap (`trace_bits`). This works well for discovering new paths, but it cannot efficiently bypass:

- **Magic bytes and fixed-string comparisons**: A single wrong byte causes the comparison to fail, making random mutation statistically unlikely to succeed.
- **Multi-byte integer comparisons**: e.g., `if (x == 0xDEADBEEF)` requires all four bytes to be correct simultaneously.
- **Stateful behavior**: Edge coverage cannot distinguish two executions that traverse the same edges but with different program state.
- **High collision rates**: With many edges, multiple edges share the same bitmap bucket, making new coverage invisible.

The advanced features described here address these problems specifically.

---

## Feature Overview

**Feature interaction diagram — from code entities to fuzzing loop:**

```mermaid
flowchart TD
  subgraph "afl-fuzz core"
    FL["fuzz_one_original()"]
    H["havoc stage"]
    RQ["rq_stage (redqueen)\nsrc/afl-fuzz-redqueen.c"]
    FS["afl_fsrv_run_target()\nsrc/afl-fuzz-run.c"]
    SAN["afl-fuzz-sanfuzz.c\n(SAND framework)"]
  end

  subgraph "Instrumentation (afl-cc / passes)"
    CM["cmplog-instructions-pass.cc\ncmplog-routines-pass.cc\ncmplog-switches-pass.cc"]
    LAF["compare-transform-pass.so.cc\nsplit-compares-pass.so.cc\nsplit-switches-pass.so.cc"]
    COV["SanitizerCoveragePCGUARD.so.cc\nSanitizerCoverageLTO.so.cc\nafl-llvm-pass.so.cc"]
    IJON_PASS["afl-llvm-ijon-pass.cc"]
    BUG["afl-llvm-bug-pass.so.cc"]
  end

  subgraph "Runtime / Shared Memory"
    CMP_MAP["__afl_cmp_map\n(struct cmp_map)\ninclude/cmplog.h"]
    AREA["__afl_area_ptr\n(coverage bitmap)"]
    IJON_RT["__afl_ijon_bits\n__afl_ijon_state\n(dynamic_shared_access_t)\ninclude/afl-ijon-min.h"]
    PERSIST["__AFL_LOOP()\n__afl_fuzz_ptr"]
  end

  CM -->|"logs to"| CMP_MAP
  CMP_MAP -->|"read by"| FS
  FS -->|"consumed by"| RQ
  LAF -->|"transforms to"| AREA
  COV -->|"writes to"| AREA
  IJON_PASS -->|"writes to"| IJON_RT
  IJON_RT -->|"extends"| AREA
  PERSIST -->|"optimized by"| FS
  RQ -->|"mutates for"| H
  BUG -->|"oracles for"| SAN
  SAN -->|"signals"| FS
```
Sources: [src/afl-fuzz-redqueen.c:1-32](), [instrumentation/afl-compiler-rt.o.c:205-220](), [src/afl-cc.c:78-91](), [include/config.h:239-243](), [docs/Changelog.md:11-11](), [docs/Changelog.md:113-116]()

---

## Feature Summary Table

| Feature | Problem Solved | Key Env Vars | afl-fuzz Flag | Overhead |
|---|---|---|---|---|
| CMPLOG / RedQueen | Magic bytes, fixed strings | `AFL_LLVM_CMPLOG=1` | `-c <cmplog_binary>` | ~2× execs |
| LAF-Intel | Multi-byte integer/float comparisons | `AFL_LLVM_LAF_ALL=1` | — | +10–40% map size |
| Persistent mode | Fork overhead per input | `__AFL_LOOP()` in harness | — | 2–20× speedup |
| Deferred forkserver | Slow initialization code | `__AFL_INIT()` in harness | — | Moderate |
| Shared-mem fuzzing | Pipe I/O overhead | `__afl_fuzz_ptr` | — | Up to 2× speedup |
| LTO (collision-free) | Bitmap collisions | `AFL_LLVM_INSTRUMENT=LTO` | — | Longer compile |
| N-gram coverage | Path context sensitivity | `AFL_LLVM_NGRAM_SIZE=4` | — | +N× map size |
| CTX / CALLER | Callee context sensitivity | `AFL_LLVM_CTX=1` | — | +2× map size |
| IJON | Stateful / numeric max tracking | `AFL_LLVM_IJON=1` | — | Low |
| Bug-Pass Oracles | ASan-invisible logic bugs | `AFL_LLVM_BUG_SCALAR=1` | — | Moderate |

Sources: [src/afl-cc.c:78-91](), [docs/env_variables.md:139-144](), [include/envs.h:82-105](), [docs/Changelog.md:113-119]()

---

## CMPLOG and RedQueen

CMPLOG records the operands of integer and string comparisons at runtime into a separate shared memory structure (`__afl_cmp_map`). The fuzzer uses this data during RedQueen stages (in `src/afl-fuzz-redqueen.c`) to perform Input-to-State (I2S) solving by attempting to find comparison operands within the input buffer [src/afl-fuzz-redqueen.c:297-310]().

**Enabling CMPLOG requires a separately compiled binary:**

```bash
# Compile with CMPLOG instrumentation
AFL_LLVM_CMPLOG=1 afl-clang-fast target.c -o target_cmplog
# Run fuzzer with CMPLOG binary
afl-fuzz -i in -o out -c ./target_cmplog -- ./target @@
```

**Instrumentation Logic:**
The instrumentation hooks various comparison instructions and routines. It classifies comparisons by attributes such as `IS_EQUAL`, `IS_GREATER`, and `IS_LESSER` [src/afl-fuzz-redqueen.c:38-49]().

Sources: [src/afl-fuzz-redqueen.c:1-75](), [include/envs.h:87-88](), [docs/Changelog.md:133-136]()

For the full CMPLOG/RedQueen internals, see [CmpLog and RedQueen](#7.1).

---

## LAF-Intel Compare Transformation

LAF-Intel transforms multi-byte comparisons into chains of single-byte comparisons at compile time, making each byte independently reachable by the fuzzer's mutations.

**Instrumentation Logic:**
The transformation targets various comparison types via specific environment variables:
- **AFL_LLVM_LAF_SPLIT_COMPARES**: Breaks down large integer comparisons [include/envs.h:100-100]().
- **AFL_LLVM_LAF_SPLIT_SWITCHES**: Converts large `switch` statements into nested `if` chains [include/envs.h:102-102]().
- **AFL_LLVM_LAF_TRANSFORM_COMPARES**: Replaces library calls like `strcmp` and `memcmp` with byte-by-byte checks [include/envs.h:103-103]().

Sources: [include/envs.h:100-103](), [docs/fuzzing_in_depth.md:120-128]()

For implementation details, see [LAF-Intel and Compare Transformation](#7.2).

---

## Persistent Mode and Performance Optimizations

Persistent mode eliminates the `fork()` overhead per test case by running multiple test cases inside a single process invocation using the `__AFL_LOOP` macro.

**Performance Entities:**
- **Shared Memory Fuzzing**: Bypasses file I/O by writing test cases directly into the target's address space via `__afl_fuzz_ptr` [instrumentation/afl-compiler-rt.o.c:216-216]().
- **Deferred Initialization**: Delays the forkserver until after expensive initialization code using `__AFL_INIT()` [instrumentation/afl-compiler-rt.o.c:131-134]().
- **Futex Synchronization**: Linux and MacOS persistent modes use `futex` for faster child synchronization, reducing system call overhead [docs/Changelog.md:91-93](), [docs/Changelog.md:57-59]().

Sources: [instrumentation/afl-compiler-rt.o.c:205-220](), [docs/Changelog.md:91-93](), [docs/Changelog.md:57-59]()

For full guidance, see [Persistent Mode and Performance Optimizations](#7.3).

---

## Coverage Variants

AFL++ supports multiple instrumentation coverage models beyond standard edge coverage via the `afl-cc` wrapper and LLVM passes.

**Advanced Modes:**
- **N-gram Coverage**: Tracks the last $N$ edges to provide path-sensitive feedback, enabled via `AFL_LLVM_NGRAM_SIZE` [include/envs.h:104-104]().
- **Context-Sensitive (CTX)**: Differentiates edges based on the calling context, enabled via `AFL_LLVM_CTX` [include/envs.h:89-89]().
- **Ball-Larus Path Coverage**: Per-function path coverage on top of edge coverage available in LTO and PCGUARD modes via `AFL_LLVM_PATH` [docs/Changelog.md:104-110]().

Sources: [src/afl-cc.c:78-91](), [docs/Changelog.md:104-110](), [include/envs.h:89-104]()

For full descriptions, see [Coverage Variants](#7.4).

---

## IJON and State-Aware Fuzzing

IJON (Incremental Join On Numbers) allows developers to manually annotate the target with state-tracking macros. This is particularly useful for bypassing "mazes" or complex protocol states.

**IJON State Management Diagram:**
```mermaid
graph TD
    A["Target Program"] --> B{"IJON Macros"};
    B -- "ijon_max(addr, val)" --> C["__afl_ijon_bits"];
    B -- "ijon_min(addr, val)" --> C;
    B -- "ijon_set(addr, val)" --> D["__afl_area_ptr"];
    B -- "ijon_inc(addr, val)" --> D;
    B -- "ijon_xor_state(val)" --> E["__afl_ijon_state"];
    C -- "Update max values" --> F["afl_state_t.ijon_bits"];
    D -- "Modify coverage bitmap" --> G["trace_bits"];
    E -- "Modify path hash" --> G;
    F -- "Trigger queue find" --> H["afl-fuzz loop"];
    H -- "Schedule new input" --> A;
```
Sources: [instrumentation/afl-compiler-rt.o.c:239-243](), [include/envs.h:77-77](), [docs/Changelog.md:120-132]()

**Code Integration:**
- **State Tracking**: Uses `__afl_ijon_bits` to track custom feedback in a dedicated memory region [instrumentation/afl-compiler-rt.o.c:240-241]().
- **Map Size**: The IJON max map size is defined by `MAP_SIZE_IJON_ENTRIES` [instrumentation/afl-compiler-rt.o.c:239-239]().

Sources: [instrumentation/afl-compiler-rt.o.c:239-243](), [docs/Changelog.md:120-132](), [include/envs.h:77-77]()

For target annotation syntax, see [IJON and State-Aware Fuzzing](#7.5).

---

## Bug-Pass Oracles and Sanitizers

Introduced in AFL++ 5.00c, the Bug-Pass suite provides runtime oracles to detect bugs that standard sanitizers like ASan might miss (e.g., CVE-2023-4863).

**Available Oracles:**
- **SCALAR**: Max-value-per-arithmetic-site coverage and loop iteration counts [docs/Changelog.md:120-121]().
- **BUDGET**: Checks pointer write-extent contracts [docs/Changelog.md:126-127]().
- **ALLOCSIZE**: Tracks malloc/free and feeds proximity signals to the fuzzer [docs/Changelog.md:129-132]().
- **SLACK**: Maps `icmp` operand differences onto the bug map for tight-comparison signals [docs/Changelog.md:133-135]().

Sources: [docs/Changelog.md:113-139](), [include/envs.h:83-86]()

For full oracle configuration, see [Bug-Pass Oracles and Sanitizer Integration](#7.6).

---

# Page: CmpLog and RedQueen

# CmpLog and RedQueen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/env_variables.md](docs/env_variables.md)
- [include/cmplog.h](include/cmplog.h)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [instrumentation/afl-llvm-dict2file.so.cc](instrumentation/afl-llvm-dict2file.so.cc)
- [instrumentation/cmplog-instructions-pass.cc](instrumentation/cmplog-instructions-pass.cc)
- [instrumentation/cmplog-routines-pass.cc](instrumentation/cmplog-routines-pass.cc)
- [instrumentation/cmplog-switches-pass.cc](instrumentation/cmplog-switches-pass.cc)
- [instrumentation/compare-transform-pass.so.cc](instrumentation/compare-transform-pass.so.cc)
- [instrumentation/split-compares-pass.so.cc](instrumentation/split-compares-pass.so.cc)
- [instrumentation/split-switches-pass.so.cc](instrumentation/split-switches-pass.so.cc)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-cmplog.c](src/afl-fuzz-cmplog.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)
- [test/test-cmplog-annotate.sh](test/test-cmplog-annotate.sh)
- [test/test-cmplog-bitint.sh](test/test-cmplog-bitint.sh)
- [test/test-cmplog-l-options.sh](test/test-cmplog-l-options.sh)
- [test/test-cmplog-loops.sh](test/test-cmplog-loops.sh)
- [test/test-cmplog-routines-pass.sh](test/test-cmplog-routines-pass.sh)
- [test/test-cmplog-size-derive-option.c](test/test-cmplog-size-derive-option.c)
- [test/test-cmplog-tightness.sh](test/test-cmplog-tightness.sh)
- [test/test-cmplog.c](test/test-cmplog.c)
- [test/test-compilers.sh](test/test-compilers.sh)
- [utils/aflpp_driver/aflpp_driver_test.c](utils/aflpp_driver/aflpp_driver_test.c)

</details>



## Purpose and Scope

CmpLog is a comparison logging instrumentation mechanism paired with RedQueen-style input-to-state (I2S) solving to overcome comparison barriers during fuzzing. This document covers the CmpLog instrumentation system (including instruction, routine, and switch passes), the RedQueen solving algorithm, colorization (lightweight taint analysis), and transformation detection.

For general fuzzing techniques, see [Main Fuzzing Loop and Mutation Strategies](3.1). For other instrumentation modes, see [LLVM-based Instrumentation](2.2) and [LAF-Intel and Compare Transformation](7.2).

## Overview

CmpLog addresses a fundamental challenge in fuzzing: comparison operations that require specific input values. When a target program performs comparisons like `if (input == 0x41424344)` or `if (strcmp(input, "password") == 0)`, naive random mutations are unlikely to generate the correct values. CmpLog solves this by:

1.  **Logging comparison operands** during execution in a separate shared memory region `__afl_cmp_map` [instrumentation/afl-compiler-rt.o.c:248-251]().
2.  **Colorizing inputs** to determine which input bytes affect which comparisons (taint analysis) [src/afl-fuzz-redqueen.c:297-497]().
3.  **Solving comparisons** by replacing input bytes with logged comparison operands [src/afl-fuzz-redqueen.c:900-1400]().
4.  **Detecting transformations** like case conversion, encoding changes, and arithmetic operations [src/afl-fuzz-redqueen.c:1700-2000]().

The system operates in two phases: compilation with CmpLog instrumentation (enabled via `AFL_LLVM_CMPLOG` or `AFL_GCC_CMPLOG`), and runtime execution with RedQueen solving enabled via the `-c` flag to `afl-fuzz` [src/afl-cc.c:178-178](), [docs/env_variables.md:87-88]().

Sources: [src/afl-fuzz-redqueen.c:1-32](), [include/cmplog.h:1-20](), [docs/env_variables.md:87-88](), [instrumentation/afl-compiler-rt.o.c:248-251]()

## System Architecture

The following diagram illustrates the data flow from source code instrumentation to the RedQueen solving engine within `afl-fuzz`.

### CmpLog Data Flow Overview
```mermaid
graph TD
    subgraph "Compilation Phase (afl-cc)"
        SOURCE["Source Code"] --> CMPLOG_PASSES["CmpLog LLVM Passes:<br/>cmplog-instructions-pass<br/>cmplog-routines-pass<br/>cmplog-switches-pass"]
        CMPLOG_PASSES --> CMPLOG_BIN["CmpLog Binary<br/>(instrumented)"]
        SOURCE --> NORMAL_BUILD["afl-cc<br/>(standard)"]
        NORMAL_BUILD --> NORMAL_BIN["Fuzzing Binary<br/>(coverage only)"]
    end
    
    subgraph "Runtime Fuzzing (afl-fuzz)"
        FUZZ["afl-fuzz -c cmplog_bin"] --> NORMAL_EXEC["afl_fsrv_run_target()<br/>(Fuzzing Binary)"]
        NORMAL_EXEC --> COV_MAP["__afl_area_ptr<br/>(Coverage)"]
        
        FUZZ --> CMPLOG_EXEC["afl_fsrv_run_target()<br/>(CmpLog Binary)"]
        CMPLOG_EXEC --> CMPLOG_MAP["__afl_cmp_map<br/>(Comparison Logs)"]
    end
    
    subgraph "RedQueen Solving (src/afl-fuzz-redqueen.c)"
        CMPLOG_MAP --> COLORIZE["colorization()<br/>Taint Analysis"]
        
        COLORIZE --> TAINT["struct tainted<br/>Input Ranges"]
        
        TAINT --> ITS["input_to_state_stage()<br/>Solving"]
        CMPLOG_MAP --> ITS
        
        ITS --> SOLVE_INT["its_fuzz()<br/>Integer Solving"]
        ITS --> SOLVE_FP["its_fuzz_fp()<br/>Float Solving"]
        ITS --> SOLVE_RTN["cmplog_rtn_fuzz()<br/>String Solving"]
        
        SOLVE_INT --> NEW_INPUTS["Mutated Inputs"]
        SOLVE_FP --> NEW_INPUTS
        SOLVE_RTN --> NEW_INPUTS
        
        NEW_INPUTS --> NORMAL_EXEC
    end
```

Sources: [src/afl-fuzz-redqueen.c:1-100](), [include/cmplog.h:1-95](), [src/afl-cc.c:178-178](), [instrumentation/afl-compiler-rt.o.c:248-251]()

## CmpLog Data Structures

The CmpLog system uses specialized data structures to capture and process comparison information in shared memory.

### CmpLog Shared Memory Layout
```mermaid
graph TD
    subgraph "Shared Memory: struct cmp_map"
        CMP_MAP["struct cmp_map<br/>__afl_cmp_map"]
        CMP_MAP --> HEADERS["headers[CMP_MAP_W]<br/>struct cmp_header"]
        CMP_MAP --> LOG["log[CMP_MAP_W][CMP_MAP_H]<br/>struct cmp_operands"]
    end
    
    subgraph "Metadata: struct cmp_header"
        HEADER["struct cmp_header"]
        HEADER --> HITS["hits : 6 bits<br/>(up to 63 entries)"]
        HEADER --> SHAPE["shape : 5 bits<br/>(31+1 bytes max)"]
        HEADER --> TYPE["type : 1 bit<br/>(CMP_TYPE_INS/CMP_TYPE_RTN)"]
        HEADER --> ATTRIBUTE["attribute : 4 bits<br/>(arithmetic comparison types)"]
    end
    
    subgraph "Data: struct cmp_operands"
        OPERANDS["struct cmp_operands"]
        OPERANDS --> V0["v0 : u64<br/>First operand (lower 64-bit)"]
        OPERANDS --> V0_128["v0_128 : u64<br/>First operand (upper 64-bit for 128-bit values)"]
        OPERANDS --> V0_256_0["v0_256_0 : u64<br/>(Future use for 256-bit)"]
        OPERANDS --> V0_256_1["v0_256_1 : u64<br/>(Future use for 256-bit)"]
        OPERANDS --> V1["v1 : u64<br/>Second operand (lower 64-bit)"]
        OPERANDS --> V1_128["v1_128 : u64<br/>Second operand (upper 64-bit for 128-bit values)"]
        OPERANDS --> V1_256_0["v1_256_0 : u64<br/>(Future use for 256-bit)"]
        OPERANDS --> V1_256_1["v1_256_1 : u64<br/>(Future use for 256-bit)"]
        OPERANDS --> UNUSED["unused : u8[8]"]
    end

    subgraph "Data: struct cmpfn_operands"
        F_OPERANDS["struct cmpfn_operands"]
        F_OPERANDS --> F_V0["v0 : u8[32]<br/>First operand (string)"]
        F_OPERANDS --> F_V1["v1 : u8[32]<br/>Second operand (string)"]
        F_OPERANDS --> F_V0_LEN["v0_len : u8"]
        F_OPERANDS --> F_V1_LEN["v1_len : u8"]
        F_OPERANDS --> ADDR_ATTR["addr_attr : u8<br/>(ADDR_ATTR_RO/RW/NOTFOUND)"]
        F_OPERANDS --> F_UNUSED["unused : u8[5]"]
    end
    
    HEADERS --> HEADER
    LOG --> OPERANDS
    LOG --> F_OPERANDS
```

**Key Data Structures:**

| Structure | Purpose | Location |
|-----------|---------|----------|
| `struct cmp_map` | Main CmpLog shared memory map, indexed by `CMP_MAP_W` (65536) locations. | [include/cmplog.h:90-95]() |
| `struct cmp_header` | Metadata for each comparison location, including hit count, operand size (`shape`), type (`CMP_TYPE_INS` for instructions, `CMP_TYPE_RTN` for routines), and attributes. | [include/cmplog.h:50-57]() |
| `struct cmp_operands` | Stores up to two 128-bit integer operands for instruction-level comparisons. | [include/cmplog.h:59-71]() |
| `struct cmpfn_operands` | Stores up to two 32-byte string operands and their lengths for routine-level comparisons. Also includes `addr_attr` to indicate if operands are read-only or read-write memory. | [include/cmplog.h:73-81]() |
| `struct tainted` | Colorization results, representing tainted input ranges. | [src/afl-fuzz-redqueen.c:77-85]() |

Sources: [include/cmplog.h:50-95](), [src/afl-fuzz-redqueen.c:36-85]()

## Instrumentation Passes

CmpLog instrumentation is implemented via several LLVM passes that hook different types of comparisons. These passes are typically enabled by setting the `AFL_LLVM_CMPLOG` environment variable during compilation.

### CmpLog Instrumentation Passes
```mermaid
graph TD
    AFL_LLVM_CMPLOG["AFL_LLVM_CMPLOG=1"] --> AFL_CC["afl-cc"]
    AFL_CC --> LLVM_FRONTEND["LLVM Frontend"]
    LLVM_FRONTEND --> LLVM_IR["LLVM IR"]

    LLVM_IR --> CMPLOG_INSTR_PASS["cmplog-instructions-pass.cc<br/>(CmpLogInstructions)"]
    CMPLOG_INSTR_PASS --> CMPLOG_INSTR_HOOKS["Inserts calls to:<br/>__cmplog_ins_hook1<br/>__cmplog_ins_hook2<br/>__cmplog_ins_hook4<br/>__cmplog_ins_hook8<br/>__cmplog_ins_hook16<br/>__cmplog_ins_hookN"]

    LLVM_IR --> CMPLOG_RTN_PASS["cmplog-routines-pass.cc<br/>(CmpLogRoutines)"]
    CMPLOG_RTN_PASS --> CMPLOG_RTN_HOOKS["Inserts calls to:<br/>__cmplog_rtn_hook<br/>__cmplog_rtn_hook_n<br/>__cmplog_rtn_hook_str<br/>__cmplog_rtn_hook_strn<br/>(for strcmp, memcmp, etc.)"]

    LLVM_IR --> CMPLOG_SWITCH_PASS["cmplog-switches-pass.cc<br/>(CmplogSwitches)"]
    CMPLOG_SWITCH_PASS --> CMPLOG_SWITCH_HOOKS["Inserts calls to:<br/>__cmplog_ins_hookX<br/>(for switch conditions and cases)"]

    CMPLOG_INSTR_HOOKS --> INSTRUMENTED_IR["Instrumented LLVM IR"]
    CMPLOG_RTN_HOOKS --> INSTRUMENTED_IR
    CMPLOG_SWITCH_HOOKS --> INSTRUMENTED_IR

    INSTRUMENTED_IR --> TARGET_BINARY["CmpLog Instrumented Binary"]
```

### Instruction Pass (`cmplog-instructions-pass.cc`)
This pass, implemented by the `CmpLogInstructions` class [instrumentation/cmplog-instructions-pass.cc:67-70](), instruments standard LLVM `ICmpInst` (integer) and `FCmpInst` (floating point) instructions. It identifies comparison instructions and inserts calls to specific CmpLog hooks based on the operand size:
-   `__cmplog_ins_hook2` for 16-bit comparisons [instrumentation/cmplog-instructions-pass.cc:181-183]().
-   `__cmplog_ins_hook4` for 32-bit comparisons [instrumentation/cmplog-instructions-pass.cc:185-187]().
-   `__cmplog_ins_hook8` for 64-bit comparisons [instrumentation/cmplog-instructions-pass.cc:189-191]().
-   `__cmplog_ins_hook16` for 128-bit comparisons [instrumentation/cmplog-instructions-pass.cc:197-198]().
-   `__cmplog_ins_hookN` for variable-size comparisons [instrumentation/cmplog-instructions-pass.cc:199-200]().

The pass uses `LoopInfo` to identify and skip comparisons that are part of loop control flow (latches, headers, or exiting blocks) via `IsLoopCondition` [instrumentation/cmplog-instructions-pass.cc:126-141]() to reduce redundant logging and improve performance.

Sources: [instrumentation/cmplog-instructions-pass.cc:67-241]()

### Routine Pass (`cmplog-routines-pass.cc`)
The `CmpLogRoutines` pass hooks standard library functions that perform memory or string comparisons. It identifies calls to functions like `memcmp`, `strcmp`, `strncmp`, `strcasecmp`, and `strncasecmp` and replaces them with wrappers that log the source buffers to the `__afl_cmp_map`. The specific hooks used are:
-   `__cmplog_rtn_hook` for generic pointer comparisons.
-   `__cmplog_rtn_hook_n` for `memcmp`-like functions with a length argument.
-   `__cmplog_rtn_hook_strn` for `strncmp`-like functions.
-   `__cmplog_rtn_hook_str` for `strcmp`-like functions.

Sources: [instrumentation/cmplog-routines-pass.cc:60-220]()

### Switch Pass (`cmplog-switches-pass.cc`)
The `CmplogSwitches` pass instruments `switch` statements. It identifies `SwitchInst` instructions and inserts calls to the same `__cmplog_ins_hookX` functions used by the instruction pass. This ensures that the fuzzer can observe the switch condition and the various case values, which is crucial for navigating complex control flows.

Sources: [instrumentation/cmplog-switches-pass.cc:62-260]()

## Colorization: Taint Analysis

Colorization is the process of identifying which bytes in the input file influence specific comparison operations. This is a form of lightweight dynamic taint analysis.

### Colorization Algorithm

```mermaid
graph TD
    START["colorization(buf, len)"] --> INIT["Initialize:<br/>ranges = [0, len-1]<br/>backup = buf<br/>changed = random_replace(buf)"]
    
    INIT --> BASELINE["Execute target<br/>Get baseline checksum (get_exec_checksum)"]
    
    BASELINE --> LOOP{"ranges<br/>not empty?"}
    
    LOOP -->|Yes| POP["pop_biggest_range()"]
    POP --> APPLY["Apply changed bytes<br/>to current range in buf"]
    APPLY --> EXEC["Execute target<br/>Get checksum (get_exec_checksum)"]
    
    EXEC --> SAME{"Same<br/>path?"}
    
    SAME -->|Yes| MARK["Mark range as<br/>tainted (ok=1)"]
    MARK --> LOOP
    
    SAME -->|No| RESTORE["Restore original bytes<br/>Split range in half"]
    RESTORE --> ADD["Add sub-ranges<br/>to queue"]
    ADD --> LOOP
    
    LOOP -->|No| COLLECT["Collect all tainted ranges<br/>Create linked list of struct tainted"]
    COLLECT --> RETURN["Return struct tainted*"]
```

**Colorization Process:**

1.  **Initialization:** The `colorization` function [src/afl-fuzz-redqueen.c:297-497]() takes the input buffer and its length. It creates a `backup` of the original input and a `changed` buffer where all bytes are randomly replaced using `random_replace` [src/afl-fuzz-redqueen.c:183-199]() or `type_replace` [src/afl-fuzz-redqueen.c:202-295]().
2.  **Baseline Execution:** The target is executed with the original input to establish a baseline path checksum using `get_exec_checksum` [src/afl-fuzz-redqueen.c:172-180]().
3.  **Iterative Range Testing:** The algorithm iteratively processes ranges of bytes. It starts with the entire input as a single range via `add_range` [src/afl-fuzz-redqueen.c:300-300]().
    -   **Mutation:** For a given range, the bytes in the `buf` are replaced with the corresponding bytes from the `changed` buffer.
    -   **Execution & Checksum:** The target is executed with this modified input, and a new path checksum is obtained.
    -   **Path Comparison:**
        -   If the path checksum remains the same as the baseline, it implies that changing these bytes does not alter the execution path. This range is marked as "tainted" (meaning it's a candidate for RedQueen solving).
        -   If the path checksum changes, it means these bytes *do* affect the execution path. The range is then split into two halves, and these smaller ranges are added back to the processing queue.
4.  **Result:** The process continues until all ranges have been tested. The function returns a linked list of `struct tainted` [src/afl-fuzz-redqueen.c:480-497](), where each entry describes a contiguous range of input bytes that, when modified, do not change the execution path. These are the "colorized" regions suitable for RedQueen's input-to-state solving.

Sources: [src/afl-fuzz-redqueen.c:297-497](), [src/afl-fuzz-redqueen.c:183-295](), [src/afl-fuzz-redqueen.c:172-180]()

## Input-to-State (I2S) Solving

After colorization identifies tainted ranges, the solving stage attempts to overcome comparison barriers by replacing input bytes with logged comparison operands.

### Solving Levels (`cmplog_lvl`)

CmpLog supports three intensity levels, configured via `afl->cmplog_lvl` (default 2):

| Level | Constant | Description |
|-------|----------|-------------|
| 1 | `LVL1` | Integer solving only (`its_fuzz`) |
| 2 | `LVL2` | Integer + basic transformations (default) |
| 4 | `LVL3` | Expensive transformations (Level 3 in UI) |

Sources: [src/afl-fuzz-redqueen.c:69-75]()

### Integer Solving: `its_fuzz()`

The `its_fuzz` function [src/afl-fuzz-redqueen.c:900-1400]() is the core integer solving routine. For each tainted range and each logged comparison operand (`v0`, `v1`) from `__afl_cmp_map`, it attempts various mutations:

1.  **Direct replacement:** Replace input bytes directly with logged operands `v0` or `v1`.
2.  **Endianness handling:** Try both big-endian and little-endian byte orders for the operands.
3.  **Arithmetic variations:** Try `v0 ± offset` for small offsets (e.g., to solve `x > 10` by trying `11`).
4.  **Interesting values:** Try predefined interesting values (0, 1, -1, `MAX_INT`, `MIN_INT`, etc.).

### String/Routine Solving: `cmplog_rtn_fuzz()`

For string comparisons (hooked by the Routine Pass), the `cmplog_rtn_fuzz` function [src/afl-fuzz-redqueen.c:2000-2400]() attempts to replace tainted input regions with the logged buffer contents from `struct cmpfn_operands`. It handles:
-   **Full buffer replacement:** Replacing the tainted input region with `v0` or `v1` from the `cmpfn_operands`.
-   **Prefix/suffix matching:** Attempts to match prefixes or suffixes of the logged strings.
-   **Length-extended encoding:** Uses `cmp_extend_encoding` to generate variations of the logged strings.

Sources: [src/afl-fuzz-redqueen.c:900-1400](), [src/afl-fuzz-redqueen.c:2000-2400]()

## Transformation Detection

Transformation detection (RedQueen Level 3/4) attempts to identify and reverse transformations applied to input data before comparisons.

### Supported Transformations

| Category | Transformations |
|----------|----------------|
| Case conversion | `toupper`, `tolower` |
| Encoding | Hex, Base64, ASCII-to-Binary |
| Arithmetic | Addition, subtraction, XOR with constants |
| Bitwise | Bit shifts, rotations |

### Detection Algorithm
The system tries known transformations on input bytes and checks if the result matches a logged comparison operand. If a match is found, the inverse transformation is applied to the desired operand to generate a new input that will satisfy the comparison after the target program applies its own transformation [src/afl-fuzz-redqueen.c:1700-2000](). This is handled by functions like `detect_and_solve_transformations` [src/afl-fuzz-redqueen.c:1700-1705]().

Sources: [src/afl-fuzz-redqueen.c:1700-2000](), [src/afl-fuzz-redqueen.c:1700-1705]()

## Configuration and Tuning

### Compile-Time Options
In `include/config.h`, several macros tune CmpLog behavior:

-   `CMPLOG_COMBINE`: If defined, try to combine multiple solutions [include/config.h:93-93]().
-   `CMPLOG_CORPUS_PERCENT`: Minimum percentage of the corpus to perform CmpLog on (default 5%) [include/config.h:95-96]().
-   `CMPLOG_POSITIONS_MAX`: Maximum number of potential positions to check (default 12288) [include/config.h:98-100]().
-   `CMPLOG_FAIL_MAX`: Maximum allowed failures per comparison value (default 96) [include/config.h:102-103]().

### Runtime Environment Variables
-   `AFL_LLVM_CMPLOG`: Enable CmpLog instrumentation during compilation [src/afl-cc.c:178-178](), [include/envs.h:88-88]().
-   `AFL_CMPLOG_ONLY_NEW`: Only run CmpLog on new coverage finds [include/envs.h:36-37]().
-   `AFL_CMPLOG_DEBUG`: Enable verbose debugging for RedQueen solving [include/envs.h:37-38]().

Sources: [include/config.h:92-103](), [include/envs.h:31-100](), [src/afl-cc.c:178-178]()

---

# Page: LAF-Intel and Compare Transformation

# LAF-Intel and Compare Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [instrumentation/afl-llvm-dict2file.so.cc](instrumentation/afl-llvm-dict2file.so.cc)
- [instrumentation/cmplog-instructions-pass.cc](instrumentation/cmplog-instructions-pass.cc)
- [instrumentation/cmplog-routines-pass.cc](instrumentation/cmplog-routines-pass.cc)
- [instrumentation/cmplog-switches-pass.cc](instrumentation/cmplog-switches-pass.cc)
- [instrumentation/compare-transform-pass.so.cc](instrumentation/compare-transform-pass.so.cc)
- [instrumentation/split-compares-pass.so.cc](instrumentation/split-compares-pass.so.cc)
- [instrumentation/split-switches-pass.so.cc](instrumentation/split-switches-pass.so.cc)
- [test/test-compcov.c](test/test-compcov.c)
- [test/test-floatingpoint.c](test/test-floatingpoint.c)
- [test/test-fp_cases.c](test/test-fp_cases.c)

</details>



## Purpose and Scope

This page documents the LAF-Intel (Large Array Fuzzing - Intelligence) instrumentation passes in AFL++, which transform comparison operations to improve fuzzing effectiveness. LAF-Intel consists of three LLVM passes that split complex comparisons into simpler byte-level operations, making it easier for the fuzzer to solve hard-to-satisfy conditions by providing incremental feedback.

For general LLVM instrumentation options, see [LLVM-based Instrumentation](2.2). For other advanced features like CMPLOG that provide alternative approaches to comparison handling via runtime logging, see [CmpLog and RedQueen](7.1).

## Overview

LAF-Intel addresses a fundamental challenge in coverage-guided fuzzing: complex multi-byte comparisons create large gaps in the input space that random mutations struggle to bridge. For example, a comparison like `if (input == 0x12345678)` requires the fuzzer to guess the exact 4-byte value, which has a 1 in 4.2 billion chance with random mutation.

LAF-Intel transforms these operations into sequences of smaller comparisons (typically 8-bit) that provide incremental feedback to the fuzzer. This granular feedback allows the fuzzer to make progress toward satisfying the full comparison through successive refinements (e.g., finding the first byte, then the second, etc.).

The LAF-Intel suite comprises three complementary instrumentation passes:

| Pass File | Class | Primary Purpose | Individual Enable Variable |
|-----------|-------|-----------------|---------------------------|
| `compare-transform-pass.so.cc` | `CompareTransform` | Transforms `strcmp`/`memcmp`/`strncmp` etc. calls into byte loops | `AFL_LLVM_LAF_TRANSFORM_COMPARES` |
| `split-compares-pass.so.cc` | `SplitComparesTransform` | Splits wide integer and floating-point `ICmpInst`/`FCmpInst` into narrower chains | `AFL_LLVM_LAF_SPLIT_COMPARES` (integers), `AFL_LLVM_LAF_SPLIT_FLOATS` (floats) |
| `split-switches-pass.so.cc` | `SplitSwitchesTransform` | Converts `SwitchInst` to binary search trees; also transforms `strcmp`/`memcmp` calls | `AFL_LLVM_LAF_SPLIT_SWITCHES` |

Setting `AFL_LLVM_LAF_ALL=1` enables all three passes at once.

Sources: [instrumentation/compare-transform-pass.so.cc:62-79](), [instrumentation/split-compares-pass.so.cc:56-151](), [instrumentation/split-switches-pass.so.cc:58-90]()

## Architecture and Pass Integration

The following diagram illustrates how the LAF-Intel passes sit within the compilation pipeline and the transformations they apply to LLVM IR.

**LAF-Intel Transformation Logic**
```mermaid
graph TB
    subgraph "Compilation Pipeline"
        SRC["Source Code<br/>with comparisons"]
        CLANG["afl-clang-fast/lto<br/>AFL_LLVM_LAF_ALL=1"]
        PM["LLVM Pass Manager"]
    end
    
    subgraph "LAF-Intel Transformation Passes"
        CT["CompareTransform<br/>compare-transform-pass.so.cc"]
        SC["SplitComparesTransform<br/>split-compares-pass.so.cc"]
        SS["SplitSwitchesTransform<br/>split-switches-pass.so.cc"]
    end
    
    subgraph "Target Operations"
        STRCMP["strcmp/memcmp<br/>library calls"]
        ICMP["ICmpInst<br/>integer comparisons"]
        FCMP["FCmpInst<br/>float comparisons"]
        SWITCH["SwitchInst<br/>switch statements"]
    end
    
    subgraph "Transformed Code"
        BYTE["Byte-by-byte<br/>comparison loops"]
        NESTED["Nested ICmp<br/>on smaller chunks"]
        TREE["Binary search tree<br/>or cascading ifs"]
    end
    
    SRC --> CLANG
    CLANG --> PM
    PM --> CT
    PM --> SC
    PM --> SS
    
    CT --> STRCMP
    SC --> ICMP
    SC --> FCMP
    SS --> SWITCH
    
    STRCMP --> BYTE
    ICMP --> NESTED
    FCMP --> NESTED
    SWITCH --> TREE
    
    BYTE --> INSTR["Instrumented Binary"]
    NESTED --> INSTR
    TREE --> INSTR
```

All three passes register with LLVM's pass manager via `llvmGetPassPluginInfo()`. On LLVM 16+, `CompareTransform` and `SplitComparesTransform` register at `registerOptimizerEarlyEPCallback` [instrumentation/compare-transform-pass.so.cc:91-93](), [instrumentation/split-compares-pass.so.cc:162-164](). On older versions they use `registerOptimizerLastEPCallback`. Each pass calls `initInstrumentList()` to respect `AFL_LLVM_ALLOWLIST`/`AFL_LLVM_DENYLIST` [instrumentation/compare-transform-pass.so.cc:67-67](), [instrumentation/split-compares-pass.so.cc:62-62]().

Sources: [instrumentation/compare-transform-pass.so.cc:83-131](), [instrumentation/split-compares-pass.so.cc:155-180](), [instrumentation/split-switches-pass.so.cc:94-120]()

## Compare Transformation Pass

The `CompareTransform` pass intercepts calls to standard C library comparison functions and replaces them with instrumented byte-by-byte comparison loops. This transformation provides fine-grained coverage feedback for string and memory comparisons.

### Transformed Functions

```mermaid
graph LR
    subgraph "Standard Library Functions"
        strcmp["strcmp"]
        memcmp["memcmp"]
        strncmp["strncmp"]
        strcasecmp["strcasecmp"]
        strncasecmp["strncasecmp"]
        variants["xmlStrcmp<br/>g_strcmp0<br/>curl_strequal<br/>etc."]
    end
    
    subgraph "Transformation"
        transform["CompareTransform::transformCmps"]
    end
    
    subgraph "Instrumented Loops"
        byteloop["Byte-by-byte<br/>comparison with<br/>early termination"]
        caseloop["Case-insensitive<br/>byte comparison<br/>with tolower"]
    end
    
    strcmp --> transform
    memcmp --> transform
    strncmp --> transform
    variants --> transform
    strcasecmp --> transform
    strncasecmp --> transform
    
    transform --> byteloop
    transform --> caseloop
```

### Implementation Details

The pass identifies `CallInst` instructions targeting comparison functions and replaces them with equivalent inline code.

1.  **Identification**: Scans all `CallInst` instructions for target function names like `strcmp`, `memcmp`, `strncmp`, `strcasecmp`, and `strncasecmp` [instrumentation/compare-transform-pass.so.cc:167-212]().
2.  **Validation**: Checks function type, calling convention (`llvm::CallingConv::C`), and argument count/types [instrumentation/compare-transform-pass.so.cc:177-181]().
3.  **Constant detection**: Resolves string operands from literals and global variables [instrumentation/compare-transform-pass.so.cc:326-428]().
4.  **Loop generation**: Creates a byte-by-byte comparison loop with early exit. Each byte comparison generates a separate basic block, creating distinct edges in the control flow graph [instrumentation/compare-transform-pass.so.cc:468-760]().
5.  **Replacement**: Substitutes the original `CallInst` with the loop; phi nodes wire together results.

For `memcmp`/`strncmp`/`strncasecmp`, if the length operand is a compile-time `ConstantInt`, the comparison can be fully unrolled. If the length is not a constant and the function is `memcmp`, the pass skips the transformation [instrumentation/compare-transform-pass.so.cc:284-300]().

Sources: [instrumentation/compare-transform-pass.so.cc:133-460](), [instrumentation/compare-transform-pass.so.cc:468-760]()

## Split Compares Pass

The `SplitComparesTransform` pass recursively splits integer and floating-point comparison instructions into nested comparisons on smaller data chunks.

### Splitting Algorithm

```mermaid
graph TD
    START["ICmpInst or FCmpInst<br/>operand width > target_bitwidth"]
    
    SIMPLIFY["Simplification Phase"]
    SIMPLIFY_EQ["simplifyOrEqualsCompare<br/>ULE/UGE/SLE/SGE -> ULT/UGT/SLT/SGT"]
    SIMPLIFY_SIGN["simplifySignedCompare<br/>SLT/SGT -> ULT/UGT with sign check"]
    
    SPLIT["Split Phase"]
    EXTRACT_HI["Extract high bits<br/>shift right"]
    EXTRACT_LO["Extract low bits<br/>mask or truncate"]
    
    RECURSE["Recursive split<br/>until target_bitwidth"]
    
    COMBINE["Combine results<br/>nested select or branch"]
    
    DONE["Transformed comparison"]
    
    START --> SIMPLIFY
    SIMPLIFY --> SIMPLIFY_EQ
    SIMPLIFY --> SIMPLIFY_SIGN
    SIMPLIFY_EQ --> SPLIT
    SIMPLIFY_SIGN --> SPLIT
    
    SPLIT --> EXTRACT_HI
    SPLIT --> EXTRACT_LO
    
    RECURSE --> COMBINE
    COMBINE --> DONE
```

### Implementation Details

The pass splits comparisons until each sub-comparison operates on at most `target_bitwidth` bits (default: 8) [instrumentation/split-compares-pass.so.cc:71]().

-   **Integer Comparisons**: Wide `ICmpInst` (e.g., 32-bit or 64-bit) are split into chains of smaller comparisons. The `splitCompare` function handles the recursive splitting logic [instrumentation/split-compares-pass.so.cc:575-860]().
-   **Floating-Point Comparisons**: `FCmpInst` are transformed to their integer bit representations before splitting. The `simplifyFPCompares()` method handles IEEE 754 floating-point semantics, including sign bits and ordered/unordered predicates [instrumentation/split-compares-pass.so.cc:184-234]().
-   **Simplification**: Before splitting, `simplifyOrEqualsCompare` converts non-strict predicates (e.g., `ULE`) into strict ones (`ULT`) combined with equality checks [instrumentation/split-compares-pass.so.cc:331-410](). `simplifySignedCompare` converts signed comparisons to unsigned by introducing sign-bit checks [instrumentation/split-compares-pass.so.cc:412-534]().

Sources: [instrumentation/split-compares-pass.so.cc:56-151](), [instrumentation/split-compares-pass.so.cc:184-234](), [instrumentation/split-compares-pass.so.cc:331-573](), [instrumentation/split-compares-pass.so.cc:575-860]()

## Code Entity Mapping

The following diagram maps the logical LAF-Intel components to their specific code entities and the IR instructions they target.

**Entity and Data Flow Mapping**
```mermaid
graph TB
    subgraph "Pass Implementation"
        CT["CompareTransform<br/>(compare-transform-pass.so.cc)"]
        SC["SplitComparesTransform<br/>(split-compares-pass.so.cc)"]
        SS["SplitSwitchesTransform<br/>(split-switches-pass.so.cc)"]
    end

    subgraph "Core Methods"
        CT_TRANS["CompareTransform::transformCmps"]
        SC_SAS["SplitComparesTransform::simplifyAndSplit"]
        SC_FP["SplitComparesTransform::simplifyFPCompares"]
        SS_CONV["SplitSwitchesTransform::switchConvert"]
    end

    subgraph "IR Targets"
        CALLINST["CallInst<br/>(strcmp/memcmp)"]
        ICMPINST["ICmpInst"]
        FCMPINST["FCmpInst"]
        SWITCHINST["SwitchInst"]
    end

    CT --> CT_TRANS
    SC --> SC_SAS
    SC --> SC_FP
    SS --> SS_CONV

    CT_TRANS --> CALLINST
    SC_SAS --> ICMPINST
    SC_FP --> FCMPINST
    SS_CONV --> SWITCHINST
```

Sources: [instrumentation/compare-transform-pass.so.cc:62-79](), [instrumentation/split-compares-pass.so.cc:56-151](), [instrumentation/split-switches-pass.so.cc:123-162]()

## CmpLog Comparison

While LAF-Intel modifies the control flow graph to expose comparison progress, **CmpLog** (Comparison Logging) takes a different approach by logging the values of comparison operands at runtime.

- **CmpLogInstructions**: Hooks `ICmpInst` to log operands to `__afl_cmp_map` [instrumentation/cmplog-instructions-pass.cc:67-81](). It specifically skips loop conditions to reduce noise [instrumentation/cmplog-instructions-pass.cc:126-141]().
- **CmpLogRoutines**: Hooks standard library calls like `memcmp` and `strcmp` using wrappers like `__cmplog_rtn_hook` [instrumentation/cmplog-routines-pass.cc:113-144]().
- **CmplogSwitches**: Hooks `SwitchInst` to log the condition value against case constants [instrumentation/cmplog-switches-pass.cc:179-187]().

Sources: [instrumentation/cmplog-instructions-pass.cc:67-243](), [instrumentation/cmplog-routines-pass.cc:101-220](), [instrumentation/cmplog-switches-pass.cc:118-189]()

## Configuration and Usage

Enable LAF-Intel during target compilation by setting environment variables before invoking the AFL++ compiler:

| Environment Variable | Effect |
|---------------------|--------|
| `AFL_LLVM_LAF_ALL=1` | Enables all LAF-Intel passes |
| `AFL_LLVM_LAF_TRANSFORM_COMPARES=1` | Enables `CompareTransform` only |
| `AFL_LLVM_LAF_SPLIT_COMPARES=1` | Enables `SplitComparesTransform` for integer comparisons |
| `AFL_LLVM_LAF_SPLIT_FLOATS=1` | Enables floating-point splitting |
| `AFL_LLVM_LAF_SPLIT_SWITCHES=1` | Enables switch splitting |

Typical usage with LTO mode:

```bash
export AFL_LLVM_LAF_ALL=1
CC=afl-clang-lto CXX=afl-clang-lto++ ./configure
make
```

Sources: [instrumentation/compare-transform-pass.so.cc:83-131](), [instrumentation/split-compares-pass.so.cc:155-180](), [instrumentation/split-switches-pass.so.cc:94-120]()

---

# Page: Persistent Mode and Performance Optimizations

# Persistent Mode and Performance Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.custom-format.py](.custom-format.py)
- [benchmark/COMPARISON.md](benchmark/COMPARISON.md)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/benchmark-results.jsonl](benchmark/benchmark-results.jsonl)
- [benchmark/benchmark.ipynb](benchmark/benchmark.ipynb)
- [benchmark/benchmark.py](benchmark/benchmark.py)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [include/hash.h](include/hash.h)
- [include/xxhash.h](include/xxhash.h)
- [instrumentation/README.cmplog.md](instrumentation/README.cmplog.md)
- [instrumentation/README.gcc_plugin.md](instrumentation/README.gcc_plugin.md)
- [instrumentation/README.laf-intel.md](instrumentation/README.laf-intel.md)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [instrumentation/README.persistent_mode.md](instrumentation/README.persistent_mode.md)
- [instrumentation/afl-gcc-cmplog-pass.so.cc](instrumentation/afl-gcc-cmplog-pass.so.cc)
- [instrumentation/afl-gcc-cmptrs-pass.so.cc](instrumentation/afl-gcc-cmptrs-pass.so.cc)
- [instrumentation/afl-gcc-common.h](instrumentation/afl-gcc-common.h)
- [instrumentation/afl-gcc-pass.so.cc](instrumentation/afl-gcc-pass.so.cc)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [src/afl-performance.c](src/afl-performance.c)
- [utils/libdislocator/Makefile](utils/libdislocator/Makefile)
- [utils/libdislocator/libdislocator.so.c](utils/libdislocator/libdislocator.so.c)
- [utils/libtokencap/Makefile](utils/libtokencap/Makefile)
- [utils/libtokencap/libtokencap.so.c](utils/libtokencap/libtokencap.so.c)
- [utils/persistent_mode/persistent_demo_new.c](utils/persistent_mode/persistent_demo_new.c)
- [utils/persistent_mode/test-instr.c](utils/persistent_mode/test-instr.c)

</details>



This page describes AFL++'s persistent mode feature and various performance optimization techniques that can significantly accelerate fuzzing campaigns. Persistent mode allows a target to process multiple test cases within a single process execution, eliminating the overhead of process creation. Combined with shared memory test case delivery and other optimizations, these features can achieve speedups of 5-20x compared to traditional fork-exec fuzzing.

## Overview of Performance Bottlenecks

Traditional fuzzing requires creating a new process for each test case via `fork()` and `execve()`, which introduces significant overhead:

- **Process creation**: `fork()` + `execve()` system calls.
- **Memory initialization**: Loading binary, libraries, and data.
- **Shared memory attachment**: Connecting to the AFL++ coverage map.
- **Startup code**: Executing constructors, initializers, and setup routines.

Persistent mode and related optimizations minimize or eliminate these costs by allowing the target to execute multiple iterations within a single process, receive test cases via shared memory instead of files, and defer forkserver initialization until after expensive setup [instrumentation/README.persistent_mode.md:83-96]().

Sources: [instrumentation/README.persistent_mode.md:5-15](), [instrumentation/README.persistent_mode.md:83-96]()

## Persistent Mode Architecture

### Standard Fuzzing vs Persistent Mode Execution

In persistent mode, AFL++ fuzzes a target multiple times in a single forked process. This requires that the target can be called in one or more functions and that its state can be completely reset between runs to avoid resource leaks or state pollution [instrumentation/README.persistent_mode.md:5-15](). The fuzzer core relies on efficient hashing of coverage data, switching from Murmur to `xxh3` for a 30% performance gain in coverage processing [src/afl-performance.c:82-83]().

**Diagram: Standard vs Persistent Mode Execution Flow**
```mermaid
sequenceDiagram
    participant Fuzzer as "afl-fuzz"
    participant Fork as "afl_forkserver_t"
    participant Target as "Target Process"
    
    Note over Fuzzer,Target: "Standard Mode (one iteration per process)"
    Fuzzer->>Fork: "afl_fsrv_run_target()"
    Fork->>Target: "fork() new process"
    Fuzzer->>Target: "Write test case to file/stdin"
    Target->>Target: "Process input"
    Target->>Target: "exit()"
    Fork->>Fuzzer: "Report status"
    
    Note over Fuzzer,Target: "Persistent Mode (N iterations per process)"
    Fuzzer->>Fork: "afl_fsrv_run_target()"
    Fork->>Target: "fork() new process"
    loop "__AFL_LOOP(1000)"
        Fuzzer->>Target: "Deliver test case (shm/file)"
        Target->>Target: "Process input"
        Target->>Fuzzer: "Coverage via trace_bits"
        Note over Target: "Continue to next iteration"
    end
    Target->>Target: "exit() after N iterations"
    Fork->>Fuzzer: "Report status"
```

Sources: [instrumentation/README.persistent_mode.md:5-15](), [instrumentation/README.persistent_mode.md:130-148](), [src/afl-performance.c:82-83]()

### The `__AFL_LOOP()` Macro

Persistent mode is enabled by wrapping the fuzzing target code with the `__AFL_LOOP(N)` macro. The numerical value controls the maximum number of iterations before AFL++ restarts the process from scratch to minimize the impact of memory leaks [instrumentation/README.persistent_mode.md:150-155]().

```c
// Typical persistent mode harness structure
main() {
  // Initialization code here
  __AFL_INIT(); // Optional: deferred forkserver

  while (__AFL_LOOP(10000)) {
    // Read input and call target
    target_function(buf, len);
  }
}
```

If the compiler is not `afl-clang-fast` or `afl-gcc-fast`, the macro can be shimmed to read from stdin for compatibility [instrumentation/README.persistent_mode.md:70-79]().

Sources: [instrumentation/README.persistent_mode.md:39-51](), [instrumentation/README.persistent_mode.md:70-79](), [instrumentation/README.persistent_mode.md:139-148]()

## Shared Memory Test Case Passing (shmem_fuzz)

Shared memory fuzzing provides a further speed multiplier by receiving data via shared memory instead of stdin or files. This is a further speed multiplier of about 2x [instrumentation/README.persistent_mode.md:172-174]().

### Architecture and Data Flow

**Diagram: Shared Memory Fuzzing Data Flow**
```mermaid
graph TB
    subgraph FuzzerSpace ["afl-fuzz Core"]
        Fuzzer["afl_state_t"]
        Mutator["Mutation Engine"]
    end

    subgraph ShmRegions ["Shared Memory Regions"]
        ShmFuzz["__afl_fuzz_ptr"]
        ShmCov["__afl_area_ptr (trace_bits)"]
    end

    subgraph TargetSpace ["Target Process (instrumented)"]
        TargetMain["main()"]
        AFLLoop["__AFL_LOOP"]
    end

    Mutator -->|"Write Input"| ShmFuzz
    TargetMain -->|"Initialize"| ShmFuzz
    TargetMain -->|"Map"| ShmCov
    AFLLoop -->|"Read __afl_fuzz_len"| ShmFuzz
    TargetSpace -->|"Update coverage"| ShmCov
    Fuzzer -->|"Read coverage"| ShmCov
```

### Implementation Details

The target harness uses specific macros to access the shared memory buffer and length. `__AFL_FUZZ_INIT()` must be called after includes, and `__AFL_FUZZ_TESTCASE_BUF` should be assigned before the loop [instrumentation/README.persistent_mode.md:181-189]().

| Macro | Purpose |
| :--- | :--- |
| `__AFL_FUZZ_INIT()` | Initializes the shared memory structures [instrumentation/README.persistent_mode.md:181](). |
| `__AFL_FUZZ_TESTCASE_BUF` | Pointer to the test case data in shared memory [instrumentation/README.persistent_mode.md:188](). |
| `__AFL_FUZZ_TESTCASE_LEN` | Variable containing the length of the current test case [instrumentation/README.persistent_mode.md:194](). |

Sources: [instrumentation/README.persistent_mode.md:181-197](), [instrumentation/README.persistent_mode.md:36-41]()

## Deferred Forkserver Initialization

If a binary performs time-consuming initialization (e.g., parsing configs) before reaching fuzzed data, it is beneficial to defer the forkserver initialization until after these steps [instrumentation/README.persistent_mode.md:81-96]().

### Using `__AFL_INIT()`

The `__AFL_INIT()` macro allows the forkserver to start at a specific location in the code. This eliminates the OS, linker, and libc-level costs of executing the startup code for every new fork [instrumentation/README.persistent_mode.md:113-120]().

**Key Constraints for Placement:**
- Before any access to the fuzzed input [instrumentation/README.persistent_mode.md:112]().
- Before creation of vital threads or child processes [instrumentation/README.persistent_mode.md:103-104]().
- Before initialization of timers via `setitimer()` [instrumentation/README.persistent_mode.md:106]().

Sources: [instrumentation/README.persistent_mode.md:81-120]()

## Performance Tuning and Benchmarking

### CPU Affinity and System Configuration

For maximum performance, AFL++ requires proper system tuning. The `benchmark.py` tool checks for these optimizations, such as CPU frequency scaling and ASLR settings [benchmark/benchmark.py:110-115]().

| Check/Config | Purpose | Reference |
| :--- | :--- | :--- |
| **CPU Scaling** | Ensures CPU is at max frequency | [benchmark/benchmark.py:163-165]() |
| **ASLR** | Checks `kernel.randomize_va_space` | [benchmark/benchmark.py:113-114]() |
| **Kernel Mitigations** | Checks for `mitigations=off` in cmdline | [benchmark/benchmark.py:107-108]() |

Sources: [benchmark/benchmark.py:106-115](), [benchmark/benchmark.py:162-168]()

### The Benchmark Tool

The `benchmark/benchmark.py` script automates performance testing across different modes and targets. It collects metrics like `execs_per_sec` and `execs_total` [benchmark/benchmark.py:25-28]().

**Code Entity to System Name Mapping**
```mermaid
graph LR
    subgraph BenchmarkCode ["benchmark.py Entities"]
        TargetClass["Target"]
        RunClass["Run"]
        ModeEnum["Mode"]
    end

    subgraph SystemConcepts ["System Concepts"]
        FuzzHarness["Fuzzing Harness"]
        PerfMetrics["Performance Metrics"]
        Parallelism["Parallel Fuzzing Strategy"]
    end

    TargetClass --- FuzzHarness
    RunClass --- PerfMetrics
    ModeEnum --- Parallelism
```

Sources: [benchmark/benchmark.py:15-30](), [benchmark/benchmark.py:52-55]()

### Performance Metrics and Comparisons

Real-world performance varies significantly by hardware. The `benchmark-results.jsonl` file provides raw data for various setups, demonstrating the massive speedup provided by `test-instr-persist-shmem` compared to standard `test-instr` [benchmark/benchmark-results.jsonl:1-2]().

| Target | Mode | Execs/Sec (Example) |
| :--- | :--- | :--- |
| `test-instr` | Singlecore | ~9,845 [benchmark/benchmark-results.jsonl:1]() |
| `test-instr-persist-shmem` | Singlecore | ~125,682 [benchmark/benchmark-results.jsonl:2]() |
| `test-instr-persist-shmem` | Multicore (12 workers) | ~1,053,087 [benchmark/benchmark-results.jsonl:14]() |

Sources: [benchmark/benchmark-results.jsonl:1-17](), [benchmark/COMPARISON.md:6-9]()

## Summary of Optimization Techniques

| Technique | Implementation | Benefit |
| :--- | :--- | :--- |
| **Persistent Mode** | `while (__AFL_LOOP(N))` | Eliminates `fork()` overhead per input; up to 20x speedup [instrumentation/README.persistent_mode.md:7-8](). |
| **Deferred Forkserver** | `__AFL_INIT()` | Skips expensive one-time initialization [instrumentation/README.persistent_mode.md:94-96](). |
| **Shmem Fuzzing** | `__AFL_FUZZ_INIT()` | Replaces file/stdin I/O with shared memory; ~2x speedup [instrumentation/README.persistent_mode.md:172-174](). |
| **Allocator Optimization** | `libdislocator.so` | Abusive allocator to catch heap bugs faster [utils/libdislocator/libdislocator.so.c:17-20](). |
| **Token Extraction** | `libtokencap.so` | Automatically extracts tokens from `strcmp`/`memcmp` [utils/libtokencap/libtokencap.so.c:17-19](). |
| **Efficient Hashing** | `XXH3_64bits` | Faster coverage map processing [src/afl-performance.c:82-96]() |

Sources: [instrumentation/README.persistent_mode.md:5-15](), [instrumentation/README.persistent_mode.md:81-96](), [instrumentation/README.persistent_mode.md:172-197](), [utils/libdislocator/libdislocator.so.c:1-20](), [utils/libtokencap/libtokencap.so.c:1-19](), [src/afl-performance.c:82-96]()

---

# Page: Coverage Variants

# Coverage Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/env_variables.md](docs/env_variables.md)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/PathCoverage.h](instrumentation/PathCoverage.h)
- [instrumentation/README.instrument_list.md](instrumentation/README.instrument_list.md)
- [instrumentation/README.lto.md](instrumentation/README.lto.md)
- [instrumentation/SanitizerCoverageLTO.so.cc](instrumentation/SanitizerCoverageLTO.so.cc)
- [instrumentation/SanitizerCoveragePCGUARD.so.cc](instrumentation/SanitizerCoveragePCGUARD.so.cc)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [instrumentation/afl-llvm-common.cc](instrumentation/afl-llvm-common.cc)
- [instrumentation/afl-llvm-common.h](instrumentation/afl-llvm-common.h)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)
- [test/test-llvm-lto-path.c](test/test-llvm-lto-path.c)
- [test/test-llvm-lto-path.sh](test/test-llvm-lto-path.sh)
- [test/test-llvm-pcguard-path.sh](test/test-llvm-pcguard-path.sh)

</details>



This document describes the advanced coverage tracking modes available in AFL++. Beyond the classic edge coverage model, AFL++ provides variants that differentiate paths based on execution order (N-gram), call context (CTX), and counter behavior (NeverZero). These variants improve fuzzing effectiveness by providing more granular feedback about program state transitions.

## Overview

AFL++ supports multiple coverage tracking strategies that can be combined with base instrumentation modes like PCGUARD or LTO. These variants help the fuzzer distinguish between different execution contexts that would otherwise appear identical in a simple edge bitmap.

| Variant | Environment Variable | Purpose |
| :--- | :--- | :--- |
| **N-gram** | `AFL_LLVM_NGRAM_SIZE` | Tracks sequences of N edges to capture execution patterns. |
| **CTX** | `AFL_LLVM_CTX` | Distinguishes edges based on the full call stack context. |
| **Caller** | `AFL_LLVM_CALLER` | Differentiates edges based on the immediate caller function. |
| **K-CTX** | `AFL_LLVM_CTX_K` | Configurable-depth context sensitivity (1 to 32 levels). |
| **NeverZero** | `AFL_LLVM_SKIP_NEVERZERO` | Optimizes counter increments to avoid the 255→0 wrap-around problem. |
| **Path** | `AFL_LLVM_LTO_PATH` | Ball-Larus acyclic path coverage within functions. |
| **C11** | `AFL_LLVM_C11` | Uses function local variable counts as a scheduling signal. |

Sources: [instrumentation/SanitizerCoveragePCGUARD.so.cc:112-115](), [include/envs.h:89-91](), [include/envs.h:104-105](), [docs/Changelog.md:30-33](), [docs/env_variables.md:144-150]()

## N-gram Coverage

N-gram coverage extends the classic edge coverage (which only considers the current and previous block) by tracking a sequence of $N$ previous locations. This allows the fuzzer to distinguish paths like `A -> B -> C` from `D -> B -> C`. The size is configured via `AFL_LLVM_NGRAM_SIZE` (values 2 to 16).

### N-gram Implementation Logic

The N-gram implementation maintains a circular buffer of previous locations. During the instrumentation of a basic block, the pass generates code to XOR these previous locations together with the current location to find the bitmap index.

**N-gram Data Flow and Code Entities**
```mermaid
graph TD
    subgraph "Instrumentation_State_Memory"
        PREV_LOCS["PREV_LOC_T / PrevLocTy"]
    end

    subgraph "AFLCoverage_run_Logic"
        CUR_LOC["cur_loc (Random ID)"]
        XOR_OPS["XOR Logic (Vectorized)"]
    end

    subgraph "Bitmap_Update"
        MAP_PTR["__afl_area_ptr"]
        INCR["Counter Increment (NeverZero)"]
    end

    PREV_LOCS -- "Stored in VectorType" --> XOR_OPS
    CUR_LOC --> XOR_OPS
    XOR_OPS -- "Compute Index" --> MAP_PTR
    MAP_PTR --> INCR
```

**Key Implementation Details:**
- **Size Limits**: The maximum N-gram size is defined by `NGRAM_SIZE_MAX` (typically 16).
- **Storage**: Previous locations are handled via `VectorType` in LLVM to allow fast updates.
- **Vectorization**: AFL++ uses LLVM vector intrinsics to perform the XOR operations across the N-gram array efficiently.

Sources: [include/envs.h:104](), [docs/env_variables.md:144-147]()

## Context-Sensitive Coverage (CTX)

Context-sensitive coverage differentiates edges based on the calling context. An edge `A -> B` inside function `foo()` is treated as distinct from the same edge `A -> B` when `foo()` is called from a different location.

### CTX vs. Caller vs. K-CTX

AFL++ provides three levels of context sensitivity:

1.  **CTX (`AFL_LLVM_CTX`)**: Uses a hash of the entire call stack.
2.  **Caller (`AFL_LLVM_CALLER`)**: Uses only the ID of the immediate caller function.
3.  **K-CTX (`AFL_LLVM_CTX_K`)**: A generalization where $K$ specifies the number of callers to include in the context hash.

**Context Sensitivity Mapping**
```mermaid
graph LR
    subgraph "Call_Stack_Entities"
        FUNC_A["Function A"] --> FUNC_B["Function B"]
        FUNC_B --> FUNC_C["Function C"]
    end

    subgraph "AFLCoverage_Context_Logic"
        ID_A["ID(A)"]
        ID_B["ID(B)"]
        CTX_K["PrevCallerTy (K-CTX)"]
    end

    subgraph "Edge_Tracking"
        EDGE["Edge X -> Y in Function C"]
        FINAL_IDX["__afl_area_ptr[Index]"]
    end

    FUNC_A --> ID_A
    FUNC_B --> ID_B
    ID_A --> CTX_K
    ID_B --> CTX_K
    CTX_K --> FINAL_IDX
    EDGE --> FINAL_IDX
```

Sources: [include/envs.h:89-91](), [docs/env_variables.md:148-150](), [docs/Changelog.md:104-109]()

## NeverZero Counter Logic

In standard AFL, edge counters in the shared memory bitmap are 8-bit. A significant problem occurs when a counter reaches 255 and increments to 256, wrapping back to 0. The fuzzer might interpret this as the edge never having been visited.

### The NeverZero Solution

AFL++ implements "NeverZero" logic to ensure that once an edge is hit, its counter stays in the range `[1, 255]`.

**Implementation (LLVM IR level):**
The instrumentation adds a check after the increment. If the result is 0, it is forced to 1. This prevents the "wrap-around to zero" bug where a frequently hit edge appears unvisited.

**Configuration:**
- This is enabled by default in most LLVM modes.
- It can be disabled by setting `AFL_LLVM_SKIP_NEVERZERO=1`.
- In `SanitizerCoveragePCGUARD.so.cc`, the `skip_nozero` variable is used to control this behavior [instrumentation/SanitizerCoveragePCGUARD.so.cc:112]().
- The fuzzer-side bitmap classification logic uses `count_class_lookup8` to bucket hit counts, ensuring that small changes in high hit counts don't necessarily trigger "new coverage" unless they cross a bucket boundary.

Sources: [instrumentation/SanitizerCoveragePCGUARD.so.cc:112](), [include/envs.h:107](), [docs/env_variables.md:154-157]()

## Path Coverage (Ball-Larus)

Enabled via `AFL_LLVM_LTO_PATH` (or `AFL_LLVM_PATH`), this mode provides per-function path coverage in addition to edge coverage [docs/Changelog.md:104-106](). It implements the Ball-Larus algorithm to assign unique IDs to acyclic paths within a function [instrumentation/PathCoverage.h:25-32]().

### Path Analysis Logic
The `PathAnalysis` class performs the following steps:
1. **Exit Point Identification**: Identifies `ReturnInst`, `ResumeInst`, `UnreachableInst`, and `noreturn` calls [instrumentation/PathCoverage.h:138-172]().
2. **Back-edge Detection**: Uses an iterative DFS to identify back-edges and strip them to form a Directed Acyclic Graph (DAG) [instrumentation/PathCoverage.h:176-178]().
3. **NumPaths Calculation**: Bottom-up calculation of the number of paths from each basic block to the function exits [instrumentation/PathCoverage.h:200-201]().
4. **Edge Value Assignment**: Assigns prefix-sum values to edges so that the sum of edge values along any path equals a unique path ID [instrumentation/PathCoverage.h:95-98]().

### Path Modes (Levels)
The `level_` parameter in `PathAnalysis` determines how aggressively to collapse "guard-only" basic blocks (blocks containing only condition checks like loads, comparisons, and branches) [instrumentation/PathCoverage.h:33-41]():
- **Level 1 (Relaxed)**: Collapses every guard-only BB via `max()` instead of `sum()`. This causes short-circuiting logic (`&&`, `||`) to collapse into a single decision [instrumentation/PathCoverage.h:34-37]().
- **Level 2 (Restricted)**: Collapses only 2-successor guard-only BBs. Switches and indirect branches retain their full path-multiplying effect [instrumentation/PathCoverage.h:38-39]().
- **Level 3 (Strict)**: Full Ball-Larus; every IR-level acyclic path is unique [instrumentation/PathCoverage.h:40-41]().

**Path Coverage Analysis Flow**
```mermaid
graph TD
    subgraph "PathAnalysis::analyze"
        F["llvm::Function"] --> EXITS["Identify Exit Points"]
        EXITS --> DFS["findBackEdges (Iterative DFS)"]
        DFS --> DAG["Construct Forward DAG"]
        DAG --> NUM_PATHS["computeNumPaths (Bottom-up)"]
        NUM_PATHS --> EDGE_VALS["assignEdgeValues"]
    end

    subgraph "Instrumentation_Emission"
        EDGE_VALS --> EMIT["Inject Path-ID Updates"]
        EMIT --> BITMAP["__afl_area_ptr[global_id + path_id]"]
    end
```

Sources: [instrumentation/PathCoverage.h:25-106](), [instrumentation/PathCoverage.h:138-201](), [docs/Changelog.md:104-110]()

## LTO Mode Coverage Variants

When using `afl-clang-lto`, coverage is applied at link-time, allowing for collision-free instrumentation.

The `ModuleSanitizerCoverageLTO` class supports several variants:
- **Inline 8-bit Counters**: Increments a dedicated 8-bit counter for every edge via `ClInline8bitCounters` [instrumentation/SanitizerCoverageLTO.so.cc:112-115]().
- **Inline Boolean Flags**: Sets a boolean flag for every edge instead of a counter via `ClInlineBoolFlag` [instrumentation/SanitizerCoverageLTO.so.cc:117-120]().
- **Pruning**: Redundant blocks can be pruned via `ClPruneBlocks` to reduce overhead [instrumentation/SanitizerCoverageLTO.so.cc:122-125]().
- **Thread-Safe Counters**: Can be activated with `AFL_LLVM_THREADSAFE_INST=1`. This provides better precision in multi-threaded apps by using atomic increments, though it may disable NeverZero optimizations [instrumentation/SanitizerCoveragePCGUARD.so.cc:113](), [include/envs.h:107]().

Sources: [instrumentation/SanitizerCoverageLTO.so.cc:108-125](), [include/envs.h:107](), [docs/env_variables.md:151-153]()

---

# Page: IJON and State-Aware Fuzzing

# IJON and State-Aware Fuzzing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/IJON.md](docs/IJON.md)
- [docs/env_variables.md](docs/env_variables.md)
- [include/afl-ijon-min.h](include/afl-ijon-min.h)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [instrumentation/afl-llvm-ijon-pass.so.cc](instrumentation/afl-llvm-ijon-pass.so.cc)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-ijon.c](src/afl-fuzz-ijon.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)

</details>



## Purpose and Scope

This page documents the IJON extension in AFL++: a mechanism for **annotation-guided fuzzing** that allows analysts to expose internal program state, progress indicators, or numerical values directly to the fuzzer.

IJON enables AFL++ to explore deep program states that are otherwise indistinguishable via standard edge coverage. By using small code annotations, the fuzzer can be guided through complex state machines, large state spaces (e.g., games, protocol handlers), and data-flow-driven challenges like mazes [docs/IJON.md:1-16]().

Sources: [docs/IJON.md:1-16]()

---

## The Problem IJON Solves

Standard edge coverage records *which control-flow edges were taken*, not *what values were produced* or *what state was reached*. Two executions that visit identical edges but place the program in meaningfully different internal states are indistinguishable in the coverage bitmap.

Classic examples where IJON is effective:
- **Maze navigation**: Every step may hit the same branching edges, but the correct sequence must incrementally increase a coordinate [docs/IJON.md:113-129]().
- **State machines**: A protocol handler where the same "receive" function behaves differently based on an internal `state` variable [docs/IJON.md:130-139]().
- **Counters and scores**: Targets where the fuzzer needs to maximize a value (e.g., a player's score or distance) to find new behavior [docs/IJON.md:46-50]().

IJON addresses this by letting the target expose numeric state variables. When a value changes in an interesting way (new maximum, new minimum, or a newly observed value), AFL++ treats the input as a "novelty" worth saving and mutating further.

Sources: [docs/IJON.md:46-50](), [docs/IJON.md:113-129](), [docs/IJON.md:130-139]()

---

## IJON LLVM Instrumentation Pass

The `afl-llvm-ijon-pass.so.cc` is a dedicated LLVM pass that transforms IJON macro calls into efficient runtime hooks.

### Activation and Initialization
The pass is activated during compilation. It creates several external function declarations that the target will link against, such as `ijon_set`, `ijon_max_variadic`, `ijon_strdist`, and `ijon_xor_state` [instrumentation/afl-llvm-ijon-pass.so.cc:102-163](). It also ensures that a global variable `__afl_ijon_enabled` is created to signal to the runtime that IJON memory allocation is required [instrumentation/afl-llvm-ijon-pass.so.cc:200-211]().

### Instrumentation Logic
The pass iterates through functions and identifies calls to IJON-related primitives. For each call, it generates a unique `location_hash` based on the call site's debug information or index [instrumentation/afl-llvm-ijon-pass.so.cc:67-68]().

| Transformation Function | Purpose |
| :--- | :--- |
| `transformIJONMaxCall` | Replaces variadic `IJON_MAX` calls with a call to `ijon_max_variadic` using a static location hash [instrumentation/afl-llvm-ijon-pass.so.cc:68](). |
| `transformIJONSetCall` | Maps `IJON_SET` to `ijon_set(hash, value)` [instrumentation/afl-llvm-ijon-pass.so.cc:69](). |
| `transformIJONIncCall` | Maps `IJON_INC` to `ijon_inc(hash, value)` [instrumentation/afl-llvm-ijon-pass.so.cc:70](). |

### IJON Pass Logic Flow

**LLVM IR Transformation for IJON**

```mermaid
graph TD
    M["Module_Entry"] --> INIT["createIJONMaxVariadicFunction\n(Declares runtime hooks)"]
    INIT --> SCAN["Iterate_Functions_&_Instructions"]
    SCAN --> CALL{"Is_CallInst_to\nIJON_macro?"}
    CALL -- "Yes" --> HASH["generateLocationHash\n(Based on File/Line/Index)"]
    HASH --> TRANS{"Which_Macro?"}
    TRANS -- "IJON_MAX" --> TMAX["transformIJONMaxCall"]
    TRANS -- "IJON_SET" --> TSET["transformIJONSetCall"]
    TRANS -- "IJON_INC" --> TINC["transformIJONIncCall"]
    TMAX & TSET & TINC --> FIN["Insert_Global_Variables\n(__afl_ijon_enabled)"]
```
Sources: [instrumentation/afl-llvm-ijon-pass.so.cc:67-71](), [instrumentation/afl-llvm-ijon-pass.so.cc:85-211](), [instrumentation/afl-llvm-ijon-pass.so.cc:102-163]()

---

## IJON API and Macros

The IJON API is defined in `afl-ijon-min.h`. These macros are used in the target source code to provide feedback.

### Core Value Tracking
*   **`IJON_MAX(...)`**: Tells the fuzzer to maximize the provided value(s). Internally uses a static location cache and calls `ijon_max_variadic` [include/afl-ijon-min.h:158-169]().
*   **`IJON_MIN(...)`**: Tells the fuzzer to minimize the provided value(s). Internally calls `ijon_min_variadic` [include/afl-ijon-min.h:172-183]().
*   **`IJON_SET(x)`**: Treats every distinct value of `x` as a new coverage event (like a new branch) [include/afl-ijon-min.h:186-197]().
*   **`IJON_INC(x)`**: Increments a counter for value `x`, rewarding frequency of occurrence [include/afl-ijon-min.h:200-211]().

### State and Distance
*   **`IJON_STATE(n)`**: Incorporates value `n` into the AFL++ edge coverage hash via `ijon_xor_state` [include/afl-ijon-min.h:134]().
*   **`IJON_STRDIST(a, b)`**: Rewards inputs that increase the common prefix length between two strings [include/afl-ijon-min.h:148]().
*   **`ijon_hashstack()`**: Returns a hash of the current call stack to provide context-sensitive IJON feedback [include/afl-ijon-min.h:145]().

Sources: [include/afl-ijon-min.h:134](), [include/afl-ijon-min.h:145](), [include/afl-ijon-min.h:148](), [include/afl-ijon-min.h:158-169](), [include/afl-ijon-min.h:172-183](), [include/afl-ijon-min.h:186-197](), [include/afl-ijon-min.h:200-211]()

---

## Fuzzer-Side Management

The fuzzer (`afl-fuzz`) tracks IJON progress using the `ijon_min_state` structure.

### Data Structures
*   **`ijon_min_state`**: Contains the `max_map` (tracking the highest values seen for each IJON slot) and an array of `ijon_input_info` pointers [include/afl-ijon-min.h:30-39]().
*   **`ijon_input_info`**: Metadata for the specific input file that achieved a maximum for a given slot, including filename and length [include/afl-ijon-min.h:22-28]().
*   **`ijon_fastresume_state_t`**: Stores IJON offsets and map sizes for persistent state across fuzzer restarts [include/afl-ijon-min.h:97-105]().

### Shared Memory Layout
IJON uses a dynamic shared memory layout. The IJON "max" area and "set/inc" area are placed at the end of the standard coverage bitmap.
- **IJON set/inc area**: Tracked via `MAP_SIZE_IJON_MAP` (typically 65,536 bytes) [include/afl-ijon-min.h:45-49]().
- **IJON max area**: Tracked via `MAP_SIZE_IJON_BYTES` (typically 4,096 bytes) [include/afl-ijon-min.h:46-49]().
- **Runtime Pointers**: The runtime library `afl-compiler-rt.o.c` maintains `__afl_ijon_bits` which points to the shared memory region at a specific offset from the base coverage map [instrumentation/afl-compiler-rt.o.c:239-242]().

### Key Implementation Functions
*   **`new_ijon_min_state`**: Allocates the state and creates the `ijon_max` directory in the output folder [src/afl-fuzz-ijon.c:133-157]().
*   **`ijon_store_max_input`**: When a new maximum is reached, this function saves the input to `max_dir/slot_id` using an atomic `rename` to prevent corruption [src/afl-fuzz-ijon.c:229-278]().
*   **`ijon_should_schedule`**: Returns true (80% probability) if the fuzzer should pick an input from the IJON "max" corpus for the next mutation round [src/afl-fuzz-ijon.c:190-205]().
*   **`ijon_load_existing_state`**: Recovers existing IJON state from disk during fuzzer resumes by checking for existing files in the `max_dir` [src/afl-fuzz-ijon.c:160-188]().

### Fuzzer-Target Data Flow

**Data Flow from Target Instrumentation to Fuzzer Queue**

```mermaid
graph LR
    subgraph "Target_Process"
        IM["IJON_MAX(val)"] --> RT["ijon_max_variadic"]
        RT --> SHM["Shared_Memory_Region\n(__afl_ijon_bits)"]
    end

    subgraph "afl_fuzz_Engine"
        SHM -->|"has_new_bits"| LOCAL["ijon_min_state->max_map"]
        LOCAL -->|"If_val_>_max"| STORE["ijon_store_max_input"]
        STORE -->|"Atomic_Rename"| DISK["out_dir/ijon_max/slot_N"]
        
        LOOP["fuzz_one"] -->|"80%_Probability"| SCHED["ijon_get_input"]
        SCHED -->|"Select_Rnd_Slot"| DISK
        SCHED -->|"Mutate"| EXEC["afl_fsrv_run_target"]
    end
```
Sources: [include/afl-ijon-min.h:22-28](), [include/afl-ijon-min.h:30-39](), [include/afl-ijon-min.h:45-49](), [include/afl-ijon-min.h:46-49](), [include/afl-ijon-min.h:97-105](), [instrumentation/afl-compiler-rt.o.c:239-242](), [src/afl-fuzz-ijon.c:133-157](), [src/afl-fuzz-ijon.c:160-188](), [src/afl-fuzz-ijon.c:190-205](), [src/afl-fuzz-ijon.c:229-278]()

---

## Configuration Reference

| Environment Variable | Description |
| :--- | :--- |
| `AFL_LLVM_IJON` | Set during compilation to enable IJON instrumentation passes [src/afl-fuzz-ijon.c:21](). |
| `AFL_IJON_HISTORY_LIMIT` | Sets the limit for the rolling history buffer of IJON improvements [src/afl-fuzz-ijon.c:106-115](). |
| `AFL_IJON_RETIRE_MAX` | If set, AFL++ removes IJON max inputs from the pool once they reach a defined limit [docs/IJON.md:151-152](), [src/afl-fuzz-ijon.c:44](). |
| `MAP_SIZE_IJON_ENTRIES` | Constant defining the number of slots in the IJON map. This is defined in `config.h` and used in `ijon_min_state` [include/afl-ijon-min.h:32](). |

Sources: [docs/IJON.md:140-153](), [include/afl-ijon-min.h:32](), [include/afl-ijon-min.h:17-105](), [instrumentation/afl-llvm-ijon-pass.so.cc:1-222](), [src/afl-fuzz-ijon.c:21](), [src/afl-fuzz-ijon.c:41-115]()

---

# Page: Bug-Pass Oracles and Sanitizer Integration

# Bug-Pass Oracles and Sanitizer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SAND.md](docs/SAND.md)
- [include/bug-pass.h](include/bug-pass.h)
- [instrumentation/afl-llvm-bug-pass.so.cc](instrumentation/afl-llvm-bug-pass.so.cc)
- [src/afl-fuzz-sanfuzz.c](src/afl-fuzz-sanfuzz.c)
- [test/test-bug-allocsize-granule.c](test/test-bug-allocsize-granule.c)
- [test/test-bug-allocsize-mmap.c](test/test-bug-allocsize-mmap.c)
- [test/test-bug-allocsize-multiwindow.c](test/test-bug-allocsize-multiwindow.c)
- [test/test-bug-allocsize-persistent.c](test/test-bug-allocsize-persistent.c)
- [test/test-bug-allocsize-stack-helper.c](test/test-bug-allocsize-stack-helper.c)
- [test/test-bug-allocsize-stack-inbounds.c](test/test-bug-allocsize-stack-inbounds.c)
- [test/test-bug-allocsize-stack-oob.c](test/test-bug-allocsize-stack-oob.c)
- [test/test-bug-allocsize-stack-recursion.c](test/test-bug-allocsize-stack-recursion.c)
- [test/test-bug-allocsize-track.c](test/test-bug-allocsize-track.c)
- [test/test-bug-budget-outparam-errcode.c](test/test-bug-budget-outparam-errcode.c)
- [test/test-bug-budget-outparam-honest.c](test/test-bug-budget-outparam-honest.c)
- [test/test-bug-budget-outparam.c](test/test-bug-budget-outparam.c)
- [test/test-bug-budget-returned.c](test/test-bug-budget-returned.c)
- [test/test-bug-budget-spill.c](test/test-bug-budget-spill.c)
- [test/test-bug-derive-slot-ring.c](test/test-bug-derive-slot-ring.c)
- [test/test-bug-huge-copy.c](test/test-bug-huge-copy.c)
- [test/test-bug-ijon-layout.sh](test/test-bug-ijon-layout.sh)
- [test/test-bug-pass.sh](test/test-bug-pass.sh)
- [test/test-bug-sizefill-adjacent.c](test/test-bug-sizefill-adjacent.c)
- [test/test-bug-sizefill-customalloc.c](test/test-bug-sizefill-customalloc.c)
- [test/test-bug-sizefill-dag.c](test/test-bug-sizefill-dag.c)
- [test/test-bug-sizefill-inout.c](test/test-bug-sizefill-inout.c)
- [test/test-bug-sizefill-twoarg.c](test/test-bug-sizefill-twoarg.c)
- [test/test-bug-sizefill-u32out.c](test/test-bug-sizefill-u32out.c)
- [test/test-bug-slack-fp.c](test/test-bug-slack-fp.c)
- [test/test-bug-slack-switch.c](test/test-bug-slack-switch.c)

</details>



The **Bug-Pass** suite, introduced in AFL++ 5.00c, is a collection of LLVM-based runtime oracles designed to detect specific bug classes that traditional sanitizers (like ASan) may miss, or to provide higher-granularity feedback for state-dependent bugs. These oracles target common vulnerability patterns such as integer overflows feeding memory sinks, inconsistent "size-or-fill" API usage, and soft out-of-bounds (OOB) conditions.

Additionally, the **SAND** (Sanitizer Decoupling) framework allows for low-overhead fuzzing by executing a native binary for coverage and only dispatching "interesting" inputs to a set of sanitized binaries for bug validation.

## 1. Bug-Pass Oracles

The Bug-Pass is implemented as a single LLVM pass `afl-llvm-bug-pass.so.cc` that can be toggled via environment variables. It operates by instrumenting the target IR with runtime hooks defined in `include/bug-pass.h`.

### Oracle Suite Overview

| Oracle | Environment Variable | Purpose |
| :--- | :--- | :--- |
| **SCALAR** | `AFL_LLVM_BUG_SCALAR` | Tracks maximum values at arithmetic sites and loop iteration counts. |
| **BUDGET** | `AFL_LLVM_BUG_BUDGET` | Detects violations of `ptr += func()` write-extent contracts. |
| **SIZEFILL** | `AFL_LLVM_BUG_SIZEFILL` | Validates consistency in APIs where `NULL` indicates "get size". |
| **SLACK** | `AFL_LLVM_BUG_SLACK` | Provides a gradient for `icmp` and `switch` matches via distance tracking. |
| **ALLOCSIZE** | `AFL_LLVM_BUG_ALLOCSIZE` | Runtime shadow table for OOB detection on heap and stack. |

Sources: [instrumentation/afl-llvm-bug-pass.so.cc:29-37](), [include/bug-pass.h:34-46]()

### Implementation Architecture

The pass identifies specific IR patterns and inserts calls to runtime hooks. For example, `SCALAR` mode instruments `BinaryOperator` instructions, while `ALLOCSIZE` rewrites standard allocation functions.

**Data Flow: Bug-Pass Instrumentation**

```mermaid
graph TD
    subgraph "LLVM Pass (afl-llvm-bug-pass.so.cc)"
        A["Module Entry"] --> B{"parseEnv()"}
        B --> C["runScalarMode"]
        B --> D["runBudgetMode"]
        B --> E["runSizefillMode"]
        B --> F["runAllocSizeMode"]
    end

    subgraph "Runtime Hooks (include/bug-pass.h)"
        C --> C1["__afl_bug_scalar_max"]
        C --> C2["__afl_bug_loop_iter_flush"]
        D --> D1["__afl_bug_ws_begin"]
        D --> D2["__afl_bug_ws_check_budget"]
        E --> E1["__afl_bug_sf_begin"]
        E --> E2["__afl_bug_sizefill_check"]
        F --> F1["__afl_track_malloc"]
        F --> F2["__afl_bug_oracle_store"]
    end

    subgraph "Feedback Maps"
        C1 -.-> M1["__afl_bug_map (MAX)"]
        C2 -.-> M1
        F2 -.-> ABORT["SIGABRT (on OOB)"]
    end
```
Sources: [instrumentation/afl-llvm-bug-pass.so.cc:220-228](), [include/bug-pass.h:89-152]()

---

## 2. Individual Oracle Details

### SCALAR and SLACK
`SCALAR` captures the "maximum value" observed at arithmetic sites (e.g., `a + b`). It maps these values into log2-buckets and stores them in `__afl_bug_map` [include/bug-pass.h:89-90](). This is particularly useful for finding integer overflows that don't immediately crash but affect program logic.

`SLACK` instruments `icmp` and `switch` instructions. For a comparison like `if (x == 5000)`, it tracks `|x - 5000|`. It uses an inverse-bucket mapping so that smaller "slack" (closer matches) results in higher values in the MAX-based `__afl_bug_map` [include/bug-pass.h:112-117]().

### BUDGET and SIZEFILL
These oracles target "inconsistent extent" bugs:
*   **BUDGET**: Instruments patterns where a pointer is incremented by a function's return value (e.g., `p += parse(p)`). The runtime tracks every `store` inside `parse` and ensures the total write extent does not exceed the returned size [include/bug-pass.h:96-98]().
*   **SIZEFILL**: Specifically targets APIs where passing `NULL` returns the required buffer size. It ensures that when a buffer is actually provided, the function does not write more than the size it previously claimed to need [include/bug-pass.h:107-110]().

### ALLOCSIZE
This is a lightweight, high-performance alternative to ASan for OOB detection.
1.  **Rewriting**: It replaces `malloc`, `calloc`, `realloc`, and `free` with `__afl_track_*` wrappers [include/bug-pass.h:122-137]().
2.  **Shadow Table**: The runtime maintains `__afl_alloc_records`, a shadow table of active allocations [test/test-bug-allocsize-track.c:14]().
3.  **Store Oracle**: Every `StoreInst` in the IR is instrumented with `__afl_bug_oracle_store(addr, size)`. The runtime checks if `addr` falls within a tracked region and if `addr + size` exceeds the region's boundary [include/bug-pass.h:149-152]().

Sources: [instrumentation/afl-llvm-bug-pass.so.cc:29-37](), [include/bug-pass.h:76-81]()

---

## 3. SAND: Sanitizer Decoupling

SAND (introduced in AFL++ 5.0) optimizes the fuzzing process by decoupling the coverage-gathering execution from the bug-detection execution.

### Motivation and Mechanism
Traditional sanitizers (ASan/MSAN) add significant overhead (2x-5x). SAND observes that >99% of fuzzer inputs do not trigger bugs. 
*   **Native Binary**: A binary compiled without sanitizers but with AFL++ coverage instrumentation.
*   **Sanitized Binaries**: One or more binaries compiled with `AFL_USE_ASAN=1` (etc.) and `AFL_LLVM_ONLY_FSRV=1` [docs/SAND.md:47-51](). The `ONLY_FSRV` flag disables PC instrumentation in the sanitized binary to maximize speed, as it is only used for bug validation.

### Data Flow and Integration
The fuzzer (`afl-fuzz`) manages the native target and a set of "waiter" sanitized targets via the `-w` flag.

**Entity Mapping: SAND Framework**

| Code Entity | System Role | File Reference |
| :--- | :--- | :--- |
| `afl_forkserver_t` | Manages both native and sanitized child processes. | [src/afl-fuzz-sanfuzz.c:33]() |
| `sanfuzz_exec_child` | Handles execution of the sanitized binary (`asanfuzz_binary`). | [src/afl-fuzz-sanfuzz.c:33-47]() |
| `AFL_LLVM_ONLY_FSRV` | Environment variable to disable coverage in sanitized binaries. | [src/afl-fuzz-sanfuzz.c:44]() |
| `AFL_SAN_ABSTRACTION` | Configures the "Execution Pattern" used to trigger a sanitized run. | [docs/SAND.md:67-70]() |

```mermaid
graph LR
    subgraph "afl-fuzz Core"
        M["Main Loop"] --> P{"New Path?"}
        P -- "Yes" --> S["Schedule Sanitizer Run"]
        S --> SF["sanfuzz_exec_child"]
    end

    subgraph "Target Execution"
        SF --> T1["target_native (Native)"]
        SF --> T2["target_asan (Sanitized)"]
        T1 -- "Feedback" --> M
        T2 -- "Crash/Bug" --> CR["Report Bug"]
    end
```
Sources: [docs/SAND.md:21-26](), [src/afl-fuzz-sanfuzz.c:33-47]()

---

## 4. Usage and Configuration

### Compiling with Bug-Pass
To use the Bug-Pass oracles, compile the target using `afl-clang-fast` or `afl-clang-lto` with the appropriate environment variables:

```bash
# Enable all oracles
AFL_LLVM_BUG=1 afl-clang-fast target.c -o target

# Enable specific oracles (e.g., SCALAR and ALLOCSIZE)
AFL_LLVM_BUG_SCALAR=1 AFL_LLVM_BUG_ALLOCSIZE=1 afl-clang-fast target.c -o target
```
Sources: [test/test-bug-pass.sh:31-42](), [include/bug-pass.h:34-46]()

### Running with SAND
To run with SAND, provide the native binary as the main target and sanitized binaries via `-w`:

```bash
# 1. Build native
afl-clang-fast target.c -o target_native

# 2. Build sanitized (disable coverage instrumentation for speed)
AFL_LLVM_ONLY_FSRV=1 AFL_USE_ASAN=1 afl-clang-fast target.c -o target_asan

# 3. Fuzz
afl-fuzz -i in -o out -w ./target_asan -- ./target_native
```
Sources: [docs/SAND.md:36-58]()

### Advanced Configuration
*   **Custom Allocators**: Use `AFL_LLVM_BUG_ALLOCSIZE_FUNCS` to register non-standard allocation functions with the `ALLOCSIZE` oracle [include/bug-pass.h:39-40]().
*   **Scalar Slicing**: `AFL_LLVM_BUG_SCALAR_SLICE=1` restricts `SCALAR` instrumentation to arithmetic that flows into memory sinks (e.g., `malloc` arguments), reducing map pollution [include/bug-pass.h:54-57]().
*   **Stack Tracking**: `ALLOCSIZE` tracks stack `alloca` by default. This can be disabled via `AFL_LLVM_BUG_ALLOCSIZE_STACK=0` for targets with deep recursion [include/bug-pass.h:42-45]().

Sources: [instrumentation/afl-llvm-bug-pass.so.cc:88-97](), [include/bug-pass.h:54-57]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/container.yml](.github/workflows/container.yml)
- [.github/workflows/rust_custom_mutator.yml](.github/workflows/rust_custom_mutator.yml)
- [Dockerfile](Dockerfile)
- [test/test-all.sh](test/test-all.sh)
- [test/test-basic.sh](test/test-basic.sh)
- [test/test-custom-mutators.sh](test/test-custom-mutators.sh)
- [test/test-frida-mode.sh](test/test-frida-mode.sh)
- [test/test-gcc-plugin.sh](test/test-gcc-plugin.sh)
- [test/test-ijon-complete.c](test/test-ijon-complete.c)
- [test/test-ijon-complete.sh](test/test-ijon-complete.sh)
- [test/test-llvm-lto.sh](test/test-llvm-lto.sh)
- [test/test-llvm.sh](test/test-llvm.sh)
- [test/test-nyx-mode.sh](test/test-nyx-mode.sh)
- [test/test-performance.sh](test/test-performance.sh)
- [test/test-post.sh](test/test-post.sh)
- [test/test-pre.sh](test/test-pre.sh)
- [test/test-qemu-mode.sh](test/test-qemu-mode.sh)
- [test/test-unicorn-mode.sh](test/test-unicorn-mode.sh)

</details>



This page documents AFL++'s comprehensive testing infrastructure, continuous integration pipeline, and development workflow. It covers the test suite organization, execution mechanisms, CI/CD automation, containerized testing, and code quality practices.

For information about build system organization and compilation targets, see [Build System and Installation](#1.2). For specific test cases validating individual features, refer to the relevant feature documentation (e.g., [CmpLog and RedQueen](#7.1), [Custom Mutator API](#5.1)).

---

## Testing Philosophy and Scope

AFL++ employs a multi-layered testing strategy that validates:
- **Compilation modes**: LLVM (PCGUARD, LTO, Classic), GCC plugin.
- **Binary-only modes**: QEMU, FRIDA, Unicorn, Nyx.
- **Advanced features**: CmpLog, LAF-Intel, persistent mode, IJON.
- **Utilities**: `afl-showmap`, `afl-cmin`, `afl-tmin`, `afl-analyze`.
- **Custom mutators**: C/C++ and Python API compliance.
- **Cross-platform compatibility**: Linux (x86_64, ARM64), macOS.
- **Compiler compatibility**: LLVM 14-21 (and experimental support for 22/23), GCC 10-14.

The test suite runs both locally (via `make tests`) and in CI environments (GitHub Actions), ensuring consistent behavior across platforms and compiler versions.

---

## Test Suite Architecture

### Test Execution Hierarchy

The testing infrastructure is orchestrated through a series of shell scripts that manage environment isolation and execution flow.

**Diagram: Testing Workflow Orchestration**
```mermaid
graph TB
    subgraph "Entry Points"
        MAKE["make tests"]
        TESTALL["test-all.sh"]
    end
    
    subgraph "Test Orchestration"
        TESTPRE["test-pre.sh<br/>Environment Setup"]
        TESTPOST["test-post.sh<br/>Cleanup & Reporting"]
    end
    
    subgraph "Core Test Scripts"
        BASIC["test-basic.sh<br/>Fundamental functionality"]
        LLVM["test-llvm.sh<br/>LLVM instrumentation"]
        GCC["test-gcc-plugin.sh<br/>GCC plugin"]
        LTO["test-llvm-lto.sh<br/>LTO mode"]
    end
    
    subgraph "Advanced Feature Tests"
        CUSTOM["test-custom-mutators.sh<br/>C/Python mutator API"]
        IJON["test-ijon-complete.sh<br/>State-aware coverage"]
        QEMU["test-qemu-mode.sh<br/>Binary-only emulation"]
        FRIDA["test-frida-mode.sh<br/>FRIDA mode"]
        UNICORN["test-unicorn-mode.sh<br/>Unicorn mode"]
        NYX["test-nyx-mode.sh<br/>Nyx mode"]
        PERF["test-performance.sh<br/>Execution speed benchmarks"]
    end
    
    subgraph "Test Infrastructure"
        ENVVARS["Environment Variables<br/>AFL_SKIP_CPUFREQ<br/>AFL_EXIT_WHEN_DONE<br/>AFL_PATH"]
        HELPERS["Helper Functions<br/>test_compcov_binary_functionality<br/>unset_afl_env"]
        COLORS["Output Formatting<br/>GREY, BLUE, GREEN<br/>RED, YELLOW, RESET"]
    end
    
    MAKE --> TESTALL
    TESTALL --> TESTPRE
    
    TESTPRE --> BASIC
    TESTPRE --> LLVM
    TESTPRE --> GCC
    TESTPRE --> LTO
    TESTPRE --> CUSTOM
    TESTPRE --> IJON
    TESTPRE --> QEMU
    TESTPRE --> FRIDA
    TESTPRE --> UNICORN
    TESTPRE --> NYX
    TESTPRE --> PERF
    
    BASIC --> TESTPOST
    LLVM --> TESTPOST
    GCC --> TESTPOST
    LTO --> TESTPOST
    CUSTOM --> TESTPOST
    IJON --> TESTPOST
    QEMU --> TESTPOST
    FRIDA --> TESTPOST
    UNICORN --> TESTPOST
    NYX --> TESTPOST
    PERF --> TESTPOST
    
    TESTPRE --> ENVVARS
    TESTPRE --> HELPERS
    TESTPRE --> COLORS
```
Sources: [test/test-all.sh:1-52](), [test/test-pre.sh:1-136]()

### Test Script Organization

Each test script follows a standardized three-phase pattern:

| Phase | File | Purpose |
|-------|------|---------|
| **Setup** | `test-pre.sh` | Initialize `CODE` and `INCOMPLETE` variables, set environment variables, validate dependencies, define color codes and helper functions. |
| **Execution** | `test-*.sh` | Run specific test cases, compile test programs, execute fuzzer, validate outputs. |
| **Teardown** | `test-post.sh` | Report results, cleanup temporary files, decrement test depth counter, exit with status code. |

The `test-all.sh` orchestrator dynamically discovers and executes all `test-*.sh` scripts while excluding infrastructure files (`test-pre.sh`, `test-post.sh`, `test-all.sh`) [test/test-all.sh:12-20]().
Sources: [test/test-all.sh:12-47](), [test/test-pre.sh:6-11]()

---

## Test Environment Setup

### Environment Variable Configuration

The testing environment is strictly controlled to ensure reproducible results. The `unset_afl_env()` function [test/test-pre.sh:76-88]() ensures clean test isolation by clearing all `AFL_*` environment variables except `AFL_TEST_*`, `AFL_PATH`, and `AFL_TRY_AFFINITY` before each test script executes.

**Diagram: Test Environment Isolation**
```mermaid
graph LR
    subgraph "Required Variables"
        AFL_PATH["AFL_PATH"]
        AFL_EXIT_WHEN_DONE["AFL_EXIT_WHEN_DONE=1"]
        AFL_EXIT_ON_TIME["AFL_EXIT_ON_TIME=60"]
        AFL_SKIP_CPUFREQ["AFL_SKIP_CPUFREQ=1"]
        AFL_I_DONT_CARE["AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1"]
    end
    
    subgraph "Optional CI Variables"
        AFL_TRY_AFFINITY["AFL_TRY_AFFINITY=1"]
        ASAN_OPTIONS["ASAN_OPTIONS"]
    end
    
    subgraph "Test-Specific Variables"
        MEM_LIMIT["MEM_LIMIT=none"]
        SYS["SYS"]
        LLVM_CONFIG["LLVM_CONFIG"]
    end
    
    subgraph "Cleanup Mechanism"
        UNSET["unset_afl_env"]
    end
    
    AFL_PATH --> UNSET
    AFL_EXIT_WHEN_DONE --> UNSET
    AFL_TRY_AFFINITY --> UNSET
```
Sources: [test/test-pre.sh:22-127]()

### Dependency Validation

`test-pre.sh` validates required commands and functionality [test/test-pre.sh:13-62]():
- **Command availability**: Checks for `test`, `grep`, `type`, and `diff`.
- **Grep features**: Ensures support for `-q` (quiet) and `-E` (extended regex).
- **Output formatting**: Validates `printf` support for octal character codes for colorized terminal output.
Sources: [test/test-pre.sh:13-62]()

---

## Core Test Scripts

### test-basic.sh: Fundamental Functionality

Validates core AFL++ functionality using `afl-clang-fast` [test/test-basic.sh:7-12]().

**Test Coverage:**

| Test Case | Purpose | Validation Method |
|-----------|---------|-------------------|
| **Compilation** | Verify compiler wrapper builds instrumented binary. | Check `test-instr.plain` exists [test/test-basic.sh:13](). |
| **Instrumentation Detection** | Different inputs produce different coverage. | Compare `afl-showmap` output for different inputs [test/test-basic.sh:17-25](). |
| **Consistency** | Same input produces same coverage. | Compare two runs with identical input [test/test-basic.sh:32-40](). |
| **File Input Mode** | `@@` placeholder works with `-i` flag. | Compare coverage for different input files [test/test-basic.sh:51-59](). |
| **Hardening** | `AFL_HARDEN=1` enables stack protection. | Check `nm` output for `stack_chk_fail` symbols [test/test-basic.sh:140](). |
| **Fuzzing Loop** | `afl-fuzz` discovers new paths. | Verify queue growth in `out/default/queue/` [test/test-basic.sh:154](). |
Sources: [test/test-basic.sh:1-234]()

### test-llvm.sh: LLVM Instrumentation Validation

Comprehensive testing of LLVM-based instrumentation modes, including PCGUARD, LTO, and thread-safe modes [test/test-llvm.sh:1-42]().

**Instrumentation Verification:**
- Validates that instrumentation produces different coverage for different inputs [test/test-llvm.sh:18-22]().
- Verifies thread-safe instrumentation functionality [test/test-llvm.sh:42-71]().
- Checks shared object instrumentation via `AFL_PRELOAD` [test/test-llvm.sh:72-115]().
Sources: [test/test-llvm.sh:1-325]()

### test-gcc-plugin.sh: GCC Plugin Validation

Validates GCC plugin instrumentation with special attention to `setjmp`/`returns_twice` handling [test/test-gcc-plugin.sh:113-159](). GCC 13+ requires `returns_twice` calls (like `setjmp`) to be the first statement in their basic block. The test validates that instrumentation is correctly placed in a trampoline to avoid internal compiler errors.
Sources: [test/test-gcc-plugin.sh:113-159]()

### test-qemu-mode.sh: Binary-only Emulation

Validates `qemu_mode` functionality, including `AFL_ENTRYPOINT` selection [test/test-qemu-mode.sh:46-65](), CmpLog support [test/test-qemu-mode.sh:95-112](), and persistent mode performance gains [test/test-qemu-mode.sh:114-155]().
Sources: [test/test-qemu-mode.sh:1-155]()

### test-frida-mode.sh: FRIDA Mode Validation

The `test-frida-mode.sh` script verifies the functionality of FRIDA-based instrumentation. It compiles a test target and then uses `afl-fuzz` with FRIDA mode (`-F`) to ensure that fuzzing proceeds correctly and new paths are discovered.
Sources: [test/test-frida-mode.sh]()

### test-unicorn-mode.sh: Unicorn Mode Validation

The `test-unicorn-mode.sh` script tests the Unicorn emulation mode. It checks both persistent mode fuzzing [test/test-unicorn-mode.sh:37-49]() and Python-based harness execution [test/test-unicorn-mode.sh:60-78](). It also validates Unicorn's CompCov [test/test-unicorn-mode.sh:80-98]() and CmpLog [test/test-unicorn-mode.sh:100-114]() features.
Sources: [test/test-unicorn-mode.sh:1-131]()

### test-nyx-mode.sh: Nyx Mode Validation

The `test-nyx-mode.sh` script validates the Nyx hypervisor-based fuzzing mode. It uses `nyx_packer.py` to prepare a target for Nyx [test/test-nyx-mode.sh:18-26]() and then runs `afl-fuzz` in Nyx mode (`-X`) [test/test-nyx-mode.sh:41-45]() to ensure proper operation and path discovery. This test is typically skipped in CI environments due to specific hardware requirements [test/test-nyx-mode.sh:7-9]().
Sources: [test/test-nyx-mode.sh:1-81]()

### test-ijon-complete.sh: State-Aware Fuzzing

Validates IJON instrumentation across different modes (PCGUARD, LTO) [test/test-ijon-complete.sh:18-40](). It verifies that IJON macros like `IJON_MAX`, `IJON_SET`, and `IJON_STATE` correctly increase coverage granularity compared to baseline instrumentation [test/test-ijon-complete.sh:124-150]().
Sources: [test/test-ijon-complete.sh:1-166]()

---

## CI/CD and Container Deployment

AFL++ uses GitHub Actions for continuous integration, covering a wide matrix of LLVM and GCC versions.

### GitHub Actions Workflows

The CI infrastructure runs tests across multiple environments, defined in `.github/workflows/`:
- `ci.yml`: Performs comprehensive matrix testing for LLVM (versions 14-21) [.github/workflows/ci.yml:21,51]() and GCC compiler passes [.github/workflows/ci.yml:86-126](). It includes building AFL++ with different configurations (e.g., `ASAN_BUILD=1`, `NO_NYX=1`) [.github/workflows/ci.yml:42]() and running the `make tests` suite [.github/workflows/ci.yml:46]().
- `container.yml`: Manages Docker image builds and pushes to `docker.io` [.github/workflows/container.yml:57-79](). It supports multi-architecture builds (`linux/amd64`, `linux/arm64`) [.github/workflows/container.yml:75]() and includes a test step to validate the built container image [.github/workflows/container.yml:39-45]().
- `codeql-analysis.yml`: Integrates CodeQL static analysis for C/C++ and Python codebases [.github/workflows/codeql-analysis.yml:32]().
- `rust_custom_mutator.yml`: Specifically tests the Rust custom mutator API.

**Diagram: CI/CD Workflow Overview**
```mermaid
graph TD
    A[Push/Pull Request] --> B{GitHub Actions Trigger};

    subgraph "CI Workflows (.github/workflows/)"
        B -- ci.yml --> C1[Compiler Matrix Testing];
        B -- container.yml --> C2[Container Build & Test];
        B -- codeql-analysis.yml --> C3[CodeQL Static Analysis];
        B -- rust_custom_mutator.yml --> C4[Rust Custom Mutator Test];
    end

    subgraph "ci.yml Jobs"
        C1 --> J1_1[check-compiler-passes-old<br/>LLVM 14, 15 on Ubuntu 22.04];
        C1 --> J1_2[check-compiler-passes-new<br/>LLVM 16-21 on Ubuntu 24.04];
        C1 --> J1_3[check-gcc<br/>GCC 10, 14 on Ubuntu 22.04, 24.04];
        C1 --> J1_4[linux<br/>Ubuntu 24.04 (amd64, arm64)];
        C1 --> J1_5[macos<br/>macOS-latest];
        J1_1 --> T1[make tests];
        J1_2 --> T1;
        J1_3 --> T1;
        J1_4 --> T1;
        J1_5 --> T1;
    end

    subgraph "container.yml Jobs"
        C2 --> J2_1[build-and-test<br/>Multi-arch Docker Build];
        J2_1 --> J2_2[Test Container<br/>make tests inside Docker];
        J2_2 --> J2_3[push<br/>Push Multi-arch Image to Docker Hub];
    end

    subgraph "codeql-analysis.yml Job"
        C3 --> J3_1[analyze<br/>CodeQL Scan (C++, Python)];
    end
```
Sources: [.github/workflows/ci.yml:1-164](), [.github/workflows/container.yml:1-79](), [.github/workflows/codeql-analysis.yml:1-39]()

### Container Deployment

The `Dockerfile` [Dockerfile:1-99]() defines the build process for the official AFL++ Docker image, based on Ubuntu 24.04 [Dockerfile:8](). It installs necessary dependencies [Dockerfile:31-55](), sets up multiple LLVM and GCC versions [Dockerfile:59-63](), and prepares the environment for fuzzing (e.g., `AFL_SKIP_CPUFREQ=1`) [Dockerfile:72]().

For details, see [CI/CD and Container Deployment](#8.2).
Sources: [Dockerfile:1-99](), [.github/workflows/container.yml:1-79]()

---

## Code Quality and Development Practices

- **Code Formatting**: Automated style checks using `clang-format` are enforced via `.clang-format` and the `code-format.yml` GitHub Actions workflow.
- **Static Analysis**: CodeQL analysis (`codeql-analysis.yml`) is integrated into the CI pipeline to identify potential bugs and security vulnerabilities early [.github/workflows/codeql-analysis.yml:1-39]().
- **Custom Mutator API**: Validation of C/Python mutator compliance is performed by `test-custom-mutators.sh` [test/test-custom-mutators.sh:1-117]().
- **Performance Benchmarking**: The `test-performance.sh` script tracks execution speed regressions across LLVM, GCC, and QEMU modes [test/test-performance.sh:65-136]().
- **Symbol Export**: The `dynamic_list.txt` file specifies symbols to be exported from shared libraries, crucial for proper linking.

For details, see [Code Quality and Development Practices](#8.3).
Sources: [test/test-custom-mutators.sh:1-117](), [test/test-performance.sh:1-194](), [.github/workflows/codeql-analysis.yml:1-39]()

---

# Page: Test Suite and Validation

# Test Suite and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [afl-whatsup](afl-whatsup)
- [test/empty.c](test/empty.c)
- [test/test-all.sh](test/test-all.sh)
- [test/test-basic.sh](test/test-basic.sh)
- [test/test-cmplog-annotate.sh](test/test-cmplog-annotate.sh)
- [test/test-cmplog-bitint.sh](test/test-cmplog-bitint.sh)
- [test/test-cmplog-loops.sh](test/test-cmplog-loops.sh)
- [test/test-cmplog-routines-pass.sh](test/test-cmplog-routines-pass.sh)
- [test/test-cmplog.c](test/test-cmplog.c)
- [test/test-compcov.c](test/test-compcov.c)
- [test/test-compilers.sh](test/test-compilers.sh)
- [test/test-custom-mutators.sh](test/test-custom-mutators.sh)
- [test/test-floatingpoint.c](test/test-floatingpoint.c)
- [test/test-fp_cases.c](test/test-fp_cases.c)
- [test/test-frida-mode.sh](test/test-frida-mode.sh)
- [test/test-gcc-plugin.sh](test/test-gcc-plugin.sh)
- [test/test-ijon-complete.c](test/test-ijon-complete.c)
- [test/test-ijon-complete.sh](test/test-ijon-complete.sh)
- [test/test-llvm-lto.sh](test/test-llvm-lto.sh)
- [test/test-llvm-path-setjmp.c](test/test-llvm-path-setjmp.c)
- [test/test-llvm-path-twomod-a.c](test/test-llvm-path-twomod-a.c)
- [test/test-llvm-path-twomod-b.c](test/test-llvm-path-twomod-b.c)
- [test/test-llvm.sh](test/test-llvm.sh)
- [test/test-performance.sh](test/test-performance.sh)
- [test/test-post.sh](test/test-post.sh)
- [test/test-pre.sh](test/test-pre.sh)
- [test/test-qemu-mode.sh](test/test-qemu-mode.sh)
- [test/test-unicorn-mode.sh](test/test-unicorn-mode.sh)
- [test/test-unittests.sh](test/test-unittests.sh)
- [test/unittests/unit_hash.c](test/unittests/unit_hash.c)
- [test/unittests/unit_list.c](test/unittests/unit_list.c)
- [test/unittests/unit_maybe_alloc.c](test/unittests/unit_maybe_alloc.c)
- [test/unittests/unit_mopt.c](test/unittests/unit_mopt.c)
- [test/unittests/unit_preallocable.c](test/unittests/unit_preallocable.c)
- [test/unittests/unit_rand.c](test/unittests/unit_rand.c)
- [utils/aflpp_driver/aflpp_driver_test.c](utils/aflpp_driver/aflpp_driver_test.c)

</details>



## Purpose and Scope

This document describes AFL++'s comprehensive test suite, which validates the correctness of all major components including instrumentation backends, execution modes, mutation strategies, and utility tools. The test suite ensures that changes to the codebase do not introduce regressions and that all features work correctly across different platforms and configurations.

For information about continuous integration and automated testing, see [8.2 CI/CD and Container Deployment](). For details on static analysis and code quality tools, see [8.3 Code Quality and Development Practices]().

## Test Suite Architecture

The AFL++ test suite is organized hierarchically with [test/test-all.sh:1-52]() as the master orchestrator that sources individual test modules. Each module validates specific functionality through compilation, execution, and result verification using the shared [test/test-pre.sh:1-136]() setup and [test/test-post.sh:1-17]() reporting infrastructure.

**Test Suite Execution Flow**

```mermaid
graph TB
    testall["test/test-all.sh"]
    testpre["test/test-pre.sh (sourced by each script)"]
    testpost["test/test-post.sh (sourced by each script)"]

    subgraph "Source Files"
        testinstr["test-instr.c"]
        testcompcov["test-compcov.c"]
        testcmplog["test-cmplog.c"]
    end

    subgraph "Core Instrumentation Scripts"
        basic["test-basic.sh: afl-clang-fast, afl-showmap, afl-fuzz, afl-cmin and afl-tmin"]
        llvm["test-llvm.sh: llvm_mode, afl-showmap, afl-fuzz, afl-cmin and afl-tmin"]
        lto["test-llvm-lto.sh: afl-clang-lto"]
        gcc["test-gcc-plugin.sh: gcc_plugin"]
    end

    subgraph "Binary-Only Scripts"
        qemu["test-qemu-mode.sh: qemu_mode"]
        frida["test-frida-mode.sh: frida_mode"]
        unicorn["test-unicorn-mode.sh: unicorn_mode"]
    end

    subgraph "Feature and Standalone Scripts"
        custom["test-custom-mutators.sh: custom mutators"]
        unittests["test-unittests.sh: unit tests"]
        perf["test-performance.sh: performance"]
        ijon["test-ijon-complete.sh: ijon"]
        cmplog_bitint["test-cmplog-bitint.sh: cmplog bitint"]
        cmplog_routines["test-cmplog-routines-pass.sh: cmplog routines"]
        cmplog_annotate["test-cmplog-annotate.sh: cmplog annotate"]
        cmplog_loops["test-cmplog-loops.sh: cmplog loops"]
        compilers["test-compilers.sh: compilers"]
    end

    testall -->|"for script in test-*.sh"| testpre
    testpre --> basic
    testpre --> llvm
    testpre --> lto
    testpre --> gcc
    testpre --> qemu
    testpre --> frida
    testpre --> unicorn
    testpre --> custom
    testpre --> unittests
    testpre --> cmplog_bitint
    testpre --> cmplog_routines
    testpre --> cmplog_annotate
    testpre --> cmplog_loops
    testpre --> compilers

    testall -->|"run independently"| perf
    testall -->|"run independently"| ijon

    testinstr --> basic
    testinstr --> llvm
    testinstr --> qemu
    testcompcov --> llvm
    testcompcov --> qemu
    testcmplog --> llvm

    basic --> testpost
    llvm --> testpost
    qemu --> testpost
    testpost -->|"exit CODE"| testall
```

Scripts that source `test-pre.sh` participate in the shared `CODE`/`INCOMPLETE` tracking. The standalone scripts (e.g., `test-performance.sh`) are executed as subprocesses by `test-all.sh` [test/test-all.sh:32-36]().

Sources: [test/test-all.sh:1-52](), [test/test-pre.sh:1-136](), [test/test-post.sh:1-17]()

### Test Components

| Component | File | Key Checks | Environment Variables |
|-----------|------|------------|----------------------|
| Master Script | [test/test-all.sh:1-52]() | Script sourcing via `test-pre.sh` check | `CODE`, `ALL_CODE` |
| Pre-test Setup | [test/test-pre.sh:1-136]() | Command availability (`grep`, `diff`), platform detection (`uname`) | `AFL_PATH`, `MEM_LIMIT`, `AFL_EXIT_WHEN_DONE` |
| Post-test Report | [test/test-post.sh:1-17]() | `CODE` and `INCOMPLETE` aggregation | `AFL_TEST_DEPTH` |
| Basic Tests | [test/test-basic.sh:1-234]() | `afl-clang-fast`, coverage differentiation, `afl-showmap` exit codes | `AFL_COMPILER` |
| LLVM Tests | [test/test-llvm.sh:1-380]() | Thread-safe instrumentation, shared objects, CmpLog, IJON, persistent mode | `AFL_LLVM_THREADSAFE_INST`, `AFL_LLVM_CMPLOG` |
| LTO Tests | [test/test-llvm-lto.sh:1-92]() | `afl-clang-lto`, collision-free coverage | `AFL_LLVM_INSTRUMENT_FILE` |
| GCC Tests | [test/test-gcc-plugin.sh:1-167]() | `afl-gcc-fast`, `afl-compiler-rt.o` presence, setjmp/returns_twice fix | `AFL_CC`, `AFL_GCC_INSTRUMENT_FILE` |
| QEMU Tests | [test/test-qemu-mode.sh:1-290]() | `afl-qemu-trace`, persistent mode speedup, ComCov | `AFL_ENTRYPOINT`, `AFL_QEMU_PERSISTENT_ADDR` |
| Frida Tests | [test/test-frida-mode.sh:1-111]() | `afl-frida-trace.so`, persistent mode, CmpLog | `AFL_FRIDA_PERSISTENT_ADDR`, `AFL_FRIDA_VERBOSE` |
| Unicorn Tests | [test/test-unicorn-mode.sh:1-131]() | Python `unicornafl` module, ComCov, CmpLog | `UNICORN_AFL_CMPCOV` |
| Custom Mutators | [test/test-custom-mutators.sh:1-117]() | C `.so` loading, Python module import, crash discovery | `AFL_CUSTOM_MUTATOR_LIBRARY`, `AFL_PYTHON_MODULE` |
| Unit Tests | [test/test-unittests.sh:1-11]() | Invokes `make unit`; runs all cmocka unit test binaries | — |

Sources: [test/test-all.sh:13-47](), [test/test-pre.sh:1-136](), [test/test-basic.sh:7-8](), [test/test-llvm.sh:7](), [test/test-qemu-mode.sh:5]()

## Test Execution Framework

The test framework uses a three-phase approach: setup (pre), execution, and reporting (post). All test scripts source `test-pre.sh` at the beginning and `test-post.sh` at the end.

### Environment Setup (test-pre.sh)

The [test/test-pre.sh:1-136]() script initializes the testing environment and validates system requirements:

**Pre-Test Initialization (test-pre.sh)**

```mermaid
graph TB
    subgraph "First Run Only: AFL_TEST_DEPTH == 1"
        check1["test -z '' — verify test command (line 16)"]
        check2["type grep — verify grep command (line 17)"]
        check3["grep -qE — verify -q and -E option support (line 19)"]
        check4["diff test.1 test.2 — verify diff works (line 28)"]
        grepopt["Set GREPAOPTION for -a flag (lines 34-38)"]
        compcov["Define test_compcov_binary_functionality (lines 40-52)"]
    end

    subgraph "Every Run"
        unsetenv["unset_afl_env — clear AFL_* vars except AFL_TEST_*, AFL_PATH (lines 76-91)"]
        exports["Export: AFL_EXIT_WHEN_DONE=1, AFL_EXIT_ON_TIME=60, AFL_SKIP_CPUFREQ=1, AFL_PATH (lines 94-98)"]
        colors["Set GREY/BLUE/GREEN/RED/YELLOW/RESET (lines 110-115)"]
        sys["SYS=uname -m or CPU_TARGET override (lines 117-122)"]
        mem["MEM_LIMIT=none (line 124)"]
        code["CODE=0, INCOMPLETE=0 (lines 134-135)"]
    end

    check1 --> check2 --> check3 --> check4 --> grepopt --> compcov
    compcov --> unsetenv --> exports --> colors --> sys --> mem --> code
```

Sources: [test/test-pre.sh:7-136]()

### Test Verification Pattern

Each test script follows a consistent pattern for verification using standard shell commands and AFL++ tools like `afl-showmap`:

**Standard Test Procedure**

```mermaid
graph TB
    compile["Compile: afl-clang-fast -o test-instr.plain test-instr.c"]
    showmap1["afl-showmap: echo 0 | run — saves coverage map A"]
    showmap2["afl-showmap: empty stdin — saves coverage map B"]
    diff["diff map-A map-B — must differ (different inputs, different coverage)"]
    tuples["Count tuples via afl-showmap grep Captur — expect 1-22 locations"]
    fuzz["afl-fuzz -V07 -i in -o out — run for ~10 seconds"]
    verify["Check: out/default/queue/id:000002* exists (2+ inputs discovered)"]

    compile --> showmap1
    compile --> showmap2
    showmap1 --> diff
    showmap2 --> diff
    diff --> tuples
    tuples --> fuzz
    fuzz --> verify
```

Sources: [test/test-basic.sh:11-229]()

## Instrumentation Tests

### LLVM Mode (test-llvm.sh)

LLVM mode is validated for standard instrumentation, thread-safe counters, and shared object support.

*   **Thread-safe Instrumentation**: Verified by setting `AFL_LLVM_THREADSAFE_INST=1` and checking that `afl-showmap` reports valid instrumented locations [test/test-llvm.sh:42-62]().
*   **Shared Objects**: Validates that instrumented shared libraries can be preloaded via `AFL_PRELOAD` and still contribute to coverage in a separate caller binary [test/test-llvm.sh:72-105]().
*   **Hardening**: Checks if `AFL_HARDEN=1` correctly adds stack protection and fortification symbols like `stack_chk_fail` to the binary [test/test-llvm.sh:116-123]().

Sources: [test/test-llvm.sh:42-123]()

### GCC Plugin Tests (test-gcc-plugin.sh)

Tests the GCC plugin instrumentation backend, including specific fixes for GCC-related CFG issues.

**GCC Plugin Validation:**
*   **Setjmp/Returns_Twice Fix**: GCC 13+ requires `returns_twice` calls (like `setjmp`) to be the first statement in their basic block. The test suite verifies this fix using `-fchecking` and inspecting the GIMPLE dump (extension `.afl`) to ensure instrumentation is placed in a separate preceding block [test/test-gcc-plugin.sh:113-156]().
*   **Persistent Mode**: Validates `__AFL_LOOP` support in GCC plugin mode [test/test-gcc-plugin.sh:99-111]().
*   **Instrument List**: Confirms that `AFL_GCC_INSTRUMENT_FILE` correctly filters which source files are instrumented [test/test-gcc-plugin.sh:85-98]().

Sources: [test/test-gcc-plugin.sh:6-156]()

## Execution Mode Tests

### QEMU Mode Tests (test-qemu-mode.sh)

Validates binary-only fuzzing through QEMU user-mode emulation.

**QEMU Test Architecture**

```mermaid
graph TB
    subgraph "QEMU Mode Tests"
        basic["Basic QEMU Mode<br/>Standard execution"]
        entrypoint["AFL_ENTRYPOINT<br/>Custom start address"]
        compcov["ComCov Support<br/>libcompcov.so"]
        cmplog["CmpLog Support<br/>Comparison tracking"]
        persistent["Persistent Mode<br/>AFL_QEMU_PERSISTENT_ADDR"]
    end

    qemu-trace["afl-qemu-trace<br/>Modified QEMU"] --> basic
    qemu-trace --> entrypoint
    qemu-trace --> compcov
    qemu-trace --> cmplog
    qemu-trace --> persistent

    basic --> verify1["Verify queue growth"]
    entrypoint --> verify2["Verify discovered inputs"]
    compcov --> verify3["Verify new tuples"]
    cmplog --> verify4["Verify crash discovery"]
    persistent --> verify5["Verify 2x+ speedup"]
```

Sources: [test/test-qemu-mode.sh:1-290]()

### Unicorn Mode Tests (test-unicorn-mode.sh)

Validates CPU emulation-based fuzzing through the Unicorn engine.

**Unicorn Test Flow:**
1.  **Python Venv**: Loads the Python virtual environment [test/test-unicorn-mode.sh:5]().
2.  **Persistent Mode**: Tests C-based persistent mode harnesses [test/test-unicorn-mode.sh:37-49]().
3.  **Python API**: Verifies `unicornafl` Python module by running `simple_test_harness.py` [test/test-unicorn-mode.sh:60-77]().
4.  **ComCov/CmpLog**: Tests comparison coverage and logging via `UNICORN_AFL_CMPCOV=1` [test/test-unicorn-mode.sh:83-114]().

Sources: [test/test-unicorn-mode.sh:1-131]()

### Frida Mode Tests (test-frida-mode.sh)

Validates dynamic instrumentation using Frida.

*   **Standard Frida**: Runs `afl-fuzz` with the `-O` flag to enable Frida mode [test/test-frida-mode.sh:25-36]().
*   **Persistent Frida**: Validates `AFL_FRIDA_PERSISTENT_ADDR` for in-memory fuzzing loops and checks for performance improvements over standard execution [test/test-frida-mode.sh:58-97]().

Sources: [test/test-frida-mode.sh:1-111]()

## Unit Tests

AFL++ includes comprehensive unit tests for core data structures and algorithms using the `cmocka` testing framework.

### Unit Test Components

| Test File | Target Logic | Key Functions Tested |
|-----------|--------------|----------------------|
| [test/unittests/unit_maybe_alloc.c:1-227]() | Memory Allocation | `next_pow2`, `afl_realloc`, `afl_free` |
| [test/unittests/unit_list.c:1-140]() | Linked Lists | `list_append`, `list_contains`, `LIST_FOREACH` |
| [test/unittests/unit_rand.c]() | RNG | `rand_next`, `rand_below` |
| [test/unittests/unit_hash.c]() | Hashing | `hash64` |
| [test/unittests/unit_preallocable.c]() | Preallocable Buffers | `prealloc_init`, `prealloc_get`, `prealloc_release` |

Sources: [test/unittests/unit_maybe_alloc.c:1-227](), [test/unittests/unit_list.c:1-140](), [test/unittests/unit_rand.c](), [test/unittests/unit_hash.c](), [test/unittests/unit_preallocable.c]()

## Status Monitoring (afl-whatsup)

The `afl-whatsup` utility summarizes the status of running fuzzer instances by parsing `fuzzer_stats` files [afl-whatsup:193-196]().

**Metrics Aggregated:**
*   **Total Execs**: Sum of `execs_done` across all instances [afl-whatsup:137-137]().
*   **Peak Coverage**: Highest `bitmap_cvg` reported across synchronized instances [afl-whatsup:209-215]().
*   **Fuzzer Health**: Checks if `fuzzer_pid` is still alive via `kill -0` [afl-whatsup:231-231]().

Sources: [afl-whatsup:1-300]()

---

# Page: CI/CD and Container Deployment

# CI/CD and Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/container.yml](.github/workflows/container.yml)
- [.github/workflows/rust_custom_mutator.yml](.github/workflows/rust_custom_mutator.yml)
- [Android.bp](Android.bp)
- [Dockerfile](Dockerfile)
- [test/test-nyx-mode.sh](test/test-nyx-mode.sh)

</details>



This page covers the GitHub Actions workflows that validate AFL++ on every push and pull request, and the Docker-based container image that is built and published to Docker Hub. For the test scripts that those workflows invoke, see the Test Suite and Validation page ([8.1]()). For code formatting checks, see Code Quality and Development Practices ([8.3]()).

---

## Workflow Overview

AFL++ uses several GitHub Actions workflow files under `.github/workflows/`:

| File | Purpose | Trigger |
|---|---|---|
| `ci.yml` | Build and test across LLVM versions, GCC versions, and OS targets | Push to `stable`/`dev`; PRs to `dev` |
| `container.yml` | Build Docker image, run container tests, publish multi-arch image | Push to `stable`/`dev`/tags; PRs to `stable` |
| `codeql-analysis.yml` | Static analysis via GitHub CodeQL (currently disabled) | Push/PR to `currentlydisabled` branch |
| `rust_custom_mutator.yml` | Compile and test Rust custom mutator bindings | Push to `stable`/`dev`; PRs to `dev` |
| `code-format.yml` | Check code formatting with `clang-format` (currently disabled) | Push to `stable`/`dev`; PRs to `dev` |

All workflows use the `concurrency` key with `cancel-in-progress: true`, so redundant runs on the same branch/ref are cancelled automatically.

Sources: [.github/workflows/ci.yml:1-14](), [.github/workflows/container.yml:1-15](), [.github/workflows/codeql-analysis.yml:1-16](), [.github/workflows/rust_custom_mutator.yml:1-14](), [.github/workflows/code-format.yml:1-14]()

---

## CI Workflow (`ci.yml`)

**Workflow diagram — jobs and their relationships:**

```mermaid
flowchart TD
  trigger["Push to stable/dev\nor PR to dev"]
  trigger --> old["check-compiler-passes-old\n(ubuntu-22.04)\nLLVM 14, 15"]
  trigger --> new["check-compiler-passes-new\n(ubuntu-24.04)\nLLVM 16..21"]
  trigger --> gcc["check-gcc\n(ubuntu-22.04 gcc-10/llvm-14)\n(ubuntu-24.04 gcc-14/llvm-18)"]
  trigger --> linux["linux\n(ubuntu-24.04 x86_64)\n(ubuntu-24.04-arm ARM64)"]
  trigger --> macos["macos\n(macOS-latest)"]
```

Sources: [.github/workflows/ci.yml:16-173]()

### Job: `check-compiler-passes-old`

Runs on `ubuntu-22.04`. Tests LLVM versions 14 and 15 via a `matrix.version` strategy [[.github/workflows/ci.yml:18-21]]().

**Steps:**
1. Install packages: `build-essential`, `libcmocka-dev`, `python3-dev`, `gcc-12-plugin-dev`, and others [[.github/workflows/ci.yml:32-32]]().
2. Install versioned LLVM tools: `clang-$VERSION`, `llvm-$VERSION`, `llvm-$VERSION-dev`, `lld-$VERSION` [[.github/workflows/ci.yml:34-34]]().
3. For LLVM versions other than 15, also install `libclang-$VERSION-dev` [[.github/workflows/ci.yml:37-38]]().
4. Build AFL++ with `ASAN_BUILD=1 NO_NYX=1 NO_UNICORN=1 NO_FRIDA=1 NO_QEMU=1 LLVM_CONFIG=llvm-config-$VERSION` [[.github/workflows/ci.yml:42-42]]().
5. Run `make llvm-build-test` to verify LLVM passes compile correctly [[.github/workflows/ci.yml:44-44]]().
6. Apply system config (`sudo -E ./afl-system-config`) then run `make tests` [[.github/workflows/ci.yml:46-46]]().

Environment variables set for all steps:
- `AFL_SKIP_CPUFREQ: 1` [[.github/workflows/ci.yml:23-23]]()
- `AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES: 1` [[.github/workflows/ci.yml:24-24]]()

Sources: [.github/workflows/ci.yml:17-46]()

### Job: `check-compiler-passes-new`

Runs on `ubuntu-24.04`. Tests LLVM versions 16, 17, 18, 19, 20, and 21 via `matrix.version` [[.github/workflows/ci.yml:51-51]]().

Key difference from the `old` job: LLVM versions ≥ 20 are not available in the default Ubuntu apt repository, so they are installed using the upstream `llvm.sh` installer script from `apt.llvm.org`, followed by an `update-alternatives` registration [[.github/workflows/ci.yml:65-70]]().

Sources: [.github/workflows/ci.yml:47-84]()

### Job: `check-gcc`

Tests building AFL++ with specific GCC and LLVM version pairings [[.github/workflows/ci.yml:89-95]]():

| `os` | `gcc` | `llvm` |
|---|---|---|
| `ubuntu-22.04` | 10 | 14 |
| `ubuntu-24.04` | 14 | 18 |

The build uses `CC=gcc-$GCC CXX=g++-$GCC make -j$(nproc) NO_NYX=1 LLVM_CONFIG=llvm-config-$LLVM source-only` [[.github/workflows/ci.yml:114-116]]().

An additional explicit step compiles `instrumentation/afl-compiler-rt.o.c` directly with the versioned GCC binary to catch GCC-specific issues (e.g., TLS alignment, `_Static_assert`) that would be hidden because `GNUmakefile.llvm` overrides `CC` to `clang` [[.github/workflows/ci.yml:121-123]]().

Sources: [.github/workflows/ci.yml:86-125]()

### Job: `linux`

Runs a full `distrib` build (all components including QEMU and FRIDA) on both `ubuntu-24.04` (x86_64) and `ubuntu-24.04-arm` (ARM64) [[.github/workflows/ci.yml:131-131]](). Uses LLVM 15, GCC 12, and `ASAN_BUILD=1` [[.github/workflows/ci.yml:148-148]]().

Sources: [.github/workflows/ci.yml:127-150]()

---

## Container Workflow (`container.yml`)

This workflow builds the AFL++ Docker image, runs the test suite inside the container, and — on pushes to the official repository — publishes a multi-architecture image to Docker Hub.

**Container pipeline diagram:**

```mermaid
flowchart TD
  trigger["Push to stable/dev/tag\nor PR to stable"]
  trigger --> bat["build-and-test\n(matrix: ubuntu-24.04, ubuntu-24.04-arm)"]
  bat --> build["docker build-push-action\n(build-args: TEST_BUILD=1)\ntag: aflplusplus:test"]
  build --> test["docker run aflplusplus:test\napt-get install libcmocka-dev\nmake -i tests"]
  test --> guard{"event==push\nAND repo==AFLplusplus/AFLplusplus?"}
  guard -- yes --> push["push\n(runs-on: ubuntu-latest)"]
  push --> login["docker/login-action\ndocker.io credentials"]
  login --> tags["compute tags:\n- aflplusplus/aflplusplus:branch-or-tag\n- aflplusplus/aflplusplus:latest (stable only)"]
  tags --> multiarch["docker build-push-action\nplatforms: linux/amd64, linux/arm64\npush: true"]
```

Sources: [.github/workflows/container.yml:17-79]()

### `build-and-test` Job

- Runs on both `ubuntu-24.04` and `ubuntu-24.04-arm` runners [[.github/workflows/container.yml:21-23]]().
- Uses `docker/build-push-action` with `load: true` and `TEST_BUILD=1` build argument [[.github/workflows/container.yml:30-38]]().
- The `TEST_BUILD=1` build argument causes the `Dockerfile` to skip `make install` after building [[Dockerfile:86-86]](), [[Dockerfile:93-93]]().
- After the image is built, the test suite is executed inside the container with `docker run --rm aflplusplus:test bash -c "apt-get update && apt-get install -y libcmocka-dev && make -i tests"` [[.github/workflows/container.yml:41-45]]().

Sources: [.github/workflows/container.yml:17-45]()

### `push` Job

- Only runs if `github.event_name == 'push'` and `github.repository == 'AFLplusplus/AFLplusplus'`, preventing forks from publishing [[.github/workflows/container.yml:51-51]]().
- Computes tags: every push gets a tag matching the branch or tag name (e.g., `aflplusplus/aflplusplus:dev`); pushes to `stable` additionally tag as `aflplusplus/aflplusplus:latest` [[.github/workflows/container.yml:64-70]]().
- Builds a true multi-arch manifest (`linux/amd64,linux/arm64`) and pushes it to `docker.io` [[.github/workflows/container.yml:72-79]]().

Sources: [.github/workflows/container.yml:46-79]()

---

## Dockerfile

The `Dockerfile` produces a single-stage image named `aflplusplus` based on `ubuntu:24.04` [[Dockerfile:8-8]]().

**Dockerfile structure diagram:**

```mermaid
flowchart TD
  base["FROM ubuntu:24.04\nAS aflplusplus"]
  base --> env["ENV variables\nNO_CORESIGHT=1\nNO_NYX=1\nLLVM_VERSION=20\nGCC_VERSION=11\nNO_ARCH_OPT=1\nIS_DOCKER=1"]
  env --> pkg1["apt-get install: wget, ca-certificates, apt-utils"]
  pkg1 --> pkg2["apt-get install:\nbuild tools, git, python3, libtool,\ngcc-11, g++-11, gcc-11-plugin-dev,\nclang-20, llvm-20, lld-20, libclang-20-dev,\nlibc++-20-dev, libclang-rt-20-dev,\n(amd64: gcc-11-multilib)\n(arm64: libcapstone-dev)"]
  pkg2 --> alts["update-alternatives:\ngcc -> gcc-11\ng++ -> g++-11\nc++ -> g++-11\nclang -> clang-20\nclang++ -> clang++-20"]
  alts --> rust["wget rustup.rs\nCARGO_HOME=/etc/cargo\nPATH += /etc/cargo/bin"]
  rust --> aflcov["git clone cov-analysis\nmake install cov-analysis"]
  aflcov --> workdir["WORKDIR /AFLplusplus\nCOPY . ."]
  workdir --> venv["python3 -m venv .venv\nPATH prepend .venv/bin"]
  venv --> build["sed -i remove leading dash from GNUmakefile\nmake clean && make distrib\n(if not TEST_BUILD: make install)\nrestore GNUmakefile"]
  build --> shell["configure vim, bash_completion,\naliases, PS1 prompt"]
```

Sources: [Dockerfile:1-99]()

### Key Configuration Details

| Parameter | Value | Notes |
|---|---|---|
| Base image | `ubuntu:24.04` | [[Dockerfile:8-8]]() |
| `LLVM_VERSION` | `20` | Sets `LLVM_CONFIG=llvm-config-20` [[Dockerfile:20-20]], [[Dockerfile:71-71]]() |
| `GCC_VERSION` | `11` | GCC 12 produces compile errors for some targets [[Dockerfile:22-22]]() |
| `NO_CORESIGHT` | `1` | CoreSight requires specific ARM64 boards [[Dockerfile:14-14]]() |
| `NO_NYX` | `1` | Nyx requires KVM, unavailable in containers [[Dockerfile:16-16]]() |
| `NO_ARCH_OPT` | `1` | Disables architecture-specific CPU optimizations [[Dockerfile:28-28]]() |
| `IS_DOCKER` | `1` | Build system detects container environment [[Dockerfile:29-29]]() |
| `AFL_SKIP_CPUFREQ` | `1` | CPU frequency scaling not available in containers [[Dockerfile:72-72]]() |
| `AFL_TRY_AFFINITY` | `1` | Try but don't fail on CPU affinity [[Dockerfile:73-73]]() |
| `AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES` | `1` | Suppress crash reporting warnings [[Dockerfile:74-74]]() |

Sources: [Dockerfile:1-78]()

### Build Step Detail

[Dockerfile:91-94]() contains a notable workaround: before running `make distrib`, the `Dockerfile` strips leading dashes from `GNUmakefile` recipe lines using `sed -i.bak 's/^	-/	/g'`. In GNU Make, a leading `-` on a recipe line suppresses error exit. Removing them causes `make` to stop on errors during the Docker build, surfacing failures that would otherwise be silently ignored. The original `GNUmakefile` is restored from the `.bak` copy afterward.

Sources: [Dockerfile:91-94]()

### `.dockerignore`

The `.dockerignore` file excludes pre-built binary artifacts and generated files from the Docker build context, keeping the context small and ensuring the image is built from source:

- Pre-compiled binaries: `afl-fuzz`, `afl-cc`, `afl-showmap`, `afl-tmin`, etc [[.dockerignore:18-54]]().
- Object files (`*.o`), shared libraries (`*.so`), Python bytecode (`*.pyc`) [[.dockerignore:3-5]]().
- Test output directories (`in`, `out`, `core*`) [[.dockerignore:56-65]]().
- The `.git` directory and GitHub Actions configs (`.github`) [[.dockerignore:9-11]]().
- Submodule build outputs: `unicorn_mode/unicornafl`, `qemu_mode/qemu-*` [[.dockerignore:67-75]]().

Sources: [.dockerignore:1-75]()

---

## CodeQL Analysis (`codeql-analysis.yml`)

The CodeQL workflow is currently disabled (trigger branch set to `currentlydisabled` [[.github/workflows/codeql-analysis.yml:8-11]]()). When active, it:

1. Uses the existing `docker.io/aflplusplus/aflplusplus:dev` image as the job container [[.github/workflows/codeql-analysis.yml:22-23]]().
2. Rebuilds AFL++ with `make -i all` so CodeQL can monitor the compilation [[.github/workflows/codeql-analysis.yml:37-37]]().
3. Analyzes `cpp` and `python` languages [[.github/workflows/codeql-analysis.yml:32-32]]().

Sources: [.github/workflows/codeql-analysis.yml:1-39]()

---

## Rust Custom Mutator Workflow (`rust_custom_mutator.yml`)

Validates the Rust bindings in `custom_mutators/rust/` on `ubuntu-22.04` [[.github/workflows/rust_custom_mutator.yml:19-25]](). Steps:

1. Install stable Rust toolchain via `actions-rs/toolchain` [[.github/workflows/rust_custom_mutator.yml:28-31]]().
2. `cargo check` — verify compilation [[.github/workflows/rust_custom_mutator.yml:33-33]]().
3. `cargo test` — run general tests [[.github/workflows/rust_custom_mutator.yml:35-35]]().
4. `cargo test --features=afl_internals` in the `custom_mutator` subdirectory to test the `afl_internals` feature flag [[.github/workflows/rust_custom_mutator.yml:37-37]]().

Sources: [.github/workflows/rust_custom_mutator.yml:1-37]()

---

## Environment Variable Flow in CI

The following diagram maps which environment variables are set at which layer (workflow vs. Dockerfile) and what they suppress or control:

```mermaid
flowchart LR
  subgraph "ci.yml env block"
    SKIP["AFL_SKIP_CPUFREQ=1"]
    MISS["AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1"]
  end

  subgraph "Dockerfile ENV"
    DSKIP["AFL_SKIP_CPUFREQ=1"]
    DMISS["AFL_I_DONT_CARE_ABOUT_MISSING_CRASHES=1"]
    DTRY["AFL_TRY_AFFINITY=1"]
    DLLVM["LLVM_CONFIG=llvm-config-20"]
    DOPT["NO_ARCH_OPT=1"]
    DDOCKER["IS_DOCKER=1"]
  end

  subgraph "afl-fuzz / build"
    CPUFREQ["CPU frequency scaling check"]
    CRASH["crash reporting check"]
    AFFINITY["CPU affinity binding"]
    LLVMCFG["LLVM tool selection"]
    ARCHOPT["arch-specific CFLAGS"]
    DOCKERBRANCH["IS_DOCKER build path"]
  end

  SKIP --> CPUFREQ
  MISS --> CRASH
  DSKIP --> CPUFREQ
  DMISS --> CRASH
  DTRY --> AFFINITY
  DLLVM --> LLVMCFG
  DOPT --> ARCHOPT
  DDOCKER --> DOCKERBRANCH
```

Sources: [.github/workflows/ci.yml:22-24](), [Dockerfile:14-77]()

---

## Summary of Build Flags per CI Job

| Job | `ASAN_BUILD` | `NO_NYX` | `NO_QEMU` | `NO_UNICORN` | `NO_FRIDA` | Make target |
|---|---|---|---|---|---|---|
| `check-compiler-passes-old` | 1 | 1 | 1 | 1 | 1 | `all` + `llvm-build-test` |
| `check-compiler-passes-new` | 1 | 1 | 1 | 1 | 1 | `all` + `llvm-build-test` |
| `check-gcc` | — | 1 | — | — | — | `source-only` |
| `linux` | 1 | 1 | — | — | — | `distrib` |
| `macos` | 1 | — | — | — | — | `afl-fuzz` (single target) |
| Docker (`container.yml`) | — | 1 | — | — | — | `distrib` |

Sources: [.github/workflows/ci.yml:42-166](), [Dockerfile:91-95]()

---

# Page: Code Quality and Development Practices

# Code Quality and Development Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.custom-format.py](.custom-format.py)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [LICENSE.Apache-2.0](LICENSE.Apache-2.0)
- [LICENSE.COMMERCIAL](LICENSE.COMMERCIAL)
- [LICENSING.md](LICENSING.md)
- [docs/COPYING](docs/COPYING)
- [dynamic_list.txt](dynamic_list.txt)
- [frida_mode/include/util.h](frida_mode/include/util.h)
- [frida_mode/src/util.c](frida_mode/src/util.c)
- [frida_mode/update_frida_version.sh](frida_mode/update_frida_version.sh)
- [include/afl-prealloc.h](include/afl-prealloc.h)
- [include/alloc-inl.h](include/alloc-inl.h)
- [include/hash.h](include/hash.h)
- [include/list.h](include/list.h)
- [include/xxhash.h](include/xxhash.h)
- [src/afl-performance.c](src/afl-performance.c)
- [utils/afl_proxy/afl-proxy.c](utils/afl_proxy/afl-proxy.c)
- [utils/aflpp_driver/GNUmakefile](utils/aflpp_driver/GNUmakefile)
- [utils/aflpp_driver/aflpp_driver.c](utils/aflpp_driver/aflpp_driver.c)
- [utils/analysis_scripts/queue2csv.sh](utils/analysis_scripts/queue2csv.sh)

</details>



This document describes AFL++'s code quality standards, static analysis infrastructure, and development practices. It covers code formatting standards, security analysis with CodeQL, development workflow, and contribution guidelines for developers.

For information about the functional test suite and validation procedures, see [8.1 Test Suite and Validation](). For details on the CI/CD pipelines and container deployment, see [8.2 CI/CD and Container Deployment]().

## Overview

AFL++ maintains code quality through multiple mechanisms:

- **Code Formatting**: Standardized C/C++ formatting using `clang-format` and a custom Python wrapper `.custom-format.py` [.custom-format.py:1-9]().
- **Static Analysis**: Security vulnerability detection via GitHub CodeQL.
- **Development Workflow**: Branch strategy requiring all pull requests to target the `dev` branch [CONTRIBUTING.md:5]().
- **Contribution Guidelines**: Pull request standards, coding style, and documentation requirements defined in `CONTRIBUTING.md` [CONTRIBUTING.md:1-61]().
- **Symbol Management**: Control of exported symbols via `dynamic_list.txt` [dynamic_list.txt:1-57]().
- **Licensing Compliance**: Enforcement of AGPL-3.0-or-later and Apache-2.0 per-file licensing [CONTRIBUTING.md:62-88]().
- **Memory Safety**: Use of error-checking, memory-zeroing allocation routines to detect use-after-free and off-by-one writes [include/alloc-inl.h:2-26]().

Quality checks run automatically on every push to the `stable` and `dev` branches, as well as on all pull requests to `dev`. The CI/CD infrastructure validates compatibility across multiple LLVM versions (currently targeting version 18) [.custom-format.py:33]().

## Code Formatting Standards

### Clang-Format and Custom Formatter

AFL++ uses `clang-format` to enforce consistent code style, supplemented by a custom script `.custom-format.py` to handle specific AFL++ stylistic requirements such as macro alignment and brace spacing.

Title: Code Formatting Pipeline
```mermaid
flowchart TD
    subgraph "Formatting Process (.custom-format.py)"
        input["Input: Source File"]
        check_env["Check LLVM_VERSION &<br/>CLANG_FORMAT_BIN"]
        
        subgraph "Transformation Loop"
            run_cf["Run clang-format"]
            cmt_pad["Pad trailing comments /* ... */<br/>to COLUMN_LIMIT"]
            macro_fix["Handle #define multiline<br/>backslash alignment"]
            brace_fix["Ensure newline after { and }<br/>in specific contexts"]
        end
        
        cache["Check/Update<br/>.format-cache/"]
        output["Output: Formatted Code"]
        
        input --> check_env
        check_env --> run_cf
        run_cf --> cmt_pad
        cmt_pad --> macro_fix
        macro_fix --> brace_fix
        brace_fix --> cache
        cache --> output
    end
```
Sources: [.custom-format.py:1-200]()

The formatting infrastructure includes:
- **`.clang-format`**: Defines the base configuration with a 80-character `ColumnLimit` [.clang-format:47]() and 2-space `IndentWidth` [.clang-format:75](). It uses a custom brace wrapping style [.clang-format:24-39]() and preserves include blocks [.clang-format:62]().
- **`.custom-format.py`**: A wrapper that calls `clang-format` and applies additional logic. It ensures that trailing comments are padded to the `COLUMN_LIMIT` [.custom-format.py:104-115]() and manages backslash alignment in multiline `#define` blocks [.custom-format.py:117-140](). It defaults to LLVM version 18 [.custom-format.py:33]().
- **Caching**: Uses a `.format-cache` directory [.custom-format.py:36-37]() and SHA256 hashes of the file content, the script itself, and the `clang-format` version to speed up repeated runs [.custom-format.py:148-177]().

Sources: [.custom-format.py:33-177](), [.clang-format:24-75]()

### Format Enforcement

The `make code-format` target (triggered in CI) ensures that all contributions match the project style [CONTRIBUTING.md:10](). Developers are instructed to run this before submitting pull requests [CONTRIBUTING.md:9-11](). If a new file is added, it should be formatted directly using the script: `./.custom-format.py -i <file>` [CONTRIBUTING.md:16-18]().

Sources: [CONTRIBUTING.md:9-18](), [.custom-format.py:180-200]()

## Static Analysis and Symbol Export

### Symbol Export Control (`dynamic_list.txt`)
AFL++ uses a dynamic list to control which symbols are exported. This is critical for the instrumentation runtime to avoid symbol collisions with the target application and to ensure that only intended APIs are visible to the fuzzer and target.

| Category | Key Symbols |
|----------|-------------|
| **Instrumentation Hooks** | `__afl_area_ptr`, `__afl_trace`, `__sanitizer_cov_trace_pc_guard` [dynamic_list.txt:6, 31, 53]() |
| **CmpLog Hooks** | `__cmplog_ins_hookN`, `__cmplog_rtn_hook` [dynamic_list.txt:37, 40]() |
| **Runtime Control** | `__afl_persistent_loop`, `__afl_manual_init` [dynamic_list.txt:24, 22]() |
| **LibFuzzer Compat** | `LLVMFuzzerTestOneInput` [dynamic_list.txt:56]() |

Sources: [dynamic_list.txt:1-57]()

## Internal Performance and Utility Modules

AFL++ utilizes specialized modules for performance-critical operations like hashing and random number generation.

### Performance-Optimized Hashing
The `src/afl-performance.c` file implements high-performance hashing used for bitmap classification and testcase identification.
- **XXH3**: AFL++ uses `XXH3_64bits` for 64-bit hashing, which is approximately 30% faster than Murmur [src/afl-performance.c:82-83]().
- **T1HA**: On systems with AVX2, AFL++ can leverage `t1ha0_ia32aes_b.h` [src/afl-performance.c:18-23]().
- **SHA1**: A public-domain SHA1 implementation is included for cryptographic hashing needs [src/afl-performance.c:137-216]().

### Fast PRNG (Pseudo-Random Number Generator)
AFL++ implements the Romu family of generators for speed:
- **romuDuoJr**: Used on 64-bit systems [src/afl-performance.c:44-53]().
- **RomuTrio32**: Used on 32-bit systems [src/afl-performance.c:56-68]().
- **rand_set_seed**: Initializes the generator state from a 64-bit seed [src/afl-performance.c:30-39]().

Sources: [src/afl-performance.c:18-109](), [include/xxhash.h:40-83]()

## Error Handling and Memory Management

AFL++ provides a set of robust macros and functions to ensure code quality at runtime, particularly regarding memory allocation and error reporting.

### Secure Allocators
The `include/alloc-inl.h` header provides wrappers around standard allocation functions that include integrity checks:
- **`ck_alloc`**: Allocates and zeros memory, aborting on failure [include/alloc-inl.h:102-111]().
- **`ck_free`**: Frees memory while providing hooks for double-free detection in debug builds [include/alloc-inl.h:116-122]().
- **`ALLOC_CHECK_SIZE`**: A last-resort defense against integer overflows by enforcing `MAX_ALLOC` limits [include/alloc-inl.h:66-71]().

### Data Structures and Preallocation
To avoid frequent `malloc`/`free` overhead for small, frequently reused elements, AFL++ uses a preallocation strategy defined in `include/afl-prealloc.h`.
- **`PREALLOCABLE`**: A macro that adds a `pre_status_t` member to a struct [include/afl-prealloc.h:50]().
- **`PRE_ALLOC`**: Attempts to reuse an element from a preallocated buffer before falling back to `malloc` [include/afl-prealloc.h:60-90]().
- **`PRE_FREE`**: Returns an element to the preallocated buffer or calls `DFL_ck_free` if it was heap-allocated [include/afl-prealloc.h:109-142]().

The linked list implementation in `include/list.h` utilizes this preallocation for its `element_t` nodes, defaulting to a `LIST_PREALLOC_SIZE` of 64 [include/list.h:40-57]().

Sources: [include/alloc-inl.h:1-182](), [include/afl-prealloc.h:1-144](), [include/list.h:1-184]()

## Contribution Guidelines and Development Practices

### General Rules
Developers must adhere to the following standards defined in `CONTRIBUTING.md`:
- **Branching**: All PRs must target the `dev` branch [CONTRIBUTING.md:5]().
- **Style**: No "camelCase". Use AFL style (snake_case) and project-specific macros like `WARNF`, `FATAL`, and `MAP_SIZE` [CONTRIBUTING.md:20-21]().
- **Documentation**: Docs should be Markdown, use underscores in filenames, and maintain a maximum of 80 characters per line [CONTRIBUTING.md:42-49]().
- **Portability**: Makefiles and patches must be generalized to run on multiple platforms [CONTRIBUTING.md:23-25]().

Title: Contribution and PR Workflow
```mermaid
graph TD
    subgraph "Natural Language Space"
        feature["New Feature or Bugfix"]
        coding["Coding Style Enforcement"]
        doc_std["Documentation Standards"]
        legal["Licensing Requirements"]
    end

    subgraph "Code Entity Space"
        dev_branch["target: dev branch (CONTRIBUTING.md:5)"]
        no_camel["No camelCase (CONTRIBUTING.md:20)"]
        format_cmd["make code-format (CONTRIBUTING.md:10)"]
        md_files["*.md underscores (CONTRIBUTING.md:43-46)"]
        agpl_check["SPDX-License-Identifier (CONTRIBUTING.md:70-77)"]
    end

    feature --- dev_branch
    coding --- no_camel
    coding --- format_cmd
    doc_std --- md_files
    legal --- agpl_check
```
Sources: [CONTRIBUTING.md:1-88]()

### Licensing of Contributions
AFL++ uses a dual-licensing model. By contributing, developers agree to the following:
- **Default License**: Contributions to existing files follow that file's `SPDX-License-Identifier` (usually Apache-2.0 or AGPL-3.0-or-later) [CONTRIBUTING.md:70-77]().
- **New Files**: Must be licensed under **AGPL-3.0-or-later** unless an exception is granted [CONTRIBUTING.md:78-79]().
- **Commercial Rights**: Contributors grant maintainers the right to re-license contributions under the project's commercial license [CONTRIBUTING.md:81-86]().

Sources: [CONTRIBUTING.md:62-88]()

---

# Page: Configuration and Reference

# Configuration and Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/env_variables.md](docs/env_variables.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)

</details>



This page provides a high-level technical reference for AFL++'s configuration mechanisms, including environment variables, command-line flags, and compiled-in defaults. It serves as the entry point for detailed configuration sub-pages.

## Configuration Architecture Overview

AFL++ configuration is managed through three primary channels, with a specific order of precedence: command-line arguments override environment variables, which in turn override compiled-in defaults defined in `config.h` [include/config.h:37-220]().

The compiler wrapper `afl-cc` and the fuzzer `afl-fuzz` use internal state structures to track these configurations. `afl-cc` uses `aflcc_state_t` [src/afl-cc.c:162-194]() to manage instrumentation modes (e.g., `INSTRUMENT_PCGUARD`, `INSTRUMENT_LTO`) [src/afl-cc.c:76-91]() and compiler dispatch logic. The core fuzzer relies on the `afl_state_t` structure to maintain the global fuzzer state, including memory maps and execution parameters.

### Configuration Data Flow

The diagram below illustrates how configuration flows from these sources into the core data structures and the runtime environment.

**Title: Configuration Source to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Input_Sources"
        CLI["Command-Line Arguments<br/>(argv)"]
        ENV["Environment Variables<br/>(getenv)"]
        DEFAULTS["config.h Defaults"]
    end
    
    subgraph "Compiler_Logic [src/afl-cc.c]"
        AFLCC_STATE["aflcc_state_t"]
        CC_PARSE["compiler_mode_by_cmdline()"]
        CC_ENV["compiler_mode_by_environ()"]
    end
    
    subgraph "Fuzzer_Logic [src/afl-fuzz.c]"
        AFL_STATE["afl_state_t"]
        INIT_ENV["read_afl_environment()"]
    end
    
    subgraph "Runtime_Logic [instrumentation/afl-compiler-rt.o.c]"
        RT_GLOBALS["__afl_area_ptr<br/>__afl_map_size<br/>__afl_ijon_bits"]
    end

    CLI --> CC_PARSE
    CLI --> AFL_STATE
    ENV --> CC_ENV
    ENV --> INIT_ENV
    DEFAULTS --> AFL_STATE
    DEFAULTS --> RT_GLOBALS
    
    CC_PARSE --> AFLCC_STATE
    CC_ENV --> AFLCC_STATE
    INIT_ENV --> AFL_STATE
```

**Sources:** [src/afl-cc.c:162-194](), [src/afl-cc.c:290-292](), [include/config.h:46-52](), [instrumentation/afl-compiler-rt.o.c:205-243](), [include/envs.h:31-132]()

---

## Environment Variables Reference

AFL++ exposes extensive functionality through `AFL_*` environment variables. These are centrally defined and tracked in `include/envs.h` [include/envs.h:31-132](). 

### Subsystem Categories
*   **Compiler Settings**: Control instrumentation modes via `AFL_CC_COMPILER` (values: `LLVM`, `LTO`, `GCC_PLUGIN`) [docs/env_variables.md:24-30](), enable sanitizers such as `AFL_USE_ASAN`, `AFL_USE_UBSAN`, or the new `AFL_USE_RTSAN` (Realtime Sanitizer) [docs/env_variables.md:104-120]().
*   **Instrumentation Features**: Enable C11 mode via `AFL_LLVM_C11` to record function local variable counts for queue scheduling [docs/Changelog.md:30-33](), or use `AFL_LLVM_BUG_*` flags (e.g., `AFL_LLVM_BUG_SCALAR`) to enable runtime oracles for bugs missed by ASan [docs/Changelog.md:113-132]().
*   **Fuzzer Core**: Manage execution timeouts (`AFL_HANG_TMOUT`), custom map sizes (`AFL_MAP_SIZE`), and input placeholders (`AFL_INPUT_PLACEHOLDER`) [include/envs.h:73-90]().
*   **Binary-Only Modes**: Specific flags for QEMU (e.g., `AFL_QEMU_MODE`), FRIDA (e.g., `AFL_FRIDA_PERSISTENT_ADDR`), and the new `qemu_bridge` mode [docs/Changelog.md:76-79]().
*   **Instrumentation Control**: Use `AFL_LLVM_ALLOWLIST` or `AFL_LLVM_DENYLIST` to filter which functions or files are instrumented [docs/Changelog.md:34-45]().

For a comprehensive list of all variables and their effects, see **[Environment Variables Reference](#9.1)**.

**Sources:** [include/envs.h:31-132](), [docs/env_variables.md:1-150](), [src/afl-cc.c:93-102](), [docs/Changelog.md:30-45](), [docs/Changelog.md:113-132]()

---

## Command-Line Options Reference

The `afl-fuzz` utility and associated tools use command-line flags to define the fuzzing campaign's parameters and behavior. These options are parsed during initialization.

### Primary Flag Categories
| Category | Flags | Description |
| :--- | :--- | :--- |
| **I/O** | `-i`, `-o` | Input seed directory and Output results directory [README.md:108-114](). |
| **Execution** | `-t`, `-m` | Timeout in ms and Memory limit in MB. Defaults are `EXEC_TIMEOUT` (1000ms) and `MEM_LIMIT` (0/disabled) [include/config.h:172-187](). |
| **Modes** | `-Q`, `-O`, `-U` | Enable QEMU, FRIDA, or Unicorn binary-only modes respectively [docs/INSTALL.md:175-176](). |
| **CmpLog** | `-c` | Specify a binary with CmpLog instrumentation for RedQueen-style solving [docs/fuzzing_in_depth.md:134-142](). |
| **Parallel** | `-M`, `-S` | Designate Main or Secondary instances for parallel fuzzing synchronization. |
| **Mutators** | `-x` | Path to a dictionary for syntax-aware mutation [README.md:115-115](). |
| **Misc** | `-I` | Call a tool when a new crash is found, receiving the crash as a parameter [docs/Changelog.md:94-95](). |

For detailed usage of each flag and auxiliary tools like `afl-cc`, `afl-cmin`, and `afl-tmin`, see **[Command-Line Options Reference](#9.2)**.

**Sources:** [README.md:108-115](), [include/config.h:172-187](), [docs/fuzzing_in_depth.md:134-142](), [docs/Changelog.md:94-95]()

---

## Usage Patterns and Best Practices

Successful fuzzing requires proper system preparation and campaign management. AFL++ provides tools to automate this, such as `afl-system-config` for tuning kernel parameters like `core_pattern` and shared memory settings [docs/INSTALL.md:115-120]().

### Campaign Workflow
1.  **Instrumentation**: Compile the target using `afl-cc`, selecting the appropriate mode (e.g., LTO, LLVM) [docs/fuzzing_in_depth.md:55-90]().
2.  **Corpus Preparation**: Minimize seeds to reduce redundant execution using tools like `afl-cmin` [docs/Changelog.md:12-13]().
3.  **Fuzzing**: Launch the campaign. Use `AFL_LLVM_CMPLOG=1` and `-c` to enable comparison logging for RedQueen-style solving [src/afl-fuzz-redqueen.c:297-301]().
4.  **Health Monitoring**: Use the new `afl-health` tool for advanced campaign checking and tips [docs/Changelog.md:22-24]().
5.  **Triage**: Replay crashes found in `output_dir/crashes/` by feeding them to the target [README.md:123-131]().

For practical examples and recommended workflows, see **[Usage Examples and Best Practices](#9.3)**.

**Sources:** [docs/INSTALL.md:115-120](), [docs/fuzzing_in_depth.md:7-15](), [src/afl-fuzz-redqueen.c:297-301](), [README.md:123-131](), [docs/Changelog.md:22-24]()

---

## Technical Reference Summary

The following diagram bridges the high-level configuration concepts to the specific code entities that implement them.

**Title: Configuration Structure Relationships**
```mermaid
classDiagram
    class afl_state_t {
        +u8* virgin_bits
        +u32 map_size
        +afl_forkserver_t fsrv
        +u64 start_time
    }
    class aflcc_state_t {
        +u8 compiler_mode
        +u8 instrument_mode
        +u8 cmplog_mode
        +u8** cc_params
    }
    class afl_forkserver_t {
        +u32 exec_tmout
        +u32 mem_limit
        +int control_fd
        +u8* trace_bits
    }

    afl_state_t *-- afl_forkserver_t : Manages Target Execution
    aflcc_state_t ..> afl_state_t : Configures Target Binary
    note for aflcc_state_t "Compiler state in src/afl-cc.c"
    note for afl_forkserver_t "Forkserver logic in instrumentation/afl-compiler-rt.o.c"
```

**Sources:** [src/afl-cc.c:162-194](), [instrumentation/afl-compiler-rt.o.c:205-230](), [include/config.h:46-47]()

---

# Page: Environment Variables Reference

# Environment Variables Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [config.h](config.h)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/env_variables.md](docs/env_variables.md)
- [include/afl-fuzz.h](include/afl-fuzz.h)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [types.h](types.h)

</details>



This page provides a comprehensive reference for all environment variables used in AFL++. Environment variables control various aspects of compilation, instrumentation, runtime fuzzing behavior, shared memory communication, and binary-only instrumentation modes. They allow users to configure AFL++ without changing command-line options or recompiling the target.

## Overview

AFL++ extensively uses environment variables prefixed with `AFL_` to control its behavior. These include variables used during compilation (`afl-cc`), instrumentation passes, runtime execution (`afl-fuzz`), and binary-only fuzzing modes such as QEMU and Frida. The parsing and application of these variables happen primarily in:

- `aflcc_state_init()` and various `compiler_mode_by_environ()` functions in the compiler wrapper `src/afl-cc.c` [src/afl-cc.c:196-196](), [src/afl-cc.c:290-293]().
- Definitions and listings managed centrally in `include/envs.h` [include/envs.h:31-135]().
- Runtime state initialization in `afl-fuzz` which tracks environment settings in the `afl_env` struct within `afl_state_t`.

The following diagram illustrates the high-level data flow of environment variable influence across AFL++ components.

### AFL++ Environment Variable Data Flow
```mermaid
graph TB
    subgraph "Compilation_Phase"
        aflcc["src/afl-cc.c"] -- "reads_via" --> mode_env["compiler_mode_by_environ()"]
        mode_env -- "sets" --> CompilerVars["Compiler Vars (AFL_CC_COMPILER, AFL_LLVM_*, AFL_HARDEN)"]
    end
    
    subgraph "Instrumentation_Phase"
        InstrVars["Instrumentation Vars (AFL_INST_RATIO, AFL_LLVM_CMPLOG, AFL_LLVM_ALLOWLIST)"]
        InstrVars -- "configure" --> LLVMPasses["LLVM Passes / GCC Plugin"]
    end
    
    subgraph "Linker_Runtime_Phase"
        LinkVars["Link Variables (AFL_PATH, AFL_REAL_LD)"]
        LinkVars -- "inject" --> RuntimeLib["instrumentation/afl-compiler-rt.o.c"]
    end
    
    subgraph "Execution_Phase"
        aflFuzz["src/afl-fuzz.c"] -- "spawns" --> Target["Instrumented Target"]
        RuntimeExecVars["Runtime Vars (AFL_MAP_SIZE, AFL_DEBUG, AFL_NO_FORKSRV)"] -- "affect" --> Target
        Target -- "writes" --> ShmVars["Shared Memory Vars (__AFL_SHM_ID, __AFL_SHM_FUZZ_ID)"]
    end
```
Sources: [docs/env_variables.md:1-132](), [include/envs.h:18-135](), [src/afl-cc.c:289-293]()

---

## Compiler and Instrumentation Variables

These environment variables govern the behavior of the compiler wrappers (`afl-cc`) and instrumentation passes applied when building the target binary.

### Compiler Selection and Mode Control

Since AFL++ 3.0, `afl-cc` is a unified compiler wrapper that selects backends dynamically based on environment variables.

| Variable | Values / Description | Default | Notes |
|----------|---------------------|---------|-------|
| `AFL_CC_COMPILER` | `GCC_PLUGIN`, `LLVM`, `LTO` | Auto-detected | Select compiler backend; managed by `compiler_mode_by_environ()` [docs/env_variables.md:24-30]() |
| `AFL_CC` | compiler invocation path | `clang` or `gcc` | Specifies which C compiler to use on system [docs/env_variables.md:47-49]() |
| `AFL_CXX` | C++ compiler path | `clang++` or `g++` | [docs/env_variables.md:47-49]() |
| `AFL_PATH` | directory path | `/usr/local/include/afl` | Used to locate runtime objects like `afl-compiler-rt.o` [src/afl-cc.c:26-28](), [docs/env_variables.md:98-100]() |
| `AFL_DONT_OPTIMIZE` | `0` or `1` | `0` | If `1`, disables automatic `-O3` optimization flag [docs/env_variables.md:61-66]() |
| `AFL_OPT_LEVEL` | `0`, `1`, `2`, `3`, `s`, `z` | `3` | Controls optimization level `-O` passed to compiler [docs/env_variables.md:67-69]() |

### Advanced Coverage and Bug Passes (v5.0+)

The v5.0+ series introduced several new oracles and path-tracking variables.

| Variable | Values / Description | Notes |
|----------|---------------------|-------|
| `AFL_LLVM_PATH` | `1`, `2`, or `3` | Ball-Larus per-function path coverage level [docs/Changelog.md:104-110]() |
| `AFL_LLVM_BUG_SCALAR` | `0` or `1` | Max-value-per-arithmetic-site coverage [docs/Changelog.md:120-121]() |
| `AFL_LLVM_BUG_ALLOCSIZE`| `0` or `1` | Tracks malloc/calloc/realloc and feeds headroom/OOB signals [docs/Changelog.md:129-133]() |
| `AFL_LLVM_C11` | `0` or `1` | Records function local variable counts for queue scheduling [docs/Changelog.md:30-33]() |
| `AFL_LLVM_CRASHLIST` | `0` or `1` | Crash on any function marked not to be instrumented but entered [docs/Changelog.md:46-47]() |

Sources: [src/afl-cc.c:165-300](), [docs/env_variables.md:14-100](), [docs/Changelog.md:30-140](), [include/envs.h:70-92]()

---

## CmpLog and RedQueen Variables

CmpLog instruments comparison operations to log operand values, which the RedQueen stage uses to solve complex predicates.

| Variable | Values / Description | Default | Notes |
|----------|---------------------|---------|-------|
| `AFL_LLVM_CMPLOG` | `0` or `1` | `0` | Enable build of CmpLog instrumentation [include/envs.h:88]() |
| `AFL_CMPLOG_ONLY_NEW` | `0` or `1` | `0` | Skip CmpLog analysis on initial seeds [include/envs.h:36]() |
| `AFL_CMPLOG_MAX_LEN` | Integer (bytes) | None | Maximum bytes logged per comparison operand [include/envs.h:40]() |

CmpLog logging data is retained in shared memory mapped via `__afl_map_shm()` [instrumentation/afl-compiler-rt.o.c:44]().

Sources: [src/afl-fuzz-redqueen.c:38-75](), [include/envs.h:36-88](), [instrumentation/afl-compiler-rt.o.c:42-45]()

---

## Runtime Fuzzing Variables

These govern the execution behavior of `afl-fuzz` and its interaction with the target.

### Execution and Forkserver

| Variable | Values / Description | Default | Notes |
|----------|---------------------|---------|-------|
| `AFL_NO_FORKSRV` | `0` or `1` | `0` | Disable forkserver, run target directly [include/envs.h:116]() |
| `AFL_MAP_SIZE` | Power-of-two bytes | `8388608` | Size of coverage bitmap [include/config.h:46](), [include/envs.h:118]() |
| `AFL_FAST_CHILD_SYNC`| `0` or `1` | `1` | Use futex for persistent mode sync (Linux/MacOS) [docs/Changelog.md:58-59, 91-93]() |
| `AFL_KILL_SIGNAL` | Integer | `SIGKILL` | Signal sent to kill target [include/envs.h:79]() |

### Shared Memory Setup

AFL++ uses shared memory IDs passed via environment variables to the target process.

```mermaid
graph LR
    subgraph "Fuzzer_State"
        afl_fuzz["afl_state_t"] -- "sets" --> ENV_SHM["SHM_ENV_VAR (__AFL_SHM_ID)"]
        afl_fuzz -- "sets" --> ENV_FUZZ["SHM_FUZZ_ENV_VAR (__AFL_SHM_FUZZ_ID)"]
    end
    
    subgraph "Target_Runtime"
        ENV_SHM -- "read_by" --> shm_map["__afl_map_shm()"]
        ENV_FUZZ -- "read_by" --> shm_map
        shm_map -- "populates" --> area_ptr["__afl_area_ptr"]
        shm_map -- "populates" --> fuzz_ptr["__afl_fuzz_ptr"]
    end
```

The runtime library `afl-compiler-rt.o.c` reads these IDs to map the coverage bitmap (`__afl_area_ptr`) and fuzzing input buffers (`__afl_fuzz_ptr`) [instrumentation/afl-compiler-rt.o.c:202-218]().

Sources: [instrumentation/afl-compiler-rt.o.c:190-235](), [include/envs.h:100-110](), [include/config.h:40-46]()

---

## Subsystem Reference Tables

### QEMU Mode Variables (`AFL_QEMU_*`)
| Variable | Description | Notes |
|----------|-------------|-------|
| `AFL_QEMU_CUSTOM_BIN` | Path to custom QEMU binary | [include/envs.h:125]() |
| `AFL_QEMU_PERSISTENT_ADDR` | Start address for persistent mode | [include/envs.h:129]() |
| `AFL_QEMU_BLOCK_COV` | Enable block coverage | [include/envs.h:128]() |
| `AFL_QEMU_BACKEND` | Selection between legacy and `qemu_bridge` | [docs/Changelog.md:76-79]() |

### Frida Mode Variables (`AFL_FRIDA_*`)
| Variable | Description | Notes |
|----------|-------------|-------|
| `AFL_FRIDA_PERSISTENT_ADDR` | Start address for Frida persistence | [include/envs.h:63]() |
| `AFL_FRIDA_JS_SCRIPT` | Custom Frida JS instrumentation script | [include/envs.h:61]() |
| `AFL_FRIDA_INST_RANGES` | Address ranges to instrument | [include/envs.h:59]() |

---

## Environment Variable Management

AFL++ maintains lists of recognized environment variables for validation.

| Variable List | Purpose | Location |
|----------------|---------|----------|
| `afl_environment_variables` | List of supported AFL_* variables | [include/envs.h:31-135]() |
| `afl_environment_deprecated` | List of deprecated variables | [include/envs.h:18-29]() |

Tools will warn on unknown `AFL_` variables unless `AFL_IGNORE_UNKNOWN_ENVS` is set [docs/env_variables.md:8-10]().

Sources: [include/envs.h:18-135](), [docs/env_variables.md:1-12]()

---

# Page: Command-Line Options Reference

# Command-Line Options Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dictionaries/README.md](dictionaries/README.md)
- [dictionaries/regexp.dict](dictionaries/regexp.dict)
- [include/afl-fuzz.h](include/afl-fuzz.h)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [testcases/README.md](testcases/README.md)
- [utils/libdislocator/README.md](utils/libdislocator/README.md)
- [utils/libtokencap/README.md](utils/libtokencap/README.md)

</details>



This document provides a technical reference for command-line options across the AFL++ toolchain. It covers the primary fuzzer (`afl-fuzz`), the compiler wrapper (`afl-cc`), and auxiliary utilities for corpus management, analysis, and system configuration.

---

## afl-fuzz Command-Line Options

The `afl-fuzz` binary is the central execution engine. It manages the forkserver, performs mutations, and tracks coverage via shared memory. The state is primarily managed through the `afl_state_t` structure [include/afl-fuzz.h:358-1002]().

### Required Parameters

| Option | Argument | Description |
|--------|----------|-------------|
| `-i` | `dir` | Input directory containing seed test cases. AFL++ descends into subdirectories and skips files that are too large or causing crashes. Use `-i -` to resume from a previous session. |
| `-o` | `dir` | Output directory for fuzzer findings, including the `queue/`, `crashes/`, and `hangs/` subdirectories. |

### Execution and Scheduling Control

AFL++ implements various power schedules to prioritize seeds in the queue based on execution time, bitmap size, and edge frequency. The schedule is stored in `afl->schedule` [src/afl-fuzz-state.c:58]().

| Option | Argument | Default | Description |
|--------|----------|---------|-------------|
| `-p` | `schedule` | `explore` | Power schedule algorithm. Options: `explore`, `mmopt`, `exploit`, `fast`, `coe`, `lin`, `quad`, `rare`, `seek`. [src/afl-fuzz-state.c:33-35]() |
| `-t` | `msec` | 1000 ms | Execution timeout. Stored in `afl->fsrv.exec_tmout` [src/afl-fuzz-state.c:111](). |
| `-m` | `megs` | `none` | Memory limit for the child process. Stored in `afl->fsrv.mem_limit` [src/afl-fuzz-state.c:112](). |
| `-b` | `cpu_id` | -1 | Bind the fuzzer instance to a specific CPU core using `bind_cpu()` [src/afl-fuzz-init.c:39-110](). |
| `-L` | `minutes` | Havoc | Enable MOpt-inspired adaptive mutation scheduler. Stored in `afl->limit_time_sig` [include/afl-fuzz.h:831](). |

### Binary-Only Instrumentation Modes

AFL++ supports multiple backends for targets where source code is unavailable. These flags modify the `afl_forkserver_t` configuration within the `afl_state_t` [include/afl-fuzz.h:51]().

**Title: Binary Mode Dispatch Logic (Code Entities)**
```mermaid
graph LR
    "TargetBinary"["Target Binary"] --> "ModeSelect"{"afl_state_t Flags"}
    
    "ModeSelect" -->|"-Q"| "QEMU"["afl->fsrv.qemu_mode<br/>AFL_QEMU_MODE"]
    "ModeSelect" -->|"-O"| "FRIDA"["afl->fsrv.frida_mode<br/>AFL_FRIDA_MODE"]
    "ModeSelect" -->|"-U"| "UNICORN"["afl->fsrv.unicorn_mode<br/>uc_afl_fuzz"]
    "ModeSelect" -->|"-X"| "NYX"["afl->fsrv.nyx_mode<br/>libnyx"]
    
    "QEMU" --> "FsrvRun"["afl_fsrv_run_target()"]
    "FRIDA" --> "FsrvRun"
    "UNICORN" --> "FsrvRun"
    "NYX" --> "FsrvRun"
```

| Option | Mode | Description |
|--------|------|-------------|
| `-Q` | QEMU | Dynamic binary translation. Sets `afl->fsrv.qemu_mode = 1`. |
| `-O` | FRIDA | Binary-only fuzzing via FRIDA Stalker. Sets `afl->fsrv.frida_mode = 1`. |
| `-U` | Unicorn | Emulation-based fuzzing for blobs. Sets `afl->fsrv.unicorn_mode = 1`. |
| `-X` | Nyx | Hypervisor-based (KVM) fuzzing. Sets `afl->fsrv.nyx_mode = 1`. [src/afl-fuzz-init.c:131]() |

**Sources:** [src/afl-fuzz-state.c:106-118](), [src/afl-fuzz-init.c:131-165](), [include/afl-fuzz.h:51]()

### Mutation and Dictionary Options

| Option | Argument | Description |
|--------|----------|-------------|
| `-x` | `path` | Path to a dictionary file or directory. Parsed into `afl->extras` [include/afl-fuzz.h:814](). |
| `-c` | `program` | Enable CmpLog. Path to a binary instrumented with CmpLog (RedQueen). Stored in `afl->cmplog_binary` [include/afl-fuzz.h:807](). |

**Sources:** [include/afl-fuzz.h:807-814](), [src/afl-fuzz-one.c:32-33]()

### Parallel Fuzzing Synchronization

AFL++ supports multi-core fuzzing by synchronizing coverage across instances using the `sync_fuzzers()` mechanism.

**Title: Parallel Fuzzing Synchronization (Code Entities)**
```mermaid
graph TB
    subgraph "CampaignInstances"["Fuzzing Campaign Instances"]
        "Main"["-M MainInstance<br/>afl->sync_id"]
        "Sec1"["-S SecInstance1<br/>afl->sync_id"]
        "Sec2"["-S SecInstance2<br/>afl->sync_id"]
    end
    
    "SyncDir"["Shared Output Directory<br/>afl->out_dir"]
    
    "Main" --> "SyncDir"
    "Sec1" --> "SyncDir"
    "Sec2" --> "SyncDir"
    
    "SyncDir" -- "sync_fuzzers()" --> "Main"
    "SyncDir" -- "sync_fuzzers()" --> "Sec1"
    "SyncDir" -- "sync_fuzzers()" --> "Sec2"
    
    "AffinityLock"["afl->sync_dir/.affinity_lock"]
    "Main" -. "bind_to_free_cpu()" .-> "AffinityLock"
```

| Option | Argument | Description |
|--------|----------|---------|
| `-M` | `id` | Main instance. Performs deterministic mutations. Sets `afl->sync_id` [src/afl-fuzz-init.c:172](). |
| `-S` | `id` | Secondary instance. Skips deterministic stages. |

**Sources:** [src/afl-fuzz-init.c:172-199](), [include/afl-fuzz.h:798]()

---

## Utility Programs

- **afl-system-config**: Script to tune kernel parameters (core_pattern, ASLR, CPU scaling).
- **afl-cmin**: Corpus minimization tool using a greedy tuple-coverage algorithm.
- **afl-tmin**: Test case minimizer using block normalization and deletion.
- **afl-showmap**: Traces coverage of a single input, outputting the results to a map file.
- **libtokencap**: A library for `strcmp()` / `memcmp()` token capture for binary-only targets [utils/libtokencap/README.md:3-6]().
- **libdislocator**: An abusive allocator to catch heap-related bugs by placing buffers adjacent to `PROT_NONE` pages [utils/libdislocator/README.md:5-11]().

---

## Dictionaries and Testcases

### Dictionaries (`dictionaries/`)
Dictionaries contain sets of tokens that the fuzzer can use during the dictionary mutation stage.
- **regexp.dict**: Contains tokens for regular expression engines, including meta-characters like `(?<!)` [dictionaries/regexp.dict:12](), quantifier ranges like `{12,}` [dictionaries/regexp.dict:40](), and hex escapes like `\xNN` [dictionaries/regexp.dict:206-209]().

### Testcases (`testcases/`)
Pre-collected seed corpora for various file formats to provide high initial coverage. These serve as the starting point for the `-i` flag.

---

## Coverage Tracking and Statistics

AFL++ uses a shared memory bitmap (`trace_bits`) for coverage tracking. The fuzzer monitors new bits using `has_new_bits()` [src/afl-fuzz-bitmap.c:234-267]().

| Symbol / Variable | Purpose |
|-------------------|---------|
| `count_class_lookup8` | Map of 8-bit hit counts to buckets (1, 2, 4, 8, 16, 32, 64, 128) [src/afl-fuzz-bitmap.c:50-61](). |
| `virgin_bits` | Global bitmap tracking unexplored edges [src/afl-fuzz-state.c:85](). |
| `fuzzer_stats` | File written by `write_stats_file()` containing performance metrics [src/afl-fuzz-stats.c:193](). |
| `afl->fsrv.total_execs` | Total number of target executions [src/afl-fuzz-stats.c:266](). |

**Sources:** [src/afl-fuzz-bitmap.c:50-61](), [src/afl-fuzz-state.c:85-94](), [src/afl-fuzz-stats.c:193-267]()

---

# Page: Usage Examples and Best Practices

# Usage Examples and Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/env_variables.md](docs/env_variables.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/types.h](include/types.h)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)
- [test/test-int_cases.c](test/test-int_cases.c)
- [test/test-uint_cases.c](test/test-uint_cases.c)
- [utils/crash_triage/triage_crashes.sh](utils/crash_triage/triage_crashes.sh)

</details>



This document provides practical examples and recommended workflows for fuzzing with AFL++. It covers common fuzzing scenarios, compilation strategies, configuration options, and optimization techniques based on real-world usage patterns.

For general fuzzing theory and implementation details, see **Main Fuzzing Loop and Mutation Strategies (3.1)**. For binary-only fuzzing, see **Binary-only Fuzzing Modes (4)**. For environment variable reference, see **Environment Variables Reference (9.1)**.

---

## Basic Fuzzing Workflow

### Typical Source-Based Fuzzing Process

The following diagram maps the high-level fuzzing workflow to the specific AFL++ tools and configurations used at each stage.

```mermaid
graph TB
    Start["Start Fuzzing Campaign"]
    Compile["Compile target with afl-cc<br/>(afl-clang-fast / afl-clang-lto)"]
    Seeds["Prepare seed corpus<br/>mkdir in/ && cp sample.txt in/"]
    Output["Create output directory<br/>mkdir out/"]
    
    Run["Run afl-fuzz engine<br/>afl-fuzz -i in -o out -- ./target @@"]
    
    Monitor["Monitor status screen<br/>Check exec/s, map_density, crashes"]
    
    Decision{New Crashes?}
    
    Analyze["Analyze crashes via afl-analyze<br/>or manual replay"]
    
    Continue["Continue fuzzing<br/>or adjust power schedules"]
    
    Minimize["Minimize corpus via afl-cmin<br/>(Greedy tuple-coverage)"]
    
    Start --> Compile
    Compile --> Seeds
    Seeds --> Output
    Output --> Run
    Run --> Monitor
    Monitor --> Decision
    Decision -->|Yes| Analyze
    Decision -->|No| Continue
    Analyze --> Continue
    Continue --> Monitor
    Monitor -.Optional.-> Minimize
```

Sources: [docs/fuzzing_in_depth.md:7-14](), [README.md:94-129]()

---

## Compilation Examples

### Standard Instrumentation Modes

AFL++ provides several instrumentation backends via the `afl-cc` wrapper. Selection is typically handled via symlinks or environment variables.

| Mode | Symlink | Environment Variable | Use Case |
|------|---------|----------------------|----------|
| **LTO** | `afl-clang-lto` | `AFL_CC_COMPILER=LTO` | Large projects, best performance, collision-free [docs/fuzzing_in_depth.md:68-69]() |
| **LLVM** | `afl-clang-fast` | `AFL_CC_COMPILER=LLVM` | General purpose, uses PCGUARD by default [docs/fuzzing_in_depth.md:75-76]() |
| **GCC Plugin** | `afl-gcc-fast` | `AFL_CC_COMPILER=GCC_PLUGIN` | GCC-only codebases, legacy support [docs/fuzzing_in_depth.md:82-83]() |

**Example 1: Selecting the Best Compiler**
AFL++ follows a hierarchy for instrumentation. LTO is preferred if LLVM 11+ is available, followed by LLVM mode (LLVM 3.8+), and finally GCC Plugin mode. [docs/fuzzing_in_depth.md:66-90]()

```bash
# Compile with LTO (Best performance and auto-dictionary)
export CC=afl-clang-lto
export CXX=afl-clang-lto++
./configure --disable-shared
make clean all
```

**Example 2: Selective Instrumentation**
To focus on specific logic, use allowlists or denylists. This is supported in LTO, LLVM, and GCC_PLUGIN modes. [docs/fuzzing_in_depth.md:146-156]()

```bash
# Create allowlist.txt with filenames/functions
echo "fun:parse_header" > allowlist.txt
export AFL_LLVM_ALLOWLIST=allowlist.txt
afl-clang-fast -o target target.c
```

Sources: [docs/fuzzing_in_depth.md:66-117](), [src/afl-cc.c:76-102](), [docs/env_variables.md:14-30]()

---

### Instrumentation with Sanitizers (ASAN/MSAN/UBSAN)

AFL++ integrates with LLVM/GCC sanitizers. These are enabled during compilation and often require specific fuzzer flags.

```mermaid
graph LR
    Target["Target Source Code"]
    
    ASAN["AddressSanitizer<br/>(AFL_USE_ASAN=1)"]
    UBSAN["UndefinedBehaviorSanitizer<br/>(AFL_USE_UBSAN=1)"]
    MSAN["MemorySanitizer<br/>(AFL_USE_MSAN=1)"]
    
    CC["afl-cc Wrapper"]
    
    Binary["Instrumented Binary<br/>with Runtime Hooks"]
    
    Target --> ASAN
    Target --> UBSAN
    Target --> MSAN
    
    ASAN --> CC
    UBSAN --> CC
    MSAN --> CC
    
    CC --> Binary
```

**Example: AddressSanitizer**
ASAN is highly effective but increases memory usage. When fuzzing an ASAN binary, memory limits should typically be disabled (`-m none`). [docs/fuzzing_in_depth.md:27-31](), [include/config.h:187-187]()

```bash
# Enable ASAN
export AFL_USE_ASAN=1
afl-clang-fast -o target_asan target.c

# Run fuzzing (disable memory limit)
afl-fuzz -m none -i seeds -o out -- ./target_asan @@
```

**New Feature: Bug-Pass Oracles**
Starting with AFL++ 5.00c, new runtime oracles (SCALAR, BUDGET, SIZEFILL, ALLOCSIZE, SLACK) are available to catch bugs ASan misses. [docs/Changelog.md:113-136]()

```bash
# Enable Scalar bound checks and Allocation size tracking
export AFL_LLVM_BUG_SCALAR=1
export AFL_LLVM_BUG_ALLOCSIZE=1
afl-clang-fast -o target_bugpass target.c
```

Sources: [docs/env_variables.md:104-121](), [docs/Changelog.md:113-136](), [include/config.h:187-187]()

---

## Running afl-fuzz: Command-Line Patterns

### Input Delivery Methods

AFL++ supports multiple ways to feed data to the target:

1.  **Standard Input (stdin)**: The default mode if `@@` is not present. [README.md:108-112]()
    ```bash
    afl-fuzz -i seeds_dir -o output_dir -- ./target
    ```
2.  **File-based**: Use the `@@` placeholder. AFL++ replaces this with a temporary file path. [README.md:117-119]()
    ```bash
    afl-fuzz -i in -o out -- ./target @@
    ```
3.  **Shared Memory (shmem_fuzz)**: For maximum performance in persistent mode. This avoids filesystem I/O. [instrumentation/afl-compiler-rt.o.c:219-219]()

Sources: [README.md:94-129](), [instrumentation/afl-compiler-rt.o.c:216-220]()

---

## Parallel Fuzzing Setup

### Distributed Fuzzing Architecture
AFL++ synchronizes coverage across multiple instances using the output directory as a shared state.

```mermaid
graph TB
    Main["Main Instance (Deterministic)<br/>afl-fuzz -M main_node"]
    
    S1["Secondary #1 (Havoc)<br/>afl-fuzz -S secondary_01"]
    S2["Secondary #2 (Havoc)<br/>afl-fuzz -S secondary_02"]
    
    SyncDir["Sync Directory Structure<br/>(out_dir/)"]
    
    QueueM["out_dir/main_node/queue/"]
    QueueS1["out_dir/secondary_01/queue/"]
    
    Main --> SyncDir
    S1 --> SyncDir
    S2 --> SyncDir
    
    SyncDir --> QueueM
    SyncDir --> QueueS1
```

**Workflow for Parallel Fuzzing:**
1.  **Main Instance (`-M`)**: Historically performed deterministic stages. [README.md:92-92]()
2.  **Secondary Instances (`-S`)**: Focus on havoc and splicing. [README.md:92-92]()

```bash
# Terminal 1: Main
afl-fuzz -M main -i seeds -o out_dir -- ./target @@

# Terminal 2: Secondary
afl-fuzz -S sec01 -i seeds -o out_dir -- ./target @@
```

Sources: [README.md:92-92](), [include/envs.h:114-114]()

---

## CmpLog and RedQueen Usage

CmpLog logs comparison operands to solve complex checks (e.g., magic bytes) without needing a dictionary. [docs/fuzzing_in_depth.md:129-135]()

**Best Practice: Dual-Binary Fuzzing**
CmpLog instrumentation adds overhead. It is recommended to use a fast instrumented binary for the main fuzzer and a CmpLog-instrumented binary for the solver. [docs/fuzzing_in_depth.md:139-144]()

```bash
# 1. Build main fuzzing target
afl-clang-fast -o target target.c

# 2. Build CmpLog solver target
export AFL_LLVM_CMPLOG=1
afl-clang-fast -o target.cmplog target.c

# 3. Run fuzzing with -c solver
afl-fuzz -i in -o out -c ./target.cmplog -- ./target @@
```

Sources: [docs/fuzzing_in_depth.md:129-144](), [src/afl-fuzz-redqueen.c:38-75]()

---

## Performance Optimization

### System Tuning
Fuzzing performance is heavily impacted by OS overhead. Use `afl-system-config` to apply kernel-level optimizations. [docs/INSTALL.md:115-115]()

| Parameter | Recommended Value | Reason |
|-----------|-------------------|--------|
| `core_pattern` | `core` | Prevents slow external crash handlers [docs/fuzzing_in_depth.md:121-122]() |
| `scaling_governor` | `performance` | Prevents CPU frequency throttling [docs/INSTALL.md:84-84]() |
| `AFL_TMPDIR` | RAM-disk (tmpfs) | Reduces SSD wear and increases speed [docs/fuzzing_in_depth.md:45-51]() |

### Persistent Mode
Persistent mode keeps the process alive across multiple iterations using the `__AFL_LOOP` macro, drastically reducing `fork()` overhead. [docs/Changelog.md:48-50]()

```c
// Usage pattern in target code
while (__AFL_LOOP(10000)) {
  /* Read input and call target function */
  target_function(buf, len);
}
```

Sources: [docs/fuzzing_in_depth.md:45-51](), [docs/INSTALL.md:112-116](), [docs/Changelog.md:91-93]()

---

## Corpus Management and Triage

### Minimization and Analysis
AFL++ includes utilities to maintain a high-quality corpus and analyze findings.

*   **`afl-cmin`**: Corpus minimization. It finds the smallest subset of files that trigger the same total edge coverage. [docs/Changelog.md:12-13]()
*   **`afl-tmin`**: Test case minimization. It shrinks an individual file while preserving the execution path. [docs/INSTALL.md:58-62]()
*   **`afl-analyze`**: Inspects input structure by performing byte-level adjustments. [include/envs.h:33-33]()

### Crash Triage
For automated crash analysis, found crashes and hangs are stored in the output directory. [README.md:123-125]()

```bash
# Replay crashes
cat output_dir/crashes/id:000000,* | ./target
```

Sources: [README.md:123-132](), [docs/Changelog.md:12-13](), [include/envs.h:33-33]()

---

## Third-Party Tools and Tutorials

AFL++ is compatible with a wide range of external tools:

*   **Tutorials**: A curated list of hands-on exercises is maintained in `docs/tutorials.md`. [README.md:41-42]()
*   **Coverage Analysis**: Partner tools like `cov-analysis` and `fuzz-reachability` are recommended for deep analysis. [README.md:133-138]()
*   **Binary-only Targets**: Detailed guides for QEMU, FRIDA, and Nyx are available. [README.md:87-93]()

Sources: [README.md:41-42](), [README.md:133-138](), [docs/tutorials.md:1-25]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [TODO.md](TODO.md)
- [config.h](config.h)
- [docs/Changelog.md](docs/Changelog.md)
- [docs/FAQ.md](docs/FAQ.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [docs/afl-fuzz_approach.md](docs/afl-fuzz_approach.md)
- [docs/best_practices.md](docs/best_practices.md)
- [docs/env_variables.md](docs/env_variables.md)
- [docs/features.md](docs/features.md)
- [docs/fuzzing_binary-only_targets.md](docs/fuzzing_binary-only_targets.md)
- [docs/fuzzing_in_depth.md](docs/fuzzing_in_depth.md)
- [docs/important_changes.md](docs/important_changes.md)
- [docs/third_party_tools.md](docs/third_party_tools.md)
- [docs/tutorials.md](docs/tutorials.md)
- [frida_mode/DEBUGGING.md](frida_mode/DEBUGGING.md)
- [frida_mode/MapDensity.md](frida_mode/MapDensity.md)
- [frida_mode/Scripting.md](frida_mode/Scripting.md)
- [include/afl-fuzz.h](include/afl-fuzz.h)
- [include/common.h](include/common.h)
- [include/config.h](include/config.h)
- [include/envs.h](include/envs.h)
- [include/forkserver.h](include/forkserver.h)
- [include/types.h](include/types.h)
- [instrumentation/README.instrument_list.md](instrumentation/README.instrument_list.md)
- [instrumentation/README.llvm.md](instrumentation/README.llvm.md)
- [instrumentation/SanitizerCoverageLTO.so.cc](instrumentation/SanitizerCoverageLTO.so.cc)
- [instrumentation/SanitizerCoveragePCGUARD.so.cc](instrumentation/SanitizerCoveragePCGUARD.so.cc)
- [instrumentation/afl-compiler-rt.o.c](instrumentation/afl-compiler-rt.o.c)
- [instrumentation/afl-llvm-common.cc](instrumentation/afl-llvm-common.cc)
- [instrumentation/afl-llvm-common.h](instrumentation/afl-llvm-common.h)
- [instrumentation/afl-llvm-dict2file.so.cc](instrumentation/afl-llvm-dict2file.so.cc)
- [instrumentation/cmplog-instructions-pass.cc](instrumentation/cmplog-instructions-pass.cc)
- [instrumentation/cmplog-routines-pass.cc](instrumentation/cmplog-routines-pass.cc)
- [instrumentation/cmplog-switches-pass.cc](instrumentation/cmplog-switches-pass.cc)
- [instrumentation/compare-transform-pass.so.cc](instrumentation/compare-transform-pass.so.cc)
- [instrumentation/split-compares-pass.so.cc](instrumentation/split-compares-pass.so.cc)
- [instrumentation/split-switches-pass.so.cc](instrumentation/split-switches-pass.so.cc)
- [src/afl-analyze.c](src/afl-analyze.c)
- [src/afl-cc.c](src/afl-cc.c)
- [src/afl-common.c](src/afl-common.c)
- [src/afl-forkserver.c](src/afl-forkserver.c)
- [src/afl-fuzz-bitmap.c](src/afl-fuzz-bitmap.c)
- [src/afl-fuzz-init.c](src/afl-fuzz-init.c)
- [src/afl-fuzz-mopt-adaptive.c](src/afl-fuzz-mopt-adaptive.c)
- [src/afl-fuzz-one.c](src/afl-fuzz-one.c)
- [src/afl-fuzz-queue.c](src/afl-fuzz-queue.c)
- [src/afl-fuzz-redqueen.c](src/afl-fuzz-redqueen.c)
- [src/afl-fuzz-run.c](src/afl-fuzz-run.c)
- [src/afl-fuzz-state.c](src/afl-fuzz-state.c)
- [src/afl-fuzz-stats.c](src/afl-fuzz-stats.c)
- [src/afl-fuzz.c](src/afl-fuzz.c)
- [src/afl-showmap.c](src/afl-showmap.c)
- [src/afl-tmin.c](src/afl-tmin.c)
- [types.h](types.h)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the AFL++ project. It provides a bridge between high-level fuzzing concepts and their technical implementation within the source code.

## Core Fuzzing Concepts

### Shared Memory Bitmap (`trace_bits`)
The primary data structure used to track edge coverage during execution. Each byte in the map represents a specific edge (transition between basic blocks) in the target program.
*   **Implementation**: A region of shared memory mapped between the fuzzer and the target.
*   **Data Flow**: The fuzzer initializes the map; the instrumented target writes hit counts to it during execution; the fuzzer analyzes it after the target exits.
*   **Key Entities**: 
    *   `__afl_area_ptr`: Pointer to the bitmap in the target runtime [instrumentation/afl-compiler-rt.o.c:205-205]().
    *   `trace_bits`: Pointer to the bitmap in the fuzzer's forkserver structure [include/forkserver.h:111-111]().
    *   `MAP_SIZE`: Default size of the bitmap, typically 64KB [include/config.h:351-351]().

### Forkserver
A performance optimization mechanism that avoids the overhead of `execve()` for every fuzzing iteration. A "server" process is started once; it then forks children to execute the actual target code.
*   **Protocol**: Communication occurs over two pipes (control and status).
*   **Key Functions**:
    *   `afl_fsrv_start()`: Initializes the pipes and launches the target [src/afl-forkserver.c:835-835]().
    *   `__afl_start_forkserver()`: The target-side logic that enters the wait-and-fork loop [instrumentation/afl-compiler-rt.o.c:1118-1118]().

### CmpLog / RedQueen
An advanced feature that logs the operands of comparison instructions (e.g., `strcmp`, `memcmp`, `cmp` instructions) to solve hard constraints without exhaustive guessing.
*   **Implementation**: Instrumentation passes (LLVM/GCC) inject hooks into comparison sites.
*   **Key Entities**:
    *   `__afl_cmp_map`: Shared memory structure for logging comparisons [include/cmplog.h:108-108]().
    *   `cmplog-instructions-pass.so.cc`: LLVM pass for instrumenting assembly-level comparisons [instrumentation/cmplog-instructions-pass.cc:1-1]().

---

## Codebase Entities & Mapping

The following diagram illustrates how natural language fuzzing concepts map to specific code entities within the AFL++ repository.

### Mapping: Concepts to Code Entities

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"["Natural Language Space"]
        A["Coverage Tracking"]
        B["Input Mutation"]
        C["Execution Control"]
        D["Constraint Solving"]
        E["Fuzzer State"]
    end

    subgraph "CodeEntitySpace"["Code Entity Space"]
        A --> A1["trace_bits"]
        A --> A2["__afl_area_ptr"]
        
        B --> B1["fuzz_one_original()"]
        B --> B2["afl-mutations.h"]
        
        C --> C1["afl_forkserver_t"]
        C --> C2["__afl_start_forkserver"]
        
        D --> D1["__afl_cmp_map"]
        D --> D2["cmplog-instructions-pass.cc"]

        E --> E1["afl_state_t"]
        E --> E2["aflcc_state_t"]
    end

    style A1 font-family:monospace
    style A2 font-family:monospace
    style B1 font-family:monospace
    style B2 font-family:monospace
    style C1 font-family:monospace
    style C2 font-family:monospace
    style D1 font-family:monospace
    style D2 font-family:monospace
    style E1 font-family:monospace
    style E2 font-family:monospace
```
**Sources:** [include/forkserver.h:111-111](), [instrumentation/afl-compiler-rt.o.c:205-205](), [src/afl-fuzz-one.c:289-289](), [src/afl-forkserver.c:835-835](), [include/cmplog.h:108-108](), [instrumentation/cmplog-instructions-pass.cc:1-1](), [include/afl-fuzz.h:803-803](), [src/afl-cc.c:162-194]().

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **LTO** | Link-Time Optimization | A mode where instrumentation happens at the link stage, allowing for global collision-free edge IDs. | [instrumentation/SanitizerCoverageLTO.so.cc:1-1]() |
| **PCGUARD** | PC-Guard | The default LLVM-based instrumentation using `__sanitizer_cov_trace_pc_guard`. | [instrumentation/SanitizerCoveragePCGUARD.so.cc:1-1]() |
| **I2S** | Input-to-State | The technique used by CmpLog/RedQueen to find where comparison operands exist in the input. | [src/afl-fuzz-redqueen.c:1-1]() |
| **SHM** | Shared Memory | IPC mechanism used for the coverage bitmap and CmpLog data. | [include/sharedmem.h:45-45]() |
| **ASAN** | Address Sanitizer | A memory error detector; AFL++ includes specific support for ASAN-instrumented targets. | [src/afl-fuzz.c:35-36]() |
| **Nyx** | Nyx Hypervisor | Hypervisor-based fuzzing using KVM/QEMU snapshots. | [src/afl-forkserver.c:88-182]() |
| **C11** | C11 Mode | A mode where `afl-cc` records each function's local variable count, used as a scheduling signal. | [docs/Changelog.md:30-33]() |
| **QEMU Bridge** | QEMU Bridge | New mode using current QEMU versions for binary-only fuzzing, supporting plugins. | [docs/Changelog.md:76-79]() |
| **SAND** | SAND | A bug-pass related issue recently fixed in afl-fuzz. | [docs/Changelog.md:11-11]() |

**Sources:** [instrumentation/SanitizerCoverageLTO.so.cc:1-1](), [instrumentation/SanitizerCoveragePCGUARD.so.cc:1-1](), [src/afl-fuzz-redqueen.c:1-1](), [include/sharedmem.h:45-45](), [src/afl-fuzz.c:35-36](), [src/afl-forkserver.c:88-182](), [docs/Changelog.md:30-33](), [docs/Changelog.md:76-79](), [docs/Changelog.md:11-11]().

---

## System Architecture and Data Flow

The diagram below shows the data flow during a single fuzzing iteration, highlighting the interaction between the core fuzzer and the instrumented target.

### Execution Data Flow

```mermaid
sequenceDiagram
    participant F as "afl-fuzz (Core)"
    participant FS as "Forkserver (Target Parent)"
    participant T as "Target (Child)"
    participant SHM as "Shared Memory (trace_bits)"

    F->>F: "fuzz_one_original()" selects mutation [src/afl-fuzz-one.c:289]
    F->>F: "write_to_testcase()" prepares input [src/afl-fuzz-run.c:143]
    F->>FS: "afl_fsrv_run_target()" sends start signal [src/afl-forkserver.c:1186]
    FS->>T: fork() child process
    T->>T: Execute instrumented code
    T->>SHM: Update "__afl_area_ptr" on edge hit [instrumentation/afl-compiler-rt.o.c:205]
    T->>T: _exit()
    FS->>F: Send status signal (exit code / signal)
    F->>SHM: Read "trace_bits" for new coverage [src/afl-fuzz-run.c:48]
    F->>F: "has_new_bits()" checks for unique paths
```
**Sources:** [src/afl-fuzz-one.c:289-289](), [src/afl-fuzz-run.c:143-143](), [src/afl-forkserver.c:1186-1186](), [instrumentation/afl-compiler-rt.o.c:205-205]().

---

## Domain Concepts

### Persistent Mode
A high-performance mode where the target process runs a loop around the fuzzed function, avoiding the overhead of `fork()` for every input. In version 5.00c+, this uses `futex` on Linux/MacOS for reduced syscall overhead [docs/Changelog.md:91-93]().
*   **Code Symbol**: `__AFL_LOOP()` macro [instrumentation/afl-compiler-rt.o.c:1345-1345]().

### Deferred Initialization
A technique where the forkserver is started manually later in the target's execution (after expensive one-time setup).
*   **Code Symbol**: `__AFL_INIT()` macro [instrumentation/afl-compiler-rt.o.c:1118-1118]().

### Custom Mutators
User-defined plugins (C/C++ or Python) that provide target-specific mutation logic.
*   **Interface**: `afl_custom_fuzz`, `afl_custom_post_process` [src/afl-fuzz-run.c:156-160]().

### Dictionary (Tokens)
A set of user-provided strings (tokens) that the fuzzer uses to bypass syntax checks.
*   **Target Side**: `__afl_dictionary` in the runtime library [instrumentation/afl-compiler-rt.o.c:206-206]().

### IJON
A state-aware fuzzing extension for manual annotation of state transitions.
*   **Implementation**: `ijon_max`, `ijon_min` macros.
*   **Code Pointer**: `afl-ijon-min.h` [include/afl-ijon-min.h:1-1]().
*   **Globals**: `__afl_ijon_bits` [instrumentation/afl-compiler-rt.o.c:239-241]().

### FrameShift
A mutation technique that searches for relations between input fields.
*   **Code Pointer**: `fs_relation_t` and `fs_meta_t` structures [include/afl-fuzz.h:193-231]().

### MOpt
A mutation scheduler based on Particle Swarm Optimization. AFL++ version 5.01c introduced a new adaptive MOpt [docs/Changelog.md:61-63]().
*   **Code Pointer**: `MOPT_OP_MAX` and `MOPT_LUT_SIZE` [src/afl-fuzz-one.c:36-39]().

### Bug-Pass
A suite of runtime oracles (SCALAR, BUDGET, SIZEFILL, ALLOCSIZE, SLACK) introduced in version 5.00c to detect bugs missed by standard sanitizers [docs/Changelog.md:113-119]().

**Sources:** [docs/Changelog.md:91-93](), [docs/Changelog.md:61-63](), [instrumentation/afl-compiler-rt.o.c:1345-1345](), [instrumentation/afl-compiler-rt.o.c:1118-1118](), [src/afl-fuzz-run.c:156-160](), [instrumentation/afl-compiler-rt.o.c:206-206](), [include/afl-ijon-min.h:1-1](), [instrumentation/afl-compiler-rt.o.c:239-241](), [include/afl-fuzz.h:193-231](), [src/afl-fuzz-one.c:36-39](), [docs/Changelog.md:113-119]().

---

## Jargon

*   **Havoc**: A mutation stage that applies random, high-intensity changes to the input [src/afl-fuzz-one.c:1-26]().
*   **Splice**: A mutation stage that joins parts of two different successful inputs [src/afl-fuzz-one.c:1-26]().
*   **Favored**: A queue entry that provides unique edge coverage and is prioritized [src/afl-fuzz-queue.c:1-1]().
*   **Virgin Bits**: A bitmap representing all edges that have *not* yet been discovered [src/afl-fuzz-bitmap.c:1-1]().
*   **Dry Run**: The initial phase where the fuzzer executes all seed inputs [src/afl-fuzz-init.c:1-27]().
*   **Fast Resume**: Resumes fuzzing quickly by ignoring saved hashes. Enabled via `AFL_FORCE_FASTRESUME` [src/afl-fuzz.c:55-65]().
*   **Power Schedules**: Algorithms (e.g., EXPLORE, FAST, COE, LIN, QUAD, MMOPT) used to determine energy spent on a queue entry [src/afl-fuzz-queue.c:1-1]().
*   **Cmin**: Corpus minimization, often using `afl-cmin` to reduce the number of test cases while keeping coverage [src/afl-showmap.c:102-102]().
*   **Health Tool**: A tool to check campaign health, introduced in version 5.02c (`afl-health`) [docs/Changelog.md:22-24]().
*   **Colorized**: A flag indicating that RedQueen should not be run again on a specific queue entry [include/afl-fuzz.h:273-273]().

**Sources:** [src/afl-fuzz-one.c:1-26](), [src/afl-fuzz-queue.c:1-1](), [src/afl-fuzz-bitmap.c:1-1](), [src/afl-fuzz-init.c:1-27](), [src/afl-fuzz.c:55-65](), [src/afl-showmap.c:102-102](), [docs/Changelog.md:22-24](), [include/afl-fuzz.h:273-273]().