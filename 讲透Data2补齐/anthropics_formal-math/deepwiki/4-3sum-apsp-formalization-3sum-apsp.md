<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · page 4 3SUM / APSP Formalization (3sum-apsp) · fetched 2026-11-22 -->

# 3SUM / APSP Formalization (3sum-apsp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/EndStatement.lean](3sum-apsp/EndStatement.lean)
- [3sum-apsp/README.md](3sum-apsp/README.md)
- [3sum-apsp/ThreeSumApsp.lean](3sum-apsp/ThreeSumApsp.lean)

</details>



This page provides an overview of the `3sum-apsp` project, which formalizes the claims from the paper "Truly Subquadratic 3SUM and Truly Subcubic APSP via Triangles in Sparse Lopsided Graphs" by Josh Alman and Virginia Vassilevska Williams. The project focuses on machine-checked proofs of five headline word-RAM claims, along with numerous other mathematical statements from the paper. It comprises two main challenge files and a comprehensive Lean library (`ThreeSumApsp/`) containing 426 files.

The core of the formalization is the definition of a word RAM model and the precise statements of computational problems and their time complexities. The project aims to bridge the gap between theoretical computer science claims and their rigorous verification within a proof assistant.

## The Five Headline Claims

The five headline claims of the Alman–Vassilevska Williams paper are formalized in a single, self-contained file, `EndStatement.lean` [3sum-apsp/EndStatement.lean](). This file defines the word RAM model, the notion of a problem being "solved in time T", and then states the five claims as Lean propositions. These claims are about the time complexity of solving specific problems on the defined word RAM.

The problems covered are:
*   **Exact Triangle**: Deciding if a graph contains a zero-weight triangle [3sum-apsp/EndStatement.lean:76-79]().
*   **3SUM**: Deciding if three numbers in a given set sum to zero [3sum-apsp/EndStatement.lean:89-92]().
*   **Min-Plus Product**: Computing the min-plus product of two matrices [3sum-apsp/EndStatement.lean:99-104]().
*   **APSP (All-Pairs Shortest Path)**: Finding shortest paths in a directed graph with no negative cycles [3sum-apsp/EndStatement.lean:116-123]().
*   **Zero-Weight k-Clique**: Deciding if a k-clique with total edge weight zero exists [3sum-apsp/EndStatement.lean:129-134]().

Each claim asserts that a specific problem can be solved within a certain time bound, expressed using `BigO` notation for rational exponents [3sum-apsp/EndStatement.lean:50-51](). For example, `Theorem_22_3SUM` states that `ThreeSum.SolvedInTime 1.9992` [3sum-apsp/EndStatement.lean:95-96]().

