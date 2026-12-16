<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 1 Overview · fetched 2026-11-16 -->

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

