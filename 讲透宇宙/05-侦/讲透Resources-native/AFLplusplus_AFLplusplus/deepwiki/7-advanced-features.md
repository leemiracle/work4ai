<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 7 Advanced Features · fetched 2026-11-16 -->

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

