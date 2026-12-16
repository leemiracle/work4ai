<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRIPWIRES.md](docs/TRIPWIRES.md)
- [recompiler/snes65816.py](recompiler/snes65816.py)
- [recompiler/v2/cfg_loader.py](recompiler/v2/cfg_loader.py)
- [recompiler/v2/codegen.py](recompiler/v2/codegen.py)
- [recompiler/v2/decoder.py](recompiler/v2/decoder.py)
- [recompiler/v2/emit_bank.py](recompiler/v2/emit_bank.py)
- [recompiler/v2/emit_function.py](recompiler/v2/emit_function.py)
- [runner/src/common_cpu_infra.c](runner/src/common_cpu_infra.c)
- [runner/src/common_cpu_infra.h](runner/src/common_cpu_infra.h)
- [runner/src/common_rtl.c](runner/src/common_rtl.c)
- [runner/src/common_rtl.h](runner/src/common_rtl.h)
- [runner/src/cpu_state.c](runner/src/cpu_state.c)
- [runner/src/cpu_state.h](runner/src/cpu_state.h)
- [runner/src/cpu_trace.c](runner/src/cpu_trace.c)
- [runner/src/cpu_trace.h](runner/src/cpu_trace.h)
- [runner/src/debug_server.c](runner/src/debug_server.c)
- [runner/src/debug_server.h](runner/src/debug_server.h)
- [runner/src/snes/dsp_regs.h](runner/src/snes/dsp_regs.h)
- [runner/src/snes/interp_bridge.c](runner/src/snes/interp_bridge.c)
- [runner/src/snes/interp_bridge.h](runner/src/snes/interp_bridge.h)
- [runner/src/snes/snes_regs.h](runner/src/snes/snes_regs.h)
- [runner/src/types.h](runner/src/types.h)
- [runner/src/util.c](runner/src/util.c)
- [runner/src/util.h](runner/src/util.h)
- [tests/interp816/bridge_test.c](tests/interp816/bridge_test.c)
- [tests/v2/run_tests.py](tests/v2/run_tests.py)
- [tools/v2_regen.py](tools/v2_regen.py)

</details>



## Purpose and Scope

This page defines the core codebase jargon, architectural terms, subsystem acronyms, and runtime concepts used across the `snesrecomp` project. It serves as a definitive technical reference linking high-level conceptual names to their concrete code entities, files, and functions within the Python recompiler pipeline and the C runtime under `runner/`.

---

## Recompilation & Code Generation Jargon

### AOT (Ahead-of-Time Compilation)
The primary code generation strategy of `snesrecomp`. Rather than interpreting 65816 bytecode instructions instruction-by-instruction at runtime, the Python recompiler pipeline translates SNES ROM code into native C source files (`_v2.c` translation units) which are then compiled statically by the host toolchain into machine code.
* Sources: `tools/v2_regen.py:1-21]`, `recompiler/v2/codegen.py:1-24]()`

### HLE (High-Level Emulation)
An emulation approach where complex subsystems, coprocessors, or firmware routines (such as SPC700 audio uploads, custom math chips, or library routines) are intercepted and reimplemented directly in native C host code rather than executing their raw guest machine instructions.
* Sources: `tests/v2/run_tests.py:43-43]`, `runner/src/cpu_common_infra.c:165-170]()`

### LLE (Low-Level Emulation)
Emulation of hardware or processors at the cycle- and register-accurate level (e.g., executing raw SPC700 bytecode via the APU module or running untranslated 65816 code via the `interp816` interpreter fallback tier).
* Sources: `runner/src/snes/interp_bridge.c:1-4]`, `tests/v2/run_tests.py:67-67]()`

### DecodeKey
A structural composite key used by the v2 decoder, represented as `DecodeKey(pc, m, x)`, which uniquely identifies a basic block or function entry point by its 24-bit program counter (`pc`) combined with the live 65816 status flags `M` (accumulator width) and `X` (index register width).
* Sources: `recompiler/v2/emit_function.py:32-34]`, `recompiler/v2/emit_function.py:55-58]()`

### M/X Variants
Because the 65816 instruction set changes operand width based on processor status register flags `M` (accumulator size) and `X` (index register size), a single ROM subroutine address can represent distinct instruction streams depending on caller state. The recompiler generates separate C bodies for distinct `(m, x)` configurations.
* Sources: `recompiler/v2/codegen.py:56-62]`, `recompiler/v2/emit_function.py:55-58]()`

### Stub Marker
A string sentinel embedded into generated C code (such as `IndirectGoto: target` or `unresolved IndirectGoto`) when a control-flow edge or instruction cannot be fully resolved by the recompiler. The build-time lint system scans generated translation units for these markers and fails if any stubs are present.
* Sources: `tools/v2_regen.py:87-100]`, `tools/v2_regen.py:103-131]()`

### Variant Pruning
An optimization and correctness pass in `v2_regen` that identifies uncalled or invalid instruction width variants (`(pc, m, x)`) and prunes them from emission or substitutes clean sibling variants, preventing dead-code code bloat and unresolvable stub generation.
* Sources: `tools/v2_regen.py:133-162]`, `tests/v2/run_tests.py:59-59]()`

```mermaid
graph TD
  A["DecodeKey(pc,m,x)"] --> B["decoder.decode_function"]
  B --> C["V2CFG (Control Flow Graph)"]
  C --> D["v2.lowering.lower"]
  D --> E["v2.codegen.emit_block"]
  E --> F["C Translation Unit (*_v2.c)"]
  F --> G["Variant Pruning & Lint (_STUB_MARKERS)"]
```
*Sources: `recompiler/v2/decoder.py:32-34]`, `recompiler/v2/emit_function.py:32-36]`, `recompiler/v2/codegen.py:1-19]`, `tools/v2_regen.py:87-131]()`

