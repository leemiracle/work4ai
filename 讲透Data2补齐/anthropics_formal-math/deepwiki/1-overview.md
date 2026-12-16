<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · page 1 Overview · fetched 2026-11-22 -->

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

