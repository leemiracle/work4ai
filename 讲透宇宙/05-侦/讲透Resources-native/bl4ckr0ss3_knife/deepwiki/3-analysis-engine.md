<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · page 3 Analysis Engine · fetched 2026-11-16 -->

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/analysis/cache.rs](src/analysis/cache.rs)
- [src/analysis/engine.rs](src/analysis/engine.rs)
- [src/analysis/graphs.rs](src/analysis/graphs.rs)
- [src/analysis/mod.rs](src/analysis/mod.rs)

</details>



The **Analysis Engine** is the central component in `src/analysis` responsible for transforming parsed binary formats into meaningful, interactive representations of machine code. It performs recursive-descent disassembly to recover functions, basic blocks, control-flow graphs, cross-references, and sets the groundwork for advanced analyses such as decompilation and security assessments. All analysis operates in a consistent **virtual address space**, harmonizing PE (Relative Virtual Addresses with image base addition), ELF, and Mach-O addressing for coherent naming, navigation, and referencing.

This engine forms the backbone of the interactive disassembler experience, enabling efficient design-time queries, on-demand instruction formatting, and graph derivations underlying the toolkit's UI and APIs. For maintainability and performance, the engine uses caching mechanisms and supports incremental annotation over analysis data.

---

## Recursive Descent Disassembly and Function Recovery

At the heart of the analysis engine lies the recursive-descent disassembler implemented in `src/analysis/engine.rs`. It decodes instructions using the `iced_x86` crate for x86/x86-64 and an AArch64 decoder for ARM targets, organizing instructions into basic blocks. Each decoded instruction is stored efficiently with inline raw bytes (avoiding heap allocations per instruction), lazy text formatting for interactive responsiveness, and metadata about control flow and targets (calls, jumps, branches, data references).

Functions are identified as collections of basic blocks, tracking calls, incoming references, and jump tables to form a detailed, address-annotated hierarchy. A deterministic fingerprinting mechanism (`body_hash`) enables precise detection of function body changes, supporting differencing and incremental workflows.

Cross-references (`Xref`) and reverse references (`Ref`) annotate both control and data flows, providing essential navigation and analysis context.

```mermaid
flowchart TD
  subgraph Analysis Engine [src/analysis/engine.rs]
    INS[EngineInsn: Decoded Instructions]
    BB[BasicBlock: Collections of INS]
    FUNC[Function: Collections of BB, calls, jump tables]
    XREF[Xref / Ref: Cross-References]
    FUNC --> BB
    BB --> INS
    INS -.-> XREF
  end
```

Sources: [src/analysis/engine.rs:1-188]()

---

## Persistent Analysis Caching

Reanalyzing large binaries is expensive, so the engine employs a persistent **derived-analysis cache** (`src/analysis/cache.rs`) that stores reconstructible data such as functions, basic blocks, instructions, and cross-references in a compact binary format using `bincode`. The cache is keyed by the SHA-256 digest of the binary and invalidated when schema versions or user-defined names change to prevent stale analyses from causing confusion.

When loaded, the cache rebuilds fast-lookup indexes for efficient querying without full recomputation. This cache is automatically bypassed or refreshed when needed (e.g., manual invalidation or name changes).

```mermaid
flowchart LR
  Binary -->|hashed SHA-256| Cache[Derived-Analysis Cache]
  Cache -- load_or_analyze() --> Analysis[Analysis Data]
  Analysis -.-> Engine[Disassembly & Recovery]
  User->|name edits| Cache
  Cache -.->|invalidate/recompute| Engine
```

Sources: [src/analysis/cache.rs:1-191]()

---

## Graphs and Reachability

Building on disassembled data, the engine constructs *graph views* encapsulating control-flow and call relationships that enable visualization, path analysis, and reachability queries. This is implemented in `src/analysis/graphs.rs` where deterministic graphs are synthesized from the `Function` structures, their `BasicBlock`s, and call targets.

- **Control-Flow Graph (CFG):** Represents basic blocks as nodes, with edges denoting control transitions including conditional and unconditional branches.
- **Call Graph:** Represents functions as nodes and call sites as edges, optionally restricted to reachable subsets from given entry points.

