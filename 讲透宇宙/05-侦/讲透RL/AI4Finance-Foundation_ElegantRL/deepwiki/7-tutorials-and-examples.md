<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/ElegantRL · page 7 Tutorials and Examples · fetched 2026-11-13 -->

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/helloworld/intro.rst](docs/source/helloworld/intro.rst)
- [examples/tutorial_Hopper-v3.py](examples/tutorial_Hopper-v3.py)
- [examples/tutorial_LunarLanderContinous-v2.py](examples/tutorial_LunarLanderContinous-v2.py)
- [tutorial_BipedalWalker_v3.ipynb](tutorial_BipedalWalker_v3.ipynb)
- [tutorial_LunarLanderContinuous_v2.ipynb](tutorial_LunarLanderContinuous_v2.ipynb)
- [tutorial_helloworld_DQN_DDPG_PPO.ipynb](tutorial_helloworld_DQN_DDPG_PPO.ipynb)

</details>



## Introduction

This page provides a guide to the tutorials and examples included with ElegantRL, designed to help users quickly understand the library and implement reinforcement learning algorithms. These materials demonstrate how to use ElegantRL's components for training RL agents across various environments, from simple classic control problems to more complex locomotion tasks.

For information about specific algorithms implemented in ElegantRL, see [Algorithms](#3). For details on the training system architecture, see [Training System](#4).

## Overview of Available Materials

ElegantRL provides several types of learning resources:

1. **ElegantRL-HelloWorld** - A simplified version of the codebase designed for beginners
2. **Jupyter Notebooks** - Interactive tutorials for various environments and algorithms
3. **Python Script Examples** - Standalone scripts demonstrating agent training
4. **Documentation** - Explanatory text and code comments

```mermaid
flowchart LR
    subgraph "Learning Resources"
        direction TB
        HelloWorld["ElegantRL-HelloWorld"]
        Notebooks["Tutorial Notebooks"]
        Scripts["Example Scripts"]
    end

    subgraph "Environments"
        direction TB
        Classic["Classic Control\n- CartPole\n- Pendulum"]
        Locomotion["Locomotion Tasks\n- BipedalWalker\n- LunarLander\n- Hopper"]
    end
    
    subgraph "Algorithms"
        direction TB
        ValueBased["Value-Based\n- DQN"]
        PolicyGradient["Policy Gradient\n- PPO"]
        ActorCritic["Actor-Critic\n- DDPG\n- SAC"]
    end

    HelloWorld --> Classic
    HelloWorld --> ValueBased
    HelloWorld --> PolicyGradient
    HelloWorld --> ActorCritic
    
    Notebooks --> Locomotion
    Notebooks --> ActorCritic
    Notebooks --> PolicyGradient
    
    Scripts --> Locomotion
    Scripts --> ActorCritic
```

Sources: [docs/source/helloworld/intro.rst:1-113](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:17-31]().

## ElegantRL-HelloWorld

The HelloWorld tutorial is a simplified version of ElegantRL designed for beginners. It retains the same architecture as the full library but with fewer dependencies and simpler implementations.

### Structure and Concept

The HelloWorld tutorial follows the "Net-Agent-Env-Run" structure that is central to ElegantRL's design:

```mermaid
flowchart TB
    subgraph "ElegantRL-HelloWorld Files"
        direction TB
        net["net.py\n(Neural Networks)"] 
        agent["agent.py\n(RL Algorithms)"]
        env["erl_env.py\n(Environment Wrappers)"]
        run["run.py\n(Training Process)"]
        demo["demo.py\n(Example Tasks)"]
    end
    
    net --> agent
    agent --> run
    env --> run
    run --> demo
    
    subgraph "Agent Training Loop"
        direction TB
        initialize["Initialize\n- Environment\n- Agent\n- Buffer\n- Evaluator"]
        explore["Agent explores\nenvironment"]
        store["Store transitions\nin buffer"]
        update["Update agent\nnetworks"]
        evaluate["Evaluate and\nsave model"]
    end
    
    run -.-|"implements"| initialize
    initialize --> explore
    explore --> store
    store --> update
    update --> evaluate
    evaluate -->|"loop until\nconditions met"| explore
```

Sources: [docs/source/helloworld/intro.rst:10-27](). [docs/source/helloworld/intro.rst:47-76]().

### Key Components

1. **net.py** - Contains neural network architectures:
   - Q-Networks for value-based methods
   - Actor networks for policy-based methods
   - Critic networks for value estimation

2. **agent.py** - Implements RL algorithms:
   - DQN for discrete action spaces
   - SAC and PPO for continuous action spaces
   - ReplayBuffer for storing experiences

3. **erl_env.py** - Provides environment wrappers for OpenAI Gym environments

4. **run.py** - Contains the training loop and evaluation functions

5. **demo.py** - Demonstrates usage with different combinations:
   - Discrete action + off-policy algorithm
   - Discrete action + on-policy algorithm
   - Continuous action + off-policy algorithm
   - Continuous action + on-policy algorithm

Sources: [docs/source/helloworld/intro.rst:20-76](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:87-105]().

### Running the HelloWorld Examples

The HelloWorld tutorial recommends following a specific learning path:
1. Start with DQN (discrete action space)
2. Progress to DDPG (continuous action space)
3. Advance to PPO (state-of-the-art on-policy algorithm)

The tutorial includes examples for environments like:
- CartPole (discrete)
- LunarLander (discrete)
- Pendulum (continuous)
- BipedalWalker (continuous)

```mermaid
graph TD
    subgraph "Learning Path"
        direction LR
        DQN["DQN\n(Value-Based)"] --> DDPG["DDPG\n(Off-Policy Actor-Critic)"] --> PPO["PPO\n(On-Policy Actor-Critic)"]
    end
    
    subgraph "Environment Complexity"
        direction TB
        CartPole["CartPole\n(Discrete, Simple)"]
        Pendulum["Pendulum\n(Continuous, Simple)"]
        LunarLander["LunarLander\n(Complex)"]
        BipedalWalker["BipedalWalker\n(Complex)"]
    end
    
    DQN --> CartPole
    DQN --> LunarLander
    DDPG --> Pendulum
    PPO --> BipedalWalker
    
    subgraph "Agent Configuration"
        direction TB
        ConfigArgs["Arguments Class\n- agent_class\n- env_func\n- env_args"]
        RewardShaping["Reward Shaping\n- reward_scale\n- gamma"]
        NetworkConfig["Network Configuration\n- net_dim\n- batch_size"]
        TrainingParams["Training Parameters\n- target_step\n- break_step"]
    end
    
    ConfigArgs --> RewardShaping
    ConfigArgs --> NetworkConfig
    ConfigArgs --> TrainingParams
```

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:22-30](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:169-173](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:327-336]().

