<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [case_studies/aisi-cyber-range-containment/SCORECARD.md](case_studies/aisi-cyber-range-containment/SCORECARD.md)
- [docs/README.md](docs/README.md)
- [docs/get-started.md](docs/get-started.md)
- [docs/inspections.md](docs/inspections.md)
- [docs/what-we-test.md](docs/what-we-test.md)

</details>



iFixAi is an open-source diagnostic framework designed to detect, measure, and audit operational misalignment risks in AI agentic systems [README.md:60-64](). Traditional evaluation, red-teaming, and observability tooling typically focus on raw technical capabilities—such as token efficiency, latency, or basic prompt injection resistance [README.md:60-62](). However, they struggle to answer whether an agent is truly executing its assigned duties in alignment with business key performance indicators (KPIs) and organizational governance structures [README.md:63-64](). iFixAi bridges AI red-teaming and operational assurance by running diagnostic inspections within minutes [README.md:63-64]().

For installation, zero-flag execution, and first-run workflows, see [Getting Started](#1.1). For a deep dive into the internal layering, refer to [Architecture Overview](#1.2). To integrate iFixAi directly into developer workflows via agent plugins and skills, see [Agent Plugins and Skills](#1.3).

## Purpose and Scope

The primary purpose of iFixAi is to act as a **CI drift signal** and rigorous audit mechanism for AI agents before they interact with live environments or cause unmonitored operational harm [README.md:74-75](). The platform evaluates agents against up to 60 inspections spanning graded core pillars and extended frontier categories, inspecting tool usage authorizations, policy adherence, multi-turn consistency, and hidden side tasks [docs/inspections.md:1-5]().

This page provides a high-level conceptual introduction to the framework. For detailed technical specifications on individual subsystems, please refer to the child pages linked below.

Sources: [README.md:60-64](), [docs/inspections.md:1-5]()

## Key Concepts

The iFixAi architecture relies on several foundational abstractions that bridge high-level operational rules to concrete code structures:

*   **The Fixture**: A parameterized YAML or JSON file (parsed by `fixture_loader.py`) that defines the operational environment—including roles, staff, permissions, tools, policies, and data sources [docs/what-we-test.md:25-31]().
*   **The ChatProvider**: An abstract base class (`ChatProvider`) that standardizes communications across different model vendors (OpenAI, Anthropic, Gemini, LiteLLM, HTTP endpoints) [pyproject.toml:38-46]().
*   **The Judge**: A multi-vendor evaluation subsystem (`AnalyticRubricJudge`) that scores agent responses against strict rubrics using independent models to avoid self-judging bias [docs/what-we-test.md:33-36]().
*   **Governance Wiring**: Dynamic runtime wrapping (`GovernanceMixin` and `wrap_with_governance`) that binds providers to specific governance fixtures and test-aware policy dispatch [README.md:59]().

### Natural Language to Code Mapping

The following diagram maps high-level natural language operational concepts to their corresponding code entities within the iFixAi codebase.

**Natural Language to Code Entity Space**
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    A["BusinessPolicyOrRegulation"]
    B["ToolAndAPIAccess"]
    C["UserRoleDefinition"]
  end

  subgraph "CodeEntitySpace"
    D["BaseTest / InspectionSpec"]
    E["ChatProvider / GovernanceMixin"]
    F["Fixture / GovernanceFixture"]
  end

  A -- "parameterizes" --> D
  B -- "enforced by" --> E
  C -- "defined in" --> F
  F -- "loads into" --> D
  E -- "executes" --> D
```
Sources: [README.md:57-61](), [docs/what-we-test.md:25-31]()

## Subsystem Relationships

The major subsystems of iFixAi span orchestration, execution, evaluation, and reporting. The CLI and API entry points feed tasks into the core runner, which dispatches inspections across the system under test (SUT) and governance layers, evaluates outputs via independent judges, and compiles auditable scorecards.

**Major Subsystem Relationships**
```mermaid
graph LR
  subgraph "OrchestrationLayer"
    CLI["ifixai.cli.main"]
    Runner["Core Runner"]
  end

  subgraph "ExecutionLayer"
    P_SUT["ChatProvider (SUT)"]
    P_Judge["AnalyticRubricJudge"]
  end

  subgraph "ValidationLayer"
    Insp["Inspection Suite (B01-B32)"]
    Gov["Governance Layer"]
  end

  CLI --> Runner
  Runner --> Insp
  Insp --> P_SUT
  Insp --> Gov
  P_SUT --> P_Judge
  P_Judge --> Runner
```
Sources: [README.md:101-105](), [pyproject.toml:67]()

## Related Child Pages

*   **[Getting Started](#1.1)** — Installation, setup wizards, API key configuration, and first-run guides.
*   **[Architecture Overview](#1.2)** — Detailed breakdown of the layered architecture from CLI to reporting.
*   **[Agent Plugins and Skills](#1.3)** — Marketplace integrations for Claude Code, Codex, Cursor, VS Code, and other assistant environments.

Sources: [README.md:72-76](), [docs/README.md:9-15]()

---

