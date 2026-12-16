<!-- source: DeepWiki mcp.deepwiki.com · repo Noelo-Lab/kuna · page 4 Decompiler Pipeline (kuna-decomp) · fetched 2026-11-16 -->

# Decompiler Pipeline (kuna-decomp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/crates/kuna-base/src/xml.rs](decompiler/crates/kuna-base/src/xml.rs)
- [decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs](decompiler/crates/kuna-cli/tests/mapped_flow_boundary.rs)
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
- [decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs](decompiler/crates/kuna-decomp/src/p3_dataflow/mod.rs)
- [decompiler/crates/kuna-decomp/src/p4_calls/mod.rs](decompiler/crates/kuna-decomp/src/p4_calls/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/mod.rs](decompiler/crates/kuna-decomp/src/p9_emit/mod.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc.rs)
- [decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs](decompiler/crates/kuna-decomp/src/p9_emit/printc/tests.rs)
- [decompiler/crates/kuna-decomp/src/substrate/context.rs](decompiler/crates/kuna-decomp/src/substrate/context.rs)
- [decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs](decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs)
- [decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json](decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json)
- [docs/baseline-stages.json](docs/baseline-stages.json)
- [docs/history.md](docs/history.md)
- [docs/options.md](docs/options.md)
- [docs/spec/02-lift-and-flow.md](docs/spec/02-lift-and-flow.md)
- [docs/spec/03-ssa-and-simplification.md](docs/spec/03-ssa-and-simplification.md)
- [docs/spec/04-calls-and-prototypes.md](docs/spec/04-calls-and-prototypes.md)
- [docs/spec/09-emission.md](docs/spec/09-emission.md)
- [tests/stages/README.md](tests/stages/README.md)

</details>



This page provides a high-level overview of the per-function decompiler tier within `kuna-decomp`. This tier is responsible for transforming machine code into a higher-level representation, ultimately producing human-readable C or Rust code. It operates through a series of phases (P2-P9), each building upon the output of the previous one. This document introduces the core data structures, the action/rule framework that drives transformations, and a brief description of each phase. Detailed explanations for each topic are provided in their respective child pages.

## Substrate: Funcdata, Varnodes, Ops, Blocks

The decompiler operates on a rich intermediate representation (IR) built around several core data structures. At the heart of this is `Funcdata` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:64](), which encapsulates all information related to a single function being decompiled. Within `Funcdata`, the function's IR is composed of `Varnode`s (representing data locations), `PcodeOp`s (representing operations), and a `BlockGraph` (representing the control flow). These elements are managed by `VarnodeBank` and `PcodeOpBank` respectively. The `ContextDatabase` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:6](), stores global context information that influences decompilation.

For details, see [Substrate: Funcdata, Varnodes, Ops, Blocks](#4.1).

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs

## Action and Rule Framework

The transformations within the decompiler pipeline are driven by an `Action` and `Rule` framework. `Action`s are larger, more complex operations that often orchestrate multiple `Rule`s. `Rule`s are smaller, atomic transformations applied to the IR. Both `Action`s and `Rule`s implement specific traits, allowing them to be processed by a universal action loop. The `ActionDatabase` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:6]() manages and schedules these transformations. The `decompile_drive` [decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs]() orchestrates the entire decompilation process, scheduling phases and executing actions based on the `phases.toml` [decompiler/crates/kuna-decomp/phases.toml]() configuration.

