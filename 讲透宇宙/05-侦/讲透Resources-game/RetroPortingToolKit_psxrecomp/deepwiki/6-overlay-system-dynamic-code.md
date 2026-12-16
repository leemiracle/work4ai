<!-- source: DeepWiki mcp.deepwiki.com · repo RetroPortingToolKit/psxrecomp · page 6 Overlay System (Dynamic Code) · fetched 2026-11-16 -->

# 6 Overlay System (Dynamic Code)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/AOT_OVERLAY_PLAN.md](docs/AOT_OVERLAY_PLAN.md)
- [docs/COMPILING_OVERLAYS.md](docs/COMPILING_OVERLAYS.md)
- [recompiler/tests/test_aot_base_recovery.py](recompiler/tests/test_aot_base_recovery.py)
- [recompiler/tests/test_aot_overlay_discovery.py](recompiler/tests/test_aot_overlay_discovery.py)
- [recompiler/tests/test_overlay_shim_compile.py](recompiler/tests/test_overlay_shim_compile.py)
- [recompiler/tests/ws_cull_screen_x_hi_codegen_test.cpp](recompiler/tests/ws_cull_screen_x_hi_codegen_test.cpp)
- [runtime/codegen_hash_sources.cmake](runtime/codegen_hash_sources.cmake)
- [runtime/include/overlay_api.h](runtime/include/overlay_api.h)
- [runtime/include/overlay_dispatch_preamble.c.inc](runtime/include/overlay_dispatch_preamble.c.inc)
- [runtime/include/ws_cull_edge.h](runtime/include/ws_cull_edge.h)
- [runtime/src/overlay_loader.c](runtime/src/overlay_loader.c)
- [tools/aot_overlay_spike/README.md](tools/aot_overlay_spike/README.md)
- [tools/aot_overlay_spike/coverage_report.py](tools/aot_overlay_spike/coverage_report.py)
- [tools/aot_overlay_spike/extract_generic.py](tools/aot_overlay_spike/extract_generic.py)
- [tools/aot_overlay_spike/test_coverage_report.py](tools/aot_overlay_spike/test_coverage_report.py)
- [tools/compile_overlays.py](tools/compile_overlays.py)
- [tools/enrich_overlay_captures.py](tools/enrich_overlay_captures.py)
- [tools/tests/test_enrich_overlay_captures.py](tools/tests/test_enrich_overlay_captures.py)
- [tools/tests/test_overlay_widescreen_callbacks.py](tools/tests/test_overlay_widescreen_callbacks.py)
- [tools/tests/test_static_fragment_variant_keys.py](tools/tests/test_static_fragment_variant_keys.py)

</details>



The Overlay System in psxrecomp manages PlayStation 1 code that is not statically known at build time but instead is loaded into RAM dynamically at runtime. This includes *overlays* — self-contained chunks of game code streamed from disc that overwrite RAM regions during play. Because the static MIPS-to-C recompiler cannot process these overlays ahead of time (since the code is unknown or mutable when the offline recompiler runs), the runtime must handle their execution specially.

This section provides a high-level overview of the overlay system architecture: how runtime overlays written to RAM are captured, analyzed, extracted, compiled into native code shards, and loaded with rigorous validation. It links to detailed child pages covering each part of the pipeline. This layered approach enables a smooth transition from slow interpreter fallback code for unknown overlays to fully native execution of compiled overlay shards with safe dispatch and update mechanisms.

---

## 6.1 Purpose and Scope

Overlay code is inherently dynamic: overlay chunks are loaded from disc into RAM during gameplay, overwriting prior code and data ranges. The runtime must therefore:

- Capture the full contents and observed execution PCs of runtime overlays as they load,
- Extract trustworthy overlay "function" boundaries and metadata,
- Compile embedded shards of native code ahead-of-time (AOT) or on-demand,
- Provide an ABI boundary for shards to safely call back into the runtime,
- Validate and dispatch dynamically so the correct native overlay executes per the current RAM contents,
- Revert to interpreted code or recompile if overlay RAM contents change.

The runtime overlay loader manages **multi-candidate dispatch** keyed by physical RAM address and content hashes, enabling seamless reload-on-return of native overlays with minimal overhead. This system also supports multiple compiler tiers (e.g., gcc for developer optimizations, tcc for toolchain-free fallback), caching in platform-specific DLLs/so files, and differential verification for stability.

Illustration: overview from "Natural Language Space" to key "Code Entity Space":

```mermaid
flowchart TD
    NL["Runtime Overlay in RAM (dynamic MIPS functions)"]
    CAP["Overlay Capture (runtime; records bytes + executed PCs)"]
    AOT["AOT Extraction (offline analysis; static discovery)"]
    COMPILE["Compilation to Native DLL Shards (gcc/tcc)"]
    LOAD["Overlay Loader (runtime dispatch, validation, rebind)"]
    ABI["OverlayCallbacks ABI"]
    CACHE["Cache DLLs (.dll/.so) with code_crc .ranges"]
    DISPATCH["Multi-Candidate Dispatch Table (s_cand candidates)"]

    NL --> CAP
    CAP --> AOT
    AOT --> COMPILE
    COMPILE --> CACHE
    CACHE --> LOAD
    LOAD --> DISPATCH
    LOAD --> ABI
```

