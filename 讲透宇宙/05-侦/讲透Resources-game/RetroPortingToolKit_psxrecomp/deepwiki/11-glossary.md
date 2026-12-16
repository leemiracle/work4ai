<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 11 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/LOCAL_CODEGEN_SDK.md](docs/LOCAL_CODEGEN_SDK.md)
- [docs/MOD_PACKAGES.md](docs/MOD_PACKAGES.md)
- [docs/RECURSION_BUG.md](docs/RECURSION_BUG.md)
- [docs/ROLLBACK_MOTK_HOOKUP.md](docs/ROLLBACK_MOTK_HOOKUP.md)
- [generated/SCPH1001_dispatch.c](generated/SCPH1001_dispatch.c)
- [generated/SCPH1001_full.c](generated/SCPH1001_full.c)
- [host/psxrecomp_codegen_host.c](host/psxrecomp_codegen_host.c)
- [psxrecomp_cli.py](psxrecomp_cli.py)
- [recompiler/seeds/phase2_ghidra_seeds.json](recompiler/seeds/phase2_ghidra_seeds.json)
- [recompiler/src/full_function_emitter.cpp](recompiler/src/full_function_emitter.cpp)
- [recompiler/src/strict_translator.cpp](recompiler/src/strict_translator.cpp)
- [recompiler/tests/test_overlay_shim_compile.py](recompiler/tests/test_overlay_shim_compile.py)
- [recompiler/tests/ws_cull_screen_x_hi_codegen_test.cpp](recompiler/tests/ws_cull_screen_x_hi_codegen_test.cpp)
- [runtime/codegen_hash_sources.cmake](runtime/codegen_hash_sources.cmake)
- [runtime/include/cpu_state.h](runtime/include/cpu_state.h)
- [runtime/include/debug_server.h](runtime/include/debug_server.h)
- [runtime/include/interrupts.h](runtime/include/interrupts.h)
- [runtime/include/mod_packages.h](runtime/include/mod_packages.h)
- [runtime/include/mod_runtime.h](runtime/include/mod_runtime.h)
- [runtime/include/overlay_api.h](runtime/include/overlay_api.h)
- [runtime/include/overlay_dispatch_preamble.c.inc](runtime/include/overlay_dispatch_preamble.c.inc)
- [runtime/include/pgxp.h](runtime/include/pgxp.h)
- [runtime/include/psx_lobby_client.h](runtime/include/psx_lobby_client.h)
- [runtime/include/psx_netplay.h](runtime/include/psx_netplay.h)
- [runtime/include/psx_netplay_rb.h](runtime/include/psx_netplay_rb.h)
- [runtime/include/sio.h](runtime/include/sio.h)
- [runtime/include/ws_cull_edge.h](runtime/include/ws_cull_edge.h)
- [runtime/src/crash_trace.c](runtime/src/crash_trace.c)
- [runtime/src/freeze_heartbeat.c](runtime/src/freeze_heartbeat.c)
- [runtime/src/gte.cpp](runtime/src/gte.cpp)
- [runtime/src/interrupts.c](runtime/src/interrupts.c)
- [runtime/src/memory.c](runtime/src/memory.c)
- [runtime/src/mod_packages.cpp](runtime/src/mod_packages.cpp)
- [runtime/src/mod_runtime.cpp](runtime/src/mod_runtime.cpp)
- [runtime/src/overlay_loader.c](runtime/src/overlay_loader.c)
- [runtime/src/pgxp.cpp](runtime/src/pgxp.cpp)
- [runtime/src/psx_lobby_client.c](runtime/src/psx_lobby_client.c)
- [runtime/src/psx_netplay.c](runtime/src/psx_netplay.c)
- [runtime/src/psx_netplay_rb.c](runtime/src/psx_netplay_rb.c)
- [runtime/src/psx_netplay_sched.c](runtime/src/psx_netplay_sched.c)
- [runtime/src/sio.c](runtime/src/sio.c)
- [runtime/src/traps.c](runtime/src/traps.c)
- [runtime/tests/test_gte_register_access.cpp](runtime/tests/test_gte_register_access.cpp)
- [runtime/tests/test_mod_packages.cpp](runtime/tests/test_mod_packages.cpp)
- [runtime/tests/test_mod_runtime.cpp](runtime/tests/test_mod_runtime.cpp)
- [runtime/tests/test_pgxp.cpp](runtime/tests/test_pgxp.cpp)
- [tools/prepare_disc.py](tools/prepare_disc.py)
- [tools/psx_chd.py](tools/psx_chd.py)
- [tools/sdk_progress.py](tools/sdk_progress.py)
- [tools/tests/test_overlay_widescreen_callbacks.py](tools/tests/test_overlay_widescreen_callbacks.py)
- [tools/tests/test_psx_chd.py](tools/tests/test_psx_chd.py)
- [tools/toolchain_pack.py](tools/toolchain_pack.py)

