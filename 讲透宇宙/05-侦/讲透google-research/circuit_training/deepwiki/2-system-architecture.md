<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 2 System Architecture · fetched 2026-11-24 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [circuit_training/environment/environment.py](circuit_training/environment/environment.py)
- [circuit_training/learning/learner.py](circuit_training/learning/learner.py)
- [circuit_training/learning/train_ppo_lib.py](circuit_training/learning/train_ppo_lib.py)
- [docs/PRETRAINING.md](docs/PRETRAINING.md)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Circuit Training system, which uses reinforcement learning to optimize integrated circuit placement. It covers the main components of the system and their interactions for optimizing circuit placement focusing on wirelength, congestion, and density metrics. For details about the circuit environment implementation, see [Circuit Environment](#3). For training pipeline specifics, see [Training Pipeline](#4). For information about DREAMPlace integration, see [DREAMPlace Integration](#5).

## Overall Architecture

### High-Level System Overview

```mermaid
graph TD
    subgraph "Circuit Training System"
        Environment["CircuitEnv\nEnvironment"]
        PPOTraining["PPO Training Pipeline"]
        DREAMPlace["DREAMPlace Integration"]
        PlacementUtils["Placement Utilities"]
        Models["Neural Network Models"]
        DistributedInfra["Distributed Infrastructure"]
    end
    
    Environment --> PlacementUtils
    Environment --> DREAMPlace
    PPOTraining --> Environment
    PPOTraining --> Models
    PPOTraining --> DistributedInfra
    DREAMPlace --> PlacementUtils
    
    Netlist[("Netlist\n(Circuit Description)")] --> Environment
    InitPlacement[("Initial Placement")] --> Environment
    
    PPOTraining --> FinalPlacement[("Optimized\nPlacement")]
```

Sources: [circuit_training/environment/environment.py:133-302](), [README.md:57-77]()

The Circuit Training system follows a reinforcement learning approach to chip floorplanning:

1. **Inputs**: The system takes a circuit netlist (describing components and connections) and an initial placement as inputs.

2. **Reinforcement Learning Environment**: The `CircuitEnv` class provides the simulation environment where the agent interacts by sequentially placing macros.

3. **Hybrid Placement Strategy**: 
   - The RL agent is responsible for macro placement
   - Analytical placers (DREAMPlace or force-directed) handle standard cell placement
   - Optional coordinate descent fine-tunes the final placement

4. **Output**: The system produces an optimized placement that balances wirelength, congestion, and density metrics.

## Distributed Training Architecture

Circuit Training uses a distributed architecture to scale reinforcement learning training across multiple actors, which is essential for handling complex circuit placement problems efficiently.

```mermaid
graph TD
    subgraph "Distributed Training Infrastructure"
        RB["ReverbServer\n(Replay Buffer)"]
        VC["ReverbVariableContainer\n(Policy Distribution)"]
        
        subgraph "Training Process"
            Train["train_ppo\n(Policy Optimization)"]
            PPOAgent["CircuitPPOAgent"]
            Learner["CircuittrainingPPOLearner"]
        end
        
        subgraph "Data Collection"
            Collect1["ppo_collect\n(Experience Generation)"]
            Collect2["ppo_collect\n(Experience Generation)"]
            CollectN["ppo_collect\n(Experience Generation)"]
        end
        
        Eval["eval\n(Policy Evaluation)"]
    end
    
    Collect1 --> |"Trajectories"| RB
    Collect2 --> |"Trajectories"| RB
    CollectN --> |"Trajectories"| RB
    RB --> |"Experiences"| Learner
    Learner --> |"Updated Policy"| VC
    Train --> Learner
    Train --> PPOAgent
    VC --> |"Latest Policy"| Collect1
    VC --> |"Latest Policy"| Collect2
    VC --> |"Latest Policy"| CollectN
    VC --> |"Latest Policy"| Eval
    
    PPOAgent --> PolicyModel["GCN Policy Network"]
    PPOAgent --> ValueModel["GCN Value Network"]
```

Sources: [circuit_training/learning/train_ppo_lib.py:142-391](), [circuit_training/learning/learner.py:40-280]()

### Key Components

1. **Reverb Server**: Central storage for experience collection
   - Maintains separate tables for different netlists when pre-training
   - Enables efficient experience replay for training

2. **Variable Container**: Distributes policy parameters
   - Ensures all collectors use consistent, up-to-date policy parameters
   - Synchronizes training across distributed workers

3. **Collector Jobs**: Generate placement experiences
   - Multiple parallel actors interact with `CircuitEnv` instances
   - Each collector can be assigned to a specific netlist (for pre-training)
   - Experiences are stored in the Reverb replay buffer

4. **CircuittrainingPPOLearner**: Optimizes the policy
   - Samples experiences from the replay buffer
   - Updates neural network parameters using PPO algorithm
   - Applies per-sequence preprocessing for advantage calculation
   - Pushes updated parameters to the variable container

5. **Evaluation Job**: Measures policy performance
   - Runs independently to assess current policy quality
   - Reports metrics like wirelength, congestion, and density

### Training Flow

The training process operates as follows:

1. The `train_ppo` function initializes the policy networks, optimizer, and training infrastructure
2. Collector jobs generate experiences by placing circuit components using the current policy
3. Experiences are filtered based on model ID to ensure on-policy learning
4. Learner samples from the replay buffer and performs multiple epochs of PPO updates
5. Updated policy parameters are distributed via the variable container
6. After each iteration, the replay buffer is cleared to maintain on-policy data

The learning rate follows a cosine decay schedule over the training steps, gradually reducing from `init_learning_rate` to a fraction of it (controlled by the `alpha` parameter).

## Circuit Environment

The `CircuitEnv` class is the reinforcement learning environment that simulates circuit placement, defining the observation space, action space, and reward function.

```mermaid
graph LR
    subgraph "Circuit Environment (CircuitEnv)"
        ObsExtractor["ObservationExtractor"]
        ObsConfig["ObservationConfig"]
        ActionSpace["Action Space\n(Grid Placement)"]
        RewardFunc["cost_info_function\n(Wirelength, Congestion, Density)"]
        CDPlacer["CoordinateDescentPlacer"]
    end
    
    PlcClient["PlacementCost (PLC)"] --> ObsExtractor
    PlcClient --> RewardFunc
    ObsExtractor --> ObsConfig
    
    subgraph "Standard Cell Placement"
        SoftMacroPlacer["SoftMacroPlacer"]
        FDPlacement["fd_placement_schedule"]
    end
    
    CircuitEnv["CircuitEnv"] --> ObsExtractor
    CircuitEnv --> ActionSpace
    CircuitEnv --> RewardFunc
    CircuitEnv --> SoftMacroPlacer
    CircuitEnv --> FDPlacement
    CircuitEnv --> CDPlacer
    CDPlacer --> PlcClient
    SoftMacroPlacer --> PlcClient
```

Sources: [circuit_training/environment/environment.py:133-666]()

### Key Components

1. **ObservationExtractor**: Extracts features from the circuit state
   - Provides information about macro sizes, positions, and connectivity
   - Generates graph neural network features including node features and adjacency information

2. **Action Space**: Defines possible placement actions
   - Grid-based representation of the canvas (typically 64x64)
   - Each action corresponds to placing a macro at a specific grid location
   - Includes action masking to prevent illegal placements

3. **Reward Function**: Evaluates placement quality via `cost_info_function`
   - Combines wirelength, congestion, and density metrics with configurable weights
   - Terminal reward provided only when all macros are placed

4. **PlacementCost**: Core representation of the circuit
   - Manages the netlist data structure
   - Provides cost metrics for different placements
   - Handles macro placement operations

### Environment Workflow

The `CircuitEnv` operates through the following workflow:

1. **Initialization**: Load netlist and create the placement cost object
2. **Reset**: Start a new episode by unplacing all nodes
3. **Step**: Process agent action to place a macro
   - Check if the action is feasible
   - Place the macro at the specified location
   - If infeasible, terminate the episode with a penalty
4. **Analytical Placement**: After all macros are placed (or at infeasible states)
   - Place standard cells using either force-directed (FD) or DREAMPlace
5. **Reward Calculation**: Evaluate placement quality based on:
   - Wirelength: The total wire length needed to connect components
   - Congestion: Routing congestion in high-density areas
   - Density: Distribution of components across the canvas

The environment supports different modes for standard cell placement, including force-directed placement and DREAMPlace integration.

## Pre-training and Fine-tuning

The system supports both pre-training on multiple netlists and fine-tuning on specific target netlists:

```mermaid
graph TD
    subgraph "Pre-training"
        NetlistA["Netlist A"]
        NetlistB["Netlist B"]
        NetlistC["Netlist C"]
    end
    
    subgraph "Training Infrastructure"
        RB["Reverb Buffer"]
        Learner["CircuittrainingPPOLearner"]
        Policy["Shared Policy"]
    end
    
    subgraph "Fine-tuning"
        TargetNetlist["Target Netlist"]
    end
    
    NetlistA --> |"Collectors A"| RB
    NetlistB --> |"Collectors B"| RB
    NetlistC --> |"Collectors C"| RB
    
    RB --> Learner
    Learner --> Policy
    
    Policy --> |"Transfer"| TargetPolicy["Fine-tuned Policy"]
    TargetNetlist --> |"Target Collectors"| TargetCollectors["Target Buffer"]
    TargetCollectors --> TargetLearner["Target Learner"]
    TargetLearner --> TargetPolicy
```

Sources: [docs/PRETRAINING.md:1-96]()

### Pre-training Configuration

For pre-training across multiple netlists:

1. The `train_ppo` job receives multiple netlist files and initial placements
2. A single Reverb server creates separate tables for each netlist
3. Collector jobs are assigned specific netlists with corresponding `netlist_index` values
4. The learner samples from all tables and applies variable-length episode processing

### Fine-tuning Configuration

For fine-tuning on a target netlist:

1. Start with a pre-trained model checkpoint
2. Configure collectors and evaluators for the target netlist only
3. Run the same training loop with potentially different hyperparameters

This two-stage approach allows the system to leverage knowledge from many circuit designs and then specialize for specific target netlists.

## Training Hyperparameters

The training process uses several key hyperparameters:

| Hyperparameter | Description | Typical Value |
|----------------|-------------|---------------|
| `sequence_length` | Number of macros in the circuit | Circuit-dependent |
| `num_episodes_per_iteration` | Episodes collected per training iteration | 256 |
| `num_epochs` | Training passes over the collected data | 4 |
| `per_replica_batch_size` | Batch size per GPU/TPU replica | 128 |
| `init_learning_rate` | Initial learning rate | 0.004 |
| `policy_save_interval` | Steps between policy model checkpoints | 1000 |
| `shuffle_buffer_size` | Buffer size for trajectory shuffling | ~3x sequence_length |

Sources: [circuit_training/learning/train_ppo_lib.py:36-52](), [circuit_training/learning/train_ppo_lib.py:132-205]()

## System Advantages

The Circuit Training architecture provides several advantages:

1. **Multi-objective optimization**: Simultaneously balances wirelength, congestion, and density
2. **Knowledge transfer**: Pre-training enables learning from multiple circuit designs
3. **Scalability**: Distributed architecture handles complex circuits with hundreds of macros
4. **Hybrid approach**: Combines RL for macro placement with analytical methods for standard cells
5. **Integration with industry tools**: Works with DREAMPlace for standard cell placement

This architecture allows Circuit Training to optimize circuit placement efficiently while maintaining compatibility with existing EDA workflows.

---

