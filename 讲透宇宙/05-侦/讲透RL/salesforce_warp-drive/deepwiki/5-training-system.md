<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/warp-drive · page 5 Training System · fetched 2026-11-13 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/training/models/fully_connected.py](warp_drive/training/models/fully_connected.py)
- [warp_drive/training/utils/data_loader.py](warp_drive/training/utils/data_loader.py)

</details>



## Purpose and Scope

The Training System is a core component of WarpDrive that manages the reinforcement learning training process. It handles policy model initialization, rollout generation, loss computation, and model parameter updates. This document covers the architecture of the training system, its data flow, policy models, and the training process.

For information about the Environment Wrapper component, see [Environment Wrapper](#3).
For information about CUDA Managers that handle GPU data and function execution, see [CUDA Managers](#4).

## System Architecture

### Training Components and Relationships

```mermaid
graph TD
    subgraph "Training System"
        Trainer["TrainerBase"]
        TrainerA2C["TrainerA2C"]
        TrainerDDPG["TrainerDDPG"]
        PolicyModels["Policy Models"]
        DataLoading["Data Loading"]
    end
    
    subgraph "Environment System"
        EnvWrapper["EnvWrapper"]
        CUDADataManager["CUDADataManager"]
        CUDAFunctionManager["CUDAFunctionManager"]
    end
    
    Trainer --> TrainerA2C
    Trainer --> TrainerDDPG
    Trainer --> PolicyModels
    Trainer --> DataLoading
    Trainer --> EnvWrapper
    
    DataLoading --> CUDADataManager
    EnvWrapper --> CUDADataManager
    EnvWrapper --> CUDAFunctionManager
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:107-115]()

The Training System consists of several key components:

1. **Trainer Base Class**: Central component that orchestrates the training process, including initializing environments, models, and algorithms, managing the training loop, and tracking metrics.

2. **Algorithm-Specific Trainers**: Specialized implementations for different reinforcement learning algorithms (A2C, DDPG, PPO), each with their own parameter update logic.

3. **Policy Models**: Neural network models that represent agent policies, including architectures like `FullyConnected`.

4. **Data Loading Component**: Utilities for creating data placeholders, pushing data to the GPU, and managing training batches.

The Training System interacts closely with the Environment Wrapper, which manages environment execution, and the CUDA Managers, which handle GPU data transfer and function execution.

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-384]()

### Trainer Class Hierarchy

```mermaid
classDiagram
    class TrainerBase {
        +train()
        +_generate_rollout_batch()
        +_sample_actions()
        +_update_model_params()*
        +load_model_checkpoint()
        +graceful_close()
    }
    
    class TrainerA2C {
        +_update_model_params()
    }
    
    class TrainerDDPG {
        +_update_model_params()
    }
    
    class TrainerPPO {
        +_update_model_params()
    }
    
    TrainerBase <|-- TrainerA2C
    TrainerBase <|-- TrainerDDPG
    TrainerBase <|-- TrainerPPO
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-384](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:466-467]()

The `TrainerBase` class provides common functionality for all trainers, including:
- Training loop management via the `train()` method
- Rollout generation with `_generate_rollout_batch()`
- Action sampling with `_sample_actions()`
- Abstract method `_update_model_params()` to be implemented by subclasses
- Model checkpoint loading and saving
- Clean resource management via `graceful_close()`

Algorithm-specific trainers like `TrainerA2C`, `TrainerDDPG`, and `TrainerPPO` inherit from `TrainerBase` and implement the `_update_model_params()` method according to their respective algorithms.

## Policy Models

### Fully Connected Model Architecture

```mermaid
classDiagram
    class ModelBaseFullyConnected {
        +base_initialize()
        +setup_action_properties()
        +setup_model_params()
    }
    
    class FullyConnected {
        +forward(obs, action)
        +fc_dims
        +flattened_obs_size
        +policy_head
        +vf_head
    }
    
    ModelBaseFullyConnected <|-- FullyConnected
```

Sources: [warp_drive/training/models/fully_connected.py:20-90]()

The primary policy model in WarpDrive is the `FullyConnected` class, which implements a fully connected neural network with:

- Customizable hidden layer dimensions via the `fc_dims` parameter
- Support for both discrete and continuous action spaces
- Policy head for action probability output
- Value function head for state-value estimation
- Action masking for enforcing valid action selection

The model's forward pass calculates action probabilities and value function estimates:

```python
def forward(self, obs=None, action=None):
    # Feed through the FC layers
    ip = obs
    for layer in range(len(self.fc)):
        op = self.fc[str(layer)](ip)
        ip = op
    logits = op
    
    # Calculate action probabilities and value function
    ...
    return action_probs, vals
```

Sources: [warp_drive/training/models/fully_connected.py:51-89]()

## Data Management

### Data Structures and Flow

```mermaid
graph TD
    subgraph "Data Structures"
        ObsPlaceholders["Observation Placeholders"]
        ActionPlaceholders["Action Placeholders"]
        RewardPlaceholders["Reward Placeholders"]
        DonePlaceholders["Done Flag Placeholders"]
        ObsBatches["Processed Observation Batches"]
        ActionBatches["Action Batches"]
        RewardBatches["Reward Batches"]
        DoneBatches["Done Flag Batches"]
    end
    
    subgraph "Data Loading Process"
        CreatePlaceholders["create_and_push_data_placeholders()"]
        ProcessObs["_process_observations()"]
        StoreRollout["_store_rollout_step()"]
    end
    
    CreatePlaceholders --> ObsPlaceholders
    CreatePlaceholders --> ActionPlaceholders
    CreatePlaceholders --> RewardPlaceholders
    CreatePlaceholders --> DonePlaceholders
    
    ProcessObs --> ObsBatches
    StoreRollout --> ActionBatches
    StoreRollout --> RewardBatches
    StoreRollout --> DoneBatches
```

Sources: [warp_drive/training/utils/data_loader.py:30-240]()

The data loading system creates and manages various data structures:

1. **Observation Placeholders**: Store environment observations for each agent
2. **Action Placeholders**: Store sampled actions to be sent to the environment
3. **Reward Placeholders**: Store rewards received from the environment
4. **Done Flag Placeholders**: Indicate which environments have completed episodes
5. **Training Batches**: Collect data across multiple environment steps for batch training

The system supports different configurations:
- Shared placeholders for all policies or separate placeholders per policy
- Support for different observation space types (Box, Dict)
- Support for different action space types (Discrete, MultiDiscrete, Box)

The key function `create_and_push_data_placeholders()` handles:
- Validating policy to agent mapping
- Validating observation and action spaces
- Creating appropriate placeholders based on space types
- Pushing placeholders to the GPU
- Creating batch data structures for training

Sources: [warp_drive/training/utils/data_loader.py:145-240]()

## Training Process

### Training Process Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Trainer as "Trainer"
    participant Env as "EnvWrapper"
    participant Models as "Policy Models"
    participant DataLoader as "Data Loader"
    
    User->>Trainer: __init__(env_wrapper, config, policy_map)
    Trainer->>DataLoader: create_and_push_data_placeholders()
    Trainer->>Models: Initialize policy models
    
    User->>Trainer: train()
    
    loop for num_episodes
        Trainer->>Trainer: _generate_rollout_batch()
        
        loop for batch_size_per_env
            Trainer->>Models: forward(observations)
            Models-->>Trainer: action_probs, values
            Trainer->>Trainer: _sample_actions(action_probs)
            Trainer->>Env: step_all_envs(actions)
            Env-->>Trainer: observations, rewards, dones
        end
        
        Trainer->>Trainer: Compute losses
        Trainer->>Models: _update_model_params()
        
        alt if metrics_log_freq reached
            Trainer->>User: Log metrics
        end
        
        alt if model_params_save_freq reached
            Trainer->>User: Save model checkpoint
        end
    end
    
    User->>Trainer: graceful_close()
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-467](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:545-546]()

