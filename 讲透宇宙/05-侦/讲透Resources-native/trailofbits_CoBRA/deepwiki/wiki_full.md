# Page: CoBRA Overview

# CoBRA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [include/cobra/core/Simplifier.h](include/cobra/core/Simplifier.h)
- [lib/core/Simplifier.cpp](lib/core/Simplifier.cpp)
- [test/core/test_decomposition_engine.cpp](test/core/test_decomposition_engine.cpp)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [test/verify/test_qsynth_diagnostic.cpp](test/verify/test_qsynth_diagnostic.cpp)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



**Co**efficient-**B**ased **Re**construction of **A**rithmetic (CoBRA) is a high-performance Mixed Boolean-Arithmetic (MBA) expression simplifier [README.md:1-3](). It is designed to deobfuscate expressions that interleave arithmetic operators (`+`, `-`, `*`) with bitwise operators (`&`, `|`, `^`, `~`) and shifts (`<<`, `>>`), a technique frequently employed in software obfuscation to hide program logic [README.md:1-9]().

CoBRA transforms complex, opaque MBA expressions into their simplest algebraic equivalents by combining signature-based analysis, semilinear reconstruction, decomposition engines, and subexpression lifting [README.md:52-54]().

### System Capabilities

CoBRA provides a comprehensive suite of deobfuscation features:
*   **Linear MBA Simplification**: Recovers weighted sums of bitwise atoms using signature vectors and Change of Basis (CoB) transforms [README.md:94-95]().
*   **Semilinear Reconstruction**: Handles constant-masked atoms (e.g., `x & 0xFF`) through bit-partitioning and structure recovery [README.md:96-97]().
*   **Polynomial Recovery**: Detects multilinear terms and singleton powers via coefficient splitting [README.md:97-98]().
*   **Mixed Product Handling**: A dedicated decomposition engine extracts polynomial cores and solves complex residuals [README.md:98-99]().
*   **Subexpression Lifting**: Reduces problem dimensionality by replacing complex subtrees with virtual variables [README.md:99-100]().
*   **Formal Verification**: Supports both random spot-checking and Z3-based formal equivalence proofs [README.md:106-107]().

Sources: [README.md:1-9](), [README.md:52-54](), [README.md:94-107]()

### High-Level Architecture

CoBRA operates as a worklist-based orchestrator [README.md:52-54](). Input expressions are parsed into an `Expr` AST and wrapped in a `WorkItem` tagged with a `StateKind` [docs/methodology/README.md:13-16](). A scheduler selects from 36 discrete passes to transform the expression through various stages of simplification [README.md:52-54](), [docs/methodology/README.md:13-16]().

#### Simplified Flow of Information

Simplification State Machine
```mermaid
graph TD
    Input["InputString"] -->|ParseToAst| kFoldedAst["kFoldedAst"]
    subgraph Worklist ["Orchestrator Worklist"]
        kFoldedAst -->|ClassifyAst| Class["ClassificationFlags"]
        Class -->|LinearOrPolynomial| kSignatureState["kSignatureState"]
        Class -->|Semilinear| kSemilinearNormalizedIr["kSemilinearNormalizedIr"]
        Class -->|MixedOrNonPoly| kCoreCandidate["kCoreCandidate"]
        Class -->|ComplexOrNested| kLiftedSkeleton["kLiftedSkeleton"]
        kSignatureState --> kCandidateExpr["kCandidateExpr"]
        kSemilinearNormalizedIr --> kCandidateExpr
        kCoreCandidate --> kCandidateExpr
        kLiftedSkeleton --> kCandidateExpr
    end
    kCandidateExpr -->|VerifyCandidate| Success["SimplifiedExpr"]
    kCandidateExpr -->|Reject| kFoldedAst
```
Sources: [README.md:56-82](), [docs/methodology/README.md:17-35](), [include/cobra/core/SimplifyOutcome.h:35-46]()

### Key Components and Code Entities

The system is divided into a core engine and several specialized technique families. The orchestrator manages the lifecycle of a simplification attempt, while the `DecompositionEngine` and various `Pass` implementations perform the heavy lifting [README.md:52-54](), [docs/methodology/README.md:13-47]().

Core Entity Map
```mermaid
graph LR
    subgraph Execution ["Execution and State Subsystem"]
        Orch["Orchestrator.cpp"]
        Work["WorkItem"]
        State["StateKind"]
    end
    subgraph Logic ["AST and Logic Subsystem"]
        Expr["Expr.h"]
        Eval["Evaluator.h"]
        Cost["ExprCost.h"]
    end
    subgraph Engines ["Technique Engines"]
        Decomp["DecompositionEngine.cpp"]
        Semilin["SemilinearNormalizer.cpp"]
        CoB["CoeffInterpolator.cpp"]
        Lifting["LiftingPasses.cpp"]
    end
    Orch --> Work
    Work --> State
    Work --> Expr
    Decomp --> Eval
    Expr --> Cost
```
Sources: [README.md:172-185](), [docs/methodology/techniques.md:1-150](), [include/cobra/core/SimplifyOutcome.h:14-33]()

### Performance and Validation

CoBRA is validated against a massive corpus of expressions from diverse sources (SiMBA, GAMBA, OSES, QSynth, LOKI) [DATASETS.md:1-6](). It achieves high overall simplification rates across standard benchmark suites [DATASETS.md:1-111]().

| Metric | Detail |
| :--- | :--- |
| **Overall Evaluated** | 75,023 / 75,126 parsed expressions [DATASETS.md:1-5]() |
| **Simplification Rate** | 99.86% [DATASETS.md:1-5]() |

Sources: [DATASETS.md:1-111]()

### Navigating the Wiki

This documentation is structured to guide you from basic usage to deep technical internals:

