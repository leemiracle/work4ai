<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/security-audit-skill · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/HUNTING.md](skills/security-audit/HUNTING.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)
- [skills/security-audit/report-schema.json](skills/security-audit/report-schema.json)

</details>



This page provides technical definitions for codebase-specific terms, jargon, data structures, and operational flows used within the `security-audit-skill`. It maps natural language terminology used in prompts and documentation to specific implementation details, data schemas, and code entities.

## Core Jargon & Operational Concepts

### Coverage Unit & Canonical Coverage IDs
*   **Coverage Unit**: A discrete, assignable unit of work representing a specific trust boundary, input surface, or attack class scope within the codebase ledger (`coverage-ledger.json`). Units track execution attempts, local checks, and verification states.
*   **Canonical Coverage ID**: A stable, unique identifier assigned to each coverage unit (e.g., matching structured patterns in ledger validation) used to track progress and prevent duplicate work across hunter waves [SKILL.md:60-60]().

### Fingerprint
*   **Fingerprint**: A stable, source-derived identifier (`[A-Za-z0-9][A-Za-z0-9._:/@+-]*`) assigned to a finding. It remains invariant across different validation states, re-runs, and report generations, enabling multi-run tracking and deduplication [report-schema.json:14-19]().

### Hunter Wave
*   **Hunter Wave**: An orchestrated execution phase (Phase 2) where the parent assigns planned ledger units to delegated `general` agents. Hunters operate concurrently or sequentially within strict scope bounds, returning structured results without violating independence boundaries [HUNTING.md:3-10]().

### Coverage Critic
*   **Coverage Critic**: The evaluation mechanism and feedback loop (or agent role) that reviews coverage ledger progress, evaluates stop conditions, determines whether remaining units are `deferred` due to budget constraints, and ensures exhaustive exploration before candidate validation [SKILL.md:60-60]().

### Artifact Promotion
*   **Artifact Promotion**: The secure, parent-side procedure that ingests raw files from an agent's untrusted `scratch/` directory into the retained `artifacts/` directory. It enforces strict path validation (rejecting absolute/relative path traversal), regular file verification (`fstat` link count = 1), and explicit byte limits before copying [SKILL.md:68-76]().

```mermaid
sequenceDiagram
    participant A as "Agent / Sandbox"
    participant S as "scratch/ directory"
    participant P as "Parent Promotion Code [SKILL.md:68]"
    participant R as "artifacts/ directory"

    A->>S: "Writes output file"
    P->>S: "Walks path no-follow & checks fstat [SKILL.md:72-74]"
    Note over P: "Verifies regular file, link count = 1, byte limits"
    P->>R: "Creates missing directories exclusively [SKILL.md:77]"
    P->>R: "Copies verified bytes & re-verifies fstat [SKILL.md:75-76]"
```
**Sources:** [SKILL.md:68-76]()

### Verdicts
*   **Verdict**: The final adjudication state of a finding record in `findings.json`. Validated branches include `confirmed`, `needs_validation`, and `rejected`, each governed by strict schema rules [report-schema.json:5-13]().

### Profiles
*   **Run Profiles**: Execution configurations (`quick`, `standard`, `deep`) that govern cost budgets, critique depth, agent concurrency limits, and resource constraints for an audit run [SKILL.md:10-15]().

### Sinks
*   **Sink**: A dangerous function, API, or system boundary where untrusted input can cause security invariant failures or execution harm (e.g., SQL execution, command evaluation, memory writes) [report-schema.json:49-49]().

---

## Terminology Reference Table

| Term | Technical Definition | Code Pointer |
| :--- | :--- | :--- |
| **Coverage Unit** | Discrete inspectable code boundary or input surface tracked in the ledger. | [SKILL.md:60-60]() |
| **Fingerprint** | Stable source-derived identifier persisting across validation states. | [report-schema.json:14-19]() |
| **Hunter Wave** | Orchestrated assignment of ledger units to delegated `general` agents. | [HUNTING.md:3-10]() |
| **Coverage Critic** | Ledger evaluation loop managing stop conditions and budget deferrals. | [SKILL.md:60-60]() |
| **Artifact Promotion** | Secure parent-side ingestion of scratch files with fstat and byte-limit checks. | [SKILL.md:68-76]() |
| **Verdict** | Adjudication status (`confirmed`, `needs_validation`, `rejected`) in findings. | [report-schema.json:5-13]() |
| **Run Profile** | Configuration (`quick`, `standard`, `deep`) controlling budgets and depth. | [SKILL.md:10-15]() |
| **Sink** | Dangerous operational endpoint where untrusted data impacts security. | [report-schema.json:49-49]() |

**Sources:** [SKILL.md:60-76](), [HUNTING.md:3-10](), [report-schema.json:5-49]().

---

## Technical Architecture Diagrams

### Natural Language to Code Entity Mapping: Glossary & Pipeline
This diagram bridges conceptual glossary terms and phase names to their corresponding code modules, schemas, and validators.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_CU["Coverage Unit"]
        NL_AP["Artifact Promotion"]
        NL_VD["Verdict / Finding"]
    end

    subgraph "Code Entity Space"
        LEDGER["coverage-ledger.json"]
        SKILL_MD["SKILL.md"]
        REPORT_SCHEMA["report-schema.json"]
        VALIDATOR["validate-findings.cjs"]
    end

    NL_CU --> LEDGER
    NL_AP --> SKILL_MD
    NL_VD --> REPORT_SCHEMA
    REPORT_SCHEMA --> VALIDATOR
```
**Sources:** [SKILL.md:60-76](), [report-schema.json:1-15]()

### Data Flow: Finding Lifecycle & Validation
This diagram traces a finding from initial hunter discovery through sandboxed execution, artifact promotion, and strict schema validation.

```mermaid
sequenceDiagram
    participant G as "general agent [SKILL.md:26]"
    participant S as "scratch/ directory [SKILL.md:37]"
    participant P as "Parent Promotion [SKILL.md:68]"
    participant V as "validate-findings.cjs [SKILL.md:79]"

    G->>S: "Writes candidate output"
    P->>S: "Validates fstat & link count [SKILL.md:72-74]"
    P->>P: "Promotes to artifacts/ findings.json [SKILL.md:77]"
    P->>V: "Invokes validator check"
    V->>V: "Enforces report-schema.json [report-schema.json:1-13]"
```
**Sources:** [SKILL.md:26-77](), [report-schema.json:1-13]()