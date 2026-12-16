<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/Research · page 5 BentSum Formal Verification (Lean 4) · fetched 2026-12-14 -->

# BentSum Formal Verification (Lean 4)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cryptography/BentSum/README.md](Cryptography/BentSum/README.md)
- [Cryptography/BentSum/lean/README.md](Cryptography/BentSum/lean/README.md)

</details>



## Purpose and scope

This page introduces the Lean 4 formalization of BentSum’s results and how it relates to the project’s paper. The formalization covers the weight-congruence result and counterexamples to the bent-sum and derivative conjectures; this parent page summarizes the project structure and links to detailed pages on the proof modules, build setup, and paper. [Cryptography/BentSum/README.md:10-19]()[Cryptography/BentSum/README.md:21-37]()[Cryptography/BentSum/lean/README.md:1-5]()

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

## Project at a glance

BentSum studies counterexamples to two conjectures about Boolean functions and bent functions. The Lean development formalizes the main results and follows the mathematics of the paper, though its organization and numbering differ from the paper’s. [Cryptography/BentSum/README.md:10-19]()[Cryptography/BentSum/lean/README.md:1-5]()

| Area | High-level role | Details |
|---|---|---|
| Proof modules | Define the Boolean-function framework and formalize the congruence and counterexamples. | [Proof Modules](#5.1) |
| Lean toolchain and build | Document the Lean and Mathlib versions and the build/check workflow. | [Lean Toolchain and Build](#5.2) |
| Paper | Relate the paper sources to the formalized results. | [BentSum Paper](#5.3) |

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

## Results and formalization map

The project README presents three main results: a weight congruence for sums of two bent functions, counterexamples to the bent-sum conjecture, and counterexamples to the derivative conjecture. The Lean README identifies corresponding theorem names, including `BentSum.IsBentSum.two_pow_dvd_wt`, `BentSum.not_bentSumConjecture`, and `BentSum.not_derivativeConjecture`. [Cryptography/BentSum/README.md:21-37]()[Cryptography/BentSum/README.md:53-59]()[Cryptography/BentSum/lean/README.md:10-14]()

**Diagram: BentSum results mapped to Lean theorem names**

```mermaid
flowchart LR
    A["Weight congruence"] --> B["BentSum.IsBentSum.two_pow_dvd_wt"]
    C["Bent-sum conjecture counterexamples"] --> D["BentSum.not_bentSumConjecture"]
    E["Derivative conjecture counterexamples"] --> F["BentSum.not_derivativeConjecture"]
    B --> G["BentSum Lean 4 formalization"]
    D --> G
    F --> G
```

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

## How the project fits together

The repository README points to the paper PDF and Lean directory. The Lean README describes the formalization as covering the main results of `../paper/main.tex` and provides the build instructions. For the paper sources and their relationship to the proofs, see [BentSum Paper](#5.3). [Cryptography/BentSum/README.md:3-7]()[Cryptography/BentSum/lean/README.md:1-5]()[Cryptography/BentSum/lean/README.md:16-24]()

**Diagram: BentSum project entry points mapped to repository entities**

```mermaid
flowchart TB
    A["BentSum project"] --> B["Cryptography/BentSum/README.md"]
    B --> C["paper/main.pdf"]
    B --> D["lean/"]
    D --> E["BentSum.lean"]
    D --> F["BentSum/Basic.lean"]
    D --> G["BentSum/Congruence.lean"]
    D --> H["BentSum/Counterexample.lean"]
    D --> I["BentSum/Derivative.lean"]
    D --> J["lake build"]
    C --> K["Paper sources: see 5.3"]
    E --> L["Proof modules: see 5.1"]
    J --> M["Toolchain and build: see 5.2"]
```

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

## Proof status and scope

The Lean README reports that `lake build` succeeds without warnings or `sorry`, and that the development does not use `native_decide`. It lists the standard axioms used by the three main theorems. The README also identifies a small number of differences between formal statements and the paper, including the scope of the weight-congruence statement. See [Proof Modules](#5.1) for the formalization details and [BentSum Paper](#5.3) for the correspondence. [Cryptography/BentSum/lean/README.md:7-14]()[Cryptography/BentSum/lean/README.md:105-129]()

Sources: `Cryptography/BentSum/lean/README.md`

## Child pages

- [Proof Modules](#5.1) — Overview of `BentSum.lean` and its modules: `Basic.lean`, `Congruence.lean`, `Derivative.lean`, and `Counterexample.lean`. [Cryptography/BentSum/lean/README.md:88-103]()
- [Lean Toolchain and Build](#5.2) — Toolchain and Mathlib versions, dependency setup, and commands for building and checking the proofs. [Cryptography/BentSum/README.md:42-51]()[Cryptography/BentSum/lean/README.md:16-24]()
- [BentSum Paper](#5.3) — Paper sources and their relationship to the Lean formalization. [Cryptography/BentSum/lean/README.md:1-5]()

Sources: `Cryptography/BentSum/README.md`, `Cryptography/BentSum/lean/README.md`

---