### Configuration Setup

Training begins with defining a configuration dictionary that specifies all training parameters:

```python
run_config = {
    "env": {
        "num_taggers": 5,
        "num_runners": 100,
        # Environment parameters
    },
    "trainer": {
        "num_envs": 400,  # Number of parallel environments
        "train_batch_size": 10000,  # Total batch size for training
        "num_episodes": 500,  # Number of episodes to train for
    },
    "policy": {
        "runner": {
            "to_train": True,
            "algorithm": "A2C",
            "gamma": 0.98,  # Discount factor
            "lr": 0.005,  # Learning rate
            "model": {
                "type": "fully_connected", 
                "fc_dims": [256, 256]  # Hidden layer dimensions
            },
        },
        "tagger": {
            # Similar parameters for tagger policy
        }
    },
    "saving": {
        "metrics_log_freq": 100,  # How often to log metrics
        "model_params_save_freq": 5000  # How often to save checkpoints
    }
}
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:202-273]()

### Environment and Policy Setup

After configuration, the environment wrapper and policy-to-agent mapping are created:

```python
# Create environment wrapper
env_wrapper = EnvWrapper(
    env_obj=TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",
)

# Define policy to agent mapping
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}
```

The `policy_tag_to_agent_id_map` dictates which agents use which policies, allowing different agent types to have separate policies.

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:302-341]()

### Training Execution

The training process is executed by creating a `Trainer` object and calling its `train()` method:

```python
# Create trainer
trainer = Trainer(env_wrapper, run_config, policy_tag_to_agent_id_map)

