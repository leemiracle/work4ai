<!-- source: DeepWiki mcp.deepwiki.com · repo Skylark0924/Rofunc · extra page RL Trainers and Agents · fetched 2026-11-13 -->

# RL Trainers and Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rofunc/config/learning/rl/train/CURICabinetPPORofuncRL.yaml](rofunc/config/learning/rl/train/CURICabinetPPORofuncRL.yaml)
- [rofunc/learning/RofuncRL/agents/base_agent.py](rofunc/learning/RofuncRL/agents/base_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py](rofunc/learning/RofuncRL/agents/mixline/amp_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py](rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py)
- [rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py](rofunc/learning/RofuncRL/agents/mixline/odtrans_agent.py)
- [rofunc/learning/RofuncRL/agents/online/a2c_agent.py](rofunc/learning/RofuncRL/agents/online/a2c_agent.py)
- [rofunc/learning/RofuncRL/agents/online/ppo_agent.py](rofunc/learning/RofuncRL/agents/online/ppo_agent.py)
- [rofunc/learning/RofuncRL/agents/online/sac_agent.py](rofunc/learning/RofuncRL/agents/online/sac_agent.py)
- [rofunc/learning/RofuncRL/agents/online/td3_agent.py](rofunc/learning/RofuncRL/agents/online/td3_agent.py)
- [rofunc/learning/RofuncRL/trainers/ase_trainer.py](rofunc/learning/RofuncRL/trainers/ase_trainer.py)
- [rofunc/learning/RofuncRL/trainers/base_trainer.py](rofunc/learning/RofuncRL/trainers/base_trainer.py)

</details>



## Purpose and Scope

This document explains the Reinforcement Learning (RL) Trainer and Agent system in Rofunc - a key component of the learning framework that enables training RL policies for robot control. The Trainer orchestrates the training process, while Agents implement specific RL algorithms. For information about the specific RL tasks that can be solved with these trainers and agents, see [RL Tasks](#2.1.2).

## Overview

The RL system in Rofunc is organized around two main components:

1. **Trainers**: Classes that manage the training process, coordinate environment interactions, and handle evaluation.
2. **Agents**: Implementations of specific RL algorithms that define the learning strategy and neural network updates.

```mermaid
flowchart TB
    subgraph "RL Training System"
        Trainer["BaseTrainer"]
        Agent["BaseAgent"]
        Env["Environment"]
        Memory["Memory"]
        
        Trainer -->|"initializes"| Agent
        Trainer -->|"interacts with"| Env
        Agent -->|"uses"| Memory
        Trainer -->|"training loop"| Agent
        Env -->|"provides states, rewards"| Agent
        Agent -->|"selects actions"| Env
    end
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:39-306](), [rofunc/learning/RofuncRL/agents/base_agent.py:33-229]()

## Trainer Architecture

The `BaseTrainer` serves as the foundation for all trainers, implementing the core training loop and interaction logic.

```mermaid
classDiagram
    class BaseTrainer {
        +__init__(cfg, env, device, env_name, inference)
        +train()
        +pre_interaction()
        +post_interaction()
        +eval()
        +inference()
        +get_action(states)
        +write_tensorboard()
    }
    
    class ASETrainer {
        +__init__(cfg, env, device, env_name, hrl, inference)
        +pre_interaction()
        +post_interaction()
        +_reset_latents(env_ids)
        +_update_latents()
    }
    
    BaseTrainer <|-- ASETrainer
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:39-306](), [rofunc/learning/RofuncRL/trainers/ase_trainer.py:16-107]()

### Training Process

The main training loop follows this general flow:

1. The environment is reset
2. For each step:
   - `pre_interaction()` is called
   - The agent selects an action
   - The environment is stepped with the action
   - The transition is stored
   - `post_interaction()` is called, which may trigger the agent's learning
3. The environment is closed

```mermaid
sequenceDiagram
    participant Trainer as "BaseTrainer"
    participant Agent as "Agent"
    participant Env as "Environment"
    
    Trainer->>Env: reset()
    Env-->>Trainer: states, info
    loop For each step
        Trainer->>Trainer: pre_interaction()
        Trainer->>Agent: get_action(states)
        Agent-->>Trainer: actions
        Trainer->>Env: step(actions)
        Env-->>Trainer: next_states, rewards, terminated, truncated, info
        Trainer->>Agent: store_transition(states, actions, next_states, rewards, terminated, truncated, info)
        Trainer->>Trainer: post_interaction()
        Note over Trainer,Agent: If conditions met, call agent.update_net()
        Note over Trainer: Optional TensorBoard logging and checkpointing
    end
    Trainer->>Env: close()
```

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:154-202]()

### Key Trainer Methods

- `__init__(cfg, env, device, env_name, inference)`: Initializes the trainer with configuration, environment, and other parameters.
- `train()`: The main training loop that orchestrates environment interactions and agent updates.
- `pre_interaction()`: Called before environment interaction, can be overridden by specific trainers.
- `post_interaction()`: Called after environment interaction, handles logging, checkpointing, and triggering agent updates.
- `eval()`: Evaluates the agent on the evaluation environment.
- `inference()`: Runs the agent in inference mode without training.

