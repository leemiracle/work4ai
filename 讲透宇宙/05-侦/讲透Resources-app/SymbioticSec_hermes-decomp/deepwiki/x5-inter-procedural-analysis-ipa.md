<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · extra page Inter-Procedural Analysis (IPA) · fetched 2026-11-16 -->

# Inter-Procedural Analysis (IPA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/tui/modules.rs](crates/hbc-decomp-cli/src/tui/modules.rs)
- [crates/hbc-decomp/src/analysis/ipa/error_string_hints.rs](crates/hbc-decomp/src/analysis/ipa/error_string_hints.rs)
- [crates/hbc-decomp/src/analysis/ipa/graph.rs](crates/hbc-decomp/src/analysis/ipa/graph.rs)
- [crates/hbc-decomp/src/analysis/ipa/inference.rs](crates/hbc-decomp/src/analysis/ipa/inference.rs)
- [crates/hbc-decomp/src/analysis/ipa/mod.rs](crates/hbc-decomp/src/analysis/ipa/mod.rs)
- [crates/hbc-decomp/src/analysis/ipa/resolution.rs](crates/hbc-decomp/src/analysis/ipa/resolution.rs)
- [crates/hbc-decomp/src/analysis/ipa/structs.rs](crates/hbc-decomp/src/analysis/ipa/structs.rs)
- [crates/hbc-decomp/src/analysis/ipa/traversal.rs](crates/hbc-decomp/src/analysis/ipa/traversal.rs)
- [crates/hbc-decomp/src/analysis/metro/detection.rs](crates/hbc-decomp/src/analysis/metro/detection.rs)
- [crates/hbc-decomp/src/analysis/metro/registry.rs](crates/hbc-decomp/src/analysis/metro/registry.rs)
- [crates/hbc-decomp/src/disasm.rs](crates/hbc-decomp/src/disasm.rs)
- [crates/hbc-decomp/src/file/parser/helpers.rs](crates/hbc-decomp/src/file/parser/helpers.rs)
- [crates/hbc-decomp/src/file/parser/instructions.rs](crates/hbc-decomp/src/file/parser/instructions.rs)
- [crates/hbc-decomp/src/ir/builder/ir_builder.rs](crates/hbc-decomp/src/ir/builder/ir_builder.rs)
- [crates/hbc-decomp/src/transforms/inline/declarations.rs](crates/hbc-decomp/src/transforms/inline/declarations.rs)
- [crates/hbc-decomp/src/transforms/inline/mod.rs](crates/hbc-decomp/src/transforms/inline/mod.rs)

</details>



Inter-Procedural Analysis (IPA) is a global analysis phase in `hbc-decomp` that operates across function boundaries to recover semantic information lost during compilation to Hermes bytecode. Its primary goals are to recover descriptive parameter names, resolve property access on modules, and identify dead code across the entire bundle [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-51]().

## Overview of the IPA Pipeline

The IPA pass is orchestrated by `run_ipa` and proceeds through three major phases: structural collection, local inference, and global propagation [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-200]().

### IPA Data Flow and Execution

The following diagram illustrates how information flows from raw IR through various hint providers into the final `GlobalAnalysis` struct.

**Diagram: IPA Information Flow**
```mermaid
graph TD
    subgraph "Phase 1: Collection"
        A["IR Functions (BTreeMap<u32, Vec<Statement>>)"] --> B["traversal::collect_info"]
        B --> C["CallGraph Construction"]
        B --> D["ParamLink Discovery"]
        B --> E["Initial Call Site Hints"]
    end

    subgraph "Phase 2: Local Inference"
        A --> F["body_hints::infer_param_names_from_body"]
        A --> G["error_string_hints::hints_from_error_strings"]
        F --> H["Self-Param Hints"]
        G --> H
    end

    subgraph "Phase 3: Global Propagation"
        E --> I["inference::vote_on_names"]
        H --> I
        I --> J["Topological Propagation (Top-Down)"]
        J --> K["Topological Propagation (Bottom-Up)"]
    end

    K --> L["GlobalAnalysis Output"]
    
    style L stroke-width:4px
```
Sources: [crates/hbc-decomp/src/analysis/ipa/mod.rs:41-200](), [crates/hbc-decomp/src/analysis/ipa/traversal.rs:33-58](), [crates/hbc-decomp/src/analysis/ipa/inference.rs:5-15]()

## Parameter Name Recovery

Hermes bytecode strips parameter names, referring to them only by index (e.g., `arg0`, `arg1`). IPA recovers these names using three primary heuristics:

### 1. Call-Site Voting
When a function is called, the decompiler looks at the expressions passed as arguments. If a variable named `email` is passed to `arg0` of `function_123`, a hint is generated [crates/hbc-decomp/src/analysis/ipa/inference.rs:7-15](). The `vote_on_names` function aggregates these hints across all call sites, discarding generic names (like `r0`, `tmp`, `arg`) and selecting the most frequent descriptive name [crates/hbc-decomp/src/analysis/ipa/inference.rs:16-50]().