For details on the word RAM model, problem definitions, and the precise statements of these claims, see [Word RAM Model and Problem Statements](#4.1).

Sources: [3sum-apsp/EndStatement.lean:1-139](), [3sum-apsp/README.md:1-58]()

### Headline Claims and Their Formalization

The following table summarizes the five headline claims, their corresponding paper items, the problems they address, their claimed time bounds, and the Lean propositions that formalize them.

| Claim in `EndStatement.lean` | The paper | Problem | Bound |
|---|---|---|---|
| `Theorem_19` | Theorem 19 | Exact Triangle | O(n^{3−0.0017}) |
| `Theorem_22_3SUM` | Theorem 22 | 3SUM | O(n^{1.9992}) |
| `Theorem_22_MinPlus` | Theorem 22 | (min,+)-product | O(n^{2.99942}) |
| `Theorem_22_APSP` | Theorem 22 | APSP | O(n^{2.99942}) |
| `Corollary_39_ZeroWeight` | Corollary 39 | Zero-Weight k-Clique, every k ≥ 3 | O(n^{k−0.0017⌊k/3⌋}) |

Sources: [3sum-apsp/README.md:31-36]()

## Challenge Files

The `3sum-apsp` project includes two primary challenge files:
*   `EndStatement.lean`: As described above, this file contains the definitions of the word RAM, problem statements, and the five headline claims. It imports nothing and contains no proofs, serving as the trusted statement of the core results.
*   `PaperStatements.lean`: This file imports `EndStatement.lean` and Mathlib, and states further results of the paper item by item, along with their necessary definitions. It is designed for readers who wish to verify specific propositions from the paper beyond the five headline claims.

These files are part of the `Challenge/` directory, which is designed to be the minimal set of statements that must be trusted by a user. The proofs for these statements reside in the `ThreeSumApsp/` library.

For a detailed discussion of these challenge files and the word RAM model, see [Word RAM Model and Problem Statements](#4.1).

Sources: [3sum-apsp/README.md:5-7]()

## The `ThreeSumApsp` Library

The `ThreeSumApsp` library, located in the `ThreeSumApsp/` directory, is the core of the formalization, containing 426 files. It provides the proofs for all statements declared in `EndStatement.lean` and `PaperStatements.lean`. The library is structured to reflect the paper's organization and the various components required for the formalization.

The main `ThreeSumApsp.lean` file [3sum-apsp/ThreeSumApsp.lean]() imports key modules, including `Statements`, `Sec1` through `Sec5`, `ConditionalTimes`, `RunningTimes`, and `ModelChecks`. This modular structure allows for a clear separation of concerns and facilitates navigation through the extensive codebase.

### Library Structure Overview

The `ThreeSumApsp` library is organized into several key areas:

*   **Lang Structured Language and Compiler**: This section defines a structured programming language (`Lang`) and its compiler, which translates `Lang` programs into the `Instr` sequence of the word RAM. This includes syntax, assignments, calls, frames, regions, row-major addressing, and the entire compilation pipeline. For details, see [The Lang Structured Language and Its Compiler](#4.2).
*   **Programs**: This directory contains the concrete algorithms formalized for the various problems, often organized by paper section. A significant part is dedicated to the Section 2 Theorem 5 program family, including instance encoding, pruning strategies, and cell dependencies. For details, see [Programs: Concrete Algorithms per Paper Section](#4.3).
*   **Mathematics of Sections 1–5, Specs and Utilities**: This covers the combinatorial and mathematical content from Sections 1 through 5 of the paper, along with specifications (`Spec/`), statements (`Statements/`), and various utilities (`Util/`). It also includes model checks like `Counting` and `ThreeSumLowerBound`. For details, see [Mathematics of Sections 1–5, Specs and Utilities](#4.4).
*   **Running Times and Conditional Time Claims**: This part of the library deals with the formalization of running times and the implications between different time complexity claims. It includes definitions, small facts, and theorems related to conditional time bounds. For details, see [Running Times and Conditional Time Claims](#4.5).
*   **Documentation and Scripts**: The `docs/` folder and `scripts/` helpers provide additional documentation, mappings from paper items to Lean names, and tools for verifying the build process. For details, see [3sum-apsp Documentation and Scripts](#4.6).

### `ThreeSumApsp` Library Module Dependencies

```mermaid
graph TD
    A["ThreeSumApsp.lean"] --> B["ThreeSumApsp.Statements"]
    A --> C["ThreeSumApsp.Sec1"]
    A --> D["ThreeSumApsp.Sec2"]
    A --> E["ThreeSumApsp.Sec3"]
    A --> F["ThreeSumApsp.Sec4"]
    A --> G["ThreeSumApsp.Sec5"]
    A --> H["ThreeSumApsp.ConditionalTimes"]
    A --> I["ThreeSumApsp.RunningTimes"]
    A --> J["ThreeSumApsp.ModelChecks"]

    subgraph "Challenge Files"
        K["EndStatement.lean"]
        L["PaperStatements.lean"]
    end

    L --> K

    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#f9f,stroke:#333,stroke-width:2px
```
Title: "High-Level Module Dependencies in `ThreeSumApsp`"
Sources: [3sum-apsp/ThreeSumApsp.lean:8-16]()

This diagram illustrates the top-level imports within the `ThreeSumApsp` library, showing how `ThreeSumApsp.lean` aggregates various sub-modules. It also highlights the relationship between the challenge files, where `PaperStatements.lean` depends on `EndStatement.lean`.

### Bridging Natural Language to Code Entities

The formalization process involves translating concepts from the paper into Lean code. The following diagram illustrates how the high-level claims from the paper, as stated in `EndStatement.lean`, are connected to the underlying `ThreeSumApsp` library modules that provide their proofs.

```mermaid
graph TD
    subgraph "Natural Language Claims (Paper)"
        P19["Theorem 19: Exact Triangle O(n^3-ε_T)"]
        P22_3SUM["Theorem 22: 3SUM O(n^1.9992)"]
        P22_MinPlus["Theorem 22: Min-Plus Product O(n^2.99942)"]
        P22_APSP["Theorem 22: APSP O(n^2.99942)"]
        P39_ZeroWeight["Corollary 39: Zero-Weight k-Clique O(n^k-ε_T⌊k/3⌋)"]
    end

    subgraph "Formal Statements (EndStatement.lean)"
        ES_T19["EndStatement.Theorem_19"]
        ES_T22_3SUM["EndStatement.Theorem_22_3SUM"]
        ES_T22_MinPlus["EndStatement.MinPlusProduct.SolvedInTime"]
        ES_T22_APSP["EndStatement.APSP.SolvedInTime"]
        ES_C39_ZeroWeight["EndStatement.Corollary_39_ZeroWeight"]
    end

    subgraph "Proof Library (ThreeSumApsp/)"
        Lib_Sec2["ThreeSumApsp.Sec2"]
        Lib_Sec3["ThreeSumApsp.Sec3"]
        Lib_Sec4["ThreeSumApsp.Sec4"]
        Lib_Sec5["ThreeSumApsp.Sec5"]
        Lib_RunningTimes["ThreeSumApsp.RunningTimes"]
        Lib_ConditionalTimes["ThreeSumApsp.ConditionalTimes"]
        Lib_Programs["ThreeSumApsp.Programs"]
        Lib_Lang["ThreeSumApsp.Lang"]
        Lib_Machine["ThreeSumApsp.Machine"]
    end

    P19 --> ES_T19
    P22_3SUM --> ES_T22_3SUM
    P22_MinPlus --> ES_T22_MinPlus
    P22_APSP --> ES_T22_APSP
    P39_ZeroWeight --> ES_C39_ZeroWeight

    ES_T19 --> Lib_Sec2
    ES_T22_3SUM --> Lib_Sec3
    ES_T22_MinPlus --> Lib_Sec4
    ES_T22_APSP --> Lib_Sec4
    ES_C39_ZeroWeight --> Lib_Sec5

    Lib_Sec2 --> Lib_Programs
    Lib_Sec3 --> Lib_Programs
    Lib_Sec4 --> Lib_Programs
    Lib_Sec5 --> Lib_Programs

    Lib_Programs --> Lib_Lang
    Lib_Lang --> Lib_Machine

    Lib_Sec2 --> Lib_RunningTimes
    Lib_Sec3 --> Lib_RunningTimes
    Lib_Sec4 --> Lib_RunningTimes
    Lib_Sec5 --> Lib_RunningTimes

    Lib_RunningTimes --> Lib_ConditionalTimes
```
Title: "Mapping Paper Claims to `ThreeSumApsp` Code Entities"
Sources: [3sum-apsp/EndStatement.lean:76-138](), [3sum-apsp/ThreeSumApsp.lean:8-16]()

This diagram illustrates the flow from the natural language claims in the paper to their formal statements in `EndStatement.lean`, and then to the specific modules within the `ThreeSumApsp` library that contribute to their proofs. For instance, `EndStatement.Theorem_19` (Exact Triangle) is primarily supported by `ThreeSumApsp.Sec2` and its dependencies, which include `ThreeSumApsp.Programs` for the concrete algorithm and `ThreeSumApsp.RunningTimes` for the complexity analysis. The `Lang` and `Machine` modules form the foundational layer for program execution and time measurement.

---

