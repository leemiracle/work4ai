<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · page 4 Simulation Framework · fetched 2026-11-13 -->

# Simulation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/__init__.py](agentverse/__init__.py)
- [agentverse/agents/__init__.py](agentverse/agents/__init__.py)
- [agentverse/agents/tasksolving_agent/__init__.py](agentverse/agents/tasksolving_agent/__init__.py)
- [agentverse/environments/__init__.py](agentverse/environments/__init__.py)
- [agentverse/environments/simulation_env/basic.py](agentverse/environments/simulation_env/basic.py)
- [agentverse/environments/simulation_env/prisoner_dilemma.py](agentverse/environments/simulation_env/prisoner_dilemma.py)
- [agentverse/environments/simulation_env/reflection.py](agentverse/environments/simulation_env/reflection.py)
- [agentverse/environments/simulation_env/rules/__init__.py](agentverse/environments/simulation_env/rules/__init__.py)
- [agentverse/environments/simulation_env/rules/base.py](agentverse/environments/simulation_env/rules/base.py)
- [agentverse/message.py](agentverse/message.py)
- [agentverse/tasks/__init__.py](agentverse/tasks/__init__.py)

</details>



The Simulation Framework is a core component of AgentVerse that enables multi-agent interaction simulations. This framework allows users to create and run simulation scenarios where multiple AI agents can converse, interact, and collaborate in controlled environments with defined rules. Unlike the [Task-Solving Framework](#3), which focuses on problem-solving with specialized roles, the Simulation Framework emphasizes realistic agent interactions in various scenarios.

## Overview

The Simulation Framework provides infrastructure for:
- Setting up simulation environments with customizable rules
- Managing multiple agents with different capabilities
- Controlling turn-taking, visibility, and message passing
- Tracking simulation state and progression

```mermaid
graph TD
    subgraph "Simulation Framework"
        Simulation["Simulation Class"] --> |orchestrates| Environment["Simulation Environment"]
        Environment --> |contains| SimAgents["Simulation Agents"]
        Environment --> |applies| SimRules["Simulation Rules"]
        
        SimRules --> |includes| Order["Order Component"]
        SimRules --> |includes| Visibility["Visibility Component"]
        SimRules --> |includes| Selector["Selector Component"]
        SimRules --> |includes| Updater["Updater Component"]
        SimRules --> |includes| Describer["Describer Component"]
        
        SimAgents --> |generate| Messages["Messages"]
        Environment --> |processes| Messages
    end
```

Sources:
- [agentverse/__init__.py:16-17]()
- [agentverse/environments/simulation_env/basic.py:20-102]()
- [agentverse/environments/simulation_env/rules/base.py:31-99]()

## Architecture

The Simulation Framework centers around the `Simulation` class that manages the entire simulation process. This class works with environment classes, agent classes, and rule components to create a structured interaction system.

### Class Structure

```mermaid
classDiagram
    class Simulation {
        +run()
    }
    
    class BaseEnvironment {
        +agents: List[BaseAgent]
        +rule: Rule
        +max_turns: int
        +cnt_turn: int
        +last_messages: List[Message]
        +rule_params: Dict
        +step()
        +reset()
        +is_done()
    }
    
    class SimulationRule {
        +order: BaseOrder
        +visibility: BaseVisibility
        +selector: BaseSelector
        +updater: BaseUpdater
        +describer: BaseDescriber
        +get_next_agent_idx()
        +update_visible_agents()
        +select_message()
        +update_memory()
        +get_env_description()
        +reset()
    }
    
    class BaseAgent {
        +name: str
        +memory: BaseMemory
        +step()
        +astep()
        +reset()
    }
    
    class Message {
        +content: Any
        +sender: str
        +receiver: Set[str]
        +sender_agent: object
        +tool_response: List[Tuple]
    }
    
    Simulation --> BaseEnvironment: uses
    BaseEnvironment --> BaseAgent: contains
    BaseEnvironment --> SimulationRule: applies
    BaseEnvironment --> Message: processes
    BaseAgent --> Message: generates
```

Sources:
- [agentverse/__init__.py:16]()
- [agentverse/environments/base.py]() (referenced but not provided)
- [agentverse/environments/simulation_env/basic.py:20-102]()
- [agentverse/environments/simulation_env/rules/base.py:31-99]()
- [agentverse/message.py:7-12]()

## Simulation Environments

The framework provides various environment implementations, each tailored for specific simulation scenarios.

### Environment Types

| Environment | Description | Key Features |
|-------------|-------------|--------------|
| `BasicEnvironment` | A simple environment for agent conversations | Turn-based agent interactions, basic rule application |
| `ReflectionEnvironment` | Environment for Observation-Planning-Reflection | Time-tracking features, reflective reasoning support |
| `PokemonEnvironment` | Game-like environment simulating Pokemon interactions | Game mechanics, character interactions |
| `PrisonerDilemmaEnvironment` | Environment for the Prisoner's Dilemma scenario | Special agent handling for the dilemma scenario |
| `SdeTeamEnvironment` | Software development team simulation | Role-based team interactions |

Sources:
- [agentverse/environments/__init__.py:11-16]()
- [agentverse/environments/simulation_env/basic.py:20-102]()
- [agentverse/environments/simulation_env/reflection.py:23-129]()
- [agentverse/environments/simulation_env/prisoner_dilemma.py:16-49]()

### Environment Workflow

The core simulation logic is implemented in the `step()` method of environment classes:

```mermaid
sequenceDiagram
    participant E as Environment
    participant R as Rule
    participant A as Agents
    
    E->>R: get_next_agent_idx()
    R-->>E: agent_ids
    
    E->>R: get_env_description()
    R-->>E: env_descriptions
    
    E->>A: astep(env_descriptions)
    A-->>E: messages
    
    E->>R: select_message(messages)
    R-->>E: selected_messages
    
    E->>E: print_messages()
    
    E->>R: update_memory()
    E->>R: update_visible_agents()
    
    E->>E: cnt_turn += 1
```

Sources:
- [agentverse/environments/simulation_env/basic.py:57-84]()
- [agentverse/environments/simulation_env/reflection.py:71-106]()

## Rules System

The Rules System is a crucial part that controls agent interactions and environment dynamics. It's composed of five key components:

### Rule Components

1. **Order**: Controls the turn-taking mechanism, determining which agents act next
2. **Visibility**: Manages which agents can observe each other
3. **Selector**: Filters and selects messages that are processed by the environment
4. **Updater**: Handles updates to agent memories based on messages
5. **Describer**: Generates environment descriptions for each agent

```mermaid
graph TD
    SimRule["SimulationRule"] --> Order["Order Component"]
    SimRule --> Visibility["Visibility Component"]
    SimRule --> Selector["Selector Component"]
    SimRule --> Updater["Updater Component"]
    SimRule --> Describer["Describer Component"]
    
    Order --> |"get_next_agent_idx()"| Sequence["Sequential/Random/Custom order"]
    Visibility --> |"update_visible_agents()"| VisibilityControl["Controls who sees whom"]
    Selector --> |"select_message()"| MessageFiltering["Filters messages"]
    Updater --> |"update_memory()"| MemoryUpdates["Updates agent memories"]
    Describer --> |"get_env_description()"| EnvInfo["Generates environment info"]
```

Sources:
- [agentverse/environments/simulation_env/rules/base.py:31-99]()
- [agentverse/environments/__init__.py:3-8]()

## Simulation Agents

The framework uses several specialized agent types designed for simulation scenarios:

| Agent Type | Description |
|------------|-------------|
| `ConversationAgent` | Basic agent that can engage in dialogue |
| `ToolAgent` | Agent that can use tools to interact with the environment |
| `ReflectionAgent` | Agent with reflection capabilities for improved reasoning |
| `PrisonerAgent` | Specialized agent for the Prisoner's Dilemma scenario |
| `PoliceAgent` | Counterpart to the Prisoner agent in the Dilemma scenario |

Sources:
- [agentverse/agents/__init__.py:7-14]()

## Message System

Agents communicate via `Message` objects, which contain:

- **content**: The actual message content
- **sender**: Identifier of the sending agent
- **receiver**: Set of recipient agent identifiers
- **sender_agent**: Reference to the sender agent object
- **tool_response**: Any responses from tool usage

Messages are processed by the environment's rule system to control visibility and delivery.

Sources:
- [agentverse/message.py:7-12]()

## Simulation Execution Flow

The typical flow of a simulation involves:

1. **Initialization**: Setting up agents, environment, and rules
2. **Execution**: Running the simulation for a specified number of turns
3. **Termination**: Ending the simulation when conditions are met

```mermaid
graph TD
    subgraph "Simulation Execution"
        Init["Initialize Simulation"] --> Config["Configure Environment & Agents"]
        Config --> Rules["Set up Rules"]
        Rules --> Run["Run Simulation"]
        
        Run --> |"step()"| AgentSelection["Select Agents to Act"]
        AgentSelection --> EnvDescription["Generate Environment Descriptions"]
        EnvDescription --> AgentAction["Agents Generate Messages"]
        AgentAction --> MessageSelection["Select Valid Messages"]
        MessageSelection --> MemoryUpdate["Update Agent Memories"]
        MemoryUpdate --> VisibilityUpdate["Update Agent Visibility"]
        VisibilityUpdate --> CheckComplete["Check if Simulation Complete"]
        
        CheckComplete -->|"Not Done"| AgentSelection
        CheckComplete -->|"Done"| End["End Simulation"]
    end
```

Sources:
- [agentverse/__init__.py:16-24]()
- [agentverse/environments/simulation_env/basic.py:57-101]()

## Configuration

Simulations are typically configured using YAML configuration files that specify:

- Agent properties (name, role, capabilities)
- Environment type and parameters
- Rule components and their parameters
- Simulation parameters (max turns, etc.)

The configuration is processed by the initialization system to create the appropriate instances of agents, environments, and rules.

Sources:
- [agentverse/__init__.py:17-24]()
- [agentverse/environments/simulation_env/basic.py:41-55]()
- [agentverse/environments/simulation_env/reflection.py:54-69]()

## Integration with Other Systems

The Simulation Framework integrates with other AgentVerse components:

- **Memory System**: Agents use various memory types to store and retrieve information
- **LLM Integration**: Agents leverage language models for generating responses
- **Registry System**: Components are registered and instantiated through the registry pattern

For more details on built-in simulations, see [Built-in Simulations](#4.2) and [Creating Custom Simulations](#4.3).

Sources:
- [agentverse/__init__.py:1-24]()
- [agentverse/agents/__init__.py:2-4]()
- [agentverse/environments/__init__.py:1-5]()

---

