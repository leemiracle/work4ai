<!-- source: DeepWiki mcp.deepwiki.com · repo 19h/chernobog · page 4 Control-Flow and Ctree Handlers · fetched 2026-11-16 -->

# Control-Flow and Ctree Handlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deobf/analysis/arch_utils.cpp](src/deobf/analysis/arch_utils.cpp)
- [src/deobf/analysis/arch_utils.h](src/deobf/analysis/arch_utils.h)
- [src/deobf/analysis/opaque_eval.cpp](src/deobf/analysis/opaque_eval.cpp)
- [src/deobf/analysis/opaque_eval.h](src/deobf/analysis/opaque_eval.h)
- [src/deobf/analysis/pattern_match.cpp](src/deobf/analysis/pattern_match.cpp)
- [src/deobf/analysis/pattern_match.h](src/deobf/analysis/pattern_match.h)
- [src/deobf/deobf_types.h](src/deobf/deobf_types.h)
- [src/deobf/handlers/ctree_indirect_call.cpp](src/deobf/handlers/ctree_indirect_call.cpp)
- [src/deobf/handlers/ctree_switch_fold.cpp](src/deobf/handlers/ctree_switch_fold.cpp)
- [src/deobf/handlers/ctree_switch_fold.h](src/deobf/handlers/ctree_switch_fold.h)
- [src/deobf/handlers/deflatten.cpp](src/deobf/handlers/deflatten.cpp)
- [src/deobf/handlers/deflatten.h](src/deobf/handlers/deflatten.h)
- [src/deobf/handlers/hikari_wrapper.cpp](src/deobf/handlers/hikari_wrapper.cpp)
- [src/deobf/handlers/identity_call.cpp](src/deobf/handlers/identity_call.cpp)
- [src/deobf/handlers/identity_call.h](src/deobf/handlers/identity_call.h)
- [src/deobf/handlers/recurrent_switch.h](src/deobf/handlers/recurrent_switch.h)

</details>



This page provides a high-level overview of the control-flow and ctree-level deobfuscation handlers located in `src/deobf/handlers/` [src/deobf/handlers/:1-1](). These handlers are responsible for recovering obfuscated control flow, resolving indirect branches and calls, and performing ctree-level transformations such as constant folding and string decryption. They operate on either IDA's microcode (MBA) or Hex-Rays' ctree representation to simplify and deobfuscate the binary.

The handlers often employ a multi-phase approach, performing initial analysis at an early microcode maturity level and applying transformations at a later, more stable maturity. This ensures that complex analyses, such as control flow flattening recovery, can gather sufficient information before modifying the control flow graph.

## Control Flow Flattening Recovery

Control Flow Flattening (CFF) is a common obfuscation technique that transforms a function's control flow into a state machine, typically implemented with a dispatcher loop and a switch statement. The `deflatten_handler_t` [src/deobf/handlers/deflatten.h:80]() is designed to detect and recover the original control flow from such flattened structures.

The recovery process involves:
1.  **Detection**: Identifying dispatcher blocks and the state variable that controls the flow [src/deobf/handlers/deflatten.cpp:53-60](). This often involves recognizing "Hikari state constants" [src/deobf/handlers/deflatten.cpp:69-139]() which are distinctive constant patterns used by obfuscators.
2.  **Symbolic Execution**: Using Z3-based symbolic execution to determine state transitions within the dispatcher and case blocks [src/deobf/handlers/deflatten.h:11-28]().
3.  **CFG Reconstruction**: Mapping the recovered state transitions back to the original control flow graph.
4.  **Microcode Modification**: Modifying the microcode to bypass the dispatcher, replacing indirect jumps with direct branches to the correct target blocks.

This handler uses a two-phase approach: `analyze_and_store` [src/deobf/handlers/deflatten.h:90]() at an early maturity (e.g., `MMAT_PREOPTIMIZED`) to gather transition information, and `apply_deferred` [src/deobf/handlers/deflatten.h:93]() at a later, more stable maturity (e.g., `MMAT_LOCOPT`) to apply the structural changes.

