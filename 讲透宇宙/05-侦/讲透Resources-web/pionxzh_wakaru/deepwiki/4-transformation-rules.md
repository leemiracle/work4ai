<!-- source: DeepWiki mcp.deepwiki.com · repo pionxzh/wakaru · page 4 Transformation Rules · fetched 2026-11-16 -->

# Transformation Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/interface_plan.rs](crates/core/src/interface_plan.rs)
- [crates/core/src/provider_helpers.rs](crates/core/src/provider_helpers.rs)
- [crates/core/src/rules/arrow_function.rs](crates/core/src/rules/arrow_function.rs)
- [crates/core/src/rules/mod.rs](crates/core/src/rules/mod.rs)
- [crates/core/src/rules/pipeline.rs](crates/core/src/rules/pipeline.rs)
- [crates/core/src/rules/transpiler_helper_utils/matchers.rs](crates/core/src/rules/transpiler_helper_utils/matchers.rs)
- [crates/core/src/rules/transpiler_helper_utils/mod.rs](crates/core/src/rules/transpiler_helper_utils/mod.rs)
- [crates/core/src/rules/transpiler_helper_utils/tests.rs](crates/core/src/rules/transpiler_helper_utils/tests.rs)
- [crates/core/tests/arrow_function_rule.rs](crates/core/tests/arrow_function_rule.rs)
- [crates/core/tests/pipeline_helpers_rule.rs](crates/core/tests/pipeline_helpers_rule.rs)
- [docs/architecture.md](docs/architecture.md)
- [docs/rewrite-assumptions.md](docs/rewrite-assumptions.md)
- [docs/rule-dependency-inventory.md](docs/rule-dependency-inventory.md)

</details>



This document provides a high-level overview of Wakaru's transformation rule system, which orchestrates deterministic Abstract Syntax Tree (AST) transformations using SWC visitors to unminify, modernize, and clean up JavaScript code.

For detailed information on specific transformation categories, refer to the child pages:
- [Rule Pipeline and Rewrite Levels](#4.1)
- [Module System Rules (UnEsm & Interop)](#4.2)
- [Class and Helper Recovery Rules](#4.3)
- [Async, Generator, and Control Flow Rules](#4.4)
- [Syntax Upgrade Rules](#4.5)
- [Readability and Cleanup Rules](#4.6)

---

## Rule Pipeline Architecture

The core transformation engine executes a sequence of registered transformation rules via `apply_rules()` [crates/core/src/rules/pipeline.rs:187-190](). All rules implement SWC's `VisitMut` trait and are cataloged in `RULE_DESCRIPTORS` with metadata defining their stage membership, ordering dependencies, and execution gates [crates/core/src/rules/pipeline.rs:33-41]().

```mermaid
title "Rule Pipeline and Execution Flow"
graph TB
    subgraph "Natural Language Space: Pipeline Orchestration"
        InputCode["Minified JavaScript Input"]
        PipelineExecution["Rule Pipeline Execution"]
        StageFiltering["Stage-based Rule Ordering"]
    end

    subgraph "Code Entity Space: Rust Execution Engine"
        Module["swc_core::ecma::ast::Module"]
        RuleRunner["apply_rules()"]
        Descriptors["RULE_DESCRIPTORS"]
        Stages["RuleStage (Syntax, Helpers, Structural, Complex, Modernization, Cleanup)"]
        Context["RuleRunContext"]
    end

    InputCode --> PipelineExecution
    PipelineExecution --> StageFiltering
    StageFiltering --> Module
    Module --> RuleRunner
    RuleRunner --> Descriptors
    Descriptors --> Stages
    Stages --> Context
```

Sources: [crates/core/src/rules/pipeline.rs:20-66](), [docs/architecture.md:136-141]()

---

## Stages and Execution Order

Rules are grouped into distinct stages via the `RuleStage` enum to guarantee that prerequisite AST structures are normalized before complex transformations run [crates/core/src/rules/pipeline.rs:20-28]():

1. **Syntax**: Basic syntax normalization (e.g., bracket notation, booleans, sequences).
2. **Helpers**: Detection and elimination of transpiler and helper runtimes (e.g., Babel/SWC/tslib helpers).
3. **Structural**: Module system conversion (`UnEsm`), class recovery, and control flow normalization.
4. **Complex**: Async/await, generator, and state machine decoding.
5. **Modernization**: Restoring modern syntax features (optional chaining, nullish coalescing, destructuring).
6. **Cleanup**: Dead code elimination, smart renaming, and final formatting.

For details on rule execution ordering and stage gating, see [Rule Pipeline and Rewrite Levels](#4.1).

Sources: [crates/core/src/rules/pipeline.rs:20-28](), [docs/rule-dependency-inventory.md:3-10]Prepared

---

## Rewrite Levels and Assumptions

Wakaru supports three user-facing `RewriteLevel` variants (`Minimal`, `Standard`, and `Aggressive`) which control feature gates and semantic assumptions [crates/core/src/rules/mod.rs:100-106]():

- **Minimal**: Prefers direct, local, high-confidence rewrites aimed at runtime-equivalent output within strict dynamic scope limits.
- **Standard** (default): Recovers common generated-source patterns and builtin aliases on strong local evidence.
- **Aggressive**: Enables speculative recovery and pure-getter optimizations.

```mermaid
title "Rewrite Level and Semantic Assumptions Flow"
graph LR
    subgraph "Semantic Intent Space"
        UserFlag["User Rewrite Level Option"]
        PolicyChoice["RewritePolicy Configuration"]
        SafetyChecks["Semantic Safety Boundaries"]
    end

    subgraph "Code Entity Space"
        LevelEnum["RewriteLevel (Minimal, Standard, Aggressive)"]
        AssumptionsStruct["RewriteAssumptions (no_document_all, pure_getters, stable_builtins)"]
        GatedRules["RuleDescriptor::enabled Gates"]
    end

    UserFlag --> LevelEnum
    LevelEnum --> PolicyChoice
    PolicyChoice --> AssumptionsStruct
    AssumptionsStruct --> SafetyChecks
    SafetyChecks --> GatedRules
```

For detailed specifications on safety contracts, see [Rewrite Assumptions](docs/rewrite-assumptions.md) and [Rule Dependency Inventory](docs/rule-dependency-inventory.md).

Sources: [crates/core/src/rules/mod.rs:100-153](), [docs/rewrite-assumptions.md:1-37](), [docs/rule-dependency-inventory.md:1-37]()

---

## Rule Category Child Pages

Transformation rules are categorized into dedicated child pages covering specific domains of decompilation and code restoration:

- **[Rule Pipeline and Rewrite Levels](#4.1)**: Detailed breakdown of `apply_rules`, stage ordering, gating flags, and rewrite assumptions.
- **[Module System Rules (UnEsm & Interop)](#4.2)**: CommonJS to ESM translation, export storage models, interop helpers, and webpack integration.
- **[Class and Helper Recovery Rules](#4.3)**: Recovery of ES6 classes, prototype-based classes, and transpiler helper detection (Babel, tslib, SWC).
- **[Async, Generator, and Control Flow Rules](#4.4)**: Decoding state machines (`UnRegenerator`, `UnAsyncAwait`), try-region reconstruction, and loops.
- **[Syntax Upgrade Rules](#4.5)**: Modern syntax restoration (optional chaining, nullish coalescing, spread/rest, destructuring, template literals, JSX).
- **[Readability and Cleanup Rules](#4.6)**: Smart renaming, IIFE unwrapping, declaration merging, dead code removal, and cleanups.

Sources: [crates/core/src/rules/mod.rs:1-211]()

---

