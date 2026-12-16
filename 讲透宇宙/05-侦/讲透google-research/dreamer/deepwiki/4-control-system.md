<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 4 Control System · fetched 2026-11-24 -->

# Control System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dreamer/control/__init__.py](dreamer/control/__init__.py)

</details>



## Purpose and Scope

The Control System provides the core infrastructure for agent-environment interaction, planning, and data collection in the Dreamer reinforcement learning framework. This system implements model predictive control (MPC) agents, environment management utilities, planning algorithms, and simulation loops that enable efficient training and deployment of Dreamer agents.

The control system encompasses agent control logic, environment batching and wrapping, planning strategies, and temporal difference calculations. For information about the underlying neural network models, see [Core Architecture](#3). For training configuration and objectives, see [Training System](#8).

## Control System Architecture

The control system is organized into five main functional areas that work together to provide comprehensive agent-environment interaction capabilities.

```mermaid
graph TB
    subgraph "dreamer.control"
        MPC["MPCAgent"]
        PLANNING["planning"]
        BATCHENV["PyBatchEnv<br/>TFBatchEnv"]
        DUMMY["DummyEnv"]
        SIMULATE["simulate<br/>create_batch_env<br/>create_env"]
        RANDOM["random_episodes"]
        TD["temporal_difference<br/>discounted_return<br/>lambda_return<br/>fixed_step_return"]
    end
    
    subgraph "Environment Interface"
        ENV["External Environments"]
        WRAPPED["Wrapped Environments"]
    end
    
    subgraph "Planning & Control"
        PLANNER["Planning Algorithms"]
        CONTROLLER["Control Logic"]
    end
    
    MPC --> PLANNING
    MPC --> SIMULATE
    SIMULATE --> BATCHENV
    SIMULATE --> DUMMY
    BATCHENV --> WRAPPED
    WRAPPED --> ENV
    PLANNING --> PLANNER
    MPC --> CONTROLLER
    SIMULATE --> RANDOM
    MPC --> TD
    PLANNING --> TD
```

**Control System Component Architecture**

Sources: [dreamer/control/__init__.py:19-30]()

## Core Components

### Agent Control and MPC

The `MPCAgent` class serves as the primary interface for model predictive control in Dreamer. This agent integrates planning algorithms with the learned world model to make decisions in both real and simulated environments.

```mermaid
graph LR
    subgraph "Agent Control Flow"
        MPCAGENT["MPCAgent"]
        PLAN_MODULE["planning"]
        WORLD_MODEL["World Model"]
        ACTION_OUTPUT["Action Selection"]
    end
    
    subgraph "Planning Integration"
        CEM["Cross-Entropy Method"]
        POLICY["Policy Planning"]
        IMAGINATION["Latent Imagination"]
    end
    
    MPCAGENT --> PLAN_MODULE
    PLAN_MODULE --> CEM
    PLAN_MODULE --> POLICY
    WORLD_MODEL --> IMAGINATION
    IMAGINATION --> CEM
    IMAGINATION --> POLICY
    CEM --> ACTION_OUTPUT
    POLICY --> ACTION_OUTPUT
    MPCAGENT --> WORLD_MODEL
```

**MPC Agent and Planning Integration**

Sources: [dreamer/control/__init__.py:23](), [dreamer/control/__init__.py:19]()

### Environment Management

The control system provides sophisticated environment management through batched execution and wrapper utilities. The `TFBatchEnv` and `PyBatchEnv` classes enable parallel environment execution for efficient data collection.

```mermaid
graph TB
    subgraph "Environment Management"
        CREATE_ENV["create_env"]
        CREATE_BATCH["create_batch_env"]
        TFBATCH["TFBatchEnv"]
        PYBATCH["PyBatchEnv"]
        DUMMY["DummyEnv"]
    end
    
    subgraph "Environment Types"
        REAL["Real Environments"]
        TEST["Test Environments"]
        PARALLEL["Parallel Execution"]
    end
    
    CREATE_ENV --> REAL
    CREATE_BATCH --> TFBATCH
    CREATE_BATCH --> PYBATCH
    TFBATCH --> PARALLEL
    PYBATCH --> PARALLEL
    DUMMY --> TEST
    CREATE_ENV --> DUMMY
```

**Environment Management Components**

The `create_batch_env` and `create_env` functions provide factory methods for environment creation, while the batch environment classes handle parallel execution of multiple environment instances.

Sources: [dreamer/control/__init__.py:20-22](), [dreamer/control/__init__.py:25-27]()

### Simulation and Data Collection

The simulation subsystem coordinates agent-environment interactions through the `simulate` function and supports random episode collection via `random_episodes`. This enables both structured training data collection and exploratory data gathering.

```mermaid
graph LR
    subgraph "Simulation Components"
        SIMULATE["simulate"]
        RANDOM_EP["random_episodes"]
        BATCH_ENVS["Batch Environments"]
        AGENTS["MPC Agents"]
    end
    
    subgraph "Data Collection"
        STRUCTURED["Structured Episodes"]
        EXPLORATION["Random Exploration"]
        EXPERIENCE["Experience Buffer"]
    end
    
    SIMULATE --> BATCH_ENVS
    SIMULATE --> AGENTS
    AGENTS --> STRUCTURED
    RANDOM_EP --> EXPLORATION
    STRUCTURED --> EXPERIENCE
    EXPLORATION --> EXPERIENCE
```

**Simulation and Data Collection Flow**

Sources: [dreamer/control/__init__.py:24](), [dreamer/control/__init__.py:27]()

### Temporal Difference Calculations

The control system includes comprehensive temporal difference utilities for computing returns with different strategies. These functions support various return calculation methods essential for value estimation and planning.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `discounted_return` | Standard discounted cumulative return | Geometric discounting |
| `lambda_return` | TD(λ) return with eligibility traces | λ-weighted combination |
| `fixed_step_return` | Fixed n-step return calculation | Fixed horizon bootstrap |

```mermaid
graph TB
    subgraph "Temporal Difference Module"
        TD_MODULE["temporal_difference"]
        DISC_RET["discounted_return"]
        LAMBDA_RET["lambda_return"]
        FIXED_RET["fixed_step_return"]
    end
    
    subgraph "Return Calculation"
        REWARDS["Reward Sequences"]
        VALUES["Value Estimates"]
        RETURNS["Computed Returns"]
    end
    
    TD_MODULE --> DISC_RET
    TD_MODULE --> LAMBDA_RET
    TD_MODULE --> FIXED_RET
    REWARDS --> DISC_RET
    REWARDS --> LAMBDA_RET
    REWARDS --> FIXED_RET
    VALUES --> LAMBDA_RET
    VALUES --> FIXED_RET
    DISC_RET --> RETURNS
    LAMBDA_RET --> RETURNS
    FIXED_RET --> RETURNS
```

**Temporal Difference Return Calculations**

Sources: [dreamer/control/__init__.py:28-30]()

## Integration and Data Flow

The control system components work together to provide a complete agent-environment interaction framework. The `MPCAgent` uses planning algorithms to select actions, which are executed in batch environments managed by the simulation utilities, with returns calculated using temporal difference methods.

```mermaid
flowchart TD
    subgraph "Control System Data Flow"
        ENV_CREATION["create_batch_env<br/>create_env"]
        BATCH_EXECUTION["TFBatchEnv<br/>PyBatchEnv"]
        AGENT_CONTROL["MPCAgent"]
        PLANNING_LOGIC["planning"]
        SIMULATION_LOOP["simulate"]
        DATA_COLLECTION["random_episodes"]
        RETURN_CALC["temporal_difference"]
    end
    
    ENV_CREATION --> BATCH_EXECUTION
    BATCH_EXECUTION --> SIMULATION_LOOP
    AGENT_CONTROL --> PLANNING_LOGIC
    AGENT_CONTROL --> SIMULATION_LOOP
    SIMULATION_LOOP --> DATA_COLLECTION
    SIMULATION_LOOP --> RETURN_CALC
    PLANNING_LOGIC --> RETURN_CALC
```

**Complete Control System Integration**

This architecture enables efficient model-based reinforcement learning where agents can interact with environments, collect experience, and learn through both real experience and simulated rollouts in the learned world model's latent space.

Sources: [dreamer/control/__init__.py:15-31]()

---

