<!-- source: DeepWiki mcp.deepwiki.com · repo mstan/segagenesisrecomp · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ENGINE_VDP_BATCHING.md](docs/ENGINE_VDP_BATCHING.md)
- [docs/PERFORMANCE.md](docs/PERFORMANCE.md)
- [recompiler/src/code_generator.c](recompiler/src/code_generator.c)
- [runner/cd/machine.h](runner/cd/machine.h)
- [runner/cd/segacd_coordinator.c](runner/cd/segacd_coordinator.c)
- [runner/cd/segacd_coordinator.h](runner/cd/segacd_coordinator.h)
- [runner/cd/sonic_cd_widescreen.c](runner/cd/sonic_cd_widescreen.c)
- [runner/cmd_server.c](runner/cmd_server.c)
- [runner/glue.c](runner/glue.c)
- [runner/include/genesis_runtime.h](runner/include/genesis_runtime.h)
- [runner/main.c](runner/main.c)
- [tests/runtime/run_legacy_state_failure.py](tests/runtime/run_legacy_state_failure.py)
- [tests/runtime/run_vdp_render_diff.py](tests/runtime/run_vdp_render_diff.py)
- [tests/runtime/vdp_render_diff_test.c](tests/runtime/vdp_render_diff_test.c)
- [tests/runtime/vdp_sprite_limit_test.c](tests/runtime/vdp_sprite_limit_test.c)
- [tools/paired_benchmark.py](tools/paired_benchmark.py)

</details>



## Purpose and Scope

This wiki page defines codebase-specific terms, architectural concepts, runtime primitives, and toolchain configurations used throughout `segagenesisrecomp`. Each entry provides a technical definition, explains its implementation role and data flow, and lists the primary code entities and file pointers associated with it.

---

## Core Runtime and Recompiler Terms

### Dispatch Miss
* **Definition**: Occurs when execution in recompiled native code attempts to jump to a guest PC address that lacks a generated native translation function. 
* **Implementation**: When an indirect jump or unmapped call occurs, the engine falls back to the Tier-3 interpreter or logs the event via `genesis_log_dispatch_miss` [runner/include/genesis_runtime.h:110-110](). Miss addresses are tracked in unique buffers (`g_miss_unique_addrs`) [runner/glue.c:153-153]() and can be written out to evidence files via `genesis_write_dispatch_miss_evidence` [runner/include/genesis_runtime.h:114-114]().
* **Sources**: [runner/glue.c:149-155](), [runner/include/genesis_runtime.h:110-114]()

### Tail Dispatch
* **Definition**: An optimization strategy for function-to-function jumps and branches that cross recompiled split-function boundaries, bypassing the host C stack.
* **Implementation**: Instead of nested C `call` instructions, tail jumps are managed via generated binary-search dispatchers or trampoline helpers like `recomp_tail_call` and `recomp_call_func` [runner/include/genesis_runtime.h:89-91](). Tail dispatch frames are tracked on the game fiber stack through `recomp_tail_frame_get` and `recomp_tail_frame_set` [runner/include/genesis_runtime.h:98-99]().
* **Sources**: [docs/PERFORMANCE.md:97-125](), [runner/include/genesis_runtime.h:85-101]()

### Game Fiber
* **Definition**: A lightweight cooperative execution thread (`minicoro` or platform fiber) that encapsulates the guest M68K CPU context, stack, and recompiler state independently of the host's OS thread.
* **Implementation**: Allows the runner to suspend execution cleanly at VBlank boundaries (`glue_yield_for_vblank`) [runner/include/genesis_runtime.h:123-123]() or interrupt polls without losing the guest register or tail-dispatch state.
* **Sources**: [runner/glue.c:17-19](), [runner/include/genesis_runtime.h:123-125]()

### Execution Floor (Tier-3 Interpreter)
* **Definition**: The clean-room M68K interpreter (`m68k_interp`) that serves as the runtime correctness fallback.
* **Implementation**: When native execution hits an uncompiled stub, trap vector, or dispatch miss, the floor executes the instructions interpreting guest semantics precisely. It is cross-checked against generated native code via differential co-simulation (`cosim.h`) [runner/main.c:35-35]().
* **Sources**: [runner/glue.c:24-28](), [runner/include/genesis_runtime.h:116-120]()

### Widescreen Arming
* **Definition**: The runtime configuration state that enables 16:9 widescreen presentation extensions by adjusting object culling, tile loading, and plane scroll limits.
* **Implementation**: Managed by the runner frontend (`main.c`) and read by generated C code via `g_ws_margin` [runner/include/genesis_runtime.h:46-48](). User requests are toggled via runner commands (`runner_ws_set_user`) [runner/cmd_server.c:68-68]().
* **Sources**: [runner/main.c:71-71](), [runner/include/genesis_runtime.h:46-48](), [runner/cmd_server.c:68-68]()

