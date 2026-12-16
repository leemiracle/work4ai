# Page: FinMem-LLM-StockTrading Overview

# FinMem-LLM-StockTrading Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

FinMem-LLM-StockTrading is a framework that implements a Large Language Model (LLM)-based trading agent designed specifically for financial decision-making. The system uses a layered memory architecture and character design to enhance trading performance in financial markets. This page provides a high-level introduction to the system architecture, key components, and operational workflow. For detailed information about specific components such as the memory system or agent implementation, please refer to their dedicated pages.

Sources: [README.md:1-2](), [README.md:10-11]()

## System Background

FinMem (Financial Memory) addresses challenges in financial decision-making by combining LLMs with a specialized rational architecture. While LLMs excel at processing instructions and historical inputs, FinMem adds crucial capabilities for handling multi-source financial information, establishing reasoning chains, and prioritizing tasks.

The system consists of three core modules:
1. **Profiling**: Defines the agent's characteristics and trading persona
2. **Memory**: Implements a layered architecture to process hierarchical financial data
3. **Decision-making**: Converts insights from memories into investment actions

FinMem's memory module mirrors human trader cognitive structures, providing interpretability and real-time adjustments. Its configurable cognitive span allows retention of information beyond human limits, enhancing trading performance.

Sources: [README.md:39-40]()

## High-Level Architecture

```mermaid
graph TD
    A["FinMem Trading System"] --> B["Core Components"]
    A --> C["Data Pipeline"]
    A --> D["Configuration System"]
    A --> E["Development Environment"]
    
    B --> F["LLMAgent"]
    B --> G["BrainDB Memory System"]
    B --> H["MarketEnvironment"]
    B --> I["ChatOpenAICompatible"]
    
    F -->|"Makes"| J["Trading Decisions"]
    G -->|"Stores"| K["Hierarchical Memories"]
    H -->|"Provides"| L["Market Data & Context"]
    I -->|"Interfaces with"| M["LLM Models"]
    
    K --> N["Short-term Memory"]
    K --> O["Mid-term Memory"]
    K --> P["Long-term Memory"]
    K --> Q["Reflection Memory"]
```

**High-Level Architecture Diagram: Core Systems and Their Relationships**

Sources: [README.md:42-43]()

## Core Components

The FinMem system comprises several key components that work together to create an effective trading agent:

```mermaid
classDiagram
    class LLMAgent {
        +BrainDB brain
        +Portfolio portfolio
        +ChatOpenAICompatible chat
        +step(market_info)
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class BrainDB {
        +MemoryDB short_memory
        +MemoryDB mid_memory
        +MemoryDB long_memory
        +MemoryDB reflection_memory
        +add_memory_short()
        +add_memory_mid()
        +add_memory_long()
        +add_memory_reflection()
        +query()
        +step()
    }
    
    class MemoryDB {
        +add_memory()
        +query()
        +update_access_count_with_feed_back()
        +step()
        +prepare_jump()
        +accept_jump()
    }
    
    class MarketEnvironment {
        +reset()
        +step()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class ChatOpenAICompatible {
        +guardrail_endpoint()
        +parse_response()
    }
    
    LLMAgent --> BrainDB : uses
    LLMAgent --> ChatOpenAICompatible : uses
    LLMAgent *-- Portfolio : contains
    BrainDB *-- MemoryDB : contains
    MarketEnvironment --> LLMAgent : provides data to
```

**Core Components Diagram: Key Classes and Their Relationships**

Sources: [README.md:46-55]()

## Memory Architecture

The memory system is a critical feature of FinMem, implementing a cognitive architecture inspired by human memory processes:

```mermaid
graph TD
    A["BrainDB"] --> B["Short-term Memory"]
    A --> C["Mid-term Memory"]
    A --> D["Long-term Memory"]
    A --> E["Reflection Memory"]
    
    B -->|"Stores"| F["Recent Events"]
    C -->|"Stores"| G["Important Patterns"]
    D -->|"Stores"| H["Foundational Knowledge"]
    E -->|"Stores"| I["Self-reflections"]
    
    J["Memory Management"] --> K["Importance Scoring"]
    J --> L["Recency Scoring"]
    J --> M["Compound Scoring"]
    J --> N["Memory Transitions"]
    
    B --> J
    C --> J
    D --> J
    E --> J
    
    O["FAISS Vector Storage"] --> B
    O --> C
    O --> D
    O --> E
    
    P["Memory Query"] -->|"Uses"| O
    P -->|"Returns"| Q["Relevant Memories"]
    
    Q -->|"Informs"| R["Decision Process"]
```

**Memory Architecture Diagram: Layered Memory System with Scoring Mechanisms**

Sources: [README.md:42]()

The memory system features:

1. **Four Memory Layers**:
   - **Short-term Memory**: Recent market information and events
   - **Mid-term Memory**: Important patterns and medium-term trends
   - **Long-term Memory**: Foundational knowledge and principles
   - **Reflection Memory**: Agent's self-reflections on performance

2. **Memory Management**:
   - Importance scoring based on relevance and access frequency
   - Recency scoring with exponential decay over time
   - Compound scoring combining importance and recency
   - Memory transitions between layers based on scores

## Operational Workflow

FinMem operates in two distinct modes: Train and Test. The following diagram illustrates the system's operational workflow:

```mermaid
sequenceDiagram
    participant User
    participant Market as "MarketEnvironment"
    participant Agent as "LLMAgent"
    participant Memory as "BrainDB"
    participant LLM as "LLM Service"
    
    User->>+Market: Initialize (data path, time range)
    User->>+Agent: Initialize (config, mode)
    
    loop For each trading day
        Market->>Agent: Provide market_info
        Agent->>Memory: Store information
        Agent->>Memory: Query relevant memories
        Memory->>Agent: Return memories
        
        alt Train Mode
            Agent->>LLM: Request reflection with future data
        else Test Mode
            Agent->>LLM: Request decision without future data
        end
        
        LLM->>Agent: Return decision/reflection
        Agent->>Agent: Update portfolio
        Agent->>Memory: Update memory importance
        Memory->>Memory: Decay and manage memories
    end
    
    Agent->>User: Return trading performance
```

**Operational Workflow Diagram: Train vs. Test Mode Process Flow**

Sources: [README.md:43](), [README.md:144-145]()

Key operational differences:

- **Train Mode**: Populates the agent's memory with market information and uses future knowledge for reflection
- **Test Mode**: Uses previously trained memory and makes decisions without future knowledge, simulating real-world trading

## Configuration System

The system is highly configurable to support different LLM backends and parameter settings:

```mermaid
graph TD
    A["Configuration System"] --> B["Model Configurations"]
    A --> C["Memory Parameters"]
    A --> D["Agent Parameters"]
    
    B --> E["TGI Models"]
    B --> F["OpenAI Models"]
    B --> G["Other LLM Models"]
    
    C --> H["Memory Layer Settings"]
    C --> I["Scoring Parameters"]
    C --> J["Transition Thresholds"]
    
    D --> K["Character Profile"]
    D --> L["Decision Parameters"]
    
    M["config.toml"] -->|"Defines"| A
    N[".env"] -->|"API Keys"| A
```

**Configuration System Diagram: Configuration Components and Sources**

Sources: [README.md:64-97]()

Configuration options include:
- LLM backend selection (TGI, OpenAI, etc.)
- Memory layer parameters and thresholds
- Agent character and decision-making parameters
- API authentication keys

## System Entry Points

FinMem is run from the command line using the `run.py` script with two main commands:

```mermaid
graph TD
    A["run.py"] --> B{"Command"}
    
    B -->|"sim"| C["Start New Simulation"]
    B -->|"sim-checkpoint"| D["Resume from Checkpoint"]
    
    C --> E["Parameters"]
    E --> F["market-data-path"]
    E --> G["start-time/end-time"]
    E --> H["run-mode (train/test)"]
    E --> I["config-path"]
    E --> J["checkpoint-path"]
    E --> K["result-path"]
    E --> L["trained-agent-path"]
    
    D --> M["Parameters"]
    M --> N["checkpoint-path"]
    M --> O["result-path"]
    M --> P["config-path"]
    M --> Q["run-mode"]
```

**System Entry Points Diagram: Command Options and Parameters**

Sources: [README.md:126-161]()

The system provides:

1. **New Simulation (`sim`)**: Starts a fresh simulation with specified parameters
2. **Resume from Checkpoint (`sim-checkpoint`)**: Continues a previously interrupted simulation

## Related Pages

For more detailed information about specific components, please refer to their dedicated documentation pages:

