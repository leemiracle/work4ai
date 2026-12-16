<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · page 7 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/comparator-check.sh](.github/scripts/comparator-check.sh)
- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)
- [3sum-apsp/EndStatement.lean](3sum-apsp/EndStatement.lean)
- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page provides definitions of repository-specific terms, tooling jargon, and key mathematical symbols used across the `anthropics/formal-math` repository, complete with code pointers and system file locations.

## Ecosystem and Build Tooling

*   **Palomar**: A registry and submission standard for machine-checked formalizations [README.md:3](). Projects follow the Palomar submission template layout containing `Challenge.lean`, `Solution.lean`, `comparator.json`, and `formalization.yaml` at the project root [README.md:3]().
*   **Lake**: The native build system and package manager for Lean 4. Each subdirectory in the repository is a self-contained Lake project configured via `lakefile.toml` or `lakefile.lean` [README.md:3, zeta23/README.md:47]().
*   **elan**: The Lean version manager used to pin and automatically download the correct Lean toolchain version specified in each project's `lean-toolchain` file [.github/workflows/lean-projects.yml:11]().
*   **doc-gen4**: The documentation generator for Lean 4. Built inside the `docbuild/` nested project to produce HTML API documentation for the `Zeta23` library [zeta23/README.md:53]().
*   **FormalizationTemplate**: The metadata validation schema and template runner (`scripts/validate-formalization.rb`) ensuring `formalization.yaml` files conform to schema v0.4 rules [zeta23/README.md:43,51]().

Sources: [README.md:3](), [.github/workflows/lean-projects.yml:11](), [zeta23/README.md:43-53]()

## Verification and Trust Boundary

*   **Comparator**: The trusted verification harness (`leanprover/comparator`) that checks whether an untrusted `Solution.lean` matches the trusted statements in `Challenge.lean` according to the rules in `comparator.json` [README.md:11, zeta23/README.md:25]().
*   **lean4export**: A tool that exports Lean 4 kernel declarations into a flat text format suitable for consumption by independent type checkers [README.md:11](). The `comparator-check.sh` script dynamically fetches `lean4export` based on the project's Lean toolchain version [.github/scripts/comparator-check.sh:45-52]().
*   **nanoda**: An independent, third-party Lean 4 kernel implementation used in the verification pipeline to validate exported proof trees [README.md:11](). The `comparator-check.sh` script builds `nanoda_lib` from a pinned commit [.github/scripts/comparator-check.sh:89-92]().
*   **landrun**: A sandboxing utility (`scripts/landrun-wrapper.sh`) used to isolate and safely execute the verification tools during CI checks [README.md:11, zeta23/README.md:50](). The `comparator-check.sh` script installs `landrun` from a pinned Go module commit [.github/scripts/comparator-check.sh:94-98]().
*   **Challenge/Solution/ChallengeDeps**: The core structural division of a project. `Challenge.lean` contains trusted statements with `sorry` placeholders [zeta23/README.md:29](). `ChallengeDeps.lean` contains the definitions required by the statements [zeta23/README.md:32](). `Solution.lean` contains the actual proofs delegating to the underlying library [zeta23/README.md:35]().
*   **sorryAx**: The internal Lean axiom representing unproved holes (`sorry`). The verification pipeline enforces that `sorryAx` is absent outside designated challenge files [README.md:11]().
*   **Standard Three Axioms**: The baseline set of axioms permitted in verified solutions: `propext`, `Classical.choice`, and `Quot.sound` [zeta23/AUDIT.md:25](). The `comparator-check.sh` script explicitly verifies that `permitted_axioms` in `comparator.json` is a subset of these three axioms [.github/scripts/comparator-check.sh:120-121]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & Submission Space"]
        PalomarSubmission["Palomar Registry Submission"]
        AuditedStatements["Audited Theorem Statements"]
    end

    subgraph CodeEntitySpace["Lean 4 Code & Verification Artifacts"]
        ChallengeLean["Challenge.lean"]
        SolutionLean["Solution.lean"]
        ComparatorConfig["comparator.json"]
        ComparatorHarness["leanprover/comparator"]
        Lean4ExportTool["lean4export"]
        NanodaKernel["nanoda_bin"]
        LandrunSandbox["landrun_bin"]
    end

    PalomarSubmission --> ComparatorConfig
    AuditedStatements --> ChallengeLean
    ChallengeLean --> ComparatorHarness
    SolutionLean --> ComparatorHarness
    ComparatorConfig --> ComparatorHarness
    ComparatorHarness -- "Uses for kernel replay" --> Lean4ExportTool
    ComparatorHarness -- "Uses for kernel replay" --> NanodaKernel
    ComparatorHarness -- "Executes within" --> LandrunSandbox
