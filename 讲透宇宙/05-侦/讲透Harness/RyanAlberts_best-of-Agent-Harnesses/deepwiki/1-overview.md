<!-- source: DeepWiki mcp.deepwiki.com · repo RyanAlberts/best-of-Agent-Harnesses · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/social-preview.svg](assets/social-preview.svg)
- [config/header.md](config/header.md)
- [llms.txt](llms.txt)
- [projects.yaml](projects.yaml)

</details>



`best-of-Agent-Harnesses` is a curated, ranked catalog of 164 AI agent harnesses, orchestration frameworks, and harness techniques designed for reliable agentic systems [README.md:1-12]. Beyond the human-readable markdown lists, the repository houses a deterministic generation pipeline [projects.yaml:1-10], machine-readable data feeds (`harnesses.json`, `llms.txt`) [llms.txt:1-6], a fully searchable static site renderer [README.md:19-20], and a Model Context Protocol (MCP) server that allows coding agents to query the catalog directly [README.md:23-24]. 

The system treats `projects.yaml` as the single source of truth, transforming declarative definitions into richly-annotated markdown tables, vector feeds, visual SVG landscape plots, and API responses.

### System Architecture and Code Entities

The diagram below maps the high-level natural language concepts of the project to their concrete code entities within the repository topology.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        Config["Single Source of Truth Catalog"]
        Pipeline["Deterministic Generation Pipeline"]
        DataFeeds["Machine-Readable Data Feeds"]
        MCPServer["Agent Query Server"]
        Visuals["Landscape & Axes Visualizations"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ProjectsYAML["projects.yaml"]
        GeneratePy["scripts/generate.py"]
        AttributesDir["attributes/ (88 deep-dive files)"]
        HarnessesJson["harnesses.json"]
        LlmsTxt["llms.txt"]
        MCPServerPy["mcp/server.py"]
        LandscapeSvg["assets/landscape.svg"]
        AxesGridSvg["assets/axes-grid.svg"]
    end

    Config --> ProjectsYAML
    Config --> AttributesDir
    Pipeline --> GeneratePy
    Visuals --> LandscapeSvg
    Visuals --> AxesGridSvg
    DataFeeds --> HarnessesJson
    DataFeeds --> LlmsTxt
    MCPServer --> MCPServerPy

    ProjectsYAML -.->|consumed by| GeneratePy
    AttributesDir -.->|consumed by| GeneratePy
    GeneratePy -.->|emits| HarnessesJson
    GeneratePy -.->|emits| LandscapeSvg
```
*Sources: [README.md:1-71](), [projects.yaml:1-57](), [llms.txt:1-10]*

---

## 1.1 Repository Layout and Getting Started

The repository is structured into distinct functional domains, isolating raw data definitions, generation scripts, test suites, and client interfaces into dedicated directories. The core components include `scripts/` for pipeline execution, `attributes/` for qualitative project deep dives, `comparisons/` for head-to-head decision guides, and `mcp/` for the Model Context Protocol server.

For details on directory-by-directory tours and local development instructions, see [Repository Layout and Getting Started](#1.1).

*Sources: [README.md:1-71](), [projects.yaml:1-50]*

---

## 1.2 Core Concepts: Harnesses, Autonomy, Recovery, Adoption Surface

Understanding the catalog requires familiarity with its core domain taxonomy. An agent harness is defined as the runtime surrounding an LLM loop—managing tool authorization, context windows, state recovery, and safety guardrails [README.md:26-31]. Projects are systematically classified across multiple axes: progressive disclosure patterns, adoption-surface tiers (simplicity versus capability), designed autonomy regimes, failure-recovery capabilities, and headless/durable runtime markers (★ and ✱) [README.md:40-49].

For details on the domain taxonomy and rating criteria, see [Core Concepts: Harnesses, Autonomy, Recovery, Adoption Surface](#1.2).

*Sources: [README.md:26-49](), [projects.yaml:11-48]*

---

