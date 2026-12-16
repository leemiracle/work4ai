<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/circuit_training · page 1 Overview · fetched 2026-11-24 -->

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