```
*Figure 1: Verification architecture mapping submission specifications to concrete Lean verification artifacts.*

Sources: [README.md:11](), [zeta23/README.md:25-50](), [zeta23/AUDIT.md:25](), [.github/scripts/comparator-check.sh:45-121]()

## Project Layout and Modules

*   **Challenge / Solution / ChallengeDeps**: The core structural division of a project. `Challenge.lean` contains trusted statements with `sorry` placeholders [zeta23/README.md:29](). `ChallengeDeps.lean` contains the definitions required by the statements [zeta23/README.md:32](). `Solution.lean` contains the actual proofs delegating to the underlying library [zeta23/README.md:35]().
*   **XiPrime**: An independent sub-development (`Zeta23/XiPrime/`, `Challenge/XiPrime.lean`) focusing on the zeros of the derivative of completed zeta ($\xi'$) [zeta23/README.md:39]().
*   **PairCeiling**: A bandwidth-one stability inequality and enclosure machinery (`EnclOK`) located in `Zeta23/PairCeiling/` bounding method optimality limits [zeta23/README.md:47]().
*   **FromPNTPlus**: Adapted foundational analytic blocks providing Chebyshev-Mertens prime-sum estimates [zeta23/README.md:16]().

Sources: [zeta23/README.md:16-47]()

## Linear Algebra and Zeta Mathematics

*   **posIndex**: The positive index $n_+(A)$ of a Hermitian matrix $A$, defined as the number of strictly positive eigenvalues [zeta23/Zeta23/LinAlg/PosIndex.lean:41]().
*   **negIndex**: The negative index $n_-(A)$, defined as the number of strictly negative eigenvalues [zeta23/Zeta23/LinAlg/PosIndex.lean:45]().
*   **posIndexAbove**: The thresholded positive index $n_+^\theta(A)$ counting eigenvalues strictly above $\theta$ [zeta23/Zeta23/LinAlg/PosIndex.lean:48]().
*   **rtrace**: The real part of the matrix trace (`RCLike.re A.trace`), which equals the full trace for Hermitian matrices [zeta23/Zeta23/LinAlg/PosIndex.lean:70]().
*   **frobSq**: The squared Frobenius norm $\|A\|_F^2 = \text{Re}\operatorname{tr}(A^\text{H}A)$ [zeta23/Zeta23/LinAlg/PosIndex.lean:73]().
*   **specMap**: Spectral functional calculus operations defining positive and negative parts of Hermitian matrices (`RHLinalg` namespace) [zeta23/Zeta23/LinAlg/PosIndex.lean:7]().
*   **Rank–Trace Inequality**: Inequalities relating matrix rank, trace, and squared Frobenius norms used in linear algebraic certificates (`lem:ranktrace`) [zeta23/Zeta23/LinAlg/PosIndex.lean:25]().
*   **Montgomery–Taylor Constant ($c_1^*$)**: The constant $c_1^* = \sqrt{2}\tan\vartheta / (1 + \vartheta\tan\vartheta)$ where $\vartheta = 1/\sqrt{2}$, appearing in window improvement bounds [zeta23/README.md:65]().
*   **$N(T_1, T_2)$**: The number of nontrivial zeros $\rho$ of $\zeta$ with $0 < \text{Re}\rho < 1$ and $T_1 < \text{Im}\rho \le T_2$ [zeta23/README.md:59]().
*   **$N_0^*(T_1, T_2)$**: The number of *distinct* zeros on the critical line $\text{Re}\rho = 1/2$ [zeta23/README.md:60]().
*   **$N_0^s$**: The number of zeros on the critical line that are *simple* [zeta23/README.md:60]().
*   **$N_d$**: The total number of distinct zeros [zeta23/README.md:60]().
*   **Critical Line**: The line $\text{Re}\rho = 1/2$ in the complex plane where the Riemann hypothesis places nontrivial zeros [zeta23/README.md:60]().
*   **analyticOrderAt**: The order of vanishing of a function at a point, used alongside Mathlib's `riemannZeta` to define zero multiplicity [zeta23/README.md:62]().
*   **$\varepsilon$-Forms**: Asymptotic limit statements formalized as $\forall \varepsilon > 0, \exists T_0, \forall T \ge T_0, (c - \varepsilon)\cdot N(T) \le X(T)$ [zeta23/README.md:64]().
*   **EnclOK**: Enclosure verification machinery ensuring bound stability within `PairCeiling` [zeta23/README.md:47]().

```mermaid
graph TD
    subgraph MathSpace["Mathematical Definitions"]
        ZetaZeros["Zeta Zeros N(T1,T2) & N0*"]
        PosIndexMath["Positive Index n+(A)"]
        MTConstant["Montgomery-Taylor c1*"]
    end

    subgraph CodeSpace["Lean Implementations"]
        AnalyticOrder["analyticOrderAt riemannZeta"]
        PosIndexImpl["RHLinalg.posIndex"]
        ConstantImpl["ChallengeDeps.c1Star"]
    end

    ZetaZeros --> AnalyticOrder
    PosIndexMath --> PosIndexImpl
    MTConstant --> ConstantImpl