### 2. Body Usage Hints
The decompiler analyzes how a parameter is used within its own function body:
*   **Object Property Hints**: If a parameter is used as `arg0.username`, it suggests `arg0` is a `user` or `username` [crates/hbc-decomp/src/analysis/ipa/inference.rs:58-79]().
*   **Error String Hints**: If a function contains `throw new Error("invalid email")` and uses `arg0` nearby, `email` is extracted as a hint [crates/hbc-decomp/src/analysis/ipa/error_string_hints.rs:12-18]().
*   **Well-known Callbacks**: Parameters for callbacks in methods like `map`, `filter`, or `then` are assigned standard names like `item`, `index`, or `result` [crates/hbc-decomp/src/analysis/ipa/traversal.rs:151-168]().

### 3. Topological Propagation
Once initial names are established, they are propagated through the `CallGraph` using `ParamLink` structures [crates/hbc-decomp/src/analysis/ipa/structs.rs:25-30](). A `ParamLink` exists when `function A` passes its own `arg0` directly to `function B`'s `arg1` [crates/hbc-decomp/src/analysis/ipa/mod.rs:139-142]().
*   **Top-Down**: Caller names propagate to callees [crates/hbc-decomp/src/analysis/ipa/mod.rs:149-174]().
*   **Bottom-Up**: Callee names propagate back to callers [crates/hbc-decomp/src/analysis/ipa/mod.rs:176-200]().

Sources: [crates/hbc-decomp/src/analysis/ipa/inference.rs:5-50](), [crates/hbc-decomp/src/analysis/ipa/error_string_hints.rs:7-18](), [crates/hbc-decomp/src/analysis/ipa/mod.rs:148-200]()

## Callee and Property Resolution

IPA must resolve what function is being called even when the call is indirect (e.g., `mod.export()`). This is handled by `resolve_callee` in `resolution.rs` [crates/hbc-decomp/src/analysis/ipa/resolution.rs:11-70]().

**Diagram: Callee Resolution Logic**
```mermaid
flowchart TD
    Start["resolve_callee(Expression)"] --> Type{Expression Type}
    
    Type -- "Function { id }" --> Direct["Return id"]
    
    Type -- "Member { object, property }" --> Member["get_base_name(object)"]
    Member --> DefCheck{"Is base a Module?"}
    DefCheck -- Yes --> Metro["Lookup property in MetroRegistry.exports"]
    DefCheck -- No --> NameIndex["Lookup property name in FunctionNameIndex"]
    
    Type -- "Value::Variable(name)" --> VarCheck{"Is name in Defs?"}
    VarCheck -- Yes --> DefResolve["Resolve Definition (Function/Module)"]
    VarCheck -- No --> UniqueCheck["Is name unique in FunctionNameIndex?"]
    
    UniqueCheck -- Yes --> Final["Return unique ID"]
    UniqueCheck -- No --> Fail["Return None"]
    
    Metro --> Final
    NameIndex --> Final
```
Sources: [crates/hbc-decomp/src/analysis/ipa/resolution.rs:11-70](), [crates/hbc-decomp/src/analysis/ipa/traversal.rs:91-147]()

### Key Resolution Components
| Component | Role | File Reference |
| :--- | :--- | :--- |
| `Definition` | Enum tracking if a register/variable holds a Function, Module, or Global | [crates/hbc-decomp/src/analysis/ipa/traversal.rs:10-22]() |
| `FunctionNameIndex` | A map from string names to all function IDs sharing that name | [crates/hbc-decomp/src/analysis/ipa/resolution.rs:9-9]() |
| `MetroRegistry` | Maps module IDs to their exports and names | [crates/hbc-decomp/src/analysis/ipa/mod.rs:25-25]() |
| `collect_definitions` | Scans statements to populate the local `defs` map | [crates/hbc-decomp/src/analysis/ipa/traversal.rs:60-89]() |

Sources: [crates/hbc-decomp/src/analysis/ipa/traversal.rs:10-89](), [crates/hbc-decomp/src/analysis/ipa/resolution.rs:1-20]()

## Implementation Details

### The CallGraph
The `CallGraph` tracks directed edges between function IDs. It is used to compute the topological order (post-order) required for efficient name propagation [crates/hbc-decomp/src/analysis/ipa/mod.rs:144-146](). It also identifies "dead code" by finding functions that are never reachable from the entry point or exported modules [crates/hbc-decomp/src/analysis/ipa/mod.rs:202-205]().

### Convergence and Constraints
*   **MAX_PARAM_SLOTS**: To prevent memory exhaustion from corrupt bytecode, parameter analysis is capped at 65,536 slots [crates/hbc-decomp/src/analysis/ipa/mod.rs:21-21]().
*   **MAX_PARAM_LINK_ITERATIONS**: Fixed-point propagation is limited to 20 iterations to guarantee termination, though most bundles converge in 2-5 [crates/hbc-decomp/src/analysis/ipa/mod.rs:27-29]().
*   **Generic Name Filtering**: The `is_generic_name` utility prevents names like `temp`, `val`, or `_` from being propagated as semantic parameter names [crates/hbc-decomp/src/analysis/ipa/inference.rs:141-162]().

Sources: [crates/hbc-decomp/src/analysis/ipa/mod.rs:21-205](), [crates/hbc-decomp/src/analysis/ipa/inference.rs:141-162]()

---

