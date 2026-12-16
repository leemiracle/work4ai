<!-- source: DeepWiki mcp.deepwiki.com · repo The-Swarm-Corporation/AutoHedge · page 1 Home · fetched 2026-11-12 -->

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

