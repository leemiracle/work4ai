<!-- source: DeepWiki mcp.deepwiki.com · repo sjtu-marl/malib · page 2 Core Concepts · fetched 2026-11-13 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/run_psro.py](examples/run_psro.py)
- [malib/scenarios/marl_scenario.py](malib/scenarios/marl_scenario.py)
- [malib/scenarios/psro_scenario.py](malib/scenarios/psro_scenario.py)

</details>



This document explains the fundamental abstractions and data structures that form the foundation of MALib's architecture. Understanding these core concepts is essential for configuring experiments, extending the framework, and understanding how the system operates.

For information about specific scenario implementations and their execution plans, see [Scenarios](#2.1). For details on the training pipeline and distributed coordination, see [Training Infrastructure](#3). For environment integration specifics, see [Environment Integration](#4).

---

## Fundamental Abstractions

MALib organizes multi-agent reinforcement learning experiments around four primary abstractions that work together to define, execute, and manage training:

### Scenario

A **Scenario** is the top-level abstraction that encapsulates all configuration and orchestration logic for a complete experiment. It defines what environment to use, which algorithms to apply, how to collect data, and when to stop training.

The base `Scenario` class and its concrete implementations serve as the entry point for MALib experiments:

```mermaid
graph TB
    Scenario["Scenario<br/>(Base Class)"]
    MARLScenario["MARLScenario<br/>(Standard MARL)"]
    PSROScenario["PSROScenario<br/>(Population-Based)"]
    
    Scenario --> MARLScenario
    Scenario --> PSROScenario
    
    MARLScenario --> |"inherits"| PSROScenario
    
    subgraph "Configuration Components"
        algorithms["algorithms: Dict<br/>(DQNPolicy, PPOPolicy, etc.)"]
        env_desc["env_description: Dict<br/>(environment metadata)"]
        training_cfg["training_config: Dict<br/>(AgentInterface params)"]
        rollout_cfg["rollout_config: Dict<br/>(data collection params)"]
        stopping["stopping_conditions: Dict<br/>(convergence criteria)"]
    end
    
    Scenario --> algorithms
    Scenario --> env_desc
    Scenario --> training_cfg
    Scenario --> rollout_cfg
    Scenario --> stopping
```

**Sources:** [malib/scenarios/marl_scenario.py:36-83](), [malib/scenarios/psro_scenario.py:45-97](), [examples/run_psro.py:69-100]()

The two main scenario types are:

| Scenario Type | Purpose | Execution Pattern | Use Cases |
|---------------|---------|-------------------|-----------|
| `MARLScenario` | Standard multi-agent RL | Single training loop with concurrent policy updates | Independent learning, cooperative tasks, simple competitive games |
| `PSROScenario` | Population-based training | Iterative best-response training with equilibrium computation | Game-theoretic analysis, finding Nash equilibria, exploitability measurement |

**Sources:** [malib/scenarios/marl_scenario.py:36-83](), [malib/scenarios/psro_scenario.py:45-97]()

### Agent

An **Agent** in MALib is not a single policy, but rather a training interface that manages the lifecycle of one or more policies for a particular runtime agent identity. The `AgentInterface` abstraction handles:

- Policy instantiation and registration
- Communication with `ParameterServer` for weight synchronization
- Data consumption from `OfflineDataset`
- Training coordination via `Trainer` instances

```mermaid
graph TB
    AgentInterface["AgentInterface<br/>(Abstract Base Class)"]
    IndependentAgent["IndependentAgent<br/>(Concrete Implementation)"]
    
    AgentInterface --> IndependentAgent
    
    subgraph "Agent Responsibilities"
        policy_mgmt["Policy Lifecycle<br/>add_policies()"]
        sync["Parameter Sync<br/>sync with ParameterServer"]
        training["Training Coordination<br/>optimize(), step()"]
        data_consume["Data Consumption<br/>consume from OfflineDataset"]
    end
    
    IndependentAgent --> policy_mgmt
    IndependentAgent --> sync
    IndependentAgent --> training
    IndependentAgent --> data_consume
    
    subgraph "Backend Services"
        PS["ParameterServer<br/>(Ray Actor)"]
        ODS["OfflineDataset<br/>(Ray Actor)"]
    end
    
    IndependentAgent -.-> |"get_weights()<br/>set_weights()"| PS
    IndependentAgent -.-> |"start_consumer_pipe()<br/>end_consumer_pipe()"| ODS
```

**Sources:** [examples/run_psro.py:49-52](), Diagram 3 from high-level architecture

The `training_config` dictionary passed to scenarios specifies the agent type and its configuration:

```python
training_config = {
    "type": IndependentAgent,  # Agent class to instantiate
    "trainer_config": {...},   # Algorithm-specific training parameters
    "custom_config": {},        # Additional agent configuration
}
```

**Sources:** [examples/run_psro.py:48-52]()

### Policy

A **Policy** represents a single parameterized strategy for an agent. It encapsulates:

- Neural network architectures (actor, critic, value networks)
- Observation preprocessing logic
- Action distribution sampling
- State dictionaries for serialization

Each policy is an instance of an algorithm-specific class (e.g., `DQNPolicy`, `PPOPolicy`) that inherits from a common `Policy` base class.

```mermaid
graph LR
    Policy["Policy<br/>(Abstract Base)"]
    
    subgraph "Value-Based Policies"
        DQNPolicy["DQNPolicy"]
        QMIXPolicy["QMIXPolicy"]
    end
    
    subgraph "Policy Gradient"
        PPOPolicy["PPOPolicy"]
        A2CPolicy["A2CPolicy"]
    end
    
    subgraph "Actor-Critic"
        SACPolicy["SACPolicy"]
        MAPPOPolicy["MAPPOPolicy"]
    end
    
    Policy --> DQNPolicy
    Policy --> QMIXPolicy
    Policy --> PPOPolicy
    Policy --> A2CPolicy
    Policy --> SACPolicy
    Policy --> MAPPOPolicy
    
    subgraph "Policy Components"
        networks["Neural Networks<br/>(actor, critic, Q-networks)"]
        preprocessor["Preprocessor<br/>(observation processing)"]
        distribution["Distribution<br/>(action sampling)"]
        state["State Dict<br/>(weights, optimizer state)"]
    end
    
    DQNPolicy -.-> networks
    PPOPolicy -.-> networks
    DQNPolicy -.-> preprocessor
    PPOPolicy -.-> preprocessor
    PPOPolicy -.-> distribution
    DQNPolicy -.-> state
```

**Sources:** [examples/run_psro.py:70-76](), Diagram 3 and Diagram 6 from high-level architecture

Policies are paired with algorithm-specific `Trainer` classes that implement the update logic:

| Algorithm | Policy Class | Trainer Class | Training Method |
|-----------|-------------|---------------|-----------------|
| DQN | `DQNPolicy` | `DQNTrainer` | Q-learning with experience replay |
| PPO | `PPOPolicy` | `PPOTrainer` | Clipped surrogate objective |
| MAPPO | `MAPPOPolicy` | `MAPPOTrainer` | Multi-agent PPO with centralized value |
| SAC | `SACPolicy` | `SACTrainer` | Maximum entropy RL |

**Sources:** [examples/run_psro.py:69-76](), Diagram 6 from high-level architecture

### StrategySpec

A **StrategySpec** (Strategy Specification) is a registry and factory for policies belonging to a specific agent. It manages:

- Policy metadata and identification
- Policy sampling probabilities (for population-based methods)
- Policy factory functions for instantiation
- Versioning and tracking of policy populations

```mermaid
graph TB
    StrategySpec["StrategySpec"]
    
    subgraph "StrategySpec Data"
        spec_id["id: str<br/>(unique identifier)"]
        policy_ids["policy_ids: List[str]<br/>(registered policies)"]
        prob_list["prob_list: Dict<br/>(sampling probabilities)"]
        meta_data["meta_data: Dict<br/>(policy metadata)"]
        gen_fn["gen_policy()<br/>(factory function)"]
    end
    
    StrategySpec --> spec_id
    StrategySpec --> policy_ids
    StrategySpec --> prob_list
    StrategySpec --> meta_data
    StrategySpec --> gen_fn
    
    subgraph "Usage Context"
        TrainingManager["TrainingManager<br/>add_policies()"]
        RolloutManager["RolloutWorkerManager<br/>rollout()"]
        PayoffManager["PayoffManager<br/>expand()"]
    end
    
    TrainingManager --> |"creates"| StrategySpec
    RolloutManager --> |"samples from"| StrategySpec
    PayoffManager --> |"tracks"| StrategySpec
```

**Sources:** [malib/scenarios/psro_scenario.py:177-189](), [malib/scenarios/marl_scenario.py:122-136](), Diagram 2 and Diagram 3 from high-level architecture

In PSRO scenarios, the `StrategySpec` maintains probability distributions over policies for equilibrium strategies:

```python
# Example equilibrium stored in StrategySpec
equilibrium = {
    "agent_0": {"policy-0": 0.3, "policy-1": 0.7},
    "agent_1": {"policy-0": 0.5, "policy-1": 0.5}
}
```

**Sources:** [malib/scenarios/psro_scenario.py:159-161](), [malib/scenarios/marl_scenario.py:131-136]()

---

## Configuration Model

MALib uses a hierarchical configuration model where scenarios aggregate multiple configuration dictionaries that control different aspects of the training pipeline:

### Algorithm Specification

The `algorithms` dictionary maps algorithm names to tuples of `(Policy, Trainer, model_config, trainer_config)`:

```mermaid
graph TB
    algorithms["algorithms: Dict[str, Tuple]"]
    
    subgraph "Algorithm Tuple Structure"
        policy_cls["Policy Class<br/>(e.g., DQNPolicy)"]
        trainer_cls["Trainer Class<br/>(e.g., DQNTrainer)"]
        model_cfg["model_config: Dict<br/>(network architecture)"]
        train_cfg["trainer_config: Dict<br/>(hyperparameters)"]
    end
    
    algorithms --> policy_cls
    algorithms --> trainer_cls
    algorithms --> model_cfg
    algorithms --> train_cfg
    
    subgraph "Instantiation Flow"
        AgentInterface["AgentInterface"]
        StrategySpec["StrategySpec"]
        Policy["Policy Instance"]
        Trainer["Trainer Instance"]
    end
    
    AgentInterface --> |"uses algorithms"| StrategySpec
    StrategySpec --> |"gen_policy()"| Policy
    AgentInterface --> |"creates"| Trainer
```

**Sources:** [examples/run_psro.py:69-76]()

Example algorithm specification from `run_psro.py`:

```python
algorithms = {
    "default": (
        DQNPolicy,           # Policy class
        DQNTrainer,          # Trainer class
        {},                  # model_config (empty uses defaults)
        {},                  # trainer_config (empty uses defaults)
    )
}
```

**Sources:** [examples/run_psro.py:69-76]()

### Training Configuration

The `training_config` dictionary specifies how `AgentInterface` instances are created and configured:

| Field | Type | Purpose |
|-------|------|---------|
| `type` | Class | Agent class to instantiate (e.g., `IndependentAgent`) |
| `trainer_config` | Dict | Algorithm hyperparameters (learning rate, batch size, etc.) |
| `custom_config` | Dict | Additional agent-specific configuration |

**Sources:** [examples/run_psro.py:48-52](), [malib/scenarios/marl_scenario.py:60]()

### Rollout Configuration

The `rollout_config` dictionary controls data collection behavior:

| Field | Type | Purpose |
|-------|------|---------|
| `fragment_length` | int | Timesteps collected per rollout thread |
| `max_step` | int | Maximum steps per episode |
| `num_eval_episodes` | int | Episodes for evaluation |
| `num_threads` | int | Parallel rollout threads |
| `num_env_per_thread` | int | Environment instances per thread |
| `batch_mode` | str | Data batching strategy (`"time_step"` or `"episode"`) |
| `inference_server` | str | Inference backend (`"local"`, `"pipe"`, or `"ray"`) |

**Sources:** [examples/run_psro.py:53-66]()

### Stopping Conditions

Both scenarios and individual training/rollout phases use `stopping_conditions` dictionaries to define convergence criteria:

```mermaid
graph TB
    subgraph "Global Stopping"
        global["global_stopping_conditions<br/>(PSROScenario only)"]
        max_iter["max_iteration: int<br/>(PSRO iterations)"]
    end
    
    subgraph "Phase-Specific Stopping"
        phase["stopping_conditions: Dict"]
        training_stop["training: Dict<br/>(training loop)"]
        rollout_stop["rollout: Dict<br/>(data collection)"]
    end
    
    global --> max_iter
    phase --> training_stop
    phase --> rollout_stop
    
    training_stop --> |"max_iteration<br/>max_timesteps"| TrainingManager["TrainingManager"]
    rollout_stop --> |"max_iteration"| RolloutManager["RolloutWorkerManager"]
```

**Sources:** [examples/run_psro.py:93-99](), [malib/scenarios/psro_scenario.py:72]()

---

## Execution Flow

The following diagram shows how core concepts interact during a typical training execution:

```mermaid
sequenceDiagram
    participant User
    participant Scenario
    participant TrainingMgr as "TrainingManager"
    participant RolloutMgr as "RolloutWorkerManager"
    participant Agent as "AgentInterface"
    participant StrategySpec
    
    User->>Scenario: "Instantiate with configs"
    Note over Scenario: "algorithms, training_config,<br/>rollout_config, env_description"
    
    Scenario->>TrainingMgr: "Initialize with algorithms"
    Scenario->>RolloutMgr: "Initialize with env_desc"
    
    TrainingMgr->>Agent: "Create AgentInterface instances"
    Note over Agent: "One per runtime agent identity"
    
    TrainingMgr->>Agent: "add_policies(n)"
    Agent->>StrategySpec: "Create StrategySpec"
    Agent->>StrategySpec: "Register policy IDs"
    StrategySpec-->>Agent: "Return StrategySpec"
    Agent-->>TrainingMgr: "Return strategy_specs Dict"
    
    TrainingMgr->>Agent: "run(data_entrypoints)"
    Note over Agent: "Start training loop"
    
    RolloutMgr->>RolloutMgr: "rollout(strategy_specs)"
    Note over RolloutMgr: "Collect data using policies<br/>from StrategySpecs"
    
    loop "Training Loop"
        Agent->>Agent: "Consume data from OfflineDataset"
        Agent->>Agent: "Update policy via Trainer"
        Agent->>Agent: "Sync weights to ParameterServer"
    end
    
    RolloutMgr-->>Scenario: "Rollout complete"
    TrainingMgr-->>Scenario: "Training complete"
    Scenario-->>User: "Experiment finished"
```

**Sources:** [malib/scenarios/marl_scenario.py:85-160](), [malib/scenarios/psro_scenario.py:118-214]()

### Concept Mapping to Code Entities

This table maps abstract concepts to their concrete implementations in the codebase:

| Concept | Primary Interface | Concrete Classes | Key Methods | File Locations |
|---------|------------------|------------------|-------------|----------------|
| **Scenario** | `Scenario` | `MARLScenario`, `PSROScenario` | `execution_plan()` | [malib/scenarios/]()|
| **Agent** | `AgentInterface` | `IndependentAgent` | `add_policies()`, `run()`, `optimize()` | [malib/agent/]()|
| **Policy** | `Policy` | `DQNPolicy`, `PPOPolicy`, `MAPPOPolicy`, etc. | `compute_action()`, `load_state_dict()` | [malib/rl/]()|
| **Trainer** | `Trainer` | `DQNTrainer`, `PPOTrainer`, `MAPPOTrainer`, etc. | `train()`, `optimize()` | [malib/rl/]()|
| **StrategySpec** | `StrategySpec` | `StrategySpec` | `gen_policy()`, `update_prob_list()` | [malib/common/strategy_spec.py]()|

**Sources:** All subsections above

### Data Flow Through Core Concepts

```mermaid
graph TB
    subgraph "Configuration Phase"
        User["User Code<br/>(run_psro.py)"]
        Scenario["Scenario Instance"]
        configs["Configuration Dicts<br/>(algorithms, training_config,<br/>rollout_config)"]
    end
    
    subgraph "Instantiation Phase"
        TrainingMgr["TrainingManager"]
        RolloutMgr["RolloutWorkerManager"]
        Agents["AgentInterface Instances"]
        Specs["StrategySpec Instances"]
    end
    
    subgraph "Execution Phase"
        Policies["Policy Instances"]
        Trainers["Trainer Instances"]
        Data["Training Data<br/>(trajectories, batches)"]
    end
    
    User --> |"creates"| Scenario
    User --> |"defines"| configs
    Scenario --> |"aggregates"| configs
    
    Scenario --> |"initializes"| TrainingMgr
    Scenario --> |"initializes"| RolloutMgr
    
    TrainingMgr --> |"creates"| Agents
    Agents --> |"registers"| Specs
    
    Specs --> |"generates"| Policies
    Agents --> |"instantiates"| Trainers
    
    RolloutMgr --> |"collects"| Data
    Data --> |"consumed by"| Trainers
    Trainers --> |"updates"| Policies
```

**Sources:** [examples/run_psro.py:85-102](), [malib/scenarios/marl_scenario.py:85-160](), [malib/scenarios/psro_scenario.py:118-214]()

The core concepts work together to provide a clean separation of concerns:

- **Scenarios** define the overall experiment structure and orchestration logic
- **Agents** manage policy lifecycle and training processes
- **Policies** encapsulate learnable behaviors and neural networks
- **StrategySpecs** track policy populations and sampling distributions
- **Configuration dictionaries** parameterize all aspects of the system without requiring code changes

This design enables researchers to conduct complex multi-agent experiments by simply composing configuration dictionaries, while the framework handles distributed execution, synchronization, and coordination automatically.

**Sources:** [README.md:12](), Diagram 1 from high-level architecture

---

