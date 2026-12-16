# Page: Overview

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

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [app/README.md](app/README.md)
- [app/run.bat](app/run.bat)
- [app/run.sh](app/run.sh)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/run.bat](docker/run.bat)
- [docker/run.sh](docker/run.sh)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the complete installation and setup process for the AI Hedge Fund system, including prerequisites, environment configuration, and multiple installation methods (CLI-only, Full-Stack, and Docker). The system consists of a multi-agent trading engine, a FastAPI backend, and a React frontend.

## Prerequisites

The system requires the following dependencies installed on your development machine:

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | ^3.11 | Backend runtime (declared in `pyproject.toml` [pyproject.toml:14]()) |
| Poetry | Latest | Python dependency management and build system [pyproject.toml:49-50]() |
| Node.js | Latest LTS | Frontend development (required for the Web Application) [app/README.md:65]() |
| Docker | Latest | Optional, for containerized deployment and integrated Ollama support [docker/README.md:95]() |

### API Keys Required

The system integrates with multiple external services. At least one LLM provider key is required.

| Service | Environment Variable | Role |
|---------|---------------------|------|
| Financial Datasets | `FINANCIAL_DATASETS_API_KEY` | Powers the hedge fund data fetching. Free for AAPL, GOOGL, MSFT, NVDA, TSLA [docker/README.md:83](). |
| OpenAI | `OPENAI_API_KEY` | GPT-4o/mini models [app/README.md:102](). |
| Groq | `GROQ_API_KEY` | Llama 3/DeepSeek models (high speed) [app/README.md:105](). |
| Anthropic | `ANTHROPIC_API_KEY` | Claude 3.5 Sonnet/Haiku models [pyproject.toml:16](). |
| X.AI | `XAI_API_KEY` | Grok models [pyproject.toml:39](). |
| GigaChat | `GIGACHAT_CREDENTIALS` | GigaChat models [pyproject.toml:38](). |

Sources: [pyproject.toml:14-40](), [app/README.md:64-73](), [app/README.md:100-109](), [docker/README.md:74-84]()

## Repository Setup

### 1. Clone Repository

```bash
git clone https://github.com/virattt/ai-hedge-fund.git
cd ai-hedge-fund
```

### 2. Environment Configuration

Create the environment file from the provided template in the root directory:

```bash
cp .env.example .env
```

Open and edit the `.env` file to add your API keys. The system uses `python-dotenv` [pyproject.toml:24]() to load these variables.

Sources: [app/README.md:93-109](), [docker/README.md:67-81](), [pyproject.toml:24]()

## Installation Methods

### Method 1: Docker (Recommended for CLI & Local LLMs)

Docker is the preferred method for running the hedge fund CLI and backtester, especially when using local LLMs via Ollama.

#### Building the Image
Navigate to the `docker` directory and build:
```bash
cd docker
# On Linux/Mac:
./run.sh build
# On Windows:
run.bat build
```
The `Dockerfile` [docker/Dockerfile:1-22]() uses `python:3.11-slim`, installs `poetry==1.7.1` [docker/Dockerfile:9](), and copies the source code into `/app`.

#### Integrated Ollama Setup
The system supports an "embedded" Ollama instance via Docker Compose [docker/docker-compose.yml:2-16]().
- **Start Ollama container**: `./run.sh ollama` (starts the `ollama/ollama:latest` image) [docker/run.sh:170-172]().
- **Pull a model**: `./run.sh pull llama3` (executes `ollama pull` inside the container) [docker/run.sh:224]().

Sources: [docker/Dockerfile:1-22](), [docker/run.sh:164-224](), [docker/docker-compose.yml:2-16](), [docker/README.md:93-110]()

### Method 2: Full-Stack (Web Application)

For the visual flow editor and dashboard, use the automated setup scripts in the `app/` directory.

#### Unix/Linux/macOS
```bash
cd app
chmod +x run.sh
./run.sh
```

#### Windows
```cmd
cd app
run.bat
```

The `run.sh` script performs dependency checks [app/run.sh:70-129](), runs `poetry install` for the backend [app/run.sh:183](), `npm install` for the frontend [app/run.sh:207](), and launches both services.

Sources: [app/run.sh:1-212](), [app/run.bat:1-188](), [app/README.md:27-56]()

### Method 3: Manual CLI Setup

For developers who want to run the hedge fund directly from the terminal without Docker or the Web UI.

```bash
# Install dependencies from the root directory
poetry install

# Run the hedge fund
poetry run python src/main.py --ticker AAPL,MSFT,NVDA

# Run the backtester
poetry run python src/backtesting/cli.py --ticker AAPL --start-date 2024-01-01 --end-date 2024-03-01
```

Sources: [pyproject.toml:1-62](), [docker/README.md:87-92](), [app/README.md:76-156]()

## System Entity Map

The following diagrams bridge the gap between high-level setup concepts and the specific code entities responsible for them.

### LLM Provider Integration Map
This diagram shows how environment variables and model providers map to specific LangChain implementation packages defined in the project dependencies.

```mermaid
graph TD
    subgraph "Environment Variables (.env)"
        OPENAI_KEY["OPENAI_API_KEY"]
        ANTHROPIC_KEY["ANTHROPIC_API_KEY"]
        GROQ_KEY["GROQ_API_KEY"]
        DEEPSEEK_KEY["DEEPSEEK_API_KEY"]
        XAI_KEY["XAI_API_KEY"]
    end

    subgraph "Dependency Registry (pyproject.toml)"
        OPENAI_PKG["langchain-openai [18]"]
        ANTHROPIC_PKG["langchain-anthropic [16]"]
        GROQ_PKG["langchain-groq [17]"]
        DEEPSEEK_PKG["langchain-deepseek [19]"]
        OLLAMA_PKG["langchain-ollama [20]"]
        XAI_PKG["langchain-xai [39]"]
        GIGA_PKG["langchain-gigachat [38]"]
    end

    subgraph "Backend Application (app/backend/)"
        MAIN_APP["main:app"]
    end

    OPENAI_KEY --> MAIN_APP
    ANTHROPIC_KEY --> MAIN_APP
    GROQ_KEY --> MAIN_APP
    DEEPSEEK_KEY --> MAIN_APP
    XAI_KEY --> MAIN_APP
    
    MAIN_APP --> OPENAI_PKG
    MAIN_APP --> ANTHROPIC_PKG
    MAIN_APP --> GROQ_PKG
    MAIN_APP --> DEEPSEEK_PKG
    MAIN_APP --> OLLAMA_PKG
    MAIN_APP --> XAI_PKG
    MAIN_APP --> GIGA_PKG
```
Sources: [pyproject.toml:15-39](), [app/README.md:100-109](), [app/README.md:143]()

### Docker & Local LLM Data Flow
This diagram illustrates how the Docker runner scripts interact with the system components to manage local models via the Ollama service.

```mermaid
graph LR
    subgraph "Runner Scripts (docker/)"
        RUN_SH["run.sh"]
        RUN_BAT["run.bat"]
        COMPOSE["docker-compose.yml"]
    end

    subgraph "Container Services"
        HEDGE_APP["hedge-fund (Dockerfile)"]
        OLLAMA_SRV["ollama (ollama/ollama:latest)"]
    end

    subgraph "Model Management"
        PULL_CMD["ollama pull MODEL_NAME"]
    end

    RUN_SH -->|"docker exec ollama ollama pull"| OLLAMA_SRV
    RUN_BAT -->|"docker exec ollama ollama pull"| OLLAMA_SRV
    COMPOSE -->|"networks: host"| OLLAMA_SRV
    OLLAMA_SRV --> PULL_CMD
    HEDGE_APP -->|"OLLAMA_BASE_URL: http://ollama:11434"| OLLAMA_SRV
```
Sources: [docker/run.sh:170-224](), [docker/run.bat:199-256](), [docker/docker-compose.yml:1-32](), [docker/Dockerfile:1-22]()

## Troubleshooting

### Local LLM Connectivity
If using Ollama in Docker, the `OLLAMA_BASE_URL` defaults to `http://ollama:11434` [docker/docker-compose.yml:28](). If you have a standalone Ollama instance running on your host machine, you must set:
- **Linux/Windows**: `OLLAMA_BASE_URL=http://host.docker.internal:11434`
- **Mac**: `OLLAMA_BASE_URL=http://localhost:11434` (if running natively) [docker/README.md:138-142]().

### Python Environment
The project uses `Poetry` for dependency management. If you encounter `ModuleNotFoundError` for `uvicorn` or `fastapi`, ensure you are running commands within the poetry environment.
- **Clean Poetry environment**: `poetry env remove --all && poetry install` [app/README.md:188-193]().
- **Verify installation**: `poetry run python -c "import uvicorn; import fastapi"` [app/README.md:201-205]().

### GPU Acceleration (Docker)
The `run.sh` script automatically detects system architecture to enable GPU support:
- **Apple Silicon**: Enables Metal via `METAL_DEVICE=on` [docker/docker-compose.yml:10]().
- **NVIDIA GPU**: If `nvidia-smi` is detected, it adds `docker-compose.nvidia.yml` to the configuration [docker/run.sh:158-161]().

Sources: [app/README.md:175-205](), [docker/run.sh:149-161](), [docker/docker-compose.yml:28]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [src/agents/growth_agent.py](src/agents/growth_agent.py)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/backtesting/cli.py](src/backtesting/cli.py)
- [src/cli/__init__.py](src/cli/__init__.py)
- [src/cli/input.py](src/cli/input.py)
- [src/main.py](src/main.py)
- [src/utils/analysts.py](src/utils/analysts.py)
- [src/utils/visualize.py](src/utils/visualize.py)
- [tests/test_cli_ticker_alias.py](tests/test_cli_ticker_alias.py)

</details>



## Purpose and Scope

This guide provides a hands-on walkthrough for running your first AI hedge fund simulation and backtest using both the command-line interface (CLI) and web application. You will learn how to execute the system, interpret results, and understand the basic workflow. For detailed information about system installation and environment setup, see **1.1 Installation & Setup**. For architectural details about how the agents work together, see **2.1 Multi-Agent System**.

**Sources:** [README.md:1-26](), [src/main.py:46-55]()

---

## Prerequisites Checklist

Before running your first simulation, ensure you have completed these setup steps:

| Requirement | Description | Reference |
|------------|-------------|-----------|
| **Repository Cloned** | `git clone https://github.com/virattt/ai-hedge-fund.git` | [README.md:58-63]() |
| **API Keys Configured** | At least one LLM provider key in `.env` file | [README.md:65-82]() |
| **Dependencies Installed** | Poetry (Python) and npm (Frontend) installed | [README.md:94-102]() |
| **Financial Data API** | `FINANCIAL_DATASETS_API_KEY` for real-time/historical data | [README.md:78-80]() |

**Minimum Required Configuration:**
- One LLM API key (e.g., `OPENAI_API_KEY`, `GROQ_API_KEY`, `ANTHROPIC_API_KEY`, or `DEEPSEEK_API_KEY`) [README.md:82]()
- Python 3.10+ with Poetry installed [README.md:94-102]()
- Node.js (for web interface) [README.md:132-138]()

**Sources:** [README.md:54-138]()

---

## Running Your First Simulation (CLI)

### Basic Simulation Command

The simplest way to run a simulation is using the `src/main.py` entrypoint with a list of tickers:

```bash
poetry run python src/main.py --ticker AAPL,MSFT,NVDA
```

This command executes a single-point analysis using selected or default agents. The system will:
1. Parse inputs and resolve date ranges [src/main.py:134-143]().
2. Construct the initial `portfolio` dictionary including cash and margin settings [src/main.py:146-167]().
3. Build the LangGraph `workflow` via `create_workflow` [src/main.py:61]().
4. Execute analyst agents defined in `ANALYST_CONFIG` (e.g., `growth_analyst_agent`, `valuation_analyst_agent`) [src/main.py:112-115](), [src/utils/analysts.py:25-152]().
5. Run `risk_management_agent` [src/main.py:118]() to calculate position limits.
6. Generate final trading decisions from the `portfolio_management_agent` [src/main.py:119]().

**Sources:** [src/main.py:46-93](), [src/main.py:100-130](), [src/main.py:133-180](), [src/utils/analysts.py:25-152]()

### Command-Line Options

```bash
# Specify custom date range
poetry run python src/main.py --ticker AAPL,MSFT --start-date 2024-01-01 --end-date 2024-03-01

# Use local LLMs via Ollama
poetry run python src/main.py --ticker AAPL --ollama

# Show detailed agent reasoning
poetry run python src/main.py --ticker AAPL --show-reasoning
```

**Available CLI Flags:**

| Flag | Description | Default |
|------|-------------|---------|
| `--ticker` / `--tickers` | Comma-separated ticker symbols (required) | None |
| `--start-date` | Analysis start date (YYYY-MM-DD) | Calculated |
| `--end-date` | Analysis end date (YYYY-MM-DD) | Today |
| `--ollama` | Use local Ollama models instead of API | False |
| `--show-reasoning` | Display detailed agent reasoning | False |
| `--model` | LLM model name (e.g., `gpt-4o`) | `gpt-4.1` |

**Sources:** [src/cli/input.py:16-64](), [src/main.py:134-140](), [README.md:105-120](), [tests/test_cli_ticker_alias.py:29-38]()

### Single Simulation Execution Flow

This diagram bridges the CLI command to the underlying LangGraph node functions.

```mermaid
graph TB
    CLI["CLI Entry Point<br/>src/main.py"]
    ParseInputs["parse_cli_inputs()<br/>src/cli/input.py"]
    Portfolio["Construct portfolio dict<br/>src/main.py:146-167"]
    RunHedgeFund["run_hedge_fund()<br/>src/main.py:46-93"]
    CreateWorkflow["create_workflow()<br/>src/main.py:100-130"]
    
    subgraph "Agent Graph (LangGraph)"
        StartNode["start (node)<br/>src/main.py:95"]
        AnalystAgents["Analyst Nodes<br/>(e.g., growth_analyst_agent)"]
        RiskAgent["risk_management_agent<br/>src/agents/risk_manager.py"]
        PortfolioAgent["portfolio_management_agent<br/>src/agents/portfolio_manager.py"]
    end
    
    LLMCalls["LLM Provider Calls<br/>src/utils/llm.py:call_llm"]
    PrintOutput["print_trading_output()<br/>src/utils/display.py"]
    
    CLI --> ParseInputs
    ParseInputs --> Portfolio
    Portfolio --> RunHedgeFund
    RunHedgeFund --> CreateWorkflow
    
    CreateWorkflow --> StartNode
    StartNode --> AnalystAgents
    AnalystAgents --> RiskAgent
    RiskAgent --> PortfolioAgent
    
    AnalystAgents --> LLMCalls
    PortfolioAgent --> PrintOutput
```

**Sources:** [src/main.py:100-130](), [src/agents/portfolio_manager.py:25-93](), [src/utils/llm.py:10]()

---

## Running Your First Backtest (CLI)

### Basic Backtest Command

The backtester simulates portfolio performance over a historical date range by iterating through time:

```bash
poetry run python src/backtester.py --ticker AAPL,MSFT,NVDA
```

**Sources:** [src/backtester.py:43-67](), [README.md:121-124]()

### Backtest Execution Architecture

The `BacktestEngine` class orchestrates the loop, calling the `run_hedge_fund` function for every trading day in the specified range.

```mermaid
graph TB
    CLI["src/backtester.py"]
    Engine["BacktestEngine<br/>src/backtesting/engine.py"]
    RunBacktest["run_backtest()<br/>src/backtester.py:13"]
    
    subgraph "Iteration Loop"
        DateLoop["BacktestEngine.run_backtest()"]
        RunHedgeFund["run_hedge_fund()<br/>src/main.py"]
        ExecuteTrades["Execute trades & Update portfolio"]
    end
    
    CLI --> Engine
    Engine --> RunBacktest
    RunBacktest --> DateLoop
    DateLoop --> RunHedgeFund
    RunHedgeFund --> ExecuteTrades
```

**Sources:** [src/backtester.py:53-63](), [src/backtester.py:13-18]()

### Understanding Backtest Results

When the backtest completes, or is interrupted via `KeyboardInterrupt` [src/backtester.py:19-20](), the system calculates performance metrics:
- **Total Return**: Percentage change in portfolio value [src/backtester.py:31]().
- **Initial vs Final Value**: Comparison of starting capital and ending equity [src/backtester.py:33-34]().
- **Metrics**: Sharpe Ratio, Sortino Ratio, and Max Drawdown [src/backtesting/cli.py:153-162]().

**Sources:** [src/backtester.py:24-35](), [src/backtesting/cli.py:148-164]()

---

## Running via Web Application

The project includes a web application that provides a user-friendly interface and visual flow editor.

### Quick Start

1. Ensure the `.env` file is configured in the root directory [README.md:65-82]().
2. Follow the detailed instructions in the `app/` directory [README.md:136]().
3. The web app allows for dynamic selection of agents and real-time progress tracking via SSE [app/frontend/src/data/agents.ts:18-30]().

**Sources:** [README.md:132-138](), [app/frontend/src/data/agents.ts:1-30]()

### Visual Execution Flow

The web interface bridges "Natural Language Space" (agent personalities) with "Code Entity Space" (LangGraph nodes).

```mermaid
graph LR
    subgraph "Frontend (React Flow)"
        AgentNode["Agent UI Node"]
        PMNode["Portfolio Manager Node"]
    end
    
    subgraph "Backend (FastAPI + LangGraph)"
        HFRun["/hedge-fund/run<br/>(SSE Stream)"]
        Workflow["create_workflow()<br/>src/main.py"]
        GrowthAgent["growth_analyst_agent<br/>src/agents/growth_agent.py"]
        RiskAgent["risk_management_agent<br/>src/agents/risk_manager.py"]
    end
    
    AgentNode -- "Request" --> HFRun
    HFRun --> Workflow
    Workflow --> GrowthAgent
    Workflow --> RiskAgent
    GrowthAgent -- "SSE Status" --> AgentNode
```

**Sources:** [src/main.py:100-130](), [src/agents/growth_agent.py:22](), [src/agents/news_sentiment.py:25-40]()

---

## Common CLI Patterns

### Selecting Specific Analysts
You can override the default analyst set using the `--analysts` flag or interactive `questionary` prompts [src/cli/input.py:75-104]().

```bash
# Only use growth and technical analysts
poetry run python src/main.py --ticker TSLA --analysts growth_analyst,technical_analyst
```

### Portfolio Constraints
The `portfolio_management_agent` calculates allowed actions (buy, sell, short, cover) based on current `cash`, `margin_requirement`, and `position_limits` provided by the risk manager [src/agents/portfolio_manager.py:96-158](). It compresses analyst signals into `{sig, conf}` objects for the LLM to process [src/agents/portfolio_manager.py:56-64]().

**Sources:** [src/agents/portfolio_manager.py:25-55](), [src/agents/portfolio_manager.py:56-64](), [src/cli/input.py:75-104]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/main.py](src/main.py)
- [src/utils/analysts.py](src/utils/analysts.py)
- [src/utils/visualize.py](src/utils/visualize.py)

</details>



## Purpose and Scope

This document describes the overall system architecture of the AI Hedge Fund application, including the separation between frontend and backend, the communication protocol, core component relationships, and execution flow patterns. It provides a technical overview of how the React-based visual flow editor communicates with the Python backend to orchestrate multi-agent trading simulations.

For detailed information about specific subsystems, see:
- Multi-agent orchestration and `ANALYST_CONFIG`: [Multi-Agent System](#2.1)
- Backend architecture and LangGraph execution: [Backend Architecture](#2.2)
- React Flow editor and UI components: [Frontend Architecture](#2.3)
- SSE streaming and state synchronization: [Data Flow & Communication](#2.4)

---

## Component Architecture

The system follows a client-server architecture with clear separation between the visual workflow editor (frontend) and the agent execution engine (backend).

### System Boundary Diagram

```mermaid
graph TB
    subgraph Frontend["Frontend Layer (React + TypeScript)"]
        FlowUI["React Flow Canvas<br/>Flow.tsx"]
        StateManagement["State Management<br/>FlowContext, NodeContext, TabsContext"]
        ApiClient["API Client<br/>api.ts, backtest-api.ts"]
    end
    
    subgraph Backend["Backend Layer (Python + FastAPI)"]
        APIRoutes["API Routes<br/>/hedge-fund/run<br/>/hedge-fund/backtest<br/>/hedge-fund/agents"]
        GraphService["Graph Service<br/>create_graph()<br/>run_graph_async()"]
        AgentSystem["Agent System<br/>ANALYST_CONFIG<br/>portfolio_management_agent<br/>risk_management_agent"]
    end
    
    subgraph External["External Systems"]
        LLMProviders["LLM Providers<br/>OpenAI, Anthropic, Groq, etc."]
        FinancialAPIs["Financial APIs<br/>get_company_news()<br/>get_financial_metrics()"]
        Database["Database<br/>SQLite/Postgres<br/>Flows, API Keys"]
    end
    
    FlowUI --> StateManagement
    StateManagement --> ApiClient
    ApiClient -->|"POST /hedge-fund/run (SSE)"| APIRoutes
    ApiClient -->|"POST /hedge-fund/backtest (SSE)"| APIRoutes
    ApiClient -->|"GET /hedge-fund/agents"| APIRoutes
    
    APIRoutes --> GraphService
    GraphService --> AgentSystem
    AgentSystem --> LLMProviders
    AgentSystem --> FinancialAPIs
    
    StateManagement --> Database
    APIRoutes --> Database
```

**Sources**: [app/backend/routes/hedge_fund.py:16-155](), [app/backend/services/graph.py:36-129](), [src/utils/analysts.py:25-192](), [app/frontend/src/hooks/use-flow-connection.ts:115-184]()

---

## Technology Stack

| Layer | Technology | Key Components |
|-------|-----------|----------------|
| **Frontend** | React 18 + TypeScript | React Flow, Context API, `useFlowConnection` hook |
| **Backend** | Python 3.11 + FastAPI | LangGraph, LangChain, Pydantic models |
| **Communication** | Server-Sent Events (SSE) | `StreamingResponse`, `ProgressUpdateEvent` |
| **Agent Orchestration** | LangGraph `StateGraph` | `create_workflow` in `main.py`, `create_graph` in `services/graph.py` |
| **LLM Integration** | LangChain `ChatModels` | `call_llm` utility, Multi-provider support |
| **Data Storage** | SQLAlchemy ORM | `get_db` dependency, `ApiKeyService` |
| **Financial Data** | REST APIs | `get_company_news`, financial datasets integration |

**Sources**: [app/backend/routes/hedge_fund.py:1-26](), [src/main.py:100-130](), [app/backend/models/schemas.py:1-131](), [app/frontend/src/services/types.ts:1-58]()

---

## Request Flow Architecture

### Hedge Fund Run Flow

The following diagram shows the complete request-response cycle for a single hedge fund simulation, mapping high-level steps to specific code entities:

```mermaid
sequenceDiagram
    participant User
    participant FlowUI["Flow.tsx<br/>React Flow Canvas"]
    participant NodeCtx["NodeContext<br/>useNodeContext()"]
    participant ApiSvc["api.ts<br/>runHedgeFund()"]
    participant Router["hedge_fund.py<br/>/hedge-fund/run"]
    participant GraphSvc["graph.py<br/>create_graph()"]
    participant LangGraph["LangGraph<br/>StateGraph.compile()"]
    participant Agents["Agent Functions<br/>warren_buffett_agent<br/>portfolio_management_agent"]
    
    User->>FlowUI: Click Run button
    FlowUI->>NodeCtx: resetAllNodes(flowId)
    FlowUI->>ApiSvc: runHedgeFund(HedgeFundRequest)
    
    Note over ApiSvc,Router: SSE Connection Established
    
    ApiSvc->>Router: POST with graph_nodes, graph_edges
    Router->>Router: Hydrate API keys via ApiKeyService
    Router->>Router: create_portfolio()
    Router->>GraphSvc: create_graph(graph_nodes, graph_edges)
    GraphSvc->>LangGraph: Build StateGraph from nodes/edges
    LangGraph-->>GraphSvc: Compiled graph
    
    Router->>Router: run_graph_async()
    Router->>LangGraph: Execute graph.invoke()
    
    loop For each agent in topology
        LangGraph->>Agents: Execute agent function
        Agents->>Agents: Fetch data (e.g. get_company_news)
        Agents->>Agents: call_llm() for analysis
        Agents->>Router: progress.update_status()
        Router->>ApiSvc: ProgressUpdateEvent (SSE)
        ApiSvc->>NodeCtx: Update agent node status
        NodeCtx->>FlowUI: Re-render with updated status
    end
    
    LangGraph-->>Router: Final state with decisions
    Router->>ApiSvc: CompleteEvent (SSE)
    ApiSvc->>NodeCtx: Store decisions/signals
    NodeCtx->>FlowUI: Display results
```

**Sources**: [app/backend/routes/hedge_fund.py:26-155](), [app/backend/services/graph.py:36-129](), [src/main.py:46-93](), [app/frontend/src/hooks/use-flow-connection.ts:115-149]()

### Backtest Flow

Backtesting extends the single-run flow with a date iteration loop handled by the `BacktestEngine` or `BacktestService`:

```mermaid
sequenceDiagram
    participant User
    participant BacktestApi["backtest-api.ts<br/>runBacktest()"]
    participant Router["hedge_fund.py<br/>/hedge-fund/backtest"]
    participant BacktestSvc["BacktestService<br/>run_backtest_async()"]
    participant Graph["LangGraph<br/>Compiled StateGraph"]
    
    User->>BacktestApi: Start backtest
    BacktestApi->>Router: POST BacktestRequest
    
    Router->>Router: create_portfolio()
    Router->>Router: create_graph()
    Router->>BacktestSvc: Initialize with graph + portfolio
    
    loop For each business day in date range
        BacktestSvc->>Graph: run_graph_async(current_date)
        Graph-->>BacktestSvc: Trading decisions
        BacktestSvc->>BacktestSvc: Execute trades & update portfolio
        BacktestSvc->>Router: progress_callback(BacktestDayResult)
        Router->>BacktestApi: ProgressUpdateEvent (SSE)
    end
    
    BacktestSvc-->>Router: Final PerformanceMetrics
    Router->>BacktestApi: CompleteEvent (SSE)
```

**Sources**: [app/backend/routes/hedge_fund.py:162-170](), [src/backtester.py:13-66](), [app/backend/models/schemas.py:94-127](), [app/frontend/src/hooks/use-flow-connection.ts:151-184]()

---

## Agent Graph Compilation

The system dynamically compiles agent workflows from the React Flow graph structure into executable LangGraph `StateGraph` instances.

### Graph Construction Process

```mermaid
graph TB
    subgraph Frontend_Graph["Frontend Graph Representation"]
        ReactNodes["graph_nodes: GraphNode[]<br/>{id, type, data}"]
        ReactEdges["graph_edges: GraphEdge[]<br/>{id, source, target}"]
    end
    
    subgraph Backend_Compilation["Backend Graph Compilation"]
        CreateGraph["create_graph()<br/>app/backend/services/graph.py"]
        AnalystConfig["ANALYST_CONFIG<br/>src/utils/analysts.py"]
        StateGraphBuilder["LangGraph StateGraph(AgentState)"]
    end
    
    subgraph Compiled_Workflow["Compiled Workflow"]
        StartNode["start_node<br/>Parallel fanout"]
        AgentNodes["Agent Nodes<br/>warren_buffett_agent<br/>valuation_analyst_agent"]
        RiskNode["risk_management_agent"]
        PortfolioNode["portfolio_manager"]
        EndNode["END"]
    end
    
    ReactNodes --> CreateGraph
    ReactEdges --> CreateGraph
    
    CreateGraph --> AnalystConfig
    AnalystConfig -->|"Lookup agent_func"| CreateGraph
    
    CreateGraph --> StateGraphBuilder
    StateGraphBuilder --> StartNode
    
    StartNode --> AgentNodes
    AgentNodes --> RiskNode
    RiskNode --> PortfolioNode
    PortfolioNode --> EndNode
```

### Graph Node Mapping

The `create_graph` function translates frontend node definitions to backend agent functions by stripping unique suffixes from node IDs:

| Frontend Node ID (example) | Base Agent Key | Backend Agent Function |
|---------------------------|----------------|------------------------|
| `warren_buffett_abc123` | `warren_buffett` | `warren_buffett_agent` |
| `valuation_analyst_xyz789` | `valuation_analyst` | `valuation_analyst_agent` |
| `growth_analyst_lmn456` | `growth_analyst` | `growth_analyst_agent` |
| `portfolio_manager_def456` | `portfolio_manager` | `portfolio_management_agent` |
| `risk_management_agent_def456` | `risk_management` | `risk_management_agent` |

**Sources**: [app/backend/services/graph.py:15-82](), [src/utils/analysts.py:25-192](), [app/backend/models/schemas.py:35-49](), [src/main.py:100-130]()

---

## Agent State Machine

All agents share a common state structure, `AgentState`, passed through the LangGraph execution.

### AgentState Structure

```mermaid
graph TB
    subgraph AgentState["AgentState (TypedDict)"]
        Messages["messages: List[BaseMessage]<br/>Conversation history"]
        Data["data: Dict"]
        Metadata["metadata: Dict"]
    end
    
    subgraph DataDict["data: Dict"]
        Tickers["tickers: List[str]"]
        Portfolio["portfolio: Dict<br/>{cash, positions, margin_used}"]
        AnalystSignals["analyst_signals: Dict[agent_id, Dict[ticker, Signal]]"]
        CurrentPrices["current_prices: Dict[ticker, float]"]
    end
    
    subgraph MetadataDict["metadata: Dict"]
        ShowReasoning["show_reasoning: bool"]
        ModelName["model_name: str"]
        ModelProvider["model_provider: str"]
    end
    
    AgentState --> Messages
    AgentState --> Data
    AgentState --> Metadata
    
    Data --> Tickers
    Data --> Portfolio
    Data --> AnalystSignals
    Data --> CurrentPrices
    
    Metadata --> ShowReasoning
    Metadata --> ModelName
    Metadata --> ModelProvider
```

**Sources**: [src/graph/state.py:1-20](), [src/main.py:64-83](), [src/agents/portfolio_manager.py:25-35]()

---

## Communication Protocol

The system uses Server-Sent Events (SSE) for real-time streaming updates from backend to frontend.

### SSE Event Types

| Event Type | Data Structure | Purpose |
|-----------|---------------|---------|
| `start` | `StartEvent` | Signal start of execution |
| `progress` | `ProgressUpdateEvent` | Agent execution status and partial analysis |
| `complete` | `CompleteEvent` | Final decisions and aggregated signals |
| `error` | `ErrorEvent` | Error message and details |

**Sources**: [app/backend/routes/hedge_fund.py:63-138](), [app/backend/models/events.py:1-50]()

### Progress Update Flow

```mermaid
sequenceDiagram
    participant Agent["Agent Function<br/>news_sentiment_agent()"]
    participant Progress["progress.py<br/>ProgressTracker"]
    participant Handler["progress_handler<br/>in hedge_fund.py"]
    participant Queue["asyncio.Queue"]
    participant Generator["event_generator()"]
    participant SSE["SSE Stream"]
    
    Agent->>Progress: progress.update_status(agent_id, ticker, "Fetching news")
    Progress->>Handler: Call registered handler
    Handler->>Queue: queue.put_nowait(ProgressUpdateEvent)
    
    Generator->>Queue: await queue.get()
    Generator->>SSE: Yield event.to_sse()
```

**Sources**: [app/backend/routes/hedge_fund.py:63-117](), [src/utils/progress.py:1-50](), [src/agents/news_sentiment.py:47-159]()

---

## Portfolio & Risk Management

Portfolio state management ensures trading decisions adhere to financial constraints.

### Decision Pipeline

1. **Analyst Signals**: Multiple agents (e.g., `warren_buffett_agent`, `news_sentiment_agent`, `growth_analyst_agent`) populate `state["data"]["analyst_signals"]`. [src/agents/news_sentiment.py:157-158](), [src/utils/analysts.py:146-151]()
2. **Risk Limits**: `risk_management_agent` calculates `remaining_position_limit` per ticker based on current portfolio equity and volatility. [src/agents/portfolio_manager.py:46-47]()
3. **Allowed Actions**: `portfolio_management_agent` computes deterministic `allowed_actions` (buy, sell, short, cover, hold) and max quantities based on cash and margin. [src/agents/portfolio_manager.py:96-157]()
4. **Final Decision**: The Portfolio Manager uses an LLM to select the best action from the `allowed_actions` set, incorporating analyst signals. [src/agents/portfolio_manager.py:177-185]()

**Sources**: [src/agents/portfolio_manager.py:25-157](), [src/main.py:145-167](), [app/backend/services/portfolio.py:1-50]()

---

## Frontend State Management

The frontend uses a combination of Context API and specialized hooks to manage flow state and execution.

### State Hierarchy

- **FlowContext**: Manages structural graph state (nodes, edges, viewport). [app/backend/models/schemas.py:144-182]()
- **NodeContext**: Manages runtime node data, execution status, and analysis results. [app/frontend/src/hooks/use-flow-connection.ts:81-112]()
- **FlowConnectionManager**: A global manager that tracks active SSE connections and abort controllers. [app/frontend/src/hooks/use-flow-connection.ts:19-73]()

**Sources**: [app/frontend/src/hooks/use-flow-connection.ts:1-250](), [app/frontend/src/services/types.ts:1-58]()

---

## Summary

The AI Hedge Fund system architecture is designed for:
1. **Extensibility**: New agents can be added simply by updating the `ANALYST_CONFIG` registry, such as the `growth_analyst`. [src/utils/analysts.py:146-151]()
2. **Real-time Feedback**: SSE streaming provides immediate visibility into agent reasoning.
3. **Safety**: Risk and Portfolio management agents act as deterministic filters on LLM-generated signals.
4. **Visual Orchestration**: React Flow allows users to visually define complex agent topologies that map directly to executable graphs.

**Sources**: [README.md:1-25](), [src/utils/analysts.py:25-192](), [app/backend/services/graph.py:36-129]()

---

# Page: Multi-Agent System

# Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/backend/models/events.py](app/backend/models/events.py)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/data/cache.py](src/data/cache.py)
- [src/data/models.py](src/data/models.py)
- [src/graph/state.py](src/graph/state.py)
- [src/tools/api.py](src/tools/api.py)
- [src/utils/analysts.py](src/utils/analysts.py)
- [src/utils/progress.py](src/utils/progress.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_api_rate_limiting.py](tests/test_api_rate_limiting.py)

</details>



## Purpose and Scope

This document provides a deep dive into the multi-agent architecture that powers the AI Hedge Fund system. It covers the `ANALYST_CONFIG` registry that serves as the central agent definition system, the `AgentState` data structure that enables agent collaboration, and the execution patterns that all agents follow. 

For details on individual agent implementations and their investment strategies, see **Analytical Agents (4.2)** and **Investment Philosophy Agents (4.3)**. For information on how agents are orchestrated and executed by the backend, see [Agent Graph Orchestration:3.3](). For frontend agent visualization, see [Node System & Components:5.2]().

---

## Architecture Overview

The AI Hedge Fund system employs a **multi-agent architecture** where specialized AI agents analyze stocks independently and generate trading signals that are aggregated into final portfolio decisions. This design enables:

- **Separation of concerns**: Each agent focuses on a specific analytical approach.
- **Parallel execution**: Agents can process tickers simultaneously within the LangGraph workflow.
- **Extensibility**: New agents can be added by updating the central registry without modifying orchestration logic.
- **Transparency**: Each agent's reasoning is tracked independently in the state.

The system currently supports 20 distinct agents across several categories:

| Category | Agents | Count |
|----------|--------|-------|
| **Investment Philosophy Agents** | Aswath Damodaran, Ben Graham, Bill Ackman, Cathie Wood, Charlie Munger, Michael Burry, Mohnish Pabrai, Nassim Taleb, Peter Lynch, Phil Fisher, Rakesh Jhunjhunwala, Stanley Druckenmiller, Warren Buffett | 13 |
| **Analytical Agents** | Valuation, Sentiment, Fundamentals, Technicals, Risk Manager, Portfolio Manager, News Sentiment, Growth Analyst | 8 |

**Sources:** [README.md:7-27](), [src/utils/analysts.py:25-169]()

---

## Agent Registry System

### ANALYST_CONFIG: Single Source of Truth

All agents in the system are registered in a central configuration dictionary called `ANALYST_CONFIG`, located in [src/utils/analysts.py:25-169](). This registry serves as the **single source of truth** for agent metadata and implementation references.

Title: Agent Registry and Implementation Mapping
```mermaid
graph TB
    subgraph "ANALYST_CONFIG Registry"
        Registry["ANALYST_CONFIG<br/>Dictionary"]
        
        subgraph "Agent Entry Structure"
            Key["Agent Key<br/>(e.g., 'warren_buffett')"]
            DisplayName["display_name:<br/>'Warren Buffett'"]
            Description["description:<br/>'The Oracle of Omaha'"]
            InvestingStyle["investing_style:<br/>Text description"]
            AgentFunc["agent_func:<br/>warren_buffett_agent"]
            Type["type: 'analyst'"]
            Order["order: int"]
        end
        
        Registry --> Key
        Key --> DisplayName
        Key --> Description
        Key --> InvestingStyle
        Key --> AgentFunc
        Key --> Type
        Key --> Order
    end
    
    subgraph "Agent Implementations"
        WarrenBuffett["warren_buffett_agent()<br/>in src/agents/warren_buffett.py"]
        BenGraham["ben_graham_agent()<br/>in src/agents/ben_graham.py"]
        Valuation["valuation_analyst_agent()<br/>in src/agents/valuation.py"]
        Sentiment["sentiment_analyst_agent()<br/>in src/agents/sentiment.py"]
        GrowthAnalyst["growth_analyst_agent()<br/>in src/agents/growth_agent.py"]
        NewsSentiment["news_sentiment_agent()<br/>in src/agents/news_sentiment.py"]
    end
    
    subgraph "Derived Utilities"
        GetAnalystNodes["get_analyst_nodes()<br/>Returns node mappings"]
        GetAgentsList["get_agents_list()<br/>Returns API responses"]
        AnalystOrder["ANALYST_ORDER<br/>Sorted list"]
    end
    
    AgentFunc --> WarrenBuffett
    AgentFunc --> BenGraham
    AgentFunc --> Valuation
    AgentFunc --> Sentiment
    AgentFunc --> GrowthAnalyst
    AgentFunc --> NewsSentiment
    
    Registry --> GetAnalystNodes
    Registry --> GetAgentsList
    Registry --> AnalystOrder
    
    GetAgentsList --> ApiEndpoint["/agents<br/>FastAPI Route"]
```

Each agent entry in `ANALYST_CONFIG` contains:

- **`display_name`**: Human-readable name shown in UI.
- **`description`**: Brief tagline describing the agent's approach.
- **`investing_style`**: Detailed description of the agent's investment philosophy used in LLM prompts.
- **`agent_func`**: Reference to the Python function implementing the agent logic.
- **`type`**: Classification (e.g., `"analyst"`).
- **`order`**: Integer defining the agent's position in sorted lists and UI menus.

**Example Registry Entry:**
[src/utils/analysts.py:146-153]()
```python
"growth_analyst": {
    "display_name": "Growth Analyst",
    "description": "Growth Specialist",
    "investing_style": "Analyzes growth trends and valuation to identify growth opportunities through growth analysis.",
    "agent_func": growth_analyst_agent,
    "type": "analyst",
    "order": 15,
}
```

**Sources:** [src/utils/analysts.py:24-169]()

---

### Registry Consumers

The `ANALYST_CONFIG` registry is consumed by multiple system components:

#### Backend Utilities

**`get_analyst_nodes()`** [src/utils/analysts.py:175-177]()
Returns a dictionary mapping agent keys to tuples of `(node_name, agent_func)`, used by the graph builder to construct LangGraph workflows.

**`get_agents_list()`** [src/utils/analysts.py:180-191]()
Returns a list of agent metadata dictionaries for API responses, sorted by the `order` field.

#### Frontend Integration

The frontend queries the `/agents` API endpoint to dynamically populate available agents in the UI. The response structure matches the output of `get_agents_list()`.

**TypeScript Interface:**
[app/frontend/src/data/agents.ts:3-9]()
```typescript
export interface Agent {
  key: string;
  display_name: string;
  description: string;
  investing_style: string;
  order: number;
}
```

**Sources:** [app/frontend/src/data/agents.ts:3-9](), [src/utils/analysts.py:180-191]()

---

## Agent State Management

### AgentState Structure

All agents receive and return an `AgentState` dictionary (defined in `src/graph/state.py`) that serves as the **shared memory** enabling agent collaboration. The state flows through the entire agent graph, with each agent reading inputs and writing outputs to specific keys.

Title: AgentState Data Flow and Keys
```mermaid
graph TB
    subgraph "AgentState Object"
        Messages["messages: List[BaseMessage]<br/>Conversation history"]
        Data["data: Dict"]
        Metadata["metadata: Dict"]
    end
    
    subgraph "data Dictionary Contents"
        Tickers["tickers: List[str]<br/>Stock symbols to analyze"]
        EndDate["end_date: str<br/>Analysis date"]
        StartDate["start_date: Optional[str]"]
        Portfolio["portfolio: Portfolio Object<br/>Cash, positions"]
        AnalystSignals["analyst_signals: Dict<br/>Keyed by agent_id"]
    end
    
    subgraph "metadata Dictionary Contents"
        ShowReasoning["show_reasoning: bool"]
        ModelConfig["model_config: Dict<br/>(extra fields allowed)"]
    end
    
    subgraph "analyst_signals Structure"
        AgentId["agent_id (e.g., 'warren_buffett_agent')"]
        TickerSignals["ticker: Dict"]
        Signal["signal: 'bullish'|'bearish'|'neutral'"]
        Confidence["confidence: float"]
        Reasoning["reasoning: str|Dict"]
    end
    
    Messages --> Data
    Messages --> Metadata
    
    Data --> Tickers
    Data --> EndDate
    Data --> StartDate
    Data --> Portfolio
    Data --> AnalystSignals
    
    Metadata --> ShowReasoning
    Metadata --> ModelConfig
    
    AnalystSignals --> AgentId
    AgentId --> TickerSignals
    TickerSignals --> Signal
    TickerSignals --> Confidence
    TickerSignals --> Reasoning
```

### State Models

The state is supported by Pydantic models defined in `src/data/models.py`:

- **`Portfolio`**: Tracks `total_cash` and a mapping of `ticker` to `Position` [src/data/models.py:147-150]().
- **`AnalystSignal`**: Standardizes the output of every agent including `signal`, `confidence`, and `reasoning` [src/data/models.py:152-157]().
- **`AgentStateData`**: The schema for the `data` key in the state [src/data/models.py:164-169]().

**Sources:** [src/data/models.py:141-175](), [src/graph/state.py:10-14]()

---

## Agent Types and Categories

### Investment Philosophy Agents

These agents emulate the investment approaches of famous investors. They typically perform research using multiple tools (financials, news, insider trades) and synthesize them using an LLM.

**Examples:**
- **Nassim Taleb Agent**: Focuses on tail risk, antifragility, and convexity. It calculates scores for fragility, skin in the game, and black swan signals [src/agents/nassim_taleb.py:32-168]().
- **Mohnish Pabrai Agent**: Evaluates stocks using a checklist for downside protection and "potential to double" [src/agents/mohnish_pabrai.py:19-127]().

### Analytical Agents

Analytical agents focus on specific data domains or system roles:
- **News Sentiment Agent**: Fetches company news via `get_company_news` [src/tools/api.py:236-267]() and uses an LLM to classify sentiment of recent headlines [src/agents/news_sentiment.py:25-164]().
- **Growth Analyst Agent**: Analyzes growth trends and historical financial metrics [src/utils/analysts.py:146-153]().
- **Portfolio Manager**: The final decision maker that aggregates all analyst signals into a trading decision [src/utils/analysts.py:161-168]().

**Sources:** [src/utils/analysts.py:25-169](), [src/agents/news_sentiment.py:25-164](), [src/agents/nassim_taleb.py:32-168]()

---

## Agent Execution Pattern

All agents follow a standardized execution pattern to ensure compatibility with the LangGraph orchestrator:

Title: Standard Agent Function Workflow
```mermaid
graph TB
    Start["Agent Entry<br/>(state, agent_id)"]
    
    Extract["Extract Inputs<br/>tickers = state['data']['tickers']<br/>end_date = state['data']['end_date']"]
    
    Loop["For each Ticker"]
    
    Progress["progress.update_status()<br/>'Fetching data'"]
    
    Tools["Invoke Tools<br/>get_financial_metrics()<br/>get_prices()<br/>get_insider_trades()"]
    
    Logic["Internal Logic<br/>(Calculations / Scoring)"]
    
    LLM["call_llm()<br/>Structured Output Generation"]
    
    Collect["Store in local dict<br/>ticker_results[ticker] = ..."]
    
    Finalize["Finalize Agent Output"]
    
    UpdateState["Update AgentState<br/>state['data']['analyst_signals'][agent_id] = ticker_results"]
    
    Message["Append HumanMessage<br/>to state['messages']"]
    
    End["Return updated state"]
    
    Start --> Extract
    Extract --> Loop
    Loop --> Progress
    Progress --> Tools
    Tools --> Logic
    Logic --> LLM
    LLM --> Collect
    Collect --> Loop
    Loop -->|Finished all tickers| Finalize
    Finalize --> UpdateState
    UpdateState --> Message
    Message --> End
```

### Progress Tracking and Streaming

Agents use a global `AgentProgress` utility to report their internal status. This data is streamed to the frontend via Server-Sent Events (SSE).

- **Update Status**: `progress.update_status(agent_id, ticker, "Analyzing...")` [src/utils/progress.py:44-64]().
- **SSE Mapping**: Status updates are converted to `ProgressUpdateEvent` objects [app/backend/models/events.py:22-30]() for streaming.
- **Rich Integration**: The progress utility also renders a live table to the console for CLI users [src/utils/progress.py:74-112]().

**Sources:** [src/utils/progress.py:12-117](), [app/backend/models/events.py:22-30](), [src/agents/news_sentiment.py:47-159]()

---

## Data Retrieval and Caching

Agents rely on a shared data layer in `src/tools/api.py` which interacts with the `financialdatasets.ai` API.

### Rate Limiting and Retries
The `_make_api_request` function implements linear backoff for `429 Rate Limited` responses, starting at 60 seconds [src/tools/api.py:29-60](). This is verified by comprehensive integration tests [tests/test_api_rate_limiting.py:7-80]().

### Caching Strategy
To minimize API costs and latency, the system uses an in-memory `Cache` [src/data/cache.py:1-63](). 
- **Keys**: Cache keys are composite strings, e.g., `{ticker}_{start_date}_{end_date}` [src/tools/api.py:66-69]().
- **Merging**: New data is merged with existing cached data while avoiding duplicates based on unique fields like `time` or `report_period` [src/data/cache.py:11-22]().

**Sources:** [src/tools/api.py:29-96](), [src/data/cache.py:1-71](), [tests/test_api_rate_limiting.py:7-80]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/README.md](app/backend/README.md)
- [app/backend/__init__.py](app/backend/__init__.py)
- [app/backend/main.py](app/backend/main.py)
- [app/backend/models/__init__.py](app/backend/models/__init__.py)
- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/__init__.py](app/backend/routes/__init__.py)
- [app/backend/routes/health.py](app/backend/routes/health.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/routes/language_models.py](app/backend/routes/language_models.py)
- [app/backend/routes/ollama.py](app/backend/routes/ollama.py)
- [app/backend/services/__init__.py](app/backend/services/__init__.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/backend/services/ollama_service.py](app/backend/services/ollama_service.py)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/llm/ollama_models.json](src/llm/ollama_models.json)
- [src/main.py](src/main.py)
- [src/utils/visualize.py](src/utils/visualize.py)

</details>



This document covers the core backend architecture of the AI Hedge Fund system, including the FastAPI web server, LangGraph agent orchestration, execution patterns, and the backtesting engine design.

## Overall System Design

The backend architecture follows a layered approach with clear separation between the web API layer, core execution engines, and data persistence. The system supports both interactive web-based execution through FastAPI and direct CLI execution through the main application module.

Title: Backend Component Relationships
```mermaid
graph TB
    subgraph "Web API Layer [app/backend/routes/]"
        FastAPIApp["FastAPI Application"]
        HedgeFundRouter["/hedge-fund Router"]
        StreamingEndpoints["SSE Streaming Endpoints"]
    end
    
    subgraph "Core Execution Engines"
        MainApp["run_graph()"]
        BacktestService["BacktestService"]
        LangGraphWorkflow["LangGraph StateGraph"]
        CreateGraph["create_graph()"]
    end
    
    subgraph "Agent Orchestration"
        AgentState["AgentState"]
        PortfolioManagerAgent["portfolio_management_agent()"]
        RiskManagerAgent["risk_management_agent()"]
        GraphCompilation["graph.compile()"]
    end
    
    subgraph "Services Layer [app/backend/services/]"
        OllamaService["OllamaService"]
        GraphService["graph.py"]
        PortfolioService["portfolio.py"]
        ApiKeyService["ApiKeyService"]
    end
    
    subgraph "Data Layer [app/backend/database/]"
        SQLiteDB["SQLAlchemy / SQLite"]
        ProgressTracker["src/utils/progress.py"]
        Models["models.py (ORM)"]
    end
    
    FastAPIApp --> HedgeFundRouter
    HedgeFundRouter --> StreamingEndpoints
    StreamingEndpoints --> MainApp
    StreamingEndpoints --> BacktestService
    
    MainApp --> CreateGraph
    CreateGraph --> LangGraphWorkflow
    
    LangGraphWorkflow --> AgentState
    LangGraphWorkflow --> PortfolioManagerAgent
    LangGraphWorkflow --> RiskManagerAgent
    CreateGraph --> GraphCompilation
    
    BacktestService --> GraphService
    HedgeFundRouter --> ApiKeyService
    StreamingEndpoints --> PortfolioService
    StreamingEndpoints --> OllamaService
    
    AgentState --> ProgressTracker
    HedgeFundRouter --> Models
    Models --> SQLiteDB
```
Sources: [app/backend/routes/hedge_fund.py:16-161](), [app/backend/services/graph.py:36-129](), [app/backend/main.py:1-30](), [app/backend/routes/__init__.py:1-24]()

## FastAPI Web Server Layer

The web server layer provides REST endpoints for hedge fund execution and backtesting. The application is initialized in `app/backend/main.py` [app/backend/main.py:15-15]() and includes sub-routers for health, storage, flows, and agent execution [app/backend/routes/__init__.py:12-23]().

### Core API Endpoints

| Endpoint | Method | Purpose | Response Type |
|----------|--------|---------|---------------|
| `/hedge-fund/run` | POST | Single hedge fund execution with agent signals | Streaming SSE |
| `/hedge-fund/backtest` | POST | Historical simulation over a date range | Streaming SSE |
| `/flows` | GET/POST | Manage React Flow configurations | JSON |
| `/ollama/status` | GET | Check local LLM availability | JSON |

The `HedgeFundRequest` and `BacktestRequest` schemas define the input parameters, including the visual graph structure (`graph_nodes`, `graph_edges`), model configurations, and portfolio settings [app/backend/models/schemas.py:61-142]().

### Streaming Response Architecture

Both execution endpoints use Server-Sent Events (SSE) to provide real-time updates. The `event_generator()` async function [app/backend/routes/hedge_fund.py:63-153]() coordinates between the execution engines and client updates.

Title: SSE Streaming Implementation
```mermaid
graph TB
    subgraph "Route: /hedge-fund/run"
        RunRoute["async def run()"]
        EventGen["async def event_generator()"]
    end
    
    subgraph "Progress System"
        ProgressQueue["asyncio.Queue()"]
        ProgressHandler["def progress_handler()"]
        Register["progress.register_handler()"]
    end
    
    subgraph "Execution Tasks"
        RunTask["asyncio.create_task(run_graph_async)"]
        DisconnectTask["asyncio.create_task(wait_for_disconnect)"]
    end
    
    subgraph "SSE Stream"
        Start["StartEvent()"]
        Update["ProgressUpdateEvent()"]
        Complete["CompleteEvent()"]
    end
    
    RunRoute --> EventGen
    EventGen --> Register
    Register --> ProgressHandler
    ProgressHandler --> ProgressQueue
    
    EventGen --> RunTask
    EventGen --> DisconnectTask
    
    EventGen --> Start
    ProgressQueue --> Update
    RunTask --> Complete
```
Sources: [app/backend/routes/hedge_fund.py:62-155](), [app/backend/models/events.py:1-40]()

The streaming architecture utilizes:
1. **Progress Handler Registration**: A callback is registered with the global `progress` tracker to capture agent updates [app/backend/routes/hedge_fund.py:75-75]().
2. **Queue-Based Collection**: Updates are pushed into an `asyncio.Queue` [app/backend/routes/hedge_fund.py:72-72]().
3. **Disconnect Detection**: A background task monitors for `http.disconnect` to cancel long-running agent chains [app/backend/routes/hedge_fund.py:52-60]().
4. **Typed Events**: Specific classes like `StartEvent`, `ProgressUpdateEvent`, and `CompleteEvent` format data into the `text/event-stream` format [app/backend/routes/hedge_fund.py:96-137]().

## Agent Graph Orchestration

The backend dynamically constructs a LangGraph `StateGraph` based on the node and edge definitions sent from the frontend visual editor.

### Graph Construction Logic

The `create_graph` function [app/backend/services/graph.py:36-129]() maps frontend node IDs to backend agent functions:
- **Analyst Nodes**: Identified via `extract_base_agent_key` [app/backend/services/graph.py:15-32]() and mapped to functions in `ANALYST_CONFIG` [app/backend/services/graph.py:42-42]().
- **Portfolio Manager**: Added as a central node [app/backend/services/graph.py:70-72]().
- **Risk Manager**: Automatically instantiated for every Portfolio Manager node using a shared suffix (e.g., `risk_management_agent_abc123`) to enforce risk constraints [app/backend/services/graph.py:74-81]().

Title: Visual-to-Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language / UI Space"
        UINode["React Flow Node: 'warren_buffett_a1b2c3'"]
        UIEdge["React Flow Edge: 'analyst' -> 'pm'"]
    end
    
    subgraph "Code Entity Space"
        BaseKey["extract_base_agent_key() -> 'warren_buffett'"]
        Config["ANALYST_CONFIG['warren_buffett']"]
        AgentFunc["create_agent_function(node_func, unique_id)"]
        StateGraph["StateGraph(AgentState)"]
    end
    
    UINode -- "ID Parsing" --> BaseKey
    BaseKey -- "Registry Lookup" --> Config
    Config -- "Node Injection" --> AgentFunc
    AgentFunc -- "add_node()" --> StateGraph
    UIEdge -- "add_edge()" --> StateGraph
```
Sources: [app/backend/services/graph.py:15-32](), [app/backend/services/graph.py:52-66](), [src/utils/analysts.py:11-14]()

### Execution Flow

The graph is invoked using `graph.invoke()` [app/backend/services/graph.py:156-171](), passing the initial `AgentState`. This state contains:
- `messages`: A list of `HumanMessage` and `AIMessage` objects [app/backend/services/graph.py:158-162]().
- `data`: A dictionary containing `tickers`, `portfolio` state, and `analyst_signals` [app/backend/services/graph.py:163-169]().

## Backtesting Engine Design

The `BacktestEngine` [src/backtesting/engine.py]() (invoked via `src/backtester.py` [src/backtester.py:6-7]()) implements a discrete-time simulation of the hedge fund's performance.

### Simulation Loop

The engine iterates through dates. For each day:
1. **Agent Invocation**: The `run_hedge_fund` workflow is executed to generate trading `decisions` based on historical data [src/main.py:46-89]().
2. **Trade Execution**: The engine simulates the execution of `buy`, `sell`, `short`, and `cover` orders based on the `PortfolioDecision` schema [src/agents/portfolio_manager.py:13-18]().
3. **Portfolio Update**: Positions and cash balances are adjusted based on simulated trade prices.
4. **Metrics Calculation**: `PerformanceMetrics` (Sharpe Ratio, Sortino Ratio, Max Drawdown) are calculated from the portfolio history [src/backtesting/types.py]().

### Position Management

The system maintains a detailed `portfolio` state [src/main.py:146-167](), tracking:
- **Long Positions**: Quantity and `long_cost_basis`.
- **Short Positions**: Quantity, `short_cost_basis`, and `short_margin_used`.
- **Exposure**: The `portfolio_management_agent` computes allowed actions based on `margin_requirement` and `margin_used` [src/agents/portfolio_manager.py:103-157]().

Sources: [src/backtester.py:13-67](), [src/main.py:146-167](), [src/agents/portfolio_manager.py:96-157]()

## Local LLM Integration (Ollama)

The `OllamaService` [app/backend/services/ollama_service.py:19-29]() manages the integration with local models. It provides methods to:
- **Status Monitoring**: Check if the Ollama server is running and which models are available [app/backend/services/ollama_service.py:34-51]().
- **Model Management**: Download or delete models from the local registry [app/backend/services/ollama_service.py:81-108]().
- **Progress Streaming**: Stream model download progress back to the frontend [app/backend/services/ollama_service.py:93-96]().

The backend uses a recommended list of models defined in `src/llm/ollama_models.json` [src/llm/ollama_models.json:1-57]() to filter available options for the user.

Sources: [app/backend/services/ollama_service.py:1-173](), [src/llm/ollama_models.json:1-57]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/frontend/package-lock.json](app/frontend/package-lock.json)
- [app/frontend/package.json](app/frontend/package.json)
- [app/frontend/pnpm-lock.yaml](app/frontend/pnpm-lock.yaml)
- [app/frontend/src/App.tsx](app/frontend/src/App.tsx)
- [app/frontend/src/components/Flow.tsx](app/frontend/src/components/Flow.tsx)
- [app/frontend/src/components/Layout.tsx](app/frontend/src/components/Layout.tsx)
- [app/frontend/src/components/custom-controls.tsx](app/frontend/src/components/custom-controls.tsx)
- [app/frontend/src/components/ui/accordion.tsx](app/frontend/src/components/ui/accordion.tsx)
- [app/frontend/src/components/ui/command.tsx](app/frontend/src/components/ui/command.tsx)
- [app/frontend/src/components/ui/sonner.tsx](app/frontend/src/components/ui/sonner.tsx)
- [app/frontend/src/components/ui/table.tsx](app/frontend/src/components/ui/table.tsx)
- [app/frontend/src/components/ui/tooltip.tsx](app/frontend/src/components/ui/tooltip.tsx)
- [app/frontend/src/data/multi-node-mappings.ts](app/frontend/src/data/multi-node-mappings.ts)
- [app/frontend/src/data/node-mappings.ts](app/frontend/src/data/node-mappings.ts)
- [app/frontend/src/data/sidebar-components.ts](app/frontend/src/data/sidebar-components.ts)
- [app/frontend/src/edges/index.ts](app/frontend/src/edges/index.ts)
- [app/frontend/src/index.css](app/frontend/src/index.css)
- [app/frontend/src/main.tsx](app/frontend/src/main.tsx)
- [app/frontend/src/nodes/components/json-output-dialog.tsx](app/frontend/src/nodes/components/json-output-dialog.tsx)
- [app/frontend/src/nodes/components/portfolio-manager-node.tsx](app/frontend/src/nodes/components/portfolio-manager-node.tsx)
- [app/frontend/src/nodes/index.ts](app/frontend/src/nodes/index.ts)
- [app/frontend/src/nodes/types.ts](app/frontend/src/nodes/types.ts)
- [app/frontend/tailwind.config.ts](app/frontend/tailwind.config.ts)

</details>



## Purpose and Scope

This document describes the frontend architecture of the AI Hedge Fund system, a React + TypeScript application that provides a visual flow editor for designing and executing multi-agent trading strategies. The frontend is built on React Flow and implements a multi-layered state management system with real-time SSE streaming capabilities.

For information about backend components and API endpoints, see [Backend Architecture](2.2). For details on data flow and SSE streaming protocol, see [Data Flow & Communication](2.4). For specifics on individual UI components and user interactions, see [Frontend Application](5).

---

## Technology Stack

The frontend is built on the following core technologies:

| Technology | Purpose | Key Files |
|------------|---------|-----------|
| **React 18** | UI framework | [app/frontend/package.json:28-29]() |
| **TypeScript** | Type safety | [app/frontend/package.json:52]() |
| **React Flow** | Visual graph editor | [app/frontend/src/components/Flow.tsx:1-14]() |
| **Next.js Themes** | Theme management | [app/frontend/src/components/Flow.tsx:15]() |
| **TailwindCSS** | Styling system | [app/frontend/src/index.css:1-3]() |
| **Shadcn/ui** | Component library | [app/frontend/package.json:32]() |
| **Vite** | Build tool | [app/frontend/package.json:53]() |

Sources: [app/frontend/package.json:11-54](), [app/frontend/src/components/Flow.tsx:1-38]()

---

## Application Structure

### High-Level Component Hierarchy

The application entry point is `main.tsx`, which wraps the `App` in necessary providers including `ThemeProvider` and `NodeProvider`.

Title: Frontend Component Hierarchy
```mermaid
graph TB
    Main["main.tsx<br/>Entry Point"]
    App["App.tsx<br/>Root Component"]
    Layout["Layout Component<br/>app/frontend/src/components/Layout.tsx"]
    
    subgraph "Layout Providers"
        SidebarProvider["SidebarProvider"]
        ReactFlowProvider["ReactFlowProvider"]
        FlowProvider["FlowProvider"]
        TabsProvider["TabsProvider"]
        LayoutProvider["LayoutProvider"]
    end
    
    subgraph "Layout Components"
        TopBar["TopBar<br/>VSCode-style menu"]
        TabBar["TabBar<br/>Multi-flow tabs"]
        LeftSidebar["LeftSidebar<br/>Component library"]
        RightSidebar["RightSidebar<br/>Properties panel"]
        BottomPanel["BottomPanel<br/>Terminal/console"]
        TabContent["TabContent<br/>Flow editor area"]
    end
    
    subgraph "Flow Editor"
        Flow["Flow Component<br/>ReactFlow canvas"]
        nodeTypes["nodeTypes registry"]
        edgeTypes["edgeTypes registry"]
    end
    
    Main --> App
    App --> Layout
    Layout --> SidebarProvider
    SidebarProvider --> ReactFlowProvider
    ReactFlowProvider --> FlowProvider
    FlowProvider --> TabsProvider
    TabsProvider --> LayoutProvider
    
    LayoutProvider --> TopBar
    LayoutProvider --> TabBar
    LayoutProvider --> LeftSidebar
    LayoutProvider --> RightSidebar
    LayoutProvider --> BottomPanel
    LayoutProvider --> TabContent
    
    TabContent --> Flow
    Flow --> nodeTypes
    Flow --> edgeTypes
```

Sources: [app/frontend/src/main.tsx:1-18](), [app/frontend/src/components/Layout.tsx:187-201](), [app/frontend/src/components/Flow.tsx:25-27]()

### Layout System Architecture

The `Layout` component implements a VSCode-inspired interface with collapsible panels and absolute positioning to prevent layout shifts during transitions.

Title: Layout State and Positioning
```mermaid
graph LR
    subgraph "LayoutContent Logic"
        State["Component State<br/>isLeftCollapsed<br/>isRightCollapsed<br/>leftSidebarWidth<br/>rightSidebarWidth<br/>bottomPanelHeight"]
        
        Shortcuts["useLayoutKeyboardShortcuts<br/>Cmd+B: Left Sidebar<br/>Cmd+I: Right Sidebar<br/>Cmd+J: Bottom Panel"]
        
        Storage["SidebarStorageService<br/>Persistence of panel states"]
    end
    
    subgraph "Dynamic Layout"
        SidebarStyle["getSidebarBasedStyle()<br/>Calculates left/right offsets"]
        MainStyle["Main Content Area<br/>Calculates top/bottom/left/right"]
    end
    
    State --> Shortcuts
    State --> Storage
    State --> SidebarStyle
    SidebarStyle --> MainStyle
```

**Key Implementation Details:**

- **Provider Nesting:** The application uses a deep provider stack to ensure all components have access to flow, tab, and layout state [app/frontend/src/components/Layout.tsx:187-201]().
- **Dynamic Resizing:** Sidebars and the bottom panel track their widths/heights to dynamically adjust the central workspace [app/frontend/src/components/Layout.tsx:34-36]().
- **Keyboard Integration:** `useLayoutKeyboardShortcuts` maps standard IDE shortcuts to UI actions like toggling sidebars or fitting the flow view [app/frontend/src/components/Layout.tsx:44-53]().

Sources: [app/frontend/src/components/Layout.tsx:18-181]()

---

## Visual Flow Editor

### React Flow Integration

The `Flow` component is the core of the visual editor, managing the canvas, node/edge state, and auto-save logic.

Title: Flow Component Implementation
```mermaid
graph TB
    FlowComp["Flow.tsx"]
    
    subgraph "State Hooks"
        useNodesState["useNodesState<AppNode>"]
        useEdgesState["useEdgesState<Edge>"]
        useFlowHistory["useFlowHistory<br/>Undo/Redo"]
    end
    
    subgraph "Persistence"
        AutoSave["autoSave()<br/>Debounced 1s"]
        EnhancedActions["saveCurrentFlowWithCompleteState()"]
    end
    
    subgraph "Event Handlers"
        handleNodesChange["handleNodesChange<br/>Triggers auto-save on add/remove/position"]
        handleEdgesChange["handleEdgesChange<br/>Triggers auto-save on remove"]
    end
    
    FlowComp --> useNodesState
    FlowComp --> useEdgesState
    FlowComp --> useFlowHistory
    FlowComp --> AutoSave
    AutoSave --> EnhancedActions
    FlowComp --> handleNodesChange
    FlowComp --> handleEdgesChange
```

**Auto-Save Mechanism:**
The editor implements a debounced auto-save that captures the `currentFlowId` at the time of change [app/frontend/src/components/Flow.tsx:61-89](). This prevents "cross-flow saving" where changes in one tab might accidentally overwrite a different flow if the user switches tabs rapidly [app/frontend/src/components/Flow.tsx:78-80]().

**History Management:**
Undo and redo operations are managed via `useFlowHistory`, which maintains a separate snapshot stack for each `currentFlowId` [app/frontend/src/components/Flow.tsx:55]().

Sources: [app/frontend/src/components/Flow.tsx:40-143]()

### Node System & Dynamic Mapping

The system dynamically generates node definitions from backend agent configurations.

Title: Node Mapping Logic
```mermaid
graph LR
    subgraph "Code Entity Space"
        getAgents["getAgents()"]
        getNodeTypeDefinitions["getNodeTypeDefinitions()"]
        baseNodeTypeDefinitions["baseNodeTypeDefinitions"]
        AgentNode["AgentNode component"]
    end

    subgraph "Mapping Process"
        Fetch["Fetch Agent Registry"]
        Merge["Merge Base + Agent Nodes"]
        Create["createNode() factory"]
    end

    getAgents --> Fetch
    Fetch --> Merge
    baseNodeTypeDefinitions --> Merge
    Merge --> Create
    Create --> AgentNode
```

- **Dynamic Agents:** The frontend calls `getAgents()` to fetch the available analysts and investment philosophy agents [app/frontend/src/data/node-mappings.ts:90]().
- **Node Factories:** `getNodeTypeDefinitions` creates node factory functions that generate unique IDs using `generateUniqueIdSuffix()` [app/frontend/src/data/node-mappings.ts:13-21](), [app/frontend/src/data/node-mappings.ts:85-116]().
- **Swarms:** The system supports "Swarms" which are multi-node templates defined in `multi-node-mappings.ts` (e.g., "Value Investors" which spawns Graham, Munger, and Buffett nodes) [app/frontend/src/data/multi-node-mappings.ts:14-73]().

Sources: [app/frontend/src/data/node-mappings.ts:1-121](), [app/frontend/src/data/multi-node-mappings.ts:1-81]()

---

## Styling and Theme System

The application uses a sophisticated TailwindCSS configuration integrated with CSS variables for light and dark mode support.

| Feature | Implementation | Source |
|---------|----------------|--------|
| **Base Colors** | HSL variables in `:root` and `.dark` | [app/frontend/src/index.css:6-144]() |
| **Node Borders** | Custom variables for hover/selected states | [app/frontend/src/index.css:24-26]() |
| **Tab Styling** | VSCode-specific tab colors | [app/frontend/src/index.css:55-65]() |
| **Custom Fonts** | Geist and Geist Mono webfonts | [app/frontend/src/index.css:209-221]() |

### Theme Variable Mapping

Title: Theme Variable Mapping
```mermaid
graph LR
    subgraph "Natural Language"
        Light["Light Mode"]
        Dark["Dark Mode"]
    end
    
    subgraph "Code Entity Space (index.css)"
        Root[":root"]
        DarkClass[".dark"]
        
        Bg["--background"]
        Fg["--foreground"]
        NodeBg["--node-bg"]
        NodeBorder["--node-border"]
    end
    
    Light --> Root
    Dark --> DarkClass
    
    Root --> Bg
    Root --> Fg
    DarkClass --> NodeBg
    DarkClass --> NodeBorder
```

Sources: [app/frontend/src/index.css:1-200]()

---

## Component Hierarchy & UI Library

The UI is built using a combination of custom components and Radix UI primitives (via Shadcn/ui).

- **Radix UI Primitives:** Used for accessible UI components like Accordion, Checkbox, Dialog, Popover, and Tabs [app/frontend/package.json:12-20]().
- **Notifications:** Managed via `sonner` for toast messages (e.g., "Flow saved!") [app/frontend/package.json:33]().
- **Portfolio Manager Node:** A specialized node component (`PortfolioManagerNode.tsx`) that integrates `ModelSelector` for per-node LLM configuration and provides an `InvestmentReportDialog` for viewing results [app/frontend/src/nodes/components/portfolio-manager-node.tsx:7-160]().

Sources: [app/frontend/package.json:11-35](), [app/frontend/src/nodes/components/portfolio-manager-node.tsx:1-160](), [app/frontend/src/nodes/index.ts:52-59]()

---

# Page: Data Flow & Communication

# Data Flow & Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/contexts/node-context.tsx](app/frontend/src/contexts/node-context.tsx)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/nodes/components/agent-output-dialog.tsx](app/frontend/src/nodes/components/agent-output-dialog.tsx)
- [app/frontend/src/services/api.ts](app/frontend/src/services/api.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [app/frontend/src/utils/date-utils.ts](app/frontend/src/utils/date-utils.ts)
- [app/frontend/src/utils/text-utils.ts](app/frontend/src/utils/text-utils.ts)

</details>



This page covers the full request/response cycle for running the hedge fund analysis in the web application: how the frontend builds and submits a request, how the backend executes the agent graph and streams incremental progress, and how the results propagate back to the UI via `NodeContext`. It covers both the live analysis path (`/hedge-fund/run`) and the backtest path (`/hedge-fund/backtest`).

For architectural context on the backend routes, see [Backend Architecture](2.2). For the React frontend component structure that consumes this data, see [Frontend Architecture](2.3). For the LangGraph agent pipeline that produces the signals, see [Agent Graph Orchestration](3.3).

---

## Overview

All web-mode execution follows a single communication pattern:

1. The frontend submits a JSON `POST` request.
2. The backend responds immediately with a `text/event-stream` (`StreamingResponse`).
3. The backend sends named SSE events as the agent graph progresses.
4. The frontend parses each event and updates `NodeContext`, which drives UI re-renders.

There is no polling. The connection is held open until the backend sends a `complete` or `error` event, or until the frontend aborts it.

---

## Request Construction

**Diagram: HedgeFundRequest construction from flow state**

```mermaid
flowchart TD
    A["PortfolioStartNode / StockAnalyzerNode\n(user clicks Play)"]
    B["useFlowConnection.runFlow(params)\nor runBacktest(params)"]
    C["HedgeFundRequest / BacktestRequest\n(app/frontend/src/services/types.ts)"]
    D["flowConnectionManager.setConnection\n(state: connecting)"]
    E["api.runHedgeFund(params, nodeContext, flowId)\nor backtestApi.runBacktest(...)"]
    F["fetch POST /hedge-fund/run\nor /hedge-fund/backtest"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Sources: [app/frontend/src/hooks/use-flow-connection.ts:115-148](), [app/frontend/src/services/api.ts:87-116](), [app/frontend/src/services/types.ts:37-58]()

The `HedgeFundRequest` type carries the full execution specification:

| Field | Type | Description |
|---|---|---|
| `tickers` | `string[]` | Stock tickers to analyze |
| `graph_nodes` | `GraphNode[]` | All ReactFlow nodes in the canvas |
| `graph_edges` | `GraphEdge[]` | All ReactFlow edges in the canvas |
| `agent_models` | `AgentModelConfig[]` | Per-agent model overrides |
| `model_name` | `string` | Global default model name |
| `model_provider` | `ModelProvider` | Global default provider |
| `start_date` / `end_date` | `string` | Date range for analysis |
| `initial_cash` | `number` | Starting portfolio cash |
| `margin_requirement` | `number` | Margin requirement ratio for short positions |
| `portfolio_positions` | `PortfolioPosition[]` | Existing positions |

Sources: [app/frontend/src/services/types.ts:36-52]()

`BacktestRequest` extends `BaseHedgeFundRequest` with a required `start_date`/`end_date` and `initial_capital` field, and is sent to `/hedge-fund/backtest`.

Sources: [app/frontend/src/services/types.ts:54-58]()

---

## SSE Transport Layer

Both endpoints return a `StreamingResponse` with `media_type="text/event-stream"`. The backend uses an `async def event_generator()` generator function that `yield`s formatted SSE strings.

**Diagram: Backend SSE event_generator lifecycle**

```mermaid
sequenceDiagram
    participant FE as "Frontend\n(api.ts / backtest-api.ts)"
    participant RT as "POST /hedge-fund/run\n(hedge_fund.py)"
    participant GR as "run_graph_async\n(services/graph.py)"
    participant PR as "progress tracker\n(src/utils/progress.py)"

    FE->>RT: "POST with HedgeFundRequest body"
    RT->>RT: "create_graph() + compile()"
    RT->>GR: "asyncio.create_task(run_graph_async(...))"
    RT->>FE: "event: start\ndata: {}"
    GR->>PR: "progress.update_status(...)"
    PR->>RT: "progress_handler callback"
    RT->>FE: "event: progress\ndata: {agent, ticker, status, analysis, timestamp}"
    Note over GR,RT: "... more progress events ..."
    GR-->>RT: "result (AgentState)"
    RT->>FE: "event: complete\ndata: {decisions, analyst_signals, current_prices}"
```

Sources: [app/backend/routes/hedge_fund.py:63-155]()

### SSE Event Types

Each event is formatted as two lines followed by a blank line:

```
event: <type>
data: <json-object>

```

The four event types emitted by `event_generator` are defined in `app/backend/models/events.py`:

| Event class | `event:` string | Key payload fields |
|---|---|---|
| `StartEvent` | `start` | _(none)_ |
| `ProgressUpdateEvent` | `progress` | `agent`, `ticker`, `status`, `analysis`, `timestamp` |
| `CompleteEvent` | `complete` | `data.decisions`, `data.analyst_signals`, `data.current_prices` (or `data.performance_metrics`, `data.final_portfolio` for backtests) |
| `ErrorEvent` | `error` | `message` |

Sources: [app/backend/routes/hedge_fund.py:96](), [app/backend/routes/hedge_fund.py:130-137]()

The `progress` handler is registered with a global `progress` tracker and fires once per agent-ticker pair as the LangGraph pipeline runs. The `event_generator` polls an `asyncio.Queue` for these events with a 1-second timeout to avoid blocking.

Sources: [app/backend/routes/hedge_fund.py:70-116]()

---

## Frontend Stream Consumption

`api.runHedgeFund` and `backtestApi.runBacktest` do not use the `EventSource` browser API (which only supports `GET`). Instead, they use `fetch` with a `ReadableStream` reader.

**Diagram: Frontend stream parsing pipeline**

```mermaid
flowchart LR
    A["fetch response.body.getReader()"]
    B["decoder.decode(chunk)"]
    C["buffer += chunk\nbuffer.split('\\n\\n')"]
    D["eventTypeMatch = /^event: (.+)$/m\ndataMatch = /^data: (.+)$/m"]
    E{"eventType?"}
    F["'start'\nnodeContext.resetAllNodes(flowId)"]
    G["'progress'\nnodeContext.updateAgentNode(flowId, uniqueNodeId, {...})"]
    H["'complete'\nnodeContext.setOutputNodeData(flowId, data)\nnodeContext.updateAgentNodes(flowId, agentIds, 'COMPLETE')"]
    I["'error'\nnodeContext.updateAgentNodes(flowId, agentIds, 'ERROR')"]

    A --> B --> C --> D --> E
    E --> F
    E --> G
    E --> H
    E --> I
```

Sources: [app/frontend/src/services/api.ts:122-246]()

The agent name in each `progress` event is the Python function name (e.g. `warren_buffett_agent`). The frontend strips the `_agent` suffix and uses `extractBaseAgentKey` to match it against the ReactFlow node IDs in `params.graph_nodes`:

```typescript
// app/frontend/src/services/api.ts:177-182
const baseAgentKey = eventData.agent.replace('_agent', '');
const uniqueNodeId = getAgentIds().find(id =>
  extractBaseAgentKey(id) === baseAgentKey
) || baseAgentKey;
```

This mapping tolerates the fact that a ReactFlow node ID is typically a UUID-suffixed version of the agent base name (e.g., `warren_buffett_2a3b4c5d` maps to base key `warren_buffett`).

Sources: [app/frontend/src/services/api.ts:177-182](), [app/backend/services/graph.py:15-32]()

---

## NodeContext State Updates

`NodeContext` (`app/frontend/src/contexts/node-context.tsx`) is the single source of truth for all per-node runtime state. It stores data in maps keyed by composite strings of the form `"flowId:nodeId"`, enabling full isolation between simultaneously open flow tabs.

**Diagram: NodeContext storage and update flow**

```mermaid
flowchart TD
    subgraph NodeProvider["NodeProvider (node-context.tsx)"]
        ND["agentNodeData<br/>Record&lt;compositeKey, AgentNodeData&gt;"]
        OD["outputNodeData<br/>Record&lt;flowId, OutputNodeData&gt;"]
        AM["agentModels<br/>Record&lt;compositeKey, LanguageModel&gt;"]
    end

    UA["updateAgentNode(flowId, nodeId, data)"]
    UAS["updateAgentNodes(flowId, nodeIds[], status)"]
    SOD["setOutputNodeData(flowId, data)"]
    RAN["resetAllNodes(flowId)"]
    CK["createCompositeKey(flowId, nodeId)<br/>returns 'flowId:nodeId'"]

    UA --> CK
    CK --> ND
    UAS --> ND
    SOD --> OD
    RAN --> ND
    RAN --> OD

    ND --> GAN["getAgentNodeDataForFlow(flowId)<br/>filters by flowId prefix"]
    OD --> GOD["getOutputNodeDataForFlow(flowId)<br/>returns outputNodeData[flowId]"]
```

Sources: [app/frontend/src/contexts/node-context.tsx:59-61](), [app/frontend/src/contexts/node-context.tsx:98-163](), [app/frontend/src/contexts/node-context.tsx:371-399]()

### AgentNodeData Fields

| Field | Type | Set by |
|---|---|---|
| `status` | `NodeStatus` | `progress` → `'IN_PROGRESS'` or `'COMPLETE'`; `complete` → `'COMPLETE'`; `error` → `'ERROR'` |
| `ticker` | `string \| null` | `progress` event `eventData.ticker` |
| `message` | `string` | `progress` event `eventData.status` string |
| `analysis` | `string \| null` | `progress` event `eventData.analysis` |
| `timestamp` | `string` | `progress` event `eventData.timestamp` |
| `messages` | `MessageItem[]` | Accumulated history; new entry added if `message + timestamp + ticker` is unique |
| `lastUpdated` | `number` | Timestamp of last update |
| `backtestResults` | `any[]` | Backtest mode only; per-day results accumulated in frontend |

Sources: [app/frontend/src/contexts/node-context.tsx:14-24](), [app/frontend/src/contexts/node-context.tsx:121-149]()

`NodeStatus` transitions follow a simple state machine:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> IN_PROGRESS : "start event / resetAllNodes"
    IN_PROGRESS --> COMPLETE : "progress(Done) or complete event"
    IN_PROGRESS --> ERROR : "error event"
    COMPLETE --> IDLE : "resetAllNodes"
    ERROR --> IDLE : "resetAllNodes"
```

Sources: [app/frontend/src/contexts/node-context.tsx:4](), [app/frontend/src/services/api.ts:164-237]()

---

## FlowConnectionManager

`flowConnectionManager` is a module-level singleton exported from `app/frontend/src/hooks/use-flow-connection.ts`. It tracks the connection lifecycle for each flow independently, enabling multiple flows to be open in tabs without interference.

**Diagram: FlowConnectionManager and useFlowConnection**

```mermaid
flowchart TD
    FCM["flowConnectionManager\n(FlowConnectionManager singleton)\nconnections: Map<flowId, FlowConnectionInfo>"]
    UFC["useFlowConnection(flowId)\nhook"]
    UF["runFlow(params)"]
    UB["runBacktest(params)"]
    SF["stopFlow()"]

    UFC --> FCM
    UF --> |"setConnection(flowId, {state: 'connecting'})"| FCM
    UF --> |"api.runHedgeFund → abortFn"| FCM
    UF --> |"setConnection(flowId, {state: 'connected', abortController})"| FCM
    UB --> |"backtestApi.runBacktest → abortFn"| FCM
    SF --> |"abortController() + setConnection(idle)"| FCM
    FCM --> |"notifyListeners()"| UFC
    UFC --> |"forceUpdate"| RE["React re-render"]
```

Sources: [app/frontend/src/hooks/use-flow-connection.ts:19-73](), [app/frontend/src/hooks/use-flow-connection.ts:115-211]()

`FlowConnectionState` values:

| State | Meaning |
|---|---|
| `idle` | No active connection |
| `connecting` | `fetch` initiated, awaiting first byte |
| `connected` | Stream open, events flowing |
| `completed` | `complete` event received |
| `error` | An error event or network failure occurred |

Sources: [app/frontend/src/hooks/use-flow-connection.ts:8]()

The `canRun` boolean derived in `useFlowConnection` prevents a flow from being started if one is already `connecting`, `connected`, or has `IN_PROGRESS` nodes:

Sources: [app/frontend/src/hooks/use-flow-connection.ts:106-112]()

---

## Backtest Path Differences

The backtest path (`backtestApi.runBacktest` → `POST /hedge-fund/backtest`) is structurally identical to the live run path, but with differences in how `progress` events are used:

1. **Per-day results** are sent as `progress` events with `agent: "backtest"` and the serialized `BacktestDayResult` JSON in the `analysis` field. The frontend accumulates these in a local `backtestResults` array (capped at 50 entries) and writes them to `AgentNodeData.backtestResults`.
2. **Agent progress during backtest** also flows through `progress` events with individual agent names, allowing the UI to show which agents are analyzing on each backtest day.
3. **Final `complete` event** payload uses `performance_metrics`, `final_portfolio`, and `total_days` rather than `decisions` and `analyst_signals`.

Sources: [app/frontend/src/services/backtest-api.ts:88-193](), [app/backend/routes/hedge_fund.py:304-313]()

---

## Disconnect Handling

The backend monitors for client disconnection via a parallel `asyncio.Task` called `wait_for_disconnect`:

Sources: [app/backend/routes/hedge_fund.py:52-60](), [app/backend/routes/hedge_fund.py:93-108]()

If the client disconnects, `run_task` (the graph execution) is cancelled immediately. This prevents orphaned LLM API calls and financial data fetches from continuing to run after the user has navigated away.

On the frontend side, `stopFlow()` in `useFlowConnection` calls the stored `abortController` function. This triggers an abort signal in `fetch`. The connection state is set back to `idle` and node statuses are reset to `IDLE` via `resetNodeStatuses(flowId)` (while preserving message history and backtest results).

Sources: [app/frontend/src/hooks/use-flow-connection.ts:187-211](), [app/frontend/src/contexts/node-context.tsx:267-305](), [app/frontend/src/services/api.ts:105-116]()

---

## End-to-End Summary

**Diagram: Complete data flow from user action to UI update**

```mermaid
sequenceDiagram
    participant UI as "PortfolioStartNode\n(React component)"
    participant UFC as "useFlowConnection\nhook"
    participant FCM as "flowConnectionManager\n(singleton)"
    participant API as "api.runHedgeFund\n(api.ts)"
    participant BE as "POST /hedge-fund/run\n(hedge_fund.py)"
    participant NC as "NodeContext\n(node-context.tsx)"

    UI->>UFC: "runFlow(HedgeFundRequest)"
    UFC->>FCM: "setConnection(connecting)"
    UFC->>API: "api.runHedgeFund(params, nodeContext, flowId)"
    API->>BE: "POST /hedge-fund/run (JSON body)"
    BE-->>API: "event: start"
    API->>NC: "resetAllNodes(flowId)"
    BE-->>API: "event: progress {agent, ticker, status, analysis}"
    API->>NC: "updateAgentNode(flowId, nodeId, {status: IN_PROGRESS, ...})"
    Note over UI,NC: "React re-renders agent node with spinner"
    BE-->>API: "event: progress {status: Done}"
    API->>NC: "updateAgentNode(flowId, nodeId, {status: COMPLETE})"
    BE-->>API: "event: complete {decisions, analyst_signals}"
    API->>NC: "setOutputNodeData(flowId, data)"
    API->>NC: "updateAgentNodes(flowId, allIds, COMPLETE)"
    API->>FCM: "setConnection(completed)"
    FCM->>UFC: "notifyListeners()"
    UFC->>UI: "forceUpdate → re-render"
```

Sources: [app/frontend/src/hooks/use-flow-connection.ts:115-148](), [app/frontend/src/services/api.ts:87-246](), [app/backend/routes/hedge_fund.py:63-155](), [app/frontend/src/contexts/node-context.tsx:98-162]()

---

# Page: Backend Components

# Backend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/README.md](app/backend/README.md)
- [app/backend/__init__.py](app/backend/__init__.py)
- [app/backend/models/__init__.py](app/backend/models/__init__.py)
- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/health.py](app/backend/routes/health.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/services/__init__.py](app/backend/services/__init__.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/main.py](src/main.py)
- [src/utils/visualize.py](src/utils/visualize.py)

</details>



This page provides an overview of the backend Python modules and their responsibilities. The backend is organized into four main subsystems: the CLI interface for terminal-based execution, the backtesting engine for historical simulations, the LangGraph orchestration layer that coordinates multi-agent workflows, and the FastAPI endpoints that serve the web frontend.

Detailed documentation for each subsystem:
- **[Main Application & CLI](#3.1)** — Document the `main.py` entrypoint, CLI interface, and `run_hedge_fund` workflow orchestration.
- **[Backtesting Engine](#3.2)** — Explain the modular `BacktestEngine` implementation in `src/backtesting/`, daily iteration logic, trade execution, performance metrics calculation (Sharpe, Sortino, max drawdown), and benchmark comparison.
- **[Agent Graph Orchestration](#3.3)** — Detail how LangGraph workflows are compiled from `graph_nodes`/`edges`, execution order, and `StateGraph` patterns.
- **[API Endpoints](#3.4)** — Document FastAPI routes (`/hedge-fund/run`, `/backtest`, `/agents`), request schemas, SSE response streaming, and supporting routes (flows, storage, API keys).

For the individual AI agents that execute analysis, see **[AI Agents](#4)**. For the broader backend architecture including database and API structure, see **[Backend Architecture](#2.2)**.

---

## Architecture Overview

The backend is structured around two execution modes: **CLI execution** for local testing and **API execution** for the web frontend. Both modes share core orchestration and agent logic but differ in their entry points and state management.

**Diagram: Backend Module Organization**

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_MAIN["main.py<br/>run_hedge_fund()"]
        CLI_BT["backtester.py<br/>run_backtest()"]
        API_RUN["POST /hedge-fund/run<br/>routes/hedge_fund.py"]
        API_BT["POST /hedge-fund/backtest<br/>routes/hedge_fund.py"]
    end

    subgraph "Orchestration Layer"
        CW["create_workflow()<br/>main.py:100-130"]
        CG["create_graph()<br/>services/graph.py"]
        RGA["run_graph_async()<br/>services/graph.py"]
        PM["portfolio_management_agent<br/>agents/portfolio_manager.py"]
        RM["risk_management_agent<br/>agents/risk_manager.py"]
    end

    subgraph "Backtesting"
        BE["BacktestEngine<br/>backtesting/engine.py"]
        BS["BacktestService<br/>services/backtest_service.py"]
    end

    subgraph "Agent System"
        ACFG["ANALYST_CONFIG<br/>utils/analysts.py"]
        AGENTS["AI Agent Functions<br/>agents/*.py"]
    end

    CLI_MAIN --> CW
    CLI_BT --> BE
    BE --> CLI_MAIN
    
    API_RUN --> CG
    API_RUN --> RGA
    API_BT --> BS
    BS --> RGA

    CW --> PM
    CW --> RM
    CG --> PM
    CG --> RM
    
    PM --> AGENTS
    RM --> AGENTS
    ACFG --> AGENTS
    
    RGA --> PM
    RGA --> RM
```

Sources: [src/main.py:46-130](), [src/backtester.py:13-63](), [app/backend/routes/hedge_fund.py:18-161](), [app/backend/services/graph.py:36-129]()

---

## Module Responsibilities

### CLI Entry Points (Page 3.1)

The CLI interface provides terminal-based execution for development and testing. Two main entry points exist:

**`src/main.py`** - Single-run execution

| Function | Line Range | Purpose |
|---|---|---|
| `run_hedge_fund()` | [src/main.py:46-92]() | Orchestrates workflow compilation and execution |
| `create_workflow()` | [src/main.py:100-130]() | Builds `StateGraph` from analyst selection |
| `parse_hedge_fund_response()` | [src/main.py:30-42]() | Parses portfolio manager JSON output |

**`src/backtester.py`** - Historical backtesting

Wraps `BacktestEngine` with CLI-specific error handling and progress display. Delegates core backtesting logic to the engine while providing graceful `KeyboardInterrupt` handling for long-running simulations [src/backtester.py:13-40]().

For detailed CLI usage, argument parsing, and workflow construction, see **[Main Application & CLI](#3.1)**.

Sources: [src/main.py:1-180](), [src/backtester.py:1-67]()

---

### Graph Orchestration (Page 3.3)

The system uses LangGraph's `StateGraph` to coordinate multi-agent workflows. Two graph construction paths exist:

**Diagram: Graph Construction Paths**

```mermaid
flowchart TB
    subgraph "CLI Construction"
        CLI_INPUT["selected_analysts<br/>list of str keys"]
        CW["create_workflow()<br/>main.py:100-130"]
        GET_NODES["get_analyst_nodes()<br/>utils/analysts.py"]
    end

    subgraph "API Construction"
        API_INPUT["graph_nodes, graph_edges<br/>from React Flow"]
        CG["create_graph()<br/>services/graph.py"]
        LOOKUP["ANALYST_CONFIG lookup<br/>by agent_id"]
    end

    subgraph "Execution"
        SG["StateGraph[AgentState]<br/>LangGraph workflow"]
        COMPILE[".compile()"]
        INVOKE[".invoke() or<br/>run_graph_async()"]
    end

    CLI_INPUT --> CW
    CW --> GET_NODES
    GET_NODES --> SG

    API_INPUT --> CG
    CG --> LOOKUP
    LOOKUP --> SG

    SG --> COMPILE
    COMPILE --> INVOKE
```

| Construction Function | Input Format | Use Case |
|---|---|---|
| `create_workflow()` | List of analyst key strings | CLI execution with simple selection [src/main.py:100-130]() |
| `create_graph()` | ReactFlow `GraphNode` and `GraphEdge` objects | Web UI with visual topology [app/backend/services/graph.py:36-129]() |

Both paths produce identical `StateGraph` structures using `AgentState` [src/graph/state.py:1-20](). The graph always includes `risk_management_agent` and `portfolio_manager` as terminal nodes. Execution occurs via synchronous `.invoke()` (CLI) [src/main.py:64-84]() or `run_graph_async()` (API) [app/backend/services/graph.py:132-138]().

For details on graph compilation, node ordering, and StateGraph patterns, see **[Agent Graph Orchestration](#3.3)**.

Sources: [src/main.py:100-130](), [app/backend/services/graph.py:36-150]()

---

### Backtesting (Page 3.2)

The backtesting subsystem simulates hedge fund performance over historical periods by executing the agent workflow for each business day in the date range.

**Diagram: Backtest Execution Flow**

```mermaid
sequenceDiagram
    participant Entry as "CLI or API Entry"
    participant Engine as "BacktestEngine or<br/>BacktestService"
    participant Loop as "Daily Loop"
    participant Graph as "run_hedge_fund() or<br/>run_graph_async()"
    participant Trade as "execute_trade()"

    Entry->>Engine: "start backtest"
    
    loop "Each business day"
        Engine->>Loop: "get data for date"
        Loop->>Graph: "invoke agent workflow"
        Graph-->>Loop: "decisions dict"
        loop "Each ticker decision"
            Loop->>Trade: "execute_trade(ticker, action, qty)"
        end
    end
    
    Engine-->>Entry: "results + performance_metrics"
```

| Implementation | File | Primary Method | Execution Mode |
|---|---|---|---|
| `BacktestEngine` | `src/backtesting/engine.py` | `run_backtest()` | Synchronous (CLI) |
| `BacktestService` | `app/backend/services/backtest_service.py` | `run_backtest_async()` | Asynchronous (API) |

Both implementations share the same core logic for calculating portfolio value, tracking margin, and updating performance metrics like the Sharpe ratio [src/backtester.py:24-35]().

For detailed trade execution logic, performance metric formulas, and daily iteration mechanics, see **[Backtesting Engine](#3.2)**.

Sources: [src/backtester.py:53-63](), [app/backend/routes/hedge_fund.py:162-170]()

---

### API Endpoints (Page 3.4)

The FastAPI application exposes routes under the `/hedge-fund` prefix [app/backend/routes/hedge_fund.py:16]():

| Method | Path | Handler Function | Purpose |
|---|---|---|---|
| `POST` | `/hedge-fund/run` | `run()` | Execute single analysis with SSE streaming [app/backend/routes/hedge_fund.py:18-161]() |
| `POST` | `/hedge-fund/backtest` | `backtest()` | Execute historical backtest with SSE streaming |

**Diagram: API Request Flow**

```mermaid
sequenceDiagram
    participant FE as "Frontend"
    participant Route as "/hedge-fund/run"
    participant Auth as "ApiKeyService"
    participant Graph as "create_graph()"
    participant Exec as "run_graph_async()"
    participant SSE as "StreamingResponse"

    FE->>Route: "POST with HedgeFundRequest"
    Route->>Auth: "hydrate API keys"
    Route->>Graph: "compile StateGraph"
    Route->>Exec: "start execution task"
    Route-->>FE: "StartEvent (SSE)"
    
    loop "During execution"
        Exec->>SSE: "ProgressUpdateEvent"
        SSE-->>FE: "SSE stream"
    end
    
    Exec-->>Route: "final results"
    Route-->>FE: "CompleteEvent (SSE)"
```

**SSE Event Types** (defined in `app/backend/models/events.py`):
- `StartEvent`: Signals stream opened [app/backend/routes/hedge_fund.py:96]().
- `ProgressUpdateEvent`: Real-time agent progress updates [app/backend/routes/hedge_fund.py:71-72]().
- `CompleteEvent`: Final results including decisions and analyst signals [app/backend/routes/hedge_fund.py:130-137]().

**Request Schemas** (defined in `app/backend/models/schemas.py`):
- `HedgeFundRequest`: Contains tickers, graph topology, and initial cash [app/backend/models/schemas.py:131-135]().
- `BacktestRequest`: Extends base request with `start_date` and `end_date` [app/backend/models/schemas.py:94-97]().

For detailed route implementations, request/response schemas, and SSE streaming protocols, see **[API Endpoints](#3.4)**.

Sources: [app/backend/routes/hedge_fund.py:1-161](), [app/backend/models/schemas.py:61-142]()

---

## Display Utilities

`src/utils/display.py` contains CLI-only formatting helpers used to render agent signals and trading decisions as colored terminal tables [src/main.py:179](). These utilities are bypassed in the API execution path in favor of JSON serialization via `parse_hedge_fund_response` [src/main.py:30-42]().

Sources: [src/main.py:11](), [src/utils/display.py:1-396]()

---

# Page: Main Application & CLI

# Main Application & CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agents/growth_agent.py](src/agents/growth_agent.py)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/backtesting/benchmarks.py](src/backtesting/benchmarks.py)
- [src/backtesting/cli.py](src/backtesting/cli.py)
- [src/backtesting/engine.py](src/backtesting/engine.py)
- [src/backtesting/output.py](src/backtesting/output.py)
- [src/cli/__init__.py](src/cli/__init__.py)
- [src/cli/input.py](src/cli/input.py)
- [src/main.py](src/main.py)
- [src/utils/display.py](src/utils/display.py)
- [src/utils/visualize.py](src/utils/visualize.py)
- [tests/test_cli_ticker_alias.py](tests/test_cli_ticker_alias.py)

</details>



This document covers the main application entry points and command-line interface for the AI hedge fund system. The primary execution engine is implemented in `src/main.py`, which orchestrates agent workflows through the `run_hedge_fund` function. The system provides multiple CLI entry points: `main.py` for single trading runs and `src/backtester.py` (or the modular `src/backtesting/cli.py`) for historical simulations.

## Overview

The main application provides a command-line interface for executing the multi-agent trading system. Users can invoke the system in three primary modes:

| Entry Point | Purpose | Output |
|-------------|---------|--------|
| `src/main.py` | Single trading decision run | Trading decisions and analyst signals |
| `src/backtester.py` | Historical simulation (Legacy/Wrapper) | Performance metrics and equity curve |
| `src/backtesting/cli.py`| Modular historical simulation | Performance metrics and exposure analysis |

Both entry points share the same `run_hedge_fund` function for agent execution but differ in how they initialize portfolios and process results. `src/backtester.py` wraps `run_hedge_fund` within a `BacktestEngine` to iterate over historical dates [src/backtester.py:53-54](). The modular CLI in `src/backtesting/cli.py` provides a dedicated entry point for the refactored backtesting engine [src/backtesting/cli.py:18-164]().

Sources: [src/main.py:1-27](), [src/backtester.py:1-11](), [src/backtester.py:53-54](), [src/backtesting/cli.py:18-37]()

## CLI Entry Points and Invocation

### Main.py CLI Execution

The `__main__` block at [src/main.py:133-180]() provides the primary CLI entry point for single trading runs. It parses inputs, constructs a portfolio dictionary, and invokes the hedge fund workflow.

```mermaid
graph TD
    python["python src/main.py"] --> parse_cli["parse_cli_inputs()"]
    parse_cli --> build_portfolio["Build portfolio dict"]
    build_portfolio --> run_hedge_fund["run_hedge_fund()"]
    run_hedge_fund --> print_output["print_trading_output()"]
    
    subgraph "CLI Arguments (src/cli/input.py)"
        tickers["--tickers AAPL,MSFT"]
        cash["--cash 100000"]
        analysts["--analysts valuation,sentiment"]
        model["--model gpt-4o --ollama"]
        dates["--start-date --end-date"]
        reasoning["--show-reasoning"]
    end
    
    subgraph "Portfolio Initialization (src/main.py)"
        cash_init["cash: initial_cash"]
        positions_init["positions: {ticker: {long: 0, short: 0, ...}}"]
        realized_init["realized_gains: {ticker: {long: 0.0, short: 0.0}}"]
        margin_init["margin_requirement: 0.5"]
    end
    
    tickers --> parse_cli
    cash --> parse_cli
    analysts --> parse_cli
    model --> parse_cli
    dates --> parse_cli
    reasoning --> parse_cli
    
    build_portfolio --> cash_init
    build_portfolio --> positions_init
    build_portfolio --> realized_init
    build_portfolio --> margin_init
```

**Diagram: CLI Entry Point for main.py**

Sources: [src/main.py:133-180](), [src/cli/input.py:16-46]()

### Backtester.py CLI Execution

The backtester script at [src/backtester.py:43-67]() initializes the `BacktestEngine`, which orchestrates the simulation by calling `run_hedge_fund` for every trading day in the range [src/backtesting/engine.py:107-141](). It includes a graceful `KeyboardInterrupt` handler in `run_backtest` to show partial results if interrupted [src/backtester.py:13-39]().

```mermaid
graph TD
    python_bt["python src/backtester.py"] --> parse_cli_bt["parse_cli_inputs()"]
    parse_cli_bt --> create_engine["BacktestEngine()"]
    create_engine --> run_bt_func["run_backtest()"]
    
    subgraph "BacktestEngine (src/backtesting/engine.py)"
        engine_init["Initialize Portfolio & Executor"]
        prefetch["_prefetch_data()"]
        loop["Date Loop (freq='B')"]
        call_agent["AgentController.run_agent()"]
        execute["TradeExecutor.execute_trade()"]
    end
    
    run_bt_func --> engine_init
    engine_init --> prefetch
    prefetch --> loop
    loop --> call_agent
    call_agent --> execute
    execute --> loop
```

**Diagram: CLI Entry Point for backtester.py**

Sources: [src/backtester.py:13-39](), [src/backtester.py:43-67](), [src/backtesting/engine.py:27-80](), [src/backtesting/engine.py:96-181]()

## Command-Line Arguments and Configuration

Both CLI entry points use `parse_cli_inputs` from `src/cli/input.py` to parse command-line arguments [src/cli/input.py:190-210]().

### Common Command-Line Flags

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--tickers` | str | Required* | Comma-separated list of symbols (e.g., AAPL,MSFT). Also accepts `--ticker` [src/cli/input.py:23-30](). |
| `--start-date` | str | Auto | Start date in YYYY-MM-DD format [src/cli/input.py:49-66](). |
| `--end-date` | str | Today | End date in YYYY-MM-DD format [src/cli/input.py:49-66](). |
| `--cash` | float | 100000.0 | Initial cash balance [src/cli/input.py:214](). |
| `--margin` | float | 0.0 | Margin requirement for short positions [src/cli/input.py:215](). |
| `--model` | str | Auto | Specific model name (e.g., gpt-4o) [src/cli/input.py:45](). |
| `--ollama` | flag | False | Use Ollama for local LLM inference [src/cli/input.py:44](). |
| `--analysts` | str | All | Comma-separated list of analyst keys [src/cli/input.py:32-37](). |
| `--analysts-all` | flag | False | Overrides `--analysts` to use all agents [src/cli/input.py:39-42](). |
| `--show-reasoning`| flag | False | Display detailed agent reasoning [src/cli/input.py:221](). |

*Required for `main.py`, defaults to 1 month back for `backtester.py` [src/backtester.py:47]().

Sources: [src/cli/input.py:16-68](), [src/backtester.py:43-50](), [tests/test_cli_ticker_alias.py:29-49]()

## The run_hedge_fund Function

The `run_hedge_fund` function at [src/main.py:46-93]() is the core orchestration logic. It compiles the LangGraph workflow, invokes it with the current state, and parses the final decision.

### Execution Flow

```mermaid
sequenceDiagram
    participant Caller as "main.py / BacktestEngine"
    participant RHF as "run_hedge_fund()"
    participant Progress as "progress (src/utils/progress)"
    participant Workflow as "create_workflow()"
    participant Agent as "Compiled LangGraph"
    
    Caller->>RHF: tickers, dates, portfolio, analysts
    RHF->>Progress: start()
    RHF->>Workflow: create_workflow(selected_analysts)
    Workflow-->>RHF: StateGraph
    RHF->>Agent: workflow.compile()
    
    RHF->>Agent: invoke(AgentState)
    Note over Agent: Parallel Analyst Execution -> Risk Manager -> Portfolio Manager
    Agent-->>RHF: final_state
    
    RHF->>RHF: parse_hedge_fund_response()
    RHF->>Progress: stop()
    RHF-->>Caller: {decisions, analyst_signals}
```

**Diagram: run_hedge_fund Execution Flow**

Sources: [src/main.py:46-93]()

### Input State Structure

The function constructs an `AgentState` object [src/graph/state.py]() passed to the graph:

```python
{
    "messages": [HumanMessage(content="Make trading decisions...")],
    "data": {
        "tickers": tickers,
        "portfolio": portfolio,
        "start_date": start_date,
        "end_date": end_date,
        "analyst_signals": {}, # Populated by analyst nodes
    },
    "metadata": {
        "show_reasoning": show_reasoning,
        "model_name": model_name,
        "model_provider": model_provider,
    },
}
```

Sources: [src/main.py:64-84]()

## Workflow Creation and Agent Selection

The `create_workflow` function [src/main.py:100-130]() dynamically builds the LangGraph `StateGraph`.

### Workflow Construction Logic

1.  **Start Node**: Initializes the graph using the `start` function [src/main.py:103]().
2.  **Analyst Nodes**: Adds selected analyst nodes retrieved via `get_analyst_nodes()` [src/main.py:106-114]().
3.  **Parallel Fan-out**: All analyst nodes are connected from `start_node` [src/main.py:115]().
4.  **Risk Management**: All analyst nodes fan-in to the `risk_management_agent` [src/main.py:118, 122-124]().
5.  **Portfolio Management**: The `risk_management_agent` connects to the `portfolio_manager` [src/main.py:119, 126]().
6.  **Termination**: `portfolio_manager` connects to `END` [src/main.py:127]().

Sources: [src/main.py:100-130](), [src/utils/analysts.py:12]()

## Portfolio State Initialization

In `main.py`, the portfolio is initialized with the starting cash and empty positions before calling the agent [src/main.py:146-167]().

### Portfolio Dictionary Structure

| Key | Description |
|-----|-------------|
| `cash` | Available liquid capital [src/main.py:147](). |
| `margin_requirement` | Float (e.g., 0.5) for shorting [src/main.py:148](). |
| `margin_used` | Current capital locked in shorts [src/main.py:149](). |
| `positions` | Map of ticker to `{long, short, long_cost_basis, short_cost_basis, short_margin_used}` [src/main.py:150-159](). |
| `realized_gains` | Map of ticker to `{long, short}` cumulative profits [src/main.py:160-166](). |

Sources: [src/main.py:146-167]()

## Results Output

Once `run_hedge_fund` returns, the CLI uses `print_trading_output` [src/utils/display.py:17-180]() to render the results.

1.  **Analyst Signals Table**: Displays each agent's signal (BULLISH/BEARISH/NEUTRAL), confidence, and reasoning. Signals are sorted using `sort_agent_signals` based on `ANALYST_ORDER` [src/utils/display.py:8-14, 101-109]().
2.  **Trading Decision Table**: Shows the final action (BUY/SELL/HOLD/SHORT/COVER), quantity, confidence, and the Portfolio Manager's reasoning [src/utils/display.py:112-152]().
3.  **Portfolio Summary**: Lists current holdings, analyst signal counts, and realized gains [src/utils/display.py:155-180]().

Sources: [src/utils/display.py:8-14, 17-180](), [src/main.py:179]()

---

# Page: Backtesting Engine

# Backtesting Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/services/backtest_service.py](app/backend/services/backtest_service.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [src/backtesting/__init__.py](src/backtesting/__init__.py)
- [src/backtesting/benchmarks.py](src/backtesting/benchmarks.py)
- [src/backtesting/controller.py](src/backtesting/controller.py)
- [src/backtesting/engine.py](src/backtesting/engine.py)
- [src/backtesting/metrics.py](src/backtesting/metrics.py)
- [src/backtesting/output.py](src/backtesting/output.py)
- [src/backtesting/portfolio.py](src/backtesting/portfolio.py)
- [src/backtesting/trader.py](src/backtesting/trader.py)
- [src/backtesting/types.py](src/backtesting/types.py)
- [src/utils/display.py](src/utils/display.py)
- [tests/backtesting/test_portfolio.py](tests/backtesting/test_portfolio.py)

</details>



This page documents the backtesting subsystem: how it iterates over historical trading dates, invokes the agent graph at each step, manages portfolio state, executes trades, and computes performance metrics. It covers both the modular `BacktestEngine` implementation used by the CLI and the `BacktestService` used by the web application.

---

## Two Paths to Backtesting

The system exposes backtesting through two independent entry points that share the same underlying agent graph logic:

| Entry point | Class | Primary Files |
|---|---|---|
| CLI (`python -m src.backtester`) | `BacktestEngine` | [src/backtesting/engine.py:27-33](), [src/backtester.py:13-67]() |
| Web app (`POST /backtest`) | `BacktestService` | [app/backend/services/backtest_service.py:18-58]() |

Both entry points follow the same conceptual loop: advance one trading date at a time, call the agent graph, execute the resulting decisions against an in-memory portfolio, and accumulate performance metrics.

---

## High-Level Flow

The backtesting engine orchestrates several specialized components to handle agent communication, trade execution, and mathematical validation.

**Diagram: Backtesting System Architecture & Code Entities**

```mermaid
flowchart TD
    subgraph "CLI_Space"["CLI Space"]
        CB["src/backtester.py"] -->|"instantiates"| BE["BacktestEngine\nsrc/backtesting/engine.py"]
    end

    subgraph "Engine_Core_Components"["Engine Core Components"]
        BE -->|"manages"| P["Portfolio\nsrc/backtesting/portfolio.py"]
        BE -->|"delegates trades"| TE["TradeExecutor\nsrc/backtesting/trader.py"]
        BE -->|"invokes agent"| AC["AgentController\nsrc/backtesting/controller.py"]
        BE -->|"calculates"| PMC["PerformanceMetricsCalculator\nsrc/backtesting/metrics.py"]
        BE -->|"compares"| BC["BenchmarkCalculator\nsrc/backtesting/benchmarks.py"]
    end

    AC -->|"calls"| RHF["run_hedge_fund\nsrc/main.py"]
    RHF -->|"returns"| AO["AgentOutput\nsrc/backtesting/types.py"]
    
    TE -->|"mutates"| P
    P -->|"snapshot"| BE
    BE -->|"builds"| OB["OutputBuilder\nsrc/backtesting/output.py"]
    OB -->|"prints"| DU["print_backtest_results\nsrc/utils/display.py"]
```
Sources: [src/backtesting/engine.py:27-80](), [src/backtesting/portfolio.py:9-15](), [src/backtesting/output.py:11-15]()

---

## CLI Entry Point: `BacktestEngine`

The CLI is invoked via `src/backtester.py`. It uses `parse_cli_inputs()` to read arguments and constructs the `BacktestEngine`.

### Construction and Data Prefetching
[src/backtesting/engine.py:35-80]()

The engine initializes a `Portfolio` object [src/backtesting/portfolio.py:17-42]() and various helper controllers. Before starting the loop, it calls `_prefetch_data()` [src/backtesting/engine.py:81-94]() to populate caches for prices, financial metrics, insider trades, and news for all tickers, including the "SPY" benchmark.

### The Main Backtest Loop
[src/backtesting/engine.py:96-184]()

The `run_backtest` method executes the following daily iteration:
1. **Date Generation**: Generates business days using `pd.date_range` [src/backtesting/engine.py:99]().
2. **Price Retrieval**: Fetches the previous day's close for all tickers using `get_price_data` [src/backtesting/engine.py:119-123]().
3. **Agent Invocation**: Calls the `AgentController` with a 1-month lookback window [src/backtesting/engine.py:132-141]().
4. **Trade Execution**: Iterates through `decisions` and calls `TradeExecutor.execute_trade()` [src/backtesting/engine.py:149]().
5. **Valuation**: Calculates total portfolio value and exposures (Long, Short, Gross, Net) [src/backtesting/engine.py:152-163]().
6. **Metrics Update**: Computes rolling Sharpe and Sortino ratios via `PerformanceMetricsCalculator` [src/backtesting/engine.py:174-177]().

---

## Web Application: `BacktestService`

The web application utilizes `BacktestService` [app/backend/services/backtest_service.py:18-58]() to provide real-time backtesting results via Server-Sent Events (SSE).

**Diagram: Web Backtesting Data Flow**

```mermaid
sequenceDiagram
    participant FE as Frontend (useFlowConnection)
    participant BE as Backend (BacktestService)
    participant G as Agent Graph (run_graph_async)
    participant P as Portfolio (create_portfolio)

    FE->>BE: POST /hedge-fund/backtest
    BE->>P: create_portfolio()
    loop Every Day in Range
        BE->>G: run_graph_async()
        G-->>BE: Trading Decisions
        BE->>BE: execute_trade()
        BE->>FE: SSE "progress" (Daily Result)
    end
    BE->>BE: calculate_performance_metrics()
    BE->>FE: SSE "complete" (Final Summary)
```
Sources: [app/backend/services/backtest_service.py:18-58](), [app/backend/routes/hedge_fund.py:163-170](), [app/frontend/src/hooks/use-flow-connection.ts:151-184]()

### SSE Streaming Integration
[app/backend/routes/hedge_fund.py:163-170]()

The backend streams backtest updates using the `progress` utility. The frontend hook `useFlowConnection` [app/frontend/src/hooks/use-flow-connection.ts:151-184]() manages the connection lifecycle, while `backtestApi.runBacktest` [app/frontend/src/services/backtest-api.ts:20-161]() decodes the SSE stream. Individual day results are accumulated in the `backtestResults` array [app/frontend/src/services/backtest-api.ts:131-148]().

---

## Portfolio State & Trade Execution

The `Portfolio` class [src/backtesting/portfolio.py:9-15]() manages the ground truth for cash, margin, and share counts.

### Execution Logic: `apply_long_buy` & `apply_short_open`
[src/backtesting/portfolio.py:82-175]()

The engine supports complex trading mechanics:
* **Long Positions**: `apply_long_buy` [src/backtesting/portfolio.py:82]() calculates a weighted average cost basis [src/backtesting/portfolio.py:95](). If cash is insufficient, it executes a partial fill based on available liquidity [src/backtesting/portfolio.py:99-111]().
* **Short Positions**: `apply_short_open` [src/backtesting/portfolio.py:128]() checks if `margin_required` (proceeds * margin_requirement) is within `available_cash` [src/backtesting/portfolio.py:136-139](). It tracks `short_margin_used` separately for each ticker [src/backtesting/portfolio.py:148]().

### Valuation Formula
[src/backtesting/valuation.py]() (referenced in [src/backtesting/engine.py:152]())

```
Portfolio Value = Cash + Σ(Long Shares * Price) - Σ(Short Shares * Price)
```
Short positions are treated as liabilities, reducing total value as the underlying price increases.

---

## Performance Metrics Calculation

The `PerformanceMetricsCalculator` [src/backtesting/metrics.py:8-9]() processes the historical `PortfolioValuePoint` sequence to derive risk-adjusted returns.

### Key Metric Definitions
[src/backtesting/metrics.py:39-75]()

| Metric | Implementation Detail |
|---|---|
| **Sharpe Ratio** | Uses an annual risk-free rate (default 4.34%) and annualizes by `sqrt(252)` [src/backtesting/metrics.py:45](). |
| **Sortino Ratio** | Calculates `downside_dev` using the root mean square of negative excess returns [src/backtesting/metrics.py:51-53](). |
| **Max Drawdown** | Computes the percentage drop from the `cummax()` of the portfolio value [src/backtesting/metrics.py:57-61](). |
| **Benchmark** | The `BenchmarkCalculator` computes a simple buy-and-hold return for "SPY" over the same period [src/backtesting/engine.py:176](). |

---

## Output Generation

The `OutputBuilder` [src/backtesting/output.py:11-15]() converts raw engine state into formatted table rows.

1. **Daily Rows**: For every ticker, it records the action, quantity, price, and current position value using `format_backtest_row` [src/backtesting/output.py:49-60]().
2. **Summary Rows**: Appends a summary row containing the aggregate portfolio value, cash balance, and the latest performance metrics [src/backtesting/output.py:71-91]().
3. **Display**: The `print_rows` method [src/backtesting/output.py:95-96]() uses `print_backtest_results` from `src/utils/display.py` to render colored tables in the terminal.

Sources: [src/backtesting/output.py:11-96](), [src/utils/display.py:17-152](), [app/backend/services/backtest_service.py:18-58]()

---

# Page: Agent Graph Orchestration

# Agent Graph Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/data/cache.py](src/data/cache.py)
- [src/data/models.py](src/data/models.py)
- [src/graph/__init__.py](src/graph/__init__.py)
- [src/graph/state.py](src/graph/state.py)
- [src/main.py](src/main.py)
- [src/tools/api.py](src/tools/api.py)
- [src/utils/visualize.py](src/utils/visualize.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_api_rate_limiting.py](tests/test_api_rate_limiting.py)

</details>



## Purpose and Scope

This document details how the AI Hedge Fund system orchestrates its multi-agent workflow using LangGraph. It covers the graph construction process, node registration, edge connections, parallel execution patterns, and state management. It specifically addresses how the system translates both static CLI configurations and dynamic React Flow visual graphs into executable LangGraph `StateGraph` objects.

## Overview

The system uses LangGraph's `StateGraph` to coordinate execution across multiple analysis agents, a risk manager, and a portfolio manager. The workflow is defined in [src/main.py:100-130]() for CLI usage and in [app/backend/services/graph.py:36-129]() for the web application. The architecture follows a pattern where analyst nodes execute in parallel, followed by sequential risk management and portfolio management stages.

### Core Orchestration Logic

The orchestration bridges the gap between high-level user intent (CLI flags or visual nodes) and low-level code execution.

```mermaid
graph TB
    subgraph "Input Space"
        CLI["CLI: --selected-analysts"]
        UI["UI: React Flow Nodes/Edges"]
    end

    subgraph "Code Entity Space (Orchestration)"
        CW["src/main.py: create_workflow()"]
        CG["app/backend/services/graph.py: create_graph()"]
        AS["src/graph/state.py: AgentState"]
    end

    subgraph "Execution Space (LangGraph)"
        SN["start_node"]
        AN["Analyst Nodes (Parallel)"]
        RM["risk_management_agent"]
        PM["portfolio_manager"]
        E["END"]
    end

    CLI --> CW
    UI --> CG
    CW --> AS
    CG --> AS
    AS --> SN
    SN --> AN
    AN --> RM
    RM --> PM
    PM --> E
```

**Sources:** [src/main.py:100-130](), [app/backend/services/graph.py:36-129](), [src/graph/state.py:1-15]()

## Workflow Creation

### The create_workflow Function (CLI)

The `create_workflow()` function in [src/main.py:100-130]() constructs the LangGraph workflow for CLI and backtesting runs. It accepts an optional list of analyst keys to enable custom configurations.

1.  **State Initialization**: Instantiates a `StateGraph` using `AgentState` [src/main.py:102]().
2.  **Node Registration**: Adds the `start_node` using the `start` function [src/main.py:103]().
3.  **Dynamic Analyst Loading**: Retrieves node definitions via `get_analyst_nodes()` [src/main.py:106]().
4.  **Edge Routing**: Connects `start_node` to every selected analyst, and every analyst to `risk_management_agent` [src/main.py:115-124]().

**Sources:** [src/main.py:100-130]()

### The create_graph Function (Web API)

For the web interface, the orchestration is more dynamic. `create_graph` in [app/backend/services/graph.py:36-129]() parses `GraphNode` and `GraphEdge` objects received from the frontend [app/backend/models/schemas.py:35-49]().

*   **Unique ID Handling**: Uses `extract_base_agent_key` to map unique frontend IDs (e.g., `warren_buffett_abc123`) back to the underlying `ANALYST_CONFIG` key [app/backend/services/graph.py:15-32]().
*   **Dynamic Function Injection**: Uses `create_agent_function` from `agent_service` to wrap base agent functions with their specific `unique_agent_id` [app/backend/services/graph.py:65-66]().
*   **Portfolio and Risk Pairing**: For every `portfolio_manager` node, a unique `risk_management_agent` is automatically instantiated with a matching suffix to ensure localized risk control [app/backend/services/graph.py:70-81]().

**Sources:** [app/backend/services/graph.py:36-129](), [app/backend/models/schemas.py:35-49]()

## Node System

### Node Categories and Registration

The system distinguishes between three node categories:

| Category | Implementation | Role |
| :--- | :--- | :--- |
| **Start Node** | `start` [src/main.py:95-97]() | Initializes the `AgentState` for the run. |
| **Analyst Nodes** | `ANALYST_CONFIG` [app/backend/services/graph.py:42]() | Perform specific financial or technical analysis. |
| **Management Nodes** | `risk_management_agent` [src/agents/risk_manager.py]() & `portfolio_manager` [src/agents/portfolio_manager.py]() | Constrain actions and make final trades. |

### Visual to Code Mapping

This diagram shows how frontend `GraphNode` entities are mapped to backend agent functions during graph compilation.

```mermaid
graph LR
    subgraph "Frontend (React Flow)"
        NodeA["GraphNode: id='warren_buffett_xyz'"]
        NodeB["GraphNode: id='portfolio_manager_123'"]
    end

    subgraph "Backend Orchestrator (services/graph.py)"
        EBK["extract_base_agent_key()"]
        CAF["create_agent_function()"]
    end

    subgraph "Code Entities (src/agents/)"
        WB["warren_buffett_agent()"]
        PM["portfolio_management_agent()"]
    end

    NodeA --> EBK
    EBK -- "returns 'warren_buffett'" --> CAF
    CAF -- "wraps" --> WB
    
    NodeB --> EBK
    EBK -- "returns 'portfolio_manager'" --> CAF
    CAF -- "wraps" --> PM
```

**Sources:** [app/backend/services/graph.py:15-82](), [app/backend/models/schemas.py:35-41]()

## Execution Flow and Edge Logic

### Edge Definition Patterns

The orchestration logic defines three primary edge patterns to control data flow:

1.  **Entry Edges**: Connect `start_node` to all analysts that have no incoming edges from other agents [app/backend/services/graph.py:108-112]().
2.  **Risk Routing**: In the web app, analysts connected to a `portfolio_manager` are automatically re-routed through a corresponding `risk_management_agent` [app/backend/services/graph.py:115-117]().
3.  **Completion Edges**: The `portfolio_manager` always connects to the `END` constant [src/main.py:127](), signaling the completion of the LangGraph run.

**Sources:** [app/backend/services/graph.py:108-125](), [src/main.py:115-127]()

### Async Execution

In the FastAPI backend, graphs are executed asynchronously using `run_graph_async`, which wraps the synchronous `graph.invoke` in a thread pool using `loop.run_in_executor` [app/backend/services/graph.py:132-138](). This prevents the LangGraph execution (which involves blocking LLM calls) from stalling the web server's event loop. The `run` route in [app/backend/routes/hedge_fund.py:19-155]() uses an `event_generator` to stream progress updates via SSE as the graph executes.

**Sources:** [app/backend/services/graph.py:132-138](), [app/backend/routes/hedge_fund.py:79-155]()

## State Management

### AgentState Structure

The `AgentState` typed dictionary is the shared memory of the graph. It is initialized in `run_hedge_fund` [src/main.py:64-84]() and `run_graph` [app/backend/services/graph.py:141-170]().

```python
{
    "messages": [HumanMessage(...)],  # Execution history and final JSON output
    "data": {
        "tickers": list[str],         # Target stocks
        "portfolio": dict,            # Current cash and positions
        "start_date": str,            # Analysis window start
        "end_date": str,              # Analysis window end
        "analyst_signals": dict,      # Storage for agent outputs
        "current_prices": dict,       # Latest market data from Risk Manager
    },
    "metadata": {
        "show_reasoning": bool,
        "model_name": str,
        "model_provider": str,
    },
}
```

**Sources:** [src/main.py:64-84](), [app/backend/services/graph.py:156-170](), [src/graph/state.py:1-15]()

### State Mutation

Nodes contribute to the state by adding their findings to `state["data"]["analyst_signals"]`. For example, the `portfolio_management_agent` reads signals from all other agents and the risk manager to produce the final decision [src/agents/portfolio_manager.py:28-64](). It uses `compute_allowed_actions` to determine deterministic constraints before querying the LLM [src/agents/portfolio_manager.py:96-157]().

**Sources:** [src/agents/portfolio_manager.py:25-157]()

## Summary of Key Orchestration Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `create_workflow` | [src/main.py:100]() | Compiles the graph for CLI/Backtest usage. |
| `create_graph` | [app/backend/services/graph.py:36]() | Compiles the graph from React Flow nodes/edges. |
| `run_graph_async` | [app/backend/services/graph.py:132]() | Executes the compiled graph in a non-blocking way. |
| `extract_base_agent_key` | [app/backend/services/graph.py:15]() | Normalizes frontend node IDs to backend analyst keys. |
| `create_agent_function` | [app/backend/services/agent_service.py]() | Factory for instantiating agent functions with unique IDs. |

**Sources:** [src/main.py:100-130](), [app/backend/services/graph.py:1-170]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/alembic/versions/1b1feba3d897_add_data_column_to_hedge_fund_flows.py](app/backend/alembic/versions/1b1feba3d897_add_data_column_to_hedge_fund_flows.py)
- [app/backend/alembic/versions/3f9a6b7c8d2e_add_hedgefundflowruncycle_table.py](app/backend/alembic/versions/3f9a6b7c8d2e_add_hedgefundflowruncycle_table.py)
- [app/backend/alembic/versions/add_api_keys_table.py](app/backend/alembic/versions/add_api_keys_table.py)
- [app/backend/database/connection.py](app/backend/database/connection.py)
- [app/backend/database/models.py](app/backend/database/models.py)
- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/repositories/api_key_repository.py](app/backend/repositories/api_key_repository.py)
- [app/backend/repositories/flow_repository.py](app/backend/repositories/flow_repository.py)
- [app/backend/routes/api_keys.py](app/backend/routes/api_keys.py)
- [app/backend/routes/flows.py](app/backend/routes/flows.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/routes/storage.py](app/backend/routes/storage.py)
- [app/backend/services/api_key_service.py](app/backend/services/api_key_service.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/components/ui/checkbox.tsx](app/frontend/src/components/ui/checkbox.tsx)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/services/api-keys-api.ts](app/frontend/src/services/api-keys-api.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)

</details>



This page documents the FastAPI HTTP endpoints exposed by the backend application. These endpoints handle hedge fund simulations, backtesting, agent metadata retrieval, and persistent storage for flows and API keys. All simulation endpoints use Server-Sent Events (SSE) for real-time progress streaming.

For information about the graph orchestration logic that executes behind these endpoints, see [Agent Graph Orchestration](3.3). For details on the backtesting engine implementation, see [Backtesting Engine](3.2). For frontend integration patterns, see [Real-Time Updates](5.5).

## Overview

The API layer is implemented in FastAPI with modular routers for hedge fund execution, flow management, and configuration. All simulation endpoints (`/run` and `/backtest`) use SSE streaming to push real-time progress updates to clients, enabling live dashboard-style monitoring during multi-minute AI agent executions.

**Key Design Patterns:**
- **SSE Streaming**: Long-running operations stream `ProgressUpdateEvent`, `StartEvent`, `CompleteEvent`, and `ErrorEvent` messages [app/backend/routes/hedge_fund.py:96-137]().
- **Repository Pattern**: Database operations for flows, flow runs, and API keys are encapsulated in repository classes [app/backend/repositories/flow_repository.py:6-9](), [app/backend/repositories/flow_run_repository.py:9-13](), and `ApiKeyRepository` [app/backend/repositories/api_key_repository.py:6-9]().
- **Asynchronous Execution**: Graph execution runs in background tasks with graceful cancellation support [app/backend/routes/hedge_fund.py:78-90]().
- **Flow-Aware Requests**: Frontend sends graph structure (`graph_nodes`, `graph_edges`) in each request, compiled on-demand into LangGraph workflows [app/backend/routes/hedge_fund.py:37-41]().

Sources: [app/backend/routes/hedge_fund.py:1-16](), [app/backend/models/schemas.py:60-70](), [app/backend/repositories/flow_repository.py:6-9]()

---

## API Router Configuration

The application uses several specialized routers registered with specific prefixes:

| Router Prefix | File | Purpose |
|---------------|------|---------|
| `/hedge-fund` | `app/backend/routes/hedge_fund.py` | Core simulation and backtesting execution [app/backend/routes/hedge_fund.py:16-16]() |
| `/flows` | `app/backend/routes/flows.py` | CRUD for visual agent workflows [app/backend/routes/flows.py:15-15]() |
| `/api-keys` | `app/backend/routes/api_keys.py` | Management of LLM provider credentials [app/backend/routes/api_keys.py:16-16]() |

Sources: [app/backend/routes/hedge_fund.py:16-16](), [app/backend/routes/flows.py:15-15](), [app/backend/routes/api_keys.py:16-16]()

---

## Endpoint: POST /hedge-fund/run

Executes a single hedge fund simulation. It compiles the agent graph from the provided React Flow structure and streams real-time progress updates.

### Request Schema (`HedgeFundRequest`)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `tickers` | `List[str]` | Yes | Stock symbols to analyze [app/backend/models/schemas.py:62-62]() |
| `graph_nodes` | `List[GraphNode]` | Yes | Nodes representing agents [app/backend/models/schemas.py:63-63]() |
| `graph_edges` | `List[GraphEdge]` | Yes | Edges defining dependencies [app/backend/models/schemas.py:64-64]() |
| `initial_cash` | `float` | No | Starting portfolio cash [app/backend/models/schemas.py:134-134]() |
| `agent_models` | `List[AgentModelConfig]` | No | Per-agent model overrides [app/backend/models/schemas.py:65-65]() |
| `api_keys` | `Dict[str, str]` | No | API keys (hydrated from DB if missing) [app/backend/models/schemas.py:70-70]() |

Sources: [app/backend/models/schemas.py:131-135](), [app/backend/routes/hedge_fund.py:26-34]()

### Execution Flow

**API Key Hydration → Graph Compilation → Portfolio Creation → Streaming Execution**

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant Endpoint as "/hedge-fund/run"
    participant ApiKeyService as "app.backend.services.api_key_service.ApiKeyService"
    participant GraphBuilder as "app.backend.services.graph.create_graph"
    participant Portfolio as "app.backend.services.portfolio.create_portfolio"
    participant GraphExecutor as "app.backend.services.graph.run_graph_async"
    participant Queue as "asyncio.Queue"
    
    Client->>Endpoint: POST HedgeFundRequest
    activate Endpoint
    
    Endpoint->>ApiKeyService: get_api_keys_dict()
    ApiKeyService-->>Endpoint: API keys from DB
    
    Endpoint->>Portfolio: create_portfolio()
    Portfolio-->>Endpoint: portfolio state
    
    Endpoint->>GraphBuilder: create_graph(graph_nodes, graph_edges)
    GraphBuilder-->>Endpoint: compiled StateGraph
    
    Endpoint->>Queue: Create asyncio.Queue
    Endpoint->>GraphExecutor: asyncio.create_task(run_graph_async)
    
    Endpoint->>Client: StartEvent (SSE)
    
    loop Until execution completes
        GraphExecutor->>Queue: ProgressUpdateEvent
        Queue->>Endpoint: Get from queue
        Endpoint->>Client: ProgressUpdateEvent (SSE)
    end
    
    GraphExecutor-->>Endpoint: Final result with decisions
    Endpoint->>Client: CompleteEvent (SSE)
    deactivate Endpoint
```

Sources: [app/backend/routes/hedge_fund.py:26-160](), [app/backend/services/graph.py:36-130]()

### Implementation Details

1. **API Key Hydration**: If `api_keys` is missing, `ApiKeyService` retrieves active keys from the database using `get_api_keys_dict` [app/backend/routes/hedge_fund.py:28-31]().
2. **Graph Compilation**: `create_graph` converts `GraphNode` and `GraphEdge` objects into a LangGraph `StateGraph` [app/backend/routes/hedge_fund.py:37-41]().
3. **Background Task**: Execution runs in an `asyncio.create_task` calling `run_graph_async` to keep the SSE stream responsive [app/backend/routes/hedge_fund.py:78-90]().
4. **Disconnection Detection**: A `wait_for_disconnect` task monitors the HTTP connection and cancels the `run_task` if the client leaves [app/backend/routes/hedge_fund.py:52-60]().

Sources: [app/backend/routes/hedge_fund.py:18-160]()

---

## Endpoint: POST /hedge-fund/backtest

Runs a historical simulation over a date range. It uses `BacktestService` to iterate through business days and calculate performance metrics.

### Request Schema (`BacktestRequest`)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `start_date` | `str` | Yes | Backtest start (YYYY-MM-DD) [app/backend/models/schemas.py:95-95]() |
| `end_date` | `str` | Yes | Backtest end (YYYY-MM-DD) [app/backend/models/schemas.py:96-96]() |
| `initial_capital` | `float` | No | Starting value (default: 100,000) [app/backend/models/schemas.py:97-97]() |

Sources: [app/backend/models/schemas.py:94-98](), [app/backend/routes/hedge_fund.py:170-176]()

### Backtest Progress Streaming

The backtest endpoint yields `ProgressUpdateEvent` for two distinct purposes:
1. **Agent Updates**: Standard agent-level progress during a specific day's execution [app/backend/routes/hedge_fund.py:226-228]().
2. **Daily Results**: A specialized update where `agent="backtest"` and the `analysis` field contains a JSON-serialized `BacktestDayResult` [app/backend/routes/hedge_fund.py:243-256]().

Sources: [app/backend/routes/hedge_fund.py:162-336](), [app/frontend/src/services/backtest-api.ts:130-148]()

---

## Supporting Endpoints

### Flow Management (`/flows`)

Handles persistence of the visual agent graph structures created in the React Flow interface via the `FlowRepository`.

| Method | Path | Description |
|--------|------|-------------|
| POST | `/` | Create a new flow [app/backend/routes/flows.py:18-43]() |
| GET | `/` | List all flows (summary view) [app/backend/routes/flows.py:45-60]() |
| GET | `/{id}` | Get full flow including nodes/edges [app/backend/routes/flows.py:62-82]() |
| PUT | `/{id}` | Update flow structure [app/backend/routes/flows.py:84-114]() |
| DELETE | `/{id}` | Remove a flow [app/backend/routes/flows.py:116-136]() |
| POST | `/{id}/duplicate` | Copy an existing flow [app/backend/routes/flows.py:138-158]() |

Sources: [app/backend/routes/flows.py:1-173](), [app/backend/repositories/flow_repository.py:6-103]()

### API Key Management (`/api-keys`)

Manages LLM provider keys (OpenAI, Anthropic, etc.) stored in the `api_keys` table [app/backend/database/models.py:97-113]().

| Method | Path | Description |
|--------|------|-------------|
| POST | `/` | Create or update a provider key [app/backend/routes/api_keys.py:19-40]() |
| GET | `/` | List providers (values masked for security) [app/backend/routes/api_keys.py:42-57]() |
| DELETE | `/{provider}` | Delete a specific provider's key [app/backend/routes/api_keys.py:108-128]() |
| PATCH | `/{provider}/deactivate` | Disable a key without deleting it [app/backend/routes/api_keys.py:130-153]() |

Sources: [app/backend/routes/api_keys.py:1-198](), [app/backend/database/models.py:97-113]()

---

## Natural Language to Code Entity Mapping

The following diagrams map the abstract API concepts to the specific code entities implementing them.

### Simulation Request Processing

```mermaid
graph TD
    Request["HedgeFundRequest"] -- "Validated by" --> Pydantic["app.backend.models.schemas.HedgeFundRequest"]
    Pydantic -- "Processed by" --> Router["app.backend.routes.hedge_fund.run"]
    Router -- "Initializes" --> PortfolioSvc["app.backend.services.portfolio.create_portfolio"]
    Router -- "Compiles" --> GraphSvc["app.backend.services.graph.create_graph"]
    GraphSvc -- "Uses Registry" --> AnalystConfig["src.utils.analysts.ANALYST_CONFIG"]
    Router -- "Spawns" --> AsyncRun["app.backend.services.graph.run_graph_async"]
```

Sources: [app/backend/routes/hedge_fund.py:26-41](), [app/backend/services/graph.py:36-42](), [app/backend/models/schemas.py:131-135]()

### Storage and Persistence Mapping

```mermaid
graph LR
    FlowUI["Visual Flow Editor"] -- "Saves to" --> FlowRouter["app.backend.routes.flows"]
    FlowRouter -- "Delegates to" --> FlowRepo["app.backend.repositories.flow_repository.FlowRepository"]
    FlowRepo -- "Persists" --> FlowModel["app.backend.database.models.HedgeFundFlow"]
    
    KeySettings["API Key Settings"] -- "Saves to" --> KeyRouter["app.backend.routes.api_keys"]
    KeyRouter -- "Delegates to" --> KeyRepo["app.backend.repositories.api_key_repository.ApiKeyRepository"]
    KeyRepo -- "Persists" --> KeyModel["app.backend.database.models.ApiKey"]
```

Sources: [app/backend/routes/flows.py:29-30](), [app/backend/repositories/flow_repository.py:12-28](), [app/backend/database/models.py:6-26](), [app/backend/database/models.py:97-113]()

---

## SSE Event Protocol

All simulation endpoints use a standardized SSE event protocol. Each event is formatted using a `to_sse()` method.

| Event Type | Class | Content |
|------------|-------|---------|
| `start` | `StartEvent` | Initialization message [app/backend/routes/hedge_fund.py:96-96]() |
| `progress` | `ProgressUpdateEvent` | Agent name, status, ticker, and analysis text [app/backend/routes/hedge_fund.py:70-72]() |
| `complete` | `CompleteEvent` | Final decisions and analyst signals [app/backend/routes/hedge_fund.py:130-137]() |
| `error` | `ErrorEvent` | Failure description [app/backend/routes/hedge_fund.py:126-126]() |

### Frontend Consumption

The frontend uses `fetch` with an `AbortController` and a `ReadableStream` reader to process these events. It splits the incoming stream by double newlines (`\n\n`) to isolate individual events [app/frontend/src/services/backtest-api.ts:44-70]().

```typescript
// Example parsing logic in backtest-api.ts
const eventTypeMatch = eventText.match(/^event: (.+)$/m);
const dataMatch = eventText.match(/^data: (.+)$/m);
if (eventTypeMatch && dataMatch) {
  const eventType = eventTypeMatch[1];
  const eventData = JSON.parse(dataMatch[1]);
  // Dispatch to NodeContext via updateAgentNode
}
```

Sources: [app/frontend/src/services/backtest-api.ts:78-83](), [app/frontend/src/hooks/use-flow-connection.ts:115-135]()

---

# Page: AI Agents

# AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [src/agents/ben_graham.py](src/agents/ben_graham.py)
- [src/agents/bill_ackman.py](src/agents/bill_ackman.py)
- [src/agents/cathie_wood.py](src/agents/cathie_wood.py)
- [src/agents/charlie_munger.py](src/agents/charlie_munger.py)
- [src/agents/fundamentals.py](src/agents/fundamentals.py)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/agents/risk_manager.py](src/agents/risk_manager.py)
- [src/agents/sentiment.py](src/agents/sentiment.py)
- [src/agents/technicals.py](src/agents/technicals.py)
- [src/agents/valuation.py](src/agents/valuation.py)
- [src/agents/warren_buffett.py](src/agents/warren_buffett.py)
- [src/utils/analysts.py](src/utils/analysts.py)

</details>



This page provides an overview of the AI agent system that powers the hedge fund's investment analysis and decision-making. The system employs multiple specialized agents that analyze stocks from different perspectives and generate trading signals. These agents fall into three categories: **Investment Philosophy Agents** (emulating famous investors), **Analytical Agents** (quantitative analysis), and **Decision Agents** (risk management and portfolio management).

All analyst agents share a common contract (`AgentState`) and output format (`analyst_signals`), enabling them to work together in a coordinated pipeline. The agents execute in parallel, with their outputs consumed by the Risk Management Agent and Portfolio Management Agent to produce final trading decisions.

Related pages:
- [Agent Configuration System](#4.1) — How agents are registered and loaded via `ANALYST_CONFIG`.
- [Analytical Agents](#4.2) — Quantitative analysis agents including technicals, fundamentals, and growth.
- [Investment Philosophy Agents](#4.3) — Famous investor persona agents (Buffett, Munger, Wood, etc.).
- [Risk Management Agent](#4.4) — Volatility-adjusted position sizing and correlation analysis.
- [Portfolio Management Agent](#4.5) — Final trading decision synthesis and signal aggregation.

---

## Agent System Architecture

The AI hedge fund employs a multi-agent architecture where specialized agents analyze stocks independently and in parallel. Each agent produces a trading signal (bullish/bearish/neutral) with confidence scores and detailed reasoning. The system currently has 18 agents registered in `ANALYST_CONFIG`.

**Diagram: Multi-Agent System Architecture**

```mermaid
graph TB
    subgraph "Input_Layer"
        TICKERS["Tickers + Date Range"]
        API_KEYS["API Keys"]
        PORTFOLIO["Portfolio State"]
    end
    
    subgraph "Agent_Execution_Layer"
        subgraph "Investment_Philosophy_Agents_(LLM-Driven)"
            WB["warren_buffett_agent"]
            BG["ben_graham_agent"]
            CW["cathie_wood_agent"]
            CM["charlie_munger_agent"]
            BA["bill_ackman_agent"]
            MB["michael_burry_agent"]
            MP["mohnish_pabrai_agent"]
            PL["peter_lynch_agent"]
            PF["phil_fisher_agent"]
            RJ["rakesh_jhunjhunwala_agent"]
            SD["stanley_druckenmiller_agent"]
            AD["aswath_damodaran_agent"]
            NT["nassim_taleb_agent"]
        end
        
        subgraph "Analytical_Agents_(Rule-Based)"
            VA["valuation_analyst_agent"]
            FA["fundamentals_analyst_agent"]
            TA["technical_analyst_agent"]
            SA["sentiment_analyst_agent"]
            NS["news_sentiment_agent"]
            GA["growth_analyst_agent"]
        end
    end
    
    subgraph "Decision_Layer"
        RM["risk_management_agent"]
        PM["portfolio_management_agent"]
    end
    
    subgraph "Output_Layer"
        SIGNALS["analyst_signals dict"]
        DECISIONS["Trading Decisions"]
    end
    
    TICKERS --> WB
    TICKERS --> VA
    API_KEYS --> WB
    API_KEYS --> VA
    PORTFOLIO --> RM
    
    WB --> SIGNALS
    BG --> SIGNALS
    VA --> SIGNALS
    FA --> SIGNALS
    TA --> SIGNALS
    NT --> SIGNALS
    GA --> SIGNALS
    
    SIGNALS --> RM
    RM --> PM
    PM --> DECISIONS
```

Sources: [src/utils/analysts.py:25-168](), [README.md:7-27]()

---

## Agent Categories

### Investment Philosophy Agents (13 agents)

These agents emulate the investment strategies of famous investors using LLMs to synthesize analysis into investment decisions. Each agent has a unique system prompt that encodes the investor's philosophy and methodology.

| Agent | Key | Investing Style | Specialization |
|---|---|---|---|
| Aswath Damodaran | `aswath_damodaran` | Intrinsic value & valuation | Rigorous valuation analysis [src/utils/analysts.py:26-33]() |
| Ben Graham | `ben_graham` | Value investing | Margin of safety, undervalued companies [src/utils/analysts.py:34-41]() |
| Bill Ackman | `bill_ackman` | Activist investing | Strategic activism, value unlocking [src/utils/analysts.py:42-49]() |
| Cathie Wood | `cathie_wood` | Growth investing | Disruptive innovation, technological advancement [src/utils/analysts.py:50-57]() |
| Charlie Munger | `charlie_munger` | Quality value | Quality businesses, rational decision-making [src/utils/analysts.py:58-65]() |
| Michael Burry | `michael_burry` | Contrarian value | Deep value, contrarian positions [src/utils/analysts.py:66-73]() |
| Mohnish Pabrai | `mohnish_pabrai` | Dhandho investing | Low-risk, high-return opportunities [src/utils/analysts.py:74-81]() |
| Nassim Taleb | `nassim_taleb` | Risk/Antifragility | Tail risk, asymmetric payoffs, barbell strategy [src/utils/analysts.py:82-89]() |
| Peter Lynch | `peter_lynch` | Growth at reasonable price | "Buy what you know", 10-baggers [src/utils/analysts.py:90-97]() |
| Phil Fisher | `phil_fisher` | Growth investing | Scuttlebutt research, management quality [src/utils/analysts.py:98-105]() |
| Rakesh Jhunjhunwala | `rakesh_jhunjhunwala` | Growth & macro | Emerging markets, domestic opportunities [src/utils/analysts.py:106-113]() |
| Stanley Druckenmiller | `stanley_druckenmiller` | Macro investing | Top-down analysis, currencies, commodities [src/utils/analysts.py:114-121]() |
| Warren Buffett | `warren_buffett` | Value investing | Competitive advantages, quality companies [src/utils/analysts.py:122-129]() |

Sources: [src/utils/analysts.py:24-129](), [README.md:7-21]()

### Analytical Agents (6 agents)

These agents perform quantitative analysis using rule-based algorithms and financial metrics. They compute signals deterministically or use LLMs for structured data classification (e.g., news sentiment).

| Agent | Key | Focus Area | Methodology |
|---|---|---|---|
| Valuation Analyst | `valuation_analyst` | Company valuation | DCF, owner earnings, EV/EBITDA, residual income models [src/agents/valuation.py:84-149]() |
| Fundamentals Analyst | `fundamentals_analyst` | Financial statements | Profitability, growth, financial health, valuation ratios [src/agents/fundamentals.py:44-120]() |
| Technical Analyst | `technical_analyst` | Chart patterns | Trend following, mean reversion, momentum, volatility [src/agents/technicals.py:35-104]() |
| Sentiment Analyst | `sentiment_analyst` | Market sentiment | Insider trades, news sentiment aggregation [src/agents/sentiment.py:12-116]() |
| News Sentiment Analyst | `news_sentiment_analyst` | News analysis | LLM-classified news sentiment [src/utils/analysts.py:155-162]() |
| Growth Analyst | `growth_analyst` | Growth metrics | Revenue/earnings growth trends and insider trade analysis [src/utils/analysts.py:146-154]() |

Sources: [src/utils/analysts.py:130-162](), [README.md:22-25]()

### Decision Agents (2 agents)

These agents consume the signals from all analyst agents and produce final trading decisions.

| Agent | Key | Role |
|---|---|---|
| Risk Manager | `risk_management_agent` | Volatility-adjusted position sizing, correlation analysis, and risk limits [src/agents/risk_manager.py:11-13]() |
| Portfolio Manager | `portfolio_management_agent` | Aggregates analyst signals and generates final orders [src/utils/analysts.py:163-168]() |

Sources: [README.md:26-27](), [src/agents/risk_manager.py:11-13]()

---

## Shared Contract: `AgentState`

Every analyst agent is a plain Python function with the signature:

```python
def <agent_name>_agent(state: AgentState, agent_id: str = "<agent_name>_agent") -> dict
```

`AgentState` is a `TypedDict` (defined in `src/graph/state.py`) whose `data` key carries all inputs and outputs.

**Inputs read from `state["data"]`:**
- `tickers` — list of ticker symbols to analyze [src/agents/valuation.py:26]()
- `start_date`, `end_date` — analysis window [src/agents/valuation.py:25]()
- `portfolio` — current portfolio state (cash and positions) [src/agents/risk_manager.py:13]()
- API keys via `get_api_key_from_state(state, "FINANCIAL_DATASETS_API_KEY")` [src/agents/valuation.py:27]()

**Output written to `state["data"]`:**
- `analyst_signals[agent_id]` — a dict keyed by ticker, each value being an `AnalystSignal` [src/agents/valuation.py:216]()

**Return value:**
```python
return {"messages": [HumanMessage(content=json.dumps(analysis), name=agent_id)], "data": data}
```

The `HumanMessage` carries the same signal data in JSON form for LangGraph's message history.

Sources: [src/agents/sentiment.py:121-138](), [src/agents/fundamentals.py:146-163](), [src/agents/valuation.py:21-220]()

---

## `AnalystSignal` Output Format

Every agent writes per-ticker signal objects with a consistent structure:

```json
{
  "AAPL": {
    "signal": "bullish",
    "confidence": 72,
    "reasoning": { ... }
  }
}
```

| Field | Type | Values |
|---|---|---|
| `signal` | string | `"bullish"`, `"bearish"`, `"neutral"` |
| `confidence` | float/int | 0–100 (percentage) |
| `reasoning` | dict | Agent-specific breakdown of sub-signals and metrics |

Sources: [src/agents/sentiment.py:77-116](), [src/agents/fundamentals.py:137-141](), [src/agents/valuation.py:167-214]()

---

## Agent Execution Flow

Agents execute within a LangGraph `StateGraph` using a fanout-fanin pattern. Analyst agents run in parallel, followed by the Risk Manager and Portfolio Manager.

**Diagram: Agent Execution Flow in LangGraph**

```mermaid
flowchart TD
    START["start_node\n(AgentState initialization)"]
    
    subgraph PARALLEL["Parallel_Execution_Block"]
        direction TB
        
        subgraph PHILOSOPHY["Investment_Philosophy_Agents"]
            WB["warren_buffett_agent"]
            BG["ben_graham_agent"]
            CW["cathie_wood_agent"]
            CM["charlie_munger_agent"]
            BA["bill_ackman_agent"]
            MB["michael_burry_agent"]
            MP["mohnish_pabrai_agent"]
            PL["peter_lynch_agent"]
            PF["phil_fisher_agent"]
            RJ["rakesh_jhunjhunwala_agent"]
            SD["stanley_druckenmiller_agent"]
            AD["aswath_damodaran_agent"]
            NT["nassim_taleb_agent"]
        end
        
        subgraph ANALYTICAL["Analytical_Agents"]
            VA["valuation_analyst_agent"]
            FA["fundamentals_analyst_agent"]
            TA["technical_analyst_agent"]
            SA["sentiment_analyst_agent"]
            NS["news_sentiment_agent"]
            GA["growth_analyst_agent"]
        end
    end
    
    RM["risk_management_agent\n(position sizing)"]
    PM["portfolio_management_agent\n(final decisions)"]
    END["END\n(PortfolioDecision output)"]
    
    START --> PARALLEL
    PARALLEL --> RM
    RM --> PM
    PM --> END
```

**Execution Characteristics:**
- All analyst agents execute concurrently.
- Risk manager waits for all analyst signals to compute adjusted limits [src/agents/risk_manager.py:106]().
- Portfolio manager aggregates signals into final decisions.

Sources: [src/utils/analysts.py:25-168](), [src/agents/risk_manager.py:11-219]()

---

## Agent Implementation Patterns

### Pattern 1: Rule-Based Analytical Agents

These agents compute signals through deterministic formulas.

**`valuation_analyst_agent`** - Implements four weighted models:
- Enhanced DCF (35% weight) [src/agents/valuation.py:111-145]()
- Owner Earnings (35% weight) [src/agents/valuation.py:84-146]()
- EV/EBITDA multiple (20% weight) [src/agents/valuation.py:126-147]()
- Residual Income Model (10% weight) [src/agents/valuation.py:129-148]()

**`technical_analyst_agent`** - Runs five weighted strategies:
- Trend Following (25%), Mean Reversion (20%), Momentum (25%), Volatility (15%), Stat Arb (15%) [src/agents/technicals.py:86-104]().

### Pattern 2: LLM-Driven Philosophy Agents

These agents use an LLM to synthesize quantitative analysis into a persona-specific signal.

**Agent Structure:**
1. **Pydantic signal model** - e.g., `WarrenBuffettSignal` [src/agents/warren_buffett.py:13-17]().
2. **Analysis helper functions** - Scored metrics like `analyze_moat()` [src/agents/warren_buffett.py:69]().
3. **LLM invocation** - `generate_<name>_output()` calls `call_llm()` with the synthesized analysis [src/agents/warren_buffett.py:125-130]().

Sources: [src/agents/warren_buffett.py:19-153](), [src/agents/charlie_munger.py:18-158](), [src/agents/cathie_wood.py:19-108](), [src/agents/bill_ackman.py:19-134]()

---

## Agent Execution Lifecycle

**Diagram: Agent Execution Sequence**

```mermaid
sequenceDiagram
    participant Graph as "LangGraph StateGraph"
    participant Agent as "agent_function(state, agent_id)"
    participant Progress as "progress.update_status()"
    participant API as "Financial Data APIs"
    participant LLM as "call_llm()\n(LLM agents only)"
    participant State as "state[data][analyst_signals]"

    Graph->>Agent: "Invoke with AgentState"
    
    loop For each ticker
        Agent->>Progress: "update_status(agent_id, ticker, 'Fetching data')"
        Agent->>API: "get_financial_metrics()\nget_prices()\nsearch_line_items()"
        API-->>Agent: "Financial data objects"
        
        Agent->>Progress: "update_status(agent_id, ticker, 'Analyzing')"
        Agent->>Agent: "Compute sub-signals\nScore dimensions"
        
        alt LLM Philosophy Agent
            Agent->>LLM: "call_llm(prompt, XxxSignal, state)"
            LLM-->>Agent: "XxxSignal(signal, confidence, reasoning)"
        else Rule-Based Agent
            Agent->>Agent: "Aggregate scores\nDetermine signal"
        end
        
        Agent->>State: "analyst_signals[agent_id][ticker] = result"
        Agent->>Progress: "update_status(agent_id, ticker, 'Done', analysis=json)"
    end
    
    Agent->>Progress: "update_status(agent_id, None, 'Done')"
    Agent-->>Graph: "{'messages': [HumanMessage], 'data': data}"
```

Sources: [src/agents/sentiment.py:12-138](), [src/agents/valuation.py:21-220](), [src/agents/warren_buffett.py:19-153]()

---

# Page: Agent Configuration System

# Agent Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/backend/models/events.py](app/backend/models/events.py)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [src/__init__.py](src/__init__.py)
- [src/agents/__init__.py](src/agents/__init__.py)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/utils/analysts.py](src/utils/analysts.py)
- [src/utils/progress.py](src/utils/progress.py)

</details>



## Purpose and Scope

This document explains the agent configuration system, which provides centralized registration and metadata management for all AI agents in the system. It covers the `ANALYST_CONFIG` registry, agent metadata structure, dynamic agent loading mechanisms, and the integration between frontend and backend for agent discovery.

For information about how agents execute and interact with the graph system, see [Agent Graph Orchestration](). For details on individual agent implementations and their analysis methodologies, see [Analytical Agents]() and [Investment Philosophy Agents]().

---

## System Overview

The agent configuration system uses a registry pattern where all agents are defined in a single source of truth: the `ANALYST_CONFIG` dictionary. This registry contains metadata and implementation references for all agents, enabling dynamic discovery by both the backend execution engine and the frontend UI.

The system supports two main use cases:
1. **Backend**: Loading agent implementations for graph execution via `get_analyst_nodes()` [src/utils/analysts.py:175-177]().
2. **Frontend**: Populating the visual flow editor with available agent nodes via the `/agents` API endpoint, which utilizes `get_agents_list()` [src/utils/analysts.py:180-191]().

**Sources:** [src/utils/analysts.py:1-192](), [app/frontend/src/data/agents.ts:1-31]()

---

## ANALYST_CONFIG Registry Structure

The `ANALYST_CONFIG` dictionary is the central registry that maps agent keys to their configuration. It is defined in [src/utils/analysts.py:25-169]() and serves as the single source of truth for all agent metadata.

### Registry Architecture

```mermaid
graph TB
    subgraph "ANALYST_CONFIG Dictionary"
        Config["ANALYST_CONFIG<br/>{key: config}"]
        
        Config --> Warren["'warren_buffett'<br/>→ config dict"]
        Config --> Graham["'ben_graham'<br/>→ config dict"]
        Config --> Valuation["'valuation_analyst'<br/>→ config dict"]
        Config --> Growth["'growth_analyst'<br/>→ config dict"]
        Config --> Dots["...15 more agents"]
    end
    
    subgraph "Agent Configuration Schema"
        AgentConfig["Agent Config Dict"]
        
        AgentConfig --> DisplayName["display_name: str<br/>'Warren Buffett'"]
        AgentConfig --> Description["description: str<br/>'The Oracle of Omaha'"]
        AgentConfig --> Style["investing_style: str<br/>'Seeks companies with...'"]
        AgentConfig --> Function["agent_func: callable<br/>warren_buffett_agent"]
        AgentConfig --> Type["type: str<br/>'analyst'"]
        AgentConfig --> Order["order: int<br/>12"]
    end
    
    subgraph "Implementation References"
        Function --> Implementation["warren_buffett_agent()<br/>in src/agents/warren_buffett.py"]
    end
    
    Warren --> AgentConfig
```

**Diagram: ANALYST_CONFIG Registry Structure and Agent Configuration Schema**

The registry maps string keys (e.g., `"warren_buffett"`) to configuration dictionaries. Each configuration dictionary contains fields that define the agent's identity, behavior, and UI presentation.

**Sources:** [src/utils/analysts.py:24-169]()

---

## Agent Metadata Schema

Each agent in the registry has the following metadata fields:

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `display_name` | `str` | Human-readable name shown in UI | `"Warren Buffett"` |
| `description` | `str` | Brief tagline describing the agent | `"The Oracle of Omaha"` |
| `investing_style` | `str` | Detailed explanation of investment philosophy | `"Seeks companies with strong fundamentals..."` |
| `agent_func` | `callable` | Reference to the agent implementation function | `warren_buffett_agent` |
| `type` | `str` | Agent category (currently all are `"analyst"`) | `"analyst"` |
| `order` | `int` | Display order in UI (0-based) | `12` |

### Example Agent Configuration

```python
"warren_buffett": {
    "display_name": "Warren Buffett",
    "description": "The Oracle of Omaha",
    "investing_style": "Seeks companies with strong fundamentals and competitive advantages through value investing and long-term ownership.",
    "agent_func": warren_buffett_agent,
    "type": "analyst",
    "order": 12,
}
```

The `agent_func` field is a direct reference to the implementation function imported at the top of the file. For example, `warren_buffett_agent` is imported from `src.agents.warren_buffett` [src/utils/analysts.py:17]().

**Sources:** [src/utils/analysts.py:122-129]()

---

## Complete Agent Registry

The system currently includes 19 registered agents (13 famous investors and 6 specialized analysts):

### Investment Philosophy Agents (Famous Investors)

These agents implement the investment strategies of renowned investors:

| Key | Display Name | Description | Order |
|-----|--------------|-------------|-------|
| `aswath_damodaran` | Aswath Damodaran | The Dean of Valuation | 0 |
| `ben_graham` | Ben Graham | The Father of Value Investing | 1 |
| `bill_ackman` | Bill Ackman | The Activist Investor | 2 |
| `cathie_wood` | Cathie Wood | The Queen of Growth Investing | 3 |
| `charlie_munger` | Charlie Munger | The Rational Thinker | 4 |
| `michael_burry` | Michael Burry | The Big Short Contrarian | 5 |
| `mohnish_pabrai` | Mohnish Pabrai | The Dhandho Investor | 6 |
| `nassim_taleb` | Nassim Taleb | The Black Swan Risk Analyst | 7 |
| `peter_lynch` | Peter Lynch | The 10-Bagger Investor | 8 |
| `phil_fisher` | Phil Fisher | The Scuttlebutt Investor | 9 |
| `rakesh_jhunjhunwala` | Rakesh Jhunjhunwala | The Big Bull Of India | 10 |
| `stanley_druckenmiller` | Stanley Druckenmiller | The Macro Investor | 11 |
| `warren_buffett` | Warren Buffett | The Oracle of Omaha | 12 |

### Analytical Agents (Technical/Quantitative)

These agents implement specific analytical methodologies:

| Key | Display Name | Description | Order |
|-----|--------------|-------------|-------|
| `technical_analyst` | Technical Analyst | Chart Pattern Specialist | 13 |
| `fundamentals_analyst` | Fundamentals Analyst | Financial Statement Specialist | 14 |
| `growth_analyst` | Growth Analyst | Growth Specialist | 15 |
| `sentiment_analyst` | Sentiment Analyst | Market Sentiment Specialist | 16 |
| `valuation_analyst` | Valuation Analyst | Company Valuation Specialist | 17 |
| `news_sentiment` | News Sentiment | News Sentiment Specialist | 18 |

**Sources:** [src/utils/analysts.py:26-169]()

---

## Helper Functions

The system provides helper functions to access the registry data in different formats:

### get_analyst_nodes()

Returns a dictionary mapping agent keys to tuples of `(node_name, agent_func)` for graph construction:

```python
def get_analyst_nodes():
    """Get the mapping of analyst keys to their (node_name, agent_func) tuples."""
    return {key: (f"{key}_agent", config["agent_func"]) for key, config in ANALYST_CONFIG.items()}
```

**Usage:** Called by the graph builder to create LangGraph nodes from agent configurations.

**Sources:** [src/utils/analysts.py:175-177]()

### get_agents_list()

Returns a list of agent metadata dictionaries for API responses, sorted by the `order` field:

```python
def get_agents_list():
    """Get the list of agents for API responses."""
    return [
        {
            "key": key,
            "display_name": config["display_name"],
            "description": config["description"],
            "investing_style": config["investing_style"],
            "order": config["order"]
        }
        for key, config in sorted(ANALYST_CONFIG.items(), key=lambda x: x[1]["order"])
    ]
```

**Usage:** Called by the `/agents` API endpoint to provide agent data to the frontend.

**Sources:** [src/utils/analysts.py:180-191]()

---

## Frontend-Backend Integration

The frontend dynamically loads agents from the backend via the `api.getAgents()` service, which calls `get_agents_list()` to serialize the registry.

### Agent Loading Sequence

```mermaid
sequenceDiagram
    participant UI as "Frontend UI"
    participant Cache as "agents.ts<br/>In-Memory Cache"
    participant API as "api.getAgents()"
    participant Backend as "FastAPI Backend"
    participant Registry as "ANALYST_CONFIG<br/>Registry"
    participant Helper as "get_agents_list()"
    
    UI->>Cache: "getAgents()"
    
    alt "Cache Hit"
        Cache-->>UI: "Return cached Agent[]"
    else "Cache Miss"
        Cache->>API: "api.getAgents()"
        API->>Backend: "GET /agents"
        Backend->>Helper: "Call get_agents_list()"
        Helper->>Registry: "Iterate ANALYST_CONFIG"
        Registry-->>Helper: "Agent metadata"
        Helper-->>Backend: "Serialized List[dict]"
        Backend-->>API: "JSON Response"
        API->>Cache: "Store in agents variable"
        Cache-->>UI: "Return Agent[]"
    end
```

**Diagram: Frontend Agent Loading Sequence with Caching**

**Sources:** [app/frontend/src/data/agents.ts:1-30](), [src/utils/analysts.py:180-191]()

### Frontend Agent Interface

The frontend defines an `Agent` interface that matches the backend schema [app/frontend/src/data/agents.ts:3-9]():

```typescript
export interface Agent {
  key: string;
  display_name: string;
  description: string;
  investing_style: string;
  order: number;
}
```

### Caching Strategy

The frontend implements in-memory caching to avoid repeated API calls [app/frontend/src/data/agents.ts:12-30]():

```typescript
let agents: Agent[] | null = null;

export const getAgents = async (): Promise<Agent[]> => {
  if (agents) {
    return agents;
  }
  // ... fetch and store
};
```

---

## Agent Implementation Pattern

All agents follow a consistent implementation pattern that integrates with the configuration system.

### Agent Function Signature

```python
def agent_name(state: AgentState, agent_id: str = "agent_key") -> dict:
```

### Example: News Sentiment Agent

The news sentiment agent demonstrates the standard pattern of fetching data using tools like `get_company_news` [src/agents/news_sentiment.py:48-53](), performing LLM analysis via `call_llm` [src/agents/news_sentiment.py:86](), and updating the shared state [src/agents/news_sentiment.py:155-164]():

```python
def news_sentiment_agent(state: AgentState, agent_id: str = "news_sentiment_agent"):
    # 1. Extract data from state
    data = state.get("data", {})
    tickers = data.get("tickers")
    
    # 2. Perform analysis (LLM calls, article sentiment aggregation, etc.)
    # ... logic ...
    
    # 3. Store results in state analyst_signals
    if "analyst_signals" not in state["data"]:
        state["data"]["analyst_signals"] = {}
    state["data"]["analyst_signals"][agent_id] = sentiment_analysis
    
    # 4. Return updated state components
    return {
        "messages": [message],
        "data": state["data"],
    }
```

**Sources:** [src/agents/news_sentiment.py:25-164](), [src/agents/nassim_taleb.py:32-168](), [src/agents/mohnish_pabrai.py:19-127]()

---

## Configuration System Flow

```mermaid
graph TB
    subgraph "Registration"
        Impl["Agent Implementation<br/>src/agents/nassim_taleb.py"]
        Import["Import Statement<br/>src/utils/analysts.py:20"]
        Register["Add to ANALYST_CONFIG<br/>src/utils/analysts.py:82-89"]
    end
    
    subgraph "Access Paths"
        Registry["ANALYST_CONFIG<br/>Central Registry"]
        
        Helper1["get_analyst_nodes()<br/>→ Graph Builder"]
        Helper2["get_agents_list()<br/>→ API Endpoint"]
    end
    
    subgraph "Consumers"
        GraphBuilder["LangGraph Orchestration"]
        APIEndpoint["FastAPI /agents Route"]
        Frontend["Frontend React App"]
    end
    
    Impl --> Import
    Import --> Register
    Register --> Registry
    
    Registry --> Helper1
    Registry --> Helper2
    
    Helper1 --> GraphBuilder
    Helper2 --> APIEndpoint
    APIEndpoint --> Frontend
```

**Diagram: Complete Configuration System Flow from Implementation to UI**

**Sources:** [src/utils/analysts.py:1-192](), [app/frontend/src/data/agents.ts:1-31]()

---

## Design Principles

1. **Single Source of Truth**: `ANALYST_CONFIG` is the only place where agent metadata is defined [src/utils/analysts.py:24]().
2. **Type Safety**: Agent functions are directly referenced (not string lookups), providing verification at the registry level [src/utils/analysts.py:30]().
3. **Extensibility**: New agents can be added by implementing the function and adding one entry to the registry.
4. **API-Driven**: The frontend never hardcodes agent lists; it always fetches dynamically from the backend to ensure consistency [app/frontend/src/data/agents.ts:24]().

**Sources:** [src/utils/analysts.py:1-192](), [app/frontend/src/data/agents.ts:1-31]()

---

# Page: Analytical Agents

# Analytical Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agents/fundamentals.py](src/agents/fundamentals.py)
- [src/agents/growth_agent.py](src/agents/growth_agent.py)
- [src/agents/risk_manager.py](src/agents/risk_manager.py)
- [src/agents/sentiment.py](src/agents/sentiment.py)
- [src/agents/technicals.py](src/agents/technicals.py)
- [src/agents/valuation.py](src/agents/valuation.py)
- [src/backtesting/cli.py](src/backtesting/cli.py)
- [src/cli/__init__.py](src/cli/__init__.py)
- [src/cli/input.py](src/cli/input.py)
- [src/data/cache.py](src/data/cache.py)
- [src/data/models.py](src/data/models.py)
- [src/graph/state.py](src/graph/state.py)
- [src/tools/api.py](src/tools/api.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_api_rate_limiting.py](tests/test_api_rate_limiting.py)
- [tests/test_cli_ticker_alias.py](tests/test_cli_ticker_alias.py)

</details>



This page documents the quantitative analytical agents within the AI hedge fund system. These agents perform specialized financial analysis—valuation, sentiment, fundamental, technical, and growth—to generate trading signals, confidence scores, and structured reasoning.

## Overview

Analytical agents are implemented as functional nodes within a LangGraph workflow. They consume data from the `AgentState`, perform calculations or call external APIs, and write their findings back to the state.

- **Valuation Agent**: Calculates intrinsic value using DCF, Owner Earnings, EV/EBITDA, and Residual Income models. [[src/agents/valuation.py:21-21]()]
- **Sentiment Agent**: Analyzes market mood via insider trading patterns and news sentiment. [[src/agents/sentiment.py:12-12]()]
- **Fundamentals Agent**: Evaluates financial health, profitability, and growth metrics. [[src/agents/fundamentals.py:11-11]()]
- **Technical Agent**: Executes multi-strategy technical analysis (Trend, Momentum, Mean Reversion). [[src/agents/technicals.py:35-35]()]
- **Growth Agent**: Analyzes growth trends, historical financial metrics, and insider trades to identify expansion opportunities. [[src/utils/analysts.py:146-152]()]

## Agent Execution Flow

The following diagram illustrates how these agents interact with the `AgentState` and the underlying API tools.

### Agent to Code Mapping
```mermaid
graph TD
    subgraph "Natural-Language-&-State-Space"
        State["AgentState (TypedDict)"]
        Messages["state['messages'] (Annotated[Sequence[BaseMessage], operator.add])"]
        Signals["state['data']['analyst_signals']"]
    end

    subgraph "Code-Entity-Space-(Analytical-Agents)"
        VA["valuation_analyst_agent()"]
        SA["sentiment_analyst_agent()"]
        FA["fundamentals_analyst_agent()"]
        TA["technical_analyst_agent()"]
        GA["growth_analyst_agent()"]
    end

    subgraph "Data-Acquisition-(src/tools/api.py)"
        GPM["get_financial_metrics()"]
        GPR["get_prices()"]
        GIT["get_insider_trades()"]
        GCN["get_company_news()"]
        SLI["search_line_items()"]
    end

    State -- "tickers, end_date" --> VA & SA & FA & TA & GA
    VA -- "calls" --> GPM & SLI
    SA -- "calls" --> GIT & GCN
    FA -- "calls" --> GPM
    TA -- "calls" --> GPR
    GA -- "calls" --> GPM & GIT

    VA & SA & FA & TA & GA -- "update" --> Signals
    VA & SA & FA & TA & GA -- "append HumanMessage" --> Messages
```

Sources: [[src/agents/valuation.py:21-27]()], [[src/agents/sentiment.py:12-17]()], [[src/agents/fundamentals.py:11-16]()], [[src/agents/technicals.py:35-48]()], [[src/utils/analysts.py:146-152]()]

---

## Valuation Agent

The `valuation_analyst_agent` uses a weighted ensemble of four valuation models to estimate a ticker's intrinsic value compared to its current market cap. [[src/agents/valuation.py:144-149]()]

### Valuation Methodologies

| Model | Implementation Function | Weight | Description |
| :--- | :--- | :--- | :--- |
| **DCF** | `calculate_dcf_scenarios` | 35% | Multi-scenario (Bull/Bear/Base) discounted cash flow using WACC. [[src/agents/valuation.py:111-123]()] |
| **Owner Earnings** | `calculate_owner_earnings_value` | 35% | Buffett-style valuation: Net Income + D&A - CapEx - ΔWorking Capital. [[src/agents/valuation.py:84-90]()] |
| **EV/EBITDA** | `calculate_ev_ebitda_value` | 20% | Enterprise Value based on historical EBITDA multiples. [[src/agents/valuation.py:126-126]()] |
| **Residual Income** | `calculate_residual_income_value` | 10% | Valuation based on excess returns over the cost of equity. [[src/agents/valuation.py:129-134]()] |

### Logic and Thresholds
1. **Data Fetching**: Retrieves metrics via `get_financial_metrics` and specific items (FCF, Debt, Cash) via `search_line_items`. [[src/agents/valuation.py:34-68]()]
2. **WACC Calculation**: `calculate_wacc` computes the weighted average cost of capital using interest coverage and debt-to-equity. [[src/agents/valuation.py:96-102]()]
3. **Signal Generation**:
   - **Bullish**: Weighted Gap > 15% [[src/agents/valuation.py:163-163]()]
   - **Bearish**: Weighted Gap < -15% [[src/agents/valuation.py:163-163]()]
   - **Confidence**: `min(abs(weighted_gap) / 0.30 * 100, 100)` [[src/agents/valuation.py:164-164]()]

Sources: [[src/agents/valuation.py:144-164]()], [[src/agents/valuation.py:84-134]()]

---

## Sentiment Agent

The `sentiment_analyst_agent` combines qualitative news data with quantitative insider trading data. [[src/agents/sentiment.py:12-13]()]

### Analysis Components
- **Insider Trading**: Fetches up to 1000 trades via `get_insider_trades`. It treats negative `transaction_shares` as bearish and positive as bullish. [[src/agents/sentiment.py:25-36]()]
- **News Sentiment**: Fetches up to 100 articles via `get_company_news`. It uses the `sentiment` field (positive, negative, neutral) provided by the API. [[src/agents/sentiment.py:41-46]()]

### Weighting Scheme
- **Insider Weight**: 0.3 [[src/agents/sentiment.py:50-50]()]
- **News Weight**: 0.7 [[src/agents/sentiment.py:51-51]()]

The agent calculates a weighted count of bullish vs. bearish signals to determine the `overall_signal`. [[src/agents/sentiment.py:53-68]()]

Sources: [[src/agents/sentiment.py:49-74]()]

---

## Fundamentals Agent

The `fundamentals_analyst_agent` scores a company across four dimensions based on TTM (Trailing Twelve Months) financial metrics. [[src/agents/fundamentals.py:24-30]()]

### Scoring Categories

| Category | Pass Criteria (Examples) | Logic |
| :--- | :--- | :--- |
| **Profitability** | ROE > 15%, Net Margin > 20%, Op Margin > 15% | Bullish if ≥ 2 pass. [[src/agents/fundamentals.py:44-56]()] |
| **Growth** | Revenue/Earnings/Book Value Growth > 10% | Bullish if ≥ 2 pass. [[src/agents/fundamentals.py:63-75]()] |
| **Financial Health** | Current Ratio > 1.5, D/E < 0.5, FCF > 80% of EPS | Bullish if ≥ 2 pass. [[src/agents/fundamentals.py:82-96]()] |
| **Price Ratios** | P/E < 25, P/B < 3, P/S < 5 | Bearish if ≥ 2 *exceed* thresholds. [[src/agents/fundamentals.py:103-115]()] |

Sources: [[src/agents/fundamentals.py:39-131]()]

---

## Technical Agent

The `technical_analyst_agent` is a multi-strategy ensemble that processes historical price data fetched via `get_prices`. [[src/agents/technicals.py:56-61]()]

### Strategy Ensemble
```mermaid
graph LR
    subgraph "Technical-Strategies"
        T["Trend (EMA, ADX)"]
        MR["Mean Reversion (BB, RSI, Z-Score)"]
        M["Momentum (1M, 3M, 6M)"]
        V["Volatility (ATR, Hist Vol)"]
        SA["Stat Arb (Hurst, Skew)"]
    end

    subgraph "Aggregation"
        W["weighted_signal_combination()"]
    end

    T -- "25%" --> W
    MR -- "20%" --> W
    M -- "25%" --> W
    V -- "15%" --> W
    SA -- "15%" --> W

    W --> Final["Combined Signal"]
```

### Strategy Implementation
- **Trend**: Uses EMA (8, 21, 55) and ADX for strength via `calculate_trend_signals`. [[src/agents/technicals.py:160-196]()]
- **Mean Reversion**: Uses Bollinger Bands and Z-scores relative to the 50-day moving average. [[src/agents/technicals.py:199-203]()]
- **Momentum**: Uses a weighted combination of returns over multiple timeframes. [[src/agents/technicals.py:76-77]()]
- **Stat Arb**: Calculates statistical arbitrage signals including Hurst exponent. [[src/agents/technicals.py:82-83]()]

Sources: [[src/agents/technicals.py:85-104]()], [[src/agents/technicals.py:160-196]()]

---

## Growth Analyst Agent

The `growth_analyst_agent` is a specialized quantitative agent identified by order 15 in the `ANALYST_CONFIG`. [[src/utils/analysts.py:146-152]()] It focuses on identifying expansion opportunities by synthesizing historical financial performance and executive behavior.

### Analysis Methodology
- **Growth Trends**: Analyzes historical financial metrics (revenue growth, earnings growth) over multiple periods to identify accelerating or sustainable trajectories. [[src/agents/growth_agent.py:1-20]()]
- **Financial Metrics**: Deep dive into R&D spending, capital expenditures, and reinvestment rates.
- **Insider Trades**: Correlates growth metrics with insider buying/selling patterns to validate management's confidence in the growth story.

Sources: [[src/utils/analysts.py:146-152]()], [[src/agents/growth_agent.py:1-20]()]

---

## Data Tools & Infrastructure

The agents rely on a shared API layer in `src/tools/api.py` which includes robust error handling and caching.

### API Request Lifecycle
1. **Cache Check**: Functions like `get_prices` and `get_financial_metrics` check the `_cache` instance before making network calls. [[src/tools/api.py:69-70]()] [[src/tools/api.py:111-112]()]
2. **Data Acquisition**: `_make_api_request` handles the low-level HTTP communication with linear backoff for 429 Rate Limit errors. [[src/tools/api.py:29-60]()]
3. **State Management**: Results are stored in `state["data"]["analyst_signals"]` for the Portfolio Manager to aggregate. [[src/agents/sentiment.py:131-131]()]

Sources: [[src/tools/api.py:29-138]()], [[src/agents/sentiment.py:131-131]()]

---

# Page: Investment Philosophy Agents

# Investment Philosophy Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [src/agents/aswath_damodaran.py](src/agents/aswath_damodaran.py)
- [src/agents/ben_graham.py](src/agents/ben_graham.py)
- [src/agents/bill_ackman.py](src/agents/bill_ackman.py)
- [src/agents/cathie_wood.py](src/agents/cathie_wood.py)
- [src/agents/charlie_munger.py](src/agents/charlie_munger.py)
- [src/agents/michael_burry.py](src/agents/michael_burry.py)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/agents/peter_lynch.py](src/agents/peter_lynch.py)
- [src/agents/phil_fisher.py](src/agents/phil_fisher.py)
- [src/agents/rakesh_jhunjhunwala.py](src/agents/rakesh_jhunjhunwala.py)
- [src/agents/stanley_druckenmiller.py](src/agents/stanley_druckenmiller.py)
- [src/agents/warren_buffett.py](src/agents/warren_buffett.py)
- [src/utils/analysts.py](src/utils/analysts.py)

</details>



Investment Philosophy Agents embody the investment strategies and decision-making frameworks of famous investors. Unlike the quantitative Analytical Agents (see [Analytical Agents](#4.2)), these agents combine financial metrics analysis with LLM-powered reasoning that mirrors specific investor philosophies. Each agent fetches financial data, performs philosophy-specific quantitative analysis, and generates a trading signal with confidence and reasoning.

For information about agent configuration and registration, see [Agent Configuration System](#4.1). For risk management constraints, see [Risk Management Agent](#4.4). For how signals are aggregated, see [Portfolio Management Agent](#4.5).

---

## System Overview

The system implements 13 Investment Philosophy Agents, registered in the `ANALYST_CONFIG` registry within [src/utils/analysts.py:25-129]():

| Agent | File | Investment Philosophy | Key Focus Areas |
|-------|------|----------------------|-----------------|
| Aswath Damodaran | `aswath_damodaran.py` | Valuation expert | Intrinsic value, story + numbers |
| Ben Graham | `ben_graham.py` | Value investing | Margin of safety, net-net, Graham Number |
| Bill Ackman | `bill_ackman.py` | Activist investing | Brand strength, activism potential |
| Cathie Wood | `cathie_wood.py` | Growth investing | Disruptive innovation, exponential growth |
| Charlie Munger | `charlie_munger.py` | Quality investing | Business predictability, moat strength |
| Michael Burry | `michael_burry.py` | Deep-value contrarian | FCF yield, balance sheet, "Big Short" style |
| Mohnish Pabrai | `mohnish_pabrai.py` | Dhandho investor | Low risk, high uncertainty, "heads I win" |
| Nassim Taleb | `nassim_taleb.py` | Risk analyst | Tail risk, antifragility, barbell strategy |
| Peter Lynch | `peter_lynch.py` | GARP (Growth at a Price) | Ten-baggers, PEG ratio, scuttlebutt |
| Phil Fisher | `phil_fisher.py` | Growth investor | Management quality, R&D, long-term compounding |
| Rakesh Jhunjhunwala | `rakesh_jhunjhunwala.py` | Macro-bull | Emerging markets, high-growth sectors |
| Stanley Druckenmiller | `stanley_druckenmiller.py` | Macro legend | Asymmetric risk-reward, momentum |
| Warren Buffett | `warren_buffett.py` | Value/Quality | Economic moat, owner earnings, intrinsic value |

**Sources:** [src/utils/analysts.py:25-129](), [README.md:7-19]()

---

## Agent Architecture

### Common Execution Pattern

All Investment Philosophy Agents follow a consistent architecture, bridging financial data with LLM reasoning. The flow transitions from raw data retrieval to specialized quantitative scoring, and finally to natural language synthesis via an LLM.

**Logic Flow: From Data to Signal**
```mermaid
graph TB
    subgraph "Agent Entry Point"
        AgentFunc["agent_function()<br/>(e.g., warren_buffett_agent)"]
    end
    
    subgraph "Data Fetching Phase"
        FetchMetrics["get_financial_metrics()<br/>Financial ratios, margins"]
        FetchLineItems["search_line_items()<br/>Balance sheet, income statement"]
        FetchMarketCap["get_market_cap()<br/>Current valuation"]
        FetchAuxiliary["get_insider_trades()<br/>get_company_news()<br/>get_prices()"]
    end
    
    subgraph "Quantitative Analysis Phase"
        AnalysisFunc1["analyze_fundamentals()<br/>analyze_moat()<br/>analyze_quality()"]
        AnalysisFunc2["analyze_consistency()<br/>analyze_predictability()"]
        AnalysisFunc3["calculate_intrinsic_value()<br/>calculate_valuation()"]
        ScoreAgg["Aggregate Scores<br/>total_score = sum(weighted_scores)"]
    end
    
    subgraph "LLM Reasoning Phase"
        PreparePrompt["Prepare ChatPromptTemplate<br/>Philosophy-specific system prompt"]
        CallLLM["call_llm()<br/>with Pydantic output model"]
        StructuredOutput["PydanticSignal<br/>{signal, confidence, reasoning}"]
    end
    
    subgraph "State Update"
        UpdateState["state['data']['analyst_signals']<br/>[agent_id] = signals"]
        ReturnMessage["Return HumanMessage<br/>+ updated state"]
    end
    
    AgentFunc --> FetchMetrics
    AgentFunc --> FetchLineItems
    AgentFunc --> FetchMarketCap
    AgentFunc --> FetchAuxiliary
    
    FetchMetrics --> AnalysisFunc1
    FetchLineItems --> AnalysisFunc1
    FetchLineItems --> AnalysisFunc2
    FetchLineItems --> AnalysisFunc3
    FetchMarketCap --> AnalysisFunc3
    
    AnalysisFunc1 --> ScoreAgg
    AnalysisFunc2 --> ScoreAgg
    AnalysisFunc3 --> ScoreAgg
    
    ScoreAgg --> PreparePrompt
    PreparePrompt --> CallLLM
    CallLLM --> StructuredOutput
    
    StructuredOutput --> UpdateState
    UpdateState --> ReturnMessage
```

**Sources:** [src/agents/warren_buffett.py:19-153](), [src/agents/ben_graham.py:20-94](), [src/agents/bill_ackman.py:19-134](), [src/agents/cathie_wood.py:19-108](), [src/agents/charlie_munger.py:18-158](), [src/agents/michael_burry.py:32-158]()

### Pydantic Output Models

Each agent defines a Pydantic model for structured output, ensuring the Portfolio Manager receives a uniform schema regardless of the specific investor logic applied.

**Class Structure: Signal Schemas**
```mermaid
classDiagram
    class AgentSignal {
        <<interface>>
        +signal: Literal["bullish", "bearish", "neutral"]
        +confidence: float or int
        +reasoning: str
    }
    
    class WarrenBuffettSignal {
        +signal: Literal
        +confidence: int (0-100)
        +reasoning: str
    }
    
    class MichaelBurrySignal {
        +signal: Literal
        +confidence: float (0-100)
        +reasoning: str
    }
    
    class StanleyDruckenmillerSignal {
        +signal: Literal
        +confidence: float
        +reasoning: str
    }
    
    AgentSignal <|-- WarrenBuffettSignal
    AgentSignal <|-- MichaelBurrySignal
    AgentSignal <|-- StanleyDruckenmillerSignal
```

**Sources:** [src/agents/warren_buffett.py:13-16](), [src/agents/michael_burry.py:24-29](), [src/agents/stanley_druckenmiller.py:20-23]()

---

## Warren Buffett Agent

### Philosophy Implementation

The `warren_buffett_agent` in [src/agents/warren_buffett.py:19-153]() implements Buffett's principles with emphasis on:

1. **Circle of Competence** - Evaluated by LLM based on business characteristics.
2. **Economic Moat** - Multi-factor analysis of competitive advantages.
3. **Management Quality** - Share buybacks, dividends, capital allocation.
4. **Intrinsic Value** - Conservative DCF using owner earnings.

### Key Valuation Methods

#### Owner Earnings Calculation
The `calculate_owner_earnings` function [src/agents/warren_buffett.py:380-453]() implements:
`Owner Earnings = Net Income + D&A - Maintenance CapEx - Working Capital Changes`.

#### Intrinsic Value (Three-Stage DCF)
The `calculate_intrinsic_value` function [src/agents/warren_buffett.py:508-624]() implements a conservative three-stage DCF:
- **Stage 1 (5 yrs)**: Growth capped at 8%.
- **Stage 2 (5 yrs)**: Growth capped at 4%.
- **Terminal**: 2.5% growth.
- **Haircut**: A 15% additional haircut is applied to the final intrinsic value for conservatism [src/agents/warren_buffett.py:614-615]().

**Sources:** [src/agents/warren_buffett.py:380-624]()

---

## Michael Burry Agent

### Philosophy Implementation
The `michael_burry_agent` [src/agents/michael_burry.py:32-158]() uses a deep-value, contrarian framework focusing on:

1. **FCF Yield**: Prefers extraordinary yields (>15%) [src/agents/michael_burry.py:185-187]().
2. **Balance Sheet Strength**: Analyzes net cash and debt-to-equity ratios [src/agents/michael_burry.py:209-245]().
3. **Contrarian Sentiment**: Uses news flow to identify excessive pessimism [src/agents/michael_burry.py:277-302]().
4. **Insider Activity**: Looks for cluster buying as a validation signal [src/agents/michael_burry.py:248-274]().

**Sources:** [src/agents/michael_burry.py:32-302]()

---

## Stanley Druckenmiller Agent

### Philosophy Implementation
The `stanley_druckenmiller_agent` [src/agents/stanley_druckenmiller.py:26-163]() reflects a macro-momentum approach:

1. **Growth & Momentum (35%)**: Analyzes YoY revenue/EPS growth and price momentum [src/agents/stanley_druckenmiller.py:109, 166-224]().
2. **Risk-Reward (20%)**: Seeks asymmetric opportunities using ATR-based volatility [src/agents/stanley_druckenmiller.py:110, 290-340]().
3. **Sentiment (15%)**: Incorporates news sentiment to gauge market psychology [src/agents/stanley_druckenmiller.py:112, 246-267]().

**Sources:** [src/agents/stanley_druckenmiller.py:108-114, 166-340]()

---

## Charlie Munger Agent

### Quality-First Scoring
The `charlie_munger_agent` [src/agents/charlie_munger.py:18-158]() prioritizes quality over valuation:
- **Moat Strength (35%)**: ROIC > 15%, pricing power [src/agents/charlie_munger.py:95, 161-265]().
- **Management Quality (25%)**: Capital allocation and skin in the game [src/agents/charlie_munger.py:96, 268-466]().
- **Business Predictability (25%)**: Consistent earnings and revenue stability [src/agents/charlie_munger.py:97, 469-591]().
- **Valuation (15%)**: Uses a simple FCF multiple (10x-20x) rather than complex DCFs [src/agents/charlie_munger.py:98, 594-707]().

**Sources:** [src/agents/charlie_munger.py:94-99, 161-707]()

---

## Cathie Wood Agent

### Innovation-Driven Growth
The `cathie_wood_agent` [src/agents/cathie_wood.py:19-108]() focuses on:
- **Disruptive Potential**: Revenue growth acceleration and R&D intensity (>15% of revenue) [src/agents/cathie_wood.py:111-207]().
- **Innovation Growth**: Reinvestment rates and high CapEx intensity [src/agents/cathie_wood.py:210-315]().
- **High-Growth Valuation**: Uses a 15% discount rate and 25x terminal multiple to model exponential growth [src/agents/cathie_wood.py:318-360]().

**Sources:** [src/agents/cathie_wood.py:111-360]()

---

## Implementation Details

### Progress Tracking
All agents use the `progress` utility to update the UI during long-running analysis phases. For example, the `warren_buffett_agent` calls `progress.update_status` at multiple stages including "Fetching financial metrics" and "Calculating intrinsic value" [src/agents/warren_buffett.py:30-151]().

### LLM Integration
Agents utilize `call_llm` in [src/utils/llm.py]() to process aggregated quantitative data. The LLM is provided with a "Facts Bundle" containing the scores and metrics calculated in the quantitative phase, allowing it to provide the final qualitative reasoning. This is seen in the `generate_munger_output` call within the Charlie Munger agent [src/agents/charlie_munger.py:124-136]().

### State Management
Results are stored in `state["data"]["analyst_signals"][agent_id]` [src/agents/warren_buffett.py:149](), [src/agents/michael_burry.py:154](). This standardized storage allows the `portfolio_manager` to iterate through all active analysts and weigh their signals according to the configuration in `ANALYST_CONFIG`.

**Sources:** [src/agents/warren_buffett.py:149](), [src/agents/michael_burry.py:154](), [src/utils/analysts.py:25-129](), [app/frontend/src/data/agents.ts:18-30]()

---

# Page: Risk Management Agent

# Risk Management Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agents/fundamentals.py](src/agents/fundamentals.py)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/agents/risk_manager.py](src/agents/risk_manager.py)
- [src/agents/sentiment.py](src/agents/sentiment.py)
- [src/agents/technicals.py](src/agents/technicals.py)
- [src/agents/valuation.py](src/agents/valuation.py)
- [src/backtester.py](src/backtester.py)
- [src/main.py](src/main.py)
- [src/utils/visualize.py](src/utils/visualize.py)

</details>



## Purpose and Scope

The Risk Management Agent implements volatility-adjusted and correlation-aware position sizing controls for the AI Hedge Fund system. It analyzes historical price data to calculate risk metrics and determines maximum position limits for each ticker in the portfolio. This agent runs after analytical agents but before the Portfolio Manager to constrain trading decisions within acceptable risk parameters.

The agent ensures that the fund does not over-allocate to highly volatile assets or create unintended concentration through highly correlated positions.

**Sources:** [src/agents/risk_manager.py:11-220]()

---

## Agent Role in Multi-Agent System

The Risk Management Agent occupies a critical position in the agent execution graph, running after all analytical agents (Technical, Fundamental, Sentiment, and Valuation) complete their analysis but before the Portfolio Manager makes final trading decisions.

### Execution Flow Position

```mermaid
graph LR
    subgraph "Analytical_Agents"
        T["technical_analyst_agent"]
        F["fundamentals_analyst_agent"]
        S["sentiment_analyst_agent"]
        V["valuation_analyst_agent"]
    end

    Analytical_Agents --> RM["risk_management_agent"]
    RM --> PM["portfolio_management_agent"]
    
    subgraph "AgentState_Data_Flow"
        AS1["state['data']['analyst_signals']"] --> RM
        RM --> AS2["state['data']['analyst_signals']['risk_management_agent']"]
        AS2 --> PM
    end
```

The agent receives `AgentState` containing:
- `data["tickers"]`: List of tickers to analyze [src/agents/risk_manager.py:15-15]().
- `data["portfolio"]`: Current portfolio state with positions and cash [src/agents/risk_manager.py:13-13]().
- `data["start_date"]` / `data["end_date"]`: Date range for historical analysis [src/agents/risk_manager.py:14-14]().

**Sources:** [src/agents/risk_manager.py:11-16](), [src/graph/state.py:1-50]()

---

## Volatility Analysis

### Volatility Calculation Pipeline

The agent calculates comprehensive volatility metrics from historical price data to assess risk for each ticker. It uses a 60-day lookback for standard volatility and compares it against a 30-day rolling distribution.

```mermaid
graph TB
    GP["get_prices()"] --> P_DF["prices_to_df()"]
    P_DF --> CVM["calculate_volatility_metrics()"]
    
    subgraph "Volatility_Metrics_Logic"
        CVM --> RET["pct_change()"]
        RET --> DV["daily_volatility<br/>(std dev)"]
        DV --> AV["annualized_volatility<br/>(daily_vol * sqrt(252))"]
        RET --> RV["rolling(30).std()"]
        RV --> VP["volatility_percentile<br/>(current vs history)"]
    end
    
    VP --> OUT["volatility_data[ticker]"]
```

**Volatility Metrics Structure:**

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| `daily_volatility` | Standard deviation of daily returns over the last 60 days [src/agents/risk_manager.py:236-238](). | Short-term risk measure. |
| `annualized_volatility` | `daily_volatility * sqrt(252)` [src/agents/risk_manager.py:240-240](). | Annualized risk for standard comparison. |
| `volatility_percentile` | Percentile rank of current 30-day vol vs historical distribution [src/agents/risk_manager.py:255-257](). | Relative volatility regime detection. |

**Sources:** [src/agents/risk_manager.py:24-75](), [src/agents/risk_manager.py:222-267]()

### Volatility-Adjusted Position Limits

The `calculate_volatility_adjusted_limit()` function maps annualized volatility to position size limits as a percentage of total portfolio value.

**Position Limit Logic:**
- **Low Volatility (<15%):** Multiplier of 1.25x (Max 25% allocation) [src/agents/risk_manager.py:279-281]().
- **Moderate Volatility (15-30%):** Linear reduction from 1.0x to 0.75x [src/agents/risk_manager.py:282-284]().
- **High Volatility (30-50%):** Linear reduction from 0.75x to 0.5x [src/agents/risk_manager.py:285-287]().
- **Extreme Volatility (>50%):** Fixed 0.5x multiplier (Max 10% allocation) [src/agents/risk_manager.py:288-290]().

The base limit is set at **20%** of the portfolio [src/agents/risk_manager.py:273-273]().

**Sources:** [src/agents/risk_manager.py:270-298]()

---

## Correlation Analysis

### Correlation Matrix Construction

The agent builds a correlation matrix across all tickers (both target tickers and existing portfolio holdings) to identify concentration risks.

```mermaid
graph TB
    subgraph "Data_Gathering"
        T_RET["returns_by_ticker"]
    end
    
    T_RET --> R_DF["pd.DataFrame(returns_by_ticker)"]
    R_DF --> CORR["returns_df.corr()"]
    
    subgraph "Ticker_Specific_Metrics"
        CORR --> AC["avg_correlation_with_active"]
        CORR --> MC["max_correlation_with_active"]
        CORR --> TC["top_correlated_tickers"]
    end
```

The matrix calculation requires at least 2 tickers and 5 overlapping data points [src/agents/risk_manager.py:79-85]().

**Sources:** [src/agents/risk_manager.py:77-161]()

### Correlation-Based Position Adjustments

The `calculate_correlation_multiplier()` function reduces position limits for assets that move in tandem with the existing portfolio.

| Average Correlation | Multiplier | Rationale |
|---------------------|-----------|-----------|
| > 0.8 (Very High) | 0.7x | Significant reduction for redundancy [src/agents/risk_manager.py:307-308](). |
| 0.6 - 0.8 (High) | 0.85x | Moderate reduction [src/agents/risk_manager.py:309-310](). |
| 0.2 - 0.4 (Low) | 1.05x | Slight increase for diversification [src/agents/risk_manager.py:313-314](). |
| < 0.2 (Very Low) | 1.1x | Bonus for uncorrelated assets [src/agents/risk_manager.py:315-316](). |

**Sources:** [src/agents/risk_manager.py:301-317]()

---

## Position Sizing Logic

### Combined Risk Adjustment Process

The agent integrates volatility and correlation factors to determine final dollar-denominated position limits.

```mermaid
sequenceDiagram
    participant RM as risk_management_agent
    participant PV as Portfolio Valuation
    participant VA as calculate_volatility_adjusted_limit
    participant CA as calculate_correlation_multiplier
    
    RM->>PV: Calculate total_portfolio_value (NLV)
    Note over PV: cash + long_mkt_val - short_mkt_val
    
    loop for each ticker
        RM->>VA: Get vol_limit_pct
        RM->>CA: Get corr_multiplier
        Note over RM: combined_limit_pct = vol_limit_pct * corr_multiplier
        Note over RM: dollar_limit = total_portfolio_value * combined_limit_pct
        Note over RM: remaining_limit = dollar_limit - current_exposure
        Note over RM: max_size = min(remaining_limit, available_cash)
    end
```

**Sources:** [src/agents/risk_manager.py:94-201]()

### Portfolio Value Calculation

Total portfolio value (Net Liquidation Value) is calculated using current market prices for all positions [src/agents/risk_manager.py:94-103]().

```python
# Market value calculation
total_portfolio_value = portfolio.get("cash", 0.0)
for ticker, position in portfolio.get("positions", {}).items():
    if ticker in current_prices:
        total_portfolio_value += position.get("long", 0) * current_prices[ticker]
        total_portfolio_value -= position.get("short", 0) * current_prices[ticker]
```

**Sources:** [src/agents/risk_manager.py:94-103]()

---

## Implementation Details

### Main Agent Function

**Function Signature:**
`def risk_management_agent(state: AgentState, agent_id: str = "risk_management_agent")` [src/agents/risk_manager.py:11-11]()

**Key Execution Steps:**
1. **Price Retrieval:** Fetches historical prices for all relevant tickers using `get_prices()` [src/agents/risk_manager.py:30-35]().
2. **Volatility Computation:** Invokes `calculate_volatility_metrics()` [src/agents/risk_manager.py:54-55]().
3. **Correlation Matrix:** Computes `returns_df.corr()` across the universe [src/agents/risk_manager.py:83-83]().
4. **Limit Determination:** Combines `vol_adjusted_limit_pct` [src/agents/risk_manager.py:130-132]() and `corr_multiplier` [src/agents/risk_manager.py:165-165]().
5. **State Update:** Writes results to `state["data"]["analyst_signals"][agent_id]` [src/agents/risk_manager.py:216-216]().

**Sources:** [src/agents/risk_manager.py:11-220]()

---

## Output Format

### Risk Analysis Structure

The agent outputs a dictionary keyed by ticker with the following schema:

```json
{
  "TICKER": {
    "remaining_position_limit": 50000.0,
    "current_price": 150.25,
    "volatility_metrics": {
      "annualized_volatility": 0.22,
      "volatility_percentile": 65.0
    },
    "correlation_metrics": {
      "avg_correlation_with_active": 0.45,
      "top_correlated_tickers": [{"ticker": "MSFT", "correlation": 0.85}]
    },
    "reasoning": {
      "combined_position_limit_pct": 0.18,
      "position_limit": 90000.0,
      "risk_adjustment": "Volatility-adjusted limit: 18.5%..."
    }
  }
}
```

**Sources:** [src/agents/risk_manager.py:174-201]()

---

## Edge Cases and Fallbacks

### Missing Price Data
If price data is unavailable, the agent assumes a high-risk default:
- `daily_volatility`: 0.05 (5% daily) [src/agents/risk_manager.py:40-40]().
- `volatility_percentile`: 100 [src/agents/risk_manager.py:42-42]().
- This results in a highly restrictive position limit.

### Data Quality
The agent tracks `data_points` to indicate the reliability of the volatility estimate [src/agents/risk_manager.py:43-43](). If fewer than 2 prices are found, the ticker is assigned a 0.0 `current_price` and minimal limits [src/agents/risk_manager.py:68-75]().

**Sources:** [src/agents/risk_manager.py:37-76]()

---

# Page: Portfolio Management Agent

# Portfolio Management Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/services/agent_service.py](app/backend/services/agent_service.py)
- [app/backend/services/portfolio.py](app/backend/services/portfolio.py)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/backtester.py](src/backtester.py)
- [src/main.py](src/main.py)
- [src/utils/visualize.py](src/utils/visualize.py)

</details>



## Purpose and Scope

The Portfolio Management Agent is the final decision-making component in the multi-agent trading system. It aggregates signals from all analyst agents (both quantitative analysts and famous investor strategy agents), applies deterministic trading constraints, and generates concrete trading actions (buy, sell, short, cover, hold) for each ticker. This agent serves as the bridge between analytical insights and executable trading decisions within the LangGraph workflow.

**Sources**: [src/agents/portfolio_manager.py:25-26](), [src/main.py:8-9](), [src/main.py:119-119]()

---

## Agent Architecture

The Portfolio Management Agent operates as a node within the `StateGraph`. It receives the `AgentState`, which contains the aggregated signals from all preceding analyst nodes and the risk management node. In the dynamic graph construction, the Portfolio Manager is always added as one of the final nodes before the workflow termination.

### System Flow to Code Entity Mapping

The following diagram illustrates how the logical flow of portfolio management maps to specific functions and data structures in the codebase.

```mermaid
graph TB
    subgraph "Input Layer (AgentState)"
        State["AgentState"]
        Portfolio["state['data']['portfolio']"]
        AnalystSignals["state['data']['analyst_signals']"]
    end
    
    subgraph "Portfolio Management Logic (src/agents/portfolio_manager.py)"
        AgentFunc["portfolio_management_agent()"]
        
        subgraph "Signal Processing"
            ExtractRisk["Extract risk_data<br/>(remaining_position_limit, current_price)"]
            CalcMax["Calculate max_shares"]
            Compact["_compact_signals()<br/>{agent: {sig, conf}}"]
        end
        
        subgraph "Decision Engine"
            ComputeAllowed["compute_allowed_actions()"]
            GenDecision["generate_trading_decision()"]
        end
        
        AgentFunc --> ExtractRisk
        ExtractRisk --> CalcMax
        CalcMax --> Compact
        Compact --> ComputeAllowed
        ComputeAllowed --> GenDecision
    end
    
    subgraph "LLM Integration (src/utils/llm.py)"
        CallLLM["call_llm()"]
        Prompt["ChatPromptTemplate"]
        OutputModel["PortfolioManagerOutput (Pydantic)"]
        
        GenDecision --> Prompt
        Prompt --> CallLLM
        CallLLM --> OutputModel
    end
    
    State --> AgentFunc
    Portfolio --> AgentFunc
    AnalystSignals --> AgentFunc
    
    OutputModel --> FinalMsg["HumanMessage (JSON)"]
    FinalMsg --> END["langgraph.graph.END"]
```

**Sources**: [src/agents/portfolio_manager.py:25-93](), [src/agents/portfolio_manager.py:96-101](), [src/agents/portfolio_manager.py:177-185](), [src/main.py:102-130]()

---

## Core Data Models

The portfolio manager uses Pydantic models to enforce structured output from the LLM, ensuring that decisions can be parsed and executed by the backtesting engine or live trading system.

```mermaid
classDiagram
    class PortfolioDecision {
        +Literal action : buy|sell|short|cover|hold
        +int quantity
        +int confidence
        +str reasoning
    }
    
    class PortfolioManagerOutput {
        +dict~str, PortfolioDecision~ decisions
    }
    
    class AgentState {
        +list messages
        +dict data
        +dict metadata
    }

    PortfolioManagerOutput "1" *-- "many" PortfolioDecision : contains
    AgentState ..> PortfolioManagerOutput : produces via LLM
```

| Model | File | Purpose |
|-------|------|---------|
| `PortfolioDecision` | [src/agents/portfolio_manager.py:13-18]() | Defines a single trading action for a ticker. |
| `PortfolioManagerOutput` | [src/agents/portfolio_manager.py:20-21]() | A container for a mapping of tickers to their respective decisions. |
| `AgentState` | [src/graph/state.py:1-10]() | The shared state object passed between nodes in the LangGraph. |

**Sources**: [src/agents/portfolio_manager.py:13-22](), [src/graph/state.py:1-10]()

---

## Signal Aggregation and Processing

Before invoking the LLM, the agent processes raw analyst data into a compressed format. It identifies the corresponding risk data for the current agent instance (supporting both CLI and multi-portfolio frontend flows).

1.  **Risk Data Extraction**: Retrieves `remaining_position_limit` and `current_price` from the `risk_management_agent` output in the `analyst_signals` dictionary. The agent dynamically identifies the correct risk manager ID by checking for suffixes in its own `agent_id`. [src/agents/portfolio_manager.py:40-49]()
2.  **Signal Compression**: The `_compact_signals` helper function filters out full reasoning strings from analysts, keeping only the signal (`sig`) and confidence (`conf`) to save tokens during the final LLM call. [src/agents/portfolio_manager.py:56-64](), [src/agents/portfolio_manager.py:160-174]()
3.  **Max Share Calculation**: Determines the absolute upper bound of shares that can be purchased based on the risk manager's position limits and current price. [src/agents/portfolio_manager.py:50-54]()

**Sources**: [src/agents/portfolio_manager.py:36-64](), [src/agents/portfolio_manager.py:160-174]()

---

## Deterministic Constraint Computation

The `compute_allowed_actions` function calculates valid trades based on the current portfolio state (cash, margin, existing positions) and the limits set by the risk manager. This ensures the LLM only chooses from executable actions.

### Logic Flow for Allowed Actions

```mermaid
flowchart TD
    Start["compute_allowed_actions()"] --> Loop["For each Ticker"]
    Loop --> LongCheck{"Has Long Position?"}
    LongCheck -- Yes --> CanSell["Add 'sell' (qty=long_shares)"]
    LongCheck -- No --> CashCheck{"Has Cash?"}
    CanSell --> CashCheck
    CashCheck -- Yes --> CanBuy["Add 'buy' (qty=min(max_qty, cash//price))"]
    
    CanBuy --> ShortCheck{"Has Short Position?"}
    ShortCheck -- Yes --> CanCover["Add 'cover' (qty=short_shares)"]
    ShortCheck -- No --> MarginCheck{"Has Margin?"}
    CanCover --> MarginCheck
    
    MarginCheck -- Yes --> CanShort["Add 'short' (qty=min(max_qty, available_margin//price))"]
    CanShort --> Hold["Add 'hold' (qty=0)"]
    Hold --> Loop
    Loop -- Done --> Prune["Prune zero-capacity actions"]
    Prune --> Return["Return allowed_actions dict"]
```

### Constraint Rules

| Action | Prerequisite | Quantity Limit Formula |
| :--- | :--- | :--- |
| `buy` | `cash > 0` | `min(max_qty, cash // price)` |
| `sell` | `long_shares > 0` | `long_shares` |
| `short` | `available_margin > 0` | `min(max_qty, available_margin // price)` |
| `cover` | `short_shares > 0` | `short_shares` |
| `hold` | Always valid | `0` |

**Sources**: [src/agents/portfolio_manager.py:96-157]()

---

## LLM-Based Decision Generation

The `generate_trading_decision` function orchestrates the final call to the LLM. It includes optimization logic to compute allowed actions deterministically before prompting the LLM.

1.  **Constraint Computation**: Calls `compute_allowed_actions` to get the strict bounds for each ticker based on portfolio equity, cash, and margin requirements. [src/agents/portfolio_manager.py:189]()
2.  **LLM Invocation**: The agent uses `call_llm` to process the `signals_by_ticker` and `allowed_actions`. [src/agents/portfolio_manager.py:10]()
3.  **Structured Call**: Uses the `PortfolioManagerOutput` Pydantic model to enforce the response schema, which is then serialized into a `HumanMessage` for the graph state. [src/agents/portfolio_manager.py:79-82]()
4.  **Reasoning Display**: If `show_reasoning` is enabled in metadata, the agent uses `show_agent_reasoning` to output the logic behind the decisions to the console or UI. [src/agents/portfolio_manager.py:84-86]()

**Sources**: [src/agents/portfolio_manager.py:70-82](), [src/agents/portfolio_manager.py:177-190]()

---

## Integration with Orchestration

The Portfolio Manager is integrated into the system through both CLI and backend service layers.

### Graph Orchestration

In `src/main.py`, the `create_workflow` function adds the `portfolio_manager` node and connects it to the `risk_management_agent`.

```mermaid
graph LR
    subgraph "Workflow Construction (src/main.py)"
        StartNode["start_node"]
        AnalystA["Analyst A"]
        AnalystB["Analyst B"]
        RiskAgent["risk_management_agent"]
        PortMgr["portfolio_manager"]
        EndNode["END"]

        StartNode --> AnalystA
        StartNode --> AnalystB
        AnalystA --> RiskAgent
        AnalystB --> RiskAgent
        RiskAgent --> PortMgr
        PortMgr --> EndNode
    end
```

### Portfolio Initialization

The portfolio state consumed by the agent is initialized with fields for `cash`, `margin_requirement`, `margin_used`, and per-ticker `positions` and `realized_gains`.

| Field | Description |
| :--- | :--- |
| `cash` | Liquid capital available for long positions. |
| `margin_requirement` | Percentage of value required as collateral for shorts (e.g., 0.5 for 50%). |
| `margin_used` | Total dollar value of margin currently tied up in short positions. |
| `positions` | Map of tickers to `long`, `short`, and `cost_basis` data. |

**Sources**: [src/main.py:100-130](), [src/main.py:146-167](), [app/backend/services/portfolio.py:6-29]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/frontend/src/App.tsx](app/frontend/src/App.tsx)
- [app/frontend/src/components/Flow.tsx](app/frontend/src/components/Flow.tsx)
- [app/frontend/src/components/Layout.tsx](app/frontend/src/components/Layout.tsx)
- [app/frontend/src/components/custom-controls.tsx](app/frontend/src/components/custom-controls.tsx)
- [app/frontend/src/components/ui/sonner.tsx](app/frontend/src/components/ui/sonner.tsx)
- [app/frontend/src/components/ui/table.tsx](app/frontend/src/components/ui/table.tsx)
- [app/frontend/src/data/multi-node-mappings.ts](app/frontend/src/data/multi-node-mappings.ts)
- [app/frontend/src/data/node-mappings.ts](app/frontend/src/data/node-mappings.ts)
- [app/frontend/src/data/sidebar-components.ts](app/frontend/src/data/sidebar-components.ts)
- [app/frontend/src/edges/index.ts](app/frontend/src/edges/index.ts)
- [app/frontend/src/index.css](app/frontend/src/index.css)
- [app/frontend/src/nodes/components/portfolio-manager-node.tsx](app/frontend/src/nodes/components/portfolio-manager-node.tsx)
- [app/frontend/src/nodes/index.ts](app/frontend/src/nodes/index.ts)
- [app/frontend/src/nodes/types.ts](app/frontend/src/nodes/types.ts)

</details>



## Overview

The frontend application is a React/TypeScript single-page application (SPA) that provides a visual flow editor for composing and executing multi-agent investment analysis workflows. Built on React Flow, it enables users to drag-and-drop agent nodes onto a canvas, connect them to form analysis pipelines, and monitor execution in real-time via Server-Sent Events (SSE).

The frontend is organized into six major subsystems, each documented in detail in subsequent pages:

- **[Visual Flow Editor](#5.1)**: React Flow canvas with auto-save, undo/redo, and keyboard shortcuts.
- **[Node System & Components](#5.2)**: Type-safe node components, dynamic agent loading, and multi-node templates (Swarms).
- **[Application Layout & Navigation](#5.3)**: VSCode-style layout with collapsible panels and tab management.
- **[State Management](#5.4)**: Context providers for flow isolation and persistence strategies.
- **[Real-Time Updates](#5.5)**: SSE streaming for live execution progress.
- **[Settings & Configuration](#5.6)**: API key management and model selection interfaces.

This page provides a high-level architectural overview of how these subsystems integrate to form the complete application.

Sources: [app/frontend/src/components/Flow.tsx:1-313](), [app/frontend/src/components/Layout.tsx:1-201]()

---

## Node System Architecture

The frontend implements a type-safe node system where each node type represents a distinct component in the investment analysis workflow. Nodes are created from a sidebar library, placed on a canvas, and connected to form execution graphs.

### Node Type Registry

The system defines core node types registered in the `nodeTypes` object [app/frontend/src/nodes/index.ts:52-59]().

| Node Type | Component | Purpose |
|-----------|-----------|---------|
| `agent-node` | `AgentNode` | Analysis agents (Buffett, Munger, etc.) |
| `portfolio-start-node` | `PortfolioStartNode` | Portfolio input with tickers and positions |
| `stock-analyzer-node` | `StockAnalyzerNode` | Individual stock analysis input |
| `portfolio-manager-node` | `PortfolioManagerNode` | Final decision aggregator and model selector |
| `investment-report-node` | `InvestmentReportNode` | Visual report output node |
| `json-output-node` | `JsonOutputNode` | Raw data output node |

**Node Type Hierarchy**

```mermaid
graph TB
    subgraph "Node Registry [nodes/index.ts]"
        nodeTypes["nodeTypes object"]
    end
    
    subgraph "React Components"
        AgentNode["AgentNode"]
        PortfolioStartNode["PortfolioStartNode"]
        StockAnalyzerNode["StockAnalyzerNode"]
        PortfolioManagerNode["PortfolioManagerNode"]
    end
    
    subgraph "TypeScript Types [nodes/types.ts]"
        AppNode["AppNode (Union Type)"]
        NodeData["Node Data Interface<br/>{name, description, status}"]
    end
    
    nodeTypes --> AgentNode
    nodeTypes --> PortfolioStartNode
    nodeTypes --> StockAnalyzerNode
    nodeTypes --> PortfolioManagerNode
    
    AgentNode --> AppNode
    PortfolioStartNode --> AppNode
    StockAnalyzerNode --> AppNode
    PortfolioManagerNode --> AppNode
    
    AppNode --> NodeData
```

Sources: [app/frontend/src/nodes/index.ts:52-59](), [app/frontend/src/nodes/types.ts:1-13]()

### Node Creation and Mapping

The `node-mappings.ts` module provides a factory system for creating nodes. It maintains a `nodeTypeDefinitionsCache` [app/frontend/src/data/node-mappings.ts:10]() to store `NodeTypeDefinition` objects, which contain `createNode` functions.

Each created node receives a unique ID composed of a base key and a 6-character random suffix generated by `generateUniqueIdSuffix()` [app/frontend/src/data/node-mappings.ts:13-21](). For example, a Buffett node might be `warren_buffett_abc123`.

**Agent Node Generation**

Agent nodes are generated dynamically by fetching the agent configuration from the backend via `getAgents()` [app/frontend/src/data/node-mappings.ts:90](). This allows the UI to automatically support new agents added to the backend `ANALYST_CONFIG`.

Sources: [app/frontend/src/data/node-mappings.ts:1-140]()

---

## Component Library and Sidebar

The sidebar provides a categorized library of components organized into four groups: Start Nodes, Analysts, Swarms, and End Nodes.

### Sidebar Component Groups

**Sidebar Data Flow**

```mermaid
graph LR
    subgraph "Data Source"
        getAgents["getAgents()<br/>(Backend API)"]
    end
    
    subgraph "Sidebar Logic [sidebar-components.ts]"
        getComponentGroups["getComponentGroups()"]
    end
    
    subgraph "UI Categories"
        StartNodes["Start Nodes<br/>(Inputs)"]
        Analysts["Analysts<br/>(AI Agents)"]
        Swarms["Swarms<br/>(Templates)"]
        EndNodes["End Nodes<br/>(Portfolio Manager)"]
    end
    
    getAgents --> getComponentGroups
    getComponentGroups --> StartNodes
    getComponentGroups --> Analysts
    getComponentGroups --> Swarms
    getComponentGroups --> EndNodes
```

Sources: [app/frontend/src/data/sidebar-components.ts:31-74]()

### Multi-Node Templates (Swarms)

Swarms are pre-configured templates defined in `multi-node-mappings.ts` [app/frontend/src/data/multi-node-mappings.ts:14-73](). They allow users to instantiate multiple connected nodes in one action.

| Swarm Name | Primary Nodes |
|------------|---------------|
| **Value Investors** | Graham, Munger, Buffett |
| **Data Wizards** | Technical, Fundamentals, Sentiment, Valuation |
| **Market Mavericks** | Burry, Ackman, Druckenmiller |

Sources: [app/frontend/src/data/multi-node-mappings.ts:1-81]()

---

## Visual Flow Editor

The `Flow` component [app/frontend/src/components/Flow.tsx]() is the heart of the visual editor. It integrates React Flow with the application's persistence and history systems.

### Key Editor Features

- **Auto-Save**: A debounced (1 second) save mechanism [app/frontend/src/components/Flow.tsx:71-88]() that triggers on node/edge changes [app/frontend/src/components/Flow.tsx:92-120]().
- **Undo/Redo**: Managed via `useFlowHistory` [app/frontend/src/components/Flow.tsx:55](), providing a snapshot-based history stack for each flow.
- **Keyboard Shortcuts**: Supports `Cmd+S` for manual save, `Cmd+Z` for undo, and `Cmd+Shift+Z` for redo [app/frontend/src/components/Flow.tsx:198-230]().
- **Theme Integration**: Automatically switches React Flow's `colorMode` between `light` and `dark` based on the system theme [app/frontend/src/components/Flow.tsx:35-38]().

For details, see [Visual Flow Editor](#5.1).

Sources: [app/frontend/src/components/Flow.tsx:1-313]()

---

## Layout Architecture

The `Layout` component [app/frontend/src/components/Layout.tsx]() implements a multi-panel workspace. It uses absolute positioning and a dynamic width calculation system to manage collapsible sidebars.

### Dynamic Panel Management

The layout tracks the width of the `LeftSidebar` and `RightSidebar` to adjust the central `main` content area [app/frontend/src/components/Layout.tsx:34-36]().

**Layout Positioning Logic**

```mermaid
graph TD
    subgraph "Layout State [Layout.tsx]"
        LSW["leftSidebarWidth"]
        RSW["rightSidebarWidth"]
        BPH["bottomPanelHeight"]
    end
    
    subgraph "Positioning [getMainContentStyle]"
        MainLeft["Left: LSW or 0"]
        MainRight["Right: RSW or 0"]
        MainBottom["Bottom: BPH or 0"]
    end
    
    LSW --> MainLeft
    RSW --> MainRight
    BPH --> MainBottom
```

Sources: [app/frontend/src/components/Layout.tsx:65-101]()

Sidebar states (collapsed/expanded) are persisted across sessions using the `SidebarStorageService` [app/frontend/src/components/Layout.tsx:56-62]().

For details, see [Application Layout & Navigation](#5.3).

---

## State & Real-Time Updates

The frontend uses a tiered state management approach:

1.  **Flow Isolation**: `FlowProvider` within `Layout` ensures that different tabs (flows) do not leak state into each other via `FlowContext` [app/frontend/src/components/Layout.tsx:191-197]().
2.  **Node State**: `NodeContext` tracks the execution status, messages, and model selections for individual nodes. For example, `PortfolioManagerNode` updates the context when a user selects a specific LLM using `setAgentModel` [app/frontend/src/nodes/components/portfolio-manager-node.tsx:77-83]().
3.  **Real-Time Streaming**: The system connects to the backend via SSE. As the backend executes the LangGraph workflow, updates are pushed to the UI, updating node statuses like `IN_PROGRESS` or `IDLE` [app/frontend/src/nodes/components/portfolio-manager-node.tsx:37-38]().

For details, see [State Management](#5.4) and [Real-Time Updates](#5.5).

Sources: [app/frontend/src/nodes/components/portfolio-manager-node.tsx:25-38](), [app/frontend/src/components/Layout.tsx:187-200]()

---

# Page: Visual Flow Editor

# Visual Flow Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/frontend/src/components/Flow.tsx](app/frontend/src/components/Flow.tsx)
- [app/frontend/src/components/Layout.tsx](app/frontend/src/components/Layout.tsx)
- [app/frontend/src/components/layout/top-bar.tsx](app/frontend/src/components/layout/top-bar.tsx)
- [app/frontend/src/hooks/use-flow-history.ts](app/frontend/src/hooks/use-flow-history.ts)
- [app/frontend/src/hooks/use-keyboard-shortcuts.ts](app/frontend/src/hooks/use-keyboard-shortcuts.ts)
- [app/frontend/src/hooks/use-node-state.ts](app/frontend/src/hooks/use-node-state.ts)
- [app/frontend/src/hooks/use-resizable.ts](app/frontend/src/hooks/use-resizable.ts)
- [app/frontend/src/index.css](app/frontend/src/index.css)
- [app/frontend/src/services/sidebar-storage.ts](app/frontend/src/services/sidebar-storage.ts)

</details>



This page documents the visual flow editor canvas: the `Flow` component, the `FlowContext` that manages flow state, the `useEnhancedFlowActions` hook that handles complete state persistence, and the supporting infrastructure for node creation, undo/redo history, auto-save, and keyboard shortcuts.

For the individual node types rendered inside the canvas, see **Node System & Components (5.2)**. For the three React contexts that underpin the editor, see **State Management (5.4)**. For how the canvas initiates a hedge-fund run or backtest, see **Real-Time Updates (5.5)**.

---

## Overview

The visual flow editor lets users build agent pipelines by dragging nodes onto a canvas and connecting them with edges. It is built on top of `@xyflow/react` (ReactFlow) and sits inside the tab area of the main `Layout` component.

### Component Architecture

The following diagram illustrates how the visual flow editor components relate to the underlying code entities.

```mermaid
graph TD
    subgraph "Layout.tsx (Provider Tree)"
        RP["ReactFlowProvider"]
        FP["FlowProvider (FlowContext.tsx)"]
        TP["TabsProvider (TabsContext.tsx)"]
        LP["LayoutProvider (LayoutContext.tsx)"]
    end

    subgraph "Tab Management"
        FTC["FlowTabContent.tsx"]
        F["Flow.tsx (ReactFlow Canvas)"]
    end

    subgraph "Logic Hooks"
        EFA["useEnhancedFlowActions.ts"]
        FH["useFlowHistory.ts"]
        KS["useKeyboardShortcuts.ts"]
        UNS["useNodeState.ts"]
    end

    RP --> FP --> TP --> LP
    FTC --> F
    F -->|"Persists state via"| EFA
    F -->|"History via"| FH
    F -->|"Shortcuts via"| KS
    F -->|"Node state via"| UNS
    F -->|"Reads/Writes"| RF["@xyflow/react"]
```
Sources: [app/frontend/src/components/Flow.tsx:1-34](), [app/frontend/src/components/Layout.tsx:187-201]()

---

## `Flow` Component

`Flow` ([app/frontend/src/components/Flow.tsx:34-312]()) is the top-level canvas component. It owns the ReactFlow `nodes` and `edges` state via `useNodesState` and `useEdgesState`, and wires together auto-save, undo/redo, keyboard shortcuts, and connection handling.

### Initialization sequence

```mermaid
sequenceDiagram
    participant FTC as "FlowTabContent.tsx"
    participant FC as "FlowProvider (FlowContext.tsx)"
    participant F as "Flow.tsx"
    participant RF as "ReactFlow Instance"

    FTC->>FC: "loadFlow(flow)"
    FC->>RF: "setNodes / setEdges / setViewport"
    RF->>F: "onInit callback"
    F->>F: "setIsInitialized(true)"
    F->>FH: "takeSnapshot() (initial)"
```
Sources: [app/frontend/src/components/Flow.tsx:232-237](), [app/frontend/src/components/Flow.tsx:163-167]()

### Props and internal state

| Symbol | Type | Purpose |
|--------|------|---------|
| `nodes` | `AppNode[]` | Managed by `useNodesState` [app/frontend/src/components/Flow.tsx:40]() |
| `edges` | `Edge[]` | Managed by `useEdgesState` [app/frontend/src/components/Flow.tsx:41]() |
| `isInitialized` | `boolean` | Prevents saves/snapshots before first render [app/frontend/src/components/Flow.tsx:42]() |
| `autoSaveTimeoutRef` | `RefObject` | Holds the 1s debounce timer [app/frontend/src/components/Flow.tsx:58]() |
| `lastSavedFlowIdRef` | `RefObject` | Guards against cross-flow saves [app/frontend/src/components/Flow.tsx:59]() |
| `colorMode` | `ColorMode` | Derived from `resolvedTheme` via `useTheme` [app/frontend/src/components/Flow.tsx:38]() |

Sources: [app/frontend/src/components/Flow.tsx:35-59]()

---

## Auto-Save

Changes trigger a debounced save via `autoSave`, which calls `saveCurrentFlowWithCompleteState` from `useEnhancedFlowActions` after a **1-second** delay.

### Trigger Logic
Auto-save is only armed when `isInitialized` is `true` and `currentFlowId` is set. When the active flow changes (`currentFlowId` changes), any pending timeout is cancelled immediately to prevent a stale save writing to the wrong flow.

| Change type | Triggers auto-save? | Logic |
|-------------|---------------------|-------|
| Node added | Yes | `change.type === 'add'` [app/frontend/src/components/Flow.tsx:99]() |
| Node removed | Yes | `change.type === 'remove'` [app/frontend/src/components/Flow.tsx:101]() |
| Node position | Yes | Only when `dragging === false` [app/frontend/src/components/Flow.tsx:105]() |
| Edge removed | Yes | `change.type === 'remove'` [app/frontend/src/components/Flow.tsx:130]() |
| Edge added | Yes | Handled in `onConnect` [app/frontend/src/components/Flow.tsx:240]() |

```mermaid
flowchart LR
    A["handleNodesChange / handleEdgesChange / onConnect"] --> B{"isInitialized\n&& currentFlowId?"}
    B -->|"No"| Z["Skip"]
    B -->|"Yes"| C["Capture currentFlowId"]
    C --> D["clearTimeout(autoSaveTimeoutRef)"]
    D --> E["setTimeout 1000ms"]
    E --> F{"Captured ID\n=== currentFlowId?"}
    F -->|"No"| Z
    F -->|"Yes"| G["saveCurrentFlowWithCompleteState()"]
```
Sources: [app/frontend/src/components/Flow.tsx:61-120](), [app/frontend/src/components/Flow.tsx:123-143](), [app/frontend/src/components/Flow.tsx:155-160]()

---

## Undo/Redo History

History is managed by the `useFlowHistory` hook, invoked with the current `flowId` so each flow maintains its own independent history stack [app/frontend/src/hooks/use-flow-history.ts:21-43]().

```typescript
const { takeSnapshot, undo, redo, canUndo, canRedo, clearHistory } = useFlowHistory({ flowId: currentFlowId });
```

Snapshots are taken:
1. Once when `isInitialized` becomes `true` and the canvas is empty ([app/frontend/src/components/Flow.tsx:163-167]()).
2. After every node or edge change, debounced by **500 ms** ([app/frontend/src/components/Flow.tsx:170-178]()).

Keyboard bindings for undo/redo are wired via `useLayoutKeyboardShortcuts` ([app/frontend/src/hooks/use-keyboard-shortcuts.ts:109-130]()). The `useFlowHistory` implementation ensures that UI-only properties (like selection state) are stripped before serialization to avoid redundant snapshots ([app/frontend/src/hooks/use-flow-history.ts:46-59]()).

Sources: [app/frontend/src/components/Flow.tsx:54-57](), [app/frontend/src/hooks/use-flow-history.ts:15-171]()

---

## `FlowStateManager` and Persistence

The system uses a `FlowStateManager` class to isolate node states across different flows and handle persistence.

### Data Flow Space Mapping

This diagram bridges the visual canvas concepts to the persistence functions in the code.

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserAction["User edits node settings"]
        UserSaves["User hits Cmd+S"]
        AutoSave["System auto-saves"]
    end

    subgraph "Code Entity Space"
        UNS["useNodeState.ts (useNodeState Hook)"]
        FSM["FlowStateManager (Class)"]
        EFA["useEnhancedFlowActions.ts (Hook)"]
        FC["FlowContext.tsx (Provider)"]
    end

    UserAction --> UNS
    UNS --> FSM
    UserSaves --> EFA
    AutoSave --> EFA
    EFA --> FC
```
Sources: [app/frontend/src/hooks/use-node-state.ts:7-135](), [app/frontend/src/hooks/use-enhanced-flow-actions.ts:21-72]()

### `FlowStateManager` Implementation
This manager ([app/frontend/src/hooks/use-node-state.ts:7-132]()) handles state isolation:
- **Composite Keys**: Generates keys using `${flowId}:${nodeId}` to prevent state leakage between flows ([app/frontend/src/hooks/use-node-state.ts:28-30]()).
- **State Access**: Provides methods like `getNodeState` and `setNodeState` that are reactive via `addStateChangeListener` ([app/frontend/src/hooks/use-node-state.ts:33-48]()).
- **Flow Isolation**: When the current flow ID changes, it notifies listeners to trigger a state refresh in the UI ([app/frontend/src/hooks/use-node-state.ts:14-21]()).

Sources: [app/frontend/src/hooks/use-node-state.ts:1-180]()

---

## Keyboard Shortcuts

Shortcuts are managed through `useKeyboardShortcuts` and specific convenience hooks.

### Layout Shortcuts
Defined in `Layout.tsx` ([app/frontend/src/components/Layout.tsx:44-53]()) and implemented in `useLayoutKeyboardShortcuts` ([app/frontend/src/hooks/use-keyboard-shortcuts.ts:68-165]()):

| Shortcut | Action | Code Function |
|----------|--------|---------------|
| `Cmd+B` | Toggle Left Sidebar | `setIsLeftCollapsed` [app/frontend/src/hooks/use-keyboard-shortcuts.ts:89-96]() |
| `Cmd+I` | Toggle Right Sidebar | `setIsRightCollapsed` [app/frontend/src/hooks/use-keyboard-shortcuts.ts:78-85]() |
| `Cmd+J` | Toggle Bottom Panel | `toggleBottomPanel` [app/frontend/src/hooks/use-keyboard-shortcuts.ts:133-141]() |
| `Cmd+0` | Fit View | `reactFlowInstance.fitView` [app/frontend/src/hooks/use-keyboard-shortcuts.ts:99-107]() |
| `Cmd+,` | Open Settings | `handleSettingsClick` [app/frontend/src/hooks/use-keyboard-shortcuts.ts:155-161]() |

### Canvas Shortcuts
Defined in `Flow.tsx` ([app/frontend/src/components/Flow.tsx:198-230]()):

| Shortcut | Action | Code Function |
|----------|--------|---------------|
| `Cmd+S` | Manual Save | `saveCurrentFlowWithCompleteState` [app/frontend/src/hooks/use-keyboard-shortcuts.ts:54-62]() |
| `Cmd+Z` | Undo | `undo` (from `useFlowHistory`) [app/frontend/src/hooks/use-keyboard-shortcuts.ts:110-118]() |
| `Cmd+Shift+Z` | Redo | `redo` (from `useFlowHistory`) [app/frontend/src/hooks/use-keyboard-shortcuts.ts:121-130]() |

Sources: [app/frontend/src/hooks/use-keyboard-shortcuts.ts:1-165]()

---

## Panel Manipulation & Resizing

The UI provides flexible sidebars and a bottom panel that can be collapsed or resized.

- **Resizing**: The `useResizable` hook ([app/frontend/src/hooks/use-resizable.ts:13-93]()) handles mouse events for horizontal (sidebars) and vertical (bottom panel) dragging. It uses a `ref` for immediate drag tracking to ensure smooth movement ([app/frontend/src/hooks/use-resizable.ts:27-41]()).
- **Persistence**: Sidebar collapsed states are persisted to `localStorage` via the `SidebarStorageService` ([app/frontend/src/services/sidebar-storage.ts:7-129]()).
- **Dynamic Layout**: The `Layout` component calculates absolute positioning for the main canvas based on the current widths of the sidebars and the height of the bottom panel ([app/frontend/src/components/Layout.tsx:65-101]()).

Sources: [app/frontend/src/components/Layout.tsx:24-101](), [app/frontend/src/hooks/use-resizable.ts:1-93](), [app/frontend/src/services/sidebar-storage.ts:1-129]()

---

## Theme and Styling

The editor uses a theme-aware CSS architecture defined in `index.css`.

- **Variables**: Light and dark mode variables are defined for `--node-bg`, `--node-border`, and `--node-border-selected` ([app/frontend/src/index.css:24-104]()).
- **Custom Utilities**: Utility classes like `.bg-node` and `.border-node-selected` use these variables to ensure the canvas matches the application theme ([app/frontend/src/index.css:148-167]()).
- **ReactFlow Integration**: The `colorMode` prop in the `Flow` component is dynamically updated based on the `resolvedTheme` from `next-themes` ([app/frontend/src/components/Flow.tsx:38]()).

Sources: [app/frontend/src/index.css:1-200](), [app/frontend/src/components/Flow.tsx:35-43]()

---

# Page: Node System & Components

# Node System & Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/frontend/src/components/ui/table.tsx](app/frontend/src/components/ui/table.tsx)
- [app/frontend/src/contexts/layout-context.tsx](app/frontend/src/contexts/layout-context.tsx)
- [app/frontend/src/data/multi-node-mappings.ts](app/frontend/src/data/multi-node-mappings.ts)
- [app/frontend/src/data/node-mappings.ts](app/frontend/src/data/node-mappings.ts)
- [app/frontend/src/data/sidebar-components.ts](app/frontend/src/data/sidebar-components.ts)
- [app/frontend/src/edges/index.ts](app/frontend/src/edges/index.ts)
- [app/frontend/src/hooks/use-output-node-connection.ts](app/frontend/src/hooks/use-output-node-connection.ts)
- [app/frontend/src/nodes/components/agent-node.tsx](app/frontend/src/nodes/components/agent-node.tsx)
- [app/frontend/src/nodes/components/investment-report-node.tsx](app/frontend/src/nodes/components/investment-report-node.tsx)
- [app/frontend/src/nodes/components/json-output-node.tsx](app/frontend/src/nodes/components/json-output-node.tsx)
- [app/frontend/src/nodes/components/node-shell.tsx](app/frontend/src/nodes/components/node-shell.tsx)
- [app/frontend/src/nodes/components/output-node-status.tsx](app/frontend/src/nodes/components/output-node-status.tsx)
- [app/frontend/src/nodes/components/portfolio-manager-node.tsx](app/frontend/src/nodes/components/portfolio-manager-node.tsx)
- [app/frontend/src/nodes/components/portfolio-start-node.tsx](app/frontend/src/nodes/components/portfolio-start-node.tsx)
- [app/frontend/src/nodes/components/stock-analyzer-node.tsx](app/frontend/src/nodes/components/stock-analyzer-node.tsx)
- [app/frontend/src/nodes/index.ts](app/frontend/src/nodes/index.ts)
- [app/frontend/src/nodes/types.ts](app/frontend/src/nodes/types.ts)
- [app/frontend/src/nodes/utils.ts](app/frontend/src/nodes/utils.ts)

</details>



This page documents the frontend node system: the `nodeTypes` registry, the `NodeShell` wrapper, each concrete node component, the graph traversal logic used to dispatch runs, and the output dialogs.

---

## Node Type Registry

All node components are registered in a single `nodeTypes` map passed to `@xyflow/react`. This is the authoritative lookup table that maps a string key (stored on each node's `type` field) to its React component.

**Node type registry**

```mermaid
graph LR
  Registry["nodeTypes\n(app/frontend/src/nodes/index.ts)"]
  Registry -->|"'agent-node'"| AgentNode["AgentNode"]
  Registry -->|"'portfolio-manager-node'"| PMN["PortfolioManagerNode"]
  Registry -->|"'portfolio-start-node'"| PSN["PortfolioStartNode"]
  Registry -->|"'stock-analyzer-node'"| SAN["StockAnalyzerNode"]
  Registry -->|"'investment-report-node'"| IRN["InvestmentReportNode"]
  Registry -->|"'json-output-node'"| JON["JsonOutputNode"]
```

Sources: [app/frontend/src/nodes/index.ts:52-59]()

---

## TypeScript Node Types

Each node type has a corresponding TypeScript alias defined in `types.ts`. All share a consistent `data` shape including `name`, `description`, and `status`.

| Type alias | ReactFlow type key | Role |
|---|---|---|
| `AgentNode` | `'agent-node'` | Analyst agent (any backend analyst) |
| `PortfolioManagerNode` | `'portfolio-manager-node'` | Terminal decision node |
| `PortfolioStartNode` | `'portfolio-start-node'` | Entry point with portfolio positions |
| `StockAnalyzerNode` | `'stock-analyzer-node'` | Entry point with ticker list |
| `InvestmentReportNode` | `'investment-report-node'` | Report output |
| `JsonOutputNode` | `'json-output-node'` | JSON output |
| `AppNode` | — | Union of all the above plus `BuiltInNode` |

Sources: [app/frontend/src/nodes/types.ts:6-12]()

---

## NodeShell — Universal Node Wrapper

`NodeShell` is the shared structural component that all node types use. It provides a consistent card layout, connection handles, status-driven visual feedback, and an animated border for in-progress state.

**NodeShell structure**

```mermaid
graph TD
  NS["NodeShell"]
  NS --> LH["Handle (target, Left)\nshown if hasLeftHandle=true"]
  NS --> Card["Card\n(bg-node, rounded-lg)"]
  Card --> CH["CardHeader\nicon + name"]
  Card --> Desc["description text\n(if description prop set)"]
  Card --> Children["children slot\n(node-specific content)"]
  NS --> RH["Handle (source, Right)\nshown if hasRightHandle=true"]
  NS --> AB["animated-border-container\nshown if status=IN_PROGRESS"]
```

### Props

| Prop | Type | Default | Description |
|---|---|---|---|
| `id` | `string` | — | Node ID, written as `data-id` and `data-nodeid` on the outer div |
| `icon` | `ReactNode` | — | Icon rendered in the card header |
| `iconColor` | `string` | — | CSS class for icon; overridden by `gradient-animation` while `IN_PROGRESS` |
| `hasLeftHandle` | `boolean` | `true` | Whether to render the incoming connection handle |
| `hasRightHandle` | `boolean` | `true` | Whether to render the outgoing connection handle |
| `status` | `string` | `'IDLE'` | Drives animated border and icon animation |
| `width` | `string` | `'w-64'` | Tailwind width class |

When `status === 'IN_PROGRESS'`, the wrapper receives the `node-in-progress` CSS class and a child `<div className="animated-border-container">` is rendered to produce the animated border effect.

Sources: [app/frontend/src/nodes/components/node-shell.tsx:21-89]()

---

## Node Status Utilities

`app/frontend/src/nodes/utils.ts` defines the helper used by every node to select the correct visual state. `getStatusColor(status)` returns a Tailwind background class:

| Status | CSS class |
|---|---|
| `IN_PROGRESS` | `bg-amber-500 dark:bg-amber-80` |
| `ERROR` | `bg-red-500 dark:bg-red-800` |
| `IDLE` / `COMPLETE` | `bg-node` |

Sources: [app/frontend/src/nodes/utils.ts:1-17]()

---

## AgentNode

`AgentNode` is the visual representation for any analyst agent. It is a generic component; the specific agent it represents is determined by its `id` (which encodes the agent key plus a 6-character suffix) and its `data.name`.

**AgentNode internal structure**

```mermaid
flowchart TD
  AN["AgentNode\n(agent-node.tsx)"]
  AN --> NS["NodeShell\nhasLeftHandle=true, hasRightHandle=true"]
  AN --> NDX["NodeContext.getAgentNodeDataForFlow()\nreads status, message, ticker, messages"]
  AN --> MS["useNodeState\nselectedModel, availableModels"]
  AN --> MC["NodeContext.setAgentModel()\nsyncs model to context on change"]
  NS --> StatusBadge["status badge\n(gradient-animation if IN_PROGRESS)"]
  NS --> Accordion["Accordion 'Advanced'\ncontains ModelSelector"]
  NS --> AOD["AgentOutputDialog\n(rendered, triggered by Output footer click)"]
```

### Key behaviors

- **Status display**: reads `agentNodeData[id].status` from `NodeContext`. The status badge animates with `gradient-animation` while `IN_PROGRESS`. [app/frontend/src/nodes/components/agent-node.tsx:28-37]()
- **Model selection**: an `<Accordion>` labeled "Advanced" holds a `ModelSelector`. The selected model is written to `NodeContext` via `setAgentModel(flowId, id, selectedModel)`. [app/frontend/src/nodes/components/agent-node.tsx:60-70]()
- **Output access**: contains an `AgentOutputDialog` that provides a detailed view of the agent's specific reasoning and logs. [app/frontend/src/nodes/components/agent-node.tsx:137-143]()

Sources: [app/frontend/src/nodes/components/agent-node.tsx:18-147]()

---

## PortfolioManagerNode

`PortfolioManagerNode` is a terminal node — it has no right-side (outgoing) handle (`hasRightHandle={false}`). It displays the final portfolio decision and opens the `InvestmentReportDialog`.

**PortfolioManagerNode data flow**

```mermaid
flowchart LR
  PMN["PortfolioManagerNode"]
  PMN --> NC1["NodeContext.getAgentNodeDataForFlow()\nstatus, messages"]
  PMN --> NC2["NodeContext.getOutputNodeDataForFlow()\ndecisions, analyst_signals, current_prices"]
  PMN --> ONC["useOutputNodeConnection(id)\nderives connectedAgentIds"]
  PMN --> MS["ModelSelector\n(visible at top level, no accordion)"]
  PMN --> IRD["InvestmentReportDialog\nopened when outputNodeData exists"]
```

- The "View Investment Report" button only appears when `getOutputNodeDataForFlow` returns a non-null value. [app/frontend/src/nodes/components/portfolio-manager-node.tsx:127-135]()
- `connectedAgentIds` (a `Set<string>`) is passed to `InvestmentReportDialog` to filter which agent signals are displayed. [app/frontend/src/nodes/components/portfolio-manager-node.tsx:92-154]()
- Model selection follows the same `setAgentModel` / `getAgentModel` pattern as `AgentNode`, but the selector is always visible. [app/frontend/src/nodes/components/portfolio-manager-node.tsx:77-87]()

Sources: [app/frontend/src/nodes/components/portfolio-manager-node.tsx:19-159]()

---

## Entry Point Nodes: PortfolioStartNode and StockAnalyzerNode

These two nodes are the execution entry points for the flow. They initiate runs by performing a DFS over the canvas graph and dispatching to either `runFlow` or `runBacktest` from the `useFlowConnection` hook.

### Comparison

| Feature | `PortfolioStartNode` | `StockAnalyzerNode` |
|---|---|---|
| ReactFlow type | `'portfolio-start-node'` | `'stock-analyzer-node'` |
| Left handle | none | none |
| Primary input | Portfolio positions (ticker, quantity, price) | Comma-separated tickers string |
| Run modes | Single Run, Backtest | Single Run, Backtest |
| Keyboard shortcut | Cmd/Ctrl+Enter | Cmd/Ctrl+Enter |

Both nodes share `hasLeftHandle={false}` (no incoming edges) and use `useFlowConnection` for execution state. [app/frontend/src/nodes/components/portfolio-start-node.tsx:29-73](), [app/frontend/src/nodes/components/stock-analyzer-node.tsx:30-73]()

### DFS Graph Traversal

When the user clicks Run, both nodes execute a depth-first search to determine which downstream nodes and edges to include in the request.

**DFS traversal and dispatch**

```mermaid
flowchart TD
  Play["handlePlay()"]
  Play --> GetGraph["getNodes() + getEdges()\nfrom useReactFlow()"]
  GetGraph --> DFS["DFS from id\n(portfolio-start-node or stock-analyzer-node)"]
  DFS --> ReachableNodes["reachableNodes: Set of all\ndownstream node IDs"]
  ReachableNodes --> AgentNodes["agentNodes = allNodes\nfiltered by reachableNodes"]
  ReachableNodes --> ValidEdges["validEdges = edges where\nboth source and target in reachableNodeIds"]
  AgentNodes --> CollectModels["getAllAgentModels(flowId)\nfor each agentNode.id"]
  CollectModels --> AgentModels["agentModels[]\n{ agent_id, model_name, model_provider }"]
  AgentModels --> Dispatch{runMode}
  ValidEdges --> Dispatch
  Dispatch -->|backtest| RB["runBacktest({ tickers, graph_nodes,\ngraph_edges, agent_models })"]
  Dispatch -->|single| RF["runFlow({ tickers, graph_nodes,\ngraph_edges, agent_models })"]
```

The graph structure (`graph_nodes`, `graph_edges`) is sent to the backend, allowing it to reconstruct the agent pipeline dynamically.

Sources: [app/frontend/src/nodes/components/portfolio-start-node.tsx:140-256](), [app/frontend/src/nodes/components/stock-analyzer-node.tsx:132-234]()

---

## Output Nodes

`InvestmentReportNode` and `JsonOutputNode` serve as specialized sinks for analysis data.

- **InvestmentReportNode**: Uses `useOutputNodeConnection` to track if processing is happening and provides a status badge. [app/frontend/src/nodes/components/investment-report-node.tsx:30-31]()
- **JsonOutputNode**: Includes a "Save to File" checkbox that, when enabled, automatically calls `api.saveJsonFile` via the backend when new output is available. [app/frontend/src/nodes/components/json-output-node.tsx:37-41]()

Sources: [app/frontend/src/nodes/components/investment-report-node.tsx:14-75](), [app/frontend/src/nodes/components/json-output-node.tsx:16-121]()

---

## Node Creation & ID Scheme

`app/frontend/src/data/node-mappings.ts` creates new node instances when the user drags a component from the sidebar.

**Node ID format**: `<base_key>_<6-char-suffix>` e.g. `warren_buffett_abc123`. The 6-character suffix is generated by `generateUniqueIdSuffix()`. [app/frontend/src/data/node-mappings.ts:13-21]()

**Node creation pipeline**

```mermaid
flowchart LR
  Sidebar["ComponentList\n(sidebar drag/click)"]
  Sidebar -->|"componentName"| GND["getNodeTypeDefinition(componentName)"]
  GND --> Cache{"nodeTypeDefinitionsCache\nnull?"}
  Cache -->|"yes"| API["getAgents()\nfetch from backend"]
  API --> Build["build agentNodeDefinitions\nfrom Agent[]"]
  Build --> Merge["merge with\nbaseNodeTypeDefinitions"]
  Cache -->|"no"| HIT["return cached\ndefinitions"]
  Merge --> Def["NodeTypeDefinition\n{ createNode(position) }"]
  HIT --> Def
  Def --> NewNode["AppNode with\nid, type, position, data"]
```

Sources: [app/frontend/src/data/node-mappings.ts:85-116]()

---

## Swarm (Multi-Node) Templates

`app/frontend/src/data/multi-node-mappings.ts` defines preset "swarm" templates that drop a coordinated group of nodes and edges onto the canvas.

| Swarm name | Description |
|---|---|
| `"Value Investors"` | Connects Graham, Munger, and Buffett analysts to a Portfolio Manager. |
| `"Data Wizards"` | Connects Technical, Fundamentals, Sentiment, and Valuation analysts. |
| `"Market Mavericks"` | Connects Burry, Ackman, and Druckenmiller analysts. |

Each template definition specifies the `componentName` and its `offsetX`/`offsetY` relative to the drop point. [app/frontend/src/data/multi-node-mappings.ts:1-72]()

Sources: [app/frontend/src/data/multi-node-mappings.ts:1-81]()

---

# Page: Application Layout & Navigation

# Application Layout & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/frontend/src/components/Flow.tsx](app/frontend/src/components/Flow.tsx)
- [app/frontend/src/components/Layout.tsx](app/frontend/src/components/Layout.tsx)
- [app/frontend/src/components/panels/bottom/bottom-panel.tsx](app/frontend/src/components/panels/bottom/bottom-panel.tsx)
- [app/frontend/src/components/panels/bottom/tabs/output-tab.tsx](app/frontend/src/components/panels/bottom/tabs/output-tab.tsx)
- [app/frontend/src/components/panels/left/flow-edit-dialog.tsx](app/frontend/src/components/panels/left/flow-edit-dialog.tsx)
- [app/frontend/src/components/panels/left/flow-item-group.tsx](app/frontend/src/components/panels/left/flow-item-group.tsx)
- [app/frontend/src/components/panels/left/flow-item.tsx](app/frontend/src/components/panels/left/flow-item.tsx)
- [app/frontend/src/components/panels/left/flow-list.tsx](app/frontend/src/components/panels/left/flow-list.tsx)
- [app/frontend/src/components/panels/left/left-sidebar.tsx](app/frontend/src/components/panels/left/left-sidebar.tsx)
- [app/frontend/src/components/panels/right/component-item-group.tsx](app/frontend/src/components/panels/right/component-item-group.tsx)
- [app/frontend/src/components/panels/right/component-item.tsx](app/frontend/src/components/panels/right/component-item.tsx)
- [app/frontend/src/components/panels/right/component-list.tsx](app/frontend/src/components/panels/right/component-list.tsx)
- [app/frontend/src/components/panels/right/right-sidebar.tsx](app/frontend/src/components/panels/right/right-sidebar.tsx)
- [app/frontend/src/components/panels/search-box.tsx](app/frontend/src/components/panels/search-box.tsx)
- [app/frontend/src/components/tabs/tab-bar.tsx](app/frontend/src/components/tabs/tab-bar.tsx)
- [app/frontend/src/components/tabs/tab-content.tsx](app/frontend/src/components/tabs/tab-content.tsx)
- [app/frontend/src/contexts/tabs-context.tsx](app/frontend/src/contexts/tabs-context.tsx)
- [app/frontend/src/index.css](app/frontend/src/index.css)
- [app/frontend/src/services/tab-service.ts](app/frontend/src/services/tab-service.ts)

</details>



This page documents the structural shell of the React frontend: how panels are arranged, how flows open as tabs, how sidebar and panel visibility is controlled, and how state is persisted. It covers the `Layout`-level component hierarchy down to individual sidebar items and tab mechanics.

For information about the flow canvas that occupies the main content area inside a tab, see [Visual Flow Editor (5.1)](). For the node types rendered on that canvas, see [Node System & Components (5.2)](). For the context providers that manage flow and node data, see [State Management (5.4)]().

---

## Overall Layout Structure

The application uses a four-region layout: a left sidebar, a right sidebar, a bottom panel, and a central content area that hosts a tab bar and the active tab's content. Each region is independently collapsible and resizable. The layout uses absolute positioning for its primary containers to allow for smooth transitions and precise panel overlap management [app/frontend/src/components/Layout.tsx:104-179]().

**Application Layout Regions and Entity Mapping**

```mermaid
graph TD
    subgraph "Layout [app/frontend/src/components/Layout.tsx]"
        TP["TopBar (layout/top-bar.tsx)"]
        subgraph "Main Container"
            LS["LeftSidebar (panels/left/left-sidebar.tsx)"]
            subgraph "Center Column"
                TB["TabBar (tabs/tab-bar.tsx)"]
                TC["TabContent (tabs/tab-content.tsx)"]
            end
            RS["RightSidebar (panels/right/right-sidebar.tsx)"]
        end
        BP["BottomPanel (panels/bottom/bottom-panel.tsx)"]
    end

    TC -- "renders" --> F["Flow (Flow.tsx)"]
    LS -- "manages" --> FL["FlowList (panels/left/flow-list.tsx)"]
    RS -- "manages" --> CL["ComponentList (panels/right/component-list.tsx)"]
```

Sources: [app/frontend/src/components/Layout.tsx:103-180](), [app/frontend/src/components/panels/left/left-sidebar.tsx:17-101](), [app/frontend/src/components/panels/right/right-sidebar.tsx:17-97](), [app/frontend/src/components/tabs/tab-bar.tsx:23-171](), [app/frontend/src/components/tabs/tab-content.tsx:11-84]()

---

## Context Providers

The `Layout` component wraps the application in several specialized providers to manage global state and UI behavior:

| Provider | File | Responsibility |
|---|---|---|
| `LayoutProvider` | `contexts/layout-context.tsx` | Bottom panel collapsed state + current bottom tab selection. |
| `TabsProvider` | `contexts/tabs-context.tsx` | Open tabs, active tab, tab CRUD, and `localStorage` persistence. |
| `FlowProvider` | `contexts/flow-context.tsx` | Global flow state, including the active `reactFlowInstance`. |
| `SidebarProvider` | `components/ui/sidebar.tsx` | Low-level sidebar primitive state [app/frontend/src/components/Layout.tsx:189](). |

`LayoutProvider` handles the bottom panel's collapsed/expanded state [app/frontend/src/components/Layout.tsx:22](). Left and right sidebar collapse state is managed locally in `LayoutContent` and persisted via `SidebarStorageService` [app/frontend/src/components/Layout.tsx:25-31]().

Sources: [app/frontend/src/components/Layout.tsx:187-201](), [app/frontend/src/components/Layout.tsx:20-22]()

---

## TopBar & Keyboard Navigation

`TopBar` ([app/frontend/src/components/layout/top-bar.tsx]()) renders icon buttons to control panel visibility. Navigation is augmented by the `useLayoutKeyboardShortcuts` hook [app/frontend/src/components/Layout.tsx:44-53]().

| Action | Icon | Shortcut | Function Site |
|---|---|---|---|
| Toggle Left Sidebar | `PanelLeft` | `⌘B` | `setIsLeftCollapsed` [app/frontend/src/components/Layout.tsx:46]() |
| Toggle Right Sidebar | `PanelRight` | `⌘I` | `setIsRightCollapsed` [app/frontend/src/components/Layout.tsx:45]() |
| Toggle Bottom Panel | `PanelBottom` | `⌘J` | `toggleBottomPanel` [app/frontend/src/components/Layout.tsx:51]() |
| Fit View | - | `⌘O` | `reactFlowInstance.fitView` [app/frontend/src/components/Layout.tsx:47]() |
| Settings | `Settings` | `Shift+⌘J` | `handleSettingsClick` [app/frontend/src/components/Layout.tsx:52]() |

Sources: [app/frontend/src/components/Layout.tsx:44-53](), [app/frontend/src/components/layout/top-bar.tsx:16]()

---

## Left Sidebar

### Structure
`LeftSidebar` ([app/frontend/src/components/panels/left/left-sidebar.tsx]()) is a resizable panel defaulting to 280px wide [app/frontend/src/components/panels/left/left-sidebar.tsx:23](). It uses the `useResizable` hook to compute drag width [app/frontend/src/components/panels/left/left-sidebar.tsx:22-27]().

### Flow Management
The sidebar utilizes `useFlowManagementTabs` to handle flow-related operations [app/frontend/src/components/panels/left/left-sidebar.tsx:35-53]():
- **Grouping**: `FlowList` ([app/frontend/src/components/panels/left/flow-list.tsx]()) divides flows into "Recent Flows" and "Templates" [app/frontend/src/components/panels/left/flow-list.tsx:73-95]().
- **Active State**: A flow is marked as active if it matches the `activeTabId` from `TabsContext` [app/frontend/src/components/panels/left/flow-list.tsx:40-52]().
- **FlowItem**: Individual entries show metadata, tags, and a `Zap` icon if an SSE connection is active for that flow [app/frontend/src/components/panels/left/flow-item.tsx:34-36](), [app/frontend/src/components/panels/left/flow-item.tsx:142-147]().

Sources: [app/frontend/src/components/panels/left/left-sidebar.tsx:17-101](), [app/frontend/src/components/panels/left/flow-list.tsx:1-114](), [app/frontend/src/components/panels/left/flow-item.tsx:1-201]()

---

## Right Sidebar

`RightSidebar` ([app/frontend/src/components/panels/right/right-sidebar.tsx]()) serves as the component palette for the flow editor.

- **Component Groups**: Fetches available components (Agents, Tools) via `getComponentGroups()` [app/frontend/src/components/panels/right/right-sidebar.tsx:43]().
- **Quick Add**: `ComponentItem` provides a `Plus` button on hover to add the node to the canvas without requiring a drag-and-drop gesture [app/frontend/src/components/panels/right/component-item.tsx:53-63]().
- **Resizing**: Resizable from the left edge via `useResizable` [app/frontend/src/components/panels/right/right-sidebar.tsx:22-27]().

Sources: [app/frontend/src/components/panels/right/right-sidebar.tsx:1-97](), [app/frontend/src/components/panels/right/component-item.tsx:1-66]()

---

## Bottom Panel

`BottomPanel` ([app/frontend/src/components/panels/bottom/bottom-panel.tsx]()) is a vertically resizable area at the base of the layout.

- **Tabs**: Supports multiple tabs, primarily hosting the `OutputTab` for execution logs [app/frontend/src/components/panels/bottom/bottom-panel.tsx:64-74]().
- **Visibility**: Managed by `LayoutContext` and animated via CSS transforms in the main `Layout` [app/frontend/src/components/Layout.tsx:165-168]().
- **Resizing**: Resizable from the top edge with a `cursor-ns-resize` handle [app/frontend/src/components/panels/bottom/bottom-panel.tsx:55-60]().

Sources: [app/frontend/src/components/panels/bottom/bottom-panel.tsx:1-99](), [app/frontend/src/components/Layout.tsx:164-178]()

---

## Tab System

The application uses a tab-based navigation system managed by `TabsContext`.

### Tab Bar and Drag-and-Drop
`TabBar` ([app/frontend/src/components/tabs/tab-bar.tsx]()) allows switching between open flows and settings.
- **Active State**: Indicated by a bottom accent bar using the `--tab-accent` CSS variable [app/frontend/src/components/tabs/tab-bar.tsx:111-116]().
- **Reordering**: Supports native drag-and-drop reordering via `reorderTabs` [app/frontend/src/components/tabs/tab-bar.tsx:51-60]().

### Tab Content Restoration
`TabContent` ([app/frontend/src/components/tabs/tab-content.tsx]()) handles the rendering of the active tab. If a tab's content is missing (e.g., after a page refresh), it uses `TabService.restoreTab()` to re-instantiate the view [app/frontend/src/components/tabs/tab-content.tsx:17-40]().

**Tab Interaction Flow**

```mermaid
sequenceDiagram
    participant U as User
    participant LS as LeftSidebar (panels/left/left-sidebar.tsx)
    participant TC as TabsContext (contexts/tabs-context.tsx)
    participant TS as TabService (services/tab-service.ts)
    participant TCont as TabContent (tabs/tab-content.tsx)

    U->>LS: Click Flow Item (handleOpenFlowInTab)
    LS->>TC: openTab(flowData)
    TC->>TC: Check if tab exists
    TC->>TC: Set activeTabId
    TCont->>TCont: Detect activeTab.content is null (restoration)
    TCont->>TS: restoreTab(metadata)
    TS-->>TCont: Return ReactNode (Flow or Settings)
    TCont->>U: Render Tab Content
```

Sources: [app/frontend/src/components/tabs/tab-bar.tsx:1-171](), [app/frontend/src/components/tabs/tab-content.tsx:1-84](), [app/frontend/src/services/tab-service.ts:1-68]()

---

## Persistence & Theming

### State Persistence
`SidebarStorageService` manages `localStorage` for sidebar collapse states [app/frontend/src/components/Layout.tsx:25-31](). These states are synchronized via `useEffect` hooks in the `LayoutContent` component [app/frontend/src/components/Layout.tsx:56-62]().

### Theme Variables
The application uses a custom CSS variable system defined in `index.css` for both light and dark modes [app/frontend/src/index.css:6-144]().
- **Tabs**: Specialized variables like `--tab-background`, `--tab-accent`, and `--tab-border` ensure consistent UI across themes [app/frontend/src/index.css:55-65](), [app/frontend/src/index.css:120-130]().
- **React Flow**: The `Flow` component dynamically sets its `colorMode` based on the resolved theme from `next-themes` [app/frontend/src/components/Flow.tsx:35-38]().

Sources: [app/frontend/src/index.css:1-222](), [app/frontend/src/components/Layout.tsx:56-62](), [app/frontend/src/components/Flow.tsx:35-38]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/frontend/src/components/tabs/flow-tab-content.tsx](app/frontend/src/components/tabs/flow-tab-content.tsx)
- [app/frontend/src/contexts/flow-context.tsx](app/frontend/src/contexts/flow-context.tsx)
- [app/frontend/src/contexts/node-context.tsx](app/frontend/src/contexts/node-context.tsx)
- [app/frontend/src/hooks/use-enhanced-flow-actions.ts](app/frontend/src/hooks/use-enhanced-flow-actions.ts)
- [app/frontend/src/hooks/use-flow-management-tabs.ts](app/frontend/src/hooks/use-flow-management-tabs.ts)
- [app/frontend/src/hooks/use-flow-management.ts](app/frontend/src/hooks/use-flow-management.ts)
- [app/frontend/src/nodes/components/agent-output-dialog.tsx](app/frontend/src/nodes/components/agent-output-dialog.tsx)
- [app/frontend/src/services/api.ts](app/frontend/src/services/api.ts)
- [app/frontend/src/services/flow-service.ts](app/frontend/src/services/flow-service.ts)
- [app/frontend/src/types/flow.ts](app/frontend/src/types/flow.ts)
- [app/frontend/src/utils/date-utils.ts](app/frontend/src/utils/date-utils.ts)
- [app/frontend/src/utils/text-utils.ts](app/frontend/src/utils/text-utils.ts)

</details>



This page documents the React context providers that form the state management layer of the AI Hedge Fund frontend: `FlowContext`, `NodeContext`, and `TabsContext`. Each context has a distinct responsibility — canvas lifecycle, per-node runtime data, and tab navigation — and they interact via a set of hooks and service utilities.

---

## Context Provider Hierarchy

All providers are mounted near the application root. `NodeProvider` and `TabsProvider` are independent. `FlowProvider` requires `ReactFlowProvider` from `@xyflow/react` as a parent because it calls `useReactFlow()` internally.

**Diagram: Provider Tree and Context Dependencies**

```mermaid
graph TD
    subgraph "App Root"
        RP["ReactFlowProvider (@xyflow/react)"]
        NP["NodeProvider\napp/frontend/src/contexts/node-context.tsx"]
        TP["TabsProvider\napp/frontend/src/contexts/tabs-context.tsx"]
        FP["FlowProvider\napp/frontend/src/contexts/flow-context.tsx"]
    end

    RP --> FP
    FP --> NP
    NP --> TP
    TP --> Children["Application Components"]

    FP -->|"useReactFlow()"| RP
```

Sources: [app/frontend/src/contexts/flow-context.tsx:35-36](), [app/frontend/src/contexts/node-context.tsx:90-90]()

---

## FlowContext

**File:** `app/frontend/src/contexts/flow-context.tsx`

`FlowContext` manages the canvas-level lifecycle: which flow is currently loaded, its save/load state, and operations that add nodes or groups of nodes to the React Flow canvas.

### State Fields

| Field | Type | Description |
|---|---|---|
| `currentFlowId` | `number \| null` | Database ID of the loaded flow [app/frontend/src/contexts/flow-context.tsx:37]() |
| `currentFlowName` | `string` | Display name shown in the UI [app/frontend/src/contexts/flow-context.tsx:38]() |
| `isUnsaved` | `boolean` | `true` after any canvas modification [app/frontend/src/contexts/flow-context.tsx:39]() |
| `reactFlowInstance` | `ReactFlowInstance` | The live `@xyflow/react` instance [app/frontend/src/contexts/flow-context.tsx:36]() |

### Interface

The `FlowContextType` interface [app/frontend/src/contexts/flow-context.tsx:10-19]() exposes:

| Method | Description |
|---|---|
| `addComponentToFlow` | Routes to node creation based on `isMultiNodeComponent()` [app/frontend/src/contexts/flow-context.tsx:11]() |
| `saveCurrentFlow` | Serializes nodes, edges, and `use-node-state` data; calls `flowService` [app/frontend/src/contexts/flow-context.tsx:75-131]() |
| `loadFlow` | Sets flow ID isolation and restores nodes/edges/viewport [app/frontend/src/contexts/flow-context.tsx:134-188]() |
| `createNewFlow` | Clears canvas and resets `currentFlowId` to `null` [app/frontend/src/contexts/flow-context.tsx:191-214]() |

### Flow Save Data Structure

When `saveCurrentFlow` is called, it collects:

```typescript
const data = {
  nodeStates: nodeInternalStates,  // from use-node-state
  // nodeContextData added by enhanced save functions
};
```

The `nodeContextData` field (runtime data: agent statuses, messages, output) is added by `useEnhancedFlowActions.saveCurrentFlowWithCompleteState` [app/frontend/src/hooks/use-enhanced-flow-actions.ts:21-72]() and by `saveCurrentFlowWithStates` in `useFlowManagement` [app/frontend/src/hooks/use-flow-management.ts:58-109]().

**Diagram: saveCurrentFlow Data Sources**

```mermaid
flowchart LR
    RF["reactFlowInstance\n.getNodes() / .getEdges()"]
    NS["getAllNodeStates()\nuse-node-state hook"]
    NC["exportNodeContextData(flowId)\nNodeContext"]

    RF --> SD["Saved Flow Object\n(flowService.updateFlow)"]
    NS --> SD
    NC -->|"via enhanced hooks"| SD
```

Sources: [app/frontend/src/contexts/flow-context.tsx:75-131](), [app/frontend/src/hooks/use-enhanced-flow-actions.ts:21-72](), [app/frontend/src/hooks/use-flow-management.ts:58-109]()

---

## NodeContext

**File:** `app/frontend/src/contexts/node-context.tsx`

`NodeContext` holds all per-node runtime state: execution status, message history, analysis output, and LLM model selection. It is the primary sink for SSE events arriving from the backend via `api.runHedgeFund`.

### Data Types

**`NodeStatus`** [app/frontend/src/contexts/node-context.tsx:4]()
`'IDLE' | 'IN_PROGRESS' | 'COMPLETE' | 'ERROR'`

**`AgentNodeData`** [app/frontend/src/contexts/node-context.tsx:15-24]() contains `status`, `ticker`, `message`, `messages` history, and `analysis`.

### Flow Isolation via Composite Keys

All per-node data is stored under composite keys of the form `${flowId}:${nodeId}` [app/frontend/src/contexts/node-context.tsx:59-61](). This allows multiple flows to coexist in memory without colliding.

**Diagram: Composite Key Layout in agentNodeData Map**

```mermaid
graph LR
    subgraph "agentNodeData (React state)"
        K1["\"42:warren_buffett\"\n→ AgentNodeData"]
        K2["\"42:technical_analyst\"\n→ AgentNodeData"]
        K3["\"99:warren_buffett\"\n→ AgentNodeData"]
    end

    F1["Flow ID 42"] -->|"prefix"| K1
    F1 -->|"prefix"| K2
    F2["Flow ID 99"] -->|"prefix"| K3
```

Sources: [app/frontend/src/contexts/node-context.tsx:59-61](), [app/frontend/src/contexts/node-context.tsx:91-96]()

### NodeContext Interface

| Method | Description |
|---|---|
| `updateAgentNode` | Updates status and appends to `messages[]` if `timestamp` is present [app/frontend/src/contexts/node-context.tsx:98-163]() |
| `setOutputNodeData` | Sets final decisions and performance metrics for a flow [app/frontend/src/contexts/node-context.tsx:213-221]() |
| `setAgentModel` | Stores LLM selection for a specific node in a specific flow [app/frontend/src/contexts/node-context.tsx:184-200]() |
| `exportNodeContextData` | Serializes runtime data for backend persistence [app/frontend/src/contexts/node-context.tsx:251-277]() |
| `resetAllNodes` | Clears agent and output data for a specific flow [app/frontend/src/contexts/node-context.tsx:238-245]() |

Sources: [app/frontend/src/contexts/node-context.tsx:63-86]()

---

## Tabs Coordination

`TabsContext` tracks open tabs (flows and settings). When a flow tab is loaded via `FlowTabContent`, it calls `loadFlowWithCompleteState` [app/frontend/src/components/tabs/flow-tab-content.tsx:22-53](). This function:
1. Sets the flow ID for node state isolation using `setNodeStateFlowId` [app/frontend/src/components/tabs/flow-tab-content.tsx:27]().
2. Restores internal node configuration (e.g., tickers) via `setNodeInternalState` [app/frontend/src/components/tabs/flow-tab-content.tsx:41]().
3. Intentionally preserves runtime execution data (messages, analysis) unless a new run is explicitly started [app/frontend/src/components/tabs/flow-tab-content.tsx:46-48]().

---

## Cross-Context Interactions

**Diagram: Hook Coordination of Context Interactions**

```mermaid
flowchart TD
    subgraph "Hooks / Services"
        UEF["useEnhancedFlowActions\nuse-enhanced-flow-actions.ts"]
        UFM["useFlowManagementTabs\nuse-flow-management-tabs.ts"]
        API["api.runHedgeFund\nservices/api.ts"]
    end

    subgraph "Contexts"
        FC["FlowContext\nflow-context.tsx"]
        NC["NodeContext\nnode-context.tsx"]
    end

    UFM -->|"saveCurrentFlow()"| FC
    UFM -->|"exportNodeContextData()"| NC

    UEF -->|"saveCurrentFlow()"| FC
    UEF -->|"exportNodeContextData()"| NC

    API -->|"resetAllNodes()\nupdateAgentNode()"| NC
```

Sources: [app/frontend/src/hooks/use-flow-management-tabs.ts:45-111](), [app/frontend/src/hooks/use-enhanced-flow-actions.ts:16-112](), [app/frontend/src/services/api.ts:87-191]()

### State Persistence Strategies

| Context | Persistence Mechanism | What Is Persisted |
|---|---|---|
| `FlowContext` | Backend SQLite (via `flowService`) | Nodes, edges, viewport [app/frontend/src/services/flow-service.ts:62-74]() |
| `NodeContext` | Backend SQLite (via `nodeContextData`) | Agent message history, analysis, and output data [app/frontend/src/hooks/use-enhanced-flow-actions.ts:52-59]() |
| `NodeContext` (models) | Memory / Node State | LLM model selections per node [app/frontend/src/contexts/node-context.tsx:96]() |

Sources: [app/frontend/src/contexts/flow-context.tsx:75-131](), [app/frontend/src/hooks/use-flow-management.ts:58-109]()

---

# Page: Real-Time Updates

# Real-Time Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/models/events.py](app/backend/models/events.py)
- [app/backend/models/schemas.py](app/backend/models/schemas.py)
- [app/backend/routes/hedge_fund.py](app/backend/routes/hedge_fund.py)
- [app/backend/services/graph.py](app/backend/services/graph.py)
- [app/frontend/src/contexts/node-context.tsx](app/frontend/src/contexts/node-context.tsx)
- [app/frontend/src/hooks/use-flow-connection.ts](app/frontend/src/hooks/use-flow-connection.ts)
- [app/frontend/src/nodes/components/agent-output-dialog.tsx](app/frontend/src/nodes/components/agent-output-dialog.tsx)
- [app/frontend/src/services/api.ts](app/frontend/src/services/api.ts)
- [app/frontend/src/services/backtest-api.ts](app/frontend/src/services/backtest-api.ts)
- [app/frontend/src/services/types.ts](app/frontend/src/services/types.ts)
- [app/frontend/src/utils/date-utils.ts](app/frontend/src/utils/date-utils.ts)
- [app/frontend/src/utils/text-utils.ts](app/frontend/src/utils/text-utils.ts)
- [src/utils/progress.py](src/utils/progress.py)

</details>



This page documents how the frontend initiates hedge fund runs and backtest runs, how it consumes the resulting Server-Sent Event (SSE) streams, and how connection state is tracked across multiple concurrent flows. It covers the `api` service object, the `backtestApi` service, the `FlowConnectionManager` singleton, and the `useFlowConnection` hook.

For context on the backend endpoints that produce these streams, see [API Endpoints](#3.4). For the `NodeContext` that stores the parsed results, see [State Management](#5.4). For how nodes trigger execution (DFS graph traversal, button handlers), see [Node System & Components](#5.2).

---

## Overview

The frontend never uses a native `EventSource` object. Instead, it issues a `POST` request (required because the body carries a JSON payload) and then reads the raw `ReadableStream` returned by `fetch` [app/frontend/src/services/api.ts:109-123](). Each chunk is decoded, buffered, and split on `\n\n` to reconstruct individual SSE events [app/frontend/src/services/api.ts:142-146]().

**Diagram: High-Level Communication Flow**

```mermaid
sequenceDiagram
    participant "StockAnalyzerNode / PortfolioStartNode" as Node
    participant "useFlowConnection" as Hook
    participant "api.runHedgeFund / backtestApi.runBacktest" as Service
    participant "POST /hedge-fund/run or /hedge-fund/backtest" as Backend
    participant "FlowConnectionManager" as Manager
    participant "NodeContext" as Context

    Node->>Hook: "runFlow(params) or runBacktest(params)"
    Hook->>Manager: "setConnection(flowId, {state: connecting})"
    Hook->>Service: "call with (params, nodeContext, flowId)"
    Service->>Backend: "POST with JSON body + AbortSignal"
    Backend-->>Service: "StreamingResponse (text/event-stream)"
    Service->>Manager: "setConnection(flowId, {state: connected, abortController})"
    loop "SSE chunks"
        Backend-->>Service: "chunk bytes"
        Service->>Service: "decode + buffer + split on \\n\\n"
        Service->>Context: "updateAgentNode / setOutputNodeData / resetAllNodes"
        Service->>Manager: "setConnection on complete/error"
    end
    Hook->>Node: "re-renders via forceUpdate listener"
```

Sources: [app/frontend/src/hooks/use-flow-connection.ts:115-184](), [app/frontend/src/services/api.ts:87-237](), [app/frontend/src/services/backtest-api.ts:20-170]()

---

## The `api` Service Object

`api` is a plain object exported from `app/frontend/src/services/api.ts`. It exposes four methods:

| Method | HTTP | Endpoint | Returns |
|---|---|---|---|
| `getAgents()` | GET | `/hedge-fund/agents` | `Promise<Agent[]>` |
| `getLanguageModels()` | GET | `/language-models/` | `Promise<LanguageModel[]>` |
| `saveJsonFile(filename, data)` | POST | `/storage/save-json` | `Promise<void>` |
| `runHedgeFund(params, nodeContext, flowId)` | POST | `/hedge-fund/run` | `() => void` (abort fn) |

The base URL is read from `import.meta.env.VITE_API_URL`, falling back to `http://localhost:8000` [app/frontend/src/services/api.ts:10]().

### `runHedgeFund`

`runHedgeFund` is the only method that uses streaming. It accepts a `HedgeFundRequest`, a `NodeContext` reference, and an optional `flowId`. It returns an abort function that callers use to cancel the request [app/frontend/src/services/api.ts:87-91]().

Key behaviors:
- Creates an `AbortController`; its `signal` is passed to `fetch` [app/frontend/src/services/api.ts:105-116]().
- The `tickers` field is coerced from a comma-separated string to `string[]` if needed [app/frontend/src/services/api.ts:93-95]().
- Reads the raw `ReadableStream` via `response.body?.getReader()` [app/frontend/src/services/api.ts:123]().
- Accumulates bytes in a `buffer` string; splits on `\n\n` to get complete SSE events [app/frontend/src/services/api.ts:142-146]().
- Parses each event with two regexes: `/^event: (.+)$/m` and `/^data: (.+)$/m` [app/frontend/src/services/api.ts:154-155]().

Sources: [app/frontend/src/services/api.ts:87-160]()

---

## SSE Event Types

The backend emits four named event types, defined as Pydantic models in `app/backend/models/events.py`. Both `/hedge-fund/run` and `/hedge-fund/backtest` use the same envelope format [app/backend/models/events.py:10-13]().

**SSE wire format:**
```
event: <type>
data: <JSON string>

```

### Event handling in `api.runHedgeFund`

| `event` type | Frontend action |
|---|---|
| `start` | Calls `nodeContext.resetAllNodes(flowId)` [app/frontend/src/services/api.ts:167]() |
| `progress` | Calls `nodeContext.updateAgentNode(flowId, uniqueNodeId, {...})` with `status`, `ticker`, `message`, `analysis`, `timestamp` [app/frontend/src/services/api.ts:185-191]() |
| `complete` | Calls `nodeContext.setOutputNodeData(flowId, data)`, marks nodes `COMPLETE`, updates manager to `completed` [app/frontend/src/services/api.ts:203-228]() |
| `error` | Marks nodes `ERROR`, updates manager to `error` state [app/frontend/src/services/api.ts:232-237]() |

#### Agent name mapping for `progress` events
The backend sends an agent name like `warren_buffett_agent`. The frontend strips `_agent` to get `warren_buffett`, then finds the matching canvas node ID via `extractBaseAgentKey` [app/frontend/src/services/api.ts:177-181]().

Sources: [app/frontend/src/services/api.ts:164-237](), [app/backend/models/events.py:16-46]()

---

## The `backtestApi` Service

`backtestApi` lives in `app/frontend/src/services/backtest-api.ts` and mirrors `api.runHedgeFund` but targets `POST /hedge-fund/backtest`. It handles a backtest-specific `progress` event subtype where `agent === 'backtest'` [app/frontend/src/services/backtest-api.ts:130-148]().

**Diagram: `backtestApi.runBacktest` event handling**

```mermaid
flowchart TD
    A["fetch POST /hedge-fund/backtest"] --> B["ReadableStream reader"]
    B --> C{"event type"}
    C -->|"start"| D["nodeContext.resetAllNodes(flowId)\nnodeContext.updateAgentNode(flowId, 'backtest', IN_PROGRESS)"]
    C -->|"progress (agent != backtest)"| E["updateAgentNode: agent node status IN_PROGRESS/COMPLETE"]
    C -->|"progress (agent == backtest)"| F["Parse eventData.analysis as JSON\nAccumulate in backtestResults[]\nslice(-50)\nupdateAgentNode(flowId, 'backtest', {backtestResults})"]
    C -->|"complete"| G["nodeContext.setOutputNodeData(flowId, backtestResults)\nupdateAgentNode 'backtest' COMPLETE\nflowConnectionManager state=completed"]
    C -->|"error"| H["updateAgentNode 'portfolio-start' ERROR\nflowConnectionManager state=error"]
```

Sources: [app/frontend/src/services/backtest-api.ts:88-170]()

---

## Backend SSE Production

The backend in `app/backend/routes/hedge_fund.py` produces SSE events via FastAPI's `StreamingResponse` [app/backend/routes/hedge_fund.py:155]().

- A `progress_handler` callback is registered with the global `progress` singleton [app/backend/routes/hedge_fund.py:75]().
- The generator drains an `asyncio.Queue` in a `while not run_task.done()` loop [app/backend/routes/hedge_fund.py:99-113]().
- Client disconnection is detected via a parallel `disconnect_task` that waits for `http.disconnect` [app/backend/routes/hedge_fund.py:52-61]().

**Diagram: Backend SSE Generator Concurrency**

```mermaid
flowchart LR
    subgraph "event_generator() coroutine"
        Q["asyncio.Queue[ProgressUpdateEvent]"]
        G["while not run_task.done():\n  await queue.get(timeout=1.0)\n  yield event.to_sse()"]
    end
    subgraph "Background tasks"
        RT["run_task = asyncio.create_task(\n  run_graph_async(...)\n)"]
        DT["disconnect_task = asyncio.create_task(\n  wait_for_disconnect()\n)"]
    end
    PH["progress_handler(agent, ticker, status, analysis, ts)\n-> queue.put_nowait(ProgressUpdateEvent)"]
    RT --> PH
    PH --> Q
    Q --> G
    DT -->|"http.disconnect"| G
    G -->|"yield StartEvent / ProgressUpdateEvent / CompleteEvent / ErrorEvent"| R["StreamingResponse\nmedia_type=text/event-stream"]
```

Sources: [app/backend/routes/hedge_fund.py:63-155](), [src/utils/progress.py:12-64]()

---

## `FlowConnectionManager` Singleton

`FlowConnectionManager` tracks the connection lifecycle of every open flow tab simultaneously, decoupled from React's render cycle [app/frontend/src/hooks/use-flow-connection.ts:19-73]().

### `FlowConnectionState`
`'idle' | 'connecting' | 'connected' | 'error' | 'completed'` [app/frontend/src/hooks/use-flow-connection.ts:8]()

### Methods
- `getConnection(flowId)`: Returns `FlowConnectionInfo` [app/frontend/src/hooks/use-flow-connection.ts:24-31]().
- `setConnection(flowId, partial)`: Merges partial update and notifies listeners [app/frontend/src/hooks/use-flow-connection.ts:34-44]().
- `removeConnection(flowId)`: Aborts connection and removes entry [app/frontend/src/hooks/use-flow-connection.ts:47-54]().

Sources: [app/frontend/src/hooks/use-flow-connection.ts:19-73]()

---

## `useFlowConnection` Hook

`useFlowConnection(flowId)` is the React hook that components use to control and observe execution [app/frontend/src/hooks/use-flow-connection.ts:80]().

**Diagram: `useFlowConnection` — Code Entity Map**

```mermaid
flowchart TD
    subgraph "app/frontend/src/hooks/use-flow-connection.ts"
        FCM["flowConnectionManager\n(FlowConnectionManager singleton)"]
        UFC["useFlowConnection(flowId)"]
    end
    subgraph "app/frontend/src/services/api.ts"
        API["api.runHedgeFund(params, nodeContext, flowId)"]
    end
    subgraph "app/frontend/src/services/backtest-api.ts"
        BAPI["backtestApi.runBacktest(params, nodeContext, flowId)"]
    end
    subgraph "app/frontend/src/contexts/node-context.tsx"
        NC["useNodeContext()\n.getAgentNodeDataForFlow(flowId)\n.resetAllNodes(flowId)\n.resetNodeStatuses(flowId)"]
    end

    UFC -->|"reads/writes"| FCM
    UFC -->|"calls"| API
    UFC -->|"calls"| BAPI
    UFC -->|"calls"| NC
```

### Key Functions
- `runFlow(params)`: Resets nodes and initiates `api.runHedgeFund` [app/frontend/src/hooks/use-flow-connection.ts:115-148]().
- `runBacktest(params)`: Resets nodes and initiates `backtestApi.runBacktest` [app/frontend/src/hooks/use-flow-connection.ts:151-184]().
- `stopFlow()`: Triggers the `abortController` and resets node statuses [app/frontend/src/hooks/use-flow-connection.ts:187-211]().

Sources: [app/frontend/src/hooks/use-flow-connection.ts:80-250]()

---

# Page: Settings & Configuration

# Settings & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/backend/alembic/versions/add_api_keys_table.py](app/backend/alembic/versions/add_api_keys_table.py)
- [app/backend/repositories/api_key_repository.py](app/backend/repositories/api_key_repository.py)
- [app/backend/routes/api_keys.py](app/backend/routes/api_keys.py)
- [app/backend/services/api_key_service.py](app/backend/services/api_key_service.py)
- [app/frontend/src/components/settings/api-keys.tsx](app/frontend/src/components/settings/api-keys.tsx)
- [app/frontend/src/components/settings/appearance.tsx](app/frontend/src/components/settings/appearance.tsx)
- [app/frontend/src/components/settings/index.ts](app/frontend/src/components/settings/index.ts)
- [app/frontend/src/components/settings/models.tsx](app/frontend/src/components/settings/models.tsx)
- [app/frontend/src/components/settings/models/cloud.tsx](app/frontend/src/components/settings/models/cloud.tsx)
- [app/frontend/src/components/settings/models/ollama.tsx](app/frontend/src/components/settings/models/ollama.tsx)
- [app/frontend/src/components/settings/settings.tsx](app/frontend/src/components/settings/settings.tsx)
- [app/frontend/src/components/ui/llm-selector.tsx](app/frontend/src/components/ui/llm-selector.tsx)
- [app/frontend/src/data/models.ts](app/frontend/src/data/models.ts)
- [app/frontend/src/lib/utils.ts](app/frontend/src/lib/utils.ts)
- [app/frontend/src/services/api-keys-api.ts](app/frontend/src/services/api-keys-api.ts)
- [src/llm/api_models.json](src/llm/api_models.json)
- [src/llm/models.py](src/llm/models.py)
- [src/utils/llm.py](src/utils/llm.py)

</details>



## Purpose and Scope

This page documents the configuration management system in the frontend application, covering API key management, model selection interface, configuration persistence, and appearance settings. For backend model provider integration and LLM instantiation, see [6.1 Model Provider System](). For node-specific configuration state, see [5.4 State Management]().

---

## API Key Management System

The system provides a unified interface for managing API keys required by financial data providers and LLM providers. Users configure keys through the Settings UI, which are automatically saved to the backend database and used when executing hedge fund simulations.

### API Keys Settings Component

The `ApiKeysSettings` component [app/frontend/src/components/settings/api-keys.tsx:85-311]() provides a card-based UI for managing two categories of API keys:

| Category | Providers | Purpose |
|----------|-----------|---------|
| **Financial Data** | Financial Datasets API | Stock prices, metrics, news, insider trades |
| **Language Models** | Anthropic, DeepSeek, Groq, Google, OpenAI, Moonshot (Kimi), OpenRouter, GigaChat | LLM inference for agent analysis |

Each API key entry includes:
- **Label and Description**: Provider name with usage explanation [app/frontend/src/components/settings/api-keys.tsx:186-190]().
- **Clickable Link**: Opens provider's registration page [app/frontend/src/components/settings/api-keys.tsx:187]().
- **Masked Input Field**: Password-style input with visibility toggle [app/frontend/src/components/settings/api-keys.tsx:192-198]().
- **Auto-save**: Changes persist immediately via debounced calls to `apiKeysService.createOrUpdateApiKey` [app/frontend/src/components/settings/api-keys.tsx:129-136]().
- **Clear Button**: Removes key from database using `apiKeysService.deleteApiKey` [app/frontend/src/components/settings/api-keys.tsx:200-209]().

**Diagram: API Key Management Architecture**

```mermaid
graph TB
    subgraph "Frontend_UI_Layer"
        ["ApiKeysSettings Component"] -- "Renders" --> ["Input Fields"]
        ["ApiKeysSettings Component"] -- "Renders" --> ["Visibility Toggle"]
        ["ApiKeysSettings Component"] -- "Renders" --> ["Clear Button"]
    end
    
    subgraph "Frontend_State"
        ["apiKeys State"] -- "Stores" --> ["Key Values"]
        ["visibleKeys State"] -- "Stores" --> ["Boolean Toggles"]
    end
    
    subgraph "API_Service_Layer"
        ["apiKeysService"] -- "Calls" --> ["getAllApiKeys"]
        ["apiKeysService"] -- "Calls" --> ["createOrUpdateApiKey"]
        ["apiKeysService"] -- "Calls" --> ["deleteApiKey"]
    end
    
    subgraph "Backend_API"
        ["FastAPI Router"] -- "Persists" --> ["SQLite/Postgres DB"]
    end
    
    ["Input Fields"] -- "handleKeyChange" --> ["apiKeys State"]
    ["apiKeys State"] -- "Auto-save" --> ["apiKeysService"]
    ["apiKeysService"] --> ["FastAPI Router"]
    ["Clear Button"] -- "clearKey" --> ["apiKeysService"]
```

**Sources:** [app/frontend/src/components/settings/api-keys.tsx:85-214](), [app/frontend/src/components/settings/settings.tsx:49-50]()

### Supported API Key Providers

The component defines two provider lists as constants:

**`FINANCIAL_API_KEYS`** [app/frontend/src/components/settings/api-keys.tsx:16-24]():
- `FINANCIAL_DATASETS_API_KEY`: Required for all stock data operations.

**`LLM_API_KEYS`** [app/frontend/src/components/settings/api-keys.tsx:26-83]():
- `ANTHROPIC_API_KEY`: Claude models.
- `DEEPSEEK_API_KEY`: DeepSeek Chat and Reasoner.
- `GROQ_API_KEY`: Groq-hosted models.
- `GOOGLE_API_KEY`: Gemini models.
- `OPENAI_API_KEY`: GPT models.
- `MOONSHOT_API_KEY`: Kimi / Moonshot models.
- `OPENROUTER_API_KEY`: OpenRouter unified API.
- `GIGACHAT_API_KEY`: GigaChat models.

**Sources:** [app/frontend/src/components/settings/api-keys.tsx:16-83]()

---

## Model Selection System

The system allows users to manage both Cloud-based models and local models via Ollama. This is handled within the `Models` component [app/frontend/src/components/settings/models.tsx:19-95]().

### Cloud Models Management

The `CloudModels` component [app/frontend/src/components/settings/models/cloud.tsx:24-126]() fetches available models from the backend.

1. **Fetching**: Calls `http://localhost:8000/language-models/providers` on mount [app/frontend/src/components/settings/models/cloud.tsx:29-46]().
2. **Display**: Lists models grouped by provider (e.g., OpenAI, Anthropic, DeepSeek) [app/frontend/src/components/settings/models/cloud.tsx:53-58]().
3. **Metadata**: Displays `display_name`, internal `model_name`, and a provider badge [app/frontend/src/components/settings/models/cloud.tsx:91-112]().

### Local Models (Ollama)

The `OllamaSettings` component [app/frontend/src/components/settings/models/ollama.tsx:36-203]() manages the local LLM lifecycle:

- **Server Control**: Start/Stop the Ollama server via backend endpoints `/ollama/start` and `/ollama/stop` [app/frontend/src/components/settings/models/ollama.tsx:96-134]().
- **Model Library**: Displays recommended models (e.g., Llama 3, DeepSeek-R1) and their download status [app/frontend/src/components/settings/models/ollama.tsx:82-94]().
- **Progress Tracking**: Uses streaming responses from `/ollama/models/download/progress` to show real-time download percentages [app/frontend/src/components/settings/models/ollama.tsx:136-202]().

**Diagram: Model Entity Mapping**

```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Cloud Models List"]
        ["Ollama Local Models"]
    end

    subgraph "Code Entity Space"
        ["CloudModels Component"] -- "fetches" --> ["get_models_list()"]
        ["OllamaSettings Component"] -- "queries" --> ["OllamaStatus Interface"]
        ["get_models_list()"] -- "reads" --> ["AVAILABLE_MODELS"]
        ["AVAILABLE_MODELS"] -- "loads from" --> ["api_models.json"]
        ["OllamaStatus Interface"] -- "defined in" --> ["ollama.tsx"]
    end

    ["Cloud Models List"] --> ["CloudModels Component"]
    ["Ollama Local Models"] --> ["OllamaSettings Component"]
```

**Sources:** [app/frontend/src/components/settings/models/cloud.tsx:24-58](), [app/frontend/src/components/settings/models/ollama.tsx:36-202](), [src/llm/models.py:115-148]()

### Model Selector Component

The `ModelSelector` [app/frontend/src/components/ui/llm-selector.tsx:29-97]() is a reusable UI component used in agent nodes:
- **Searchable**: Uses `Command` and `Popover` for model filtering [app/frontend/src/components/ui/llm-selector.tsx:54-58]().
- **Provider Context**: Displays provider badges next to model names [app/frontend/src/components/ui/llm-selector.tsx:85-87]().

**Sources:** [app/frontend/src/components/ui/llm-selector.tsx:29-97]()

---

## Appearance Settings

The `ThemeSettings` component [app/frontend/src/components/settings/appearance.tsx:7-81]() manages the application's visual style using `next-themes`.

- **Supported Themes**: Light, Dark, and System (auto-detect) [app/frontend/src/components/settings/appearance.tsx:10-29]().
- **Persistence**: Theme selection is handled by the `useTheme` hook and persists across sessions [app/frontend/src/components/settings/appearance.tsx:8-9]().
- **UI Implementation**: Card-based layout with visual buttons for each theme option [app/frontend/src/components/settings/appearance.tsx:40-78]().

**Sources:** [app/frontend/src/components/settings/appearance.tsx:7-81]()

---

## Configuration Persistence & Backend Integration

### Backend Model Factory

The `get_model` function [src/llm/models.py:151-238]() acts as the central factory for instantiating LLM clients. It resolves configuration in the following priority:
1. **Explicit API Keys**: Passed from the frontend via the `api_keys` dictionary [src/llm/models.py:151]().
2. **Environment Variables**: Read from `.env` using `os.getenv` [src/llm/models.py:153]().

### Environment Variables (.env.example)

The system relies on specific environment variables for backend configuration:
- **Financial Data**: `FINANCIAL_DATASETS_API_KEY` [.env.example:3]().
- **Cloud LLMs**: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `DEEPSEEK_API_KEY`, etc. [.env.example:7-37]().
- **Azure Specifics**: Requires `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, and `AZURE_OPENAI_DEPLOYMENT_NAME` [.env.example:41-43]().

### LLMModel Class Capabilities

The `LLMModel` class [src/llm/models.py:36-87]() provides helper methods used by the UI and backend to determine model features:
- `has_json_mode()`: Determines if the model supports structured JSON output (e.g., Llama 3 on Ollama or OpenRouter models) [src/llm/models.py:51-66]().
- `is_gemini()`, `is_deepseek()`, `is_ollama()`: Type-checking for provider-specific logic [src/llm/models.py:68-87]().

**Diagram: Data Flow for Model Instantiation**

```mermaid
graph TD
    subgraph "Frontend"
        ["ModelSelector Component"] -- "Selects" --> ["model_name"]
        ["ApiKeysSettings Component"] -- "Saves" --> ["api_keys_map"]
    end

    subgraph "Backend_Utilities"
        ["call_llm function"] -- "requests" --> ["get_model function"]
        ["get_model function"] -- "resolves" --> ["ChatOpenAI/ChatGroq/etc"]
    end

    subgraph "Configuration_Sources"
        ["api_keys_map"] -- "passed via State" --> ["get_model function"]
        [".env file"] -- "os.getenv" --> ["get_model function"]
    end

    ["ChatOpenAI/ChatGroq/etc"] -- "returns" --> ["call_llm function"]
```

**Sources:** [src/llm/models.py:36-87](), [src/llm/models.py:151-238](), [src/utils/llm.py:10-50](), [.env.example:1-43]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/frontend/src/components/settings/api-keys.tsx](app/frontend/src/components/settings/api-keys.tsx)
- [app/frontend/src/data/models.ts](app/frontend/src/data/models.ts)
- [src/llm/api_models.json](src/llm/api_models.json)
- [src/llm/models.py](src/llm/models.py)
- [src/utils/__init__.py](src/utils/__init__.py)
- [src/utils/docker.py](src/utils/docker.py)
- [src/utils/llm.py](src/utils/llm.py)
- [src/utils/ollama.py](src/utils/ollama.py)

</details>



## Purpose and Scope

This page provides an overview of the multi-provider LLM integration architecture that powers the AI hedge fund's agent reasoning system. It covers the model provider abstraction layer, configuration management, capability detection, and structured output generation patterns.

For detailed information about specific model providers and the factory pattern, see [Model Provider System](#6.1). For agent-specific LLM usage patterns and prompt engineering, see [Agent LLM Usage](#6.2).

---

## Multi-Provider Architecture

The system supports **14+ LLM providers** through a unified abstraction layer, enabling flexibility in model selection, cost optimization, and redundancy. Each agent can be configured to use any supported model via the frontend UI.

### Supported Providers

| Provider | Enum Value | Models | Key Features |
|----------|-----------|---------|--------------|
| OpenAI | `ModelProvider.OPENAI` | GPT-5.5 | High quality, JSON mode support [src/llm/api_models.json:23-26](), [src/llm/models.py:159-167]() |
| Anthropic | `ModelProvider.ANTHROPIC` | Fable 5, Opus 4.8 | Strong reasoning, reasoning models bypass forced tool use [src/llm/api_models.json:2-11](), [src/llm/models.py:80-82]() |
| DeepSeek | `ModelProvider.DEEPSEEK` | DeepSeek V4 Pro | Cost-effective, prompt-based JSON extraction [src/llm/api_models.json:18-21](), [src/llm/models.py:53-54]() |
| Google | `ModelProvider.GOOGLE` | Gemini 3.1 Pro | Multimodal, prompt-based JSON extraction [src/llm/api_models.json:33-36](), [src/llm/models.py:53-54]() |
| Groq | `ModelProvider.GROQ` | Llama 3, DeepSeek | Fast inference via dedicated hosting [src/llm/models.py:152-158]() |
| xAI | `ModelProvider.XAI` | Grok 4.3 | Latest Grok models [src/llm/api_models.json:13-16]() |
| GigaChat | `ModelProvider.GIGACHAT` | GigaChat-2-Max | Alternative provider support [src/llm/models.py:9](), [src/llm/models.py:31]() |
| Kimi | `ModelProvider.KIMI` | Kimi K2.6 | Large context window (Moonshot) [src/llm/api_models.json:28-31](), [src/llm/models.py:73-74]() |
| OpenRouter | `ModelProvider.OPENROUTER` | GLM-4.5, Qwen 3 | Aggregator for various models [src/llm/models.py:30]() |
| Ollama | `ModelProvider.OLLAMA` | Local models | Privacy, local execution [src/llm/models.py:29](), [src/utils/ollama.py:1-10]() |
| Azure OpenAI | `ModelProvider.AZURE_OPENAI` | Azure-hosted models | Enterprise deployment [src/llm/models.py:32](), [src/llm/models.py:8]() |

**Sources:** [src/llm/models.py:17-33](), [src/llm/api_models.json:1-37](), [src/llm/models.py:51-82]()

---

## Model Configuration System

### Configuration Files

Models are defined in JSON configuration files that are loaded at startup:

- **`src/llm/api_models.json`**: Cloud-hosted API models [src/llm/api_models.json:1-37]().
- **`src/llm/ollama_models.json`**: Local Ollama models [src/llm/models.py:112]().

Each model configuration includes a `display_name`, `model_name`, and `provider` enum mapping [src/llm/models.py:36-41]().

**Sources:** [src/llm/models.py:89-125](), [src/llm/api_models.json:1-37]()

### LLMModel Class

The `LLMModel` class [src/llm/models.py:36-87]() encapsulates model metadata and provides capability detection methods:

```python
class LLMModel(BaseModel):
    display_name: str
    model_name: str
    provider: ModelProvider
    
    def has_json_mode(self) -> bool
    def is_deepseek(self) -> bool
    def is_gemini(self) -> bool
    def is_anthropic_reasoning(self) -> bool
    def is_ollama(self) -> bool
```

These models are loaded into global collections such as `AVAILABLE_MODELS` and `OLLAMA_MODELS` [src/llm/models.py:114-118]().

**Sources:** [src/llm/models.py:36-118]()

---

## Model Provider Factory

### Architecture Diagram

```mermaid
graph TB
    subgraph "Logic Layer"
        Agent["Agent Logic<br/>(e.g., analyst_agents)"]
        CallLLM["call_llm()<br/>src/utils/llm.py"]
        GetModel["get_model()<br/>src/llm/models.py"]
    end
    
    subgraph "Provider Abstraction"
        ModelProvider["ModelProvider Enum"]
        APIKeys["API Keys<br/>(AgentState or .env)"]
    end
    
    subgraph "LangChain Implementations"
        ChatOpenAI["ChatOpenAI"]
        ChatAnthropic["ChatAnthropic"]
        ChatDeepSeek["ChatDeepSeek"]
        ChatGoogle["ChatGoogleGenerativeAI"]
        ChatGroq["ChatGroq"]
        ChatOllama["ChatOllama"]
        GigaChat["GigaChat"]
    end
    
    Agent -->|"call_llm"| CallLLM
    CallLLM -->|"get_model"| GetModel
    GetModel --> ModelProvider
    GetModel --> APIKeys
    
    GetModel -->|"OPENAI"| ChatOpenAI
    GetModel -->|"ANTHROPIC"| ChatAnthropic
    GetModel -->|"DEEPSEEK"| ChatDeepSeek
    GetModel -->|"GOOGLE"| ChatGoogle
    GetModel -->|"GROQ"| ChatGroq
    GetModel -->|"OLLAMA"| ChatOllama
    GetModel -->|"GIGACHAT"| GigaChat
```

**Sources:** [src/llm/models.py:151-239](), [src/utils/llm.py:10-50]()

### get_model Function

The `get_model` factory function [src/llm/models.py:151]() instantiates the appropriate LangChain chat client. It performs API key resolution by checking passed `api_keys` (from the frontend/state) before falling back to environment variables defined in `.env` [src/llm/models.py:153-173]().

**Sources:** [src/llm/models.py:151-239]()

---

## Capability Detection

### JSON Mode Support

Different LLM providers have varying support for native structured output. The `has_json_mode()` method [src/llm/models.py:51-66]() detects this:

```python
def has_json_mode(self) -> bool:
    if self.is_deepseek() or self.is_gemini():
        return False
    if self.is_anthropic_reasoning():
        return False
    if self.is_ollama():
        return "llama3" in self.model_name or "neural-chat" in self.model_name
    if self.provider == ModelProvider.OPENROUTER:
        return True
    return True
```

**Impact on Agents:**
- Models **with** JSON mode: Use `with_structured_output(method="json_mode")` [src/utils/llm.py:52-56]().
- Models **without** JSON mode: Use `extract_json_from_response` to manually parse text blocks or markdown-wrapped JSON [src/utils/llm.py:65-68]().

**Sources:** [src/llm/models.py:51-66](), [src/utils/llm.py:109-169]()

---

## Structured Output Generation

### call_llm Utility

The `call_llm` function [src/utils/llm.py:10]() provides a unified interface for all agents to interact with LLMs. It handles:
1. **Model Configuration**: Extracts `model_name` and `model_provider` from `AgentState` using `get_agent_model_config` [src/utils/llm.py:34-35]().
2. **Retry Logic**: Implements a retry loop (default 3 attempts) for transient failures [src/utils/llm.py:59-82]().
3. **Structured Parsing**: Uses Pydantic models to ensure output schema validity, even for reasoning models like Claude Fable that require manual JSON extraction [src/utils/llm.py:65-68]().
4. **Graceful Degradation**: Provides `create_default_response` if all retries fail, populating fields with safe defaults based on type [src/utils/llm.py:87-106]().

### LLM Response Processing Flow

```mermaid
graph LR
    subgraph "Input"
        Prompt["Prompt Template"]
        Schema["Pydantic Model"]
    end

    subgraph "Processing [src/utils/llm.py]"
        Invoke["llm.invoke()"]
        CheckMode{"has_json_mode?"}
        Native["Native JSON Mode"]
        Manual["extract_json_from_response()"]
    end

    subgraph "Output"
        Final["Pydantic Instance"]
        Default["create_default_response()"]
    end

    Prompt --> Invoke
    Invoke --> CheckMode
    CheckMode -- "Yes" --> Native
    CheckMode -- "No" --> Manual
    Native --> Final
    Manual --> Final
    Invoke -- "Failure" --> Default
```

**Sources:** [src/utils/llm.py:10-106](), [src/llm/models.py:51-66]()

---

## API Key Management

### Resolution Flow

The system resolves API keys in a hierarchical manner:
1. **Request Metadata**: Keys provided via the API/Frontend in `state["metadata"]["request"]` [src/utils/llm.py:43-46]().
2. **Environment Variables**: Keys defined in `.env` (e.g., `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`) [src/llm/models.py:153-173]().

### Frontend Management

The `ApiKeysSettings` component [app/frontend/src/components/settings/api-keys.tsx:85]() allows users to manage keys for providers. These are categorized into Financial APIs (e.g., `FINANCIAL_DATASETS_API_KEY`) and LLM APIs [app/frontend/src/components/settings/api-keys.tsx:16-83](). These are persisted via the `apiKeysService` [app/frontend/src/components/settings/api-keys.tsx:132]().

**Sources:** [app/frontend/src/components/settings/api-keys.tsx:26-150](), [src/llm/models.py:151-175](), [.env.example:1-43]()

---

## Model Selection in Frontend

The frontend retrieves the list of available models via `getModels()` [app/frontend/src/data/models.ts:16](), which caches the response from the backend API. The default model is typically `gpt-4.1` [app/frontend/src/data/models.ts:36]().

**Sources:** [app/frontend/src/data/models.ts:1-42](), [src/llm/models.py:139-149]()

---

## Key Design Patterns

1. **Factory Pattern**: `get_model()` encapsulates provider-specific instantiation logic for various LangChain classes [src/llm/models.py:151]().
2. **Capability Detection**: Runtime checks for JSON mode support enable graceful fallbacks to manual extraction [src/llm/models.py:51]().
3. **Pydantic Validation**: `call_llm` ensures all agent outputs conform to expected schema using Pydantic's `model_fields` [src/utils/llm.py:12, 90]().
4. **Retry Logic**: Robustness against API timeouts or malformed LLM responses with progress updates [src/utils/llm.py:59, 74]().

**Next Steps:**
- See [Model Provider System](#6.1) for detailed provider configurations and capability detection.
- See [Agent LLM Usage](#6.2) for prompt engineering and how agents utilize `call_llm`.

---

# Page: Model Provider System

# Model Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/backend/main.py](app/backend/main.py)
- [app/backend/routes/__init__.py](app/backend/routes/__init__.py)
- [app/backend/routes/language_models.py](app/backend/routes/language_models.py)
- [app/backend/routes/ollama.py](app/backend/routes/ollama.py)
- [app/backend/services/ollama_service.py](app/backend/services/ollama_service.py)
- [app/frontend/src/components/settings/api-keys.tsx](app/frontend/src/components/settings/api-keys.tsx)
- [app/frontend/src/data/models.ts](app/frontend/src/data/models.ts)
- [src/llm/api_models.json](src/llm/api_models.json)
- [src/llm/models.py](src/llm/models.py)
- [src/llm/ollama_models.json](src/llm/ollama_models.json)
- [src/utils/__init__.py](src/utils/__init__.py)
- [src/utils/docker.py](src/utils/docker.py)
- [src/utils/llm.py](src/utils/llm.py)
- [src/utils/ollama.py](src/utils/ollama.py)

</details>



## Purpose and Scope

This document describes the Model Provider System, which implements a factory pattern for instantiating LangChain chat models across 14+ different LLM providers. The system provides unified model management, provider-specific configuration handling, capability detection, and dynamic model loading from JSON configuration files.

For information on how agents use these models to generate signals, see [Agent LLM Usage](#6.2). For API key configuration in the user interface, see [Settings & Configuration](#5.6).

---

## System Overview

The Model Provider System serves as the abstraction layer between the multi-agent system and various LLM providers. It handles provider routing, credential management, capability detection, and model instantiation.

### Architecture Diagram

Title: Model Provider Architecture
```mermaid
graph TB
    subgraph "Configuration Layer"
        ApiModelsJSON["api_models.json<br/>Model definitions"]
        OllamaModelsJSON["ollama_models.json<br/>Local model definitions"]
        EnvVars[".env file<br/>API keys"]
        Database["Database<br/>User API keys"]
    end
    
    subgraph "Model Registry"
        LoadModels["load_models_from_json()"]
        AVAILABLE_MODELS["AVAILABLE_MODELS<br/>List[LLMModel]"]
        OLLAMA_MODELS["OLLAMA_MODELS<br/>List[LLMModel]"]
    end
    
    subgraph "Model Selection"
        GetModelInfo["get_model_info()"]
        LLMModel["LLMModel Class"]
        CapabilityMethods["has_json_mode()<br/>is_deepseek()<br/>is_gemini()<br/>is_ollama()"]
    end
    
    subgraph "Factory Function"
        GetModel["get_model(model_name,<br/>model_provider,<br/>api_keys)"]
        ProviderEnum["ModelProvider enum"]
    end
    
    subgraph "LangChain Providers"
        ChatOpenAI["ChatOpenAI"]
        ChatAnthropic["ChatAnthropic"]
        ChatDeepSeek["ChatDeepSeek"]
        ChatGroq["ChatGroq"]
        ChatGoogle["ChatGoogleGenerativeAI"]
        ChatOllama["ChatOllama"]
        ChatXAI["ChatXAI"]
        GigaChat["GigaChat"]
        AzureChatOpenAI["AzureChatOpenAI"]
    end
    
    ApiModelsJSON --> LoadModels
    OllamaModelsJSON --> LoadModels
    LoadModels --> AVAILABLE_MODELS
    LoadModels --> OLLAMA_MODELS
    
    AVAILABLE_MODELS --> GetModelInfo
    OLLAMA_MODELS --> GetModelInfo
    GetModelInfo --> LLMModel
    LLMModel --> CapabilityMethods
    
    LLMModel --> GetModel
    ProviderEnum --> GetModel
    EnvVars --> GetModel
    Database --> GetModel
    
    GetModel --> ChatOpenAI
    GetModel --> ChatAnthropic
    GetModel --> ChatDeepSeek
    GetModel --> ChatGroq
    GetModel --> ChatGoogle
    GetModel --> ChatOllama
    GetModel --> ChatXAI
    GetModel --> GigaChat
    GetModel --> AzureChatOpenAI
```

**Sources:** [src/llm/models.py:1-142](), [src/llm/api_models.json:1-37]()

---

## ModelProvider Enum

The `ModelProvider` enum defines all supported LLM provider types. Each enum value corresponds to a specific LangChain chat model implementation.

Title: Model Provider Enumeration
```mermaid
graph LR
    ModelProvider["ModelProvider Enum"]
    
    ModelProvider --> ALIBABA["ALIBABA"]
    ModelProvider --> ANTHROPIC["ANTHROPIC"]
    ModelProvider --> DEEPSEEK["DEEPSEEK"]
    ModelProvider --> GOOGLE["GOOGLE"]
    ModelProvider --> GROQ["GROQ"]
    ModelProvider --> KIMI["KIMI"]
    ModelProvider --> META["META"]
    ModelProvider --> MISTRAL["MISTRAL"]
    ModelProvider --> OPENAI["OPENAI"]
    ModelProvider --> OLLAMA["OLLAMA"]
    ModelProvider --> OPENROUTER["OPENROUTER"]
    ModelProvider --> GIGACHAT["GIGACHAT"]
    ModelProvider --> AZURE_OPENAI["AZURE_OPENAI"]
    ModelProvider --> XAI["XAI"]
```

| Enum Value | Provider Name | Implementation Class |
|------------|---------------|---------------------|
| `OPENAI` | OpenAI | `ChatOpenAI` |
| `ANTHROPIC` | Anthropic | `ChatAnthropic` |
| `DEEPSEEK` | DeepSeek | `ChatDeepSeek` |
| `GOOGLE` | Google | `ChatGoogleGenerativeAI` |
| `GROQ` | Groq | `ChatGroq` |
| `KIMI` | Kimi (Moonshot) | `ChatOpenAI` (custom base) |
| `OLLAMA` | Ollama (Local) | `ChatOllama` |
| `OPENROUTER` | OpenRouter | `ChatOpenAI` (custom base) |
| `XAI` | xAI | `ChatXAI` |
| `GIGACHAT` | GigaChat | `GigaChat` |
| `AZURE_OPENAI` | Azure OpenAI | `AzureChatOpenAI` |

**Sources:** [src/llm/models.py:17-33](), [src/llm/models.py:151-240]()

---

## LLMModel Class

The `LLMModel` class represents a model configuration with provider metadata and capability detection methods.

### Class Structure

Title: LLMModel Definition
```mermaid
classDiagram
    class LLMModel {
        +str display_name
        +str model_name
        +ModelProvider provider
        +to_choice_tuple() Tuple
        +is_custom() bool
        +has_json_mode() bool
        +is_deepseek() bool
        +is_kimi() bool
        +is_gemini() bool
        +is_anthropic_reasoning() bool
        +is_ollama() bool
    }
    
    class ModelProvider {
        <<enumeration>>
        OPENAI
        ANTHROPIC
        DEEPSEEK
        GOOGLE
        GROQ
        KIMI
        OLLAMA
        OPENROUTER
        GIGACHAT
        AZURE_OPENAI
        XAI
    }
    
    LLMModel --> ModelProvider
```

### Capability Detection Logic

The system uses methods in `LLMModel` to determine if a model supports specific features like JSON mode, which is critical for structured agent output.

- **`has_json_mode()`**: Returns `False` for DeepSeek, Gemini, and Anthropic reasoning models (`claude-fable`). For Ollama, it returns `True` only for specific families like `llama3`. [src/llm/models.py:51-66]()
- **`is_anthropic_reasoning()`**: Specifically identifies `claude-fable` models which reject forced tool_choice in LangChain. [src/llm/models.py:80-82]()
- **`is_kimi()`**: Returns `True` if the provider is `ModelProvider.KIMI`. [src/llm/models.py:72-74]()
- **`is_ollama()`**: Returns `True` if the provider is `ModelProvider.OLLAMA`. [src/llm/models.py:84-86]()

**Sources:** [src/llm/models.py:36-87]()

---

## Model Configuration Loading

Model definitions are loaded from JSON files at runtime, allowing for easy updates to the model library without changing logic.

### Data Flow: JSON to Code

Title: Model Loading Pipeline
```mermaid
graph LR
    subgraph "Data Sources"
        ApiJSON["api_models.json"]
        OllamaJSON["ollama_models.json"]
    end
    
    subgraph "Parsing Entity"
        LoadFunc["load_models_from_json()"]
    end
    
    subgraph "Code Entities"
        AV_MODELS["AVAILABLE_MODELS"]
        OL_MODELS["OLLAMA_MODELS"]
        ORDER["LLM_ORDER"]
    end
    
    ApiJSON --> LoadFunc
    OllamaJSON --> LoadFunc
    LoadFunc --> AV_MODELS
    LoadFunc --> OL_MODELS
    AV_MODELS --> ORDER
```

- **`AVAILABLE_MODELS`**: List of `LLMModel` instances from `api_models.json`. [src/llm/models.py:115]()
- **`OLLAMA_MODELS`**: List of `LLMModel` instances from `ollama_models.json`. [src/llm/models.py:118]()
- **`LLM_ORDER`**: A list of choice tuples used by the UI and CLI to display model options. [src/llm/models.py:121]()

**Sources:** [src/llm/models.py:89-124](), [src/llm/api_models.json:1-37](), [src/llm/ollama_models.json:1-57]()

---

## The get_model Factory Function

The `get_model` function is the central factory that instantiates provider-specific LangChain chat model instances.

### Function Signature
[src/llm/models.py:151]()
```python
def get_model(model_name: str, model_provider: ModelProvider, api_keys: dict = None) -> ChatOpenAI | ChatGroq | ChatOllama | GigaChat | None:
```

### Provider Routing and Credentials

The function resolves API keys with the following priority:
1. The `api_keys` dictionary passed as an argument (typically from the database/UI). [src/llm/models.py:153]()
2. Environment variables (typically from `.env`). [src/llm/models.py:153]()

| Provider | Implementation Detail | Credential Variable |
| :--- | :--- | :--- |
| **OpenAI** | `ChatOpenAI` | `OPENAI_API_KEY` |
| **Anthropic** | `ChatAnthropic` | `ANTHROPIC_API_KEY` |
| **DeepSeek** | `ChatDeepSeek` | `DEEPSEEK_API_KEY` |
| **Google** | `ChatGoogleGenerativeAI` | `GOOGLE_API_KEY` |
| **Groq** | `ChatGroq` | `GROQ_API_KEY` |
| **Kimi** | `ChatOpenAI` (custom base) | `MOONSHOT_API_KEY` |
| **Ollama** | `ChatOllama` | N/A (uses `OLLAMA_BASE_URL`) |
| **Azure** | `AzureChatOpenAI` | `AZURE_OPENAI_API_KEY` |

**Sources:** [src/llm/models.py:151-240](), [.env.example:5-43]()

---

## Ollama Integration

The system features deep integration with Ollama for local LLM execution, including server management and model downloading.

### Ollama Service Architecture

Title: Ollama Backend Integration
```mermaid
graph TD
    subgraph "Backend Service"
        OllamaService["OllamaService Class"]
        CheckStatus["check_ollama_status()"]
        StartServer["start_server()"]
        DownloadModel["download_model()"]
    end
    
    subgraph "System Entities"
        OllamaProcess["ollama serve (Subprocess)"]
        OllamaAPI["Ollama API (11434)"]
    end
    
    subgraph "Frontend Components"
        OllamaSettings["Ollama Settings UI"]
    end
    
    OllamaService --> CheckStatus
    CheckStatus --> OllamaAPI
    OllamaService --> StartServer
    StartServer --> OllamaProcess
    OllamaSettings --> OllamaService
```

- **`OllamaService`**: Manages the lifecycle of the local Ollama server and model files in the backend. [app/backend/services/ollama_service.py:19-28]()
- **Server Detection**: `is_ollama_server_running()` checks the `/api/tags` endpoint. [src/utils/ollama.py:57-65]()
- **Model Management**: The system can trigger model downloads via the `/api/pull` endpoint. [src/utils/docker.py:63-78]()

**Sources:** [app/backend/services/ollama_service.py:19-150](), [src/utils/ollama.py:1-111](), [src/utils/docker.py:8-105]()

---

## Structured Output Support

The system uses `call_llm` as a wrapper to handle structured output generation, especially for models that do not natively support JSON mode.

### JSON Handling Logic

Title: Structured Output Extraction
```mermaid
graph TD
    Start["call_llm()"] --> CheckJSON["model_info.has_json_mode()?"]
    CheckJSON -- Yes --> LangChainStructured["llm.with_structured_output(method='json_mode')"]
    CheckJSON -- No --> ManualExtract["extract_json_from_response()"]
    ManualExtract --> RegexBraces["Find first '{' to last '}'"]
    ManualExtract --> MarkdownParse["Parse ```json blocks"]
    LangChainStructured --> Invoke["llm.invoke(prompt)"]
    ManualExtract --> Invoke
```

- **Fallback Mechanism**: If a model lacks native JSON mode, `extract_json_from_response` is used to strip thinking blocks and parse raw text. [src/utils/llm.py:109-169]()
- **Retry Logic**: LLM calls are wrapped in a retry loop (default 3 attempts). [src/utils/llm.py:59-81]()

**Sources:** [src/utils/llm.py:10-109](), [src/llm/models.py:51-66]()

---

## Key Management

The frontend provides a centralized interface for managing API keys, which are stored in the backend database and passed to the model factory during execution.

### Configured Keys in UI
The `LLM_API_KEYS` constant in the frontend defines the available fields:
- **Anthropic**: `ANTHROPIC_API_KEY` [app/frontend/src/components/settings/api-keys.tsx:28-33]()
- **DeepSeek**: `DEEPSEEK_API_KEY` [app/frontend/src/components/settings/api-keys.tsx:35-40]()
- **Groq**: `GROQ_API_KEY` [app/frontend/src/components/settings/api-keys.tsx:42-47]()
- **Google**: `GOOGLE_API_KEY` [app/frontend/src/components/settings/api-keys.tsx:49-54]()
- **OpenAI**: `OPENAI_API_KEY` [app/frontend/src/components/settings/api-keys.tsx:56-61]()
- **Moonshot (Kimi)**: `MOONSHOT_API_KEY` [app/frontend/src/components/settings/api-keys.tsx:63-68]()
- **OpenRouter**: `OPENROUTER_API_KEY` [app/frontend/src/components/settings/api-keys.tsx:70-75]()

**Sources:** [app/frontend/src/components/settings/api-keys.tsx:26-83]()

---

# Page: Agent LLM Usage

# Agent LLM Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/frontend/src/components/settings/api-keys.tsx](app/frontend/src/components/settings/api-keys.tsx)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [app/frontend/src/data/models.ts](app/frontend/src/data/models.ts)
- [src/agents/fundamentals.py](src/agents/fundamentals.py)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/agents/risk_manager.py](src/agents/risk_manager.py)
- [src/agents/sentiment.py](src/agents/sentiment.py)
- [src/agents/technicals.py](src/agents/technicals.py)
- [src/agents/valuation.py](src/agents/valuation.py)
- [src/llm/api_models.json](src/llm/api_models.json)
- [src/llm/models.py](src/llm/models.py)
- [src/utils/analysts.py](src/utils/analysts.py)
- [src/utils/llm.py](src/utils/llm.py)

</details>



This page documents how individual analysis agents invoke LLMs at runtime: the `call_llm` utility, model configuration resolution, structured output handling, and the philosophy-specific prompt patterns. It covers the core integration logic in `src/utils/llm.py` and the per-agent model override mechanism used by the agent graph.

For how LLM provider clients are instantiated (`get_model`, `ChatOpenAI`, etc.), see the **Model Provider System** documentation. For how the agents themselves are structured and what analysis they perform, see the **AI Agents** section.

---

## Overview

Every LLM-driven agent in the system uses a single shared entry point — the `call_llm` function in `src/utils/llm.py` — to convert a constructed prompt into a typed Pydantic output. The function handles:

- **Model Resolution**: Determining which model to use (global default, per-agent override, or hardcoded fallback) [src/utils/llm.py:34-40]().
- **Structured Output**: Applying `with_structured_output` when the model supports JSON mode [src/utils/llm.py:51-56]().
- **Manual Parsing**: Extracting markdown-fenced JSON for models that do not support native JSON mode [src/utils/llm.py:65-68]().
- **Error Handling**: Retrying on failure and returning a safe default if all retries are exhausted [src/utils/llm.py:59-84]().

---

## `call_llm` — Core Invocation Utility

**File:** `src/utils/llm.py` [src/utils/llm.py:10-17]()

### Signature

```python
def call_llm(
    prompt: any,
    pydantic_model: type[BaseModel],
    agent_name: str | None = None,
    state: AgentState | None = None,
    max_retries: int = 3,
    default_factory=None,
) -> BaseModel:
```

| Parameter | Type | Purpose |
|---|---|---|
| `prompt` | `any` | A LangChain-compatible prompt (e.g. `ChatPromptTemplate` output) |
| `pydantic_model` | `type[BaseModel]` | The output schema (e.g. `NassimTalebSignal`) |
| `agent_name` | `str \| None` | Used to look up per-agent model config and for progress updates |
| `state` | `AgentState \| None` | Source of model config and API keys |
| `max_retries` | `int` | Maximum invocation attempts (default 3) |
| `default_factory` | `callable \| None` | Returns a default model instance on failure |

### Execution Flow

The following diagram illustrates how `call_llm` bridges the natural language space (prompts) to code entity space (Pydantic models).

**Diagram: `call_llm` Execution Flow**

```mermaid
flowchart TD
    A["call_llm(prompt, pydantic_model, agent_name, state)"]
    B["get_agent_model_config(state, agent_name)"]
    C["get_model_info(model_name, model_provider)"]
    D["get_model(model_name, model_provider, api_keys)"]
    E{"model_info.has_json_mode()?"}
    F["llm.with_structured_output(pydantic_model, method='json_mode')"]
    G["llm  (plain invocation)"]
    H["llm.invoke(prompt)"]
    I["return result directly"]
    J["extract_json_from_response(result.content)"]
    K["pydantic_model(**parsed_result)"]
    L{"attempt < max_retries?"}
    M["progress.update_status(agent_name, None, 'Error - retry N/max')"]
    N{"default_factory provided?"}
    O["return default_factory()"]
    P["return create_default_response(pydantic_model)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -->|"True"| F
    E -->|"False"| G
    F --> H
    G --> H
    H -->|"success + JSON mode"| I
    H -->|"success + no JSON mode"| J
    J --> K
    H -->|"exception"| L
    L -->|"yes"| M
    M --> H
    L -->|"no (exhausted)"| N
    N -->|"yes"| O
    N -->|"no"| P
```
Sources: [src/utils/llm.py:10-84](), [src/llm/models.py:51-66]()

---

## Model Configuration Resolution

`get_agent_model_config` resolves which `model_name` and `model_provider` to use for a given agent call. It implements a fallback chain starting from specific agent overrides down to system defaults.

**File:** `src/utils/llm.py`, function `get_agent_model_config` [src/utils/llm.py:172-183]()

**Diagram: Model Config Resolution Chain**

```mermaid
flowchart TD
    A["get_agent_model_config(state, agent_name)"]
    B{"state.metadata.request exists\nand has get_agent_model_config?"}
    C["request.get_agent_model_config(agent_name)"]
    D{"model_name and\nmodel_provider valid?"}
    E["return (model_name, model_provider)"]
    F{"state.metadata has\nmodel_name / model_provider?"}
    G["return state.metadata.model_name,\nstate.metadata.model_provider"]
    H["return 'gpt-4.1', 'OPENAI'\n(hardcoded fallback)"]

    A --> B
    B -->|"yes"| C
    C --> D
    D -->|"yes"| E
    D -->|"no"| F
    B -->|"no"| F
    F -->|"yes"| G
    F -->|"no"| H
```
Sources: [src/utils/llm.py:172-183]()

---

## Structured Output & Manual Parsing

The system differentiates between models that support native JSON mode and those that require manual parsing.

### Native JSON Mode
For supported models (OpenAI, Anthropic, Groq, etc.), `call_llm` uses LangChain's `with_structured_output` [src/utils/llm.py:53-56](). This ensures the LLM output conforms strictly to the Pydantic schema provided. The system checks `has_json_mode()` on the `LLMModel` instance to decide [src/llm/models.py:51-66]().

### Manual Markdown Parsing
For models like DeepSeek or Google Gemini that may lack native JSON mode support in specific configurations [src/llm/models.py:53-54](), `call_llm` falls back to manual extraction [src/utils/llm.py:65-68]().
The `extract_json_from_response` function [src/utils/llm.py:109-170]() uses string manipulation to find ` ```json ` blocks, handles list-of-blocks content (common in reasoning models), and uses brace matching as a final fallback.

---

## Philosophy-Specific Prompting

Agents representing famous investors (e.g., Nassim Taleb, Warren Buffett) use specialized prompts to guide the LLM's reasoning.

### Pattern: Quantitative Analysis to Qualitative Synthesis
Agents typically perform heavy numerical lifting in Python before passing a summarized "analysis data" packet to the LLM.

**Example: Nassim Taleb Agent**
1. **Numerical Sub-analyses**: The agent calculates tail risk, antifragility, and convexity scores using `prices_df` and `financial_metrics` [src/agents/nassim_taleb.py:85-115]().
2. **LLM Synthesis**: The aggregated scores and data are passed to `generate_taleb_output` [src/agents/nassim_taleb.py:141-146]().
3. **Pydantic Schema**: The LLM must return a `NassimTalebSignal` containing signal, confidence, and reasoning [src/agents/nassim_taleb.py:26-30]().

**Diagram: Agent-to-LLM Integration Pattern**

```mermaid
flowchart LR
    subgraph "Agent module (e.g. src/agents/nassim_taleb.py)"
        SIG["NassimTalebSignal\n(Pydantic BaseModel)\nsignal: Literal[bullish,bearish,neutral]\nconfidence: int\nreasoning: str"]
        GEN["generate_taleb_output(ticker, analysis_data, state, agent_id)"]
    end

    subgraph "src/utils/llm.py"
        CALL["call_llm(prompt, pydantic_model,\nagent_name, state, default_factory)"]
        DEF["create_default_response(pydantic_model)"]
        EXT["extract_json_from_response(content)"]
    end

    subgraph "src/llm/models.py"
        INFO["get_model_info(model_name, model_provider)"]
        MDL["get_model(model_name, model_provider, api_keys)"]
    end

    GEN --> CALL
    CALL --> INFO
    CALL --> MDL
    CALL --> EXT
    CALL --> DEF
    SIG -.->|"pydantic_model arg"| CALL
```
Sources: [src/agents/nassim_taleb.py:26-30](), [src/agents/nassim_taleb.py:141-152](), [src/utils/llm.py:10-84]()

---

## Fallback & Default Responses

When an LLM call fails after all retries, `call_llm` ensures the system remains stable by returning a safe default object.

**`create_default_response`** [src/utils/llm.py:87-106]() introspects the Pydantic model's fields to generate zero-value defaults:
- `str` fields become: `"Error in analysis, using default"`
- `float` fields become: `0.0`
- `int` fields become: `0`
- `dict` fields become: `{}`
- `Literal` fields take the first allowed value in the definition [src/utils/llm.py:102]().

This prevents the LangGraph execution from crashing due to missing or malformed agent outputs.

Sources: [src/utils/llm.py:87-106](), [src/agents/valuation.py:151-154]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [ROADMAP.md](ROADMAP.md)
- [VISION.md](VISION.md)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/run.bat](docker/run.bat)
- [docker/run.sh](docker/run.sh)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides technical guidance for developers contributing to or extending the AI Hedge Fund system. It covers the development environment, dependency management, code quality tools, testing infrastructure, and build processes for the Python backend, React/TypeScript frontend, and the experimental v2 pipeline.

For detailed information about specific topics, see:
- **Project Structure & Dependencies** — [Project Structure & Dependencies](#7.1) for directory organization and Poetry configuration.
- **Environment Configuration** — [Environment Configuration](#7.2) for API keys and environment variables.
- **Docker Deployment** — [Docker Deployment](#7.3) for containerized workflows and Ollama integration.
- **Testing Infrastructure** — [Testing Infrastructure](#7.4) for test suite structure and execution.
- **v2 Quantitative Pipeline** — [v2 Quantitative Pipeline](#7.5) for the experimental rebuilt signal pipeline.

---

## Development Environment Overview

The AI Hedge Fund system uses a monorepo structure containing the core agent logic (`src/`), a full-stack web application (`app/`), and an experimental quantitative pipeline (`v2/`). Development requires Python 3.11+ and Node.js for the frontend.

**Development Stack**

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Backend Language | Python 3.11+ | Agent logic, API endpoints, backtesting |
| Backend Framework | FastAPI | REST API and SSE streaming |
| Dependency Manager | Poetry | Python package management |
| Frontend Framework | React + TypeScript | Visual flow editor UI |
| Containerization | Docker | Local LLM (Ollama) and app orchestration |
| Quant Pipeline | Pydantic (v2) | Structured signals and execution models |

Sources: [pyproject.toml:1-40](), [pyproject.toml:14-14]()

---

## Dependency Management with Poetry

The project uses **Poetry** for deterministic Python dependency management. All dependencies are declared in [pyproject.toml:1-60]() and locked in [poetry.lock:1-50]().

### Core Dependencies

**Backend & Agent Core**
```toml
langchain = "^0.3.7"
langgraph = "0.2.56"
pandas = "^2.1.0"
fastapi = {extras = ["standard"], version = "^0.104.0"}
pydantic = "^2.4.2"
```

**Development Tools**
```toml
[tool.poetry.group.dev.dependencies]
pytest = "^7.4.0"
black = "^23.7.0"
isort = "^5.12.0"
flake8 = "^6.1.0"
```

Sources: [pyproject.toml:13-46]()

### Dependency Resolution Workflow

```mermaid
graph TB
    ["pyproject.toml<br/>Dependency declarations"] -->|"poetry lock"| ["poetry.lock<br/>Locked versions + hashes"]
    ["poetry.lock<br/>Locked versions + hashes"] -->|"poetry install"| ["Virtual Environment<br/>(poetry shell)"]
    
    ["New Dependency"] -->|"poetry add"| ["pyproject.toml<br/>Dependency declarations"]
```

Sources: [pyproject.toml:1-61](), [poetry.lock:1-12]()

---

## Docker & Containerization

The project provides a robust Docker environment, specifically optimized for running local LLMs via Ollama and managing complex multi-service setups.

### Docker Architecture

```mermaid
graph TD
    subgraph "Docker_Host"
        subgraph "Services_(docker-compose.yml)"
            ["hedge-fund<br/>(src/main.py)"]
            ["backtester<br/>(src/backtester.py)"]
            ["ollama<br/>(ollama/ollama:latest)"]
        end
        
        ["env_file_(.env)"]
        ["ollama_data_volume"]
    end

    ["hedge-fund<br/>(src/main.py)"] -->|"OLLAMA_BASE_URL"| ["ollama<br/>(ollama/ollama:latest)"]
    ["backtester<br/>(src/backtester.py)"] -->|"OLLAMA_BASE_URL"| ["ollama<br/>(ollama/ollama:latest)"]
    ["env_file_(.env)"] --> ["hedge-fund<br/>(src/main.py)"]
    ["env_file_(.env)"] --> ["backtester<br/>(src/backtester.py)"]
    ["ollama<br/>(ollama/ollama:latest)"] --> ["ollama_data_volume"]
```

Sources: [docker/docker-compose.yml:1-95](), [docker/Dockerfile:1-22]()

### Management Scripts
Developers should use the provided wrapper scripts for common Docker tasks:
- **Build**: `./run.sh build` or `run.bat build` [docker/run.sh:164-167]().
- **Local LLM**: `./run.sh ollama` starts the Ollama container and lists models [docker/run.sh:170-194]().
- **Model Management**: `./run.sh pull llama3` downloads specific models into the container [docker/run.sh:197-234]().

---

## Code Quality & Standards

The project enforces strict formatting via `black` and `isort`, configured in [pyproject.toml:52-60]().

| Tool | Configuration | Command |
|------|---------------|---------|
| **Black** | `line-length = 420` | `poetry run black .` |
| **isort** | `profile = "black"` | `poetry run isort .` |
| **flake8** | Standard linting | `poetry run flake8` |

Sources: [pyproject.toml:52-60]()

---

## v2 Pipeline Development (WIP)

The `v2/` directory contains a ground-up rebuild of the hedge fund logic, moving away from personality-based agents toward a data-driven quantitative pipeline covering signals, features, and risk management.

### v2 Component Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        ["Alpha Signal"]
        ["Capital Allocation"]
        ["Risk Constraint"]
    end

    subgraph "Code_Entity_Space_(v2/)"
        ["Signal_Interface"]
        ["Allocator_CIO"]
        ["RiskModel_HardCaps"]
    end

    ["Alpha Signal"] -.-> ["Signal_Interface"]
    ["Capital Allocation"] -.-> ["Allocator_CIO"]
    ["Risk Constraint"] -.-> ["RiskModel_HardCaps"]
```

Sources: [ROADMAP.md:24-84](), [VISION.md:55-71]()

### Key v2 Roadmap Items
- **AlphaModel / Signal Interface**: The contract every analyst implements [ROADMAP.md:24-24]().
- **Portfolio Construction**: Logic to blend analyst views into target weights [ROADMAP.md:67-67]().
- **Risk Model**: Hard caps and pod-level budgets [ROADMAP.md:79-79]().
- **Validation Gate**: CPCV and probability of backtest overfitting [ROADMAP.md:31-31]().

---

## Testing Infrastructure

Testing is managed via `pytest`. The suite covers API rate limiting, cache mechanisms, and backtesting integration.

**Execution:**
```bash
# Run all tests
poetry run pytest

# Run specific backtester scripts
poetry run backtester --ticker AAPL
```

Sources: [pyproject.toml:43](), [pyproject.toml:62]()

---

## Contributing Workflow

1. **Setup**: Clone repo and run `cp .env.example .env` [docker/README.md:57-70]().
2. **Environment**: Configure `FINANCIAL_DATASETS_API_KEY` and at least one LLM key [docker/README.md:72-84]().
3. **Develop**: Make changes in `src/` (v1 agents) or `v2/` (quant pipeline).
4. **Verify**: Run `poetry run black .` and `poetry run pytest`.
5. **Docker Test**: Validate changes in container via `./run.sh --ticker AAPL main` [docker/run.sh:117]().

Sources: [docker/README.md:53-182](), [pyproject.toml:1-62](), [ROADMAP.md:111-130]()

---

# Page: Project Structure & Dependencies

# Project Structure & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [src/__init__.py](src/__init__.py)
- [src/agents/__init__.py](src/agents/__init__.py)
- [src/data/__init__.py](src/data/__init__.py)
- [src/llm/__init__.py](src/llm/__init__.py)
- [src/tools/__init__.py](src/tools/__init__.py)

</details>



## Purpose

This page documents the organization of the AI Hedge Fund codebase, its dependency management approach using Poetry, and the specific libraries integrated into the system. For information about environment configuration and API key setup, see [Environment Configuration](). For details on specific frontend or backend architectures, see [Backend Architecture]() and [Frontend Architecture]().

---

## Project Directory Structure

The AI Hedge Fund repository follows a monorepo structure containing both Python backend and TypeScript frontend code, organized to support multi-agent trading systems and web-based visualization.

**Repository layout (top level):**

```mermaid
graph TB
    subgraph "Root"
        pyproject["pyproject.toml"]
        poetrylock["poetry.lock"]
        dotenv[".env / .env.example"]
        gitignore[".gitignore"]
    end

    subgraph "src/ — Core Python Package"
        src_agents["src/agents/\n15+ analyst agent modules"]
        src_tools["src/tools/api.py\nFinancial data client"]
        src_llm["src/llm/models.py\nget_model()"]
        src_utils["src/utils/analysts.py\nANALYST_CONFIG"]
        src_main["src/main.py\nrun_hedge_fund()"]
        src_bt["src/backtesting/\nBacktestEngine & CLI"]
    end

    subgraph "app/ — FastAPI + Frontend Package"
        subgraph "app/backend/"
            be_routes["routes/\nFastAPI route handlers"]
            be_services["services/\ngraph.py, backtest, ollama"]
            be_models["models/\nSQLAlchemy ORM"]
            be_schemas["schemas/\nPydantic request/response"]
            be_db["database.py\nSQLite via SQLAlchemy"]
        end
        subgraph "app/frontend/"
            fe_src["src/\nReact/TypeScript source"]
            fe_pkg["package.json\npnpm dependencies"]
            fe_vite["vite.config.ts"]
            fe_tailwind["tailwind.config.ts"]
        end
    end

    subgraph "v2/ — Quantitative Pipeline"
        v2_models["v2/models.py\nSignalResult, PortfolioTarget"]
    end

    pyproject --> src_main
    pyproject --> be_routes
    pyproject --> v2_models
```

Sources: [pyproject.toml:1-11](), [app/frontend/package.json:1-55](), [v2/models.py:1-68]()

---

## Poetry Dependency Management

The project uses **Poetry** as its package and dependency manager, replacing traditional `requirements.txt` with a more robust solution that provides deterministic builds and dependency resolution.

### Package Configuration

The project defines three Python packages in its Poetry configuration to ensure proper module resolution across the core logic, the web application, and the new quantitative pipeline:

| Package | Source Directory | Purpose |
|---------|-----------------|---------|
| `src` | Root-level `src/` | Core hedge fund logic, agents, tools, backtesting |
| `v2` | Root-level `v2/` | Experimental quantitative pipeline (signals, optimization) |
| `app` | Root-level `app/` | FastAPI backend application |

**Sources:** [pyproject.toml:7-11]()

### Poetry Commands

```bash
# Install all dependencies (production + dev)
poetry install

# Install only production dependencies
poetry install --no-dev

# Add a new dependency
poetry add <package-name>

# Add a development dependency
poetry add --group dev <package-name>

# Update dependencies
poetry update

# Run commands in Poetry environment
poetry run python main.py
```

The `poetry.lock` file contains cryptographic hashes for every dependency to ensure reproducible builds across environments.

**Sources:** [pyproject.toml:1-60](), [poetry.lock:1-12]()

---

## Core Dependencies Breakdown

The project integrates 25+ core libraries organized into functional categories:

**Dependency map (key packages only):**

```mermaid
graph LR
    subgraph "LLM_Providers"
        lc["langchain ^0.3.7"]
        lc_oai["langchain-openai ^0.3.5"]
        lc_ant["langchain-anthropic 0.3.5"]
        lc_groq["langchain-groq 0.2.3"]
        lc_ds["langchain-deepseek ^0.1.2"]
        lc_ol["langchain-ollama 0.3.6"]
        lc_gg["langchain-google-genai ^2.0.11"]
        lc_gc["langchain-gigachat ^0.3.12"]
        lc_xai["langchain-xai ^0.2.5"]
    end

    subgraph "Orchestration"
        lg["langgraph 0.2.56"]
    end

    subgraph "Data_Analysis"
        pd["pandas ^2.1.0"]
        np["numpy ^1.24.0"]
        sci["scipy ^1.11.0"]
        mpl["matplotlib ^3.9.2"]
    end

    subgraph "Backend_API"
        fa["fastapi ^0.104.0"]
        pyd["pydantic ^2.4.2"]
        sa["sqlalchemy ^2.0.22"]
        alembic["alembic ^1.12.0"]
        hx["httpx ^0.27.0"]
    end

    subgraph "CLI_UI"
        quest["questionary ^2.1.0"]
        rich["rich ^13.9.4"]
        col["colorama ^0.4.6"]
        tab["tabulate ^0.9.0"]
        dotenv["python-dotenv 1.0.0"]
    end
```

Sources: [pyproject.toml:13-40]()

### LLM Provider Dependencies

The system supports 8+ LLM providers through dedicated LangChain integration packages. Each provider package follows the `langchain-<provider>` naming convention:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `langchain-openai` | ^0.3.5 | OpenAI integration (GPT-4, o1, etc.) |
| `langchain-anthropic` | 0.3.5 | Anthropic integration (Claude 3.5) |
| `langchain-groq` | 0.2.3 | Groq inference (Llama 3, Mixtral) |
| `langchain-deepseek` | ^0.1.2 | DeepSeek integration |
| `langchain-ollama` | 0.3.6 | Local model deployment |
| `langchain-google-genai` | ^2.0.11 | Google AI integration (Gemini) |
| `langchain-gigachat` | ^0.3.12 | GigaChat integration |
| `langchain-xai` | ^0.2.5 | xAI integration (Grok) |

The base `langchain` (^0.3.7) package provides the common framework that all provider integrations build upon.

**Sources:** [pyproject.toml:15-39]()

### Agent Orchestration

| Dependency | Version | Purpose |
|------------|---------|---------|
| `langgraph` | 0.2.56 | Multi-agent workflow orchestration using stateful graphs |

LangGraph enables the construction of cyclic and acyclic graphs where nodes represent agents (analysts, risk manager, portfolio manager) and edges represent data flow. This is the core library enabling the multi-agent decision pipeline.

**Sources:** [pyproject.toml:21]()

### Financial Data & Analysis

| Dependency | Version | Purpose |
|------------|---------|---------|
| `pandas` | ^2.1.0 | DataFrame operations for price/metrics time series |
| `numpy` | ^1.24.0 | Numerical array operations for calculations |
| `scipy` | ^1.11.0 | Scientific computing for portfolio optimization |
| `matplotlib` | ^3.9.2 | Chart generation for backtest visualizations |

These libraries form the quantitative foundation. Pandas handles OHLCV data and financial metrics, while Numpy and Scipy power volatility calculations and risk-adjusted position sizing.

**Sources:** [pyproject.toml:22-25](), [pyproject.toml:40]()

### Backend Web Framework

| Dependency | Version | Purpose |
|------------|---------|---------|
| `fastapi` | ^0.104.0 | Async REST API framework |
| `fastapi-cli` | ^0.0.7 | Command-line development server |
| `pydantic` | ^2.4.2 | Data validation and serialization |
| `httpx` | ^0.27.0 | Async HTTP client for external API calls |
| `sqlalchemy` | ^2.0.22 | SQL ORM for database operations |
| `alembic` | ^1.12.0 | Database schema migration tool |

FastAPI provides the backend endpoints with Server-Sent Events (SSE) streaming. Pydantic models enforce type safety across API boundaries, including the single source of truth for the v2 pipeline defined in `v2/models.py`.

**Sources:** [pyproject.toml:32-37](), [v2/models.py:1-68]()

---

## Development Dependencies

The project includes development tools for code quality, testing, and formatting:

| Tool | Version | Purpose |
|------|---------|---------|
| `pytest` | ^7.4.0 | Unit and integration testing |
| `black` | ^23.7.0 | Code formatter |
| `isort` | ^5.12.0 | Import sorter |
| `flake8` | ^6.1.0 | Linter |

**Sources:** [pyproject.toml:42-46]()

### Code Formatting Configuration

The project uses an unusually long line length (420) to accommodate complex LangChain chains and agent prompts without forced line breaks.

**Black Configuration:**
```toml
[tool.black]
line-length = 420
target-version = ['py311']
include = '\.pyi?$'
```

**isort Configuration:**
```toml
[tool.isort]
profile = "black"
force_alphabetical_sort_within_sections = true
```

**Sources:** [pyproject.toml:52-60]()

---

## Python Version Requirement

The project requires **Python 3.11 or higher** (`python = "^3.11"`). This version is chosen for its improved performance, better error messages, and support for modern type hinting features.

**Sources:** [pyproject.toml:14]()

---

## CLI Entry Points

Poetry defines a custom command-line script for running the backtester directly:

```toml
[tool.poetry.scripts]
backtester = "src.backtesting.cli:main"
```

After `poetry install`, this creates a `backtester` executable that invokes the main entry point in the backtesting module.

**Sources:** [pyproject.toml:61-62]()

---

## Frontend Dependencies

The React frontend lives at `app/frontend/` and uses **pnpm** as its package manager. It is managed independently from the Python backend using Vite.

**Frontend runtime dependencies:**

```mermaid
graph LR
    subgraph "Canvas"
        xyflow["@xyflow/react ^12.5.1\nFlow editor canvas"]
    end
    subgraph "UI_Components"
        radix["@radix-ui/* packages\naccordion, dialog, popover,\ntabs, tooltip, checkbox..."]
        lucide["lucide-react ^0.507.0\nIcon library"]
        shadcn["shadcn-ui ^0.9.5\nComponent scaffolding"]
        cmdk["cmdk ^1.1.1\nCommand palette"]
        sonner["sonner ^2.0.5\nToast notifications"]
        panels["react-resizable-panels ^3.0.1\nSplit-pane layouts"]
    end
    subgraph "Styling"
        tw["tailwindcss ^3.4.1\nUtility CSS"]
        twmerge["tailwind-merge ^3.2.0"]
        cva["class-variance-authority ^0.7.1"]
        clsx["clsx ^2.1.1"]
        nextthemes["next-themes ^0.4.6\nTheme provider"]
    end
    subgraph "Core"
        react["react ^18.2.0"]
        reactdom["react-dom ^18.2.0"]
        syntax["react-syntax-highlighter ^15.6.1"]
    end
```

| Package | Version | Role |
|---|---|---|
| `@xyflow/react` | ^12.5.1 | Visual flow canvas for agent orchestration |
| `react` / `react-dom` | ^18.2.0 | Core UI framework |
| `@radix-ui/react-*` | various | Accessible headless UI primitives (e.g., Tooltip, Command) |
| `sonner` | ^2.0.5 | Toast/notification system |
| `cmdk` | ^1.1.1 | Command-palette widget |
| `lucide-react` | ^0.507.0 | SVG icon set |
| `next-themes` | ^0.4.6 | Theme provider for dark/light mode |
| `tailwind-merge` | ^3.2.0 | Conditional Tailwind class merging |
| `react-resizable-panels` | ^3.0.1 | Resizable layout panels |
| `react-syntax-highlighter` | ^15.6.1 | Code display in output dialogs |

**Frontend dev dependencies:**

| Package | Version | Role |
|---|---|---|
| `vite` | ^5.0.12 | Dev server and bundler |
| `typescript` | ^5.3.3 | Type checking |
| `tailwindcss` | ^3.4.1 | Utility-first CSS framework |
| `@vitejs/plugin-react` | ^4.2.1 | React HMR support for Vite |

Sources: [app/frontend/package.json:11-54](), [app/frontend/pnpm-lock.yaml:10-79](), [app/frontend/tailwind.config.ts:137-141](), [app/frontend/src/components/ui/command.tsx:1-145](), [app/frontend/src/components/ui/tooltip.tsx:1-30]()

---

## Build System

The project uses Poetry's native build backend:

```toml
[build-system]
requires = ["poetry-core"]
build-backend = "poetry.core.masonry.api"
```

This configuration enables building wheel distributions and local editable installs via `poetry install`.

**Sources:** [pyproject.toml:48-50]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/backend/alembic/versions/add_api_keys_table.py](app/backend/alembic/versions/add_api_keys_table.py)
- [app/backend/repositories/api_key_repository.py](app/backend/repositories/api_key_repository.py)
- [app/backend/routes/api_keys.py](app/backend/routes/api_keys.py)
- [app/backend/services/api_key_service.py](app/backend/services/api_key_service.py)
- [app/frontend/src/components/settings/api-keys.tsx](app/frontend/src/components/settings/api-keys.tsx)
- [app/frontend/src/data/models.ts](app/frontend/src/data/models.ts)
- [app/frontend/src/services/api-keys-api.ts](app/frontend/src/services/api-keys-api.ts)
- [src/llm/api_models.json](src/llm/api_models.json)
- [src/llm/models.py](src/llm/models.py)
- [src/utils/api_key.py](src/utils/api_key.py)
- [src/utils/llm.py](src/utils/llm.py)

</details>



This document covers the configuration system for the AI Hedge Fund application, including environment variables, API key management, and provider-specific settings. The system is designed to support both a CLI-driven workflow and a persistent web-based platform.

## Overview

The AI Hedge Fund system uses a dual-layer configuration approach:
- **Environment variables** in `.env` (copied from `.env.example`) for system-level configuration and default API keys when using the CLI [ .env.example:1-43]().
- **Database storage** in `hedge_fund.db` via an `api_keys` table for management through the web interface [app/backend/alembic/versions/add_api_keys_table.py:24-35]().

The configuration system supports multiple LLM providers and the Financial Datasets API for market data access.

## Environment Variable Architecture

### Environment Configuration Flow

The system resolves API keys by checking the request metadata first (web UI path) and falling back to system environment variables (CLI path).

**API key resolution in `get_model()`**

```mermaid
flowchart TD
    subgraph CLI_Path["CLI Path"]
        DOTENV[".env file"]
        SYS_ENV["os.getenv()"]
    end

    subgraph Web_App_Path["Web App Path"]
        WEBUI["ApiKeysSettings component"]
        APIKEYS_SERVICE["apiKeysService"]
        APIKEYS_ROUTE["app/backend/routes/api_keys.py"]
        SQLITE["hedge_fund.db: api_keys table"]
        REPO["ApiKeyRepository"]
    end

    subgraph Logic["src/llm/models.py"]
        GET_MODEL["get_model(model_name, model_provider, api_keys)"]
        RESOLVE["(api_keys or {}).get('KEY') or os.getenv('KEY')"]
        LLM_CLIENT["LangChain Chat Client"]
    end

    DOTENV --> SYS_ENV
    SYS_ENV --> RESOLVE

    WEBUI --> APIKEYS_SERVICE
    APIKEYS_SERVICE --> APIKEYS_ROUTE
    APIKEYS_ROUTE --> REPO
    REPO --> SQLITE
    SQLITE --> GET_MODEL

    GET_MODEL --> RESOLVE
    RESOLVE --> LLM_CLIENT
```

Sources: [src/llm/models.py:151-238](), [app/frontend/src/components/settings/api-keys.tsx:122-150](), [app/backend/repositories/api_key_repository.py:15-46](), [src/utils/api_key.py:3-9]()

## Core Environment Variables

### Financial Data Configuration

| Variable | Purpose | Required | Default |
|----------|---------|----------|---------|
| `FINANCIAL_DATASETS_API_KEY` | API key for financialdatasets.ai market data | Yes* | None |

*Required for accessing financial data. Without this key, agents cannot fetch stock prices, fundamentals, or news.

**Source:** [.env.example:1-3]()

### LLM Provider Configuration

The system supports multiple LLM providers through the `ModelProvider` enum [src/llm/models.py:17-34](). Each provider requires specific environment variables for authentication:

| Provider | `ModelProvider` Enum | Environment Variables | LangChain Client |
|----------|---------------------------|----------------------|------------------|
| OpenAI | `OPENAI` | `OPENAI_API_KEY`, `OPENAI_API_BASE` | `ChatOpenAI` |
| Anthropic | `ANTHROPIC` | `ANTHROPIC_API_KEY` | `ChatAnthropic` |
| DeepSeek | `DEEPSEEK` | `DEEPSEEK_API_KEY` | `ChatDeepSeek` |
| Google | `GOOGLE` | `GOOGLE_API_KEY` | `ChatGoogleGenerativeAI` |
| Groq | `GROQ` | `GROQ_API_KEY` | `ChatGroq` |
| xAI | `XAI` | `XAI_API_KEY` | `ChatXAI` |
| GigaChat | `GIGACHAT` | `GIGACHAT_API_KEY` | `GigaChat` |
| OpenRouter | `OPENROUTER` | `OPENROUTER_API_KEY` | `ChatOpenAI` |
| Azure OpenAI | `AZURE_OPENAI` | `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_DEPLOYMENT_NAME` | `AzureChatOpenAI` |
| Ollama | `OLLAMA` | `OLLAMA_HOST`, `OLLAMA_BASE_URL` | `ChatOllama` |
| Kimi | `KIMI` | `MOONSHOT_API_KEY`, `MOONSHOT_BASE_URL` | `ChatOpenAI` |

**Sources:** [.env.example:5-43](), [src/llm/models.py:151-238]()

## Model Configuration Files

The system loads available models from JSON configuration files at startup to populate the UI and validate selections.

### api_models.json
Located at `src/llm/api_models.json`, this file defines the registry of cloud-hosted models [src/llm/api_models.json:1-37]().

### ollama_models.json
Located at `src/llm/ollama_models.json`, this file defines locally-hosted Ollama models [src/llm/models.py:112-118]().

### Model Metadata Structure
The `LLMModel` class [src/llm/models.py:36-88]() provides utility methods:
- `has_json_mode()`: Returns `False` for DeepSeek and Gemini models, or specific Ollama models without support [src/llm/models.py:51-66]().
- `is_custom()`: Checks if the model name is a placeholder `-` [src/llm/models.py:47-49]().
- `is_anthropic_reasoning()`: Identifies Claude models that require prompt-based JSON extraction instead of tool-calling [src/llm/models.py:80-82]().

**Sources:** [src/llm/models.py:36-118](), [src/llm/api_models.json:1-37]()

## API Key Management System

### Web UI Key Store Architecture

The web application stores API keys in the `api_keys` table. The frontend `ApiKeysSettings` component [app/frontend/src/components/settings/api-keys.tsx:85-215]() manages these keys via the `apiKeysService`.

**Data Flow: API Key Persistence**

```mermaid
flowchart LR
    subgraph UI["app/frontend/src/components/settings"]
        Component["ApiKeysSettings"]
        HandleChange["handleKeyChange()"]
    end

    subgraph Service["app/frontend/src/services"]
        ServiceAPI["apiKeysService.ts"]
    end

    subgraph Backend_Routes["app/backend/routes"]
        Route["api_keys.py: create_or_update_api_key"]
    end

    subgraph Persistence["app/backend/repositories"]
        Repo["ApiKeyRepository: create_or_update_api_key"]
        DB[("api_keys table")]
    end

    Component --> HandleChange
    HandleChange --> ServiceAPI
    ServiceAPI --> Route
    Route --> Repo
    Repo --> DB
```

**Key Components:**
- `ApiKeyRepository`: Handles CRUD operations on the `api_keys` table [app/backend/repositories/api_key_repository.py:9-130]().
- `ApiKeyService`: A helper service to load active keys into a dictionary for agent requests [app/backend/services/api_key_service.py:6-23]().
- `api_keys` table: Stores `provider`, `key_value`, `is_active`, and `last_used` timestamps [app/backend/alembic/versions/add_api_keys_table.py:24-35]().

**Sources:** [app/backend/repositories/api_key_repository.py:15-46](), [app/backend/routes/api_keys.py:19-40](), [app/frontend/src/services/api-keys-api.ts:69-82]()

### Configuration Priority

The `call_llm` function [src/utils/llm.py:10-85]() and `get_model()` [src/llm/models.py:151-238]() resolve API keys using a two-tier fallback mechanism:

```python
# Pattern used in get_model() for all providers
api_key = (api_keys or {}).get("PROVIDER_API_KEY") or os.getenv("PROVIDER_API_KEY")
```

1. **`api_keys` dict**: Keys retrieved from the database or state metadata and passed during the request lifecycle [src/llm/models.py:151-153](), [src/utils/llm.py:42-46]().
2. **`os.getenv()`**: Keys defined in the local `.env` file [src/llm/models.py:153]().

**Sources:** [src/llm/models.py:151-238](), [src/utils/api_key.py:3-9](), [src/utils/llm.py:42-49]()

## Provider-Specific Configuration

### LLM Provider Setup

Different providers require different instantiation logic in `get_model()`:

- **OpenAI**: Supports `OPENAI_API_BASE` for custom endpoints [src/llm/models.py:162-167]().
- **Azure OpenAI**: Requires `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, and `AZURE_OPENAI_DEPLOYMENT_NAME` [src/llm/models.py:219-238]().
- **OpenRouter**: Configures `ChatOpenAI` with the OpenRouter base URL and sets specific headers [src/llm/models.py:182-202]().
- **Ollama**: Connects to a local instance via `base_url` derived from `OLLAMA_BASE_URL` or `OLLAMA_HOST` [src/llm/models.py:174-181]().
- **GigaChat**: Supports direct API keys through the `GigaChat` LangChain integration [src/llm/models.py:209-218]().
- **Kimi (Moonshot)**: Uses `ChatOpenAI` with `MOONSHOT_BASE_URL` (defaulting to `https://api.moonshot.cn/v1`) [src/llm/models.py:203-208]().

**Sources:** [src/llm/models.py:151-238]()

## Configuration Validation

### Error Handling in get_model()

When a required API key is missing, the system raises a `ValueError` with specific instructions. For example, the Groq provider check:

```python
if not api_key:
    # Print error to console
    print(f"API Key Error: Please make sure GROQ_API_KEY is set in your .env file or provided via API keys.")
    raise ValueError("Groq API key not found.  Please make sure GROQ_API_KEY is set in your .env file or provided via API keys.")
```

**Sources:** [src/llm/models.py:154-158]()

### Security and Persistence

- **Key Visibility**: The UI masks API keys using password-type inputs but allows toggling visibility for verification [app/frontend/src/components/settings/api-keys.tsx:191-215]().
- **Last Used Tracking**: The system updates a `last_used` timestamp in the database whenever a key is successfully utilized [app/backend/repositories/api_key_repository.py:107-118]().
- **Deactivation**: Keys can be deactivated without being deleted, allowing users to temporarily disable a provider [app/backend/repositories/api_key_repository.py:96-105]().

**Sources:** [app/frontend/src/components/settings/api-keys.tsx:152-157](), [app/backend/routes/api_keys.py:130-153]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [app/README.md](app/README.md)
- [app/run.bat](app/run.bat)
- [app/run.sh](app/run.sh)
- [docker/.dockerignore](docker/.dockerignore)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [docker/run.bat](docker/run.bat)
- [docker/run.sh](docker/run.sh)
- [src/utils/__init__.py](src/utils/__init__.py)
- [src/utils/docker.py](src/utils/docker.py)
- [src/utils/ollama.py](src/utils/ollama.py)

</details>



The AI Hedge Fund system provides a robust Docker-based deployment architecture designed to containerize the multi-agent trading simulation and its dependencies. This setup supports both cloud-based LLM providers and local inference via Ollama, with specialized configurations for different hardware architectures including NVIDIA GPUs and Apple Silicon.

## Container Architecture

The deployment is centered around a multi-stage `Dockerfile` and a `docker-compose.yml` that orchestrates the hedge fund application alongside an optional local LLM server.

### Dockerfile Implementation
The system uses a `python:3.11-slim` base image [docker/Dockerfile:1-1](). It leverages Poetry for dependency management but configures it to install packages directly into the system Python environment to reduce container overhead [docker/Dockerfile:15-16]().

Key characteristics:
* **Environment**: Sets `PYTHONPATH=/app` to ensure internal modules are discoverable [docker/Dockerfile:6-6]().
* **Caching**: Copies `pyproject.toml` and `poetry.lock` separately before the rest of the source code to optimize layer caching [docker/Dockerfile:12-16]().
* **Entrypoint**: Defaults to `src/main.py` but is typically overridden by specific service commands in Compose [docker/Dockerfile:22-22]().

### Service Orchestration
The `docker-compose.yml` defines several service profiles to cater to different operational modes:

| Service | Purpose | Command |
| :--- | :--- | :--- |
| `ollama` | Local LLM Server | `ollama/ollama:latest` image with persistent volume [docker/docker-compose.yml:2-16]() |
| `hedge-fund` | Standard Execution | `python src/main.py` with default tickers [docker/docker-compose.yml:18-31]() |
| `hedge-fund-ollama` | Local LLM Execution | `python src/main.py --ollama` [docker/docker-compose.yml:48-61]() |
| `backtester` | Simulation Engine | `python src/backtester.py` [docker/docker-compose.yml:63-76]() |
| `backtester-ollama` | Local LLM Backtesting | `python src/backtester.py --ollama` [docker/docker-compose.yml:78-91]() |

**Sources:** [docker/Dockerfile:1-22](), [docker/docker-compose.yml:1-92]()

## Deployment Data Flow

The following diagram illustrates how the Docker containers interact with the host system and external/internal LLM services.

### System Integration Diagram
```mermaid
graph TD
    subgraph "Host_System" ["Host System"]
        ENV[".env File"]
        SCRIPTS["run.sh / run.bat"]
    end

    subgraph "Docker_Network" ["Docker Network"]
        HF["hedge-fund container"]
        OL["ollama container (Optional)"]
    end

    subgraph "External_Services" ["External Services"]
        OPENAI["OpenAI / Anthropic API"]
        FIN["Financial Datasets API"]
    end

    SCRIPTS -->|Executes| HF
    ENV -->|Mounted_as_Volume| HF
    HF -->|LLM_Requests| OPENAI
    HF -->|Data_Requests| FIN
    HF -->|Local_Inference| OL
    OL -->|Persistent_Models| VOL["ollama_data Volume"]
```
**Sources:** [docker/docker-compose.yml:23-28](), [docker/run.sh:136-152](), [docker/run.bat:149-166]()

## Orchestration Scripts

The project includes `run.sh` (Linux/macOS) and `run.bat` (Windows) to simplify complex Docker commands. These scripts act as the primary interface for users to build, pull models, and execute simulations.

### Key Script Functions
* **Build**: Executes `docker build -t ai-hedge-fund` [docker/run.sh:164-167]().
* **Ollama Management**: Starts the Ollama container using the `embedded-ollama` profile and waits for the API to become responsive [docker/run.sh:170-194]().
* **Model Pulling**: Wraps `docker exec` to trigger `ollama pull <model>` inside the running container [docker/run.sh:224-224]().
* **Hardware Detection**: `run.sh` automatically detects NVIDIA GPUs via `nvidia-smi` and appends `docker-compose.nvidia.yml` if available [docker/run.sh:158-161]().

### Hardware Acceleration
The system supports specialized acceleration:
* **Apple Silicon**: Configured via `METAL_DEVICE=on` environment variables in the Compose file for M-series chips [docker/docker-compose.yml:9-11]().
* **NVIDIA**: Handled via an override file `docker-compose.nvidia.yml` triggered by the runner script when `nvidia-smi` is detected [docker/run.sh:160-160]().

**Sources:** [docker/run.sh:1-230](), [docker/run.bat:1-230](), [docker/docker-compose.yml:1-16]()

## Ollama Integration Logic

The system distinguishes between **Embedded** (running as a container within the Docker network) and **External** (running on the host or a remote server) Ollama configurations.

### Configuration Logic
The application determines the Ollama endpoint using the `OLLAMA_BASE_URL` environment variable. In Docker Compose, this defaults to `http://ollama:11434` (the internal service name) [docker/docker-compose.yml:28-28]().

The utility function `ensure_ollama_and_model` in `src/utils/docker.py` manages the lifecycle of models within the container:
1. **Availability Check**: Calls `is_ollama_available` to ping the endpoint [src/utils/docker.py:33-45]().
2. **Model Verification**: Lists existing models via `get_available_models` [src/utils/docker.py:48-60]().
3. **Automated Download**: If a required model (e.g., `llama3`) is missing, it triggers `download_model` which sends a POST request to the Ollama `/api/pull` endpoint [src/utils/docker.py:63-78]().

### Code-to-Container Mapping
This diagram maps internal utility functions to the containerized Ollama API endpoints they consume.

```mermaid
graph LR
    subgraph "Code_Entity_Space" ["Code Entity Space"]
        F1["ensure_ollama_and_model()"]
        F2["is_ollama_available()"]
        F3["download_model()"]
        F4["get_locally_available_models()"]
    end

    subgraph "Container_Space" ["Container Space"]
        C1["ollama container"]
        A1["/api/tags"]
        A2["/api/pull"]
        A3["/api/version"]
    end

    F1 -->|Calls| F2
    F1 -->|Calls| F3
    F2 -->|Pings| A3
    F3 -->|POST| A2
    F4 -->|GET| A1
    A1 -.->|Managed_by| C1
    A2 -.->|Managed_by| C1
    A3 -.->|Managed_by| C1
```

**Sources:** [src/utils/docker.py:8-30](), [src/utils/ollama.py:17-30](), [src/utils/ollama.py:67-80](), [docker/docker-compose.yml:28-28]()

## Usage Examples

### Running a Backtest with Local LLM
To run a backtest using a local Ollama instance:
```bash
cd docker
./run.sh --ticker AAPL --ollama backtest
```
This command triggers the `backtester-ollama` service in `docker-compose.yml`, which points the application to the `ollama` service container [docker/docker-compose.yml:78-91]().

### Using External Ollama
If an Ollama server is already running on the host (outside Docker), users can pass the `--ollama-base-url` flag:
```bash
./run.sh --ticker AAPL --ollama --ollama-base-url http://host.docker.internal:11434 main
```
The script detects this is an external URL and bypasses starting the `embedded-ollama` container profile [docker/run.sh:112-116]().

**Sources:** [docker/README.md:134-144](), [docker/run.sh:78-85](), [docker/docker-compose.yml:85-88]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/backend/services/backtest_service.py](app/backend/services/backtest_service.py)
- [src/backtesting/portfolio.py](src/backtesting/portfolio.py)
- [src/data/cache.py](src/data/cache.py)
- [src/data/models.py](src/data/models.py)
- [src/graph/state.py](src/graph/state.py)
- [src/tools/api.py](src/tools/api.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/backtesting/conftest.py](tests/backtesting/conftest.py)
- [tests/backtesting/integration/test_integration_long_only.py](tests/backtesting/integration/test_integration_long_only.py)
- [tests/backtesting/test_metrics.py](tests/backtesting/test_metrics.py)
- [tests/backtesting/test_portfolio.py](tests/backtesting/test_portfolio.py)
- [tests/test_api_rate_limiting.py](tests/test_api_rate_limiting.py)
- [tests/test_cache.py](tests/test_cache.py)

</details>



The AI Hedge Fund testing infrastructure ensures the reliability of financial data retrieval, the accuracy of the backtesting engine, and the robustness of the caching layer. The suite is built using `pytest` and utilizes extensive mocking to simulate API behaviors and market conditions.

## Test Suite Structure

The codebase organizes tests into functional areas corresponding to the core subsystems:

| Test Category | Directory / File | Focus |
|:---|:---|:---|
| **API Rate Limiting** | `tests/test_api_rate_limiting.py` | Validates retry logic and backoff for financial data providers. |
| **Caching** | `tests/test_cache.py` | Ensures data deduplication and persistence in the in-memory cache. |
| **Backtesting Unit** | `tests/backtesting/test_portfolio.py` | Validates portfolio math, margin tracking, and trade execution logic. |
| **Backtesting Integration** | `tests/backtesting/integration/` | End-to-end simulations using mock agents and the `BacktestEngine`. |
| **Fixtures** | `tests/backtesting/conftest.py` | Shared data setups for backtesting scenarios. |

Sources: `tests/test_api_rate_limiting.py` [7-8](), `tests/test_cache.py` [3-4](), `tests/backtesting/test_portfolio.py` [7-15](), `tests/backtesting/conftest.py` [6-13]().

## API and Rate Limiting Tests

The system communicates with external financial APIs via `_make_api_request` in `src/tools/api.py`. Testing this infrastructure is critical to ensure the system handles HTTP 429 (Too Many Requests) errors gracefully without crashing the agent workflow.

### Implementation Detail
The tests use `unittest.mock.patch` to intercept `requests.get`, `requests.post`, and `time.sleep` calls. This allows the suite to verify that:
1. **Linear Backoff**: The system waits for increasing durations (60s, 90s, 120s) between retries [src/tools/api.py:53-56]().
2. **Retry Exhaustion**: The system attempts a maximum of 3 retries before returning the final response [src/tools/api.py:46-57]().
3. **Method Support**: Both GET and POST requests are validated for rate-limiting compliance [tests/test_api_rate_limiting.py:46-80](), [tests/test_api_rate_limiting.py:83-114]().
4. **Error Isolation**: Non-429 errors (e.g., 500 Internal Server Error) are returned immediately without retrying [tests/test_api_rate_limiting.py:118-142]().

### API Interaction Flow
The following diagram illustrates how the test suite validates the interaction between the API tool and the rate-limiting logic.

**Diagram: API Rate Limit Validation Flow**
```mermaid
graph TD
    subgraph "Test Space (tests/test_api_rate_limiting.py)"
        "test_handles_multiple_rate_limits"["test_handles_multiple_rate_limits()"]
        "mock_get"["Mock requests.get"]
        "mock_sleep"["Mock time.sleep"]
    end

    subgraph "Code Entity Space (src/tools/api.py)"
        "_make_api_request"["_make_api_request()"]
    end

    "test_handles_multiple_rate_limits" -->| "Calls" | "_make_api_request"
    "_make_api_request" -->| "1. HTTP GET" | "mock_get"
    "mock_get" --| "Returns 429" | "_make_api_request"
    "_make_api_request" -->| "2. Wait (60s)" | "mock_sleep"
    "_make_api_request" -->| "3. Retry GET" | "mock_get"
    "mock_get" --| "Returns 200" | "_make_api_request"
    "_make_api_request" -->| "Return Response" | "test_handles_multiple_rate_limits"
```
Sources: `src/tools/api.py` [29-61](), `tests/test_api_rate_limiting.py` [46-80]().

## Cache Infrastructure Tests

The `Cache` class in `src/data/cache.py` provides an in-memory store to reduce API overhead. The test suite validates the deduplication logic across different data types.

### Key Validation Logic
* **Deduplication**: The `_merge_data` method is tested to ensure that when new data is appended to the cache, existing records (based on keys like `time`, `report_period`, or `filing_date`) are preserved while new unique records are added [src/data/cache.py:11-22](), [tests/test_cache.py:43-52]().
* **Isolation**: Tests confirm that data for different tickers (e.g., "AAPL" vs "MSFT") remains independent within the internal dictionaries [tests/test_cache.py:83-89]().
* **Singleton Integrity**: `get_cache()` is tested to ensure it returns the same instance across the application lifecycle [tests/test_cache.py:25-26]().

Sources: `src/data/cache.py` [1-22](), `tests/test_cache.py` [29-60]().

## Backtesting Engine Tests

Backtesting tests are split into unit tests for portfolio management and integration tests for the full `BacktestEngine` workflow.

### Portfolio Logic Unit Tests
The `Portfolio` class is tested in `tests/backtesting/test_portfolio.py` to ensure mathematical correctness for:
1. **Long Positions**: Buying shares with cash limits [tests/backtesting/test_portfolio.py:7-25]() and selling with realized gain calculation [tests/backtesting/test_portfolio.py:27-37]().
2. **Short Positions**: Margin requirements, available cash consumption [tests/backtesting/test_portfolio.py:63-75](), and margin release upon covering [tests/backtesting/test_portfolio.py:95-111]().
3. **Clamping**: Ensuring sales or covers do not exceed currently held positions [tests/backtesting/test_portfolio.py:40-47](), [tests/backtesting/test_portfolio.py:113-119]().

### Backtesting Integration Flow
The integration tests in `tests/backtesting/integration/` simulate multi-day trading scenarios using a `MockConfigurableAgent` to ensure the state is correctly passed through the `BacktestEngine`.

**Diagram: Backtesting Execution Path**
```mermaid
graph TD
    subgraph "Integration Test (tests/backtesting/integration/)"
        "test_long_only_strategy"["test_long_only_strategy_buys_and_sells()"]
        "MockAgent"["MockConfigurableAgent"]
    end

    subgraph "Backtesting Engine (src/backtesting/)"
        "BacktestEngine"["BacktestEngine.run_backtest()"]
        "Portfolio"["Portfolio.apply_long_buy()"]
        "Summary"["compute_portfolio_summary()"]
    end

    "test_long_only_strategy" -->| "Initializes" | "BacktestEngine"
    "BacktestEngine" -->| "Requests Decisions" | "MockAgent"
    "BacktestEngine" -->| "Executes" | "Portfolio"
    "BacktestEngine" -->| "Finalizes" | "Summary"
    "Summary" -->| "Asserts" | "test_long_only_strategy"
```
Sources: `src/backtesting/engine.py` [1](), `src/backtesting/portfolio.py` [9-15](), `tests/backtesting/integration/test_integration_long_only.py` [4-50]().

## How to Run Tests

The project uses `pytest` as the test runner.

### Prerequisites
Ensure all dependencies are installed via Poetry:
```bash
poetry install
```

### Execution Commands
Run the entire test suite:
```bash
poetry run pytest
```

Run specific test modules:
```bash
# API Tests
poetry run pytest tests/test_api_rate_limiting.py

# Cache Tests
poetry run pytest tests/test_cache.py

# Portfolio Unit Tests
poetry run pytest tests/backtesting/test_portfolio.py

# Backtesting Integration Tests
poetry run pytest tests/backtesting/integration/
```

### Coverage
The tests are designed to cover the critical data and execution path:
1. **Data Retrieval**: Rate limiting and retries (validated in `tests/test_api_rate_limiting.py`).
2. **Data Persistence**: Deduplication and caching (validated in `tests/test_cache.py`).
3. **Financial Math**: Portfolio state, margin, and cost-basis (validated in `tests/backtesting/test_portfolio.py`).
4. **Engine Workflow**: Multi-day iteration and metric consistency (validated in `tests/backtesting/integration/`).

Sources: `tests/test_api_rate_limiting.py` [173-198](), `tests/backtesting/test_portfolio.py` [121-140](), `tests/backtesting/integration/test_integration_long_only.py` [84-91]().

---

# Page: v2 Quantitative Pipeline

# v2 Quantitative Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [v2/README.md](v2/README.md)
- [v2/__init__.py](v2/__init__.py)
- [v2/backtesting/__init__.py](v2/backtesting/__init__.py)
- [v2/backtesting/__main__.py](v2/backtesting/__main__.py)
- [v2/backtesting/engine.py](v2/backtesting/engine.py)
- [v2/backtesting/models.py](v2/backtesting/models.py)
- [v2/backtesting/test_backtest.py](v2/backtesting/test_backtest.py)
- [v2/conftest.py](v2/conftest.py)
- [v2/data/__init__.py](v2/data/__init__.py)
- [v2/data/client.py](v2/data/client.py)
- [v2/data/models.py](v2/data/models.py)
- [v2/data/protocol.py](v2/data/protocol.py)
- [v2/data/test_client.py](v2/data/test_client.py)
- [v2/data/test_client_contract.py](v2/data/test_client_contract.py)
- [v2/event_study/__init__.py](v2/event_study/__init__.py)
- [v2/event_study/__main__.py](v2/event_study/__main__.py)
- [v2/event_study/engine.py](v2/event_study/engine.py)
- [v2/features/__init__.py](v2/features/__init__.py)
- [v2/models.py](v2/models.py)
- [v2/pipeline/__init__.py](v2/pipeline/__init__.py)
- [v2/pipeline/execution.py](v2/pipeline/execution.py)
- [v2/portfolio/__init__.py](v2/portfolio/__init__.py)
- [v2/portfolio/optimizer.py](v2/portfolio/optimizer.py)
- [v2/risk/__init__.py](v2/risk/__init__.py)
- [v2/risk/manager.py](v2/risk/manager.py)
- [v2/signals/__init__.py](v2/signals/__init__.py)
- [v2/signals/base.py](v2/signals/base.py)
- [v2/signals/pead.py](v2/signals/pead.py)
- [v2/signals/test_signals.py](v2/signals/test_signals.py)
- [v2/validation/__init__.py](v2/validation/__init__.py)

</details>



The **v2 Quantitative Pipeline** represents a clean-room rebuild of the AI Hedge Fund's core logic, shifting from LLM-driven personality agents to a principled, production-grade quantitative trading stack [v2/__init__.py:1-7](). This module implements a structured workflow covering data ingestion, feature engineering, signal generation, portfolio optimization, risk management, and execution simulation [v2/__init__.py:4-6]().

## Overview and Purpose

While v1 focuses on multi-agent orchestration and qualitative analysis, v2 is designed for rigorous quantitative research. It introduces advanced financial engineering concepts such as:
*   **Combinatorial Purged Cross-Validation (CPCV)** for robust model validation.
*   **Event Studies** to quantify market reactions to discrete news [v2/event_study/engine.py:1-24]().
*   **Alpha Models** that separate forecast generation from execution mechanics [v2/signals/base.py:1-16]().
*   **Portfolio Optimization** using eigenvalue cleaning and Black-Litterman models [v2/portfolio/optimizer.py:1-5]().

### System Entity Map: Pipeline Orchestration
The following diagram bridges the high-level pipeline stages with the specific code modules responsible for their execution.

**Pipeline Component Mapping**
```mermaid
graph TD
    subgraph "Data & Features"
        [v2/data] -->|"Raw Data"| [v2/features]
        [v2/features] -->|"Feature Matrix"| [v2/signals]
    end

    subgraph "Strategy Logic"
        [v2/signals] -->|"Alpha Signals"| [v2/portfolio]
        [v2/portfolio] -->|"Target Weights"| [v2/risk]
    end

    subgraph "Execution & Validation"
        [v2/risk] -->|"Risk-Adjusted Orders"| EXEC["v2/pipeline/execution.py"]
        EXEC -->|"Trade Log"| [v2/backtesting]
        [v2/backtesting] -->|"Performance Metrics"| [v2/validation]
    end
```
Sources: [v2/__init__.py:1-7](), [v2/pipeline/__init__.py:1-1](), [v2/backtesting/__init__.py:1-2]()

---

## Data and Feature Engineering

The pipeline begins with the `v2/data` and `v2/features` modules, which handle the transition from raw API data to predictive signals.

### Data Ingestion (`v2/data`)
The data pipeline fetches prices, filings, and financial metrics via the `FDClient` [v2/data/client.py:36-57](). It uses Pydantic models to ensure type safety for API responses like `Price`, `FinancialMetrics`, and `Earnings` [v2/data/models.py:19-221]().
*   **Price Data:** Fetches OHLCV bars via `get_prices` [v2/data/client.py:76-92]().
*   **Fundamental Data:** Retrieves metrics (TTM/Quarterly) and earnings history [v2/data/client.py:98-120](), [v2/data/client.py:182-197]().
*   **Alternative Data:** Includes news sentiment sources and `InsiderTrade` records [v2/data/client.py:126-156]().

### Feature Engineering (`v2/features`)
The feature module transforms raw data into predictive inputs. Key focus areas include:
*   **Earnings Surprise:** Quantifying the delta between reported and expected KPIs [v2/data/models.py:178-190]().
*   **Technical Indicators:** Shared numeric helpers for RSI and sigmoid normalization [v2/signals/base.py:65-105]().
*   **Feature Selection:** Utilizing Mean Decrease Accuracy (MDA) and Single Feature Importance (SFI) to rank predictors [v2/features/__init__.py:4-4]().

Sources: [v2/data/client.py:36-197](), [v2/data/models.py:1-221](), [v2/signals/base.py:65-105]()

---

## Strategy and Optimization

Once features are generated, the pipeline moves into signal generation and portfolio construction.

### Signal Generation (`v2/signals`)
The pipeline uses an abstract framework for alpha generation via the `AlphaModel` interface [v2/signals/base.py:29-52](). A concrete implementation is the `PEADModel` (Post-Earnings Announcement Drift), which generates views based on earnings surprises [v2/signals/pead.py:1-20]().
*   **QuantModel:** Base class for pure-math signals (no LLM) housing shared numeric helpers [v2/signals/base.py:54-63]().
*   **Signal Output:** Produces a `Signal` containing ticker, direction (conviction in [-1, +1]), and reasoning [v2/signals/base.py:44-49]().

### Portfolio Optimization (`v2/portfolio`)
The `v2/portfolio/optimizer.py` module handles capital allocation:
*   **Eigenvalue Cleaning:** Implementing Marchenko-Pastur denoising for covariance matrices [v2/portfolio/optimizer.py:3-3]().
*   **Mean-Variance Optimization (MVO):** Standard quadratic programming for efficient frontiers [v2/portfolio/optimizer.py:3-3]().
*   **Black-Litterman:** Combining market equilibrium with signal-based "views" [v2/portfolio/optimizer.py:4-4]().

Sources: [v2/signals/base.py:1-106](), [v2/signals/pead.py:1-20](), [v2/portfolio/optimizer.py:1-5]()

---

## Risk Management and Execution

### Risk Management (`v2/risk`)
The `RiskManager` implements protection layers:
*   **Volatility Sizing:** Adjusting position sizes based on volatility [v2/risk/manager.py:3-3]().
*   **Exposure Caps:** Limiting sector concentration [v2/risk/manager.py:4-4]().
*   **Tail Risk:** Monitoring VaR (Value at Risk) [v2/risk/manager.py:4-4]().

### Execution Simulation (`v2/pipeline/execution.py`)
This module simulates market interaction:
*   **Almgren-Chriss Model:** Simulating optimal execution trajectories [v2/pipeline/execution.py:3-3]().
*   **Fill Probability:** Modeling the likelihood of limit orders being hit [v2/pipeline/execution.py:3-3]().

Sources: [v2/risk/manager.py:1-6](), [v2/pipeline/execution.py:1-5]()

---

## Backtesting and Validation

### Backtesting Engine (`v2/backtesting/engine.py`)
The `BacktestEngine` simulates trading an `AlphaModel` over a date grid [v2/backtesting/engine.py:41-51]().
*   **Simulation Loop:** The `run_alpha` method walks the trading-day grid, querying the model for views and opening positions when conviction clears a `threshold` [v2/backtesting/engine.py:53-78]().
*   **Position Mechanics:** Handles fixed holding periods and equal-dollar sizing [v2/backtesting/engine.py:161-196]().
*   **Performance Metrics:** Computes Sharpe Ratio, Max Drawdown, and Win Rate [v2/backtesting/models.py:27-40]().

### Event Study Framework (`v2/event_study`)
Used to quantify market reactions to discrete events, specifically earnings announcements [v2/event_study/engine.py:1-24]().
*   **CAR Calculation:** Computes Cumulative Abnormal Returns (CAR) around events [v2/event_study/engine.py:12-14]().
*   **Market Model:** Fits a market model on an estimation window (e.g., [-250, -11]) to isolate abnormal returns [v2/event_study/engine.py:55-58]().

### Code Entity Flow: Signal to Metrics
```mermaid
sequenceDiagram
    participant S as AlphaModel
    participant E as BacktestEngine
    participant D as FDClient
    participant M as PerformanceMetrics

    E->>D: get_prices(ticker, start, end)
    D-->>E: Price[]
    loop Every Trading Day
        E->>S: predict(ticker, date, fd_client)
        S-->>E: Signal(value, reasoning)
        alt conviction > threshold
            E->>E: _build_trade()
        end
    end
    E->>E: _compute_metrics()
    E-->>M: BacktestResult(metrics, equity_curve)
```
Sources: [v2/backtesting/engine.py:53-92](), [v2/backtesting/models.py:10-48](), [v2/signals/base.py:29-52]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [app/frontend/src/components/settings/api-keys.tsx](app/frontend/src/components/settings/api-keys.tsx)
- [app/frontend/src/components/ui/table.tsx](app/frontend/src/components/ui/table.tsx)
- [app/frontend/src/data/agents.ts](app/frontend/src/data/agents.ts)
- [app/frontend/src/data/models.ts](app/frontend/src/data/models.ts)
- [app/frontend/src/data/multi-node-mappings.ts](app/frontend/src/data/multi-node-mappings.ts)
- [app/frontend/src/data/node-mappings.ts](app/frontend/src/data/node-mappings.ts)
- [app/frontend/src/data/sidebar-components.ts](app/frontend/src/data/sidebar-components.ts)
- [app/frontend/src/edges/index.ts](app/frontend/src/edges/index.ts)
- [app/frontend/src/nodes/components/portfolio-manager-node.tsx](app/frontend/src/nodes/components/portfolio-manager-node.tsx)
- [app/frontend/src/nodes/index.ts](app/frontend/src/nodes/index.ts)
- [app/frontend/src/nodes/types.ts](app/frontend/src/nodes/types.ts)
- [src/agents/fundamentals.py](src/agents/fundamentals.py)
- [src/agents/mohnish_pabrai.py](src/agents/mohnish_pabrai.py)
- [src/agents/nassim_taleb.py](src/agents/nassim_taleb.py)
- [src/agents/news_sentiment.py](src/agents/news_sentiment.py)
- [src/agents/portfolio_manager.py](src/agents/portfolio_manager.py)
- [src/agents/risk_manager.py](src/agents/risk_manager.py)
- [src/agents/sentiment.py](src/agents/sentiment.py)
- [src/agents/technicals.py](src/agents/technicals.py)
- [src/agents/valuation.py](src/agents/valuation.py)
- [src/backtester.py](src/backtester.py)
- [src/data/cache.py](src/data/cache.py)
- [src/data/models.py](src/data/models.py)
- [src/graph/state.py](src/graph/state.py)
- [src/llm/api_models.json](src/llm/api_models.json)
- [src/llm/models.py](src/llm/models.py)
- [src/main.py](src/main.py)
- [src/tools/api.py](src/tools/api.py)
- [src/utils/analysts.py](src/utils/analysts.py)
- [src/utils/llm.py](src/utils/llm.py)
- [src/utils/visualize.py](src/utils/visualize.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/test_api_rate_limiting.py](tests/test_api_rate_limiting.py)
- [v2/backtesting/__init__.py](v2/backtesting/__init__.py)
- [v2/backtesting/__main__.py](v2/backtesting/__main__.py)
- [v2/backtesting/engine.py](v2/backtesting/engine.py)
- [v2/backtesting/models.py](v2/backtesting/models.py)
- [v2/backtesting/test_backtest.py](v2/backtesting/test_backtest.py)
- [v2/models.py](v2/models.py)
- [v2/signals/__init__.py](v2/signals/__init__.py)
- [v2/signals/test_signals.py](v2/signals/test_signals.py)

</details>



This glossary provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the AI Hedge Fund platform. It serves as a reference for onboarding engineers to understand the mapping between financial theory and the multi-agent implementation.

## Core System Terms

### AgentState
The shared data structure passed between nodes in the LangGraph workflow. It acts as the "blackboard" for the multi-agent system, containing messages, market data, and analyst signals.
*   **Implementation**: Defined as a `TypedDict` in `src/graph/state.py`.
*   **Key Fields**: `messages`, `data` (tickers, portfolio, analyst_signals, current_prices), and `metadata` (model configurations and reasoning flags).
*   **Sources**: [src/graph/state.py:1-20](), [src/main.py:10-10](), [src/agents/portfolio_manager.py:66-68]()

### Analyst Configuration (ANALYST_CONFIG)
A central registry that defines every available agent in the system, including their display names, investing philosophies, and the Python functions that implement their logic.
*   **Implementation**: A dictionary in `src/utils/analysts.py`.
*   **Usage**: Used by the backend to dynamically build the `StateGraph` via `get_analyst_nodes()` and by the frontend to populate the "Analysts" sidebar.
*   **Sources**: [src/utils/analysts.py:25-152](), [src/main.py:106-115](), [app/frontend/src/data/sidebar-components.ts:45-52]()

### BacktestEngine
The simulation core responsible for iterating through historical dates, fetching point-in-time data, and executing the multi-agent workflow for each step.
*   **Implementation**: `src/backtesting/engine.py` (and the v2 variant in `v2/backtesting/engine.py`).
*   **Metrics**: Calculates `PerformanceMetrics` such as Sharpe Ratio, Sortino Ratio, and Maximum Drawdown.
*   **Sources**: [src/backtester.py:6-7](), [src/backtester.py:53-63]()

## Financial & Agent Jargon

### Signals
The output generated by an Analyst Agent for a specific ticker. 
*   **Structure**: Typically contains a `signal` ("bullish", "bearish", or "neutral"), a `confidence` score (0-100), and a `reasoning` object.
*   **Sources**: [src/agents/sentiment.py:112-117](), [src/agents/valuation.py:163-165](), [src/agents/portfolio_manager.py:56-64]()

### Valuation Methodologies
The system implements several specific valuation models used primarily by the `valuation_analyst_agent` and various investor-persona agents:
*   **DCF (Discounted Cash Flow)**: Calculates intrinsic value based on projected future free cash flows discounted by WACC (Weighted Average Cost of Capital). [src/agents/valuation.py:111-124]()
*   **Owner Earnings**: A Buffett-style valuation using Net Income + Depreciation - CapEx - Change in Working Capital. [src/agents/valuation.py:84-90]()
*   **EV/EBITDA**: A relative valuation metric comparing Enterprise Value to earnings before interest, taxes, depreciation, and amortization. [src/agents/valuation.py:126-126]()
*   **Residual Income Model (RIM)**: Values a company based on the sum of its book value and the present value of expected future residual income. [src/agents/valuation.py:129-134]()

### Risk Management (Position Limits)
The `risk_management_agent` calculates the maximum dollar amount (and subsequently the number of shares) allowed for any single position to ensure portfolio diversification and volatility control.
*   **Code Pointer**: `remaining_position_limit` calculated in `risk_manager.py` and consumed by the `portfolio_manager`.
*   **Sources**: [src/agents/portfolio_manager.py:46-52](), [src/agents/risk_manager.py:1-20]()

## Technical & Infrastructure Terms

### SSE (Server-Sent Events)
The protocol used to stream real-time updates from the LangGraph execution to the React frontend.
*   **Usage**: Tracks agent progress and final decisions without polling, implemented via the `progress` utility.
*   **Sources**: [src/utils/progress.py:1-20](), [src/agents/portfolio_manager.py:37-37](), [app/frontend/src/data/node-mappings.ts:52-52]()

### NodeShell / AgentNode
The frontend visual representation of a backend agent.
*   **Implementation**: React components using `React Flow`. The `id` is generated by appending a 6-character unique suffix to the agent key to allow multiple instances of the same agent type.
*   **Sources**: [app/frontend/src/data/node-mappings.ts:13-21](), [app/frontend/src/data/node-mappings.ts:93-107]()

## Architecture Diagrams

### Natural Language Space to Code Entity Space: Trading Logic
This diagram bridges the gap between high-level trading concepts and the specific Python functions and classes that implement them.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        ["Intrinsic Value Analysis"]
        ["Market Sentiment"]
        ["Risk Constraints"]
        ["Trade Execution"]
    end

    subgraph "Code Entity Space (Backend)"
        ["valuation_analyst_agent()"]
        ["sentiment_analyst_agent()"]
        ["risk_management_agent()"]
        ["portfolio_management_agent()"]
        ["AgentState (TypedDict)"]
    end

    ["Intrinsic Value Analysis"] --> ["valuation_analyst_agent()"]
    ["Market Sentiment"] --> ["sentiment_analyst_agent()"]
    ["Risk Constraints"] --> ["risk_management_agent()"]
    ["Trade Execution"] --> ["portfolio_management_agent()"]

    ["valuation_analyst_agent()"] -- "writes to" --> ["AgentState (TypedDict)"]
    ["sentiment_analyst_agent()"] -- "writes to" --> ["AgentState (TypedDict)"]
    ["risk_management_agent()"] -- "writes to" --> ["AgentState (TypedDict)"]
    ["AgentState (TypedDict)"] -- "read by" --> ["portfolio_management_agent()"]
```
**Sources**: [src/agents/valuation.py:21-21](), [src/agents/sentiment.py:12-12](), [src/agents/risk_manager.py:1-10](), [src/agents/portfolio_manager.py:25-25](), [src/graph/state.py:1-20]()

### System Component Mapping: Frontend to Backend
This diagram maps UI components to their corresponding backend routes and data structures.

```mermaid
graph LR
    subgraph "Frontend (React/TypeScript)"
        ["Sidebar (getComponentGroups)"]
        ["React Flow Canvas"]
        ["AgentNode (agent.key)"]
    end

    subgraph "Backend (FastAPI/LangGraph)"
        ["/hedge-fund/run"]
        ["ANALYST_CONFIG"]
        ["create_workflow()"]
    end

    ["Sidebar (getComponentGroups)"] -- "fetches from" --> ["ANALYST_CONFIG"]
    ["React Flow Canvas"] -- "serializes to JSON" --> ["/hedge-fund/run"]
    ["/hedge-fund/run"] -- "triggers" --> ["create_workflow()"]
    ["AgentNode (agent.key)"] -- "maps to" --> ["ANALYST_CONFIG"]
```
**Sources**: [app/frontend/src/data/sidebar-components.ts:31-74](), [app/frontend/src/data/node-mappings.ts:85-116](), [src/main.py:100-130](), [src/utils/analysts.py:25-33]()

## Domain Concept Reference Table

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Ticker** | A unique series of letters representing a particular stock. | `tickers: list[str]` in [src/main.py:47-47]() |
| **Margin Requirement** | The percentage of a position that must be covered by the investor's own cash. | `margin_requirement` in [src/agents/portfolio_manager.py:106-106]() |
| **Scuttlebutt** | A qualitative research method involving talking to competitors, employees, and customers. | `phil_fisher_agent` in [src/utils/analysts.py:98-105]() |
| **Black Swan** | An unpredictable event that is beyond what is normally expected and has potentially severe consequences. | `nassim_taleb_agent` in [src/utils/analysts.py:82-89]() |
| **JSON Mode** | A model capability to ensure the LLM outputs valid JSON. | `LLMModel.has_json_mode()` in [src/llm/models.py:51-61]() |
| **TTM** | Trailing Twelve Months; used for financial metrics. | `period="ttm"` in [src/tools/api.py:102-102]() |
| **WACC** | Weighted Average Cost of Capital; used for discounting cash flows. | `calculate_wacc()` in [src/agents/valuation.py:96-102]() |
| **Growth Analyst** | Agent analyzing growth trends, historical financial metrics, and insider trades. | `growth_analyst_agent` in [src/utils/analysts.py:146-152]() |

**Sources**: [src/main.py:47-47](), [src/agents/portfolio_manager.py:106-106](), [src/utils/analysts.py:82-152](), [src/llm/models.py:51-61](), [src/tools/api.py:102-102](), [src/agents/valuation.py:96-102]()