<!-- source: DeepWiki mcp.deepwiki.com · repo kzl/decision-transformer · page 2 Decision Transformer Architecture · fetched 2026-11-13 -->

# Decision Transformer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [atari/mingpt/model_atari.py](atari/mingpt/model_atari.py)
- [gym/decision_transformer/models/decision_transformer.py](gym/decision_transformer/models/decision_transformer.py)
- [gym/experiment.py](gym/experiment.py)

</details>



## Purpose and Scope

This document explains the architecture of the Decision Transformer model, which reframes reinforcement learning as a sequence modeling problem. We focus on the core design principles, components, and data flow within the model. For specific implementations, see [Gym Implementation](#3) for OpenAI Gym environments and [Atari Implementation](#4) for Atari games.

## Overview

Decision Transformer (DT) represents a fundamentally different approach to reinforcement learning. Rather than learning value functions or policies through trial-and-error, DT treats decision-making as an autoregressive sequence modeling problem, similar to language modeling.

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Approaches"
        traditional["Traditional RL"]
        dt["Decision Transformer"]
        
        traditional --> td["TD Learning<br>Policy Gradients<br>Value Functions"]
        dt --> seq["Sequence Modeling<br>Autoregressive Prediction<br>Return Conditioning"]
    end
```

Sources: [README.md:12-16]()

## Conceptual Framework

The key insight of Decision Transformer is that trajectories can be modeled as sequences of (return-to-go, state, action) tokens, where the model is trained to predict actions based on the observed states and desired returns.

```mermaid
flowchart LR
    subgraph "Traditional RL"
        state1["State"] --> policy["Policy π(a|s)"]
        policy --> action1["Action"]
        action1 --> reward1["Reward"]
        reward1 --> state2["Next State"]
    end
    
    subgraph "Decision Transformer"
        rtg["Target Return-to-go"] --> seq["Sequence Model"]
        history["History: (rtg, s, a)..."] --> seq
        current["Current State"] --> seq
        seq --> next_action["Next Action"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:13-15]()

## Core Architecture

The Decision Transformer architecture follows a GPT-like design with specialized input processing for reinforcement learning data.

```mermaid
flowchart TD
    subgraph "Input Processing"
        state["State"] --> state_embed["State Embedding"]
        action["Action"] --> action_embed["Action Embedding"]
        rtg["Return-to-go"] --> rtg_embed["RTG Embedding"]
        time["Timestep"] --> time_embed["Time Embedding"]
        
        state_embed --> state_time["State+Time"]
        action_embed --> action_time["Action+Time"]
        rtg_embed --> rtg_time["RTG+Time"]
    end
    
    subgraph "Sequence Formation"
        state_time --> stacked["Stacked Input<br>(rtg, state, action) sequence"]
        action_time --> stacked
        rtg_time --> stacked
        stacked --> norm["Layer Normalization"]
    end
    
    subgraph "Transformer Processing"
        norm --> transformer["Transformer Blocks"]
        transformer --> hidden["Hidden States"]
        hidden --> reshape["Reshape & Permute"]
    end
    
    subgraph "Prediction Heads"
        reshape --> state_pred["State Prediction"]
        reshape --> action_pred["Action Prediction"]
        reshape --> rtg_pred["Return Prediction"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:54-101](), [atari/mingpt/model_atari.py:119-152]()

## Model Components in Detail

### Embedding Layers

The Decision Transformer uses multiple embedding layers to convert different types of inputs into a common representation space:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| State Embedding | Maps state observations to hidden dimension | Linear layer or CNN for image states |
| Action Embedding | Maps action vectors to hidden dimension | Linear layer or embedding lookup for discrete actions |
| Return-to-go Embedding | Maps scalar returns to hidden dimension | Linear layer with activation |
| Timestep Embedding | Creates positional embeddings based on timestep | Embedding lookup table |

In the Gym implementation, these are implemented as:
```
embed_timestep = nn.Embedding(max_ep_len, hidden_size)
embed_return = torch.nn.Linear(1, hidden_size)
embed_state = torch.nn.Linear(self.state_dim, hidden_size)
embed_action = torch.nn.Linear(self.act_dim, hidden_size)
```

For Atari, a CNN encoder processes image states:
```
state_encoder = nn.Sequential(nn.Conv2d(4, 32, 8, stride=4, padding=0), nn.ReLU(),
                             nn.Conv2d(32, 64, 4, stride=2, padding=0), nn.ReLU(),
                             nn.Conv2d(64, 64, 3, stride=1, padding=0), nn.ReLU(),
                             nn.Flatten(), nn.Linear(3136, config.n_embd), nn.Tanh())
```

Sources: [gym/decision_transformer/models/decision_transformer.py:40-45](), [atari/mingpt/model_atari.py:148-156]()

### Transformer Core

The transformer architecture consists of a series of transformer blocks, each containing:

1. Self-attention mechanism
2. Feed-forward network
3. Layer normalization
4. Residual connections

```mermaid
flowchart TD
    subgraph "Transformer Block"
        input["Input"] --> ln1["Layer Norm"]
        ln1 --> attn["Self Attention"]
        attn --> add1["Add"]
        input --> add1
        
        add1 --> ln2["Layer Norm"]
        ln2 --> ff["Feed-Forward Network"]
        ff --> add2["Add"]
        add1 --> add2
        
        add2 --> output["Output"]
    end
```

Sources: [atari/mingpt/model_atari.py:99-117]()

### Self-Attention Mechanism

The causal self-attention layer allows each position in the sequence to attend to all previous positions, creating the autoregressive property needed for sequence prediction.

```mermaid
flowchart LR
    subgraph "Causal Self-Attention"
        input["Input"] --> qkv["Q, K, V Projections"]
        qkv --> heads["Multi-Head Attention"]
        heads --> mask["Causal Masking"]
        mask --> softmax["Softmax"]
        softmax --> weighted["Weighted Values"]
        weighted --> concat["Concatenate Heads"]
        concat --> proj["Output Projection"]
    end
```

Sources: [atari/mingpt/model_atari.py:53-97]()

### Prediction Heads

After processing through the transformer blocks, the model uses prediction heads to map the representations back to the original spaces:

```mermaid
flowchart LR
    subgraph "Prediction Layer"
        h1["Hidden State (t=1)"] --> reshape["Reshape & Permute"]
        h2["Hidden State (t=2)"] --> reshape
        h3["Hidden State (t=3)"] --> reshape
        
        reshape --> returns["Return Predictions"]
        reshape --> states["State Predictions"]
        reshape --> actions["Action Predictions"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:47-52](), [gym/decision_transformer/models/decision_transformer.py:97-99]()

## Sequence Structure

A key aspect of the Decision Transformer is how it structures the input sequence. In the standard version, each step in the trajectory is represented as a triplet of (return-to-go, state, action).

```mermaid
flowchart LR
    subgraph "Input Sequence Structure"
        r1["RTG_1"] --> s1["State_1"] --> a1["Action_1"]
        a1 --> r2["RTG_2"] --> s2["State_2"] --> a2["Action_2"]
        a2 --> r3["RTG_3"] --> s3["State_3"] --> a3["Action_3"]
    end
```

This triplet structure is created by stacking and reshaping the embeddings:

```
stacked_inputs = torch.stack(
    (returns_embeddings, state_embeddings, action_embeddings), dim=1
).permute(0, 2, 1, 3).reshape(batch_size, 3*seq_length, self.hidden_size)
```

Sources: [gym/decision_transformer/models/decision_transformer.py:73-78]()

## Forward Pass

During the forward pass, the Decision Transformer:

1. Embeds states, actions, returns-to-go, and timesteps
2. Adds timestep embeddings to create positional information
3. Stacks inputs as (RTG, state, action) triplets
4. Applies layer normalization to the stacked inputs
5. Passes through transformer blocks
6. Reshapes outputs to recover the original sequence structure
7. Uses prediction heads to generate action predictions

```mermaid
flowchart TD
    subgraph "Forward Pass Data Flow"
        inputs["Inputs:<br>states, actions, returns_to_go, timesteps"] --> embed["Create Embeddings"]
        embed --> pos["Add Time Embeddings"]
        pos --> stack["Stack as (RTG, state, action) Triplets"]
        stack --> norm["Layer Normalization"]
        norm --> transformer["Transformer"]
        transformer --> reshape["Reshape Output"]
        reshape --> predict["Generate Predictions"]
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:54-101]()

## Architecture Variants

The Decision Transformer repository contains two main implementations with slight architectural differences:

### Gym Implementation

The Gym implementation uses a GPT2-based architecture with a focus on continuous control tasks. It includes:

- Linear embeddings for continuous states and actions
- GPT2-style transformer blocks
- Action prediction with optional tanh activation for bounded actions

Sources: [gym/decision_transformer/models/decision_transformer.py:11-141]()

### Atari Implementation

The Atari implementation handles image-based states and discrete actions with:

- Convolutional neural network for state encoding
- MinGPT-style transformer implementation
- Special handling for reward conditioning

Sources: [atari/mingpt/model_atari.py:119-281]()

## Conditioning on Return-to-go

A distinctive feature of Decision Transformer is conditioning on return-to-go (RTG) values:

```mermaid
flowchart TD
    subgraph "Return-to-go Conditioning"
        desired["Desired Performance Level"] --> rtg["Return-to-go Value"]
        rtg --> model["Decision Transformer"]
        past["Past (state, action) History"] --> model
        model --> action["Predicted Action"]
    end
```

By conditioning on RTG values, DT can generate behaviors of varying quality from the same offline dataset. Higher RTG values lead to better performing policies.

Sources: [gym/experiment.py:166-206]()

## Inference Process

During inference, the model is provided with:
1. A desired return-to-go
2. The current state
3. The history of previous states and actions

The model autoregressively predicts the next action:

```mermaid
flowchart LR
    subgraph "Inference Process"
        initialize["Initialize with<br>Desired Return-to-go"] --> loop["For each timestep t"]
        
        loop --> observe["Observe state s_t"]
        observe --> predict["Predict action a_t"]
        predict --> execute["Execute action"]
        execute --> next["Move to t+1"]
        next --> loop
    end
```

Sources: [gym/decision_transformer/models/decision_transformer.py:103-140]()

## Key Differences from Traditional RL

| Decision Transformer | Traditional RL |
|----------------------|----------------|
| Sequence modeling approach | Value function or policy optimization |
| Offline training from fixed datasets | Online learning through environment interaction |
| Conditions on desired return | Maximizes expected return |
| Autoregressive action prediction | State-to-action mapping |
| No explicit exploration strategy | Requires exploration-exploitation balance |

Sources: [README.md:12-16]()

## Summary

The Decision Transformer architecture represents a novel approach to reinforcement learning by framing it as a sequence modeling problem. It uses a transformer-based architecture to process trajectories represented as (return-to-go, state, action) triplets and predict future actions conditioned on desired returns. This approach enables effective learning from offline datasets and allows for flexible control of policy performance through return conditioning.

---