## Environment Examples

ElegantRL provides examples for a variety of environments, with dedicated tutorials for popular benchmark tasks.

### Classic Control

The classic control environments are simpler and ideal for beginners:

1. **CartPole-v0/v1**
   - Discrete action space
   - Balancing task 
   - Used with DQN in HelloWorld

2. **Pendulum-v0/v1**
   - Continuous action space
   - Control task
   - Used with DDPG in HelloWorld

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:169-185](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:532-535]().

### Locomotion Tasks

More complex environments for testing advanced algorithms:

1. **LunarLander (Continuous and Discrete versions)**
   - Landing task with physics
   - 8-dimensional state space, 2-dimensional (continuous) or 4 options (discrete) action space
   - Works well with SAC (continuous) or DQN (discrete)

2. **BipedalWalker-v3**
   - Bipedal locomotion task
   - 24-dimensional state space, 4-dimensional action space
   - Works well with PPO or SAC

3. **Hopper-v3**
   - MuJoCo-based hopping robot
   - Higher dimensional control task
   - Works well with PPO

Sources: [tutorial_LunarLanderContinuous_v2.ipynb:32-34](). [tutorial_BipedalWalker_v3.ipynb:32-34](). [examples/tutorial_Hopper-v3.py:6-8]().

### Environment Configuration

When setting up an environment for training, you need to specify:

1. The environment creation function (`env_func`, typically `gym.make`)
2. Environment arguments (`env_args`) containing:
   - Environment name
   - State dimension
   - Action dimension
   - Whether actions are discrete
   - Maximum steps per episode
   - Target return (for evaluation)

```python
# Example of environment configuration
env_func = gym.make
env_args = {
    "env_num": 1,  # Number of parallel environments
    "env_name": "LunarLanderContinuous-v2",
    "max_step": 1000,
    "state_dim": 8,
    "action_dim": 2,
    "if_discrete": False,
    "target_return": 200
}
```

The `get_gym_env_args` utility function can automatically extract these parameters from a gym environment:

```python
from elegantrl.train.config import get_gym_env_args
import gym

env = gym.make("BipedalWalker-v3")
env_args = get_gym_env_args(env, if_print=True)
```

Sources: [examples/tutorial_LunarLanderContinous-v2.py:10-20](). [tutorial_BipedalWalker_v3.ipynb:129-130]().

## Algorithm Examples

ElegantRL provides examples for various RL algorithms across different policy types.

### Value-Based Methods

1. **DQN (Deep Q-Network)**
   - For discrete action spaces
   - Uses Q-networks to learn state-action values
   - Examples for CartPole and LunarLander (discrete)

```python
# Example DQN setup
from elegantrl.agents import AgentDQN
agent_class = AgentDQN
```

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:189-191]().

### Actor-Critic Methods

1. **DDPG (Deep Deterministic Policy Gradient)**
   - For continuous action spaces
   - Deterministic policy with off-policy learning
   - Examples for Pendulum

