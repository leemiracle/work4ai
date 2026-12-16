<!-- source: DeepWiki mcp.deepwiki.com · repo HexHive/retrowrite · page 4 Instrumentation Passes: x64 (rwtools_x64) · fetched 2026-11-16 -->

# Instrumentation Passes: x64 (rwtools_x64)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rwtools_x64/__init__.py](rwtools_x64/__init__.py)
- [rwtools_x64/asan/__init__.py](rwtools_x64/asan/__init__.py)

</details>



The `rwtools_x64` package contains the instrumentation logic for the x86_64 architecture. These passes consume the symbolized Intermediate Representation (IR) provided by `librw_x64` and inject new security or analysis logic before the binary is re-assembled.

The instrumentation pipeline typically follows a pattern where a tool-specific entry point (e.g., `asantool.py`) initializes the rewriting engine, applies a series of transformations to the `Function` and `InstructionWrapper` objects, and then emits the modified assembly.

## Instrumentation Architecture

Instrumentation in RetroWrite x64 is implemented as modular passes that interact with the `librw_x64` container. Each pass iterates through the `Container`'s functions and instructions, using the analysis results (such as register liveness) to safely inject code.

### Pipeline Overview

The following diagram illustrates how different x64 instrumentation tools plug into the core rewriting pipeline.

**Diagram: x64 Instrumentation Plugin Architecture**
```mermaid
graph TD
    subgraph "Core Pipeline (librw_x64)"
        Loader["Loader.load()"] --> Symbolizer["Rewriter.symbolize()"]
        Symbolizer --> Container["Container IR"]
        Container --> Analysis["Analysis (Register/Stack)"]
        Analysis --> Instrument["Instrumentation Hook"]
        Instrument --> Assembler["Rewriter.dump()"]
    end

    subgraph "x64 Instrumentation Tools (rwtools_x64)"
        ASan["BASan (asan/instrument.py)"] -.-> Instrument
        KASan["KASan (kasan/instrument.py)"] -.-> Instrument
        Kcov["Kcov (kcov/instrument.py)"] -.-> Instrument
        JumpAround["JumpAround (jumparound/instrument.py)"] -.-> Instrument
    end

    subgraph "Code Entities"
        librw_x64_rw["librw_x64/rw.py"]
        librw_x64_analysis["librw_x64/analysis/"]
        rwtools_x64_asan["rwtools_x64/asan/instrument.py"]
    end

    ASan --- rwtools_x64_asan
    Analysis --- librw_x64_analysis
    Symbolizer --- librw_x64_rw
```
**Sources:** [librw_x64/rw.py:1-10](), [rwtools_x64/asan/instrument.py:1-20]()

---

## x64 Binary AddressSanitizer (BASan)

The **Binary AddressSanitizer (BASan)** is the primary instrumentation pass for detecting memory errors in userspace binaries. It implements a shadow memory architecture similar to LLVM's ASan but operates entirely at the binary level.

Key components include:
*   **Shadow Memory Mapping:** Translating application addresses to shadow offsets using `ASAN_SHADOW_OFF`.
*   **Redzone Insertion:** Modifying stack frames and global variables to include "poisoned" zones.
*   **Memory Access Checks:** Injecting checks before `load` and `store` instructions, utilizing register spilling when free registers are unavailable.
*   **Runtime Integration:** Linking the final rewritten binary against `libasan`.

For details, see [x64 Binary AddressSanitizer (BASan)](#4.1).

---

## x64 Kernel ASan (kasan) and kcov

RetroWrite provides specialized passes for Linux Kernel Modules (LKM). These passes are designed to work with the `kloader` and `krw` backends, which handle the specificities of kernel-space relocations and execution environments.

*   **KASan:** Implements kernel-level AddressSanitizer. It relies on the kernel's existing KASan shadow memory and reporting infrastructure but performs the instrumentation on the binary module itself.
*   **Kcov:** Injects coverage collection points using `__sanitizer_cov_trace_pc`. This allows kernel fuzzers like Syzkaller to track coverage within the instrumented module.

For details, see [x64 Kernel ASan (kasan) and kcov](#4.2).

---

## x64 JumpAround Obfuscation Pass

**JumpAround** is a security-through-obscurity pass that randomizes the instruction layout of a function to thwart static analysis and ROP gadget discovery.

The pass functions by:
1.  Identifying sequences of instructions within a `Function`.
2.  Using `random.shuffle` to reorder the instruction cache.
3.  Maintaining control flow integrity by inserting jumps and a stack-adjustment trampoline pattern (e.g., `leaq -0x2000(%rsp)`).
4.  Observing constraints to ensure the function remains functional (e.g., preserving the first and last instructions of a basic block).

For details, see [x64 JumpAround Obfuscation Pass](#4.3).

---

## Mapping Instrumentation to Code Entities

The following diagram maps high-level instrumentation concepts to the specific Python classes and methods within the `rwtools_x64` directory.

**Diagram: Instrumentation Logic Mapping**
```mermaid
graph LR
    subgraph "rwtools_x64 Logic"
        ASanInst["asan/instrument.py: Instrumenter"]
        ASanSnip["asan/snippets.py: ASAN_CHECK_MEM"]
        KasanTool["kasan/asantool.py: KAsanInstrument"]
        KcovInst["kcov/instrument.py: Kcov"]
        JumpInst["jumparound/instrument.py: JumpAround"]
    end

    subgraph "Instrumentation Actions"
        Check["Memory Access Check"]
        Poison["Stack Poisoning"]
        Trace["Coverage Tracing"]
        Shuffle["Instruction Shuffling"]
    end

    ASanInst --> Check
    ASanSnip --> Check
    ASanInst --> Poison
    KasanTool --> Check
    KcovInst --> Trace
    JumpInst --> Shuffle
```
**Sources:** [rwtools_x64/asan/instrument.py:1-50](), [rwtools_x64/jumparound/instrument.py:1-30](), [rwtools_x64/kcov/instrument.py:1-20]()

---

