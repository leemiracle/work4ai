<!-- source: DeepWiki mcp.deepwiki.com · repo The-Swarm-Corporation/AutoHedge · page 5 External Integrations · fetched 2026-11-12 -->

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