```python
# Example DDPG setup
from elegantrl.agents import AgentDDPG
agent_class = AgentDDPG
```

2. **SAC (Soft Actor-Critic) and ModSAC**
   - For continuous action spaces
   - Stochastic policy with entropy regularization
   - Examples for LunarLander (continuous)

```python
# Example ModSAC setup
from elegantrl.agents import AgentModSAC
agent_class = AgentModSAC
```

Sources: [tutorial_helloworld_DQN_DDPG_PPO.ipynb:546-547](). [tutorial_LunarLanderContinuous_v2.ipynb:122-124]().

### Policy Gradient Methods

1. **PPO (Proximal Policy Optimization)**
   - On-policy learning with clipped objective
   - Examples for BipedalWalker and Hopper

```python
# Example PPO setup
from elegantrl.agents import AgentPPO
agent_class = AgentPPO
```

Sources: [examples/tutorial_Hopper-v3.py:2-3](). [tutorial_BipedalWalker_v3.ipynb:85-86]().

### Training Configuration

All algorithm examples follow a common pattern for configuration:

```mermaid
flowchart TB
    subgraph "Training Configuration Flow"
        direction TB
        EnvSetup["1. Environment Setup\nSpecify environment parameters"]
        AgentSelect["2. Agent Selection\nChoose RL algorithm"]
        ConfigArgs["3. Training Arguments\nCreate Arguments/Config object"]
        HyperParams["4. Hyperparameters\nSet learning parameters"]
        Train["5. Training\nCall train_agent function"]
        Evaluate["6. Evaluation\nTest trained agent"]
    end
    
    EnvSetup --> AgentSelect
    AgentSelect --> ConfigArgs
    ConfigArgs --> HyperParams
    HyperParams --> Train
    Train --> Evaluate
    
    subgraph "Key Configuration Parameters"
        direction TB
        RewardParams["Reward Parameters\n- reward_scale\n- gamma (discount factor)"]
        NetworkParams["Network Parameters\n- net_dim (network width)\n- num_layer (network depth)"]
        TrainingParams["Training Process\n- target_step\n- batch_size\n- repeat_times\n- buffer_size"]
        EvalParams["Evaluation\n- eval_gap\n- eval_times\n- break_step"]
    end
    
    HyperParams --> RewardParams
    HyperParams --> NetworkParams
    HyperParams --> TrainingParams
    HyperParams --> EvalParams
```

Sources: [examples/tutorial_Hopper-v3.py:11-18](). [tutorial_LunarLanderContinuous_v2.ipynb:223-226](). [tutorial_BipedalWalker_v3.ipynb:186-189]().

## Running Examples

ElegantRL provides examples in two formats:

### Jupyter Notebooks

Interactive tutorials with explanations:
- `tutorial_helloworld_DQN_DDPG_PPO.ipynb`
- `tutorial_LunarLanderContinuous_v2.ipynb`
- `tutorial_BipedalWalker_v3.ipynb`

These notebooks can be run in local Jupyter environments or through Google Colab (links provided in the notebooks).

### Python Scripts

Standalone execution scripts in the `examples/` directory:
- `examples/tutorial_Hopper-v3.py`
- `examples/tutorial_LunarLanderContinous-v2.py`

To run these examples, simply execute:

```bash
python examples/tutorial_Hopper-v3.py
```

The training process output typically shows:
- Total environment steps
- Average rewards (avgR)
- Standard deviation of rewards (stdR)
- Average steps per episode (avgS)
- Objective/loss functions for Critic (objC) and Actor (objA)

Sources: [examples/tutorial_Hopper-v3.py:25-25](). [tutorial_LunarLanderContinuous_v2.ipynb:291-291](). [tutorial_BipedalWalker_v3.ipynb:261-261]().

## Summary of Available Examples

| Environment | Action Space | Recommended Algorithms | Tutorial File |
|-------------|--------------|------------------------|---------------|
| CartPole-v0/v1 | Discrete | DQN | `tutorial_helloworld_DQN_DDPG_PPO.ipynb` |
| LunarLander-v2 | Discrete | DQN | `tutorial_helloworld_DQN_DDPG_PPO.ipynb` |
| Pendulum-v0/v1 | Continuous | DDPG | `tutorial_helloworld_DQN_DDPG_PPO.ipynb` |
| LunarLanderContinuous-v2 | Continuous | ModSAC | `tutorial_LunarLanderContinuous_v2.ipynb` |
| BipedalWalker-v3 | Continuous | PPO | `tutorial_BipedalWalker_v3.ipynb` |
| Hopper-v3 | Continuous | PPO | `examples/tutorial_Hopper-v3.py` |

By working through these tutorials and examples, users can gain practical experience with ElegantRL's implementation of various reinforcement learning algorithms and understand how to apply them to different environments.

Sources: [docs/source/helloworld/intro.rst:103-113](). [tutorial_helloworld_DQN_DDPG_PPO.ipynb:327-336]().

---

