<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/formal-math · page 2 Challenge / Solution Verification Model · fetched 2026-11-22 -->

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

