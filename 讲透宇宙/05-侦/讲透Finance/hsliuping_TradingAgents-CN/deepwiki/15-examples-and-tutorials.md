<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 15 Examples and Tutorials · fetched 2026-11-12 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/agents/adapters/__init__.py](core/agents/adapters/__init__.py)
- [core/agents/adapters/position/__init__.py](core/agents/adapters/position/__init__.py)
- [core/agents/adapters/review/__init__.py](core/agents/adapters/review/__init__.py)
- [core/agents/analyst_registry.py](core/agents/analyst_registry.py)
- [docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md](docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md)
- [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md](docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md)
- [docs/07-courses/v3.0/real-frontend-display-names.md](docs/07-courses/v3.0/real-frontend-display-names.md)
- [frontend/src/constants/agentLabels.ts](frontend/src/constants/agentLabels.ts)

</details>



This page provides an overview of worked examples, practical tutorials, and the structured learning materials located under `docs/07-courses/` [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md:1-3]() for the TradingAgents-CN platform. These resources bridge user-facing analysis workflows with underlying codebase implementations, supporting both basic exploration and advanced multi-agent orchestration.

For installation details, see [Getting Started](#2). For complete API routing specifications, see [API Reference](#14).

## 15.1 Basic Analysis Examples

Basic analysis examples cover single-stock walkthroughs via the command-line interface, the Vue 3 web frontend, and REST API endpoints. Learning materials such as `lesson-03-single-analysis-basic.md` provide step-by-step guidance on entering stock symbols (e.g., `600519` for Kweichow Moutai), executing data validation checks, selecting analysis depths, and interpreting structured outputs [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md:27-49]().

For detailed CLI command references, web UI navigation flows, and API payload examples, see [Basic Analysis Examples](#15.1).

```mermaid
graph TD
    UserAction[""UserStockInput""] --> WebUI[""SingleAnalysis.vue""]
    WebUI --> FastAPI[""app/main.py:analysis_router""]
    FastAPI --> Engine[""UnifiedAnalysisService""]
    Engine --> Registry[""AnalystRegistry<br/>core/agents/analyst_registry.py""]
    Registry --> Agents[""MarketAnalystV2 & FundamentalsAnalystV2""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [docs/07-courses/v3.0/phase-01-discover/lesson-03-single-analysis-basic.md:27-49](), [core/agents/analyst_registry.py:26-65]()

## 15.2 Advanced Workflows

Advanced workflows transition from single-stock execution to multi-stock screening-to-analysis pipelines, batch processing, and paper trading loops. Using natural language stock screening (as documented in `lesson-01-stock-screening.md`), users can filter thousands of A-share instruments down to targeted watchlists and push them directly into batch analysis workflows [docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md:11-14]().

For batch execution logic, custom workflow templates, and portfolio review loops, see [Advanced Workflows](#15.2).

```mermaid
graph TD
    ScreeningUI[""Screening/index.vue""] --> NLPQuery[""NaturalLanguageFilter""]
    NLPQuery --> ScreeningSvc[""ScreeningService""]
    ScreeningSvc --> BatchView[""BatchAnalysis.vue""]
    BatchView --> TaskWorker[""app/worker/analysis_worker.py""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [docs/07-courses/v3.0/phase-01-discover/lesson-01-stock-screening.md:11-28](), [frontend/src/constants/agentLabels.ts:1-20]()

## 15.3 Configuration Examples

Configuration examples demonstrate how to customize agent behaviors, adjust analysis depths, and manage LLM provider bindings using YAML configuration files and environment overrides. The platform supports multiple research depth tiers and specialized analyst roles registered through `AnalystRegistry` [core/agents/analyst_registry.py:64-75]().

For sample YAML configuration templates, cost- versus quality-oriented setup guides, and runtime parameter overrides, see [Configuration Examples](#15.3).

```mermaid
graph TD
    YAMLConfig[""Config YAML / .env""] --> ConfigMgr[""UnifiedConfigManager""]
    ConfigMgr --> RegistrySetup[""AnalystRegistry<br/>core/agents/analyst_registry.py""]
    RegistrySetup --> BuiltinAgents[""BUILTIN_AGENTS mapping""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: [core/agents/analyst_registry.py:64-75](), [core/agents/adapters/__init__.py:132-154]()

---

