<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 4 Optimization Passes · fetched 2026-11-19 -->

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kernel/modtools.h](kernel/modtools.h)
- [kernel/newcelltypes.h](kernel/newcelltypes.h)
- [passes/hierarchy/Makefile.inc](passes/hierarchy/Makefile.inc)
- [passes/hierarchy/flatten.cc](passes/hierarchy/flatten.cc)
- [passes/hierarchy/uniquify.cc](passes/hierarchy/uniquify.cc)
- [passes/memory/Makefile.inc](passes/memory/Makefile.inc)
- [passes/memory/memory.cc](passes/memory/memory.cc)
- [passes/memory/memory_bmux2rom.cc](passes/memory/memory_bmux2rom.cc)
- [passes/memory/memory_memx.cc](passes/memory/memory_memx.cc)
- [passes/memory/memory_narrow.cc](passes/memory/memory_narrow.cc)
- [passes/memory/memory_share.cc](passes/memory/memory_share.cc)
- [passes/opt/Makefile.inc](passes/opt/Makefile.inc)
- [passes/opt/opt.cc](passes/opt/opt.cc)
- [passes/opt/opt_demorgan.cc](passes/opt/opt_demorgan.cc)
- [passes/opt/opt_expr.cc](passes/opt/opt_expr.cc)
- [passes/opt/opt_mem_widen.cc](passes/opt/opt_mem_widen.cc)
- [passes/opt/opt_muxtree.cc](passes/opt/opt_muxtree.cc)
- [passes/opt/opt_reduce.cc](passes/opt/opt_reduce.cc)
- [passes/opt/opt_share.cc](passes/opt/opt_share.cc)
- [passes/opt/pmux2shiftx.cc](passes/opt/pmux2shiftx.cc)
- [passes/opt/share.cc](passes/opt/share.cc)
- [passes/opt/wreduce.cc](passes/opt/wreduce.cc)
- [passes/techmap/Makefile.inc](passes/techmap/Makefile.inc)
- [techlibs/common/prep.cc](techlibs/common/prep.cc)
- [techlibs/common/synth.cc](techlibs/common/synth.cc)
- [tests/arch/xilinx/bug1480.ys](tests/arch/xilinx/bug1480.ys)
- [tests/memories/wide_all.v](tests/memories/wide_all.v)
- [tests/opt/memory_bmux2rom.ys](tests/opt/memory_bmux2rom.ys)
- [tests/opt/opt_expr_cmp.v](tests/opt/opt_expr_cmp.v)
- [tests/opt/opt_expr_cmp.ys](tests/opt/opt_expr_cmp.ys)
- [tests/techmap/abc9.ys](tests/techmap/abc9.ys)
- [tests/unit/kernel/modindexTest.cc](tests/unit/kernel/modindexTest.cc)
- [tests/various/pmux2shiftx.v](tests/various/pmux2shiftx.v)
- [tests/various/pmux2shiftx.ys](tests/various/pmux2shiftx.ys)

</details>



Optimization passes in Yosys are transformations applied to RTLIL (Register Transfer Level Intermediate Language) representations of digital circuits. These passes improve circuit quality by reducing size, enhancing performance, and optimizing resource usage. They form a critical part of the synthesis pipeline between frontend HDL processing and technology mapping.

## Optimization Flow in Yosys

Optimization passes in Yosys are typically executed as part of a structured synthesis flow, organized into progressive stages of refinement.

```mermaid
flowchart TD
    subgraph "Optimization Flow"
        direction TB
        HDL["HDL Files"] --> Frontend["Frontend Parsing"]
        Frontend --> RTLIL["RTLIL Representation"]
        RTLIL --> Coarse["Coarse Optimization"]
        Coarse --> Fine["Fine Optimization"]
        Fine --> TechMap["Technology Mapping"]
        
        subgraph "Coarse Optimization"
            direction TB
            C1["Process 'proc' Blocks"] --> C2["opt_expr: Expression Optimization"]
            C2 --> C3["opt_clean: Cleanup Pass"]
            C3 --> C4["opt: Basic Optimizations"]
            C4 --> C5["wreduce: Width Reduction"]
            C5 --> C6["share: Resource Sharing"]
            C6 --> C7["peepopt: Pattern-Based Optimizations"]
        end
        
        subgraph "Fine Optimization"
            direction TB
            F1["opt -fast -full: Aggressive Optimization"] --> F2["memory_map: Memory Mapping"]
            F2 --> F3["opt -full: Full Optimization"]
        end
    end
```

Sources: [techlibs/common/synth.cc:224-269](), [techlibs/common/synth.cc:243-295]()

### Optimization Sequence

The standard synthesis command `synth` executes optimizations in this sequence:

1.  **Initial Processing**: Process procedural blocks via `proc` and optionally `flatten` the design.
2.  **Coarse Optimizations**: First-pass optimizations to simplify the design.
    *   Expression optimization (`opt_expr`)
    *   Signal width reduction (`wreduce`)
    *   Resource sharing (`share`)
    *   Pattern-based optimizations (`peepopt`)
3.  **Fine Optimizations**: More aggressive optimizations.
    *   Full optimization with `-fast` and `-full` options.
    *   Memory mapping and FSM handling.
    *   Final optimization passes before technology mapping.

