<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 13 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLA.md](CLA.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)

</details>



This page serves as the high-level overview and entry point for contributors looking to extend, test, maintain, or contribute to the **TradingAgents-CN** multi-agent LLM financial analysis platform. The codebase combines a Vue 3 frontend (`frontend/`), a FastAPI backend (`app/`), a modular agent and workflow platform (`core/`), and a quantitative engine (`tradingagents/`). 

For deep technical details, implementation specifics, and step-by-step instructions, please navigate to the child pages linked below.

Sources: [README.md:1-174](), [CONTRIBUTING.md:1-117]()

---

## 13.1 Project Structure

The repository is organized into distinct top-level directories separating the application layer, core intelligence engine, legacy adapters, user interfaces, documentation, and test suites. 

For a complete breakdown of directory layouts including `app/`, `core/`, `tradingagents/`, `frontend/`, `cli/`, `skills/`, `migrations/`, `docs/`, `e2e/`, `tests/`, `utils/`, `assets/`, `prompts/`, and `reports/`, see the child page:
- **[Project Structure](#13.1)** (Child Page)

```mermaid
graph TD
    Root["TradingAgents-CN Root"] --> App["app/ (FastAPI Backend & Routers)"]
    Root --> Core["core/ (Workflow Engine, Tools, Memory, LLM)"]
    Root --> TradingAgents["tradingagents/ (Legacy Engine & Adapters)"]
    Root --> Frontend["frontend/ (Vue 3 UI & Pinia Stores)"]
    Root --> CLI["cli/ (Command Line Interface & Init)"]
    Root --> Tests["tests/ & e2e/ (Pytest & Playwright Suites)"]
    Root --> Migrations["migrations/ (DB Runners & Version Scripts)"]

    subgraph "Core Subsystems"
        Core --> Workflow["core/workflow/"]
        Core --> Tools["core/tools/"]
        Core --> SkillRuntime["core/skill_runtime/"]
        Core --> LLM["core/llm/"]
    end

    subgraph "Application Subsystems"
        App --> Routers["app/routers/"]
        App --> Services["app/services/"]
        App --> Worker["app/worker/"]
    end
```

Sources: [README.md:160-168](), [CONTRIBUTING.md:85-90]()

---

## 13.2 Adding New Agents

Adding specialized financial analyst or trading agents to the platform involves creating v2 agent adapters, registering metadata, and wiring them into workflow templates and prompt files. 

For detailed implementation patterns, class definitions, and prompt integration workflows, see the child page:
- **[Adding New Agents](#13.2)** (Child Page)

```mermaid
graph LR
    Define["Define v2 Agent Adapter"] --> Register["Register AgentMetadata"]
    Register --> WireWorkflow["Wire into Workflow Templates"]
    WireWorkflow --> WirePrompts["Bind Prompts in prompts/"]
    WirePrompts --> TestAgent["Validate via Test Suite"]
```

Sources: [README.md:25-33](), [CONTRIBUTORS.md:22-29]()

---

## 13.3 Adding New Data Sources

To support new financial data providers or custom data backends, developers implement standardized adapter interfaces, follow patterns like `example_sdk_sync_service`, and register the provider within `DataSourceManager` alongside priority configuration settings.

For step-by-step guides on integrating new data providers, see the child page:
- **[Adding New Data Sources](#13.3)** (Child Page)

```mermaid
graph LR
    Adapter["Implement Adapter Interface"] --> SyncService["Create Sync Service (e.g. example_sdk_sync_service)"]
    SyncService --> Manager["Register in DataSourceManager"]
    Manager --> Priority["Configure Priority & Fallbacks"]
```

Sources: [CONTRIBUTORS.md:63-70](), [README.md:125-128]()

---

## 13.4 Testing

The validation framework relies on a comprehensive `pytest` layout covering unit, integration, acceptance, services, qmt, and script validation, alongside a Playwright `e2e` test suite and database consistency scripts.

For details on running test suites, writing unit tests, and executing end-to-end browser validation, see the child page:
- **[Testing](#13.4)** (Child Page)

```mermaid
graph TD
    TestRoot["Test Suites"] --> Unit["tests/unit/"]
    TestRoot --> Integration["tests/integration/"]
    TestRoot --> Acceptance["tests/acceptance/"]
    TestRoot --> Services["tests/services/"]
    TestRoot --> QMT["tests/qmt/"]
    TestRoot --> Scripts["tests/scripts/"]
    TestRoot --> E2E["e2e/ (Playwright Suite)"]
```

Sources: [CONTRIBUTING.md:85-97]()

---

## 13.5 Version Management and Contribution

Versioning, changelogs, and contribution policies govern how code transitions from local development to the main repository. This includes managing `VERSION` and `BUILD_INFO` files, configuring `cliff.toml`, adhering to `CONTRIBUTING.md`, signing the Contributor License Agreement (`CLA.md`), and ensuring automated version consistency checks.

For contribution prerequisites, licensing rules, CLA procedures, and release guidelines, see the child page:
- **[Version Management and Contribution](#13.5)** (Child Page)

```mermaid
graph TD
    Commit["Conventional Commits"] --> PR["Pull Request Review"]
    PR --> CLA["Contributor License Agreement (CLA.md)"]
    CLA --> VersionCheck["Version Consistency & BUILD_INFO Check"]
    VersionCheck --> Release["Changelog Generation (cliff.toml)"]
```

Sources: [CONTRIBUTORS.md:1-153](), [CONTRIBUTING.md:1-117](), [CLA.md:1-43]()

---

