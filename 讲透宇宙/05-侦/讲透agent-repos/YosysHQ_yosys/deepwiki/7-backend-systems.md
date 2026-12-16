<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 7 Backend Systems · fetched 2026-11-19 -->

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/btor/btor.cc](backends/btor/btor.cc)
- [backends/btor/test_cells.sh](backends/btor/test_cells.sh)
- [backends/cxxrtl/cxxrtl_backend.cc](backends/cxxrtl/cxxrtl_backend.cc)
- [backends/cxxrtl/runtime/README.txt](backends/cxxrtl/runtime/README.txt)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi.h)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.cc)
- [backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h](backends/cxxrtl/runtime/cxxrtl/capi/cxxrtl_capi_vcd.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h)
- [backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h](backends/cxxrtl/runtime/cxxrtl/cxxrtl_vcd.h)
- [backends/smt2/Makefile.inc](backends/smt2/Makefile.inc)
- [backends/smt2/smt2.cc](backends/smt2/smt2.cc)
- [backends/smt2/smtbmc.py](backends/smt2/smtbmc.py)
- [backends/smt2/smtbmc_incremental.py](backends/smt2/smtbmc_incremental.py)
- [backends/smt2/smtio.py](backends/smt2/smtio.py)
- [backends/smt2/witness.py](backends/smt2/witness.py)
- [backends/smt2/ywio.py](backends/smt2/ywio.py)
- [backends/smv/smv.cc](backends/smv/smv.cc)
- [backends/smv/test_cells.sh](backends/smv/test_cells.sh)
- [examples/smtbmc/.gitignore](examples/smtbmc/.gitignore)
- [examples/smtbmc/Makefile](examples/smtbmc/Makefile)
- [examples/smtbmc/demo1.v](examples/smtbmc/demo1.v)
- [examples/smtbmc/demo2.v](examples/smtbmc/demo2.v)
- [examples/smtbmc/demo6.v](examples/smtbmc/demo6.v)
- [examples/smtbmc/demo7.v](examples/smtbmc/demo7.v)
- [examples/smtbmc/demo8.v](examples/smtbmc/demo8.v)
- [kernel/fmt.cc](kernel/fmt.cc)
- [kernel/fmt.h](kernel/fmt.h)
- [kernel/json.cc](kernel/json.cc)
- [kernel/json.h](kernel/json.h)
- [tests/cxxrtl/.gitignore](tests/cxxrtl/.gitignore)
- [tests/cxxrtl/test_value.cc](tests/cxxrtl/test_value.cc)
- [tests/cxxrtl/test_value_fuzz.cc](tests/cxxrtl/test_value_fuzz.cc)
- [tests/fmt/always_comb.v](tests/fmt/always_comb.v)
- [tests/fmt/always_comb_tb.cc](tests/fmt/always_comb_tb.cc)
- [tests/fmt/always_comb_tb.v](tests/fmt/always_comb_tb.v)
- [tests/fmt/always_full.v](tests/fmt/always_full.v)
- [tests/fmt/always_full_tb.cc](tests/fmt/always_full_tb.cc)
- [tests/fmt/always_full_tb.v](tests/fmt/always_full_tb.v)
- [tests/fmt/display_lm.v](tests/fmt/display_lm.v)
- [tests/fmt/display_lm_tb.cc](tests/fmt/display_lm_tb.cc)

</details>



The backend systems in Yosys are responsible for converting synthesized RTLIL (Register Transfer Level Intermediate Language) designs into various output formats for simulation, formal verification, and other applications. This page documents the main backend systems in Yosys, their architectures, and how they're used in different workflows.

