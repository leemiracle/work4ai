# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USAGE.md](USAGE.md)
- [arm32_compile_example.sh](arm32_compile_example.sh)
- [default_weights.toml](default_weights.toml)
- [example_settings.toml](example_settings.toml)
- [import.py](import.py)
- [mips_compile_example.sh](mips_compile_example.sh)
- [mwcceppc_compile_example.sh](mwcceppc_compile_example.sh)
- [permuter_settings_example.toml](permuter_settings_example.toml)
- [prelude.inc](prelude.inc)
- [src/perm/perm.py](src/perm/perm.py)

</details>



The **decomp-permuter** is a tool designed to assist in the reverse engineering process by automatically mutating C source code to match a target binary. It bridges the gap between manual decompilation and bit-perfect matches by exploring variations in register allocation, instruction ordering, and C syntax that are functionally equivalent but produce different object code.

[README.md:1-12]()

## Installation and Dependencies

The permuter is written in Python 3 and relies on several external libraries for networking, configuration, and scoring.

1.  **Python Version**: Requires Python 3.7+. (Python 3.6 requires the `dataclasses` backport).
2.  **Core Dependencies**:
    *   `toml`: For parsing configuration and weight files.
    *   `pycparser`: Handled via a vendored version in `perm_pycparser/`.
3.  **Optional Dependencies**:
    *   `pynacl`: Required for **permuter@home** encrypted networking.
    *   `python-Levenshtein`: Accelerates the scoring algorithm (falls back to `difflib` if missing).
    *   `docker`: Required for running a worker server in distributed mode.

[README.md:18-20](), [README.md:83-88]()

---

## The Import Pipeline

To begin permuting a function, you must first "import" it. This process extracts a single function from your decompilation project and sets up a standalone "permuter directory."

### Using `import.py`
The standard way to set up a permutation task is via `import.py`. This script automates the discovery of build flags, preprocessing, and AST pruning.

```bash
./import.py path/to/file.c path/to/file.s
```

### Data Flow: From Project to Permuter Directory
The following diagram illustrates how `import.py` interacts with your project to create the necessary environment for `permuter.py`.

**Import Process Overview**
```mermaid
graph TD
    ProjectC["Project C File (.c)"] -->|"import_c_file()"| CPP["C Preprocessor (cpp)"]
    ProjectS["Project ASM (.s)"] -->|"parse_asm()"| PruneS["prune_asm()"]
    
    subgraph "import.py Logic"
        CPP -->|"preprocess_c_with_macros()"| PreppedC["Preprocessed C"]
        PreppedC -->|"prune_source()"| PrunedC["Single Function AST"]
        PruneS --> TargetO["target.o (via as)"]
    end

    PrunedC -->|"create_directory()"| PermDir["Permuter Directory/"]
    TargetO --> PermDir
    Config["permuter_settings.toml"] -->|"find_build_command_line()"| CompileSH["compile.sh"]
    CompileSH --> PermDir
```
Sources: [import.py:198-220](), [import.py:223-232](), [import.py:153-195]()

### Generated Directory Structure
A successful import creates a directory (usually inside `nonmatchings/`) containing:
*   `base.c`: The preprocessed C source containing only the target function.
*   `target.o`: The reference object file compiled from the target assembly.
*   `compile.sh`: A shell script that the permuter calls to compile candidates.
*   `settings.toml`: Local configuration (function name, compiler type, etc.).

[USAGE.md:5-11]()

---

## Running the Permuter

Once the directory is created, run the permuter locally:

```bash
./permuter.py nonmatchings/my_func_dir/ -j4
```

### Key Arguments
*   `-j N`: Use $N$ threads for local permutation.
*   `-J`: Enable **permuter@home** to use distributed workers.
*   `--stack-diffs`: Include stack offset differences in the score (experimental).

[README.md:13-20](), [README.md:98-102]()

---

## Interpreting Output

The permuter outputs "candidates" that achieve a better (lower) score than previous attempts.

### Scoring System
The `Scorer` class computes a penalty-based score by comparing the `objdump` disassembly of the target and the candidate.
*   **Score 0**: A bit-perfect match.
*   **Instruction Matches**: Lower penalties for using the same instruction but different registers.
*   **Reordering**: Penalties for instructions appearing in a different order.
*   **Stack Differences**: By default, stack offsets are ignored as they are often the hardest to resolve and can "pollute" the score of an otherwise correct regalloc match.

[README.md:94-102]()

### Manual vs. Random Permutation
The permuter operates in two modes, often simultaneously:

1.  **Random Mode**: Controlled by `RandomizerPass` functions. It introduces temporary variables, changes types, and swaps lines based on weights in `default_weights.toml`.
2.  **Manual Mode**: Controlled by `PERM` macros in the `.c` file. If manual macros like `PERM_GENERAL` are present, random mode is disabled unless explicitly wrapped in a `PERM_RANDOMIZE` block.

**Permutation Engine Logic**
```mermaid
graph LR
    subgraph "Candidate Generation"
        Source["base.c"] -->|"Perm Tree"| Manual["Manual Macros (PERM_*)"]
        Manual -->|"evaluate()"| AST["C AST"]
        AST -->|"RandomizationPass"| MutatedAST["Mutated AST"]
    end

    subgraph "Evaluation Loop"
        MutatedAST -->|"compile.sh"| CandO["candidate.o"]
        CandO -->|"Scorer.score()"| Diff["Diff & Score"]
        Diff -->|"Improvement?"| Output["Store in 'results/'"]
    end
```
Sources: [src/perm/perm.py:45-53](), [src/perm/perm.py:182-197](), [README.md:41-44](), [README.md:68-69]()

---

## Core Macros for New Users

When `import.py` runs, it typically wraps the entire function in a `PERM_RANDOMIZE` block. You can further guide the permuter using these macros:

| Macro | Purpose |
| :--- | :--- |
| `PERM_GENERAL(a, b)` | Try both code snippet `a` and snippet `b`. |
| `PERM_LINESWAP` | Try all permutations of the lines within the block. |
| `PERM_INT(lo, hi)` | Try every integer in the range for a constant. |
| `PERM_FORCE_SAMELINE` | Forces statements onto one line (critical for IDO compiler). |

[README.md:45-55](), [src/perm/perm.py:203-219]()

---
**Sources:**
*   [import.py]()
*   [README.md]()
*   [USAGE.md]()
*   [src/perm/perm.py]()
*   [default_weights.toml]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USAGE.md](USAGE.md)
- [arm32_compile_example.sh](arm32_compile_example.sh)
- [default_weights.toml](default_weights.toml)
- [example_settings.toml](example_settings.toml)
- [mips_compile_example.sh](mips_compile_example.sh)
- [mwcceppc_compile_example.sh](mwcceppc_compile_example.sh)
- [permuter_settings_example.toml](permuter_settings_example.toml)
- [src/net/core.py](src/net/core.py)

</details>



This page details the various configuration files and scripts used by the decomp-permuter to control the permutation process, randomization weights, and distributed computing behavior.

## Overview of Configuration Files

The permuter relies on several TOML and shell files to define how a specific function should be permuted and compiled.

| File | Scope | Purpose |
| :--- | :--- | :--- |
| `settings.toml` | Per-function | Defines function name, compiler type, and weight overrides. |
| `default_weights.toml` | Global | Sets default probabilities for AST randomization passes. |
| `pah.conf` | Global/User | Configuration for permuter@home (p@h) networking and keys. |
| `compile.sh` | Per-function | Shell script used to invoke the target compiler. |

---

## Per-Function Settings: `settings.toml`

Located in the function's permutation directory, `settings.toml` provides metadata and overrides for the `Permuter` instance.

### Key Fields
- **`func_name`**: The name of the function being permuted [example_settings.toml:1]().
- **`compiler_type`**: Influences which base weights are selected from `default_weights.toml`. Common values include `ido`, `mwcc`, `gcc`, and `base` [example_settings.toml:2]().
- **`weight_overrides`**: A table allowing specific randomization passes to be tuned for this specific function [example_settings.toml:4-6]().

### Data Flow and Code Association
The `PermuterData` dataclass [src/net/core.py:47-62]() acts as the primary container for these settings when being passed between the local client and remote workers.

**Diagram: Settings to Permuter Initialization**
```mermaid
graph TD
    subgraph "Local Filesystem"
        S["settings.toml"]
        C["compile.sh"]
        B["base.c"]
    end

    subgraph "Code Entity Space"
        PD["PermuterData (dataclass)"]
        P["Permuter (class)"]
        RC["read_config()"]
    end

    S -->|parsed by toml| PD
    C -->|path stored in| PD
    PD -->|initialized into| P
    RC -->|populates| PD
```
Sources: [src/net/core.py:47-84](), [example_settings.toml:1-6]()

---

## Randomization Weights: `default_weights.toml`

The `default_weights.toml` file defines the probability of each `RandomizationPass` being selected during the AST mutation phase. Weights are grouped by compiler type to account for different compiler behaviors (e.g., IDO-specific optimizations vs. GCC).

### Structure
- **`[base]`**: The default weights used if no specific compiler section matches [default_weights.toml:4-38]().
- **Compiler Sections**: Sections like `[ido]`, `[mwcc]`, and `[gcc]` override specific values from `[base]` [default_weights.toml:39-66]().

### Examples of Passes
- `perm_temp_for_expr`: Introduces temporary variables for expressions [default_weights.toml:5]().
- `perm_reorder_stmts`: Swaps independent statements [default_weights.toml:7]().
- `perm_inline`: Attempts to inline small functions (disabled for IDO by default) [default_weights.toml:37,42]().

Sources: [default_weights.toml:1-66]()

---

## Compilation Scripts: `compile.sh`

The permuter does not call compilers directly. Instead, it executes a `compile.sh` script located in the function directory. This allows the permuter to support any compiler (GCC, IDO, MWCC) regardless of its command-line arguments.

### Requirements
The script must accept arguments in the following format:
`./compile.sh <input_c_file> -o <output_obj_file>` [USAGE.md:6]()

### Examples
- **MIPS/GCC**: Simple wrapper around `mips-linux-gnu-gcc` [mips_compile_example.sh:1-3]().
- **PowerPC/MWCC**: Often involves `wine` for Windows-based compilers and specific flags like `-proc gekko` [mwcceppc_compile_example.sh:1-10]().
- **ARM/MWCC**: May require changing directories into a project root before executing the compiler [arm32_compile_example.sh:1-20]().

Sources: [USAGE.md:6](), [mips_compile_example.sh:1-3](), [mwcceppc_compile_example.sh:1-10](), [arm32_compile_example.sh:1-20]()

---

## Distributed Configuration: `pah.conf`

The `pah.conf` file (defined by `CONFIG_FILENAME` [src/net/core.py:24]()) stores settings for the **permuter@home** distributed system. It is managed by the `Config` class [src/net/core.py:105-110]().

### Configuration Fields
| Field | Type | Description |
| :--- | :--- | :--- |
| `server_address` | String | The IP/Domain of the p@h controller [src/net/core.py:131](). |
| `server_public_key` | Hex String | The public key of the controller for verification [src/net/core.py:122-126](). |
| `secret_key` | Hex String | The user's private signing key for authentication [src/net/core.py:127-129](). |
| `initial_setup_nickname` | String | User's display name on the leaderboard [src/net/core.py:130](). |

### Implementation Details
The `read_config` and `write_config` functions handle serialization using the `toml` library [src/net/core.py:112-161](). Keys are stored as hex-encoded strings and converted to `nacl.signing.SigningKey` or `nacl.public.PublicKey` objects during runtime [src/net/core.py:124,129]().

**Diagram: p@h Configuration Logic**
```mermaid
graph LR
    subgraph "File: pah.conf"
        SK["secret_key"]
        SA["server_address"]
    end

    subgraph "Class: Config"
        CSK["signing_key: SigningKey"]
        CSA["server_address: str"]
    end

    subgraph "Network: Port"
        P["Port (abc)"]
        S["sign_with_magic()"]
    end

    SK -->|HexDecoder| CSK
    SA --> CSA
    CSK --> S
    S -->|used by| P
```
Sources: [src/net/core.py:24](), [src/net/core.py:105-161](), [src/net/core.py:211-225]()

---

# Page: Core Permutation Engine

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

# Page: Permuter and Candidate Lifecycle

# Permuter and Candidate Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/candidate.py](src/candidate.py)
- [src/main.py](src/main.py)
- [src/permuter.py](src/permuter.py)

</details>



The core of `decomp-permuter` revolves around the systematic generation and evaluation of C source code variations. This process is managed by the `Permuter` class, which handles the orchestration of seeds and results, and the `Candidate` dataclass, which represents a specific AST-backed instance of the source code.

## The Permuter Class

The `Permuter` class [src/permuter.py:67-94]() is the central coordinator for a single function being decompiled. It is responsible for parsing the initial source, managing the `PERM` macro expansions, and tracking the best scores achieved.

### Initialization and Base Scoring
Upon instantiation, the `Permuter` performs several critical setup steps:
1.  **Macro Parsing**: It calls `perm_parse(source)` [src/permuter.py:116]() to convert the input C code into a tree of permutation nodes.
2.  **Base Score Calculation**: It executes `_create_and_score_base()` [src/permuter.py:142-160](), which generates a "base" version of the function (seed 0) to establish a benchmark score and hash.
3.  **Deduplication Cache**: It initializes `_score_for_source` [src/permuter.py:139](), a dictionary mapping source hashes (SHA-256) to previously computed scores to avoid redundant compilations.

### Seed Iteration Logic
The permuter operates on a system of two-part seeds: `(perm_seed, rng_seed)`.
*   **`perm_seed`**: Used to determine the state of manual `PERM` macros [src/permuter.py:186]().
*   **`rng_seed`**: Used by the `Randomizer` to drive automated AST mutations [src/permuter.py:187]().

In `main.py`, the `cycle_seeds` function [src/main.py:218-224]() yields these pairs, ensuring that if a source is randomized, it can generate an infinite stream of variations for the same macro expansion.

**Sources:** [src/permuter.py:67-141](), [src/main.py:218-224]()

---

## The Candidate Dataclass

A `Candidate` [src/candidate.py:30-44]() represents a concrete variation of the source code. Unlike a raw string, it maintains the code as a `pycparser` AST, allowing for efficient mutations.

### Lifecycle of a Candidate
1.  **Creation**: `Candidate.from_source` [src/candidate.py:56-78]() uses a cached shared AST for the global context (headers, types) and performs a `deepcopy` only on the target function to save memory and time.
2.  **Randomization**: If the permuter is in random mode, `randomize_ast()` [src/candidate.py:80-82]() is called, invoking the `Randomizer` to shuffle the AST.
3.  **Stringification**: `get_source()` [src/candidate.py:84-87]() converts the AST back to C code using `ast_util.to_c`.
4.  **Compilation**: `compile()` [src/candidate.py:89-91]() passes the generated source to the `Compiler` wrapper.
5.  **Scoring**: `score()` [src/candidate.py:93-104]() uses the `Scorer` to compare the resulting object file against the target and returns a `CandidateResult`.

### Natural Language to Code Entity Space: Candidate Flow
The following diagram maps the logical stages of a candidate's life to the specific code entities involved.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Source Variation"]
        B["AST Mutation"]
        C["Binary Check"]
        D["Score Tracking"]
    end

    subgraph "Code Entity Space"
        A --- E["Candidate.from_source()"]
        E --- F["src/candidate.py"]
        B --- G["Candidate.randomize_ast()"]
        G --- H["src/randomizer.py"]
        C --- I["Candidate.compile()"]
        I --- J["src/compiler.py"]
        D --- K["Permuter.record_result()"]
        K --- L["src/permuter.py"]
    end
```
**Sources:** [src/candidate.py:30-104](), [src/permuter.py:196-216]()

---

## Evaluation and Persistence

The evaluation loop occurs in `Permuter._eval_candidate` [src/permuter.py:165-216]().

### Source Deduplication and `keep_prob`
To optimize performance, the permuter employs two strategies:
1.  **Hash Cache**: Before compiling, it checks `_score_for_source` [src/permuter.py:206-209](). If the source code string matches a previous iteration, it returns the cached score immediately, skipping the expensive compiler call.
2.  **`keep_prob` Logic**: The `keep_prob` setting (default 0.6) [src/main.py:61]() determines if the randomizer should continue mutating the *current* AST or start fresh from the base macro expansion [src/permuter.py:171-176](). This allows for "stacking" multiple randomization passes.

### Result Persistence
When a candidate achieves a "noteworthy" score (better than base, or a new best), `write_candidate` [src/main.py:118-143]() is triggered.
*   It creates a directory named `output-[score]-[counter]` [src/main.py:126]().
*   It writes `source.c`, `score.txt`, and `diff.txt` (the output of `objdump` diffing) [src/main.py:134-142]().

### Evaluation Data Flow
This diagram illustrates how data moves from a raw seed to a persisted file on disk.

```mermaid
sequenceDiagram
    participant M as main.py
    participant P as Permuter (src/permuter.py)
    participant C as Candidate (src/candidate.py)
    participant S as Scorer (src/scorer.py)

    M->>P: _eval_candidate(seed)
    P->>C: from_source(seed)
    P->>C: randomize_ast()
    C->>P: get_source()
    P->>P: Check _score_for_source (Hash)
    alt Hash Missing
        P->>C: compile(compiler)
        C->>S: score(o_file)
        S-->>P: CandidateResult
    else Hash Hit
        P-->>P: Return cached score
    end
    P-->>M: EvalResult
    M->>M: write_candidate() if better
