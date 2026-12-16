<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/tasksolving_env/rules/executor/tool_using.py](agentverse/environments/tasksolving_env/rules/executor/tool_using.py)
- [agentverse/llms/__init__.py](agentverse/llms/__init__.py)
- [agentverse/llms/base.py](agentverse/llms/base.py)
- [agentverse/llms/openai.py](agentverse/llms/openai.py)
- [agentverse/llms/utils/llm_server_utils.py](agentverse/llms/utils/llm_server_utils.py)
- [agentverse/llms/utils/token_counter.py](agentverse/llms/utils/token_counter.py)
- [agentverse/memory/chat_history.py](agentverse/memory/chat_history.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)
- [agentverse_command/main_simulation_gui.py](agentverse_command/main_simulation_gui.py)
- [documentation/index.html](documentation/index.html)
- [documentation/style.css](documentation/style.css)
- [imgs/agentverse](imgs/agentverse)
- [imgs/docs/Python-virtual-env.png](imgs/docs/Python-virtual-env.png)
- [imgs/docs/environmentKeys.png](imgs/docs/environmentKeys.png)
- [imgs/docs/prisoner_env.png](imgs/docs/prisoner_env.png)
- [imgs/docs/simulations.png](imgs/docs/simulations.png)
- [imgs/docs/ts_env.png](imgs/docs/ts_env.png)
- [requirements.txt](requirements.txt)
- [scripts/evaluate_responsegen.py](scripts/evaluate_responsegen.py)

</details>



AgentVerse is a framework designed to facilitate the deployment of multiple large language model (LLM) based agents in various applications. It provides two primary frameworks: **task-solving** and **simulation**. The task-solving framework enables multiple agents to collaborate and solve complex tasks, while the simulation framework allows users to set up custom environments for observing behaviors among multiple agents or for interactive scenarios.

