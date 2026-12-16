<!-- source: DeepWiki mcp.deepwiki.com · repo ShadowSwaps/REA-Reconstruction-Companion · extra page Validation, Cryptography & Performance References · fetched 2026-11-16 -->

# Validation, Cryptography & Performance References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md](skills/rea-reconstruction-companion/references/cryptographic-compatibility.md)
- [skills/rea-reconstruction-companion/references/performance.md](skills/rea-reconstruction-companion/references/performance.md)
- [skills/rea-reconstruction-companion/references/reconstruction-methods.md](skills/rea-reconstruction-companion/references/reconstruction-methods.md)
- [skills/rea-reconstruction-companion/references/research-basis.md](skills/rea-reconstruction-companion/references/research-basis.md)
- [skills/rea-reconstruction-companion/references/validation-methods.md](skills/rea-reconstruction-companion/references/validation-methods.md)

</details>



## Purpose and Scope

This section details the auxiliary reference manuals located in `skills/rea-reconstruction-companion/references/` that govern specialized verification, cryptographic interoperability, performance engineering, and the academic/empirical research basis of the REA Reconstruction Companion skill [skills/rea-reconstruction-companion/references/validation-methods.md:1-3](), [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:1-3](), [skills/rea-reconstruction-companion/references/performance.md:1-3](), [skills/rea-reconstruction-companion/references/research-basis.md:1-3](). These documents provide modular guidance for investigators addressing specific technical hurdles without mandating external runtime frameworks or violating the core no-additional-charges rule [skills/rea-reconstruction-companion/references/validation-methods.md:1-3]().

Sources: `skills/rea-reconstruction-companion/references/validation-methods.md:1-3`, `skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:1-3`, `skills/rea-reconstruction-companion/references/performance.md:1-3`, `skills/rea-reconstruction-companion/references/research-basis.md:1-3`

---

## Focused Validation & Reconstruction Methods

The validation framework synthesizes structured evidence collection, differential testing, mutation testing, and executable interface contracts [skills/rea-reconstruction-companion/references/validation-methods.md:1-35](), [skills/rea-reconstruction-companion/references/reconstruction-methods.md:1-49]().

### Bounded Differential Fuzzing
Differential fuzzing compares equivalent inputs against an independent reference corpus and a reconstruction target using a defined comparator for outputs, errors, and state effects [skills/rea-reconstruction-companion/references/validation-methods.md:5-8](). Execution requires an authorized disposable environment, input-size limits, time/resource budgets, and explicit seed management [skills/rea-reconstruction-companion/references/validation-methods.md:5-8](). Discrepancies are classified before implementation edits are applied, and reproducers are minimized while retaining regression fixtures [skills/rea-reconstruction-companion/references/validation-methods.md:11-13]().

### Targeted Mutation Testing
Targeted mutation testing introduces plausible faults (such as inverted guards, off-by-one boundary checks, or ignored authentication failures) into a disposable copy of the reconstruction code [skills/rea-reconstruction-companion/references/validation-methods.md:15-18](). Outcomes for each mutant are classified into standard categories:
* **Killed:** A relevant test assertion detects the deliberate behavioral error [skills/rea-reconstruction-companion/references/validation-methods.md:21-21]().
* **Survived:** Tested behavior fails to distinguish the mutant, indicating a coverage or oracle gap [skills/rea-reconstruction-companion/references/validation-methods.md:22-22]().
* **Not covered:** The mutated code path is not exercised during test execution [skills/rea-reconstruction-companion/references/validation-methods.md:23-23]().
* **Invalid/equivalent:** The mutation cannot execute or exhibits no meaningful behavioral divergence [skills/rea-reconstruction-companion/references/validation-methods.md:24-24]().
* **Inconclusive:** Timeouts or infrastructure failures invalidate the test run [skills/rea-reconstruction-companion/references/validation-methods.md:25-25]().

### Executable Interface Contracts
To govern actual consumer/provider boundaries, observed or proposed interactions are expressed as executable test cases [skills/rea-reconstruction-companion/references/validation-methods.md:29-31](). These contracts verify request/response schemas, error semantics, missing versus null fields, retry behavior, and observable side effects without relying on external paid testing APIs [skills/rea-reconstruction-companion/references/validation-methods.md:31-33]().

```mermaid
graph TD
    subgraph "Validation Pipeline"
        A["ReferenceCorpus"] --> B["BoundedDifferentialFuzzing"]
        C["DisposableReconstructionCopy"] --> D["TargetedMutationTesting"]
        E["ObservedBoundaries"] --> F["ExecutableInterfaceContracts"]
        B --> G["BehavioralDiscrepancyClassification"]
        D --> H["MutationOutcomeTaxonomy"]
        F --> I["ConsumerProviderVerification"]
    end
```
Sources: `skills/rea-reconstruction-companion/references/validation-methods.md:1-36`, `skills/rea-reconstruction-companion/references/reconstruction-methods.md:1-49`

---

## Cryptographic Compatibility

The cryptographic compatibility reference (`cryptographic-compatibility.md`) establishes a structured process for analyzing encrypted formats, database fields, messages, and protocols [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:1-4](). 

