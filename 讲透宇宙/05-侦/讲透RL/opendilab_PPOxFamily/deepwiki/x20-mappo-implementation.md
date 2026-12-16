<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PPOxFamily · extra page MAPPO Implementation · fetched 2026-12-07 -->

# MAPPO Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter4_reward/value_rescale.py](chapter4_reward/value_rescale.py)
- [chapter6_marl/independentpg.py](chapter6_marl/independentpg.py)
- [chapter6_marl/mapg.py](chapter6_marl/mapg.py)
- [chapter6_marl/mappo.py](chapter6_marl/mappo.py)
- [chapter6_marl/mappo_zh.py](chapter6_marl/mappo_zh.py)
- [chapter6_marl/marl_network.py](chapter6_marl/marl_network.py)
- [chapter7_tricks/grad_clip_value_zh.py](chapter7_tricks/grad_clip_value_zh.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of the Multi-Agent Proximal Policy Optimization (MAPPO) implementation in the PPOxFamily codebase. MAPPO extends the single-agent PPO algorithm to multi-agent reinforcement learning settings using the Centralized Training with Decentralized Execution (CTDE) paradigm. For information about independent policy gradient algorithms, see [Independent Policy Gradient](#7.1).

The implementation focuses on cooperative multi-agent scenarios where agents need to work together to achieve common goals.

Sources: [chapter6_marl/mappo.py](), [chapter6_marl/mappo_zh.py]()

## Overview of MAPPO

MAPPO is an extension of PPO to multi-agent environments that follows the CTDE paradigm. This approach allows agents to access global information during training while only using their local observations during execution, striking a balance between learning effective cooperative behaviors and maintaining practical deployment capabilities.

The key components and characteristics of MAPPO include:

1. **CTDE Architecture**: Using centralized critics with decentralized actors
2. **PPO Policy Update**: Employing the clipped surrogate objective from PPO
3. **Value Function**: Global-information-aware value estimation
4. **Advantage Estimation**: Using Generalized Advantage Estimation (GAE)

### MAPPO in CTDE Framework

```mermaid
flowchart TD
    subgraph "Decentralized Execution (Inference)"
        LocalObs1["Agent 1 Local Observation"] --> Actor1[Actor Network 1]
        LocalObs2["Agent 2 Local Observation"] --> Actor2[Actor Network 2]
        Actor1 --> Action1["Action 1"]
        Actor2 --> Action2["Action 2"]
    end

    subgraph "Centralized Training"
        TrainLocalObs1["Agent 1 Local Observation"] --> TrainActor1[Actor Network 1]
        TrainLocalObs2["Agent 2 Local Observation"] --> TrainActor2[Actor Network 2]
        GlobalState["Global State Information"] --> CentralizedCritic[Centralized Critic]
        
        TrainActor1 --> PPOLoss1["PPO Policy Loss (Agent 1)"]
        TrainActor2 --> PPOLoss2["PPO Policy Loss (Agent 2)"]
        CentralizedCritic --> ValueLoss["Value Loss"]
        
        PPOLoss1 --> TotalLoss["Total Loss"]
        PPOLoss2 --> TotalLoss
        ValueLoss --> TotalLoss
        
        TotalLoss --> Backprop["Backpropagation & Parameter Update"]
    end
```

Sources: [chapter6_marl/mappo.py:15-94](), [chapter6_marl/marl_network.py:118-166]()

## Network Architecture

MAPPO uses a specialized neural network architecture called `CTDEActorCriticNetwork` that implements the CTDE paradigm. This network consists of two major components:

1. **Actor Network (Policy)**: Takes only local observations as input
2. **Critic Network (Value)**: Takes global state information as input

### CTDEActorCriticNetwork Structure

```mermaid
flowchart TD
    LocalObs["Local Observation (B, A, local_obs_shape)"] --> LocalEncoder["Local Encoder"]
    GlobalObs["Global State (B, A, global_obs_shape)"] --> GlobalEncoder["Global Encoder"]
    
    LocalEncoder --> PolicyHead["Policy Head"]
    GlobalEncoder --> ValueHead["Value Head"]
    
    PolicyHead --> Logits["Action Logits (B, A, action_shape)"]
    ValueHead --> Values["Value Estimates (B, A, 1)"]
    
    subgraph "Policy Network (Actor)"
        LocalEncoder
        PolicyHead
    end
    
    subgraph "Value Network (Critic)"
        GlobalEncoder
        ValueHead
    end
```

The network architecture supports two types of global observation formats:
1. **Shared global state**: The same global information is provided to all agents
2. **Agent-specific global state**: Each agent receives a customized global view

Sources: [chapter6_marl/marl_network.py:118-166]()

## Implementation Details

### Core Training Function

The central implementation of MAPPO is contained in the `mappo_training_opeator` function, which orchestrates the entire training process:

```mermaid
flowchart TD
    Start["Initialize Parameters & Model"] --> GenerateData["Generate/Collect Training Data"]
    GenerateData --> ForwardPass["Network Forward Pass"]
    ForwardPass --> AdvantageCalc["Calculate Advantages using GAE"]
    AdvantageCalc --> PPOLoss["Compute PPO Policy Loss"]
    PPOLoss --> ValueLoss["Compute Value Function Loss"]
    ValueLoss --> TotalLoss["Compute Total Loss"]
    TotalLoss --> Backprop["Backpropagation"]
    Backprop --> UpdateParams["Update Network Parameters"]
    UpdateParams --> Log["Log Training Metrics"]
```

Sources: [chapter6_marl/mappo.py:15-94](), [chapter6_marl/mappo_zh.py:17-92]()

### Key Components and Data Flow

The following table outlines the key components in the MAPPO implementation and their responsibilities:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| `CTDEActorCriticNetwork` | Neural network implementing the CTDE architecture | [marl_network.py:118-166]() |
| `ppo_policy_data` | Prepares data for PPO policy loss calculation | Imported from `ppo.py` |
| `ppo_policy_error` | Calculates the PPO clipped surrogate objective | Imported from `ppo.py` |
| `gae` | Computes generalized advantage estimates | Imported from `gae.py` |
| `value_transform/value_inv_transform` | Normalization functions for value estimates (optional) | [chapter4_reward/value_rescale.py:10-29]() |

Sources: [chapter6_marl/mappo.py:7-11](), [chapter6_marl/mappo_zh.py:9-13]()

## Training Process

The MAPPO training process involves the following steps:

1. **Initialize Parameters**: Setup hyperparameters, networks, and optimizers
2. **Collect Experience**: Either from environment interaction or fake data (for testing)
3. **Forward Pass**: Run the actor-critic network on collected data
4. **Advantage Estimation**: Calculate advantages using GAE
5. **Loss Calculation**:
   - PPO Policy Loss: Using clipped surrogate objective
   - Value Loss: Using MSE between predicted values and returns
   - Entropy Loss: To encourage exploration
6. **Parameter Update**: Backpropagation and optimizer step
7. **Logging**: Track performance metrics like loss values and KL divergence

### Data and Tensor Shapes

Understanding the tensor shapes is crucial for implementing MAPPO correctly:

| Tensor | Shape | Description |
|--------|-------|-------------|
| `local_state` | (B, A, local_state_shape) | Local observations for each agent |
| `agent_specific_global_state` | (B, A, agent_specific_global_state_shape) | Agent-specific global information |
| `action` | (B, A) | Actions taken by each agent |
| `reward` | (B, A) | Rewards received by each agent |
| `return_` | (B, A) | Estimated returns for each agent |
| `value` | (B, A) | Predicted value estimates |
| `adv` | (B, A) | Advantage estimates for policy update |

Where:
- B: Batch size
- A: Number of agents

Sources: [chapter6_marl/mappo.py:24-64](), [chapter6_marl/mappo_zh.py:26-66]()

## Mathematical Formulation

MAPPO uses the following key equations:

1. **PPO Clipped Surrogate Objective**:
   The policy is updated to maximize:
   
   L^CLIP(θ) = E_t[ min(r_t(θ)A_t, clip(r_t(θ), 1-ε, 1+ε)A_t) ]
   
   Where:
   - r_t(θ) is the probability ratio
   - A_t is the advantage estimate
   - ε is the clip parameter

2. **Advantage Calculation**:
   GAE is used to compute advantages:
   
   A_t = δ_t + (γλ)δ_(t+1) + ... + (γλ)^(T-t+1)δ_(T-1)
   
   Where:
   - δ_t = r_t + γV(s_(t+1)) - V(s_t)
   - γ is the discount factor
   - λ is the GAE parameter

3. **Total Loss**:
   The total loss combines policy, value, and entropy losses:
   
   L_total = L_policy + c_1 * L_value - c_2 * L_entropy
   
   Where c_1 and c_2 are weighting coefficients.

Sources: [chapter6_marl/mappo.py:65-79](), [chapter6_marl/mappo_zh.py:67-81]()

## Practical Implementation Considerations

### Optimization Techniques

Several techniques can be applied to improve MAPPO training stability:

1. **Gradient Clipping**: Limiting gradient magnitudes to prevent extreme updates
   ```python
   torch.nn.utils.clip_grad_value_(model.parameters(), clip_value)
   ```

2. **Value Normalization**: Applying normalization functions to value estimates
   ```python
   normalized_value = value_transform(value)
   original_value = value_inv_transform(normalized_value)
   ```

3. **Parameter Sharing**: Options for sharing parameters between agents
   - Fully independent (separate networks)
   - Shared networks with separate heads
   - Completely shared networks

Sources: [chapter7_tricks/grad_clip_value_zh.py:10-25](), [chapter4_reward/value_rescale.py:10-50]()

### Implementation Example

The core implementation of the MAPPO training process is in `mappo_training_opeator`, which demonstrates:

1. Setting up the network and optimizer
2. Processing observations and calculating values/logits
3. Computing advantages using GAE
4. Calculating PPO policy loss and value loss
5. Performing a gradient update

The main steps for implementing MAPPO are:

```mermaid
flowchart TD
    A["Define CTDEActorCriticNetwork"] --> B["Initialize Optimizer"]
    B --> C["Forward Pass (local_obs, global_obs)"]
    C --> D["Calculate Advantages with GAE"]
    D --> E["Compute PPO Policy Loss"]
    E --> F["Compute Value Loss"]
    F --> G["Weighted Sum of Losses"]
    G --> H["Backward Pass & Optimizer Step"]
    H --> I["Log Metrics (KL divergence, clip fraction)"]
```

Sources: [chapter6_marl/mappo.py:15-94](), [chapter6_marl/mappo_zh.py:17-92]()

## Conclusion

MAPPO effectively extends PPO to multi-agent reinforcement learning by incorporating the CTDE paradigm. The implementation in this codebase provides a clear framework for training multiple agents to cooperate using shared global information during training while maintaining decentralized execution capabilities.

The implementation is modular, allowing for customization of network architectures, advantage estimation methods, and optimization techniques while maintaining the core PPO algorithm principles.

---

