<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · extra page Other Model-Free Algorithms · fetched 2026-11-13 -->

# Other Model-Free Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_example/run_bc.py](run_example/run_bc.py)
- [run_example/run_mcq.py](run_example/run_mcq.py)
- [run_example/run_td3bc.py](run_example/run_td3bc.py)

</details>



This page documents the remaining model-free algorithms in OfflineRL-Kit that are not covered in the dedicated sections for CQL, IQL, and EDAC. These algorithms include TD3BC (TD3 + Behavior Cloning), Behavioral Cloning (BC), and MCQ (Model-Consistent Q-Learning). For information about the core model-free algorithms CQL, IQL, and EDAC, see sections [4.1.1](#4.1.1), [4.1.2](#4.1.2), and [4.1.3](#4.1.3) respectively.

## Overview

The three algorithms covered in this section represent different approaches to offline reinforcement learning:

- **Behavioral Cloning (BC)**: A purely supervised learning approach that directly imitates the behavior policy
- **TD3BC**: Combines the TD3 actor-critic algorithm with a behavior cloning penalty term
- **MCQ**: Uses model-consistent value functions with behavior policy constraints

All three algorithms are implemented as policy classes that inherit from the base policy interface and can be trained using the `MFPolicyTrainer`.

## Algorithm Comparison

| Algorithm | Policy Type | Critics | Behavior Modeling | Key Innovation |
|-----------|-------------|---------|-------------------|----------------|
| BC | Deterministic | None | Direct imitation | Supervised learning |
| TD3BC | Deterministic | Dual Q-networks | BC penalty | Combines RL + imitation |
| MCQ | Stochastic | Dual Q-networks | VAE behavior policy | Model-consistent values |

## Behavioral Cloning (BC)

Behavioral Cloning is the simplest offline RL algorithm, treating the problem as supervised learning where the policy directly learns to imitate the actions in the dataset.

### Implementation

The `BCPolicy` class [offlinerlkit/policy/model_free/bc.py]() implements behavioral cloning using only an actor network. The policy minimizes the mean squared error between predicted and dataset actions:

```python
# Key components from run_example/run_bc.py
actor = Actor(actor_backbone, args.action_dim, max_action=args.max_action, device=args.device)
policy = BCPolicy(actor, actor_optim)
```

### Architecture

BC Policy Architecture:
```mermaid
graph TB
    subgraph "BCPolicy Components"
        OBS["Observation Input"]
        ACTOR["Actor Network<br/>(MLP backbone)"]
        ACTION["Action Output<br/>(deterministic)"]
        LOSS["MSE Loss<br/>vs dataset actions"]
    end
    
    OBS --> ACTOR
    ACTOR --> ACTION
    ACTION --> LOSS
    
    subgraph "Training Process"
        DATASET["Dataset Actions"]
        OPTIM["Adam Optimizer"]
    end
    
    DATASET --> LOSS
    LOSS --> OPTIM
    OPTIM --> ACTOR
```

Sources: [run_example/run_bc.py:62-68]()

### Usage Characteristics

- **Simplicity**: No value functions or complex RL objectives
- **Fast Training**: Pure supervised learning with simple MSE loss
- **Limited Performance**: Cannot improve beyond behavior policy quality
- **Hyperparameters**: Only requires actor learning rate and network architecture

## TD3BC (TD3 + Behavior Cloning)

TD3BC enhances the TD3 algorithm with a behavior cloning penalty term to prevent the policy from deviating too far from the behavior policy, addressing the distribution shift problem in offline RL.

### Implementation

The `TD3BCPolicy` class combines TD3's dual critic architecture with a behavior cloning penalty controlled by the `alpha` parameter:

```python
# Key components from run_example/run_td3bc.py
policy = TD3BCPolicy(
    actor, critic1, critic2,
    actor_optim, critic1_optim, critic2_optim,
    tau=args.tau, gamma=args.gamma, max_action=args.max_action,
    exploration_noise=GaussianNoise(sigma=args.exploration_noise),
    policy_noise=args.policy_noise, noise_clip=args.noise_clip,
    update_actor_freq=args.update_actor_freq,
    alpha=args.alpha,  # BC penalty weight (suggested: 2.5)
    scaler=scaler
)
```

### Architecture

TD3BC Policy Architecture:
```mermaid
graph TB
    subgraph "TD3BC Policy Components"
        OBS["Observation Input"]
        ACTOR["Actor Network<br/>(deterministic)"]
        CRITIC1["Critic1 Network<br/>(Q-function)"]
        CRITIC2["Critic2 Network<br/>(Q-function)"]
        
        TARGET_ACTOR["Target Actor"]
        TARGET_CRITIC1["Target Critic1"]
        TARGET_CRITIC2["Target Critic2"]
        
        BC_LOSS["BC Loss<br/>(MSE vs dataset)"]
        Q_LOSS["Critic Loss<br/>(Bellman error)"]
        ACTOR_LOSS["Actor Loss<br/>(Q-value + α*BC)"]
    end
    
    subgraph "Noise Components"
        POLICY_NOISE["Policy Noise<br/>(target smoothing)"]
        EXPLORATION_NOISE["Exploration Noise<br/>(training)"]
    end
    
    OBS --> ACTOR
    OBS --> CRITIC1
    OBS --> CRITIC2
    
    ACTOR --> TARGET_ACTOR
    CRITIC1 --> TARGET_CRITIC1
    CRITIC2 --> TARGET_CRITIC2
    
    TARGET_ACTOR --> POLICY_NOISE
    POLICY_NOISE --> Q_LOSS
    
    ACTOR --> EXPLORATION_NOISE
    EXPLORATION_NOISE --> BC_LOSS
    
    CRITIC1 --> Q_LOSS
    CRITIC2 --> Q_LOSS
    Q_LOSS --> ACTOR_LOSS
    BC_LOSS --> ACTOR_LOSS
```

Sources: [run_example/run_td3bc.py:97-113]()

### Key Hyperparameters

- `alpha`: Behavior cloning penalty weight (suggested: 2.5 for all D4RL tasks)
- `policy_noise`: Target policy smoothing noise (default: 0.2)
- `noise_clip`: Noise clipping range (default: 0.5)
- `update_actor_freq`: Actor update frequency (default: 2)

## MCQ (Model-Consistent Q-Learning)

MCQ addresses the overestimation problem in offline RL by using model-consistent value functions and constraining the policy to stay close to a learned behavior policy.

### Implementation

The `MCQPolicy` class uses a probabilistic actor with `TanhDiagGaussian` distribution and a VAE to model the behavior policy:

```python
# Key components from run_example/run_mcq.py
dist = TanhDiagGaussian(
    latent_dim=getattr(actor_backbone, "output_dim"),
    output_dim=args.action_dim, unbounded=True,
    conditioned_sigma=True, max_mu=args.max_action
)
actor = ActorProb(actor_backbone, dist, args.device)

behavior_policy = VAE(
    input_dim=np.prod(args.obs_shape), output_dim=args.action_dim,
    hidden_dim=750, latent_dim=args.action_dim*2,
    max_action=args.max_action, device=args.device
)

policy = MCQPolicy(
    actor, critic1, critic2, behavior_policy,
    actor_optim, critic1_optim, critic2_optim, behavior_policy_optim,
    tau=args.tau, gamma=args.gamma, alpha=alpha,
    lmbda=args.lmbda,  # model consistency weight
    num_sampled_actions=args.num_sampled_actions
)
```

### Architecture

MCQ Policy Architecture:
```mermaid
graph TB
    subgraph "MCQ Policy Components"
        OBS["Observation Input"]
        
        ACTOR["ActorProb<br/>(stochastic policy)"]
        DIST["TanhDiagGaussian<br/>(action distribution)"]
        
        CRITIC1["Critic1 Network"]
        CRITIC2["Critic2 Network"]
        
        VAE["VAE Behavior Policy<br/>(latent_dim = 2*action_dim)"]
        VAE_ENCODER["VAE Encoder"]
        VAE_DECODER["VAE Decoder"]
        
        ALPHA["Temperature α<br/>(auto-tuned)"]
    end
    
    subgraph "Loss Components"
        ACTOR_LOSS["Actor Loss<br/>(SAC + consistency)"]
        CRITIC_LOSS["Critic Loss<br/>(model-consistent)"]
        VAE_LOSS["VAE Loss<br/>(reconstruction + KL)"]
        ALPHA_LOSS["Alpha Loss<br/>(entropy target)"]
    end
    
    subgraph "Sampling Process"
        SAMPLE_ACTIONS["Sample Actions<br/>(num_sampled_actions)"]
        CONSISTENCY["Model Consistency<br/>(λ parameter)"]
    end
    
    OBS --> ACTOR
    OBS --> VAE
    ACTOR --> DIST
    DIST --> SAMPLE_ACTIONS
    
    VAE --> VAE_ENCODER
    VAE_ENCODER --> VAE_DECODER
    VAE_DECODER --> VAE_LOSS
    
    OBS --> CRITIC1
    OBS --> CRITIC2
    SAMPLE_ACTIONS --> CRITIC1
    SAMPLE_ACTIONS --> CRITIC2
    
    CRITIC1 --> CONSISTENCY
    CRITIC2 --> CONSISTENCY
    CONSISTENCY --> CRITIC_LOSS
    
    ALPHA --> ACTOR_LOSS
    CRITIC_LOSS --> ACTOR_LOSS
```

Sources: [run_example/run_mcq.py:94-119]()

### Key Hyperparameters

- `lmbda`: Model consistency weight (default: 0.9)
- `num_sampled_actions`: Number of actions sampled for consistency (default: 10)
- `behavior_policy_lr`: VAE learning rate (default: 1e-3)
- `auto_alpha`: Automatic entropy coefficient tuning

## Training Flow Comparison

Training Flow for All Three Algorithms:
```mermaid
graph TB
    subgraph "Common Training Setup"
        ENV["gym.make(task)"]
        DATASET["D4RL Dataset<br/>(qlearning_dataset)"]
        BUFFER["ReplayBuffer<br/>(load_dataset)"]
        TRAINER["MFPolicyTrainer"]
    end
    
    subgraph "BC Training"
        BC_ACTOR["Actor Network"]
        BC_POLICY["BCPolicy"]
        BC_LOSS["MSE Loss"]
    end
    
    subgraph "TD3BC Training"
        TD3BC_ACTOR["Actor + 2 Critics"]
        TD3BC_POLICY["TD3BCPolicy"]
        TD3BC_LOSS["Q-Loss + α*BC-Loss"]
        TD3BC_NOISE["GaussianNoise"]
    end
    
    subgraph "MCQ Training"
        MCQ_ACTOR["ActorProb + 2 Critics + VAE"]
        MCQ_POLICY["MCQPolicy"]
        MCQ_LOSS["SAC + Consistency Loss"]
        MCQ_SAMPLE["Action Sampling"]
    end
    
    ENV --> DATASET
    DATASET --> BUFFER
    
    BUFFER --> BC_POLICY
    BUFFER --> TD3BC_POLICY
    BUFFER --> MCQ_POLICY
    
    BC_ACTOR --> BC_POLICY
    BC_POLICY --> BC_LOSS
    
    TD3BC_ACTOR --> TD3BC_POLICY
    TD3BC_NOISE --> TD3BC_POLICY
    TD3BC_POLICY --> TD3BC_LOSS
    
    MCQ_ACTOR --> MCQ_POLICY
    MCQ_SAMPLE --> MCQ_POLICY
    MCQ_POLICY --> MCQ_LOSS
    
    BC_POLICY --> TRAINER
    TD3BC_POLICY --> TRAINER
    MCQ_POLICY --> TRAINER
```

Sources: [run_example/run_bc.py:35-94](), [run_example/run_td3bc.py:51-139](), [run_example/run_mcq.py:46-156]()

## Usage Examples

All three algorithms follow the standard OfflineRL-Kit training pattern:

1. **Environment and Dataset Setup**: Use D4RL datasets with gym environments
2. **Model Creation**: Initialize networks with MLP backbones
3. **Policy Instantiation**: Create algorithm-specific policy objects
4. **Training**: Use `MFPolicyTrainer` for orchestrated training

### Common Usage Pattern

```python
# Standard setup (common to all three)
env = gym.make(task)
dataset = qlearning_dataset(env)
buffer = ReplayBuffer(...)
buffer.load_dataset(dataset)

# Algorithm-specific policy creation
policy = AlgorithmPolicy(...)  # BC, TD3BC, or MCQ

# Training
trainer = MFPolicyTrainer(policy=policy, eval_env=env, buffer=buffer, ...)
trainer.train()
```

### Algorithm Selection Guidelines

- **Use BC** for quick baselines and when dataset quality is high
- **Use TD3BC** when you need better performance than BC but want deterministic policies  
- **Use MCQ** when you need stochastic policies and want to handle distribution shift carefully

Sources: [run_example/run_bc.py](), [run_example/run_td3bc.py](), [run_example/run_mcq.py]()

---