```mermaid
Title: "RuntimeExecutionAndFloorFallback"
graph TD
    A["NativeRecompiledCode"] -->|JumpOrCall| B{"AddressValid?"}
    B -->|Yes| C["DirectExecutionOrTailDispatch"]
    B -->|No| D["DispatchMiss"]
    D --> E["genesis_log_dispatch_miss"]
    D --> F["Tier3InterpreterFloor"]
    F --> G["m68k_interp_step"]
    G --> H["CosimValidationCheck"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [runner/glue.c:24-28](), [runner/include/genesis_runtime.h:83-120]()

---

## Sega CD and Explicit-PC Architecture Terms

### Step Module
* **Definition**: An explicit-PC compilation unit used by Sega CD native programs (`M68kStepModule`) where functions are structured as discrete steps rather than monolithic translations.
* **Implementation**: Supplied as arrays of modules (`main_modules`, `sub_modules`) to the Sega CD native machine specification (`SegaCDNativeProgram`) [runner/cd/machine.h:10-13]().
* **Sources**: [runner/cd/segacd_coordinator.h:40-41](), [runner/cd/machine.h:10-13]()

### Native Catalog
* **Definition**: An indexed lookup structure (`SegaCDCatalogLookup` / `SegaCDCatalogIndex`) that maps guest PC addresses to compiled step modules across the dual-68000 Sega CD execution space.
* **Implementation**: Accelerates address resolution for Main and Sub CPUs in `SegaCDCoordinator` without requiring linear scans over all compiled functions.
* **Sources**: [runner/cd/segacd_coordinator.h:66-68]()

### Coordinator
* **Definition**: The deterministic, explicit-PC dual-68000 timing and bus coordinator (`SegaCDCoordinator`) [runner/cd/segacd_coordinator.h:9-25]().
* **Implementation**: Manages timeline synchronization between the Main 68000, Sub 68000, and hardware devices (CDD, CDC, RF5c164 PCM, and graphics ASICs) without relying on host OS clocks [runner/cd/segacd_coordinator.h:25-70]().
* **Sources**: [runner/cd/segacd_coordinator.h:1-70](), [runner/cd/segacd_coordinator.c:8-36]()

### Deferred Raster
* **Definition**: A video rendering optimization mode (`segacd_machine_defer_video`) [runner/cd/machine.h:53-53]() where scanline pixels are captured into lightweight packets (`GVDPRasterRow`) during execution and composed later.
* **Implementation**: Separates VDP state capture from pixel generation, ensuring that raster palette and scroll changes are resolved accurately during final presentation without advancing device clocks prematurely.
* **Sources**: [runner/cd/machine.h:47-60](), [tests/runtime/vdp_render_diff_test.c:150-168]()

### SGCD
* **Definition**: The internal Sega CD container and disc image descriptor format used for mounting disc tracks, sectors, and CDDA streams.
* **Implementation**: Parsed and validated by media-handling routines before being passed to `segacd_coordinator_media` [runner/cd/segacd_coordinator.h:101-103]().
* **Sources**: [runner/cd/segacd_coordinator.h:101-103]()

```mermaid
Title: "SegaCDCoordinatorAndMachineDataFlow"
graph TD
    A["SegaCDMachine"] --> B["SegaCDCoordinator"]
    B -->|MainCPU| C["M68kStepContextMain"]
    B -->|SubCPU| D["M68kStepContextSub"]
    B --> E["SegaCDDevices"]
    E --> F["CDDController"]
    E --> G["CDCDataController"]
    E --> H["RF5c164PCM"]
    A --> I["GVDPVideoDevice"]
    I -->|DeferredRaster| J["GVDPRasterRowPacket"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [runner/cd/segacd_coordinator.h:25-70](), [runner/cd/machine.h:15-30]()

---

## Tooling, Testing and Validation Terms

### Paired Benchmark
* **Definition**: A rigorous performance measurement protocol and script (`tools/paired_benchmark.py`) that executes balanced A/B binary runs under CPU affinity pinning and strict variance gates [tools/paired_benchmark.py:2-6]().
* **Implementation**: Enforces core assignment, priority classes, and order-reversed pair comparisons to eliminate timing noise during engine optimization burn-downs [tools/paired_benchmark.py:25-185]().
* **Sources**: [docs/PERFORMANCE.md:8-40](), [tools/paired_benchmark.py:1-191]()

### Cosim Checkpoint
* **Definition**: A differential co-simulation verification point where native recompiled execution state is directly compared against an oracle simulator (`GENESIS_COSIM`) to detect register or memory divergence.
* **Implementation**: Configured via runner hooks (`cosim.h`) [runner/main.c:35-35]() to dump state hashes (`state_fnv1a64`) and validate execution streams.
* **Sources**: [runner/main.c:35-35](), [tools/paired_benchmark.py:22-22]()

### Quickstate
* **Definition**: The serialization and deserialization mechanism for runner state snapshots (`runner_save_state_file` / `runner_load_state_file`) [runner/cmd_server.c:65-66]() supporting instantaneous saving, loading, and rewind buffer management.
* **Implementation**: Captures CPU registers, RAM, VRAM, and device state into versioned state files or ring buffers.
* **Sources**: [runner/cmd_server.c:65-66]()