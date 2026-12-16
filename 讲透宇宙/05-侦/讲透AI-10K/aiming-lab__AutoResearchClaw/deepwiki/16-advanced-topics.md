<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 16 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/config.py](researchclaw/config.py)
- [researchclaw/pipeline/runner.py](researchclaw/pipeline/runner.py)
- [researchclaw/web/__init__.py](researchclaw/web/__init__.py)
- [researchclaw/web/_ssrf.py](researchclaw/web/_ssrf.py)
- [researchclaw/web/pdf_extractor.py](researchclaw/web/pdf_extractor.py)
- [researchclaw/web/scholar.py](researchclaw/web/scholar.py)
- [tests/test_decision_agent.py](tests/test_decision_agent.py)
- [tests/test_rc_runner.py](tests/test_rc_runner.py)
- [tests/test_web_crawler.py](tests/test_web_crawler.py)

</details>



This section covers advanced usage patterns, internal mechanisms, and customization options for power users and contributors. These topics go beyond basic pipeline execution and explain how AutoResearchClaw maintains quality, handles failures, and provides extensibility through external integrations.

For basic pipeline execution and configuration, see [Getting Started](#2). For deep dives into specific subsystems, see the dedicated child pages:

*   **[Resuming Interrupted Runs](#16.1)** — Documentation of the checkpoint system and `--resume` flag for recovering from interruptions. [researchclaw/pipeline/runner.py:126-152]()
*   **[Network Policies and Isolation](#16.2)** — Deep dive into Docker network policies (`none`, `setup_only`, `pip_only`, `full`) and security implications. [researchclaw/config.py:29-45]()
*   **[Data Integrity and Anti-Hallucination](#16.3)** — Explanation of mechanisms that prevent fabricated results: compute budgets, harness injection, NaN filtering, and citation verification. [researchclaw/config.py:47-62]()
*   **[Customizing Prompts](#16.4)** — Guide to using custom prompt files and understanding the prompt management system. [researchclaw/config.py:194-205]()
*   **[Overleaf Sync and Conference Calendar](#16.5)** — Documentation of the bidirectional Overleaf Git sync system and the submission planner.
*   **[Research Trends and Assessor](#16.6)** — Documentation of the `TrendAnalyzer` for identifying rising keywords, the `PaperScorer` multi-dimensional quality rubric, and the `VenueRecommender`.
*   **[MCP Server Integration](#16.7)** — Documentation of the Model Context Protocol (MCP) server that exposes ResearchClaw capabilities as tools for external MCP clients.
*   **[Knowledge Graph and Collaboration](#16.8)** — Documentation of the research knowledge graph system and cross-instance collaboration layer for sharing artifacts. [researchclaw/pipeline/runner.py:17-17]()

---

## System Internals and Entity Mapping

The following diagrams bridge the gap between high-level system concepts and the specific code entities that implement them.

### Code Execution and Validation Flow
This diagram maps the "Experiment Execution" concept to the specific functions and classes in the `CodeEntity` space, including web-based data acquisition.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Gen["Generate Code"]
        Val["Validate Syntax"]
        Fetch["Fetch Literature"]
        Run["Execute Experiment"]
    end

    subgraph "Code Entity Space"
        Gen --> Stage10["_execute_code_generation()<br/>researchclaw/pipeline/stage_impls/_code_generation.py"]
        Val --> VFunc["validate_code()<br/>researchclaw/experiment/validator.py"]
        Fetch --> WAgent["WebSearchAgent<br/>researchclaw/web/agent.py"]
        Run --> Stage12["_execute_experiment_run()<br/>researchclaw/pipeline/stage_impls/_execution.py"]
    end

    Stage10 --> VFunc
    WAgent --> PDF["PDFExtractor<br/>researchclaw/web/pdf_extractor.py"]
    VFunc --> Stage12
```
**Sources:** [researchclaw/pipeline/executor.py:125-138](), [researchclaw/web/agent.py:24-24](), [researchclaw/web/pdf_extractor.py:56-80](), [researchclaw/experiment/validator.py:31-35]()

### Pipeline Control and State Management
This diagram illustrates how the system manages run persistence and transitions between stages.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Checkpoint["Save Progress"]
        Resume["Resume Run"]
        Decide["Make Decision"]
    end

    subgraph "Code Entity Space"
        Checkpoint --> WCP["_write_checkpoint()<br/>researchclaw/pipeline/runner.py"]
        Resume --> RCP["read_checkpoint()<br/>researchclaw/pipeline/runner.py"]
        Decide --> RD["_execute_research_decision()<br/>researchclaw/pipeline/stage_impls/_analysis.py"]
    end

    WCP -.-> File["checkpoint.json"]
    File -.-> RCP
    RD --> Trans["TransitionOutcome<br/>researchclaw/pipeline/stages.py"]
```
**Sources:** [researchclaw/pipeline/runner.py:78-108](), [researchclaw/pipeline/runner.py:126-144](), [researchclaw/pipeline/stage_impls/_analysis.py:146-147]()

---

## Advanced Systems Overview

AutoResearchClaw implements several sophisticated mechanisms to ensure research quality and robustness:

| System | Purpose | Key Components |
| :--- | :--- | :--- |
| **Domain Adaptation** | Field-specific prompt/logic adaptation | `ResearchConfig.profile`, `_detect_domain` |
| **Figure Generation** | Automated plotting and diagrams | `FigureDecisionAgent`, `FigureAgent` |
| **Web Search & PDF** | Automated literature/data gathering | `WebSearchAgent`, `PDFExtractor`, `GoogleScholarClient` |
| **Security Sandbox** | Safe execution of LLM-generated code | `SandboxConfig`, `check_url_ssrf`, `DockerSandboxConfig` |
| **Citation Integrity** | Prevent hallucinated references | `_execute_citation_verify`, `_collect_content_metrics` |
| **Checkpoint & Resume** | Recover from interruptions | `_write_checkpoint`, `resume_from_checkpoint` |

**Sources:** [researchclaw/config.py:133-146](), [researchclaw/pipeline/runner.py:78-152](), [researchclaw/web/pdf_extractor.py:133-160](), [researchclaw/web/_ssrf.py:21-64]()

---

## Automated Figure Generation and Visualization

The `FigureAgent` subsystem manages the creation of scientific visualizations.

*   **Decision Logic:** The `FigureDecisionAgent` analyzes the paper draft to decide which sections need figures (e.g., architecture diagrams for Methods, bar charts for Results). [tests/test_decision_agent.py:77-98]()
*   **Heuristic Fallback:** If LLM-based decision fails, `_heuristic_decide` uses rule-based logic (e.g., adding ablation plots if conditions > 4). [tests/test_decision_agent.py:191-193]()
*   **Extraction:** Supports extracting sections and abstracts from PDFs to inform figure content. [researchclaw/web/pdf_extractor.py:166-194]()

**Sources:** [tests/test_decision_agent.py:1-150](), [researchclaw/web/pdf_extractor.py:166-194]()

---

## Web Acquisition and SSRF Protection

To gather real-world data and literature, the system employs a multi-layered web acquisition stack with strict security boundaries.

*   **Unified Access:** `WebSearchAgent` orchestrates `Tavily`, `GoogleScholarClient`, and `WebCrawler`. [researchclaw/web/__init__.py:1-24]()
*   **PDF Intelligence:** `PDFExtractor` uses `PyMuPDF` (fitz) for high-quality text extraction and section detection. [researchclaw/web/pdf_extractor.py:1-11]()
*   **SSRF Validation:** All URLs fetched by the web layer are validated by `check_url_ssrf` to block internal/private IP ranges (RFC 1918) and potential bypasses. [researchclaw/web/_ssrf.py:21-64]()

**Sources:** [researchclaw/web/__init__.py:1-34](), [researchclaw/web/_ssrf.py:1-65](), [researchclaw/web/pdf_extractor.py:133-160]()

---

## Checkpoint and Resume System

The `runner.py` provides robust mechanisms for recovering from interruptions, essential for long-running research pipelines.

*   **Atomic Checkpoints:** `_write_checkpoint` uses temporary files and atomic renames to prevent corruption. It embeds HITL (Human-in-the-Loop) session data if available. [researchclaw/pipeline/runner.py:78-108]()
*   **Sentinel Heartbeat:** `_write_heartbeat` provides a PID and timestamp for external watchdog monitoring. [researchclaw/pipeline/runner.py:110-123]()
*   **Resume Logic:** `resume_from_checkpoint` resolves the next stage to execute based on `checkpoint.json`. [researchclaw/pipeline/runner.py:146-152]()

**Sources:** [researchclaw/pipeline/runner.py:78-152](), [tests/test_rc_runner.py:126-155]()

---