*   **[Getting Started: Building and Usage](#1.1)**: Step-by-step guide to building CoBRA from source (superbuild, main project, optional LLVM/Z3), running the CLI tool, and understanding available options (`--mba`, `--bitwidth`, `--max-vars`, `--verify`, `--verbose`). Covers the CMake superbuild system and dependency management.
*   **[MBA Expression Classes and Classification](#1.2)**: Explains the four MBA semantic classes (Linear, Semilinear, Polynomial, Mixed/NonPolynomial) and structural flags (`kSfHasMixedProduct`, `kSfHasBitwiseOverArith`, etc.) that drive pass selection. Covers the `ClassifyAst` pass and `Classification`/`SemanticClass` types.
*   **[Build System, Dependencies, and CI](#1.3)**: Documents the CMake superbuild in `dependencies/` (`abseil.cmake`, `highway.cmake`, GTest), `cmake/` config templates (`CobraConfig.cmake.in`, `Tracy.cmake` profiling), the `cobra-core` library target in `lib/core/CMakeLists.txt`, and GitHub Actions CI workflows.

Sources: [README.md:110-160](), [DATASETS.md:1-20](), [docs/methodology/README.md:49-62]()

---

# Page: Getting Started: Building and Usage

# Getting Started: Building and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [lib/core/CMakeLists.txt](lib/core/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/core/test_expr_parser.cpp](test/core/test_expr_parser.cpp)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [tools/cobra-cli/ExprParser.cpp](tools/cobra-cli/ExprParser.cpp)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



This page provides a technical guide for building CoBRA from source using its CMake superbuild system, managing optional dependencies, running the command-line interface (`cobra-cli`) tool, and understanding its available configuration flags (`--mba`, `--bitwidth`, `--max-vars`, `--verify`, `--verbose`) [README.md:110-167](), [tools/cobra-cli/main.cpp:21-32]().

Sources: [README.md:1-167](), [tools/cobra-cli/main.cpp:21-32]()

---

## Building from Source

CoBRA utilizes a two-stage CMake build system: a superbuild project in `dependencies/` that manages third-party libraries (such as Abseil and Highway), followed by the main project build [README.md:110-145]().

### 1. Build Dependencies (Superbuild)
The dependency superbuild fetches and compiles required libraries locally if they are not present on the host system [README.md:115-117]().

```bash
cmake -S dependencies -B build-deps -DCMAKE_BUILD_TYPE=Release -DCOBRA_BUILD_TESTS=ON
cmake --build build-deps
```

### 2. Build CoBRA and Core Library
The primary static library target `cobra-core` is defined in `lib/core/CMakeLists.txt` [lib/core/CMakeLists.txt:1-68](), linking against Abseil (`absl::flat_hash_map`) and Google Highway (`hwy::hwy`) [lib/core/CMakeLists.txt:66-68](). Build the main repository by specifying `CMAKE_PREFIX_PATH` to point to the built dependency install directory [README.md:120-123]().

```bash
cmake -S . -B build \
  -DCMAKE_PREFIX_PATH=$(pwd)/build-deps/install \
  -DCMAKE_BUILD_TYPE=Release \
  -DCOBRA_BUILD_TESTS=ON
cmake --build build
```

### Dependency Injection and Target Architecture

**Figure 1: Dependency Injection Flow**
```mermaid
graph TD
    subgraph "Superbuild Space"
        A["dependencies/CMakeLists.txt"] --> B["Abseil"]
        A --> C["Highway"]
        A --> D["GoogleTest"]
    end

    subgraph "Code Entity Space"
        B --> F["absl::flat_hash_map"]
        C --> G["hwy::hwy"]
    end

    subgraph "Main Project"
        I["lib/core/CMakeLists.txt"] --> J["cobra-core"]
        J --> F
        J --> G
    end

    F -.-> L["tools/cobra-cli/main.cpp"]
    G -.-> M["lib/core/Simplifier.cpp"]
```
Sources: [README.md:115-134](), [lib/core/CMakeLists.txt:1-68]()

---

## Command-Line Usage and Options

The `cobra-cli` utility parses string representations of Mixed Boolean-Arithmetic (MBA) expressions, constructs internal AST structures, and invokes the simplification pipeline [tools/cobra-cli/main.cpp:21-32]().

### Basic Usage
```bash
cobra-cli --mba "(x&y)+(x|y)" --bitwidth 64
```

### CLI Options Reference
The tool accepts the following flags [tools/cobra-cli/main.cpp:23-32]():

| Flag | Default | Description |
| :--- | :--- | :--- |
| `--mba <expr>` | N/A | Input MBA expression string to simplify |
| `--bitwidth <n>` | `64` | Modular arithmetic bit width (1-64) |
| `--max-vars <n>` | `16` | Maximum allowed variable count threshold |
| `--verify` | Off | Enables Z3-based formal equivalence verification |
| `--verbose` | Off | Prints intermediate pipeline steps, structural flags, and signature vectors |
| `--version` | N/A | Prints the binary version information |
| `--help` | N/A | Displays the usage instructions |

Sources: [README.md:146-167](), [tools/cobra-cli/main.cpp:21-32]()

---

## Execution Logic and Diagnostics

When an expression is supplied via `--mba`, the CLI tokenizes and parses the text into a `cobra::Expr` AST, evaluates its boolean signature vector, and passes the state to `cobra::Simplify()` [tools/cobra-cli/main.cpp:83-110](), [tools/cobra-cli/ExprParser.cpp:41-113]().

**Figure 2: CLI Execution and Code Entities**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["'--mba (x&y)+(x|y)'"]
        Out["Simplified String Output"]
    end

    subgraph "Code Entity Space (tools/cobra-cli/)"
        Input --> P["Tokenize()"]
        P --> A["ParseToAst()"]
        A --> S["EvaluateToSignature()"]
        S --> SIMP["cobra::Simplify()"]
        SIMP --> R["cobra::Render()"]
        R --> Out
    end

    subgraph "Core Library (lib/core/)"
        SIMP --> CLS["cobra::Classifier"]
        SIMP --> EVAL["cobra::Evaluator"]
    end
```
Sources: [tools/cobra-cli/main.cpp:83-110](), [tools/cobra-cli/ExprParser.cpp:41-113]()

### Structural Diagnostics and Flags
During preprocessing, expressions undergo classification to determine applicable optimization passes [tools/cobra-cli/main.cpp:62-81](). When `--verbose` is specified, active structural flags—such as `bitwise`, `arithmetic`, `mul`, `multilinear-product`, `singleton-power`, and `mixed-product`—are printed to standard error [tools/cobra-cli/main.cpp:69-79]().

Sources: [tools/cobra-cli/main.cpp:62-81]()

---

# Page: MBA Expression Classes and Classification

# MBA Expression Classes and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [include/cobra/core/Classification.h](include/cobra/core/Classification.h)
- [lib/core/Classifier.cpp](lib/core/Classifier.cpp)
- [test/core/test_classifier.cpp](test/core/test_classifier.cpp)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



The **ClassifyAst** pass performs structural and semantic analysis of an expression AST to determine its complexity and mathematical properties. This classification drives the orchestrator's pass selection logic by setting structural flags and identifying the core semantic category of the expression.

Sources: [docs/methodology/README.md:49-61](), [lib/core/Classifier.cpp:1-276]()

## Semantic Classes

CoBRA categorizes MBA expressions into four primary semantic classes based on their mathematical structure and variable relationships. These classes are defined in the `SemanticClass` enumeration [include/cobra/core/Classification.h:7-7]().

| Class | Description | Determinant Logic |
| :--- | :--- | :--- |
| `kLinear` | Purely linear combinations of variables and constants. | No variable-variable multiplications; bitwise ops only on leaf variables [lib/core/Classifier.cpp:258-261](). |
| `kSemilinear` | Linear MBA expressions where bitwise operators have constant operands (masks). | Contains bitwise operations with constant children (e.g., `x & 0xFF`) [lib/core/Classifier.cpp:264-266](). |
| `kPolynomial` | Expressions containing products of variables or subexpressions. | Detected when both sides of a `kMul` node have variable dependencies [lib/core/Classifier.cpp:170-171](). |
| `kNonPolynomial` | Expressions that cannot be represented as polynomials (e.g., shifts by variable amounts). | Currently assigned to complex mixed structures or unknown shapes [include/cobra/core/Classification.h:7-7](). |

Sources: [include/cobra/core/Classification.h:1-61](), [lib/core/Classifier.cpp:164-275]()

## Structural Flags

Structural flags (`StructuralFlag`) provide a bitmask of specific AST features. These flags are used by the orchestrator to check the applicability of passes via `ApplicabilityFn` [include/cobra/core/Classification.h:9-26]().

| Flag | Meaning | AST Pattern |
| :--- | :--- | :--- |
| `kSfHasBitwise` | Contains AND, OR, XOR, or NOT. | `IsBitwise(expr.kind)` [lib/core/Classifier.cpp:17-20]() |
| `kSfHasArithmetic` | Contains ADD, MUL, or NEG. | `IsArithmetic(expr.kind)` [lib/core/Classifier.cpp:22-25]() |
| `kSfHasMultilinearProduct` | Product of two distinct variable sets. | `(lhs.var_mask & rhs.var_mask) == 0` during `kMul` [lib/core/Classifier.cpp:180-182]() |
| `kSfHasSingletonPower` | A variable raised to a power (e.g., $x^2$). | `(lhs.var_mask & rhs.var_mask) != 0` during `kMul` [lib/core/Classifier.cpp:183-185]() |
| `kSfHasMixedProduct` | Product of bitwise subexpressions. | `kMul` where children have `has_non_leaf_bitwise` [lib/core/Classifier.cpp:188-190]() |
| `kSfHasBitwiseOverArith` | Bitwise op wrapping arithmetic. | Bitwise node where child has `has_arith_var_dep` [lib/core/Classifier.cpp:216-218]() |
| `kSfHasArithOverBitwise` | Arithmetic op wrapping bitwise. | Arithmetic node where child has `has_non_leaf_bitwise` [lib/core/Classifier.cpp:244-246]() |

### Flag-Based Pass Selection Logic
The system uses helper functions to determine if structural recovery is needed. For example, `NeedsStructuralRecovery` returns true if `kSfHasMixedProduct` is set or if `kSfHasBitwiseOverArith` is combined with `kSfHasMul` [include/cobra/core/Classification.h:65-72](). Additionally, `IsFoldedAstExplorationCandidate` filters expressions eligible for folded-AST exploration passes [include/cobra/core/Classification.h:74-80]().

Sources: [include/cobra/core/Classification.h:9-80](), [lib/core/Classifier.cpp:151-250]()

## Implementation: ClassifyAst and FoldConstantBitwise

The classification process is typically preceded by constant folding to ensure flags are not set for dead or constant-only subtrees.

### Constant Folding
`FoldConstantBitwise` recursively traverses the AST bottom-up [lib/core/Classifier.cpp:102-105](). It performs:
1. **Identity Folds**: Removes identities like `x & 0xFF...F`, `x | 0`, and `x ^ 0` via `TryFoldBinaryBitwise` [lib/core/Classifier.cpp:36-83]().
2. **Absorption**: Simplifies `x & 0` to `0` and `x | 0xFF...F` to `0xFF...F` [lib/core/Classifier.cpp:45-52]().
3. **Subtree Evaluation**: If a bitwise or arithmetic subtree contains only constants, it is evaluated via `EvalConstantExpr` and replaced with a single `kConstant` node [lib/core/Classifier.cpp:112-125]().

Sources: [lib/core/Classifier.cpp:95-135]()

### Classification Data Flow
The `ClassifyStructural` function invokes a recursive `ClassifyNode` helper to aggregate `NodeInfo` structures across the AST [lib/core/Classifier.cpp:137-276]().

#### Natural Language to Code Entity Mapping: Classification Flow
The following diagram illustrates how AST structures are mapped to the internal `Classification` state within `lib/core/Classifier.cpp`.

Title: AST Classification Logic Flow
```mermaid
graph TD
    subgraph "AST Input Space"
        node_mul["Expr::Kind::kMul"]
        node_bw["BitwiseNode"]
        node_arith["ArithmeticNode"]
    end

    subgraph "Logic in lib/core/Classifier.cpp"
        check_poly["IsPolynomial"]
        check_mixed["MixedProduct"]
        check_boa["BitwiseOverArith"]
        check_aob["ArithOverBitwise"]
    end

    subgraph "Output: Classification struct"
        sem_class["SemanticClass"]
        struct_flags["StructuralFlag"]
    end

    node_mul --> check_poly
    node_mul --> check_mixed
    node_bw --> check_boa
    node_arith --> check_aob

    check_poly -- "lhs.has_var && rhs.has_var" --> sem_class
    check_mixed -- "mul.child[i].has_non_leaf_bitwise" --> struct_flags
    check_boa -- "bw.child[i].has_arith_var_dep" --> struct_flags
    check_aob -- "arith.child[i].has_non_leaf_bitwise" --> struct_flags
```
Sources: [lib/core/Classifier.cpp:151-276](), [include/cobra/core/Classification.h:57-61]()

## Impact on Orchestration

The orchestrator uses the results of `ClassifyAst` to determine which pipeline a work item should enter. This is visualized in the architecture overview as the transition from `kFoldedAst` to specialized states [docs/methodology/README.md:17-35]().

#### Natural Language to Code Entity Mapping: Orchestrator State Transitions
The following diagram maps structural properties and flags to the high-level orchestrator state machine and pass registry entries.

Title: Structural Flags to Orchestrator State Mapping
```mermaid
graph LR
    subgraph "Classification Flags"
        F_MXP["kSfHasMixedProduct"]
        F_BOA["kSfHasBitwiseOverArith"]
        F_AOB["kSfHasArithOverBitwise"]
        S_SL["SemanticClass::kSemilinear"]
    end

    subgraph "Orchestrator States (StateKind)"
        K_FOLD["kFoldedAst"]
        K_SL["kSemilinearNormalizedIr"]
        K_SIG["kSignatureState"]
        K_CORE["kCoreCandidate"]
    end

    subgraph "Pass Registry (PassId)"
        P_CLASS["ClassifyAst"]
        P_XOR["XorLowering"]
        P_SLN["SemilinearNormalizer"]
        P_EXT["RunExtractPolyCore"]
    end

    K_FOLD --> P_CLASS
    P_CLASS -- "Update Flags" --> K_FOLD
    
    F_MXP --> P_XOR
    F_BOA --> P_XOR
    P_XOR --> K_FOLD

    S_SL --> P_SLN
    P_SLN --> K_SL

    F_AOB --> P_EXT
    P_EXT --> K_CORE
```
Sources: [docs/methodology/README.md:17-61](), [include/cobra/core/Classification.h:63-80](), [lib/core/Classifier.cpp:254-276]()

### Diagnostics and Verification
Classification data is heavily utilized in diagnostic passes to categorize why certain expressions fail simplification or exhibit unexpected shapes [tools/cobra-cli/main.cpp:121-126](). For instance, verification tests inspect structural flags and semantic classifications to trace fallback execution paths [test/core/test_classifier.cpp:68-171]().

Sources: [tools/cobra-cli/main.cpp:121-126](), [test/core/test_classifier.cpp:68-171]()

---

# Page: Build System, Dependencies, and CI

# Build System, Dependencies, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [BUILD.md](BUILD.md)
- [cmake/CobraConfig.cmake.in](cmake/CobraConfig.cmake.in)
- [cmake/Tracy.cmake](cmake/Tracy.cmake)
- [cmake/config/GTestConfig.cmake.in](cmake/config/GTestConfig.cmake.in)
- [cmake/config/abslConfig.cmake.in](cmake/config/abslConfig.cmake.in)
- [cmake/config/hwyConfig.cmake.in](cmake/config/hwyConfig.cmake.in)
- [dependencies/highway.cmake](dependencies/highway.cmake)
- [include/cobra/core/Profile.h](include/cobra/core/Profile.h)
- [lib/core/CMakeLists.txt](lib/core/CMakeLists.txt)
- [lib/core/JoinState.cpp](lib/core/JoinState.cpp)
- [lib/core/JoinState.h](lib/core/JoinState.h)
- [prek.toml](prek.toml)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



## Purpose and Scope

This page documents the build infrastructure of CoBRA, including the CMake superbuild system located in `dependencies/`, external dependency management (such as Abseil and Google Highway), CMake configuration templates and profiling integration (`cmake/`), the primary `cobra-core` static library target (`lib/core/CMakeLists.txt`), and the automated continuous integration (CI) pipeline alongside lint hooks (`.github/workflows/ci.yml`, `prek.toml`).

---

## CMake Superbuild and Dependency Management

CoBRA uses a two-phase CMake build system. The top-level project in `dependencies/` acts as a superbuild orchestrator that fetches, configures, and builds third-party dependencies from source if system versions are not requested or available. 

The superbuild supports the following configuration options (passed during the `dependencies` configuration step):
* `USE_EXTERNAL_LLVM`: Use system LLVM installation or build from source `[BUILD.md:32-32]()`.
* `USE_EXTERNAL_ABSEIL`: Use system Abseil libraries (`OFF` by default, builds from source) `[BUILD.md:33-33]()`.
* `USE_EXTERNAL_HIGHWAY`: Use system Google Highway SIMD library (`OFF` by default) `[BUILD.md:34-34]()`.
* `COBRA_BUILD_TESTS`: Build GoogleTest suite components `[BUILD.md:35-35]()`.
* `USE_EXTERNAL_GOOGLETEST`: Use system GoogleTest (`OFF` by default) `[BUILD.md:36-36]()`.
* `COBRA_ENABLE_Z3`: Enable Z3 theorem prover integration `[BUILD.md:37-37]()`.

For example, `dependencies/highway.cmake` demonstrates conditional source vs. external packaging where Google Highway version `1.3.0` (`ac0d5d297b13ab1b89f48484fc7911082d76a93f`) is checked out via shallow clone if `USE_EXTERNAL_HIGHWAY` is disabled `[dependencies/highway.cmake:4-30]()`.

```mermaid
graph TD
    A["Superbuild Entrypoint (dependencies/)"] --> B["abseil.cmake"]
    A --> C["highway.cmake"]
    A --> D["GTest / GoogleTest"]
    C -->|If USE_EXTERNAL_HIGHWAY=OFF| E["Fetch google/highway (v1.3.0)"]
    C -->|If USE_EXTERNAL_HIGHWAY=ON| F["Find Package hwy & hwyConfig.cmake.in"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[BUILD.md:26-39](), [dependencies/highway.cmake:4-30]()`

---

## CMake Configuration Templates and Profiling

The `cmake/` directory contains configuration templates and auxiliary build tools:
* **Forwarding Configs**: Templates like `cmake/config/abslConfig.cmake.in` and `cmake/config/hwyConfig.cmake.in` provide forwarding mechanisms to delegate package lookups to system-installed versions when external usage is enabled `[cmake/config/hwyConfig.cmake.in:1-2](), [cmake/config/abslConfig.cmake.in:1-2]()`.
* **Profiling (`Tracy.cmake`)**: Integrates the Tracy profiler using `FetchContent` to pull v0.13.1 `[cmake/Tracy.cmake:1-15]()`. It forces lightweight client settings (`TRACY_ENABLE`, `TRACY_ON_DEMAND`, `TRACY_NO_FRAME_IMAGE`) to minimize performance overhead during expression simplification benchmarking `[cmake/Tracy.cmake:10-14]()`.

Sources: `[cmake/Tracy.cmake:1-15](), [cmake/config/hwyConfig.cmake.in:1-2]()`

---

## The `cobra-core` Library Target

The core expression representation, worklist orchestrator, decomposition engine, and simplification passes are compiled into a static library via `lib/core/CMakeLists.txt` `[lib/core/CMakeLists.txt:1-2]()`.

The target `cobra-core` is compiled with position-independent code enabled (`POSITION_INDEPENDENT_CODE ON`) and includes a broad list of source modules covering AST nodes (`Expr.cpp`), signature evaluation (`SignatureVector.cpp`, `SignatureEval.cpp`), pattern matching (`PatternMatcher.cpp`), semilinear normalization (`SemilinearNormalizer.cpp`), template decomposition (`TemplateDecomposer.cpp`), and orchestrator scheduling (`Orchestrator.cpp`) `[lib/core/CMakeLists.txt:2-59]()`.

It links publicly against Abseil's hash maps (`absl::flat_hash_map`) and privately against Google Highway (`hwy::hwy`) for SIMD acceleration `[lib/core/CMakeLists.txt:66-68]()`.

```mermaid
graph TD
    subgraph "lib/core/CMakeLists.txt"
        CC["cobra-core (STATIC)"] --> EXPR["Expr.cpp / CompiledExpr.cpp"]
        CC --> ORCH["Orchestrator.cpp / Simplifier.cpp"]
        CC --> SIMD["TemplateDecomposer.cpp"]
    end
    
    CC --> ABSL["absl::flat_hash_map (PUBLIC)"]
    CC --> HWY["hwy::hwy (PRIVATE)"]

    style CC fill:#fff,stroke:#333,stroke-width:2px
    style ABSL fill:#fff,stroke:#333,stroke-width:2px
    style HWY fill:#fff,stroke:#333,stroke-width:2px
```

Sources: `[lib/core/CMakeLists.txt:1-68]()`

---

## GitHub Actions CI Workflow and Lint Hooks

Continuous integration is managed through `.github/workflows/ci.yml` and enforced locally via `prek.toml`.

### CI Workflow Pipeline (`ci.yml`)
The GitHub Actions workflow defines two primary jobs: `build` (matrix-based) and `lint` `[.github/workflows/ci.yml:17-114]().`
1. **Matrix Strategy**: Runs across `Linux GCC` (`gcc-14`, `ubuntu-24.04`), `Linux Clang` (`clang-22`, `ubuntu-24.04`), and `macOS` (`macos-15`) `[.github/workflows/ci.yml:19-38]()`.
2. **Dependency Cache**: Caches built dependencies under `build-deps/install` keyed against hashes of `dependencies/*.cmake` `[.github/workflows/ci.yml:77-83]()`.
3. **Superbuild & Build**: Configures and compiles third-party dependencies with Ninja, followed by configuring and building the main CoBRA project with `-DCOBRA_BUILD_TESTS=ON` and `-DCOBRA_BUILD_LLVM_PASS=ON` `[.github/workflows/ci.yml:84-106]()`.
4. **Test Execution**: Executes `ctest` while omitting heavy dataset benchmarks in standard CI runs for execution speed `[.github/workflows/ci.yml:108-110]()`.
5. **Lint Job**: Runs `clang-format-22` across all source and header files in `include`, `lib`, and `tools` with `--dry-run --Werror` `[.github/workflows/ci.yml:126-129]()`.

```mermaid
graph TD
    Start["Push or PR Event"] --> Matrix["Matrix: Linux GCC, Linux Clang, macOS"]
    Matrix --> Cache["Restore/Save Cache (build-deps/install)"]
    Cache --> BuildDeps["Build Dependencies (CMake + Ninja)"]
    BuildDeps --> BuildCobra["Build CoBRA Core & CLI"]
    BuildCobra --> CTest["Run Unit Tests via ctest"]
    
    Start --> LintJob["Lint Job (Ubuntu 24.04)"]
    LintJob --> ClangFormat["clang-format-22 --dry-run --Werror"]

    style Start fill:#fff,stroke:#333,stroke-width:2px
    style Matrix fill:#fff,stroke:#333,stroke-width:2px
    style BuildDeps fill:#fff,stroke:#333,stroke-width:2px
    style CTest fill:#fff,stroke:#333,stroke-width:2px
    style ClangFormat fill:#fff,stroke:#333,stroke-width:2px
```

### Local Linting Hooks (`prek.toml`)
The repository includes a configuration file for `prek` (a git hook framework) which enforces trailing whitespace removal, end-of-file formatting, merge conflict checks, `clang-format` style checks on C/C++ files, and spelling verification via `codespell` `[prek.toml:1-28]()`.

Sources: `[.github/workflows/ci.yml:1-129](), [prek.toml:1-28]()`

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/Orchestrator.cpp](lib/core/Orchestrator.cpp)
- [lib/core/Orchestrator.h](lib/core/Orchestrator.h)
- [lib/core/OrchestratorPasses.cpp](lib/core/OrchestratorPasses.cpp)
- [lib/core/VerifyCandidate.cpp](lib/core/VerifyCandidate.cpp)
- [test/core/test_orchestrator_telemetry.cpp](test/core/test_orchestrator_telemetry.cpp)
- [test/core/test_orchestrator_types.cpp](test/core/test_orchestrator_types.cpp)
- [test/core/test_residual_solver_passes.cpp](test/core/test_residual_solver_passes.cpp)

</details>



The CoBRA architecture is built around a non-linear, worklist-based orchestration system that treats Mixed Boolean-Arithmetic (MBA) simplification as a state-space search problem. Unlike traditional compilers that use fixed pass pipelines, CoBRA dynamically schedules passes based on the evolving state of an expression, allowing for multi-technique racing and complex recursive decompositions.

### System Overview

The system consists of four major components:
1. **The Orchestrator**: Manages the `Worklist` and coordinates the execution of passes (`cobra::Orchestrator`) [lib/core/Orchestrator.cpp]().
2. **The Pass Registry**: A collection of specialized transformation and analysis passes retrieved via `cobra::GetPassRegistry()` [lib/core/OrchestratorPasses.h]().
3. **WorkItem State Machine**: Represents the current stage of a subproblem via `cobra::StateKind` and `cobra::StateData` (`AstPayload`, `SignatureStatePayload`, `RemainderStatePayload`, etc.) [lib/core/Orchestrator.h]().
4. **Competition Groups**: A mechanism for managing parallel simplification attempts (`cobra::CompetitionGroup`) where the first successful result wins.

### High-Level Component Interaction

The following diagram illustrates how an input expression moves through the core system entities, mapping natural language concepts to code symbols.

**System Entity Flow**
```mermaid
graph TD
    Input["Input Expr"] --> Simplify["cobra::Simplify() [cobra/core/Simplifier.h]"]
    Simplify --> Orch["cobra::Orchestrator [lib/core/Orchestrator.cpp]"]
    
    subgraph "Execution Loop"
        Orch --> WL["cobra::Worklist [lib/core/Orchestrator.h]"]
        WL -- "Pop()" --> Item["cobra::WorkItem [lib/core/Orchestrator.h]"]
        Item --> Scheduler["cobra::SelectNextPass() [lib/core/Orchestrator.cpp]"]
        Scheduler -- "PassId" --> Registry["cobra::GetPassRegistry() [lib/core/OrchestratorPasses.h]"]
        Registry -- "Execute" --> PassFn["cobra::PassFn [lib/core/OrchestratorPasses.h]"]
        PassFn -- "PassResult" --> Dispatcher["cobra::HandlePassResult() [lib/core/Orchestrator.cpp]"]
        Dispatcher -- "Push New Items" --> WL
    end

    Dispatcher -- "Success" --> Best["cobra::CandidatePayload"]
    Best --> Output["Simplified Expr"]
```
Sources: [lib/core/Orchestrator.cpp:20-49](), [lib/core/Orchestrator.h:28-40](), [lib/core/OrchestratorPasses.h:14-61]()

---

### WorkItem State Machine

The `cobra::WorkItem` is the primary unit of work. It carries a `payload` (`cobra::StateData`, a `std::variant` of state types) and metadata that tracks history and depth [lib/core/Orchestrator.h:194-198](). The `cobra::StateKind` of the payload determines which passes are applicable [lib/core/Orchestrator.h:28-40]().

| StateKind | Payload Type | Description |
| :--- | :--- | :--- |
| `kFoldedAst` | `cobra::AstPayload` | The standard AST representation, often after initial simplification. |
| `kSignatureState` | `cobra::SignatureStatePayload` | A subproblem defined by its boolean signature vector. |
| `kRemainderState` | `cobra::RemainderStatePayload` | The leftover part of an expression after a core has been extracted. |
| `kSemilinearNormalizedIr` | `cobra::NormalizedSemilinearPayload` | A specialized IR for expressions composed of weighted bitwise atoms. |
| `kCandidateExpr` | `cobra::CandidatePayload` | A potential final solution awaiting cost comparison and verification. |

For details on state transitions and scheduling logic, see **[Orchestrator and Worklist Scheduler](#2.1)**.

Sources: [lib/core/Orchestrator.h:28-40](), [lib/core/Orchestrator.h:76-192](), [lib/core/Orchestrator.cpp:25-54]()

---

### Pass Registry and Dispatch

All simplification logic is encapsulated in passes identified by `cobra::PassId` [lib/core/OrchestratorPasses.h](). Each pass is described by a `cobra::PassDescriptor` which includes an `ApplicabilityFn` (to check if the pass should run on a `WorkItem`) and a `PassFn` (the execution logic) [lib/core/OrchestratorPasses.h]().

**Pass Family Architecture**
```mermaid
graph LR
    subgraph "Pass Registry [cobra::GetPassRegistry]"
        P1["AST Family (cobra::PassId::kClassifyAst)"]
        P2["Signature Family (cobra::PassId::kSignatureAnf)"]
        P3["Decomposition Family (cobra::PassId::kExtractPolyCore)"]
        P4["Semilinear Family (cobra::PassId::kSemilinearRewrite)"]
        P5["Lifting Family (cobra::PassId::kLiftArithmeticAtoms)"]
    end

    WorkItem -- "cobra::StateKind" --> ApplicabilityCheck["ApplicabilityFn"]
    ApplicabilityCheck -- "True" --> Run["PassFn"]
    Run -- "Returns" --> PassResult["cobra::PassResult [lib/core/Orchestrator.h]"]
```
For a complete list of passes and their dependencies, see **[Pass Registry and Pass Descriptors](#2.2)**.

Sources: [lib/core/OrchestratorPasses.h:14-61](), [lib/core/OrchestratorPasses.cpp:125-150]()

---

### Competition and Continuations

CoBRA launches multiple competing strategies for the same subproblem (e.g., trying both `cobra::PassId::kSignatureAnf` and `cobra::PassId::kSignatureCobCandidate`) using `cobra::CompetitionGroup` [lib/core/CompetitionGroup.h](). 

When a subproblem is solved, the system uses `cobra::ContinuationData` variants to recombine the result into the parent expression [lib/core/ContinuationTypes.h]().

*   **`cobra::CompetitionGroup`**: Tracks handles to pending work; resolves when a candidate is submitted or all paths fail.
*   **Continuations**: Objects like `cobra::BitwiseComposeCont` or `cobra::LiftedSubstituteCont` that act as callbacks for the orchestrator to rebuild expressions across worklist boundaries [lib/core/ContinuationTypes.h]().

For details on racing and joins, see **[Competition Groups and Continuations](#2.3)**.

Sources: [lib/core/CompetitionGroup.h](), [lib/core/ContinuationTypes.h:27-109](), [lib/core/Orchestrator.h:189-192]()

---

### Expression Representation and Cost

The fundamental data structure is the `cobra::Expr` AST [cobra/core/Expr.h](). Simplification is driven by the `cobra::ExprCost` metric, which prioritizes expressions with smaller sizes and fewer non-linear multiplications.

*   **`cobra::Expr`**: A recursive AST node structure with kinds like `kAdd`, `kMul`, `kAnd`, etc. [cobra/core/Expr.h]()
*   **`cobra::ExprCost`**: A weighted metric vector used by `cobra::IsBetter` to decide if a new candidate is an improvement [lib/core/Orchestrator.h:108]().
*   **`cobra::Evaluator`**: A component used to compute signatures and verify results by executing the AST against input vectors [cobra/core/SignatureEval.h]().

For details on AST nodes and the cost model, see **[Expression Representation (Expr, ExprCost, Evaluator)](#2.4)**.

Sources: [cobra/core/Expr.h](), [lib/core/Orchestrator.h:104-111](), [cobra/core/SignatureEval.h]()

---

### Diagnostics and Contracts

Every pass execution returns a `cobra::Result<cobra::PassResult>`. If a pass fails or is blocked, it provides a `cobra::PassOutcome` containing a diagnostic `cause_chain` (`cobra::ReasonFrame`) [lib/core/Orchestrator.h:217-230](). This diagnostic information is crucial for the orchestrator to decide whether to backtrack or try a different priority band in the worklist.

For details on failure propagation and diagnostics, see **[Pass Contracts and Diagnostic Framework](#2.5)**.

Sources: [lib/core/Orchestrator.h:217-230](), [lib/core/OrchestratorPasses.h]()

---

# Page: Orchestrator and Worklist Scheduler

# Orchestrator and Worklist Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/Simplifier.h](include/cobra/core/Simplifier.h)
- [lib/core/Orchestrator.cpp](lib/core/Orchestrator.cpp)
- [lib/core/Orchestrator.h](lib/core/Orchestrator.h)
- [lib/core/Simplifier.cpp](lib/core/Simplifier.cpp)
- [lib/core/SimplifierInternal.h](lib/core/SimplifierInternal.h)
- [test/core/test_decomposition_engine.cpp](test/core/test_decomposition_engine.cpp)
- [test/core/test_orchestrator_telemetry.cpp](test/core/test_orchestrator_telemetry.cpp)
- [test/core/test_orchestrator_types.cpp](test/core/test_orchestrator_types.cpp)
- [test/verify/test_qsynth_diagnostic.cpp](test/verify/test_qsynth_diagnostic.cpp)

</details>



The Orchestrator is the central control engine of CoBRA, responsible for managing the lifecycle of expression simplification tasks. It treats expression simplification as a graph exploration problem, where a worklist of `WorkItem` objects is transformed by a series of passes until a verified candidate is found or the search budget is exhausted [lib/core/Orchestrator.cpp:1-5]().

Sources: [lib/core/Orchestrator.cpp:1-5]()

## Simplify() Entrypoint

The primary entrypoint for the simplification process is the `Simplify()` function [include/cobra/core/Simplifier.h:26-29](). It initializes the `OrchestratorContext`, seeds the initial worklist with the input expression, and executes the main scheduling loop [lib/core/Orchestrator.cpp:1-20]().

### Seeding and Initial Lowering
Before the main scheduling loop begins, the input expression undergoes initial AST processing passes:
1. **`LowerNotOverArith`**: Normalizes `~e` into `-e + (2^w - 1)` to expose underlying arithmetic structure [lib/core/Simplifier.cpp:58-73]().
2. **`ClassifyAst`**: Performs structural analysis to compute `StructuralFlag` bits and determine the `SemanticClass` (Linear, Semilinear, Polynomial, or NonPolynomial).

Sources: [lib/core/Simplifier.cpp:58-73](), [lib/core/Orchestrator.cpp:1-20]()

## WorkItem Lifecycle and StateKind

A `WorkItem` represents a specific state of an expression during simplification. It carries a `payload` represented as a `StateData` variant, telemetry metadata, and tracking fields for the scheduler [lib/core/Orchestrator.h:194-198]().

### State Transitions
Expressions transition between 11 discrete `StateKind` values as they are processed by different technique families, mapped via `GetStateKind()` [lib/core/Orchestrator.cpp:25-54]():

| State Kind | Description |
| :--- | :--- |
| `kFoldedAst` | The entry state; expression AST after constant folding [lib/core/Orchestrator.h:29](). |
| `kSignatureState` | Boolean-point evaluation vector; entry for signature techniques [lib/core/Orchestrator.h:30](). |
| `kSignatureCoeffState` | Signature augmented with Change-of-Basis coefficients [lib/core/Orchestrator.h:31](). |
| `kCoreCandidate` | A polynomial core extracted by a decomposition pass [lib/core/Orchestrator.h:32](). |
| `kRemainderState` | The residual `r(x) = f(x) - core(x)` after core extraction [lib/core/Orchestrator.h:33](). |
| `kSemilinearNormalizedIr` | Normalized weighted bitwise-atom IR [lib/core/Orchestrator.h:34](). |
| `kSemilinearCheckedIr` | Checked semilinear intermediate representation [lib/core/Orchestrator.h:35](). |
| `kSemilinearRewrittenIr` | Rewritten semilinear intermediate representation [lib/core/Orchestrator.h:36](). |
| `kLiftedSkeleton` | An expression where subexpressions are replaced by virtual variables [lib/core/Orchestrator.h:37](). |
| `kCandidateExpr` | A potential solution awaiting final verification [lib/core/Orchestrator.h:38](). |
| `kCompetitionResolved` | State representing a resolved multi-technique competition group [lib/core/Orchestrator.h:39](). |

### WorkItem Metadata and Tracking Fields
Each item tracks its derivation history and execution constraints:
* **`attempted_mask`**: A bitmask of `PassId` values already attempted on this specific item [test/core/test_orchestrator_types.cpp:44-52]().
* **`depth`**: The number of derivation steps from the original input [test/core/test_orchestrator_types.cpp:42]().
* **`rewrite_gen`**: Tracks structural transform generations to prevent infinite rewrite loops [test/core/test_orchestrator_types.cpp:43]().

Sources: [lib/core/Orchestrator.cpp:25-54](), [lib/core/Orchestrator.h:28-40](), [test/core/test_orchestrator_types.cpp:39-52]()

## Scheduling Logic (SelectNextPass) and Priority Banding

The scheduling logic selects the next applicable pass for a `WorkItem` by evaluating priority bands and filtering out passes that have already been run or are blocked by dependencies.

### Priority Banding
Passes are organized into priority bands within the pass registry. The scheduler iterates through these bands to ensure fast solvers and lightweight normalizations execute before expensive search-based techniques:
1. **High Priority**: Fast analysis and signature pattern matching passes.
2. **Medium Priority**: Standard decomposition and atom lifting passes.
3. **Low Priority**: Expensive search-based techniques (e.g., template decomposition) and structural rewrites.

### Deduplication and Caching
To avoid redundant exploration of isomorphic states, the Orchestrator employs two deduplication layers:
* **`StateFingerprint`**: Computed via `ComputeFingerprint()`, generating a hash over the payload kind, bitwidth, provenance, and payload-specific hash data [lib/core/Orchestrator.cpp:56-144](). Note that `attempted_mask` is deliberately excluded so that items with identical payloads but different attempt histories share cache entries [test/core/test_orchestrator_types.cpp:54-66]().
* **`PassAttemptCache`**: A global cache within the orchestrator context that records which `PassId` has been executed against a given `StateFingerprint` [test/core/test_orchestrator_types.cpp:187-195]().

Sources: [lib/core/Orchestrator.cpp:56-144](), [test/core/test_orchestrator_types.cpp:54-66](), [test/core/test_orchestrator_types.cpp:187-195]()

## Orchestrator Data Flow

This diagram illustrates how the `Worklist`, `SelectNextPass`, and the `PassAttemptCache` interact during the orchestration loop, referencing specific code symbols.

### Orchestrator Control Loop Data Flow
```mermaid
graph TD
    subgraph "OrchestratorContext"
        PAC["PassAttemptCache"]
        WL["Worklist"]
    end

    subgraph "Execution Loop"
        START["Simplify()"] --> SEED["Seed Worklist with kFoldedAst"]
        SEED --> LOOP{"Worklist Empty?"}
        LOOP -- "No" --> POP["Worklist::Pop()"]
        POP --> FINGERPRINT["ComputeFingerprint()"]
        FINGERPRINT --> SELECT["SelectNextPass()"]
        SELECT -- "Pass Found" --> CHECK_CACHE["PassAttemptCache::HasAttempted()"]
        CHECK_CACHE -- "Not Attempted" --> EXEC["Execute PassFn()"]
        CHECK_CACHE -- "Already Attempted" --> LOOP
        SELECT -- "No Pass" --> LOOP
        EXEC --> DISP{"PassDecision / ItemDisposition"}
        DISP -- "kAdvance / kSolvedCandidate" --> PUSH["Worklist::Push()"]
        PUSH --> RECORD["PassAttemptCache::Record()"]
        RECORD --> LOOP
        DISP -- "kNoProgress / kBlocked" --> LOOP
        LOOP -- "Yes" --> END["Return SimplifyOutcome"]
    end
```
Sources: [lib/core/Orchestrator.cpp:1-150](), [test/core/test_orchestrator_types.cpp:147-195]()

## Expansion and Resource Limits

The Orchestrator enforces strict resource limits via `OrchestratorPolicy` to guarantee termination:
* **`max_expansions`**: Total allowed successful pass executions (default 1024) [test/core/test_orchestrator_types.cpp:86-89]().
* **`max_rewrite_gen`**: Limits structural rewrite generations to prevent combinatorial explosions (default 3) [test/core/test_orchestrator_types.cpp:86-89]().
* **`max_candidates`**: Limits active solution candidates in the worklist (default 8) [test/core/test_orchestrator_types.cpp:86-89]().

### Worklist Ordering (`Worklist::Pop`)
The priority queue orders work items to favor solution verification and shallower derivations:
1. **StateKind Priority**: `kCandidateExpr` items are popped first to prioritize verification [test/core/test_orchestrator_types.cpp:147-156]().
2. **Depth Priority**: Shallower items are prioritized over deep derivations [test/core/test_orchestrator_types.cpp:158-169]().

Sources: [test/core/test_orchestrator_types.cpp:86-91](), [test/core/test_orchestrator_types.cpp:147-183]()

## State and Pass Association

This diagram bridges the high-level state representation to the underlying code entities responsible for executing state transitions.

### Code Entity State Map
```mermaid
graph LR
    subgraph "State Payload Types"
        FA["AstPayload (kFoldedAst)"]
        SS["SignatureStatePayload (kSignatureState)"]
        RS["RemainderStatePayload (kRemainderState)"]
        CP["CandidatePayload (kCandidateExpr)"]
    end

    subgraph "Pass Functions & Registries"
        BS["kBuildSignatureState"]
        EP["kExtractProductCore"]
        RG["kResidualGhost"]
        VC["kVerifyCandidate"]
    end

    FA -- "SelectNextPass" --> BS
    BS -- "kAdvance" --> SS
    FA -- "SelectNextPass" --> EP
    EP -- "kAdvance" --> RS
    RS -- "SelectNextPass" --> RG
    RG -- "kSolvedCandidate" --> CP
    CP -- "SelectNextPass" --> VC
```
Sources: [lib/core/Orchestrator.h:28-40](), [lib/core/Orchestrator.cpp:25-54]()

---

# Page: Pass Registry and Pass Descriptors

# Pass Registry and Pass Descriptors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/ContinuationTypes.h](lib/core/ContinuationTypes.h)
- [lib/core/OrchestratorPasses.cpp](lib/core/OrchestratorPasses.cpp)
- [lib/core/OrchestratorPasses.h](lib/core/OrchestratorPasses.h)
- [lib/core/SignaturePasses.cpp](lib/core/SignaturePasses.cpp)
- [lib/core/SignaturePasses.h](lib/core/SignaturePasses.h)
- [lib/core/VerifyCandidate.cpp](lib/core/VerifyCandidate.cpp)
- [test/core/test_residual_solver_passes.cpp](test/core/test_residual_solver_passes.cpp)
- [test/core/test_signature_passes.cpp](test/core/test_signature_passes.cpp)

</details>



This page documents the centralized pass registry returned by `GetPassRegistry()`, the structure of `PassDescriptor`, DAG-aware prerequisite dependencies, and the `PassId` enumeration covering all pass families in CoBRA.

### Pass Registry Overview

The CoBRA orchestrator utilizes a centralized registry of transformation and analysis passes to simplify Mixed Boolean-Arithmetic (MBA) expressions. Each pass is defined by a `PassDescriptor` that specifies its execution logic, applicability constraints, and the specific pipeline state it operates upon [lib/core/OrchestratorPasses.h:112-120](). The registry is returned as a static collection via `GetPassRegistry()` [lib/core/OrchestratorPasses.h:125-125]().

#### PassId Enumeration
Every pass in the system is uniquely identified by the `PassId` enumeration [lib/core/OrchestratorPasses.h:14-61](). The enumeration is constrained to fit within a 64-bit integer to support bitmask tracking via `attempted_mask` [lib/core/OrchestratorPasses.h:63-66]().

*   **AST Processing:** `kLowerNotOverArith`, `kClassifyAst`, `kOperandSimplify`, `kProductIdentityCollapse`, `kXorLowering` [lib/core/OrchestratorPasses.h:15-17,51-53]()
*   **Semilinear Passes:** `kSemilinearNormalize`, `kSemilinearCheck`, `kSemilinearRewrite`, `kSemilinearReconstruct` [lib/core/OrchestratorPasses.h:19-22]()
*   **Decomposition Extractors & Solvers:** `kExtractProductCore` through `kResidualTemplate` [lib/core/OrchestratorPasses.h:24-38]()
*   **Signature Techniques:** `kSignaturePatternMatch`, `kSignatureAnf`, `kPrepareCoeffModel`, `kSignatureCobCandidate`, `kSignatureSingletonPolyRecovery`, `kSignatureMultivarPolyRecovery`, `kSignatureBitwiseDecompose`, `kSignatureHybridDecompose` [lib/core/OrchestratorPasses.h:42-49]()
*   **Lifting Passes:** `kLiftArithmeticAtoms`, `kLiftRepeatedSubexpressions`, `kPrepareLiftedOuterSolve` [lib/core/OrchestratorPasses.h:56-58]()

Sources: [lib/core/OrchestratorPasses.h:14-66]()

### Pass Descriptors and Contracts

The `PassDescriptor` structure encapsulates static metadata for each pass, enabling the orchestrator to dynamically query applicability and dispatch execution [lib/core/OrchestratorPasses.h:112-120]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `PassId` | Unique identifier for the pass [lib/core/OrchestratorPasses.h:114-114](). |
| `consumes` | `StateKind` | The specific `WorkItem` state this pass is designed to process [lib/core/OrchestratorPasses.h:115-115](). |
| `tag` | `PassTag` | Broad category: `kAnalysis`, `kRewrite`, `kSolver`, or `kVerifier` [lib/core/OrchestratorPasses.h:94-100,116-116](). |
| `applicable` | `ApplicabilityFn` | Predicate function `bool (*)(const WorkItem &, const OrchestratorContext &)` [lib/core/OrchestratorPasses.h:105-105,117-117](). |
| `run` | `PassFn` | Execution logic returning `Result<PassResult>` [lib/core/OrchestratorPasses.h:106-106,118-118](). |

Sources: [lib/core/OrchestratorPasses.h:94-120]()

### DAG-Aware Prerequisite Dependencies

Passes are organized into DAG-aware sequences where one pass prepares the state for subsequent transformations. This is managed through `StateKind` transitions and explicit applicability checks. For example, decomposition extractors consume structural AST nodes, produce core candidates, and route remainders to residual solvers [lib/core/OrchestratorPasses.h:24-38]().

Decomposition Pass Coordination:
```mermaid
graph TD
    A["kExtractProductCore"] --> B["CoreFound"]
    C["kExtractPolyCoreD2"] --> B
    D["kExtractTemplateCore"] --> B
    B --> E["kPrepareRemainderFromCore"]
    E --> F["ResidualSolvers"]
    F --> G["kResidualSupported"]
    F --> H["kResidualGhost"]
    F --> I["kResidualTemplate"]
    G & H & I --> J["kResolveCompetition"]
```
Sources: [lib/core/OrchestratorPasses.h:24-40](), [lib/core/OrchestratorPasses.cpp:1374]()

### Technical Implementation

The pass registry bridges high-level semantic categories to concrete function pointers and data structures within `lib/core/OrchestratorPasses.cpp` and header definitions.

Pass Registry & Execution Mapping:
```mermaid
graph LR
    Sub1["GetPassRegistry"] --> PVec["vector_PassDescriptor"]
    PVec --> PDesc["PassDescriptor"]
    PDesc --> PFn["PassFn_RunClassifyAst"]
    PDesc --> AppFn["ApplicabilityFn"]
    PFn --> PRes["Result_PassResult"]
    PRes --> WI["WorkItem"]
```
Sources: [lib/core/OrchestratorPasses.h:105-125](), [lib/core/OrchestratorPasses.cpp:1374]()

---

# Page: Competition Groups and Continuations

# Competition Groups and Continuations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [dependencies/highway.cmake](dependencies/highway.cmake)
- [lib/core/CompetitionGroup.cpp](lib/core/CompetitionGroup.cpp)
- [lib/core/CompetitionGroup.h](lib/core/CompetitionGroup.h)
- [lib/core/ContinuationTypes.h](lib/core/ContinuationTypes.h)
- [lib/core/JoinState.cpp](lib/core/JoinState.cpp)
- [lib/core/JoinState.h](lib/core/JoinState.h)
- [lib/core/OrchestratorPasses.h](lib/core/OrchestratorPasses.h)
- [lib/core/SignaturePasses.cpp](lib/core/SignaturePasses.cpp)
- [lib/core/SignaturePasses.h](lib/core/SignaturePasses.h)
- [test/core/test_competition_group.cpp](test/core/test_competition_group.cpp)
- [test/core/test_signature_checker.cpp](test/core/test_signature_checker.cpp)
- [test/core/test_signature_passes.cpp](test/core/test_signature_passes.cpp)

</details>



The CoBRA orchestrator employs a racing mechanism to handle multi-technique simplification. When an expression is branched into multiple sub-problems or subjected to competing simplification strategies, the system uses **Competition Groups** to track progress and **Continuations** to define how results should be recombined once a winning candidate is determined.

---

## Competition Groups

A `CompetitionGroup` manages a set of concurrent attempts to simplify a specific expression or sub-expression [lib/core/CompetitionGroup.h:34-41](). It tracks active execution handles (`open_handles`) and maintains the best `CandidateRecord` found across competing techniques.

### Lifecycle Management Functions

- `CreateGroup`: Allocates a new `CompetitionGroup` in `OrchestratorContext::competition_groups`, initializing `open_handles` to `1` and optionally storing a `baseline_cost` [lib/core/CompetitionGroup.cpp:8-18]().
- `AcquireHandle`: Increments `open_handles` when a pass fans out into parallel sub-tasks [lib/core/CompetitionGroup.cpp:47-53]().
- `SubmitCandidate`: Evaluates a `CandidateRecord` against the group's baseline and current best using `IsBetter` [lib/core/CompetitionGroup.cpp:20-45](). If acceptable, it updates `CompetitionGroup::best`.
- `HasVerifiedCandidate`: Checks if the group already holds a verified candidate that satisfies a size threshold, allowing the orchestrator to short-circuit expensive downstream passes [lib/core/CompetitionGroup.cpp:55-64]().
- `ReleaseHandle`: Decrements `open_handles`. When the count reaches zero, it returns a `WorkItem` with `CompetitionResolvedPayload` to trigger finalization [lib/core/CompetitionGroup.cpp:66-87]().

**Competition Resolution Logic and Code Mapping**
```mermaid
graph TD
    subgraph "OrchestratorContext"
        groups_map["absl::flat_hash_map<GroupId, CompetitionGroup> competition_groups"]
    end

    subgraph "CompetitionGroup (lib/core/CompetitionGroup.h)"
        cg_handles["uint32_t open_handles"]
        cg_best["std::optional<CandidateRecord> best"]
        cg_baseline["std::optional<ExprCost> baseline_cost"]
    end

    Pass["PassFn (lib/core/OrchestratorPasses.h)"] -->|SubmitCandidate| groups_map
    groups_map -->|Lookup| cg_handles
    
    subgraph "SubmitCandidate (lib/core/CompetitionGroup.cpp)"
        CheckBaseline["IsBetter(record.cost, baseline_cost)"]
        CheckBest["IsBetter(record.cost, best->cost)"]
        UpdateBest["group.best.emplace(record)"]
    end

    CheckBaseline -->|Passes| CheckBest
    CheckBest -->|Passes| UpdateBest
    UpdateBest -->|Stores in| cg_best
```
Sources: [lib/core/CompetitionGroup.h:34-41](), [lib/core/CompetitionGroup.cpp:8-87](), [lib/core/OrchestratorPasses.h:106-106]()

---

## Continuations and Resolution

Continuations (`ContinuationData`) are variant structures stored within a competition group or work item context to resume simplification after fanned-out sub-problems conclude [lib/core/ContinuationTypes.h:107-109]().

### Continuation Variants

| Continuation Type | Purpose | Key Members |
| :--- | :--- | :--- |
| `BitwiseComposeCont` | Recombines results from `RunSignatureBitwiseDecompose` [lib/core/SignaturePasses.h:40-40](). | `var_k`, `gate`, `add_coeff`, `parent_group_id` [lib/core/ContinuationTypes.h:27-33]() |
| `HybridComposeCont` | Recombines results from `RunSignatureHybridDecompose` [lib/core/SignaturePasses.h:43-43](). | `var_k`, `op`, `parent_group_id`, `parent_eval` [lib/core/ContinuationTypes.h:41-46]() |
| `RemainderRecombineCont` | Merges a solved core expression with its residual remainder. | `prefix_expr`, `origin`, `remainder_eval`, `target_eval` [lib/core/ContinuationTypes.h:53-67]() |
| `OperandRewriteCont` | Synchronizes binary operator operand rewriting. | `join_id`, `role` (lhs or rhs) [lib/core/ContinuationTypes.h:69-74]() |
| `ProductCollapseCont` | Synchronizes product factor collapsing. | `join_id`, `role` (x or y) [lib/core/ContinuationTypes.h:76-81]() |
| `LiftedSubstituteCont` | Substitutes solved sub-expressions back into an arithmetic skeleton. | `bindings`, `outer_vars`, `original_eval` [lib/core/ContinuationTypes.h:97-105]() |

### The ResolveCompetition Pass

The `RunResolveCompetition` function (registered under `PassId::kResolveCompetition`) handles completed competition groups [lib/core/OrchestratorPasses.h:40-40](), [lib/core/SignaturePasses.h:21-21](). It extracts the winning candidate from the `CompetitionGroup`, validates it, and if a `continuation` is present, triggers the appropriate recombination handler to propagate the result to its parent context.

Sources: [lib/core/ContinuationTypes.h:27-109](), [lib/core/OrchestratorPasses.h:40-40](), [lib/core/SignaturePasses.h:21-21]()

---

## Multi-Operand Joins

For operations involving multiple operands (such as `kAdd` or `kMul`), CoBRA utilizes `JoinState` variants to synchronize branches [lib/core/JoinState.h:66-66]().

### Join Data Structures

- `OperandJoinState`: Manages binary operations, tracking `lhs_winner`, `rhs_winner`, completion flags, and the `full_ast` [lib/core/JoinState.h:18-41]().
- `ProductJoinState`: Manages multiplication product factor joins, tracking `x_winner`, `y_winner`, and target AST substitution data [lib/core/JoinState.h:43-64]().
- `CreateJoin`: Allocates a new join entry in the join tracking map [lib/core/JoinState.cpp:8-14]().
- `ReplaceByHash`: Recursively traverses an AST, replacing sub-trees matching a `target_hash` with simplified replacement expressions once both join operands resolve [lib/core/JoinState.cpp:16-34]().

**JoinState Synchronization and Replacement Mapping**
```mermaid
graph LR
    subgraph "JoinState Variant (lib/core/JoinState.h)"
        OJS["OperandJoinState"]
        PJS["ProductJoinState"]
    end

    subgraph "Join Fields"
        LHS["lhs_winner / rhs_winner"]
        AST["std::unique_ptr<Expr> full_ast"]
    end

    subgraph "JoinState (lib/core/JoinState.cpp)"
        RBH["ReplaceByHash(root, target_hash, replacement, replaced)"]
    end

    OJS -->|Both Resolved| LHS
    PJS -->|Both Resolved| LHS
    LHS -->|Triggers| RBH
    AST -->|Input Root| RBH
    RBH -->|Rebuilt AST| Final["CompetitionResolvedPayload"]
```
Sources: [lib/core/JoinState.h:18-66](), [lib/core/JoinState.cpp:8-34]()

---

## Summary of Implementation Files

- `lib/core/CompetitionGroup.h`: Defines `CompetitionGroup`, `CandidateRecord`, and group lifecycle APIs [lib/core/CompetitionGroup.h:1-75]().
- `lib/core/CompetitionGroup.cpp`: Implements `CreateGroup`, `SubmitCandidate`, `AcquireHandle`, `HasVerifiedCandidate`, and `ReleaseHandle` [lib/core/CompetitionGroup.cpp:1-89]().
- `lib/core/ContinuationTypes.h`: Defines continuation structures (`BitwiseComposeCont`, `HybridComposeCont`, `RemainderRecombineCont`, `LiftedSubstituteCont`) and `ContinuationData` [lib/core/ContinuationTypes.h:1-122]().
- `lib/core/JoinState.h`: Defines `OperandJoinState`, `ProductJoinState`, and the `JoinState` variant [lib/core/JoinState.h:1-81]().
- `lib/core/JoinState.cpp`: Implements `CreateJoin` and AST node splicing via `ReplaceByHash` [lib/core/JoinState.cpp:1-36]().

Sources: [lib/core/CompetitionGroup.h:1-75](), [lib/core/CompetitionGroup.cpp:1-89](), [lib/core/ContinuationTypes.h:1-122](), [lib/core/JoinState.h:1-81](), [lib/core/JoinState.cpp:1-36]()

---

# Page: Expression Representation (Expr, ExprCost, Evaluator)

# Expression Representation (Expr, ExprCost, Evaluator)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/AuxVarEliminator.h](include/cobra/core/AuxVarEliminator.h)
- [include/cobra/core/BitWidth.h](include/cobra/core/BitWidth.h)
- [include/cobra/core/CoefficientSplitter.h](include/cobra/core/CoefficientSplitter.h)
- [include/cobra/core/CompiledExpr.h](include/cobra/core/CompiledExpr.h)
- [include/cobra/core/Expr.h](include/cobra/core/Expr.h)
- [include/cobra/core/ExprCost.h](include/cobra/core/ExprCost.h)
- [include/cobra/core/ExprUtils.h](include/cobra/core/ExprUtils.h)
- [include/cobra/core/MathUtils.h](include/cobra/core/MathUtils.h)
- [include/cobra/core/MonomialKey.h](include/cobra/core/MonomialKey.h)
- [include/cobra/core/PolyIR.h](include/cobra/core/PolyIR.h)
- [include/cobra/core/SignatureChecker.h](include/cobra/core/SignatureChecker.h)
- [include/cobra/core/SignatureEval.h](include/cobra/core/SignatureEval.h)
- [lib/core/CompiledExpr.cpp](lib/core/CompiledExpr.cpp)
- [lib/core/Expr.cpp](lib/core/Expr.cpp)
- [lib/core/ExprCost.cpp](lib/core/ExprCost.cpp)
- [lib/core/ExprUtils.cpp](lib/core/ExprUtils.cpp)
- [test/bench/bench_mask_audit.cpp](test/bench/bench_mask_audit.cpp)
- [test/core/test_dynamic_mask.cpp](test/core/test_dynamic_mask.cpp)
- [test/core/test_expr_cost.cpp](test/core/test_expr_cost.cpp)
- [test/core/test_expr_parser.cpp](test/core/test_expr_parser.cpp)
- [test/core/test_math_utils.cpp](test/core/test_math_utils.cpp)
- [test/core/test_monomial_key.cpp](test/core/test_monomial_key.cpp)
- [tools/cobra-cli/ExprParser.cpp](tools/cobra-cli/ExprParser.cpp)

</details>



This page documents the core data structures used to represent, evaluate, and cost arithmetic expressions within CoBRA. The system transitions between a tree-based abstract syntax tree (`Expr`) for structural manipulation and a high-performance evaluation engine (`Evaluator` and `CompiledExpr`) for signature generation and verification. Additionally, this page covers modular arithmetic helpers (`BitWidth`, `MathUtils`) and manipulation utilities (`ExprUtils`).

Sources: [include/cobra/core/Expr.h:1-45](), [include/cobra/core/Evaluator.h:27-75](), [include/cobra/core/ExprUtils.h:1-78]()

---

## The Expr AST Node

The `Expr` class is the fundamental recursive data structure representing Mixed Boolean-Arithmetic (MBA) expressions. It supports standard arithmetic, bitwise, and logical operations.

### Expr Kind Enumeration
The `Kind` enum defines the operation performed by a node [include/cobra/core/Expr.h:1-20]().

| Kind | Description | Arity |
| :--- | :--- | :--- |
| `kConstant` | A 64-bit unsigned integer literal. | 0 |
| `kVariable` | An input variable identified by `var_index`. | 0 |
| `kAdd` | Modular addition. | 2 |
| `kMul` | Modular multiplication. | 2 |
| `kAnd` | Bitwise AND. | 2 |
| `kOr` | Bitwise OR. | 2 |
| `kXor` | Bitwise XOR. | 2 |
| `kNot` | Bitwise NOT (1s complement). | 1 |
| `kNeg` | Arithmetic negation (2s complement). | 1 |
| `kShr` | Logical shift right. | 1 (+ constant) |

### Structural Representation
Expressions are managed via `std::unique_ptr<Expr>` to enforce tree ownership. Nodes contain a `std::vector<std::unique_ptr<Expr>> children` for operands [include/cobra/core/Expr.h:25-30]().

Sources: [include/cobra/core/Expr.h:1-45](), [lib/core/Expr.cpp:1-183]()

---

## Cost Model: ExprCost and IsBetter Comparator

CoBRA uses a multi-dimensional cost model to determine if a transformation is beneficial. The `ExprCost` struct tracks three primary metrics [lib/core/ExprCost.cpp:9-84]():

1. **Weighted Size**: A sum of node weights (e.g., nonlinear multiplications carry higher weights).
2. **Nonlinear Mul Count**: The number of multiplications where both operands depend on variables (`lhs.has_var_dep && rhs.has_var_dep`).
3. **Max Depth**: The maximum height of the AST.

### The IsBetter Comparator
The `IsBetter(candidate, baseline)` function implements the decision logic for the orchestrator [lib/core/ExprCost.cpp:86-93](). A candidate is accepted if:
* Its `nonlinear_mul_count` is lower.
* If counts are equal, its `weighted_size` is lower.
* If sizes are equal, its `max_depth` is lower.

Additionally, `IsCostBlowup` guards against explosive AST growth by checking if a candidate exceeds absolute and relative thresholds [lib/core/ExprCost.cpp:95-103]().

Sources: [lib/core/ExprCost.cpp:9-105]()

---

## Execution Space: Evaluator and CompiledExpr

The `Evaluator` class provides a unified interface for executing expressions. It supports lambda-based execution and optimized stack-based bytecode evaluation via `CompiledExpr` [include/cobra/core/Evaluator.h:33-75]().

### Compilation and Bytecode Evaluation
`CompileExpr` transforms an `Expr` tree into a linear sequence of `EvalInstr` bytecode operations [lib/core/CompiledExpr.cpp:18-102](). During execution, `EvalCompiledExpr` runs the program on a pre-allocated stack (`std::vector<uint64_t>`), significantly reducing overhead during heavy signature sampling [lib/core/CompiledExpr.cpp:104-153]().

### Evaluator Lifecycle and Usage

```mermaid
graph TD
    subgraph "AST Space"
        E["Expr (Tree)"]
    end

    subgraph "Execution Space"
        CE["CompiledExpr Bytecode"]
        EV["Evaluator"]
        WS["EvaluatorWorkspace"]
    end

    subgraph "Output Space"
        SIG["Signature Vector"]
    end

    E -- "CompileExpr" --> CE
    CE -- "Evaluator::FromCompiled" --> EV
    EV -- "Invoke with Workspace" --> SIG
    WS -- "Pre-allocated Stack" --> EV
    
    style E stroke-dasharray: 5 5
    style SIG stroke-width:2px
```
Sources: [lib/core/CompiledExpr.cpp:18-153](), [include/cobra/core/Evaluator.h:27-160]()

---

## Modular Arithmetic and Bitwidth Utilities

CoBRA relies on precise bitwidth masking and modular arithmetic helpers defined in `BitWidth.h` and `MathUtils.h`.

### BitWidth Helpers
* `Bitmask(bitwidth)`: Returns `(1ULL << bitwidth) - 1` (or `UINT64_MAX` for `bitwidth >= 64`) [include/cobra/core/BitWidth.h:7-10]().
* `SignBitMask(bitwidth)`: Returns the sign bit mask `1ULL << (bitwidth - 1)` with underflow protection for `bitwidth == 0` [include/cobra/core/BitWidth.h:15-19]().
* Modular operations (`ModAdd`, `ModSub`, `ModMul`, `ModNeg`, `ModNot`, `ModShr`) ensure all intermediate values are correctly truncated to the active bitwidth [include/cobra/core/BitWidth.h:21-40]().

### MathUtils Helpers
* `TwosInFactorial(k)`: Computes the exponent of 2 dividing $k!$ using Legendre's formula (`k - popcount(k)`) [include/cobra/core/MathUtils.h:11-15]().
* `DegreeCap(bitwidth)`: Determines the degree cap $d$ such that the power of 2 dividing $d!$ meets or exceeds the bitwidth [include/cobra/core/MathUtils.h:17-23]().
* `OddPartFactorial(k, bitwidth)`: Computes the odd part of $k! \pmod{2^{\text{bitwidth}}}$ [include/cobra/core/MathUtils.h:28-37]().
* `ModInverseOdd(x, bits)`: Computes the modular inverse of an odd number modulo $2^{\text{bits}}$ via Newton/Hensel lifting [include/cobra/core/MathUtils.h:45-52]().
* `BuildStirlingSecondKind` and `BuildStirlingFirstKind`: Generate Stirling number tables modulo $2^{\text{bitwidth}}$ [include/cobra/core/MathUtils.h:57-87]().

Sources: [include/cobra/core/BitWidth.h:1-42](), [include/cobra/core/MathUtils.h:1-89]()

---

## ExprUtils Helpers

The `ExprUtils` library provides static analysis and transformation utilities for the AST [include/cobra/core/ExprUtils.h:1-78]().

### Variable Manipulation & Support
* `BuildVarSupport`: Maps a subset of variable names to their indices in a global list [lib/core/ExprUtils.cpp:14-25]().
* `RemapVarIndices`: Recursively updates all `kVariable` nodes in a tree using a provided index map [lib/core/ExprUtils.cpp:27-33]().
* `CollectVariables`: Appends the `var_index` of every `kVariable` node (pre-order traversal) [lib/core/ExprUtils.cpp:82-88]().

### Analysis and Folding
* `ExprStructurallyEqual`: Performs deep structural equality checking (kind, constant, variable index, and children order) [lib/core/ExprUtils.cpp:35-45]().
* `IsConstantSubtree`: Checks if an expression subtree contains only constants [lib/core/ExprUtils.cpp:67-73]().
* `EvalConstantExpr`: Evaluates a constant-only subtree for a given bitwidth [lib/core/ExprUtils.cpp:90-127]().
* `HasVarDep` / `HasNonleafBitwise`: Inspect variable dependencies and interior bitwise operations [lib/core/ExprUtils.cpp:129-144]().

### Finalization and Repair
* `CleanupFinalExpr`: Applies cosmetic cleanup, constant folding, negation refolding, and factor extraction before returning the final expression [include/cobra/core/ExprUtils.h:49-56]().
* `RepairProductShadow`: Replaces `AND(P, Q)` with `MUL(P, Q)` where valid under candidate shape rewrites [include/cobra/core/ExprUtils.h:65-76]().

Sources: [include/cobra/core/ExprUtils.h:1-78](), [lib/core/ExprUtils.cpp:1-174]()

---

## System Component Mapping

The following diagram illustrates how the AST structures (`Expr`), utilities (`ExprUtils`), and execution engines (`Evaluator`, `CompiledExpr`) relate within the codebase.

```mermaid
classDiagram
    class Expr {
        +Kind kind
        +uint64_t constant_val
        +uint32_t var_index
        +vector children
        +Variable(index)
        +Constant(val)
    }

    class Evaluator {
        +InputArity()
        +Remap(idx_map)
        +operator()(vals)
        -shared_ptr CompiledExpr
    }

    class ExprUtils {
        <<Utility>>
        +RemapVarIndices(expr, map)
        +BuildVarSupport(all, sub)
        +CleanupFinalExpr(expr, bw)
        +RepairProductShadow(expr)
    }

    class EvaluatorWorkspace {
        +vector remapped_inputs
        +vector stack
    }

    Expr ..> Evaluator : "Compiled via CompileExpr"
    Evaluator ..> EvaluatorWorkspace : "Uses for stack ops"
    ExprUtils ..> Expr : "Manipulates and rewrites"
```
Sources: [include/cobra/core/Expr.h:21-45](), [include/cobra/core/Evaluator.h:27-33](), [include/cobra/core/ExprUtils.h:1-78]()

---

# Page: Pass Contracts and Diagnostic Framework

# Pass Contracts and Diagnostic Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [include/cobra/core/PassContract.h](include/cobra/core/PassContract.h)
- [include/cobra/core/SimplifyOutcome.h](include/cobra/core/SimplifyOutcome.h)
- [lib/core/PassContract.cpp](lib/core/PassContract.cpp)
- [test/core/test_pass_contract.cpp](test/core/test_pass_contract.cpp)

</details>



The Pass Contracts and Diagnostic Framework provides a structured communication layer between the Orchestrator, individual simplification passes, and sub-solvers. It defines how data flows through the worklist, how failures are categorized, and how diagnostic information is preserved across complex transformation chains.

## Pass Outcome and Solver Results

CoBRA distinguishes between high-level **Pass Outcomes** (returned by passes to the Orchestrator) and low-level **Solver Results** (returned by internal engines like the Template Decomposer or PolyFit).

### OutcomeKind and PassOutcome
The `PassOutcome` class encapsulates the result of a simplification attempt. It uses `OutcomeKind` to signal the status of the transformation [include/cobra/core/PassContract.h:15-21]().

| Outcome Kind | Meaning |
| :--- | :--- |
| `kSuccess` | The pass successfully simplified the expression. |
| `kInapplicable` | The pass cannot run on this input (e.g., degree too high). |
| `kBlocked` | The pass could run, but a specific prerequisite or resource is missing. |
| `kPartial` | Part of the expression was solved, but a residual remains (e.g., decomposition). |
| `kVerifyFailed` | A candidate was produced but failed full-width verification. |

Sources: [include/cobra/core/PassContract.h:15-21](), [lib/core/PassContract.cpp:17-34]()

### SolverResult<T>
`SolverResult` is a monadic wrapper used by sub-solvers (e.g., `ExtractProductCore`). It allows returning a payload on success or a detailed `ReasonDetail` on failure without using exceptions [include/cobra/core/PassContract.h:84-140]().

Sources: [include/cobra/core/PassContract.h:84-140](), [test/core/test_pass_contract.cpp:9-45]()

## Diagnostic Framework: The Cause Chain

When a pass or solver fails, it populates a `ReasonDetail` structure. This structure supports a "cause chain" (diagnostic stack) that allows developers to trace a failure from a high-level pass down to a specific mathematical invariant violation.

### Diagnostic Entities

*   **ReasonCategory**: The broad nature of the failure (e.g., `kGuardFailed`, `kRepresentationGap`, `kSearchExhausted`) [include/cobra/core/PassContract.h:23-34]().
*   **ReasonDomain**: The subsystem where the failure occurred (e.g., `kDecomposition`, `kWeightedPolyFit`, `kLifting`) [include/cobra/core/PassContract.h:36-52]().
*   **ReasonCode**: A combination of category, domain, and a numeric subcode [include/cobra/core/PassContract.h:54-59]().
*   __ReasonFrame__: A single entry in the diagnostic stack containing a code, a human-readable message, and key-value metadata (`DiagField`) [include/cobra/core/PassContract.h:67-72]().
*   **ReasonDetail**: The complete diagnostic container, featuring a `top` frame and a vector of `causes` [include/cobra/core/PassContract.h:74-78]().

### Mapping Diagnostics to Code Space

The following diagram illustrates how diagnostic types relate to the operational logic of a pass failure.

**Diagnostic Data Flow**
```mermaid
graph TD
    subgraph "Logic Space"
        P["RunResidualGhost"] -- "1. Fails Invariant" --> L["GhostBasis Check"]
        L -- "2. Create Frame" --> F["ReasonFrame"]
    end

    subgraph "Code Entity Space (PassContract.h)"
        F --> RD["ReasonDetail"]
        RD --> |"top"| TF["ReasonFrame"]
        RD --> |"causes"| CF["std::vector<ReasonFrame>"]
        
        TF --> RC1["ReasonCode"]
        CF --> RC2["ReasonCode"]
        
        RC1 --> Cat1["ReasonCategory::kNoSolution"]
        RC1 --> Dom1["ReasonDomain::kGhostResidual"]
    end
```
Sources: [include/cobra/core/PassContract.h:23-78](), [lib/core/VerifyCandidate.cpp:23-29]()

## Failure Propagation and Verification

When a pass produces a candidate expression, it may be marked with a `VerificationState` [include/cobra/core/PassContract.h:159-163]().

1.  **kUnverified**: The candidate is mathematically plausible but needs checking.
2.  **kVerified**: The candidate has passed full-width random sampling or formal verification.
3.  **kRejected**: The candidate is known to be incorrect.

The `RunVerifyCandidate` pass specifically handles transitioning items from `kUnverified` to `kVerified` by calling `internal::VerifyInOriginalSpace` [lib/core/VerifyCandidate.cpp:32-34](). If verification fails, the orchestrator records the failure in the `ItemMetadata` and retains the original item to try other paths [lib/core/VerifyCandidate.cpp:61-69]().

Sources: [include/cobra/core/PassContract.h:159-163](), [lib/core/VerifyCandidate.cpp:7-70]()

## Selecting the 'Best Unsupported' Result

When the Orchestrator exhausts the worklist without finding a perfect simplification, it must report the "best" failed attempt for diagnostic purposes. This is handled via `UnsupportedRankBetter`.

### Ranking Criteria
The ranking determines which `WorkItem` reached the most "advanced" state before failing or being blocked.

| Criterion | Logic |
| :--- | :--- |
| **State Kind** | `CandidatePayload` is ranked higher than intermediate states (e.g., `AstPayload`) [test/core/test_orchestrator_types.cpp:130-137](). |
| **Depth** | Items at a greater search depth are considered more "advanced" [test/core/test_orchestrator_types.cpp:139-143](). |
| **Verification** | A candidate that failed verification is often more useful for forensics than one that was simply blocked by a cost gate. |

**Selection Logic Overview**
```mermaid
graph TD
    subgraph "Orchestrator Selection"
        A["UnsupportedCandidate A"]
        B["UnsupportedCandidate B"]
        
        A -- "Compare" --> URB["UnsupportedRankBetter(A, B)"]
        
        URB -- "Rule 1: Is Candidate?" --> C1{A.is_cand > B.is_cand?}
        C1 -- "Yes" --> RA["Rank A Better"]
        C1 -- "No" --> C2{A.depth > B.depth?}
        
        C2 -- "Yes" --> RA
        C2 -- "No" --> RB["Rank B Better"]
    end
```
Sources: [test/core/test_orchestrator_types.cpp:130-143](), [lib/core/Orchestrator.h:211-230]()

## WorkItem Metadata and Fingerprinting

To prevent infinite loops and redundant work, the framework uses `StateFingerprint`.

*   **Fingerprint Calculation**: The fingerprint is derived from the `StateKind`, the expression hash, and the variable support [lib/core/Orchestrator.cpp:51-55]().
*   **Deduplication**: The `PassAttemptCache` uses these fingerprints to ensure the same pass is never run twice on the same payload [test/core/test_orchestrator_types.cpp:187-194]().
*   **Attempt History**: `WorkItem` maintains an `attempted_mask` (a bitmask of `PassId`) to track which transformations have already been tried on a specific branch of the search tree [test/core/test_orchestrator_types.cpp:48-66]().

Sources: [lib/core/Orchestrator.cpp:51-140](), [test/core/test_orchestrator_types.cpp:54-66](), [test/core/test_orchestrator_types.cpp:187-194]()

---

# Page: Simplification Techniques

# Simplification Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/ast-processing.md](docs/methodology/ast-processing.md)
- [docs/methodology/decomposition.md](docs/methodology/decomposition.md)
- [docs/methodology/lifting.md](docs/methodology/lifting.md)
- [docs/methodology/orchestrator.md](docs/methodology/orchestrator.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



CoBRA simplifies Mixed Boolean-Arithmetic (MBA) expressions by treating deobfuscation as a state-space search problem. An input expression is transformed through a series of **State Kinds** by a worklist-based orchestrator (`Orchestrator.cpp`), which schedules 36 discrete passes across five major technique families. 

This page provides a high-level overview of CoBRA's simplification technique families. For deep technical details, implementations, and algorithmic descriptions, refer to the dedicated child pages linked throughout.

### Technique Orchestration and Code Mapping

The orchestrator manages the transition of expressions from their raw AST form into specialized intermediate representations (IRs) optimized for different mathematical properties.

| Technique Family | Entry State Kind | Primary Goal | Child Page Link |
|:---|:---|:---|:---|
| **AST Processing** | `kFoldedAst` | Structural normalization and preliminary rewrites. | See [AST Processing Passes](#3.1) |
| **Signature-Based** | `kSignatureState` | Boolean-domain analysis and Change-of-Basis reconstruction. | See [Signature-Based Techniques](#3.2) |
| **Semilinear** | `kSemilinearNormalizedIr` | Solving expressions with constant masks in bitwise ops. | See [Semilinear Techniques](#3.3) |
| **Decomposition** | `kCoreCandidate` | Extracting polynomial cores from mixed-product terms. | See [Decomposition Engine](#3.4) |
| **Lifting** | `kLiftedSkeleton` | Reducing complexity by abstracting subexpressions into variables. | See [Lifting Passes](#3.5) |

The following diagram bridges the high-level simplification states to CoBRA's core scheduling infrastructure and execution entrypoints:

**Pipeline State Machine & Execution Entrypoints**
```mermaid
graph TD
    Input["Input Expression"] --> Simplify["cobra::Simplify (Simplifier.cpp)"]
    Simplify --> Orchestrator["Orchestrator Worklist Scheduler (Orchestrator.cpp)"]
    
    Orchestrator --> kFoldedAst["kFoldedAst (AstPayload)"]
    
    kFoldedAst -->|kBuildSignatureState| kSignatureState["kSignatureState (SignatureStatePayload)"]
    kFoldedAst -->|kSemilinearNormalize| kSemilinear["kSemilinearNormalizedIr (NormalizedSemilinearPayload)"]
    kFoldedAst -->|kExtract*Core| kCore["kCoreCandidate (CoreCandidatePayload)"]
    kFoldedAst -->|kLift*| kLifted["kLiftedSkeleton (LiftedSkeletonPayload)"]
    
    kSignatureState --> kCandidate["kCandidateExpr (CandidatePayload)"]
    kSemilinear --> kCandidate
    kCore --> kRemainder["kRemainderState (RemainderStatePayload)"]
    kRemainder --> kCandidate
    kLifted --> kFoldedAst
    
    kCandidate --> Verify["Verification (FullWidthCheckEval / Z3Verifier)"]
    Verify --> Final["Simplified Expression"]
```
**Sources:** [docs/methodology/README.md:13-35](), [docs/methodology/orchestrator.md:20-35](), [tools/cobra-cli/main.cpp:103-110]()

---

### 3.1 AST Processing Passes

These passes operate on the `kFoldedAst` state (`AstPayload`). They perform structural analysis via `ClassifyAst` (`Classifier.cpp`) to determine which technique families are applicable by setting flags like `kSfHasMixedProduct` or `kSfHasBitwiseOverArith`. Key transformations include:
*   **NOT-over-Arithmetic Lowering:** Converting `~e` to `-e + (2^w - 1)` via `kLowerNotOverArith` to expose arithmetic structure.
*   **XOR Lowering:** Rewriting `x ^ y` as `x + y - 2 * (x & y)` via `kXorLowering` (`MixedProductRewriter.cpp`) to enable polynomial recovery.
*   **Operand Simplify:** Breaking down mixed products into independent sub-problems using `kOperandSimplify`.

For details, see [AST Processing Passes](#3.1).

**Sources:** [docs/methodology/ast-processing.md:1-5](), [lib/core/Classifier.cpp:27-56]()

---

### 3.2 Signature-Based Techniques

Signature techniques rely on the observation that linear MBA expressions over $n$ variables are determined by their values on the $2^n$ Boolean inputs (`kSignatureState`).
*   **Change of Basis (CoB):** Uses a butterfly transform (`CoeffInterpolator.cpp`) to recover AND-product coefficients (`kPrepareCoeffModel`).
*   **Algebraic Normal Form (ANF):** Computes a unique GF(2) polynomial representation (`AnfTransform.cpp`).
*   **Shannon Decomposition:** Splits complex Boolean functions into simpler cofactors (`BitwiseDecomposer.cpp`).

For details, see [Signature-Based Techniques](#3.2).

**Sources:** [docs/methodology/techniques.md:17-23](), [docs/methodology/techniques.md:82-88]()

---

### 3.3 Semilinear Techniques

Semilinear expressions contain constants inside bitwise operations (e.g., `(x & 0xFF) + y`), which prevents standard linear solving (`kSemilinearNormalizedIr`). This pipeline uses:
*   **Bit Partitioning:** Grouping bit positions that share the same constant mask behavior (`BitPartitioner.cpp`).
*   **Structure Recovery:** Reconstructing high-level bitwise operators (XOR, OR) from the bit-level IR (`SemilinearNormalizer.cpp`).
*   **Term Refinement:** Merging redundant atoms and reducing dead-bit masks.

For details, see [Semilinear Techniques](#3.3).

**Sources:** [docs/methodology/techniques.md:54-60](), [docs/methodology/techniques.md:120-125]()

---

### 3.4 Decomposition Engine

This family handles "Mixed Products" where bitwise subexpressions are multiplied together (`kCoreCandidate`). It uses an **Extract-Solve** architecture:
1.  **Core Extraction:** Identifies a polynomial core using AST structure, tensor-product forward differences, or template matching (`DecompositionEngine.cpp`).
2.  **Residual Solving:** Computes the remainder $R = Target - Core$ (`RemainderStatePayload`) and solves it using specialized "Ghost" solvers for Boolean-null residuals (`GhostResidualSolver.cpp`).

For details, see [Decomposition Engine](#3.4).

**Sources:** [docs/methodology/decomposition.md:1-5](), [docs/methodology/decomposition.md:18-21]()

---

### 3.5 Lifting Passes

Lifting reduces the problem dimension by replacing complex subexpressions with virtual variables (`kLiftedSkeleton`).
*   **Arithmetic Atom Lifting:** Replaces pure arithmetic subtrees under bitwise parents (`LiftingPasses.cpp`).
*   **Repeated Subexpression Lifting:** Identifies and abstracts identical subtrees to simplify the outer skeleton.
*   **Verification:** The solved skeleton is substituted back (`ResolveLiftedSubstitute` in `SignaturePasses.cpp`) and verified against the original variables at full bit-width.

For details, see [Lifting Passes](#3.5).

**Sources:** [docs/methodology/lifting.md:1-12](), [lib/core/LiftingPasses.cpp:17-45]()

---

### Technique-to-Code Mapping

The following diagram bridges natural language technique family descriptors to the specific C++ classes and source files that implement them in CoBRA's codebase.

**Code Entity Relationship Diagram**
Data structures and pass executors implementing technique families:
```mermaid
graph LR
    subgraph "AST Processing Space"
        ClassifyAst["ClassifyAst (Classifier.cpp)"]
        XorLowering["XorLowering (MixedProductRewriter.cpp)"]
    end

    subgraph "Signature Logic Space"
        CoB["CoeffInterpolator (CoeffInterpolator.cpp)"]
        ANF["AnfTransform (AnfTransform.cpp)"]
    end

    subgraph "Semilinear IR Space"
        SN["SemilinearNormalizer (SemilinearNormalizer.cpp)"]
        BP["BitPartitioner (BitPartitioner.cpp)"]
    end

    subgraph "Decomposition Space"
        DE["DecompositionEngine (DecompositionEngine.cpp)"]
        GS["GhostResidualSolver (GhostResidualSolver.cpp)"]
    end

    subgraph "Lifting Space"
        LP["LiftingPasses (LiftingPasses.cpp)"]
        RS["ResolveLiftedSubstitute (SignaturePasses.cpp)"]
    end

    kFoldedAst["StateKind::kFoldedAst"] --> ClassifyAst
    kSignatureState["StateKind::kSignatureState"] --> CoB
    kSemilinearNormalizedIr["StateKind::kSemilinearNormalizedIr"] --> SN
    kCoreCandidate["StateKind::kCoreCandidate"] --> DE
    kLiftedSkeleton["StateKind::kLiftedSkeleton"] --> LP
```
**Sources:** [docs/methodology/orchestrator.md:71-120](), [docs/methodology/techniques.md:1-150]()

---

# Page: AST Processing Passes

# AST Processing Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/ArithmeticLowering.cpp](lib/core/ArithmeticLowering.cpp)
- [lib/core/AuxVarEliminator.cpp](lib/core/AuxVarEliminator.cpp)
- [lib/core/BasisTransform.cpp](lib/core/BasisTransform.cpp)
- [lib/core/BitPartitioner.cpp](lib/core/BitPartitioner.cpp)
- [lib/core/LiftingPasses.cpp](lib/core/LiftingPasses.cpp)
- [lib/core/LiftingPasses.h](lib/core/LiftingPasses.h)
- [lib/core/MixedProductRewriter.cpp](lib/core/MixedProductRewriter.cpp)
- [lib/core/OrchestratorPasses.cpp](lib/core/OrchestratorPasses.cpp)
- [lib/core/SelfCheck.cpp](lib/core/SelfCheck.cpp)
- [lib/core/VerifyCandidate.cpp](lib/core/VerifyCandidate.cpp)
- [test/core/test_lifting_passes.cpp](test/core/test_lifting_passes.cpp)
- [test/core/test_residual_solver_passes.cpp](test/core/test_residual_solver_passes.cpp)

</details>



The AST processing pipeline in CoBRA represents the initial stage of simplification, operating directly on the expression tree before or during the transition to specialized intermediate representations. These passes focus on structural normalization, canonicalization of arithmetic and bitwise boundaries, variable support reduction, and the elimination of redundant variables. The primary objective is to reach the `kFoldedAst` state, where the AST is structurally canonicalized and ready for semantic signature analysis or decomposition.

## Pipeline Overview and State Transition

The AST processing passes are orchestrated by the orchestrator loop operating on `WorkItem` structures containing an `AstPayload` [lib/core/OrchestratorPasses.cpp:32-34](). 

The following diagram bridges the conceptual simplification stages to their concrete code entities and functions in the codebase.

**AST Processing Pipeline and Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawInput["Raw Expression AST"]
        DeadVarRem["Dead Variable Elimination"]
        NotNorm["Not-Over-Arithmetic Normalization"]
        StructCls["Structural Classification"]
        OpCanon["Operand & Product Canonicalization"]
        XorExp["Mixed Product & XOR Lowering"]
        StableAst["Folded AST State"]
    end

    subgraph "CodeEntitySpace"
        WItem["WorkItem [lib/core/OrchestratorPasses.cpp:32]()"]
        AuxElim["AuxVarEliminator [lib/core/AuxVarEliminator.cpp:1]()"]
        LowerNotFunc["LowerNotOverArith"]
        ClassifyFunc["ClassifyStructural [lib/core/Classifier.cpp:31]()"]
        ProdCollFunc["ProductIdentityCollapse"]
        RewriteFunc["RewriteMixedProducts [lib/core/MixedProductRewriter.cpp:158]()"]
        StateFolded["StateKind::kFoldedAst"]
    end

    RawInput --> WItem
    DeadVarRem --> AuxElim
    NotNorm --> LowerNotFunc
    StructCls --> ClassifyFunc
    OpCanon --> ProdCollFunc
    XorExp --> RewriteFunc
    StableAst --> StateFolded

    WItem --> AuxElim
    AuxElim --> LowerNotFunc
    LowerNotFunc --> ClassifyFunc
    ClassifyFunc --> OpCollFunc["OperandSimplify"]
    OpCollFunc --> ProdCollFunc
    ProdCollFunc --> RewriteFunc
    RewriteFunc --> StateFolded

    style StateFolded stroke-dasharray: 5 5
```
Sources: [lib/core/OrchestratorPasses.cpp:32-34](), [lib/core/AuxVarEliminator.cpp:1-16](), [lib/core/MixedProductRewriter.cpp:158-167]()

---

## Detailed AST Processing Passes

### AuxVarEliminator
The `AuxVarEliminator` identifies and eliminates "spurious" variables—variables present in the input support vector that do not affect the function's output value [lib/core/AuxVarEliminator.cpp:38-48]().

*   **Signature Sensitivity Analysis**: It checks whether flipping a variable bit changes the function's truth table across $\{0,1\}^n$ inputs [lib/core/AuxVarEliminator.cpp:38-48]().
*   **Full-Width Probing**: To prevent false positives on expressions that evaluate to constant on Boolean inputs but vary on wider bitwidths (e.g., arithmetic overflows), `IsSpuriousFullWidth` executes random full-width probes via `Evaluator` [lib/core/AuxVarEliminator.cpp:75-100]().
*   **Hardware Acceleration**: Signature compaction utilizes hardware instructions such as BMI2 (`_pext_u64`) on x86 [lib/core/AuxVarEliminator.cpp:137-151]() and SVE2 (`svbext_u64`) on AArch64 [lib/core/AuxVarEliminator.cpp:157-173]() when available, falling back to a software implementation `PextSoft` [lib/core/AuxVarEliminator.cpp:102-112]().

Sources: [lib/core/AuxVarEliminator.cpp:38-173](), [test/core/test_aux_var_eliminator.cpp:1-193]()

### LowerNotOverArith
This pass canonicalizes the boundary between bitwise `NOT` operations and underlying arithmetic subexpressions.

*   **Arithmetic Subexpression Recognition**: Identifies pure arithmetic subtrees containing only `Add`, `Mul`, `Neg`, `Constant`, and `Variable` nodes [lib/core/LiftingPasses.h:7-12]().
*   **Transformation**: Converts bitwise negation $\sim E$ into $(-E - 1) \pmod{2^n}$ for pure arithmetic subexpressions $E$, eliminating the `Not` operator over arithmetic boundaries.

Sources: [lib/core/LiftingPasses.h:7-12](), [lib/core/MixedProductRewriter.cpp:72-76]()

### ClassifyAst
`ClassifyAst` executes structural classification on the AST to populate the `Classification` metadata record [lib/core/MixedProductRewriter.cpp:158-161]().

*   **Structural Flags**: Computes flags such as `kSfHasMixedProduct` (multiplications where operands contain bitwise logic) and `kSfHasBitwiseOverArith` (bitwise operators acting on arithmetic subtrees) [lib/core/MixedProductRewriter.cpp:50-70]().
*   **Pass Applicability Routing**: The orchestrator uses these flags to selectively enable or disable rewrite passes [lib/core/MixedProductRewriter.cpp:162-167]().

Sources: [lib/core/MixedProductRewriter.cpp:158-167]()

### OperandSimplify and ProductIdentityCollapse
These passes clean up trivial algebraic identities within the AST.

*   **Identity Elimination**: Collapses multiplications by zero (`Mul(E, 0) -> 0`) and identity elements (`Mul(E, 1) -> E`) [lib/core/ArithmeticLowering.cpp:45-64]().
*   **Tree Flattening**: Flattens nested `Add` nodes to separate product addends from residual constant or variable terms [lib/core/ArithmeticLowering.cpp:45-80]().

Sources: [lib/core/ArithmeticLowering.cpp:45-80]()

### MixedProductRewriter (XorLowering)
The `MixedProductRewriter` targets expressions containing mixed products or bitwise operations over arithmetic, explicitly lowering unsupported bitwise constructs like `Xor` into arithmetic equivalents [lib/core/MixedProductRewriter.cpp:131-146]().

**XOR Lowering and Mixed Product Rewriting Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        XorNode["Xor Node in Mixed Context"]
        Expand["Expand via Algebraic Identity"]
        ArithResult["Lowered Arithmetic Subtree"]
    end

    subgraph "CodeEntitySpace"
        NodeXor["Expr::Kind::kXor [lib/core/MixedProductRewriter.cpp:131]()"]
        CheckCtx["IsInUnsupportedContext [lib/core/MixedProductRewriter.cpp:29]()"]
        ApplyRewrite["ApplyXorLoweringImpl [lib/core/MixedProductRewriter.cpp:92]()"]
        BuildAdd["Expr::Add / Expr::Mul [lib/core/MixedProductRewriter.cpp:141]()"]
    end

    XorNode --> NodeXor
    NodeXor --> CheckCtx
    CheckCtx --> ApplyRewrite
    ApplyRewrite --> BuildAdd
    BuildAdd --> ArithResult

    Expand --> ApplyRewrite
```
Sources: [lib/core/MixedProductRewriter.cpp:29-31](), [lib/core/MixedProductRewriter.cpp:92-146]()

*   **Context Tracking**: `RewriteContext` tracks whether traversal is inside a mixed product (`in_mixed_product`) or a bitwise-over-arithmetic context (`in_bitwise_over_arith`) [lib/core/MixedProductRewriter.cpp:23-27]().
*   **XOR Lowering Rule**: Transforms $x \oplus y$ into $(x + y - 2 \cdot (x \land y))$ when encountered within unsupported contexts [lib/core/MixedProductRewriter.cpp:131-146]().

Sources: [lib/core/MixedProductRewriter.cpp:23-146]()

### ArithmeticLowering
The `ArithmeticLowering` pass translates classified arithmetic fragments into polynomial representations [lib/core/ArithmeticLowering.cpp:18-21]().

*   **Fragment Extraction**: Takes arithmetic and multiplication coefficient fragments and maps singletons ($x_i$, $x_i^2$) and multi-variable products ($|m| \ge 2$) into `PolyIR` monomial terms [lib/core/ArithmeticLowering.cpp:45-79]().
*   **Bitwidth Masking**: Applies bitwidth masks (`Bitmask(bitwidth)`) to all coefficient accumulations to maintain correctness under overflow semantics [lib/core/ArithmeticLowering.cpp:35-79]().

Sources: [lib/core/ArithmeticLowering.cpp:18-94]()

---

## AST Utility Functions Summary

| Function / Class | Role and Purpose | File Location |
| :--- | :--- | :--- |
| `AuxVarEliminator` | Detects and strips inactive variables via signature and full-width probes. | `lib/core/AuxVarEliminator.cpp` |
| `LowerNotOverArith` | Normalizes `NOT` over arithmetic subtrees into arithmetic negations. | `lib/core/LiftingPasses.h` |
| `ClassifyStructural` | Computes structural flags (`kSfHasMixedProduct`, etc.) for pass routing. | `lib/core/MixedProductRewriter.cpp` |
| `RewriteMixedProducts` | Orchestrates structural rewriters to eliminate unsupported mixed operations. | `lib/core/MixedProductRewriter.cpp` |
| `LowerArithmeticFragment` | Lowers arithmetic fragments into polynomial `PolyIR` representations. | `lib/core/ArithmeticLowering.cpp` |

Sources: [lib/core/AuxVarEliminator.cpp:1-173](), [lib/core/MixedProductRewriter.cpp:158-167](), [lib/core/ArithmeticLowering.cpp:18-94]()

---

# Page: Signature-Based Techniques

# Signature-Based Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/methodology/signature-techniques.md](docs/methodology/signature-techniques.md)
- [include/cobra/core/Evaluator.h](include/cobra/core/Evaluator.h)
- [include/cobra/core/PatternMatcher.h](include/cobra/core/PatternMatcher.h)
- [include/cobra/core/Trace.h](include/cobra/core/Trace.h)
- [lib/core/AnfCleanup.cpp](lib/core/AnfCleanup.cpp)
- [lib/core/BitwiseDecomposer.cpp](lib/core/BitwiseDecomposer.cpp)
- [lib/core/CoeffInterpolator.cpp](lib/core/CoeffInterpolator.cpp)
- [lib/core/CoefficientSplitter.cpp](lib/core/CoefficientSplitter.cpp)
- [lib/core/ContinuationTypes.h](lib/core/ContinuationTypes.h)
- [lib/core/HybridDecomposer.cpp](lib/core/HybridDecomposer.cpp)
- [lib/core/Npn4Table.inc](lib/core/Npn4Table.inc)
- [lib/core/OrchestratorPasses.h](lib/core/OrchestratorPasses.h)
- [lib/core/PatternMatcher.cpp](lib/core/PatternMatcher.cpp)
- [lib/core/SemilinearPasses.cpp](lib/core/SemilinearPasses.cpp)
- [lib/core/SemilinearSignature.cpp](lib/core/SemilinearSignature.cpp)
- [lib/core/SignatureChecker.cpp](lib/core/SignatureChecker.cpp)
- [lib/core/SignatureEval.cpp](lib/core/SignatureEval.cpp)
- [lib/core/SignaturePasses.cpp](lib/core/SignaturePasses.cpp)
- [lib/core/SignaturePasses.h](lib/core/SignaturePasses.h)
- [lib/core/SignatureSimplifier.cpp](lib/core/SignatureSimplifier.cpp)
- [lib/core/SignatureVector.cpp](lib/core/SignatureVector.cpp)
- [lib/core/SingletonPowerRecovery.cpp](lib/core/SingletonPowerRecovery.cpp)
- [scripts/gen_npn4_table.py](scripts/gen_npn4_table.py)
- [test/core/test_aux_var_eliminator.cpp](test/core/test_aux_var_eliminator.cpp)
- [test/core/test_coeff_interpolator.cpp](test/core/test_coeff_interpolator.cpp)
- [test/core/test_pattern_matcher.cpp](test/core/test_pattern_matcher.cpp)
- [test/core/test_semilinear_signature.cpp](test/core/test_semilinear_signature.cpp)
- [test/core/test_signature_passes.cpp](test/core/test_signature_passes.cpp)

</details>



Signature-based techniques form the primary simplification pipeline for non-linear and mixed-mode MBA expressions in CoBRA. This pipeline operates on a **Signature**, which is a truth table representing the expression's output for all $2^n$ combinations of Boolean inputs $\{0, 1\}^n$ [lib/core/SignatureEval.cpp:135-156](). By moving from the AST space to the functional signature space, CoBRA bypasses structural obfuscation and identifies underlying arithmetic or Boolean patterns.

The signature pipeline is centered around the `kSignatureState` and `kSignatureCoeffState` work item payloads [test/core/test_signature_passes.cpp:35-83]().

---

## The Signature Pipeline Flow

The orchestrator schedules signature passes in a specific order designed to solve straightforward patterns first before falling back to expensive decomposition or algebraic transforms.

### Signature Evaluation and State Transition
The pipeline begins when an expression is evaluated into a signature vector. `EvaluateBooleanSignature` performs a bottom-up walk of the `Expr` tree, computing $2^n$ outputs per node to minimize dispatch overhead via a reusable buffer pool [lib/core/SignatureEval.cpp:24-40]().

### Scheduler Routing
The following diagram illustrates the routing logic within the `kSignatureState` and `kSignatureCoeffState` as defined in the pass scheduler and implemented by pass execution functions [test/core/test_signature_passes.cpp:89-152](), [lib/core/SignaturePasses.h:21-44]().

**Title: Signature State Machine and Pass Routing (Code-Entity Space)**
```mermaid
graph TD
    subgraph "kSignatureState Payload"
        A[RunSignaturePatternMatch] --> B[RunSignatureAnf]
        B --> C[RunPrepareCoeffModel]
        C --> D[RunSignatureMultivarPolyRecovery]
        D --> E[RunSignatureBitwiseDecompose]
        E --> F[RunSignatureHybridDecompose]
    end

    subgraph "kSignatureCoeffState Payload"
        G[RunSignatureCobCandidate] --> H[RunSignatureSingletonPolyRecovery]
    end

    C -- "Coefficient Fan-out" --> G
```
Sources: [test/core/test_signature_passes.cpp:89-152](), [lib/core/SignaturePasses.h:21-44]()

---

## Pattern Matching (`PatternMatcher`)

The `PatternMatcher` attempts to recognize the entire signature as a known Boolean or simple affine function. It serves as a shortcut to avoid more complex Algebraic Normal Form (ANF) or Change of Basis (CoB) transforms.

*   **Boolean Matching**: Recognizes all 14 non-trivial 2-variable Boolean gates (AND, OR, XOR, MUX, etc.) [lib/core/PatternMatcher.cpp:80-91](), [test/core/test_pattern_matcher.cpp:33-82]().
*   **Affine Matching**: Identifies single-variable affine forms such as $f(x) = ax + b \pmod{2^n}$ [test/core/test_pattern_matcher.cpp:191-206]().
*   **Basis Sums**: For 2-variable expressions, it tries to match the signature as a sum of basis patterns: $f(x, y) = c_0 + c_1 \cdot \text{gate}_i(x, y) + c_2 \cdot \text{gate}_j(x, y)$ [lib/core/PatternMatcher.cpp:94-165]().

Sources: [lib/core/PatternMatcher.cpp:1-165](), [test/core/test_pattern_matcher.cpp:9-152]()

---

## Change of Basis (CoB) and Coefficient Interpolation

When a signature does not match a simple pattern, CoBRA attempts a **Change of Basis** transform. This technique models the expression as a linear combination of bitwise basis functions.

### Coefficient Interpolation
The `CoeffInterpolator` (and `RunPrepareCoeffModel` pass) treats the signature as a vector and solves for coefficients such that the expansion matches the target signature matrix.

### CoB Butterfly Transform
The system uses the `CoeffInterpolator` to find coefficients for various bases. The `CoBExprBuilder` then reconstructs the `Expr` tree from these coefficients [lib/core/SignaturePasses.cpp:1085-1100]().

| Component | Role | Code Reference |
| :--- | :--- | :--- |
| `CoeffInterpolator` | Solves the linear system to find coefficients $c_i$ for a given basis. | `lib/core/CoeffInterpolator.cpp` |
| `CoBExprBuilder` | Takes coefficients and generates an optimized `Expr` tree. | `lib/core/CoBExprBuilder.cpp` |
| `CoefficientSplitter` | Splits large coefficients into smaller, more efficient components. | `lib/core/CoefficientSplitter.cpp` |

Sources: [lib/core/SignaturePasses.cpp:1085-1110](), [lib/core/SignaturePasses.h:21-44]()

---

## Algebraic Normal Form (ANF)

The `AnfTransform` converts a Boolean-valued signature into its Algebraic Normal Form (a XOR-sum of AND-products).

1.  **Transform**: `AnfTransform` computes the ANF coefficients using a fast Reed-Muller transform [lib/core/SignaturePasses.cpp:1050-1080]().
2.  **Cleanup**: `AnfCleanup` applies Boolean identities to simplify the resulting XOR-sum [lib/core/SignaturePasses.cpp:1050-1080]().
3.  **Payload**: If the resulting ANF expression is cheaper than the original, it is submitted as a candidate [lib/core/SignaturePasses.cpp:1050-1080]().

Sources: [lib/core/SignaturePasses.cpp:1050-1080]()

---

## Decomposition and Fan-out Passes

If an expression cannot be simplified as a whole, CoBRA attempts to decompose it into smaller sub-problems. These passes generate new `WorkItem` objects that are added back to the orchestrator's worklist.

### Bitwise Decomposition (`RunSignatureBitwiseDecompose`)
This pass uses Shannon-like decomposition. It selects a variable $x_k$ and attempts to find a gate (AND, OR, XOR, ADD, MUL) such that the expression can be represented as $\text{gate}(x_k, g(x_{\setminus k}))$ [lib/core/BitwiseDecomposer.cpp:143-173]().

*   **Cofactor Calculation**: It calculates cofactors $f_0 = f(x_k=0)$ and $f_1 = f(x_k=1)$ [lib/core/BitwiseDecomposer.cpp:143-163]().
*   **Gate Discovery**: It checks if $f_1$ and $f_0$ satisfy relationship properties [lib/core/BitwiseDecomposer.cpp:164-200]().
*   **Continuation**: If a match is found, it creates a `BitwiseComposeCont` to eventually join the simplified sub-expression $g$ back with $x_k$ [lib/core/ContinuationTypes.h:27-39]().

### Hybrid Decomposition (`RunSignatureHybridDecompose`)
`HybridDecompose` extends bitwise decomposition by looking for invertible arithmetic operations. It attempts to extract a variable $x_k$ using XOR or ADD [lib/core/HybridDecomposer.cpp:35-49](). It ranks candidates by the number of active variables remaining in the residual signature [lib/core/HybridDecomposer.cpp:84-91]().

**Title: Decomposition Fan-out and Continuation Mechanism (Code-Entity Space)**
```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant P as SignaturePasses
    participant BD as BitwiseDecomposer
    participant CG as CompetitionGroup

    O->>P: RunSignatureBitwiseDecompose(item, ctx)
    P->>BD: EnumerateBitwiseCandidates(sig, num_vars)
    BD-->>P: List of BitwiseSplitCandidate
    loop for each candidate
        P->>O: Create New WorkItem (g_sig)
        Note right of O: State: kSignatureState
        P->>CG: Register Continuation (BitwiseComposeCont)
    end
    O->>O: Simplify sub-problems via worklist
    CG->>P: RunResolveCompetition(group_id, ctx)
    P->>O: Submit Recomposed Expr
```
Sources: [lib/core/BitwiseDecomposer.cpp:143-200](), [lib/core/SignaturePasses.cpp:1-83](), [lib/core/ContinuationTypes.h:27-39]()

---

## Polynomial and Power Recovery

For expressions that exhibit polynomial behavior in the signature space:

*   **MultivarPolyRecovery**: Attempts to fit the signature to a multivariate polynomial $P(x_0, \dots, x_n)$ over $\mathbb{Z}_{2^k}$ [lib/core/SignaturePasses.cpp:1112-1118]().
*   **Singleton Power Recovery**: Specifically targets expressions of the form $(ax + b)^k$. It uses the `SingletonPowerRecovery` engine to identify the base and exponent from the signature coefficients [lib/core/SignaturePasses.cpp:1130-1150](), [lib/core/SingletonPowerRecovery.cpp:1-50]().

Sources: [lib/core/SignaturePasses.cpp:1-83](), [lib/core/SingletonPowerRecovery.cpp:1-50]()

---

# Page: Semilinear Techniques

# Semilinear Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [docs/methodology/semilinear-techniques.md](docs/methodology/semilinear-techniques.md)
- [include/cobra/core/DynamicMask.h](include/cobra/core/DynamicMask.h)
- [include/cobra/core/Result.h](include/cobra/core/Result.h)
- [include/cobra/core/SemilinearIR.h](include/cobra/core/SemilinearIR.h)
- [include/cobra/core/SemilinearSignature.h](include/cobra/core/SemilinearSignature.h)
- [include/cobra/core/TermRefiner.h](include/cobra/core/TermRefiner.h)
- [lib/core/AtomSimplifier.cpp](lib/core/AtomSimplifier.cpp)
- [lib/core/DynamicMask.cpp](lib/core/DynamicMask.cpp)
- [lib/core/SemilinearIR.cpp](lib/core/SemilinearIR.cpp)
- [lib/core/SemilinearNormalizer.cpp](lib/core/SemilinearNormalizer.cpp)
- [lib/core/SemilinearPasses.h](lib/core/SemilinearPasses.h)
- [lib/core/StructureRecovery.cpp](lib/core/StructureRecovery.cpp)
- [lib/core/TermRefiner.cpp](lib/core/TermRefiner.cpp)
- [test/core/test_atom_simplifier.cpp](test/core/test_atom_simplifier.cpp)
- [test/core/test_expr.cpp](test/core/test_expr.cpp)
- [test/core/test_result.cpp](test/core/test_result.cpp)
- [test/core/test_semilinear_integration.cpp](test/core/test_semilinear_integration.cpp)
- [test/core/test_semilinear_normalizer.cpp](test/core/test_semilinear_normalizer.cpp)

</details>



## Purpose and Scope
This page documents the `kSemilinearNormalizedIr` pipeline within CoBRA, which handles mixed-boolean arithmetic (MBA) expressions where bitwise operations involve constant masks (e.g., `x & 0xFF` or `y | 0xF0`). Unlike pure linear MBAs that can be solved via 1-bit truth tables, semilinear expressions exhibit word-wide behaviors spanning multiple bit positions due to constant masks. This document details the underlying Semilinear IR data structures, normalization, structure recovery, term refinement, bit partitioning, reconstruction, atom simplification, dynamic masking, and signature mechanisms [docs/methodology/semilinear-techniques.md:1-8](), [lib/core/SemilinearPasses.h:29-32]().

---

## Semilinear IR Data Structures

The semilinear pipeline operates on a specialized Intermediate Representation (`SemilinearIR`) that represents an expression as a global constant and a sum of weighted bitwise atoms [lib/core/SemilinearIR.h:41-47]().

### Key Data Structures and Types
*   **`AtomId`**: A 32-bit integer type serving as a unique index into the atom table [include/cobra/core/SemilinearIR.h:9]().
*   **`GlobalVarIdx`**: A 32-bit index representing variables in the global variable space [include/cobra/core/SemilinearIR.h:10]().
*   **`AtomKey`**: Encapsulates the variable support (ascending global order) and the exact truth table over that support, equipped with a custom `std::hash` implementation [include/cobra/core/SemilinearIR.h:12-22](), [lib/core/SemilinearIR.cpp:12-18]().
*   **`OperatorFamily`**: Enumerates operator provenance categories (`kAnd`, `kOr`, `kXor`, `kNot`, `kMixed`) [include/cobra/core/SemilinearIR.h:24]().
*   **`AtomInfo`**: Metadata for a registered atom, containing its `AtomId`, `AtomKey`, original AST subtree (`std::unique_ptr<Expr>`), structural hash, and provenance [include/cobra/core/SemilinearIR.h:26-33]().
*   **`WeightedAtom`**: A pair consisting of a `uint64_t` coefficient and an `AtomId` [include/cobra/core/SemilinearIR.h:35-39]().
*   **`SemilinearIR`**: The top-level container holding a global constant (`constant`), a list of `WeightedAtom` terms (`terms`), an atom table (`atom_table`), and the bitwidth (`bitwidth`) [include/cobra/core/SemilinearIR.h:41-47]().

### Semilinear Pipeline Mapping
The following diagram bridges natural language concepts to the code entities implementing the semilinear processing pipeline.

**Semilinear Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Normalization"]
        B["Structure Recovery"]
        C["Term Refinement"]
        D["Reconstruction"]
    end

    subgraph "Code Entity Space"
        A1["SemilinearNormalizer"]
        B1["StructureRecovery"]
        C1["TermRefiner"]
        D1["MaskedAtomReconstructor"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1

    A1 -- "Produces" --> IR["SemilinearIR"]
    B1 -- "XOR Recovery" --> IR
    C1 -- "Dead-bit Reduction" --> IR
    D1 -- "OR-Assembly" --> Final["Expr AST"]
```
Sources: [include/cobra/core/SemilinearIR.h:1-48](), [lib/core/SemilinearIR.cpp:1-18](), [lib/core/SemilinearPasses.h:29-33]()

---

## SemilinearNormalizer

The `SemilinearNormalizer` (invoked via `RunSemilinearNormalize`) parses and transforms an input `Expr` tree into the `SemilinearIR` format [lib/core/SemilinearPasses.h:29](), [lib/core/SemilinearNormalizer.cpp:1-158]().

1.  **Bitwidth Verification**: Validates that the target bitwidth is strictly within `[1, 64]`, returning `CobraError::kInvalidArgument` otherwise [test/core/test_semilinear_normalizer.cpp:12-24]().
2.  **Arithmetic and Bitwise Decomposition**: Recursively walks the expression tree, distributing coefficients through arithmetic nodes and separating pure bitwise subtrees into canonical atoms [lib/core/SemilinearNormalizer.cpp:19-110]().
3.  **Constant Lowering**: Converts operations like `x ^ c` or `x | c` into `AND`-basis arithmetic (e.g., `x | c -> x + c - (x & c)`) to facilitate coefficient cancellation [docs/methodology/semilinear-techniques.md:35-44]().
4.  **Deduplication & Atom Creation**: Registers atoms via `CreateAtom`, which computes variable support and truth tables while merging identical entries [lib/core/SemilinearIR.cpp:120-138](). `CompactAtomTable` removes unreferenced intermediate atoms before partitioning [lib/core/SemilinearIR.h:84-87]().

Sources: [include/cobra/core/SemilinearIR.h:80-88](), [lib/core/SemilinearIR.cpp:120-138](), [lib/core/SemilinearNormalizer.cpp:1-158](), [lib/core/SemilinearPasses.h:29]()

---

## Structure Recovery and Term Refinement

Once expressions are represented in `SemilinearIR`, structure recovery and term refinement passes simplify the term structure.

### StructureRecovery (`RecoverStructure`)
The `RecoverStructure` pass inspects pairs of atoms sharing the same variable basis to uncover high-level algebraic identities [lib/core/StructureRecovery.cpp:121-142]():
*   **XOR Recovery**: Identifies complementary mask pairs such as `m*(c & x) + (-m)*(~c & x)` and rewrites them into `-m*(c ^ x) + m*c` [docs/methodology/semilinear-techniques.md:83-86]().
*   **Mask Elimination**: Simplifies complementary or overlapping weighted expressions to eliminate redundant bit masks [docs/methodology/semilinear-techniques.md:87-88]().

### TermRefiner (`RefineTerms`)
`RefineTerms` applies localized optimizations across atom groups:
*   **Mask Reduction**: Clears "dead bits" where `coeff * 2^bit == 0 (mod 2^w)`, as these bit positions cannot impact the final arithmetic sum [docs/methodology/semilinear-techniques.md:97-100]().
*   **Coefficient Merging**: Combines multiple masked atoms sharing identical coefficients into single atoms with unified bit masks: `c*(x & M1) + c*(x & M2) -> c*(x & (M1 | M2))` [docs/methodology/semilinear-techniques.md:101-103]().
*   **Coalescing**: `CoalesceTerms` sums coefficients of identical atom IDs that emerge during refinement [docs/methodology/semilinear-techniques.md:104-105]().

Sources: [lib/core/StructureRecovery.cpp:1-142](), [lib/core/TermRefiner.cpp:1-120](), [docs/methodology/semilinear-techniques.md:76-105]()

---

## BitPartitioner, AtomSimplifier, and Reconstruction

The final stages of the pipeline convert the refined `SemilinearIR` back into an optimized `Expr` AST [lib/core/SemilinearPasses.h:31-32]().

### BitPartitioner
`ComputePartitions` groups bit positions by their "semantic profile"—the exact set of active atoms and coefficients at each bit position—identifying contiguous regions that can be reconstructed uniformly [include/cobra/core/SemilinearIR.h:51-56](), [test/core/test_semilinear_integration.cpp:58]().

### AtomSimplifier (`SimplifyAtom`, `SimplifyStructure`)
`SimplifyAtom` performs bottom-up AST simplifications on atom subtrees, eliminating double negations, applying De Morgan laws (`~(~A & ~B) -> A | B`), and folding constant expressions [lib/core/AtomSimplifier.cpp:89-146](). `SimplifyStructure` merges like atoms by accumulating coefficients modulo $2^{\text{bitwidth}}$ [lib/core/AtomSimplifier.cpp:148-169]().

### MaskedAtomReconstructor (`ReconstructMaskedAtoms`)
Performs **OR-assembly**. When a set of terms possesses non-overlapping masks and unit coefficients, they are assembled using bitwise `OR` rather than arithmetic `ADD`, yielding structurally simpler and cheaper expressions [docs/methodology/semilinear-techniques.md:111-115](), [test/core/test_semilinear_integration.cpp:35-60]().

**Data Flow: IR to AST Reconstruction**
```mermaid
graph LR
    IR["SemilinearIR"] --> BP["BitPartitioner::ComputePartitions"]
    BP --> MAR["MaskedAtomReconstructor::Reconstruct"]
    MAR --> AS["AtomSimplifier::SimplifyAtom"]
    AS --> Final["Simplified Expr AST"]
```
Sources: [lib/core/AtomSimplifier.cpp:89-169](), [include/cobra/core/SemilinearIR.h:51-56](), [lib/core/SemilinearPasses.h:31-32](), [test/core/test_semilinear_integration.cpp:35-60]()

---

## Dynamic Masking and Semilinear Signature

### Dynamic Masking (`DynamicMask.h`)
`DetectRootLowBitMask` identifies root-level expressions of the form `(2^m - 1) & g` or `g & (2^m - 1)` where the effective width $m$ is less than the full word bitwidth [include/cobra/core/DynamicMask.h:17-29](). `IsPowerOfTwoMinusOne` checks if a constant satisfies $val = 2^m - 1$ using bit intrinsics (`std::has_single_bit` and `std::countr_zero`) [lib/core/DynamicMask.cpp:7-17](). When detected, the inner expression $g$ can be solved under bitwidth $m$ rather than the full word size [include/cobra/core/DynamicMask.h:5-8]().

### Semilinear Signature (`SemilinearSignature.h`)
Provides fast preliminary checks for semilinear properties without requiring full IR construction, evaluating bit-level dependencies and supporting linear shortcut detections [lib/core/SemilinearPasses.h:34](), [docs/methodology/semilinear-techniques.md:11-16]().

Sources: [include/cobra/core/DynamicMask.h:1-31](), [lib/core/DynamicMask.cpp:1-43](), [lib/core/SemilinearPasses.h:21-32](), [docs/methodology/semilinear-techniques.md:11-16]()

---

# Page: Decomposition Engine

# Decomposition Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/DecompositionEngine.h](include/cobra/core/DecompositionEngine.h)
- [lib/core/DecompositionEngine.cpp](lib/core/DecompositionEngine.cpp)
- [lib/core/DecompositionPassHelpers.cpp](lib/core/DecompositionPassHelpers.cpp)
- [lib/core/DecompositionPassHelpers.h](lib/core/DecompositionPassHelpers.h)
- [lib/core/DecompositionPasses.cpp](lib/core/DecompositionPasses.cpp)
- [test/core/test_decomposition_helpers.cpp](test/core/test_decomposition_helpers.cpp)
- [test/core/test_decomposition_types.cpp](test/core/test_decomposition_types.cpp)
- [test/core/test_extractor_passes.cpp](test/core/test_extractor_passes.cpp)
- [test/core/test_residual_prep_passes.cpp](test/core/test_residual_prep_passes.cpp)

</details>



The Decomposition Engine is a multi-stage pipeline designed to simplify Mixed Boolean-Arithmetic (MBA) expressions by separating them into an **Arithmetic Core** and a **Residual Remainder** [lib/core/DecompositionEngine.cpp:1-120](). This "divide and conquer" strategy allows CoBRA to solve complex expressions by isolating the non-linear or polynomial components and then applying specialized solvers to the bitwise or linear leftovers [lib/core/DecompositionPasses.cpp:30-91]().

The engine operates on a state-machine transition from `kAstState` (original expression) to `kCoreCandidate` (extracted core) and finally `kRemainderState` (the function representing the difference between the original and the core) [lib/core/DecompositionEngine.h:15-28]().

### Decomposition Pipeline Overview

The process is orchestrated through three distinct phases:
1. **Core Extraction**: Identifying a likely arithmetic "prefix" (e.g., a product or a polynomial) [lib/core/DecompositionEngine.cpp:127-278]().
2. **Remainder Preparation**: Building a virtual evaluator for $R(x) = F(x) - P(x)$ where $P$ is the core [lib/core/DecompositionEngine.cpp:85-116]().
3. **Residual Solving**: Applying targeted techniques to simplify $R(x)$ [lib/core/DecompositionPasses.cpp:30-91]().

#### High-Level Data Flow
The following diagram illustrates the transition between code entities and logical states:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Original Expression"]
        B["Arithmetic Core"]
        C["Residual Function"]
        D["Simplified Result"]
    end

    subgraph "Code Entity Space"
        E["AstPayload"]
        F["CoreCandidate"]
        G["RemainderStatePayload"]
        H["CandidatePayload"]
        
        Extract["DecompositionEngine::Extract*"]
        Prep["RunPrepareRemainderFromCore"]
        Solve["RunResidual* Solvers"]
        Emit["TryRecombineAndEmit"]
    end

    E --> Extract
    Extract --> F
    F --> Prep
    Prep --> G
    G --> Solve
    Solve --> Emit
    Emit --> H

    %% Associations
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```
Sources: [lib/core/DecompositionEngine.cpp:103-139](), [lib/core/DecompositionPasses.cpp:30-91]()

---

### Core Extraction Engine

The `DecompositionEngine` provides several strategies to extract an arithmetic core [include/cobra/core/DecompositionEngine.h:56-68](). These are implemented as `ExtractorKind` variants [include/cobra/core/DecompositionEngine.h:15-20]().

| Extractor Strategy | Function | Logic |
| :--- | :--- | :--- |
| **Product AST** | `ExtractProductCore` | Scans the AST for `Mul(non-const, non-const)` terms and their negations [lib/core/DecompositionEngine.cpp:103-139](). |
| **Polynomial** | `ExtractPolyCore` | Uses `MultivarPolyRecovery` to fit a polynomial of degree $d \in \{2, 3, 4\}$ to the expression's signature [lib/core/DecompositionEngine.cpp:1-225](). |
| **Template** | `ExtractTemplateCore` | Performs a meet-in-the-middle search to find an arithmetic structure matching the expression's evaluation profile [lib/core/DecompositionEngine.cpp:258-278](). |

Before a core is promoted to the next stage, it must pass `AcceptCore`, which ensures the core is non-trivial [include/cobra/core/DecompositionEngine.h:64]().

Sources: [include/cobra/core/DecompositionEngine.h:15-70](), [lib/core/DecompositionEngine.cpp:103-278]()

---

### Remainder State and Evaluator

Once a core $P(x)$ is accepted, the engine transitions to `kRemainderState` [lib/core/DecompositionPasses.cpp:112-119](). The key component here is the **Remainder Evaluator**, created via `BuildRemainderEvaluator` [lib/core/DecompositionEngine.cpp:85-116]().

This evaluator does not have an AST initially. Instead, it wraps the original function's `Evaluator` and subtracts the compiled core's result at runtime: `return (original(v) - EvalCompiledExpr(core, v)) & mask;` [lib/core/DecompositionEngine.cpp:108-113]().

Sources: [lib/core/DecompositionEngine.cpp:85-116](), [lib/core/DecompositionPasses.cpp:45-48]()

---

### Residual Solvers and Recombination

Residual solvers attempt to find a simplified AST for the `RemainderStatePayload` [lib/core/DecompositionPassHelpers.h:50-59](). If a solver succeeds, `TryRecombineAndEmit` is called to add the solved remainder back to the arithmetic core and produce a final `CandidatePayload` [lib/core/DecompositionPasses.cpp:30-91]().

#### Solver Architecture and Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        RSP["Remainder State Payload"]
        RS["Supported Solver"]
        RG["Ghost Residual Solver"]
        RP["Polynomial Recovery"]
        RT["Template Solver"]
        C["Combined Candidate Emission"]
    end

    subgraph "Code Entity Space"
        ExecRSP["RemainderStatePayload"]
        ExecRS["RunResidualSupported"]
        ExecRG["RunResidualGhost"]
        ExecRP["RunResidualPolyRecovery"]
        ExecRT["RunResidualTemplate"]
        Emit["TryRecombineAndEmit"]
    end

    ExecRSP --> ExecRS
    ExecRSP --> ExecRG
    ExecRSP --> ExecRP
    ExecRSP --> ExecRT

    ExecRS --> Emit
    ExecRG --> Emit
    ExecRP --> Emit
    ExecRT --> Emit

    RSP -.-> ExecRSP
    RS -.-> ExecRS
    RG -.-> ExecRG
    RP -.-> ExecRP
    RT -.-> ExecRT
    C -.-> Emit
```
Sources: [lib/core/DecompositionPasses.cpp:30-91](), [lib/core/DecompositionPassHelpers.h:50-59]()

| Pass Name | Solver Invoked | Purpose |
| :--- | :--- | :--- |
| `RunResidualGhost` | `GhostResidualSolver` | Solves bitwise/Boolean remainders using "Ghost" primitives [lib/core/DecompositionPassHelpers.h:55-56](). |
| `RunResidualPolyRecovery` | `WeightedPolyFit` | Recovers polynomial remainders that may have 2-adic coefficients [lib/core/DecompositionPassHelpers.h:54](). |
| `RunResidualTemplate` | `TryTemplateDecomposition` | Brute-forces small arithmetic structures for the remainder [lib/core/DecompositionPassHelpers.h:59](). |
| `RunResidualSupported` | `SignatureSimplifier` | Attempts to solve the remainder using standard signature-based techniques [lib/core/DecompositionPassHelpers.h:53](). |

Sources: [lib/core/DecompositionPasses.cpp:30-91](), [lib/core/DecompositionPassHelpers.h:50-59]()

---

### Detailed Subsystems

For deeper technical details on specific decomposition components, refer to the following child pages:

#### [Template Decomposer](#3.4.1)
Covers the `TryTemplateDecomposition` search strategy, including the SIMD-accelerated "Gate" enumeration using Google Highway and the meet-in-the-middle "Atom Pool" approach. For details, see [Template Decomposer](#3.4.1).

#### [Ghost Residual Solving and WeightedPolyFit](#3.4.2)
Documents the `GhostBasis` primitives and the `WeightedPolyFit` 2-adic solver used to recover polynomial quotients and complex bitwise-arithmetic identities. For details, see [Ghost Residual Solving and WeightedPolyFit](#3.4.2).

Sources: [lib/core/TemplateDecomposer.cpp:1-193](), [lib/core/DecompositionPasses.cpp:485-520]()

---

# Page: Template Decomposer

# Template Decomposer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dependencies/CMakeLists.txt](dependencies/CMakeLists.txt)
- [dependencies/abseil.cmake](dependencies/abseil.cmake)
- [include/cobra/core/TemplateDecomposer.h](include/cobra/core/TemplateDecomposer.h)
- [lib/core/TemplateDecomposer.cpp](lib/core/TemplateDecomposer.cpp)
- [test/core/test_template_decomposer.cpp](test/core/test_template_decomposer.cpp)
- [test/verify/test_cob_core_candidate_diagnostic.cpp](test/verify/test_cob_core_candidate_diagnostic.cpp)

</details>



The **Template Decomposer** is a high-performance, meet-in-the-middle search engine designed to express an arbitrary MBA function as a composition of "atoms" (basic arithmetic and bitwise primitives). It operates on the `kSignatureState` and `kCoreCandidate` pipelines, providing a fallback for complex expressions that defy standard linear or polynomial recovery techniques, such as those found in the QSynth-EA dataset.

Sources: `[lib/core/TemplateDecomposer.cpp:1-37]`, `[include/cobra/core/TemplateDecomposer.h:11-23]()`

---

## Overview and Search Strategy

The decomposer uses a layered search strategy to find the cheapest `Expr` that matches the target function's behavior across a set of probe points. It relies on a precomputed **Atom Pool** and uses SIMD-accelerated gate application to explore the search space.

### Meet-in-the-Middle Logic
Instead of a naive brute-force search, the decomposer uses a meet-in-the-middle approach by indexing probe-value fingerprints in a `ValMap` `[lib/core/TemplateDecomposer.cpp:74-93]()`. This allows it to solve for an unknown operand in an equation. For example, to solve $Target = A \oplus B$, where $A$ is a known atom, the engine computes $B = Target \oplus A$ and checks if $B$ exists in the precomputed pool via `ValMap::find()` `[lib/core/TemplateDecomposer.cpp:81-86]()`.

### Layered Search Depth
The search is organized into layers of increasing complexity:
1.  **Direct Match**: Checks if the target matches an atom in the pool or its negation/bitwise NOT.
2.  **Layer 1**: $Target = G(A, B)$ where $A, B$ are atoms and $G$ is a basic gate.
3.  **Layer 2**: $Target = G_{out}(A, G_{in}(B, C))$ where $A, B, C$ are atoms.
4.  **Layer 3/4**: Higher-order compositions, typically involving nested multiplications or complex bitwise-arithmetic mixes.

Sources: `[lib/core/TemplateDecomposer.cpp:205-223]`, `[include/cobra/core/TemplateDecomposer.h:11-23]()`

---

## The Atom Pool (`Populate`)

The `Populate` function generates the foundation of the search space `[lib/core/TemplateDecomposer.cpp:131-135]()`. It builds a bounded set of `Atom` structures `[lib/core/TemplateDecomposer.cpp:95-100]`, each containing an `Expr`, its `ProbeVals` (evaluation at 16 points) `[lib/core/TemplateDecomposer.cpp:41-47]`, and its `ExprCost` `[lib/core/TemplateDecomposer.cpp:3-3]`.

| Atom Category | Description |
| :--- | :--- |
| **Constants** | 0, 1, 2, and the bitmask for the current bitwidth `[lib/core/TemplateDecomposer.cpp:142-146]()`. |
| **Variables** | All $N$ variables ($x_0, x_1, \dots, x_n$) `[lib/core/TemplateDecomposer.cpp:149-153]()`. |
| **Unary Ops** | Negations (`-x`) and Bitwise NOT (`~x`) of variables `[lib/core/TemplateDecomposer.cpp:151-152]()`. |
| **Pairwise Ops** | Commutative pairs: `&`, `\|`, `^`, `+`, `*` `[lib/core/TemplateDecomposer.cpp:160-164]()`. |
| **Subtraction** | Non-commutative: $x_i - x_j$ `[lib/core/TemplateDecomposer.cpp:169-174]()`. |
| **Derived Unary** | Negation and NOT of every previously added atom `[lib/core/TemplateDecomposer.cpp:176-189]()`. |

The pool is deduplicated via `Push`, ensuring that if two different expressions yield the same `ProbeVals`, only the one with the lowest `ExprCost` is retained `[lib/core/TemplateDecomposer.cpp:113-128]()`.

Sources: `[lib/core/TemplateDecomposer.cpp:95-99]`, `[lib/core/TemplateDecomposer.cpp:112-127]`, `[lib/core/TemplateDecomposer.cpp:131-189]()`

---

## SIMD Acceleration via Google Highway

To evaluate millions of potential compositions rapidly, the decomposer uses the **Google Highway** library for SIMD (Single Instruction, Multiple Data) vectorization `[lib/core/TemplateDecomposer.cpp:17-17]`.

### Gate Evaluation and Vector Mapping
The evaluation pipeline uses `hn::ScalableTag<uint64_t>` (`D64`) to process `ProbeVals` (16 $\times$ 64-bit values) in parallel across available vector registers (`[lib/core/TemplateDecomposer.cpp:51-53]()`).

Title: "Natural Language to Code Entity Mapping: SIMD Vector Execution"
```mermaid
graph TD
    subgraph "Natural Language Concept"
        NL_SIMD["Parallel Gate Evaluation"]
        NL_VEC["16 Probe Points"]
    end

    subgraph "Code Entity Space"
        D64["hn::ScalableTag<uint64_t> (D64)"]
        PVals["struct ProbeVals : std::array<uint64_t, 16>"]
        GateApply["GateApply() / Gate Evaluation"]
    end

    NL_SIMD --> GateApply
    NL_VEC --> PVals
    PVals --> D64
    D64 --> GateApply
```
Sources: `[lib/core/TemplateDecomposer.cpp:44-54]`, `[lib/core/TemplateDecomposer.cpp:191-203]`, `[dependencies/CMakeLists.txt:23-23]()`

### Gate Inversion
For gates that are invertible (`GateInvertible(Gate g)` for XOR and ADD), the engine can "solve" for a missing operand `[lib/core/TemplateDecomposer.cpp:59-59]()`.
*   If $Target = A + B$, then $B = Target - A$.
*   If $Target = A \oplus B$, then $B = Target \oplus A$.

Sources: `[lib/core/TemplateDecomposer.cpp:52-58]`, `[lib/core/TemplateDecomposer.cpp:191-203]`, `[dependencies/CMakeLists.txt:23-23]()`

---

## Core Implementation Logic

The following diagram illustrates the relationship between the high-level search layers and the internal data structures used to track candidates, bridging natural concepts to concrete functions like `TryTemplateDecomposition()` and `Populate()`.

Title: "Code Entity Architecture: TemplateDecomposer Search Flow"
```mermaid
graph TD
    subgraph "Natural Language Concept"
        C_Start["Entrypoint Search"]
        C_Init["Build Atom Pool"]
        C_Lookup["Meet-In-The-Middle Lookup"]
    end

    subgraph "Code Entity Space"
        Start["TryTemplateDecomposition()"] --> Init["Populate()"]
        Init --> Pool["std::vector<Atom> pool"]
        Init --> VMap["ValMap map_ (absl::flat_hash_map)"]
        
        C_Lookup --> VMap
        Pool --> Direct["Direct Match Check"]
        Direct --> L1["Layer 1: Target = G(A, B)"]
        L1 --> Solve["Invert Gate: Find B"]
        Solve --> Lookup["ValMap::find()"]
        Lookup --> Verify["FullWidthCheckEval()"]
    end

    C_Start --> Start
    C_Init --> Init
    C_Lookup --> VMap
```
Sources: `[lib/core/TemplateDecomposer.cpp:225-250]`, `[lib/core/TemplateDecomposer.cpp:337-370]`, `[include/cobra/core/TemplateDecomposer.h:20-23]()`

### Key Functions and Classes

*   **`Fingerprint(const ProbeVals &v)`**: Computes a 64-bit hash of the probe results using XOR-folding and position-dependent rotation to avoid commutative cancellation `[lib/core/TemplateDecomposer.cpp:64-70]()`.
*   **`ValMap`**: Wraps an `absl::flat_hash_map` to map fingerprints to indices in the `Atom` pool `[lib/core/TemplateDecomposer.cpp:74-93]()`.
*   **`FullWidthCheckEval`**: Before accepting a candidate found via 16-point probing, this function performs a randomized 64-bit verification to guarantee equivalence `[lib/core/TemplateDecomposer.cpp:360-365]`, `[test/core/test_template_decomposer.cpp:78-80]()`.

Sources: `[lib/core/TemplateDecomposer.cpp:63-92]`, `[lib/core/TemplateDecomposer.cpp:360-365]()`

---

## Performance Optimizations and Error Handling

1.  **Bitwidth Masking**: All arithmetic operations within `Probe` and `GateApply` are masked to the target bitwidth (e.g., 8, 16, 32, or 64 bits) to ensure correct overflow behavior `[lib/core/TemplateDecomposer.cpp:135-139]()`.
2.  **Cost Gating**: The search respects a `baseline_cost`. If a potential composition is more expensive than the current best-known expression, it is discarded immediately without verification `[lib/core/TemplateDecomposer.cpp:322-325]`, `[test/core/test_template_decomposer.cpp:82-93]()`.
3.  **Variable Limits**: The decomposer is restricted to expressions with $\le 6$ variables (`kMaxVars`) to prevent exponential blowup in the atom pool `[lib/core/TemplateDecomposer.cpp:41-42]`, `[lib/core/TemplateDecomposer.cpp:315-318]()`.

### Error Handling Subcodes
When decomposition fails, it returns a `SolverResult` with specific subcodes defined in `template_decomposer::Subcode` `[lib/core/TemplateDecomposer.cpp:30-36]()`:
*   `kNoEvaluator`: The context lacked a functional evaluator (`1`) `[lib/core/TemplateDecomposer.cpp:31-31]()`.
*   `kTooManyVars`: The expression exceeded the 6-variable limit (`2`) `[lib/core/TemplateDecomposer.cpp:32-32]()`.
*   `kCostRejected`: A match was found, but it was more expensive than the baseline (`3`) `[lib/core/TemplateDecomposer.cpp:33-33]()`.
*   `kNoMatch`: No composition of atoms could reproduce the target function (`10`) `[lib/core/TemplateDecomposer.cpp:34-34]()`.

Sources: `[lib/core/TemplateDecomposer.cpp:29-36]`, `[lib/core/TemplateDecomposer.cpp:135-139]`, `[lib/core/TemplateDecomposer.cpp:315-325]()`

---

# Page: Ghost Residual Solving and WeightedPolyFit

# Ghost Residual Solving and WeightedPolyFit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/BasisTransform.h](include/cobra/core/BasisTransform.h)
- [include/cobra/core/GhostBasis.h](include/cobra/core/GhostBasis.h)
- [include/cobra/core/GhostResidualSolver.h](include/cobra/core/GhostResidualSolver.h)
- [include/cobra/core/MultivarPolyRecovery.h](include/cobra/core/MultivarPolyRecovery.h)
- [include/cobra/core/NullPolyGenerator.h](include/cobra/core/NullPolyGenerator.h)
- [include/cobra/core/WeightedPolyFit.h](include/cobra/core/WeightedPolyFit.h)
- [lib/core/GhostBasis.cpp](lib/core/GhostBasis.cpp)
- [lib/core/GhostResidualSolver.cpp](lib/core/GhostResidualSolver.cpp)
- [lib/core/MultivarPolyRecovery.cpp](lib/core/MultivarPolyRecovery.cpp)
- [lib/core/WeightedPolyFit.cpp](lib/core/WeightedPolyFit.cpp)
- [test/core/test_ghost_basis.cpp](test/core/test_ghost_basis.cpp)
- [test/core/test_ghost_residual_solver.cpp](test/core/test_ghost_residual_solver.cpp)
- [test/core/test_multivar_poly_recovery.cpp](test/core/test_multivar_poly_recovery.cpp)
- [test/core/test_null_poly_generator.cpp](test/core/test_null_poly_generator.cpp)
- [test/core/test_weighted_poly_fit.cpp](test/core/test_weighted_poly_fit.cpp)

</details>



## Purpose and Scope

This section documents the specialized algebraic solvers used by the **Decomposition Engine** to resolve "Ghost" residuals—non-polynomial arithmetic artifacts that manifest when bitwise and arithmetic operations interact (e.g., $x \cdot y - (x \land y)$). It details the ghost primitive basis (`GhostBasis`), the boolean-null classifiers and solvers (`GhostResidualSolver`), the 2-adic weighted linear solver (`WeightedPolyFit`), multivariate polynomial recovery (`MultivarPolyRecovery`), and auxiliary polynomial tools (`NullPolyGenerator`, `PolyNormalizer`).

## GhostBasis and Primitives

The `GhostBasis` module defines a collection of ghost primitives: expressions that evaluate identically to zero over the boolean hypercube $\{0,1\}^n$ but take non-zero values in full-width $\mathbb{Z}/2^w\mathbb{Z}$ space `[include/cobra/core/GhostBasis.h:1-28]`, `[lib/core/GhostBasis.cpp:7-77]()`.

| Primitive Name | Arity | Implementation / Evaluation | Semantic Role |
| :--- | :--- | :--- | :--- |
| `mul_sub_and` | 2 | `(x * y) - (x & y)` | Primary MBA ghost; relates product to bitwise intersection `[lib/core/GhostBasis.cpp:24-36]()`. |
| `mul3_sub_and3` | 3 | `(x * y * z) - (x & y & z)` | Ternary extension of the product ghost `[lib/core/GhostBasis.cpp:39-59]()`. |

Sources:
- `[include/cobra/core/GhostBasis.h:1-28]()`
- `[lib/core/GhostBasis.cpp:7-77]()`

## GhostResidualSolver

The `GhostResidualSolver` classifies and solves residuals remaining after core extraction. It identifies "Boolean-null" residuals—expressions evaluating to zero on all boolean assignments while remaining non-zero on general integers `[include/cobra/core/GhostResidualSolver.h:27-53]`, `[lib/core/GhostResidualSolver.cpp:73-104]()`.

### Key Functions and Data Flow
- **`IsBooleanNullResidual`**: Verifies that a residual $r$ vanishes on $\{0,1\}^n$ and evaluates to non-zero on a deterministic probe bank `[lib/core/GhostResidualSolver.cpp:73-104]()`.
- **`SolveGhostResidual`**: Solves for a single scaled ghost primitive $r = c \cdot g(\text{vars})$ using 2-adic coefficient inference `[lib/core/GhostResidualSolver.cpp:106-180]()`.
- **`SolveFactoredGhostResidual`**: Solves for a factored residual $r = q(\text{vars}) \cdot g(\text{vars})$ where $q$ is a low-degree polynomial, invoking `RecoverWeightedPoly` `[include/cobra/core/GhostResidualSolver.h:50-53]`, `[lib/core/GhostResidualSolver.cpp:182-240]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R["ResidualEvaluator"]
        BN["BooleanNullCheck"]
        GS["GhostSearch"]
        FS["FactoredSearch"]
    end

    subgraph "CodeEntitySpace"
        Evaluator["Evaluator (include/cobra/core/Simplifier.h)"]
        IsBN["IsBooleanNullResidual (include/cobra/core/GhostResidualSolver.h)"]
        SolveGR["SolveGhostResidual (lib/core/GhostResidualSolver.cpp)"]
        SolveFGR["SolveFactoredGhostResidual (lib/core/GhostResidualSolver.cpp)"]
        WPolyFit["RecoverWeightedPoly (include/cobra/core/WeightedPolyFit.h)"]
        GBasis["GetGhostBasis (include/cobra/core/GhostBasis.h)"]
    end

    Evaluator --> IsBN
    IsBN -- "Returns True" --> SolveGR
    SolveGR -- "Iterate Basis" --> GBasis
    SolveGR -- "If Single Fails" --> SolveFGR
    SolveFGR --> WPolyFit
```

Sources:
- `[include/cobra/core/GhostResidualSolver.h:12-55]()`
- `[lib/core/GhostResidualSolver.cpp:73-240]()`

## WeightedPolyFit

`WeightedPolyFit` solves the equation $r(x) = q(x) \cdot w(x)$ where $w(x)$ is a known weight function (such as a ghost primitive) `[include/cobra/core/WeightedPolyFit.h:22-43]()`.

### Implementation Details
- **Basis Enumeration (`EnumerateBasis`)**: Generates multivariate falling-factorial basis components up to `max_degree`, sorted by total degree `[lib/core/WeightedPolyFit.cpp:36-68]()`.
- **2-Adic Linear Solver (`Solve2Adic`)**: Performs Gaussian elimination with pivot selection based on 2-adic valuation ($\text{countr\_zero}$). Computes modular inverses in $\mathbb{Z}/2^k\mathbb{Z}$ via `ModInverseOdd` `[lib/core/WeightedPolyFit.cpp:73-143]()`.
- **Grid Probing (`TrySolve`)**: Evaluates target and weight functions on an interpolation grid to assemble the system matrix $M\mathbf{c} = \mathbf{y}$ `[lib/core/WeightedPolyFit.cpp:145-210]()`.

Sources:
- `[include/cobra/core/WeightedPolyFit.h:1-45]()`
- `[lib/core/WeightedPolyFit.cpp:1-210]()`

## MultivarPolyRecovery and Auxiliary Solvers

Multivariate polynomial recovery and helper passes deal with standard polynomial structures and zero-equivalent forms.

### MultivarPolyRecovery
Recovers polynomials from black-box evaluations using falling-factorial interpolation and forward differences `[lib/core/MultivarPolyRecovery.cpp:36-138]()`.
- **`RecoverMultivarPoly`**: Computes tensor-product forward differences and applies divisibility checks to extract falling-factorial coefficients `[lib/core/MultivarPolyRecovery.cpp:142-156]()`.
- **`RecoverAndVerifyPoly`**: Iterates over degrees from `min_degree` to `max_degree_cap`, verifying candidate expressions via `FullWidthCheckEval` `[include/cobra/core/MultivarPolyRecovery.h:40-44]()`.

### NullPolyGenerator and PolyNormalizer
- **`NullPolyGenerator`**: Generates null polynomials that evaluate to zero across $\mathbb{Z}/2^k\mathbb{Z}$ domains `[include/cobra/core/NullPolyGenerator.h:1-25]()`.
- **`PolyNormalizer`**: Reduces polynomial expressions into canonical monomial form to facilitate cost reductions and equivalence checks `[lib/core/PolyNormalizer.cpp:1-40]()`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TargetEval["TargetEvaluator"]
        PolyRec["MultivariatePolynomialRecovery"]
        DegEsc["DegreeEscalation"]
        Norm["PolynomialNormalization"]
    end

    subgraph "CodeEntitySpace"
        Eval["Evaluator (include/cobra/core/Simplifier.h)"]
        RecMultivar["RecoverMultivarPoly (include/cobra/core/MultivarPolyRecovery.h)"]
        RecVerify["RecoverAndVerifyPoly (include/cobra/core/MultivarPolyRecovery.h)"]
        NormPoly["NormalizedPoly (include/cobra/core/PolyIR.h)"]
        NullGen["NullPolyGenerator (include/cobra/core/NullPolyGenerator.h)"]
    end

    Eval --> RecMultivar
    RecMultivar --> RecVerify
    RecVerify --> NormPoly
    NormPoly --> NullGen
```

Sources:
- `[include/cobra/core/MultivarPolyRecovery.h:1-46]()`
- `[lib/core/MultivarPolyRecovery.cpp:1-156]()`
- `[include/cobra/core/NullPolyGenerator.h:1-25]()`

---

# Page: Lifting Passes

# Lifting Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/methodology/ast-processing.md](docs/methodology/ast-processing.md)
- [docs/methodology/decomposition.md](docs/methodology/decomposition.md)
- [docs/methodology/lifting.md](docs/methodology/lifting.md)
- [docs/methodology/orchestrator.md](docs/methodology/orchestrator.md)
- [lib/core/AuxVarEliminator.cpp](lib/core/AuxVarEliminator.cpp)
- [lib/core/LiftingPasses.cpp](lib/core/LiftingPasses.cpp)
- [test/core/test_lifting_passes.cpp](test/core/test_lifting_passes.cpp)

</details>



## Purpose and Scope

Lifting passes reduce expression complexity by abstracting complex subexpressions into virtual variables, solving the outer skeleton independently, and substituting the subexpressions back. This page covers the `kLiftedSkeleton` pipeline, arithmetic atom lifting, repeated subexpression lifting, `LiftedBinding`, `LiftedSubstituteCont`, `RunPrepareLiftedOuterSolve`, and `ResolveLiftedSubstitute` [docs/methodology/lifting.md:1-74](), [test/core/test_lifting_passes.cpp:1-193]().

Sources: [docs/methodology/lifting.md:1-74](), [test/core/test_lifting_passes.cpp:1-193]()

---

## Lifting Pipeline Overview

The lifting pipeline follows a fan-out/join pattern where an expression is decomposed into an outer skeleton and multiple inner bindings.

### Data Flow and Lifecycle
1. **Detection**: `kLiftArithmeticAtoms` or `kLiftRepeatedSubexpressions` identifies candidates in a `kFoldedAst` [docs/methodology/orchestrator.md:92-93]().
2. **Abstraction**: Subexpressions are replaced by virtual variables ($v_0, v_1, \dots$). A `LiftedSkeletonPayload` is created containing the skeleton and a set of `LiftedBinding` objects [lib/core/ContinuationTypes.h:88-96]().
3. **Outer Solve**: The skeleton is sent to the scheduler. `RunPrepareLiftedOuterSolve` prepares it for signature-based solvers [lib/core/OrchestratorPasses.h:139]().
4. **Continuation**: A `LiftedSubstituteCont` stores the original context and bindings [lib/core/ContinuationTypes.h:97-105]().
5. **Resolution**: Once the skeleton is simplified, `ResolveLiftedSubstitute` replaces virtual variables with subexpressions and verifies the result in the original variable space [lib/core/ContinuationTypes.h:109]().

### Component Mapping Diagram

Title: Lifting Component Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Atom["ArithmeticAtom"]
        NL_Repeat["RepeatedSubtree"]
        NL_Skel["Skeleton"]
        NL_Subst["VariableSubstitution"]
    end

    subgraph "Code Entity Space"
        NL_Atom --> CE_Atom["kLiftArithmeticAtoms"]
        NL_Repeat --> CE_Repeat["kLiftRepeatedSubexpressions"]
        NL_Skel --> CE_Skel["LiftedSkeletonPayload"]
        NL_Subst --> CE_Subst["LiftedSubstituteCont"]
    end

    CE_Atom --> SRC_Lift["lib/core/LiftingPasses.cpp"]
    CE_Repeat --> SRC_Lift
    CE_Skel --> SRC_Cont["lib/core/ContinuationTypes.h"]
    CE_Subst --> SRC_Cont
```
Sources: [lib/core/LiftingPasses.cpp:1-178](), [test/core/test_lifting_passes.cpp:28-125]()

---

## Arithmetic Atom Lifting

**Pass ID**: `kLiftArithmeticAtoms`  
**Applicability**: Expressions where `kSfHasBitwiseOverArith` is set [docs/methodology/ast-processing.md:43]().

This pass targets pure arithmetic subexpressions (`Add`, `Mul`, `Neg`, `Constants`, `Variables`) that appear as direct children of bitwise operators (`And`, `Or`, `Xor`, `Not`) [lib/core/LiftingPasses.cpp:25-41]().

### Implementation Details
- **Identification**: `CollectLiftableAtoms` performs a recursive AST traversal. If a node satisfies `IsPureArithmetic` and its parent is `IsBitwiseKind`, it is marked as a `LiftCandidate` [lib/core/LiftingPasses.cpp:55-81]().
- **Deduplication**: `DeduplicateAtoms` groups identical arithmetic atoms using structural hashes and rendered string comparisons so that identical subtrees share a single virtual variable [lib/core/LiftingPasses.cpp:83-140]().
- **Transformation**: `ReplaceAtomsWithVirtual` constructs a new AST where lifted subtrees are replaced by `Expr::Variable(vi)` [lib/core/LiftingPasses.cpp:154-178]().

Sources: [lib/core/LiftingPasses.cpp:25-178](), [test/core/test_lifting_passes.cpp:28-170]()

---

## Repeated Subexpression Lifting

**Pass ID**: `kLiftRepeatedSubexpressions`  
**Applicability**: ASTs containing structural redundancy regardless of operator type.

Unlike atom lifting, this pass targets non-leaf subtrees that appear multiple times in the AST to reduce weighted size and simplify solver search spaces [docs/methodology/lifting.md:35-45]().

### Selection Heuristics
- **Size Threshold**: Subtrees must have at least 4 AST nodes (`kMinRepeatSize`) and appear 2 or more times [docs/methodology/lifting.md:42]().
- **Greedy Selection**: Candidates are sorted by occurrence count, size, and pre-order position, selecting a non-overlapping subset [docs/methodology/lifting.md:42]().
- **Variable Limits**: The combined count of original and virtual variables must not exceed `max_vars` (default 16) [docs/methodology/lifting.md:30]().

Sources: [docs/methodology/lifting.md:35-45](), [test/core/test_lifting_passes.cpp:173-302]()

---

## The kLiftedSkeleton Pipeline

Once an expression is lifted, it enters the `kLiftedSkeleton` pipeline to solve the outer skeleton.

### Outer Solve Preparation
`RunPrepareLiftedOuterSolve` transitions the `kLiftedSkeleton` item into a `kFoldedAst` or `kSignatureState` item [docs/methodology/lifting.md:49-60](). It constructs an outer evaluator treating virtual variables as independent inputs while retaining the original evaluator for downstream validation [docs/methodology/lifting.md:54-60]().

### Resolution and Verification
When a simplified skeleton candidate is found, `ResolveLiftedSubstitute` processes the `LiftedSubstituteCont` continuation [docs/methodology/lifting.md:65-74]().

### Substitution and Verification Mapping

Title: Substitution and Verification Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Subst["VirtualVariableSubstitution"]
        NL_Remap["VariableIndexRemapping"]
        NL_Verify["FullWidthVerification"]
    end

    subgraph "Code Entity Space"
        NL_Subst --> CE_Subst["LiftedSubstituteCont"]
        NL_Remap --> CE_Remap["ResolveLiftedSubstitute"]
        NL_Verify --> CE_Verify["FullWidthCheckEval"]
    end

    CE_Subst --> SRC_Cont["lib/core/ContinuationTypes.h"]
    CE_Remap --> SRC_Sig["lib/core/SignaturePasses.cpp"]
    CE_Verify --> SRC_Eval["lib/core/SignatureEval.h"]
```
Sources: [docs/methodology/lifting.md:65-74](), [test/core/test_lifting_passes.cpp:28-57]()

---

## Key Data Structures

### LiftedBinding
Stores metadata for a single lifted sub-expression:
- `kind`: `kArithmeticAtom` or `kRepeatedSubexpression` [docs/methodology/lifting.md:24]().
- `subtree`: The removed `Expr` tree [docs/methodology/lifting.md:27]().
- `outer_var_index`: Assigned virtual variable index in the outer skeleton.

### LiftedSubstituteCont
Continuation object bridging the sub-solve back to the main pipeline:
- `bindings`: Collection of `LiftedBinding` instances [docs/methodology/lifting.md:55]().
- `original_eval`: Evaluator for the un-lifted expression used for final validation [docs/methodology/lifting.md:57]().
- `source_sig`: Signature of the original expression [docs/methodology/lifting.md:58]().

Sources: [docs/methodology/lifting.md:24-60](), [test/core/test_lifting_passes.cpp:28-97]()

---

# Page: Verification and Correctness

# Verification and Correctness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/SelfCheck.h](include/cobra/core/SelfCheck.h)
- [lib/core/OrchestratorPasses.cpp](lib/core/OrchestratorPasses.cpp)
- [lib/core/VerifyCandidate.cpp](lib/core/VerifyCandidate.cpp)
- [test/core/test_residual_solver_passes.cpp](test/core/test_residual_solver_passes.cpp)

</details>



Verification is a critical phase in the CoBRA pipeline that ensures simplified expressions are semantically equivalent to the original input. Because MBA simplification often involves complex transformations—such as Change of Basis (CoB) butterfly transforms, polynomial recovery, and meet-in-the-middle template searches—CoBRA employs a multi-tiered verification strategy ranging from probabilistic sampling to formal equivalence proofs.

The verification state of any `WorkItem` is tracked via the `VerificationState` enum, which transitions from `kUnverified` to either `kVerified` or `kRejected` based on the outcome of the verification passes [lib/core/VerifyCandidate.cpp:47-47]().

### Verification Overview

CoBRA uses three primary mechanisms to validate correctness:
1.  **Signature Checking**: Comparing the 1-bit boolean signature vectors of the original and simplified expressions.
2.  **Spot-Check/Full-Width Verification**: Sampling random 64-bit inputs to detect arithmetic discrepancies that 1-bit signatures might miss.
3.  **Formal Verification (Optional)**: Using the Z3 SMT solver to prove equivalence across the entire bitvector space.

### System Architecture for Verification

The following diagram illustrates how verification entities interact within the `Orchestrator` and `DecompositionEngine`.

**Verification Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Input Expression"]
        Candidate["Simplification Candidate"]
        Result["Verified Result"]
    end

    subgraph "Code Entity Space"
        Evaluator["Evaluator Class"]
        VerifyPass["RunVerifyCandidate()"]
        FullWidth["FullWidthCheckEval()"]
        SigCheck["SignatureCheck()"]
        Z3Verify["Z3Verify()"]
        
        Input --> SigCheck
        SigCheck --> Candidate
        Candidate --> VerifyPass
        VerifyPass --> FullWidth
        FullWidth -- "Optional" --> Z3Verify
        Z3Verify --> Result
    end

    style Input stroke-dasharray: 5 5
    style Candidate stroke-dasharray: 5 5
    style Result stroke-dasharray: 5 5
```
Sources: [lib/core/VerifyCandidate.cpp:7-16]()

---

### Spot-Check and Full-Width Verification
This is the default verification path enabled via `Options::spot_check` [include/cobra/core/Simplifier.h:20-20](). It handles cases where an expression was simplified in a reduced variable space (after `EliminateAuxVars`) and must be validated against the original high-dimensional input.

Key components include:
*   **`FullWidthCheckEval`**: Performs random 64-bit input sampling to find counter-examples.
*   **`VerifyInOriginalSpace`**: Maps variables from the simplified "real" space back to the original input indices to ensure global correctness [lib/core/VerifyCandidate.cpp:32-34]().
*   **`RunVerifyCandidate`**: An orchestrator pass that consumes `CandidatePayload` items and promotes them to `kVerified` state if they pass full-width checks [lib/core/VerifyCandidate.cpp:36-58]().
*   **`SelfCheckSemilinear`**: Validates semilinear reconstructed structures against original IR [include/cobra/core/SelfCheck.h:15-18]().

For details, see [Spot-Check and Full-Width Verification](#4.1).

Sources: [lib/core/VerifyCandidate.cpp:7-70](), [include/cobra/core/SelfCheck.h:1-20]()

### Z3 Formal Equivalence Verification
For users requiring absolute certainty, CoBRA integrates with the Z3 SMT solver. This path is used to prove that two expressions are equivalent for all possible inputs of a given bitwidth.

Key components include:
*   **`Z3Verify`**: The primary entry point for coefficient-based equivalence proofs.
*   **`Z3VerifyExprs`**: Directly converts two `Expr` ASTs into Z3 bitvector expressions for comparison.
*   **`cobra-verify` library**: A dedicated library for managing SMT solver interactions and timeouts.

For details, see [Z3 Formal Equivalence Verification](#4.2).

Sources: [lib/core/VerifyCandidate.cpp:7-70]()

### Signature and Evaluator Mechanics
The `Evaluator` class is the workhorse of the verification system. It can evaluate expressions using either a lambda-based functional approach or a `CompiledExpr` for high-performance stack-based execution [include/cobra/core/Evaluator.h:33-75]().

**Verification Logic Flow**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NLStart["Simplify Request"]
        NLCand["Candidate Generated"]
        NLDone["Verified Candidate"]
    end

    subgraph "Code Entity Space"
        Classify["ClassifyAst"] --> Sig["Evaluate Signature"]
        Sig --> Aux["EliminateAuxVars()"]
        Aux --> Simplify["Simplification Passes"]
        Simplify --> Verify["RunVerifyCandidate()"]
        Verify -- "needs_original_space == true" --> FullWidth["VerifyInOriginalSpace()"]
        Verify -- "needs_original_space == false" --> Mark["Mark kVerified"]
        FullWidth -- "Passed" --> Mark
        FullWidth -- "Failed" --> Reject["Mark kRejected"]
    end
```
Sources: [lib/core/VerifyCandidate.cpp:7-70]()

### Verification States
The orchestrator uses the `VerificationState` enum to manage the lifecycle of a candidate:
*   `kUnverified`: The initial state of a newly generated candidate.
*   `kVerified`: The candidate has passed either `FullWidthCheckEval` or Z3 verification.
*   `kRejected`: A counter-example was found; the candidate is discarded [lib/core/VerifyCandidate.cpp:61-67]().

Sources: [lib/core/VerifyCandidate.cpp:47-67]()

---

# Page: Spot-Check and Full-Width Verification

# Spot-Check and Full-Width Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/AuxVarEliminator.h](include/cobra/core/AuxVarEliminator.h)
- [include/cobra/core/CoefficientSplitter.h](include/cobra/core/CoefficientSplitter.h)
- [include/cobra/core/CompiledExpr.h](include/cobra/core/CompiledExpr.h)
- [include/cobra/core/Evaluator.h](include/cobra/core/Evaluator.h)
- [include/cobra/core/SelfCheck.h](include/cobra/core/SelfCheck.h)
- [include/cobra/core/SignatureChecker.h](include/cobra/core/SignatureChecker.h)
- [include/cobra/core/SignatureEval.h](include/cobra/core/SignatureEval.h)
- [lib/core/CompiledExpr.cpp](lib/core/CompiledExpr.cpp)
- [lib/core/SignatureChecker.cpp](lib/core/SignatureChecker.cpp)
- [lib/core/SignatureEval.cpp](lib/core/SignatureEval.cpp)
- [test/core/test_self_check.cpp](test/core/test_self_check.cpp)

</details>



This page documents the default verification pipeline in CoBRA. Verification ensures that a simplified expression is semantically equivalent to the original input across the entire input space (or the specific bitwidth of the expression). CoBRA employs a multi-tiered approach: signature-based spot-checks for rapid rejection of invalid candidates, followed by randomized full-width sampling via `FullWidthCheckEval` for final validation.

Sources: `include/cobra/core/SignatureChecker.h:1-67]`, `include/cobra/core/Evaluator.h:1-120]()`

---

## Verification Workflow and State

Verification status is tracked via the `VerificationState` enum, which transitions an expression from an unverified candidate to either a verified result or a rejected attempt.

| State | Description |
| :--- | :--- |
| `kUnverified` | The default state for newly produced candidates from a pass. |
| `kVerified` | The candidate has passed full-width randomized sampling. |
| `kRejected` | The candidate has failed verification and should be discarded. |

Sources: `lib/core/VerifyCandidate.cpp:7-70]()`

### Verification Data Flow

The following diagram illustrates how a candidate moves through the verification stages within the Orchestrator.

**Orchestrator Verification Flow**
```mermaid
graph TD
    subgraph "Pass_Execution"
        CandidatePayload["CandidatePayload"] -->|"needs_original_space_verification == true"| VerifyCandidatePass["VerifyCandidatePass"]
        CandidatePayload -->|"needs_original_space_verification == false"| SignatureCheck["SignatureCheck"]
    end

    subgraph "Verification_Logic"
        VerifyCandidatePass --> VerifyInOriginalSpace["VerifyInOriginalSpace"]
        VerifyInOriginalSpace --> FullWidthCheckEval["FullWidthCheckEval"]
        FullWidthCheckEval --> RandomSampling["RandomSampling"]
    end

    RandomSampling -->|Success| V["VerificationState::kVerified"]
    RandomSampling -->|Failure| R["VerificationState::kRejected"]
```
Sources: `lib/core/VerifyCandidate.cpp:7-70]`, `lib/core/AuxVarEliminator.cpp:71-90]()`

---

## SignatureChecker and Probe Strategies

The `SignatureChecker` subsystem provides multiple granularities of semantic checks, ranging from exhaustive `{0,1}` checks (`SignatureCheck`) to randomized full-width checks (`FullWidthCheck` and `FullWidthCheckEval`) [include/cobra/core/SignatureChecker.h:32-61]().

### Probe Counts and Gates
CoBRA defines two standard probe count constants to balance performance and coverage:
*   `kDefaultProbeCount` (`8`): Sufficient for shape-deterministic rewrites where randomized sampling exercises full-width modular arithmetic [include/cobra/core/SignatureChecker.h:10-15]().
*   `kResidualGateProbeCount` (`64`): A strengthened probe count for post-solver verification gates (such as the boundary between numeric solvers and candidate emission) to catch boolean-correct but full-width-incorrect false positives [include/cobra/core/SignatureChecker.h:17-24]().

### Adversarial and Derived Probes
To maximize bug-finding capability during random sampling, CoBRA constructs a structured set of test vectors using `Splitmix64` PRNG state updates and adversarial boundary values (e.g., `0`, `1`, `kMask`, `kMask - 1`, power-of-two boundaries, and constants extracted from the expression AST) [lib/core/SignatureChecker.cpp:18-122]().

Sources: `include/cobra/core/SignatureChecker.h:1-67]`, `lib/core/SignatureChecker.cpp:1-173]()`

---

## Evaluator and CompiledExpr Integration

Verification relies heavily on the `Evaluator` class and compiled execution programs to compute reference values efficiently [include/cobra/core/Evaluator.h:61-120](), `include/cobra/core/CompiledExpr.h:17-33]()`.

### Compiled Execution Paths
`CompiledExpr` flattens an `Expr` AST into an instruction vector (`EvalInstr`), eliminating virtual dispatch and tree-walking overhead during repeated sampling [include/cobra/core/CompiledExpr.h:11-33](). `CompileExpr` translates nodes bottom-up into a stack-based evaluation program [lib/core/CompiledExpr.cpp:18-102]().

**Verification Code Entity Map**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        OriginalGroundTruth["Original Ground Truth"]
        RandomSampling["Randomized Sampling"]
        VariableRemapping["Variable Remapping"]
    end

    subgraph "Code_Entity_Space"
        Evaluator["cobra::Evaluator"]
        CompiledExpr["cobra::CompiledExpr"]
        CompileExpr["cobra::CompileExpr"]
        FullWidthCheckEval["cobra::FullWidthCheckEval"]
        Remap["Evaluator::Remap"]
    end

    OriginalGroundTruth --> Evaluator
    OriginalGroundTruth --> CompiledExpr
    CompiledExpr --> CompileExpr
    RandomSampling --> FullWidthCheckEval
    VariableRemapping --> Remap
```
Sources: `include/cobra/core/Evaluator.h:61-120]`, `include/cobra/core/CompiledExpr.h:17-33]`, `lib/core/CompiledExpr.cpp:18-102]()`

---

## VerifyCandidate Pass

The `RunVerifyCandidate` function is a dedicated orchestrator pass that handles candidates requiring original-space verification [lib/core/VerifyCandidate.cpp:7-70](). This occurs when a technique simplifies an expression by eliminating spurious variables or lifting sub-expressions.

### Implementation Steps
1. **Guard Check**: Confirms the payload is a `CandidatePayload` with `needs_original_space_verification` enabled [lib/core/VerifyCandidate.cpp:9-16]().
2. **Original Space Execution**: Invokes `internal::VerifyInOriginalSpace` against `ctx.evaluator` [lib/core/VerifyCandidate.cpp:32-34]().
3. **State Promotion**: Promotes valid candidates to `VerificationState::kVerified` [lib/core/VerifyCandidate.cpp:37-47]().
4. **Rejection Handling**: Marks invalid candidates with `ReasonCategory::kVerifyFailed` [lib/core/VerifyCandidate.cpp:64-67]().

Sources: `lib/core/VerifyCandidate.cpp:7-70]()`

---

## Self-Check (Semilinear Verification)

For the `kSemilinearNormalizedIr` pipeline, CoBRA uses a specialized `SelfCheckSemilinear` routine to verify that bitwise atom reconstruction (`ReconstructMaskedAtoms`) preserves the mathematical semantics of the `SemilinearIR` [include/cobra/core/SelfCheck.h:15-18](), `test/core/test_self_check.cpp:10-52]`.

### Verification Logic
1. **Re-normalization**: Passes the reconstructed `Expr` back through `NormalizeToSemilinear` [test/core/test_self_check.cpp:12-16]().
2. **Constant & Coefficient Comparison**: Asserts that constant offsets and atom coefficient maps match exactly between the original IR and the reconstruction [include/cobra/core/SelfCheck.h:15-18]().

**SelfCheck Semilinear Implementation Map**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SemilinearVerification["Semilinear Verification"]
        AtomReconstruction["Atom Reconstruction"]
    end

    subgraph "Code_Entity_Space"
        IR["cobra::SemilinearIR"]
        Norm["cobra::NormalizeToSemilinear"]
        Reconstruct["cobra::ReconstructMaskedAtoms"]
        SelfCheck["cobra::SelfCheckSemilinear"]
    end

    SemilinearVerification --> SelfCheck
    AtomReconstruction --> Reconstruct
    Reconstruct --> IR
    SelfCheck --> Norm
```
Sources: `include/cobra/core/SelfCheck.h:1-20]`, `test/core/test_self_check.cpp:1-52]()`

---

## Summary of Verification Flags

| Flag | Meaning |
| :--- | :--- |
| `needs_original_space_verification` | Set when a pass reduces variable counts or lifts sub-expressions, signaling that the candidate must be mapped back to original input variables. |
| `spot_check` | An option in `cobra::Options` enabling or disabling randomized sampling during simplification. |

Sources: `lib/core/VerifyCandidate.cpp:14-14]`, `include/cobra/core/Simplifier.h:20-20`()

---

# Page: Z3 Formal Equivalence Verification

# Z3 Formal Equivalence Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [include/cobra/core/StructureRecovery.h](include/cobra/core/StructureRecovery.h)
- [include/cobra/verify/Z3Verifier.h](include/cobra/verify/Z3Verifier.h)
- [lib/verify/Z3Verifier.cpp](lib/verify/Z3Verifier.cpp)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [test/verify/test_dataset_z3.cpp](test/verify/test_dataset_z3.cpp)
- [test/verify/test_msimba_groundtruth.cpp](test/verify/test_msimba_groundtruth.cpp)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



CoBRA provides an optional formal verification path using the Z3 Theorem Prover to complement its internal `FullWidthCheckEval` (randomized sampling) mechanism. This path allows for rigorous equivalence proofs between obfuscated input expressions and simplified output expressions using bit-vector theory.

## Purpose and Scope

Formal verification in CoBRA is implemented in the `cobra-verify` library. It provides two primary verification strategies:
1.  **Coefficient-Based Verification (`Z3Verify`)**: Proves equivalence between a set of Change-of-Basis (CoB) coefficients (representing the affine reconstruction) and a simplified `Expr` tree [include/cobra/verify/Z3Verifier.h:21-25]().
2.  **Expression-to-Expression Verification (`Z3VerifyExprs`)**: Proves equivalence between two arbitrary `Expr` trees without requiring intermediate CoB coefficients [include/cobra/verify/Z3Verifier.h:29-33]().

Z3 support is optional and enabled via the `COBRA_ENABLE_Z3` CMake option. When enabled, users can invoke formal verification from the command line using the `--verify` flag (`cobra-cli --verify`) [tools/cobra-cli/main.cpp:28]().

Title: Natural Language to Code Entity Space (Verification Subsystem)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Coefficient-Based Verification"]
        NL2["Expression-To-Expression Verification"]
        NL3["AST Node Translation"]
    end

    subgraph "CodeEntitySpace"
        CE1["cobra::Z3Verify"]
        CE2["cobra::Z3VerifyExprs"]
        CE3["cobra::BuildZ3Expr"]
        CE4["cobra::BuildOriginalFromCoeffs"]
        CE5["cobra::Z3VerifyResult"]
    end

    NL1 --> CE1
    NL1 --> CE4
    NL2 --> CE2
    NL3 --> CE3
    CE1 --> CE5
    CE2 --> CE5
```
Sources: `include/cobra/verify/Z3Verifier.h:11-33`, `lib/verify/Z3Verifier.cpp:14-163`

---

## Data Flow and Core Entities

The verification process translates CoBRA's internal `Expr` AST and coefficient vectors into Z3 bit-vector (BV) logic assertions, querying the satisfiability of their negation (inequivalence).

| Concept | Code Entity | Description |
| :--- | :--- | :--- |
| Verification Result | `cobra::Z3VerifyResult` | Struct containing `equivalent` status, `timed_out` flag, and `counterexample` string [include/cobra/verify/Z3Verifier.h:11-16](). |
| AST Translator | `cobra::BuildZ3Expr` | Recursive function converting `Expr` nodes to `Z3_ast` bit-vector operations [lib/verify/Z3Verifier.cpp:14-67](). |
| CoB Reconstructor | `cobra::BuildOriginalFromCoeffs` | Rebuilds the original polynomial from CoB coefficients using Z3 sum-of-products [lib/verify/Z3Verifier.cpp:73-100](). |
| Equivalence Prover | `cobra::Z3Verify` | Main entry point for proving CoB-based equivalence [lib/verify/Z3Verifier.cpp:104-154](). |
| Tree Prover | `cobra::Z3VerifyExprs` | Main entry point for comparing two `Expr` trees [lib/verify/Z3Verifier.cpp:156-206](). |

Title: Z3 Equivalence Query Construction
```mermaid
graph TD
    subgraph "CoBRACoreSpace"
        A["cobra::Expr / CoB Coeffs"]
        B["cobra::Expr (Simplified)"]
    end

    subgraph "Z3Translation"
        A -->|"cobra::BuildOriginalFromCoeffs / cobra::BuildZ3Expr"| C["Z3_ast (Original)"]
        B -->|"cobra::BuildZ3Expr"| D["Z3_ast (Simplified)"]
    end

    subgraph "SolverLogic"
        C & D --> E["Z3_mk_eq(ctx, Original, Simplified)"]
        E --> F["Z3_mk_not(ctx, Eq)"]
        F --> G["Z3_solver_assert(ctx, Solver, Neq)"]
        G --> H["Z3_solver_check(ctx, Solver)"]
    end

    H -->|UNSAT| I["equivalent = true"]
    H -->|SAT| J["equivalent = false + counterexample"]
    H -->|UNKNOWN| K["timed_out = true"]
```
Sources: `lib/verify/Z3Verifier.cpp:122-148`, `include/cobra/verify/Z3Verifier.h:11-16`

---

## Implementation Details

### AST Translation (`BuildZ3Expr`)
The translator maps `Expr::Kind` enumerations to their corresponding Z3 bit-vector API calls:
*   `kAdd` &rarr; `Z3_mk_bvadd` [lib/verify/Z3Verifier.cpp:28]()
*   `kMul` &rarr; `Z3_mk_bvmul` [lib/verify/Z3Verifier.cpp:33]()
*   `kAnd` &rarr; `Z3_mk_bvand` [lib/verify/Z3Verifier.cpp:38]()
*   `kOr` &rarr; `Z3_mk_bvor` [lib/verify/Z3Verifier.cpp:43]()
*   `kXor` &rarr; `Z3_mk_bvxor` [lib/verify/Z3Verifier.cpp:48]()
*   `kNot` &rarr; `Z3_mk_bvnot` [lib/verify/Z3Verifier.cpp:52]()
*   `kNeg` &rarr; `Z3_mk_bvneg` [lib/verify/Z3Verifier.cpp:56]()
*   `kShr` &rarr; `Z3_mk_bvlshr` [lib/verify/Z3Verifier.cpp:63]()

### CoB Reconstruction (`BuildOriginalFromCoeffs`)
This function reconstructs the original affine expression from the coefficient vector. It iterates through all $2^n$ possible subsets of variables (represented by bitmask `i`), building a term for each non-zero coefficient:
1.  Identifies variables in the subset via bitmask [lib/verify/Z3Verifier.cpp:86-87]().
2.  Creates an AND-product of those variables [lib/verify/Z3Verifier.cpp:91]().
3.  Multiplies the product by the coefficient [lib/verify/Z3Verifier.cpp:96]().
4.  Adds the term to the running sum [lib/verify/Z3Verifier.cpp:97]().

### Solver Configuration
Verification uses a configurable timeout (default 500ms) to prevent the orchestrator from hanging on complex non-linear expressions [include/cobra/verify/Z3Verifier.h:24](). The timeout is passed to Z3 configuration parameters via `Z3_set_param_value` [lib/verify/Z3Verifier.cpp:110]().

Sources: `lib/verify/Z3Verifier.cpp:14-154`, `include/cobra/verify/Z3Verifier.h:21-25`

---

## Verification in Testing

The Z3 verification path is utilized in the dataset benchmark suite (`test/verify/test_dataset_z3.cpp`) to validate simplification correctness across hundreds of benchmark expressions.

Title: Z3 Dataset Verification Test Flow
```mermaid
graph LR
    subgraph "TestEntitySpace"
        T["test_dataset_z3.cpp"]
        R["run_z3_verify"]
    end

    subgraph "VerificationPipeline"
        P["ParseToAst"] --> F["FoldConstantBitwise"]
        F --> S["Simplify"]
        S --> V["Z3VerifyExprs"]
    end

    T --> R
    R --> P
    V -->|"cobra::Z3VerifyResult"| R
```
Sources: `test/verify/test_dataset_z3.cpp:49-124`, `test/verify/test_dataset_z3.cpp:132-150`

### Handling Variable Mapping
When verifying simplified expressions, the test suite accounts for variable reduction. If the simplifier eliminates spurious variables, `BuildVarSupport` and `RemapVarIndices` align the simplified expression's variable indices with the original variable space before invoking Z3 [test/verify/test_dataset_z3.cpp:98-102]().

### Performance Considerations
Z3 bit-vector solving at 64-bit is computationally intensive for high-degree multiplication or complex mixed products. 
*   **Timeouts**: For difficult datasets like MSiMBA, the timeout is elevated (e.g., to 60,000ms) [test/verify/test_dataset_z3.cpp:148]().
*   **Manual Execution**: These verification tests are decoupled from standard fast CI runs and executed explicitly via test binaries [test/verify/test_dataset_z3.cpp:129-130]().

Sources: `test/verify/test_dataset_z3.cpp:49-150`, `test/verify/test_dataset_z3.cpp:98-102`

---

# Page: LLVM Pass Plugin

# LLVM Pass Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/llvm/CobraPass.h](include/cobra/llvm/CobraPass.h)
- [lib/llvm/CobraPass.cpp](lib/llvm/CobraPass.cpp)
- [test/llvm/test_cost_gate.ll](test/llvm/test_cost_gate.ll)
- [test/llvm/test_var_elim.ll](test/llvm/test_var_elim.ll)

</details>



The CoBRA LLVM Pass Plugin provides an optional integration layer that allows CoBRA's simplification engine to operate directly on LLVM IR. It identifies Mixed Boolean-Arithmetic (MBA) subtrees within LLVM functions, converts them into CoBRA's internal `Expr` AST, simplifies them using the core orchestrator, and reconstructs the optimized IR.

The plugin is built as a loadable `MODULE` named `CobraPass` [lib/llvm/CMakeLists.txt:5-9](). It targets the modern LLVM New Pass Manager and can be used with `opt` or `clang` via the `-cobra-simplify` pass name [lib/llvm/CobraPass.cpp:151-167]().

### System Architecture Overview

The following diagram illustrates how the LLVM-specific components bridge the gap between LLVM IR and the CoBRA core simplification logic.

**LLVM Integration Data Flow**
```mermaid
graph TD
    subgraph "LLVM Space"
        F["llvm::Function"] --> Det["MBADetector::DetectMbaCandidates"]
        Det --> Cand["MBACandidate"]
        Recon["IRReconstructor::ReconstructIr"] --> F
    end

    subgraph "CoBRA Core Space"
        Cand -- "Expr AST + Evaluator" --> Simp["Simplifier::Simplify()"]
        Simp -- "Simplified Expr" --> Recon
    end

    subgraph "Logic Mapping"
        Cand_Logic["MBACandidate"] --- MBAC["MBACandidate (lib/llvm/MBADetector.h)"]
        Recon_Logic["ReconstructIr"] --- RIR["ReconstructIr (lib/llvm/IRReconstructor.h)"]
        Det_Logic["DetectMbaCandidates"] --- DMC["DetectMbaCandidates (lib/llvm/MBADetector.h)"]
    end
```
Sources: [lib/llvm/MBADetector.h:16-34](), [lib/llvm/CobraPass.cpp:38-55]()

### Core Components

The integration is divided into three primary functional areas:

#### 1. CobraPass: LLVM Function Pass
The `CobraPass` class implements the `run` method required by `llvm::PassInfoMixin` [include/cobra/llvm/CobraPass.h:7-14](). It manages the high-level workflow, cost gating via `IsBetter`, variable remapping, and iterative Dead Code Elimination (DCE) [lib/llvm/CobraPass.cpp:38-146]().

For details, see [CobraPass: LLVM Function Pass](#5.1).

#### 2. MBADetector
The `MBADetector` performs a post-order scan of function blocks to identify MBA expressions [lib/llvm/MBADetector.h:27-29](). It handles complex IR patterns including PHI transparency, cross-block trees, and candidate extraction into an `MBACandidate` struct [lib/llvm/MBADetector.h:16-25]().

#### 3. IRReconstructor
The `IRReconstructor` takes the simplified `Expr` tree produced by CoBRA and generates equivalent LLVM IR using `llvm::IRBuilder` [lib/llvm/CobraPass.cpp:107-108](). It maps internal variables back to original values and handles modular arithmetic semantics [lib/llvm/CobraPass.cpp:93-105]().

For details on detection and reconstruction, see [MBADetector and IRReconstructor](#5.2).

### Component Interaction

The following diagram maps the LLVM-specific classes to their roles in the transformation pipeline.

**LLVM Pass Entity Map**
```mermaid
graph LR
    subgraph "Input Analysis"
        D["DetectMbaCandidates"] -- "extracts" --> C["MBACandidate"]
    end

    subgraph "Transformation"
        P["CobraPass::run"] -- "manages" --> D
        P -- "validates" --> CG["Cost Gate (IsBetter)"]
        P -- "executes" --> S["Simplify (Core)"]
    end

    subgraph "Output Generation"
        R["ReconstructIr"] -- "emits" --> IR["LLVM IR Instructions"]
        P -- "cleans" --> DCE["Iterative DCE Loop"]
    end

    C -- "input to" --> S
    S -- "output to" --> CG
    CG -- "if better" --> R
```
Sources: [lib/llvm/CobraPass.cpp:38-146](), [lib/llvm/MBADetector.h:16-34]()

### Statistics and Monitoring
The plugin tracks its effectiveness via LLVM Statistics (`-stats`):
* `NumCandidates`: Total MBA subtrees identified [lib/llvm/CobraPass.cpp:30]().
* `NumSimplified`: Number of expressions successfully reduced and replaced [lib/llvm/CobraPass.cpp:31]().
* `NumSkippedCost`: Candidates where simplification was possible, but the result was not "better" than the original [lib/llvm/CobraPass.cpp:32]().
* `NumSkippedUnsupported`: Candidates that the core engine could not simplify [lib/llvm/CobraPass.cpp:33]().

Sources:
- [lib/llvm/CobraPass.cpp:30-33]()
- [lib/llvm/CobraPass.cpp:37-146]()
- [include/cobra/llvm/CobraPass.h:7-23]()
- [lib/llvm/MBADetector.h:16-34]()

---

# Page: CobraPass: LLVM Function Pass

# CobraPass: LLVM Function Pass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/llvm/CobraPass.h](include/cobra/llvm/CobraPass.h)
- [lib/llvm/CobraPass.cpp](lib/llvm/CobraPass.cpp)
- [test/llvm/test_cost_gate.ll](test/llvm/test_cost_gate.ll)
- [test/llvm/test_semilinear.ll](test/llvm/test_semilinear.ll)
- [test/llvm/test_var_elim.ll](test/llvm/test_var_elim.ll)

</details>



The `CobraPass` is an LLVM function-level pass that integrates the CoBRA simplification engine into the LLVM optimization pipeline. It identifies Mixed Boolean-Arithmetic (MBA) expressions within LLVM IR, simplifies them using CoBRA's core algorithms, and reconstructs the simplified results back into the IR.

### Overview and Implementation

The pass is implemented as a standard LLVM `PassInfoMixin` [include/cobra/llvm/CobraPass.h:7-23](). It operates by scanning a function for MBA candidates, invoking the `Simplify` orchestrator, and performing a cost-benefit analysis before replacing original instructions.

#### Execution Flow

The `CobraPass::run` method follows a structured pipeline:
1.  **Detection**: Calls `DetectMbaCandidates` to find subgraphs of instructions representing MBA expressions [lib/llvm/CobraPass.cpp:41]().
2.  **Simplification**: For each candidate, it populates `Options` (including the `evaluator` for full-width verification) and calls the `Simplify` entry point [lib/llvm/CobraPass.cpp:45-55]().
3.  **Cost Gating**: Before replacement, it compares the `ExprCost` of the original AST against the simplified result using `IsBetter` [lib/llvm/CobraPass.cpp:78-88]().
4.  **Reconstruction**: If the simplified form is better, it uses `ReconstructIr` to generate new LLVM instructions [lib/llvm/CobraPass.cpp:107-108]().
5.  **Cleanup**: After processing all candidates, it performs an iterative Dead Code Elimination (DCE) to remove instructions from the original, now-unused MBA trees [lib/llvm/CobraPass.cpp:124-143]().

#### High-Level Pass Logic
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Scan Function"]
        B["Simplify Expression"]
        C["Check if Smaller"]
        D["Update IR"]
    end

    subgraph "Code Entity Space"
        A --> B1["DetectMbaCandidates()"]
        B1 --> B2["MBACandidate"]
        B2 --> B3["Simplify()"]
        B3 --> B4["SimplifyOutcome"]
        B4 --> C1["ComputeCost()"]
        C1 --> C2["IsBetter()"]
        C2 --> D1["ReconstructIr()"]
        D1 --> D2["replaceAllUsesWith()"]
    end
```
Sources: [lib/llvm/CobraPass.cpp:38-146](), [include/cobra/core/ExprCost.h:1-30]()

### Data Flow and Variable Remapping

When the simplifier performs auxiliary variable elimination (removing variables that do not contribute to the output), the variable indices in the resulting `Expr` tree may no longer align with the original `MBACandidate::leaf_values`. 

The `CobraPass` handles this by building a `var_map` [lib/llvm/CobraPass.cpp:93-105](). This map translates the simplified `Expr::Kind::kVariable` indices back to the original LLVM `Value *` pointers stored in the candidate.

#### IR Reconstruction Data Flow
```mermaid
graph LR
    subgraph "Simplification Result"
        E["Expr (Simplified)"]
        RV["real_vars (Names)"]
    end

    subgraph "Original Context"
        CN["cand.var_names"]
        CV["cand.leaf_values (LLVM Values)"]
    end

    E -->|Index| VM["var_map Lookup"]
    RV -->|Match Name| VM
    CN -->|Match Name| VM
    VM -->|Original Index| CV
    CV -->|Value| RI["ReconstructIr()"]
    RI -->|New Instruction| IR["LLVM IR"]
```
Sources: [lib/llvm/CobraPass.cpp:93-108]()

### LLVM Statistics

The pass tracks its effectiveness through LLVM's `STATISTIC` macros, which can be viewed via `opt -stats`.

| Statistic | Description |
| :--- | :--- |
| `NumCandidates` | Total number of MBA subgraphs identified by `DetectMbaCandidates` [lib/llvm/CobraPass.cpp:30](). |
| `NumSimplified` | Number of expressions successfully simplified and replaced in the IR [lib/llvm/CobraPass.cpp:31](). |
| `NumSkippedCost` | Candidates where a simplified form was found, but it was not "better" (smaller/cheaper) than the original [lib/llvm/CobraPass.cpp:32](). |
| `NumSkippedUnsupported` | Candidates that the core engine could not simplify or that failed verification [lib/llvm/CobraPass.cpp:33](). |

Sources: [lib/llvm/CobraPass.cpp:30-33](), [lib/llvm/CobraPass.cpp:56-88]()

### LLVM Regression Tests

CoBRA includes integration and regression tests written in LLVM IR (`.ll` files) that exercise specific capabilities of the `CobraPass`:

- **Cost Gate (`test_cost_gate.ll`)**: Verifies that when an expression's simplified form has identical or higher cost (such as a balanced linear sum like `3*x + 5*y + 7*z + 9*w`), `IsBetter` returns false and the pass leaves the IR unmodified [test/llvm/test_cost_gate.ll:1-24]().
- **Variable Elimination (`test_var_elim.ll`)**: Tests expressions containing redundant operations (e.g., `(z - z)`) where variables are eliminated, ensuring index remapping correctly maps variables back to `%x` and `%y` [test/llvm/test_var_elim.ll:1-20]().
- **Semilinear Pipeline (`test_semilinear.ll`)**: Validates that expressions with constants inside bitwise operations (e.g., `(x ^ 16) + 2*(x & 16)`) trigger the semilinear pipeline when passing the AST to `Simplify()` [test/llvm/test_semilinear.ll:1-17]().

Sources: [test/llvm/test_cost_gate.ll:1-24](), [test/llvm/test_var_elim.ll:1-20](), [test/llvm/test_semilinear.ll:1-17]()

### Plugin Registration and Usage

The pass is registered as an LLVM plugin, allowing it to be loaded dynamically into `opt` or `clang`. It registers under the name `cobra-simplify` [lib/llvm/CobraPass.cpp:159]().

#### Usage with `opt`
To run the pass using the `opt` tool:
```bash
opt -load-pass-plugin=libCobraPass.so -passes=cobra-simplify -S input.ll -o output.ll
```
Sources: [lib/llvm/CobraPass.cpp:151-167]()

#### Implementation Details
*   **Cost Gate**: The pass intentionally drops `nuw` (no unsigned wrap) and `nsw` (no signed wrap) flags during reconstruction. Because CoBRA operates on modular arithmetic semantics, it cannot soundly preserve these LLVM-specific wrapping guarantees [lib/llvm/CobraPass.cpp:74-77]().
*   **Iterative DCE**: Replaced MBA trees often leave behind a chain of dead instructions. The pass includes a local DCE loop that iteratively removes instructions with `use_empty()` until no more changes are made [lib/llvm/CobraPass.cpp:124-143]().
*   **Registration**: The `llvmGetPassPluginInfo` function provides the entry point for LLVM's `PassBuilder` to recognize the `cobra-simplify` pipeline element [lib/llvm/CobraPass.cpp:151-167]().

Sources: [lib/llvm/CobraPass.cpp:1-167]()

---

# Page: MBADetector and IRReconstructor

# MBADetector and IRReconstructor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/llvm/IRReconstructor.cpp](lib/llvm/IRReconstructor.cpp)
- [lib/llvm/IRReconstructor.h](lib/llvm/IRReconstructor.h)
- [lib/llvm/MBADetector.cpp](lib/llvm/MBADetector.cpp)
- [lib/llvm/MBADetector.h](lib/llvm/MBADetector.h)
- [test/llvm/CMakeLists.txt](test/llvm/CMakeLists.txt)
- [test/llvm/test_basic.ll](test/llvm/test_basic.ll)
- [test/llvm/test_cross_block.ll](test/llvm/test_cross_block.ll)
- [test/llvm/test_dce.ll](test/llvm/test_dce.ll)
- [test/llvm/test_lshr.ll](test/llvm/test_lshr.ll)
- [test/llvm/test_not.ll](test/llvm/test_not.ll)
- [test/llvm/test_phi_divergent.ll](test/llvm/test_phi_divergent.ll)
- [test/llvm/test_phi_transparent.ll](test/llvm/test_phi_transparent.ll)

</details>



The `MBADetector` and `IRReconstructor` components bridge the gap between LLVM IR and CoBRA's internal `Expr` AST. The detector identifies candidate Mixed Boolean-Arithmetic (MBA) subtrees within LLVM functions, while the reconstructor translates simplified `Expr` trees back into valid LLVM instructions.

Sources: [lib/llvm/MBADetector.h:1-36](), [lib/llvm/IRReconstructor.h:1-23]()

## MBADetector

The `MBADetector` performs a structural scan of LLVM `Function` objects to identify instruction clusters that represent MBA expressions. It uses a post-order traversal of basic blocks and a reverse iteration of instructions within those blocks to ensure that the outermost "root" of an MBA expression is identified and simplified first [lib/llvm/MBADetector.h:27-34]().

### Candidate Identification Logic

The detection process is centered around `DetectMbaCandidates`, which follows these steps:
1. **Block Traversal**: Iterates through blocks in post-order [lib/llvm/MBADetector.h:27-29]().
2. **Instruction Selection**: For each instruction, `IsMbaOpcode` checks if the opcode is a valid MBA operation (e.g., `Add`, `Sub`, `Mul`, `And`, `Or`, `Xor`, `Shl`, `LShr`, `ZExt`, `SExt`) [lib/llvm/MBADetector.cpp:30-46]().
3. **Tree Collection**: If an instruction is a valid MBA opcode, `CollectTree` performs a BFS to find the boundaries of the expression [lib/llvm/MBADetector.cpp:52-60]().
4. **Leaf Identification**: Any value that is not an MBA-supported instruction (or is a variable shift amount in `LShr`) is treated as a leaf node (variable) [lib/llvm/MBADetector.cpp:68-79]().

Sources: [lib/llvm/MBADetector.cpp:30-114](), [lib/llvm/MBADetector.h:16-36]()

### PHI Node Handling and Transparency

CoBRA supports "PHI transparency," allowing it to simplify MBA expressions that span across control-flow joins:
* **Transparent PHIs**: If all incoming values of a `PHINode` are MBA opcodes, the detector treats the PHI as a pass-through, recording a redirect entry in `phi_redirects` [lib/llvm/MBADetector.cpp:83-102]().
* **Divergent PHIs**: If any incoming value is not an MBA opcode or constant, the PHI is treated as a leaf node, stopping tree expansion at that boundary [lib/llvm/MBADetector.cpp:102-106]().

Sources: [lib/llvm/MBADetector.cpp:83-114]()

### MBACandidate Structure

When a candidate is found, it is encapsulated in an `MBACandidate` struct defined in `lib/llvm/MBADetector.h`:

| Field | Description |
| :--- | :--- |
| `root` | The LLVM `Instruction` representing the final result of the MBA [lib/llvm/MBADetector.h:18](). |
| `leaf_values` | A vector of LLVM `Value*` that serve as the inputs (variables) to the expression [lib/llvm/MBADetector.h:19](). |
| `var_names` | A vector of string names for the variables [lib/llvm/MBADetector.h:20](). |
| `sig` | A signature vector used for identification [lib/llvm/MBADetector.h:21](). |
| `bitwidth` | The bitwidth of the candidate expression [lib/llvm/MBADetector.h:22](). |
| `expr` | The converted CoBRA `Expr` AST [lib/llvm/MBADetector.h:23](). |
| `evaluator` | A compiled evaluator for the candidate, used for verification [lib/llvm/MBADetector.h:24](). |

Sources: [lib/llvm/MBADetector.h:16-25]()

---

## IRReconstructor

The `IRReconstructor` is responsible for taking a simplified `Expr` AST and generating equivalent LLVM IR using an `llvm::IRBuilder<>` [lib/llvm/IRReconstructor.h:14-21]().

### Reconstruction Process

The core logic resides in `ReconstructIr`, which recursively walks the `Expr` tree:
1. **Constant Mapping**: `Kind::kConstant` nodes are converted to `llvm::ConstantInt` [lib/llvm/IRReconstructor.cpp:20-21]().
2. **Variable Mapping**: `Kind::kVariable` nodes are mapped back to the original LLVM `Value*` stored in `MBACandidate::leaf_values`, optionally remapped via `var_map` [lib/llvm/IRReconstructor.cpp:23-27]().
3. **Instruction Emission**: For arithmetic and bitwise operations (`kAdd`, `kMul`, `kAnd`, `kOr`, `kXor`, `kNot`, `kNeg`, `kShr`), the reconstructor uses the builder to emit instructions prefixed with names like `cobra.add`, `cobra.mul`, etc [lib/llvm/IRReconstructor.cpp:29-68]().

Sources: [lib/llvm/IRReconstructor.cpp:13-71](), [lib/llvm/IRReconstructor.h:14-22]()

---

## Data Flow: From IR to AST and Back

The following diagram illustrates the lifecycle of an MBA expression as it moves through detection, simplification, and reconstruction.

### MBA Transformation Lifecycle
```mermaid
graph TD
    subgraph "LLVMIRSpace"
        A["llvm::Function"] --> B["DetectMbaCandidates"]
        B --> C["MBACandidate"]
        I["ReconstructIr"] --> J["SimplifiedInstruction"]
    end

    subgraph "CoBRAExprSpace"
        C --> D["BuildExpr"]
        D --> E["ExprAST"]
        E --> F["Simplifier::Simplify"]
        F --> G["SimplifiedExprAST"]
    end

    G --> I
    
    style B stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
Sources: [lib/llvm/MBADetector.h:33-34](), [lib/llvm/IRReconstructor.h:18-21]()

---

## Entity Mapping: Detector and Reconstructor

This diagram maps the high-level concepts of detection and reconstruction to the specific classes and functions in `lib/llvm`.

### Code Entity Map
```mermaid
classDiagram
    class MBADetector {
        +DetectMbaCandidates(Function, min_ast_size, max_vars)
        -CollectTree(root, tree_insts, leaves, phi_redirects, try_phi_transparency)
        -EvaluateTree(root, assignments, bitwidth, phi_redirects)
        -IsMbaOpcode(opcode)
    }

    class MBACandidate {
        +llvm::Instruction* root
        +vector~llvm::Value*~ leaf_values
        +vector~string~ var_names
        +vector~uint64_t~ sig
        +uint32_t bitwidth
        +unique_ptr~Expr~ expr
        +Evaluator evaluator
    }

    class IRReconstructor {
        +ReconstructIr(Expr, MBACandidate, IRBuilder, var_map)
    }

    MBADetector ..> MBACandidate : "produces"
    IRReconstructor ..> MBACandidate : "consumes"
    MBADetector ..> IsMbaOpcode : "uses"
```
Sources: [lib/llvm/MBADetector.h:16-35](), [lib/llvm/MBADetector.cpp:30-46](), [lib/llvm/IRReconstructor.h:18-21]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/core/CMakeLists.txt](lib/core/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)

</details>



CoBRA maintains a comprehensive testing infrastructure comprising numerous granular unit tests, large-scale dataset benchmarks, and specialized forensic tools to ensure the correctness, robustness, and performance of its MBA simplification engine [test/CMakeLists.txt:1-134](). The suite is built on the **GoogleTest** framework and integrated directly into the CMake build system via `cobra_add_test` and `gtest_discover_tests` [test/CMakeLists.txt:1-8]().

This is a parent page providing a high-level overview. For deep dives into specific testing subsystems, consult the child pages:
- [Unit Tests](#6.1)
- [Dataset Benchmarks](#6.2)
- [Forensic and Diagnostic Tools](#6.3)

---

### Testing Architecture Overview

The following diagram illustrates how different testing layers interact with the core library target `cobra-core` [lib/core/CMakeLists.txt:1-1](), verification modules, and external CMake/CTest runners [test/CMakeLists.txt:1-134]().

**Testing System Hierarchy**
```mermaid
graph TD
    subgraph "External Tooling"
        CT["ctest"]
        GTest["GoogleTest Framework"]
    end

    subgraph "CoBRA Testing Infrastructure"
        UT["Unit Tests<br/>(test_expr, test_simplifier, etc.)"]
        DB["Dataset Benchmarks<br/>(test_dataset_benchmarks)"]
        FT["Forensic Tools<br/>(test_qsynth_diagnostic, test_z3_verifier)"]
    end

    subgraph "Target Codebase"
        CC["cobra-core<br/>(Simplifier, Orchestrator)"]
        CV["cobra-verify<br/>(Z3 Integration)"]
    end

    CT --> GTest
    GTest --> UT
    GTest --> DB
    GTest --> FT

    UT --> CC
    DB --> CC
    FT --> CC
    FT --> CV
    DB -.-> CV
```
Sources: [test/CMakeLists.txt:1-134](), [lib/core/CMakeLists.txt:1-1]()

---

### Unit Tests

The unit test suite provides fine-grained validation of internal components, ranging from abstract syntax tree (`Expr`) nodes and bitwidth arithmetic to specific transformation passes and semantic classifiers [test/CMakeLists.txt:10-56](). Each major subsystem has a dedicated test binary defined via `cobra_add_test` [test/CMakeLists.txt:4-8]().

**Key Unit Test Binaries:**
*   `test_expr`: Validates AST construction and cost calculation helpers [test/CMakeLists.txt:14-14]().
*   `test_simplifier`: High-level integration tests for the core `Simplify()` entry point [test/CMakeLists.txt:21-21]().
*   `test_orchestrator_types`: Validates worklist state machine transitions and priority banding [test/CMakeLists.txt:58-60]().
*   `test_template_decomposer`: Exercises SIMD-accelerated meet-in-the-middle search mechanisms [test/CMakeLists.txt:47-47]().

For details, see [Unit Tests](#6.1).

Sources: [test/CMakeLists.txt:10-90]()

---

### Dataset Benchmarks

CoBRA includes large-scale benchmark executables designed to evaluate simplification power and prevent regressions across standard MBA expression corpora [test/CMakeLists.txt:100-122](). The primary benchmark binary `test_dataset_benchmarks` parses expressions from disk, invokes the simplification pipeline, and verifies correctness and cost reduction against ground-truth expectations [test/CMakeLists.txt:100-108]().

**Benchmark Workflow**
```mermaid
graph LR
    subgraph "Input Corpora"
        DS["test/datasets Files"]
    end

    subgraph "test_dataset_benchmarks"
        P["ExprParser"] --> S["Simplify()"]
        S --> V["FullWidthCheckEval"]
        V --> C["Cost Comparison"]
    end

    subgraph "Verification"
        Z3["test_dataset_z3<br/>(Z3 Bitvector Solver)"]
    end

    DS --> P
    S --> Z3
```
Sources: [test/CMakeLists.txt:100-122]()

For details, see [Dataset Benchmarks](#6.2).

Sources: [test/CMakeLists.txt:100-122]()

---

### Forensic and Diagnostic Tools

When a simplification fails, exhausts its expansion limit, or encounters verification issues, CoBRA provides specialized forensic executables and microbenchmarks [test/CMakeLists.txt:125-134](). These tools allow developers to trace orchestrator telemetry, inspect solver states, and run targeted diagnostics.

**Diagnostic Binaries:**
*   `test_qsynth_diagnostic`: Traces specialized QSynth test cases [test/CMakeLists.txt:125-128]().
*   `test_z3_verifier`: Formal equivalence verification using Z3 bitvectors [test/CMakeLists.txt:93-97]().

For details, see [Forensic and Diagnostic Tools](#6.3).

Sources: [test/CMakeLists.txt:91-97](), [test/CMakeLists.txt:125-134]()

---

### Summary of Testing Resources

| Category | Primary Test Target / Tool | Purpose |
| :--- | :--- | :--- |
| **Unit Tests** | `test_expr`, `test_simplifier`, `test_orchestrator_types` | Verify individual pass logic, AST transformations, and orchestrator state machine. |
| **Dataset Benchmarks** | `test_dataset_benchmarks`, `test_dataset_z3` | Validate end-to-end performance and algebraic correctness against large expression corpora. |
| **Forensic Tools** | `test_z3_verifier`, `test_qsynth_diagnostic` | Debug specific simplification failures using rich telemetry and formal solvers. |

Sources: [test/CMakeLists.txt:10-134]()

---

# Page: Unit Tests

# Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cobra/core/Result.h](include/cobra/core/Result.h)
- [lib/core/CMakeLists.txt](lib/core/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/core/test_expr.cpp](test/core/test_expr.cpp)
- [test/core/test_result.cpp](test/core/test_result.cpp)
- [test/core/test_semilinear_integration.cpp](test/core/test_semilinear_integration.cpp)
- [test/core/test_semilinear_ir.cpp](test/core/test_semilinear_ir.cpp)
- [test/core/test_semilinear_normalizer.cpp](test/core/test_semilinear_normalizer.cpp)
- [test/core/test_structure_recovery.cpp](test/core/test_structure_recovery.cpp)
- [test/core/test_term_refiner.cpp](test/core/test_term_refiner.cpp)

</details>



The CoBRA unit test suite validates the correctness of individual components, from low-level AST manipulation to complex decomposition and lifting algorithms. The suite leverages the **GoogleTest** (gtest) framework and is integrated into the CMake build system using `gtest_discover_tests` and a custom `cobra_add_test` function.

Sources: [test/CMakeLists.txt:1-8]()

## Test Suite Structure

The test suite is organized into modular binaries defined in `test/CMakeLists.txt`, each targeting a specific subsystem of `cobra-core`. The `cobra_add_test` CMake function compiles each test source against `cobra-core` and `GTest::gtest_main` [test/CMakeLists.txt:4-8]().

### Core Component Tests

| Binary | Target Subsystem | Key Files Tested |
| :--- | :--- | :--- |
| `test_result` | Result/Error propagation wrapper | `include/cobra/core/Result.h`, `test/core/test_result.cpp` |
| `test_expr` | AST representation, cloning, and evaluation | `lib/core/Expr.cpp`, `test/core/test_expr.cpp` |
| `test_simplifier` | Top-level simplification entry point | `lib/core/Simplifier.cpp`, `test/core/test_simplifier.cpp` |
| `test_anf_transform` | Algebraic Normal Form conversion | `lib/core/AnfTransform.cpp` |
| `test_semilinear_ir` | Semilinear IR and normalization | `lib/core/SemilinearIR.cpp`, `lib/core/SemilinearNormalizer.cpp` |
| `test_poly_expr_builder` | Polynomial IR to AST conversion | `lib/core/PolyExprBuilder.cpp` |
| `test_orchestrator_types` | Worklist and State machine logic | `lib/core/Orchestrator.cpp` |
| `test_decomposition_engine` | Core/Remainder decomposition logic | `lib/core/DecompositionEngine.cpp` |
| `test_template_decomposer` | Meet-in-the-middle search | `lib/core/TemplateDecomposer.cpp` |
| `test_lifting_passes` | Arithmetic atom lifting | `lib/core/LiftingPasses.cpp` |

Sources: [test/CMakeLists.txt:10-89]()

## Implementation Detail: Simplifier and Semilinear Tests

The unit tests validate both high-level entry points and intermediate pipeline transformations. For example, `test_semilinear_normalizer` verifies API boundaries such as rejecting invalid bitwidths (`bitwidth = 0` or `bitwidth > 64`), which would otherwise cause undefined behavior or silent failures during bitmask generation [test/core/test_semilinear_normalizer.cpp:7-24]().

Integration suites like `test_semilinear_integration` execute end-to-end semilinear pipeline checks—including carry erasure, spurious variable handling, and XOR constant cancellation—followed by formal validation when Z3 is enabled [test/core/test_semilinear_integration.cpp:24-77]().

Sources: [test/core/test_semilinear_normalizer.cpp:7-24](), [test/core/test_semilinear_integration.cpp:24-77]()

## Decomposition and Residual Tests

Decomposition tests are partitioned between extraction logic (isolating core expressions) and residual solving logic (solving remainders). 

### Data Flow in Decomposition Tests

The following diagram illustrates how extraction and residual preparation passes interact across test boundaries in `test_extractor_passes` and `test_residual_prep_passes`.

**Decomposition State Transition Validation**
```mermaid
graph TD
    subgraph "test_extractor_passes.cpp"
        A["MakeAstItem()"] --> B["RunExtractProductCore()"]
        B -- "Success" --> C["CandidatePayload"]
        B -- "No Evaluator" --> D["PassDecision::kBlocked"]
    end

    subgraph "test_residual_prep_passes.cpp"
        E["CoreCandidatePayload"] --> F["RunPrepareRemainderFromCore()"]
        F -- "Success" --> G["RemainderStatePayload"]
    end

    C -.-> E
```
Sources: [test/core/test_extractor_passes.cpp:1-60](), [test/core/test_residual_prep_passes.cpp:1-124]()

## Polynomial and Math Utility Tests

The suite includes rigorous mathematical validation for polynomial basis transformations, null polynomial generation, and arithmetic utilities.

*   **`test_basis_transform`**: Validates `ToFactorialBasis` and `ToMonomialBasis` [test/CMakeLists.txt:37]() by confirming that round-trip conversions preserve coefficient mappings.
*   **`test_null_poly_generator`**: Tests polynomials evaluating to zero across all inputs, verifying that adding null polynomials preserves `PolyIR` normalized forms [test/CMakeLists.txt:38]().
*   **`test_math_utils`**: Validates number-theoretic helpers such as `TwosInFactorial` and `ModInverseOdd` [test/CMakeLists.txt:39]().

### Code Entity Association: Polynomial IR

The following diagram associates the polynomial test suites with their corresponding core data structures and transformation functions.

**Polynomial IR and Basis Mapping**
```mermaid
classDiagram
    class MonomialKey {
        +FromExponents(data, size)
    }
    class PolyIR {
        +terms: CoeffMap
        +bitwidth: uint32_t
    }
    class BasisTransform {
        +ToFactorialBasis(CoeffMap, vars, bits)
        +ToMonomialBasis(CoeffMap, vars, bits)
    }
    class NullPolyGenerator {
        +AddNullPolynomial(PolyIR, config)
        +NormalizePolynomial(PolyIR)
    }

    PolyIR "1" *-- "many" MonomialKey : "uses as map key"
    BasisTransform ..> PolyIR : "transforms terms"
    NullPolyGenerator ..> PolyIR : "perturbs/normalizes"
```
Sources: [test/CMakeLists.txt:33-38]()

## Execution and Filtering

All unit tests are automatically registered with CTest through `gtest_discover_tests` [test/CMakeLists.txt:7](). Developers can execute specific test suites or filter individual test cases using standard CTest and GoogleTest flags:

```bash
# Run only the simplifier unit tests via CTest
ctest -R test_simplifier

# Run all tests matching semilinear patterns
ctest -R test_semilinear

# Execute a specific test case directly within a binary
./test/test_expr --gtest_filter=ExprTest.Construction
```

Sources: [test/CMakeLists.txt:4-8]()

---

# Page: Dataset Benchmarks

# Dataset Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [THIRD_PARTY_LICENSES](THIRD_PARTY_LICENSES)
- [test/core/test_simplifier.cpp](test/core/test_simplifier.cpp)
- [test/datasets/gamba/loki_tiny.txt](test/datasets/gamba/loki_tiny.txt)
- [test/datasets/gamba/mba_flatten.txt](test/datasets/gamba/mba_flatten.txt)
- [test/datasets/gamba/mba_obf_linear.txt](test/datasets/gamba/mba_obf_linear.txt)
- [test/datasets/gamba/mba_obf_nonlinear.txt](test/datasets/gamba/mba_obf_nonlinear.txt)
- [test/datasets/gamba/neureduce.txt](test/datasets/gamba/neureduce.txt)
- [test/datasets/gamba/qsynth_ea.txt](test/datasets/gamba/qsynth_ea.txt)
- [test/datasets/gamba/syntia.txt](test/datasets/gamba/syntia.txt)
- [test/datasets/msimba.txt](test/datasets/msimba.txt)
- [test/datasets/obfuscatorx.txt](test/datasets/obfuscatorx.txt)
- [test/datasets/simba/e1_2vars.txt](test/datasets/simba/e1_2vars.txt)
- [test/verify/dataset_audit_utils.h](test/verify/dataset_audit_utils.h)
- [test/verify/test_dataset_benchmarks.cpp](test/verify/test_dataset_benchmarks.cpp)

</details>



CoBRA is validated against a massive corpus of expressions drawn from independent research and industry sources. This benchmark suite ensures the correctness and performance of the orchestrator across all four MBA semantic classes (Linear, Semilinear, Polynomial, and Mixed). The automated test suite achieves high overall simplification rates, with results verified via random 64-bit input sampling (spot-checking) or formal Z3 equivalence proofs.

### Benchmark Infrastructure

The primary entry point for dataset validation is `test/verify/test_dataset_benchmarks.cpp`. This test target implements a high-performance parsing and evaluation loop that compares CoBRA's output against known ground-truth (GT) targets when available.

#### Implementation Detail: `test_dataset_benchmarks.cpp`

The benchmark runner uses `ParseAndEvaluate` to create an initial signature and variable map, and `ParseToAst` to generate the initial expression tree [test/verify/test_dataset_benchmarks.cpp:72-85]().

**Key Components:**
*   **`DatasetStats`**: A structure tracking totals for parsed, simplified, unsupported, skipped, and failed expressions, as well as cost comparisons and structured reason codes (`ReasonCategory`, `ReasonDomain`) [test/verify/test_dataset_benchmarks.cpp:22-44]().
*   **`find_separator`**: A helper function defined in `test/verify/dataset_audit_utils.h` that handles both modern tab-separated (`\t`) and legacy comma-separated datasets by tracking parenthesis depth (`depth == 0`) to avoid splitting inside nested expressions [test/verify/dataset_audit_utils.h:10-27]().
*   **`SimplifyOutcome::Kind`**: The runner branches based on the orchestrator's result [test/verify/test_dataset_benchmarks.cpp:100-153]():
    *   `kSimplified`: Success. The runner performs a cost comparison between the CoBRA output and the GT expression using `ComputeCost` and `IsBetter` [test/verify/test_dataset_benchmarks.cpp:111-115]().
    *   `kUnchangedUnsupported`: The orchestrator could not simplify the expression. The runner logs structured reasons and inspects the `cause_chain` for decomposition frames [test/verify/test_dataset_benchmarks.cpp:129-147]().
    *   `kError`: Indicates a bug or gap (`BugOrGap`), failing the test assertion [test/verify/test_dataset_benchmarks.cpp:148-153]().

#### Data Flow: Dataset Verification
The following diagram illustrates how a raw string from a dataset file is transformed through code entities into verification outcomes.

**Diagram: Dataset Expression Lifecycle Bridge**
```mermaid
graph TD
    subgraph "Natural Language / File Space"
        A["DatasetFileTxt[\"Dataset Files\"]"] --> B["LineReader[\> std::getline]"]
    end

    subgraph "Code Entity Space (test_dataset_benchmarks.cpp)"
        B --> C["find_separator()"]
        C --> D["ParseAndEvaluate()"]
        C --> E["ParseToAst()"]
        
        D --> F["ExprParserResult[\"sig, vars\"]"]
        E --> G["ExprAST[\"FoldConstantBitwise\"]"]
        
        F & G --> H["Simplify()"]
        
        H --> I["SimplifyOutcome[\"Kind\"]"]
        
        I -->|kSimplified| J["ComputeCost()"]
        I -->|kUnchangedUnsupported| K["Diagnostic[\"cause_chain\"]"]
        
        J --> L["IsBetter(OurCost, GTCost)"]
    end
    
    subgraph "Verification Space"
        L --> M["DatasetStats[\"Cost Metrics\"]"]
        K --> N["ReasonCode[\"Category/Domain\"]"]
    end
```
Sources: [test/verify/test_dataset_benchmarks.cpp:46-154](), [test/verify/dataset_audit_utils.h:10-27]()

---

### The Expression Corpus and Provenance

CoBRA's benchmark corpus aggregates expressions from multiple research projects and binary analysis tools. According to `THIRD_PARTY_LICENSES`, the datasets are redistributed under their respective original or compatible licenses [THIRD_PARTY_LICENSES:1-152]().

| Directory / File | Taken From | Originally By | Effective License |
| :--- | :--- | :--- | :--- |
| `univariate64.txt`, `multivariate64.txt` | Simplifier | Simplifier | GPL-3.0-only [THIRD_PARTY_LICENSES:21-23]() |
| `simba/e*_*vars.txt` | SiMBA++ | SiMBA (Denuvo) | GPL-3.0-only [THIRD_PARTY_LICENSES:25-25]() |
| `simba/pldi_*.txt` | SiMBA++ | MBA-Solver | GPL-3.0-only [THIRD_PARTY_LICENSES:26-26]() |
| `simba/blast_dataset*.txt` | SiMBA++ | MBA-Blast | GPL-3.0-only [THIRD_PARTY_LICENSES:27-27]() |
| `simba/test_data.txt` | SiMBA++ | NeuReduce | GPL-3.0-only [THIRD_PARTY_LICENSES:28-28]() |
| `gamba/loki_tiny.txt` | GAMBA | Loki | AGPL-3.0-only [THIRD_PARTY_LICENSES:29-29]() |
| `gamba/neureduce.txt` | GAMBA | NeuReduce | GPL-3.0-only [THIRD_PARTY_LICENSES:30-30]() |
| `gamba/mba_obf_*.txt` | GAMBA | MBA-Obfuscator | GPL-3.0-only [THIRD_PARTY_LICENSES:31-31]() |
| `gamba/syntia.txt`, `qsynth_ea.txt` | GAMBA | QSynth | GPL-3.0-only [THIRD_PARTY_LICENSES:32-33]() |
| `gamba/mba_flatten.txt` | GAMBA | MBA-Flatten | GPL-3.0-only [THIRD_PARTY_LICENSES:34-34]() |
| `oses/oses_*.txt` | OSES | OSES | Not specified [THIRD_PARTY_LICENSES:35-35]() |
| `obfuscatorx.txt` | — | ObfuscatorX | Unknown [THIRD_PARTY_LICENSES:36-36]() |

Sources: [THIRD_PARTY_LICENSES:1-37]()

---

### Results and Performance

The test suite validates expressions across diverse domains, recording metrics via `DatasetStats`.

#### Failure Analysis and Diagnostics
When expressions return `kUnchangedUnsupported`, CoBRA populates diagnostic structures [test/verify/test_dataset_benchmarks.cpp:129-138](). The relationships between diagnostic components are structured as follows:

**Diagram: Diagnostic Class Hierarchy in Code**
```mermaid
classDiagram
    class SimplifyOutcome {
        +SimplifyOutcomeKind kind
        +std::unique_ptr~Expr~ expr
        +Diagnostic diag
    }
    class Diagnostic {
        +std::string reason
        +std::optional~ReasonCode~ reason_code
        +std::vector~ReasonFrame~ cause_chain
    }
    class ReasonFrame {
        +ReasonCode code
        +std::string message
    }
    class ReasonCode {
        +ReasonCategory category
        +ReasonDomain domain
        +uint16_t subcode
    }

    SimplifyOutcome --> Diagnostic : "contains"
    Diagnostic --> ReasonFrame : "cause_chain"
    ReasonFrame --> ReasonCode : "code"
```
Sources: [test/verify/test_dataset_benchmarks.cpp:129-147]()

Sources: [test/verify/test_dataset_benchmarks.cpp:1-177](), [test/core/test_simplifier.cpp:1-165](), [THIRD_PARTY_LICENSES:1-152]()

---

# Page: Forensic and Diagnostic Tools

# Forensic and Diagnostic Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/bench/bench_signature_pipeline.cpp](test/bench/bench_signature_pipeline.cpp)
- [test/datasets/oses/oses_all.txt](test/datasets/oses/oses_all.txt)
- [test/datasets/oses/oses_fast.txt](test/datasets/oses/oses_fast.txt)
- [test/datasets/oses/oses_slow.txt](test/datasets/oses/oses_slow.txt)
- [test/verify/extended_semantics_probes.h](test/verify/extended_semantics_probes.h)
- [test/verify/test_and_zero_structural.cpp](test/verify/test_and_zero_structural.cpp)
- [test/verify/test_arith_over_bitwise_diagnostic.cpp](test/verify/test_arith_over_bitwise_diagnostic.cpp)
- [test/verify/test_extended_semantics_tier1.cpp](test/verify/test_extended_semantics_tier1.cpp)
- [test/verify/test_extended_semantics_tier2.cpp](test/verify/test_extended_semantics_tier2.cpp)
- [test/verify/test_fastpath_delta_taxonomy.cpp](test/verify/test_fastpath_delta_taxonomy.cpp)
- [test/verify/test_forensic_audit.cpp](test/verify/test_forensic_audit.cpp)
- [test/verify/test_gamba_shortcut_audit.cpp](test/verify/test_gamba_shortcut_audit.cpp)
- [test/verify/test_ghost_basis_expansion.cpp](test/verify/test_ghost_basis_expansion.cpp)
- [test/verify/test_ghost_residual_cluster.cpp](test/verify/test_ghost_residual_cluster.cpp)
- [test/verify/test_ghost_weighted_poly.cpp](test/verify/test_ghost_weighted_poly.cpp)
- [test/verify/test_guard_failed_forensic.cpp](test/verify/test_guard_failed_forensic.cpp)
- [test/verify/test_l244_trace.cpp](test/verify/test_l244_trace.cpp)
- [test/verify/test_lifting_diagnostic.cpp](test/verify/test_lifting_diagnostic.cpp)
- [test/verify/test_linear_aob_pipeline_audit.cpp](test/verify/test_linear_aob_pipeline_audit.cpp)
- [test/verify/test_linear_exhausted_audit.cpp](test/verify/test_linear_exhausted_audit.cpp)
- [test/verify/test_linear_exhausted_forensic.cpp](test/verify/test_linear_exhausted_forensic.cpp)
- [test/verify/test_masked_arith_audit.cpp](test/verify/test_masked_arith_audit.cpp)
- [test/verify/test_neureduce_profile.cpp](test/verify/test_neureduce_profile.cpp)
- [test/verify/test_oses_diagnostic.cpp](test/verify/test_oses_diagnostic.cpp)
- [test/verify/test_overlap_semantic_extractor.cpp](test/verify/test_overlap_semantic_extractor.cpp)
- [test/verify/test_rebaseline_audit.cpp](test/verify/test_rebaseline_audit.cpp)
- [test/verify/test_residual_characterize.cpp](test/verify/test_residual_characterize.cpp)
- [test/verify/test_search_exhausted_audit.cpp](test/verify/test_search_exhausted_audit.cpp)
- [test/verify/test_semantic_poly_audit.cpp](test/verify/test_semantic_poly_audit.cpp)
- [test/verify/test_semilinear_selfcheck_diagnostic.cpp](test/verify/test_semilinear_selfcheck_diagnostic.cpp)
- [test/verify/test_verify_failed_forensic.cpp](test/verify/test_verify_failed_forensic.cpp)
- [test/verify/test_verify_failed_forensic_v2.cpp](test/verify/test_verify_failed_forensic_v2.cpp)

</details>



CoBRA includes a suite of manual forensic executables, diagnostic tests, and microbenchmarks designed to investigate simplification failures, trace worklist exhaustion, characterize expressions falling into the `UnchangedUnsupported` category, and profile signature evaluation performance [test/verify/test_rebaseline_audit.cpp:13-17](), [test/verify/test_verify_failed_forensic.cpp:78-165](), [test/bench/bench_signature_pipeline.cpp:1-12](). These tools bridge the gap between automated testing and manual debugging by providing deep visibility into orchestrator internals, pass reasoning chains, and semantic deltas.

Sources: [test/verify/test_rebaseline_audit.cpp:13-17](), [test/verify/test_verify_failed_forensic.cpp:78-165](), [test/bench/bench_signature_pipeline.cpp:1-12]()

## Diagnostic Framework Overview

The diagnostic system relies on the `Diagnostic` structure and the `cause_chain` mechanism. When a simplification attempt fails or produces a result that is not strictly better than the input, CoBRA captures a structured chain of `ReasonFrame` objects.

| Component | Role | Source |
| :--- | :--- | :--- |
| `ReasonCategory` | High-level failure type (e.g., `kSearchExhausted`, `kVerifyFailed`). | [test/verify/test_rebaseline_audit.cpp:98-122]() |
| `ReasonDomain` | Subsystem where the failure occurred (e.g., `kDecomposition`, `kLifting`). | [test/verify/test_rebaseline_audit.cpp:124-158]() |
| `cause_chain` | A vector of `ReasonFrame` objects representing the propagation of a failure. | [test/verify/test_rebaseline_audit.cpp:167-175]() |
| `SimplifyOutcome` | The final result of a `Simplify()` call, containing telemetry and diagnostics. | [test/verify/test_rebaseline_audit.cpp:28-29]() |

Sources: [test/verify/test_rebaseline_audit.cpp:28-175]()

## Forensic Executables and Audits

### 1. `test_verify_failed_forensic`
This executable investigates Z3 equivalence failures and verify-failed outcomes. It targets cases where a candidate expression was generated but failed formal verification or full-width spot-checking against the original.
* **Witness Generation**: Identifies adversarial probe values (e.g., `0x5555...`, `0xAAAA...`, `0x7FFF...`) to isolate concrete input points where original and candidate expressions diverge [test/verify/test_verify_failed_forensic.cpp:183-206]().
* **Shape Analysis**: Classifies reconstruction shapes and families (e.g., mixed-poly, semilinear) to determine representation gaps [test/verify/test_verify_failed_forensic.cpp:78-165]().

### 2. `test_search_exhausted_audit` and `test_linear_exhausted_audit`
Used to trace worklist exhaustion in the `Orchestrator` when expressions reach expansion limits without converging.
* **Worklist Tracking**: Replicates budgeted lifting and subexpression analysis to detect redundant expansion loops [test/verify/test_linear_exhausted_audit.cpp:164-210]().
* **Duplicate Detection**: Computes `DupInfo` (distinct subtree hashes) to evaluate structural factors driving exponential worklist growth [test/verify/test_linear_exhausted_audit.cpp:126-161]().

### 3. `test_rebaseline_audit`
A dataset audit suite executed after major architectural changes to update correctness and performance baselines across the corpus.
* **Cross-Tabulation**: Parses dataset files, runs `Simplify()`, and aggregates outcomes by `Category` and `SemanticClass` [test/verify/test_rebaseline_audit.cpp:13-17]().
* **Telemetry Collection**: Captures expansion counts, verified candidate metrics, and priority queue high-water marks [test/verify/test_rebaseline_audit.cpp:7-17]().

### 4. Diagnostic Probes: `test_qsynth_diagnostic`, `test_lifting_diagnostic`, and `test_masked_arith_audit`
Specialized diagnostic utilities targeting specific unsupported expression patterns.
* **`test_qsynth_diagnostic`**: Analyzes unsimplified expressions from QSynth and OSES datasets to evaluate arithmetic-over-bitwise interaction failures [test/verify/test_arith_over_bitwise_diagnostic.cpp:181-190]().
* **`test_lifting_diagnostic`**: Audits the `kLiftedSkeleton` pipeline by simulating atom lifting and subexpression extraction [test/verify/test_lifting_diagnostic.cpp:68-159]().
* **`test_masked_arith_audit`**: Investigates masked arithmetic interactions and bitwise decomposition boundaries.

Sources: [test/verify/test_verify_failed_forensic.cpp:78-206](), [test/verify/test_linear_exhausted_audit.cpp:126-210](), [test/verify/test_rebaseline_audit.cpp:7-17](), [test/verify/test_arith_over_bitwise_diagnostic.cpp:181-190](), [test/verify/test_lifting_diagnostic.cpp:68-159]()

## Microbenchmarks and Performance Targets (`bench_*`)

CoBRA provides dedicated benchmark targets under `test/bench/` to profile internal subsystems, signature evaluation throughput, and pipeline costs.

### Signature Pipeline Profiling (`bench_signature_pipeline`)
Measures signature evaluation frequency and overhead when configuring CMake with `-DCOBRA_ENABLE_SIG_STATS=ON` [test/bench/bench_signature_pipeline.cpp:1-12]().
* **Metrics Tracked**: Per-expression signature calls, evaluation points, active AST nodes, and percentage of total pipeline time consumed by signature generation [test/bench/bench_signature_pipeline.cpp:61-101]().
* **Aggregations**: Computes distribution percentiles (p50, p90, p99) for signature invocation overhead across benchmark corpora [test/bench/bench_signature_pipeline.cpp:103-142]().

Sources: [test/bench/bench_signature_pipeline.cpp:1-142]()

## System-to-Code Association: Lifting and Diagnostic Flow

The following diagrams bridge natural language concepts to concrete code entities in the CoBRA diagnostic suite.

**Lifting Diagnostic Data Flow**
```mermaid
graph TD
    A["RepeatedSubexpression"] --> E["AnalyzeRepeatedSubexpr"]
    B["ArithmeticAtom"] --> D["AnalyzeArithLifting"]
    C["Deduplication"] --> F["CollectSubtrees"]
    
    D --> G["IsPureArithmetic"]
    E --> F
    
    D -.-> H["RunLiftArithmeticAtoms"]
    E -.-> I["RunLiftRepeatedSubexpressions"]
    F -.-> J["DeduplicateAtoms"]
```
Sources: [test/verify/test_lifting_diagnostic.cpp:68-159](), [lib/core/LiftingPasses.cpp:65-154]()

**Delta Taxonomy and Verification Audit**
```mermaid
graph TD
    K["OriginalExpr"] --> L["ParseAndEvaluate"]
    L --> M["FoldConstantBitwise"]
    M --> N["FullWidthCheckEval"]
    N --> O["DeltaFamilyClassification"]
    
    O --> P["DeltaFamily_kProductShadow"]
    O --> Q["DeltaFamily_kAffineMasked"]
    O --> R["DeltaFamily_kPolynomialCarry"]
```
Sources: [test/verify/test_fastpath_delta_taxonomy.cpp:106-178]()

## Debugging Workflow for Failed Simplifications

When an expression fails to simplify or triggers an assertion, engineers follow a systematic forensic workflow.

**Forensic Debugging Workflow**
```mermaid
graph TD
    START["SimplificationFailed"] --> CAT{"CheckReasonCategory"}
    
    CAT -- "kVerifyFailed" --> V_FOR["test_verify_failed_forensic"]
    CAT -- "kSearchExhausted" --> S_AUD["test_search_exhausted_audit"]
    CAT -- "kUnchangedUnsupported" --> Q_DIAG["test_qsynth_diagnostic"]

    V_FOR --> V_CODE["CheckCoBMonomials"]
    S_AUD --> L_CODE["CheckWorkItemExpansion"]
    Q_DIAG --> E_PROBE["RunExtendedSemanticsProbes"]

    V_CODE --> FIX["ApplyRefinement"]
    L_CODE --> FIX
    E_PROBE --> GAP["IdentifyRepresentationGap"]
```

1. **Inspect Failure Chain**: Enable `--verbose` or extract `SimplifyOutcome::diag` to inspect the `cause_chain` [test/verify/test_rebaseline_audit.cpp:167-175]().
2. **Execute Targeted Diagnostic**: Run `test_lifting_diagnostic` or `test_arith_over_bitwise_diagnostic` on the specific failing expression string [test/verify/test_lifting_diagnostic.cpp:125-159](), [test/verify/test_arith_over_bitwise_diagnostic.cpp:181-190]().
3. **Witness Extraction**: Use witness generation routines to extract concrete counterexamples for unit test regression inclusion [test/verify/test_verify_failed_forensic.cpp:175-206]().

Sources: [test/verify/test_rebaseline_audit.cpp:167-175](), [test/verify/test_lifting_diagnostic.cpp:125-159](), [test/verify/test_arith_over_bitwise_diagnostic.cpp:181-190](), [test/verify/test_verify_failed_forensic.cpp:175-206]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DATASETS.md](DATASETS.md)
- [README.md](README.md)
- [docs/methodology/README.md](docs/methodology/README.md)
- [docs/methodology/techniques.md](docs/methodology/techniques.md)
- [include/cobra/core/DecompositionEngine.h](include/cobra/core/DecompositionEngine.h)
- [lib/core/ContinuationTypes.h](lib/core/ContinuationTypes.h)
- [lib/core/DecompositionEngine.cpp](lib/core/DecompositionEngine.cpp)
- [lib/core/Orchestrator.cpp](lib/core/Orchestrator.cpp)
- [lib/core/Orchestrator.h](lib/core/Orchestrator.h)
- [lib/core/OrchestratorPasses.h](lib/core/OrchestratorPasses.h)
- [lib/core/SignaturePasses.cpp](lib/core/SignaturePasses.cpp)
- [lib/core/SignaturePasses.h](lib/core/SignaturePasses.h)
- [test/core/test_orchestrator_telemetry.cpp](test/core/test_orchestrator_telemetry.cpp)
- [test/core/test_orchestrator_types.cpp](test/core/test_orchestrator_types.cpp)
- [test/core/test_signature_passes.cpp](test/core/test_signature_passes.cpp)
- [test/datasets/simba/pldi_nonpoly.txt](test/datasets/simba/pldi_nonpoly.txt)
- [tools/cobra-cli/main.cpp](tools/cobra-cli/main.cpp)

</details>



This page provides definitions for codebase-specific terms, domain concepts, abbreviations, and technical jargon used within the CoBRA (Coefficient-Based Reconstruction of Arithmetic) project, complete with code pointers to relevant classes, types, and functions.

## Core Orchestration Concepts

### WorkItem
The fundamental unit of work processed by the orchestrator. It encapsulates a `StateData` variant payload representing the expression at a given stage, alongside execution metadata such as depth, rewrite generation, and attempted passes.
*   **Implementation:** `struct WorkItem` [lib/core/Orchestrator.h:236-258]().
*   **Key Fields:**
    *   `payload`: A `StateData` variant containing phase-specific data (e.g., `AstPayload`, `SignatureStatePayload`, `CandidatePayload`) [lib/core/Orchestrator.h:194-198]().
    *   `attempted_mask`: A `uint64_t` bitmask tracking `PassId` values already attempted on this item to prevent redundant scheduling loops [lib/core/Orchestrator.h:244]().
    *   `group_id`: Optional identifier linking the work item to a `CompetitionGroup` for parallel technique racing [lib/core/Orchestrator.h:247]().

### StateKind
A discriminant enum that classifies the structural state of a `WorkItem`. The orchestrator scheduler uses `StateKind` to route items to valid transformation passes.
*   **Definition:** `enum class StateKind` [lib/core/Orchestrator.h:28-40]().
*   **Key States:**
    *   `kFoldedAst`: Initial state for raw abstract syntax trees before classification or lowering [lib/core/Orchestrator.h:29]().
    *   `kSignatureState`: Expression represented as a Boolean signature vector and variable support context [lib/core/Orchestrator.h:30]().
    *   `kSemilinearNormalizedIr`: Expression converted into the Semilinear intermediate representation (`SemilinearIR`) [lib/core/Orchestrator.h:34]().
    *   `kCoreCandidate` / `kRemainderState`: States used by the decomposition engine to separate core terms from residuals [lib/core/Orchestrator.h:32-33]().
    *   `kLiftedSkeleton`: State where complex subtrees are replaced by virtual variables for outer solving [lib/core/Orchestrator.h:37]().
    *   `kCandidateExpr`: A fully simplified expression candidate awaiting verification [lib/core/Orchestrator.h:38]().

### StateFingerprint
A hash structure computed for a work item to enable deduplication via the `PassAttemptCache`. It combines the `StateKind`, bitwidth, provenance, and payload-specific hashes (such as expression AST hashes or signature vector lengths).
*   **Implementation:** `ComputeFingerprint` [lib/core/Orchestrator.cpp:56-141]().

### CompetitionGroup
A synchronization and racing mechanism that manages multiple alternative work item branches spawned during simplification. It collects candidate solutions submitted by competing passes and selects the one with the minimal `ExprCost`.
*   **Implementation:** `struct CompetitionGroup` [lib/core/CompetitionGroup.h:38-48]().
*   **Key Functions:** `CreateGroup`, `SubmitCandidate`, `RunResolveCompetition` [lib/core/CompetitionGroup.cpp:45-71]().

### PassDescriptor
Static metadata registry entry defining a simplification pass, including its `PassId`, consumed `StateKind`, `PassTag` category, applicability check function (`ApplicabilityFn`), and execution function (`PassFn`).
*   **Definition:** `struct PassDescriptor` [lib/core/OrchestratorPasses.h:112-119]().

Sources: [lib/core/Orchestrator.h:28-258](), [lib/core/Orchestrator.cpp:56-141](), [lib/core/CompetitionGroup.h:38-48](), [lib/core/OrchestratorPasses.h:112-119]()

---

## Domain & Mathematical Concepts

### Signature Vector (Boolean Signature)
An array of $2^n$ values (where $n$ is the number of variables) representing the evaluation result of an expression across all possible Boolean (0/1) input assignments. Used as a canonical representation for linear MBA and transform techniques.
*   **Implementation:** `SignatureSubproblemContext` [lib/core/Orchestrator.h:84-91]().

### Algebraic Normal Form (ANF)
A canonical representation of Boolean functions using exclusively XOR (`^`) and AND (`&`) operations. CoBRA leverages ANF for pattern matching, term absorption, and constant-factor cleanup.
*   **Implementation:** `AnfTransform` [lib/core/AnfTransform.cpp]().

### Ghost Basis / Ghost Residual
A set of primitive multi-variable product expressions (e.g., `(x & y) * (x ^ y)`) used to resolve residual expressions that evaluate to zero over all Boolean inputs (Boolean-null) but are non-zero across wider bitwidths (e.g., 32-bit or 64-bit modular arithmetic).
*   **Implementation:** `GhostBasis` [lib/core/GhostBasis.cpp]() and `GhostResidualSolver` [lib/core/GhostResidualSolver.cpp]().

### Semilinear MBA
A class of mixed boolean-arithmetic expressions characterized by bitwise operations applied to variables combined with constant masks (e.g., `(x & 0xFF) + (y & 0xFF00)`).
*   **Classification:** `SemanticClass::kSemilinear` [include/cobra/core/Classification.h:23]().
*   **Processing:** Handled via `SemilinearIR` and associated normalizer passes [lib/core/SemilinearIR.cpp]().

Sources: [lib/core/Orchestrator.h:84-91](), [include/cobra/core/Classification.h:23]()

---

## Data Flow & Architecture Diagrams

### Orchestration Concepts to Code Entities
This diagram maps high-level orchestrator abstractions to their concrete C++ implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simplification Request"]
        B["Worklist Queue"]
        C["Deduplication Fingerprint"]
        D["Technique Competition"]
    end

    subgraph "Code Entity Space"
        A1["Simplify()"]
        B1["class Worklist"]
        C1["struct StateFingerprint"]
        D1["struct CompetitionGroup"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    style A1 font-family:monospace
    style B1 font-family:monospace
    style C1 font-family:monospace
    style D1 font-family:monospace
```
Sources: [lib/core/Orchestrator.h:236-258](), [lib/core/Orchestrator.cpp:56-141](), [lib/core/CompetitionGroup.h:38-48]()

### Decomposition Concepts to Code Entities
This diagram associates decomposition and residual-solving phases with their execution routines.

```mermaid
graph LR
    subgraph "Decomposition Concept"
        Core["Core Extraction"]
        Residual["Remainder Solver"]
        Verification["Full-Width Check"]
    end

    subgraph "Code Entity Space"
        E1["ExtractProductCore()"]
        E2["RunResidualGhost()"]
        E3["FullWidthCheckEval()"]
    end

    Core --> E1
    Residual --> E2
    Verification --> E3

    style E1 font-family:monospace
    style E2 font-family:monospace
    style E3 font-family:monospace
```
Sources: [lib/core/DecompositionEngine.cpp:127-160](), [include/cobra/core/DecompositionEngine.h:15-27]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **MBA** | Mixed Boolean-Arithmetic | Expressions combining arithmetic (`+`, `-`, `*`) with bitwise (`&`, `\|`, `^`, `~`) operators. | [README.md:3-9]() |
| **CoB** | Change of Basis | A butterfly transform used to recover AND-product basis coefficients from a signature vector. | [lib/core/CoBExprBuilder.cpp]() |
| **ANF** | Algebraic Normal Form | XOR-sum of AND-products representation for Boolean functions. | [lib/core/AnfTransform.cpp]() |
| **IR** | Intermediate Representation | Specifically `SemilinearIR` for representing masked bitwise atoms. | [lib/core/SemilinearIR.cpp]() |
| **AST** | Abstract Syntax Tree | Hierarchical expression representation via `Expr` nodes. | [lib/core/Expr.cpp]() |

Sources: [README.md:3-9]()

---

## Pass Families

The orchestrator organizes discrete passes into functional families governed by the pass registry:

*   **AST Processing Passes**: Initial structural cleanup, lowering (`LowerNotOverArith`), and semantic classification (`ClassifyAst`) [lib/core/OrchestratorPasses.h:15-16]().
*   **Signature-Based Passes**: Operates on Boolean signature vectors via pattern matching, ANF reduction, and Change-of-Basis (`kSignatureCobCandidate`) [lib/core/OrchestratorPasses.h:42-49]().
*   **Semilinear Passes**: Normalizes, checks, rewrites, and reconstructs masked bitwise expressions (`kSemilinearNormalize`) [lib/core/OrchestratorPasses.h:19-22]().
*   **Decomposition Passes**: Extracts polynomial or product cores (`kExtractProductCore`) and solves residuals using ghost bases or templates [lib/core/OrchestratorPasses.h:24-38]().
*   **Lifting Passes**: Replaces complex subexpressions with virtual variables to reduce dimensionality (`kLiftArithmeticAtoms`) [lib/core/OrchestratorPasses.h:56-58]().

Sources: [lib/core/OrchestratorPasses.h:14-61]()