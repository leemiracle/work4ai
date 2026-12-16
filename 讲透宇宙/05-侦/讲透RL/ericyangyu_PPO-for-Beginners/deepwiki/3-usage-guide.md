<!-- source: DeepWiki mcp.deepwiki.com · repo ericyangyu/PPO-for-Beginners · page 3 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [graph_code/ppo_for_beginners/ppo.py](graph_code/ppo_for_beginners/ppo.py)
- [main.py](main.py)
- [ppo.py](ppo.py)

</details>



## Purpose and Scope

This guide provides comprehensive instructions on how to use the PPO for Beginners implementation to train and test reinforcement learning agents. It covers the practical aspects of setting up, training, and evaluating models using this PPO implementation. For detailed information about the PPO algorithm implementation itself, see [PPO Algorithm Implementation](#2), and for tools to analyze agent performance, see [Performance Analysis Tools](#4).

## Getting Started

### Installation

To set up the environment and install all necessary dependencies:

```bash
# Create and activate a Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows, use: venv\Scripts\activate

# Install required dependencies
pip install -r requirements.txt
```

Sources: [README.md:22-27]()

### System Architecture Overview

The following diagram shows the main components involved in training and testing PPO models:

```mermaid
flowchart TB
    User(["User"])
    User -->|"python main.py [args]"| Main["main.py"]
    
    subgraph "Configuration"
        Args["arguments.py"]
        HParams["Hyperparameters"]
    end
    
    subgraph "Core Components"
        PPO["ppo.py (PPO Class)"]
        Network["network.py (FeedForwardNN)"]
        Eval["eval_policy.py"]
    end
    
    subgraph "Environment"
        Gym["Gymnasium Environment"]
    end
    
    Main --> Args
    Main --> HParams
    Main -->|"train()"| PPO
    Main -->|"test()"| Eval
    
    PPO --> Network
    PPO <-->|"interact"| Gym
    Eval <-->|"evaluate"| Gym
    
    PPO -->|"save models"| Models["Model Files\n(ppo_actor.pth\nppo_critic.pth)"]
    Eval -->|"load model"| Models
```

Sources: [main.py:15-117](), [ppo.py:17-67]()

## Basic Usage

### Training a New Model

To train a model from scratch:

```bash
python main.py
```

This will start training with default parameters on the Pendulum-v1 environment and save models periodically.

Sources: [README.md:29-32](), [main.py:84-117]()

### Testing a Trained Model

To evaluate a previously trained model:

```bash
python main.py --mode test --actor_model ppo_actor.pth
```

This loads the specified actor model and runs it in the environment with rendering enabled.

Sources: [README.md:34-37](), [main.py:50-82]()

### Continuing Training from Existing Models

To continue training from previously saved models:

```bash
python main.py --actor_model ppo_actor.pth --critic_model ppo_critic.pth
```

This initializes the PPO with the provided actor and critic networks and continues training from there.

Sources: [README.md:39-42](), [main.py:15-48]()

## Command Line Interface

The application accepts several command line arguments through `arguments.py`:

```mermaid
flowchart LR
    CLI["Command Line\nArguments"]
    
    subgraph "arguments.py"
        Parser["ArgumentParser"]
        Args["args"]
    end
    
    CLI -->|"parses"| Parser
    Parser -->|"returns"| Args
    
    Args --> Mode["mode\n(train/test)"]
    Args --> ActorModel["actor_model\n(path to .pth file)"]
    Args --> CriticModel["critic_model\n(path to .pth file)"]
    
    Mode -->|"determines"| Behavior["Training or Testing"]
    ActorModel -->|"used for"| Loading["Loading actor network"]
    CriticModel -->|"used for"| LoadingCritic["Loading critic network"]
```

The command line arguments include:

| Argument | Default | Description |
|----------|---------|-------------|
| `--mode` | `train` | Mode to run the program in (`train` or `test`) |
| `--actor_model` | `''` | Path to the actor model file (.pth) |
| `--critic_model` | `''` | Path to the critic model file (.pth) |

Sources: [main.py:119-121](), [README.md:34-42]()

## Configuration Options

### Hyperparameters

The PPO implementation uses several hyperparameters that can be configured to optimize performance for different environments. The default hyperparameters are defined in the PPO class initialization, and can be overridden in the `main.py` file.

Key hyperparameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `timesteps_per_batch` | 4800 | Number of timesteps collected per batch |
| `max_timesteps_per_episode` | 1600 | Maximum timesteps per episode |
| `n_updates_per_iteration` | 5 | Update iterations for each batch |
| `lr` | 0.005 | Learning rate for optimizer |
| `gamma` | 0.95 | Discount factor for rewards |
| `clip` | 0.2 | Clip parameter for PPO objective |
| `render` | True | Whether to render the environment |
| `render_every_i` | 10 | Render every nth iteration |
| `save_freq` | 10 | Save model every n iterations |

Example of setting hyperparameters in `main.py`:

```python
hyperparameters = {
    'timesteps_per_batch': 2048, 
    'max_timesteps_per_episode': 200, 
    'gamma': 0.99, 
    'n_updates_per_iteration': 10,
    'lr': 3e-4, 
    'clip': 0.2,
    'render': True,
    'render_every_i': 10
}
```

Sources: [main.py:94-106](), [ppo.py:320-357]()

### Configuring Environments

The repository is set up to work with Gymnasium environments that have continuous observation and action spaces. The environment is initialized in `main.py`:

```python
env = gym.make('Pendulum-v1', render_mode='human' if args.mode == 'test' else 'rgb_array')
```

To use a different environment, modify this line with your desired environment name. Make sure the environment has compatible observation and action spaces:

```mermaid
flowchart TD
    Main["main.py"] -->|"creates"| Environment["gym.make(env_name)"]
    Environment -->|"must have"| BoxObs["gymnasium.spaces.Box\nObservation Space"]
    Environment -->|"must have"| BoxAct["gymnasium.spaces.Box\nAction Space"]
    
    PPO["PPO Class"] -->|"validates"| Compatibility["Environment Compatibility\nassert(type(env.observation_space) == gym.spaces.Box)\nassert(type(env.action_space) == gym.spaces.Box)"]
```

Sources: [main.py:108-111](), [ppo.py:33-35]()

## Training Process Workflow

The training process follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant Main as main.py
    participant PPO as ppo.py
    participant Env as Environment
    
    User->>Main: python main.py
    Main->>PPO: Create PPO model
    Main->>PPO: model.learn(total_timesteps)
    
    loop Until total_timesteps
        PPO->>PPO: rollout()
        
        loop Until batch is filled
            PPO->>Env: reset()
            Env->>PPO: initial observation
            
            loop Episode steps
                PPO->>PPO: get_action(obs)
                PPO->>Env: env.step(action)
                Env->>PPO: obs, reward, done, info
                PPO->>PPO: Store transition
                alt if done
                    PPO->>PPO: Break episode
                end
            end
        end
        
        PPO->>PPO: compute_rtgs(batch_rews)
        PPO->>PPO: Calculate advantages
        
        loop n_updates_per_iteration
            PPO->>PPO: Evaluate current policy
            PPO->>PPO: Update actor and critic networks
        end
        
        PPO->>PPO: _log_summary()
        
        alt if i_so_far % save_freq == 0
            PPO->>PPO: Save actor and critic models
        end
    end
    
    Main->>User: Training complete
```

Sources: [ppo.py:67-150](), [ppo.py:151-231]()

## Model Evaluation

When testing a trained model, the following process is used:

```mermaid
flowchart TD
    Start["Start Testing"] --> LoadModel["Load Actor Model"]
    LoadModel --> CreatePolicy["Create FeedForwardNN Policy"]
    CreatePolicy --> EvalPolicy["Run eval_policy()"]
    
    subgraph "eval_policy.py"
        EvalPolicy --> ResetEnv["Reset Environment"]
        ResetEnv --> Loop["For each episode"]
        Loop --> GetAction["Get deterministic action\nfrom policy"]
        GetAction --> StepEnv["Step environment"]
        StepEnv --> RenderEnv["Render environment"]
        RenderEnv --> CheckDone{"Done?"}
        CheckDone -->|"No"| GetAction
        CheckDone -->|"Yes"| NextEpisode{"More episodes?"}
        NextEpisode -->|"Yes"| ResetEnv
        NextEpisode -->|"No"| End["End Evaluation"]
    end
```

Sources: [main.py:50-82](), [README.md:34-37]()

## Saving and Loading Models

Models are automatically saved during training according to the `save_freq` parameter:

```python
if i_so_far % self.save_freq == 0:
    torch.save(self.actor.state_dict(), './ppo_actor.pth')
    torch.save(self.critic.state_dict(), './ppo_critic.pth')
```

To load these models for testing or continued training, use the `--actor_model` and `--critic_model` command line arguments.

Sources: [ppo.py:146-149](), [main.py:33-38]()

## Common Usage Examples

Here are some common usage examples:

### Basic Training for 200M Timesteps

```bash
python main.py
```

### Training with Custom Hyperparameters

Modify the hyperparameters dictionary in `main.py` to customize training parameters:

```python
hyperparameters = {
    'timesteps_per_batch': 4096,      # Double the default batch size
    'max_timesteps_per_episode': 400, # Longer episodes
    'gamma': 0.99,                    # Higher discount factor
    'lr': 1e-4,                       # Lower learning rate
    'clip': 0.1,                      # Tighter clipping
    'seed': 42                        # Set seed for reproducibility
}
```

### Testing with Rendering

```bash
python main.py --mode test --actor_model ppo_actor.pth
```

This loads the saved actor model and runs it in the environment with full rendering enabled.

Sources: [main.py:94-106](), [README.md:29-37]()

## Limitations and Compatible Environments

This PPO implementation only works with environments that have:
1. Continuous observation spaces (`gym.spaces.Box`)
2. Continuous action spaces (`gym.spaces.Box`)

For a list of compatible environments, see the [Gymnasium documentation](https://gymnasium.farama.org/environments/classic_control/). Popular environments that work with this implementation include:

- Pendulum-v1
- MountainCarContinuous-v0
- LunarLanderContinuous-v2
- BipedalWalker-v3
- Various MuJoCo environments (HalfCheetah-v4, Hopper-v4, etc.)

Sources: [README.md:63-66](), [ppo.py:33-35]()

---

