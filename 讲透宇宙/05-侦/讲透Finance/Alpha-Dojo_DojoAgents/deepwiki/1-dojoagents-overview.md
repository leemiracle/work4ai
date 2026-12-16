<!-- source: DeepWiki mcp.deepwiki.com · repo Alpha-Dojo/DojoAgents · page 1 DojoAgents Overview · fetched 2026-11-12 -->

# DojoAgents Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [docs/imgs/structure.png](docs/imgs/structure.png)
- [dojoagents/dashboard/web/src/assets/images/logo-dark.svg](dojoagents/dashboard/web/src/assets/images/logo-dark.svg)
- [dojoagents/dashboard/web/src/i18n/messages/en.ts](dojoagents/dashboard/web/src/i18n/messages/en.ts)
- [dojoagents/dashboard/web/src/i18n/messages/zh.ts](dojoagents/dashboard/web/src/i18n/messages/zh.ts)
- [dojoagents/tools/af_unix_asyncio_compat.py](dojoagents/tools/af_unix_asyncio_compat.py)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



DojoAgents is a full-market AI agent framework specifically engineered for personal investment and portfolio management. Unlike traditional financial dashboards that provide static data visualization, DojoAgents deploys an autonomous **Agent Loop** engine capable of multi-step reasoning, cross-market analysis, and dynamic portfolio diagnosis [README.md:28-31]().

The system bridges the gap between individual investors and institutional-grade tools by providing a unified interface to fundamental data, technical indicators, and automated research pipelines [README.md:41-47]().

## System Architecture

DojoAgents is built on a seven-layer architecture that spans from user interfaces to core infrastructure [README.md:32-39]().

```mermaid
graph TD
    subgraph UI ["1. Presentation Layer"]
        CLI["dojoagents CLI"]
        WEB["React Dashboard (alphadojo-web)"]
        GW["Chat Gateways (WeChat/Telegram)"]
    end

    subgraph ORCH ["2. Orchestration & Runtime"]
        AL["AgentLoop (strands-agents)"]
        RT["Runtime"]
        PM["PluginManager"]
    end

    subgraph LOGIC ["3. Intelligence & Skills"]
        SK["SkillManager"]
        MEM["MemoryManager"]
        LLM["LLM Providers (OpenAI/Gemini)"]
    end

    subgraph EXEC ["4. Execution & Tools"]
        TS["ToolRegistry"]
        SB["Sandbox (Python Execution)"]
        MCP["MCP Tool Bridge"]
    end

    subgraph DATA ["5. Data & Services"]
        DG["DojoDataGateway"]
        PS["PortfolioService"]
        KS["KlineStore"]
    end

    subgraph INFRA ["6. Infrastructure"]
        CS["ConfigStore (~/.dojo/agents.yaml)"]
        SS["SessionStore (SQLite/Local)"]
    end

    UI --> ORCH
    ORCH --> LOGIC
    ORCH --> EXEC
    EXEC --> DATA
    DATA --> INFRA
```
**Sources:** [README.md:32-39](), [pyproject.toml:14-34](), [README_ZH.md:190-198]()

## Primary Use Cases

DojoAgents is designed to handle complex financial workflows that require both data retrieval and logical deduction:

1.  **Daily Market Overview:** Aggregates global market movers, sector rankings, and volume shifts across A-shares, US equities, and HK stocks [README.md:61-66]().
2.  **News Impact Analysis:** Decomposes breaking news to identify affected supply chains and specific tickers using sector taxonomy [README.md:75-80]().
3.  **Portfolio Diagnosis:** Uses multimodal models to analyze holdings from screenshots, identifying over-concentration and risk exposure [README.md:89-94]().
4.  **Simulated Portfolio Management:** Generates optimized watchlist recommendations and tracks performance attribution (NAV, Sharpe, Max Drawdown) [README.md:103-106]().

## Major Subsystems

### Agent Loop and Runtime
The core reasoning engine is the `AgentLoop`, which manages multi-turn conversations and tool orchestration. It utilizes a `Runtime` to wire together LLM providers, tools, and session memory.
*   For details, see [Runtime and Agent Loop](#2.1).

### Tool and Sandbox System
DojoAgents employs a robust tool system including a `ToolRegistry` for financial domain tools and an `execute_code` tool that runs in a secure sandbox. It also supports the **Model Context Protocol (MCP)** for extending agent capabilities.
*   For details, see [Tool System](#3).

### Dashboard and Data Services
The system includes a FastAPI backend and a React SPA (Dojo Dashboard). The backend provides the `DojoDataGateway` for accessing market data and the `PortfolioService` for managing user holdings.
*   For details, see [Dashboard: Backend](#4) and [Dashboard: Frontend](#5).

### Plugin and Skill System
The framework is highly extensible through a `DojoPluginRegistry` and a `SkillManager`. Skills are reusable programmatic workflows (e.g., "writing-plans") that inject specific logic into the agent's context.
*   For details, see [Plugin System](#6) and [Skills and Memory](#7).

## Mapping Language to Code

The following diagrams bridge high-level system concepts to specific code entities within the repository.

### Agent Execution Bridge
This diagram maps the abstract "Thinking" process to the classes responsible for execution.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Analyze my portfolio'"]
        Plan["Step-by-step Plan"]
    end

    subgraph "Code Entity Space"
        AL["AgentLoop [strands-agents]"]
        RT["Runtime.from_config_store()"]
        TS["ToolSpec / ToolRegistry"]
        EC["execute_code (dojoagents/tools/code_executor.py)"]
    end

    UserPrompt --> AL
    AL --> RT
    RT --> Plan
    Plan --> TS
    TS --> EC
```
**Sources:** [README.md:43-47](), [pyproject.toml:26-27](), [dojoagents/cli/main.py:38]()

### Configuration and Setup Bridge
This diagram maps user configuration files to the internal management classes.

```mermaid
graph LR
    subgraph "File System"
        YAML["~/.dojo/agents.yaml"]
        DB["~/.dojo/agents/sessions.db"]
    end

    subgraph "Code Entity Space"
        CS["ConfigStore (dojoagents/core/config.py)"]
        SM["DojoAgentSessionManager"]
        LLM["LLMConfig / AgentConfig"]
    end

    YAML --> CS
    CS --> LLM
    DB --> SM
```
**Sources:** [README.md:182-188](), [README_ZH.md:182-188]()

## Next Steps

To get started with DojoAgents, follow these guides:
*   [Getting Started](#1.1) — Installation via `uv` or `npm` and initial configuration.
*   [Configuration Reference](#1.2) — Detailed schema for `agents.yaml`.

---

