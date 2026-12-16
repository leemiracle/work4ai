<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · extra page Metro Module Detection and Propagation · fetched 2026-11-16 -->

# Metro Module Detection and Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp-cli/src/tui/content.rs](crates/hbc-decomp-cli/src/tui/content.rs)
- [crates/hbc-decomp/src/analysis/ipa/graph.rs](crates/hbc-decomp/src/analysis/ipa/graph.rs)
- [crates/hbc-decomp/src/analysis/ipa/structs.rs](crates/hbc-decomp/src/analysis/ipa/structs.rs)
- [crates/hbc-decomp/src/analysis/metro/detection.rs](crates/hbc-decomp/src/analysis/metro/detection.rs)
- [crates/hbc-decomp/src/analysis/metro/mod.rs](crates/hbc-decomp/src/analysis/metro/mod.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs](crates/hbc-decomp/src/analysis/metro/propagation/mod.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/phases.rs](crates/hbc-decomp/src/analysis/metro/propagation/phases.rs)
- [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs](crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs)
- [crates/hbc-decomp/src/analysis/metro/registry.rs](crates/hbc-decomp/src/analysis/metro/registry.rs)
- [crates/hbc-decomp/src/transforms/chain_access/mod.rs](crates/hbc-decomp/src/transforms/chain_access/mod.rs)
- [crates/hbc-decomp/src/transforms/chain_access/usage.rs](crates/hbc-decomp/src/transforms/chain_access/usage.rs)
- [crates/hbc-decomp/src/transforms/class_patterns/analyzer/emit.rs](crates/hbc-decomp/src/transforms/class_patterns/analyzer/emit.rs)
- [crates/hbc-decomp/src/transforms/cleanup/advanced.rs](crates/hbc-decomp/src/transforms/cleanup/advanced.rs)
- [crates/hbc-decomp/src/transforms/cleanup/chain.rs](crates/hbc-decomp/src/transforms/cleanup/chain.rs)
- [crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs](crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs)

</details>



The `hermes-decomp` library includes a specialized analysis subsystem for identifying and reconstructing the structure of **Metro** (React Native) bundles. Metro bundles are characterized by a large top-level function that executes a sequence of module definitions, typically involving a "factory" function for each module and a dependency map.

## Overview of Metro Detection

Metro detection begins during the initial analysis of the bundle's entry point. The decompiler looks for calls to the Metro module definition function (often named `__d` or `define` in the source, but appearing as anonymous calls in the bytecode).

### Data Structures

The primary container for Metro-specific information is the `MetroRegistry` [crates/hbc-decomp/src/analysis/metro/registry.rs]().

| Type | Description |
| :--- | :--- |
| `MetroRegistry` | Stores the mapping of module IDs to `MetroModule` metadata and function IDs to modules. |
| `MetroModule` | Contains the module's ID, its backing `function_id`, its recovered name, and its list of dependencies. |
| `FactoryRoles` | Tracks the parameter indices for standard Metro factory arguments: `global`, `require`, `module`, `exports`, and `dependencyMap`. |

### Detection Logic
The `MetroDetector` scans the top-level statements of the entry function to identify module definitions [crates/hbc-decomp/src/analysis/metro/detection.rs]().

1.  **Pattern Matching**: It identifies calls that follow the Metro definition signature: `define(factory_func, module_id, dependency_array)`.
2.  **Role Assignment**: It determines the `FactoryRoles` for each module. Metro factories typically receive parameters in a fixed order (e.g., `(global, require, module, exports, dependencyMap)`), but this can vary. The decompiler uses the parameter count and usage patterns to assign these roles [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:39-46]().

## Module Name Propagation

Because Metro bundles often strip original file paths, `hermes-decomp` employs a multi-phase propagation strategy to recover meaningful module names. This is orchestrated by `propagate_module_names` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:67-71]().

### Propagation Phases

| Phase | Logic | Implementation |
| :--- | :--- | :--- |
| **0: Reverse Require** | Scans all factories for `varName = require(id)`. If `varName` is meaningful (e.g., `AuthService`), it votes to name module `id` as "AuthService". | `reverse_require_naming` [crates/hbc-decomp/src/analysis/metro/propagation/phases.rs:17-20]() |
| **0b: Body Inference** | Analyzes the exported properties and internal string constants of a module to guess its name. | `infer_module_name_from_stmts` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:21]() |
| **0c: Re-export** | If a module simply does `module.exports = require(other)`, it inherits the name of `other`. | `propagate_reexport_names` [crates/hbc-decomp/src/analysis/metro/propagation/phases.rs:142-145]() |
| **0d: Chain Naming** | Thin wrappers around a single dependency inherit that dependency's name through iterative convergence. | [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:109-140]() |
| **1: Closure Sync** | Propagates recovered names into `ClosureContext` so that captured modules (e.g., `closure_1`) are renamed to the module name. | `propagate_module_names_to_closures` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:161]() |