```
**Sources:** [src/permuter.py:165-216](), [src/main.py:118-143](), [src/candidate.py:89-104]()

## Summary of Key Data Structures

| Class | Purpose | Key Members |
| :--- | :--- | :--- |
| `Permuter` | Orchestrates the search for a single function. | `self.hashes`, `self._score_for_source`, `self.best_score` |
| `Candidate` | A single AST-based instance of code. | `self.ast`, `self.randomizer`, `self.get_source()` |
| `CandidateResult` | Data packet returned after scoring. | `score`, `hash`, `source`, `profiler` |
| `EvalResult` | Union type for results or errors. | `CandidateResult` \| `EvalError` |

**Sources:** [src/permuter.py:29-65](), [src/candidate.py:18-43]()

---

# Page: PERM Macro System

# PERM Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/perm/__init__.py](src/perm/__init__.py)
- [src/perm/ast.py](src/perm/ast.py)
- [src/perm/eval.py](src/perm/eval.py)
- [src/perm/parse.py](src/perm/parse.py)
- [src/perm/perm.py](src/perm/perm.py)

</details>



The PERM macro system is a manual permutation language that allows users to specify multiple variations of C code within a single source file. These macros are parsed into a tree of `Perm` objects, which can then be systematically or randomly expanded into specific source code variations.

## Overview and Purpose

The system serves as a bridge between manual code experimentation and automated permutation. While the **AST Randomizer** (Section 2.3) performs broad, automated mutations, the PERM macros allow for fine-grained control over specific logic alternatives, variable names, and line ordering [README.md:4-7]().

If any multi-choice PERM macros are detected in the source, the permuter disables automatic randomization unless the code is explicitly wrapped in a `PERM_RANDOMIZE` block [README.md:68-69]().

## Macro Language Reference

The system supports several macros for different permutation strategies:

| Macro | Description |
| :--- | :--- |
| `PERM_GENERAL(a, b, ...)` | Expands to any of the provided arguments `a`, `b`, etc [README.md:47](). |
| `PERM_VAR(name[, val])` | Sets a meta-variable `name` to `val`, or expands to the current value of `name` [README.md:48](). |
| `PERM_RANDOMIZE(code)` | Enables the AST Randomizer for the contained `code` block [README.md:49](). |
| `PERM_LINESWAP(lines)` | Permutes the order of the provided lines using AST-based swapping [README.md:51](). |
| `PERM_INT(lo, hi)` | Expands to a constant integer between `lo` and `hi` inclusive [README.md:52](). |
| `PERM_ONCE([key,] code)` | Ensures `code` appears exactly once across all macros sharing the same `key` [README.md:55](). |
| `PERM_IGNORE(code)` | Passes `code` through without parsing it via `pycparser`, useful for non-standard C [README.md:53](). |
| `PERM_PRETEND(code)` | Visible to the randomizer/parser but removed before final compilation [README.md:54](). |

Sources: [README.md:45-56](), [src/perm/parse.py:78-89]()

## Implementation Architecture

The system is implemented in the `src/perm/` package. It follows a three-stage lifecycle: Parsing, Seed Mapping, and Evaluation.

### 1. Parsing and Tree Construction
The function `perm_parse` in `src/perm/parse.py` uses regular expressions to identify macros and recursively builds a tree of `Perm` subclasses [src/perm/parse.py:104-134]().

- **`Perm` Base Class**: Defines the interface for `evaluate` (text expansion) and `preprocess` [src/perm/perm.py:45-70]().
- **`CombinePerm`**: A container for sequential code and macros, calculating its `perm_count` as the product of its children's counts [src/perm/perm.py:172-175]().
- **`GeneralPerm`**: Represents a choice between multiple paths; its `perm_count` is the sum of its children's counts [src/perm/perm.py:221-224]().

### 2. Seed Mapping
Every possible combination of macros is mapped to a unique integer `seed` in the range `[0, perm_count - 1]`.

- The `RootPerm` manages the total permutation space [src/perm/perm.py:111-121]().
- `_eval_all` uses `divmod(seed, p.perm_count)` to partition the seed among sequential children [src/perm/perm.py:72-78]().
- `_eval_either` uses subtraction to select the correct branch for choice-based macros [src/perm/perm.py:88-93]().

### 3. Evaluation and State
The `EvalState` class tracks variables (`PERM_VAR`) and unique choices (`PERM_ONCE`) during a single expansion [src/perm/perm.py:22-30]().

#### Data Flow: Macro to Source
The following diagram illustrates how raw text containing macros is transformed into a specific source candidate.

**Macro Expansion Pipeline**
```mermaid
graph TD
    Input["Source Code with PERM_ macros"] --> Parse["perm_parse() (parse.py)"]
    Parse --> Tree["RootPerm Tree (perm.py)"]
    
    subgraph "Expansion Logic"
        Seed["Integer Seed"] --> Eval["Perm.evaluate(seed, EvalState)"]
        EvalState["EvalState (perm.py)"] <--> Eval
    end
    
    Tree --> Eval
    Eval --> FinalSource["Expanded C Source"]
    
    style Eval stroke-width:2px
```
Sources: [src/perm/parse.py:136-146](), [src/perm/perm.py:22-30](), [src/perm/perm.py:58-59]()

## AST-Based Permutations

Some macros, specifically `PERM_LINESWAP` and `PERM_RANDOMIZE`, cannot be fully resolved as simple text. They require the C AST to function correctly.

1. **Pragma Injection**: During text evaluation, these macros inject special pragmas (e.g., `#pragma _permuter ast_perm ID`) into the source [src/perm/perm.py:32-42]().
2. **AST Transformation**: After `pycparser` generates the AST, `apply_ast_perms` searches for these pragmas and executes the corresponding logic on the `c_ast` nodes [src/perm/ast.py:53-59]().
3. **`LineSwapAstPerm`**: This specifically uses `eval_statement_ast` to shuffle `ca.Node` objects within a block [src/perm/ast.py:28-30](), [src/perm/perm.py:295-305]().

**AST Macro Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        LSwap["'Swap these lines'"]
        Rand["'Randomize this block'"]
    end

    subgraph "Code Entity Space"
        LSwap -- implements --> LSAP["LineSwapAstPerm (perm.py)"]
        Rand -- implements --> RP["RandomizerPerm (perm.py)"]
        
        LSAP -- uses --> AAP["apply_ast_perms (ast.py)"]
        RP -- uses --> AAP
        
        AAP -- modifies --> CA["c_ast.Compound (perm_pycparser)"]
    end
```
Sources: [src/perm/perm.py:182-197](), [src/perm/perm.py:295-305](), [src/perm/ast.py:15-50]()

## Iteration Logic

The permuter attempts to explore the permutation space efficiently:
- **Exhaustive**: If `is_random()` is false, it iterates through all seeds from `0` to `perm_count - 1` and then stops [src/perm/eval.py:30-31]().
- **Randomized**: If a `PERM_RANDOMIZE` macro is present, `is_random()` returns true, and the permuter enters an infinite loop, picking seeds randomly [src/perm/eval.py:27-29]().
- **Seed Shuffling**: `_gen_all_seeds` ensures that even in exhaustive mode, the order of testing is randomized to provide quicker feedback on potential matches [src/perm/eval.py:7-23]().

Sources: [src/perm/eval.py:7-31](), [src/perm/perm.py:68-69]()

---

# Page: AST Randomizer

# AST Randomizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast_types.py](src/ast_types.py)
- [src/ast_util.py](src/ast_util.py)
- [src/error.py](src/error.py)
- [src/preprocess.py](src/preprocess.py)
- [src/randomizer.py](src/randomizer.py)

</details>



The **AST Randomizer** is the core mutation engine of the decomp-permuter. It is responsible for taking a parsed C Abstract Syntax Tree (AST) and applying a series of semantic-preserving or near-semantic-preserving transformations to explore the compiler's optimization space. By mutating the AST, the randomizer influences register allocation, instruction scheduling, and control flow layout in the resulting binary.

The primary implementation resides in the `Randomizer` class within `src/randomizer.py`.

## The Randomizer Class

The `Randomizer` class manages the state of a single randomization attempt. It operates on a `ca.FileAST` (from the vendored `perm_pycparser`) and utilizes a `TypeMap` to ensure that mutations remain type-safe.

### Key Components and Data Flow

1.  **Initialization**: The randomizer is initialized with the target function's AST, a `Random` instance (seeded for determinism), and a `TypeMap` built via `build_typemap` [src/randomizer.py:228-233]().
2.  **Indexing**: It computes unique integer indices for every node in the AST using `compute_node_indices`. These indices allow the randomizer to define "Regions" for mutation [src/ast_util.py:156-172]().
3.  **Pass Selection**: The engine selects from over 32 `RandomizationPass` functions based on weights defined in configuration [src/randomizer.py:1330-1365]().
4.  **Transformation**: Each pass attempts to modify the AST. If a pass cannot be applied (e.g., no matching nodes found), it raises a `RandomizationFailure`, and the engine tries a different pass [src/randomizer.py:90-101]().

### Randomizer System Architecture

The following diagram illustrates how the `Randomizer` interacts with AST utilities and type systems to produce a mutated candidate.

**Randomizer Architecture and Entity Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space"
        R["Randomizer (src/randomizer.py)"]
        TM["TypeMap (src/ast_types.py)"]
        AU["ast_util (src/ast_util.py)"]
        RP["RandomizationPass (src/randomizer.py)"]
    end

    subgraph "Transformation Pipeline"
        Input["ca.FileAST"] -->|"build_typemap()"| TM
        Input -->|"compute_node_indices()"| Indices["Indices (starts/ends)"]
        Indices --> R
        TM --> R
        R -->|"random.choice(passes)"| RP
        RP -->|"mutate"| Output["Mutated ca.FileAST"]
    end

    subgraph "Region Logic"
        Region["Region (src/randomizer.py)"]
        Pragma["#pragma _permuter randomizer"]
        Pragma -->|"get_randomization_region()"| Region
        Region -->|"constrains"| RP
    end
```
Sources: [src/randomizer.py:108-143](), [src/randomizer.py:151-174](), [src/ast_util.py:156-172](), [src/ast_types.py:22-27]()

## Randomization Regions

The randomizer can be constrained to specific parts of a function using C pragmas. This is useful when only a specific block of code needs permutation.
*   `#pragma _permuter randomizer start`
*   `#pragma _permuter randomizer end`

The function `get_randomization_region` scans for these pragmas and returns a `Region` object containing the start and end node indices [src/randomizer.py:151-174](). If no pragmas are present, the region is `unbounded` [src/randomizer.py:115-116]().

## Categories of Randomization Passes

The randomizer includes over 30 passes, categorized by the type of mutation they perform.

### 1. Control Flow Mutations
These passes alter the structure of the code without changing its logical outcome.
*   **`pass_if_else_swap`**: Swaps the `iftrue` and `iffalse` blocks of an `if` statement and negates the condition [src/randomizer.py:534-548]().
*   **`pass_loop_if_to_while`**: Converts `for` loops into `while` loops [src/randomizer.py:656-681]().
*   **`pass_switch_to_if`**: Converts a `switch` statement into a chain of `if/else` statements [src/randomizer.py:1057-1100]().
*   **`pass_ternary_to_if`**: Converts `(a ? b : c)` into an `if/else` block [src/randomizer.py:1127-1148]().

### 2. Variable and Expression Mutations
These passes target register allocation and memory access patterns.
*   **`pass_introduce_temp`**: Identifies a sub-expression and assigns it to a new temporary variable, replacing occurrences of that expression with the variable [src/randomizer.py:2026-2136]().
*   **`pass_rename_var`**: Renames local variables to avoid name collisions or to test compiler sensitivity to symbol names [src/randomizer.py:465-492]().
*   **`pass_forward_var`**: Substitutes a variable's usage with its assigned value if the variable is not modified between assignment and use [src/randomizer.py:2139-2244]().

### 3. Arithmetic and Identity Mutations
These passes use mathematical identities to change how values are calculated.
*   **`pass_additive_identity`**: Replaces `x` with `x + 0` or `x - 0` [src/randomizer.py:1262-1272]().
*   **`pass_bit_identity`**: Replaces `x` with `x | 0` or `x & ~0` [src/randomizer.py:1275-1285]().
*   **`pass_commute`**: Swaps operands for commutative operations like `+`, `*`, `&`, `|`, and `^` [src/randomizer.py:514-531]().

### 4. Type and Declaration Mutations
*   **`pass_change_type`**: Randomly changes the type of a local variable (e.g., `s32` to `int`) based on the `TypeMap` [src/randomizer.py:1151-1184]().
*   **`pass_void_return`**: Changes the return type of an external function to `void` if its return value is never used [src/randomizer.py:1187-1218]().

## Implementation Details: Expression Substitution

One of the most complex operations is the introduction and replacement of temporary variables. The logic must ensure that the substitution does not violate side-effect ordering.

**Data Flow for `pass_introduce_temp`**
```mermaid
graph TD
    Start["Select Expression (expr)"] --> Find["find_all_occurrences(expr)"]
    Find --> CheckSideEffects["Check for writes/reads between occurrences"]
    CheckSideEffects -->|"Safe"| CreateTemp["Create ca.Decl for Temp Var"]
    CreateTemp --> ChooseScope["Select insertion point (Block/Index)"]
    ChooseScope --> Insert["insert_statement()"]
    Insert --> Replace["Replace expr with ca.ID(temp)"]
```
Sources: [src/randomizer.py:2026-2136](), [src/ast_util.py:284-301]()

### Probability Constants
The randomizer uses several constants to tune the "aggressiveness" of mutations:
| Constant | Value | Description |
| :--- | :--- | :--- |
| `PROB_RANDOMIZE_TYPE` | 0.3 | Probability of changing the type of a new temporary [src/randomizer.py:45]() |
| `PROB_REUSE_VAR` | 0.5 | Probability of reusing an existing variable instead of creating a new one [src/randomizer.py:48]() |
| `PROB_TEMP_PTR` | 0.05 | Probability of creating a pointer to a temporary instead of a value copy [src/randomizer.py:58]() |
| `PROB_INS_BLOCK_DOWHILE` | 0.5 | Probability of using `do { ... } while(0)` for new blocks [src/randomizer.py:53]() |

## Helper Functions

The `Randomizer` relies on `ast_util` for structural queries:
*   **`compute_write_locations`**: Returns a mapping of variable names to the AST indices where they are modified [src/randomizer.py:189-220]().
*   **`compute_read_locations`**: Returns a mapping of variable names to indices where they are read [src/randomizer.py:223]().
*   **`is_within_loop`**: Determines if a node index is inside a `for`, `while`, or `do-while` loop [src/randomizer.py:350-366]().

Sources:
*   `src/randomizer.py`
*   `src/ast_util.py`
*   `src/ast_types.py`

---

# Page: Compiler and Scorer

# Compiler and Scorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/compiler.py](src/compiler.py)
- [src/objdump.py](src/objdump.py)
- [src/profiler.py](src/profiler.py)
- [src/scorer.py](src/scorer.py)
- [strip_other_fns.py](strip_other_fns.py)
- [test/test_perm.py](test/test_perm.py)

</details>



The **Compiler** and **Scorer** subsystems are responsible for the "evaluate" phase of the permutation loop. The Compiler transforms a generated C source candidate into an object file using a project-specific script, while the Scorer analyzes the resulting binary to calculate a numerical "penalty" score relative to the target code.

## Compiler Wrapper

The `Compiler` class [src/compiler.py:9-69]() serves as a thin wrapper around a shell script (usually `compile.sh`). It manages the lifecycle of temporary source and object files during the high-frequency permutation process.

### Compilation Workflow
1.  **Source Persistence**: The generated C string is written to a temporary `.c` file using `tempfile.NamedTemporaryFile` [src/compiler.py:21-26]().
2.  **Execution**: The class executes the `compile_cmd` (the path to `compile.sh`) via `subprocess.check_call`. It passes the temporary `.c` file as the first argument and the target `.o` path (preceded by `-o`) as the second [src/compiler.py:43-47]().
3.  **Cleanup**: Upon success, the temporary `.c` file is removed, and the path to the `.o` file is returned to the caller. If compilation fails (e.g., due to a syntax error introduced by a randomization pass), it catches `subprocess.CalledProcessError`, cleans up both files, and returns `None` [src/compiler.py:48-52]().
4.  **Debug Mode**: If `debug_mode` is enabled, the compiler saves copies of the source to `./debug_source.c` and the object to `./debug_compiled_object.o` for manual inspection [src/compiler.py:27-35, 60-65]().

### Diagram: Compilation Data Flow
This diagram shows how the `Compiler` class interacts with the filesystem and the external `compile.sh` script.

```mermaid
graph TD
    subgraph "Code Entity Space"
        C["Compiler.compile(source)"]
        SH["compile.sh (External Script)"]
    end

    subgraph "Filesystem (Temp)"
        SRC[".c Temp File"]
        OBJ[".o Temp File"]
    end

    C -->|"writes string"| SRC
    C -->|"subprocess.call"| SH
    SH -->|"reads"| SRC
    SH -->|"outputs"| OBJ
    C -->|"returns path"| OBJ
    C -.->|"try_remove"| SRC
```
**Sources:** [src/compiler.py:17-69]()