For details, see [Control Flow Flattening Recovery](#4.1).

Sources:
- `src/deobf/handlers/deflatten.cpp`
- `src/deobf/handlers/deflatten.h`
- `src/deobf/analysis/pattern_match.cpp`
- `src/deobf/analysis/pattern_match.h`

## Indirect Calls, Branches and Pointers

Obfuscators frequently use indirect calls, branches, and pointers to hide true control flow and data references. This category of handlers focuses on resolving these indirections.

### Identity Calls and Trampolines

The `identity_call_handler_t` [src/deobf/handlers/identity_call.h:43]() addresses a specific obfuscation pattern where a function calls an "identity function" (a function that simply returns its first argument) with a global pointer as an argument. The return value of the identity function is then used for an indirect call or jump.

The handler performs the following steps:
1.  **Identity Function Detection**: Identifies functions that act as identity functions (e.g., `mov rax, rdi; ret` on x86-64 or `ret` on ARM64) [src/deobf/handlers/identity_call.cpp:102-134]().
2.  **Pattern Matching**: Detects calls to these identity functions where the argument is a global pointer [src/deobf/handlers/identity_call.cpp:149-151]().
3.  **Pointer Resolution**: Resolves the global pointer, potentially following chains of pointers or trampolines, to find the ultimate target address [src/deobf/handlers/identity_call.h:70-75]().
4.  **Deferred Application**: Stores the resolved targets and applies the deobfuscation at a later stage to ensure microcode stability [src/deobf/handlers/identity_call.cpp:168-180]().

### Ctree Indirect Call Resolution

The `ctree_indirect_call_handler_t` [src/deobf/handlers/ctree_indirect_call.cpp:160]() operates at the ctree level to resolve indirect calls that follow a specific pattern, often seen in Hikari. This pattern typically involves a call to an expression like `(func_type*)(table[idx] - offset)` [src/deobf/handlers/ctree_indirect_call.cpp:30-35](). The handler identifies these patterns and attempts to resolve the target function by calculating the effective address from the table, index, and offset.

For details, see [Indirect Calls, Branches and Pointers](#4.2).

Sources:
- `src/deobf/handlers/identity_call.cpp`
- `src/deobf/handlers/identity_call.h`
- `src/deobf/handlers/ctree_indirect_call.cpp`
- `src/deobf/analysis/arch_utils.cpp`

## Constant Folding and Global Constants

This set of handlers focuses on simplifying expressions by evaluating constants and resolving references to global constant data.

### Opaque Predicate Evaluation

The `opaque_eval_t` [src/deobf/analysis/opaque_eval.h:26]() class is crucial for evaluating conditions that are designed to be opaque (always true or always false) but appear complex due to obfuscation. It uses a two-tier approach:
1.  **Fast Constant Propagation**: For simple expressions, it directly evaluates operands to determine if a condition is constant [src/deobf/analysis/opaque_eval.cpp:55-199]().
2.  **Z3 Symbolic Evaluation**: For more complex expressions involving global constants or intricate logic, it leverages the Z3 SMT solver to symbolically evaluate the condition and determine its constant nature [src/deobf/analysis/opaque_eval.h:48-57](). This is particularly useful for conditions that depend on "global constants" [src/deobf/analysis/opaque_eval.h:10-12]() whose values are known at analysis time.

### Ctree Switch Folding

The `ctree_switch_fold_handler_t` [src/deobf/handlers/ctree_switch_fold.h:10]() aims to simplify `switch` statements in the ctree where the switch expression can be resolved to a constant value. If the switch expression is constant, the handler can replace the entire `switch` statement with the body of the corresponding case [src/deobf/handlers/ctree_switch_fold.cpp:174-175](). This eliminates dead code and simplifies the control flow.

For details, see [Constant Folding and Global Constants](#4.3).

Sources:
- `src/deobf/analysis/opaque_eval.cpp`
- `src/deobf/analysis/opaque_eval.h`
- `src/deobf/handlers/ctree_switch_fold.cpp`
- `src/deobf/handlers/ctree_switch_fold.h`

## String Decryption and Annotation

Obfuscators often encrypt strings to prevent static analysis. This handler is responsible for identifying encrypted strings, decrypting them, and annotating the decompiled output.

The `ctree_string_decrypt` handler (not fully shown in provided files, but implied by the child page title) would typically:
1.  **Pattern Recognition**: Identify common string encryption patterns in the ctree, such as calls to decryption routines (e.g., `CCCrypt` or custom algorithms).
2.  **Decryption**: Execute or simulate the decryption logic to recover the plaintext string.
3.  **Annotation**: Replace the encrypted string expression in the ctree with the decrypted string, or add comments to the decompilation. This includes handling various string forms like `CFString` and reconstructing `char-store` operations.
4.  **Runtime Use-String Annotations**: Potentially integrate with runtime analysis to confirm or discover string usage.

For details, see [String Decryption and Annotation](#4.4).

Sources:
- `src/deobf/deobf_types.h` (for `OBF_STRING_ENC` and `decrypted_strings`)

## Handler Interaction Diagram

```mermaid
graph TD
    A[Microcode Deobfuscation Engine] --> B{MBA Handlers};
    A --> C{Ctree Handlers};

    subgraph MBA Handlers
        B1[deflatten_handler_t]
        B2[identity_call_handler_t]
        B3[opaque_eval_t]
    end

    subgraph Ctree Handlers
        C1[ctree_indirect_call_handler_t]
        C2[ctree_switch_fold_handler_t]
        C3[ctree_string_decrypt_handler_t]
    end

    B1 -- "Detects Flattening (pattern_match::detect_flatten_pattern)" --> B1_1[pattern_match.cpp]
    B1 -- "Evaluates Opaque Predicates (opaque_eval_t::check_opaque_predicate)" --> B3
    B1 -- "Uses Z3 Solver" --> Z[z3_solver.h]

    B2 -- "Detects Identity Functions (arch::analyze_identity_function)" --> B2_1[arch_utils.cpp]
    B2 -- "Resolves Pointer Chains (identity_call_handler_t::resolve_trampoline_chain)" --> B2_2[ida_memory.h]

    B3 -- "Evaluates Microcode Operands (opaque_eval_t::eval_mop)" --> B3_1[mop_t]
    B3 -- "Uses Z3 Solver" --> Z

    C1 -- "Finds Indirect Call Patterns (indirect_call_finder_t)" --> C1_1[cexpr_t]
    C1 -- "Resolves Global Pointers (ida_memory.h)" --> B2_2

    C2 -- "Evaluates Switch Expression (try_eval_switch_expr)" --> C2_1[cexpr_t]
    C2 -- "Finds Case Values (find_case_value)" --> C2_2[ccases_t]

    C3 -- "Detects String Encryption Patterns" --> C3_1[cexpr_t]
    C3 -- "Performs Decryption" --> C3_2[Decryption Logic]
    C3 -- "Annotates Ctree" --> C3_3[cfunc_t]

    B1 --> D[deobf_ctx_t]
    B2 --> D
    C1 --> D
    C2 --> D
    C3 --> D

    style B1 fill:#ace,stroke:#ace,stroke-width:2px
    style B2 fill:#ace,stroke:#ace,stroke-width:2px
    style B3 fill:#ace,stroke:#ace,stroke-width:2px
    style C1 fill:#eac,stroke:#eac,stroke-width:2px
    style C2 fill:#eac,stroke:#eac,stroke-width:2px
    style C3 fill:#eac,stroke:#eac,stroke-width:2px
    style D fill:#f9f,stroke:#f9f,stroke-width:2px
    style Z fill:#cfc,stroke:#cfc,stroke-width:2px
    style B1_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style B2_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style B2_2 fill:#cfc,stroke:#cfc,stroke-width:2px
    style B3_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C1_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C2_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C2_2 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C3_1 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C3_2 fill:#cfc,stroke:#cfc,stroke-width:2px
    style C3_3 fill:#cfc,stroke:#cfc,stroke-width:2px
```
**Diagram 1: Control-Flow and Ctree Handler Interactions**

Sources:
- `src/deobf/handlers/deflatten.cpp`
- `src/deobf/handlers/deflatten.h`
- `src/deobf/handlers/identity_call.cpp`
- `src/deobf/handlers/identity_call.h`
- `src/deobf/handlers/ctree_indirect_call.cpp`
- `src/deobf/handlers/ctree_switch_fold.cpp`
- `src/deobf/analysis/opaque_eval.cpp`
- `src/deobf/analysis/opaque_eval.h`
- `src/deobf/analysis/pattern_match.cpp`
- `src/deobf/analysis/arch_utils.cpp`
- `src/deobf/deobf_types.h`

## Deobfuscation Context (`deobf_ctx_t`)

The `deobf_ctx_t` [src/deobf/deobf_types.h:66]() structure serves as the central context for all deobfuscation handlers. It maintains the state of the current analysis, including the microcode array (`mba`), the cfunction (`cfunc`), and various statistics and detected obfuscation types.

```mermaid
classDiagram
    class deobf_ctx_t {
        +mbl_array_t* mba
        +cfunc_t* cfunc
        +ea_t func_ea
        +uint32_t detected_obf
        +map~ea_t, string~ decrypted_strings
        +set~ea_t~ ambiguous_decrypted_strings
        +map~ea_t, uint64_t~ decrypted_consts
        +int blocks_merged
        +int branches_simplified
        +int strings_decrypted
        +int consts_decrypted
        +int expressions_simplified
        +int indirect_resolved
        +int mba_simplified
        +int chains_simplified
        +int opaque_jumps_resolved
        +int z3_consts_recovered
        +int peephole_opts
    }

    class mbl_array_t
    class cfunc_t
    class ea_t
    class string
    class uint64_t

    deobf_ctx_t -- mbl_array_t : "has"
    deobf_ctx_t -- cfunc_t : "has"
    deobf_ctx_t -- ea_t : "has"
    deobf_ctx_t -- string : "stores"
    deobf_ctx_t -- uint64_t : "stores"
```
**Diagram 2: `deobf_ctx_t` Structure**

The `detected_obf` [src/deobf/deobf_types.h:73]() field is a bitmap that tracks the types of obfuscation detected, such as `OBF_FLATTENED`, `OBF_INDIRECT_CALL`, `OBF_OPAQUE_JUMP`, and `OBF_STRING_ENC` [src/deobf/deobf_types.h:37-61](). This allows handlers to coordinate and apply specific deobfuscation strategies based on the identified obfuscation techniques.

Sources:
- `src/deobf/deobf_types.h`

---

