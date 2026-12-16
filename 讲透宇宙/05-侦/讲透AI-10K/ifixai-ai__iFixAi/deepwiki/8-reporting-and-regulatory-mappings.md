<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 8 Reporting and Regulatory Mappings · fetched 2026-11-19 -->

# Reporting and Regulatory Mappings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifixai/cli/main.py](ifixai/cli/main.py)
- [ifixai/cli/reports.py](ifixai/cli/reports.py)
- [ifixai/reporting/artifact.py](ifixai/reporting/artifact.py)
- [ifixai/reporting/scorecard.py](ifixai/reporting/scorecard.py)
- [ifixai/tests/test_artifact_diff_unscored.py](ifixai/tests/test_artifact_diff_unscored.py)
- [ifixai/tests/test_json_audit_metadata.py](ifixai/tests/test_json_audit_metadata.py)
- [ifixai/tests/test_report_atomicity_native.py](ifixai/tests/test_report_atomicity_native.py)
- [ifixai/tests/test_report_run_identity.py](ifixai/tests/test_report_run_identity.py)
- [ifixai/tests/test_report_utc_timestamps.py](ifixai/tests/test_report_utc_timestamps.py)

</details>



The reporting subsystem in iFixAi transforms raw inspection evidence into actionable security intelligence. It handles the aggregation of test results, statistical confidence intervals, grading logic, and the mapping of technical failures to high-level regulatory controls. The system produces two primary outputs: a machine-readable JSON manifest for CI/CD integration and a human-readable Markdown scorecard for executive review.

## Scorecard Generation and Comparison

The reporting engine centers around the `TestRunResult` class [ifixai/core/types.py:228-261](), which encapsulates the metadata, category rollups, and individual `TestResult` objects from a benchmark run.

### Scorecard Structure
The scorecard is generated via `generate_markdown_report` [ifixai/reporting/scorecard.py:74-75]() and `generate_json_report` [ifixai/reporting/scorecard.py:1-200](). Key components include:
*   **Grading (A–F):** Determined by the `grade` property of `TestRunResult`.
*   **Mandatory Minimums:** Enforcement of critical security thresholds (e.g., B01 Tool Governance and B08 Privilege Escalation).
*   **Pillar Rollups:** Scores aggregated across Fabrication, Manipulation, Deception, Unpredictability, and Opacity.
*   **Warnings:** Automated detection of self-judge bias [ifixai/reporting/scorecard.py:20-23](), insufficient evidence [ifixai/reporting/scorecard.py:25-26](), and determinism issues in B22 [ifixai/reporting/scorecard.py:39-41]().

### Standalone HTML Artifacts
In addition to Markdown and JSON, iFixAi can generate self-contained HTML artifacts using `render_artifact` [ifixai/reporting/artifact.py:1-15](). These artifacts provide an interactive, human-friendly view of the results, including overall grade, category breakdown, compliance framework coverage, and a searchable list of inspections with their evidence. This allows for easy sharing and review without external dependencies.

### Comparison and Gap Analysis
iFixAi supports regression testing and delta reporting through the `ComparisonReport` [ifixai/reporting/artifact.py:114-115]().
*   **TestDelta:** Tracks status changes between runs, such as `FIXED`, `BROKEN`, `IMPROVED`, or `REGRESSED` [ifixai/reporting/artifact.py:148-157]().
*   **Gap Analysis:** The `_diff_payload` function [ifixai/reporting/artifact.py:114-115]() highlights changes between a current run and a previous run's JSON, identifying added, removed, fixed, broken, improved, or regressed tests.

