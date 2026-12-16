<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/security-audit-skill · page 2 Six-Phase Audit Pipeline · fetched 2026-11-19 -->

# Six-Phase Audit Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/security-audit/SKILL.md](skills/security-audit/SKILL.md)

</details>



The `security-audit-skill` operates through a structured, six-phase pipeline designed to transform a raw codebase into a verified set of security findings. This pipeline moves from high-level architectural mapping and deterministic coverage setup to coverage-led hunting, independent candidate validation, structured schema enforcement, independent record verification, and target-neutral reporting [README.md:9-16]().

The orchestration follows a strict sequence to ensure that findings are grounded in actual trust boundaries and data flows of the application [skills/security-audit/SKILL.md:77-87]().

### Pipeline Architecture Overview

The following diagram maps the logical pipeline phases to concrete file artifacts and execution components across the codebase.

**Pipeline Data Flow and Code Entity Mapping**
```mermaid
graph TD
    subgraph "Phase1:Recon"
        A["RECONNAISSANCE.md"] --> B["architecture.md"]
        A --> C["coverage-ledger.json"]
    end

    subgraph "Phase2:Hunt"
        C --> D["HUNTING.md"]
        E["ATTACK-CLASSES.md"] --> D
        D --> F["coverage-critic"]
    end

    subgraph "Phase3:Validation"
        F --> G["CandidateValidation"]
    end

    subgraph "Phase4to6:OutputAndVerification"
        G --> H["findings.json"]
        H --> I["validate-findings.cjs"]
        I --> J["REPORT.md"]
        I --> K["FINDINGS-DETAIL.md"]
        I --> L["NEEDS-VALIDATION.md"]
    end

    style B stroke-width:2px
    style C stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:2px
```
**Sources:** [README.md:9-16](), [skills/security-audit/SKILL.md:77-87]()

---

## Phase 1: Reconnaissance

The pipeline begins by deploying parallel `research` agents to map architecture, trust boundaries, input surfaces, and prior evidence [README.md:11](). This phase populates `architecture.md` and initializes `coverage-ledger.json` [README.md:11]().

For details, see [Phase 1: Reconnaissance](#2.1).

**Sources:** [README.md:9-11](), [skills/security-audit/RECONNAISSANCE.md:1-44]()

---

## Phase 2: Coverage-Led Vulnerability Hunting

In Phase 2, isolated `general` agents are assigned specific coverage units from `coverage-ledger.json` [README.md:12](). Hunters execute checks against code paths, record their results, and interact with coverage critics to identify unexamined gaps [README.md:12]().

For details, see [Phase 2: Coverage-Led Vulnerability Hunting](#2.2).

### Coverage Ledger Model

The coverage ledger (`coverage-ledger.json`) tracks units of work, canonical coverage IDs, execution statuses, local checks, and state invariants [README.md:11]().

For details, see [Coverage Ledger Model](#2.2.1).

**Sources:** [README.md:12](), [skills/security-audit/HUNTING.md:1-108]()

---

## Phase 3: Candidate Validation

Every discovered candidate is routed to a fresh, independent verifier [README.md:13](). Verifiers apply a disprove-first mandate, utilizing sandboxed reproduction to test exploitability before records are written [README.md:13]().

For details, see [Phase 3: Candidate Validation](#2.3).

**Sources:** [README.md:13](), [skills/security-audit/VALIDATION-AND-REPORTING.md:3-30]()

---

## Phases 4–6: Structured Output, Record Verification & Reporting

The final stages enforce machine-readable output schemas (`findings.json` validated via `validate-findings.cjs`), perform fresh-eyes independent record verification with replacement re-verification, and derive target-neutral reports (`REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md`) [README.md:14-16]().

For details, see [Phases 4–6: Structured Output, Record Verification & Reporting](#2.4).

**Sources:** [README.md:14-16](), [skills/security-audit/VALIDATION-AND-REPORTING.md:31-108]()

---

### System Entity Mapping

The following sequence diagram illustrates how parent orchestration interacts with delegated agent roles and validation scripts during pipeline execution.

**Execution Sequence and Component Interaction Map**
```mermaid
sequenceDiagram
    participant Parent as "ParentAgent"
    participant ResearchAgent as "researchAgent"
    participant GeneralAgent as "generalAgent"
    participant Validator as "validate-findings.cjs"
    participant FS as "Filesystem"

    Parent->>ResearchAgent: "Execute Phase 1 Reconnaissance"
    ResearchAgent-->>FS: "Write architecture.md & coverage-ledger.json"
    Parent->>GeneralAgent: "Execute Phase 2 Coverage-Led Hunting"
    GeneralAgent-->>FS: "Update coverage-ledger.json & write results"
    Parent->>ResearchAgent: "Execute Phase 3 Candidate Validation"
    ResearchAgent-->>FS: "Validate or reject candidates"
    Parent->>FS: "Write findings.json (Phase 4)"
    Parent->>Validator: "Run validate-findings.cjs"
    Validator-->>Parent: "Schema & semantic pass/fail"
    Parent->>ResearchAgent: "Execute Phase 5 Independent Record Verification"
    ResearchAgent-->>FS: "Verify or replace records"
    Parent->>FS: "Derive REPORT.md & FINDINGS-DETAIL.md (Phase 6)"
```
**Sources:** [README.md:9-18](), [skills/security-audit/SKILL.md:21-28]()

---

