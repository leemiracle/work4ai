<!-- source: DeepWiki mcp.deepwiki.com · repo BroNils/aotopsy · page 4 Disassembly and Type Inference · fetched 2026-11-16 -->

# Disassembly and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/disasm/annotate.go](internal/disasm/annotate.go)
- [internal/typetrack/intraproc.go](internal/typetrack/intraproc.go)

</details>



This section covers the architecture-specific disassembly, Control Flow Graph (CFG) construction, call edge resolution, and whole-program type tracking subsystems in AOTopsy. The analysis pipeline bridges raw machine code from Dart AOT snapshots into structured, typed intermediate representations that feed the decompiler.

As a parent page, this document provides a high-level architectural overview of how backends, disassemblers, CFG builders, and the type inference engine interact. For detailed mechanics, refer to the child pages:
- [ARM64 and x86_64 Backends](#4.1)
- [CFG and Call Edge Resolution](#4.2)
- [Type Tracking (internal/typetrack)](#4.3)
- [Naming and Symbol Recovery](#4.4)

```mermaid
graph TD
    subgraph "Machine Code Space"
        ELF[ELF Binary] --> Disasm[Disassembly Engine]
    end
    subgraph "Architecture Backends"
        Disasm --> ARM64[arm64.go / internal/arch/arm64]
        Disasm --> X86[x86.go / internal/arch/x86]
    end
    subgraph "Analysis & Tracking"
        ARM64 --> CFG[CFG & Call Edges]
        X86 --> CFG
        CFG --> TT[Type Tracking internal/typetrack]
        TT --> NR[Naming & Symbol Recovery internal/naming]
    end
```
Sources: `internal/disasm/annotate.go`, `internal/typetrack/intraproc.go`

---

## 4.1. ARM64 and x86_64 Backends

The architecture backends decode raw machine instructions into internal instruction representations (`disasm.Inst`), manage architecture-specific register roles (such as Pool Pointer `PP` in `sdk.ARM64PP` and Thread register `THR` in `sdk.ARM64THR`), and resolve object pool offsets. 

Bitmask decoders in `internal/arch/arm64` and `internal/arch/x86` parse load/store patterns (e.g., `LDR64UnsignedOffset`, `STR64UnsignedOffset`) to identify interactions with the Dart object pool and isolate structures. Annotators like `PPAnnotator` and `THRContextAnnotator` enrich disassembler output with semantic metadata.

For detailed register definitions, bitmask decoding logic, pool index arithmetic, and architecture-specific dataflow rules, see [ARM64 and x86_64 Backends](#4.1).

```mermaid
graph TD
    Raw[Raw Instruction Bytes] --> Decoder["arm64.LDR64UnsignedOffset"]
    Decoder --> Check{"Matches Base Reg?"}
    Check -->|PP X27| PP["PPAnnotator: Resolve Pool Index"]
    Check -->|THR X26| THR["THRContextAnnotator: Classify Offset"]
    PP --> Out[Annotated Instruction]
    THR --> Out
```
Sources: `internal/disasm/annotate.go`, `internal/typetrack/intraproc.go`

---

## 4.2. CFG and Call Edge Resolution

Once instructions are decoded and annotated, AOTopsy partitions instruction streams into basic blocks to construct Control Flow Graphs (CFGs). It resolves direct and indirect call edges (such as `BLR` instructions on ARM64) to map inter-procedural control flow.

Indirect call resolution classifies targets as monomorphic, polymorphic, or unresolved. By inspecting dispatch table offsets and selector immediates, the engine links call sites to potential method implementations across classes.

For complete details on basic block partitioning, fixpoint dataflow algorithms, direct/indirect call edge resolution, and instruction annotation passes, see [CFG and Call Edge Resolution](#4.2).

---

## 4.3. Type Tracking (`internal/typetrack`)

The type tracking subsystem (`internal/typetrack`) propagates type information intra- and inter-procedurally using a type lattice. It coordinates RTA (Rapid Type Analysis) filtering via `RTAApplied()` and computes selector candidates for dispatch table calls through `selectorCandidates()`.

Structures like `BlrResolution` track individual indirect call sites, recording the resolution confidence (`"exact"`, `"static_inferred"`, `"polymorphic"`, `"stub"`), observed receiver classes, and candidate target names (`TargetNames`).

For deep dives into lattice propagation rules, dispatch resolution, type sources, and intra-procedural decoders, see [Type Tracking (internal/typetrack)](#4.3).

```mermaid
graph TD
    BT[BlrResolution] --> RC{"Confidence Check"}
    RC -->|exact| Mono[Monomorphic TargetName]
    RC -->|polymorphic| Poly[TargetNames Capped List]
    RC -->|static_inferred| Scan[selectorCandidates]
    Scan --> RTA["RTAApplied() Filter"]
    RTA --> Poly
```
Sources: `internal/typetrack/intraproc.go`

---

## 4.4. Naming and Symbol Recovery

AOTopsy recovers human-readable names for anonymous stubs, internal Dart runtime routines, and user classes using heuristic naming rules and symbol maps. The naming subsystem (`internal/naming`) works alongside `internal/symbolmap` to attribute code ownership, decode ELF stub names, and reconstruct original class/method signatures.

For implementation details on stub name recovery, symbol attribution, and ELF metadata mapping, see [Naming and Symbol Recovery](#4.4).

---

