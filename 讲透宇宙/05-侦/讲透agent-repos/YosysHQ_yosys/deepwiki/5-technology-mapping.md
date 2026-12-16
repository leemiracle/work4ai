<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 5 Technology Mapping · fetched 2026-11-19 -->

# Technology Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/aiger/xaiger.cc](backends/aiger/xaiger.cc)
- [backends/verilog/verilog_backend.cc](backends/verilog/verilog_backend.cc)
- [frontends/aiger/Makefile.inc](frontends/aiger/Makefile.inc)
- [frontends/aiger/aigerparse.cc](frontends/aiger/aigerparse.cc)
- [frontends/aiger/aigerparse.h](frontends/aiger/aigerparse.h)
- [kernel/celledges.cc](kernel/celledges.cc)
- [kernel/celledges.h](kernel/celledges.h)
- [kernel/celltypes.h](kernel/celltypes.h)
- [kernel/consteval.h](kernel/consteval.h)
- [kernel/constids.inc](kernel/constids.inc)
- [kernel/rtlil.cc](kernel/rtlil.cc)
- [kernel/rtlil.h](kernel/rtlil.h)
- [kernel/satgen.cc](kernel/satgen.cc)
- [kernel/satgen.h](kernel/satgen.h)
- [kernel/timinginfo.h](kernel/timinginfo.h)
- [passes/cmds/portarcs.cc](passes/cmds/portarcs.cc)
- [passes/cmds/sta.cc](passes/cmds/sta.cc)
- [passes/sat/eval.cc](passes/sat/eval.cc)
- [passes/sat/freduce.cc](passes/sat/freduce.cc)
- [passes/sat/sat.cc](passes/sat/sat.cc)
- [passes/techmap/abc.cc](passes/techmap/abc.cc)
- [passes/techmap/abc9.cc](passes/techmap/abc9.cc)
- [passes/techmap/abc9_exe.cc](passes/techmap/abc9_exe.cc)
- [passes/techmap/abc9_ops.cc](passes/techmap/abc9_ops.cc)
- [passes/techmap/abc_new.cc](passes/techmap/abc_new.cc)
- [passes/techmap/liberty_cache.h](passes/techmap/liberty_cache.h)
- [passes/techmap/simplemap.cc](passes/techmap/simplemap.cc)
- [passes/techmap/simplemap.h](passes/techmap/simplemap.h)
- [passes/techmap/techmap.cc](passes/techmap/techmap.cc)
- [passes/tests/test_cell.cc](passes/tests/test_cell.cc)
- [techlibs/common/simlib.v](techlibs/common/simlib.v)
- [techlibs/common/techmap.v](techlibs/common/techmap.v)
- [techlibs/xilinx/abc9_model.v](techlibs/xilinx/abc9_model.v)
- [techlibs/xilinx/cells_sim.v](techlibs/xilinx/cells_sim.v)
- [techlibs/xilinx/cells_xtra.py](techlibs/xilinx/cells_xtra.py)
- [techlibs/xilinx/cells_xtra.v](techlibs/xilinx/cells_xtra.v)
- [tests/simple_abc9/abc9.v](tests/simple_abc9/abc9.v)
- [tests/techmap/xaiger2-5169.ys](tests/techmap/xaiger2-5169.ys)
- [tests/various/sta.ys](tests/various/sta.ys)

</details>



Technology mapping is the process of transforming a logic circuit represented in abstract logic gates (like AND, OR, NOT) into an implementation that uses specific cells from a target technology library (like an FPGA or standard cell library). In Yosys, this critical synthesis step bridges the gap between technology-independent optimization and the final implementation tailored to a specific technology.

