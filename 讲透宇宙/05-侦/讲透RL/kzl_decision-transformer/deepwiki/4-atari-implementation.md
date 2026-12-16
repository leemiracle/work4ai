<!-- source: DeepWiki mcp.deepwiki.com · repo kzl/decision-transformer · page 4 Atari Implementation · fetched 2026-11-13 -->

# Atari Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atari/mingpt/model_atari.py](atari/mingpt/model_atari.py)
- [atari/run_dt_atari.py](atari/run_dt_atari.py)

</details>



## Purpose and Scope

This document provides a technical overview of the Decision Transformer implementation for Atari games. It covers the model architecture, data processing, training workflow, and key components specific to the Atari implementation. For the general Decision Transformer architecture, see [Decision Transformer Architecture](#2), and for the OpenAI Gym implementation, see [Gym Implementation](#3).

## System Overview

The Atari implementation adapts the Decision Transformer approach to work with Atari game environments. It uses a GPT-style transformer architecture to process sequences of states (game frames), actions, and returns-to-go (RTGs) to predict optimal actions for policy learning.

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        direction LR
        dqn["DQN Replay Buffers"] --> create["create_dataset()"]
        create --> dataset["StateActionReturnDataset"]
    end
    
    subgraph "Model Components"
        direction TB
        config["GPTConfig"] --> model["GPT Model"]
        model --> |contains| state_enc["State Encoder"]
        model --> |contains| ret_emb["Return Embedder"]
        model --> |contains| act_emb["Action Embedder"]
        model --> |contains| transformer["Transformer Blocks"]
    end
    
    subgraph "Training"
        direction LR
        dataset --> trainer["Trainer"]
        model --> trainer
        trainer_config["TrainerConfig"] --> trainer
    end
    
    subgraph "Inference"
        model --> sample["sample()"]
        sample --> action["Predicted Actions"]
    end
```

Sources: [atari/run_dt_atari.py:67-90](), [atari/mingpt/model_atari.py:119-281]()

## Data Preparation

### Replay Buffer Processing

The Atari implementation uses DQN replay buffers as its data source. These buffers contain recorded gameplay trajectories from a DQN agent, including observations (frames), actions, rewards, and done flags.

```mermaid
flowchart LR
    subgraph "Data Creation Process"
        dqn["DQN Replay Buffers"] --> create["create_dataset()"]
        create --> |produces| obss["Observations"]
        create --> |produces| actions["Actions"]
        create --> |produces| returns["Returns"]
        create --> |produces| done_idxs["Done Indices"]
        create --> |produces| rtgs["Returns-to-go"]
        create --> |produces| timesteps["Timesteps"]
    end
    
    subgraph "Dataset Formation"
        obss --> dataset["StateActionReturnDataset"]
        actions --> dataset
        done_idxs --> dataset
        rtgs --> dataset
        timesteps --> dataset
    end
```

Sources: [atari/run_dt_atari.py:68]()

### StateActionReturnDataset

This custom dataset class sequences the game data into training samples consisting of state-action-return triplets:

- **States**: Sequences of normalized Atari game frames (84x84 pixels)
- **Actions**: Discrete action indices taken at each step
- **Returns-to-go (RTGs)**: Expected future returns from each state
- **Timesteps**: Position indicators in the trajectory

The dataset ensures that training sequences don't cross trajectory boundaries by respecting the `done_idxs` that mark the end of episodes.

Sources: [atari/run_dt_atari.py:38-66]()

## Model Architecture

### GPT-based Transformer Model

The Atari implementation uses a GPT-style transformer adapted for reinforcement learning:

```mermaid
flowchart TD
    subgraph "GPT Model Architecture"
        input["Input States,\nActions, RTGs"] --> state_enc["State Encoder"]
        input --> act_emb["Action Embeddings"]
        input --> ret_emb["Return Embeddings"]
        
        state_enc --> token_emb["Token Embeddings"]
        act_emb --> token_emb
        ret_emb --> token_emb
        
        pos_emb["Positional Embeddings"] --> combined
        token_emb --> combined["Combined Embeddings"]
        
        combined --> transformer["Transformer Blocks"]
        transformer --> ln["Layer Norm"]
        ln --> head["Prediction Head"]
        head --> output["Action Predictions"]
    end
```

Sources: [atari/mingpt/model_atari.py:119-281]()

### Component Details

1. **State Encoder**:
   - Processes raw game frames through convolutional layers
   - Architecture: Conv2d -> ReLU -> Conv2d -> ReLU -> Conv2d -> ReLU -> Flatten -> Linear -> Tanh
   - Converts 4x84x84 frames into embedding vectors

2. **Embedding Components**:
   - **Return Embeddings**: Linear layer that converts scalar returns-to-go to embeddings
   - **Action Embeddings**: Embedding layer for discrete actions
   - **Positional Embeddings**: Standard transformer positional encodings plus global timestep embeddings

3. **Transformer Blocks**:
   - Each block contains:
     - Layer normalization
     - Causal self-attention mechanism
     - Feed-forward MLP with GELU activation
     - Residual connections

4. **Model Types**:
   - **reward_conditioned**: Interleaves RTGs, states, and actions (RTG → State → Action → RTG → ...)
   - **naive**: Interleaves just states and actions (State → Action → State → ...)

Sources: [atari/mingpt/model_atari.py:119-281](), [atari/mingpt/model_atari.py:99-117](), [atari/mingpt/model_atari.py:53-97]()

## Training Process

### Configuration and Setup

The training process begins with configuration of model and training parameters:

```mermaid
flowchart LR
    subgraph "Training Configuration"
        cmd_args["Command Line Arguments"] --> model_config["GPTConfig"]
        cmd_args --> trainer_config["TrainerConfig"]
        
        model_config --> model["GPT Model"]
        trainer_config --> trainer["Trainer"]
        
        model --> trainer
        dataset["StateActionReturnDataset"] --> trainer
    end
    
    subgraph "Training Loop"
        trainer --> epochs["Loop through Epochs"]
        epochs --> batches["Process Mini-batches"]
        batches --> loss["Calculate Loss"]
        loss --> backprop["Backpropagation"]
        backprop --> update["Update Parameters"]
    end
```

Sources: [atari/run_dt_atari.py:79-90]()

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| context_length | Length of sequence context for prediction | 30 |
| model_type | 'reward_conditioned' or 'naive' | 'reward_conditioned' |
| num_buffers | Number of replay buffers to load | 50 |
| trajectories_per_buffer | Trajectories to sample per buffer | 10 |
| batch_size | Training batch size | 128 |
| n_layer | Number of transformer layers | 6 |
| n_head | Number of attention heads | 8 |
| n_embd | Embedding dimension | 128 |

Sources: [atari/run_dt_atari.py:22-34](), [atari/run_dt_atari.py:79-87]()

## Forward Pass Mechanics

### Sequence Processing

During the forward pass, the model handles different sequence types based on the model type:

```mermaid
flowchart TD
    subgraph "Forward Pass"
        input["Inputs:\nStates, Actions, RTGs, Timesteps"] --> encode["Encode Inputs"]
        
        encode --> condition{"Model Type?"}
        
        condition -->|"reward_conditioned"| rc["Interleave:\nRTG → State → Action"]
        condition -->|"naive"| naive["Interleave:\nState → Action"]
        
        rc --> embed["Add Position Embeddings"]
        naive --> embed
        
        embed --> blocks["Process through\nTransformer Blocks"]
        blocks --> norm["Layer Normalization"]
        norm --> head["Prediction Head"]
        head --> logits["Action Logits"]
        
        logits --> mask["Mask to Keep\nOnly Relevant Predictions"]
        mask --> loss["Calculate Loss\n(if targets provided)"]
    end
```

Sources: [atari/mingpt/model_atari.py:219-281]()

### Sequence Interleaving

A critical aspect of the implementation is how states, actions, and returns are interleaved into a single sequence:

1. For **reward_conditioned** mode:
   - During training: [RTG₁, State₁, Action₁, RTG₂, State₂, Action₂, ...]
   - For prediction: [RTG₁, State₁]
   
2. For **naive** mode:
   - During training: [State₁, Action₁, State₂, Action₂, ...]
   - For prediction: [State₁]

The model then predicts actions, and during loss calculation, only considers predictions following state tokens.

Sources: [atari/mingpt/model_atari.py:230-254]()

## Model Optimization

The Atari implementation uses AdamW optimizer with weight decay applied selectively:

- Weight decay is applied to the weights of linear and convolutional layers
- No weight decay for biases, layer normalization, and embedding weights
- Separate learning rates for weight-decayed and non-weight-decayed parameters

This selective optimization helps stabilize training while maintaining model expressivity.

Sources: [atari/mingpt/model_atari.py:171-217]()

## Implementation Differences from Gym Version

Key differences between the Atari and Gym implementations:

| Feature | Atari Implementation | Gym Implementation |
|---------|----------------------|-------------------|
| State Encoder | CNN-based for image inputs | MLP-based for vector states |
| Data Source | DQN replay buffers | D4RL datasets |
| Model Base | MinGPT adaptation | Custom transformer |
| Sequence Formation | Interleaves RTG, state, action triples | State, action, RTG as separate embeddings |
| Action Space | Discrete | Continuous or discrete |

Sources: [atari/mingpt/model_atari.py:119-281]()

## Usage Workflow

```mermaid
flowchart LR
    subgraph "Setup and Training"
        direction TB
        config["Configure Parameters"] --> dataset["Create Dataset"]
        dataset --> init["Initialize Model"]
        init --> train["Train Model"]
    end
    
    subgraph "Inference"
        direction TB
        model["Trained Model"] --> sample["Sample Function"]
        env["Atari Environment"] --> state["Current State"]
        state --> sample
        rtg["Desired Return-to-go"] --> sample
        sample --> action["Predicted Action"]
        action --> env
    end
    
    train --> model
```

Sources: [atari/run_dt_atari.py:79-90]()

## Summary

The Atari implementation of Decision Transformer adapts the sequence modeling approach to work with visual game inputs. It transforms offline reinforcement learning into a sequence prediction problem by conditioning on returns-to-go, previous states, and actions. The implementation uses a GPT-style architecture with CNN-based state encoding and specialized embedding components to process Atari game data efficiently.

---

