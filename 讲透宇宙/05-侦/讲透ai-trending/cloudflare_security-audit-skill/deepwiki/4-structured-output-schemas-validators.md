<!-- source: DeepWiki mcp.deepwiki.com · repo cloudflare/security-audit-skill · page 4 Structured Output: Schemas & Validators · fetched 2026-11-19 -->

# Structured Output: Schemas & Validators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/security-audit/report-schema.json](skills/security-audit/report-schema.json)
- [skills/security-audit/validate-findings.cjs](skills/security-audit/validate-findings.cjs)

</details>



The `security-audit-skill` produces machine-readable artifacts, primarily `findings.json` and `coverage-ledger.json`. These structured outputs ensure that discoveries and audit progression can be integrated into downstream security workflows, tracking systems, or automated remediation pipelines without manual parsing of natural language reports. Two zero-dependency Node.js validators enforce strict syntactic and semantic adherence to these contracts.

### High-Level Architecture & Data Flow

The following diagram maps the transition of audit findings from natural language exploration into code-level schema entities enforced by validation scripts.

**Diagram: Audit Logic to Structured Schema Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Hunt["VulnerabilityHuntingPhase2"] -- "Identifies bug" --> NL_Val["AdversarialValidationPhase3"]
        NL_Val -- "Success" --> NL_Draft["DraftFindingObject"]
    end

    subgraph "CodeEntitySpace"
        NL_Draft -- "Mapped to" --> CE_Schema["report-schema.json"]
        CE_Schema -- "Enforces" --> CE_Branch["oneOfConfirableBranch"]
        CE_Branch -- "Requires" --> CE_Trace["trace: kind entrypoint -> sink"]
    end
```
**Sources:** [skills/security-audit/report-schema.json:1-12](), [skills/security-audit/validate-findings.cjs:7-17]()

---

### findings.json Schema Reference

The `report-schema.json` file serves as the single source of truth for the structure of `findings.json`. It utilizes a strict `oneOf` pattern to categorize reporting branches into confirmed vulnerabilities, findings needing validation, and rejected hypotheses [skills/security-audit/report-schema.json:4-12](). 

Confirmed findings require extensive metadata including remediation strategies, likelihood and impact scores, and structured data-flow traces [skills/security-audit/report-schema.json:40-182]().

For a full breakdown of required fields, enum values, and trace/evidence shapes, see [findings.json Schema Reference](#4.1).

**Sources:** [skills/security-audit/report-schema.json:1-203]()

---

### validate-findings.cjs

To ensure output integrity, the skill includes the dependency-free script `validate-findings.cjs`. This utility performs safe file ingestion, enforces text size limits, interprets a subset of JSON Schema, and validates complex semantic rules such as fingerprint sorting and entrypoint-to-sink trace ordering [skills/security-audit/validate-findings.cjs:7-49]().

For CLI usage, export APIs, and interpreter details, see [validate-findings.cjs](#4.2).

**Sources:** [skills/security-audit/validate-findings.cjs:7-50]()

---

### validate-coverage-ledger.cjs

The ledger validator ensures that audit coverage tracking remains consistent across runs. It enforces limits, preflight file scanning, canonical coverage ID formatting, and unit/attempt state invariants within `coverage-ledger.json` [skills/security-audit/validate-coverage-ledger.cjs:1-50]().

For details on ledger internals and sanitization rules, see [validate-coverage-ledger.cjs](#4.3).

**Sources:** [skills/security-audit/validate-coverage-ledger.cjs:1-60]()

---

### Validator Test Suites

Both validators are backed by robust test suites (`validate-findings.test.cjs` and `validate-coverage-ledger.test.cjs`) that exercise valid and invalid fixtures, input size limits, and edge cases. 

For instructions on running the test suites and fixture structures, see [Validator Test Suites](#4.4).

**Sources:** [skills/security-audit/validate-findings.cjs:1-50]()

---

### Dual Validator Pipeline Architecture

The validation pipeline coordinates multiple verification passes over serialized JSON artifacts to protect downstream tools from malformed data.

**Diagram: Dual Validator Pipeline Architecture**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Artifacts["AgentRunArtifacts"] -- "Raw JSON text" --> Code_Ingest["FileIngestionAndLimitsCheck"]
    end

    subgraph "CodeEntitySpace"
        Code_Ingest --> Val_Find["validate-findings.cjs"]
        Code_Ingest --> Val_Ledger["validate-coverage-ledger.cjs"]
        Val_Find -- "Validates" --> Schema_Report["report-schema.json"]
        Val_Ledger -- "Enforces" --> Ledger_Limits["LIMITS & Preflight Checks"]
    end
```
**Sources:** [skills/security-audit/validate-findings.cjs:42-49](), [skills/security-audit/validate-coverage-ledger.cjs:1-50]()

---

