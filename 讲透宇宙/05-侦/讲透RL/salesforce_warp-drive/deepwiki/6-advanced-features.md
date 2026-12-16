<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/warp-drive · page 6 Advanced Features · fetched 2026-11-13 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [example_envs/dummy_env/tutorial_basics.py](example_envs/dummy_env/tutorial_basics.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)

</details>



This page documents the advanced capabilities of WarpDrive that enable more sophisticated reinforcement learning experiments, distributed training, and integration with other frameworks. These features build upon the core components explained in previous sections to provide enhanced performance, flexibility, and scalability.

For basic training information, see [Training System](#5) and for environment setup details, see [Environment Wrapper](#3).

## Multi-GPU Training

WarpDrive supports horizontal scaling through distributed training across multiple GPU devices, significantly increasing throughput and enabling larger-scale experiments.

```mermaid
flowchart TB
    subgraph "CPU Host Process"
        Coordinator["Coordinator Process"]
    end

    subgraph "GPU Devices"
        subgraph "Device 0"
            Worker0["Worker Process 0"]
            EnvWrapper0["EnvWrapper"]
            Trainer0["Trainer"]
            Models0["Policy Models"]
        end

        subgraph "Device 1"
            Worker1["Worker Process 1"]
            EnvWrapper1["EnvWrapper"]
            Trainer1["Trainer"]
            Models1["Policy Models"]
        end

        subgraph "Device N"
            WorkerN["Worker Process N"]
            EnvWrapperN["EnvWrapper"]
            TrainerN["Trainer"]
            ModelsN["Policy Models"]
        end
    end

    Coordinator --> Worker0
    Coordinator --> Worker1
    Coordinator --> WorkerN

    Worker0 --> EnvWrapper0
    Worker1 --> EnvWrapper1
    WorkerN --> EnvWrapperN

    EnvWrapper0 --> Trainer0
    EnvWrapper1 --> Trainer1
    EnvWrapperN --> TrainerN

    Trainer0 --> Models0
    Trainer1 --> Models1
    TrainerN --> ModelsN

    Models0 <-.Gradient Synchronization.-> Models1
    Models1 <-.Gradient Synchronization.-> ModelsN
    ModelsN <-.Gradient Synchronization.-> Models0
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:21-28](), [CHANGELOG.md:58-60]()

### Implementation Architecture

The distributed training workflow in WarpDrive follows these principles:

1. **Process Management**: WarpDrive initializes child processes at the CPU host, with each process managing one WarpDrive worker instance.
2. **Device Isolation**: Each worker runs exclusively on one GPU device, controlled by WarpDrive's `DeviceContext` manager.
3. **Asynchronous Computation**: Workers run environment simulations and gradient backpropagation independently.
4. **Synchronization**: At the end of each training iteration, gradients are reduced and synchronized across workers.
5. **PyTorch Integration**: Models are kept in sync via PyTorch's DistributedDataParallel APIs.

### Performance Scaling

Throughput scales approximately linearly with the number of GPUs, with only minimal communication between GPUs required for gradient synchronization.

### Usage

To enable multi-GPU training, provide the `num_gpus` argument to the Trainer:

```python
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
    device_id=device_id,
    num_devices=num_gpus,
)
```

From the command line, use:

```
python warp_drive/training/example_training_script_pycuda.py --env <ENV-NAME> --num_gpus <NUM_GPUS>
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:38-41](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:50-67]()

## Auto-Scaling

WarpDrive can automatically determine optimal settings to maximize GPU utilization, improving training throughput significantly.