Sources: [rofunc/learning/RofuncRL/trainers/base_trainer.py:40-306]()

## Agent Architecture

The `BaseAgent` provides the foundation for all RL agent implementations, defining common functionality and interfaces.

```mermaid
classDiagram
    class BaseAgent {
        +__init__(cfg, observation_space, action_space, memory, device, experiment_dir, rofunc_logger)
        +act(states) abstract
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net() abstract
        +save_ckpt(path)
        +load_ckpt(path, load_modules)
        +track_data(tag, value)
    }
    
    class PPOAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class SACAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class TD3Agent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class A2CAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class AMPAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class ASEAgent {
        +act(states, deterministic, ase_latents)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
    }
    
    class ASEHRLAgent {
        +act(states, deterministic)
        +store_transition(states, actions, next_states, rewards, terminated, truncated, infos)
        +update_net()
        +_get_llc_action(states, omega_actions)
    }
    
    BaseAgent <|-- PPOAgent
    BaseAgent <|-- SACAgent
    BaseAgent <|-- TD3Agent
    BaseAgent <|-- A2CAgent
    BaseAgent <|-- AMPAgent
    AMPAgent <|-- ASEAgent
    BaseAgent <|-- ASEHRLAgent
```

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py:33-229](), [rofunc/learning/RofuncRL/agents/online/ppo_agent.py:34-344](), [rofunc/learning/RofuncRL/agents/online/sac_agent.py:35-288](), [rofunc/learning/RofuncRL/agents/online/td3_agent.py:36-270](), [rofunc/learning/RofuncRL/agents/online/a2c_agent.py:35-307](), [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py:36-446](), [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py:31-437](), [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py:39-441]()

### Key Agent Methods

- `__init__(cfg, observation_space, action_space, memory, device, experiment_dir, rofunc_logger)`: Initializes the agent with configuration and spaces.
- `act(states, deterministic=False)`: Selects actions based on the current state observations, returns actions and optional log probabilities.
- `store_transition(states, actions, next_states, rewards, terminated, truncated, infos)`: Stores transitions in the agent's memory.
- `update_net()`: Updates the agent's networks using the stored transitions.
- `save_ckpt(path)`: Saves the agent's model checkpoints.
- `load_ckpt(path, load_modules=None)`: Loads the agent's model checkpoints.

Sources: [rofunc/learning/RofuncRL/agents/base_agent.py:33-229]()

## Agent Types

Rofunc supports multiple RL agent types, categorized into Online RL, Mixline RL, and experimental algorithms.

### Online RL Agents

These are standard online RL algorithms that learn directly from environment interactions.

#### PPO Agent

Proximal Policy Optimization (PPO) is an on-policy algorithm that uses clipped surrogate objectives to ensure stable learning.

```python
# Key configuration parameters for PPO
discount: 0.99                      # Discount factor gamma
td_lambda: 0.95                     # TD(lambda) for GAE
learning_epochs: 8                  # Number of epochs per update
mini_batch_size: 8                  # Mini-batch size
lr_a: 5e-4                          # Actor learning rate
lr_c: 5e-4                          # Critic learning rate
entropy_loss_scale: 0.01            # Entropy loss scale
ratio_clip: 0.2                     # PPO clipping parameter
```

Sources: [rofunc/learning/RofuncRL/agents/online/ppo_agent.py:34-344](), [rofunc/config/learning/rl/train/CURICabinetPPORofuncRL.yaml:1-92]()

#### SAC Agent

Soft Actor-Critic (SAC) is an off-policy algorithm that optimizes a stochastic policy with entropy regularization.

Key components:
- Actor network that outputs actions and log probabilities
- Twin critics for value estimation (reduces overestimation bias)
- Entropy coefficient that can be automatically adjusted

Sources: [rofunc/learning/RofuncRL/agents/online/sac_agent.py:35-288]()

#### TD3 Agent

Twin Delayed Deep Deterministic Policy Gradient (TD3) improves upon DDPG with twin critics, delayed policy updates, and target policy smoothing.

Key features:
- Twin critics to reduce value overestimation
- Delayed policy updates
- Target policy smoothing with noise

Sources: [rofunc/learning/RofuncRL/agents/online/td3_agent.py:36-270]()

#### A2C Agent

Advantage Actor-Critic (A2C) is an on-policy algorithm that uses the advantage function to reduce variance in policy gradient updates.

Sources: [rofunc/learning/RofuncRL/agents/online/a2c_agent.py:35-307]()

### Mixline RL Agents

These agents combine online RL with reference data, typically for motion generation and control.

#### AMP Agent

Adversarial Motion Priors (AMP) uses a discriminator to encourage the agent to produce realistic motions similar to reference data.

