<!-- source: DeepWiki mcp.deepwiki.com · repo SymbioticSec/hermes-decomp · extra page SSA, Propagation, and Simplification · fetched 2026-11-16 -->

# SSA, Propagation, and Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs](crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs)
- [crates/hbc-decomp/src/transforms/cleanup/mod.rs](crates/hbc-decomp/src/transforms/cleanup/mod.rs)
- [crates/hbc-decomp/src/transforms/inline/cleanup.rs](crates/hbc-decomp/src/transforms/inline/cleanup.rs)
- [crates/hbc-decomp/src/transforms/inline/strip_this.rs](crates/hbc-decomp/src/transforms/inline/strip_this.rs)
- [crates/hbc-decomp/src/transforms/objects.rs](crates/hbc-decomp/src/transforms/objects.rs)
- [crates/hbc-decomp/src/transforms/optimize/dead_assign.rs](crates/hbc-decomp/src/transforms/optimize/dead_assign.rs)
- [crates/hbc-decomp/src/transforms/propagate.rs](crates/hbc-decomp/src/transforms/propagate.rs)
- [crates/hbc-decomp/src/transforms/ssa.rs](crates/hbc-decomp/src/transforms/ssa.rs)

</details>



This section details the transformation passes responsible for converting raw, register-based Intermediate Representation (IR) into a clean, Static Single Assignment (SSA) form, followed by aggressive propagation and simplification. These passes are critical for recovering high-level variable structures from the heavily reused register sets typical of Hermes bytecode.

## SSA Conversion (Live Range Splitting)

The decompiler implements **Live Range Splitting** rather than a traditional SSA form with $\phi$ nodes. This approach is chosen for readability; since JavaScript lacks a native $\phi$ concept, avoiding them prevents the generation of "spaghetti code" or excessive temporary variables during a "De-SSA" phase [crates/hbc-decomp/src/transforms/ssa.rs:9-23]().

### Algorithm: Reaching Definitions + Union-Find
The conversion process in `transform_to_ssa` [crates/hbc-decomp/src/transforms/ssa.rs:29-31]() uses a two-pass algorithm:

1.  **Analysis and Unioning**: The system enumerates every register definition site in the CFG [crates/hbc-decomp/src/transforms/ssa.rs:51-69](). It then performs a pass where, for every register use, it unions all reaching definitions for that use [crates/hbc-decomp/src/transforms/ssa.rs:75-100](). Definitions are unified if they reconverge at a use (e.g., an `if/else` merge or a loop back-edge).
2.  **Renaming**: Every union-find class is assigned a fresh virtual register number (starting at 10000 to avoid collisions) [crates/hbc-decomp/src/transforms/ssa.rs:104-113](). All instructions are then rewritten to use these virtual names [crates/hbc-decomp/src/transforms/ssa.rs:122-175]().

This ensures that independent live ranges of the same physical register (e.g., `r0` used for a string, then later reused for an object) are split into distinct variables [crates/hbc-decomp/src/transforms/ssa.rs:42-46]().

**Sources:** [crates/hbc-decomp/src/transforms/ssa.rs:1-175]()

## Propagation Passes

Once the IR is in SSA form, propagation passes resolve data flow to eliminate redundant registers and reconstruct complex expressions.

### Global Invariant Resolution
Before SSA conversion, `resolve_global_reads` replaces register reads that only ever contain `globalThis` with the `globalThis` value itself [crates/hbc-decomp/src/transforms/propagate.rs:67-153](). This prevents the register allocator's aggressive reuse of the `globalThis` register from corrupting the SSA merge-freeze [crates/hbc-decomp/src/transforms/propagate.rs:60-66]().

### Constant and Copy Propagation
The `propagate` function iterates up to a configurable maximum (default 10) to reach a fixed point [crates/hbc-decomp/src/transforms/propagate.rs:15-53]().
*   **Global Invariants**: Substitutes registers defined exactly once as a Parameter, Global, or Constant across the entire CFG [crates/hbc-decomp/src/transforms/propagate.rs:22-38]().
*   **Cross-Block Copies**: `propagate_copies` handles register-to-register copies (`a = b`) where the source and use are in different blocks, such as loop latches [crates/hbc-decomp/src/transforms/propagate.rs:155-184]().

### Hermes "this" Stripping
In Hermes bytecode, every function call passes `this` as the first argument. The `strip_hermes_this` pass removes these ABI-mandated but semantically null arguments for non-method calls, allowing subsequent dead code elimination to clean up the registers [crates/hbc-decomp/src/transforms/inline/strip_this.rs:1-62]().

**Sources:** [crates/hbc-decomp/src/transforms/propagate.rs:1-184](), [crates/hbc-decomp/src/transforms/inline/strip_this.rs:1-62]()

## Object Literal Reconstruction

Hermes ≥97 emits object literals using a shape-table followed by `PutOwnBySlotIdx` instructions for non-serializable properties. The `transform_object_literals` pass reconstructs these into idiomatic JS literals [crates/hbc-decomp/src/transforms/objects.rs:5-11]().

