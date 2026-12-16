<!-- source: DeepWiki mcp.deepwiki.com · repo pipiku915/FinMem-LLM-StockTrading · page 1 FinMem-LLM-StockTrading Overview · fetched 2026-11-12 -->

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