The graph structures support export formats such as Graphviz DOT and JSON for integration with external tools and internal UI renderers.

```mermaid
graph LR
  subgraph CFG [Control-Flow Graph]
    BB1["BasicBlock start=addr1"]
    BB2["BasicBlock start=addr2"]
    BB3["BasicBlock start=addr3"]
    BB1 -->|true branch| BB2
    BB1 -->|false branch| BB3
  end

  subgraph CallGraph [Function Call Graph]
    FUNC1["Function addr=fn1"]
    FUNC2["Function addr=fn2"]
    FUNC3["External Import"]
    FUNC1 -->|calls| FUNC2
    FUNC2 -->|calls| FUNC3
  end
```

Sources: [src/analysis/graphs.rs:1-211]()

---

## Decompilation Pipeline

The analysis engine also encompasses a typed intermediate representation (IR) and decompilation pipeline in `src/analysis/ir.rs` (covered on the child page). This pipeline lifts machine instructions into higher-level expression and statement trees, performs dataflow analysis, type recovery, control-structure reconstruction (if/while/switch), and emits pseudocode output.

The IR phase relies on the disassembly engine's output as input for lifting and fixpoint dataflow computations, enabling precise type inference from register and stack usage patterns.

---

## Security and Program Analysis

Security-relevant triage and analysis are layered atop the disassembled and decompiled data within the `src/analysis/security` subsystem (split among modules like audit, hardening, sinks, entropy, and signatures). It leverages function boundaries, call graphs, and IR semantics to identify potential vulnerabilities, risky API usages (sinks), exploit mitigation states, and extract indicators of compromise (IOCs) like crypto signatures or suspicious strings.

Capabilities, provenance tracking (e.g., arguments' origin), and specialized audits are integrated to serve both automated triage and human audit workflows.

---

## How These Components Interrelate

The Analysis Engine forms a foundational core connecting raw binary parsing to interactive tools and higher-level features:

```mermaid
graph TD
  FormatLayer[Binary Format Parsers]
  Engine[Analysis Engine: Disassembly & Recovery]
  Cache[Persistent Analysis Cache]
  Graphs[Graph Construction & Reachability]
  IR[Decompiler & Typed IR Pipeline]
  Security[Security Analysis & Triage]
  API[API Facade Layer]
  Frontends[CLI, TUI, MCP Interfaces]

  FormatLayer --> Engine
  Engine --> Cache
  Cache --> Engine
  Engine --> Graphs
  Engine --> IR
  IR --> Security
  Graphs --> API
  IR --> API
  Security --> API
  API --> Frontends
```

This layered architecture allows Knife to offer efficient, incremental analyses with robust user experience consistency across command-line, terminal UI, and MCP JSON-RPC server front ends.

---

## Navigation to Child Pages

- For detailed mechanisms of recursive-descent disassembly, function recovery, jump tables, FLIRT-lite signature naming, and the AArch64 decoder, see **[Disassembly, Function Recovery and Caching](#3.1)**.
- For how the engine builds CFGs, call graphs, and performs reachability queries, plus graph export formats, see **[Graphs and Reachability](#3.2)**.
- For an in-depth look at the decompiler’s typed IR pipeline including lifting, dataflow, control-flow structuring, and rendering pseudocode, consult **[Decompiler (Typed IR / pseudo)](#3.3)**.
- To understand the collection of security analyses such as audit, hardening, signature detection, provenance tracking, and IOC extraction, refer to **[Security Analysis](#3.4)**.

---

# Summary

The Analysis Engine is the core workspace where raw binary data becomes a richly annotated model of machine code: functions, blocks, instructions, cross-references, and graphs. This model supports user-oriented features like graph visualization and decompilation while providing a foundation for automated security analyses. Persistent caching optimizes performance, while modular decomposition into sub-areas ensures maintainability and extensibility.

---

# Sources

- `src/analysis/engine.rs` [1-188]()
- `src/analysis/cache.rs` [1-191]()
- `src/analysis/graphs.rs` [1-211]()
- `src/analysis/mod.rs` [1-26]()

---