### Meaningful Name Validation
To avoid naming modules after generic registers or temporary variables, the system filters names through `is_meaningful_require_name` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:53-65](). It rejects:
*   Single-letter names.
*   Register patterns (e.g., `r0`, `v123`).
*   Generic prefixes like `tmp`, `arg`, or `module_` [crates/hbc-decomp/src/analysis/metro/mod.rs:9-17]().
*   Common JS terms like `exports`, `default`, or `Object` [crates/hbc-decomp/src/analysis/metro/mod.rs:20-31]().

## Dependency Map and Require Resolution

Metro modules resolve dependencies via a `dependencyMap` array passed to the factory. A call to `require(0)` inside a factory does not necessarily mean "require module 0"; it means "require the module at index 0 of this module's dependency map."

### Resolution Logic
The `resolve_require_module` function [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs:8-14]() handles three primary cases:

1.  **Direct ID**: `require(123)` where 123 is a literal integer [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs:34-36]().
2.  **Map Lookup**: `require(dependencyMap[0])`. The system identifies `dependencyMap` via `FactoryRoles` and looks up the absolute ID at index 0 in the `MetroModule.dependencies` list [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs:72-103]().
3.  **Interop Wrappers**: Handles patterns like `_interopDefault(require(123))` by recursing into the arguments [crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs:95-102]().

### Late Dependency Map Rewriting
After `ClosureContext` is fully resolved, the decompiler performs a late pass `rewrite_dependency_maps_late` [crates/hbc-decomp/src/analysis/metro/propagation/mod.rs:11](). This replaces numeric indices in the IR (e.g., `dependencyMap[5]`) with the actual recovered module name or absolute ID, making the resulting JavaScript more readable.

## Architectural Data Flow

The following diagram illustrates how Metro metadata flows from the initial detection in the entry function through the propagation phases to final code generation.

### Metro Analysis Pipeline
```mermaid
graph TD
    subgraph "Detection Phase"
        ENTRY["Entry Function IR"] --> DETECTOR["MetroDetector::analyze_statements"]
        DETECTOR --> REGISTRY["MetroRegistry"]
        DETECTOR --> ROLES["FactoryRoles"]
    end

    subgraph "Propagation Phase"
        REGISTRY --> REV_REQ["reverse_require_naming"]
        REV_REQ --> VOTE["Name Voting & Filtering"]
        VOTE --> INF["infer_module_name_from_stmts"]
        INF --> REEXP["propagate_reexport_names"]
    end

    subgraph "Transformation & Codegen"
        REEXP --> CLO_SYNC["propagate_module_names_to_closures"]
        CLO_SYNC --> REWRITE["rewrite_dependency_maps_late"]
        REWRITE --> CG["Codegen::lookup_module_name"]
        CG --> JS["Final JavaScript"]
    end

    Sources["Sources: crates/hbc-decomp/src/analysis/metro/propagation/mod.rs, crates/hbc-decomp/src/analysis/metro/registry.rs"]
```

### Require Resolution Data Flow
This diagram bridges the Natural Language concept of "resolving a dependency" to the specific code entities involved in the process.

```mermaid
graph LR
    subgraph "Input IR"
        CALL["Expression::Call"]
        ARG["Expression::Member"]
    end

    subgraph "Resolution Logic"
        RES["resolve_require_module"]
        ROLES_CHECK["FactoryRoles::is_require_param"]
        DEP_CHECK["is_dep_array_param_idx"]
    end

    subgraph "Metadata Access"
        MOD["MetroModule"]
        DEPS["module.dependencies: Vec<u32>"]
    end

    CALL --> RES
    ARG --> RES
    RES --> ROLES_CHECK
    RES --> DEP_CHECK
    DEP_CHECK -- "if index matches" --> MOD
    MOD --> DEPS
    DEPS -- "returns absolute ID" --> RES

    Sources["Sources: crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs, crates/hbc-decomp/src/analysis/metro/registry.rs"]
```

## ESM and Interop Handling

In bundles using ES Modules, Metro often generates boilerplate for `__esModule` flags and interop wrappers.

*   **Boilerplate Detection**: `Codegen` identifies `Object.defineProperty(exports, "__esModule", ...)` and skips it during generation [crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs:134-145]().
*   **Interop Wrappers**: Functions like `_interopRequireDefault` are detected and simplified. In ESM mode, the decompiler can often bypass these wrappers entirely, as the imports handle the default unwrapping [crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs:167-173]().

Sources:
- `crates/hbc-decomp/src/analysis/metro/mod.rs`
- `crates/hbc-decomp/src/analysis/metro/registry.rs`
- `crates/hbc-decomp/src/analysis/metro/detection.rs`
- `crates/hbc-decomp/src/analysis/metro/propagation/mod.rs`
- `crates/hbc-decomp/src/analysis/metro/propagation/phases.rs`
- `crates/hbc-decomp/src/analysis/metro/propagation/require_resolution.rs`
- `crates/hbc-decomp/src/transforms/codegen/esm_boilerplate.rs`

---