---

## Scorer and objdump

The `Scorer` class [src/scorer.py:11-30]() converts compiled object files into numerical scores. It relies on `src/objdump.py` to provide a normalized, architecture-aware disassembly of the code.

### Architecture Support
The `ArchSettings` dataclass [src/objdump.py:35-48]() defines how different instruction sets should be parsed and normalized. Supported architectures include:
*   **MIPS**: Handles branch-likely delay slots and MIPS-specific registers [src/objdump.py:201-219]().
*   **PowerPC (PPC)**: Configured for Broadway/Gekko (GameCube/Wii) with specific relocation string handling [src/objdump.py:222-234]().
*   **ARM32**: Includes VFP/NEON register regex and standard ARM branch mnemonics [src/objdump.py:237-256]().
*   **x86**: Uses `--no-show-raw-insn` to prevent line-wrapping of variable-length instructions [src/objdump.py:258-282]().

### Disassembly Normalization
The `objdump` function [src/objdump.py:313-445]() processes the output of the system's `objdump` tool to create a list of `Line` objects. Key normalization steps include:
*   **Register Hiding**: Optionally stripping register names to focus on instruction flow.
*   **Stack Reference Normalization**: Using regex like `re_sprel` [src/objdump.py:41]() to identify and potentially ignore stack offset differences.
*   **Relocation Stripping**: Identifying symbols and relocations (e.g., `R_MIPS_HI16`) to avoid penalizing address differences that are expected in different compilation environments [src/objdump.py:415-430]().

**Sources:** [src/objdump.py:27-48](), [src/objdump.py:201-282](), [src/scorer.py:31-42]()

---

## Scoring Logic

The score is a "penalty" value; a score of 0 indicates a functional and binary match. The `Scorer.score` method [src/scorer.py:57-180]() calculates this using a combination of instruction sequence matching and line-by-line comparison.

### Penalty Weights
The Scorer applies different weights to different types of mismatches:
| Penalty Type | Value | Description |
| :--- | :--- | :--- |
| `PENALTY_INF` | $10^9$ | Compilation failed or critical error. |
| `PENALTY_INSERTION` | 100 | An extra instruction exists in the candidate. |
| `PENALTY_DELETION` | 100 | A required instruction is missing. |
| `PENALTY_REORDERING` | 60 | Instructions exist but are in the wrong order. |
| `PENALTY_REGALLOC` | 5 | Correct instruction, but uses different registers. |
| `PENALTY_BRANCHDIFF` | 1 | Difference in local branch targets. |
| `PENALTY_STACKDIFF` | 1 | Difference in stack offsets (if enabled). |

### Comparison Algorithms
The Scorer supports two algorithms for comparing instruction sequences:
1.  **Difflib (Default)**: Uses Python's `difflib.SequenceMatcher` [src/scorer.py:39-42]() to find the longest common sub-sequences of instruction mnemonics.
2.  **Levenshtein**: Uses the Levenshtein distance [src/scorer.py:182-205]() for a more rigid edit-distance calculation.

### Diagram: Scoring Pipeline
This diagram maps the `Scorer` methods to the logic of comparing a candidate object file against the target.

```mermaid
graph TD
    subgraph "Scorer Class"
        INIT["__init__(target_o)"]
        SCORE["score(cand_o)"]
        DIFF["diff_sameline()"]
        MATCH["difflib.SequenceMatcher"]
    end

    subgraph "Normalization (objdump.py)"
        OD["objdump()"]
        NORM["ArchSettings (Regex)"]
    end

    INIT -->|"cache target"| OD
    SCORE -->|"disassemble candidate"| OD
    OD --> NORM
    SCORE -->|"compare mnemonics"| MATCH
    MATCH -->|"opcode mismatch"| SCORE
    SCORE -->|"opcode match, check args"| DIFF
    DIFF -->|"check registers"| REG["Penalty: REGALLOC"]
    DIFF -->|"check stack"| STK["Penalty: STACKDIFF"]
```
**Sources:** [src/scorer.py:11-20](), [src/scorer.py:57-180](), [src/objdump.py:35-48]()

### Sameline Differencing
When two instructions have the same mnemonic, `diff_sameline` [src/scorer.py:92-171]() performs a field-by-field comparison:
*   It splits the instruction operands by commas and parentheses [src/scorer.py:137-154]().
*   It ignores mismatches if the field matches a symbol pattern (e.g., `%lo(.data)`) and the original code also had a relocation at that position [src/scorer.py:156-162]().
*   It calculates the absolute difference between stack offsets if `stack_differences` is enabled [src/scorer.py:108-115]().

**Sources:** [src/scorer.py:92-171](), [src/objdump.py:23-25]()

---

# Page: C AST Infrastructure

# C AST Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [perm_pycparser/README](perm_pycparser/README)
- [perm_pycparser/c_parser.py](perm_pycparser/c_parser.py)
- [src/ast_types.py](src/ast_types.py)
- [src/ast_util.py](src/ast_util.py)
- [src/error.py](src/error.py)
- [src/preprocess.py](src/preprocess.py)

</details>



The decomp-permuter relies on a robust C Abstract Syntax Tree (AST) infrastructure to perform semantic transformations on source code. Unlike simple text-based search-and-replace, this layer allows the permuter to understand C types, control flow, and expression hierarchies, enabling sophisticated randomization passes that preserve program logic while varying implementation details.

### Infrastructure Architecture

The following diagram illustrates how the C AST infrastructure bridges the gap between raw source code strings and the internal logic used by the Randomizer.

**From Source to Semantic AST**
```mermaid
graph TD
    subgraph "Natural Language & String Space"
        RAW_C["Raw C Source (base.c)"]
        MACRO_C["Expanded PERM Macros"]
    end

    subgraph "Code Entity Space (src/ast_util.py)"
        PARSER["CParser (perm_pycparser)"]
        FILE_AST["ca.FileAST"]
        UTIL_PARSE["parse_c()"]
        UTIL_TOC["to_c()"]
    end

    subgraph "Semantic Layer (src/ast_types.py)"
        TMAP["TypeMap"]
        RES_TYPE["resolve_typedefs()"]
        EXPR_TYPE["expr_type()"]
    end

    RAW_C -->|PERM expansion| MACRO_C
    MACRO_C --> UTIL_PARSE
    UTIL_PARSE -->|uses| PARSER
    PARSER -->|produces| FILE_AST
    FILE_AST -->|analyzed by| TMAP
    TMAP -->|informs| RES_TYPE
    RES_TYPE -->|used by| EXPR_TYPE
    FILE_AST --> UTIL_TOC
    UTIL_TOC -->|Generates| FINAL_C["Mutated C Source"]

    style RAW_C stroke-dasharray: 5 5
    style FINAL_C stroke-dasharray: 5 5
```
**Sources:** [src/ast_util.py:126-132](), [src/ast_util.py:37-40](), [src/ast_types.py:21-27](), [src/ast_types.py:102-104]()

---

## 3.1 perm_pycparser: Vendored C Parser

The permuter uses a specialized fork of `pycparser` located in `perm_pycparser/`. This version is patched to support various non-standard C syntax extensions commonly found in older or embedded compilers (e.g., GCC attributes, `asm` blocks, and specific keyword extensions).

Key components include:
*   **`c_ast`**: Defines the node classes (e.g., `ca.FuncDef`, `ca.BinaryOp`) that make up the tree.
*   **`CParser`**: The core logic for converting C text into an AST [perm_pycparser/c_parser.py:18-136]().
*   **`c_generator`**: Converts AST nodes back into C source code.

