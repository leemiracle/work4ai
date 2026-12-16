<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/agents/base.py](agentverse/agents/base.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/base.py](agentverse/environments/base.py)
- [agentverse/environments/tasksolving_env/basic.py](agentverse/environments/tasksolving_env/basic.py)
- [agentverse/environments/tasksolving_env/rules/base.py](agentverse/environments/tasksolving_env/rules/base.py)
- [agentverse/initialization.py](agentverse/initialization.py)
- [agentverse/simulation.py](agentverse/simulation.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)
- [agentverse/tasksolving.py](agentverse/tasksolving.py)
- [agentverse/utils.py](agentverse/utils.py)

</details>



The Core Architecture section outlines the fundamental design and structure of the AgentVerse framework. This document explains how the system is organized, the key components that make it up, and the patterns used throughout the codebase.

For information on how to use the framework, see [Overview](#1) and [Quickstart Guide](#1.2). For detailed information about specific subsystems, refer to the dedicated pages: [Registry System](#2.1), [Agent System](#2.2), [Environment System](#2.3), [Memory System](#2.4), and [LLM Integration](#2.6).

## High-Level Architecture Overview

AgentVerse is built around two main execution paths: Simulation and Task-Solving, both sharing the same foundational components but serving different purposes:

1. **Simulation Framework**: Enables multi-agent interaction scenarios where agents engage in conversations and interactions in simulated environments.

2. **Task-Solving Framework**: Facilitates collaborative problem-solving with multiple agents working together to solve complex tasks.

The diagram below illustrates the key components and their relationships:

```mermaid
graph TD
    subgraph "Core Architecture"
        Registry["Registry System"] --> Init["Initialization System"]
        Init --> Components["Component Creation"]
        Components --> |Creates| Agent["Agents"]
        Components --> |Creates| Env["Environments"]
        Components --> |Creates| Mem["Memory"]
        Components --> |Creates| LLM["Language Models"]
        
        Agent --> |Uses| LLM
        Agent --> |Uses| Mem
        Agent --> |Uses| Parser["Output Parsers"]
        
        Env --> |Contains| Agent
        Env --> |Applies| Rules["Environment Rules"]
        
        subgraph "Execution Paths"
            Simulation["Simulation Framework"]
            TaskSolving["Task-Solving Framework"]
        end
        
        Env --> Simulation
        Env --> TaskSolving
    end
```

Sources: [agentverse/initialization.py:1-122](), [agentverse/simulation.py:1-61](), [agentverse/tasksolving.py:1-92]()

## Registry Pattern

A central architectural pattern in AgentVerse is the Registry pattern, which enables dynamic component management and extensibility. Each component type has a dedicated registry that acts as a factory for building component instances.

```mermaid
classDiagram
    class Registry {
        +name: str
        +register(name: str, cls: Type)
        +build(name: str, **kwargs): Object
    }
    
    Registry -- agent_registry
    Registry -- env_registry
    Registry -- llm_registry
    Registry -- memory_registry
    Registry -- output_parser_registry
    Registry -- memory_manipulator_registry
    
    agent_registry --> BaseAgent
    env_registry --> BaseEnvironment
    llm_registry --> BaseLLM
    memory_registry --> BaseMemory
    output_parser_registry --> OutputParser
    memory_manipulator_registry --> BaseMemoryManipulator
```

Each registry is responsible for maintaining a mapping of component names to their implementations, allowing the system to instantiate components dynamically based on configuration.

Sources: [agentverse/agents/__init__.py:1-22](), [agentverse/environments/__init__.py:1-19]()

## Component Initialization Flow

The initialization system is responsible for dynamically creating and configuring all components based on YAML configuration files. The flow is as follows:

```mermaid
sequenceDiagram
    participant User
    participant YAML as "YAML Config"
    participant Init as "Initialization System"
    participant Registries as "Component Registries"
    participant Instances as "Component Instances"
    
    User->>YAML: Creates configuration
    YAML->>Init: Loaded via prepare_task_config()
    Init->>Registries: Requests component creation
    Registries->>Instances: Instantiates components
    Init->>Instances: Configures components
    Instances->>User: Ready-to-use environment
```

The `initialization.py` module provides functions to load different components:
- `load_llm()`: Creates LLM instances
- `load_memory()`: Creates memory instances
- `load_memory_manipulator()`: Creates memory manipulator instances
- `load_environment()`: Creates environment instances
- `load_agent()`: Creates agent instances

Sources: [agentverse/initialization.py:29-67]()

## Agent Architecture

Agents are the core actors in the system that interact with environments and perform tasks. The agent architecture follows a class hierarchy with a common base class and specialized implementations:

```mermaid
classDiagram
    class BaseAgent {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +memory_manipulator: BaseMemoryManipulator
        +step(): Message
        +astep(): Message
        +reset(): void
        +add_message_to_memory(messages): void
    }
    
    BaseAgent <|-- "SimulationAgent"
    BaseAgent <|-- "TaskSolvingAgent"
    
    SimulationAgent <|-- "ConversationAgent"
    SimulationAgent <|-- "ToolAgent"
    SimulationAgent <|-- "ReflectionAgent"
    SimulationAgent <|-- "PrisonerAgent"
    SimulationAgent <|-- "PoliceAgent"
    
    TaskSolvingAgent <|-- "RoleAssignerAgent"
    TaskSolvingAgent <|-- "CriticAgent"
    TaskSolvingAgent <|-- "EvaluatorAgent"
    TaskSolvingAgent <|-- "SolverAgent"
    TaskSolvingAgent <|-- "ManagerAgent"
    TaskSolvingAgent <|-- "ExecutorAgent"
```

The `BaseAgent` provides common functionality required by all agents:
- Language model integration (`llm`)
- Memory management (`memory` and `memory_manipulator`)
- Output parsing (`output_parser`)
- Message handling and response generation

Sources: [agentverse/agents/base.py:1-117](), [agentverse/agents/__init__.py:1-22]()

## Environment Architecture

Environments provide the context in which agents operate. They control agent interactions, apply rules, and manage the overall simulation or task-solving process:

```mermaid
classDiagram
    class BaseEnvironment {
        +agents: List[BaseAgent]
        +rule: BaseRule
        +max_turns: int
        +cnt_turn: int
        +last_messages: List[Message]
        +rule_params: Dict
        +step(): List[Message]
        +reset(): void
        +report_metrics(): void
        +is_done(): bool
    }
    
    BaseEnvironment <|-- "SimulationEnvironments"
    BaseEnvironment <|-- "TaskSolvingEnvironments"
    
    SimulationEnvironments <|-- "BasicEnvironment(Sim)"
    SimulationEnvironments <|-- "ReflectionEnvironment"
    SimulationEnvironments <|-- "PokemonEnvironment"
    SimulationEnvironments <|-- "PrisonerDilemmaEnvironment"
    SimulationEnvironments <|-- "SdeTeamEnvironment"
    
    TaskSolvingEnvironments <|-- "BasicEnvironment(Task)"
    
    class BaseRule {
    }
    
    BaseRule <|-- "SimulationRule"
    BaseRule <|-- "TasksolvingRule"
    
    BaseEnvironment --> BaseRule
```

Each environment:
- Contains a collection of agents
- Applies rules that govern agent interactions
- Manages the simulation or task-solving process through steps
- Tracks the progress of the simulation or task

The rules system within environments controls:
- How agents are ordered and selected to act
- What information agents can see (visibility)
- How the environment state is updated after agent actions
- How the environment is described to agents

Sources: [agentverse/environments/base.py:1-59](), [agentverse/environments/tasksolving_env/basic.py:1-145](), [agentverse/environments/tasksolving_env/rules/base.py:1-182]()

## Rules System

The rules system is a crucial part of the environment architecture that governs how agents interact and how the environment evolves:

```mermaid
graph TD
    subgraph "Rules System"
        BaseRule["BaseRule"]
        TasksolvingRule["TasksolvingRule"]
        SimulationRule["SimulationRule"]
        
        BaseRule --> SimulationRule
        BaseRule --> TasksolvingRule
        
        TasksolvingRule --> RoleAssigner["RoleAssigner"]
        TasksolvingRule --> DecisionMaker["DecisionMaker"]
        TasksolvingRule --> Executor["Executor"]
        TasksolvingRule --> Evaluator["Evaluator"]
    end
```

For task-solving environments, the rules system comprises four main components:
1. **RoleAssigner**: Assigns roles to agents based on the task
2. **DecisionMaker**: Facilitates the decision-making process among agents
3. **Executor**: Executes the final solution produced by agents
4. **Evaluator**: Evaluates the quality of the solution and execution

For simulation environments, the rules govern:
1. **Describer**: How the environment is described to agents
2. **Order**: The order in which agents act
3. **Selector**: Which agents are selected to act
4. **Updater**: How the environment state is updated
5. **Visibility**: What information agents can see

Sources: [agentverse/environments/tasksolving_env/rules/base.py:28-182]()

## Memory System

The memory system allows agents to store and retrieve information, enabling them to maintain context across interactions:

```mermaid
classDiagram
    class BaseMemory {
        +add_message(messages: List[Message])
        +to_string(): str
        +reset()
    }
    
    BaseMemory <|-- ChatHistoryMemory
    BaseMemory <|-- SummaryMemory
    BaseMemory <|-- SdeTeamMemory
    BaseMemory <|-- VectorStoreMemory
    
    class ChatHistoryMemory {
        -messages: List[Message]
        -summary: str
        +add_message(messages: List[Message])
        +to_string(add_sender_prefix: bool): str
        +to_messages(my_name: str, start_index: int): List[dict]
        +reset()
        +trim_messages(current_message_chain, model, history)
        +update_running_summary(new_events, model, max_summary_length)
    }
    
    class SummaryMemory {
        -llm: BaseLLM
        -messages: List[Message]
        -buffer: str
        -recursive: bool
        -prompt_template: str
        +add_message(messages: List[Message])
        +to_string(): str
        +reset()
        -update_buffer(new_message: str)
    }
    
    class Message {
        +content: str
        +sender: str
        +receiver: str
    }
    
    BaseAgent --> BaseMemory: has
    BaseMemory --> Message: stores
```

Different memory implementations provide various strategies for storing and retrieving agent interactions:
- **ChatHistoryMemory**: Stores a raw history of messages
- **SummaryMemory**: Maintains a summary of past interactions
- **SdeTeamMemory**: Specialized for software development team simulations
- **VectorStoreMemory**: Enables semantic retrieval using vector embeddings

Sources: [agentverse/agents/base.py:25-26]()

## Execution Flows

AgentVerse supports two main execution flows:

### Simulation Flow

```mermaid
sequenceDiagram
    participant User
    participant Simulation
    participant Environment
    participant Agents
    
    User->>Simulation: create(task_config)
    Simulation->>Environment: initialize
    Environment->>Agents: initialize
    
    loop Until environment is done
        User->>Simulation: run() or next()
        Simulation->>Environment: step()
        Environment->>Agents: step()
        Agents->>Environment: return messages
        Environment->>Simulation: return messages
        Simulation->>User: return messages
    end
```

Sources: [agentverse/simulation.py:14-61]()

### Task-Solving Flow

```mermaid
sequenceDiagram
    participant User
    participant TaskSolving
    participant Environment
    participant Agents
    
    User->>TaskSolving: create(task_config)
    TaskSolving->>Environment: initialize
    Environment->>Agents: initialize
    
    loop Until environment is done or success
        User->>TaskSolving: run()
        TaskSolving->>Environment: step(advice, previous_plan)
        
        Environment->>Agents: role_assign()
        Agents->>Environment: return roles
        
        Environment->>Agents: decision_making()
        Agents->>Environment: return plan
        
        Environment->>Agents: execute()
        Agents->>Environment: return result
        
        Environment->>Agents: evaluate()
        Agents->>Environment: return score and advice
        
        Environment->>TaskSolving: return result, advice, plan, logs, success
        TaskSolving->>User: return plan, result, logs
    end
```

Sources: [agentverse/tasksolving.py:16-92](), [agentverse/environments/tasksolving_env/basic.py:45-109]()

## Configuration System

The configuration system uses YAML files to define agent properties, environment settings, and other parameters:

```mermaid
graph TD
    Config["YAML Configuration"] --> |Loaded by| PrepareConfig["prepare_task_config()"]
    PrepareConfig --> AgentConfig["Agent Configurations"]
    PrepareConfig --> EnvConfig["Environment Configuration"]
    
    AgentConfig --> |Creates| Agents["Agent Instances"]
    AgentConfig --> |Configures| LLM["LLM Instances"]
    AgentConfig --> |Configures| Memory["Memory Instances"]
    AgentConfig --> |Configures| OutputParser["Output Parser Instances"]
    
    EnvConfig --> |Creates| Environment["Environment Instance"]
    
    Agents --> Environment
```

The `prepare_task_config()` function in `initialization.py` is responsible for loading and processing the configuration files. It:
1. Loads the YAML configuration
2. Processes agent configurations (memory, LLM, tools, output parser)
3. Configures the environment
4. Returns the complete task configuration

Sources: [agentverse/initialization.py:70-121]()

## Summary

The AgentVerse Core Architecture provides a flexible framework for deploying multiple LLM-based agents in various applications. Its key components:

1. **Registry System**: Enables dynamic component management and extensibility
2. **Agent System**: Provides a hierarchy of agents for different purposes
3. **Environment System**: Controls agent interactions and applies rules
4. **Memory System**: Enables agents to maintain context across interactions
5. **Rules System**: Governs how agents interact and how the environment evolves
6. **Configuration System**: Allows easy configuration of all components

This architecture supports two main execution paths:
- **Simulation Framework**: For multi-agent interaction scenarios
- **Task-Solving Framework**: For collaborative problem-solving

For more details on specific components, refer to the dedicated pages: [Registry System](#2.1), [Agent System](#2.2), [Environment System](#2.3), [Memory System](#2.4), and [LLM Integration](#2.6).

---