Sources: `runtime/src/overlay_loader.c:1-150`, `tools/compile_overlays.py:1-164`, `runtime/include/overlay_api.h:1-107`, `runtime/include/overlay_dispatch_preamble.c.inc:1-154`, `tools/aot_overlay_spike/README.md:1-123`.

---

## 6.2 Overlay Capture and Autocompile at Runtime

At runtime, overlays are initially unknown to the static recompiler and run interpreting dirty RAM regions. The system records overlay snapshots—slices of RAM with executed PC information—into an `overlay_captures.json` file alongside the executable. This recording happens transparently when the `[runtime] overlay_cache = true` option is set.

Key points:

- The runtime records *both* bytes and entry PCs seen during execution.
- Overlays are periodically re-analyzed and enriched with evidence of "framed" functions or jump-table roots to improve compilation precision.
- An asynchronous background compilation process can compile these overlays *while the game runs*, typically using gcc for better optimizations if available.
- If no gcc toolchain exists on the player’s machine, a bundled TinyCC (tcc) + emitters toolchain embedded within the executable can compile shards on-demand, ensuring native code execution without user toolchain dependency.
- Interpreter performance guards and a coverage vault coordinate these captures and recompilations efficiently without impacting game responsiveness.

This dynamic capture/autocompile path ensures overlays are seamlessly accelerated from interpreted MIPS code to native code shards even during gameplay, with no perceptible stalls.

