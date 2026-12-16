<!-- source: DeepWiki mcp.deepwiki.com · repo Jakeschincariol/day-trader-skill · page 1 Overview · fetched 2026-11-12 -->

# 1. Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The `day-trader-skill` plugin is a suite of 11 Claude Code skills designed to form a complete, end-to-end day-trading pipeline [.claude-plugin/plugin.json:1-22, README.md:1-15]. It operates entirely on free, public data sources—such as Yahoo Finance charts, Nasdaq Trader symbol lists, SEC EDGAR filings, and House Clerk disclosures—using pure standard-library Python without requiring external package installations or proprietary API keys [README.md:5-7, 125-126]. 

By coordinating a sequence of specialized tools, the pipeline takes a trader from initial market discovery and news context analysis down to precise entry/exit timing, risk rule enforcement, and human-supervised order execution via the Alpaca Model Context Protocol (MCP) server [README.md:9-17, 60-75].

Sources: [.claude-plugin/plugin.json:1-22](), [README.md:1-126]()

---

## Pipeline & System Architecture

The pipeline follows a sequential, file-backed state architecture. Each skill in the lifecycle reads and writes structured JSON artifacts within a local `trader/` directory, allowing individual components to be run independently or as an integrated workflow [README.md:76-85].

### Diagram: Day-Trading Pipeline Natural Language to Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language & Command Space"
        A["/trader-scanner"] --> B["/trader-news"]
        B --> C["/trader-entry"]
        C --> D["/trader-exit"]
        D --> E["/trader-timemachine"]
        E --> F["/trader-budget"]
        F --> G["/trader-risk"]
        G --> H["/trader-broker"]
    end

    subgraph "Code Entity Space (Python Modules)"
        A --> A1["trader-scanner/scan.py"]
        B --> B1["trader-news/news.py"]
        C --> C1["trader-entry/entry.py"]
        D --> D1["trader-exit/exit.py"]
        E --> E1["trader-timemachine/timemachine.py"]
        F --> F1["trader-budget/size.py"]
        G --> G1["trader-risk/check.py"]
        H --> H1["trader-broker/ticket.py"]
    end
```
*Figure 1: Mapping Claude Code conversational commands to their underlying standalone Python entry points in the codebase.*

Sources: [README.md:60-85]()

---

### Diagram: Artifact State Flow Across Pipeline Stages
```mermaid
graph LR
    U["universe.json"] --> S["trader-scanner/scan.py"]
    S --> N["trader-news/news.py"]
    N --> E["trader-entry/entry.py"]
    E --> X["trader-exit/exit.py"]
    X --> P["trader/plan.json"]
    P --> T["trader-timemachine/timemachine.py"]
    P --> B["trader-budget/size.py"]
    B --> O["trader/orders.json"]
    O --> R["trader-risk/check.py"]
    R --> Broker["Alpaca MCP Server"]
```
*Figure 2: Data flow and intermediate state persistence via local JSON files within the `trader/` workspace.*

Sources: [README.md:76-121]()

---

## Child Pages

For more granular technical details regarding packaging, distribution, and internal skill structures, please refer to the following child pages:

* **[Installation & Plugin Manifests](#1.1)** — Covers plugin packaging and distribution via `.claude-plugin/plugin.json` and marketplace configurations, versioning schemes, and MIT licensing terms [.claude-plugin/plugin.json:1-22, LICENSE:1-22].
* **[Skill Anatomy & Conventions](#1.2)** — Details the uniform directory layout of each `trader-*` component, including `SKILL.md` frontmatter definitions, standalone stdlib Python scripts, and example configuration fixtures [README.md:50-58].

Sources: [.claude-plugin/plugin.json:1-22](), [LICENSE:1-21](), [README.md:50-58]()

---

