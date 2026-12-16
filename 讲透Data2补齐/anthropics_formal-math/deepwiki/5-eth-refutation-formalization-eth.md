<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · page 5 ETH Refutation Formalization (eth) · fetched 2026-11-22 -->

# ETH Refutation Formalization (eth)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/comparator-check.sh](.github/scripts/comparator-check.sh)
- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page provides a high-level overview of the `eth` project, which formalizes a deterministic $2^{o(n)}$ algorithm for #3-SAT, thereby refuting the Exponential Time Hypothesis (ETH). The core results, `ETHIsFalse` and `MainTheorem`, are found in `Challenge.lean/MainResults.lean` [eth/Challenge/MainResults.lean:10-11](). The formalization is structured into a proof tree comprising 1048 files, organized according to the sections of the original paper. This page serves as a parent page, linking to child pages for detailed explanations of each component.

## Project Structure and Main Results

The `eth` project's primary goal is to formally prove that ETH is false. This is achieved by constructing and verifying a sub-exponential time algorithm for #3-SAT. The main results are encapsulated in `MainResults.lean` [eth/Challenge/MainResults.lean:1-11](), which declares `ETHIsFalse` and `MainTheorem` as `sorry`'d theorems in the challenge statement. The `proof/` directory contains the extensive formalization that discharges these `sorry`s.

The formalization follows the structure of the paper it formalizes, with directories often corresponding to paper sections or appendices. This organization helps in navigating the large codebase and understanding the logical flow of the proof.

### Main Theorem and ETH Refutation

The `MainTheorem` states that there exists a deterministic algorithm for #3-SAT that runs in time $2^{O(n/\log \log n)}$ [eth/Challenge/MainResults.lean:10](). This directly implies `ETHIsFalse`, as ETH posits that 3-SAT cannot be solved in $2^{o(n)}$ time [eth/Challenge/MainResults.lean:11](). The proof involves a complex interplay of concepts including tensor networks, sparsification, and a specialized model of computation.

Sources:
- [eth/Challenge/MainResults.lean:1-11]()

## Formalization Overview Diagram

The following diagram illustrates the high-level dependencies and flow within the `eth` formalization, connecting the main results to their foundational components.

```mermaid
graph TD
    A["eth/Challenge/MainResults.lean"] --> B["ETHIsFalse"]
    A --> C["MainTheorem"]

    C --> D["proof/maintheorem/"]
    D --> E["proof/variables/"]
    D --> F["proof/rates/"]
    D --> G["proof/threesat/"]
    D --> H["proof/sparsification/"]

    G --> I["proof/networks/"]
    G --> J["proof/machines/"]

    subgraph Core Components
        I
        J
        H
        F
        E
    end

    subgraph Main Algorithm
        G
    end

    subgraph Top Level
        C
        B
    end

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
```
Title: High-Level `eth` Formalization Structure

Sources:
- [eth/Challenge/MainResults.lean:1-11]()

## Statements Layer and PaperIndex

The `proof/statements/` directory contains narrow-import restatements of definitions and propositions from the paper. This includes types like `ThreeSatStatement`, `KSatStatement`, `MainTheoremFormsStatement`, `PrintedStatement`, and `GivenStatement`. Definitions are often written twice: once in a minimal context for the challenge statement, and again within the full proof library. The `PaperIndex.lean` file [eth/proof/statements/PaperIndex.lean]() maps each numbered item from the paper to its corresponding Lean formalization.

