<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · extra page Tier-3 Interpreter Floor · fetched 2026-11-16 -->

# Tier-3 Interpreter Floor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SEGA_CD_REUSE.md](docs/SEGA_CD_REUSE.md)
- [recompiler/src/rom_parser.c](recompiler/src/rom_parser.c)
- [recompiler/src/rom_parser.h](recompiler/src/rom_parser.h)
- [runner/cd/cdd.c](runner/cd/cdd.c)
- [runner/cd/cdd.h](runner/cd/cdd.h)
- [runner/cd/m68k_floor.c](runner/cd/m68k_floor.c)
- [runner/game_cycles.h](runner/game_cycles.h)
- [runner/m68k_interp.c](runner/m68k_interp.c)
- [runner/m68k_interp.h](runner/m68k_interp.h)
- [tests/harness/rom_parser_test.c](tests/harness/rom_parser_test.c)
- [tests/segacd/bios_dual_probe.c](tests/segacd/bios_dual_probe.c)
- [tests/segacd/cdd_test.c](tests/segacd/cdd_test.c)
- [tests/segacd/execution_floor_test.c](tests/segacd/execution_floor_test.c)
- [tests/segacd/floor_divide_test.c](tests/segacd/floor_divide_test.c)
- [tests/segacd/probe_pc_roots_test.py](tests/segacd/probe_pc_roots_test.py)
- [tests/segacd/step_emit_test.c](tests/segacd/step_emit_test.c)

</details>



## Purpose and Scope

The Tier-3 Interpreter Floor (`m68k_interp`) serves as the core fallback execution model for the static ahead-of-time M68K recompiler in `segagenesisrecomp`. When an indirect dispatch reaches an address that was not statically discovered during ROM parsing and control-flow analysis (a "dispatch miss"), the execution engine routes control to this interpreter. It executes the target instruction stream cleanly on the canonical runtime state, records coverage metrics, and returns control to the recompiled execution graph. This section covers the interpreter's decoder reuse, semantic parity with the C code generator, capsule execution modes, cycle cost management, and the Sega CD `m68k_floor` diagnostic variant.

Sources: `runner/m68k_interp.h:1-26` [runner/m68k_interp.h:1-26](), `runner/m68k_interp.c:1-14` [runner/m68k_interp.c:1-14]()

---

## 1. Core Architecture and Decoder Integration

The Tier-3 interpreter is designed around precision over recall: any instruction or effective address (EA) mode that is not explicitly implemented halts loudly with `M68KI_HALT_UNIMPL` rather than silently mis-executing. 

To maintain strict behavioral parity with statically emitted C code, `m68k_interp.c` reuses the recompiler's instruction decoder (`m68k_decoder.c`) and mirrors the flag formulas, size masking, and EA arithmetic defined in `code_generator.c`.

```mermaid
graph TD
    A["Dispatch Miss / Fallback"] -->|Invokes| B["m68k_interp_run_framed"]
    B -->|Fetches Instructions| C["busview_fetch8"]
    C -->|Decodes via| D["m68k_decode"]
    D -->|Resolves EA via| E["read_ea_ex / write_ea_ex"]
    E -->|Updates State| F["g_cpu (M68KState)"]
    E -->|Accesses Bus| G["m68k_read / m68k_write"]
```

*Figure 1: Data flow connecting dispatch misses to the shared decoder and runtime ABI in `m68k_interp.c`.*

Sources: `runner/m68k_interp.c:1-80` [runner/m68k_interp.c:1-80](), `runner/m68k_interp.h:27-30` [runner/m68k_interp.h:27-30]()

---

## 2. Fallback Execution and Capsule API

The interpreter provides multiple entry points depending on whether execution requires a simple block run, an edge-aware framed capsule, or a live work-RAM handler.

### Key Functions
* `m68k_interp_run(uint32_t entry_pc, uint32_t stop_pc)`: Executes instructions starting at `entry_pc` until `PC == stop_pc`. Subroutines called via `BSR`/`JSR` run recursively through the interpreter stack. [runner/m68k_interp.h:38-48]()
* `m68k_interp_run_framed(uint32_t entry_pc, uint32_t *out_exit_pc)`: An edge-aware fallback primitive that tracks net call depth and stops at the depth-0 return, peeking the return target without popping `A7` (A7-neutral). This ensures that native loose-A7 callers perform the single stack pop. [runner/m68k_interp.h:50-61]()
* `m68k_interp_run_ram_handler(uint32_t entry_pc, uint32_t *out_exit_pc)`: Executes RAM-resident code by fetching every instruction from live work RAM (`g_ram`). This preserves correctness for self-modifying copied handlers (e.g., raster handlers that patch their own source operands). [runner/m68k_interp.c:57-79](), [runner/m68k_interp.h:63-70]()
* `m68k_interp_step(void)`: Executes exactly one instruction at `g_cpu.PC` and advances the program counter. [runner/m68k_interp.h:71-77]()

Sources: `runner/m68k_interp.h:31-83` [runner/m68k_interp.h:31-83](), `runner/m68k_interp.c:57-79` [runner/m68k_interp.c:57-79]()

---

## 3. Cycle Cost Tables and Accounting

When operating under co-simulation or cycle-accurate diagnostic modes, the interpreter integrates instruction cycle costs. Baked instruction costs are defined in `game_cycles.h` via `game_insn_cost`. 

During execution, the interpreter accumulates cycle charges per instruction to maintain synchronization with the VDP scheduler and machine timing loops. Unimplemented opcodes trigger an immediate halt, logging the offending PC (`g_m68ki_bad_pc`) and opcode (`g_m68ki_bad_op`) alongside retired instruction counts (`g_m68ki_insn_count`).

Sources: `runner/m68k_interp.c:18-29` [runner/m68k_interp.c:18-29](), `runner/m68k_interp.h:94-98` [runner/m68k_interp.h:94-98]()

---

## 4. Sega CD `m68k_floor` Variant

For Sega CD execution and BIOS bring-up diagnostics, a specialized floor variant (`m68k_floor.h`) handles dual-68000 (Main and Sub CPU) coordination. 

The harness test `bios_dual_probe.c` initializes the Sega CD coordinator, main RAM, sub-CPU interfaces, and the interpreter floor to validate system vector tables and bus interactions.

```mermaid
graph TD
    A["SegaCDCoordinator"] -->|Drives Timelines| B["bios_dual_probe.c"]
    B -->|Initializes| C["Main CPU Context"]
    B -->|Initializes| D["Sub CPU Context"]
    C -->|Executes via| E["m68k_floor (Interpreter)"]
    D -->|Executes via| F["m68k_floor (Interpreter)"]
    E -->|Captures Root PCs| G["floor-pc-roots-epoch-main.txt"]
    F -->|Logs Vector Changes| H["sub-vector-changes.jsonl"]
```

*Figure 2: Control flow of Sega CD dual-CPU execution and probing via `bios_dual_probe.c`.*

The test harness logs vector modification events and PC root exports, which are validated by automated test scripts such as `probe_pc_roots_test.py`.

Sources: `tests/segacd/bios_dual_probe.c:1-40` [tests/segacd/bios_dual_probe.c:1-40](), `tests/segacd/probe_pc_roots_test.py:1-50` [tests/segacd/probe_pc_roots_test.py:1-50]()

---

