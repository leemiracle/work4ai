<!-- source: DeepWiki mcp.deepwiki.com · repo grumpycoders/pcsx-redux · page 8 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vsprojects/cdrom/cdrom.vcxproj](vsprojects/cdrom/cdrom.vcxproj)
- [vsprojects/cdrom/packages.config](vsprojects/cdrom/packages.config)
- [vsprojects/mainthunk/mainthunk.vcxproj](vsprojects/mainthunk/mainthunk.vcxproj)
- [vsprojects/mainthunk/packages.config](vsprojects/mainthunk/packages.config)
- [vsprojects/support/packages.config](vsprojects/support/packages.config)
- [vsprojects/support/support.vcxproj](vsprojects/support/support.vcxproj)
- [vsprojects/support/support.vcxproj.filters](vsprojects/support/support.vcxproj.filters)
- [vsprojects/tests/pcsxrunner/packages.config](vsprojects/tests/pcsxrunner/packages.config)
- [vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj](vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj)

</details>



The PCSX-Redux testing infrastructure provides a comprehensive framework for validating emulator accuracy, core subsystems (CPU, DMA, GPU, etc.), and the reliability of PlayStation-side libraries. The testing ecosystem bridges host-side orchestration with emulated MIPS execution and Lua-driven script validation.

### Testing Overview

The infrastructure validates the emulator by executing tests across multiple layers and reporting results back to the host environment.

| Component | Technology | Role |
| :--- | :--- | :--- |
| **pcsxrunner** | C++ / Google Test | Orchestrates emulator execution, manages test modes, and validates exit codes. |
| **MIPS Tests** | C / MIPS Assembly / Cester / Snitch | Low-level hardware validation and PSYQo library unit tests. |
| **Lua Tests** | Lua / luaunit | Scripted tests for host tools, ISO building, ADPCM, and rewind features. |

### System Architecture

The following diagram illustrates how the host-side runner interacts with the MIPS-side test binaries and Lua scripts:

**Test Execution Flow**
```mermaid
graph TD
    subgraph "Host Space (x86/ARM64)"
        A["MainInvoker"] -- "executes" --> B["PCSX-Redux Emulator"]
        C["Google Test Framework"] -- "manages" --> A
        L["Lua Runner / luaunit"] -- "drives" --> B
    end

    subgraph "MIPS Space (Emulated PS1)"
        B -- "loads" --> D["Test Binary (.ps-exe)"]
        D -- "runs" --> E["Cester / Snitch Tests"]
        E -- "calls" --> F["pcsx_exit(code)"]
    end

    F -- "trap" --> B
    B -- "returns code" --> A
    A -- "ASSERT_EQ(0)" --> C
```
Sources: [tests/pcsxrunner/basic.cc:23-28](), [src/mips/tests/psyqo/psyqo-tests.cpp:38-53]()

---

### Host-Side Test Harness (`pcsxrunner`)

The `pcsxrunner` framework utilizes Google Test to launch the emulator in headless test mode (`-testmode`). It uses the `MainInvoker` interface to pass arguments, manage backend switches (`-interpreter` vs `-dynarec`), and execute support-library unit tests.

*   **Execution**: Invokes specific MIPS binaries (e.g., `cpu.ps-exe`) and monitors emulator termination.
*   **Validation**: Asserts zero exit codes (`ASSERT_EQ(0, ...)`).
*   **Coverage**: Exercises `libc`, `pcdrv`, DMA, COP0, and support modules.

For details, see [Host-Side Test Harness](#8.1).

Sources: [tests/pcsxrunner/pcdrv.cc:23-35](), [tests/pcsxrunner/cpu.cc:23-35](), [tests/pcsxrunner/libc.cc:23-35]()

---

### MIPS-Side and Accuracy Tests

MIPS-side tests are compiled PlayStation programs (`.ps-exe`) that run directly on emulated hardware to verify architectural compliance and peripheral accuracy.

*   **CPU & COP0**: Instruction accuracy, branch delay slots, load delays, and exception handling [src/mips/tests/cpu/cpu.c:58-185](), [src/mips/tests/cop0/cop0.c:52-161]().
*   **Peripherals & Subsystems**: Direct Memory Access (DMA), timers, GTE precision, GPU rasterization, libc/memcpy, and SPU state [src/mips/tests/dma/dma.c:55-224]().
*   **Frameworks**: Utilizes Cester for low-level C tests and Snitch for C++20 PSYQo library tests [src/mips/tests/cpu/cpu.c:46](), [src/mips/tests/psyqo/psyqo-tests.cpp:30]().

**MIPS Test Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities"
        C1["cpu.c"]
        C2["dma.c"]
        C3["cop0.c"]
        S1["psyqo-tests.cpp"]
    end

    subgraph "Hardware Targets"
        T1["R3000A GPRs/ALU"]
        T2["DMA Controller (DPCR/DICR)"]
        T3["COP0 (EPC/Cause)"]
        T4["PSYQo SDK Components"]
    end

    C1 --> T1
    C2 --> T2
    C3 --> T3
    S1 --> T4
```
Sources: [src/mips/tests/cpu/cpu.c:1-25](), [src/mips/tests/dma/dma.c:1-25](), [src/mips/tests/cop0/cester-cop0.c:1-25]()

For details, see [MIPS-Side and Accuracy Tests](#8.2).

---

### Lua Test Suite

The Lua-driven test suite (`tests/lua`) verifies host-side utilities, audio decoding, ISO generation, and emulator behaviors using the `luaunit` testing framework.

*   **Coverage**: Tests rewind ring buffers, ISO building, ADPCM encoding/decoding, MDS file parsing, GPU command dump round-trips, and audio playback.
*   **Integration**: Wired directly into the test runner to validate script bindings and file manipulation helpers.

For details, see [Lua Test Suite](#8.3).

Sources: [vsprojects/tests/pcsxrunner/pcsxrunner.vcxproj:1-35]()

---

