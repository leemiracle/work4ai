<!-- source: DeepWiki mcp.deepwiki.com · repo kaymen99/Robot-arm-control-with-RL · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [training/ddpg_her.py](training/ddpg_her.py)
- [training/td3_her_training.py](training/td3_her_training.py)

</details>



This document provides quick start instructions for training and running the robot arm control system. It covers environment setup, basic usage patterns, and initial configuration steps needed to begin training reinforcement learning agents.

For detailed information about the neural network architectures, see [Neural Networks](#3). For comprehensive training guides, see [Training](#6). For evaluation and demonstration procedures, see [Evaluation and Demo](#7).

## Prerequisites and Environment Setup

The system requires Python with several key dependencies for reinforcement learning and robotics simulation:

| Component | Purpose |
|-----------|---------|
| `gymnasium` | RL environment interface |
| `panda_gym` | Robot arm simulation environment |
| `tensorflow` | Deep learning framework |
| `numpy` | Numerical computing |

The system is designed to work with the `PandaReach-v3` environment, which provides a 7 DOF robot arm reaching task with continuous action spaces.

Sources: [README.md:1-71](), [training/ddpg_her.py:1-6](), [training/td3_her_training.py:1-6]()

## Quick Start Workflow

The following diagram shows the basic workflow for getting started with the system:

```mermaid
flowchart TD
    A["`**Start**`"] --> B["`**Setup Environment**
    - Install dependencies
    - Clone repository`"]
    
    B --> C["`**Choose Algorithm**
    DDPG or TD3`"]
    
    C --> D["`**Run Training Script**
    python training/ddpg_her.py
    or
    python training/td3_her_training.py`"]
    
    D --> E["`**Monitor Progress**
    - Episode scores
    - Average performance`"]
    
    E --> F["`**Evaluate Model**
    python main.py`"]
    
    F --> G["`**View Results**
    - Animation output
    - Performance metrics`"]
    
    G --> H["`**End**`"]
```

Sources: [README.md:37-41](), [training/ddpg_her.py:8-73](), [training/td3_her_training.py:7-72](), [main.py:1-46]()

## Training Your First Model

### DDPG Training

To train a DDPG agent with Hindsight Experience Replay:

```bash
python training/ddpg_her.py
```

The training script implements a standard RL training loop with HER augmentation:

```mermaid
flowchart TD
    A["`**Start Training**
    training/ddpg_her.py`"] --> B["`**Initialize Environment**
    env = gym.make('PandaReach-v3')`"]
    
    B --> C["`**Create Agent**
    agent = DDPGAgent(env=env, input_dims=obs_shape)`"]
    
    C --> D["`**Episode Loop**
    for i in range(n_games):`"]
    
    D --> E["`**Collect Experience**
    - agent.choose_action(state, False)
    - env.step(action)
    - agent.remember(state, action, reward, new_state, done)`"]
    
    E --> F["`**HER Augmentation**
    her_augmentation(agent, obs_array, actions_array, new_obs_array)`"]
    
    F --> G["`**Learning Phase**
    for _ in range(opt_steps):
        agent.learn()`"]
    
    G --> H["`**Update Metrics**
    - score_history.append(score)
    - avg_score = np.mean(score_history[-100:])`"]
    
    H --> I{"`**More Episodes?**`"}
    I -->|Yes| D
    I -->|No| J["`**Training Complete**`"]
```

Key training parameters are configured directly in the script:
- `n_games = 1500`: Number of training episodes
- `opt_steps = 64`: Optimization steps per episode

Sources: [training/ddpg_her.py:8-73]()

### TD3 Training

To train a TD3 agent with Hindsight Experience Replay:

```bash
python training/td3_her_training.py
```

The TD3 training script follows the same structure as DDPG training but uses the `TD3Agent` class:

| Training Parameter | DDPG Script | TD3 Script |
|-------------------|-------------|------------|
| Agent Class | `DDPGAgent` | `TD3Agent` |
| Environment | `PandaReach-v3` | `PandaReach-v3` |
| Episodes | 1500 | 1500 |
| Optimization Steps | 64 | 64 |
| HER Integration | ✓ | ✓ |

Sources: [training/td3_her_training.py:7-72]()

## State Space Configuration

Both training scripts handle the complex observation space structure of the `PandaReach-v3` environment:

```mermaid
graph LR
    A["`**Environment Observation**
    env.observation_space`"] --> B["`**observation**
    Robot joint states`"]
    
    A --> C["`**achieved_goal**
    Current end-effector position`"]
    
    A --> D["`**desired_goal**
    Target position`"]
    
    B --> E["`**State Concatenation**
    np.concatenate((curr_obs, curr_achgoal, curr_desgoal))`"]
    C --> E
    D --> E
    
    E --> F["`**Agent Input**
    input_dims=obs_shape`"]
```

The state space calculation is performed as:
```python
obs_shape = env.observation_space['observation'].shape[0] + \
            env.observation_space['achieved_goal'].shape[0] + \
            env.observation_space['desired_goal'].shape[0]
```

Sources: [training/ddpg_her.py:17-19](), [training/td3_her_training.py:16-18](), [main.py:8-10]()

## Running Demos and Evaluation

After training, you can evaluate your trained model and create visualizations:

```bash
python main.py
```

The demo script loads a pre-trained agent and creates an animated visualization:

```mermaid
flowchart TD
    A["`**Start Demo**
    python main.py`"] --> B["`**Setup Environment**
    env = gym.make('PandaReach-v3', render_mode='rgb_array')`"]
    
    B --> C["`**Load Trained Agent**
    agent = DDPGAgent(env=env, input_dims=obs_shape)
    agent.load_models()`"]
    
    C --> D["`**Episode Loop**
    for i in range(200):`"]
    
    D --> E["`**Generate Actions**
    action = agent.choose_action(state)`"]
    
    E --> F["`**Execute & Render**
    env.step(action)
    images.append(env.render())`"]
    
    F --> G["`**Save Animation**
    write_apng('anim.png', images, delay=60)`"]
    
    G --> H["`**Display Results**
    Image(filename='anim.png')`"]
```

The demo script generates an animated PNG showing the robot arm's movements during task execution.

Sources: [main.py:1-46]()

## Configuration Basics

### Hyperparameter Modification

Algorithm hyperparameters can be modified by editing the respective agent classes:

| Parameter Type | Location | Examples |
|----------------|----------|----------|
| Learning Rates | `agents/ddpg.py`, `agents/td3.py` | `alpha`, `beta` |
| Discount Factor | Agent classes | `gamma` |
| Network Architecture | `utils/networks.py` | Hidden layers, activation functions |
| Training Parameters | Training scripts | `n_games`, `opt_steps` |

### Environment Configuration

The system uses the `PandaReach-v3` environment with the following characteristics:
- 7 DOF robot arm
- Continuous action space
- Goal-conditioned rewards
- Sparse reward structure (addressed by HER)

Sources: [README.md:43-44]()

## File Structure Overview

```mermaid
graph TD
    A["`**Repository Root**`"] --> B["`**training/**
    Training entry points`"]
    
    A --> C["`**agents/**
    RL algorithm implementations`"]
    
    A --> D["`**utils/**
    Supporting utilities`"]
    
    A --> E["`**replay_memory/**
    Experience storage`"]
    
    A --> F["`**main.py**
    Demo/evaluation script`"]
    
    B --> G["`**ddpg_her.py**
    DDPG training script`"]
    
    B --> H["`**td3_her_training.py**
    TD3 training script`"]
    
    C --> I["`**ddpg.py**
    DDPGAgent class`"]
    
    C --> J["`**td3.py**
    TD3Agent class`"]
    
    D --> K["`**networks.py**
    Neural network architectures`"]
    
    D --> L["`**HER.py**
    Hindsight Experience Replay`"]
```

Sources: [README.md:39-44](), [training/ddpg_her.py:1-6](), [training/td3_her_training.py:1-6](), [main.py:1-6]()

## Next Steps

After completing the quick start process:

1. **Analyze Results**: Monitor training progress through episode scores and average performance metrics
2. **Tune Parameters**: Modify hyperparameters in agent classes for improved performance
3. **Customize Networks**: Adjust neural network architectures in `utils/networks.py`
4. **Advanced Training**: Explore detailed training configurations in [Training](#6)
5. **Algorithm Comparison**: Compare DDPG and TD3 performance characteristics

For detailed implementation information, see [RL Agents](#4). For comprehensive training guides, see [DDPG Training](#6.1) and [TD3 Training](#6.2).

Sources: [README.md:1-71](), [training/ddpg_her.py:8-73](), [training/td3_her_training.py:7-72](), [main.py:1-46]()

---