```
*Figure 2: Mapping mathematical definitions to their concrete Lean function and constant counterparts.*

Sources: [zeta23/README.md:59-65](), [zeta23/Zeta23/LinAlg/PosIndex.lean:7-73]()

## 3SUM/APSP Formalization Terms

*   **word RAM**: The computational model used in the 3sum-apsp project, defined by a set of `Instr`uctions (`one`, `add`, `sub`, `mul`, `load`, `store`, `bltz`, `accept`, `reject`) operating on `BitVec W` words in memory cells named by `Int` [3sum-apsp/EndStatement.lean:16-26](). The `exec` function simulates its execution [3sum-apsp/EndStatement.lean:29-43]().
*   **BigO on rational exponents**: The definition `BigO T r` formalizes $T(n) = O(n^r)$ for a rational exponent `r`. It states that there exists a constant `K` such that for `n >= 2`, `T n ^ r.den <= K * n ^ r.num.toNat` [3sum-apsp/EndStatement.lean:50-52](). This avoids fractional powers in Lean's core library.
*   **SolvedInTime**: A problem `Q` is `SolvedInTime r` if for any input bound `κ`, there exists a program `P`, word size factor `b`, and time bound `T` such that `BigO T r` holds, and `P` solves `Q` for all instances `x` with input values bounded by `n^κ` and word sizes `W >= b * (Nat.log2 n + 1)` [3sum-apsp/EndStatement.lean:67-71]().
*   **Exact Triangle**: A problem defined as `ExactTriangle` where the input consists of three $n \times n$ integer matrices `wAB`, `wBC`, `wAC`. The problem asks if there exist `a, b, c` such that `wAB a b + wBC b c + wAC a c = 0` [3sum-apsp/EndStatement.lean:76-80]().
*   **min-plus product**: A problem defined as `MinPlusProduct` where the input consists of two $n \times n$ integer matrices `A` and `B`. The output `out` should contain for each `(i, j)` the minimum of `A i k + B k j` over all `k` [3sum-apsp/EndStatement.lean:99-103]().
*   **APSP**: All-Pairs Shortest Path problem, defined as `APSP`. The input is a graph with optional integer edge weights (non-negative cycles). The output `out` should indicate for each `(i, j)` if a path exists and, if so, its minimum distance [3sum-apsp/EndStatement.lean:116-123]().
*   **Zero-Weight k-Clique**: A problem `ZeroWeightKClique k` where the input is a `k x k` matrix of `n x n` integer matrices `w i j`. The problem asks if there exists a `k`-clique `v` such that the sum of edge weights `w i j (v i) (v j)` for `i < j` is zero [3sum-apsp/EndStatement.lean:129-134]().
*   **Lang/compiler**: `ThreeSumApsp/Lang` defines a structured language for writing algorithms for the word RAM model. The `Compiler` pipeline (`ThreeSumApsp/Lang/Compiler/`) translates these structured programs into the `List Instr` format executable by the `exec` function [3sum-apsp/README.md:12]().
*   **band array**: An encoding technique used in `Programs/Sec2/Theorem5/Encode` where instances are represented as `BandArray`s. This encoding is crucial for the correctness of the algorithms [3sum-apsp/README.md:12]().
*   **pruned recursion**: A recursive solver strategy implemented in `Programs/Sec2/Theorem5/Pruned` that uses `Tiles`, `Slices`, and careful `Memory` management to achieve its time complexity [3sum-apsp/README.md:12]().

```mermaid
graph TD
    subgraph ProblemStatements["Problem Statements (EndStatement.lean)"]
        ExactTriangle["ExactTriangle"]
        ThreeSum["ThreeSum"]
        MinPlusProduct["MinPlusProduct"]
        APSP["APSP"]
        ZeroWeightKClique["ZeroWeightKClique k"]
    end

    subgraph CoreConcepts["Core Concepts"]
        WordRAM["Word RAM (Instr, exec)"]
        BigO_Rational["BigO (T, r)"]
        SolvedInTime["Problem.SolvedInTime"]
    end

    subgraph AlgorithmImplementations["Algorithm Implementations (ThreeSumApsp/)"]
        LangCompiler["Lang/Compiler"]
        BandArrayEncoding["BandArray (Programs/Sec2/Theorem5/Encode)"]
        PrunedRecursion["Pruned Recursion (Programs/Sec2/Theorem5/Pruned)"]
    end

    WordRAM --> SolvedInTime
    BigO_Rational --> SolvedInTime
    SolvedInTime -- "Applies to" --> ExactTriangle
    SolvedInTime -- "Applies to" --> ThreeSum
    SolvedInTime -- "Applies to" --> MinPlusProduct
    SolvedInTime -- "Applies to" --> APSP
    SolvedInTime -- "Applies to" --> ZeroWeightKClique

    LangCompiler -- "Generates programs for" --> WordRAM
    BandArrayEncoding -- "Used by algorithms in" --> LangCompiler
    PrunedRecursion -- "Used by algorithms in" --> LangCompiler
