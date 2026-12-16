# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ARIANE.md](docs/ARIANE.md)
- [docs/PRETRAINING.md](docs/PRETRAINING.md)
- [tools/README.md](tools/README.md)
- [tools/e2e_smoke_test.sh](tools/e2e_smoke_test.sh)

</details>



Circuit Training (also known as AlphaChip) is an open-source framework for generating chip floorplans using distributed deep reinforcement learning. It implements the methodology described in the 2021 Nature paper "A graph placement methodology for fast chip design" and represents one of the first successful applications of artificial intelligence to physical chip layout optimization. The system is designed to optimize the placement of circuit components on a chip to improve performance metrics like wirelength, congestion, and density.

This page provides a high-level overview of the Circuit Training framework, its architecture, and core components. For installation instructions, see [Installation and Setup](#7). For scaling to multiple training instances, see [Distributed Training](#6).

## System Architecture

Circuit Training is built on [TF-Agents](https://github.com/tensorflow/agents) and TensorFlow 2.x with support for eager execution, distributed training across multiple GPUs, and scaling to hundreds of actors for data collection. The system uses a hybrid approach that combines reinforcement learning for macro placement with analytical methods for standard cell placement.

**Overall System Architecture**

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

Sources: [README.md:9-36](), [README.md:55-77]()

The key components include:

1. **CircuitEnv**: The reinforcement learning environment that models chip placement as a sequential decision problem
2. **PPO Training Pipeline**: Implementation of the Proximal Policy Optimization algorithm for training the agent
3. **Neural Network Models**: Graph Convolutional Networks (GCNs) that process the circuit as a graph to make placement decisions
4. **DREAMPlace Integration**: Connection to the DREAMPlace standard cell placement tool
5. **Distributed Infrastructure**: Components for scaling training across multiple machines

## Reinforcement Learning Approach

Circuit Training uses Proximal Policy Optimization (PPO) to train an agent that learns to place circuit components optimally. The training process is distributed and scales to handle complex chip designs.

**RL Training Pipeline**

```mermaid
graph TD
    subgraph "Distributed Training Infrastructure"
        RB["Reverb Server\n(Replay Buffer)"]
        VC["Variable Container\n(Policy Distribution)"]
        
        subgraph "Training Process"
            Train["train_ppo\n(Policy Optimization)"]
            PPOAgent["CircuitPPOAgent\n(Agent Definition)"]
            Learner["CircuittrainingPPOLearner\n(Training Loop)"]
        end
        
        subgraph "Data Collection"
            Collect1["ppo_collect\n(Experience Generation)"]
            Collect2["ppo_collect\n(Experience Generation)"]
            CollectN["ppo_collect\n(Experience Generation)"]
        end
        
        Eval["eval\n(Policy Evaluation)"]
    end
    
    Collect1 --> RB
    Collect2 --> RB
    CollectN --> RB
    RB --> Learner
    Learner --> VC
    Train --> Learner
    Train --> PPOAgent
    VC --> Collect1
    VC --> Collect2
    VC --> CollectN
    VC --> Eval
    
    PPOAgent --> PolicyModel["GCN Policy Network"]
    PPOAgent --> ValueModel["GCN Value Network"]
```

Sources: [docs/ARIANE.md:8-42](), [README.md:32-36](), [tools/e2e_smoke_test.sh:150-192]()

The training pipeline consists of:
- Multiple collectors that generate experience by placing components in the circuit environment
- A replay buffer (implemented using Reverb) that stores these experiences
- A learner that updates the agent's policy based on collected experiences
- A variable container that distributes the updated policy to collectors
- An evaluator that assesses the quality of the learned policy

## Circuit Environment

The `CircuitEnv` class implements the reinforcement learning environment that represents the chip placement problem:

**Circuit Environment**

```mermaid
graph LR
    subgraph "Circuit Environment (CircuitEnv)"
        ObsExtractor["Observation Extractor"]
        ObsConfig["Observation Config"]
        ActionSpace["Action Space\n(Grid Placement)"]
        RewardFunc["Reward Function\n(Wirelength, Congestion, Density)"]
        CDPlacer["Coordinate Descent\nPlacer (Fine-tuning)"]
    end
    
    PlcClient["Placement Cost (PLC) Client"] --> ObsExtractor
    PlcClient --> RewardFunc
    ObsExtractor --> ObsConfig
    
    subgraph "DREAMPlace Integration"
        SoftMacroPlacer["Soft Macro Placer"]
        DPParams["DREAMPlace Parameters"]
        FDPlacement["Force-Directed Placement"]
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

Sources: [README.md:58-77]()

Key components:
- **Observation Extractor**: Extracts circuit features like node positions, connectivity, and density
- **PlacementCost (PLC) Client**: Interface to the library that evaluates placement quality
- **Action Space**: Defines possible macro placements on a grid
- **Reward Function**: Evaluates placement quality based on wirelength, congestion, and density metrics
- **Coordinate Descent Placer**: Fine-tunes macro placements (optional post-processing)

## DREAMPlace Integration

Circuit Training integrates with DREAMPlace for placing standard cells (the smaller components in a chip design). This integration involves converting between different representation formats and configuring the analytical placement algorithm.

**DREAMPlace Integration**

```mermaid
graph TD
    subgraph "DREAMPlace Integration"
        DPCore["SoftMacroPlacer\n(dreamplace_core.py)"]
        DPUtil["dreamplace_util.py\n(Parameters & Utilities)"]
        PlcConverter["PlcConverter\n(Format Conversion)"]
        PlacedbPlc["PlacedbPlc\n(Adapter Class)"]
    end
    
    PlcClient["PlacementCost Client"] --> PlcConverter
    PlcConverter --> PlaceDB["DREAMPlace PlaceDB"]
    PlacedbPlc --> PlcConverter
    PlacedbPlc --> PlaceDB
    DPCore --> PlacedbPlc
    DPUtil --> DPCore
    DPCore --> NonLinearPlace["DREAMPlace\nNonLinearPlace"]
    
    CircuitEnv["CircuitEnv"] --> DPCore
```

Sources: [README.md:59-70]()

## Key Features

Circuit Training provides several capabilities for chip floorplanning:

| Feature | Description |
|---------|-------------|
| Macro Placement | Places netlists with hundreds of macros |
| Standard Cell Handling | Supports millions of standard cells in clustered format |
| Multiple Objectives | Optimizes wirelength, congestion, and density simultaneously |
| Orientation | Computes both macro location and orientation (flipping) |
| Constraints | Supports alignment constraints, spacing constraints, and fixed macros |
| Integration | Provides integration with DREAMPlace for standard cell placement |
| Scalability | Scales to distributed training across hundreds of actors |

Sources: [README.md:55-76]()

## Distributed Training

One of Circuit Training's key strengths is its ability to scale across multiple machines. For large chip designs, a typical setup might include:

- 1 Replay Buffer(Reverb)/Eval server running 2 jobs (replay buffer and evaluation)
- Multiple Collect servers, each running multiple collect jobs (potentially hundreds)
- 1 Training server (typically with GPUs) running the main training job

For detailed instructions on running at scale, refer to the [Distributed Training](#6) page and the [Ariane RISC-V example](docs/ARIANE.md).

Sources: [docs/ARIANE.md:8-42](), [tools/README.md:1-15]()

## Pre-training

Circuit Training supports pre-training a model on multiple netlists to create a general policy that can be fine-tuned for specific designs. Pre-training significantly improves the system's speed, reliability, and placement quality. See the [Pre-Training Guide](#8) for detailed instructions.

Sources: [docs/PRETRAINING.md:1-17](), [README.md:386-402]()

## Quick Start

For a quick demonstration of the system, you can run the end-to-end smoke test provided with the repository:

```shell
bash tools/e2e_smoke_test.sh --root_dir /tmp/logs
```

This test will start a local Reverb server, multiple collect jobs, and a training job to demonstrate the system's functionality on a small example.

For more detailed experiments, see the [Ariane RISC-V documentation](docs/ARIANE.md) which provides an example of training at scale with a real CPU design.

Sources: [tools/README.md:6-70](), [tools/e2e_smoke_test.sh:16-25]()

---

# Page: System Architecture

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

# Page: Circuit Environment

# Circuit Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/environment/environment.py](circuit_training/environment/environment.py)
- [circuit_training/environment/environment_test.py](circuit_training/environment/environment_test.py)
- [circuit_training/environment/observation_config.py](circuit_training/environment/observation_config.py)
- [circuit_training/environment/observation_config_test.py](circuit_training/environment/observation_config_test.py)
- [circuit_training/environment/observation_extractor.py](circuit_training/environment/observation_extractor.py)
- [circuit_training/environment/observation_extractor_test.py](circuit_training/environment/observation_extractor_test.py)

</details>



The Circuit Environment is the reinforcement learning (RL) environment at the core of the Circuit Training system. It allows RL agents to optimize the placement of integrated circuit components, particularly focusing on macro blocks. The environment handles observation construction, action processing, reward calculation, and integration with analytical placers to complete circuit placement.

For information about the Placement Cost API used by this environment, see [Placement Cost and Utilities](#3.1).

```mermaid
graph TD
    subgraph "Circuit Environment Components"
        CEnv["CircuitEnv"]
        ObsExt["ObservationExtractor"]
        ObsCfg["ObservationConfig"]
        PLC["PlacementCost Client"]
        Reward["cost_info_function\n(Reward Function)"]
        
        AnaPlacer["Analytical Placers"]
        AnaPlacer --> FD["Force-Directed"]
        AnaPlacer --> DP["DREAMPlace"]
        AnaPlacer --> CD["Coordinate Descent"]
    end
    
    CEnv -- "uses" --> ObsExt
    CEnv -- "configures" --> ObsCfg
    ObsExt -- "uses" --> ObsCfg
    CEnv -- "manipulates" --> PLC
    CEnv -- "evaluates with" --> Reward
    CEnv -- "calls" --> AnaPlacer
    
    Circuit[/"Circuit Netlist"/] --> CEnv
    Agent[/"RL Agent"/] -- "takes action" --> CEnv
    CEnv -- "provides observation" --> Agent
    CEnv -- "provides reward" --> Agent
    CEnv -- "produces" --> FinalPlacement[/"Optimized Placement"/]
```

Sources: [circuit_training/environment/environment.py:133-175](), [circuit_training/environment/environment.py:586-606]()

## Overview and Key Concepts

The CircuitEnv class implements a Gym-compatible environment for circuit placement optimization. Key concepts include:

- **Macro Placement**: The primary task is placing macro blocks (large circuit components) on a grid
- **Standard Cell Placement**: After macros are placed, analytical placers handle standard cells
- **Reward Function**: Based on circuit quality metrics like wirelength, congestion, and density
- **Action Space**: Discrete grid positions where macros can be placed
- **Observation Space**: Complex feature set representing circuit state and placement constraints

```mermaid
flowchart TB
    subgraph "Circuit Environment Flow"
        direction TB
        Start["initialize(netlist_file, init_placement)"] --> Reset["env.reset()"]
        Reset --> ObsLoop["Get Observation"]
        ObsLoop --> AgentAction["Agent Selects Action"]
        AgentAction --> Step["env.step(action)"]
        Step --> PlaceMacro["Place Current Macro"]
        PlaceMacro --> CheckDone{"All Macros\nPlaced?"}
        CheckDone -- "No" --> ObsLoop
        CheckDone -- "Yes" --> AnalyticalPlace["Run Analytical Placer\nfor Standard Cells"]
        AnalyticalPlace --> CalculateReward["Calculate Final Reward"]
        CalculateReward --> Output["Output Final Placement"]
    end
```

Sources: [circuit_training/environment/environment.py:538-551](), [circuit_training/environment/environment.py:608-659]()

## Environment Initialization

The CircuitEnv class takes several parameters that control its behavior:

| Parameter | Description |
|-----------|-------------|
| netlist_file | Path to the circuit netlist file |
| init_placement | Path to the initial placement file |
| std_cell_placer_mode | Mode for standard cell placement ('fd' or 'dreamplace') |
| cost_info_fn | Function that calculates the reward |
| node_order | Order in which nodes are placed |
| cd_finetune | Whether to run coordinate descent for fine-tuning |
| save_placement | Whether to save final placement |

During initialization, the environment:
1. Creates a PlacementCost object to represent the circuit
2. Extracts macro indices and grid dimensions
3. Determines the sequence of macros to place
4. Sets up observation extraction through ObservationExtractor
5. Initializes the environment state through reset()

Sources: [circuit_training/environment/environment.py:138-302]()

## Observation System

The observation system has three main components:

1. **ObservationConfig**: Defines observation shapes and spaces
2. **ObservationExtractor**: Extracts features from the circuit state
3. **Features**: Both static (unchanging) and dynamic (changing with each step)

```mermaid
graph TD
    subgraph "Observation Construction"
        ObsExtractor["ObservationExtractor"]
        
        subgraph "Static Features"
            NetlistMeta["Netlist Metadata\n- num_edges\n- num_macros\n- routing_resources"]
            GraphAdj["Graph Adjacency\n- sparse_adj_i/j\n- edge_weights\n- edge_counts"]
            NodeStatic["Node Features\n- macros_w/h\n- node_types"]
        end
        
        subgraph "Dynamic Features"
            NodeLoc["Node Locations\n- locations_x/y\n- is_node_placed"]
            CurrNode["Current Node\n- current_node"]
            Heatmaps["Heatmaps\n- fake_net_heatmap\n- packing_heatmap"]
            ActionMask["Action Mask\n- mask"]
        end
    end
    
    PLC["PlacementCost"] --> ObsExtractor
    ObsExtractor --> StaticFeat["get_static_features()"]
    ObsExtractor --> DynamicFeat["get_dynamic_features()"]
    
    StaticFeat --> NetlistMeta
    StaticFeat --> GraphAdj
    StaticFeat --> NodeStatic
    
    DynamicFeat --> NodeLoc
    DynamicFeat --> CurrNode
    DynamicFeat --> Heatmaps
    DynamicFeat --> ActionMask
    
    NetlistMeta --> FinalObs["Final Observation"]
    GraphAdj --> FinalObs
    NodeStatic --> FinalObs
    NodeLoc --> FinalObs
    CurrNode --> FinalObs
    Heatmaps --> FinalObs
    ActionMask --> FinalObs
```

Sources: [circuit_training/environment/observation_config.py:81-216](), [circuit_training/environment/observation_extractor.py:29-646]()

### Static Features

Static features remain constant throughout an episode:

- **Netlist Metadata**: Information about the overall circuit structure
- **Graph Adjacency**: Connectivity between circuit components
- **Node Features**: Properties of each macro (width, height, type)

These features are extracted once during environment initialization.

Sources: [circuit_training/environment/observation_config.py:31-66](), [circuit_training/environment/observation_extractor.py:119-146]()

### Dynamic Features

Dynamic features change with each step:

- **Node Locations**: Current positions of all placed nodes
- **Current Node**: Index of the node currently being placed
- **Heatmaps**: Visual representations of placement considerations
  - **Fake Net Heatmap**: Highlights locations with good connectivity
  - **Packing Heatmap**: Highlights locations near macros of the same size
- **Action Mask**: Binary mask indicating valid placement positions

These features are updated at each environment step.

Sources: [circuit_training/environment/observation_config.py:68-77](), [circuit_training/environment/observation_extractor.py:593-646]()

## Action Space and Placement Mechanism

The action space is a discrete space representing grid positions on the placement canvas:

```python
@property
def action_space(self) -> gym.spaces.Space:
    return gym.spaces.Discrete(self._observation_config.max_grid_size**2)
```

When an agent selects an action, it translates to a grid position. The environment:
1. Checks if the action is valid using the current mask
2. Translates the position from padded to original canvas coordinates
3. Places the current macro at that position
4. Increments to the next macro

```mermaid
graph TD
    Agent[/"Agent"/] -- "action (integer index)" --> Step["env.step(action)"]
    
    subgraph "Action Processing"
        CheckValid{"Is action valid?\n(mask[action] == 1)"}
        CheckValid -- "No" --> RaiseError["Raise InfeasibleActionError"]
        CheckValid -- "Yes" --> Translate["Translate to original canvas"]
        Translate --> PlaceNode["plc.place_node(node_index, action)"]
        PlaceNode --> Increment["current_node += 1"]
        Increment --> CheckDone{"Is episode done?"}
    end
    
    Step --> CheckValid
    CheckDone -- "Yes (all macros placed)" --> AnalyticalPlacer["Run analytical_placer()"]
    CheckDone -- "No (more macros to place)" --> GetObs["Generate new observation"]
    CheckDone -- "Yes (infeasible state)" --> Infeasible["Handle infeasible state"]
    
    AnalyticalPlacer --> CalculateReward["Calculate reward"]
    Infeasible --> CalculateReward
    GetObs --> Return["Return (obs, reward, done, info)"]
    CalculateReward --> Return
    
    Return --> Agent
```

Sources: [circuit_training/environment/environment.py:553-585](), [circuit_training/environment/environment.py:608-659]()

## Reward Mechanism

The reward is calculated based on the quality of the final circuit placement, with three main components:

1. **Wirelength**: Total length of all wires connecting components
2. **Congestion**: Measure of routing congestion in high-density areas
3. **Density**: Distribution of components across the canvas

```mermaid
graph TD
    subgraph "cost_info_function"
        IsDone{"done == True?"}
        IsDone -- "No" --> ZeroReward["Return 0.0"]
        IsDone -- "Yes" --> GetCosts["Calculate costs"]
        
        GetCosts --> WireLength["wirelength = plc.get_cost()"]
        GetCosts --> Congestion["congestion = plc.get_congestion_cost()"]
        GetCosts --> Density["density = plc.get_density_cost()"]
        
        WireLength -- "* wirelength_weight" --> Combine["Weighted sum"]
        Congestion -- "* congestion_weight" --> Combine
        Density -- "* density_weight" --> Combine
    end
    
    Combine --> ProxyCost["proxy_cost"]
    CircuitEnv["CircuitEnv.step()"] -- "Calls" --> cost_info_function
    ProxyCost -- "Negated (-cost)" --> Reward["Final reward"]
    Reward --> Agent[/"Agent"/]
```

The environment uses a sparse reward structure - zero reward for intermediate steps and the final placement quality as the terminal reward.

Sources: [circuit_training/environment/environment.py:83-129]()

## Analytical Placers

After the RL agent places all macros, the environment uses analytical placers to place the standard cells:

### Force-Directed Placement (FD)

A physics-based algorithm that treats connections as springs and places components to minimize spring energy.

### DREAMPlace

An integrated placement optimization tool that uses deep learning techniques to accelerate analytical placement.

### Coordinate Descent (CD)

A fine-tuning algorithm that optimizes macro orientations after initial placement.

```mermaid
flowchart TD
    subgraph "analytical_placer()"
        CheckMode{"std_cell_placer_mode?"}
        CheckMode -- "'dreamplace'" --> DreamPlace["DREAMPlace\n1. Update placedb with fixed macros\n2. Run placement algorithm\n3. Write locations back to plc"]
        CheckMode -- "'fd'" --> FD["Force-Directed\nRun fd_placement_schedule()"]
    end
    
    subgraph "Circuit Environment"
        Step["step()"] -- "When done=True" --> Analytical["analytical_placer()"]
        Cost["Calculate final cost/reward"]
        CD{"cd_finetune?"}
    end
    
    Analytical --> Cost
    Cost -- "If best so far" --> CD
    CD -- "Yes" --> CDFine["Run Coordinate Descent"]
    CD -- "No" --> SavePlace["Save placement"]
    CDFine --> SavePlace
    
    DreamPlace --> Circuit
    FD --> Circuit
    Circuit("Circuit with placed\nmacros and standard cells")
```

Sources: [circuit_training/environment/environment.py:586-606](), [circuit_training/environment/environment.py:438-447]()

## Integration with Training System

The Circuit Environment is designed to work with the TF-Agents reinforcement learning framework:

```mermaid
graph TD
    subgraph "Training System Integration"
        CircuitEnv["CircuitEnv"] --> GymWrapper["suite_gym.wrap_env()"]
        GymWrapper --> ActionClipWrapper["ActionClipWrapper"]
        ActionClipWrapper --> TFPyEnv["TFPyEnvironment"]
        
        TFPyEnv --> PPOCollector["PPO Collector\n(Experience Collection)"]
        TFPyEnv --> Evaluator["Policy Evaluator"]
        
        PPOCollector --> ReverbBuffer["Reverb Replay Buffer"]
        ReverbBuffer --> PPOLearner["PPO Learner\n(Policy Update)"]
        PPOLearner --> Policy["Updated Policy"]
        
        Policy --> PPOCollector
        Policy --> Evaluator
    end
```

The `create_circuit_environment()` function wraps the CircuitEnv in Gym and TF-Agents wrappers for compatibility with the training pipeline.

Sources: [circuit_training/environment/environment.py:663-675]()

## Key Environment Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| std_cell_placer_mode | 'fd' | Analytical placer for standard cells ('fd' or 'dreamplace') |
| wirelength_weight | 1.0 | Weight of wirelength in reward calculation |
| density_weight | 1.0 | Weight of density in reward calculation |
| congestion_weight | 0.5 | Weight of congestion in reward calculation |
| save_placement | False | Whether to save final placements |
| cd_finetune | False | Run coordinate descent fine-tuning |
| max_grid_size | 128 | Maximum grid size for the observation space |

Sources: [circuit_training/environment/environment.py:83-129](), [circuit_training/environment/environment.py:138-175](), [circuit_training/environment/observation_config.py:88-96]()

## Performance Considerations

The environment includes metrics to track performance:
- **DREAMPLACE_RUNTIME**: Time spent in DREAMPlace analytical placement
- **TOTAL_EPISODE_RUNTIME**: Total time for the complete episode

Handling infeasible states is important for performance:
- If an agent takes an invalid action, an `InfeasibleActionError` is raised
- If no valid actions remain during placement, the episode terminates with `INFEASIBLE_REWARD`
- The `mixed_size_dp_at_infeasible` parameter allows running DREAMPlace mixed-size placement when encountering an infeasible state

Sources: [circuit_training/environment/environment.py:42-44](), [circuit_training/environment/environment.py:46-65](), [circuit_training/environment/environment.py:136-137]()

---

# Page: Placement Cost and Utilities

# Placement Cost and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/dreamplace/dreamplace_util.py](circuit_training/dreamplace/dreamplace_util.py)
- [circuit_training/environment/placement_util.py](circuit_training/environment/placement_util.py)
- [circuit_training/environment/placement_util_test.py](circuit_training/environment/placement_util_test.py)
- [circuit_training/environment/plc_client.py](circuit_training/environment/plc_client.py)
- [circuit_training/environment/plc_client_test.py](circuit_training/environment/plc_client_test.py)
- [circuit_training/grouping/README.md](circuit_training/grouping/README.md)
- [docs/PLACEMENT_COST.md](docs/PLACEMENT_COST.md)

</details>



## Introduction

This page documents the PlacementCost API and utilities for managing circuit placement in the Circuit Training system. PlacementCost is a placement and routing simulator that provides fast estimates of key Quality of Results (QoR) metrics such as wirelength, congestion, and density. The associated utilities help with common placement operations, file handling, and force-directed placement.

For information about using Coordinate Descent for fine-tuning macro placements, see [Coordinate Descent Placement](#3.2). For details on the overall Circuit Environment, see [Circuit Environment](#3).

Sources: [circuit_training/environment/plc_client.py:16-16](), [docs/PLACEMENT_COST.md:1-3]()

## PlacementCost System Architecture

```mermaid
graph TD
    subgraph "PlacementCost System"
        PClient["PlacementCost Client\n(Python)"]
        PWrapper["plc_wrapper_main\n(C++ Binary)"]
        Socket["Unix Socket\nJSON Communication"]

        PClient -->|"sends commands"| Socket
        Socket -->|"returns results"| PClient
        Socket <-->|"bidirectional"| PWrapper
    end

    subgraph "External Components"
        NetlistFile["Netlist File\n(.pb.txt)"]
        PlcFile["Placement File\n(.plc)"]
        CircuitEnv["CircuitEnv\nEnvironment"]
        DreamPlace["DREAMPlace\nStandard Cell Placer"]
    end

    NetlistFile -->|"input"| PClient
    PlcFile <-->|"save/restore"| PClient
    CircuitEnv -->|"uses"| PClient
    PClient -->|"provides metrics to"| CircuitEnv
    DreamPlace -->|"uses through adapter"| PClient
    
    subgraph "Utility Functions"
        CreatePlc["create_placement_cost()"]
        SavePlc["save_placement()"]
        FDPlacement["fd_placement_schedule()"]
        Legalize["legalize_placement()"]
    end
    
    CreatePlc -->|"creates"| PClient
    PClient -->|"managed by"| SavePlc
    PClient -->|"optimized by"| FDPlacement
    PClient -->|"fixed by"| Legalize
```

The PlacementCost system consists of a Python client that communicates with a C++ backend through a Unix socket using JSON messages. The client provides a high-level interface for manipulating placements and calculating metrics, while the backend performs the actual computations.

Sources: [circuit_training/environment/plc_client.py:34-132](), [docs/PLACEMENT_COST.md:9-135]()

## Core Concepts

### Node Types and Circuit Representation

```mermaid
graph TD
    subgraph "Circuit Elements"
        Macros["Macros"]
        Stdcells["Standard Cells"]
        Ports["Ports"]
        Pins["Macro Pins"]
    end
    
    subgraph "Macro Types"
        HardMacro["Hard Macro\n(Fixed IP Blocks)"]
        SoftMacro["Soft Macro\n(Clustered Stdcells)"]
    end
    
    subgraph "Canvas Structure"
        Canvas["Canvas\n(Placement Area)"]
        Grid["Placement Grid\n(rows x columns)"]
        CGrid["Congestion Grid"]
        Blockages["Blockages\n(Restricted Areas)"]
    end
    
    Macros --> HardMacro
    Macros --> SoftMacro
    Canvas --> Grid
    Canvas --> CGrid
    Canvas --> Blockages
    
    Grid -->|"placement of"| Macros
    Grid -->|"placement of"| Stdcells
    Grid -->|"placement of"| Ports
    Macros -->|"contains"| Pins
    CGrid -->|"estimates"| Congestion["Congestion Metrics"]
```

PlacementCost represents a circuit with the following elements:

- **Canvas**: The placement area with width and height (in microns)
- **Grid**: Division of canvas into rows and columns for placement
- **Node Types**:
  - **MACRO**: Large IP blocks (hard macros) or clustered standard cells (soft macros)
  - **STDCELL**: Individual standard cells
  - **PORT**: I/O ports
  - **MACRO_PIN**: Pins on macros for connectivity

Nodes can be fixed (immovable) or movable. The grid system provides discrete placement locations for nodes, while costs are calculated based on continuous coordinates.

Sources: [circuit_training/environment/placement_util.py:52-54](), [docs/PLACEMENT_COST.md:31-73]()

### Cost Metrics

PlacementCost provides three primary metrics to evaluate placement quality:

1. **Wirelength Cost**: Estimates the total wirelength based on half-perimeter wirelength (HPWL) method.
2. **Congestion Cost**: Measures routing congestion, focusing on the most congested areas.
3. **Density Cost**: Evaluates how evenly distributed the elements are across the placement area.

These metrics help guide the placement optimization process in the reinforcement learning environment.

Sources: [circuit_training/environment/placement_util.py:400-404](), [docs/PLACEMENT_COST.md:30-36]()

## PlacementCost API

The PlacementCost class provides a comprehensive API for manipulating circuit placements and calculating metrics. Key method categories include:

### Canvas Configuration

| Method | Description |
|--------|-------------|
| `set_canvas_size(width, height)` | Sets the dimensions of the placement area |
| `set_placement_grid(columns, rows)` | Configures the placement grid resolution |
| `set_congestion_grid(columns, rows)` | Sets the grid used for congestion estimation |
| `create_blockage(minx, miny, maxx, maxy, rate)` | Creates a rectangular blockage area |

### Node Placement

| Method | Description |
|--------|-------------|
| `place_node(node_index, grid_cell_index)` | Places a node at a specific grid cell |
| `update_node_coords(node_index, x, y)` | Updates a node's coordinates directly |
| `update_macro_orientation(node_index, orientation)` | Changes a macro's orientation |
| `fix_node_coord(node_index)` | Makes a node immovable |
| `unplace_node(node_index)` | Removes a node's placement |
| `unplace_all_nodes()` | Clears all unfixed node placements |
| `can_place_node(node_index, grid_cell_index)` | Checks if placement is legal |

### Querying and Costs

| Method | Description |
|--------|-------------|
| `get_wirelength()` | Returns the total estimated wirelength |
| `get_congestion_cost()` | Returns the average routing congestion |
| `get_density_cost()` | Returns the average density |
| `get_cost()` | Returns the normalized wirelength cost |
| `get_node_location(node_index)` | Gets a node's (x,y) coordinates |
| `get_node_type(node_index)` | Returns a node's type |
| `get_node_width_height(node_index)` | Gets a node's dimensions |
| `get_macro_indices()` | Returns indices of all macros |
| `is_node_soft_macro(node_index)` | Checks if a macro is a soft macro |

### File Operations

| Method | Description |
|--------|-------------|
| `restore_placement(filename)` | Loads placement from file |
| `save_placement(filename, comments)` | Saves placement to file |
| `save_placement_pnr(output_file, original_netlist, metis_groups_file, eda_tool, project)` | Generates placement TCL file for PNR tools |

Sources: [circuit_training/environment/plc_client.py:76-125](), [docs/PLACEMENT_COST.md:11-135]()

## Placement Utilities

The placement_util.py file provides various utility functions that enhance the PlacementCost API with higher-level operations.

### Creating and Configuring PlacementCost

```mermaid
flowchart LR
    subgraph "create_placement_cost"
        direction TB
        Input["Inputs:
        - netlist_file
        - init_placement
        - spacing params
        - routing params
        - blockages"]
        
        Parse["Parse canvas size,
        grid dimensions
        from comments"]
        
        Config["Configure:
        - Canvas size
        - Grid dimensions
        - Routes per micron
        - Routing allocation
        - Congestion params"]
        
        Load["Load initial
        placement if provided"]
        
        Fix["Fix port coordinates
        Fix macros by regex"]
        
        Output["Return configured
        PlacementCost object"]
    end
    
    Input --> Parse
    Parse --> Config
    Config --> Load
    Load --> Fix
    Fix --> Output
```

The `create_placement_cost` function is the primary way to initialize a PlacementCost object with proper configuration. It handles:

1. Creating the PlacementCost with a netlist file
2. Setting canvas size and grid dimensions
3. Configuring routing parameters
4. Adding blockages
5. Loading initial placement (if provided)
6. Fixing port coordinates
7. Setting up proper congestion estimation

Sources: [circuit_training/environment/placement_util.py:194-310]()

### Node and Coordinate Utilities

Several utility functions help with manipulating nodes and coordinates:

- `nodes_of_types`: Iterates through nodes of specified types
- `get_node_xy_coordinates`: Gets coordinates of all placed nodes
- `get_macro_orientations`: Gets orientations of all macros
- `restore_node_xy_coordinates`: Updates node coordinates from a saved state
- `restore_macro_orientations`: Updates macro orientations from a saved state
- `get_node_locations`: Gets grid locations of nodes
- `get_node_ordering_by_size`: Orders nodes by area

Sources: [circuit_training/environment/placement_util.py:33-62](), [circuit_training/environment/placement_util.py:686-702]()

### Placement File Operations

The utilities provide functions for working with placement files:

- `extract_attribute_from_comments`: Extracts metadata from file comments
- `extract_sizes_from_comments`: Gets canvas and grid dimensions from comments
- `get_blockages_from_comments`: Gets blockage information from comments
- `save_placement`: Saves placement with detailed metadata

The `save_placement` function creates a comprehensive header with information about the placement, including dimensions, costs, routing parameters, and node counts.

Sources: [circuit_training/environment/placement_util.py:81-106](), [circuit_training/environment/placement_util.py:110-134](), [circuit_training/environment/placement_util.py:137-176](), [circuit_training/environment/placement_util.py:360-426]()

### Force Directed Placement

```mermaid
flowchart LR
    subgraph "Force Directed Placement"
        direction TB
        Params["Parameters:
        - num_steps
        - io_factor
        - move_distance_factors
        - attract_factor
        - repel_factor"]
        
        Forces["Force types:
        - Attraction between connected nodes
        - Repulsion to avoid congestion
        - I/O attraction"]
        
        Movement["Movement:
        - Limited per step
        - Based on canvas size
        - Multiple iterations"]
        
        Result["Optimized standard
        cell placement"]
    end
    
    Params --> Forces
    Forces --> Movement
    Movement --> Result
```

The `fd_placement_schedule` function provides a force-directed placement algorithm:

1. Connected nodes attract each other based on connectivity strength
2. Nodes repel each other to reduce congestion and overlap
3. The algorithm runs in multiple phases with different parameters
4. Maximum movement distance is controlled for each phase

This algorithm is primarily used for standard cell placement but can also move macros.

Sources: [circuit_training/environment/placement_util.py:429-476]()

### Legalization and Blockages

The utilities also provide functions for ensuring legal placements:

- `legalize_placement`: Places nodes legally on the grid
- `place_near`: Places a node legally, close to a desired location
- `fix_macros_by_regex`: Fixes macros based on name patterns
- `create_blockages_by_spacing_constraints`: Creates blockages for spacing constraints

Sources: [circuit_training/environment/placement_util.py:770-804](), [circuit_training/environment/placement_util.py:734-751](), [circuit_training/environment/placement_util.py:807-833](), [circuit_training/environment/placement_util.py:836-911]()

## Common Workflows

### Creating and Initializing PlacementCost

The typical flow for creating a PlacementCost object starts with the `create_placement_cost` utility:

```python
plc = create_placement_cost(
    netlist_file='path/to/netlist.pb.txt',
    init_placement='path/to/initial.plc',
    overlap_threshold=4e-3,
    congestion_smooth_range=5,
    macro_macro_x_spacing=0.1,
    macro_macro_y_spacing=0.1,
    horizontal_routes_per_micron=70.33,
    vertical_routes_per_micron=74.51
)
```

This creates a properly configured PlacementCost object with:
- Canvas size and grid dimensions from the files
- Routing capacity parameters
- Congestion estimation settings
- Initial placement loaded (if provided)

Sources: [circuit_training/environment/placement_util.py:194-210]()

### Modifying Placements

After creating a PlacementCost object, you can modify the placement:

1. Use `unplace_all_nodes()` to clear existing placements
2. For each node, use `place_node(node_index, grid_cell)` to place it
3. Use `update_macro_orientation(node_index, orientation)` to set orientations
4. Call `fix_node_coord(node_index)` to make certain nodes immovable

For optimization, use the force-directed placement:

```python
fd_placement_schedule(
    plc,
    num_steps=(100, 100, 100),
    attract_factor=(100.0, 1.0e-3, 1.0e-5),
    repel_factor=(0.0, 1.0e6, 1.0e7),
    move_macros=False
)
```

Finally, call `legalize_placement(plc)` to ensure the placement is legal.

Sources: [circuit_training/environment/placement_util.py:429-476](), [circuit_training/environment/placement_util.py:770-804]()

### Evaluating Placement Quality

To evaluate the quality of a placement:

1. Call `get_wirelength()` to get the total wirelength
2. Call `get_congestion_cost()` to get congestion metrics
3. Call `get_density_cost()` to get density metrics
4. Call `get_cost()` to get the normalized wirelength cost

These metrics are used by the reinforcement learning environment to guide the optimization process.

Sources: [circuit_training/environment/placement_util.py:400-404]()

### Saving and Restoring Placements

To save a placement:

```python
save_placement(plc, 'path/to/output.plc', user_comments='Custom comments')
```

The saved file includes comprehensive metadata about the placement.

To restore a placement:

```python
plc.restore_placement('path/to/saved.plc')
```

This loads the saved node positions and orientations.

Sources: [circuit_training/environment/placement_util.py:360-426]()

## Summary

The PlacementCost API and utilities form a core component of the Circuit Training system, providing fast estimation of placement quality metrics and functions for manipulating circuit placements. These components enable the reinforcement learning environment to efficiently explore the placement solution space and optimize for wirelength, congestion, and density.

The system bridges the gap between the abstract reinforcement learning environment and the physical constraints of circuit design, allowing the agent to learn effective placement strategies through interaction and feedback.

Sources: [circuit_training/environment/plc_client.py:16-132](), [circuit_training/environment/placement_util.py:15-911]()

---

# Page: Coordinate Descent Placement

# Coordinate Descent Placement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/environment/coordinate_descent_placer.py](circuit_training/environment/coordinate_descent_placer.py)

</details>



## Purpose and Scope

This document describes the Coordinate Descent Placement algorithm used in the Circuit Training system for fine-tuning macro placements. Coordinate Descent (CD) is employed as a local optimization technique to refine the positions and orientations of macros after initial placement, improving metrics such as wirelength, congestion, and density.

For information about the overall circuit environment, see [Circuit Environment](#3), and for details about the integration with DREAMPlace for standard cell placement, see [DREAMPlace Integration](#5).

## Algorithm Overview

Coordinate Descent is an iterative optimization algorithm that adjusts one coordinate (in this case, one macro's position or orientation) at a time while keeping others fixed. For circuit placement, this involves:

1. Selecting one macro at a time in a predefined order
2. Testing different positions and/or orientations for that macro
3. Choosing the position/orientation that minimizes the placement cost
4. Optionally running standard cell placement after macro moves

```mermaid
flowchart TD
    subgraph "Coordinate Descent Algorithm"
        start["Start Placement"]
        initMacros["Initialize with Current Placement"]
        forEachEpoch["For Each Epoch"]
        forEachMacro["For Each Macro"]
        unplaceMacro["Unplace Macro"]
        findBestLoc["Find Best Location/Orientation"]
        placeMacro["Place Macro at Best Location"]
        checkStdcells["Place Standard Cells?"]
        placeStdcells["Place Standard Cells"]
        checkConvergence["Check Convergence"]
        end["End Placement"]
        
        start --> initMacros
        initMacros --> forEachEpoch
        forEachEpoch --> forEachMacro
        forEachMacro --> unplaceMacro
        unplaceMacro --> findBestLoc
        findBestLoc --> placeMacro
        placeMacro --> checkStdcells
        checkStdcells -- "Yes\n(every N macros)" --> placeStdcells
        checkStdcells -- "No" --> forEachMacro
        placeStdcells --> forEachMacro
        forEachMacro -- "All macros placed" --> checkConvergence
        checkConvergence -- "Converged or\nmax epochs reached" --> end
        checkConvergence -- "Continue" --> forEachEpoch
    end
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:362-371]()

## CoordinateDescentPlacer Class

The `CoordinateDescentPlacer` class implements the coordinate descent algorithm for circuit placement. It can optimize both the positions and orientations of macros while respecting grid constraints and legal orientations.

```mermaid
classDiagram
    class CoordinateDescentPlacer {
        +plc: PlacementCost
        +cost_fn: Callable
        -epochs: int
        -node_order: str
        -use_stdcell_placer: bool
        -stdcell_placer: str
        -k_distance_bounded_search: bool
        -k_distance_bound: int
        -optimize_only_orientation: bool
        +place(): void
        +optimize(epoch: int): void
        +place_node(node: int): void
        +place_stdcells(): void
        +find_best_location(node: int, mask: List, locations: List): Optional[int]
        +find_best_location_orientation(node: int, locations: List, orientations: List): tuple
        +find_best_orientation(node: int, orientations: List): Optional[str]
    }
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:32-44](), [circuit_training/environment/coordinate_descent_placer.py:362-371]()

### Key Configuration Parameters

The `CoordinateDescentPlacer` can be configured with various parameters to control its behavior:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `epochs` | Number of iterations over all nodes | 2 |
| `use_stdcell_placer` | Whether to place standard cells | True |
| `stdcell_placer` | Standard cell placement algorithm ('dreamplace' or 'fd') | 'dreamplace' |
| `node_order` | Order of node placement ('random', 'descending_size_macro_first', 'random_macro_first') | 'random' |
| `accept_bad_stdcell_moves` | Whether to accept stdcell placements that increase cost | False |
| `stdcell_place_every_n_macros` | Run stdcell placement after every N macros | 0 |
| `optimize_only_orientation` | Only optimize orientation, not position | False |
| `k_distance_bounded_search` | Limit search to a neighborhood of current position | True |
| `k_distance_bound` | Size of neighborhood for bounded search | 5 |

Sources: [circuit_training/environment/coordinate_descent_placer.py:36-55]()

## Placement Process

### Node (Macro) Placement

The core of the coordinate descent algorithm is the `place_node` method, which tries to find the optimal position and orientation for a single macro:

```mermaid
flowchart TD
    startNode["Start place_node"]
    isOriOnly{"Optimize Only\nOrientation?"}
    findOri["Find Best Orientation\nKeeping Position Fixed"]
    updateOri["Update Orientation"]
    unplace["Unplace Node from\nCurrent Location"]
    getMask["Get Node Placement Mask"]
    getLocs["Get Valid Locations\nfrom Mask"]
    bounded{"Use K-Distance\nBounded Search?"}
    getLimLocs["Get Locations within\nK Grid Distance"]
    isSoftMacro{"Is Soft Macro?"}
    findLoc["Find Best Location"]
    findLocOri["Find Best Location\nand Orientation"]
    placeNode["Place Node at\nBest Location"]
    placeNodeOri["Place Node and\nUpdate Orientation"]
    endNode["End place_node"]
    
    startNode --> isOriOnly
    isOriOnly -- "Yes" --> findOri
    findOri --> updateOri
    updateOri --> endNode
    isOriOnly -- "No" --> unplace
    unplace --> getMask
    getMask --> getLocs
    getLocs --> bounded
    bounded -- "Yes" --> getLimLocs
    bounded -- "No" --> isSoftMacro
    getLimLocs --> isSoftMacro
    isSoftMacro -- "Yes" --> findLoc
    isSoftMacro -- "No" --> findLocOri
    findLoc --> placeNode
    findLocOri --> placeNodeOri
    placeNode --> endNode
    placeNodeOri --> endNode
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:243-291]()

### Standard Cell Placement

After placing macros, standard cells are placed using either the Force-Directed (FD) approach or DREAMPlace:

```mermaid
flowchart TD
    startStd["Start place_stdcells"]
    getCost["Get Current Cost"]
    saveCoords["Save Current Coordinates"]
    placer{"Which Placer?"}
    fdPlace["Run Force-Directed\nPlacement"]
    dpPlace["Run DREAMPlace\nPlacement"]
    newCost["Get New Cost"]
    isBetter{"Is New Cost\nBetter?"}
    accept["Accept New Placement"]
    reject["Revert to Old Coordinates"]
    endStd["End place_stdcells"]
    
    startStd --> getCost
    getCost --> saveCoords
    saveCoords --> placer
    placer -- "fd" --> fdPlace
    placer -- "dreamplace" --> dpPlace
    fdPlace --> newCost
    dpPlace --> newCost
    newCost --> isBetter
    isBetter -- "Yes OR\naccept_bad_stdcell_moves=True" --> accept
    isBetter -- "No AND\naccept_bad_stdcell_moves=False" --> reject
    accept --> endStd
    reject --> endStd
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:293-323]()

## Integration with Circuit Training System

The Coordinate Descent Placer is used in the Circuit Training environment as a fine-tuning step after the RL agent has placed macros. It helps refine the placement by making local adjustments to improve the overall placement quality.

```mermaid
flowchart TD
    subgraph "Circuit Training Pipeline"
        RLAgent["RL Agent\nMacro Placement"]
        FDPlacement["Force-Directed\nPlacement"]
        CDPlacement["Coordinate Descent\nPlacer"]
        DREAMPlace["DREAMPlace\nStandard Cell Placement"]
        FinalPlacement["Final Optimized\nPlacement"]
    end
    
    RLAgent --> FDPlacement
    FDPlacement --> CDPlacement
    CDPlacement --> DREAMPlace
    DREAMPlace --> FinalPlacement
    
    subgraph "Coordinate Descent Process"
        CDInit["Initialize Placement"]
        CDMacro["Optimize Macro\nPlacement"]
        CDStdcell["Place Standard Cells"]
        CDConverge["Check Convergence"]
    end
    
    CDPlacement --> CDInit
    CDInit --> CDMacro
    CDMacro --> CDStdcell
    CDStdcell --> CDConverge
    CDConverge -- "Not Converged" --> CDMacro
    CDConverge -- "Converged" --> DREAMPlace
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:32-374]()

## Search Optimizations

The Coordinate Descent Placer includes several optimizations to make the search process more efficient:

### K-Distance Bounded Search

Instead of searching all possible grid locations for each macro, the placer can limit the search to positions within K grid distances from the current position. This significantly reduces the search space while still finding good local improvements.

```mermaid
graph TD
    subgraph "K-Distance Bounded Search (k=2)"
        Current["Current Location"]
        N1["Distance 1 Cells"]
        N2["Distance 2 Cells"]
        
        Current --- N1
        N1 --- N2
    end
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:225-241]()

### Probabilistic Search

The `cell_search_prob` parameter controls whether all cells within the K-distance bound are examined. When set to less than 1.0, some candidate positions are randomly skipped, trading off between exploration thoroughness and speed.

### Orientation Optimization

For hard macros, the placer can optimize both position and orientation, or only orientation if `optimize_only_orientation` is set to True. Legal orientations for each macro are determined at initialization time based on the macro's current orientation.

```mermaid
flowchart LR
    subgraph "Orientation Groups"
        NS["North-South Group\nN, FN, S, FS"]
        EW["East-West Group\nE, FE, W, FW"]
    end
    
    MacroType -- "Current Orientation\nN, FN, S, or FS" --> NS
    MacroType -- "Current Orientation\nE, FE, W, or FW" --> EW
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:28-29](), [circuit_training/environment/coordinate_descent_placer.py:106-118]()

## Performance Considerations

### Incremental Cost Calculation

The Coordinate Descent Placer uses incremental cost calculation between macro moves to reduce computation time:

```
# Use incremental cost calculation. We only place stdcells (by default)
# at the end of each CD epoch, after all macros are moved once. Between
# macro moves, incremental cost calculation helps to reduce congestion
# cost calculation.
plc.set_use_incremental_cost(True)
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:99-103]()

### Convergence Criteria

The placer stops iterations when either:
1. The maximum number of epochs is reached, or
2. The relative improvement in cost falls below a threshold (0.1%)

```
if (prev_cost - curr_cost) / prev_cost < 1e-3:
    break
```

Sources: [circuit_training/environment/coordinate_descent_placer.py:369-370]()

## Conclusion

The Coordinate Descent Placer serves as an important fine-tuning step in the Circuit Training system. By iteratively adjusting the position and orientation of each macro one at a time, it can significantly improve placement quality metrics after the initial placement by the RL agent. Its configurable parameters allow for balancing between search thoroughness and computational efficiency.

---

# Page: Training Pipeline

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

# Page: PPO Agent Implementation

# PPO Agent Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/learning/agent.py](circuit_training/learning/agent.py)
- [circuit_training/learning/eval.py](circuit_training/learning/eval.py)
- [circuit_training/learning/ppo_collect.py](circuit_training/learning/ppo_collect.py)
- [circuit_training/model/fully_connected_model_lib.py](circuit_training/model/fully_connected_model_lib.py)
- [circuit_training/model/model_test.py](circuit_training/model/model_test.py)
- [circuit_training/utils/test_utils.py](circuit_training/utils/test_utils.py)

</details>



## Purpose and Scope

This document details the implementation of the Proximal Policy Optimization (PPO) agent used in Circuit Training. The PPO agent is responsible for learning optimal macro placement policies through reinforcement learning. It features several customizations to the standard PPO algorithm to specifically address the challenges of circuit placement optimization.

For information about the neural network models used by the agent, see [Neural Network Models](#4.2). For details about the training pipeline that utilizes this agent, see [Training Pipeline](#4).

## PPO Agent Architecture

The PPO agent in Circuit Training is built on top of TF-Agents' PPO implementation but includes several circuit-specific modifications. The agent consists of an actor network (policy) and a value network that work together to learn optimal macro placement strategies.

```mermaid
graph TD
    subgraph "CircuitPPOAgent"
        Actor["Actor Network\n(Policy Distribution)"]
        Value["Value Network\n(State Value Estimator)"]
        Loss["Loss Function Components"]
        
        Loss -->|"Includes"| PG["Policy Gradient\nLoss"]
        Loss -->|"Includes"| VE["Value Estimation\nLoss"]
        Loss -->|"Includes"| ER["Entropy\nRegularization"]
        Loss -->|"Includes"| KL["KL Divergence\nPenalty"]
    end
    
    Env["Circuit Environment"] -->|"Observations"| CircuitPPOAgent
    CircuitPPOAgent -->|"Actions"| Env
    
    Actor -->|"Produces"| AD["Action Distribution\n(Categorical)"]
    AD -->|"Samples"| Actions["Placement Actions"]
    
    Value -->|"Estimates"| Returns["Expected Returns"]
    Returns -->|"Used for"| PG
</mermaid>

Sources: [circuit_training/learning/agent.py:44-154]()

## CircuitPPOAgent Class

The `CircuitPPOAgent` is a specialized PPO implementation that extends TF-Agents' `PPOAgent` with several key modifications for circuit training:

```mermaid
classDiagram
    class PPOAgent {
        +compute_advantages()
        +compute_return_and_advantage()
        +get_loss()
        +_train()
    }
    
    class CircuitPPOAgent {
        -report_loss_scaling_factor
        -value_warmup_steps
        +compute_return_and_advantage()
        +get_loss()
        +_train()
    }
    
    PPOAgent <|-- CircuitPPOAgent
    
    note for CircuitPPOAgent "Key differences:\n- Uses mean reduction for loss aggregation\n- Bootstraps from second-to-last observation\n- Normalizes advantages differently\n- Supports value network warm-up"
</mermaid>

Sources: [circuit_training/learning/agent.py:44-62]()

The main differences from the standard PPO agent include:

1. **Loss aggregation**: Uses `reduce_mean` instead of `common.aggregate_losses` for improved performance on accelerators
2. **Value bootstrapping**: Uses the second-to-last observation for value bootstrapping instead of the last one
3. **Advantage normalization**: Implements a custom approach to advantage normalization
4. **Value network warm-up**: Supports a warm-up phase where only the value network is trained

### Key Parameters

The agent initialization accepts numerous parameters to customize its behavior:

| Parameter | Description |
|-----------|-------------|
| `time_step_spec` | Specification of the environment time steps |
| `action_spec` | Specification of the action space |
| `optimizer` | Optimizer used for updating the networks |
| `actor_net` | Network for the policy (action distribution) |
| `value_net` | Network for value estimation |
| `importance_ratio_clipping` | Controls clipping in the surrogate PPO objective (default: 0.2) |
| `discount_factor` | Discount factor for future rewards |
| `entropy_regularization` | Coefficient for entropy regularization |
| `value_pred_loss_coef` | Weight of value prediction loss |
| `value_warmup_steps` | Number of steps to only train the value network |

Sources: [circuit_training/learning/agent.py:60-122]()

## Key Components and Methods

### Return and Advantage Computation

The agent computes Monte Carlo returns and advantages for training. It includes customizations for handling incomplete trajectories and episode termination:

```python
# Return calculation uses the second-to-last value prediction for bootstrapping
final_value_bootstrapped = value_preds[:, -2]
returns = value_ops.discounted_return(
    rewards,
    discounts,
    time_major=False,
    final_value=final_value_bootstrapped,
)
```

The advantage calculation is crucial for the PPO algorithm, as it determines which actions should be reinforced. The implementation correctly handles episode boundaries by using episode masks:

```python
# Make discount 0.0 at end of each episode to restart cumulative sum
episode_mask = common.get_episode_mask(next_time_steps)
discounts *= episode_mask
```

Sources: [circuit_training/learning/agent.py:156-261]()

### Loss Calculation

The loss calculation incorporates several components:

1. **Policy gradient loss**: Standard PPO clipped policy gradient loss
2. **Value estimation loss**: MSE between predicted values and calculated returns
3. **Entropy regularization loss**: Encourages exploration
4. **KL penalty loss**: Limits policy deviation (when using adaptive KL penalty)

The agent also supports value-only training during the warm-up phase, allowing the value network to learn before policy updates begin:

```python
total_loss = tf.cond(
    finetune_value_only,
    lambda: ppo_loss.extra.value_estimation_loss,
    lambda: ppo_loss.loss,
)
```

Sources: [circuit_training/learning/agent.py:263-355]()

### Training Process

The `_train` method handles the main training logic:

1. Processes experience trajectories
2. Computes normalized advantages 
3. Sets up gradient tape for tracking computations
4. Calculates losses
5. Applies gradient clipping to prevent large updates
6. Updates network parameters
7. Reports metrics and losses

During training, the agent can be configured to update the adaptive KL penalty and observation/reward normalizers:

```python
if self._initial_adaptive_kl_beta > 0:
    # After update epochs, update adaptive kl beta
    kl_divergence = self._kl_divergence(
        time_steps,
        old_action_distribution_parameters,
        self._collect_policy.distribution(time_steps, policy_state).action,
    )
    kl_divergence *= masked_weights
    self.update_adaptive_kl_beta(kl_divergence)
```

Sources: [circuit_training/learning/agent.py:357-603]()

## Agent Creation Function

The module provides a convenient factory function `create_circuit_ppo_agent` to instantiate the agent with proper configuration. This function handles:

1. Setting up loss scaling factors for distributed training
2. Creating the agent with appropriate parameters
3. Configuring the agent for the specific training strategy (e.g., TPU, GPU)

```python
@gin.configurable
def create_circuit_ppo_agent(
    train_step: tf.Variable,
    action_tensor_spec: types.NestedTensorSpec,
    time_step_tensor_spec: types.TimeStep,
    actor_net: network.Network,
    value_net: network.Network,
    strategy: tf.distribute.Strategy,
    optimizer: Optional[types.Optimizer] = None,
    aggregate_losses_across_replicas: bool = True,
    **kwargs
) -> CircuitPPOAgent:
    # Configure report scaling based on distribution strategy
    if aggregate_losses_across_replicas:
        report_loss_scaling_factor = strategy.num_replicas_in_sync
    else:
        report_loss_scaling_factor = 1.0
        
    # Create and return the agent
    return CircuitPPOAgent(...)
```

Sources: [circuit_training/learning/agent.py:606-635]()

## Integration with Training Pipeline

The PPO agent is integrated into the broader training pipeline through collect and eval processes:

```mermaid
graph TD
    subgraph "Training Pipeline"
        PPOAgent["CircuitPPOAgent"]
        Collector["PPO Collector\n(ppo_collect.py)"]
        Evaluator["Policy Evaluator\n(eval.py)"]
        RB["Replay Buffer"]
    end
    
    Collector -->|"Stores experience"| RB
    RB -->|"Provides batches"| PPOAgent
    PPOAgent -->|"Updates policy"| VC["Variable Container"]
    VC -->|"Distributes policy"| Collector
    VC -->|"Distributes policy"| Evaluator
    
    Collector -->|"Interacts with"| Env["Circuit Environment"]
    Evaluator -->|"Evaluates policy on"| Env
</mermaid>

Sources: [circuit_training/learning/ppo_collect.py:1-115](), [circuit_training/learning/eval.py:1-124]()

### PPO Collection

The collection process uses the current policy to generate experiences:

1. Creates a circuit environment with specified netlist and placement
2. Loads the policy from a variable container
3. Collects trajectories by interacting with the environment
4. Computes advantages and returns
5. Stores the processed experience in a replay buffer

### Policy Evaluation

The evaluation process:

1. Creates a circuit environment, optionally with coordinate descent fine-tuning
2. Loads the latest policy from the variable container
3. Runs the policy to evaluate its performance
4. Records metrics like wirelength, congestion, and density
5. Optionally saves the optimized placement

Sources: [circuit_training/learning/eval.py:80-116]()

## Value Network Warm-up

A distinctive feature of the Circuit Training PPO implementation is the value network warm-up mechanism. This allows the value function to learn reasonable estimates before policy updates begin:

1. During the first `value_warmup_steps` steps, only the value network receives gradient updates
2. This is implemented by conditionally zeroing out policy-related losses
3. The value network is configured with a special flag to only update value-specific layers

This approach helps stabilize learning, especially in the early phases of training when value estimates might be highly inaccurate.

Sources: [circuit_training/learning/agent.py:447-467]()

## Advantages Normalization

The implementation uses a custom approach to normalize advantages:

```python
def _normalize_advantages(advantages, axes=(0), variance_epsilon=1e-8):
  adv_mean, adv_var = tf.nn.moments(x=advantages, axes=axes, keepdims=True)
  normalized_advantages = (advantages - adv_mean) / (
      tf.sqrt(adv_var) + variance_epsilon
  )
  return normalized_advantages
```

This normalization helps stabilize training by reducing the variance in advantage estimates.

Sources: [circuit_training/learning/agent.py:35-40]()

---

# Page: Neural Network Models

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/model/model.py](circuit_training/model/model.py)
- [circuit_training/model/model_lib.py](circuit_training/model/model_lib.py)
- [circuit_training/model/model_lib_test.py](circuit_training/model/model_lib_test.py)

</details>



This document details the neural network architecture used in Circuit Training for processing circuit features and making placement decisions. The model architecture is based on Graph Convolutional Networks (GCNs) specifically adapted for circuit placement tasks. For information about how these models are used within the PPO agent, see [PPO Agent Implementation](#4.1).

## Model Architecture Overview

The Circuit Training system uses a specialized GCN-based neural network architecture to process the circuit as a graph and make placement decisions. The model consists of a shared backbone network that produces both policy decisions (where to place circuit components) and value estimates (how good the current placement is).

```mermaid
graph TD
    subgraph "Circuit Training Model Architecture"
        Input["Circuit Observation\n(Graph Representation)"]
        SharedNetwork["Shared GCN Network"]
        PolicyHead["Policy Head"]
        ValueHead["Value Head"]
        
        Input --> SharedNetwork
        SharedNetwork --> PolicyHead
        SharedNetwork --> ValueHead
        
        PolicyHead --> ActionDistribution["Placement Location\nProbability Distribution"]
        ValueHead --> StateValue["State Value Estimate"]
    end
```

Sources: [circuit_training/model/model_lib.py:65-183](), [circuit_training/model/model.py:31-70]()

## Core Model Components

The model processes circuit features through several specialized components:

```mermaid
graph TD
    subgraph "Model Components"
        input["Input Features"]
        metadata["Metadata Encoder"]
        feature["Feature Encoder"]
        gcn["Edge-Centric GCN Layers"]
        attention["Self-Attention Layer"]
        policy["Policy Head\n(DeConv Network)"]
        value["Value Head\n(FC Network)"]
        
        input --> metadata
        input --> feature
        metadata --> hidden["Hidden Representation"]
        feature --> node["Node Embeddings"] --> gcn
        gcn --> edge["Edge Embeddings"]
        edge --> hidden
        node --> attention --> hidden
        hidden --> policy
        hidden --> value
    end
```

### Input Processing

The model takes as input:

1. **Netlist metadata** - Global information about the circuit 
2. **Node features** - Information about each component (macro)
   - Type (hard macro, soft macro, port cluster)
   - Size (width, height)
   - Current location
   - Placement status
3. **Graph structure** - Connectivity between components
   - Adjacency information
   - Edge weights

These inputs are processed through separate encoders before being fed into the GCN layers.

Sources: [circuit_training/model/model_lib.py:119-136](), [circuit_training/model/model_lib.py:434-498]()

## Edge-Centric GCN Architecture

The model employs a specialized form of GCN that focuses on edge properties rather than node properties. This design choice is motivated by the fact that in circuit placement, wirelength and congestion costs (key optimization objectives) depend primarily on wire (edge) properties rather than macro properties.

```mermaid
graph LR
    subgraph "Edge-Centric GCN Layer"
        N1["Node 1\nEmbedding"]
        N2["Node 2\nEmbedding"]
        Edge["Edge FC Layer"]
        Agg["Aggregation\n(Mean)"]
        
        N1 --> |"Gather"| Edge
        N2 --> |"Gather"| Edge
        Edge --> |"Scatter"| Agg
        Agg --> |"Update"| N1
        Agg --> |"Update"| N2
    end
```

The edge-centric GCN operates through the following steps:

1. **Gather**: Node embeddings are gathered to edges, concatenating embeddings of connected nodes
2. **Edge Processing**: Edge features are processed through fully connected layers
3. **Scatter**: Edge embeddings are scattered back to nodes through mean aggregation
4. **Update**: Node embeddings are updated with a skip connection

This message-passing scheme allows information to flow between connected components, capturing the circuit's topology effectively.

Sources: [circuit_training/model/model_lib.py:266-352](), [circuit_training/model/model_lib.py:531-549]()

## Self-Attention Mechanism

After the GCN layers, the model employs a self-attention mechanism to focus on relevant parts of the circuit when placing the current component. This attention mechanism is based on the dot-product attention style, similar to Luong attention in sequence models.

```mermaid
graph TD
    subgraph "Self-Attention Mechanism"
        CNode["Current Node\nEmbedding"]
        Query["Attention Query Layer"]
        Key["Attention Key Layer"]
        Value["Attention Value Layer"]
        Attention["Attention Layer"]
        Result["Attention Context Vector"]
        
        AllNodes["All Node\nEmbeddings"]
        
        CNode --> Query
        AllNodes --> Key
        AllNodes --> Value
        Query --> Attention
        Key --> Attention
        Value --> Attention
        Attention --> Result
    end
```

The self-attention component helps the model consider relationships between the current node being placed and all other nodes in the circuit graph.

Sources: [circuit_training/model/model_lib.py:155-172](), [circuit_training/model/model_lib.py:354-376]()

## Policy and Value Heads

The model produces two key outputs:

### Value Head

A simple feed-forward network that estimates the expected return (cumulative reward) from the current state. This helps the agent evaluate how good the current placement is.

```
Value Head: Dense(32) → ReLU → Dense(8) → ReLU → Dense(1)
```

### Policy Head (Location)

A specialized deconvolutional network that produces a 2D "heatmap" of placement probabilities across the grid. This architecture allows the model to generate spatial policy outputs.

```mermaid
graph TD
    subgraph "Policy Location Head"
        Input["Hidden Representation"]
        FC["Fully Connected Layer"]
        Reshape["Reshape to 8x8x32"]
        TConv1["TransposeConv2D: 16 filters"]
        TConv2["TransposeConv2D: 8 filters"]
        TConv3["TransposeConv2D: 4 filters"]
        TConv4["TransposeConv2D: 2 filters"]
        TConv5["TransposeConv2D: 1 filter"]
        Flatten["Flatten"]
        Output["Grid Placement\nProbabilities"]
        
        Input --> FC --> Reshape
        Reshape --> TConv1 --> TConv2 --> TConv3 --> TConv4 --> TConv5 --> Flatten --> Output
    end
```

The policy head expands from a dense representation to a grid-based output through consecutive transpose convolution layers, gradually increasing the spatial resolution to match the placement grid.

Sources: [circuit_training/model/model_lib.py:174-183](), [circuit_training/model/model_lib.py:194-264]()

## Model Integration in the RL Framework

The neural network models are integrated into the reinforcement learning framework through three key components:

```mermaid
graph TD
    subgraph "Model Integration in RL Framework"
        SharedModel["GrlModel\n(Shared Network)"]
        PolicyModel["GrlPolicyModel"]
        ValueModel["GrlValueModel"]
        
        SharedModel --> PolicyModel
        SharedModel --> ValueModel
        
        PolicyModel --> |"Categorical Distribution"| Actions["Placement Actions"]
        ValueModel --> |"State Value"| CriticValue["Critic Value"]
        
        Agent["CircuitPPOAgent"] --> |"Uses"| PolicyModel
        Agent --> |"Uses"| ValueModel
    end
```

1. **GrlModel**: Wraps the core `CircuitTrainingModel` and serves as a shared feature extractor
2. **GrlPolicyModel**: Converts logits from the shared model into a categorical distribution over actions
3. **GrlValueModel**: Extracts the value estimate from the shared model

This architecture follows the actor-critic paradigm common in reinforcement learning, where policy and value functions share parameters but have separate output heads.

Sources: [circuit_training/model/model.py:31-70](), [circuit_training/model/model.py:71-136](), [circuit_training/model/model.py:138-172]()

## TPU Optimization

The system includes a specialized model implementation optimized for TPU performance, called `CircuitTrainingTPUModel`. This implementation maintains the same architecture and behavior as the base model but uses TPU-friendly operations, particularly for the graph operations.

The key difference in the TPU-optimized version is the use of `tf.map_fn` for gather and scatter operations, which improves performance on TPUs by avoiding certain operations that don't map well to TPU hardware.

Sources: [circuit_training/model/model_lib.py:608-916](), [circuit_training/model/model.py:42-64]()

## Policy Noise for Exploration

The model includes a mechanism to add Dirichlet noise to the policy distribution, which aids in exploration. This is controlled by the `policy_noise_weight` parameter, which determines how much the noise affects the final policy.

```python
noised_probs = (1.0 - policy_noise_weight) * probs + policy_noise_weight * noise
```

This exploration mechanism is particularly important during training, helping the agent discover better placement strategies.

Sources: [circuit_training/model/model_lib.py:378-392]()

## Model Creation and Usage

Model creation is handled by the `create_grl_models` function, which instantiates the policy and value networks with shared parameters:

```mermaid
graph TD
    subgraph "Model Creation"
        ObsSpec["Observation Spec"]
        ActionSpec["Action Spec"]
        StaticFeatures["Static Features"]
        
        CreateModels["create_grl_models()"]
        
        ObsSpec --> CreateModels
        ActionSpec --> CreateModels
        StaticFeatures --> CreateModels
        
        CreateModels --> SharedNetwork["GrlModel\n(Shared Network)"]
        SharedNetwork --> PolicyNetwork["GrlPolicyModel"]
        SharedNetwork --> ValueNetwork["GrlValueModel"]
    end
```

The created models are used by the PPO agent for training and decision-making in the circuit placement task.

Sources: [circuit_training/model/model.py:174-210]()

## Fine-tuning Mode

The model supports a fine-tuning mode where only the value network is updated while the policy network remains fixed. This is controlled by the `finetune_value_only` parameter, which, when set to `True`, stops the gradient flow to the policy head.

This feature allows for adjusting the value predictions without changing the learned policy, which can be useful for adaptation to new circuits with similar structure but different reward scales.

Sources: [circuit_training/model/model_lib.py:582-603](), [circuit_training/model/model.py:156-165]()

---

# Page: DREAMPlace Integration

# DREAMPlace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/dreamplace/dreamplace_core.py](circuit_training/dreamplace/dreamplace_core.py)
- [circuit_training/dreamplace/dreamplace_main.py](circuit_training/dreamplace/dreamplace_main.py)
- [circuit_training/dreamplace/dreamplace_util.py](circuit_training/dreamplace/dreamplace_util.py)
- [circuit_training/dreamplace/dreamplace_util_test.py](circuit_training/dreamplace/dreamplace_util_test.py)
- [circuit_training/dreamplace/placedb_plc.py](circuit_training/dreamplace/placedb_plc.py)
- [circuit_training/dreamplace/plc_converter.py](circuit_training/dreamplace/plc_converter.py)
- [circuit_training/dreamplace/plc_converter_test.py](circuit_training/dreamplace/plc_converter_test.py)
- [circuit_training/environment/plc_client.py](circuit_training/environment/plc_client.py)
- [circuit_training/environment/plc_client_test.py](circuit_training/environment/plc_client_test.py)
- [docs/PLACEMENT_COST.md](docs/PLACEMENT_COST.md)

</details>



This page documents the integration of DREAMPlace, a GPU-accelerated standard cell placement engine, into the Circuit Training framework. DREAMPlace handles the detailed placement of standard cells and soft macros after the reinforcement learning agent places the hard macros. For information about the Circuit Training environment, see [Circuit Environment](#3).

## Overview

DREAMPlace is a deep learning-based placement engine that optimizes standard cell placement to minimize wirelength, routing congestion, and density. In the Circuit Training pipeline, the RL agent places hard macros (large circuit blocks), and then DREAMPlace places the standard cells (smaller components) around those fixed macros.

```mermaid
graph TD
    subgraph "Circuit Training + DREAMPlace Flow"
        RL["RL Agent"] --> |"Places hard macros"| M["Macro Placement"]
        M --> |"Fixed macro positions"| DP["DREAMPlace"]
        DP --> |"Places standard cells"| SC["Standard Cell Placement"]
        SC --> |"Final placement"| Metrics["Evaluate Metrics<br>(wirelength, congestion, density)"]
    end
```

Sources: [circuit_training/dreamplace/dreamplace_core.py:15-16]()

## System Architecture

The DREAMPlace integration consists of three main components that bridge between Circuit Training's PlacementCost (PLC) representation and DREAMPlace's PlaceDB format:

```mermaid
flowchart TD
    subgraph "DREAMPlace Integration Architecture"
        SMP["SoftMacroPlacer<br>(Main Interface)"]
        PC["PlcConverter<br>(Format Conversion)"]
        PPB["PlacedbPlc<br>(Adapter Class)"]
    end
    
    PLC["PlacementCost<br>(Circuit Representation)"]
    DP["DREAMPlace<br>NonLinearPlace"]
    
    PLC --> |"Circuit data"| PC
    PC --> |"Creates"| PlaceDB["PlaceDB<br>(DREAMPlace format)"]
    SMP --> |"Initializes"| PPB
    PPB --> |"Uses"| PC
    SMP --> |"Invokes"| DP
    PlaceDB --> DP
    DP --> |"Optimization results"| PlaceDB
    PPB --> |"Writes back<br>placement results"| PLC
```

Sources: 
- [circuit_training/dreamplace/dreamplace_core.py:28-37]()
- [circuit_training/dreamplace/placedb_plc.py:25-32]()
- [circuit_training/dreamplace/plc_converter.py:423-427]()

## Core Components

### SoftMacroPlacer

The `SoftMacroPlacer` class serves as the main interface for placing soft macros and standard cells using DREAMPlace. It takes a PLC instance, parameters, and an optional hard macro order.

```mermaid
classDiagram
    class SoftMacroPlacer {
        +__init__(plc, params, hard_macro_order, enable_timeout)
        +place() bool
        -_place() bool
    }
    
    SoftMacroPlacer --> PlacedbPlc: uses
    SoftMacroPlacer --> NonLinearPlace: invokes
```

Key methods:
- `__init__`: Initializes the placer with a PLC instance and DREAMPlace parameters
- `place()`: Executes the placement optimization with a timeout mechanism
- `_place()`: Internal method to run the actual DREAMPlace algorithm

Sources:
- [circuit_training/dreamplace/dreamplace_core.py:27-69]()

### PlcConverter

The `PlcConverter` class handles the conversion between PlacementCost and DREAMPlace PlaceDB formats. It converts nodes (macros, standard cells), pins, nets, and other circuit elements.

```mermaid
classDiagram
    class PlcConverter {
        +__init__(regioning)
        +convert(plc, hard_macro_order) PlaceDB
        +update_macro(db, plc, macro_index)
        +update_num_non_movable_macros(db, plc, num_non_movable_macros)
    }
```

Key methods:
- `convert`: Converts a PLC instance to PlaceDB format
- `update_macro`: Updates information about a specific macro
- `update_num_non_movable_macros`: Updates which macros are considered fixed

Sources:
- [circuit_training/dreamplace/plc_converter.py:423-591]()

### PlacedbPlc

The `PlacedbPlc` class serves as a bridge between DREAMPlace's PlaceDB and PlacementCost, managing the conversion and updates between the two formats.

```mermaid
classDiagram
    class PlacedbPlc {
        +__init__(plc, params, hard_macro_order)
        +read_macro_from_plc(plc, macro_index)
        +read_hard_macros_from_plc(plc)
        +update_num_non_movable_macros(plc, num_non_movable_macros)
        +write_movable_locations_to_plc(plc)
        +update_net_weights(plc)
    }
    
    PlacedbPlc --> PlcConverter: uses
```

Key methods:
- `read_hard_macros_from_plc`: Updates hard macro information from PLC to PlaceDB
- `update_num_non_movable_macros`: Configures which macros are fixed vs. movable
- `write_movable_locations_to_plc`: Writes optimized placements back to PLC

Sources:
- [circuit_training/dreamplace/placedb_plc.py:25-91]()

## Data Flow and Conversion Process

The conversion process between PlacementCost and DREAMPlace's PlaceDB format involves several steps:

```mermaid
flowchart TD
    subgraph "Conversion: PLC to PlaceDB"
        A["1. Convert Canvas Information<br>- Width/Height<br>- Grid dimensions"]
        B["2. Convert Nodes<br>- Soft macros<br>- Hard macros<br>- Standard cells<br>- Ports"]
        C["3. Convert Pins and Nets<br>- Pin offsets<br>- Net connections<br>- Net weights"]
        D["4. Convert Blockages<br>- Create dummy nodes<br>for blockage areas"]
        E["5. Setup Regions<br>- Define placement<br>constraints"]
    end
    
    A --> B --> C --> D --> E
```

The conversion handles special cases including:
- Different coordinate representations (center vs. lower-left corner)
- Node classification (movable vs. fixed)
- Virtual pins for signal connections
- Blockage areas restricted for placement

Sources:
- [circuit_training/dreamplace/plc_converter.py:53-63]() (Canvas)
- [circuit_training/dreamplace/plc_converter.py:71-209]() (Nodes)
- [circuit_training/dreamplace/plc_converter.py:304-391]() (Pins and Nets)
- [circuit_training/dreamplace/plc_converter.py:34-43]() (Blockages)
- [circuit_training/dreamplace/plc_converter.py:590-649]() (Regions)

## DREAMPlace Configuration

DREAMPlace requires specific parameters to operate effectively, configured through the `get_dreamplace_params` function:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `iteration` | Number of optimization iterations | 1000 |
| `target_density` | Target cell density (0-1) | 0.425 |
| `learning_rate` | Optimization learning rate | 0.01 |
| `num_bins_x/y` | Grid dimensions for placement | Based on canvas ratio |
| `gpu` | Whether to use GPU acceleration | False |
| `legalize_flag` | Whether to legalize placement | False |
| `stop_overflow` | Overflow threshold to stop | 0.1 |
| `routability_opt_flag` | Enable routing optimization | False |

Sources:
- [circuit_training/dreamplace/dreamplace_util.py:71-149]()

## Usage in Circuit Training

The primary function for using DREAMPlace in Circuit Training is `optimize_using_dreamplace`:

```mermaid
sequenceDiagram
    participant CT as "Circuit Training"
    participant DP as "optimize_using_dreamplace()"
    participant SMP as "SoftMacroPlacer"
    participant NLP as "NonLinearPlace"
    
    CT->>DP: Call with PLC and parameters
    DP->>SMP: Create SoftMacroPlacer
    SMP->>NLP: Run placement optimization
    NLP-->>SMP: Return optimized placement
    SMP->>DP: Placement complete
    DP->>CT: Write results back to PLC
```

This function:
1. Initializes the `SoftMacroPlacer`
2. Configures movable vs. fixed macros
3. Runs the placement optimization
4. Writes the results back to the PLC instance
5. Logs metrics including wirelength, density, and congestion

Sources:
- [circuit_training/dreamplace/dreamplace_core.py:72-112]()

## Command-Line Usage Example

DREAMPlace can be run directly through the `dreamplace_main.py` utility:

```bash
python -m circuit_training.dreamplace.dreamplace_main \
  --netlist_file=path/to/netlist.pb.txt \
  --init_placement=path/to/initial.plc \
  --output_dir=path/to/output \
  --dp_gpu=True \
  --dp_hard_macro_movable=False
```

Key flags:
- `netlist_file`: Path to the circuit netlist
- `init_placement`: Initial placement of macros
- `output_dir`: Where to save results
- `dp_gpu`: Whether to use GPU acceleration
- `dp_hard_macro_movable`: Whether to allow hard macros to move

Sources:
- [circuit_training/dreamplace/dreamplace_main.py:15-90]()

## Integration with Circuit Environment

In the Circuit Training reinforcement learning loop, DREAMPlace is used for standard cell placement after the RL agent places macros:

```mermaid
flowchart TD
    subgraph "RL Environment Loop"
        Agent["RL Agent"] -->|"Action:<br>Place macro"| CE["CircuitEnv"]
        CE -->|"Macro placed"| DP["DREAMPlace<br>Standard Cell Placement"]
        DP -->|"Updated placement"| Reward["Calculate Reward<br>(wirelength, congestion, density)"]
        Reward -->|"Reward"| Agent
    end
```

This separation of concerns allows:
- RL agent to focus on macro placement (fewer, more impactful decisions)
- DREAMPlace to handle detailed standard cell placement (many cells, complex optimization)
- Combined optimization of both placement types

Sources:
- [circuit_training/dreamplace/dreamplace_core.py:72-112]()

## Performance Considerations

Several factors affect DREAMPlace performance and result quality:

1. **Bin size configuration**: The number of bins (grid cells) affects placement granularity and runtime
2. **Target density**: Lower values create more spread-out placements
3. **GPU acceleration**: Significantly improves performance on large designs
4. **Timeout handling**: Prevents hanging on difficult designs
5. **Deterministic mode**: Enables reproducible results

Sources:
- [circuit_training/dreamplace/dreamplace_util.py:59-68]() (Bin size)
- [circuit_training/dreamplace/dreamplace_core.py:60-69]() (Timeout)

## Conclusion

The DREAMPlace integration provides Circuit Training with a powerful standard cell placement engine that complements the reinforcement learning-based macro placement. This hybrid approach leverages the strengths of both techniques, combining reinforcement learning's ability to make strategic macro placement decisions with DREAMPlace's efficient standard cell optimization.

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/learning/eval_lib.py](circuit_training/learning/eval_lib.py)
- [circuit_training/learning/ppo_collect_lib.py](circuit_training/learning/ppo_collect_lib.py)
- [docs/ARIANE.md](docs/ARIANE.md)
- [tools/README.md](tools/README.md)
- [tools/e2e_smoke_test.sh](tools/e2e_smoke_test.sh)

</details>



This document explains how to scale Circuit Training using distributed reinforcement learning. It covers the architecture of the distributed training system, the roles of different components, and how to configure and run training at scale. For information about the training pipeline itself and PPO algorithm details, see [Training Pipeline](#4).

## System Architecture

The Circuit Training distributed system follows a standard reinforcement learning architecture pattern with specialized components for chip placement. It uses TF-Agents' distributed training capabilities, with Reverb for experience replay and policy/value network distribution.

### Key Components

The distributed training system consists of the following key components:

```mermaid
graph TD
    subgraph "Distributed Circuit Training System"
        RB["Reverb Server\nExperience Replay Buffer"]
        VC["Variable Container\nPolicy Distribution"]
        
        subgraph "Training"
            Learner["CircuittrainingPPOLearner\nPolicy Optimization"]
        end
        
        subgraph "Data Collection"
            C1["ppo_collect\nExperience Generation"]
            C2["ppo_collect\nExperience Generation"]
            C3["ppo_collect\n..."]
        end
        
        Eval["eval\nPolicy Evaluation"]
    end
    
    C1 -->|"Episodes"| RB
    C2 -->|"Episodes"| RB
    C3 -->|"Episodes"| RB
    
    RB -->|"Experiences"| Learner
    
    Learner -->|"Updated Policy"| VC
    
    VC -->|"Latest Policy"| C1
    VC -->|"Latest Policy"| C2
    VC -->|"Latest Policy"| C3
    VC -->|"Latest Policy"| Eval
    
    Logs["TensorBoard\nLogs"] --- Learner
    Logs --- Eval
    Logs --- C1
```

Sources:
- [circuit_training/learning/eval_lib.py:162-270]()
- [circuit_training/learning/ppo_collect_lib.py:42-158]()
- [docs/ARIANE.md:23-41]()

### Data Flow and Component Interactions

The following diagram shows how data flows through the system during training:

```mermaid
sequenceDiagram
    participant Collect as "Collect Jobs"
    participant ReverbServer as "Reverb Server"
    participant Trainer as "PPO Trainer"
    participant VarContainer as "Variable Container"
    participant Eval as "Evaluation Job"
    
    Note over Collect,Eval: System initialization
    Trainer->>VarContainer: Initialize policy parameters
    VarContainer->>Collect: Distribute initial policy
    VarContainer->>Eval: Distribute initial policy
    
    loop Training iterations
        Note over Collect: Multiple collect jobs in parallel
        Collect->>Collect: Generate experiences using current policy
        Collect->>ReverbServer: Send episodes to replay buffer
        ReverbServer->>Trainer: Provide batches of experiences
        Trainer->>Trainer: Update policy using PPO
        Trainer->>VarContainer: Update policy weights
        VarContainer->>Collect: Distribute updated policy
        VarContainer->>Eval: Distribute updated policy
        Eval->>Eval: Evaluate current policy
    end
```

Sources:
- [circuit_training/learning/ppo_collect_lib.py:134-157]()
- [docs/ARIANE.md:33-41]()

## Setting Up Distributed Training

Setting up distributed training requires several machines with appropriate resources. The exact configuration depends on your specific needs, but here's a reference setup based on the Ariane RISC-V example.

### Reference Infrastructure

For production-scale training, a typical setup includes:

| Server Type | Recommended Specs | Purpose | Number |
|-------------|-------------------|---------|--------|
| Reverb/Eval Server | 32+ vCPUs | Hosts replay buffer and evaluation job | 1 |
| Collect Servers | 96+ vCPUs | Run collect jobs to generate experiences | 10-20 |
| Training Server | 8+ GPUs (V100/A100) | Run training job to update policy | 1 |

Sources:
- [docs/ARIANE.md:23-41]()

### Important Configuration Parameters

The distributed training system needs several key parameters to coordinate components:

- `--root_dir`: Base directory for logs and checkpoints (can be a GCS path)
- `--replay_buffer_server_address`: Address of the Reverb server
- `--variable_container_server_address`: Address for policy distribution
- `--netlist_file`: Circuit netlist to optimize
- `--init_placement`: Initial placement file

Sources:
- [docs/ARIANE.md:154-180]()
- [tools/e2e_smoke_test.sh:30-41]()

## Running Distributed Training

The following sections describe how to start each component of the distributed training system.

### 1. Start the Reverb Server

First, start the Reverb server which will host both the replay buffer and the variable container:

```bash
python3.9 -m circuit_training.learning.ppo_reverb_server \
  --root_dir=${ROOT_DIR} \
  --port=${REVERB_PORT}
```

The server will wait for the training job to initialize the policy before accepting collect data.

Sources:
- [docs/ARIANE.md:229-243]()
- [tools/e2e_smoke_test.sh:151-153]()

### 2. Start Collect Jobs

Next, start multiple collect jobs across your collect servers. Each collect job:
- Fetches the latest policy from the variable container
- Collects circuit placement episodes
- Sends them to the replay buffer

```bash
python3.9 -m circuit_training.learning.ppo_collect \
  --root_dir=${ROOT_DIR} \
  --std_cell_placer_mode=dreamplace \
  --replay_buffer_server_address=${REVERB_SERVER} \
  --variable_container_server_address=${REVERB_SERVER} \
  --task_id=${TASK_ID} \
  --netlist_file=${NETLIST_FILE} \
  --init_placement=${INIT_PLACEMENT}
```

For large-scale training, you might need hundreds of collect jobs to keep your GPUs busy during training.

Sources:
- [docs/ARIANE.md:286-308]()
- [circuit_training/learning/ppo_collect_lib.py:42-158]()
- [tools/e2e_smoke_test.sh:156-168]()

### 3. Start the Training Job

The training job updates the policy using the Proximal Policy Optimization (PPO) algorithm:

```bash
python3.9 -m circuit_training.learning.train_ppo \
  --root_dir=${ROOT_DIR} \
  --std_cell_placer_mode=dreamplace \
  --replay_buffer_server_address=${REVERB_SERVER} \
  --variable_container_server_address=${REVERB_SERVER} \
  --sequence_length=134 \
  --gin_bindings='train.num_iterations=200' \
  --netlist_file=${NETLIST_FILE} \
  --init_placement=${INIT_PLACEMENT} \
  --use_gpu
```

The training process alternates between:
1. Waiting for collect jobs to fill the replay buffer
2. Performing gradient updates based on collected experiences
3. Publishing the updated policy through the variable container
4. Clearing the replay buffer for the next iteration (due to PPO being on-policy)

Sources:
- [docs/ARIANE.md:246-283]()
- [tools/e2e_smoke_test.sh:170-182]()

### 4. Start the Evaluation Job

Finally, start the evaluation job to continuously evaluate the latest policy:

```bash
python3.9 -m circuit_training.learning.eval \
  --root_dir=${ROOT_DIR} \
  --std_cell_placer_mode=dreamplace \
  --variable_container_server_address=${REVERB_SERVER} \
  --netlist_file=${NETLIST_FILE} \
  --init_placement=${INIT_PLACEMENT} \
  --output_placement_save_dir=./
```

The evaluation job:
- Fetches the latest policy from the variable container
- Runs full circuit placement episodes with the greedy policy
- Reports metrics including wirelength, congestion, and density
- Saves optimal placements for later analysis

Sources:
- [docs/ARIANE.md:317-330]()
- [circuit_training/learning/eval_lib.py:162-270]()

## Scaling Considerations

### Component Relationships

The following diagram shows how the number of collect jobs affects training throughput:

```mermaid
graph TD
    subgraph "System Components"
        PL["Policy Learning\nRate"]
        NC["Number of\nCollect Jobs"]
        TS["Training\nSpeed"]
        CP["Compute\nPower"]
        TQ["Training\nQuality"]
    end
    
    NC -->|"More jobs fill\nreplay buffer faster"| TS
    CP -->|"More GPUs increase\ngradient update speed"| TS
    PL -->|"Affects how fast policy\nconverges"| TQ
    TS -->|"More iterations in\nsame time"| TQ
```

Sources:
- [docs/ARIANE.md:33-41]()

### Resource Requirements

For an Ariane RISC-V experiment, the following configuration was effective:

- **500 collect jobs** across 20 servers (25 per server) feeding 8 V100 GPUs
- Each iteration of training clears the replay buffer, requiring it to be refilled
- The number of collect jobs directly impacts the training throughput 
- Having fewer collect jobs will slow training but won't impact final quality

Performance parameters that affect quality:
- `per_replica_batch_size`: Larger values generally improve stability
- `num_episodes_per_iteration`: More episodes per iteration improves quality
- `sequence_length`: Must be set appropriate to the netlist complexity

Sources:
- [docs/ARIANE.md:33-41]()
- [docs/ARIANE.md:430-456]()

### Monitoring Training

Monitor your distributed training with TensorBoard:

```bash
tensorboard dev upload --logdir $ROOT_DIR
```

Key metrics to track include:
- Proxy wirelength
- Proxy congestion
- Proxy density
- Rewards per episode
- Policy loss and entropy

Sources:
- [docs/ARIANE.md:332-339]()
- [circuit_training/learning/eval_lib.py:118-159]()

## Practical Example: Docker-Based Deployment

For production training, using Docker containers is recommended for consistent environments. The following diagram shows a Docker-based deployment:

```mermaid
graph TD
    subgraph "Docker-based Deployment"
        DockerCore["circuit_training:core\nDocker Image"]
        
        subgraph "Container Instances"
            CR["Reverb Server\nContainer"]
            CT["Training\nContainer"]
            CC1["Collect\nContainer 1...N"]
            CE["Eval\nContainer"]
        end
        
        GCS["Google Cloud Storage\nor other Storage"]
    end
    
    DockerCore --> CR
    DockerCore --> CT
    DockerCore --> CC1
    DockerCore --> CE
    
    GCS -->|"Load netlist\nand initial placement"| CR
    GCS -->|"Load netlist\nand initial placement"| CT
    GCS -->|"Load netlist\nand initial placement"| CC1
    GCS -->|"Load netlist\nand initial placement"| CE
    
    CT -->|"Save checkpoints\nand logs"| GCS
    CE -->|"Save optimized\nplacements"| GCS
```

Docker image build command:
```bash
docker build --pull --no-cache --tag circuit_training:core \
  --build-arg tf_agents_version="${TF_AGENTS_PIP_VERSION}" \
  --build-arg dreamplace_version="${DREAMPLACE_PATTERN}" \
  --build-arg placement_cost_binary="plc_wrapper_main_${CT_VERSION}" \
  -f "${REPO_ROOT}"/tools/docker/ubuntu_circuit_training ${REPO_ROOT}/tools/docker/
```

For GPU support, use a CUDA-enabled base image:
```bash
docker build --pull --no-cache --tag circuit_training:core \
  --build-arg base_image=nvidia/cuda:11.8.0-cudnn8-devel-ubuntu22.04 \
  --build-arg tf_agents_version="${TF_AGENTS_PIP_VERSION}" \
  --build-arg dreamplace_version="${DREAMPLACE_PATTERN}" \
  --build-arg placement_cost_binary="plc_wrapper_main_${CT_VERSION}" \
  -f "${REPO_ROOT}"/tools/docker/ubuntu_circuit_training ${REPO_ROOT}/tools/docker/
```

Sources:
- [tools/README.md:28-80]()
- [docs/ARIANE.md:190-205]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/PRETRAINING.md](docs/PRETRAINING.md)
- [tools/bootstrap_dreamplace_build.sh](tools/bootstrap_dreamplace_build.sh)
- [tools/build_dreamplace.sh](tools/build_dreamplace.sh)
- [tools/docker/ubuntu_ci](tools/docker/ubuntu_ci)
- [tools/docker/ubuntu_circuit_training](tools/docker/ubuntu_circuit_training)
- [tools/docker/ubuntu_dreamplace_build](tools/docker/ubuntu_dreamplace_build)
- [tox.ini](tox.ini)

</details>



This page provides detailed instructions for installing and configuring the Circuit Training environment. Circuit Training requires specific dependencies and can be installed using Docker (recommended) or locally. For instructions on how to run training after installation, see the [Training Pipeline](#4).

## System Requirements

- **Operating System**: Linux-based OS only
- **Python Version**: Python 3.9 or greater
- **Hardware Requirements**: 
  - For training: GPU recommended (CUDA compatible)
  - For inference: CPU is sufficient

## Installation Options

There are two methods for installing Circuit Training:

1. **Docker-based installation** (Highly Recommended): Provides a consistent environment with all dependencies pre-configured
2. **Local installation**: Direct installation on your system

Both methods are available for stable releases or development (HEAD) versions.

```mermaid
flowchart LR
    subgraph "Installation Methods"
        Docker["Docker\nInstallation"]
        Local["Local\nInstallation"]
    end
    
    subgraph "Version Choices"
        Stable["Stable Release"]
        HEAD["Development (HEAD)"]
    end
    
    User(["User"]) --> Docker
    User --> Local
    Docker --> Stable
    Docker --> HEAD
    Local --> Stable
    Local --> HEAD
    
    Stable --> Setup["Environment\nSetup"]
    HEAD --> Setup
    
    Setup --> Verify["Verification\n(Running Tests)"]
```

Sources: [README.md:79-99]()

## Docker-based Installation (Recommended)

The Docker-based installation provides a consistent environment with all dependencies pre-configured. This is the recommended approach to avoid compatibility issues.

### Preliminary Setup

Before proceeding with installation, set the following environment variables and clone the repository:

```bash
# For stable release
export CT_VERSION=0.0.4
export PYTHON_VERSION=python3.9
export DREAMPLACE_PATTERN=dreamplace_20231214_c5a83e5_${PYTHON_VERSION}.tar.gz
export TF_AGENTS_PIP_VERSION=tf-agents[reverb]

# Clone the repository
git clone https://github.com/google-research/circuit_training.git
git -C $(pwd)/circuit_training checkout r${CT_VERSION}
```

Sources: [README.md:106-119]()

### Building and Testing the Docker Image

```bash
export REPO_ROOT=$(pwd)/circuit_training

# Build the docker image
docker build --pull --no-cache --tag circuit_training:core \
    --build-arg tf_agents_version="${TF_AGENTS_PIP_VERSION}" \
    --build-arg dreamplace_version="${DREAMPLACE_PATTERN}" \
    --build-arg placement_cost_binary="plc_wrapper_main_${CT_VERSION}" \
    -f "${REPO_ROOT}"/tools/docker/ubuntu_circuit_training ${REPO_ROOT}/tools/docker/

# Run the end-to-end smoke test (takes 10-20 minutes)
mkdir -p ${REPO_ROOT}/logs
docker run --rm -v ${REPO_ROOT}:/workspace --workdir /workspace circuit_training:core \
    bash tools/e2e_smoke_test.sh --root_dir /workspace/logs
```

The Docker image builds with the following components:

```mermaid
flowchart TD
    subgraph "Circuit Training Docker Container"
        Base["Ubuntu 20.04 Base Image"]
        Python["Python 3.9"]
        TF["TensorFlow & TF-Agents"]
        DreamPlace["DREAMPlace Binary"]
        PLC["Placement Cost Binary"]
        PyDeps["Python Dependencies"]
    end
    
    Base --> Python
    Python --> PyDeps
    PyDeps --> TF
    PyDeps --> DreamPlace
    Base --> PLC
```

Sources: [README.md:129-141](), [tools/docker/ubuntu_circuit_training:1-112]()

### Using the Docker Container

To run the Circuit Training environment within the Docker container:

```bash
# Interactive shell
docker run -it --rm -v $(pwd)/circuit_training:/workspace --workdir /workspace circuit_training:core bash

# Running a specific script
docker run --rm -v $(pwd)/circuit_training:/workspace --workdir /workspace circuit_training:core \
    python3 -m circuit_training.script_name
```

For GPU support, build the Docker image with CUDA support:

```bash
docker build --build-arg base_image=nvidia/cuda:11.8.0-cudnn8-devel-ubuntu22.04 \
  --tag circuit_training:core -f "${REPO_ROOT}"/tools/docker/ubuntu_circuit_training ${REPO_ROOT}/tools/docker/
```

And run with GPU access:

```bash
docker run --gpus all --rm -v $(pwd)/circuit_training:/workspace --workdir /workspace circuit_training:core \
    python3 -m circuit_training.script_name
```

Sources: [tools/docker/ubuntu_circuit_training:1-17](), [README.md:129-141]()

## Local Installation

Local installation requires manually setting up all dependencies. This approach is more complex but provides more control over the environment.

### Installing DREAMPlace

DREAMPlace is a dependency used for standard cell placement in Circuit Training. Follow these steps to install the pre-compiled version:

```bash
# Set environment variables if not already set
export PYTHON_VERSION=python3.9
export DREAMPLACE_PATTERN=dreamplace_${PYTHON_VERSION}.tar.gz

# Create directory and download DREAMPlace
mkdir -p /dreamplace
curl https://storage.googleapis.com/rl-infra-public/circuit-training/dreamplace/dreamplace_python3.9.tar.gz -o /dreamplace/dreamplace.tar.gz

# Extract the package
tar xzf /dreamplace/dreamplace.tar.gz -C /dreamplace/

# Set PYTHONPATH to include DREAMPlace
export PYTHONPATH="${PYTHONPATH}:/dreamplace:/dreamplace/dreamplace"

# Install system dependencies
apt-get install -y \
    flex \
    libcairo2-dev \
    libboost-all-dev

# Install Python dependencies
pip install pyunpack>=0.1.2 \
    patool>=1.12 \
    timeout-decorator>=0.5.0 \
    matplotlib>=2.2.2 \
    cairocffi>=0.9.0 \
    pkgconfig>=1.4.0 \
    setuptools>=39.1.0 \
    scipy>=1.1.0 \
    numpy>=1.15.4 \
    torch==1.13.1 \
    shapely>=1.7.0
```

Sources: [README.md:274-322]()

### Installing TF-Agents and Placement Cost Binary

```bash
# Install TF-Agents
pip install tf-agents[reverb]
pip install tf-keras

# Using keras-2
export TF_USE_LEGACY_KERAS=1

# Download and install Placement Cost binary
sudo curl https://storage.googleapis.com/rl-infra-public/circuit-training/placement_cost/plc_wrapper_main_${CT_VERSION} \
    -o  /usr/local/bin/plc_wrapper_main
sudo chmod 555 /usr/local/bin/plc_wrapper_main
```

Sources: [README.md:164-174]()

### Verifying the Installation

To verify your installation, run the following basic test:

```bash
# Clone the repository if not already done
git clone https://github.com/google-research/circuit_training.git
cd circuit_training

# Install tox if not already installed
pip install tox

# Run a basic test
tox -e py39-stable -- circuit_training/grouping/grouping_test.py
```

If the test passes, your installation is working correctly.

Sources: [README.md:182-184]()

## Component Dependencies

The Circuit Training system has several key dependencies, with the following components requiring installation:

```mermaid
flowchart TB
    subgraph "Circuit Training System"
        PlcClient["PlacementCost (PLC)\nBinary"]
        TFAgents["TensorFlow Agents"]
        DreamPlace["DREAMPlace"]
        PyDeps["Python Dependencies"]
    end
    
    subgraph "Python Dependencies"
        TF["TensorFlow"]
        Reverb["Reverb\n(Replay Buffer)"]
        Torch["PyTorch\n(for DREAMPlace)"]
        SciPy["SciPy/NumPy"]
        Others["Other Dependencies"]
    end
    
    CircuitEnv["Circuit Environment"] --> PlcClient
    CircuitEnv --> DreamPlace
    
    Training["Training Pipeline"] --> TFAgents
    Training --> Reverb
    
    PlcClient --- OtherLibs["Boost, Cairo, etc."]
    DreamPlace --- Torch
    TFAgents --- TF
    TFAgents --- Reverb
    
    PyDeps --> TF
    PyDeps --> Reverb
    PyDeps --> Torch
    PyDeps --> SciPy
    PyDeps --> Others
```

Sources: [README.md:274-322](), [tox.ini:1-82]()

## Installing Multiple Python Versions (Advanced)

For development or testing purposes, you might need to install Circuit Training for multiple Python versions:

```bash
# Install multiple Python versions
apt-get install -y \
    python3.9-dev python3.9-distutils \
    python3.10-dev python3.10-distutils \
    python3.11-dev python3.11-distutils

# Install pip for each version
curl -O https://bootstrap.pypa.io/get-pip.py
python3.9 get-pip.py
python3.10 get-pip.py
python3.11 get-pip.py

# Install dependencies for each version
for py_ver in python3.9 python3.10 python3.11; do
    $py_ver -m pip install pytest tox tf-agents[reverb] tf-keras
done
```

The CI Docker image provides a reference for multi-Python setup:

Sources: [tools/docker/ubuntu_ci:1-73]()

## Building DREAMPlace from Source (Advanced)

If the pre-compiled DREAMPlace binaries don't work for your system, you can build it from source:

```bash
# Clone DREAMPlace repository
git clone --recursive --branch circuit_training https://github.com/esonghori/DREAMPlace.git

# Install build dependencies
apt-get install -y \
    build-essential \
    aria2 \
    libpng-dev \
    lsof \
    pkg-config \
    wget \
    git \
    libfreetype6-dev \
    libhdf5-serial-dev \
    libzmq3-dev \
    flex \
    bison \
    libcairo2-dev \
    libboost-all-dev

# Install cmake
wget https://cmake.org/files/v3.21/cmake-3.21.0-linux-x86_64.sh
mkdir -p /opt/cmake
sh cmake-3.21.0-linux-x86_64.sh --prefix=/opt/cmake --skip-license
ln -s /opt/cmake/bin/cmake /usr/local/bin/cmake

# Build DREAMPlace
mkdir -p DREAMPlace/build
cd DREAMPlace/build
cmake .. -DCMAKE_INSTALL_PREFIX=dreamplace_build -DPYTHON_EXECUTABLE=$(which python3.9)
make -j10
make install
```

The bootstrap script automates this process:

Sources: [tools/bootstrap_dreamplace_build.sh:1-45](), [tools/build_dreamplace.sh:1-45](), [tools/docker/ubuntu_dreamplace_build:1-48]()

## Troubleshooting

Here are some common issues and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `ImportError: No module named dreamplace.Placer` | PYTHONPATH not set correctly | Export `PYTHONPATH="${PYTHONPATH}:/dreamplace:/dreamplace/dreamplace"` |
| `Segmentation fault` when running Placement Cost | Incompatible binary | Use the version-specific binary: `plc_wrapper_main_${CT_VERSION}` |
| DREAMPlace compilation fails | Missing dependencies | Install all required dependencies from the Docker files |
| CUDA-related errors | Incorrect CUDA/cuDNN version | For GPU support, use compatible CUDA versions (11.8.0 with cuDNN 8) |
| `tensorflow.python.framework.errors_impl.NotFoundError` | Missing shared libraries | Run `ldconfig` or check system library paths |

## Version Compatibility

Circuit Training is versioned to ensure compatibility with its dependencies:

| Release | Branch/Tag | TF-Agents | DREAMPlace Pattern | Placement Cost Binary |
|---------|-----------|-----------|---------------------|----------------------|
| 0.0.4 (Current) | r0.0.4 | tf-agents[reverb]~=0.19.0 | dreamplace_20231214_c5a83e5_python3.9.tar.gz | plc_wrapper_main_0.0.4 |
| 0.0.3 | r0.0.3 | tf-agents[reverb]~=0.16.0 | dreamplace_20230414_b31e8af_python3.9.tar.gz | plc_wrapper_main_0.0.3 |
| 0.0.2 | v0.0.2 | tf-agents[reverb]~=0.16.0 | - | - |
| HEAD | main | tf-agents-nightly[reverb] | dreamplace_python3.9.tar.gz | plc_wrapper_main |

Sources: [README.md:358-375]()

## Next Steps

After completing the installation and setup:

1. Run the [end-to-end smoke test](tools/e2e_smoke_test.sh)
2. Explore the [Ariane RISC-V example](docs/ARIANE.md)
3. For pre-training on multiple netlists, see the [Pre-Training guide](#8)

Sources: [README.md:324-335](), [docs/PRETRAINING.md:1-96]()

---

# Page: Pre-training Guide

# Pre-training Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/PRETRAINING.md](docs/PRETRAINING.md)

</details>



## Purpose and Scope

This guide explains how to pre-train a model in the Circuit Training framework. Pre-training is the process of training a generalized placement model on multiple circuit netlists before fine-tuning it on a specific target netlist. This approach significantly improves placement quality, convergence speed, and reliability compared to training from scratch.

For information about fine-tuning a pre-trained model on a single target netlist, see [Training Pipeline](#4). For specifics on the neural network architecture, see [Neural Network Models](#4.2).

## What is Pre-training?

Pre-training is a learning-based approach where the reinforcement learning agent becomes better and faster as it sees and solves more instances of the chip placement problem. Unlike traditional approaches that solve each placement problem from scratch, pre-training allows the model to build a generalizable understanding of circuit placement across different designs.

```mermaid
graph TD
    subgraph "Pre-training Phase"
        N1["Netlist 1"]
        N2["Netlist 2"]
        N3["Netlist 3"]
        PT["Pre-training Model"]
        N1 --> PT
        N2 --> PT
        N3 --> PT
    end
    
    subgraph "Fine-tuning Phase"
        PTM["Pre-trained Model"]
        TN["Target Netlist"]
        FM["Fine-tuned Model"]
        PTM --> FM
        TN --> FM
    end
    
    PT --> PTM
    
    FM --> OP["Optimized Placement"]
```

Pre-training allows the model to learn general patterns about good chip placements that transfer across designs, resulting in better initial placements and faster convergence during fine-tuning.

Sources: [docs/PRETRAINING.md:1-10](), [README.md:379-399]()

## Benefits of Pre-training

Pre-training provides several advantages:

1. **Improved Quality**: Pre-trained models generally produce better placements with lower wirelength, congestion, and density.
2. **Faster Convergence**: Fine-tuning a pre-trained model requires fewer iterations to reach good solutions.
3. **Better Reliability**: Pre-trained models show less variance in solution quality across different runs.
4. **Generalization**: Models learn placement strategies that work well across different circuit designs.

A study at ISPD 2022 (referenced in the README) confirmed these benefits, showing that pre-trained models significantly outperform models trained from scratch.

Sources: [README.md:379-387]()

## Pre-training System Architecture

Pre-training uses the same distributed training infrastructure as single-netlist training but runs multiple collect jobs across different netlists simultaneously.

```mermaid
graph TD
    subgraph "Distributed Pre-training Infrastructure"
        RB["Reverb Server\n(Replay Buffer)"]
        VC["Variable Container\n(Policy Distribution)"]
        
        subgraph "Training Process"
            Train["train_ppo\n(Policy Optimization)"]
            PPOAgent["CircuitPPOAgent"]
            Learner["CircuittrainingPPOLearner"]
        end
        
        subgraph "Data Collection - Netlist 1"
            Collect1_1["ppo_collect\n(netlist_index=0)"]
            Collect1_2["ppo_collect\n(netlist_index=0)"]
        end
        
        subgraph "Data Collection - Netlist 2"
            Collect2_1["ppo_collect\n(netlist_index=1)"]
            Collect2_2["ppo_collect\n(netlist_index=1)"]
        end
        
        subgraph "Data Collection - Netlist 3"
            Collect3_1["ppo_collect\n(netlist_index=2)"]
            Collect3_2["ppo_collect\n(netlist_index=2)"]
        end
        
        subgraph "Evaluation"
            Eval1["eval\n(Eval Netlist 1)"]
            Eval2["eval\n(Eval Netlist 2)"]
        end
    end
    
    Collect1_1 --> RB
    Collect1_2 --> RB
    Collect2_1 --> RB
    Collect2_2 --> RB
    Collect3_1 --> RB
    Collect3_2 --> RB
    
    RB --> Learner
    Learner --> VC
    Train --> Learner
    Train --> PPOAgent
    
    VC --> Collect1_1
    VC --> Collect1_2
    VC --> Collect2_1
    VC --> Collect2_2
    VC --> Collect3_1
    VC --> Collect3_2
    VC --> Eval1
    VC --> Eval2
    
    PPOAgent --> PolicyModel["GCN Policy Network"]
    PPOAgent --> ValueModel["GCN Value Network"]
```

Key components:

- **Reverb Server**: Central replay buffer storing experiences from all netlists
- **Variable Container**: Distributes updated policy to all collectors and evaluators
- **Train Job**: Processes experiences and updates policy/value networks
- **Collect Jobs**: Generate experiences for specific netlists (one or more jobs per netlist)
- **Eval Jobs**: Evaluate policy performance on evaluation netlists

Sources: [docs/PRETRAINING.md:16-95](), [README.md:38-37]()

## Pre-training Setup

### Netlist Requirements

To perform pre-training, you need:

1. Multiple training netlists with their initial placements
2. One or more evaluation netlists with initial placements
3. Sufficient computing resources to run multiple collect jobs in parallel

For best results, select training netlists that represent the design space you're targeting. More diverse netlists lead to better generalization, while netlists similar to your target design improve specific performance.

Sources: [docs/PRETRAINING.md:1-17]()

## Running Pre-training

Pre-training requires setting up the following jobs:

1. A single train job that processes experiences from all training netlists
2. A single reverb server for the replay buffer
3. Multiple collect jobs for each training netlist
4. One or more eval jobs for evaluation netlists

### Train Job Configuration

The train job needs to be configured with all training netlists. The order of netlists must match the `netlist_index` values provided to collect jobs.

```shell
python -m circuit_training.learning.train_ppo \
  --netlist_file=netlist_0 \
  --init_placement=init_placement_0 \
  --netlist_file=netlist_1 \
  --init_placement=init_placement_1 \
  --netlist_file=netlist_2 \
  --init_placement=init_placement_2 \
  --sequence_length=max_sequence_length \
  --gin_bindings="CircuittrainingPPOLearner.allow_variable_length_episodes=True"
```

Important parameters:
- `sequence_length`: Set to the maximum number of macros across all netlists
- `allow_variable_length_episodes`: Must be set to `True` for variable-length netlists

Sources: [docs/PRETRAINING.md:39-49]()

### Reverb Server Configuration

The reverb server needs to know how many netlists are being trained:

```shell
python -m circuit_training.learning.ppo_reverb_server \
  --num_netlists=3
```

Sources: [docs/PRETRAINING.md:53-56]()

### Collect Jobs Configuration

You need to run collect jobs for each training netlist, specifying the appropriate `netlist_index`:

```shell
# Collect jobs for netlist_0
python -m circuit_training.learning.ppo_collect \
  --netlist_file=netlist_0 \
  --init_placement=init_placement_0 \
  --netlist_index=0

# Collect jobs for netlist_1
python -m circuit_training.learning.ppo_collect \
  --netlist_file=netlist_1 \
  --init_placement=init_placement_1 \
  --netlist_index=1

# Collect jobs for netlist_2
python -m circuit_training.learning.ppo_collect \
  --netlist_file=netlist_2 \
  --init_placement=init_placement_2 \
  --netlist_index=2
```

For each netlist, you can run multiple collect jobs to accelerate data collection. All jobs for the same netlist should use the same `netlist_index`.

Sources: [docs/PRETRAINING.md:59-87]()

### Eval Jobs Configuration

Eval jobs are used to evaluate the policy on separate evaluation netlists:

```shell
python -m circuit_training.learning.eval \
  --netlist_file=netlist_3 \
  --init_placement=init_placement_3
```

You can run multiple eval jobs to evaluate performance on different netlists.

Sources: [docs/PRETRAINING.md:89-95]()

## Code Entity Mapping

The following diagram shows how the pre-training concepts map to specific code entities in the Circuit Training framework:

```mermaid
graph LR
    subgraph "Circuit Training Pre-training Code Entities"
        TrainPPO["train_ppo.py\nMain training loop"]
        PPOLearner["CircuittrainingPPOLearner\nlearner.py"]
        PPOCollect["ppo_collect.py\nExperience collection"]
        ReverbServer["ppo_reverb_server.py\nReplay buffer"]
        EvalModule["eval.py\nPolicy evaluation"]
        PPOAgent["CircuitPPOAgent\nagent.py"]
        ModelLib["model_lib.py\nNeural network definitions"]
    end
    
    TrainPPO --> PPOLearner
    TrainPPO --> PPOAgent
    PPOLearner --> ReverbServer
    PPOCollect --> ReverbServer
    PPOCollect --> TrainPPO
    EvalModule --> TrainPPO
    PPOAgent --> ModelLib
    
    NetlistInput["Netlist Protocol Buffers"] --> PPOCollect
    NetlistInput --> EvalModule
    
    PPOLearner --> CheckpointOutput["Policy Checkpoints"]
    EvalModule --> Metrics["Evaluation Metrics"]
```

Key files involved in pre-training:
- `circuit_training/learning/train_ppo.py`: Main training script
- `circuit_training/learning/ppo_reverb_server.py`: Replay buffer server
- `circuit_training/learning/ppo_collect.py`: Experience collection
- `circuit_training/learning/eval.py`: Policy evaluation
- `circuit_training/learning/learner.py`: PPO learning algorithm
- `circuit_training/learning/agent.py`: PPO agent definition
- `circuit_training/model/model_lib.py`: Neural network models

Sources: [docs/PRETRAINING.md:39-95]()

## Using Pre-trained Checkpoints

The Circuit Training repository provides a pre-trained checkpoint that was trained on 20 TPU blocks. You can use this checkpoint as a starting point for fine-tuning on your target netlists.

### Downloading and Using the Checkpoint

To use the pre-trained checkpoint:

1. Download and extract the checkpoint:
```shell
sudo curl https://storage.googleapis.com/rl-infra-public/circuit-training/tpu_checkpoint_20240815.tar.gz -o $PWD/tpu_checkpoint_20240815.tar.gz
tar -xvf tpu_checkpoint_20240815.tar.gz
CHECKPOINT_DIR=$PWD/tpu_checkpoint_20240815/
```

2. Use the checkpoint with the train job:
```shell
python -m circuit_training.learning.train_ppo \
  ... \
  --policy_checkpoint_dir=${CHECKPOINT_DIR} \
  --policy_saved_model_dir=${CHECKPOINT_DIR}
```

Sources: [README.md:390-422]()

## Best Practices

For optimal pre-training results:

1. **Diverse Training Data**: Include a variety of netlists with different characteristics
2. **In-Distribution Pre-training**: For best results, pre-train on netlists similar to your target designs
3. **Resource Allocation**: Assign more collect jobs to larger or more complex netlists
4. **Checkpoint Frequency**: Save checkpoints regularly to resume training if interrupted
5. **Evaluation Strategy**: Use evaluation netlists that represent your target application

The official recommendation is to pre-train on your own chip blocks when possible, as these will provide the most relevant placement experience for the RL agent.

Sources: [README.md:387-399]()

## Expected Results

Pre-training significantly improves placement quality compared to training from scratch. The README mentions that a properly pre-trained model can generate macro placements in hours that would typically take human chip designers weeks or months to perform.

The benefits of pre-training were quantified in the ISPD 2022 follow-up study, showing improvements in both solution quality and convergence speed.

Sources: [README.md:427-454]()

This guide provided an overview of the pre-training process in Circuit Training. For more specific information about the overall system architecture or training pipeline, please refer to the respective wiki pages.

---

# Page: Standard Cell Grouping

# Standard Cell Grouping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [circuit_training/environment/placement_util_test.py](circuit_training/environment/placement_util_test.py)
- [circuit_training/grouping/README.md](circuit_training/grouping/README.md)
- [circuit_training/grouping/grouper.py](circuit_training/grouping/grouper.py)
- [circuit_training/grouping/grouper_main.py](circuit_training/grouping/grouper_main.py)
- [docs/BLOCKAGE.md](docs/BLOCKAGE.md)

</details>



## Purpose and Scope

Standard cell grouping (also called clustering) is a preprocessing step in the circuit training workflow that reduces placement complexity by clustering standard cells into larger units called "soft macros". This process transforms the placement problem from potentially millions of individual standard cells to hundreds of soft macros, making the optimization more tractable while preserving essential circuit connectivity characteristics.

Standard cell grouping serves as a critical bridge between the raw netlist input and the circuit environment that the reinforcement learning agent interacts with. For information about how this fits into the larger placement workflow, see [Circuit Environment](#3).

## Standard Cell Grouping Workflow

**Standard Cell Grouping Process Flow**

```mermaid
flowchart TD
    A["Original Netlist"] --> B["Create PlacementCost Object"]
    B --> C["Disconnect High-Fanout Nets"]
    C --> D["Add Blockages"]
    D --> E["Select Grid Size"]
    E --> F["Setup Fixed Groups"]
    F --> G["Run hMETIS Partitioning"]
    G --> H["Break Up Widespread Groups"]
    H --> I["Merge Small Adjacent Groups"]
    I --> J["Write New Netlist with Soft Macros"]
    J --> K["Create New PlacementCost Object"]
    K --> L["Legalize Placement"]
    L --> M["Final Netlist & Placement"]

    style A fill:#f9f9f9,stroke:#333
    style M fill:#f9f9f9,stroke:#333
```

Sources: [circuit_training/grouping/grouper.py:492-573](), [circuit_training/grouping/grouper.py:93-162]()

## Key Components

### Grouping Class

The `Grouping` class is the central component that manages the assignment of standard cells to groups and provides methods to manipulate these groups.

```mermaid
classDiagram
    class Grouping {
        +set_cell_area_utilization(float)
        +setup_fixed_groups(int)
        +write_metis_file(string)
        +write_metis_fix_file(string)
        +get_node_group(int)
        +set_node_group(int, int)
        +ungroup_node(int)
        +breakup_groups(float)
        +merge_small_adj_close_groups(int, float)
        +write_grouped_netlist(string)
        +spread_metric(int)
        +group_ids()
        +num_groups()
    }
```

Sources: [circuit_training/grouping/grouper.py:119-121](), [circuit_training/grouping/grouper.py:209-213]()

### hMETIS Integration

The system uses hMETIS (a hypergraph partitioning tool) to partition standard cells into groups based on connectivity.

**hMETIS Partitioning Process**

```mermaid
flowchart TD
    A["Grouping.write_metis_file()"] --> B["metis_input file"]
    C["Grouping.write_metis_fix_file()"] --> D["metis_input.fix file"]
    B --> E["hmetis_util.call_hmetis()"]
    D --> E
    E --> F["metis_output file"]
    F --> G["update_groups_using_metis_output()"]
    G --> H["Grouping object with updated groups"]
```

Sources: [circuit_training/grouping/grouper.py:134-150](), [circuit_training/grouping/grouper.py:309-327]()

### Group Refinement Process

After initial partitioning by hMETIS, groups are refined through two key operations:

**Group Break-up and Merge Process**

```mermaid
flowchart TD
    A["Initial Groups"] --> B["Calculate Break-up Threshold\nget_break_up_threshold()"]
    B --> C["Break Up Widespread Groups\ngrp.breakup_groups()"]
    C --> D["Calculate Merge Threshold\nBased on average nodes per group"]
    D --> E["Merge Small Adjacent Groups\ngrp.merge_small_adj_close_groups()"]
    E --> F["Final Refined Groups"]
```

Sources: [circuit_training/grouping/grouper.py:215-221](), [circuit_training/grouping/grouper.py:377-416](), [circuit_training/grouping/grouper.py:165-172]()

## Configuration Parameters

The standard cell grouping process is controlled by several key parameters:

| Parameter | Description | Default | Reference |
|-----------|-------------|---------|-----------|
| `num_groups` | Number of standard cell groups (soft macros) to create | 500 | [circuit_training/grouping/grouper.py:70]() |
| `fixed_logic_levels` | Levels of logic to traverse for fixed groups assignment | 1 | [circuit_training/grouping/grouper.py:36-39]() |
| `cell_area_utilization` | Target utilization for soft macro areas (e.g., 0.5 means 50% utilization) | 0.5 | [circuit_training/grouping/grouper.py:58-61]() |
| `breakup` | Whether to break up groups after hMETIS partitioning | True | [circuit_training/grouping/grouper.py:45]() |
| `auto_grid_size` | Choose number of columns and rows automatically | True | [circuit_training/grouping/grouper.py:41-44]() |
| `blockage_file` | File specifying floorplan blockages | None | [circuit_training/grouping/grouper.py:64-68]() |
| `macro_boundary_x_spacing` | Macro-to-boundary x spacing in microns | None | [circuit_training/grouping/grouper.py:52-53]() |
| `macro_boundary_y_spacing` | Macro-to-boundary y spacing in microns | None | [circuit_training/grouping/grouper.py:55-56]() |

Sources: [circuit_training/grouping/grouper.py:35-77]()

## Detailed Workflow Components

### 1. Initial Setup and Preprocessing

The process begins with creating a `PlacementCost` object from the input netlist. This object provides an interface to manipulate and evaluate circuit placements.

**PlacementCost Object Creation and Setup**

```mermaid
flowchart TD
    A["Input Netlist"] --> B["create_placement_cost()\nCreates PlacementCost object"]
    B --> C["disconnect_high_fanout_nets()\nRemoves nets with high fan-out"]
    C --> D["add_blockage()\nAdds placement blockages"]
    
    subgraph "If auto_grid_size is True"
        D --> E["select_grid_size()\nSets optimal grid dimensions"]
    end
    
    E --> F["PlacementCost ready for grouping"]
```

Sources: [circuit_training/grouping/grouper.py:515-531](), [circuit_training/grouping/grouper.py:434-471](), [circuit_training/grouping/grouper.py:474-489]()

1. **Create `PlacementCost` Object**: Initializes the placement representation from the netlist file.
2. **Disconnect High-Fanout Nets**: Removes nets with many connections to avoid skewing the grouping.
3. **Add Blockages**: Adds areas where macros cannot be placed, if a blockage file is provided.
4. **Select Grid Size**: Automatically determines the optimal grid dimensions for placement.

### 2. Partitioning with hMETIS

The core of the grouping process uses hMETIS to partition the standard cells into groups based on connectivity.

**Partitioning Process Details**

```mermaid
flowchart TD
    A["MetaNetlist from original netlist"] --> B["Create Grouping object"]
    B --> C["Set cell area utilization"]
    C --> D["Setup fixed groups"]
    D --> E["Write Metis input files"]
    E --> F["Call hMETIS for partitioning"]
    F --> G["Update groups based on Metis output"]
    G --> H["Write new netlist with grouped cells"]
```

Sources: [circuit_training/grouping/grouper.py:93-162](), [circuit_training/grouping/grouper.py:110-120](), [circuit_training/grouping/grouper.py:140-150]()

1. **Create `Grouping` Object**: Initializes the grouping representation from the meta-netlist.
2. **Setup Fixed Groups**: Assigns initial groups based on connectivity (using `fixed_logic_levels`).
3. **Write Metis Files**: Creates input files for hMETIS, including fixed group constraints.
4. **Run hMETIS**: Calls the external hMETIS tool to partition the netlist.
5. **Update Groups**: Updates the group assignments based on hMETIS output.

### 3. Group Refinement

After initial partitioning, groups are refined to improve quality.

**Group Break-up Process**

```mermaid
flowchart LR
    A["Calculate break_up_threshold\nBased on canvas area"] --> B["Identify widespread groups\nUsing spread_metric()"]
    B --> C["Split widespread groups\ninto smaller groups"]
```

Sources: [circuit_training/grouping/grouper.py:165-172](), [circuit_training/grouping/grouper.py:377-402]()

**Group Merge Process**

```mermaid
flowchart LR
    A["Calculate merge_threshold\nBased on average group size"] --> B["Identify small groups\nFewer nodes than threshold"]
    B --> C["Find adjacent close groups\nWithin closeness distance"] 
    C --> D["Merge small groups\nwith adjacent ones"]
```

Sources: [circuit_training/grouping/grouper.py:403-416]()

1. **Break Up Widespread Groups**: Groups that span a large area are split to improve locality.
2. **Merge Small Adjacent Groups**: Small groups are merged with nearby groups to reduce fragmentation.

### 4. Output Generation

The final step creates the output netlist and placement files.

```mermaid
flowchart TD
    A["Refined Groups"] --> B["Write grouped netlist\nwith soft macros"]
    B --> C["Create new PlacementCost\nfrom grouped netlist"]
    C --> D["Legalize placement"]
    D --> E["Save legalized placement"]
```

Sources: [circuit_training/grouping/grouper.py:224-229](), [circuit_training/grouping/grouper.py:234-255](), [circuit_training/grouping/grouper.py:561-571]()

1. **Write Grouped Netlist**: Creates a new netlist with standard cells grouped into soft macros.
2. **Create New PlacementCost**: Initializes a placement representation from the grouped netlist.
3. **Legalize Placement**: Ensures the placement satisfies design rules.
4. **Save Placement**: Writes the final placement to a file.

## Running Standard Cell Grouping

The standard cell grouping process is executed using the `grouper_main.py` script:

```bash
python circuittraining/grouping/grouper_main \
--output_dir=/path/to/output \
--netlist_file=/path/to/netlist.pb.txt \
--block_name=block_name \
--hmetis_dir=/path/to/hmetis \
--plc_wrapper_main=/path/to/plc_wrapper_main \
[additional parameters]
```

Sources: [circuit_training/grouping/grouper_main.py:24-28](), [circuit_training/grouping/README.md:50-61]()

## Output and Metrics

After successful grouping, the system produces:

1. **Grouped Netlist**: A new netlist with standard cells grouped into soft macros
2. **Initial Placement**: Initial placement of the grouped netlist
3. **Legalized Placement**: Placement refined to satisfy design rules
4. **Metrics**: Wirelength, congestion, and density metrics

**Example Output Metrics:**
```
Wirelength: 4066003.636051
Wirelength cost: 0.248466
Congestion cost: 1.662051
Overlap cost: 0.000034
```

Sources: [circuit_training/grouping/README.md:66-77](), [circuit_training/grouping/grouper.py:419-423]()

The metrics of a clustered netlist should be within a small margin of the original unclustered netlist, indicating that the clustering effectively preserves the circuit's characteristics.

## Integration with Circuit Training

The standard cell grouping output provides a simplified netlist for the reinforcement learning environment:

**Standard Cell Grouping in Circuit Training System**

```mermaid
flowchart LR
    A["Raw Netlist\n(Millions of cells)"] --> B["Standard Cell Grouping\ngrouper.py"]
    B --> C["Simplified Netlist\n(Hundreds of soft macros)"]
    C --> D["Circuit Environment\nFor RL training"]
    D --> E["PPO Agent\nOptimizes placement"]
    E --> F["Final Placement"]
```

Sources: [circuit_training/grouping/grouper.py:492-573]()

By reducing the placement problem from millions of standard cells to hundreds of soft macros, the standard cell grouping process makes the placement optimization more tractable for reinforcement learning approaches while preserving essential connectivity properties.