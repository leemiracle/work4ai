<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/warp-drive · page 8 Tutorials and Examples · fetched 2026-11-13 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/single_agent/classic_control/acrobot/acrobot.py](example_envs/single_agent/classic_control/acrobot/acrobot.py)
- [example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py](example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-1.a-warp_drive_basics.ipynb](tutorials/tutorial-1.a-warp_drive_basics.ipynb)
- [tutorials/tutorial-1.b-warp_drive_basics.ipynb](tutorials/tutorial-1.b-warp_drive_basics.ipynb)
- [tutorials/tutorial-2.a-warp_drive_sampler.ipynb](tutorials/tutorial-2.a-warp_drive_sampler.ipynb)
- [tutorials/tutorial-2.b-warp_drive_sampler.ipynb](tutorials/tutorial-2.b-warp_drive_sampler.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb](tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)
- [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.py](tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.py)
- [warp_drive/training/run_configs/single_acrobot.yaml](warp_drive/training/run_configs/single_acrobot.yaml)
- [warp_drive/training/run_configs/single_cartpole.yaml](warp_drive/training/run_configs/single_cartpole.yaml)

</details>



This page provides a comprehensive guide to the tutorials and examples available in the WarpDrive framework. These materials are designed to help users understand how to use WarpDrive for GPU-accelerated reinforcement learning, from basic concepts to advanced training techniques.

## Overview of Available Tutorials

WarpDrive provides a series of tutorials that progressively build on each other, taking you from the basic concepts of GPU-accelerated reinforcement learning to advanced multi-agent training scenarios.

```mermaid
flowchart TD
    subgraph "1. WarpDrive Basics"
        BA["1.a: PyCUDA Basics"]
        BB["1.b: Numba Basics"]
    end
    
    subgraph "2. Sampler"
        SA["2.a: PyCUDA Sampler"]
        SB["2.b: Numba Sampler"]
    end
    
    subgraph "3. Reset and Log"
        RL["3: Resetter and Logger"]
    end
    
    subgraph "4. Custom Environments"
        CE1["4.a: PyCUDA Environments"]
        CE2["4.b: Numba Environments"]
    end
    
    subgraph "5. Training"
        BT["5: Basic Training"]
        ST["6: Scaling Up Training"]
        PT["7: PyTorch Lightning"]
    end
    
    subgraph "Quick Start"
        QS["Simple End-to-End Example"]
    end
    
    BA --> SA
    BB --> SB
    SA --> RL
    SB --> RL
    RL --> CE1
    RL --> CE2
    CE1 --> BT
    CE2 --> BT
    BT --> ST
    BT --> PT
    QS -.-> BT
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:44-57](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:420-431]()

## Quick Start Example

For those looking to get started quickly, WarpDrive includes a simple end-to-end example that demonstrates the core functionality in a minimal implementation.

### Simple End-to-End Example

The `simple-end-to-end-example.ipynb` notebook provides a condensed example that shows how to:

1. Define environment and training configurations
2. Create an environment wrapper
3. Map policies to agents
4. Create a trainer and start training

```mermaid
sequenceDiagram
    participant User
    participant EnvWrapper
    participant Trainer
    participant GPU
    
    User->>EnvWrapper: Create with TagContinuous environment
    User->>User: Define policy_tag_to_agent_id_map
    User->>Trainer: Create with env_wrapper and config
    User->>Trainer: Call train()
    Trainer->>GPU: Push data to device
    
    loop Training Loop
        Trainer->>GPU: Generate rollout batch
        Trainer->>GPU: Update model parameters
        Trainer->>User: Log metrics
    end
    
    User->>Trainer: graceful_close()
