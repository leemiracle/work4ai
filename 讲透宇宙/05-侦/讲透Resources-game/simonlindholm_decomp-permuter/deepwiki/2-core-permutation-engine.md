<!-- source: DeepWiki mcp.deepwiki.com · repo simonlindholm/decomp-permuter · page 2 Core Permutation Engine · fetched 2026-11-16 -->

# Core Permutation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/candidate.py](src/candidate.py)
- [src/main.py](src/main.py)
- [src/permuter.py](src/permuter.py)

</details>



The **Core Permutation Engine** is the central processing pipeline of the `decomp-permuter`. It is responsible for taking a base C source file, generating variations through manual macros and automated AST mutations, compiling those variations, and scoring them against a target binary.

The engine is designed to explore the search space of semantically equivalent C code to find a version that, when compiled, matches the target assembly exactly (a "match" or "score 0").

### High-Level Pipeline Flow

The following diagram illustrates how a single iteration flows through the system, bridging the gap between high-level permutation logic and the underlying code entities.

**Pipeline Overview: Source to Score**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Base C Source with PERM Macros"]
        Var["Code Variation"]
        Comp["Binary Artifact"]
        Rank["Scoring & Feedback"]
    end

    subgraph "Code Entity Space"
        direction TB
        Main["src/main.py"]
        Perm["src/permuter.py:Permuter"]
        Cand["src/candidate.py:Candidate"]
        CompWrap["src/compiler.py:Compiler"]
        Scor["src/scorer.py:Scorer"]
        
        Main -->|manages| Perm
        Perm -->|creates| Cand
        Cand -->|invokes| CompWrap
        CompWrap -->|produces .o| Scor
        Scor -->|returns CandidateResult| Perm
    end

    Input -.-> Main
    Var -.-> Cand
    Comp -.-> CompWrap
    Rank -.-> Scor
```
Sources: [src/main.py:64-116](), [src/permuter.py:67-140](), [src/candidate.py:30-43]()

---

### Key Components

The engine's lifecycle is managed by the `Permuter` class, which orchestrates several specialized modules:

#### 1. Permuter and Candidate Lifecycle
The `Permuter` is the stateful coordinator for a specific function. It manages the iteration of seeds and determines whether to continue mutating a previous candidate based on the `keep_prob` logic. Each variation is encapsulated in a `Candidate` object, which handles the transition from an Abstract Syntax Tree (AST) to stringified C code.
*   **For details, see [Permuter and Candidate Lifecycle](#2.1)**

#### 2. PERM Macro System
Before any automated randomization occurs, the source is processed for `PERM_` macros. These are manual hints provided by the user (e.g., `PERM_VAR`, `PERM_LINESWAP`) that define a discrete search space of code structures. The `perm_parse` function converts these into a tree of possibilities.
*   **For details, see [PERM Macro System](#2.2)**

#### 3. AST Randomizer
Once a version of the source is selected via macros, the `Randomizer` applies automated transformations to the C AST. This includes changing variable types, reordering independent statements, or swapping arithmetic identities to influence how the compiler allocates registers.
*   **For details, see [AST Randomizer](#2.3)**

#### 4. Compiler and Scorer
The final stage of the pipeline involves invoking the `Compiler` (usually a wrapper around a `compile.sh` script) to produce an object file. The `Scorer` then compares this object file against the target, using a weighted penalty system to calculate a numerical score.
*   **For details, see [Compiler and Scorer](#2.4)**

---

### Data Flow and State Management

The engine maintains a cache of seen source hashes to avoid redundant compilations and tracks the "best" score achieved to provide feedback to the user.

**Entity Relationship: Permuter State**
```mermaid
classDiagram
    class Permuter {
        +fn_name: str
        +base_score: int
        +best_score: int
        +hashes: Set~str~
        +_score_for_source: Dict~bytes, int~
        +_eval_candidate(seed) CandidateResult
    }
    class Candidate {
        +ast: FileAST
        +randomizer: Randomizer
        +randomize_ast()
        +compile(compiler)
        +score(scorer)
    }
    class CandidateResult {
        +score: int
        +hash: str
        +source: str
    }
    Permuter "1" *-- "1" Candidate : creates
    Candidate ..> CandidateResult : produces
```
Sources: [src/permuter.py:67-140](), [src/candidate.py:19-43]()

### Execution Logic
The engine typically runs in a loop within `src/main.py`. It uses `cycle_seeds` to distribute work across multiple permuters (if multiple directories are provided) and handles results via `post_score`. If a new best score is found, the source is written to an `output-SCORE-ID` directory.

Sources: [src/main.py:146-215](), [src/main.py:218-228](), [src/permuter.py:165-218]()

---

