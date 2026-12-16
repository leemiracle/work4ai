<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 4 Training Pipeline · fetched 2026-11-24 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/learning/eval_lib.py](circuit_training/learning/eval_lib.py)
- [circuit_training/learning/learner.py](circuit_training/learning/learner.py)
- [circuit_training/learning/ppo_collect_lib.py](circuit_training/learning/ppo_collect_lib.py)
- [circuit_training/learning/train_ppo.py](circuit_training/learning/train_ppo.py)
- [circuit_training/learning/train_ppo_lib.py](circuit_training/learning/train_ppo_lib.py)
- [circuit_training/model/create_models_lib.py](circuit_training/model/create_models_lib.py)

</details>



The Circuit Training Pipeline implements a distributed reinforcement learning system for optimizing circuit placement. It uses Proximal Policy Optimization (PPO) to train an agent that learns to place macros efficiently on a chip, optimizing for wirelength, congestion, and density. This page details the architecture and components of the training pipeline, focusing on how data and model parameters flow through the system.

For information about the environment the agent interacts with, see [Circuit Environment](#3). For details on the neural network architecture used by the agent, see [Neural Network Models](#4.2).

## Training Architecture Overview

The training pipeline uses a distributed architecture to efficiently collect experience and optimize the policy. The system consists of four main components:

1. **Central Parameter Servers**: Shared variable storage and replay buffer
2. **Collectors**: Multiple actors that interact with environments and collect experience
3. **Learner**: Processes batches of experience to update the policy
4. **Evaluator**: Periodically evaluates the latest policy

```mermaid
flowchart TD
    subgraph "Training Pipeline Architecture"
        subgraph "Parameter Servers"
            VarContainer["ReverbVariableContainer\n(Policy Parameters)"]
            ReplayBuffer["Reverb Replay Buffer\n(Experience Storage)"]
        end
        
        subgraph "Collectors"
            Collector1["PPO Collector 1"]
            Collector2["PPO Collector 2"]
            CollectorN["PPO Collector N"]
        end
        
        Learner["CircuittrainingPPOLearner\n(Gradient Updates)"]
        Evaluator["Policy Evaluator"]
        
        Collector1 --> |"Trajectories"| ReplayBuffer
        Collector2 --> |"Trajectories"| ReplayBuffer
        CollectorN --> |"Trajectories"| ReplayBuffer
        
        ReplayBuffer --> |"Experience Batches"| Learner
        
        Learner --> |"Updated Policy"| VarContainer
        VarContainer --> |"Latest Policy"| Collector1
        VarContainer --> |"Latest Policy"| Collector2
        VarContainer --> |"Latest Policy"| CollectorN
        VarContainer --> |"Latest Policy"| Evaluator
        
        Learner --> |"Checkpoints"| Checkpoints[("Policy\nCheckpoints")]
        Learner --> |"Metrics"| TensorBoard[("TensorBoard\nSummaries")]
        Evaluator --> |"Metrics"| TensorBoard
    end
```

Sources: [circuit_training/learning/train_ppo_lib.py:142-391](), [circuit_training/learning/ppo_collect_lib.py:44-157](), [circuit_training/learning/eval_lib.py:162-269]()

## Training Workflow

The training process follows these steps:

1. Initialize the agent with actor/value networks
2. Launch multiple parallel collectors that interact with environments
3. Collectors generate experience and store it in the replay buffer
4. The learner samples experience, computes gradients, and updates the policy
5. The variable container distributes the updated policy to collectors
6. The evaluator periodically tests the latest policy

```mermaid
sequenceDiagram
    participant Train as train_ppo.py
    participant Collector as Collectors
    participant ReplayBuffer as Replay Buffer
    participant Learner as PPO Learner
    participant VarContainer as Variable Container
    participant Evaluator as Evaluator
    
    Note over Train: Initialize networks & environment
    Train->>VarContainer: Initialize policy variables
    
    par Collect Experience
        loop
            Collector->>VarContainer: Get latest policy
            Collector->>Collector: Interact with environment
            Collector->>ReplayBuffer: Store trajectories
        end
    and Learn Policy
        loop
            Learner->>ReplayBuffer: Sample experience batch
            Learner->>Learner: Compute gradients
            Learner->>Learner: Update policy networks
            Learner->>VarContainer: Push updated policy
        end
    and Evaluate Policy
        loop
            Evaluator->>VarContainer: Get latest policy
            Evaluator->>Evaluator: Evaluate in environment
            Evaluator->>Evaluator: Log metrics
        end
    end
```

Sources: [circuit_training/learning/train_ppo.py:287-361](), [circuit_training/learning/train_ppo_lib.py:143-177](), [circuit_training/learning/train_ppo_lib.py:356-391]()

## System Components

### PPO Learner

The `CircuittrainingPPOLearner` is responsible for training the policy by processing experience collected by the actors. Key functions include:

- Consuming experience from the replay buffer
- Preprocessing trajectories with advantage calculation
- Dividing data into minibatches
- Running multiple training epochs on each batch
- Updating the policy network weights
- Saving checkpoints and logging metrics

The learner filters experience based on the current model ID to ensure only on-policy data is used for updates.

```mermaid
flowchart LR
    subgraph "CircuittrainingPPOLearner"
        direction LR
        DataLoading["Dataset Creation"]
        Filtering["Filter by model_id"]
        Preprocess["Preprocess\n(Advantage Calculation)"]
        Minibatch["Create Minibatches"]
        Training["PPO Update"]
        Checkpoint["Save Checkpoints"]
    end
    
    DataLoading --> Filtering
    Filtering --> Preprocess
    Preprocess --> Minibatch
    Minibatch --> Training
    Training --> Checkpoint
    Training --> NextIter["Increment model_id"]
```

Sources: [circuit_training/learning/learner.py:40-280]()

### PPO Collectors

Collectors run in parallel to interact with the circuit environment and gather experience:

- Each collector maintains its own environment instance
- They fetch the latest policy from the variable container
- They execute the policy to generate placement trajectories
- Trajectories are sent to the replay buffer for learner consumption
- Each collector has a configurable episodes-per-model limit

```python
# Key collector parameters:
max_episodes_per_model  # Maximum episodes to collect per policy version
sequence_length         # Length of each episode trajectory
netlist_index           # Which netlist this collector is using
```

Sources: [circuit_training/learning/ppo_collect_lib.py:44-157]()

### Variable Container and Replay Buffer

The training pipeline uses Reverb (Google's data storage system for RL) for two key functions:

1. **Variable Container**: Stores and distributes the latest policy parameters across all components
   - Contains policy network weights
   - Contains training step counter 
   - Contains model ID for tracking policy versions

2. **Replay Buffer**: Stores trajectories collected by actors
   - Each trajectory is tagged with the model ID of the policy that generated it
   - Learner filters trajectories to ensure on-policy learning
   - Supports multiple training tables for different netlists

```mermaid
flowchart TD
    subgraph "Reverb Servers"
        direction LR
        VarTable["Variable Container Table\n- policy_variables\n- train_step\n- model_id"]
        TrainTable0["Training Table 0"]
        TrainTable1["Training Table 1"]
        TrainTableN["Training Table N"]
    end
    
    Push["variable_container.push()"] --> VarTable
    Update["variable_container.update()"] --> VarTable
    
    Collect0["ReverbAddEpisodeObserver\n(netlist_index=0)"] --> TrainTable0
    Collect1["ReverbAddEpisodeObserver\n(netlist_index=1)"] --> TrainTable1
    CollectN["ReverbAddEpisodeObserver\n(netlist_index=N)"] --> TrainTableN
    
    VarTable --> GetVars["policy.variables()"]
    
    TrainTable0 --> Sample["experience_dataset_fn()"]
    TrainTable1 --> Sample
    TrainTableN --> Sample
```

Sources: [circuit_training/learning/train_ppo_lib.py:266-289](), [circuit_training/learning/ppo_collect_lib.py:90-108]()

## Training Configuration and Parameters

The PPO training process is configured with several important parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `sequence_length` | Fixed length of each episode | 134 |
| `per_replica_batch_size` | Batch size per device | 128 |
| `num_epochs` | Number of passes through the same data | 4 |
| `num_episodes_per_iteration` | Episodes to train on per iteration | 256 |
| `init_learning_rate` | Initial learning rate | 0.004 |
| `policy_save_interval` | Steps between policy checkpoints | 1000 |
| `max_episodes_per_model` | Max episodes a collector gathers per model version | Configurable |

The learning rate follows a cosine decay schedule over the course of training to improve convergence.

Sources: [circuit_training/learning/train_ppo_lib.py:133-171](), [circuit_training/learning/ppo_collect_lib.py:42-44]()

## Evaluation Process

In parallel with training, an evaluator periodically assesses the performance of the latest policy:

- Loads the current policy from the variable container
- Runs episodes using a greedy (deterministic) version of the policy
- Computes metrics like wirelength, congestion, and density
- Generates visualizations of the placements
- Logs all metrics to TensorBoard for monitoring

The evaluation metrics provide feedback on how well the training is progressing and help identify when the policy reaches convergence.

```python
# Key metrics captured during evaluation:
# - Average episode return (cumulative reward)
# - Average episode length
# - Wirelength
# - Congestion
# - Density
# - Placement visualizations
```

Sources: [circuit_training/learning/eval_lib.py:162-269]()

## Checkpoint Management and Resumption

The training pipeline includes robust checkpoint management:

- Policy checkpoints are saved at regular intervals (controlled by `policy_save_interval`)
- Checkpoints include both the raw model and a SavedModel for deployment
- Training can be resumed from the latest checkpoint after interruption
- Pre-trained policies can be loaded to jumpstart training on new circuits

```mermaid
flowchart TD
    subgraph "Checkpoint Management"
        SavePolicy["PolicySavedModelTrigger\n(Every policy_save_interval steps)"]
        CheckpointDir["root_dir/policy_saved_model"]
        RawPolicy["root_dir/policy_saved_model/raw_policy"]
        PolicyCheck["root_dir/policy_saved_model/policy_checkpoint_*"]
        
        SavePolicy --> |"Save"| CheckpointDir
        CheckpointDir --> RawPolicy
        CheckpointDir --> PolicyCheck
        
        LoadCheck["try_load_checkpoint()"] --> |"Load Latest"| PolicyCheck
        LoadCheck --> |"Resume from step"| TrainStep["train_step"]
    end
```

Sources: [circuit_training/learning/train_ppo.py:190-284](), [circuit_training/learning/train_ppo_lib.py:257-265]()

## Data Processing Pipeline

The learner processes experience data through several transformation steps:

1. Filter trajectories by model ID to ensure on-policy learning
2. Apply preprocessing function for advantage estimation
3. Unbatch trajectories along the time dimension
4. Shuffle data for better training dynamics
5. Create minibatches for optimization
6. Repeat data for multiple epochs

```mermaid
flowchart LR
    subgraph "Data Processing Pipeline"
        direction LR
        Dataset["experience_datasets_fn()"]
        Filter["Filter by model_id"]
        Preprocess["per_sequence_fn\n(PPO Advantage)"]
        Unbatch["Unbatch Time Dimension"]
        Shuffle["Shuffle Buffer"]
        Batch["Batch for Training"]
        Repeat["Repeat num_epochs"]
    end
    
    Dataset --> Filter
    Filter --> Preprocess
    Preprocess --> Unbatch
    Unbatch --> Shuffle
    Shuffle --> Repeat
    Repeat --> Batch
```

Sources: [circuit_training/learning/learner.py:173-232]()

## Multi-Netlist Training

The training pipeline supports training on multiple netlists simultaneously:

- Each netlist has its own replay buffer table
- Collectors are assigned specific netlists
- The learner samples from all replay tables
- Advantage normalization accounts for multiple netlists
- This improves generalization ability across different circuit designs

Sources: [circuit_training/learning/train_ppo.py:304-326](), [circuit_training/learning/train_ppo_lib.py:280-326]()

---

