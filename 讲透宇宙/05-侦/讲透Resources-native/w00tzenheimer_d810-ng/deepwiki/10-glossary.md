<!-- source: DeepWiki mcp.deepwiki.com · repo w00tzenheimer/d810-ng · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [ida-plugin.json](ida-plugin.json)
- [pyproject.toml](pyproject.toml)
- [src/d810/__init__.py](src/d810/__init__.py)
- [src/d810/core/project.py](src/d810/core/project.py)
- [src/d810/expr/ast.py](src/d810/expr/ast.py)
- [src/d810/expr/emulator.py](src/d810/expr/emulator.py)
- [src/d810/expr/p_ast.py](src/d810/expr/p_ast.py)
- [src/d810/expr/utils.py](src/d810/expr/utils.py)
- [src/d810/expr/z3_utils.py](src/d810/expr/z3_utils.py)
- [src/d810/hexrays/cfg_utils.py](src/d810/hexrays/cfg_utils.py)
- [src/d810/hexrays/deferred_modifier.py](src/d810/hexrays/deferred_modifier.py)
- [src/d810/hexrays/hexrays_formatters.py](src/d810/hexrays/hexrays_formatters.py)
- [src/d810/hexrays/hexrays_helpers.py](src/d810/hexrays/hexrays_helpers.py)
- [src/d810/hexrays/hexrays_hooks.py](src/d810/hexrays/hexrays_hooks.py)
- [src/d810/hexrays/ida_utils.py](src/d810/hexrays/ida_utils.py)
- [src/d810/hexrays/tracker.py](src/d810/hexrays/tracker.py)
- [src/d810/manager.py](src/d810/manager.py)
- [src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py](src/d810/optimizers/microcode/flow/constant_prop/stackvars_constprop.py)
- [src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py](src/d810/optimizers/microcode/flow/flattening/fix_pred_cond_jump_block.py)
- [src/d810/optimizers/microcode/flow/flattening/generic.py](src/d810/optimizers/microcode/flow/flattening/generic.py)
- [src/d810/optimizers/microcode/flow/handler.py](src/d810/optimizers/microcode/flow/handler.py)
- [src/d810/optimizers/microcode/flow/jumps/handler.py](src/d810/optimizers/microcode/flow/jumps/handler.py)
- [src/d810/optimizers/microcode/handler.py](src/d810/optimizers/microcode/handler.py)
- [src/d810/optimizers/microcode/instructions/early/mem_read.py](src/d810/optimizers/microcode/instructions/early/mem_read.py)
- [src/d810/optimizers/microcode/instructions/handler.py](src/d810/optimizers/microcode/instructions/handler.py)
- [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py](src/d810/optimizers/microcode/instructions/pattern_matching/handler.py)
- [src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py](src/d810/optimizers/microcode/instructions/peephole/fold_readonlydata.py)
- [src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py](src/d810/optimizers/microcode/instructions/peephole/local_const_propagation.py)
- [src/d810/speedups/expr/c_ast.pyx](src/d810/speedups/expr/c_ast.pyx)
- [src/d810/speedups/install.py](src/d810/speedups/install.py)
- [tests/system/runtime/test_optimizer_prefiltering.py](tests/system/runtime/test_optimizer_prefiltering.py)
- [tests/unit/optimizers/microcode/flow/flattening/__init__.py](tests/unit/optimizers/microcode/flow/flattening/__init__.py)
- [tests/unit/test_cache.py](tests/unit/test_cache.py)
- [tests/unit/test_loggers.py](tests/unit/test_loggers.py)
- [tests/unit/test_project_context.py](tests/unit/test_project_context.py)
- [tools/install_speedups.py](tools/install_speedups.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout the D810-ng project. It serves as a reference for onboarding engineers to understand the mapping between deobfuscation theory and implementation.

## Core Domain Terms

### Microcode (minsn_t / mop_t)
The intermediate representation (IR) used by the Hex-Rays decompiler. D810-ng operates almost exclusively on this IR rather than assembly or the high-level C-tree.
*   `minsn_t`: A micro-instruction, consisting of an opcode and up to three operands (left, right, destination) [src/d810/hexrays/hexrays_hooks.py:48-54]().
*   `mop_t`: A micro-operand. Can be a register, stack variable, constant, or another nested micro-instruction [src/d810/expr/ast.py:42-47]().

### Maturity Level (MMAT)
Hex-Rays processes microcode in stages called "maturity levels". D810-ng hooks into these levels to apply optimizations at the most effective time (e.g., unflattening is often done at `MMAT_CALLS` or `MMAT_GLBOPT1`).
*   **Key Levels**: `MMAT_GENERATED`, `MMAT_PREOPTIMIZED`, `MMAT_LOCOPT`, `MMAT_CALLS`, `MMAT_GLBOPT1`, `MMAT_GLBOPT2` [src/d810/hexrays/hexrays_hooks.py:93-113]().
*   **Mapping**: [src/d810/manager.py:97-108]().

### MBA (Mixed Boolean-Arithmetic)
A technique used to obfuscate simple expressions by mixing boolean and arithmetic operators (e.g., `a + b` becoming `(a ^ b) + 2 * (a & b)`).
*   **DSL Rules**: Defined in `d810.mba.rules` using a symbolic domain-specific language [README.md:95-111]().

---

## Codebase Concepts

### AST (Abstract Syntax Tree)
D810-ng wraps Hex-Rays `mop_t` and `minsn_t` into a custom AST for easier pattern matching and manipulation.
*   `AstNode`: Represents an operation (opcode) with left and right children [src/d810/expr/ast.py:18-34]().
*   `AstLeaf`: Represents a terminal operand like a register or variable [src/d810/expr/ast.py:37-52]().
*   `AstConstant`: A specific leaf representing a numeric value [src/d810/expr/ast.py:60-78]().
*   `AstProxy`: Implements a copy-on-write mechanism to allow safe modifications during optimization.

### Optimization Manager
The central orchestrators that hook into Hex-Rays and dispatch microcode objects to specific rules.
*   `InstructionOptimizerManager`: Manages rules that modify individual instructions (`optinsn_t`) [src/d810/hexrays/hexrays_hooks.py:136-162]().
*   `BlockOptimizerManager`: Manages rules that modify the Control Flow Graph (CFG) (`optblock_t`) [src/d810/manager.py:135]().

### Pattern Matching & Fuzzing
The system used to identify obfuscated code sequences.
*   **Pattern Fuzzing**: The process of generating variations of a pattern (e.g., swapping operands for commutative operations like `ADD` or `XOR`) to increase match coverage [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:87-97]().
*   `PatternStorage`: A hierarchical index used to perform fast O(1) or O(log N) lookups of rules based on the instruction signature [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:157-179]().

### Unflattening
The process of recovering original control flow from "flattened" code (where a central dispatcher controls execution via a state variable).
*   `MopHistory`: Tracking the "life" of a micro-operand across blocks to find where state variables are defined [src/d810/optimizers/microcode/flow/flattening/generic.py:59]().
*   `DeferredGraphModifier`: A mechanism to queue CFG changes (like adding edges or creating blocks) to be applied atomically, avoiding corruption of the Hex-Rays state during analysis [src/d810/optimizers/microcode/flow/flattening/generic.py:15-17]().

---

## Technical Architecture Diagrams

### From Theory to Code: Optimization Dispatch
This diagram bridges the concept of "Deobfuscation Rules" to the internal management classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Simplify MBA Expression'"]
        B["'Fix Control Flow'"]
    end

    subgraph "Code Entity Space"
        A --> C["InstructionOptimizerManager"]
        B --> D["BlockOptimizerManager"]

        C --> E["PatternMatchingRule"]
        C --> F["PeepholeSimplificationRule"]
        
        D --> G["FlowOptimizationRule"]
        
        E --> H["PatternStorage"]
        G --> I["DeferredGraphModifier"]
    end
```
**Sources:** [src/d810/hexrays/hexrays_hooks.py:136-164](), [src/d810/optimizers/microcode/instructions/pattern_matching/handler.py:57-60](), [src/d810/optimizers/microcode/flow/flattening/generic.py:89]().

### AST Structure & Speedups
D810-ng uses a dual-path implementation for its AST to maintain performance.

```mermaid
graph LR
    subgraph "AST Interface (ast.py)"
        Node["AstNodeProtocol"]
        Leaf["AstLeafProtocol"]
    end

    subgraph "Implementation Selection"
        Cy["CythonMode.is_enabled()"]
    end

    subgraph "Entity Space"
        Cy -- "True" --> C_AST["d810.speedups.expr.c_ast"]
        Cy -- "False" --> P_AST["d810.expr.p_ast"]
    end

    C_AST --> RealNode["AstNode (C++)"]
    P_AST --> PyNode["AstNode (Python)"]
```
**Sources:** [src/d810/expr/ast.py:17-115](), [src/d810/core/cymode.py]().

---

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Dispatcher** | A block in a flattened function that decides which "real" block to execute next. | [src/d810/optimizers/microcode/flow/flattening/generic.py:171]() |
| **Opaque Predicate** | A boolean expression that always evaluates to True or False but is hard for decompilers to prove. | [README.md:52]() |
| **MDC (Mapped Diagnostic Context)** | Context-aware logging that attaches function EAs and maturity levels to log lines. | [src/d810/core/logging.py]() |
| **SSA (Static Single Assignment)** | Microcode property where every variable is assigned exactly once. Represented by `valnum`. | [src/d810/hexrays/cfg_utils.py:95-100]() |
| **Z3 Solver** | SMT solver used to prove that a pattern and its replacement are mathematically equivalent. | [src/d810/expr/z3_utils.py:133-145]() |
| **Hot Reloading** | The ability to reload plugin code without restarting IDA, using a dependency-graph-based reloader. | [src/d810/core/registry.py]() |
| **MopSnapshot** | A lightweight, serializable copy of a `mop_t` for use in Z3 or cross-maturity analysis. | [src/d810/expr/z3_utils.py:93]() |

**Sources:** [src/d810/expr/z3_utils.py:7-34](), [src/d810/hexrays/cfg_utils.py:92-114](), [src/d810/optimizers/microcode/flow/flattening/generic.py:171-190]().