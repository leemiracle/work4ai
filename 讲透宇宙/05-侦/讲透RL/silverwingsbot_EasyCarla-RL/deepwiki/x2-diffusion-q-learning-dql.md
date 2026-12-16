<!-- source: DeepWiki mcp.deepwiki.com · repo silverwingsbot/EasyCarla-RL · extra page Diffusion Q-Learning (DQL) · fetched 2026-12-07 -->

# Diffusion Q-Learning (DQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/agents/ql_diffusion.py](example/agents/ql_diffusion.py)
- [example/params_dql/actor_200.pth](example/params_dql/actor_200.pth)
- [example/params_dql/critic_200.pth](example/params_dql/critic_200.pth)

</details>



## Purpose and Scope

This document describes the Diffusion Q-Learning (DQL) implementation in the EasyCarla-RL repository. DQL is an advanced reinforcement learning algorithm that combines diffusion models with Q-learning for generating optimal driving actions. This document focuses on the core implementation, architecture, and usage of DQL within the framework. For information about other diffusion-based approaches like Behavior Cloning, see [Behavior Cloning (BC)](#3.1.2).

## Overview

Diffusion Q-Learning represents a novel approach to reinforcement learning by integrating diffusion models with traditional Q-learning. Unlike standard actor-critic methods, DQL uses a diffusion model as the policy (actor) component, enabling more complex and nuanced action distributions.

```mermaid
graph TD
    subgraph "DQL Architecture"
        state["State Input"]
        diffusion["Actor (Diffusion Model)"]
        critic["Critic (Dual Q-Networks)"]
        action["Action Output"]
        
        state --> diffusion
        state --> critic
        diffusion --> action
        action --> critic
    end
```

Sources: [example/agents/ql_diffusion.py:49-101]()

## Core Components

The DQL implementation consists of two primary components:

1. **Critic**: Dual Q-networks that estimate the value of state-action pairs
2. **Actor**: A diffusion model that generates actions conditioned on states

```mermaid
classDiagram
    class Diffusion_QL {
        +MLP model
        +Diffusion actor
        +Critic critic
        +Critic critic_target
        +EMA ema_model
        +train()
        +sample_action()
        +save_model()
        +load_model()
    }
    
    class Critic {
        +q1_model
        +q2_model
        +forward()
        +q1()
        +q_min()
    }
    
    class Diffusion {
        +forward()
        +sample()
        +loss()
    }
    
    Diffusion_QL --> Critic : contains
    Diffusion_QL --> Diffusion : contains as actor
```

Sources: [example/agents/ql_diffusion.py:17-47](), [example/agents/ql_diffusion.py:49-101]()

### Critic Implementation

The critic component implements dual Q-networks for more stable learning:

```mermaid
graph TD
    subgraph "Critic Architecture"
        input["State + Action Input"]
        
        subgraph "Q1 Network"
            q1_l1["Linear Layer"]
            q1_a1["Mish Activation"]
            q1_l2["Linear Layer"]
            q1_a2["Mish Activation"]
            q1_l3["Linear Layer"]
            q1_a3["Mish Activation"]
            q1_out["Output (Q1 Value)"]
            
            q1_l1 --> q1_a1
            q1_a1 --> q1_l2
            q1_l2 --> q1_a2
            q1_a2 --> q1_l3
            q1_l3 --> q1_a3
            q1_a3 --> q1_out
        end
        
        subgraph "Q2 Network"
            q2_l1["Linear Layer"]
            q2_a1["Mish Activation"]
            q2_l2["Linear Layer"]
            q2_a2["Mish Activation"]
            q2_l3["Linear Layer"]
            q2_a3["Mish Activation"]
            q2_out["Output (Q2 Value)"]
            
            q2_l1 --> q2_a1
            q2_a1 --> q2_l2
            q2_l2 --> q2_a2
            q2_a2 --> q2_l3
            q2_l3 --> q2_a3
            q2_a3 --> q2_out
        end
        
        input --> q1_l1
        input --> q2_l1
    end
```

The critic takes concatenated state-action pairs as input and outputs two Q-values. It uses the minimum of these values for a pessimistic estimate, improving stability during training.

Sources: [example/agents/ql_diffusion.py:17-47]()

## Training Process

The DQL training process combines behavior cloning with Q-learning in a unified framework:

```mermaid
flowchart TD
    start["Start Training Loop"]
    sample["Sample Batch from Replay Buffer"]
    
    subgraph "Critic Update"
        get_q["Get Current Q-Values"]
        get_next_action["Generate Next Actions with EMA Model"]
        get_target_q["Compute Target Q-Values"]
        compute_td["Compute TD Error"]
        update_critic["Update Critic"]
    end
    
    subgraph "Actor Update"
        bc_loss["Compute Behavior Cloning Loss"]
        new_action["Generate New Actions"]
        q_loss["Compute Q-Value Loss"]
        combine["Combine Losses"]
        update_actor["Update Actor"]
    end
    
    update_target["Update Target Networks"]
    
    start --> sample
    sample --> get_q
    get_q --> get_next_action
    get_next_action --> get_target_q
    get_target_q --> compute_td
    compute_td --> update_critic
    
    update_critic --> bc_loss
    bc_loss --> new_action
    new_action --> q_loss
    q_loss --> combine
    combine --> update_actor
    
    update_actor --> update_target
    update_target --> sample
```

The training process involves:

1. **Critic Training**: Learning to predict future returns using temporal difference learning
2. **Actor Training**: Combining behavior cloning loss with Q-learning to generate optimal actions
3. **Target Network Updates**: Using exponential moving average (EMA) for stable target values

Sources: [example/agents/ql_diffusion.py:107-185]()

### Key Loss Functions

DQL employs two main loss components:

1. **Critic Loss**: Mean squared error between current Q-values and target Q-values
2. **Actor Loss**: Combination of behavior cloning loss and Q-learning loss

| Loss Component | Formula | Implementation |
|----------------|---------|----------------|
| Critic Loss | MSE(Q₁, target_Q) + MSE(Q₂, target_Q) | [example/agents/ql_diffusion.py:131]() |
| BC Loss | Diffusion model reconstruction loss | [example/agents/ql_diffusion.py:140]() |
| Q Loss | -Q(s,a) / |Q(s,a)| | [example/agents/ql_diffusion.py:143-147]() |
| Actor Loss | BC Loss + η * Q Loss | [example/agents/ql_diffusion.py:148]() |

Sources: [example/agents/ql_diffusion.py:131-148]()

## Action Selection

When selecting actions for environment interaction, DQL uses a sophisticated sampling approach:

```mermaid
flowchart LR
    state["Input State"]
    repeat["Repeat State 50 Times"]
    sample["Sample 50 Actions\nfrom Diffusion Model"]
    q_value["Compute Q-Values\nfor Each Action"]
    select["Select Action via\nSoftmax Sampling"]
    output["Output Selected Action"]
    
    state --> repeat
    repeat --> sample
    sample --> q_value
    q_value --> select
    select --> output
```

This approach:
1. Generates multiple candidate actions from the diffusion model
2. Evaluates each action using the critic (Q-network)
3. Selects among these candidates with a probability proportional to their Q-values

Sources: [example/agents/ql_diffusion.py:187-194]()

## Key Parameters and Configuration

The DQL algorithm can be configured with various hyperparameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `discount` | Discount factor for future rewards | Configurable |
| `tau` | Soft update rate for target networks | Configurable |
| `max_q_backup` | Whether to use maximum Q-value for backup | False |
| `eta` | Weight for Q-learning component | 1.0 |
| `beta_schedule` | Noise schedule for diffusion model | 'linear' |
| `n_timesteps` | Number of diffusion steps | 100 |
| `ema_decay` | Decay rate for EMA model | 0.995 |
| `grad_norm` | Gradient clipping norm | 1.0 |

Sources: [example/agents/ql_diffusion.py:49-101]()

## Usage Example

To use the DQL agent in the EasyCarla environment, follow this typical workflow:

1. **Initialization**:
   ```python
   agent = Diffusion_QL(
       state_dim=obs_dim,
       action_dim=action_dim,
       max_action=max_action,
       device=device,
       discount=0.99,
       tau=0.005,
       # other parameters as needed
   )
   ```

2. **Training**:
   ```python
   for epoch in range(num_epochs):
       # Collect data from environment
       # Store transitions in replay buffer
       
       # Train the agent
       metrics = agent.train(replay_buffer, iterations=1000, batch_size=256)
   ```

3. **Evaluation**:
   ```python
   state = env.reset()
   while not done:
       action = agent.sample_action(state)
       next_state, reward, done, info = env.step(action)
       state = next_state
   ```

4. **Model Saving/Loading**:
   ```python
   # Save model
   agent.save_model(directory_path)
   
   # Load model
   agent.load_model(directory_path)
   ```

Sources: [example/agents/ql_diffusion.py:187-211]()

## Integration with EasyCarla

DQL integrates with the EasyCarla environment through the standard OpenAI Gym interface:

```mermaid
graph TD
    subgraph "Integration Flow"
        env["CarlaEnv\n(Gym Environment)"]
        agent["Diffusion_QL Agent"]
        buffer["Replay Buffer"]
        
        env -->|"states,\nrewards"| agent
        agent -->|"actions"| env
        env -->|"transitions\n(s,a,r,s',done)"| buffer
        buffer -->|"batches"| agent
    end
```

The agent receives observations from the environment, selects actions using its diffusion policy, and learns from the collected experience stored in a replay buffer.

Sources: [example/agents/ql_diffusion.py:107-185](), [example/agents/ql_diffusion.py:187-194]()

## Technical Considerations

When using DQL, consider the following technical aspects:

1. **Computation Requirements**: The diffusion model sampling process is computationally intensive, especially with many diffusion steps.

2. **Stability Techniques**:
   - Dual Q-networks for pessimistic value estimation
   - Target networks updated via EMA for stability
   - Gradient clipping to prevent exploding gradients
   - Learning rate decay scheduling for convergence

3. **Hyperparameter Sensitivity**: The performance can be sensitive to parameters like `eta` (balancing BC and Q-learning), diffusion steps, and EMA decay rate.

Sources: [example/agents/ql_diffusion.py:49-101](), [example/agents/ql_diffusion.py:102-106](), [example/agents/ql_diffusion.py:157-163]()

---

