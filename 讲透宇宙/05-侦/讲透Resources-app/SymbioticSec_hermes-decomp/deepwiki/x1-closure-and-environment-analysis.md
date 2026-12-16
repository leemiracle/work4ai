<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · extra page Closure and Environment Analysis · fetched 2026-11-16 -->

# Closure and Environment Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/commands/decompile_cmd.rs](crates/hbc-decomp-cli/src/commands/decompile_cmd.rs)
- [crates/hbc-decomp/src/analysis/closure/context.rs](crates/hbc-decomp/src/analysis/closure/context.rs)
- [crates/hbc-decomp/src/analysis/closure/info.rs](crates/hbc-decomp/src/analysis/closure/info.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/depmap_rewrite.rs](crates/hbc-decomp/src/analysis/metro/propagation/depmap_rewrite.rs)
- [crates/hbc-decomp/src/transforms/var_naming/analysis.rs](crates/hbc-decomp/src/transforms/var_naming/analysis.rs)
- [crates/hbc-decomp/src/transforms/var_naming/closure_definitions.rs](crates/hbc-decomp/src/transforms/var_naming/closure_definitions.rs)
- [crates/hbc-decomp/src/transforms/var_naming/closure_inference.rs](crates/hbc-decomp/src/transforms/var_naming/closure_inference.rs)
- [crates/hbc-decomp/src/transforms/var_naming/closure_usage.rs](crates/hbc-decomp/src/transforms/var_naming/closure_usage.rs)
- [crates/hbc-decomp/src/transforms/var_naming/state.rs](crates/hbc-decomp/src/transforms/var_naming/state.rs)

</details>



Closure and environment analysis is a critical subsystem in `hbc-decomp` responsible for recovering the lexical scope structure of the original JavaScript source. Hermes bytecode aggressively lowers lexical variables into environment slots, often stripping variable names and reusing slots for different purposes. This analysis tracks these slots, resolves parent-child function relationships, propagates async/generator flags, and applies heuristics to recover meaningful variable names.

## Overview of Environment Tracking

Hermes uses environment objects to store variables that are captured by nested functions. These are accessed via `GetEnv` and `StoreEnv` instructions (and their variants). The decompiler represents these as `ClosureVar` IR nodes.

### Key Data Structures

*   **`ClosureInfo`**: Stores a mapping of environment slots to their inferred values and names for a single function scope. [crates/hbc-decomp/src/analysis/closure/info.rs:24-26]()
*   **`ClosureContext`**: A global registry that tracks the relationships between all functions in the bytecode file, including parent-child links and aggregated closure information. [crates/hbc-decomp/src/analysis/closure/context.rs:43-51]()
*   **`ClosureSlotValue`**: An enum representing the type of data stored in an environment slot (e.g., a function, a constant, a regex, or a variable). [crates/hbc-decomp/src/analysis/closure/info.rs:12-21]()

