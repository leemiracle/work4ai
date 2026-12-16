<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 3 Core Fuzzing Engine · fetched 2026-11-16 -->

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

