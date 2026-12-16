<!-- source: DeepWiki mcp.deepwiki.com · repo carla-rl-gym/carla-rl · page 3 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/__init__.py](client/__init__.py)
- [client/action_utils.py](client/action_utils.py)
- [client/agents/__init__.py](client/agents/__init__.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the CARLA RL framework, explaining how the client-server model operates and how different system components interact to enable reinforcement learning experiments in the CARLA autonomous driving simulator. The architecture follows a layered design with clear separation between the RL agent logic, CARLA communication layer, and experiment management systems.

For detailed information about specific RL agents, see [Reinforcement Learning Agents](#4). For CARLA communication details, see [CARLA Integration](#5). For experiment configuration, see [Configuration Management](#7).

## Overall System Architecture

The CARLA RL framework implements a client-server architecture where the RL training process runs as a client that communicates with the CARLA simulation server via TCP connections. The system is designed with modular components that can be independently configured and extended.

### High-Level Component Overview

```mermaid
graph TB
    subgraph "Training Process"
        TrainScript["train.py<br/>Main Training Loop"]
        ArgsParser["arguments.py<br/>CLI Configuration"]
        YamlConfig["YAML Configs<br/>Algorithm Parameters"]
    end
    
    subgraph "Agent Layer"
        AgentRegistry["agents.__init__<br/>Agent Imports"]
        A2CAgent["A2CCarla<br/>Actor-Critic Agent"]
        PPOAgent["PPOCarla<br/>Policy Optimization"]
        ForwardAgent["ForwardCarla<br/>Baseline Agent"]
    end
    
    subgraph "Action Processing Layer"
        ActionConverter["CarlaActionsConverter<br/>action_utils.py"]
        VehicleControl["VehicleControl<br/>CARLA Control Commands"]
    end
    
    subgraph "Communication Layer"
        CarlaClient["CarlaClient<br/>TCP Communication"]
        ProtocolBuffers["carla_server_pb2<br/>Message Definitions"]
    end
    
    subgraph "CARLA Simulator"
        SimulationEngine["CARLA Server<br/>Physics & Rendering"]
    end
    
    TrainScript --> ArgsParser
    TrainScript --> YamlConfig
    TrainScript --> AgentRegistry
    
    AgentRegistry --> A2CAgent
    AgentRegistry --> PPOAgent
    AgentRegistry --> ForwardAgent
    
    A2CAgent --> ActionConverter
    PPOAgent --> ActionConverter
    ForwardAgent --> ActionConverter
    
    ActionConverter --> VehicleControl
    VehicleControl --> CarlaClient
    CarlaClient --> ProtocolBuffers
    ProtocolBuffers --> SimulationEngine
```

Sources: [client/agents/__init__.py:1-4](), [client/action_utils.py:7-51]()

## Component Relationships and Interfaces

### Agent Framework Integration

The agent framework provides a unified interface for different RL algorithms while maintaining algorithm-specific implementations. All agents interact with CARLA through the same action conversion pipeline.

```mermaid
classDiagram
    class AgentModule {
        <<client.agents.__init__>>
        +ForwardCarla
        +A2CCarla  
        +PPOCarla
    }
    
    class CarlaActionsConverter {
        <<action_utils.py>>
        +action_type: str
        +discrete_actions: list
        +get_action_space()
        +action_to_control()
    }
    
    class VehicleControl {
        <<carla.client>>
        +throttle: float
        +brake: float
        +steer: float
    }
    
    class ActionSpace {
        <<gym.spaces>>
        +Discrete
        +Box
    }
    
    AgentModule --> CarlaActionsConverter
    CarlaActionsConverter --> VehicleControl
    CarlaActionsConverter --> ActionSpace
```

Sources: [client/agents/__init__.py:1-4](), [client/action_utils.py:7-51]()

### Action Processing Pipeline

The action processing system converts between RL agent outputs and CARLA vehicle control commands. The `CarlaActionsConverter` class supports two action types: discrete (`carla-original`) and continuous action spaces.

| Action Type | Space Type | Description | Control Mapping |
|-------------|------------|-------------|-----------------|
| `carla-original` | Discrete(13) | Predefined action set | Fixed throttle/steer combinations |
| `continuous` | Box(3) | Continuous control | Direct throttle/brake/steer mapping |

#### Action Space Configuration

The `CarlaActionsConverter` class in [client/action_utils.py:7-51]() defines two distinct action spaces:

**Discrete Actions (`carla-original`)**:
- 13 predefined actions covering throttle and steering combinations
- Actions include: no-op, left/right steering, various throttle levels
- Speed-limited throttle application (max 30 km/h for acceleration)

**Continuous Actions**:
- 3-dimensional action space: `[throttle, brake, steer]`
- Throttle and brake: `[0.0, 1.0]`
- Steering: `[-1.0, 1.0]`
- Direct mapping with clamping for safety

Sources: [client/action_utils.py:18-27](), [client/action_utils.py:29-51]()

## Data Flow Architecture

### Training Loop Data Flow

The system follows a structured data flow pattern during training episodes, with clear interfaces between each layer.

```mermaid
sequenceDiagram
    participant TrainingScript as "train.py"
    participant Agent as "RL Agent"
    participant ActionConverter as "CarlaActionsConverter"
    participant CarlaClient as "CarlaClient"
    participant CarlaServer as "CARLA Server"
    
    TrainingScript->>CarlaClient: "Connect to simulator"
    CarlaClient->>CarlaServer: "TCP Connection"
    
    loop "Training Episode"
        CarlaServer->>CarlaClient: "Sensor Data + Measurements"
        CarlaClient->>Agent: "Observations"
        Agent->>Agent: "Policy Forward Pass"
        Agent->>ActionConverter: "Raw Action Output"
        
        alt "Discrete Actions"
            ActionConverter->>ActionConverter: "discrete_actions[action]"
        else "Continuous Actions"
            ActionConverter->>ActionConverter: "Clamp values"
        end
        
        ActionConverter->>CarlaClient: "VehicleControl"
        CarlaClient->>CarlaServer: "Control Commands"
        
        opt "Learning Step"
            Agent->>Agent: "Update Policy"
        end
    end
```

Sources: [client/action_utils.py:29-51]()

### Action Conversion Details

The action conversion process implements safety constraints and speed-dependent control logic:

**Speed-Limited Throttle** ([client/action_utils.py:38-42]()):
- Monitors vehicle forward speed via `last_measurements.player_measurements.forward_speed`
- Applies throttle only when speed < 30 km/h for discrete actions
- Prevents excessive acceleration in discrete action mode

**Continuous Action Clamping** ([client/action_utils.py:44-47]()):
- Enforces action bounds: throttle/brake ∈ [0,1], steer ∈ [-1,1]
- Uses `min(max())` pattern for robust boundary enforcement

Sources: [client/action_utils.py:38-47]()

## Extensibility and Modularity

### Agent Registration System

The agent system uses a centralized import mechanism in [client/agents/__init__.py:1-4]() that enables easy addition of new RL algorithms:

```python
from .forward_agent import ForwardCarla
from .a2c import *
from .ppo import *
```

This design allows new agents to be added by:
1. Implementing the agent in a new module
2. Adding the import to `__init__.py`
3. Configuring the agent in YAML files

### Action Space Extensibility

The `CarlaActionsConverter` class supports extension through the `action_type` parameter, allowing new action spaces to be added without modifying existing agent code. The converter acts as an abstraction layer between RL algorithms and CARLA's control interface.

Sources: [client/agents/__init__.py:1-4](), [client/action_utils.py:9-11]()

## Key Architectural Principles

1. **Separation of Concerns**: RL logic, action processing, and CARLA communication are cleanly separated
2. **Algorithm Agnostic**: The action conversion layer works with any RL algorithm that produces compatible outputs
3. **Configuration Driven**: Action spaces and agent selection are configurable without code changes
4. **Type Safety**: Action conversion includes validation and clamping for robust operation
5. **Performance Oriented**: Direct action mapping minimizes computational overhead in the control loop

The architecture enables researchers to focus on RL algorithm development while providing a stable, well-tested interface to the CARLA simulator.

Sources: [client/action_utils.py:7-51](), [client/agents/__init__.py:1-4]()

---

