<!-- source: DeepWiki mcp.deepwiki.com · repo denisyarats/pytorch_sac · page 6 Examples & Tutorials · fetched 2026-12-07 -->

# Examples & Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/sac.ipynb](data/sac.ipynb)
- [train.py](train.py)

</details>



This page provides practical guidance on using the PyTorch SAC implementation for training and evaluating reinforcement learning agents. You'll find step-by-step examples and useful tutorials for getting started with the codebase. For details about the underlying SAC algorithm, see [SAC Algorithm Implementation](#2.2), and for configuration options, refer to [Configuration](#5).

## Basic Training Example

The simplest way to start training an agent is by using the default configuration with a specific environment. Let's walk through a basic example of training a SAC agent on the cheetah run task.

### Quickstart Command

```bash
python train.py env=cheetah_run
```

This command initializes training with the following default flow:

```mermaid
flowchart TD
    A["Initialize Training"] --> B["Create cheetah_run environment"]
    B --> C["Initialize SAC agent"]
    C --> D["Create replay buffer"]
    D --> E["Begin training loop"]
    E --> F["Collect initial random experiences"]
    F --> G["Train agent through environment interaction"]
    G --> H["Periodically evaluate & record videos"]
    H --> I["Store logs and metrics"]

    style A stroke-width:1px
    style G stroke-width:2px
    style H stroke-width:2px
```

Sources: [README.md:24-28](), [train.py:152-159]()

### What Happens During Training

When you run the training command, the system performs these steps:

1. Creates a workspace that initializes the environment, agent, and replay buffer
2. Fills the replay buffer with initial random experiences (seed steps)
3. Runs the training loop where the agent learns by interacting with the environment
4. Periodically evaluates the agent's performance and records videos
5. Saves logs to the experiment directory

The training progress can be monitored through TensorBoard:

```bash
tensorboard --logdir exp
```

Sources: [README.md:24-32](), [train.py:97-149]()

## Configuring Different Environments

The codebase supports various environments from the DeepMind Control Suite (DMC). You can specify the environment by changing the `env` parameter.

### Available Environments

| Environment Name | Description | Command |
|------------------|-------------|---------|
| cheetah_run | Cheetah running task | `python train.py env=cheetah_run` |
| walker_walk | Walker walking task | `python train.py env=walker_walk` |
| ball_in_cup_catch | Ball-in-cup catching task | `python train.py env=ball_in_cup_catch` |
| finger_spin | Finger spinning task | `python train.py env=finger_spin` |
| cartpole_swingup | Cartpole swingup task | `python train.py env=cartpole_swingup` |

The environment setup process is handled by the `make_env` helper function:

```mermaid
flowchart LR
    A["Environment Name"] --> B["make_env()"]
    B --> C["Parse domain & task names"]
    C --> D["Initialize dmc2gym environment"]
    D --> E["Apply seed"]
    E --> F["Validate action space"]
    F --> G["Return ready-to-use environment"]

    style B stroke-width:2px
    style D stroke-width:2px
```

Sources: [train.py:22-39]()

## Customizing Training Parameters

You can customize various aspects of the training process using Hydra's configuration system. Here are some useful parameters you can modify:

### Common Training Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| seed | Random seed for reproducibility | `python train.py seed=42` |
| num_train_steps | Total number of training steps | `python train.py num_train_steps=1000000` |
| num_seed_steps | Steps to fill replay buffer before training | `python train.py num_seed_steps=5000` |
| eval_frequency | Steps between evaluations | `python train.py eval_frequency=10000` |
| num_eval_episodes | Episodes per evaluation | `python train.py num_eval_episodes=10` |
| device | Device to run on (cuda/cpu) | `python train.py device=cuda` |

You can combine multiple parameters:

```bash
python train.py env=cheetah_run seed=42 num_train_steps=2000000 device=cuda
```

