<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/ai-hedge-fund · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [VISION.md](VISION.md)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/utils/analysts.py](src/utils/analysts.py)

</details>



## Purpose and Scope

This page provides a high-level introduction to the AI Hedge Fund system, a multi-agent trading simulation platform that uses Large Language Models (LLMs) to analyze stocks and generate trading signals. The system is designed for **educational and research purposes only** and does not execute real trades [README.md:1-43]().

The project is currently evolving from a set of one-shot scripts into a persistent system where agents act as pluggable "alpha models" within a managed fund structure [README.md:5-6](), [VISION.md:8-16]().

This overview covers the system's purpose, architecture, core components, and execution model. For detailed installation instructions, see [Installation & Setup](#1.1). For step-by-step usage guides, see [Quick Start Guide](#1.2).

**Sources:** [README.md:1-43](), [VISION.md:8-16]()

---

## System Purpose

The AI Hedge Fund is a proof-of-concept system that explores the use of artificial intelligence in making trading decisions. It employs a multi-agent architecture where specialized AI agents collaborate to:

1.  **Analyze stocks** from multiple perspectives including valuation, sentiment, fundamentals, and technical indicators [README.md:20-25]().
2.  **Generate trading signals** based on distinct investment philosophies, ranging from value investing (Buffett, Graham) to growth (Wood, Fisher) and risk-centric approaches (Taleb) [src/utils/analysts.py:25-129](), [src/agents/nassim_taleb.py:32-33]().
3.  **Aggregate signals** into final trading decisions via a Portfolio Manager that calculates position sizes and risk limits [README.md:26-27](), [src/agents/mohnish_pabrai.py:125-127]().
4.  **Backtest strategies** over historical periods to evaluate performance metrics like Sharpe ratio and drawdown [README.md:123-125](), [ROADMAP.md:25-26]().

The system supports **over 18 different agents** defined in a central registry [src/utils/analysts.py:25-169]().

| Category | Agent Count | Examples |
| :--- | :--- | :--- |
| **Investment Philosophy Agents** | 13+ | Warren Buffett, Ben Graham, Bill Ackman, Cathie Wood, Charlie Munger, Michael Burry, Mohnish Pabrai, Nassim Taleb, Peter Lynch, Phil Fisher, Rakesh Jhunjhunwala, Stanley Druckenmiller, Aswath Damodaran [src/utils/analysts.py:25-129]() |
| **Analytical Agents** | 6+ | Valuation Analyst, Sentiment Analyst, Fundamentals Analyst, Technicals Analyst, Growth Analyst, News Sentiment Analyst [src/utils/analysts.py:130-169]() |
| **Special Agents** | 2 | Risk Manager, Portfolio Manager [README.md:26-27](), [src/utils/analysts.py:165-169]() |

**Sources:** [README.md:5-27](), [src/utils/analysts.py:1-169](), [src/agents/nassim_taleb.py:32-33]()

---

## High-Level Architecture

The system follows a client-server architecture with a **React + TypeScript frontend** and a **Python + FastAPI backend** [pyproject.toml:7-11](), [app/frontend/src/data/agents.ts:1-9]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph Frontend["Frontend (React + TypeScript)"]
        FlowEditor["Visual Flow Editor<br/>(React Flow)"]
        api_getAgents["api.getAgents()<br/>(Data Fetching)"]
    end
    
    subgraph Backend["Backend (Python + FastAPI)"]
        HedgeFundRun["/hedge-fund/run<br/>(FastAPI Route)"]
        BacktestCLI["src/backtester.py<br/>(CLI Entrypoint)"]
        
        ANALYST_CONFIG["ANALYST_CONFIG<br/>(src/utils/analysts.py)"]
        BacktestEngine["BacktestEngine<br/>(src/backtesting/)"]
    end
    
    subgraph Agents["AI Agent System"]
        AgentFuncs["agent_func implementations<br/>(src/agents/)"]
        call_llm["call_llm()<br/>(src/utils/llm.py)"]
    end
    
    subgraph External["External Services"]
        FinancialAPI["Financial Datasets API"]
        LLMProviders["LLM Providers<br/>(OpenAI, Anthropic, Ollama)"]
    end
    
    FlowEditor --> api_getAgents
    api_getAgents -->|GET /agents| HedgeFundRun
    HedgeFundRun --> ANALYST_CONFIG
    BacktestCLI --> BacktestEngine
    
    ANALYST_CONFIG --> AgentFuncs
    AgentFuncs --> call_llm
    AgentFuncs --> FinancialAPI
    call_llm --> LLMProviders