```mermaid
sequenceDiagram
    participant User
    participant AutoScaler
    participant GPU as GPU Resources
    participant Trainer

    User->>AutoScaler: Invoke auto-scaling
    AutoScaler->>GPU: Query available memory
    AutoScaler->>AutoScaler: Binary search for max env replicas
    Note over AutoScaler: First search: Find maximum number of GPU blocks
    AutoScaler->>GPU: Test with increasing block counts
    GPU-->>AutoScaler: Success/failure feedback
    AutoScaler->>AutoScaler: Binary search for max batch size
    Note over AutoScaler: Second search: Find maximum training batch size
    AutoScaler->>GPU: Test with increasing batch sizes
    GPU-->>AutoScaler: Success/failure feedback
    AutoScaler->>Trainer: Configure with optimal settings
    Trainer->>User: Begin training with max utilization
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-18](), [CHANGELOG.md:61-63]()

### Implementation Details

Auto-scaling performs two binary searches:

1. **Maximum Block Size**: Determines the maximum number of environment replicas (each running on a separate GPU block).
2. **Maximum Batch Size**: Determines the largest training batch size that can fit in GPU memory.

This optimization has shown to provide up to 3x throughput improvement compared to earlier releases.

### Usage

Enable auto-scaling by using the `--auto_scale` flag:

```
python warp_drive/training/example_training_script_pycuda.py --env <ENV-NAME> --auto_scale
```

This will automatically determine the best block size, training batch size, and use all available GPUs.

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:42-47]()

## Parameter Scheduling

WarpDrive includes a parameter scheduler that allows hyperparameters to be adjusted during training, which can improve convergence and performance.

```mermaid
graph LR
    subgraph "Parameter Scheduler System"
        ParamConfig["Parameter Configurations"]
        Scheduler["Parameter Scheduler"]
        TrainingLoop["Training Loop"]
        Models["Policy Models"]
    end

    ParamConfig --"Initial values"--> Scheduler
    Scheduler --"Update parameter values"--> TrainingLoop
    TrainingLoop --"Current iteration/steps"--> Scheduler
    TrainingLoop --"Apply updated parameters"--> Models
```

Sources: [CHANGELOG.md:72-75](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:244-247]()

### Configuration

Parameters can be scheduled to change over time by specifying transition points in the configuration. For example, the entropy coefficient can be set to decrease from 0.5 to 0.05 over 2,000,000 steps:

```yaml
entropy_coeff:
  - [0, 0.5]      # Start with a value of 0.5
  - [2000000, 0.05]  # Linearly decrease to 0.05 by step 2,000,000
```

### Supported Parameters

The scheduler can adjust various parameters during training, including:
- Learning rates
- Entropy coefficients
- Exploration parameters
- Loss coefficients

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:244-247]()

## PyTorch Lightning Integration

WarpDrive integrates with PyTorch Lightning to leverage its training utilities, callbacks, and distributed training capabilities.

```mermaid
flowchart TB
    subgraph "WarpDrive Components"
        EnvWrapper["EnvWrapper"]
        PolicyModels["Policy Models"]
        A2CDDPG["A2C/DDPG Algorithms"]
    end

    subgraph "PyTorch Lightning"
        LightningTrainer["LightningTrainer"]
        LightningCallbacks["Callbacks\nCheckpointing\nLogging\nEarly Stopping"]
        LightningDistributed["Distributed Training"]
    end

    subgraph "WarpDrive Lightning Integration"
        WDLightningTrainer["LightningTrainer"]
        WDLightningModule["LightningModule"]
    end

    EnvWrapper --> WDLightningModule
    PolicyModels --> WDLightningModule
    A2CDDPG --> WDLightningModule
    
    WDLightningModule --> LightningTrainer
    WDLightningTrainer --> LightningCallbacks
    WDLightningTrainer --> LightningDistributed
```

Sources: [CHANGELOG.md:54-56](), [CHANGELOG.md:35-36](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:526-528]()

### Benefits of Lightning Integration

- **Structured Code**: Lightning's modular structure promotes clean, organized code
- **Built-in Features**: Access to Lightning's logging, checkpointing, and early stopping
- **Distributed Training**: Simplified multi-GPU training setup
- **Ecosystem Integration**: Easy integration with other PyTorch-based tools

### Usage

To use the Lightning trainer:

```python
from warp_drive.training.lightning_trainer import LightningTrainer

trainer = LightningTrainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map
)
trainer.train()
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:526-528]()

## Environment Reset Pool

Introduced in Release 2.5, the environment reset pool allows concurrent environment replicas to randomly reset themselves from a predefined pool of initial states.

```mermaid
graph TD
    subgraph "Environment Reset Pool System"
        ResetPool["Reset Pool"]
        ResetController["CUDAEnvironmentReset"]
        EnvReplicas["Environment Replicas"]
    end

    ResetPool --"Provide initial states"--> ResetController
    ResetController --"Reset completed envs"--> EnvReplicas
    EnvReplicas --"Request reset when done"--> ResetController
```

Sources: [CHANGELOG.md:19-20]()

### Implementation

The reset pool feature:
1. Maintains a pool of predefined initial states on the GPU
2. Randomly selects states from this pool when environments need to be reset
3. Applies these states without CPU-GPU transfers
4. Is managed by the `CUDAEnvironmentReset` component

### Usage

To initialize and use the environment reset pool:

```python
# In your environment implementation
env_resetter.init_reset_pool(data_manager)

# During step function execution
env_resetter.reset_when_done(data_manager)
```