For information about the synthesis process that creates the RTLIL representation, see [Core Framework](#2).

## Overview of Backend Systems

Yosys provides several specialized backend systems that translate the internal RTLIL representation into different formats:

1.  **Simulation Backends**: Generate code that can be used to simulate circuit behavior.
    *   **CXXRTL**: Generates C++ code for high-performance simulation.
    *   **Internal Simulation**: Built-in simulation capabilities via the `sim` pass.
2.  **Formal Verification Backends**: Create formats suitable for formal methods.
    *   **SMT2**: Creates SMT-LIB2 format constraints for SMT solvers.
    *   **BTOR**: Outputs BTOR2 format for solvers like Boolector.
3.  **Other Backends**: Support for Verilog, EDIF, BLIF, JSON, FIRRTL, and visualization.

Each backend is designed to optimize for specific use cases while preserving the semantics of the original design.

### Backend Architecture Overview

Title: Backend Data Flow
```mermaid
flowchart TD
    RTLIL["RTLIL::Design"] --> Backends["Backend Passes"]

    subgraph Backends["Backend Systems"]
        CXXRTL["backends/cxxrtl/cxxrtl_backend.cc"]
        SMT2["backends/smt2/smt2.cc"]
        BTOR["backends/btor/btor.cc"]
        SMV["backends/smv/smv.cc"]
    end
    
    CXXRTL --> CPP["C++ Code + cxxrtl.h"]
    SMT2 --> SMTFormat["SMT-LIB2 Format"]
    BTOR --> BTORFormat["BTOR2 Format"]
    SMV --> SMVFormat["NuSMV Format"]
    
    CPP --> Execution["High-speed Simulation"]
    SMTFormat --> SMTBMC["smtbmc.py Orchestrator"]
    BTORFormat --> FormalTools["BTOR Model Checkers"]
    
```
Sources: [backends/cxxrtl/cxxrtl_backend.cc:20-30](), [backends/smt2/smt2.cc:20-30](), [backends/btor/btor.cc:25-35](), [backends/smv/smv.cc:20-25]()

## C++ Simulation (CXXRTL)

The CXXRTL backend generates C++ simulation models that are significantly faster than traditional interpreted Verilog simulators. It achieves this by compiling the design logic into native C++ code using a sophisticated scheduling algorithm.

For details, see [C++ Simulation](#7.1).

### Scheduling and Execution Model
CXXRTL utilizes a `Scheduler` to perform a topological sort on the design graph, minimizing feedback arcs to ensure efficient convergence during the `eval()` phase [backends/cxxrtl/cxxrtl_backend.cc:45-46](). The generated code uses a runtime library defined in `cxxrtl.h`, which provides arbitrary-width arithmetic via the `value<>` template [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:112-113]().

Title: CXXRTL Backend Logic
```mermaid
flowchart LR
    RTLIL["RTLIL::Module"] --> Scheduler["Scheduler&lt;T&gt;::schedule()"]
    Scheduler --> Feedback["Minimize Feedback Arcs"]
    Feedback --> CodeGen["backends/cxxrtl/cxxrtl_backend.cc"]
    CodeGen --> Value["cxxrtl::value&lt;Bits&gt;"]
    Value --> Simulation["Compiled Binary"]
```
Sources: [backends/cxxrtl/cxxrtl_backend.cc:148-149](), [backends/cxxrtl/runtime/cxxrtl/cxxrtl.h:112-115]()

## Formal Verification

Yosys provides powerful formal verification capabilities primarily through SMT-based solvers. The `write_smt2` and `write_btor` backends export the design's transition relation and properties into logical formats.

For details, see [Formal Verification](#7.2).

### SMT2 and BTOR2 Workflows
*   **SMT2**: The `Smt2Worker` class translates RTLIL modules into SMT-LIB2 S-expressions, supporting bit-vector (`-stbv`) and data-type (`-stdt`) modes [backends/smt2/smt2.cc:33-38]().
*   **BTOR2**: The `BtorWorker` implements the BTOR2 standard, which is optimized for word-level model checking [backends/btor/btor.cc:39-43]().
*   **Orchestration**: The `smtbmc.py` script acts as a front-end for solvers (Z3, Yices2, CVC5), handling Bounded Model Checking (BMC) and Temporal Induction [backends/smt2/smtbmc.py:65-85]().

Title: Formal Verification Orchestration
```mermaid
flowchart TD
    SMT2["Smt2Worker (smt2.cc)"] --> SMT_File["Design.smt2"]
    SMT_File --> SMTBMC["smtbmc.py"]
    SMTBMC --> SMTIO["smtio.py (Solver Interface)"]
    SMTIO --> Solvers["Z3 / Yices2 / CVC5"]
    
    BTOR["BtorWorker (btor.cc)"] --> BTOR_File["Design.btor2"]
    BTOR_File --> BtorMC["btormc / Ponse"]
```
Sources: [backends/smt2/smt2.cc:33-40](), [backends/smt2/smtbmc.py:22-24](), [backends/smt2/smtio.py:129-130](), [backends/btor/btor.cc:39-45]()

## Simulation (sim pass)

The internal simulation system (the `sim` pass) allows for functional verification directly within Yosys. It is often used for "golden model" comparisons or verifying formal witnesses.

For details, see [Simulation](#7.3).

### Internal Execution Model
The internal simulator operates on a three-phase execution model, implemented via the `SimWorker` and `SimInstance` hierarchy. It supports co-simulation with FST traces and playback of formal witnesses [backends/smt2/witness.py:32-37]().

## Other Backends

Yosys supports a wide variety of additional output formats for interoperability with other EDA tools.

For details, see [Other Backends](#7.4).

| Backend | File / Class | Description |
| :--- | :--- | :--- |
| **Verilog** | `backends/verilog/` | Standard RTL output for synthesis or simulation. |
| **SMV** | `backends/smv/smv.cc` | NuSMV format for symbolic model checking [backends/smv/smv.cc:30-31](). |
| **JSON** | `kernel/json.cc` | Structural representation of the design for web tools. |
| **Visualization** | `passes/cmds/show.cc` | Generates Graphviz DOT files for visual debugging. |

### Formatting Subsystem
Backends that generate text often utilize the `Fmt` class in `kernel/fmt.h`. This class handles the parsing and rendering of Verilog-style format strings (e.g., `$display`) into backend-specific representations like CXXRTL's diagnostic packets [kernel/fmt.h:94-96](), [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h:57-61]().

Sources: [kernel/fmt.h:94-106](), [backends/smv/smv.cc:30-35](), [backends/cxxrtl/runtime/cxxrtl/cxxrtl_replay.h:124-132]()

---

