<!-- source: DeepWiki mcp.deepwiki.com · repo The-Swarm-Corporation/AutoHedge · page 2 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [example.py](example.py)

</details>



This document provides an overview of the initial setup and first steps for using AutoHedge. It covers the high-level requirements, installation process, configuration, and a basic usage workflow to help you run your first trading analysis.

For detailed installation instructions, see [Installation](#2.1). For environment configuration details, see [Configuration and Environment Setup](#2.3). For a complete walkthrough example, see [Quick Start Tutorial](#2.2).

---

## Purpose and Scope

AutoHedge can be used in two primary modes:
1. **Python Library** - Direct import and usage in Python scripts
2. **REST API Server** - HTTP-based service with authentication

This guide focuses on getting started with the Python library mode. For API server usage, see [REST API Server](#4.2).

---

## Prerequisites Overview

Before installing AutoHedge, ensure you have:

| Requirement | Details |
|-------------|---------|
| **Python Version** | 3.8 or higher |
| **API Keys** | OpenAI API key (for LLM-powered agents) |
| **Package Manager** | pip or Poetry |
| **Dependencies** | swarms, tickr-agent, pydantic, loguru |

The complete dependency tree is defined in [pyproject.toml]() and [requirements.txt](). See [Dependencies and Build System](#8.2) for detailed dependency information.

**Sources:** [README.md:28-33](), [README.md:43-48]()

---

## Installation and Configuration Workflow

The following diagram shows the complete setup process from installation to first run:

### Setup Process Flow

```mermaid
flowchart TD
    Start["Start Setup"] --> Install["pip install -U autohedge"]
    Install --> EnvCheck["Create .env file"]
    EnvCheck --> SetKeys["Set OPENAI_API_KEY<br/>Set WORKSPACE_DIR"]
    SetKeys --> Import["from autohedge import AutoHedge"]
    Import --> Init["AutoHedge class initialization"]
    Init --> Ready["Ready to Run"]
    
    Install -.->|"Installs dependencies"| Deps["swarms<br/>tickr-agent<br/>pydantic<br/>loguru"]
    SetKeys -.->|"Loaded by"| DotEnv["load_dotenv()"]
    Init -.->|"Creates"| Agents["TradingDirector<br/>QuantAnalyst<br/>RiskManager<br/>ExecutionAgent"]
    
    Ready --> FirstRun["trading_system.run()"]
```

**Sources:** [README.md:37-41](), [README.md:43-48](), [example.py:1-4]()

---

## Basic Installation

Install AutoHedge via pip:

```bash
pip install -U autohedge
```

This command installs the `autohedge` package and all required dependencies including the Swarms framework and TickrAgent for market data.

For detailed installation instructions including Poetry-based installation and development setup, see [Installation](#2.1).

**Sources:** [README.md:39-41]()

---

## Environment Configuration

AutoHedge requires two environment variables:

```bash
OPENAI_API_KEY="your-openai-api-key"
WORKSPACE_DIR="agent_workspace"
```

These variables should be set in a `.env` file in your project directory. The `load_dotenv()` function from the `python-dotenv` package loads these variables at runtime.

| Variable | Purpose | Default |
|----------|---------|---------|
| `OPENAI_API_KEY` | Authentication for OpenAI API (required by Swarms agents) | None (required) |
| `WORKSPACE_DIR` | Directory for agent logs and outputs | "agent_workspace" |

For comprehensive configuration options and additional environment variables, see [Configuration and Environment Setup](#2.3).

**Sources:** [README.md:45-48](), [example.py:1-4]()

---

## First Usage Example

The following diagram maps the code in [example.py]() to the actual system components:

### Example Code Flow (example.py)

```mermaid
flowchart TB
    subgraph "example.py User Code"
        L1["load_dotenv()"]
        L2["from autohedge.main import AutoHedge"]
        L8["stocks = ['NVDA', 'TSLA', 'MSFT', 'GOOG']"]
        L11["AutoHedge(name, description, stocks)"]
        L18["task = '...$500M allocation...'"]
        L21["trading_system.run(task=task)"]
    end
    
    subgraph "AutoHedge Package"
        MainModule["autohedge/main.py"]
        MainModule --> AutoHedgeClass["AutoHedge class"]
        AutoHedgeClass --> RunMethod["run(task, stocks=None)"]
    end
    
    subgraph "Agent Pipeline - Internal"
        RunMethod --> DirectorGen["TradingDirector.generate_thesis()"]
        DirectorGen --> QuantAnalyze["QuantAnalyst.analyze()"]
        QuantAnalyze --> RiskAssess["RiskManager.assess_risk()"]
        RiskAssess --> ExecOrder["ExecutionAgent.generate_order()"]
        ExecOrder --> FinalDecision["TradingDirector final decision"]
    end
    
    subgraph "Output"
        FinalDecision --> OutputModel["AutoHedgeOutput pydantic model"]
        OutputModel --> JSONFile["JSON file in output_dir"]
        OutputModel --> ConvLog["Conversation log"]
    end
    
    L1 --> EnvFile[".env file"]
    L2 --> MainModule
    L8 --> L11
    L11 --> AutoHedgeClass
    L18 --> L21
    L21 --> RunMethod
```

**Sources:** [example.py:1-22]()

---

## Minimal Working Example

Here is the minimal code required to run a trading analysis:

```python
from dotenv import load_dotenv
from autohedge.main import AutoHedge

load_dotenv()

# Initialize with stock symbols
trading_system = AutoHedge(stocks=["NVDA"])

# Define analysis task
task = "Analyze NVIDIA for a $50,000 allocation"

# Run analysis and get structured output
result = trading_system.run(task=task)
print(result)
```

The `AutoHedge` class constructor accepts the following parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `stocks` | `List[str]` | Yes | List of stock ticker symbols to analyze |
| `name` | `str` | No | Name for the trading strategy (default: "AutoHedge Trading System") |
| `description` | `str` | No | Description of the strategy (default: generated) |
| `output_dir` | `str` | No | Directory for output files (default: "auto_hedge_outputs") |

The `run()` method executes the multi-agent trading pipeline and returns an `AutoHedgeOutput` object. See [Data Models and Output Format](#3.7) for details on the output structure.

**Sources:** [README.md:52-67](), [example.py:1-22]()

---

## Understanding the Basic Workflow

The following diagram shows what happens when you call `trading_system.run()`:

### Multi-Agent Execution Flow

```mermaid
sequenceDiagram
    participant User as "User Script (example.py)"
    participant AH as "AutoHedge.run()"
    participant Dir as "TradingDirector"
    participant Tickr as "TickrAgent"
    participant Quant as "QuantAnalyst"
    participant Risk as "RiskManager"
    participant Exec as "ExecutionAgent"
    participant Conv as "Conversation object"
    
    User->>AH: run(task, stocks)
    AH->>AH: for stock in stocks
    AH->>Dir: generate_thesis(task, stock)
    Dir->>Tickr: fetch_financial_data(stock)
    Tickr-->>Dir: market data JSON
    Dir->>Dir: LLM analysis with market data
    Dir-->>Conv: log thesis
    Dir-->>AH: thesis string
    
    AH->>Quant: analyze(stock, thesis)
    Quant->>Quant: LLM technical analysis
    Quant-->>Conv: log analysis
    Quant-->>AH: quant_analysis string
    
    AH->>Risk: assess_risk(stock, thesis, analysis)
    Risk->>Risk: LLM risk assessment
    Risk-->>Conv: log assessment
    Risk-->>AH: risk_assessment string
    
    AH->>Exec: generate_order(stock, thesis, risk)
    Exec->>Exec: LLM order generation
    Exec-->>Conv: log order
    Exec-->>AH: order dict
    
    AH->>Dir: final decision (thesis, analysis, risk, order)
    Dir->>Dir: LLM execute/reject decision
    Dir-->>Conv: log decision
    Dir-->>AH: final_decision string
    
    AH->>AH: create AutoHedgeOutput model
    AH->>AH: save to JSON file
    AH-->>User: AutoHedgeOutput object
```

Each agent in this pipeline:
1. Receives context from previous agents
2. Performs LLM-powered analysis using the Swarms framework
3. Logs its output to the shared `Conversation` object
4. Returns structured output to the next stage

**Sources:** [README.md:74-103]()

---

## Output Structure

The `run()` method returns an `AutoHedgeOutput` Pydantic model with the following structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique identifier (UUID) |
| `name` | `Optional[str]` | Strategy name |
| `description` | `Optional[str]` | Strategy description |
| `stocks` | `Optional[List[str]]` | List of analyzed stocks |
| `task` | `Optional[str]` | The analysis task |
| `thesis` | `Optional[str]` | Trading thesis from TradingDirector |
| `risk_assessment` | `Optional[str]` | Risk analysis from RiskManager |
| `order` | `Optional[Dict]` | Order details from ExecutionAgent |
| `timestamp` | `str` | ISO format timestamp |
| `current_stock` | `str` | Stock symbol being analyzed |

Additionally, a detailed conversation log is saved containing all agent interactions. See [Data Models and Output Format](#3.7) for complete details.

**Sources:** [README.md:108-120]()

---

## File Locations and Logging

When you run AutoHedge, it creates several output files:

### Output Directory Structure

```mermaid
flowchart LR
    subgraph "Working Directory"
        Script["example.py"]
        Env[".env"]
    end
    
    subgraph "Generated Files"
        WorkspaceDir["agent_workspace/<br/>(from WORKSPACE_DIR)"]
        OutputDir["auto_hedge_outputs/<br/>(or custom output_dir)"]
        
        WorkspaceDir --> Logs["trading_system_*.log<br/>(500MB rotation)"]
        OutputDir --> JSON["result_*.json<br/>(AutoHedgeOutput)"]
        OutputDir --> ConvJSON["conversation_*.json<br/>(agent logs)"]
    end
    
    Script -.->|"creates if not exists"| WorkspaceDir
    Script -.->|"creates if not exists"| OutputDir
```

The logging system uses `loguru` with the following configuration:
- Log file naming: `trading_system_{time}.log`
- Rotation: 500 MB per file
- Retention: 10 days
- Format: `{time:YYYY-MM-DD at HH:mm:ss} | {level} | {message}`

**Sources:** [README.md:140-148]()

---

## Next Steps

After completing your first run, explore:

1. **[Quick Start Tutorial](#2.2)** - Complete walkthrough with detailed explanations
2. **[Core Trading System](#3)** - Understanding the multi-agent architecture
3. **[Python Library Usage](#4.1)** - Advanced usage patterns and API reference
4. **[REST API Server](#4.2)** - Deploying AutoHedge as a production service

For production deployments, see:
- **[API Authentication and User Management](#4.3)** - Setting up multi-user access
- **[Logging and Monitoring](#5.3)** - Production logging strategies

**Sources:** [README.md:150-168]()

---

