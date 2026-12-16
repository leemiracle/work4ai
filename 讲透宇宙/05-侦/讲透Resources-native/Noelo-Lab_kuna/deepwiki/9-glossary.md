<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 9 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.exe](decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.exe)
- [decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.py](decompiler/crates/kuna-analysis/tests/fixtures/homeslot_pe_x86_64.py)
- [decompiler/crates/kuna-base/src/xml.rs](decompiler/crates/kuna-base/src/xml.rs)
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs](decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs)
- [decompiler/crates/kuna-cli/tests/volatile_qualifiers_cli.rs](decompiler/crates/kuna-cli/tests/volatile_qualifiers_cli.rs)
- [decompiler/crates/kuna-console/src/assertions.rs](decompiler/crates/kuna-console/src/assertions.rs)
- [decompiler/crates/kuna-console/src/grammar.rs](decompiler/crates/kuna-console/src/grammar.rs)
- [decompiler/crates/kuna-console/src/grammar/tests.rs](decompiler/crates/kuna-console/src/grammar/tests.rs)
- [decompiler/crates/kuna-console/src/ifacedecomp.rs](decompiler/crates/kuna-console/src/ifacedecomp.rs)
- [decompiler/crates/kuna-console/tests/verify_assertplane.rs](decompiler/crates/kuna-console/tests/verify_assertplane.rs)
- [decompiler/crates/kuna-decomp/phases.toml](decompiler/crates/kuna-decomp/phases.toml)
- [decompiler/crates/kuna-decomp/src/infra/architecture.rs](decompiler/crates/kuna-decomp/src/infra/architecture.rs)
- [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs](decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_option_dispatch.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_option_dispatch.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs)
- [decompiler/crates/kuna-decomp/src/p0_knowledge/options.rs](decompiler/crates/kuna-decomp/src/p0_knowledge/options.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](decompiler/crates/kuna-decomp/src/p2_lift/flow.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs](decompiler/crates/kuna-decomp/src/p2_lift/kuna_tailcalljump/tests.rs)
- [decompiler/crates/kuna-decomp/src/p2_lift/mod.rs](decompiler/crates/kuna-decomp/src/p2_lift/mod.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/kuna_volatileload.rs)
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/mod.rs](decompiler/crates/kuna-decomp/src/p4_calls/mod.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs](decompiler/crates/kuna-decomp/src/p5_types/coreaction_infertypes.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal/tests.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_typequal/tests.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs](decompiler/crates/kuna-decomp/src/p5_types/kuna_varargfloat.rs)
- [decompiler/crates/kuna-decomp/src/p5_types/mod.rs](decompiler/crates/kuna-decomp/src/p5_types/mod.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs](decompiler/crates/kuna-decomp/src/p6_variables/coreaction_cleanup.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/mod.rs](decompiler/crates/kuna-decomp/src/p6_variables/mod.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs](decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs)
- [decompiler/crates/kuna-decomp/src/p6_variables/varmap/tests.rs](decompiler/crates/kuna-decomp/src/p6_variables/varmap/tests.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/cast.rs](decompiler/crates/kuna-decomp/src/p9_emit/cast.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs](decompiler/crates/kuna-decomp/src/p9_emit/coreaction_casts.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_bitcast.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs](decompiler/crates/kuna-decomp/src/p9_emit/kuna_langc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs](decompiler/crates/kuna-decomp/src/p9_emit/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs)
- [decompiler/crates/kuna-decomp/src/substrate/context.rs](decompiler/crates/kuna-decomp/src/substrate/context.rs)
- [decompiler/crates/kuna-decomp/src/substrate/dtype.rs](decompiler/crates/kuna-decomp/src/substrate/dtype.rs)
- [decompiler/crates/kuna-decomp/src/substrate/funcdata.rs](decompiler/crates/kuna-decomp/src/substrate/funcdata.rs)
- [decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs](decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs)
- [decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json](decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json)
- [decompiler/crates/kuna-wasm/src/lib.rs](decompiler/crates/kuna-wasm/src/lib.rs)
- [decompiler/crates/kuna-wasm/src/study_tests.rs](decompiler/crates/kuna-wasm/src/study_tests.rs)
- [docs/agents.md](docs/agents.md)
- [docs/baseline-stages.json](docs/baseline-stages.json)
- [docs/history.md](docs/history.md)
- [docs/options.md](docs/options.md)
- [docs/spec/02-lift-and-flow.md](docs/spec/02-lift-and-flow.md)
- [docs/spec/03-ssa-and-simplification.md](docs/spec/03-ssa-and-simplification.md)
- [docs/spec/04-calls-and-prototypes.md](docs/spec/04-calls-and-prototypes.md)
- [docs/spec/05-types.md](docs/spec/05-types.md)
- [docs/spec/06-variables-and-merge.md](docs/spec/06-variables-and-merge.md)
- [docs/spec/09-emission.md](docs/spec/09-emission.md)
- [docs/web-integration.md](docs/web-integration.md)
- [integrations/web/README.md](integrations/web/README.md)
- [integrations/web/build.sh](integrations/web/build.sh)
- [integrations/web/decompile/base64.js](integrations/web/decompile/base64.js)
- [integrations/web/decompile/index.html](integrations/web/decompile/index.html)
- [integrations/web/index.html](integrations/web/index.html)
- [integrations/web/kuna-web.js](integrations/web/kuna-web.js)
- [integrations/web/kuna-worker-client.js](integrations/web/kuna-worker-client.js)
- [integrations/web/kuna-worker.js](integrations/web/kuna-worker.js)
- [integrations/web/test/cdp-client-startup.mjs](integrations/web/test/cdp-client-startup.mjs)
- [integrations/web/test/cdp-client.mjs](integrations/web/test/cdp-client.mjs)
- [integrations/web/test/glue.mjs](integrations/web/test/glue.mjs)
- [integrations/web/test/parity.mjs](integrations/web/test/parity.mjs)
- [integrations/web/test/worker-errors.mjs](integrations/web/test/worker-errors.mjs)
- [integrations/web/test/worker.mjs](integrations/web/test/worker.mjs)
- [tests/stages/README.md](tests/stages/README.md)
- [tests/stages/kuna-calleeprotostack-homeslot.xml](tests/stages/kuna-calleeprotostack-homeslot.xml)
- [tests/stages/kuna-custom-call-storage.xml](tests/stages/kuna-custom-call-storage.xml)

