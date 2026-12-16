<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 8 Reporting and Findings · fetched 2026-11-13 -->

# Reporting and Findings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/skills/custom/dependency_cve_scanning.md](strix/skills/custom/dependency_cve_scanning.md)
- [strix/tools/finish/tool.py](strix/tools/finish/tool.py)
- [strix/tools/reporting/tool.py](strix/tools/reporting/tool.py)
- [tests/test_reporting_fields.py](tests/test_reporting_fields.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the reporting and findings subsystem within Strix. This subsystem is responsible for capturing, validating, deduplicating, persisting, and exporting security vulnerabilities discovered during autonomous penetration-testing runs. It coordinates agent-filed findings with structured markdown files, CSV indices, SARIF outputs, PDF executive summaries, and token/cost ledgers [strix/tools/reporting/tool.py:1-6](), [strix/report/state.py:195-203](), [strix/report/writer.py:19-24]().

As a parent page, this document outlines the core architecture and connects to detailed child pages. For implementation specifics, see the child pages listed below:
- **Vulnerability Reporting Tools**: See [Vulnerability Reporting Tools](#8.1)
- **Report State and Artifact Writing**: See [Report State and Artifact Writing](#8.2)
- **Finding Deduplication**: See [Finding Deduplication](#8.3)
- **SARIF and PDF Export**: See [SARIF and PDF Export](#8.4)
- **Usage, Cost and Pricing Tracking**: See [Usage, Cost and Pricing Tracking](#8.5)

---

## Reporting Architecture Overview

The reporting pipeline manages the lifecycle of a vulnerability from its initial discovery by an agent tool execution through validation, artifact generation, and final export. The core state is held in memory by `ReportState` [strix/report/state.py:195-203]() and written atomically to disk via utility functions in `strix/report/writer.py` [strix/report/writer.py:19-24]().

**Natural Language to Code Entity Mapping: Reporting & Persistence Pipeline**
```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentReporting["Agent Finding Submission"]
        ValidationGate["Schema & CVSS Validation"]
        Deduplication["Finding Deduplication"]
        ArtifactPersistence["Atomic Artifact Writing"]
        ExportPipeline["SARIF and PDF Export"]
    end

    subgraph "Code Entity Space"
        ToolModule["create_vulnerability_report<br/>strix/tools/reporting/tool.py"]
        ReportStateClass["class ReportState<br/>strix/report/state.py"]
        WriterModule["module writer<br/>strix/report/writer.py"]
        SarifModule["write_sarif<br/>strix/report/sarif.py"]
        PdfModule["report_pdf.py<br/>strix/interface/viewer/report_pdf.py"]
    end

    AgentReporting --> ToolModule
    ValidationGate --> ToolModule
    Deduplication --> ReportStateClass
    ArtifactPersistence --> WriterModule
    ExportPipeline --> SarifModule
    ExportPipeline --> PdfModule

    ToolModule -->|"updates"| ReportStateClass
    ReportStateClass -->|"persists via"| WriterModule
    ReportStateClass -->|"exports via"| SarifModule
```
**Sources:** [strix/tools/reporting/tool.py:1-150](), [strix/report/state.py:195-203](), [strix/report/writer.py:1-25]()

---

## Sub-Topics and Child Pages

### 8.1 Vulnerability Reporting Tools
Agents file findings using tools such as `create_vulnerability_report`, `update_vulnerability_report`, and `create_dependency_report` [strix/tools/reporting/tool.py:1-6](). These tools enforce required text fields (description, impact, remediation steps, evidence, assumptions) [strix/tools/reporting/tool.py:157-168](), validate CVSS 3.1 breakdowns [strix/tools/reporting/tool.py:29-39](), and apply counterevidence and fix-verification gates.

For details, see [Vulnerability Reporting Tools](#8.1).

**Sources:** [strix/tools/reporting/tool.py:1-168]()

### 8.2 Report State and Artifact Writing
The `ReportState` class manages runtime state across a scan session [strix/report/state.py:195-203](). Artifact writers handle atomic writes for `run.json`, individual vulnerability markdown files (`vulnerabilities/*.md`), `vulnerabilities.json`, and the CSV index (`vulnerabilities.csv`) while ensuring CSV formula-injection neutralization and safe fence wrapping [strix/report/writer.py:19-24]().

For details, see [Report State and Artifact Writing](#8.2).

**Sources:** [strix/report/state.py:195-203](), [strix/report/writer.py:19-24]()

### 8.3 Finding Deduplication
To prevent redundant findings, Strix executes duplication checks using `check_duplicate` [tests/test_reporting_fields.py:12-16](), dependency-identity matching, and LLM judge evaluations configured through dedicated deduplication models.

For details, see [Finding Deduplication](#8.3).

**Sources:** [tests/test_reporting_fields.py:12-16]()

### 8.4 SARIF and PDF Export
Scans are exported into standardized formats including `findings.sarif` (complying with SARIF 2.1.0 and STRIDE mappings) as well as encrypted, branded executive PDF reports generated via internal viewer pipeline scripts.

For details, see [SARIF and PDF Export](#8.4).

**Sources:** [strix/tools/reporting/tool.py:1-6]()

### 8.5 Usage, Cost and Pricing Tracking
Token usage is accounted for through SDK-native usage tracking mechanisms and ledger classes, integrated with LiteLLM cost callbacks and pricing tables to calculate per-run expenses, handle model subscription runs, and track costs per agent.

For details, see [Usage, Cost and Pricing Tracking](#8.5).

**Sources:** [strix/tools/reporting/tool.py:1-6]()

---

## Artifact Structure Mapping

**Natural Language to Code Entity Mapping: Artifact Storage Structure**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RunDirectory["Run Directory Output"]
        VulnerabilityFiles["Vulnerability Markdown Files"]
        SpreadsheetIndex["CSV Vulnerability Index"]
        UsageLedgerState["Token and Cost Ledger"]
    end

    subgraph "Code Entity Space"
        RunDirFunc["run_dir_for<br/>strix/core/paths.py"]
        WriteVuln["write_vulnerabilities<br/>strix/report/writer.py"]
        CsvWriter["csv.DictWriter<br/>strix/report/writer.py"]
        UsageLedgerClass["class LLMUsageLedger<br/>strix/report/usage.py"]
    end

    RunDirectory --> RunDirFunc
    VulnerabilityFiles --> WriteVuln
    SpreadsheetIndex --> CsvWriter
    UsageLedgerState --> UsageLedgerClass

    RunDirFunc -->|"creates base path"| WriteVuln
    WriteVuln -->|"writes"| CsvWriter
```
**Sources:** [strix/tools/reporting/tool.py:1-6]()

---

