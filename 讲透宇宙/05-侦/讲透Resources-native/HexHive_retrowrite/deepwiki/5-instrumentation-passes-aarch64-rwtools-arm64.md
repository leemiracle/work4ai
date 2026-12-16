<!-- source: DeepWiki mcp.deepwiki.com · repo HexHive/retrowrite · page 5 Instrumentation Passes: AArch64 (rwtools_arm64) · fetched 2026-11-16 -->

# Instrumentation Passes: AArch64 (rwtools_arm64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [librw_arm64/loader.py](librw_arm64/loader.py)
- [requirements.txt](requirements.txt)
- [rwtools_arm64/android_coverage/instrument.py](rwtools_arm64/android_coverage/instrument.py)
- [rwtools_arm64/asan_trampoline/asantool.py](rwtools_arm64/asan_trampoline/asantool.py)
- [rwtools_arm64/asan_trampoline/instrument.py](rwtools_arm64/asan_trampoline/instrument.py)
- [rwtools_arm64/asan_trampoline/snippets.py](rwtools_arm64/asan_trampoline/snippets.py)
- [rwtools_arm64/counter/instrument.py](rwtools_arm64/counter/instrument.py)
- [rwtools_arm64/coverage/instrument.py](rwtools_arm64/coverage/instrument.py)

</details>



This page provides a high-level overview of the instrumentation passes available for the AArch64 architecture within the RetroWrite framework. These tools are located in the `rwtools_arm64/` directory and leverage the `librw_arm64` backend to modify binary behavior for analysis, debugging, and security research.

The instrumentation pipeline typically involves the `Loader` [librw_arm64/loader.py:18-19]() identifying functions and sections, followed by an `Instrument` class that injects `InstrumentedInstruction` objects into the function's instruction cache.

### Core Instrumentation Suites

The AArch64 backend supports several major instrumentation categories:

*   **Binary AddressSanitizer (BASan):** Implements memory safety checks by shadowing memory and validating accesses.
*   **AFL Coverage:** Injects trampolines and payloads to enable feedback-driven fuzzing with American Fuzzy Lop.
*   **Android-Specific Tools:** Specialized coverage and sanitization passes tailored for Android environments.
*   **Utility Passes:** Diagnostic tools for instruction counting and handling complex binary structures like data-in-text.

### System Architecture Overview

The following diagram illustrates the relationship between the instrumentation tools and the core rewriting engine.

**AArch64 Instrumentation Flow**
```mermaid
graph TD
    subgraph "librw_arm64 (Core)"
        L["Loader"]
        C["Container"]
        R["Rewriter"]
    end

    subgraph "rwtools_arm64 (Passes)"
        ASAN["asan_trampoline/instrument.py"]
        AFL["coverage/instrument.py"]
        CNT["counter/instrument.py"]
        FIX["thefix/instrument.py"]
    end

    L -->|"Function/Section List"| C
    C -->|"Instruction Cache"| ASAN
    C -->|"Instruction Cache"| AFL
    C -->|"Instruction Cache"| CNT
    
    ASAN -->|"InstrumentedInstruction"| C
    AFL -->|"InstrumentedInstruction"| C
    CNT -->|"InstrumentedInstruction"| C

    C --> R
    R -->|"Final Assembly"| OUT[".s File"]
```
Sources: [librw_arm64/loader.py:18-26](), [rwtools_arm64/asan_trampoline/asantool.py:13-56](), [rwtools_arm64/coverage/instrument.py:15-54]()

---

### AArch64 Binary AddressSanitizer (BASan)
The BASan implementation for AArch64 provides memory error detection by instrumenting loads and stores. It uses a shadow memory offset defined as `ASAN_SHADOW_OFF = 0x1000000000` [rwtools_arm64/asan_trampoline/instrument.py:19](). 

Key features include:
*   **Register Scarcity Handling:** Uses `stp` and `ldp` to spill and restore registers when not enough free registers are found via `RegisterAnalysis` [rwtools_arm64/asan_trampoline/instrument.py:130-143]().
*   **Flag Preservation:** Explicitly saves and restores the `nzcv` condition flags using `mrs` and `msr` [rwtools_arm64/asan_trampoline/instrument.py:146-148]().
*   **Complex Addressing:** Handles AArch64-specific modes like shifted registers in memory operands [rwtools_arm64/asan_trampoline/instrument.py:158-163]().

For details, see [AArch64 Binary AddressSanitizer (BASan)](#5.1).

### AArch64 AFL Coverage Instrumentation
This pass enables AFL fuzzing by injecting a "maybe_log" trampoline at branch targets. It supports both standard and persistent fuzzing modes.

*   **Trampoline Injection:** Injects code at conditional branches (`b.`, `cb`, `tb`) [rwtools_arm64/coverage/instrument.py:65-71]().
*   **Forkserver:** Injects a `.afl_sec` section containing the main AFL payload and forkserver logic [rwtools_arm64/coverage/instrument.py:78-82]().
*   **Persistent Mode:** Can hijack `_start` to wrap the target function in a fuzzing loop [rwtools_arm64/coverage/instrument.py:37-52]().

For details, see [AArch64 AFL Coverage Instrumentation](#5.2).

### AArch64 Android Coverage and Counter Passes
The `android_coverage` and `android_sancov` passes are specialized for mobile environments, often utilizing different syscall patterns for logging. The `counter` pass is a diagnostic tool that counts the execution of branch and link instructions.

*   **Counter Pass:** Tracks `bl`, `blr`, and `br` instructions [rwtools_arm64/counter/instrument.py:48-59]().
*   **Fini Hijack:** Injects a destructor into `.fini_array` to flush counts to `/tmp/countfile` upon program exit [rwtools_arm64/counter/instrument.py:112-114]().

For details, see [AArch64 Android Coverage (SanCov) and Counter Passes](#5.3).

### AArch64 Utility Passes: thefix and data_in_text
These passes address structural challenges in AArch64 binaries.

*   **thefix:** Converts call-type instructions to jumps with manual link register (`x30`) manipulation to bypass certain linker or instrumentation constraints.
*   **Data-in-Text:** Provides a runtime segfault handler to handle cases where data is embedded in executable sections, causing issues with XOM (Execute-Only Memory).

For details, see [AArch64 Utility Passes: thefix and data_in_text](#5.4).

---

### Code Entity Mapping

The following diagram maps the logical instrumentation concepts to the specific Python classes and methods that implement them.

**Instrumentation Logic Mapping**
```mermaid
classDiagram
    class Instrumenter {
        <<Interface>>
        do_instrument()
    }
    
    class ASan_Instrument {
        +get_mem_instrumentation()
        +instrument_init_array()
    }
    
    class AFL_Instrument {
        +instrument_persistent()
        +get_mem_instrumentation()
    }
    
    class Counter_Instrument {
        +count_x()
    }

    Instrumenter <|-- ASan_Instrument : rwtools_arm64/asan_trampoline/instrument.py
    Instrumenter <|-- AFL_Instrument : rwtools_arm64/coverage/instrument.py
    Instrumenter <|-- Counter_Instrument : rwtools_arm64/counter/instrument.py

    ASan_Instrument ..> snippets_py : Uses templates
    AFL_Instrument ..> main_payload_arm : Injects assembly
```
Sources: [rwtools_arm64/asan_trampoline/instrument.py:27-54](), [rwtools_arm64/coverage/instrument.py:15-54](), [rwtools_arm64/counter/instrument.py:10-44]()

---

