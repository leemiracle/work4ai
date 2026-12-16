<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-MARL/DexterousHands · page 5 RL Algorithms · fetched 2026-12-07 -->

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [assets/image_folder/quick_demo3.gif](assets/image_folder/quick_demo3.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This page provides an overview of the reinforcement learning algorithms supported in the Bi-DexHands framework. It covers single-agent RL, multi-agent RL, multi-task RL, and meta-learning algorithms that can be used to train dexterous manipulation policies for bimanual tasks.

For information about the task environments these algorithms can be applied to, see [Task Environments](#4). For details on how to customize and extend the framework, see [Customization and Extension](#6).

## Algorithm Overview

Bi-DexHands supports a comprehensive set of reinforcement learning algorithms across different categories, enabling research on complex dexterous manipulation tasks. The framework is designed to efficiently leverage GPU acceleration through Isaac Gym, allowing for high-throughput training with thousands of parallel environments.

```mermaid
flowchart TD
    subgraph "Algorithm Categories"
        SARL["Single-Agent RL"]
        MARL["Multi-Agent RL"]
        MTRL["Multi-Task RL"]
        MetaRL["Meta RL"]
        OfflineRL["Offline RL"]
        RLGames["RL Games Integration"]
    end

    subgraph "Single-Agent Algorithms"
        PPO["PPO
        Proximal Policy Optimization"]
        TRPO["TRPO
        Trust Region Policy Optimization"]
        TD3["TD3
        Twin Delayed DDPG"]
        SAC["SAC
        Soft Actor-Critic"]
        DDPG["DDPG
        Deep Deterministic Policy Gradient"]
    end

    subgraph "Multi-Agent Algorithms"
        HAPPO["HAPPO
        Heterogeneous-Agent PPO"]
        HATRPO["HATRPO
        Heterogeneous-Agent TRPO"]
        MAPPO["MAPPO
        Multi-Agent PPO"]
        IPPO["IPPO
        Independent PPO"]
        MADDPG["MADDPG
        Multi-Agent DDPG"]
    end

    subgraph "Multi-Task Algorithms"
        MTPPO["MTPPO
        Multi-Task PPO"]
        MTTRPO["MTTRPO
        Multi-Task TRPO"]
        MTSAC["MTSAC
        Multi-Task SAC"]
    end

    subgraph "Meta-Learning Algorithms"
        ProMP["ProMP
        Proximal Meta-Policy Search"]
    end

    SARL --> PPO
    SARL --> TRPO
    SARL --> TD3
    SARL --> SAC
    SARL --> DDPG
    
    MARL --> HAPPO
    MARL --> HATRPO
    MARL --> MAPPO
    MARL --> IPPO
    MARL --> MADDPG
    
    MTRL --> MTPPO
    MTRL --> MTTRPO
    MTRL --> MTSAC
    
    MetaRL --> ProMP
    
    style SARL fill:#f9f9f9
    style MARL fill:#f9f9f9
    style MTRL fill:#f9f9f9
    style MetaRL fill:#f9f9f9
    style OfflineRL fill:#f9f9f9
    style RLGames fill:#f9f9f9
```

Sources: [README.md:146-179](). [README.md:170-179]().

## Algorithm Selection and Training

The framework provides a unified interface for selecting and training with different algorithms through command-line arguments. The main entry point is the `train.py` script, which routes to the appropriate algorithm implementation based on the specified algorithm type.

```mermaid
flowchart TD
    CLI["Command Line Interface
    --task --algo"]
    
    subgraph "Algorithm Selection"
        Router{"Algorithm Type?"}
        ProcessSARL["process_sarl()
        Single-Agent RL"]
        ProcessMARL["process_marl()
        Multi-Agent RL"]
        ProcessMTRL["process_mtrl()
        Multi-Task RL"]
        ProcessMeta["process_metarl()
        Meta RL"]
        ProcessOffline["process_offrl()
        Offline RL"]
        RLGamesRoute["train_rlgames.py
        RL Games Integration"]
    end
    
    subgraph "Training Loop"
        EnvSetup["Environment Setup
        parse_task.py"]
        DataCollection["Experience Collection"]
        PolicyUpdate["Policy Updates"]
        ModelSave["Model Checkpointing"]
    end
    
    CLI --> Router
    
    Router -->|SARL| ProcessSARL
    Router -->|MARL| ProcessMARL
    Router -->|MTRL| ProcessMTRL
    Router -->|Meta| ProcessMeta
    Router -->|Offline| ProcessOffline
    Router -->|rl_games| RLGamesRoute
    
    ProcessSARL --> EnvSetup
    ProcessMARL --> EnvSetup
    ProcessMTRL --> EnvSetup
    ProcessMeta --> EnvSetup
    ProcessOffline --> EnvSetup
    RLGamesRoute --> EnvSetup
    
    EnvSetup --> DataCollection
    DataCollection --> PolicyUpdate
    PolicyUpdate --> ModelSave
    ModelSave --> DataCollection
```

Sources: [README.md:128-145](). [bidexhands/train_rlgames.py:32-72]().

### Training Examples

To train a policy using a specific algorithm, you can use the command-line interface. For example, to train a policy for the ShadowHandOver task using PPO:

```bash
python train.py --task=ShadowHandOver --algo=ppo
```

For multi-agent algorithms like HAPPO:

```bash
python train.py --task=ShadowHandOver --algo=happo
```

For multi-task or meta-learning algorithms:

```bash
python train.py --task=ShadowHandMetaMT4 --algo=mtppo
```

Sources: [README.md:132-168]().

## Single-Agent RL Algorithms

Single-agent reinforcement learning algorithms treat the entire control problem as a single policy controlling all degrees of freedom. In the context of dexterous hands, this means one policy controls all joints of both hands.

### PPO (Proximal Policy Optimization)

PPO is a policy gradient method that uses a clipped surrogate objective to ensure stable policy updates. It alternates between collecting experience and optimizing the policy using the collected data.

Key features:
- Clipped surrogate objective to prevent too large policy updates
- Value function loss for critic training
- Entropy bonus for exploration
- Multiple epochs of optimization on the same data batch

### TRPO (Trust Region Policy Optimization)

TRPO is a policy optimization algorithm that uses a constraint on the KL divergence between the old and new policies to ensure stable updates. It typically requires more computation per update than PPO but can be more sample-efficient.

Key features:
- KL-constrained policy updates
- Natural gradient descent for policy optimization
- Line search to ensure improvement of the surrogate objective

### SAC (Soft Actor-Critic)

SAC is an off-policy actor-critic algorithm that incorporates entropy maximization to encourage exploration. It learns a stochastic policy and uses two Q-functions to mitigate overestimation bias.

Key features:
- Maximum entropy reinforcement learning
- Twin Q-functions to reduce overestimation bias
- Automatic entropy tuning
- Experience replay buffer

### TD3 (Twin Delayed DDPG)

TD3 is an off-policy algorithm that addresses function approximation errors in DDPG by using twin critics, delayed policy updates, and target policy smoothing.

Key features:
- Twin critics to reduce overestimation bias
- Delayed policy updates
- Target policy smoothing
- Experience replay buffer

### DDPG (Deep Deterministic Policy Gradient)

DDPG is an off-policy actor-critic algorithm that learns deterministic policies in continuous action spaces. It uses experience replay and target networks to stabilize learning.

Key features:
- Deterministic policy gradient
- Experience replay buffer
- Target networks with soft updates
- Exploration noise added to actions

Sources: [README.md:146-152]().

## Multi-Agent RL Algorithms

Multi-agent reinforcement learning algorithms treat each hand (or even individual fingers) as separate agents that need to coordinate to solve the task. This approach can be particularly effective for bimanual manipulation tasks that require coordination between hands.

### HAPPO (Heterogeneous-Agent Proximal Policy Optimization)

HAPPO extends PPO to the multi-agent setting with heterogeneous agents. It uses a centralized value function and decentralized policies, with a sequential policy update scheme that ensures monotonic improvement.

Key features:
- Sequential policy updates for heterogeneous agents
- Centralized value function
- Decentralized policies
- Monotonic improvement guarantee

### HATRPO (Heterogeneous-Agent Trust Region Policy Optimization)

HATRPO applies the trust region constraint of TRPO to multi-agent settings with heterogeneous agents. Like HAPPO, it uses a sequential update scheme to ensure monotonic improvement.

Key features:
- Trust region constraints for stable updates
- Sequential policy updates for heterogeneous agents
- Centralized value function
- Decentralized policies

### MAPPO (Multi-Agent Proximal Policy Optimization)

MAPPO is a multi-agent extension of PPO that uses centralized training with decentralized execution. Each agent has its own policy, but the value function can use global information during training.

Key features:
- Centralized value function
- Decentralized policies
- Parallel policy updates
- Shared experience collection

### IPPO (Independent Proximal Policy Optimization)

IPPO applies PPO independently to each agent, without explicit coordination mechanisms. Each agent treats other agents as part of the environment.

Key features:
- Fully decentralized training
- Independent value functions and policies
- No explicit coordination mechanism
- Simple implementation

### MADDPG (Multi-Agent Deep Deterministic Policy Gradient)

MADDPG extends DDPG to multi-agent settings by using centralized training with decentralized execution. Each agent has its own policy and critic, but the critic can use global information during training.

Key features:
- Centralized critics with full observation
- Decentralized policies
- Experience replay buffer
- Target networks with soft updates

Sources: [README.md:154-160]().

## Multi-Task RL Algorithms

Multi-task reinforcement learning algorithms learn a single policy that can perform multiple related tasks. In Bi-DexHands, this can involve manipulating different objects or performing different manipulation skills.

### MTPPO (Multi-Task Proximal Policy Optimization)

MTPPO extends PPO to the multi-task setting by sharing parameters across tasks while maintaining task-specific value functions.

Key features:
- Shared policy network across tasks
- Task-specific value functions
- Task identifiers as part of the observation
- Balanced sampling across tasks

### MTTRPO (Multi-Task Trust Region Policy Optimization)

MTTRPO applies TRPO to multi-task learning, using trust region constraints to ensure stable updates across all tasks.

Key features:
- Trust region constraints for stable updates
- Shared policy network across tasks
- Task-specific value functions
- KL divergence constraints per task

### MTSAC (Multi-Task Soft Actor-Critic)

MTSAC extends SAC to multi-task learning, using entropy maximization to encourage exploration across all tasks.

Key features:
- Maximum entropy reinforcement learning
- Shared policy and Q-functions across tasks
- Task identifiers as part of the observation
- Automatic entropy tuning per task

Sources: [README.md:170-174]().

## Meta-Learning Algorithms

Meta-learning algorithms aim to learn policies that can quickly adapt to new tasks with minimal additional training. In Bi-DexHands, this can involve adapting to new objects or manipulation scenarios.

### ProMP (Proximal Meta-Policy Search)

ProMP is a meta-learning algorithm that extends PPO to the meta-learning setting. It learns a meta-policy that can quickly adapt to new tasks through gradient-based adaptation.

Key features:
- Meta-policy for initialization
- Fast adaptation through gradient steps
- Trust region constraints for stable meta-updates
- Task distribution sampling

Sources: [README.md:176-178]().

## RL Games Integration

Bi-DexHands also supports integration with the RL Games library, which provides additional reinforcement learning implementations. This integration is accessed through the `train_rlgames.py` script.

```mermaid
flowchart TD
    CLI["Command Line Interface
    --task --algo"]
    
    subgraph "RL Games Integration"
        Config["Load Configuration
        cfg/{algo}/ppo_continuous.yaml"]
        EnvSetup["Environment Setup
        parse_task.py"]
        RLGRunner["RL Games Runner
        Runner class"]
        Training["Training Loop
        rl_games implementation"]
    end
    
    CLI --> Config
    Config --> EnvSetup
    EnvSetup --> RLGRunner
    RLGRunner --> Training
```

Currently supported algorithms through RL Games:
- PPO (Proximal Policy Optimization)
- PPO with LSTM (for memory-based policies)

Example usage:

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo
```

Sources: [README.md:481-497](). [bidexhands/train_rlgames.py:32-72]().

## Gym-Like API and Algorithm Implementation

Bi-DexHands provides a Gym-like API for interacting with the environments, which is used by all the reinforcement learning algorithms. The `MultiVecTaskPython` class serves as the interface between the algorithms and the Isaac Gym environments.

```mermaid
flowchart TD
    subgraph "Environment Interface"
        MultiVecTask["MultiVecTask
        Base class"]
        MultiVecTaskPython["MultiVecTaskPython
        Gym-like wrapper"]
        EnvState["get_state()
        Environment state"]
        Step["step(actions)
        Execute actions"]
        Reset["reset()
        Reset environment"]
    end
    
    subgraph "Algorithm Implementation"
        Trainer["Algorithm Trainer
        e.g., HAPPO_Trainer"]
        Policy["Policy Network
        e.g., HAPPO_Policy"]
        Buffer["Experience Buffer
        Store transitions"]
        Compute["compute()
        Calculate returns"]
        Train["train()
        Update networks"]
    end
    
    MultiVecTask --> MultiVecTaskPython
    MultiVecTaskPython --> EnvState
    MultiVecTaskPython --> Step
    MultiVecTaskPython --> Reset
    
    Step --> Buffer
    Buffer --> Compute
    Compute --> Train
    Train --> Policy
    Policy --> Step
```

The algorithm implementations follow a common structure:
1. Initialize the environment and policy networks
2. Collect experience by interacting with the environment
3. Store transitions in a buffer
4. Compute returns and advantages
5. Update the policy and value networks
6. Repeat steps 2-5 until convergence

Sources: [README.md:182-233](). [README.md:234-283]().

## Testing and Evaluation

After training, models can be evaluated using the `--test` flag along with the `--model_dir` argument to specify the path to the trained model.

For single-agent RL:

```bash
python train.py --task=ShadowHandOver --algo=ppo --model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt --test
```

For multi-agent RL:

```bash
python train.py --task=ShadowHandOver --algo=happo --model_dir=logs/shadow_hand_over/happo/models_seed0 --test
```

Sources: [README.md:285-301]().

## Performance Benchmarks

The framework provides benchmark results for various algorithms on different tasks. These benchmarks can be used to compare the performance of different algorithms and to validate new implementations.

| Algorithm | Training Throughput | Sample Efficiency | Success Rate |
|-----------|---------------------|-------------------|--------------|
| PPO       | High (40,000+ FPS)  | Medium            | Task-dependent |
| HAPPO     | High                | High              | Task-dependent |
| MAPPO     | High                | Medium            | Task-dependent |
| SAC       | Medium              | High              | Task-dependent |

The actual performance metrics vary by task and can be found in the benchmark results provided with the framework.

Sources: [README.md:333-439]().

## Python API Usage

Bi-DexHands can also be used programmatically through its Python API:

```python
import bidexhands as bi
import torch

env_name = 'ShadowHandOver'
algo = "ppo"
env = bi.make(env_name, algo)

obs = env.reset()
terminated = False

while not terminated:
    act = torch.tensor(env.action_space.sample()).repeat((env.num_envs, 1))
    obs, reward, done, info = env.step(act)
```

This API allows for integration with custom training loops and research code.

Sources: [README.md:315-331]().

## Conclusion

Bi-DexHands provides a comprehensive suite of reinforcement learning algorithms for dexterous manipulation tasks. The framework supports single-agent RL, multi-agent RL, multi-task RL, and meta-learning approaches, enabling research on complex bimanual manipulation tasks. The high-performance implementation leveraging Isaac Gym allows for efficient training with thousands of parallel environments.

For more detailed information on specific algorithm implementations, refer to the corresponding algorithm pages: [Single-Agent RL](#5.1), [Multi-Agent RL](#5.2), and [Multi-Task and Meta RL](#5.3).

---

