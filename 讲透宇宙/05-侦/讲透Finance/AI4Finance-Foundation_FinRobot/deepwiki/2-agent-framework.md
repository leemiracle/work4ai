<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinRobot · page 2 Agent Framework · fetched 2026-11-12 -->

# Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/multi_factor_agents.py](experiments/multi_factor_agents.py)
- [experiments/quantitative_investment_group_config.json](experiments/quantitative_investment_group_config.json)
- [finrobot/agents/agent_library.py](finrobot/agents/agent_library.py)
- [finrobot/agents/workflow.py](finrobot/agents/workflow.py)
- [finrobot/toolkits.py](finrobot/toolkits.py)

</details>



This page documents the Agent Framework of FinRobot, which provides the foundation for creating, configuring, and orchestrating AI agents for financial tasks. The framework offers various agent configurations and workflow patterns to support different use cases, from simple single-agent workflows to complex multi-agent collaborations.

For information about how agents integrate with data sources, see [Financial Data Sources](#3). For details on the agent execution workflow and scheduler, see [Agent Workflow System](#1.3).

## Architecture Overview

The Agent Framework is built on top of [AutoGen](https://github.com/microsoft/autogen), extending its capabilities with specialized components for financial applications. The framework is organized into three main layers:

1.  **Core Components**: Base agent class, workflow abstractions, and utilities.
2.  **Agent Types**: Single-agent and multi-agent workflow implementations.
3.  **Configuration Layer**: Predefined agent profiles and dynamic configuration options.

```mermaid
flowchart TD
    subgraph "Core Components"
        [FinRobot]
        [Toolkits]
        [Utils]
    end

    subgraph "Agent Types"
        direction TB
        [SingleAssistantBase]
        [SingleAssistant]
        [SingleAssistantRAG]
        [SingleAssistantShadow]
        
        [MultiAssistantBase]
        [MultiAssistant]
        [MultiAssistantWithLeader]
        
        [SingleAssistantBase] --> [SingleAssistant]
        [SingleAssistant] --> [SingleAssistantRAG]
        [SingleAssistant] --> [SingleAssistantShadow]
        
        [MultiAssistantBase] --> [MultiAssistant]
        [MultiAssistantBase] --> [MultiAssistantWithLeader]
    end

    subgraph "Configuration Layer"
        [library]
        [CustomConfigs]
        [ToolkitConfig]
    end

    [FinRobot] --> [SingleAssistantBase]
    [FinRobot] --> [MultiAssistantBase]
    
    [library] --> [FinRobot]
    [CustomConfigs] --> [FinRobot]
    [ToolkitConfig] --> [Toolkits]
    
    [Toolkits] --> [FinRobot]
    [Utils] --> [SingleAssistant]
    [Utils] --> [MultiAssistant]
```

Sources: [finrobot/agents/workflow.py:22-102](), [finrobot/agents/workflow.py:103-167](), [finrobot/agents/workflow.py:267-469](), [finrobot/agents/agent_library.py:5-82](), [finrobot/toolkits.py:22-52]()

## Core Components

### FinRobot Base Agent

The `FinRobot` class is the foundation of the Agent Framework, extending AutoGen's `AssistantAgent` [finrobot/agents/workflow.py:22-22]() with additional capabilities for financial applications. It serves as the base class for all agent implementations.

```mermaid
classDiagram
    class AssistantAgent {
        +name: str
        +system_message: str
        +llm_config: dict
    }
    class FinRobot {
        +toolkits: list
        +__init__(agent_config, system_message, toolkits, proxy)
        +_preprocess_config(config)
        +register_proxy(proxy)
    }
    AssistantAgent <|-- FinRobot
```

Key features of the `FinRobot` class:
- **Agent Configuration**: Can be initialized with a string identifier matched against the `library` [finrobot/agents/workflow.py:33-37]() or a dictionary configuration.
- **Toolkit Integration**: Supports registration of specialized financial tools via `register_toolkits` [finrobot/agents/workflow.py:100-100]().
- **Profile Management**: The `_preprocess_config` method processes agent responsibilities and creates structured system messages [finrobot/agents/workflow.py:60-97]().

Sources: [finrobot/agents/workflow.py:22-102]()

### Toolkit Registration

The toolkit system allows agents to access various financial data sources and utilities. Tools are registered to agents and executed through a proxy agent.

```mermaid
flowchart LR
    ["FinRobot"] -- "Calls" --> ["Registered Tool"]
    ["Registered Tool"] -- "Executes" --> ["UserProxyAgent"]
    ["UserProxyAgent"] -- "Returns Result" --> ["FinRobot"]
    
    ["register_toolkits"] -- "Registers" --> ["FinRobot"]
    
    subgraph "Available Toolkits"
        ["FinnHubUtils"]
        ["YFinanceUtils"]
        ["FMPUtils"]
        ["CodingUtils"]
    end
    
    ["FinnHubUtils"] --> ["register_toolkits"]
    ["YFinanceUtils"] --> ["register_toolkits"]
    ["FMPUtils"] --> ["register_toolkits"]
    ["CodingUtils"] --> ["register_toolkits"]
```

Sources: [finrobot/toolkits.py:22-52](), [finrobot/agents/workflow.py:99-100](), [finrobot/agents/agent_library.py:41-47]()

## Agent Types

The framework provides two main categories of agent workflows: Single-Assistant and Multi-Assistant.

### Single-Assistant Workflows

Single-Assistant workflows involve one AI assistant interacting with a `UserProxyAgent`. For details, see [Single Assistant Workflows](#2.1).

- **SingleAssistant**: Standard assistant that interacts directly with the user proxy [finrobot/agents/workflow.py:125-168]().
- **SingleAssistantRAG**: Extends `SingleAssistant` with Retrieval-Augmented Generation capabilities using `get_rag_function` [finrobot/agents/workflow.py:169-209]().
- **SingleAssistantShadow**: Implements a "shadow agent" pattern where an internal assistant handles complex reasoning via nested chats [finrobot/agents/workflow.py:211-259]().

Sources: [finrobot/agents/workflow.py:103-259]()

### Multi-Assistant Workflows

Multi-Assistant workflows involve multiple agents working together to solve complex tasks. For details, see [Multi-Assistant Workflows](#2.2).

- **MultiAssistant (Group Chat)**: Creates a group conversation where multiple agents interact using AutoGen's `GroupChat` [finrobot/agents/workflow.py:317-360]().
- **MultiAssistantWithLeader**: Implements a hierarchical structure where a leader agent coordinates specialized assistants [finrobot/agents/workflow.py:362-469]().

Sources: [finrobot/agents/workflow.py:269-469]()

## Agent Configurations and Library

The framework includes a `library` of predefined agent configurations [finrobot/agents/agent_library.py:5-81]() that can be used to quickly initialize agents with specific capabilities and personas.

### Agent Library

The agent library provides ready-to-use configurations for various financial roles:

| Agent Name | Description | Toolkits (Examples) |
| :--- | :--- | :--- |
| `Market_Analyst` | Financial market analyzer | `FinnHubUtils`, `YFinanceUtils` [finrobot/agents/agent_library.py:42-45]() |
| `Expert_Investor` | Report generator | `FMPUtils`, `ReportLabUtils`, `ReportChartUtils` [finrobot/agents/agent_library.py:72-77]() |
| `Data_Analyst` | Adept at analyzing data using Python | - [finrobot/agents/agent_library.py:11-13]() |
| `Software_Developer` | Python programming expertise | - [finrobot/agents/agent_library.py:7-9]() |

Sources: [finrobot/agents/agent_library.py:5-82]()

## RAG Integration

FinRobot supports Retrieval-Augmented Generation to allow agents to process private or vast document sets like SEC filings. For details, see [RAG Integration](#2.3).

- **RetrieveUserProxyAgent**: Used to handle retrieval tasks.
- **get_rag_function**: A helper that creates a RAG tool and its associated assistant [finrobot/agents/workflow.py:197-197]().

Sources: [finrobot/agents/workflow.py:169-209](), [finrobot/functional/rag.py]()

## Integration with Other Systems

The Agent Framework integrates with other components of the FinRobot platform:

1.  **Data Sources**: Agents access market data via `FinnHubUtils`, `YFinanceUtils`, and `FMPUtils` [finrobot/agents/agent_library.py:42-45]().
2.  **Analysis Tools**: Agents utilize specialized functional modules like `ReportChartUtils` and `ReportAnalysisUtils` for report generation [finrobot/agents/agent_library.py:76-77]().
3.  **Coding Utilities**: `CodingUtils` provides file management and code modification tools [finrobot/toolkits.py:57-79]().

Sources: [finrobot/agents/agent_library.py:41-78](), [finrobot/toolkits.py:54-82]()

## Conclusion

The Agent Framework provides a flexible foundation for building AI-powered financial agents. Its modular design supports a wide range of use cases, from simple single-agent tasks to complex multi-agent collaborations. By leveraging the framework's capabilities, developers can quickly create specialized financial assistants with access to various data sources and analysis tools.

For more detailed information about specific components:
- Single Assistant implementations: [Single Assistant Workflows](#2.1)
- Multi-Agent implementations: [Multi-Assistant Workflows](#2.2)
- RAG integration: [RAG Integration](#2.3)

---

