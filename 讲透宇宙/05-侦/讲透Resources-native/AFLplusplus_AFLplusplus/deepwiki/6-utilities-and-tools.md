<!-- source: DeepWiki mcp.deepwiki.com · repo AFLplusplus/AFLplusplus · page 6 Utilities and Tools · fetched 2026-11-16 -->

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