</details>



## Purpose and Scope

This page defines technical terms, core abstractions, architectural components, and workflow identifiers specific to the `kuna` decompiler codebase. Each entry details its role, implementation location, data structures, and interactions within the Rust port of the decompiler pipeline.

---

## 1. Phase Model and Architectural Core

### P0–P9 Phases
The discrete stages governing whole-program analysis, function decompilation, IR simplification, type inference, variable merging, and final emission. 
- **P0**: Knowledge and configuration plane (`[decompiler/crates/kuna-decomp/phases.toml]()`).
- **P1**: Code/data partitioning and symbol mapping (`ActionMapGlobals`).
- **P2**: Lift and flow recovery (`FlowInfo`, basic blocks, switch normalization).
- **P3**: SSA construction and simplification via the heritage engine and simplification rule pools (`[decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs]()`).
- **P4**: Calls, prototypes, and ABI recovery (`ProtoModel`, `fspec`).
- **P5**: Type system and inference propagation (`TypeFactory`, `ActionInferTypes`).
- **P6**: Variable merging, cover computation, and stack frame recovery (`HighVariable`, `ScopeLocal`).
- **P7–P8**: Region and control-flow structure recovery into structured blocks (`BlockGraph`).
- **P9**: Surface rendering, cast insertion, and code emission (`PrintC`).

Sources: `[decompiler/crates/kuna-decomp/phases.toml:1-250]()`, `[docs/history.md:17-35]()`

### Architecture
The central decompiler god object (`Architecture`) owning the translation engine (`Translate`/Sleigh), symbol database (`Database`), option database (`OptionDatabase`), action database (`ActionDatabase`), and analysis-tuning flags.

```mermaid
graph TD
    subcode [Code Entities]
    Arch[Architecture] --> Trans[Translate / Sleigh]
    Arch --> OptDb[OptionDatabase]
    Arch --> ActDb[ActionDatabase]
    Arch --> SymDb [Database]
    Arch --> UserOp[UserOpManage]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[decompiler/crates/kuna-decomp/src/infra/architecture.rs:1-46]()`

### OptionDatabase
The hierarchical configuration container storing settable decompiler flags, pass controls, and presentation parameters registered in `phases.toml`. Queried via `--option` or console commands.

Sources: `[decompiler/crates/kuna-decomp/phases.toml:1-250](), [decompiler/crates/kuna-decomp/src/infra/architecture.rs:46-72]()`

### P0 Assertion
A structured configuration or rule constraint declared at the knowledge plane (P0) or via test suite XML files (`<stringmatch>` or command options) that governs subsequent pipeline execution.

Sources: `[tests/stages/README.md:1-42]()`

### DIV-N
Divergence identifiers (e.g., `DIV-1` through `DIV-39`) cataloging intentional departures from upstream Ghidra behavior, covering formatting defaults, pointer arithmetic rules, and platform-specific simplifications.

Sources: `[docs/history.md:1-16]()`, `[docs/spec/09-emission.md:20-47]()`

---

## 2. Core Intermediate Representation (IR) and Data Structures

### Funcdata
The primary container for a single function's decompilation state, holding control-flow block graphs, variable banks (`VarnodeBank`), operation banks (`PcodeOpBank`), and local scopes.

```mermaid
graph TD
    subcode [Funcdata Internal Layout]
    FD[Funcdata] --> BB[BlockGraph / BasicBlocks]
    FD --> VB[VarnodeBank]
    FD --> PB[PcodeOpBank]
    FD --> CS[ScopeLocal]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[decompiler/crates/kuna-decomp/src/substrate/funcdata.rs:1-50]()`

### Varnode
The atomic storage unit in P-code IR, combining an address space (`AddrSpace`), an offset within that space, and a byte size (`size`). Represents registers, memory locations, and temporary variables.

