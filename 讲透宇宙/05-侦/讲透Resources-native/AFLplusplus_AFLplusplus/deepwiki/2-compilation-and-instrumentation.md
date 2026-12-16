<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 2 Compilation and Instrumentation · fetched 2026-11-16 -->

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