Sources: [techlibs/common/synth.cc:243-295](), [techlibs/common/synth.cc:35-112]()

## Core Optimization Passes

### Expression Optimization (`opt_expr`)

The `opt_expr` pass simplifies expressions and propagates constants throughout the design. It handles constant folding, algebraic simplification, and removal of dead logic. For details, see [Expression Optimization](#4.1).

Key operations performed:
*   **replace_undriven**: Sets undriven signals to constant values (often `Sx` or based on `init` attributes).
*   **replace_cell**: Replaces cells with constant drivers when all inputs are constant.
*   **group_cell_inputs**: Combines similar bit-level operations to reduce cell count.

```mermaid
flowchart LR
    subgraph "opt_expr: Expression Optimization"
        direction TB
        I["Input RTLIL"] --> RU["replace_undriven\n[passes/opt/opt_expr.cc:35-118]"]
        RU --> GI["group_cell_inputs\n[passes/opt/opt_expr.cc:136-193]"]
        GI --> RC["replace_cell\n[passes/opt/opt_expr.cc:120-134]"]
        RC --> O["Optimized RTLIL"]
    end
```

Sources: [passes/opt/opt_expr.cc:35-118](), [passes/opt/opt_expr.cc:120-134](), [passes/opt/opt_expr.cc:136-193]()

### Width Reduction (`wreduce`)

The `wreduce` pass reduces the bit width of operations when possible, such as when high bits of an input are constant and do not affect the output. For details, see [Expression Optimization](#4.1).

The `WreduceWorker` class manages the reduction of various cell types defined in `WreduceConfig::supported_cell_types`, including `$add`, `$mux`, and `$dff`.

Sources: [passes/opt/wreduce.cc:30-49](), [passes/opt/wreduce.cc:51-64](), [passes/opt/wreduce.cc:65-141]()

### Resource Sharing (`share`)

The `share` pass identifies operations that can be merged using SAT-based mutual exclusivity analysis. This is particularly effective for large arithmetic units like multipliers (`$mul`) or adders (`$add`). For details, see [Resource Sharing](#4.2).

The `ShareWorker` identifies "terminal bits" (signals feeding non-mux logic) to bound the optimization area.

Sources: [passes/opt/share.cc:44-62](), [passes/opt/share.cc:69-105](), [passes/opt/share.cc:163-223]()

### Pattern-Based Optimizations (`peepopt`)

Pattern-based optimizations use the `pmgen` infrastructure to identify specific cell patterns and replace them with more efficient primitives. For details, see [Pattern Matching](#4.3).

| Pattern File | Optimization |
| :--- | :--- |
| `peepopt_shiftmul_right.pmg` | Optimizes right shifts combined with multiplications. |
| `peepopt_muldiv.pmg` | Optimizes multiplication followed by division. |
| `peepopt_formal_clockgateff.pmg` | Detects clock gating patterns for formal verification. |

Sources: [passes/opt/Makefile.inc:32-37](), [passes/opt/Makefile.inc:39-40]()

## Advanced Optimization Techniques

### FSM Handling

Yosys includes a dedicated suite for Finite State Machine optimization. This includes detecting state registers, extracting the transition table, re-encoding the states (e.g., one-hot, binary), and mapping back to logic. For details, see [FSM Handling](#4.4).

Sources: [techlibs/common/synth.cc:179-182](), [techlibs/common/synth.cc:55-56]()

### Process and Memory Passes

Designers often use procedural blocks (Verilog `always` blocks) and memory arrays. Yosys converts these to RTLIL `Process` and `Memory` objects, which are then optimized and lowered to cells. For details, see [Process and Memory Passes](#4.5).

*   **memory_share**: Consolidates memory read/write ports to minimize hardware resource usage.
*   **opt_muxtree**: Simplifies trees of multiplexers by analyzing control signal mutual exclusivity.

```mermaid
flowchart TD
    subgraph "Memory Optimization Space"
        direction TB
        M["Mem Object [kernel/mem.h]"] --> RD["consolidate_rd_by_addr\n[passes/memory/memory_share.cc:78-187]"]
        M --> WR["consolidate_wr_by_addr\n[passes/memory/memory_share.cc:195-208]"]
        RD --> EMIT["Mem::emit()\n[kernel/mem.h]"]
        WR --> EMIT
    end
```

Sources: [passes/memory/memory_share.cc:78-187](), [passes/memory/memory_share.cc:195-208](), [passes/opt/opt_muxtree.cc:59-90]()

## Usage and Configuration

Optimization passes are typically controlled via flags in the `synth` command or invoked individually.

| Flag | Pass/Effect |
| :--- | :--- |
| `-noshare` | Disables SAT-based resource sharing (`share` pass). |
| `-noalumacc` | Disables arithmetic-to-ALU mapping (`alumacc` pass). |
| `-nofsm` | Skips FSM extraction and optimization. |
| `-lut <k>` | Configures optimizations for k-input LUT architectures. |

Sources: [techlibs/common/synth.cc:58-83](), [techlibs/common/synth.cc:175-206]()

---

