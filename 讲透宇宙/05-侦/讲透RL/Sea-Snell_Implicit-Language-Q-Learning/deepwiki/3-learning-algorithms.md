<!-- source: DeepWiki mcp.deepwiki.com · repo Sea-Snell/Implicit-Language-Q-Learning · page 3 Learning Algorithms · fetched 2026-12-07 -->

# Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the reinforcement learning algorithms implemented in the Implicit Language Q-Learning (ILQL) repository. These algorithms are designed for offline reinforcement learning with language models, enabling them to generate text based on reward signals without requiring environment interaction during training.

For information about the task environments these algorithms can be applied to, see [Task Environments](#2). For details on data management and representation, see [Data Management](#4).

## Overview of Learning Algorithms

The repository implements several learning algorithms for natural language generation:

1. **Implicit Language Q-Learning (ILQL)** - The primary algorithm that gives the repository its name
2. **Behavior Cloning (BC)** - A simple imitation learning baseline
3. **Conservative Q-Learning (CQL)** - A conservative variant of Q-learning
4. **Decision Transformer (DT)** - A sequence modeling approach to RL
5. **Ψ-learning (PSI)** - A variant of Q-learning
6. **CHAI** - Another learning algorithm variant

All these algorithms implement the `Policy` interface and can interact with the same environments and datasets through the shared abstractions.

## Algorithm Architecture

The following diagram illustrates how the algorithms are organized within the repository structure:

```mermaid
flowchart TD
    subgraph "Learning Algorithm Hierarchy"
        RL_Core["RL Algorithm Base Class"]
        
        BC["Behavior Cloning"]
        ILQL["Implicit Language Q-Learning"]
        CQL["Conservative Q-Learning"]
        DT["Decision Transformer"]
        PSI["Ψ-learning"]
        CHAI["CHAI"]
        
        RL_Core --> BC
        RL_Core --> ILQL
        RL_Core --> CQL
        RL_Core --> DT
        RL_Core --> PSI
        RL_Core --> CHAI
    end
    
    subgraph "Policy Interface"
        Policy["Policy Interface"]
        BC_Policy["BC Policy"]
        ILQL_Policy["ILQL Policy"]
        CQL_Policy["CQL Policy"]
        DT_Policy["DT Policy"]
        PSI_Policy["PSI Policy"]
        CHAI_Policy["CHAI Policy"]
        
        Policy --> BC_Policy
        Policy --> ILQL_Policy
        Policy --> CQL_Policy
        Policy --> DT_Policy
        Policy --> PSI_Policy
        Policy --> CHAI_Policy
        
        BC --> BC_Policy
        ILQL --> ILQL_Policy
        CQL --> CQL_Policy
        DT --> DT_Policy
        PSI --> PSI_Policy
        CHAI --> CHAI_Policy
    end
    
    subgraph "Model Components"
        LM["Language Model"]
        Q_Network["Q-Network"]
        V_Network["Value Network"]
        Target_Networks["Target Networks"]
        
        LM --> Q_Network
        LM --> V_Network
        Q_Network --> Target_Networks
    end
    
    RL_Core --> Model_Components["Model Components"]
```

Sources: [README.md:74-81]()

## Algorithm Data Flow

The following diagram illustrates how data flows through the learning algorithms:

```mermaid
flowchart LR
    subgraph "Data Sources"
        RLDataset["RL_Dataset"]
        DataPoint["DataPoint\n- tokens\n- rewards\n- returns\n- terminals"]
    end
    
    subgraph "Model Training"
        BC["Behavior Cloning\nsrc/models/bc.py"]
        ILQL["ILQL\nsrc/models/iql.py"]
        CQL["CQL\nsrc/models/cql.py"]
        DT["Decision Transformer\nsrc/models/dt.py"]
        PSI["Ψ-learning\nsrc/models/psi.py"]
        CHAI["CHAI\nsrc/models/chai.py"]
    end
    
    subgraph "Internal Components"
        LM["Language Model"]
        
        subgraph "ILQL Components"
            Q1["Q1 Network"]
            Q2["Q2 Network"]
            V["Value Network"]
            Target_Q["Target Q Networks"]
            Target_V["Target V Network"]
        end
        
        subgraph "BC Components"
            Token_Probs["Token Probabilities"]
        end
    end
    
    subgraph "Policy Outputs"
        ILQL_Policy["ILQL Policy\n- Q-values\n- Value\n- Advantage"]
        BC_Policy["BC Policy\n- Token Probabilities"]
        CQL_Policy["CQL Policy"]
        DT_Policy["DT Policy"]
        PSI_Policy["PSI Policy"]
        CHAI_Policy["CHAI Policy"]
    end
    
    RLDataset --> DataPoint
    DataPoint --> BC
    DataPoint --> ILQL
    DataPoint --> CQL
    DataPoint --> DT
    DataPoint --> PSI
    DataPoint --> CHAI
    
    BC --> BC_Components
    ILQL --> ILQL_Components
    
    BC_Components --> BC_Policy
    ILQL_Components --> ILQL_Policy
    CQL --> CQL_Policy
    DT --> DT_Policy
    PSI --> PSI_Policy
    CHAI --> CHAI_Policy
```

Sources: [README.md:82-95]()

## Implicit Language Q-Learning (ILQL)

ILQL is the core algorithm of the repository, designed for offline reinforcement learning with language models. It extends Q-learning to work with implicit representations of the state-action space in language models.

### Algorithm Description

ILQL learns Q-functions to evaluate state-action pairs without explicit enumeration of the action space. The key components include:

1. Two Q-networks for double Q-learning to reduce overestimation bias
2. A value network that estimates state values
3. Target networks for stable learning
4. A policy derived from the learned Q-values

The algorithm processes tokenized language data, computing Q-values for each token position and using these to derive a policy that maximizes expected rewards.

### ILQL Implementation Details

```mermaid
flowchart TD
    subgraph "ILQL Algorithm Implementation"
        direction LR
        IQL["ILQL Training\nsrc/models/iql.py"]
        
        subgraph "Forward Pass"
            Tokenize["Tokenize Input"]
            ComputeLogits["Compute LM Logits"]
            ComputeQ["Compute Q1, Q2 Values"]
            ComputeV["Compute V Values"]
            ComputeTargets["Compute Target Values"]
            ComputeLoss["Compute Loss"]
        end
        
        subgraph "Loss Components"
            QLoss["Q-Loss\n(TD Learning)"]
            VLoss["V-Loss\n(Expectile Regression)"]
            AWACLoss["AWAC Loss\n(Policy Improvement)"]
        end
        
        subgraph "Optimization"
            UpdateQ["Update Q Networks"]
            UpdateV["Update V Network"]
            UpdateTargets["Update Target Networks"]
        end
        
        IQL --> Tokenize
        Tokenize --> ComputeLogits
        ComputeLogits --> ComputeQ
        ComputeLogits --> ComputeV
        ComputeQ --> ComputeTargets
        ComputeV --> ComputeTargets
        ComputeTargets --> ComputeLoss
        
        ComputeLoss --> QLoss
        ComputeLoss --> VLoss
        ComputeLoss --> AWACLoss
        
        QLoss --> UpdateQ
        VLoss --> UpdateV
        UpdateQ --> UpdateTargets
        UpdateV --> UpdateTargets
    end
```

Sources: [README.md:3-7]()

### Key Implementation Classes

The ILQL algorithm is primarily implemented in the following files:

- `src/models/iql.py`: Contains the core ILQL implementation
- `src/models/model_utils.py`: Contains utilities for model implementation
- `src/models/q_learning.py`: Contains Q-learning specific components

Key classes include:
- `PerTokenIQL`: The main ILQL model class
- `ActorCriticPolicy`: Policy derived from the learned Q-values

## Behavior Cloning (BC)

Behavior Cloning is a simple imitation learning approach that serves as a baseline algorithm in the repository. It learns a policy by directly mimicking the behavior in the dataset.

### BC Implementation

BC is implemented in `src/models/bc.py`. It's often used as a starting point for more complex RL algorithms and as a baseline for performance comparison.

The key class is `BCModel`, which implements a standard language model training approach with token-level cross-entropy loss.

## Other Learning Algorithms

### Conservative Q-Learning (CQL)

CQL is a conservative variant of Q-learning that penalizes overestimation of Q-values. It's designed to address the challenge of overoptimism in Q-learning.

It's implemented in `src/models/cql.py` and follows a similar structure to ILQL, with the addition of a conservative loss term.

### Decision Transformer (DT)

Decision Transformer is a sequence modeling approach to RL that frames the problem as conditional sequence generation. Instead of learning value functions, it learns to predict actions given past states, actions, and returns.

It's implemented in `src/models/dt.py`.

### Ψ-learning (PSI)

Ψ-learning is another variant of Q-learning. The implementation is in `src/models/psi.py`.

### CHAI

CHAI is another learning algorithm variant, implemented in `src/models/chai.py`.

## Training Pipeline

The repository provides a standardized training pipeline for all learning algorithms. The following diagram illustrates the training flow:

```mermaid
sequenceDiagram
    participant Config as "Configuration"
    participant DataLoader as "DataLoader"
    participant Model as "Model (ILQL/BC/etc.)"
    participant Optimizer as "Optimizer"
    participant Checkpoint as "Checkpoint Manager"
    
    Config->>DataLoader: Configure dataset
    Config->>Model: Initialize model
    Config->>Optimizer: Set up optimizer
    
    loop Training Loop
        DataLoader->>Model: Batch of DataPoints
        Model->>Model: Forward pass
        Model->>Model: Compute loss
        Model->>Optimizer: Backward pass
        Optimizer->>Model: Update parameters
        
        alt Periodic Checkpointing
            Model->>Checkpoint: Save model
        end
        
        alt Periodic Evaluation
            Model->>Model: Create policy
            Model->>Environment: Evaluate policy
        end
    end
    
    Model->>Checkpoint: Final model save
```

Sources: [README.md:16-70]()

### Training Configuration

Training for all algorithms can be configured through YAML files in the `config/` directory. For example, ILQL training can be configured in `configs/toxicity/train_iql.yaml`.

### Common Training Parameters

| Parameter | Description | Used By |
|-----------|-------------|---------|
| `train.lr` | Learning rate | All algorithms |
| `train.epochs` | Number of training epochs | All algorithms |
| `train.bsize` | Batch size | All algorithms |
| `train.loss.awac_weight` | Weight for AWAC loss component | ILQL, CQL |
| `train.loss.cql_weight` | Weight for CQL loss component | CQL |
| `train.loss.expectile` | Expectile parameter | ILQL, CQL |
| `train.loss.discount` | Discount factor | ILQL, CQL, PSI |
| `model.load.checkpoint_path` | Path to load initial checkpoint | All algorithms |

### Evaluating Trained Models

After training, models can be evaluated using the evaluation scripts in `scripts/eval/`. Each algorithm produces a policy that can be used for inference and evaluation.

## Algorithm Selection Guide

Here's a guide for when to use each algorithm:

| Algorithm | Best For | Strengths | Weaknesses |
|-----------|----------|-----------|------------|
| BC | Simple tasks, starting point | Easy to train, stable | No reward optimization |
| ILQL | Complex reward optimization | Effective value learning | More complex to train |
| CQL | Conservative behavior | Prevents value overestimation | May be too conservative |
| DT | When return conditioning is useful | Works well with sparse rewards | Requires full trajectories |
| PSI | Alternative to ILQL | Different Q-learning formulation | Less extensively tested |
| CHAI | Another alternative | Different approach | Less extensively tested |

## Converting Between Algorithms

The repository provides utilities for converting between different algorithm checkpoints. For example, a BC model can be converted to be compatible with ILQL using the `convert_bc.py` script.

Sources: [README.md:60-64]()

---