- For Memory System details, see [Memory System](#2)
- For Agent System details, see [Agent System](#3)
- For Market Environment information, see [Market Environment](#4)
- For Data Pipeline documentation, see [Data Pipeline](#5)
- For LLM Integration specifics, see [LLM Integration](#6)
- For Configuration options, see [Configuration](#7)

Sources: [README.md:46-57]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [puppy/agent.py](puppy/agent.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the FinMem-LLM-StockTrading system, outlining the core modules and their relationships. FinMem is a trading agent framework leveraging Large Language Models (LLMs) for financial decision-making. The system architecture consists of three primary modules: Profiling, Memory, and Decision-making, which work together to process financial data and generate trading decisions.

For information about the operational modes of the system, see [Modes of Operation](#1.2).

## Conceptual Architecture

The FinMem system is built on the premise that effective financial decision-making requires both specialized knowledge and a structured approach to processing information. The system emulates human cognitive processes through its layered memory architecture and character design.

### Core Modules

```mermaid
graph TD
    A["FinMem Trading System"] --> B["Profiling Module"]
    A --> C["Memory Module"]
    A --> D["Decision-making Module"]
    
    B --> B1["Agent Character Design"]
    B --> B2["Trading Strategy Definition"]
    
    C --> C1["Short-term Memory"]
    C --> C2["Mid-term Memory"]
    C --> C3["Long-term Memory"]
    C --> C4["Reflection Memory"]
    
    D --> D1["Market Data Processing"]
    D --> D2["Memory Retrieval"]
    D --> D3["Trading Reflection"]
    D --> D4["Action Generation"]
```

Sources: `README.md`, `puppy/agent.py`

## System Components

The FinMem system consists of several interconnected components that collaborate to process financial data and make trading decisions.

```mermaid
classDiagram
    class "LLMAgent" {
        +BrainDB brain
        +Portfolio portfolio
        +ChatOpenAICompatible chat
        +step(market_info)
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class "BrainDB" {
        +MemoryDB short_memory
        +MemoryDB mid_memory
        +MemoryDB long_memory
        +MemoryDB reflection_memory
        +query()
        +step()
    }
    
    class "MarketEnvironment" {
        +reset()
        +step()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class "ChatOpenAICompatible" {
        +guardrail_endpoint()
        +parse_response()
    }
    
    "LLMAgent" --> "BrainDB" : uses
    "LLMAgent" --> "ChatOpenAICompatible" : uses
    "LLMAgent" o-- "Portfolio" : contains
    "BrainDB" o-- "MemoryDB" : contains
    "MarketEnvironment" --> "LLMAgent" : provides data to
```

Sources: `puppy/agent.py:86-657`

### LLMAgent

The LLMAgent is the central component of the system, responsible for processing market information, managing the memory system, and making trading decisions. It integrates with the BrainDB for memory management and ChatOpenAICompatible for interacting with the language model.

Key responsibilities:
- Process market information (prices, filings, news)
- Query relevant memories from BrainDB
- Generate trading decisions through the trading reflection process
- Update the portfolio based on decisions
- Manage memory access counters based on performance feedback

Sources: `puppy/agent.py:87-144`

### BrainDB Memory System

The BrainDB manages the hierarchical memory system with four layers: short-term, mid-term, long-term, and reflection memory. Each layer has its own scoring mechanism and vector storage using FAISS for similarity search.

Memory layers:
- **Short-term Memory**: Stores recent market news and daily information
- **Mid-term Memory**: Contains quarterly reports (10-Q filings) 
- **Long-term Memory**: Holds annual reports (10-K filings)
- **Reflection Memory**: Captures the agent's reasoning and analysis

Sources: `puppy/agent.py:123-124`

### Market Environment

The MarketEnvironment simulates market conditions and provides market data to the LLMAgent. It manages the time series of market prices, news, and SEC filings.

Sources: `puppy/agent.py:568-580`

### Chat Interface

The ChatOpenAICompatible component provides a unified interface for interacting with different LLM backends (OpenAI GPT, Gemini, TGI-hosted models). It handles API calls, response parsing, and error handling.

Sources: `puppy/agent.py:145-150`

## Component Interactions and Workflow

The FinMem system follows a specific workflow for processing market data and making trading decisions:

```mermaid
sequenceDiagram
    participant "Market" as MarketEnvironment
    participant "Agent" as LLMAgent
    participant "Memory" as BrainDB
    participant "LLM" as LLMBackend
    
    "Market"->>+"Agent": Provide market_info (date, price, filings, news)
    "Agent"->>+"Memory": Store market information
    Note over "Agent","Memory": Short-term: news<br>Mid-term: 10-Q filings<br>Long-term: 10-K filings
    "Agent"->>+"Memory": Query relevant memories
    "Memory"-->>-"Agent": Return relevant memories
    "Agent"->>+"LLM": Request reflection/decision with memories
    "LLM"-->>-"Agent": Return trading decision
    "Agent"->>+"Agent": Update portfolio
    "Agent"->>+"Memory": Update memory access counts
    "Memory"->>+"Memory": Decay and cleanup memories
```

Sources: `puppy/agent.py:565-610`

### Step-by-Step Process Flow

1. The MarketEnvironment provides market information to the LLMAgent
2. The LLMAgent processes and stores this information in the appropriate memory layers:
   - News goes to short-term memory
   - 10-Q filings go to mid-term memory
   - 10-K filings go to long-term memory
3. The agent queries relevant memories from all layers
4. The agent uses these memories to generate a trading reflection through the LLM
5. Based on the reflection, a trading decision is made
6. The portfolio is updated with the trading action
7. Memory access counters are updated based on performance feedback
8. Memory layers are updated (decay, cleanup, etc.)

Sources: `puppy/agent.py:565-610`

## Decision-Making Process

The decision-making process in FinMem involves several steps:

```mermaid
graph TD
    A["Market Information Input"] --> B["Process Market Data"]
    B --> C["Store in Memory Layers"]
    C --> D["Query Relevant Memories"]
    D --> E["Trading Reflection"]
    E --> F["Generate Trading Decision"]
    F --> G["Update Portfolio"]
    G --> H["Update Memory Access"]
    
    subgraph "Memory Querying"
        D1["Query Short-term Memory"]
        D2["Query Mid-term Memory"]
        D3["Query Long-term Memory"]
        D4["Query Reflection Memory"]
        
        D --> D1
        D --> D2
        D --> D3
        D --> D4
        
        D1 --> E
        D2 --> E
        D3 --> E
        D4 --> E
    end
    
    subgraph "Operation Modes"
        F1["Train Mode (Use Future Record)"]
        F2["Test Mode (Generate Decision)"]
        
        F --> F1
        F --> F2
    end
```

Sources: `puppy/agent.py:431-467`, `puppy/agent.py:351-428`

### Trading Reflection

The trading reflection process is a key component of the decision-making system. It uses the queried memories to generate a reasoned trading decision. The process involves:

1. Querying relevant memories from all layers
2. Combining these memories with the current market information
3. Using the language model to generate a reflection
4. Extracting a trading decision from the reflection
5. Storing the reflection in the reflection memory layer

In training mode, the reflection is guided by future market records, while in test mode, the agent must make decisions based solely on current and past information.

Sources: `puppy/agent.py:351-428`

## Memory Architecture

The memory system in FinMem is designed to mimic human memory processes, with different layers for different types of information:

```mermaid
graph TD
    A["BrainDB"] --> B["Short-term Memory"]
    A --> C["Mid-term Memory"]
    A --> D["Long-term Memory"]
    A --> E["Reflection Memory"]
    
    B --> F["Vector Storage (FAISS)"]
    C --> F
    D --> F
    E --> F
    
    B --> G["Recency Score"]
    B --> H["Importance Score"]
    B --> I["Compound Score"]
    
    subgraph "Memory Management"
        J["Exponential Decay"]
        K["Access Counter"]
        L["Memory Jumps"]
        M["Cleanup Thresholds"]
        
        J --> G
        K --> H
    end
```

Sources: `puppy/agent.py:123-124`

Each memory layer stores different types of information and has different retention characteristics:

| Memory Layer | Content | Retention | Source in Code |
|--------------|---------|-----------|----------------|
| Short-term | News, daily market information | Recent events, quickly decaying | `puppy/agent.py:179-183` |
| Mid-term | Quarterly reports (10-Q) | Medium-term trends and events | `puppy/agent.py:169-171` |
| Long-term | Annual reports (10-K) | Long-term fundamentals | `puppy/agent.py:173-177` |
| Reflection | Agent's analysis and reasoning | Key insights and learnings | `puppy/agent.py:422-426` |

The memory system uses a scoring mechanism to determine the relevance and importance of memories:
- **Recency Score**: Based on how recently the memory was created
- **Importance Score**: Based on access frequency and feedback
- **Compound Score**: A combination of recency and importance

For more details on the memory scoring system, see [Memory Scoring](#2.3).

Sources: `puppy/agent.py:467-563`

## Configuration System

The configuration system allows for customization of various aspects of the FinMem system:

```mermaid
graph LR
    subgraph "Configuration Files"
        A["config.toml"]
        B["tsla_tgi_config.toml"]
        C["tsla_gemini_config.toml"]
        D["tsla_gpt_config.toml"]
    end
    
    subgraph "Configuration Categories"
        E["Model Configuration"]
        F["Agent Parameters"]
        G["Memory Parameters"]
    end
    
    A --> E
    A --> F
    A --> G
    
    B --> E
    C --> E
    D --> E
```

Sources: `README.md:76-90`

The configuration system supports different LLM backends and allows customization of:
- Chat model settings (endpoint, model name, parameters)
- Agent parameters (character string, look-back window size)
- Memory management parameters (decay rates, thresholds)

For more details on configuration, see [Configuration](#7).

## Summary

The FinMem system architecture integrates several key components to create an LLM-based trading agent with a layered memory system. The architecture is designed to:

1. Process and store market information in appropriate memory layers
2. Query relevant memories based on the current situation
3. Generate reasoned trading decisions using an LLM
4. Update the memory system based on performance feedback

This layered approach allows the agent to maintain context and learn from past experiences, improving its trading performance over time.

---

# Page: Modes of Operation

# Modes of Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [puppy/reflection.py](puppy/reflection.py)

</details>



This document explains the two primary operational modes of the FinMem-LLM-StockTrading system: Train mode and Test mode. These modes determine how the LLM agent interacts with market data and makes trading decisions.

For information about the overall memory architecture, see [Memory System](#2).

## Mode Overview

The FinMem trading system operates in two distinct modes that define fundamentally different behavior patterns:

Title: FinMem Operation Modes

```mermaid
graph TD
    A["FinMem System"] --> B["Train Mode"]
    A --> C["Test Mode"]
    
    B --> D["Access to Future Records"]
    B --> E["Memory Population"]
    B --> F["Training Reflection"]
    
    C --> G["No Future Knowledge"]
    C --> H["Trading Decisions\n(buy/sell/hold)"]
    C --> I["Uses Pre-trained Memory"]
    
    B -.-> J["Checkpoint System"]
    C -.-> J
```

Sources: [README.md:143-144](), [puppy/reflection.py:392-405](), [puppy/reflection.py:408-421]()

## Train Mode

In Train mode, the system's primary purpose is to populate the agent's memory with market information to build its knowledge base for future trading decisions.

### Purpose and Behavior

The key characteristics of Train mode include:

1. **Future Knowledge Access**: The agent has access to what happens in the future (`future_record`), allowing it to learn with perfect hindsight
2. **Memory Population**: The primary goal is to build up the agent's hierarchical memory system
3. **No Explicit Trading Decisions**: The agent doesn't make buy/sell/hold decisions, but rather learns patterns and stores relevant information

### Train Mode Workflow

Title: Train Mode Operational Flow

```mermaid
sequenceDiagram
    participant User
    participant Market as "MarketEnvironment"
    participant Agent as "LLMAgent"
    participant Memory as "BrainDB"
    participant LLM as "ChatOpenAICompatible"
    
    User->>Market: Initialize with market data
    User->>Agent: Initialize with RunMode.Train
    
    loop For each trading day
        Market->>Agent: Provide market_info (date, price, filings, news)
        Market->>Agent: Provide future_record
        Agent->>Memory: Store market information
        Agent->>Memory: Query relevant memories
        Memory->>Agent: Return memories
        Agent->>LLM: Request reflection with memories and future_record
        Note over LLM: Uses train_prompt template
        LLM->>Agent: Return reflection (with memory indices)
        Agent->>Memory: Update memory based on reflection
        Agent->>Memory: Update memory access counts
    end
    
    Agent->>User: Return trained agent (saved to checkpoint)
```

Sources: [puppy/reflection.py:246-296](), [puppy/reflection.py:392-406](), [README.md:143-144]()

### Train Mode Implementation

In Train mode, the system uses specific factory methods and templates designed for training:

- `_train_reflection_factory`: Creates the Pydantic model for validating LLM responses in Train mode
- `_train_response_model_invest_info`: Builds the prompt and expected response structure for Train mode
- `train_prompt`: The template used to guide the LLM's responses during training
- `train_investment_info_prefix`: The template for formatting investment information with future records

The most important characteristic of Train mode is the inclusion of the `future_record` parameter in the reflection process, which contains information about how the market will perform in the future.

## Test Mode

Test mode evaluates the agent's trading performance using the knowledge it accumulated during training.

### Purpose and Behavior

The key characteristics of Test mode include:

1. **No Future Knowledge**: Makes decisions based only on historical and current information
2. **Explicit Trading Decisions**: The agent outputs specific buy/sell/hold decisions
3. **Pre-trained Memory Utilization**: Leverages memories gathered during Train mode
4. **Performance Measurement**: The agent's trading performance can be evaluated in real-world conditions

### Test Mode Workflow

Title: Test Mode Operational Flow

```mermaid
sequenceDiagram
    participant User
    participant Market as "MarketEnvironment"
    participant Agent as "LLMAgent"
    participant Memory as "BrainDB"
    participant LLM as "ChatOpenAICompatible"
    
    User->>User: Load trained agent from checkpoint
    User->>Market: Initialize with market data
    User->>Agent: Initialize with RunMode.Test and trained agent path
    
    loop For each trading day
        Market->>Agent: Provide market_info (date, price, filings, news)
        Agent->>Memory: Query relevant memories
        Memory->>Agent: Return memories
        Agent->>LLM: Request decision with memories
        Note over LLM: Uses test_prompt template
        LLM->>Agent: Return trading decision (buy/sell/hold + memory indices)
        Agent->>Agent: Update portfolio based on decision
        Agent->>Memory: Store decision in memory
    end
    
    Agent->>User: Return trading performance metrics
```

Sources: [puppy/reflection.py:298-351](), [puppy/reflection.py:408-422](), [README.md:143-144]()

### Test Mode Implementation

In Test mode, the system uses specialized methods and templates designed for making trading decisions:

- `_test_reflection_factory`: Creates the Pydantic model for validating LLM responses in Test mode
- `_test_response_model_invest_info`: Builds the prompt and expected response structure for Test mode
- `test_prompt`: The template used to guide the LLM during decision-making
- `test_investment_info_prefix`: The template for formatting investment information without future knowledge

The most significant difference is that Test mode requires an explicit `investment_decision` field in the LLM's response, which must be one of "buy", "sell", or "hold" as validated by the guardrails system.

## Code Implementation Details

The mode selection is controlled by the `RunMode` enum and affects the behavior of the `trading_reflection` function, which is the core interface for making trading decisions.

Title: Code Components Involved in Mode Selection

```mermaid
classDiagram
    class RunMode {
        Train
        Test
    }
    
    class LLMAgent {
        +step(market_info)
        +trading_reflection()
    }
    
    class reflection {
        +trading_reflection()
        +_train_reflection_factory()
        +_test_reflection_factory()
        +_train_response_model_invest_info()
        +_test_response_model_invest_info()
    }
    
    class GuardRails {
        +Guard.from_pydantic()
        +ValidChoices
    }
    
    RunMode -- LLMAgent: determines behavior of
    LLMAgent -- reflection: uses
    reflection -- GuardRails: validates outputs with
```

Sources: [puppy/reflection.py:6](), [puppy/reflection.py:354-456]()

The `trading_reflection` function serves as the central point where mode-specific behavior is implemented:

```python
if run_mode == RunMode.Train:
    response_model, investment_info = _train_response_model_invest_info(...)
    cur_prompt = train_prompt
else:
    response_model, investment_info = _test_response_model_invest_info(...)
    cur_prompt = test_prompt
```

This conditional logic determines which prompt templates and response models are used based on the operational mode.

## Mode Selection and Configuration

The operational mode is selected when running the system using the `--run-model` flag:

```bash
--run-model -rm TEXT Run mode: train or test [default: train]
```

When using Test mode, a trained agent must be provided using the `--trained-agent-path` parameter:

```bash
--trained-agent-path -tap TEXT Only used in test mode, the path of trained agent [default: None. Can be changed to data/05_train_model_output OR data/06_train_checkpoint]
```

The trained agent path points to a checkpoint created during a training run, which contains the agent's memory and other state information.

## Command Line Interface

The system provides command-line options for running in either mode:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--run-model` | Mode to run in (train/test) | train |
| `--start-time` | Training/test start time | 2022-06-30 |
| `--end-time` | Training/test end time | 2022-10-11 |
| `--trained-agent-path` | Path to trained agent (Test mode only) | None |
| `--checkpoint-path` | Where to save checkpoints | data/10_checkpoint_test |

Sources: [README.md:126-139]()

## Checkpointing System

Both training and testing processes can be interrupted and resumed using the checkpoint system.

Title: Checkpoint System Workflow

```mermaid
graph TD
    A["Start Simulation"] --> B{"Select Mode"}
    B -->|"New Run"| C["run.py sim"]
    B -->|"Resume from Checkpoint"| D["run.py sim-checkpoint"]
    
    C --> E["Configure Parameters\n--run-model train/test\n--config-path\n--checkpoint-path"]
    D --> F["Provide Checkpoint Path\n--checkpoint-path"]
    
    E --> G["Run Simulation"]
    F --> G
    
    G --> H["Save Periodic Checkpoints"]
    H --> I{"Interrupted?"}
    I -->|"Yes"| D
    I -->|"No"| J["Complete Simulation"]
```

Sources: [README.md:148-161]()

The checkpointing system allows:
- Saving the state of a long-running process
- Resuming from the saved point if interruption occurs
- Managing resources efficiently during extended simulations

To resume from a checkpoint, use the `sim-checkpoint` command instead of `sim`:

```bash
run.py sim-checkpoint --checkpoint-path <path> --run-model <train/test>
```

This loads the previously saved state of the agent and market environment and continues the simulation from where it left off.

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/__init__.py](puppy/__init__.py)
- [puppy/embedding.py](puppy/embedding.py)
- [puppy/memory_functions/__init__.py](puppy/memory_functions/__init__.py)
- [puppy/memory_functions/access_counter.py](puppy/memory_functions/access_counter.py)
- [puppy/memory_functions/compound_score.py](puppy/memory_functions/compound_score.py)
- [puppy/memory_functions/decay.py](puppy/memory_functions/decay.py)
- [puppy/memorydb.py](puppy/memorydb.py)

</details>



The Memory System is a hierarchical memory architecture that enables the FinMem trading agent to retain and access information over time with varying levels of persistence. It supports storing market data, agent reflections, and other trading-related information.

For an overview of how the Memory System fits into the larger FinMem architecture, see [FinMem-LLM-StockTrading Overview](#1).

## Architecture Overview

The Memory System consists of four distinct memory layers, each with different retention characteristics:

```mermaid
classDiagram
    class BrainDB {
        +MemoryDB short_term_memory
        +MemoryDB mid_term_memory
        +MemoryDB long_term_memory
        +MemoryDB reflection_memory
        +add_memory_short()
        +add_memory_mid()
        +add_memory_long()
        +add_memory_reflection()
        +query_short()
        +query_mid()
        +query_long()
        +query_reflection()
        +update_access_count_with_feed_back()
        +step()
    }
    
    class MemoryDB {
        +SortedList score_memory
        +faiss.IndexIDMap2 index
        +add_memory()
        +query()
        +update_access_count_with_feed_back()
        +_decay()
        +_clean_up()
        +step()
        +prepare_jump()
        +accept_jump()
    }
    
    class MemoryEntry {
        +str text
        +int id
        +float important_score
        +float recency_score
        +float delta
        +float important_score_recency_compound_score
        +int access_counter
        +date date
    }
    
    BrainDB *-- MemoryDB : contains
    MemoryDB *-- MemoryEntry : contains
```

Sources: [puppy/memorydb.py:32-458](), [puppy/memorydb.py:461-828]()

### Memory Layers

1. **Short-term Memory**: 
   - Stores recent information with rapid decay
   - Lowest initial importance scores
   - Can jump to mid-term when sufficiently important

2. **Mid-term Memory**:
   - Retains moderately important information
   - Medium initial importance scores
   - Can jump to long-term or short-term based on importance

3. **Long-term Memory**:
   - Preserves highly important information
   - Highest initial importance scores
   - Can jump to mid-term if importance decreases

4. **Reflection Memory**:
   - Stores agent's reflections and learnings
   - Separate from the main memory hierarchy (no jumps)
   - Used for long-term strategy development

Sources: [puppy/memorydb.py:461-828](), [puppy/memorydb.py:511-584]()

### Memory Entry Structure

Each memory entry is stored as a dictionary in `score_memory` with the following fields:

| Field | Type | Description |
|-------|------|-------------|
| `text` | str | The memory text content |
| `id` | int | Unique identifier |
| `important_score` | float | Importance score |
| `recency_score` | float | Recency score |
| `delta` | float | Time counter for decay |
| `important_score_recency_compound_score` | float | Combined score for sorting |
| `access_counter` | int | Counter for memory usage feedback |
| `date` | date | Date when memory was created |

Sources: [puppy/memorydb.py:112-123]()

## Memory Scoring System

The Memory System uses a sophisticated scoring mechanism to determine memory retention, retrieval, and movement between layers:

```mermaid
graph TD
    A["Memory Entry"] --> B["important_score"]
    A --> C["recency_score"]
    A --> D["delta"]
    
    B --> E["important_score_recency_compound_score"]
    C --> E
    
    F["ExponentialDecay.__call__"] --> B
    F --> C
    F --> D
    
    G["LinearImportanceScoreChange.__call__"] --> B
    H["access_counter"] --> G
    
    I["Query Text"] --> J["Vector Embedding"]
    J --> K["FAISS Similarity Search"]
    K --> L["similarity_score"]
    
    L --> M["LinearCompoundScore.merge_score"]
    E --> M
    M --> N["Final Retrieval Score"]
    
    O["Jump Thresholds"] --> P["Memory Jumps"]
    B --> P
```

Sources: [puppy/memorydb.py:104-110](), [puppy/memory_functions/compound_score.py:1-11](), [puppy/memory_functions/decay.py:5-21]()

### Score Types

1. **Importance Score** (`important_score`):
   - Measures memory relevance and value
   - Initialized differently for each memory layer
   - Increases with positive feedback
   - Decays gradually over time
   - Determines memory jumps between layers

2. **Recency Score** (`recency_score`):
   - Measures temporal relevance
   - Initialized to 1.0
   - Decays exponentially over time
   - Affects compound score calculation

3. **Compound Score** (`important_score_recency_compound_score`):
   - Combines importance and recency
   - Used for sorting memories in `score_memory`
   - Formula: `recency_score + importance_score / 100`

4. **Final Retrieval Score**:
   - Used only during memory queries
   - Combines vector similarity with compound score
   - Formula: `similarity_score + compound_score`

Sources: [puppy/memory_functions/compound_score.py:1-11](), [puppy/memorydb.py:197-201]()

### Score Calculation Classes

The scoring system utilizes several specialized classes:

1. **`ExponentialDecay`**: Decays importance and recency scores
2. **`LinearImportanceScoreChange`**: Updates importance based on access
3. **`LinearCompoundScore`**: Calculates compound and retrieval scores
4. **`ImportanceScoreInitialization`**: Sets initial importance scores

Sources: [puppy/memory_functions/decay.py:5-21](), [puppy/memory_functions/access_counter.py:1-4](), [puppy/memory_functions/compound_score.py:1-11]()

## Memory Operations

### Adding Memories

Memories are added through the `BrainDB` methods that delegate to the appropriate `MemoryDB.add_memory` method:

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Brain as BrainDB
    participant Memory as MemoryDB
    participant Embed as OpenAILongerThanContextEmb
    participant FAISS as FAISS Index
    
    Agent->>Brain: add_memory_short/mid/long/reflection(symbol, date, text)
    Brain->>Memory: add_memory(symbol, date, text)
    Memory->>Embed: Get embedding for text
    Embed-->>Memory: Return embedding
    Memory->>Memory: Initialize scores
    Memory->>FAISS: Add embedding with ID
    Memory->>Memory: Add to score_memory SortedList
```

Sources: [puppy/memorydb.py:84-136](), [puppy/memorydb.py:596-614]()

### Querying Memories

The query process combines vector similarity search with memory scoring:

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Brain as BrainDB
    participant Memory as MemoryDB
    participant Embed as OpenAILongerThanContextEmb
    participant FAISS as FAISS Index
    
    Agent->>Brain: query_short/mid/long/reflection(query_text, top_k, symbol)
    Brain->>Memory: query(query_text, top_k, symbol)
    Memory->>Embed: Get embedding of query_text
    Embed-->>Memory: Return embedding
    Memory->>FAISS: Search for similar embeddings
    FAISS-->>Memory: Return similarity scores and IDs
    Memory->>Memory: Calculate final scores
    Memory->>Memory: Sort and remove duplicates
    Memory-->>Brain: Return text and IDs
    Brain-->>Agent: Return text and IDs
```

Sources: [puppy/memorydb.py:138-218](), [puppy/memorydb.py:616-634]()

### Memory Management

Memory management is performed through `BrainDB.step()`, which orchestrates decay, cleanup, and jumps:

```mermaid
sequenceDiagram
    participant Brain as BrainDB
    participant Short as short_term_memory
    participant Mid as mid_term_memory
    participant Long as long_term_memory
    participant Reflection as reflection_memory
    
    Note over Brain: BrainDB.step()
    
    Brain->>Short: step()
    Short->>Short: _decay()
    Short->>Short: _clean_up()
    
    Brain->>Mid: step()
    Mid->>Mid: _decay()
    Mid->>Mid: _clean_up()
    
    Brain->>Long: step()
    Long->>Long: _decay()
    Long->>Long: _clean_up()
    
    Brain->>Reflection: step()
    Reflection->>Reflection: _decay()
    Reflection->>Reflection: _clean_up()
    
    Note over Brain,Reflection: Memory Jumps
    
    Brain->>Short: prepare_jump()
    Short-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Mid: accept_jump(jump_dict_short, "up")
    
    Brain->>Mid: prepare_jump()
    Mid-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Long: accept_jump(jump_dict_mid, "up")
    Brain->>Short: accept_jump(jump_dict_mid, "down")
    
    Brain->>Long: prepare_jump()
    Long-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Mid: accept_jump(jump_dict_long, "down")
```

Sources: [puppy/memorydb.py:681-769]()

#### Decay Process

All memories decay over time through `ExponentialDecay`:
- Recency score: `new_recency_score = exp(-(delta / recency_factor))`
- Importance score: `new_important_score = important_score * importance_factor`

Sources: [puppy/memory_functions/decay.py:5-21](), [puppy/memorydb.py:248-268]()

#### Cleanup Process

Memories are removed when they fall below configurable thresholds:
- Recency threshold: `recency_score < clean_up_threshold_dict["recency_threshold"]`
- Importance threshold: `important_score < clean_up_threshold_dict["importance_threshold"]`

Sources: [puppy/memorydb.py:270-295]()

#### Memory Jumps

Memories move between layers based on importance score thresholds:
- Jump up: `important_score >= jump_threshold_upper`
- Jump down: `important_score < jump_threshold_lower`

Sources: [puppy/memorydb.py:303-354](), [puppy/memorydb.py:356-378]()

### Updating Access Counts

Memory importance scores can be updated based on usage feedback:

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Brain as BrainDB
    participant Memory as MemoryDB
    
    Agent->>Brain: update_access_count_with_feed_back(symbol, ids, feedback)
    Brain->>Memory: update_access_count_with_feed_back(symbol, ids, feedback_list)
    Memory->>Memory: Find memory entries by ID
    Memory->>Memory: Increment access_counter by feedback
    Memory->>Memory: Update important_score using LinearImportanceScoreChange
    Memory->>Memory: Recalculate compound_score
```

Sources: [puppy/memorydb.py:220-246](), [puppy/memorydb.py:636-679](), [puppy/memory_functions/access_counter.py:1-4]()

## Vector Embedding

The Memory System uses `OpenAILongerThanContextEmb` for converting text to vector embeddings:

1. Handles text chunking for long content
2. Uses OpenAI's embedding models (default: `text-embedding-ada-002`)
3. Normalizes embeddings for cosine similarity in FAISS
4. Embedding dimension: 1536 for `text-embedding-ada-002`

```mermaid
graph TD
    A["Memory text"] --> B["OpenAILongerThanContextEmb.__call__"]
    B --> C["OpenAIEmbeddings.embed_documents"]
    C --> D["numpy array of embeddings"]
    D --> E["faiss.normalize_L2"]
    E --> F["Normalized embeddings"]
    F --> G["FAISS Index"]
```

Sources: [puppy/embedding.py:7-98](), [puppy/memorydb.py:92-94]()

## Configuration

The Memory System's behavior can be tuned through various configuration parameters:

### Jump Thresholds
- `jump_threshold_upper`: When to jump to higher memory layer
- `jump_threshold_lower`: When to jump to lower memory layer

### Decay Parameters
- `recency_factor`: Controls recency score decay rate (higher = slower decay)
- `importance_factor`: Controls importance score decay rate (higher = slower decay)

### Cleanup Thresholds
- `recency_threshold`: Minimum acceptable recency score
- `importance_threshold`: Minimum acceptable importance score

### Initial Scores
- Different importance score initialization for each memory layer

Sources: [puppy/memorydb.py:511-584]()

## Implementation Details

### Key Classes and Files

1. **`BrainDB`** [puppy/memorydb.py:461-828](): Main memory management class
2. **`MemoryDB`** [puppy/memorydb.py:32-458](): Individual memory layer implementation
3. **`id_generator_func`** [puppy/memorydb.py:23-29](): Generates unique memory IDs
4. **`ExponentialDecay`** [puppy/memory_functions/decay.py:5-21](): Handles memory decay
5. **`LinearImportanceScoreChange`** [puppy/memory_functions/access_counter.py:1-4](): Updates importance scores
6. **`LinearCompoundScore`** [puppy/memory_functions/compound_score.py:1-11](): Calculates compound scores
7. **`OpenAILongerThanContextEmb`** [puppy/embedding.py:7-98](): Handles text embedding

For more information about memory usage in the agent decision-making process, see [Agent System](#3) and [Trading Reflection](#3.1).

---

# Page: BrainDB

# BrainDB

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/memorydb.py](puppy/memorydb.py)

</details>



## Purpose and Scope

BrainDB is the central memory management system of the FinMem-LLM-StockTrading platform. It implements a hierarchical memory architecture that organizes information in four distinct memory layers: short-term, mid-term, long-term, and reflection memory. This document explains the BrainDB class, its architecture, memory management mechanisms, and key operations. For details about the specific memory layers themselves, see [Memory Layers](#2.2). For information about how memories are scored and ranked, see [Memory Scoring](#2.3).

## BrainDB Architecture

BrainDB acts as the orchestrator for the hierarchical memory system, managing the flow of information between different memory layers and providing a unified interface for memory operations.

```mermaid
classDiagram
    class BrainDB {
        +agent_name: str
        +emb_config: Dict
        +id_generator: id_generator_func
        +short_term_memory: MemoryDB
        +mid_term_memory: MemoryDB
        +long_term_memory: MemoryDB
        +reflection_memory: MemoryDB
        +removed_ids: List
        +add_memory_short()
        +add_memory_mid()
        +add_memory_long()
        +add_memory_reflection()
        +query_short()
        +query_mid()
        +query_long()
        +query_reflection()
        +update_access_count_with_feed_back()
        +step()
        +save_checkpoint()
        +load_checkpoint()
    }
    
    class MemoryDB {
        +db_name: str
        +id_generator: Callable
        +jump_threshold_upper: float
        +jump_threshold_lower: float
        +emb_func: OpenAILongerThanContextEmb
        +importance_score_initialization_func
        +recency_score_initialization_func
        +compound_score_calculation_func
        +decay_function
        +universe: Dict
        +add_memory()
        +query()
        +update_access_count_with_feed_back()
        +step()
        +prepare_jump()
        +accept_jump()
    }
    
    BrainDB *-- MemoryDB : "contains 4 instances"
```

Sources: [puppy/memorydb.py:461-829]()

## Memory Layers and Flow

BrainDB manages a four-tiered memory hierarchy. Information flows between these layers based on importance scores and jump thresholds.

```mermaid
graph TD
    A["Market Information"] --> B["Short-term Memory"]
    
    B -- "High importance\n(jump_threshold_upper)" --> C["Mid-term Memory"]
    C -- "High importance\n(jump_threshold_upper)" --> D["Long-term Memory"]
    
    C -- "Low importance\n(jump_threshold_lower)" --> B
    D -- "Low importance\n(jump_threshold_lower)" --> C
    
    E["Reflection Memory"] -- "Independent layer" --> E
    
    B --> |"query_short()"| F["LLMAgent"]
    C --> |"query_mid()"| F
    D --> |"query_long()"| F
    E --> |"query_reflection()"| F
```

Sources: [puppy/memorydb.py:461-770]()

## Memory Storage Implementation

Each memory layer (MemoryDB instance) utilizes FAISS for vector storage and similarity search. Memory entries are stored with various attributes including importance scores, recency scores, and compound scores.

```mermaid
classDiagram
    class MemoryEntry {
        +text: str
        +id: int
        +important_score: float
        +recency_score: float
        +delta: float
        +important_score_recency_compound_score: float
        +access_counter: int
        +date: date
    }
    
    class UniverseStorage {
        +score_memory: SortedList
        +index: faiss.IndexIDMap2
    }
    
    class MemoryDB {
        +universe: Dict[str, UniverseStorage]
    }
    
    MemoryDB *-- UniverseStorage : "contains per symbol"
    UniverseStorage *-- MemoryEntry : "contains many"
```

Sources: [puppy/memorydb.py:32-459]()

## Memory Management Process

The `step()` method in BrainDB is responsible for the periodic memory management process, which includes decay, cleanup, and memory jumps between layers.

```mermaid
sequenceDiagram
    participant Brain as BrainDB
    participant Short as short_term_memory
    participant Mid as mid_term_memory
    participant Long as long_term_memory
    participant Refl as reflection_memory
    
    Brain->>Short: step()
    Short-->>Brain: removed_ids
    Brain->>Mid: step()
    Mid-->>Brain: removed_ids
    Brain->>Long: step()
    Long-->>Brain: removed_ids
    Brain->>Refl: step()
    Refl-->>Brain: removed_ids
    
    Note over Brain,Short: Memory Jump Phase (repeated twice)
    
    Brain->>Short: prepare_jump()
    Short-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Mid: accept_jump(jump_dict_short, "up")
    
    Brain->>Mid: prepare_jump()
    Mid-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Long: accept_jump(jump_dict_mid, "up")
    Brain->>Short: accept_jump(jump_dict_mid, "down")
    
    Brain->>Long: prepare_jump()
    Long-->>Brain: jump_dict_up, jump_dict_down, deleted_ids
    Brain->>Mid: accept_jump(jump_dict_long, "down")
```

Sources: [puppy/memorydb.py:681-769]()

## Memory Operations

BrainDB provides several key operations for memory management:

### Memory Addition

BrainDB offers methods to add memories to each layer:

```python
add_memory_short(symbol: str, date: date, text: Union[List[str], str]) -> None
add_memory_mid(symbol: str, date: date, text: Union[List[str], str]) -> None
add_memory_long(symbol: str, date: date, text: Union[List[str], str]) -> None
add_memory_reflection(symbol: str, date: date, text: Union[List[str], str]) -> None
```

These methods add text entries with the specified date to the appropriate memory layer for a given trading symbol.

Sources: [puppy/memorydb.py:596-614]()

### Memory Querying

BrainDB provides query methods for each memory layer:

```python
query_short(query_text: str, top_k: int, symbol: str) -> Tuple[List[str], List[int]]
query_mid(query_text: str, top_k: int, symbol: str) -> Tuple[List[str], List[int]]
query_long(query_text: str, top_k: int, symbol: str) -> Tuple[List[str], List[int]]
query_reflection(query_text: str, top_k: int, symbol: str) -> Tuple[List[str], List[int]]
```

Each query returns a tuple containing a list of text entries and their corresponding IDs.

Sources: [puppy/memorydb.py:616-634]()

### Feedback Mechanism

BrainDB implements a feedback mechanism to update memory importance based on access:

```python
update_access_count_with_feed_back(symbol: str, ids: Union[List[int], int], feedback: int) -> None
```

This method increases the access counter for specified memories and updates their importance scores accordingly. It searches through all memory layers to find and update the specified memories.

Sources: [puppy/memorydb.py:636-679]()

## Memory Jump Mechanism

The memory jump mechanism is a key feature that moves memories between layers based on their importance scores:

1. **Up Jumps**: Memories with importance scores above the `jump_threshold_upper` move to a higher-level memory
2. **Down Jumps**: Memories with importance scores below the `jump_threshold_lower` move to a lower-level memory

This process happens during the `step()` method execution and is implemented through the `prepare_jump()` and `accept_jump()` methods of the MemoryDB class.

| Memory Layer | Jump Up Threshold | Jump Down Threshold | Destination on Jump Up | Destination on Jump Down |
|--------------|-------------------|---------------------|------------------------|--------------------------|
| Short-term   | Configurable      | -999999999 (none)   | Mid-term               | None                     |
| Mid-term     | Configurable      | Configurable        | Long-term              | Short-term               |
| Long-term    | 999999999 (none)  | Configurable        | None                   | Mid-term                 |
| Reflection   | 999999999 (none)  | -999999999 (none)   | None                   | None                     |

Sources: [puppy/memorydb.py:301-378](), [puppy/memorydb.py:681-769]()

## Initialization and Configuration

BrainDB can be initialized from a configuration dictionary using the `from_config` class method:

```mermaid
graph TD
    subgraph "BrainDB.from_config()"
        A["Parse configuration"] --> B["Create id_generator"]
        B --> C["Set up logger"]
        C --> D["Create short_term_memory"]
        D --> E["Create mid_term_memory"]
        E --> F["Create long_term_memory"]
        F --> G["Create reflection_memory"]
        G --> H["Return new BrainDB instance"]
    end
    
    subgraph "Configuration Parameters"
        I["general.agent_name"]
        J["general.trading_symbol"]
        K["agent.agent_1.embedding.detail"]
        L["short.*"]
        M["mid.*"]
        N["long.*"]
        O["reflection.*"]
    end
    
    I --> A
    J --> A
    K --> A
    L --> D
    M --> E
    N --> F
    O --> G
```

Sources: [puppy/memorydb.py:487-594]()

## Checkpointing

BrainDB provides methods to save and load its state:

```python
save_checkpoint(path: str, force: bool = False) -> None
load_checkpoint(path: str) -> BrainDB
```

The checkpoint includes:
- BrainDB state (agent name, embedding configuration, etc.)
- Each memory layer's state (saved separately in subdirectories)
- Memory content for each layer

Sources: [puppy/memorydb.py:771-828]()

## Integration with LLMAgent

In the larger FinMem system, BrainDB is used by the LLMAgent for memory-augmented trading decisions:

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Brain as BrainDB
    participant Market as MarketEnvironment
    
    Market->>Agent: market_info(date, price, filings, news)
    Agent->>Brain: add_memory_short(filings, news)
    
    Agent->>Brain: query_short(query, top_k, symbol)
    Agent->>Brain: query_mid(query, top_k, symbol)
    Agent->>Brain: query_long(query, top_k, symbol)
    Agent->>Brain: query_reflection(query, top_k, symbol)
    Brain-->>Agent: relevant memories
    
    Agent->>Agent: make trading decision using memories
    Agent->>Brain: update_access_count_with_feed_back(ids, feedback)
    
    Note over Agent,Brain: End of trading day
    Agent->>Brain: step()
```

Sources: [puppy/memorydb.py:461-829]()

## Performance Considerations

The BrainDB system uses several techniques to optimize performance:

1. **FAISS Vector Index**: Provides efficient similarity search for memory retrieval
2. **SortedList**: Maintains memories sorted by compound scores for efficient access
3. **Memory Cleanup**: Removes low-importance memories to prevent unbounded growth
4. **Tiered Storage**: Organizes memories by importance, allowing quick access to relevant information

Sources: [puppy/memorydb.py:32-459]()

---

# Page: Memory Layers

# Memory Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/__init__.py](puppy/__init__.py)
- [puppy/embedding.py](puppy/embedding.py)
- [puppy/memory_functions/__init__.py](puppy/memory_functions/__init__.py)
- [puppy/memory_functions/access_counter.py](puppy/memory_functions/access_counter.py)
- [puppy/memory_functions/compound_score.py](puppy/memory_functions/compound_score.py)
- [puppy/memory_functions/decay.py](puppy/memory_functions/decay.py)
- [puppy/memorydb.py](puppy/memorydb.py)

</details>



## Overview

This document details the four memory layers in the FinMem-LLM-StockTrading system: short-term, mid-term, long-term, and reflection. These layers form a hierarchical memory architecture that enables effective storage, retrieval, and management of trading-related information with varying levels of importance and relevance. For information about the memory scoring system, see [Memory Scoring](#2.3).

Sources: [puppy/memorydb.py:461-828]()

## Memory Layer Architecture

```mermaid
graph TD
    subgraph "BrainDB"
        A["short_term_memory\n(MemoryDB)"] --> |"Jump Up"| B["mid_term_memory\n(MemoryDB)"]
        B --> |"Jump Up"| C["long_term_memory\n(MemoryDB)"]
        B --> |"Jump Down"| A
        C --> |"Jump Down"| B
        D["reflection_memory\n(MemoryDB)"]
    end

    E["LLMAgent"] --> |"Uses"| BrainDB
    F["Market Information"] --> |"Stored in"| A
    F --> |"Important facts"| B
    F --> |"Critical knowledge"| C
    G["Agent Reflections"] --> |"Stored in"| D

    A --> |"query_short()"| H["Query Results"]
    B --> |"query_mid()"| H
    C --> |"query_long()"| H
    D --> |"query_reflection()"| H
```

Sources: [puppy/memorydb.py:461-480](), [puppy/memorydb.py:616-634]()

## Memory Layer Characteristics

The four memory layers serve distinct purposes and have different configurations:

| Memory Layer | Purpose | Jump Behavior | Typical Content |
|--------------|---------|---------------|-----------------|
| Short-term   | Stores recent market information | Can jump up to mid-term when important | Daily market data, recent news, recent filings |
| Mid-term     | Stores moderately important information | Can jump up to long-term or down to short-term | Key market trends, significant company events |
| Long-term    | Stores critical information | Can jump down to mid-term | Foundational company knowledge, major market events |
| Reflection   | Stores agent's reflections | Doesn't participate in jumping | Trading decisions, performance analysis, reasoning |

Sources: [puppy/memorydb.py:511-584]()

## Memory Layer Movement Mechanism

```mermaid
flowchart TD
    A["Memory Entry"] --> B{"Importance Score\nEvaluation"}
    
    B -->|"Score > Upper Threshold"| C["Jump to Higher Layer"]
    B -->|"Score < Lower Threshold"| D["Jump to Lower Layer"]
    B -->|"Between Thresholds"| E["Stay in Current Layer"]
    
    C --> F["Update Recency Score"]
    C --> G["Reset Delta"]
    
    subgraph "Memory Movement Thresholds"
        H["Short-term: Upper=config value, Lower=none"]
        I["Mid-term: Upper=config value, Lower=config value"]
        J["Long-term: Upper=none, Lower=config value"]
        K["Reflection: No movement thresholds"]
    end
```

Sources: [puppy/memorydb.py:297-354](), [puppy/memorydb.py:681-769]()

## Memory Layer Configuration

Each memory layer is initialized with specific parameters that determine its behavior:

### Initialization Parameters

```mermaid
classDiagram
    class MemoryDB {
        +String db_name
        +Function id_generator
        +Float jump_threshold_upper
        +Float jump_threshold_lower
        +Dict emb_config
        +Function importance_score_initialization
        +Function recency_score_initialization
        +Function compound_score_calculation
        +Function importance_score_change_access_counter
        +Function decay_function
        +Dict clean_up_threshold_dict
    }

    class BrainDB {
        +MemoryDB short_term_memory
        +MemoryDB mid_term_memory
        +MemoryDB long_term_memory
        +MemoryDB reflection_memory
        +Function step()
        +Function query_short()
        +Function query_mid()
        +Function query_long()
        +Function query_reflection()
    }

    BrainDB "1" *-- "4" MemoryDB : contains
```

Sources: [puppy/memorydb.py:32-68](), [puppy/memorydb.py:461-485]()

### Layer-Specific Configurations

1. **Short-term Memory**:
   - Has an upper threshold but no lower threshold (set to -999999999)
   - Memories can only move up to mid-term memory
   - Typically has faster decay rates

2. **Mid-term Memory**:
   - Has both upper and lower thresholds
   - Memories can move up to long-term or down to short-term
   - Moderate decay rates

3. **Long-term Memory**:
   - Has no upper threshold (set to 999999999) but has a lower threshold
   - Memories can only move down to mid-term memory
   - Typically has slower decay rates

4. **Reflection Memory**:
   - Has neither upper nor lower thresholds (both set to extreme values)
   - Does not participate in the memory movement mechanism
   - Specialized storage for agent's reflections

Sources: [puppy/memorydb.py:511-584]()

## Memory Movement Process

The memory movement process is executed in the `step()` method of the `BrainDB` class:

```mermaid
sequenceDiagram
    participant B as BrainDB
    participant S as Short-term Memory
    participant M as Mid-term Memory
    participant L as Long-term Memory
    
    B->>S: step()
    Note over S: Decay memories
    Note over S: Clean up memories
    
    B->>M: step()
    Note over M: Decay memories
    Note over M: Clean up memories
    
    B->>L: step()
    Note over L: Decay memories
    Note over L: Clean up memories
    
    B->>S: prepare_jump()
    S-->>B: jump_dict_up, jump_dict_down
    B->>M: accept_jump(jump_dict_up)
    
    B->>M: prepare_jump()
    M-->>B: jump_dict_up, jump_dict_down
    B->>L: accept_jump(jump_dict_up)
    B->>S: accept_jump(jump_dict_down)
    
    B->>L: prepare_jump()
    L-->>B: jump_dict_up, jump_dict_down
    B->>M: accept_jump(jump_dict_down)
```

Sources: [puppy/memorydb.py:681-769](), [puppy/memorydb.py:297-354]()

## Memory Decay Functions

Each memory layer uses an `ExponentialDecay` function with layer-specific parameters:

```mermaid
graph LR
    A["Memory Entry"] --> B["ExponentialDecay Function"]
    B --> C["Updated Memory Entry"]
    
    subgraph "Decay Process"
        D["Increment Delta"]
        E["Calculate New Recency Score"]
        F["Calculate New Importance Score"]
    end
    
    B --> D
    D --> E
    D --> F
    
    G["recency_factor Parameter"] --> E
    H["importance_factor Parameter"] --> F
```

The decay formula follows:
- New recency score = exp(-(delta / recency_factor))
- New importance score = importance_score * importance_factor

Sources: [puppy/memory_functions/decay.py:5-21]()

## Memory Layer Implementation Details

### Memory Storage Structure

Each memory layer maintains a collection of memories for different symbols (e.g., stock tickers):

```mermaid
graph TD
    A["MemoryDB"] --> B["Universe Dictionary"]
    B --> C["Symbol 1"]
    B --> D["Symbol 2"]
    B --> E["Symbol N"]
    
    C --> F["score_memory (SortedList)"]
    C --> G["index (FAISS Vector Index)"]
    
    F --> H["Memory Entry 1\n{text, id, important_score, etc.}"]
    F --> I["Memory Entry 2\n{text, id, important_score, etc.}"]
    F --> J["Memory Entry N\n{text, id, important_score, etc.}"]
    
    G --> K["Vector Embeddings\nfor Similarity Search"]
```

Sources: [puppy/memorydb.py:68-82]()

### Memory Entry Structure

Each memory entry contains:

| Field | Type | Description |
|-------|------|-------------|
| text | string | The actual memory content |
| id | integer | Unique identifier for the memory |
| important_score | float | Importance score of the memory |
| recency_score | float | Recency score of the memory |
| delta | integer | Counter for decay function |
| important_score_recency_compound_score | float | Combined score for ranking |
| access_counter | integer | How often the memory has been accessed |
| date | date | Date associated with the memory |

Sources: [puppy/memorydb.py:111-123]()

## Memory Querying Process

The memory querying process uses FAISS (Facebook AI Similarity Search) for efficient similarity-based retrieval:

```mermaid
sequenceDiagram
    participant A as Agent
    participant B as BrainDB
    participant M as MemoryDB
    participant F as FAISS Index
    
    A->>B: query_short/mid/long/reflection(query_text, top_k, symbol)
    B->>M: query(query_text, top_k, symbol)
    
    M->>M: Check if symbol exists and has memories
    
    M->>F: Embed query text
    M->>F: Search for similar embeddings (Part 1)
    F-->>M: Return similar memories with scores
    
    M->>F: Get top compound-score memories
    M->>F: Search among these (Part 2)
    F-->>M: Return additional matches
    
    M->>M: Sort and deduplicate results
    M-->>B: Return text and IDs
    B-->>A: Return query results
```

Sources: [puppy/memorydb.py:138-218]()

## Memory Add and Update Processes

### Adding Memories

```mermaid
graph TD
    A["add_memory_short/mid/long/reflection()"] --> B["MemoryDB.add_memory()"]
    B --> C["Create embedding for text"]
    C --> D["Generate unique IDs"]
    D --> E["Initialize importance scores"]
    E --> F["Initialize recency scores"]
    F --> G["Calculate compound scores"]
    G --> H["Add to FAISS index"]
    G --> I["Add to score_memory SortedList"]
```

Sources: [puppy/memorydb.py:84-136](), [puppy/memorydb.py:596-614]()

### Updating Memory Access Counts

```mermaid
graph TD
    A["update_access_count_with_feed_back()"] --> B["Find memories by IDs"]
    B --> C["Increment access counter by feedback value"]
    C --> D["Update importance score"]
    D --> E["Recalculate compound score"]
```

Sources: [puppy/memorydb.py:220-246](), [puppy/memorydb.py:636-679]()

## Memory Layer Integration

The BrainDB class seamlessly integrates the four memory layers and provides unified interfaces for:
- Adding memories to specific layers
- Querying specific layers
- Managing memory movement between layers
- Updating memory access counts with feedback

The memory layers are a core component of the FinMem-LLM-StockTrading system, enabling the LLMAgent to maintain a structured representation of trading knowledge with appropriate prioritization of information.

Sources: [puppy/memorydb.py:461-828]()

---

# Page: Memory Scoring

# Memory Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/__init__.py](puppy/__init__.py)
- [puppy/embedding.py](puppy/embedding.py)
- [puppy/memory_functions/__init__.py](puppy/memory_functions/__init__.py)
- [puppy/memory_functions/access_counter.py](puppy/memory_functions/access_counter.py)
- [puppy/memory_functions/compound_score.py](puppy/memory_functions/compound_score.py)
- [puppy/memory_functions/decay.py](puppy/memory_functions/decay.py)
- [puppy/memorydb.py](puppy/memorydb.py)

</details>



This document explains the memory scoring system used in FinMem's hierarchical memory architecture. Memory scoring determines how memories are valued, retained, retrieved, and moved between different memory layers. For information about the memory layers themselves, see [Memory Layers](#2.2).

## Overview

The memory scoring system plays a critical role in managing how information flows through the different memory layers in the FinMem trading agent. Each memory entry in the system has several associated scores that determine its importance, recency, and overall relevance:

- **Importance Score**: Represents the intrinsic value or significance of a memory
- **Recency Score**: Indicates how fresh or recent a memory is
- **Compound Score**: A combination of importance and recency that determines overall value
- **Access Counter**: Tracks how frequently a memory is accessed and found useful

These scores drive three key memory management mechanisms:
1. **Memory Retrieval**: Determines which memories are returned during queries
2. **Memory Movement**: Controls how memories move between layers (short-term, mid-term, long-term)
3. **Memory Retention**: Decides which memories to keep and which to discard

Sources: [puppy/memorydb.py:32-460]()

## Score Types and Calculation

### Importance Score

The importance score represents how valuable a memory is to the agent. It determines whether a memory should be retained, promoted to a higher layer, or demoted to a lower layer.

```mermaid
graph TD
    A["Memory Creation"] --> B["Initial Importance Score"]
    B --> C["Current Importance Score"]
    D["Access Counter"] --> E["LinearImportanceScoreChange"]
    E --> C
    F["Time Passing"] --> G["ExponentialDecay"]
    G --> C
    C --> H["Memory Layer Jumps"]
    C --> I["Memory Retention Decisions"]
```

Key implementation details:
- Initial values vary by memory layer (higher layers get higher initial scores)
- Importance scores decay over time via `ExponentialDecay`
- When a memory is accessed and provides value, its importance increases via `LinearImportanceScoreChange`
- The score is used to determine if a memory should move between layers

Sources: [puppy/memory_functions/__init__.py:1-7](), [puppy/memory_functions/access_counter.py:1-4](), [puppy/memorydb.py:228-242]()

### Recency Score

The recency score represents how recent or fresh a memory is. It typically starts at a maximum value and decays over time.

```mermaid
graph TD
    A["Memory Creation"] --> B["Initial Recency Score (Constant)"]
    B --> C["Current Recency Score"]
    D["Time Passing"] --> E["ExponentialDecay.recency_factor"]
    E --> C
    C --> F["Compound Score Calculation"]
    C --> G["Memory Cleanup Decisions"]
```

Key implementation details:
- Initialized with `R_ConstantInitialization` (typically to 1.0)
- Decays exponentially over time using the `recency_factor` parameter
- Used in compound score calculation and cleanup decisions

Sources: [puppy/memory_functions/__init__.py:8](), [puppy/memory_functions/decay.py:5-21]()

### Compound Score

The compound score combines importance and recency into a single value that influences memory retrieval ranking.

```mermaid
graph TD
    A["Importance Score"] --> B["LinearCompoundScore.recency_and_importance_score()"]
    C["Recency Score"] --> B
    B --> D["Compound Score"]
    E["Vector Similarity Score"] --> F["LinearCompoundScore.merge_score()"]
    D --> F
    F --> G["Final Ranking Score for Retrieval"]
```

Key implementation details:
- Calculated as `recency_score + importance_score/100`
- Importance score is capped at 100 for this calculation
- During retrieval, combined with vector similarity score
- Used to rank memories when determining which to return in queries

Sources: [puppy/memory_functions/compound_score.py:1-12](), [puppy/memorydb.py:104-107](), [puppy/memorydb.py:198-200]()

## Score Decay and Update Mechanisms

### Exponential Decay

All memories decay over time, making them less relevant unless they are regularly accessed and reinforced.

```mermaid
graph TD
    A["Memory in Database"] --> B["Daily Step Function Call"]
    B --> C["ExponentialDecay.__call__()"]
    C --> D["Decayed Recency Score"]
    C --> E["Decayed Importance Score"]
    C --> F["Incremented Delta (Time Counter)"]
    D --> G["Update Memory Record"]
    E --> G
    F --> G
    G --> H["Recalculate Compound Score"]
```

Implementation details:
- Applied in the `step()` method that runs on a regular basis (daily in trading simulation)
- Recency score decays according to `exp(-(delta/recency_factor))`
- Importance score decays by multiplying by `importance_factor` (e.g., 0.988)
- Delta is a counter that tracks how long the memory has existed

Sources: [puppy/memory_functions/decay.py:5-21](), [puppy/memorydb.py:248-268]()

### Access Counter and Feedback

The access counter mechanism allows the system to strengthen important memories based on usage:

```mermaid
graph TD
    A["Memory Retrieved"] --> B["Agent Uses Memory"]
    B --> C["Agent Provides Feedback"]
    C -->|"Positive Feedback"| D["Increase Access Counter"]
    D --> E["LinearImportanceScoreChange"]
    E --> F["Increased Importance Score"]
    F --> G["Recalculate Compound Score"]
    F --> H["Affect Future Memory Layer Decisions"]
```

Implementation details:
- When memories prove useful, their access counters are incremented
- The `LinearImportanceScoreChange` increases importance score linearly based on access count
- Default implementation adds `access_counter * 5` to the importance score
- This mechanism creates a feedback loop that strengthens useful memories

Sources: [puppy/memory_functions/access_counter.py:1-4](), [puppy/memorydb.py:220-246]()

## Memory Management Based on Scores

### Memory Jumps

One of the most important aspects of the memory system is the ability for memories to move between layers based on their scores.

```mermaid
graph TD
    A["Memory in Layer X"] --> B["BrainDB.step() Called"]
    B --> C["MemoryDB.prepare_jump()"]
    C --> D{"Check Importance Score"}
    D -->|"> jump_threshold_upper"| E["Move to Higher Layer"]
    D -->|"< jump_threshold_lower"| F["Move to Lower Layer"]
    D -->|"Within Thresholds"| G["Stay in Current Layer"]
    E --> H["Accept_jump in Higher Layer"]
    F --> I["Accept_jump in Lower Layer"]
    H --> J["Reset Recency in New Layer"]
    I --> J
```

Implementation details:
- Each memory layer has configurable `jump_threshold_upper` and `jump_threshold_lower` values
- Short-term memory can only move up (no lower threshold)
- Long-term memory can only move down (no upper threshold)
- Mid-term memory can move both up and down
- When a memory jumps, it retains its importance score but gets a fresh recency score

Sources: [puppy/memorydb.py:301-379](), [puppy/memorydb.py:708-768]()

### Memory Cleanup

Memories that fall below certain thresholds are removed from the system:

```mermaid
graph TD
    A["Memory in MemoryDB"] --> B["MemoryDB.step() Called"]
    B --> C["_decay() Applied"]
    C --> D["_clean_up() Called"]
    D --> E{"Check Scores Against Thresholds"}
    E -->|"Recency < recency_threshold"| F["Remove Memory"]
    E -->|"Importance < importance_threshold"| F
    E -->|"Scores Above Thresholds"| G["Retain Memory"]
    F --> H["Update Memory List"]
    F --> I["Remove from Vector Index"]
    G --> J["Continue Decay Process"]
```

Implementation details:
- Configured via `clean_up_threshold_dict` with keys:
  - `recency_threshold`: Minimum acceptable recency score
  - `importance_threshold`: Minimum acceptable importance score
- Different memory layers can have different cleanup thresholds
- When a memory is removed, it's deleted from both the score records and the vector index

Sources: [puppy/memorydb.py:270-295]()

## Memory Retrieval and Scoring

When the agent needs to retrieve relevant memories, the scoring system plays a key role in determining which memories are returned:

```mermaid
graph TD
    A["Query Text"] --> B["Embedding Function"]
    B --> C["Vector Embedding"]
    C --> D["FAISS Vector Search"]
    D --> E["Top-k Similar Memories by Vector"]
    D --> F["Top-k Memories by Compound Score"]
    E --> G["Calculate Combined Scores"]
    F --> G
    G --> H["Rank and Deduplicate"]
    H --> I["Return Final Top-k Memories"]
```

Implementation details:
- Vector similarity search finds memories semantically similar to the query
- The system combines vector similarity with the compound score
- The final ranking formula is `similarity_score + compound_score`
- Results are deduplicated to ensure diversity
- Each memory layer is queried separately with different top-k values

Sources: [puppy/memorydb.py:138-218]()

## Configuration Parameters

The memory scoring system can be extensively configured through parameters:

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `importance_score_initialization` | Function to initialize importance scores | `I_SampleInitialization_Short/Mid/Long` |
| `jump_threshold_upper` | Threshold for jumping to higher layer | `70` (mid), `999999999` (long, disabled) |
| `jump_threshold_lower` | Threshold for jumping to lower layer | `-999999999` (short, disabled), `20` (mid) |
| `recency_factor` | Controls recency score decay rate | `10.0` (slower decay), `5.0` (faster decay) |
| `importance_factor` | Controls importance score decay rate | `0.988` (slower decay), `0.95` (faster decay) |
| `clean_up_threshold_dict` | Thresholds for memory cleanup | `{"recency_threshold": 0.01, "importance_threshold": 5}` |

These parameters can be adjusted per memory layer to optimize performance. Each memory layer (short, mid, long, reflection) in BrainDB has its own configuration.

Sources: [puppy/memorydb.py:32-60](), [puppy/memorydb.py:488-584]()

## Implementation Class Structure

The memory scoring system is implemented through several key classes:

```mermaid
classDiagram
    class "MemoryDB" {
        +db_name
        +jump_threshold_upper
        +jump_threshold_lower
        +importance_score_initialization_func
        +recency_score_initialization_func
        +compound_score_calculation_func
        +decay_function
        +importance_score_change_access_counter
        +clean_up_threshold_dict
        +add_memory()
        +query()
        +update_access_count_with_feed_back()
        +step()
        +prepare_jump()
        +accept_jump()
    }
    
    class "BrainDB" {
        +short_term_memory: MemoryDB
        +mid_term_memory: MemoryDB
        +long_term_memory: MemoryDB
        +reflection_memory: MemoryDB
        +step()
    }
    
    class "ExponentialDecay" {
        +recency_factor
        +importance_factor
        +__call__()
    }
    
    class "LinearCompoundScore" {
        +recency_and_importance_score()
        +merge_score()
    }
    
    class "LinearImportanceScoreChange" {
        +__call__()
    }
    
    BrainDB *-- "4" MemoryDB : contains
    MemoryDB --> ExponentialDecay : uses
    MemoryDB --> LinearCompoundScore : uses
    MemoryDB --> LinearImportanceScoreChange : uses
```

Sources: [puppy/memorydb.py:32-460](), [puppy/memorydb.py:461-828](), [puppy/memory_functions/decay.py:5-21](), [puppy/memory_functions/compound_score.py:1-12](), [puppy/memory_functions/access_counter.py:1-4]()

## Summary

The memory scoring system is central to the FinMem agent's ability to effectively manage information across multiple memory layers. By assigning and updating scores based on importance and recency, the system ensures that:

1. The most relevant memories are retrieved during decision-making
2. Important information migrates to more stable, long-term memory
3. Trivial or outdated information is eventually forgotten
4. The agent can efficiently use its memory capacity

This scoring system creates a dynamic memory management approach that mimics aspects of human memory, with information moving between short-term, mid-term, and long-term storage based on its demonstrated value to the agent.

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/agent.py](puppy/agent.py)
- [puppy/reflection.py](puppy/reflection.py)

</details>



The Agent System is the central decision-making component of the FinMem-LLM-StockTrading system. It is responsible for processing market information, utilizing the memory system to inform trading decisions, and managing the portfolio. This page details the implementation of the `LLMAgent` class, which serves as the primary agent for making trading decisions based on memory and market data.

For information about the underlying memory system that the agent uses, see [Memory System](#2).

## Overview of the Agent System

The LLMAgent acts as the decision-making brain of the trading system. It combines market information with memories from the BrainDB to make informed trading decisions. The agent operates in two modes:

1. **Train Mode**: Uses historical market data and known future performance to learn
2. **Test Mode**: Makes real trading decisions based on market information without future knowledge

```mermaid
graph TD
    A["LLMAgent"] --> B["Memory Management"]
    A --> C["Market Processing"]
    A --> D["Decision Making"]
    A --> E["Portfolio Management"]
    
    B --> F["BrainDB Interface"]
    B --> G["Memory Querying"]
    B --> H["Memory Updating"]
    
    C --> I["Filing Processing"]
    C --> J["News Processing"]
    C --> K["Price Updates"]
    
    D --> L["Reflection"]
    D --> M["Action Generation"]
    
    E --> N["Position Management"]
    E --> O["Performance Tracking"]
    
    L --> P["Memory Access Counter"]
    L --> Q["Trading Decisions"]
```

Sources: [puppy/agent.py:87-657]()

## Agent Architecture

The LLMAgent architecture consists of several key components working together to process information and make decisions:

```mermaid
classDiagram
    class LLMAgent {
        +brain: BrainDB
        +portfolio: Portfolio
        +guardrail_endpoint: function
        +reflection_result_series_dict: Dict
        +step(market_info, run_mode)
        +_reflect(cur_date, run_mode, cur_record)
        +_handling_filings(cur_date, filing_q, filing_k)
        +_handling_news(cur_date, news)
        +_update_access_counter()
        +save_checkpoint(path, force)
        +load_checkpoint(path)
    }
    
    class BrainDB {
        +short_memory: MemoryDB
        +mid_memory: MemoryDB
        +long_memory: MemoryDB
        +reflection_memory: MemoryDB
        +add_memory_short()
        +add_memory_mid()
        +add_memory_long()
        +add_memory_reflection()
        +query_short()
        +query_mid()
        +query_long()
        +query_reflection()
    }
    
    class Portfolio {
        +record_action(action)
        +update_market_info(price, date)
        +update_portfolio_series()
        +get_feedback_response()
        +get_moment(moment_window)
    }
    
    LLMAgent --> BrainDB: uses
    LLMAgent --> Portfolio: manages
    LLMAgent ..> "trading_reflection()": calls
```

Sources: [puppy/agent.py:87-657](), [puppy/reflection.py:354-455]()

## Decision Making Process

The agent follows a specific step-by-step process to make trading decisions based on market information and memory:

```mermaid
sequenceDiagram
    participant MI as "Market Information"
    participant LA as "LLMAgent"
    participant BD as "BrainDB"
    participant RF as "trading_reflection()"
    participant PF as "Portfolio"
    
    MI->>LA: step(market_info, run_mode)
    LA->>LA: _handling_filings(filing_q, filing_k)
    LA->>BD: add_memory_mid(filing_q)
    LA->>BD: add_memory_long(filing_k)
    LA->>LA: _handling_news(news)
    LA->>BD: add_memory_short(news)
    LA->>PF: update_market_info(price, date)
    LA->>LA: _reflect(date, run_mode, record)
    LA->>BD: query_short/mid/long/reflection()
    LA->>RF: trading_reflection(...)
    RF-->>LA: reflection_result
    LA->>BD: add_memory_reflection(summary_reason)
    
    alt Train Mode
        LA->>LA: _construct_train_actions(record)
    else Test Mode
        LA->>LA: __process_test_action(reflection_result)
    end
    
    LA->>PF: record_action(action)
    LA->>PF: update_portfolio_series()
    LA->>LA: _update_access_counter()
    LA->>BD: update_access_count_with_feed_back()
    LA->>BD: step()
```

Sources: [puppy/agent.py:565-610]()

## Memory Interaction

The LLMAgent interacts with the memory system through the BrainDB interface, using memories to inform trading decisions and updating memory access counts based on performance:

```mermaid
graph TD
    A["LLMAgent._reflect()"] --> B["__query_info_for_reflection()"]
    B --> C["BrainDB.query_short()"]
    B --> D["BrainDB.query_mid()"]
    B --> E["BrainDB.query_long()"]
    B --> F["BrainDB.query_reflection()"]
    
    A --> G["__reflection_on_record()"]
    G --> H["trading_reflection()"]
    
    H --> I["_format_memories()"] 
    H --> J["_train_reflection_factory()/\n_test_reflection_factory()"]
    
    H --> K["Generate Reflection Result"]
    K --> L["BrainDB.add_memory_reflection()"]
    
    M["LLMAgent._update_access_counter()"] --> N["Portfolio.get_feedback_response()"]
    M --> O["__update_short_memory_access_counter()"]
    M --> P["__update_mid_memory_access_counter()"]
    M --> Q["__update_long_memory_access_counter()"]
    M --> R["__update_reflection_memory_access_counter()"]
    
    O --> S["BrainDB.update_access_count_with_feed_back()"]
    P --> S
    Q --> S
    R --> S
```

Sources: [puppy/agent.py:185-349](), [puppy/agent.py:351-429](), [puppy/agent.py:432-458](), [puppy/agent.py:468-563]()

## Trading Reflection Process

The trading reflection process is a key function that combines market information with memories to generate trading decisions:

```mermaid
flowchart TD
    A["trading_reflection()"] --> B["_format_memories()"]
    B --> C{"RunMode?"}
    
    C -->|Train| D["_train_response_model_invest_info()"]
    C -->|Test| E["_test_response_model_invest_info()"]
    
    D --> F["Create Response Model"]
    E --> F
    
    D --> G["Format Investment Info"]
    E --> G
    
    F --> H["Guard.from_pydantic()"]
    G --> I["guardrail_endpoint()"]
    
    H --> I
    I --> J["Process LLM Response"]
    J --> K["_delete_placeholder_info()"]
    K --> L["Return Validated Output"]
```

Sources: [puppy/reflection.py:354-455](), [puppy/reflection.py:141-224](), [puppy/reflection.py:246-351]()

## Memory Processing in the Agent System

The LLMAgent processes different types of market information and stores them in appropriate memory layers:

| Information Type | Memory Layer | Processing Function | Purpose |
|-----------------|--------------|---------------------|---------|
| News            | Short-term   | `_handling_news()`  | Processes and stores recent news in short-term memory |
| 10-Q Filings    | Mid-term     | `_handling_filings()` | Processes quarterly filings in mid-term memory |
| 10-K Filings    | Long-term    | `_handling_filings()` | Processes annual filings in long-term memory |
| Reflections     | Reflection   | `_reflect()`        | Generates and stores agent's reflections on market information |

Sources: [puppy/agent.py:167-183](), [puppy/agent.py:431-458]()

## Action Generation

The agent generates trading actions differently depending on the run mode:

```mermaid
graph TD
    A["LLMAgent.step()"] --> B{"Run Mode?"}
    
    B -->|Train| C["_construct_train_actions()"]
    B -->|Test| D["__process_test_action()"]
    
    C --> E["Determine Direction from Historical Record"]
    D --> F["Extract Decision from Reflection Result"]
    
    F -->|"buy"| G["direction = 1"]
    F -->|"hold"| H["direction = 0"]
    F -->|"sell"| I["direction = -1"]
    
    E --> J["_portfolio_step()"]
    G --> J
    H --> J
    I --> J
    
    J --> K["Portfolio.record_action()"]
    J --> L["Portfolio.update_portfolio_series()"]
```

Sources: [puppy/agent.py:460-462](), [puppy/agent.py:529-543](), [puppy/agent.py:464-466]()

## Memory Access Counter Update

A key feature of the agent is the ability to update memory access counters based on action performance:

```mermaid
flowchart TD
    A["_update_access_counter()"] --> B["Portfolio.get_feedback_response()"]
    B --> C{"Feedback != 0?"}
    
    C -->|No| D["Exit"]
    C -->|Yes| E["Get reflection result for date"]
    
    E --> F["__update_short_memory_access_counter()"]
    E --> G["__update_mid_memory_access_counter()"]
    E --> H["__update_long_memory_access_counter()"]
    E --> I["__update_reflection_memory_access_counter()"]
    
    F --> J["Extract Memory IDs"]
    G --> J
    H --> J
    I --> J
    
    J --> K["BrainDB.update_access_count_with_feed_back()"]
```

Sources: [puppy/agent.py:545-563](), [puppy/agent.py:516-527]()

## Checkpoint System

The LLMAgent includes functionality for saving and loading its state:

```mermaid
graph TD
    A["LLMAgent.save_checkpoint()"] --> B["Create Directories"]
    B --> C["Save State Dictionary"]
    C --> D["Save Portfolio"]
    C --> E["Save Reflection Results"]
    C --> F["Save Access Counter"]
    B --> G["brain.save_checkpoint()"]
    
    H["LLMAgent.load_checkpoint()"] --> I["Load State Dictionary"]
    I --> J["Load Brain"]
    J --> K["Create New LLMAgent"]
    K --> L["Restore Portfolio"]
    K --> M["Restore Reflection Results"]
    K --> N["Restore Access Counter"]
```

Sources: [puppy/agent.py:612-657]()

## TextTruncator for Token Management

The agent uses a TextTruncator utility to manage token limits for different memory layers:

```mermaid
classDiagram
    class TextTruncator {
        +tokenizer: AutoTokenizer
        +_tokenize_cnt_texts(input_text)
        +process_list_of_texts(list_of_texts, max_total_tokens)
        +truncate_text(input_text, max_tokens)
    }
    
    class LLMAgent {
        +truncator: TextTruncator
        +max_token_short: int
        +max_token_mid: int
        +max_token_long: int
        +max_token_reflection: int
    }
    
    LLMAgent --> TextTruncator: uses
```

Sources: [puppy/agent.py:17-73](), [puppy/agent.py:133-146](), [puppy/agent.py:193-293]()

## Interaction with the Reflection Module

The agent interacts extensively with the reflection module to generate trading decisions:

```mermaid
sequenceDiagram
    participant LA as "LLMAgent"
    participant TR as "trading_reflection()"
    participant RF as "Reflection Factories"
    participant FMT as "Memory Formatters"
    participant GD as "guardrails.Guard"
    
    LA->>LA: __query_info_for_reflection()
    LA->>TR: trading_reflection(...)
    
    TR->>FMT: _format_memories()
    
    alt Train Mode
        TR->>RF: _train_response_model_invest_info()
        RF->>RF: _train_reflection_factory()
    else Test Mode
        TR->>RF: _test_response_model_invest_info()
        RF->>RF: _test_reflection_factory()
    end
    
    TR->>GD: Guard.from_pydantic()
    TR->>GD: guard(endpoint_func, prompt_params)
    GD-->>TR: validated_outcomes
    
    TR->>TR: _delete_placeholder_info()
    TR-->>LA: reflection_result
    
    LA->>LA: Brain.add_memory_reflection()
```

Sources: [puppy/agent.py:351-429](), [puppy/reflection.py:354-455]()

## Agent Configuration

The LLMAgent is highly configurable and can be created from a configuration dictionary:

| Configuration Parameter | Description | Located In |
|------------------------|-------------|------------|
| agent_name | Name of the agent | config["general"]["agent_name"] |
| trading_symbol | Stock symbol being traded | config["general"]["trading_symbol"] |
| character_string | Character description for the agent | config["general"]["character_string"] |
| top_k | Number of memories to retrieve | config["general"]["top_k"] |
| look_back_window_size | Window size for momentum calculation | config["general"]["look_back_window_size"] |
| chat_config | Configuration for the LLM chat interface | config["chat"] |
| brain_db_config | Configuration for the memory system | Various in config |

Sources: [puppy/agent.py:155-165]()

## Summary

The Agent System, implemented through the LLMAgent class, is the decision-making core of the FinMem-LLM-StockTrading system. It processes market information, utilizes the hierarchical memory system to inform decisions, and manages a portfolio based on those decisions. The system operates in two modes—train and test—with different decision-making processes for each. The agent's ability to reflect on past decisions and update memory access counts based on performance is a key feature that enables continuous learning and adaptation.

---

# Page: Trading Reflection

# Trading Reflection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/reflection.py](puppy/reflection.py)

</details>



This page documents the Trading Reflection system, a key process in the FinMem-LLM-StockTrading agent that enables informed trading decisions by analyzing market information through the lens of layered memories. Trading Reflection serves as the central decision-making mechanism where the agent processes current market data alongside relevant memories to produce trading actions.

For information on the general Agent system, see [Agent System](#3). For details on how the agent executes the step process after reflection, see [Agent Step Process](#3.2).

## Overview

Trading Reflection is the process where the LLMAgent analyzes current market information, retrieved memories, and (in training mode) future price movements to make or learn from trading decisions. This component bridges the Memory System with the Decision-Making system, allowing the agent to leverage its hierarchical memory when determining trading actions.

```mermaid
graph TD
    subgraph "Trading Reflection Process"
        A["Market Information"] --> B["Memory Query"]
        B --> C["Memory Integration"]
        C --> D["LLM Reflection"]
        D --> E["Action Decision/Learning"]
    end

    subgraph "Market Information"
        A1["Current Date"] 
        A2["Stock Symbol"]
        A3["Price Data"]
        A4["Optional: Momentum"]
        A5["Optional: Future Record (Train mode only)"]
    end
    
    subgraph "Memory System"
        B1["Short-term Memory"]
        B2["Mid-term Memory"]
        B3["Long-term Memory"]
        B4["Reflection Memory"]
    end
    
    subgraph "Output"
        E1["Train Mode: Memory IDs + Summary"]
        E2["Test Mode: Buy/Sell/Hold Decision + Memory IDs + Summary"]
    end
    
    A1 --> A
    A2 --> A
    A3 --> A
    A4 --> A
    A5 --> A
    
    B1 --> B
    B2 --> B
    B3 --> B
    B4 --> B
    
    E --> E1
    E --> E2
```

Sources: [puppy/reflection.py:354-456]()

## Trading Reflection Modes

The Trading Reflection system operates in two distinct modes: Train and Test, each with different purposes and behaviors.

### Train Mode

In Train mode, the system has access to future price data, allowing it to learn from historical outcomes. The agent reflects on how it should have made decisions given what happened in the future.

Key characteristics of Train mode:
- Receives future price record to inform learning
- Focuses on identifying which memories were most relevant
- Generates a summary of the reasoning behind the ideal trading decision
- Doesn't explicitly output a buy/sell/hold decision as this is implied by the future data

### Test Mode

In Test mode, the system makes actual trading decisions without access to future information, mimicking real-world trading conditions.

Key characteristics of Test mode:
- No access to future price data
- Explicitly generates a buy/sell/hold decision
- Identifies relevant memories that influenced the decision
- Provides reasoning summary for transparency

```mermaid
graph TD
    subgraph "trading_reflection Function"
        A["Input Gathering"] --> B{"Run Mode?"}
        B -->|"Train"| C["_train_response_model_invest_info"]
        B -->|"Test"| D["_test_response_model_invest_info"]
        C --> E["Create Guard with train_prompt"]
        D --> F["Create Guard with test_prompt"]
        E --> G["Call LLM and Validate Response"]
        F --> G
        G --> H["Return Validated Decision"]
    end

    A1["cur_date"] --> A
    A2["endpoint_func"] --> A
    A3["symbol"] --> A
    A4["run_mode"] --> A
    A5["memories (short/mid/long/reflection)"] --> A
    A6["momentum (Test mode)"] --> A
    A7["future_record (Train mode)"] --> A
```

Sources: [puppy/reflection.py:354-422]()

## Memory Integration

The Trading Reflection process integrates memories from all four layers of the memory system. These memories provide context and historical information to inform the current trading decision.

### Memory Formatting

Before being presented to the LLM, memories go through a formatting process that:
1. Handles empty memory scenarios by adding placeholder information
2. Ensures each memory layer has at least two entries (duplicating if needed for Guardrails compatibility)
3. Associates each memory with its unique ID for reference

```mermaid
sequenceDiagram
    participant TR as "trading_reflection"
    participant FM as "_format_memories"
    participant RM as "Response Model Factory"
    participant DP as "Delete Placeholder"
    
    TR->>FM: Pass raw memories from memory layers
    FM->>FM: Format memories with IDs
    FM->>FM: Handle empty memories with placeholders
    FM->>FM: Ensure at least 2 entries per layer
    FM->>TR: Return formatted memories
    TR->>RM: Create response model with memory IDs
    TR->>TR: Prepare investment info text
    TR->>TR: Call LLM with guard validation
    TR->>DP: Remove placeholder memories
    DP->>TR: Return final decision
```

Sources: [puppy/reflection.py:141-199](), [puppy/reflection.py:202-224]()

### Memory Presentation

Memories are presented to the LLM in a structured format:
- Each memory layer is clearly labeled (short-term, mid-term, long-term, reflection)
- Each memory is prefixed with its unique ID for reference
- Additional context like momentum indicators may be included
- In Train mode, future price information is provided

This structure helps the LLM understand the context and importance of each piece of information.

## Response Validation with Guardrails

Trading Reflection uses Guardrails, a validation library, to ensure that the LLM's responses follow a specific structure. This enforces consistent output formats and allows the system to reliably extract the needed information.

### Response Models

Different response models are used for Train and Test modes:

#### Train Mode Response Model
- `reflection_memory_index`: List of reflection memory IDs referenced
- `long_memory_index`: List of long-term memory IDs referenced
- `middle_memory_index`: List of mid-term memory IDs referenced
- `short_memory_index`: List of short-term memory IDs referenced
- `summary_reason`: Reasoning behind the ideal trading decision

#### Test Mode Response Model
- `investment_decision`: Explicit "buy", "sell", or "hold" decision
- `summary_reason`: Reasoning behind the trading decision
- `short_memory_index`: List of short-term memory IDs referenced
- `middle_memory_index`: List of mid-term memory IDs referenced
- `long_memory_index`: List of long-term memory IDs referenced
- `reflection_memory_index`: List of reflection memory IDs referenced

```mermaid
classDiagram
    class trading_reflection {
        +cur_date: date
        +endpoint_func: Callable
        +symbol: str
        +run_mode: RunMode
        +logger: Logger
        +momentum: int(optional)
        +future_record: Dict(optional)
        +memories: List[str](optional)
        +memory_ids: List[int](optional)
        +Dict process()
    }
    
    class TrainResponseModel {
        +reflection_memory_index: List[ReflectionMem]
        +long_memory_index: List[LongMem]
        +middle_memory_index: List[MidMem]
        +short_memory_index: List[ShortMem]
        +summary_reason: str
    }
    
    class TestResponseModel {
        +investment_decision: str["buy"|"sell"|"hold"]
        +summary_reason: str
        +short_memory_index: List[ShortMem]
        +middle_memory_index: List[MidMem]
        +long_memory_index: List[LongMem]
        +reflection_memory_index: List[ReflectionMem]
    }
    
    class MemoryModel {
        +memory_index: int
    }
    
    trading_reflection ..> TrainResponseModel: uses in Train mode
    trading_reflection ..> TestResponseModel: uses in Test mode
    TrainResponseModel *-- MemoryModel
    TestResponseModel *-- MemoryModel
```

Sources: [puppy/reflection.py:31-138]()

## Error Handling

The Trading Reflection system includes error handling mechanisms to ensure robustness:

1. **Validation Failures**: If Guardrails validation fails, the system returns a default response:
   - In Train mode: Empty memory indices with the error message as summary
   - In Test mode: "hold" decision with empty memory indices and error message

2. **Context Length Errors**: Special handling for cases where the input exceeds the LLM's context window

3. **General Exceptions**: Catches and logs other exceptions, returning empty output with placeholder removal

This error handling ensures that the trading system can continue to operate even when reflection encounters issues.

| Error Type | Train Mode Response | Test Mode Response |
|------------|---------------------|-------------------|
| Validation Failure | `{"summary_reason": error_message, "memory_indices": null}` | `{"investment_decision": "hold", "summary_reason": error_message, "memory_indices": null}` |
| Context Length Error | Propagate error upward | Propagate error upward |
| Other Exceptions | Empty dictionary after placeholder removal | Empty dictionary after placeholder removal |

Sources: [puppy/reflection.py:428-455]()

## Integration with LLM

The Trading Reflection system connects to an LLM through an `endpoint_func` callable parameter. This function is responsible for sending the constructed prompt to the LLM and retrieving its response.

The LLM receives:
- Formatted investment information including current date and symbol
- Relevant memories from each layer with their IDs
- In Train mode: Future price movement information
- In Test mode: Momentum indicator information

The LLM is expected to:
1. Analyze the provided information
2. Identify which memories are most relevant
3. Generate a trading decision (in Test mode)
4. Provide reasoning for the decision
5. Return the response in a structured format validated by Guardrails

This integration allows the Trading Reflection system to leverage the reasoning capabilities of an LLM while maintaining a structured approach to trading decisions.

Sources: [puppy/reflection.py:354-456]()

---

# Page: Agent Step Process

# Agent Step Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/agent.py](puppy/agent.py)

</details>



This document describes the detailed step-by-step process that the `LLMAgent` follows when processing market information and making trading decisions. The agent step process is a critical component of the FinMem system that ties together market data processing, memory management, reflection, and decision-making. For information about the overall agent system, see [Agent System](#3).

## Overview

The agent step process is implemented in the `step()` method of the `LLMAgent` class, which gets called for each trading day. This method orchestrates the entire decision-making process, from ingesting market data to outputting trading actions.

```mermaid
flowchart TD
    subgraph "Agent Step Process"
        A["Receive Market Information"] --> B["Process Filings"]
        B --> C["Process News"]
        C --> D["Update Portfolio with Price"]
        D --> E["Perform Reflection"]
        E --> F["Construct Trading Actions"]
        F --> G["Update Portfolio with Actions"] 
        G --> H["Update Memory Access Counter"]
        H --> I["Update BrainDB Memory"]
    end
```

Sources: [puppy/agent.py:565-610]()

## Input Data

The agent step process takes two primary inputs:

1. `market_info`: A tuple containing market information for the current trading day
2. `run_mode`: Indicates whether the agent is running in training or testing mode

The `market_info` tuple is unpacked into the following components:

```
cur_date = market_info[0]     # Current trading date
cur_price = market_info[1]    # Current stock price
cur_filing_k = market_info[2] # 10-K filing (if available)
cur_filing_q = market_info[3] # 10-Q filing (if available)
cur_news = market_info[4]     # News articles for the day
cur_record = market_info[5]   # Future price movement (training mode only)
```

Sources: [puppy/agent.py:573-579]()

## Detailed Step Process

### 1. Processing Filings

The agent processes SEC filings (10-K and 10-Q) by storing them in appropriate memory layers:

```mermaid
flowchart TD
    A["_handling_filings()"] --> B{"Filing Available?"}
    B -->|"10-Q Filing"| C["Add to Mid-term Memory"]
    B -->|"10-K Filing"| D["Add to Long-term Memory"]
    C --> E["brain.add_memory_mid()"]
    D --> F["brain.add_memory_long()"]
```

- 10-Q quarterly filings are stored in mid-term memory
- 10-K annual filings are stored in long-term memory

Sources: [puppy/agent.py:167-177](), [puppy/agent.py:580-583]()

### 2. Processing News

News articles are processed and stored in short-term memory:

```mermaid
flowchart TD
    A["_handling_news()"] --> B{"News Available?"}
    B -->|"Yes"| C["Add to Short-term Memory"]
    C --> D["brain.add_memory_short()"]
```

Sources: [puppy/agent.py:179-183](), [puppy/agent.py:584-585]()

### 3. Updating Market Information

The agent updates its portfolio with the current market price:

```
portfolio.update_market_info(new_market_price_info=cur_price, cur_date=cur_date)
```

Sources: [puppy/agent.py:586-590]()

### 4. Reflection Process

The reflection process is the core of the agent's decision-making. It involves:

```mermaid
flowchart TD
    A["_reflect()"] --> B["Query Memory"]
    B --> C["__query_info_for_reflection()"]
    C --> D["Query Short-term Memory"]
    C --> E["Query Mid-term Memory"]
    C --> F["Query Long-term Memory"]
    C --> G["Query Reflection Memory"]
    
    D --> H["trading_reflection()"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Generate Trading Decision"]
    I --> J["Add to Reflection Memory"]
```

The reflection process differs slightly between train and test modes:

- In train mode, it uses future price movement (`cur_record`) for training
- In test mode, it makes predictions without knowledge of future movements

Sources: [puppy/agent.py:431-458](), [puppy/agent.py:351-429](), [puppy/agent.py:591-595]()

### 5. Constructing Actions

Based on the reflection, the agent constructs trading actions:

```mermaid
flowchart TD
    A{"Run Mode"} -->|"Train"| B["_construct_train_actions()"]
    A -->|"Test"| C["__process_test_action()"]
    
    B --> D["Create Action Based on Future Record"]
    C --> E["Create Action Based on Reflection Result"]
    
    D --> F["Trading Action Dict"]
    E --> F
```

In train mode, actions are constructed based on the future record:
- If `cur_record > 0`, action direction is 1 (buy)
- If `cur_record < 0`, action direction is -1 (sell)

In test mode, actions are based on the reflection result:
- If decision is "buy", direction is 1
- If decision is "hold" or reflection failed, direction is 0
- If decision is "sell", direction is -1

Sources: [puppy/agent.py:460-462](), [puppy/agent.py:529-543](), [puppy/agent.py:596-604]()

### 6. Portfolio Update

The agent updates its portfolio with the constructed action:

```
_portfolio_step(cur_action)
```

This involves:
1. Recording the action
2. Updating the portfolio series

Sources: [puppy/agent.py:464-467](), [puppy/agent.py:605-606]()

### 7. Updating Memory Access Counter

The agent updates memory access counters based on feedback from the portfolio:

```mermaid
flowchart TD
    A["_update_access_counter()"] --> B{"Feedback Available?"}
    B -->|"Yes"| C{"Feedback ≠ 0?"}
    C -->|"Yes"| D["Update Short Memory Counter"]
    D --> E["Update Mid Memory Counter"]
    E --> F["Update Long Memory Counter"]
    F --> G["Update Reflection Memory Counter"]
```

This step is crucial for the memory system as it adjusts memory importance based on trading performance.

Sources: [puppy/agent.py:468-563](), [puppy/agent.py:607-608]()

### 8. BrainDB Step

Finally, the agent triggers a step in the BrainDB memory system:

```
brain.step()
```

This updates the memory system, including applying decay to memory scores and potentially moving memories between layers.

Sources: [puppy/agent.py:609-610]()

## Train vs. Test Mode Differences

The agent step process differs between train and test modes in several key ways:

| Aspect | Train Mode | Test Mode |
|--------|------------|-----------|
| Market Info | Includes future price movement (`cur_record`) | No future information |
| Action Construction | Based on future record | Based on reflection result |
| Reflection | Uses future record for training | Makes prediction without future information |
| Logging | Logs reflection summary | Logs trading decision and investment reason |

Sources: [puppy/agent.py:571-604]()

## Memory Query in Reflection

During the reflection process, the agent queries memories from all four memory layers:

```mermaid
sequenceDiagram
    participant A as "Agent._reflect()"
    participant Q as "__query_info_for_reflection()"
    participant B as "BrainDB"
    participant T as "trading_reflection()"
    
    A->>Q: query relevant memories
    Q->>B: query_short()
    B-->>Q: short-term memories
    Q->>B: query_mid()
    B-->>Q: mid-term memories
    Q->>B: query_long()
    B-->>Q: long-term memories
    Q->>B: query_reflection()
    B-->>Q: reflection memories
    Q-->>A: all queried memories
    
    A->>T: send memories & parameters
    T-->>A: reflection result
```

For models like TGI with token limitations, the agent truncates the queried memories to fit within token limits.

Sources: [puppy/agent.py:185-350]()

## Memory Update Process

The agent updates memory importance based on trading performance:

```mermaid
flowchart TD
    A["portfolio.get_feedback_response()"] --> B{"Feedback ≠ 0?"}
    B -->|"Yes"| C["Get Memory IDs Used in Decision"]
    C --> D["Update Memory Access Counters"]
    D --> E["brain.update_access_count_with_feed_back()"]
```

This creates a reinforcement mechanism where memories that contribute to successful trading decisions receive higher importance scores.

Sources: [puppy/agent.py:545-563](), [puppy/agent.py:516-527]()

## Integration with LLM for Decision Making

The agent uses a language model for reflection and decision-making through the `trading_reflection` function:

```mermaid
flowchart LR
    A["trading_reflection()"] --> B["guardrail_endpoint()"]
    B --> C["ChatOpenAICompatible"]
    C --> D["LLM Model API"]
    D --> E["Parse Response"]
    E --> F["Return Decision & Reflection"]
```

The LLM takes the queried memories as input and generates a structured response containing the trading decision and reasoning.

Sources: [puppy/agent.py:374-389](), [puppy/agent.py:404-419]()

## State Management

After completing a step, the agent's state is updated in various ways:

1. New memories are added to the memory system
2. Portfolio is updated with new positions and values
3. Reflection results are stored for future reference
4. Memory access counters are updated based on feedback
5. Memory importance scores are adjusted

This state can be saved and loaded using the checkpoint system.

Sources: [puppy/agent.py:612-657]()

## Complete Agent Step Process Diagram

```mermaid
flowchart TD
    subgraph "Agent.step()"
        Start["Receive market_info & run_mode"] --> ParseInfo["Parse market information"]
        ParseInfo --> HandleFilings["_handling_filings()"]
        HandleFilings --> HandleNews["_handling_news()"]
        HandleNews --> UpdatePortfolio["portfolio.update_market_info()"]
        UpdatePortfolio --> Reflect["_reflect()"]
        
        Reflect --> Query["__query_info_for_reflection()"]
        Query --> ShortMem["brain.query_short()"]
        Query --> MidMem["brain.query_mid()"]
        Query --> LongMem["brain.query_long()"]
        Query --> ReflectionMem["brain.query_reflection()"]
        
        ShortMem --> TradingReflection["trading_reflection()"]
        MidMem --> TradingReflection
        LongMem --> TradingReflection
        ReflectionMem --> TradingReflection
        
        TradingReflection --> AddReflection["brain.add_memory_reflection()"]
        
        Reflect --> ConstructAction{"Run Mode?"}
        ConstructAction -->|"Train"| TrainAction["_construct_train_actions()"]
        ConstructAction -->|"Test"| TestAction["__process_test_action()"]
        
        TrainAction --> UpdatePortfolioWithAction["_portfolio_step()"]
        TestAction --> UpdatePortfolioWithAction
        
        UpdatePortfolioWithAction --> UpdateAccessCounter["_update_access_counter()"]
        UpdateAccessCounter --> BrainStep["brain.step()"]
        BrainStep --> End["End step process"]
    end
```

Sources: [puppy/agent.py:565-610]()

---

# Page: Market Environment

# Market Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/environment.py](puppy/environment.py)

</details>



The Market Environment component simulates a financial market by providing sequential market data to the LLM trading agent. It manages time progression, stock prices, SEC filings, and news content throughout a trading simulation. This document explains the data structures, initialization process, simulation workflow, and checkpointing capabilities of the `MarketEnvironment` class.

For information about how the agent processes this market data to make trading decisions, see [Agent System](#3).

## Data Structures

The `MarketEnvironment` class defined in [puppy/environment.py:29-131]() manages market data using several key data structures:

```python
market_info_type = Tuple[
    date,  # cur date
    float,  # cur price
    Union[str, None],  # cur filing_k
    Union[str, None],  # cur filing_q
    List[str],  # cur news
    float,  # cur record
    bool,  # termination flag
]
```

### Market Environment Class Diagram

```mermaid
classDiagram
    class market_info_type {
        +date cur_date
        +float cur_price
        +Union[str, None] cur_filing_k
        +Union[str, None] cur_filing_q
        +List[str] cur_news
        +float cur_record
        +bool termination_flag
    }
    
    class OneDateRecord {
        +Dict[str, float] price
        +Dict[str, str] filing_k
        +Dict[str, str] filing_q
        +Dict[str, List[str]] news
    }
    
    class MarketEnvironment {
        +Dict[date, Dict] env_data
        +List[date] date_series
        +List[date] date_series_keep
        +date cur_date
        +date start_date
        +date end_date
        +str symbol
        +int simulation_length
        +reset()
        +step() market_info_type
        +save_checkpoint(path, force)
        +load_checkpoint(path)
    }
    
    MarketEnvironment o-- OneDateRecord : "contains"
    MarketEnvironment -- market_info_type : "returns"
```

The key data structures are:
- `env_data`: Dictionary with dates as keys and market data as values
- `date_series`: Ordered list of dates for the simulation
- `date_series_keep`: Backup copy of date_series for reset operations
- `market_info_type`: Tuple structure returned by the `step()` method

Sources: [puppy/environment.py:9-17](), [puppy/environment.py:22-26](), [puppy/environment.py:29-59]()

## Initialization

The `MarketEnvironment` is initialized with these parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| env_data_pkl | Dict[date, Dict[str, Any]] | Dictionary mapping dates to market data records |
| start_date | date | Starting date for the simulation |
| end_date | date | Ending date for the simulation |
| symbol | str | Stock symbol to track (e.g., "TSLA") |

During initialization, the class:
1. Validates the data structure using Pydantic's `OneDateRecord` model
2. Extracts and sorts the dates for the simulation period
3. Makes a backup copy of the date series for reset operations
4. Initializes the simulation state

```mermaid
sequenceDiagram
    participant Client
    participant ME as "MarketEnvironment"
    
    Client->>ME: "__init__(env_data_pkl, start_date, end_date, symbol)"
    ME->>ME: "Validate date type"
    ME->>ME: "Validate with OneDateRecord"
    ME->>ME: "Extract date series"
    ME->>ME: "Store parameters"
    ME->>Client: "Initialized environment"
```

Sources: [puppy/environment.py:30-59]()

## Market Data Flow

```mermaid
flowchart TD
    A["Market Data Sources"] --> B["env_data_pkl Dictionary"]
    B --> C["MarketEnvironment"]
    C --> D["date_series"]
    D --> E["step() Method"]
    E --> F["market_info_type Tuple"]
    F --> G["LLMAgent"]
```

Sources: [puppy/environment.py:70-110]()

## Simulation Process

The `MarketEnvironment` provides two primary methods for simulation control:

### 1. `reset()`
Resets the environment to its initial state by restoring the original date series.

### 2. `step()`
Advances the simulation by one date and returns market information for that date. This is the core function that drives the simulation forward.

```mermaid
flowchart TD
    A["step()"] --> B["Pop next date from date_series"]
    B --> C{"Date available?"}
    C -->|"No"| D["Return terminated signal"]
    C -->|"Yes"| E["Get current price, filings, news"]
    E --> F["Calculate future price difference"]
    F --> G["Handle None filings case"]
    G --> H["Return market_info tuple"]
```

The `step()` method returns a market_info_type tuple containing:
- Current date
- Current price
- Current 10-K filing (or None)
- Current 10-Q filing (or None)
- Current news items
- Future performance record (price difference to next day)
- Termination flag (False, or True when simulation ends)

Sources: [puppy/environment.py:61-68](), [puppy/environment.py:70-110]()

## Checkpointing System

The `MarketEnvironment` supports saving and loading simulation states, which allows simulations to be paused and resumed later:

```mermaid
sequenceDiagram
    participant Client
    participant ME as "MarketEnvironment"
    participant FS as "FileSystem"
    
    %% Save checkpoint
    Client->>ME: "save_checkpoint(path, force)"
    ME->>FS: "Create directory"
    ME->>FS: "Serialize to pickle file"
    
    %% Load checkpoint
    Client->>ME: "load_checkpoint(path)"
    ME->>FS: "Load from pickle file"
    ME->>ME: "Update simulation_length"
    ME->>Client: "Return restored environment"
```

The `save_checkpoint` method:
- Creates a directory for checkpoint files
- Serializes the environment state using pickle
- Can force overwrite existing checkpoints with the `force` parameter

The `load_checkpoint` method:
- Deserializes the environment state from a pickle file
- Updates the simulation_length based on the remaining dates
- Returns the restored environment

Sources: [puppy/environment.py:112-131]()

## Integration with Trading System

The `MarketEnvironment` integrates with the `LLMAgent` in a step-by-step simulation process:

```mermaid
sequenceDiagram
    participant Sim as "Simulation"
    participant Env as "MarketEnvironment"
    participant Agent as "LLMAgent"
    
    Sim->>Env: "Initialize with market data"
    Sim->>Agent: "Initialize with configuration"
    
    loop "For each trading day"
        Sim->>Env: "step()"
        Env-->>Sim: "market_info"
        Sim->>Agent: "step(market_info)"
        Agent->>Agent: "Process market data"
        Agent->>Agent: "Make trading decision"
    end
    
    Env-->>Sim: "Termination signal"
```

This workflow enables:
1. Day-by-day advancement through market data
2. Sequential processing of market events
3. Provision of future price information in training mode
4. Proper termination when the simulation period ends

Sources: [puppy/environment.py:70-110]()

## Data Validation

The `MarketEnvironment` uses Pydantic's `OneDateRecord` model to validate market data structure, ensuring:

1. Price data is a dictionary mapping symbols to float values
2. Filing data (10-K and 10-Q) maps symbols to string content
3. News data maps symbols to lists of news items

This validation prevents runtime errors from improperly formatted data.

Sources: [puppy/environment.py:22-26](), [puppy/environment.py:37-44]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.env](.env)
- [data-pipeline/01_SEC_API_10k10q_download.py](data-pipeline/01_SEC_API_10k10q_download.py)

</details>



The FinMem-LLM-StockTrading data pipeline is responsible for acquiring, processing, and preparing financial data for use by the trading agent. This document explains the components and workflow of the data pipeline, focusing on how SEC filings and market data are processed to create structured inputs for the LLMAgent.

For information on how the agent uses this data to make trading decisions, see [Agent System](#3).

## Overview of the Data Pipeline

The data pipeline in FinMem consists of two primary components:
1. SEC Filings Collection and Processing
2. Market Data Integration

These components work together to provide the necessary financial information to the trading agent, enabling it to make informed decisions based on both quantitative market data and qualitative information from company filings.

```mermaid
flowchart TD
    subgraph "Data Pipeline Architecture"
        A["SEC API"] --> B["SEC_API_10k10q_download.py"]
        B --> C["get_index()"]
        C --> D["request_content()"]
        D --> E["Data Cleaning"]
        E --> F["Parquet Files"]
        
        G["Market Data Sources"] --> H["Market Environment"]
        F --> H
        
        H --> I["Date-indexed Financial Data"]
        I --> J["LLMAgent Input"]
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:1-321]()

## SEC Filings Collection

The SEC filings collection process starts with the `01_SEC_API_10k10q_download.py` script, which interacts with the SEC API to download and process financial filings. The script focuses on retrieving specific sections from 10-K (annual) and 10-Q (quarterly) reports that contain financial discussion and analysis.

### SEC API Integration

The system uses two main API endpoints:
- Index endpoint for querying filing metadata
- Extractor endpoint for retrieving specific sections from filings

```mermaid
sequenceDiagram
    participant Client as "FinMem System"
    participant API as "SEC API"
    participant DB as "Local Storage"
    
    Client->>API: Query for filing metadata (get_index)
    API->>Client: Return filing URLs and metadata
    
    loop For each filing URL
        Client->>API: Extract specific sections (request_content)
        API->>Client: Return section content
        Client->>Client: Clean text data
    end
    
    Client->>DB: Store as Parquet file
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:127-194](), [data-pipeline/01_SEC_API_10k10q_download.py:212-238]()

### Filing Types and Section Extraction

The system focuses on specific sections of SEC filings that contain the most relevant information for financial analysis:

| Filing Type | Target Sections | Description |
|------------|----------------|-------------|
| 10-K | Item 7 | Management's Discussion and Analysis of Financial Condition and Results of Operations |
| 10-Q | Part 1 Item 2 | Management's Discussion and Analysis of Financial Condition and Results of Operations |

The system is also configured to potentially extract sections from 8-K filings (current reports), but this functionality is commented out in the current implementation.

```mermaid
flowchart TD
    subgraph "SEC Filing Section Extraction"
        A["SEC Filings"] --> B{"Filing Type"}
        B -->|"10-K"| C["Extract Item 7 (Management Discussion)"]
        B -->|"10-Q"| D["Extract Part 1 Item 2 (Management Discussion)"]
        B -->|"8-K (Commented Out)"| E["Various Items (Current Reports)"]
        
        C --> F["Text Cleaning"]
        D --> F
        E --> F
        
        F --> G["Structured Data (Parquet)"]
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:7-76]()

## Processing Pipeline Flow

The data processing pipeline follows these key steps:

1. **Index Retrieval**: For each specified ticker symbol, the system queries the SEC API to get metadata about available filings
2. **Content Extraction**: For each filing, specific sections are extracted via the SEC API's extractor endpoint
3. **Text Cleaning**: The extracted text is cleaned and normalized
4. **Data Storage**: The processed data is stored as a Parquet file for efficient access

### Code Implementation Details

The pipeline is implemented with several key functions:

```mermaid
classDiagram
    class get_index_single {
        +str symbol
        +str type
        -httpx.Client client
        +pl.DataFrame returns
    }
    
    class get_index {
        +List[str] symbols
        +str type
        -ThreadPoolExecutor executor
        +pl.DataFrame returns
    }
    
    class request_content_single {
        +str section
        +str file_url
        -httpx.Client client
        +str returns
    }
    
    class request_content {
        +List[str] filings
        +List[str] sections
        -ThreadPoolExecutor executor
        +List[str] returns
    }
    
    get_index --> get_index_single : calls
    request_content --> request_content_single : calls
```

These functions work together to:
1. `get_index`: Retrieve index data for multiple company symbols
2. `get_index_single`: Process a single company's filings
3. `request_content`: Extract specific sections from multiple filings
4. `request_content_single`: Process a single filing section

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:127-194](), [data-pipeline/01_SEC_API_10k10q_download.py:196-209](), [data-pipeline/01_SEC_API_10k10q_download.py:212-238](), [data-pipeline/01_SEC_API_10k10q_download.py:240-253]()

## Parallel Processing Design

The data pipeline uses ThreadPoolExecutor for parallel processing to improve download efficiency:

```mermaid
flowchart TD
    subgraph "Parallel Processing Architecture"
        A["Main Thread"] --> B["ThreadPoolExecutor"]
        B --> C["Worker Thread 1"]
        B --> D["Worker Thread 2"]
        B --> E["Worker Thread N"]
        
        C --> F["get_index_single / request_content_single"]
        D --> F
        E --> F
        
        F --> G["API Requests"]
        G --> H["Results Collection"]
        H --> I["DataFrame Construction"]
    end
```

The number of parallel workers is controlled by the `NUM_WORKERS` parameter, which is set to 1 in the current implementation but can be increased for better performance on systems with good network connectivity.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:196-209](), [data-pipeline/01_SEC_API_10k10q_download.py:240-253]()

## Data Cleaning

Text data extracted from SEC filings requires cleaning before it can be effectively used by the LLM agent. The system uses the `clean-text` library to:

1. Fix Unicode characters
2. Convert to ASCII
3. Convert to lowercase
4. Remove line breaks

```python
clean(
    text,
    fix_unicode=True,
    to_ascii=True,
    lower=True,
    no_line_breaks=True,
)
```

This cleaning process standardizes the text format, making it more suitable for language model processing.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:228-234]()

## Data Storage and Integration

The processed filing data is stored in Parquet format, which offers efficient storage and fast querying capabilities. The final output combines data from multiple filing types into a single dataset.

```mermaid
flowchart TD
    subgraph "Data Storage and Integration"
        A["10-K Data"] --> D["Concat"]
        B["10-Q Data"] --> D
        C["8-K Data (Commented Out)"] --> D
        
        D --> E["filing_data.parquet"]
        E --> F["MarketEnvironment"]
        F --> G["LLMAgent"]
    end
```

The output Parquet file contains the following columns:
- `document_url`: URL of the SEC filing
- `content`: Cleaned text content of the relevant section
- `ticker`: Company ticker symbol
- `cik`: SEC Central Index Key
- `utc_timestamp`: Filing timestamp in UTC
- `est_timestamp`: Filing timestamp in Eastern Time
- `type`: Filing type (10-K, 10-Q, 8-K)

This structured data is then used by the MarketEnvironment component to provide context for the trading agent's decisions.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:266-320]()

## Integration with Market Environment

The data pipeline's outputs are integrated with the Market Environment component, which provides a comprehensive view of the market at each time step. This includes:

1. Filing data from the data pipeline
2. Price data
3. News data
4. Other market indicators

Together, these data sources give the LLMAgent the information it needs to make informed trading decisions.

```mermaid
flowchart LR
    subgraph "Market Environment Integration"
        A["filing_data.parquet"] --> B["MarketEnvironment"]
        C["Price Data"] --> B
        D["News Data"] --> B
        E["Other Market Indicators"] --> B
        
        B --> F["Date-indexed Market Information"]
        F --> G["step(date)"]
        G --> H["market_info Dict"]
        H --> I["LLMAgent.step(market_info)"]
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:316-320]()

## Error Handling and Rate Limiting

The data pipeline includes mechanisms for handling API errors and rate limiting:

1. **Error Logging**: Failed requests are logged to a file
2. **Rate Limit Handling**: If a rate limit is encountered (HTTP 429), the system waits before retrying
3. **Exception Handling**: Different types of errors are handled appropriately

```mermaid
flowchart TD
    subgraph "Error Handling Flow"
        A["API Request"] --> B{"Status Code?"}
        B -->|"200 (Success)"| C["Process Response"]
        B -->|"429 (Rate Limit)"| D["Sleep/Wait"]
        B -->|"Other Error"| E["Log Error"]
        
        D --> F["Retry Request"]
        F --> B
        
        E --> G["Return None"]
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:150-161](), [data-pipeline/01_SEC_API_10k10q_download.py:220-227](), [data-pipeline/01_SEC_API_10k10q_download.py:235-237]()

## Configuration and Customization

The data pipeline can be customized through several configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `NUM_WORKERS` | Number of parallel worker threads | 1 |
| `SIZE` | Number of records to retrieve per API call | 50 |
| `START_DATE` | Start date for data retrieval | "2021-08-15" |
| `END_DATE` | End date for data retrieval | "2023-04-25" |
| `SLEEP_TIME` | Time to wait after hitting rate limit (seconds) | 10 |
| `TEN_K_ITEM_CODE` | Sections to extract from 10-K filings | ["7"] |
| `TEN_Q_ITEM_CODE` | Sections to extract from 10-Q filings | ["part1item2"] |

These parameters can be adjusted to modify the behavior of the data pipeline according to specific requirements.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:3-81]()

## Further Details

For more information on how the SEC filings API is used, see [SEC Filings API](#5.1).

For details on how the Market Environment integrates this data, see [Market Environment](#4).

---

# Page: SEC Filings API

# SEC Filings API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.env](.env)
- [data-pipeline/01_SEC_API_10k10q_download.py](data-pipeline/01_SEC_API_10k10q_download.py)

</details>



## Purpose and Scope

The SEC Filings API is a data pipeline component that downloads and processes Securities and Exchange Commission (SEC) filings for companies of interest. It focuses specifically on retrieving 10-K (annual reports) and 10-Q (quarterly reports) filings and extracting targeted sections from these documents to provide financial data for the FinMem trading system. This document covers the implementation details, workflow, and usage of the SEC filings downloader.

For information about how the downloaded filings are integrated into the Market Environment, see [Market Environment](#4).

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:1-321]()

## API Architecture

The SEC Filings API consists of a Python script that interfaces with SEC's API service to retrieve filing metadata and content. The system is designed to efficiently fetch, process, and store financial report data in a structured format.

### SEC API Diagram

```mermaid
flowchart TD
    A["SEC Filings API"] --> B["SEC API Endpoint"]
    A --> C["SEC Extractor Endpoint"]
    
    B --> D["Filing Indices"]
    C --> E["Filing Content"]
    
    D --> F["get_index()"]
    E --> G["request_content()"]
    
    F --> H["Index DataFrame"]
    G --> I["Cleaned Text Content"]
    
    H --> J["Parquet Storage"]
    I --> J
    
    subgraph "API Parameters"
        K["ENDPOINT_URL"]
        L["EXTRACTOR_URL"]
        M["SEC_KEY"]
    end
    
    K --> B
    L --> C
    M --> B
    M --> C
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:3-70]()

## Configuration Parameters

The SEC Filings API operates with several configurable parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `NUM_WORKERS` | Number of workers for parallel processing | 1 |
| `ENDPOINT_URL` | URL for SEC API to retrieve filing indices | https://api.sec-api.io?token={SEC_KEY} |
| `EXTRACTOR_URL` | URL for extracting specific sections | https://api.sec-api.io/extractor?url={url}&token={SEC_KEY}&item={item} |
| `SIZE` | Number of results per page | 50 |
| `SLEEP_TIME` | Wait time when rate limits are hit | 10 seconds |

Additionally, the API is configured with filing-specific item codes that determine which sections to extract:

- **10-K (Annual Reports)**: Item 7 (Management's Discussion and Analysis)
- **10-Q (Quarterly Reports)**: Part 1, Item 2 (Management's Discussion and Analysis)
- **8-K (Current Reports)**: Multiple items (commented out in current implementation)

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:3-81]()

## Workflow Process

The SEC Filings API follows a systematic workflow to retrieve and process filing data.

### Filing Retrieval Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as "SEC_API_10k10q_download.py"
    participant SEC as "SEC API"
    participant Storage as "Parquet File"
    
    User->>Script: Define tickers
    Script->>SEC: Request filing indices (10-K)
    SEC->>Script: Return 10-K filing metadata
    Script->>SEC: Request filing indices (10-Q)
    SEC->>Script: Return 10-Q filing metadata
    
    loop For each filing URL
        Script->>SEC: Request specific section content
        SEC->>Script: Return section text
        Script->>Script: Clean and process text
    end
    
    Script->>Script: Join content with metadata
    Script->>Storage: Save processed data
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:256-320]()

## Key Components

### 1. Index Retrieval

The index retrieval component fetches metadata about available filings for specific tickers:

- The `get_index_single()` function retrieves filing indices for a single ticker symbol
- The `get_index()` function orchestrates retrieval for multiple symbols
- Time conversion from UTC to EST is handled by `convert_utc_to_est()`

This component produces a DataFrame containing:
- Ticker symbol
- CIK (Central Index Key)
- Filing timestamp (UTC and EST)
- Document URL
- Filing type

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:119-208]()

### 2. Content Extraction

Once filing indices are obtained, the content extraction component retrieves the actual text from specific sections:

- The `request_content_single()` function extracts content for a specific section from a single filing
- The `request_content()` function manages extraction for multiple filings and sections
- Error handling and rate limiting are implemented to handle API restrictions

The text is cleaned using the `clean` function from the `cleantext` library, which:
- Fixes Unicode characters
- Converts to ASCII
- Lowercases the text
- Removes line breaks

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:212-253]()

### 3. Data Processing and Storage

The final component processes the retrieved data and stores it:

- Content is joined with metadata based on document URL
- Null values are dropped
- The combined data is saved to a Parquet file

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:266-319]()

## Data Structures

### Filing Data Structure

```mermaid
classDiagram
    class "FilingDataFrame" {
        ticker: string
        cik: string
        utc_timestamp: datetime
        est_timestamp: datetime
        document_url: string
        type: string(10-K, 10-Q)
        content: string
    }
```

This structure represents the final output of the SEC Filings API, containing both the metadata and content of the filings.

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:266-319]()

## Integration with FinMem System

The SEC Filings API is part of the Data Pipeline in the FinMem-LLM-StockTrading system. The financial filings data it retrieves is used by the Market Environment to provide context for the LLM Agent's decision-making process.

```mermaid
flowchart TD
    A["SEC Filings API"] --> B["filing_data.parquet"]
    B --> C["MarketEnvironment"]
    C --> D["market_info"]
    D --> E["LLMAgent"]
    
    subgraph "Data Pipeline"
        A
        B
    end
    
    subgraph "Core Components"
        C
        D
        E
    end
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:319]()

## API Usage

To use the SEC Filings API:

1. Set up environment variables:
   - `SEC_KEY`: API key for accessing the SEC API

2. Define the list of ticker symbols for which to retrieve filings:
   ```python
   unique_equities = ["TSLA", "AAPL", "MSFT"]  # Example tickers
   ```

3. Run the script to download and process the filings:
   ```bash
   python data-pipeline/01_SEC_API_10k10q_download.py
   ```

4. Access the processed data from the output Parquet file:
   ```
   data/03_primary/filing_data.parquet
   ```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:256-320](), [.env:1-3]()

## Error Handling and Resilience

The SEC Filings API implements several error handling mechanisms:

1. **Rate Limit Handling**: When hitting API rate limits (HTTP 429), the script waits for a specified time and retries
2. **Request Error Handling**: Other HTTP errors are logged and propagated
3. **Logging**: Failed requests are logged to a file (`filing_fails.log`)
4. **Null Handling**: Null values in the dataset are removed before saving

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:146-158](), [data-pipeline/01_SEC_API_10k10q_download.py:219-226](), [data-pipeline/01_SEC_API_10k10q_download.py:102-110]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.env](.env)
- [data-pipeline/01_SEC_API_10k10q_download.py](data-pipeline/01_SEC_API_10k10q_download.py)
- [puppy/chat.py](puppy/chat.py)

</details>



This document details the integration of Large Language Models (LLMs) within the FinMem trading system. It covers the unified interface for multiple LLM providers, authentication methods, request/response handling, and error management. For information about how the agent uses LLMs for decision-making, see [Agent System](#3).

## Overview

The FinMem system integrates with multiple LLM providers through a unified interface, enabling the trading agent to leverage different language models while maintaining consistent interaction patterns. The integration is primarily implemented through the `ChatOpenAICompatible` class, which provides a standardized way to communicate with various LLM APIs.

Sources: [puppy/chat.py:29-145]()

## LLM Integration Architecture

```mermaid
graph TD
    subgraph "FinMem System"
        A["LLMAgent"]
        B["BrainDB"]
    end
    
    subgraph "LLM Integration Layer"
        C["ChatOpenAICompatible"] 
    end
    
    subgraph "LLM Providers"
        D["OpenAI GPT Models"]
        E["Google Gemini Models"]
        F["TGI/Llama Models"]
    end
    
    A -->|"trading_reflection()"| C
    C -->|"guardrail_endpoint()"| D
    C -->|"guardrail_endpoint()"| E
    C -->|"guardrail_endpoint()"| F
    
    D -->|"JSON response"| C
    E -->|"JSON response"| C
    F -->|"JSON response"| C
    
    C -->|"parse_response()"| A
```

Sources: [puppy/chat.py:29-145]()

## ChatOpenAICompatible Class

The `ChatOpenAICompatible` class provides a unified interface for interacting with different LLM providers. It abstracts away the differences in API specifications, authentication methods, and response formats, allowing the agent system to work with any of the supported models without changing the core logic.

### Class Structure

```mermaid
classDiagram
    class ChatOpenAICompatible {
        +str end_point
        +str model
        +str system_message
        +dict headers
        +dict other_parameters
        +__init__(end_point, model, system_message, other_parameters)
        +parse_response(response) str
        +guardrail_endpoint() Callable
    }
    
    class LongerThanContextError {
    }
    
    LongerThanContextError --|> Exception
```

Sources: [puppy/chat.py:26-145]()

## Supported LLM Models

The integration layer supports three categories of LLM models:

| Model Type | Example | Authentication | Input Format | Output Parsing |
|------------|---------|----------------|--------------|----------------|
| OpenAI GPT | gpt-4, gpt-3.5-turbo | API Key | JSON messages array | Extract from choices[0].message.content |
| Google Gemini | gemini-pro | Google Cloud Access Token | Custom API format | Extract from candidates[0].content.parts[0].text |
| TGI/Llama | Llama models via TGI | None required | Custom prompt format | Extract from generated_text field |

Sources: [puppy/chat.py:41-71]()

## Authentication Methods

The system implements different authentication mechanisms based on the LLM provider:

```mermaid
graph TD
    A["ChatOpenAICompatible\nAuthentication"]
    
    A -->|"model.startsWith('gemini-pro')"| B["Google Cloud\nAuthentication"]
    A -->|"model.startsWith('tgi')"| C["No Authentication"]
    A -->|"Other models (GPT)"| D["API Key Authentication"]
    
    B -->|"gcloud auth print-access-token"| E["Set Bearer Token in Headers"]
    D -->|"OPENAI_API_KEY environment\nvariable"| F["Set Bearer Token in Headers"]
    C -->|"Content-Type only"| G["Set Content-Type Headers"]
```

Sources: [puppy/chat.py:41-58](), [.env:1-3]()

## Request Formatting and Handling

The `guardrail_endpoint` method formats requests differently based on the model type:

1. For Gemini models, the request is formatted with special configuration for temperature, top_p, top_k, and safety settings
2. For TGI/Llama models, a custom prompt builder (`build_llama2_prompt`) formats the conversation history in the expected format
3. For OpenAI models, a standard messages array is used

### Request/Response Flow

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Chat as ChatOpenAICompatible
    participant LLM as LLM Provider API
    
    Agent->>Chat: Call guardrail_endpoint(input)
    
    alt is Gemini Model
        Chat->>Chat: Format input for Gemini API
    else is TGI/Llama Model
        Chat->>Chat: Format with build_llama2_prompt
    else is GPT Model
        Chat->>Chat: Format as standard messages array
    end
    
    Chat->>LLM: HTTP POST request with formatted payload
    
    alt Response Status 429 (Rate Limit)
        LLM->>Chat: 429 Too Many Requests
        Chat->>Chat: Sleep and retry
        Chat->>LLM: Retry HTTP POST
    end
    
    LLM->>Chat: Response with model output
    
    Chat->>Chat: parse_response()
    
    alt is Gemini Model
        Chat->>Chat: Extract from candidates[0].content.parts[0].text
    else is TGI/Llama Model
        Chat->>Chat: Extract from generated_text
    else is GPT Model
        Chat->>Chat: Extract from choices[0].message.content
    end
    
    Chat->>Agent: Return extracted text response
```

Sources: [puppy/chat.py:73-142]()

## Error Handling

The integration layer includes specialized error handling:

1. Rate limiting detection and retry logic for 429 status codes
2. Context length detection via `LongerThanContextError` for 422 status codes with specific error messages
3. Timeout settings of 600 seconds for all requests to accommodate longer inference times

Sources: [puppy/chat.py:26-142]()

## Model Configuration

Models can be configured through environment variables and parameters passed to the `ChatOpenAICompatible` constructor:

1. The OpenAI API key is set via the `OPENAI_API_KEY` environment variable
2. For Google Gemini models, the system uses Google Cloud CLI to obtain access tokens
3. Model-specific parameters like temperature, top_p, top_k can be configured via the `other_parameters` dictionary

The relevant configuration parameters are typically specified in TOML configuration files as referenced in the system overview.

Sources: [puppy/chat.py:29-40](), [.env:1-3]()

## LLM Dependency Management

The system depends on several packages for LLM integration:

| Package | Purpose |
|---------|---------|
| httpx | HTTP client for making API requests |
| json | JSON serialization/deserialization |
| subprocess | Running gcloud CLI commands for authentication |
| openai | OpenAI API client (referenced in requirements) |
| tiktoken | Token counting for OpenAI models |

Sources: [.devcontainer/requirements.txt:1-88]()

## Integration with Data Pipeline

The LLM integration can process data from the SEC filings API and other market data sources. SEC filings are downloaded and processed through a separate pipeline before being fed to the LLM for analysis.

```mermaid
graph LR
    A["SEC API"] --> B["SEC Filing\nDownloader"]
    B --> C["Filing Data\nProcessor"]
    C --> D["Cleaned Text"]
    D --> E["MarketEnvironment"]
    E --> F["LLMAgent"]
    F --> G["ChatOpenAICompatible"]
    G --> H["LLM Provider"]
    H --> G
    G --> F
```

Sources: [data-pipeline/01_SEC_API_10k10q_download.py:1-321]()

## Usage Example

When the LLMAgent needs to generate a trading decision, it constructs a prompt containing relevant memory entries and market information, then sends it to the LLM via the ChatOpenAICompatible interface. The response is parsed and used to update the agent's trading strategy.

The primary interaction point is the `guardrail_endpoint()` method, which returns a callable function that can be invoked with an input string and returns the model's response as a string.

Sources: [puppy/chat.py:73-142]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [puppy/chat.py](puppy/chat.py)

</details>



## Introduction

The Chat Interface provides a standardized way for the FinMem trading system to communicate with various Large Language Models (LLMs). This component abstracts away the differences between different LLM APIs, allowing the agent system to seamlessly use different models without changing the core application logic.

For information about the overall LLM integration strategy, see [LLM Integration](#6).

Sources: [puppy/chat.py:1-146]()

## Architecture Overview

The Chat Interface is built around the `ChatOpenAICompatible` class, which provides a unified interface for interacting with different LLM providers. This abstraction allows the FinMem system to switch between different language models easily, supporting model experimentation and fallback strategies.

```mermaid
classDiagram
    class ChatOpenAICompatible {
        +str end_point
        +str model
        +str system_message
        +dict headers
        +dict other_parameters
        +__init__(end_point, model, system_message, other_parameters)
        +parse_response(response)
        +guardrail_endpoint()
    }
    
    class LongerThanContextError {
        +Exception
    }
    
    ChatOpenAICompatible ..> LongerThanContextError : throws
```

The class can be configured to work with:
- OpenAI's GPT models
- Google's Gemini Pro models
- Text Generation Inference (TGI) models (e.g., Llama2)

Sources: [puppy/chat.py:26-145]()

## Initialization and Configuration

The `ChatOpenAICompatible` class is initialized with several key parameters:

```mermaid
graph TD
    A["ChatOpenAICompatible.__init__()"] --> B["Configure API endpoint"]
    A --> C["Set model type"]
    A --> D["Set system message"]
    A --> E["Configure headers"]
    
    E --> F{"Model type?"}
    F -->|"gemini-pro"| G["Use Google Cloud auth token"]
    F -->|"tgi"| H["Use basic Content-Type header"]
    F -->|"gpt or other"| I["Use OpenAI API key"]
```

Key initialization parameters:
- `end_point`: The URL to send API requests to
- `model`: The model identifier (e.g., "gemini-pro", "tgi", "gpt-4")
- `system_message`: Default instructions for the model
- `other_parameters`: Additional configuration parameters for the model

The class automatically sets up appropriate authentication headers based on the model type:
- For Gemini Pro models: Uses Google Cloud authentication tokens
- For TGI models: Uses basic content-type headers
- For GPT models: Uses the OpenAI API key from environment variables

Sources: [puppy/chat.py:29-58]()

## Request-Response Flow

The Chat Interface handles the complete request-response cycle with LLM APIs:

```mermaid
sequenceDiagram
    participant Agent as LLMAgent
    participant Chat as ChatOpenAICompatible
    participant API as LLM API Endpoint
    
    Agent->>Chat: Call guardrail_endpoint()
    Chat->>Chat: Format prompt based on model
    Chat->>API: Send HTTP POST request
    API-->>Chat: Return response
    Chat->>Chat: parse_response()
    Chat-->>Agent: Return processed text response
```

The `guardrail_endpoint()` method returns a callable function that:
1. Takes input text and formats it appropriately for the chosen model
2. Constructs the API request payload with model-specific parameters
3. Sends the request to the configured endpoint
4. Processes the response using the `parse_response()` method
5. Returns the extracted text response

Sources: [puppy/chat.py:73-144]()

## Model-Specific Handling

### Response Parsing

The `parse_response()` method handles the different response formats returned by each LLM API:

```mermaid
graph TD
    A["parse_response()"] --> B{"Model type?"}
    B -->|"gpt"| C["Extract from response.choices[0].message.content"]
    B -->|"gemini-pro"| D["Extract from response.candidates[0].content.parts[0].text"]
    B -->|"tgi"| E["Extract from response.generated_text"]
    B -->|"other"| F["Raise NotImplementedError"]
```

Sources: [puppy/chat.py:60-71]()

### Request Formatting

The class handles different request payload formats for each model type:

#### GPT Models
- Uses the standard OpenAI chat completion format with messages
- Supports additional parameters via the `other_parameters` dictionary

#### Gemini Pro Models
- Uses Google's API format with contents, generation_config, and safety_settings
- Configures parameters like temperature, top_p, and max_output_tokens

#### TGI/Llama2 Models
- Uses the `build_llama2_prompt()` function to properly format prompts for Llama2
- Configures generation parameters including sampling settings and stop sequences

Sources: [puppy/chat.py:73-134](), [puppy/chat.py:11-23]()

## Error Handling

The Chat Interface includes specialized error handling for common issues:

```mermaid
graph TD
    A["guardrail_endpoint()"] --> B["Send API request"]
    B --> C{"Response status?"}
    C -->|"Success"| D["Return parsed response"]
    C -->|"Error"| E{"Error type?"}
    E -->|"422 + context length"| F["Raise LongerThanContextError"]
    E -->|"Other errors"| G["Raise original error"]
```

The class defines a custom exception `LongerThanContextError` to specifically catch cases where the input exceeds the model's context length limit, allowing the calling code to handle this particular failure case differently.

Sources: [puppy/chat.py:26-27](), [puppy/chat.py:134-142]()

## Integration with FinMem System

The Chat Interface integrates with the broader FinMem system, particularly with the LLMAgent:

```mermaid
graph TD
    A["LLMAgent"] -->|"uses"| B["ChatOpenAICompatible"]
    B -->|"communicates with"| C["External LLM APIs"]
    C -->|"OpenAI API"| D["GPT models"]
    C -->|"Google API"| E["Gemini Pro models"]
    C -->|"TGI API"| F["Llama2 models"]
    
    A -->|"constructs prompts with"| G["Market Data"]
    A -->|"constructs prompts with"| H["Memory from BrainDB"]
    A -->|"receives"| I["Trading decisions"]
    
    B -->|"standardizes"| J["Prompt formatting"]
    B -->|"standardizes"| K["Response parsing"]
    B -->|"standardizes"| L["Error handling"]
```

The `ChatOpenAICompatible` class provides the following benefits to the FinMem system:

1. **Model Flexibility**: Allows easy switching between different LLM providers
2. **Standardized Interface**: Provides a common method for prompt construction and response parsing
3. **Consistent Error Handling**: Manages API-specific errors and timeouts in a uniform way
4. **Configuration Management**: Centralizes model-specific parameters

Sources: [puppy/chat.py:29-145]()

## Configuration Parameters

The Chat Interface supports various configuration parameters for fine-tuning model behavior:

| Parameter | GPT Models | Gemini Pro | TGI/Llama2 | Description |
|-----------|:----------:|:----------:|:----------:|-------------|
| Temperature | ✓ | ✓ | ✓ | Controls randomness (higher = more random) |
| Top P | ✓ | ✓ | ✓ | Nucleus sampling parameter |
| Top K | - | ✓ | ✓ | Limits token selection to top K choices |
| Max Output Tokens | ✓ | ✓ | ✓ | Maximum generation length |
| Repetition Penalty | - | - | ✓ | Penalizes repeated tokens |
| Stop Sequences | ✓ | ✓ | ✓ | Sequences that end generation |

These parameters are configured through the `other_parameters` dictionary for GPT models, or directly in the request payload for Gemini Pro and TGI models.

Sources: [puppy/chat.py:85-116](), [puppy/chat.py:123-127]()

## Usage Example

In the FinMem system, the Chat Interface is typically instantiated by the LLMAgent and used to perform trading reflections and generate decisions:

1. The LLMAgent constructs a prompt containing market information and relevant memories
2. The prompt is passed to the Chat Interface's `guardrail_endpoint()` callable
3. The Chat Interface handles the communication with the LLM
4. The response is parsed and returned to the LLMAgent
5. The LLMAgent extracts the trading decision from the response

This abstraction allows the FinMem system to focus on financial decision-making logic while delegating the complexities of LLM interaction to the Chat Interface component.

Sources: [puppy/chat.py:73-144]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.env](.env)
- [.gitignore](.gitignore)
- [.gitpod.yml](.gitpod.yml)
- [config/tsla_gemini_config.toml](config/tsla_gemini_config.toml)
- [config/tsla_gpt_config.toml](config/tsla_gpt_config.toml)
- [config/tsla_tgi_config.toml](config/tsla_tgi_config.toml)
- [data-pipeline/01_SEC_API_10k10q_download.py](data-pipeline/01_SEC_API_10k10q_download.py)

</details>



This document details the configuration system used in the FinMem-LLM-StockTrading platform. The configuration system allows users to define and customize the behavior of the trading agent, including LLM model settings, agent personality, and memory management parameters. For information about how these configurations are used in the memory system, see [Memory System](#2).

## Overview

The FinMem configuration system uses TOML files located in the `config/` directory. Each configuration file is tailored for a specific LLM backend (TGI, Gemini, or GPT) while maintaining a consistent structure across implementations. These configuration files control all aspects of the trading agent's behavior, from model endpoints to memory decay parameters.

```mermaid
graph TD
    subgraph "Configuration Files"
        A["tsla_tgi_config.toml"]
        B["tsla_gemini_config.toml"]
        C["tsla_gpt_config.toml"]
    end

    subgraph "Configuration Categories"
        D["Chat Model Settings"]
        E["Agent Parameters"]
        F["Memory Management"]
    end

    subgraph "Memory Configuration"
        G["Short-term Memory"]
        H["Mid-term Memory"]
        I["Long-term Memory"]
        J["Reflection Memory"]
    end

    A --> D & E & F
    B --> D & E & F
    C --> D & E & F
    
    F --> G & H & I & J
```

Sources: [config/tsla_tgi_config.toml](), [config/tsla_gemini_config.toml](), [config/tsla_gpt_config.toml]()

## Configuration File Structure

Each configuration file is organized into sections that control different aspects of the trading agent:

1. **Chat Model Settings** (`[chat]`): Defines which LLM to use and how to connect to it
2. **General Agent Settings** (`[general]`): Controls agent behavior and personality
3. **Embedding Settings** (`[agent.{name}.embedding.detail]`): Configuration for text embeddings
4. **Memory Layer Settings** (`[short]`, `[mid]`, `[long]`, `[reflection]`): Parameters for each memory layer

### Sample Configuration File Structure

```toml
[chat]
# LLM model settings

[general]
# Agent personality and behavior settings

[agent.agent_1.embedding.detail]
# Embedding model settings

[short]
# Short-term memory parameters

[mid]
# Mid-term memory parameters

[long]
# Long-term memory parameters

[reflection]
# Reflection memory parameters
```

Sources: [config/tsla_tgi_config.toml](), [config/tsla_gemini_config.toml](), [config/tsla_gpt_config.toml]()

## LLM Model Configuration

The `[chat]` section defines which LLM backend to use and how to connect to it. Different models have slightly different configurations:

### Model Configuration Options

| Parameter | Description | Example Values |
|-----------|-------------|---------------|
| `model` | LLM model identifier | `"gpt-3.5-turbo-0125"`, `"gemini-pro"`, `"tgi"` |
| `end_point` | API endpoint URL | `"https://api.openai.com/v1/chat/completions"` |
| `system_message` | Default system prompt | `"You are a helpful assistant."` |

### Model-Specific Parameters

TGI models require additional parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `tokenization_model_name` | Model for tokenization | `"meta-llama/Llama-2-7b-chat-hf"` |
| `max_token_short` | Token limit for short-term memory | `300` |
| `max_token_mid` | Token limit for mid-term memory | `80` |
| `max_token_long` | Token limit for long-term memory | `80` |
| `max_token_reflection` | Token limit for reflection memory | `50` |

```mermaid
classDiagram
    class ChatConfig {
        model: string
        end_point: string
        system_message: string
    }
    
    class TGIModelConfig {
        tokenization_model_name: string
        max_token_short: int
        max_token_mid: int
        max_token_long: int
        max_token_reflection: int
    }
    
    class GeminiModelConfig {
    }
    
    class GPTModelConfig {
    }
    
    ChatConfig <|-- TGIModelConfig
    ChatConfig <|-- GeminiModelConfig
    ChatConfig <|-- GPTModelConfig
```

Sources: [config/tsla_tgi_config.toml:1-9](), [config/tsla_gemini_config.toml:1-4](), [config/tsla_gpt_config.toml:1-4]()

## Agent Parameters

The `[general]` section defines the agent's personality, behavior, and trading focus:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `top_k` | Number of memories to retrieve | `3` |
| `agent_name` | Identifier for the agent | `"agent_1"` |
| `look_back_window_size` | Days to look back for context | `7` |
| `trading_symbol` | Stock ticker being traded | `"TSLA"` |
| `character_string` | Agent personality definition | *Multi-line prompt defining expertise* |

### Character Definition

The `character_string` parameter is particularly important as it defines the agent's personality, expertise, and background knowledge. It is passed to the LLM to establish the agent's role and trading expertise:

```toml
character_string = '''
You accumuate a lot of informaion of the following sectors so you are especially good at trading them:
(1)Electric Vehicles (Automotive Sector).
(2) Energy Generation and Storage.
(3) Autonomous Driving and AI Technology.
(4) Battery Production and Development.
(5) Software and Services.
(6) Information Technology.

You are an expert of TSLA.
From year 2021 to 2022 September, Tesla's continued growth and solid financial performance over the defined period, despite certain quarters where revenue missed Wall Street expectations.
'''
```

### Embedding Configuration

The `[agent.agent_1.embedding.detail]` section defines how text is converted to vector embeddings:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `embedding_model` | Model for generating embeddings | `"text-embedding-ada-002"` |
| `chunk_size` | Size of text chunks for embedding | `5000` |
| `verbose` | Enable verbose logging | `false` |

Sources: [config/tsla_tgi_config.toml:12-28](), [config/tsla_gemini_config.toml:7-23](), [config/tsla_gpt_config.toml:7-23](), [config/tsla_tgi_config.toml:31-34](), [config/tsla_gemini_config.toml:26-29](), [config/tsla_gpt_config.toml:26-29]()

## Memory System Configuration

The memory system is configured through four sections, each controlling a different memory layer:

1. `[short]`: Short-term memory (recent market data)
2. `[mid]`: Mid-term memory (medium-range patterns)
3. `[long]`: Long-term memory (persistent market knowledge)
4. `[reflection]`: Reflection memory (agent insights)

Each layer has configuration parameters that control memory scoring, decay, and management:

```mermaid
graph TD
    subgraph "Memory Parameters Flow"
        A["Memory Entry"]
        B["Scoring System"]
        C["Memory Management"]
        
        subgraph "Scoring Parameters"
            D["importance_score_initialization"]
            E["decay_params.recency_factor"]
            F["decay_params.importance_factor"]
        end
        
        subgraph "Management Parameters"
            G["clean_up_threshold_dict.recency_threshold"]
            H["clean_up_threshold_dict.importance_threshold"]
            I["jump_threshold_upper"]
            J["jump_threshold_lower"]
        end
        
        A --> B
        B --> C
        D & E & F --> B
        G & H & I & J --> C
    end
```

### Common Memory Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `importance_score_initialization` | How initial importance is calculated | `"sample"` |
| `decay_params.recency_factor` | Time scale for recency decay | `3.0` (short), `90.0` (mid), `365.0` (long/reflection) |
| `decay_params.importance_factor` | Decay rate for importance score | `0.92` (short), `0.967` (mid), `0.988` (long/reflection) |
| `clean_up_threshold_dict.recency_threshold` | Threshold for cleaning up old memories | `0.05` |
| `clean_up_threshold_dict.importance_threshold` | Threshold for cleaning up unimportant memories | `5` |

### Layer-Specific Parameters

| Layer | Specific Parameters | Example Values |
|-------|---------------------|---------------|
| Short | `jump_threshold_upper` | `60` |
| Mid | `jump_threshold_lower`, `jump_threshold_upper` | `60`, `80` |
| Long | `jump_threshold_lower` | `80` |
| Reflection | *No specific parameters* | - |

The jump thresholds control when memories move between layers. For example, when a short-term memory's importance exceeds `jump_threshold_upper`, it will be moved to mid-term memory.

Sources: [config/tsla_tgi_config.toml:37-59](), [config/tsla_gemini_config.toml:32-54](), [config/tsla_gpt_config.toml:32-54]()

## Configuration Relationship to Code Entities

The configuration values are directly mapped to code entities in the FinMem codebase. Here's how the configuration parameters map to the main components:

```mermaid
classDiagram
    class ConfigData {
        chat: ChatConfig
        general: GeneralConfig
        agent: Map
        short: MemoryConfig
        mid: MemoryConfig
        long: MemoryConfig
        reflection: MemoryConfig
    }
    
    class ChatOpenAICompatible {
        model: string
        end_point: string
        system_message: string
    }
    
    class LLMAgent {
        agent_name: string
        top_k: int
        look_back_window_size: int
        trading_symbol: string
        character_string: string
    }
    
    class BrainDB {
        short_memory: MemoryDB
        mid_memory: MemoryDB
        long_memory: MemoryDB
        reflection_memory: MemoryDB
    }
    
    class MemoryDB {
        importance_score_initialization: string
        decay_params: Dict
        clean_up_threshold_dict: Dict
        jump_threshold_upper: float
        jump_threshold_lower: float
    }
    
    ConfigData --> ChatOpenAICompatible : chat
    ConfigData --> LLMAgent : general
    ConfigData --> MemoryDB : short/mid/long/reflection
    LLMAgent --> BrainDB : uses
    BrainDB --> MemoryDB : contains
```

## Environment Variables and API Keys

The configuration system also relies on environment variables for sensitive information such as API keys. These are stored in the `.env` file, which should never be committed to version control:

```
OPENAI_API_KEY = "Enter your OpenAI API Key here"
HF_TOKEN = "Enter your Hugging Face token here"
```

For the SEC API used in the data pipeline, the key is accessed through the environment variable `SEC_KEY`.

Sources: [.env](), [data-pipeline/01_SEC_API_10k10q_download.py:4-6]()

## Configuration Selection and Loading

The specific configuration file to use is selected when starting a simulation. The three primary configurations provide templates for different LLM backends:

1. `tsla_tgi_config.toml`: For local or self-hosted TGI (Text Generation Inference) models
2. `tsla_gemini_config.toml`: For Google's Gemini Pro model
3. `tsla_gpt_config.toml`: For OpenAI's GPT models

Each configuration can be further customized to adjust agent behavior, memory parameters, or model settings.

Sources: [config/tsla_tgi_config.toml](), [config/tsla_gemini_config.toml](), [config/tsla_gpt_config.toml]()

---

# Page: Model Configuration

# Model Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/requirements.txt](.devcontainer/requirements.txt)
- [.env](.env)
- [.gitignore](.gitignore)
- [.gitpod.yml](.gitpod.yml)
- [config/tsla_gemini_config.toml](config/tsla_gemini_config.toml)
- [config/tsla_gpt_config.toml](config/tsla_gpt_config.toml)
- [config/tsla_tgi_config.toml](config/tsla_tgi_config.toml)
- [data-pipeline/01_SEC_API_10k10q_download.py](data-pipeline/01_SEC_API_10k10q_download.py)

</details>



This page documents the model configuration aspects of the FinMem-LLM-StockTrading system, focusing on how to configure different Large Language Model (LLM) backends for use within the trading agent. For information on memory system configuration, see [Memory Configuration](#7.2).

## Configuration Overview

The FinMem system supports multiple LLM backends through configuration files located in the `config/` directory. Each configuration file follows a TOML format and is structured to configure:

- Chat model parameters (model type, endpoint, system message)
- General agent parameters (memory retrieval, character design)
- Memory management parameters (across different memory layers)

## Supported LLM Backends

The system currently supports three primary LLM backends:

1. **TGI (Text Generation Inference)** - Hugging Face's model serving solution
2. **Gemini** - Google's generative AI model
3. **GPT** - OpenAI's models (GPT-3.5/GPT-4)

Each backend requires specific configuration parameters detailed in their respective configuration files.

## Configuration File Structure

```mermaid
graph TD
    A["Configuration Files (.toml)"] --> B["Chat Model Section"]
    A --> C["General Section"]
    A --> D["Embedding Section"]
    A --> E["Memory Sections"]
    
    B --> B1["model"]
    B --> B2["end_point"]
    B --> B3["system_message"]
    B --> B4["tokenization settings<br/>(TGI only)"]
    
    C --> C1["top_k"]
    C --> C2["agent_name"]
    C --> C3["look_back_window_size"]
    C --> C4["trading_symbol"]
    C --> C5["character_string"]
    
    D --> D1["embedding_model"]
    D --> D2["chunk_size"]
    D --> D3["verbose"]
    
    E --> E1["Short Memory"]
    E --> E2["Mid Memory"]
    E --> E3["Long Memory"]
    E --> E4["Reflection Memory"]
    
    E1 --> F1["decay_params"]
    E1 --> F2["clean_up_threshold_dict"]
    E1 --> F3["jump_threshold_upper"]
    
    E2 --> G1["decay_params"]
    E2 --> G2["clean_up_threshold_dict"]
    E2 --> G3["jump_threshold_lower"]
    E2 --> G4["jump_threshold_upper"]
    
    E3 --> H1["decay_params"]
    E3 --> H2["clean_up_threshold_dict"]
    E3 --> H3["jump_threshold_lower"]
    
    E4 --> I1["decay_params"]
    E4 --> I2["clean_up_threshold_dict"]
```

Sources: [config/tsla_tgi_config.toml](), [config/tsla_gemini_config.toml](), [config/tsla_gpt_config.toml]()

## Chat Model Configuration

The `[chat]` section in the configuration files defines the LLM backend to be used by the trading agent.

### Key Chat Configuration Parameters

| Parameter | Description | Used in |
|-----------|-------------|---------|
| `model` | The LLM model identifier | All backends |
| `end_point` | API endpoint for model requests | All backends |
| `system_message` | Initial context for the LLM conversations | All backends |
| `tokenization_model_name` | Model for token counting (TGI only) | TGI |
| `max_token_short` | Token limit for short memory entries (TGI only) | TGI |
| `max_token_mid` | Token limit for mid memory entries (TGI only) | TGI |
| `max_token_long` | Token limit for long memory entries (TGI only) | TGI |
| `max_token_reflection` | Token limit for reflection memory entries (TGI only) | TGI |

Sources: [config/tsla_tgi_config.toml:1-9](), [config/tsla_gemini_config.toml:1-4](), [config/tsla_gpt_config.toml:1-4]()

### Model-Specific Configuration

#### TGI Configuration

```toml
[chat]
model = "tgi"
end_point = ""  # your tgi end point
tokenization_model_name = "meta-llama/Llama-2-7b-chat-hf"
max_token_short = 300
max_token_mid = 80
max_token_long = 80
max_token_reflection = 50
system_message = "You are a helpful assistant."
```

#### Gemini Configuration

```toml
[chat]
model="gemini-pro"
end_point = "https://us-central1-aiplatform.googleapis.com/v1/projects/elite-destiny-371016/locations/us-central1/publishers/google/models/gemini-pro:generateContent"
system_message = "You are a helpful assistant."
```

#### GPT Configuration

```toml
[chat]
model = "gpt-3.5-turbo-0125"
end_point = "https://api.openai.com/v1/chat/completions"
system_message = "You are a helpful assistant."
```

Sources: [config/tsla_tgi_config.toml:1-9](), [config/tsla_gemini_config.toml:1-4](), [config/tsla_gpt_config.toml:1-4]()

## Configuration to Code Mapping

The following diagram illustrates how configuration parameters map to the system's code entities:

```mermaid
classDiagram
    class "Configuration Files" {
        tsla_tgi_config.toml
        tsla_gemini_config.toml
        tsla_gpt_config.toml
    }
    
    class "ChatOpenAICompatible" {
        +model: str
        +endpoint: str
        +guardrail_endpoint()
        +parse_response()
    }
    
    class "LLMAgent" {
        +brain: BrainDB
        +character_string: str
        +look_back_window_size: int
        +step(market_info)
    }
    
    class "BrainDB" {
        +short_memory: MemoryDB
        +mid_memory: MemoryDB
        +long_memory: MemoryDB
        +reflection_memory: MemoryDB
        +top_k: int
    }
    
    class "MemoryDB" {
        +decay_params: dict
        +clean_up_threshold_dict: dict
        +jump_threshold_upper: int
        +jump_threshold_lower: int
    }
    
    "Configuration Files" --> "ChatOpenAICompatible" : "[chat] section"
    "Configuration Files" --> "LLMAgent" : "[general] section"
    "Configuration Files" --> "BrainDB" : "memory sections & top_k"
    "Configuration Files" --> "MemoryDB" : "[short], [mid], [long], [reflection] sections"
```

Sources: [config/tsla_tgi_config.toml](), [config/tsla_gemini_config.toml](), [config/tsla_gpt_config.toml]()

## General Agent Configuration

The `[general]` section configures agent behavior parameters that are independent of the specific LLM backend.

### Key General Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `top_k` | Number of memories to retrieve from each memory layer | 3 |
| `agent_name` | Identifier for the agent | "agent_1" |
| `look_back_window_size` | Number of days to look back for market information | 7 |
| `trading_symbol` | Stock symbol to trade | "TSLA" |
| `character_string` | Agent's persona and domain knowledge | (See below) |

### Character String

The `character_string` parameter defines the agent's persona and domain knowledge. This is a multi-line string that provides context to the LLM about its expertise and characteristics:

```toml
character_string = '''
You accumuate a lot of informaion of the following sectors so you are especially good at trading them:
(1)Electric Vehicles (Automotive Sector).
(2) Energy Generation and Storage.
(3) Autonomous Driving and AI Technology.
(4) Battery Production and Development.
(5) Software and Services.
(6) Information Technology.

You are an expert of TSLA.
From year 2021 to 2022 September, Tesla's continued growth and solid financial performance over the defined period, despite certain quarters where revenue missed Wall Street expectations.
'''
```

Sources: [config/tsla_tgi_config.toml:12-28](), [config/tsla_gemini_config.toml:7-23](), [config/tsla_gpt_config.toml:7-23]()

## Embedding Model Configuration

The `[agent.agent_1.embedding.detail]` section configures the text embedding model used for memory similarity search:

```toml
[agent.agent_1.embedding.detail]
embedding_model = "text-embedding-ada-002"
chunk_size=5000
verbose=false
```

This configuration specifies:
- `embedding_model`: The model used to generate embeddings (OpenAI's text-embedding-ada-002)
- `chunk_size`: Maximum text size for embedding generation
- `verbose`: Flag for detailed output during embedding generation

Sources: [config/tsla_tgi_config.toml:31-34](), [config/tsla_gemini_config.toml:26-29](), [config/tsla_gpt_config.toml:26-29]()

## Memory Configuration Parameters

Each memory layer (short, mid, long, reflection) has its own configuration section with specific parameters:

### Common Memory Parameters

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `importance_score_initialization` | How initial importance scores are set | Controls memory prioritization |
| `decay_params` | Parameters for recency and importance decay | Controls memory aging |
| `clean_up_threshold_dict` | Thresholds for memory removal | Controls memory cleanup |

### Short-term Memory Configuration

```toml
[short]
importance_score_initialization = "sample"
decay_params = {recency_factor=3.0, importance_factor=0.92}
clean_up_threshold_dict = {recency_threshold=0.05, importance_threshold=5}
jump_threshold_upper = 60
```

### Mid-term Memory Configuration

```toml
[mid]
jump_threshold_lower = 60
jump_threshold_upper = 80 
importance_score_initialization = "sample"
decay_params = {recency_factor=90.0, importance_factor=0.967}
clean_up_threshold_dict = {recency_threshold=0.05, importance_threshold=5}
```

### Long-term Memory Configuration

```toml
[long]
jump_threshold_lower = 80
importance_score_initialization = "sample"
decay_params = {recency_factor=365.0, importance_factor=0.988}
clean_up_threshold_dict = {recency_threshold=0.05, importance_threshold=5}
```

### Reflection Memory Configuration

```toml
[reflection]
importance_score_initialization = "sample"
decay_params = {recency_factor=365.0, importance_factor=0.988}
clean_up_threshold_dict = {recency_threshold=0.05, importance_threshold=5}
```

Sources: [config/tsla_tgi_config.toml:37-59](), [config/tsla_gemini_config.toml:32-54](), [config/tsla_gpt_config.toml:32-54]()

## Memory Jumps and Thresholds

The configuration includes threshold parameters that control when memories move between different layers:

```mermaid
graph TD
    A["Memory Management System"] --> B["Short-term Memory"]
    A --> C["Mid-term Memory"]
    A --> D["Long-term Memory"]
    
    B --> |"importance > jump_threshold_upper"| C
    C --> |"importance > jump_threshold_upper"| D
    C --> |"importance < jump_threshold_lower"| B
    D --> |"importance < jump_threshold_lower"| C
    
    B --> |"recency < clean_up_threshold AND<br/>importance < clean_up_threshold"| E["Memory Removed"]
    C --> |"recency < clean_up_threshold AND<br/>importance < clean_up_threshold"| E
    D --> |"recency < clean_up_threshold AND<br/>importance < clean_up_threshold"| E
```

Sources: [config/tsla_tgi_config.toml:37-59](), [config/tsla_gemini_config.toml:32-54](), [config/tsla_gpt_config.toml:32-54]()

## Configuration Selection

To use a specific model configuration, the appropriate configuration file must be specified when starting the system. The configuration file selection determines which LLM backend will be used for trading decisions.

For example:
- Use TGI: Specify `config/tsla_tgi_config.toml`
- Use Gemini: Specify `config/tsla_gemini_config.toml`
- Use GPT: Specify `config/tsla_gpt_config.toml`

## Environment Variables

Some configuration settings reference environment variables, particularly API keys:

- `OPENAI_API_KEY`: Required for GPT models and OpenAI embeddings
- `HF_TOKEN`: Required for Hugging Face TGI models

These environment variables should be set in the `.env` file:

```
OPENAI_API_KEY = "Enter your OpenAI API Key here"
HF_TOKEN = "Enter your Hugging Face token here"
```

Sources: [.env]()

---

# Page: Memory Configuration

# Memory Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitpod.yml](.gitpod.yml)
- [config/tsla_gemini_config.toml](config/tsla_gemini_config.toml)
- [config/tsla_gpt_config.toml](config/tsla_gpt_config.toml)
- [config/tsla_tgi_config.toml](config/tsla_tgi_config.toml)
- [puppy/__init__.py](puppy/__init__.py)
- [puppy/embedding.py](puppy/embedding.py)
- [puppy/memory_functions/__init__.py](puppy/memory_functions/__init__.py)
- [puppy/memory_functions/access_counter.py](puppy/memory_functions/access_counter.py)
- [puppy/memory_functions/compound_score.py](puppy/memory_functions/compound_score.py)
- [puppy/memory_functions/decay.py](puppy/memory_functions/decay.py)

</details>



This page details how to configure the memory system in the FinMem-LLM-StockTrading framework. The memory system is a hierarchical structure with four distinct layers that enables the trading agent to store, retrieve, and manage information effectively. For an overview of the memory system architecture, see [Memory System](#2).

## Configuration Structure

The memory configuration is defined in TOML configuration files located in the `config/` directory. Each configuration file contains dedicated sections for configuring the different memory layers of the BrainDB system.

```mermaid
graph TD
    A["TOML Configuration File"]
    A --> B["[short] Section"]
    A --> C["[mid] Section"]
    A --> D["[long] Section"]
    A --> E["[reflection] Section"]
    A --> F["[agent.x.embedding.detail] Section"]
    
    B --> G["importance_score_initialization"]
    B --> H["decay_params"]
    B --> I["clean_up_threshold_dict"]
    B --> J["jump_threshold_upper"]
    
    C --> G
    C --> H
    C --> I
    C --> K["jump_threshold_lower"]
    C --> J
    
    D --> G
    D --> H
    D --> I
    D --> K
    
    E --> G
    E --> H
    E --> I
    
    F --> L["embedding_model"]
    F --> M["chunk_size"]
    F --> N["verbose"]
    
    H --> O["recency_factor"]
    H --> P["importance_factor"]
    
    I --> Q["recency_threshold"]
    I --> R["importance_threshold"]
```

Sources: 
- [config/tsla_tgi_config.toml:32-59]()
- [config/tsla_gemini_config.toml:26-54]()
- [config/tsla_gpt_config.toml:26-54]()

## Memory Layer Parameters

Each memory layer (short, mid, long, reflection) has its own set of parameters that can be configured:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `importance_score_initialization` | Method to initialize importance scores | `"sample"` |
| `decay_params` | Parameters for the ExponentialDecay function | `{recency_factor=3.0, importance_factor=0.92}` |
| `clean_up_threshold_dict` | Thresholds for memory cleanup | `{recency_threshold=0.05, importance_threshold=5}` |
| `jump_threshold_upper` | Threshold for moving memory to a higher layer | `60` |
| `jump_threshold_lower` | Threshold for moving memory to a lower layer | `60` |

### Memory Jump Thresholds

Jump thresholds control when memories move between layers:

```mermaid
graph LR
    A["Short-term Memory"] -->|"importance_score > jump_threshold_upper"| B["Mid-term Memory"]
    B -->|"importance_score > jump_threshold_upper"| C["Long-term Memory"]
    B -->|"importance_score < jump_threshold_lower"| A
    C -->|"importance_score < jump_threshold_lower"| B
```

Sources:
- [config/tsla_tgi_config.toml:37-47]()
- [config/tsla_gemini_config.toml:36-46]()
- [config/tsla_gpt_config.toml:36-46]()

## Memory Scoring System

The memory system uses multiple scoring mechanisms to rank and manage memories. These mechanisms are implemented in various memory function classes.

```mermaid
graph TD
    A["Memory Entry"] --> B["ImportanceScoreInitialization"]
    A --> C["R_ConstantInitialization"]
    
    B -->|"initializes"| D["importance_score"]
    C -->|"initializes"| E["recency_score"]
    
    D --> F["LinearCompoundScore"]
    E --> F
    F -->|"calculates"| G["compound_score"]
    
    H["Time Passing"] --> I["ExponentialDecay"]
    I -->|"applies to"| D
    I -->|"applies to"| E
    
    J["Memory Access"] --> K["LinearImportanceScoreChange"]
    K -->|"modifies"| D
    
    L["Memory Query"] --> M["similarity_score"]
    M --> N["merge_score()"]
    G --> N
    N -->|"returns"| O["final_score"]
```

Sources:
- [puppy/memory_functions/__init__.py:1-12]()
- [puppy/memory_functions/decay.py:5-21]()
- [puppy/memory_functions/access_counter.py:1-4]()
- [puppy/memory_functions/compound_score.py:1-12]()

### Decay Function

The `ExponentialDecay` class handles how memory importance and recency scores decay over time:

```mermaid
classDiagram
    class ExponentialDecay {
        +float recency_factor
        +float importance_factor
        +__call__(important_score, delta) Tuple[float, float, float]
    }
```

The decay function applies an exponential decay to both recency and importance scores:
- `recency_score` = exp(-(delta / recency_factor))
- `importance_score` = importance_score * importance_factor

Sources:
- [puppy/memory_functions/decay.py:5-21]()

### Compound Score Calculation

The `LinearCompoundScore` class calculates a combined score from recency and importance scores:

```mermaid
classDiagram
    class LinearCompoundScore {
        +recency_and_importance_score(recency_score, importance_score) float
        +merge_score(similarity_score, recency_and_importance) float
    }
```

The compound score is calculated as:
- `recency_and_importance` = recency_score + min(importance_score, 100) / 100
- `final_score` = similarity_score + recency_and_importance

Sources:
- [puppy/memory_functions/compound_score.py:1-12]()

## Embedding Configuration

The memory system uses embeddings to convert text into vector representations. The embedding configuration is specified in the `[agent.agent_name.embedding.detail]` section:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `embedding_model` | The model to use for embedding | `"text-embedding-ada-002"` |
| `chunk_size` | Maximum token count per embedding request | `5000` |
| `verbose` | Whether to show progress during embedding | `false` |

The `OpenAILongerThanContextEmb` class handles text embedding, including chunking for long texts:

```mermaid
classDiagram
    class OpenAILongerThanContextEmb {
        +str openai_api_key
        +OpenAIEmbeddings emb_model
        +_emb(text) List[List[float]]
        +__call__(text) np.ndarray
        +get_embedding_dimension() int
    }
```

Sources:
- [puppy/embedding.py:7-98]()
- [config/tsla_tgi_config.toml:31-34]()
- [config/tsla_gemini_config.toml:26-29]()
- [config/tsla_gpt_config.toml:26-29]()

## Example Configuration

Below is an example of a complete memory configuration from the TGI configuration file:

```toml
[short]
importance_score_initialization = "sample"
decay_params = {recency_factor=3.0, importance_factor=0.92}
clean_up_threshold_dict = {recency_threshold=0.05, importance_threshold=5}
jump_threshold_upper = 60

[mid]
jump_threshold_lower = 60
jump_threshold_upper = 80 
importance_score_initialization = "sample"
decay_params = {recency_factor=90.0, importance_factor=0.967}
clean_up_threshold_dict = {recency_threshold=0.05, importance_threshold=5}

[long]
jump_threshold_lower = 80
importance_score_initialization = "sample"
decay_params = {recency_factor=365.0, importance_factor=0.988}
clean_up_threshold_dict = {recency_threshold=0.05, importance_threshold=5}

[reflection]
importance_score_initialization = "sample"
decay_params = {recency_factor=365.0, importance_factor=0.988}
clean_up_threshold_dict = {recency_threshold=0.05, importance_threshold=5}
```

Sources:
- [config/tsla_tgi_config.toml:37-59]()

## Layer-Specific Configuration Considerations

Each memory layer has specific decay parameters tuned for its temporal scope:

1. **Short-term Memory**:
   - Faster decay (importance_factor = 0.92)
   - Shorter recency factor (3.0 days)
   - Designed for immediate, rapidly changing information

2. **Mid-term Memory**:
   - Moderate decay (importance_factor = 0.967)
   - Medium recency factor (90.0 days)
   - Designed for information relevant over weeks/months

3. **Long-term Memory**:
   - Slow decay (importance_factor = 0.988)
   - Long recency factor (365.0 days)
   - Designed for persistent, foundational information

4. **Reflection Memory**:
   - Slow decay (importance_factor = 0.988)
   - Long recency factor (365.0 days)
   - Stores agent's reflections and insights

The decay parameters are chosen to align with the typical timeframe of each memory layer, with importance scores decaying slower for longer-term memories.

```mermaid
graph TD
    A["Memory Configuration"]
    A -->|"Configure"| B["BrainDB"]
    
    B --> C["MemoryDB(short_memory)"]
    B --> D["MemoryDB(mid_memory)"]
    B --> E["MemoryDB(long_memory)"]
    B --> F["MemoryDB(reflection_memory)"]
    
    C -->|"Uses"| G["ExponentialDecay"]
    D -->|"Uses"| G
    E -->|"Uses"| G
    F -->|"Uses"| G
    
    C -->|"Uses"| H["LinearCompoundScore"]
    D -->|"Uses"| H
    E -->|"Uses"| H
    F -->|"Uses"| H
    
    C -->|"Uses"| I["LinearImportanceScoreChange"]
    D -->|"Uses"| I
    E -->|"Uses"| I
    F -->|"Uses"| I
    
    G -->|"Configured by"| J["decay_params"]
    I -->|"Effects"| K["access_counter"]
    
    L["clean_up_threshold_dict"] -->|"Controls"| M["Memory Cleanup"]
    N["jump_threshold_upper/lower"] -->|"Controls"| O["Memory Movement"]
```

Sources:
- [config/tsla_tgi_config.toml:37-59]()
- [config/tsla_gemini_config.toml:32-54]()
- [config/tsla_gpt_config.toml:32-54]()
- [puppy/memory_functions/__init__.py:1-12]()

## Best Practices for Memory Configuration

When configuring the memory system, consider these best practices:

1. **Decay Parameters**:
   - For more volatile markets, use lower `importance_factor` values to forget outdated information faster
   - For stable markets, use higher `importance_factor` values to retain information longer

2. **Jump Thresholds**:
   - Lower thresholds result in more memories moving between layers
   - Higher thresholds create more stability in each memory layer

3. **Cleanup Thresholds**:
   - Lower thresholds lead to more aggressive memory cleanup
   - Higher thresholds preserve more memories but may increase computational overhead

4. **Importance Score Initialization**:
   - The "sample" method provides a good balance for most use cases
   - Custom initialization methods can be implemented for specific trading strategies

5. **Layer Balance**:
   - Ensure progressively slower decay rates from short-term to long-term memory
   - Maintain appropriate gaps between jump thresholds to prevent thrashing

By carefully tuning these parameters, you can optimize the memory system for your specific trading strategy and market conditions.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [poetry.lock](poetry.lock)

</details>



This document describes the development environment for the FinMem-LLM-StockTrading system. The environment provides a containerized setup that ensures all developers work with the same tools and dependencies, reducing configuration issues and simplifying collaboration.

For information on running simulations within this environment, see [Running Simulations](#9.1). For details on dependency management, see [Dependencies](#8.2).

## Docker Container Configuration

The FinMem-LLM-StockTrading project uses Docker to create a consistent development environment. The development container configuration is defined in `.devcontainer/Dockerfile`.

### Docker Container Architecture

```mermaid
graph TD
    A["Development Container"] --> B["Python 3.10.13"]
    A --> C["Google Cloud CLI"]
    A --> D["Python Dependencies"]
    A --> E["Workspace Setup"]
    
    B --> F["Base Image: python:3.10.13-bookworm"]
    C --> G["Cloud Integration"]
    D --> H["requirements.txt"]
    E --> I["/workspace/ofcourseistillloveyou"]
```

The Docker container includes:

- Python 3.10.13 (based on Debian Bookworm)
- Google Cloud CLI for cloud service integration
- Python dependencies installed from requirements.txt
- Configured workspace directory

Sources: [.devcontainer/Dockerfile:1-13]()

### Container Setup

The Dockerfile installs the necessary system packages, Google Cloud CLI, and Python dependencies:

```
FROM python:3.10.13-bookworm
USER root
ARG DEBIAN_FRONTEND=noninteractive
RUN DEBIAN_FRONTEND=noninteractive \
    && apt-get update \ 
    && apt-get install -y apt-transport-https ca-certificates gnupg curl sudo
# Google Cloud CLI installation
RUN curl https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo gpg --dearmor -o /usr/share/keyrings/cloud.google.gpg
RUN echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" | sudo tee -a /etc/apt/sources.list.d/google-cloud-sdk.list
RUN apt-get update && sudo apt-get install google-cloud-cli
# Python dependencies
COPY .devcontainer/requirements.txt /workspace/ofcourseistillloveyou/requirements.txt
WORKDIR /workspace/ofcourseistillloveyou
RUN pip install -r requirements.txt
```

This setup ensures all developers have access to identical development environments with all required tools pre-installed.

Sources: [.devcontainer/Dockerfile:1-13]()

## Development Tools and Integration

The development environment includes several tools to facilitate efficient development:

```mermaid
graph TD
    A["Development Tools"] --> B["VS Code Extensions"]
    A --> C["Docker Container"]
    A --> D["Poetry Dependency Management"]
    A --> E["Gitpod Integration"]
    
    B --> F["Remote Development"]
    C --> G["Consistent Environment"]
    D --> H["Dependency Tracking"]
    E --> I["Cloud Development"]
    
    F --> J["Local Container Development"]
    I --> K["Browser-based Development"]
```

### VS Code Integration

The project supports development in Visual Studio Code using the Remote - Containers extension. This allows developers to work directly within the Docker container while using VS Code's full feature set.

### Gitpod Support

Based on the system architecture diagrams, the project includes Gitpod integration. Gitpod provides a cloud-based development environment accessible through a web browser, allowing development without local setup.

## Dependency Management

The FinMem-LLM-StockTrading system uses Poetry for dependency management, providing several advantages:

```mermaid
graph TD
    A["Poetry Dependency Management"] --> B["pyproject.toml"]
    A --> C["poetry.lock"]
    
    B --> D["Dependency Specifications"]
    B --> E["Project Metadata"]
    
    C --> F["Locked Versions"]
    C --> G["Deterministic Builds"]
    
    H["Poetry Commands"] --> I["poetry install"]
    H --> J["poetry add"]
    H --> K["poetry update"]
    H --> L["poetry remove"]
```

Poetry manages dependencies through:
- `pyproject.toml`: Defines project metadata and dependencies
- `poetry.lock`: Locks all dependencies to specific versions for reproducibility

For more detailed information on dependency management, see [Dependencies](#8.2).

## Setting Up the Development Environment

### Local Development Setup

To set up the local development environment:

1. Install Docker on your system
2. Clone the repository:
   ```bash
   git clone https://github.com/pipiku915/FinMem-LLM-StockTrading.git
   cd FinMem-LLM-StockTrading
   ```
3. Build and run the Docker container:
   ```bash
   docker build -f .devcontainer/Dockerfile -t finmem-dev .
   docker run -it --rm -v $(pwd):/workspace/ofcourseistillloveyou finmem-dev
   ```

### VS Code Setup

If using VS Code with the Remote - Containers extension:

1. Open the repository folder in VS Code
2. When prompted, select "Reopen in Container"
3. VS Code will build and start the container automatically

### Gitpod Setup

To use Gitpod for development:

1. Open the repository in Gitpod by prefixing the GitHub URL with `gitpod.io/#`
2. The development environment will be automatically set up based on the `.gitpod.yml` configuration

Sources: [.devcontainer/Dockerfile:1-13]()

## Development and Deployment Infrastructure

The complete development and deployment infrastructure includes components for environment setup, dependency management, and state management:

```mermaid
graph TD
    A["Development Environment"] --> B["Docker Container"]
    B --> C["Python 3.10"]
    B --> D["Google Cloud CLI"]
    
    A --> E["VS Code Extensions"]
    
    F["Dependency Management"] --> G["Poetry"]
    G --> H["poetry.lock"]
    
    I["Gitpod Integration"] --> J[".gitpod.yml"]
    J --> B
    J --> E
    
    K["Checkpoint System"] --> L["Save Agent State"]
    K --> M["Save Environment State"]
    K --> N["Resume Training/Testing"]
```

The checkpoint system allows saving and restoring simulation states, facilitating incremental development and testing.

Sources: [.devcontainer/Dockerfile:1-13]()

## Using the Development Environment

Once the development environment is set up, you can:

1. Run simulations using the `run.py` script (see [Running Simulations](#9.1))
2. Use the checkpoint system to save and resume simulation states (see [Checkpointing](#9.2))
3. Manage dependencies using Poetry (see [Dependencies](#8.2))

The containerized environment ensures consistent behavior across different development machines and simplifies the setup process for new contributors.

## Development Workflow

A typical development workflow involves:

1. Setting up the development environment as described above
2. Making code changes in your preferred editor (VS Code or Gitpod)
3. Testing changes by running simulations
4. Using the checkpoint system to save progress and compare results

This workflow ensures that all development occurs in a controlled, reproducible environment that matches what other developers are using.

---

# Page: Docker Container

# Docker Container

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)

</details>



## Purpose and Scope

This document details the Docker container setup used in the FinMem-LLM-StockTrading project development environment. It covers the container configuration, installed components, and how it integrates with the overall development workflow. For information about dependency management within this container, see [Dependencies](#8.2).

## Container Overview

The FinMem-LLM-StockTrading project utilizes a Docker container to provide a consistent and reproducible development environment across different systems. This containerization approach ensures that all developers work within an identical environment with the same versions of Python, libraries, and tools.

```mermaid
graph TD
    subgraph "Development Environment Docker Container"
        A["Python 3.10.13"] --> B["Base Environment"]
        C["Google Cloud CLI"] --> B
        D["Project Requirements"] --> B
        B --> E["FinMem Development Environment"]
    end

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [.devcontainer/Dockerfile:1-12]()

## Container Configuration

The Docker container is defined in the Dockerfile located in the `.devcontainer` directory. The container is built with the following specifications:

### Base Image and Operating System
- Uses Python 3.10.13 on Debian Bookworm as the base image
- Sets up a non-interactive Debian frontend to minimize prompts during installation

### Key Components

1. **Python Environment**: Python 3.10.13 serves as the primary runtime for development and testing
2. **Google Cloud CLI**: Installed for integration with Google Cloud services
3. **Project Dependencies**: Python packages required by the project are installed via pip

### Installation Process

The container setup follows these main steps:
1. Starts from the Python 3.10.13 Debian base image
2. Installs system dependencies and tools
3. Sets up the Google Cloud CLI repository and installs the CLI
4. Installs Python dependencies from the requirements.txt file

Sources: [.devcontainer/Dockerfile:1-12]()

## Integration with Development Workflow

The Docker container is an integral part of the project's development environment, providing a consistent foundation for coding, testing, and deployment.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        A["Local Code Repository"] --> B["Docker Container"]
        B --> C["LLM-based Trading System"]
        B --> D["Testing Environment"]
        B --> E["Simulation Environment"]
    end

    subgraph "Docker Container Components"
        F["Python 3.10.13"] --> B
        G["Google Cloud CLI"] --> B
        H["Project Dependencies"] --> B
    end

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
```

Sources: [.devcontainer/Dockerfile:1-12]()

## Development Environment Connections

The Docker container exists within a broader development ecosystem, connected to other components like VS Code extensions and Gitpod integration.

```mermaid
graph TD
    subgraph "FinMem Development Infrastructure"
        A["Docker Container"] --- B["VS Code Integration"]
        A --- C["Gitpod Integration"]
        A --- D["Dependency Management<br>Poetry"]
        
        subgraph "Docker Container"
            E["Python 3.10.13"] 
            F["Google Cloud CLI"]
            G["Project Requirements"]
        end
    end

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [.devcontainer/Dockerfile:1-12]()

## Container Technical Specifications

The following table details the technical specifications of the Docker container:

| Component | Version/Details |
|-----------|----------------|
| Base Image | python:3.10.13-bookworm |
| Operating System | Debian Bookworm |
| Python Version | 3.10.13 |
| Working Directory | /workspace/ofcourseistillloveyou |
| Additional Tools | Google Cloud CLI |
| Dependency Installation | Via pip from requirements.txt |

Sources: [.devcontainer/Dockerfile:1-12]()

## Usage Instructions

### Building the Container

To build the Docker container, use the following command from the root of the repository:

```
docker build -t finmem-dev -f .devcontainer/Dockerfile .
```

### Running the Container

To run the container for development:

```
docker run -it --rm -v $(pwd):/workspace/ofcourseistillloveyou finmem-dev
```

This mounts the current directory as the working directory inside the container, allowing for seamless development between the host and container environments.

## Container in System Context

The Docker container plays an important role in the overall system architecture of FinMem-LLM-StockTrading.

```mermaid
graph TD
    subgraph "System Architecture"
        A["FinMem Trading System"] --> B["Core Components"]
        A --> C["Data Pipeline"]
        A --> D["Configuration"]
        A --> E["Development Environment"]
        
        E --> F["Docker Container"]
        E --> G["VS Code Extensions"]
        E --> H["Dependency Management"]
        
        F --> I["Python 3.10.13"]
        F --> J["Google Cloud CLI"]
        F --> K["Project Dependencies"]
    end

    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
    style H fill:white,stroke:black
    style I fill:white,stroke:black
    style J fill:white,stroke:black
    style K fill:white,stroke:black
```

Sources: [.devcontainer/Dockerfile:1-12]()

## Summary

The Docker container in the FinMem-LLM-StockTrading project provides a consistent, reproducible development environment with Python 3.10.13, the Google Cloud CLI, and all necessary project dependencies. By isolating the development environment in a container, the project ensures that all developers work with identical tooling, which reduces configuration-related issues and streamlines the development process.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)

</details>



This document explains the dependency management system used in the FinMem-LLM-StockTrading project. It focuses on how Poetry is implemented to manage Python packages and maintain a consistent development environment across all installations. For information about the Docker container setup that works alongside these dependencies, see [Docker Container](#8.1).

## Poetry as a Dependency Management Tool

FinMem-LLM-StockTrading uses Poetry to manage Python dependencies. Poetry provides deterministic builds, dependency resolution, and simplified package management through its configuration files: `pyproject.toml` and `poetry.lock`.

### Poetry Configuration Structure

```mermaid
graph TD
    A["pyproject.toml"] -->|"Defines"| B["Required Dependencies"]
    A -->|"Defines"| C["Development Dependencies"]
    A -->|"Defines"| D["Python Version"]
    A -->|"Defines"| E["Project Metadata"]
    
    B --> F["poetry.lock"]
    C --> F
    
    F -->|"Ensures"| G["Deterministic Builds"]
    F -->|"Contains"| H["Exact Versions & Hashes"]
    
    I["Poetry CLI"] -->|"Reads"| A
    I -->|"Creates/Updates"| F
    I -->|"Installs"| J["Virtual Environment"]
```

## Project Dependencies Structure

The project dependencies are organized into several functional categories to support the FinMem trading system:

```mermaid
graph TD
    A["FinMem Dependencies"] --> B["LLM Integration"]
    A --> C["Data Processing"]
    A --> D["Vector Storage"]
    A --> E["Financial Analysis"]
    A --> F["Development Tools"]
    
    B --> B1["OpenAI API"]
    B --> B2["Hugging Face TGI"]
    B --> B3["Google Generative AI"]
    
    C --> C1["Pandas"]
    C --> C2["NumPy"]
    C --> C3["SEC API Client"]
    
    D --> D1["FAISS"]
    D --> D2["Vector Storage Utils"]
    
    E --> E1["Financial Metrics"]
    E --> E2["Market Simulation"]
    
    F --> F1["Testing Tools"]
    F --> F2["Code Quality Tools"]
```

## Key Dependencies

The FinMem-LLM-StockTrading project relies on several critical dependencies:

### LLM Infrastructure Dependencies

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `openai` | Interface with OpenAI API for GPT models | ChatOpenAICompatible class |
| `google-generative-ai` | Interface with Gemini models | ChatOpenAICompatible class |
| `text-generation-inference` | Interface with local TGI models | ChatOpenAICompatible class |

### Memory System Dependencies

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `faiss-cpu` | Vector similarity search for memory retrieval | MemoryDB class |
| `numpy` | Numerical operations for memory scoring | BrainDB, MemoryDB classes |
| `pandas` | Data manipulation for memory records | Throughout system |

### Data Pipeline Dependencies

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `sec-api` | SEC filings data retrieval | Data pipeline |
| `pyarrow` | Support for Parquet file format | Data storage |
| `requests` | HTTP requests for external data | API interfaces |

### Configuration and Utility Dependencies

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `toml` | Configuration file parsing | Configuration system |
| `pydantic` | Data validation and settings management | Configuration validation |

## Managing Dependencies with Poetry

### Common Dependency Tasks

| Task | Command | Description |
|------|---------|-------------|
| Install all dependencies | `poetry install` | Installs all dependencies defined in pyproject.toml |
| Add a new dependency | `poetry add <package>` | Adds a new package to the project dependencies |
| Add a dev dependency | `poetry add --dev <package>` | Adds a new package to development dependencies only |
| Update dependencies | `poetry update` | Updates all dependencies to their latest versions within constraints |
| Remove a dependency | `poetry remove <package>` | Removes a package from project dependencies |
| List installed packages | `poetry show` | Lists all installed packages with their versions |
| Export requirements | `poetry export -f requirements.txt` | Exports dependencies to requirements.txt format |

### Dependency Management Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Poetry as "Poetry CLI"
    participant Lock as "poetry.lock"
    participant Docker as "Docker Container"
    participant Env as "Development Environment"
    
    Dev->>Poetry: poetry add <package>
    Poetry->>Lock: Update lock file
    
    Dev->>Poetry: poetry install
    Poetry->>Env: Install dependencies
    
    Dev->>Docker: Build container
    Docker->>Poetry: Run poetry install
    Poetry->>Docker: Install dependencies in container
    
    Dev->>Poetry: poetry update
    Poetry->>Lock: Update dependencies versions
    Poetry->>Env: Update installed packages
```

## Docker Integration with Dependencies

The Docker environment is configured to work seamlessly with Poetry, ensuring a consistent environment across deployments:

```mermaid
graph TD
    A["Dockerfile"] -->|"Sets up"| B["Python 3.10 Base Image"]
    A -->|"Installs"| C["Poetry"]
    A -->|"Copies"| D["pyproject.toml"]
    A -->|"Copies"| E["poetry.lock"]
    
    D -->|"Used by"| C
    E -->|"Used by"| C
    
    C -->|"Installs"| F["Project Dependencies"]
    
    F -->|"Enables"| G["LLMAgent"]
    F -->|"Enables"| H["BrainDB"]
    F -->|"Enables"| I["MarketEnvironment"]
```

## Virtual Environment Management

Poetry creates and manages virtual environments to isolate project dependencies:

```mermaid
graph LR
    A["Poetry"] -->|"Creates"| B["Virtual Environment"]
    A -->|"Installs"| C["Dependencies"]
    A -->|"Activates"| D["Environment for Commands"]
    
    B -->|"Isolates"| E["Project Dependencies"]
    B -->|"Prevents"| F["Dependency Conflicts"]
    
    G["poetry shell"] -->|"Activates"| B
    H["poetry run"] -->|"Uses"| B
```

## Python Version Requirements

The project requires Python 3.10+, which is specified in the pyproject.toml file. This version requirement ensures compatibility with all dependencies, particularly newer language features used in the system.

## Gitpod Integration

The project includes Gitpod configuration that automatically sets up the development environment, including installing all dependencies through Poetry when a Gitpod workspace is initiated.

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide provides detailed instructions on how to use the FinMem-LLM-StockTrading system, including environment setup, running simulations, and utilizing the checkpointing feature. For information about the system architecture, see [System Architecture](#1.1), and for details about the memory system, see [Memory System](#2).

## Environment Setup

Before running simulations, you need to set up your environment properly by configuring environment variables and preparing the Docker container.

### Environment Variables Configuration

FinMem requires environment variables to be set in a `.env` file for API access:

```
OPENAI_API_KEY = "<Your OpenAI Key>"
HF_TOKEN = "<Your HF token>"
```

The `OPENAI_API_KEY` is required regardless of which LLM you use, as the system always uses `text-embedding-ada-002` for embeddings. The `HF_TOKEN` is only needed if using a gated HuggingFace model.

Sources: [README.md:69-72]()

### LLM Model Configuration

FinMem supports multiple LLM backends which are configured in the `config.toml` file:

#### For HuggingFace TGI Models:
```toml
[chat]
model = "tgi"
end_point = "<set your endpoint address>"
tokenization_model_name = "<model name>"
```

#### For OpenAI Models:
```toml
[chat]
model = "gpt-4"
end_point = "https://api.openai.com/v1/chat/completions"
tokenization_model_name = "gpt-4"
```

The repository includes several pre-configured files for different models:
- `config/tsla_tgi_config.toml`
- `config/tsla_gemini_config.toml`
- `config/tsla_gpt_config.toml`
- `config/config.toml`

Sources: [README.md:76-95]()

### Docker Environment

FinMem is designed to run in a Docker container to ensure a consistent environment:

```mermaid
graph TD
    A["Docker Setup Process"] --> B["Build Docker Image"]
    B --> C["Run Docker Container"]
    C --> D["Project Directory Mounted"]
    D --> E["Ready to Run Simulations"]
    
    B -.- F["Dockerfile in .devcontainer/"]
    C -.- G["Mounted Volume Maps Local Files"]
```

To build the Docker image:
```
docker build -t test-finmem finmem/.devcontainer/.
```

To run the container:
```
docker run -it --rm -v $(pwd):/finmem test-finmem bash
```

Sources: [README.md:101-119]()

## Running Simulations

FinMem provides two main command modes for running simulations: `sim` for starting new simulations and `sim-checkpoint` for resuming simulations from a checkpoint.

### Starting a New Simulation

The `sim` command is used to start a new simulation:

```
python run.py sim [OPTIONS]
```

#### Available Options

| Option | Short Flag | Description | Default Value |
|--------|------------|-------------|---------------|
| `--market-data-path` | `-mdp` | Path to the environment data pickle file | `data/06_input/subset_symbols.pkl` |
| `--start-time` | `-st` | Simulation start time | `2022-06-30` (for TSLA) |
| `--end-time` | `-et` | Simulation end time | `2022-10-11` |
| `--run-model` | `-rm` | Run mode: train or test | `train` |
| `--config-path` | `-cp` | Config file path | `config/config.toml` |
| `--checkpoint-path` | `-ckp` | Checkpoint save path | `data/10_checkpoint_test` |
| `--result-path` | `-rp` | Result save path | `data/11_train_result` |
| `--trained-agent-path` | `-tap` | Path to trained agent (test mode only) | None |

Sources: [README.md:126-141]()

### Simulation Workflow

The simulation process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant RunPy as "run.py"
    participant Market as "MarketEnvironment"
    participant Agent as "LLMAgent"
    participant BrainDB as "BrainDB Memory"
    
    User->>RunPy: Execute sim command with options
    RunPy->>Market: Initialize with market data
    RunPy->>Agent: Initialize with config
    
    alt Train Mode
        loop For each trading day
            Market->>Agent: Provide market information
            Agent->>BrainDB: Store information
            Agent->>Agent: Make decisions with future info
            Agent->>BrainDB: Update memory
        end
    else Test Mode
        RunPy->>Agent: Load trained agent
        loop For each trading day
            Market->>Agent: Provide market information
            Agent->>BrainDB: Query relevant memories
            Agent->>Agent: Make trading decisions
            Agent->>Agent: Update portfolio
            Agent->>BrainDB: Update memory
        end
    end
    
    Agent->>RunPy: Return trading performance
    RunPy->>User: Save results
```

FinMem operates in two distinct modes:

1. **Train Mode**: The agent populates its memory with information from the specified time period, using future information to inform its learning process.

2. **Test Mode**: The agent uses the memory built during training along with new incoming information to make trading decisions. This mode requires a pre-trained agent (specified with `--trained-agent-path`).

Sources: [README.md:142-145]()

### Example Usage

Starting a training simulation with default parameters:
```
python run.py sim
```

Starting a test simulation with a trained agent:
```
python run.py sim --run-model test --trained-agent-path data/05_train_model_output
```

Custom date range and configuration:
```
python run.py sim --start-time 2023-01-01 --end-time 2023-06-30 --config-path config/tsla_gpt_config.toml
```

## Checkpointing System

The checkpointing system allows you to save the state of a simulation and resume it later, particularly useful for long-running simulations or when encountering API issues.

### Resuming from a Checkpoint

To resume a simulation from a checkpoint, use the `sim-checkpoint` command:

```
python run.py sim-checkpoint [OPTIONS]
```

#### Available Options

| Option | Short Flag | Description | Default Value |
|--------|------------|-------------|---------------|
| `--checkpoint-path` | `-cp` | Path to the checkpoint | `data/06_train_checkpoint` |
| `--result-path` | `-rp` | Result save path | `data/05_train_model_output` |
| `--config-path` | `-ckp` | Config file path | `config/tsla_config.toml` |
| `--run-model` | `-rm` | Run mode: train or test | `train` |

Sources: [README.md:148-161]()

### Checkpoint Components

The checkpointing system saves the state of both the agent and the market environment:

```mermaid
graph TD
    A["Checkpoint System"] --> B["Agent Checkpoint"]
    A --> C["Market Environment Checkpoint"]
    
    B --> D["BrainDB Memory State"]
    B --> E["Portfolio State"]
    B --> F["Agent Configuration"]
    
    C --> G["Current Market Date"]
    C --> H["Processed Data"]
    C --> I["Market Configuration"]
    
    J["Resuming Process"] --> K["Load Agent State"]
    J --> L["Load Environment State"]
    J --> M["Continue Simulation"]
    
    K -.-> B
    L -.-> C
```

When a simulation is checkpointed, the following components are saved:
- Agent state (BrainDB memory layers, portfolio, configuration)
- Market environment state (current date, processed data, configuration)

Sources: [README.md:148-161]()

### Example Usage

Resuming a training simulation from a checkpoint:
```
python run.py sim-checkpoint --checkpoint-path data/10_checkpoint_test
```

Resuming a test simulation and specifying a result path:
```
python run.py sim-checkpoint --checkpoint-path data/10_checkpoint_test --run-model test --result-path data/12_test_result
```

## Integration with Code Components

The usage process integrates with several key components of the codebase:

```mermaid
graph TD
    A["run.py Main Entry"] --> B["Command Selection"]
    
    B -->|"sim"| C["Start New Simulation"]
    B -->|"sim-checkpoint"| D["Resume from Checkpoint"]
    
    C --> E["MarketEnvironment.reset()"]
    C --> F["LLMAgent initialization"]
    
    D --> G["MarketEnvironment.load_checkpoint()"]
    D --> H["LLMAgent.load_checkpoint()"]
    
    subgraph "Simulation Loop"
        I["MarketEnvironment.step()"]
        J["LLMAgent.step()"]
        K["Record Results"]
        L["Save Checkpoint (Periodic)"]
    end
    
    E --> I
    F --> J
    G --> I
    H --> J
    
    I --> J
    J --> K
    K --> I
    K -.-> L
    L -.-> I
```

The main code components involved in the usage workflow are:
- `run.py`: Main entry point handling command-line arguments and control flow
- `MarketEnvironment`: Manages market data and state
- `LLMAgent`: Handles trading decision making
- `BrainDB`: Memory system that stores and retrieves relevant information

The simulation loop involves repeatedly calling `MarketEnvironment.step()` to advance the market state, followed by `LLMAgent.step()` to process the new information and make trading decisions.

Sources: [README.md:126-161]()

## Common Issues and Troubleshooting

When using FinMem, you might encounter the following common issues:

1. **API Rate Limiting**: OpenAI API may have rate limits that cause exceptions. Use the checkpointing system to resume.

2. **Memory Requirements**: The system can use significant memory, especially with large market datasets. Make sure your Docker container has sufficient resources.

3. **Configuration Issues**: Ensure all required environment variables and configuration parameters are set correctly.

4. **Docker Volume Mounting**: Make sure your local directory is properly mounted to the Docker container to access data and save results.

---

# Page: Running Simulations

# Running Simulations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to run trading simulations with FinMem-LLM-StockTrading using the `run.py` script. It covers how to start simulations, configure parameters, and understand the different simulation modes. For detailed information about saving and resuming simulations, see [Checkpointing](#9.2).

## Simulation Overview

The FinMem system allows users to run simulations of an LLM-based trading agent in a simulated market environment. Simulations can be run in either "train" or "test" mode, each serving a different purpose in the agent's lifecycle.

```mermaid
graph TD
    subgraph "Simulation Process"
        A["run.py"] --> B{"Command Type"}
        B -->|"sim"| C["Start New Simulation"]
        B -->|"sim-checkpoint"| D["Resume from Checkpoint"]
        
        C --> E["Initialize MarketEnvironment"]
        C --> F["Initialize LLMAgent"]
        
        D --> G["Load MarketEnvironment Checkpoint"]
        D --> H["Load LLMAgent Checkpoint"]
        
        E --> I[/"Run Simulation Loop"/]
        F --> I
        G --> I
        H --> I
        
        I --> J["Process Market Data"]
        J --> K["Update Agent Memory"]
        K --> L["Make Trading Decision"]
        L --> M["Record Results"]
        M --> N{"Last Day?"}
        N -->|"No"| J
        N -->|"Yes"| O["Save Final Results"]
    end
```

Sources: [README.md:123-161]()

## Simulation Modes

FinMem supports two distinct simulation modes that serve different purposes in the agent's development lifecycle:

```mermaid
graph LR
    subgraph "Simulation Modes"
        A["run.py sim -rm {mode}"] --> B{"Mode Selection"}
        
        B -->|"train"| C["Training Mode"]
        B -->|"test"| D["Testing Mode"]
        
        C --> E["Populate Agent's Memory"]
        C --> F["Build Trading Knowledge"]
        C --> G["Save Trained Agent"]
        
        D --> H["Use Trained Agent"]
        D --> I["Validate Performance"]
        D --> J["Make Trading Decisions"]
        
        G --> K["Checkpoint/Saved Agent"]
        K --> H
    end
```

### Training Mode

In training mode, the agent processes market data to build its memory and develop trading knowledge. This mode allows the agent to learn from historical data without focusing primarily on performance metrics.

### Testing Mode

In testing mode, a previously trained agent is used to make trading decisions based on new market data. This mode evaluates the agent's performance based on the knowledge acquired during training.

**Important**: When running in test mode, you must provide a path to a trained agent using the `--trained-agent-path` parameter.

Sources: [README.md:143-145]()

## Starting a New Simulation

To start a new simulation, use the `sim` command with the appropriate options:

```
python run.py sim [OPTIONS]
```

### Required Parameters

The following table shows the available parameters for starting a new simulation:

| Parameter | Short Form | Description | Default Value |
|-----------|------------|-------------|---------------|
| `--market-data-path` | `-mdp` | Path to market data | `data/06_input/subset_symbols.pkl` |
| `--start-time` | `-st` | Simulation start date | `2022-06-30` (for TSLA) |
| `--end-time` | `-et` | Simulation end date | `2022-10-11` |
| `--run-model` | `-rm` | Run mode (train/test) | `train` |
| `--config-path` | `-cp` | Configuration file path | `config/config.toml` |
| `--checkpoint-path` | `-ckp` | Checkpoint save directory | `data/10_checkpoint_test` |
| `--result-path` | `-rp` | Results save directory | `data/11_train_result` |
| `--trained-agent-path` | `-tap` | Path to trained agent (test mode only) | None |

Sources: [README.md:123-141]()

### Simulation Workflow

```mermaid
sequenceDiagram
    participant User
    participant run.py as "run.py (Entry Point)"
    participant Market as "MarketEnvironment"
    participant Agent as "LLMAgent"
    participant Memory as "BrainDB"
    participant LLM as "LLM Model"
    
    User->>+run.py: python run.py sim [OPTIONS]
    run.py->>+Market: Initialize with market_data_path
    run.py->>+Agent: Initialize with config_path
    
    loop For each trading day
        Market->>Agent: Provide market_info (date, price, filings, news)
        Agent->>Memory: Store market information
        Agent->>Memory: Query relevant memories
        Memory->>Agent: Return relevant memories
        Agent->>LLM: Request reflection/decision with memories
        LLM->>Agent: Return trading decision
        Agent->>Agent: Update portfolio
        
        alt In training mode
            Agent->>Memory: Store decision outcomes as memory
        end
        
        Agent->>run.py: Report daily results
    end
    
    run.py->>User: Save final results to result_path
```

Sources: [README.md:123-141]()

## Resuming a Simulation from Checkpoint

If a simulation is interrupted, you can resume it from the last checkpoint using the `sim-checkpoint` command:

```
python run.py sim-checkpoint [OPTIONS]
```

### Parameters for Resuming

| Parameter | Short Form | Description | Default Value |
|-----------|------------|-------------|---------------|
| `--checkpoint-path` | `-cp` | Path to the checkpoint directory | `data/06_train_checkpoint` |
| `--result-path` | `-rp` | Results save directory | `data/05_train_model_output` |
| `--config-path` | `-ckp` | Configuration file path | `config/tsla_config.toml` |
| `--run-model` | `-rm` | Run mode (train/test) | `train` |

Sources: [README.md:147-161]()

## Checkpoint System

```mermaid
graph TD
    subgraph "Checkpoint System"
        A["Simulation"] --> B["Checkpoint Creation"]
        B --> C["MarketEnvironment.save_checkpoint()"]
        B --> D["LLMAgent.save_checkpoint()"]
        
        C --> E{"checkpoint_path/"}
        D --> E
        
        E --> F["market_env.pkl"]
        E --> G["agent.pkl"]
        E --> H["brain.pkl"]
        E --> I["portfolio.pkl"]
        
        J["run.py sim-checkpoint"] --> K["Checkpoint Loading"]
        K --> L["MarketEnvironment.load_checkpoint()"]
        K --> M["LLMAgent.load_checkpoint()"]
        
        L --> N["Resume Market State"]
        M --> O["Resume Agent State"]
        
        N --> P["Continue Simulation"]
        O --> P
    end
```

The checkpoint system allows for saving the complete state of both the `MarketEnvironment` and the `LLMAgent` (including its memory and portfolio). This enables resuming simulations from where they were interrupted.

For more detailed information about the checkpoint system, see [Checkpointing](#9.2).

Sources: [README.md:147-161]()

## Example Commands

### Starting a Training Simulation

```bash
python run.py sim --market-data-path data/06_input/subset_symbols.pkl --start-time "2022-06-30" --end-time "2022-10-11" --run-model train --config-path config/config.toml --checkpoint-path data/10_checkpoint_train --result-path data/11_train_result
```

### Starting a Testing Simulation

```bash
python run.py sim --market-data-path data/06_input/subset_symbols.pkl --start-time "2022-10-12" --end-time "2022-12-31" --run-model test --trained-agent-path data/11_train_result --checkpoint-path data/10_checkpoint_test --result-path data/12_test_result
```

### Resuming from Checkpoint

```bash
python run.py sim-checkpoint --checkpoint-path data/10_checkpoint_train --result-path data/11_train_result --config-path config/config.toml --run-model train
```

Sources: [README.md:123-161]()

## Key Configuration Options

The simulation behavior is controlled by configuration files specified with the `--config-path` parameter. Key configuration settings that affect simulation behavior include:

1. LLM model selection and endpoint configuration
2. Agent parameters (character, decision-making style)
3. Memory system settings (memory layers, decay rates)

For more information about configuration options, see [Configuration](#7) and [Memory Configuration](#7.2).

---

# Page: Checkpointing

# Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [puppy/agent.py](puppy/agent.py)
- [puppy/environment.py](puppy/environment.py)

</details>



## Overview

The Checkpointing system in FinMem-LLM-StockTrading enables saving and resuming trading simulations, preserving the complete state of both the agent and market environment. This is crucial for long-running simulations that may be interrupted, and for creating snapshots of trained agents that can be reused for testing or further training.

The checkpointing functionality is implemented in the `LLMAgent` and `MarketEnvironment` classes, and can be accessed through the `run.py` script's `sim-checkpoint` command.

Sources: [README.md:146-161]()

## Checkpointing Architecture

The checkpointing system consists of coordinated save and load operations across multiple components, ensuring the entire simulation state can be restored.

```mermaid
flowchart TB
    subgraph "Checkpoint System"
        CP["Checkpoint Operations"]
        CP -->|"save_checkpoint()"| SA["Save Agent State"]
        CP -->|"save_checkpoint()"| SE["Save Environment State"]
        CP -->|"load_checkpoint()"| LA["Load Agent State"]
        CP -->|"load_checkpoint()"| LE["Load Environment State"]
    end

    subgraph "Agent State Components"
        SA --> SAG["Agent Properties"]
        SA --> SB["BrainDB State"]
        SA --> SP["Portfolio State"]
        SA --> SR["Reflection Results"]
        SB --> SS["Short-term Memory"]
        SB --> SM["Mid-term Memory"]
        SB --> SL["Long-term Memory"]
        SB --> SRE["Reflection Memory"]
    end

    subgraph "Environment State Components"
        SE --> SDS["Date Series"]
        SE --> SDD["Market Data"]
        SE --> SCP["Current Position"]
    end

    subgraph "Command Interface"
        CLI["run.py CLI"]
        CLI -->|"sim-checkpoint"| RS["Resume Simulation"]
        RS --> LA
        RS --> LE
    end
```

Sources: [puppy/agent.py:612-657](), [puppy/environment.py:112-131](), [README.md:146-161]()

## Checkpoint Creation

When a checkpoint is created, the system saves the state of both the agent and the market environment to disk. This involves serializing various objects and storing them in a structured directory layout.

### Agent State Checkpointing

The `LLMAgent.save_checkpoint()` method handles saving the agent's state, including:

1. The agent's configuration parameters (name, character string, etc.)
2. BrainDB memory system state (all memory layers)
3. Portfolio state (holdings, performance metrics)
4. Trading reflection history
5. Memory access counters

```mermaid
flowchart TB
    subgraph "LLMAgent.save_checkpoint(path, force)"
        A1["Create Agent Directory"]
        A2["Create Brain Subdirectory"]
        A3["Save State Dictionary"]
        A4["Call Brain.save_checkpoint()"]
        
        A1 --> A2 --> A3 --> A4
    end
    
    subgraph "State Dictionary Contents"
        S1["agent_name"]
        S2["character_string"]
        S3["top_k"]
        S4["trading_symbol"]
        S5["portfolio"]
        S6["chat_config"]
        S7["reflection_result_series_dict"]
        S8["access_counter"]
    end
    
    A3 --> S1
    A3 --> S2
    A3 --> S3
    A3 --> S4
    A3 --> S5
    A3 --> S6
    A3 --> S7
    A3 --> S8
```

Sources: [puppy/agent.py:612-634]()

### Environment State Checkpointing

The `MarketEnvironment.save_checkpoint()` method serializes the entire environment object, preserving:

1. The date series (trading days)
2. Market data for each day (prices, filings, news)
3. Current position in the simulation

```mermaid
flowchart TB
    subgraph "MarketEnvironment.save_checkpoint(path, force)"
        E1["Create Environment Directory"]
        E2["Serialize Environment Object"]
        E3["Save to File"]
        
        E1 --> E2 --> E3
    end
    
    subgraph "Environment Object Contents"
        EC1["date_series"]
        EC2["date_series_keep"]
        EC3["cur_date"]
        EC4["env_data"]
        EC5["symbol"]
        EC6["start_date"]
        EC7["end_date"]
    end
    
    E2 --> EC1
    E2 --> EC2
    E2 --> EC3
    E2 --> EC4
    E2 --> EC5
    E2 --> EC6
    E2 --> EC7
```

Sources: [puppy/environment.py:112-121]()

## Checkpoint Structure

When a checkpoint is created, the following directory structure is generated:

```
checkpoint_path/
├── agent_name/
│   ├── state_dict.pkl
│   └── brain/
│       └── (BrainDB checkpoint files)
└── env/
    └── env.pkl
```

Sources: [puppy/agent.py:612-634](), [puppy/environment.py:112-121]()

## Checkpoint Restoration

To restore a simulation from a checkpoint, the system loads both the agent and environment states from disk.

### Agent State Restoration

The `LLMAgent.load_checkpoint()` class method:

1. Loads the agent's state dictionary
2. Reconstructs the BrainDB from its checkpoint
3. Creates a new LLMAgent instance
4. Restores the agent's state properties

```mermaid
flowchart TB
    subgraph "LLMAgent.load_checkpoint(path)"
        L1["Load State Dictionary"]
        L2["Load BrainDB from Checkpoint"]
        L3["Create New LLMAgent Instance"]
        L4["Restore Agent State Properties"]
        L5["Return Restored Agent"]
        
        L1 --> L2 --> L3 --> L4 --> L5
    end
    
    subgraph "Restored Properties"
        R1["portfolio"]
        R2["reflection_result_series_dict"]
        R3["access_counter"]
        R4["counter"]
    end
    
    L4 --> R1
    L4 --> R2
    L4 --> R3
    L4 --> R4
```

Sources: [puppy/agent.py:636-657]()

### Environment State Restoration

The `MarketEnvironment.load_checkpoint()` class method:

1. Loads the serialized environment object
2. Updates the simulation_length attribute
3. Returns the restored environment

```mermaid
flowchart TB
    subgraph "MarketEnvironment.load_checkpoint(path)"
        EL1["Load Serialized Environment"]
        EL2["Update simulation_length"]
        EL3["Return Restored Environment"]
        
        EL1 --> EL2 --> EL3
    end
```

Sources: [puppy/environment.py:123-131]()

## Command-Line Usage

The FinMem system provides a command-line interface through the `run.py` script for working with checkpoints:

### Saving Checkpoints

Checkpoints are automatically created during normal simulation runs with the `sim` command by specifying a checkpoint path:

```
python run.py sim --checkpoint-path data/10_checkpoint_test
```

### Resuming from Checkpoints

To resume a simulation from a checkpoint, use the `sim-checkpoint` command:

```
python run.py sim-checkpoint --checkpoint-path data/10_checkpoint_test --result-path data/11_train_result --config-path config/config.toml --run-model train
```

Parameters for the `sim-checkpoint` command:

| Parameter | Flag | Description | Default |
|-----------|------|-------------|---------|
| Checkpoint Path | `-cp` | Path to the saved checkpoint | `data/06_train_checkpoint` |
| Result Path | `-rp` | Path to save results | `data/05_train_model_output` |
| Config Path | `-ckp` | Configuration file path | `config/tsla_config.toml` |
| Run Mode | `-rm` | `train` or `test` mode | `train` |

Sources: [README.md:146-161]()

## Integration with Training and Testing Workflow

Checkpointing integrates with the overall FinMem workflow for both training and testing scenarios.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "run.py CLI"
    participant Agent as "LLMAgent"
    participant Env as "MarketEnvironment"
    participant FS as "File System"

    alt Initial Training Run
        User->>CLI: run.py sim (train mode)
        CLI->>Env: Initialize environment
        CLI->>Agent: Initialize agent
        loop For each trading day
            CLI->>Env: step()
            Env->>Agent: Market data
            Agent->>Agent: Make decisions
            Agent->>Agent: Update memory
        end
        CLI->>Agent: save_checkpoint()
        Agent->>FS: Save agent state
        CLI->>Env: save_checkpoint()
        Env->>FS: Save environment state
    else Resume Training
        User->>CLI: run.py sim-checkpoint (train mode)
        CLI->>FS: Request checkpoint
        FS->>Agent: Load agent state
        FS->>Env: Load environment state
        loop Continue trading days
            CLI->>Env: step()
            Env->>Agent: Market data
            Agent->>Agent: Make decisions
            Agent->>Agent: Update memory
        end
    else Testing with Trained Agent
        User->>CLI: run.py sim (test mode)
        CLI->>FS: Request trained agent checkpoint
        FS->>Agent: Load agent state
        CLI->>Env: Initialize new environment
        loop For each testing day
            CLI->>Env: step()
            Env->>Agent: Market data
            Agent->>Agent: Make decisions (without training)
        end
    end
```

Sources: [README.md:125-161](), [puppy/agent.py:565-610]()

## Implementation Details

### LLMAgent Checkpoint Implementation

The `LLMAgent` class implements checkpointing in two key methods:

1. `save_checkpoint(path, force)` (lines 612-634): Saves agent state to disk
2. `load_checkpoint(path)` (lines 636-657): Restores agent from saved state

Important components saved include:
- Agent configuration parameters
- Portfolio state
- BrainDB memory system
- Trading reflection results
- Memory access counters

### MarketEnvironment Checkpoint Implementation

The `MarketEnvironment` class implements checkpointing in:

1. `save_checkpoint(path, force)` (lines 112-121): Serializes environment state
2. `load_checkpoint(path)` (lines 123-131): Deserializes environment state

The environment checkpoint preserves:
- Date series (trading days)
- Current position in time
- Market data (prices, filings, news)

Sources: [puppy/agent.py:612-657](), [puppy/environment.py:112-131]()

## Best Practices

When working with the checkpointing system, consider the following best practices:

1. **Regular Checkpoints**: For long-running simulations, create checkpoints at regular intervals to minimize data loss in case of interruptions.

2. **Descriptive Checkpoint Paths**: Use meaningful directory names for checkpoints that indicate the model, parameters, and date.

3. **Version Control**: Consider keeping checkpoint directories under version control (excluding the large data files) to track configuration changes.

4. **Checkpoint Verification**: After creating important checkpoints, verify they can be loaded correctly before continuing with further work.

5. **Checkpoint Management**: Implement a cleanup strategy for old checkpoints to manage disk space.

## Related Systems

For information about running complete simulations, see [Running Simulations](#9.1).

For details about the memory system that gets preserved in checkpoints, see [Memory System](#2).

For information about the agent system, see [Agent System](#3).