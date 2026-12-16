<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/360tools · page 5 Runtime Debugging & Performance · fetched 2026-11-16 -->

# Runtime Debugging & Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/runtime-debugging.md](docs/runtime-debugging.md)

</details>



This page provides a high-level overview of diagnosing Xbox 360 titles that successfully build into native x86-64 binaries via ReXGlue v0.8.0 but misbehave, fault, or crash at runtime. Runtime debugging addresses the complex per-title phase where guest code execution begins encountering unhandled exceptions, invalid function pointers, or missing environment resources [docs/runtime-debugging.md:1-5](). 

For comprehensive technical breakdowns, see the following child pages:
- [Crash Diagnostics (crash_diag.cpp)](#5.1) — Low-priority VEH install, access-violation classification, dbghelp symbolized stack walks, `crash_diag.log`, `RelWithDebInfo` requirement, guest-base address math.
- [Tolerances & Root-Cause Workflow](#5.2) — `--protect_zero=false`, dispatch tolerance, VFS/`NtCreateFile` failures, missing stubs, bad function boundaries; avoiding symptom-chasing.
- [Speed / Timing Fixes](#5.3) — `docs/speed-fix.md`: guest timebase pacing and frame/speed issues in recompiled titles.

---

## 5.1 Crash Diagnostics (`crash_diag.cpp`)

When a recompiled executable terminates abruptly with an unhandled `0xC0000005` Access Violation and an empty log, standard runtime vector exception handling (VEH) typically only handles specific guest-memory fixups, leaving unhandled faults silent [docs/runtime-debugging.md:7-11](). To capture actionable data, developers drop [`templates/overlay/debug/crash_diag.cpp`]() into the project, build under **RelWithDebInfo**, and generate a symbolized stack walk [docs/runtime-debugging.md:11-15]().

Guest addresses are evaluated against the host base address where host `0x100000000` maps to guest `0x0` [docs/runtime-debugging.md:17-17](). A fault at `base + 0` points to a guest NULL dereference, whereas a fault at `base + <guest addr>` indicates a computed bad pointer pointing directly to generated function frames (`sub_XXXXXXXX`) [docs/runtime-debugging.md:17-21]().

```mermaid
graph TD
    A["AccessViolation"] --> B["CrashDiagVEH"]
    B --> C["CheckRelWithDebInfo"]
    C --> D["DbgHelpSymbolWalk"]
    D --> E["OutputCrashDiagLog"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 5.1: Crash Diagnostics Workflow via `crash_diag.cpp` and DbgHelp.*

Sources: `docs/runtime-debugging.md:7-22`

For deep-dive instructions on configuring `crash_diag.cpp`, setting up `RelWithDebInfo`, and interpreting stack traces, see [Crash Diagnostics (crash_diag.cpp)](#5.1).

---

## 5.2 Tolerances & Root-Cause Workflow

Runtime faults often stem from environment mismatches rather than intrinsic recompilation bugs. Developers can apply blunt tolerances—such as running with `--protect_zero=false` to map the zero page so null reads return `0`, or integrating [`templates/overlay/src/dispatch_tolerance.cpp`]() combined with `/force:multiple` to safely no-op invalid indirect calls instead of fataling—to push execution further [docs/runtime-debugging.md:27-31]().

However, relying entirely on tolerances leads to symptom-chasing [docs/runtime-debugging.md:29-34](). True root-cause analysis requires tracing back to the first upstream failure, which typically manifests as a missing kernel/XAM stub, a failed VFS file or device open (`NtCreateFile FAILED`), or a mis-detected function boundary requiring an `[entrypoint.functions]` hint [docs/runtime-debugging.md:36-49]().

```mermaid
graph TD
    A["RuntimeFault"] --> B{"ApplyTolerances"}
    B -->|"--protect_zero=false"| C["BypassNullRead"]
    B -->|"`dispatch_tolerance.cpp`"| D["NoopInvalidCall"]
    C --> E["IdentifyRootCause"]
    D --> E
    E --> F["MissingStubOrVFSOpen"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 5.2: Tolerance Bypass vs Root-Cause Traceback Model.*

Sources: `docs/runtime-debugging.md:23-53`

For detailed guidance on root-cause workflows, VFS error handling, and avoiding symptom-chasing traps, see [Tolerances & Root-Cause Workflow](#5.2).

---

## 5.3 Speed / Timing Fixes

Beyond memory faults and missing stubs, recompiled titles frequently exhibit timing irregularities due to differences between Xbox 360 Xenon hardware clocks and native host execution speeds. Guest timebase pacing controls how game loops synchronize with frame rates, affecting physics simulation and audio/video synchronization [docs/runtime-debugging.md:1-5]().

```mermaid
graph TD
    A["RecompiledTitleBoot"] --> B["GuestTimebasePacing"]
    B --> C["HostExecutionSync"]
    C --> D["FrameRateAdjustment"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
```
*Figure 5.3: Timing and Timebase Pacing Architecture.*

Sources: `docs/runtime-debugging.md:1-5`

For specific configuration adjustments, timebase scaling parameters, and remediation strategies for speed/timing defects, see [Speed / Timing Fixes](#5.3).

---