For full technical details, see: [Capture, Autocompile and Async Compilation](#6.2).

---

## 6.3 Ahead-of-Time (AOT) Overlay Extraction and Sharding Pipeline

While the runtime capture approach is flexible, it depends on actually playing through the parts of the game that load overlays. To ship releases with maximum native coverage on day 1, psxrecomp supports ahead-of-time extraction:

- The Python tool `compile_overlays.py` reads overlay captures or static disc data (`overlay_captures.json`) and compiles each overlay code chunk into native DLLs, outputting them to structured cache directories.
- Static producers include PS-X EXE files with embedded function metadata, archive files with strict `{id, size}` records, and header-table files listing known overlay segments.
- The pipeline analyzes relocations, segment-aware code addresses, and multiple compiler tiers to produce durable native shards.
- Embedded `.ranges` manifests list verified code byte ranges and CRC guards that the runtime loader uses to validate live memory matches the cache before dispatching a compiled shard.
- Shard keys are segment-aware (KUSEG, KSEG1) to avoid unsafe calls between code address spaces.
- The system guarantees that reconstructed overlays are deterministic through code-CRC content-addressing, differential verification budgets, and candidate blacklisting policies.
- Detailed audit reports and coverage metrics guide improving static overlay extraction coverage for different games.

Ahead-of-time overlays produce a fully native shard cache to ship with releases, minimizing the need for runtime autocompilation and interpreter fallback.

For more information, see: [AOT Overlay Extraction and Sharding Pipeline](#6.3).

---

## 6.4 Overlay Loader and ABI

At the core of the runtime is the **Overlay Loader**, which maintains a multi-candidate dispatch table:

- Each candidate corresponds to a native shard for a particular overlay function or entry point.
- Candidates record their physical RAM address, the segment (KUSEG/KSEG1) they belong to, code ranges (address and length), a CRC hash of those ranges, and a generation snapshot of pages involved.
- The loader eagerly watches pages to detect RAM changes; when pages touched by a candidate change, its validation state toggles invalid, forcing revalidation or fallback.
- Multiple candidates may map to the same runtime PC (e.g., different versions of an overlay at the same address), so dispatch walks the candidate chain and picks the one whose code matches memory CRC.
- Differential verification budgets govern how often a candidate is rechecked before trusting it to run natively without continual fuzz testing.
- The loader uses hash-validated `.ranges` files, page-generation tracking, and CRC32 guards to prevent stale or invalid overlays from executing.
- The loader also interfaces with the **OverlayCallbacks** ABI — a table of function pointers exported by the runtime that overlay DLLs call to access emulated hardware, cycle counters, syscall services, and interrupt checks.
- This overlay dispatch preamble (`overlay_dispatch_preamble.c.inc`) ensures cycle-accurate timing, interrupt forwarding, and safe bailout states for overlays.
- Layout and cache namespaces avoid collisions and ensure overlays are segment-aware and compatible with runtime versions.

For detailed dispatch and ABI information, see: [Overlay Loader and ABI](#6.1).

---

## 6.5 Relationship of Overlay Subsystems

The entire overlay system can be viewed as a workflow bridging runtime dynamic behavior and static tooling to produce native shards:

```mermaid
graph TD
    RuntimeOverlay["Runtime RAM Overlay Execution"]
    Capture["Overlay Capture (runtime/src/overlay_capture)"]
    Enrichment["Root Discovery & Seed Enrichment (tools/enrich_overlay_captures.py)"]
    AOT_Extraction["AOT Extraction (tools/aot_overlay_spike/extract_generic.py)"]
    CompileOverlays["Overlay Compilation (tools/compile_overlays.py)"]
    ShardCache["Compiled Overlay Cache (native DLLs + .ranges)"]
    OverlayLoader["Runtime Overlay Loader (runtime/src/overlay_loader.c)"]
    DispatchABI["OverlayCallbacks ABI (runtime/include/overlay_api.h + preamble)"]
    FallbackInterp["Fallback Dirty RAM Interpreter (runtime/src/dirty_ram_interp.c)"]

    RuntimeOverlay --> Capture
    Capture --> Enrichment
    Enrichment --> CompileOverlays
    AOT_Extraction --> CompileOverlays
    CompileOverlays --> ShardCache
    ShardCache --> OverlayLoader
    OverlayLoader --> DispatchABI
    OverlayLoader --> RuntimeOverlay
    OverlayLoader -- "Fallback on miss" --> FallbackInterp
    FallbackInterp --> RuntimeOverlay
```

- Runtime overlays run interpreted initially.
- Captures record and enrich overlay metadata.
- Enriched overlays are compiled ahead-of-time or asynchronously on-demand.
- Compiled shards and manifests are cached and scanned by the loader.
- The loader validates RAM contents and dispatches native shards or reverts to interpreter when invalid.
- The dispatch ABI handles host-overlay calls safely and timing-accurately.

This layered design supports both developer-first workflows focused on static AOT cache generation and player-machine fallback workflows relying on the bundled tcc autocompile toolchain.

---

## 6.6 Development and Release Usage

**Developer workflow:**

1. Play the game on a development PC with `[runtime] overlay_cache = true`.
2. Extract `overlay_captures.json` from the runtime directory.
3. (Optionally) run enrichment to improve root discovery.
4. Run `tools/compile_overlays.py` with the capture data to build a gcc-optimized cache.
5. Ship the compiled cache directory with the release.

**Player runtime:**

- The runtime loads provided cache DLLs on demand; overlay code dispatches to native shards.
- Uncovered overlays fall back to interpreter or tcc autocompile.
- Background autocompilation regenerates missing shards incrementally.
- Loaded shards are rigorously validated by RAM content CRC and page generation to avoid stale execution.

**Cache Directory Structure Example:**

```
cache/<game-id>/<compiler>/<os-arch>/cg<N>_<hash>/<phys>_<crc>.dll
cache/<game-id>/<compiler>/<os-arch>/cg<N>_<hash>/<phys>_<crc>.ranges
```

Segmented shards may appear under `seg-kuseg` or `seg-kseg1` directories.

More on compilation and caching: see [docs/COMPILING_OVERLAYS.md](#), [tools/compile_overlays.py](#).

---

## Child Pages

This parent page introduces the overlay system's big picture. Each child page below dives into a crucial aspect:

### [Overlay Loader and ABI](#6.1)

- Candidate registry and multi-candidate dispatch logic
- `.ranges` manifests and page generation tracking
- CRC guards and differential verify budget
- OverlayCallbacks ABI details and dispatch preamble code
- Cache v2 shard layout and platform extension naming

### [Capture, Autocompile and Async Compilation](#6.2)

- Runtime overlay capture mechanisms
- Autocompile implementation in `autocompile.c`
- Interpreter performance guarding and coverage vault
- Async background overlay compilation management
- Bundled overlay_toolchain with TinyCC and staged emitters

### [AOT Overlay Extraction and Sharding Pipeline](#6.3)

- `compile_overlays.py` usage and implementation
- The static disc extraction process and base address recovery
- Coverage reporting and cache auditing
- Counting MIPS relocations and segment-aware shard keying
- Play-free static overlay compilation pipeline

---

## Summary

The Overlay System in psxrecomp safely and efficiently manages PlayStation 1 overlays — game code loaded at runtime to RAM — by combining runtime capture, offline static extraction, ahead-of-time and just-in-time compilation, and rigorous multi-candidate dispatch with strong validation. This enables a rich developer workflow to ship full native overlay coverage and ensures a smooth player experience with fallback and auto-compile paths.

For deep technical details, consult the child pages:

- [Overlay Loader and ABI](#6.1)
- [Capture, Autocompile and Async Compilation](#6.2)
- [AOT Overlay Extraction and Sharding Pipeline](#6.3)

---

# Sources

- `runtime/src/overlay_loader.c:1-147`
- `tools/compile_overlays.py:1-164`
- `runtime/include/overlay_api.h:1-107`
- `runtime/include/overlay_dispatch_preamble.c.inc:1-154`
- `tools/aot_overlay_spike/README.md:1-123`
- `docs/COMPILING_OVERLAYS.md:1-128`

---

