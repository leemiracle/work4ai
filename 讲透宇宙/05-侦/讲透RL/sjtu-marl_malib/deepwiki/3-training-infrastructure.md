<!-- source: DeepWiki mcp.deepwiki.com · repo sjtu-marl/malib · page 3 Training Infrastructure · fetched 2026-11-13 -->

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/imgs/dashboard.png](docs/imgs/dashboard.png)
- [docs/source/deployment.rst](docs/source/deployment.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/run_psro.py](examples/run_psro.py)
- [malib/agent/agent_interface.py](malib/agent/agent_interface.py)
- [malib/runner.py](malib/runner.py)
- [malib/scenarios/psro_scenario.py](malib/scenarios/psro_scenario.py)

</details>



## Purpose and Scope

This document describes MALib's training infrastructure, which orchestrates the lifecycle of multi-agent reinforcement learning experiments from initialization to completion. The training infrastructure encompasses the orchestration layer that coordinates training tasks, manages distributed resources, and integrates with backend services.

This page provides an overview of the training pipeline and its core components. For specific topics, see:
- Runner initialization and scenario execution: [Runner and Orchestration](#3.1)
- Ray cluster architecture and resource management: [Distributed Execution with Ray](#3.2)
- Parameter synchronization methods (BSP, ASP, BAP): [Synchronization Strategies](#3.3)
- Policy Space Response Oracle implementation: [PSRO Algorithm](#3.4)

For information about agent-policy abstractions, see [Agents and Policies](#2.2). For backend service details, see [Parameter Server](#6.1) and [Offline Dataset](#6.2).

---

## Training Pipeline Overview

MALib's training infrastructure follows a hierarchical architecture where the `Runner` serves as the entry point, scenarios define experiment configurations, and managers coordinate distributed training actors.

```mermaid
graph TB
    USER["User Script<br/>(run_psro.py)"]
    RUNNER["Runner<br/>malib.runner.run()"]
    SCENARIO["Scenario Instance<br/>(PSROScenario/MARLScenario)"]
    EXEC_PLAN["Execution Plan Function<br/>psro_scenario.execution_plan()"]
    
    subgraph "Backend Services (Ray Actors)"
        PARAM_SERVER["ParameterServer<br/>settings.PARAMETER_SERVER_ACTOR"]
        OFFLINE_DS["OfflineDataset<br/>settings.OFFLINE_DATASET_ACTOR"]
    end
    
    subgraph "Manager Layer"
        TRAIN_MGR["TrainingManager<br/>agent.manager.TrainingManager"]
        ROLLOUT_MGR["RolloutWorkerManager<br/>rollout.manager.RolloutWorkerManager"]
        PAYOFF_MGR["PayoffManager<br/>common.payoff_manager.PayoffManager"]
    end
    
    subgraph "Worker Layer (Ray Actors)"
        AGENT_ACTORS["Agent Actors<br/>AgentInterface instances"]
        ROLLOUT_WORKERS["Rollout Workers<br/>RolloutWorker instances"]
    end
    
    USER --> RUNNER
    RUNNER --> SCENARIO
    RUNNER --> PARAM_SERVER
    RUNNER --> OFFLINE_DS
    SCENARIO --> EXEC_PLAN
    EXEC_PLAN --> TRAIN_MGR
    EXEC_PLAN --> ROLLOUT_MGR
    EXEC_PLAN --> PAYOFF_MGR
    TRAIN_MGR --> AGENT_ACTORS
    ROLLOUT_MGR --> ROLLOUT_WORKERS
    AGENT_ACTORS -.sync.-> PARAM_SERVER
    AGENT_ACTORS -.consume.-> OFFLINE_DS
    ROLLOUT_WORKERS -.store.-> OFFLINE_DS
    ROLLOUT_WORKERS -.pull.-> PARAM_SERVER
```

**Sources:** [malib/runner.py:1-102](), [examples/run_psro.py:1-103](), [malib/scenarios/psro_scenario.py:118-215]()

---

## Core Components

### Runner

The `run()` function in [malib/runner.py:60-102]() serves as the main entry point for all training experiments. It performs three critical tasks:

1. **Ray Cluster Initialization**: Connects to an existing Ray cluster or creates a local instance
2. **Backend Server Setup**: Starts `ParameterServer` and `OfflineDataset` actors
3. **Scenario Execution**: Routes to the appropriate execution plan based on scenario type

| Component | Ray Configuration | Purpose |
|-----------|------------------|---------|
| `ParameterServer` | `num_cpus=1, max_concurrency=100` | Centralized weight storage |
| `OfflineDataset` | `num_cpus=0, max_concurrency=100` | Experience replay buffer |

The runner attempts to connect to an active Ray cluster at the dashboard port 8265 [malib/runner.py:74](), falling back to local initialization if no cluster is detected.

**Sources:** [malib/runner.py:60-102](), [malib/runner.py:34-57]()

---

### Scenario and Execution Plans

Scenarios encapsulate experiment configurations and define execution plans that orchestrate the training loop. The two primary scenario types are:

- **`MARLScenario`**: Standard multi-agent reinforcement learning
- **`PSROScenario`**: Policy Space Response Oracle algorithm with equilibrium computation

```mermaid
graph LR
    SCENARIO["Scenario Configuration"]
    EXEC_PLAN["execution_plan() function"]
    MANAGERS["Manager Instantiation"]
    LOOP["Training Loop"]
    
    subgraph "Scenario Contents"
        ALG["algorithms: Dict"]
        ENV["env_description: Dict"]
        TRAIN_CFG["training_config: Dict"]
        ROLLOUT_CFG["rollout_config: Dict"]
        STOP["stopping_conditions: Dict"]
    end
    
    SCENARIO --> EXEC_PLAN
    ALG --> MANAGERS
    ENV --> MANAGERS
    TRAIN_CFG --> MANAGERS
    ROLLOUT_CFG --> MANAGERS
    EXEC_PLAN --> MANAGERS
    MANAGERS --> LOOP
```

The execution plan function (e.g., `psro_scenario.execution_plan()`) instantiates manager objects and implements the training loop logic. In PSRO, this includes best-response training, payoff evaluation, and equilibrium computation [malib/scenarios/psro_scenario.py:118-215]().

**Sources:** [malib/scenarios/psro_scenario.py:45-97](), [malib/scenarios/psro_scenario.py:118-215](), [examples/run_psro.py:85-101]()

---

### TrainingManager

The `TrainingManager` is responsible for instantiating and coordinating agent training actors. It creates Ray actors from `AgentInterface` implementations based on the scenario configuration.

**Key Responsibilities:**
- Group environment agents into runtime IDs using `agent_mapping_func`
- Instantiate agent actors with appropriate resource allocations
- Coordinate training tasks across multiple agents
- Manage policy lifecycle (creation, training, evaluation)

**Sources:** [malib/scenarios/psro_scenario.py:126-137](), [examples/run_psro.py:49-52]()

---

### AgentInterface

`AgentInterface` [malib/agent/agent_interface.py:54-397]() is the abstract base class for agent training actors. Each agent actor:

1. Manages a `StrategySpec` that maintains policy metadata and sampling probabilities
2. Owns a `Trainer` instance for the selected algorithm (e.g., `DQNTrainer`, `PPOTrainer`)
3. Maintains local policy instances in `self._policies`
4. Connects to backend services for parameter synchronization and data consumption

```mermaid
graph TB
    AGENT["AgentInterface Actor"]
    STRATEGY_SPEC["StrategySpec<br/>self._strategy_spec"]
    TRAINER["Trainer<br/>self._trainer"]
    POLICIES["Policy Instances<br/>self._policies"]
    
    subgraph "Backend Integration"
        PS["ParameterServer<br/>self._parameter_server"]
        ODS["OfflineDataset<br/>self._offline_dataset"]
    end
    
    AGENT --> STRATEGY_SPEC
    AGENT --> TRAINER
    AGENT --> POLICIES
    AGENT --> PS
    AGENT --> ODS
    
    STRATEGY_SPEC -.generates.-> POLICIES
    TRAINER -.updates.-> POLICIES
    POLICIES -.push/pull.-> PS
    ODS -.batches.-> TRAINER
```

**Sources:** [malib/agent/agent_interface.py:54-139](), [malib/agent/agent_interface.py:160-189]()

---

## Training Execution Flow

The training process follows a producer-consumer pattern where rollout workers generate experience data and agent actors consume it for policy updates.

```mermaid
sequenceDiagram
    participant TM as TrainingManager
    participant Agent as AgentInterface Actor
    participant Trainer as Trainer Instance
    participant PS as ParameterServer
    participant ODS as OfflineDataset
    participant Queue as Ray Queue

    TM->>Agent: train(data_request_identifier)
    Agent->>Agent: reset() state
    Agent->>ODS: start_consumer_pipe(name, batch_size)
    ODS-->>Agent: (pipe_id, Queue)
    
    loop Training Loop
        Agent->>Queue: get() batch_info
        Queue-->>Agent: (Batch, indices)
        Agent->>Agent: multiagent_post_process()
        Agent->>Trainer: __call__(batch)
        Trainer-->>Agent: step_info_list
        Agent->>Agent: write_to_tensorboard()
        Agent->>Agent: sync_remote_parameters()
        Agent->>PS: set_weights(state_dict)
    end
    
    Agent->>ODS: end_consumer_pipe()
    Agent-->>TM: interface_state
```

**Key Methods:**

| Method | Location | Purpose |
|--------|----------|---------|
| `connect()` | [malib/agent/agent_interface.py:160-189]() | Establish connection to backend services |
| `add_policies()` | [malib/agent/agent_interface.py:190-220]() | Create new policies and register with ParameterServer |
| `train()` | [malib/agent/agent_interface.py:321-390]() | Main training loop consuming data batches |
| `push()` | [malib/agent/agent_interface.py:246-260]() | Push local weights to ParameterServer |
| `pull()` | [malib/agent/agent_interface.py:261-278]() | Pull remote weights to local policies |

**Sources:** [malib/agent/agent_interface.py:321-390](), [malib/agent/agent_interface.py:246-278]()

---

## Backend Service Integration

Agent actors interact with two critical backend services that enable distributed training:

### ParameterServer Connection

The `ParameterServer` provides centralized weight storage and synchronization. Agents interact through:

- **`create_table()`**: Initialize weight tables for new policies [malib/agent/agent_interface.py:211]()
- **`set_weights()`**: Push updated policy weights [malib/agent/agent_interface.py:213-218]()
- **`get_weights()`**: Retrieve policy weights for evaluation or continuation [malib/agent/agent_interface.py:268-270]()

### OfflineDataset Connection

The `OfflineDataset` manages experience replay and data pipelines. Agents consume data through:

- **`start_consumer_pipe()`**: Create a data consumption pipe with specified batch size [malib/agent/agent_interface.py:349-353]()
- **`end_consumer_pipe()`**: Close the data pipe when training completes [malib/agent/agent_interface.py:381]()

The consumer pipe returns a tuple containing a pipe identifier and a Ray Queue object that delivers batches asynchronously [malib/agent/agent_interface.py:354-359]().

**Sources:** [malib/agent/agent_interface.py:160-189](), [malib/agent/agent_interface.py:321-390]()

---

## Resource Management and Device Allocation

The training infrastructure automatically manages computational resources across the Ray cluster:

### GPU Allocation

Agent actors detect available GPUs using Ray's resource management [malib/agent/agent_interface.py:91-94]():

```python
device = torch.device("cuda" if ray.get_gpu_ids() else "cpu")
```

When GPUs are available, policies and trainers automatically use CUDA for neural network operations.

### Actor Resource Configuration

The framework uses distinct resource profiles for different actor types:

| Actor Type | CPU | GPU | Concurrency | Named Actor |
|------------|-----|-----|-------------|-------------|
| ParameterServer | 1 | 0 | 100 | Yes (`settings.PARAMETER_SERVER_ACTOR`) |
| OfflineDataset | 0 | 0 | 100 | Yes (`settings.OFFLINE_DATASET_ACTOR`) |
| AgentInterface | Variable | Variable | - | No |
| RolloutWorker | Variable | 0 | - | No |

Backend services use named actors to enable discovery across the cluster [malib/runner.py:38-40](), [malib/runner.py:47-50]().

**Sources:** [malib/runner.py:34-57](), [malib/agent/agent_interface.py:90-94]()

---

## Training State Management

Each `AgentInterface` maintains internal state to track training progress:

```mermaid
graph LR
    STATE["Interface State"]
    
    subgraph "State Components"
        STEP["_total_step<br/>Gradient updates"]
        EPOCH["_total_epoch<br/>Training epochs"]
        POLICY_NUM["Policy count<br/>len(_strategy_spec)"]
        ACTIVE["_active_tups<br/>Training queue"]
    end
    
    STATE --> STEP
    STATE --> EPOCH
    STATE --> POLICY_NUM
    STATE --> ACTIVE
```

The `get_interface_state()` method [malib/agent/agent_interface.py:295-307]() returns this state for monitoring and checkpointing. The `reset()` method [malib/agent/agent_interface.py:392-396]() clears training counters between training runs.

**Active Training Queue:** The `self._active_tups` deque [malib/agent/agent_interface.py:137]() maintains a FIFO queue of `(spec_id, spec_policy_id)` tuples representing policies scheduled for training. This enables sequential training of multiple policies within a single agent actor.

**Sources:** [malib/agent/agent_interface.py:295-307](), [malib/agent/agent_interface.py:392-396](), [malib/agent/agent_interface.py:130-138]()

---

## Configuration System

The training infrastructure uses a hierarchical configuration system passed through scenario initialization:

### Training Configuration Structure

[examples/run_psro.py:48-52]()
```python
training_config = {
    "type": IndependentAgent,  # Agent implementation class
    "trainer_config": trainer_config,  # Algorithm-specific parameters
    "custom_config": {},  # Extension point for custom logic
}
```

### Trainer Configuration

[examples/run_psro.py:45-46]()
```python
trainer_config = DEFAULT_CONFIG["training_config"].copy()
trainer_config["total_timesteps"] = int(1e6)
```

Each algorithm defines default configurations that can be overridden. Key parameters include `batch_size`, `learning_rate`, `gamma`, and algorithm-specific hyperparameters.

**Sources:** [examples/run_psro.py:45-52](), [malib/agent/agent_interface.py:58-88]()

---