```

This example uses the Tag environment with taggers and runners, demonstrating multi-agent reinforcement learning in just approximately 40 lines of code.

Sources: [tutorials/simple-end-to-end-example.ipynb:178-204]()

## Basic Tutorials

### 1. WarpDrive Basics

The WarpDrive basics tutorials introduce the fundamental concepts for working with GPUs in reinforcement learning:

- **Tutorial 1.a (PyCUDA)**: Introduces the PyCUDA backend for WarpDrive, covering data transfer between CPU and GPU, array manipulation, and function execution.
- **Tutorial 1.b (Numba)**: Covers the same basic concepts using the Numba backend instead of PyCUDA.

Key components introduced:
- `PyCUDADataManager`/`NumbaDataManager`: Handles data transfers between CPU and GPU
- `PyCUDAFunctionManager`/`NumbaFunctionManager`: Manages CUDA functions and their execution
- `DataFeed`: Helper for preparing data to be pushed to the GPU

Sources: [tutorials/tutorial-1.a-warp_drive_basics.ipynb:41-77](), [tutorials/tutorial-1.b-warp_drive_basics.ipynb:41-66]()

### 2. WarpDrive Sampler

The sampler tutorials cover how to efficiently sample actions using the policy distribution:

- **Tutorial 2.a (PyCUDA)**: Explains the `PyCUDASampler` component
- **Tutorial 2.b (Numba)**: Explains the `NumbaSampler` component

These tutorials demonstrate:
- How to register actions
- How to sample from probability distributions on the GPU
- Performance comparisons with other sampling methods

Sources: [tutorials/tutorial-2.a-warp_drive_sampler.ipynb:51-59](), [tutorials/tutorial-2.b-warp_drive_sampler.ipynb:51-59]()

### 3. Reset and Log

Tutorial 3 covers the environment reset and logging functionalities:

- `PyCUDAEnvironmentReset`: Resets environments in-place on the GPU
- `PyCUDALogController`: Logs episode history on the GPU

This tutorial explains how to:
- Configure data for reset and logging
- Use the reset controller to handle done flags
- Capture and retrieve logs for analysis

Sources: [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:51-66]()

## Environment Creation Tutorials

WarpDrive provides tutorials for creating custom environments that can run efficiently on GPUs:

- **Tutorial 4.a**: Creating custom environments with PyCUDA
- **Tutorial 4.b**: Creating custom environments with Numba

These tutorials explain how to:
- Structure CUDA environment code
- Implement the `step()` function
- Create reset pools
- Handle observations, actions, and rewards

## Training Tutorials

### Basic Training (Tutorial 5)

Tutorial 5 demonstrates how to perform end-to-end training using WarpDrive:

```mermaid
flowchart LR
    subgraph "Training Setup"
        C["Configuration"] --> E["Environment Wrapper"]
        E --> P["Policy-Agent Mapping"]
        P --> T["Trainer"]
    end
    
    subgraph "Training Process"
        T --> R["Run Training"]
        R --> V["Visualize Results"]
        R --> M["Monitor Progress"]
    end
    
    subgraph "Environment"
        Tag["TagContinuous"]
    end
    
    E --> Tag
```

The tutorial uses the TagContinuous environment with:
- 5 tagger agents
- 100 runner agents
- Multiple parallel environment replicas
- A2C reinforcement learning algorithm
- Separate policies for taggers and runners

Key steps in the process:
1. Create an environment configuration
2. Initialize the `EnvWrapper`
3. Map policies to agent IDs
4. Create a `Trainer` object
5. Run training
6. Visualize trained policy behavior

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:146-158](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:302-307](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:335-366]()

### Advanced Training Examples

#### Scaling Up Training (Tutorial 6)

Tutorial 6 explains how to maximize training throughput by:

1. Maximizing GPU thread and memory utilization
2. Scaling to multiple GPUs

This tutorial demonstrates:
- Automatic determination of optimal number of environment replicas
- Distributed training with Pytorch's DistributedDataParallel

```mermaid
flowchart TD
    subgraph "Single GPU Scaling"
        BS["Binary Search for Max Env Replicas"]
        BS --> MB["Binary Search for Max Batch Size"]
        MB --> MU["Maximized GPU Utilization"]
    end
    
    subgraph "Multi-GPU Scaling"
        CP["CPU Host Process"]
        CP --> |"Spawns"| W1["GPU Worker 1"]
        CP --> |"Spawns"| W2["GPU Worker 2"]
        CP --> |"Spawns"| WN["GPU Worker N"]
        
        W1 <--> |"Gradient Sync"| W2
        W2 <--> |"Gradient Sync"| WN
        WN <--> |"Gradient Sync"| W1
    end
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-19](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:21-27]()

#### Training with PyTorch Lightning (Tutorial 7)

Tutorial 7 demonstrates how to integrate WarpDrive with PyTorch Lightning for:
- More modular training
- Built-in logging and visualization
- Hardware abstraction
- Simplified distributed training

```mermaid
flowchart TD
    subgraph "WarpDrive Components"
        EW["EnvWrapper"]
        WDM["WarpDriveModule"]
    end
    
    subgraph "PyTorch Lightning"
        Trainer["Lightning Trainer"]
        CB["Callbacks"]
        Logger["TensorBoard Logger"]
    end
    
    EW --> WDM
    WDM --> Trainer
    CB --> Trainer
    Logger --> Trainer
    
    WDM --> |"fetch_episode_states()"| VIS["Visualization"]
```

Key components:
- `WarpDriveModule`: A PyTorch Lightning module that encapsulates WarpDrive functionality
- `CUDACallback`: Manages GPU resources
- `PerfStatsCallback`: Tracks performance metrics