This page explains how technology mapping works in Yosys, focusing on the core framework, ABC integration, and specialized mapping techniques. For details on the underlying data structures, see [RTLIL Representation](#2.1).

## Overview of Technology Mapping

Technology mapping in Yosys happens in several phases, from generic gate-level representation to technology-specific cells. The process involves multiple specialized components that work together to transform the circuit representation.

### Logic Mapping Flow

The following diagram illustrates how abstract RTLIL cells are lowered into technology-specific primitives using various mapping engines.

```mermaid
flowchart TD
    RTLIL["RTLIL Representation\n(Generic Gates $and, $or)"]
    
    subgraph Mappers ["Mapping Engines"]
        TechMap["techmap Pass\n(techmap.cc)"]
        SimpleMap["simplemap Pass\n(simplemap.cc)"]
        Abc9["abc9 Pass\n(abc9.cc)"]
        DffMap["dfflibmap Pass\n(dfflibmap.cc)"]
    end

    RTLIL --> TechMap
    TechMap --> SimpleMap
    TechMap --> Abc9
    TechMap --> DffMap
    
    Abc9 --> XAiger["XAIGER Writer\n(xaiger.cc)"]
    XAiger --> |"External ABC Tool"| Abc9
    
    SimpleMap --> |"$_NOT_, $_AND_, etc."| MappedRTLIL
    Abc9 --> |"LUT-based mapping"| MappedRTLIL
    DffMap --> |"Sequential elements"| MappedRTLIL
    
    MappedRTLIL["Technology-Mapped RTLIL\n(Target-Specific Cells)"]
```
Sources: [passes/techmap/techmap.cc:1-20](), [passes/techmap/abc9.cc:36-89](), [passes/techmap/simplemap.cc:1-20]()

## Core Technology Mapping Framework

The core of technology mapping in Yosys is implemented in `techmap.cc`, which provides a framework for replacing cells in a design with equivalent implementations. This framework uses Verilog "map files" to define how high-level cells should be decomposed.

For details, see [Core Technology Mapping](#5.1).

### Techmap Worker Architecture

The `TechmapWorker` class manages the state of the mapping process, including caching and signal mapping within modules.

```mermaid
classDiagram
    class TechmapWorker {
        +dict~IdString_func~ simplemap_mappers
        +dict~pair_Module~ techmap_cache
        +pool~Module~ module_queue
        +techmap_module_worker(Design, Module, Cell, Module) void
        +techmap_find_special_wires(Module) TechmapWires
    }
    
    class TechmapPass {
        +execute(std_vector_string, Design) void
    }
    
    class SigMap {
        +apply(SigSpec) void
        +operator()(SigSpec) SigSpec
    }
    
    TechmapPass --> TechmapWorker : creates
    TechmapWorker --> SigMap : uses for signal resolution
```
Sources: [passes/techmap/techmap.cc:63-143](), [kernel/sigtools.h:1-20]()

## ABC Integration for Logic Synthesis

For optimal synthesis of combinational logic, Yosys integrates with ABC (A Better Circuit). The `abc9` pass is the modern interface for this, utilizing the XAIGER format to pass structural and timing information to ABC.

For details, see [ABC9 Integration](#5.2).

### ABC9 and XAIGER Interaction

ABC9 uses `XAigerWriter` to generate a representation that includes "boxes" (blackboxes/whiteboxes) and timing constraints, allowing ABC to perform timing-aware mapping.

```mermaid
flowchart LR
    subgraph Yosys ["Yosys Process Space"]
        Abc9Pass["Abc9Pass\n(abc9.cc)"]
        XAiger["XAigerWriter\n(xaiger.cc)"]
        AigerParse["AigerReader\n(aigerparse.cc)"]
    end

    subgraph External ["External Execution"]
        ABC["yosys-abc\n(Logic Synthesis)"]
    end

    Abc9Pass --> XAiger
    XAiger --> |"*.xaig"| ABC
    ABC --> |"*.aig"| AigerParse
    AigerParse --> Abc9Pass
```
Sources: [passes/techmap/abc9.cc:36-89](), [backends/aiger/xaiger.cc:41-127](), [frontends/aiger/aigerparse.cc:221-240]()

## Flip-Flop Mapping

Mapping sequential elements like flip-flops (FFs) and latches requires specialized handling to ensure clock polarities and reset behaviors match the target library. This is primarily handled by `dfflibmap` and `dfflegalize`.

For details, see [Flip-Flop Mapping](#5.3).

### Flip-Flop Transformation Path

The FF mapping process involves normalizing the various RTLIL FF types (e.g., `$dff`, `$adff`, `$dffsr`) into a set that the target technology supports, often defined in a Liberty file.

| Pass | File | Purpose |
| :--- | :--- | :--- |
| `dfflibmap` | `passes/techmap/dfflibmap.cc` | Maps FFs to cells in a Liberty library. |
| `dfflegalize` | `passes/techmap/dfflegalize.cc` | Normalizes FF types to a supported subset. |
| `dffinit` | `kernel/ffinit.h` | Handles `(* init *)` attributes on FF outputs. |

Sources: [passes/techmap/techmap.cc:23-30](), [kernel/rtlil.h:120-125]()

## Integration in the Synthesis Flow

Technology mapping is a critical middle stage in the overall synthesis flow. It connects the technology-independent optimization stages with target-specific optimizations.

```mermaid
flowchart TD
    HDL["HDL Input\n(Verilog, VHDL)"] --> Frontend["Frontends\n(Verilog/Verific)"]
    Frontend --> Opt["Optimization Passes\n(opt, fsm, memory)"]
    Opt --> TechMap["Technology Mapping\n(techmap, abc9, dfflibmap)"]
    TechMap --> Target["Target-Specific Synthesis\n(Xilinx, Lattice, ASIC)"]
    Target --> Backend["Backends\n(Verilog, Netlist)"]
    
    style TechMap stroke-width:4px
```
Sources: [passes/techmap/techmap.cc:1-20](), [passes/techmap/abc9.cc:1-20]()

## Child Pages
- [Core Technology Mapping](#5.1) — Details on the `techmap` command, Verilog map files, and simple cell mapping.
- [ABC9 Integration](#5.2) — Deep dive into ABC integration, XAIGER, and timing-driven synthesis.
- [Flip-Flop Mapping](#5.3) — Technical overview of mapping sequential elements to technology libraries.

---

