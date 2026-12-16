<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/decomp-permuter · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [permuter.py](permuter.py)
- [src/main.py](src/main.py)
- [src/perm/perm.py](src/perm/perm.py)
- [test.py](test.py)

</details>



The **decomp-permuter** is a tool designed to assist in the "decompilation" process by automatically adjusting C source code to match a target binary's assembly output. It is primarily used in reverse-engineering projects (such as those for MIPS, PowerPC, and ARM) where the goal is to achieve a byte-for-byte matching function [README.md:1-12]().

The permuter operates by taking a base C function and applying transformations—either through manual user-defined macros or automated random AST (Abstract Syntax Tree) mutations—to find a version that, when compiled, produces assembly with a lower "penalty score" relative to the target [README.md:3-5](), [README.md:96-103]().

### System Architecture Overview

The system is composed of several major subsystems that work together to transform, compile, and evaluate code candidates.

#### Core Components and Data Flow
The diagram below illustrates how a source function moves through the system.

**C Source to Candidate Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        C_FILE["source.c"]
        TARGET_O["target.o"]
        SETTINGS["settings.toml"]
    end

    subgraph "Natural Language Space (User Input)"
        MACROS["PERM Macros"]
        RAND_REQS["Randomization Logic"]
    end

    subgraph "Code Entity Space (System Components)"
        [main.py] --> [Permuter]
        [Permuter] --> [Perm]
        [Permuter] --> [Randomizer]
        [Permuter] --> [Compiler]
        [Permuter] --> [Scorer]
    end

    C_FILE --> [Perm]
    [Perm] -- "Macro Expansion" --> RAW_C["Expanded C"]
    RAW_C --> [Randomizer]
    [Randomizer] -- "AST Mutation" --> CAND_C["Candidate C"]
    CAND_C --> [Compiler]
    [Compiler] -- "compile.sh" --> CAND_O["candidate.o"]
    CAND_O & TARGET_O --> [Scorer]
    [Scorer] -- "Score/Diff" --> [main.py]
```
Sources: [src/main.py:118-143](), [src/permuter.py:39-49](), [README.md:22-26](), [src/perm/perm.py:45-53]()

### Key Concepts

#### 1. Permutation Modes
*   **Manual Permutation**: Users annotate code with `PERM_` macros (e.g., `PERM_GENERAL`, `PERM_LINESWAP`) to define specific variations the tool should test exhaustively [README.md:45-55](), [src/perm/perm.py:221-228]().
*   **Random Permutation**: The tool uses an AST-based `Randomizer` to apply mutations like changing variable types, introducing temporary variables, or reordering statements based on weighted probabilities [README.md:4-5](), [src/main.py:53]().

#### 2. Scoring and Diffs
The `Scorer` generates a penalty-based score by comparing the target assembly with the candidate assembly. A score of `0` indicates a perfect match. The system uses algorithms like `difflib` or `Levenshtein` to visualize these differences for the user [src/main.py:69-71](), [README.md:96-103]().

#### 3. Distributed Computing (permuter@home)
To accelerate the search for matching code, the permuter supports a distributed mode where remote "workers" can receive tasks (source code and compiler settings), compile them, and return scores to the "client" [README.md:70-75]().

### Subsystem Relationships

The following diagram maps high-level system responsibilities to specific code entities.

**System Responsibility Map**
```mermaid
graph LR
    subgraph "Management"
        CLI["permuter.py"]
        EXEC["src/main.py"]
    end

    subgraph "Transformation Engine"
        MACRO_SYS["src/perm/perm.py"]
        AST_MUT["src/randomizer.py"]
        C_PARSER["perm_pycparser/"]
    end

    subgraph "Evaluation"
        COMP["src/compiler.py"]
        SCORE["src/scorer.py"]
    end

    CLI --> EXEC
    EXEC --> MACRO_SYS
    EXEC --> AST_MUT
    AST_MUT --> C_PARSER
    EXEC --> COMP
    EXEC --> SCORE
```
Sources: [permuter.py:1-5](), [src/main.py:39-54](), [src/perm/perm.py:7-9]()

### Detailed Documentation Sections

*   **[Getting Started](#1.1)**: Instructions for setting up the environment, using `import.py` to extract functions from existing projects, and running your first permutation session.
*   **[Configuration and Settings](#1.2)**: Detailed guide on `settings.toml`, defining custom randomization weights in `default_weights.toml`, and configuring the `permuter@home` client.

For a deeper dive into the permutation logic, see the **Core Permutation Engine** documentation. For details on the C parsing infrastructure, see **C AST Infrastructure**.

---

