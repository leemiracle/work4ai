<!-- source: DeepWiki mcp.deepwiki.com · repo idreesshaikh/Autonomous-Driving-in-Carla-using-Deep-Reinforcement-Learning · page 9 Pre-trained Models · fetched 2026-12-07 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [checkpoints/PPO/Town07/checkpoint_ppo_8.pickle](checkpoints/PPO/Town07/checkpoint_ppo_8.pickle)
- [checkpoints/PPO/Town07/checkpoint_ppo_9.pickle](checkpoints/PPO/Town07/checkpoint_ppo_9.pickle)
- [preTrained_models/ppo/Town07/ppo_policy_10_.pth](preTrained_models/ppo/Town07/ppo_policy_10_.pth)
- [preTrained_models/ppo/Town07/ppo_policy_4_.pth](preTrained_models/ppo/Town07/ppo_policy_4_.pth)
- [preTrained_models/ppo/Town07/ppo_policy_9_.pth](preTrained_models/ppo/Town07/ppo_policy_9_.pth)

</details>



This document outlines the pre-trained reinforcement learning models available in this repository, their locations, loading procedures, and usage guidelines. These models can be used directly for autonomous driving in CARLA without additional training.

For information about implementing new models, see [Reinforcement Learning Agents](#6), and for extending or further training these models, refer to [Training and Evaluation](#10).

## Model Overview

The repository includes pre-trained models for autonomous driving using both PPO (Proximal Policy Optimization) and DDQN (Dueling Deep Q-Network) approaches. These models have been trained on specific CARLA town environments and have learned to navigate while avoiding obstacles.

### Model Hierarchy

```mermaid
flowchart TD
    subgraph "Pre-Trained Models"
        PPO["PPO Models"] --> PPO_Town07["Town07 Models"]
        PPO_Town07 --> PPO_Policy["ppo_policy_9_.pth"]
        
        DDQN["DDQN Models"] --> DDQN_Town07["Town07 Models"]
        DDQN_Town07 --> DDQN_Policy["ddqn_policy.pth"]
    end
    
    subgraph "Checkpoints"
        PPO_CK["PPO Checkpoints"] --> PPO_CK_Town07["Town07 Checkpoints"]
        PPO_CK_Town07 --> CK8["checkpoint_ppo_8.pickle"]
        PPO_CK_Town07 --> CK9["checkpoint_ppo_9.pickle"]
        
        DDQN_CK["DDQN Checkpoints"] --> DDQN_CK_Town07["Town07 Checkpoints"]
    end
    
    PPO_Policy -.-> CK9
```

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`, `checkpoints/PPO/Town07/checkpoint_ppo_8.pickle`, `checkpoints/PPO/Town07/checkpoint_ppo_9.pickle`

## Model File Locations

The pre-trained models are stored in two main directories:

1. **Pre-Trained Models Directory**: Contains production-ready models that have completed training
   - PPO models: `preTrained_models/ppo/{town_name}/{model_file}`
   - DDQN models: `preTrained_models/ddqn/{town_name}/{model_file}`

2. **Checkpoints Directory**: Contains intermediate models saved during training
   - PPO checkpoints: `checkpoints/PPO/{town_name}/checkpoint_ppo_{epoch}.pickle`
   - DDQN checkpoints: `checkpoints/DDQN/{town_name}/checkpoint_ddqn_{epoch}.pickle`

| Algorithm | Type | Path | Description |
|-----------|------|------|-------------|
| PPO | Pre-Trained | `preTrained_models/ppo/Town07/ppo_policy_9_.pth` | Fully trained PPO policy for Town07 |
| PPO | Checkpoint | `checkpoints/PPO/Town07/checkpoint_ppo_9.pickle` | Training state from epoch 9 |
| PPO | Checkpoint | `checkpoints/PPO/Town07/checkpoint_ppo_8.pickle` | Training state from epoch 8 |

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`, `checkpoints/PPO/Town07/checkpoint_ppo_8.pickle`, `checkpoints/PPO/Town07/checkpoint_ppo_9.pickle`

## Model Architecture and Integration

The pre-trained models are part of a broader autonomous driving pipeline that combines perception and decision-making. Here's how the models integrate with the rest of the system:

```mermaid
flowchart LR
    subgraph "Perception"
        Camera["Camera Input"] --> VAE["VAE Encoder"]
        VAE --> LatentState["Latent State"]
    end
    
    subgraph "Decision Making"
        LatentState --> PreTrainedModel["Pre-Trained Model\n(PPO or DDQN)"]
        PreTrainedModel --> Action["Driving Actions"]
    end
    
    subgraph "Execution"
        Action --> Vehicle["CARLA Vehicle"]
        Vehicle --> Camera
    end
```

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Loading Pre-trained Models

The system provides mechanisms to load pre-trained models in both the continuous action space (PPO) and discrete action space (DDQN) driver scripts.

### Loading PPO Models

For continuous action models, the PPO agent loads the pre-trained weights as follows:

```mermaid
sequenceDiagram
    participant Driver as "continuous_driver.py"
    participant Agent as "PPOAgent"
    participant Policy as "ActorCritic"
    participant File as "ppo_policy_9_.pth"
    
    Driver->>Agent: create_agent(args)
    Note over Agent: If load_model=True
    Agent->>Policy: Initialize model
    Agent->>File: Load weights
    File-->>Policy: Transfer weights
    Policy-->>Agent: Model ready
    Agent-->>Driver: Agent initialized
```

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

### Loading DDQN Models

For discrete action models, the DDQN agent loads the pre-trained weights in a similar manner:

```mermaid
sequenceDiagram
    participant Driver as "discrete_driver.py"
    participant Agent as "DQNAgent"
    participant Network as "DuelingDQNetwork"
    participant File as "ddqn_policy.pth"
    
    Driver->>Agent: create_agent(args)
    Note over Agent: If load_model=True
    Agent->>Network: Initialize model
    Agent->>File: Load weights
    File-->>Network: Transfer weights
    Network-->>Agent: Model ready
    Agent-->>Driver: Agent initialized
```

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Using Pre-trained Models

To use the pre-trained models, you need to specify the model path when running the driver scripts. The following command-line arguments are relevant:

### For PPO (Continuous Action Space):

```
python continuous_driver.py \
  --load_model True \
  --model_path preTrained_models/ppo/Town07/ppo_policy_9_.pth \
  --test True
```

### For DDQN (Discrete Action Space):

```
python discrete_driver.py \
  --load_model True \
  --model_path preTrained_models/ddqn/Town07/ddqn_policy.pth \
  --test True
```

The `--test True` flag puts the system in evaluation mode, which disables exploration and uses the model purely for inference.

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Checkpoint Information

The checkpoint files (`.pickle`) contain training state information alongside the model weights. These can be used to resume training from a specific point.

For PPO, checkpoints store:
- Cumulative reward score
- Episode number
- Total timesteps
- Action standard deviation

Example from `checkpoint_ppo_9.pickle`:

| Parameter | Value |
|-----------|-------|
| Cumulative Score | ~2200 (approximate) |
| Episode | 136 |
| Timestep | 2,170,968 |
| Action Standard Deviation | 0.1 |

Sources: `checkpoints/PPO/Town07/checkpoint_ppo_9.pickle`

## Model Performance Characteristics

The pre-trained PPO model for Town07 (`ppo_policy_9_.pth`) has the following characteristics:

1. **Neural Network Structure**: Actor-Critic architecture with multiple layers
   - Actor network: Maps observations to continuous actions
   - Critic network: Evaluates state values

2. **Performance Metrics**:
   - Successfully navigates Town07 with minimal collisions
   - Can handle various traffic situations and road layouts
   - Performs best in conditions similar to its training environment

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Guidelines for Using Pre-trained Models

When using the pre-trained models, consider the following best practices:

1. **Environment Compatibility**: Models are most effective in environments similar to their training environment (e.g., Town07)

2. **VAE Compatibility**: Ensure you're using the same VAE encoder as was used during training

3. **Hyperparameter Consistency**: When testing, use the same hyperparameters that were used during training (see [Hyperparameters](#8))

4. **Extending Models**: To improve model performance in new environments, consider fine-tuning existing models rather than training from scratch (see [Training and Evaluation](#10))

5. **Evaluation**: Systematically evaluate model performance before deployment

Sources: `preTrained_models/ppo/Town07/ppo_policy_9_.pth`

## Conclusion

Pre-trained models provide a starting point for autonomous driving in CARLA without the need to train from scratch. They encapsulate learned driving behaviors that can be immediately deployed or further refined through additional training.

By using these models, you can quickly set up a working autonomous driving system and then focus on improving specific aspects of the driving behavior to suit your particular requirements.

---

