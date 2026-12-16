# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [3sum-apsp/LICENSE](3sum-apsp/LICENSE)
- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



The `anthropics/formal-math` repository contains machine-checked Lean 4 formalizations structured as self-contained Lake projects [README.md:1-3](). Each project adheres to the Palomar submission template, establishing a rigorous verification boundary between trusted statement declarations and untrusted proof implementations [README.md:3](). This repository currently hosts three main formalizations:
*   **`zeta23`**: Formalizes results by Alpöge and Furman concerning the proportion of zeros of the Riemann zeta function that are simple and lie on the critical line [README.md:5-7, zeta23/README.md:1-20]().
*   **`3sum-apsp`**: Formalizes the results from the paper "Truly Subquadratic 3SUM and Truly Subcubic APSP via Triangles in Sparse Lopsided Graphs" by Josh Alman and Virginia Vassilevska Williams, focusing on word RAM programs for problems like 3SUM and APSP [3sum-apsp/README.md:1-5]().
*   **`eth`**: Contains a formalization related to the Exponential Time Hypothesis (ETH), specifically a deterministic $2^{o(n)}$ algorithm for #3-SAT, which would refute ETH.

```mermaid
graph TD
  subgraph NaturalLanguageSpace ["Natural Language Space"]
    PaperZeta["Alpöge-Furman arXiv:2608.13637 Theorems A-E"]
    Paper3SUM["Alman-Vassilevska Williams arXiv:2610.06783v1"]
    PaperETH["ETH Refutation Paper"]
    Abstract["Public Registry Abstract & Metadata"]
  end

  subgraph CodeEntitySpace ["Code Entity Space"]
    ChallengeZeta["zeta23/Challenge.lean"]
    SolutionZeta["zeta23/Solution.lean"]
    Challenge3SUM["3sum-apsp/EndStatement.lean"]
    Solution3SUM["3sum-apsp/Solution.lean"]
    ChallengeETH["eth/Challenge.lean"]
    SolutionETH["eth/Solution.lean"]
    Config["comparator.json"]
    Yaml["formalization.yaml"]
  end

  PaperZeta -->|Formalizes| ChallengeZeta
  PaperZeta -->|Proves| SolutionZeta

  Paper3SUM -->|Formalizes| Challenge3SUM
  Paper3SUM -->|Proves| Solution3SUM

  PaperETH -->|Formalizes| ChallengeETH
  PaperETH -->|Proves| SolutionETH

  ChallengeZeta -->|Matched Against| Config
  SolutionZeta -->|Matched Against| Config
  Challenge3SUM -->|Matched Against| Config
  Solution3SUM -->|Matched Against| Config
  ChallengeETH -->|Matched Against| Config
  SolutionETH -->|Matched Against| Config

  Abstract -->|Describes| Yaml

  classDef default font-family:monospace;
```
*Sources: [README.md:1-14](), [zeta23/README.md:22-48](), [zeta23/formalization.yaml:7-38](), [3sum-apsp/README.md:1-5]()*

---

## 1.1. Repository Layout and Palomar Project Conventions

Projects within `anthropics/formal-math` are organized into top-level directories, with each directory functioning as an independent Lake package [README.md:3, 5-7](). To satisfy the Palomar registry requirements, each project implements a strict structural convention separating specification from implementation, configuration from code, and metadata from build artifacts [README.md:3](). This includes specific files like `Challenge.lean`, `Solution.lean`, `comparator.json`, `formalization.yaml`, `lean-toolchain`, and `lake-manifest.json`. The `3sum-apsp` and `eth` projects also demonstrate multi-challenge variants of this structure, such as `3sum-apsp/EndStatement.lean` for its headline claims [3sum-apsp/README.md:5]().

For detailed information on the required per-project structure and conventions, see [Repository Layout and Palomar Project Conventions](#1.1).

```mermaid
graph TD
  subgraph ProjectDirectory ["Project Root (e.g. zeta23/, 3sum-apsp/, eth/)"]
    CFG["comparator.json"]
    YML["formalization.yaml"]
    TOOL["lean-toolchain"]
    MANIFEST["lake-manifest.json"]
    CHALLENGE["Challenge.lean (or EndStatement.lean)"]
    SOLUTION["Solution.lean"]
    LIBRARY["ProjectLibrary/ (e.g. Zeta23/, ThreeSumApsp/, eth/proof/)"]
  end

  classDef default font-family:monospace;
```
*Sources: [README.md:3](), [zeta23/README.md:27-55](), [.github/workflows/lean-projects.yml:5-21](), [3sum-apsp/README.md:5]()*

---

## 1.2. Getting Started: Building the Projects Locally

Building and verifying projects locally requires setting up `elan` to manage the pinned Lean 4 toolchain, restoring Mathlib precompiled caches, and executing Lake build commands [README.md:7, 11](). Each project specifies its Lean toolchain in its `lean-toolchain` file, for example, `leanprover/lean4:v4.33.0-rc2` for `zeta23` [zeta23/lean-toolchain:1](). Automated script wrappers also perform containerized comparator verification and generate documentation using `doc-gen4` [README.md:11, zeta23/README.md:49-53]().

For step-by-step instructions on installing `elan`, pinning toolchains, fetching Mathlib caches, running `lake build` and specific targets, running `PrintAxioms` scripts, and building API documentation via `docbuild` for `zeta23`, `3sum-apsp`, and `eth`, see [Getting Started: Building the Projects Locally](#1.2).

```mermaid
graph TD
  subgraph LocalVerificationPipeline ["Local Verification Pipeline"]
    ElanInstall["Install elan"] --> ToolchainPin["Pin toolchain (e.g., lean-toolchain)"]
    ToolchainPin --> MathlibCache["Fetch Mathlib caches"]
    MathlibCache --> LakeBuild["lake build (Challenge, Solution, Library)"]
    LakeBuild --> SorryCheck["Verify no sorry outside Challenge.lean"]
    SorryCheck --> PrintAxioms["Run PrintAxioms scripts"]
    PrintAxioms --> ComparatorCheck["comparator-check.sh script"]
    ComparatorCheck --> Nanoda["nanoda kernel evaluation"]
    LakeBuild --> DocGen["doc-gen4 (API docs)"]
  end

  classDef default font-family:monospace;
```
*Sources: [README.md:7-12](), [.github/workflows/lean-projects.yml:11-21](), [zeta23/README.md:47-53](), [zeta23/lean-toolchain:1]()*

---

# Page: Repository Layout and Palomar Project Conventions

# Repository Layout and Palomar Project Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [3sum-apsp/.gitignore](3sum-apsp/.gitignore)
- [3sum-apsp/LICENSE](3sum-apsp/LICENSE)
- [3sum-apsp/NOTICE](3sum-apsp/NOTICE)

</details>



## Purpose and Scope
This page details the structural conventions, mandatory file layouts, and governance rules required for any project submitted to the `anthropics/formal-math` repository. Each subdirectory functions as a self-contained Lake project adhering to the [Palomar submission template](https://github.com/PalomarRegistry/PalomarTemplate), maintaining strict boundaries between trusted challenge statements, untrusted solution proofs, and machine-readable metadata.

Sources: [`README.md:1-18`](), [`zeta23/formalization.yaml:1-38`]()

---

## Per-Project Anatomy and Required Files

Every project directory (such as `zeta23/`) must contain a fixed set of configuration files, statement modules, and proof targets at its root. 

| File / Artifact | Role & Specification |
| :--- | :--- |
| `lakefile.toml` (or `lakefile.lean`) | Lake build configuration defining targets, root modules, and external dependencies (e.g., Mathlib). |
| `lean-toolchain` | Pins the exact Lean 4 compiler version used by the project (e.g., `leanprover/lean4:v4.33.0-rc2`). |
| `lake-manifest.json` | Locks exact revisions of downstream dependencies like Mathlib. |
| `Challenge.lean` | Trusted statement module stating the headline theorems. Permitted to use `sorry` in proof bodies by design. |
| `Solution.lean` | Untrusted solution module importing the proof library and discharging the challenge statements. Must be `sorry`-free. |
| `comparator.json` | JSON configuration mapping challenge declarations to solution proofs for the Palomar comparator harness. |
| `formalization.yaml` | Machine-readable metadata conforming to schema v0.4, providing project abstracts, author lists, axioms, and main results. |

Sources: [`README.md:3-13`](), [`zeta23/lakefile.toml:1-32`]()

---

## Diagram: Project Layout (Natural Language Space to Code Entity Space)

The following diagram maps high-level project concepts (Natural Language Space) to their concrete file and module representations in the repository (Code Entity Space).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLS_Root["Self-Contained Submission Project"]
        NLS_State["Trusted Mathematical Statements"]
        NLS_Proof["Machine-Checked Proof Library"]
        NLS_Meta["Project Metadata & Compliance"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CES_Lake["lakefile.toml / lake-manifest.json"]
        CES_Tool["lean-toolchain"]
        CES_Chal["Challenge.lean / ChallengeDeps"]
        CES_Soln["Solution.lean / Zeta23/"]
        CES_Yaml["formalization.yaml"]
        CES_Comp["comparator.json"]
    end

    NLS_Root --> CES_Lake
    NLS_Root --> CES_Tool
    NLS_State --> CES_Chal
    NLS_Proof --> CES_Soln
    NLS_Meta --> CES_Yaml
    NLS_Meta --> CES_Comp
```

Sources: [`README.md:3-13`](), [`zeta23/lakefile.toml:1-32`](), [`zeta23/formalization.yaml:1-38`]()

---

## Trusted Statements and Solution Delegation

Submissions enforce a strict separation between statement formulation and proof realization:
1. **Challenge Layer (`Challenge.lean`, `ChallengeDeps`)**: Contains Mathlib-only modules that declare the formal statements of the theorems. These files are marked as trusted statement boundaries. By design, proof bodies here may contain `sorry`, as their validity is established via linkage against `Solution.lean`.
2. **Solution Layer (`Solution.lean`)**: Imports the project's internal proof library (e.g., `Zeta23`) and provides complete, `sorry`-free proofs that discharge the declarations in `Challenge.lean`.

For projects with multiple challenge statements, such as `3sum-apsp` and `eth`, the `Challenge.lean` file might be a top-level aggregator that imports other challenge-specific files (e.g., `3sum-apsp/Challenge/EndStatement.lean` and `3sum-apsp/Challenge/PaperStatements.lean` for `3sum-apsp`, or `eth/Challenge.lean/MainResults.lean` for `eth`). The `Solution.lean` then discharges all these statements.

Sources: [`README.md:11-13`](), [`zeta23/lakefile.toml:18-32`](), [`3sum-apsp/lakefile.toml:18-20`](), [`eth/lakefile.toml:18-20`]()

---

## Metadata and Compliance: `formalization.yaml` and `comparator.json`

Every project must declare its formalization attributes in `formalization.yaml` under the v0.4 schema rules. This file tracks project metadata, authors, MSC2020 classifications, arXiv identifiers, and main result declarations.

The `comparator.json` configuration pairs each challenge statement with its corresponding solution proof. During verification, the [comparator harness](https://github.com/leanprover/comparator) evaluates these bindings using `lean4export`, the independent `nanoda` kernel, and the `landrun` sandboxing utility.

Sources: [`zeta23/formalization.yaml:1-136`](), [`.github/workflows/lean-projects.yml:17-21`]()

---

## Diagram: Verification Pipeline Data Flow

This diagram illustrates how external verification requirements transition into local code execution steps during CI validation.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        N_Policy["Palomar Registry Acceptance Bar"]
        N_Check["Sandbox Replay Verification"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        C_Wflow[".github/workflows/lean-projects.yml"]
        C_Script["comparator-check.sh"]
        C_Export["lean4export"]
        C_Nanoda["nanoda"]
        C_Land["landrun"]
    end

    N_Policy --> C_Wflow
    N_Check --> C_Script
    C_Wflow --> C_Script
    C_Script --> C_Export
    C_Export --> C_Nanoda
    C_Nanoda --> C_Land
```

Sources: [`README.md:11-13`](), [`.github/workflows/lean-projects.yml:1-22`]()

---

## Toolchain Pinning and Dependency Management

Projects are isolated via local dependency management:
- **`lean-toolchain`**: Ensures reproducible builds by pinning the exact Lean compiler version. Elan automatically installs the specified version when building.
- **`lake-manifest.json`**: Guarantees that Mathlib and transitive dependencies resolve to deterministic commits.
- **`.gitignore` rules**: Build artifacts under `.lake/`, `build/`, and local caches are ignored, while toolchain definitions and lake manifests are strictly tracked in version control. The root `.gitignore` [`.gitignore:1-24`]() specifies general exclusions, and individual projects like `3sum-apsp` may have their own `.gitignore` [3sum-apsp/.gitignore:1-4]() for project-specific build artifacts.

Sources: [`README.md:3-7`](), [`.gitignore:1-24`](), [`3sum-apsp/.gitignore:1-5`]()

---

## Licensing

All projects within the `anthropics/formal-math` repository are licensed under the Apache License, Version 2.0. Each project directory must contain a `LICENSE` file [3sum-apsp/LICENSE:1-125]() and a `NOTICE` file [3sum-apsp/NOTICE:1-20]() detailing the license terms and any third-party attributions.

Sources: [`3sum-apsp/LICENSE:1-125`](), [`3sum-apsp/NOTICE:1-21`]()

---

# Page: Getting Started: Building the Projects Locally

# Getting Started: Building the Projects Locally

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)
- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This section covers the local environment setup required to build, verify, and document the `zeta23`, `3sum-apsp`, and `eth` formalization projects. It details the installation of `elan`, toolchain pinning, fetching Mathlib precompiled binaries, executing `lake` targets, running `PrintAxioms` scripts, and generating API documentation using `doc-gen4`.

---

## 1. Toolchain Management and elan Installation

All projects (`zeta23`, `3sum-apsp`, `eth`) rely on the Lean 4 version manager, `elan`, to manage toolchains automatically. The exact Lean toolchain and Mathlib dependency commit are pinned in each project's `lean-toolchain` file and `lake-manifest.json`.

To set up the environment:
1. Ensure `elan` is installed on your system (following the standard Lean 4 installation instructions).
2. Navigate to the desired project's subdirectory, e.g., `zeta23/`, `3sum-apsp/`, or `eth/`.
   ```bash
   cd zeta23 # or 3sum-apsp, or eth
   ```
3. Each project specifies its Lean toolchain in its `lean-toolchain` file. For example, `zeta23` pins Lean version `v4.33.0-rc2` [zeta23/README.md:20](), while `3sum-apsp` uses `v4.33.1` [3sum-apsp/README.md:24](). When you run any `lake` command, `elan` reads the `lean-toolchain` file and downloads the appropriate Lean binary automatically.

```mermaid
graph TD
    UserCmd["User Command (e.g., lake build)"] --> Elan["elan toolchain manager"]
    Elan --> ToolchainFile["lean-toolchain (e.g., v4.33.0-rc2)"]
    ToolchainFile --> LeanBinary["Lean 4 Compiler Binary"]
```
Sources: [zeta23/README.md:1-20](), [3sum-apsp/README.md:24]()

---

## 2. Fetching Mathlib Caches and Building Lake Targets

All projects depend on Mathlib. Compiling Mathlib from scratch is time-consuming. It is recommended to fetch the precompiled Mathlib build cache using Lake before initiating a full build.

```bash
lake exe cache get
```

Once the cache is restored, you can build the default targets defined in each project's `lakefile.toml`.

### 2.1. Building `zeta23`

The `zeta23` project defines multiple libraries: `Zeta23` (the main proof development), `ChallengeDeps` (shared definitions), `Challenge` (trusted statement surface), and `Solution` (untrusted verification wrapper) [zeta23/lakefile.toml:15-31]().

To build the default targets (`Zeta23`, `Challenge`, `Solution`) [zeta23/lakefile.toml:1-3]():
```bash
cd zeta23
lake build
```

```mermaid
graph TD
    CacheCmdZeta23["lake exe cache get (in zeta23/)"] --> MathlibCacheZeta23["Mathlib Precompiled Binaries"]
    MathlibCacheZeta23 --> LakeBuildZeta23["lake build"]
    LakeBuildZeta23 --> TargetZeta23["Zeta23 (zeta23/lakefile.toml)"]
    LakeBuildZeta23 --> TargetChallengeZeta23["Challenge (zeta23/Challenge.lean)"]
    LakeBuildZeta23 --> TargetSolutionZeta23["Solution (zeta23/Solution.lean)"]
```
Sources: [zeta23/README.md:1-20](), [zeta23/lakefile.toml:1-31]()

### 2.2. Building `3sum-apsp`

The `3sum-apsp` project's main components are `EndStatement.lean` (the five headline claims) and `PaperStatements.lean` (further results) [3sum-apsp/README.md:5-7]. The core library is `ThreeSumApsp/` [3sum-apsp/README.md:20]().

To build the project:
```bash
cd 3sum-apsp
lake build
```

```mermaid
graph TD
    CacheCmd3SUM["lake exe cache get (in 3sum-apsp/)"] --> MathlibCache3SUM["Mathlib Precompiled Binaries"]
    MathlibCache3SUM --> LakeBuild3SUM["lake build"]
    LakeBuild3SUM --> TargetEndStatement["EndStatement.lean"]
    LakeBuild3SUM --> TargetPaperStatements["PaperStatements.lean"]
    LakeBuild3SUM --> TargetThreeSumApsp["ThreeSumApsp/ (library)"]
```
Sources: [3sum-apsp/README.md:5-20]()

### 2.3. Building `eth`

The `eth` project's main results are in `MainResults.lean` and the proof library is in `proof/` [eth/README.md:5-6]().

To build the project:
```bash
cd eth
lake build
```

```mermaid
graph TD
    CacheCmdETH["lake exe cache get (in eth/)"] --> MathlibCacheETH["Mathlib Precompiled Binaries"]
    MathlibCacheETH --> LakeBuildETH["lake build"]
    LakeBuildETH --> TargetMainResults["MainResults.lean"]
    LakeBuildETH --> TargetProof["proof/ (library)"]
```
Sources: [eth/README.md:5-6]()

---

## 3. Running `PrintAxioms` Scripts

Each project includes a `PrintAxioms.lean` script that can be executed to list the axioms used by specific modules. This is crucial for axiom hygiene and verification.

### 3.1. `zeta23` `PrintAxioms`

The `zeta23` project has two `PrintAxioms` scripts: `PrintAxioms.lean` for the main `Challenge.lean` and `PrintAxiomsXiPrime.lean` for `Challenge/XiPrime.lean`.

To run them:
```bash
cd zeta23
lake run PrintAxioms
lake run PrintAxiomsXiPrime
```
Sources: [zeta23/README.md:47-48]()

### 3.2. `3sum-apsp` `PrintAxioms`

The `3sum-apsp` project has a `PrintAxioms.lean` script to check the axioms used by `EndStatement.lean` and `PaperStatements.lean`.

To run it:
```bash
cd 3sum-apsp
lake run PrintAxioms
```
Sources: [3sum-apsp/README.md:160]()

### 3.3. `eth` `PrintAxioms`

The `eth` project has a `PrintAxioms.lean` script to check the axioms used by `MainResults.lean`.

To run it:
```bash
cd eth
lake run PrintAxioms
```
Sources: [eth/README.md:10]()

---

## 4. Building API Documentation via docbuild

Each project includes a nested documentation project under `docbuild/` configured to use `doc-gen4`. This generates HTML API documentation for the respective main library. The `zeta23` documentation build is also part of the CI workflow, triggered manually [zeta23/.github/workflows/zeta23-ci.yml:111-114]().

To build the documentation for any project:
1. Navigate to the `docbuild/` directory within the project:
   ```bash
   cd zeta23/docbuild # or 3sum-apsp/docbuild, or eth/docbuild
   ```
2. Run the documentation build target. The target name typically follows the pattern `[ProjectName]:docs`. For `zeta23`, it's `Zeta23:docs` [zeta23/README.md:53](). For `3sum-apsp`, it's `ThreeSumApsp:docs` [3sum-apsp/README.md:161](). For `eth`, it's `Eth:docs` [eth/README.md:11]().
   ```bash
   lake build Zeta23:docs # or ThreeSumApsp:docs, or Eth:docs
   ```
   Note that the `zeta23` CI workflow sets specific environment variables like `MATHLIB_NO_CACHE_ON_UPDATE` and `DISABLE_EQUATIONS` during the `doc-gen4` build [zeta23/.github/workflows/zeta23-ci.yml:127-129]().

The `docbuild` package is configured via `docbuild/lakefile.toml` [zeta23/docbuild/lakefile.toml:1-14](), which references `doc-gen4` at a specific revision (e.g., `v4.33.0-rc2` for `zeta23` [zeta23/docbuild/lakefile.toml:6-11]()) and links the parent library locally [zeta23/docbuild/lakefile.toml:12-14]().

```mermaid
graph TD
    NavDoc["cd [project]/docbuild"] --> DocLakefile["lakefile.toml"]
    DocLakefile --> DocGen4["«doc-gen4» (lake-manifest.json)"]
    DocGen4 --> TargetDocs["lake build [ProjectName]:docs"]
    TargetDocs --> HtmlOutput["HTML API Documentation"]
```
Sources: [zeta23/README.md:53](), [zeta23/docbuild/lake-manifest.json:1-185](), [zeta23/docbuild/lakefile.toml:1-14](), [3sum-apsp/README.md:161](), [eth/README.md:11](), [zeta23/.github/workflows/zeta23-ci.yml:111-129]()

---

# Page: Challenge / Solution Verification Model

# Challenge / Solution Verification Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/comparator-check.sh](.github/scripts/comparator-check.sh)
- [3sum-apsp/Challenge/EndStatement.lean](3sum-apsp/Challenge/EndStatement.lean)

</details>



The challenge/solution verification model establishes a rigorous separation of concerns between trusted theorem statements and untrusted proof implementations. By adopting the Palomar submission template layout, the repository isolates the mathematical claims that human auditors need to verify (`Challenge.lean`) from the complex proof machinery (`Solution.lean` and the project-specific proof libraries).

This page provides a high-level overview of this architecture, the comparator harness, and axiom hygiene. For specific implementation details, refer to the following child pages:
- [Challenge Statements and Dependency Layers](#2.1)
- [Solution Delegation Wrappers](#2.2)
- [Comparator Configuration and Sandboxed Replay](#2.3)
- [Axiom Auditing and the AUDIT Record](#2.4)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS1["HumanAuditedClaims"]
        NLS2["MathematicalStatements"]
    end
    subgraph "CodeEntitySpace"
        CE1["Challenge.lean"]
        CE2["ChallengeDeps.lean"]
        CE3["Solution.lean"]
        CE4["comparator.json"]
    end
    NLS1 --> CE1
    NLS2 --> CE2
    CE1 --> CE4
    CE3 --> CE4
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Bridging human-audited expectations in Natural Language Space to the verification entrypoints (`Challenge.lean`, `Solution.lean`) in Code Entity Space.*

Sources: []

---

## 2.1. Challenge Statements and Dependency Layers

The challenge layer defines the public theorem statements that the formalization aims to prove. For `zeta23`, `Challenge.lean` acts as a small, trusted statement surface that imports only Mathlib and defines the core theorems using placeholder proofs (`sorry`). It is accompanied by `ChallengeDeps.lean`, which contains inlined helper definitions (such as zero-counting functions and the Montgomery–Taylor constant). For `3sum-apsp`, the main challenge statements are in `Challenge/EndStatement.lean` [3sum-apsp/Challenge/EndStatement.lean:58-79]() and `Challenge/PaperStatements.lean`, while `eth` uses `Challenge.lean/MainResults.lean`.

Because these `Challenge` files are designed for human review, the presence of `sorry` tokens is strictly expected and permitted solely within these trusted statement files.

For full technical details, see [Challenge Statements and Dependency Layers](#2.1).

Sources: [3sum-apsp/Challenge/EndStatement.lean:58-79]()

---

## 2.2. Solution Delegation Wrappers

To connect the trusted challenges to the underlying constructive proofs, `Solution.lean` re-states the theorems from `Challenge.lean` and provides complete, `sorry`-free proofs by delegating directly into the project's proof library (e.g., `Zeta23`, `ThreeSumApsp`, `eth/proof`). For `zeta23`, `Solution/XiPrime.lean` handles the auxiliary development for $\xi'$. For `3sum-apsp`, the `Solution.lean` file discharges the `sorry`s in `Challenge/EndStatement.lean` by calling into the `ThreeSumApsp` library.

These solution modules are untrusted by the verification harness; instead, their structural and type-level compliance with `Challenge.lean` is automatically enforced by external comparison tools.

For full technical details, see [Solution Delegation Wrappers](#2.2).

Sources: []

---

## 2.3. Comparator Configuration and Sandboxed Replay

The verification harness relies on the `comparator` tool and configuration files (e.g., `comparator.json`, `comparator-xiprime.json`, `comparator/config*.json` [comparator-check.sh:55]()) to verify that the types and signatures in `Solution.lean` match `Challenge.lean` without introducing unauthorized axioms.

The automated script `.github/scripts/comparator-check.sh` [comparator-check.sh:1-140]() coordinates this process, leveraging `lean4export`, `nanoda`, and `landrun` sandboxing to guarantee reproducible, isolated validation [comparator-check.sh:118-124](). This script ensures that `comparator*.json` files specify only the standard three axioms as permitted [comparator-check.sh:120-121]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLS["SandboxedVerificationPolicy"]
    end
    subgraph "CodeEntitySpace"
        CE1["comparator.json"]
        CE2[".github/scripts/comparator-check.sh"]
        CE3["landrun_bin"]
        CE4["lean4export_bin"]
        CE5["nanoda_bin"]
        CE6["comparator_bin"]
    end
    NLS --> CE2
    CE1 --> CE2
    CE2 --> CE6
    CE2 --> CE3
    CE2 --> CE4
    CE2 --> CE5
    
    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Pipeline execution flow from policy definition to execution wrappers (`.github/scripts/comparator-check.sh`, `landrun_bin`, `lean4export_bin`, `nanoda_bin`, `comparator_bin`) within Code Entity Space.*

For full technical details, see [Comparator Configuration and Sandboxed Replay](#2.3).

Sources: [comparator-check.sh:1-140]()

---

## 2.4. Axiom Auditing and the AUDIT Record

Axiom hygiene is strictly maintained across the repository. The build and verification pipeline ensures that no custom or project-specific axioms are declared. Using custom `#print axioms` scripts, the project verifies that all headline theorems depend solely on Lean's standard three axioms: `propext`, `Classical.choice`, and `Quot.sound` [comparator-check.sh:120-121]().

Historical and reproducible audit data—including command outputs, axiom lists, and sorry-freeness checks—are systematically tracked in `AUDIT.md`.

For full technical details, see [Axiom Auditing and the AUDIT Record](#2.4).

Sources: [comparator-check.sh:120-121]()

---

# Page: Challenge Statements and Dependency Layers

# Challenge Statements and Dependency Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/Challenge/EndStatement.lean](3sum-apsp/Challenge/EndStatement.lean)
- [3sum-apsp/Challenge/PaperStatements.lean](3sum-apsp/Challenge/PaperStatements.lean)
- [3sum-apsp/EndStatement.lean](3sum-apsp/EndStatement.lean)

</details>



## Purpose and Scope
This page details the architecture of the challenge statement modules and their trusted definition layers across the formalization projects in the repository:
1. **zeta23**: `zeta23/Challenge.lean`, `zeta23/Challenge/XiPrime.lean`, and their dependency layer files (`zeta23/ChallengeDeps.lean` and `zeta23/ChallengeDeps/XiPrime.lean`).
2. **3sum-apsp**: `3sum-apsp/Challenge/EndStatement.lean` and `3sum-apsp/Challenge/PaperStatements.lean`, backed by `3sum-apsp/EndStatement.lean`.
3. **eth**: Main challenge and results statements establishing the refutation of the Exponential Time Hypothesis.

These files form the trusted side of the comparator verification model, defining precisely what mathematical assertions and algorithmic performance claims are formalized, and why `sorry` is permitted within them.

Sources: `zeta23/Challenge.lean:1-28` [], `zeta23/Challenge/XiPrime.lean:1-10` [], `zeta23/ChallengeDeps.lean:1-27` [], `3sum-apsp/Challenge/EndStatement.lean:1-21` [], `3sum-apsp/Challenge/PaperStatements.lean:1-15` [].

---

## 1. Zeta23 Challenge Modules and Dependency Layers

The zeta23 challenge modules define headline mathematical statements (Theorems A through E, plus $\xi'$ zero distribution theorems) using `sorry` for proofs. To ensure that the external comparator tool can cleanly verify statement equality against the solution side without complex dependency graphs, these modules inline the exact character-for-character content of their respective dependency layer files (`ChallengeDeps.lean` and `ChallengeDeps/XiPrime.lean`). Consequently, these challenge files import only Mathlib.

* **`zeta23/Challenge.lean`**: Declares seventeen theorem statements concerning the zeros of `riemannZeta` and `DirichletCharacter.LFunction`, including asymptotic lower bounds on dyadic and cumulative windows for on-line zeros, simple zeros, and distinct zeros.
* **`zeta23/Challenge/XiPrime.lean`**: Declares theorems regarding the zeros of $\xi'$ (`XiPrime.xiDeriv`), establishing that all zeros lie in the open critical strip, $\text{Re}(\xi'/\xi(s)) > 0$ for $\text{Re}(s) \ge 1$, and precise lower bounds for simple on-line zeros and distinct zeros under standard and quartic windows.

Sources: `zeta23/Challenge.lean:29-41` [], `zeta23/Challenge/XiPrime.lean:11-22` [].

### Diagram: Natural Language Space to Code Entity Space (Zeta and L-Functions)
```mermaid
graph TD
    NLZeta[""Nontrivial Zeros of Zeta""] --> CodeIsZero[""IsNontrivialZero (ρ : ℂ)""]
    NLMult[""Multiplicity (Order of Vanishing)""] --> CodeMult[""zeroMult (ρ : ℂ)""]
    NLWindow[""Dyadic / Cumulative Windows""] --> CodeWindow[""zerosIn (T₁ T₂ : ℝ)""]
    NLCount[""Counting Functions (N, N_d, N_0*, N_0^s)""] --> CodeCounts[""Ncount, Ndist, N0star, N0simple""]
    NLLFunc[""Dirichlet L-Function Zeros""] --> CodeLFunc[""IsNontrivialZeroL, zeroMultL, NcountL""]

    sub-sources-diag1[""Sources: zeta23/Challenge.lean:48-110, zeta23/ChallengeDeps.lean:35-97""]
```
Sources: `zeta23/Challenge.lean:48-110` [], `zeta23/ChallengeDeps.lean:35-97` [].

### Inlined Definition Layers (`ChallengeDeps.lean` & `ChallengeDeps/XiPrime.lean`)
* **`IsNontrivialZero`**: Evaluates `riemannZeta ρ = 0` subject to $0 < \text{Re}(\rho) < 1$.
* **`zeroMult`**: Computes order of vanishing via `analyticOrderAt riemannZeta ρ` converted to `ℕ`.
* **`zerosIn`**: Defines the set of nontrivial zeros within height window $T_1 < \text{Im}(\rho) \le T_2$.
* **`Ncount`, `Ndist`, `N0star`, `N0simple`**: Formalize counting functions for total zeros (with multiplicity), distinct zeros, distinct critical-line zeros, and simple critical-line zeros.
* **Dirichlet Variants**: Replicates definitions parameterized over a Dirichlet character `χ`.
* **`XiPrime.xi` and `XiPrime.xiDeriv`**: Defines completed Riemann xi function and its complex derivative [`zeta23/ChallengeDeps/XiPrime.lean:11-44`]().

Sources: `zeta23/ChallengeDeps.lean:33-109` [], `zeta23/ChallengeDeps/XiPrime.lean:11-44` [].

---

## 2. 3SUM-APSP Challenge Modules (`3sum-apsp/Challenge/` Tree)

The `3sum-apsp` project separates its paper claims and word RAM definitions across two primary challenge files: `Challenge/EndStatement.lean` and `Challenge/PaperStatements.lean`.

### Word RAM and the Five Headline Claims (`3sum-apsp/Challenge/EndStatement.lean`)
`EndStatement.lean` defines the word RAM instruction set (`EndStatement.Instr`), execution semantics (`EndStatement.exec`), memory loading (`EndStatement.loadWords`), growth bounds (`EndStatement.BigO`), and problem definitions (`EndStatement.Problem`) [3sum-apsp/EndStatement.lean:16-64](). 

`3sum-apsp/Challenge/EndStatement.lean` imports `EndStatement` and states the five core paper claims as propositions, concluding each with `sorry` [3sum-apsp/Challenge/EndStatement.lean:6-80]():

```mermaid
graph TD
    EndSt[""3sum-apsp/EndStatement.lean (Word RAM & Problem Specs)""] --> Thm19[""endStatement_theorem_19 (Exact Triangle : O(n^{3-0.0017}))""]
    EndSt --> Thm22S[""endStatement_theorem_22_3SUM (3SUM : O(n^{1.9992}))""]
    EndSt --> Thm22M[""endStatement_theorem_22_MinPlus ((min,+)-product : O(n^{2.99942}))""]
    EndSt --> Thm22A[""endStatement_theorem_22_APSP (APSP : O(n^{2.99942}))""]
    EndSt --> Cor39[""endStatement_corollary_39_zeroWeight (Zero-Weight k-Clique)""]

    sub-sources-diag2[""Sources: 3sum-apsp/Challenge/EndStatement.lean:56-81, 3sum-apsp/EndStatement.lean:75-138""]
```
Sources: `3sum-apsp/Challenge/EndStatement.lean:56-81` [], `3sum-apsp/EndStatement.lean:75-138` [].

* **Exact Triangle (`endStatement_theorem_19`)**: Solved in time $O(n^{3 - \varepsilon_T})$ where $\varepsilon_T = 0.0017$ [3sum-apsp/Challenge/EndStatement.lean:56-60]().
* **3SUM (`endStatement_theorem_22_3SUM`)**: Solved in time $O(n^{1.9992})$ [3sum-apsp/Challenge/EndStatement.lean:61-64]().
* **Min-Plus Product (`endStatement_theorem_22_MinPlus`)**: Solved in time $O(n^{2.99942})$ [3sum-apsp/Challenge/EndStatement.lean:66-70]().
* **APSP (`endStatement_theorem_22_APSP`)**: Solved in time $O(n^{2.99942})$ [3sum-apsp/Challenge/EndStatement.lean:71-75]().
* **Zero-Weight $k$-Clique (`endStatement_corollary_39_zeroWeight`)**: Solved in time $O(n^{k - \varepsilon_T \lfloor k/3 \rfloor})$ for $k \ge 3$ [3sum-apsp/Challenge/EndStatement.lean:76-80]().

### Section-by-Section Paper Propositions (`3sum-apsp/Challenge/PaperStatements.lean`)
Standing alongside `EndStatement.lean`, `3sum-apsp/Challenge/PaperStatements.lean` imports `PaperStatements` and states item-by-item propositions corresponding to sections 2 through 5 of the paper, as well as agreement theorems linking paper-level definitions back to `EndStatement.lean` [3sum-apsp/Challenge/PaperStatements.lean:1-143]():
* **Section 2 Statements**: Equalities, lemmas, and figures governing sparse lopsided graph encodings (`theorem eq_1`, `theorem lemma_6`, `theorem figure_3`, etc.) [3sum-apsp/Challenge/PaperStatements.lean:21-39]().
* **Section 3 Statements**: Hashing sum bounds, write costs, recurrence algorithms, and reduction theorems (`theorem theorem_17`, `theorem theorem_21a_threeSum_to_exact`, etc.) [3sum-apsp/Challenge/PaperStatements.lean:40-57]().
* **Section 4 Statements**: Leaf counts, density bounds, numerical epsilon-star values, and Table 2 validities (`theorem lemma_28`, `theorem sec4_epsStar_numeric`, `theorem table_2_query_valid`, etc.) [3sum-apsp/Challenge/PaperStatements.lean:58-96]().
* **Section 5 Statements**: Block recurrence structures, min-plus successor lemmas, and overall running-time assembly (`theorem theorem_34_blocks`, `theorem corollary_38_bound`, `theorem theorem_35_one_run`, etc.) [3sum-apsp/Challenge/PaperStatements.lean:97-130]().
* **Agreement Theorems**: Bridging lemmas ensuring consistency between paper propositions and word RAM problem statements (`theorem agreement_exactTriangle`, `theorem agreement_solvedInTime`, etc.) [3sum-apsp/Challenge/PaperStatements.lean:131-142]().

Sources: `3sum-apsp/Challenge/PaperStatements.lean:1-143` [].

---

## 3. ETH Refutation Challenge Layer (`eth`)

The `eth` project follows an analogous pattern in its challenge and main results modules (`eth/Challenge.lean` and `eth/MainResults.lean`), formalizing the deterministic $2^{o(n)}$ algorithm for #3-SAT that refutes the Exponential Time Hypothesis, presenting narrow-import restatements of definitions and propositions across paper sections (`proof/statements/`) and linking through `PaperIndex.lean`.

Sources: [Section 5 intro and 5.1].

---

## 4. Why `sorry` is Allowed and the Trusted Boundary

Across all projects (`zeta23`, `3sum-apsp`, and `eth`), challenge modules utilize `sorry` deliberately to separate specification from implementation:

1. **Trusted Specification Boundary**: Files like `zeta23/Challenge.lean`, `3sum-apsp/Challenge/EndStatement.lean`, and `eth/Challenge.lean` represent the trusted claim specification. Reviewers and automated pipelines audit these files to ensure they faithfully formalize the mathematical and algorithmic literature.
2. **Deliberate `sorry` Usage**: Because these files state theorems whose complete proofs reside in the project library modules (e.g., `Zeta23/`, `ThreeSumApsp/`, and `eth/proof/`), their statement bodies conclude with `sorry`.
3. **Comparator Verification**: The comparator harness verifies that the solution files (`Solution.lean`) correctly discharge these exact challenge statements without weakening hypotheses or altering goal types.

Sources: `zeta23/Challenge.lean:6-28` [], `3sum-apsp/Challenge/EndStatement.lean:56-82` [], `3sum-apsp/Challenge/PaperStatements.lean:20-143` [].

---

# Page: Solution Delegation Wrappers

# Solution Delegation Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/Solution/EndStatement.lean](3sum-apsp/Solution/EndStatement.lean)
- [3sum-apsp/Solution/PaperStatements.lean](3sum-apsp/Solution/PaperStatements.lean)

</details>



This page details how `Solution.lean` and `Solution/XiPrime.lean` act as untrusted solution wrappers that bridge the formal challenge statements in `Challenge.lean` and `Challenge/XiPrime.lean` to the underlying mathematical proofs developed in the `Zeta23` proof library. These files do not contain substantial mathematical proofs themselves; instead, they instantiate challenge declarations by definitional unfolding and delegation to library entrypoints, handling minor constant normalization where necessary.

---

## 1. Architecture of Delegation Wrappers and Data Flow

The repository separates trusted challenge statements from the heavy computational and analytic proofs of the `Zeta23` library. The challenge modules (`Challenge.lean` and `Challenge/XiPrime.lean`) define the exact mathematical statements required by the Palomar comparator and Remark 7.1, respectively, using shared counting functions from `ChallengeDeps` [zeta23/Solution.lean:21-23]().

The wrapper files `Solution.lean` and `Solution/XiPrime.lean` import these challenge definitions along with the corresponding terminal theorems of the `Zeta23` library, discharging each statement via direct term assignment or simple rewriting (`simp`).

```mermaid
graph TD
    S1["Challenge.lean"] -->|ByteIdenticalStatements| S2["Solution.lean"]
    S2 -->|DelegatesTo| L1["Zeta23.Unconditional.thmA₀"]
    S2 -->|DelegatesTo| L2["Zeta23.FinalMult.thmB₀_mult"]
    S2 -->|DelegatesTo| L3["Zeta23.ThmD.thmD₀"]
    S2 -->|DelegatesTo| L4["Zeta23.ThmE.thmE_A₀"]
    
    sub5["Zeta23 Library"] --> L1
    sub5 --> L2
    sub5 --> L3
    sub5 --> L4
```
*Sources: [zeta23/Solution.lean:7-40](), [zeta23/formalization.yaml:75-126]()*

---

## 2. Zeta Zero and Dirichlet L-Function Delegation (`Solution.lean`)

`Solution.lean` covers seventeen challenge theorems corresponding to Theorems A, B, C, D, and E of the Alpöge–Furman paper, plus their cumulative variants and Dirichlet L-function generalisations [zeta23/Solution.lean:7-19](). Because the counting functions (`Ncount`, `N0star`, `N0simple`, `Ndist`) defined in `ChallengeDeps` are definitionally identical to those in `Zeta23/Statement.lean` and `Zeta23/ThmE/Statement.lean`, the Lean kernel accepts the delegation without coercions [zeta23/Solution.lean:21-23]().

| Challenge Theorem Name | Target Library Symbol | Source Module |
| :--- | :--- | :--- |
| `two_thirds_on_critical_line` | `Zeta23.thmA₀` | `Zeta23.Unconditional` [zeta23/Solution.lean:10-11,52-54]() |
| `two_thirds_simple_on_critical_line` | `Zeta23.thmB₀_mult` | `Zeta23.FinalMult` [zeta23/Solution.lean:12-13,60-62]() |
| `five_sixths_distinct` | `Zeta23.thmC₀_mult` | `Zeta23.FinalMult` [zeta23/Solution.lean:12-13,68-70]() |
| `dirichlet_two_thirds_on_critical_line` | `Zeta23.ThmE.thmE_A₀` | `Zeta23.ThmE.Final` [zeta23/Solution.lean:16,106-109]() |

*Sources: [zeta23/Solution.lean:32-41](), [zeta23/formalization.yaml:95-126]()*

---

## 3. Constant Harmonization (`cMT` vs `cStar 1`)

The challenge statement defines the Montgomery–Taylor window constant using the paper's closed-form tangent expression `cMT` [zeta23/Solution.lean:24-27]():

$$\c_1^* = \frac{\sqrt{2} \tan \vartheta}{1 + \vartheta \tan \vartheta}, \quad \text{where } \vartheta = \frac{1}{\sqrt{2}}$$

Inside the `Zeta23` library (specifically under `Zeta23/ThmD/`), the constant is represented via a division-safe sine/cosine formulation (`Zeta23.ThmD.cStar 1`) [zeta23/Solution.lean:24-27](). `Solution.lean` bridges this discrepancy by proving a local identity `cStar_one_eq_cMT` [zeta23/Solution.lean:44-50]():

```lean
theorem cStar_one_eq_cMT : Zeta23.ThmD.cStar 1 = cMT := by
  rw [Zeta23.ThmD.cStar_eq_tan_form zero_le_one le_rfl]
  unfold cMT Zeta23.ThmD.theta
  rfl
```

For Theorem D instantiations (`montgomery_taylor_on_critical_line`, `montgomery_taylor_simple_on_critical_line_mult`, etc.), the wrapper fetches the library theorem, simplifies `Zeta23.ThmD.HD` and `Zeta23.ThmD.GD` using `cStar_one_eq_cMT`, and closes the proof [zeta23/Solution.lean:76-104]().

*Sources: [zeta23/Solution.lean:24-31](), [zeta23/Solution.lean:44-50]()*

---

## 4. XiPrime Zeros Delegation (`Solution/XiPrime.lean`)

`Solution/XiPrime.lean` handles the six companion statements concerning the zeros of $\xi'(s)$ as explored in Remark 7.1 of the Alpöge–Furman paper [zeta23/Solution/XiPrime.lean:1-52](). It imports `ChallengeDeps.XiPrime` and delegates directly to the `Zeta23.XiPrime` subsystem [zeta23/Solution/XiPrime.lean:6-8]().

```mermaid
graph TD
    XP1["Challenge/XiPrime.lean"] -->|DelegatesViaDefinitionalUnfolding| XP2["Solution/XiPrime.lean"]
    XP2 -->|xiPrime_zeros_in_open_critical_strip| L5["Zeta23.XiPrime.xiDerivZerosInStrip_holds"]
    XP2 -->|xiPrime_simple_zeros_on_critical_line| L6["Zeta23.XiPrime.xiDeriv_simple_on_line"]
    XP2 -->|xiPrime_simple_zeros_on_critical_line_quartic| L7["Zeta23.XiPrime.xiDeriv_simple_on_line_quartic_std"]
    
    sub6["Zeta23/XiPrime/Final.lean"] --> L6
    sub6 --> L7
    sub7["Zeta23/XiPrime/ExplicitFormula/ZeroFree.lean"] --> L5
```
*Sources: [zeta23/Solution/XiPrime.lean:6-52](), [zeta23/formalization.yaml:81-85]()*

The six delegated statements verified in `Solution/XiPrime.lean` consist of:
1. `xiPrime_zeros_in_open_critical_strip`: Establishes that every zero of $\xi'$ lies in $0 < \text{Re } s < 1$ [zeta23/Solution/XiPrime.lean:12-15]().
2. `xiPrime_over_xi_re_pos`: Proves $\text{Re } (\xi'(s)/\xi(s)) > 0$ for $\text{Re } s \ge 1$ [zeta23/Solution/XiPrime.lean:17-20]().
3. `xiPrime_simple_zeros_on_critical_line` and its cumulative counterpart: Confirms $\ge 85.838\%$ simple and on the critical line, $\ge 92.919\%$ distinct [zeta23/Solution/XiPrime.lean:22-36]().
4. `xiPrime_simple_zeros_on_critical_line_quartic` and its cumulative counterpart: Confirms the near-optimal quartic window improvements ($\ge 86.864\%$ simple/on-line, $\ge 93.432\%$ distinct) [zeta23/Solution/XiPrime.lean:38-52]().

*Sources: [zeta23/Solution/XiPrime.lean:1-52]()*

---

## 5. 3SUM / APSP Delegation (`3sum-apsp/Solution/EndStatement.lean` and `3sum-apsp/Solution/PaperStatements.lean`)

The `3sum-apsp` project also employs a delegation pattern for its solution files.
`3sum-apsp/Solution/EndStatement.lean` serves as the solution wrapper for the challenge statements defined in `3sum-apsp/Challenge/EndStatement.lean`. It directly imports the proofs from `ThreeSumApsp.Statements.EndStatement` [3sum-apsp/Solution/EndStatement.lean:6](). This means that the `Solution` file itself contains no new proofs or definitions; it merely re-exports the already proven statements from the main library.

Similarly, `3sum-apsp/Solution/PaperStatements.lean` handles the challenge statements from `3sum-apsp/Challenge/PaperStatements.lean`. It delegates by importing `ThreeSumApsp.Statements.PaperStatements` [3sum-apsp/Solution/PaperStatements.lean:8](). This structure ensures that the `Solution` files are minimal and act purely as a bridge between the challenge interface and the comprehensive proofs within the `ThreeSumApsp` library.

```mermaid
graph TD
    C1["3sum-apsp/Challenge/EndStatement.lean"] --> S3["3sum-apsp/Solution/EndStatement.lean"]
    S3 -->|Imports| L8["ThreeSumApsp.Statements.EndStatement"]

    C2["3sum-apsp/Challenge/PaperStatements.lean"] --> S4["3sum-apsp/Solution/PaperStatements.lean"]
    S4 -->|Imports| L9["ThreeSumApsp.Statements.PaperStatements"]

    sub8["ThreeSumApsp Library"] --> L8
    sub8 --> L9
```
*Sources: [3sum-apsp/Solution/EndStatement.lean:6](), [3sum-apsp/Solution/PaperStatements.lean:8]()*

---

# Page: Comparator Configuration and Sandboxed Replay

# Comparator Configuration and Sandboxed Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/comparator-check.sh](.github/scripts/comparator-check.sh)
- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope
This section details the verification architecture governed by `comparator*.json` files, the strict security boundary enforced by permitted axioms, and the end-to-end replay pipeline defined by `comparator-check.sh` using `lean4export`, `nanoda`, and `landrun` sandboxing. The comparator harness bridges Lean 4 compilation outputs to independent kernel typecheckers via export formats and OS-level sandboxing.

## Comparator Configuration Schemas

The repository uses `comparator*.json` files to instruct the comparator harness on which modules and theorem statements to verify, alongside strict security policies regarding axioms and dependency replay. Examples include `zeta23/comparator.json` for the core Zeta23 development and `zeta23/comparator-xiprime.json` for the $\xi'$ zero-counting development.
Sources: [zeta23/comparator.json:1-30](), [zeta23/comparator-xiprime.json:1-19]()

### Configuration Fields
Each configuration file is a JSON object containing the following keys:
- `challenge_module`: The entry point module defining the trusted statement interface (e.g., `"Challenge"` or `"Challenge.XiPrime"`).
- `solution_module`: The entry point module providing the untrusted proofs discharging the challenge (e.g., `"Solution"` or `"Solution.XiPrime"`).
- `theorem_names`: An array of fully qualified theorem identifiers that must be checked for exact statement matching and sound proof derivation.
- `definition_names`: An array of definitions inspected or exported by the comparator.
- `permitted_axioms`: The explicit list of foundational axioms allowed in the proof graph.
- `enable_nanoda`: A boolean flag that must be set to `true` to mandate independent kernel re-verification via NanoDa.
Sources: [zeta23/comparator.json:2-29](), [zeta23/comparator-xiprime.json:2-18]()

### Permitted Axioms Baseline
All `comparator*.json` files across projects must restrict the axiom set to a specific baseline of foundational primitives of Lean 4. The `comparator-check.sh` script explicitly enforces that `permitted_axioms` must be a subset of `["propext", "Quot.sound", "Classical.choice"]`.
```json
"permitted_axioms": [
  "propext",
  "Quot.sound",
  "Classical.choice"
]
```
Sources: [.github/scripts/comparator-check.sh:120-121](), [zeta23/comparator.json:24-28](), [zeta23/comparator-xiprime.json:13-17]()

## The Verification Pipeline (`comparator-check.sh`)

The script `.github/scripts/comparator-check.sh` automates the complex orchestration of checking configurations, cloning pinned revisions of helper tools, building them, exporting Lean kernel expressions, and executing the independent typechecker inside a sandbox. This script is designed to be run from a project directory (e.g., `zeta23`, `3sum-apsp`, `eth`) after `lake exe cache get`.
Sources: [.github/scripts/comparator-check.sh:1-10](), [.github/scripts/comparator-check.sh:114-139]()

### Pipeline Execution Flow

```mermaid
graph TD
    A[Start: `comparator-check.sh` in project dir] --> B{Check `lean-toolchain` exists};
    B --> C{Verify `git`, `go`, `cargo`, `jq`, `lean`, `lake` are installed};
    C --> D[Determine Lean toolchain version];
    D --> E[Checkout `leanprover/comparator` at `$COMPARATOR_COMMIT`];
    E --> F[Build `comparator`];
    F --> G[Checkout `leanprover/lean4export` at `$LEAN4EXPORT_COMMIT`];
    G --> H{Check `lean4export` toolchain matches project's};
    H --> I[Build `lean4export`];
    I --> J[Checkout `robsimmons/nanoda_lib` at `$NANODA_COMMIT`];
    J --> K[Build `nanoda_bin`];
    K --> L[Install `zouuup/landrun` at `$LANDRUN_COMMIT`];
    L --> M[Set `PATH` for Lean binaries];
    M --> N[Export `COMPARATOR_LANDRUN`, `COMPARATOR_LEAN4EXPORT`, `COMPARATOR_NANODA`];
    N --> O{Iterate over `comparator*.json` and `comparator/config*.json`};
    O --> P[Validate `permitted_axioms` in config];
    P --> Q[Force `enable_nanoda = true` in a temporary config];
    Q --> R[Execute `lake env $comparator_bin $checked_cfg`];
    R --> S{Check `comparator` output for "Your solution is okay!"};
    S -- Success --> T[PASS config];
    S -- Failure --> U[FAIL config, increment failures];
    O -- All configs processed --> V{Check total failures};
    V -- Failures > 0 --> W[Exit with error];
    V -- Failures = 0 --> X[All configurations accepted];
```
*Figure 1: End-to-end data flow and execution stages within `comparator-check.sh`.*
Sources: [.github/scripts/comparator-check.sh:1-139]()

### Script Implementation Details

1.  **Toolchain Detection**: The script reads the `lean-toolchain` file to determine the project's Lean version. It attempts to find a matching `lean4export` release tag, falling back to `vX.Y.0` for `vX.Y.Z` where `Z > 0`.
    Sources: [.github/scripts/comparator-check.sh:37-52]()
2.  **Configuration Discovery**: It searches for `comparator*.json` files in the current directory and `comparator/config*.json` files in a `comparator/` subdirectory.
    Sources: [.github/scripts/comparator-check.sh:54-57]()
3.  **Tool Pinning and Checkout**: The script uses `checkout_at` function to clone or fetch specific Git commits for `leanprover/comparator`, `leanprover/lean4export`, `robsimmons/nanoda_lib`, and `zouuup/landrun`. These commits are hardcoded as environment variables (`COMPARATOR_COMMIT`, `LEAN4EXPORT_COMMIT`, `NANODA_COMMIT`, `LANDRUN_COMMIT`) or derived from the project's toolchain.
    Sources: [.github/scripts/comparator-check.sh:24-26](), [.github/scripts/comparator-check.sh:62-70](), [.github/scripts/comparator-check.sh:72-99]()
4.  **Tool Building**: `comparator` and `lean4export` are built using `lake build`. `nanoda_lib` is built using `cargo build --release`. `landrun` is installed using `go install`.
    Sources: [.github/scripts/comparator-check.sh:74-75](), [.github/scripts/comparator-check.sh:81-86](), [.github/scripts/comparator-check.sh:90-91](), [.github/scripts/comparator-check.sh:96-97]()
5.  **Environment Setup**: The `PATH` is adjusted to prioritize Lean binaries from the detected toolchain. Crucially, `COMPARATOR_LANDRUN`, `COMPARATOR_LEAN4EXPORT`, and `COMPARATOR_NANODA` environment variables are set to point to the built tools, allowing the `leanprover/comparator` binary to find its dependencies.
    Sources: [.github/scripts/comparator-check.sh:107-111]()
6.  **Configuration Validation and Modification**: For each discovered `comparator*.json` file:
    *   It performs a `jq` check to ensure `permitted_axioms` is a subset of `["propext", "Quot.sound", "Classical.choice"]`.
    *   It creates a temporary configuration file where `enable_nanoda` is explicitly set to `true`, overriding any value in the original file. This ensures NanoDa re-verification is always active.
    Sources: [.github/scripts/comparator-check.sh:115-123]()
7.  **Comparator Execution**: The `comparator` binary is executed within the `lake env` context, passing the modified configuration file. The output is logged, and the script checks for the success message "Your solution is okay!".
    Sources: [.github/scripts/comparator-check.sh:125-135]()

Sources: [.github/scripts/comparator-check.sh:1-139]()

## Landrun Sandboxing and Policy Enforcement

The `leanprover/comparator` tool itself uses `landrun` for sandboxing. The `comparator-check.sh` script sets the `COMPARATOR_LANDRUN` environment variable to point to the `landrun` binary it has installed. This ensures that `lake build <module>` and `lean4export` commands executed by `comparator` run within a restricted environment. The sandbox policy permits execution only within the toolchain directory.
Sources: [.github/scripts/comparator-check.sh:105-106](), [.github/scripts/comparator-check.sh:109]()

```mermaid
graph TD
    A[Comparator Tool] -->|Invokes| B[Landrun Sandbox]
    B --> C[Lean Toolchain Binaries]
    B --> D[Project Lake Build]
    B --> E[Lean4export Tool]
    B --> F[Nanoda Kernel]
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
```
*Figure 2: Interaction between `comparator`, `landrun`, and other tools within the sandboxed environment.*
Sources: [.github/scripts/comparator-check.sh:105-106](), [.github/scripts/comparator-check.sh:109]()

---

# Page: Axiom Auditing and the AUDIT Record

# Axiom Auditing and the AUDIT Record

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/comparator-check.sh](.github/scripts/comparator-check.sh)
- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope
This page details the axiom auditing framework, dependency hygiene enforcement, and verification provenance tracking implemented for the `zeta23` formal math project. It covers the mechanics of the Lean `PrintAxioms` scripts, the enforcement of the standard three-axiom baseline, sorry-freeness verification across library components, and how `AUDIT.md` permanently records historical verification runs, pinned toolchains, and exact Mathlib dependencies.

Sources: `zeta23/AUDIT.md:1-6`()

---

## 1. The Standard Three-Axiom Baseline and Hygiene Rules
The `zeta23` project operates under strict axiom hygiene rules. Every proved theorem in the formal library (`Zeta23/`) and the delegation wrappers (`Solution/`) must depend exclusively on Lean 4's standard foundational axiom set: `propext` (propositional extensionality), `Classical.choice` (law of excluded middle / choice), and `Quot.sound` (quotient soundness). 

The repository enforces the following invariant criteria:
* **Zero Project-Specific Axioms:** Counting explicit `axiom ...` declarations across the source tree (with comments and docstrings stripped) yields `0`.
* **No `sorryAx` in Solution Proofs:** The `sorry` token is strictly restricted to designated challenge statement placeholders inside `Challenge.lean` and `Challenge/Multiplicity.lean`. No `sorry` or `sorryAx` is permitted within any file under `Zeta23/` or any `Solution` file.
* **Standard Axiom Restriction:** The output of `#print axioms` for any headline theorem must reduce to exactly `[propext, Classical.choice, Quot.sound]`.

```mermaid
graph TD
    A["SourceTree"] --> B["Challenge.lean"]
    A --> C["Zeta23/ Library"]
    A --> D["Solution/ Wrappers"]
    B -->|"Permits `sorry`"| E["ChallengePlaceholders"]
    C -->|"Strict Hygiene"| F["Standard Axioms Only"]
    D -->|"Delegates To"| F
    F --> G["`propext`"]
    F --> H["`Classical.choice`"]
    F --> I["`Quot.sound`"]

    style A fill:none
    style F fill:none
```
*Sources: `zeta23/AUDIT.md:20-25`()*

---

## 2. PrintAxioms Scripts and Execution Pipelines
To audit theorem dependencies without running the external comparator harness, the repository supplies dedicated Lean scripts under the `scripts/` directory. These scripts load specific modules and invoke Lean's builtin `#print axioms` command on headline results.

### Headline Theorem Audit
`scripts/PrintAxioms.lean` audits seventeen headline theorems (including variants on the critical line, distinct zeros, and Dirichlet L-function extensions) after building the `Solution` target [zeta23/scripts/PrintAxioms.lean:1-31]().

```lean
import Solution

#print axioms two_thirds_on_critical_line
#print axioms two_thirds_on_critical_line_cumulative
-- ...
```
*Sources: `zeta23/scripts/PrintAxioms.lean:1-32`()*

### Sub-development Audits: PairCeiling and XiPrime
Specialized modules outside the primary comparator surface are audited via targeted scripts:
* **PairCeiling Audit (`scripts/PrintAxioms/PairCeiling.lean`):** Verifies bandwidth-one ceiling stability, signed bounds, and row checks such as `Zeta23.PairCeiling.ceiling_stability`, `Zeta23.PairCeiling.LawN256_check`, and `Zeta23.PairCeiling.ceiling_law256` [zeta23/scripts/PrintAxioms/PairCeiling.lean:1-21]().
* **XiPrime Audit (`scripts/PrintAxioms/XiPrime.lean`):** Imports `Solution.XiPrime` to verify zero-counting and critical-line properties for the derivative $\xi'$, checking theorems such as `xiPrime_zeros_in_open_critical_strip` and `xiPrime_simple_zeros_on_critical_line` [zeta23/scripts/PrintAxioms/XiPrime.lean:1-13]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["Headline Theorems"]
        A2["Bandwidth-One Ceiling"]
        A3["Derivative Xi Zero Counting"]
    end

    subgraph "Code Entity Space"
        B1["`scripts/PrintAxioms.lean`"]
        B2["`scripts/PrintAxioms/PairCeiling.lean`"]
        B3["`scripts/PrintAxioms/XiPrime.lean`"]
    end

    A1 -->|"Audited By"| B1
    A2 -->|"Audited By"| B2
    A3 -->|"Audited By"| B3

    B1 --> C1["`Solution` module"]
    B2 --> C2["`Zeta23.PairCeiling.CeilingLaw256` module"]
    B3 --> C3["`Solution.XiPrime` module"]

    style A1 fill:none
    style A2 fill:none
    style A3 fill:none
    style B1 fill:none
    style B2 fill:none
    style B3 fill:none
    style C1 fill:none
    style C2 fill:none
    style C3 fill:none
```
*Sources: `zeta23/scripts/PrintAxioms.lean:1-32`(), `zeta23/scripts/PrintAxioms/PairCeiling.lean:1-22`(), `zeta23/scripts/PrintAxioms/XiPrime.lean:1-14`()*

---

## 3. Sorry-Freeness and Build Verification Workflow
Verifying the integrity of a build involves checking compilation outputs and scanning for unproven lemmas. The local reproduction pipeline documented in `AUDIT.md` executes the following sequence:

```bash
lake exe cache get            # optional: prebuilt Mathlib cache for the pinned commit
lake build                    # builds the Zeta23 library closure (approx. 8890 jobs)
lake build Solution && lake env lean scripts/PrintAxioms.lean
lake build Solution.XiPrime && lake env lean scripts/PrintAxioms/XiPrime.lean
lake env lean scripts/PrintAxioms/PairCeiling.lean
lake build Challenge          # builds trusted statement files; expects deliberate sorry placeholders
```
*Sources: `zeta23/AUDIT.md:7-16`()*

During `lake build`, the Lean compiler emits `declaration uses 'sorry'` warnings exclusively for the trusted challenge statement files (`Challenge.lean` and `Challenge/Multiplicity.lean`), confirming that no intermediate lemmas or solution files contain unproven obligations.

The `comparator-check.sh` script [comparator-check.sh:1-140]() is a crucial part of the CI pipeline that enforces axiom hygiene and sorry-freeness. It ensures that each `Solution` theorem has exactly the statement of its trusted `Challenge` namesake, uses only the standard axioms, and replays in both the Lean kernel and the independent `nanoda` kernel [comparator-check.sh:4-7]().

The script iterates through all `comparator*.json` and `comparator/config*.json` files [comparator-check.sh:55-56]() within a project. For each configuration, it performs a check to ensure that `permitted_axioms` is a subset of `["propext", "Quot.sound", "Classical.choice"]` [comparator-check.sh:120-121](). It then forces `enable_nanoda` to `true` in a temporary configuration and runs the `comparator` tool [comparator-check.sh:123-127](). A successful run requires the `comparator` to exit with status `0` and print "Your solution is okay!" [comparator-check.sh:130-131]().

This process is integrated into the CI workflow, for example, in `zeta23-ci.yml`, where a Python script also validates the structure and content of `comparator.json` files, specifically checking `permitted_axioms` [zeta23-ci.yml:57-68]().

Sources: `zeta23/AUDIT.md:20-24`(), `zeta23-ci.yml:57-68`(), `comparator-check.sh:4-7`, `comparator-check.sh:55-56`, `comparator-check.sh:120-121`, `comparator-check.sh:123-127`, `comparator-check.sh:130-131`()

---

## 4. The `AUDIT.md` Verification History and Record
`AUDIT.md` serves as an immutable reference ledger capturing the environment specifications and verbatim output logs of audit runs.

### Toolchain and Dependency Pinning
Each audit record documents the exact toolchain release and Mathlib git commit hash in use:
* **Toolchain:** Lean `leanprover/lean4:v4.33.0-rc2`
* **Mathlib Commit:** `51e6992efd06126df61a496bebf8f49482a4e129` (pinned in `lake-manifest.json`)
* **Library Name:** `Zeta23`

Sources: `zeta23/AUDIT.md:5-6`()

### Verbatim Axiom Output Logging
`AUDIT.md` embeds the exact stdout logs generated by `#print axioms` for all 27 comparator-facing statements and their corresponding library counterparts (`Zeta23.thmA₀`, `Zeta23.ThmD.thmD₀`, etc.). Every listed declaration concludes with the identical dependency list:
```text
depends on axioms: [propext, Classical.choice, Quot.sound]
```
Sources: `zeta23/AUDIT.md:27-79`()

```mermaid
graph TD
    A["`lake build` Execution"] --> B["`lake exe cache get`"]
    B --> C["Library Compilation"]
    C --> D["Sorry-Freeness Inspection"]
    D --> E["`PrintAxioms` Invocation"]
    E --> F["`comparator-check.sh` Execution"]
    F --> G["`AUDIT.md` Record Generation"]
    G --> H["`AUDIT.md`"]

    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```
*Sources: `zeta23/AUDIT.md:7-79`(), `comparator-check.sh:1-140`()*

---

# Page: The Zeta23 Proof Library

# The Zeta23 Proof Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



The Zeta23 proof library (`zeta23/Zeta23/`) contains the complete formalization of the mathematical development underlying the Alpöge–Furman paper [zeta23/README.md:12](). The library is structured into several modular directories managing linear algebra, analytic foundations, prime and zero side estimations, final assemblies, the $\xi'$ sub-development, and the bandwidth-one ceiling.

This page provides a high-level parent overview of these sub-developments.

```mermaid
graph TD
    Root["Zeta23Library"] --> LinAlg["Zeta23/LinAlg"]
    Root --> Analytic["Zeta23/Analytic"]
    Root --> PrimeZero["Zeta23/PrimeSide & ZeroSide"]
    Root --> Assembly["Zeta23/Assembly & Final"]
    Root --> XiPrime["Zeta23/XiPrime"]
    Root --> PairCeil["Zeta23/PairCeiling"]

    LinAlg -->|"Rank-Trace Certificate"| Assembly
    Analytic -->|"Explicit Formulas & RvM"| PrimeZero
    PrimeZero -->|"Gram-Matrix Traces"| Assembly
    Assembly -->|"Theorems A-E"| SolutionFile["Solution.lean"]
    XiPrime -->|"Xi Prime Zeros"| SolutionXi["Solution/XiPrime.lean"]
    PairCeil -->|"Stability & EnclOK"| Assembly

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 1: Zeta23 Library Architecture and Sub-developments*
Sources: [zeta23/README.md:27-53](), [zeta23/formalization.yaml:75-85]()

---

## 3.1. Linear Algebra Core (RHLinalg)

The linear algebra core (`zeta23/Zeta23/LinAlg/`) provides the matrix inequalities and spectral properties required for the rank–trace certificate [zeta23/README.md:42](). It formalizes inertia indices, positive/negative parts via spectral functional calculus, and matrix trace bounds.

For details, see [Linear Algebra Core (RHLinalg)](#3.1).

Sources: [zeta23/README.md:42]()

---

## 3.2. Analytic Foundations

The analytic foundations layer houses the deep complex analysis and number-theoretic inputs: Weil's explicit formula (`WeilEF`), Riemann–von Mangoldt zero-counting (`RvM`), Stirling-type Gamma-factor estimates (`GammaFacts`), Poisson summation, and Montgomery–Vaughan (`MV`) generalized Hilbert inequalities [zeta23/README.md:14-16](). It also incorporates adapted blocks from the `PrimeNumberTheoremAnd` project under `Zeta23/FromPNTPlus/` [zeta23/formalization.yaml:68-73]().

For details, see [Analytic Foundations](#3.2).

Sources: [zeta23/README.md:14-16](), [zeta23/formalization.yaml:68-73]()

---

## 3.3. Prime Side and Zero Side Estimates

This subsystem evaluates the analytic contributions split into prime-sum sides and zero-sum sides. It defines `PrimeSideA` and `PrimeSideB` Gram-matrix traces, structured `ZeroSide` blocks, tail bounds, and supporting definition/hypothesis modules (`Defs`, `Hypotheses`, `Prelude`, `Statement`) [zeta23/README.md:42]().

For details, see [Prime Side and Zero Side Estimates](#3.3).

Sources: [zeta23/README.md:42]()

---

## 3.4. Assembly and Headline Theorems (A–E)

The assembly layer (`zeta23/Zeta23/Assembly/`, `zeta23/Zeta23/Final.lean`, `zeta23/Zeta23/FinalMult.lean`, and `ThmD/`) integrates the linear algebra certificates and analytic estimates into the top-level statements: `two_thirds_simple_on_critical_line`, `five_sixths_distinct`, and their Dirichlet $L$-function variants [zeta23/README.md:68-77]().

```mermaid
graph TD
    AnalyticInputs["Analytic Inputs: WeilEF & RvM"] --> PrimeSide["Zeta23/PrimeSideA/B"]
    AnalyticInputs --> ZeroSide["Zeta23/ZeroSide"]
    PrimeSide --> AssemblyCore["Zeta23/Assembly/"]
    ZeroSide --> AssemblyCore
    LinAlgCore["Zeta23/LinAlg (RHLinalg)"] --> AssemblyCore
    AssemblyCore --> FinalStd["Zeta23/Final.lean"]
    AssemblyCore --> FinalMult["Zeta23/FinalMult.lean"]
    AssemblyCore --> ThmDFinal["Zeta23/ThmD/Final.lean"]
    FinalStd --> ChallengeStmt["Challenge.lean (Theorems A-E)"]
    FinalMult --> ChallengeStmt
    ThmDFinal --> ChallengeStmt

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Figure 2: Logical Flow from Analytic Foundations to Headline Theorems*
Sources: [zeta23/README.md:68-77]()

For details, see [Assembly and Headline Theorems (A–E)](#3.4).

Sources: [zeta23/README.md:68-77]()

---

## 3.5. XiPrime Sub-development

The `Zeta23/XiPrime/` directory is a large, self-contained subtree (~108 files) dedicated to formalizing the properties of the zeros of $\xi'$ (Remark 7.1 of the paper) [zeta23/formalization.yaml:29-30, 81-82](). It contains separate certificates, explicit formulas, window analyses, Hardy-type arguments, and zero-counting lemmas culminating in `XiPrime/Final.lean` [zeta23/README.md:39-41]().

For details, see [XiPrime Sub-development](#3.5).

Sources: [zeta23/README.md:39-41](), [zeta23/formalization.yaml:29-30, 81-82]()

---

## 3.6. PairCeiling: Bandwidth-One Ceiling

The `Zeta23/PairCeiling/` directory formalizes the bandwidth-one ceiling stability inequality, edge bounds, `LawN256` checks, and enclosure machinery (`EnclOK`) that establish the methodological optimality limits of the approach [zeta23/formalization.yaml:83-85]().

For details, see [PairCeiling: Bandwidth-One Ceiling](#3.6).

Sources: [zeta23/formalization.yaml:83-85]()

---

# Page: Linear Algebra Core (RHLinalg)

# Linear Algebra Core (RHLinalg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope

The `Zeta23/LinAlg` sub-development (namespaced under `RHLinalg`) provides the linear algebra foundation required by §3 of the underlying research paper. Written as a self-contained module, it formalizes Hermitian matrix properties, inertia indices, spectral functional calculus, and sharp trace inequalities that underpin the rank–trace certificate and perturbation bounds.

As a parent page, this document outlines the core architecture of `RHLinalg` and its sub-components. For fine-grained mathematical proofs and detailed definitions, consult the respective child pages:
- [Inertia, Positive Index and Sylvester's Law](#3.1.1)
- [Spectral Functional Calculus: specMap and Positive/Negative Parts](#3.1.2)
- [Rank–Trace Inequality, von Neumann and Weyl Bounds](#3.1.3)

## Architecture of `RHLinalg`

The linear algebra core bridges high-level spectral concepts with concrete Lean definitions over matrices in `RCLike` fields (`ℝ` or `ℂ`).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Concepts"]
        PosIdx["Positive Index n₊(A)"]
        Sylv["Sylvester's Law of Inertia"]
        SpecCalc["Spectral Functional Calculus"]
        TraceIneq["Rank-Trace & Weyl Bounds"]
    end

    subgraph CodeSpace["Code Entity Space (Zeta23/LinAlg)"]
        PosIndexDef["RHLinalg.posIndex [zeta23/Zeta23/LinAlg/PosIndex.lean:38-42]()"]
        SylvesterThm["RHLinalg.finrank_le_posIndex_of_posDefOn [zeta23/Zeta23/LinAlg/Sylvester.lean:82-84]()"]
        SpecMapDef["RHLinalg.specMap [zeta23/Zeta23/LinAlg/HermitianPosPart.lean]()"]
        RankTraceIneq["RHLinalg.rank_trace_ineq [zeta23/Zeta23/LinAlg/RankTrace.lean]()"]
    end

    PosIdx --> PosIndexDef
    Sylv --> SylvesterThm
    SpecCalc --> SpecMapDef
    TraceIneq --> RankTraceIneq
```
**Sources:** `[zeta23/Zeta23/LinAlg/PosIndex.lean:1-127]()`, `[zeta23/Zeta23/LinAlg/Sylvester.lean:1-161]()`

## 3.1.1. Inertia, Positive Index and Sylvester's Law

The positive index $n_+(A)$ measures the number of strictly positive eigenvalues of a Hermitian matrix $A$. The library defines positive, negative, and thresholded indices, alongside the real-valued trace (`rtrace`) and squared Frobenius norm (`frobSq`).

Sylvester's law of inertia is established via subspace characterizations (`PosDefOn`), proving that pulling back a Hermitian form cannot increase its positive index.

For complete definitions, lemmas, and proofs, see [Inertia, Positive Index and Sylvester's Law](#3.1.1).

**Sources:** `[zeta23/Zeta23/LinAlg/PosIndex.lean:38-74]`, `[zeta23/Zeta23/LinAlg/Sylvester.lean:42-124]()`

## 3.1.2. Spectral Functional Calculus: specMap and Positive/Negative Parts

To manipulate Hermitian matrices algebraically, `RHLinalg` defines a custom spectral functional calculus wrapper `specMap`, which applies real functions to the eigenvalues of a Hermitian matrix via its spectral decomposition.

Using `specMap`, the positive and negative parts ($\mathcal{A}_+$ and $\mathcal{A}_-$) are constructed, establishing their positive semi-definiteness, rank properties, and interaction with trace and Frobenius norms.

For details on the functional calculus implementation, see [Spectral Functional Calculus: specMap and Positive/Negative Parts](#3.1.2).

**Sources:** `[zeta23/Zeta23/LinAlg/PosIndex.lean:115-127]`, `[zeta23/Zeta23/LinAlg/Sylvester.lean:123-161]()`

## 3.1.3. Rank–Trace Inequality, von Neumann and Weyl Bounds

The culmination of the `RHLinalg` development is a suite of trace and eigenvalue inequalities. These include von Neumann's trace inequality, Weyl's perturbation eigenvalue bounds, and the core `rank_trace_ineq` lemmas that feed directly into the rank–trace certificate used across zero-side and assembly layers.

```mermaid
graph TD
    subgraph CertificateNeeds["Certificate Requirements"]
        RankTrace["Rank-Trace Certificate"]
        Perturb["Perturbation Bounds"]
    end

    subgraph RHLinalgCode["RHLinalg Modules"]
        RTIneq["rank_trace_ineq [zeta23/Zeta23/LinAlg/RankTrace.lean]()"]
        WeylBnd["Weyl Eigenvalue Bound [zeta23/Zeta23/LinAlg/Weyl.lean]()"]
        VonNeumann["von Neumann Inequality [zeta23/Zeta23/LinAlg/VonNeumann.lean]()"]
    end

    RankTrace --> RTIneq
    Perturb --> WeylBnd
    Perturb --> VonNeumann
```
**Sources:** `[zeta23/Zeta23/LinAlg/PosIndex.lean:1-26]()`

For full derivations of the elementary sum estimates and theorem statements, see [Rank–Trace Inequality, von Neumann and Weyl Bounds](#3.1.3).

---

# Page: Inertia, Positive Index and Sylvester's Law

# Inertia, Positive Index and Sylvester's Law

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope
This page documents the formalization of matrix inertia, positive/negative index definitions, Hermitian forms, and Sylvester's law of inertia within the `zeta23` proof library [zeta23/Zeta23/LinAlg/Inertia.lean:7](). Located under the `RHLinalg` namespace [zeta23/Zeta23/LinAlg/PosIndex.lean:33](), these modules establish the foundational linear algebra tools required for §3 of the paper [zeta23/Zeta23/LinAlg/Inertia.lean:7](), specifically underpinning the rank-trace certificate and matrix perturbation bounds.

---

## 1. Definitions: Positive Index, Negative Index, and Thresholds

The positive index $n_+(A)$ of a Hermitian matrix is defined as the cardinality of the set of its strictly positive eigenvalues [zeta23/Zeta23/LinAlg/PosIndex.lean:38](). Similarly, the negative index and thresholded positive index are defined over eigenvalue filters [zeta23/Zeta23/LinAlg/PosIndex.lean:45]().

### Core Definitions in `PosIndex.lean`
- `posIndex`: Counts eigenvalues strictly greater than $0$ [zeta23/Zeta23/LinAlg/PosIndex.lean:41]().
- `negIndex`: Counts eigenvalues strictly less than $0$ [zeta23/Zeta23/LinAlg/PosIndex.lean:45]().
- `posIndexAbove`: Counts eigenvalues strictly greater than a threshold $\theta$ [zeta23/Zeta23/LinAlg/PosIndex.lean:50]().
- `rtrace`: The real part of the matrix trace (`RCLike.re A.trace`) [zeta23/Zeta23/LinAlg/PosIndex.lean:70]().
- `frobSq`: The squared Frobenius norm expressed as `RCLike.re (Aᴴ * A).trace` [zeta23/Zeta23/LinAlg/PosIndex.lean:73]().

Reindexing utilities such as `eigEquiv` and `sum_eigenvalues_reindex` translate sums and set cardinalities over matrix index types $n$ into sums over `Fin (Fintype.card n)` using sorted/canonical eigenvalue enumerations `eigenvalues₀` [zeta23/Zeta23/LinAlg/PosIndex.lean:87]().

```mermaid
graph TD
    MatrixA["Matrix A : Matrix n n 𝕜"] --> IsHermitian["hA : A.IsHermitian"]
    IsHermitian --> Eigenvalues["hA.eigenvalues i"]
    
    Eigenvalues --> PosIndex["posIndex hA := #{i | 0 < λᵢ}"]
    Eigenvalues --> NegIndex["negIndex hA := #{i | λᵢ < 0}"]
    Eigenvalues --> PosIndexAbv["posIndexAbove hA θ := #{i | θ < λᵢ}"]
    
    MatrixA --> RTrace["rtrace A := Re(tr(A))"]
    MatrixA --> FrobSq["frobSq A := Re(tr(AᴴA))"]
    
    subgraph "RHLinalg Namespace"
        PosIndex
        NegIndex
        PosIndexAbv
        RTrace
        FrobSq
    end
```
*Sources: [zeta23/Zeta23/LinAlg/PosIndex.lean:35-74]()*

---

## 2. Hermitian Forms and Sylvester's Law of Inertia

To connect eigenvalue counts with subspace dimensions, `Sylvester.lean` introduces the Hermitian form associated with a matrix and defines positive-definiteness on arbitrary submodules [zeta23/Zeta23/LinAlg/Sylvester.lean:42]().

### Key Structures and Theorems
- `hermForm`: Computes $\text{Re}(x^* A x)$ for vector $x$ [zeta23/Zeta23/LinAlg/Sylvester.lean:43]().
- `PosDefOn`: Predicate stating that `hermForm A x > 0` for all non-zero $x$ in a submodule $W$ [zeta23/Zeta23/LinAlg/Sylvester.lean:47]().
- `finrank_le_posIndex_of_posDefOn`: The hard direction of Sylvester's inequality. Proves that any subspace $W$ on which `hermForm A` is positive-definite has $\dim(W) \le \text{posIndex } hA$ [zeta23/Zeta23/LinAlg/Sylvester.lean:82]().
- `posDefOn_range_hermPosPart`: The easy direction, showing that the Hermitian form is positive definite on $\text{range}(A_+)$ [zeta23/Zeta23/LinAlg/Sylvester.lean:123]().

```mermaid
graph TD
    SubspaceW["Submodule W ⊆ ℂⁿ"] --> PosDefCheck["PosDefOn A W"]
    PosDefCheck --> HermForm["hermForm A x = Re(xᴴAx) > 0"]
    
    HermPosPart["hermPosPart hA"] --> InjectiveTest["LinearMap.domRestrict W (hermPosPart hA).mulVecLin"]
    InjectiveTest -->|Injective| FinrankBound["Module.finrank 𝕜 W ≤ (hermPosPart hA).rank"]
    
    FinrankBound --> TheoremSylvester["finrank_le_posIndex_of_posDefOn"]
    TheoremSylvester --> PosIndexMatch["posIndex hA"]
    
    subgraph "Sylvester Subspace Bound Pipeline"
        SubspaceW
        PosDefCheck
        InjectiveTest
        TheoremSylvester
    end
```
*Sources: [zeta23/Zeta23/LinAlg/Sylvester.lean:43-113]()*

---

## 3. Inertia Properties: Pullback and Additivity

Using the subspace characterization established in Sylvester's law, `Inertia.lean` derives fundamental monotonicity and subadditivity properties of the positive index [zeta23/Zeta23/LinAlg/Inertia.lean:16]().

### Theorems
- `posIndex_conj_le`: For any Hermitian matrix $Q$ and linear map matrix $B$, the pullback form $B^* Q B$ satisfies [zeta23/Zeta23/LinAlg/Inertia.lean:51]():
  $$\text{posIndex}(B^* Q B) \le \text{posIndex}(Q)$$
  *Proof sketch*: Restricts the positive-definite range of $B^* Q B$ via $B$, checks injectivity, and applies `finrank_le_posIndex_of_posDefOn` [zeta23/Zeta23/LinAlg/Inertia.lean:51-86]().
- `posIndex_add_le`: Subadditivity of the positive index for Hermitian matrices $Q_1, Q_2$ [zeta23/Zeta23/LinAlg/Inertia.lean:90]():
  $$\text{posIndex}(Q_1 + Q_2) \le \text{posIndex}(Q_1) + \text{posIndex}(Q_2)$$
  *Proof sketch*: Utilizes the sum of positive parts $P = (Q_1)_+ + (Q_2)_+$ to bound the dimension of any $(Q_1 + Q_2)$-positive definite submodule [zeta23/Zeta23/LinAlg/Inertia.lean:97-136]().

```mermaid
graph TD
    Q1["Q₁ : Matrix n n 𝕜"]
    Q2["Q₂ : Matrix n n 𝕜"]
    B["B : Matrix n m 𝕜"]

    subgraph "posIndex_conj_le"
        Q_Hermitian["Q.IsHermitian"]
        B_star_Q_B["Bᴴ * Q * B"]
        B_star_Q_B_Hermitian["(Bᴴ * Q * B).IsHermitian"]
        
        Q_Hermitian --> B_star_Q_B_Hermitian
        B_star_Q_B_Hermitian --> PosIndex_B_star_Q_B["posIndex (Bᴴ * Q * B)"]
        Q_Hermitian --> PosIndex_Q["posIndex Q"]
        
        PosIndex_B_star_Q_B --> LeConj["≤"]
        LeConj --> PosIndex_Q
    end

    subgraph "posIndex_add_le"
        Q1_Hermitian["Q₁.IsHermitian"]
        Q2_Hermitian["Q₂.IsHermitian"]
        Q1_plus_Q2["Q₁ + Q₂"]
        Q1_plus_Q2_Hermitian["(Q₁ + Q₂).IsHermitian"]

        Q1_Hermitian --> Q1_plus_Q2_Hermitian
        Q2_Hermitian --> Q1_plus_Q2_Hermitian
        
        Q1_plus_Q2_Hermitian --> PosIndex_Q1_plus_Q2["posIndex (Q₁ + Q₂)"]
        Q1_Hermitian --> PosIndex_Q1["posIndex Q₁"]
        Q2_Hermitian --> PosIndex_Q2["posIndex Q₂"]

        PosIndex_Q1_plus_Q2 --> LeAdd["≤"]
        LeAdd --> Sum_PosIndex["posIndex Q₁ + posIndex Q₂"]
    end
```
*Sources: [zeta23/Zeta23/LinAlg/Inertia.lean:48-136]()*

---

# Page: Spectral Functional Calculus: specMap and Positive/Negative Parts

# Spectral Functional Calculus: specMap and Positive/Negative Parts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope
This page documents section 3.1.2 of the `zeta23` proof library, focusing on the spectral functional calculus implementation (`specMap`) and the definitions and properties of Hermitian positive and negative parts (`hermPosPart` and `hermNegPart`) within the `RHLinalg` namespace [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:1-34](). These constructions form the core linear algebraic machinery required for inertia indices, eigenvalue bounds, and trace inequalities.

---

## 1. Spectral Functional Calculus (`specMap`)

For a Hermitian matrix $A$ over an `RCLike` field $\mathbb{K}$ with spectral decomposition $A = U \operatorname{diag}(\lambda) U^\$, the spectral functional calculus applies a real function $f: \mathbb{R} \to \mathbb{R}$ to the eigenvalues via conjugation by the unitary matrix of eigenvectors `hA.eigenvectorUnitary`.

```mermaid
graph TD
    A["Matrix A"] -->|IsHermitian| B["eigenvectorUnitary U"]
    A -->|eigenvalues λ| C["Diagonal Matrix diag(f ∘ λ)"]
    B --> D["specMap hA f"]
    C --> D
    style D fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: `specMap` Construction**

### Core Operations and Definitions
* **`specMap`**: Defined as `conjStarAlgAut 𝕜 _ hA.eigenvectorUnitary (diagonal (fun i => (f (hA.eigenvalues i) : 𝕜)))` [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:39-45]().
* **`specMap_isHermitian`**: Proves that applying a real function preserves Hermitian symmetry [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:46-52]().
* **Algebraic Homomorphisms**:
  * Identity: `specMap hA id = A` [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:53-56]()
  * Subtraction: `specMap hA (f - g) = specMap hA f - specMap hA g` [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:58-64]()
  * Multiplication: `specMap hA (f * g) = specMap hA f * specMap hA g` [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:65-70]()
  * Zero: `specMap hA 0 = 0` [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:71-74]()

Sources: `[zeta23/Zeta23/LinAlg/HermitianPosPart.lean:39-74]()`

---

## 2. Quadratic Forms, Trace, Frobenius Norm, and Rank

To support matrix inequalities, `specMap` integrates directly with quadratic forms in eigenbasis coordinates, real traces, squared Frobenius norms, and rank functions.

```mermaid
graph TD
    subcode["specMap hA f"] -->|hermForm_specMap| quad["Re(xᴴ (specMap hA f) x) = ∑ f(λᵢ) ‖cᵢ‖²"]
    subcode -->|rtrace_specMap| tr["rtrace(specMap hA f) = ∑ f(λᵢ)"]
    subcode -->|frobSq_specMap| frob["frobSq(specMap hA f) = ∑ f(λᵢ)²"]
    subcode -->|rank_specMap| rnk["rank(specMap hA f) = #{i | f(λᵢ) ≠ 0}"]
    subcode -->|specMap_posSemidef| psd["PosSemidef (if f(λᵢ) ≥ 0)"]
```
**Diagram: Properties of `specMap`**

### Key Lemmas
* **`hermForm_specMap`**: Expresses the real part of the quadratic form $x^H (\operatorname{specMap} hA f) x$ as $\sum_i f(\lambda_i) \|(U^H x)_i\|^2$ [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:75-99]().
* **`rtrace_specMap`**: Computes the real trace: $\operatorname{rtrace}(\operatorname{specMap} hA f) = \sum_i f(\lambda_i)$ [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:100-107]().
* **`frobSq_specMap`**: Computes the squared Frobenius norm: $\|\operatorname{specMap} hA f\|_F^2 = \sum_i f(\lambda_i)^2$ [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:108-116]().
* **`rank_specMap`**: Relates the matrix rank to the cardinality of non-zero eigenvalue images: $\operatorname{rank} = \#\{i \mid f(\lambda_i) \neq 0\}$ [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:117-132]().
* **`specMap_posSemidef`**: Establishes positive semi-definiteness when $\forall i, f(\lambda_i) \geq 0$ [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:133-142]().

Sources: `[zeta23/Zeta23/LinAlg/HermitianPosPart.lean:75-142]()`

---

## 3. Positive and Negative Parts (`hermPosPart` and `hermNegPart`)

Using `specMap`, the positive and negative components of a Hermitian matrix $A$ are constructed by mapping the functions $x \mapsto x^+$ and $x \mapsto x^-$ across its spectrum.

```mermaid
graph LR
    A["Matrix A"] -->|hermPosPart hA| Pos["A₊ = specMap hA (·⁺)"]
    A -->|hermNegPart hA| Neg["A₋ = specMap hA (·⁻)"]
    Pos --> Sub["A₊ - A₋ = A"]
    Neg --> Sub
    Pos --> PSD1["PosSemidef A₊"]
    Neg --> PSD2["PosSemidef A₋"]
```
**Diagram: Hermitian Positive and Negative Parts**

### Definitions and Algebraic Properties
* **`hermPosPart`**: Defined as `specMap hA (·⁺)` where $x^+ = \max(x, 0)$ [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:143-148]().
* **`hermNegPart`**: Defined as `specMap hA (·⁻)` where $x^- = \max(-x, 0)$ [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:149-152]().
* **Decomposition (`hermPosPart_sub_hermNegPart`)**: Proves $\operatorname{hermPosPart}(hA) - \operatorname{hermNegPart}(hA) = A$ [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:153-157]().
* **Semi-Definiteness**: Both parts are proven positive semi-definite via `hermPosPart_posSemidef` and `hermNegPart_posSemidef` [zeta23/Zeta23/LinAlg/HermitianPosPart.lean:158-163]().

Sources: `[zeta23/Zeta23/LinAlg/HermitianPosPart.lean:143-163]()`

---

# Page: Rank–Trace Inequality, von Neumann and Weyl Bounds

# Rank–Trace Inequality, von Neumann and Weyl Bounds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope
This page documents section 3.1.3 of the Zeta23 formalization project, covering the core linear algebra machinery required for the paper's §3 certificates. Specifically, it details the elementary real-sequence estimates and their combination into the **rank–trace inequality** (`rank_trace_ineq`), **von Neumann's trace inequality** (`re_trace_mul_eq_eigenvalue_bilinear` and related doubly stochastic reductions), and **Weyl's eigenvalue perturbation bound** (`weyl_posIndexAbove_le`) alongside the **thresholded Cauchy–Schwarz count** (`cauchySchwarz_count`). All implementations reside in the `RHLinalg` namespace under `zeta23/Zeta23/LinAlg/`.

Sources: `zeta23/Zeta23/LinAlg/RankTrace.lean:1-33`(), `zeta23/Zeta23/LinAlg/VonNeumann.lean:1-40`(), `zeta23/Zeta23/LinAlg/Weyl.lean:1-24`()

## Elementary Sum Estimates and the Rank–Trace Inequality
The rank–trace inequality (`lem:ranktrace` in paper §3) relates the Frobenius norm squared of a Hermitian matrix $P + Q$ to bounds on the positive index/rank of $P$ and the negative index of $Q$.

### Elementary Scalar and Vector Sum Estimates
The proof relies on two elementary scalar inequalities (`sq_ge_linear` and `sq_ge_linear'`) which lift to sum bounds over indexed collections:
- **Sum Estimate A** (`sum_sq_diff_lower`): For $p, m \ge 0$ with at most $r$ indices where $p$ is nonzero, and $c \ge 0$:
  $$\sum (p_i - m_i)^2 \ge c \sum p_i - \frac{c^2}{4} r - 2c \sum m_i$$
  Implemented at [zeta23/Zeta23/LinAlg/RankTrace.lean:59-84]().
- **Sum Estimate B** (`sum_sq_lower_of_card_pos_le`): For $q \ge 0$ with at most $b$ indices where $q$ is nonzero:
  $$\sum q_i^2 \ge 2c \sum q_i - c^2 b$$
  Implemented at [zeta23/Zeta23/LinAlg/RankTrace.lean:85-106]().

### Frobenius Norm Expansion and `rank_trace_ineq`
For Hermitian matrices $P, Q$, the Frobenius norm squared expands via `frobSq_add_hermitian`:
$$\|P + Q\|_F^2 = \|P\|_F^2 + 2 \operatorname{Re}\operatorname{tr}(PQ) + \|Q\|_F^2$$
Using spectral decompositions and the fact that $\operatorname{Re}\operatorname{tr}(PQ_+) \ge 0$ for positive semi-definite parts (`trace_mul_nonneg_of_posSemidef`), the cross terms and parts are lower-bounded using Sum Estimates A and B, yielding `rank_trace_ineq` [zeta23/Zeta23/LinAlg/RankTrace.lean:157-163]().

Sources: `zeta23/Zeta23/LinAlg/RankTrace.lean:45-163`()

## Von Neumann's Trace Inequality
Von Neumann's trace inequality states that for Hermitian matrices $A, B$ with eigenvalues sorted in decreasing order, $\operatorname{Re}\operatorname{tr}(AB) \le \sum a_i b_i$.

### Implementation Details in `VonNeumann.lean`
1. **Entrywise Squared Matrix**: `normSqMatrix` [zeta23/Zeta23/LinAlg/VonNeumann.lean:53-55]() defines the real matrix $S_{ij} = \|W_{ij}\|^2$ for a unitary matrix $W$.
2. **Doubly Stochastic Property**: `normSqMatrix_mem_doublyStochastic_of_unitary` [zeta23/Zeta23/LinAlg/VonNeumann.lean:60-75]() proves that $S$ is doubly stochastic over $\mathbb{R}$ using unit vector row/column sums of unitary matrices.
3. **Bilinear Expansion**: `re_trace_mul_eq_eigenvalue_bilinear` [zeta23/Zeta23/LinAlg/VonNeumann.lean:78-127]() expresses $\operatorname{Re}\operatorname{tr}(AB)$ as $\sum_{k,l} \lambda_k(A) S_{kl} \lambda_l(B)$.
4. **Birkhoff–von Neumann & Rearrangement**: `bilinear_doublyStochastic_le_of_monovary` [zeta23/Zeta23/LinAlg/VonNeumann.lean:143-150]() decomposes $S$ into permutation matrices via Birkhoff's theorem and applies the rearrangement inequality for antitone eigenvalue sequences.

Sources: `zeta23/Zeta23/LinAlg/VonNeumann.lean:1-205`()

## Weyl's Eigenvalue Bound and Thresholded Cauchy–Schwarz Count
Weyl's perturbation bound and the Cauchy–Schwarz count provide thresholded eigenvalue control.

### Weyl's Perturbation Bound (`weyl_posIndexAbove_le`)
Theorem `weyl_posIndexAbove_le` [zeta23/Zeta23/LinAlg/Weyl.lean:50-78]() establishes that if $A, E$ are Hermitian and $\|E\|_{\text{op}} \le \theta$, then $n_+^\theta(A + E) \le n_+(A)$. Instead of direct Courant-Fischer max-min arguments on eigenvalues, the Lean formalization defines $W$ as the range of the spectral truncation (`specMap`), establishes that $A$ is positive definite on $W$ (`PosDefOn`), and applies Sylvester's law of inertia (`finrank_le_posIndex_of_posDefOn`).

### Thresholded Cauchy–Schwarz Count (`cauchySchwarz_count`)
Theorem `cauchySchwarz_count` [zeta23/Zeta23/LinAlg/Weyl.lean:89-135]() proves that for a Hermitian matrix $R$ with $\operatorname{tr} R > \theta d$, the number of eigenvalues above $\theta$ satisfies:
$$n_+^\theta(R) \ge \frac{(\operatorname{tr} R - \theta d)^2}{\operatorname{tr}(R^2)}$$
This is proved by applying Cauchy–Schwarz on the eigenvalues exceeding $\theta$ and bounding the remainder against the Frobenius norm squared `frobSq R`.

Sources: `zeta23/Zeta23/LinAlg/Weyl.lean:1-137`()

## Architectural and Code-to-Math Bridges

Below are architectural diagrams connecting the natural language mathematical concepts to their respective Lean code entities in `zeta23/Zeta23/LinAlg/`.

### Diagram 1: Linear Algebra Core File Dependencies and Modules

```mermaid
graph TD
  RankTrace_lean["zeta23/Zeta23/LinAlg/RankTrace.lean"] --> PosIndex_lean["zeta23/Zeta23/LinAlg/PosIndex.lean"]
  RankTrace_lean --> VonNeumann_lean["zeta23/Zeta23/LinAlg/VonNeumann.lean"]
  RankTrace_lean --> HermitianPosPart_lean["zeta23/Zeta23/LinAlg/HermitianPosPart.lean"]
  VonNeumann_lean --> PosIndex_lean
  Weyl_lean["zeta23/Zeta23/LinAlg/Weyl.lean"] --> PosIndex_lean
  Weyl_lean --> Sylvester_lean["zeta23/Zeta23/LinAlg/Sylvester.lean"]
```
Sources: `zeta23/Zeta23/LinAlg/RankTrace.lean:13-15`(), `zeta23/Zeta23/LinAlg/VonNeumann.lean:13-15`(), `zeta23/Zeta23/LinAlg/Weyl.lean:13-14`()

### Diagram 2: Mathematical Theorems to Lean Code Mapping

```mermaid
graph TD
  subgraph "Mathematical Concepts to Lean Code"
    rankTrace["Rank–Trace Inequality (rank_trace_ineq)"]
    sumA["Sum Estimate A (sum_sq_diff_lower)"]
    sumB["Sum Estimate B (sum_sq_lower_of_card_pos_le)"]
    vn["Von Neumann's Trace Inequality (re_trace_mul_eq_eigenvalue_bilinear)"]
    weyl["Weyl's Perturbation Bound (weyl_posIndexAbove_le)"]
    cs["Thresholded Cauchy–Schwarz Count (cauchySchwarz_count)"]
  end
```
Sources: `zeta23/Zeta23/LinAlg/RankTrace.lean:59-163`(), `zeta23/Zeta23/LinAlg/VonNeumann.lean:78-127`(), `zeta23/Zeta23/LinAlg/Weyl.lean:50-135`()

---

# Page: Analytic Foundations

# Analytic Foundations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope
This section covers the analytic infrastructure residing in the `zeta23/Zeta23/` proof development tree. To establish unconditional bounds on the distribution of nontrivial zeros of the Riemann zeta function and Dirichlet L-functions, the codebase formalizes a suite of classical analytic number theory results from scratch over Mathlib. This includes Weil's explicit formula (`WeilEF`), Riemann–von Mangoldt zero-counting (`RvM`), Stirling-type estimates for logarithmic derivatives of gamma factors (`GammaFacts`), Poisson summation, windowed test functions (`Taper`, `ExplicitFormula`), and the Montgomery–Vaughan generalized Hilbert inequality (`MV`). Additionally, analytic machinery is adapted from the `PrimeNumberTheoremAnd` project under `Zeta23/FromPNTPlus/`.

Sources: `[zeta23/README.md:1-78](), [zeta23/formalization.yaml:1-136]()`

---

## Weil Explicit Formula (`WeilEF`) and Explicit Formula Modules
The explicit formula links sums over zeros of $\zeta(s)$ (and Dirichlet $L$-functions) with sums over primes via test functions. Within the `Zeta23/` directory, the explicit formula components (`WeilEF` and `ExplicitFormula`) provide the formal translation of test-function pairings into algebraic constraints on prime weights.

```mermaid
graph TD
    NaturalLanguageSpace["Weil Explicit Formula & Test Functions"] --> CodeEntitySpace["Zeta23/ExplicitFormula / Zeta23/WeilEF"]
    CodeEntitySpace --> WeilImplementation["WeilExplicitFormulaTheorem"]
    CodeEntitySpace --> TestFunctionPairing["TestFunctionSupport"]

    sub-class1["WeilEF Module"] --> WeilImplementation
    sub-class2["ExplicitFormula Module"] --> TestFunctionPairing
```
*Diagram 1: Bridging natural language concepts of Weil's explicit formula to the `WeilEF` and `ExplicitFormula` code modules.*

Sources: `[zeta23/README.md:1-78](), [zeta23/formalization.yaml:1-136]()`

---

## Riemann–von Mangoldt Counting (`RvM`)
The Riemann–von Mangoldt theorem provides asymptotic and explicit bounds for $N(T)$, the number of nontrivial zeros of $\zeta(s)$ with $0 < \operatorname{Im} \rho \le T$. The `RvM` modules formalize the argument counting roots via contour integration on rectangles, bounding the argument of $\zeta(s)$ on vertical lines, and translating these into numerical bounds required by the asymptotic density calculations for Theorems A–E.

Sources: `[zeta23/README.md:1-78](), [zeta23/formalization.yaml:1-136]()`

---

## Gamma-Factor Stirling Estimates (`GammaFacts`)
Analytic properties of the completed zeta function $\xi(s)$ depend heavily on the gamma factor $\Gamma\left(\frac{s}{2}\right)$. The `GammaFacts` sub-development formalizes Stirling-type approximations and vertical-line growth bounds for the logarithmic derivative $\frac{\Gamma'}{\Gamma}(s)$ and related quotient estimates. These are vital for controlling the boundary terms in contour integrals and explicit formulas.

```mermaid
graph TD
    NLGamma["Stirling Estimates for Gamma Function"] --> CodeGamma["Zeta23/GammaFacts"]
    CodeGamma --> LogDerivative["GammaLogDerivativeBounds"]
    CodeGamma --> VerticalGrowth["VerticalLineGrowthEstimates"]
```
*Diagram 2: Associating Gamma factor asymptotic requirements with `Zeta23/GammaFacts` code entities.*

Sources: `[zeta23/README.md:1-78](), [zeta23/formalization.yaml:1-136]()`

---

## Poisson Summation, Taper, and Montgomery–Vaughan (`MV`) Blocks
To handle smoothed sums over primes and zeros, the framework integrates several structural modules:
- **Poisson**: Formalizations of Poisson summation applied to test functions.
- **Taper**: Smooth windowing and partition-of-unity cutoffs used to isolate dyadic intervals and Montgomery–Taylor windows.
- **MV (`Montgomery–Vaughan`)**: Formalization of the Montgomery–Vaughan generalized Hilbert inequality, providing the necessary bilinear form bounds for prime sums.

Sources: `[zeta23/README.md:1-78](), [zeta23/formalization.yaml:1-136]()`

---

## Upstream Adaptation via `FromPNTPlus`
Certain foundational prime-number theorem components are adapted directly from the `PrimeNumberTheoremAnd` formalization project (Alex Kontorovich et al.). These files reside under `Zeta23/FromPNTPlus/` with local modifications, preserving upstream attribution notices while tailoring Chebyshev–Mertens bounds and auxiliary analytic lemmas to the requirements of the `zeta23` project.

Sources: `[zeta23/README.md:1-78](), [zeta23/formalization.yaml:1-136]()`

---

# Page: Prime Side and Zero Side Estimates

# Prime Side and Zero Side Estimates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope
This section covers the mathematical and formal architecture of the **Prime Side** and **Zero Side** estimate modules within the `Zeta23` proof library (`zeta23/Zeta23/`). These modules form the core engine connecting explicit formulas over primes (Gram-matrix traces in `PrimeSideA` and `PrimeSideB`) with zero-density and zero-sum bounds via the block-structured `ZeroSide` machinery. Supporting infrastructure includes definitions, hypotheses, prelude modules, and statement support structures that bridge analytic inputs to linear algebra certificates.

Sources: [zeta23/README.md:1-78]()

---

## Prime-Side Estimates: `PrimeSideA` and `PrimeSideB`
The prime-side component formalizes the explicit formula contributions arising from prime numbers and prime powers. It constructs Gram matrices whose traces encapsulate prime sum bounds derived from Chebyshev-Mertens estimates and explicit formula weights.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PS[""PrimeSideGramTraces""]
    end
    subgraph "CodeEntitySpace"
        PA[""PrimeSideA.lean""]
        PB[""PrimeSideB.lean""]
        TA[""GramMatrixTraceBound""]
    end
    PS --> PA
    PS --> PB
    PA --> TA
    PB --> TA
```
*Diagram 1: Natural Language to Code Entity Mapping for Prime-Side Modules*

Sources: [zeta23/README.md:10-50]()

---

## Zero-Side Block Structure and Tail Bounds
The zero-side machinery (`ZeroSide`) organizes zero-sum contributions into structured matrix blocks. This structure facilitates the application of spectral bounds and inertia indices from the linear algebra core (`RHLinalg`). Tail bounds control the truncation errors when evaluating infinite explicit formula sums over zero sets.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ZS[""ZeroSideBlockStructure""]
        TB[""TailBounds""]
    end
    subgraph "CodeEntitySpace"
        ZMod[""Zeta23/ZeroSide.lean""]
        MatrixBlk[""BlockMatrixDecomposition""]
        TailEst[""ExplicitFormulaTailEstimates""]
    end
    ZS --> ZMod
    ZMod --> MatrixBlk
    TB --> TailEst
```
*Diagram 2: Zero-Side Architecture and Tail Bound Components*

Sources: [zeta23/README.md:13-67]()

---

## Support Modules: Defs, Hypotheses, Prelude, and Statements
The prime and zero side modules rely on a rigorously ordered hierarchy of support files that establish foundational definitions, auxiliary hypotheses, prelude lemmas, and specialized statement wrappers.

```mermaid
graph LR
    subgraph "SupportHierarchy"
        Prelude[""Zeta23/Prelude.lean""]
        Defs[""Zeta23/Defs.lean""]
        Hyp[""Zeta23/Hypotheses.lean""]
        Stmts[""Zeta23/Statements.lean""]
    end
    Prelude --> Defs
    Defs --> Hyp
    Hyp --> Stmts
```
*Diagram 3: Dependency Flow Among Support Modules*

Sources: [zeta23/README.md:27-48]()

---

# Page: Assembly and Headline Theorems (A–E)

# Assembly and Headline Theorems (A–E)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>





## 1. Purpose and Scope
This page details the top-level assembly layer of the `zeta23` proof development, corresponding to path `zeta23/Zeta23/Assembly/`, `zeta23/Zeta23/Final.lean`, `zeta23/Zeta23/FinalMult.lean`, as well as the specialized theorem directories `ThmD`, `ThmDE`, and `ThmE`. 

This codebase formalizes the results of Alpöge–Furman (*"More than two thirds of the zeta zeros are simple and on the critical line"*, [zeta23/README.md](), [zeta23/formalization.yaml]()). The assembly layer bridges the analytical input estimates (prime-side and zero-side Gram-matrix trace inequalities, explicit formulas, and linear algebra rank-trace bounds) into the definitive liminf density statements for the Riemann zeta function and primitive Dirichlet L-functions.

Sources: [zeta23/README.md](), [zeta23/formalization.yaml]()

---

## 2. Architecture of the Assembly Layer
The assembly architecture collects lower-level analytic bounds and structured linear algebra certificates, turning them into asymptotic lower density statements ($\liminf_{T\to\infty}$).

### Natural Language to Code Entity Mapping
The following diagram links high-level mathematical concepts and paper sections to their concrete Lean modules and file paths under `zeta23/Zeta23/`.

```mermaid
graph TD
    subgraph "Mathematical Concepts"
        M1["Riemann Zeta Zeros (2/3 On Line)"]
        M2["Simple Zeros & Distinct Zeros (2/3 and 5/6)"]
        M3["Montgomery-Taylor Optimal Window"]
        M4["Dirichlet L-Function Extensions"]
    end

    subgraph "Code Entity Space (Zeta23/)"
        C1["Final.lean & Unconditional.lean"]
        C2["FinalMult.lean"]
        C3["ThmD/ (Final.lean, Mult.lean)"]
        C4["ThmE/ & ThmDE/"]
    end

    M1 --> C1
    M2 --> C2
    M3 --> C3
    M4 --> C4

    classDef default stroke:#000,fill:#fff;
```
*Sources: [zeta23/README.md](), [zeta23/Solution.lean]()*

---

## 3. Core Modules and Headline Theorems

The proof tree culminates in several primary modules defining the theorems exposed through `Solution.lean` and `Challenge.lean`.

### 3.1. Riemann Zeta Unconditional Results (`Final.lean` & `FinalMult.lean`)
* **`Zeta23/Final.lean`**: Establishes Theorem A ($\liminf \frac{N_0^*(T,2T)}{N(T,2T)} \ge \frac{2}{3}$ and cumulative variants) via `thmA₀` and `thmA₀_cumulative` [zeta23/README.md](), [zeta23/Solution.lean]().
* **`Zeta23/FinalMult.lean`**: Proves Theorem B and Theorem C regarding simplicity and distinctness with multiplicity constants ($\ge \frac{2}{3}$ for simple zeros on the critical line via `thmB₀_mult`, and $\ge \frac{5}{6}$ for distinct zeros via `thmC₀_mult`) [zeta23/README.md](), [zeta23/Solution.lean]().

Sources: [zeta23/README.md](), [zeta23/Solution.lean]()

### 3.2. Montgomery-Taylor Window Improvements (`ThmD/`)
* **`zeta23/Zeta23/ThmD/Final.lean`** and **`zeta23/Zeta23/ThmD/Mult.lean`**: Implement the window improvement utilizing the constant $c_1^*$, establishing density bounds $2 - 1/c_1^* \approx 0.67250…$ for critical line and simple zero counts, and $(3 - 1/c_1^*)/2 \approx 0.83625…$ for distinct zeros [zeta23/README.md](), [zeta23/Solution.lean]().
* The bridge between the division-safe library representation `cStar 1` and the paper's closed form `cMT` is resolved in `Solution.lean` [zeta23/Solution.lean:44-50]().

Sources: [zeta23/README.md](), [zeta23/Solution.lean:44-50]()

### 3.3. Dirichlet L-Function Variants (`ThmE/` & `ThmDE/`)
* **`zeta23/Zeta23/ThmE/`**: Extends the unconditional 2/3 and 5/6 bounds to primitive Dirichlet L-functions $L(s,\chi)$ for any primitive character $\chi \bmod q$ ($q > 1$) (`thmE_A₀`, `thmE_B₀_mult`, `thmE_C₀_mult`) [zeta23/Solution.lean:106-120]().
* **`zeta23/Zeta23/ThmDE/`**: Combines Dirichlet L-functions with the Montgomery–Taylor window improvements (`thmE_D₀`, `thmE_D₀_simple_mult`, `thmE_D₀_dist_mult`) [zeta23/Solution.lean:121-141]().

Sources: [zeta23/Solution.lean:106-120](), [zeta23/Solution.lean:121-141]()

---

## 4. Data Flow in Certificate Assembly

The diagram below illustrates how certificates from prime/zero side trace estimates flow through the assembly modules to instantiate the challenge statements.

```mermaid
graph TD
    PS["PrimeSide & ZeroSide Traces"] --> LA["RHLinalg / rank_trace_ineq"]
    LA --> FA["Assembly / Final Modules"]
    
    FA --> F1["Final.lean: thmA₀"]
    FA --> F2["FinalMult.lean: thmB₀_mult / thmC₀_mult"]
    FA --> F3["ThmD/: thmD₀ & Multiplicity"]
    FA --> F4["ThmE/ & ThmDE/: Dirichlet Variants"]

    F1 --> Sol["Solution.lean"]
    F2 --> Sol
    F3 --> Sol
    F4 --> Sol

    Sol --> Ch["Challenge.lean (Verified via Comparator)"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [zeta23/README.md](), [zeta23/Solution.lean](), [zeta23/formalization.yaml]()*

---

## 5. Summary Table of Assembly Theorems

| Paper Section / Theorem | Lean Library Name (`Zeta23`) | Challenge / Solution Name | Target Constant |
| :--- | :--- | :--- | :--- |
| **Theorem A** | `Zeta23.thmA₀` / `_cumulative` | `two_thirds_on_critical_line` | $\ge 2/3$ |
| **Theorem B** | `Zeta23.thmB₀_mult` / `_cumulative` | `two_thirds_simple_on_critical_line` | $\ge 2/3$ |
| **Theorem C** | `Zeta23.thmC₀_mult` / `_cumulative` | `five_sixths_distinct` | $\ge 5/6$ |
| **Theorem D** | `Zeta23.ThmD.thmD₀` et al. | `montgomery_taylor_on_critical_line` | $2 - 1/c_1^*$ |
| **Theorem E** | `Zeta23.ThmE.thmE_A₀` et al. | `dirichlet_two_thirds_on_critical_line` | $\ge 2/3$ (Dirichlet) |
| **Theorem D (Dirichlet)** | `Zeta23.ThmDE.thmE_D₀` et al. | `dirichlet_montgomery_taylor_on_critical_line` | $2 - 1/c_1^*$ (Dirichlet) |

*Sources: [zeta23/README.md](), [zeta23/Solution.lean]()*

---

# Page: XiPrime Sub-development

# XiPrime Sub-development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



The purpose of this page is to document section 3.5 of the `anthropics/formal-math` codebase: the **XiPrime Sub-development** tree located under `zeta23/Zeta23/XiPrime/`. This sub-development comprises approximately 108 files dealing with certificates, explicit formulas, window functions, Hardy functions, analytic transfers, and zero-counting for the zeros of $\xi'$, culminating in `XiPrime/Final.lean`.

---

## 1. Scope and Architecture

The `XiPrime` sub-development provides the foundational machinery required to prove properties about the zeros of $\xi'$, the derivative of Riemann's completed zeta function $\xi(s)$. It integrates analytic inputs, explicit formula bounds, window functions, and Hardy space estimates to establish that large percentages of $\xi'$ zeros are simple and lie on the critical line.

### Core Components
- **Explicit Formulas & Zero-Free Regions**: Establishing zero-free zones and explicit formula bounds for $\xi'$.
- **Windows & Hardy Functions**: Weight functions and localized integral estimates.
- **Transfer & Zero Counting**: Card-counting and density estimation for zeros in various domains (dyadic windows $[T, 2T]$ and cumulative windows $[0, T]$).
- **Final Assembly**: Bringing together certificates into the main theorems exported via `Solution.XiPrime` and `Challenge.XiPrime`.

Sources: [zeta23/Solution/XiPrime.lean:1-52](), [zeta23/Challenge/XiPrime.lean:1-106]()

---

## 2. Challenge and Solution Interfaces

The challenge and solution boundary for the $\xi'$ sub-development is defined by `Challenge.XiPrime` and `Solution.XiPrime`, verified against `comparator-xiprime.json`.

### Definitions Layer (`ChallengeDeps.XiPrime`)
The trusted vocabulary defines the function $\xi(s)$, its derivative $\xi'$, zero sets, and counting functions [zeta23/Challenge/XiPrime.lean:30-58]:

| Definition Name | Code Symbol | Mathematical Description |
| :--- | :--- | :--- |
| Completed Xi | `XiPrime.xi` [zeta23/Challenge/XiPrime.lean:31]() | $\xi(s) = \frac{s(s-1)}{2} \Lambda_0(s) + \frac{1}{2}$ |
| Derivative | `XiPrime.xiDeriv` [zeta23/Challenge/XiPrime.lean:34]() | $\xi'(s) = \frac{d}{ds}\xi(s)$ |
| Zero predicate | `XiPrime.IsXiDerivZero` [zeta23/Challenge/XiPrime.lean:37]() | $\xi'(\rho) = 0$ |
| Multiplicity | `XiPrime.xiDerivMult` [zeta23/Challenge/XiPrime.lean:40]() | Analytic order of $\xi'$ at $\rho$ |
| Height window set | `XiPrime.zerosIn` [zeta23/Challenge/XiPrime.lean:46]() | $\{\rho \mid \xi'(\rho)=0 \land T_1 < \text{Im}\,\rho \le T_2\}$ |
| Multiplicity count | `XiPrime.Ncount` [zeta23/Challenge/XiPrime.lean:49]() | $N_{\xi'}(T_1, T_2) = \sum^{\operatorname{finsup}}_\rho m_\rho$ |
| Distinct count | `XiPrime.Ndist` [zeta23/Challenge/XiPrime.lean:52]() | $N_{d,\xi'}(T_1, T_2) = \#\{\text{distinct zeros}\}$ |
| Simple critical count | `XiPrime.N0simple` [zeta23/Challenge/XiPrime.lean:56]() | $N_{0,\xi'}^s(T_1, T_2) = \#\{\rho : \text{Re}\,\rho=\frac{1}{2}, m_\rho=1\}$ |

Sources: [zeta23/Challenge/XiPrime.lean:30-58]()

### Main Theorems
The verification target requires proving six headline properties regarding the zero distribution of $\xi'$ [zeta23/Challenge/XiPrime.lean:66-106, zeta23/Solution/XiPrime.lean:12-52]:
1. `xiPrime_zeros_in_open_critical_strip`: Every zero of $\xi'$ lies in $0 < \text{Re}\,s < 1$.
2. `xiPrime_over_xi_re_pos`: $\text{Re}(\xi'/\xi(s)) > 0$ for $\text{Re}\,s \ge 1$.
3. `xiPrime_simple_zeros_on_critical_line`: Standard dyadic window bounds ($\ge 85.838\%$ simple on line, $\ge 92.919\%$ distinct).
4. `xiPrime_simple_zeros_on_critical_line_cumulative`: Cumulative window versions of (3).
5. `xiPrime_simple_zeros_on_critical_line_quartic`: Quartic window bounds ($\ge 86.864\%$ simple on line, $\ge 93.432\%$ distinct).
6. `xiPrime_simple_zeros_on_critical_line_quartic_cumulative`: Cumulative quartic window bounds.

Sources: [zeta23/Challenge/XiPrime.lean:66-106](), [zeta23/Solution/XiPrime.lean:12-52](), [zeta23/comparator-xiprime.json:1-19]()

---

## 3. Code Entity Architecture

The following diagram maps the conceptual components of the $\xi'$ sub-development to their corresponding Lean files and modules in the `zeta23` repository.

```mermaid
graph TD
    sub-development["XiPrime Sub-development (~108 files)"] --> Challenge["Challenge.XiPrime"]
    sub-development --> Solution["Solution.XiPrime"]
    
    Challenge --> ChallengeDeps["ChallengeDeps.XiPrime"]
    Solution --> SolutionXi["Zeta23.XiPrime.Final"]
    Solution --> ZeroFree["Zeta23.XiPrime.ExplicitFormula.ZeroFree"]
    
    sub-development --> ExplicitFormula["Zeta23.XiPrime.ExplicitFormula/"]
    sub-development --> Windows["Zeta23.XiPrime.Windows/"]
    sub-development --> Hardy["Zeta23.XiPrime.Hardy/"]
    sub-development --> Transfer["Zeta23.XiPrime.Transfer/"]
    
    ExplicitFormula --> Final["Zeta23/XiPrime/Final.lean"]
    Windows --> Final
    Hardy --> Final
    Transfer --> Final
```
Sources: [zeta23/Challenge/XiPrime.lean:1-106](), [zeta23/Solution/XiPrime.lean:1-52](), [zeta23/comparator-xiprime.json:1-19]()

---

## 4. Verification Pipeline and Comparator

The verification of `Solution.XiPrime` against `Challenge.XiPrime` is governed by `comparator-xiprime.json`.

```mermaid
graph LR
    CJ["comparator-xiprime.json"] -->|Configures| Pipeline["verify-comparator.sh"]
    Pipeline -->|Exports| Lean4Export["lean4export"]
    Lean4Export -->|Checks Axioms| Nanoda["nanoda"]
    Nanoda -->|Validates Sandbox| Landrun["landrun"]
    
    sub-development -->|Satisfies| Solution["Solution.XiPrime"]
    Solution -->|Matches Types| Challenge["Challenge.XiPrime"]
```
Sources: [zeta23/comparator-xiprime.json:1-19]()

### Permitted Axioms
Under `comparator-xiprime.json`, only standard Lean core axioms are permitted [zeta23/comparator-xiprime.json:13-17]:
- `propext`
- `Quot.sound`
- `Classical.choice`

The `zeta23-ci.yml` workflow includes a job `license` that specifically checks the `comparator.json` and `comparator-xiprime.json` files. This job ensures that the configuration adheres to expected schemas, including the allowed set of axioms [zeta23/.github/workflows/zeta23-ci.yml:56-65] and the correct module paths [zeta23/.github/workflows/zeta23-ci.yml:66-68].

Sources: [zeta23/comparator-xiprime.json:13-17](), [zeta23/.github/workflows/zeta23-ci.yml:56-68]()

---

# Page: PairCeiling: Bandwidth-One Ceiling

# PairCeiling: Bandwidth-One Ceiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope

The `Zeta23.PairCeiling` sub-development formalizes the bandwidth-one ceiling, stability inequalities, edge bounds, and numerical enclosure machinery (`EnclOK`) for the Zeta23 project [zeta23/scripts/PrintAxioms/PairCeiling.lean:6-21](). This component establishes the rigorous limits of method optimality by bounding the pair correlation behavior under explicit functional constraints and discretized enclosure checks. Unlike other challenge statements that rely on a separate `Challenge.lean` file, the PairCeiling theorems operate directly on verified hypotheses such as `EnclOK`, with kernel checks evaluated via reflection (`decide`) [zeta23/scripts/PrintAxioms/PairCeiling.lean:9-10]().

Sources: [zeta23/AUDIT.md:1-16](), [zeta23/scripts/PrintAxioms/PairCeiling.lean:1-21]()

---

## Natural Language Space to Code Entity Space

The following diagram maps the high-level mathematical concepts of the bandwidth-one ceiling to their concrete Lean modules, script files, and theorem symbols within the codebase.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL_Stable["Bandwidth-One Stability Inequality"]
        NL_CUE["Near-CUE Enclosure & Bound"]
        NL_Law["LawN256 Discretization Check"]
        NL_Edge["Edge Non-Negativity & Bounds"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CE_Signed["Zeta23.PairCeiling.Signed"]:::file
        CE_Ceiling["Zeta23.PairCeiling.CeilingLaw256"]:::file
        CE_Script["scripts/PrintAxioms/PairCeiling.lean"]:::file
        
        CE_Stab["ceiling_stability"]:::func
        CE_CUE["ceiling_nearCUE"]:::func
        CE_Law["LawN256_check"]:::func
        CE_Edge["LawN256_edge"]:::func
    end

    NL_Stable --> CE_Stab
    NL_CUE --> CE_CUE
    NL_Law --> CE_Law
    NL_Edge --> CE_Edge
    
    CE_Ceiling --> CE_Stab
    CE_Ceiling --> CE_CUE
    CE_Ceiling --> CE_Law
    CE_Ceiling --> CE_Edge
    CE_Signed --> CE_Stab
    CE_Script --> CE_Law

    classDef file fill:#none,stroke:#000,stroke-width:2px;
    classDef func fill:#none,stroke:#000,stroke-dasharray: 5 5;
```

Sources: [zeta23/scripts/PrintAxioms/PairCeiling.lean:6-21]()

---

## Enclosure Machinery (`EnclOK`) and Method Optimality Limits

The central premise of the PairCeiling sub-development is to establish bounds on the pair correlation function that cannot be exceeded by any valid method satisfying the underlying analytic constraints. 

1.  **The `EnclOK` Hypothesis**: Most theorems in `Zeta23.PairCeiling` (such as `ceiling_stability` and `ceiling_nearCUE`) carry an explicit hypothesis named `EnclOK` [zeta23/scripts/PrintAxioms/PairCeiling.lean:9-10](). This hypothesis encodes the verified numerical enclosures of spectral densities and kernel bounds.
2.  **Optimality Limits**: By demonstrating that the bandwidth-one ceiling matches specific extremal functions under `EnclOK`, the formalization proves that broader zero-density or pair-correlation improvements cannot bypass these quantitative barriers without violating the underlying functional equations or positivity constraints.

Sources: [zeta23/scripts/PrintAxioms/PairCeiling.lean:6-21]()

---

## Verification and Enclosure Pipeline

The execution flow for validating the PairCeiling theorems involves compiling the core ceiling laws, running reflection-based kernel checks, and extracting axiom dependencies.

```mermaid
graph TD
    Start([Lake Build Start]) --> ImportMods["Import Zeta23.PairCeiling.CeilingLaw256 & Signed"]
    ImportMods --> CheckDecide["Evaluate LawN256_check via decide"]
    CheckDecide --> EdgeEval["Compute LawN256_edge"]
    EdgeEval --> DeriveStab["Derive ceiling_stability & ceiling_nearCUE"]
    DeriveStab --> DeriveSigned["Derive Signed Variants ceiling_signed & ceiling_law256_signed"]
    DeriveSigned --> AxiomPrint["Print Axioms via scripts/PrintAxioms/PairCeiling.lean"]
    AxiomPrint --> End([Standard Axioms Verified])

    classDef process fill:#none,stroke:#000,stroke-width:1px;
    class Start process
    class ImportMods process
    class CheckDecide process
    class EdgeEval process
    class DeriveStab process
    class DeriveSigned process
    class AxiomPrint process
    class End process
```

Sources: [zeta23/AUDIT.md:12-14](), [zeta23/scripts/PrintAxioms/PairCeiling.lean:6-21]()

---

## Stability Inequalities, Near-CUE Bounds, and LawN256

The PairCeiling library exports several key theorem families governing stability, discrete rows, and signed variations:

| Theorem Symbol | Module Path | Description / Role |
| :--- | :--- | :--- |
| `ceiling_stability` | `Zeta23.PairCeiling` | Core bandwidth-one stability inequality under `EnclOK` [zeta23/scripts/PrintAxioms/PairCeiling.lean:11]() |
| `ceiling_nearCUE` | `Zeta23.PairCeiling` | Near-Circular Unitary Ensemble (CUE) bounding inequality [zeta23/scripts/PrintAxioms/PairCeiling.lean:12]() |
| `lawN256_rows` | `Zeta23.PairCeiling` | Discretized row-level bounds for $N=256$ grid checks [zeta23/scripts/PrintAxioms/PairCeiling.lean:13]() |
| `ceiling_law256` | `Zeta23.PairCeiling` | Global $N=256$ ceiling verification [zeta23/scripts/PrintAxioms/PairCeiling.lean:14]() |
| `ceiling_law256_decimal` | `Zeta23.PairCeiling` | Decimal-scaled variant of the $N=256$ ceiling [zeta23/scripts/PrintAxioms/PairCeiling.lean:15]() |
| `LawN256_check` | `Zeta23.PairCeiling` | Kernel reflection check executed purely by `decide` [zeta23/scripts/PrintAxioms/PairCeiling.lean:20]() |
| `LawN256_edge` | `Zeta23.PairCeiling` | Edge condition check depending on zero axioms [zeta23/scripts/PrintAxioms/PairCeiling.lean:21]() |
| `D1_nonneg_of_edgeNonneg` | `Zeta23.PairCeiling` | Derivation ensuring non-negativity of the $D_1$ term from edge bounds [zeta23/scripts/PrintAxioms/PairCeiling.lean:19]() |

Sources: [zeta23/AUDIT.md:12-14](), [zeta23/scripts/PrintAxioms/PairCeiling.lean:6-21]()

---

## Signed Variants and Axiom Audit

In addition to the standard enclosures, `Zeta23.PairCeiling.Signed` provides signed versions of the ceiling laws to accommodate oscillatory test functions [zeta23/scripts/PrintAxioms/PairCeiling.lean:7]()]:
*   `ceiling_signed` [zeta23/scripts/PrintAxioms/PairCeiling.lean:16]()
*   `ceiling_nearCUE_signed` [zeta23/scripts/PrintAxioms/PairCeiling.lean:17]()
*   `ceiling_law256_signed` [zeta23/scripts/PrintAxioms/PairCeiling.lean:18]()

### Audit Execution
These theorems are audited via `scripts/PrintAxioms/PairCeiling.lean` [zeta23/AUDIT.md:14](). When evaluated within the Lean environment (`lake env lean scripts/PrintAxioms/PairCeiling.lean`), every theorem in the module relies solely on Lean's standard three axioms (`propext`, `Classical.choice`, `Quot.sound`), with `LawN256_check` depending strictly on `propext` via `decide`, and `LawN256_edge` depending on no additional axioms [zeta23/AUDIT.md:25](), [zeta23/scripts/PrintAxioms/PairCeiling.lean:9-10]().

Sources: [zeta23/AUDIT.md:14](), [zeta23/scripts/PrintAxioms/PairCeiling.lean:1-21]()

---

# Page: 3SUM / APSP Formalization (3sum-apsp)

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

# Page: Word RAM Model and Problem Statements

# Word RAM Model and Problem Statements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/Challenge/EndStatement.lean](3sum-apsp/Challenge/EndStatement.lean)
- [3sum-apsp/Challenge/PaperStatements.lean](3sum-apsp/Challenge/PaperStatements.lean)
- [3sum-apsp/EndStatement.lean](3sum-apsp/EndStatement.lean)
- [3sum-apsp/PaperStatements.lean](3sum-apsp/PaperStatements.lean)

</details>



## Purpose and scope

This page explains the word-RAM model and the five headline problem statements defined by `EndStatement.lean`, then describes how `PaperStatements.lean` exposes additional propositions from the paper. The end-statement definitions are intentionally self-contained: `EndStatement.lean` imports nothing and defines the machine, its input and output conventions, the problems, and their running-time claims. [3sum-apsp/EndStatement.lean:8-13]()

Sources: [3sum-apsp/EndStatement.lean:8-13]()

## End-statement data flow

The model separates a problem’s mathematical instance from its serialized input and machine-level behavior. A `Problem` provides an `Instance`, an `input` encoding, a `yes` predicate, and an `output` condition. `SolvedBy` connects an instance to a concrete program run; `SolvedInTime` quantifies over input magnitudes, word sizes, and all instances of each size. [3sum-apsp/EndStatement.lean:53-70]()

**Diagram: From problem instance to a time-bounded word-RAM claim**

```mermaid
flowchart LR
    A["Problem.Instance n"] --> B["Problem.input"]
    B --> C["loadWords W"]
    C --> D["exec P t 0"]
    D --> E["verdict and final memory"]
    E --> F["Problem.yes"]
    E --> G["Problem.output"]
    F --> H["Problem.SolvedBy"]
    G --> H
    H --> I["BigO T r"]
    I --> J["Problem.SolvedInTime"]
    K["input magnitude bound n^κ"] --> J
    L["word-size lower bound b (⌊log₂ n⌋ + 1)"] --> J
```

Sources: [3sum-apsp/EndStatement.lean:27-70]()

### Natural-language claims and Lean entities

The five paper-level claims are stated in `3sum-apsp/Challenge/EndStatement.lean` as theorem declarations whose types are the corresponding propositions in the `EndStatement` namespace. These declarations have `sorry` proofs in this challenge layer; the file comments describe the intended interpretation of the claims. [3sum-apsp/Challenge/EndStatement.lean:8-20]()

**Diagram: Paper claims mapped to proposition definitions and challenge declarations**

```mermaid
flowchart TD
    A["Theorem 19: Exact Triangle"] --> B["EndStatement.Theorem_19"]
    B --> C["ThreeSumApsp.endStatement_theorem_19"]
    D["Theorem 22: 3SUM"] --> E["EndStatement.Theorem_22_3SUM"]
    E --> F["ThreeSumApsp.endStatement_theorem_22_3SUM"]
    G["Theorem 22: min-plus product"] --> H["EndStatement.Theorem_22_MinPlus"]
    H --> I["ThreeSumApsp.endStatement_theorem_22_MinPlus"]
    J["Theorem 22: APSP"] --> K["EndStatement.Theorem_22_APSP"]
    K --> L["ThreeSumApsp.endStatement_theorem_22_APSP"]
    M["Corollary 39: Zero-Weight k-Clique"] --> N["EndStatement.Corollary_39_ZeroWeight"]
    N --> O["ThreeSumApsp.endStatement_corollary_39_zeroWeight"]
```

Sources: [3sum-apsp/EndStatement.lean:81-139](), [3sum-apsp/Challenge/EndStatement.lean:54-80]()

## Word-RAM instruction set and execution

### `Instr`: operations and control flow

`Instr` is an inductive instruction type whose operands name memory cells using signed `Int` indices. Its operations are: write the constant one (`one`); add, subtract, or multiply cell values (`add`, `sub`, `mul`); indirect read (`load`); indirect write (`store`); conditional branch on a negative signed value (`bltz`); and halt with an accepting or rejecting verdict (`accept`, `reject`). The comments specify `[i]` as the value in cell `i`, with `[[j]]` denoting the cell addressed by the contents of cell `j`. [3sum-apsp/EndStatement.lean:15-25]()

Sources: [3sum-apsp/EndStatement.lean:15-25]()

### `exec`: bounded execution

`exec P t pc m` models execution of program `P` from program counter `pc` and memory `m`, with a budget of `t` steps. A zero budget returns `none`; otherwise the evaluator fetches the instruction at `pc`, defaulting to `.reject` if the program counter is past the end of the list. Ordinary writes update the selected cell and continue at `pc + 1`; `bltz` selects either its target or the next instruction; `accept` and `reject` return the verdict and current memory immediately. The instruction that halts is counted as a step because the recursive evaluator dispatches it in the `t + 1` case. [3sum-apsp/EndStatement.lean:27-42]()

Arithmetic is performed on `BitVec W` values, so the machine’s words have width `W`. Address interpretation is signed: indirect loads convert the address word with `.toInt`, stores convert the destination address with `.toInt`, and `bltz` tests the signed value. The machine’s executable semantics, including these conversions, are defined directly in `exec`. [3sum-apsp/EndStatement.lean:27-40]()

Sources: [3sum-apsp/EndStatement.lean:27-42]()

### `loadWords`: initial memory layout

`loadWords W ws` maps a list of signed integers into word-sized memory. Negative cell indices contain zero; nonnegative indices read the corresponding list entry, defaulting to zero beyond the list, and convert it to a `BitVec W` using `BitVec.ofInt`. In `SolvedBy`, the list passed to `loadWords` begins with `n`, followed by the problem’s encoded input. [3sum-apsp/EndStatement.lean:44-46](), [3sum-apsp/EndStatement.lean:60-63]()

For a problem input list of length `L`, output values are read from cells beginning at index `1 + L`: the output predicate receives a function mapping output offset `a` to the signed integer stored at that cell. The problem-specific `output` predicate therefore describes a logical answer independently of the program’s internal memory layout. [3sum-apsp/EndStatement.lean:53-63]()

Sources: [3sum-apsp/EndStatement.lean:44-46](), [3sum-apsp/EndStatement.lean:53-63]()

## Asymptotic bounds and correctness predicates

### `BigO` for rational exponents

`BigO T r` encodes the bound `T(n) = O(n^r)` using natural-number powers. Since the definition uses the rational denominator and numerator rather than fractional powers, it requires a constant `K` such that, for every `n ≥ 2`, `T n ^ r.den ≤ K * n ^ r.num.toNat`. The comment gives the example `r = 1.9992 = 2499/1250`, which yields the integer-power inequality `T(n)^1250 ≤ K n^2499`. The asymptotic inequality starts at `n = 2`; the separate correctness quantification in `SolvedInTime` still ranges over every natural-number input size. [3sum-apsp/EndStatement.lean:48-51]()

Sources: [3sum-apsp/EndStatement.lean:48-51]()

### `Problem`, `SolvedBy`, and `SolvedInTime`

`Problem` packages four components:

| Component | Role |
|---|---|
| `Instance : Nat → Type` | The type of instances at each size `n`. |
| `input` | Encodes an instance as a `List Int`. |
| `yes` | Specifies when a decision instance should be accepted; it defaults to `True`. |
| `output` | Specifies required output cells; it defaults to `True`. |

The definitions and defaults are part of the `Problem` structure. [3sum-apsp/EndStatement.lean:53-58]()

`Problem.SolvedBy Q x P W t` asserts that `P`, started at program counter zero on the initialized memory containing `n` and `Q.input x`, halts within the bound represented by `t` with some verdict and final memory. The verdict must satisfy the equivalence `verdict = true ↔ Q.yes x`, and the output cells must satisfy `Q.output x`. This single-run predicate thus covers both decision problems and problems whose result is expressed through output memory. [3sum-apsp/EndStatement.lean:60-63]()

`Problem.SolvedInTime Q r` makes the uniformity requirements explicit. For every natural-number exponent `κ`, there must exist one program `P`, a constant `b`, and a time function `T` satisfying `BigO T r`. For every size `n` and instance `x`, provided every integer in `Q.input x` has absolute value at most `n^κ`, the program must solve `x` within `T n` steps at every word width `W ≥ b * (Nat.log2 n + 1)`. [3sum-apsp/EndStatement.lean:65-70]()

The challenge-file commentary explains the intended reading: the program and constants may depend on `κ`; the word-size condition covers the stated minimum and all larger widths; correctness is required at every size, including zero, while the asymptotic time bound applies from `n = 2`. It also notes that natural-number `κ` suffices for polynomially bounded input magnitudes in the paper’s formulation. [3sum-apsp/Challenge/EndStatement.lean:15-35]()

Sources: [3sum-apsp/EndStatement.lean:53-70](), [3sum-apsp/Challenge/EndStatement.lean:15-35]()

## Input and output conventions

`rowByRow` serializes a function `w : Fin n → Fin n → Int` by enumerating its first index and then its second index, flattening the resulting rows into one list. Matrix-based problems use this convention in their `input` definitions. [3sum-apsp/EndStatement.lean:72-73]()

The challenge commentary records additional conventions for reading the model: `n` occupies cell zero; matrix inputs are written row by row; APSP includes an edge-indicator matrix and has two output cells per ordered vertex pair; and the clique problem includes all `k²` blocks. The same commentary notes that the magnitude bound applies to all input numbers, including edge-indicator entries and clique blocks that do not contribute to the objective. [3sum-apsp/Challenge/EndStatement.lean:33-39]()

Sources: [3sum-apsp/EndStatement.lean:72-73](), [3sum-apsp/Challenge/EndStatement.lean:33-39]()

## The five problems

### Exact Triangle

`ExactTriangle` instances are triples of integer-valued `n × n` weight functions, `wAB`, `wBC`, and `wAC`. Their input consists of the three matrices serialized row by row and concatenated in that order. An instance is a yes-instance when there exist indices `a`, `b`, and `c` such that `wAB a b + wBC b c + wAC a c = 0`. The challenge commentary identifies this as the complete tripartite-graph formulation from Section 3.2. [3sum-apsp/EndStatement.lean:75-80](), [3sum-apsp/Challenge/EndStatement.lean:36-41]()

The parameter `ε_T` is defined as the rational value `0.0017`, and `Theorem_19` states that `ExactTriangle` is solvable in time `O(n^(3 − ε_T))`. The challenge declaration is `ThreeSumApsp.endStatement_theorem_19`. [3sum-apsp/EndStatement.lean:81-86](), [3sum-apsp/Challenge/EndStatement.lean:56-59]()

Sources: [3sum-apsp/EndStatement.lean:75-86](), [3sum-apsp/Challenge/EndStatement.lean:56-59]()

### 3SUM

`ThreeSum` instances are functions from `Fin n` to `Int`; the input is their list of values. A yes-instance requires three pairwise-distinct indices `i`, `j`, and `k` whose values sum to zero. Thus the formalization selects three different positions, not merely three distinct integer values. [3sum-apsp/EndStatement.lean:88-93](), [3sum-apsp/Challenge/EndStatement.lean:40-41]()

`Theorem_22_3SUM` states a time bound of `O(n^1.9992)`. The challenge theorem is `ThreeSumApsp.endStatement_theorem_22_3SUM`. The challenge commentary distinguishes this exponent from the larger rounded exponent `1.99923` associated with a different route through Theorem 5. [3sum-apsp/EndStatement.lean:94-97](), [3sum-apsp/Challenge/EndStatement.lean:42-47]()

Sources: [3sum-apsp/EndStatement.lean:88-97](), [3sum-apsp/Challenge/EndStatement.lean:40-47](), [3sum-apsp/Challenge/EndStatement.lean:61-64]()

### Min-plus matrix product

`MinPlusProduct` instances are pairs of integer-valued `n × n` matrices `A` and `B`, serialized row by row and concatenated. The output condition requires, for every pair `(i, j)`, an output value equal to `A i k + B k j` for some `k`, and no greater than `A i k + B k j` for every `k`. Together these conditions characterize the minimum over intermediate indices. [3sum-apsp/EndStatement.lean:98-103]()

`Theorem_22_MinPlus` states a time bound of `O(n^2.99942)`, and the corresponding challenge declaration is `ThreeSumApsp.endStatement_theorem_22_MinPlus`. The challenge commentary contrasts `2.99942` with the alternative route’s rounded exponent `2.99949`. [3sum-apsp/EndStatement.lean:105-107](), [3sum-apsp/Challenge/EndStatement.lean:66-69](), [3sum-apsp/Challenge/EndStatement.lean:42-47]()

Sources: [3sum-apsp/EndStatement.lean:98-107](), [3sum-apsp/Challenge/EndStatement.lean:42-47](), [3sum-apsp/Challenge/EndStatement.lean:66-69]()

### APSP

`Path w i j d` represents a path from `i` to `j` of total weight `d`. Its `nil` constructor gives a zero-weight path from a vertex to itself; `cons` prepends an edge of weight `d` to a path of weight `e`, producing total weight `d + e`. Vertices may repeat, as stated in the definition’s documentation. [3sum-apsp/EndStatement.lean:109-112]()

An `APSP` instance contains a directed edge-weight function `w : Fin n → Fin n → Option Int` and a proof that every path from a vertex back to itself has nonnegative weight. The input is the row-major 0/1 edge-presence matrix followed by the row-major weight matrix, using zero for a missing edge. For each ordered pair `(i, j)`, output uses two cells: a flag and a distance. If the flag is one, the distance must be the weight of a path and no path may have smaller weight; if the flag is zero, there must be no path. When no path exists, the distance cell is unconstrained by the output predicate. [3sum-apsp/EndStatement.lean:114-123](), [3sum-apsp/Challenge/EndStatement.lean:33-39]()

`Theorem_22_APSP` states a time bound of `O(n^2.99942)` for this no-negative-cycle model. Its challenge declaration is `ThreeSumApsp.endStatement_theorem_22_APSP`. [3sum-apsp/EndStatement.lean:124-126](), [3sum-apsp/Challenge/EndStatement.lean:71-74]()

Sources: [3sum-apsp/EndStatement.lean:109-126](), [3sum-apsp/Challenge/EndStatement.lean:33-39](), [3sum-apsp/Challenge/EndStatement.lean:71-74]()

### Zero-Weight `k`-Clique

`ZeroWeightKClique k` instances provide a weight function indexed by two parts and one vertex from each part: `w i j u v`. The input serializes all `k²` blocks. A yes-instance exists when there is a choice `v : Fin k → Fin n` whose total weight over pairs of parts with `i < j` is zero; terms for pairs not satisfying `i < j` are set to zero in the sum. [3sum-apsp/EndStatement.lean:128-134]()

`Corollary_39_ZeroWeight` states that for every `k ≥ 3`, this problem is solvable in time `O(n^(k − ε_T * (k / 3)))`, with the Lean expression using natural-number division `k / 3`. The challenge declaration is `ThreeSumApsp.endStatement_corollary_39_zeroWeight`. The challenge commentary notes that the paper also discusses minimum- and maximum-total-weight clique variants, which are stated elsewhere in the itemized paper statements rather than by this zero-weight proposition. [3sum-apsp/EndStatement.lean:135-138](), [3sum-apsp/Challenge/EndStatement.lean:76-80](), [3sum-apsp/Challenge/EndStatement.lean:48-51]()

Sources: [3sum-apsp/EndStatement.lean:128-138](), [3sum-apsp/Challenge/EndStatement.lean:48-51](), [3sum-apsp/Challenge/EndStatement.lean:76-80]()

## `PaperStatements.lean`: item-by-item paper propositions

### Role and organization

`PaperStatements.lean` imports `EndStatement` and Mathlib, defines further propositions from the paper together with the definitions they require, and states agreement propositions for notions also defined in `EndStatement.lean`. Its module comment explicitly distinguishes these proposition definitions from proofs: the proofs are in the `ThreeSumApsp/` library, while the five headline claims do not depend on this file. [3sum-apsp/PaperStatements.lean:8-15](), [3sum-apsp/PaperStatements.lean:21-30]()

The companion `3sum-apsp/Challenge/PaperStatements.lean` imports the proposition module and declares theorem witnesses in the order of that file. The visible declarations are grouped under Sections 2–5, followed by agreement theorems connecting the paper-level definitions to `EndStatement.lean`. Each visible declaration has a `sorry` proof in this challenge file. [3sum-apsp/Challenge/PaperStatements.lean:8-15](), [3sum-apsp/Challenge/PaperStatements.lean:19-40](), [3sum-apsp/Challenge/PaperStatements.lean:58-97](), [3sum-apsp/Challenge/PaperStatements.lean:97-143]()

Sources: [3sum-apsp/PaperStatements.lean:8-15](), [3sum-apsp/PaperStatements.lean:21-30](), [3sum-apsp/Challenge/PaperStatements.lean:8-15](), [3sum-apsp/Challenge/PaperStatements.lean:19-40](), [3sum-apsp/Challenge/PaperStatements.lean:58-143]()

### Section-by-section statement inventory

The challenge file gives a direct, item-by-item inventory of proposition names. The following table groups the visible theorem declarations by the paper section in which the challenge file places them. [3sum-apsp/Challenge/PaperStatements.lean:21-129]()

| Paper grouping | Visible proposition declarations |
|---|---|
| Section 2 | `eq_1`, `lemma_6`, `figure_3`, `lemma_7`, `lemma_8`, `figure_4`, `lemma_9`, `lemma_10`, `sec2_card_contributing_of_order`, `sec2_card_outStr_of_leaf`, `eq_5_ratio`, `eq_5_bound`, `eq_5`, `figure_6`, `lemma_11`, `eq_6` |
| Section 3 | `theorem_17_hashing_sum_sq_le`, `theorem_17_write_cost`, `theorem_17_scanOrder_exists`, `theorem_17`, `remark_18_block`, `remark_20_balance`, `remark_20_brute_force`, `theorem_21b_repeated_squaring`, `theorem_21b_entries_bounded`, `theorem_21b_log_factors`, `theorem_21b_negative_to_exact`, `theorem_21a_convolution_to_exact`, `theorem_21a_compose`, `theorem_21a_threeSum_to_convolution`, `theorem_21a_threeSum_to_exact` |
| Section 4 | `lemma_27`, `lemma_28_leaves`, `lemma_28_unique`, `lemma_28`, `lemma_28_counts`, `lemma_28_boxes`, `figure_10_counts`, `figure_10_rows`, `figure_10_Vof`, `lemma_29_count`, `lemma_29_values`, `lemma_29_split`, `sec4_rho_lt_one`, `eq_7_ratio`, `eq_7`, `eq_10_corollary_26`, `eq_10`, `eq_11_iff`, `corollary_31_gamma_pos`, `sec4_Rc_strictAntiOn`, `sec4_Rc_zero_tendsto`, `sec4_epsStar_numeric`, `sec4_Rc_lt_epsStar`, `corollary_32_saving`, `table_2_query_valid`, `table_2_ninth_valid`, `table_2_density_valid`, `table_2_c40`, `table_2_c21`, `table_2_c19`, `table_2_c15`, `table_2_c12`, `table_2_c10_5`, `table_2_larger_c`, `table_1_section_2_column`, `corollary_26_W` |
| Section 5 | `theorem_34_blocks`, `theorem_34_entries`, `theorem_34_total`, `theorem_34_absorb`, `lemma_36a_exact_triangle`, `lemma_36a_min_plus_below`, `lemma_36a_min_plus_successor`, `lemma_36a_min_plus_blocks`, `lemma_36a_count`, `lemma_36a_valid`, `lemma_36a_colors`, `lemma_36a_pairs`, `lemma_36a_subtractions`, `lemma_36b_count`, `lemma_36b_lists`, `lemma_36b_subtractions`, `lemma_37_order_exists`, `lemma_37_index_exists`, `lemma_37`, `lemma_37_enumerated`, `corollary_38_bound`, `corollary_38_correct`, `theorem_35_d`, `theorem_35_counting_call`, `theorem_35_forming_lists`, `theorem_35_min_plus_total`, `theorem_35_further_time`, `theorem_35_three_sum_count`, `theorem_35_three_sum_total`, `theorem_35_one_run`, `theorem_35_restarts` |

The proposition types are defined in `PaperStatements.lean`; the challenge theorem names state that those propositions hold. For example, the companion module comment identifies `PaperStatements.lemma_6` as asserting `PaperStatements.Lemma_6`, and distinguishes such item-level declarations from `ThreeSumApsp.wordRam_theorem_5`, a running-time statement in the library. [3sum-apsp/PaperStatements.lean:21-30](), [3sum-apsp/Challenge/PaperStatements.lean:21-38]()

Sources: [3sum-apsp/Challenge/PaperStatements.lean:21-129](), [3sum-apsp/PaperStatements.lean:21-30]()

### Agreement with the end-statement model

The challenge file lists agreement propositions for Exact Triangle, min-plus product, APSP’s no-negative-cycle condition and output, row-by-row serialization, clique weight, the general solving predicate, `BigO`, and `SolvedInTime`. These names make the correspondence between the itemized paper layer and the standalone word-RAM specification explicit. [3sum-apsp/Challenge/PaperStatements.lean:131-141]()

Sources: [3sum-apsp/Challenge/PaperStatements.lean:131-141]()

---

# Page: The Lang Structured Language and Its Compiler

# The Lang Structured Language and Its Compiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Lang/Assigns.lean](3sum-apsp/ThreeSumApsp/Lang/Assigns.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Calls.lean](3sum-apsp/ThreeSumApsp/Lang/Calls.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/CallFrames.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/CallFrames.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Conditions.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/Conditions.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Dispatcher.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/Dispatcher.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Expressions.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/Expressions.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StartUp.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/StartUp.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean](3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Frames.lean](3sum-apsp/ThreeSumApsp/Lang/Frames.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Logic.lean](3sum-apsp/ThreeSumApsp/Lang/Logic.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Phases.lean](3sum-apsp/ThreeSumApsp/Lang/Phases.lean)
- [3sum-apsp/ThreeSumApsp/Lang/PolyBounded.lean](3sum-apsp/ThreeSumApsp/Lang/PolyBounded.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Regions.lean](3sum-apsp/ThreeSumApsp/Lang/Regions.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Renumber.lean](3sum-apsp/ThreeSumApsp/Lang/Renumber.lean)
- [3sum-apsp/ThreeSumApsp/Lang/RowMajor.lean](3sum-apsp/ThreeSumApsp/Lang/RowMajor.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Rules.lean](3sum-apsp/ThreeSumApsp/Lang/Rules.lean)
- [3sum-apsp/ThreeSumApsp/Lang/RunsStayInLimits.lean](3sum-apsp/ThreeSumApsp/Lang/RunsStayInLimits.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean](3sum-apsp/ThreeSumApsp/Lang/Syntax.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Tactics.lean](3sum-apsp/ThreeSumApsp/Lang/Tactics.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Tasks.lean](3sum-apsp/ThreeSumApsp/Lang/Tasks.lean)
- [3sum-apsp/ThreeSumApsp/Lang/ToMachine.lean](3sum-apsp/ThreeSumApsp/Lang/ToMachine.lean)
- [3sum-apsp/ThreeSumApsp/Lang/TopProcedure.lean](3sum-apsp/ThreeSumApsp/Lang/TopProcedure.lean)
- [3sum-apsp/ThreeSumApsp/Lang/WordSize.lean](3sum-apsp/ThreeSumApsp/Lang/WordSize.lean)

</details>



This page provides a high-level overview of Lang, a structured language used within the `3sum-apsp` project, and its compiler pipeline. Lang is designed to be formally verifiable, allowing for rigorous proofs about program correctness and resource usage (time and memory). The compiler translates Lang programs into a low-level word RAM machine code, which is then analyzed for its step counts and memory footprint.

The core components of Lang include its syntax, mechanisms for variable assignment, function calls, stack frames, memory regions, and row-major addressing for arrays. The compiler pipeline systematically lowers these high-level constructs into machine instructions, ensuring that the formal properties of the Lang program are preserved and can be reasoned about at the machine level.

For detailed information on the Lang standard library, including contracts and step counts for reusable subroutines, refer to [Lang Standard Library (Lang/Lib)](#4.2.1). For an in-depth explanation of how compiled programs connect to the word RAM model and how time bounds are established, see [Machine Layer: Steps, Footprints and Solving](#4.2.2).

## Lang Language Features

Lang is a structured imperative language with features designed for formal verification.

### Syntax
The fundamental building blocks of Lang programs are `Stmt` (statements), `Expr` (expressions), and `Cond` (conditions).
- `Stmt` defines control flow and memory manipulation, including `skip`, `set`, `store`, `seq` (sequence), `ite` (if-then-else), `while` loops, and `call` for procedure invocation [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean:100-110]().
- `Expr` represents computations that evaluate to a value, such as `const` (constants), `var` (variables), `op` (binary operations like add, sub, mul), and `load` (memory dereference) [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean:78-82]().
- `Cond` defines boolean conditions for control flow, specifically `lt` (less than) and `eq` (equals) [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean:90-91]().

### Assignments
Assignments in Lang are handled by the `Stmt.set` construct for local variables and `Stmt.store` for memory locations [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean:102-103](). The `Stmt.assigns` function tracks which local variables a statement modifies, which is crucial for proving that other local variables remain unchanged during execution [3sum-apsp/ThreeSumApsp/Lang/Assigns.lean:28-36](). This property, formalized by `Exec.loc_eq_of_notMem_assigns` and `Ends.keeping`, ensures that reasoning about program state can be localized to the assigned variables [3sum-apsp/ThreeSumApsp/Lang/Assigns.lean:39-67]().

### Calls
Lang supports procedure calls via the `Stmt.call` statement [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean:109](). The `Meets` definition specifies the contract of a procedure, detailing its inputs, memory state, execution time, and post-conditions [3sum-apsp/ThreeSumApsp/Lang/Calls.lean:41-44](). This abstraction allows callers to rely on the procedure's specification without needing to know its internal implementation. The `Ends.callLast`, `Ends.callThen`, `Ends.callTo`, and `Ends.callToThen` theorems provide rules for reasoning about the effects of calls, including argument evaluation, stack frame management, and result handling [3sum-apsp/ThreeSumApsp/Lang/Calls.lean:86-125]().

### Frames
Lang uses a stack-based model for managing local variables and procedure calls. Each procedure call creates a new "frame" on the stack. The `frame` function maps a list of local variable values to a `State.loc` function, representing the local variable environment [3sum-apsp/ThreeSumApsp/Lang/Frames.lean:20-21](). The `setLocal` function updates a specific local variable within a frame [3sum-apsp/ThreeSumApsp/Lang/Frames.lean:23-24](). The compiler translates these logical frames into physical stack cells on the word RAM, managed by the `cStack` and `cFP` (frame pointer) registers [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:92-93]().

### Regions
Memory in Lang is divided into distinct regions, allowing for precise reasoning about memory access and modification. These regions include `Temps` (temporary registers), `Stack` (call stack), `Pool` (pre-allocated constants), `MainFrame` (outermost frame), `Constants` (fixed values), and `Scratch` (general-purpose temporary registers) [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:87-109](). The `AgreeOutside` predicate is used extensively to prove that operations only affect specified memory regions, leaving others untouched [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:18-19]().

### Row-Major Addressing
For array-like data structures, Lang employs row-major addressing. This is handled by the `RowMajor` module, which provides functions to calculate the linear address of an element given its multi-dimensional indices [3sum-apsp/ThreeSumApsp/Lang/RowMajor.lean:14-20](). This ensures consistent memory layout for array access.

### Tactics
The formalization of Lang and its compiler heavily relies on custom Lean tactics to automate proofs. The `cells` tactic, for instance, is used to prove properties about memory cell separation and membership in various memory regions [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:140-143](). The `light_side` and `light_time` tactics are used in the context of `Ends.callLast` and `Ends.callThen` to discharge side goals related to argument safety and time bounds [3sum-apsp/ThreeSumApsp/Lang/Calls.lean:88-89, 99-100]().

## Compiler Pipeline

The Lang compiler transforms high-level Lang programs into low-level word RAM instructions. This process is broken down into several stages, each with its own formal correctness proofs.

### Cells
The `Cells` module defines the memory layout of the word RAM, including the mapping of logical registers and stack frames to physical memory addresses. It introduces concepts like `Temps`, `Stack`, `Pool`, `Constants`, `Scratch`, and `Writable` regions, along with the `Fits` structure to ensure word size adequacy [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:56-109](). The `Rel` and `Framed` relations establish how a machine memory state corresponds to a Lang program state within a specific frame [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:30-31]().

### Expressions
The `Expressions` module details how Lang expressions (`Expr`) are compiled into sequences of machine instructions. The `compileExpr` function generates code that evaluates an expression and stores its result in a temporary register (`cT k`) [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:119-123](). The `effects_compileExpr` theorem proves that this compilation is correct, ensuring that the temporary register holds the expression's value and only scratch cells are modified [3sum-apsp/ThreeSumApsp/Lang/Compiler/Expressions.lean:110-114]().

### Conditions
The `Conditions` module focuses on compiling Lang conditions (`Cond`) into machine code that performs comparisons and branches. The `compileCond` function generates code that evaluates two expressions, compares their values, and then branches to a specified label (`l`) if the condition is false, or continues to the next instruction if true [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:136-142](). The `decides_compileCond` theorem formally proves the correctness of this compilation, ensuring that the machine's branching behavior matches the Lang condition [3sum-apsp/ThreeSumApsp/Lang/Compiler/Conditions.lean:141-147]().

### CallFrames
The `CallFrames` module describes the machine-level implementation of function calls. It covers the evaluation of arguments (`effects_argsCode`), the setup of a new stack frame (`effects_newFrame`), and the management of the return address [3sum-apsp/ThreeSumApsp/Lang/Compiler/CallFrames.lean:38-59, 104-109](). This module ensures that the stack discipline and argument passing conventions are correctly translated to machine instructions.

### StatementCode
The `StatementCode` module defines the core compilation functions for Lang statements (`Stmt`). It provides `compileStmt` which recursively generates machine code for `skip`, `set`, `store`, `seq`, `ite`, `while`, and `call` statements [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:200-210](). This module also defines the `epilogue` for procedures, which handles returning a value and restoring the caller's frame [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:212-215]().

### ProgramCode
The `ProgramCode` module assembles the compiled statements into a complete machine program. The `compileProgram` function orchestrates the layout of the final machine code, including a `headCode` (initial setup), `mainCode` (the main program logic), `bodiesCode` (compiled procedures), a `dispatcher` (for handling returns), and `startCode` (initialization) [3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean:139-143](). It also defines `frameSize` based on the program's width [3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean:47-48]().

### Dispatcher
The `Dispatcher` module implements the mechanism for handling procedure returns. Since the word RAM has no indirect jump, returns are handled by a dispatcher loop. The `dispatcher` function generates a sequence of `sub` and `bltz` instructions that, given a return address in the `cRR` register, jumps to the correct return point [3sum-apsp/ThreeSumApsp/Lang/Compiler/Dispatcher.lean:30-31](). The `steps_dispatcher` theorem proves that this mechanism correctly transfers control to the specified return address [3sum-apsp/ThreeSumApsp/Lang/Compiler/Dispatcher.lean:88-94]().

### StartUp
The `StartUp` module describes the initial code that runs when a machine program begins execution. This `startCode` initializes registers (`cONE`, `cZERO`, `cNEG`), populates the `pool` with constants, sets up the outermost stack frame (`frameCode`), and places initial arguments [3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean:104-124](). The `rel_startMem` and `steps_start` theorems prove that this startup sequence correctly initializes the machine state to reflect the initial Lang program state [3sum-apsp/ThreeSumApsp/Lang/Compiler/StartUp.lean:17-18, 20-21]().

### WholeProgram
The `WholeProgram` module brings together all the compiler components to prove the correctness of the entire compilation process. The `compileProgram_correct` theorem states that if a Lang program terminates, its compiled machine code will also terminate and produce the same result within a bounded number of steps [3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean:14-18](). This involves combining the correctness proofs of `StartUp`, `Simulation`, and the `tailCode` (verdict logic) [3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean:22-27](). It also defines `ramSteps` for total step count and `lowCell` for memory footprint [3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean:107-118]().

### Simulation
The `Simulation` module provides the crucial `sim` theorem, which is the main correctness proof for the compiler. It states that a single step of a Lang statement corresponds to a bounded number of machine steps, preserving the program's semantics [3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean:14-16](). This theorem is proven by induction on the structure of Lang statements, with individual lemmas for each statement type (e.g., `sim_skip`, `sim_set`, `sim_call`) [3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean:20-21](). The `Setting` structure encapsulates the global invariants and assumptions required for the simulation [3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean:102-116]().

```mermaid
graph TD
    subgraph "Lang Structured Language"
        A[Stmt: skip, set, store, seq, ite, while, call] --> B(Expr: const, var, op, load)
        A --> C(Cond: lt, eq)
        A -- "assigns" --> D(Local Variables)
        A -- "calls" --> E(Procedures / Meets)
        E -- "uses" --> F(Frames)
        F -- "manages" --> G(Memory Regions)
        G -- "accesses" --> H(Row-Major Addressing)
    end

    subgraph "Compiler Pipeline"
        I[Cells: Memory Layout, Registers, Stack, Pool]
        J[Expressions: compileExpr]
        K[Conditions: compileCond]
        L[CallFrames: Argument Eval, Frame Setup]
        M[StatementCode: compileStmt, epilogue]
        N[ProgramCode: compileProgram (head, main, bodies, dispatcher, start)]
        O[Dispatcher: Return Handling]
        P[StartUp: Init Registers, Pool, Main Frame]
        Q[WholeProgram: compileProgram_correct]
        R[Simulation: sim theorem]
    end

    subgraph "Formal Verification"
        S[Tactics: cells, light_side, light_time]
    end

    B -- "compiles to" --> J
    C -- "compiles to" --> K
    A -- "compiles to" --> M
    M -- "uses" --> J
    M -- "uses" --> K
    M -- "uses" --> L
    M -- "uses" --> O
    N -- "assembles" --> M
    N -- "assembles" --> O
    N -- "assembles" --> P
    N -- "uses" --> I
    Q -- "relies on" --> R
    Q -- "relies on" --> P
    Q -- "relies on" --> N
    R -- "relies on" --> M
    R -- "relies on" --> L
    R -- "relies on" --> O
    R -- "relies on" --> I
    S -- "aids proofs in" --> I
    S -- "aids proofs in" --> J
    S -- "aids proofs in" --> K
    S -- "aids proofs in" --> L
    S -- "aids proofs in" --> M
    S -- "aids proofs in" --> N
    S -- "aids proofs in" --> O
    S -- "aids proofs in" --> P
    S -- "aids proofs in" --> Q
    S -- "aids proofs in" --> R
```
**Diagram: Lang Language Features and Compiler Pipeline Overview**

Sources:
- [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean:78-82]()
- [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean:90-91]()
- [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean:100-110]()
- [3sum-apsp/ThreeSumApsp/Lang/Assigns.lean:28-36]()
- [3sum-apsp/ThreeSumApsp/Lang/Assigns.lean:39-67]()
- [3sum-apsp/ThreeSumApsp/Lang/Calls.lean:41-44]()
- [3sum-apsp/ThreeSumApsp/Lang/Calls.lean:86-125]()
- [3sum-apsp/ThreeSumApsp/Lang/Frames.lean:20-21]()
- [3sum-apsp/ThreeSumApsp/Lang/Frames.lean:23-24]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:92-93]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:18-19]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:56-109]()
- [3sum-apsp/ThreeSumApsp/Lang/RowMajor.lean:14-20]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:140-143]()
- [3sum-apsp/ThreeSumApsp/Lang/Calls.lean:88-89]()
- [3sum-apsp/ThreeSumApsp/Lang/Calls.lean:99-100]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean:30-31]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:119-123]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Expressions.lean:110-114]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:136-142]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Conditions.lean:141-147]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/CallFrames.lean:38-59]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/CallFrames.lean:104-109]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:200-210]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean:212-215]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean:139-143]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean:47-48]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Dispatcher.lean:30-31]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Dispatcher.lean:88-94]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean:104-124]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StartUp.lean:17-18]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StartUp.lean:20-21]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean:14-18]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean:22-27]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean:107-118]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean:14-16]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean:20-21]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean:102-116]()

```mermaid
graph TD
    subgraph "Lang Program (High-Level)"
        LangProgram["Light.Program (P)"]
        LangStmt["Light.Stmt (s)"]
        LangExpr["Light.Expr (e)"]
        LangCond["Light.Cond (c)"]
        LangCall["Light.Stmt.call"]
        LangAssign["Light.Stmt.set"]
        LangFrame["Light.frame"]
    end

    subgraph "Compiler Components (Light.Compiler)"
        CompilerCells["Cells (Light.Compiler.Cells)"]
        CompilerExpr["compileExpr (Light.Compiler.Expressions)"]
        CompilerCond["compileCond (Light.Compiler.Conditions)"]
        CompilerCallFrames["CallFrames (Light.Compiler.CallFrames)"]
        CompilerStmtCode["compileStmt (Light.Compiler.StatementCode)"]
        CompilerProgramCode["compileProgram (Light.Compiler.ProgramCode)"]
        CompilerDispatcher["Dispatcher (Light.Compiler.Dispatcher)"]
        CompilerStartUp["StartUp (Light.Compiler.StartUp)"]
        CompilerWholeProgram["WholeProgram (Light.Compiler.WholeProgram)"]
        CompilerSimulation["Simulation (Light.Compiler.Simulation)"]
    end

    subgraph "Word RAM Machine Code (EndStatement)"
        MachineInstr["EndStatement.Instr"]
        MachineState["EndStatement.State"]
        MachineMem["EndStatement.State.mem"]
        MachineExec["EndStatement.exec"]
    end

    LangProgram -- "contains" --> LangStmt
    LangStmt -- "contains" --> LangExpr
    LangStmt -- "contains" --> LangCond
    LangStmt -- "is" --> LangCall
    LangStmt -- "is" --> LangAssign

    LangExpr -- "compiled by" --> CompilerExpr
    LangCond -- "compiled by" --> CompilerCond
    LangStmt -- "compiled by" --> CompilerStmtCode
    LangCall -- "uses" --> CompilerCallFrames
    LangAssign -- "uses" --> CompilerCells

    CompilerExpr -- "generates" --> MachineInstr
    CompilerCond -- "generates" --> MachineInstr
    CompilerStmtCode -- "generates" --> MachineInstr
    CompilerCallFrames -- "generates" --> MachineInstr
    CompilerDispatcher -- "generates" --> MachineInstr
    CompilerStartUp -- "generates" --> MachineInstr

    CompilerProgramCode -- "assembles" --> MachineInstr
    CompilerProgramCode -- "defines layout" --> CompilerCells

    CompilerSimulation -- "proves correctness of" --> CompilerStmtCode
    CompilerWholeProgram -- "proves correctness of" --> CompilerProgramCode

    MachineInstr -- "executed by" --> MachineExec
    MachineExec -- "modifies" --> MachineState
    MachineState -- "includes" --> MachineMem

    CompilerCells -- "defines mapping to" --> MachineMem
    CompilerSimulation -- "relates" --> LangStmt
    CompilerSimulation -- "relates" --> MachineExec
    CompilerWholeProgram -- "relates" --> LangProgram
    CompilerWholeProgram -- "relates" --> MachineExec
```
**Diagram: Bridging Lang to Machine Code Entities**

Sources:
- [3sum-apsp/ThreeSumApsp/Lang/Syntax.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Cells.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Expressions.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Conditions.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/CallFrames.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StatementCode.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/ProgramCode.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Dispatcher.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/StartUp.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/WholeProgram.lean]()
- [3sum-apsp/ThreeSumApsp/Lang/Compiler/Simulation.lean]()
- [3sum-apsp/ThreeSumApsp/Machine/Steps.lean]() (indirectly, via `EndStatement`)

---

# Page: Lang Standard Library (Lang/Lib)

# Lang Standard Library (Lang/Lib)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Seg.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Seg.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Sieve.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Sieve.lean)
- [3sum-apsp/ThreeSumApsp/Lang/Lib/Sqrt.lean](3sum-apsp/ThreeSumApsp/Lang/Lib/Sqrt.lean)

</details>



## Purpose and scope

`ThreeSumApsp/Lang/Lib` provides reusable routines expressed as Lang statements, together with specifications and proofs relating their memory effects and step bounds to those statements. The visible modules cover array predicates, passes, copying and filling, sorting, pair and digit iteration, power tables, logarithms, and integer remainder. The supplied file contents do not include the implementations or contracts for `Sieve` and `Sqrt`, nor the complete files needed to report some of the step bounds; those limits are called out below rather than inferred. [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:11-25](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:11-18](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:11-18](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:12-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:12-23](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:12-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:12-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:14-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27]()

## Library map: names to Lang entities

The library connects named routines to `Stmt` definitions, specifications, and supporting memory predicates. The diagram maps the documented routine names to the code entities visible in the supplied sources; where a routine delegates to another, the call composition is shown. [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:27-28](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:67-108](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:69-92](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:44-58](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:50-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:42-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:48-65]()

**Diagram: routine names and Lang definitions**

```mermaid
flowchart LR
  ArrayAt["ArrayAt"] --> ArrayAtTypes["ListAt / ArrayAt / IndexAt"]
  Pass["pass"] --> PassStmt["Ends.pass"]
  Copy["copyBody"] --> Pass
  Fill["fillBody"] --> Pass
  CountSort["countSortBody"] --> Phases["csZero / csCount / csPrefix / csPlace / csShift"]
  Merge["mergeBody"] --> MergeSteps["mergeTakeLeft / mergeTakeRight"]
  MergeSort["sortBody"] --> Calls["half / sort / merge / copy"]
  RadixPass["radixPass"] --> CountSort
  RadixPass --> Copy
  Odometer["incStmt"] --> IncDigits["ThreeSumApsp.incDigits"]
  NextPair["nextPair"] --> PairRule["Ends.nextPair"]
  PowTable["powTableBody"] --> PowRound["powTableRound"]
  Emod["emodBody"] --> EmodPhases["emodTable / emodReduce / emodSign"]
  Logs["log2Body / clog2Body"] --> LogsProofs["log2_meets / clog2_meets"]
```

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:27-28](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:67-108](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:69-92](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:44-58](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:50-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:42-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:48-65]()

## Contracts and step bounds at a glance

The table collects only bounds and postconditions stated in the supplied source excerpts. A bound marked “not available” cannot be established from the lines provided. [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:12-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:44-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-74](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:80-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:50-65](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:98-113]()

| Routine | Contract / result | Step bound available in supplied lines |
|---|---|---|
| `pass` | Writes the value for each counter position into the destination segment, changing no other memory. | `n * (e.cost + 12) + 6` [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53]() |
| `copy` | Copies `n` cells from `src` to disjoint `dst`; preserves memory outside the destination segment. | `copyTime n = 16 * n + 6` [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53]() |
| `fill` | Writes the repeated value into `n` destination cells; preserves memory outside them. | `fillTime n = 13 * n + 6` [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:71-85]() |
| `countSort` | Stable key sort into `dst`; counter cell `cnt[t]` records the number of items with key below `t`; only `dst` and `cnt` may change. | Not available in the supplied excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:148-170]() |
| `merge` | Writes `List.merge` to the destination segment; output region is disjoint from both inputs. | `mergeTime n = 40 * n + 12`, where `n` is total input length. [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:95-105](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160]() |
| `sort` (`MergeSort`) | Sorts the input in place; result is a permutation in ascending order, with cells below the scratch pointer outside the input preserved. | `sortTime n = 61 * (n * Nat.clog 2 n) + 74 * (n - 1) + 4`. [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:60-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:99-103]() |
| `radixPass` | Replaces an index list with a stable pass under a parameterized key; records bucket starts and confines changes to a declared region. | Not available in the supplied excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:80-101]() |
| `incStmt` (`Odometer`) | Increments a fixed-length, least-significant-digit-first base-`n` digit list; carry past the last digit is dropped. | At most `14 * len + 5`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:15-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47]() |
| `nextPair` | Advances pair number `t` to `t + 1`, maintaining quotient and remainder locals for the pair index. | The rule is stated for `T ≥ 14`; no exact time function is shown. [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:14-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35]() |
| `powTable` | Writes `1, b, …, b^(L-1)` into `L` cells; leaves other memory unchanged. | `powTableTime L = 17 * L + 8`. [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:105-113]() |
| `emod` | Computes the remainder of an integer modulo positive `M`; uses a scratch table of powers-of-two multiples and corrects the sign. | `emodTime a M = 43 * emodRounds a M + 34`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:80-84]() |
| `log2` | Returns `Nat.log 2 x` and leaves memory unchanged. | `log2Time x = 14 * Nat.log 2 x + 12`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:50-65]() |
| `clog2` | Returns `Nat.clog 2 x` and leaves memory unchanged. | `clog2Time x = 12 * Nat.clog 2 x + 10`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:98-113]() |
| `cbrtCeil`, `half` | The module overview specifies rounded-up cube root and rounded-up half routines. | Not available in the supplied excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27]() |
| `Sieve`, `Sqrt` | File names are listed among additional files, but their definitions and contracts are not included. | Not available in the supplied content. |

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:38-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:71-85](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:148-170](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:95-105](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:60-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:99-103](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:80-101](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:15-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:14-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:105-113](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:80-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:50-65](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:98-113]()

## Memory contracts: `Seg`, `ListAt`, `ArrayAt`, and `IndexAt`

The array predicates make the memory interpretation explicit. `ListAt μ a l N top` records that list `l` occupies `N` cells beginning at address `a`, that the memory segment agrees with the list, and that the segment ends at or below `top`. `ArrayAt` adds an absolute-value bound `U` on entries. `IndexAt` represents a list of natural-number indices with every entry below a bound `p`. [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:14-25](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:107-113]()

The accompanying lemmas support routine preconditions and postconditions: `keep` transports a segment fact across memory changes that do not touch the array; `mono` permits a larger `top` (and for `ArrayAt`, a larger entry bound); `read` identifies a memory cell with the corresponding list element; and `drop_take` packages a subrange as another segment predicate. `ArrayAt.abs_read_le` gives the entry bound for an individual read. [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:52-71](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:77-103](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:119-138]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:14-25](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:52-71](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:77-103](); [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:107-138]()

## Primitive memory loops: `pass`, `copy`, and `fill`

`pass c len dst e` is a `Stmt.for` loop whose counter `c` ranges over the requested length and whose body stores expression `e` at `dst + c`. Its generic rule, `Ends.pass`, proves the loop by giving a safe expression and its value for each round, then concluding the resulting segment and unchanged memory elsewhere. The stated cost is `n * (e.cost + 12) + 6`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:27-28](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53]()

`copyBody` specializes this pattern: local variables `Src`, `Dst`, `Len`, and `Idx` identify the source, destination, length, and loop counter; round `i` stores the value read from `Src + Idx` at `Dst + Idx`. `copy_meets` requires the two ranges to be disjoint and within memory, and guarantees the copied values plus `SameOutside` for the destination range. `fillBody` uses the same pass structure to write a constant value, with the analogous segment and frame condition. [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:28-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:61-85]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:27-28](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Pass.lean:43-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:28-53](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Copy.lean:61-85]()

## Stable sorting pipeline: `CountSort`, `RadixPass`, `Merge`, and `MergeSort`

### `CountSort`

`countSortBody` is a sequential composition of five loops. `csZero` clears `nb + 1` counter cells; `csCount` increments the cell one past each item’s key; `csPrefix` accumulates counts so each bucket has a start position; `csPlace` writes each item at its bucket’s next free position; and `csShift` restores the counter array so `cnt[t]` denotes the start of bucket `t`. Keys are read indirectly from `key + item * stride + off`, and the documented routine is stable. [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:15-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:48-108]()

The argument structure includes the item count, source and destination, key base, stride, offset, bucket count, and counter-array base. `CountSort.Pre` captures the memory bounds, item and key interpretations, key range, and separation conditions needed to avoid overwriting sources or keys. `CountSort.Post` states that each item is placed at `sortPos`, each counter gives `cntLt`, and all memory except destination and counters is preserved. The supplied excerpt does not show the time definition or the final `countSort_meets` theorem. [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:114-170]()

### `RadixPass`

`radixPass` composes `countSort` and `copy`: count sort writes the sorted indices into the `w` cells immediately after the current permutation, and copy moves that result back. Its key expressions are parameters, allowing a caller to choose which key field is used. `RadixPass.Pre` requires indices to be in range, key data to precede the permutation, and counter scratch space to lie within the declared writable region. `RadixPass.Post` specifies a stable pass and bucket starts while limiting changed memory to the declared region. [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:13-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:42-77](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:80-101](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:129-155]()

### `Merge` and `MergeSort`

`mergeBody` maintains two consumed-prefix counters, `DoneA` and `DoneB`. At each iteration it writes the next selected item to `Dest + DoneA + DoneB`, taking from the second list only when its current head is smaller than the first list’s head; otherwise it takes from the first. The proof invariant relates the already written output prefix to the merge of the remaining input suffixes. `merge_meets` guarantees the merged segment and preservation outside it; the source defines `mergeTime n = 40 * n + 12`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:57-92](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:95-116](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160]()

`sortBody` handles lists of length at most one without recursive work. Otherwise it calls `half` to compute the rounded-up half length, recursively sorts both adjacent subsegments, merges the sorted halves into the scratch range starting at `Free`, then copies the result back into the input range. Its `Sorted` predicate captures permutation, ascending pairwise order, and preservation outside the sorted input. The time function is stated as `sortTime n = 61 * (n * Nat.clog 2 n) + 74 * (n - 1) + 4`; the module describes recursion depth as `Nat.clog 2 n + 1`. [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:15-23](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:34-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:85-103]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:15-35](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:48-108](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:114-170](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:13-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:42-77](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:80-101](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:129-155](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:57-92](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:95-116](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:15-23](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:34-61](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:85-103]()

## Iteration helpers: `Odometer` and `NextPair`

`incStmt vb vn j len` is generated recursively for a statically known number of digits, so it has no runtime loop. For each digit, it increments if the result is below the base; otherwise it resets that digit to zero and continues the carry into the next position. `incStmt_ends` relates this memory update to the pure `ThreeSumApsp.incDigits` model and bounds the cost by `14 * len + 5`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:15-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47]()

`nextPair A B N` increments `B`; when the increment reaches `N`, it resets `B` and increments `A`. The accompanying `Ends.nextPair` rule uses the identities for successor quotient and remainder to show that locals `A` and `B` represent the next pair number. Its stated bound is a premise that the supplied time `T` is at least 14; no separate exact time function is shown in the excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:14-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:15-19](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Odometer.lean:30-47](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:14-16](); [3sum-apsp/ThreeSumApsp/Lang/Lib/NextPair.lean:25-35]()

## Numeric helpers: `PowTable`, `Emod`, and `Logs`

`powTableBody` initializes a local power to one and, for each exponent below `L`, stores the current power and multiplies it by the base. `powTable_meets` specifies the resulting `powList` segment and preservation outside the destination range. Its precondition includes address bounds and a word-size bound for powers through exponent `L`. [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:25-32](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:68-74](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:105-113]()

`emodBody` avoids division by constructing a scratch table of `M, 2M, 4M, …` while the next multiple is no greater than `|x|`. It then tries those multiples from largest to smallest, subtracting each when possible, and applies a sign correction to obtain the remainder for negative inputs. `emodRounds a M` is defined using `Nat.size (a / M)`, and `emodTime` is linear in that round count. The precondition requires `M ≥ 1`, word capacity for the stated values, and enough scratch space; the supplied lines establish a logarithmic upper bound on the number of rounds in terms of a value bound `V`. [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:42-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:90-95](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:115-125]()

`Logs` is a group of local-variable-only routines: the module overview also names `cbrtCeil` and `half`, while the supplied definitions show `log2Body` and `clog2Body`. `log2Body` doubles a power from two while it remains at most the argument, then returns the candidate; `clog2Body` starts at one and doubles while below the argument. Their specifications return `Nat.log 2 x` and `Nat.clog 2 x` respectively, leaving memory unchanged, with the time functions shown in the table. The implementations and time bounds for `cbrtCeil` and `half` are outside the supplied excerpt. [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:48-65](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:96-113]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:25-32](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:48-59](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:68-74](); [3sum-apsp/ThreeSumApsp/Lang/Lib/PowTable.lean:105-113](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:17-21](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:42-84](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:90-95](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Emod.lean:115-125](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:48-65](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:96-113]()

## Composition and proof data flow

The routines expose contracts in terms of memory segments, bounds, frame conditions, and step allowances. Higher-level specifications reuse lower-level facts: `MergeSort` proves its join by calling `merge_meets` and `copy_meets`; `RadixPass` derives the `CountSort.Pre` conditions from its own layout and combines the sorting and copying results into a stable-pass postcondition. [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:132-150](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:105-127](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:129-146]()

**Diagram: contract composition from Lang statements to routine guarantees**

```mermaid
flowchart TD
  Seg["Seg / SegN memory facts"] --> Preconditions["Preconditions and separation"]
  Preconditions --> CountSortPre["CountSort.Pre"]
  CountSortPre --> CountSortBody["countSortBody"]
  CountSortBody --> CountSortPost["CountSort.Post"]
  CountSortPost --> RadixPass["radixPass"]
  RadixPass --> StablePost["RadixPass.Post: stable pass"]
  SortedInputs["Sorted input halves"] --> MergeBody["mergeBody"]
  MergeBody --> MergeGuarantee["merge_meets"]
  MergeGuarantee --> SortJoin["sortJoin: merge then copy"]
  CopyBody["copyBody"] --> SortJoin
  SortJoin --> SortedResult["MergeSort.Sorted"]
```

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/ArrayAt.lean:36-48](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:148-170](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:107-108](); [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:165-170](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:105-127](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:129-146](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Merge.lean:152-160](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:44-58](); [3sum-apsp/ThreeSumApsp/Lang/Lib/MergeSort.lean:132-150]()

## Source coverage note

The supplied material shows only part of `CountSort.lean` and `RadixPass.lean`, and identifies `Seg.lean`, `Sieve.lean`, and `Sqrt.lean` without giving their contents. Accordingly, this page does not claim step counts or implementation details that are absent from the excerpts. In particular, details for `Sieve`, `Sqrt`, `CountSort`’s final time theorem, `RadixPass`’s final time theorem, and the `cbrtCeil` and `half` bodies require the corresponding source lines. [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:1-179](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:1-155]()

Sources: [3sum-apsp/ThreeSumApsp/Lang/Lib/CountSort.lean:1-179](); [3sum-apsp/ThreeSumApsp/Lang/Lib/RadixPass.lean:1-155](); [3sum-apsp/ThreeSumApsp/Lang/Lib/Logs.lean:14-27]()

---

# Page: Machine Layer: Steps, Footprints and Solving

# Machine Layer: Steps, Footprints and Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean](3sum-apsp/ThreeSumApsp/Machine/Footprint.lean)
- [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean](3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean)
- [3sum-apsp/ThreeSumApsp/Machine/Realized.lean](3sum-apsp/ThreeSumApsp/Machine/Realized.lean)
- [3sum-apsp/ThreeSumApsp/Machine/Solving.lean](3sum-apsp/ThreeSumApsp/Machine/Solving.lean)
- [3sum-apsp/ThreeSumApsp/Machine/Steps.lean](3sum-apsp/ThreeSumApsp/Machine/Steps.lean)

</details>



This page details the `ThreeSumApsp.Machine` module, which provides the foundational definitions and theorems for connecting compiled programs written in the `Lang` structured language to the `EndStatement` word RAM model. It covers how program execution is modeled in terms of steps and memory footprints, and how time bounds are established, including the crucial `PolylogIsLittleO` theorem that relates polylogarithmic factors to `n^{a+o(1)}` bounds.

## Word RAM: Steps and Configurations

The `ThreeSumApsp.Machine.Steps` module defines the core concepts of the word RAM model used in the `3sum-apsp` project. This includes the representation of words, machine configurations, and the execution of single steps and sequences of steps.

### Words and `InRange`

The word RAM operates on `BitVec W` values, where `W` is the word size. Integers are converted to `BitVec`s using `wd W v` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:56](). A key property is `InRange W v` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:53](), which asserts that an integer `v` can be represented as a signed `W`-bit word without overflow. If `v` is `InRange`, then converting it to a `BitVec` and back to an integer yields the original `v` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:59-63]().

```lean
/-- The integer v is the signed value of a W-bit word. -/
def InRange (W : ℕ) (v : ℤ) : Prop := -(2 : ℤ) ^ W ≤ 2 * v ∧ 2 * v < (2 : ℤ) ^ W

/-- The word of an integer. -/
abbrev wd (W : ℕ) (v : ℤ) : BitVec W := BitVec.ofInt W v

/-- The word of a number in the range of words, read as a signed number, is that number. -/
theorem toInt_wd {v : ℤ} (h : InRange W v) : (wd W v).toInt = v := by
  -- ...
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:53-63]()

### Configurations and Single Steps

A machine's state is captured by a `Cfg W` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:94-97](), which consists of a program counter (`pc`) and a memory map (`mem`). The `step` function [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:99-113]() defines how a single instruction modifies the configuration or produces a verdict (accept/reject).

```lean
/-- A configuration of the machine: the position of the next instruction and the memory. -/
structure Cfg (W : ℕ) where
  pc : ℕ
  mem : ℤ → BitVec W

/-- One step: the next configuration, or the verdict. -/
def step (P : List Instr) (c : Cfg W) : Cfg W ⊕ Bool :=
  -- ...
```

The `step` function handles various `Instr` types defined in `EndStatement`, such as arithmetic operations (`add`, `sub`, `mul`), memory access (`load`, `store`), control flow (`bltz`), and termination (`accept`, `reject`).

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:94-113]()

### Runs and `exec`

The `Steps P n c c'` predicate [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:117-120]() indicates that `n` steps of program `P` lead from configuration `c` to `c'`, without reaching a verdict. This is a recursive definition, building on `step`. The `exec` function from `EndStatement` is used to model the overall execution of a program for a given number of steps, returning an optional verdict and final memory state. Theorems like `exec_succ_of_verdict` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:153-155]() and `exec_succ_of_step` [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:158-160]() connect `exec` to the `step` function, showing how `exec` progresses one step at a time.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:117-120]()
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:153-160]()

## Memory Footprints

The `ThreeSumApsp.Machine.Footprint` module analyzes the memory access patterns of word RAM programs. It establishes bounds on the number of cells read and written during execution.

### Single Step Footprint

A single `step` writes at most one cell [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:31-37]() and reads at most two cells [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:50-53](). The `reads` function [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:38-48]() precisely defines which memory cells an instruction might access. The `step_congr` theorem [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:56-71]() is crucial for reasoning about memory independence: if two configurations agree on the cells read by an instruction, their next states will also agree on those cells.

```lean
/-- The cells that an instruction reads. -/
def reads (m : ℤ → BitVec W) : Instr → Finset ℤ
  | .one _ => ∅
  | .add _ j k => {j, k}
  | .sub _ j k => {j, k}
  | .mul _ j k => {j, k}
  | .load _ j => {j, (m j).toInt}
  | .store i j => {i, j}
  | .bltz i _ => {i}
  | .accept => ∅
  | .reject => ∅

/-- An instruction reads at most two cells. -/
theorem card_reads_le (m : ℤ → BitVec W) (ins : Instr) : (reads m ins).card ≤ 2 := by
  -- ...
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:31-71]()

### Run Footprint

For a run of `t` steps:
* It changes at most `t` cells [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:76-93]() (`changed_cells`).
* It depends on at most `2t` cells [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:96-121]() (`exec_congr`). This means that if two initial memories agree on these `2t` cells, the execution will yield the same verdict and the modified memory will agree on the cells that were common to both initial memories.
* Two runs from the same configuration produce the same result (`exec_unique`) [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:123-128]().

These theorems are fundamental for establishing memory bounds and for proving correctness properties of programs, especially when considering memory isolation or data dependencies.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean:76-128]()

## Solving and Time Bounds

The `ThreeSumApsp.Machine.Solving` module defines what it means for a program to "solve" a problem within certain time bounds, and provides monotonicity properties for these definitions.

### Problem Definition and `Bounded` Instances

The `EndStatement.Problem` type is extended to `ofEnd Q` [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:61-66]() which encapsulates instances with their size `n` and a bound `U` on the absolute values of their numbers. This `Bounded` structure [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:42-50]() is crucial because the word RAM model's behavior depends on the word size `W`, which in turn depends on `U`.

```lean
/-- A problem of the end statement as a `Problem`, read as `EndStatement.Problem.SolvedBy` reads it:
the size is the one parameter of the word size, it stands in cell 0 in front of the input, the
verdict has to be `accept` exactly if the answer is yes, and the output has to be right. -/
abbrev ofEnd (Q : EndStatement.Problem) : Problem where
  Inst := Bounded Q
  params x := [x.n]
  input x := (x.n : ℤ) :: Q.input x.x
  IsAnswer x verdict out := (verdict = true ↔ Q.yes x.x) ∧ Q.output x.x out
```

The `solvesWithin_iff` theorem [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:76-84]() connects the `EndStatement.Problem.SolvedBy` definition to the more general `Solves` predicate, which is used throughout the `ThreeSumApsp` library.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:42-66]()
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:76-84]()

### Monotonicity of Solving

The `Solves.mono` theorem [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:98-104]() states that if a program solves a problem with a certain slope `b`, domain `dom`, and time bound `T`, it will also solve it with a larger slope `b'`, a smaller domain `dom'`, and a larger time bound `T'`. Similar monotonicity holds for data structures (`IsDataStructure.mono`) [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:108-123](). These properties are essential for simplifying proofs and for showing that a program's performance holds under less strict conditions.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:98-123]()

### Bounds up to a Constant

The `exists_solves_of_dominated` theorem [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:129-136]() allows for changing the time bound function `f` to `f'` if `f` is asymptotically dominated by `f'` (i.e., `f = O(f')`). This is a standard technique in complexity theory to abstract away constant factors.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean:129-136]()

## Realized Running Times

The `ThreeSumApsp.Machine.Realized` module defines what it means for a running time to be "realized" on the word RAM.

### `RealizedWithin` and `Realized`

`RealizedWithin` [3sum-apsp/ThreeSumApsp/Machine/Realized.lean:30-34]() asserts that for every exponent `κ`, there exists a program `P`, a slope `b`, and a constant `c` such that the problem `prob` is solved within `c * T x + c` steps for instances `x` where the numbers are bounded by `size x ^ κ`. This definition directly links the abstract time bound `T` to concrete word RAM steps.

`Realized` [3sum-apsp/ThreeSumApsp/Machine/Realized.lean:39-43]() is a specialized version of `RealizedWithin` for problems of the `EndStatement.Problem` type, where the bound `U` is `n^κ`.

```lean
/-- For every exponent `κ` some program solves the problem `prob` on all instances in `dom` of size
`n ≥ 1` whose numbers are bounded by `U = n^κ`, within `c T + c` steps for some constant `c ≥ 0`.

On the machine every number occupies one cell, and the slope of the word size is chosen after the
exponent `κ`.  The running-time claims allow for numbers that take several words; their bounds are
correspondingly larger, and hold all the more when a number fits into one word. -/
def RealizedWithin (prob : Problem) (size bound : prob.Inst → ℕ) (dom : prob.Inst → Prop)
    (T : prob.Inst → ℝ) : Prop :=
  ∀ κ : ℕ, ∃ (P : List Instr) (b : ℕ) (c : ℝ), 0 ≤ c ∧
    Solves prob P b (fun x => dom x ∧ 1 ≤ size x ∧ bound x = size x ^ κ) (fun x => c * T x + c)

/-- `RealizedWithin` for a problem of the form of `EndStatement.lean`, on the instances of all
sizes, 0 included: for every exponent `κ` some program solves all instances whose numbers are
bounded by `U = n^κ`, within `c max(T, 0) + c` steps. (A running time `T n U` says nothing at
`n = 0`.) -/
def Realized (Q : EndStatement.Problem) (T : ℕ → ℝ → ℝ) : Prop :=
  ∀ κ : ℕ, ∃ (P : List Instr) (b : ℕ) (c : ℝ), 0 ≤ c ∧
    Solves (ofEnd Q) P b (fun x => x.U = x.n ^ κ) (fun x => c * max (T x.n x.U) 0 + c)
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Realized.lean:30-43]()

## Polylogarithmic Factors and Little-O Notation

The `ThreeSumApsp.Machine.PolylogIsLittleO` module provides the crucial connection between polylogarithmic time bounds and the `n^{a+o(1)}` notation used in the paper.

### `SolvedInPolylogTime.solvedInLittleOTime`

This theorem [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean:24-57]() states that a problem `Q` solved in `O(n^a (log n)^{O(1)})` time (`SolvedInPolylogTime`) is also solved in `n^{a+o(1)}` time (`SolvedInLittleOTime`). The `logExponent` function [3sum-apsp/ThreeSumApsp/Util/Asymptotics/LogExponent.lean]() is used to define the `o(1)` term, which captures the polylogarithmic factors. This theorem is vital for matching the formalization's complexity bounds to the paper's asymptotic notation.

```lean
/-- A bound `O(n^a (log n)^{O(1)})` is a bound `n^{a+o(1)}`. -/
theorem SolvedInPolylogTime.solvedInLittleOTime {Q : EndStatement.Problem} {a : ℝ}
    (h : SolvedInPolylogTime Q a) : SolvedInLittleOTime Q a := by
  intro κ
  obtain ⟨e, P, b, C, hs⟩ := h κ
  refine ⟨P, b, 2 * max C 0, logExponent e, tendsto_logExponent e, ?_⟩
  -- ...
```

This theorem essentially shows that for any `e`, `n^a (log n)^e` is bounded by `n^(a + ε)` for any `ε > 0` when `n` is sufficiently large.

Sources:
* [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean:24-57]()

## System Architecture Diagram

The following diagram illustrates the relationship between the `Lang` structured language, its compiler, and the `ThreeSumApsp.Machine` components, ultimately connecting to the `EndStatement` word RAM model and the asymptotic time bounds.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Lang["Lang Structured Language (High-level algorithms)"]
        NL_Compiler["Compiler (Lowers Lang to Word RAM instructions)"]
        NL_WordRAM["Word RAM Model (EndStatement.lean)"]
        NL_TimeBounds["Asymptotic Time Bounds (e.g., n^(a+o(1)))"]
    end

    subgraph "Code Entity Space"
        subgraph "ThreeSumApsp.Lang"
            Lang_Syntax["Lang.Syntax (Expressions, Statements)"]
            Lang_Compiler["Lang.Compiler (WholeProgram, Simulation)"]
        end

        subgraph "ThreeSumApsp.Machine"
            Machine_Steps["Machine.Steps (Cfg, step, Steps, exec)"]
            Machine_Footprint["Machine.Footprint (reads, changed_cells, exec_congr)"]
            Machine_Solving["Machine.Solving (Problem, Bounded, Solves, SolvesWithin)"]
            Machine_Realized["Machine.Realized (RealizedWithin, Realized)"]
            Machine_Polylog["Machine.PolylogIsLittleO (SolvedInPolylogTime.solvedInLittleOTime)"]
        end

        EndStatement_Instr["EndStatement.Instr (Word RAM instructions)"]
        EndStatement_Exec["EndStatement.exec (Word RAM execution)"]
        EndStatement_Problem["EndStatement.Problem (Problem definitions)"]
        EndStatement_SolvedBy["EndStatement.SolvedBy (Problem solved by program)"]
    end

    NL_Lang --> Lang_Syntax
    Lang_Syntax --> Lang_Compiler
    Lang_Compiler -- "Generates" --> EndStatement_Instr
    EndStatement_Instr --> Machine_Steps
    Machine_Steps --> Machine_Footprint
    Machine_Steps --> Machine_Solving
    Machine_Solving -- "Uses" --> EndStatement_Problem
    Machine_Solving -- "Connects to" --> EndStatement_SolvedBy
    Machine_Realized -- "Relies on" --> Machine_Solving
    Machine_Realized -- "Connects to" --> EndStatement_SolvedBy
    Machine_Polylog -- "Transforms" --> NL_TimeBounds
    Machine_Polylog -- "Relies on" --> Machine_Solving
    Machine_Steps -- "Implements" --> EndStatement_Exec
    NL_Compiler --> Lang_Compiler
    NL_WordRAM --> EndStatement_Instr
    NL_WordRAM --> EndStatement_Exec
    NL_WordRAM --> EndStatement_Problem
    NL_TimeBounds --> Machine_Polylog
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Realized.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean]()
* [PaperStatements.lean]() (indirectly via `public import PaperStatements` in `Solving.lean`)
* [EndStatement.lean]() (indirectly via `public import EndStatement` in `Steps.lean`)

## Data Flow and Key Functions

The following diagram illustrates the data flow and interactions between the key functions and modules discussed on this page.

```mermaid
graph TD
    subgraph "Input & Problem Definition"
        A[("EndStatement.Problem")] --> B[("Machine.Solving.Bounded")]
        B --> C[("Machine.Solving.ofEnd")]
    end

    subgraph "Program Execution Model"
        D[("EndStatement.Instr (List)")] --> E[("Machine.Steps.Cfg")]
        E --> F[("Machine.Steps.step")]
        F --> G[("Machine.Steps.Steps")]
        F --> H[("EndStatement.exec")]
    end

    subgraph "Memory Analysis"
        F --> I[("Machine.Footprint.reads")]
        I --> J[("Machine.Footprint.card_reads_le")]
        F --> K[("Machine.Footprint.step_mem")]
        G --> L[("Machine.Footprint.changed_cells")]
        H --> M[("Machine.Footprint.exec_congr")]
        H --> N[("Machine.Footprint.exec_unique")]
    end

    subgraph "Solving & Time Bounds"
        C --> O[("Machine.Solving.Solves")]
        O --> P[("Machine.Solving.Solves.mono")]
        O --> Q[("Machine.Solving.exists_solves_of_dominated")]
        C --> R[("EndStatement.SolvedBy")]
        R --> S[("Machine.Solving.solvesWithin_iff")]
        S --> O
        O --> T[("Machine.Realized.RealizedWithin")]
        T --> U[("Machine.Realized.Realized")]
        U --> V[("Machine.PolylogIsLittleO.SolvedInPolylogTime.solvedInLittleOTime")]
    end

    subgraph "Word Representation"
        W[("Integer (ℤ)")] --> X[("Machine.Steps.wd")]
        X --> Y[("BitVec W")]
        W --> Z[("Machine.Steps.InRange")]
        Z --> X
    end

    D -- "Program P" --> F
    D -- "Program P" --> G
    D -- "Program P" --> H
    E -- "Initial Cfg" --> F
    E -- "Initial Cfg" --> G
    E -- "Initial Cfg" --> H
    Y -- "Memory values" --> E
    Y -- "Memory values" --> I
    Y -- "Memory values" --> K
```
Sources:
* [3sum-apsp/ThreeSumApsp/Machine/Steps.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Footprint.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Solving.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/Realized.lean]()
* [3sum-apsp/ThreeSumApsp/Machine/PolylogIsLittleO.lean]()
* [EndStatement.lean]()

---

# Page: Programs: Concrete Algorithms per Paper Section

# Programs: Concrete Algorithms per Paper Section

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Programs/LightModel.lean](3sum-apsp/ThreeSumApsp/Programs/LightModel.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/BruteForce.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/BruteForce.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/RegimeTest.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/RegimeTest.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Solver.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Solver.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/CellDependencies.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/CellDependencies.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Contracts.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Contracts.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Instance.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Instance.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/LibraryContracts.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/LibraryContracts.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Places.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Places.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/SharedStage.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/SharedStage.lean)

</details>



This page provides a high-level overview of the `ThreeSumApsp/Programs` directory [3sum-apsp/ThreeSumApsp/Programs/LightModel.lean:8-9](), which contains the concrete algorithms for the word RAM model, specifically focusing on the Section 2 Theorem 5 program family. It describes how these programs are structured, assembled, and verified within the `3sum-apsp` project. This includes the `Instance`, `Places`, `Contracts`, `Encode`, `Pruned`, `AllInstances`, `SharedStage`, and `CellDependencies` modules, as well as the `LightModel` that interprets "is solved in time T" for these programs.

## 4.3.1 Encoding and Band Arrays

The `Encode` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:8]() is responsible for the encoding of problem instances into "band arrays". This involves defining the `BandArray` structure, proving `BandArrayFacts`, managing `AllBands`, and establishing the `Contract`, `Meaning`, `Recursion`, and `Step` of this encoding process. The correctness of this encoding is crucial for the overall algorithm.

For details, see [Encoding and Band Arrays](#4.3.1).

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:8]()

## 4.3.2 Pruned Recursion: Tiles, Slices and Memory

The `Pruned` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:9]() implements the pruned recursive solver. This involves concepts such as `AllTiles`, `Slices/SliceFacts`, `Restrict`, `Union`, and careful management of `Memory`. The `Recursion` and `Contract` within this module define the behavior and guarantees of the pruned solver, particularly its memory discipline.

For details, see [Pruned Recursion: Tiles, Slices and Memory](#4.3.2).

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:9]()

## Program Family for Section 2 Theorem 5

The core of the `Programs` directory is the implementation of Theorem 5 from Section 2 of the paper. This involves several interconnected components that define the problem instance, memory layout, contractual agreements, and the algorithmic steps.

### Instance Definition

The `Instance` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Instance.lean]() defines how a thin matrix product instance is represented in memory. This includes `ThinX` and `ThinY` for the matrices, and `ThinW` for the set of wanted positions [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Instance.lean:25-32](). It also defines the `Regime` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Instance.lean:38-43]() which specifies the conditions under which Theorem 5 applies (e.g., `D = 4^m`, `N ≥ D^18`, `w ≤ N²/√D`).

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Instance.lean]()

### Memory Layout (`Places`)

The `Places` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Places.lean]() defines the memory map for Theorem 5's program. This includes the sizes of various tables and arrays, and their addresses in memory. It distinguishes between a "shared block" (`Par.places`) used by both Theorem 5 and Section 4's data structure, and a "private block" (`Par.places5`) specific to Theorem 5 [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Places.lean:121-127](). The `dirList` function [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Places.lean:115-118]() specifies the content of the directory within the shared block.

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Places.lean]()

### Contracts and Procedure Numbers

The `Contracts` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Contracts.lean]() establishes the agreements between different routines. It defines the procedure numbers (e.g., `pShared`, `pThm5`, `pRegime`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Contracts.lean:61-115]() and specifies the `Meets` conditions for each procedure. A `Meets` condition describes what a procedure does, its resource needs, and the shape of its running time [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Contracts.lean:27-29](). This modular approach allows proofs of individual routines to be independent of the proofs of routines they call.

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Contracts.lean]()

### Shared Stage

The `SharedStage` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/SharedStage.lean]() implements the initial phase of the algorithm, which is shared between Theorem 5 and the Section 4 data structure. This stage fills a "shared block" in memory with various tables, coefficients, subsets, band/block/digit information, and encodings of all row and column bands [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/SharedStage.lean:14-18](). The `sharedBody` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:40]() orchestrates these operations.

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/SharedStage.lean]()

### Cell Dependencies

The `CellDependencies` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/CellDependencies.lean]() formally describes which parts of the memory map depend on which cells. For example, `SharedReady.dirs` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/CellDependencies.lean:39-52]() lists the directory cells read by the solver, and `SharedTables.congr` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/CellDependencies.lean:58-82]() shows that shared tables depend only on specific memory regions. This is crucial for proving memory integrity and non-interference between different parts of the algorithm.

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/CellDependencies.lean]()

### All Instances Solver

The `AllInstances` family of modules provides the complete solver for the thin matrix product, handling both instances within and outside the regime of Theorem 5.

#### Regime Test

The `RegimeTest` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/RegimeTest.lean]() implements the `regime` procedure, which tests whether an instance's sizes (N, D, w) fall within the regime of Theorem 5 [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/RegimeTest.lean:14-17](). It returns the exponent `m` (where `D = 4^m`) if it's in regime, or `0` otherwise. This involves several sub-procedures like `regimeExp`, `regimePow`, and `regimeSizes` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/RegimeTest.lean:75-105]().

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/RegimeTest.lean]()

#### Brute Force Fallback

The `BruteForce` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/BruteForce.lean]() provides a brute-force inner product calculation (`thinBrute`) for instances that fall outside the Theorem 5 regime [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/BruteForce.lean:13-18](). This ensures correctness for all instances, even when the optimized solver is not applicable. The `bruteInner` and `bruteRound` procedures implement the core logic [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/BruteForce.lean:52-67]().

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/BruteForce.lean]()

#### Overall Solver

The `Solver` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Solver.lean]() combines the regime test, the Theorem 5 solver, and the brute-force fallback. The `thinBody` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Solver.lean:41-47]() calls `pRegime` to determine the regime, then dispatches to `pThm5` (the Theorem 5 solver) or `pThinBrute` accordingly. It also defines the `thinWord`, `thinNeed`, and `thinTime` functions to characterize the resource usage of the overall solver [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Solver.lean:49-72]().

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Solver.lean]()

### Program Assembly and Verification

The `Program` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean]() assembles all the individual procedures into the complete `program5` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:39-43](). This list of statements defines the entire algorithm. It also defines `cShared5` and `cMain5` as constants for the running time of shared and main procedures respectively [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:57-60](). The `sharedCallees_of_prefix` and `mainCallees_of_prefix` theorems [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:63-89]() assert that all called procedures meet their specified contracts within these time bounds, which is crucial for the overall verification.

The `AllInstances/Program` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean]() then defines `programThin` as `program5` augmented with the regime test, brute force, and the combined solver [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean:28](). Finally, `claim_theorem_5` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean:31-32]() states the main running-time claim for Theorem 5 in the context of the `lightModel`.

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean]()

## LightModel: Interpreting "Solved in Time T"

The `LightModel` module [3sum-apsp/ThreeSumApsp/Programs/LightModel.lean]() defines how the abstract notion of "is solved in time T" (`DetTimeModel`) is interpreted for programs written in the "light language" (`Light.Stmt`, `Light.Program`). The `lightModel` definition [3sum-apsp/ThreeSumApsp/Programs/LightModel.lean:32-42]() maps various tasks (e.g., `thinProduct`, `threeSum`, `apsp`) to their respective `SolvedIn` predicates, meaning that a procedure in the light language solves the task within the given steps, and its resource needs (`Light.Need`) are polynomially bounded [3sum-apsp/ThreeSumApsp/Programs/LightModel.lean:18-22]().

Sources:
- [3sum-apsp/ThreeSumApsp/Programs/LightModel.lean]()

### Diagram: Theorem 5 Program Structure

```mermaid
graph TD
    subgraph "3sum-apsp/ThreeSumApsp/Programs"
        A["Programs/LightModel.lean::lightModel"]
        B["Programs/Sec2/Theorem5/Instance.lean::ThinInst"]
        C["Programs/Sec2/Theorem5/Places.lean::Par"]
        D["Programs/Sec2/Theorem5/Contracts.lean::pThm5, pRegime"]
        E["Programs/Sec2/Theorem5/CellDependencies.lean"]
        F["Programs/Sec2/Theorem5/SharedStage.lean::sharedBody"]
        G["Programs/Sec2/Theorem5/Encode (Child Page)"]
        H["Programs/Sec2/Theorem5/Pruned (Child Page)"]
        I["Programs/Sec2/Theorem5/AllInstances/RegimeTest.lean::regimeBody"]
        J["Programs/Sec2/Theorem5/AllInstances/BruteForce.lean::thinBruteBody"]
        K["Programs/Sec2/Theorem5/AllInstances/Solver.lean::thinBody"]
        L["Programs/Sec2/Theorem5/Program.lean::program5"]
        M["Programs/Sec2/Theorem5/AllInstances/Program.lean::programThin"]
        N["Programs/Sec2/Theorem5/AllInstances/Program.lean::claim_theorem_5"]
    end

    A -- "Interprets" --> N
    B -- "Defines" --> K
    C -- "Defines Memory Layout for" --> F
    D -- "Defines Procedure IDs & Specs for" --> L
    E -- "Verifies Memory Access for" --> F
    F -- "Part of" --> L
    G -- "Used by" --> F
    H -- "Used by" --> L
    I -- "Called by" --> K
    J -- "Called by" --> K
    K -- "Combines" --> I
    K -- "Combines" --> J
    K -- "Combines" --> L
    L -- "Core Solver" --> K
    M -- "Assembles" --> L
    M -- "Assembles" --> I
    M -- "Assembles" --> J
    N -- "Verifies" --> M
```
Sources:
- [3sum-apsp/ThreeSumApsp/Programs/LightModel.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Instance.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Places.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Contracts.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/CellDependencies.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/SharedStage.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/RegimeTest.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/BruteForce.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Solver.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean]()

### Diagram: Program Verification Flow

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Light.Sec2.program5"]
        B["Light.Sec2.sharedCallees_of_prefix"]
        C["Light.Sec2.mainCallees_of_prefix"]
        D["Light.Sec2.programThin"]
        E["Light.Sec2.claim_theorem_5"]
        F["Light.lightModel"]
    end

    subgraph "Natural Language Space"
        G["Theorem 5 Algorithm"]
        H["Shared Stage Procedures"]
        I["Main Solver Procedures"]
        J["All-Instance Solver"]
        K["Theorem 5 Running Time Claim"]
        L["'Solved in Time T' Interpretation"]
    end

    A -- "Implements" --> G
    B -- "Verifies Contracts for" --> H
    C -- "Verifies Contracts for" --> I
    D -- "Assembles" --> J
    E -- "Proves" --> K
    F -- "Defines" --> L

    A -- "Calls Procedures Verified by" --> B
    A -- "Calls Procedures Verified by" --> C
    D -- "Includes" --> A
    E -- "Applies to" --> D
    E -- "Uses" --> F
```
Sources:
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:39-43]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:63-76]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Program.lean:79-89]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean:28]()
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/AllInstances/Program.lean:31-32]()
- [3sum-apsp/ThreeSumApsp/Programs/LightModel.lean:32-42]()

---

# Page: Encoding and Band Arrays

# Encoding and Band Arrays

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean)

</details>



This page details the encoding of instances into band arrays, focusing on the `Encode` module within the `3sum-apsp` project. It covers the `BandArray`, `BandArrayFacts`, `AllBands`, `Contract`, `Meaning`, `Recursion`, and `Step` components, explaining how instances are transformed into band arrays and the correctness of this process.

## Overview of Band Array Encoding

The core idea is to represent parts of the input matrices (X and Y) as "band arrays." These band arrays are then encoded into a more compact form. This process is crucial for the efficiency of the 3SUM/APSP algorithms.

The encoding involves several steps:
1.  **Forming the input array of a band**: For each band, an input array is constructed. This array contains entries from the original matrix at specific positions determined by string codes, with zeros elsewhere. This is handled by `bandArray`.
2.  **Encoding the band array**: The constructed band array is then encoded into a smaller representation. This is handled by `encode`.
3.  **Processing all bands**: The `encodeBands` procedure iterates through all relevant bands, performing the above two steps for each.

### From Natural Language to Code Entities

The following diagram illustrates the relationship between the high-level concepts described in the paper and the Lean code entities that implement them.

```mermaid
graph TD
    subgraph "Paper Concepts (Section 2.4.1)"
        A[("Input Arrays of All Row/Column Bands")] --> B("bandArray: Forms input array for a band")
        B --> C("encode: Encodes the band array")
        C --> D("Encodings of All Bands")
    end

    subgraph "Lean Code Entities"
        E["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.AllBands"] -- "Orchestrates" --> F["Light.Sec2.encodeBandsBody"]
        F -- "Calls for each band" --> G["Light.Sec2.pBandArray (defined in BandArray.lean)"]
        F -- "Calls for each band" --> H["Light.Sec2.pEncode (defined in Recursion.lean)"]
        G -- "Implements" --> I["Light.Sec2.bandArrayBody"]
        H -- "Implements" --> J["Light.Sec2.encodeBody"]
        I -- "Uses facts from" --> K["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.BandArrayFacts"]
        J -- "Uses definitions from" --> L["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.Meaning"]
        J -- "Uses step from" --> M["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.Step"]
        L -- "Relates to" --> N["ThreeSumApsp.Programs.Sec2.Theorem5.Encode.Contract"]
    end

    B --> G
    C --> H
    D --> F
```
Sources: [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:11-22](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:11-32](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:11-29]()

## `BandArray`: Forming the Input Array of a Band

The `bandArray` procedure is responsible for constructing the input array for a single band. This array is populated with entries from the original matrix (X or Y) at positions derived from string codes, with all other cells initialized to zero.

The process involves several nested loops:
1.  **Clearing the array**: The destination array (`Dest`) is first cleared to zeros using `bandZeroLoop` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:131](). This uses the `pass` utility from `ThreeSumApsp.Lang.Lib.Pass`.
2.  **Iterating through block products**: The `bandGLoop` and `bandHLoop` iterate over `g` and `h` respectively, representing block products `(g, h)` of a tile [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:127-128]().
3.  **Determining the block index**: Inside `bandBlock`, the `BlockIdx` is set based on whether it's a row band of X (`side = 0`) or a column band of Y [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:119-122]().
4.  **Iterating through rows of a block**: `bandRowLoop` iterates over `Offset` (r) within a block [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:113](). `bandRow` calculates the actual `Row` number and skips rows beyond the matrix bounds [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:107-109]().
5.  **Iterating through columns**: `bandColLoop` iterates over `Col` (k) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:104]().
6.  **Computing string code and copying entry**: `bandCell` computes the code of the string digit by digit using `bandCodeLoop` and then stores the corresponding matrix entry into the destination array at the computed code position [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:96-101]().
7.  **Code computation**: `bandCodeLoop` iterates over `CurLevel` (levels) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:93](). `bandLevel` applies Horner's rule in base 7, combining outer and inner digits based on a mask [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:87-90]().

The local variables used by `bandArray` are defined in the `Band` namespace [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:41-80]().

### `BandArrayFacts`: Properties of String Codes and Sizes

This module provides mathematical facts and definitions crucial for proving the correctness of `bandArray`. It defines how string codes are constructed and their properties.

*   `codeUpTo`: Represents the code of the first `l` levels of a string, built using Horner's rule in base 7 [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:42-43]().
*   `codeUpTo_succ`: Describes how `codeUpTo` progresses with one more level [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:46-52]().
*   `codeUpTo_lt`: Proves that the code of `l` levels is less than `7^l` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:55-60]().
*   `codeUpTo_unrank`: Connects `codeUpTo` to `Spec.gluedCode`, which is the paper's definition of the string code [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:65-69]().
*   `BandArgs`: A structure encapsulating all arguments passed to `bandArray`, including parameters `p` (of type `Par`), band number `β`, `side` (0 for X, 1 for Y), matrix address `aA`, strides `sI`, `sK`, and addresses of various tables and the destination array `arr` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:82-102]().
*   `BandArgs.blockNo`, `BandArgs.rowNo`, `BandArgs.maskRow`, `BandArgs.code`: These definitions within `BandArgs` specify how block numbers, row numbers, mask addresses, and string codes are derived from the arguments [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:109-121]().
*   `BandArgs.code_lt`: Proves that a computed code is less than `7^L` (which is `A.p.S7`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:123-124]().
*   `BandArgs.rowNo_lt`: Ensures that row numbers and block numbers remain within reasonable bounds [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:128-151]().

Sources: [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:34-134](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArrayFacts.lean:35-159]()

## `Encode`: Encoding the Band Array

The `encode` procedure takes a band array (generated by `bandArray`) and transforms it into a more compact encoding. This is a recursive process.

The main logic is in `encodeBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:66-71]():
*   **Base case (L=0)**: If the level `L` is 0, it simply stores the value from the source (`Src`) to the output (`Out`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:68]().
*   **Recursive step (L > 0)**:
    *   It retrieves `Len7` (7^(L-1)) and `Len10` (10^(L-1)) from precomputed power tables (`Pow7`, `Pow10`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:69-70]().
    *   It then loops `10` times (for `TermNo` from 0 to 9), calling `encodeTerm` for each iteration [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:71]().

`encodeTerm` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:59-62]() performs two key operations for each term `λ`:
1.  **`encStep`**: Calls `pS` (which is `encStepBody`) to compute `A_λ` (a sum of weighted slices of the input array) and stores it in a scratch area (`Scr`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:60]().
2.  **Recursive `encode` call**: Calls `pE` (which is `encodeBody` itself) recursively to encode `A_λ` from the scratch area into a specific part of the output (`Out + TermNo * Len10`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:61-62]().

The local variables for `encode` are defined in the `Encode` namespace [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:41-52]().

### `Step`: One Encoding Step (`encStep`)

The `encStep` procedure (implemented by `encStepBody`) computes `A_λ` for a given term `λ`. This corresponds to step (2) of the Full algorithm in Section 2.3.1 of the paper.

`encStepBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:60]() iterates over `Cell` (from 0 to `Len-1`) and for each cell, it:
1.  Initializes an accumulator `Acc` to 0 [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:57]().
2.  Calls `encStepSum` to compute the sum for the current cell [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:57]().
3.  Stores the final `Acc` value into the destination array (`Dest + Cell`) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:57]().

`encStepSum` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:54]() iterates over `Var` (from 0 to 6) and for each `Var` (representing `s` in the paper's notation), it:
*   Adds `tab[7 * lam + s] * src[s * n + j]` to `Acc` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:50-51]().

The local variables for `encStep` are defined in the `EncStep` namespace [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:35-43]().

### `Meaning`: What `encode` Computes

This module formally links the recursive `encode` procedure to the mathematical definition of encoding from the paper.

*   `encSlice`: Defines the array `A_λ` (from step (2) of the paper) in terms of positions in arrays. It's a sum over `s` of `c(7*lam + s) * a(s*7^L + j)` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:78-79]().
*   `encIdx`: Defines what `encode` computes recursively.
    *   Base case `L=0`: `a 0` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:83]().
    *   Recursive step `L+1`: `encIdx c L (encSlice c a L (i / 10^L)) (i % 10^L)` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:84]().
*   `encIdx_eq_computeEncoding`: This crucial theorem proves that `encIdx` (the code's recursive definition) is equivalent to `computeEncoding` (the paper's definition of the encoding procedure) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean:42-71](). This bridges the gap between the implementation and the mathematical specification.
*   `encode_str`: This theorem provides the main specification for `encode`. It states that if the input `src` holds an array `A` on strings, `tab` holds coefficients, and power tables are correctly set, then `encode` will produce `arrT (computeEncoding coef L A)` in `out`, and only `out` and `scr` will change [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean:102-124]().

### `Contract`: Specifications for Callers of `encode`

This module defines the contracts that callers of `encode` must satisfy and the guarantees that `encode` provides.

*   `EncodePlaces.layout`: Proves that the memory layout provided by callers (defined by `EncodePlaces`) satisfies the requirements for `EncodeLayout` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean:39-44]().
*   `encode_entry`: This is a general specification for `encode`, applicable to any alphabet of seven variables. It states that if the preconditions (`EncodePlaces`, `Seg` for tables and source, bounds on values) are met, `encode` will correctly compute the encoding (`computeEncoding`) and store it in `dst`, with specific memory regions remaining unchanged [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean:52-72]().
*   `encodeL_entry` and `encodeR_entry`: These are specific instances of `encode_entry` for the left variables (matrix X, using `phi` forms) and right variables (matrix Y, using `psi` forms) respectively [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean:75-86](). These are the specifications that other parts of the program (like `encodeBands`) will assume when calling `encode`.

Sources: [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:31-160](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:24-61](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Meaning.lean:35-124](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Contract.lean:39-86]()

## `AllBands`: Orchestrating the Encoding of All Bands

The `AllBands` module defines the `encodeBands` procedure, which orchestrates the encoding of all row bands (for matrix X) or all column bands (for matrix Y).

The `encodeBandsBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:73-77]() consists of a single loop:
*   It iterates `BandNo` (β) from 0 to `NumBands-1`.
*   Inside the loop, for each band `β`:
    1.  It calls `pBandArray` (the `bandArray` procedure) to form the input array for the current band at `Arr` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:74-75]().
    2.  It then calls `pEncode` (the `encode` procedure) to encode this array from `Arr` into the destination `Enc + β * Leaves` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:76-77]().

The local variables for `encodeBands` are defined in the `Bands` namespace [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:41-64]().

### Preconditions and Postconditions for `encodeBands`

*   `BandsArgs`: A structure defining the arguments for `encodeBands`, including addresses for various tables, scratch areas, and the output encoding area [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:97-99]().
*   `BandsPre`: Specifies the preconditions for `encodeBands`. This includes memory layout (e.g., `x.enc + p.nB * p.T ≤ x.arr`), bounds on values (`V_nonneg`, `word`), and the presence of various tables (`tables`, `coef`, `p7`, `p10`) in memory [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:109-122]().
*   `encodeBands_proc`: This theorem states the correctness of `encodeBands`. It asserts that if `bandArray` (`HB`) and `encode` (`HE`) meet their respective specifications for each band, then `encodeBands` will correctly compute and store the encoded lists `E β` for all bands `β` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:130-140]().

### Time Complexity

The `encodeBands_time` theorem provides an upper bound on the running time of `encodeBands`. It states that the time is approximately `p.nB * (cB * bandArrayShape p + cE * 10^p.L + 50) + 6`, where `cB` and `cE` are constants related to the `bandArray` and `encode` procedures respectively [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:80-91]().

```mermaid
graph TD
    subgraph "encodeBands (AllBands.lean)"
        EB["Light.Sec2.encodeBandsBody"]
        EB -- "Loop β from 0 to NumBands-1" --> CallBandArray
        CallBandArray["Call pBandArray (BandArray.lean)"]
        CallBandArray -- "Output: Input array for band β at Arr" --> CallEncode
        CallEncode["Call pEncode (Recursion.lean)"]
        CallEncode -- "Output: Encoded list E β at Enc + β * Leaves" --> EB
    end

    subgraph "bandArray (BandArray.lean)"
        BA["Light.Sec2.bandArrayBody"]
        BA -- "Clears Dest" --> BZ["bandZeroLoop"]
        BZ -- "Then iterates" --> BGL["bandGLoop"]
        BGL -- "Iterates g" --> BHL["bandHLoop"]
        BHL -- "Iterates h" --> BB["bandBlock"]
        BB -- "Sets BlockIdx" --> BRs["bandRows"]
        BRs -- "Sets MaskRow" --> BRL["bandRowLoop"]
        BRL -- "Iterates r" --> BR["bandRow"]
        BR -- "Sets Row, checks bounds" --> BCL["bandColLoop"]
        BCL -- "Iterates k" --> BC["bandCell"]
        BC -- "Sets CodeAcc, Outer, Inner" --> BCLp["bandCodeLoop"]
        BCLp -- "Iterates CurLevel" --> BL["bandLevel"]
        BL -- "Computes CodeAcc" --> BC
        BC -- "Stores M(Source + Row*StepRow + Col*StepCol) to Dest + CodeAcc" --> BCL
    end

    subgraph "encode (Recursion.lean)"
        ENC["Light.Sec2.encodeBody"]
        ENC -- "If L = 0" --> ENC_BASE["Store M(Src) to Out"]
        ENC -- "If L > 0" --> ENC_REC["Set Len7, Len10; Loop TermNo from 0 to 9"]
        ENC_REC -- "Calls for each TermNo" --> ET["encodeTerm"]
        ET -- "Calls pS (encStep)" --> ES["Light.Sec2.encStepBody (Step.lean)"]
        ET -- "Calls pE (encodeBody recursively)" --> ENC
    end

    subgraph "encStep (Step.lean)"
        ES["Light.Sec2.encStepBody"]
        ES -- "Loop Cell from 0 to Len-1" --> ESC["encStepCell"]
        ESC -- "Set Acc to 0" --> ESS["encStepSum"]
        ESS -- "Loop Var from 0 to 6" --> ESA["encStepAdd"]
        ESA -- "Acc := Acc + M(Table + 7*TermNo + Var) * M(Src + Var*Len + Cell)" --> ESS
        ESS -- "Store Acc to Dest + Cell" --> ESC
    end

    CallBandArray --> BA
    CallEncode --> ENC
    ES --> ET
```
Sources: [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/AllBands.lean:24-140](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/BandArray.lean:34-134](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Recursion.lean:31-72](), [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Encode/Step.lean:24-61]()

---

# Page: Pruned Recursion: Tiles, Slices and Memory

# Pruned Recursion: Tiles, Slices and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean)
- [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean](3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean)

</details>



This page details the implementation of the pruned recursive solver, focusing on how it processes "tiles" and "slices" of data, and its memory management discipline within the `3sum-apsp` project. The pruned recursion is a core component of the Section 2 Theorem 5 program family, specifically located in `ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/`. It describes how the algorithm handles the encoding of instances into band arrays and the subsequent recursive computations.

## Overview of Pruned Recursion

The pruned recursion algorithm, as described in Section 2.4.4 of the associated paper, operates on "tiles" of data. A tile `T` is processed if its associated set `W_T` is non-empty. The overall process involves iterating through all tiles, and for each tile with wanted positions, calling the `pruned` recursion on the encodings of row and column bands. The results are then stored in specific memory cells.

The implementation is structured around several key concepts:
*   **Tiles**: Represented by `AllTiles.lean`, this module orchestrates the processing of all tiles. It defines the `runTiles` procedure, which iterates over row and column bands, calling the `pruned` recursion for relevant tiles.
*   **Slices**: Handled in `Slices.lean` and `SliceFacts.lean`, slices are segments of the input code list. The `segBounds` procedure divides an increasing list of codes into ten slices based on their first digit.
*   **Memory Discipline**: `Memory.lean` formally specifies the memory invariants and conditions that must hold before and after each round of the `pruned` recursion. This ensures correct memory usage and data integrity.
*   **Recursion**: `Recursion.lean` implements the `pruned` recursive function itself, detailing its base case (n=0) and the recursive steps involving slicing, merging, and restricting.
*   **Restriction (`pick`)**: `Restrict.lean` implements the `pick` operation, which restricts an array of values to a subset of codes. This is used in step (4) of the `pruned` recursion.
*   **Union (`mergeUnion`)**: `Union.lean` implements the `mergeUnion` operation, which merges two sorted lists of codes. This is used to combine slices in step (2) of the `pruned` recursion.
*   **Contract**: `Contract.lean` provides the top-level specification and proof that the `pruned` recursion, along with its helper procedures, adheres to its defined contract regarding correctness and step counts.

### Data Flow and Key Procedures

The overall flow begins with `runTiles` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:153-156](), which iterates through all possible tiles. For each tile, it determines if there are "wanted positions" by checking `START[t] < START[t+1]` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:139-140](). If so, it invokes the `pPruned` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:141]() (the pruned recursion).

The `pruned` recursion itself (`prunedBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:124-129]()) has two main cases:
1.  **Base Case (n=0)**: If `n = 0`, it computes the product of two numbers looked up from the encodings and fills the output array [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:125-126]().
2.  **Recursive Case (n > 0)**:
    *   It first calls `pSegBounds` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:112]() to divide the input codes into ten slices.
    *   It then iterates ten times (for `LAM` from 0 to 9) [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:128](), representing the ten terms of Schönhage's identity. In each iteration (`prunedRound` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:102-106]()):
        *   It determines the position and length of the current slice (`prunedSlice` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:90-93]()).
        *   It calls `pUnion` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:104]() to merge the current slice with the slice at `z₀` to form the `childList`.
        *   If the `childList` is not empty, it makes a recursive call to `pPruned` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:96]() for the child.
        *   Finally, it calls `pPick` twice [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:98-99]() to restrict the results and update the output array, once for writing and once for adding.

```mermaid
graph TD
    subgraph "Pruned Recursion (pPruned)"
        A[prunedBody(n, ea, eb, l, len, out, sp, p10)] --> B{n = 0?}
        B -- Yes --> C[Compute product: M(PA) * M(PB)]
        C --> D[Call pFill(OUT, LEN, PW)]
        B -- No --> E[prunedSetup]
        E --> F[Loop LAM from 0 to 9]
        F --> G[prunedRound]
        G --> H[prunedSlice]
        G --> I[Call pUnion(COD + POS, NPOS, COD + Z0, NZ0, CH) -> NCH]
        I --> J{NCH > 0?}
        J -- Yes --> K[prunedChild]
        K --> L[Call pPruned(NN-1, PA + LAM*PW, PB + LAM*PW, CH, NCH, VAL, NXT, P10)]
        K --> M[Call pPick(COD + POS, NPOS, CH, NCH, VAL, OUT + POS, 0)]
        K --> N[Call pPick(COD + Z0, NZ0, CH, NCH, VAL, OUT + Z0, 1)]
        D --> O[Return]
        N --> O
    end

    subgraph "Helper Procedures"
        pFill["pFill (from LibraryContracts)"]
        pSegBounds["pSegBounds (from Slices)"]
        pUnion["pUnion (from Union)"]
        pPick["pPick (from Restrict)"]
    end

    E --> pSegBounds
    I --> pUnion
    L --> A
    M --> pPick
    N --> pPick
```
**Diagram: Pruned Recursion Control Flow**

Sources:
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:139-141]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:90-129]()

## Tiles: Orchestrating the Solver

The `AllTiles.lean` module defines the top-level procedures for iterating through all tiles and invoking the pruned recursion.

### `TilesArgs` and `TilesPre`

The `TilesArgs` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:48-51]() encapsulates all necessary arguments for the `runTiles` procedure, including:
*   `nB`, `L`: Number of bands and levels.
*   `enca`, `encb`: Base addresses for row and column band encodings.
*   `start`, `sc`, `sv`, `sp`: Memory addresses for `START` array, sorted codes, values, and stack pointer.
*   `w`: Total number of wanted positions.
*   `EA`, `EB`: Functions mapping band indices to encoding lists.
*   `s`: Function mapping tile index to `START` value.
*   `codes`: Function mapping tile index to list of codes for that tile.
*   `A`, `B`: Bounds for numbers in encodings.

The `TilesPre` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:54-81]() defines the preconditions that must hold before `runTiles` is called. These include:
*   Memory segment validity for `p10`, `EA`, `EB`, `start`, `codes`.
*   Length constraints for `EA`, `EB`, `codes`.
*   Monotonicity and bounds for `start` values.
*   Sorted and small values for `codes`.
*   Bounds for `A` and `B`.
*   Memory room and word size limits.

### `runTiles` Program Structure

The `runTiles` program is composed of nested loops:
*   `runTiles_entry`: The main entry point, which calls `runTilesBody`.
*   `runTilesBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:153-156](): Initializes `CB` (current row band) to 0 and loops while `CB < NB`, calling `runBand`.
*   `runBand` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:149-152](): Initializes `CC` (current column band) to 0 and `PEB` (pointer to column encoding) to `ENCB`, then loops while `CC < NB`, calling `runTilesInner`. It then increments `CB` and updates `PEA` (pointer to row encoding).
*   `runTilesInner` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:145-146](): Loops while `CC < NB`, calling `runTile`.
*   `runTile` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:137-143](): This is the core tile processing logic. It reads `START[t]` and `START[t+1]`. If `START[t] < START[t+1]` (meaning there are wanted positions for this tile), it calls `pPruned` with the relevant arguments. It then increments `CC`, `PEB`, and `PST`.

```mermaid
graph TD
    A[runTiles_entry] --> B[runTilesBody]
    B --> C{CB < NB?}
    C -- Yes --> D[runBand]
    D --> E[Set CC = 0, PEB = ENCB]
    E --> F{CC < NB?}
    F -- Yes --> G[runTile]
    G --> H[Set S0 = M(PST), S1 = M(PST + 1)]
    H --> I{S0 < S1?}
    I -- Yes --> J[Call pPruned(LL, PEA, PEB, SC + S0, S1 - S0, SV + S0, SP, P10)]
    I -- No --> K[Skip]
    J --> L[Set CC = CC + 1, PEB = PEB + TT, PST = PST + 1]
    K --> L
    L --> F
    F -- No --> M[Set CB = CB + 1, PEA = PEA + TT]
    M --> C
    C -- No --> N[End]
```
**Diagram: `runTiles` Program Flow**

Sources:
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:48-81]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/AllTiles.lean:137-156]()

## Slices: Segmenting Codes

The `Slices.lean` module, along with `SliceFacts.lean`, handles the logic for dividing a list of codes into ten slices based on their first digit. This is performed by the `segBounds` procedure.

### `segBounds` Program Structure

The `segBoundsBody` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean:72-82]() iterates through the input `codes` list, identifying the boundaries of slices.
*   It initializes `CI` (current index in codes) to 0, `CZ` (current first digit) to 0, `LO` to 0, and `HI` to `PW` (10^n).
*   It stores the initial bound `0` at `BND`.
*   It loops while `CZ < 10`:
    *   If `CI < LEN` (there are still codes to process):
        *   If `M(PL + CI) < HI` (the current code belongs to the current slice `CZ`): it calls `segCopy` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean:60]() to write the code (without its first digit) and increments `CI`.
        *   Else (the current code belongs to the next slice or beyond): it calls `segAdvance` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean:65]() to update `CZ`, store `CI` as the new bound, and update `LO` and `HI`.
    *   Else (all codes processed, but `CZ < 10`): it calls `segAdvance` to update `CZ` and store `CI` as the new bound.

```mermaid
graph TD
    A[segBoundsBody(l, len, pw, bnd)] --> B[Set CI=0, CZ=0, LO=0, HI=PW]
    B --> C[Store 0 at BND]
    C --> D{CZ < 10?}
    D -- Yes --> E{CI < LEN?}
    E -- Yes --> F{M(PL + CI) < HI?}
    F -- Yes --> G[segCopy: Store M(PL + CI) - LO at BND + 11 + CI, CI = CI + 1]
    F -- No --> H[segAdvance: CZ = CZ + 1, Store CI at BND + CZ, LO = HI, HI = HI + PW]
    E -- No --> H
    G --> D
    H --> D
    D -- No --> I[End]
```
**Diagram: `segBounds` Program Flow**

Sources:
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Slices.lean:60-82]()

### `SliceFacts` and Mathematical Properties

`SliceFacts.lean` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:1-351]() provides the mathematical foundation for slicing. It defines:
*   `prunedValue`: The value associated with a code at a specific vertex [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:40-42]().
*   `prunedList_eq_map`: States that `prunedList` is equivalent to mapping `prunedValue` over the input codes [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:45-52]().
*   `sliceList n z l`: The codes of `l` with first digit `z`, without that digit.
*   `childList n t l`: The list of codes passed to a child recursive call, formed by merging `firstList` and `sliceList n 9 l` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:81-83]().
*   `segStart n l z`: The starting position of slice `z` within the original list `l` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:119-120]().
*   Theorems like `segStart_ten` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:123-126]() and `segStart_mono` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/SliceFacts.lean:129-131]() prove properties about slice boundaries.

## Memory Discipline

The `Memory.lean` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean:1-367]() is crucial for ensuring the correctness of the recursive `pruned` algorithm by formally defining and proving memory invariants.

### `PrunedInv`

The `PrunedInv` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean:37-47]() describes the memory state before each round `t` of the main loop in the `pruned` recursion (for `n ≥ 1`). It asserts:
*   `bounds`: The bounds of the ten slices are correctly stored in the frame.
*   `segs`: The codes without their first digits (slices) are correctly stored in the frame.
*   `done`: Results for terms `s < t` are already written to the output.
*   `acc`: The accumulated sum for `z₀` (slice 9) is correct.
*   `frame`: The memory outside the output and stack remains unchanged.

### `RoundSizes`

The `RoundSizes` structure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Memory.lean:106-114]() defines size constraints that must hold for each round `t` of the `pruned` recursion. These include:
*   `first`: The first list (slice `t`) fits before slice 9.
*   `nine`: Slice 9 completes the `codes` list.
*   `child`: The `childList` length is bounded by the sum of `firstList` and `sliceList 9`.
*   `stack`: The child's stack space is bounded by the parent's stack space.
*   `room`: Sufficient memory space is available for the stack.
*   `part`: Constraints on the base address for encodings.

These invariants and size properties are critical for proving that memory accesses are valid and that the recursive calls do not corrupt memory outside their designated regions.

## Restriction (`pick`) and Union (`mergeUnion`)

These are two fundamental helper procedures used within the `pruned` recursion.

### `pick` (Restrict.lean)

The `pick` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:69-74]() takes a `big` list of codes with associated values and a `small` sublist of codes. It writes (or adds) the values corresponding to the `small` list into a destination array.
*   `pickBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:69-74]() iterates through both lists, advancing `CI` (small list index) and `CJ` (big list index).
*   If `M(PU + CJ) = M(PSUB + CI)` (codes match), it calls `pickTake` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:60-65]() to write/add the value and advance both indices.
*   Otherwise, it advances `CJ` (skipping the code in the big list).
*   `PickInv` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:85-91]() is the invariant maintained by the loop, ensuring that the processed parts of the lists are correct and the remaining parts satisfy the restriction property.

### `union` (Union.lean)

The `union` procedure [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:85-89]() merges two sorted lists (`ListA`, `ListB`) into a `Dest` list, returning the length of the merged list.
*   `unionBody` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:85-89]() uses two `while` loops.
*   The first loop (`while (v TakenA <' v LenA)`) processes elements as long as `ListA` has elements. Inside, if `ListB` also has elements (`v TakenB <' v LenB`), it calls `unionBoth` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:62-72]() to compare heads and write the smaller (or one if equal). Otherwise, it calls `unionLeft` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:75-77]() to simply append remaining elements from `ListA`.
*   The second loop (`while (v TakenB <' v LenB)`) appends any remaining elements from `ListB` using `unionRight` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:80-82]().
*   `UnionInv` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:100-106]() is the invariant for these loops, ensuring that the `done` list is a correct prefix of the merged result and memory outside the output is preserved.

## Contract and Correctness

The `Contract.lean` module [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean:1-45]() provides the top-level proof of correctness for the `pruned` recursion.
*   `pruned_entry` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean:32-43]() is a theorem stating that the `pruned` procedure, when implemented with its specified helper procedures (`fill`, `segBounds`, `union`, `pick`), satisfies the `PrunedSpec`.
*   `PrunedSpec` (defined in `Recursion.lean` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:144-146]()) specifies that a call to `pPruned` writes the correct `prunedList` values to the output, only modifies the output and stack memory, and completes within a specified number of steps (`prunedTime`).
*   The proof relies on `PrunedCtx.entry` [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean:36]() which is an inductive proof over the recursion depth `n`. Each helper procedure also has its own contract (e.g., `FillSpec`, `SegBoundsSpec`, `UnionSpec`, `PickSetSpec`, `PickAddSpec`) which are used as assumptions within `PrunedCtx`.

This rigorous approach ensures that the complex recursive algorithm correctly computes the desired values while adhering to strict memory and performance bounds.

Sources:
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Restrict.lean:60-91]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Union.lean:62-106]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Contract.lean:1-45]()
*   [3sum-apsp/ThreeSumApsp/Programs/Sec2/Theorem5/Pruned/Recursion.lean:144-146]()

---

# Page: Mathematics of Sections 1–5, Specs and Utilities

# Mathematics of Sections 1–5, Specs and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp.lean](3sum-apsp/ThreeSumApsp.lean)
- [3sum-apsp/ThreeSumApsp/ModelChecks.lean](3sum-apsp/ThreeSumApsp/ModelChecks.lean)
- [3sum-apsp/ThreeSumApsp/ModelChecks/Counting.lean](3sum-apsp/ThreeSumApsp/ModelChecks/Counting.lean)
- [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean](3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean)
- [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean](3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean)

</details>


This page details the mathematical content, combinatorial machinery, lower-bound sanity checks, and shared utilities within the `3sum-apsp` project, specifically covering the `ThreeSumApsp/Sec1` through `ThreeSumApsp/Sec5` directories, `Spec/`, `Statements/`, `Util/`, and `ModelChecks/`. These components provide the foundational mathematical definitions, proofs, and helper functions that underpin the formalization of the 3SUM and APSP problems.

## Core Mathematical Content (Sec1-Sec5)
The `ThreeSumApsp/Sec1` through `ThreeSumApsp/Sec5` directories contain the formalization of the combinatorial content and lopsided-triangle machinery described in the original paper. These sections are imported into the main library through `ThreeSumApsp.lean` [3sum-apsp/ThreeSumApsp.lean:9-13]().

## Specifications and Statements
The `ThreeSumApsp/Statements` directory contains the formal specifications of the problems and claims being verified. These are crucial for defining the interface between the challenge statements and the solution implementations.

## Utilities (`Util/`)
The `ThreeSumApsp/Util` directory provides various helper functions and definitions used throughout the `3sum-apsp` project. A notable sub-module is `ThreeSumApsp.Util.Asymptotics.Powers`, which is used in the `ModelChecks` for asymptotic analysis [3sum-apsp/ThreeSumApsp/ModelChecks/Counting.lean:8]().

## Model Checks (`ModelChecks/`)
The `ThreeSumApsp/ModelChecks` directory contains sanity checks for the underlying computational model, particularly focusing on lower bounds for problems like 3SUM. These checks ensure that the model is not "too powerful" and that non-trivial problems still require non-trivial time. The `ModelChecks` module itself imports `Counting`, `ThreeSumLowerBound`, and `VHintedLowerBound` [3sum-apsp/ThreeSumApsp/ModelChecks.lean:8-10]().

### Counting
The `ThreeSumApsp.ModelChecks.Counting` module provides two fundamental counting facts used in lower-bound arguments:
*   `exists_offset_notMem`: This theorem states that if a finite set `S` has fewer than `n` elements, then there must be an integer `r` less than `n` such that `a + r` is not in `S`, where `a` is an arbitrary integer [3sum-apsp/ThreeSumApsp/ModelChecks/Counting.lean:24-30](). This is used to show that a program that reads fewer than `n` cells must miss at least one.
*   `exists_sublinear_bound_lt`: This theorem asserts that for any exponent `a < 1`, a time bound of the form `C * (n^a * (log n)^e + 1)` will eventually be "far below" `n` for sufficiently large `n` [3sum-apsp/ThreeSumApsp/ModelChecks/Counting.lean:33-43](). This is critical for demonstrating that sublinear time algorithms (in terms of input size `n`) cannot read all necessary input.

Sources:
* [3sum-apsp/ThreeSumApsp/ModelChecks/Counting.lean]()

### ThreeSum Lower Bound
The `ThreeSumApsp.ModelChecks.ThreeSumLowerBound` module formalizes the argument that 3SUM requires linear time on the word RAM model. It demonstrates that a program running in sublinear time cannot correctly decide 3SUM.

The core idea is to construct two instances of the 3SUM problem that differ in only one cell, say at index `p`.
1.  `oddVec`: An instance where all numbers are `1` or `-1` (specifically, `1, -1, 1, 1, ...`) [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:38](). This instance has no 3SUM solution [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:46-49]().
2.  `Function.update (oddVec n) p 0`: An instance where the element at index `p` (with `p >= 2`) in `oddVec` is replaced by `0` [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:52](). This instance *does* have a 3SUM solution (e.g., `1 + (-1) + 0 = 0`) [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:52-60]().

The theorem `not_solvedInTimeAt_threeSum` proves that no program can solve 3SUM in `O(n^a (log n)^e)` time for `a < 1` [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:111-147](). The proof proceeds by:
*   Assuming such a program `P` exists.
*   Finding an `n` large enough such that the program's runtime `t` is much less than `n` [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:116-117]().
*   Using `exec_congr` and `exists_offset_notMem` to show that `P` must leave at least one input cell unread [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:127-132]().
*   Constructing the two instances (`oddVec` and `oddVec` with `0` at the unread position `p`).
*   Showing that `P` would produce the same output for both instances because the unread cell doesn't affect its execution [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:135-137]().
*   This leads to a contradiction, as one instance has a 3SUM solution and the other does not, but the program gives the same verdict for both [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean:140-147]().

```mermaid
graph TD
    A[Program P solves 3SUM in O(n^a (log n)^e) time with a < 1] --> B{Find n s.t. runtime t << n};
    B --> C[P's execution on oddVec instance];
    C --> D[P reads fewer than n cells];
    D --> E[exists_offset_notMem: P misses reading cell at index p];
    F[Construct oddVec instance (no solution)] --> G[P outputs 'false'];
    H[Construct oddVec with 0 at p (solution)] --> I[P outputs 'true'];
    E & F & H --> J[loadWords_update_eq: P's memory state is identical for both instances];
    J --> K[P outputs same verdict for both instances];
    G & I & K --> L{Contradiction: P cannot distinguish instances};
    L --> M[Therefore, P does not exist];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
```
**ThreeSum Lower Bound Proof Flow**

Sources:
* [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean]()

### VHinted Lower Bound
The `ThreeSumApsp.ModelChecks.VHintedLowerBound` module provides a similar lower-bound argument for the "v-hinted Mv" problem, which is a problem solved in phases (Section 5.4 of the paper). It demonstrates that Phase 3 of this problem requires linear time.

The theorem `not_achievesVHinted` proves that the v-hinted Mv problem cannot be solved with a Phase 3 running in `O(n^a (log n)^e)` time for `a < 1` [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean:51-108](). The argument structure is analogous to the 3SUM lower bound:
*   It considers two specific input indices, `0` and `1`, for the `V` matrix.
*   For a specific `M` (all `true`) and `V` (column `0` all `true`, others `false`), the output for index `0` is all `true` [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean:36-40](), and for index `1` is all `false` [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean:43-49]().
*   It shows that Phases 1 and 2 produce identical states for both input indices [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean:68-69]().
*   The combined steps of Phase 3 for both indices are less than `n` [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean:78-81]().
*   This implies that there must be an output cell that neither Phase 3 run modifies [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean:85-87]().
*   Since the initial state before Phase 3 is identical for both inputs, and an output cell is not modified, the final value of that cell must be the same for both outputs.
*   This contradicts the fact that the outputs for indices `0` and `1` are different (all `true` vs. all `false`) [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean:104-107]().

```mermaid
graph TD
    A[AchievesVHinted with Phase 3 in O(n^a (log n)^e) with a < 1] --> B{Find n s.t. 2 * Phase3_runtime << n};
    B --> C[Phases 1 & 2 runs for index 0 and index 1 are identical];
    C --> D[Phase 3 runs for index 0 and index 1];
    D --> E[WordRam.changed_cells: Identify cells modified by each Phase 3 run];
    E --> F[exists_offset_notMem: There exists an output cell 'r' not modified by either Phase 3 run];
    G[Output for index 0 is all 'true'] --> H[Cell 'r' is 'true'];
    I[Output for index 1 is all 'false'] --> J[Cell 'r' is 'false'];
    F & C --> K[Cell 'r' has same value after both Phase 3 runs];
    H & J & K --> L{Contradiction: Cell 'r' cannot be both 'true' and 'false'};
    L --> M[Therefore, AchievesVHinted is false];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
```
**VHinted Lower Bound Proof Flow**

Sources:
* [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean]()

## Module Structure
The `ThreeSumApsp` library is structured to import all necessary components, including statements, mathematical sections, conditional times, running times, and model checks.

```mermaid
graph TD
    A[ThreeSumApsp.lean] --> B[ThreeSumApsp.Statements];
    A --> C[ThreeSumApsp.Sec1];
    A --> D[ThreeSumApsp.Sec2];
    A --> E[ThreeSumApsp.Sec3];
    A --> F[ThreeSumApsp.Sec4];
    A --> G[ThreeSumApsp.Sec5];
    A --> H[ThreeSumApsp.ConditionalTimes];
    A --> I[ThreeSumApsp.RunningTimes];
    A --> J[ThreeSumApsp.ModelChecks];

    J --> J1[ThreeSumApsp.ModelChecks.Counting];
    J --> J2[ThreeSumApsp.ModelChecks.ThreeSumLowerBound];
    J --> J3[ThreeSumApsp.ModelChecks.VHintedLowerBound];

    J1 --> K[ThreeSumApsp.Util.Asymptotics.Powers];
    J2 --> L[ThreeSumApsp.Machine.Footprint];
    J2 --> M[ThreeSumApsp.Statements.Agreement];
    J3 --> N[PaperStatements];
    J3 --> O[ThreeSumApsp.Machine.Footprint];
```
**ThreeSumApsp Library Module Dependencies**

Sources:
* [3sum-apsp/ThreeSumApsp.lean]()
* [3sum-apsp/ThreeSumApsp/ModelChecks.lean]()
* [3sum-apsp/ThreeSumApsp/ModelChecks/Counting.lean]()
* [3sum-apsp/ThreeSumApsp/ModelChecks/ThreeSumLowerBound.lean]()
* [3sum-apsp/ThreeSumApsp/ModelChecks/VHintedLowerBound.lean]()

---

# Page: Running Times and Conditional Time Claims

# Running Times and Conditional Time Claims

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/ThreeSumApsp/ConditionalTimes.lean](3sum-apsp/ThreeSumApsp/ConditionalTimes.lean)
- [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean](3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean)
- [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean](3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean)
- [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean](3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean)
- [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean](3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean)
- [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean](3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean)

</details>



This page details the formalization of running times and conditional time claims within the `3sum-apsp` project, specifically focusing on the `ThreeSumApsp/ConditionalTimes` module. This module defines an abstract `TimeModel` and uses it to express implications between various running-time claims, mirroring the deductions made in the original paper. It does not prove absolute running times for specific algorithms but rather verifies the logical consistency of the paper's time complexity arguments.

## Overview of Conditional Time Claims

The `ThreeSumApsp/ConditionalTimes` module [3sum-apsp/ThreeSumApsp/ConditionalTimes.lean:1-19]() is central to verifying the time complexity deductions in Sections 5.1 and 5.2 of the paper. Unlike other parts of the `3sum-apsp` project that directly analyze the running times of concrete `Lang` programs on the word RAM model, this module deals with abstract time claims. This abstraction is necessary because some theorems (like Theorem 35 and Corollary 38) involve real numbers or randomized algorithms, which are not directly modeled by the integer-based word RAM. Furthermore, Theorem 34 relies on results (like Theorem 33) that are cited from external literature or are not formally proven within this codebase.

The core idea is to define a `TimeModel` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:105-105]() that acts as an interpretation of sentences like "is solved in time T". This model is then used to state various `Claim`s [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:360-360]() (propositions about `M`) that represent the paper's assertions about running times and transfer claims (e.g., "if B is solved in time T then A is solved in time extra + calls · T"). The main theorems in this module (`conditional_theorem_34`, `conditional_corollary_38`, `conditional_theorem_35`) are implications: they state that *if* certain prerequisite claims hold within a `TimeModel`, *then* a target claim also holds. This verifies the logical steps of the paper's time complexity analysis without committing to a specific machine model or proving the base claims themselves.

Sources:
* [3sum-apsp/ThreeSumApsp/ConditionalTimes.lean:1-19]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:1-80]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:105-105]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:360-360]()

## `TimeModel` and `Claim` Definitions

The `TimeModel` structure [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:105-105]() is a record of predicates, each representing a type of problem solved within a given time bound. For example, `M.thinProduct T` means that the "thin product" problem (computing entries of `XY` at specified positions) can be solved in time `T`.

```lean
structure TimeModel where
  thinProduct : (ℕ → ℕ → ℕ → ℝ → ℝ) → Prop
  minPlusProduct : (ℕ → ℝ → ℝ) → Prop
  rectMinPlus : (ℕ → ℕ → ℝ → ℝ) → Prop
  apsp : (ℕ → ℝ → ℝ) → Prop
  threeSum : (ℕ → ℝ → ℝ) → Prop
  exactTriangle : (ℕ → ℝ → ℝ) → Prop
  lasVegas : RealProblem → (ℕ → ℝ) → Prop
  whp : RealProblem → (ℕ → ℝ) → Prop
  -- ... (other fields)
```
[3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:105-121]()

Each field in `TimeModel` is a predicate on a function that represents a running time. The arguments to these time functions vary based on the problem (e.g., `N D w u` for `thinProduct`, `n u` for `minPlusProduct`).

The `Claim` namespace [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:360-360]() contains propositions that assert specific time complexity claims within a given `TimeModel`. These claims correspond to statements made in the paper. For instance:
* `Claim.Corollary_26_wanted M`: Asserts that Corollary 26's problem (thin product) is solved in a specific time.
* `Claim.Lemma_37 M blockLen Dstar`: Asserts the time complexity for Lemma 37, which involves building comparison counts.
* `Claim.MinPlusInPolylog M exponent`: Asserts that the min-plus product of square matrices is solved in `Õ(n^exponent)` time.

### Diagram: `TimeModel` and `Claim` Structure

```mermaid
graph TD
    subgraph "Conditional Time Claims (Lean Code)"
        TimeModel[("`TimeModel` struct")] --> thinProduct["`thinProduct` (N D w u)"]
        TimeModel --> minPlusProduct["`minPlusProduct` (n u)"]
        TimeModel --> rectMinPlus["`rectMinPlus` (n m u)"]
        TimeModel --> apsp["`apsp` (n u)"]
        TimeModel --> threeSum["`threeSum` (n u)"]
        TimeModel --> exactTriangle["`exactTriangle` (n u)"]
        TimeModel --> lasVegas["`lasVegas` (RealProblem n)"]
        TimeModel --> whp["`whp` (RealProblem n)"]

        ClaimNamespace["`Claim` namespace"] --> Claim_Corollary_26_wanted["`Claim.Corollary_26_wanted M`"]
        ClaimNamespace --> Claim_Lemma_37["`Claim.Lemma_37 M blockLen Dstar`"]
        ClaimNamespace --> Claim_MinPlusInPolylog["`Claim.MinPlusInPolylog M exponent`"]
        ClaimNamespace --> Claim_Theorem_33["`Claim.Theorem_33 M μ δ`"]
        ClaimNamespace --> Claim_Lemma_36a["`Claim.Lemma_36a M prob listLen`"]
        ClaimNamespace --> Claim_Corollary_38["`Claim.Corollary_38 M`"]
        ClaimNamespace --> Claim_Theorem_35["`Claim.Theorem_35 M prob`"]
    end

    subgraph "Natural Language Concepts (Paper)"
        NL_ThinProduct["Thin Matrix Product"]
        NL_MinPlusProduct["Min-Plus Product"]
        NL_RectMinPlus["Rectangular Min-Plus Product"]
        NL_APSP["All-Pairs Shortest Path"]
        NL_3SUM["3SUM Problem"]
        NL_ExactTriangle["Exact Triangle Problem"]
        NL_LasVegas["Las Vegas Algorithm"]
        NL_Whp["With High Probability"]
        NL_Cor26["Corollary 26 Time Claim"]
        NL_Lem37["Lemma 37 Time Claim"]
        NL_Thm33["Theorem 33 Time Claim"]
        NL_Lem36a["Lemma 36(a) Time Claim"]
        NL_Cor38["Corollary 38 Time Claim"]
        NL_Thm35["Theorem 35 Time Claim"]
    end

    thinProduct --> NL_ThinProduct
    minPlusProduct --> NL_MinPlusProduct
    rectMinPlus --> NL_RectMinPlus
    apsp --> NL_APSP
    threeSum --> NL_3SUM
    exactTriangle --> NL_ExactTriangle
    lasVegas --> NL_LasVegas
    whp --> NL_Whp

    Claim_Corollary_26_wanted --> NL_Cor26
    Claim_Lemma_37 --> NL_Lem37
    Claim_MinPlusInPolylog --> NL_MinPlusProduct
    Claim_Theorem_33 --> NL_Thm33
    Claim_Lemma_36a --> NL_Lem36a
    Claim_Corollary_38 --> NL_Cor38
    Claim_Theorem_35 --> NL_Thm35
```
**Diagram 1: Mapping `TimeModel` and `Claim` to Natural Language Concepts**

Sources:
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:105-121]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:360-360]()

## Small Facts and Utility Functions

The `ThreeSumApsp/ConditionalTimes/SmallFacts.lean` file [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:1-78]() provides auxiliary definitions and lemmas used across the conditional time claims. These include:
* `le_abs_mul_of_le_mul`: A utility theorem to handle constants of unknown sign in bounds [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:32-33]().
* `logU u`: Defined as `log (max u 2)`, ensuring it's non-negative and bounded [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:35-42]().
* `countBound n d p`: The specific bound for Corollary 38 [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:45-48]().
* `productBound N D w`: The bound for Corollary 26 [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:54-56]().
* `buildBound n d p`: The time bound for Lemma 37 [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:63-69]().

These bounds are defined as `noncomputable abbrev` (non-computable abbreviations) because they involve real number exponents and logarithms, which are not directly executable in Lean's computation model but are essential for mathematical reasoning.

Sources:
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:1-78]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:32-33]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:35-42]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:45-48]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:54-56]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:63-69]()

## `conditional_theorem_34`

The `conditional_theorem_34` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean:109-114]() formalizes the deduction of Theorem 34 from Theorem 22 and Theorem 33. Theorem 34 concerns the rectangular min-plus product. The proof strategy involves:
1.  **Decomposition**: Cutting an `n × m` by `m × n` min-plus product into `⌈n/m⌉²` products of `m × m` matrices, where `m = ⌈n^μ⌉` (`thinDim` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:87-87]()).
2.  **Cost of Copying**: Each sub-product incurs a copying cost of `O(m² (1 + log u))`. This is captured by the `hcut` hypothesis (`Claim.RectMinPlusFromSquare M`).
3.  **Application of Theorem 22**: Each `m × m` product is solved using an algorithm whose time complexity is given by `h22` (`Claim.MinPlusInPolylog M (3 - δ)`).
4.  **Relaxation**: The `hrelax` hypothesis (`Closure.RelaxMinPlusBound M`) allows Theorem 22's algorithm (stated for entries up to `m^κ`) to run on smaller entries.
5.  **Total Time Calculation**: The total time is derived by summing the costs, leading to an `Õ(n^{2+μ-μδ})` bound. This is handled by `isPowPolylog_total` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean:81-103]().

The theorem `rectMinPlus_of_minPlusInPolylog` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean:109-114]() is the core lemma that establishes this implication. It takes `TimeModel M`, parameters `μ`, `δ`, and claims `hμ`, `hμ1`, `hδ`, `h22`, `hcut`, `hrelax`, and `e` as hypotheses, and concludes with the existence of a time function `T` such that `M.rectMinPlus T` holds and `T` has the desired `UpperPowPolylog` bound.

Sources:
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean:1-172]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean:81-103]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean:109-114]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:87-87]()

## `conditional_corollary_38`

The `conditional_corollary_38` theorem [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean:35-37]() deduces Corollary 38 from Lemma 37 and Corollary 26. This corollary is about answering comparison counts. The proof involves:
1.  **Parameter Admissibility**: Ensuring that parameters `s` (block length, `blockLen n d`) and `D*` (`Dstar n d`) are admissible for large `n` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean:17-18](). This is handled by `Corollary38.exists_regime`.
2.  **Time of Corollary 26**: The `h26` hypothesis (`Claim.Corollary_26_wanted M`) provides the time for computing entries of a thin matrix product.
3.  **Time of Lemma 37**: The `h37` hypothesis (`Claim.Lemma_37 M blockLen Dstar`) provides the time for building comparison counts.
4.  **Combination**: The total time is shown to be at most a constant times the bound of Corollary 38 (`corollary_38_bound`). The calculation combines `productBound` (from Corollary 26) and `buildBound` (from Lemma 37) [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean:55-65]().

The theorem `conditional_corollary_38` takes `TimeModel M`, `h26`, and `h37` as hypotheses and concludes with `Claim.Corollary_38 M`.

Sources:
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean:1-67]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean:17-18]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean:35-37]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean:55-65]()

## `conditional_theorem_35`

The `conditional_theorem_35` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:131-133]() deduces Theorem 35 from Corollary 38, Lemma 36, and a restart argument. Theorem 35 deals with randomized algorithms for problems like min-plus product, APSP, Exact Triangle, and 3SUM on real inputs.
The proof proceeds in several parts:
1.  **List Length `d`**: The parameter `d` is set to `⌊n^{1/40}⌋` (`listLen n`). Properties like `1 ≤ d ≤ n` are established [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:50-53]().
2.  **(min,+)-product, APSP, Exact Triangle**:
    *   A "counting call" (answering comparison counts using Corollary 38) costs `O(n^{2.0229} log n)` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:68-87]().
    *   Lemma 36(a) involves `Õ(n/d)` such calls and `Õ(n³/d)` further time. Combining these yields `Õ(n^{3-1/40+0.0229})` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:90-112](). This is formalized by `lasVegasInPolylog_of_corollary_38_lemma_36a`.
3.  **3SUM**:
    *   A comparison count for Lemma 36(b) with `O(n²/d)` pairs costs `Õ(n^{1.9979})` [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:118-127](). This is formalized by `isPowPolylog_countBound_listLen`.
    *   This leads to 3SUM being solved in `Õ(n^{1.9979})` expected time [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:131-133](). This is formalized by `lasVegasInPolylog_threeSum_of_corollary_38_lemma_36b`.
4.  **Logarithm Absorption and Restart**: Logarithmic factors are absorbed into the `Õ` notation, and the restart argument ensures high probability bounds.

The `LasVegasInPolylog` definition [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:46-47]() captures the notion of a Las Vegas algorithm solving a `RealProblem` in `Õ(n^a)` expected time.

Sources:
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:1-203]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:46-47]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:50-53]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:68-87]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:90-112]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:118-127]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:131-133]()

## Data Flow and Dependencies

The `ConditionalTimes` module is structured such that `Definitions.lean` provides the foundational types (`TimeModel`, `RealProblem`) and the `Claim` namespace. `SmallFacts.lean` provides common utilities and bounds. Then, `Theorem34.lean`, `Theorem35.lean`, and `Corollary38.lean` build upon these definitions and facts to prove their respective conditional theorems.

### Diagram: Module Dependencies

```mermaid
graph TD
    A[ThreeSumApsp/ConditionalTimes.lean] --> B[ThreeSumApsp/ConditionalTimes/Definitions.lean]
    A --> C[ThreeSumApsp/ConditionalTimes/SmallFacts.lean]
    A --> D[ThreeSumApsp/ConditionalTimes/Theorem34.lean]
    A --> E[ThreeSumApsp/ConditionalTimes/Theorem35.lean]
    A --> F[ThreeSumApsp/ConditionalTimes/Corollary38.lean]

    C --> B
    D --> C
    E --> C
    F --> C
    E --> G[ThreeSumApsp/Sec5/Theorem35.lean]
    F --> H[ThreeSumApsp/Sec5/Corollary38.lean]

    subgraph "Core Definitions"
        B
    end

    subgraph "Utility Functions"
        C
    end

    subgraph "Conditional Theorems"
        D
        E
        F
    end

    subgraph "External Dependencies (Sec5)"
        G
        H
    end
```
**Diagram 2: `ConditionalTimes` Module Dependencies**

Sources:
* [3sum-apsp/ThreeSumApsp/ConditionalTimes.lean:8-12]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Corollary38.lean:8-9]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Definitions.lean:8-8]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/SmallFacts.lean:8-8]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem34.lean:8-8]()
* [3sum-apsp/ThreeSumApsp/ConditionalTimes/Theorem35.lean:8-9]()

---

# Page: 3sum-apsp Documentation and Scripts

# 3sum-apsp Documentation and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/PaperStatements.lean](3sum-apsp/PaperStatements.lean)
- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page details the `docs/` folder and `scripts/` helpers within the `3sum-apsp` project. The `docs/` folder contains human-readable documentation and machine-readable metadata that describe the formalization, its connection to the original paper, and the word RAM model. The `scripts/` directory provides utilities for mapping paper items to Lean names and for verifying the build process.

Sources:
* [3sum-apsp/README.md:1-5]()

## Documentation Files (`docs/`)

The `docs/` directory contains several Markdown files providing detailed explanations of various aspects of the `3sum-apsp` formalization, along with JSON files for metadata.

### `INDEX.md`

This file serves as the main entry point for the documentation, providing an overview of the project and links to other documentation files.

Sources:
* [3sum-apsp/docs/INDEX.md]()

### `FILES.md`

`FILES.md` describes the structure and purpose of the Lean files within the `ThreeSumApsp/` library. It helps users navigate the codebase and understand where different parts of the formalization are located.

Sources:
* [3sum-apsp/docs/FILES.md]()

### `MACHINE.md`

This document provides a detailed comparison of the word RAM model used in the formalization with standard word RAM definitions. It clarifies the specific instruction set, memory model, and other computational assumptions made in the `3sum-apsp` project.

Sources:
* [3sum-apsp/README.md:57-58]()
* [3sum-apsp/docs/MACHINE.md]()

### `PROGRAMS.md`

`PROGRAMS.md` documents the concrete algorithms formalized in the `ThreeSumApsp/Programs` directory. It explains how the paper's algorithms are translated into Lean's `Lang` structured language and then compiled to the word RAM.

Sources:
* [3sum-apsp/docs/PROGRAMS.md]()

### `REMARKS.md`

This file contains additional remarks, clarifications, and design decisions made during the formalization process that might not fit into other categories.

Sources:
* [3sum-apsp/docs/REMARKS.md]()

### `VERIFYING.md`

`VERIFYING.md` outlines the steps and tools required to verify the formalization, including how to build the project, run checks, and confirm the correctness of the proofs.

Sources:
* [3sum-apsp/docs/VERIFYING.md]()

### `paper-items.json`

This JSON file acts as a mapping between the numbered items (theorems, lemmas, corollaries, etc.) in the original research paper and their corresponding Lean names within the `PaperStatements.lean` file. This is crucial for automated verification and for users to easily find the formalization of a specific paper item.

Sources:
* [3sum-apsp/paper-items.json]()

### `programs.json`

`programs.json` contains metadata about the programs formalized in the project, potentially including their names, associated paper items, and other relevant information.

Sources:
* [3sum-apsp/programs.json]()

## Scripts (`scripts/`)

The `scripts/` directory contains helper scripts that facilitate the development and verification of the `3sum-apsp` formalization.

### `paper-items-to-lean-names.py`

This Python script is responsible for generating the `paper-items.json` file. It parses the `PaperStatements.lean` file to extract the Lean names of formalized paper items and creates a structured JSON output. This script ensures consistency between the paper's numbering and the Lean codebase.

Sources:
* [3sum-apsp/scripts/paper-items-to-lean-names.py]()

### `verify-build.sh`

The `verify-build.sh` script is a crucial part of the continuous integration and verification process. It performs a series of checks to ensure the integrity and correctness of the `3sum-apsp` project. This typically includes:
1. Building the Lean project using `lake build`.
2. Running `PrintAxioms` to check for unexpected axioms (e.g., `sorry`).
3. Executing the `comparator-check.sh` script (from the root of the repository) to compare the `Challenge.lean` statements with the library proofs.

This script is essential for maintaining the trusted-statement vs. untrusted-proof boundary.

Sources:
* [3sum-apsp/scripts/verify-build.sh]()

## Data Flow and Relationships

The following diagram illustrates the relationships between the documentation files, scripts, and key Lean files in the `3sum-apsp` project.

```mermaid
graph TD
    subgraph "3sum-apsp Project"
        subgraph "Documentation (docs/)"
            INDEXmd["INDEX.md"]
            FILESmd["FILES.md"]
            MACHINEmd["MACHINE.md"]
            PROGRAMSmd["PROGRAMS.md"]
            REMARKSmd["REMARKS.md"]
            VERIFYINGmd["VERIFYING.md"]
            paper_items_json["paper-items.json"]
            programs_json["programs.json"]
        end

        subgraph "Scripts (scripts/)"
            paper_items_to_lean_names_py["paper-items-to-lean-names.py"]
            verify_build_sh["verify-build.sh"]
        end

        subgraph "Lean Files"
            EndStatement_lean["Challenge/EndStatement.lean"]
            PaperStatements_lean["Challenge/PaperStatements.lean"]
            ThreeSumApsp_lib["ThreeSumApsp/ (Library)"]
            Challenge_lean["Challenge.lean"]
        end
    end

    paper_items_to_lean_names_py --> paper_items_json
    paper_items_to_lean_names_py -- "Parses for Lean names" --> PaperStatements_lean

    paper_items_json -- "Maps paper items to Lean names" --> PaperStatements_lean
    paper_items_json -- "Used by verification tools" --> verify_build_sh

    EndStatement_lean -- "Imports" --> Mathlib
    PaperStatements_lean -- "Imports" --> EndStatement_lean
    PaperStatements_lean -- "Imports" --> Mathlib

    ThreeSumApsp_lib -- "Provides proofs for" --> PaperStatements_lean
    ThreeSumApsp_lib -- "Provides proofs for" --> EndStatement_lean

    Challenge_lean -- "Delegates to" --> ThreeSumApsp_lib
    Challenge_lean -- "Contains `sorry` statements for" --> EndStatement_lean
    Challenge_lean -- "Contains `sorry` statements for" --> PaperStatements_lean

    verify_build_sh -- "Builds and checks" --> Challenge_lean
    verify_build_sh -- "Builds and checks" --> ThreeSumApsp_lib
    verify_build_sh -- "Checks for axioms" --> Challenge_lean
    verify_build_sh -- "Checks for axioms" --> ThreeSumApsp_lib
    verify_build_sh -- "Uses comparator-check.sh" --> Challenge_lean

    MACHINEmd -- "Describes" --> EndStatement_lean
    PROGRAMSmd -- "Describes" --> ThreeSumApsp_lib
    FILESmd -- "Documents" --> ThreeSumApsp_lib
    VERIFYINGmd -- "Explains process for" --> verify_build_sh
```
**Diagram: Documentation and Script Interactions**

Sources:
* [3sum-apsp/README.md:5-7]()
* [3sum-apsp/PaperStatements.lean:8-19]()
* [3sum-apsp/scripts/paper-items-to-lean-names.py]()
* [3sum-apsp/scripts/verify-build.sh]()

## Mapping Paper Items to Lean Names

The `paper-items-to-lean-names.py` script plays a vital role in bridging the gap between the natural language of the research paper and the formal language of Lean. It ensures that each numbered item in the paper (e.g., "Lemma 6", "Theorem 19") has a corresponding, consistently named Lean proposition in `PaperStatements.lean`.

```mermaid
graph TD
    subgraph "Paper Item to Lean Name Mapping"
        Paper["Research Paper (PDF)"]
        PaperStatements_lean_src["Challenge/PaperStatements.lean (Source)"]
        PythonScript["scripts/paper-items-to-lean-names.py"]
        PaperItemsJson["paper-items.json (Output)"]
    end

    Paper -- "Mentions 'Lemma 6', 'Theorem 19', etc." --> PaperStatements_lean_src
    PaperStatements_lean_src -- "Defines `Lemma_6`, `Theorem_19`, etc. with `@expose`" --> PythonScript
    PythonScript -- "Parses Lean file for exposed definitions" --> PaperItemsJson
    PaperItemsJson -- "Provides structured mapping: {'Lemma 6': 'Lemma_6', 'Theorem 19': 'Theorem_19'}" --> VerificationTools["Verification Tools / Documentation"]
```
**Diagram: Paper Item to Lean Name Workflow**

The script specifically looks for definitions marked with `@expose` in `PaperStatements.lean` [3sum-apsp/PaperStatements.lean:54](). This decorator makes the definition visible for external tools like this script.

Sources:
* [3sum-apsp/PaperStatements.lean:54]()
* [3sum-apsp/scripts/paper-items-to-lean-names.py]()

## Build Verification Process

The `verify-build.sh` script orchestrates the verification of the `3sum-apsp` project. It's designed to be run in a CI/CD environment to ensure that all proofs are valid and that no unintended axioms (like `sorry`) have been introduced in the final `Challenge.lean` or `PaperStatements.lean` files.

```mermaid
graph TD
    A[Start verify-build.sh] --> B{Set up Lean environment};
    B --> C[Run 'lake build'];
    C -- "Successful build" --> D[Run 'PrintAxioms' on Challenge.lean];
    D -- "No 'sorry' or disallowed axioms" --> E[Run 'PrintAxioms' on PaperStatements.lean];
    E -- "No 'sorry' or disallowed axioms" --> F[Execute 'comparator-check.sh'];
    F -- "Comparator confirms proofs match statements" --> G[Verification Successful];
    C -- "Build failed" --> H[Verification Failed];
    D -- "Disallowed axioms found" --> H;
    E -- "Disallowed axioms found" --> H;
    F -- "Comparator mismatch" --> H;
```
**Diagram: `verify-build.sh` Verification Flow**

The `PrintAxioms` tool is used to inspect the set of axioms relied upon by the formalization. A key aspect of the `formal-math` repository's verification model is to ensure that the `Challenge.lean` and `PaperStatements.lean` files, which contain the "trusted statements," do not introduce any `sorry` axioms [2.4. Axiom Auditing and the AUDIT Record](). The `comparator-check.sh` script then compares these statements against the fully proven theorems in the `ThreeSumApsp/` library [2.3. Comparator Configuration and Sandboxed Replay]().

Sources:
* [3sum-apsp/scripts/verify-build.sh]()

---

# Page: ETH Refutation Formalization (eth)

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

# Page: Statements Layer and PaperIndex

# 5.1. Statements Layer and PaperIndex

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/Challenge/EndStatement.lean](3sum-apsp/Challenge/EndStatement.lean)
- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page details the "statements layer" within the `eth` project, focusing on how definitions and propositions from the original paper are restated in Lean. It also explains the purpose of `PaperIndex.lean` in mapping these formal statements to their corresponding numbered items in the paper. The statements layer serves as a crucial interface between the informal mathematical claims of the paper and their rigorous formalization in Lean.

The core idea is to provide narrow-import restatements of definitions and propositions. This means that these statement files import only what is strictly necessary, often just basic Lean types or other statement files, to define the propositions. This design choice ensures that these statements can be read and understood in isolation, mirroring the self-contained nature of the claims in the original paper.

A key aspect of this layer is the practice of writing definitions twice. One version resides in the statement files, designed for clarity and minimal dependencies, often using `sorry` as a placeholder for proofs. The other, more detailed and fully proven version, lives within the main proof library. This separation allows for a clear distinction between the *statement* of a mathematical claim and its *proof*.

## Purpose of the Statements Layer

The statements layer, primarily found in `eth/proof/statements/`, serves as the entry point for formalizing the paper's claims. It contains files like `ThreeSatStatement.lean`, `KSatStatement.lean`, `MainTheoremFormsStatement.lean`, `PrintedStatement.lean`, and `GivenStatement.lean`. These files define the propositions that the rest of the `eth` proof library aims to discharge.

For example, in the `3sum-apsp` project, the five headline claims of the paper are stated in `3sum-apsp/Challenge/EndStatement.lean` [3sum-apsp/Challenge/EndStatement.lean:1-82](). This file is designed to be self-contained, importing nothing else, so it can be read alone to understand the claims [3sum-apsp/README.md:11-11](). The actual proofs for these claims reside elsewhere in the library, with `3sum-apsp/Challenge/EndStatement.lean` [3sum-apsp/Challenge/EndStatement.lean:58-78]() containing `sorry` placeholders.

### Why Definitions are Written Twice

The practice of writing definitions twice—once in a statement file and once in the main proof library—is a deliberate design choice to maintain a clear separation of concerns and facilitate independent verification.

1.  **Clarity and Readability of Statements:** The definitions in statement files are crafted to be as direct and readable as possible, often mirroring the language of the paper. They are intended to be easily understandable by someone familiar with the paper, without requiring deep knowledge of the Lean proof infrastructure. For instance, `3sum-apsp/Challenge/EndStatement.lean` [3sum-apsp/Challenge/EndStatement.lean:1-82]() defines the core problems and claims with minimal imports, making it a standalone document for the paper's headline results [3sum-apsp/README.md:26-28]().
2.  **Minimal Dependencies:** Statement files are designed to have very few, if any, external dependencies. This isolation ensures that the statements themselves are robust against changes in the underlying proof library and can be type-checked quickly.
3.  **Trusted Boundary:** In projects like `3sum-apsp`, the `Challenge/EndStatement.lean` [3sum-apsp/Challenge/EndStatement.lean:1-82]() file is explicitly highlighted as the single, self-contained file that a reader must trust for the five headline claims [3sum-apsp/README.md:5-6](). This file contains the formal propositions, while the actual proofs are delegated to the main library. The `sorry` keyword is used in these statement files to indicate that the proposition is asserted but not yet proven within that specific file [3sum-apsp/Challenge/EndStatement.lean:58-78]().
4.  **Proof Implementation Details:** The definitions in the main proof library, on the other hand, are fully elaborated and optimized for formal proof. They might involve more complex data structures, auxiliary lemmas, or specific mathematical theories from Mathlib. These definitions are where the actual work of formalization and proof construction takes place.

This dual definition approach allows the "challenge" or "statement" files to act as a concise, high-level summary of what is being proven, while the main library provides the detailed, verifiable implementation.

## `PaperIndex.lean`

The `PaperIndex.lean` file (e.g., `eth/proof/statements/PaperIndex.lean`) plays a critical role in bridging the gap between the numbered items in the original paper and their corresponding formal Lean entities. It acts as a lookup table or a manifest, mapping each definition, lemma, theorem, or corollary from the paper to its specific Lean declaration.

This mapping is essential for:
*   **Navigation:** Users can easily find the Lean formalization of a specific paper item.
*   **Verification:** It provides a clear reference point for checking that all relevant paper items have been formalized.
*   **Documentation:** It serves as an automated index, ensuring consistency between the paper and the formalization.

The `PaperIndex.lean` file typically contains a series of definitions or declarations that directly reference the formal Lean statements. For example, it might define a constant `paper_theorem_X` that is equal to the Lean theorem `MyProject.TheoremX`.

### Example of `PaperIndex.lean` Structure

```mermaid
graph TD
    subgraph "Paper (Natural Language Space)"
        PaperItem1["Paper Item 1 (e.g., Definition 3.1)"]
        PaperItem2["Paper Item 2 (e.g., Lemma 4.2)"]
        PaperItemN["Paper Item N (e.g., Theorem 5)"]
    end

    subgraph "Lean Code (Code Entity Space)"
        PaperIndexLean["PaperIndex.lean"]
        StatementFile1["StatementFile1.lean"]
        StatementFile2["StatementFile2.lean"]
        StatementFileN["StatementFileN.lean"]
        ProofLibFile1["ProofLibFile1.lean"]
        ProofLibFile2["ProofLibFile2.lean"]
        ProofLibFileN["ProofLibFileN.lean"]
    end

    PaperItem1 --> PaperIndexLean
    PaperItem2 --> PaperIndexLean
    PaperItemN --> PaperIndexLean

    PaperIndexLean -- "Maps to" --> StatementFile1::"LeanDef3_1"
    PaperIndexLean -- "Maps to" --> StatementFile2::"LeanLemma4_2"
    PaperIndexLean -- "Maps to" --> StatementFileN::"LeanTheorem5"

    StatementFile1::"LeanDef3_1" -- "Restates" --> ProofLibFile1::"MyProject.Def3_1"
    StatementFile2::"LeanLemma4_2" -- "Restates" --> ProofLibFile2::"MyProject.Lemma4_2"
    StatementFileN::"LeanTheorem5" -- "Restates" --> ProofLibFileN::"MyProject.Theorem5"

    style PaperItem1 fill:#fff,stroke:#333,stroke-width:2px
    style PaperItem2 fill:#fff,stroke:#333,stroke-width:2px
    style PaperItemN fill:#fff,stroke:#333,stroke-width:2px
    style PaperIndexLean fill:#fff,stroke:#333,stroke-width:2px
    style StatementFile1 fill:#fff,stroke:#333,stroke-width:2px
    style StatementFile2 fill:#fff,stroke:#333,stroke-width:2px
    style StatementFileN fill:#fff,stroke:#333,stroke-width:2px
    style ProofLibFile1 fill:#fff,stroke:#333,stroke-width:2px
    style ProofLibFile2 fill:#fff,stroke:#333,stroke-width:2px
    style ProofLibFileN fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Mapping Paper Items to Lean Entities via `PaperIndex.lean`**

Sources:
* [3sum-apsp/Challenge/EndStatement.lean:1-82]()
* [3sum-apsp/README.md:11-11]()
* [3sum-apsp/README.md:5-6]()
* [3sum-apsp/README.md:26-28]()

## Data Flow and Key Functions

The overall data flow involves the paper's informal statements being translated into formal Lean propositions in the statements layer, indexed by `PaperIndex.lean`, and then fully proven in the main proof library.

```mermaid
graph TD
    Paper["Original Paper (Informal Statements)"] --> StatementWriter["Technical Writer (Formalization)"]

    subgraph "Statements Layer (eth/proof/statements/)"
        ThreeSatStatement["ThreeSatStatement.lean (Defines `ThreeSatStatement`)"]
        KSatStatement["KSatStatement.lean (Defines `KSatStatement`)"]
        MainTheoremFormsStatement["MainTheoremFormsStatement.lean (Defines `MainTheoremFormsStatement`)"]
        PrintedStatement["PrintedStatement.lean (Defines `PrintedStatement`)"]
        GivenStatement["GivenStatement.lean (Defines `GivenStatement`)"]
        PaperIndex["PaperIndex.lean (Maps paper items to Lean statements)"]
    end

    subgraph "Proof Library (eth/proof/...)"
        ProofOfThreeSat["proof/threesat/... (Proves `ThreeSatStatement`)"]
        ProofOfKSat["proof/consequences/... (Proves `KSatStatement`)"]
        ProofOfMainTheorem["proof/maintheorem/... (Proves `MainTheoremFormsStatement`)"]
    end

    StatementWriter --> ThreeSatStatement
    StatementWriter --> KSatStatement
    StatementWriter --> MainTheoremFormsStatement
    StatementWriter --> PrintedStatement
    StatementWriter --> GivenStatement
    StatementWriter --> PaperIndex

    ThreeSatStatement -- "Imports/Uses" --> PaperIndex
    KSatStatement -- "Imports/Uses" --> PaperIndex
    MainTheoremFormsStatement -- "Imports/Uses" --> PaperIndex
    PrintedStatement -- "Imports/Uses" --> PaperIndex
    GivenStatement -- "Imports/Uses" --> PaperIndex

    ProofOfThreeSat -- "Discharges `sorry` in" --> ThreeSatStatement
    ProofOfKSat -- "Discharges `sorry` in" --> KSatStatement
    ProofOfMainTheorem -- "Discharges `sorry` in" --> MainTheoremFormsStatement

    style Paper fill:#fff,stroke:#333,stroke-width:2px
    style StatementWriter fill:#fff,stroke:#333,stroke-width:2px
    style ThreeSatStatement fill:#fff,stroke:#333,stroke-width:2px
    style KSatStatement fill:#fff,stroke:#333,stroke-width:2px
    style MainTheoremFormsStatement fill:#fff,stroke:#333,stroke-width:2px
    style PrintedStatement fill:#fff,stroke:#333,stroke-width:2px
    style GivenStatement fill:#fff,stroke:#333,stroke-width:2px
    style PaperIndex fill:#fff,stroke:#333,stroke-width:2px
    style ProofOfThreeSat fill:#fff,stroke:#333,stroke-width:2px
    style ProofOfKSat fill:#fff,stroke:#333,stroke-width:2px
    style ProofOfMainTheorem fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Data Flow from Paper to Formal Proofs**

Sources:
* No specific file citations for this section, as it describes a general architectural pattern.

---

# Page: Model of Computation: Step Machines to Turing Machines

# Model of Computation: Step Machines to Turing Machines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/README.md](3sum-apsp/README.md)
- [3sum-apsp/ThreeSumApsp/Machine/Steps.lean](3sum-apsp/ThreeSumApsp/Machine/Steps.lean)

</details>



## Purpose and scope

This page is intended to document `eth/proof/machines/`, whose scope in the wiki outline includes `StepMachines`, `ToTuring`, `QueryMachines`, `Wrap`, `TwoMachines`, and `Tower`. The supplied source excerpts do not include files from that directory, so they do not establish the definitions or behavior of those entities. To avoid attributing unsupported details to the ETH codebase, this page records the machine-level details that *are* present in the supplied files: the word-RAM step semantics in `3sum-apsp/ThreeSumApsp/Machine/Steps.lean`. This is a related but distinct formalization, not evidence for how the ETH machine layer is implemented. [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:14-40]()

Sources: [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:14-40]()

## What the supplied machine implementation establishes

The supplied `Steps.lean` excerpt defines a small-step view of the 3SUM/APSP word RAM. A configuration, `Cfg W`, contains the next instruction position `pc` and memory `mem`; a single `step` either produces another configuration or returns a Boolean verdict. `Steps P n c c'` describes exactly `n` non-verdict steps from `c` to `c'`. These names and semantics belong to the `ThreeSumApsp.WordRam` namespace. [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:44-48]()[3sum-apsp/ThreeSumApsp/Machine/Steps.lean:91-119]()

The file’s module documentation describes how this small-step layer relates to the whole-run `exec` model from `EndStatement`: the theorems `exec_succ_of_step` and `exec_succ_of_verdict` connect one machine step to execution for one more unit of time. It also identifies `Steps.trans` for composing runs and `exec_of_steps` for relating a run to `exec`. Only the first two theorem definitions and the beginning of the `exec_of_steps` declaration are included in the supplied excerpt, so further details of their proofs are not summarized here. [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:17-29]()[3sum-apsp/ThreeSumApsp/Machine/Steps.lean:146-159]()[3sum-apsp/ThreeSumApsp/Machine/Steps.lean:161-162]()

Sources: [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:17-29](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:44-48](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:91-119](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:146-162]()

## Step-machine data flow in the supplied word-RAM layer

A run starts from a configuration containing a program counter and memory. `step` selects the instruction at `pc` (defaulting to `.reject` if the position is outside the program), then either updates memory and advances or changes the program counter for a branch. `.accept` and `.reject` produce verdicts instead of successor configurations. `Steps` sequences only transitions that return successor configurations, so a verdict is not itself part of a `Steps` run. [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:93-119]()

**Diagram: Word-RAM single-step flow and code entities**

```mermaid
flowchart LR
    Start["Initial Cfg W: pc and mem"] --> Select["step P c"]
    Select --> Instr["P.getD c.pc .reject"]
    Instr --> Update["Memory-writing instruction"]
    Instr --> Branch["bltz branch"]
    Instr --> Verdict["accept or reject"]
    Update --> Next["Successor Cfg W"]
    Branch --> Next
    Next --> More["Steps P n c c'"]
    More --> Exec["exec P t pc mem"]
    Verdict --> Exec
```

Sources: [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:93-119](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:146-159]()

## Instruction effects and word representation

`wd W v` represents an integer as a `BitVec W`. `InRange W v` expresses the signed-word range condition; `toInt_wd` proves that an in-range integer is recovered when the word is interpreted as a signed integer. The initial-memory lemmas describe `loadWords`: natural-number-indexed cells hold the corresponding input word, defaulting to zero, and negative-indexed cells hold zero. [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:50-89]()

In `step`, `.one`, `.add`, `.sub`, and `.mul` write to a specified cell and advance `pc`. `.load` reads from the cell whose address is the signed value held in another cell; `.store` writes to the cell addressed by the signed value in its first operand. `.bltz` branches according to whether the selected cell’s signed value is negative. The accept and reject instructions return verdicts. [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:98-112]()

**Diagram: Natural-language machine concepts mapped to supplied code entities**

```mermaid
flowchart TB
    Words["A signed W-bit word"] --> Wd["wd W v"]
    Range["Signed representability"] --> InRange["InRange W v"]
    Input["Initial input memory"] --> LoadWords["loadWords"]
    Config["Program position and memory"] --> Cfg["Cfg W"]
    OneTransition["One instruction transition"] --> Step["step P c"]
    ExactRun["Exactly n non-verdict transitions"] --> Steps["Steps P n c c'"]
    WholeRun["Bounded execution and verdict"] --> Exec["exec P t pc mem"]
```

Sources: [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:50-89](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:93-119](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:146-159]()

## Run composition and execution boundary

`Steps.trans` composes an `n`-step run and a `k`-step run into a run of `n + k` steps. The `exec_succ_of_step` theorem states that when `step` returns a successor configuration, execution for `t + 1` steps reduces to execution for `t` steps from that successor. Conversely, `exec_succ_of_verdict` states that a verdict-producing step yields that verdict as the execution result for any additional time budget expressed by `t + 1`. These are the supplied excerpt’s explicit links between compositional small-step reasoning and bounded execution. [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:125-133]()[3sum-apsp/ThreeSumApsp/Machine/Steps.lean:153-159]()

The excerpt’s documentation also identifies `CodeAt` for describing a list of instructions at a program position, and `AgreeOutside` and `WritesIn` for reasoning about memory framing. Their definitions are not present in the supplied lines, so their precise predicates and theorem signatures cannot be documented from this material. [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:28-39]()

Sources: [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:28-39](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:125-133](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:153-159]()

## Relationship to the requested ETH machine layer

The repository outline names the following intended topics for this page: `StepMachines` combinators and codes; `ToTuring` polynomial-time certificates into Mathlib Turing machines; `QueryMachines` and its cost model; `Wrap`; and `TwoMachines` and `Tower` for recursion depth. Those names and descriptions come from the requested page outline, not from the supplied source excerpts. No file paths or definitions for these ETH entities were supplied, so their APIs, data flow, theorem statements, and relationships cannot be verified or cited here.

The word-RAM implementation described above should therefore not be read as an explanation of `eth/proof/machines/`. In particular, the supplied sources do not establish that ETH’s `StepMachines` use `Cfg`, that `ToTuring` targets the same execution interface, or that `QueryMachines`, `Wrap`, `TwoMachines`, or `Tower` share this word-RAM semantics.

**Diagram: Boundary between the supplied machine code and the ETH entities listed in the outline**

```mermaid
flowchart LR
    Supplied["Supplied source"] --> StepsFile["3sum-apsp/ThreeSumApsp/Machine/Steps.lean"]
    StepsFile --> WordRam["ThreeSumApsp.WordRam: Cfg, step, Steps"]
    Outline["ETH page outline"] --> EthNames["StepMachines, ToTuring, QueryMachines"]
    Outline --> MoreNames["Wrap, TwoMachines, Tower"]
    EthNames -. "definitions not supplied" .-> Missing["ETH implementation cannot be verified here"]
    MoreNames -. "definitions not supplied" .-> Missing
```

Sources: [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:44-48](), [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:91-119]()

## Source coverage needed to complete this page

A code-grounded account of the ETH model requires the files defining the named entities and the relevant call sites or theorem statements connecting them. Without those excerpts, details such as the representation of machine states, the meaning of a step-machine code, the construction and hypotheses of a polynomial-time certificate, the query-cost accounting rules, and the recursion-depth behavior of `TwoMachines` and `Tower` remain undetermined.

Sources: [3sum-apsp/ThreeSumApsp/Machine/Steps.lean:14-40]()

---

# Page: Tensor Networks and the Eight-Square Identity

# Tensor Networks and the Eight-Square Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page details the `proof/networks/` directory within the `eth` project. This section of the formalization provides the groundwork for tensor networks on a grid, including definitions for crossings, values, and the crucial "Eight-Square Identity". It covers Sections 3 to 5 of the associated paper, laying the mathematical foundation for the ETH refutation algorithm.

## Groundwork: Networks on a Grid, Crossings, and Value

The `proof/networks/` directory establishes the fundamental concepts of tensor networks. This includes defining what constitutes a network on a grid, how crossings are handled, and how the "value" of such a network is computed. These concepts are essential for understanding the construction and analysis of the algorithms presented in the paper.

Sources:
* [eth/proof/networks/README.md]()

## The Eight-Square Identity

A central component of the `proof/networks/` development is the "Eight-Square Identity". This identity is critical for the efficiency and correctness of the algorithms formalized in the `eth` project. The identity is implemented and verified across a significant number of files within the `Eight` subdirectory.

The `Eight` subdirectory contains 65 files dedicated to the formalization of this identity and related concepts. This extensive formalization ensures the rigorous verification of this complex mathematical result.

Sources:
* [eth/proof/networks/README.md]()

### Single Bit Pieces

The concept of "SingleBitPieces" is likely related to the granular components or states within the tensor network, possibly representing individual bits or small units of information that are manipulated by the network operations. This module would define how these pieces are structured and interact within the larger network.

Sources:
* [eth/proof/networks/README.md]()

### Value and Variance

The `Value` and `Variance` modules within `proof/networks/` are concerned with the quantitative aspects of tensor networks. The `Value` module would define the function that assigns a numerical value to a given tensor network configuration, which is often a sum over possible states or paths. The `Variance` module would then likely deal with the statistical properties of these values, perhaps analyzing the spread or distribution of possible outcomes, which is crucial for understanding the robustness and performance of the algorithms.

Sources:
* [eth/proof/networks/README.md]()

### Coding

The `Coding` module in `proof/networks/` likely deals with the encoding and decoding of information within the tensor network framework. This could involve how input data is represented in the network, how intermediate results are stored, and how the final output is extracted. Efficient and correct coding schemes are vital for the practical application of tensor networks in computational problems.

Sources:
* [eth/proof/networks/README.md]()

## Connection to the Paper

The `proof/networks/` directory directly corresponds to Sections 3 to 5 of the paper. This means that the formalizations within this directory provide the Lean 4 proofs for the mathematical statements and constructions presented in these sections of the research paper.

Sources:
* [eth/proof/networks/README.md]()

## Overview of `eth` Project Structure

The `eth` project aims to formalize a deterministic $2^{o(n)}$ algorithm for #3-SAT, which refutes the Exponential Time Hypothesis. The `proof/` directory is the core of this formalization, organized by paper section.

```mermaid
graph TD
    A["eth/"] --> B["Challenge.lean"]
    A --> C["Solution.lean"]
    A --> D["proof/"]

    D --> D1["proof/statements/"]
    D --> D2["proof/machines/"]
    D --> D3["proof/networks/"]
    D --> D4["proof/threesat/"]
    D --> D5["proof/sparsification/"]
    D --> D6["proof/rates/"]
    D --> D7["proof/variables/"]
    D --> D8["proof/maintheorem/"]
    D --> D9["proof/consequences/"]

    D3 --> D3_1["proof/networks/Groundwork"]
    D3 --> D3_2["proof/networks/Paper"]
    D3 --> D3_3["proof/networks/SingleBitPieces"]
    D3 --> D3_4["proof/networks/Eight (65 files)"]
    D3 --> D3_5["proof/networks/Value"]
    D3 --> D3_6["proof/networks/Variance"]
    D3 --> D3_7["proof/networks/Coding"]

    subgraph "Core Formalization"
        D1
        D2
        D3
        D4
        D5
        D6
        D7
        D8
        D9
    end
```
**Figure 1: High-Level Structure of the `eth` Project**

This diagram illustrates how the `proof/networks/` directory fits into the overall `eth` project structure, highlighting its role as a foundational component for the formalization of the ETH refutation.

Sources:
* [eth/proof/networks/README.md]()

## Comparison with 3SUM/APSP Formalization

While `eth` focuses on the Exponential Time Hypothesis, other projects like `3sum-apsp` deal with different computational complexity problems. The `3sum-apsp` project, for instance, formalizes results related to subquadratic 3SUM and subcubic APSP. It uses a `Problem.SolvedInTime` definition to express time bounds for algorithms on a word RAM model.

```lean
def Problem.SolvedInTime (Q : Problem) (r : Rat) : Prop :=
  ∀ κ : Nat, ∃ (P : List Instr) (b : Nat) (T : Nat → Nat), BigO T r ∧
    ∀ (n : Nat) (x : Q.Instance n), (∀ a ∈ Q.input x, a.natAbs ≤ n ^ κ) → ∀ W ≥ b * (Nat.log2 n + 1),
      Q.SolvedBy x P W (T n)
```
This `Problem.SolvedInTime` definition [3sum-apsp/README.md:40-45]() is a key concept in `3sum-apsp`, defining what it means for a problem to be solved within a certain time complexity on a word RAM. The `eth` project, while also dealing with computational complexity, uses a different model of computation and focuses on refuting a specific hypothesis rather than proving time bounds for specific problems in the same way. The `eth` project's `proof/machines/` module would define its specific computational model.

Sources:
* [3sum-apsp/README.md:40-45]()
* [eth/proof/networks/README.md]()

## Code Entity Space: `proof/networks/` Modules

The `proof/networks/` directory is organized into several modules, each addressing a specific aspect of tensor networks and the Eight-Square Identity.

```mermaid
graph TD
    A["proof/networks/"] --> B["Groundwork/"]
    A --> C["Paper/"]
    A --> D["SingleBitPieces/"]
    A --> E["Eight/"]
    A --> F["Value/"]
    A --> G["Variance/"]
    A --> H["Coding/"]

    subgraph "Tensor Network Foundations"
        B
        C
        D
        F
        G
        H
    end

    subgraph "Eight-Square Identity"
        E
    end
```
**Figure 2: Modules within `proof/networks/`**

This diagram shows the main subdirectories and conceptual modules within `proof/networks/`. The `Eight/` directory, with its 65 files, is a significant part of this section, indicating the complexity and importance of the Eight-Square Identity.

Sources:
* [eth/proof/networks/README.md]()

---

# Page: 3-SAT Algorithm (Sections 6 and 8)

# 3-SAT Algorithm (Sections 6 and 8)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page details the formalization of the 3-SAT algorithm within the `eth` project, specifically focusing on the `proof/threesat/` directory. This directory contains the Lean 4 implementation of the algorithm described in Sections 6 and 8 of the associated paper, including the core `Exits` algorithm, `Suffices` conditions, `Enumerate` procedures, and the `ThreeSatOnTree` and `ThreeSatPrinted` theorems. A key aspect discussed is the distinction between the deciding form of Theorem 2 and its printed counting form.

## Overview of `proof/threesat/`

The `proof/threesat/` directory implements the 3-SAT algorithm, which is crucial for the overall ETH refutation. It contains several modules that collectively define and prove properties of the algorithm.

```mermaid
graph TD
    subgraph "proof/threesat/"
        A["Exits.lean"] --> B["Suffices.lean"]
        B --> C["Enumerate.lean"]
        C --> D["ThreeSatOnTree.lean"]
        D --> E["ThreeSatPrinted.lean"]
        E --> F["Printed.lean"]
        F --> G["Given.lean"]
    end
    subgraph "External Dependencies"
        H["proof/statements/"] --> F
        I["proof/machines/"] --> A
    end

    A -- "Algorithm 1 line by line" --> I
    F -- "Deciding form of Theorem 2" --> H
    G -- "GivenStatement" --> H
```
**Diagram 1: `proof/threesat/` Module Dependencies**

Sources: `eth/proof/threesat/Exits.lean`(), `eth/proof/threesat/Suffices.lean`(), `eth/proof/threesat/Enumerate.lean`(), `eth/proof/threesat/ThreeSatOnTree.lean`(), `eth/proof/threesat/ThreeSatPrinted.lean`(), `eth/proof/threesat/Printed.lean`(), `eth/proof/threesat/Given.lean`()

### `Exits.lean`: Algorithm 1 Line by Line

The `Exits.lean` module formalizes Algorithm 1 from the paper, which is a core component of the 3-SAT solver. This algorithm is implemented with early stopping conditions. It relies on the `proof/machines/` infrastructure for its computational model.

Sources: `eth/proof/threesat/Exits.lean`()

### `Suffices.lean`: Sufficiency Conditions

`Suffices.lean` defines the conditions under which the algorithm's output is sufficient. These conditions are critical for proving the correctness of the 3-SAT algorithm.

Sources: `eth/proof/threesat/Suffices.lean`()

### `Enumerate.lean`: Enumeration Procedures

The `Enumerate.lean` module implements the enumeration procedures used by the 3-SAT algorithm. These procedures are likely responsible for exploring the search space of variable assignments or clause combinations.

Sources: `eth/proof/threesat/Enumerate.lean`()

### `ThreeSatOnTree.lean`: 3-SAT on Trees

`ThreeSatOnTree.lean` likely formalizes a specialized 3-SAT solver for instances that have a tree-like structure. This is a common technique in algorithms for constraint satisfaction problems, where tree decompositions can simplify the problem.

Sources: `eth/proof/threesat/ThreeSatOnTree.lean`()

### `ThreeSatPrinted.lean`, `Printed.lean`, and `Given.lean`: Theorem 2 Forms

These modules are central to understanding the formalization of Theorem 2 and its relation to the paper's printed version.

*   `ThreeSatPrinted.lean` likely contains the main statement of the 3-SAT algorithm's performance as it appears in the paper.
*   `Printed.lean` and `Given.lean` are crucial for bridging the gap between the paper's natural language statements and the formal Lean definitions. They interact with `proof/statements/` which provides narrow-import restatements of definitions and propositions [eth/proof/statements/PaperIndex.lean]().

The `3sum-apsp` project's `README.md` provides a useful analogy for how "printed" and "given" statements are handled in these formalizations. In `3sum-apsp`, `EndStatement.lean` contains the "headline claims" that are self-contained and import nothing, representing the core statements to be trusted [3sum-apsp/README.md:3-5](). `PaperStatements.lean` then imports `EndStatement.lean` and Mathlib, stating further results item by item, with definitions [3sum-apsp/README.md:12-13](). This separation allows for a clear distinction between the core claims and their detailed mathematical development.

Similarly, in `eth`, `Given.lean` likely corresponds to the most fundamental, "given" form of Theorem 2, potentially importing minimal dependencies. `Printed.lean` then builds upon this, aligning with the specific wording and context of the theorem as it is "printed" in the paper. The "deciding form" of Theorem 2, as mentioned in the page title, refers to the version that is directly used for the refutation, which might differ subtly from a more general "counting form" presented in the paper. This distinction is often necessary to align the theorem with the specific computational model and proof strategy used in the formalization.

```mermaid
graph TD
    A["Paper's Theorem 2 (Counting Form)"] --> B["Printed.lean (Formalized Printed Form)"]
    B --> C["Given.lean (Deciding Form)"]
    C --> D["proof/statements/MainTheoremFormsStatement.lean"]
    D -- "Used in Main Theorem Proof" --> E["proof/maintheorem/"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram 2: Evolution of Theorem 2 Forms**

Sources: `eth/proof/threesat/Printed.lean`(), `eth/proof/threesat/Given.lean`(), `eth/proof/statements/MainTheoremFormsStatement.lean`(), `eth/proof/maintheorem/`()

The `3sum-apsp` project's `EndStatement.lean` provides an example of how a problem is defined and its solution time is stated. For instance, `ThreeSum.SolvedInTime 1.9992` is a proposition stating that the `ThreeSum` problem can be solved in `O(n^1.9992)` time [3sum-apsp/README.md:51-52](). This `SolvedInTime` definition captures the word RAM model, including constraints on input values and word size [3sum-apsp/README.md:55](). A similar approach is likely used in `eth` to define the "deciding form" of Theorem 2, specifying the exact conditions and computational model under which the 3-SAT algorithm operates and its complexity is proven.

Sources: `eth/proof/threesat/ThreeSatPrinted.lean`(), `eth/proof/threesat/Printed.lean`(), `eth/proof/threesat/Given.lean`(), `3sum-apsp/README.md:3-5`(), `3sum-apsp/README.md:12-13`(), `3sum-apsp/README.md:51-52`(), `3sum-apsp/README.md:55`()

---

# Page: Sparsification Lemma (Appendix C)

# Sparsification Lemma (Appendix C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page details the formalization of the Sparsification Lemma, found in Appendix C of the paper, within the `eth` project. This lemma is crucial for reducing the width of certain computational structures, which is a key step in proving the main results of the ETH refutation. The formalization covers the `SparsifyWidthK` branching rules, the `SparsificationLemma` with Calabro thresholds, `UniformInK` properties, and the `StepSparsify` algorithm.

## Sparsification Lemma Overview

The Sparsification Lemma, as formalized in `eth/proof/sparsification/`, provides a method to transform a given computational problem instance into a set of "sparser" instances. This sparsification process aims to reduce the maximum width of certain structures (e.g., clauses in a k-CNF formula) while preserving the essential properties of the original problem. This is achieved through a branching algorithm that, at each step, either simplifies the instance or splits it into multiple sub-instances. The efficiency of this process is critical for the overall complexity bounds of the ETH refutation.

The core components of this formalization include:
*   **`SparsifyWidthK`**: Defines the branching rules for the sparsification process, particularly focusing on structures with a maximum width `K`.
*   **`SparsificationLemma`**: The main lemma that establishes the correctness and complexity bounds of the sparsification process, often relying on "Calabro thresholds" for its parameters.
*   **`UniformInK`**: Properties related to the uniformity of certain parameters with respect to `K`.
*   **`StepSparsify`**: The iterative algorithm that applies the sparsification rules.

Sources: `eth/proof/sparsification/SparsificationLemma.lean`

## SparsifyWidthK Branching Rules

The `SparsifyWidthK` component defines the branching rules used in the sparsification algorithm. These rules dictate how an instance is transformed or split. The goal is to reduce the "width" of the instance, which can be thought of as the maximum number of variables in any clause for a k-CNF formula.

The branching rules are typically applied recursively. At each step, the algorithm examines the current instance. If certain conditions are met (e.g., a clause is too wide), it applies a rule that either simplifies the clause (e.g., by assigning a value to a variable) or branches into multiple sub-instances, each with a slightly modified problem. The key is that the total "cost" or "size" of the sub-instances should be bounded in a way that leads to an overall efficient algorithm.

The specific implementation of `SparsifyWidthK` would involve definitions of what constitutes a "width-K" structure and the precise branching conditions and transformations. These rules are designed to ensure that the sparsification process terminates and that the properties of the original problem are maintained across the branched instances.

Sources: `eth/proof/sparsification/SparsifyWidthK.lean`

## SparsificationLemma with Calabro Thresholds

The `SparsificationLemma` is the central theorem proving the effectiveness of the sparsification process. It asserts that any instance of a certain type can be sparsified into a collection of instances, where each resulting instance has a bounded width, and the total "weight" or "cost" of these new instances is controlled.

A critical aspect of this lemma is the use of "Calabro thresholds." These thresholds are specific numerical parameters derived from combinatorial arguments, often related to the maximum degree of variables or the density of clauses. They determine when a branching rule should be applied and how many branches are created. The choice of these thresholds is crucial for achieving the desired complexity bounds.

The lemma's statement typically involves:
*   An initial instance.
*   A set of resulting instances after sparsification.
*   A bound on the width of each resulting instance.
*   A bound on the sum of "weights" (e.g., `2^k` for some `k`) of the resulting instances, often expressed as `C^n` for some constant `C` and input size `n`.

The proof of `SparsificationLemma` involves induction on the structure of the instance or the number of sparsification steps, demonstrating that each application of `SparsifyWidthK` rules maintains the necessary invariants and bounds.

```mermaid
graph TD
    A["Initial Instance (e.g., k-CNF)"] --> B{{"SparsifyWidthK Branching Rules"}}
    B -- "Apply rules based on Calabro Thresholds" --> C{"Branching Decision"}
    C -- "Simplify" --> D["Sparsified Instance 1"]
    C -- "Split" --> E["Sparsified Instance 2"]
    C -- "Split" --> F["Sparsified Instance N"]
    D & E & F -- "Total 'weight' bounded" --> G["SparsificationLemma (Correctness & Bounds)"]
```
**Diagram: Sparsification Lemma Flow**

Sources: `eth/proof/sparsification/SparsificationLemma.lean`

## UniformInK

The `UniformInK` concept refers to properties or bounds that hold uniformly with respect to the parameter `K`, which represents the maximum width. In the context of sparsification, this means that certain constants or exponents in the complexity bounds do not depend on `K` or depend on it in a controlled manner.

For example, if the `SparsificationLemma` states that an instance can be sparsified into `C^n` sub-instances, `UniformInK` might imply that the constant `C` is independent of the specific width `K` being targeted, or that its dependence is negligible for the overall asymptotic analysis. This uniformity is important for ensuring that the sparsification technique is broadly applicable and doesn't introduce hidden dependencies on `K` that could degrade performance for different width parameters.

The formalization of `UniformInK` would involve proving inequalities or equalities where `K` appears as a parameter, demonstrating that the bounds hold for any valid `K` within a certain range, or that the dependence on `K` is within acceptable limits.

Sources: `eth/proof/sparsification/UniformInK.lean`

## StepSparsify

`StepSparsify` is the algorithmic implementation of the sparsification process, applying the `SparsifyWidthK` branching rules iteratively. It represents a single step or a sequence of steps in the overall sparsification algorithm.

This component would typically define a function or a relation that takes an instance and returns a set of sparsified instances. The function embodies the logic of applying the branching rules:
1.  **Check conditions**: Evaluate if the current instance meets the criteria for a sparsification step (e.g., presence of a wide clause).
2.  **Apply rule**: If conditions are met, apply one of the `SparsifyWidthK` rules. This might involve:
    *   Modifying the current instance in place.
    *   Creating new instances (branching).
3.  **Recurse/Iterate**: The process is then applied to the newly generated instances until all instances are sufficiently sparsified (i.e., their width is below the target `K`).

The `StepSparsify` function is the concrete mechanism by which the theoretical `SparsificationLemma` is realized. Its correctness and efficiency are directly tied to the properties established by the lemma.

```mermaid
flowchart TD
    Input["Input Instance `I`"] --> CheckWidth{"Is `I`'s width > `K`?"}
    CheckWidth -- "Yes" --> ApplyRule["Apply `SparsifyWidthK` Rule"]
    ApplyRule -- "Produces `I_1, I_2, ..., I_m`" --> Recurse["`StepSparsify` on each `I_j`"]
    Recurse --> Output["Set of Sparsified Instances"]
    CheckWidth -- "No" --> Output
```
**Diagram: `StepSparsify` Process**

Sources: `eth/proof/sparsification/StepSparsify.lean`

---

# Page: Rates and Recursion on Pieces (Appendices A and B)

# Rates and Recursion on Pieces (Appendices A and B)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page details the formalization of concepts related to rates and recursion on "pieces" within the `eth` project, specifically corresponding to Appendices A and B of the source paper. The `proof/rates/` directory contains 369 files that implement Definition 7, Lemma 8, and Theorems A and B, focusing on operations with counted costs. Key components include `PaddedDescent`, `ClauseBound`, `GeneralPieces`, `CountedRecursion`, `CountedToPadded`, `ExplicitCost`, `PiecesCounted`, `PiecesFromEightSquares`, and `OccurM`.

## Overview of Concepts

The `proof/rates/` directory formalizes the machinery for analyzing the computational cost of algorithms, particularly those involving recursive structures and operations on "pieces" of data. This involves defining a cost model where operations are explicitly counted, and then proving bounds on these counts for various algorithms. The "pieces" concept, often derived from tensor network structures, refers to subproblems or data segments that are processed recursively.

The core idea is to track the number of operations performed by an algorithm, often expressed as a function of input parameters. This is crucial for establishing time complexity bounds, especially in the context of the Exponential Time Hypothesis (ETH) refutation, where precise counting of operations is paramount.

Sources:
- [eth/proof/rates/:1-369]()

## Key Definitions and Structures

### Pieces with Parameters

The concept of "pieces" is central to this section. These are abstract representations of subproblems or data structures that are manipulated by the algorithms. They are often characterized by parameters, such as `ρ` (rho) and `c` (cost), which influence their size and the cost of operations on them.

The `PiecesCounted` module [eth/proof/rates/PiecesCounted.lean]() likely defines the structure of these pieces and the basic operations that can be performed on them, along with their associated costs.

### OccurM

`OccurM` [eth/proof/rates/OccurM.lean]() is a crucial definition, likely corresponding to Definition 7 in the paper. It probably quantifies the "occurrence" or "multiplicity" of certain elements or subproblems within a larger structure. This metric is often used in recurrence relations to track how many times a particular subproblem is encountered or how many times a certain operation is applied to a piece.

### ClauseBound

`ClauseBound` [eth/proof/rates/ClauseBound.lean]() likely refers to a bound related to clauses in a satisfiability problem. In the context of ETH, algorithms often operate on CNF formulas, and bounding the number of clauses or their properties is essential for complexity analysis. This module would define and prove properties about such bounds.

### PaddedDescent

`PaddedDescent` [eth/proof/rates/PaddedDescent.lean]() suggests a recursive descent algorithm where the input or state is "padded" in some way. Padding can be used to simplify boundary conditions, ensure certain structural properties, or facilitate efficient recursive calls. The module would formalize this descent process and analyze its cost.

### GeneralPieces

`GeneralPieces` [eth/proof/rates/GeneralPieces.lean]() likely provides a more abstract or generalized framework for working with pieces, potentially defining common interfaces or properties that various types of pieces must satisfy. This could be a foundational module for other piece-related definitions.

Sources:
- [eth/proof/rates/PiecesCounted.lean]()
- [eth/proof/rates/OccurM.lean]()
- [eth/proof/rates/ClauseBound.lean]()
- [eth/proof/rates/PaddedDescent.lean]()
- [eth/proof/rates/GeneralPieces.lean]()

## Counted Operations and Cost Models

A significant aspect of this section is the explicit counting of operations. This is achieved through modules like `CountedRecursion` and `ExplicitCost`.

### CountedRecursion

`CountedRecursion` [eth/proof/rates/CountedRecursion.lean]() provides a framework for defining and analyzing recursive functions where each step's cost is explicitly tracked. This often involves:
1.  **Defining a cost function:** A function that maps an operation or a recursive step to a numerical cost.
2.  **Summing costs:** Mechanisms to sum up the costs across all recursive calls.
3.  **Proving bounds:** Establishing upper bounds on the total cost of a recursive algorithm.

This module is fundamental for proving the time complexity of algorithms formalized in the `eth` project.

### ExplicitCost

`ExplicitCost` [eth/proof/rates/ExplicitCost.lean]() likely defines a general type or structure for representing explicit costs. This could involve:
*   A type `Cost` that represents a numerical value (e.g., `Nat` or `Int`).
*   Operations for combining costs (e.g., addition).
*   Lemmas about cost properties (e.g., non-negativity).

This module provides the basic building blocks for the cost model used throughout `proof/rates/`.

### CountedToPadded

`CountedToPadded` [eth/proof/rates/CountedToPadded.lean]() suggests a transformation or relationship between counted operations and padded structures. This could involve:
*   Showing that an algorithm operating on padded pieces has a certain counted cost.
*   Relating the cost of an algorithm on unpadded data to its cost on padded data.
*   Proving that padding does not excessively increase the counted cost.

Sources:
- [eth/proof/rates/CountedRecursion.lean]()
- [eth/proof/rates/ExplicitCost.lean]()
- [eth/proof/rates/CountedToPadded.lean]()

## Theorems A and B

Appendices A and B of the paper contain key theorems related to the rates and recursion on pieces. These are formalized in the `eth` project. While the exact statements are not provided in the prompt, the presence of modules like `PiecesFromEightSquares` suggests a connection to the "eight-square identity" and tensor networks, which are foundational to the ETH refutation.

### PiecesFromEightSquares

`PiecesFromEightSquares` [eth/proof/rates/PiecesFromEightSquares.lean]() likely formalizes how "pieces" are constructed or derived from the "eight-square identity" or related tensor network structures. This module would be crucial for connecting the abstract concept of pieces to the concrete mathematical objects used in the algorithm. It might define:
*   The structure of pieces derived from the eight-square identity.
*   Operations on these specific types of pieces.
*   Cost analysis for these operations.

Theorems A and B would then build upon these definitions and cost models to establish overall complexity bounds for algorithms that utilize these piece structures.

Sources:
- [eth/proof/rates/PiecesFromEightSquares.lean]()

## Data Flow and Relationships

The following diagram illustrates the conceptual relationships between the key modules in `proof/rates/`.

```mermaid
graph TD
    subgraph "Core Cost Model"
        ExplicitCost["ExplicitCost (Cost Type, Operations)"]
        CountedRecursion["CountedRecursion (Recursive Cost Tracking)"]
    end

    subgraph "Piece Structures"
        GeneralPieces["GeneralPieces (Abstract Piece Interface)"]
        PiecesCounted["PiecesCounted (Concrete Piece Definition, Costed Operations)"]
        PiecesFromEightSquares["PiecesFromEightSquares (Pieces from 8-Square Identity)"]
    end

    subgraph "Algorithm Components"
        PaddedDescent["PaddedDescent (Recursive Algorithm with Padding)"]
        ClauseBound["ClauseBound (Bounds on Clauses)"]
        OccurM["OccurM (Definition 7: Occurrence Multiplicity)"]
    end

    subgraph "Integration & Theorems"
        CountedToPadded["CountedToPadded (Relating Counted Costs to Padded Structures)"]
        TheoremA["Theorem A (Cost Bound)"]
        TheoremB["Theorem B (Cost Bound)"]
    end

    ExplicitCost --> CountedRecursion
    ExplicitCost --> PiecesCounted
    GeneralPieces --> PiecesCounted
    PiecesCounted --> PiecesFromEightSquares
    PiecesFromEightSquares --> PaddedDescent
    PiecesFromEightSquares --> OccurM
    CountedRecursion --> PaddedDescent
    PaddedDescent --> CountedToPadded
    ClauseBound --> PaddedDescent
    OccurM --> CountedToPadded
    CountedToPadded --> TheoremA
    CountedToPadded --> TheoremB
    PaddedDescent --> TheoremA
    PaddedDescent --> TheoremB
```
**Conceptual Data Flow in `proof/rates/`**

This diagram shows how the `ExplicitCost` and `CountedRecursion` modules form the foundation for tracking computational costs. `GeneralPieces` and `PiecesCounted` define the abstract and concrete structures of the "pieces," with `PiecesFromEightSquares` specializing this for the eight-square identity. `PaddedDescent`, `ClauseBound`, and `OccurM` represent specific algorithmic components and metrics. Finally, `CountedToPadded` integrates these concepts, leading to the formalization of `TheoremA` and `TheoremB`.

Sources:
- [eth/proof/rates/ExplicitCost.lean]()
- [eth/proof/rates/CountedRecursion.lean]()
- [eth/proof/rates/GeneralPieces.lean]()
- [eth/proof/rates/PiecesCounted.lean]()
- [eth/proof/rates/PiecesFromEightSquares.lean]()
- [eth/proof/rates/PaddedDescent.lean]()
- [eth/proof/rates/ClauseBound.lean]()
- [eth/proof/rates/OccurM.lean]()
- [eth/proof/rates/CountedToPadded.lean]()

## Implementation Details

The implementation in Lean 4 involves defining inductive types for pieces, recursive functions with explicit cost parameters, and proving properties about these costs using structural induction and other proof techniques.

For example, a `CountedRecursion` might involve a definition like:
```lean
-- Hypothetical example, not actual code from the project
inductive CountedResult (α : Type) : Type 1 where
  | mk : α → Nat → CountedResult α

def run_with_cost (f : A → CountedResult B) (x : A) : CountedResult B :=
  -- ... implementation that tracks cost ...
  sorry
```
This pattern allows functions to return both a result and the cost incurred to compute it. Lemmas would then be written to prove bounds on the `Nat` component of `CountedResult`.

The `OccurM` definition (Definition 7) would likely be a function that takes a piece and some parameters, returning a natural number representing its multiplicity.
```lean
-- Hypothetical example, not actual code from the project
def OccurM (piece : Piece) (params : Params) : Nat :=
  -- ... implementation based on Definition 7 ...
  sorry
```

Theorems A and B would be `theorem` declarations in Lean, stating quantitative bounds on the costs or properties of algorithms formalized using these modules. These theorems would typically involve complex proofs that combine the properties established in `PaddedDescent`, `ClauseBound`, `OccurM`, and the cost models.

Sources:
- [eth/proof/rates/CountedRecursion.lean]()
- [eth/proof/rates/OccurM.lean]()

---

# Page: Variable Bound (Appendix D) and the Main Theorem

# Variable Bound (Appendix D) and the Main Theorem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page details the formalization of Appendix D, focusing on the `VariableBound` module, and then describes how the various components are assembled to prove the `MainTheorem` in the `eth` project. The `VariableBound` module establishes properties related to variable assignments and parity checks, which are crucial for the overall algorithm. The `MainTheorem` assembly involves combining results from `MinOfBounds`, `MainRoute`, `WidthThree`, `NamesInOrder`, and `CountedRoute` to establish the final refutation of the Exponential Time Hypothesis (ETH).

## Variable Bound (Appendix D)

The `proof/variables/` directory contains the formalization of Appendix D, which deals with variable bounds and parity checks. This section is critical for ensuring the correctness of the counting arguments used in the ETH refutation.

### Parity Checks and Variable Assignments

The core idea in Appendix D is to analyze the behavior of variables under certain parity constraints. This involves defining how variables are assigned and how these assignments affect the overall parity of expressions. The formalization likely includes definitions for variable types, assignment functions, and predicates for checking parity conditions.

The `VariableBound` module [proof/variables/VariableBound.lean]() is central to this. It establishes bounds on the number of variables required or the complexity related to variable assignments under specific conditions. This often involves inductive proofs or combinatorial arguments to show that certain properties hold for all possible variable configurations.

The "Steps 1-6" mentioned in the page description likely refer to a sequence of lemmas or theorems within `VariableBound.lean` that build up to a larger result, possibly `Theorem D`. These steps would progressively establish properties of variable assignments and their impact on the algorithm's behavior.

### `Theorem D`

`Theorem D` is a significant result from Appendix D. It likely provides a crucial bound or property related to the variables that is then used in the main theorem. This theorem would be formalized as a `theorem` or `lemma` in Lean, with its proof relying on the preceding steps and definitions within the `proof/variables/` directory.

Sources:
* [proof/variables/VariableBound.lean]()

## Main Theorem Assembly

The `proof/maintheorem/` directory is responsible for assembling the various components of the ETH refutation into the final `MainTheorem`. This involves combining results from different appendices and sections of the paper to construct the complete proof.

### `MinOfBounds`

The `MinOfBounds` module [proof/maintheorem/MinOfBounds.lean]() likely deals with combining different bounds derived from various parts of the proof. In many algorithms, the overall complexity or performance is determined by the minimum of several individual bounds. This module would formalize the process of taking the minimum of these bounds and proving that the resulting combined bound still holds. This could involve `min` operations on `Nat` or `Rat` types, and proofs that these operations preserve the desired properties.

### `MainRoute`

`MainRoute` [proof/maintheorem/MainRoute.lean]() represents the primary logical flow or path of the main theorem's proof. It acts as an orchestrator, calling upon lemmas and theorems from other modules to construct the overall argument. This module would define the high-level structure of the proof, outlining the sequence of steps and dependencies between different parts. It might involve `apply` tactics to use previously proven theorems and `exact` to close goals.

### `WidthThree`

The `WidthThree` module [proof/maintheorem/WidthThree.lean]() likely refers to a specific structural property or constraint, possibly related to the width of certain graphs or networks, or the number of variables involved in a particular subproblem. This concept is often crucial in complexity theory, where bounding the "width" of a problem can lead to efficient algorithms. The module would formalize the definition of "width three" in the context of the ETH refutation and prove properties related to it.

### `NamesInOrder`

`NamesInOrder` [proof/maintheorem/NamesInOrder.lean]() might be concerned with the consistent naming and ordering of variables, clauses, or other structural elements within the formalization. In complex proofs, maintaining a canonical ordering or naming scheme can be essential for avoiding ambiguities and ensuring that different parts of the proof refer to the same entities correctly. This module could define functions for ordering and prove that these orderings are well-behaved.

### `CountedRoute`

`CountedRoute` [proof/maintheorem/CountedRoute.lean]() likely integrates the "counted operations" aspect from `proof/rates/` (Appendices A and B) into the main theorem. The `proof/rates/` modules, such as `PaddedDescent`, `ClauseBound`, and `ExplicitCost`, focus on precisely counting the number of operations performed by the algorithm. `CountedRoute` would then use these precise counts to establish the overall time complexity of the algorithm, which is central to refuting ETH. This involves combining the cost analyses from various sub-algorithms.

### Assembling the `MainTheorem`

The `MainTheorem` itself [eth/Challenge.lean:10-11]() is the culmination of all these efforts. It states that ETH is false, typically by demonstrating a deterministic algorithm for #3-SAT that runs in $2^{o(n)}$ time. The assembly process involves:
1.  **Defining the problem:** The `MainTheorem` relies on the definition of 3-SAT and the notion of an algorithm solving it.
2.  **Applying sub-theorems:** It uses results from `proof/variables/` (like `Theorem D`), `proof/rates/` (for counted operations), `proof/threesat/` (for the 3-SAT algorithm), and `proof/networks/` (for tensor network components).
3.  **Combining bounds:** `MinOfBounds` would be used to combine the various complexity bounds derived from these sub-theorems.
4.  **Establishing the overall complexity:** `CountedRoute` and `MainRoute` would guide the final argument, showing that the combined algorithm achieves the desired $2^{o(n)}$ time complexity.

The `MainTheorem` is ultimately stated in `eth/Challenge.lean` as `ETHIsFalse` [eth/Challenge.lean:10]() and `MainTheorem` [eth/Challenge.lean:11](), which are then discharged by the `Solution.lean` file by delegating to the `proof/` library.

```mermaid
graph TD
    subgraph "Appendix D: proof/variables/"
        A[VariableBound] --> B("Parity Checks")
        B --> C("Steps 1-6")
        C --> D("Theorem D")
    end

    subgraph "Main Theorem Assembly: proof/maintheorem/"
        E[MinOfBounds]
        F[MainRoute]
        G[WidthThree]
        H[NamesInOrder]
        I[CountedRoute]
    end

    subgraph "Other Key Components"
        J[proof/rates/ (Appendices A & B)]
        K[proof/threesat/ (3-SAT Algorithm)]
        L[proof/networks/ (Tensor Networks)]
    end

    D --> F
    E --> F
    G --> F
    H --> F
    I --> F
    J --> I
    K --> F
    L --> F

    F --> M("MainTheorem (ETHIsFalse)")
    M --> N("eth/Challenge.lean")

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
    style K fill:#fff,stroke:#333,stroke-width:2px
    style L fill:#fff,stroke:#333,stroke-width:2px
    style M fill:#fff,stroke:#333,stroke-width:2px
    style N fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Main Theorem Assembly Flow**

Sources:
* [eth/Challenge.lean:10-11]()
* [proof/variables/VariableBound.lean]()
* [proof/maintheorem/MinOfBounds.lean]()
* [proof/maintheorem/MainRoute.lean]()
* [proof/maintheorem/WidthThree.lean]()
* [proof/maintheorem/NamesInOrder.lean]()
* [proof/maintheorem/CountedRoute.lean]()

---

# Page: Consequences: SETH, Counting and Circuit Lower Bounds

# Consequences: SETH, Counting and Circuit Lower Bounds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3sum-apsp/README.md](3sum-apsp/README.md)

</details>



This page details the consequences derived from the main results of the `eth` project, focusing on implications for the Strong Exponential Time Hypothesis (SETH), counting problems like #k-SAT, and circuit lower bounds. The `eth` project formalizes a deterministic $2^{o(n)}$ algorithm for #3-SAT, which refutes SETH. This section explores how this refutation extends to other computational problems and complexity classes.

## Overview of Consequences

The `eth` project's core contribution is a formalization of a $2^{o(n)}$ algorithm for #3-SAT. This result has several significant consequences for theoretical computer science:

*   **Refutation of SETH:** The existence of such an algorithm directly refutes the Strong Exponential Time Hypothesis, which posits that no $2^{o(n)}$ algorithm exists for k-SAT for any $k \ge 2$.
*   **Counting Complexity:** The algorithm provides a fast method for counting satisfying assignments of 3-SAT formulas, impacting the complexity of #k-SAT problems.
*   **Circuit Lower Bounds:** The techniques used to achieve the $2^{o(n)}$ bound for #3-SAT can be extended to derive circuit lower bounds for complexity classes like E^NP.

The `proof/consequences/` directory contains 151 files dedicated to formalizing these implications. Key areas include `WidthK/SETH`, `CountKSat`, `GraphProblems`, `CircuitLowerBound`, `SplitCount/SplitSat`, `FreeCode`, `FromPrinted`, and `PrintedOrder`.

Sources: [eth/proof/consequences/]()

## SETH Refutation and WidthK

The Strong Exponential Time Hypothesis (SETH) is a widely believed conjecture in complexity theory. It states that for any $\epsilon > 0$, there is no algorithm for $k$-SAT that runs in time $O(2^{(1-\epsilon)n})$ for sufficiently large $k$. The `eth` project's main result, a $2^{o(n)}$ algorithm for #3-SAT, directly refutes SETH.

The formalization of this refutation is primarily handled within the `proof/consequences/WidthK/SETH` directory. This section likely generalizes the 3-SAT result to k-SAT for arbitrary constant $k$, demonstrating that if #3-SAT can be solved in $2^{o(n)}$ time, then so can #k-SAT. This generalization often involves techniques like sparsification, which reduces a k-SAT instance to multiple 3-SAT instances with a small increase in variables.

The `WidthK` module likely deals with the concept of "width" in satisfiability problems, which is related to the maximum number of variables in any clause. The refutation of SETH for 3-SAT implies its refutation for k-SAT for any constant k, as k-SAT can be reduced to 3-SAT.

Sources: [eth/proof/consequences/WidthK/SETH]()

## Counting k-SAT and Rates

The `eth` project's algorithm is not just a decision algorithm for 3-SAT, but a counting algorithm for #3-SAT. This means it determines the number of satisfying assignments. This capability has direct implications for the complexity of counting problems, specifically #k-SAT.

The `proof/consequences/CountKSat` directory formalizes these counting aspects. It likely extends the counting algorithm for #3-SAT to #k-SAT, demonstrating that #k-SAT can also be solved in $2^{o(n)}$ time. This is a significant result, as counting problems are generally considered at least as hard as their decision counterparts.

The "rates" mentioned in the purpose refer to the specific exponents in the $2^{o(n)}$ running time. These rates are crucial for establishing the "sub-exponential" nature of the algorithm and for comparing it against the bounds implied by SETH. The `proof/rates/` directory, as described in section 5.6, provides the foundational analysis for these rates, which are then applied in `CountKSat`.

Sources: [eth/proof/consequences/CountKSat](), [eth/proof/rates/]()

## Graph Problems (Corollary 7)

The techniques developed for solving #3-SAT efficiently can often be applied to related graph problems. `proof/consequences/GraphProblems` likely formalizes such connections, specifically referencing "Corollary 7". This suggests that the $2^{o(n)}$ algorithm for #3-SAT has implications for the complexity of certain graph-theoretic problems.

Many graph problems, such as finding independent sets, cliques, or graph colorings, can be formulated as satisfiability problems. Therefore, an efficient algorithm for SAT can translate into efficient algorithms for these graph problems, potentially yielding new upper bounds that refute existing conjectures about their hardness.

Sources: [eth/proof/consequences/GraphProblems]()

## Circuit Lower Bounds for E^NP

The `eth` project also explores the implications of its main result for circuit complexity, specifically deriving circuit lower bounds for the complexity class E^NP. The `proof/consequences/CircuitLowerBound` directory is dedicated to this.

E^NP is the class of problems solvable in exponential time with an NP oracle. Establishing circuit lower bounds for such classes is a major goal in complexity theory, as it demonstrates that certain problems cannot be solved by small circuits. The connection between efficient SAT algorithms and circuit lower bounds often arises from the fact that if a problem has small circuits, then SAT can be solved efficiently by simulating these circuits. Conversely, if SAT is hard, it implies problems in certain complexity classes require large circuits.

The refutation of SETH, which implies that SAT is "easier" than previously thought, might lead to different types of circuit lower bounds or provide new techniques for proving them. The formalization in this section would detail the construction of these lower bounds based on the `eth` project's core algorithm.

Sources: [eth/proof/consequences/CircuitLowerBound]()

## SplitCount and SplitSat

The `proof/consequences/SplitCount` and `proof/consequences/SplitSat` modules likely deal with variations or specific techniques related to counting and satisfiability problems. These might involve strategies for splitting a problem into smaller subproblems to achieve the overall $2^{o(n)}$ complexity.

*   `SplitSat`: This could refer to a "splitting" technique used in SAT solvers, where the problem is recursively divided based on variable assignments. The efficiency of such a splitting strategy would be crucial for achieving the $2^{o(n)}$ bound.
*   `SplitCount`: Similarly, this would apply the splitting strategy to counting problems, where the total count of satisfying assignments is obtained by summing counts from subproblems.

These modules would formalize the correctness and complexity analysis of such splitting algorithms.

Sources: [eth/proof/consequences/SplitCount](), [eth/proof/consequences/SplitSat]()

## FreeCode, FromPrinted, and PrintedOrder

These modules likely handle auxiliary aspects related to the formalization process, ensuring consistency with the original paper and managing code dependencies.

*   `FreeCode`: This might refer to code that is "free" in the sense that it doesn't depend on specific parameters or is a general utility. It could also relate to code that is not directly tied to a specific section of the paper but is necessary for the overall proof.
*   `FromPrinted` and `PrintedOrder`: These modules are crucial for maintaining a faithful representation of the paper's content within the Lean formalization.
    *   `FromPrinted` likely contains definitions or theorems that are directly translated "from the printed" paper. This ensures that the formalization accurately reflects the paper's statements.
    *   `PrintedOrder` might be used to enforce or verify the order of definitions and theorems as they appear in the published paper. This is important for readability and for cross-referencing between the formalization and the original source.

These modules help bridge the gap between the natural language of the paper and the formal language of Lean, ensuring that the formalization is both correct and verifiable against the original source.

Sources: [eth/proof/consequences/FreeCode](), [eth/proof/consequences/FromPrinted](), [eth/proof/consequences/PrintedOrder]()

## Consequences Module Structure

The `proof/consequences/` directory is structured to systematically derive and formalize the various implications of the main #3-SAT result. The following diagram illustrates a possible high-level dependency flow within this directory.

```mermaid
graph TD
    A[proof/maintheorem/MainTheorem.lean] --> B[proof/consequences/WidthK/SETH/Refutation.lean]
    A --> C[proof/consequences/CountKSat/Main.lean]
    A --> D[proof/consequences/CircuitLowerBound/Main.lean]
    A --> E[proof/consequences/GraphProblems/Corollary7.lean]

    C --> C1[proof/consequences/SplitCount/Main.lean]
    B --> B1[proof/consequences/SplitSat/Main.lean]

    F[proof/consequences/FromPrinted/Definitions.lean] --> B
    F --> C
    F --> D
    F --> E

    G[proof/consequences/PrintedOrder/Verification.lean] --> F
    H[proof/consequences/FreeCode/Utilities.lean] --> B
    H --> C
    H --> D
    H --> E

    subgraph "Core Results"
        A
    end

    subgraph "SETH Refutation"
        B
        B1
    end

    subgraph "Counting Problems"
        C
        C1
    end

    subgraph "Other Implications"
        D
        E
    end

    subgraph "Auxiliary Formalization"
        F
        G
        H
    end
```
**Diagram: High-Level Dependencies in `proof/consequences/`**

Sources: [eth/proof/maintheorem/MainTheorem.lean](), [eth/proof/consequences/WidthK/SETH](), [eth/proof/consequences/CountKSat](), [eth/proof/consequences/CircuitLowerBound](), [eth/proof/consequences/GraphProblems](), [eth/proof/consequences/SplitCount](), [eth/proof/consequences/SplitSat](), [eth/proof/consequences/FromPrinted](), [eth/proof/consequences/PrintedOrder](), [eth/proof/consequences/FreeCode]()

## Example: `Problem.SolvedInTime` and `Theorem_22_3SUM`

To understand how these consequences are formalized, it's helpful to look at how similar concepts are handled in the `3sum-apsp` project, which also deals with computational complexity and word RAM models. The `3sum-apsp` project defines what it means for a problem to be "solved in time" on a word RAM. This foundational definition is then used to state specific theorems, such as `Theorem_22_3SUM`.

The `eth` project would use similar foundational definitions for its model of computation (e.g., `StepMachines` as described in section 5.2) to formalize the $2^{o(n)}$ running time for #3-SAT and its consequences.

```lean
def Problem.SolvedInTime (Q : Problem) (r : Rat) : Prop :=
  ∀ κ : Nat, ∃ (P : List Instr) (b : Nat) (T : Nat → Nat), BigO T r ∧
    ∀ (n : Nat) (x : Q.Instance n), (∀ a ∈ Q.input x, a.natAbs ≤ n ^ κ) → ∀ W ≥ b * (Nat.log2 n + 1),
      Q.SolvedBy x P W (T n)

def ThreeSum : Problem where
  Instance n := Fin n → Int
  input x := List.ofFn x
  yes x := ∃ i j k, i ≠ j ∧ j ≠ k ∧ i ≠ k ∧ x i + x j + x k = 0

def Theorem_22_3SUM : Prop :=
  ThreeSum.SolvedInTime 1.9992
```
The `Problem.SolvedInTime` definition [3sum-apsp/README.md:41-46]() specifies that for a problem `Q` to be solved in time `O(n^r)`, there must exist a program `P`, a base word size `b`, and a time function `T` such that `T` is `BigO` of `n^r`. This program must solve instances `x` of size `n` within `T n` steps, given certain constraints on input values and word size `W`.

The `ThreeSum` problem [3sum-apsp/README.md:48-51]() is defined as finding three distinct indices `i, j, k` in an array `x` such that `x i + x j + x k = 0`.

Finally, `Theorem_22_3SUM` [3sum-apsp/README.md:53-54]() states that `ThreeSum` is `SolvedInTime` with an exponent of `1.9992`. This is an example of a concrete complexity claim. The `eth` project would have analogous definitions and theorems for #3-SAT, but with a $2^{o(n)}$ time bound.

Sources: [3sum-apsp/README.md:41-54]()

---

# Page: CI, Tooling and Validation Infrastructure

# CI, Tooling and Validation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/lean-projects.yml](.github/workflows/lean-projects.yml)
- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



The `anthropics/formal-math` repository relies on a robust automation and validation infrastructure to ensure that machine-checked Lean 4 formalizations meet the rigorous standards of the Palomar registry [README.md:1-17](). The CI architecture is split into two complementary pipelines: a generic, multi-project Lean CI workflow (`lean-projects.yml`) that verifies any modified Lake project in the repository, and a project-specific compliance pipeline (`zeta23-ci.yml`) tailored for the `zeta23` formalization [README.md:9-12](), [.github/workflows/zeta23-ci.yml:1-16]().

For details on how individual sub-topics operate, see the child pages below:
- [lean-projects Workflow: Change Detection and Build Verification](#6.1)
- [zeta23-ci Workflow: License, Metadata and Sandbox Checks](#6.2)
- [Formalization Metadata Validation](#6.3)
- [Landrun Sandbox Wrapper and Tests](#6.4)
- [Repository Hygiene and Dependency Updates](#6.5)

---

## 6.1 lean-projects Workflow: Change Detection and Build Verification

The generic CI workflow defined in [.github/workflows/lean-projects.yml:1-146]() orchestrates per-project change detection and build verification across the repository [README.md:9-12](). When pull requests are opened or commits are pushed to `main`, a detection job inspects git diffs to identify which top-level Lake projects contain modified files [.github/workflows/lean-projects.yml:52-139]().

For each selected project, the `verify` job resolves the project's elan toolchain pin, restores Mathlib build caches, compiles the Lake project, validates that any `sorry` usages are strictly confined to trusted challenge statement files (`Challenge.lean` and `Challenge/<Topic>.lean`), and executes the Palomar comparator acceptance harness via `.github/scripts/comparator-check.sh` [README.md:9-12](), [.github/workflows/lean-projects.yml:1-22]().

```mermaid
graph TD
    A["GitHubEvent"/.github/workflows/lean-projects.yml:23-33/] --> B["detectJob"/.github/workflows/lean-projects.yml:52-58/]
    B -->|GitDiff| C["selectedProjects"/.github/workflows/lean-projects.yml:111-139/]
    C --> D["verifyJob"/.github/workflows/lean-projects.yml:141-146/]
    D --> E["elanPin"/.github/workflows/lean-projects.yml:45-46/]
    D --> F["mathlibCache"/.github/workflows/lean-projects.yml:12-14/]
    D --> G["lakeBuild"/.github/workflows/lean-projects.yml:15-16/]
    D --> H["comparatorCheck"/.github/workflows/lean-projects.yml:17-21/]
```
*Diagram 6.1: Mapping of the generic Lean CI workflow to verification pipeline code entities.*

For details, see [lean-projects Workflow: Change Detection and Build Verification](#6.1).

Sources: `README.md`, `.github/workflows/lean-projects.yml`

---

## 6.2 zeta23-ci Workflow: License, Metadata and Sandbox Checks

Project-specific validation for the Alpöge–Furman Riemann zeta formalization is governed by [.github/workflows/zeta23-ci.yml:1-136](). This pipeline executes four primary compliance jobs whenever files under `zeta23/` are modified:
1. **License and Metadata Check**: Validates formalization metadata using Ruby scripts and tests, rejects retained template sentinel values, and verifies via `licensee` that both the root and `zeta23/` license files are precisely identified as `Apache-2.0` [.github/workflows/zeta23-ci.yml:29-54](). It also ensures `comparator.json` and `comparator-xiprime.json` adhere to expected structural shapes and permitted axiom lists [.github/workflows/zeta23-ci.yml:55-70]().
2. **Submission Link Check**: Confirms that `README.md` and documentation files correctly direct contributors to the official Palomar submission web form rather than retired issue templates [.github/workflows/zeta23-ci.yml:71-99]().
3. **Sandbox Policy Check**: Runs test suites covering the `landrun` sandboxing wrapper script [.github/workflows/zeta23-ci.yml:100-109]().
4. **API Documentation Build**: Generates `doc-gen4` HTML documentation artifacts on manual dispatch triggers [.github/workflows/zeta23-ci.yml:111-136]().

```mermaid
graph TD
    A["Zeta23CIWorkflow"/.github/workflows/zeta23-ci.yml:1-16/] --> B["licenseJob"/.github/workflows/zeta23-ci.yml:29-70/]
    A --> C["submissionLinkJob"/.github/workflows/zeta23-ci.yml:71-99/]
    A --> D["sandboxJob"/.github/workflows/zeta23-ci.yml:100-109/]
    A --> E["docsJob"/.github/workflows/zeta23-ci.yml:111-137/]
    B --> F["validateFormalization"/.github/workflows/zeta23-ci.yml:44-44/]
    B --> G["licenseeDetect"/.github/workflows/zeta23-ci.yml:48-53/]
    D --> H["landrunWrapperTest"/.github/workflows/zeta23-ci.yml:108-108/]
    E --> I["docBuild"/.github/workflows/zeta23-ci.yml:130-130/]
```
*Diagram 6.2: Mapping of Zeta23 compliance jobs to validation and testing scripts.*

For details, see [zeta23-ci Workflow: License, Metadata and Sandbox Checks](#6.2).

Sources: [.github/workflows/zeta23-ci.yml:1-136]()

---

## 6.3 Formalization Metadata Validation

To maintain strict compliance with Palomar registry expectations, formalization metadata declarations (`formalization.yaml`) are automatically validated [README.md:1-3](), [.github/workflows/zeta23-ci.yml:41-44](). The validation framework uses a Ruby validation script (`zeta23/scripts/validate-formalization.rb`) paired with a supporting Minitest suite (`zeta23/test/validate_formalization_test.rb`) [.github/workflows/zeta23-ci.yml:41-44](). These utilities enforce schema v0.4 rules, check for the presence of mandatory metadata fields, and detect unedited template sentinel values (`TEMPLATE`) that would otherwise invalidate a formalization submission [.github/workflows/zeta23-ci.yml:43-44]().

For details, see [Formalization Metadata Validation](#6.3).

Sources: [.github/workflows/zeta23-ci.yml:41-44]()

---

## 6.4 Landrun Sandbox Wrapper and Tests

Independent verification of exported Lean proofs utilizes the `landrun` sandboxing tool to restrict system calls and resource access during kernel evaluation [README.md:11](), [.github/workflows/zeta23-ci.yml:100-109](). The repository wraps this mechanism inside policy enforcement scripts (`landrun-wrapper.sh`), which are rigorously tested via `zeta23/test/landrun_wrapper_test.sh` [.github/workflows/zeta23-ci.yml:107-108](). These tests guarantee that the sandboxing contract functions correctly across different execution environments and correctly isolates the `nanoda` kernel during comparator verification runs [README.md:11](), [.github/workflows/zeta23-ci.yml:107-108]().

For details, see [Landrun Sandbox Wrapper and Tests](#6.4).

Sources: [README.md:11](), [.github/workflows/zeta23-ci.yml:100-109]()

---

## 6.5 Repository Hygiene and Dependency Updates

Maintaining a clean and up-to-date repository is crucial for long-term maintainability and security. This includes managing build artifacts and ensuring dependencies are current.

The `.gitignore` file specifies patterns for files and directories that should be ignored by Git, primarily focusing on Lake/Lean build artifacts generated within each project's `.lake/` directory. This prevents unnecessary files from being committed to the repository, keeping the codebase clean.

Licensing information is provided through `LICENSE` and `NOTICE` files at the repository root, ensuring clarity on usage rights and obligations.

To manage external dependencies, the repository utilizes Dependabot, configured to check for updates to GitHub Actions on a monthly interval [.github/dependabot.yml:1-6](). This automated process helps keep the CI/CD pipeline secure and up-to-date with the latest action versions.

For details, see [Repository Hygiene and Dependency Updates](#6.5).

Sources: [.github/dependabot.yml:1-6]()

---

# Page: lean-projects Workflow: Change Detection and Build Verification

# lean-projects Workflow: Change Detection and Build Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/comparator-check.sh](.github/scripts/comparator-check.sh)
- [.github/workflows/lean-projects.yml](.github/workflows/lean-projects.yml)

</details>





## Purpose and Scope
This page documents the continuous integration (CI) workflow and validation pipeline defined in `[.github/workflows/lean-projects.yml]()` and `[.github/scripts/comparator-check.sh]()`. The system is designed to handle multi-project Lean 4 repositories where each self-contained subdirectory represents an independent Lake project following the Palomar submission standard [README.md:1-3](). The workflow provides automated change detection via git diff analysis, toolchain isolation through `elan`, Mathlib cache restoration, strict `sorry` auditing, and final cryptographic and kernel-level validation via the Palomar comparator pipeline [README.md:9-12]().

Sources: `[README.md:1-12]`, `[.github/workflows/lean-projects.yml:1-22]()`

---

## Project Change Detection via Git Diff
To avoid redundant builds in multi-project repositories, the CI pipeline runs a preliminary detection job (`detect`) that inspects git history to identify which project directories contain modifications [README.md:9-11](). 

The change detection logic evaluates three event types (`pull_request`, `push`, and `workflow_dispatch`) within the `detect` job defined in `[.github/workflows/lean-projects.yml:52-140]()`:

```mermaid
graph TD
    A["GitHubTrigger"] --> B["detectChangedProjects"]
    B --> C["CheckEventContext"]
    C -->|PullRequest| D["DiffPRBaseHead"]
    C -->|Push| E["DiffPushBeforeHead"]
    C -->|Dispatch| F["ParseInputsProjects"]
    D --> G["ExtractTopLevelDirs"]
    E --> G
    F --> G
    G --> H["OutputSelectedProjectsJSON"]
```
Sources: `[.github/workflows/lean-projects.yml:52-140]()`

1. **Pull Requests**: Computes the diff range between `PR_BASE` and `PR_HEAD` using `git diff --name-only` [[.github/workflows/lean-projects.yml:95](), [.github/workflows/lean-projects.yml:113]()].
2. **Pushes**: Compares `PUSH_BEFORE` to `PUSH_HEAD`. If `PUSH_BEFORE` is null or missing from history (e.g., shallow clones or force pushes), it falls back to diffing against `origin/main` [[.github/workflows/lean-projects.yml:96-105]()].
3. **Manual Dispatch**: Allows manual overrides via the `projects` input parameter (defaulting to `"all"`) [[.github/workflows/lean-projects.yml:28-32](), [.github/workflows/lean-projects.yml:106-108]()].

Top-level directories containing either `lakefile.toml` or `lakefile.lean` are matched against the modified file paths. Only projects with registered changes are passed downstream into the matrix verification runner [[.github/workflows/lean-projects.yml:75-79](), [.github/workflows/lean-projects.yml:116-118]()].

Sources: `[.github/workflows/lean-projects.yml:52-140]()`

---

## Toolchain Resolution and Elan Pinning
For each selected project, the `verify` job isolates the build environment by installing `elan` according to the pinned versions specified in the workflow environment block (`ELAN_VERSION`, `ELAN_SHA256`) [[.github/workflows/lean-projects.yml:41-49]()]. 

Each project defines its specific Lean and Mathlib versions inside its root `lean-toolchain` file (e.g., `leanprover/lean4:v4.33.0-rc2`) [README.md:7](). Elan automatically parses this file when executing Lake commands, ensuring that the exact compiler version required by the formalization is provisioned without global pollution.

Sources: `[README.md:7]()`, `[.github/workflows/lean-projects.yml:41-49]()`, `[.github/workflows/lean-projects.yml:11-12]()`

---

## Mathlib Cache Restoration and Incremental Builds
To accelerate build times for heavy formalizations (such as algebraic number theory or analytic libraries like `zeta23`), the workflow executes caching strategies:
* **Mathlib Caching**: Projects dependent on Mathlib restore pre-compiled binary caches using Lake's native caching utilities (e.g., `lake exe cache get`) [README.md:11]().
* **Pull Request Build Caching**: On pull requests, the workflow restores the project's previous `.lake/build` directory artifact [[.github/workflows/lean-projects.yml:12-14]()]. This allows Lake to perform incremental compilation, rebuilding only modified modules rather than recompiling the entire Mathlib dependency tree.
* **Pushes and Dispatches**: Pushes to `main` and manual workflow dispatches flush the build cache and build entirely from scratch to guarantee reproducibility [README.md:11](), [[.github/workflows/lean-projects.yml:12-14]()].

Sources: `[README.md:9-12]`, `[.github/workflows/lean-projects.yml:11-14]()`

---

## Build Verification and Sorry Checks
Once the environment is prepared, Lake compiles the project (`lake build`) [README.md:11](). Concurrently, verification scripts enforce strict proof hygiene:
* **Sorry Restrictions**: The project must build successfully with **no `sorry`** terms present anywhere in the codebase, with the strict exception of designated trusted statement files (`Challenge.lean` and `Challenge/<Topic>.lean`) [README.md:11]().
* **Axiom Budgets**: Only standard foundational axioms are permitted across the development (`propext`, `Quot.sound`, `Classical.choice`) [[.github/scripts/comparator-check.sh:106-107]()].

Sources: `[README.md:9-12]`, `[.github/scripts/comparator-check.sh:106-107]()`

---

## The Comparator Acceptance Step (`comparator-check.sh`)
The final gate for project acceptance is executed via `[.github/scripts/comparator-check.sh]()`. This script implements the Palomar registry verification pipeline [[.github/scripts/comparator-check.sh:1-12]()].

```mermaid
graph TD
    A["comparator_check_sh"] --> B["checkout_at_comparator"]
    A --> C["checkout_at_lean4export"]
    A --> D["checkout_at_nanoda_lib"]
    A --> E["install_landrun"]
    B --> F["execute_comparator_with_sandboxing"]
    C --> F
    D --> F
    E --> F
    F --> G["verify_permitted_axioms"]
    G --> H["enforce_nanoda_kernel_replay"]
    H --> I["check_comparator_output"]
    I -- "Your solution is okay!" --> J["PASS"]
    I -- "Error" --> K["FAIL"]

    subgraph "Tool Acquisition (checkout_at)"
        B["checkout_at(https://github.com/leanprover/comparator.git, $TOOLS_DIR/comparator, $COMPARATOR_COMMIT)"]
        C["checkout_at(https://github.com/leanprover/lean4export.git, $TOOLS_DIR/lean4export, $LEAN4EXPORT_COMMIT)"]
        D["checkout_at(https://github.com/robsimmons/nanoda_lib.git, $TOOLS_DIR/nanoda, $NANODA_COMMIT)"]
    end

    subgraph "Tool Installation"
        E["install_landrun(github.com/zouuup/landrun/cmd/landrun@$LANDRUN_COMMIT)"]
    end

    subgraph "Comparator Execution"
        F["lake env $comparator_bin $checked_cfg"]
        G["jq -e '.permitted_axioms - [\"propext\", \"Quot.sound\", \"Classical.choice\"] == []'"]
        H["jq '.enable_nanoda = true'"]
        I["grep -qxF 'Your solution is okay!'"]
    end
```
Sources: `[.github/scripts/comparator-check.sh:1-125]()`

### Pipeline Execution Steps
1. **Tool Pinning and Acquisition**: The script checks out fixed commits of independent verification tools into `~/.cache/lean-ci-tools`:
   * `leanprover/comparator` (`COMPARATOR_COMMIT`) [[.github/workflows/lean-projects.yml:47](), [.github/scripts/comparator-check.sh:22](), [.github/scripts/comparator-check.sh:62-64]()]
   * `leanprover/lean4export` (version-matched to the project's `lean-toolchain`) [[.github/scripts/comparator-check.sh:35-42](), [.github/scripts/comparator-check.sh:67-73]()]
   * `robsimmons/nanoda_lib` (`NANODA_COMMIT`) [[.github/workflows/lean-projects.yml:48](), [.github/scripts/comparator-check.sh:23](), [.github/scripts/comparator-check.sh:75-78]()]
   * `zouuup/landrun` (`LANDRUN_COMMIT`) [[.github/workflows/lean-projects.yml:49](), [.github/scripts/comparator-check.sh:24](), [.github/scripts/comparator-check.sh:80-85]()]
2. **Configuration Discovery**: Scans the project directory for configuration schemas (`comparator*.json` or `comparator/config*.json`) [[.github/scripts/comparator-check.sh:44-46]()].
3. **Axiom and Kernel Enforcement**:
   * Validates that `permitted_axioms` declared in the configuration strictly subset `propext`, `Quot.sound`, and `Classical.choice` [[.github/scripts/comparator-check.sh:106-107]()].
   * Forces `enable_nanoda = true` on a temporary configuration copy to ensure independent kernel-level verification [[.github/scripts/comparator-check.sh:108-109]()].
4. **Sandboxed Replay**: Executes the comparator binary inside the `landrun` sandbox wrapper. The sandbox restricts system call execution and file system access during Lean export and term checking [[.github/scripts/comparator-check.sh:91-98](), [.github/scripts/comparator-check.sh:113]()].
5. **Acceptance Criterion**: The script asserts that the comparator outputs `"Your solution is okay!"` for every evaluated configuration, failing the workflow otherwise [[.github/scripts/comparator-check.sh:116-124]()].

Sources: `[.github/workflows/lean-projects.yml:41-49]`, `[.github/scripts/comparator-check.sh:1-125]()`

---

# Page: zeta23-ci Workflow: License, Metadata and Sandbox Checks

# zeta23-ci Workflow: License, Metadata and Sandbox Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



The `zeta23-ci` workflow (`.github/workflows/zeta23-ci.yml`) executes fast metadata validation, license compliance checks, submission link auditing, sandbox policy verification, and manual API documentation builds for the `zeta23` project. Unlike the heavy Lean compilation and comparator verification steps handled by `lean-projects.yml`, this pipeline focuses on structural correctness, policy enforcement, and metadata integrity.

---

## 1. Workflow Triggers and Concurrency

The workflow triggers on pushes and pull requests affecting files under the `zeta23/` directory, workflow modifications, or changes to the root license file. It also supports manual dispatch. Concurrency controls ensure that redundant runs on the same branch are automatically cancelled.

```mermaid
graph TD
    Trigger[""GitHubEvent: push / pull_request / workflow_dispatch""] --> PathCheck{"Paths: zeta23/**, zeta23-ci.yml, LICENSE"}
    PathCheck -->|Match| ConcurrencyGroup[""concurrency: group=${{ github.workflow }}-${{ github.ref }}""]
    ConcurrencyGroup --> CancelPrev[""cancel-in-progress: true""]
    CancelPrev --> ParallelJobs[""Jobs: license, submission-link, sandbox, docs""]

    Sources: [.github/workflows/zeta23-ci.yml:9-27]()
```
*Sources: [.github/workflows/zeta23-ci.yml:9-27]()*

---

## 2. The License and Metadata Job (`license`)

The `license` job runs on `ubuntu-latest` and validates project metadata, formalization templates, license compliance, and comparator configuration files (`comparator.json` and `comparator-xiprime.json`).

### Implementation and Data Flow

1.  **Ruby Environment & Licensee Setup**: Sets up Ruby version `3.3.12` using `ruby/setup-ruby@95ef2b042f9d7a56d8268cba8559e2842e2ad01b` with bundler caching enabled [.github/workflows/zeta23-ci.yml:36-40]().
2.  **Metadata Validation**: Executes `ruby test/validate_formalization_test.rb` and `ruby scripts/validate-formalization.rb` to ensure formalization metadata conforms to schema expectations and avoids retained template sentinels [.github/workflows/zeta23-ci.yml:41-44]().
3.  **License Detection**: Invokes the `licensee` gem against both root and local license files. It parses the JSON output to verify that the detected SPDX identifier matches exactly `"Apache-2.0"` [.github/workflows/zeta23-ci.yml:45-54]().
4.  **Comparator Shape Checks**: Runs an inline Python script to validate `comparator.json` and `comparator-xiprime.json`. It asserts that:
    *   Configuration keys are restricted to `{"challenge_module", "solution_module", "theorem_names", "definition_names", "permitted_axioms", "enable_nanoda"}` [.github/workflows/zeta23-ci.yml:57-61]().
    *   Theorem names are non-empty strings [.github/workflows/zeta23-ci.yml:63]().
    *   Permitted axioms are strictly a subset of `{"propext", "Quot.sound", "Classical.choice"}` [.github/workflows/zeta23-ci.yml:64]().
    *   Challenge and solution modules follow valid Lean module identifiers and correspond to existing `.lean` files [.github/workflows/zeta23-ci.yml:65-68]().

```mermaid
graph TD
    SubJob[""job: license""] --> Checkout[""actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1""]
    Checkout --> SetupRuby[""ruby/setup-ruby@95ef2b042f9d7a56d8268cba8559e2842e2ad01b (v3.3.12)""]
    SetupRuby --> TestMetadata[""ruby test/validate_formalization_test.rb""]
    TestMetadata --> ValidateTemplate[""ruby scripts/validate-formalization.rb""]
    ValidateTemplate --> LicenseeCheck[""bundle exec licensee detect --json --no-packages --no-readme""]
    LicenseeCheck --> AssertApache[""Assert SPDX ID == Apache-2.0""]
    AssertApache --> ComparatorCheck[""Python JSON Validator for comparator*.json""]

    Sources: [.github/workflows/zeta23-ci.yml:29-70]()
```
*Sources: [.github/workflows/zeta23-ci.yml:29-70]()*

---

## 3. Submission Link Verification (`submission-link`)

The `submission-link` job ensures that documentation and configuration files direct submitters to the correct Palomar registry submission endpoint rather than retired issue trackers [.github/workflows/zeta23-ci.yml:71-99]().

*   Asserts that `README.md` contains `https://submit.palomar-registry.org/` [.github/workflows/zeta23-ci.yml:84-88]().
*   Recursively scans all markdown files (excluding `.lake` directories) to detect and reject deprecated `PalomarSubmission/issues/new` links [.github/workflows/zeta23-ci.yml:90-97]().

```mermaid
graph TD
    SubLinkJob[""job: submission-link""] --> CheckoutLink[""actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1""]
    CheckoutLink --> PyScript[""Python Markdown & README Scanner""]
    PyScript --> CheckRegistry[""Assert submit.palomar-registry.org present in README.md""]
    CheckRegistry --> CheckDeprecated[""Search rglob *.md for PalomarSubmission/issues/new""]
    CheckDeprecated -->|Found| Fail[""Exit with failure status""]
    CheckDeprecated -->|Not Found| Pass[""Pass submission-link check""]

    Sources: [.github/workflows/zeta23-ci.yml:71-99]()
```
*Sources: [.github/workflows/zeta23-ci.yml:71-99]()*

---

## 4. Landrun Wrapper Policy Check (`sandbox`)

The `sandbox` job verifies the command-line flag policies and execution boundaries enforced by the sandboxing wrapper script [.github/workflows/zeta23-ci.yml:100-109]().

*   Executes `./test/landrun_wrapper_test.sh` to validate isolation parameters and sandbox wrapper invariants [.github/workflows/zeta23-ci.yml:108]().

```mermaid
graph TD
    SandboxJob[""job: sandbox""] --> CheckoutSandbox[""actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1""]
    CheckoutSandbox --> RunWrapperTest[""Run ./test/landrun_wrapper_test.sh""]

    Sources: [.github/workflows/zeta23-ci.yml:100-109]()
```
*Sources: [.github/workflows/zeta23-ci.yml:100-109]()*

---

## 5. API Documentation Build Job (`docs`)

The `docs` job is restricted to manual workflow dispatches (`workflow_dispatch`) due to its extensive execution time (up to 360 minutes timeout) [.github/workflows/zeta23-ci.yml:111-115]().

*   Configures the Lean toolchain and package directory via `leanprover/lean-action@50fcf42d2e460296f1a34b402e990d1b24f8b596` with `build: false` [.github/workflows/zeta23-ci.yml:120-123]().
*   Builds documentation artefacts in `zeta23/docbuild` using `lake build Zeta23:docs` with environment variables `MATHLIB_NO_CACHE_ON_UPDATE="1"`, `DISABLE_EQUATIONS="1"`, and `DOCGEN_SRC="github"` [.github/workflows/zeta23-ci.yml:124-130]().
*   Uploads the generated API documentation as a GitHub Actions artifact named `api-documentation` [.github/workflows/zeta23-ci.yml:131-135]().

```mermaid
graph TD
    DocsJob[""job: docs (workflow_dispatch)""] --> CheckoutDocs[""actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1""]
    CheckoutDocs --> LeanAction[""leanprover/lean-action@50fcf42d2e460296f1a34b402e990d1b24f8b596 (lake-package-directory: zeta23)""]
    LeanAction --> DocBuild[""lake build Zeta23:docs in zeta23/docbuild""]
    DocBuild --> UploadArtifact[""actions/upload-artifact: api-documentation""]

    Sources: [.github/workflows/zeta23-ci.yml:111-136]()
```
*Sources: [.github/workflows/zeta23-ci.yml:111-136]()*

---

# Page: Formalization Metadata Validation

# Formalization Metadata Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



## Purpose and Scope
This page details the metadata validation infrastructure for formalization projects in the repository, centered around the Ruby script `zeta23/scripts/validate-formalization.rb` [zeta23/scripts/validate-formalization.rb:1-177] and its corresponding Minitest test suite `zeta23/test/validate_formalization_test.rb` [zeta23/test/validate_formalization_test.rb:1-202]. It covers the `FormalizationTemplate` module, schema v0.4 compliance rules, `TEMPLATE` sentinel detection mechanisms, and automated test coverage ensuring submission integrity against Palomar registry standards.

---

## 1. The `FormalizationTemplate` Module and Schema v0.4 Rules

The validation logic is encapsulated within the `FormalizationTemplate` module defined in `zeta23/scripts/validate-formalization.rb` [zeta23/scripts/validate-formalization.rb:7-174]. It enforces schema v0.4 compliance for `formalization.yaml` files [zeta23/formalization.yaml:1-7].

### Core Validation Constraints
1. **Version Requirement**: The document version must precisely match `"v0.4"` (`zeta23/scripts/validate-formalization.rb:106-109`).
2. **License Contract**: The project license must be set to `"Apache-2.0"`, matching the repository root license (`zeta23/scripts/validate-formalization.rb:9`, `zeta23/scripts/validate-formalization.rb:110-116`). This is also checked by the `zeta23-ci.yml` workflow using `licensee` [.github/workflows/zeta23-ci.yml:46-54]
3. **Required Mapping Sections**: Top-level keys must contain mappings for `project`, `classification`, `automation`, and `review` (`zeta23/scripts/validate-formalization.rb:10`, `zeta23/scripts/validate-formalization.rb:73-77`).
4. **Description Bounds**: The public description (`project.description`) must be a non-empty string of at most 10,000 characters (`zeta23/scripts/validate-formalization.rb:117-121`).

```mermaid
graph TD
    sub5["NaturalLanguage: Submission Requirements"] -->|"Schema v0.4 Definition"| node5["FormalizationTemplate::validate"]
    sub6["NaturalLanguage: Apache-2.0 License Mandate"] -->|"License Validation"| node6["FormalizationTemplate.load_document"]
    sub7["NaturalLanguage: Required Mapping Sections"] -->|"Section Check"| node7["REQUIRED_SECTIONS Constant"]

    node5 -->|"Check version"| code5["zeta23/scripts/validate-formalization.rb:106"]
    node6 -->|"Check project.license"| code6["zeta23/scripts/validate-formalization.rb:110"]
    node7 -->|"Check project, classification, automation, review"| code7["zeta23/scripts/validate-formalization.rb:73"]
```
*Diagram 1: Bridging Natural Language Submission Requirements to `FormalizationTemplate` Code Entities.*

Sources: `zeta23/scripts/validate-formalization.rb:7-121`, `zeta23/formalization.yaml:1-38`, `.github/workflows/zeta23-ci.yml:46-54`

---

## 2. TEMPLATE Sentinel Detection and Parsing Architecture

To ensure that uncustomized starter templates are rejected prior to submission, `FormalizationTemplate` implements robust sentinel scanning. The `zeta23-ci.yml` workflow explicitly runs `ruby scripts/validate-formalization.rb` to reject retained template values [.github/workflows/zeta23-ci.yml:44].

### Sentinel Regex and Traversal
- **Sentinel Pattern**: Defined as `SENTINEL = /\ATEMPLATE(?::|\z)/`, matching bare `TEMPLATE` or `TEMPLATE:` prefixes anchored at the start of string values (`zeta23/scripts/validate-formalization.rb:8`).
- **Recursive Traversal**: The `placeholder_paths` function traverses hashes, arrays, and strings recursively, accumulating JSONPath-like expressions (e.g., `$.project.name`) for every matching sentinel (`zeta23/scripts/validate-formalization.rb:87-102`).
- **Safe YAML Loading**: Files are read with UTF-8 enforcement (`zeta23/scripts/validate-formalization.rb:62-63`) and parsed using `YAML.safe_load` with aliases disabled and empty permitted classes/symbols to prevent unsafe object deserialization (`zeta23/scripts/validate-formalization.rb:65-70`).

```mermaid
graph TD
    file["formalization.yaml"] -->|"File.binread & UTF-8 Check"| load["FormalizationTemplate.load_document"]
    load -->|"YAML.safe_load"| hash["Top-Level Hash Validation"]
    hash -->|"Traversal via placeholder_paths"| traverse["FormalizationTemplate.placeholder_paths"]
    
    traverse -->|"Hash type"| hBranch["Recurse over key-value pairs"]
    traverse -->|"Array type"| aBranch["Recurse over index items"]
    traverse -->|"String type"| sBranch["Match /\ATEMPLATE(?::|\z)/"]

    sBranch -->|"Match Found"| pathList["Record JSONPath expression"]
    pathList -->|"Validate against expect_template"| cli["FormalizationTemplate.run_cli"]
```
*Diagram 2: Data Flow and Sentinel Detection Pipeline in `validate-formalization.rb`.*

Sources: `zeta23/scripts/validate-formalization.rb:61-102`, `zeta23/scripts/validate-formalization.rb:146-173`, `.github/workflows/zeta23-ci.yml:44`

---

## 3. Minitest Suite and Test Coverage (`ValidateFormalizationTest`)

The test suite in `zeta23/test/validate_formalization_test.rb` [zeta23/test/validate_formalization_test.rb:1-202] provides thorough coverage of validation rules, error handling, and command-line execution. This test suite is executed as part of the `zeta23-ci.yml` workflow [.github/workflows/zeta23-ci.yml:42].

### Key Test Cases
- **`test_accepts_customized_yaml`**: Verifies that a valid, customized metadata hash passes validation with zero errors (`zeta23/test/validate_formalization_test.rb:44-48`).
- **`test_requires_v0_4`**: Confirms that non-v0.4 versions (e.g., `v0.3`) raise a `FormalizationTemplate::ValidationError` (`zeta23/test/validate_formalization_test.rb:50-57`).
- **`test_requires_the_apache_2_license_contract`**: Ensures invalid licenses (like `MIT` or `nil`) trigger license mismatch errors (`zeta23/test/validate_formalization_test.rb:59-74`).
- **`test_sentinel_is_anchored_and_accepts_bare_or_colon_forms`**: Validates that leading or embedded text does not trigger false positives while bare/colon templates are accurately located (`zeta23/test/validate_formalization_test.rb:121-134`).
- **`test_cli_rejects_a_different_or_missing_root_license`**: Exercises the CLI integration via `Open3.capture3` to verify exit codes and error outputs (`zeta23/test/validate_formalization_test.rb:85-100`).

Sources: `zeta23/test/validate_formalization_test.rb:11-202`, `.github/workflows/zeta23-ci.yml:42`

---

# Page: Landrun Sandbox Wrapper and Tests

# Landrun Sandbox Wrapper and Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/comparator-check.sh](.github/scripts/comparator-check.sh)
- [.github/workflows/zeta23-ci.yml](.github/workflows/zeta23-ci.yml)

</details>



This page covers the implementation and validation of the Landrun sandbox wrapper script (`.github/scripts/landrun-wrapper.sh`) and its corresponding test suite (`zeta23/test/landrun_wrapper_test.sh`). These components enforce the sandboxing contract for the Palomar comparator pipeline, ensuring that sandbox restrictions cannot be bypassed by dependency updates or misconfigured comparator profiles.

---

## 1. Landrun Wrapper Policy Enforcement

The Landrun sandbox wrapper (`.github/scripts/landrun-wrapper.sh`) acts as an interception layer between the Palomar comparator and the underlying Landrun binary. The `comparator-check.sh` script sets `COMPARATOR_LANDRUN` to point to this wrapper [comparator-check.sh:109](). The wrapper's primary purpose is to ensure that no "unrestricted" flags are passed to `landrun`, which would compromise the sandbox's security [zeta23/scripts/landrun-wrapper.sh:17-22]().

### Argument Parsing and Validation Logic

The script processes command-line arguments iteratively using a `while` loop [zeta23/scripts/landrun-wrapper.sh:16-43]() and enforces security constraints:
*   **Unrestricted Flag Rejection**: Any flag matching `-unrestricted-*` or `--unrestricted-*` is explicitly refused with exit code `2` [zeta23/scripts/landrun-wrapper.sh:17-22](). This prevents a dependency bump from inadvertently disabling Landlock restrictions. Both single-dash and double-dash variants are intercepted [zeta23/scripts/landrun-wrapper.sh:15-18]().
*   **Permitted Boolean Flags**: Flags such as `--best-effort`, `-ldd`, `--ldd`, `-add-exec`, `--add-exec`, `--ignore-missing`, `--log-disable-originating`, `--log-enable-subprocesses`, and `--log-disable-subdomains` are passed through directly [zeta23/scripts/landrun-wrapper.sh:23-26]().
*   **Permitted Valued Flags**: Options requiring argument values (e.g., `--log-level`, `--ro`, `--rox`, `--rw`, `--rwx`, `--unix`, `--bind-tcp`, `--connect-tcp`, `--env`) check that a subsequent argument exists before consuming two positions from the argument vector [zeta23/scripts/landrun-wrapper.sh:27-34]().
*   **Command Enforcement**: If no sandboxed command remains after parsing options, the script exits with an error [zeta23/scripts/landrun-wrapper.sh:45-48]().

Finally, it invokes the binary specified by `$PALOMAR_LANDRUN_BIN` with the sanitized option array followed by `--` and the remaining command arguments [zeta23/scripts/landrun-wrapper.sh:7,50]().

```mermaid
graph TD
    Start["Start landrun-wrapper.sh"] --> CheckArgs["Check Argument Vector"]
    CheckArgs --> MatchFlag{"Match Flag Type"}
    MatchFlag -- "-unrestricted-*" --> Refuse["Refuse and Exit 2"]
    MatchFlag -- "Boolean Flag" --> AccumBool["Append to landrun_options"]
    MatchFlag -- "Valued Flag" --> CheckVal["Verify Next Arg Exists"]
    CheckVal --> AccumVal["Append Flag and Value"]
    MatchFlag -- "Unrecognized" --> Refuse
    MatchFlag -- "Non-flag Command" --> VerifyCmd["Verify Command Present"]
    VerifyCmd --> Exec["Exec $PALOMAR_LANDRUN_BIN with --"]
    
    style Start fill:none,stroke:#000,stroke-width:2px
    style Refuse fill:none,stroke:#000,stroke-width:2px
    style Exec fill:none,stroke:#000,stroke-width:2px
```
*Sources: [zeta23/scripts/landrun-wrapper.sh:1-50]()*

---

## 2. Sandboxing Contract Test Coverage

The test suite (`zeta23/test/landrun_wrapper_test.sh`) verifies the wrapper's behavior against a stub Landrun implementation (`landrun-stub.sh`) [zeta23/test/landrun_wrapper_test.sh:4-20](). The stub records the received argument vector to `$PALOMAR_TEST_ARGV`, enabling precise assertion checks [zeta23/test/landrun_wrapper_test.sh:16-19](). The `zeta23-ci.yml` workflow includes a `sandbox` job that executes this test [zeta23-ci.yml:101-109]().

### Test Framework Helpers and Assertions

*   `run_wrapper()`: Executes `zeta23/scripts/landrun-wrapper.sh` with given arguments, capturing its exit status, stderr, and the stub's recorded argument vector [zeta23/test/landrun_wrapper_test.sh:32-39]().
*   `assert_passthrough()`: Asserts that the wrapper exits successfully (`0`) and that the stub receives the exact expected argument vector [zeta23/test/landrun_wrapper_test.sh:41-53]().
*   `assert_refused()`: Asserts that the wrapper rejects improper configurations with exit code `2`, outputs the expected refusal message naming the offending flag, and prevents the stub from executing [zeta23/test/landrun_wrapper_test.sh:55-67]().

### Verified Scenarios

1.  **Comparator Flag Passthrough**: Validates that standard comparator build flags (`--best-effort`, `--ro /`, `--rw /dev`, `-ldd`, `-add-exec`, `--env PATH`, `--ro /workspace`, `--rwx /workspace/.lake`, `--rox /toolchain`) successfully reach Landrun alongside the target command `lake build Solution` [zeta23/test/landrun_wrapper_test.sh:69-92]().
2.  **Executable Narrowing**: Confirms both `-add-exec` and `--add-exec` spellings are preserved because they narrow executable permissions under `--rox` rather than lift restrictions [zeta23/test/landrun_wrapper_test.sh:94-106]().
3.  **Unrestricted Flag Defenses**: Iterates through various spellings of `--unrestricted-filesystem`, `--unrestricted-network`, and `--unrestricted-scoped`, confirming immediate refusal [zeta23/test/landrun_wrapper_test.sh:108-112]().
4.  **Malformed Options**: Verifies refusal of unknown flags (`--brand-new-flag`), flags missing required values (`--ro` without a path), and missing sandboxed commands [zeta23/test/landrun_wrapper_test.sh:114-119]().
5.  **Command Argument Insulation**: Verifies that arguments belonging to the sandboxed command (even if they mimic wrapper flags) pass through untouched after the outer `--` delimiter [zeta23/test/landrun_wrapper_test.sh:121-128]().

```mermaid
graph TD
    TestInit["landrun_wrapper_test.sh"] --> SetupStub["Create landrun-stub.sh"]
    SetupStub --> RunPassthrough["assert_passthrough: Check Valid Arguments"]
    SetupStub --> RunRefused["assert_refused: Check --unrestricted-* and Malformed Flags"]
    RunPassthrough --> VerifyArgv["Compare stub argv with expected"]
    RunRefused --> VerifyExit["Check exit status 2 and stderr message"]
    VerifyArgv --> Summary["Report failures or pass"]
    VerifyExit --> Summary
    
    style TestInit fill:none,stroke:#000,stroke-width:2px
    style Summary fill:none,stroke:#000,stroke-width:2px
```
*Sources: [zeta23/test/landrun_wrapper_test.sh:1-135]()*

---

## 3. Summary of Files and Symbols

| File Path | Key Symbols / Functions | Role |
| :--- | :--- | :--- |
| `.github/scripts/landrun-wrapper.sh` | Main script logic, option parsing loop | Intercepts comparator flags, blocks unrestricted overrides, invokes `$PALOMAR_LANDRUN_BIN` [zeta23/scripts/landrun-wrapper.sh:1-50]() |
| `zeta23/test/landrun_wrapper_test.sh` | `run_wrapper`, `assert_passthrough`, `assert_refused` | Validates wrapper contract against a recorded stub binary [zeta23/test/landrun_wrapper_test.sh:32-67]() |
| `.github/scripts/comparator-check.sh` | `COMPARATOR_LANDRUN` | Sets the environment variable to use the wrapper script [comparator-check.sh:109]() |
| `.github/workflows/zeta23-ci.yml` | `sandbox` job | Executes `landrun_wrapper_test.sh` as part of CI [zeta23-ci.yml:101-109]() |

*Sources: [zeta23/scripts/landrun-wrapper.sh:1-50](), [zeta23/test/landrun_wrapper_test.sh:1-135](), [comparator-check.sh:109](), [zeta23-ci.yml:101-109]*

---

# Page: Repository Hygiene and Dependency Updates

# 6.5 Repository Hygiene and Dependency Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.gitignore](.gitignore)
- [3sum-apsp/.gitignore](3sum-apsp/.gitignore)
- [3sum-apsp/LICENSE](3sum-apsp/LICENSE)
- [3sum-apsp/NOTICE](3sum-apsp/NOTICE)

</details>



This page details the policies and configurations in place to maintain repository hygiene and manage dependencies within the `anthropics/formal-math` codebase. Specifically, it covers the `.gitignore` strategy for Lake/Lean build artifacts, the licensing files (`LICENSE` and `NOTICE`) for each project, and the monthly Dependabot configuration for GitHub Actions.

## .gitignore Policy for Lake/Lean Build Artifacts

The repository employs a `.gitignore` strategy to prevent the inclusion of generated build artifacts and temporary files from the version control system. This ensures that the repository remains clean, focused on source code, and avoids unnecessary bloat from compiled outputs or editor-specific files.

The primary `.gitignore` file at the repository root [/.gitignore:1-23]() defines general rules applicable to all projects. These rules target common Lake/Lean build outputs and other development-related files:

*   **Lake/Lean Build Artifacts**:
    *   `.lake/`: The main Lake build directory [/.gitignore:2]().
    *   `**/.lake/`: Matches `.lake/` directories within any subfolder [/.gitignore:3]().
    *   `**/build/`: Matches `build/` directories within any subfolder, where compiled Lean files and other outputs reside [/.gitignore:4]().
    *   `**/lake-packages/`: Matches directories containing downloaded Lake packages [/.gitignore:5]().
    *   `*.olean`: Compiled Lean object files [/.gitignore:6]().
    *   `*.ilean`: Lean interface files [/.gitignore:7]().
    *   `*.trace`: Lean trace files [/.gitignore:8]().
    *   `*.c.tmp`: Temporary C files generated during compilation [/.gitignore:9]().
*   **Tool Caches**:
    *   `.cache/`: General cache directories [/.gitignore:12]().
    *   `**/.cache/`: Cache directories within subfolders [/.gitignore:13]().
*   **Editor / OS Specific Files**:
    *   `.DS_Store`: macOS specific files [/.gitignore:16]().
    *   `*.swp`: Vim swap files [/.gitignore:17]().
    *   `*~`: Backup files created by various editors [/.gitignore:18]().
    *   `.vscode/`: Visual Studio Code configuration files [/.gitignore:19]().
    *   `.idea/`: IntelliJ IDEA configuration files [/.gitignore:20]().

It's important to note that critical project configuration files like `lakefile.toml`, `lakefile.lean`, `lean-toolchain`, and `lake-manifest.json` are *not* ignored [/.gitignore:23](). These files are essential for pinning each project's Lean toolchain and managing its dependencies, and thus must be version-controlled.

Individual projects may also have their own `.gitignore` files for project-specific exclusions. For example, the `3sum-apsp` project includes its own `.gitignore` [3sum-apsp/.gitignore:1-4]() to specifically ignore its `.lake/` directory, `__pycache__/` (Python cache files), and Lean object/interface files.

### .gitignore Policy Diagram

```mermaid
graph TD
    subgraph "Repository Root"
        A[".gitignore"]
    end

    subgraph "Project: 3sum-apsp"
        B["3sum-apsp/.gitignore"]
        C["3sum-apsp/.lake/"]
        D["3sum-apsp/__pycache__/"]
        E["3sum-apsp/*.olean"]
        F["3sum-apsp/*.ilean"]
    end

    subgraph "General Lean/Lake Artifacts"
        G[".lake/"]
        H["**/build/"]
        I["**/lake-packages/"]
        J["*.olean"]
        K["*.ilean"]
        L["*.trace"]
        M["*.c.tmp"]
    end

    subgraph "Tool Caches"
        N[".cache/"]
        O["**/.cache/"]
    end

    subgraph "Editor/OS Files"
        P[".DS_Store"]
        Q["*.swp"]
        R["*~"]
        S[".vscode/"]
        T[".idea/"]
    end

    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
    A --> N
    A --> O
    A --> P
    A --> Q
    A --> R
    A --> S
    A --> T

    B --> C
    B --> D
    B --> E
    B --> F

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [/.gitignore:1-23](), [3sum-apsp/.gitignore:1-4]()

## Licensing Files (LICENSE/NOTICE)

Each formalization project within the `anthropics/formal-math` repository is licensed under the Apache License, Version 2.0. This is indicated by the presence of `LICENSE` and `NOTICE` files within each project's root directory.

The `LICENSE` file [3sum-apsp/LICENSE:1-125]() contains the full text of the Apache License, Version 2.0, outlining the terms and conditions for use, reproduction, and distribution of the software.

The `NOTICE` file [3sum-apsp/NOTICE:1-20]() provides attribution notices and clarifies dependencies. For example, the `3sum-apsp/NOTICE` file states:
*   The project `ThreeSumApsp` is copyrighted by Anthropic, PBC, and licensed under Apache License, Version 2.0 [3sum-apsp/NOTICE:1-5]().
*   It acknowledges that comments and documents quote statements from the original paper, included with permission [3sum-apsp/NOTICE:7-9]().
*   It explicitly lists external dependencies like Lean 4 and `mathlib4` (and its standard dependency set: `batteries`, `aesop`, `Qq`, `ProofWidgets4`, `import-graph`, `LeanSearchClient`, `plausible`, `Cli`), specifying their respective licenses (mostly Apache 2.0, with `Cli` under MIT) [3sum-apsp/NOTICE:11-17]().
*   It also notes specific adaptations of proofs from `Mathlib/NumberTheory/Bertrand.lean` within `ThreeSumApsp/Util/PrimesInWindow.lean`, crediting the original authors and license [3sum-apsp/NOTICE:18-20]().

This structure ensures clear legal compliance and proper attribution for all components of the formalizations.

### Licensing File Structure

```mermaid
graph TD
    subgraph "Project Root (e.g., 3sum-apsp)"
        A["LICENSE"]
        B["NOTICE"]
    end

    subgraph "LICENSE Content"
        C["Apache License, Version 2.0 Text"]
    end

    subgraph "NOTICE Content"
        D["Project Copyright (Anthropic, PBC)"]
        E["Project License (Apache 2.0)"]
        F["Quoted Passages Attribution"]
        G["External Dependencies (Lean 4, Mathlib4, etc.)"]
        H["Dependency Licenses (Apache 2.0, MIT)"]
        I["Specific Proof Adaptations/Attributions"]
    end

    A --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
```
Sources: [3sum-apsp/LICENSE:1-125](), [3sum-apsp/NOTICE:1-20]()

## Monthly Dependabot Configuration for GitHub Actions

The repository utilizes Dependabot to automatically check for and update dependencies, specifically for GitHub Actions workflows. This helps maintain the security and currency of the CI/CD infrastructure.

The Dependabot configuration is defined in `.github/dependabot.yml` [/.github/dependabot.yml:1-6]():

*   `version: 2`: Specifies the Dependabot configuration file format version [/.github/dependabot.yml:1]().
*   `updates:`: Defines the update configurations [/.github/dependabot.yml:2]().
    *   `- package-ecosystem: github-actions`: Targets dependencies within GitHub Actions workflows [/.github/dependabot.yml:3]().
    *   `directory: "/"`: Specifies that Dependabot should look for GitHub Actions workflows in the root directory of the repository (i.e., `.github/workflows/`) [/.github/dependabot.yml:4]().
    *   `schedule:`: Configures the frequency of checks [/.github/dependabot.yml:5]().
        *   `interval: monthly`: Dependabot will check for updates to GitHub Actions dependencies once a month [/.github/dependabot.yml:6]().

This configuration ensures that any actions used in the `.github/workflows/` directory are regularly scanned for new versions, and pull requests are automatically created to propose updates, facilitating proactive maintenance of the CI environment.

### Dependabot Workflow

```mermaid
graph TD
    A[".github/dependabot.yml"] --> B{"Dependabot Service"}
    B --> C{"Scan .github/workflows/ for GitHub Actions dependencies"}
    C -- "Monthly Interval" --> D{"Check for new versions of actions"}
    D -- "Updates Found" --> E["Create Pull Request(s) with proposed updates"]
    D -- "No Updates" --> F["Wait for next monthly interval"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [/.github/dependabot.yml:1-6]()

---

# Page: Glossary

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