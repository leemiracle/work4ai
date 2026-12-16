<!-- source: DeepWiki mcp.deepwiki.com · repo The-Swarm-Corporation/AutoHedge · page 3 Core Trading System · fetched 2026-11-12 -->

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

