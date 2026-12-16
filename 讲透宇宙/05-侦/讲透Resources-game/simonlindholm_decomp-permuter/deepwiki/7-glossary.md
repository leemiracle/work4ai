<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/decomp-permuter · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [default_weights.toml](default_weights.toml)
- [example_settings.toml](example_settings.toml)
- [import.py](import.py)
- [permuter_settings_example.toml](permuter_settings_example.toml)
- [prelude.inc](prelude.inc)
- [src/ast_util.py](src/ast_util.py)
- [src/net/core.py](src/net/core.py)
- [src/objdump.py](src/objdump.py)
- [src/perm/perm.py](src/perm/perm.py)
- [src/permuter.py](src/permuter.py)
- [src/randomizer.py](src/randomizer.py)
- [src/scorer.py](src/scorer.py)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used in the `decomp-permuter`.

## Core Concepts

### Permuter
The central engine that manages the lifecycle of code variations. It is responsible for parsing a source file, expanding macros, and coordinating the generation of candidates. It maintains state regarding the best score achieved and a cache of previously seen source hashes to avoid redundant compilations [src/permuter.py:67-94]().

### Candidate
A single instance of generated C code. A `Candidate` object contains the source text, the randomization seed used to generate it, and the results of its compilation and scoring [src/candidate.py:18-20]().

### Seed
An integer or tuple of integers used to deterministically drive permutations.
*   **Perm Seed**: Used by the `PERM` macro system to select a specific expansion path [src/permuter.py:120-121]().
*   **RNG Seed**: Used by the `Randomizer` to drive AST-level mutations [src/permuter.py:187-188]().

### Score
A numerical value representing the "distance" between a candidate's compiled object and the target object. A score of `0` indicates a perfect match. Penalties are assigned for differences in instructions, register allocation, or stack usage [src/scorer.py:11-19]().

---

## Code Entity Mapping

The following diagram maps high-level system concepts to their specific implementations in the Python codebase.

### System Architecture to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Source Code"]
        B["Permutation Strategy"]
        C["Compilation"]
        D["Scoring"]
    end

    subgraph "Code Entity Space"
        A1["src/ast_util.py: parse_c()"]
        A2["src/perm/parse.py: perm_parse()"]
        
        B1["src/perm/perm.py: Perm class"]
        B2["src/randomizer.py: Randomizer class"]
        
        C1["src/compiler.py: Compiler class"]
        C2["compile.sh (Shell Script)"]
        
        D1["src/scorer.py: Scorer class"]
        D2["src/objdump.py: objdump()"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    D --- D1
    D --- D2
```
**Sources:** [src/permuter.py:73-80](), [src/candidate.py:18-20](), [src/scorer.py:11-30]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AST** | Abstract Syntax Tree. The internal representation of C code using `perm_pycparser`. | [perm_pycparser/c_ast.py]() |
| **Base Score** | The score of the initial, un-permuted source code. Used as a reference point. | [src/permuter.py:131-135]() |
| **Keep Prob** | Probability (0.0 to 1.0) that the permuter will keep the current AST mutations and apply further ones on top. | [src/permuter.py:122-123]() |
| **Manual Mode** | Using `PERM_GENERAL` or `PERM_LINESWAP` macros to define specific code variations. | [src/perm/perm.py:45-54]() |
| **Random Mode** | Automatic AST mutations (e.g., adding temporary variables) when no manual macros are present. | [src/randomizer.py:192-220]() |
| **Regalloc** | Register Allocation. A common source of non-matching code where the logic is correct but registers differ. | [src/scorer.py:16-16]() |
| **p@h** | Abbreviation for `permuter@home`, the distributed computing system. | [src/net/core.py:24-24]() |

---

## Domain Concepts

### The Permutation Pipeline
The data flow from a raw `.c` file to a scored result involves several transformations.

```mermaid
flowchart LR
    Input[".c Source"] --> Parser["perm_parse()"]
    Parser --> Eval["perm_evaluate_one()"]
    Eval --> AST["randomize_ast()"]
    AST --> Gen["to_c()"]
    Gen --> Comp["Compiler.compile()"]
    Comp --> Obj[".o file"]
    Obj --> Score["Scorer.score()"]
    Score --> Result["CandidateResult"]
```
**Sources:** [src/permuter.py:116-215](), [src/ast_util.py:37-40]()

### PERM Macros
Special C macros parsed by the permuter before it reaches the standard C parser.
*   **PERM_GENERAL**: Expands to one of several provided code snippets [src/perm/perm.py:221-228]().
*   **PERM_RANDOMIZE**: Defines a region where the `Randomizer` is allowed to perform AST mutations [src/perm/perm.py:182-197]().
*   **PERM_LINESWAP**: Shuffles the order of lines within the macro [README.md:51-51]().
*   **PERM_ONCE**: Ensures a specific snippet is included exactly once across multiple locations [src/perm/perm.py:230-240]().

### Randomization Passes
Specific functions in `src/randomizer.py` that mutate the AST.
*   **perm_temp_for_expr**: Replaces an expression with a temporary variable [default_weights.toml:5-5]().
*   **perm_reorder_stmts**: Swaps the order of independent C statements [default_weights.toml:7-7]().
*   **perm_inline**: Attempts to inline function calls if the definition is available [default_weights.toml:37-37]().

---

## Distributed System (p@h)

### Controller
The central server (written in Rust) that coordinates work between clients and workers. It manages the `vouch` system for security [src/net/controller/README.md]().

### Worker / Evaluator
A machine running `pah.py run-server`. It receives `PermuterData`, runs the compilation in a Docker sandbox, and returns scores to the client [src/net/core.py:47-62]().

### Port
An abstraction over an encrypted network connection using `pynacl` (NaCl).
*   **SocketPort**: For standard TCP connections [src/net/core.py:225-240]().
*   **Handshake**: The process of establishing an encrypted session between client and server [src/net/core.py:211-222]().

**Sources:** [src/net/core.py:22-26](), [src/net/core.py:47-62](), [src/net/core.py:225-240]()