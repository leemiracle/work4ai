<!-- source: DeepWiki mcp.deepwiki.com · repo dynamicslab/hydrogym · page 5 Reinforcement Learning Integration · fetched 2026-11-13 -->

# Reinforcement Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [.github/workflows/yapf.yml](.github/workflows/yapf.yml)
- [docs/user_docs/ray.rst](docs/user_docs/ray.rst)
- [examples/cavity/rllib/common.py](examples/cavity/rllib/common.py)
- [examples/cavity/rllib/ppo_train.py](examples/cavity/rllib/ppo_train.py)
- [examples/cavity/sine-forcing.py](examples/cavity/sine-forcing.py)
- [pyproject.toml](pyproject.toml)

</details>



This document covers how HydroGym integrates with reinforcement learning frameworks to enable training of RL agents on fluid dynamics control problems. It focuses on the OpenAI Gym interface implementation, Ray distributed training capabilities, and practical training workflows using algorithms like PPO.

For information about the core flow environments that RL agents interact with, see [Flow Environments](#3). For details about the underlying solver and simulation mechanics, see [Core Architecture](#2).

## Overview

HydroGym provides a standardized interface for reinforcement learning through the `FlowEnv` class, which wraps fluid dynamics simulations as OpenAI Gym environments. The system integrates with Ray RLLib for distributed training and supports custom neural network models for policy and value function approximation.

### RL Integration Architecture

```mermaid
graph TB
    subgraph "RL Framework Layer"
        Agent["RL Agent"]
        RLLib["Ray RLLib"]
        PPO["PPO Algorithm"]
    end
    
    subgraph "HydroGym RL Interface"
        FlowEnv["FlowEnv<br/>(Gym Interface)"]
        EnvConfig["env_config<br/>(Configuration Dict)"]
        CustomModel["TorchCustomModel<br/>(Neural Network)"]
    end
    
    subgraph "Simulation Backend"
        FlowConfig["Flow Configuration<br/>(e.g., CavityEnv)"]
        Solver["Numerical Solver<br/>(IPCS, BDF)"]
        Callbacks["Callback System<br/>(Logging, Monitoring)"]
    end
    
    subgraph "Distributed Computing"
        RayCluster["Ray Cluster<br/>(Head + Workers)"]
        CPUResources["CPU Resources<br/>(Parallel Agents)"]
    end
    
    Agent --> PPO
    PPO --> RLLib
    RLLib --> FlowEnv
    FlowEnv --> EnvConfig
    
    EnvConfig --> FlowConfig
    EnvConfig --> Solver
    EnvConfig --> Callbacks
    
    RLLib --> CustomModel
    CustomModel --> Agent
    
    RLLib <--> RayCluster
    RayCluster --> CPUResources
    
    FlowEnv --> "Observations<br/>(Forces, Pressures)"
    "Actions<br/>(Control Inputs)" --> FlowEnv
    FlowEnv --> "Rewards<br/>(Objective Functions)"
```

**RL Training Data Flow**

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant FlowEnv as "FlowEnv"
    participant Flow as "Flow Simulation"
    participant Solver as "Numerical Solver"
    
    Agent->>FlowEnv: reset()
    FlowEnv->>Flow: Initialize simulation
    Flow->>FlowEnv: Initial observations
    FlowEnv->>Agent: obs, info
    
    loop Training Episode
        Agent->>FlowEnv: step(action)
        FlowEnv->>Flow: Apply control action
        Flow->>Solver: Advance timestep
        Solver->>Flow: Updated state
        Flow->>FlowEnv: Compute observations & reward
        FlowEnv->>Agent: obs, reward, done, info
        Agent->>Agent: Update policy
    end
```

Sources: [examples/cavity/rllib/ppo_train.py:1-92](), [docs/user_docs/ray.rst:1-45]()

## FlowEnv Gym Interface

The `FlowEnv` class serves as the primary interface between HydroGym's fluid dynamics simulations and reinforcement learning frameworks. It implements the OpenAI Gym environment protocol, providing standardized `reset()`, `step()`, and observation/action space definitions.

### Environment Configuration

Environment configuration is handled through the `env_config` dictionary, which specifies the flow type, solver parameters, callbacks, and RL-specific settings:

```python
env_config = {
    "Re": 5000,                                    # Reynolds number
    "checkpoint": "./output/checkpoint.h5",        # Initial condition
    "mesh": "coarse",                              # Mesh resolution
    "callbacks": [log],                            # Monitoring callbacks
    "max_steps": 1000,                             # Episode length
}
```

The configuration system allows flexible specification of:
- **Flow physics**: Reynolds number, boundary conditions, geometry
- **Numerical methods**: Solver type, time step, stabilization
- **RL parameters**: Episode length, observation/action spaces, reward functions
- **Monitoring**: Logging, visualization, checkpointing

Sources: [examples/cavity/rllib/ppo_train.py:38-55]()

## Ray Distributed Training Setup

HydroGym leverages Ray for distributed reinforcement learning training, enabling parallel execution of multiple environment instances across CPU cores or cluster nodes.

### Ray Cluster Configuration

```mermaid
graph TB
    subgraph "Ray Cluster Architecture"
        HeadNode["Head Node<br/>(ray start --head)"]
        Worker1["Worker Node 1<br/>(ray start --address=HEAD_IP)"]
        Worker2["Worker Node 2<br/>(ray start --address=HEAD_IP)"]
        WorkerN["Worker Node N<br/>(ray start --address=HEAD_IP)"]
    end
    
    subgraph "Resource Allocation"
        CPUCores["CPU Cores<br/>(Primary Resource)"]
        Memory["Memory<br/>(Environment State)"]
        Storage["Storage<br/>(Checkpoints, Logs)"]
    end
    
    subgraph "Training Coordination"
        RLLibTrainer["RLLib Trainer<br/>(PPO, SAC, etc.)"]
        EnvInstances["Multiple FlowEnv<br/>Instances"]
        ParameterServer["Parameter Server<br/>(Model Updates)"]
    end
    
    HeadNode --> Worker1
    HeadNode --> Worker2
    HeadNode --> WorkerN
    
    HeadNode --> CPUCores
    Worker1 --> CPUCores
    Worker2 --> CPUCores
    
    RLLibTrainer --> EnvInstances
    EnvInstances --> ParameterServer
    ParameterServer --> RLLibTrainer
```

### Cluster Initialization Sequence

The Ray cluster setup follows a specific initialization pattern:

1. **Head Node Setup**: Initialize the Ray head node with `ray start --head`
2. **Worker Connection**: Connect worker nodes using `ray start --address=HEAD_IP`
3. **Python Integration**: Connect training script with `ray.init(address=HEAD_IP)`
4. **Resource Discovery**: Ray automatically discovers available CPU cores and memory

Key configuration considerations:
- **CPU-Intensive**: HydroGym simulations are CPU-bound, requiring many cores
- **Memory Requirements**: Each environment instance maintains simulation state
- **Network Configuration**: Ensure proper connectivity between cluster nodes

Sources: [docs/user_docs/ray.rst:24-44](), [examples/cavity/rllib/ppo_train.py:23]()

## PPO Training Implementation

The Proximal Policy Optimization (PPO) training implementation demonstrates a complete RL workflow with HydroGym environments.

### Training Configuration Structure

```mermaid
graph TB
    subgraph "PPO Configuration Components"
        EnvSetup["Environment Setup<br/>(CavityEnv, config)"]
        ModelConfig["Model Configuration<br/>(custom_model, layers)"]
        TrainingParams["Training Parameters<br/>(lr, num_workers)"]
        StopCriteria["Stop Criteria<br/>(iterations, reward)"]
    end
    
    subgraph "Execution Modes"
        ManualMode["Manual Training<br/>(Fixed hyperparameters)"]
        TuneMode["Ray Tune<br/>(Hyperparameter search)"]
    end
    
    subgraph "Output Management"
        Checkpoints["Model Checkpoints<br/>(./rllib_checkpoint)"]
        Logging["Training Logs<br/>(TensorBoard, console)"]
        Metrics["Performance Metrics<br/>(reward, timesteps)"]
    end
    
    EnvSetup --> ManualMode
    ModelConfig --> ManualMode
    TrainingParams --> ManualMode
    
    EnvSetup --> TuneMode
    ModelConfig --> TuneMode
    TrainingParams --> TuneMode
    
    ManualMode --> Checkpoints
    TuneMode --> Checkpoints
    ManualMode --> Logging
    TuneMode --> Logging
    
    StopCriteria --> Metrics
```

### PPO Training Loop Implementation

The training implementation supports both manual training loops and automated hyperparameter tuning:

**Manual Training Mode**:
- Fixed learning rate and hyperparameters
- Direct PPO trainer instantiation
- Explicit training iteration control
- Regular checkpoint saving

**Ray Tune Mode**:
- Automated hyperparameter search
- Grid search over learning rates
- TensorBoard integration
- Distributed execution management

Key training parameters:
- `num_workers`: Number of parallel environment instances
- `num_gpus`: GPU allocation (typically 0 for CPU-based simulations)
- `lr`: Learning rate for policy/value function updates
- `stop_iters`: Maximum training iterations
- `stop_reward`: Target performance threshold

Sources: [examples/cavity/rllib/ppo_train.py:63-91]()

## Custom Neural Network Models

HydroGym provides custom PyTorch model implementations optimized for fluid dynamics control tasks.

### TorchCustomModel Architecture

```mermaid
graph TB
    subgraph "Model Inheritance Hierarchy"
        TorchModelV2["TorchModelV2<br/>(RLLib Base)"]
        NNModule["nn.Module<br/>(PyTorch Base)"]
        TorchCustomModel["TorchCustomModel<br/>(Custom Implementation)"]
    end
    
    subgraph "Internal Components"
        TorchFC["TorchFC<br/>(FullyConnectedNetwork)"]
        PolicyHead["Policy Output<br/>(Action Distribution)"]
        ValueHead["Value Function<br/>(State Value)"]
    end
    
    subgraph "Input Processing"
        ObsInput["Observation Input<br/>(Forces, Pressures)"]
        ObsProcessing["Input Processing<br/>(Stacking, Normalization)"]
        FeatureExtraction["Feature Extraction<br/>(Hidden Layers)"]
    end
    
    TorchModelV2 --> TorchCustomModel
    NNModule --> TorchCustomModel
    
    TorchCustomModel --> TorchFC
    TorchFC --> PolicyHead
    TorchFC --> ValueHead
    
    ObsInput --> ObsProcessing
    ObsProcessing --> FeatureExtraction
    FeatureExtraction --> TorchFC
```

### Model Implementation Details

The `TorchCustomModel` class handles several key aspects of neural network integration:

**Observation Processing**: 
- Handles tuple-based observations from fluid dynamics simulations
- Performs tensor stacking and reshaping for neural network compatibility
- Manages observation flattening for fully connected layers

**Architecture Configuration**:
- Delegates to `FullyConnectedNetwork` for standard layer operations
- Supports shared layers between policy and value function (`vf_share_layers`)
- Configurable through RLLib model configuration dictionary

**Forward Pass Implementation**:
- Processes observation dictionaries from FlowEnv
- Handles sequence length management for recurrent models
- Returns policy logits and state representations

The model registration system integrates with RLLib through `ModelCatalog.register_custom_model()`, enabling specification in training configuration.

Sources: [examples/cavity/rllib/common.py:49-69]()

## Environment Integration Patterns

HydroGym environments follow specific patterns for RL integration that ensure compatibility with various algorithms and frameworks.

### Configuration Pattern

| Component | Purpose | Example Values |
|-----------|---------|---------------|
| `flow` | Specifies flow environment class | `hgym.Cavity`, `hgym.Cylinder` |
| `flow_config` | Flow-specific parameters | `{"Re": 5000, "mesh": "coarse"}` |
| `solver` | Numerical solver selection | `hgym.IPCS`, `hgym.SemiImplicitBDF` |
| `solver_config` | Solver parameters | `{"dt": 1e-4, "stabilization": "GLS"}` |
| `callbacks` | Monitoring and logging | `[LogCallback, ParaviewCallback]` |

### Callback Integration

The callback system enables comprehensive monitoring during RL training:

- **LogCallback**: Records simulation metrics (forces, kinetic energy, CFL)
- **ParaviewCallback**: Generates visualization files for post-processing
- **Custom Callbacks**: User-defined monitoring for specific objectives

Callbacks execute at specified intervals and can post-process simulation state to compute derived quantities like vorticity, energy dissipation, or control effectiveness metrics.

Sources: [examples/cavity/sine-forcing.py:29-51](), [examples/cavity/rllib/ppo_train.py:30-36]()

---