Sources: `[decompiler/crates/kuna-decomp/src/substrate/funcdata.rs:1-100]()`

### PcodeOp
An intermediate representation instruction consisting of an opcode (`OpCode`), an optional output `Varnode`, and a list of input `Varnode` operands.

Sources: `[decompiler/crates/kuna-decomp/src/substrate/funcdata.rs:1-120]()`

### HighVariable
A high-level program variable formed during P6 variable merging by grouping related SSA `Varnode` expressions that represent a single logical variable across assignments and uses.

Sources: `[decompiler/crates/kuna-decomp/src/p6_variables/mod.rs:1-45]()`

### Cover
The live range representation tracking where a `Varnode` or `HighVariable` is active across basic blocks and instruction sequences, used by the merge engine to prevent illegal lifetime overlapping.

Sources: `[decompiler/crates/kuna-decomp/src/p6_variables/mod.rs:30-45]()`

### Heritage
The SSA construction engine (P3) that analyzes memory stores and loads, inserts `PHI` nodes, and promotes RAM-backed locations into clean static single assignment varnode webs.

Sources: `[decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs:1-60]()`

### AIF
Analysis Intermediate Format, an auxiliary serialization representation used for debugging snapshots and stage boundary captures between compiler passes.

Sources: `[docs/history.md:66-80]()`

### FuncProto / fspec
Function prototype representations (`FuncProto`) and calling convention specification models (`fspec`) that define parameter passing rules, return locations, and stack cleanups for target ABIs.

Sources: `[docs/spec/04-calls-and-prototypes.md:1-40]()`

### ScopeLocal
The local symbol scope associated with a `Funcdata` instance, managing local variable declarations, stack frame offsets (`varmap`), and parameter bindings.

Sources: `[decompiler/crates/kuna-decomp/src/p6_variables/varmap.rs:1-50]()`

---

## 3. Execution, Actions, and Translation

### Action / Rule
The extensible rule engine framework. An `Action` represents a pipeline phase or iterative driver loop containing multiple conditional sub-actions; a `Rule` is a localized transformation pattern applied to individual `PcodeOp` nodes.

Sources: `[decompiler/crates/kuna-decomp/src/action/mod.rs:1-50]()`

### Translate
The processor-independent translation interface implemented by SLEIGH (`Sleigh`), converting raw machine instructions into P-code operations and providing register layout metadata.

Sources: `[decompiler/crates/kuna-decomp/src/infra/architecture.rs:46-80]()`

### Listing
The whole-binary linear address representation (`kuna-analysis`) managing recursive-descent disassembly walks, instruction boundaries, and metadata overlays.

Sources: `[docs/history.md:30-40]()`

### Xref Alias Class
Cross-reference categorization model tracking code-to-code, data-to-code, and pointer-alias references across the disassembled binary image.

Sources: `[docs/history.md:30-40]()`

### Stash → Flags → Gated Commit
The state-mutation protocol used inside the interactive console engine (`decomp_dbg`) to stage configuration updates, validate flags, and atomically commit them to the live `Architecture` instance.

Sources: `[decompiler/crates/kuna-console/src/ifacedecomp.rs:1-80]()`

### decomp_dbg
The interactive console harness binary providing command-line inspection, rule tracing, step-through decompilation, and scripting capabilities.

Sources: `[decompiler/crates/kuna-console/src/ifacedecomp.rs:1-50]()`, `[docs/history.md:36-45]()`

---

## 4. SLEIGH, Serialization, and Validation

### SLEIGH / slacomp / .sla
SLEIGH is the processor specification language. `slacomp` is the Rust-ported SLEIGH compiler that parses `.spec`, `.sinc`, and `.slaspec` files into compiled binary `.sla` specification artifacts utilized by the `Translate` engine.

Sources: `[docs/history.md:25-35]()`

### kuna-wasm
The WebAssembly compilation target (`kuna-wasm`) and browser integration crate providing a WASI virtual filesystem shim, worker glue, and web-based UI decompiler bindings.

Sources: `[decompiler/crates/kuna-wasm/src/lib.rs:1-50]()`, `[docs/web-integration.md:1-30]()`

### Datatest
An XML-driven regression test suite containing bytechunks, console scripts, and expected string matches executed against functions to ensure semantic parity.

Sources: `[tests/stages/README.md:1-30]()`, `[docs/history.md:35-50]()`

### Baseline
JSON-formatted baseline ledgers (`baseline.json` and `baseline-stages.json`) recording expected passing assertion lists for datatest suites to prevent functional regressions.

Sources: `[docs/baseline-stages.json:1-30](), [tests/stages/README.md:1-25]()`

### re-need / probe
Automated tracking schema (`re-needs`) capturing feature requests, probe JSON descriptions, decision logs, and experimental hypotheses driving iterative improvements.

Sources: `[docs/history.md:1-16]()`

### DecBench
The whole-binary benchmarking loop and performance suite used to mine real-world binaries, triage compiler regression issues, and score type recovery recall against competitor decompilers.

Sources: `[docs/history.md:30-40]()`