For details, see [Statements Layer and PaperIndex](#5.1).

Sources:
- [eth/proof/statements/PaperIndex.lean]()

## Model of Computation: Step Machines to Turing Machines

The `proof/machines/` directory defines the model of computation used in the proof. This includes `StepMachines` with their combinators and codes, which are then certified to `Mathlib` Turing machines via `ToTuring` with polynomial-time certificates. The `QueryMachines` module defines the cost model. `Wrap`, `TwoMachines`, and `Tower` are used to manage recursion depth within the computational model.

For details, see [Model of Computation: Step Machines to Turing Machines](#5.2).

Sources:
- [eth/proof/machines/StepMachines.lean]()
- [eth/proof/machines/ToTuring.lean]()
- [eth/proof/machines/QueryMachines.lean]()
- [eth/proof/machines/Wrap.lean]()
- [eth/proof/machines/TwoMachines.lean]()
- [eth/proof/machines/Tower.lean]()

## Tensor Networks and the Eight-Square Identity

The `proof/networks/` directory covers Sections 3 to 5 of the paper, focusing on tensor networks. This includes the `Groundwork` for networks on a grid, `crossings`, and `value` computations. Key components are `Paper`, `SingleBitPieces`, and the extensive `Eight` directory (65 files) which formalizes the eight-square identity. `Value`, `Variance`, and `Coding` modules are also part of this section.

For details, see [Tensor Networks and the Eight-Square Identity](#5.3).

Sources:
- [eth/proof/networks/Groundwork.lean]()
- [eth/proof/networks/Paper.lean]()
- [eth/proof/networks/SingleBitPieces.lean]()
- [eth/proof/networks/Eight/]()
- [eth/proof/networks/Value.lean]()
- [eth/proof/networks/Variance.lean]()
- [eth/proof/networks/Coding.lean]()

## 3-SAT Algorithm (Sections 6 and 8)

The `proof/threesat/` directory implements the core 3-SAT algorithm described in Sections 6 and 8 of the paper. This includes `Exits` (Algorithm 1 line by line with early stopping), `Suffices`, `Enumerate`, `ThreeSatOnTree`, `ThreeSatPrinted`, `Printed`, and `Given`. This section addresses the deciding form of Theorem 2 and explains its differences from the printed counting form.

For details, see [3-SAT Algorithm (Sections 6 and 8)](#5.4).

Sources:
- [eth/proof/threesat/Exits.lean]()
- [eth/proof/threesat/Suffices.lean]()
- [eth/proof/threesat/Enumerate.lean]()
- [eth/proof/threesat/ThreeSatOnTree.lean]()
- [eth/proof/threesat/ThreeSatPrinted.lean]()
- [eth/proof/threesat/Printed.lean]()
- [eth/proof/threesat/Given.lean]()

## Sparsification Lemma (Appendix C)

The `proof/sparsification/` directory formalizes the Sparsification Lemma from Appendix C. This involves `SparsifyWidthK` for branching rules, the `SparsificationLemma` itself with Calabro thresholds, `UniformInK`, and `StepSparsify`. This lemma is crucial for reducing the density of clauses in the 3-SAT instances.

For details, see [Sparsification Lemma (Appendix C)](#5.5).

Sources:
- [eth/proof/sparsification/SparsifyWidthK.lean]()
- [eth/proof/sparsification/SparsificationLemma.lean]()
- [eth/proof/sparsification/UniformInK.lean]()
- [eth/proof/sparsification/StepSparsify.lean]()

## Rates and Recursion on Pieces (Appendices A and B)

The `proof/rates/` directory (369 files) contains the formalization of Appendices A and B, dealing with rates and recursion on pieces. Key modules include `PaddedDescent`, `ClauseBound`, `GeneralPieces`, `CountedRecursion`, `CountedToPadded`, `ExplicitCost`, `PiecesCounted`, `PiecesFromEightSquares`, and `OccurM`. This section formalizes Definition 7, Lemma 8, and Theorems A and B, focusing on counted operations.

For details, see [Rates and Recursion on Pieces (Appendices A and B)](#5.6).

Sources:
- [eth/proof/rates/PaddedDescent.lean]()
- [eth/proof/rates/ClauseBound.lean]()
- [eth/proof/rates/GeneralPieces.lean]()
- [eth/proof/rates/CountedRecursion.lean]()
- [eth/proof/rates/CountedToPadded.lean]()
- [eth/proof/rates/ExplicitCost.lean]()
- [eth/proof/rates/PiecesCounted.lean]()
- [eth/proof/rates/PiecesFromEightSquares.lean]()
- [eth/proof/rates/OccurM.lean]()

## Variable Bound (Appendix D) and the Main Theorem

This section covers `proof/variables/` and `proof/maintheorem/`. The `proof/variables/` directory formalizes Appendix D, including `VariableBound`, parity checks, Steps 1–6, and Theorem D. The `proof/maintheorem/` directory assembles the `MainTheorem` using components like `MinOfBounds`, `MainRoute`, `WidthThree`, `NamesInOrder`, and `CountedRoute`. This is where all the pieces of the proof are brought together to establish the final result.

For details, see [Variable Bound (Appendix D) and the Main Theorem](#5.7).

Sources:
- [eth/proof/variables/VariableBound.lean]()
- [eth/proof/maintheorem/MinOfBounds.lean]()
- [eth/proof/maintheorem/MainRoute.lean]()
- [eth/proof/maintheorem/WidthThree.lean]()
- [eth/proof/maintheorem/NamesInOrder.lean]()
- [eth/proof/maintheorem/CountedRoute.lean]()

## Consequences: SETH, Counting and Circuit Lower Bounds

The `proof/consequences/` directory (151 files) explores the implications of the main result. This includes `WidthK/SETH` (Strong Exponential Time Hypothesis), `CountKSat` and its rates, `GraphProblems` (Corollary 7), `CircuitLowerBound` for E^NP, `SplitCount/SplitSat`, `FreeCode`, `FromPrinted`, and `PrintedOrder`. These modules demonstrate how the refutation of ETH impacts related complexity theory conjectures and results.

For details, see [Consequences: SETH, Counting and Circuit Lower Bounds](#5.8).

Sources:
- [eth/proof/consequences/WidthK/SETH.lean]()
- [eth/proof/consequences/CountKSat.lean]()
- [eth/proof/consequences/GraphProblems.lean]()
- [eth/proof/consequences/CircuitLowerBound.lean]()
- [eth/proof/consequences/SplitCount.lean]()
- [eth/proof/consequences/SplitSat.lean]()
- [eth/proof/consequences/FreeCode.lean]()
- [eth/proof/consequences/FromPrinted.lean]()
- [eth/proof/consequences/PrintedOrder.lean]()

---

