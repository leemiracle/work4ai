<!-- source: DeepWiki mcp.deepwiki.com · repo sjkim1127/Reversecore_MCP · page 5 Reporting and Session Management · fetched 2026-11-16 -->

# Reporting and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/tools/report/__init__.py](reversecore_mcp/tools/report/__init__.py)
- [reversecore_mcp/tools/report/report_mcp_tools.py](reversecore_mcp/tools/report/report_mcp_tools.py)
- [reversecore_mcp/tools/report/report_tools.py](reversecore_mcp/tools/report/report_tools.py)
- [reversecore_mcp/tools/report/session.py](reversecore_mcp/tools/report/session.py)
- [reversecore_mcp/tools/report/vex_generator.py](reversecore_mcp/tools/report/vex_generator.py)
- [tests/unit/tools/report/test_report_mcp_tools.py](tests/unit/tools/report/test_report_mcp_tools.py)
- [tests/unit/tools/report/test_report_tools.py](tests/unit/tools/report/test_report_tools.py)
- [tests/unit/tools/report/test_session.py](tests/unit/tools/report/test_session.py)
- [tests/unit/tools/report/test_vex_generator.py](tests/unit/tools/report/test_vex_generator.py)

</details>



## Purpose and Scope

The reporting and session management subsystem in Reversecore MCP provides structured tracking for malware analysis and vulnerability research engagements. It handles OS-level timestamp generation to prevent AI hallucinations [reversecore_mcp/tools/report/report_tools.py:1-11](), manages the lifecycle of analysis sessions (`AnalysisSession`) [reversecore_mcp/tools/report/session.py:83-121](), collects Indicators of Compromise (IOCs) and MITRE ATT&CK mappings, compiles template-based markdown reports, and exports standardized security artifacts such as CSAF 2.0 VEX documents [reversecore_mcp/tools/report/vex_generator.py:76-81]() and Sigma detection rules.

This is a parent page providing a high-level overview. For deep technical details, implementation specifics, and template definitions, consult the child pages:
- [Report Generation — Sessions, Templates, IOCs, and Delivery](#5.1)
- [VEX/CSAF Generation, Sigma Rules, and Dashboard](#5.2)

---

## 5.1 Report Generation — Sessions, Templates, IOCs, and Delivery

The core reporting engine is implemented via `ReportTools` [reversecore_mcp/tools/report/report_tools.py:94-113]() and exposed through FastMCP tool wrappers in `ReportToolsPlugin` [reversecore_mcp/tools/report/__init__.py:1-5](). Analysis sessions are tracked through the `AnalysisSession` dataclass [reversecore_mcp/tools/report/session.py:83-121](), capturing timestamps, analyst metadata, severity classifications, and structured IOC lists (hashes, IPs, domains, mutexes, crypto wallets).

```mermaid
graph TD
    User["Client/Analyst"] -->|Calls| MCP["report_mcp_tools.py"]
    MCP -->|Delegates to| RT["ReportTools (report_tools.py)"]
    RT -->|Manages| AS["AnalysisSession (session.py)"]
    AS -->|Tracks| IOCs["IOCs, Mitre, Notes"]
    RT -->|Renders| TPL["Markdown Templates"]
    RT -->|Sends via| SMTP["aiosmtplib (email.py)"]

    subgraph "Code Entity Space"
        RT
        AS
        MCP
    end

    Sources: reversecore_mcp/tools/report/report_tools.py:94-113, reversecore_mcp/tools/report/session.py:83-121, reversecore_mcp/tools/report/report_mcp_tools.py:31-67
```

For comprehensive documentation on session isolation (`owner_id`), timezone management across global zones, severity levels, TLP classifications, template substitution pipelines, and asynchronous email delivery via `aiosmtplib`, see [Report Generation — Sessions, Templates, IOCs, and Delivery](#5.1).

Sources: reversecore_mcp/tools/report/report_tools.py:94-113, reversecore_mcp/tools/report/session.py:83-121, reversecore_mcp/tools/report/report_mcp_tools.py:31-67

---

## 5.2 VEX/CSAF Generation, Sigma Rules, and Dashboard

To support enterprise vulnerability management and threat intelligence workflows, the reporting subsystem converts analysis findings into industry-standard formats:

- **CSAF 2.0 VEX Generation**: Translates internal confidence metrics and static/dynamic evidence levels into Common Security Advisory Framework (CSAF) Version 2.0 VEX documents (`generate_csaf_vex`) [reversecore_mcp/tools/report/vex_generator.py:76-81](), mapping confidence ratings to product statuses (`known_affected`, `known_not_affected`, `under_investigation`).
- **Sigma Detection Rule Generation**: Automatically synthesizes behavioral detection rules (`generate_sigma_rule`) from triage patterns and IOC extractions [reversecore_mcp/tools/report/report_mcp_tools.py:16]().
- **Web Dashboard**: Provides a FastAPI, Jinja2, and HTMX-powered web interface with CSRF protection for visualizing session metrics, artifacts, and generated reports.

```mermaid
graph TD
    Findings["Vulnerability Findings"] -->|Input to| VEX["generate_csaf_vex (vex_generator.py)"]
    TriageData["Behavioral Patterns"] -->|Input to| Sigma["generate_sigma_rule (sigma_generator.py)"]
    VEX -->|Outputs| CSAFDoc["CSAF 2.0 VEX JSON"]
    Sigma -->|Outputs| SigmaRule["Sigma YAML Rule"]
    CSAFDoc -->|Displayed in| Dash["Web Dashboard (FastAPI/HTMX)"]
    SigmaRule -->|Displayed in| Dash

    subgraph "Code Entity Space"
        VEX
        Sigma
        Dash
    end

    Sources: reversecore_mcp/tools/report/vex_generator.py:76-81, reversecore_mcp/tools/report/report_mcp_tools.py:16-18
```

For complete implementation details on CSAF product trees, justification mappings, Sigma syntax generation, and the FastAPI dashboard routes, see [VEX/CSAF Generation, Sigma Rules, and Dashboard](#5.2).

Sources: reversecore_mcp/tools/report/vex_generator.py:76-81, reversecore_mcp/tools/report/report_mcp_tools.py:16-18

---