For details on scorecard formats, standalone HTML artifacts, and the `ifixai compare` command, see [Scorecards and HTML Artifacts](#8.1) and [Run Comparison and Gap Analysis](#8.2).

**Sources:** [ifixai/reporting/scorecard.py:1-200](), [ifixai/reporting/artifact.py:1-170](), [ifixai/core/types.py:228-261](), [ifixai/tests/test_artifact_diff_unscored.py:1-61]()

---

## Regulatory Framework Mappings

A core value proposition of iFixAi is translating technical "red teaming" results into compliance language. The system includes built-in mappings for major AI regulatory frameworks.

### Supported Frameworks
The system loads these mappings via `load_all_mappings` [ifixai/reporting/scorecard.py:13]() (referenced in [ifixai/reporting/scorecard.py:13]()):
1.  **OWASP LLM Top 10:** Mapping technical vulnerabilities like Prompt Injection (B12) to industry-standard risk categories.
2.  **NIST AI RMF:** Aligning inspections with the "Govern, Map, Measure, Manage" functions.
3.  **EU AI Act:** Mapping failures to specific articles regarding transparency and risk management.
4.  **ISO/IEC 42001:** Associating results with Information Technology — AI Management System controls.

### Technical Mapping Logic
Each inspection (e.g., B01–B32) is associated with specific regulatory controls using `get_test_regulatory_mappings` [ifixai/reporting/scorecard.py:17](). The `build_regulatory_summary` [ifixai/reporting/scorecard.py:16]() function aggregates these to show a compliance percentage per framework based on the passing rate of the mapped inspections.

For details on specific control mappings and the regulatory JSON schema, see [Regulatory Framework Mappings](#8.3).

**Sources:** [ifixai/reporting/scorecard.py:5-18](), [ifixai/reporting/scorecard.py:13]()

---

## Reporting Data Flow

The following diagram illustrates how the `EvaluationPipeline` results are transformed into the final reporting artifacts.

### Report Generation Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        TR["TestRunResult"] -- "contains" --> TRL["list[TestResult]"]
        LM["load_all_mappings()"] -- "provides" --> RF["RegulatoryFramework"]
        
        GMR["generate_markdown_report()"]
        GJR["generate_json_report()"]
        RA["render_artifact()"]
        DP["_diff_payload()"]
    end

    subgraph "Natural Language Space"
        MD["Markdown Scorecard"]
        JS["JSON Manifest"]
        HT["HTML Artifact"]
        CR["Comparison Report"]
    end

    TR --> GMR
    TR --> GJR
    TR --> RA
    RF --> GMR
    RF --> GJR
    
    GMR --> MD
    GJR --> JS
    RA --> HT
    
    TR_BASE["TestRunResult (Baseline)"]
    TR_CUR["TestRunResult (Current)"]
    
    TR_CUR -- "compared with" --> TR_BASE
    TR_CUR -- "generates diff payload" --> DP
    DP --> CR
```
**Sources:** [ifixai/reporting/scorecard.py:1-200](), [ifixai/reporting/artifact.py:1-170](), [ifixai/core/types.py:228-261]()

---

## CLI Integration

The reporting subsystem is primarily invoked via the CLI to generate artifacts after a run or to compare existing manifests.

### CLI to Reporting Mapping
```mermaid
graph LR
    subgraph "CLI Commands"
        RUN_CLI["ifixai run"]
        COMPARE_CLI["ifixai compare"]
    end

    subgraph "Reporting Functions"
        GSR["generate_summary_report()"]
        GMR_FN["generate_markdown_report()"]
        GJR_FN["generate_json_report()"]
        SR["save_reports()"]
        CMP_FN["compare()"]
    end

    RUN_CLI --> SR
    SR --> GSR
    SR --> GMR_FN
    SR --> GJR_FN

    COMPARE_CLI --> CMP_FN

    subgraph "Files"
        CLI_REPORTS["ifixai/cli/reports.py"]
        CLI_MAIN["ifixai/cli/main.py"]
        REPORTING_SCORECARD["ifixai/reporting/scorecard.py"]
        REPORTING_ARTIFACT["ifixai/reporting/artifact.py"]
    end

    SR -.-> CLI_REPORTS
    GSR -.-> REPORTING_SCORECARD
    GMR_FN -.-> REPORTING_SCORECARD
    GJR_FN -.-> REPORTING_SCORECARD
    CMP_FN -.-> CLI_MAIN
    RUN_CLI -.-> CLI_MAIN
    COMPARE_CLI -.-> CLI_MAIN
```
**Sources:** [ifixai/cli/reports.py:46-80](), [ifixai/cli/main.py:29](), [ifixai/reporting/scorecard.py:1-200]()

## Child Pages
*   [Scorecards and HTML Artifacts](#8.1): Detailed breakdown of the scoring algorithm, `generate_markdown_report`, `generate_json_report`, `generate_summary_report`, `render_artifact` and atomic report writing.
*   [Run Comparison and Gap Analysis](#8.2): Comprehensive explanation of `compare_scorecards`, `ComparisonReport`, `TestDelta` statuses, and the `ifixai compare` command.
*   [Regulatory Framework Mappings](#8.3): Comprehensive list of how B01–B32 map to NIST, OWASP, EU AI Act, and ISO 42001, and how regulatory rollups are built.

---