For detailed information about all available configuration options, see [Training Configuration](#5.1) and [Agent Configuration](#5.2).

Sources: [train.py:42-65](), [README.md:24-28]()

## Evaluation and Visualization

The system automatically evaluates the agent at regular intervals and can record videos of the agent's performance.

### Evaluation Process

During training, evaluations occur every `eval_frequency` steps. The evaluation process:

1. Runs `num_eval_episodes` episodes with deterministic policy (no exploration)
2. Records video of the first evaluation episode
3. Calculates and logs the average episode reward

```mermaid
flowchart TD
    A["evaluate() method called"] --> B["Run num_eval_episodes"]
    B --> C["For each episode:"]
    C --> D["Reset environment"]
    D --> E["Run episode with deterministic policy"]
    E --> F["Record video if first episode"]
    F --> G["Calculate episode reward"]
    G --> C
    C --> H["Log average episode reward"]
    H --> I["Save video as {step}.mp4"]
    
    style A stroke-width:1px
    style E stroke-width:2px
    style F stroke-width:2px
```

Sources: [train.py:75-95]()

### Enabling Video Recording

Video recording is enabled by default. Videos are saved in the experiment directory with filenames corresponding to the training step. You can control video recording with:

```bash
# Disable video recording
python train.py save_video=False

# Enable video recording (default)
python train.py save_video=True
```

The recorded videos show the agent's behavior at different stages of training, allowing you to visually assess its learning progress.

Sources: [train.py:71-73](), [train.py:87-91]()

## Advanced Usage Examples

This section covers more advanced usage scenarios for the PyTorch SAC implementation.

### Training Process Visualization

The following diagram illustrates the full training process including the agent's interaction with the environment and the update cycle:

```mermaid
sequenceDiagram
    participant Train as "Training Loop"
    participant Agent as "SAC Agent"
    participant Env as "DMC Environment"
    participant Buffer as "Replay Buffer"
    participant Logger as "Logger"
    participant Video as "VideoRecorder"
    
    Note over Train: Start training
    
    loop Until num_seed_steps
        Train->>Env: Reset environment
        Env-->>Train: Initial observation
        Train->>Env: Random action
        Env-->>Train: next_obs, reward, done
        Train->>Buffer: Store experience
    end
    
    loop Until num_train_steps
        Train->>Env: Reset if episode done
        Env-->>Train: Observation
        Train->>Agent: act(obs, sample=True)
        Agent-->>Train: Action
        Train->>Env: Step(action)
        Env-->>Train: next_obs, reward, done
        Train->>Buffer: Store experience
        Train->>Agent: update(replay_buffer)
        Agent->>Buffer: Sample batch
        Buffer-->>Agent: Experiences
        Agent->>Agent: Update networks
        Agent->>Logger: Log metrics
        
        alt Every eval_frequency steps
            Train->>Agent: Evaluate
            loop num_eval_episodes
                Train->>Env: Reset
                Env-->>Train: Initial observation
                loop Until done
                    Train->>Agent: act(obs, sample=False)
                    Agent-->>Train: Action
                    Train->>Env: Step(action)
                    Env-->>Train: next_obs, reward, done
                    Train->>Video: Record frame
                end
            end
            Train->>Logger: Log evaluation metrics
            Train->>Video: Save video
        end
    end
```

Sources: [train.py:97-149](), [train.py:75-95]()

### Code Structure for Experimentation

When experimenting with the codebase, it's helpful to understand the relationship between the main components:

```mermaid
graph TD
    subgraph "Experimentation Flow"
        Train["train.py:Workspace"]
        Config["config/train.yaml"]
        Agent["agent/sac.py:SACAgent"]
        AgentConfig["config/agent/sac.yaml"]
        Env["DMC Environment"]
        Buffer["replay_buffer.py:ReplayBuffer"]
        Log["logger.py:Logger"]
        Video["video.py:VideoRecorder"]
    end
    
    Config -->|"configures"| Train
    Train -->|"instantiates"| Agent
    AgentConfig -->|"configures"| Agent
    Train -->|"creates"| Env
    Train -->|"initializes"| Buffer
    Train -->|"sets up"| Log
    Train -->|"sets up"| Video
    Agent -->|"samples from"| Buffer
    Agent -->|"logs to"| Log
    Env -->|"recorded by"| Video
    
    style Train stroke-width:2px
    style Agent stroke-width:2px
    style Config stroke-width:1px
    style AgentConfig stroke-width:1px
```

Sources: [train.py:42-73]()

### Output Directory Structure

After running an experiment, you'll find the following directory structure:

```
exp/
├── ${date}_${time}_${env}/
│   ├── .hydra/
│   │   ├── config.yaml
│   │   ├── hydra.yaml
│   │   └── overrides.yaml
│   ├── tb/                    # TensorBoard logs
│   ├── videos/                # Evaluation videos
│   │   ├── 10000.mp4
│   │   ├── 20000.mp4
│   │   └── ...
│   └── train.log              # Training log
```

You can examine the training results using TensorBoard:

```bash
tensorboard --logdir exp
```

Sources: [README.md:29-32]()

## Common Workflow Patterns

Here are some common workflow patterns when working with this codebase:

1. **Experiment with different environments**:
   ```bash
   python train.py env=cheetah_run
   python train.py env=walker_walk
   python train.py env=ball_in_cup_catch
   ```

2. **Compare different random seeds**:
   ```bash
   python train.py env=cheetah_run seed=1
   python train.py env=cheetah_run seed=2
   python train.py env=cheetah_run seed=3
   ```

3. **Modify network architecture**:
   ```bash
   python train.py agent.params.hidden_dim=512
   ```

4. **Adjust learning rates**:
   ```bash
   python train.py agent.params.actor_lr=1e-4 agent.params.critic_lr=1e-4
   ```

5. **Change temperature parameter behavior**:
   ```bash
   python train.py agent.params.init_temperature=0.1
   python train.py agent.params.learn_temperature=False
   ```

Sources: [README.md:24-32](), [train.py:152-159]()

## Troubleshooting

Here are some common issues you might encounter and how to resolve them:

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| CUDA out of memory | Model too large for GPU | Reduce `agent.params.hidden_dim` or use smaller batch size |
| Poor performance | Insufficient training | Increase `num_train_steps` |
| Unstable learning | Learning rate too high | Decrease actor and critic learning rates |
| Environment errors | Missing dependencies | Make sure all dependencies in `conda_env.yml` are installed |
| High entropy/randomness | Temperature too high | Decrease `agent.params.init_temperature` |

If you continue to experience issues, refer to the [SAC Algorithm Implementation](#2.2) for deeper understanding of the algorithm components.

Sources: [README.md:17-22]()