# Start training
trainer.train()

# Clean up resources when done
trainer.graceful_close()
```

During training, the `Trainer`:
1. Resets environments at the start of each episode
2. Generates rollouts by stepping through environments multiple times
3. Evaluates policy models to get action probabilities
4. Samples actions from the probabilities
5. Steps the environments with the sampled actions
6. Computes losses based on rewards and value estimates
7. Updates policy model parameters using the specified algorithm
8. Logs metrics and saves checkpoints at specified intervals

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-475](), [tutorials/simple-end-to-end-example.ipynb:177-203]()

## Data Flow During Training

```mermaid
graph TD
    subgraph "GPU Memory"
        EnvState["Environment State Data"]
        ObsData["Observation Data"]
        ActionProbs["Action Probabilities"]
        SampledActions["Sampled Actions"]
        RewardData["Reward Data"]
        DoneFlags["Done Flags"]
        ValueEst["Value Estimates"]
        Losses["Loss Values"]
    end
    
    subgraph "Processing"
        Forward["Policy Forward Pass"]
        ActionSample["Action Sampling"]
        EnvStep["Environment Step"]
        LossCalc["Loss Calculation"]
        ParamUpdate["Parameter Update"]
    end
    
    EnvState --> ObsData
    ObsData --> Forward
    Forward --> ActionProbs
    Forward --> ValueEst
    ActionProbs --> ActionSample
    ActionSample --> SampledActions
    SampledActions --> EnvStep
    EnvStep --> EnvState
    EnvStep --> RewardData
    EnvStep --> DoneFlags
    
    ObsData --> LossCalc
    RewardData --> LossCalc
    ValueEst --> LossCalc
    LossCalc --> Losses
    Losses --> ParamUpdate
    ParamUpdate --> Forward
