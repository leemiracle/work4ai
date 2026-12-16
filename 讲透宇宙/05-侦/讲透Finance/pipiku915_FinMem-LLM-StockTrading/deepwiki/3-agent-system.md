<!-- source: DeepWiki mcp.deepwiki.com · repo pipiku915/FinMem-LLM-StockTrading · page 3 Agent System · fetched 2026-11-12 -->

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