Sources: [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:352-355](), [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:316]()

## Continuous Actions Support

Release 2.7 added support for continuous action spaces and the Deep Deterministic Policy Gradient (DDPG) algorithm.

```mermaid
flowchart LR
    subgraph "Action Space Types"
        Discrete["Discrete Actions"]
        MultiDiscrete["Multi-Discrete Actions"]
        Continuous["Continuous Actions"]
    end

    subgraph "Algorithms"
        A2C["A2C Algorithm"]
        PPO["PPO Algorithm"]
        DDPG["DDPG Algorithm"]
    end

    Discrete --> A2C
    Discrete --> PPO
    MultiDiscrete --> A2C
    MultiDiscrete --> PPO
    Continuous --> DDPG
```

Sources: [CHANGELOG.md:6-9]()

### DDPG Implementation

The DDPG algorithm implementation in WarpDrive:
- Supports training with continuous action spaces
- Uses actor-critic architecture
- Includes target networks for stability
- Leverages replay buffer for off-policy learning

### Applications

This feature enables training for environments that require continuous control, such as:
- Pendulum environment
- Continuous Mountain Car
- Any custom environment with continuous action spaces

Sources: [CHANGELOG.md:6-9]()

## Other Advanced Features

### Model Factory

Added in Release 2.3, the ModelFactory class simplifies the management of custom policy models.

```mermaid
flowchart LR
    subgraph "Model Management"
        ModelFactory["ModelFactory"]
        XavierInit["Xavier Initialization"]
        CustomModels["Custom Models"]
        Trainer["Trainer"]
    end

    ModelFactory --"Create"--> CustomModels
    XavierInit --"Initialize weights"--> CustomModels
    CustomModels --"Used by"--> Trainer
```

Sources: [CHANGELOG.md:27-29]()

### Device Context Management

Release 2.4 introduced improved device context management and autoinit_pycuda, which prevents conflicts between PyTorch and PyCUDA in the GPU context.

Sources: [CHANGELOG.md:22-24]()

### State Replay Functionality

The trainer includes a `fetch_episode_states()` method that can fetch state-action-reward tuples and replay them with argmax policy actions.

Sources: [CHANGELOG.md:28-29]()

## Feature Timeline

The table below summarizes when major advanced features were introduced:

| Feature | Release | Date |
|---------|---------|------|
| Parameter Scheduler | 1.2 | December 2021 |
| Auto-scaling | 1.3 | January 2022 |
| Multi-GPU Support | 1.4 | January 2022 |
| PyTorch Lightning Integration | 1.5 | March 2022 |
| Multi-block Environments | 1.6 | April 2022 |
| PyTorch Lightning v2 Integration | 2.1 | October 2022 |
| Device Context Management | 2.4 | June 2023 |
| Environment Reset Pool | 2.5 | July 2023 |
| Continuous Actions & DDPG | 2.7 | February 2024 |

Sources: [CHANGELOG.md:2-93]()

## Feature Relationships and Dependencies

The following diagram illustrates how advanced features relate to each other and to the core components of WarpDrive:

```mermaid
graph TD
    subgraph "Core Components"
        EnvWrapper["EnvWrapper"]
        Trainer["Trainer"]
        DataManager["CUDA Data Manager"]
        FunctionManager["CUDA Function Manager"]
    end
    
    subgraph "Advanced Features"
        MultiGPU["Multi-GPU Training"]
        AutoScale["Auto-Scaling"]
        ParamScheduler["Parameter Scheduler"]
        LightningIntegration["PyTorch Lightning Integration"]
        ResetPool["Environment Reset Pool"]
        ContinuousActions["Continuous Actions & DDPG"]
        DeviceContext["Device Context Management"]
        ModelFactory["Model Factory"]
    end
    
    EnvWrapper --> ResetPool
    EnvWrapper --> ContinuousActions
    
    Trainer --> MultiGPU
    Trainer --> AutoScale
    Trainer --> ParamScheduler
    Trainer --> LightningIntegration
    
    DataManager --> DeviceContext
    
    FunctionManager --> DeviceContext
    
    ParamScheduler --> Trainer
    
    MultiGPU --> LightningIntegration
    
    ModelFactory --> Trainer
```

Sources: [CHANGELOG.md:2-93](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-47]()

This diagram shows how advanced features build upon or extend core components, and how some advanced features interact with each other. For example, PyTorch Lightning integration can leverage Multi-GPU training capabilities, while the Parameter Scheduler directly interfaces with the Trainer.

---

