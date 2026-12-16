<!-- source: DeepWiki mcp.deepwiki.com · repo Fincept-Corporation/FinceptTerminal · page 5 Financial Analysis Features · fetched 2026-11-12 -->

# Financial Analysis Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/test-setup.yml](.github/workflows/test-setup.yml)
- [.github/workflows/translate-readme.yml](.github/workflows/translate-readme.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/COMMERCIAL_LICENSE.md](docs/COMMERCIAL_LICENSE.md)
- [fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp](fincept-qt/src/screens/data_sources/DataSourcesScreen.cpp)
- [fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp](fincept-qt/src/screens/data_sources/connectors/AlternativeData.cpp)
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp](fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp)
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.h](fincept-qt/src/screens/equity_research/EquityResearchScreen.h)
- [fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp](fincept-qt/src/screens/equity_research/EquitySentimentTab.cpp)
- [fincept-qt/src/screens/equity_research/EquitySentimentTab.h](fincept-qt/src/screens/equity_research/EquitySentimentTab.h)
- [fincept-qt/src/services/equity/EquityResearchModels.h](fincept-qt/src/services/equity/EquityResearchModels.h)
- [fincept-qt/src/services/equity/MarketSentimentService.h](fincept-qt/src/services/equity/MarketSentimentService.h)

</details>



## Purpose and Scope

This document provides an architectural overview of Fincept Terminal's financial analysis capabilities. The platform combines professional-grade **CFA-level analytics modules**, **AI-powered agent frameworks**, and **visual workflow orchestration**. These systems are delivered via a native C++20/Qt6 application that orchestrates complex Python-based quantitative and agentic logic.

