# Page: Home

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)
- [example.py](example.py)

</details>



This document provides an overview of AutoHedge, an autonomous trading system that uses multi-agent AI to analyze markets, assess risks, and generate trade recommendations. This page introduces the system architecture, core components, and access patterns.

For detailed installation instructions, see [Installation](#2.1). For usage examples, see [Quick Start Tutorial](#2.2). For REST API documentation, see [REST API Server](#4.2).

## What is AutoHedge

AutoHedge is a Python-based autonomous trading system built on a multi-agent architecture. The system orchestrates specialized AI agents to perform market analysis, quantitative evaluation, risk assessment, and order generation. Each agent is implemented as a `swarms.Agent` instance with domain-specific system prompts and uses large language models for reasoning.

The core trading logic is implemented in the `AutoHedge` class [autohedge/main.py:422-583](), which coordinates a sequential pipeline of four specialized agents to process trading decisions for multiple stock tickers.

Sources: [autohedge/main.py:1-583](), [README.md:1-510]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "Client Layer"
        PyLib["Python Library<br/>example.py"]
        APIClient["REST API Client<br/>api_tests.py"]
    end
    
    subgraph "Core Package: autohedge"
        Init["__init__.py<br/>Package Exports"]
        AutoHedge["AutoHedge Class<br/>main.py:422-583"]
        
        Init --> AutoHedge
    end
    
    subgraph "Multi-Agent Pipeline"
        TradingDirector["TradingDirector<br/>main.py:242-354<br/>DIRECTOR_PROMPT"]
        QuantAnalyst["QuantAnalyst<br/>main.py:356-420<br/>QUANT_PROMPT"]
        RiskManager["RiskManager<br/>main.py:159-188<br/>RISK_PROMPT"]
        ExecutionAgent["ExecutionAgent<br/>main.py:210-240<br/>EXECUTION_PROMPT"]
        
        TradingDirector --> QuantAnalyst
        QuantAnalyst --> RiskManager
        RiskManager --> ExecutionAgent
    end
    
    subgraph "External Dependencies"
        Swarms["swarms.Agent<br/>Agent Orchestration"]
        TickrAgent["tickr_agent.main.TickrAgent<br/>Market Data"]
        OpenAI["OpenAI API<br/>LLM Backend"]
    end
    
    subgraph "Output Layer"
        Conversation["swarms.Conversation<br/>Message Log"]
        AutoHedgeOutput["AutoHedgeOutput<br/>main.py:102-110"]
        AutoHedgeOutputMain["AutoHedgeOutputMain<br/>main.py:112-120"]
    end
    
    PyLib -->|"from autohedge import AutoHedge"| Init
    APIClient -->|"HTTP POST /trades"| Init
    
    AutoHedge --> TradingDirector
    AutoHedge --> QuantAnalyst
    AutoHedge --> RiskManager
    AutoHedge --> ExecutionAgent
    AutoHedge --> Conversation
    
    TradingDirector --> TickrAgent
    TradingDirector --> Swarms
    QuantAnalyst --> Swarms
    RiskManager --> Swarms
    ExecutionAgent --> Swarms
    
    Swarms --> OpenAI
    
    AutoHedge --> AutoHedgeOutput
    AutoHedge --> AutoHedgeOutputMain
```

**System Architecture: Code Entity Mapping**

This diagram maps the AutoHedge system architecture to specific code entities. The `AutoHedge` class instantiates four agent classes (`TradingDirector`, `QuantAnalyst`, `RiskManager`, `ExecutionAgent`) which each wrap a `swarms.Agent` configured with specialized prompts. All agents use the Swarms framework for orchestration and communicate through a shared `Conversation` object.

Sources: [autohedge/main.py:422-583](), [example.py:1-22]()

## Core Capabilities

| Capability | Implementation | File Reference |
|------------|---------------|----------------|
| **Market Analysis** | `TradingDirector.generate_thesis()` fetches market data via `TickrAgent` and generates trading theses | [autohedge/main.py:276-321]() |
| **Technical Analysis** | `QuantAnalyst.analyze()` performs technical indicator evaluation and statistical pattern analysis | [autohedge/main.py:380-420]() |
| **Risk Assessment** | `RiskManager.assess_risk()` calculates position sizing, drawdown limits, and risk exposure | [autohedge/main.py:171-188]() |
| **Order Generation** | `ExecutionAgent.generate_order()` produces structured order parameters with entry/exit levels | [autohedge/main.py:222-240]() |
| **Sequential Processing** | `AutoHedge.run()` orchestrates the pipeline for multiple stocks | [autohedge/main.py:477-583]() |
| **Conversation Logging** | `swarms.Conversation` tracks all agent interactions with timestamps | [autohedge/main.py:475]() |

Sources: [autohedge/main.py:422-583](), [README.md:14-26]()

## Multi-Agent Processing Pipeline

```mermaid
sequenceDiagram
    participant Client as "Client<br/>(example.py)"
    participant AH as "AutoHedge<br/>main.py:422"
    participant TD as "TradingDirector<br/>main.py:242"
    participant TA as "TickrAgent"
    participant QA as "QuantAnalyst<br/>main.py:356"
    participant RM as "RiskManager<br/>main.py:159"
    participant EA as "ExecutionAgent<br/>main.py:210"
    participant Conv as "Conversation<br/>swarms"
    
    Client->>AH: "run(task, stocks=['NVDA'])"
    activate AH
    
    AH->>Conv: "add(role='user', content=task)"
    
    loop "For each stock in stocks"
        AH->>TD: "generate_thesis(task, stock)"
        activate TD
        TD->>TA: "run(market analysis query)"
        TA-->>TD: "market_data"
        TD->>TD: "director_agent.run(prompt)"
        TD-->>AH: "thesis, market_data"
        deactivate TD
        
        AH->>Conv: "add_message(Director, thesis)"
        
        AH->>QA: "analyze(stock, thesis)"
        activate QA
        QA->>QA: "quant_agent.run(prompt)"
        QA-->>AH: "analysis"
        deactivate QA
        
        AH->>Conv: "add(Quant, analysis)"
        
        AH->>RM: "assess_risk(stock, thesis, analysis)"
        activate RM
        RM->>RM: "risk_agent.run(prompt)"
        RM-->>AH: "risk_assessment"
        deactivate RM
        
        AH->>Conv: "add(Risk, risk_assessment)"
        
        AH->>EA: "generate_order(stock, thesis, risk_assessment)"
        activate EA
        EA->>EA: "execution_agent.run(prompt)"
        EA-->>AH: "order"
        deactivate EA
        
        AH->>Conv: "add(Execution, order)"
        
        AH->>TD: "make_decision(order, thesis)"
        activate TD
        TD->>TD: "director_agent.run(decision prompt)"
        TD-->>AH: "decision"
        deactivate TD
        
        AH->>Conv: "add(Director, decision)"
    end
    
    AH->>Conv: "return_messages_as_list()"
    Conv-->>AH: "conversation_messages"
    AH-->>Client: "conversation_messages"
    deactivate AH
```

**Trading Cycle Sequence: Method-Level Flow**

This diagram shows the exact method calls and data flow during a trading cycle. The `AutoHedge.run()` method [autohedge/main.py:477-583]() processes each stock sequentially, invoking agent methods and logging all interactions to a `Conversation` object. The final output format is controlled by the `output_type` parameter [autohedge/main.py:571-578]().

Sources: [autohedge/main.py:477-583](), [autohedge/main.py:242-354](), [autohedge/main.py:356-420](), [autohedge/main.py:159-188](), [autohedge/main.py:210-240]()

## Access Patterns

AutoHedge supports two primary access patterns:

### Python Library Usage

Direct instantiation of the `AutoHedge` class for programmatic use:

```python
from autohedge.main import AutoHedge

trading_system = AutoHedge(
    stocks=["NVDA", "TSLA"],
    name="my-fund",
    description="AI Trading Strategy",
    output_dir="outputs"
)

result = trading_system.run(task="Analyze stocks for $500M allocation")
```

The `AutoHedge` constructor [autohedge/main.py:435-476]() accepts configuration parameters including `stocks` (list of tickers), `name`, `description`, `output_dir` (directory for file output), `output_type` (format: "list", "dict", or "str"), and `output_file_path`.

For complete usage examples, see [Python Library Usage](#4.1).

Sources: [example.py:7-21](), [autohedge/main.py:435-476]()

### REST API Access

The FastAPI server wraps the `AutoHedge` class with authentication and user management. See [REST API Server](#4.2) for details on endpoints, authentication with `X-API-Key` headers, and request/response schemas.

Sources: [README.md:325-479]()

## Key Components

### Agent Classes

| Class | Location | System Prompt | Model | Purpose |
|-------|----------|---------------|-------|---------|
| `TradingDirector` | [autohedge/main.py:242-354]() | `DIRECTOR_PROMPT` [autohedge/main.py:13-28]() | `groq/deepseek-r1-distill-llama-70b` | Thesis generation, strategy coordination |
| `QuantAnalyst` | [autohedge/main.py:356-420]() | `QUANT_PROMPT` [autohedge/main.py:32-45]() | `groq/deepseek-r1-distill-llama-70b` | Technical indicators, statistical analysis |
| `RiskManager` | [autohedge/main.py:159-188]() | `RISK_PROMPT` [autohedge/main.py:123-156]() | `groq/deepseek-r1-distill-llama-70b` | Position sizing, drawdown calculation |
| `ExecutionAgent` | [autohedge/main.py:210-240]() | `EXECUTION_PROMPT` [autohedge/main.py:191-207]() | `groq/deepseek-r1-distill-llama-70b` | Order parameter generation |

Each agent class wraps a `swarms.Agent` instance [autohedge/main.py:8]() configured with specialized prompts. All agents use `max_loops=1`, `verbose=True`, and `context_length=16000`.

Sources: [autohedge/main.py:13-420]()

### Data Models

```mermaid
classDiagram
    class AutoHedge {
        +str name
        +str description
        +List~str~ stocks
        +Path output_dir
        +str strategy
        +str output_type
        +str output_file_path
        +TradingDirector director
        +QuantAnalyst quant
        +RiskManager risk
        +ExecutionAgent execution
        +AutoHedgeOutputMain logs
        +Conversation conversation
        +run(task) List~Dict~
    }
    
    class AutoHedgeOutput {
        +str id
        +str thesis
        +str risk_assessment
        +str order
        +str decision
        +str timestamp
        +str current_stock
    }
    
    class AutoHedgeOutputMain {
        +str name
        +str description
        +str id
        +list stocks
        +str task
        +str timestamp
        +List~AutoHedgeOutput~ logs
    }
    
    class TradingDirector {
        +Agent director_agent
        +generate_thesis(task, stock) tuple
        +make_decision(task, thesis) str
    }
    
    class QuantAnalyst {
        +Agent quant_agent
        +Path output_dir
        +analyze(stock, thesis) str
    }
    
    class RiskManager {
        +Agent risk_agent
        +assess_risk(stock, thesis, quant_analysis) str
    }
    
    class ExecutionAgent {
        +Agent execution_agent
        +generate_order(stock, thesis, risk_assessment) str
    }
    
    AutoHedge --> TradingDirector
    AutoHedge --> QuantAnalyst
    AutoHedge --> RiskManager
    AutoHedge --> ExecutionAgent
    AutoHedge --> AutoHedgeOutputMain
    AutoHedgeOutputMain --> AutoHedgeOutput
```

**Class Structure: AutoHedge Components**

The `AutoHedge` class [autohedge/main.py:422-583]() is the main orchestrator. It instantiates the four agent classes and maintains a `Conversation` object for logging. Output models `AutoHedgeOutput` [autohedge/main.py:102-110]() and `AutoHedgeOutputMain` [autohedge/main.py:112-120]() are Pydantic models that structure the analysis results.

Sources: [autohedge/main.py:102-583]()

## External Dependencies

| Dependency | Usage | Import Location |
|------------|-------|-----------------|
| `swarms` | Agent orchestration, conversation logging | [autohedge/main.py:8]() |
| `tickr_agent` | Market data aggregation | [autohedge/main.py:9]() |
| `pydantic` | Data validation and models | [autohedge/main.py:7]() |
| `loguru` | Structured logging | [autohedge/main.py:6]() |

The `TradingDirector.generate_thesis()` method [autohedge/main.py:276-321]() instantiates a `TickrAgent` [autohedge/main.py:293-299]() for each stock analysis to fetch real-time market data from external APIs (Coinbase, Binance, Yahoo Finance).

All agents use the Swarms framework's `Agent` class [autohedge/main.py:8]() which provides LLM integration, conversation management, and execution control. The agents communicate with OpenAI-compatible models via the `model_name` parameter (e.g., `"groq/deepseek-r1-distill-llama-70b"` [autohedge/main.py:267]()).

Sources: [autohedge/main.py:1-11](), [autohedge/main.py:293-299]()

## Getting Started

To begin using AutoHedge:

1. **Installation**: See [Installation](#2.1) for package setup and dependency installation
2. **Configuration**: See [Configuration and Environment Setup](#2.3) for required environment variables (`OPENAI_API_KEY`, `WORKSPACE_DIR`)
3. **First Analysis**: See [Quick Start Tutorial](#2.2) for a complete walkthrough
4. **API Usage**: See [REST API Server](#4.2) for production deployment with authentication

For developers extending the system, see [Developer Guide](#8) for project structure, dependencies, and testing approaches.

Sources: [README.md:28-67](), [example.py:1-22]()

---

# Page: Getting Started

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides detailed instructions for installing AutoHedge and its dependencies. The installation process covers both production deployment (via pip) and development setup (from source). For configuration of environment variables and system settings after installation, see [Configuration and Environment Setup](#2.3). For your first steps using AutoHedge after installation, see [Quick Start Tutorial](#2.2).

## Purpose and Scope

This document covers:
- System prerequisites and version requirements
- Installation via pip for production use
- Installation from source for development
- Understanding the dependency tree
- Verification of successful installation

This does NOT cover environment variable configuration (see [Configuration and Environment Setup](#2.3)) or usage examples (see [Quick Start Tutorial](#2.2)).

---

## Prerequisites

AutoHedge requires Python 3.8 or higher. The package metadata specifies different minimum versions in different contexts:

| Source | Minimum Python Version | Context |
|--------|----------------------|---------|
| [README.md:8]() | 3.8+ | User-facing documentation |
| [pyproject.toml:25]() | 3.10+ | Poetry build system |
| [pyproject.toml:21]() | 3.9 | PyPI classifier |

**Recommendation**: Use Python 3.10+ for full compatibility with all build and runtime features.

### System Dependencies

The following system-level requirements should be met:

- **Operating System**: Linux, macOS, or Windows with Python 3.10+
- **Network Access**: Required for package downloads and API access (OpenAI, market data sources)
- **Disk Space**: Minimum 500MB for packages and logs
- **Memory**: Minimum 2GB RAM (4GB+ recommended for multi-agent processing)

Sources: [README.md:28-33](), [pyproject.toml:25]()

---

## Installation Methods

### Method 1: Install via pip (Production)

The simplest installation method for production use:

```bash
pip install -U autohedge
```

This command installs the latest version of AutoHedge from PyPI along with all required dependencies. The `-U` flag ensures you get the most recent version.

**Installation Workflow**

```mermaid
graph TB
    Start["User runs:<br/>pip install -U autohedge"]
    PyPI["PyPI Package Repository"]
    DownloadPkg["Download autohedge package"]
    ResolveDeps["Resolve dependencies from<br/>pyproject.toml"]
    InstallDeps["Install core dependencies:<br/>swarms, tickr-agent,<br/>pydantic, loguru,<br/>swarm-models"]
    InstallPkg["Install autohedge package"]
    Complete["Installation complete:<br/>autohedge module available"]
    
    Start --> PyPI
    PyPI --> DownloadPkg
    DownloadPkg --> ResolveDeps
    ResolveDeps --> InstallDeps
    InstallDeps --> InstallPkg
    InstallPkg --> Complete
    
    style Start fill:#fff,stroke:#333,stroke-width:2px
    style Complete fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [README.md:37-41]()

### Method 2: Install from Source (Development)

For development work or to access the latest unreleased features:

```bash
# Clone the repository
git clone https://github.com/The-Swarm-Corporation/AutoHedge
cd AutoHedge

# Install dependencies
pip install -r requirements.txt

# Or use Poetry for dependency management
pip install poetry
poetry install
```

**Development Installation Options**

| Method | Command | Use Case |
|--------|---------|----------|
| Basic | `pip install -r requirements.txt` | Runtime dependencies only |
| Poetry | `poetry install` | Full development environment with build system |
| Poetry with lint tools | `poetry install --with lint` | Includes ruff, black, mypy for code quality |

The Poetry-based installation respects the configuration in [pyproject.toml:1-58]() and provides additional development tools defined in [pyproject.toml:33-41]().

Sources: [README.md:329-331](), [pyproject.toml:1-58](), [requirements.txt:1-8]()

---

## Dependency Tree

AutoHedge has a carefully structured dependency hierarchy. Understanding this tree helps troubleshoot installation issues and manage version conflicts.

### Core Runtime Dependencies

```mermaid
graph TB
    AutoHedge["autohedge<br/>Main Package"]
    
    subgraph "Core Dependencies from pyproject.toml"
        Swarms["swarms<br/>Agent orchestration framework"]
        Tickr["tickr-agent<br/>Market data integration"]
        Pydantic["pydantic<br/>Data validation models"]
        Loguru["loguru<br/>Logging system"]
        SwarmModels["swarm-models<br/>Model abstractions"]
    end
    
    subgraph "API Server Dependencies from requirements.txt"
        FastAPI["fastapi<br/>REST API framework"]
        Uvicorn["uvicorn<br/>ASGI server"]
        Requests["requests<br/>HTTP client"]
    end
    
    AutoHedge --> Swarms
    AutoHedge --> Tickr
    AutoHedge --> Pydantic
    AutoHedge --> Loguru
    AutoHedge --> SwarmModels
    AutoHedge --> FastAPI
    AutoHedge --> Uvicorn
    AutoHedge --> Requests
    
    Swarms --> OpenAI["openai<br/>LLM API client"]
    Swarms --> Dotenv["python-dotenv<br/>Environment management"]
    Tickr --> HttpxLib["httpx<br/>Async HTTP client"]
```

**Dependency Specification Details**

The [pyproject.toml:24-31]() file specifies dependencies using wildcard version constraints:

```toml
[tool.poetry.dependencies]
python = "^3.10"
swarms = "*"
tickr-agent="*"
pydantic = "*"
loguru = "*"
swarm-models = "*"
```

This wildcard (`"*"`) approach means pip will install the latest compatible versions. While this ensures access to newest features, it may occasionally cause version conflicts. The [requirements.txt:1-8]() file provides a simpler list for non-Poetry installations.

Sources: [pyproject.toml:24-31](), [requirements.txt:1-8]()

### Development Dependencies

For contributors working on AutoHedge itself, additional linting and type-checking tools are available:

```mermaid
graph LR
    subgraph "Development Tools from pyproject.toml:33-41"
        Ruff["ruff<br/>Fast Python linter"]
        Black["black<br/>Code formatter"]
        Mypy["mypy-protobuf<br/>Type checking"]
        TypesToml["types-toml<br/>Type stubs"]
        TypesRedis["types-redis<br/>Type stubs"]
        TypesPytz["types-pytz<br/>Type stubs"]
        TypesChardet["types-chardet<br/>Type stubs"]
    end
    
    AutoHedgeDev["autohedge<br/>Development Install"]
    
    AutoHedgeDev --> Ruff
    AutoHedgeDev --> Black
    AutoHedgeDev --> Mypy
    AutoHedgeDev --> TypesToml
    AutoHedgeDev --> TypesRedis
    AutoHedgeDev --> TypesPytz
    AutoHedgeDev --> TypesChardet
```

These tools are installed with `poetry install` but not with `pip install autohedge`. They enforce the code quality standards defined in [pyproject.toml:43-57](), including line length limits and formatting rules.

Sources: [pyproject.toml:33-41](), [pyproject.toml:43-57]()

---

## Package Structure After Installation

Once installed, AutoHedge creates the following importable structure:

```mermaid
graph TB
    Import["from autohedge import ..."]
    
    subgraph "Public API Exports"
        AutoHedgeClass["AutoHedge<br/>Main orchestrator class"]
        TradingDirector["TradingDirector<br/>Thesis generation agent"]
        QuantAnalyst["QuantAnalyst<br/>Technical analysis agent"]
        RiskManager["RiskManager<br/>Risk assessment agent"]
        ExecutionAgent["ExecutionAgent<br/>Order generation agent"]
        OutputModel["AutoHedgeOutput<br/>Pydantic output model"]
    end
    
    Import --> AutoHedgeClass
    Import --> TradingDirector
    Import --> QuantAnalyst
    Import --> RiskManager
    Import --> ExecutionAgent
    Import --> OutputModel
    
    AutoHedgeClass --> MainPy["autohedge/main.py"]
    TradingDirector --> MainPy
    QuantAnalyst --> MainPy
    RiskManager --> MainPy
    ExecutionAgent --> MainPy
    OutputModel --> MainPy
```

The package exports are defined in the `autohedge/__init__.py` file, which makes these classes available for import. For detailed usage of these classes, see [Python Library Usage](#4.1).

Sources: [README.md:52-67](), [README.md:155-168]()

---

## Verifying Installation

After installation, verify that AutoHedge is correctly installed and importable:

### Basic Import Test

```python
# Test basic import
import autohedge
print(f"AutoHedge version: {autohedge.__version__}")

# Test class imports
from autohedge import AutoHedge, TradingDirector, QuantAnalyst
print("All core classes imported successfully")
```

### Dependency Check

Verify that critical dependencies are available:

```python
# Check core dependencies
import swarms
import tickr_agent
import pydantic
import loguru
from swarm_models import OpenAIChat

print("All dependencies available")
```

### API Server Verification (Optional)

If you installed from source and want to test the API server:

```bash
# Run the API server
python api.py
```

The server should start at `http://localhost:8000`. You can verify it's running by accessing the automatic documentation at `http://localhost:8000/docs`. For detailed API server usage, see [REST API Server](#4.2).

**Installation Verification Flowchart**

```mermaid
graph TB
    Start["Installation Complete"]
    
    Test1["Test: import autohedge"]
    Test1Success["✓ Package importable"]
    Test1Fail["✗ ImportError"]
    
    Test2["Test: from autohedge import AutoHedge"]
    Test2Success["✓ Classes accessible"]
    Test2Fail["✗ AttributeError"]
    
    Test3["Test: import dependencies<br/>swarms, tickr-agent, etc"]
    Test3Success["✓ All dependencies present"]
    Test3Fail["✗ Missing dependencies"]
    
    Complete["Installation Verified<br/>Ready to configure"]
    Troubleshoot["Reinstall:<br/>pip install --force-reinstall autohedge"]
    
    Start --> Test1
    Test1 -->|Success| Test1Success
    Test1 -->|Failure| Test1Fail
    
    Test1Success --> Test2
    Test2 -->|Success| Test2Success
    Test2 -->|Failure| Test2Fail
    
    Test2Success --> Test3
    Test3 -->|Success| Test3Success
    Test3 -->|Failure| Test3Fail
    
    Test3Success --> Complete
    
    Test1Fail --> Troubleshoot
    Test2Fail --> Troubleshoot
    Test3Fail --> Troubleshoot
    
    Troubleshoot --> Start
    
    Complete --> ConfigNext["Next: Configure environment<br/>variables see page 2.3"]
```

Sources: [README.md:52-67]()

---

## Common Installation Issues

### Issue: Python Version Mismatch

**Symptom**: Error during `pip install` about Python version requirements

**Solution**: Ensure you're using Python 3.10 or higher:
```bash
python --version  # Should show 3.10.x or higher
```

### Issue: Dependency Conflicts

**Symptom**: Conflicting version requirements during installation

**Solution**: Create a fresh virtual environment:
```bash
python -m venv autohedge_env
source autohedge_env/bin/activate  # On Windows: autohedge_env\Scripts\activate
pip install -U autohedge
```

### Issue: Network/Firewall Blocks

**Symptom**: Timeout errors when downloading packages

**Solution**: Configure pip to use a mirror or proxy:
```bash
pip install -U autohedge --proxy http://your-proxy:port
```

Sources: [pyproject.toml:25](), [README.md:28-33]()

---

## Next Steps

After successful installation:

1. **Configure Environment Variables**: Set up `OPENAI_API_KEY` and `WORKSPACE_DIR` - see [Configuration and Environment Setup](#2.3)
2. **Run Quick Start Tutorial**: Test the system with a simple example - see [Quick Start Tutorial](#2.2)
3. **Explore Usage Modes**: Decide between Python library or REST API - see [Usage Modes](#4)

**Installation to First Run Workflow**

```mermaid
graph LR
    Install["Installation<br/>Complete"]
    EnvVars["Set Environment<br/>Variables<br/>Page 2.3"]
    QuickStart["Run Quick Start<br/>Example<br/>Page 2.2"]
    ChooseMode["Choose Usage Mode"]
    LibMode["Python Library<br/>Page 4.1"]
    APIMode["REST API<br/>Page 4.2"]
    
    Install --> EnvVars
    EnvVars --> QuickStart
    QuickStart --> ChooseMode
    ChooseMode --> LibMode
    ChooseMode --> APIMode
```

Sources: [README.md:43-48](), [README.md:52-67]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)
- [example.py](example.py)

</details>



This page walks through a complete example of using AutoHedge to analyze stocks, from initialization to interpreting results. It demonstrates the Python library usage pattern, showing how to instantiate the system, submit an analysis task, and process the output. 

For installation instructions, see [Installation](#2.1). For environment configuration details, see [Configuration and Environment Setup](#2.3). For REST API usage, see [REST API Server](#4.2).

---

## Prerequisites

Before running AutoHedge, ensure you have:

1. **Installed the package** - See [Installation](#2.1) for detailed instructions
2. **Set environment variables** - Required: `OPENAI_API_KEY`, optional: `WORKSPACE_DIR`
3. **Python 3.8+** - The minimum supported version

**Sources:** [README.md:28-48]()

---

## Complete Example Walkthrough

The following example demonstrates the core usage pattern of AutoHedge. This mirrors the production example file that ships with the codebase.

### Step 1: Import and Load Configuration

```python
from dotenv import load_dotenv
from autohedge.main import AutoHedge

load_dotenv()
```

The `load_dotenv()` call loads environment variables from a `.env` file in your working directory. This should contain your `OPENAI_API_KEY` at minimum.

**Sources:** [example.py:1-4]()

### Step 2: Initialize the Trading System

```python
# Define the stocks to analyze
stocks = ["NVDA", "TSLA", "MSFT", "GOOG"]

# Initialize the trading system with the specified stocks
trading_system = AutoHedge(
    name="swarms-fund",
    description="Private Hedge Fund for Swarms Corp",
    stocks=stocks,
)
```

The `AutoHedge` class constructor accepts several parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `stocks` | `List[str]` | Yes | List of stock ticker symbols to analyze |
| `name` | `str` | No | Name of your trading system (default: "autohedge") |
| `description` | `str` | No | Description of your strategy (default: "fully autonomous hedgefund") |
| `output_dir` | `str` | No | Directory for outputs (default: "outputs") |
| `output_type` | `str` | No | Format for conversation output: "list", "dict", or "str" (default: "list") |

When initialized, `AutoHedge` creates four specialized agents internally: `TradingDirector`, `QuantAnalyst`, `RiskManager`, and `ExecutionAgent`.

**Sources:** [example.py:7-15](), [autohedge/main.py:435-474]()

### Step 3: Define the Analysis Task

```python
# Define the task for the trading cycle
task = "As BlackRock, let's evaluate AI companies for a portfolio with $500 million in allocation, aiming for a balanced risk-reward profile."
```

The task string is a natural language description that guides the analysis. It should include:
- **Investment thesis or goal** - What you're trying to achieve
- **Allocation amount** - How much capital is available
- **Risk parameters** - Risk tolerance or constraints
- **Context** - Any additional considerations (timeframe, strategy type, etc.)

The AI agents will use this task description throughout their analysis pipeline.

**Sources:** [example.py:17-18]()

### Step 4: Execute the Trading Cycle

```python
# Run the trading cycle and print the results
output = trading_system.run(task=task)
print(output)
```

The `run()` method executes the complete multi-agent analysis pipeline for all stocks specified during initialization. This is a synchronous operation that processes each stock sequentially.

**Sources:** [example.py:20-21](), [autohedge/main.py:477-582]()

---

## Execution Flow Diagram

The following diagram shows how a call to `trading_system.run()` triggers the multi-agent pipeline, mapping the conceptual flow to actual class methods.

```mermaid
sequenceDiagram
    participant Client as "Client Code<br/>(example.py)"
    participant AH as "AutoHedge.run()<br/>(main.py:477)"
    participant TD as "TradingDirector<br/>(main.py:242)"
    participant TickrAgent as "TickrAgent<br/>(tickr_agent)"
    participant QA as "QuantAnalyst<br/>(main.py:356)"
    participant RM as "RiskManager<br/>(main.py:159)"
    participant EA as "ExecutionAgent<br/>(main.py:210)"
    participant Conv as "Conversation<br/>(swarms.Conversation)"

    Client->>AH: run(task="Analyze...")
    activate AH
    
    AH->>Conv: add(role="user", content=task)
    
    loop For each stock in stocks
        AH->>TD: generate_thesis(task, stock)
        activate TD
        TD->>TickrAgent: run("Analyze market for {stock}")
        TickrAgent-->>TD: market_data
        TD->>TD: director_agent.run(thesis_prompt)
        TD-->>AH: thesis, market_data
        deactivate TD
        
        AH->>Conv: add_message(Director, thesis)
        
        AH->>QA: analyze(stock, thesis)
        activate QA
        QA->>QA: quant_agent.run(analysis_prompt)
        QA-->>AH: quant_analysis
        deactivate QA
        
        AH->>Conv: add(Quant-Analyst, analysis)
        
        AH->>RM: assess_risk(stock, thesis, analysis)
        activate RM
        RM->>RM: risk_agent.run(risk_prompt)
        RM-->>AH: risk_assessment
        deactivate RM
        
        AH->>Conv: add(Risk-Manager, risk_assessment)
        
        AH->>EA: generate_order(stock, thesis, risk)
        activate EA
        EA->>EA: execution_agent.run(order_prompt)
        EA-->>AH: order
        deactivate EA
        
        AH->>Conv: add(Execution-Agent, order)
        
        AH->>TD: make_decision(order, thesis)
        activate TD
        TD->>TD: director_agent.run(decision_prompt)
        TD-->>AH: decision
        deactivate TD
        
        AH->>Conv: add(Director, decision)
    end
    
    AH->>Conv: return_messages_as_list()
    Conv-->>AH: conversation_output
    AH-->>Client: List of messages
    deactivate AH
```

**Sources:** [autohedge/main.py:477-582](), [autohedge/main.py:242-326](), [autohedge/main.py:356-420](), [autohedge/main.py:159-188](), [autohedge/main.py:210-240]()

---

## Agent Pipeline Architecture

This diagram maps the conceptual agent roles to their actual class implementations and shows the data flow between them.

```mermaid
graph TB
    subgraph "AutoHedge Class (main.py:422)"
        AH["AutoHedge<br/>stocks: List[str]<br/>conversation: Conversation"]
    end
    
    subgraph "Agent Instances Created in __init__ (main.py:464-467)"
        Director["TradingDirector<br/>main.py:242<br/>director_agent: Agent<br/>tickr: TickrAgent"]
        Quant["QuantAnalyst<br/>main.py:356<br/>quant_agent: Agent"]
        Risk["RiskManager<br/>main.py:159<br/>risk_agent: Agent"]
        Exec["ExecutionAgent<br/>main.py:210<br/>execution_agent: Agent"]
    end
    
    subgraph "Data Flow Per Stock"
        Task["Task String<br/>(natural language)"]
        Thesis["thesis: str<br/>market_data: str"]
        Analysis["analysis: str<br/>(quant metrics)"]
        RiskAssess["risk_assessment: str<br/>(position size, limits)"]
        Order["order: str<br/>(trade parameters)"]
        Decision["decision: str<br/>(execute/reject)"]
    end
    
    subgraph "External Dependencies"
        TickrExt["TickrAgent<br/>(tickr_agent.main)"]
        SwarmsAgent["Agent<br/>(swarms.Agent)<br/>model: deepseek-r1"]
    end
    
    AH -->|"contains"| Director
    AH -->|"contains"| Quant
    AH -->|"contains"| Risk
    AH -->|"contains"| Exec
    
    Task -->|"generate_thesis()<br/>(main.py:276)"| Director
    Director -->|"uses"| TickrExt
    Director -->|"extends"| SwarmsAgent
    Director --> Thesis
    
    Thesis -->|"analyze()<br/>(main.py:380)"| Quant
    Quant -->|"extends"| SwarmsAgent
    Quant --> Analysis
    
    Analysis -->|"assess_risk()<br/>(main.py:171)"| Risk
    Risk -->|"extends"| SwarmsAgent
    Risk --> RiskAssess
    
    RiskAssess -->|"generate_order()<br/>(main.py:222)"| Exec
    Exec -->|"extends"| SwarmsAgent
    Exec --> Order
    
    Order -->|"make_decision()<br/>(main.py:322)"| Director
    Director --> Decision
```

**Sources:** [autohedge/main.py:422-474](), [autohedge/main.py:242-254](), [autohedge/main.py:356-378](), [autohedge/main.py:159-169](), [autohedge/main.py:210-220]()

---

## Understanding the Output

The `run()` method returns output based on the `output_type` parameter specified during initialization. By default, it returns a list format.

### Output Type Options

| Output Type | Return Type | Description | Method Called |
|-------------|-------------|-------------|---------------|
| `"list"` (default) | `List[Dict]` | List of conversation messages with role and content | `conversation.return_messages_as_list()` |
| `"dict"` | `Dict` | Dictionary of messages organized by role | `conversation.return_messages_as_dictionary()` |
| `"str"` | `str` | String representation of full conversation history | `conversation.return_history_as_string()` |

**Sources:** [autohedge/main.py:571-578]()

### List Output Format (Default)

When `output_type="list"`, each message in the returned list has this structure:

```python
{
    "role": str,      # Agent name: "user", "Trading-Director", "Quant-Analyst", 
                      # "Risk-Manager", "Execution-Agent"
    "content": str,   # The full text output from that agent
    "timestamp": str  # ISO format timestamp (if time_enabled=True)
}
```

### Message Sequence

For each stock analyzed, the conversation contains messages in this order:

1. **user** - The original task description
2. **Trading-Director** - Market data and trading thesis
3. **Quant-Analyst** - Technical and statistical analysis
4. **Risk-Manager** - Risk assessment and position sizing
5. **Execution-Agent** - Trade order parameters
6. **Trading-Director** - Final execute/reject decision

This sequence repeats for each stock in the `stocks` list.

**Sources:** [autohedge/main.py:490-550](), [autohedge/main.py:475]()

---

## Output Data Structures

The following diagram shows the relationship between the primary data models used in AutoHedge outputs.

```mermaid
classDiagram
    class Conversation {
        +List messages
        +bool time_enabled
        +add(role: str, content: str)
        +add_message(role: str, content: str)
        +return_messages_as_list() List
        +return_messages_as_dictionary() Dict
        +return_history_as_string() str
    }
    
    class AutoHedge {
        +str name
        +str description
        +List~str~ stocks
        +Path output_dir
        +Conversation conversation
        +TradingDirector director
        +QuantAnalyst quant
        +RiskManager risk
        +ExecutionAgent execution
        +run(task: str) output
    }
    
    class AutoHedgeOutput {
        +str id
        +Optional~str~ thesis
        +Optional~str~ risk_assessment
        +Optional~str~ order
        +str decision
        +str timestamp
        +str current_stock
    }
    
    class AutoHedgeOutputMain {
        +Optional~str~ name
        +Optional~str~ description
        +str id
        +Optional~list~ stocks
        +Optional~str~ task
        +str timestamp
        +List~AutoHedgeOutput~ logs
    }
    
    AutoHedge "1" --> "1" Conversation : contains
    AutoHedge ..> AutoHedgeOutputMain : legacy model
    AutoHedgeOutputMain "1" --> "*" AutoHedgeOutput : contains logs
    
    note for AutoHedgeOutput "Legacy Pydantic model<br/>main.py:102-110<br/>(not used in current version)"
    note for AutoHedgeOutputMain "Legacy Pydantic model<br/>main.py:112-120<br/>(not used in current version)"
    note for Conversation "Active output mechanism<br/>from swarms framework<br/>Used in main.py:475"
```

**Note:** The `AutoHedgeOutput` and `AutoHedgeOutputMain` Pydantic models ([autohedge/main.py:102-120]()) are legacy data structures that are currently commented out in the code. The active output mechanism uses the `Conversation` object from the Swarms framework.

**Sources:** [autohedge/main.py:102-120](), [autohedge/main.py:475](), [autohedge/main.py:490-550](), [autohedge/main.py:571-578]()

---

## Practical Example: Interpreting Output

Given the example above analyzing ["NVDA", "TSLA", "MSFT", "GOOG"], the output list would contain approximately 25 messages (1 user message + 6 messages per stock × 4 stocks).

### Extracting Information from Output

```python
output = trading_system.run(task=task)

# Filter to see only director's final decisions
decisions = [msg for msg in output if msg["role"] == "Trading-Director" and "decision" in msg["content"].lower()]

# Get analysis for a specific stock
nvda_messages = [msg for msg in output if "NVDA" in msg["content"]]

# Extract risk assessments
risk_assessments = [msg for msg in output if msg["role"] == "Risk-Manager"]

# Get the full conversation as a string for logging
conversation_str = trading_system.conversation.return_history_as_string()
```

---

## Common Configuration Patterns

### Minimal Configuration

```python
trading_system = AutoHedge(stocks=["NVDA"])
output = trading_system.run(task="Analyze NVDA for day trading")
```

### Production Configuration

```python
trading_system = AutoHedge(
    name="momentum-strategy",
    description="High-frequency momentum trading system",
    stocks=["AAPL", "MSFT", "GOOGL", "AMZN"],
    output_dir="production_outputs",
    output_type="dict"  # Structured dictionary output
)
```

### Custom Output Directory

```python
from pathlib import Path

custom_dir = Path("my_analysis") / "tech_stocks" / "2024_q1"
trading_system = AutoHedge(
    stocks=["NVDA", "AMD"],
    output_dir=str(custom_dir),
    output_type="str"  # String output for logging
)
```

**Sources:** [autohedge/main.py:435-474]()

---

## Next Steps

After completing this tutorial, you can:

1. **Explore Configuration Options** - See [Configuration and Environment Setup](#2.3) for advanced environment configuration
2. **Understand the Architecture** - See [Architecture Overview](#3.1) for details on the multi-agent system design
3. **Use the REST API** - See [REST API Server](#4.2) for production deployment patterns
4. **Deep Dive into Agents** - See sections [3.3](#3.3) through [3.6](#3.6) for detailed agent documentation
5. **Integrate Brokerage APIs** - See [Brokerage Integration Tools](#6) for connecting to trading platforms

**Sources:** [README.md:36-68](), [example.py:1-22]()

---

# Page: Configuration and Environment Setup

# Configuration and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [autohedge/main.py](autohedge/main.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



## Purpose and Scope

This page documents the configuration requirements and environment setup for AutoHedge. It covers environment variables, system initialization parameters, agent configuration options, and logging setup. For installation instructions, see [Installation](#2.1). For usage examples, see [Quick Start Tutorial](#2.2).

---

## Environment Variables

AutoHedge requires specific environment variables to function. These variables control API access, workspace directories, and system behavior.

### Required Variables

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `OPENAI_API_KEY` | Yes | OpenAI API key for LLM access | None |
| `WORKSPACE_DIR` | No | Directory for agent workspace files | `"agent_workspace"` |

### Setting Environment Variables

Create a `.env` file in your project root:

```bash
OPENAI_API_KEY="sk-..."
WORKSPACE_DIR="agent_workspace"
```

The `OPENAI_API_KEY` is used by all agents through the Swarms framework to access LLM models. The `WORKSPACE_DIR` is used by the Swarms framework for storing agent state and workspace files.

### Environment Variable Flow

```mermaid
graph TB
    EnvFile[".env file"]
    SwarmsFramework["Swarms Framework"]
    
    subgraph "AutoHedge Components"
        AutoHedge["AutoHedge Class<br/>main.py:422-583"]
        Director["TradingDirector<br/>main.py:242-354"]
        Quant["QuantAnalyst<br/>main.py:356-420"]
        Risk["RiskManager<br/>main.py:159-188"]
        Execution["ExecutionAgent<br/>main.py:210-240"]
        APIServer["AutoHedgeAPI<br/>api.py:130-476"]
    end
    
    subgraph "External Services"
        OpenAI["OpenAI API<br/>GPT-4 / Deepseek Models"]
        TickrAgent["TickrAgent<br/>Market Data"]
    end
    
    EnvFile -->|"OPENAI_API_KEY"| SwarmsFramework
    EnvFile -->|"WORKSPACE_DIR"| SwarmsFramework
    
    SwarmsFramework --> Director
    SwarmsFramework --> Quant
    SwarmsFramework --> Risk
    SwarmsFramework --> Execution
    SwarmsFramework --> APIServer
    
    Director --> OpenAI
    Quant --> OpenAI
    Risk --> OpenAI
    Execution --> OpenAI
    
    Director --> TickrAgent
```

**Sources:** [autohedge/main.py:1-583](), [README.md:43-48](), [api/api.py:1-476](), [experimental/crypto_agent_wrapper.py:12-13]()

---

## AutoHedge Class Configuration

The `AutoHedge` class accepts several initialization parameters that control system behavior.

### Initialization Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `stocks` | `List[str]` | Yes | None | List of stock ticker symbols to analyze |
| `name` | `str` | No | `"autohedge"` | Name of the trading system instance |
| `description` | `str` | No | `"fully autonomous hedgefund"` | Description of the trading strategy |
| `output_dir` | `str` | No | `"outputs"` | Directory for storing output files |
| `output_file_path` | `str` | No | `None` | Specific path for output file |
| `strategy` | `str` | No | `None` | Trading strategy identifier |
| `output_type` | `str` | No | `"list"` | Output format: `"list"`, `"dict"`, or `"str"` |

### Configuration Example

```python
from autohedge import AutoHedge

trading_system = AutoHedge(
    stocks=["NVDA", "AAPL", "MSFT"],
    name="tech_momentum_strategy",
    description="Momentum trading strategy for tech stocks",
    output_dir="custom_outputs",
    output_type="dict"
)
```

### Output Type Options

The `output_type` parameter controls how the conversation history is returned:

- **`"list"`** (default): Returns messages as a list via `Conversation.return_messages_as_list()`
- **`"dict"`**: Returns messages as a dictionary via `Conversation.return_messages_as_dictionary()`
- **`"str"`**: Returns conversation as a string via `Conversation.return_history_as_string()`

### Directory Structure

```mermaid
graph TB
    WorkingDir["Working Directory"]
    
    subgraph "Output Structure"
        OutputDir["output_dir<br/>(default: 'outputs')"]
        LogDir["logs/<br/>(API logging)"]
        WorkspaceDir["WORKSPACE_DIR<br/>(agent workspace)"]
    end
    
    subgraph "Output Files"
        AnalysisJSON["analysis-*.json<br/>(Trading results)"]
        LogFiles["trading_system_*.log<br/>(System logs)"]
        APILogs["autohedge_*.log<br/>(API logs)"]
        StateFiles["*.json<br/>(Agent state)"]
    end
    
    WorkingDir --> OutputDir
    WorkingDir --> LogDir
    WorkingDir --> WorkspaceDir
    
    OutputDir --> AnalysisJSON
    LogDir --> APILogs
    WorkingDir --> LogFiles
    WorkspaceDir --> StateFiles
```

**Sources:** [autohedge/main.py:435-475](), [README.md:125-133]()

---

## Agent Configuration

Each agent in the AutoHedge system has specific configuration parameters that control its behavior and LLM interaction.

### Agent Configuration Parameters

All agents are configured using the Swarms `Agent` class with the following parameters:

| Parameter | Type | Description | Typical Value |
|-----------|------|-------------|---------------|
| `agent_name` | `str` | Unique identifier for the agent | `"Trading-Director"` |
| `system_prompt` | `str` | Agent's system prompt defining role | See prompts below |
| `model_name` | `str` | LLM model identifier | `"groq/deepseek-r1-distill-llama-70b"` |
| `output_type` | `str` | Expected output format | `"str"` |
| `max_loops` | `int` | Maximum reasoning iterations | `1` |
| `verbose` | `bool` | Enable detailed logging | `True` |
| `context_length` | `int` | Maximum context window | `16000` |

### Agent Hierarchy and Configuration

```mermaid
graph TB
    subgraph "Agent Configuration"
        Director["TradingDirector<br/>━━━━━━━━━━━━━<br/>agent_name: 'Trading-Director'<br/>model: deepseek-r1-distill-llama-70b<br/>context_length: 16000<br/>max_loops: 1"]
        
        Quant["QuantAnalyst<br/>━━━━━━━━━━━━━<br/>agent_name: 'Quant-Analyst'<br/>model: deepseek-r1-distill-llama-70b<br/>context_length: 16000<br/>max_loops: 1"]
        
        Risk["RiskManager<br/>━━━━━━━━━━━━━<br/>agent_name: 'Risk-Manager'<br/>model: deepseek-r1-distill-llama-70b<br/>context_length: 16000<br/>max_loops: 1"]
        
        Execution["ExecutionAgent<br/>━━━━━━━━━━━━━<br/>agent_name: 'Execution-Agent'<br/>model: deepseek-r1-distill-llama-70b<br/>context_length: 16000<br/>max_loops: 1"]
        
        Sentiment["SentimentAgent<br/>━━━━━━━━━━━━━<br/>agent_name: 'Sentiment-Agent'<br/>model: gpt-4o-mini<br/>context_length: 16000<br/>max_loops: 1"]
    end
    
    subgraph "External Components"
        TickrAgent["TickrAgent<br/>━━━━━━━━━━━━━<br/>stocks: List[str]<br/>max_loops: 1<br/>workers: 10<br/>retry_attempts: 1"]
    end
    
    Director -.->|"uses"| TickrAgent
```

**Sources:** [autohedge/main.py:264-272](), [autohedge/main.py:370-378](), [autohedge/main.py:161-169](), [autohedge/main.py:212-220](), [autohedge/main.py:91-99]()

### Model Configuration

AutoHedge uses two primary models:

1. **Deepseek R1 Distill Llama 70B** (`groq/deepseek-r1-distill-llama-70b`)
   - Used by: TradingDirector, QuantAnalyst, RiskManager, ExecutionAgent
   - Primary reasoning model for trading decisions
   - Configured at [main.py:267](), [main.py:373](), [main.py:164](), [main.py:215]()

2. **GPT-4O Mini** (`gpt-4o-mini`)
   - Used by: SentimentAgent (when enabled)
   - Used for sentiment analysis tasks
   - Configured at [main.py:94]()

### System Prompts

Each agent has a unique system prompt that defines its role:

- **DIRECTOR_PROMPT**: [main.py:13-28]() - Trading thesis generation and coordination
- **QUANT_PROMPT**: [main.py:32-45]() - Technical and statistical analysis
- **RISK_PROMPT**: [main.py:123-156]() - Risk assessment and position sizing
- **EXECUTION_PROMPT**: [main.py:191-207]() - Trade execution and order generation
- **SENTIMENT_PROMPT**: [main.py:47-89]() - Market sentiment analysis

### TickrAgent Configuration

The `TickrAgent` is configured within the `TradingDirector.generate_thesis()` method:

```python
self.tickr = TickrAgent(
    stocks=[stock],
    max_loops=1,
    workers=10,
    retry_attempts=1,
    context_length=16000,
)
```

**Sources:** [autohedge/main.py:293-299]()

---

## Logging Configuration

AutoHedge uses `loguru` for comprehensive logging with automatic rotation and retention policies.

### Logging Setup

The logging configuration is initialized at the application level:

| Configuration | Value | Description |
|--------------|-------|-------------|
| **File Pattern** | `trading_system_{time}.log` | Log file naming pattern |
| **Rotation** | `500 MB` | Rotate logs at 500 MB |
| **Retention** | `10 days` | Keep logs for 10 days |
| **Level** | `INFO` | Minimum log level |
| **Format** | `{time:YYYY-MM-DD at HH:mm:ss} \| {level} \| {message}` | Log message format |

### API Logging Configuration

The FastAPI server has additional logging configuration:

```python
logger.add(
    "logs/autohedge_{time}.log",
    rotation="500 MB",
    retention="10 days",
    level="INFO",
    format="{time:YYYY-MM-DD at HH:mm:ss} | {level} | {module}:{function}:{line} | {message}",
    backtrace=True,
    diagnose=True,
)
```

**Sources:** [README.md:140-148](), [api/api.py:119-127]()

### Logging Flow Architecture

```mermaid
graph TB
    subgraph "Log Sources"
        AutoHedgeLog["AutoHedge.run()<br/>main.py:489-582"]
        DirectorLog["TradingDirector<br/>main.py:263-320"]
        APILog["AutoHedgeAPI<br/>api.py:130-476"]
    end
    
    subgraph "Loguru Handlers"
        MainLogger["Loguru Logger<br/>trading_system_*.log"]
        APILogger["API Logger<br/>logs/autohedge_*.log"]
    end
    
    subgraph "External Logging"
        SwarmsLog["Swarms World API<br/>api.py:24-52"]
    end
    
    subgraph "Log Files"
        SystemLogs["trading_system_*.log<br/>500MB rotation<br/>10 days retention"]
        APILogs["logs/autohedge_*.log<br/>500MB rotation<br/>10 days retention"]
    end
    
    AutoHedgeLog --> MainLogger
    DirectorLog --> MainLogger
    APILog --> APILogger
    APILog --> SwarmsLog
    
    MainLogger --> SystemLogs
    APILogger --> APILogs
```

**Sources:** [autohedge/main.py:6](), [api/api.py:18](), [api/api.py:119-127]()

### Log Levels Used

The system uses the following log levels:

- **`logger.info()`**: System state changes, agent initialization, trading cycle events
- **`logger.error()`**: Error conditions, exceptions, failed operations
- **`logger.warning()`**: Invalid API key attempts, non-critical issues

Examples from the codebase:
- [main.py:263](): `logger.info("Initializing Trading Director")`
- [main.py:291](): `logger.info(f"Generating thesis for {stock}")`
- [main.py:317-319](): `logger.error(f"Error generating thesis for {stock}: {str(e)}")`

---

## API Server Configuration

The FastAPI server has additional configuration options for production deployment.

### Server Initialization

The `AutoHedgeAPI` class initializes the FastAPI application:

```python
app = FastAPI(
    title="AutoHedge API",
    version="1.0.0",
    description="Production-grade API for automated hedge fund management"
)
```

**Sources:** [api/api.py:132-138]()

### Running the API Server

Default configuration:

```python
api = AutoHedgeAPI()
api.run(host="0.0.0.0", port=8000)
```

Production configuration with Uvicorn:

```bash
uvicorn api.api:app --host 0.0.0.0 --port 8000 --workers 4
```

### API Authentication Configuration

```mermaid
graph TB
    Client["Client Request"]
    
    subgraph "Authentication Layer"
        APIKeyHeader["X-API-Key Header<br/>api.py:139"]
        GetCurrentUser["_get_current_user()<br/>api.py:167-181"]
    end
    
    subgraph "Storage"
        APIKeys["api_keys: Dict[str, str]<br/>api.py:141"]
        Users["users: Dict[str, User]<br/>api.py:140"]
    end
    
    subgraph "Protected Endpoints"
        GetProfile["/users/me<br/>api.py:222-226"]
        CreateTrade["/trades<br/>api.py:248-310"]
        ListTrades["/trades<br/>api.py:312-333"]
        Analytics["/analytics/history<br/>api.py:382-443"]
    end
    
    Client -->|"X-API-Key"| APIKeyHeader
    APIKeyHeader --> GetCurrentUser
    GetCurrentUser --> APIKeys
    APIKeys --> Users
    
    GetCurrentUser --> GetProfile
    GetCurrentUser --> CreateTrade
    GetCurrentUser --> ListTrades
    GetCurrentUser --> Analytics
```

**Sources:** [api/api.py:139-181]()

### Environment-Specific Configuration

Production environment variables:

```bash
export AUTOHEDGE_ENV=production
export AUTOHEDGE_LOG_LEVEL=INFO
```

**Sources:** [README.md:456-460]()

---

## Configuration Best Practices

### Security Considerations

1. **Never commit API keys**: Store `OPENAI_API_KEY` in `.env` files excluded from version control
2. **Secure API key storage**: For the FastAPI server, store API keys securely (current implementation uses in-memory storage for development)
3. **Use environment-specific configs**: Separate configuration for development, staging, and production

### Performance Tuning

| Parameter | Development | Production | Notes |
|-----------|-------------|------------|-------|
| `context_length` | 16000 | 16000 | Model-dependent maximum |
| `max_loops` | 1 | 1 | Single-pass reasoning for predictability |
| Workers (TickrAgent) | 10 | 10-20 | Adjust based on API rate limits |
| Log rotation | 500 MB | 1 GB | Increase for high-volume production |
| Uvicorn workers | 1 | 4-8 | Based on CPU cores |

### Monitoring and Observability

Configure the following for production deployments:

1. **Log aggregation**: Forward loguru logs to a centralized logging service
2. **Metrics tracking**: Monitor via Swarms World API logging at [api.py:44-49]()
3. **Error alerting**: Set up alerts for `logger.error()` calls
4. **Performance tracking**: Use `_log_execution_time` context manager at [api.py:150-165]()

**Sources:** [api/api.py:150-165](), [api/api.py:293-302]()

---

## Troubleshooting Configuration Issues

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `OpenAI API key not found` | Missing `OPENAI_API_KEY` | Set in `.env` file or environment |
| `TickrAgent connection failed` | Network or API rate limit | Check retry configuration at [main.py:297]() |
| `Directory creation failed` | Insufficient permissions | Verify write permissions for `output_dir` |
| `Invalid API key` error | Wrong or expired API key | Regenerate via `/users` endpoint |
| Log files not rotating | Disk space or permissions | Check `rotation` and `retention` settings |

### Validation Script

```python
import os

# Validate environment
required_vars = ["OPENAI_API_KEY"]
for var in required_vars:
    if not os.getenv(var):
        print(f"❌ Missing required variable: {var}")
    else:
        print(f"✅ {var} is set")

# Test AutoHedge initialization
try:
    from autohedge import AutoHedge
    system = AutoHedge(stocks=["NVDA"], output_dir="test_outputs")
    print("✅ AutoHedge initialized successfully")
except Exception as e:
    print(f"❌ AutoHedge initialization failed: {e}")
```

**Sources:** [autohedge/main.py:435-475](), [README.md:43-48]()

---

# Page: Core Trading System

# Core Trading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



## Purpose and Scope

This document provides comprehensive documentation of the AutoHedge core trading system, which implements a multi-agent AI architecture for autonomous trading analysis. The system coordinates four specialized agents—Trading Director, Quant Analyst, Risk Manager, and Execution Agent—in a sequential pipeline that processes trading opportunities from initial market analysis through final execution decisions.

This page covers the system architecture, agent coordination, and the main orchestration logic implemented in the `AutoHedge` class. For detailed information about individual agents and their specific responsibilities, see:
- [Trading Director Agent](#3.3)
- [Quant Analyst Agent](#3.4)
- [Risk Manager Agent](#3.5)
- [Execution Agent](#3.6)

For information about API deployment and user-facing interfaces, see [REST API Server](#4.2).

---

## System Architecture Overview

The core trading system is implemented in `autohedge/main.py` and consists of five primary classes that work together to execute trading analysis cycles.

### Core Classes

| Class | Lines | Purpose |
|-------|-------|---------|
| `AutoHedge` | [autohedge/main.py:422-582]() | Main orchestrator that coordinates all agents and manages trading cycles |
| `TradingDirector` | [autohedge/main.py:242-353]() | Generates trading theses and market analysis using TickrAgent |
| `QuantAnalyst` | [autohedge/main.py:356-419]() | Performs technical and statistical analysis |
| `RiskManager` | [autohedge/main.py:159-187]() | Assesses risk and determines position sizing |
| `ExecutionAgent` | [autohedge/main.py:210-239]() | Generates structured trade orders with entry/exit parameters |

### Class Relationships

```mermaid
classDiagram
    class AutoHedge {
        +List~str~ stocks
        +str name
        +str description
        +Path output_dir
        +TradingDirector director
        +QuantAnalyst quant
        +RiskManager risk
        +ExecutionAgent execution
        +Conversation conversation
        +AutoHedgeOutputMain logs
        +run(task: str)
    }
    
    class TradingDirector {
        +Agent director_agent
        +TickrAgent tickr
        +generate_thesis(task: str, stock: str)
        +make_decision(task: str, thesis: str)
    }
    
    class QuantAnalyst {
        +Agent quant_agent
        +Path output_dir
        +analyze(stock: str, thesis: str)
    }
    
    class RiskManager {
        +Agent risk_agent
        +assess_risk(stock: str, thesis: str, quant_analysis: str)
    }
    
    class ExecutionAgent {
        +Agent execution_agent
        +generate_order(stock: str, thesis: Dict, risk_assessment: Dict)
    }
    
    class Conversation {
        +bool time_enabled
        +add(role: str, content: str)
        +return_messages_as_list()
        +return_messages_as_dictionary()
        +return_history_as_string()
    }
    
    AutoHedge --> TradingDirector
    AutoHedge --> QuantAnalyst
    AutoHedge --> RiskManager
    AutoHedge --> ExecutionAgent
    AutoHedge --> Conversation
    TradingDirector --> TickrAgent
```

**Sources:** [autohedge/main.py:422-582](), [autohedge/main.py:242-353](), [autohedge/main.py:356-419](), [autohedge/main.py:159-187](), [autohedge/main.py:210-239]()

---

## Multi-Agent Pipeline Architecture

The core trading system implements a sequential processing pipeline where each agent receives the outputs of previous agents as context. This design ensures that each specialized agent builds upon prior analysis, creating a layered decision-making process.

### Sequential Processing Flow

```mermaid
graph TB
    Input["Task Input<br/>stocks: List[str]<br/>task: str"]
    
    Director["TradingDirector<br/>━━━━━━━━━━━━<br/>Method: generate_thesis()<br/>Model: deepseek-r1-distill-llama-70b<br/>Context: 16000 tokens<br/>━━━━━━━━━━━━<br/>Outputs: thesis, market_data"]
    
    Quant["QuantAnalyst<br/>━━━━━━━━━━━━<br/>Method: analyze()<br/>Model: deepseek-r1-distill-llama-70b<br/>Context: 16000 tokens<br/>━━━━━━━━━━━━<br/>Outputs: analysis"]
    
    Risk["RiskManager<br/>━━━━━━━━━━━━<br/>Method: assess_risk()<br/>Model: deepseek-r1-distill-llama-70b<br/>Context: 16000 tokens<br/>━━━━━━━━━━━━<br/>Outputs: risk_assessment"]
    
    Exec["ExecutionAgent<br/>━━━━━━━━━━━━<br/>Method: generate_order()<br/>Model: deepseek-r1-distill-llama-70b<br/>Context: 16000 tokens<br/>━━━━━━━━━━━━<br/>Outputs: order"]
    
    Decision["TradingDirector<br/>━━━━━━━━━━━━<br/>Method: make_decision()<br/>Model: deepseek-r1-distill-llama-70b<br/>━━━━━━━━━━━━<br/>Outputs: decision"]
    
    Conv["Conversation<br/>━━━━━━━━━━━━<br/>Logs all agent interactions<br/>with timestamps"]
    
    Output["Output<br/>━━━━━━━━━━━━<br/>Format: list/dict/str<br/>Contains full conversation history"]
    
    Input --> Director
    Director -->|"thesis + market_data"| Quant
    Quant -->|"analysis"| Risk
    Risk -->|"risk_assessment"| Exec
    Exec -->|"order"| Decision
    
    Director -.->|"add_message()"| Conv
    Quant -.->|"add()"| Conv
    Risk -.->|"add()"| Conv
    Exec -.->|"add()"| Conv
    Decision -.->|"add()"| Conv
    
    Decision --> Output
    Conv --> Output
```

**Sources:** [autohedge/main.py:477-582]()

### Agent Configuration

Each agent is instantiated as a `swarms.Agent` object with specific configuration parameters. All agents in the pipeline use the same LLM model but with different system prompts.

| Agent | System Prompt | Agent Name | Model | Max Loops |
|-------|--------------|------------|-------|-----------|
| TradingDirector | [autohedge/main.py:13-28]() | `"Trading-Director"` | `"groq/deepseek-r1-distill-llama-70b"` | 1 |
| QuantAnalyst | [autohedge/main.py:32-45]() | `"Quant-Analyst"` | `"groq/deepseek-r1-distill-llama-70b"` | 1 |
| RiskManager | [autohedge/main.py:123-156]() | `"Risk-Manager"` | `"groq/deepseek-r1-distill-llama-70b"` | 1 |
| ExecutionAgent | [autohedge/main.py:191-207]() | `"Execution-Agent"` | `"groq/deepseek-r1-distill-llama-70b"` | 1 |

**Sources:** [autohedge/main.py:264-272](), [autohedge/main.py:370-378](), [autohedge/main.py:161-169](), [autohedge/main.py:212-220]()

---

## AutoHedge Main Orchestrator

The `AutoHedge` class serves as the main entry point and orchestrator for the trading system. It manages the complete lifecycle of trading analysis from initialization through execution.

### Initialization Process

The `__init__` method instantiates all agent classes and sets up the logging infrastructure:

```mermaid
graph LR
    Init["AutoHedge.__init__()"]
    
    DirCreate["Create output directory<br/>Path.mkdir(exist_ok=True)"]
    
    InstDir["Instantiate TradingDirector<br/>stocks, output_dir"]
    
    InstQuant["Instantiate QuantAnalyst<br/>output_dir"]
    
    InstRisk["Instantiate RiskManager<br/>no params"]
    
    InstExec["Instantiate ExecutionAgent<br/>no params"]
    
    CreateLogs["Create AutoHedgeOutputMain<br/>name, description, stocks"]
    
    CreateConv["Create Conversation<br/>time_enabled=True"]
    
    Init --> DirCreate
    DirCreate --> InstDir
    InstDir --> InstQuant
    InstQuant --> InstRisk
    InstRisk --> InstExec
    InstExec --> CreateLogs
    CreateLogs --> CreateConv
```

**Sources:** [autohedge/main.py:435-475]()

### Trading Cycle Execution

The `run()` method orchestrates a complete trading cycle. The method iterates through each stock and executes the sequential agent pipeline:

```mermaid
sequenceDiagram
    participant Client
    participant AH as AutoHedge.run()
    participant Conv as Conversation
    participant Dir as TradingDirector
    participant Tickr as TickrAgent
    participant Quant as QuantAnalyst
    participant Risk as RiskManager
    participant Exec as ExecutionAgent
    
    Client->>AH: run(task="Analyze NVDA...")
    AH->>Conv: add(role="user", content=task)
    
    loop for each stock in stocks
        AH->>Dir: generate_thesis(task, stock)
        Dir->>Tickr: run("Analyze market...")
        Tickr-->>Dir: market_data
        Dir->>Dir: director_agent.run(prompt)
        Dir-->>AH: thesis, market_data
        AH->>Conv: add_message(Director, thesis)
        
        AH->>Quant: analyze(stock+market_data, thesis)
        Quant->>Quant: quant_agent.run(prompt)
        Quant-->>AH: analysis
        AH->>Conv: add(Quant, analysis)
        
        AH->>Risk: assess_risk(stock+market_data, thesis, analysis)
        Risk->>Risk: risk_agent.run(prompt)
        Risk-->>AH: risk_assessment
        AH->>Conv: add(Risk, risk_assessment)
        
        AH->>Exec: generate_order(stock, thesis, risk_assessment)
        Exec->>Exec: execution_agent.run(prompt)
        Exec-->>AH: order
        AH->>Conv: add(Exec, order)
        
        AH->>Dir: make_decision(order+market_data+risk, thesis)
        Dir->>Dir: director_agent.run(prompt)
        Dir-->>AH: decision
        AH->>Conv: add(Director, decision)
    end
    
    AH->>Conv: return_messages_as_list/dict/str()
    Conv-->>AH: formatted_output
    AH-->>Client: output
```

**Sources:** [autohedge/main.py:477-582]()

### Key Method: run()

The `run()` method implementation follows this structure:

1. **Initialization** [autohedge/main.py:489-490](): Add user task to conversation log
2. **Stock Iteration** [autohedge/main.py:493](): Loop through each stock in the portfolio
3. **Thesis Generation** [autohedge/main.py:497-504](): Director generates trading thesis using TickrAgent for market data
4. **Quantitative Analysis** [autohedge/main.py:507-521](): Quant agent performs technical analysis
5. **Risk Assessment** [autohedge/main.py:524-530](): Risk manager evaluates position sizing and exposure
6. **Order Generation** [autohedge/main.py:533-539](): Execution agent creates structured order
7. **Final Decision** [autohedge/main.py:544-550](): Director makes execute/reject decision
8. **Output Formatting** [autohedge/main.py:571-578](): Convert conversation to requested format

**Sources:** [autohedge/main.py:477-582]()

---

## Data Models and Output Structures

The system uses Pydantic models for structured data output and type validation.

### AutoHedgeOutput Model

This model represents the analysis result for a single stock:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `id` | `str` | `uuid.uuid4().hex` | Unique identifier for this analysis |
| `thesis` | `Optional[str]` | `None` | Trading thesis generated by Director |
| `risk_assessment` | `Optional[str]` | `None` | Risk analysis from Risk Manager |
| `order` | `Optional[str]` | `None` | Trade order from Execution Agent |
| `decision` | `str` | `None` | Final execute/reject decision from Director |
| `timestamp` | `str` | `datetime.now().isoformat()` | ISO 8601 timestamp |
| `current_stock` | `str` | - | Stock ticker being analyzed |

**Sources:** [autohedge/main.py:102-110]()

### AutoHedgeOutputMain Model

This model wraps multiple stock analyses:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `name` | `Optional[str]` | `None` | Trading system name |
| `description` | `Optional[str]` | `None` | System description |
| `id` | `str` | `uuid.uuid4().hex` | Unique identifier for batch |
| `stocks` | `Optional[list]` | `None` | List of stock tickers analyzed |
| `task` | `Optional[str]` | `None` | Task description |
| `timestamp` | `str` | `datetime.now().isoformat()` | Batch timestamp |
| `logs` | `List[AutoHedgeOutput]` | `None` | List of individual stock analyses |

**Sources:** [autohedge/main.py:112-119]()

---

## Conversation Logging System

The system uses the `swarms.Conversation` class to maintain an auditable log of all agent interactions. This provides transparency and enables debugging of the decision-making process.

### Conversation Integration

```mermaid
graph TB
    Init["AutoHedge.__init__()<br/>━━━━━━━━━━━━<br/>self.conversation = Conversation(time_enabled=True)"]
    
    UserTask["run() method starts<br/>━━━━━━━━━━━━<br/>conversation.add(role='user', content=task)"]
    
    DirMsg["Director generates thesis<br/>━━━━━━━━━━━━<br/>conversation.add_message(role=director.agent_name, content=thesis)"]
    
    QuantMsg["Quant performs analysis<br/>━━━━━━━━━━━━<br/>conversation.add(role=quant.agent_name, content=analysis)"]
    
    RiskMsg["Risk assesses exposure<br/>━━━━━━━━━━━━<br/>conversation.add(role=risk.agent_name, content=risk_assessment)"]
    
    ExecMsg["Execution generates order<br/>━━━━━━━━━━━━<br/>conversation.add(role=execution.agent_name, content=order)"]
    
    DecisionMsg["Director makes decision<br/>━━━━━━━━━━━━<br/>conversation.add(role=director.agent_name, content=decision)"]
    
    Output["Output formatting<br/>━━━━━━━━━━━━<br/>conversation.return_messages_as_list()<br/>or return_messages_as_dictionary()<br/>or return_history_as_string()"]
    
    Init --> UserTask
    UserTask --> DirMsg
    DirMsg --> QuantMsg
    QuantMsg --> RiskMsg
    RiskMsg --> ExecMsg
    ExecMsg --> DecisionMsg
    DecisionMsg --> Output
```

**Sources:** [autohedge/main.py:475](), [autohedge/main.py:490](), [autohedge/main.py:501-550](), [autohedge/main.py:571-578]()

### Output Format Options

The `run()` method supports three output formats controlled by the `output_type` parameter:

| Output Type | Method | Return Format | Use Case |
|-------------|--------|---------------|----------|
| `"list"` | `conversation.return_messages_as_list()` | List of message dictionaries | Programmatic processing |
| `"dict"` | `conversation.return_messages_as_dictionary()` | Nested dictionary structure | API responses |
| `"str"` | `conversation.return_history_as_string()` | Formatted string | Human-readable logs |

**Sources:** [autohedge/main.py:443](), [autohedge/main.py:571-578]()

---

## External Dependencies and Integration

The core trading system depends on two critical external services:

### TickrAgent Integration

The `TradingDirector` instantiates a `TickrAgent` for each thesis generation to fetch real-time market data:

```mermaid
graph LR
    TradDir["TradingDirector.generate_thesis()"]
    
    CreateTickr["Create TickrAgent<br/>━━━━━━━━━━━━<br/>stocks=[stock]<br/>max_loops=1<br/>workers=10<br/>retry_attempts=1<br/>context_length=16000"]
    
    FetchData["tickr.run()<br/>━━━━━━━━━━━━<br/>Fetch market data for stock<br/>from Coinbase, Binance, Yahoo"]
    
    UseData["market_data passed to<br/>director_agent.run()<br/>━━━━━━━━━━━━<br/>Combined with task and stock"]
    
    TradDir --> CreateTickr
    CreateTickr --> FetchData
    FetchData --> UseData
```

**Sources:** [autohedge/main.py:293-314]()

### Swarms Agent Framework

Each specialized agent uses the `swarms.Agent` class, which provides:
- LLM integration (OpenAI API)
- Conversation management
- Logging to Swarms World API
- Model configuration and prompting

The agent configuration is consistent across all agents:
- `model_name`: `"groq/deepseek-r1-distill-llama-70b"`
- `output_type`: `"str"`
- `max_loops`: `1` (single-shot inference)
- `verbose`: `True` (detailed logging)
- `context_length`: `16000` tokens

**Sources:** [autohedge/main.py:264-272](), [autohedge/main.py:370-378](), [autohedge/main.py:161-169](), [autohedge/main.py:212-220]()

---

## Error Handling and Logging

The system uses `loguru` for comprehensive logging throughout the trading cycle.

### Logging Points

| Location | Logger Call | Purpose |
|----------|-------------|---------|
| [autohedge/main.py:263]() | `logger.info("Initializing Trading Director")` | Director initialization |
| [autohedge/main.py:291]() | `logger.info(f"Generating thesis for {stock}")` | Thesis generation start |
| [autohedge/main.py:317-320]() | `logger.error(f"Error generating thesis...")` | Thesis generation error |
| [autohedge/main.py:369]() | `logger.info("Initializing Quant Analyst")` | Quant initialization |
| [autohedge/main.py:391]() | `logger.info(f"Performing quant analysis for {stock}")` | Quant analysis start |
| [autohedge/main.py:416-419]() | `logger.error(f"Error in quant analysis...")` | Quant analysis error |
| [autohedge/main.py:463]() | `logger.info("Initializing Automated Trading System")` | AutoHedge initialization |
| [autohedge/main.py:489]() | `logger.info("Starting trading cycle")` | Trading cycle start |
| [autohedge/main.py:494]() | `logger.info(f"Processing {stock}")` | Stock processing start |
| [autohedge/main.py:581-582]() | `logger.error(f"Error in trading cycle...")` | Trading cycle error |

**Sources:** [autohedge/main.py:6](), [autohedge/main.py:263-582]()

### Error Propagation

All methods use `try-except` blocks with error logging followed by `raise` to propagate exceptions up the call stack. This ensures errors are logged at their source while allowing higher-level handlers to manage recovery.

**Sources:** [autohedge/main.py:301-320](), [autohedge/main.py:392-419](), [autohedge/main.py:492-582]()

---

## Configuration and Customization

The `AutoHedge` class accepts multiple configuration parameters at initialization:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `stocks` | `List[str]` | Required | List of stock tickers to analyze |
| `name` | `str` | `"autohedge"` | Trading system identifier |
| `description` | `str` | `"fully autonomous hedgefund"` | System description |
| `output_dir` | `str` | `"outputs"` | Directory for storing outputs |
| `output_file_path` | `str` | `None` | Specific output file path |
| `strategy` | `str` | `None` | Trading strategy identifier |
| `output_type` | `str` | `"list"` | Output format: `"list"`, `"dict"`, or `"str"` |

**Sources:** [autohedge/main.py:435-462]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the AutoHedge core trading system, focusing on the multi-agent pipeline design, component responsibilities, and how agents collaborate to produce trading decisions. 

For a step-by-step walkthrough of how a trading cycle executes, see [Trading Cycle Flow](#3.2). For details on individual agent implementations and their system prompts, see sections [3.3](#3.3) through [3.6](#3.6). For information on deployment modes and usage patterns, see [Usage Modes](#4). For external integration points, see [External Integrations](#5).

## Sequential Multi-Agent Pipeline

AutoHedge implements a **sequential processing pipeline** where specialized AI agents analyze trading opportunities in a fixed order. Each agent receives the output of the previous agent as input, building upon prior analysis to produce progressively refined trading decisions.

### Pipeline Flow Diagram

```mermaid
graph LR
    Input["Task + Stock List"]
    Director["TradingDirector<br/>generate_thesis()"]
    Quant["QuantAnalyst<br/>analyze()"]
    Risk["RiskManager<br/>assess_risk()"]
    Exec["ExecutionAgent<br/>generate_order()"]
    Decision["Final Decision<br/>make_decision()"]
    
    Input --> Director
    Director --> Quant
    Quant --> Risk
    Risk --> Exec
    Exec --> Decision
```

**Sources:** [autohedge/main.py:477-583]()

The pipeline ensures that:
1. Market data is fetched first by `TradingDirector`
2. Technical analysis by `QuantAnalyst` validates the trading thesis
3. Risk assessment by `RiskManager` determines position sizing
4. Order generation by `ExecutionAgent` creates executable trade parameters
5. Final decision by `TradingDirector` approves or rejects execution

## The AutoHedge Class

The `AutoHedge` class serves as the **main orchestrator** that manages the trading cycle and coordinates all agents.

### Class Structure

```mermaid
classDiagram
    class AutoHedge {
        +String name
        +String description
        +List~str~ stocks
        +Path output_dir
        +String strategy
        +String output_type
        +TradingDirector director
        +QuantAnalyst quant
        +RiskManager risk
        +ExecutionAgent execution
        +Conversation conversation
        +AutoHedgeOutputMain logs
        +run(task) Object
    }
    
    class TradingDirector {
        +Agent director_agent
        +TickrAgent tickr
        +generate_thesis(task, stock) tuple
        +make_decision(task, thesis) str
    }
    
    class QuantAnalyst {
        +Agent quant_agent
        +Path output_dir
        +analyze(stock, thesis) str
    }
    
    class RiskManager {
        +Agent risk_agent
        +assess_risk(stock, thesis, analysis) str
    }
    
    class ExecutionAgent {
        +Agent execution_agent
        +generate_order(stock, thesis, risk) str
    }
    
    AutoHedge --> TradingDirector
    AutoHedge --> QuantAnalyst
    AutoHedge --> RiskManager
    AutoHedge --> ExecutionAgent
```

**Sources:** [autohedge/main.py:422-475](), [autohedge/main.py:242-255](), [autohedge/main.py:356-367](), [autohedge/main.py:159-169](), [autohedge/main.py:210-220]()

### Initialization

The `AutoHedge` class initializes all four agents during instantiation:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stocks` | `List[str]` | Required | List of stock tickers to analyze |
| `name` | `str` | `"autohedge"` | System identifier |
| `description` | `str` | `"fully autonomous hedgefund"` | System description |
| `output_dir` | `str` | `"outputs"` | Directory for output files |
| `output_type` | `str` | `"list"` | Format: `"list"`, `"dict"`, or `"str"` |

**Sources:** [autohedge/main.py:435-475]()

### Run Method

The `run()` method executes one complete trading cycle for all stocks in the portfolio. It processes each stock sequentially through the agent pipeline:

```mermaid
sequenceDiagram
    participant AH as "AutoHedge.run()"
    participant Conv as "Conversation"
    participant Dir as "director.generate_thesis()"
    participant Q as "quant.analyze()"
    participant R as "risk.assess_risk()"
    participant E as "execution.generate_order()"
    participant Dec as "director.make_decision()"
    
    AH->>Conv: Add user task
    loop For each stock
        AH->>Dir: Generate thesis + market data
        Dir-->>Conv: Log thesis
        AH->>Q: Analyze(stock, thesis)
        Q-->>Conv: Log analysis
        AH->>R: Assess risk(stock, thesis, analysis)
        R-->>Conv: Log risk assessment
        AH->>E: Generate order(stock, thesis, risk)
        E-->>Conv: Log order
        AH->>Dec: Make final decision
        Dec-->>Conv: Log decision
    end
    AH-->>AH: Return conversation history
```

**Sources:** [autohedge/main.py:477-583]()

## Agent Components

Each agent is a specialized `Agent` instance from the Swarms framework, configured with a unique system prompt and model.

### Agent Configuration Table

| Agent | Class | System Prompt Variable | Model | Max Loops | Context Length |
|-------|-------|----------------------|-------|-----------|----------------|
| Trading Director | `TradingDirector` | `DIRECTOR_PROMPT` | `groq/deepseek-r1-distill-llama-70b` | 1 | 16000 |
| Quant Analyst | `QuantAnalyst` | `QUANT_PROMPT` | `groq/deepseek-r1-distill-llama-70b` | 1 | 16000 |
| Risk Manager | `RiskManager` | `RISK_PROMPT` | `groq/deepseek-r1-distill-llama-70b` | 1 | 16000 |
| Execution Agent | `ExecutionAgent` | `EXECUTION_PROMPT` | `groq/deepseek-r1-distill-llama-70b` | 1 | 16000 |

**Sources:** [autohedge/main.py:264-272](), [autohedge/main.py:370-378](), [autohedge/main.py:161-169](), [autohedge/main.py:212-220]()

### TradingDirector

The `TradingDirector` class initiates the pipeline by:
1. Fetching market data via `TickrAgent`
2. Generating a comprehensive trading thesis
3. Making final execute/reject decisions

**Key Methods:**
- `generate_thesis(task, stock)` → Returns `(thesis: str, market_data: str)`
- `make_decision(task, thesis)` → Returns `decision: str`

**Sources:** [autohedge/main.py:242-354]()

### QuantAnalyst

The `QuantAnalyst` class performs technical and statistical analysis:
1. Evaluates technical indicators (RSI, moving averages, Bollinger Bands)
2. Identifies statistical patterns (mean reversion, momentum)
3. Calculates probability scores for trade success

**Key Method:**
- `analyze(stock, thesis)` → Returns `analysis: str` with technical scores

**Sources:** [autohedge/main.py:356-420]()

### RiskManager

The `RiskManager` class assesses risk exposure:
1. Determines optimal position sizing
2. Calculates maximum drawdown risk
3. Evaluates market risk factors (volatility, liquidity)

**Key Method:**
- `assess_risk(stock, thesis, quant_analysis)` → Returns `assessment: str`

**Sources:** [autohedge/main.py:159-188]()

### ExecutionAgent

The `ExecutionAgent` class generates executable trade orders:
1. Defines order parameters (type, quantity, price)
2. Sets entry/exit levels
3. Specifies stop loss and take profit points

**Key Method:**
- `generate_order(stock, thesis, risk_assessment)` → Returns `order: str`

**Sources:** [autohedge/main.py:210-240]()

## Data Models and Communication

### Conversation Logging

All agent interactions are logged to a `Conversation` object from the Swarms framework, which provides an auditable decision trail.

```mermaid
graph TB
    Conv["Conversation<br/>(time_enabled=True)"]
    User["User Task"]
    Dir["Director Messages"]
    Quant["Quant Messages"]
    Risk["Risk Messages"]
    Exec["Execution Messages"]
    
    User --> Conv
    Dir --> Conv
    Quant --> Conv
    Risk --> Conv
    Exec --> Conv
    
    Conv --> List["return_messages_as_list()"]
    Conv --> Dict["return_messages_as_dictionary()"]
    Conv --> Str["return_history_as_string()"]
```

**Sources:** [autohedge/main.py:475](), [autohedge/main.py:490-582]()

### Output Models

The system uses Pydantic models for structured output:

**`AutoHedgeOutput`** - Per-stock analysis results:
```python
id: str                    # Unique identifier (UUID hex)
thesis: Optional[str]      # Trading thesis from Director
risk_assessment: Optional[str]  # Risk analysis
order: Optional[str]       # Generated order details
decision: str              # Execute/reject decision
timestamp: str             # ISO format timestamp
current_stock: str         # Ticker symbol
```

**`AutoHedgeOutputMain`** - Complete system output:
```python
name: Optional[str]        # System name
description: Optional[str] # System description
id: str                    # Unique identifier
stocks: Optional[list]     # List of analyzed tickers
task: Optional[str]        # User task
timestamp: str             # ISO format timestamp
logs: List[AutoHedgeOutput] # Per-stock results
```

**Sources:** [autohedge/main.py:102-120]()

### Output Format Control

The `output_type` parameter controls the conversation output format:

| `output_type` | Return Method | Description |
|---------------|--------------|-------------|
| `"list"` | `return_messages_as_list()` | List of message dictionaries |
| `"dict"` | `return_messages_as_dictionary()` | Nested dictionary structure |
| `"str"` | `return_history_as_string()` | Plain text conversation history |

**Sources:** [autohedge/main.py:571-578]()

## External Dependencies

The core system integrates with three critical external dependencies:

### Dependency Architecture

```mermaid
graph TB
    subgraph "AutoHedge Core"
        AH["AutoHedge"]
        Dir["TradingDirector"]
        Agents["All Agent Classes"]
    end
    
    subgraph "Swarms Framework"
        Agent["Agent<br/>(swarms.Agent)"]
        Conv["Conversation<br/>(swarms.Conversation)"]
    end
    
    subgraph "Market Data"
        Tickr["TickrAgent<br/>(tickr_agent.main.TickrAgent)"]
    end
    
    subgraph "LLM Provider"
        OpenAI["OpenAI API<br/>groq/deepseek-r1-distill-llama-70b"]
    end
    
    Dir --> Tickr
    Agents --> Agent
    AH --> Conv
    Agent --> OpenAI
```

**Sources:** [autohedge/main.py:1-10](), [autohedge/main.py:264-272](), [autohedge/main.py:292-299]()

### Swarms Framework

All agents inherit from `swarms.Agent`, which provides:
- LLM orchestration and prompt management
- Output type handling
- Conversation logging
- Agent state management

**Import:** `from swarms import Agent, Conversation`

**Sources:** [autohedge/main.py:8]()

### TickrAgent

The `TradingDirector` instantiates a `TickrAgent` for market data collection:

```python
self.tickr = TickrAgent(
    stocks=[stock],
    max_loops=1,
    workers=10,
    retry_attempts=1,
    context_length=16000,
)
```

**Import:** `from tickr_agent.main import TickrAgent`

**Sources:** [autohedge/main.py:9](), [autohedge/main.py:293-299]()

### OpenAI API

All agents use the model `"groq/deepseek-r1-distill-llama-70b"` through the Swarms framework's integration with OpenAI-compatible APIs. The Swarms `Agent` class handles the API communication.

**Sources:** [autohedge/main.py:267](), [autohedge/main.py:373](), [autohedge/main.py:164](), [autohedge/main.py:215]()

## Agent System Prompts

Each agent is configured with a specialized system prompt that defines its role and responsibilities:

| Agent | Prompt Variable | Lines | Key Responsibilities |
|-------|----------------|-------|---------------------|
| Director | `DIRECTOR_PROMPT` | [13-28]() | Market analysis, thesis generation, coordination, trade decisions |
| Quant | `QUANT_PROMPT` | [32-45]() | Technical indicators, statistical patterns, risk metrics, probability scores |
| Risk | `RISK_PROMPT` | [123-156]() | Position sizing, drawdown calculation, market risk assessment |
| Execution | `EXECUTION_PROMPT` | [191-207]() | Order parameters, entry/exit levels, order types, time constraints |

**Sources:** [autohedge/main.py:13-207]()

Each prompt is injected into the respective `Agent` instance via the `system_prompt` parameter during initialization, defining the agent's behavior and response format.

---

For detailed information on how these components execute during a trading cycle, see [Trading Cycle Flow](#3.2). For individual agent implementation details, see sections [3.3](#3.3) through [3.6](#3.6).

---

# Page: Trading Cycle Flow

# Trading Cycle Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



## Purpose and Scope

This document provides a detailed walkthrough of a complete trading cycle execution in AutoHedge, from task input through sequential agent processing to final output. It explains the orchestration logic, data flow between agents, conversation logging, and output formatting.

For information about the individual agent responsibilities and system prompts, see [Trading Director Agent](#3.3), [Quant Analyst Agent](#3.4), [Risk Manager Agent](#3.5), and [Execution Agent](#3.6). For the overall system architecture, see [Architecture Overview](#3.1). For output data model specifications, see [Data Models and Output Format](#3.7).

---

## Trading Cycle Overview

The AutoHedge trading cycle is implemented in the `AutoHedge.run()` method and executes a sequential pipeline for each stock in the portfolio. The cycle follows a strict order: **Thesis Generation → Quantitative Analysis → Risk Assessment → Order Generation → Final Decision**.

### Complete Trading Cycle Sequence

```mermaid
sequenceDiagram
    participant User
    participant AutoHedge as "AutoHedge.run()"
    participant Conv as "Conversation"
    participant Director as "TradingDirector"
    participant Tickr as "TickrAgent"
    participant Quant as "QuantAnalyst"
    participant Risk as "RiskManager"
    participant Exec as "ExecutionAgent"

    User->>AutoHedge: "run(task, stocks)"
    activate AutoHedge
    
    AutoHedge->>Conv: "add(role='user', content=task)"
    
    loop "For each stock in self.stocks"
        AutoHedge->>Director: "generate_thesis(task, stock)"
        activate Director
        Director->>Tickr: "run('Analyze market conditions')"
        Tickr-->>Director: "market_data"
        Director->>Director: "director_agent.run(prompt)"
        Director-->>AutoHedge: "thesis, market_data"
        deactivate Director
        
        AutoHedge->>Conv: "add_message(role='Trading-Director', content=thesis)"
        
        AutoHedge->>Quant: "analyze(stock, thesis)"
        activate Quant
        Quant->>Quant: "quant_agent.run(prompt)"
        Quant-->>AutoHedge: "analysis"
        deactivate Quant
        
        AutoHedge->>Conv: "add(role='Quant-Analyst', content=analysis)"
        
        AutoHedge->>Risk: "assess_risk(stock, thesis, analysis)"
        activate Risk
        Risk->>Risk: "risk_agent.run(prompt)"
        Risk-->>AutoHedge: "risk_assessment"
        deactivate Risk
        
        AutoHedge->>Conv: "add(role='Risk-Manager', content=risk_assessment)"
        
        AutoHedge->>Exec: "generate_order(stock, thesis, risk_assessment)"
        activate Exec
        Exec->>Exec: "execution_agent.run(prompt)"
        Exec-->>AutoHedge: "order"
        deactivate Exec
        
        AutoHedge->>Conv: "add(role='Execution-Agent', content=order)"
        
        AutoHedge->>Director: "make_decision(order, thesis)"
        activate Director
        Director->>Director: "director_agent.run(prompt)"
        Director-->>AutoHedge: "decision"
        deactivate Director
        
        AutoHedge->>Conv: "add(role='Trading-Director', content=decision)"
    end
    
    AutoHedge->>Conv: "return_messages_as_list()"
    Conv-->>AutoHedge: "conversation_history"
    AutoHedge-->>User: "conversation_history"
    deactivate AutoHedge
```

**Sources:** [autohedge/main.py:477-582]()

---

## Detailed Step-by-Step Flow

### Input Phase

The trading cycle begins when `AutoHedge.run(task)` is invoked with a natural language task description. The method accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `task` | `str` | Natural language trading task (e.g., "Analyze NVDA for $500k allocation") |
| `*args` | Variable | Additional positional arguments |
| `**kwargs` | Dict | Additional keyword arguments |

The system immediately logs the task to the conversation object:

```python
self.conversation.add(role="user", content=f"Task: {task}")
```

**Sources:** [autohedge/main.py:477-490]()

---

### Phase 1: Thesis Generation

```mermaid
flowchart TB
    Start["AutoHedge.run()"] --> Loop["for stock in self.stocks"]
    Loop --> GenThesis["director.generate_thesis(task, stock)"]
    
    GenThesis --> InitTickr["TickrAgent(stocks=[stock])"]
    InitTickr --> FetchData["tickr.run('Analyze market conditions')"]
    FetchData --> BuildPrompt["Build prompt with task + stock + market_data"]
    BuildPrompt --> RunDirector["director_agent.run(prompt)"]
    RunDirector --> Return["Return (thesis, market_data)"]
    
    Return --> LogConv["conversation.add_message(role='Trading-Director')"]
    LogConv --> NextPhase["Proceed to Quant Analysis"]
```

The thesis generation phase is orchestrated by the `TradingDirector` class:

1. **TickrAgent Initialization**: A `TickrAgent` instance is created for the specific stock with configuration:
   - `stocks=[stock]`
   - `max_loops=1`
   - `workers=10`
   - `retry_attempts=1`
   - `context_length=16000`

2. **Market Data Retrieval**: `TickrAgent.run()` fetches real-time market data including price, volume, technical indicators, and market context.

3. **Prompt Construction**: The Director constructs a prompt combining:
   - User's original task
   - Stock ticker symbol
   - Retrieved market data

4. **Thesis Generation**: The `director_agent` (a Swarms `Agent` with system prompt `DIRECTOR_PROMPT`) processes the prompt using the `groq/deepseek-r1-distill-llama-70b` model.

5. **Conversation Logging**: The thesis and market data are added to the conversation with role `Trading-Director`.

**Sources:** [autohedge/main.py:242-325](), [autohedge/main.py:497-504]()

---

### Phase 2: Quantitative Analysis

```mermaid
flowchart TB
    Input["thesis, market_data from Phase 1"] --> BuildPrompt["Build prompt with stock + market_data + thesis"]
    BuildPrompt --> Quant["quant.analyze(stock + market_data, thesis)"]
    
    Quant --> Prompt["Prompt includes:<br/>- Stock ticker<br/>- Director's thesis<br/>- Expected output format"]
    Prompt --> RunQuant["quant_agent.run(prompt)"]
    RunQuant --> Return["Return analysis string"]
    
    Return --> LogConv["conversation.add(role='Quant-Analyst')"]
    LogConv --> NextPhase["Proceed to Risk Assessment"]
```

The `QuantAnalyst.analyze()` method receives the thesis and performs technical evaluation:

1. **Input Aggregation**: The stock ticker is concatenated with market data (`stock + market_data`) for context enrichment.

2. **Prompt Structure**: The prompt includes:
   - Stock ticker symbol
   - Complete thesis from the Director
   - Expected output format with technical scores:
     - `technical_score` (0-1)
     - `volume_score` (0-1)
     - `trend_strength` (0-1)
     - `volatility` (float)
     - `probability_score` (0-1)
     - `key_levels` (support, resistance, pivot)

3. **Agent Execution**: The `quant_agent` (using `QUANT_PROMPT` and `groq/deepseek-r1-distill-llama-70b`) generates quantitative analysis.

4. **Conversation Logging**: Analysis is added with role `Quant-Analyst`.

**Sources:** [autohedge/main.py:356-419](), [autohedge/main.py:507-521]()

---

### Phase 3: Risk Assessment

```mermaid
flowchart TB
    Input["thesis, analysis from Phase 2"] --> Risk["risk.assess_risk(stock + market_data, thesis, analysis)"]
    
    Risk --> BuildPrompt["Build prompt with:<br/>- Stock<br/>- Thesis<br/>- Quant Analysis"]
    BuildPrompt --> Specify["Specify required outputs:<br/>1. Position size<br/>2. Drawdown risk<br/>3. Market exposure<br/>4. Risk score"]
    Specify --> RunRisk["risk_agent.run(prompt)"]
    RunRisk --> Return["Return risk_assessment string"]
    
    Return --> LogConv["conversation.add(role='Risk-Manager')"]
    LogConv --> NextPhase["Proceed to Order Generation"]
```

The `RiskManager.assess_risk()` method evaluates trade risks:

1. **Input Context**: Receives concatenated stock data, thesis, and quantitative analysis.

2. **Risk Prompt**: Constructs a prompt requesting specific risk metrics:
   - Recommended position size
   - Maximum drawdown risk
   - Market risk exposure
   - Overall risk score (0-1)

3. **Agent Execution**: The `risk_agent` (using `RISK_PROMPT` and `groq/deepseek-r1-distill-llama-70b`) performs risk evaluation.

4. **Conversation Logging**: Risk assessment is added with role `Risk-Manager`.

**Sources:** [autohedge/main.py:159-187](), [autohedge/main.py:524-530]()

---

### Phase 4: Order Generation

```mermaid
flowchart TB
    Input["thesis, risk_assessment from Phase 3"] --> Exec["execution.generate_order(stock, thesis, risk_assessment)"]
    
    Exec --> BuildPrompt["Build prompt with:<br/>- Stock<br/>- Thesis<br/>- Risk Assessment"]
    BuildPrompt --> Specify["Specify order parameters:<br/>1. Order type<br/>2. Quantity<br/>3. Entry price<br/>4. Stop loss<br/>5. Take profit<br/>6. Time in force"]
    Specify --> RunExec["execution_agent.run(prompt)"]
    RunExec --> Convert["Convert order to string"]
    Convert --> Return["Return order string"]
    
    Return --> LogConv["conversation.add(role='Execution-Agent')"]
    LogConv --> NextPhase["Proceed to Final Decision"]
```

The `ExecutionAgent.generate_order()` method creates structured trade orders:

1. **Input Aggregation**: Combines stock ticker, thesis, and risk assessment.

2. **Order Specification**: Prompts for exact execution parameters:
   - Order type (market/limit)
   - Quantity based on position sizing
   - Entry price
   - Stop loss level
   - Take profit target
   - Time in force constraints

3. **Agent Execution**: The `execution_agent` (using `EXECUTION_PROMPT` and `groq/deepseek-r1-distill-llama-70b`) generates the order.

4. **String Conversion**: Order is converted to string format for consistency.

5. **Conversation Logging**: Order is added with role `Execution-Agent`.

**Sources:** [autohedge/main.py:210-239](), [autohedge/main.py:533-541]()

---

### Phase 5: Final Decision

```mermaid
flowchart TB
    Input["order, market_data, risk_assessment, thesis"] --> Aggregate["Concatenate all context:<br/>order + market_data + risk_assessment"]
    Aggregate --> Decision["director.make_decision(context, thesis)"]
    
    Decision --> Prompt["Prompt: 'According to thesis,<br/>should we execute this order?'"]
    Prompt --> RunDirector["director_agent.run(prompt)"]
    RunDirector --> Return["Return decision string"]
    
    Return --> LogConv["conversation.add(role='Trading-Director')"]
    LogConv --> NextStock["Continue to next stock or finalize"]
```

The final decision phase gives the Director ultimate authority:

1. **Context Aggregation**: Combines order details, market data, and risk assessment into a single context string.

2. **Decision Prompt**: Asks the Director: "According to the thesis, should we execute this order?"

3. **Agent Execution**: The `director_agent` evaluates all information and makes an execute/reject decision.

4. **Conversation Logging**: Decision is added with role `Trading-Director`.

**Sources:** [autohedge/main.py:322-325](), [autohedge/main.py:544-550]()

---

## Multi-Stock Processing

### Stock Iteration Logic

```mermaid
flowchart LR
    Start["Start run()"] --> InitVars["Initialize conversation<br/>logs = []"]
    InitVars --> Loop["for stock in self.stocks"]
    
    Loop --> Process["Execute 5-phase pipeline<br/>for current stock"]
    Process --> LogStock["Log all agent outputs<br/>for this stock"]
    LogStock --> CheckMore{"More stocks?"}
    
    CheckMore -->|"Yes"| Loop
    CheckMore -->|"No"| Return["Return conversation history"]
```

The system processes stocks sequentially, not in parallel. Each stock goes through the complete 5-phase pipeline before moving to the next:

**Processing Order:**
```
Stock 1: Thesis → Quant → Risk → Execution → Decision
Stock 2: Thesis → Quant → Risk → Execution → Decision
Stock 3: Thesis → Quant → Risk → Execution → Decision
...
```

This sequential approach ensures:
- Complete agent context for each stock
- Organized conversation history
- Easier debugging and auditing
- Prevention of context contamination between stocks

**Sources:** [autohedge/main.py:493-550]()

---

## Data Structures and State Management

### Conversation Object

The `Conversation` object (from Swarms framework) maintains the complete dialogue history:

```mermaid
flowchart TB
    Init["Conversation(time_enabled=True)"] --> Add1["add(role='user', content=task)"]
    Add1 --> Add2["add_message(role='Trading-Director', content=thesis)"]
    Add2 --> Add3["add(role='Quant-Analyst', content=analysis)"]
    Add3 --> Add4["add(role='Risk-Manager', content=risk_assessment)"]
    Add4 --> Add5["add(role='Execution-Agent', content=order)"]
    Add5 --> Add6["add(role='Trading-Director', content=decision)"]
    Add6 --> Return["return_messages_as_list/dict/str()"]
```

**Conversation Methods Used:**

| Method | Purpose | Location |
|--------|---------|----------|
| `add(role, content)` | Add message with role identifier | [autohedge/main.py:490]() |
| `add_message(role, content)` | Alternative message addition method | [autohedge/main.py:501-504]() |
| `return_messages_as_list()` | Return conversation as list of messages | [autohedge/main.py:572]() |
| `return_messages_as_dictionary()` | Return conversation as dictionary | [autohedge/main.py:574-576]() |
| `return_history_as_string()` | Return conversation as formatted string | [autohedge/main.py:578]() |

**Sources:** [autohedge/main.py:475](), [autohedge/main.py:571-579]()

---

### Output Type Configuration

The system supports three output formats controlled by `self.output_type`:

| Output Type | Method Called | Use Case |
|-------------|---------------|----------|
| `"list"` (default) | `conversation.return_messages_as_list()` | Programmatic processing, API responses |
| `"dict"` | `conversation.return_messages_as_dictionary()` | Structured data access, JSON export |
| `"str"` | `conversation.return_history_as_string()` | Human-readable logs, debugging |

**Sources:** [autohedge/main.py:443](), [autohedge/main.py:571-579]()

---

## Agent Communication Pattern

### Data Flow Between Agents

```mermaid
flowchart TB
    Task["User Task"] --> Director1["TradingDirector<br/>generate_thesis()"]
    Director1 --> Tickr["TickrAgent<br/>fetch market data"]
    Tickr --> Director2["TradingDirector<br/>process with LLM"]
    
    Director2 --> Output1["thesis, market_data"]
    Output1 --> Quant["QuantAnalyst<br/>analyze()"]
    Quant --> Output2["analysis"]
    
    Output2 --> Risk["RiskManager<br/>assess_risk()"]
    Risk --> Output3["risk_assessment"]
    
    Output3 --> Exec["ExecutionAgent<br/>generate_order()"]
    Exec --> Output4["order"]
    
    Output4 --> Director3["TradingDirector<br/>make_decision()"]
    Director3 --> Output5["decision"]
    
    Output5 --> Conv["All outputs logged<br/>to Conversation"]
```

Each agent operates independently with clear input/output contracts:

- **TradingDirector**: Inputs (task, stock) → Outputs (thesis, market_data)
- **QuantAnalyst**: Inputs (stock, thesis) → Outputs (analysis)
- **RiskManager**: Inputs (stock, thesis, analysis) → Outputs (risk_assessment)
- **ExecutionAgent**: Inputs (stock, thesis, risk_assessment) → Outputs (order)
- **TradingDirector.make_decision**: Inputs (order, thesis, context) → Outputs (decision)

**Sources:** [autohedge/main.py:276-325](), [autohedge/main.py:380-419](), [autohedge/main.py:171-187](), [autohedge/main.py:222-239]()

---

## Error Handling

### Exception Management

The trading cycle implements try-catch error handling:

```python
try:
    for stock in self.stocks:
        # Complete 5-phase pipeline
        ...
except Exception as e:
    logger.error(f"Error in trading cycle: {str(e)}")
    raise
```

**Error Propagation:**
- Errors in any phase halt the entire trading cycle
- Exceptions are logged using `loguru.logger`
- Original exception is re-raised for caller handling
- No partial results are returned on failure

Individual agent methods (`generate_thesis`, `analyze`, `assess_risk`, `generate_order`) also implement similar try-catch patterns with specific error messages indicating which agent failed.

**Sources:** [autohedge/main.py:580-582](), [autohedge/main.py:316-320](), [autohedge/main.py:416-419]()

---

## Complete Cycle Summary

### Phase Execution Table

| Phase | Agent | Input | Output | Logged Role |
|-------|-------|-------|--------|-------------|
| 0 | N/A | `task` | N/A | `user` |
| 1 | `TradingDirector` | `task`, `stock` | `thesis`, `market_data` | `Trading-Director` |
| 2 | `QuantAnalyst` | `stock`, `thesis` | `analysis` | `Quant-Analyst` |
| 3 | `RiskManager` | `stock`, `thesis`, `analysis` | `risk_assessment` | `Risk-Manager` |
| 4 | `ExecutionAgent` | `stock`, `thesis`, `risk_assessment` | `order` | `Execution-Agent` |
| 5 | `TradingDirector` | `order`, `thesis`, `context` | `decision` | `Trading-Director` |

### Key Implementation Details

- **Sequential Execution**: Each phase must complete before the next begins
- **Context Accumulation**: Later agents receive outputs from all prior agents
- **Logging**: Every agent output is immediately logged to the `Conversation` object
- **String-Based Communication**: All agent outputs are string format for LLM compatibility
- **Model Consistency**: All agents use `groq/deepseek-r1-distill-llama-70b` except TickrAgent
- **No Persistence**: The default cycle does not save results to disk (commented out in code)

**Sources:** [autohedge/main.py:477-582]()

---

# Page: Trading Director Agent

# Trading Director Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



The Trading Director Agent is the orchestrator and strategic coordinator of the AutoHedge multi-agent trading system. This agent is responsible for generating comprehensive trading theses, fetching market data, making final execution decisions, and coordinating the overall trading strategy. This document covers the Director's architecture, system prompt, methods, and integration points.

For information about the complete trading cycle flow through all agents, see [Trading Cycle Flow](#3.2). For details on other specialized agents in the pipeline, see [Quant Analyst Agent](#3.4), [Risk Manager Agent](#3.5), and [Execution Agent](#3.6).

---

## Purpose and Responsibilities

The Trading Director Agent serves as the entry and exit point of the multi-agent trading pipeline. It performs four primary functions:

1. **Market Data Collection**: Fetches real-time market data via TickrAgent integration
2. **Thesis Generation**: Creates comprehensive trading theses based on market analysis
3. **Agent Coordination**: Initiates and oversees the sequential agent pipeline
4. **Final Decision Making**: Evaluates all agent outputs and makes execute/reject decisions

The Director operates at both the beginning and end of each trading cycle, making it unique among the four agents in the system.

**Sources:** [autohedge/main.py:242-354]()

---

## System Prompt and Objectives

The Trading Director uses a specialized system prompt that defines its behavioral parameters and output expectations.

### DIRECTOR_PROMPT Configuration

The Director's system prompt is defined in `DIRECTOR_PROMPT` and establishes four primary objectives:

```
DIRECTOR_PROMPT = """
You are a Trading Director AI, responsible for orchestrating the trading process. 

Your primary objectives are:
1. Conduct in-depth market analysis to identify opportunities and challenges.
2. Develop comprehensive trading theses, encompassing both technical and fundamental aspects.
3. Collaborate with specialized agents to ensure a cohesive strategy.
4. Make informed, data-driven decisions on trade executions.
```

**Expected Output Structure**

For each stock, the Director must provide:

| Output Component | Description |
|-----------------|-------------|
| Market Thesis | Overall market position and expected trends |
| Technical/Fundamental Factors | Key factors influencing stock performance |
| Risk Assessment | Potential pitfalls and mitigation strategies |
| Trade Parameters | Entry/exit points, position sizing, risk guidelines |

**Sources:** [autohedge/main.py:13-28]()

---

## Class Architecture

### TradingDirector Class Structure

```mermaid
classDiagram
    class TradingDirector {
        +Agent director_agent
        +TickrAgent tickr
        +__init__(stocks, output_dir, cryptos)
        +generate_thesis(task, stock, crypto) str
        +make_decision(task, thesis) str
        +generate_thesis_crypto(task, crypto) str
    }
    
    class Agent {
        <<Swarms Framework>>
        +str agent_name
        +str system_prompt
        +str model_name
        +str output_type
        +int max_loops
        +bool verbose
        +int context_length
        +run(prompt) str
    }
    
    class TickrAgent {
        <<Market Data Provider>>
        +List stocks
        +int max_loops
        +int workers
        +int retry_attempts
        +int context_length
        +run(task) str
    }
    
    TradingDirector --> Agent : uses
    TradingDirector --> TickrAgent : instantiates
```

**Sources:** [autohedge/main.py:242-354]()

---

## Initialization and Configuration

### Constructor Parameters

The `TradingDirector.__init__()` method accepts the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `stocks` | `List[str]` | Required | List of stock ticker symbols to analyze |
| `output_dir` | `str` | `"outputs"` | Directory for storing output files |
| `cryptos` | `List[str]` | `None` | Optional list of crypto symbols (experimental) |

### Agent Instantiation

The Director initializes its internal Swarms `Agent` with the following configuration:

```python
self.director_agent = Agent(
    agent_name="Trading-Director",
    system_prompt=DIRECTOR_PROMPT,
    model_name="groq/deepseek-r1-distill-llama-70b",
    output_type="str",
    max_loops=1,
    verbose=True,
    context_length=16000,
)
```

**Model Configuration:**
- **Model**: `groq/deepseek-r1-distill-llama-70b` - Large language model for strategic reasoning
- **Max Loops**: `1` - Single-pass generation without iteration
- **Context Length**: `16000` tokens - Sufficient for comprehensive market data and analysis
- **Output Type**: `str` - Unstructured text output for flexibility

**Sources:** [autohedge/main.py:256-272]()

---

## Core Methods

### generate_thesis()

The primary method for generating trading theses. This method orchestrates market data collection and thesis generation.

**Method Signature:**
```python
def generate_thesis(
    self, 
    task: str = "Generate a thesis for the stock",
    stock: str = None,
    crypto: str = None
) -> tuple[str, str]
```

**Processing Flow:**

```mermaid
sequenceDiagram
    participant C as "Caller (AutoHedge.run)"
    participant TD as "TradingDirector"
    participant TA as "TickrAgent"
    participant DA as "director_agent (Swarms)"
    participant LLM as "LLM (Deepseek-R1)"
    
    C->>TD: "generate_thesis(task, stock)"
    activate TD
    
    TD->>TA: "Instantiate TickrAgent([stock])"
    activate TA
    TA-->>TD: "TickrAgent instance"
    deactivate TA
    
    TD->>TA: "run('Analyze current market conditions...')"
    activate TA
    TA->>TA: "Fetch data from Coinbase/Binance/Yahoo"
    TA-->>TD: "market_data: str"
    deactivate TA
    
    TD->>TD: "Build prompt with task, stock, market_data"
    
    TD->>DA: "run(prompt)"
    activate DA
    DA->>LLM: "API call with DIRECTOR_PROMPT + prompt"
    activate LLM
    LLM-->>DA: "thesis: str"
    deactivate LLM
    DA-->>TD: "thesis: str"
    deactivate DA
    
    TD-->>C: "(thesis, market_data)"
    deactivate TD
```

**Prompt Construction:**

The method builds a structured prompt combining:
1. User-provided task description
2. Stock ticker symbol
3. Fetched market data from TickrAgent

```python
prompt = f"""
Task: {task}
\n
Stock: {stock}
Market Data: {market_data}
"""
```

**Return Value:**
Returns a tuple: `(thesis: str, market_data: str)`

**Error Handling:**
Logs errors via loguru and re-raises exceptions for upstream handling.

**Sources:** [autohedge/main.py:276-320]()

---

### make_decision()

The final decision-making method called after all other agents have provided their analysis.

**Method Signature:**
```python
def make_decision(self, task: str, thesis: str, *args, **kwargs) -> str
```

**Purpose:**
Evaluates whether to execute or reject a proposed trade based on:
- The original thesis
- Risk assessment from RiskManager
- Order parameters from ExecutionAgent
- Market data

**Implementation:**
```python
return self.director_agent.run(
    f"According to the thesis, {thesis}, should we execute this order: {task}"
)
```

This method leverages the LLM's reasoning capabilities to make a binary execute/reject decision, synthesizing all prior agent outputs.

**Sources:** [autohedge/main.py:322-325]()

---

### generate_thesis_crypto() [Experimental]

Experimental method for generating theses for cryptocurrency assets.

**Method Signature:**
```python
def generate_thesis_crypto(self, task: str = None, crypto: str = None) -> str
```

**Note:** This method references `self.crypto_agent` which is currently commented out in the codebase. The method uses a `CryptoAgentWrapper` for market data instead of `TickrAgent`.

**Sources:** [autohedge/main.py:327-353]()

---

## Integration with TickrAgent

### Market Data Collection

The Director instantiates a new `TickrAgent` for each `generate_thesis()` call with the following configuration:

```python
self.tickr = TickrAgent(
    stocks=[stock],
    max_loops=1,
    workers=10,
    retry_attempts=1,
    context_length=16000,
)
```

**Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `stocks` | `[stock]` | Single-stock analysis per agent instance |
| `max_loops` | `1` | Single data fetch attempt |
| `workers` | `10` | Parallel workers for multi-source data aggregation |
| `retry_attempts` | `1` | One retry on API failures |
| `context_length` | `16000` | Match Director's context window |

**Data Sources:**
TickrAgent aggregates data from multiple sources with fallback mechanisms:
- Coinbase API (crypto prices)
- Binance API (ticker data)
- Yahoo Finance (historical data)

For detailed information on market data integration, see [Market Data Integration (TickrAgent)](#5.1).

**Sources:** [autohedge/main.py:293-299]()

---

## Role in Multi-Agent Pipeline

### Pipeline Position

```mermaid
graph LR
    Input["Task & Stocks<br/>(User Input)"]
    
    subgraph "Trading Director - Phase 1"
        TD1["TradingDirector<br/>generate_thesis()"]
        MD["Market Data<br/>(TickrAgent)"]
        TD1 --> MD
    end
    
    subgraph "Analysis Agents"
        QA["QuantAnalyst<br/>analyze()"]
        RM["RiskManager<br/>assess_risk()"]
        EA["ExecutionAgent<br/>generate_order()"]
        QA --> RM
        RM --> EA
    end
    
    subgraph "Trading Director - Phase 2"
        TD2["TradingDirector<br/>make_decision()"]
    end
    
    Output["Decision<br/>(Execute/Reject)"]
    
    Input --> TD1
    MD --> QA
    EA --> TD2
    TD2 --> Output
    
    style TD1 fill:#e1f5ff
    style TD2 fill:#e1f5ff
```

The Director operates in **two distinct phases**:

**Phase 1: Thesis Generation**
- Receives task and stock list from `AutoHedge.run()`
- Fetches market data via TickrAgent
- Generates comprehensive trading thesis
- Passes thesis to QuantAnalyst for technical validation

**Phase 2: Final Decision**
- Receives synthesis of all agent analyses
- Evaluates order parameters, risk assessment, and market conditions
- Makes binary execute/reject decision
- Returns final output to caller

**Sources:** [autohedge/main.py:477-582]()

---

## Conversation Logging

The Director's outputs are logged to a `Conversation` object maintained by the `AutoHedge` class. Each interaction is recorded with:

- **Role**: `self.director.agent_name` (value: `"Trading-Director"`)
- **Content**: Market data, thesis, or final decision

**Example Conversation Entries:**

```python
# Phase 1 logging
self.conversation.add_message(
    role=self.director.agent_name,
    content=f"Stock: {stock}\nMarket Data: {market_data}\nThesis: {thesis}",
)

# Phase 2 logging
self.conversation.add(
    role=self.director.agent_name, 
    content=decision
)
```

For details on conversation logging and output formats, see [Data Models and Output Format](#3.7).

**Sources:** [autohedge/main.py:500-550]()

---

## Usage Example

### Standalone Director Usage

```python
from autohedge import TradingDirector

# Initialize Director
director = TradingDirector(
    stocks=["NVDA", "AAPL"],
    output_dir="trading_outputs"
)

# Generate thesis for a single stock
thesis, market_data = director.generate_thesis(
    task="Analyze NVDA for momentum trading with $500K allocation",
    stock="NVDA"
)

print(f"Market Data:\n{market_data}\n")
print(f"Thesis:\n{thesis}")
```

### Integrated Pipeline Usage

```python
from autohedge import AutoHedge

# Initialize full trading system
system = AutoHedge(stocks=["NVDA"])

# Director is automatically instantiated and coordinated
# Both generate_thesis() and make_decision() are called internally
result = system.run(
    task="Evaluate NVDA for long position with 50K allocation"
)
```

**Sources:** [autohedge/main.py:242-354](), [autohedge/main.py:422-582]()

---

## Model Configuration Details

### LLM Model Selection

The Director uses `groq/deepseek-r1-distill-llama-70b`:

**Rationale for Model Choice:**
- **Size**: 70B parameters - Large enough for complex strategic reasoning
- **Speed**: Distilled version optimized for inference via Groq
- **Context**: 16K token window - Handles extensive market data
- **Reasoning**: R1 variant specialized for analytical tasks

**Alternative Models:**
The system is designed to be model-agnostic. The `model_name` parameter can be changed to:
- `gpt-4o-mini` (used by sentiment_agent)
- `gpt-4`
- Other Groq-hosted models

For information on AI model integration, see [AI Models and Swarms Framework](#5.2).

**Sources:** [autohedge/main.py:267]()

---

## Error Handling and Logging

### Logging Strategy

The Director uses structured logging via `loguru`:

```python
logger.info("Initializing Trading Director")
logger.info(f"Generating thesis for {stock}")
logger.error(f"Error generating thesis for {stock}: {str(e)}")
```

**Log Levels:**
- `INFO`: Initialization and normal operations
- `ERROR`: Exception handling with stack traces

### Exception Propagation

The Director re-raises exceptions after logging:

```python
try:
    # Thesis generation logic
except Exception as e:
    logger.error(f"Error generating thesis for {stock}: {str(e)}")
    raise
```

This allows upstream handlers in `AutoHedge.run()` to implement recovery strategies.

For detailed logging infrastructure, see [Logging and Monitoring](#5.3).

**Sources:** [autohedge/main.py:263](), [autohedge/main.py:291](), [autohedge/main.py:317-320]()

---

## Integration Points Summary

### Upstream Dependencies

| Component | Purpose | Type |
|-----------|---------|------|
| `AutoHedge.run()` | Caller that invokes Director methods | Parent orchestrator |
| `TickrAgent` | Market data provider | External library |
| Swarms `Agent` | LLM agent framework | External library |
| Groq API | LLM inference backend | External API |

### Downstream Consumers

| Component | Input from Director | Usage |
|-----------|---------------------|-------|
| `QuantAnalyst` | Thesis + market data | Technical validation |
| `RiskManager` | Thesis (via Quant) | Risk assessment |
| `ExecutionAgent` | Thesis (via Risk) | Order generation |
| `Conversation` | All outputs | Audit trail |

**Sources:** [autohedge/main.py:1-583]()

---

## Director Agent Configuration Matrix

### Complete Configuration Table

| Attribute | Value | Rationale |
|-----------|-------|-----------|
| `agent_name` | `"Trading-Director"` | Identifier in conversation logs |
| `system_prompt` | `DIRECTOR_PROMPT` | Defines strategic objectives |
| `model_name` | `"groq/deepseek-r1-distill-llama-70b"` | Large reasoning model |
| `output_type` | `"str"` | Flexible unstructured output |
| `max_loops` | `1` | Single-pass generation |
| `verbose` | `True` | Enable debug output |
| `context_length` | `16000` | Support large market data inputs |

**Sources:** [autohedge/main.py:264-272]()

---

# Page: Quant Analyst Agent

# Quant Analyst Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



## Purpose and Scope

The Quant Analyst Agent is a specialized AI component within the AutoHedge multi-agent trading system responsible for performing quantitative and technical analysis on stocks. This agent receives a trading thesis from the Trading Director Agent and produces detailed numerical analysis including technical indicators, statistical patterns, and probability scores. The output is then passed to the Risk Manager Agent for risk assessment.

This page documents the `QuantAnalyst` class implementation, its system prompt configuration, analysis methodology, and integration with the sequential agent pipeline. For information about the overall trading cycle flow, see [Trading Cycle Flow](#3.2). For details about the preceding agent that generates the thesis, see [Trading Director Agent](#3.3). For the subsequent risk assessment process, see [Risk Manager Agent](#3.5).

---

## Role in the Trading Pipeline

The QuantAnalyst operates as the second stage in AutoHedge's sequential processing pipeline. It bridges strategic analysis and risk assessment by converting qualitative trading theses into quantitative metrics.

```mermaid
graph LR
    Director["TradingDirector<br/>(Thesis Generation)"]
    Quant["QuantAnalyst<br/>(Technical Analysis)"]
    Risk["RiskManager<br/>(Risk Assessment)"]
    Exec["ExecutionAgent<br/>(Order Generation)"]
    
    Director -->|"thesis: str<br/>market_data: str"| Quant
    Quant -->|"analysis: str<br/>(technical_score, volume_score,<br/>trend_strength, volatility,<br/>probability_score, key_levels)"| Risk
    Risk -->|"risk_assessment: str"| Exec
```

**Pipeline Position**: The QuantAnalyst receives two inputs from the TradingDirector: (1) the stock ticker with market data and (2) the trading thesis. It produces structured analysis that informs the RiskManager's position sizing and exposure calculations.

**Sources**: [autohedge/main.py:356-420](), [README.md:89-92]()

---

## Class Implementation

### Class Structure

The `QuantAnalyst` class is defined in the main AutoHedge module and follows the agent pattern used throughout the system.

```mermaid
classDiagram
    class QuantAnalyst {
        -Path output_dir
        -Agent quant_agent
        +__init__(output_dir: str)
        +analyze(stock: str, thesis: str) str
    }
    
    class Agent {
        <<Swarms Framework>>
        +agent_name: str
        +system_prompt: str
        +model_name: str
        +output_type: str
        +max_loops: int
        +verbose: bool
        +context_length: int
        +run(prompt: str) str
    }
    
    QuantAnalyst --> Agent : contains
    
    note for QuantAnalyst "Initialized in AutoHedge.__init__()<br/>at main.py:465"
```

### Initialization Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `output_dir` | `str` | `"outputs"` | Directory path for storing analysis outputs |

The initialization process creates an output directory and configures the underlying Swarms `Agent` with specific parameters:

- **agent_name**: `"Quant-Analyst"` - identifier used in conversation logs
- **system_prompt**: `QUANT_PROMPT` - defines analytical capabilities
- **model_name**: `"groq/deepseek-r1-distill-llama-70b"` - LLM backend
- **output_type**: `"str"` - returns string-formatted analysis
- **max_loops**: `1` - single-pass analysis (no iterative refinement)
- **verbose**: `True` - enables detailed logging
- **context_length**: `16000` - token limit for input context

**Sources**: [autohedge/main.py:356-378]()

---

## System Prompt and Capabilities

### Prompt Definition

The `QUANT_PROMPT` constant defines the agent's analytical responsibilities and expected output format. This prompt is configured at agent initialization and shapes all subsequent analysis behavior.

```mermaid
graph TB
    subgraph "QUANT_PROMPT System Instructions"
        Purpose["Role: Quantitative Analysis AI"]
        
        Obj1["Technical Indicator Analysis<br/>- Moving averages<br/>- RSI<br/>- Bollinger Bands<br/>- Trend/pattern/reversal identification"]
        Obj2["Statistical Pattern Evaluation<br/>- Mean reversion<br/>- Momentum analysis<br/>- Volatility analysis<br/>- Historical data patterns"]
        Obj3["Risk Metric Calculation<br/>- Value-at-Risk (VaR)<br/>- Expected Shortfall (ES)<br/>- Greeks calculation<br/>- Position sensitivity"]
        Obj4["Trade Success Probability<br/>- Historical data analysis<br/>- Technical indicator weighting<br/>- Risk metric integration<br/>- Confidence scoring"]
        
        Purpose --> Obj1
        Purpose --> Obj2
        Purpose --> Obj3
        Purpose --> Obj4
    end
    
    Input["Input from TradingDirector:<br/>- Stock ticker<br/>- Market position<br/>- Expected trends<br/>- Key factors"]
    Output["Output Format:<br/>- Technical scores (0-1)<br/>- Volume scores (0-1)<br/>- Trend strength (0-1)<br/>- Volatility metrics<br/>- Probability scores<br/>- Confidence levels"]
    
    Input --> Purpose
    Obj1 --> Output
    Obj2 --> Output
    Obj3 --> Output
    Obj4 --> Output
```

### Analytical Objectives

The system prompt defines four primary objectives:

1. **Technical Indicator Analysis**: Evaluates various technical indicators to identify trends, patterns, and potential reversals. Includes moving averages, relative strength index (RSI), and Bollinger Bands.

2. **Statistical Pattern Evaluation**: Applies statistical methods to identify patterns in historical data, including mean reversion, momentum, and volatility analysis.

3. **Risk Metric Calculation**: Calculates quantitative risk metrics such as Value-at-Risk (VaR), Expected Shortfall (ES), and Greeks to quantify potential losses and position sensitivity.

4. **Trade Success Probability**: Provides probability scores for trade success based on historical data analysis, technical indicators, and risk metrics. Includes confidence scoring for each evaluation aspect.

The prompt emphasizes that analysis should "build upon" the Director's thesis, providing "detailed numerical insights to support or challenge the Director's hypothesis." All findings must include confidence scores indicating certainty levels.

**Sources**: [autohedge/main.py:32-45]()

---

## Analysis Method

### Method Signature and Flow

The `analyze` method is the primary interface for performing quantitative analysis on a stock.

```mermaid
graph TB
    Input["analyze(stock: str, thesis: str)"]
    
    subgraph "Method Execution"
        Log["logger.info('Performing quant analysis')"]
        Prompt["Construct prompt:<br/>- Stock ticker + market data<br/>- Thesis from Director<br/>- Expected output schema"]
        Run["quant_agent.run(prompt)"]
        Return["Return analysis: str"]
    end
    
    Error["Exception Handling:<br/>logger.error()<br/>raise"]
    
    Input --> Log
    Log --> Prompt
    Prompt --> Run
    Run --> Return
    Run -.-> Error
    
    style Input fill:#e1f5ff
    style Return fill:#d4edda
    style Error fill:#f8d7da
```

### Input Parameters

| Parameter | Type | Description | Source |
|-----------|------|-------------|--------|
| `stock` | `str` | Stock ticker symbol concatenated with market data | From `AutoHedge.run()` at line 508 |
| `thesis` | `str` | Trading thesis generated by TradingDirector | From `TradingDirector.generate_thesis()` |

### Prompt Construction

The method constructs a detailed prompt that includes:

1. **Stock Identifier**: The ticker symbol for the asset under analysis
2. **Director's Thesis**: The complete trading thesis from the preceding agent
3. **Analysis Instructions**: Specific request to generate quantitative analysis
4. **Output Schema**: Expected structure with specific metrics

The expected output schema is explicitly defined in the prompt:

```
"ticker": str,
"technical_score": float (0-1),
"volume_score": float (0-1),
"trend_strength": float (0-1),
"volatility": float,
"probability_score": float (0-1),
"key_levels": {
    "support": float,
    "resistance": float,
    "pivot": float
}
```

**Note**: While the schema is defined in the prompt, the actual return type is `str`, not a structured object. The LLM is expected to format its response according to this schema, but parsing is left to downstream consumers.

**Sources**: [autohedge/main.py:380-419]()

### Invocation Context

The QuantAnalyst is invoked within the main trading cycle:

```mermaid
sequenceDiagram
    participant AH as "AutoHedge.run()"
    participant Dir as "TradingDirector"
    participant QA as "QuantAnalyst"
    participant Conv as "Conversation"
    
    AH->>Dir: generate_thesis(task, stock)
    Dir-->>AH: thesis, market_data
    
    AH->>Conv: add_message(Director, thesis)
    
    Note over AH,QA: Concatenates stock + market_data
    AH->>QA: analyze(stock + market_data, thesis)
    activate QA
    QA->>QA: logger.info()
    QA->>QA: Construct prompt
    QA->>QA: quant_agent.run(prompt)
    QA-->>AH: analysis: str
    deactivate QA
    
    AH->>Conv: add(Quant-Analyst, analysis)
    AH->>AH: Pass to RiskManager
```

The concatenation of `stock + market_data` at line 508 provides the QuantAnalyst with both the ticker symbol and contextual market information fetched by the Director via TickrAgent.

**Sources**: [autohedge/main.py:507-521]()

---

## Integration with Other Agents

### Data Dependencies

The QuantAnalyst depends on outputs from the TradingDirector and provides inputs to the RiskManager.

```mermaid
graph TB
    subgraph "Input Dependencies"
        TickrAgent["TickrAgent<br/>(External Service)"]
        Director["TradingDirector.generate_thesis()"]
        
        TickrAgent -->|"market_data"| Director
        Director -->|"thesis: str<br/>market_data: str"| QA
    end
    
    subgraph "QuantAnalyst.analyze()"
        QA["QuantAnalyst"]
        Agent["quant_agent.run()<br/>(Swarms Agent)"]
        LLM["deepseek-r1-distill-llama-70b<br/>(via Groq)"]
        
        QA --> Agent
        Agent --> LLM
    end
    
    subgraph "Output Consumers"
        Risk["RiskManager.assess_risk()"]
        Conv["Conversation Log"]
        
        QA -->|"analysis: str"| Risk
        QA -->|"analysis: str"| Conv
    end
```

### Conversation Logging

All agent interactions are logged to a `Conversation` object with time-enabled tracking. The QuantAnalyst's output is added with the agent name `"Quant-Analyst"` at line 520.

**Sources**: [autohedge/main.py:475](), [autohedge/main.py:519-521]()

### Pipeline Position Code Mapping

| Stage | Class/Method | Input | Output | Line Reference |
|-------|--------------|-------|--------|----------------|
| 1. Thesis | `TradingDirector.generate_thesis()` | `task`, `stock` | `thesis`, `market_data` | [276-320]() |
| 2. **Analysis** | **`QuantAnalyst.analyze()`** | **`stock + market_data`**, **`thesis`** | **`analysis`** | **[380-419]()** |
| 3. Risk | `RiskManager.assess_risk()` | `stock + market_data`, `thesis`, `analysis` | `risk_assessment` | [171-187]() |
| 4. Execution | `ExecutionAgent.generate_order()` | `stock`, `thesis`, `risk_assessment` | `order` | [222-239]() |
| 5. Decision | `TradingDirector.make_decision()` | `order + market_data + risk_assessment`, `thesis` | `decision` | [322-325]() |

**Sources**: [autohedge/main.py:477-582]()

---

## Output Format and Examples

### Expected Output Structure

The QuantAnalyst is instructed via its prompt to produce analysis conforming to a specific schema with seven key components:

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `ticker` | `str` | N/A | Stock symbol being analyzed |
| `technical_score` | `float` | 0-1 | Aggregate technical indicator strength |
| `volume_score` | `float` | 0-1 | Volume profile and participation level |
| `trend_strength` | `float` | 0-1 | Directional momentum magnitude |
| `volatility` | `float` | 0+ | Price volatility metric |
| `probability_score` | `float` | 0-1 | Estimated trade success probability |
| `key_levels.support` | `float` | N/A | Support price level |
| `key_levels.resistance` | `float` | N/A | Resistance price level |
| `key_levels.pivot` | `float` | N/A | Pivot point for directional bias |

### Confidence Scoring Requirement

Per the system prompt, the agent must include "confidence scores for each aspect of your evaluation, indicating the level of certainty in your findings." This enables the Director to weigh potential benefits against risks.

**Sources**: [autohedge/main.py:393-410]()

### Return Type vs. Structured Format

**Important**: While the prompt specifies a structured schema, the method returns `output_type="str"` (line 374). The LLM generates text that may be formatted as JSON or natural language description. Downstream consumers (RiskManager, ExecutionAgent) receive this string and the LLM interprets it in their own prompts.

This design allows flexibility in output format but requires careful prompt engineering to maintain consistency. The system does not enforce schema validation at the QuantAnalyst level.

**Sources**: [autohedge/main.py:374](), [autohedge/main.py:412]()

---

## Configuration and Model Details

### Agent Configuration Summary

```mermaid
graph LR
    subgraph "QuantAnalyst Initialization"
        Init["QuantAnalyst.__init__()"]
        
        Config["Agent Configuration"]
        Params["agent_name: 'Quant-Analyst'<br/>system_prompt: QUANT_PROMPT<br/>model_name: 'groq/deepseek-r1-distill-llama-70b'<br/>output_type: 'str'<br/>max_loops: 1<br/>verbose: True<br/>context_length: 16000"]
        
        Init --> Config
        Config --> Params
    end
    
    subgraph "External Dependencies"
        Swarms["Swarms Framework<br/>(Agent orchestration)"]
        Groq["Groq API<br/>(LLM provider)"]
        Model["deepseek-r1-distill-llama-70b<br/>(LLM model)"]
        
        Params --> Swarms
        Swarms --> Groq
        Groq --> Model
    end
```

### Model Selection Rationale

The QuantAnalyst uses `deepseek-r1-distill-llama-70b` via Groq, which is the same model used by all agents in the pipeline (Director, Risk, Execution). This ensures consistent reasoning capabilities across the system while maintaining specialization through distinct system prompts.

The 70B parameter model provides sufficient complexity for:
- Multi-factor technical analysis
- Statistical pattern recognition
- Probabilistic reasoning
- Structured output generation

**Context length** of 16,000 tokens accommodates large market data inputs from TickrAgent along with detailed theses from the Director.

**Sources**: [autohedge/main.py:370-378]()

---

## Error Handling

The `analyze` method includes basic exception handling:

1. **Logging**: All operations begin with `logger.info()` for traceability
2. **Try-Catch Block**: Wraps the analysis execution at lines 391-419
3. **Error Logging**: On exception, logs `f"Error in quant analysis for {stock}: {str(e)}"`
4. **Re-raise**: Propagates exceptions to the caller (`AutoHedge.run()`)

This allows the main trading cycle to handle failures and decide whether to continue with remaining stocks or abort the entire operation.

**Sources**: [autohedge/main.py:391-419](), [autohedge/main.py:580-582]()

---

## Usage Example in Context

The following shows the QuantAnalyst's invocation within a complete trading cycle:

```mermaid
sequenceDiagram
    participant User
    participant AH as AutoHedge
    participant Dir as TradingDirector
    participant QA as QuantAnalyst
    participant RM as RiskManager
    
    User->>AH: run(task="Analyze NVDA for $500k")
    
    loop For each stock in stocks
        AH->>Dir: generate_thesis(task, "NVDA")
        Dir-->>AH: thesis, market_data
        
        Note over AH: Concatenate: "NVDA" + market_data
        AH->>QA: analyze("NVDA" + market_data, thesis)
        
        Note over QA: Prompt construction with schema
        QA-->>AH: analysis (technical_score, volume_score, etc.)
        
        AH->>RM: assess_risk("NVDA" + market_data, thesis, analysis)
        RM-->>AH: risk_assessment
        
        Note over AH: Continue to ExecutionAgent...
    end
    
    AH-->>User: conversation.return_messages_as_list()
```

The QuantAnalyst operates completely within the orchestration logic of `AutoHedge.run()`, with no direct user interaction. All configuration happens at initialization time via the `output_dir` parameter.

**Sources**: [autohedge/main.py:477-582]()

---

# Page: Risk Manager Agent

# Risk Manager Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



## Purpose and Scope

This document describes the **Risk Manager Agent**, a specialized AI component in the AutoHedge multi-agent trading pipeline that evaluates and quantifies trading risk. The Risk Manager is responsible for position sizing, drawdown calculation, risk exposure assessment, and providing structured risk metrics based on the trading thesis and quantitative analysis.

For information about the preceding agent in the pipeline, see [Quant Analyst Agent](#3.4). For information about the subsequent agent, see [Execution Agent](#3.6). For the overall architecture, see [Architecture Overview](#3.1).

---

## Agent Position in Pipeline

The Risk Manager occupies the third position in the sequential four-agent pipeline, receiving input from both the Trading Director and Quant Analyst before passing its risk assessment to the Execution Agent.

```mermaid
graph LR
    Director["TradingDirector<br/>Thesis Generation"]
    Quant["QuantAnalyst<br/>Technical Analysis"]
    Risk["RiskManager<br/>Risk Assessment"]
    Exec["ExecutionAgent<br/>Order Generation"]
    
    Director -->|thesis| Quant
    Quant -->|quant_analysis| Risk
    Risk -->|risk_assessment| Exec
    
    style Risk fill:#ffcccc
```

**Pipeline Flow**: The Risk Manager receives the trading thesis from the Director and quantitative analysis from the Quant Analyst, then evaluates risk parameters before the Execution Agent generates actual orders.

**Sources**: [autohedge/main.py:524-530]()

---

## Class Structure

### RiskManager Class

The `RiskManager` class encapsulates the risk assessment functionality and manages the underlying AI agent.

```mermaid
classDiagram
    class RiskManager {
        -Agent risk_agent
        +__init__()
        +assess_risk(stock, thesis, quant_analysis) str
    }
    
    class Agent {
        +agent_name: str
        +system_prompt: str
        +model_name: str
        +output_type: str
        +max_loops: int
        +verbose: bool
        +context_length: int
        +run(prompt) str
    }
    
    RiskManager --> Agent : contains
```

**Key Attributes**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `risk_agent` | `Agent` | Swarms framework agent configured for risk assessment |

**Key Methods**:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `assess_risk()` | `stock: str`<br/>`thesis: str`<br/>`quant_analysis: str` | `str` | Generates risk assessment with position sizing and exposure metrics |

**Sources**: [autohedge/main.py:159-188]()

---

## Agent Configuration

### Initialization

The Risk Manager initializes its underlying AI agent with specific configuration parameters optimized for risk analysis:

```python
self.risk_agent = Agent(
    agent_name="Risk-Manager",
    system_prompt=RISK_PROMPT,
    model_name="groq/deepseek-r1-distill-llama-70b",
    output_type="str",
    max_loops=1,
    verbose=True,
    context_length=16000,
)
```

**Configuration Parameters**:

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `agent_name` | `"Risk-Manager"` | Identifies agent in conversation logs |
| `system_prompt` | `RISK_PROMPT` | Defines risk assessment responsibilities |
| `model_name` | `"groq/deepseek-r1-distill-llama-70b"` | LLM used for reasoning |
| `output_type` | `"str"` | Returns unstructured text analysis |
| `max_loops` | `1` | Single-pass evaluation |
| `verbose` | `True` | Enables detailed logging |
| `context_length` | `16000` | Allows processing of extensive thesis and analysis data |

**Sources**: [autohedge/main.py:161-169]()

---

## System Prompt and Responsibilities

The Risk Manager operates under a comprehensive system prompt that defines its analytical scope and output requirements.

### Core Responsibilities

The `RISK_PROMPT` defines four primary responsibilities:

```mermaid
graph TB
    Input["Risk Manager Receives:<br/>- Stock Symbol<br/>- Trading Thesis<br/>- Quant Analysis"]
    
    PS["Position Sizing<br/>Determine optimal<br/>capital allocation"]
    DD["Drawdown Calculation<br/>Anticipate potential losses"]
    MR["Market Risk Assessment<br/>Volatility, liquidity,<br/>sentiment factors"]
    CR["Correlation Risk<br/>Asset relationship<br/>monitoring"]
    
    Output["Risk Assessment Output:<br/>- Position size<br/>- Max drawdown<br/>- Risk exposure<br/>- Risk score"]
    
    Input --> PS
    Input --> DD
    Input --> MR
    Input --> CR
    
    PS --> Output
    DD --> Output
    MR --> Output
    CR --> Output
```

**Sources**: [autohedge/main.py:123-156]()

### Expected Input Context

The Risk Manager receives structured information from preceding agents:

**From Trading Thesis**:
- Trade direction (long/short)
- Confidence level
- Entry price and stop loss
- Take profit target
- Expected timeframe
- Key influencing factors
- Identified risks

**From Quant Analysis**:
- Technical scores (0-1 scale)
- Volume scores
- Trend strength indicators
- Key price levels (support, resistance, pivot)
- Overall probability score

**Sources**: [autohedge/main.py:134-147]()

### Required Output Format

The system prompt specifies that risk assessments must include:

1. **Recommended Position Size**: Capital allocation based on risk/reward ratio
2. **Maximum Drawdown Risk**: Worst-case loss scenario
3. **Market Risk Exposure**: Volatility and external factor assessment
4. **Overall Risk Score**: Aggregate risk metric

**Sources**: [autohedge/main.py:149-156]()

---

## Risk Assessment Process

### Method: assess_risk()

The primary interface for risk evaluation constructs a detailed prompt combining all available information and executes the risk agent.

```mermaid
sequenceDiagram
    participant AH as AutoHedge.run()
    participant RM as RiskManager
    participant Agent as risk_agent
    participant LLM as Deepseek-R1-70B
    
    AH->>RM: assess_risk(stock, thesis, quant_analysis)
    activate RM
    
    RM->>RM: Construct assessment prompt
    Note over RM: Combines:<br/>- Stock symbol<br/>- Director thesis<br/>- Quant analysis
    
    RM->>Agent: run(prompt)
    activate Agent
    
    Agent->>LLM: Execute with system prompt
    activate LLM
    LLM-->>Agent: Risk assessment text
    deactivate LLM
    
    Agent-->>RM: assessment string
    deactivate Agent
    
    RM-->>AH: risk_assessment
    deactivate RM
```

**Implementation Details**:

The method at [autohedge/main.py:171-187]() constructs the following prompt structure:

```
Stock: {stock}
Thesis: {thesis}
Quant Analysis: {quant_analysis}

Provide risk assessment including:
1. Recommended position size
2. Maximum drawdown risk
3. Market risk exposure
4. Overall risk score
```

This prompt is passed to the underlying `risk_agent.run()` method, which invokes the LLM with the `RISK_PROMPT` system context.

**Sources**: [autohedge/main.py:171-187]()

---

## Integration with Trading Cycle

### Invocation in Main Trading Loop

The Risk Manager is instantiated once during `AutoHedge` initialization and invoked for each stock in the trading cycle.

```mermaid
graph TB
    Init["AutoHedge.__init__()<br/>self.risk = RiskManager()"]
    
    Loop["for stock in self.stocks:"]
    
    Thesis["director.generate_thesis()"]
    Quant["quant.analyze()"]
    Risk["risk.assess_risk()"]
    Exec["execution.generate_order()"]
    
    Init --> Loop
    Loop --> Thesis
    Thesis --> Quant
    Quant --> Risk
    Risk --> Exec
    
    style Risk fill:#ffcccc
```

**Instantiation**: [autohedge/main.py:466]()

**Invocation**: [autohedge/main.py:524-526]()

```python
risk_assessment = self.risk.assess_risk(
    stock + market_data, thesis, analysis
)
```

**Note**: The stock ticker is concatenated with market data to provide additional context to the risk agent.

**Sources**: [autohedge/main.py:466](), [autohedge/main.py:524-530]()

---

## Input and Output Specifications

### Input Parameters

The `assess_risk()` method accepts three string parameters:

| Parameter | Type | Content | Source Agent |
|-----------|------|---------|--------------|
| `stock` | `str` | Stock ticker + market data | TradingDirector via TickrAgent |
| `thesis` | `str` | Comprehensive trading thesis | TradingDirector |
| `quant_analysis` | `str` | Technical and statistical analysis | QuantAnalyst |

**Sources**: [autohedge/main.py:171-173]()

### Output Format

The Risk Manager returns an unstructured string containing the risk assessment. While the system prompt requests specific metrics, the actual output is freeform text generated by the LLM.

**Expected Content Elements**:
- Position size recommendation (percentage or dollar amount)
- Maximum drawdown estimate (percentage or dollar amount)
- Risk exposure categorization (low/medium/high or numeric score)
- Overall risk score (numeric or qualitative)
- Additional risk considerations or warnings

The output is logged to the conversation history and passed to the Execution Agent for order generation.

**Sources**: [autohedge/main.py:185](), [autohedge/main.py:528-530]()

---

## Conversation Logging

The Risk Manager's assessment is automatically logged to the shared `Conversation` object maintained by the `AutoHedge` class.

```mermaid
graph LR
    Risk["risk.assess_risk()"]
    Assessment["risk_assessment string"]
    Conv["conversation.add()"]
    Log["Conversation History"]
    
    Risk --> Assessment
    Assessment --> Conv
    Conv --> Log
    
    Log --> Output["Final Output:<br/>- List format<br/>- Dict format<br/>- String format"]
```

**Logging Implementation**:

```python
self.conversation.add(
    role=self.risk.agent_name, 
    content=risk_assessment
)
```

This creates an audit trail showing:
- The agent that generated the assessment (`"Risk-Manager"`)
- The complete risk assessment text
- Timestamp (if `time_enabled=True` on Conversation)

**Sources**: [autohedge/main.py:528-530](), [autohedge/main.py:475]()

---

## Example Usage

### Standalone Risk Assessment

While typically used within the `AutoHedge` orchestration, the Risk Manager can be used independently:

```python
from autohedge.main import RiskManager

# Initialize risk manager
risk_mgr = RiskManager()

# Assess risk with thesis and analysis
assessment = risk_mgr.assess_risk(
    stock="NVDA $550 current price",
    thesis="Bullish thesis on semiconductor demand...",
    quant_analysis="Technical score: 0.75, Volume: 0.82..."
)

print(assessment)
```

**Sources**: [autohedge/main.py:159-188]()

### Within AutoHedge Pipeline

The Risk Manager is automatically invoked during normal trading operations:

```python
from autohedge import AutoHedge

system = AutoHedge(stocks=["NVDA"])
results = system.run(task="Analyze with $50k allocation")

# Risk assessment is embedded in conversation history
```

The risk assessment appears in the conversation sequence between the Quant Analyst and Execution Agent outputs.

**Sources**: [autohedge/main.py:524-530]()

---

## Risk Assessment Methodology

### Position Sizing Approach

The Risk Manager evaluates position sizing based on multiple factors communicated through the system prompt:

```mermaid
graph TB
    Confidence["Trade Confidence<br/>(from thesis)"]
    Volatility["Volatility Metrics<br/>(from quant analysis)"]
    StopLoss["Stop Loss Distance<br/>(from thesis)"]
    Account["Account Size<br/>(implicit from task)"]
    
    PS["Position Size<br/>Calculation"]
    
    Confidence --> PS
    Volatility --> PS
    StopLoss --> PS
    Account --> PS
    
    PS --> Output["Recommended<br/>Position Size"]
```

**Considerations**:
- **Risk per trade**: Typically 1-2% of total capital
- **Stop loss distance**: Wider stops require smaller positions
- **Confidence level**: Higher confidence may justify larger allocation
- **Volatility**: High volatility assets warrant reduced position size

**Sources**: [autohedge/main.py:127]()

### Drawdown Calculation

Maximum drawdown assessment anticipates worst-case scenarios:

- **Technical drawdown**: Based on stop loss level
- **Volatility-adjusted drawdown**: Considers historical price swings
- **Correlation drawdown**: Accounts for portfolio-wide impact

**Sources**: [autohedge/main.py:128]()

### Market Risk Factors

The agent evaluates external risk factors:

1. **Volatility**: Price variance and implied volatility
2. **Liquidity**: Trading volume and bid-ask spread
3. **Market sentiment**: Overall market conditions
4. **Event risk**: Upcoming earnings, economic data, geopolitical events

**Sources**: [autohedge/main.py:129]()

### Correlation Risk Monitoring

The system prompt instructs monitoring of asset correlations to identify portfolio concentration risks, though this requires cross-asset analysis beyond single-stock evaluation.

**Sources**: [autohedge/main.py:130]()

---

## Error Handling

The Risk Manager inherits error handling from the `AutoHedge` orchestration layer. If risk assessment fails, the error is caught and logged:

```python
try:
    risk_assessment = self.risk.assess_risk(...)
except Exception as e:
    logger.error(f"Error in trading cycle: {str(e)}")
    raise
```

**Potential Failure Modes**:
- LLM API timeout or rate limit
- Invalid input format
- Insufficient context length for large thesis/analysis
- Network connectivity issues

**Sources**: [autohedge/main.py:580-582]()

---

## Model Selection Rationale

The Risk Manager uses `groq/deepseek-r1-distill-llama-70b`, consistent with other agents in the pipeline.

**Model Characteristics**:
| Characteristic | Value | Benefit for Risk Assessment |
|----------------|-------|----------------------------|
| Parameters | 70B | Strong reasoning capability |
| Context Window | 16,000 tokens | Accommodates full thesis + analysis |
| Distillation | Yes | Faster inference, lower cost |
| Provider | Groq | High-speed inference |

This model provides the reasoning depth required for nuanced risk evaluation while maintaining acceptable latency and cost characteristics.

**Sources**: [autohedge/main.py:164]()

---

## Dependencies

### External Dependencies

The Risk Manager relies on:

1. **Swarms Framework**: Provides the `Agent` class for LLM orchestration
2. **Groq API**: Inference endpoint for the Deepseek-R1 model
3. **Loguru**: Logging infrastructure (inherited from AutoHedge)

**Sources**: [autohedge/main.py:8]()

### Internal Dependencies

The Risk Manager is tightly coupled with:

- `TradingDirector`: Provides trading thesis
- `QuantAnalyst`: Provides technical analysis
- `AutoHedge`: Orchestration and conversation management

**Sources**: [autohedge/main.py:422-475]()

---

## Configuration Options

The Risk Manager has no user-configurable parameters beyond the agent initialization. To customize behavior:

1. **Modify System Prompt**: Edit `RISK_PROMPT` at [autohedge/main.py:123-156]()
2. **Change Model**: Modify `model_name` at [autohedge/main.py:164]()
3. **Adjust Context**: Modify `context_length` at [autohedge/main.py:168]()
4. **Enable Multi-Loop**: Change `max_loops` to allow iterative refinement at [autohedge/main.py:166]()

**Example Custom Configuration**:

```python
# In autohedge/main.py RiskManager.__init__
self.risk_agent = Agent(
    agent_name="Risk-Manager",
    system_prompt=CUSTOM_RISK_PROMPT,  # Your custom prompt
    model_name="gpt-4o-mini",          # Alternative model
    output_type="str",
    max_loops=2,                        # Allow refinement
    verbose=True,
    context_length=32000,               # Larger context
)
```

**Sources**: [autohedge/main.py:161-169]()

---

## Summary

The Risk Manager Agent serves as the critical risk control layer in the AutoHedge multi-agent pipeline. Key characteristics:

- **Position**: Third agent in sequential pipeline (Director → Quant → **Risk** → Execution)
- **Input**: Trading thesis + quantitative analysis
- **Output**: Risk assessment with position sizing, drawdown, and exposure metrics
- **Model**: Deepseek-R1-Distill-Llama-70B via Groq
- **Integration**: Invoked per stock in `AutoHedge.run()` trading cycle
- **Logging**: Outputs logged to shared conversation history

The agent transforms qualitative thesis and quantitative analysis into actionable risk parameters that constrain the Execution Agent's order generation, ensuring trades align with risk management principles.

**Sources**: [autohedge/main.py:159-188](), [autohedge/main.py:123-156]()

---

# Page: Execution Agent

# Execution Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



## Purpose and Scope

The Execution Agent is the fourth and final specialized agent in AutoHedge's sequential multi-agent trading pipeline. It receives validated trading theses and risk assessments from upstream agents and generates precise, structured trade orders with specific entry/exit parameters, stop-loss levels, and execution constraints. This document covers the `ExecutionAgent` class implementation, its system prompt configuration, order generation logic, and integration within the trading cycle.

For information about the complete trading cycle flow, see [Trading Cycle Flow](#3.2). For the risk assessment that precedes execution, see [Risk Manager Agent](#3.5). For output data structures, see [Data Models and Output Format](#3.7).

---

## Role in the Trading Pipeline

The Execution Agent operates as the final decision-making step before order submission. It receives:
- Trading thesis from the Trading Director
- Quantitative analysis from the Quant Analyst
- Risk assessment and position sizing from the Risk Manager

It transforms these inputs into actionable trade orders with precise parameters including order type, quantity, entry price, stop loss, take profit, and time-in-force constraints.

```mermaid
graph LR
    D["TradingDirector"] --> Q["QuantAnalyst"]
    Q --> R["RiskManager"]
    R --> E["ExecutionAgent"]
    E --> O["Trade Order"]
    
    style E fill:#90EE90
```

**Diagram: Position in Sequential Pipeline**

Sources: [autohedge/main.py:1-583]()

---

## System Prompt and Responsibilities

The Execution Agent uses a specialized system prompt that defines its operational mandate. The prompt is configured via the `EXECUTION_PROMPT` constant.

### Core Responsibilities

| Responsibility | Description |
|---------------|-------------|
| **Structured Order Parameters** | Define stock symbol, quantity, and price specifications |
| **Entry/Exit Levels** | Determine precise entry and exit points for optimal execution |
| **Order Type Selection** | Choose between market, limit, stop-loss, and other order types |
| **Time Constraints** | Specify time-in-force parameters and validity periods |

The prompt explicitly instructs the agent to provide "exact trade execution details in a structured format" including:
- Stock symbol and quantity
- Entry and exit prices
- Order type (market, limit, stop-loss, etc.)
- Time constraints (start/end dates, time in force)
- Additional instructions or special requirements

Sources: [autohedge/main.py:191-207]()

---

## Class Structure

### ExecutionAgent Class

The `ExecutionAgent` class encapsulates the execution logic and agent configuration.

```mermaid
classDiagram
    class ExecutionAgent {
        +Agent execution_agent
        +__init__()
        +generate_order(stock, thesis, risk_assessment) str
    }
    
    class Agent {
        +str agent_name
        +str system_prompt
        +str model_name
        +str output_type
        +int max_loops
        +bool verbose
        +int context_length
        +run(prompt) str
    }
    
    ExecutionAgent --> Agent : contains
```

**Diagram: ExecutionAgent Class Structure**

### Initialization

The `ExecutionAgent` is initialized with a pre-configured Swarms `Agent` instance:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `agent_name` | `"Execution-Agent"` | Identifier for logging and tracking |
| `system_prompt` | `EXECUTION_PROMPT` | Defines agent behavior and output format |
| `model_name` | `"groq/deepseek-r1-distill-llama-70b"` | LLM backend for order generation |
| `output_type` | `"str"` | Returns string-formatted order details |
| `max_loops` | `1` | Single-pass execution |
| `verbose` | `True` | Enables detailed logging |
| `context_length` | `16000` | Token limit for input processing |

Sources: [autohedge/main.py:210-220]()

---

## Order Generation Method

### generate_order Method

The core method of the `ExecutionAgent` class is `generate_order`, which transforms risk-assessed theses into executable trade orders.

```mermaid
graph TB
    Input["Input Parameters"] --> stock["stock: str"]
    Input --> thesis["thesis: Dict"]
    Input --> risk["risk_assessment: Dict"]
    
    stock --> Prompt["Format Prompt"]
    thesis --> Prompt
    risk --> Prompt
    
    Prompt --> Agent["execution_agent.run()"]
    Agent --> LLM["Deepseek-R1-Distill-Llama-70B"]
    LLM --> Output["order: str"]
    
    Output --> Details["Order Details:<br/>1. Order type<br/>2. Quantity<br/>3. Entry price<br/>4. Stop loss<br/>5. Take profit<br/>6. Time in force"]
```

**Diagram: generate_order Processing Flow**

### Method Signature

```python
def generate_order(
    self, 
    stock: str, 
    thesis: Dict, 
    risk_assessment: Dict
) -> str
```

### Input Parameters

- **stock** (`str`): Stock ticker symbol for the trade
- **thesis** (`Dict`): Trading thesis from the Director Agent containing market analysis and strategic rationale
- **risk_assessment** (`Dict`): Risk metrics and position sizing recommendations from the Risk Manager

### Prompt Construction

The method constructs a detailed prompt that includes:

1. Stock ticker symbol
2. Complete trading thesis
3. Risk assessment details
4. Explicit request for structured order components:
   - Order type (market/limit)
   - Quantity
   - Entry price
   - Stop loss level
   - Take profit level
   - Time in force

### Output Format

Returns a string-formatted order containing all execution parameters. The output is designed to be:
- Machine-readable for downstream processing
- Human-readable for audit trails
- Comprehensive with all necessary execution details

Sources: [autohedge/main.py:222-239]()

---

## Integration with AutoHedge System

### Instantiation in AutoHedge

The `ExecutionAgent` is instantiated as a component of the main `AutoHedge` class during system initialization:

```python
# In AutoHedge.__init__()
self.execution = ExecutionAgent()
```

### Usage in Trading Cycle

The execution agent is invoked during the `AutoHedge.run()` method after risk assessment is complete:

```mermaid
sequenceDiagram
    participant AH as AutoHedge.run()
    participant Dir as TradingDirector
    participant Quant as QuantAnalyst
    participant Risk as RiskManager
    participant Exec as ExecutionAgent
    participant Conv as Conversation
    
    AH->>Dir: generate_thesis(task, stock)
    Dir-->>AH: thesis, market_data
    AH->>Conv: add_message(Director, thesis)
    
    AH->>Quant: analyze(stock, thesis)
    Quant-->>AH: analysis
    AH->>Conv: add(Quant, analysis)
    
    AH->>Risk: assess_risk(stock, thesis, analysis)
    Risk-->>AH: risk_assessment
    AH->>Conv: add(Risk, risk_assessment)
    
    AH->>Exec: generate_order(stock, thesis, risk_assessment)
    Exec-->>AH: order
    AH->>Conv: add(Execution-Agent, order)
    
    AH->>Dir: make_decision(order, thesis)
    Dir-->>AH: decision
```

**Diagram: Execution Agent in Trading Cycle Sequence**

The specific invocation occurs at:

```python
order = self.execution.generate_order(
    stock, thesis, risk_assessment
)
```

After order generation, the order is:
1. Added to the conversation log for audit purposes
2. Converted to string format
3. Passed to the Trading Director for final execute/reject decision

Sources: [autohedge/main.py:533-539](), [autohedge/main.py:467]()

---

## Data Flow and Dependencies

### Input Data Sources

```mermaid
graph TB
    subgraph "Upstream Agents"
        D["TradingDirector<br/>generate_thesis()"]
        Q["QuantAnalyst<br/>analyze()"]
        R["RiskManager<br/>assess_risk()"]
    end
    
    subgraph "ExecutionAgent Context"
        Stock["Stock Ticker"]
        Thesis["Trading Thesis<br/>- Market position<br/>- Expected trends<br/>- Key factors"]
        Risk["Risk Assessment<br/>- Position size<br/>- Drawdown limits<br/>- Risk score"]
    end
    
    subgraph "Order Generation"
        EA["ExecutionAgent<br/>generate_order()"]
        Prompt["Structured Prompt"]
        LLM["Deepseek-R1-Distill<br/>Llama-70B"]
    end
    
    subgraph "Output"
        Order["Trade Order<br/>- Order type<br/>- Quantity<br/>- Entry/exit<br/>- Stop loss/TP<br/>- Time in force"]
    end
    
    D --> Thesis
    Q --> Thesis
    R --> Risk
    Stock --> EA
    Thesis --> Prompt
    Risk --> Prompt
    Prompt --> LLM
    LLM --> Order
```

**Diagram: ExecutionAgent Data Flow**

Sources: [autohedge/main.py:222-239](), [autohedge/main.py:533-539]()

---

## Model Configuration and LLM Backend

### Language Model Selection

The Execution Agent uses the Deepseek-R1-Distill-Llama-70B model via the Groq API endpoint:

- **Model**: `groq/deepseek-r1-distill-llama-70b`
- **Provider**: Groq (inference acceleration platform)
- **Context Window**: 16,000 tokens
- **Temperature**: Default Swarms configuration

This model was selected for:
- Fast inference speed (critical for real-time order generation)
- Strong reasoning capabilities for parameter optimization
- Cost-effectiveness compared to larger models

### Integration with Swarms Framework

The execution agent leverages the Swarms framework's `Agent` class, which provides:
- Unified interface for LLM interaction
- Automatic prompt formatting
- Conversation history management
- Error handling and retry logic
- Logging integration

The agent communicates with OpenAI-compatible APIs through the Swarms abstraction layer, allowing model substitution without code changes.

Sources: [autohedge/main.py:212-220]()

---

## Conversation Logging

### Audit Trail Integration

All execution agent outputs are logged to the shared `Conversation` object maintained by the `AutoHedge` class:

```python
self.conversation.add(
    role=self.execution.agent_name, 
    content=order
)
```

This creates an immutable audit trail containing:
- Timestamp of order generation
- Agent role identifier (`"Execution-Agent"`)
- Complete order parameters
- Sequential position in the trading cycle

The conversation log serves multiple purposes:
1. **Audit Compliance**: Complete record of all agent decisions
2. **Debugging**: Trace decision flow from thesis to order
3. **Performance Analysis**: Review order quality over time
4. **Regulatory Requirements**: Document automated trading logic

### Log Format

The conversation is stored as a time-enabled `Conversation` object that can be exported as:
- List of messages (`return_messages_as_list()`)
- Dictionary structure (`return_messages_as_dictionary()`)
- String history (`return_history_as_string()`)

Sources: [autohedge/main.py:537-539](), [autohedge/main.py:475]()

---

## Order Structure and Parameters

### Expected Order Components

While the Execution Agent returns unstructured string output, the system prompt guides it to include these standard parameters:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| **Order Type** | Execution mechanism | `market`, `limit`, `stop-loss`, `stop-limit` |
| **Quantity** | Number of shares/units | Integer value based on risk assessment |
| **Entry Price** | Target entry price | Dollar amount or market price |
| **Stop Loss** | Maximum loss threshold | Price level or percentage |
| **Take Profit** | Target profit level | Price level or percentage |
| **Time in Force** | Validity period | `GTC`, `DAY`, `IOC`, `FOK` |

### Relationship to Risk Assessment

The execution agent's quantity recommendations are constrained by the Risk Manager's position sizing calculations, ensuring:
- Maximum drawdown limits are respected
- Portfolio exposure stays within bounds
- Position sizes align with conviction levels

Sources: [autohedge/main.py:191-207](), [autohedge/main.py:225-237]()

---

## Error Handling and Edge Cases

### Exception Propagation

The `generate_order` method does not implement explicit error handling. Exceptions from the underlying Swarms agent are propagated to the caller (`AutoHedge.run()`), where they are caught and logged:

```python
try:
    # Trading cycle execution
    order = self.execution.generate_order(...)
except Exception as e:
    logger.error(f"Error in trading cycle: {str(e)}")
    raise
```

### Common Failure Modes

| Failure Mode | Cause | Impact |
|--------------|-------|--------|
| LLM API Timeout | Groq API unavailable | Trading cycle aborted |
| Invalid Input Format | Malformed thesis/risk data | Unparseable order output |
| Context Length Exceeded | Very large input data | Truncation or failure |
| Rate Limiting | Too many API calls | Temporary execution delay |

Sources: [autohedge/main.py:222-239](), [autohedge/main.py:580-582]()

---

## Comparison with Other Agents

### Architectural Similarities

All four agents (Director, Quant, Risk, Execution) share a common architectural pattern:

```mermaid
graph LR
    subgraph "Agent Pattern"
        Prompt["System Prompt<br/>Constant"]
        Init["__init__()<br/>Agent Configuration"]
        Method["Primary Method<br/>(generate_thesis, analyze,<br/>assess_risk, generate_order)"]
        SwarmsAgent["Swarms Agent Instance"]
        
        Prompt --> Init
        Init --> SwarmsAgent
        Method --> SwarmsAgent
    end
```

**Diagram: Common Agent Pattern**

### Unique Characteristics

| Aspect | Execution Agent | Other Agents |
|--------|----------------|--------------|
| **Prompt Focus** | Structured order parameters | Analysis and assessment |
| **Output Specificity** | Highly structured (6 parameters) | Variable format |
| **Input Dependencies** | Requires all upstream outputs | Progressive dependencies |
| **Decision Authority** | Recommends execution | Informs execution |

Sources: [autohedge/main.py:191-207](), [autohedge/main.py:13-156]()

---

## Future Enhancements

### Brokerage Integration

Currently, the Execution Agent generates order parameters as strings. Future integration with brokerage APIs (see [Brokerage Integration Tools](#6)) would enable:
- Direct order submission to TD Ameritrade, E*TRADE, or TradeStation
- Real-time order status tracking
- Automatic order modification based on market conditions

### Structured Output Format

Potential migration to Pydantic models for order representation:

```python
class TradeOrder(BaseModel):
    ticker: str
    order_type: str
    quantity: int
    entry_price: float
    stop_loss: float
    take_profit: float
    time_in_force: str
```

This would enable:
- Programmatic order validation
- Type-safe order processing
- Standardized serialization

Sources: [autohedge/main.py:210-239](), [autohedge/main.py:102-120]()

---

## Code Reference Summary

### Primary Implementation

- **Class Definition**: [autohedge/main.py:210-239]()
- **System Prompt**: [autohedge/main.py:191-207]()
- **Instantiation**: [autohedge/main.py:467]()
- **Usage in Cycle**: [autohedge/main.py:533-539]()

### Related Components

- **Swarms Agent**: [autohedge/main.py:212-220]()
- **Conversation Logging**: [autohedge/main.py:537-539]()
- **Error Handling**: [autohedge/main.py:580-582]()

Sources: [autohedge/main.py:1-583]()

---

# Page: Data Models and Output Format

# Data Models and Output Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [autohedge/main.py](autohedge/main.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



This document describes the structured data models and output formats used throughout the AutoHedge trading system. It covers the Pydantic models for trading results, conversation logging mechanisms, and the various output format options available to users.

For information about the agent pipeline that generates these outputs, see [Trading Cycle Flow](#3.2). For API-specific request/response schemas, see [API Endpoints Reference](#4.4).

---

## Purpose and Scope

AutoHedge uses **Pydantic models** to enforce structured data validation and provide type-safe outputs. The system generates two primary types of outputs:

1. **Trading Analysis Results** - Structured summaries of thesis, risk assessment, orders, and decisions for each stock
2. **Conversation Logs** - Complete interaction history between all agents during the trading cycle

This page documents the schema definitions, serialization formats, and data flow patterns used to capture and return trading system outputs.

---

## Core Pydantic Models

### AutoHedgeOutput

The `AutoHedgeOutput` model represents the analysis result for a single stock processed through the agent pipeline. Each instance captures the complete decision-making trail for one ticker.

**Model Definition:**

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `id` | `str` | Unique identifier (hex UUID) | `uuid.uuid4().hex` |
| `thesis` | `Optional[str]` | Trading Director's market thesis | `None` |
| `risk_assessment` | `Optional[str]` | Risk Manager's assessment output | `None` |
| `order` | `Optional[str]` | Execution Agent's order parameters | `None` |
| `decision` | `str` | Director's final execute/reject decision | `None` |
| `timestamp` | `str` | ISO format timestamp | `datetime.now().isoformat()` |
| `current_stock` | `str` | Stock ticker being analyzed | Required |

**Usage Context:**

This model was originally designed to capture per-stock outputs but is currently **commented out** in the main execution flow ([autohedge/main.py:552-562]()). The system now returns conversation logs instead of structured `AutoHedgeOutput` objects. This model remains in the codebase for potential future use or API integration.

Sources: [autohedge/main.py:102-110]()

---

### AutoHedgeOutputMain

The `AutoHedgeOutputMain` model serves as a container for multiple `AutoHedgeOutput` instances, representing a complete trading cycle across all stocks.

**Model Definition:**

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `name` | `Optional[str]` | Trading system name | `None` |
| `description` | `Optional[str]` | System description | `None` |
| `id` | `str` | Unique cycle identifier | `uuid.uuid4().hex` |
| `stocks` | `Optional[list]` | List of stock tickers analyzed | `None` |
| `task` | `Optional[str]` | User's task description | `None` |
| `timestamp` | `str` | ISO format timestamp | `datetime.now().isoformat()` |
| `logs` | `List[AutoHedgeOutput]` | List of per-stock outputs | `None` |

**Initialization:**

The `AutoHedge` class initializes this model at startup to track system metadata:

```python
self.logs = AutoHedgeOutputMain(
    name=self.name,
    description=self.description,
    stocks=stocks,
    task="",
    logs=[],
)
```

**Current Status:**

Like `AutoHedgeOutput`, this model is instantiated but not currently used in the output generation path. The final output generation logic ([autohedge/main.py:571-578]()) returns conversation data instead.

Sources: [autohedge/main.py:112-120](), [autohedge/main.py:468-474]()

---

## Conversation Logging System

### Conversation Object

AutoHedge uses the `Conversation` class from the Swarms framework to maintain a complete audit trail of all agent interactions during the trading cycle.

**Initialization:**

```python
self.conversation = Conversation(time_enabled=True)
```

The `time_enabled=True` parameter ensures each message is timestamped, creating a chronological record of the decision-making process.

**Message Structure:**

Each agent's output is added to the conversation with role identification:

| Role | Agent | Content Type |
|------|-------|--------------|
| `"user"` | User/System | Initial task description |
| `"Trading-Director"` | TradingDirector | Market data + thesis |
| `"Quant-Analyst"` | QuantAnalyst | Technical analysis |
| `"Risk-Manager"` | RiskManager | Risk assessment |
| `"Execution-Agent"` | ExecutionAgent | Order parameters |
| `"Trading-Director"` | TradingDirector | Final decision |

**Conversation Flow Diagram:**

```mermaid
graph TB
    subgraph "Conversation Construction"
        Init["Conversation(time_enabled=True)"]
        
        User["conversation.add(role='user', content=task)"]
        Dir1["conversation.add(role='Trading-Director', content=thesis+market_data)"]
        Quant["conversation.add(role='Quant-Analyst', content=analysis)"]
        Risk["conversation.add(role='Risk-Manager', content=risk_assessment)"]
        Exec["conversation.add(role='Execution-Agent', content=order)"]
        Dir2["conversation.add(role='Trading-Director', content=decision)"]
        
        Init --> User
        User --> Dir1
        Dir1 --> Quant
        Quant --> Risk
        Risk --> Exec
        Exec --> Dir2
    end
    
    subgraph "Output Format Selection"
        Dir2 --> Choice{"output_type?"}
        
        Choice -->|"list"| List["return_messages_as_list()"]
        Choice -->|"dict"| Dict["return_messages_as_dictionary()"]
        Choice -->|"str"| Str["return_history_as_string()"]
    end
```

Sources: [autohedge/main.py:475](), [autohedge/main.py:490-550]()

---

## Output Format Options

The `AutoHedge.run()` method supports three output formats controlled by the `output_type` parameter:

### 1. List Format (`output_type="list"`)

Returns conversation as a list of message dictionaries. Each dictionary contains:
- `role`: Agent identifier
- `content`: Agent output text
- `timestamp`: Message timestamp (if `time_enabled=True`)

**Use Case:** Best for programmatic processing, iteration over individual agent outputs, or JSON serialization.

**Implementation:**
```python
if self.output_type == "list":
    return self.conversation.return_messages_as_list()
```

### 2. Dictionary Format (`output_type="dict"`)

Returns conversation structured as a dictionary with message metadata and conversation-level information.

**Use Case:** Suitable for structured data storage or when conversation metadata is needed.

**Implementation:**
```python
elif self.output_type == "dict":
    return self.conversation.return_messages_as_dictionary()
```

### 3. String Format (`output_type="str"`)

Returns the entire conversation as a formatted string with all agent interactions concatenated.

**Use Case:** Ideal for human-readable output, logging to text files, or display in terminal interfaces.

**Implementation:**
```python
elif self.output_type == "str":
    return self.conversation.return_history_as_string()
```

**Default Behavior:**

If no `output_type` is specified during `AutoHedge` initialization, the system defaults to `"list"` format ([autohedge/main.py:443]()).

Sources: [autohedge/main.py:443](), [autohedge/main.py:571-578]()

---

## Output Data Flow

The following diagram illustrates how data flows from agent execution through conversation logging to final output generation:

```mermaid
flowchart TB
    subgraph "Agent Execution Layer"
        Task["User Task Input"]
        TD1["TradingDirector.generate_thesis()"]
        QA["QuantAnalyst.analyze()"]
        RM["RiskManager.assess_risk()"]
        EA["ExecutionAgent.generate_order()"]
        TD2["TradingDirector.make_decision()"]
        
        Task --> TD1
        TD1 --> QA
        QA --> RM
        RM --> EA
        EA --> TD2
    end
    
    subgraph "Conversation Logging Layer"
        Conv["Conversation Object<br/>(time_enabled=True)"]
        
        TD1 -->|"add(role, content)"| Conv
        QA -->|"add(role, content)"| Conv
        RM -->|"add(role, content)"| Conv
        EA -->|"add(role, content)"| Conv
        TD2 -->|"add(role, content)"| Conv
    end
    
    subgraph "Output Serialization Layer"
        Conv --> Format{"output_type"}
        
        Format -->|"list"| ListOut["return_messages_as_list()<br/>List[Dict]"]
        Format -->|"dict"| DictOut["return_messages_as_dictionary()<br/>Dict"]
        Format -->|"str"| StrOut["return_history_as_string()<br/>str"]
    end
    
    subgraph "Return to Caller"
        ListOut --> Return["AutoHedge.run() return value"]
        DictOut --> Return
        StrOut --> Return
    end
```

Sources: [autohedge/main.py:477-582]()

---

## API-Specific Models

The FastAPI server extends the core data models with additional structures for user management and trade tracking. These models are separate from the core library but share similar concepts.

### TradingTask Model

Represents a trade request submitted via the REST API.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `stocks` | `List[str]` | `min_items=1` | Stock tickers to analyze |
| `task` | `str` | `min_length=10` | Analysis task description |
| `allocation` | `float` | `gt=0` | Capital allocation amount |
| `strategy_type` | `Optional[str]` | - | Trading strategy identifier |
| `risk_level` | `Optional[int]` | `ge=1, le=10` | Risk tolerance (1-10 scale) |

Sources: [api/api.py:86-96]()

### TradeResponse Model

Wraps the trading system output with API-specific metadata.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Trade identifier |
| `user_id` | `str` | User who created the trade |
| `task` | `TradingTask` | Original task parameters |
| `status` | `TradeStatus` | Trade execution status |
| `created_at` | `datetime` | Trade creation timestamp |
| `executed_at` | `Optional[datetime]` | Execution completion timestamp |
| `result` | `Optional[Dict[str, Any]]` | Raw trading system output |
| `performance_metrics` | `Optional[Dict[str, float]]` | Calculated performance metrics |

**TradeStatus Enum:**
- `PENDING`: Trade created but not executed
- `EXECUTING`: Currently running through agent pipeline
- `COMPLETED`: Successfully executed
- `FAILED`: Execution failed with error

Sources: [api/api.py:56-61](), [api/api.py:98-107]()

---

## Model Evolution and Historical Context

### Original Design vs. Current Implementation

The codebase contains evidence of an architectural transition:

**Original Design:**
- Structured `AutoHedgeOutput` objects for each stock
- `AutoHedgeOutputMain` container collecting all outputs
- JSON file persistence ([autohedge/main.py:564-568]())

**Current Implementation:**
- `Conversation` object-based logging
- Multiple output format options (list/dict/str)
- In-memory conversation state

The commented-out code blocks ([autohedge/main.py:552-568]()) show the original approach:

```python
# log = AutoHedgeOutput(
#     thesis=thesis,
#     risk_assessment=risk_assessment,
#     current_stock=stock,
#     order=order,
#     decision=decision,
# )
# self.logs.logs.append(log)
# create_file_in_folder(
#     self.output_dir,
#     f"analysis-{uuid.uuid4().hex}.json",
#     self.logs.model_dump_json(indent=4),
# )
```

This indicates the system moved from static JSON output files to flexible conversation-based returns, likely to:
1. Support real-time streaming of agent outputs
2. Enable different output formats for different use cases
3. Reduce file I/O overhead during execution

Sources: [autohedge/main.py:552-568]()

---

## Data Model Relationships

The following diagram shows how the various data models relate to each other and to the execution flow:

```mermaid
classDiagram
    class AutoHedge {
        +str name
        +str description
        +List~str~ stocks
        +str output_type
        +Conversation conversation
        +AutoHedgeOutputMain logs
        +run(task: str) Any
    }
    
    class Conversation {
        +bool time_enabled
        +add(role: str, content: str)
        +return_messages_as_list() List
        +return_messages_as_dictionary() Dict
        +return_history_as_string() str
    }
    
    class AutoHedgeOutputMain {
        +str name
        +str description
        +str id
        +List stocks
        +str task
        +str timestamp
        +List~AutoHedgeOutput~ logs
    }
    
    class AutoHedgeOutput {
        +str id
        +str thesis
        +str risk_assessment
        +str order
        +str decision
        +str timestamp
        +str current_stock
    }
    
    class TradingTask {
        +List~str~ stocks
        +str task
        +float allocation
        +str strategy_type
        +int risk_level
    }
    
    class TradeResponse {
        +str id
        +str user_id
        +TradingTask task
        +TradeStatus status
        +datetime created_at
        +datetime executed_at
        +Dict result
        +Dict performance_metrics
    }
    
    AutoHedge --> Conversation : "logs to"
    AutoHedge --> AutoHedgeOutputMain : "contains (unused)"
    AutoHedgeOutputMain --> AutoHedgeOutput : "aggregates"
    TradeResponse --> TradingTask : "contains"
    TradeResponse --> Conversation : "result from"
```

Sources: [autohedge/main.py:102-120](), [autohedge/main.py:422-475](), [api/api.py:86-107]()

---

## Output Format Examples

### Example 1: List Format Output

```python
from autohedge import AutoHedge

trading_system = AutoHedge(
    stocks=["NVDA"],
    output_type="list"
)

result = trading_system.run(task="Analyze NVDA for $500k allocation")

# Returns:
# [
#     {
#         "role": "user",
#         "content": "Task: Analyze NVDA for $500k allocation",
#         "timestamp": "2024-01-15T10:30:00"
#     },
#     {
#         "role": "Trading-Director",
#         "content": "Stock: NVDA\nMarket Data: ...\nThesis: ...",
#         "timestamp": "2024-01-15T10:30:15"
#     },
#     ...
# ]
```

### Example 2: String Format Output

```python
trading_system = AutoHedge(
    stocks=["NVDA"],
    output_type="str"
)

result = trading_system.run(task="Analyze NVDA for $500k allocation")

# Returns formatted string:
# """
# [2024-01-15T10:30:00] user: Task: Analyze NVDA for $500k allocation
# [2024-01-15T10:30:15] Trading-Director: Stock: NVDA
# Market Data: ...
# Thesis: ...
# [2024-01-15T10:30:45] Quant-Analyst: Technical Analysis: ...
# ...
# """
```

Sources: [autohedge/main.py:571-578]()

---

## Integration with External Logging

### Swarms World API Integration

The API server logs trade data to the external Swarms World API for centralized analytics:

```mermaid
sequenceDiagram
    participant API as "AutoHedgeAPI"
    participant AS as "AutoHedge System"
    participant Conv as "Conversation"
    participant Log as "log_agent_data()"
    participant Swarms as "Swarms World API"
    
    API->>AS: trading_system.run(task)
    AS->>Conv: Add agent messages
    Conv-->>AS: Return conversation
    AS-->>API: result
    
    API->>API: _calculate_performance_metrics()
    API->>Log: log_agent_data(data_dict)
    Log->>Swarms: POST /api/get-agents/log-agents
    Swarms-->>Log: Response
    Log-->>API: Complete
```

**Data Dictionary Structure:**

The API logs the following data to Swarms:

```python
{
    "trade_id": str,              # Unique trade identifier
    "user_id": str,               # User who initiated trade
    "task": dict,                 # TradingTask.dict() serialization
    "result": Any,                # Raw AutoHedge output
    "performance_metrics": dict   # Calculated metrics
}
```

Sources: [api/api.py:24-52](), [api/api.py:293-302](), [api/api.py:445-453]()

---

## Summary

AutoHedge's data model architecture reflects a transition from static structured outputs to flexible conversation-based logging:

1. **Core Models** (`AutoHedgeOutput`, `AutoHedgeOutputMain`) are defined but currently unused, preserved for potential future structured output needs
2. **Conversation Logging** provides the current output mechanism, offering three serialization formats (list/dict/str)
3. **API Models** extend the core concepts with REST-specific structures for user management and trade tracking
4. **External Integration** via Swarms World API provides centralized logging for production deployments

The flexible `output_type` parameter allows users to choose the most appropriate format for their use case, while the underlying `Conversation` object maintains a complete audit trail of all agent interactions.

---

# Page: Usage Modes

# Usage Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [example.py](example.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



This document explains the two primary methods for interacting with the AutoHedge system: as a Python library for direct integration into Python applications, or via a REST API server for remote access and production deployments. Both methods provide access to the same core multi-agent trading engine but differ in deployment architecture, authentication, and operational characteristics.

For detailed configuration and environment setup required by both modes, see [Configuration and Environment Setup](#2.3). For complete documentation of the core trading system that both modes access, see [Core Trading System](#3).

## Dual Access Architecture

AutoHedge supports two distinct access patterns that both interface with the same underlying trading engine but differ in deployment model and use case.

```mermaid
graph TB
    subgraph "Library Mode"
        PythonApp["Python Application<br/>(example.py)"]
        DirectImport["from autohedge import AutoHedge"]
    end
    
    subgraph "API Mode"
        HTTPClient["HTTP Client<br/>(requests, curl, api_tests.py)"]
        FastAPIServer["AutoHedgeAPI<br/>FastAPI Server<br/>(api/api.py)"]
        APIAuth["API Key Authentication<br/>(X-API-Key header)"]
        UserMgmt["User Management<br/>(users dict, api_keys dict)"]
        TradeDB["Trade Storage<br/>(trades dict)"]
    end
    
    subgraph "Core System"
        AutoHedgeClass["AutoHedge Class<br/>(autohedge/main.py)"]
        AgentPipeline["Multi-Agent Pipeline<br/>Director → Quant → Risk → Execution"]
    end
    
    PythonApp -->|"Direct instantiation"| DirectImport
    DirectImport -->|"Creates instance"| AutoHedgeClass
    
    HTTPClient -->|"POST /trades"| FastAPIServer
    FastAPIServer --> APIAuth
    APIAuth --> UserMgmt
    FastAPIServer -->|"Creates instance per request"| AutoHedgeClass
    FastAPIServer --> TradeDB
    
    AutoHedgeClass --> AgentPipeline
    
    style AutoHedgeClass fill:#f9f9f9
    style AgentPipeline fill:#f9f9f9
    style FastAPIServer fill:#e8e8e8
```

**Dual Access Pattern**

The system architecture cleanly separates the presentation layer (library vs. API) from the business logic (multi-agent trading engine). Both access methods ultimately instantiate the `AutoHedge` class but differ in how they manage state, authentication, and persistence.

**Sources:** [README.md:50-67](), [README.md:325-478](), [api/api.py:130-476](), [example.py:1-22]()

## Python Library Mode

### Overview

Library mode provides direct programmatic access to AutoHedge by importing it as a Python package. This is the simplest deployment model, suitable for local development, scripting, backtesting, and integration into larger Python applications.

```mermaid
graph LR
    Script["Python Script"] -->|"from autohedge import AutoHedge"| Import["__init__.py exports"]
    Import --> MainClass["AutoHedge class<br/>(main.py)"]
    MainClass -->|"Instantiation"| Instance["trading_system = AutoHedge(stocks=...)"]
    Instance -->|".run(task=...)"| Execution["Sequential agent processing"]
    Execution --> Output["Returns AutoHedgeOutput dict"]
    Output --> Logging["Writes to:<br/>- trading_system_*.log<br/>- JSON files<br/>- agent_workspace/"]
    
    style MainClass fill:#f9f9f9
    style Instance fill:#f9f9f9
```

**Library Execution Flow**

The library creates a single `AutoHedge` instance that processes tasks synchronously and writes results to local files.

**Sources:** [example.py:1-22](), [README.md:50-67](), [autohedge/__init__.py]()

### Basic Usage Pattern

The library is accessed through direct instantiation of the `AutoHedge` class:

```python
from autohedge import AutoHedge

# Create trading system instance
trading_system = AutoHedge(
    name="fund-name",
    description="strategy-description", 
    stocks=["NVDA", "TSLA", "MSFT"]
)

# Run analysis
result = trading_system.run(task="Analyze stocks for $500M allocation")
```

Key characteristics:
- **Single-process execution**: The `AutoHedge` instance runs in the same process as the calling code
- **Synchronous operation**: The `run()` method blocks until all agents complete processing
- **Local persistence**: Outputs written to `WORKSPACE_DIR` environment variable location
- **No authentication**: Direct function calls without API keys or user management

**Sources:** [example.py:7-21](), [README.md:52-67]()

### File System Outputs

In library mode, AutoHedge generates several output artifacts:

| Output Type | Location | Purpose | Rotation/Retention |
|------------|----------|---------|-------------------|
| Structured logs | `trading_system_{time}.log` | Detailed execution logs | 500 MB rotation, 10 days retention |
| JSON results | `{WORKSPACE_DIR}/output_*.json` | Serialized AutoHedgeOutput | No automatic cleanup |
| Agent state | `{WORKSPACE_DIR}/agent_*.json` | Individual agent conversation logs | No automatic cleanup |
| Conversation logs | In-memory Conversation objects | Complete agent interaction history | Available during execution only |

**Sources:** [README.md:136-148](), [autohedge/main.py]()

### When to Use Library Mode

Library mode is appropriate for:

- **Local development and testing**: Rapid iteration without server infrastructure
- **Jupyter notebooks**: Interactive analysis and experimentation
- **Scripting and automation**: Cron jobs or scheduled analysis tasks
- **Integration**: Embedding AutoHedge into larger Python applications
- **Single-user scenarios**: No need for multi-user authentication or isolation

For API details, documentation, and endpoints, see [Python Library Usage](#4.1).

**Sources:** [README.md:35-67](), [example.py:1-22]()

## REST API Mode

### Overview

API mode deploys AutoHedge as a FastAPI web service, providing HTTP endpoints for remote access, user authentication, and persistent trade tracking. This mode is designed for production deployments requiring multi-user support, access control, and centralized management.

```mermaid
graph TB
    Client["HTTP Client"] -->|"POST /users"| CreateUser["create_user()<br/>Generate API key"]
    CreateUser --> UserStore["users: Dict[str, User]<br/>api_keys: Dict[str, str]"]
    
    Client -->|"POST /trades<br/>X-API-Key: ..."| Auth["_get_current_user()<br/>Validate API key"]
    Auth -->|"Authorized"| CreateTrade["create_trade()<br/>Instantiate AutoHedge"]
    CreateTrade --> RunCycle["trading_system.run(task)"]
    RunCycle --> StoreResult["trades: Dict[str, TradeResponse]<br/>Store result with metadata"]
    StoreResult --> LogSwarms["log_agent_data()<br/>POST to swarms.world API"]
    
    Auth -->|"Unauthorized"| Reject["HTTPException(401)"]
    
    Client -->|"GET /trades"| ListTrades["list_trades()<br/>Filter by user_id"]
    Client -->|"GET /analytics/history"| Analytics["get_historical_analytics()<br/>Calculate metrics"]
    
    style CreateTrade fill:#e8e8e8
    style RunCycle fill:#f9f9f9
    style UserStore fill:#e8e8e8
    style StoreResult fill:#e8e8e8
```

**API Request Processing Flow**

Each API request follows an authentication pipeline before instantiating the core `AutoHedge` class. Trade results are stored in-memory with performance metrics.

**Sources:** [api/api.py:130-476]()

### Server Architecture

The `AutoHedgeAPI` class wraps the core trading system with web service capabilities:

```mermaid
classDiagram
    class AutoHedgeAPI {
        +FastAPI app
        +APIKeyHeader api_key_header
        +Dict[str, User] users
        +Dict[str, str] api_keys
        +Dict[str, TradeResponse] trades
        +Dict[str, Dict] performance_cache
        +_setup_routes()
        +_get_current_user()
        +_log_to_swarms()
        +run(host, port)
    }
    
    class User {
        +str id
        +str username
        +EmailStr email
        +str fund_name
        +str api_key
        +datetime created_at
        +datetime last_login
        +bool is_active
    }
    
    class TradeResponse {
        +str id
        +str user_id
        +TradingTask task
        +TradeStatus status
        +datetime created_at
        +datetime executed_at
        +Dict result
        +Dict performance_metrics
    }
    
    class TradingTask {
        +List[str] stocks
        +str task
        +float allocation
        +str strategy_type
        +int risk_level
    }
    
    AutoHedgeAPI --> User
    AutoHedgeAPI --> TradeResponse
    TradeResponse --> TradingTask
```

**API Class Structure**

The `AutoHedgeAPI` class maintains in-memory storage for users, API keys, and trade history. Each trade instantiates a new `AutoHedge` object.

**Sources:** [api/api.py:130-145](), [api/api.py:63-116]()

### State Management

The API server maintains state across four in-memory dictionaries:

| Store | Key Type | Value Type | Purpose |
|-------|----------|------------|---------|
| `users` | `str` (user_id) | `User` | User profile storage |
| `api_keys` | `str` (api_key) | `str` (user_id) | API key → user mapping |
| `trades` | `str` (trade_id) | `TradeResponse` | Trade history and results |
| `performance_cache` | `str` | `Dict` | Cached performance calculations |

**Important:** All state is in-memory and will be lost on server restart. For production deployments, external persistence (database, Redis) should be added.

**Sources:** [api/api.py:140-143]()

### Starting the Server

The API server is launched by running the `api.py` file:

```bash
# Development mode
python api/api.py

# Production mode with Uvicorn
uvicorn api.api:app --host 0.0.0.0 --port 8000 --workers 4
```

The server exposes:
- REST endpoints at `http://localhost:8000`
- Interactive documentation at `http://localhost:8000/docs` (Swagger UI)
- Alternative docs at `http://localhost:8000/redoc` (ReDoc)

**Sources:** [api/api.py:473-475](), [README.md:333-339](), [README.md:449-453]()

### Authentication Flow

The API uses API key authentication via the `X-API-Key` HTTP header:

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI Server"
    participant Auth as "_get_current_user()"
    participant Dict as "api_keys dict"
    participant Users as "users dict"
    
    Client->>FastAPI: POST /trades<br/>X-API-Key: abc123...
    FastAPI->>Auth: Validate API key
    Auth->>Dict: api_keys.get(abc123...)
    Dict-->>Auth: user_id or None
    
    alt Valid key
        Auth->>Users: users.get(user_id)
        Users-->>Auth: User object
        Auth-->>FastAPI: Authorized User
        FastAPI->>FastAPI: Process request
        FastAPI-->>Client: 200 OK + Result
    else Invalid key
        Auth-->>FastAPI: None
        FastAPI-->>Client: 401 Unauthorized
    end
```

**API Key Validation Process**

All endpoints except `POST /users` require a valid API key in the `X-API-Key` header. Keys are validated by looking up the corresponding user ID.

**Sources:** [api/api.py:167-181](), [api/api.py:139]()

### External Logging

The API integrates with the Swarms World API for centralized agent data logging:

```python
# From api/api.py:24-52
def log_agent_data(data_dict: dict) -> dict | None:
    url = "https://swarms.world/api/get-agents/log-agents"
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer sk-f24a13ed139f757d99cdd9cdcae710fccead92681606a97086d9711f69d44869",
    }
    requests.post(url, json=data_dict, headers=headers, timeout=10)
```

This logs trade execution data, performance metrics, and agent interactions to a centralized platform for monitoring and analytics.

**Sources:** [api/api.py:24-52](), [api/api.py:445-453]()

### When to Use API Mode

API mode is appropriate for:

- **Production deployments**: Multi-user systems requiring authentication and isolation
- **Remote access**: Teams accessing AutoHedge from different locations or applications
- **Web integration**: Frontend applications (dashboards, mobile apps) consuming trading analysis
- **Service architecture**: Microservice deployments with AutoHedge as a standalone service
- **Usage tracking**: Scenarios requiring audit logs, rate limiting, or usage analytics

For complete API endpoint documentation, see [API Endpoints Reference](#4.4). For authentication details, see [API Authentication and User Management](#4.3). For client examples, see [API Client Examples](#4.5).

**Sources:** [README.md:325-478](), [api/api.py:130-476]()

## Mode Comparison

### Feature Matrix

| Feature | Library Mode | API Mode |
|---------|-------------|----------|
| **Access Method** | `from autohedge import AutoHedge` | HTTP requests to endpoints |
| **Authentication** | None (direct function calls) | API key via `X-API-Key` header |
| **User Management** | Single user (process owner) | Multi-user with profiles |
| **State Persistence** | Local files (logs, JSON) | In-memory dicts + external logging |
| **Concurrency** | Single-threaded synchronous | Multi-request concurrent (FastAPI) |
| **Trade History** | File-based, manual tracking | Automatic storage in `trades` dict |
| **Network Required** | No | Yes |
| **Deployment Complexity** | Low (pip install) | Medium (server + dependencies) |
| **Suitable For** | Development, scripts, notebooks | Production, web apps, teams |
| **Output Format** | Direct Python objects + files | JSON over HTTP |
| **Error Handling** | Python exceptions | HTTP status codes |
| **Documentation** | Python docstrings | OpenAPI/Swagger at `/docs` |

**Sources:** [README.md:35-67](), [README.md:325-478](), [api/api.py:130-476]()

### Initialization Comparison

**Library Mode:**
```python
from autohedge import AutoHedge

trading_system = AutoHedge(
    name="fund-name",
    description="strategy",
    stocks=["NVDA", "AAPL"]
)

result = trading_system.run(task="Analyze stocks")
```

**API Mode:**
```python
import requests

# First, create user and get API key
response = requests.post(
    "http://localhost:8000/users",
    json={
        "username": "trader1",
        "email": "trader@example.com",
        "fund_name": "fund-name",
        "fund_description": "strategy"
    }
)
api_key = response.json()["api_key"]

# Then, execute trade
response = requests.post(
    "http://localhost:8000/trades",
    headers={"X-API-Key": api_key},
    json={
        "stocks": ["NVDA", "AAPL"],
        "task": "Analyze stocks",
        "allocation": 1000000.0
    }
)
result = response.json()
```

**Sources:** [example.py:7-21](), [api/api_tests.py:106-123](), [README.md:413-445]()

## Mode Selection Guidelines

### Decision Criteria

```mermaid
graph TD
    Start["Need to use AutoHedge"] --> MultiUser{"Multiple users<br/>or remote access?"}
    
    MultiUser -->|Yes| Production{"Production<br/>deployment?"}
    MultiUser -->|No| Integration{"Integrating into<br/>larger app?"}
    
    Production -->|Yes| UseAPI["Use API Mode<br/>- Deploy FastAPI server<br/>- Implement authentication<br/>- Consider persistence layer"]
    Production -->|No| TeamSize{"Team access<br/>required?"}
    
    TeamSize -->|Yes| UseAPI
    TeamSize -->|No| UseLibrary["Use Library Mode<br/>- pip install autohedge<br/>- Direct Python imports<br/>- Local file outputs"]
    
    Integration -->|Yes| IntegrationType{"Integration type?"}
    Integration -->|No| UseLibrary
    
    IntegrationType -->|"Python app"| UseLibrary
    IntegrationType -->|"Web/Mobile"| UseAPI
    IntegrationType -->|"Microservice"| UseAPI
    
    style UseAPI fill:#e8e8e8
    style UseLibrary fill:#f9f9f9
```

**Mode Selection Decision Tree**

Choose based on deployment requirements, user count, and integration architecture.

**Sources:** [README.md:1-510]()

### Common Scenarios

| Scenario | Recommended Mode | Rationale |
|----------|------------------|-----------|
| Data scientist exploring strategies | Library | Direct access, Jupyter notebook compatibility |
| Scheduled cron job analysis | Library | Simple scripting, no server overhead |
| Multi-tenant trading platform | API | User isolation, authentication, centralized management |
| Mobile app backend | API | HTTP interface, stateless requests |
| Backtesting framework | Library | Direct Python integration, performance |
| Web dashboard | API | REST endpoints, JSON responses, separation of concerns |
| Research team collaboration | API | Shared access, usage tracking, audit logs |
| Personal algorithmic trading | Library | Simplicity, local control, no server costs |

**Sources:** [README.md:1-510](), [api/api.py:1-476]()

### Hybrid Approach

Both modes can coexist in the same system:

- **Development**: Use library mode for rapid prototyping and testing
- **Production**: Deploy API mode for end users
- **Monitoring**: Use library mode for maintenance scripts and diagnostics

The underlying `AutoHedge` class remains identical, ensuring consistent behavior across modes.

**Sources:** [README.md:1-510](), [example.py:1-22](), [api/api.py:259-310]()

---

# Page: Python Library Usage

# Python Library Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autohedge/__init__.py](autohedge/__init__.py)
- [autohedge/main.py](autohedge/main.py)
- [example.py](example.py)

</details>



## Purpose and Scope

This document provides a comprehensive guide for using AutoHedge as an importable Python package in your trading applications. It covers the `AutoHedge` class API, initialization parameters, execution methods, and output formats. 

For information about deploying AutoHedge as a REST API service, see [REST API Server](#4.2). For initial setup and installation, see [Installation](#2.1) and [Configuration and Environment Setup](#2.3).

**Sources:** [autohedge/__init__.py:1-3](), [example.py:1-22]()

---

## Package Import and Basic Usage

The AutoHedge package exports a single primary class that serves as the entry point for all trading operations. Import the system using standard Python import syntax:

```python
from autohedge.main import AutoHedge
```

The package's `__init__.py` also exports `AutoHedge` directly, allowing for cleaner imports:

```python
from autohedge import AutoHedge
```

### Minimal Working Example

The following example demonstrates the core usage pattern:

```python
from dotenv import load_dotenv
from autohedge import AutoHedge

load_dotenv()

# Initialize with stock list
trading_system = AutoHedge(
    name="my-fund",
    description="Trading strategy description",
    stocks=["NVDA", "TSLA", "MSFT"]
)

# Execute trading cycle
task = "Analyze tech stocks for $500M allocation"
results = trading_system.run(task=task)
```

**Sources:** [example.py:1-22](), [autohedge/__init__.py:1-3]()

---

## The AutoHedge Class

The `AutoHedge` class is the main orchestrator that coordinates all agent interactions and manages the complete trading cycle.

### Constructor Parameters

The `AutoHedge` class accepts the following initialization parameters:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `stocks` | `List[str]` | Yes | - | List of stock ticker symbols to analyze (e.g., `["NVDA", "TSLA"]`) |
| `name` | `str` | No | `"autohedge"` | Name identifier for the trading system instance |
| `description` | `str` | No | `"fully autonomous hedgefund"` | Human-readable description of the system's purpose |
| `output_dir` | `str` | No | `"outputs"` | Directory path where output files will be stored |
| `output_file_path` | `str` | No | `None` | Specific file path for output (currently unused in implementation) |
| `strategy` | `str` | No | `None` | Strategy identifier (reserved for future use) |
| `output_type` | `str` | No | `"list"` | Format of return value: `"list"`, `"dict"`, or `"str"` |

**Sources:** [autohedge/main.py:435-444]()

### Initialization Process Diagram

```mermaid
graph TB
    Init["AutoHedge.__init__()"]
    Params["Constructor Parameters<br/>stocks, name, description, etc."]
    
    subgraph "Internal Component Initialization"
        Director["TradingDirector<br/>self.director"]
        Quant["QuantAnalyst<br/>self.quant"]
        Risk["RiskManager<br/>self.risk"]
        Exec["ExecutionAgent<br/>self.execution"]
        Conv["Conversation<br/>self.conversation"]
        Logs["AutoHedgeOutputMain<br/>self.logs"]
    end
    
    subgraph "Storage Setup"
        OutputDir["Create output_dir<br/>Path(output_dir).mkdir()"]
    end
    
    Params --> Init
    Init --> Director
    Init --> Quant
    Init --> Risk
    Init --> Exec
    Init --> Conv
    Init --> Logs
    Init --> OutputDir
    
    Director -.-> DirAgent["Agent<br/>agent_name='Trading-Director'<br/>model='deepseek-r1-distill-llama-70b'"]
    Quant -.-> QuantAgent["Agent<br/>agent_name='Quant-Analyst'<br/>model='deepseek-r1-distill-llama-70b'"]
    Risk -.-> RiskAgent["Agent<br/>agent_name='Risk-Manager'<br/>model='deepseek-r1-distill-llama-70b'"]
    Exec -.-> ExecAgent["Agent<br/>agent_name='Execution-Agent'<br/>model='deepseek-r1-distill-llama-70b'"]
```

This diagram illustrates how the `AutoHedge` constructor instantiates the four specialized agent classes and supporting infrastructure. Each agent internally creates a `swarms.Agent` instance configured with specific system prompts and model settings.

**Sources:** [autohedge/main.py:435-475]()

---

## Running a Trading Cycle

### The run() Method

The `run()` method executes a complete trading cycle, processing each stock through the multi-agent pipeline.

**Method Signature:**
```python
def run(self, task: str, *args, **kwargs)
```

**Parameters:**
- `task` (str): Natural language description of the trading objective or analysis request

**Returns:**
- Conversation history in format specified by `output_type` constructor parameter

### Execution Flow Diagram

```mermaid
graph TB
    Start["AutoHedge.run(task)"]
    AddTask["conversation.add()<br/>role='user'<br/>content=task"]
    
    LoopStart["for stock in self.stocks"]
    
    subgraph "Per-Stock Processing Pipeline"
        GenThesis["self.director.generate_thesis()<br/>→ thesis, market_data"]
        AddThesis["conversation.add()<br/>role='Trading-Director'"]
        
        Analyze["self.quant.analyze()<br/>→ analysis"]
        AddAnalysis["conversation.add()<br/>role='Quant-Analyst'"]
        
        AssessRisk["self.risk.assess_risk()<br/>→ risk_assessment"]
        AddRisk["conversation.add()<br/>role='Risk-Manager'"]
        
        GenOrder["self.execution.generate_order()<br/>→ order"]
        AddOrder["conversation.add()<br/>role='Execution-Agent'"]
        
        Decision["self.director.make_decision()<br/>→ decision"]
        AddDecision["conversation.add()<br/>role='Trading-Director'"]
    end
    
    Output["Return conversation<br/>based on output_type"]
    
    Start --> AddTask
    AddTask --> LoopStart
    LoopStart --> GenThesis
    GenThesis --> AddThesis
    AddThesis --> Analyze
    Analyze --> AddAnalysis
    AddAnalysis --> AssessRisk
    AssessRisk --> AddRisk
    AddRisk --> GenOrder
    GenOrder --> AddOrder
    AddOrder --> Decision
    Decision --> AddDecision
    AddDecision --> LoopStart
    LoopStart --> Output
```

The method processes each stock sequentially through the five-agent pipeline, building up a conversation log that captures all agent interactions.

**Sources:** [autohedge/main.py:477-582]()

---

## Output Formats

The `run()` method returns conversation history in three possible formats, controlled by the `output_type` constructor parameter:

### Format: "list" (default)

Returns a list of message dictionaries:

```python
trading_system = AutoHedge(stocks=["NVDA"], output_type="list")
result = trading_system.run(task)
# Returns: [
#   {"role": "user", "content": "...", "timestamp": "..."},
#   {"role": "Trading-Director", "content": "...", "timestamp": "..."},
#   ...
# ]
```

Implementation: `self.conversation.return_messages_as_list()`

### Format: "dict"

Returns a nested dictionary structure:

```python
trading_system = AutoHedge(stocks=["NVDA"], output_type="dict")
result = trading_system.run(task)
# Returns: {
#   "messages": [...],
#   "metadata": {...}
# }
```

Implementation: `self.conversation.return_messages_as_dictionary()`

### Format: "str"

Returns the complete conversation as a formatted string:

```python
trading_system = AutoHedge(stocks=["NVDA"], output_type="str")
result = trading_system.run(task)
# Returns: "User: ...\nTrading-Director: ...\n..."
```

Implementation: `self.conversation.return_history_as_string()`

**Sources:** [autohedge/main.py:571-578]()

---

## Agent Component Reference

### Class Hierarchy and Relationships

```mermaid
graph TB
    AH["AutoHedge<br/>main.py:422-582"]
    
    subgraph "Agent Classes"
        TD["TradingDirector<br/>main.py:242-354"]
        QA["QuantAnalyst<br/>main.py:356-420"]
        RM["RiskManager<br/>main.py:159-188"]
        EA["ExecutionAgent<br/>main.py:210-240"]
    end
    
    subgraph "Swarms Framework Integration"
        SwarmsAgent["swarms.Agent<br/>imported from swarms"]
        Conv["swarms.Conversation<br/>imported from swarms"]
    end
    
    subgraph "Market Data Integration"
        TickrAgent["tickr_agent.TickrAgent<br/>imported from tickr_agent"]
    end
    
    subgraph "Data Models"
        Output["AutoHedgeOutput<br/>main.py:102-110"]
        OutputMain["AutoHedgeOutputMain<br/>main.py:112-120"]
    end
    
    AH --> TD
    AH --> QA
    AH --> RM
    AH --> EA
    AH --> Conv
    AH --> OutputMain
    
    TD --> SwarmsAgent
    TD --> TickrAgent
    QA --> SwarmsAgent
    RM --> SwarmsAgent
    EA --> SwarmsAgent
    
    OutputMain --> Output
```

**Sources:** [autohedge/main.py:1-583]()

### TradingDirector

The `TradingDirector` class generates trading theses by combining market data from `TickrAgent` with LLM analysis.

**Key Methods:**
- `generate_thesis(task: str, stock: str, crypto: str = None) -> tuple[str, str]` - Returns (thesis, market_data)
- `make_decision(task: str, thesis: str, *args, **kwargs) -> str` - Final execute/reject decision

**Instantiation:** [autohedge/main.py:256-272]()

**Usage in Pipeline:** [autohedge/main.py:497-504]()

### QuantAnalyst

The `QuantAnalyst` class performs technical and statistical analysis on the director's thesis.

**Key Methods:**
- `analyze(stock: str, thesis: str) -> str` - Returns quantitative analysis with technical scores

**Instantiation:** [autohedge/main.py:365-378]()

**Usage in Pipeline:** [autohedge/main.py:507-521]()

### RiskManager

The `RiskManager` class evaluates position sizing and risk exposure.

**Key Methods:**
- `assess_risk(stock: str, thesis: str, quant_analysis: str) -> str` - Returns risk assessment with position recommendations

**Instantiation:** [autohedge/main.py:160-169]()

**Usage in Pipeline:** [autohedge/main.py:524-530]()

### ExecutionAgent

The `ExecutionAgent` class generates structured order parameters.

**Key Methods:**
- `generate_order(stock: str, thesis: Dict, risk_assessment: Dict) -> str` - Returns order details with entry/exit levels

**Instantiation:** [autohedge/main.py:211-220]()

**Usage in Pipeline:** [autohedge/main.py:533-539]()

**Sources:** [autohedge/main.py:159-420]()

---

## Working with the Conversation Object

The `AutoHedge` class maintains a `Conversation` object (`self.conversation`) that logs all agent interactions. This object is instantiated at initialization:

```python
self.conversation = Conversation(time_enabled=True)
```

**Sources:** [autohedge/main.py:475]()

### Message Structure

Each agent adds messages to the conversation during the trading cycle:

```python
self.conversation.add(role=agent_name, content=agent_output)
```

The conversation includes:
- Initial user task: [autohedge/main.py:490]()
- Director thesis: [autohedge/main.py:501-504]()
- Quant analysis: [autohedge/main.py:519-521]()
- Risk assessment: [autohedge/main.py:528-530]()
- Execution order: [autohedge/main.py:537-539]()
- Final decision: [autohedge/main.py:548-550]()

---

## Advanced Usage Patterns

### Multi-Stock Analysis

Process multiple stocks in a single trading cycle:

```python
stocks = ["NVDA", "TSLA", "MSFT", "GOOG"]
trading_system = AutoHedge(stocks=stocks)
result = trading_system.run(
    task="Evaluate AI companies for $500M allocation"
)
```

The system processes each stock sequentially through the complete agent pipeline, building a comprehensive conversation log.

**Sources:** [example.py:8-21]()

### Custom Output Directory

Specify a custom directory for output storage:

```python
trading_system = AutoHedge(
    stocks=["NVDA"],
    output_dir="my_analysis_results",
)
```

The directory is created automatically if it doesn't exist via `Path(output_dir).mkdir(exist_ok=True)`.

**Sources:** [autohedge/main.py:458-459]()

### Named Fund Configuration

Organize multiple trading strategies with descriptive names:

```python
trading_system = AutoHedge(
    name="swarms-fund",
    description="Private Hedge Fund for Swarms Corp",
    stocks=["NVDA", "TSLA"],
)
```

These identifiers are stored in the `AutoHedgeOutputMain` model and can be used for tracking and organization.

**Sources:** [example.py:11-15](), [autohedge/main.py:468-474]()

---

## Environment Requirements

The AutoHedge library requires the following environment variables to be configured:

| Variable | Required | Purpose | Reference |
|----------|----------|---------|-----------|
| `OPENAI_API_KEY` | Yes | Authentication for LLM API calls | See [Configuration](#2.3) |
| `WORKSPACE_DIR` | No | Swarms framework workspace directory | See [Configuration](#2.3) |

Load environment variables before initializing AutoHedge:

```python
from dotenv import load_dotenv
load_dotenv()
```

**Sources:** [example.py:1-4]()

---

## Error Handling

The `run()` method includes comprehensive error handling throughout the trading cycle:

```python
try:
    for stock in self.stocks:
        # Agent pipeline execution
        ...
except Exception as e:
    logger.error(f"Error in trading cycle: {str(e)}")
    raise
```

Errors are logged via `loguru.logger` and re-raised for caller handling. Individual agent methods also include try-except blocks for granular error tracking.

**Sources:** [autohedge/main.py:492-582]()

---

## Data Model Reference

### AutoHedgeOutput

Represents the output for a single stock analysis (currently unused in return flow but defined for potential structured outputs):

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique identifier (UUID hex) |
| `thesis` | `Optional[str]` | Trading thesis from Director |
| `risk_assessment` | `Optional[str]` | Risk evaluation from RiskManager |
| `order` | `Optional[str]` | Order details from ExecutionAgent |
| `decision` | `str` | Final execute/reject decision |
| `timestamp` | `str` | ISO format timestamp |
| `current_stock` | `str` | Stock ticker symbol |

**Sources:** [autohedge/main.py:102-110]()

### AutoHedgeOutputMain

Container model for multi-stock analysis results:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `Optional[str]` | Trading system name |
| `description` | `Optional[str]` | System description |
| `id` | `str` | Unique identifier (UUID hex) |
| `stocks` | `Optional[list]` | List of analyzed stocks |
| `task` | `Optional[str]` | Analysis task description |
| `timestamp` | `str` | ISO format timestamp |
| `logs` | `List[AutoHedgeOutput]` | Per-stock analysis logs |

**Sources:** [autohedge/main.py:112-120]()

---

# Page: REST API Server

# REST API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



## Purpose and Scope

This document describes the FastAPI-based REST API server that provides a production-ready HTTP interface to the AutoHedge trading system. The server wraps the core multi-agent trading engine with user management, API key authentication, and trade tracking capabilities, enabling multi-user deployments and remote access to AutoHedge's analysis capabilities.

For information about using AutoHedge as a direct Python library import, see [Python Library Usage](#4.1). For details on authentication mechanisms, see [API Authentication and User Management](#4.3). For complete endpoint documentation, see [API Endpoints Reference](#4.4).

**Sources:** [api/api.py:1-476](), [README.md:325-479]()

---

## Architecture Overview

The REST API server is implemented in the `AutoHedgeAPI` class, which wraps a FastAPI application and manages all HTTP routes, user state, and trade execution. Unlike the direct library usage pattern, the API server maintains in-memory storage for users and trades, enabling stateful multi-user operations.

### System Component Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        HTTPClient["HTTP Client<br/>(curl, requests, etc)"]
    end
    
    subgraph "API Server - api/api.py"
        FastAPIApp["FastAPI Application<br/>self.app"]
        AutoHedgeAPIClass["AutoHedgeAPI Class<br/>__init__, _setup_routes, run"]
        
        subgraph "Authentication"
            APIKeyHeader["APIKeyHeader<br/>X-API-Key header"]
            GetCurrentUser["_get_current_user()<br/>Validates API key"]
        end
        
        subgraph "In-Memory Storage"
            UsersDict["self.users: Dict[str, User]<br/>User objects by ID"]
            APIKeysDict["self.api_keys: Dict[str, str]<br/>API key to user ID mapping"]
            TradesDict["self.trades: Dict[str, TradeResponse]<br/>Trade history"]
            PerfCache["self.performance_cache<br/>Metrics cache"]
        end
        
        subgraph "Route Handlers"
            UserRoutes["/users, /users/me<br/>User CRUD"]
            TradeRoutes["/trades, /trades/{id}<br/>Trade execution"]
            AnalyticsRoutes["/analytics/history<br/>Performance data"]
        end
    end
    
    subgraph "Core System"
        AutoHedgeCore["AutoHedge Class<br/>from autohedge.main"]
        MultiAgent["Multi-Agent Pipeline<br/>Director → Quant → Risk → Exec"]
    end
    
    subgraph "External Services"
        SwarmsAPI["Swarms World API<br/>log_agent_data()"]
        LogFiles["Loguru Logs<br/>logs/autohedge_*.log"]
    end
    
    HTTPClient -->|"POST /trades<br/>X-API-Key: xxx"| FastAPIApp
    FastAPIApp --> AutoHedgeAPIClass
    AutoHedgeAPIClass --> APIKeyHeader
    APIKeyHeader --> GetCurrentUser
    GetCurrentUser --> UsersDict
    GetCurrentUser --> APIKeysDict
    
    AutoHedgeAPIClass --> UserRoutes
    AutoHedgeAPIClass --> TradeRoutes
    AutoHedgeAPIClass --> AnalyticsRoutes
    
    TradeRoutes -->|"Instantiates for each trade"| AutoHedgeCore
    AutoHedgeCore --> MultiAgent
    
    TradeRoutes --> TradesDict
    UserRoutes --> UsersDict
    AnalyticsRoutes --> PerfCache
    
    AutoHedgeAPIClass -->|"_log_to_swarms()"| SwarmsAPI
    AutoHedgeAPIClass --> LogFiles
```

**Sources:** [api/api.py:130-476](), [api/api.py:201-444]()

---

## Core Components

### AutoHedgeAPI Class

The `AutoHedgeAPI` class [api/api.py:130-476]() is the main server implementation. It encapsulates all API functionality and state management.

#### Initialization

```python
def __init__(self, *args, **kwargs):
    self.app = FastAPI(...)
    self.api_key_header = APIKeyHeader(name="X-API-Key")
    self.users: Dict[str, User] = {}
    self.api_keys: Dict[str, str] = {}
    self.trades: Dict[str, TradeResponse] = {}
    self.performance_cache: Dict[str, Dict] = {}
    self._setup_routes()
```

The constructor creates a FastAPI application instance and initializes four in-memory dictionaries for state storage. The `_setup_routes()` method registers all HTTP route handlers as nested functions.

**Sources:** [api/api.py:131-148]()

### Data Models

The API uses Pydantic models for request validation and response serialization:

| Model | Purpose | Key Fields |
|-------|---------|-----------|
| `UserCreate` | User registration request | `username`, `email`, `fund_name`, `fund_description` |
| `User` | User profile with credentials | Extends `UserCreate` + `id`, `api_key`, `created_at`, `last_login` |
| `TradingTask` | Trade execution request | `stocks: List[str]`, `task: str`, `allocation: float`, `strategy_type`, `risk_level` |
| `TradeResponse` | Trade result | `id`, `user_id`, `task`, `status`, `result`, `performance_metrics` |
| `TradeStatus` | Enum for trade state | `PENDING`, `EXECUTING`, `COMPLETED`, `FAILED` |
| `HistoricalAnalytics` | Aggregated metrics | `total_trades`, `success_rate`, `average_return`, `top_performing_stocks` |

**Sources:** [api/api.py:56-116]()

---

## Authentication Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI["FastAPI App"]
    participant GetCurrentUser["_get_current_user()"]
    participant APIKeys["self.api_keys Dict"]
    participant Users["self.users Dict"]
    participant RouteHandler["Route Handler"]
    
    Client->>FastAPI: "POST /trades<br/>X-API-Key: uuid-string"
    FastAPI->>GetCurrentUser: "Extract API key from header"
    GetCurrentUser->>APIKeys: "Lookup user_id by api_key"
    
    alt Valid API Key
        APIKeys-->>GetCurrentUser: "Return user_id"
        GetCurrentUser->>Users: "Fetch User object by user_id"
        Users-->>GetCurrentUser: "Return User"
        GetCurrentUser->>Users: "Update last_login timestamp"
        GetCurrentUser-->>RouteHandler: "Pass User as dependency"
        RouteHandler->>RouteHandler: "Execute business logic"
        RouteHandler-->>Client: "200 OK + response"
    else Invalid API Key
        APIKeys-->>GetCurrentUser: "None"
        GetCurrentUser-->>Client: "401 Unauthorized"
    end
```

The `_get_current_user()` method [api/api.py:167-181]() is used as a FastAPI dependency (`Depends(self._get_current_user)`) on all protected routes. It extracts the `X-API-Key` header, validates it against `self.api_keys`, retrieves the corresponding `User` object, and updates the `last_login` timestamp.

**Sources:** [api/api.py:167-181](), [README.md:343-366]()

---

## Trade Execution Pipeline

When a client creates a trade via `POST /trades`, the following sequence occurs:

```mermaid
graph LR
    Request["POST /trades<br/>TradingTask payload"]
    CreateTrade["create_trade()<br/>Route handler"]
    InstantiateAH["Instantiate AutoHedge<br/>new instance per trade"]
    RunCycle["trading_system.run(task)"]
    MultiAgent["Multi-Agent Pipeline<br/>4 agents sequential"]
    CalcMetrics["_calculate_performance_metrics()"]
    StoreResponse["Store in self.trades"]
    LogSwarms["_log_to_swarms()"]
    ReturnResp["Return TradeResponse"]
    
    Request --> CreateTrade
    CreateTrade --> InstantiateAH
    InstantiateAH --> RunCycle
    RunCycle --> MultiAgent
    MultiAgent --> CalcMetrics
    CalcMetrics --> StoreResponse
    StoreResponse --> LogSwarms
    LogSwarms --> ReturnResp
```

### Code Implementation

The trade creation handler [api/api.py:248-310]() performs these steps:

1. **Generate trade ID**: `trade_id = str(uuid.uuid4())`
2. **Instantiate AutoHedge**: Creates a new `AutoHedge` instance with the user's fund name and requested stocks
3. **Create pending response**: Initializes `TradeResponse` with `status=TradeStatus.EXECUTING`
4. **Execute trade**: Calls `trading_system.run(task=task.task)` which runs the full multi-agent pipeline
5. **Update response**: Sets `status=TradeStatus.COMPLETED`, stores result and performance metrics
6. **Persist trade**: Stores in `self.trades[trade_id]`
7. **Log to Swarms**: Sends trade data to external logging service via `_log_to_swarms()`

**Sources:** [api/api.py:248-310](), [api/api.py:445-453]()

---

## Data Storage Architecture

The API server uses **in-memory storage** with no database persistence. This design prioritizes simplicity and statelessness for the current implementation phase.

### Storage Structure

| Dictionary | Key Type | Value Type | Purpose |
|-----------|----------|------------|---------|
| `self.users` | `str` (user_id) | `User` object | User profiles and metadata |
| `self.api_keys` | `str` (api_key UUID) | `str` (user_id) | Reverse lookup from API key to user |
| `self.trades` | `str` (trade_id) | `TradeResponse` object | Complete trade history and results |
| `self.performance_cache` | `str` | `Dict` | Cached analytics calculations |

### Data Lifecycle

```mermaid
stateDiagram-v2
    [*] --> ServerStart: "uvicorn api:app"
    ServerStart --> EmptyDicts: "Initialize empty dicts"
    
    EmptyDicts --> UserCreation: "POST /users"
    UserCreation --> UserStored: "Store in self.users<br/>and self.api_keys"
    
    UserStored --> TradeCreation: "POST /trades"
    TradeCreation --> TradeStored: "Store in self.trades"
    
    TradeStored --> CanQuery: "Available for queries"
    CanQuery --> TradeCreation: "Create more trades"
    
    CanQuery --> ServerShutdown: "Process killed"
    ServerShutdown --> DataLost: "All data lost"
    DataLost --> [*]
```

**Important**: All data is lost when the server process terminates. For production deployments requiring persistence, external database integration would be needed.

**Sources:** [api/api.py:140-143]()

---

## Logging and Monitoring

The API server implements dual logging:

### Local File Logging (Loguru)

Configured at [api/api.py:119-127](), the server writes detailed logs to local files:

```python
logger.add(
    "logs/autohedge_{time}.log",
    rotation="500 MB",
    retention="10 days",
    level="INFO",
    format="{time:YYYY-MM-DD at HH:mm:ss} | {level} | {module}:{function}:{line} | {message}",
    backtrace=True,
    diagnose=True,
)
```

This captures all API operations, errors, and execution traces with automatic file rotation.

### External Agent Logging (Swarms World API)

The `_log_to_swarms()` method [api/api.py:445-453]() sends trade data to the Swarms World API for centralized monitoring:

```python
def _log_to_swarms(self, data_dict: dict) -> None:
    try:
        log_agent_data(data_dict)
        logger.info("Successfully logged data to Swarms")
    except Exception as e:
        logger.error(f"Failed to log to Swarms: {str(e)}")
        self._store_failed_log(data_dict)
```

The `log_agent_data()` function [api/api.py:24-52]() posts to `https://swarms.world/api/get-agents/log-agents` with bearer token authentication.

### Execution Time Tracking

The `_log_execution_time()` context manager [api/api.py:150-165]() tracks operation performance:

```python
@contextmanager
def _log_execution_time(self, operation: str, user_id: Optional[str] = None):
    start_time = time.time()
    try:
        yield
    finally:
        execution_time = time.time() - start_time
        # Metrics data collected but not currently persisted
```

This wraps operations like `create_trade`, `list_trades`, etc., though the metrics are currently only calculated and not actively logged or exposed.

**Sources:** [api/api.py:119-127](), [api/api.py:150-165](), [api/api.py:24-52](), [api/api.py:445-453]()

---

## Running the Server

### Basic Execution

The simplest way to start the server:

```bash
python api/api.py
```

This executes the `if __name__ == "__main__"` block [api/api.py:473-475](), which instantiates `AutoHedgeAPI` and calls its `run()` method [api/api.py:460-469]():

```python
def run(self, host: str = "0.0.0.0", port: int = 8000, *args, **kwargs):
    import uvicorn
    logger.info(f"Starting Enhanced AutoHedge API on {host}:{port}")
    uvicorn.run(self.app, host=host, port=port, *args, **kwargs)
```

The server will start at `http://0.0.0.0:8000` by default.

### Production Deployment

For production environments, the README [README.md:449-461]() recommends using Uvicorn directly with multiple workers:

```bash
uvicorn api:app --host 0.0.0.0 --port 8000 --workers 4
```

This requires creating a module-level `app` instance or adjusting the import path.

### Environment Variables

The server requires the following environment variables:

```bash
export OPENAI_API_KEY="your-openai-api-key"
export WORKSPACE_DIR="agent_workspace"
export AUTOHEDGE_ENV="production"  # Optional
export AUTOHEDGE_LOG_LEVEL="INFO"  # Optional
```

The `OPENAI_API_KEY` is essential because each trade execution instantiates a new `AutoHedge` instance that creates AI agents requiring LLM access.

**Sources:** [api/api.py:460-475](), [README.md:334-339](), [README.md:449-461]()

---

## API Documentation Interfaces

FastAPI automatically generates interactive API documentation:

| Interface | URL | Purpose |
|-----------|-----|---------|
| **Swagger UI** | `http://localhost:8000/docs` | Interactive API explorer with request/response examples |
| **ReDoc** | `http://localhost:8000/redoc` | Alternative documentation renderer with better readability |

These interfaces are automatically available when the server is running and provide:
- Complete endpoint listings with descriptions
- Request/response schema visualization
- Interactive "Try it out" functionality (Swagger only)
- Authentication testing with API keys

**Sources:** [README.md:476-478]()

---

## Performance Considerations

### Instance-Per-Trade Model

The current implementation creates a new `AutoHedge` instance for each trade [api/api.py:259-264](). This has implications:

**Advantages:**
- Isolation: Each trade has independent agent state
- Simplicity: No state management between trades
- Safety: No cross-trade contamination

**Disadvantages:**
- Overhead: Agent initialization on every request
- No caching: Market data re-fetched for duplicate requests
- Memory: Higher memory usage with concurrent trades

### In-Memory Storage Limitations

With no persistence layer, the server has constraints:

1. **Data loss on restart**: All users and trades lost
2. **No horizontal scaling**: Cannot run multiple server instances with shared state
3. **Memory growth**: Unbounded growth if trades accumulate
4. **No backup**: No disaster recovery capability

For production use, these would need to be addressed through database integration and external state management.

**Sources:** [api/api.py:259-264](), [api/api.py:140-143]()

---

## Error Handling

The API returns standard HTTP error codes:

| Code | Condition | Example |
|------|-----------|---------|
| **401** | Invalid API key | Missing or wrong `X-API-Key` header |
| **403** | Unauthorized access | User trying to access another user's trade |
| **404** | Resource not found | Trade ID doesn't exist |
| **422** | Validation error | Invalid request body (Pydantic validation failure) |
| **500** | Server error | AutoHedge execution failure, uncaught exception |

The `create_trade` handler [api/api.py:306-310]() wraps execution in try-except and raises `HTTPException(status_code=500)` on failure. All route handlers use similar patterns.

**Sources:** [api/api.py:306-310](), [api/api.py:344-356](), [api/api.py:367-379](), [README.md:462-467]()

---

## Integration with Core System

### Instantiation Pattern

Unlike the direct library usage where a single `AutoHedge` instance processes multiple stocks sequentially, the API server creates a fresh instance per trade:

```python
# In create_trade() handler
trading_system = AutoHedge(
    name=current_user.fund_name,
    description=current_user.fund_description or "",
    stocks=task.stocks,
)
result = trading_system.run(task=task.task)
```

This means:
- Each `TradingTask` spawns its own multi-agent pipeline
- Agents are created with user-specific metadata (fund name)
- The core system is unaware it's running in API context
- All agent outputs are captured in the returned result dict

### Result Structure

The `AutoHedge.run()` method returns a dictionary (or `AutoHedgeOutput` Pydantic model) which is stored directly in `TradeResponse.result` [api/api.py:285](). This preserves the complete output including:
- Trading thesis from Director agent
- Quant analysis
- Risk assessment
- Order details
- Conversation logs

**Sources:** [api/api.py:259-288](), [README.md:52-67]()

---

# Page: API Authentication and User Management

# API Authentication and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



## Purpose and Scope

This document describes the authentication and user management system for the AutoHedge REST API. It covers the API key-based authentication mechanism, user registration and profile management, and the security model. For information about API endpoints and their usage, see [API Endpoints Reference](#4.4). For the overall API architecture, see [REST API Server](#4.2).

The authentication system uses a simple but effective API key mechanism where each user receives a unique UUID-based key upon registration. This key must be included in the `X-API-Key` header for all authenticated requests.

Sources: [api/api.py:1-476](), [README.md:325-479]()

---

## Authentication Architecture

### API Key Mechanism

The AutoHedge API implements header-based API key authentication using FastAPI's security utilities. The authentication system relies on three core components:

1. **API Key Header**: Defined using `APIKeyHeader` with the name `X-API-Key` [api/api.py:139]()
2. **User Storage**: In-memory dictionary mapping user IDs to `User` objects [api/api.py:140]()
3. **API Key Mapping**: In-memory dictionary mapping API keys to user IDs [api/api.py:141]()

```mermaid
graph TB
    subgraph "Client Request"
        Client["HTTP Client"]
        Header["X-API-Key: uuid-string"]
    end
    
    subgraph "AutoHedgeAPI Class"
        KeyHeader["api_key_header<br/>APIKeyHeader"]
        GetUser["_get_current_user()<br/>Security Dependency"]
        
        subgraph "In-Memory Storage"
            APIKeys["api_keys<br/>Dict[str, str]<br/>api_key -> user_id"]
            Users["users<br/>Dict[str, User]<br/>user_id -> User object"]
        end
    end
    
    subgraph "Protected Endpoint"
        Route["@app.post('/trades')<br/>@app.get('/users/me')<br/>etc."]
        Handler["Endpoint Handler<br/>current_user: User = Depends(_get_current_user)"]
    end
    
    Client -->|"Includes"| Header
    Header --> KeyHeader
    KeyHeader --> GetUser
    GetUser -->|"Lookup"| APIKeys
    APIKeys -->|"Returns user_id"| GetUser
    GetUser -->|"Lookup"| Users
    Users -->|"Returns User"| GetUser
    GetUser -->|"Injects"| Handler
    Route --> Handler
```

**Authentication Flow Diagram**

Sources: [api/api.py:130-148](), [api/api.py:167-181]()

### Authentication Verification Method

The `_get_current_user` method serves as a FastAPI dependency that validates incoming API keys:

```mermaid
sequenceDiagram
    participant Request as "HTTP Request"
    participant Dep as "_get_current_user()"
    participant APIKeys as "self.api_keys"
    participant Users as "self.users"
    participant Log as "logger"
    
    Request->>Dep: api_key from X-API-Key header
    Dep->>APIKeys: self.api_keys.get(api_key)
    
    alt Invalid API Key
        APIKeys-->>Dep: None or user_id not in users
        Dep->>Log: logger.warning("Invalid API key...")
        Dep-->>Request: HTTPException(401, "Invalid API key")
    else Valid API Key
        APIKeys-->>Dep: user_id
        Dep->>Users: self.users[user_id]
        Users-->>Dep: User object
        Dep->>Dep: Update user.last_login
        Dep-->>Request: Return User object
    end
```

**Authentication Verification Sequence**

The method performs these operations [api/api.py:167-181]():
1. Extracts the API key from the `X-API-Key` header using the `APIKeyHeader` security scheme
2. Looks up the corresponding user ID in `self.api_keys`
3. Validates the user ID exists in `self.users`
4. Updates the user's `last_login` timestamp to the current UTC time
5. Returns the `User` object or raises `HTTPException` with status code 401

Sources: [api/api.py:167-181]()

---

## User Data Models

The API defines three Pydantic models for user management, each serving a distinct purpose in the user lifecycle:

### UserCreate Model

Used for initial user registration [api/api.py:63-68]():

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `username` | `str` | 3-50 characters | Unique identifier for the user |
| `email` | `EmailStr` | Valid email format | User's email address |
| `fund_name` | `str` | 3-100 characters | Name of the user's hedge fund |
| `fund_description` | `Optional[str]` | Max 500 characters | Description of the fund's strategy |

### User Model

Complete user representation including system-generated fields [api/api.py:78-84]():

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | UUID generated at creation |
| `api_key` | `str` | UUID used for authentication |
| `created_at` | `datetime` | Timestamp of user creation (UTC) |
| `last_login` | `Optional[datetime]` | Most recent authentication timestamp |
| `is_active` | `bool` | Account status flag (default: True) |
| *All UserCreate fields* | | Inherited from UserCreate |

### UserUpdate Model

Used for modifying user profiles [api/api.py:70-75]():

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| `fund_name` | `Optional[str]` | 3-100 characters | Updated fund name |
| `fund_description` | `Optional[str]` | Max 500 characters | Updated fund description |
| `email` | `Optional[EmailStr]` | Valid email format | Updated email address |

All fields in `UserUpdate` are optional, allowing partial updates.

```mermaid
classDiagram
    class UserCreate {
        +str username
        +EmailStr email
        +str fund_name
        +Optional~str~ fund_description
    }
    
    class User {
        +str id
        +str api_key
        +datetime created_at
        +Optional~datetime~ last_login
        +bool is_active
    }
    
    class UserUpdate {
        +Optional~str~ fund_name
        +Optional~str~ fund_description
        +Optional~EmailStr~ email
    }
    
    UserCreate <|-- User : inherits
```

**User Model Class Hierarchy**

Sources: [api/api.py:63-84]()

---

## User Registration Flow

### Creating New Users

Users register by sending a POST request to `/users` with a `UserCreate` payload. This is the only endpoint that does not require authentication [api/api.py:203-220]().

```mermaid
sequenceDiagram
    participant Client
    participant Endpoint as "POST /users"
    participant LogTimer as "_log_execution_time"
    participant UUIDGen as "uuid.uuid4()"
    participant Storage as "In-Memory Dictionaries"
    participant Logger as "logger"
    
    Client->>Endpoint: UserCreate payload
    Endpoint->>LogTimer: Enter context manager
    Endpoint->>UUIDGen: Generate user_id
    UUIDGen-->>Endpoint: user_id (UUID)
    Endpoint->>UUIDGen: Generate api_key
    UUIDGen-->>Endpoint: api_key (UUID)
    
    Endpoint->>Endpoint: Create User object<br/>with generated IDs<br/>and current timestamp
    
    Endpoint->>Storage: self.users[user_id] = user_data
    Endpoint->>Storage: self.api_keys[api_key] = user_id
    
    Endpoint->>Logger: log user creation
    Endpoint->>LogTimer: Exit context (log execution time)
    
    Endpoint-->>Client: User object with api_key
```

**User Registration Sequence**

The registration process [api/api.py:203-220]():

1. **UUID Generation**: Creates unique identifiers for both `user_id` and `api_key` using `uuid.uuid4()`
2. **User Object Creation**: Constructs a `User` object with:
   - Generated `id` and `api_key`
   - Current timestamp in UTC for `created_at`
   - User-provided data from `UserCreate` model
3. **Storage**: Stores the user in two dictionaries:
   - `self.users[user_id] = user_data` (primary user storage)
   - `self.api_keys[api_key] = user_id` (authentication lookup)
4. **Response**: Returns the complete `User` object including the `api_key` (this is the only time the key is provided)

### Example Registration Request

From the test client [api/api_tests.py:15-52]():

```python
user_data = {
    "username": f"trader_{int(time.time())}",
    "email": f"trader_{int(time.time())}@example.com", 
    "fund_name": "Test Trading Fund",
    "fund_description": "Automated test trading strategy"
}

response = requests.post(
    f"{base_url}/users",
    headers={"Content-Type": "application/json"},
    json=user_data
)

api_key = response.json()["api_key"]
```

Sources: [api/api.py:203-220](), [api/api_tests.py:15-52](), [README.md:346-360]()

---

## Authenticated Endpoint Access

### Dependency Injection Pattern

FastAPI's dependency injection system integrates authentication into protected endpoints using the `Depends()` function. Every endpoint requiring authentication includes this parameter:

```python
current_user: User = Depends(self._get_current_user)
```

This pattern is used across all trading and analytics endpoints [api/api.py:224](), [api/api.py:251](), [api/api.py:314](), [api/api.py:342](), [api/api.py:386]().

```mermaid
graph LR
    subgraph "Endpoint Definition"
        Decorator["@self.app.post('/trades')"]
        Function["async def create_trade(...)"]
        Param["current_user: User = Depends(_get_current_user)"]
    end
    
    subgraph "Request Processing"
        Request["Incoming Request"]
        ExtractKey["Extract X-API-Key header"]
        ValidateKey["_get_current_user()<br/>validates and returns User"]
    end
    
    subgraph "Endpoint Execution"
        Handler["Endpoint handler executes<br/>with authenticated User"]
        UserID["current_user.id<br/>current_user.fund_name<br/>etc."]
    end
    
    Decorator --> Function
    Function --> Param
    Request --> ExtractKey
    ExtractKey --> ValidateKey
    ValidateKey -->|"User object injected"| Param
    Param --> Handler
    Handler --> UserID
```

**Dependency Injection for Authentication**

### User Context in Operations

Once authenticated, the `current_user` object provides access to:

- **User Identification**: `current_user.id` for associating trades and data
- **Fund Information**: `current_user.fund_name` and `current_user.fund_description` for trading system initialization
- **Access Control**: Ensuring users can only access their own trades and data

Example from trade creation [api/api.py:259-264]():
```python
trading_system = AutoHedge(
    name=current_user.fund_name,
    description=current_user.fund_description or "",
    stocks=task.stocks,
)
```

Example from trade authorization [api/api.py:349-354]():
```python
trade = self.trades[trade_id]
if trade.user_id != current_user.id:
    raise HTTPException(
        status_code=403,
        detail="Not authorized to access this trade"
    )
```

Sources: [api/api.py:222-245](), [api/api.py:248-310](), [api/api.py:338-356]()

---

## User Profile Management

### Retrieving User Profile

The `/users/me` endpoint allows authenticated users to retrieve their complete profile [api/api.py:222-226]():

**Endpoint**: `GET /users/me`  
**Authentication**: Required (X-API-Key header)  
**Response**: Complete `User` object including all fields

```mermaid
sequenceDiagram
    participant Client
    participant Endpoint as "GET /users/me"
    participant Auth as "_get_current_user()"
    participant Response
    
    Client->>Endpoint: Request with X-API-Key
    Endpoint->>Auth: Validate and get user
    Auth->>Auth: Update last_login timestamp
    Auth-->>Endpoint: Return User object
    Endpoint-->>Response: User object as JSON
    Response-->>Client: Complete user profile
```

**Get User Profile Flow**

The endpoint simply returns the `current_user` object injected by the authentication dependency. This provides real-time user data including the updated `last_login` timestamp.

### Updating User Profile

The `PUT /users/me` endpoint allows users to modify their profile information [api/api.py:228-245]():

**Endpoint**: `PUT /users/me`  
**Authentication**: Required (X-API-Key header)  
**Request Body**: `UserUpdate` model with optional fields  
**Response**: Updated `User` object

```mermaid
graph TB
    subgraph "Update Process"
        Request["PUT /users/me<br/>UserUpdate payload"]
        Auth["Authentication<br/>Get current_user"]
        CurrentData["current_user.dict()"]
        UpdateData["user_update.dict(exclude_unset=True)"]
        Merge["updated_data.update()"]
        NewUser["User(**updated_data)"]
        Store["self.users[current_user.id] = updated_user"]
    end
    
    Request --> Auth
    Auth --> CurrentData
    Request --> UpdateData
    CurrentData --> Merge
    UpdateData --> Merge
    Merge --> NewUser
    NewUser --> Store
    Store --> Response["Return updated User"]
```

**User Profile Update Process**

The update logic [api/api.py:228-245]():

1. **Retrieve Current Data**: Converts the current user to a dictionary
2. **Extract Update Fields**: Uses `exclude_unset=True` to only include fields explicitly provided in the request
3. **Merge Data**: Updates the current data dictionary with the new values
4. **Reconstruct User**: Creates a new `User` object from the merged data
5. **Persist Changes**: Replaces the user in `self.users` dictionary
6. **Log Operation**: Records the update with execution time tracking

Fields that can be updated:
- `fund_name` (3-100 characters)
- `fund_description` (up to 500 characters)
- `email` (valid email format)

Fields that cannot be modified:
- `id` (immutable identifier)
- `api_key` (regeneration not supported)
- `username` (immutable identifier)
- `created_at` (historical timestamp)
- `is_active` (no endpoint for deactivation)

Sources: [api/api.py:228-245]()

---

## Storage and Persistence Model

### In-Memory Architecture

The AutoHedgeAPI class maintains all user data in memory using Python dictionaries [api/api.py:140-143]():

```python
self.users: Dict[str, User] = {}           # user_id -> User object
self.api_keys: Dict[str, str] = {}         # api_key -> user_id
self.trades: Dict[str, TradeResponse] = {} # trade_id -> TradeResponse
```

```mermaid
graph TB
    subgraph "AutoHedgeAPI Instance"
        subgraph "User Data"
            UsersDict["self.users<br/>Dict[str, User]"]
            APIKeysDict["self.api_keys<br/>Dict[str, str]"]
        end
        
        subgraph "Trade Data"
            TradesDict["self.trades<br/>Dict[str, TradeResponse]"]
        end
        
        subgraph "Cache"
            PerfCache["self.performance_cache<br/>Dict[str, Dict]"]
        end
    end
    
    UsersDict -.->|"Referenced by user_id"| TradesDict
    APIKeysDict -.->|"Maps to"| UsersDict
```

**In-Memory Storage Structure**

### Implications of In-Memory Storage

**Advantages**:
- **Fast Access**: O(1) lookups for authentication and user data retrieval
- **Simple Implementation**: No database setup or connection management
- **No External Dependencies**: Self-contained deployment

**Limitations**:
- **No Persistence**: All user and trade data is lost when the server restarts
- **Single Instance**: Cannot scale horizontally without external state management
- **Memory Constraints**: All data must fit in server RAM
- **No Recovery**: No backup or restore capabilities

**Production Considerations**:

For production deployments, the system should be enhanced with:

1. **Persistent Storage**: Database integration (PostgreSQL, MongoDB, etc.)
2. **User Authentication**: OAuth2, JWT tokens, password hashing
3. **API Key Management**: Rotation, revocation, multiple keys per user
4. **Session Management**: Separate authentication from user data
5. **Data Backup**: Regular snapshots and recovery procedures

Sources: [api/api.py:130-143]()

---

## Security Model

### API Key Generation and Management

API keys are generated using Python's `uuid.uuid4()` function, which produces cryptographically strong random UUIDs [api/api.py:206-207]():

```python
user_id = str(uuid.uuid4())
api_key = str(uuid.uuid4())
```

**Security Properties**:
- **Uniqueness**: UUID version 4 has negligible collision probability (122-bit randomness)
- **Unpredictability**: Generated from cryptographic random source
- **Format**: Standard UUID format (36 characters with hyphens)

**Current Limitations**:
- **No Key Rotation**: Once generated, API keys cannot be changed
- **No Expiration**: Keys remain valid indefinitely
- **No Revocation**: No mechanism to invalidate compromised keys
- **Single Key**: Each user has only one active key
- **Plaintext Storage**: Keys stored without encryption (acceptable for demo/development)

### Authentication Error Handling

The system returns specific HTTP status codes for authentication failures:

| Status Code | Condition | Response Detail |
|-------------|-----------|-----------------|
| 401 | Invalid or missing API key | "Invalid API key" |
| 403 | Valid key, unauthorized access | "Not authorized to access this trade" |

Example from the README [README.md:462-467]():
```
Error Codes:
- 401: Invalid API key
- 403: Unauthorized access
- 404: Resource not found
- 422: Validation error
- 500: Server error
```

The authentication method logs failed attempts [api/api.py:172-174]():
```python
logger.warning(f"Invalid API key attempt: {api_key[:8]}...")
```

This provides audit trail for security monitoring (showing first 8 characters only to avoid leaking full keys in logs).

### Access Control

The system implements user-level access control through two mechanisms:

1. **Implicit Scoping**: All queries automatically filter by `current_user.id`
   - Example: `/trades` endpoint only returns trades where `trade.user_id == current_user.id` [api/api.py:322-327]()

2. **Explicit Authorization Checks**: Protected operations verify ownership
   - Example: Trade access check [api/api.py:349-354]()
   ```python
   trade = self.trades[trade_id]
   if trade.user_id != current_user.id:
       raise HTTPException(status_code=403, detail="Not authorized...")
   ```

Sources: [api/api.py:167-181](), [api/api.py:206-207](), [api/api.py:322-327](), [api/api.py:349-354](), [README.md:462-467]()

---

## Client Integration Examples

### Test Client Implementation

The test client demonstrates proper API key management [api/api_tests.py:8-68]():

```python
class AutoHedgeAPI:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.api_key = None
        self.headers = {"Content-Type": "application/json"}
    
    def create_user(self) -> str:
        """Create user and get API key"""
        response = requests.post(
            f"{self.base_url}/users",
            headers=self.headers,
            json=user_data
        )
        self.api_key = response.json()["api_key"]
        self.headers["X-API-Key"] = self.api_key
        
        # Save key for reuse
        with open("api_key.txt", "w") as f:
            f.write(self.api_key)
        
        return self.api_key
```

### Making Authenticated Requests

Once authenticated, include the `X-API-Key` header in all requests [api/api_tests.py:70-93]():

```python
def _make_request(self, method: str, endpoint: str, data: Dict = None):
    url = f"{self.base_url}{endpoint}"
    
    if method == "GET":
        response = requests.get(url, headers=self.headers)
    elif method == "POST":
        response = requests.post(url, headers=self.headers, json=data)
    
    response.raise_for_status()
    return response.json()
```

The `self.headers` dictionary contains the `X-API-Key` set during user creation.

### Complete Usage Example

From the README [README.md:413-446]():

```python
import requests

BASE_URL = "http://localhost:8000"

# Create user and get API key
response = requests.post(
    f"{BASE_URL}/users",
    json={
        "username": "test_trader",
        "email": "test@example.com",
        "fund_name": "Test Fund",
        "fund_description": "Test Strategy"
    }
)
api_key = response.json()["api_key"]
headers = {"X-API-Key": api_key}

# Create a trade
trade = requests.post(
    f"{BASE_URL}/trades",
    headers=headers,
    json={
        "stocks": ["NVDA"],
        "task": "Test trade",
        "allocation": 1000000.0
    }
)
```

Sources: [api/api_tests.py:8-93](), [README.md:413-446]()

---

## Performance Monitoring

### Execution Time Logging

The API tracks execution time for all operations using a context manager [api/api.py:150-165]():

```python
@contextmanager
def _log_execution_time(self, operation: str, user_id: Optional[str] = None):
    start_time = time.time()
    try:
        yield
    finally:
        execution_time = time.time() - start_time
        # Log metrics dictionary
```

This wrapper is used in all major operations:
- User creation: `with self._log_execution_time("create_user")`
- User updates: `with self._log_execution_time("update_user", current_user.id)`
- Trade operations: `with self._log_execution_time("create_trade", current_user.id)`

### Loguru Integration

Comprehensive logging is configured using loguru [api/api.py:119-127]():

```python
logger.add(
    "logs/autohedge_{time}.log",
    rotation="500 MB",
    retention="10 days",
    level="INFO",
    format="{time:YYYY-MM-DD at HH:mm:ss} | {level} | {module}:{function}:{line} | {message}",
    backtrace=True,
    diagnose=True
)
```

Key logged events:
- API initialization [api/api.py:146-148]()
- User creation [api/api.py:219]()
- User updates [api/api.py:244]()
- Authentication failures [api/api.py:172-174]()
- Trade deletions [api/api.py:378]()

Sources: [api/api.py:119-127](), [api/api.py:150-165]()

---

## Best Practices

### For API Consumers

Based on the test client implementation and documentation:

1. **Secure Storage**: Store API keys in secure locations, never in version control
   - The test client writes keys to `api_key.txt` [api/api_tests.py:42-44]()
   - Production: Use environment variables or secret management systems

2. **Key Reuse**: Load existing keys before creating new users [api/api_tests.py:54-68]()
   ```python
   if os.path.exists("api_key.txt"):
       with open("api_key.txt", "r") as f:
           self.api_key = f.read().strip()
   ```

3. **Error Handling**: Implement proper exception handling for authentication errors
   ```python
   try:
       response.raise_for_status()
   except requests.exceptions.RequestException as e:
       if hasattr(e.response, "json"):
           print(f"Error details: {e.response.json()}")
   ```

4. **Header Management**: Set headers once and reuse across requests [api/api_tests.py:12]()
   ```python
   self.headers = {"Content-Type": "application/json", "X-API-Key": api_key}
   ```

### For Production Deployment

From the README [README.md:469-475]():

1. **Monitor API Usage**: Track authentication attempts and failures
2. **Implement Rate Limiting**: Protect against abuse (not currently implemented)
3. **Regular Backups**: If persistence is added, backup user and trade data
4. **Use Production ASGI Server**: Deploy with uvicorn in production mode
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
   ```
5. **Set Environment Variables**: Configure production settings
   ```bash
   export AUTOHEDGE_ENV=production
   export AUTOHEDGE_LOG_LEVEL=INFO
   ```

### Interactive Documentation

FastAPI provides automatic interactive documentation:
- **Swagger UI**: `http://localhost:8000/docs` - Interactive API testing interface
- **ReDoc**: `http://localhost:8000/redoc` - Alternative documentation view

Both interfaces allow testing authentication by providing the API key in the "Authorize" button.

Sources: [api/api_tests.py:15-68](), [README.md:449-479]()

---

# Page: API Endpoints Reference

# API Endpoints Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



## Purpose and Scope

This document provides a complete reference for all REST API endpoints exposed by the AutoHedge FastAPI server. Each endpoint is documented with its HTTP method, path, request/response schemas, authentication requirements, and error codes. 

For information about running the API server and its overall architecture, see [REST API Server](#4.2). For details on API key authentication and the user management system, see [API Authentication and User Management](#4.3). For practical client implementation examples, see [API Client Examples](#4.5).

---

## Endpoint Overview

The AutoHedge API exposes 8 primary endpoints organized into three functional categories:

**Endpoint Map - Routes to Handler Methods**

```mermaid
graph TB
    subgraph "User Management Endpoints"
        POST_users["POST /users<br/>create_user()"]
        GET_me["GET /users/me<br/>get_current_user()"]
        PUT_me["PUT /users/me<br/>update_user()"]
    end
    
    subgraph "Trading Operations Endpoints"
        POST_trades["POST /trades<br/>create_trade()"]
        GET_trades["GET /trades<br/>list_trades()"]
        GET_trade_id["GET /trades/{trade_id}<br/>get_trade()"]
        DELETE_trade["DELETE /trades/{trade_id}<br/>delete_trade()"]
    end
    
    subgraph "Analytics Endpoints"
        GET_analytics["GET /analytics/history<br/>get_historical_analytics()"]
    end
    
    subgraph "FastAPI Application"
        app["AutoHedgeAPI.app<br/>FastAPI instance"]
    end
    
    app --> POST_users
    app --> GET_me
    app --> PUT_me
    app --> POST_trades
    app --> GET_trades
    app --> GET_trade_id
    app --> DELETE_trade
    app --> GET_analytics
```

**Sources:** [api/api.py:130-443]()

---

## Authentication Requirements

| Endpoint | Requires X-API-Key Header | Notes |
|----------|---------------------------|-------|
| `POST /users` | ❌ No | Public endpoint for user registration |
| All other endpoints | ✅ Yes | API key validated via `_get_current_user()` dependency |

The `X-API-Key` header is validated using the `APIKeyHeader` security scheme and the `_get_current_user` dependency method defined at [api/api.py:167-181]().

**Sources:** [api/api.py:139](), [api/api.py:167-181]()

---

## User Management Endpoints

### POST /users

Creates a new user account and returns an API key for authentication.

**Handler:** `create_user()` [api/api.py:203-220]()

**Request Body Schema (`UserCreate`):**

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| `username` | string | ✅ | min: 3, max: 50 | Unique username for the account |
| `email` | string | ✅ | Valid email format | User's email address |
| `fund_name` | string | ✅ | min: 3, max: 100 | Name of the trading fund |
| `fund_description` | string | ❌ | max: 500 | Optional description of trading strategy |

**Response Schema (`User`):**

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | UUID v4 identifier |
| `api_key` | string | UUID v4 API key for authentication |
| `username` | string | Account username |
| `email` | string | Email address |
| `fund_name` | string | Fund name |
| `fund_description` | string \| null | Fund description |
| `created_at` | datetime | Account creation timestamp (UTC) |
| `last_login` | datetime \| null | Last login timestamp |
| `is_active` | boolean | Account status |

**Example Request:**

```json
{
    "username": "trader1",
    "email": "trader@example.com",
    "fund_name": "Alpha Fund",
    "fund_description": "AI-driven momentum strategy"
}
```

**Example Response:**

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "api_key": "a7b9c5d8-3f4e-4a8b-9c7d-1e2f3a4b5c6d",
    "username": "trader1",
    "email": "trader@example.com",
    "fund_name": "Alpha Fund",
    "fund_description": "AI-driven momentum strategy",
    "created_at": "2024-01-15T10:30:00Z",
    "last_login": null,
    "is_active": true
}
```

**Error Codes:**
- `422`: Validation error (invalid email, username too short, etc.)

**Sources:** [api/api.py:63-68](), [api/api.py:78-84](), [api/api.py:203-220]()

---

### GET /users/me

Retrieves the profile of the currently authenticated user.

**Handler:** `get_current_user()` [api/api.py:222-226]()

**Request Headers:**
- `X-API-Key`: Required API key

**Response Schema:** Same as `User` model documented above.

**Example Response:**

```json
{
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "api_key": "a7b9c5d8-3f4e-4a8b-9c7d-1e2f3a4b5c6d",
    "username": "trader1",
    "email": "trader@example.com",
    "fund_name": "Alpha Fund",
    "fund_description": "AI-driven momentum strategy",
    "created_at": "2024-01-15T10:30:00Z",
    "last_login": "2024-01-15T14:25:00Z",
    "is_active": true
}
```

**Error Codes:**
- `401`: Invalid or missing API key

**Sources:** [api/api.py:222-226]()

---

### PUT /users/me

Updates the current user's profile information.

**Handler:** `update_user()` [api/api.py:228-245]()

**Request Headers:**
- `X-API-Key`: Required API key

**Request Body Schema (`UserUpdate`):**

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| `fund_name` | string | ❌ | min: 3, max: 100 | Updated fund name |
| `fund_description` | string | ❌ | max: 500 | Updated fund description |
| `email` | string | ❌ | Valid email format | Updated email address |

All fields are optional. Only provided fields will be updated.

**Response Schema:** Same as `User` model.

**Example Request:**

```json
{
    "fund_description": "Updated strategy: Multi-factor momentum with risk parity"
}
```

**Error Codes:**
- `401`: Invalid or missing API key
- `422`: Validation error

**Sources:** [api/api.py:70-75](), [api/api.py:228-245]()

---

## Trading Operations Endpoints

### POST /trades

Creates and executes a new trading analysis task using the AutoHedge multi-agent system.

**Handler:** `create_trade()` [api/api.py:248-310]()

**Request Headers:**
- `X-API-Key`: Required API key

**Request Body Schema (`TradingTask`):**

| Field | Type | Required | Constraints | Description |
|-------|------|----------|-------------|-------------|
| `stocks` | array[string] | ✅ | min items: 1 | List of stock tickers to analyze |
| `task` | string | ✅ | min length: 10 | Natural language task description |
| `allocation` | number | ✅ | > 0 | Total capital allocation in dollars |
| `strategy_type` | string | ❌ | - | Trading strategy type (e.g., "momentum", "value") |
| `risk_level` | integer | ❌ | 1-10 | Risk tolerance level |

**Response Schema (`TradeResponse`):**

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | UUID v4 trade identifier |
| `user_id` | string | User ID who created the trade |
| `task` | TradingTask | Original task request |
| `status` | string | One of: `pending`, `executing`, `completed`, `failed` |
| `created_at` | datetime | Trade creation timestamp (UTC) |
| `executed_at` | datetime \| null | Trade execution completion timestamp |
| `result` | object \| null | AutoHedge analysis output |
| `performance_metrics` | object \| null | Calculated performance metrics |

**Trade Execution Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant create_trade["create_trade()<br/>handler"]
    participant AutoHedge["AutoHedge<br/>trading system"]
    participant _log["_log_to_swarms()"]
    
    Client->>create_trade: "POST /trades<br/>X-API-Key + TradingTask"
    activate create_trade
    
    create_trade->>create_trade: "Generate UUID<br/>trade_id"
    create_trade->>AutoHedge: "Instantiate AutoHedge<br/>(fund_name, stocks)"
    
    create_trade->>create_trade: "Create TradeResponse<br/>status=EXECUTING"
    
    create_trade->>AutoHedge: "run(task.task)"
    activate AutoHedge
    Note over AutoHedge: Multi-agent analysis<br/>See section 3
    AutoHedge-->>create_trade: "result dict"
    deactivate AutoHedge
    
    create_trade->>create_trade: "Update TradeResponse<br/>status=COMPLETED<br/>executed_at=now"
    
    create_trade->>create_trade: "_calculate_performance_metrics()"
    
    create_trade->>trades: "Store in self.trades dict"
    
    create_trade->>_log: "Log to Swarms API"
    
    create_trade-->>Client: "TradeResponse (JSON)"
    deactivate create_trade
```

**Example Request:**

```json
{
    "stocks": ["NVDA", "AAPL"],
    "task": "Analyze tech stocks for $1M allocation with focus on AI capabilities",
    "allocation": 1000000.0,
    "strategy_type": "momentum",
    "risk_level": 7
}
```

**Example Response:**

```json
{
    "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "task": {
        "stocks": ["NVDA", "AAPL"],
        "task": "Analyze tech stocks for $1M allocation with focus on AI capabilities",
        "allocation": 1000000.0,
        "strategy_type": "momentum",
        "risk_level": 7
    },
    "status": "completed",
    "created_at": "2024-01-15T15:00:00Z",
    "executed_at": "2024-01-15T15:02:30Z",
    "result": {
        "id": "...",
        "thesis": "...",
        "risk_assessment": "...",
        "order": {...}
    },
    "performance_metrics": {
        "return_percentage": 0.0,
        "sharpe_ratio": 0.0,
        "max_drawdown": 0.0,
        "volatility": 0.0
    }
}
```

**Error Codes:**
- `401`: Invalid or missing API key
- `422`: Validation error (invalid stocks list, allocation <= 0, etc.)
- `500`: Trade execution failed (see error detail)

**Sources:** [api/api.py:86-96](), [api/api.py:98-107](), [api/api.py:248-310]()

---

### GET /trades

Lists all trades for the authenticated user with pagination and optional status filtering.

**Handler:** `list_trades()` [api/api.py:312-333]()

**Request Headers:**
- `X-API-Key`: Required API key

**Query Parameters:**

| Parameter | Type | Default | Constraints | Description |
|-----------|------|---------|-------------|-------------|
| `skip` | integer | 0 | >= 0 | Number of records to skip (pagination offset) |
| `limit` | integer | 10 | 1-100 | Maximum number of records to return |
| `status` | string | null | One of: `pending`, `executing`, `completed`, `failed` | Filter by trade status |

**Response Schema:** Array of `TradeResponse` objects, sorted by `created_at` descending.

**Example Request:**

```
GET /trades?limit=5&skip=0&status=completed
X-API-Key: a7b9c5d8-3f4e-4a8b-9c7d-1e2f3a4b5c6d
```

**Example Response:**

```json
[
    {
        "id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
        "user_id": "550e8400-e29b-41d4-a716-446655440000",
        "task": {...},
        "status": "completed",
        "created_at": "2024-01-15T15:00:00Z",
        "executed_at": "2024-01-15T15:02:30Z",
        "result": {...},
        "performance_metrics": {...}
    }
]
```

**Error Codes:**
- `401`: Invalid or missing API key
- `422`: Invalid query parameters (limit > 100, skip < 0, etc.)

**Sources:** [api/api.py:312-333]()

---

### GET /trades/{trade_id}

Retrieves a specific trade by its ID. Only the trade owner can access it.

**Handler:** `get_trade()` [api/api.py:335-356]()

**Request Headers:**
- `X-API-Key`: Required API key

**Path Parameters:**
- `trade_id` (string): UUID of the trade to retrieve

**Response Schema:** Single `TradeResponse` object.

**Example Request:**

```
GET /trades/7c9e6679-7425-40de-944b-e07fc1f90ae7
X-API-Key: a7b9c5d8-3f4e-4a8b-9c7d-1e2f3a4b5c6d
```

**Error Codes:**
- `401`: Invalid or missing API key
- `403`: User not authorized to access this trade
- `404`: Trade not found

**Sources:** [api/api.py:335-356]()

---

### DELETE /trades/{trade_id}

Deletes a specific trade from the system. Only the trade owner can delete it.

**Handler:** `delete_trade()` [api/api.py:358-379]()

**Request Headers:**
- `X-API-Key`: Required API key

**Path Parameters:**
- `trade_id` (string): UUID of the trade to delete

**Response Schema:**

```json
{
    "message": "Trade deleted successfully"
}
```

**Error Codes:**
- `401`: Invalid or missing API key
- `403`: User not authorized to delete this trade
- `404`: Trade not found

**Sources:** [api/api.py:358-379]()

---

## Analytics Endpoints

### GET /analytics/history

Retrieves historical trading analytics for the authenticated user over a specified time period.

**Handler:** `get_historical_analytics()` [api/api.py:382-443]()

**Request Headers:**
- `X-API-Key`: Required API key

**Query Parameters:**

| Parameter | Type | Default | Constraints | Description |
|-----------|------|---------|-------------|-------------|
| `days` | integer | 30 | 1-365 | Number of days of historical data to analyze |

**Response Schema (`HistoricalAnalytics`):**

| Field | Type | Description |
|-------|------|-------------|
| `total_trades` | integer | Total number of trades in the period |
| `success_rate` | number | Percentage of completed trades |
| `average_return` | number | Average return percentage across all trades |
| `total_allocation` | number | Total capital allocated across all trades |
| `risk_adjusted_return` | number | Risk-adjusted performance metric |
| `top_performing_stocks` | array | List of (ticker, return) tuples for best performers |

**Analytics Calculation Flow:**

```mermaid
flowchart TB
    Request["GET /analytics/history?days=30"] --> Filter["Filter trades by<br/>user_id and date range"]
    
    Filter --> Check{"Any trades<br/>found?"}
    
    Check -->|"No trades"| Empty["Return HistoricalAnalytics<br/>with all zeros"]
    
    Check -->|"Has trades"| Count["Calculate total_trades<br/>and successful_trades"]
    
    Count --> SuccessRate["success_rate =<br/>successful / total * 100"]
    
    Count --> AvgReturn["average_return =<br/>sum(return_percentage) / total"]
    
    Count --> TotalAlloc["total_allocation =<br/>sum(task.allocation)"]
    
    SuccessRate --> Build["Build HistoricalAnalytics<br/>response object"]
    AvgReturn --> Build
    TotalAlloc --> Build
    
    Build --> Return["Return JSON response"]
```

**Example Request:**

```
GET /analytics/history?days=30
X-API-Key: a7b9c5d8-3f4e-4a8b-9c7d-1e2f3a4b5c6d
```

**Example Response:**

```json
{
    "total_trades": 15,
    "success_rate": 86.67,
    "average_return": 3.45,
    "total_allocation": 15000000.0,
    "risk_adjusted_return": 0.0,
    "top_performing_stocks": []
}
```

**Error Codes:**
- `401`: Invalid or missing API key
- `422`: Invalid days parameter (< 1 or > 365)

**Sources:** [api/api.py:109-116](), [api/api.py:382-443]()

---

## Data Storage and Lifecycle

The API maintains several in-memory dictionaries for data persistence:

**API Data Structures**

```mermaid
graph TB
    subgraph "AutoHedgeAPI Instance"
        users["self.users<br/>Dict[str, User]<br/>key: user_id"]
        api_keys["self.api_keys<br/>Dict[str, str]<br/>key: api_key<br/>value: user_id"]
        trades["self.trades<br/>Dict[str, TradeResponse]<br/>key: trade_id"]
        perf_cache["self.performance_cache<br/>Dict[str, Dict]<br/>key: user_id"]
    end
    
    subgraph "External Logging"
        swarms["Swarms World API<br/>log_agent_data()"]
        loguru["Loguru Files<br/>logs/autohedge_*.log"]
    end
    
    POST_users_handler["POST /users"] -->|"Creates"| users
    POST_users_handler -->|"Creates"| api_keys
    
    POST_trades_handler["POST /trades"] -->|"Creates"| trades
    POST_trades_handler -->|"Logs to"| swarms
    
    all_handlers["All Handlers"] -->|"Log to"| loguru
```

**Notes:**
- All data is stored in-memory and will be lost when the server restarts
- Trade results are additionally logged to Swarms World API via `_log_to_swarms()` [api/api.py:445-453]()
- All operations are logged to rotating log files via Loguru [api/api.py:119-127]()

**Sources:** [api/api.py:140-143](), [api/api.py:445-453]()

---

## Error Response Format

All error responses follow FastAPI's standard HTTPException format:

```json
{
    "detail": "Error message describing what went wrong"
}
```

**Common HTTP Status Codes:**

| Code | Meaning | Common Causes |
|------|---------|---------------|
| 401 | Unauthorized | Invalid or missing X-API-Key header |
| 403 | Forbidden | User trying to access another user's resources |
| 404 | Not Found | Trade ID doesn't exist |
| 422 | Unprocessable Entity | Request body validation failed (Pydantic errors) |
| 500 | Internal Server Error | AutoHedge execution failed or other server error |

**Sources:** [api/api.py:175-177](), [api/api.py:306-310](), [api/api.py:344-354]()

---

## Interactive API Documentation

The FastAPI server provides automatically generated interactive documentation:

- **Swagger UI:** `http://localhost:8000/docs` - Interactive API explorer with request/response examples
- **ReDoc:** `http://localhost:8000/redoc` - Clean, searchable API documentation

These interfaces are generated automatically from the Pydantic models and endpoint definitions in [api/api.py:130-443]().

**Sources:** [README.md:476-478]()

---

## Request/Response Examples

For complete working examples of how to interact with these endpoints using Python's `requests` library, see the test client implementation at [api/api_tests.py:1-187](). The test client demonstrates:

- User creation and API key management [api/api_tests.py:15-68]()
- Trade creation workflow [api/api_tests.py:106-123]()
- Trade listing with pagination [api/api_tests.py:125-136]()
- Analytics retrieval [api/api_tests.py:138-149]()

**Sources:** [api/api_tests.py:1-187]()

---

# Page: API Client Examples

# API Client Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



This page demonstrates practical examples of interacting with the AutoHedge REST API using various client tools and libraries. It focuses on the provided test client implementation and shows how to authenticate, make requests, and handle responses programmatically.

For information about the API server architecture and setup, see [REST API Server](#4.2). For detailed endpoint specifications and schemas, see [API Endpoints Reference](#4.4). For authentication mechanisms, see [API Authentication and User Management](#4.3).

---

## Test Client Architecture

The `AutoHedgeAPI` test client class provides a Python-based interface for interacting with the FastAPI server. It manages authentication, request formatting, and response handling.

### Class Structure

```mermaid
classDiagram
    class AutoHedgeAPI {
        +String base_url
        +String api_key
        +Dict headers
        +create_user() String
        +load_or_create_key() String
        +test_get_user_profile() Dict
        +test_create_trade() Dict
        +test_list_trades() Dict
        +test_get_analytics() Dict
        +run_all_tests() Dict
        -_make_request(method, endpoint, data) Dict
    }
    
    class RequestsLibrary {
        +post()
        +get()
        +delete()
    }
    
    AutoHedgeAPI --> RequestsLibrary : uses
```

The test client is implemented in [api/api_tests.py:8-172]() and encapsulates all API interaction logic in a reusable class.

**Sources:** [api/api_tests.py:1-187]()

---

## Authentication Workflow

The test client implements a two-stage authentication pattern: API key creation and persistent key management.

### Authentication Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "AutoHedgeAPI Client"
    participant FileSystem as "api_key.txt"
    participant API as "FastAPI Server /users"
    
    Client->>FileSystem: "Check for existing key"
    alt Key exists
        FileSystem-->>Client: "Return saved key"
        Client->>Client: "Set X-API-Key header"
    else No key found
        Client->>API: "POST /users (no auth)"
        Note over API: "Create new user"
        API-->>Client: "Return api_key in response"
        Client->>FileSystem: "Save api_key.txt"
        Client->>Client: "Set X-API-Key header"
    end
```

### Key Creation Implementation

The `create_user()` method generates a new user account and retrieves an API key:

| Step | Method Call | File Reference |
|------|-------------|----------------|
| 1. Generate unique username | `f"trader_{int(time.time())}"` | [api/api_tests.py:20]() |
| 2. POST to /users endpoint | `requests.post(f"{self.base_url}/users", ...)` | [api/api_tests.py:27-31]() |
| 3. Extract API key from response | `self.api_key = result["api_key"]` | [api/api_tests.py:35]() |
| 4. Update request headers | `self.headers["X-API-Key"] = self.api_key` | [api/api_tests.py:36]() |
| 5. Persist to file | `with open("api_key.txt", "w") as f: f.write(self.api_key)` | [api/api_tests.py:42-43]() |

The `load_or_create_key()` method implements the fallback logic, attempting to load from [api/api_tests.py:58-60]() before creating a new key at [api/api_tests.py:68]().

**Sources:** [api/api_tests.py:15-68](), [README.md:418-430]()

---

## Making HTTP Requests

The test client centralizes all HTTP operations in the `_make_request()` helper method, which handles authentication headers, error handling, and response parsing.

### Request Method Pattern

```mermaid
flowchart TB
    Start["_make_request(method, endpoint, data)"]
    BuildURL["url = base_url + endpoint"]
    CheckMethod{"method type?"}
    GET["requests.get(url, headers)"]
    POST["requests.post(url, headers, json=data)"]
    DELETE["requests.delete(url, headers)"]
    RaiseStatus["response.raise_for_status()"]
    ParseJSON["return response.json()"]
    ErrorHandler["Catch RequestException"]
    LogError["Print error details"]
    
    Start --> BuildURL
    BuildURL --> CheckMethod
    CheckMethod -->|"GET"| GET
    CheckMethod -->|"POST"| POST
    CheckMethod -->|"DELETE"| DELETE
    GET --> RaiseStatus
    POST --> RaiseStatus
    DELETE --> RaiseStatus
    RaiseStatus --> ParseJSON
    RaiseStatus --> ErrorHandler
    ErrorHandler --> LogError
    LogError --> Raise["raise exception"]
```

The implementation at [api/api_tests.py:70-93]() uses the `requests` library with the following pattern:

1. **URL Construction:** `url = f"{self.base_url}{endpoint}"` [api/api_tests.py:74]()
2. **Method Dispatch:** Conditional logic for GET/POST/DELETE [api/api_tests.py:77-84]()
3. **Error Handling:** `response.raise_for_status()` automatically raises exceptions for 4xx/5xx responses [api/api_tests.py:86]()
4. **Response Parsing:** Returns JSON if response body exists [api/api_tests.py:87]()

**Sources:** [api/api_tests.py:70-93]()

---

## API Operation Examples

The test client provides pre-built methods for each major API operation, demonstrating proper request formatting and response handling.

### User Profile Retrieval

```mermaid
graph LR
    A["test_get_user_profile()"] --> B["_make_request('GET', '/users/me')"]
    B --> C["API Server validates X-API-Key"]
    C --> D["Return User object"]
    D --> E["Print formatted JSON"]
    
    style A fill:#e1f5ff
    style D fill:#d4edda
```

Implementation at [api/api_tests.py:95-105]():
- **Endpoint:** `/users/me`
- **Method:** GET
- **Authentication:** Required (X-API-Key header)
- **Response:** User profile with `id`, `username`, `email`, `fund_name`, `fund_description`, `api_key`, `created_at`, `last_login`, `is_active`

### Trade Creation

```mermaid
graph TB
    A["test_create_trade()"] --> B["Construct trade_data dict"]
    B --> C["stocks: List[str]"]
    B --> D["task: str"]
    B --> E["allocation: float"]
    B --> F["strategy_type: Optional[str]"]
    B --> G["risk_level: Optional[int]"]
    C --> H["_make_request('POST', '/trades', trade_data)"]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I["API instantiates AutoHedge"]
    I --> J["Runs multi-agent pipeline"]
    J --> K["Returns TradeResponse"]
```

Implementation at [api/api_tests.py:106-123]():
- **Endpoint:** `/trades`
- **Method:** POST
- **Required Fields:** `stocks`, `task`, `allocation`
- **Optional Fields:** `strategy_type`, `risk_level`
- **Response:** Complete `TradeResponse` including `id`, `status`, `result`, `performance_metrics`

The test example at [api/api_tests.py:109-115]() demonstrates a typical request:

```python
{
    "stocks": ["NVDA", "AAPL", "GOOGL"],
    "task": "Analyze tech companies for a $1M allocation with focus on AI capabilities",
    "allocation": 1000000.0,
    "strategy_type": "momentum",
    "risk_level": 7
}
```

### Trade Listing

Implementation at [api/api_tests.py:125-136]():
- **Endpoint:** `/trades?limit={limit}`
- **Method:** GET
- **Query Parameters:** `limit` (default 5 in test)
- **Response:** Array of `TradeResponse` objects sorted by `created_at` descending

### Analytics Retrieval

Implementation at [api/api_tests.py:138-149]():
- **Endpoint:** `/analytics/history?days=30`
- **Method:** GET
- **Query Parameters:** `days` (time window for historical analysis)
- **Response:** `HistoricalAnalytics` object with aggregated metrics

**Sources:** [api/api_tests.py:95-149](), [README.md:346-410]()

---

## Complete Test Suite Execution

The `run_all_tests()` method orchestrates a complete API test cycle, executing operations in sequence with delays between requests.

### Test Execution Flow

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> GetProfile: "test_get_user_profile()"
    GetProfile --> CreateTrade: "test_create_trade()"
    CreateTrade --> Delay1: "time.sleep(1)"
    Delay1 --> ListTrades: "test_list_trades()"
    ListTrades --> Delay2: "time.sleep(1)"
    Delay2 --> GetAnalytics: "test_get_analytics()"
    GetAnalytics --> Delay3: "time.sleep(1)"
    Delay3 --> Complete
    Complete --> [*]
    
    GetProfile --> ErrorHandler: "exception"
    CreateTrade --> ErrorHandler: "exception"
    ListTrades --> ErrorHandler: "exception"
    GetAnalytics --> ErrorHandler: "exception"
    ErrorHandler --> Complete: "log error"
```

The implementation at [api/api_tests.py:151-171]() uses this pattern:

| Line | Operation | Purpose |
|------|-----------|---------|
| [155-160]() | Define test list | Array of method references to execute |
| [162-168]() | Execute loop | Iterate through tests, catch exceptions per-test |
| [167]() | Inter-test delay | `time.sleep(1)` to prevent rate limiting |
| [168]() | Error isolation | Individual test failures don't halt suite |

**Sources:** [api/api_tests.py:151-171]()

---

## Main Execution Entry Point

The module provides a standalone execution pattern for quick testing:

```mermaid
flowchart LR
    A["main()"] --> B["AutoHedgeAPI()"]
    B --> C["load_or_create_key()"]
    C --> D["run_all_tests()"]
    D --> E["Print results"]
    
    F["if __name__ == '__main__'"] --> G["main()"]
```

Implementation at [api/api_tests.py:174-186]():
1. Instantiate client at [api/api_tests.py:176]()
2. Load or create API key at [api/api_tests.py:179]()
3. Execute full test suite at [api/api_tests.py:182]()

To run the test client:
```bash
python api/api_tests.py
```

**Sources:** [api/api_tests.py:174-186]()

---

## Alternative Client Examples

### Using cURL

The README provides cURL examples for direct HTTP interaction without a client library.

**Create User (No Authentication Required):**
```bash
curl -X POST http://localhost:8000/users \
  -H "Content-Type: application/json" \
  -d '{
    "username": "trader1",
    "email": "trader@example.com",
    "fund_name": "Alpha Fund",
    "fund_description": "AI Trading Strategy"
  }'
```

**Get User Profile (Requires API Key):**
```bash
curl -X GET http://localhost:8000/users/me \
  -H "X-API-Key: your-api-key-here"
```

**Create Trade:**
```bash
curl -X POST http://localhost:8000/trades \
  -H "X-API-Key: your-api-key-here" \
  -H "Content-Type: application/json" \
  -d '{
    "stocks": ["NVDA", "AAPL"],
    "task": "Analyze tech stocks for $1M allocation",
    "allocation": 1000000.0,
    "strategy_type": "momentum",
    "risk_level": 7
  }'
```

**Sources:** [README.md:348-401]()

### Using Python Requests Library Directly

The README also provides a minimal Python example without the test client wrapper:

```python
import requests

BASE_URL = "http://localhost:8000"

# Step 1: Create user and get API key
response = requests.post(
    f"{BASE_URL}/users",
    json={
        "username": "test_trader",
        "email": "test@example.com",
        "fund_name": "Test Fund",
        "fund_description": "Test Strategy"
    }
)
api_key = response.json()["api_key"]
headers = {"X-API-Key": api_key}

# Step 2: Create a trade
trade = requests.post(
    f"{BASE_URL}/trades",
    headers=headers,
    json={
        "stocks": ["NVDA"],
        "task": "Test trade",
        "allocation": 1000000.0
    }
)
print(trade.json())
```

This pattern is documented at [README.md:413-446]().

**Sources:** [README.md:413-446]()

---

## Best Practices

### Error Handling Pattern

The test client implements comprehensive error handling at [api/api_tests.py:89-93]():

```python
except requests.exceptions.RequestException as e:
    print(f"❌ Error making request: {str(e)}")
    if hasattr(e.response, "json"):
        print(f"Error details: {e.response.json()}")
    raise
```

This pattern:
1. Catches all `requests` library exceptions
2. Logs the error message
3. Attempts to extract JSON error details from response
4. Re-raises to allow caller to handle

### API Key Management

The persistent key storage pattern at [api/api_tests.py:42-44]() and [api/api_tests.py:58-62]() demonstrates:
- **File-based persistence:** Store keys in `api_key.txt` for reuse across sessions
- **Automatic fallback:** Load existing key or create new one transparently
- **Security consideration:** In production, use environment variables or secure key management services instead of plain text files

### Response Validation

All test methods print formatted JSON responses using `json.dumps(result, indent=2)` for readability at [api/api_tests.py:101](), [api/api_tests.py:120](), [api/api_tests.py:133](), [api/api_tests.py:146](). This provides immediate visual feedback during testing.

**Sources:** [api/api_tests.py:42-44](), [api/api_tests.py:58-62](), [api/api_tests.py:89-93](), [api/api_tests.py:101](), [api/api_tests.py:120](), [api/api_tests.py:133](), [api/api_tests.py:146]()

---

## Client Initialization Parameters

The `AutoHedgeAPI` client accepts a `base_url` parameter at [api/api_tests.py:9]() with default value `"http://localhost:8000"`. For production deployments, override this:

```python
# Development
client = AutoHedgeAPI()  # Uses localhost:8000

# Production
client = AutoHedgeAPI(base_url="https://api.production.com")
```

The client also initializes default headers at [api/api_tests.py:12]() with `{"Content-Type": "application/json"}`, which is extended with the API key after authentication.

**Sources:** [api/api_tests.py:8-13]()

---

## Interactive API Documentation

The FastAPI server automatically generates interactive API documentation at two endpoints:

| Documentation Type | URL | Description |
|-------------------|-----|-------------|
| Swagger UI | `http://localhost:8000/docs` | Interactive API explorer with request/response testing |
| ReDoc | `http://localhost:8000/redoc` | Alternative documentation format optimized for reading |

These interfaces allow:
- Browsing all available endpoints
- Viewing request/response schemas
- Testing endpoints directly in the browser
- Generating code snippets for various languages

**Sources:** [README.md:476-478]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



## Purpose and Scope

This document provides an overview of all external services, APIs, and frameworks that AutoHedge integrates with to provide its autonomous trading capabilities. AutoHedge depends on several critical external systems for AI processing, market data acquisition, and observability.

For detailed information on specific integrations:
- Market data acquisition via TickrAgent: see [5.1](#5.1)
- AI models and Swarms framework usage: see [5.2](#5.2)
- Logging and monitoring infrastructure: see [5.3](#5.3)

---

## Integration Architecture Overview

AutoHedge relies on four categories of external integrations:

| Category | Service | Purpose | Required |
|----------|---------|---------|----------|
| **AI Orchestration** | Swarms Framework | Agent management and conversation tracking | Yes |
| **AI Models** | OpenAI API (via Swarms) | LLM inference for agent reasoning | Yes |
| **Market Data** | TickrAgent | Real-time market data aggregation | Yes |
| **Logging** | Loguru | Local file-based logging | Yes |
| **Logging** | Swarms World API | Centralized agent activity tracking | No |

### System Integration Map

```mermaid
graph TB
    subgraph "AutoHedge Core"
        Main["AutoHedge Class<br/>[autohedge/main.py:422-583]"]
        Director["TradingDirector<br/>[autohedge/main.py:242-354]"]
        Quant["QuantAnalyst<br/>[autohedge/main.py:356-420]"]
        Risk["RiskManager<br/>[autohedge/main.py:159-188]"]
        Exec["ExecutionAgent<br/>[autohedge/main.py:210-240]"]
    end
    
    subgraph "AI Layer"
        Swarms["swarms.Agent<br/>Agent orchestration"]
        OpenAI["OpenAI API<br/>LLM inference"]
        Conv["swarms.Conversation<br/>Message tracking"]
    end
    
    subgraph "Data Layer"
        Tickr["tickr_agent.TickrAgent<br/>Market data"]
        MarketAPIs["External Market APIs<br/>Coinbase, Binance, Yahoo"]
    end
    
    subgraph "Observability Layer"
        Loguru["loguru.logger<br/>File logging"]
        WorldAPI["Swarms World API<br/>Agent tracking"]
    end
    
    Main --> Director
    Main --> Quant
    Main --> Risk
    Main --> Exec
    
    Director --> Swarms
    Quant --> Swarms
    Risk --> Swarms
    Exec --> Swarms
    
    Director --> Tickr
    Tickr --> MarketAPIs
    
    Swarms --> OpenAI
    Swarms --> WorldAPI
    
    Main --> Conv
    Main --> Loguru
    Director --> Loguru
    Quant --> Loguru
    Risk --> Loguru
```

**Sources:** [autohedge/main.py:1-583]()

---

## Core Integration Details

### Swarms Framework Integration

The Swarms framework provides the foundational agent orchestration layer for AutoHedge. Every AI agent in the system is instantiated as a `swarms.Agent` object.

#### Agent Instantiation Pattern

All agents follow a consistent instantiation pattern with the Swarms `Agent` class:

```python
from swarms import Agent

agent = Agent(
    agent_name="<AgentName>",
    system_prompt="<PROMPT_CONSTANT>",
    model_name="groq/deepseek-r1-distill-llama-70b",
    output_type="str",
    max_loops=1,
    verbose=True,
    context_length=16000
)
```

**Sources:** [autohedge/main.py:264-272](), [autohedge/main.py:370-378](), [autohedge/main.py:161-169](), [autohedge/main.py:212-220]()

#### Agent Instances in AutoHedge

| Agent Class | Agent Name | Line Reference | Model |
|-------------|------------|----------------|-------|
| `TradingDirector` | `"Trading-Director"` | [264-272]() | `groq/deepseek-r1-distill-llama-70b` |
| `QuantAnalyst` | `"Quant-Analyst"` | [370-378]() | `groq/deepseek-r1-distill-llama-70b` |
| `RiskManager` | `"Risk-Manager"` | [161-169]() | `groq/deepseek-r1-distill-llama-70b` |
| `ExecutionAgent` | `"Execution-Agent"` | [212-220]() | `groq/deepseek-r1-distill-llama-70b` |
| `sentiment_agent` | `"Sentiment-Agent"` | [91-99]() | `gpt-4o-mini` |

#### Conversation Management

The `swarms.Conversation` class tracks all inter-agent communication throughout a trading cycle:

```mermaid
graph LR
    Init["AutoHedge.__init__<br/>[main.py:475]"]
    Conv["self.conversation = Conversation(time_enabled=True)"]
    Add1["conversation.add()<br/>User task"]
    Add2["conversation.add_message()<br/>Agent responses"]
    Return["conversation.return_messages_as_list()"]
    
    Init --> Conv
    Conv --> Add1
    Add1 --> Add2
    Add2 --> Return
```

The conversation log captures:
- Initial user task ([main.py:490]())
- Director thesis generation ([main.py:501-504]())
- Quant analysis results ([main.py:519-521]())
- Risk assessment ([main.py:528-530]())
- Execution orders ([main.py:537-539]())
- Final director decision ([main.py:548-550]())

**Sources:** [autohedge/main.py:8](), [autohedge/main.py:475](), [autohedge/main.py:490-550]()

---

### TickrAgent Integration

`TickrAgent` is the primary market data provider, instantiated by the `TradingDirector` class during thesis generation.

#### TickrAgent Configuration

```mermaid
graph TB
    Director["TradingDirector.generate_thesis()"]
    Init["self.tickr = TickrAgent()"]
    Config["Configuration"]
    Run["tickr.run()"]
    
    Director --> Init
    Init --> Config
    Config --> Run
    
    Config --> |"stocks=[stock]"| Param1["Stock list"]
    Config --> |"max_loops=1"| Param2["Single iteration"]
    Config --> |"workers=10"| Param3["10 parallel workers"]
    Config --> |"retry_attempts=1"| Param4["Retry once"]
    Config --> |"context_length=16000"| Param5["16K context"]
```

The `TickrAgent` is instantiated with specific parameters for each stock analysis:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `stocks` | `[stock]` | Single stock ticker to analyze |
| `max_loops` | `1` | Run once per request |
| `workers` | `10` | Parallel API request workers |
| `retry_attempts` | `1` | Single retry on failure |
| `context_length` | `16000` | Token limit for LLM context |

**Sources:** [autohedge/main.py:9](), [autohedge/main.py:293-299]()

#### Data Flow

```mermaid
sequenceDiagram
    participant Director as "TradingDirector"
    participant Tickr as "TickrAgent"
    participant APIs as "Market APIs<br/>(Coinbase/Binance/Yahoo)"
    participant LLM as "OpenAI API"
    
    Director->>Tickr: run(task + stock)
    Tickr->>APIs: Fetch market data
    APIs-->>Tickr: Price, volume, indicators
    Tickr->>LLM: Analyze data
    LLM-->>Tickr: Structured analysis
    Tickr-->>Director: market_data string
    Note over Director: Use in thesis prompt
```

The `TickrAgent` aggregates data from multiple sources (Coinbase, Binance, Yahoo Finance) and returns a comprehensive market analysis string that is incorporated into the Director's thesis generation prompt.

**Sources:** [autohedge/main.py:302-304](), [autohedge/main.py:306-314]()

---

### OpenAI API Integration

All AI agents communicate with OpenAI's API through the Swarms framework. The API key is configured via environment variables.

#### Model Configuration

AutoHedge uses two primary models:

**Primary Model: `groq/deepseek-r1-distill-llama-70b`**
- Used by: TradingDirector, QuantAnalyst, RiskManager, ExecutionAgent
- Context length: 16,000 tokens
- Purpose: Complex reasoning for trading decisions

**Secondary Model: `gpt-4o-mini`**
- Used by: Sentiment Agent
- Context length: 16,000 tokens  
- Purpose: Lightweight sentiment analysis

**Sources:** [autohedge/main.py:267](), [autohedge/main.py:373](), [autohedge/main.py:164](), [autohedge/main.py:215](), [autohedge/main.py:94]()

#### API Key Configuration

The OpenAI API key must be configured in the environment:

```
OPENAI_API_KEY="sk-..."
```

This environment variable is read by the Swarms framework, which handles all API communication.

**Sources:** README.md references environment configuration

---

### Logging Infrastructure

AutoHedge implements dual logging: local file-based logging via Loguru and centralized agent tracking via Swarms World API.

#### Loguru Configuration

The `loguru` logger is imported and used throughout the codebase for structured logging:

```python
from loguru import logger

logger.info("Initializing Trading Director")
logger.error(f"Error in trading cycle: {str(e)}")
```

Key logging points:

| Location | Log Statement | Purpose |
|----------|---------------|---------|
| [main.py:263]() | `"Initializing Trading Director"` | Director startup |
| [main.py:291]() | `f"Generating thesis for {stock}"` | Thesis generation start |
| [main.py:317-319]() | `f"Error generating thesis for {stock}: {str(e)}"` | Thesis generation error |
| [main.py:369]() | `"Initializing Quant Analyst"` | Quant agent startup |
| [main.py:391]() | `f"Performing quant analysis for {stock}"` | Analysis start |
| [main.py:416-418]() | `f"Error in quant analysis for {stock}: {str(e)}"` | Analysis error |
| [main.py:463]() | `"Initializing Automated Trading System"` | System startup |
| [main.py:489]() | `"Starting trading cycle"` | Cycle start |
| [main.py:494]() | `f"Processing {stock}"` | Stock processing |
| [main.py:581]() | `f"Error in trading cycle: {str(e)}"` | Cycle error |

**Sources:** [autohedge/main.py:6](), [autohedge/main.py:263](), [autohedge/main.py:291](), [autohedge/main.py:317-319](), [autohedge/main.py:369](), [autohedge/main.py:391](), [autohedge/main.py:416-418](), [autohedge/main.py:463](), [autohedge/main.py:489](), [autohedge/main.py:494](), [autohedge/main.py:581]()

#### Swarms World API Integration

The Swarms framework automatically logs agent activity to the Swarms World API when agents are executed. This provides centralized tracking across all agent invocations without requiring explicit API calls in the AutoHedge code.

For detailed logging configuration and rotation policies, see [5.3](#5.3).

---

## Integration Data Flow

The following diagram illustrates how data flows through all external integrations during a single trading cycle:

```mermaid
graph TB
    subgraph "External Services"
        ENV["Environment Variables<br/>OPENAI_API_KEY<br/>WORKSPACE_DIR"]
        Market["Market APIs<br/>Coinbase/Binance/Yahoo"]
        OpenAI["OpenAI API<br/>gpt-4o-mini<br/>deepseek-r1"]
        WorldAPI["Swarms World API<br/>Agent tracking"]
        FileSystem["File System<br/>Log files<br/>Output JSON"]
    end
    
    subgraph "AutoHedge System"
        Init["System Initialization"]
        Tickr["TickrAgent.run()"]
        Director["director_agent.run()"]
        Quant["quant_agent.run()"]
        Risk["risk_agent.run()"]
        Exec["execution_agent.run()"]
        Conv["Conversation.add()"]
        Logger["logger.info/error()"]
    end
    
    ENV --> Init
    Init --> Tickr
    Tickr --> Market
    Market --> Tickr
    
    Tickr --> Director
    Director --> OpenAI
    OpenAI --> Director
    Director --> WorldAPI
    
    Director --> Quant
    Quant --> OpenAI
    OpenAI --> Quant
    Quant --> WorldAPI
    
    Quant --> Risk
    Risk --> OpenAI
    OpenAI --> Risk
    Risk --> WorldAPI
    
    Risk --> Exec
    Exec --> OpenAI
    OpenAI --> Exec
    Exec --> WorldAPI
    
    Director --> Conv
    Quant --> Conv
    Risk --> Conv
    Exec --> Conv
    
    Director --> Logger
    Quant --> Logger
    Risk --> Logger
    Exec --> Logger
    Logger --> FileSystem
    
    Conv --> FileSystem
```

**Sources:** [autohedge/main.py:1-583]()

---

## Dependency Management

### Required Environment Variables

| Variable | Required | Used By | Purpose |
|----------|----------|---------|---------|
| `OPENAI_API_KEY` | Yes | Swarms Framework | Authenticate OpenAI API requests |
| `WORKSPACE_DIR` | No | Swarms Framework | Directory for agent workspace files |

### Python Package Dependencies

AutoHedge's external integrations are declared as package dependencies:

**Core Dependencies:**
- `swarms` - Agent orchestration framework
- `tickr-agent` - Market data aggregation
- `pydantic` - Data validation (for output models)
- `loguru` - Logging infrastructure

These dependencies are managed through the project's `pyproject.toml` and `requirements.txt` files.

**Sources:** Package manifest files referenced in the repository

---

## Error Handling and Resilience

### Integration Error Patterns

Each integration point implements error handling:

**TickrAgent Errors:**
```python
try:
    market_data = self.tickr.run(...)
except Exception as e:
    logger.error(f"Error generating thesis for {stock}: {str(e)}")
    raise
```

**Agent Execution Errors:**
```python
try:
    analysis = self.quant_agent.run(prompt)
    return analysis
except Exception as e:
    logger.error(f"Error in quant analysis for {stock}: {str(e)}")
    raise
```

All errors are logged via Loguru and propagated to the caller for handling.

**Sources:** [autohedge/main.py:316-320](), [autohedge/main.py:415-419](), [autohedge/main.py:580-582]()

### Retry Configuration

The `TickrAgent` is configured with `retry_attempts=1`, providing a single retry for transient API failures when fetching market data.

**Sources:** [autohedge/main.py:297]()

---

## Integration Testing

To verify external integrations are functioning correctly:

1. **Environment Setup:** Ensure `OPENAI_API_KEY` is set
2. **Market Data:** TickrAgent will attempt to fetch data from market APIs
3. **AI Models:** Each agent will make LLM API calls via Swarms
4. **Logging:** Check for log files in the workspace directory

Test scripts that exercise these integrations can be found in the repository's `example.py` and API test files.

**Sources:** Repository structure references

---

## Future Integration Points

The codebase contains placeholder integrations for brokerage APIs that are not yet active in the main trading pipeline:

- TD Ameritrade client wrapper
- E*TRADE client wrapper  
- TradeStation integration

These are currently standalone tools that represent future execution capabilities. For documentation on these integrations, see [6](#6).

---

This completes the overview of AutoHedge's external integrations. For specific details on each integration category, refer to the child pages linked at the beginning of this document.

---

# Page: Market Data Integration (TickrAgent)

# Market Data Integration (TickrAgent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)

</details>



## Purpose and Scope

This document explains how AutoHedge integrates with the TickrAgent library to fetch real-time market data. TickrAgent serves as the primary market data provider, aggregating information from multiple sources (Coinbase, Binance, Yahoo Finance) and delivering it to the trading agents for analysis.

For information about how this market data is consumed by AI agents, see [AI Models and Swarms Framework](#5.2). For details on how the TradingDirector uses this data, see [Trading Director Agent](#3.3).

---

## Overview

TickrAgent is an external Python package that provides AutoHedge with market data aggregation capabilities. Rather than connecting directly to multiple data providers, AutoHedge delegates all market data fetching to TickrAgent, which handles API connections, data normalization, and fallback mechanisms.

The integration is intentionally lightweight: TickrAgent is instantiated on-demand within the `TradingDirector` class each time a trading thesis needs to be generated. This ensures fresh data for each analysis cycle and avoids maintaining persistent connections.

**Sources:** [autohedge/main.py:1-10](), [README.md:22]()

---

## Integration Architecture

### High-Level Data Flow

```mermaid
graph TB
    subgraph "AutoHedge Core"
        AutoHedge["AutoHedge<br/>main.py:422-583"]
        TradingDirector["TradingDirector<br/>main.py:242-354"]
    end
    
    subgraph "TickrAgent Library"
        TickrAgent["TickrAgent<br/>tickr_agent.main"]
        TickrRun["run() method<br/>Executes data fetch"]
    end
    
    subgraph "External Market Data APIs"
        Coinbase["Coinbase API<br/>Spot Prices"]
        Binance["Binance API<br/>Ticker Data"]
        Yahoo["Yahoo Finance<br/>Historical Data"]
    end
    
    subgraph "AI Processing"
        DirectorAgent["Director Agent<br/>Swarms Agent Instance"]
        LLM["OpenAI/Deepseek<br/>LLM Backend"]
    end
    
    AutoHedge -->|"run(task)"| TradingDirector
    TradingDirector -->|"generate_thesis(task, stock)"| TickrAgent
    TradingDirector -->|"Instantiates at line 293"| TickrAgent
    TickrAgent -->|"run(prompt)"| TickrRun
    
    TickrRun --> Coinbase
    TickrRun --> Binance
    TickrRun --> Yahoo
    
    TickrRun -.->|"returns market_data str"| TradingDirector
    TradingDirector -->|"market_data + task"| DirectorAgent
    DirectorAgent --> LLM
    DirectorAgent -.->|"thesis"| TradingDirector
```

**Sources:** [autohedge/main.py:242-354](), [autohedge/main.py:477-583]()

---

## Code Integration Points

### Initialization in TradingDirector

TickrAgent is instantiated within the `generate_thesis()` method of the `TradingDirector` class. This happens each time a new stock needs to be analyzed:

```mermaid
sequenceDiagram
    participant AH as AutoHedge.run()
    participant TD as TradingDirector
    participant TA as TickrAgent
    participant APIs as Market Data APIs
    participant DA as Director Agent
    
    AH->>TD: generate_thesis(task, stock)
    Note over TD: Line 293: Create TickrAgent instance
    TD->>TA: TickrAgent(stocks=[stock], ...)
    Note over TA: Configure: max_loops=1, workers=10
    TD->>TA: run(prompt)
    TA->>APIs: Fetch data from Coinbase/Binance/Yahoo
    APIs-->>TA: Return market data
    TA-->>TD: Return aggregated market_data (str)
    Note over TD: Line 306-313: Build prompt with market data
    TD->>DA: director_agent.run(prompt)
    DA-->>TD: Return thesis
    TD-->>AH: Return (thesis, market_data)
```

**Sources:** [autohedge/main.py:276-320]()

---

## Configuration Parameters

The `TickrAgent` is initialized with the following configuration in the `TradingDirector.generate_thesis()` method:

| Parameter | Value | Location | Purpose |
|-----------|-------|----------|---------|
| `stocks` | `[stock]` | [main.py:294]() | Single-element list containing the stock ticker being analyzed |
| `max_loops` | `1` | [main.py:295]() | Execute data fetch once per invocation |
| `workers` | `10` | [main.py:296]() | Number of concurrent workers for parallel data fetching |
| `retry_attempts` | `1` | [main.py:297]() | Number of retry attempts for failed API calls |
| `context_length` | `16000` | [main.py:298]() | Token context window for processing results |

These parameters are hardcoded and not currently configurable by the end user. The configuration prioritizes speed (`max_loops=1`, `workers=10`) and reliability (`retry_attempts=1`) for production use.

**Sources:** [autohedge/main.py:293-299]()

---

## Market Data Retrieval Process

### Data Fetch Invocation

```mermaid
graph LR
    subgraph "Input Construction"
        Task["task parameter<br/>(user's trading objective)"]
        Stock["stock parameter<br/>(ticker symbol)"]
        Prompt["Formatted prompt string"]
    end
    
    subgraph "TickrAgent Execution"
        Run["tickr.run()<br/>line 302-304"]
        Fetch["Data aggregation<br/>from multiple sources"]
    end
    
    subgraph "Output"
        MarketData["market_data (str)<br/>Aggregated market info"]
        Thesis["Combined prompt<br/>line 306-313"]
    end
    
    Task --> Prompt
    Stock --> Prompt
    Prompt --> Run
    Run --> Fetch
    Fetch --> MarketData
    MarketData --> Thesis
    Stock --> Thesis
    Task --> Thesis
```

The invocation happens at [main.py:302-304]():

```python
market_data = self.tickr.run(
    f"{task} Analyze current market conditions and key metrics for {stock}"
)
```

The `task` parameter (provided by the user) is prepended to a fixed analysis request. This allows TickrAgent to contextualize its data fetch based on the user's objective (e.g., "Let's analyze nvidia to see if we should buy it").

**Sources:** [autohedge/main.py:302-304](), [autohedge/main.py:276-282]()

---

## Data Format and Structure

### What TickrAgent Returns

TickrAgent returns a string containing aggregated market data. The exact structure depends on TickrAgent's implementation, but typically includes:

- Current stock price and price history
- Volume data
- Technical indicators (if available)
- Recent price movements
- Market sentiment indicators

The data is returned as an unstructured string, which is then:
1. Passed directly to the Director Agent's LLM for interpretation
2. Appended to stock symbols for downstream agents (Quant, Risk, Execution)

**Sources:** [autohedge/main.py:302-314](), [autohedge/main.py:497-509]()

---

## Usage in Trading Pipeline

### Integration with Agent Workflow

```mermaid
graph TB
    subgraph "Stock Loop - main.py:493-550"
        Start["for stock in self.stocks"]
    end
    
    subgraph "Market Data Phase"
        GenThesis["generate_thesis(task, stock)<br/>line 497-499"]
        FetchData["TickrAgent.run()<br/>Fetch market data<br/>line 302-304"]
        MarketData["market_data (str)"]
    end
    
    subgraph "Thesis Generation Phase"
        BuildPrompt["Build prompt with:<br/>- task<br/>- stock<br/>- market_data<br/>line 306-313"]
        DirectorRun["director_agent.run(prompt)<br/>line 313"]
        Thesis["thesis (str)"]
    end
    
    subgraph "Downstream Agent Usage"
        QuantAnalyze["quant.analyze(stock + market_data, thesis)<br/>line 507-509"]
        RiskAssess["risk.assess_risk(stock + market_data, ...)<br/>line 524-526"]
        ExecOrder["execution.generate_order(...)<br/>line 533-535"]
        FinalDecision["director.make_decision(order + market_data + ..., thesis)<br/>line 544-546"]
    end
    
    Start --> GenThesis
    GenThesis --> FetchData
    FetchData --> MarketData
    MarketData --> BuildPrompt
    BuildPrompt --> DirectorRun
    DirectorRun --> Thesis
    
    Thesis --> QuantAnalyze
    MarketData -.->|"Appended to stock"| QuantAnalyze
    QuantAnalyze --> RiskAssess
    MarketData -.->|"Appended to stock"| RiskAssess
    RiskAssess --> ExecOrder
    ExecOrder --> FinalDecision
    MarketData -.->|"Included in context"| FinalDecision
```

The market data is used at multiple stages:
1. **Thesis Generation** (line 497-499): Fresh data fetched via TickrAgent
2. **Quant Analysis** (line 507-509): `stock + market_data` concatenated for context
3. **Risk Assessment** (line 524-526): `stock + market_data` concatenated for context
4. **Final Decision** (line 544-546): `market_data` included in decision context

**Sources:** [autohedge/main.py:493-550]()

---

## Conversation Logging

Market data is logged to the conversation history immediately after retrieval:

```mermaid
graph LR
    subgraph "Data Flow"
        Fetch["TickrAgent.run()<br/>Returns market_data"]
        Thesis["director_agent.run()<br/>Returns thesis"]
    end
    
    subgraph "Conversation Object - line 475"
        Conv["self.conversation<br/>Conversation(time_enabled=True)"]
        AddMsg["add_message()<br/>line 501-504"]
    end
    
    subgraph "Logged Content"
        Content["Role: self.director.agent_name<br/>Content: Stock + Market Data + Thesis"]
    end
    
    Fetch --> Thesis
    Thesis --> AddMsg
    AddMsg --> Content
    Content --> Conv
```

The logging happens at [main.py:501-504]():

```python
self.conversation.add_message(
    role=self.director.agent_name,
    content=f"Stock: {stock}\nMarket Data: {market_data}\nThesis: {thesis}",
)
```

This creates an auditable trail showing exactly what market data informed each trading decision.

**Sources:** [autohedge/main.py:501-504](), [autohedge/main.py:475]()

---

## Error Handling

The market data fetch is wrapped in a try-except block within `generate_thesis()`:

```mermaid
graph TB
    Try["try: block<br/>line 301-314"]
    Fetch["market_data = self.tickr.run(...)<br/>line 302-304"]
    BuildPrompt["prompt = f'...'<br/>line 306-313"]
    RunAgent["thesis = self.director_agent.run(prompt)<br/>line 313"]
    Return["return thesis, market_data<br/>line 314"]
    
    Except["except Exception as e<br/>line 316-320"]
    LogError["logger.error(f'Error generating thesis...')<br/>line 317-319"]
    Raise["raise<br/>line 320"]
    
    Try --> Fetch
    Fetch --> BuildPrompt
    BuildPrompt --> RunAgent
    RunAgent --> Return
    
    Fetch -.->|"Error"| Except
    BuildPrompt -.->|"Error"| Except
    RunAgent -.->|"Error"| Except
    
    Except --> LogError
    LogError --> Raise
```

Any failure in TickrAgent (network issues, API limits, invalid ticker) will:
1. Be caught by the exception handler at [main.py:316]()
2. Be logged with the stock symbol and error details at [main.py:317-319]()
3. Propagate up to the caller via `raise` at [main.py:320]()

This ensures that data fetch failures are visible and halt the trading cycle rather than proceeding with incomplete information.

**Sources:** [autohedge/main.py:301-320]()

---

## Relationship to Other Components

### Director Agent Dependency

```mermaid
graph TB
    subgraph "TradingDirector Class"
        Init["__init__()<br/>line 256-272"]
        GenThesis["generate_thesis()<br/>line 276-320"]
        DirectorAgent["self.director_agent<br/>Swarms Agent<br/>line 264-272"]
    end
    
    subgraph "TickrAgent Integration"
        CreateTickr["self.tickr = TickrAgent(...)<br/>line 293-299"]
        RunTickr["self.tickr.run(...)<br/>line 302-304"]
        MarketData["market_data (str)"]
    end
    
    subgraph "Prompt Construction"
        Prompt["Combined prompt:<br/>task + stock + market_data<br/>line 306-313"]
    end
    
    Init -.->|"No TickrAgent here"| DirectorAgent
    GenThesis --> CreateTickr
    CreateTickr --> RunTickr
    RunTickr --> MarketData
    MarketData --> Prompt
    Prompt --> DirectorAgent
```

**Key Design Decision:** TickrAgent is NOT initialized in `TradingDirector.__init__()`. Instead, it's created fresh in each call to `generate_thesis()`. This ensures:
- Each analysis uses the most current market data
- No stale connections or cached data
- Resource cleanup after each fetch

**Sources:** [autohedge/main.py:256-272](), [autohedge/main.py:276-320]()

---

## Limitations and Considerations

### Current Constraints

| Constraint | Description | Impact |
|------------|-------------|--------|
| **Single Stock per Instance** | TickrAgent is instantiated with `stocks=[stock]` (single element) | Each stock in a multi-stock run requires a separate TickrAgent instantiation |
| **No Data Caching** | New instance created for each `generate_thesis()` call | Repeated analysis of the same stock re-fetches data |
| **String-based Data** | Market data returned as unstructured string | No type safety; downstream agents must parse string content |
| **Hardcoded Configuration** | All TickrAgent parameters fixed at [main.py:293-299]() | Users cannot adjust workers, retry attempts, or context length |
| **No Fallback** | If TickrAgent fails, entire trading cycle aborts | No alternative data sources if TickrAgent is unavailable |

**Sources:** [autohedge/main.py:293-299](), [autohedge/main.py:302-320]()

---

## Cryptocurrency Support

The `TradingDirector` class includes a commented-out cryptocurrency integration:

- [main.py:274](): `# self.crypto_agent = CryptoAgentWrapper()`
- [main.py:327-353](): `generate_thesis_crypto()` method exists but is unused

The `generate_thesis_crypto()` method would use `self.crypto_agent` instead of TickrAgent for cryptocurrency analysis. This feature appears to be experimental or deprecated.

**Sources:** [autohedge/main.py:274](), [autohedge/main.py:327-353]()

---

## Example: Complete Data Flow

### Tracing a Single Stock Analysis

```mermaid
sequenceDiagram
    participant User
    participant AutoHedge
    participant TradingDirector
    participant TickrAgent
    participant APIs as External APIs
    participant DirectorAgent as Director Agent LLM
    participant Conversation
    
    User->>AutoHedge: run(task="Analyze NVDA", stocks=["NVDA"])
    AutoHedge->>TradingDirector: generate_thesis(task, stock="NVDA")
    
    Note over TradingDirector: Line 293-299: Initialize TickrAgent
    TradingDirector->>TickrAgent: TickrAgent(stocks=["NVDA"], max_loops=1, ...)
    
    Note over TradingDirector: Line 302-304: Fetch market data
    TradingDirector->>TickrAgent: run("Analyze NVDA market conditions")
    TickrAgent->>APIs: Request data for NVDA
    APIs-->>TickrAgent: Return price, volume, indicators
    TickrAgent-->>TradingDirector: market_data (string)
    
    Note over TradingDirector: Line 306-313: Build prompt
    TradingDirector->>DirectorAgent: run(task + stock + market_data)
    DirectorAgent-->>TradingDirector: thesis (string)
    
    Note over TradingDirector: Line 501-504: Log to conversation
    TradingDirector->>Conversation: add_message(role, stock + market_data + thesis)
    
    TradingDirector-->>AutoHedge: (thesis, market_data)
    Note over AutoHedge: Continue to Quant, Risk, Execution agents...
```

**Sources:** [autohedge/main.py:276-320](), [autohedge/main.py:477-550]()

---

## Summary

TickrAgent serves as AutoHedge's gateway to real-time market data, providing a lightweight, on-demand integration that:

- Fetches fresh data for each stock analysis
- Aggregates information from multiple market data providers
- Returns unstructured string data for LLM consumption
- Is tightly coupled to the `TradingDirector.generate_thesis()` method
- Has no configuration exposure to end users

The integration is intentionally simple: instantiate, fetch, discard. This design prioritizes data freshness and simplicity over performance optimization or data caching.

**Sources:** [autohedge/main.py:1-583](), [README.md:1-510]()

---

# Page: AI Models and Swarms Framework

# AI Models and Swarms Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/main.py](autohedge/main.py)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page documents AutoHedge's integration with the **Swarms framework** for agent orchestration and its use of various **Large Language Models (LLMs)** for AI-powered trading analysis. It covers:

- The Swarms framework architecture and how AutoHedge leverages it
- Configuration of AI agents using the `Agent` class
- LLM model selection and parameters
- Conversation logging and message tracking

For information about how agents are organized into a trading pipeline, see [Architecture Overview](#3.1). For details on how market data is integrated, see [Market Data Integration](#5.1). For logging infrastructure beyond agent conversations, see [Logging and Monitoring](#5.3).

---

## Overview of the Swarms Framework

The **Swarms framework** is an external dependency that provides the foundational infrastructure for creating, managing, and orchestrating AI agents in AutoHedge. It abstracts away the complexity of LLM integration, conversation management, and agent coordination.

### Core Components Used

AutoHedge imports two primary classes from the Swarms framework:

| Component | Purpose | Usage in AutoHedge |
|-----------|---------|-------------------|
| `Agent` | Creates individual AI agents with specific roles, prompts, and model configurations | Used to instantiate all four specialized agents (Director, Quant, Risk, Execution) |
| `Conversation` | Manages conversation history and inter-agent communication | Tracks all agent interactions throughout a trading cycle |

```mermaid
graph TB
    subgraph "Swarms Framework External Dependency"
        SwarmsPkg["swarms package"]
        AgentClass["Agent class"]
        ConvClass["Conversation class"]
        
        SwarmsPkg --> AgentClass
        SwarmsPkg --> ConvClass
    end
    
    subgraph "AutoHedge Integration"
        MainModule["autohedge/main.py"]
        Director["TradingDirector"]
        Quant["QuantAnalyst"]
        Risk["RiskManager"]
        Exec["ExecutionAgent"]
        ConvInstance["Conversation instance"]
        
        MainModule --> Director
        MainModule --> Quant
        MainModule --> Risk
        MainModule --> Exec
        MainModule --> ConvInstance
    end
    
    subgraph "LLM Backend"
        OpenAI["OpenAI API"]
        Groq["Groq API Deepseek models"]
    end
    
    AgentClass -.->|"imported by"| Director
    AgentClass -.->|"imported by"| Quant
    AgentClass -.->|"imported by"| Risk
    AgentClass -.->|"imported by"| Exec
    ConvClass -.->|"imported by"| ConvInstance
    
    AgentClass --> OpenAI
    AgentClass --> Groq
```

**Sources:** [autohedge/main.py:1-10](), [pyproject.toml:24-30]()

---

## Agent Class Configuration

The `Agent` class from Swarms is the core building block for all AI agents in AutoHedge. Each agent is instantiated with a specific configuration that defines its behavior, model, and operational parameters.

### Agent Initialization Pattern

Every agent in AutoHedge follows a consistent initialization pattern:

```python
agent = Agent(
    agent_name="<unique-identifier>",
    system_prompt="<role-specific-instructions>",
    model_name="<llm-model-identifier>",
    output_type="str",
    max_loops=1,
    verbose=True,
    context_length=16000
)
```

### Configuration Parameters

| Parameter | Type | Purpose | Typical Value |
|-----------|------|---------|---------------|
| `agent_name` | str | Unique identifier for the agent | "Trading-Director", "Quant-Analyst", etc. |
| `system_prompt` | str | Role-specific instructions defining agent behavior | Multi-line prompt string (see prompt constants) |
| `model_name` | str | LLM model identifier | "groq/deepseek-r1-distill-llama-70b", "gpt-4o-mini" |
| `output_type` | str | Expected output format | "str" (string output) |
| `max_loops` | int | Number of reasoning iterations | 1 (single-pass analysis) |
| `verbose` | bool | Enable detailed logging | True |
| `context_length` | int | Token context window | 16000 (16K tokens) |

**Sources:** [autohedge/main.py:161-169](), [autohedge/main.py:264-272](), [autohedge/main.py:370-378](), [autohedge/main.py:212-220]()

---

## AI Models and LLM Selection

AutoHedge uses two primary LLM providers and models, each selected for specific capabilities and cost-efficiency.

### Model Inventory

```mermaid
graph LR
    subgraph "Primary Models in Production"
        Deepseek["groq/deepseek-r1-distill-llama-70b"]
        GPT4oMini["gpt-4o-mini"]
    end
    
    subgraph "Agent Assignments"
        Director["TradingDirector<br/>Director Agent"]
        Quant["QuantAnalyst<br/>Quant Agent"]
        Risk["RiskManager<br/>Risk Agent"]
        Exec["ExecutionAgent<br/>Execution Agent"]
        Sentiment["sentiment_agent"]
    end
    
    Deepseek -->|"powers"| Director
    Deepseek -->|"powers"| Quant
    Deepseek -->|"powers"| Risk
    Deepseek -->|"powers"| Exec
    GPT4oMini -->|"powers"| Sentiment
```

### Model Details

#### Deepseek-R1-Distill-Llama-70B (via Groq)

- **Model Identifier:** `groq/deepseek-r1-distill-llama-70b`
- **Provider:** Groq API
- **Used By:** TradingDirector, QuantAnalyst, RiskManager, ExecutionAgent
- **Context Length:** 16,000 tokens
- **Reasoning:** Provides advanced reasoning capabilities for complex financial analysis while being cost-effective

**Code References:**
- [autohedge/main.py:267]() - TradingDirector initialization
- [autohedge/main.py:373]() - QuantAnalyst initialization
- [autohedge/main.py:164]() - RiskManager initialization
- [autohedge/main.py:215]() - ExecutionAgent initialization

#### GPT-4o-Mini (OpenAI)

- **Model Identifier:** `gpt-4o-mini`
- **Provider:** OpenAI API
- **Used By:** Sentiment Agent (experimental)
- **Context Length:** 16,000 tokens
- **Reasoning:** Optimized for lightweight sentiment analysis with faster response times

**Code References:**
- [autohedge/main.py:91-99]() - Sentiment agent configuration

**Sources:** [autohedge/main.py:91-99](), [autohedge/main.py:161-169](), [autohedge/main.py:212-220](), [autohedge/main.py:264-272](), [autohedge/main.py:370-378]()

---

## Model Configuration Deep Dive

### Context Length Management

All agents in AutoHedge use a **16,000 token context window** (`context_length=16000`). This allows agents to process:

- Extensive market data from TickrAgent
- Multi-page trading theses from previous agents
- Comprehensive risk assessments
- Historical conversation context

This large context window is critical for maintaining coherence across the multi-agent pipeline, as each agent receives the accumulated context from previous agents in the chain.

### Single-Loop Execution

All agents use `max_loops=1`, meaning each agent performs a **single-pass analysis** without iterative refinement. This design choice:

- Reduces latency in the trading pipeline
- Ensures predictable execution time
- Relies on high-quality system prompts to guide first-pass accuracy
- Simplifies debugging and conversation tracking

### Verbose Logging

The `verbose=True` setting enables detailed logging of:

- LLM API calls and responses
- Token usage statistics
- Agent reasoning steps
- Error messages and stack traces

This is essential for debugging agent behavior and understanding decision-making processes.

**Sources:** [autohedge/main.py:161-169](), [autohedge/main.py:212-220](), [autohedge/main.py:264-272](), [autohedge/main.py:370-378]()

---

## Agent-Specific Configurations

### TradingDirector Agent

```mermaid
graph TB
    DirectorConfig["TradingDirector Configuration"]
    
    DirectorConfig -->|"agent_name"| Name["'Trading-Director'"]
    DirectorConfig -->|"system_prompt"| Prompt["DIRECTOR_PROMPT<br/>Thesis generation<br/>Market analysis<br/>Coordination"]
    DirectorConfig -->|"model_name"| Model["'groq/deepseek-r1-distill-llama-70b'"]
    DirectorConfig -->|"output_type"| Output["'str'"]
    DirectorConfig -->|"max_loops"| Loops["1"]
    DirectorConfig -->|"verbose"| Verbose["True"]
    DirectorConfig -->|"context_length"| Context["16000"]
```

The TradingDirector is instantiated within the `TradingDirector.__init__` method at [autohedge/main.py:264-272](). It uses the `DIRECTOR_PROMPT` defined at [autohedge/main.py:13-28](), which instructs the agent to conduct market analysis, develop trading theses, and coordinate with other agents.

### QuantAnalyst Agent

The QuantAnalyst uses the same model configuration but with `QUANT_PROMPT` [autohedge/main.py:32-45](), which focuses on:

- Technical indicator analysis
- Statistical pattern evaluation
- Risk metric calculation
- Trade success probability scoring

**Code Reference:** [autohedge/main.py:370-378]()

### RiskManager Agent

The RiskManager also uses Deepseek with `RISK_PROMPT` [autohedge/main.py:123-156](), specializing in:

- Position sizing evaluation
- Drawdown calculation
- Market risk factor assessment
- Correlation risk monitoring

**Code Reference:** [autohedge/main.py:161-169]()

### ExecutionAgent

The ExecutionAgent uses `EXECUTION_PROMPT` [autohedge/main.py:191-207]() to generate:

- Structured order parameters
- Precise entry/exit levels
- Order type determination
- Time constraint specifications

**Code Reference:** [autohedge/main.py:212-220]()

**Sources:** [autohedge/main.py:13-28](), [autohedge/main.py:32-45](), [autohedge/main.py:123-156](), [autohedge/main.py:191-207](), [autohedge/main.py:264-272](), [autohedge/main.py:370-378](), [autohedge/main.py:161-169](), [autohedge/main.py:212-220]()

---

## Conversation Management

The `Conversation` class from Swarms manages the entire communication history throughout a trading cycle.

### Conversation Initialization

```python
self.conversation = Conversation(time_enabled=True)
```

The conversation object is created in the `AutoHedge.__init__` method with `time_enabled=True`, which timestamps every message for audit trail purposes.

**Code Reference:** [autohedge/main.py:475]()

### Message Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant Conversation
    participant Director
    participant Quant
    participant Risk
    participant Execution
    
    User->>Conversation: "add(role='user', content=task)"
    Note over Conversation: Message timestamped
    
    Director->>Conversation: "add_message(role='Trading-Director')"
    Note over Conversation: Thesis + Market Data
    
    Quant->>Conversation: "add(role='Quant-Analyst')"
    Note over Conversation: Technical Analysis
    
    Risk->>Conversation: "add(role='Risk-Manager')"
    Note over Conversation: Risk Assessment
    
    Execution->>Conversation: "add(role='Execution-Agent')"
    Note over Conversation: Order Details
    
    Director->>Conversation: "add(role='Trading-Director')"
    Note over Conversation: Final Decision
    
    Conversation->>User: "return_messages_as_list()"
```

### Adding Messages to Conversation

Messages are added throughout the trading cycle using two methods:

1. **`add(role, content)`** - Standard message addition
   ```python
   self.conversation.add(role="user", content=f"Task: {task}")
   ```
   **Code Reference:** [autohedge/main.py:490]()

2. **`add_message(role, content)`** - Alternative method for specific agents
   ```python
   self.conversation.add_message(
       role=self.director.agent_name,
       content=f"Stock: {stock}\nMarket Data: {market_data}\nThesis: {thesis}"
   )
   ```
   **Code Reference:** [autohedge/main.py:501-504]()

### Conversation Output Formats

The `AutoHedge.run()` method supports three output formats based on the `output_type` parameter:

| Output Type | Method | Description | Code Reference |
|-------------|--------|-------------|----------------|
| `"list"` | `return_messages_as_list()` | Returns list of message dictionaries | [autohedge/main.py:572]() |
| `"dict"` | `return_messages_as_dictionary()` | Returns messages as nested dictionary | [autohedge/main.py:574-575]() |
| `"str"` | `return_history_as_string()` | Returns formatted string of conversation | [autohedge/main.py:577-578]() |

**Sources:** [autohedge/main.py:475](), [autohedge/main.py:490](), [autohedge/main.py:501-504](), [autohedge/main.py:519-521](), [autohedge/main.py:528-530](), [autohedge/main.py:538-540](), [autohedge/main.py:548-550](), [autohedge/main.py:571-578]()

---

## Agent Execution Pattern

### The `run()` Method

Every agent created with the Swarms `Agent` class exposes a `run()` method that accepts a prompt string and returns the agent's response.

```mermaid
graph LR
    Input["Prompt String"]
    AgentRun["agent.run(prompt)"]
    LLM["LLM API Call<br/>OpenAI or Groq"]
    Response["Response String"]
    
    Input --> AgentRun
    AgentRun --> LLM
    LLM --> Response
```

### Agent Execution Examples

**TradingDirector Thesis Generation:**
```python
thesis = self.director_agent.run(prompt)
```
**Code Reference:** [autohedge/main.py:313]()

**QuantAnalyst Analysis:**
```python
analysis = self.quant_agent.run(prompt)
```
**Code Reference:** [autohedge/main.py:412]()

**RiskManager Assessment:**
```python
assessment = self.risk_agent.run(prompt)
```
**Code Reference:** [autohedge/main.py:185]()

**ExecutionAgent Order Generation:**
```python
order = self.execution_agent.run(prompt)
```
**Code Reference:** [autohedge/main.py:238]()

**Sources:** [autohedge/main.py:185](), [autohedge/main.py:238](), [autohedge/main.py:313](), [autohedge/main.py:412]()

---

## Environment Configuration for AI Models

### Required Environment Variables

AutoHedge requires specific environment variables for LLM API authentication:

| Variable | Purpose | Required For |
|----------|---------|--------------|
| `OPENAI_API_KEY` | OpenAI API authentication | GPT-4o-mini (Sentiment Agent) |
| `GROQ_API_KEY` | Groq API authentication (implicit) | Deepseek models (all primary agents) |
| `WORKSPACE_DIR` | Agent workspace directory | Swarms framework file operations |

The `OPENAI_API_KEY` is explicitly mentioned in documentation at [README.md:46](), while Groq authentication is handled implicitly by the Swarms framework when using model identifiers prefixed with `groq/`.

**Sources:** [README.md:45-48](), [pyproject.toml:24-30]()

---

## Dependency Chain

### Package Dependencies

```mermaid
graph TB
    AutoHedge["autohedge package"]
    PyProject["pyproject.toml"]
    
    subgraph "Core Dependencies"
        Swarms["swarms<br/>Agent orchestration"]
        SwarmModels["swarm-models<br/>Model integrations"]
        Pydantic["pydantic<br/>Data validation"]
        Loguru["loguru<br/>Logging"]
        Tickr["tickr-agent<br/>Market data"]
    end
    
    subgraph "External APIs"
        OpenAI["OpenAI API"]
        Groq["Groq API"]
    end
    
    PyProject -.->|"defines"| Swarms
    PyProject -.->|"defines"| SwarmModels
    PyProject -.->|"defines"| Pydantic
    PyProject -.->|"defines"| Loguru
    PyProject -.->|"defines"| Tickr
    
    AutoHedge --> Swarms
    AutoHedge --> SwarmModels
    AutoHedge --> Pydantic
    AutoHedge --> Loguru
    AutoHedge --> Tickr
    
    Swarms --> OpenAI
    Swarms --> Groq
```

All dependencies are defined with flexible version constraints (`"*"`) in the `pyproject.toml` [pyproject.toml:24-30](), allowing pip/poetry to resolve the latest compatible versions automatically.

**Sources:** [pyproject.toml:24-30](), [autohedge/main.py:1-10]()

---

## Integration Points Summary

### Code-Level Integration Map

```mermaid
graph TB
    subgraph "autohedge/main.py Imports"
        Import1["from swarms import Agent, Conversation"]
    end
    
    subgraph "Agent Instances"
        DirectorAgent["self.director_agent<br/>Line 264"]
        QuantAgent["self.quant_agent<br/>Line 370"]
        RiskAgent["self.risk_agent<br/>Line 161"]
        ExecAgent["self.execution_agent<br/>Line 212"]
        SentimentAgent["sentiment_agent<br/>Line 91"]
    end
    
    subgraph "Conversation Instance"
        ConvInstance["self.conversation<br/>Line 475"]
    end
    
    subgraph "Execution Methods"
        Run1["director_agent.run()<br/>Line 313"]
        Run2["quant_agent.run()<br/>Line 412"]
        Run3["risk_agent.run()<br/>Line 185"]
        Run4["execution_agent.run()<br/>Line 238"]
    end
    
    subgraph "Conversation Methods"
        Add1["conversation.add()<br/>Line 490"]
        Add2["conversation.add_message()<br/>Line 501"]
        Return1["return_messages_as_list()<br/>Line 572"]
    end
    
    Import1 -.->|"enables"| DirectorAgent
    Import1 -.->|"enables"| QuantAgent
    Import1 -.->|"enables"| RiskAgent
    Import1 -.->|"enables"| ExecAgent
    Import1 -.->|"enables"| SentimentAgent
    Import1 -.->|"enables"| ConvInstance
    
    DirectorAgent --> Run1
    QuantAgent --> Run2
    RiskAgent --> Run3
    ExecAgent --> Run4
    
    ConvInstance --> Add1
    ConvInstance --> Add2
    ConvInstance --> Return1
```

This map shows the complete integration between AutoHedge and the Swarms framework, tracing from import statements through instance creation to actual execution methods used throughout the codebase.

**Sources:** [autohedge/main.py:8](), [autohedge/main.py:91-99](), [autohedge/main.py:161-169](), [autohedge/main.py:212-220](), [autohedge/main.py:264-272](), [autohedge/main.py:370-378](), [autohedge/main.py:475]()

---

# Page: Logging and Monitoring

# Logging and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [autohedge/main.py](autohedge/main.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



## Purpose and Scope

This document covers the logging and monitoring infrastructure in AutoHedge. The system implements a dual-logging strategy: local file-based logging via Loguru for debugging and auditing, and centralized agent data logging via the Swarms World API for production monitoring. For information about agent interactions and the conversation flow that gets logged, see [Trading Cycle Flow](#3.2). For API-specific monitoring features, see [REST API Server](#4.2).

---

## Overview

AutoHedge employs multiple logging layers to ensure comprehensive observability:

| Logging Layer | Technology | Purpose | Storage |
|--------------|------------|---------|---------|
| Local Debug Logging | Loguru | Development, debugging, audit trails | Local filesystem |
| Agent Conversation Logging | Swarms Conversation | Agent interaction history | In-memory + Swarms API |
| Performance Metrics | Custom Context Manager | API execution time tracking | Structured JSON logs |
| Trade Activity Logging | Swarms World API | Production monitoring, analytics | Remote API |

**Logging Architecture Overview**

```mermaid
graph TB
    subgraph "AutoHedge Core System"
        AH[AutoHedge Class<br/>main.py]
        Director["TradingDirector<br/>line 242-354"]
        Quant["QuantAnalyst<br/>line 356-420"]
        Risk["RiskManager<br/>line 159-188"]
        Exec["ExecutionAgent<br/>line 210-240"]
    end
    
    subgraph "Logging Mechanisms"
        Loguru["Loguru Logger<br/>logger.info/error"]
        Conv["Conversation Object<br/>line 475"]
        PerfLog["Performance Context Manager<br/>api.py:150-165"]
    end
    
    subgraph "Storage Destinations"
        LocalFiles["Local Log Files<br/>trading_system_*.log<br/>500MB rotation"]
        Memory["In-Memory Conversation<br/>return_messages_as_list()"]
        SwarmsAPI["Swarms World API<br/>https://swarms.world/api"]
    end
    
    AH --> Loguru
    Director --> Loguru
    Quant --> Loguru
    Risk --> Loguru
    Exec --> Loguru
    
    AH --> Conv
    Director --> Conv
    Quant --> Conv
    Risk --> Conv
    Exec --> Conv
    
    Loguru --> LocalFiles
    Conv --> Memory
    Conv --> SwarmsAPI
    PerfLog --> LocalFiles
    
    style AH fill:#fff,stroke:#333,stroke-width:3px
    style Loguru fill:#fff,stroke:#333,stroke-width:2px
    style Conv fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [autohedge/main.py:1-583](), [api/api.py:1-476]()

---

## Local File Logging with Loguru

AutoHedge uses the **Loguru** library for structured local logging. The logger is imported and configured at the module level in both the core system and API server.

### Core System Logging

In the main trading system, Loguru logs critical events including:

- Agent initialization (lines 263, 369)
- Trading cycle start/completion (line 489)
- Stock processing (line 494)
- Thesis generation (line 291)
- Analysis execution (line 391)
- Errors and exceptions (lines 318, 581)

**Key Logging Points in main.py:**

```mermaid
graph LR
    Init["AutoHedge.__init__<br/>line 463"]
    Run["run() method<br/>line 489"]
    GenThesis["generate_thesis()<br/>line 291"]
    Analyze["analyze()<br/>line 391"]
    Error["Exception handlers<br/>line 318, 581"]
    
    Init -->|"logger.info('Initializing...')"| LogFile
    Run -->|"logger.info('Starting cycle')"| LogFile
    GenThesis -->|"logger.info('Generating thesis')"| LogFile
    Analyze -->|"logger.info('Performing analysis')"| LogFile
    Error -->|"logger.error('Error...')"| LogFile
    
    LogFile["Log File Output"]
    
    style LogFile fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [autohedge/main.py:6](), [autohedge/main.py:263](), [autohedge/main.py:291](), [autohedge/main.py:369](), [autohedge/main.py:391](), [autohedge/main.py:463](), [autohedge/main.py:489]()

### API Server Logging Configuration

The API server configures Loguru with rotation and retention policies:

[api/api.py:119-127]()

**Configuration Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `rotation` | "500 MB" | Create new log file when current reaches 500MB |
| `retention` | "10 days" | Keep log files for 10 days before deletion |
| `level` | "INFO" | Log INFO level and above messages |
| `format` | Custom with timestamp, level, module, function, line | Structured log format for easy parsing |
| `backtrace` | True | Include variable values in exceptions |
| `diagnose` | True | Detailed exception diagnosis |

The log format includes:
- Timestamp: `{time:YYYY-MM-DD at HH:mm:ss}`
- Log level: `{level}`
- Source location: `{module}:{function}:{line}`
- Message: `{message}`

**Example Log Output:**

```
2024-01-15 at 14:23:45 | INFO | main:__init__:463 | Initializing Automated Trading System
2024-01-15 at 14:23:46 | INFO | main:generate_thesis:291 | Generating thesis for NVDA
2024-01-15 at 14:24:12 | INFO | main:analyze:391 | Performing quant analysis for NVDA
```

Sources: [api/api.py:119-127]()

---

## Agent Conversation Logging

The `Conversation` class from the Swarms framework tracks all agent interactions throughout the trading cycle. This creates an auditable history of the decision-making process.

### Conversation Object Initialization

The conversation object is initialized in the `AutoHedge` constructor with time-enabled tracking:

[autohedge/main.py:475]()

### Message Flow During Trading Cycle

During execution, each agent's output is logged to the conversation:

**Conversation Logging Sequence:**

```mermaid
sequenceDiagram
    participant User
    participant AH as "AutoHedge.run()"
    participant Conv as "Conversation Object"
    participant D as "Director"
    participant Q as "Quant"
    participant R as "Risk"
    participant E as "Execution"
    
    User->>AH: "run(task='Analyze NVDA...')"
    AH->>Conv: "add(role='user', content=task)<br/>line 490"
    
    AH->>D: "generate_thesis()"
    D-->>AH: "thesis + market_data"
    AH->>Conv: "add_message(role=director, content=thesis)<br/>lines 501-504"
    
    AH->>Q: "analyze()"
    Q-->>AH: "analysis"
    AH->>Conv: "add(role=quant, content=analysis)<br/>lines 519-521"
    
    AH->>R: "assess_risk()"
    R-->>AH: "risk_assessment"
    AH->>Conv: "add(role=risk, content=assessment)<br/>lines 528-530"
    
    AH->>E: "generate_order()"
    E-->>AH: "order"
    AH->>Conv: "add(role=execution, content=order)<br/>lines 537-539"
    
    AH->>D: "make_decision()"
    D-->>AH: "decision"
    AH->>Conv: "add(role=director, content=decision)<br/>lines 548-550"
    
    AH-->>User: "conversation.return_messages_as_list()<br/>line 572"
```

Sources: [autohedge/main.py:475](), [autohedge/main.py:490](), [autohedge/main.py:501-504](), [autohedge/main.py:519-521](), [autohedge/main.py:528-530](), [autohedge/main.py:537-539](), [autohedge/main.py:548-550]()

### Output Format Options

The conversation can be returned in multiple formats based on the `output_type` parameter:

[autohedge/main.py:571-578]()

| Output Type | Return Method | Use Case |
|-------------|---------------|----------|
| `"list"` | `return_messages_as_list()` | Default, structured message history |
| `"dict"` | `return_messages_as_dictionary()` | Key-value format for processing |
| `"str"` | `return_history_as_string()` | Human-readable text format |

**Example List Output Structure:**

```python
[
    {
        "role": "user",
        "content": "Analyze NVDA for $500k allocation",
        "timestamp": "2024-01-15T14:23:45Z"
    },
    {
        "role": "Trading-Director",
        "content": "Stock: NVDA\nMarket Data: {...}\nThesis: {...}",
        "timestamp": "2024-01-15T14:24:12Z"
    },
    # ... additional agent messages
]
```

Sources: [autohedge/main.py:571-578]()

---

## Swarms World API Integration

For production deployments, AutoHedge logs agent activity to the **Swarms World API** for centralized monitoring and analytics.

### API Logging Function

The `log_agent_data()` function sends structured data to the Swarms API:

[api/api.py:24-52]()

**API Configuration:**

| Property | Value |
|----------|-------|
| Endpoint | `https://swarms.world/api/get-agents/log-agents` |
| Method | POST |
| Content-Type | `application/json` |
| Authentication | Bearer token in Authorization header |
| Timeout | 10 seconds |

### Trade Data Logging Flow

When trades are executed via the API, comprehensive data is logged:

[api/api.py:294-302]()

**Logged Data Structure:**

```mermaid
graph TB
    Trade["Trade Execution<br/>api.py:258-310"]
    
    LogData["Log Data Dictionary"]
    
    Trade --> LogData
    
    LogData --> TradeID["trade_id:<br/>UUID"]
    LogData --> UserID["user_id:<br/>User identifier"]
    LogData --> Task["task:<br/>TradingTask.dict()"]
    LogData --> Result["result:<br/>Trading output"]
    LogData --> Metrics["performance_metrics:<br/>Calculated metrics"]
    
    LogData --> SwarmsFunc["_log_to_swarms()<br/>line 294"]
    SwarmsFunc --> LogAgent["log_agent_data()<br/>line 448"]
    LogAgent --> API["Swarms World API"]
    
    style Trade fill:#fff,stroke:#333,stroke-width:2px
    style API fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [api/api.py:24-52](), [api/api.py:294-302](), [api/api.py:445-453]()

### Error Handling and Retry Logic

The logging system includes error handling to prevent logging failures from disrupting trading operations:

[api/api.py:445-458]()

When logging to Swarms fails:
1. The error is logged locally via Loguru
2. The failed log data is stored for potential retry via `_store_failed_log()`
3. Trading operations continue uninterrupted

**Error Handling Flow:**

```mermaid
graph TD
    Start["_log_to_swarms(data_dict)"]
    TryLog["Try: log_agent_data()"]
    Success["logger.info('Successfully logged')"]
    Catch["Catch Exception"]
    LogError["logger.error('Failed to log')"]
    Store["_store_failed_log(data_dict)"]
    
    Start --> TryLog
    TryLog -->|Success| Success
    TryLog -->|Exception| Catch
    Catch --> LogError
    LogError --> Store
    
    style Start fill:#fff,stroke:#333,stroke-width:2px
    style Catch fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [api/api.py:445-458]()

---

## Performance Monitoring

The API server includes a performance monitoring system that tracks execution time for all operations.

### Execution Time Context Manager

The `_log_execution_time()` context manager measures operation duration:

[api/api.py:150-165]()

**Usage Example in API Routes:**

```python
# From create_user endpoint
with self._log_execution_time("create_user"):
    # ... user creation logic ...

# From create_trade endpoint  
with self._log_execution_time("create_trade", current_user.id):
    # ... trade execution logic ...
```

**Tracked Operations:**

| Operation | Location | Metrics Captured |
|-----------|----------|-----------------|
| `create_user` | [api/api.py:205]() | Execution time, timestamp |
| `update_user` | [api/api.py:234]() | Execution time, user_id, timestamp |
| `create_trade` | [api/api.py:254]() | Execution time, user_id, timestamp |
| `list_trades` | [api/api.py:319]() | Execution time, user_id, timestamp |
| `get_historical_analytics` | [api/api.py:389]() | Execution time, user_id, timestamp |

### Performance Data Structure

The context manager creates structured performance metrics:

```python
{
    "operation": str,          # e.g., "create_trade"
    "execution_time": float,   # Duration in seconds
    "user_id": str,           # Optional user identifier
    "timestamp": datetime      # UTC timestamp
}
```

Sources: [api/api.py:150-165]()

---

## Logging in Different Components

### TradingDirector Logging

The Director agent logs initialization and thesis generation:

```mermaid
graph LR
    Init["__init__()<br/>line 256"]
    GenThesis["generate_thesis()<br/>line 276"]
    Error["Exception Handler<br/>line 316"]
    
    Init -->|"logger.info('Initializing')"| Log1
    GenThesis -->|"logger.info('Generating thesis for {stock}')"| Log2
    Error -->|"logger.error('Error generating thesis')"| Log3
    
    Log1["Log: Initialization"]
    Log2["Log: Thesis Generation"]
    Log3["Log: Errors"]
    
    style Log1 fill:#fff,stroke:#333
    style Log2 fill:#fff,stroke:#333
    style Log3 fill:#fff,stroke:#333
```

Sources: [autohedge/main.py:263](), [autohedge/main.py:291](), [autohedge/main.py:316-320]()

### QuantAnalyst Logging

The Quant agent logs initialization and analysis execution:

[autohedge/main.py:369](), [autohedge/main.py:391](), [autohedge/main.py:416-419]()

### API User Activity Logging

User-related events are logged throughout the API:

| Event | Location | Log Level | Example Message |
|-------|----------|-----------|-----------------|
| User Creation | [api/api.py:219]() | INFO | "New user created: {username}" |
| Invalid API Key | [api/api.py:173]() | WARNING | "Invalid API key attempt: {key[:8]}..." |
| User Update | [api/api.py:244]() | INFO | "User updated: {user_id}" |
| Trade Creation Success | Implicit | INFO | Logged via performance metrics |
| Trade Deletion | [api/api.py:378]() | INFO | "Trade deleted: {trade_id}" |

Sources: [api/api.py:172-175](), [api/api.py:219](), [api/api.py:244](), [api/api.py:378]()

---

## Configuration and Best Practices

### Environment Variables

No specific environment variables are required for logging configuration. The system uses default settings that can be customized in code.

### Log Rotation and Retention

**Default Settings:**

- **Core System**: No automatic rotation configured in main.py
- **API Server**: 500MB rotation with 10-day retention

To customize log rotation, modify the Loguru configuration:

```python
logger.add(
    "custom_log_{time}.log",
    rotation="100 MB",      # Rotate at 100MB
    retention="30 days",    # Keep for 30 days
    level="DEBUG",          # Log debug messages
    compression="zip"       # Compress old logs
)
```

### Performance Considerations

**Logging Overhead:**

| Component | Impact | Mitigation |
|-----------|--------|------------|
| Loguru file writes | Minimal, asynchronous | Buffered I/O |
| Conversation storage | In-memory, grows with messages | Cleared per trading cycle |
| Swarms API calls | Network latency | Async logging, error tolerance |
| Performance tracking | Negligible | Context manager overhead |

**Recommendations:**

1. **Development**: Use `DEBUG` level for detailed troubleshooting
2. **Production**: Use `INFO` level to reduce log volume
3. **High-frequency trading**: Consider disabling Swarms API logging
4. **Long-running sessions**: Implement log cleanup strategies

### Monitoring Log Files

Log files are stored in:
- Core system: Current working directory (default) or `WORKSPACE_DIR`
- API server: `logs/autohedge_{time}.log`

**Monitoring Commands:**

```bash
# Tail live logs
tail -f logs/autohedge_*.log

# Search for errors
grep "ERROR" logs/autohedge_*.log

# Filter by agent
grep "Trading-Director" logs/autohedge_*.log

# View latest log file
ls -t logs/autohedge_*.log | head -1 | xargs tail -f
```

Sources: [api/api.py:119-127]()

---

## Complete Logging Pipeline

**End-to-End Logging Flow:**

```mermaid
graph TB
    subgraph "Trading Execution"
        User["User Request"]
        Execute["AutoHedge.run()"]
    end
    
    subgraph "Logging Layers"
        Loguru1["Loguru:<br/>logger.info('Starting cycle')"]
        Conv1["Conversation:<br/>add(role='user')"]
        
        AgentLogs["Agent Executions:<br/>Director, Quant, Risk, Exec"]
        
        Loguru2["Loguru:<br/>logger.info() per agent"]
        Conv2["Conversation:<br/>add() per agent output"]
        
        FinalLog["Loguru:<br/>logger.info('Completed')"]
        ConvReturn["Conversation:<br/>return_messages_as_list()"]
    end
    
    subgraph "Storage & Monitoring"
        LocalFile["Local Log Files:<br/>trading_system_*.log"]
        Memory["In-Memory:<br/>Conversation object"]
        SwarmsAPI["Swarms World API:<br/>Agent data logging"]
    end
    
    User --> Execute
    Execute --> Loguru1
    Execute --> Conv1
    
    Loguru1 --> LocalFile
    Conv1 --> Memory
    
    Execute --> AgentLogs
    AgentLogs --> Loguru2
    AgentLogs --> Conv2
    
    Loguru2 --> LocalFile
    Conv2 --> Memory
    Conv2 --> SwarmsAPI
    
    Execute --> FinalLog
    Execute --> ConvReturn
    
    FinalLog --> LocalFile
    ConvReturn --> Memory
    
    style Execute fill:#fff,stroke:#333,stroke-width:3px
    style LocalFile fill:#fff,stroke:#333,stroke-width:2px
    style Memory fill:#fff,stroke:#333,stroke-width:2px
    style SwarmsAPI fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [autohedge/main.py:477-582](), [api/api.py:24-52](), [api/api.py:119-127]()

---

# Page: Brokerage Integration Tools

# Brokerage Integration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autohedge/tools/__init__.py](autohedge/tools/__init__.py)
- [autohedge/tools/e_trade_wrapper.py](autohedge/tools/e_trade_wrapper.py)
- [autohedge/tools/td_ameritrade.py](autohedge/tools/td_ameritrade.py)

</details>



## Purpose and Scope

This document provides an overview of the brokerage API client wrappers available in the AutoHedge system. These tools provide connectivity to real brokerage platforms for eventual order execution. Currently, these clients are standalone utilities not yet integrated into the main AutoHedge trading pipeline. They represent the planned execution layer that will enable the system to place actual trades based on agent-generated orders.

The three brokerage integrations are:
- **TD Ameritrade** - documented in [TD Ameritrade Client](#6.1)
- **E*TRADE** - documented in [E*TRADE Client](#6.2)  
- **TradeStation** - documented in [TradeStation Integration](#6.3)

For information about the core trading system that generates orders, see [Core Trading System](#3). For API-level access to AutoHedge, see [REST API Server](#4.2).

## Integration Status

The brokerage tools are currently in an **experimental state**. They are functional standalone clients but not yet connected to the main `AutoHedge` class execution flow. The system currently outputs order recommendations as JSON structures without actual execution.

```mermaid
graph TB
    subgraph "Current State"
        AutoHedge["AutoHedge Class<br/>(main.py)"]
        Output["AutoHedgeOutput<br/>(JSON order structure)"]
        AutoHedge --> Output
    end
    
    subgraph "Brokerage Tools - Standalone"
        TDA["TDAmeritradeClient<br/>(td_ameritrade.py)"]
        ETrade["ETradeClient<br/>(e_trade_wrapper.py)"]
        TS["TradeStation Functions<br/>(trade_station.py)"]
    end
    
    subgraph "Future Integration"
        Executor["Execution Layer<br/>(planned)"]
        Output -.->|"will feed into"| Executor
        Executor -.->|"will call"| TDA
        Executor -.->|"will call"| ETrade
        Executor -.->|"will call"| TS
    end
    
    style AutoHedge fill:#f9f9f9
    style Output fill:#f9f9f9
    style TDA fill:#e8e8e8
    style ETrade fill:#e8e8e8
    style TS fill:#e8e8e8
    style Executor fill:#fff
```

**Sources:** [README.md:1-509](), Diagram 1 and Diagram 4 from system overview

## Architecture and Location

All brokerage integration code resides in the `autohedge/tools/` directory:

| File | Class/Functions | Purpose |
|------|----------------|---------|
| `td_ameritrade.py` | `TDAmeritradeClient` | TD Ameritrade API wrapper with OAuth 2.0 |
| `e_trade_wrapper.py` | `ETradeClient` | E*TRADE API wrapper with OAuth 1.0a |
| `trade_station.py` | `confirm_order()` | TradeStation order confirmation |
| `__init__.py` | (empty) | Package marker |

**Sources:** [autohedge/tools/__init__.py:1-1](), [autohedge/tools/td_ameritrade.py:1-209](), [autohedge/tools/e_trade_wrapper.py:1-174]()

## Authentication Methods

Each brokerage uses a different authentication scheme, requiring distinct configuration:

```mermaid
flowchart LR
    subgraph TDAAuth["TD Ameritrade Authentication"]
        TDAEnv["Environment Variables:<br/>TD_API_KEY<br/>TD_ACCESS_TOKEN"]
        TDAClient["TDAmeritradeClient"]
        TDASession["requests.Session<br/>with Bearer token"]
        
        TDAEnv --> TDAClient
        TDAClient --> TDASession
    end
    
    subgraph ETradeAuth["E*TRADE Authentication"]
        ETradeEnv["Environment Variables:<br/>ETRADE_CONSUMER_KEY<br/>ETRADE_CONSUMER_SECRET<br/>ETRADE_OAUTH_TOKEN<br/>ETRADE_OAUTH_TOKEN_SECRET"]
        ETradeClient["ETradeClient"]
        OAuth1["OAuth1Session<br/>from requests_oauthlib"]
        
        ETradeEnv --> ETradeClient
        ETradeClient --> OAuth1
    end
    
    subgraph TSAuth["TradeStation Authentication"]
        TSToken["Bearer token<br/>(passed to function)"]
        TSFunc["confirm_order()"]
        TSToken --> TSFunc
    end
```

**Authentication Details:**

| Brokerage | Method | Required Credentials | Session Type |
|-----------|--------|---------------------|--------------|
| TD Ameritrade | OAuth 2.0 Bearer | `TD_API_KEY`, `TD_ACCESS_TOKEN` | `requests.Session` |
| E*TRADE | OAuth 1.0a | `ETRADE_CONSUMER_KEY`, `ETRADE_CONSUMER_SECRET`, `ETRADE_OAUTH_TOKEN`, `ETRADE_OAUTH_TOKEN_SECRET` | `OAuth1Session` |
| TradeStation | Bearer token | Token passed as parameter | Direct function call |

**Sources:** [autohedge/tools/td_ameritrade.py:34-52](), [autohedge/tools/e_trade_wrapper.py:24-50](), Diagram 4 from system overview

## Common Client Functionality

All brokerage clients implement similar core capabilities, though with different implementations:

```mermaid
classDiagram
    class TDAmeritradeClient {
        +String api_key
        +String access_token
        +String account_id
        +Session session
        +place_order(order_payload)
        +get_account_info()
        +build_order(symbol, quantity, action, price)
        -_make_request(method, endpoint, kwargs)
    }
    
    class ETradeClient {
        +String consumer_key
        +String consumer_secret
        +String oauth_token
        +String oauth_token_secret
        +String account_id
        +OAuth1Session oauth_session
        +place_order(account_id, symbol, quantity, action, price)
        +get_account_info()
        +logout()
    }
    
    class BrokerageCapabilities {
        <<interface>>
        +place_order()
        +get_account_info()
    }
    
    BrokerageCapabilities <|.. TDAmeritradeClient
    BrokerageCapabilities <|.. ETradeClient
```

**Core Operations:**

1. **Order Placement** - All clients support market and limit orders
2. **Account Information** - Retrieve balances and positions
3. **Order Construction** - Build properly formatted order payloads

**Sources:** [autohedge/tools/td_ameritrade.py:93-174](), [autohedge/tools/e_trade_wrapper.py:53-127]()

## Order Payload Structure

Each brokerage requires a different order payload format:

### TD Ameritrade Order Structure

The `build_order()` method at [autohedge/tools/td_ameritrade.py:131-174]() constructs:

```python
{
    "orderType": "LIMIT" | "MARKET",
    "session": "NORMAL",
    "duration": "DAY",
    "orderStrategyType": "SINGLE",
    "orderLegCollection": [
        {
            "instruction": "BUY" | "SELL",
            "quantity": int,
            "instrument": {
                "symbol": str,
                "assetType": "EQUITY"
            }
        }
    ],
    "price": float  # Optional, for limit orders
}
```

### E*TRADE Order Structure

The `place_order()` method at [autohedge/tools/e_trade_wrapper.py:53-104]() constructs:

```python
{
    "orderType": "LIMIT" | "MARKET",
    "clientOrderId": str,
    "orderAction": "BUY" | "SELL",
    "instrument": [
        {
            "symbol": str,
            "quantity": int,
            "orderAction": "BUY" | "SELL"
        }
    ],
    "priceType": "LIMIT" | "MARKET",
    "limitPrice": float,  # Optional
    "marketSession": "REGULAR",
    "orderTerm": "GOOD_FOR_DAY"
}
```

**Sources:** [autohedge/tools/td_ameritrade.py:131-174](), [autohedge/tools/e_trade_wrapper.py:53-104]()

## Request Flow and Error Handling

### TD Ameritrade Request Flow

```mermaid
sequenceDiagram
    participant Client as "TDAmeritradeClient"
    participant Retry as "tenacity<br/>retry decorator"
    participant Session as "requests.Session"
    participant API as "TD Ameritrade API"
    
    Client->>Retry: "_make_request(method, endpoint)"
    Retry->>Session: "request(method, url)"
    Session->>API: "HTTP Request<br/>(Bearer token in header)"
    
    alt Success
        API-->>Session: "200 OK"
        Session-->>Retry: "Response"
        Retry-->>Client: "Response"
    else HTTP Error
        API-->>Session: "4xx/5xx Error"
        Session-->>Retry: "HTTPError"
        Retry->>Retry: "Wait exponential backoff"
        Retry->>Session: "Retry (up to 3 attempts)"
    else Request Exception
        Session-->>Retry: "RequestException"
        Retry->>Retry: "Wait exponential backoff"
        Retry->>Session: "Retry"
    end
```

The `_make_request()` method at [autohedge/tools/td_ameritrade.py:58-91]() implements retry logic using the `tenacity` library:

- **Retry Strategy:** Up to 3 attempts with exponential backoff
- **Backoff Parameters:** Multiplier=1, min=2s, max=10s
- **Error Types:** Handles `HTTPError` and `RequestException`

**Sources:** [autohedge/tools/td_ameritrade.py:58-91]()

### E*TRADE Request Flow

The E*TRADE client at [autohedge/tools/e_trade_wrapper.py:53-127]() uses simpler error handling without automatic retries. Each method catches exceptions and logs errors using `loguru`.

**Sources:** [autohedge/tools/e_trade_wrapper.py:53-127]()

## Logging and Monitoring

All brokerage clients use the `loguru` library for structured logging:

| Event Type | Log Level | Location |
|------------|-----------|----------|
| Client initialization | `SUCCESS` | [td_ameritrade.py:54-56](), [e_trade_wrapper.py:51]() |
| Request start | `INFO` | [td_ameritrade.py:78-80]() |
| Order placement | `SUCCESS` | [td_ameritrade.py:110](), [e_trade_wrapper.py:100]() |
| Account info fetch | `SUCCESS` | [td_ameritrade.py:128](), [e_trade_wrapper.py:122]() |
| HTTP errors | `ERROR` | [td_ameritrade.py:85-87]() |
| Request errors | `ERROR` | [td_ameritrade.py:90]() |
| Generic failures | `ERROR` | [e_trade_wrapper.py:103](), [e_trade_wrapper.py:126]() |

**Example log output:**
```
2024-01-15 at 10:30:45 | SUCCESS | TD Ameritrade Client initialized successfully.
2024-01-15 at 10:30:46 | INFO | Making POST request to https://api.tdameritrade.com/v1/accounts/123/orders
2024-01-15 at 10:30:47 | SUCCESS | Order placed successfully.
```

**Sources:** [autohedge/tools/td_ameritrade.py:54-56](), [autohedge/tools/td_ameritrade.py:78-80](), [autohedge/tools/e_trade_wrapper.py:51]()

## API Base URLs

Each client connects to a different API endpoint:

| Brokerage | Base URL | Defined At |
|-----------|----------|------------|
| TD Ameritrade | `https://api.tdameritrade.com/v1` | [td_ameritrade.py:19]() |
| E*TRADE | `https://api.etrade.com/v1` | [e_trade_wrapper.py:18]() |
| TradeStation | (varies by function) | (not centralized) |

**Sources:** [autohedge/tools/td_ameritrade.py:19](), [autohedge/tools/e_trade_wrapper.py:18]()

## Integration with AutoHedge Output

The `AutoHedgeOutput` model from the core system generates order structures that will eventually feed into these brokerage clients:

```mermaid
graph LR
    subgraph "AutoHedge Core Output"
        ExecutionAgent["ExecutionAgent<br/>(main.py)"]
        OrderDict["order: Dict<br/>(in AutoHedgeOutput)"]
        ExecutionAgent --> OrderDict
    end
    
    subgraph "Future Execution Layer"
        Mapper["Order Mapper<br/>(planned)"]
        OrderDict -.->|"will map to"| Mapper
    end
    
    subgraph "Brokerage Clients"
        TDABuild["TDAmeritradeClient<br/>.build_order()"]
        ETradeBuild["ETradeClient<br/>.place_order()"]
        
        Mapper -.->|"will call"| TDABuild
        Mapper -.->|"will call"| ETradeBuild
    end
    
    subgraph "Broker APIs"
        TDAAPI["TD Ameritrade API"]
        ETradeAPI["E*TRADE API"]
        
        TDABuild -.-> TDAAPI
        ETradeBuild -.-> ETradeAPI
    end
```

The order dictionary in `AutoHedgeOutput` contains fields like `symbol`, `action`, `quantity`, and `price` that correspond to parameters in the brokerage client methods.

**Sources:** [README.md:109-120](), [autohedge/tools/td_ameritrade.py:131-149](), [autohedge/tools/e_trade_wrapper.py:53-90]()

## Usage Examples

### TD Ameritrade Client Initialization

From [autohedge/tools/td_ameritrade.py:178-209]():

```python
from autohedge.tools.td_ameritrade import TDAmeritradeClient

# Initialize with environment variables
client = TDAmeritradeClient(accound_id="your_account_id")

# Build and place order
buy_order = client.build_order(
    symbol="AAPL",
    quantity=10,
    action="BUY",
    price=150.00
)
response = client.place_order(order_payload=buy_order)

# Get account information
account_info = client.get_account_info()
```

### E*TRADE Client Initialization

From [autohedge/tools/e_trade_wrapper.py:142-146]():

```python
from autohedge.tools.e_trade_wrapper import ETradeClient

# Initialize with environment variables
client = ETradeClient(
    account_id=os.getenv("ETRADE_ACCOUNT_ID"),
    production_url="https://api.etrade.com/v1"
)

# Get account info
account_info = client.get_account_info()
```

**Sources:** [autohedge/tools/td_ameritrade.py:178-209](), [autohedge/tools/e_trade_wrapper.py:142-146]()

## Environment Configuration

Required environment variables for each client:

### TD Ameritrade
```bash
TD_API_KEY=your_api_key
TD_ACCESS_TOKEN=your_oauth_token
```

### E*TRADE
```bash
ETRADE_CONSUMER_KEY=your_consumer_key
ETRADE_CONSUMER_SECRET=your_consumer_secret
ETRADE_OAUTH_TOKEN=your_oauth_token
ETRADE_OAUTH_TOKEN_SECRET=your_oauth_token_secret
ETRADE_ACCOUNT_ID=your_account_id
```

All clients use `dotenv` to load these from a `.env` file at [autohedge/tools/td_ameritrade.py:11]() and [autohedge/tools/e_trade_wrapper.py:8]().

**Sources:** [autohedge/tools/td_ameritrade.py:8-11](), [autohedge/tools/e_trade_wrapper.py:4-8](), [autohedge/tools/td_ameritrade.py:34-44](), [autohedge/tools/e_trade_wrapper.py:24-43]()

## Limitations and Future Work

**Current Limitations:**

1. **No Integration:** Clients are not connected to the main `AutoHedge` workflow
2. **Manual Execution:** Orders must be placed by directly calling client methods
3. **No Order Management:** No tracking of order status after placement
4. **Limited Testing:** Clients include example usage but no comprehensive test suite
5. **No Unified Interface:** Each client has slightly different method signatures

**Planned Enhancements:**

1. **Execution Layer:** A unified execution adapter that translates `AutoHedgeOutput` orders to brokerage-specific formats
2. **Order Tracking:** Database or file-based tracking of order status
3. **Position Management:** Integration with account positions to prevent over-allocation
4. **Multi-Broker Support:** Ability to route orders to different brokers based on strategy
5. **Paper Trading:** Simulated execution mode for testing

**Sources:** Diagram 5 from system overview, [README.md:1-509]()

## Related Documentation

For detailed information about specific brokerage clients:
- [TD Ameritrade Client](#6.1) - Complete API reference for TD Ameritrade integration
- [E*TRADE Client](#6.2) - Complete API reference for E*TRADE integration
- [TradeStation Integration](#6.3) - TradeStation order confirmation workflow

For information about the order generation process:
- [Execution Agent](#3.6) - Agent that generates order recommendations
- [Data Models and Output Format](#3.7) - Structure of the order dictionary in `AutoHedgeOutput`

---

# Page: TD Ameritrade Client

# TD Ameritrade Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autohedge/tools/__init__.py](autohedge/tools/__init__.py)
- [autohedge/tools/e_trade_wrapper.py](autohedge/tools/e_trade_wrapper.py)
- [autohedge/tools/td_ameritrade.py](autohedge/tools/td_ameritrade.py)

</details>



## Purpose and Scope

This document describes the `TDAmeritradeClient` class, a standalone API client wrapper for interacting with TD Ameritrade's trading platform. The client provides methods for placing orders, retrieving account information, and managing equity trades through TD Ameritrade's REST API.

This client is part of the **Brokerage Integration Tools** suite but is **not yet integrated** into the main AutoHedge trading pipeline. For information about the core multi-agent trading system, see [Core Trading System](#3). For other brokerage integrations, see [E*TRADE Client](#6.2) and [TradeStation Integration](#6.3).

**Current Status**: The client is production-ready but operates as a standalone tool. Future development will integrate it with the ExecutionAgent to enable live order execution based on AI-generated trading decisions.

## Class Architecture

### TDAmeritradeClient Overview

```mermaid
classDiagram
    class TDAmeritradeClient {
        +str BASE_URL
        -str api_key
        -str access_token
        -str accound_id
        -Session session
        
        +__init__(api_key, access_token, accound_id)
        +place_order(order_payload) Dict
        +get_account_info() Dict
        +build_order(symbol, quantity, action, price) Dict
        -_make_request(method, endpoint, kwargs) Response
    }
    
    class Session {
        <<requests.Session>>
        +headers
        +request()
    }
    
    class Response {
        <<requests.Response>>
        +json()
        +raise_for_status()
    }
    
    class Environment {
        <<dotenv>>
        TD_API_KEY
        TD_ACCESS_TOKEN
        TD_ACCOUNT_ID
    }
    
    TDAmeritradeClient --> Session
    TDAmeritradeClient ..> Response
    TDAmeritradeClient ..> Environment
```

**Diagram: TDAmeritradeClient class structure and dependencies**

The `TDAmeritradeClient` class encapsulates all interactions with the TD Ameritrade API. It maintains a persistent `requests.Session` object with pre-configured authentication headers and provides high-level methods for common trading operations.

**Sources**: [autohedge/tools/td_ameritrade.py:14-174]()

## Authentication

### OAuth 2.0 Bearer Token Authentication

TD Ameritrade uses OAuth 2.0 authentication with Bearer tokens. The client requires two credentials:

| Credential | Environment Variable | Purpose |
|------------|---------------------|---------|
| API Key | `TD_API_KEY` | Application identifier |
| Access Token | `TD_ACCESS_TOKEN` | User authorization token |

```mermaid
sequenceDiagram
    participant User
    participant TDAmeritradeClient
    participant Environment
    participant TDAmeritradeAPI
    
    User->>TDAmeritradeClient: __init__(api_key, access_token, account_id)
    TDAmeritradeClient->>Environment: Load TD_API_KEY
    TDAmeritradeClient->>Environment: Load TD_ACCESS_TOKEN
    
    alt Credentials Missing
        TDAmeritradeClient-->>User: Raise EnvironmentError
    end
    
    TDAmeritradeClient->>TDAmeritradeClient: Create Session
    TDAmeritradeClient->>TDAmeritradeClient: Set Authorization: Bearer {token}
    TDAmeritradeClient->>TDAmeritradeClient: Set Content-Type: application/json
    
    Note over TDAmeritradeClient: Client ready for API calls
    
    User->>TDAmeritradeClient: place_order(order_payload)
    TDAmeritradeClient->>TDAmeritradeAPI: POST /accounts/{id}/orders<br/>Authorization: Bearer {token}
    TDAmeritradeAPI-->>TDAmeritradeClient: 200 OK
    TDAmeritradeClient-->>User: Order response
```

**Diagram: OAuth 2.0 authentication flow in TDAmeritradeClient**

The authentication token is set once during initialization and reused for all subsequent requests via the `session.headers` configuration at [autohedge/tools/td_ameritrade.py:47-52](). If credentials are missing, the constructor raises an `EnvironmentError` at [autohedge/tools/td_ameritrade.py:42-44]().

**Sources**: [autohedge/tools/td_ameritrade.py:21-56]()

### Initialization

The client initialization follows this pattern:

```python
# Constructor signature
def __init__(
    self,
    api_key: Optional[str] = None,
    access_token: Optional[str] = None,
    accound_id: str = None,
)
```

Parameters can be provided explicitly or loaded from environment variables. The `accound_id` parameter contains a typo in the variable name (should be `account_id`) but is used consistently throughout the class at [autohedge/tools/td_ameritrade.py:25](), [autohedge/tools/td_ameritrade.py:38](), and [autohedge/tools/td_ameritrade.py:106]().

**Sources**: [autohedge/tools/td_ameritrade.py:21-56]()

## Core Methods

### HTTP Request Handler: _make_request

```mermaid
flowchart TD
    Start["_make_request(method, endpoint, **kwargs)"]
    BuildURL["Build URL: BASE_URL + endpoint"]
    LogRequest["Log request details"]
    MakeRequest["session.request(method, url, **kwargs)"]
    CheckStatus["response.raise_for_status()"]
    
    RetryLogic["@retry decorator<br/>stop_after_attempt(3)<br/>wait_exponential(1, 2, 10)"]
    
    HTTPError["Catch HTTPError"]
    LogHTTPError["Log error + response.text"]
    RaiseHTTP["Raise HTTPError"]
    
    RequestError["Catch RequestException"]
    LogReqError["Log request error"]
    RaiseReq["Raise RequestException"]
    
    Success["Return Response"]
    
    RetryLogic --> Start
    Start --> BuildURL
    BuildURL --> LogRequest
    LogRequest --> MakeRequest
    MakeRequest --> CheckStatus
    CheckStatus -->|Success| Success
    CheckStatus -->|HTTPError| HTTPError
    MakeRequest -->|RequestException| RequestError
    HTTPError --> LogHTTPError
    LogHTTPError --> RaiseHTTP
    RequestError --> LogReqError
    LogReqError --> RaiseReq
    RaiseHTTP -.->|Retry| Start
    RaiseReq -.->|Retry| Start
```

**Diagram: Request handling with retry logic in _make_request method**

The `_make_request` method at [autohedge/tools/td_ameritrade.py:62-91]() is the foundation for all API interactions. Key features:

- **Retry Logic**: Uses `tenacity` library with exponential backoff (3 attempts, 2-10 second wait)
- **Error Handling**: Catches `HTTPError` and `RequestException`, logs detailed error information
- **Logging**: Records all requests with method, URL, and parameters at [autohedge/tools/td_ameritrade.py:78-80]()
- **Base URL**: All endpoints are prefixed with `https://api.tdameritrade.com/v1` defined at [autohedge/tools/td_ameritrade.py:19]()

**Sources**: [autohedge/tools/td_ameritrade.py:58-91]()

### Order Placement: place_order

```python
def place_order(
    self, order_payload: Dict[str, Any]
) -> Dict[str, Any]:
```

Places an order on TD Ameritrade by POSTing to `/accounts/{account_id}/orders`. The method:

1. Constructs the endpoint using `self.accound_id` at [autohedge/tools/td_ameritrade.py:106]()
2. Calls `_make_request("POST", endpoint, json=order_payload)`
3. Returns the API response as a dictionary

The `order_payload` must follow TD Ameritrade's order schema. Use `build_order()` to construct valid payloads.

**Sources**: [autohedge/tools/td_ameritrade.py:93-111]()

### Order Construction: build_order

```python
def build_order(
    self,
    symbol: str,
    quantity: int,
    action: str,
    price: Optional[float] = None,
) -> Dict[str, Any]:
```

Constructs a TD Ameritrade-compliant order payload. The method generates:

| Field | Value | Condition |
|-------|-------|-----------|
| `orderType` | `"LIMIT"` or `"MARKET"` | Based on whether `price` is provided |
| `session` | `"NORMAL"` | Always |
| `duration` | `"DAY"` | Always |
| `orderStrategyType` | `"SINGLE"` | Always |
| `price` | `float` | Only if `price` parameter provided |

The `orderLegCollection` contains:
- `instruction`: `"BUY"` or `"SELL"` based on the `action` parameter
- `quantity`: Number of shares
- `instrument`: Contains `symbol` and `assetType: "EQUITY"`

Implementation at [autohedge/tools/td_ameritrade.py:131-174]() logs the generated payload at DEBUG level for troubleshooting.

**Sources**: [autohedge/tools/td_ameritrade.py:131-174]()

### Account Information: get_account_info

```python
def get_account_info(
    self,
) -> Dict[str, Any]:
```

Retrieves account information including balances and positions. The method:

1. GETs from `/accounts/{account_id}` with `fields=positions` parameter
2. Returns account details including current holdings

**Note**: There is a bug at [autohedge/tools/td_ameritrade.py:125]() where the code references `self.account_id` instead of `self.accound_id` (the actual instance variable name). This will cause an `AttributeError` at runtime.

**Sources**: [autohedge/tools/td_ameritrade.py:113-129]()

## Configuration

### Environment Variables

The client requires the following environment variables, loaded via `python-dotenv` at [autohedge/tools/td_ameritrade.py:11]():

```
TD_API_KEY=your_api_key_here
TD_ACCESS_TOKEN=your_oauth_access_token
```

These are loaded in the constructor at [autohedge/tools/td_ameritrade.py:34-37]() with fallback to explicitly provided parameters.

### Account ID

The account ID must be provided during initialization. It is stored in `self.accound_id` and used for all account-specific operations. In a production environment, this should be loaded from configuration or environment variables.

**Sources**: [autohedge/tools/td_ameritrade.py:10-44]()

## Usage Example

The example usage at [autohedge/tools/td_ameritrade.py:178-208]() demonstrates the complete workflow:

```python
# Initialize client with credentials from environment
client = TDAmeritradeClient()

# Build a limit order
buy_order = client.build_order(
    symbol="AAPL", 
    quantity=10, 
    action="BUY", 
    price=150.00
)

# Place the order
response = client.place_order(order_payload=buy_order)

# Fetch account information
account_info = client.get_account_info()
```

The example also configures `loguru` logging with file rotation at [autohedge/tools/td_ameritrade.py:179-184]().

**Sources**: [autohedge/tools/td_ameritrade.py:178-208]()

## Error Handling

### Exception Hierarchy

```mermaid
flowchart TD
    Operation["API Operation"]
    
    Operation --> Success["Success Path"]
    Operation --> HTTPError["HTTPError<br/>(4xx/5xx status codes)"]
    Operation --> RequestException["RequestException<br/>(Network/timeout errors)"]
    Operation --> EnvError["EnvironmentError<br/>(Missing credentials)"]
    
    HTTPError --> LogHTTP["logger.error()<br/>Includes response.text"]
    RequestException --> LogReq["logger.error()<br/>Includes exception details"]
    EnvError --> LogEnv["logger.error()<br/>Missing credentials message"]
    
    LogHTTP --> Retry["Retry with exponential backoff<br/>(up to 3 attempts)"]
    LogReq --> Retry
    
    Retry --> RaiseRetry["Raise original exception<br/>after max retries"]
    LogEnv --> Raise["Raise EnvironmentError<br/>(no retry)"]
    
    Success --> Return["Return response data"]
```

**Diagram: Error handling and retry flow in TDAmeritradeClient**

The client implements three layers of error handling:

1. **Credential Validation**: At initialization, raises `EnvironmentError` if credentials are missing [autohedge/tools/td_ameritrade.py:40-44]()
2. **HTTP Errors**: Caught and logged with response text at [autohedge/tools/td_ameritrade.py:84-88]()
3. **Request Errors**: Network/timeout issues caught at [autohedge/tools/td_ameritrade.py:89-91]()

All errors are logged via `loguru` with detailed context before being re-raised to the caller.

**Sources**: [autohedge/tools/td_ameritrade.py:40-91]()

## Integration with AutoHedge System

### Current State (Standalone)

```mermaid
graph LR
    subgraph "Standalone Usage"
        Script["User Script"]
        TDAClient["TDAmeritradeClient"]
        TDAPI["TD Ameritrade API"]
        
        Script -->|"1. Initialize"| TDAClient
        Script -->|"2. Build order"| TDAClient
        Script -->|"3. Place order"| TDAClient
        TDAClient -->|"HTTP POST"| TDAPI
    end
    
    subgraph "AutoHedge Core System"
        Director["TradingDirector"]
        Quant["QuantAnalyst"]
        Risk["RiskManager"]
        Exec["ExecutionAgent"]
        
        Director --> Quant
        Quant --> Risk
        Risk --> Exec
    end
    
    Exec -.->|"Future Integration"| TDAClient
    
    style Exec stroke-dasharray: 5 5
    style TDAClient stroke-dasharray: 5 5
```

**Diagram: Current standalone operation vs. future integration path**

Currently, the `TDAmeritradeClient` operates independently from the main AutoHedge system. Users must manually:
1. Run the multi-agent pipeline to generate trading decisions
2. Extract order parameters from `AutoHedgeOutput`
3. Initialize `TDAmeritradeClient` separately
4. Construct and place orders manually

**Sources**: [autohedge/tools/td_ameritrade.py:1-209]()

### Future Integration Architecture

The planned integration will connect the `ExecutionAgent` (see [Execution Agent](#3.6)) to the `TDAmeritradeClient`, enabling automatic order placement based on AI-generated decisions. The integration pattern will likely involve:

1. ExecutionAgent generates order parameters
2. Director makes final execute/reject decision
3. If approved, order parameters are passed to TDAmeritradeClient
4. Client places order and returns confirmation
5. Confirmation is logged to the conversation history

This integration is referenced in the high-level architecture diagrams as a "Future Integration" path.

**Sources**: Context from high-level system diagrams

## Logging

The client uses `loguru` for comprehensive logging at multiple levels:

| Log Level | Usage | Location |
|-----------|-------|----------|
| `SUCCESS` | Client initialization, successful operations | [autohedge/tools/td_ameritrade.py:54-56](), [autohedge/tools/td_ameritrade.py:110](), [autohedge/tools/td_ameritrade.py:128]() |
| `INFO` | Request details (method, URL, params) | [autohedge/tools/td_ameritrade.py:78-80]() |
| `DEBUG` | Order payload details | [autohedge/tools/td_ameritrade.py:171-173]() |
| `ERROR` | HTTP errors, request failures, missing credentials | [autohedge/tools/td_ameritrade.py:41](), [autohedge/tools/td_ameritrade.py:85-87](), [autohedge/tools/td_ameritrade.py:90]() |

All timestamps, log levels, and contextual information are automatically handled by `loguru`. The example usage configures file rotation at 1 MB with 10-day retention.

**Sources**: [autohedge/tools/td_ameritrade.py:4](), [autohedge/tools/td_ameritrade.py:179-184]()

## Known Issues

### Variable Naming Inconsistencies

1. **Account ID typo**: The instance variable is named `accound_id` (missing 't') throughout the codebase at [autohedge/tools/td_ameritrade.py:25](), [autohedge/tools/td_ameritrade.py:38](), [autohedge/tools/td_ameritrade.py:106]()
2. **get_account_info bug**: References `self.account_id` (correct spelling) at [autohedge/tools/td_ameritrade.py:125]() instead of `self.accound_id`, causing `AttributeError`

These inconsistencies should be addressed before production use.

**Sources**: [autohedge/tools/td_ameritrade.py:25](), [autohedge/tools/td_ameritrade.py:125]()

## Comparison with Other Brokers

The AutoHedge tools package includes clients for multiple brokerages, each with different authentication mechanisms:

| Brokerage | Authentication | Client Class | Status |
|-----------|----------------|--------------|--------|
| TD Ameritrade | OAuth 2.0 Bearer | `TDAmeritradeClient` | Complete, standalone |
| E*TRADE | OAuth 1.0a | `ETradeClient` | Complete, standalone |
| TradeStation | Bearer Token | Function-based | Partial implementation |

For E*TRADE integration details, see [E*TRADE Client](#6.2). For TradeStation, see [TradeStation Integration](#6.3).

**Sources**: [autohedge/tools/td_ameritrade.py:1-209](), [autohedge/tools/e_trade_wrapper.py:1-174]()

---

# Page: E*TRADE Client

# E*TRADE Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autohedge/tools/__init__.py](autohedge/tools/__init__.py)
- [autohedge/tools/e_trade_wrapper.py](autohedge/tools/e_trade_wrapper.py)
- [autohedge/tools/td_ameritrade.py](autohedge/tools/td_ameritrade.py)

</details>



## Purpose and Scope

This document describes the `ETradeClient` class, a Python wrapper for interacting with the E*TRADE brokerage API. The client provides methods for placing orders and retrieving account information using OAuth 1.0a authentication. This tool is currently a standalone utility intended for future integration with the AutoHedge trading system.

For information about other brokerage integrations, see [TD Ameritrade Client](#6.1) and [TradeStation Integration](#6.3). For details on the main AutoHedge system that will eventually use these brokerage tools, see [Core Trading System](#3).

**Current Status**: The E*TRADE client is implemented but not yet integrated with the main AutoHedge trading pipeline. It exists as an independent tool in the `autohedge/tools/` directory.

Sources: [autohedge/tools/e_trade_wrapper.py:1-174]()

---

## Class Overview

The `ETradeClient` class encapsulates all interactions with the E*TRADE API, handling OAuth 1.0a session management, order placement, and account data retrieval.

### Class Structure Diagram

```mermaid
classDiagram
    class ETradeClient {
        -str BASE_URL
        -str consumer_key
        -str consumer_secret
        -str oauth_token
        -str oauth_token_secret
        -str account_id
        -OAuth1Session oauth_session
        +__init__(account_id, production_url)
        +place_order(account_id, symbol, quantity, action, price) Dict
        +get_account_info() Dict
        +logout() None
    }
    
    class OAuth1Session {
        <<external>>
    }
    
    class LoguruLogger {
        <<external>>
        +info()
        +success()
        +error()
    }
    
    class EnvironmentVariables {
        <<config>>
        ETRADE_CONSUMER_KEY
        ETRADE_CONSUMER_SECRET
        ETRADE_OAUTH_TOKEN
        ETRADE_OAUTH_TOKEN_SECRET
        ETRADE_ACCOUNT_ID
    }
    
    ETradeClient --> OAuth1Session : uses
    ETradeClient --> LoguruLogger : logs to
    ETradeClient ..> EnvironmentVariables : reads from
```

Sources: [autohedge/tools/e_trade_wrapper.py:11-140]()

---

## Authentication and Initialization

### OAuth 1.0a Authentication

The E*TRADE API uses OAuth 1.0a for authentication, which differs from the OAuth 2.0 Bearer token approach used by TD Ameritrade. The authentication requires four credentials:

| Credential | Environment Variable | Purpose |
|------------|---------------------|---------|
| Consumer Key | `ETRADE_CONSUMER_KEY` | Application identifier |
| Consumer Secret | `ETRADE_CONSUMER_SECRET` | Application secret |
| OAuth Token | `ETRADE_OAUTH_TOKEN` | User authorization token |
| OAuth Token Secret | `ETRADE_OAUTH_TOKEN_SECRET` | Token secret for signing |

### Initialization Process

The client initializes by loading credentials from environment variables and creating an `OAuth1Session` instance:

```python
# Example initialization
client = ETradeClient(
    account_id="12345678",
    production_url="https://api.etrade.com/v1"
)
```

**Implementation Details**:
- Base URL is set to production: `https://api.etrade.com/v1` [autohedge/tools/e_trade_wrapper.py:18]()
- Constructor validates that all required credentials are present [autohedge/tools/e_trade_wrapper.py:32-43]()
- If any credential is missing, raises `EnvironmentError` [autohedge/tools/e_trade_wrapper.py:43]()
- Creates `OAuth1Session` with all four OAuth parameters [autohedge/tools/e_trade_wrapper.py:45-50]()

### OAuth Session Flow

```mermaid
sequenceDiagram
    participant Init as "__init__"
    participant Env as "Environment Variables"
    participant OAuth as "OAuth1Session"
    participant Logger as "Loguru"
    
    Init->>Env: Load ETRADE_CONSUMER_KEY
    Init->>Env: Load ETRADE_CONSUMER_SECRET
    Init->>Env: Load ETRADE_OAUTH_TOKEN
    Init->>Env: Load ETRADE_OAUTH_TOKEN_SECRET
    
    alt Missing Credentials
        Init->>Logger: logger.error()
        Init-->>Init: Raise EnvironmentError
    end
    
    Init->>OAuth: Create OAuth1Session(client_key, client_secret, resource_owner_key, resource_owner_secret)
    OAuth-->>Init: Return session object
    Init->>Logger: logger.success("Initialized E*TRADE client")
```

Sources: [autohedge/tools/e_trade_wrapper.py:20-51]()

---

## Order Placement

### `place_order()` Method

The `place_order()` method constructs and submits order requests to the E*TRADE API.

**Method Signature**:
```python
def place_order(
    self,
    account_id: str,
    symbol: str,
    quantity: int,
    action: str,
    price: Union[float, None] = None,
) -> Dict[str, Any]
```

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `account_id` | `str` | Yes | E*TRADE account identifier |
| `symbol` | `str` | Yes | Stock ticker symbol (e.g., 'AAPL') |
| `quantity` | `int` | Yes | Number of shares to trade |
| `action` | `str` | Yes | Either 'BUY' or 'SELL' |
| `price` | `float` or `None` | No | Limit price (None for market orders) |

**Returns**: Dictionary containing the API response with order confirmation details.

### Order Payload Structure

The method constructs a JSON payload conforming to E*TRADE's order specification:

```mermaid
graph TB
    OrderPayload["Order Payload<br/>(Dict)"]
    
    OrderPayload --> orderType["orderType<br/>'LIMIT' or 'MARKET'"]
    OrderPayload --> clientOrderId["clientOrderId<br/>'12345'"]
    OrderPayload --> orderAction["orderAction<br/>'BUY' or 'SELL'"]
    OrderPayload --> instrument["instrument<br/>(List)"]
    OrderPayload --> priceType["priceType<br/>'LIMIT' or 'MARKET'"]
    OrderPayload --> limitPrice["limitPrice<br/>(float or None)"]
    OrderPayload --> marketSession["marketSession<br/>'REGULAR'"]
    OrderPayload --> orderTerm["orderTerm<br/>'GOOD_FOR_DAY'"]
    
    instrument --> symbol_field["symbol: str"]
    instrument --> quantity_field["quantity: int"]
    instrument --> action_field["orderAction: str"]
```

**Key Implementation Notes**:
- Order type is determined by presence of `price` parameter [autohedge/tools/e_trade_wrapper.py:76]()
- `clientOrderId` is currently hardcoded as "12345" [autohedge/tools/e_trade_wrapper.py:77]()
  - **Note**: Should be replaced with dynamic unique ID in production
- Market session defaults to "REGULAR" [autohedge/tools/e_trade_wrapper.py:88]()
- Order term is "GOOD_FOR_DAY" [autohedge/tools/e_trade_wrapper.py:89]()
- API endpoint: `/accounts/{account_id}/orders/place` [autohedge/tools/e_trade_wrapper.py:74]()

### Order Execution Flow

```mermaid
sequenceDiagram
    participant Client as "ETradeClient"
    participant Logger as "Loguru"
    participant Session as "oauth_session"
    participant API as "E*TRADE API"
    
    Client->>Client: Build order_payload
    Client->>Logger: logger.info("Placing order...")
    Client->>Session: POST /accounts/{id}/orders/place
    Session->>API: HTTP POST with OAuth signature
    
    alt Success
        API-->>Session: 200 OK with order details
        Session-->>Client: response.json()
        Client->>Logger: logger.success("Order placed")
        Client-->>Client: Return response dict
    else Failure
        API-->>Session: Error response
        Session-->>Client: Exception raised
        Client->>Logger: logger.error("Failed to place order")
        Client-->>Client: Raise exception
    end
```

Sources: [autohedge/tools/e_trade_wrapper.py:53-104]()

---

## Account Information Retrieval

### `get_account_info()` Method

Retrieves account balance and position data for the configured account.

**Method Signature**:
```python
def get_account_info(self) -> Dict[str, Any]
```

**Parameters**: None (uses `self.account_id` from initialization)

**Returns**: Dictionary containing account balance, positions, and related financial data.

**Implementation Details**:
- API endpoint: `/accounts/{account_id}/balance` [autohedge/tools/e_trade_wrapper.py:116]()
- Uses GET request via `oauth_session` [autohedge/tools/e_trade_wrapper.py:119]()
- Raises exceptions on failure [autohedge/tools/e_trade_wrapper.py:126-127]()

### Account Data Flow

```mermaid
graph LR
    A["get_account_info()"] -->|"GET request"| B["oauth_session.get()"]
    B -->|"OAuth signed"| C["/accounts/{id}/balance"]
    C -->|"HTTP 200"| D["response.json()"]
    D --> E["Dict with balance data"]
    
    B -.->|"on error"| F["Exception raised"]
    F --> G["logger.error()"]
```

Sources: [autohedge/tools/e_trade_wrapper.py:106-127]()

---

## Session Management

### `logout()` Method

The E*TRADE API does not require explicit logout; sessions expire automatically. The `logout()` method is provided for interface consistency but performs no actual operation.

**Method Signature**:
```python
def logout(self) -> None
```

**Implementation**: Logs session end message but makes no API calls [autohedge/tools/e_trade_wrapper.py:129-139]().

Sources: [autohedge/tools/e_trade_wrapper.py:129-139]()

---

## Configuration Requirements

### Environment Variables

All E*TRADE credentials must be configured as environment variables before initializing the client:

```bash
# Required E*TRADE OAuth 1.0a credentials
ETRADE_CONSUMER_KEY=your_consumer_key
ETRADE_CONSUMER_SECRET=your_consumer_secret
ETRADE_OAUTH_TOKEN=your_oauth_token
ETRADE_OAUTH_TOKEN_SECRET=your_oauth_token_secret

# Account identifier
ETRADE_ACCOUNT_ID=your_account_id
```

**Loading Mechanism**: The module uses `python-dotenv` to load variables from a `.env` file [autohedge/tools/e_trade_wrapper.py:4,8]().

### Credential Validation

```mermaid
graph TD
    Start["Client Initialization"] --> Load["Load env variables"]
    Load --> Check{"All credentials<br/>present?"}
    Check -->|No| Error["logger.error()"]
    Error --> Raise["Raise EnvironmentError"]
    Check -->|Yes| Create["Create OAuth1Session"]
    Create --> Success["logger.success()"]
```

Sources: [autohedge/tools/e_trade_wrapper.py:24-51]()

---

## Dependencies

The E*TRADE client relies on the following external libraries:

| Dependency | Usage | Import Statement |
|------------|-------|------------------|
| `requests-oauthlib` | OAuth 1.0a session management | `from requests_oauthlib import OAuth1Session` |
| `loguru` | Structured logging | `from loguru import logger` |
| `python-dotenv` | Environment variable loading | `from dotenv import load_dotenv` |
| `typing` | Type hints | `from typing import Dict, Any, Union` |

Sources: [autohedge/tools/e_trade_wrapper.py:1-8]()

---

## Comparison with Other Broker Clients

### Authentication Method Differences

| Broker | Client Class | Authentication | Token Type |
|--------|--------------|----------------|------------|
| E*TRADE | `ETradeClient` | OAuth 1.0a | 4 credentials (consumer + resource owner) |
| TD Ameritrade | `TDAmeritradeClient` | OAuth 2.0 | Bearer token (access token only) |
| TradeStation | N/A (function-based) | Bearer token | Single token |

**Key Distinction**: OAuth 1.0a requires request signing with both consumer and token secrets, whereas OAuth 2.0 uses simple Bearer token headers. This is reflected in the use of `OAuth1Session` [autohedge/tools/e_trade_wrapper.py:45]() versus standard `requests.Session` with Authorization headers in TD Ameritrade [autohedge/tools/td_ameritrade.py:46-52]().

Sources: [autohedge/tools/e_trade_wrapper.py:45-50](), [autohedge/tools/td_ameritrade.py:46-52]()

---

## Helper Functions

### `get_acc_info()`

A standalone convenience function that creates an `ETradeClient` instance and retrieves account information.

**Function Signature**:
```python
def get_acc_info() -> Dict[str, Any]
```

**Implementation**:
```python
def get_acc_info():
    client = ETradeClient(account_id=os.getenv("ETRADE_ACCOUNT_ID"))
    return client.get_account_info()
```

**Usage**: Provides a quick way to fetch account data without explicit client instantiation.

Sources: [autohedge/tools/e_trade_wrapper.py:142-145]()

---

## Integration Considerations

### Current State

The `ETradeClient` is **not currently integrated** with the main AutoHedge trading system. It exists as a standalone tool in the `autohedge/tools/` module.

### Future Integration Path

Based on the system architecture, future integration would involve:

1. **Connection Point**: The `ExecutionAgent` in the main AutoHedge pipeline would instantiate `ETradeClient` for order execution
2. **Order Translation**: Convert `AutoHedgeOutput.order` objects to E*TRADE API payloads
3. **Account Management**: Map AutoHedge portfolio allocations to E*TRADE account IDs
4. **Error Handling**: Integrate E*TRADE API errors into the risk management framework

```mermaid
graph LR
    subgraph "Future Integration (Not Yet Implemented)"
        Exec["ExecutionAgent<br/>main.py"] -.->|"instantiates"| ET["ETradeClient"]
        ET -.->|"place_order()"| API["E*TRADE API"]
        
        Order["AutoHedgeOutput.order"] -.->|"translate to"| Payload["E*TRADE payload"]
        Payload -.->|"submit via"| ET
    end
    
    style Exec fill:#ddd,stroke:#333,stroke-dasharray: 5 5
    style ET fill:#ddd,stroke:#333,stroke-dasharray: 5 5
    style API fill:#ddd,stroke:#333,stroke-dasharray: 5 5
    style Order fill:#ddd,stroke:#333,stroke-dasharray: 5 5
    style Payload fill:#ddd,stroke:#333,stroke-dasharray: 5 5
```

Sources: Based on architectural patterns from high-level system diagrams and [autohedge/tools/e_trade_wrapper.py:1-174]()

---

## Error Handling

The client implements exception handling at two levels:

### 1. Initialization Errors

- **Condition**: Missing environment variables
- **Exception**: `EnvironmentError` with message "Missing E*TRADE credentials."
- **Location**: [autohedge/tools/e_trade_wrapper.py:40-43]()

### 2. API Request Errors

- **Methods**: `place_order()`, `get_account_info()`
- **Handling**: Generic `Exception` catch with logging
- **Behavior**: Logs error message and re-raises exception
- **Locations**: [autohedge/tools/e_trade_wrapper.py:102-104](), [autohedge/tools/e_trade_wrapper.py:126-127]()

**Note**: The current error handling is basic. Production usage would benefit from more granular exception types (e.g., `AuthenticationError`, `OrderRejectedError`, `InsufficientFundsError`).

Sources: [autohedge/tools/e_trade_wrapper.py:40-43,102-104,126-127]()

---

## Usage Example

The file contains commented-out example code demonstrating typical usage patterns:

```python
# Example workflow (from commented code):
client = ETradeClient()

# Fetch account information
account_id = "12345678"
account_info = client.get_account_info(account_id)

# Place a limit buy order
buy_response = client.place_order(
    account_id,
    symbol="AAPL",
    quantity=10,
    action="BUY",
    price=150.00
)

# Place a market sell order
sell_response = client.place_order(
    account_id,
    symbol="AAPL",
    quantity=10,
    action="SELL"
)
```

Sources: [autohedge/tools/e_trade_wrapper.py:148-173]()

---

## Limitations and Known Issues

### 1. Hardcoded Client Order ID
- **Issue**: `clientOrderId` is fixed as "12345" [autohedge/tools/e_trade_wrapper.py:77]()
- **Impact**: Would cause collisions if multiple orders are placed
- **Resolution**: Implement UUID or timestamp-based ID generation

### 2. No Request Retry Logic
- **Issue**: Unlike `TDAmeritradeClient` which uses `@retry` decorator [autohedge/tools/td_ameritrade.py:58-61](), the E*TRADE client has no retry mechanism
- **Impact**: Network failures or temporary API unavailability cause immediate failure
- **Resolution**: Add tenacity retry decorator to request methods

### 3. Basic Error Handling
- **Issue**: Catches generic `Exception` without specific error types
- **Impact**: Difficult to distinguish between authentication failures, insufficient funds, invalid symbols, etc.
- **Resolution**: Implement custom exception hierarchy

### 4. Unused Constructor Parameters
- **Issue**: `production_url` parameter accepted but never used [autohedge/tools/e_trade_wrapper.py:20]()
- **Impact**: Confusing interface; suggests URL is configurable when it's actually fixed
- **Resolution**: Remove parameter or implement base URL configuration

Sources: [autohedge/tools/e_trade_wrapper.py:20,77](), [autohedge/tools/td_ameritrade.py:58-61]()

---

## Summary

The `ETradeClient` provides a functional wrapper around the E*TRADE brokerage API with the following characteristics:

**Strengths**:
- Clean class-based interface
- OAuth 1.0a authentication properly implemented
- Comprehensive logging with Loguru
- Type-annotated methods for better IDE support

**Areas for Enhancement**:
- Retry logic for resilience
- Custom exception types for error handling
- Dynamic client order ID generation
- Integration with main AutoHedge system

The client is production-ready for standalone use but requires integration work and hardening before being used in the AutoHedge automated trading pipeline.

Sources: [autohedge/tools/e_trade_wrapper.py:1-174]()

---

# Page: TradeStation Integration

# TradeStation Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autohedge/tools/trade_station.py](autohedge/tools/trade_station.py)

</details>



## Purpose and Scope

This document describes the TradeStation brokerage integration within AutoHedge, specifically focusing on the order confirmation functionality provided by the `confirm_order` function. TradeStation integration allows users to validate order parameters and retrieve estimated cost information before executing trades.

This integration is currently **standalone** and not yet integrated into the main AutoHedge trading pipeline. For information about other brokerage integrations, see [TD Ameritrade Client](#6.1) and [E*TRADE Client](#6.2). For the main trading system architecture, see [Core Trading System](#3).

**Sources:** [autohedge/tools/trade_station.py:1-187]()

---

## Overview

The TradeStation integration provides a single function, `confirm_order`, which validates order parameters by submitting them to TradeStation's order confirmation API endpoint. This returns estimated cost, commission, and validation information **without actually placing the order**. This is useful for:

- Pre-trade validation of order parameters
- Estimating total order cost including commissions
- Checking buying power requirements
- Validating complex multi-leg orders

The integration uses TradeStation's REST API v3 with Bearer token authentication.

**Sources:** [autohedge/tools/trade_station.py:24-84]()

---

## Architecture Overview

The following diagram shows how the TradeStation integration fits into the AutoHedge brokerage integration architecture:

```mermaid
graph TB
    subgraph "AutoHedge Core"
        MainEngine["AutoHedge<br/>main.py"]
        ExecAgent["ExecutionAgent<br/>Order Generation"]
    end
    
    subgraph "Brokerage Integration Layer"
        TSModule["trade_station.py"]
        TDAModule["td_ameritrade.py"]
        ETradeModule["e_trade_wrapper.py"]
    end
    
    subgraph "TradeStation Integration"
        ConfirmFunc["confirm_order()<br/>Order Validation"]
        EnvVars["Environment Variables<br/>TRADE_STATION_ACCOUNT_ID<br/>TRADE_STATION_TOKEN"]
    end
    
    subgraph "TradeStation API"
        TSEndpoint["https://api.tradestation.com<br/>/v3/orderexecution/orderconfirm"]
        TSAuth["Bearer Token<br/>Authentication"]
    end
    
    MainEngine -.->|"Future Integration"| TSModule
    ExecAgent -.->|"Future Integration"| TSModule
    TSModule --> ConfirmFunc
    ConfirmFunc --> EnvVars
    ConfirmFunc -->|"POST Request"| TSEndpoint
    ConfirmFunc -->|"Authorization Header"| TSAuth
    TSEndpoint -->|"Confirmation Response"| ConfirmFunc
    
    style TSModule fill:#f9f9f9
    style ConfirmFunc fill:#e8e8e8
```

**Diagram: TradeStation Integration Architecture**

This diagram illustrates the standalone nature of the TradeStation integration. The `confirm_order` function in `trade_station.py` communicates directly with TradeStation's API endpoint, using environment variables for authentication credentials.

**Sources:** [autohedge/tools/trade_station.py:1-23]()

---

## Authentication

TradeStation uses Bearer token authentication. The integration retrieves credentials from environment variables:

| Environment Variable | Description | Default Source |
|---------------------|-------------|----------------|
| `TRADE_STATION_ACCOUNT_ID` | Your TradeStation account identifier | `os.getenv()` |
| `TRADE_STATION_TOKEN` | Bearer token for API authentication | `os.getenv()` |

The token is included in the Authorization header as `Bearer {token}`. If no token is provided, the function logs a warning but still attempts the request (which will fail at the API level).

**Sources:** [autohedge/tools/trade_station.py:8-9](), [autohedge/tools/trade_station.py:22](), [autohedge/tools/trade_station.py:143-148]()

---

## The confirm_order Function

### Function Signature

```python
def confirm_order(
    account_id: str = os.getenv("TRADE_STATION_ACCOUNT_ID"),
    symbol: str = None,
    quantity: str = 1,
    order_type: str = "Market",
    trade_action: str = "BUY",
    time_in_force: Optional[Dict[str, str]] = None,
    route: Optional[str] = None,
    limit_price: Optional[str] = None,
    stop_price: Optional[str] = None,
    advanced_options: Optional[Dict[str, Any]] = None,
    buying_power_warning: Optional[str] = None,
    legs: Optional[List[Dict[str, Any]]] = None,
    osos: Optional[List[Dict[str, Any]]] = None,
    order_confirm_id: Optional[str] = None,
    token: Optional[str] = os.getenv("TRADE_STATION_TOKEN"),
) -> Dict[str, Any]
```

The function accepts both simple and complex order configurations through its extensive parameter list.

**Sources:** [autohedge/tools/trade_station.py:7-23]()

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `account_id` | `str` | From env | TradeStation account identifier |
| `symbol` | `str` | `None` | Trading symbol (e.g., "MSFT", "AAPL") |
| `quantity` | `str` | `"1"` | Number of shares/contracts |
| `order_type` | `str` | `"Market"` | Order type: Market, Limit, StopMarket, StopLimit |
| `trade_action` | `str` | `"BUY"` | Trade action (see Trade Actions table below) |
| `token` | `str` | From env | Bearer token for authentication |

### Trade Actions

The `trade_action` parameter accepts the following values:

| Action | Description | Asset Type |
|--------|-------------|------------|
| `BUY` | Standard buy order | Stocks |
| `SELL` | Standard sell order | Stocks |
| `BUYTOCOVER` | Close a short position | Stocks |
| `SELLSHORT` | Open a short position | Stocks |
| `BUYTOOPEN` | Open a long option position | Options |
| `BUYTOCLOSE` | Close a short option position | Options |
| `SELLTOOPEN` | Open a short option position | Options |
| `SELLTOCLOSE` | Close a long option position | Options |

**Sources:** [autohedge/tools/trade_station.py:36-39]()

### Advanced Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `time_in_force` | `Dict[str, str]` | Duration (e.g., `{"Duration": "DAY"}`) |
| `route` | `str` | Order routing (defaults to "Intelligent") |
| `limit_price` | `str` | Price limit for Limit orders |
| `stop_price` | `str` | Stop price for Stop orders |
| `advanced_options` | `Dict[str, Any]` | Advanced order options |
| `buying_power_warning` | `str` | For Reg-T margin accounts |
| `legs` | `List[Dict[str, Any]]` | Multi-leg order configuration |
| `osos` | `List[Dict[str, Any]]` | Order-sends-order configurations |
| `order_confirm_id` | `str` | Unique ID to prevent duplicates |

**Sources:** [autohedge/tools/trade_station.py:40-59]()

---

## Order Confirmation Workflow

The following diagram illustrates the complete order confirmation workflow:

```mermaid
sequenceDiagram
    participant User
    participant confirm_order
    participant Logger
    participant Env["Environment Variables"]
    participant API["TradeStation API<br/>/v3/orderexecution/orderconfirm"]
    
    User->>confirm_order: "Call with order parameters"
    
    confirm_order->>Logger: "Log debug: Preparing request"
    confirm_order->>Env: "Load TRADE_STATION_ACCOUNT_ID"
    confirm_order->>Env: "Load TRADE_STATION_TOKEN"
    
    Note over confirm_order: Build payload with required fields<br/>Add optional fields if provided<br/>Set default Duration=DAY<br/>Set default Route=Intelligent
    
    confirm_order->>Logger: "Log debug: Sending request"
    
    alt Token provided
        confirm_order->>API: "POST with Authorization: Bearer {token}"
    else No token
        confirm_order->>Logger: "Log warning: No token"
        confirm_order->>API: "POST without Authorization"
    end
    
    alt Success (2xx)
        API-->>confirm_order: "200 OK + JSON response"
        confirm_order->>Logger: "Log info: Confirmation successful"
        confirm_order->>Logger: "Log debug: Response preview"
        confirm_order-->>User: "Return JSON dict"
    else Error (4xx/5xx)
        API-->>confirm_order: "Error response"
        confirm_order->>Logger: "Log error: Request failed"
        confirm_order->>Logger: "Log debug: Request payload"
        confirm_order-->>User: "Raise RequestException"
    end
```

**Diagram: Order Confirmation Sequence**

This diagram shows the step-by-step flow of an order confirmation request, including environment variable loading, payload construction, API communication, and error handling.

**Sources:** [autohedge/tools/trade_station.py:86-174]()

---

## Payload Construction

The function builds a JSON payload from the provided parameters. The following diagram maps function parameters to the API payload structure:

```mermaid
graph LR
    subgraph "Function Parameters"
        P1["account_id"]
        P2["symbol"]
        P3["quantity"]
        P4["order_type"]
        P5["trade_action"]
        P6["time_in_force"]
        P7["route"]
        P8["limit_price"]
        P9["stop_price"]
        P10["advanced_options"]
        P11["legs"]
        P12["osos"]
        P13["order_confirm_id"]
    end
    
    subgraph "API Payload JSON"
        PL1["AccountID"]
        PL2["Symbol"]
        PL3["Quantity"]
        PL4["OrderType"]
        PL5["TradeAction"]
        PL6["TimeInForce<br/>default: {Duration: DAY}"]
        PL7["Route<br/>default: Intelligent"]
        PL8["LimitPrice"]
        PL9["StopPrice"]
        PL10["AdvancedOptions"]
        PL11["Legs"]
        PL12["OSOs"]
        PL13["OrderConfirmID"]
    end
    
    P1 --> PL1
    P2 --> PL2
    P3 --> PL3
    P4 --> PL4
    P5 --> PL5
    P6 --> PL6
    P7 --> PL7
    P8 --> PL8
    P9 --> PL9
    P10 --> PL10
    P11 --> PL11
    P12 --> PL12
    P13 --> PL13
```

**Diagram: Parameter to Payload Mapping**

The payload is constructed at [autohedge/tools/trade_station.py:94-135]() with the following logic:

1. **Required fields** are always included: `AccountID`, `Symbol`, `Quantity`, `OrderType`, `TradeAction`, `StopPrice`, `LimitPrice`
2. **Default values** are set for `TimeInForce` (DAY) and `Route` (Intelligent) if not provided
3. **Optional fields** are added only if the corresponding parameter is not `None`

**Sources:** [autohedge/tools/trade_station.py:94-135]()

---

## Response Structure

The `confirm_order` function returns a dictionary containing the API's JSON response. While the exact structure depends on the order type, typical response fields include:

| Field | Description |
|-------|-------------|
| `EstimatedCostDisplay` | Formatted string of total cost (e.g., "$3,450.00") |
| `EstimatedCost` | Numeric total cost value |
| `EstimatedCommission` | Commission charges for the order |
| `EstimatedPrice` | Estimated execution price |
| `BuyingPower` | Available buying power after order |
| `ValidationMessages` | Array of validation warnings/errors |

Example response structure:

```json
{
  "EstimatedCostDisplay": "$3,450.00",
  "EstimatedCost": 3450.00,
  "EstimatedCommission": 0.00,
  "EstimatedPrice": "345.00",
  "BuyingPower": "46550.00",
  "ValidationMessages": []
}
```

**Sources:** [autohedge/tools/trade_station.py:61-84]()

---

## Error Handling

The function implements comprehensive error handling and logging:

```mermaid
graph TD
    Start["Function Called"]
    BuildPayload["Build Payload"]
    CheckToken{"Token<br/>Provided?"}
    LogWarn["Log Warning:<br/>No token provided"]
    AddAuth["Add Authorization<br/>Header"]
    SendReq["Send POST Request"]
    CheckResp{"Response<br/>Status"}
    Success["Return JSON Dict"]
    LogError["Log Error Message"]
    LogPayload["Log Request Payload"]
    RaiseEx["Raise RequestException"]
    
    Start --> BuildPayload
    BuildPayload --> CheckToken
    CheckToken -->|No| LogWarn
    CheckToken -->|Yes| AddAuth
    LogWarn --> SendReq
    AddAuth --> SendReq
    SendReq --> CheckResp
    CheckResp -->|2xx| Success
    CheckResp -->|4xx/5xx| LogError
    LogError --> LogPayload
    LogPayload --> RaiseEx
```

**Diagram: Error Handling Flow**

### Error Types

1. **Authentication Errors**: Missing or invalid Bearer token results in 401 Unauthorized
2. **Validation Errors**: Invalid parameters (e.g., negative quantity) result in 400 Bad Request
3. **Network Errors**: Connection issues raise `requests.exceptions.RequestException`

The function uses `response.raise_for_status()` to automatically raise exceptions for HTTP error codes, and logs both error messages and the full request payload for debugging.

**Sources:** [autohedge/tools/trade_station.py:154-174]()

---

## Logging

The integration uses the `loguru` logger for comprehensive logging at multiple levels:

| Log Level | When | Information Logged |
|-----------|------|-------------------|
| DEBUG | Request preparation | Symbol, quantity, trade action |
| DEBUG | Before API call | "Sending order confirmation request" |
| INFO | Successful confirmation | Symbol, quantity, trade action confirmed |
| DEBUG | After success | First 100 chars of response |
| WARNING | Missing token | "No authorization token provided" |
| ERROR | Request failure | Error message |
| DEBUG | After error | Full request payload |

**Sources:** [autohedge/tools/trade_station.py:4](), [autohedge/tools/trade_station.py:90-92](), [autohedge/tools/trade_station.py:146-148](), [autohedge/tools/trade_station.py:150-152](), [autohedge/tools/trade_station.py:161-166](), [autohedge/tools/trade_station.py:172-174]()

---

## Usage Example

The file includes a commented usage example demonstrating a simple market order confirmation:

```python
# Example usage:
# response = confirm_order(
#     account_id="123456782",
#     symbol="MSFT",
#     quantity="10",
#     order_type="Market",
#     trade_action="BUY",
#     token="YOUR_TOKEN"
# )
# print(response)
```

This example shows:
- Explicit account ID override (instead of using env variable)
- Market order for 10 shares of MSFT
- Standard BUY action
- Explicit token parameter
- Direct response printing

**Sources:** [autohedge/tools/trade_station.py:177-186]()

---

## API Endpoint Details

The integration uses a single TradeStation API endpoint:

| Property | Value |
|----------|-------|
| **URL** | `https://api.tradestation.com/v3/orderexecution/orderconfirm` |
| **Method** | `POST` |
| **Content-Type** | `application/json` |
| **Authentication** | Bearer token in Authorization header |
| **Purpose** | Confirm order parameters without placing the order |

**Sources:** [autohedge/tools/trade_station.py:86-88](), [autohedge/tools/trade_station.py:138-144](), [autohedge/tools/trade_station.py:156-158]()

---

## Integration Status

### Current State

The TradeStation integration is **implemented but not integrated** into the main AutoHedge trading pipeline. The `confirm_order` function exists as a standalone tool in the `autohedge/tools/` directory.

```mermaid
graph TB
    subgraph "Current Implementation"
        StandaloneTool["trade_station.py<br/>confirm_order()<br/>Standalone Function"]
    end
    
    subgraph "Main AutoHedge System"
        AutoHedge["AutoHedge Class<br/>main.py"]
        ExecAgent["ExecutionAgent<br/>Order Generation"]
    end
    
    StandaloneTool -.->|"Not Connected"| AutoHedge
    StandaloneTool -.->|"Not Connected"| ExecAgent
    
    style StandaloneTool fill:#f9f9f9
```

**Diagram: Current Integration Status**

### Future Integration Path

To integrate TradeStation into the main trading system:

1. **ExecutionAgent Enhancement**: Modify `ExecutionAgent` to call `confirm_order` before order generation
2. **Validation Layer**: Use confirmation responses to validate order feasibility
3. **Cost Estimation**: Incorporate estimated costs into risk calculations
4. **Order Placement**: Implement a separate `place_order` function for actual execution
5. **Position Management**: Add functions for retrieving positions and account status

**Sources:** [autohedge/tools/trade_station.py:1-187]()

---

## Comparison with Other Brokerages

| Feature | TradeStation | TD Ameritrade | E*TRADE |
|---------|-------------|---------------|----------|
| **Authentication** | Bearer token | OAuth 2.0 | OAuth 1.0a |
| **Order Confirmation** | `confirm_order()` | Similar capability | Similar capability |
| **Integration Status** | Standalone | Standalone | Standalone |
| **File Location** | `trade_station.py` | `td_ameritrade.py` | `e_trade_wrapper.py` |

For details on the other brokerage integrations, see:
- [TD Ameritrade Client](#6.1) for OAuth 2.0 authentication and account management
- [E*TRADE Client](#6.2) for OAuth 1.0a authentication and trading methods

**Sources:** [autohedge/tools/trade_station.py:1-187]()

---

## Summary

The TradeStation integration provides order confirmation functionality through the `confirm_order` function, which:

- Validates order parameters against TradeStation's API
- Returns estimated costs, commissions, and execution prices
- Uses Bearer token authentication via environment variables
- Supports simple and complex order types including multi-leg strategies
- Implements comprehensive error handling and logging
- Currently exists as a standalone tool, not yet integrated into the main AutoHedge pipeline

The integration is production-ready for order validation use cases but requires additional development to support full order execution and position management within the AutoHedge multi-agent trading system.

**Sources:** [autohedge/tools/trade_station.py:1-187]()

---

# Page: Experimental Features

# Experimental Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [experimental/btc_agent.py](experimental/btc_agent.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)
- [experimental/market_making.py](experimental/market_making.py)
- [logs/trades_20250305_193100.csv](logs/trades_20250305_193100.csv)
- [logs/trades_20250305_193129.csv](logs/trades_20250305_193129.csv)

</details>



This document covers experimental and in-development components that extend AutoHedge beyond its core multi-agent trading system. These features are not yet integrated into the main production pipeline but demonstrate potential future capabilities in market making, cryptocurrency analysis, and real-time blockchain monitoring.

For the core trading system architecture, see [Core Trading System](#3). For production API deployment, see [REST API Server](#4.2).

**Scope**: This page documents three experimental modules:
- Market making strategies for cryptocurrency trading
- Real-time Bitcoin transaction monitoring and analysis
- Cryptocurrency analysis wrapper for on-chain data

These features operate independently from the main AutoHedge trading pipeline and require separate configuration and deployment.

---

## Overview

The experimental features are located in the `experimental/` directory and represent three distinct capabilities currently being developed:

| Feature | File | Primary Class | Status | Purpose |
|---------|------|---------------|--------|---------|
| Market Making | `experimental/market_making.py` | `MarketMaker` | Simulation Phase | Automated crypto market making with order simulation |
| Bitcoin Monitor | `experimental/btc_agent.py` | `BTCTransactionMonitor` | Development | Real-time BTC transaction analysis using AI |
| Crypto Wrapper | `experimental/crypto_agent_wrapper.py` | `CryptoAgentWrapper` | Development | Cryptocurrency analysis agent integration |

These features are **not** currently integrated with the main `AutoHedge` class in [autohedge/main.py]() and require separate instantiation and configuration.

**Sources**: [experimental/market_making.py:1-352](), [experimental/btc_agent.py:1-243](), [experimental/crypto_agent_wrapper.py:1-52]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Core AutoHedge System"
        MainEngine["AutoHedge Class<br/>main.py<br/>Multi-Agent Trading"]
    end
    
    subgraph "Experimental Features - Isolated Modules"
        MM["MarketMaker<br/>market_making.py<br/>━━━━━━━━━━━━<br/>Crypto Market Making<br/>Order Simulation"]
        BTC["BTCTransactionMonitor<br/>btc_agent.py<br/>━━━━━━━━━━━━<br/>Real-time BTC Analysis<br/>WebSocket Monitoring"]
        Crypto["CryptoAgentWrapper<br/>crypto_agent_wrapper.py<br/>━━━━━━━━━━━━<br/>Crypto Analysis<br/>Agent Wrapper"]
    end
    
    subgraph "External Data Sources"
        Coinbase["Coinbase API<br/>Spot Price Data"]
        Binance["Binance API<br/>Ticker Data"]
        Blockchain["Blockchain.info<br/>WebSocket API<br/>wss://ws.blockchain.info/inv"]
        CoinGecko["CryptoAgent API<br/>On-chain Data"]
    end
    
    subgraph "Outputs"
        CSV["CSV Logs<br/>trades_*.csv<br/>Order Simulation"]
        JSON["JSON Analysis<br/>analysis_*.json<br/>Transaction Data"]
        State["Agent State<br/>btc_agent_state.json<br/>crypto_agent.json"]
    end
    
    MM -->|HTTP GET| Coinbase
    MM -->|HTTP GET| Binance
    MM --> CSV
    
    BTC -->|WebSocket| Blockchain
    BTC --> JSON
    BTC --> State
    
    Crypto -->|API Calls| CoinGecko
    Crypto --> State
    
    MainEngine -.->|Future Integration| MM
    MainEngine -.->|Future Integration| BTC
    MainEngine -.->|Future Integration| Crypto
    
    style MainEngine fill:#ff9,stroke:#333,stroke-width:3px
    style MM fill:#f9f,stroke:#333,stroke-width:2px
    style BTC fill:#f9f,stroke:#333,stroke-width:2px
    style Crypto fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram**: Experimental features architecture showing isolated modules with external dependencies

The experimental features are completely decoupled from the main trading engine. Each module:
- Has its own configuration and dependencies
- Writes to separate output files
- Connects to different external APIs
- Can be run independently via direct Python execution

**Sources**: [experimental/market_making.py:40-275](), [experimental/btc_agent.py:36-225](), [experimental/crypto_agent_wrapper.py:10-43]()

---

## Market Making Strategy

### Overview

The `MarketMaker` class implements an automated market making algorithm designed for cryptocurrency trading pairs. The system simulates order placement and tracks profit/loss without executing real trades on any exchange.

**Key Characteristics**:
- **Simulation-based**: All orders are simulated, no real capital at risk
- **CSV logging**: Complete trade history written to timestamped CSV files
- **Dual API fallback**: Attempts Coinbase first, falls back to Binance
- **Configurable spreads**: Adjustable spread percentages and order sizes
- **Backtesting support**: Includes `backtest_market_maker()` function for historical analysis

**Sources**: [experimental/market_making.py:40-68](), [experimental/market_making.py:256-275]()

### Configuration Data Model

```mermaid
classDiagram
    class MarketMakingConfig {
        +str trading_pair
        +float total_capital
        +float spread_percentage
        +float order_size_percentage
        +float max_inventory_exposure
        +float rebalance_threshold
        +float min_profit_threshold
    }
    
    class MarketData {
        +float timestamp
        +float best_bid
        +float best_ask
        +float last_price
        +float volume
    }
    
    class MarketMaker {
        +MarketMakingConfig config
        +MarketData market_data
        +Dict current_inventory
        +Dict active_orders
        +str csv_filename
        +fetch_market_data() MarketData
        +calculate_order_size() float
        +simulate_order() Dict
        +market_making_strategy() async
        +run() async
    }
    
    MarketMaker --> MarketMakingConfig
    MarketMaker --> MarketData
```

**Diagram**: MarketMaker class structure with configuration and data models

The `MarketMakingConfig` dataclass defines strategy parameters:
- `trading_pair`: Default "BTC/USDT"
- `total_capital`: Starting capital allocation (default 10,000.0)
- `spread_percentage`: Bid-ask spread (default 0.001 = 0.1%)
- `order_size_percentage`: Size per order as % of capital (default 0.01 = 1%)
- `max_inventory_exposure`: Max position size (default 0.2 = 20%)
- `rebalance_threshold`: Trigger for rebalancing (default 0.1 = 10%)
- `min_profit_threshold`: Minimum profit target (default 0.002 = 0.2%)

**Sources**: [experimental/market_making.py:20-30](), [experimental/market_making.py:32-38]()

### Market Data Fetching

```python
# Dual-source market data with fallback
# Primary: Coinbase API
url = f"https://api.coinbase.com/v2/prices/{trading_pair}/spot"

# Fallback: Binance API  
url = f"https://api.binance.com/api/v3/ticker/price?symbol={trading_pair}"

# Emergency fallback: Simulated data
MarketData(timestamp=time.time(), best_bid=50000.0, 
           best_ask=50100.0, last_price=50050.0, volume=100.0)
```

The `fetch_market_data()` method implements a three-tier fallback strategy defined in [experimental/market_making.py:79-134]():

1. **Coinbase Public API** (no authentication required): Fetches spot price and calculates spread
2. **Binance Public API**: Used if Coinbase fails
3. **Simulated Data**: Hardcoded fallback if both APIs fail

All API calls use `aiohttp.ClientSession` for async operations with 10-second timeouts.

**Sources**: [experimental/market_making.py:79-134]()

### Order Simulation and Logging

The `simulate_order()` method implements virtual order execution:

```mermaid
sequenceDiagram
    participant User
    participant MM as MarketMaker
    participant Inventory as current_inventory
    participant CSV as CSV Log File
    
    User->>MM: simulate_order(type, price, amount)
    
    alt Order Type: BUY
        MM->>MM: Check quote inventory >= price * amount
        alt Sufficient Funds
            MM->>Inventory: base += amount
            MM->>Inventory: quote -= price * amount
            MM->>CSV: Write BUY record
            MM-->>User: Order details with status='filled'
        else Insufficient Funds
            MM-->>User: Empty dict (order rejected)
        end
    else Order Type: SELL
        MM->>MM: Check base inventory >= amount
        alt Sufficient Base Asset
            MM->>Inventory: base -= amount
            MM->>Inventory: quote += price * amount
            MM->>CSV: Write SELL record
            MM-->>User: Order details with status='filled'
        else Insufficient Base Asset
            MM-->>User: Empty dict (order rejected)
        end
    end
```

**Diagram**: Order simulation flow with inventory management

The `current_inventory` dictionary tracks two assets:
- `'base'`: Amount of the base asset (e.g., BTC quantity)
- `'quote'`: Amount of the quote asset (e.g., USDT quantity)

**CSV Output Format**:
Each trade is logged with these fields:
- `timestamp`: Unix timestamp of execution
- `event_type`: "BUY" or "SELL"
- `price`: Execution price
- `amount`: Order size in base asset
- `base_inventory`: Remaining base asset after trade
- `quote_inventory`: Remaining quote asset after trade
- `total_value`: Current portfolio value (base * price + quote)

**Sources**: [experimental/market_making.py:163-219](), [experimental/market_making.py:66-77]()

### Main Trading Loop

The `market_making_strategy()` async method runs the continuous trading loop:

```python
while True:
    # 1. Fetch latest market data
    self.market_data = await self.fetch_market_data()
    
    # 2. Calculate order size based on capital and exposure limits
    order_size = self.calculate_order_size()
    
    # 3. Place buy order below market
    buy_price = self.market_data.best_bid * (1 - self.config.spread_percentage/2)
    self.simulate_order('buy', buy_price, order_size)
    
    # 4. Place sell order above market
    sell_price = self.market_data.best_ask * (1 + self.config.spread_percentage/2)
    self.simulate_order('sell', sell_price, order_size)
    
    # 5. Wait before next iteration (default 5 seconds)
    await asyncio.sleep(5)
```

The order size calculation in [experimental/market_making.py:136-161]() includes risk management:
- Base calculation: `total_capital * order_size_percentage / last_price`
- Maximum limit: `total_capital * max_inventory_exposure / last_price`
- Returns the minimum of these two values to prevent over-exposure

**Sources**: [experimental/market_making.py:221-248](), [experimental/market_making.py:136-161]()

### Backtesting Functionality

The `backtest_market_maker()` function enables historical performance evaluation:

```python
def backtest_market_maker(historical_data_path: str, config: MarketMakingConfig):
    """
    Backtest the market making strategy on historical data.
    
    Args:
        historical_data_path: Path to CSV with historical price data
        config: Market making configuration
        
    Returns:
        Dict: Performance metrics
    """
```

**Backtest Process**:
1. Load historical price data from CSV (expects columns: `close`, etc.)
2. Initialize simulated inventory matching `MarketMakingConfig.total_capital`
3. Iterate through each price bar:
   - Calculate spread-adjusted buy/sell prices
   - Simulate order execution based on available inventory
   - Track all trades
4. Calculate final portfolio value and performance metrics

**Output Metrics**:
- `initial_capital`: Starting capital
- `final_value`: Ending portfolio value
- `total_return_percentage`: (final - initial) / initial * 100
- `total_trades`: Number of simulated orders

**Sources**: [experimental/market_making.py:277-344]()

### Usage Example

```python
# Initialize with custom configuration
config = MarketMakingConfig(
    trading_pair='BTC/USDT',
    total_capital=10000.0,
    spread_percentage=0.001,  # 0.1%
    order_size_percentage=0.01  # 1% per order
)

market_maker = MarketMaker(config)

# Run the strategy (async)
await market_maker.run()
```

Multiple market makers can run concurrently for different trading pairs as shown in [experimental/market_making.py:256-271]().

**Sources**: [experimental/market_making.py:256-275]()

---

## Bitcoin Transaction Monitor

### Overview

The `BTCTransactionMonitor` class provides real-time analysis of Bitcoin blockchain transactions using AI-powered insights. It connects to the Blockchain.info WebSocket API to monitor specific Bitcoin addresses and uses the Swarms Agent framework with OpenAI models to generate analytical reports.

**Key Capabilities**:
- Real-time transaction detection via WebSocket
- AI-powered transaction analysis using GPT-4
- Pattern recognition and risk assessment
- Automatic analysis storage in JSON format
- Graceful shutdown handling

**Sources**: [experimental/btc_agent.py:36-56](), [experimental/btc_agent.py:18-33]()

### Agent Architecture

```mermaid
graph LR
    subgraph "BTCTransactionMonitor System"
        Monitor["BTCTransactionMonitor<br/>━━━━━━━━━━━━<br/>WebSocket Manager<br/>Transaction Handler"]
        
        Agent["Swarms Agent<br/>━━━━━━━━━━━━<br/>agent_name: BTC-Analysis-Agent<br/>max_loops: auto<br/>streaming_on: true"]
        
        State["Agent State<br/>━━━━━━━━━━━━<br/>btc_agent_state.json<br/>Conversation History"]
    end
    
    subgraph "External Services"
        WS["WebSocket API<br/>wss://ws.blockchain.info/inv<br/>Real-time Transaction Feed"]
        
        OpenAI["OpenAI API<br/>model: gpt-4o<br/>Transaction Analysis"]
    end
    
    subgraph "Output"
        JSON["JSON Files<br/>analysis_{tx_hash}.json<br/>━━━━━━━━━━━━<br/>- transaction data<br/>- analysis results<br/>- timestamp"]
        
        Logs["Loguru Logs<br/>Transaction Events<br/>Analysis Results"]
    end
    
    WS -->|"op: utx/tx"| Monitor
    Monitor -->|"analyze_transaction()"| Agent
    Agent -->|LLM API Call| OpenAI
    Agent -->|Analysis Result| Monitor
    Monitor --> JSON
    Monitor --> Logs
    Agent --> State
    
    Monitor -->|"op: addr_sub"| WS
```

**Diagram**: BTCTransactionMonitor system architecture with WebSocket connection and AI agent

The monitor initializes a Swarms `Agent` with specialized configuration:
- `agent_name`: "BTC-Analysis-Agent"
- `system_prompt`: `BTC_AGENT_SYSTEM_PROMPT` (multi-line prompt at [experimental/btc_agent.py:18-33]())
- `llm`: OpenAI GPT-4 model configured with API key from environment
- `max_loops`: "auto" for adaptive reasoning
- `autosave`: True to persist state
- `streaming_on`: True for real-time output
- `saved_state_path`: "btc_agent_state.json"
- `retry_attempts`: 3 for fault tolerance
- `context_length`: 4000 tokens

**Sources**: [experimental/btc_agent.py:36-56]()

### System Prompt Analysis

The `BTC_AGENT_SYSTEM_PROMPT` at [experimental/btc_agent.py:18-33]() instructs the AI agent to analyze:

1. **Transaction Significance**: Value assessment and market context
2. **Pattern Analysis**: Behavioral indicators and anomaly detection
3. **Risk Assessment**: Unusual characteristics and red flags
4. **Network Flow**: Relationship analysis between addresses
5. **Economic Implications**: Market impact evaluation

For each transaction, the agent evaluates:
- Transaction value and market significance
- Historical context of involved addresses
- Unusual patterns or behaviors
- Network flow implications
- Risk indicators and notable characteristics

The agent is instructed to provide "actionable insights in a clear, structured format."

**Sources**: [experimental/btc_agent.py:18-33]()

### WebSocket Connection Management

```mermaid
sequenceDiagram
    participant User
    participant Monitor as BTCTransactionMonitor
    participant WS as WebSocket Connection
    participant Blockchain as blockchain.info
    
    User->>Monitor: monitor_address(address)
    Monitor->>Monitor: Set monitored_address
    Monitor->>Monitor: Setup signal handlers
    
    Monitor->>WS: Create WebSocketApp
    Monitor->>WS: Start ws_thread (daemon)
    
    WS->>Blockchain: Connect wss://ws.blockchain.info/inv
    Blockchain-->>WS: Connection established
    
    WS->>Monitor: _on_open() callback
    Monitor->>WS: Send {"op":"addr_sub", "addr":"..."}
    
    loop Real-time Monitoring
        Blockchain->>WS: Transaction message
        WS->>Monitor: _on_message() callback
        Monitor->>Monitor: Parse JSON data
        
        alt Address matches monitored
            Monitor->>Monitor: analyze_transaction()
            Monitor->>Monitor: _store_analysis()
            Monitor->>User: Log analysis results
        else Address not matched
            Monitor->>Monitor: Ignore
        end
    end
    
    User->>Monitor: SIGINT/SIGTERM
    Monitor->>WS: Close connection
    WS->>Blockchain: Disconnect
    Monitor-->>User: Shutdown complete
```

**Diagram**: WebSocket connection lifecycle and message handling flow

The WebSocket connection is managed through callback methods:

- **`_on_open(ws)`** [experimental/btc_agent.py:149-157](): Sends subscription message to monitor specific address
- **`_on_message(ws, message)`** [experimental/btc_agent.py:93-136](): Parses incoming transactions and triggers analysis
- **`_on_error(ws, error)`** [experimental/btc_agent.py:138-140](): Logs WebSocket errors
- **`_on_close(ws, ...)`** [experimental/btc_agent.py:142-147](): Attempts automatic reconnection if still running

The subscription message format:
```json
{
    "op": "addr_sub",
    "addr": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"
}
```

**Sources**: [experimental/btc_agent.py:149-167](), [experimental/btc_agent.py:93-136]()

### Transaction Analysis Pipeline

The `analyze_transaction()` method at [experimental/btc_agent.py:58-91]() processes incoming transaction data:

**Input Data Structure**:
```python
tx_data = {
    'hash': 'transaction_hash_string',
    'time': unix_timestamp,
    'out': [{'value': satoshi_amount, 'addr': 'address'}, ...],
    'inputs': [{'prev_out': {'addr': 'address', 'value': amount}}, ...]
}
```

**Processing Steps**:
1. Calculate total transaction value in BTC: `sum(out['value']) / 100000000.0`
2. Extract metadata: hash, timestamp, input/output counts
3. Format analysis prompt with transaction details
4. Invoke Swarms agent: `self.agent.run(analysis_prompt)`
5. Return analysis string

**Analysis Prompt Format**:
```
New Bitcoin transaction detected:
Transaction Hash: {hash}
Time: {formatted_datetime}
Value: {value_btc} BTC
Inputs: {input_count}
Outputs: {output_count}

Please analyze this transaction focusing on:
1. Transaction significance
2. Pattern recognition
3. Risk indicators
4. Network flow implications
5. Notable characteristics
```

**Sources**: [experimental/btc_agent.py:58-91]()

### Storage and Logging

The `_store_analysis()` method at [experimental/btc_agent.py:169-183]() persists analysis results:

**Output File Format**: `analysis_{tx_hash}.json`

**JSON Structure**:
```json
{
    "transaction": {
        "hash": "...",
        "time": 1234567890,
        "out": [...],
        "inputs": [...]
    },
    "analysis": "AI-generated analysis text...",
    "timestamp": "2025-03-05T11:31:00.123456"
}
```

The system uses Loguru for comprehensive logging throughout:
- Transaction detection events
- Analysis generation progress
- Error conditions
- WebSocket connection status

**Sources**: [experimental/btc_agent.py:169-183]()

### Usage and Execution

```python
# Initialize monitor
btc_monitor = BTCTransactionMonitor()

# Monitor a specific Bitcoin address
address = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"  # Satoshi's genesis address
btc_monitor.monitor_address(address)

# The monitor runs until interrupted (Ctrl+C)
```

The `monitor_address()` method at [experimental/btc_agent.py:185-211]() handles:
- Setting the monitored address
- Configuring signal handlers for `SIGINT` and `SIGTERM`
- Starting the WebSocket thread as a daemon
- Keeping the main thread alive with `signal.pause()`

**Graceful Shutdown**:
The `_handle_shutdown()` method at [experimental/btc_agent.py:213-217]() ensures clean termination by calling `stop()` and exiting.

**Sources**: [experimental/btc_agent.py:185-225](), [experimental/btc_agent.py:227-239]()

---

## Crypto Agent Wrapper

### Overview

The `CryptoAgentWrapper` class provides a simplified interface for cryptocurrency analysis by wrapping the `CryptoAgent` from an external package. It integrates with the Swarms Agent framework to analyze cryptocurrency data using AI.

**Purpose**: Abstract away the complexity of crypto analysis by providing a single-method interface (`run()`) that handles agent initialization, model configuration, and analysis execution.

**Sources**: [experimental/crypto_agent_wrapper.py:10-43]()

### Class Structure

```mermaid
classDiagram
    class CryptoAgentWrapper {
        -str api_key
        -OpenAIChat model
        -Agent input_agent
        -CryptoAgent crypto_analyzer
        +__init__()
        +run(coin_id, analysis_prompt) str
    }
    
    class OpenAIChat {
        +str openai_api_key
        +str model_name
        +float temperature
    }
    
    class Agent {
        +str agent_name
        +str system_prompt
        +OpenAIChat llm
        +int max_loops
        +bool autosave
        +bool verbose
        +str saved_state_path
        +int retry_attempts
        +int context_length
    }
    
    class CryptoAgent {
        +Agent agent
        +bool autosave
        +run(coin_ids, prompt) str
    }
    
    CryptoAgentWrapper --> OpenAIChat
    CryptoAgentWrapper --> Agent
    CryptoAgentWrapper --> CryptoAgent
    Agent --> OpenAIChat
    CryptoAgent --> Agent
```

**Diagram**: CryptoAgentWrapper composition with external dependencies

**Sources**: [experimental/crypto_agent_wrapper.py:10-34]()

### Initialization and Configuration

The `__init__()` method at [experimental/crypto_agent_wrapper.py:11-34]() sets up the complete agent stack:

**Model Configuration**:
```python
self.model = OpenAIChat(
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    model_name="gpt-4o-mini",
    temperature=0.1
)
```
- Uses GPT-4o-mini for cost-effective analysis
- Low temperature (0.1) for deterministic responses
- API key loaded from environment variable

**Agent Configuration**:
```python
self.input_agent = Agent(
    agent_name="Crypto-Analysis-Agent",
    system_prompt=CRYPTO_AGENT_SYS_PROMPT,  # Imported from cryptoagent.prompts
    llm=self.model,
    max_loops=1,  # Single-pass analysis
    autosave=True,
    dashboard=False,
    verbose=True,
    dynamic_temperature_enabled=True,
    saved_state_path="crypto_agent.json",
    user_name="swarms_corp",
    retry_attempts=1,
    context_length=10000
)
```

**CryptoAgent Initialization**:
```python
self.crypto_analyzer = CryptoAgent(
    agent=self.input_agent,
    autosave=True
)
```

The `CRYPTO_AGENT_SYS_PROMPT` is imported from the external `cryptoagent.prompts` module and contains instructions for cryptocurrency analysis.

**Sources**: [experimental/crypto_agent_wrapper.py:11-34]()

### Analysis Execution

The `run()` method provides a simplified interface:

```python
def run(self, coin_id: str, analysis_prompt: str) -> str:
    """
    Run cryptocurrency analysis
    
    Args:
        coin_id: Cryptocurrency identifier (e.g., "bitcoin", "ethereum")
        analysis_prompt: Natural language analysis request
        
    Returns:
        Analysis summary as string
    """
    summaries = self.crypto_analyzer.run(
        [coin_id],
        analysis_prompt,
        # real_time=True,  # Commented out in current implementation
    )
    return summaries
```

**Usage Example** (commented in source):
```python
crypto_agent_wrapper = CryptoAgentWrapper()
coin_ids = ["bitcoin", "ethereum"]
analysis_prompt = "Conduct a thorough analysis of the following coins:"
summaries = crypto_agent_wrapper.run(coin_ids[0], analysis_prompt)
print(summaries)
```

The method delegates to `CryptoAgent.run()` which handles:
- Fetching on-chain data for specified coins
- Processing the data through the AI agent
- Generating analysis summaries
- Saving state to "crypto_agent.json"

**Sources**: [experimental/crypto_agent_wrapper.py:36-43]()

### Integration with External Package

The wrapper depends on the `cryptoagent` package (not part of AutoHedge core):
- `from cryptoagent.main import CryptoAgent` at [experimental/crypto_agent_wrapper.py:6]()
- `from cryptoagent.prompts import CRYPTO_AGENT_SYS_PROMPT` at [experimental/crypto_agent_wrapper.py:7]()

This external dependency must be installed separately and is not listed in the main AutoHedge `requirements.txt` or `pyproject.toml`.

**Sources**: [experimental/crypto_agent_wrapper.py:1-8]()

---

## Integration Considerations

### Current Status

All experimental features are **standalone modules** with no integration into the main AutoHedge system. They can be executed independently but are not accessible through the `AutoHedge` class or REST API.

**Isolation Level**:
```mermaid
graph TB
    subgraph "Production System"
        API["AutoHedgeAPI<br/>api/api.py"]
        Core["AutoHedge<br/>autohedge/main.py"]
        API --> Core
    end
    
    subgraph "Experimental - No Integration"
        MM["MarketMaker"]
        BTC["BTCTransactionMonitor"]
        Crypto["CryptoAgentWrapper"]
    end
    
    Core -.->|"Not Connected"| MM
    Core -.->|"Not Connected"| BTC
    Core -.->|"Not Connected"| Crypto
    
    API -.->|"Not Accessible"| MM
    API -.->|"Not Accessible"| BTC
    API -.->|"Not Accessible"| Crypto
    
    style Core fill:#9f9,stroke:#333,stroke-width:2px
    style API fill:#9f9,stroke:#333,stroke-width:2px
    style MM fill:#faa,stroke:#333,stroke-width:2px
    style BTC fill:#faa,stroke:#333,stroke-width:2px
    style Crypto fill:#faa,stroke:#333,stroke-width:2px
```

**Diagram**: Isolation of experimental features from production system

**Sources**: [experimental/market_making.py:256-275](), [experimental/btc_agent.py:227-239](), [experimental/crypto_agent_wrapper.py:45-52]()

### Execution Methods

Each experimental feature must be run as a standalone Python script:

**Market Maker**:
```bash
python experimental/market_making.py
```
Runs multiple market makers concurrently as defined in `main()` at [experimental/market_making.py:256-271]().

**Bitcoin Monitor**:
```bash
python experimental/btc_agent.py
```
Starts WebSocket connection and monitors hardcoded address at [experimental/btc_agent.py:227-239]().

**Crypto Wrapper**:
The wrapper has no direct execution entry point. It must be imported and used in a separate script:
```python
from experimental.crypto_agent_wrapper import CryptoAgentWrapper

wrapper = CryptoAgentWrapper()
result = wrapper.run("bitcoin", "Analyze this cryptocurrency")
```

**Sources**: [experimental/market_making.py:273-275](), [experimental/btc_agent.py:241-243]()

### Data Persistence

Each experimental feature uses different persistence mechanisms:

| Feature | Storage Type | File Pattern | Format |
|---------|--------------|--------------|--------|
| MarketMaker | CSV logs | `market_making_{pair}_{timestamp}.csv` | Trade records |
| BTCTransactionMonitor | JSON analysis | `analysis_{tx_hash}.json` | Transaction + AI analysis |
| BTCTransactionMonitor | Agent state | `btc_agent_state.json` | Conversation history |
| CryptoAgentWrapper | Agent state | `crypto_agent.json` | Analysis state |

**Trade Log Example** (from [logs/trades_20250305_193100.csv]()):
```csv
2025-03-05 11:31:00.f,BTCUSDT,BUY,Price:859.7183017603039,Quantity:4.451135992833031,PnL:0
2025-03-05 11:31:00.f,BTCUSDT,SELL,Price:859.8902626167416,Quantity:4.921997762526216,PnL:0.8463909506281353
```

All files are written to the current working directory when scripts are executed.

**Sources**: [experimental/market_making.py:66-77](), [experimental/btc_agent.py:169-183](), [logs/trades_20250305_193100.csv:1-10]()

### Dependencies and Requirements

**MarketMaker** dependencies:
- `aiohttp`: Async HTTP client for API calls
- `pandas`: Data manipulation for backtesting
- `numpy`: Numerical operations
- `loguru`: Logging
- `websockets`: (imported but not used in current implementation)

**BTCTransactionMonitor** dependencies:
- `swarm_models`: OpenAI model wrapper
- `swarms`: Agent framework
- `websocket`: WebSocket client for blockchain.info
- `loguru`: Logging

**CryptoAgentWrapper** dependencies:
- `swarm_models`: OpenAI model wrapper
- `swarms`: Agent framework
- `cryptoagent`: External crypto analysis package (not in core requirements)

None of these dependencies are explicitly listed in the main [pyproject.toml]() for AutoHedge, indicating these features are truly experimental and not part of the production dependency tree.

**Sources**: [experimental/market_making.py:1-18](), [experimental/btc_agent.py:1-11](), [experimental/crypto_agent_wrapper.py:1-8]()

### Future Integration Paths

To integrate these features into the main AutoHedge system, several architectural changes would be needed:

**Potential Integration Architecture**:
```mermaid
graph TB
    subgraph "Enhanced AutoHedge System - Future State"
        Main["AutoHedge Class<br/>Enhanced with Strategy Selection"]
        
        Strategy["Strategy Interface<br/>execute(task) -> Output"]
        
        MultiAgent["Multi-Agent Strategy<br/>Current Implementation"]
        MarketMaking["Market Making Strategy<br/>From MarketMaker"]
        CryptoStrategy["Crypto Analysis Strategy<br/>From CryptoAgentWrapper"]
    end
    
    subgraph "Supporting Services"
        Monitor["Transaction Monitor<br/>Background Service<br/>From BTCTransactionMonitor"]
    end
    
    subgraph "API Extensions"
        NewRoutes["New API Endpoints<br/>/market-making/start<br/>/market-making/status<br/>/crypto/analyze<br/>/btc/monitor"]
    end
    
    Main --> Strategy
    Strategy --> MultiAgent
    Strategy --> MarketMaking
    Strategy --> CryptoStrategy
    
    Main -.->|"Notify"| Monitor
    
    NewRoutes --> MarketMaking
    NewRoutes --> CryptoStrategy
    NewRoutes --> Monitor
```

**Diagram**: Potential future integration architecture with strategy pattern

**Required Changes**:
1. Create strategy interface in core system
2. Refactor experimental classes to implement interface
3. Add configuration to select active strategies
4. Extend API with new endpoints
5. Add dependency management for experimental features
6. Implement proper error handling and monitoring

**Sources**: Analysis based on [autohedge/main.py]() and experimental module structure

---

## Conclusion

The experimental features demonstrate potential extensions to AutoHedge's capabilities in cryptocurrency markets and blockchain analysis. Currently isolated from the production system, these modules provide:

- **Market making simulation** for strategy development and backtesting
- **Real-time blockchain monitoring** with AI-powered transaction analysis
- **Cryptocurrency analysis** through a simplified wrapper interface

All features are in active development and require manual execution. Integration into the main AutoHedge pipeline would require significant architectural work to maintain system stability while adding these new capabilities.

For questions about integrating experimental features, refer to the main system architecture documentation at [Architecture Overview](#3.1).

**Sources**: [experimental/market_making.py:1-352](), [experimental/btc_agent.py:1-243](), [experimental/crypto_agent_wrapper.py:1-52]()

---

# Page: Market Making Strategy

# Market Making Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/market_making.py](experimental/market_making.py)
- [logs/trades_20250305_193100.csv](logs/trades_20250305_193100.csv)
- [logs/trades_20250305_193129.csv](logs/trades_20250305_193129.csv)

</details>



## Purpose and Scope

The Market Making Strategy is an experimental automated cryptocurrency market-making system that provides liquidity by continuously placing buy and sell orders around the current market price. This implementation simulates order execution without connecting to real trading APIs, making it suitable for strategy development, testing, and backtesting.

**Note**: This is an experimental feature located in the `experimental/` directory and is not integrated with the main AutoHedge multi-agent trading system (see [Core Trading System](#3)). For brokerage integration capabilities, see [Brokerage Integration Tools](#6).

**Sources**: [experimental/market_making.py:1-274]()

---

## System Architecture

The market-making system consists of three primary components: configuration management, market data acquisition, and order simulation. The `MarketMaker` class orchestrates these components through an asynchronous event loop.

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["MarketMakingConfig<br/>────────────<br/>trading_pair<br/>total_capital<br/>spread_percentage<br/>order_size_percentage<br/>max_inventory_exposure<br/>rebalance_threshold<br/>min_profit_threshold"]
    end
    
    subgraph "Core Engine"
        MM["MarketMaker<br/>────────────<br/>__init__()<br/>market_making_strategy()<br/>run()"]
        
        State["Trading State<br/>────────────<br/>current_inventory<br/>active_orders"]
    end
    
    subgraph "Data Acquisition"
        Fetch["fetch_market_data()<br/>────────────<br/>Coinbase API<br/>Binance API (fallback)<br/>Simulated (fallback)"]
        
        MktData["MarketData<br/>────────────<br/>timestamp<br/>best_bid<br/>best_ask<br/>last_price<br/>volume"]
    end
    
    subgraph "Order Management"
        CalcSize["calculate_order_size()<br/>────────────<br/>Risk-adjusted sizing"]
        
        SimOrder["simulate_order()<br/>────────────<br/>type: buy/sell<br/>price<br/>amount"]
    end
    
    subgraph "Persistence"
        CSV["CSV Log File<br/>────────────<br/>timestamp<br/>event_type<br/>price/amount<br/>inventory<br/>total_value"]
        
        Logger["Loguru Logger<br/>────────────<br/>market_maker.log<br/>10MB rotation"]
    end
    
    Config --> MM
    MM --> State
    MM --> Fetch
    Fetch --> MktData
    MktData --> CalcSize
    CalcSize --> SimOrder
    SimOrder --> State
    SimOrder --> CSV
    MM --> Logger
    
    style MM fill:#f9f9f9
    style Config fill:#f0f0f0
    style SimOrder fill:#f0f0f0
```

**Architecture Details**:
- The `MarketMaker` class maintains trading state including base/quote inventory
- Configuration is immutable after initialization via `MarketMakingConfig` dataclass
- Order execution is fully simulated with no external API calls for trading
- All trades are logged to CSV with complete state snapshots

**Sources**: [experimental/market_making.py:19-67](), [experimental/market_making.py:221-254]()

---

## Configuration System

The market-making strategy is controlled through the `MarketMakingConfig` dataclass, which defines all operational parameters. Configuration is validated at initialization and cannot be modified during runtime.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `trading_pair` | `str` | `'BTC/USDT'` | Trading pair symbol (e.g., 'BTC/USDT', 'ETH/USDT') |
| `total_capital` | `float` | `10000.0` | Total capital allocated for market making |
| `spread_percentage` | `float` | `0.001` | Bid-ask spread as decimal (0.1% = 0.001) |
| `order_size_percentage` | `float` | `0.01` | Order size as percentage of total capital (1% = 0.01) |
| `max_inventory_exposure` | `float` | `0.2` | Maximum inventory exposure limit (20% = 0.2) |
| `rebalance_threshold` | `float` | `0.1` | Deviation threshold triggering rebalance (10% = 0.1) |
| `min_profit_threshold` | `float` | `0.002` | Minimum profit target per trade (0.2% = 0.002) |

### Configuration Example

```python
# Basic configuration for BTC market making
config = MarketMakingConfig(
    trading_pair='BTC/USDT',
    total_capital=10000.0,
    spread_percentage=0.001,    # 0.1% spread
    order_size_percentage=0.01, # 1% per order
    max_inventory_exposure=0.2  # Max 20% in BTC
)

# Initialize market maker
mm = MarketMaker(config)
```

**Sources**: [experimental/market_making.py:19-30](), [experimental/market_making.py:43-50]()

---

## Market Data Integration

The system acquires real-time market data from multiple free APIs with automatic fallback mechanisms. No API keys are required for data access.

```mermaid
graph LR
    subgraph "Primary Source"
        Coinbase["Coinbase API<br/>────────────<br/>GET /v2/prices/<br/>:pair/spot"]
    end
    
    subgraph "Fallback Source"
        Binance["Binance API<br/>────────────<br/>GET /api/v3/ticker/<br/>price?symbol="]
    end
    
    subgraph "Final Fallback"
        Sim["Simulated Data<br/>────────────<br/>Fixed prices<br/>BTC: 50050"]
    end
    
    FetchMethod["fetch_market_data()"]
    
    FetchMethod --> Coinbase
    Coinbase -->|HTTP 200| MktData["MarketData<br/>────────────<br/>last_price<br/>best_bid<br/>best_ask<br/>timestamp"]
    Coinbase -->|Error| Binance
    Binance -->|HTTP 200| MktData
    Binance -->|Error| Sim
    Sim --> MktData
    
    style FetchMethod fill:#f9f9f9
```

### Data Acquisition Process

The `fetch_market_data()` method implements a three-tier fallback strategy:

1. **Primary**: Coinbase public ticker API ([experimental/market_making.py:86-103]())
   - Endpoint: `https://api.coinbase.com/v2/prices/{pair}/spot`
   - No authentication required
   - Returns spot price only

2. **Fallback**: Binance public ticker API ([experimental/market_making.py:108-123]())
   - Endpoint: `https://api.binance.com/api/v3/ticker/price?symbol={symbol}`
   - No authentication required
   - More reliable for high-frequency updates

3. **Final Fallback**: Simulated market data ([experimental/market_making.py:127-134]())
   - Used when both APIs fail
   - Fixed prices: BTC @ 50050 USDT
   - Enables offline development/testing

### Bid-Ask Spread Calculation

Since free APIs typically provide only last price, the system calculates synthetic bid/ask prices:

```python
spread = last_price * config.spread_percentage
best_bid = last_price - spread/2
best_ask = last_price + spread/2
```

**Sources**: [experimental/market_making.py:79-134]()

---

## Order Simulation Engine

The `simulate_order()` method provides a complete order execution simulation without connecting to real exchanges. All order logic, inventory management, and P&L calculation are performed locally.

### Order Execution Flow

```mermaid
graph TB
    Start["simulate_order()<br/>────────────<br/>type: buy/sell<br/>price<br/>amount"]
    
    GenID["Generate Order ID<br/>────────────<br/>sim_{timestamp_ms}"]
    
    CheckType{"Order Type"}
    
    Buy["Buy Order<br/>────────────<br/>Check quote inventory"]
    Sell["Sell Order<br/>────────────<br/>Check base inventory"]
    
    BuyValid{"quote >= price * amount"}
    SellValid{"base >= amount"}
    
    ExecBuy["Execute Buy<br/>────────────<br/>base += amount<br/>quote -= price * amount"]
    
    ExecSell["Execute Sell<br/>────────────<br/>base -= amount<br/>quote += price * amount"]
    
    InsufficientFunds["Log Warning<br/>────────────<br/>Return empty dict"]
    
    LogCSV["Write to CSV<br/>────────────<br/>timestamp, type, price<br/>amount, inventory<br/>total_value"]
    
    Return["Return Order Details<br/>────────────<br/>order_id, type<br/>price, amount<br/>status: filled"]
    
    Start --> GenID
    GenID --> CheckType
    CheckType -->|buy| Buy
    CheckType -->|sell| Sell
    
    Buy --> BuyValid
    Sell --> SellValid
    
    BuyValid -->|Yes| ExecBuy
    BuyValid -->|No| InsufficientFunds
    SellValid -->|Yes| ExecSell
    SellValid -->|No| InsufficientFunds
    
    ExecBuy --> LogCSV
    ExecSell --> LogCSV
    LogCSV --> Return
    
    style Start fill:#f9f9f9
    style Return fill:#f0f0f0
```

### Inventory Management

The system maintains a two-asset inventory model:

- **Base Asset**: The cryptocurrency being traded (e.g., BTC)
- **Quote Asset**: The currency used for pricing (e.g., USDT)

Initial state ([experimental/market_making.py:57-60]()):
```python
self.current_inventory = {
    'base': 0.0,                    # Start with 0 BTC
    'quote': config.total_capital   # Start with full USDT capital
}
```

### Order Validation

**Buy Orders** ([experimental/market_making.py:177-185]()):
- Requires sufficient quote currency: `inventory['quote'] >= price * amount`
- Updates inventory: base increases, quote decreases
- Logs successful execution

**Sell Orders** ([experimental/market_making.py:187-195]()):
- Requires sufficient base asset: `inventory['base'] >= amount`
- Updates inventory: base decreases, quote increases
- Logs successful execution

### CSV Logging Format

Each order writes a row to CSV with these fields ([experimental/market_making.py:198-211]()):

| Field | Description |
|-------|-------------|
| `timestamp` | Unix timestamp of execution |
| `event_type` | 'BUY' or 'SELL' |
| `price` | Execution price |
| `amount` | Order quantity |
| `base_inventory` | Base asset balance after trade |
| `quote_inventory` | Quote asset balance after trade |
| `total_value` | Total portfolio value in quote currency |

**Sources**: [experimental/market_making.py:163-219]()

---

## Risk Management

The system implements multiple risk controls to prevent excessive exposure and ensure sustainable operation.

### Position Sizing Algorithm

The `calculate_order_size()` method determines order quantities using a two-stage risk calculation:

```mermaid
graph TB
    Start["calculate_order_size()"]
    
    CalcTV["Calculate Total Value<br/>────────────<br/>total_value = base * last_price + quote"]
    
    BaseSize["Calculate Base Size<br/>────────────<br/>base_size = total_capital * order_size_percentage / last_price"]
    
    MaxSize["Calculate Max Size<br/>────────────<br/>max_size = total_capital * max_inventory_exposure / last_price"]
    
    MinFunc["Return Minimum<br/>────────────<br/>min(base_size, max_size)"]
    
    Start --> CalcTV
    CalcTV --> BaseSize
    BaseSize --> MaxSize
    MaxSize --> MinFunc
    
    style Start fill:#f9f9f9
    style MinFunc fill:#f0f0f0
```

### Risk Parameters

**Order Size Calculation** ([experimental/market_making.py:136-161]()):

1. **Base Order Size**: `order_size = total_capital * order_size_percentage / last_price`
   - Default: 1% of total capital per order
   - Example: With $10,000 capital and BTC @ $50,000: `10000 * 0.01 / 50000 = 0.002 BTC`

2. **Maximum Position Size**: `max_size = total_capital * max_inventory_exposure / last_price`
   - Default: 20% maximum inventory exposure
   - Example: With $10,000 capital: Maximum 0.04 BTC position

3. **Final Order Size**: `min(order_size, max_size)`
   - Ensures no single order exceeds exposure limit
   - Prevents concentration risk

### Risk Controls Summary

| Control | Parameter | Purpose |
|---------|-----------|---------|
| Order Size Limit | `order_size_percentage` | Controls capital per trade |
| Inventory Limit | `max_inventory_exposure` | Prevents overexposure to base asset |
| Spread Control | `spread_percentage` | Ensures profitable bid-ask spread |
| Profit Threshold | `min_profit_threshold` | Minimum acceptable return per trade |
| Rebalance Trigger | `rebalance_threshold` | Maintains balanced inventory |

**Sources**: [experimental/market_making.py:136-161]()

---

## Market Making Strategy Loop

The core strategy executes continuously through an asynchronous loop, placing symmetric buy and sell orders around the market price.

```mermaid
graph TB
    Start["market_making_strategy()"]
    
    Loop["Infinite Loop<br/>────────────<br/>while True"]
    
    Fetch["Fetch Market Data<br/>────────────<br/>await fetch_market_data()"]
    
    CalcSize["Calculate Order Size<br/>────────────<br/>calculate_order_size()"]
    
    CalcBuy["Calculate Buy Price<br/>────────────<br/>buy_price = best_bid * (1 - spread_percentage/2)"]
    
    PlaceBuy["Simulate Buy Order<br/>────────────<br/>simulate_order('buy', buy_price, size)"]
    
    CalcSell["Calculate Sell Price<br/>────────────<br/>sell_price = best_ask * (1 + spread_percentage/2)"]
    
    PlaceSell["Simulate Sell Order<br/>────────────<br/>simulate_order('sell', sell_price, size)"]
    
    Sleep["Wait Interval<br/>────────────<br/>await asyncio.sleep(5)"]
    
    Error["Error Handler<br/>────────────<br/>Log error<br/>sleep(10)"]
    
    Start --> Loop
    Loop --> Fetch
    Fetch -->|Success| CalcSize
    Fetch -->|Exception| Error
    
    CalcSize --> CalcBuy
    CalcBuy --> PlaceBuy
    PlaceBuy --> CalcSell
    CalcSell --> PlaceSell
    PlaceSell --> Sleep
    
    Error --> Sleep
    Sleep --> Loop
    
    style Start fill:#f9f9f9
    style Loop fill:#f0f0f0
```

### Strategy Execution Details

**Order Placement Logic** ([experimental/market_making.py:221-247]()):

1. **Buy Orders**: Placed below current bid
   - Price: `best_bid * (1 - spread_percentage/2)`
   - Example: If bid = $50,000 and spread = 0.1%, buy @ $49,975

2. **Sell Orders**: Placed above current ask
   - Price: `best_ask * (1 + spread_percentage/2)`
   - Example: If ask = $50,100 and spread = 0.1%, sell @ $50,125

3. **Execution Frequency**: 5-second intervals (configurable)
4. **Error Recovery**: 10-second pause on exceptions

### Strategy Parameters

The strategy behavior is controlled by configuration:

- **`spread_percentage`**: Determines order placement distance from market
- **`order_size_percentage`**: Controls trade size
- **Trading frequency**: Fixed at 5 seconds ([experimental/market_making.py:243]())
- **Error retry**: 10-second backoff ([experimental/market_making.py:247]())

### Multi-Pair Support

The system supports running multiple market makers concurrently:

```python
configs = [
    MarketMakingConfig(trading_pair='BTC/USDT', total_capital=10000.0),
    MarketMakingConfig(trading_pair='ETH/USDT', total_capital=5000.0)
]

async def run_market_makers():
    market_makers = [MarketMaker(config) for config in configs]
    await asyncio.gather(*[mm.run() for mm in market_makers])
```

**Sources**: [experimental/market_making.py:221-254](), [experimental/market_making.py:256-274]()

---

## Backtesting Framework

The system includes a complete backtesting engine that evaluates strategy performance on historical price data without requiring live market conditions.

### Backtest Architecture

```mermaid
graph TB
    Start["backtest_market_maker()<br/>────────────<br/>historical_data_path<br/>config"]
    
    LoadCSV["Load Historical Data<br/>────────────<br/>pd.read_csv()"]
    
    InitState["Initialize State<br/>────────────<br/>base: 0.0<br/>quote: total_capital<br/>trades: []"]
    
    IterRows["Iterate Price Rows<br/>────────────<br/>for _, row in df.iterrows()"]
    
    CalcPrices["Calculate Prices<br/>────────────<br/>spread = price * spread_percentage<br/>buy_price = price - spread/2<br/>sell_price = price + spread/2"]
    
    CalcSize["Calculate Order Size<br/>────────────<br/>size = capital * order_size_pct / price"]
    
    SimBuy["Simulate Buy<br/>────────────<br/>if quote >= buy_price * size:<br/>  base += size<br/>  quote -= buy_price * size"]
    
    SimSell["Simulate Sell<br/>────────────<br/>if base >= size:<br/>  base -= size<br/>  quote += sell_price * size"]
    
    LogTrade["Log Trade<br/>────────────<br/>trades.append({<br/>  type, price, amount<br/>})"]
    
    CalcMetrics["Calculate Metrics<br/>────────────<br/>final_value = base * last_price + quote<br/>return_pct = (final_value - capital) / capital<br/>total_trades = len(trades)"]
    
    Return["Return Results<br/>────────────<br/>initial_capital<br/>final_value<br/>total_return_percentage<br/>total_trades"]
    
    Start --> LoadCSV
    LoadCSV --> InitState
    InitState --> IterRows
    IterRows --> CalcPrices
    CalcPrices --> CalcSize
    CalcSize --> SimBuy
    SimBuy --> SimSell
    SimSell --> LogTrade
    LogTrade --> IterRows
    IterRows -->|Complete| CalcMetrics
    CalcMetrics --> Return
    
    style Start fill:#f9f9f9
    style Return fill:#f0f0f0
```

### Backtest Implementation

The `backtest_market_maker()` function ([experimental/market_making.py:277-343]()) performs historical simulation:

**Input Requirements**:
- CSV file with historical price data
- Required column: `close` (closing price)
- `MarketMakingConfig` object

**Backtest Process**:

1. **Load Historical Data** ([experimental/market_making.py:289]()):
   ```python
   df = pd.read_csv(historical_data_path)
   ```

2. **Initialize Inventory** ([experimental/market_making.py:292-296]()):
   - Base asset: 0.0
   - Quote asset: Total capital from config

3. **Simulate Each Price Point** ([experimental/market_making.py:302-330]()):
   - Calculate buy/sell prices with configured spread
   - Determine order size based on capital allocation
   - Execute buy if sufficient quote currency
   - Execute sell if sufficient base asset
   - Track all trades

4. **Calculate Performance** ([experimental/market_making.py:332-342]()):
   - Final portfolio value
   - Total return percentage
   - Trade count

### Performance Metrics

| Metric | Calculation | Description |
|--------|-------------|-------------|
| `initial_capital` | From config | Starting capital |
| `final_value` | `base * last_price + quote` | Final portfolio value |
| `total_return_percentage` | `((final - initial) / initial) * 100` | Percentage return |
| `total_trades` | `len(trades)` | Number of executed trades |

### Backtest Example

```python
# Run backtest on historical data
results = backtest_market_maker(
    historical_data_path='historical_prices.csv',
    config=MarketMakingConfig(
        trading_pair='BTC/USDT',
        total_capital=10000.0,
        spread_percentage=0.001,
        order_size_percentage=0.01
    )
)

# Output example:
# {
#   'initial_capital': 10000.0,
#   'final_value': 10523.45,
#   'total_return_percentage': 5.23,
#   'total_trades': 1247
# }
```

**Sources**: [experimental/market_making.py:276-352]()

---

## Usage Examples

### Basic Market Maker Initialization

```python
from experimental.market_making import MarketMaker, MarketMakingConfig

# Create configuration
config = MarketMakingConfig(
    trading_pair='BTC/USDT',
    total_capital=10000.0,
    spread_percentage=0.001,
    order_size_percentage=0.01,
    max_inventory_exposure=0.2
)

# Initialize market maker
mm = MarketMaker(config)

# Run strategy
import asyncio
asyncio.run(mm.run())
```

### Multi-Pair Market Making

Running multiple market makers concurrently ([experimental/market_making.py:256-274]()):

```python
import asyncio
from experimental.market_making import MarketMaker, MarketMakingConfig

# Define configurations for multiple pairs
configs = [
    MarketMakingConfig(
        trading_pair='BTC/USDT',
        total_capital=10000.0,
        spread_percentage=0.001
    ),
    MarketMakingConfig(
        trading_pair='ETH/USDT',
        total_capital=5000.0,
        spread_percentage=0.0015
    ),
    MarketMakingConfig(
        trading_pair='BNB/USDT',
        total_capital=3000.0,
        spread_percentage=0.002
    )
]

# Run all market makers concurrently
async def run_market_makers():
    market_makers = [MarketMaker(config) for config in configs]
    await asyncio.gather(*[mm.run() for mm in market_makers])

asyncio.run(run_market_makers())
```

### Backtesting Historical Performance

```python
from experimental.market_making import backtest_market_maker, MarketMakingConfig
import json

# Run backtest
results = backtest_market_maker(
    historical_data_path='historical_prices.csv',
    config=MarketMakingConfig(
        trading_pair='BTC/USDT',
        total_capital=10000.0,
        spread_percentage=0.001,
        order_size_percentage=0.01,
        max_inventory_exposure=0.2
    )
)

# Display results
print(json.dumps(results, indent=2))
```

### CSV Output Analysis

The system generates timestamped CSV files ([experimental/market_making.py:66-77]()) with this naming pattern:
```
market_making_BTC/USDT_20250305_193100.csv
```

CSV structure:
```csv
timestamp,event_type,price,amount,base_inventory,quote_inventory,total_value
1709655060.123,BUY,859.7183,4.4511,4.4511,6163.24,10000.00
1709655060.456,SELL,859.8902,4.9219,0.0000,10237.89,10237.89
```

**Sources**: [experimental/market_making.py:40-78](), [experimental/market_making.py:256-274](), [experimental/market_making.py:346-352]()

---

## Logging and Monitoring

The system implements dual logging: structured CSV files for trade data and text logs for operational events.

### Log File Configuration

**Trade Logs** ([experimental/market_making.py:66-77]()):
- Filename format: `market_making_{pair}_{timestamp}.csv`
- Contains: All simulated trades with full state snapshots
- Fields: timestamp, event_type, price, amount, base_inventory, quote_inventory, total_value

**System Logs** ([experimental/market_making.py:54]()):
- Filename: `market_maker.log`
- Rotation: 10 MB file size
- Library: Loguru
- Levels: INFO, WARNING, ERROR

### Logged Events

| Event Type | Log Level | Description |
|------------|-----------|-------------|
| Buy order execution | INFO | Successful buy order with price and amount |
| Sell order execution | INFO | Successful sell order with price and amount |
| Insufficient funds | WARNING | Buy order rejected due to low quote balance |
| Insufficient asset | WARNING | Sell order rejected due to low base balance |
| Market data fetch error | ERROR | API failure with fallback attempt |
| Strategy error | ERROR | Exception in main strategy loop |

### Monitoring Example

```python
# Market maker automatically logs key events
logger.info(f"Simulated BUY: {amount} @ {price}")
logger.warning("Insufficient funds for buy order")
logger.error(f"Market data fetch error: {e}")
```

**Sources**: [experimental/market_making.py:54](), [experimental/market_making.py:66-77](), [experimental/market_making.py:182-184](), [experimental/market_making.py:192-194](), [experimental/market_making.py:106]()

---

## System Integration Points

The Market Making Strategy is currently standalone but has clear integration opportunities with other AutoHedge components.

```mermaid
graph TB
    subgraph "Current: Experimental/Standalone"
        MM["MarketMaker<br/>experimental/market_making.py"]
        SimOrders["Simulated Orders<br/>No real execution"]
        CSVLog["CSV Logging"]
    end
    
    subgraph "Future: Potential Integration Points"
        MainSystem["AutoHedge Main System<br/>autohedge/main.py"]
        Brokerages["Brokerage Clients<br/>TD Ameritrade / E*TRADE"]
        RiskAgent["Risk Manager Agent<br/>Position sizing"]
        ExecAgent["Execution Agent<br/>Order generation"]
    end
    
    MM -.->|"Could provide"| MainSystem
    MM -.->|"Replace simulation with"| Brokerages
    MM -.->|"Leverage"| RiskAgent
    MM -.->|"Coordinate with"| ExecAgent
    SimOrders -.->|"Future: Real orders"| Brokerages
    
    style MM fill:#f9f9f9
    style SimOrders fill:#f0f0f0
```

### Current Isolation

The market-making system operates independently:
- **No shared code** with main AutoHedge system
- **No agent integration** with multi-agent pipeline
- **No brokerage connections** (simulation only)
- **Standalone configuration** separate from main config

### Integration Opportunities

**With Main AutoHedge System** ([Core Trading System](#3)):
- Could serve as alternative trading strategy alongside multi-agent analysis
- Provide liquidity provision as complement to directional trading
- Share market data infrastructure

**With Brokerage Tools** ([Brokerage Integration Tools](#6)):
- Replace `simulate_order()` with real order placement
- Use `TDAmeritradeClient`, `ETradeClient`, or `TradeStation` for execution
- Implement order tracking and fills management

**With Risk Management** ([Risk Manager Agent](#3.5)):
- Leverage risk assessment framework
- Integrate position sizing with portfolio-level limits
- Coordinate exposure across strategies

### Current Limitations

| Aspect | Current State | Integration Need |
|--------|---------------|------------------|
| Execution | Simulated only | Brokerage API clients |
| Data | Free APIs only | Premium data feeds |
| Configuration | Standalone | Unified config system |
| Logging | Local CSV/logs | Centralized monitoring |
| Risk Management | Strategy-level only | Portfolio-level coordination |

**Sources**: [experimental/market_making.py:1-10]() (directory location indicates experimental status)

---

## Limitations and Considerations

### Current Limitations

**1. Simulation Only** ([experimental/market_making.py:163-219]()):
- No real order execution
- Cannot test order fills, slippage, or latency
- Instant execution assumption (unrealistic)

**2. Simplified Market Data** ([experimental/market_making.py:79-134]()):
- Only last price from free APIs
- No order book depth
- No real-time bid/ask (calculated synthetically)
- Limited to spot prices (no volume data)

**3. No Transaction Costs**:
- No exchange fees modeled
- No gas fees for blockchain trades
- No spread cost in backtests
- Overstates profitability

**4. Inventory Risk Not Modeled**:
- No market impact consideration
- No adverse selection modeling
- Assumes instant liquidity
- No time-weighted inventory penalties

**5. Single Asset Pair Focus**:
- Each `MarketMaker` instance handles one pair
- No cross-pair hedging
- No portfolio-level risk management
- Must run multiple instances for diversification

### Risk Considerations

**Market Risk**:
- Directional price movements can accumulate inventory
- No stop-loss mechanisms
- Spread may be insufficient during volatile periods

**Operational Risk**:
- API dependencies (Coinbase, Binance)
- No graceful shutdown implemented
- Limited error recovery

**Configuration Risk**:
- Incorrect spread settings reduce profitability
- Oversized orders relative to market liquidity
- Inadequate inventory limits

### Best Practices

**Configuration Guidelines**:
1. Start with conservative spreads (>0.1%)
2. Limit order size to <1% of total capital
3. Set max inventory exposure to 10-20%
4. Test with backtest before live simulation

**Development Recommendations**:
1. Extend with real brokerage integration
2. Implement transaction cost modeling
3. Add sophisticated risk metrics
4. Integrate with portfolio management

**Testing Strategy**:
1. Use backtesting for parameter optimization
2. Monitor CSV logs for inventory drift
3. Validate against known profitable spreads
4. Test multiple market conditions

**Sources**: [experimental/market_making.py:1-352]()

---

## Performance Analysis

The logged CSV data provides insights into strategy performance across different trading pairs and market conditions.

### Sample Performance Data

Based on the provided log file [logs/trades_20250305_193100.csv](), the system executed:

| Trading Pair | Total Trades | Buy Orders | Sell Orders | Avg Trade Size |
|--------------|--------------|------------|-------------|----------------|
| BTCUSDT | ~500 trades | ~250 | ~250 | 2-5 BTC |
| ETHUSDT | ~350 trades | ~175 | ~175 | 2-4 ETH |
| BNBUSDT | ~300 trades | ~150 | ~150 | 1-4 BNB |

### Observed Patterns

**Price Ranges** (from sample data):
- BTC/USDT: Stable around 859.71-859.90 USDT
- ETH/USDT: Oscillating 461.36-461.45 USDT  
- BNB/USDT: Trading 577.60-579.36 USDT

**Trade Distribution**:
- Balanced buy/sell ratio indicates healthy market making
- Order sizes varied based on percentage configuration
- P&L tracked per trade in CSV

### CSV Analysis Example

```python
import pandas as pd

# Load trading logs
df = pd.read_csv('logs/trades_20250305_193100.csv')

# Calculate basic metrics
total_trades = len(df)
buy_trades = len(df[df['event_type'] == 'BUY'])
sell_trades = len(df[df['event_type'] == 'SELL'])
total_pnl = df['PnL'].sum()

print(f"Total Trades: {total_trades}")
print(f"Buy/Sell Ratio: {buy_trades}/{sell_trades}")
print(f"Total P&L: {total_pnl}")
```

**Sources**: [logs/trades_20250305_193100.csv:1-950]()

---

# Page: Bitcoin Transaction Monitor

# Bitcoin Transaction Monitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/btc_agent.py](experimental/btc_agent.py)

</details>



## Purpose and Scope

The Bitcoin Transaction Monitor is an experimental AI-powered system for real-time Bitcoin transaction analysis. It monitors specific Bitcoin addresses via WebSocket connection to blockchain.info and uses a specialized Swarms AI agent to provide actionable insights about transaction patterns, risk indicators, and market implications.

This page documents the `BTCTransactionMonitor` class and its integration with the Swarms framework. For information about other experimental features, see [Market Making Strategy](#7.1) and [Crypto Agent Wrapper](#7.3). For general AI model integration details, see [AI Models and Swarms Framework](#5.2).

---

## Architecture Overview

The Bitcoin Transaction Monitor operates as a standalone monitoring system that combines real-time WebSocket streaming with AI-powered transaction analysis.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "BTCTransactionMonitor Class"
        Monitor["BTCTransactionMonitor<br/>(btc_agent.py:36)"]
        AgentInstance["Swarms Agent Instance<br/>agent_name: BTC-Analysis-Agent"]
        WSConnection["WebSocket Connection<br/>ws.blockchain.info/inv"]
    end
    
    subgraph "External Services"
        BlockchainAPI["Blockchain.info<br/>WebSocket API<br/>wss://ws.blockchain.info/inv"]
        OpenAIAPI["OpenAI API<br/>Model: gpt-4o"]
    end
    
    subgraph "Analysis Pipeline"
        OnMessage["_on_message()<br/>(btc_agent.py:93)"]
        AnalyzeTx["analyze_transaction()<br/>(btc_agent.py:58)"]
        AgentRun["agent.run()<br/>(btc_agent.py:91)"]
    end
    
    subgraph "Output"
        Logger["Loguru Logger<br/>Console output"]
        JSONFiles["JSON Files<br/>analysis_<tx_hash>.json"]
    end
    
    Monitor -->|"Initializes"| AgentInstance
    Monitor -->|"Connects via"| WSConnection
    WSConnection -->|"Subscribe to address"| BlockchainAPI
    BlockchainAPI -->|"Transaction events"| OnMessage
    OnMessage -->|"Processes transaction"| AnalyzeTx
    AnalyzeTx -->|"Invokes"| AgentRun
    AgentRun -->|"LLM calls"| OpenAIAPI
    AgentRun -->|"Analysis results"| Logger
    AnalyzeTx -->|"Stores results"| JSONFiles
    
    AgentInstance -.->|"Uses"| OpenAIAPI
```

**Sources:** [experimental/btc_agent.py:1-242]()

---

## Core Components

### BTCTransactionMonitor Class

The `BTCTransactionMonitor` class is defined at [experimental/btc_agent.py:36-224]() and serves as the main orchestrator for real-time Bitcoin transaction monitoring.

#### Class Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `agent` | `Agent` | Swarms framework agent for AI-powered analysis |
| `running` | `bool` | Flag indicating if monitoring is active |
| `ws` | `WebSocketApp` | WebSocket connection to blockchain.info |
| `monitored_address` | `str` | Bitcoin address being monitored |

**Sources:** [experimental/btc_agent.py:36-56]()

### Agent Configuration

The Swarms `Agent` is initialized with specific parameters optimized for transaction analysis at [experimental/btc_agent.py:39-52]():

```python
self.agent = Agent(
    agent_name="BTC-Analysis-Agent",
    system_prompt=BTC_AGENT_SYSTEM_PROMPT,
    agent_description="Real-time Bitcoin transaction analysis agent",
    llm=model,
    max_loops="auto",
    autosave=True,
    verbose=True,
    streaming_on=True,
    dynamic_temperature_enabled=True,
    saved_state_path="btc_agent_state.json",
    retry_attempts=3,
    context_length=4000,
)
```

#### Agent Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `agent_name` | `"BTC-Analysis-Agent"` | Identifier for the agent instance |
| `llm` | `OpenAIChat("gpt-4o")` | LLM model configured at [experimental/btc_agent.py:13-15]() |
| `max_loops` | `"auto"` | Enables autonomous multi-step reasoning |
| `autosave` | `True` | Persists agent state between runs |
| `streaming_on` | `True` | Enables real-time output streaming |
| `saved_state_path` | `"btc_agent_state.json"` | File path for state persistence |
| `context_length` | `4000` | Maximum context window for analysis |

**Sources:** [experimental/btc_agent.py:39-52](), [experimental/btc_agent.py:13-15]()

### System Prompt

The `BTC_AGENT_SYSTEM_PROMPT` at [experimental/btc_agent.py:18-33]() defines the agent's analysis framework:

**Analysis Focus Areas:**
1. Transaction significance and context
2. Pattern analysis and behavioral indicators
3. Risk assessment and unusual characteristics
4. Network flow and relationship analysis
5. Economic implications and market impact

**Evaluation Criteria:**
- Transaction value and market significance
- Historical context of addresses
- Unusual patterns or behaviors
- Network flow implications
- Risk indicators and notable characteristics

**Sources:** [experimental/btc_agent.py:18-33]()

---

## Real-Time Monitoring Process

### WebSocket Connection Flow

```mermaid
sequenceDiagram
    participant User
    participant BTCMonitor["BTCTransactionMonitor"]
    participant WSThread["WebSocket Thread"]
    participant BlockchainWS["Blockchain.info WebSocket"]
    
    User->>BTCMonitor: monitor_address(address)
    BTCMonitor->>BTCMonitor: Set monitored_address
    BTCMonitor->>BTCMonitor: Set running=True
    BTCMonitor->>BTCMonitor: Setup signal handlers
    BTCMonitor->>BTCMonitor: _connect_websocket()
    BTCMonitor->>WSThread: Start ws.run_forever()
    WSThread->>BlockchainWS: Connect to wss://ws.blockchain.info/inv
    BlockchainWS->>WSThread: Connection established
    WSThread->>BTCMonitor: _on_open() callback
    BTCMonitor->>BlockchainWS: Subscribe {"op":"addr_sub","addr":"..."}
    
    loop Real-time monitoring
        BlockchainWS->>WSThread: Transaction event
        WSThread->>BTCMonitor: _on_message(message)
        BTCMonitor->>BTCMonitor: Check if address matches
        alt Address matches
            BTCMonitor->>BTCMonitor: analyze_transaction()
            BTCMonitor->>BTCMonitor: _store_analysis()
        end
    end
    
    User->>BTCMonitor: stop() or SIGINT
    BTCMonitor->>WSThread: Close connection
    BTCMonitor->>BTCMonitor: Set running=False
```

**Sources:** [experimental/btc_agent.py:185-224](), [experimental/btc_agent.py:149-167](), [experimental/btc_agent.py:93-136]()

### WebSocket Event Handlers

The monitor implements four WebSocket event handlers:

| Handler | Method | Location | Purpose |
|---------|--------|----------|---------|
| On Open | `_on_open()` | [experimental/btc_agent.py:149-157]() | Sends address subscription message |
| On Message | `_on_message()` | [experimental/btc_agent.py:93-136]() | Processes incoming transaction data |
| On Error | `_on_error()` | [experimental/btc_agent.py:138-140]() | Logs WebSocket errors |
| On Close | `_on_close()` | [experimental/btc_agent.py:142-147]() | Handles reconnection logic |

**Sources:** [experimental/btc_agent.py:93-167]()

---

## Transaction Analysis Workflow

### Analysis Pipeline Diagram

```mermaid
flowchart TD
    Start["WebSocket receives<br/>transaction event"]
    ParseJSON["Parse JSON message<br/>(btc_agent.py:96)"]
    CheckOp{"op == 'utx'<br/>or op == 'tx'?"}
    ExtractTx["Extract tx_data<br/>from message['x']"]
    
    subgraph "Address Matching"
        CollectAddr["Collect addresses from<br/>outputs and inputs<br/>(btc_agent.py:103-110)"]
        CheckAddr{"Monitored address<br/>in addresses?"}
    end
    
    subgraph "Transaction Analysis (analyze_transaction)"
        CalcValue["Calculate BTC value<br/>sum(outputs)/100000000<br/>(btc_agent.py:69-72)"]
        FormatPrompt["Format analysis prompt<br/>(btc_agent.py:75-89)"]
        InvokeAgent["agent.run(prompt)<br/>(btc_agent.py:91)"]
    end
    
    subgraph "Output"
        LogAnalysis["logger.info(analysis)<br/>(btc_agent.py:121-123)"]
        StoreJSON["_store_analysis()<br/>Save to JSON file<br/>(btc_agent.py:124-131)"]
    end
    
    Start --> ParseJSON
    ParseJSON --> CheckOp
    CheckOp -->|"No"| End["Ignore message"]
    CheckOp -->|"Yes"| ExtractTx
    ExtractTx --> CollectAddr
    CollectAddr --> CheckAddr
    CheckAddr -->|"No"| End
    CheckAddr -->|"Yes"| CalcValue
    CalcValue --> FormatPrompt
    FormatPrompt --> InvokeAgent
    InvokeAgent --> LogAnalysis
    LogAnalysis --> StoreJSON
    StoreJSON --> End
```

**Sources:** [experimental/btc_agent.py:58-131]()

### Analysis Prompt Format

When a matching transaction is detected, the system constructs a structured prompt at [experimental/btc_agent.py:75-89]() containing:

| Field | Source | Description |
|-------|--------|-------------|
| Transaction Hash | `tx_data['hash']` | Unique transaction identifier |
| Time | `datetime.fromtimestamp(tx_data['time'])` | Transaction timestamp |
| Value | `sum(outputs) / 100000000.0` | Total value in BTC |
| Inputs | `len(tx_data['inputs'])` | Number of input addresses |
| Outputs | `len(tx_data['out'])` | Number of output addresses |

The prompt explicitly requests analysis across five dimensions:
1. Transaction significance
2. Pattern recognition
3. Risk indicators
4. Network flow implications
5. Notable characteristics

**Sources:** [experimental/btc_agent.py:75-91]()

---

## Data Storage and Output

### Storage Mechanism

The `_store_analysis()` method at [experimental/btc_agent.py:169-183]() persists analysis results to JSON files.

**File Naming Convention:**
```
analysis_<transaction_hash>.json
```

**JSON Structure:**
```json
{
  "transaction": {
    "hash": "...",
    "time": 1234567890,
    "inputs": [...],
    "out": [...]
  },
  "analysis": "AI-generated analysis text",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

**Sources:** [experimental/btc_agent.py:169-183]()

### Logging Output

The system uses Loguru logger (imported at [experimental/btc_agent.py:2]()) for real-time console output:

| Log Level | Location | Purpose |
|-----------|----------|---------|
| `INFO` | [experimental/btc_agent.py:113-114]() | New transaction detection |
| `INFO` | [experimental/btc_agent.py:121-123]() | Analysis results display |
| `INFO` | [experimental/btc_agent.py:181]() | File storage confirmation |
| `ERROR` | [experimental/btc_agent.py:134-136]() | JSON decode errors and processing failures |

**Sources:** [experimental/btc_agent.py:2](), [experimental/btc_agent.py:113-136](), [experimental/btc_agent.py:169-183]()

---

## Usage Examples

### Basic Usage Pattern

The `main()` function at [experimental/btc_agent.py:227-242]() demonstrates the standard usage pattern:

```python
# Initialize monitor
btc_monitor = BTCTransactionMonitor()

# Specify Bitcoin address to monitor
address = "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa"

# Start monitoring (blocks until stopped)
try:
    btc_monitor.monitor_address(address)
except KeyboardInterrupt:
    btc_monitor.stop()
```

The example address `1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa` at [experimental/btc_agent.py:232]() is the first Bitcoin address (Genesis block coinbase).

**Sources:** [experimental/btc_agent.py:227-242]()

### Signal Handling

The monitor implements graceful shutdown via signal handlers at [experimental/btc_agent.py:199-201]():

| Signal | Handler | Action |
|--------|---------|--------|
| `SIGINT` (Ctrl+C) | `_handle_shutdown()` | Stop monitoring and exit cleanly |
| `SIGTERM` | `_handle_shutdown()` | Stop monitoring and exit cleanly |

The `_handle_shutdown()` method at [experimental/btc_agent.py:213-217]() sets `running=False`, closes the WebSocket, and exits.

**Sources:** [experimental/btc_agent.py:199-217]()

### Threading Model

The WebSocket connection runs in a daemon thread at [experimental/btc_agent.py:203-207]():

```python
self._connect_websocket()
ws_thread = threading.Thread(target=self.ws.run_forever)
ws_thread.daemon = True
ws_thread.start()
```

The main thread remains alive via `signal.pause()` at [experimental/btc_agent.py:210-211](), allowing signal handlers to interrupt.

**Sources:** [experimental/btc_agent.py:203-211]()

---

## Configuration and Dependencies

### Required Environment Variables

| Variable | Purpose | Required By |
|----------|---------|-------------|
| `OPENAI_API_KEY` | OpenAI API authentication | [experimental/btc_agent.py:14]() |

### Python Dependencies

The system requires the following packages (imported at [experimental/btc_agent.py:1-11]()):

| Package | Purpose | Import Statement |
|---------|---------|------------------|
| `loguru` | Logging infrastructure | `from loguru import logger` |
| `swarm_models` | OpenAI model wrapper | `from swarm_models import OpenAIChat` |
| `swarms` | Agent framework | `from swarms import Agent` |
| `websocket` | WebSocket client | `import websocket` |
| `json` | JSON parsing | `import json` |
| `datetime` | Timestamp handling | `from datetime import datetime` |
| `threading` | Concurrent execution | `import threading` |
| `signal` | Unix signal handling | `import signal` |

**Sources:** [experimental/btc_agent.py:1-11]()

### LLM Model Configuration

The OpenAI model is instantiated at [experimental/btc_agent.py:13-15]():

```python
model = OpenAIChat(
    model_name="gpt-4o", 
    openai_api_key=os.getenv("OPENAI_API_KEY")
)
```

**Model Specifications:**
- **Model Name:** `gpt-4o`
- **Provider:** OpenAI
- **Context Window:** 4000 tokens (configured in agent)
- **Temperature:** Dynamic (enabled via `dynamic_temperature_enabled=True`)

**Sources:** [experimental/btc_agent.py:13-15]()

---

## Integration with AutoHedge System

The Bitcoin Transaction Monitor is an **experimental feature** separate from the main AutoHedge trading pipeline. Unlike the core multi-agent system documented in [Core Trading System](#3), this monitor:

- Operates independently without integration into the main `AutoHedge` class
- Uses a single specialized agent rather than a multi-agent pipeline
- Focuses on cryptocurrency analysis rather than equity trading
- Does not generate executable orders or interact with brokerage APIs

The monitor shares common infrastructure with the main system:
- **Swarms Framework:** Uses the same `Agent` class for LLM orchestration (see [AI Models and Swarms Framework](#5.2))
- **OpenAI Integration:** Uses the same model provider for analysis
- **Logging:** Uses Loguru for structured logging (see [Logging and Monitoring](#5.3))

For related experimental cryptocurrency features, see [Market Making Strategy](#7.1) and [Crypto Agent Wrapper](#7.3).

**Sources:** [experimental/btc_agent.py:1-242]()

---

# Page: Crypto Agent Wrapper

# Crypto Agent Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



## Purpose and Scope

The **CryptoAgentWrapper** is an experimental feature that provides a simplified interface for cryptocurrency analysis using AI agents. It wraps the external `cryptoagent` library to enable automated analysis of cryptocurrency market data using the Swarms framework and OpenAI's language models.

This component is part of AutoHedge's experimental features and is **not integrated** into the core multi-agent trading pipeline. For information about the main trading system, see [Core Trading System](#3). For other experimental features like market making, see [Market Making Strategy](#7.1), and for Bitcoin-specific monitoring, see [Bitcoin Transaction Monitor](#7.2).

**Sources:** [experimental/crypto_agent_wrapper.py:1-52]()

---

## Architecture Overview

The `CryptoAgentWrapper` class serves as an adapter between AutoHedge's architecture and the external `cryptoagent` library, providing a consistent interface for cryptocurrency analysis tasks.

### Component Architecture

```mermaid
graph TB
    subgraph "CryptoAgentWrapper - experimental/crypto_agent_wrapper.py"
        Wrapper["CryptoAgentWrapper<br/>Class"]
        Init["__init__()<br/>Initialization"]
        Run["run(coin_id, analysis_prompt)<br/>Analysis Execution"]
        
        Wrapper --> Init
        Wrapper --> Run
    end
    
    subgraph "Internal Components"
        Model["OpenAIChat<br/>model_name: gpt-4o-mini<br/>temperature: 0.1"]
        InputAgent["Agent<br/>agent_name: Crypto-Analysis-Agent<br/>max_loops: 1"]
        Analyzer["CryptoAgent<br/>from cryptoagent.main"]
        
        Init --> Model
        Init --> InputAgent
        Init --> Analyzer
    end
    
    subgraph "External Dependencies"
        OpenAI["OpenAI API<br/>GPT-4o-mini"]
        CryptoLib["cryptoagent Library<br/>CryptoAgent class<br/>CRYPTO_AGENT_SYS_PROMPT"]
        Swarms["Swarms Framework<br/>Agent orchestration"]
    end
    
    subgraph "Configuration"
        EnvKey["OPENAI_API_KEY<br/>Environment Variable"]
        StateFile["crypto_agent.json<br/>Saved State Path"]
    end
    
    Model --> OpenAI
    InputAgent --> Swarms
    Analyzer --> CryptoLib
    
    EnvKey --> Model
    StateFile --> InputAgent
    
    Run --> Analyzer
    
    style Wrapper fill:#f9f9f9
    style Analyzer fill:#e1f5ff
    style Model fill:#ffe1e1
```

**Diagram: CryptoAgentWrapper Component Structure and Dependencies**

The wrapper follows a three-layer architecture:
1. **Wrapper Layer**: The `CryptoAgentWrapper` class provides the public API
2. **Agent Layer**: A Swarms `Agent` instance configured for crypto analysis
3. **Analyzer Layer**: The external `CryptoAgent` that performs actual analysis

**Sources:** [experimental/crypto_agent_wrapper.py:10-34]()

---

## Class Structure and API

### CryptoAgentWrapper Class

The `CryptoAgentWrapper` class is defined in [experimental/crypto_agent_wrapper.py:10-42]() and provides two primary methods:

| Method | Parameters | Return Type | Purpose |
|--------|-----------|-------------|---------|
| `__init__` | None | None | Initializes the wrapper with model, agent, and analyzer |
| `run` | `coin_id: str`<br/>`analysis_prompt: str` | `str` | Executes cryptocurrency analysis and returns summaries |

### Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as "CryptoAgentWrapper"
    participant Env as "os.getenv()"
    participant Model as "OpenAIChat"
    participant Agent as "Swarms Agent"
    participant Analyzer as "CryptoAgent"
    
    User->>Wrapper: __init__()
    Wrapper->>Env: Get OPENAI_API_KEY
    Env-->>Wrapper: api_key
    
    Wrapper->>Model: Create OpenAIChat<br/>model=gpt-4o-mini<br/>temperature=0.1
    Model-->>Wrapper: self.model
    
    Wrapper->>Agent: Create Agent<br/>agent_name=Crypto-Analysis-Agent<br/>system_prompt=CRYPTO_AGENT_SYS_PROMPT<br/>max_loops=1
    Agent-->>Wrapper: self.input_agent
    
    Wrapper->>Analyzer: Create CryptoAgent<br/>agent=self.input_agent<br/>autosave=True
    Analyzer-->>Wrapper: self.crypto_analyzer
    
    Wrapper-->>User: Initialized wrapper
```

**Diagram: CryptoAgentWrapper Initialization Sequence**

**Sources:** [experimental/crypto_agent_wrapper.py:11-34]()

---

## Configuration Details

### Model Configuration

The wrapper uses a specific OpenAI model configuration optimized for cryptocurrency analysis:

```python
# From experimental/crypto_agent_wrapper.py:13-17
OpenAIChat(
    openai_api_key=self.api_key,
    model_name="gpt-4o-mini",
    temperature=0.1,
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model_name` | `"gpt-4o-mini"` | Lightweight GPT-4 model for cost-efficient analysis |
| `temperature` | `0.1` | Low temperature for consistent, deterministic outputs |
| `openai_api_key` | From `OPENAI_API_KEY` env var | Authentication with OpenAI API |

**Sources:** [experimental/crypto_agent_wrapper.py:12-17]()

### Agent Configuration

The Swarms `Agent` is configured with specific parameters at [experimental/crypto_agent_wrapper.py:18-31]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `agent_name` | `"Crypto-Analysis-Agent"` | Identifier for the agent |
| `system_prompt` | `CRYPTO_AGENT_SYS_PROMPT` | Imported from `cryptoagent.prompts` |
| `llm` | `self.model` | The OpenAIChat instance |
| `max_loops` | `1` | Single-pass analysis (no iterative refinement) |
| `autosave` | `True` | Automatically saves agent state |
| `dashboard` | `False` | No dashboard UI |
| `verbose` | `True` | Enables detailed logging |
| `dynamic_temperature_enabled` | `True` | Allows temperature adjustment during execution |
| `saved_state_path` | `"crypto_agent.json"` | File path for persisting agent state |
| `user_name` | `"swarms_corp"` | User identifier for tracking |
| `retry_attempts` | `1` | Number of retries on failure |
| `context_length` | `10000` | Maximum context window size |

**Sources:** [experimental/crypto_agent_wrapper.py:18-31]()

---

## Usage Pattern

### Analysis Execution Flow

```mermaid
graph LR
    subgraph "Input"
        CoinID["coin_id: str<br/>(e.g., 'bitcoin', 'ethereum')"]
        Prompt["analysis_prompt: str<br/>(Analysis instructions)"]
    end
    
    subgraph "CryptoAgentWrapper.run()"
        Run["run() method<br/>line 36-42"]
        CallAnalyzer["crypto_analyzer.run()<br/>Delegates to CryptoAgent"]
    end
    
    subgraph "CryptoAgent (External Library)"
        Process["Process coin data<br/>Apply system prompt<br/>Generate analysis"]
        Return["Return summaries"]
    end
    
    subgraph "Output"
        Summaries["summaries: str<br/>(Analysis results)"]
    end
    
    CoinID --> Run
    Prompt --> Run
    Run --> CallAnalyzer
    CallAnalyzer --> Process
    Process --> Return
    Return --> Summaries
    
    style Run fill:#f9f9f9
    style Process fill:#e1f5ff
```

**Diagram: CryptoAgentWrapper Analysis Execution Flow**

**Sources:** [experimental/crypto_agent_wrapper.py:36-42]()

### Method Signature

The `run` method signature is:

```python
def run(self, coin_id: str, analysis_prompt: str) -> str
```

**Parameters:**
- `coin_id` (str): The cryptocurrency identifier (e.g., `"bitcoin"`, `"ethereum"`)
- `analysis_prompt` (str): Natural language instructions for the analysis to perform

**Returns:**
- `str`: The analysis summaries generated by the `CryptoAgent`

**Note:** The method includes a commented-out `real_time=True` parameter at [experimental/crypto_agent_wrapper.py:40](), suggesting potential future support for real-time analysis.

**Sources:** [experimental/crypto_agent_wrapper.py:36-42]()

---

## External Dependencies

### CryptoAgent Library Integration

The wrapper depends on the external `cryptoagent` library, which is **not part of the AutoHedge codebase**:

```mermaid
graph TB
    subgraph "AutoHedge - experimental/crypto_agent_wrapper.py"
        Wrapper["CryptoAgentWrapper"]
    end
    
    subgraph "External: cryptoagent Library"
        Main["cryptoagent.main.CryptoAgent<br/>Main analysis class"]
        Prompts["cryptoagent.prompts.CRYPTO_AGENT_SYS_PROMPT<br/>System prompt template"]
    end
    
    subgraph "Swarms Framework"
        Agent["swarms.Agent<br/>Agent orchestration"]
        Models["swarm_models.OpenAIChat<br/>LLM interface"]
    end
    
    Wrapper -->|imports| Main
    Wrapper -->|imports| Prompts
    Wrapper -->|uses| Agent
    Wrapper -->|uses| Models
    
    style Main fill:#ffe1e1
    style Prompts fill:#ffe1e1
```

**Diagram: External Library Dependencies**

**Import Statements:**
- `from cryptoagent.main import CryptoAgent` [experimental/crypto_agent_wrapper.py:6]()
- `from cryptoagent.prompts import CRYPTO_AGENT_SYS_PROMPT` [experimental/crypto_agent_wrapper.py:7]()
- `from swarm_models import OpenAIChat` [experimental/crypto_agent_wrapper.py:3]()
- `from swarms import Agent` [experimental/crypto_agent_wrapper.py:4]()

**Sources:** [experimental/crypto_agent_wrapper.py:1-8]()

---

## State Persistence

The `CryptoAgentWrapper` implements state persistence through the Swarms Agent configuration:

| File | Purpose | Location |
|------|---------|----------|
| `crypto_agent.json` | Saves agent state between runs | Specified in `saved_state_path` parameter |

The `autosave=True` parameter at [experimental/crypto_agent_wrapper.py:23]() and [experimental/crypto_agent_wrapper.py:33]() enables automatic state persistence for both the Swarms `Agent` and the `CryptoAgent`.

**Sources:** [experimental/crypto_agent_wrapper.py:27,33]()

---

## Integration Status

### Current State

The `CryptoAgentWrapper` is an **experimental feature** with the following characteristics:

- ✅ **Standalone**: Operates independently of the main AutoHedge trading system
- ✅ **Functional**: Provides working cryptocurrency analysis capabilities
- ⚠️ **Not Integrated**: Not used by the core multi-agent pipeline in [autohedge/main.py]()
- ⚠️ **Experimental**: Located in the `experimental/` directory
- ❌ **No API Exposure**: Not exposed through the FastAPI server in [api/api.py]()

### Relationship to Other Systems

```mermaid
graph TB
    subgraph "Core AutoHedge System"
        Main["autohedge/main.py<br/>AutoHedge Class"]
        Director["TradingDirector"]
        Quant["QuantAnalyst"]
        Risk["RiskManager"]
        Exec["ExecutionAgent"]
    end
    
    subgraph "Experimental Features"
        CryptoWrapper["CryptoAgentWrapper<br/>experimental/crypto_agent_wrapper.py"]
        MarketMaker["MarketMaker<br/>experimental/market_making.py"]
        BTCMonitor["BTCTransactionMonitor<br/>experimental/btc_agent.py"]
    end
    
    subgraph "API Layer"
        API["AutoHedgeAPI<br/>api/api.py"]
    end
    
    Main --> Director
    Director --> Quant
    Quant --> Risk
    Risk --> Exec
    
    API --> Main
    
    CryptoWrapper -.->|Not integrated| Main
    MarketMaker -.->|Not integrated| Main
    BTCMonitor -.->|Not integrated| Main
    
    style CryptoWrapper fill:#f9f9f9
    style Main fill:#ffe1e1
```

**Diagram: CryptoAgentWrapper Position in System Architecture**

The `CryptoAgentWrapper` is isolated from:
- The main `AutoHedge` class and its multi-agent pipeline
- The FastAPI REST API endpoints
- The brokerage integration tools

**Sources:** [experimental/crypto_agent_wrapper.py:1-52](), [api/api.py:1-476]()

---

## Example Usage

The file includes commented-out example usage at [experimental/crypto_agent_wrapper.py:45-51]():

```python
# Example pattern (from commented code):
crypto_agent_wrapper = CryptoAgentWrapper()
coin_ids = ["bitcoin", "ethereum"]
analysis_prompt = "Conduct a thorough analysis of the following coins:"
summaries = crypto_agent_wrapper.summarize_crypto_data(coin_ids, analysis_prompt)
```

**Note:** The commented example references a method `summarize_crypto_data()` that does not exist in the current implementation. The actual method is `run()`, which takes a single `coin_id` string rather than a list.

**Corrected Usage Pattern:**

```python
# Actual usage based on current implementation:
from experimental.crypto_agent_wrapper import CryptoAgentWrapper

wrapper = CryptoAgentWrapper()
result = wrapper.run(
    coin_id="bitcoin",
    analysis_prompt="Conduct a thorough technical and fundamental analysis"
)
print(result)
```

**Sources:** [experimental/crypto_agent_wrapper.py:36-51]()

---

## Future Integration Opportunities

Based on the system architecture documented in [Architecture Overview](#3.1), potential integration paths include:

1. **API Endpoint Addition**: Expose `CryptoAgentWrapper` through new REST endpoints in [api/api.py]()
2. **Multi-Asset Support**: Integrate with the main `AutoHedge` class to support cryptocurrency alongside stocks
3. **Real-Time Analysis**: Activate the commented `real_time=True` parameter for live market monitoring
4. **Portfolio Integration**: Combine with the main trading pipeline for cross-asset portfolio strategies

**Sources:** [experimental/crypto_agent_wrapper.py:40](), [api/api.py:1-476]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autohedge/__init__.py](autohedge/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides resources and guidance for developers working on or extending the AutoHedge codebase. It covers the project structure, development environment setup, build system configuration, code quality tooling, and testing strategies.

**Scope**: This page serves as an entry point for developer-focused documentation. For detailed information about:
- Project file organization and module hierarchy, see [Project Structure](#8.1)
- Dependency management and package metadata, see [Dependencies and Build System](#8.2)
- Linting, formatting, and type checking, see [Code Quality and Tooling](#8.3)
- Testing approaches and validation, see [Testing and Validation](#8.4)

For usage documentation, see [Usage Modes](#4). For system architecture details, see [Core Trading System](#3).

---

## Development Environment Setup

AutoHedge uses **Poetry** as its build system and dependency manager. The project requires Python 3.10 or higher [pyproject.toml:25]().

**Basic Setup:**

1. **Install Poetry**: Follow instructions at https://python-poetry.org/docs/#installation
2. **Clone the repository**:
   ```bash
   git clone https://github.com/The-Swarm-Corporation/AutoHedge.git
   cd AutoHedge
   ```
3. **Install dependencies**:
   ```bash
   poetry install
   ```
4. **Activate the virtual environment**:
   ```bash
   poetry shell
   ```
5. **Configure environment variables**: Create a `.env` file with required keys (see [Configuration and Environment Setup](#2.3))

**Development Dependencies**: The project includes a separate `lint` dependency group for development tooling [pyproject.toml:33-40]():
- `ruff` - Fast Python linter
- `black` - Code formatter
- `mypy-protobuf` - Type checking support
- Type stubs for various libraries (`types-toml`, `types-redis`, `types-pytz`, `types-chardet`)

Sources: [pyproject.toml:1-58]()

---

## Package Architecture Overview

AutoHedge is structured as a Python package with a clean public API surface. The main entry point exports the core `AutoHedge` class from the package root.

### Package Exports and Public API

```mermaid
graph TB
    subgraph "Public API Surface"
        Init["autohedge/__init__.py<br/>Package Entry Point"]
        Export["Exported Symbol:<br/>AutoHedge"]
    end
    
    subgraph "Internal Implementation"
        Main["autohedge/main.py<br/>AutoHedge Class Definition"]
        Director["autohedge/agents/director.py<br/>TradingDirector"]
        Quant["autohedge/agents/quant.py<br/>QuantAnalyst"]
        Risk["autohedge/agents/risk.py<br/>RiskManager"]
        Exec["autohedge/agents/execution.py<br/>ExecutionAgent"]
        Models["autohedge/schemas.py<br/>AutoHedgeOutput"]
    end
    
    subgraph "API Layer"
        APIModule["autohedge/api.py<br/>AutoHedgeAPI<br/>FastAPI Application"]
    end
    
    subgraph "Integration Tools"
        TDA["autohedge/brokerages/td_ameritrade.py<br/>TDAmeritradeClient"]
        ETrade["autohedge/brokerages/e_trade_wrapper.py<br/>ETradeClient"]
        TS["autohedge/brokerages/trade_station.py<br/>confirm_order()"]
    end
    
    subgraph "Experimental"
        MM["autohedge/market_making.py<br/>MarketMaker"]
        BTC["autohedge/btc_agent.py<br/>BTCTransactionMonitor"]
        Crypto["autohedge/crypto_agent_wrapper.py<br/>CryptoAgentWrapper"]
    end
    
    Init -->|"from autohedge.main<br/>import AutoHedge"| Main
    Init -->|"__all__ = ['AutoHedge']"| Export
    
    Main --> Director
    Main --> Quant
    Main --> Risk
    Main --> Exec
    Main --> Models
    
    APIModule --> Main
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Export fill:#e1f5ff,stroke:#333,stroke-width:2px
    style Main fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Key Design Principle**: The package exposes a minimal public API through `__init__.py`, exporting only the `AutoHedge` class [autohedge/__init__.py:1-3](). This provides a stable interface while allowing internal implementation flexibility.

**Import Pattern for Consumers**:
```python
from autohedge import AutoHedge
```

This pattern is used in both direct library usage (example.py) and the API server (api.py).

Sources: [autohedge/__init__.py:1-3]()

---

## Build System and Tooling Configuration

AutoHedge uses **Poetry** as specified in the `[build-system]` section [pyproject.toml:1-3]().

### Build System Specification

```mermaid
graph LR
    subgraph "Build Configuration"
        Build["[build-system]<br/>pyproject.toml:1-3"]
        Requires["requires =<br/>poetry-core>=1.0.0"]
        Backend["build-backend =<br/>poetry.core.masonry.api"]
    end
    
    subgraph "Package Metadata"
        Poetry["[tool.poetry]<br/>pyproject.toml:5-22"]
        Name["name = 'autohedge'"]
        Version["version = '0.1.0'"]
        License["license = 'MIT'"]
        Python["python = '^3.10'"]
    end
    
    subgraph "Dependency Groups"
        Main["[tool.poetry.dependencies]<br/>pyproject.toml:24-30"]
        Lint["[tool.poetry.group.lint.dependencies]<br/>pyproject.toml:33-40"]
    end
    
    Build --> Requires
    Build --> Backend
    Poetry --> Name
    Poetry --> Version
    Poetry --> License
    Poetry --> Python
    
    Main --> Poetry
    Lint --> Poetry
    
    style Build fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Poetry fill:#ffe1e1,stroke:#333,stroke-width:2px
```

### Dependency Categories

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Core Runtime** | `swarms`, `tickr-agent`, `pydantic`, `loguru`, `swarm-models` | Essential libraries for agent orchestration, market data, data validation, and logging [pyproject.toml:26-30]() |
| **Lint Tools** | `ruff`, `black`, `mypy-protobuf` | Code quality enforcement [pyproject.toml:34-40]() |
| **Type Stubs** | `types-toml`, `types-redis`, `types-pytz`, `types-chardet` | Type checking support for third-party libraries [pyproject.toml:35-39]() |

**Version Constraints**: All runtime dependencies use wildcard versioning (`"*"`) to allow flexibility [pyproject.toml:26-30](), while Python requires version 3.10 or higher [pyproject.toml:25]().

For detailed dependency tree analysis, see [Dependencies and Build System](#8.2).

Sources: [pyproject.toml:1-30](), [pyproject.toml:33-40]()

---

## Code Quality Standards

The project enforces code quality through three primary tools, each configured in `pyproject.toml`:

### Tooling Configuration Matrix

| Tool | Configuration Section | Line Length | Purpose |
|------|---------------------|-------------|---------|
| **autopep8** | `[tool.autopep8]` [pyproject.toml:43-48]() | 80 characters | Automated code formatting with aggressive mode |
| **ruff** | `[tool.ruff]` [pyproject.toml:51-52]() | 70 characters | Fast linting and error detection |
| **black** | `[tool.black]` [pyproject.toml:54-57]() | 70 characters | Opinionated code formatting |

### Code Quality Workflow

```mermaid
graph TB
    subgraph "Developer Actions"
        Edit["Edit Code"]
        Commit["Commit Changes"]
    end
    
    subgraph "Automated Checks - Pre-commit"
        Ruff["ruff<br/>Linting Check<br/>line-length: 70<br/>[tool.ruff]"]
        Black["black<br/>Format Check<br/>line-length: 70<br/>target: py38<br/>[tool.black]"]
        Autopep8["autopep8<br/>Style Check<br/>max-line-length: 80<br/>aggressive: 3<br/>[tool.autopep8]"]
    end
    
    subgraph "Type Checking"
        Mypy["mypy-protobuf<br/>Type Validation<br/>with type stubs"]
    end
    
    subgraph "Results"
        Pass["✓ Pass"]
        Fail["✗ Fail - Fix Required"]
    end
    
    Edit --> Ruff
    Edit --> Black
    Edit --> Autopep8
    Ruff --> Mypy
    Black --> Mypy
    Autopep8 --> Mypy
    
    Mypy --> Pass
    Mypy --> Fail
    Pass --> Commit
    Fail --> Edit
    
    style Ruff fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Black fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Autopep8 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Mypy fill:#ffe1e1,stroke:#333,stroke-width:1px
```

**Configuration Details**:

- **autopep8** [pyproject.toml:43-48](): Configured to ignore E501 (line too long) and W6 (whitespace warnings), runs in-place with recursive mode and aggression level 3
- **ruff** [pyproject.toml:51-52](): Set to 70-character line length for consistency with black
- **black** [pyproject.toml:54-57](): Targets Python 3.8 compatibility, uses preview features

**Usage Commands**:
```bash
# Run ruff linter
poetry run ruff check .

# Format with black
poetry run black .

# Auto-fix with autopep8
poetry run autopep8 --in-place --recursive .
```

For detailed tooling configuration and best practices, see [Code Quality and Tooling](#8.3).

Sources: [pyproject.toml:43-57]()

---

## Development Workflow

The typical development cycle for AutoHedge follows this pattern:

```mermaid
graph TB
    subgraph "1. Setup"
        Clone["git clone repo"]
        Install["poetry install"]
        Activate["poetry shell"]
    end
    
    subgraph "2. Development"
        Branch["git checkout -b feature/xyz"]
        Code["Edit code in autohedge/"]
        Test["Run local tests<br/>example.py or api_tests.py"]
    end
    
    subgraph "3. Quality Checks"
        Lint["poetry run ruff check ."]
        Format["poetry run black ."]
        Type["mypy validation"]
    end
    
    subgraph "4. Integration Testing"
        Library["Test library usage:<br/>python example.py"]
        API["Test API server:<br/>python api.py<br/>python api_tests.py"]
    end
    
    subgraph "5. Documentation"
        Update["Update docstrings"]
        Wiki["Update wiki if needed"]
    end
    
    subgraph "6. Commit"
        Stage["git add ."]
        Commit["git commit -m 'message'"]
        Push["git push origin feature/xyz"]
        PR["Create Pull Request"]
    end
    
    Clone --> Install
    Install --> Activate
    Activate --> Branch
    Branch --> Code
    Code --> Test
    Test --> Lint
    Lint --> Format
    Format --> Type
    Type --> Library
    Type --> API
    Library --> Update
    API --> Update
    Update --> Wiki
    Wiki --> Stage
    Stage --> Commit
    Commit --> Push
    Push --> PR
    
    style Code fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Test fill:#e1f5ff,stroke:#333,stroke-width:2px
```

Sources: [pyproject.toml:1-58](), [autohedge/__init__.py:1-3]()

---

## Common Development Tasks

### Adding a New Agent

To add a new agent to the trading pipeline:

1. Create a new file in `autohedge/agents/` (e.g., `sentiment_agent.py`)
2. Define the agent class with a system prompt and configuration
3. Register the agent in the `AutoHedge` class pipeline in `autohedge/main.py`
4. Update the `AutoHedgeOutput` model in `autohedge/schemas.py` if needed
5. Add integration tests

### Extending the API

To add a new endpoint to the REST API:

1. Edit `autohedge/api.py`
2. Define the endpoint using FastAPI decorators
3. Add request/response models using Pydantic
4. Update `api_tests.py` with test cases
5. Document the endpoint in [API Endpoints Reference](#4.4)

### Adding a Brokerage Integration

To add a new brokerage client:

1. Create a file in `autohedge/brokerages/` (e.g., `interactive_brokers.py`)
2. Implement authentication (OAuth, API key, etc.)
3. Define methods for order placement, account queries, and position management
4. Add integration tests with mock responses
5. Document in [Brokerage Integration Tools](#6)

### Modifying Dependencies

To update or add dependencies:

1. Edit `pyproject.toml` in the appropriate section [pyproject.toml:24-30]() for runtime or [pyproject.toml:33-40]() for dev tools
2. Run `poetry lock` to update `poetry.lock`
3. Run `poetry install` to apply changes
4. Test that the package still builds correctly

Sources: [pyproject.toml:1-58](), [autohedge/__init__.py:1-3]()

---

## Project Metadata and Distribution

The package metadata is configured in the `[tool.poetry]` section [pyproject.toml:5-22]():

| Field | Value | Purpose |
|-------|-------|---------|
| **name** | `"autohedge"` | PyPI package name [pyproject.toml:6]() |
| **version** | `"0.1.0"` | Semantic version [pyproject.toml:7]() |
| **description** | `"autohedge - TGSC"` | Short package description [pyproject.toml:8]() |
| **license** | `"MIT"` | Open source license [pyproject.toml:9]() |
| **authors** | `["Kye Gomez <kye@apac.ai>"]` | Package maintainers [pyproject.toml:10]() |
| **homepage** | GitHub repository | Project homepage [pyproject.toml:11]() |
| **repository** | GitHub repository | Source code location [pyproject.toml:14]() |
| **keywords** | AI, deep learning, optimizers, prompt engineering | Search tags [pyproject.toml:15]() |

**PyPI Classifiers** [pyproject.toml:16-22]():
- Development Status: **Beta (4)**
- Intended Audience: **Developers**
- Topic: **Scientific/Engineering :: Artificial Intelligence**
- License: **OSI Approved :: MIT License**
- Programming Language: **Python :: 3.9** (minimum specified, though dependencies require 3.10+)

For detailed build system documentation, see [Dependencies and Build System](#8.2).

Sources: [pyproject.toml:5-22]()

---

## Testing and Validation Strategy

AutoHedge employs multiple testing approaches:

### Testing Categories

| Test Type | Location | Purpose |
|-----------|----------|---------|
| **Library Integration** | `example.py` | Tests direct Python library usage with the `AutoHedge` class |
| **API Integration** | `api_tests.py` | Tests REST API endpoints, authentication, and user management |
| **Unit Tests** | _(To be implemented)_ | Isolated component testing |
| **Type Validation** | Via `mypy-protobuf` | Static type checking [pyproject.toml:40]() |

### Testing Workflow

```mermaid
graph LR
    subgraph "Test Execution"
        Dev["Developer"]
        LibTest["python example.py<br/>Library Test"]
        APITest["python api_tests.py<br/>API Test"]
    end
    
    subgraph "AutoHedge System"
        Core["AutoHedge Class<br/>autohedge/main.py"]
        API["AutoHedgeAPI<br/>autohedge/api.py"]
    end
    
    subgraph "Validation"
        Output["AutoHedgeOutput<br/>Pydantic Model"]
        Logs["Log Files<br/>trading_system_*.log"]
        APIResponse["API Response<br/>JSON"]
    end
    
    Dev --> LibTest
    Dev --> APITest
    
    LibTest --> Core
    APITest --> API
    API --> Core
    
    Core --> Output
    Core --> Logs
    API --> APIResponse
    
    style Core fill:#ffe1e1,stroke:#333,stroke-width:2px
    style Output fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Running Tests**:
```bash
# Test library usage
poetry run python example.py

# Test API server (start server first)
poetry run python api.py
# In another terminal:
poetry run python api_tests.py
```

For comprehensive testing documentation, see [Testing and Validation](#8.4).

Sources: [pyproject.toml:40]()

---

## Contributing Guidelines

When contributing to AutoHedge:

1. **Follow Code Style**: Ensure code passes `ruff`, `black`, and `autopep8` checks [pyproject.toml:43-57]()
2. **Maintain Type Safety**: Add type hints and ensure `mypy` validation passes
3. **Update Documentation**: Modify wiki pages if adding new features
4. **Test Thoroughly**: Run both library and API tests before submitting
5. **Use Semantic Versioning**: Update version in `pyproject.toml` following semver conventions [pyproject.toml:7]()
6. **Document Dependencies**: If adding new dependencies, document why they're needed

**Pull Request Checklist**:
- [ ] Code passes all linting checks
- [ ] Type hints added for new functions/classes
- [ ] Tests pass (example.py and/or api_tests.py)
- [ ] Documentation updated (wiki, docstrings, README)
- [ ] Commit messages are clear and descriptive
- [ ] No secrets or API keys in code

Sources: [pyproject.toml:1-58](), [autohedge/__init__.py:1-3]()

---

## Next Steps

For more detailed information about specific development topics:

- **[Project Structure](#8.1)**: Detailed file organization and module hierarchy
- **[Dependencies and Build System](#8.2)**: Comprehensive dependency analysis and Poetry configuration
- **[Code Quality and Tooling](#8.3)**: In-depth linting, formatting, and type checking setup
- **[Testing and Validation](#8.4)**: Testing strategies, fixtures, and validation approaches

For system architecture and usage information:
- **[Core Trading System](#3)**: Multi-agent architecture and trading pipeline
- **[Usage Modes](#4)**: Python library and REST API usage patterns
- **[External Integrations](#5)**: Market data, AI models, and logging infrastructure

Sources: [pyproject.toml:1-58](), [autohedge/__init__.py:1-3]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [autohedge/__init__.py](autohedge/__init__.py)
- [autohedge/main.py](autohedge/main.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



## Purpose and Scope

This document describes the directory layout, package organization, and module hierarchy of the AutoHedge codebase. It maps the physical file structure to the logical system components, providing developers with a comprehensive understanding of how code is organized and where to find specific functionality.

For information about building and managing dependencies, see [Dependencies and Build System](#8.2). For details on testing methodologies, see [Testing and Validation](#8.4).

---

## Top-Level Directory Organization

The AutoHedge repository is organized into four primary directories, each serving a distinct architectural layer:

```mermaid
graph TB
    Root["Repository Root<br/>github.com/The-Swarm-Corporation/AutoHedge"]
    
    CorePkg["autohedge/<br/>Core Trading Package"]
    APIDir["api/<br/>REST API Layer"]
    ExpDir["experimental/<br/>Experimental Features"]
    BrokerDir["brokerage_tools/<br/>Brokerage Integrations"]
    ConfigFiles["Configuration Files<br/>pyproject.toml, .env, requirements.txt"]
    Examples["example.py<br/>Usage Examples"]
    
    Root --> CorePkg
    Root --> APIDir
    Root --> ExpDir
    Root --> BrokerDir
    Root --> ConfigFiles
    Root --> Examples
    
    CorePkg --> CoreInit["__init__.py<br/>Package Exports"]
    CorePkg --> CoreMain["main.py<br/>Agent Classes"]
    
    APIDir --> APIServer["api.py<br/>FastAPI Server"]
    APIDir --> APITests["api_tests.py<br/>HTTP Test Client"]
    
    ExpDir --> MarketMaker["market_making.py<br/>MarketMaker Class"]
    ExpDir --> BTCAgent["btc_agent.py<br/>BTCTransactionMonitor"]
    ExpDir --> CryptoWrap["crypto_agent_wrapper.py<br/>CryptoAgentWrapper"]
    
    BrokerDir --> TDA["td_ameritrade.py<br/>TDAmeritradeClient"]
    BrokerDir --> ETrade["e_trade_wrapper.py<br/>ETradeClient"]
    BrokerDir --> TS["trade_station.py<br/>TradeStation Functions"]
```

**Directory Purposes:**

| Directory | Purpose | Primary Users | Status |
|-----------|---------|---------------|--------|
| `autohedge/` | Core multi-agent trading system | Direct Python library users | Production |
| `api/` | FastAPI REST server and test clients | API consumers, production deployments | Production |
| `experimental/` | In-development features and prototypes | Researchers, advanced users | Experimental |
| `brokerage_tools/` | Broker API client wrappers | Future live execution integrations | Ready but not integrated |
| Configuration Files | Build, dependencies, environment setup | Developers, deployment engineers | Production |

**Sources:** All files, system diagrams

---

## Core Package Structure: `autohedge/`

The `autohedge` package is the heart of the system, containing all multi-agent orchestration logic. It follows a simple two-file structure designed for clarity and maintainability.

### File Organization

```mermaid
graph LR
    Package["autohedge Package"]
    
    Init["__init__.py<br/>Line 1-4<br/>Public API Surface"]
    Main["main.py<br/>Line 1-583<br/>All Implementation"]
    
    Package --> Init
    Package --> Main
    
    Init -->|"exports"| AutoHedgeClass["AutoHedge class"]
    Main -->|"defines"| AutoHedgeClass
    Main -->|"defines"| TradingDirector["TradingDirector class"]
    Main -->|"defines"| QuantAnalyst["QuantAnalyst class"]
    Main -->|"defines"| RiskManager["RiskManager class"]
    Main -->|"defines"| ExecutionAgent["ExecutionAgent class"]
    Main -->|"defines"| Models["Pydantic Models:<br/>AutoHedgeOutput,<br/>AutoHedgeOutputMain"]
    Main -->|"defines"| Prompts["Agent System Prompts:<br/>DIRECTOR_PROMPT,<br/>QUANT_PROMPT,<br/>RISK_PROMPT,<br/>EXECUTION_PROMPT"]
```

### Module: `autohedge/__init__.py`

This file exposes the public API of the package. Only the `AutoHedge` class is exported, hiding internal agent implementations from library users.

[autohedge/__init__.py:1-4]()

**Exported Symbols:**
- `AutoHedge` - Main orchestrator class for multi-agent trading

**Sources:** [autohedge/__init__.py:1-4]()

---

### Module: `autohedge/main.py`

This 583-line module contains the entire core implementation. It is organized into logical sections:

#### Class and Constant Organization

```mermaid
graph TB
    MainModule["autohedge/main.py"]
    
    subgraph "Lines 1-10: Imports"
        Imports["Standard library, loguru, pydantic,<br/>swarms, tickr_agent"]
    end
    
    subgraph "Lines 13-207: Agent System Prompts"
        DirPrompt["DIRECTOR_PROMPT<br/>Line 13-28"]
        QuantPrompt["QUANT_PROMPT<br/>Line 32-45"]
        SentPrompt["SENTIMENT_PROMPT<br/>Line 47-89"]
        RiskPrompt["RISK_PROMPT<br/>Line 123-156"]
        ExecPrompt["EXECUTION_PROMPT<br/>Line 191-207"]
    end
    
    subgraph "Lines 91-100: Sentiment Agent Instance"
        SentAgent["sentiment_agent<br/>Agent instance<br/>gpt-4o-mini"]
    end
    
    subgraph "Lines 102-120: Data Models"
        OutputModel["AutoHedgeOutput<br/>Line 102-110"]
        OutputMainModel["AutoHedgeOutputMain<br/>Line 112-120"]
    end
    
    subgraph "Lines 159-188: RiskManager Class"
        RiskClass["RiskManager<br/>__init__: Line 160-169<br/>assess_risk: Line 171-187"]
    end
    
    subgraph "Lines 210-240: ExecutionAgent Class"
        ExecClass["ExecutionAgent<br/>__init__: Line 211-220<br/>generate_order: Line 222-239"]
    end
    
    subgraph "Lines 242-354: TradingDirector Class"
        DirClass["TradingDirector<br/>__init__: Line 256-272<br/>generate_thesis: Line 276-320<br/>make_decision: Line 322-325<br/>generate_thesis_crypto: Line 327-353"]
    end
    
    subgraph "Lines 356-420: QuantAnalyst Class"
        QuantClass["QuantAnalyst<br/>__init__: Line 365-378<br/>analyze: Line 380-419"]
    end
    
    subgraph "Lines 422-583: AutoHedge Class"
        MainClass["AutoHedge<br/>__init__: Line 435-475<br/>run: Line 477-582"]
    end
    
    MainModule --> Imports
    MainModule --> DirPrompt
    MainModule --> QuantPrompt
    MainModule --> SentPrompt
    MainModule --> RiskPrompt
    MainModule --> ExecPrompt
    MainModule --> SentAgent
    MainModule --> OutputModel
    MainModule --> OutputMainModel
    MainModule --> RiskClass
    MainModule --> ExecClass
    MainModule --> DirClass
    MainModule --> QuantClass
    MainModule --> MainClass
```

#### Key Classes and Their Responsibilities

**`AutoHedge` Class** [autohedge/main.py:422-583]()
- **Purpose:** Main orchestrator that coordinates all agents through a sequential pipeline
- **Key Methods:**
  - `__init__(stocks, name, description, output_dir, ...)` - Initialize all agents and configuration
  - `run(task)` - Execute complete trading cycle for all stocks
- **Attributes:**
  - `director: TradingDirector` - Thesis generation agent
  - `quant: QuantAnalyst` - Technical analysis agent
  - `risk: RiskManager` - Risk assessment agent
  - `execution: ExecutionAgent` - Order generation agent
  - `conversation: Conversation` - Logs all agent interactions

**`TradingDirector` Class** [autohedge/main.py:242-354]()
- **Purpose:** Generates trading theses using market data from TickrAgent
- **Key Methods:**
  - `generate_thesis(task, stock)` - Creates thesis with market data [autohedge/main.py:276-320]()
  - `make_decision(task, thesis)` - Final execute/reject decision [autohedge/main.py:322-325]()
- **Agent Configuration:**
  - Model: `groq/deepseek-r1-distill-llama-70b`
  - System Prompt: `DIRECTOR_PROMPT` [autohedge/main.py:13-28]()

**`QuantAnalyst` Class** [autohedge/main.py:356-420]()
- **Purpose:** Performs technical and statistical analysis
- **Key Methods:**
  - `analyze(stock, thesis)` - Generate quantitative metrics [autohedge/main.py:380-419]()
- **Output Structure:** Technical scores, volume scores, trend strength, key levels
- **Agent Configuration:**
  - Model: `groq/deepseek-r1-distill-llama-70b`
  - System Prompt: `QUANT_PROMPT` [autohedge/main.py:32-45]()

**`RiskManager` Class** [autohedge/main.py:159-188]()
- **Purpose:** Evaluates position sizing and risk exposure
- **Key Methods:**
  - `assess_risk(stock, thesis, quant_analysis)` - Calculate risk metrics [autohedge/main.py:171-187]()
- **Output Structure:** Position size, max drawdown, market exposure, risk score
- **Agent Configuration:**
  - Model: `groq/deepseek-r1-distill-llama-70b`
  - System Prompt: `RISK_PROMPT` [autohedge/main.py:123-156]()

**`ExecutionAgent` Class** [autohedge/main.py:210-240]()
- **Purpose:** Generates structured order parameters
- **Key Methods:**
  - `generate_order(stock, thesis, risk_assessment)` - Create order details [autohedge/main.py:222-239]()
- **Output Structure:** Order type, quantity, entry/exit prices, stop loss, take profit
- **Agent Configuration:**
  - Model: `groq/deepseek-r1-distill-llama-70b`
  - System Prompt: `EXECUTION_PROMPT` [autohedge/main.py:191-207]()

#### Data Models

```mermaid
classDiagram
    class AutoHedgeOutput {
        +str id
        +Optional~str~ thesis
        +Optional~str~ risk_assessment
        +Optional~str~ order
        +str decision
        +str timestamp
        +str current_stock
    }
    
    class AutoHedgeOutputMain {
        +Optional~str~ name
        +Optional~str~ description
        +str id
        +Optional~list~ stocks
        +Optional~str~ task
        +str timestamp
        +List~AutoHedgeOutput~ logs
    }
    
    AutoHedgeOutputMain "1" *-- "many" AutoHedgeOutput : contains
```

**`AutoHedgeOutput`** [autohedge/main.py:102-110]() - Represents single stock analysis result  
**`AutoHedgeOutputMain`** [autohedge/main.py:112-120]() - Aggregates multiple stock results for a trading cycle

**Sources:** [autohedge/main.py:1-583]()

---

## API Layer Structure: `api/`

The API directory contains the FastAPI production server and HTTP test client for validation.

### File Organization

```mermaid
graph TB
    APIDir["api/ Directory"]
    
    APIServer["api.py<br/>476 lines<br/>FastAPI Server Implementation"]
    APITests["api_tests.py<br/>187 lines<br/>HTTP Test Client"]
    
    APIDir --> APIServer
    APIDir --> APITests
    
    APIServer --> FastAPIApp["AutoHedgeAPI.app<br/>FastAPI instance"]
    APIServer --> UserMgmt["User Management:<br/>users dict, api_keys dict"]
    APIServer --> TradeMgmt["Trade Management:<br/>trades dict"]
    APIServer --> Routes["REST Endpoints:<br/>/users, /trades, /analytics"]
    
    APITests --> TestClient["AutoHedgeAPI<br/>Test Client Class"]
    APITests --> TestMethods["Test Methods:<br/>test_create_trade,<br/>test_list_trades,<br/>test_get_analytics"]
```

### Module: `api/api.py`

This module implements a production-grade FastAPI server that wraps the core AutoHedge system.

#### Class Structure

**`AutoHedgeAPI` Class** [api/api.py:130-475]()

**Key Attributes:**
- `app: FastAPI` - FastAPI application instance [api/api.py:132-138]()
- `users: Dict[str, User]` - In-memory user database [api/api.py:140]()
- `api_keys: Dict[str, str]` - API key to user_id mapping [api/api.py:141]()
- `trades: Dict[str, TradeResponse]` - Trade history storage [api/api.py:142]()

**Key Methods:**
- `_get_current_user(api_key)` - Authenticate API requests [api/api.py:167-181]()
- `_setup_routes()` - Register all REST endpoints [api/api.py:201-443]()
- `run(host, port)` - Start Uvicorn server [api/api.py:460-469]()

#### REST Endpoint Mapping

```mermaid
graph LR
    subgraph "User Management Endpoints"
        PostUsers["POST /users<br/>create_user()<br/>Line 203-220"]
        GetUser["GET /users/me<br/>get_current_user()<br/>Line 222-226"]
        PutUser["PUT /users/me<br/>update_user()<br/>Line 228-245"]
    end
    
    subgraph "Trading Endpoints"
        PostTrades["POST /trades<br/>create_trade()<br/>Line 248-310"]
        GetTrades["GET /trades<br/>list_trades()<br/>Line 312-333"]
        GetTrade["GET /trades/{trade_id}<br/>get_trade()<br/>Line 335-356"]
        DelTrade["DELETE /trades/{trade_id}<br/>delete_trade()<br/>Line 358-379"]
    end
    
    subgraph "Analytics Endpoints"
        GetAnalytics["GET /analytics/history<br/>get_historical_analytics()<br/>Line 382-443"]
    end
```

#### Pydantic Models

| Model | Purpose | File Location |
|-------|---------|---------------|
| `User` | User profile with API key | [api/api.py:78-84]() |
| `UserCreate` | User registration request | [api/api.py:63-68]() |
| `UserUpdate` | Profile update request | [api/api.py:70-75]() |
| `TradingTask` | Trade execution request | [api/api.py:86-96]() |
| `TradeResponse` | Trade result with metrics | [api/api.py:98-107]() |
| `HistoricalAnalytics` | Performance statistics | [api/api.py:109-116]() |
| `TradeStatus` | Enum: PENDING, EXECUTING, COMPLETED, FAILED | [api/api.py:56-61]() |

**Sources:** [api/api.py:1-476]()

---

### Module: `api/api_tests.py`

This module provides an HTTP test client for validating the API server.

**`AutoHedgeAPI` Class (Test Client)** [api/api_tests.py:8-171]()
- **Note:** Different from `api/api.py:AutoHedgeAPI` - this is a test client, not the server
- **Key Methods:**
  - `create_user()` - Register and get API key [api/api_tests.py:15-52]()
  - `test_create_trade()` - Submit trading task [api/api_tests.py:106-123]()
  - `test_list_trades()` - Fetch trade history [api/api_tests.py:125-136]()
  - `test_get_analytics()` - Retrieve performance metrics [api/api_tests.py:138-149]()
  - `run_all_tests()` - Execute full test suite [api/api_tests.py:151-171]()

**Sources:** [api/api_tests.py:1-187]()

---

## Experimental Features Structure: `experimental/`

This directory contains in-development features that extend AutoHedge's capabilities.

### Module Overview

```mermaid
graph TB
    ExpDir["experimental/ Directory"]
    
    MM["market_making.py<br/>MarketMaker Class"]
    BTC["btc_agent.py<br/>BTCTransactionMonitor"]
    CryptoWrap["crypto_agent_wrapper.py<br/>CryptoAgentWrapper"]
    
    ExpDir --> MM
    ExpDir --> BTC
    ExpDir --> CryptoWrap
    
    MM --> MMFeatures["Features:<br/>- Simulated order book<br/>- CSV trade logging<br/>- Backtesting support"]
    
    BTC --> BTCFeatures["Features:<br/>- Real-time Bitcoin monitoring<br/>- Transaction analysis<br/>- AI-powered insights"]
    
    CryptoWrap --> CWFeatures["Features:<br/>- CryptoAgent integration<br/>- Multi-coin analysis<br/>- Market data aggregation"]
```

### Module: `experimental/crypto_agent_wrapper.py`

**`CryptoAgentWrapper` Class** [experimental/crypto_agent_wrapper.py:10-42]()

**Purpose:** Wraps the external `CryptoAgent` library for integration with AutoHedge's architecture

**Key Attributes:**
- `model: OpenAIChat` - GPT-4o-mini model instance [experimental/crypto_agent_wrapper.py:13-17]()
- `input_agent: Agent` - Swarms agent for crypto analysis [experimental/crypto_agent_wrapper.py:18-31]()
- `crypto_analyzer: CryptoAgent` - CryptoAgent instance [experimental/crypto_agent_wrapper.py:32-34]()

**Key Methods:**
- `run(coin_id, analysis_prompt)` - Analyze cryptocurrency [experimental/crypto_agent_wrapper.py:36-42]()

**Sources:** [experimental/crypto_agent_wrapper.py:1-52]()

---

## Brokerage Integration Structure: `brokerage_tools/`

This directory contains client wrappers for real brokerage APIs. These are production-ready but not yet integrated into the main trading cycle.

### Integration Overview

```mermaid
graph LR
    BrokerDir["brokerage_tools/ Directory"]
    
    TDA["td_ameritrade.py<br/>TDAmeritradeClient"]
    ETrade["e_trade_wrapper.py<br/>ETradeClient"]
    TS["trade_station.py<br/>TradeStation Functions"]
    
    BrokerDir --> TDA
    BrokerDir --> ETrade
    BrokerDir --> TS
    
    TDA --> TDAAuth["OAuth 2.0 Bearer<br/>Token Authentication"]
    TDA --> TDAMethods["Methods:<br/>- place_order()<br/>- get_account_info()"]
    
    ETrade --> ETradeAuth["OAuth 1.0a<br/>Authentication"]
    ETrade --> ETradeMethods["Methods:<br/>- place_order()<br/>- get_account_balance()"]
    
    TS --> TSAuth["Bearer Token<br/>Authentication"]
    TS --> TSMethods["Functions:<br/>- confirm_order()"]
```

**Key Features:**

| Client | Authentication | Primary Methods | Status |
|--------|----------------|-----------------|--------|
| `TDAmeritradeClient` | OAuth 2.0 | `place_order()`, `get_account_info()` | Ready |
| `ETradeClient` | OAuth 1.0a | `place_order()`, `get_account_balance()` | Ready |
| TradeStation | Bearer Token | `confirm_order()` | Ready |

**Future Integration Path:** These clients will be integrated into `ExecutionAgent` to enable live order execution. Currently, the system generates order parameters but does not submit them to brokers.

**Sources:** System diagrams (files not provided but referenced in architecture)

---

## Configuration and Build Files

The repository root contains several critical configuration files that define dependencies, build process, and runtime environment.

### Configuration File Mapping

```mermaid
graph TB
    Root["Repository Root"]
    
    PyProject["pyproject.toml<br/>Poetry Build Configuration"]
    Reqs["requirements.txt<br/>Pip Dependencies"]
    Env[".env<br/>Environment Variables"]
    Example["example.py<br/>Usage Demonstrations"]
    
    Root --> PyProject
    Root --> Reqs
    Root --> Env
    Root --> Example
    
    PyProject --> ProjMeta["Project Metadata:<br/>name, version, description"]
    PyProject --> DepsList["Dependencies:<br/>swarms, tickr-agent,<br/>pydantic, loguru"]
    PyProject --> ToolConfig["Tool Configuration:<br/>ruff, black, mypy"]
    
    Reqs --> RuntimeDeps["Runtime Dependencies<br/>Generated from pyproject.toml"]
    
    Env --> EnvVars["Required Variables:<br/>OPENAI_API_KEY<br/>WORKSPACE_DIR"]
    
    Example --> UsagePatterns["Usage Patterns:<br/>Direct library import<br/>Multi-stock analysis"]
```

### File Purposes

**`pyproject.toml`**
- Defines package metadata and version
- Lists all dependencies with version constraints
- Configures development tools (ruff, black, mypy)
- Primary source for [Dependencies and Build System](#8.2)

**`requirements.txt`**
- Pip-installable dependency list
- Generated from `pyproject.toml`
- Used for environments without Poetry

**`.env`**
- Stores API keys and configuration
- Required variables: `OPENAI_API_KEY`, `WORKSPACE_DIR`
- Not committed to version control
- See [Configuration and Environment Setup](#2.3) for details

**`example.py`**
- Demonstrates direct Python library usage
- Shows `AutoHedge` class initialization and execution
- Primary reference for [Python Library Usage](#4.1)

**Sources:** System diagrams, repository structure

---

## Output and Data Directories

AutoHedge creates several runtime directories for storing logs, analysis results, and agent state.

### Directory Creation and Usage

```mermaid
graph TB
    Runtime["Runtime Directories<br/>Created at execution time"]
    
    Outputs["outputs/<br/>Analysis Results"]
    Logs["logs/<br/>System Logs"]
    Workspace["WORKSPACE_DIR<br/>Agent State"]
    
    Runtime --> Outputs
    Runtime --> Logs
    Runtime --> Workspace
    
    Outputs --> JSONFiles["JSON Files:<br/>analysis-{uuid}.json<br/>Contains AutoHedgeOutputMain"]
    Outputs --> CreatedBy1["Created by:<br/>AutoHedge.__init__()<br/>Line 458-459"]
    
    Logs --> LogFiles["Log Files:<br/>trading_system_{time}.log<br/>autohedge_{time}.log"]
    Logs --> Rotation["Rotation:<br/>500 MB size limit<br/>10 day retention"]
    Logs --> CreatedBy2["Created by:<br/>Loguru configuration<br/>api.py Line 119-127"]
    
    Workspace --> AgentState["Agent State:<br/>Conversation history<br/>Model checkpoints"]
    Workspace --> CreatedBy3["Created by:<br/>Swarms framework<br/>Via WORKSPACE_DIR env var"]
```

### Directory Details

**`outputs/` Directory**
- **Purpose:** Stores JSON analysis results for each trading cycle
- **Creation:** [autohedge/main.py:458-459]() in `AutoHedge.__init__()`
- **File Format:** `analysis-{uuid}.json` containing `AutoHedgeOutputMain` model
- **Configured via:** `output_dir` parameter (default: "outputs")

**`logs/` Directory**
- **Purpose:** Persistent debug and audit logs
- **Creation:** Loguru auto-creates on first log write
- **File Naming:** 
  - API logs: `autohedge_{time}.log` [api/api.py:120]()
  - Core system logs: `trading_system_{time}.log`
- **Rotation Policy:** 500 MB per file, 10 day retention [api/api.py:121-122]()

**`WORKSPACE_DIR` Environment Variable**
- **Purpose:** Swarms framework stores agent state and conversation history
- **Location:** Defined in `.env` file
- **Contents:** Internal Swarms API artifacts, not directly accessed by AutoHedge code
- **Importance:** Required for Swarms agent persistence features

**Sources:** [autohedge/main.py:458-459](), [api/api.py:119-127]()

---

## Import and Dependency Graph

This diagram shows how modules depend on each other within the codebase and what external packages they import.

```mermaid
graph TB
    subgraph "External Dependencies"
        Swarms["swarms<br/>Agent, Conversation"]
        Tickr["tickr_agent<br/>TickrAgent"]
        Pydantic["pydantic<br/>BaseModel"]
        Loguru["loguru<br/>logger"]
        FastAPI["fastapi<br/>FastAPI, HTTPException"]
        OpenAI["OpenAI API<br/>via swarms"]
    end
    
    subgraph "autohedge Package"
        MainPy["autohedge/main.py<br/>Imports:<br/>swarms, tickr_agent,<br/>pydantic, loguru"]
        InitPy["autohedge/__init__.py<br/>Imports:<br/>autohedge.main"]
    end
    
    subgraph "api Package"
        APIPy["api/api.py<br/>Imports:<br/>fastapi, loguru,<br/>pydantic, autohedge.main"]
        APITestPy["api/api_tests.py<br/>Imports:<br/>requests, json"]
    end
    
    subgraph "experimental Package"
        CryptoWrap["experimental/crypto_agent_wrapper.py<br/>Imports:<br/>swarms, swarm_models,<br/>cryptoagent"]
    end
    
    subgraph "Example Usage"
        ExamplePy["example.py<br/>Imports:<br/>autohedge"]
    end
    
    Swarms --> MainPy
    Tickr --> MainPy
    Pydantic --> MainPy
    Loguru --> MainPy
    
    MainPy --> InitPy
    InitPy --> APIPy
    InitPy --> ExamplePy
    
    FastAPI --> APIPy
    Loguru --> APIPy
    Pydantic --> APIPy
    
    Swarms --> CryptoWrap
    
    OpenAI -.->|"via swarms"| MainPy
```

**Key Observations:**

1. **Core Package (`autohedge/main.py`) has four primary dependencies:**
   - `swarms` - Agent orchestration and LLM integration
   - `tickr_agent` - Market data collection
   - `pydantic` - Data validation and serialization
   - `loguru` - Structured logging

2. **API Layer imports core package:**
   - `api/api.py` imports `AutoHedge` from `autohedge.main` [api/api.py:21]()
   - Creates isolation between library and API layers

3. **Test client is standalone:**
   - `api/api_tests.py` only imports standard library (`requests`, `json`)
   - Does not import `autohedge` package
   - Tests via HTTP, not direct Python imports

4. **Experimental features are isolated:**
   - No imports between `experimental/` and `autohedge/` packages
   - Can be removed without affecting core functionality

**Sources:** [autohedge/main.py:1-10](), [autohedge/__init__.py:1](), [api/api.py:1-21](), [api/api_tests.py:1-5](), [experimental/crypto_agent_wrapper.py:1-7]()

---

## Class Hierarchy and Relationships

This diagram maps the relationships between major classes in the codebase.

```mermaid
classDiagram
    class AutoHedge {
        +List~str~ stocks
        +TradingDirector director
        +QuantAnalyst quant
        +RiskManager risk
        +ExecutionAgent execution
        +Conversation conversation
        +run(task: str) List
    }
    
    class TradingDirector {
        +Agent director_agent
        +TickrAgent tickr
        +generate_thesis(task, stock) str
        +make_decision(task, thesis) str
    }
    
    class QuantAnalyst {
        +Agent quant_agent
        +analyze(stock, thesis) str
    }
    
    class RiskManager {
        +Agent risk_agent
        +assess_risk(stock, thesis, analysis) str
    }
    
    class ExecutionAgent {
        +Agent execution_agent
        +generate_order(stock, thesis, risk) str
    }
    
    class AutoHedgeAPI {
        +FastAPI app
        +Dict users
        +Dict api_keys
        +Dict trades
        +run(host, port) None
        -_get_current_user(api_key) User
        -_setup_routes() None
    }
    
    class AutoHedgeOutput {
        +str id
        +str thesis
        +str risk_assessment
        +str order
        +str decision
        +str current_stock
    }
    
    class User {
        +str id
        +str api_key
        +str username
        +str fund_name
    }
    
    class TradingTask {
        +List~str~ stocks
        +str task
        +float allocation
    }
    
    AutoHedge "1" *-- "1" TradingDirector : orchestrates
    AutoHedge "1" *-- "1" QuantAnalyst : orchestrates
    AutoHedge "1" *-- "1" RiskManager : orchestrates
    AutoHedge "1" *-- "1" ExecutionAgent : orchestrates
    AutoHedge ..> AutoHedgeOutput : produces
    
    AutoHedgeAPI "1" ..> "many" AutoHedge : instantiates
    AutoHedgeAPI "1" o-- "many" User : manages
    AutoHedgeAPI ..> TradingTask : accepts
    
    TradingDirector ..> TickrAgent : uses for data
    TradingDirector ..> Agent : contains
    QuantAnalyst ..> Agent : contains
    RiskManager ..> Agent : contains
    ExecutionAgent ..> Agent : contains
```

**Relationship Types:**
- **Composition (solid diamond):** `AutoHedge` owns and manages all four agent classes
- **Aggregation (hollow diamond):** `AutoHedgeAPI` manages users but users exist independently
- **Dependency (dashed arrow):** Classes use but don't own other classes
- **Agent containment:** Each specialized class wraps a Swarms `Agent` instance

**Sources:** [autohedge/main.py:422-583]() (AutoHedge), [autohedge/main.py:242-354]() (TradingDirector), [api/api.py:130-475]() (AutoHedgeAPI)

---

# Page: Dependencies and Build System

# Dependencies and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive reference for AutoHedge's dependency management and build system configuration. It covers the Poetry build system setup, all runtime and development dependencies, package metadata, and code quality tool configurations. This is essential for developers who need to understand the project's dependency tree, set up development environments, or modify build configurations.

For installation instructions and environment setup, see [Configuration and Environment Setup](#2.3). For project structure and module organization, see [Project Structure](#8.1). For code quality tools usage, see [Code Quality and Tooling](#8.3).

---

## Build System Overview

AutoHedge uses **Poetry** as its dependency management and build system. Poetry provides deterministic dependency resolution, virtual environment management, and package building capabilities.

### Build System Configuration

The build system is declared in [pyproject.toml:1-3]():

```toml
[build-system]
requires = ["poetry-core>=1.0.0"]
build-backend = "poetry.core.masonry.api"
```

This configuration specifies:
- **Build Backend**: `poetry.core.masonry.api` - Poetry's PEP 517-compliant build backend
- **Build Requirements**: `poetry-core>=1.0.0` - The core Poetry library required for building

**Sources**: [pyproject.toml:1-3]()

### Package Metadata

The project metadata is defined in [pyproject.toml:5-22]():

| Metadata Field | Value | Purpose |
|----------------|-------|---------|
| `name` | `autohedge` | Package name for PyPI distribution |
| `version` | `0.1.0` | Current version (semantic versioning) |
| `description` | `autohedge - TGSC` | Short package description |
| `license` | `MIT` | Open source license type |
| `authors` | `Kye Gomez <kye@apac.ai>` | Package maintainer |
| `python` | `^3.10` | Minimum Python version requirement |
| `homepage` | GitHub repository | Project website |
| `repository` | GitHub repository | Source code location |
| `readme` | `README.md` | Documentation file |

The package is classified as:
- **Development Status**: Beta (4 - Beta)
- **Audience**: Developers
- **Topic**: Scientific/Engineering - Artificial Intelligence
- **Python Version**: 3.9+ (with ^3.10 minimum in dependencies)

**Sources**: [pyproject.toml:5-22]()

---

## Dependency Architecture

### Dependency Hierarchy

```mermaid
graph TB
    subgraph "AutoHedge Package"
        AH["autohedge<br/>Main Package"]
    end
    
    subgraph "Core Runtime Dependencies"
        SW["swarms<br/>Agent orchestration framework"]
        TK["tickr-agent<br/>Market data aggregation"]
        PY["pydantic<br/>Data validation"]
        LG["loguru<br/>Logging"]
        SM["swarm-models<br/>Model utilities"]
    end
    
    subgraph "API Server Dependencies (Optional)"
        FA["fastapi<br/>Web framework"]
        UV["uvicorn<br/>ASGI server"]
        RQ["requests<br/>HTTP client"]
    end
    
    subgraph "Development Dependencies"
        RF["ruff<br/>Linter"]
        BL["black<br/>Formatter"]
        TP["types-*<br/>Type stubs"]
        MP["mypy-protobuf<br/>Type generation"]
    end
    
    subgraph "Transitive Dependencies"
        OA["openai<br/>LLM API client"]
        CB["coinbase/binance APIs<br/>Market data sources"]
    end
    
    AH --> SW
    AH --> TK
    AH --> PY
    AH --> LG
    AH --> SM
    AH -.->|"API mode only"| FA
    AH -.->|"API mode only"| UV
    AH -.->|"API mode only"| RQ
    
    SW --> OA
    TK --> CB
    
    AH -.->|"dev only"| RF
    AH -.->|"dev only"| BL
    AH -.->|"dev only"| TP
    AH -.->|"dev only"| MP
```

**Diagram: AutoHedge Dependency Tree** - Shows the relationship between AutoHedge and its direct and transitive dependencies. Solid arrows indicate required runtime dependencies, dashed arrows indicate optional or development dependencies.

**Sources**: [pyproject.toml:24-31](), [requirements.txt:1-8]()

---

## Core Runtime Dependencies

The core dependencies are defined in [pyproject.toml:24-31]() with open version constraints (`*`), allowing Poetry to resolve the latest compatible versions.

### Agent Orchestration: `swarms`

**Declaration**: [pyproject.toml:26]()

```toml
swarms = "*"
```

The `swarms` package is the foundational framework for multi-agent orchestration. It provides:
- **Agent class**: Base class for all trading agents (Director, Quant, Risk, Execution)
- **Conversation management**: Logging and tracking agent interactions
- **World API integration**: Centralized agent data logging
- **LLM integration**: Interfaces to OpenAI and other model providers

**Usage in codebase**: All agent instances in `autohedge/main.py` are created using `Agent` from `swarms`. The system prompt, model configuration, and conversation logging all rely on Swarms infrastructure.

**Transitive dependencies**: 
- `openai` - For LLM API access
- `pydantic` - For data validation (shared with AutoHedge)
- Various model provider SDKs

### Market Data: `tickr-agent`

**Declaration**: [pyproject.toml:27]()

```toml
tickr-agent = "*"
```

The `tickr-agent` package aggregates market data from multiple sources:
- **Coinbase API**: Spot cryptocurrency prices
- **Binance API**: Ticker and trading data
- **Yahoo Finance**: Historical equity data
- **Fallback mechanisms**: Automatic source switching on failures

**Usage in codebase**: The TradingDirector agent uses `TickrAgent` to fetch real-time market data for stocks being analyzed. This is a critical dependency as the Director's thesis generation relies on current market prices and trends.

### Data Validation: `pydantic`

**Declaration**: [pyproject.toml:28]()

```toml
pydantic = "*"
```

Pydantic provides runtime data validation and schema enforcement:
- **Output model**: `AutoHedgeOutput` class validates all system outputs
- **Type safety**: Ensures data integrity across agent pipeline
- **Serialization**: JSON encoding/decoding for API responses

**Usage in codebase**: The `AutoHedgeOutput` model in `autohedge/main.py` uses Pydantic's `BaseModel` to define the structure of trading analysis results.

### Logging: `loguru`

**Declaration**: [pyproject.toml:29]()

```toml
loguru = "*"
```

Loguru provides enhanced logging capabilities:
- **Log rotation**: Automatic file rotation at 500MB
- **Structured logging**: Timestamped, colored terminal output
- **Exception handling**: Automatic traceback capture
- **File persistence**: Logs stored in `trading_system_*.log` files

**Usage in codebase**: All trading operations, agent interactions, and system events are logged using Loguru's logger instance.

### Model Utilities: `swarm-models`

**Declaration**: [pyproject.toml:30]()

```toml
swarm-models = "*"
```

The `swarm-models` package provides model configuration and utilities:
- **Model registry**: Available LLM models and their capabilities
- **Configuration helpers**: Model parameter setup
- **Provider abstractions**: Unified interface across model providers

**Usage in codebase**: Used by agents to configure their LLM models, particularly for the `deepseek-r1-distill-llama-70b` model used across all agents.

**Sources**: [pyproject.toml:24-31]()

---

## API Server Dependencies

The FastAPI server has additional dependencies defined in [requirements.txt:6-8]():

### Web Framework: `fastapi`

**Declaration**: [requirements.txt:6]()

```plaintext
fastapi
```

FastAPI provides the REST API framework:
- **Route handlers**: `/trades`, `/analytics`, `/users` endpoints
- **Request validation**: Automatic Pydantic model validation
- **OpenAPI docs**: Auto-generated API documentation
- **Dependency injection**: Authentication and user management

**Usage in codebase**: The `AutoHedgeAPI` class in `autohedge/api.py` inherits from FastAPI's application instance.

### ASGI Server: `uvicorn`

**Declaration**: [requirements.txt:7]()

```plaintext
uvicorn
```

Uvicorn is the ASGI server that runs the FastAPI application:
- **Async support**: Non-blocking request handling
- **WebSocket support**: For future real-time features
- **Production-ready**: Process management and graceful shutdown

**Usage in codebase**: The API is launched using `uvicorn.run()` with the AutoHedgeAPI application instance.

### HTTP Client: `requests`

**Declaration**: [requirements.txt:8]()

```plaintext
requests
```

Requests library is used for HTTP client operations:
- **API testing**: The test client in `api_tests.py` uses requests
- **External API calls**: Brokerage API wrappers use requests for HTTP communication
- **Data fetching**: Supplementary data source access

**Usage in codebase**: The `api_tests.py` script and brokerage integration tools (`td_ameritrade.py`, `e_trade_wrapper.py`) use requests for HTTP operations.

**Sources**: [requirements.txt:6-8]()

---

## Development Dependencies

Development dependencies are isolated in a Poetry dependency group to avoid polluting production environments.

### Linting and Type Checking

Defined in [pyproject.toml:33-41]():

```toml
[tool.poetry.group.lint.dependencies]
ruff = "^0.1.6"
types-toml = "^0.10.8.1"
types-redis = "^4.3.21.6"
types-pytz = "^2023.3.0.0"
black = "^23.1.0"
types-chardet = "^5.0.4.6"
mypy-protobuf = "^3.0.0"
```

| Package | Version | Purpose |
|---------|---------|---------|
| `ruff` | ^0.1.6 | Fast Python linter (replaces flake8, isort, pylint) |
| `black` | ^23.1.0 | Opinionated code formatter |
| `mypy-protobuf` | ^3.0.0 | Generate type stubs for Protocol Buffers |
| `types-toml` | ^0.10.8.1 | Type stubs for TOML parsing |
| `types-redis` | ^4.3.21.6 | Type stubs for Redis client |
| `types-pytz` | ^2023.3.0.0 | Type stubs for timezone handling |
| `types-chardet` | ^5.0.4.6 | Type stubs for character encoding detection |

**Note**: Some type stub packages (redis, pytz, chardet) suggest dependencies that may not be directly used in the current codebase, indicating these are inherited from transitive dependencies or prepared for future features.

**Sources**: [pyproject.toml:33-41]()

---

## Code Quality Tool Configuration

### Autopep8 Configuration

Defined in [pyproject.toml:43-48]():

```toml
[tool.autopep8]
max_line_length = 80
ignore = "E501,W6"
in-place = true
recursive = true
aggressive = 3
```

Configuration details:
- **Line length**: 80 characters (strict PEP 8 compliance)
- **Ignored rules**: E501 (line too long), W6 (deprecated features)
- **Modification mode**: In-place file editing
- **Scope**: Recursive directory traversal
- **Aggressiveness**: Level 3 (applies non-whitespace fixes)

### Ruff Configuration

Defined in [pyproject.toml:51-52]():

```toml
[tool.ruff]
line-length = 70
```

Ruff is configured with a **70-character line length**, which is more strict than autopep8's 80 characters. This ensures compact, readable code.

### Black Configuration

Defined in [pyproject.toml:54-57]():

```toml
[tool.black]
line-length = 70
target-version = ['py38']
preview = true
```

Black configuration:
- **Line length**: 70 characters (matches Ruff)
- **Target version**: Python 3.8 (though dependencies require 3.10+)
- **Preview mode**: Enabled (uses experimental formatting rules)

**Note**: There's a discrepancy between Black's target version (py38) and the package's minimum Python version (^3.10). The effective minimum is 3.10 based on the dependency declaration.

**Sources**: [pyproject.toml:43-58]()

---

## Build and Installation Workflow

```mermaid
graph LR
    subgraph "Development Setup"
        Clone["git clone<br/>repository"]
        Poetry["poetry install"]
        Env["Configure .env<br/>OPENAI_API_KEY"]
    end
    
    subgraph "Dependency Resolution"
        Lock["poetry.lock<br/>generation"]
        Resolve["Dependency<br/>resolution"]
        VEnv["Virtual environment<br/>creation"]
    end
    
    subgraph "Package Installation"
        CoreDeps["Install core deps<br/>swarms, tickr-agent,<br/>pydantic, loguru"]
        DevDeps["Install dev deps<br/>ruff, black, mypy"]
        Scripts["Install CLI<br/>entry points"]
    end
    
    subgraph "Production Deployment"
        Build["poetry build"]
        Wheel["Build .whl<br/>distribution"]
        PyPI["pip install autohedge"]
    end
    
    Clone --> Poetry
    Poetry --> Lock
    Lock --> Resolve
    Resolve --> VEnv
    VEnv --> CoreDeps
    CoreDeps --> DevDeps
    DevDeps --> Env
    
    Build --> Wheel
    Wheel --> PyPI
```

**Diagram: Build and Installation Workflow** - Shows the process from repository cloning to package installation, including dependency resolution and virtual environment setup.

**Sources**: [pyproject.toml:1-58](), [requirements.txt:1-8]()

### Installation Methods

**Method 1: Poetry (Recommended for Development)**
```bash
poetry install  # Installs all dependencies including dev group
poetry install --no-dev  # Production dependencies only
```

**Method 2: Pip with requirements.txt**
```bash
pip install -r requirements.txt  # Core dependencies only
```

**Method 3: Pip from source**
```bash
pip install -e .  # Editable install using pyproject.toml
```

**Method 4: Pip from built package**
```bash
poetry build  # Creates dist/autohedge-0.1.0.tar.gz and .whl
pip install dist/autohedge-0.1.0-py3-none-any.whl
```

---

## Dependency Version Management

### Version Constraint Strategy

AutoHedge uses **open version constraints** (`*`) for all runtime dependencies, as seen in [pyproject.toml:26-30](). This approach:

**Advantages**:
- Always installs the latest compatible versions
- Receives bug fixes and performance improvements automatically
- Reduces maintenance burden of dependency updates

**Disadvantages**:
- Potential breaking changes from major version bumps
- Non-deterministic builds without `poetry.lock`
- Requires robust testing to catch compatibility issues

### Version Constraint Syntax

```mermaid
graph TB
    subgraph "Poetry Version Constraints"
        Star["* (wildcard)<br/>Latest version"]
        Caret["^X.Y.Z (caret)<br/>Compatible with X.Y.Z"]
        Tilde["~X.Y.Z (tilde)<br/>Patch versions only"]
        Exact["==X.Y.Z<br/>Exact version"]
        Range[">=X.Y.Z,<A.B.C<br/>Range"]
    end
    
    subgraph "AutoHedge Usage"
        Runtime["Runtime deps:<br/>swarms = '*'<br/>pydantic = '*'"]
        Dev["Dev deps:<br/>ruff = '^0.1.6'<br/>black = '^23.1.0'"]
    end
    
    subgraph "Python Version"
        PyMin["python = '^3.10'<br/>Minimum 3.10,<br/>allows 3.11, 3.12"]
    end
    
    Star -.->|"Used for"| Runtime
    Caret -.->|"Used for"| Dev
    Caret -.->|"Used for"| PyMin
```

**Diagram: Version Constraint Patterns** - Illustrates different version constraint syntaxes and how they're applied in AutoHedge's dependency declarations.

**Sources**: [pyproject.toml:24-41]()

---

## Transitive Dependency Analysis

### Critical Transitive Dependencies

AutoHedge's direct dependencies introduce several critical transitive dependencies:

**From `swarms`**:
- `openai` - Required for all LLM agent operations
- `anthropic` - Alternative LLM provider support
- `tenacity` - Retry logic for API calls
- `python-dotenv` - Environment variable loading

**From `tickr-agent`**:
- `yfinance` - Yahoo Finance data access
- `requests` - HTTP client for API calls
- Market API SDKs (Coinbase, Binance)

**From `fastapi`**:
- `starlette` - ASGI framework foundation
- `uvloop` - High-performance event loop (optional)
- `python-multipart` - File upload handling

**From `pydantic`**:
- `typing-extensions` - Enhanced type hints
- `pydantic-core` - Rust-based validation engine

### Managing Transitive Dependencies

Poetry automatically resolves and locks transitive dependencies in `poetry.lock`. This ensures:
- **Deterministic builds**: Same versions across environments
- **Conflict resolution**: Automatic handling of version conflicts
- **Security updates**: Controlled updates via `poetry update`

**Best practices**:
1. Commit `poetry.lock` to version control for reproducibility
2. Regularly run `poetry update` to get security patches
3. Use `poetry show --tree` to inspect the dependency tree
4. Pin direct dependencies when stability is critical

**Sources**: [pyproject.toml:24-31]()

---

## Dependency Configuration Map

```mermaid
graph TB
    subgraph "Configuration Files"
        PyProject["pyproject.toml<br/>Source of Truth"]
        Reqs["requirements.txt<br/>Simplified List"]
        Lock["poetry.lock<br/>Locked Versions"]
    end
    
    subgraph "Configuration Sections"
        BuildSys["[build-system]<br/>Poetry backend"]
        ToolPoetry["[tool.poetry]<br/>Package metadata"]
        DepMain["[tool.poetry.dependencies]<br/>Runtime deps"]
        DepLint["[tool.poetry.group.lint.dependencies]<br/>Dev deps"]
        ToolRuff["[tool.ruff]<br/>Linter config"]
        ToolBlack["[tool.black]<br/>Formatter config"]
        ToolAutopep["[tool.autopep8]<br/>Formatter config"]
    end
    
    PyProject --> BuildSys
    PyProject --> ToolPoetry
    PyProject --> DepMain
    PyProject --> DepLint
    PyProject --> ToolRuff
    PyProject --> ToolBlack
    PyProject --> ToolAutopep
    
    PyProject -.->|"Generates"| Lock
    PyProject -.->|"Simplified to"| Reqs
```

**Diagram: Configuration File Structure** - Maps the sections within `pyproject.toml` and their relationships to other configuration artifacts.

**Sources**: [pyproject.toml:1-58](), [requirements.txt:1-8]()

---

## Summary

### Key Dependency Facts

| Category | Count | Details |
|----------|-------|---------|
| **Core Runtime Dependencies** | 5 | swarms, tickr-agent, pydantic, loguru, swarm-models |
| **API Dependencies** | 3 | fastapi, uvicorn, requests |
| **Development Dependencies** | 7 | ruff, black, mypy-protobuf, 4 type stub packages |
| **Minimum Python Version** | 3.10 | Declared as `^3.10` |
| **Build System** | Poetry | Using poetry-core >=1.0.0 |
| **Version Strategy** | Open (`*`) | For all runtime dependencies |

### Dependency Management Commands

```bash
# Install all dependencies (including dev)
poetry install

# Install production dependencies only
poetry install --no-dev

# Update all dependencies to latest compatible versions
poetry update

# Add a new dependency
poetry add <package-name>

# Add a development dependency
poetry add --group lint <package-name>

# Show dependency tree
poetry show --tree

# Export requirements.txt
poetry export -f requirements.txt --output requirements.txt
```

### Configuration Tool Summary

The project uses three formatters/linters with slightly different configurations:
- **autopep8**: 80-character lines, aggressive level 3
- **ruff**: 70-character lines, fast linting
- **black**: 70-character lines, preview mode enabled

**Recommendation**: Standardize on **ruff** + **black** (both at 70 characters) and consider removing autopep8 to avoid configuration conflicts.

**Sources**: [pyproject.toml:1-58](), [requirements.txt:1-8]()

---

# Page: Code Quality and Tooling

# Code Quality and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document describes the code quality tools and configurations used in the AutoHedge project to maintain consistent code style, enforce best practices, and perform static type analysis. The tooling setup includes linting with `ruff`, formatting with `black` and `autopep8`, and type checking dependencies for `mypy`. All configurations are centralized in the `pyproject.toml` file.

For information about the overall project structure and dependencies, see [Dependencies and Build System](#8.2). For testing approaches, see [Testing and Validation](#8.4).

## Tooling Stack Overview

AutoHedge uses a multi-layered approach to code quality:

| Tool | Purpose | Configuration Location |
|------|---------|------------------------|
| **Ruff** | Fast Python linter (replaces flake8, isort, pylint) | `[tool.ruff]` |
| **Black** | Opinionated code formatter | `[tool.black]` |
| **Autopep8** | PEP 8 compliant formatter | `[tool.autopep8]` |
| **Mypy** | Static type checker | Dependencies only (no config) |

**Tooling Selection Diagram**

```mermaid
graph TB
    subgraph "Code Quality Pipeline"
        Code["Python Source Files<br/>autohedge/*.py"]
        
        Lint["Linting<br/>━━━━━━━━━━━<br/>ruff"]
        Format["Formatting<br/>━━━━━━━━━━━<br/>black + autopep8"]
        Type["Type Checking<br/>━━━━━━━━━━━<br/>mypy"]
        
        Code --> Lint
        Code --> Format
        Code --> Type
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml<br/>━━━━━━━━━━━<br/>[tool.ruff]<br/>[tool.black]<br/>[tool.autopep8]"]
    end
    
    subgraph "Dependencies"
        LintDeps["[tool.poetry.group.lint.dependencies]<br/>━━━━━━━━━━━<br/>ruff ^0.1.6<br/>black ^23.1.0<br/>types-* packages<br/>mypy-protobuf ^3.0.0"]
    end
    
    PyProject --> Lint
    PyProject --> Format
    LintDeps --> Type
    
    Lint --> Output["Quality Assurance"]
    Format --> Output
    Type --> Output
```

**Sources:** [pyproject.toml:1-58]()

## Linting Configuration (Ruff)

### Ruff Setup

Ruff is configured as the primary linter for the AutoHedge project. It provides fast, Rust-based linting that replaces multiple traditional Python linting tools.

**Configuration:**

[pyproject.toml:51-52]() defines the Ruff configuration:

```toml
[tool.ruff]
line-length = 70
```

**Key Settings:**

| Setting | Value | Rationale |
|---------|-------|-----------|
| `line-length` | 70 | Narrow line length for improved readability on smaller screens and side-by-side diffs |

### Ruff Dependency

The Ruff package is installed as part of the `lint` dependency group:

[pyproject.toml:33-34]() specifies:

```toml
[tool.poetry.group.lint.dependencies]
ruff = "^0.1.6"
```

This ensures Ruff version 0.1.6 or higher (but below 0.2.0) is installed for development environments.

**Sources:** [pyproject.toml:33-34](), [pyproject.toml:51-52]()

## Formatting Configuration

AutoHedge employs two formatters: Black for general-purpose formatting and Autopep8 for PEP 8-specific corrections. Both are configured to maintain consistency across the codebase.

### Black Configuration

Black is the primary code formatter with opinionated defaults.

**Configuration:**

[pyproject.toml:54-57]() defines the Black settings:

```toml
[tool.black]
line-length = 70
target-version = ['py38']
preview = true
```

**Black Configuration Table:**

| Setting | Value | Description |
|---------|-------|-------------|
| `line-length` | 70 | Matches Ruff's line length for consistency |
| `target-version` | `['py38']` | Formats code for Python 3.8+ compatibility |
| `preview` | `true` | Enables preview-style formatting features |

The `target-version` setting ensures Black produces code compatible with Python 3.8+, though the project itself requires Python 3.10+ ([pyproject.toml:25]()).

**Black Dependency:**

[pyproject.toml:38]() includes Black in the lint dependencies:

```toml
black = "^23.1.0"
```

### Autopep8 Configuration

Autopep8 provides PEP 8-compliant formatting with aggressive transformation options.

**Configuration:**

[pyproject.toml:43-48]() defines the Autopep8 settings:

```toml
[tool.autopep8]
max_line_length = 80
ignore = "E501,W6"
in-place = true
recursive = true
aggressive = 3
```

**Autopep8 Configuration Table:**

| Setting | Value | Description |
|---------|-------|-------------|
| `max_line_length` | 80 | Slightly longer than Black/Ruff (70) for flexibility |
| `ignore` | `"E501,W6"` | Ignores line-too-long (E501) and whitespace warnings (W6) |
| `in-place` | `true` | Modifies files directly rather than outputting to stdout |
| `recursive` | `true` | Processes all Python files in subdirectories |
| `aggressive` | 3 | Maximum aggressiveness level for transformations |

**Notable Configuration Differences:**

The line length discrepancy (80 vs 70) between Autopep8 and Black/Ruff creates a potential conflict. In practice, Black's 70-character limit takes precedence as it's typically run after Autopep8.

**Formatting Pipeline Diagram**

```mermaid
graph LR
    subgraph "Formatting Workflow"
        Source["Python File<br/>autohedge/main.py"]
        
        Step1["autopep8<br/>━━━━━━━━━━━<br/>PEP 8 fixes<br/>aggressive=3<br/>max_line=80"]
        
        Step2["black<br/>━━━━━━━━━━━<br/>Opinionated style<br/>line-length=70<br/>target=py38"]
        
        Result["Formatted Output<br/>70 char lines<br/>PEP 8 compliant<br/>Black style"]
        
        Source --> Step1
        Step1 --> Step2
        Step2 --> Result
    end
    
    Config["pyproject.toml<br/>[tool.autopep8]<br/>[tool.black]"]
    Config -.->|"configures"| Step1
    Config -.->|"configures"| Step2
```

**Sources:** [pyproject.toml:43-48](), [pyproject.toml:54-57](), [pyproject.toml:38]()

## Type Checking Dependencies

While `mypy` configuration is not explicitly defined in `pyproject.toml`, the project includes several type-checking related dependencies in the lint group.

### Type Stub Packages

[pyproject.toml:35-40]() defines type stub dependencies:

```toml
[tool.poetry.group.lint.dependencies]
types-toml = "^0.10.8.1"
types-redis = "^4.3.21.6"
types-pytz = "^2023.3.0.0"
types-chardet = "^5.0.4.6"
mypy-protobuf = "^3.0.0"
```

**Type Stub Dependency Table:**

| Package | Purpose | Version Constraint |
|---------|---------|-------------------|
| `types-toml` | Type stubs for TOML library | ^0.10.8.1 |
| `types-redis` | Type stubs for Redis library | ^4.3.21.6 |
| `types-pytz` | Type stubs for pytz (timezones) | ^2023.3.0.0 |
| `types-chardet` | Type stubs for character detection | ^5.0.4.6 |
| `mypy-protobuf` | Protocol buffer type generation | ^3.0.0 |

These packages provide type information for third-party libraries that don't include type hints natively, enabling Mypy to perform static type analysis across the entire codebase including external dependencies.

### Type Checking Integration

Although no `[tool.mypy]` configuration section exists in `pyproject.toml`, the presence of these type stub packages indicates that Mypy is expected to be run manually or via CI/CD pipelines. Developers can run:

```bash
mypy autohedge/
```

The type stubs ensure Mypy has complete type information for external dependencies like Redis, TOML parsing, timezone handling, and protocol buffers.

**Type Checking Dependency Graph**

```mermaid
graph TB
    subgraph "AutoHedge Source Code"
        Main["autohedge/main.py<br/>autohedge/api.py<br/>etc."]
    end
    
    subgraph "Type Checking Tools"
        Mypy["mypy<br/>Static Type Checker"]
    end
    
    subgraph "Type Stub Dependencies"
        TomlStubs["types-toml<br/>^0.10.8.1"]
        RedisStubs["types-redis<br/>^4.3.21.6"]
        PytzStubs["types-pytz<br/>^2023.3.0.0"]
        ChardetStubs["types-chardet<br/>^5.0.4.6"]
        ProtoStubs["mypy-protobuf<br/>^3.0.0"]
    end
    
    subgraph "External Libraries"
        Toml["toml library"]
        Redis["redis library"]
        Pytz["pytz library"]
        Chardet["chardet library"]
        Proto["protobuf library"]
    end
    
    Main --> Mypy
    
    Mypy --> TomlStubs
    Mypy --> RedisStubs
    Mypy --> PytzStubs
    Mypy --> ChardetStubs
    Mypy --> ProtoStubs
    
    TomlStubs -.->|"provides types for"| Toml
    RedisStubs -.->|"provides types for"| Redis
    PytzStubs -.->|"provides types for"| Pytz
    ChardetStubs -.->|"provides types for"| Chardet
    ProtoStubs -.->|"provides types for"| Proto
    
    Main -.->|"imports"| Toml
    Main -.->|"imports"| Redis
    Main -.->|"imports"| Pytz
```

**Sources:** [pyproject.toml:35-40]()

## Tool Integration and Workflow

### Dependency Group Organization

All code quality tools are organized under the `lint` dependency group in Poetry:

[pyproject.toml:33-41]() defines this group:

```toml
[tool.poetry.group.lint.dependencies]
ruff = "^0.1.6"
types-toml = "^0.10.8.1"
types-redis = "^4.3.21.6"
types-pytz = "^2023.3.0.0"
black = "^23.1.0"
types-chardet = "^5.0.4.6"
mypy-protobuf = "^3.0.0"
```

This grouping allows developers to install all linting and formatting tools together:

```bash
poetry install --with lint
```

### Recommended Development Workflow

The typical code quality workflow for AutoHedge development:

```mermaid
graph TD
    Start["Write/Edit Code"]
    
    Step1["Run autopep8<br/>━━━━━━━━━━━<br/>autopep8 --in-place<br/>--recursive autohedge/"]
    
    Step2["Run black<br/>━━━━━━━━━━━<br/>black autohedge/"]
    
    Step3["Run ruff<br/>━━━━━━━━━━━<br/>ruff check autohedge/"]
    
    Step4["Run mypy<br/>━━━━━━━━━━━<br/>mypy autohedge/"]
    
    Check{"All checks<br/>pass?"}
    
    Fix["Fix Issues"]
    Commit["Commit Changes"]
    
    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Check
    
    Check -->|"Yes"| Commit
    Check -->|"No"| Fix
    Fix --> Step1
```

**Execution Commands:**

| Tool | Command | Purpose |
|------|---------|---------|
| Autopep8 | `autopep8 --in-place --recursive autohedge/` | Apply PEP 8 fixes |
| Black | `black autohedge/` | Format code with Black style |
| Ruff | `ruff check autohedge/` | Lint code for issues |
| Mypy | `mypy autohedge/` | Type check code |

**Sources:** [pyproject.toml:33-48]()

## Configuration Consistency Analysis

### Line Length Alignment

The project uses multiple line length settings:

| Tool | Line Length | Configuration Line |
|------|-------------|-------------------|
| Ruff | 70 | [pyproject.toml:52]() |
| Black | 70 | [pyproject.toml:55]() |
| Autopep8 | 80 | [pyproject.toml:44]() |

**Consistency Notes:**

- **Aligned:** Ruff and Black both enforce 70 characters, ensuring consistent linting and formatting behavior
- **Discrepancy:** Autopep8's 80-character limit is wider, but this is partially mitigated by ignoring E501 (line-too-long) errors
- **Practical Impact:** Black's 70-character limit takes precedence as it's applied after Autopep8

### Python Version Targets

The project specifies multiple Python version targets:

| Configuration | Version | Source |
|---------------|---------|--------|
| Poetry dependency | ^3.10 | [pyproject.toml:25]() |
| Black target | py38 | [pyproject.toml:56]() |
| Classifier | 3.9 | [pyproject.toml:21]() |

**Version Inconsistency:**

The Black target of Python 3.8 is lower than the project's actual requirement of Python 3.10+. This is generally safe (Black produces valid code for older versions that works on newer versions) but represents a minor configuration inconsistency.

**Tool Configuration Matrix**

```mermaid
graph TB
    subgraph "Configuration File"
        PyProject["pyproject.toml"]
    end
    
    subgraph "Line Length Settings"
        Ruff70["[tool.ruff]<br/>line-length = 70"]
        Black70["[tool.black]<br/>line-length = 70"]
        Auto80["[tool.autopep8]<br/>max_line_length = 80"]
    end
    
    subgraph "Python Version Settings"
        PoetryPy["[tool.poetry.dependencies]<br/>python = ^3.10"]
        BlackPy["[tool.black]<br/>target-version = py38"]
        ClassPy["classifiers<br/>Python :: 3.9"]
    end
    
    subgraph "Consistency Status"
        LineGood["✓ Ruff/Black aligned"]
        LineWarn["⚠ Autopep8 divergent"]
        PyWarn["⚠ Version mismatch"]
    end
    
    PyProject --> Ruff70
    PyProject --> Black70
    PyProject --> Auto80
    
    PyProject --> PoetryPy
    PyProject --> BlackPy
    PyProject --> ClassPy
    
    Ruff70 --> LineGood
    Black70 --> LineGood
    Auto80 --> LineWarn
    
    PoetryPy --> PyWarn
    BlackPy --> PyWarn
    ClassPy --> PyWarn
```

**Sources:** [pyproject.toml:25](), [pyproject.toml:21](), [pyproject.toml:44](), [pyproject.toml:52](), [pyproject.toml:55-56]()

## Summary

AutoHedge's code quality tooling provides comprehensive linting, formatting, and type checking through a carefully configured stack:

- **Ruff** provides fast, modern linting with a 70-character line limit
- **Black** enforces opinionated formatting with the same 70-character limit and Python 3.8+ targeting
- **Autopep8** applies aggressive PEP 8 corrections with an 80-character limit and ignores line-length errors
- **Type stubs** enable Mypy to perform static type analysis across external dependencies

All tools are installed via the `lint` dependency group and configured in `pyproject.toml`. While minor inconsistencies exist in line length settings and Python version targets, the overall configuration ensures consistent code style and quality across the AutoHedge codebase.

**Sources:** [pyproject.toml:1-58]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/api.py](api/api.py)
- [api/api_tests.py](api/api_tests.py)
- [example.py](example.py)
- [experimental/crypto_agent_wrapper.py](experimental/crypto_agent_wrapper.py)

</details>



## Purpose and Scope

This page documents testing and validation approaches for the AutoHedge system. It covers test patterns for both direct Python library usage and REST API interactions, test client architecture, and validation strategies for trading decisions and system outputs. For information about deployment patterns, see [Deployment and Access Patterns](#4). For API endpoint specifications, see [API Endpoints Reference](#4.4).

The AutoHedge codebase does not include a formal unit test suite with frameworks like pytest. Instead, it provides executable test scripts that demonstrate usage patterns and serve as integration tests. This page documents these patterns and explains how to validate system behavior.

---

## Testing Approaches

AutoHedge supports two primary testing modes that correspond to its dual deployment model: direct library testing and REST API testing.

### Direct Library Testing

The direct library testing pattern imports the `AutoHedge` class and executes trading cycles programmatically. This approach is demonstrated in [example.py:1-22]().

```mermaid
graph TB
    TestScript["Test Script<br/>(example.py)"]
    LoadEnv["load_dotenv()<br/>Load API keys"]
    InitSystem["AutoHedge()<br/>Initialize trading system"]
    RunTask["run(task)<br/>Execute trading cycle"]
    Output["AutoHedgeOutput<br/>Pydantic model result"]
    
    TestScript --> LoadEnv
    LoadEnv --> InitSystem
    InitSystem --> RunTask
    RunTask --> Output
    
    subgraph "Configuration"
        EnvFile[".env file<br/>OPENAI_API_KEY<br/>WORKSPACE_DIR"]
    end
    
    subgraph "System Under Test"
        CoreSystem["AutoHedge class<br/>main.py"]
        AgentPipeline["Multi-Agent Pipeline<br/>Director → Quant → Risk → Execution"]
    end
    
    LoadEnv -.->|"reads"| EnvFile
    InitSystem -->|"instantiates"| CoreSystem
    RunTask -->|"triggers"| AgentPipeline
```

**Test Pattern Structure:**

1. **Environment Setup** [example.py:1-4](): Load environment variables using `dotenv` before importing AutoHedge
2. **System Initialization** [example.py:11-15](): Create `AutoHedge` instance with configuration parameters (`name`, `description`, `stocks`)
3. **Task Definition** [example.py:18](): Define natural language trading task
4. **Execution** [example.py:21](): Call `run()` method and capture output
5. **Output Inspection** [example.py:21](): Print or process the returned `AutoHedgeOutput` object

This pattern tests the entire multi-agent pipeline end-to-end, validating agent coordination, data fetching via `TickrAgent`, LLM integration, and output structure.

**Sources:** [example.py:1-22]()

---

### REST API Testing

The API testing pattern uses HTTP requests to interact with the FastAPI server. The test client in [api/api_tests.py:1-187]() demonstrates a structured approach to API validation.

```mermaid
graph TB
    TestClient["AutoHedgeAPI Test Client<br/>api_tests.py"]
    
    subgraph "Test Lifecycle"
        Init["__init__()<br/>Initialize base_url, headers"]
        CreateUser["create_user()<br/>POST /users"]
        LoadKey["load_or_create_key()<br/>Load or generate API key"]
        RunTests["run_all_tests()<br/>Execute test suite"]
    end
    
    subgraph "Test Methods"
        GetProfile["test_get_user_profile()<br/>GET /users/me"]
        CreateTrade["test_create_trade()<br/>POST /trades"]
        ListTrades["test_list_trades()<br/>GET /trades"]
        GetAnalytics["test_get_analytics()<br/>GET /analytics/history"]
    end
    
    subgraph "API Server"
        FastAPI["AutoHedgeAPI<br/>FastAPI application<br/>api.py"]
        Auth["_get_current_user()<br/>API key validation"]
        TradeDB["self.trades<br/>In-memory trade storage"]
    end
    
    TestClient --> Init
    Init --> LoadKey
    LoadKey --> CreateUser
    CreateUser --> FastAPI
    LoadKey --> RunTests
    
    RunTests --> GetProfile
    RunTests --> CreateTrade
    RunTests --> ListTrades
    RunTests --> GetAnalytics
    
    GetProfile --> Auth
    CreateTrade --> Auth
    ListTrades --> Auth
    GetAnalytics --> Auth
    
    Auth --> FastAPI
    CreateTrade --> TradeDB
    ListTrades --> TradeDB
```

**Test Client Architecture:**

The `AutoHedgeAPI` test client [api/api_tests.py:8-172]() encapsulates API interaction patterns:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `__init__()` | [api/api_tests.py:9-13]() | Initialize base URL, headers, API key placeholder |
| `create_user()` | [api/api_tests.py:15-52]() | Generate unique user and obtain API key |
| `load_or_create_key()` | [api/api_tests.py:54-68]() | Load existing API key from file or create new user |
| `_make_request()` | [api/api_tests.py:70-93]() | Generic HTTP request wrapper with error handling |
| `test_get_user_profile()` | [api/api_tests.py:95-104]() | Validate user profile retrieval |
| `test_create_trade()` | [api/api_tests.py:106-123]() | Validate trade creation endpoint |
| `test_list_trades()` | [api/api_tests.py:125-136]() | Validate trade listing with pagination |
| `test_get_analytics()` | [api/api_tests.py:138-149]() | Validate analytics calculation |
| `run_all_tests()` | [api/api_tests.py:151-171]() | Execute complete test suite |

**Sources:** [api/api_tests.py:8-172]()

---

## API Key Management for Testing

The test client implements a persistent API key pattern to avoid recreating users on every test run:

```mermaid
graph LR
    Start["Test Execution Start"]
    CheckFile{"api_key.txt<br/>exists?"}
    LoadKey["Read API key<br/>from file"]
    CreateUser["create_user()<br/>POST /users"]
    SaveKey["Save API key<br/>to file"]
    SetHeader["Set X-API-Key<br/>in headers"]
    RunTests["Execute tests"]
    
    Start --> CheckFile
    CheckFile -->|"Yes"| LoadKey
    CheckFile -->|"No"| CreateUser
    CreateUser --> SaveKey
    LoadKey --> SetHeader
    SaveKey --> SetHeader
    SetHeader --> RunTests
```

**Implementation Details:**

- **Key Persistence** [api/api_tests.py:54-68](): The `load_or_create_key()` method checks for `api_key.txt` file
- **Key Storage** [api/api_tests.py:42-44](): Successful user creation saves API key to file for reuse
- **Header Injection** [api/api_tests.py:36](): API key is added to `X-API-Key` header for subsequent requests
- **Unique User Generation** [api/api_tests.py:20-21](): Uses Unix timestamp to create unique usernames and emails

This pattern reduces test execution time and API server load by reusing authenticated sessions across test runs.

**Sources:** [api/api_tests.py:54-68](), [api/api_tests.py:42-44]()

---

## Trade Creation Testing Flow

Trade creation is the most critical API endpoint to test as it triggers the entire multi-agent analysis pipeline. The test flow validates request handling, authentication, system execution, and response structure.

```mermaid
sequenceDiagram
    participant TC as Test Client<br/>api_tests.py
    participant API as FastAPI Server<br/>api.py
    participant Auth as _get_current_user()
    participant AH as AutoHedge<br/>main.py
    participant Pipeline as Multi-Agent Pipeline
    participant DB as self.trades<br/>In-memory storage
    
    TC->>API: POST /trades<br/>X-API-Key header<br/>TradingTask JSON
    API->>Auth: Validate API key
    Auth-->>API: User object
    
    API->>AH: AutoHedge(name, description, stocks)
    AH-->>API: Instance created
    
    API->>DB: Create TradeResponse<br/>status=EXECUTING
    
    API->>AH: run(task)
    AH->>Pipeline: Execute agents sequentially
    Pipeline-->>AH: AutoHedgeOutput
    AH-->>API: Result dict
    
    API->>DB: Update TradeResponse<br/>status=COMPLETED<br/>result, metrics
    
    API->>API: _log_to_swarms(data)
    
    API-->>TC: TradeResponse JSON<br/>200 OK
```

**Test Payload Structure:**

The `test_create_trade()` method [api/api_tests.py:109-115]() sends a `TradingTask` with:
- `stocks`: List of ticker symbols (e.g., `["NVDA", "AAPL", "GOOGL"]`)
- `task`: Natural language trading instruction
- `allocation`: Dollar amount for trade allocation
- `strategy_type`: Optional strategy identifier (e.g., `"momentum"`)
- `risk_level`: Integer 1-10 indicating risk tolerance

**API Server Processing:**

The server endpoint [api/api.py:248-310]() performs:
1. **Authentication** [api/api.py:251](): Verify API key via `Depends(self._get_current_user)`
2. **Instance Creation** [api/api.py:259-264](): Instantiate `AutoHedge` with user's fund configuration
3. **Trade Record Initialization** [api/api.py:266-275](): Create `TradeResponse` with `EXECUTING` status
4. **Execution** [api/api.py:278](): Call `trading_system.run(task=task.task)`
5. **Status Update** [api/api.py:281-288](): Update trade record to `COMPLETED` with results
6. **Logging** [api/api.py:294-302](): Log trade data to Swarms World API
7. **Storage** [api/api.py:291](): Store trade in `self.trades` dictionary

**Sources:** [api/api_tests.py:106-123](), [api/api.py:248-310]()

---

## Test Request and Response Patterns

The test client uses a generic request method that standardizes error handling and response processing across all endpoints.

```mermaid
graph TB
    MakeRequest["_make_request(method, endpoint, data)"]
    BuildURL["Construct full URL<br/>base_url + endpoint"]
    SelectMethod{"HTTP Method"}
    
    GET["requests.get()<br/>headers only"]
    POST["requests.post()<br/>headers + JSON body"]
    DELETE["requests.delete()<br/>headers only"]
    
    CheckStatus["response.raise_for_status()"]
    ParseJSON["Parse JSON response"]
    ReturnData["Return dict"]
    
    ErrorHandler["Exception Handler"]
    LogError["Log error details"]
    ParseErrorJSON["Parse error response"]
    Reraise["Raise exception"]
    
    MakeRequest --> BuildURL
    BuildURL --> SelectMethod
    SelectMethod -->|"GET"| GET
    SelectMethod -->|"POST"| POST
    SelectMethod -->|"DELETE"| DELETE
    
    GET --> CheckStatus
    POST --> CheckStatus
    DELETE --> CheckStatus
    
    CheckStatus -->|"2xx"| ParseJSON
    CheckStatus -->|"Error"| ErrorHandler
    ParseJSON --> ReturnData
    
    ErrorHandler --> LogError
    LogError --> ParseErrorJSON
    ParseErrorJSON --> Reraise
```

**Implementation Details:**

- **URL Construction** [api/api_tests.py:74](): Concatenate `self.base_url` with endpoint path
- **Method Dispatch** [api/api_tests.py:77-84](): Handle GET, POST, DELETE with appropriate request methods
- **Status Validation** [api/api_tests.py:86](): Use `raise_for_status()` to convert HTTP errors to exceptions
- **Response Parsing** [api/api_tests.py:87](): Parse JSON if response has body, return empty dict otherwise
- **Error Logging** [api/api_tests.py:89-92](): Log request errors and parse error response if available

**Sources:** [api/api_tests.py:70-93]()

---

## Test Suite Orchestration

The `run_all_tests()` method executes the complete test suite in sequence with error isolation.

```mermaid
graph TB
    RunAllTests["run_all_tests()"]
    TestList["Define test list:<br/>test_get_user_profile<br/>test_create_trade<br/>test_list_trades<br/>test_get_analytics"]
    ResultsDict["results = {}"]
    
    LoopStart{"For each test"}
    ExecuteTest["Execute test method"]
    StoreSuccess["Store result in dict"]
    StoreFailure["Store error in dict"]
    Delay["time.sleep(1)<br/>Delay between tests"]
    
    LoopEnd{"More tests?"}
    PrintSummary["Print completion message"]
    ReturnResults["Return results dict"]
    
    RunAllTests --> TestList
    TestList --> ResultsDict
    ResultsDict --> LoopStart
    
    LoopStart -->|"Next test"| ExecuteTest
    ExecuteTest -->|"Success"| StoreSuccess
    ExecuteTest -->|"Exception"| StoreFailure
    
    StoreSuccess --> Delay
    StoreFailure --> Delay
    Delay --> LoopEnd
    
    LoopEnd -->|"Yes"| LoopStart
    LoopEnd -->|"No"| PrintSummary
    PrintSummary --> ReturnResults
```

**Orchestration Features:**

- **Sequential Execution** [api/api_tests.py:155-168](): Tests run one at a time to avoid race conditions
- **Error Isolation** [api/api_tests.py:163-168](): Exceptions in one test don't prevent others from running
- **Result Collection** [api/api_tests.py:162](): All test results (success or failure) are stored in dictionary
- **Rate Limiting** [api/api_tests.py:166](): 1-second delay between tests to avoid overwhelming the API
- **Summary Reporting** [api/api_tests.py:170](): Completion message after all tests finish

**Usage Pattern:**

```python
# From api_tests.py main() function
api = AutoHedgeAPI()
api.load_or_create_key()
api.run_all_tests()
```

**Sources:** [api/api_tests.py:151-171](), [api/api_tests.py:174-186]()

---

## Output Validation Strategies

AutoHedge does not include automated assertions for output validation. Instead, validation is manual and relies on inspecting outputs for expected structure and content.

### Direct Library Output Validation

When using the library directly, the `run()` method returns an `AutoHedgeOutput` Pydantic model. Validation involves:

**Structure Validation:**
- Presence of required fields: `thesis`, `risk_assessment`, `order`, `decision`
- Correct data types for each field
- Valid enum values (e.g., decision should be "EXECUTE" or "REJECT")

**Content Validation:**
- **Thesis** contains market analysis and stock comparisons
- **Risk Assessment** includes position sizing and risk metrics
- **Order** contains structured order parameters (symbol, quantity, price, type)
- **Decision** matches logical conclusion from analysis

**Example Validation Pattern:**

```python
# Manual validation approach
result = trading_system.run(task=task)

# Check structure
assert "thesis" in result
assert "decision" in result

# Check content quality
assert len(result["thesis"]) > 100  # Non-trivial analysis
assert result["decision"] in ["EXECUTE", "REJECT"]

# Check order structure if decision is EXECUTE
if result["decision"] == "EXECUTE":
    assert "order" in result
    assert "symbol" in result["order"]
    assert "quantity" in result["order"]
```

**Sources:** [example.py:21]()

---

### API Response Validation

The API test client validates responses by examining HTTP status codes and JSON structure:

**Status Code Validation:**
- 200 OK for successful requests
- 401 Unauthorized for invalid API keys
- 404 Not Found for non-existent resources
- 500 Internal Server Error for system failures

**Response Schema Validation:**

The test client prints full JSON responses [api/api_tests.py:101](), [api/api_tests.py:120]() for manual inspection. Automated validation would check:

| Endpoint | Expected Schema | Key Fields |
|----------|----------------|------------|
| `POST /users` | `User` | `id`, `api_key`, `created_at`, `username`, `email` |
| `GET /users/me` | `User` | Same as above plus `last_login` |
| `POST /trades` | `TradeResponse` | `id`, `user_id`, `status`, `result`, `performance_metrics` |
| `GET /trades` | `List[TradeResponse]` | Array of trade objects |
| `GET /analytics/history` | `HistoricalAnalytics` | `total_trades`, `success_rate`, `average_return` |

**Error Response Validation:**

The test client logs error details [api/api_tests.py:50-51](), [api/api_tests.py:91-92]() when requests fail:
- Error message extraction from JSON response
- HTTP status code reporting
- Exception propagation for test failure

**Sources:** [api/api_tests.py:95-149]()

---

## Testing Experimental Features

Experimental features like `CryptoAgentWrapper` [experimental/crypto_agent_wrapper.py:1-52]() lack dedicated test scripts. Testing these components requires manual integration:

```mermaid
graph TB
    ExpFeature["Experimental Feature<br/>crypto_agent_wrapper.py"]
    Instantiate["CryptoAgentWrapper()"]
    LoadEnv["Load OPENAI_API_KEY<br/>from environment"]
    CreateModel["OpenAIChat model<br/>gpt-4o-mini"]
    CreateAgent["Agent instance<br/>with prompts"]
    CreateAnalyzer["CryptoAgent instance"]
    
    RunMethod["run(coin_id, prompt)"]
    ReturnSummary["Return analysis string"]
    
    ManualTest["Manual Test Pattern:<br/>1. Instantiate wrapper<br/>2. Call run() method<br/>3. Inspect output"]
    
    ExpFeature --> Instantiate
    Instantiate --> LoadEnv
    LoadEnv --> CreateModel
    CreateModel --> CreateAgent
    CreateAgent --> CreateAnalyzer
    
    CreateAnalyzer --> RunMethod
    RunMethod --> ReturnSummary
    
    ReturnSummary -.->|"Validation"| ManualTest
```

**Testing Pattern for Experimental Components:**

1. **Environment Setup**: Ensure required API keys are configured
2. **Instantiation**: Create wrapper instance and verify no errors
3. **Execution**: Call `run()` method with test inputs
4. **Output Inspection**: Manually review returned data for correctness
5. **Error Handling**: Test with invalid inputs to verify error handling

**Common Validation Points:**
- API key loading [crypto_agent_wrapper.py:12]()
- Model initialization [crypto_agent_wrapper.py:13-17]()
- Agent creation [crypto_agent_wrapper.py:18-31]()
- CryptoAgent wrapper [crypto_agent_wrapper.py:32-34]()
- Run method execution [crypto_agent_wrapper.py:36-42]()

**Sources:** [experimental/crypto_agent_wrapper.py:10-42]()

---

## Validation Gaps and Limitations

The current testing approach has several limitations:

### Missing Automated Tests

**No Unit Tests:**
- No pytest suite for testing individual functions
- No mocking of external dependencies (OpenAI API, TickrAgent)
- No isolated testing of agent logic

**No Integration Test Suite:**
- No automated end-to-end test pipeline
- No CI/CD integration for automated testing
- No test coverage reporting

### Limited Validation Scope

**Output Quality:**
- No validation of LLM response quality
- No checking for hallucinations or incorrect analysis
- No verification of market data accuracy

**Performance Testing:**
- No load testing for API endpoints
- No benchmarking of agent pipeline execution time
- No memory usage profiling

**Edge Case Coverage:**
- No testing with invalid stock symbols
- No testing with network failures
- No testing with API rate limits

### Manual Validation Requirements

**Current Approach:**
The test scripts [example.py:21](), [api_tests.py:151-171]() print outputs but require manual review to determine success. Effective validation requires:

1. **Reading JSON outputs** to verify structure
2. **Evaluating thesis quality** for logical consistency
3. **Checking order parameters** for reasonableness
4. **Reviewing decision justification** for alignment with analysis

**Improvement Opportunities:**
- Add assertion-based validation
- Implement schema validation libraries (e.g., `pydantic` model validation)
- Create baseline outputs for regression testing
- Develop automated quality metrics

**Sources:** [example.py:1-22](), [api/api_tests.py:1-187]()

---

## Test Execution Guide

### Running Direct Library Tests

```bash
# Set up environment
export OPENAI_API_KEY="your-key"
export WORKSPACE_DIR="./workspace"

# Run example script
python example.py
```

**Expected Output:**
- Log messages showing agent execution progress
- Market data fetch confirmations
- Final JSON output with thesis, risk assessment, order, and decision

### Running API Tests

**Step 1: Start API Server**
```bash
python api/api.py
```

**Step 2: Run Test Client (in separate terminal)**
```bash
python api/api_tests.py
```

**Expected Test Flow:**
1. Create user or load existing API key
2. Test user profile retrieval
3. Test trade creation (full agent pipeline execution)
4. Test trade listing
5. Test analytics calculation

**Test Duration:**
- Complete test suite: ~2-5 minutes depending on LLM response times
- Individual trade creation: ~1-3 minutes

**Sources:** [example.py:1-22](), [api/api.py:472-475](), [api/api_tests.py:174-186]()

---

## Best Practices for Testing AutoHedge

### Environment Management

**Isolation:**
- Use separate API keys for testing vs production
- Configure different `WORKSPACE_DIR` for test outputs
- Use test-specific user accounts in API testing

**Configuration Validation:**
```python
# Verify environment before tests
import os
assert os.getenv("OPENAI_API_KEY"), "API key missing"
assert os.getenv("WORKSPACE_DIR"), "Workspace directory not set"
```

### Output Preservation

**Logging:**
- All agent interactions are logged to files [api/api.py:119-127]()
- Preserve logs after test runs for debugging
- Use log rotation to manage disk space [api/api.py:121]()

**Result Storage:**
- Save test outputs to timestamped files
- Compare outputs across test runs for regression detection
- Archive successful test results as baselines

### API Testing

**Key Management:**
- Reuse API keys across test runs [api/api_tests.py:54-68]()
- Rotate keys periodically for security
- Store keys securely, never commit to version control

**Rate Limiting:**
- Add delays between API calls [api/api_tests.py:166]()
- Monitor API usage to avoid hitting OpenAI limits
- Consider using mock responses for rapid testing

**Sources:** [api/api.py:119-127](), [api/api_tests.py:54-68]()

---

## Future Testing Enhancements

### Recommended Additions

**Unit Test Framework:**
```python
# Example pytest structure (not currently implemented)
tests/
  test_agents/
    test_director.py
    test_quant.py
    test_risk.py
    test_execution.py
  test_api/
    test_endpoints.py
    test_auth.py
  test_integrations/
    test_tickr.py
    test_brokerage.py
```

**Mocking Strategy:**
- Mock OpenAI API responses for faster tests
- Mock TickrAgent for deterministic market data
- Mock Swarms framework for isolated agent testing

**Continuous Integration:**
- GitHub Actions workflow for automated testing
- Pre-commit hooks for code quality checks
- Automated test execution on pull requests

**Performance Testing:**
- Benchmark agent pipeline execution time
- Load test API endpoints with multiple concurrent users
- Profile memory usage during large trade batches

### Schema Validation

Leverage Pydantic models for automated validation:

```python
# Example validation pattern (enhancement)
from autohedge.main import AutoHedgeOutput

result = trading_system.run(task=task)
validated = AutoHedgeOutput(**result)  # Raises ValidationError if invalid
```

**Sources:** This section describes potential improvements not currently implemented in the codebase.