</details>



This page provides definitions of codebase-specific terms, architectural concepts, data structures, and runtime subsystems used across the `psxrecomp` repository (`https://github.com/RetroPortingToolKit/psxrecomp`). Every term includes direct code pointers to its implementation files and functions.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Concepts"]
        Emitters["Static Emitters"]
        OverlayShard["Overlay Shard (.dll/.so)"]
        RangesManifest[".ranges Manifest"]
        CandidateStruct["Candidate Record"]
        ValGen["Validation Generation (val_gen)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        FFE["FullFunctionEmitter (recompiler/src/full_function_emitter.cpp)"]
        OL["overlay_loader.c (runtime/src/overlay_loader.c)"]
        Cand["Candidate (runtime/src/overlay_loader.c:71-93)"]
        Val["val_gen field (runtime/src/overlay_loader.c:81)"]
    end

    Emitters --> FFE
    OverlayShard --> OL
    RangesManifest --> OL
    CandidateStruct --> Cand
    ValGen --> Val

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:1px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:1px
```
Sources: `recompiler/src/full_function_emitter.cpp:1-55`, `runtime/src/overlay_loader.c:38-93`

```mermaid
graph TD
    subgraph RuntimeNLP ["Runtime & Netplay Concepts"]
        DirtyInterp["Dirty-RAM Interpreter"]
        TCBSched["TCB Scheduler"]
        RFE["RFE Exception Escape"]
        RollbackEp["Rollback Episode"]
        HashConf["Hash Confirm"]
    end

    subgraph RuntimeCode ["Code Entity Space"]
        DRI["dirty_ram_interp.h / memory.c"]
        TS["g_scheduler_jmpbuf (runtime/src/traps.c:40-41)"]
        IE["psx_exception_longjmp (runtime/src/interrupts.c:23-25)"]
        RB["psx_netplay_rb.h / psx_netplay.c"]
        HC["netplay_hash_confirm.h (runtime/src/psx_netplay.c:36)"]
    end

    DirtyInterp --> DRI
    TCBSched --> TS
    RFE --> IE
    RollbackEp --> RB
    HashConf --> HC

    style RuntimeNLP fill:none,stroke:#000,stroke-width:1px
    style RuntimeCode fill:none,stroke:#000,stroke-width:1px
```
Sources: `runtime/src/memory.c:25-26`, `runtime/src/traps.c:32-41`, `runtime/src/interrupts.c:12-26`, `runtime/src/psx_netplay.c:32-53`

---

## Architectural & Recompiler Terms

### alpha_q16
A 16-bit fixed-point representation format used in graphics and geometry routines to handle sub-pixel precision and interpolation weights without floating-point overhead in emulated pipelines.
Sources: `runtime/src/gte.cpp:30-80`

### cache_tag
An identification tag associated with cached build outputs, AOT overlay artifacts, or toolchain binary packages to verify compatibility before loading.
Sources: `host/psxrecomp_codegen_host.c:35-38`, `tools/toolchain_pack.py:35-42`

### candidate
A `Candidate` struct (`runtime/src/overlay_loader.c:71-93`) representing a compiled overlay shard variant mapped to a physical execution address and segment key. Because different overlays can load at the same RAM address, each PC maps to a chain of candidates.
Sources: `runtime/src/overlay_loader.c:53-93`

### codegen flavor
A specific configuration variant or compilation profile used during static MIPS-to-C translation (e.g., standard faithful timing vs. block-up-front cycle accounting).
Sources: `recompiler/src/full_function_emitter.cpp:25-33`, `runtime/codegen_hash_sources.cmake:1-15`

### dispatch continuation
A secondary entry point or label within a recompiled function (`recompiler/src/full_function_emitter.cpp:77-80`) used by computed jumps, jump tables, or overlay return paths to resume execution without restarting a basic block.
Sources: `recompiler/src/full_function_emitter.cpp:77-80`, `runtime/src/overlay_loader.c:59-62`

### emitters
Offline recompiler tools and C code generators (`FullFunctionEmitter` in `recompiler/src/full_function_emitter.cpp:44-55` and `code_generator.cpp`) that translate raw PlayStation MIPS binaries into optimized, native C functions.
Sources: `recompiler/src/full_function_emitter.cpp:1-55`, `recompiler/src/strict_translator.cpp:1-20`

### HiW mode
High-resolution windowed tiling mode used by the OpenGL and Vulkan renderers to scale internal VRAM render targets while preserving pixel accuracy and aspect ratios.
Sources: `host/psxrecomp_codegen_host.c:50-55`, `runtime/src/mod_runtime.cpp:48-52`

### kernel bless
The initialization procedure in `memory.c` (`runtime/src/memory.c:97-111`) where trusted kernel memory regions, exception vectors, or Expansion 1 mod memory apertures are registered and marked as valid execution or allocation spaces.
Sources: `runtime/src/memory.c:97-111`

### mask bit
A control bit in the GPU rendering pipeline (often stored in the high bit of VRAM color values or stencil buffers) used to dictate semi-transparency and drawing masks.
Sources: `runtime/src/memory.c:30-31`, `runtime/src/mod_runtime.cpp:51-52`

### native-wide
A visual enhancement mode that extends rendering boundaries beyond the standard 4:3 PlayStation aspect ratio, driving widescreen culling hooks (`ws_cull_edge`) and HUD adjustments.
Sources: `runtime/src/mod_runtime.cpp:50-52`, `runtime/include/ws_cull_edge.h:1-15`

### NCLIP
Normal clipping routine (`runtime/src/gte.cpp:6-7`) executed by the Geometry Transformation Engine to compute polygon face directions and perform backface culling.
Sources: `runtime/src/gte.cpp:6-7`, `runtime/src/gte_nclip_stats.h:1-10`

### .ranges manifest
A tight code byte-range file (emitted beside each overlay DLL as `{base}_{crc}.ranges`) containing the exact function byte offsets produced during the recompiler's per-function walk. It replaces region flags to eliminate false invalidations caused by interleaved data.
Sources: `runtime/src/overlay_loader.c:41-52`

### overlay shard
A compiled native shared library (`.dll` on Windows, `.so` on POSIX) produced via AOT extraction or runtime capture (`runtime/src/overlay_loader.c:31-36`) that implements recompiled guest code blocks.
Sources: `runtime/src/overlay_loader.c:31-93`, `runtime/include/overlay_api.h:1-20`

### PS-X EXE
The standard PlayStation executable binary format parsed during program analysis (`recompiler/seeds/phase2_ghidra_seeds.json`), containing load addresses, entry points, and BSS size parameters.
Sources: `recompiler/seeds/phase2_ghidra_seeds.json:1-15`

### segment-aware code
Code generation variants compiled to run at specific memory segment aliases (`docs/SEGMENT_AWARE_CODE.md §5.4`, `recompiler/src/full_function_emitter.cpp:113-121`), ensuring PCs, jump targets, and store addresses correctly preserve the segment's upper bits.
Sources: `recompiler/src/full_function_emitter.cpp:113-121`

### setup host
The initialization wizard and compilation runner (`host/psxrecomp_codegen_host.c:1-4`) responsible for setting up local project configurations, verifying toolchain paths, and orchestrating initial code generation.
Sources: `host/psxrecomp_codegen_host.c:1-68`

### val_gen
The `val_gen` field in a `Candidate` struct (`runtime/src/overlay_loader.c:81`), representing the page-generation sum when an overlay entry was last validated or invalidated against dirty RAM state.
Sources: `runtime/src/overlay_loader.c:71-93`

---

## Runtime, Memory & Interruption Terms

### dirty-RAM interpreter
The fallback MIPS interpreter (`dirty_ram_interp.h`, `runtime/src/memory.c:25`) used to execute code modified at runtime (self-modifying code or uncompiled overlay regions) or during shadow verification passes.
Sources: `runtime/src/memory.c:25`, `runtime/src/overlay_loader.c:87-90`

### fntrace
The function-tracing infrastructure (`runtime/src/memory.c:15`, `runtime/src/mod_runtime.cpp:55`) used to monitor function entries, track game startup states, and record execution profiles.
Sources: `runtime/src/memory.c:15`, `runtime/src/mod_runtime.cpp:55-56`

### parity trace
A debugging and validation facility (`runtime/src/traps.c:20-25`) that records and compares control-flow execution traces between the recompiled runtime and a reference oracle.
Sources: `runtime/src/traps.c:20-25`

### render pass
A host-timed rendering unit managed by `render_pass.h` and `render_pass_plan.h` (`runtime/src/memory.c:30-31`) that sequences GPU command batching, VRAM readbacks, and frame presentation.
Sources: `runtime/src/memory.c:30-31`, `runtime/src/mod_runtime.cpp:10`

### RFE escape
ReturnFromException mechanism (`runtime/src/interrupts.c:12-26`) that uses `setjmp`/`longjmp` (`runtime/src/traps.c:17`) to immediately unwind nested exception handler call trees back to the interrupted guest context.
Sources: `runtime/src/interrupts.c:12-26`, `runtime/src/traps.c:27-30`

### SBI companion
SubChannel Index file companion parser (`psxrecomp_cli.py:36`, `tools/disc_companion.py`) used alongside disc image dumps (such as `.bin`/`.cue` or `.chd`) to verify track layouts and subchannel data.
Sources: `psxrecomp_cli.py:36-40`, `tools/disc_companion.py:1-20`

### TCB scheduler
Task Control Block scheduler scaffolding (`runtime/src/traps.c:32-41`, `runtime/src/psx_scheduler.h`) designed to manage cooperative or preemptive guest threads via structured scheduling escapes.
Sources: `runtime/src/traps.c:32-41`, `runtime/include/psx_scheduler.h:1-15`

---

## Networking, Mods & Multiplayer Terms

### channels
Release channels (e.g., stable, beta, nightly) configured within mod catalogs and packaging pipelines (`runtime/src/mod_runtime.cpp:64-94`, `docs/MOD_PACKAGES.md`) to govern update distribution.
Sources: `runtime/src/mod_runtime.cpp:64-94`, `docs/MOD_PACKAGES.md:1-25`

### hash confirm
A netplay state verification protocol (`runtime/src/psx_netplay.c:36`, `netplay_hash_confirm.h`) that exchanges cryptographic digests of emulated system state at periodic frame intervals to detect core divergence.
Sources: `runtime/src/psx_netplay.c:32-53`, `runtime/src/netplay_hash_confirm.h:1-15`

### ModResolution
The resolution plan data structure (`RuntimeMods::plan` in `runtime/src/mod_runtime.cpp:73`, `mod_packages.h`) that evaluates installed mod manifests, resolves dependencies, and configures active plugin hooks.
Sources: `runtime/src/mod_runtime.cpp:64-94`, `runtime/include/mod_packages.h:1-25`

### rollback episode
A bounded execution segment within netplay rollback netcode (`runtime/src/psx_netplay.c:39`, `psx_netplay_rb.h`) where historical states and inputs are replayed following a desync or late packet arrival.
Sources: `runtime/src/psx_netplay.c:32-53`, `runtime/include/psx_netplay_rb.h:1-15`

### sparse fields
Flexible, optional fields in mod package manifests (`docs/MOD_PACKAGES.md`) that allow metadata entries to be omitted without breaking schema validation.
Sources: `docs/MOD_PACKAGES.md:1-30`, `runtime/src/mod_packages.cpp:1-50`

### tip hold
An input state hold or prediction mechanism utilized during netplay synchronization to maintain stable controller polling when peer packet delivery is delayed.
Sources: `runtime/src/psx_netplay.c:198-210`, `runtime/include/recomp_net/input_contract.h:1-15`

---
Sources: `runtime/src/overlay_loader.c:1-147`, `runtime/src/memory.c:1-178`, `host/psxrecomp_codegen_host.c:1-202`, `runtime/src/interrupts.c:1-143`, `recompiler/src/full_function_emitter.cpp:1-162`, `runtime/src/sio.c:1-154`, `runtime/src/psx_netplay.c:1-205`, `runtime/src/gte.cpp:1-154`, `runtime/src/mod_runtime.cpp:1-185`, `runtime/src/psx_lobby_client.c:1-158`, `psxrecomp_cli.py:1-186`, `runtime/src/traps.c:1-154`