For specific analytics implementations, see [CFA-Level Analytics Modules](#5.1). For AI agent architecture and investor personas, see [AI Agents & Investor Personas](#5.5). For workflow automation, see [Workflow Builder & Node Editor](#5.7).

---

## Architecture Overview

The financial analysis system is built on a **Dual Python Environment Strategy** that isolates conflicting dependencies while maintaining a unified user experience. The C++ backend utilizes the `PythonRunner` singleton to orchestrate script execution across specialized virtual environments.

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "UI Layer (Qt6 Widgets)"
        EquityResearchScreen["EquityResearchScreen.cpp<br/>Research UI"]
        PortfolioFFNView["PortfolioFFNView.cpp<br/>Portfolio Analytics"]
        AgentConfigScreen["AgentConfigScreen.cpp<br/>Agent Management"]
        NodeEditorScreen["NodeEditorScreen.cpp<br/>Visual Workflow Builder"]
    end
    
    subgraph "Application Layer (C++)"
        PythonRunner["PythonRunner.cpp<br/>Process Orchestration"]
        DataHub["DataHub.cpp<br/>Pub/Sub Message Bus"]
        AIQuantLabService["AIQuantLabService.cpp<br/>Quant Module Dispatcher"]
        AgentService["AgentService.cpp<br/>Agent Lifecycle"]
    end
    
    subgraph "Python Environment: venv-numpy1"
        AnalyticsModules["Analytics Modules<br/>scripts/Analytics/"]
        PortfolioMgmt["portfolio_management.py"]
        EquityValuation["equity_valuation.py"]
        QuantLibSuite["QuantLib Modules (18)"]
        LegacyLibs["Legacy Dependencies<br/>NumPy 1.x<br/>vectorbt<br/>PyPortfolioOpt"]
    end
    
    subgraph "Python Environment: venv-numpy2"
        AgentSystem["Agent System<br/>scripts/agents/"]
        FinagentCore["finagent_core/base_agent.py<br/>Agno-based Framework"]
        InvestorAgents["TraderInvestorsAgent/<br/>37+ Investor Personas"]
        ModernLibs["Modern Dependencies<br/>NumPy 2.x<br/>torch<br/>openai / anthropic"]
    end
    
    subgraph "External Intelligence"
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic,<br/>DeepSeek, Ollama"]
        MCPTools["MCP Tools<br/>MarketData, Trading,<br/>News Tools"]
    end
    
    EquityResearchScreen --> AIQuantLabService
    PortfolioFFNView --> AIQuantLabService
    AgentConfigScreen --> AgentService
    NodeEditorScreen --> PythonRunner
    
    AIQuantLabService --> PythonRunner
    AgentService --> PythonRunner
    PythonRunner --> DataHub
    
    PythonRunner -->|venv-numpy1| AnalyticsModules
    PythonRunner -->|venv-numpy2| AgentSystem
    
    AnalyticsModules --> LegacyLibs
    AgentSystem --> ModernLibs
    AgentSystem --> LLMProviders
    AgentSystem --> MCPTools
```

**Sources:** 
- [README.md:42-60]()
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp:32-66]()
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.h:25-42]()

---

## Dual Python Environment Strategy

The system maintains two isolated Python virtual environments (`venv-numpy1` and `venv-numpy2`) to resolve binary compatibility issues between legacy quantitative libraries and modern AI frameworks.

### Environment Selection Logic

```mermaid
graph LR
    Request["Analysis Request"]
    Runner["PythonRunner::runScript<br/>PythonRunner.cpp"]
    CheckType{"Module Category?"}
    
    Numpy1Family["CFA Analytics<br/>QuantLib<br/>Backtesting<br/>Portfolio Opt"]
    Numpy2Family["AI Agents<br/>LLM Chains<br/>ML Factor Discovery<br/>Reinforcement Learning"]
    
    Venv1["venv-numpy1<br/>(NumPy 1.x Legacy)"]
    Venv2["venv-numpy2<br/>(NumPy 2.x Modern)"]
    
    Request --> Runner
    Runner --> CheckType
    CheckType -->|Analytics| Numpy1Family
    CheckType -->|Agents/ML| Numpy2Family
    
    Numpy1Family --> Venv1
    Numpy2Family --> Venv2
```

**Environment Specifications:**

| Environment | Primary Use Cases | Key Libraries |
|-------------|-------------------|---------------|
| `venv-numpy1` | CFA Analytics, DCF Models, Portfolio Optimization | `vectorbt`, `PyPortfolioOpt`, `QuantLib`, `backtesting.py` |
| `venv-numpy2` | AI Agents, ML Factor Discovery, Reinforcement Learning | `torch`, `openai`, `anthropic`, `agno`, `langchain` |

**Sources:**
- [README.md:50-60]()

---

## CFA-Level Analytics Modules

The analytics suite provides 18+ quantitative modules and 35+ financial surface visualizations. These are orchestrated by the `AIQuantLabService` and presented via specialized screens.

**Core Analytics Areas:**
- **Portfolio Management**: Sharpe ratio, VaR, max drawdown, and HHI concentration analysis. For details, see [Portfolio Management & Optimization](#5.2).
- **Equity Research & Valuation**: Multi-stage DCF (FCFF/FCFE), dividend discount models, and technical indicator integration. The `EquityResearchScreen` provides a tabbed interface for `EquityOverviewTab`, `EquityFinancialsTab`, and `EquityTechnicalsTab`. For details, see [Equity Research & Valuation](#5.3).
- **Derivatives & Risk**: Options Greeks, stochastic volatility modeling, and fixed income analytics via the QuantLib suite. For details, see [Derivatives, Risk & Surface Analytics](#5.4).
- **Alternative Data**: Integration of sentiment analysis via `EquitySentimentTab` which consumes data from `MarketSentimentService`.

**Sources:**
- [README.md:52-56]()
- [fincept-qt/src/screens/equity_research/EquityResearchScreen.cpp:107-114]()
- [fincept-qt/src/services/equity/EquityResearchModels.h:186-208]()

---

## AI Agents & Investor Personas

Fincept Terminal features the `finagent_core` framework built on Agno, simulating 37+ legendary investor personas (e.g., Buffett, Graham, Lynch, Dalio). These agents utilize agentic memory and tool-calling via the Model Context Protocol (MCP).

**Key Components:**
- **PersonaRegistry**: Manages the isolation and configuration of different investor frameworks.
- **SuperAgent & ExecutionPlanner**: Coordinates multi-agent teams for complex research tasks.
- **Agentic Memory**: SQLite-backed persistent memory for long-term reasoning.

For detailed architecture and persona lists, see [AI Agents & Investor Personas](#5.5) and [Agent Configuration & Management](#5.6).

**Sources:**
- [README.md:53-53]()

---

## Workflow Automation & Quant Research

The platform bridges the gap between manual analysis and automated execution through visual workflows and the AI Quant Lab.

- **Workflow Builder**: A `NodeEditorScreen` allowing users to chain market data nodes, agent nodes, and trading nodes into pipelines. For details, see [Workflow Builder & Node Editor](#5.7).
- **AI Quant Lab**: High-frequency trading (HFT) modules, reinforcement learning for alpha discovery, and rolling retraining pipelines. For details, see [AI Quant Lab](#5.8).
- **Alpha Arena**: A competition platform where multiple LLM agents compete in simulated trading environments. For details, see [Algo Trading, Backtesting & Alpha Arena](#5.9).

**Sources:**
- [README.md:58-59]()
- [LICENSE:23-38]()

---

