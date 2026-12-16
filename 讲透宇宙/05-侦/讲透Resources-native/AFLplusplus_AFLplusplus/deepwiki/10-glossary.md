<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 10 Glossary · fetched 2026-11-16 -->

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