| Step | Function | Description |
| :--- | :--- | :--- |
| 1 | `fold_slot_index_fills` | Folds `obj[N] = val` fills into the literal's Nth property placeholder [crates/hbc-decomp/src/transforms/objects.rs:89-143](). |
| 2 | Property Collection | Identifies `NewObject` calls and collects subsequent `PutProperty` calls [crates/hbc-decomp/src/transforms/objects.rs:24-53](). |
| 3 | Safety Check | Prevents folding if a register is assigned multiple times (unsafe to inline) [crates/hbc-decomp/src/transforms/objects.rs:20-43](). |
| 4 | Literal Inlining | `inline_single_use_literals` collapses nested objects like `{a: {b: 42}}` by inlining pure literals into their use sites [crates/hbc-decomp/src/transforms/objects.rs:76-82](). |

**Sources:** [crates/hbc-decomp/src/transforms/objects.rs:1-175]()

## Dead Code and Noise Elimination

The final stage of simplification removes artifacts generated by both the Hermes compiler and the decompiler's own recovery passes.

### Dead Assignment Elimination
`remove_dead_assignments` drops assignments to registers that are immediately overwritten without being read, provided the value being assigned has no side effects (e.g., is not a function call) [crates/hbc-decomp/src/transforms/optimize/dead_assign.rs:3-20]().

### Noise Cleanup
The `cleanup_noise` pass removes various artifacts [crates/hbc-decomp/src/transforms/inline/cleanup.rs:33-90]():
*   **Self-Assignments**: Removes `x = x` or `let Error = Error` (common in Babel global captures) [crates/hbc-decomp/src/transforms/inline/cleanup.rs:38-51]().
*   **NaN Checks**: Removes dead `while (x !== x)` loops generated by Hermes for NaN validation [crates/hbc-decomp/src/transforms/inline/cleanup.rs:69-73]().
*   **ESM Boilerplate**: Strips `if (!this) { ... }` interop guards where `this` is always undefined in ESM [crates/hbc-decomp/src/transforms/inline/cleanup.rs:82-87]().
*   **Empty Blocks**: `remove_empty_blocks` cleans up empty statement lists or `undefined` expressions left behind by other passes [crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs:5-21]().

**Sources:** [crates/hbc-decomp/src/transforms/optimize/dead_assign.rs:1-48](), [crates/hbc-decomp/src/transforms/inline/cleanup.rs:1-152](), [crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs:1-21]()

## Implementation Mapping

### Transformation Logic Flow
This diagram maps the high-level transformation goals to the specific implementation functions.

```mermaid
graph TD
    subgraph "SSA Conversion"
        SSA["transform_to_ssa"] --> Split["split_live_ranges"]
        Split --> RD["ReachingDefs::analyze"]
        Split --> UF["UnionFind"]
    end

    subgraph "Propagation Logic"
        Prop["propagate"] --> Global["global_invariant_copies"]
        Prop --> Block["propagate_block"]
        Prop --> Copies["propagate_copies"]
    end

    subgraph "Simplification"
        Clean["cleanup_noise"] --> ESM["remove_esm_boilerplate"]
        Clean --> Dead["remove_dead_assignments"]
        Clean --> Empty["remove_empty_blocks"]
    end

    SSA -- "Pre-SSA" --> GlobalRes["resolve_global_reads"]
    GlobalRes -- "SSA Form" --> Prop
    Prop -- "Clean IR" --> Clean
```
**Sources:** [crates/hbc-decomp/src/transforms/ssa.rs:29-48](), [crates/hbc-decomp/src/transforms/propagate.rs:15-67](), [crates/hbc-decomp/src/transforms/inline/cleanup.rs:33-93](), [crates/hbc-decomp/src/transforms/cleanup/empty_blocks.rs:5-11]()

### IR Entity Association
This diagram bridges the IR data structures with the transformation entities that manipulate them.

```mermaid
graph LR
    STMT["Statement"] -- "Target" --> AT["AssignTarget::Register"]
    STMT -- "Value" --> EXPR["Expression"]
    
    EXPR -- "Literal Reconstruct" --> OBJ["Expression::Object"]
    EXPR -- "Propagation" --> VAL["Value::Constant"]
    
    DS["DefSite"] -- "Tracks" --> AT
    RD_ANALYZE["ReachingDefs"] -- "Maps" --> DS
    
    subgraph "Code Entities"
        OBJ_TRANS["transform_object_literals"]
        SSA_TRANS["split_live_ranges"]
        PROP_TRANS["propagate"]
    end
    
    SSA_TRANS -- "Uses" --> RD_ANALYZE
    OBJ_TRANS -- "Produces" --> OBJ
    PROP_TRANS -- "Substitutes" --> VAL
```
**Sources:** [crates/hbc-decomp/src/ir/mod.rs:1-10](), [crates/hbc-decomp/src/transforms/ssa.rs:47-65](), [crates/hbc-decomp/src/transforms/objects.rs:5-62](), [crates/hbc-decomp/src/transforms/propagate.rs:1-38]()

---