```mermaid
flowchart TB
    subgraph "AMP Components"
        Policy["Policy Network"]
        Value["Value Network"]
        Disc["Discriminator Network"]
        MotionData["Motion Dataset"]
        ReplayBuffer["Replay Buffer"]
        
        Policy -->|"selects actions"| Actions
        States -->|"input"| Policy
        States -->|"input"| Value
        AmpStates["AMP States"] -->|"input"| Disc
        MotionData -->|"reference data"| Disc
        ReplayBuffer -->|"previous experience"| Disc
        
        Disc -->|"style rewards"| CombinedRewards
        TaskRewards -->|"task rewards"| CombinedRewards
        CombinedRewards -->|"learning signal"| Policy
        CombinedRewards -->|"target values"| Value
    end
```

Key features:
- Task rewards for achieving objectives
- Style rewards from a discriminator to ensure motion realism
- Motion dataset for reference motions

Sources: [rofunc/learning/RofuncRL/agents/mixline/amp_agent.py:36-446]()

#### ASE Agent

Adversarial Skill Embeddings (ASE) extends AMP with a latent skill space, allowing for more diverse and reusable skills.

Key additions to AMP:
- Encoder network to produce skill embeddings
- Skill latent space for controlling the type of motion

Sources: [rofunc/learning/RofuncRL/agents/mixline/ase_agent.py:31-437]()

#### ASE HRL Agent

Hierarchical Reinforcement Learning with ASE uses a pre-trained low-level controller (LLC) with a high-level policy for task planning.

```mermaid
flowchart TB
    subgraph "ASE HRL Components"
        HighLevelPolicy["High-Level Policy"]
        LowLevelController["Low-Level Controller (ASE)"]
        HighLevelValue["High-Level Value Network"]
        
        TaskStates["Task States"] -->|"input"| HighLevelPolicy
        HighLevelPolicy -->|"omega_actions (skill embeddings)"| LowLevelController
        TaskAgnosticStates["Task-Agnostic States"] -->|"input"| LowLevelController
        LowLevelController -->|"low-level actions"| Actions
        
        TaskStates -->|"input"| HighLevelValue
        CombinedRewards -->|"learning signal"| HighLevelPolicy
        CombinedRewards -->|"target values"| HighLevelValue
    end
```

Key features:
- High-level policy outputs skill embeddings
- Pre-trained low-level controller (ASE) translates embeddings to actions
- Hierarchical structure for long-horizon tasks

Sources: [rofunc/learning/RofuncRL/agents/mixline/ase_hrl_agent.py:39-441]()

### Specialized Trainers

Some RL algorithms require specialized trainers to handle their unique requirements.

#### ASE Trainer

The ASE Trainer is specifically designed to work with ASE and ASE HRL agents, handling latent skill management and reference motion collection.

Key functionality:
- Management of skill latent space
- Periodic updating of skill latents
- Reference motion collection for training

Sources: [rofunc/learning/RofuncRL/trainers/ase_trainer.py:16-107]()

## Training Configuration

RL training in Rofunc is highly configurable through YAML configuration files. Here's an example PPO configuration:

```yaml
# Trainer parameters
Trainer:
  experiment_name:                            # Experiment name for logging
  write_interval: 100                         # TensorBoard write interval
  maximum_steps: 100000                       # Maximum training steps
  eval_flag: False                            # Enable/disable evaluation
  
# Agent parameters
Agent:
  discount: 0.99                              # Discount factor gamma
  td_lambda: 0.95                             # TD(lambda) for GAE
  learning_epochs: 8                          # Epochs per update
  mini_batch_size: 8                          # Mini-batch size
  lr_a: 5e-4                                  # Actor learning rate
  lr_c: 5e-4                                  # Critic learning rate
  
# Model parameters
Model:
  actor:
    type: "Gaussian"                          # Actor distribution type
    mlp_hidden_dims: [ 512, 256, 128 ]        # Actor network architecture
  critic:
    mlp_hidden_dims: [ 512, 256, 128 ]        # Critic network architecture
```

Sources: [rofunc/config/learning/rl/train/CURICabinetPPORofuncRL.yaml:1-92]()

## Usage Flow

The typical usage flow for training an RL agent in Rofunc involves:

1. Creating an environment
2. Initializing a trainer with the environment and configuration
3. Creating an agent through the trainer
4. Running the training loop

```mermaid
sequenceDiagram
    participant User
    participant Environment
    participant Trainer
    participant Agent
    
    User->>Environment: Create environment
    User->>Trainer: Initialize trainer(cfg, env, device)
    Trainer->>Agent: Initialize agent
    User->>Trainer: Call train()
    
    loop Training Loop
        Trainer->>Environment: Step with actions
        Environment-->>Trainer: next_states, rewards
        Trainer->>Agent: store_transition()
        Trainer->>Agent: update_net() periodically
    end
    
    User->>Trainer: Call inference() for testing
```

## Conclusion

The RL Trainers and Agents system in Rofunc provides a flexible and extensible framework for training various reinforcement learning algorithms. From standard online RL methods like PPO and SAC to specialized algorithms for motion generation like AMP and ASE, the architecture supports diverse learning approaches while maintaining a consistent interface.

---

