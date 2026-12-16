<!-- source: DeepWiki mcp.deepwiki.com · repo arcanite24/gb-recompiled · page 4 Testing & Verification · fetched 2026-11-16 -->

# Testing & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ACCURACY.md](ACCURACY.md)
- [dino.png](dino.png)
- [tools/run_tests.py](tools/run_tests.py)

</details>



This page provides an overview of the testing and verification strategies used to ensure the functional accuracy and performance of the `gb-recompiled` pipeline. Testing is divided into automated regression suites, trace-guided coverage analysis, and runtime differential execution.

The verification process bridges the gap between the static analysis performed by `gbrecomp` and the hardware-accurate behavior expected by the Game Boy architecture.

## Verification Architecture

The testing ecosystem consists of Python-based drivers that orchestrate the recompilation of test ROMs, the building of the resulting C code, and the execution of the final binaries to verify output against known hardware behaviors.

### System Mapping

The following diagram illustrates how testing tools interact with the core codebase components:

**Testing Infrastructure Overview**
```mermaid
graph TD
    subgraph "Testing Tools (Python Space)"
        RUNNER["tools/run_tests.py"]
        GT_COMP["tools/compare_ground_truth.py"]
        BENCH["tools/benchmark_emulators.py"]
    end

    subgraph "Recompilation Pipeline"
        RECOMP["gbrecomp (CLI)"]
        ANALYZER["Analyzer Class"]
        EMITTER["CEmitter Class"]
    end

    subgraph "Execution & Runtime"
        BIN["Generated Binary"]
        LIBGBRT["libgbrt (Runtime)"]
        DIFF["gb_run_differential"]
        INTERP["gb_interpret"]
    end

    RUNNER -->|"Invokes"| RECOMP
    RECOMP --> ANALYZER
    ANALYZER --> EMITTER
    EMITTER -->|"Generates"| BIN
    BIN -->|"Links"| LIBGBRT
    LIBGBRT -->|"Verification Mode"| DIFF
    DIFF -->|"Fallback"| INTERP
    GT_COMP -->|"Validates"| ANALYZER
```
**Sources:** [tools/run_tests.py:1-19](), [tools/compare_ground_truth.py:1-20](), [tools/benchmark_emulators.py:1-15]()

---

## Automated Test Runner

The primary tool for regression testing is `tools/run_tests.py`. This script automates the end-to-end workflow for the **Blargg** and **Mooneye** test suites.

*   **Workflow**: The runner recompiles each ROM, builds it using CMake and Ninja, and executes the binary with the `--limit-frames` flag [tools/run_tests.py:151-194]().
*   **Success Criteria**: 
    *   **Blargg**: Searches for the "Passed" substring in the serial output [tools/run_tests.py:12-12]().
    *   **Mooneye**: Monitors the serial port for a specific Fibonacci sequence (`03 05 08 0D 15 22`) [tools/run_tests.py:39-40]().
*   **Current Status**: As of the latest report, the project maintains approximately **40% overall accuracy** across the Mooneye acceptance suite [ACCURACY.md:7-13]().

For details on configuring and running these tests, see [Automated Test Runner (Blargg & Mooneye)](#4.1).

---

## Ground-Truth & Trace-Guided Recompilation

Static analysis often fails to discover code reachable only through complex bank-switching or jump tables. To achieve high coverage, `gb-recompiled` supports **Trace-Guided Recompilation**.

*   **Trace Capture**: Dynamic execution traces (Bank:Address pairs) are captured using external emulators like PyBoy.
*   **Seeding the Analyzer**: These traces are fed into `gbrecomp` via the `--use-trace` flag, ensuring the `Analyzer` processes every instruction executed during a real game session.
*   **Coverage Measurement**: `tools/compare_ground_truth.py` compares the static analysis results against the dynamic trace to identify "blind spots" in the recompiler.

For details on the trace format and iterative refinement, see [Ground Truth & Trace-Guided Recompilation](#4.2).

---

## Differential Execution & Diagnostics

When a recompiled game behaves incorrectly, the **Differential Mode** is used to pinpoint the exact instruction where the state diverges from the reference.

**Differential Logic Flow**
```mermaid
sequenceDiagram
    participant B as Recompiled Binary
    participant D as gb_run_differential
    participant I as gb_interpret (Interpreter)
    participant C as GBContext (State)

    B->>D: Execute Instruction Block
    D->>I: Run same instructions in Interpreter
    I->>C: Update Shadow State
    D->>C: Compare Registers, RAM, VRAM
    alt Mismatch Detected
        D->>B: Log GBDifferentialResult & Abort
    else Match
        D->>B: Continue Execution
    end
```
**Sources:** [libgbrt/include/gbrt/differential.h:1-20](), [libgbrt/src/differential.c:1-50]()

*   **Hotspot Analysis**: The `--report-interpreter-hotspots` flag identifies code that frequently falls back to the interpreter, which is critical for performance tuning.
*   **Subsystem Diagnostics**: Specialized tools like `tools/analyze_audio.py` and `tools/compare_lcd_transitions.py` are used to verify the `ppu_tick` and `gb_audio_step` implementations.

For details on differential debugging and performance profiling, see [Interpreter Hotspot Analysis & Benchmarking](#4.3).

---

## Accuracy Summary & Limitations

The project tracks accuracy metrics in `ACCURACY.md`. Current limitations include:

| Limitation | Impact |
| :--- | :--- |
| **Cycle-Exact Timing** | Batching instructions between sync points causes failures in Mooneye timing tests [ACCURACY.md:133-133](). |
| **Boot ROM** | The recompiler does not emulate the boot ROM; tests checking post-boot register state are skipped [ACCURACY.md:134-134](). |
| **PPU Granularity** | PPU sub-mode timing is not yet accurate to the T-cycle [ACCURACY.md:137-137](). |

**Sources:** [ACCURACY.md:131-138]()

---

