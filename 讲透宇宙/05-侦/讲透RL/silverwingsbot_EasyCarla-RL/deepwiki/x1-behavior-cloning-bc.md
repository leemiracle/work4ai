<!-- source: DeepWiki mcp.deepwiki.com · repo silverwingsbot/EasyCarla-RL · extra page Behavior Cloning (BC) · fetched 2026-12-07 -->

# Behavior Cloning (BC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/agents/bc_diffusion.py](example/agents/bc_diffusion.py)

</details>



## Purpose and Scope

This page documents the Behavior Cloning (BC) implementation within the EasyCarla-RL framework. The implementation uses diffusion models for imitating expert driving behaviors. For information about reinforcement learning approaches with diffusion models, see [Diffusion Q-Learning (DQL)](#3.1.1).

## Introduction to Behavior Cloning

Behavior Cloning is an imitation learning technique where an agent learns to mimic expert demonstrations without requiring a reward function. Unlike DQL, which learns through exploration and exploitation based on rewards, BC directly learns a mapping from states to actions by supervised learning from expert trajectories.

The implementation in EasyCarla-RL uses diffusion models, a class of generative models that gradually add and then remove noise from data, to model the distribution of expert actions conditioned on states.

Sources: [example/agents/bc_diffusion.py:1-78]()

## System Architecture

```mermaid
graph TD
    subgraph "Diffusion_BC"
        init["__init__()"]
        train["train()"]
        sample["sample_action()"]
        save["save_model()"]
        load["load_model()"]
    end
    
    subgraph "Components"
        mlp["MLP Model"]
        diff["Diffusion Model"]
        opt["Adam Optimizer"]
    end
    
    subgraph "External"
        buffer["Replay Buffer"]
        env["CarlaEnv"]
    end
    
    init --> mlp
    init --> diff
    init --> opt
    
    buffer --> train
    train --> diff
    env --> sample
    sample --> diff
    
    style Diffusion_BC stroke-width:2px
```

The Diffusion BC agent is encapsulated in the `Diffusion_BC` class, which initializes an MLP model, a diffusion model for action generation, and an optimizer for training. It interacts with the EasyCarla environment by sampling actions based on observed states and learns from a replay buffer containing expert demonstrations.

Sources: [example/agents/bc_diffusion.py:15-77]()

## Implementation Details

### Class Structure

The `Diffusion_BC` class has the following core components:

```mermaid
classDiagram
    class Diffusion_BC {
        +model: MLP
        +actor: Diffusion
        +actor_optimizer: Adam
        +max_action: float
        +action_dim: int
        +discount: float
        +tau: float
        +device: string
        +__init__(state_dim, action_dim, max_action, device, discount, tau, beta_schedule, n_timesteps, lr)
        +train(replay_buffer, iterations, batch_size, log_writer)
        +sample_action(state)
        +save_model(dir, id)
        +load_model(dir, id)
    }
```

Sources: [example/agents/bc_diffusion.py:15-77]()

### Initialization Parameters

The Diffusion BC model is initialized with several parameters that configure its behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `state_dim` | int | Dimension of the state space |
| `action_dim` | int | Dimension of the action space |
| `max_action` | float | Maximum value of actions (for scaling) |
| `device` | str | Device to run computations on (CPU/GPU) |
| `discount` | float | Discount factor for future rewards |
| `tau` | float | Target network update rate |
| `beta_schedule` | str | Schedule for noise addition in diffusion (default: 'linear') |
| `n_timesteps` | int | Number of timesteps in diffusion process (default: 100) |
| `lr` | float | Learning rate for optimizer (default: 2e-4) |

Sources: [example/agents/bc_diffusion.py:16-27]()

### Training Process

The training process follows these steps:

1. Sample batch of state-action pairs from the replay buffer
2. Calculate loss using the diffusion model
3. Perform gradient descent update
4. Track metrics for monitoring

```mermaid
sequenceDiagram
    participant RB as "Replay Buffer"
    participant Agent as "Diffusion_BC"
    participant Actor as "Diffusion Actor"
    participant Opt as "Optimizer"
    
    Agent->>RB: sample(batch_size)
    RB-->>Agent: state, action, next_state, reward, not_done
    Agent->>Actor: loss(action, state)
    Actor-->>Agent: loss
    Agent->>Opt: zero_grad()
    Agent->>Opt: loss.backward()
    Agent->>Opt: step()
    Agent->>Agent: Update metrics
```

The training method returns metrics including the behavior cloning loss for monitoring training progress.

Sources: [example/agents/bc_diffusion.py:40-58]()

### Action Sampling

The action sampling process:

1. Convert state to PyTorch tensor and send to device
2. Use the diffusion model to sample an action conditioned on the state
3. Convert the sampled action back to numpy array for environment interaction

```mermaid
flowchart LR
    state["State from Environment"] --> convert["Convert to Tensor"]
    convert --> diffusion["Diffusion.sample()"]
    diffusion --> numpy["Convert to Numpy"]
    numpy --> action["Action to Environment"]
```

Sources: [example/agents/bc_diffusion.py:60-64]()

### Model Persistence

The class provides methods to save and load the trained model:

- `save_model(dir, id=None)`: Saves the actor model to a specified directory, optionally with an ID
- `load_model(dir, id=None)`: Loads the actor model from a specified directory, optionally with an ID

Sources: [example/agents/bc_diffusion.py:66-76]()

## Diffusion Model for Behavior Cloning

The core of the BC implementation is the diffusion model, which is initialized as follows:

```mermaid
flowchart LR
    subgraph "Diffusion_BC.__init__()"
        create_mlp["Create MLP model"]
        create_diff["Create Diffusion model"]
        create_opt["Create optimizer"]
    end
    
    create_mlp --> model["self.model"]
    model --> create_diff
    create_diff --> actor["self.actor"]
    actor --> create_opt
    create_opt --> optimizer["self.actor_optimizer"]
```

The MLP model serves as the backbone network for the diffusion process, handling the denoising step predictions. The diffusion model itself implements the noise addition and removal process that enables sampling actions from a learned distribution.

Sources: [example/agents/bc_diffusion.py:27-32]()

## Usage Example

Here's how you would typically use the Diffusion BC agent within the EasyCarla environment:

1. Initialize the agent with appropriate parameters
2. Load a dataset of expert demonstrations into a replay buffer
3. Train the agent using the replay buffer
4. Deploy the trained agent for inference

```mermaid
flowchart TD
    init["Initialize Diffusion_BC"] --> load["Load Expert Data to Replay Buffer"]
    load --> train["Train: agent.train(replay_buffer, iterations)"]
    train --> save["Save Model: agent.save_model(directory)"]
    save --> deploy["Deploy for Inference"]
    deploy --> state["Receive State from Environment"]
    state --> action["Sample Action: agent.sample_action(state)"]
    action --> env["Execute Action in Environment"]
    env --> state
```

Sources: [example/agents/bc_diffusion.py:40-58](), [example/agents/bc_diffusion.py:60-64]()

## Integration with EasyCarla Environment

The Diffusion BC agent is designed to work with the EasyCarla environment by:

1. Consuming observations from the environment via the `sample_action` method
2. Producing actions that can be directly fed back to the environment
3. Learning from expert demonstrations collected from the environment

When deployed, the agent performs inference by sampling actions from the learned diffusion model, which approximates the expert's policy.

Sources: [example/agents/bc_diffusion.py:60-64]()

## Comparison with DQL

Unlike the DQL implementation (see [DQL](#3.1.1)), Behavior Cloning:

1. Doesn't require a reward function or a critic network
2. Learns directly from expert demonstrations rather than through environment interaction
3. Doesn't optimize for long-term rewards
4. Is typically simpler to train but may suffer from distribution shift when the agent encounters states not seen in the training data

The implementation in EasyCarla-RL uses the same diffusion model architecture for both approaches, but with different training objectives and procedures.

Sources: [example/agents/bc_diffusion.py:1-78]()

---

