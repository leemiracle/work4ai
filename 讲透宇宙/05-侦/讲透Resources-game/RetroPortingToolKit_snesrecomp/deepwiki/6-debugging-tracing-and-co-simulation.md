<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/snesrecomp · page 6 Debugging, Tracing and Co-simulation · fetched 2026-11-16 -->

# Debugging, Tracing and Co-simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/TRIPWIRES.md](docs/TRIPWIRES.md)
- [runner/src/cpu_trace.c](runner/src/cpu_trace.c)
- [runner/src/cpu_trace.h](runner/src/cpu_trace.h)
- [runner/src/debug_server.c](runner/src/debug_server.c)
- [runner/src/debug_server.h](runner/src/debug_server.h)

</details>



## Purpose and Scope

This wiki page covers the observability, debugging, tracing, and co-simulation infrastructure provided by `snesrecomp`. These systems are designed to detect and diagnose divergences between recompiled code and reference emulators (`snesref`), inspect runtime state in real-time, and catch static analysis or lowering bugs before they cause visual or functional corruption.

Because this is a PARENT page, it provides a high-level architectural overview of the debugging sub-systems. Detailed information on specific tooling, protocols, and harness configurations can be found in the child pages linked below.

```
+-----------------------------------------------------------------+
|                  Debugging and Observability                    |
+-----------------------------------------------------------------+
         |                          |                      |
         v                          v                      v
+------------------+      +------------------+    +------------------+
| Debug Server &   |      | Co-Simulation    |    | Diagnostic       |
| CPU Trace Rings  |      | Against Emulator |    | Scripts & Lua    |
| (Section 6.1)    |      | (Section 6.2)    |    | Bridge           |
+------------------+      +------------------+    +    (Section 6.3) |
                                                  +------------------+
```

## Sub-Topics and Child Pages

- **[Debug Server and CPU Trace Rings](#6.1)** — Covers the embedded TCP debug server (`runner/src/debug_server.c`), ring buffers for backward-tracing (`runner/src/cpu_trace.c`, `runner/src/cpu_trace.h`), watchpoints, tripwires (`docs/TRIPWIRES.md`), and M/X verifiers.
- **[Co-simulation Against a Reference Emulator](#6.2)** — Covers `cosim/` harnesses, `snesref` frontends, trace and align diff scripts, LLE scheduler co-simulation, and cycle watches.
- **[Diagnostic Scripts and Lua Bridge](#6.3)** — Covers `tools/sneslib` commands, `wram_diff`/`align_scan`, Lua TCP bridges, `_triage` scripts, and performance benchmarking.

Sources: 
- `runner/src/debug_server.c`
- `runner/src/cpu_trace.c`
- `runner/src/cpu_trace.h`
- `docs/TRIPWIRES.md`

## Observability Architecture Overview

The observability framework is structured around several layers, gating heavy diagnostic machinery behind build flags like `SNESRECOMP_TRACE` and `SNESRECOMP_REVERSE_DEBUG` [runner/src/debug_server.h:1-28] so that production builds experience zero overhead.

```mermaid
graph TD
    A["Game Execution Main Loop"] --> B["cpu_trace_block"]
    B --> C["CpuTraceEvent Ring Buffer"]
    A --> D["RecompStackPush / Pop"]
    D --> E["Boundary Auditor Ring"]
    A --> F["WRAM / VRAM / OAM Writes"]
    F --> G["Watchpoints & Trace Logs"]
    
    H["Background TCP Server"] -->|Line-based JSON Commands| I["debug_server.c"]
    I -->|Reads/Armes| C
    I -->|Queries| E
    I -->|Exposes| J["Tripwires & Registers"]

    subgraph "Observability Core"
        C
        E
        G
        J
    end

    Sources: runner/src/debug_server.c, runner/src/cpu_trace.c, runner/src/cpu_trace.h
```

### 1. TCP Debug Server
The debug server runs on a background thread (`runner/src/debug_server.c`), accepting line-based text commands (`\n` terminated) over TCP and returning JSON-formatted responses [runner/src/debug_server.c:3-10]. It exposes mechanisms for pausing, stepping, examining registers, setting watchpoints, and pulling frames or trace histories without locking up the game engine.

### 2. Backward-Watcher CPU Trace Rings
`runner/src/cpu_trace.c` and `runner/src/cpu_trace.h` implement heavy ring buffers (`CpuTraceEvent` and `CpuDbpbEvent`) that record basic-block entries, register states, stack operations, and bank register changes (`DB`, `PB`) [runner/src/cpu_trace.c:14-18, runner/src/cpu_trace.h:40-71]. This provides reverse-visibility: when a crash or poison event occurs, debuggers can inspect the exact instruction path leading up to the failure.

### 3. Runtime Tripwires
Always-on runtime tripwires (documented in `docs/TRIPWIRES.md`) validate static recompiler assumptions against live execution. These include:
- **M/X Claim Verifier**: Catches mismatches between the recompiler's static `(m, x)` claims and runtime `cpu->m_flag`/`cpu->x_flag` [docs/TRIPWIRES.md:18-21].
- **Async M/X Flag Write Tripwire**: Detects unexpected flag mutations outside of standard instruction paths (`SEP`, `REP`, `RTI`, etc.) [docs/TRIPWIRES.md:39-44].
- **Stack-Drift and Off-Rails Detectors**: Track pointer imbalances and invalid memory references, freezing buffers upon the first trip to prevent log flooding [docs/TRIPWIRES.md:72-108].

Sources:
- `runner/src/debug_server.c`
- `runner/src/cpu_trace.c`
- `runner/src/cpu_trace.h`
- `docs/TRIPWIRES.md`

---