```
*Figure 3: Relationship between problem statements, core computational concepts, and algorithm implementations in the 3sum-apsp project.*

Sources: [3sum-apsp/EndStatement.lean:16-134](), [3sum-apsp/README.md:12]()

## ETH Refutation Formalization Terms

*   **ETH/SETH**: The Exponential Time Hypothesis (ETH) and Strong Exponential Time Hypothesis (SETH). The `eth` project formalizes a refutation of ETH by providing a deterministic $2^{o(n)}$ algorithm for #3-SAT [eth/README.md:3]().
*   **s₃TM**: A "step machine" or "step Turing machine" (`proof/machines/StepMachines.lean`) is a simplified model of computation used in the `eth` project. It is a combinator-based approach to define algorithms and their step counts, which can then be certified to run on Mathlib's Turing machines (`ToTuring`) [eth/README.md:12]().
*   **k-CNF sparsification**: A technique used in `proof/sparsification/` (Appendix C of the paper) to reduce the number of clauses in a k-CNF formula while preserving satisfiability properties. This involves branching rules and Calabro thresholds (`SparsifyWidthK`, `SparsificationLemma`) [eth/README.md:12]().
*   **tensor network value**: A concept defined in `proof/networks/` (Sections 3 to 5 of the paper) representing the value computed by a tensor network on a grid. This includes `Groundwork` for networks, `Crossings`, and `Value` computations [eth/README.md:12]().
*   **pieces with parameters (ρ,c)**: Refers to the `Pieces` structure and related concepts in `proof/rates/` (Appendices A and B). These pieces are fundamental units in the recursive algorithms, characterized by parameters `ρ` (density) and `c` (cost), used in `PaddedDescent`, `CountedRecursion`, and `ExplicitCost` [eth/README.md:12]().
*   **eight-square identity**: A key mathematical identity used in `proof/networks/Eight.lean` (Section 4 of the paper) for constructing and analyzing tensor networks. It is formalized in the `Eight` module [eth/README.md:12]().
*   **step machine**: See **s₃TM**.
*   **query machine**: A computational model (`proof/machines/QueryMachines.lean`) with a cost model based on queries, used in the `eth` project. It includes concepts like `Wrap`, `TwoMachines`, and `Tower` for handling recursion depth [eth/README.md:12]().
*   **PaperIndex**: A module (`proof/statements/PaperIndex.lean`) that maps numbered items from the original research paper to their corresponding Lean definitions and propositions within the formalization. This allows for easy navigation between the paper and the code [eth/README.md:12]().

Sources: [eth/README.md:3,12]()