### Level and Slot Encoding
To support multi-level closure resolution (accessing a grandparent's scope), the system encodes the lexical `level` and the `slot` index into a single 32-bit key.
*   **High 8 bits**: Lexical level (0 = current, 1 = parent, etc.).
*   **Low 24 bits**: Slot index within that environment.
[crates/hbc-decomp/src/analysis/closure/info.rs:7-9]()

## The Analysis Pipeline

The following diagram illustrates how closure information is extracted and propagated through the system.

### Closure Information Flow
```mermaid
graph TD
    subgraph "Function Scope Analysis"
        A["IR Statements"] --> B["ClosureInfo::analyze"]
        B --> C["analyze_stmt"]
        C --> D["store_slot"]
    end

    subgraph "Global Context Integration"
        D --> E["ClosureContext::add_closure_info"]
        F["IRBuilder"] --> G["ClosureContext::add_child"]
        E & G --> H["ClosureContext::get_closure_info_for(id)"]
    end

    subgraph "Naming & Recovery"
        H --> I["infer_name_from_closure_usage"]
        I --> J["rename_closure_variables_cross_function"]
    end

    style A fill:none
    style J fill:none
```
**Sources:** [crates/hbc-decomp/src/analysis/closure/info.rs:77-86](), [crates/hbc-decomp/src/analysis/closure/context.rs:58-64](), [crates/hbc-decomp/src/transforms/var_naming/closure_definitions.rs:17-20]()

## Slot Reuse and Stability

Hermes reuses environment slots aggressively. A slot might hold a `RegExp` literal at the start of a function and a temporary calculation result later. `ClosureInfo` implements "reuse-aware merge" logic to ensure that ephemeral values do not overwrite stable names.

*   **Stable Values**: Functions and Constants are considered stable. [crates/hbc-decomp/src/analysis/closure/context.rs:28-30]()
*   **Ephemeral Names**: Names like `tmp`, `sum`, `r0`, or `result` are considered ephemeral and are prevented from renaming a slot that already has a stable identity. [crates/hbc-decomp/src/analysis/closure/context.rs:6-26]()
*   **RegExp Handling**: If a slot is used for both a `RegExp` and a non-regex value, the system drops the `RegExp` naming to avoid emitting confusing `re{N}` names for mixed-use slots. [crates/hbc-decomp/src/analysis/closure/info.rs:58-61]()

## Async and Generator Propagation

Hermes (and Babel) lower `async` functions into a chain of generator wrappers. The actual logic resides in an inner generator function, while the outer wrapper handles the async state machine.

1.  **Detection**: Modern bytecode uses `CreateAsyncClosure`. Legacy code is detected via patterns like `_asyncToGenerator`. [crates/hbc-decomp/src/analysis/closure/context.rs:102-104]()
2.  **Propagation**: The `propagate_async_to_generators` function iteratively marks inner generators as `async` if their parent wrapper is marked async. This handles the multi-level chain: `Metro Factory` -> `Async Wrapper` -> `Generator Body`. [crates/hbc-decomp/src/analysis/closure/context.rs:109-132]()

## Metro Factory Role Assignment

In Metro (React Native) bundles, module factory functions receive specific parameters (e.g., `require`, `module`, `exports`, `dependencyMap`). When these parameters are stored in environment slots for use by nested functions, `hbc-decomp` renames them from generic indices to their functional roles.

| Generic Name | Metro Role | Purpose |
| :--- | :--- | :--- |
| `arg0` | `global` | The global object |
| `arg1` | `require` | Module resolution function |
| `arg2` | `metroImportDefault` | Helper for ESM default imports |
| `arg3` | `metroImportAll` | Helper for ESM namespace imports |
| `arg4` | `dependencyMap` | Array of absolute module IDs |

**Sources:** [crates/hbc-decomp/src/analysis/closure/info.rs:179-187](), [crates/hbc-decomp/src/analysis/metro/propagation/depmap_rewrite.rs:164-175]()

## Closure Naming Heuristics

When debug symbols are missing, names are recovered by analyzing how a captured variable is used across all functions that capture it.

### Cross-Function Aggregation
The `rename_closure_variables_cross_function` pass collects usage data for a specific parent slot from all sibling functions. If one sibling calls `closure_N.useState()`, the system can infer `React` as the name for that slot across all other siblings. [crates/hbc-decomp/src/transforms/var_naming/closure_definitions.rs:17-40]()

### Usage Analysis Patterns
The `infer_name_from_closure_usage` function applies several heuristics:

| Pattern | Inferred Name |
| :--- | :--- |
| Accessed methods: `.log`, `.warn`, `.error` | `logger` |
| Accessed hooks: `useState`, `useEffect` | `React` |
| Accessed properties: `jsx`, `jsxs` | `React` |
| Only property accessed is `.current` | `ref` |
| Heavy indexing (`slot[i]`) | `dependencyMap` or `table` |
| Spread usage (`...slot`) with no other access | `args` |

**Sources:** [crates/hbc-decomp/src/transforms/var_naming/closure_inference.rs:4-109]()

### Variable Recovery System Architecture
This diagram bridges the IR representation of closures to the naming recovery logic.

```mermaid
graph LR
    subgraph "Code Entity Space"
        SV["ClosureSlotValue"]
        CI["ClosureInfo"]
        CUI["ClosureUsageInfo"]
    end

    subgraph "Naming Logic (Natural Language Space)"
        IN["infer_name_from_closure_usage"]
        CNM["closure_name_from_method"]
        RH["React/Hook Heuristics"]
    end

    SV -- "stored in" --> CI
    CI -- "aggregated into" --> CUI
    CUI -- "input to" --> IN
    IN -- "uses" --> RH
    CNM -- "provides hints to" --> IN

    style SV stroke-dasharray: 5 5
    style CI stroke-dasharray: 5 5
    style CUI stroke-dasharray: 5 5
```
**Sources:** [crates/hbc-decomp/src/analysis/closure/info.rs:12-26](), [crates/hbc-decomp/src/transforms/var_naming/closure_usage.rs:103-115](), [crates/hbc-decomp/src/transforms/var_naming/closure_inference.rs:4-60]()

---