```

Sources: [warp_drive/training/utils/data_loader.py:30-240](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-475]()

The key innovation of the WarpDrive training system is keeping all data and computation on the GPU throughout the training process, minimizing costly CPU-GPU transfers. This diagram shows how data flows within GPU memory during training:

1. **Environment State Data**: Raw environment state residing in GPU memory
2. **Observation Data**: Processed observations extracted from environment state
3. **Policy Forward Pass**: Neural network evaluation of observations
4. **Action Probabilities**: Output from policy networks
5. **Action Sampling**: Stochastic selection of actions based on probabilities
6. **Environment Step**: Advancing environment state based on actions
7. **Loss Calculation**: Computing RL algorithm losses from rewards and values
8. **Parameter Update**: Applying gradients to policy networks

This tight GPU-contained feedback loop enables the high performance of WarpDrive compared to traditional CPU-based or hybrid CPU-GPU RL implementations.

## Advanced Features

### Multi-GPU Training

```mermaid
graph TD
    subgraph "Distributed Training Architecture"
        CP["CPU Host Process"]
        
        subgraph "GPU 0"
            GP0["GPU Worker 0"]
            M0["Policy Models 0"]
            E0["Environments 0"]
        end
        
        subgraph "GPU 1"
            GP1["GPU Worker 1"]
            M1["Policy Models 1"]
            E1["Environments 1"]
        end
        
        subgraph "GPU n"
            GPn["GPU Worker n"]
            Mn["Policy Models n"]
            En["Environments n"]
        end
    end
    
    CP --> GP0
    CP --> GP1
    CP --> GPn
    
    GP0 <--> GP1
    GP1 <--> GPn
    GP0 <--> GPn
    
    GP0 --> M0
    GP0 --> E0
    GP1 --> M1
    GP1 --> E1
    GPn --> Mn
    GPn --> En
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:22-29]()

WarpDrive supports distributed training across multiple GPUs with the following architecture:

1. **CPU Host Process**: Initializes multiple child processes, one for each GPU
2. **GPU Workers**: Each manages its own WarpDrive instance on a separate GPU
3. **Environment Simulation**: Each GPU runs its own set of parallel environments
4. **Model Synchronization**: Uses PyTorch's DistributedDataParallel for gradient synchronization

To use multi-GPU training, specify the `num_devices` and `device_id` parameters when creating the trainer:

```python
trainer = Trainer(
    env_wrapper,
    run_config,
    policy_tag_to_agent_id_map,
    num_devices=num_gpus,
    device_id=device_id,
)
```

WarpDrive can also automatically determine the optimal number of environments and batch size to maximize GPU utilization through binary search algorithms.

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-19](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:50-67]()

### Parameter Scheduling

WarpDrive supports parameter scheduling for adjusting hyperparameters during training:

```python
"entropy_coeff": [
    [0, 0.5],       # Start with value 0.5 at iteration 0
    [2000000, 0.05] # Linearly decay to 0.05 by iteration 2000000
]
```

This feature enables adaptive hyperparameters that change throughout training:
- Learning rate annealing to fine-tune convergence
- Entropy coefficient decay to balance exploration and exploitation
- Reward scaling adjustments as training progresses

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:244-247]()

## Minimal End-to-End Example

The following example shows a complete but minimal end-to-end training setup:

```python
# Create environment wrapper
env_wrapper = EnvWrapper(
    TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend='pycuda',
)

# Define policy to agent mapping
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}

# Create trainer and train
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)
trainer.train()

# Clean up resources
trainer.graceful_close()
```

Sources: [tutorials/simple-end-to-end-example.ipynb:177-203]()

This example demonstrates the essential steps for using the Training System:
1. Create the environment wrapper 
2. Define the policy-to-agent mapping
3. Create the trainer with configuration
4. Start training
5. Clean up resources when complete

## Summary

The WarpDrive Training System provides a high-performance framework for reinforcement learning by keeping all data and computation on the GPU. It supports multiple RL algorithms, policy models, and environment types, with advanced features like multi-GPU training and parameter scheduling. By minimizing CPU-GPU transfers and maximizing GPU utilization, it achieves significant speedups compared to traditional RL implementations.

---