The tutorial uses the same TagContinuous environment as Tutorial 5 but with the PyTorch Lightning integration.

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:37-46](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:86-93](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:184-195](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:212-217]()

## Example Environments

WarpDrive includes several example environments that are used throughout the tutorials:

### Tag Environments

The Tag environments (both continuous and gridworld variants) simulate a game where tagger agents pursue and tag runner agents. These environments demonstrate:
- Multi-agent interactions
- Partial observability
- Continuous/discrete action spaces
- Competitive dynamics

### Classic Control Environments

WarpDrive also provides CUDA implementations of classic control environments:

#### CartPole

```mermaid
flowchart LR
    subgraph "CartPole Environment"
        CS["CartPole State"]
        CA["CartPole Action"]
        CS --> CS
        CA --> CS
    end
    
    subgraph "WarpDrive Integration"
        E["EnvWrapper"]
        E --> CS
        CS --> E
        E --> |"Push to GPU"| G["GPU Data"]
    end
```

Configuration example in `single_cartpole.yaml`:
- `episode_length`: 500
- `num_envs`: 100
- Algorithm: A2C
- Network: Fully connected [32, 32]

Sources: [warp_drive/training/run_configs/single_cartpole.yaml:9-42]()

#### Acrobot

```mermaid
flowchart LR
    subgraph "Acrobot Environment"
        AS["Acrobot State"]
        AA["Acrobot Action"]
        AS --> AS
        AA --> AS
    end
    
    subgraph "WarpDrive Integration"
        E["EnvWrapper"]
        E --> AS
        AS --> E
        E --> |"Push to GPU"| G["GPU Data"]
    end
```

Configuration example in `single_acrobot.yaml`:
- `episode_length`: 500
- `num_envs`: 100
- Algorithm: A2C
- Network: Fully connected [32, 32]

The Acrobot environment is implemented with Numba backend support in `CUDAClassicControlAcrobotEnv` class.

Sources: [example_envs/single_agent/classic_control/acrobot/acrobot.py:14-44](), [example_envs/single_agent/classic_control/acrobot/acrobot.py:50-91](), [warp_drive/training/run_configs/single_acrobot.yaml:9-42]()

## Table of Tutorials

| Tutorial | Title | Backend | Key Components | File |
|----------|-------|---------|----------------|------|
| 1.a | WarpDrive Basics | PyCUDA | DataManager, FunctionManager | [tutorial-1.a-warp_drive_basics.ipynb]() |
| 1.b | WarpDrive Basics | Numba | DataManager, FunctionManager | [tutorial-1.b-warp_drive_basics.ipynb]() |
| 2.a | WarpDrive Sampler | PyCUDA | PyCUDASampler | [tutorial-2.a-warp_drive_sampler.ipynb]() |
| 2.b | WarpDrive Sampler | Numba | NumbaSampler | [tutorial-2.b-warp_drive_sampler.ipynb]() |
| 3 | Reset and Log | PyCUDA | EnvironmentReset, LogController | [tutorial-3-warp_drive_reset_and_log.ipynb]() |
| 4.a | Custom Environments | PyCUDA | Step Function | [tutorial-4.a-create_custom_environments_pycuda.md]() |
| 4.b | Custom Environments | Numba | Step Function | [tutorial-4.b-create_custom_environments_numba.md]() |
| 5 | Training | Both | Trainer, EnvWrapper | [tutorial-5-training_with_warp_drive.ipynb]() |
| 6 | Scaling Up | Both | Multi-GPU, Optimization | [tutorial-6-scaling_up_training_with_warp_drive.md]() |
| 7 | PyTorch Lightning | Both | WarpDriveModule | [tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb]() |

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:559-569](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:420-431]()

## Usage Examples

The following code snippets show basic usage patterns from the examples:

### Creating an Environment Wrapper

```python
env_wrapper = EnvWrapper(
    TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",  # or "numba"
)
```

### Mapping Policies to Agents

```python
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}
```

### Creating and Running a Trainer

```python
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)
trainer.train()
```

### Using PyTorch Lightning

```python
wd_module = WarpDriveModule(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)
trainer = Trainer(
    accelerator="gpu",
    devices=num_gpus,
    callbacks=[cuda_callback, perf_stats_callback],
    max_epochs=num_epochs,
)
trainer.fit(wd_module)
```

## Related Resources

For more specific information, see:
- [Environment Wrapper](#3) for details on how environments are wrapped for GPU execution
- [CUDA Managers](#4) for information about data and function management on the GPU
- [Training System](#5) for detailed documentation on the training components
- [Example Environments](#7) for a full list of included environments

---