This page provides a high-level overview of the AgentVerse system architecture, key components, and how they interact. For more detailed information about specific components, please refer to their dedicated wiki pages:
- For details on setting up AgentVerse, see [Installation & Setup](#1.1)
- For a quick tutorial, see [Quickstart Guide](#1.2)
- For specific components, see [Core Architecture](#2)
- For task-solving specifics, see [Task-Solving Framework](#3)
- For simulation specifics, see [Simulation Framework](#4)

## System Architecture

The AgentVerse framework is built with modularity and extensibility in mind. Its architecture allows for components to be reused, extended, and swapped as needed for different applications.

### High-Level Architecture

```mermaid
graph TD
    User[User] --> |Uses| CLI[Command Line Tools]
    User --> |Interacts with| GUI[Web GUI]
    
    CLI --> AgentVerse
    GUI --> AgentVerse
    
    subgraph "AgentVerse Core"
        AgentVerse[AgentVerse Framework] --> |Contains| Simulation[Simulation Framework]
        AgentVerse --> |Contains| TaskSolving[Task-Solving Framework]
        
        Simulation --> |Uses| SimAgents[Simulation Agents]
        TaskSolving --> |Uses| TSAgents[Task-Solving Agents]
        
        SimAgents --> |Use| Memory
        TSAgents --> |Use| Memory
        
        SimAgents --> |Use| LLM[Language Models]
        TSAgents --> |Use| LLM
        
        Simulation --> |Uses| SimEnv[Simulation Environments]
        TaskSolving --> |Uses| TaskEnv[Task Environments]
        
        SimEnv --> |Apply| Rules[Environment Rules]
        TaskEnv --> |Apply| Rules
        
        Initialization[Initialization System] --> |Configures| SimAgents
        Initialization --> |Configures| TSAgents
        Initialization --> |Configures| SimEnv
        Initialization --> |Configures| TaskEnv
        Initialization --> |Configures| LLM
        Initialization --> |Configures| Memory
        
        Config[Configuration System] --> Initialization
    end
    
    LLM --> |Connects to| ExternalLLM[External LLM Services]
```

The diagram above illustrates the primary components of the AgentVerse system. Users interact with the framework through either the command-line interface or GUI. The core of the system consists of two main frameworks (simulation and task-solving), each utilizing agents, environments, language models, and memory components. The initialization system configures all components based on user-defined configurations.

Sources: [README.md:47-56](), [README.md:52-60]()

### Registry Pattern Implementation

AgentVerse employs a registry pattern throughout the system to enable dynamic component creation and management.

```mermaid
graph TD
    subgraph "Registry System"
        agent_registry[Agent Registry]
        env_registry[Environment Registry]
        llm_registry[LLM Registry]
        memory_registry[Memory Registry]
        output_parser_registry[Output Parser Registry]
        memory_manipulator_registry[Memory Manipulator Registry]
    end
    
    agent_registry --> |Registers| BaseAgent
    env_registry --> |Registers| BaseEnvironment
    llm_registry --> |Registers| BaseLLM
    memory_registry --> |Registers| BaseMemory
    output_parser_registry --> |Registers| OutputParser
    memory_manipulator_registry --> |Registers| BaseMemoryManipulator
    
    subgraph "Concrete Implementations"
        BaseAgent --> ConversationAgent
        BaseAgent --> ToolAgent
        BaseAgent --> ReflectionAgent
        BaseAgent --> RoleAssignerAgent
        BaseAgent --> CriticAgent
        BaseAgent --> SolverAgent
        
        BaseEnvironment --> BasicEnvironment
        BaseEnvironment --> ReflectionEnvironment
        BaseEnvironment --> PokemonEnvironment
        BaseEnvironment --> PrisonerDilemmaEnvironment
        
        BaseLLM --> OpenAIChat
        BaseLLM --> LocalLLM
        
        BaseMemory --> ChatHistoryMemory
        BaseMemory --> SummaryMemory
        BaseMemory --> SdeTeamMemory
        BaseMemory --> VectorStoreMemory
    end
    
    Initialization[Initialization System] --> |Uses| agent_registry
    Initialization --> |Uses| env_registry
    Initialization --> |Uses| llm_registry
    Initialization --> |Uses| memory_registry
    Initialization --> |Uses| output_parser_registry
    Initialization --> |Uses| memory_manipulator_registry
```

Each component type has a dedicated registry that manages its concrete implementations. Registries act as factories for creating instances of components, allowing dynamic loading and configuration without tightly coupled dependencies.

Sources: [agentverse/agents/__init__.py:1-21](), [agentverse/environments/__init__.py:1-18](), [agentverse/llms/__init__.py:1-41]()

## Agent System

Agents are the core actors in the AgentVerse system. Each agent is powered by an LLM and can interact with environments, use tools, and maintain memory.

### Agent Types and Hierarchy

```mermaid
classDiagram
    BaseAgent <|-- SimulationAgent
    BaseAgent <|-- TaskSolvingAgent
    
    SimulationAgent <|-- ConversationAgent
    SimulationAgent <|-- ToolAgent
    SimulationAgent <|-- ReflectionAgent
    SimulationAgent <|-- PrisonerAgent
    SimulationAgent <|-- PoliceAgent
    
    TaskSolvingAgent <|-- RoleAssignerAgent
    TaskSolvingAgent <|-- CriticAgent
    TaskSolvingAgent <|-- EvaluatorAgent
    TaskSolvingAgent <|-- SolverAgent
    TaskSolvingAgent <|-- ManagerAgent
    TaskSolvingAgent <|-- ExecutorAgent
    
    class BaseAgent {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +memory_manipulator: BaseMemoryManipulator
        +step()
        +astep()
        +reset()
        +add_message_to_memory()
    }
    
    class SimulationAgent {
        +respond()
    }
    
    class TaskSolvingAgent {
        +solve_task()
    }
```

The agent system is organized in a hierarchical structure starting with the `BaseAgent` class, which defines common attributes and methods. It branches into two main categories:

1. **Simulation Agents**: Designed for interactive environments where agents communicate and perform actions.
2. **Task-Solving Agents**: Specialized for collaborative problem-solving, each with specific roles.

Sources: [agentverse/agents/__init__.py:1-21]()

## Environment System

Environments in AgentVerse provide the context and rules for agent interactions. They control how agents communicate, observe, and act.

### Environment and Rules Structure

```mermaid
graph TD
    BaseEnvironment[BaseEnvironment] --> |has| Agents[Agents]
    BaseEnvironment --> |applies| BaseRule[BaseRule]
    
    BaseRule --> |includes| Describer[Describer]
    BaseRule --> |includes| Order[Order]
    BaseRule --> |includes| Selector[Selector]
    BaseRule --> |includes| Updater[Updater]
    BaseRule --> |includes| Visibility[Visibility]
    
    BaseEnvironment -.-> SimulationEnv[Simulation Environments]
    BaseEnvironment -.-> TaskSolvingEnv[Task-Solving Environments]
    
    SimulationEnv --> BasicEnvironment[BasicEnvironment]
    SimulationEnv --> ReflectionEnvironment[ReflectionEnvironment]
    SimulationEnv --> PokemonEnvironment[PokemonEnvironment]
    SimulationEnv --> PrisonerDilemmaEnvironment[PrisonerDilemmaEnvironment]
    
    TaskSolvingEnv --> TaskBasicEnvironment[TaskBasicEnvironment]
    
    BaseRule -.-> SimulationRule[SimulationRule]
    BaseRule -.-> TasksolvingRule[TasksolvingRule]
    
    TasksolvingRule --> |includes| RoleAssigner[RoleAssigner]
    TasksolvingRule --> |includes| DecisionMaker[DecisionMaker]
    TasksolvingRule --> |includes| Executor[Executor]
    TasksolvingRule --> |includes| Evaluator[Evaluator]
```

Environments abstract the interaction logic into five rule components:

1. **Describer**: Provides a description of the environment for each agent
2. **Order**: Defines the order in which agents take actions
3. **Selector**: Filters responses to select valid messages
4. **Updater**: Updates agent memories with relevant information
5. **Visibility**: Maintains which agents can see each other

This modular approach allows for easy customization of environments to fit different scenarios.

Sources: [agentverse/environments/__init__.py:1-18]()

## Memory System

The memory system enables agents to retain information across interactions and provides mechanisms for summarizing and retrieving past conversations.

### Memory Architecture

```mermaid
classDiagram
    BaseMemory <|-- ChatHistoryMemory
    BaseMemory <|-- SummaryMemory
    BaseMemory <|-- SdeTeamMemory
    BaseMemory <|-- VectorStoreMemory
    
    class BaseMemory {
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
    }
    
    class ChatHistoryMemory {
        -messages: List[Message]
        -summary: str
        +add_message(messages: List[Message])
        +to_string(add_sender_prefix: bool) : str
        +to_messages(my_name: str, start_index: int) : List[dict]
        +reset()
        +trim_messages()
        +update_running_summary()
    }
    
    class SummaryMemory {
        -llm: BaseLLM
        -messages: List[Message]
        -buffer: str
        -recursive: bool
        -prompt_template: str
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
        -update_buffer(new_message: str)
    }
    
    BaseAgent --> |has| BaseMemory
    BaseMemory --> |stores| Message
```

The memory system provides various memory implementations:

1. **ChatHistoryMemory**: Stores raw conversation history
2. **SummaryMemory**: Maintains a condensed summary of conversations
3. **SdeTeamMemory**: Specialized memory for software development teams
4. **VectorStoreMemory**: Stores and retrieves information using vector embeddings

Memory components help agents maintain context across turns and provide efficient access to relevant past information.

Sources: [agentverse/memory/chat_history.py:1-240]()

## LLM Integration

AgentVerse integrates with various language models, including OpenAI's GPT models and local models like Llama and Vicuna.

### LLM System Architecture

```mermaid
graph TD
    BaseLLM[BaseLLM] --> |extends| BaseChatModel[BaseChatModel]
    BaseLLM --> |extends| BaseCompletionModel[BaseCompletionModel]
    
    BaseChatModel --> |implements| OpenAIChat[OpenAIChat]
    OpenAIChat --> |configures| ModelArgs[OpenAIChatArgs]
    
    OpenAIChat --> |supports| GPT35[gpt-3.5-turbo]
    OpenAIChat --> |supports| GPT4[gpt-4]
    OpenAIChat --> |supports| AzureOpenAI[Azure OpenAI]
    OpenAIChat --> |supports| VLLM[vLLM]
    OpenAIChat --> |supports| LocalLLM[Local Models]
    
    LLMRegistry[LLM Registry] --> |registers| OpenAIChat
    LLMRegistry --> |registers| OtherModels[Other Models]
    
    LocalLLM --> |includes| Llama[Llama models]
    LocalLLM --> |includes| Vicuna[Vicuna models]
    
    Agent --> |uses| BaseLLM
    Environment --> |uses| BaseLLM
```

The LLM system provides a unified interface for different language models:

1. **OpenAI Models**: Direct integration with GPT-3.5, GPT-4, and Azure OpenAI
2. **Local Models**: Support for locally hosted models via FastChat and vLLM
3. **Model Registry**: Dynamic registration of model implementations

The system handles token counting, prompt construction, and response parsing, abstracting these details from the rest of the framework.

Sources: [agentverse/llms/openai.py:1-516](), [agentverse/llms/__init__.py:1-41](), [agentverse/llms/base.py:1-47](), [agentverse/llms/utils/token_counter.py:1-66]()

## Command-Line and GUI Interfaces

AgentVerse provides both command-line and graphical user interfaces for running simulations and task-solving scenarios.

### CLI Usage

The command-line interface provides several commands:
- `agentverse-simulation`: Run a simulation scenario
- `agentverse-simulation-gui`: Run a simulation with a web interface
- `agentverse-tasksolving`: Run a task-solving scenario
- `agentverse-benchmark`: Run benchmarks on task-solving agents

### GUI Interface

The GUI provides an interactive web interface for simulation scenarios:

```mermaid
sequenceDiagram
    participant User
    participant GUI
    participant AgentVerse
    participant Agents
    
    User->>GUI: Launch simulation
    GUI->>AgentVerse: Initialize simulation
    AgentVerse->>Agents: Create and configure agents
    
    loop Simulation
        User->>GUI: Input (optional)
        GUI->>AgentVerse: Process step
        AgentVerse->>Agents: Get next actions
        Agents->>AgentVerse: Return responses
        AgentVerse->>GUI: Update display
        GUI->>User: Show agent interactions
    end
```

The interfaces allow users to run simulations and task-solving scenarios with minimal configuration, providing an accessible entry point to the framework.

Sources: [agentverse_command/main_simulation_gui.py:1-32](), [README.md:291-315](), [README.md:329-350]()

## Framework Extensibility

AgentVerse is designed to be extended with custom agents, environments, memory systems, and LLM integrations. The registry pattern allows for easy registration of new components, while the hierarchical class structure provides clear extension points.

### Custom Component Implementation

To create a custom component:
1. Inherit from the appropriate base class (BaseAgent, BaseEnvironment, etc.)
2. Implement required methods
3. Register the component with the appropriate registry

This approach allows users to tailor the framework to their specific needs while leveraging the existing infrastructure.

Sources: [README.md:219-242](), [README.md:329-350]()

---