For details, see [Action and Rule Framework](#4.2).

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs
- decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs
- decompiler/crates/kuna-decomp/phases.toml

## P2: Lift and Flow Recovery

Phase 2 (P2) is responsible for lifting machine code into P-code, kuna's internal IR, and recovering the function's control flow. This involves generating `PcodeOp`s from machine instructions, identifying basic blocks, and constructing the `BlockGraph`. Key components in this phase include `FlowInfo` and `FlowEnvironment` [decompiler/crates/kuna-decomp/src/p2_lift/flow.rs](), which manage control flow information. This phase also handles the detection and normalization of jump tables, switch guards, and tail-call jumps. Mapped flow boundaries are established to define the extent of the function's executable code.

For details, see [P2: Lift and Flow Recovery](#4.3).

Sources:
- decompiler/crates/kuna-decomp/src/p2_lift/flow.rs

## P3: SSA Construction and Simplification

Phase 3 (P3) focuses on constructing Static Single Assignment (SSA) form for the P-code and performing initial simplifications. The heritage SSA engine [decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs]() is employed to build the SSA graph. Various rule actions are applied to simplify the IR, including handling subflow and precision issues, managing store and alias guards, processing volatile loads, and applying float-specific rules. This phase aims to reduce the complexity of the IR and prepare it for further analysis.

For details, see [P3: SSA Construction and Simplification](#4.4).

Sources:
- decompiler/crates/kuna-decomp/src/p3_dataflow/heritage.rs

## P4: Calls, Prototypes and ABIs

Phase 4 (P4) is dedicated to analyzing function calls, recovering function prototypes, and understanding Application Binary Interfaces (ABIs). This involves identifying call sites, analyzing their arguments and return values, and inferring `FuncProto` (function prototypes) or `fspec` (function specifications) [decompiler/crates/kuna-decomp/src/infra/architecture.rs:63](). Prototype recovery actions and model rules are applied to determine calling conventions, callee-saved registers, and parameter passing mechanisms. Special handling is provided for varargs, Rust ABIs, and typed-call ABIs.

For details, see [P4: Calls, Prototypes and ABIs](#4.5).

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs

## P5: Type System and Inference

Phase 5 (P5) introduces and leverages kuna's type system. The `Datatype` and `TypeFactory` [decompiler/crates/kuna-decomp/src/infra/architecture.rs:62]() models are used to represent various data types. Type inference is performed through `ActionInferTypes` propagation, which deduces types based on usage patterns and known facts. This phase also handles type qualifiers and incorporates float and value facts to refine type information.

For details, see [P5: Type System and Inference](#4.6).

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs

## P6: Variables, Merge and Stack Layout

Phase 6 (P6) focuses on identifying and organizing variables, merging related data flows, and recovering the stack frame layout. `HighVariable`s are formed by merging related `Varnode`s. The `Cover` and `Merge` engine are central to this process, along with explicit and implied marking of variable usage. `ScopeLocal` and `varmap` are used for stack frame recovery, which includes alias checking and store reachability analysis to accurately map stack-based variables.

For details, see [P6: Variables, Merge and Stack Layout](#4.7).

## P7–P8: Regions and Structure Recovery

Phases 7 and 8 (P7-P8) are concerned with recovering the high-level control flow structure of the function. This involves forming `Region`s and structured blocks, which represent constructs like `if` statements, `loop`s, and `switch` statements. Stack guard handling is also performed in this phase. The goal is to transform the flat `BlockGraph` into a hierarchical structure that is more amenable to C-like output.

For details, see [P7–P8: Regions and Structure Recovery](#4.8).

## P9: Emission and Output Languages

Phase 9 (P9) is the final stage, responsible for emitting the decompiled code in a target language, primarily C or Rust. The `PrintC` token emitter [decompiler/crates/kuna-decomp/src/p9_emit/printc.rs]() is used for C output, handling pretty printing, cast insertion, string management, and namespace resolution. This phase also dedupes declarations and supports a Rust output backend.

For details, see [P9: Emission and Output Languages](#4.9).

Sources:
- decompiler/crates/kuna-decomp/src/p9_emit/printc.rs

## Decompiler Pipeline Overview

The following diagram illustrates the high-level flow of data and control through the `kuna-decomp` pipeline, highlighting the main components and their interactions.

```mermaid
graph TD
    subgraph "kuna-decomp"
        A[P2: Lift & Flow Recovery] --> B[P3: SSA & Simplification]
        B --> C[P4: Calls, Prototypes & ABIs]
        C --> D[P5: Type System & Inference]
        D --> E[P6: Variables, Merge & Stack Layout]
        E --> F[P7-P8: Regions & Structure Recovery]
        F --> G[P9: Emission & Output]

        subgraph "Substrate"
            H[Funcdata]
            I[VarnodeBank]
            J[PcodeOpBank]
            K[BlockGraph]
            L[ContextDatabase]
        end

        subgraph "Framework"
            M[ActionDatabase]
            N[Rule Traits]
            O[decompile_drive]
            P[phases.toml]
        end

        A -- "P-code, Basic Blocks" --> H
        H -- "Varnodes, PcodeOps" --> I
        H -- "Varnodes, PcodeOps" --> J
        H -- "Control Flow Graph" --> K
        O -- "Schedules Phases" --> A
        O -- "Schedules Phases" --> B
        O -- "Schedules Phases" --> C
        O -- "Schedules Phases" --> D
        O -- "Schedules Phases" --> E
        O -- "Schedules Phases" --> F
        O -- "Schedules Phases" --> G
        P -- "Phase Configuration" --> O
        M -- "Provides Actions/Rules" --> A
        M -- "Provides Actions/Rules" --> B
        M -- "Provides Actions/Rules" --> C
        M -- "Provides Actions/Rules" --> D
        M -- "Provides Actions/Rules" --> E
        M -- "Provides Actions/Rules" --> F
        M -- "Provides Actions/Rules" --> G
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#eee,stroke:#666,stroke-width:1px
    style I fill:#eee,stroke:#666,stroke-width:1px
    style J fill:#eee,stroke:#666,stroke-width:1px
    style K fill:#eee,stroke:#666,stroke-width:1px
    style L fill:#eee,stroke:#666,stroke-width:1px
    style M fill:#ddd,stroke:#999,stroke-width:1px
    style N fill:#ddd,stroke:#999,stroke-width:1px
    style O fill:#ddd,stroke:#999,stroke-width:1px
    style P fill:#ddd,stroke:#999,stroke-width:1px
```
**Diagram: Decompiler Pipeline Flow**

Sources:
- decompiler/crates/kuna-decomp/src/infra/architecture.rs
- decompiler/crates/kuna-decomp/src/infra/decompile_drive.rs
- decompiler/crates/kuna-decomp/phases.toml

## Phase-Action-Option Relationship

The following diagram illustrates how phases, action groups, and settable options are interconnected, drawing from `phases.toml` [decompiler/crates/kuna-decomp/phases.toml]() and `docs/options.md` [docs/options.md]().

```mermaid
graph TD
    subgraph "Decompiler Phases (P2-P9)"
        P2["P2: Lift & Flow Recovery"]
        P3["P3: SSA & Simplification"]
        P4["P4: Calls, Prototypes & ABIs"]
        P5["P5: Type System & Inference"]
        P6["P6: Variables, Merge & Stack Layout"]
        P7P8["P7-P8: Regions & Structure Recovery"]
        P9["P9: Emission & Output"]
    end

    subgraph "Action Groups (from phases.toml)"
        G_deadcontrolflow["deadcontrolflow (P2)"]
        G_switchnorm["switchnorm (P2)"]
        G_analysis["analysis (P3)"]
        G_canonicalcompare["canonicalcompare (P3)"]
        G_protorecovery["protorecovery (P4)"]
        G_siganalysis["siganalysis (P4)"]
        G_typerecovery["typerecovery (P5)"]
        G_deadcode["deadcode (P5)"]
        G_merge["merge (P6)"]
        G_localrecovery["localrecovery (P6)"]
        G_blockrecovery["blockrecovery (P7)"]
        G_casts["casts (P9)"]
        G_presentcompare["presentcompare (P9)"]
    end

    subgraph "Settable Options (from docs/options.md)"
        O_v850indirectbranch["v850indirectbranch (P2)"]
        O_compareform["compareform (P3)"]
        O_returnpair["returnpair (P4)"]
        O_splitdatatype["splitdatatype (P5)"]
        O_arraycoverwidth["arraycoverwidth (P9)"]
        O_arraynotation["arraynotation (P9)"]
        O_truthycond["truthycond (P9)"]
    end

    P2 --> G_deadcontrolflow
    P2 --> G_switchnorm
    P3 --> G_analysis
    P3 --> G_canonicalcompare
    P4 --> G_protorecovery
    P4 --> G_siganalysis
    P5 --> G_typerecovery
    P5 --> G_deadcode
    P6 --> G_merge
    P6 --> G_localrecovery
    P7P8 --> G_blockrecovery
    P9 --> G_casts
    P9 --> G_presentcompare

    G_switchnorm -- "Influenced by" --> O_v850indirectbranch
    G_canonicalcompare -- "Influenced by" --> O_compareform
    G_protorecovery -- "Influenced by" --> O_returnpair
    G_typerecovery -- "Influenced by" --> O_splitdatatype
    G_casts -- "Influenced by" --> O_arraycoverwidth
    G_presentcompare -- "Influenced by" --> O_compareform
    P9 -- "Influenced by" --> O_arraynotation
    P9 -- "Influenced by" --> O_truthycond

    style P2 fill:#fff,stroke:#333,stroke-width:2px
    style P3 fill:#fff,stroke:#333,stroke-width:2px
    style P4 fill:#fff,stroke:#333,stroke-width:2px
    style P5 fill:#fff,stroke:#333,stroke-width:2px
    style P6 fill:#fff,stroke:#333,stroke-width:2px
    style P7P8 fill:#fff,stroke:#333,stroke-width:2px
    style P9 fill:#fff,stroke:#333,stroke-width:2px

    style G_deadcontrolflow fill:#eee,stroke:#666,stroke-width:1px
    style G_switchnorm fill:#eee,stroke:#666,stroke-width:1px
    style G_analysis fill:#eee,stroke:#666,stroke-width:1px
    style G_canonicalcompare fill:#eee,stroke:#666,stroke-width:1px
    style G_protorecovery fill:#eee,stroke:#666,stroke-width:1px
    style G_siganalysis fill:#eee,stroke:#666,stroke-width:1px
    style G_typerecovery fill:#eee,stroke:#666,stroke-width:1px
    style G_deadcode fill:#eee,stroke:#666,stroke-width:1px
    style G_merge fill:#eee,stroke:#666,stroke-width:1px
    style G_localrecovery fill:#eee,stroke:#666,stroke-width:1px
    style G_blockrecovery fill:#eee,stroke:#666,stroke-width:1px
    style G_casts fill:#eee,stroke:#666,stroke-width:1px
    style G_presentcompare fill:#eee,stroke:#666,stroke-width:1px

    style O_v850indirectbranch fill:#ddd,stroke:#999,stroke-width:1px
    style O_compareform fill:#ddd,stroke:#999,stroke-width:1px
    style O_returnpair fill:#ddd,stroke:#999,stroke-width:1px
    style O_splitdatatype fill:#ddd,stroke:#999,stroke-width:1px
    style O_arraycoverwidth fill:#ddd,stroke:#999,stroke-width:1px
    style O_arraynotation fill:#ddd,stroke:#999,stroke-width:1px
    style O_truthycond fill:#ddd,stroke:#999,stroke-width:1px
```
**Diagram: Phase, Action Group, and Settable Option Relationships**

Sources:
- decompiler/crates/kuna-decomp/phases.toml
- docs/options.md
- decompiler/crates/kuna-decomp/tests/fixtures/phase_catalog.json
- decompiler/crates/kuna-decomp/tests/catalog_bytecompat.rs
- decompiler/crates/kuna-decomp/src/p0_knowledge/kuna_phases/tests.rs

---