```

**Sources:** [src/main.py:1-130](), [src/utils/analysts.py:25-169](), [app/frontend/src/data/agents.ts:18-30](), [pyproject.toml:13-41]()

---

## Core Components

### Frontend Application
The frontend features a visual flow editor where users design investment strategies by connecting agent nodes. It consumes the backend API to list available agents via `getAgents` [app/frontend/src/data/agents.ts:18-30]().

### Backend Application
The backend uses **LangGraph** to orchestrate the multi-agent workflows [pyproject.toml:21-21]().

**Key Modules:**
*   `src/main.py`: Entrypoint for the main hedge fund simulation and CLI [src/main.py:106-109]().
*   `src/backtester.py`: CLI for running historical backtests [README.md:123-125]().
*   `ANALYST_CONFIG`: The single source of truth in `src/utils/analysts.py` that maps agent identifiers to their implementation functions [src/utils/analysts.py:24-25]().
*   `src/utils/llm.py`: Provides the `call_llm` utility for structured agent communication [src/agents/news_sentiment.py:86-86]().

**Sources:** [src/main.py:106-109](), [src/utils/analysts.py:25-169](), [pyproject.toml:21-21]()

---

## Agent Registry to Code Entity Mapping

This diagram illustrates how the `ANALYST_CONFIG` registry bridges high-level agent definitions with specific Python functions and state management.

```mermaid
graph LR
    subgraph Registry["Registry (src/utils/analysts.py)"]
        TalebKey["'nassim_taleb':<br/>agent_func"]
        PabraiKey["'mohnish_pabrai':<br/>agent_func"]
        NewsKey["'news_sentiment':<br/>agent_func"]
        GrowthKey["'growth_analyst':<br/>agent_func"]
    end
    
    subgraph Code["Code Entities (src/agents/)"]
        TalebFunc["nassim_taleb_agent()"]
        PabraiFunc["mohnish_pabrai_agent()"]
        NewsFunc["news_sentiment_agent()"]
        GrowthFunc["growth_analyst_agent()"]
    end
    
    subgraph State["Graph State"]
        AgentState["AgentState<br/>(src/graph/state.py)"]
    end
    
    TalebKey --> TalebFunc
    PabraiKey --> PabraiFunc
    NewsKey --> NewsFunc
    GrowthKey --> GrowthFunc
    
    TalebFunc --> AgentState
    PabraiFunc --> AgentState
    NewsFunc --> AgentState
    GrowthFunc --> AgentState
```

**Sources:** [src/utils/analysts.py:82-89](), [src/utils/analysts.py:74-81](), [src/agents/nassim_taleb.py:32-32](), [src/agents/mohnish_pabrai.py:19-19](), [src/agents/news_sentiment.py:25-25]()

---

## Agent State Flow

Agents interact via a shared `AgentState` which maintains the execution context, including tickers, dates, and collected signals [src/graph/state.py:10-10]().

### Execution Pattern Example: News Sentiment
1.  **Fetch**: Retrieves news via `get_company_news` [src/agents/news_sentiment.py:48-53]().
2.  **Process**: Uses `call_llm` with a `Sentiment` Pydantic model to generate structured analysis [src/agents/news_sentiment.py:86-89]().
3.  **Commit**: Updates `state["data"]["analyst_signals"]` with the final `bullish`/`bearish` signal [src/agents/news_sentiment.py:155-157]().

**Sources:** [src/agents/news_sentiment.py:25-164](), [src/graph/state.py:10-10]()

---

## Technology Stack

### Backend
*   **Language**: Python 3.11+ [pyproject.toml:14-14]().
*   **Orchestration**: LangGraph [pyproject.toml:21-21]().
*   **Framework**: FastAPI [pyproject.toml:32-32]().
*   **Data**: Pandas, Numpy, Scipy [pyproject.toml:22-40]().

### Frontend
*   **Framework**: React with Vite [app/README.md:11-12]().
*   **Flow Engine**: React Flow for visual graph editing.

**Sources:** [pyproject.toml:13-41](), [app/README.md:9-12]()

---

## Next Steps

*   **Installation**: See [Installation & Setup](#1.1) to configure your `.env` and Python environment [README.md:56-85]().
*   **Quick Start**: See [Quick Start Guide](#1.2) to run your first simulation via CLI [README.md:107-109]().
*   **V2 Pipeline**: For information on the upcoming quantitative-first rebuild, see the [v2 Quantitative Pipeline](#7.5) section in the Development Guide [ROADMAP.md:17-32]().

---