### Interoperability Profile Fields
Investigators document cryptographic mechanisms across distinct architectural dimensions rather than relying on algorithm names or high-entropy data blobs [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:5-19]():

| Field | What to Establish |
| --- | --- |
| **Primitive and variant** | Exact algorithm, mode, variant, and parameter constraints [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:11-11](). |
| **Key representation** | Byte length, encoding rules, and authorized key identifier sources [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:12-12](). |
| **Derivation** | KDF version, salt representation, work factors, and memory parameters [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:13-13](). |
| **Nonce/IV** | Length, encoding, uniqueness rules, and layout positioning [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:14-14](). |
| **Authentication** | Tag length, Associated Authenticated Data (AAD) byte ordering, and failure verification rules [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:15-15](). |
| **Padding and serialization** | Padding modes, byte order, character encoding, and base64 specification variants [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:16-16](). |

### Independent Vectors and Rejection Tests
Compliance verification requires testing against known-answer vectors from official standards or maintained libraries, as well as executing negative rejection tests (e.g., modified ciphertexts, truncated tags, invalid AAD, or incorrect nonces) to ensure proper authentication failure handling [skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:23-30]().

```mermaid
graph TD
    subgraph "Cryptographic Verification"
        J["CiphertextFormatOrMessage"] --> K["InteroperabilityProfileAnalysis"]
        K --> L["PrimitiveKeyDerivationCheck"]
        K --> M["AEADAuthenticationValidation"]
        L --> N["KnownAnswerVectorTesting"]
        M --> O["NegativeRejectionTesting"]
        N --> P["CryptographicCompatibilityReport"]
        O --> P
    end
```
Sources: `skills/rea-reconstruction-companion/references/cryptographic-compatibility.md:1-31`

---

## Performance Engineering & Benchmarking

The performance reference (`performance.md`) guides workflow decisions when profiling reference behavior or optimizing reconstructions [skills/rea-reconstruction-companion/references/performance.md:1-4](). 

### Workload Definition and Baselines
Optimization begins by identifying critical user journeys (launch, interaction, search, save/sync, import/export) and defining realistic data scales and concurrency limits [skills/rea-reconstruction-companion/references/performance.md:5-8](). Baselines separate cold-start behavior from warmed steady-state performance while controlling environment variables such as runtime mode, hardware profile, and cache state [skills/rea-reconstruction-companion/references/performance.md:13-16]().

### Bottleneck Attribution (The USE Method)
Investigators apply resource-oriented strategies to attribute latency and resource exhaustion to computation, rendering, locks, memory allocation, storage I/O, IPC, or network overhead using resource utilization, saturation, and error metrics [skills/rea-reconstruction-companion/references/performance.md:19-22](). Proposed optimizations are systematically evaluated against correctness tradeoffs and regression thresholds [skills/rea-reconstruction-companion/references/performance.md:29-35]().

Sources: `skills/rea-reconstruction-companion/references/performance.md:1-36`

---

## Research Basis and Methodological Limits

The research basis reference (`research-basis.md`) indexes foundational academic literature, industry standards, and engineering methodologies that inform the design of the REA Reconstruction Companion [skills/rea-reconstruction-companion/references/research-basis.md:1-86](). Key foundations include:

* **R1 Architecture Reconstruction:** SEI guidelines on question-led architectural investigation and view fusion [skills/rea-reconstruction-companion/references/research-basis.md:5-9]().
* **R2 Feature Location:** Scenario-driven feature-to-code mapping via static and dynamic evidence [skills/rea-reconstruction-companion/references/research-basis.md:11-15]().
* **R3 Decompiler Assumptions:** Ghidra analysis principles for validating pseudocode boundaries and data types [skills/rea-reconstruction-companion/references/research-basis.md:17-21]().
* **R4 Reproducible Artifacts:** ACM CCS guidelines for preserving runnable inputs, steps, and contexts [skills/rea-reconstruction-companion/references/research-basis.md:23-27]().
* **R5 Differential Testing:** McKeeman's comparative testing methodology and failure reduction [skills/rea-reconstruction-companion/references/research-basis.md:29-33]().
* **R6 Metamorphic Testing:** Chen et al.'s approach for relation-based testing without exact-result oracles [skills/rea-reconstruction-companion/references/research-basis.md:35-39]().
* **R7 State Models:** Hypothesis and LearnLib stateful testing models for sequence-dependent behavior [skills/rea-reconstruction-companion/references/research-basis.md:41-45]().
* **R8 Combinatorial Coverage:** NIST SP 800-142 practical combinatorial testing for configuration spaces [skills/rea-reconstruction-companion/references/research-basis.md:47-51]().
* **R10 Resource Bottlenecks:** Brendan Gregg's USE method for attribute-based performance troubleshooting [skills/rea-reconstruction-companion/references/research-basis.md:59-63]().
* **R11 Benchmark Controls:** Google Benchmark guidance on warmup, repetition statistics, and drift control [skills/rea-reconstruction-companion/references/research-basis.md:65-69]().

Sources: `skills/rea-reconstruction-companion/references/research-basis.md:1-86`

---