For details, see [perm_pycparser: Vendored C Parser](#3.1).

**Sources:** [perm_pycparser/README:1-5](), [perm_pycparser/c_parser.py:126-136]()

---

## 3.2 ast_util: AST Manipulation Utilities

The `ast_util` module provides the high-level API for interacting with the AST. It handles the practicalities of extracting specific functions from a file, normalizing the tree for comparison, and converting nodes back to strings.

Core utilities include:
*   **`parse_c`**: Parses source code and handles errors by providing context-aware line numbers [src/ast_util.py:126-154]().
*   **`extract_fn`**: Isolates a target function definition from a full `ca.FileAST` [src/ast_util.py:106-123]().
*   **`to_c`**: A wrapper around `PatchedCGenerator` that ensures generated code remains readable and handles special pragmas [src/ast_util.py:37-40]().
*   **`process_pragmas`**: A post-processing step that handles custom permuter directives and MWCC-specific syntax like fixed-address variables [src/ast_util.py:42-86]().

For details, see [ast_util: AST Manipulation Utilities](#3.2).

**Sources:** [src/ast_util.py:126-154](), [src/ast_util.py:106-123](), [src/ast_util.py:89-103]()

---

## 3.3 ast_types: C Type System

To perform type-safe transformations, the permuter maintains a semantic understanding of the C type system. The `ast_types` module provides tools to resolve typedefs, determine the result type of expressions, and compare types for compatibility.

Key features include:
*   **`TypeMap`**: A container that stores typedefs, variable types, and struct definitions found in the AST [src/ast_types.py:21-27]().
*   **`expr_type`**: Recursively determines the `ca.Type` of any given expression node [src/ast_types.py:102-183]().
*   **`resolve_typedefs`**: Unwraps typedef aliases to find the underlying base type [src/ast_types.py:43-51]().
*   **`pointer_decay`**: Implements standard C rules for decaying arrays and functions into pointers during analysis [src/ast_types.py:54-65]().

The `Randomizer` uses these utilities to ensure that, for example, an integer variable is only swapped with another integer-compatible expression.

For details, see [ast_types: C Type System](#3.3).

**Sources:** [src/ast_types.py:21-27](), [src/ast_types.py:43-51](), [src/ast_types.py:102-104]()

---

# Page: perm_pycparser: Vendored C Parser

# perm_pycparser: Vendored C Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mypy.ini](mypy.ini)
- [perm_pycparser/README](perm_pycparser/README)
- [perm_pycparser/c_parser.py](perm_pycparser/c_parser.py)

</details>



The `perm_pycparser` directory contains a vendored and patched version of the `pycparser` library. It serves as the foundation for the decomp-permuter's C AST infrastructure, providing the lexing, parsing, and AST generation capabilities required to manipulate C source code programmatically.

The fork is specifically maintained to support C syntax extensions commonly found in legacy decompilation projects (e.g., N64, PS1, Saturn) that are not part of the standard C99 spec supported by upstream `pycparser`.

### Purpose and Scope
The primary role of `perm_pycparser` is to transform raw C source strings into a structured tree of Python objects (`c_ast.Node`) and vice versa. This allows the `Randomizer` to perform semantic-aware mutations and `ast_util` to perform structural analysis without relying on fragile regex-based transformations.

### Vendoring and Patches
The version in this repository is based on a fork used by the `m2c` (mips-to-c) project, renamed to `perm_pycparser` to avoid namespace collisions [perm_pycparser/README:1-5]().

Key extensions supported by this fork include:
*   **GCC Attributes**: Support for `__attribute__((...))` syntax [perm_pycparser/c_parser.py:110-110]().
*   **Inline Assembly**: Support for `asm`, `__asm__`, and `__asm` keywords, including operands and clobbers [perm_pycparser/c_parser.py:104-109]().
*   **Static Assertions**: Handling of `_Static_assert`.
*   **Non-standard Types**: Pre-defined types like `__builtin_va_list` in the initial scope [perm_pycparser/c_parser.py:161-164]().

### Data Flow: Source to AST
The parsing process is managed by the `CParser` class, which utilizes a PLY (Python Lex-Yacc) implementation.

#### Parsing Pipeline
1.  **Lexing**: The `CLexer` breaks the input string into tokens. It maintains a scope stack to distinguish between identifiers and typedef names [perm_pycparser/c_parser.py:77-81]().
2.  **Scope Tracking**: `CParser` tracks symbol scopes (`_push_scope`, `_pop_scope`) to correctly identify types during the parse [perm_pycparser/c_parser.py:166-171]().
3.  **AST Construction**: The Yacc grammar rules instantiate nodes defined in `c_ast.py`.

**Parser Component Interaction**
```mermaid
graph TD
    subgraph "perm_pycparser/c_parser.py"
        Input["C Source Text"] --> CP["CParser.parse()"]
        CP --> CL["CLexer"]
        CL --> YACC["yacc.yacc()"]
        YACC --> Scope["_scope_stack"]
        Scope --> YACC
    end
    
    subgraph "perm_pycparser/c_ast.py"
        YACC --> Nodes["AST Nodes (FileAST, FuncDef, etc.)"]
    end

    Nodes --> Output["AST Root Node"]
```
**Sources:** [perm_pycparser/c_parser.py:137-157](), [perm_pycparser/c_parser.py:166-171](), [perm_pycparser/c_parser.py:11-13]()

### AST Node Types (`c_ast.py`)
The AST is composed of various node classes. Every node inherits from `c_ast.Node`. These nodes represent the structural elements of the C language.

| Node Category | Example Classes | Purpose |
| :--- | :--- | :--- |
| **Declarations** | `Decl`, `ArrayDecl`, `PtrDecl` | Variable and function signatures. |
| **Statements** | `If`, `For`, `While`, `Return`, `Compound` | Control flow and block structures. |
| **Expressions** | `BinaryOp`, `UnaryOp`, `ID`, `Constant`, `Cast` | Computations and value access. |
| **Types** | `TypeDecl`, `IdentifierType`, `Struct`, `Union` | Type definitions and specifiers. |

### C Generator
The `c_generator.py` module provides the `CGenerator` class, which performs the inverse of the parser: it traverses a `c_ast.Node` tree and produces a formatted C string. The permuter uses a modified version of this (via `ast_util.PatchedCGenerator`) to ensure that the generated code is compatible with specific compiler requirements.

### Static Analysis and Stubs
Because `perm_pycparser` is a complex library with dynamic node generation, the permuter project uses `mypy` for static type checking.

Since `pycparser` nodes often lack explicit type hints in their vendored form, the project maintains a `stubs/` directory. The `mypy.ini` configuration points to this directory to provide type information for the AST nodes during development [mypy.ini:1-15]().

**Type Checking Configuration**
```mermaid
graph LR
    subgraph "Static Analysis"
        MYPY["mypy"]
        CONFIG["mypy.ini"]
        STUBS["stubs/"]
    end

    subgraph "Source Code"
        PERM["permuter.py"]
        IMP["import.py"]
        PC["perm_pycparser/"]
    end

    CONFIG -- "defines" --> MYPY
    STUBS -- "provides types for" --> PC
    MYPY -- "checks" --> PERM
    MYPY -- "checks" --> IMP
```
**Sources:** [mypy.ini:1-15](), [mypy.ini:13-13]()

### Key Classes and Functions

#### `CParser`
*   **Location**: `perm_pycparser/c_parser.py` [perm_pycparser/c_parser.py:18-18]()
*   **Role**: Main entry point for parsing.
*   **Key Method**: `parse(text, filename='', debug=False)` [perm_pycparser/c_parser.py:137-137]().

#### `c_ast.Node`
*   **Location**: `perm_pycparser/c_ast.py`
*   **Role**: Base class for all AST nodes. Provides `children()` and `attr_names` for traversal.

#### `CLexer`
*   **Location**: `perm_pycparser/c_lexer.py`
*   **Role**: Tokenizes C input. Handles the distinction between normal identifiers (`ID`) and type identifiers (`TYPEID`) based on feedback from the parser's scope stack [perm_pycparser/c_parser.py:77-81]().

**Sources:** [perm_pycparser/c_parser.py:18-157](), [perm_pycparser/README:1-5]()

---

# Page: ast_util: AST Manipulation Utilities

# ast_util: AST Manipulation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast_types.py](src/ast_types.py)
- [src/ast_util.py](src/ast_util.py)
- [src/error.py](src/error.py)
- [src/preprocess.py](src/preprocess.py)

</details>



The `ast_util` module provides a suite of high-level functions for parsing, transforming, and serializing C Abstract Syntax Trees (AST). It acts as the bridge between the raw C source code and the structured manipulation required by the `Randomizer` and `import.py`. It utilizes a vendored fork of `pycparser` (`perm_pycparser`) to handle C syntax while adding domain-specific features like pragma processing and AST normalization.

## Core Parsing and Serialization

The module provides standard entry and exit points for C source code.

### parse_c
`parse_c` converts C source code into a `ca.FileAST` [src/ast_util.py:126-132](). It handles `#ident` removal [src/ast_util.py:127]() and automatically invokes `deduplicate_typedefs` to clean up the AST [src/ast_util.py:131](). If a syntax error occurs, it catches `ParseError` and raises a `CandidateConstructionFailure` with context-aware line and column information [src/ast_util.py:133-154]().

### to_c and PatchedCGenerator
`to_c` is the primary function for converting an AST back to C source code [src/ast_util.py:37-40](). It uses the `PatchedCGenerator` class.
*   **PatchedCGenerator**: A subclass of `c_generator.CGenerator` that ensures "else if" blocks remain formatted correctly even after AST normalization (which might otherwise nest them deeply) [src/ast_util.py:89-103]().
*   **process_pragmas**: Post-processes the generated C string to handle permuter-specific pragmas and special syntax like `FIXEDADDR` for MWCC [src/ast_util.py:42-86]().

### Source Processing Pipeline
The following diagram illustrates the flow from raw C source to a manipulated AST and back to source.

**C Source Transformation Flow**
```mermaid
graph TD
    subgraph "Parsing Phase"
    RawSource["Raw C Source"] --> PC["parse_c()"]
    PC --> |"perm_pycparser"| AST["ca.FileAST"]
    AST --> DTD["deduplicate_typedefs()"]
    end

    subgraph "Manipulation Phase"
    DTD --> EX["extract_fn()"]
    EX --> NA["normalize_ast()"]
    NA --> Mut["Randomization Passes"]
    end

    subgraph "Serialization Phase"
    Mut --> TC["to_c()"]
    TC --> PCG["PatchedCGenerator"]
    PCG --> PP["process_pragmas()"]
    PP --> FinalC["Final C Output"]
    end
```
Sources: [src/ast_util.py:37-40](), [src/ast_util.py:126-132](), [src/ast_util.py:89-103]()

## AST Abstractions: Indices and Blocks

To facilitate efficient AST traversal and comparison, `ast_util` defines several helper abstractions.

### Indices
The `Indices` dataclass stores the start and end positions of nodes within a traversal order [src/ast_util.py:16-19](). 
*   **compute_node_indices**: Uses a `NodeVisitor` to assign unique, increasing integer IDs to every node in the AST [src/ast_util.py:156-172](). This is used by the randomizer to track node locations during mutation.

### Block
A `Block` is a type alias representing nodes that contain a sequence of statements, specifically `ca.Compound`, `ca.Case`, or `ca.Default` [src/ast_util.py:22]().

## Key Utility Functions

### extract_fn
`extract_fn` locates a specific function definition within a `ca.FileAST` [src/ast_util.py:106-111](). 
*   It converts other (non-inline) function definitions into declarations to reduce the size of the generated C [src/ast_util.py:112-114]().
*   It removes the `static` storage class from function declarations to ensure they are visible during the scoring/linking phase [src/ast_util.py:115-116]().

### equal_ast
A recursive comparison function that determines if two AST nodes are structurally identical [src/ast_util.py:175-206](). It allows for an optional `cmp` callback to override comparison logic for specific nodes [src/ast_util.py:178]().

### normalize_ast
`normalize_ast` transforms the AST into a canonical form to simplify randomization passes. Key transformations include:
*   Converting `for` loops into `while` loops.
*   Expanding `if (a && b)` into nested `if` statements.
*   Ensuring all `if`/`while`/`for` bodies are wrapped in `ca.Compound` blocks.

### process_pragmas
This function handles the expansion or removal of `#pragma _permuter` directives [src/ast_util.py:42-86]().
*   **sameline**: Joins multiple lines into one to influence compiler line-number tracking [src/ast_util.py:61-64]().
*   **latedefine**: Allows definitions to be preserved through the initial parse and inserted later [src/ast_util.py:65-72]().
*   **b64literal**: Decodes base64-encoded strings directly into the source, used for preserving binary data or complex macros [src/ast_util.py:73-74]().

## Code Entity Mapping

The following diagram maps high-level AST manipulation tasks to the specific classes and functions in `ast_util.py`.

**Task to Entity Mapping**
```mermaid
graph LR
    subgraph "Task: Parse & Clean"
    T1["Parse Source"] --> parse_c["parse_c()"]
    T2["Deduplicate Types"] --> d_types["deduplicate_typedefs()"]
    end

    subgraph "Task: Extract & Prepare"
    T3["Isolate Function"] --> extract_fn["extract_fn()"]
    T4["Canonicalize AST"] --> norm["normalize_ast()"]
    end

    subgraph "Task: Inspect & Compare"
    T5["Check Equality"] --> eq["equal_ast()"]
    T6["Index Nodes"] --> cni["compute_node_indices()"]
    end

    subgraph "Task: Serialize"
    T7["Generate C"] --> to_c["to_c()"]
    T8["Handle Macros"] --> pp["process_pragmas()"]
    end
```
Sources: [src/ast_util.py:37](), [src/ast_util.py:42](), [src/ast_util.py:106](), [src/ast_util.py:126](), [src/ast_util.py:156](), [src/ast_util.py:175]()

## Type Integration
`ast_util` relies heavily on `src/ast_types.py` for type-aware transformations.
*   **expr_type**: Determines the C type of an arbitrary expression node [src/ast_types.py:102-176]().
*   **resolve_typedefs**: Unwraps `typedef` aliases to find the underlying base type [src/ast_types.py:43-51]().
*   **pointer_decay**: Implements C rules for decaying arrays and functions into pointers [src/ast_types.py:54-65]().

Sources: [src/ast_util.py:1-206](), [src/ast_types.py:1-176]()

---

# Page: ast_types: C Type System

# ast_types: C Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ast_types.py](src/ast_types.py)
- [src/error.py](src/error.py)
- [src/preprocess.py](src/preprocess.py)

</details>



The `ast_types` module provides a simplified representation of the C type system tailored for the needs of the AST randomizer. It enables type-aware transformations by tracking variable declarations, resolving `typedef` chains, and simulating C's expression type promotion and pointer decay rules.

To maintain performance and simplicity during randomization, the system makes several assumptions:
- `const` and `volatile` qualifiers are ignored [src/ast_types.py:4-4]().
- Arithmetic operations promote all integer-like types to `int` [src/ast_types.py:5-5]().
- Variable names are assumed to be unique across the entire AST being processed [src/ast_types.py:6-6]().

## Type Representation and TypeMap

The system uses `perm_pycparser` nodes to represent types. The core data structure is the `TypeMap`, which acts as a symbol table for types and variable scopes.

### The TypeMap Class
The `TypeMap` dataclass stores the state necessary to resolve types during AST traversal.

| Field | Type | Description |
| :--- | :--- | :--- |
| `typedefs` | `Dict[str, Type]` | Maps alias names to their underlying `ca.Type` [src/ast_types.py:23-23](). |
| `var_types` | `Dict[str, Type]` | Maps variable names to their declared types [src/ast_types.py:24-24](). |
| `local_vars` | `Set[str]` | Tracks which variables are local to the current function [src/ast_types.py:25-25](). |
| `struct_defs` | `Dict[str, StructUnion]` | Stores definitions for `struct` and `union` types [src/ast_types.py:26-26](). |

### Type Resolution Logic
The system provides utilities to normalize types into a "canonical" form that the randomizer can easily compare.

- **`resolve_typedefs`**: Recursively follows `typedef` aliases until it reaches a base type (e.g., `int`, `struct`, or `PtrDecl`) [src/ast_types.py:43-51]().
- **`pointer_decay`**: Implements C's decay rules, converting `ArrayDecl` to `PtrDecl`, `FuncDecl` to a pointer to a function, and `Enum` types to `int` [src/ast_types.py:54-65]().

### Code Entity Mapping: Type Resolution
The following diagram shows how `ast_types` functions interact with `perm_pycparser` nodes to resolve types.

"C Type System Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["C Source Code"]
        B["Type Aliases"]
        C["Array to Pointer"]
    end

    subgraph "Code Entity Space (ast_types.py)"
        node_decl["ca.Decl"]
        typemap["TypeMap"]
        fn_get_type["get_decl_type()"]
        fn_resolve["resolve_typedefs()"]
        fn_decay["pointer_decay()"]
        
        node_decl --> fn_get_type
        fn_get_type --> fn_resolve
        fn_resolve -- "Lookup in typemap.typedefs" --> typemap
        fn_resolve --> fn_decay
        fn_decay -- "Convert ArrayDecl to PtrDecl" --> result["SimpleType"]
    end

    A --> node_decl
    B --> fn_resolve
    C --> fn_decay
```
Sources: [src/ast_types.py:22-27](), [src/ast_types.py:43-51](), [src/ast_types.py:54-65](), [src/ast_types.py:68-73]()

---

## Expression Type Inference

The `expr_type` function is the engine's core for determining the resulting type of any given C expression. It recursively evaluates the AST to simulate C's type rules.

### Key Inference Rules
- **Constants**: String literals return `char*`, while numeric constants are mapped to their respective basic types [src/ast_types.py:120-125]().
- **Unary Operators**: 
    - `&` (address-of) creates a `PtrDecl` [src/ast_types.py:131-132]().
    - `*` (dereference) uses `deref_type` to peel a pointer layer [src/ast_types.py:133-135]().
- **Binary Operators**:
    - Arithmetic (`+`, `-`, etc.) handles pointer arithmetic (e.g., `ptr + int` returns the pointer type) and floating-point promotion [src/ast_types.py:156-176]().
    - Comparisons and logical ops always return `int` [src/ast_types.py:150-153]().
- **Struct References**: `node.field` lookups are resolved via `struct_member_type`, which searches the `struct_defs` in the `TypeMap` [src/ast_types.py:82-99](), [src/ast_types.py:108-117]().

### Function: `decayed_expr_type`
This is a convenience wrapper frequently used by the randomizer. it calls `expr_type` and immediately applies `pointer_decay` to the result, ensuring the type is in a format suitable for assignment or comparison [src/ast_types.py:192-193]().

Sources: [src/ast_types.py:82-100](), [src/ast_types.py:102-183](), [src/ast_types.py:192-193]()

---

## Type Comparison and Compatibility

The randomizer uses `same_type` to determine if a transformation (like swapping two variables) is type-safe.

### `same_type` Implementation
This function compares two types for equivalence after resolving typedefs. It is strict about structure:
1. It resolves typedefs for both types [src/ast_types.py:202-203]().
2. If both are `PtrDecl`, it recursively compares the pointed-to types [src/ast_types.py:206-207]().
3. If both are `TypeDecl`, it compares the underlying `IdentifierType`, `Struct`, or `Union` names [src/ast_types.py:208-217]().

### `build_typemap`
Before randomization begins, `build_typemap` scans the entire AST to populate a `TypeMap`.

"TypeMap Construction Process"
```mermaid
graph TD
    subgraph "AST Traversal (build_typemap)"
        root["ca.FileAST"]
        walk["Recursive Walk"]
        
        root --> walk
        
        walk -- "ca.Typedef" --> add_td["Add to TypeMap.typedefs"]
        walk -- "ca.Decl (Global)" --> add_var["Add to TypeMap.var_types"]
        walk -- "ca.Struct/Union" --> add_struct["Add to TypeMap.struct_defs"]
        
        subgraph "Function Context"
            fn["ca.FuncDef"]
            walk_fn["Walk Function Body"]
            fn --> walk_fn
            walk_fn -- "ca.Decl (Local)" --> add_local["Add to TypeMap.local_vars"]
        end
    end
```
Sources: [src/ast_types.py:196-222](), [src/ast_types.py:225-263]()

## Key Functions Reference

| Function | Purpose |
| :--- | :--- |
| `basic_type(name)` | Creates a new `ca.TypeDecl` for a primitive type name [src/ast_types.py:33-36](). |
| `deref_type(type, typemap)` | Returns the base type of a pointer or array [src/ast_types.py:76-79](). |
| `allowed_basic_type(type, typemap, names)` | Checks if a type resolves to one of the specified basic types (e.g., "float", "double") [src/ast_types.py:186-189](). |
| `is_scalar(type, typemap)` | Returns true if the type is a pointer or a basic arithmetic type [src/ast_types.py:266-271](). |

Sources: [src/ast_types.py:33-40](), [src/ast_types.py:76-79](), [src/ast_types.py:186-189](), [src/ast_types.py:266-271]()

---

# Page: Import Pipeline

# Import Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [import.py](import.py)
- [prelude.inc](prelude.inc)

</details>



The `import.py` script serves as the primary entry point for bringing code from an existing decompression project into the permuter. It automates the extraction of target functions, discovery of build parameters, and the creation of a standalone workspace for permutation.

### Overview of the Import Process

The pipeline transforms a project's source file and assembly into a localized `nonmatchings/` directory containing everything needed for the `permuter.py` to run independently of the original build system.

1.  **Function Extraction**: Identifies the target function in the C file and the corresponding target assembly.
2.  **Build Discovery**: Determines how the original project compiles the file (e.g., by running `make` or `ninja` in dry-run mode).
3.  **Preprocessing**: Runs the C preprocessor to resolve includes and macros while preserving specific patterns needed for permutation.
4.  **AST Pruning**: Uses the C AST to strip away unrelated functions and types, minimizing the search space and compilation time.
5.  **Workspace Creation**: Generates a `base.c`, `target.s`, `settings.toml`, and a `compile.sh` script.

### Import Pipeline Architecture

The following diagram illustrates the flow of data from the target project into the permuter's internal structure.

**Data Flow: Project to Permuter Workspace**
```mermaid
graph TD
    ProjectC["Project C File"] -->|import_c_file| CPP["C Preprocessor (cpp)"]
    ProjectASM["Project ASM/GLOBAL_ASM"] -->|parse_asm| PrunedASM["Pruned Target ASM"]
    
    subgraph "import.py Logic"
        CPP -->|preprocess_c_with_macros| RawC["Preprocessed C"]
        RawC -->|prune_source| AST["C AST (ast_util)"]
        AST -->|extract_fn| FinalC["Minified C Source"]
        
        BuildSystem["Build System (Make/Ninja)"] -->|find_build_command_line| CmdLine["Compiler Flags"]
        CmdLine -->|fixup_build_command| CompileScript["compile.sh"]
    end

    FinalC --> Workspace["nonmatchings/func_name/"]
    PrunedASM --> Workspace
    CompileScript --> Workspace
    Weights["default_weights.toml"] --> Workspace
```
**Sources:** [import.py:223-263](), [import.py:343-398](), [import.py:469-541]()

### Key Components

| Component | Function/Logic | Description |
| :--- | :--- | :--- |
| **Build Discovery** | `find_build_command_line` | Interrogates the project build system to find the exact compiler flags used for the target file. |
| **ASM Parser** | `parse_asm` | Extracts the target function's assembly, supporting both standalone `.s` files and `GLOBAL_ASM` blocks. |
| **C Preprocessor** | `preprocess_c_with_macros` | Handles macro preservation (like `PERM` macros) and handles platform-specific `cpp` quirks. |
| **Source Pruner** | `prune_source` | Leverages `ast_util.prune_ast` to remove unused declarations and functions. |

### Build System Integration

The permuter must replicate the exact compiler environment of the original project to ensure matching scores are meaningful. The `import.py` script attempts to find the command line by executing the build system with "dry-run" flags (e.g., `make -n` or `ninja -t commands`).

Once found, the command is passed through `fixup_build_command` to remove flags that interfere with the permuter (such as those related to `asm-processor` or dependency tracking) and to ensure the output is directed to the correct temporary files.

For details, see [Build System Integration](#4.1).

**Sources:** [import.py:266-340](), [import.py:401-466]()

### C Preprocessing and Pruning

To make the permutation process efficient, the source code is heavily minified. This involves:
*   **Macro Handling**: Using `STUB_FN_MACROS` to ignore non-standard C attributes that might break the parser [import.py:66-71]().
*   **AST Manipulation**: Using `ast_util.extract_fn` to isolate the target function [import.py:527-529]().
*   **Type Deduplication**: Cleaning up the resulting header-like blob of types and declarations to ensure it is valid C.

The resulting `base.c` is a self-contained file containing only the necessary types, global variables, and the function to be permuted.

For details, see [C Preprocessing and Pruning](#4.2).

**Sources:** [import.py:469-541](), [src/ast_util.py:848-870]()

### Workspace Layout

The end result of the import pipeline is a directory within `nonmatchings/`.

| File | Source/Entity | Purpose |
| :--- | :--- | :--- |
| `base.c` | `FinalC` | The minified source code to be permuted. |
| `target.s` | `ret[1]` from `parse_asm` | The original assembly we are trying to match. |
| `compile.sh` | `Compiler` flags | Shell script that the permuter calls to build candidates. |
| `settings.toml` | `get_default_randomization_weights` | Configuration for the permuter, including compiler type and weights. |

**Sources:** [import.py:544-598](), [import.py:34-34]()

---

# Page: Build System Integration

# Build System Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [arm32_compile_example.sh](arm32_compile_example.sh)
- [import.py](import.py)
- [mips_compile_example.sh](mips_compile_example.sh)
- [mwcceppc_compile_example.sh](mwcceppc_compile_example.sh)
- [prelude.inc](prelude.inc)

</details>



The `decomp-permuter` build system integration is primarily managed by `import.py`. This component is responsible for bridging the gap between a target project's build environment (e.g., Make, Ninja) and the permuter's standalone execution environment. It automates the discovery of compiler flags, handles assembly extraction from `GLOBAL_ASM` blocks, and generates a `compile.sh` script that replicates the project's build process.

## Build Command Discovery

The function `find_build_command_line` is the entry point for determining how a specific C file is compiled within the original project [import.py:314-315](). It supports several discovery methods to ensure compatibility with different project structures.

### Dry-run Execution
The primary method involves running the project's build tool (typically `make` or `gmake`) in dry-run mode [import.py:328-333]().
1. The script executes `make -n` (or a user-provided command) with any additional flags passed to `import.py`.
2. It captures the standard output and searches for lines containing the target C file's name [import.py:344-345]().
3. If a match is found, it extracts the full command line used to compile that file.

### Compile Commands Database
If a `compile_commands.json` file exists in the project root, `import.py` can parse it to find the exact flags used by the build system [import.py:317-326](). This is often more reliable for complex Ninja-based builds.

### Build Command Fixup
Once a command line is found, `fixup_build_command` is called to sanitize it for the permuter [import.py:270-271](). This process includes:
- **Stripping `asm-processor`**: Many MIPS projects use a wrapper called `asm-processor` to inject assembly into C. The permuter handles assembly differently, so it removes the wrapper and its arguments (e.g., `--post-cpp`) to reveal the underlying compiler call [import.py:284-301]().
- **Dependency File Removal**: Arguments like `-MD` or `-MMD` that generate dependency files are removed to avoid cluttering the permuter's temporary directories [import.py:302-304]().
- **Output Redirection**: The output object file argument (`-o path/to/obj`) is identified so it can be replaced with a generic `$3` variable in the generated script [import.py:305-311]().

### Build Command Data Flow

The following diagram illustrates how a raw build command is transformed into a permuter-compatible template.

**Title: Build Command Transformation Flow**
```mermaid
graph TD
    subgraph "Project Environment"
        A["make -n [flags]"] -- "Capture Stdout" --> B["Raw Build String"]
        C["compile_commands.json"] -- "JSON Parse" --> B
    end

    subgraph "import.py: fixup_build_command"
        B --> D["shlex.split()"]
        D --> E["Filter asm-processor"]
        E --> F["Filter -MD/-MMD"]
        F --> G["Identify -o target"]
        G --> H["Replace input/output with $1/$3"]
    end

    H --> I["compile.sh Template"]

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
Sources: [import.py:270-311](), [import.py:314-366]()

## GLOBAL_ASM and Assembly Handling

The permuter often works with "non-matching" functions that are still linked as raw assembly in the original project. `import.py` automates the extraction of this assembly.

### GLOBAL_ASM Macro Handling
The `find_global_asm_func` function scans the C source for `GLOBAL_ASM("path/to/asm.s")` or `#pragma GLOBAL_ASM` directives [import.py:153-174](). 
- It resolves the relative path to the assembly file [import.py:178]().
- It searches the referenced file for the specific function label (e.g., `glabel func_name`) [import.py:190-192]().
- The extracted assembly is then passed to `prune_asm` to clean up sections and non-standard directives [import.py:213]().

### Assembly Pruning
The `prune_asm` function processes the raw assembly to ensure it is compatible with the permuter's `objdump`-based scoring [import.py:98-99]().
- **Section Handling**: It tracks the current section (e.g., `.text`, `.data`) [import.py:102-119]().
- **Late Rodata**: It handles the `.late_rodata` section (common in N64 decompilation) by moving it to the end of the file under a standard `.rodata` header [import.py:121-137]().
- **Label Extraction**: It identifies the function name from `glabel` or `.globl` directives to verify it matches the expected function [import.py:126-133]().

### Assembly Prelude
To ensure the assembly can be compiled standalone, `import.py` includes `prelude.inc` [import.py:58](). This file defines standard MIPS macros (`glabel`, `dlabel`, etc.) and register aliases for the o32 ABI [prelude.inc:1-84]().

Sources: [import.py:98-150](), [import.py:153-195](), [prelude.inc:1-84]()

## Compile Script Generation

The final step of the integration is generating the `compile.sh` script and the `settings.toml` file.

### compile.sh Structure
The generated `compile.sh` is a shell script that the `Compiler` class invokes during each permutation attempt. It typically takes three arguments:
1. `$1`: The temporary C source file (generated by the permuter).
2. `$2`: (Optional) A base object file for context.
3. `$3`: The target output object file path.

Example generated command:
```bash
mips-linux-gnu-gcc -O2 -G0 -mhard-float "$1" -c -o "$3"
```
[import.py:464-474]()

### Settings Configuration
`import.py` creates a `settings.toml` file in the function's directory. This file stores metadata required for the permuter to run, including:
- `object_type`: The target architecture (e.g., `mips`, `ppc`) [import.py:489]().
- `compiler_type`: The compiler family (e.g., `gcc`, `mwcc`) [import.py:490]().
- `base_score`: The initial score of the un-permuted code [import.py:504]().

### Integration Entity Map

This diagram maps the high-level build concepts to the specific functions and files in the codebase.

**Title: Build System Integration Entity Map**
```mermaid
classDiagram
    class ImportProcess {
        +find_build_command_line()
        +fixup_build_command()
        +find_global_asm_func()
    }
    class AssemblyProcessing {
        +prune_asm()
        +prelude.inc
    }
    class OutputFiles {
        +compile.sh
        +settings.toml
    }

    ImportProcess --> AssemblyProcessing : "extracts asm"
    ImportProcess --> OutputFiles : "generates"
    AssemblyProcessing --> OutputFiles : "provides target asm"

    note for ImportProcess "Defined in import.py"
    note for OutputFiles "Created in create_directory()"
```
Sources: [import.py:223-268](), [import.py:314-366](), [import.py:481-512]()

---

# Page: C Preprocessing and Pruning

# C Preprocessing and Pruning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [import.py](import.py)
- [prelude.inc](prelude.inc)
- [src/ast_util.py](src/ast_util.py)

</details>



The C preprocessing and pruning stage is a critical part of the `import.py` pipeline. It transforms raw source code from a project's build tree into a self-contained, minimized C file (`base.c`) suitable for the permutation engine. This process involves invoking the C preprocessor (CPP) with specific flags to handle platform-specific extensions, preserving macros that must remain in the output, and using AST-based pruning to remove unused declarations.

## C Preprocessing (import_c_file)

The `import_c_file` function manages the initial transformation of the source C file into a preprocessed state [import.py:461-462](). It handles platform differences, such as locating `cpp-` on macOS via Homebrew [import.py:39-54]().

### CPP Invocation and Flags
The system uses a standard `cpp` command with specific flags to ensure the output is clean and compatible with the `pycparser` based AST tools:
*   `-P`: Inhibits the generation of line markers [import.py:64]().
*   `-undef`: Do not predefine any system-specific or GCC-specific macros [import.py:64]().
*   `STUB_FN_MACROS`: A set of definitions used to nullify problematic C extensions like `_Static_assert`, `__attribute__`, and `GLOBAL_ASM` so they do not cause parser errors [import.py:66-71]().

### Macro Preservation
To maintain functionality while allowing the AST parser to work, certain macros are handled specially via `preprocess_c_with_macros` [import.py:433-435]().
1.  **Latedefines**: Lines starting with `#define` are wrapped in `#pragma _permuter latedefine` blocks [import.py:447-450]().
2.  **Base64 Literals**: Complex or non-standard literals are encoded into base64 and wrapped in `#pragma _permuter b64literal` [import.py:452-456]().

These pragmas are later processed by `ast_util.process_pragmas` to restore the original code or macros after the AST has been generated and manipulated [src/ast_util.py:42-87]().

### Preprocessing Data Flow
The following diagram illustrates how raw C source is transformed into a preprocessed string.

**C Preprocessing Flow**
```mermaid
graph TD
    subgraph "import.py"
        A["Source .c File"] --> B["preprocess_c_with_macros()"]
        B --> C["STUB_FN_MACROS (-D__attribute__=, etc)"]
        C --> D["cpp -P -undef"]
        D --> E["Preprocessed Source"]
    end
    
    subgraph "Macro Preservation"
        E --> F["#define -> latedefine pragma"]
        F --> G["Non-standard literals -> b64literal pragma"]
    end
    
    G --> H["import_c_file() Result"]
```
Sources: [import.py:39-71](), [import.py:433-462](), [src/ast_util.py:42-87]()

## AST-Based Pruning (prune_source)

Once preprocessed, the source is typically too large for efficient permutation because it contains every header included by the original project. The `prune_source` function reduces this to only the necessary components [import.py:476-477]().

### Pruning Logic
The pruning process follows these steps:
1.  **Parsing**: The preprocessed string is parsed into a `FileAST` using `ast_util.parse_c` [import.py:483]().
2.  **Function Extraction**: The target function is located and extracted from the AST [import.py:484]().
3.  **Dependency Analysis**: The system identifies all types (structs, unions, enums, typedefs) and global declarations used by the target function.
4.  **AST Minimization**: `ast_util.prune_ast` is called to strip away any nodes in the `FileAST` that are not reached by the target function's dependency graph [import.py:485]().
5.  **Typedef Deduplication**: Redundant typedefs are merged to keep the output clean [src/ast_util.py:131]().

### AST Utility Integration
The pruning relies heavily on `src/ast_util.py` to navigate and modify the C structure.

| Function | Role in Pruning |
| :--- | :--- |
| `parse_c` | Converts preprocessed C string to `ca.FileAST` [src/ast_util.py:126-154](). |
| `extract_fn` | Finds the `ca.FuncDef` for the target function name [src/ast_util.py:106-123](). |
| `prune_ast` | Removes unused global declarations and types from the AST [import.py:485](). |
| `to_c` | Converts the pruned AST back into a C string, applying pragma fixes [src/ast_util.py:37-40](). |

**Pruning and AST Extraction**
```mermaid
graph LR
    subgraph "ast_util.py"
        AST["ca.FileAST"]
        FN["ca.FuncDef"]
    end

    Input["Preprocessed Source"] -- "parse_c()" --> AST
    AST -- "extract_fn()" --> FN
    FN -- "Identify Dependencies" --> Pruner["prune_ast()"]
    Pruner -- "Remove Unused Nodes" --> AST
    AST -- "to_c()" --> Output["base.c"]
```
Sources: [import.py:476-486](), [src/ast_util.py:106-154]()

## decomp.me Integration

The permuter supports importing directly from [decomp.me](https://decomp.me) "scratches". This is handled within the import logic by fetching scratch metadata via the API.

### Implementation Details
*   **Fetch**: The script detects a `decomp.me` URL and fetches the JSON representation of the scratch [import.py:276-281]().
*   **Context Extraction**: The "context" (headers/types) and "source" (function body) are combined [import.py:284-285]().
*   **Platform Mapping**: The scratch's compiler and architecture are mapped to local equivalents (e.g., `n64` maps to MIPS) to configure the local `compile.sh` [import.py:291-310]().

### Data Flow: decomp.me to Permuter
```mermaid
sequenceDiagram
    participant U as User
    participant I as import.py
    participant D as decomp.me API
    participant P as Permuter Directory

    U->>I: ./import.py https://decomp.me/scratch/XYZ
    I->>D: GET /api/scratch/XYZ
    D-->>I: JSON (context, source, target_asm, flags)
    I->>I: Combine context + source
    I->>I: prune_source()
    I->>P: Create base.c, target.s, settings.toml
```
Sources: [import.py:270-320]()

## Key Functions and Classes

### `import_c_file(c_file, defines)`
Invokes the C preprocessor. It uses `preprocess_c_with_macros` to protect specific C constructs before passing the code to the external `cpp` binary.
*   **Source**: [import.py:461-474]()

### `prune_source(source, func_name)`
The primary interface for AST-based minimization. It parses the C code, extracts the specific function requested by the user, and discards everything else that isn't required for that function to compile.
*   **Source**: [import.py:476-487]()

### `ast_util.process_pragmas(source)`
A post-processing step for the generated C string. It converts `#pragma _permuter` instructions back into valid C code or macros. For example, it converts `FIXEDADDR(0x1234)` back to the MWCC-specific `: 0x1234` bitfield/address syntax.
*   **Source**: [src/ast_util.py:42-87]()

### `ast_util.extract_fn(ast, fn_name)`
Searches a `FileAST` for a `FuncDef` matching `fn_name`. If found, it returns the node and its index. It also converts other functions in the file into declarations (prototypes) to satisfy dependencies without including their bodies.
*   **Source**: [src/ast_util.py:106-123]()

Sources: [import.py:461-487](), [src/ast_util.py:42-123]()

---

# Page: permuter@home Distributed System

# permuter@home Distributed System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/net/client.py](src/net/client.py)
- [src/net/core.py](src/net/core.py)
- [src/net/evaluator.py](src/net/evaluator.py)
- [src/net/server.py](src/net/server.py)

</details>



The **permuter@home** (p@h) system is a distributed computing extension for `decomp-permuter`. It allows a central controller to coordinate work between "Clients" (users wanting to permute a function) and "Workers" (servers providing CPU cycles). This architecture enables massive parallelization of the permutation process across multiple machines while maintaining a secure, sandboxed environment for code execution.

### System Architecture

The system consists of three primary roles:
1.  **Client**: The user-facing side that packages a local permutation task into a portable format and submits it to the network.
2.  **Worker (Server)**: A provider machine that receives tasks, executes them within a Docker sandbox, and returns improved results.
3.  **Controller**: A central hub (written in Rust) that manages connections, performs access control (vouching), and routes work between clients and workers.

#### Data Flow and Code Entity Map

The following diagram illustrates how high-level roles map to specific classes and modules in the codebase.

```mermaid
graph TD
    subgraph "Client Side (Python)"
        A["pah.py CLI"] -- "initializes" --> B["Connection [src/net/client.py]"]
        B -- "packages" --> C["PermuterData [src/net/core.py]"]
    end

    subgraph "Controller (Rust)"
        D["Controller [src/net/controller/]"]
    end

    subgraph "Worker Side (Python/Docker)"
        E["Server [src/net/server.py]"] -- "spawns" --> F["evaluator.py [src/net/evaluator.py]"]
        F -- "sandboxes" --> G["DockerPort [src/net/server.py]"]
    end

    B <== "Encrypted SocketPort" ==> D
    D <== "Encrypted SocketPort" ==> E
    E <== "FilePort (stdin/out)" ==> F
```
Sources: [src/net/client.py:108-128](), [src/net/server.py:243-265](), [src/net/evaluator.py:1-20](), [src/net/core.py:47-62]()

---

### Core Components

#### 5.1 [Network Protocol and Core](#5.1)
The networking layer is built on a custom framing protocol defined in `src/net/core.py`. It utilizes the `Port` abstraction to handle encrypted communication using **NaCl** (Networking and Cryptography library). 
*   **Encryption**: All traffic is encrypted using `SecretBox` or `Box` with incremental nonces to prevent replay attacks [src/net/core.py:225-231]().
*   **Serialization**: The `PermuterData` dataclass serves as the universal container for transferring a permutation task, including the source code, target binary, and the compilation script [src/net/core.py:47-62]().
*   **Version Pinning**: The `PERMUTER_VERSION` constant ensures that clients and servers are compatible [src/net/core.py:22]().

For details, see [Network Protocol and Core](#5.1).

#### 5.2 [Client (permuter@home user side)](#5.2)
The client logic in `src/net/client.py` is responsible for bridging a local `Permuter` instance to the remote network.
*   **Portability**: The `make_portable_permuter` function transforms local file paths into a portable `PermuterData` object [src/net/client.py:83-105]().
*   **Script Fixups**: `_make_script_portable` modifies shell scripts to remove absolute paths and machine-specific directories [src/net/client.py:55-80]().
*   **Feedback Loop**: The `Connection` class manages the asynchronous exchange of `Task` and `Feedback` items between the local UI and the remote worker [src/net/client.py:108-137]().

For details, see [Client (permuter@home user side)](#5.2).

#### 5.3 [Worker Server and Evaluator](#5.3)
The worker component consists of a management layer (`server.py`) and an execution node (`evaluator.py`).
*   **Orchestration**: `NetThread` handles the network I/O while `ServerInner` manages the lifecycle of worker processes [src/net/server.py:243-265]().
*   **Sandboxing**: Execution happens inside `evaluator.py`, which is typically run inside a Docker container via `DockerPort` to isolate the host system from potentially malicious compile scripts [src/net/server.py:1450-1480]().
*   **Parallelism**: The `multiprocess_worker` function in the evaluator allows a single worker node to utilize multiple CPU cores for candidate evaluation [src/net/evaluator.py:190-210]().

For details, see [Worker Server and Evaluator](#5.3).

#### 5.4 [Controller Server (Rust)](#5.4)
The Controller is a high-performance hub located in `src/net/controller/`. It does not perform permutations itself but acts as a matchmaker.
*   **Routing**: It tracks available workers and active clients, routing `Work` packets to workers based on priority and availability.
*   **Security**: Implements a "vouch" system where trusted users must approve new participants before they can contribute or request work.
*   **Persistence**: Uses a database (handled in `db.rs` and `save.rs`) to maintain stats and user permissions across restarts.

For details, see [Controller Server (Rust)](#5.4).

#### 5.5 [pah.py CLI and Systray](#5.5)
Users interact with the system primarily through `pah.py`.
*   **Commands**: Supports `run-client`, `run-server`, `vouch`, and `stats` [pah.py]().
*   **Systray**: A Go-based helper provides desktop notifications and status icons for the distributed process.
*   **Resilience**: The `Reconnector` class implements exponential backoff to handle intermittent network failures [src/net/client.py]().

For details, see [pah.py CLI and Systray](#5.5).

---

### Security Model

The security of p@h relies on three layers:
1.  **Transport Security**: NaCl-encrypted ports ensure that code and binaries cannot be intercepted or tampered with in transit [src/net/core.py:225-245]().
2.  **Access Control**: The Controller requires a valid `SigningKey` in `pah.conf`. Users must be "vouched" by existing trusted members to prevent sybil attacks [src/net/core.py:104-110]().
3.  **Execution Isolation**: Workers run the `evaluator.py` inside Docker containers with restricted memory, CPU, and disabled networking to mitigate the risk of executing arbitrary code from the `compile_script` [src/net/server.py:1450-1465]().

| Component | Security Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Core** | Encryption / Framing | `Port`, `SocketPort`, `SecretBox` |
| **Controller** | Authentication / Vouching | `src/net/controller/` |
| **Worker** | Sandboxing / Resource Limits | `DockerPort`, `evaluator.py` |

Sources: [src/net/core.py:12-20](), [src/net/server.py:237-242](), [src/net/evaluator.py:1-10]()

---

# Page: Network Protocol and Core

# Network Protocol and Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/net/cmd/setup.py](src/net/cmd/setup.py)
- [src/net/cmd/vouch.py](src/net/cmd/vouch.py)
- [src/net/core.py](src/net/core.py)

</details>



This page documents the foundational networking layer and data structures used by the **permuter@home** (p@h) distributed system. It covers the communication abstractions, security mechanisms, and the lifecycle of a connection between clients, servers, and the controller.

## Port Abstraction and Transport

The codebase abstracts network communication through the `Port` class, which provides a uniform interface for encrypted, framed message passing. This allows the system to treat standard network sockets and specialized communication channels (like Docker-sandboxed streams) identically.

### Port Hierarchy

*   **`Port`**: An abstract base class defining the interface for sending/receiving encrypted JSON and raw bytes [src/net/core.py:225-241]().
*   **`SocketPort`**: An implementation using standard Python `socket` objects for network communication [src/net/core.py:326-347]().
*   **`FilePort`**: An implementation using `BinaryIO` streams (stdin/stdout), primarily used for communication with the Docker-sandboxed evaluator [src/net/core.py:349-368]().

### Data Framing and Encryption

All communication through a `Port` is encrypted using the **PyNaCl** library. The protocol uses `Box` (public-key encryption) or `SecretBox` (secret-key encryption) with unique nonces for every message to prevent replay attacks [src/net/core.py:227-230]().

Messages are framed with a 4-byte length prefix (little-endian) followed by the encrypted payload [src/net/core.py:252-254]().

**Entity Mapping: Transport and Security**

```mermaid
graph TD
    subgraph "Logic Space"
        Handshake["connect() Handshake"]
        Security["NaCl Encryption"]
        Serialization["JSON + Binary Payload"]
    end

    subgraph "Code Entity Space"
        Port["class Port (core.py)"]
        SocketPort["class SocketPort (core.py)"]
        FilePort["class FilePort (core.py)"]
        Box["nacl.public.Box"]
        PermData["class PermuterData (core.py)"]
    end

    Handshake --> Port
    Security --> Box
    Serialization --> PermData
    Port -- "Inherits" --> SocketPort
    Port -- "Inherits" --> FilePort
    SocketPort -- "Wraps" --> socket["socket.socket"]
    FilePort -- "Wraps" --> BinaryIO["BinaryIO (stdin/stdout)"]
```

**Sources:** [src/net/core.py:225-368]()

---

## Connection Handshake

The `connect()` function establishes a secure link to the p@h controller. It performs a multi-step handshake involving public key exchange and version verification.

### Handshake Sequence

1.  **Key Exchange**: The client generates an ephemeral `PrivateKey` and sends the corresponding `PublicKey` to the server [src/net/core.py:378-380]().
2.  **Server Identity**: The server responds with its own public key. The client verifies this against the `server_verify_key` stored in `pah.conf` [src/net/core.py:382-386]().
3.  **Authentication**: The client sends its `signing_key` and a signature to prove its identity to the controller [src/net/core.py:392-396]().
4.  **Version Check**: The client sends `PERMUTER_VERSION`. If the server is running an incompatible version, the connection is terminated [src/net/core.py:401-404]().

**Handshake Data Flow**

```mermaid
sequenceDiagram
    participant C as Client (pah.py)
    participant S as Controller (Rust/Server)
    
    Note over C: read_config() -> pah.conf
    C->>S: Ephemeral PublicKey
    S->>C: Server Ephemeral PublicKey
    Note over C,S: Derive Shared Secret (Box)
    
    C->>S: Encrypted { "version": 2, "client_id": ... }
    S->>C: Encrypted { "status": "ok" }
    
    Note over C,S: Secure Port Established
```

**Sources:** [src/net/core.py:371-411](), [src/net/core.py:22]()

---

## Configuration (`pah.conf`)

The `Config` class manages the local state for permuter@home. It is serialized to `pah.conf` in TOML format [src/net/core.py:24-105]().

| Field | Description |
| :--- | :--- |
| `server_address` | The IP/Domain and port of the p@h controller [src/net/core.py:106](). |
| `server_public_key` | The `VerifyKey` used to authenticate the controller [src/net/core.py:107](). |
| `secret_key` | The user's private `SigningKey` used to authenticate to the controller [src/net/core.py:108](). |
| `initial_setup_nickname` | Temporary nickname used during the `vouch` process [src/net/core.py:109](). |

**Sources:** [src/net/core.py:104-160]()

---

## Data Serialization: `PermuterData`

The `PermuterData` dataclass is the primary container for sending a permutation task to a remote worker. It encapsulates everything needed to compile and score a function.

### Key Fields

*   **Source and Binary**: Contains the preprocessed C `source` and the `target_o_bin` (the reference object file) [src/net/core.py:58-59]().
*   **Compiler Settings**: Includes the `compile_script` and `objdump_command` [src/net/core.py:57-61]().
*   **Scoring Parameters**: `base_score`, `stack_differences`, and `ign_branch_targets` [src/net/core.py:48-60]().
*   **Randomization**: `randomization_weights` (pass weights) and the `algorithm` name [src/net/core.py:55-56]().

The class provides `permuter_data_to_json` and `permuter_data_from_json` for conversion during network transit, though the large binary fields (`source`, `target_o_bin`) are often handled as separate parts of a multi-part message [src/net/core.py:64-101]().

**Sources:** [src/net/core.py:46-101]()

---

## Security Model: Setup and Vouching

Access to the p@h network is governed by a "vouching" system. Users do not use passwords; instead, they use Ed25519 signing keys.

1.  **`setup`**: A new user generates a keypair and a "vouch string" containing their public key and signed nickname [src/net/cmd/setup.py:35-56]().
2.  **`vouch`**: An existing trusted user takes that string and sends a `vouch` method call to the controller [src/net/cmd/vouch.py:41-51]().
3.  **Token Exchange**: If the controller accepts, it returns a token encrypted with the new user's public key (via `SealedBox`), containing the server's address and verify key [src/net/cmd/vouch.py:68-73]().

**Sources:** [src/net/cmd/setup.py:35-87](), [src/net/cmd/vouch.py:30-74]()

---

# Page: Client (permuter@home user side)

# Client (permuter@home user side)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main.py](src/main.py)
- [src/net/client.py](src/net/client.py)

</details>



The client-side infrastructure of permuter@home (p@h) is responsible for bridging local `Permuter` instances with remote workers. It transforms local environment-specific configurations into portable payloads, manages asynchronous communication via task and feedback queues, and handles the serialization of source code and compilation artifacts.

## Portable Permuter Creation

Before a local `Permuter` can be executed on a remote worker, it must be converted into a `PermuterData` object. This process involves stripping machine-specific paths and ensuring that the compilation environment is reproducible on a different host.

### `make_portable_permuter`
This function extracts the necessary state from a `Permuter` instance to create a `PermuterData` dataclass.
- It reads the target object file (`target_o`) to be used for scoring on the remote side [src/net/client.py:84-85]().
- It reads the local `compile.sh` script and passes it through `_make_script_portable` [src/net/client.py:87-88]().
- It bundles metadata such as `base_score`, `fn_name`, `randomization_weights`, and the full preprocessed `source` [src/net/client.py:90-105]().

### `_make_script_portable`
The `import.py` process often generates `compile.sh` scripts containing absolute paths or `cd` commands specific to the user's filesystem. This function sanitizes the script:
- **Path Stripping**: It removes `cd` commands that point to absolute directory paths [src/net/client.py:62-65]().
- **Binary Localization**: It replaces absolute paths to executables with `$(which ...)` calls. This ensures that if a worker has the required cross-compiler in its `$PATH`, the script will correctly locate it even if the installation prefix differs from the client's [src/net/client.py:66-79]().

**Sources:**
- [src/net/client.py:55-81]() (`_make_script_portable`)
- [src/net/client.py:83-106]() (`make_portable_permuter`)

---

## Connection Management

The `Connection` class manages the lifecycle of a network session between the client and a p@h server (typically the controller or a direct worker).

### Handshake and Initialization
Upon starting, the connection performs the following sequence:
1. **Send Permuter**: The `PermuterData` is serialized to JSON and sent, followed by zlib-compressed versions of the C source and the target binary [src/net/client.py:130-133]().
2. **Receive Init**: The server responds with `init_done` or `init_failed`. The client verifies the `base_hash` to ensure the remote worker is using the same baseline for permutations [src/net/client.py:147-154]().

### The Message Loop
The `Connection.run` method executes a loop that multiplexes between sending tasks and receiving results:
- **Task Queue**: It pulls `Task` objects (representing seeds to be permuted) from `self._task_queue` and forwards them to the remote server [src/net/client.py:108-113]().
- **Feedback Queue**: When the server returns a `result`, the client decompressess the source (if provided), converts the JSON back into an `EvalResult` or `EvalError`, and places it into the `_feedback_queue` [src/net/client.py:165-183]().

**Sources:**
- [src/net/client.py:108-127]() (`Connection` class definition)
- [src/net/client.py:129-133]() (`_send_permuter`)
- [src/net/client.py:138-185]() (`_receive_one`)
- [src/net/client.py:187-210]() (`Connection.run`)

---

## Data Flow: Local to Remote Bridge

The client acts as a proxy. The `main.py` logic treats the remote connection as just another worker thread, communicating via standard Python `multiprocessing.Queue` objects.

### System Architecture Diagram
This diagram illustrates how the `Connection` class bridges the "Natural Language" concept of a "Remote Worker" to the specific code entities in the `net` module.

```mermaid
graph TD
    subgraph "Local Client (src/main.py)"
        P["Permuter Instance"]
        TQ["Task Queue (multiprocessing.Queue)"]
        FQ["Feedback Queue (multiprocessing.Queue)"]
    end

    subgraph "Network Bridge (src/net/client.py)"
        C["Connection Class"]
        MPP["make_portable_permuter()"]
        MSP["_make_script_portable()"]
    end

    subgraph "Remote Worker (src/net/evaluator.py)"
        RW["Evaluator Node"]
    end

    P --> MPP
    MPP --> MSP
    MSP --> C
    TQ --> C
    C -- "SocketPort (JSON + Compressed Binaries)" --> RW
    RW -- "EvalResult / EvalError" --> C
    C --> FQ
```
**Sources:**
- [src/main.py:1-49]()
- [src/net/client.py:1-127]()

---

## Task and Feedback Queues

The interaction between the main permuter loop and the network client is decoupled using two primary queues.

| Entity | Type | Role |
| :--- | :--- | :--- |
| `Task` | `Tuple[int, int]` | A pair of `(permuter_index, seed)`. The client sends these to workers to request a specific permutation [src/permuter.py:47](). |
| `Feedback` | `Tuple[FeedbackItem, int, Optional[str]]` | Contains the result of a task. The `FeedbackItem` can be `WorkDone` (a successful score), `Message` (status update), or `Finished` [src/permuter.py:42](). |

### Logic Flow in `start_client`
The `start_client` function (invoked when `--use-network` is passed to `main.py`) initializes the networking subsystem:
1. It creates a `SocketPort` connecting to the controller/server [src/net/core.py]().
2. It iterates through all active `Permuter` objects, creating a `Connection` for each [src/net/client.py:213-228]().
3. Each `Connection` is spawned in its own thread to prevent network latency from blocking the local permuter's main loop [src/net/client.py:231]().

**Sources:**
- [src/net/client.py:213-242]() (`start_client`)
- [src/permuter.py:39-49]() (Task/Feedback definitions)

---

## Result Processing

When a remote worker completes a task, the result travels back through the `Connection` and into the `EvalContext` of the main process.

### Code Entity Association Diagram
This diagram maps the high-level "Result Handling" to the specific functions and classes responsible for data transformation.

```mermaid
graph LR
    subgraph "Remote Data"
        JSON["JSON Result"]
        CS["Compressed Source"]
    end

    subgraph "net/client.py"
        RJ["_result_from_json()"]
        PJ["_profiler_from_json()"]
    end

    subgraph "main.py"
        PS["post_score()"]
        WC["write_candidate()"]
    end

    JSON --> RJ
    CS -- "zlib.decompress" --> RJ
    RJ --> PJ
    RJ -- "EvalResult" --> PS
    PS -- "If Best/Better" --> WC
```

### Handling Remote Errors
If a remote worker encounters a compilation error or a crash, it returns an `EvalError`. The client parses this in `_result_from_json` [src/net/client.py:40-41](). When `post_score` receives an `EvalError`, it logs the internal failure and, if configured, provides the seed required to reproduce the failure locally [src/main.py:149-167]().

**Sources:**
- [src/net/client.py:29-52]() (`_result_from_json`, `_profiler_from_json`)
- [src/main.py:146-215]() (`post_score`)
- [src/main.py:118-144]() (`write_candidate`)

---

# Page: Worker Server and Evaluator

# Worker Server and Evaluator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/net/cmd/run_server.py](src/net/cmd/run_server.py)
- [src/net/evaluator.py](src/net/evaluator.py)
- [src/net/server.py](src/net/server.py)

</details>



The Worker Server is the distributed computing node of the `permuter@home` system. It is responsible for receiving permutation tasks from a central controller, executing them within a secure sandbox, and returning improved results. The system utilizes a multi-process architecture to parallelize compilation tasks across multiple CPU cores while maintaining strict resource isolation.

## Server Architecture and Threading Model

The server is implemented via the `Server` and `ServerInner` classes. It uses a multi-threaded approach to handle network I/O and task orchestration simultaneously.

### Threading Structure
The `Server` initiates a `NetThread` which manages two dedicated threads for communication:
1.  **Read Loop**: Continuously polls the `SocketPort` for incoming `Activity` (e.g., `Work` or `AddPermuter` messages) and places them into a main queue [src/net/server.py:261-265]().
2.  **Write Loop**: Monitors a controller queue to send `Output` messages (e.g., `WorkDone` or `OutputInitSuccess`) back to the controller [src/net/server.py:264-265]().

The `ServerInner` class acts as the central coordinator, processing the `Activity` queue and managing the lifecycle of `Evaluator` processes [src/net/server.py:1261-1265]().

### Activity Data Flow
The following diagram illustrates how network messages are transformed into internal activities and processed.

**Server Message Processing Flow**
```mermaid
graph TD
    subgraph "NetThread (I/O)"
        "SocketPort.receive_json()" --> "read_loop()"
        "read_loop()" -- "Activity" --> "main_queue"
    end

    subgraph "ServerInner (Orchestration)"
        "main_queue" -- "get()" --> "ServerInner.run()"
        "ServerInner.run()" --> "process_activity()"
        "process_activity()" -- "Work" --> "evaluator_process"
    end

    subgraph "Evaluator (Execution)"
        "evaluator_process" -- "WorkDone" --> "OutputQueue"
    end

    "OutputQueue" -- "Output" --> "write_loop()"
    "write_loop()" --> "SocketPort.send_json()"
```
Sources: [src/net/server.py:243-266](), [src/net/server.py:1261-1275](), [src/net/server.py:1330-1350]()

## DockerPort Sandboxing

To protect the host machine from potentially malicious or unstable compile scripts, the server executes the `evaluator.py` logic inside a Docker container. This is managed by the `DockerPort` class.

### Resource Isolation
The server enforces limits on the sandbox to prevent resource exhaustion:
*   **CPU Limits**: Configurable via `--cores` (mapped to `num_cores` in `ServerOptions`) [src/net/cmd/run_server.py:49-56]().
*   **Memory Limits**: Configurable via `--memory` (mapped to `max_memory_gb`), preventing system lockups if a compiler consumes excessive RAM [src/net/cmd/run_server.py:57-66]().
*   **Network Isolation**: The container is typically started with networking disabled to prevent the sandboxed code from reaching out to the internet or local network [src/net/server.py:1100-1110]().

### Implementation
The `DockerPort` class (a subclass of `Port`) handles the creation and lifecycle of the container. It uses the `docker` Python SDK to pull the required image (usually a Debian-based image with necessary build tools) and mounts the permuter source code into the container [src/net/server.py:1085-1120]().

Sources: [src/net/server.py:1075-1130](), [src/net/cmd/run_server.py:85-91]()

## Evaluator and Multi-Process Orchestration

The `evaluator.py` script runs as a free-standing program within the sandbox [src/net/evaluator.py:1-2](). It manages a pool of worker processes to maximize CPU utilization.

### Multi-Process Coordination
The `evaluator.py` main process communicates with the server via `stdin`/`stdout` using a `FilePort` [src/net/evaluator.py:53-59](). Internally, it spawns multiple `multiprocess_worker` processes.

| Entity | Responsibility |
| :--- | :--- |
| `evaluator.py` (Main) | Receives `Work` from Server, manages `permuters` Dict, and distributes tasks to queues [src/net/evaluator.py:242-260](). |
| `multiprocess_worker` | Calls `permuter.try_eval_candidate(seed)`, compresses the resulting source code, and sends results back [src/net/evaluator.py:190-239](). |
| `worker_queue` | A `multiprocessing.Queue` used to send `Work` (seed and ID) to workers [src/net/evaluator.py:191](). |
| `local_queue` | Used to sync `AddPermuterLocal` and `RemovePermuter` events to ensure workers have the correct `Permuter` instances [src/net/evaluator.py:192](). |

### Evaluator Component Diagram
```mermaid
graph LR
    subgraph "Host (Server)"
        "ServerInner"
    end

    "ServerInner" -- "Pipe (FilePort)" --> "Evaluator_Main"

    subgraph "Docker Sandbox (evaluator.py)"
        "Evaluator_Main" -- "worker_queue" --> "Worker_1"
        "Evaluator_Main" -- "worker_queue" --> "Worker_N"
        "Worker_1" -- "task_queue" --> "Evaluator_Main"
        "Worker_N" -- "task_queue" --> "Evaluator_Main"
        
        subgraph "Worker Process"
            "Worker_1" --> "Permuter.try_eval_candidate()"
            "Permuter.try_eval_candidate()" --> "Compiler.run()"
            "Permuter.try_eval_candidate()" --> "Scorer.score()"
        end
    end

    "Evaluator_Main" -- "Result JSON" --> "ServerInner"
```
Sources: [src/net/evaluator.py:53-67](), [src/net/evaluator.py:190-241](), [src/net/evaluator.py:242-270]()

## Result Handling and Compression

Efficiency is critical in distributed permutation to minimize bandwidth usage between the worker and the controller.

### Source Compression
When a worker finds a result that needs to be returned (e.g., a new best score or an improvement), it compresses the source code immediately using `zlib` before sending it back to the evaluator's main process [src/net/evaluator.py:230-234](). This offloads the CPU-intensive compression task to the worker processes.

### Data Flow for Results
1.  **Worker**: Executes `try_eval_candidate`, generates `CandidateResult`, compresses `result.source` into `compressed_source`, and clears the raw source to save IPC memory [src/net/evaluator.py:223-234]().
2.  **Evaluator Main**: Receives `WorkDone` from the `task_queue` and uses `_send_result` to transmit the JSON metadata followed by the raw compressed bytes over the `FilePort` [src/net/evaluator.py:159-188]().
3.  **Server**: Receives the data, wraps it in an `OutputWork` object, and queues it for the `NetThread` to send back to the controller [src/net/server.py:330-345]().

Sources: [src/net/evaluator.py:159-189](), [src/net/evaluator.py:229-239](), [src/net/server.py:100-106]()

---

# Page: Controller Server (Rust)

# Controller Server (Rust)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/net/controller/.gitignore](src/net/controller/.gitignore)
- [src/net/controller/Cargo.lock](src/net/controller/Cargo.lock)
- [src/net/controller/Cargo.toml](src/net/controller/Cargo.toml)
- [src/net/controller/config_example.toml](src/net/controller/config_example.toml)
- [src/net/controller/src/client.rs](src/net/controller/src/client.rs)
- [src/net/controller/src/db.rs](src/net/controller/src/db.rs)
- [src/net/controller/src/flimsy_semaphore.rs](src/net/controller/src/flimsy_semaphore.rs)
- [src/net/controller/src/main.rs](src/net/controller/src/main.rs)
- [src/net/controller/src/port.rs](src/net/controller/src/port.rs)
- [src/net/controller/src/save.rs](src/net/controller/src/save.rs)
- [src/net/controller/src/server.rs](src/net/controller/src/server.rs)
- [src/net/controller/src/setup.rs](src/net/controller/src/setup.rs)
- [src/net/controller/src/vouch.rs](src/net/controller/src/vouch.rs)

</details>



The **Controller Server** is the central hub of the `permuter@home` distributed system. Written in Rust using the `tokio` asynchronous runtime, it acts as a high-performance router and coordinator between **Clients** (users submitting functions to be permuted) and **Servers** (worker nodes performing the computation). It manages identity through a vouch-based trust system, persists statistics and user data to a JSON-backed database, and handles work distribution based on priority and server availability.

## System Architecture

The controller operates as a stateful asynchronous server. It maintains a global `State` object [src/net/controller/src/main.rs:171-180]() that tracks all active connections, permuters (jobs), and database access.

### Data Flow and Routing
The following diagram illustrates how a permutation task moves from a client through the controller to a worker server.

**Task Routing and Work Distribution**
```mermaid
graph TD
    subgraph "Code Entity Space"
        C_READ["client::client_read"]
        C_WRITE["client::client_write"]
        S_READ["server::server_read"]
        S_WRITE["server::server_write"]
        M_STATE["MutableState"]
        P_STRUCT["Permuter"]
        W_QUEUE["work_queue (VecDeque)"]
        R_TX["result_tx (mpsc)"]
    end

    Client -- "ClientMessage::Work" --> C_READ
    C_READ -- "push_back" --> W_QUEUE
    W_QUEUE -- "contained in" --> P_STRUCT
    P_STRUCT -- "stored in" --> M_STATE

    S_WRITE -- "pop work" --> W_QUEUE
    S_WRITE -- "PermuterData" --> Worker

    Worker -- "ServerUpdate::Result" --> S_READ
    S_READ -- "send_result" --> R_TX
    R_TX -- "recv" --> C_WRITE
    C_WRITE -- "PermuterResultMessage" --> Client
```
**Sources:** [src/net/controller/src/main.rs:137-146](), [src/net/controller/src/client.rs:42-64](), [src/net/controller/src/server.rs:62-70]()

## Connection Handling and Identity

The controller listens for TCP connections in `run_server` [src/net/controller/src/main.rs:220-250](). Every connection undergoes a handshake and must be authenticated using Ed25519 signatures (via `sodiumoxide`).

### Vouch-Based Access Control
New users cannot participate until they are "vouched" for by an existing trusted user.
1.  **Identity:** Users are identified by their `UserId`, which is a `ByteString<32>` derived from their public key [src/net/controller/src/db.rs:47-57]().
2.  **Vouching:** The `handle_vouch` function [src/net/controller/src/vouch.rs:49-80]() allows an authenticated user to sign a new user's name and public key.
3.  **Persistence:** Vouched users are added to the `DB` struct [src/net/controller/src/db.rs:93-97]() and saved to the JSON database.

### Request Routing
Upon connection, the controller reads a `Request` enum [src/net/controller/src/main.rs:191-198]() to determine the connection type:
*   `Ping`: Basic health check.
*   `Vouch`: Triggers `handle_vouch` [src/net/controller/src/vouch.rs:49]().
*   `ConnectServer`: Registers a worker node via `handle_connect_server` [src/net/controller/src/server.rs:205]().
*   `ConnectClient`: Registers a user job via `handle_connect_client` [src/net/controller/src/client.rs:124]().

**Sources:** [src/net/controller/src/main.rs:191-198](), [src/net/controller/src/vouch.rs:49-80](), [src/net/controller/src/db.rs:47-57]()

## Work Scheduling and Priorities

The controller does not use a simple First-In-First-Out (FIFO) queue. Instead, it uses an "energy" based system to balance work across clients with different priorities.

| Component | Description |
| :--- | :--- |
| **Priority** | A `f64` value (0.001 to 10.0) set by the client [src/net/controller/src/client.rs:21-22](). |
| **Energy** | Servers track `energy` per job [src/net/controller/src/server.rs:49](). When a result is received, energy increases by `perm.energy_add * time_us` [src/net/controller/src/server.rs:107](). |
| **Selection** | `server_write` selects the job with the *lowest* energy that meets the server's `min_priority` threshold [src/net/controller/src/server.rs:247-260](). |
| **Backpressure** | `FlimsySemaphore` [src/net/controller/src/flimsy_semaphore.rs:7-10]() limits the number of outstanding work items per client to prevent memory exhaustion [src/net/controller/src/client.rs:20](). |

**Sources:** [src/net/controller/src/server.rs:107-110](), [src/net/controller/src/server.rs:247-260](), [src/net/controller/src/client.rs:162-167]()

## Persistence and Database

The controller maintains a JSON database (`db.json`) containing user records and statistics.

### SaveableDB
The `SaveableDB` [src/net/controller/src/save.rs:28]() wrapper provides thread-safe access to the underlying `DB` struct using an `Arc<RwLock<InnerSaveableDB>>`.
*   **Atomic Writes:** To prevent corruption, the server writes to a temporary file using `NamedTempFile` and then performs an atomic rename (`persist`) [src/net/controller/src/save.rs:85-92]().
*   **Delayed Saving:** Most writes are "Delayed" [src/net/controller/src/save.rs:17](), aggregating changes over a `SAVE_INTERVAL` (30 seconds) to reduce disk I/O [src/net/controller/src/save.rs:14]().

### Statistics Thread
A dedicated stats thread receives `stats::Record` messages via an `mpsc` channel [src/net/controller/src/main.rs:232](). It updates:
*   `iterations`: Total permutations attempted [src/net/controller/src/db.rs:67]().
*   `improvements`/`matches`: Success metrics for specific functions or users [src/net/controller/src/db.rs:68-69]().

**Sources:** [src/net/controller/src/save.rs:81-93](), [src/net/controller/src/save.rs:14-20](), [src/net/controller/src/db.rs:93-97]()

## Deployment

The controller is designed to run as a long-lived daemon.

### Setup
The `setup` subcommand [src/net/controller/src/setup.rs:12]() initializes the environment:
1.  Generates server and root client Ed25519 keypairs [src/net/controller/src/setup.rs:22-26]().
2.  Creates an initial `db.json` with a "root" user [src/net/controller/src/setup.rs:28-40]().
3.  Outputs the `priv_seed` for the server's `config.toml` [src/net/controller/src/setup.rs:44-56]().

### Execution
The server is started via:
```bash
pahserver run --listen-on 0.0.0.0:1234 --config config.toml --db db.json
```
This initializes the `TcpListener` and spawns the main connection loop [src/net/controller/src/main.rs:259-265]().

**Entity Relationship: Database and Persistence**
```mermaid
classDiagram
    class DB {
        +HashMap users
        +HashMap func_stats
        +Stats total_stats
    }
    class SaveableDB {
        +read(callback)
        +write(immediate, callback)
    }
    class InnerSaveableDB {
        +DB db
        +bool stale
        +mpsc::UnboundedSender save_chan
    }
    class Stats {
        +u64 iterations
        +u64 improvements
        +u64 matches
    }

    SaveableDB --> InnerSaveableDB : wraps
    InnerSaveableDB --> DB : contains
    DB --> Stats : uses
    DB --> User : tracks
```
**Sources:** [src/net/controller/src/db.rs:65-97](), [src/net/controller/src/save.rs:21-28]()

---

# Page: pah.py CLI and Systray

# pah.py CLI and Systray

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pah.py](pah.py)
- [src/net/cmd/__init__.py](src/net/cmd/__init__.py)
- [src/net/cmd/base.py](src/net/cmd/base.py)
- [src/net/cmd/main.py](src/net/cmd/main.py)
- [src/net/cmd/ping.py](src/net/cmd/ping.py)
- [src/net/cmd/run_server.py](src/net/cmd/run_server.py)
- [src/net/cmd/setup.py](src/net/cmd/setup.py)
- [src/net/cmd/systray/tray.go](src/net/cmd/systray/tray.go)
- [src/net/cmd/util.py](src/net/cmd/util.py)
- [src/net/cmd/vouch.py](src/net/cmd/vouch.py)
- [src/net/controller/README.md](src/net/controller/README.md)

</details>



The `pah.py` script serves as the primary command-line interface for managing the **permuter@home (p@h)** distributed system. It handles administrative tasks such as initial cryptographic setup, granting access to new users (vouching), and launching the worker server. Additionally, it integrates with a Go-based helper binary to provide a desktop system tray interface for monitoring and controlling worker activity.

## Command-Line Interface (pah.py)

The CLI is structured using a command pattern, where `src/net/cmd/main.py` dispatches to specific `Command` implementations based on the user's input [src/net/cmd/main.py:29-51]().

### Core Commands

| Command | Class | Description |
| :--- | :--- | :--- |
| `setup` | `SetupCommand` | Generates Ed25519 keys and performs the initial handshake with a controller [src/net/cmd/setup.py:17-20](). |
| `vouch` | `VouchCommand` | Allows an existing user to authorize a new user's public key on the controller [src/net/cmd/vouch.py:14-16](). |
| `run-server` | `RunServerCommand` | Starts a worker node that accepts jobs from the network [src/net/cmd/run_server.py:41-45](). |
| `ping` | `PingCommand` | Connectivity test that returns RTT and global network stats (cores, clients, servers) [src/net/cmd/ping.py:9-12](). |

### Setup and Vouching Flow
The security model relies on a chain of trust established via the `setup` and `vouch` commands. 
1. **Setup**: The user runs `pah.py setup`, which generates a `SigningKey` and displays a "magic" string containing their public key and nickname [src/net/cmd/setup.py:39-58]().
2. **Vouching**: An authorized user takes this string and runs `pah.py vouch <magic>`. This sends a `vouch` request to the controller [src/net/cmd/vouch.py:44-51]().
3. **Completion**: If the controller accepts, the voucher receives a token to give back to the new user. The new user pastes this token into their `setup` prompt, which decrypts the server's address and verification key [src/net/cmd/setup.py:63-68]().

### Sources:
- [src/net/cmd/main.py:29-51]()
- [src/net/cmd/setup.py:17-68]()
- [src/net/cmd/vouch.py:14-51]()
- [src/net/cmd/ping.py:9-32]()

---

## Worker Server (run-server)

The `run-server` command initializes the `Server` class to begin processing remote permutation tasks. It requires resource limit definitions to prevent the sandboxed jobs from exhausting host resources.

### Implementation Details
- **Resource Allocation**: Users must specify `--cores` and `--memory` (in GB) [src/net/cmd/run_server.py:49-66]().
- **Priority Filtering**: The `--min-priority` flag allows workers to ignore low-priority jobs [src/net/cmd/run_server.py:74-81]().
- **Process Orchestration**: The command instantiates a `ServerOptions` object and passes it to `server_main`, which manages the `Server` lifecycle and connection logic [src/net/cmd/run_server.py:85-91]().

### Natural Language to Code Entity Mapping: Server Execution
The following diagram maps the logical server operations to the Python entities in `src/net/cmd/run_server.py`.

```mermaid
graph TD
    subgraph "CLI Entry"
        A["pah.py run-server"] --> B["RunServerCommand.run()"]
    end

    subgraph "Configuration Entities"
        B --> C["ServerOptions"]
        C --> D["num_cores"]
        C --> E["max_memory_gb"]
        C --> F["min_priority"]
    end

    subgraph "Execution"
        B --> G["server_main()"]
        G --> H["Server class"]
        H --> I["IoActivity Queue"]
    end

    style B fill:none
    style C fill:none
    style H fill:none
```
**Sources:** [src/net/cmd/run_server.py:41-91]()

---

## Systray Integration

When the `--systray` flag is used, `pah.py` spawns a Go-based helper binary (`tray.go`) as a subprocess to render a cross-platform system tray icon and menu [src/net/cmd/run_server.py:218-228]().

### Data Flow and Communication
Communication between Python (`RealSystrayState`) and Go (`tray.go`) occurs over standard I/O using JSON-encoded messages.

1. **Python to Go**: Python sends `Menu` or `Item` updates (including Base64 encoded `.ico` files) to Go's `stdin` [src/net/cmd/run_server.py:230-236]().
2. **Go to Python**: When a user clicks a menu item, Go sends a `ClickEvent` containing an `InternalID` to Python's `stdout` [src/net/cmd/systray/tray.go:278-281]().
3. **Internal IDs**: The `RealSystrayState` class maintains a mapping between `PermuterHandle` objects and `ClientSlot` menu IDs to route clicks (like "Stop") back to the correct permuter task [src/net/cmd/run_server.py:147-150]().

### Systray Helper Architecture (Go)
The Go helper uses the `github.com/getlantern/systray` library. It maintains a sequence of menu items and uses `reflect.Select` to wait for click events on any of the created channels [src/net/cmd/systray/tray.go:249-270]().

```mermaid
graph LR
    subgraph "Python (RealSystrayState)"
        P_IO["_proc_stdin.write()"]
        P_OUT["_proc_stdout.readline()"]
    end

    subgraph "Go (tray.go)"
        G_IN["readJSON()"]
        G_CORE["onReady() Loop"]
        G_CLICK["reflect.Select(cases)"]
    end

    P_IO -- "JSON Menu/Item" --> G_IN
    G_IN --> G_CORE
    G_CORE -- "systray.AddMenuItem" --> UI["Desktop Tray"]
    UI -- "ClickedCh" --> G_CLICK
    G_CLICK -- "JSON ClickEvent" --> P_OUT
```

### Sources:
- [src/net/cmd/run_server.py:143-236]()
- [src/net/cmd/systray/tray.go:17-56]()
- [src/net/cmd/systray/tray.go:249-286]()

---

## Reconnector and Reliability

The worker server uses a `Reconnector` logic (implied by `SystrayStatus` and `IoReconnect`) to handle network instability [src/net/cmd/run_server.py:136-140]().

### Connection States
The `RealSystrayState` tracks the server's health to update the tray icon:
- **`CONNECTING`**: Initial attempt to reach the controller.
- **`CONNECTED`**: Active session; icon changes to `working` (okthink.ico) [src/net/cmd/run_server.py:169-173]().
- **`RECONNECTING`**: Triggered after an `IoReconnect` event; usually involves an exponential backoff managed by the core network layer.
- **`FAILED`**: Terminal error; icon changes to `fail` (notok.ico) [src/net/cmd/run_server.py:171]().

### Sources:
- [src/net/cmd/run_server.py:21-36]()
- [src/net/cmd/run_server.py:136-140]()
- [src/net/cmd/run_server.py:159-173]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mypy.ini](mypy.ini)
- [run-tests.sh](run-tests.sh)
- [src/compiler.py](src/compiler.py)
- [strip_other_fns.py](strip_other_fns.py)
- [test/test_deduplicate_typedefs.py](test/test_deduplicate_typedefs.py)
- [test/test_perm.py](test/test_perm.py)

</details>



This section provides an overview of the quality assurance and development infrastructure for the `decomp-permuter`. The project utilizes a combination of unit testing, static type analysis, and automated formatting to maintain the integrity of the permutation engine and its AST manipulation logic.

## Testing Overview

The test suite is primarily focused on validating the correctness of the permutation expansion and the robustness of AST transformations. It ensures that the various `PERM` macros expand to the expected C code and that the `Randomizer` can produce valid variations that result in a zero score when matched against a target.

### Core Test Components

| Component | Description | Primary Files |
| :--- | :--- | :--- |
| **Permutation Tests** | Validates macro expansions (e.g., `PERM_GENERAL`, `PERM_LINESWAP`) by compiling generated source and checking scores. | `test/test_perm.py` |
| **AST Deduplication** | Ensures that `deduplicate_typedefs` correctly handles anonymous structs and multi-name declarations. | `test/test_deduplicate_typedefs.py` |
| **Test Runner** | A shell script to discover and execute all tests using `unittest`. | `run-tests.sh` |
| **Mock Compiler** | A script used during testing to simulate the compilation environment. | `test/compile.sh` |

### Testing Workflow
The `TestPermMacros` class in `test/test_perm.py` [test/test_perm.py:14-24]() uses a helper method `go()` to automate the verification of permutation logic. It writes a base C file, compiles a target object, and runs the main permuter loop [test/test_perm.py:25-46]() to verify if the engine can find a matching candidate (score 0).

```mermaid
graph TD
    subgraph "Test Execution (test_perm.py)"
        A["test_perm.py"] --> B["Compiler.compile(target)"]
        B --> C["Temporary Directory Setup"]
        C --> D["main.run(Options)"]
        D --> E["Score Verification"]
    end

    subgraph "Code Entities"
        B -- "uses" --> F["src/compiler.py:Compiler"]
        D -- "invokes" --> G["src/main.py:run"]
    end
```
Sources: [test/test_perm.py:1-115](), [run-tests.sh:1-4](), [src/compiler.py:9-17]()

For more details on specific test cases and running the suite, see **[Test Suite](#6.1)**.

## Development Tooling

The project employs several tools to ensure code quality and assist in debugging the permutation process.

### Static Analysis and Type Checking
The codebase is fully annotated with Python type hints. Static verification is performed via `mypy`, configured in `mypy.ini` [mypy.ini:1-15](). It checks key entry points including `import.py`, `pah.py`, and `permuter.py`.
* **Stubs**: Custom type definitions for external libraries (like `nacl` or `docker`) are maintained in the `stubs/` directory [mypy.ini:13-24]().

### Source Manipulation Utilities
* **strip_other_fns.py**: A utility to isolate a specific function within a C file by converting all other function definitions into prototypes [strip_other_fns.py:24-46](). This is crucial for reducing the scope of the AST that the permuter must process.
* **sort_cands.sh**: A helper script for managing and inspecting generated candidates.

### Debugging Features
The `Compiler` class supports a `debug_mode` [src/compiler.py:11-15](). When enabled, it saves a full copy of the candidate source to `debug_source.c` [src/compiler.py:27-34]() and the compiled object to `debug_compiled_object.o` [src/compiler.py:60-65](), allowing developers to inspect the exact output being passed to the scorer.

### System Mapping: Tooling to Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        T1["Type Safety"]
        T2["Source Cleaning"]
        T3["Build Hooks"]
    end

    subgraph "Code Entity Space"
        T1 -- "configured by" --> E1["mypy.ini"]
        T2 -- "implemented in" --> E2["strip_other_fns.py:_find_bracket_end"]
        T3 -- "defined in" --> E3[".pre-commit-config.yaml"]
    end
```
Sources: [mypy.ini:1-15](), [strip_other_fns.py:7-21](), [src/compiler.py:27-65]()

For details on configuring these tools, see **[Development Tooling](#6.2)**.

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run-tests.sh](run-tests.sh)
- [src/compiler.py](src/compiler.py)
- [strip_other_fns.py](strip_other_fns.py)
- [test/__init__.py](test/__init__.py)
- [test/compile.sh](test/compile.sh)
- [test/test_deduplicate_typedefs.py](test/test_deduplicate_typedefs.py)
- [test/test_perm.py](test/test_perm.py)

</details>



The `decomp-permuter` test suite ensures the correctness of C source transformations, macro expansions, and AST-level deduplication. It utilizes standard Python `unittest` discovery and a mock compilation environment to verify that permuted candidates remain semantically valid and reach a zero-score (perfect match) when compared against expected targets.

## Test Execution

Tests are executed using the `run-tests.sh` script, which invokes the Python `unittest` discovery module on the `test/` directory [run-tests.sh:1-2]().

### Integration Environment
The test suite relies on a specialized shell script, `test/compile.sh`, to simulate the compilation environment [test/compile.sh:1-3](). This script uses `mips-linux-gnu-gcc` with specific flags (e.g., `-O2`, `-mno-abicalls`) to produce object files that the `Scorer` can analyze [test/compile.sh:2-2]().

## Macro Expansion Tests (`test_perm.py`)

The `test/test_perm.py` file contains the `TestPermMacros` class, which validates the expansion logic of the `PERM` macro system [test/test_perm.py:14-14]().

### The `go` Helper
The core of the macro tests is the `go` method, which orchestrates a mini-permutation run [test/test_perm.py:15-46]().

1.  **Setup**: It wraps the provided C snippets in an `intro` and `outro` [test/test_perm.py:25-26]().
2.  **Target Generation**: It compiles the `target` string into a reference object file (`target.o`) using the `Compiler` class [test/test_perm.py:27-37]().
3.  **Permuter Execution**: It creates a temporary directory containing `base.c`, the reference `target.o`, and the `compile.sh` script [test/test_perm.py:31-40]().
4.  **Verification**: It calls `main.run()` with `stop_on_zero=True` [test/test_perm.py:45-46](). A successful test returns a score of `0`, indicating the permuter found the target expansion.

### Test Coverage
| Test Case | Macro/Feature Tested | Description |
| :--- | :--- | :--- |
| `test_general` | `PERM_GENERAL` | Verifies basic choice selection [test/test_perm.py:48-56](). |
| `test_general_nested` | Nested Macros | Verifies macros inside other macros [test/test_perm.py:89-97](). |
| `test_pretend` | `PERM_PRETEND` | Tests masking code for the parser while keeping it for the compiler [test/test_perm.py:126-149](). |
| `test_once` | `PERM_ONCE` | Verifies that code blocks are emitted exactly once across multiple sites [test/test_perm.py:150-186](). |
| `test_randomizer` | `PERM_RANDOMIZE` | Validates the AST-level randomizer's ability to reorder statements [test/test_perm.py:217-225](). |

## AST Deduplication Tests (`test_deduplicate_typedefs.py`)

This suite validates `src.ast_util.deduplicate_typedefs`, which is critical for preventing "redefinition" errors when the permuter handles complex C headers with multi-name declarations [test/test_deduplicate_typedefs.py:17-20]().

### Data Flow: AST Transformation
The `parse_and_dedup` helper demonstrates the transformation pipeline [test/test_deduplicate_typedefs.py:9-14]():

1.  **Parse**: `perm_pycparser.CParser` converts source to an AST [test/test_deduplicate_typedefs.py:12-12]().
2.  **Transform**: `deduplicate_typedefs(ast)` modifies the AST in-place to ensure anonymous types shared across multiple declarations are assigned a stable internal tag (e.g., `_PermuterAnon1`) [test/test_deduplicate_typedefs.py:13-13]().
3.  **Generate**: `c_generator.CGenerator` converts the AST back to C source for verification [test/test_deduplicate_typedefs.py:14-14]().

### Logic Verification
The tests ensure that in a declaration like `typedef struct { int x; } Foo, Bar;`, the struct body is only printed once, and subsequent references use the generated tag [test/test_deduplicate_typedefs.py:25-34]().

Sources: `test/test_perm.py`, `test/test_deduplicate_typedefs.py`, `src/ast_util.py`.

## Source Utility: `strip_other_fns.py`

This utility is used to isolate a single function within a C file by converting all other function definitions into prototypes [strip_other_fns.py:24-46]().

### Implementation Details
*   **Bracket Matching**: The `_find_bracket_end` function performs manual character scanning to find the closing `}` of a function body, accounting for nested braces [strip_other_fns.py:7-21]().
*   **Regex Identification**: It uses `re.compile(r"^.*\s+\**(\w+)\(.*\)\s*?{", re.M)` to identify function signatures [strip_other_fns.py:28-29]().
*   **Permuter Preservation**: It specifically avoids stripping functions that start with `PERM`, as these are often part of the macro infrastructure [strip_other_fns.py:37-38]().

### Logic Diagram: Function Stripping
This diagram illustrates how `strip_other_fns` processes a source file to prepare it for the permuter.

"Natural Language Space" to "Code Entity Space" Mapping:
*   "Target Function" -> `keep_fn_name` [strip_other_fns.py:24]()
*   "Function Scanner" -> `fn_regex` [strip_other_fns.py:28]()
*   "Brace Tracker" -> `_find_bracket_end` [strip_other_fns.py:7]()

```mermaid
graph TD
    subgraph "strip_other_fns.py"
        A["Input Source"] --> B["re.search(fn_regex)"]
        B -- "Match Found" --> C{"Is fn_name == keep_fn_name?"}
        C -- "Yes" --> D["Keep Body"]
        C -- "No" --> E{"Starts with PERM?"}
        E -- "Yes" --> D
        E -- "No" --> F["Replace Body with ';'"]
        F --> G["_find_bracket_end()"]
        D --> G
        G --> H["Append to Result"]
        H --> B
        B -- "No more matches" --> I["Output Stripped Source"]
    end
```
Sources: `strip_other_fns.py`.

## Compilation Pipeline Diagram

The following diagram bridges the test execution logic to the underlying compiler components.

"Natural Language Space" to "Code Entity Space" Mapping:
*   "Macro Test Case" -> `TestPermMacros.go` [test/test_perm.py:15]()
*   "Compiler Wrapper" -> `src.compiler.Compiler` [src/compiler.py:9]()
*   "Compilation Script" -> `test/compile.sh` [test/compile.sh:1]()

```mermaid
graph LR
    subgraph "test/test_perm.py"
        T["TestPermMacros"] --> G["go()"]
        G --> B["base.c"]
        G --> TO["target.o"]
    end

    subgraph "src/compiler.py"
        C["Compiler.compile()"]
        CC["subprocess.check_call"]
    end

    subgraph "Shell/FS"
        S["test/compile.sh"]
        O["mips-linux-gnu-gcc"]
    end

    G --> C
    C --> CC
    CC --> S
    S --> O
    O --> TO
```
Sources: `test/test_perm.py`, `src/compiler.py`, `test/compile.sh`.

---

# Page: Development Tooling

# Development Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [mypy.ini](mypy.ini)
- [pah.py](pah.py)
- [pyproject.toml](pyproject.toml)
- [sort_cands.sh](sort_cands.sh)
- [src/net/cmd/__init__.py](src/net/cmd/__init__.py)
- [src/net/cmd/base.py](src/net/cmd/base.py)
- [src/net/cmd/util.py](src/net/cmd/util.py)
- [src/profiler.py](src/profiler.py)

</details>



This page documents the internal infrastructure used to maintain code quality, enforce type safety, and profile the execution of the decomp-permuter. It covers static analysis configurations, automated formatting hooks, and the instrumentation used to measure performance during the permutation lifecycle.

## Static Analysis and Type Checking

The project utilizes `mypy` for strict static type checking. Given that the codebase involves complex AST manipulations and distributed networking, type safety is critical for preventing runtime errors during long-running permutation tasks.

### Mypy Configuration
The project enforces high strictness levels, including the disallowance of untyped function definitions and implicit `Optional` types [mypy.ini:2-9](). The configuration targets Python 3.9 [mypy.ini:14]().

Key files tracked by mypy include:
* `import.py`
* `pah.py`
* `permuter.py`
* `src/net/evaluator.py` [mypy.ini:15]()

### Type Stubs
Because the project uses a vendored and modified version of `pycparser` (`perm_pycparser`), type information is provided via a local `stubs/` directory [mypy.ini:13](). This path is also configured for `pyright` in the project's metadata [pyproject.toml:2]().

### External Library Overrides
Several dependencies lack robust type information or are handled dynamically. These are explicitly ignored to prevent false positives:
* `nacl` (Networking encryption) [mypy.ini:17-18]()
* `pystray` (System tray integration) [mypy.ini:20-21]()
* `docker` (Worker sandboxing) [mypy.ini:23-24]()
* `PIL` (Image processing for notifications) [mypy.ini:26-27]()

## Code Formatting and Pre-commit

To maintain a consistent style across contributors, the project uses `black`.

* **Pre-commit Hooks**: A `.pre-commit-config.yaml` is provided to run `black` automatically before commits [/.pre-commit-config.yaml:1-6]().
* **Exclusions**: The vendored `perm_pycparser` directory is explicitly excluded from formatting to preserve the upstream structure and minimize diff noise [pyproject.toml:5]().

## Performance Instrumentation

The `src/profiler.py` module provides lightweight classes to measure the time spent in various stages of the permutation pipeline.

### Profiler and Timer
The `Profiler` class tracks cumulative time spent in specific logical blocks defined by `StatType` [src/profiler.py:5-10](). The `Timer` class provides a simple interface for calculating elapsed intervals using `time.monotonic()` [src/profiler.py:27-35]().

| Entity | Role | Key Methods |
| :--- | :--- | :--- |
| `StatType` | Enum defining measurable stages: `perm`, `stringify`, `compile`, `score`. | N/A |
| `Profiler` | Aggregates timing data into a percentage-based summary string. | `add_stat`, `get_str_stats` |
| `Timer` | High-resolution clock for delta calculation. | `tick` |

**Profiler Data Flow**
The following diagram shows how timing data flows from the execution loop into the Profiler.

```mermaid
graph TD
    subgraph "Execution Loop"
        A["Timer.tick()"] -- "delta_t" --> B["Profiler.add_stat(StatType, delta_t)"]
    end

    subgraph "Profiler Logic"
        B --> C["self.time_stats[StatType]"]
        C --> D["Profiler.get_str_stats()"]
    end

    D --> E["Console Output (e.g., '10% perm, 80% compile')"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
```
Sources: [src/profiler.py:5-35]()

## Utilities

### Candidate Sorting (`sort_cands.sh`)
This shell utility is used to inspect the results stored in a function's output directory. It traverses the directory structure to find `score.txt` files and sorts them numerically by the score value [sort_cands.sh:13]().

**Usage:**
```bash
./sort_cands.sh nonmatchings/my_func
```
Sources: [sort_cands.sh:1-14]()

### Command Infrastructure
The `permuter@home` CLI (`pah.py`) is built on a modular command system defined in `src/net/cmd/`. 

* **`Command` Base Class**: An abstract base class using the `abc` module that requires implementations of `add_arguments` and `run` [src/net/cmd/base.py:5-15]().
* **User Interaction**: `src/net/cmd/util.py` provides an `ask` helper for standardized Y/n prompts during CLI setup [src/net/cmd/util.py:4-15]().

**Command Implementation Mapping**
This diagram maps the CLI entry point to the internal command structure.

```mermaid
graph LR
    subgraph "CLI Entry"
        PAH["pah.py"] -- "calls" --> MAIN["src.net.cmd.main.main()"]
    end

    subgraph "Command Framework"
        MAIN -- "dispatches to" --> CMD_IMPL["Concrete Command (e.g., 'run-server')"]
        CMD_IMPL -- "inherits from" --> BASE["src.net.cmd.base.Command"]
    end

    subgraph "Shared Utilities"
        CMD_IMPL -- "uses" --> ASK["src.net.cmd.util.ask()"]
    end

    style PAH fill:none
    style MAIN fill:none
    style CMD_IMPL fill:none
    style BASE fill:none
    style ASK fill:none
```
Sources: [pah.py:1-4](), [src/net/cmd/base.py:5-15](), [src/net/cmd/util.py:4-15]()

---

# Page: Glossary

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