---

## Runtime & Execution Architecture Jargon

### CpuState
The central mutable C structure (`CpuState`) that holds all 65816 register and flag states at runtime (`A`, `X`, `Y`, `S`, `D`, `DB`, `PB`, `P`, `m_flag`, `x_flag`, etc.). Every v2-recompiled function accepts a pointer `CpuState *cpu` as its sole parameter and mutates registers directly.
* Sources: `runner/src/cpu_state.h:85-153]`, `recompiler/v2/codegen.py:3-5]()`

### B-bus
The SNES Bus architecture split between the A-bus (ROM, WRAM, SRAM addressing) and the B-bus (memory-mapped hardware I/O registers spanning `$2100`–`$21FF` and `$4200`–`$43FF`). All B-bus writes are channeled through dedicated read/write helpers in the runtime.
* Sources: `runner/src/cpu_state.c:4-10]`, `runner/src/common_rtl.h:16-22]()`

### HDMA (High-Speed Direct Memory Access)
An automated hardware transfer mechanism driven during blanking intervals by DMA channels configured with indirect or direct tables. The runtime models this via `SimpleHdma` structures evaluated per scanline.
* Sources: `runner/src/common_rtl.h:15-22]`, `runner/src/common_rtl.c:53-53]()`

### MSU-1 (Media Streaming Unit-1)
An enhancement chip emulation module providing CD-quality audio streaming, data ROM tracks, and PCM playback. It is initialized via `msu1_init()` and gated by the `SNESRECOMP_MSU1` environment variable.
* Sources: `runner/src/common_cpu_infra.c:66-68]`, `runner/src/snes/msu1.h:1-20]()`

### snesmod
The mod package format (`.snesmod`) and accompanying runtime loader used to inject localized strings, audio replacements, and guarded runtime patches into a running recompiled project.
* Sources: `runner/src/common_rtl.h:28-30]`, `runner/src/debug_server.c:63-65]()`

### ws_shadow
Widescreen rendering extensions and shadow buffers (`ws_shadow.h`) used by the PPU scanline renderer to manage widescreen background extension margins and sprite masking outside standard 256x224 coordinates.
* Sources: `runner/src/debug_server.c:59-59]`, `runner/src/common_rtl.c:27-27]()`

```mermaid
graph TD
  subgraph "Runtime Core"
    A[CpuState] --> B[RtlRunFrame]
    B --> C[WriteReg / ReadReg]
    C --> D[B-Bus Hardware Registers]
  end
  subgraph "Hardware Modules"
    B --> E[SimpleHdma]
    B --> F[msu1_init]
    B --> G[ws_shadow]
  end
```
*Sources: `runner/src/cpu_state.h:85-153]`, `runner/src/common_rtl.h:15-22]`, `runner/src/common_cpu_infra.c:66-68]`, `runner/src/common_rtl.c:27-53]()`

---

## Diagnostics, Tracing & Verification Jargon

### Tripwire
A diagnostic assertion or trap mechanism (`ScopedTripwire`, `PxTripwire`) embedded in the tracing engine that triggers when illegal register states, stack imbalances, or unexpected memory modifications occur, freezing execution rings for post-mortem inspection.
* Sources: `runner/src/cpu_trace.h:61-64]`, `runner/src/cpu_trace.c:76-80]()`

### Boundary Ring
A per-generated-function entry and exit event ring (`BoundaryEvent *g_boundary_ring`) hooked into `RecompStackPush` and `RecompStackPop` to audit call graph balance, nesting depth, and execution sequences automatically.
* Sources: `runner/src/cpu_trace.c:68-80]`, `runner/src/cpu_trace.c:156-160]()`

### L3 Probe
Granular divergence-detection probes (`tests/l3/`) designed to compare execution traces, register states, and memory modifications function-by-function against reference emulation goldens.
* Sources: `tests/v2/run_tests.py:70-70]`, `runner/src/common_cpu_infra.c:45-47]()`

---

## Multiplayer & Netcode Jargon

### MotK (Museum of Timekeeping)
The WebSocket-based lobby and matchmaking protocol used by the netplay subsystem to coordinate rooms, peer connections, and session parameters.
* Sources: `runner/src/common_rtl.h:39-41]`, `runner/src/snes_netplay.h:1-20]()`

### Match Caps
Configuration limits enforced by lobby clients and room hosts restricting player counts, allowed mod packages, and ROM hash matches to ensure synchronization across peers.
* Sources: `runner/src/common_rtl.h:39-41]`, `runner/src/snes_netplay.h:1-20]()`

### Delay-Sync
A netcode synchronization model where input frames are delayed by a fixed packet window to ensure all peers receive inputs simultaneously before advancing simulation steps.
* Sources: `runner/src/common_rtl.h:39-41]`, `runner/src/snes_netplay.h:1-20]()`

### Rollback
Advanced netcode architecture (`retcomm-rbengine`) enabling speculative execution by serializing game state snapshots, rolling back simulation upon receiving late inputs, and reapplying corrected inputs without stalling the host loop.
* Sources: `runner/src/common_rtl.h:39-41]`, `runner/src/snes_netplay.h:115-117]()`

---
*Sources: `runner/src/debug_server.c:1-10]`, `runner/src/common_rtl.c:1-42]`, `recompiler/v2/codegen.py:1-24]`, `runner/src/cpu_state.h:1-23]`, `runner/src/cpu_trace.c:60-90]()`