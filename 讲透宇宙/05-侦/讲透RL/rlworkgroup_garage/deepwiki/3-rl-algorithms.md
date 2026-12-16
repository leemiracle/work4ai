<!-- source: DeepWiki mcp.deepwiki.com · repo rlworkgroup/garage · page 3 RL Algorithms · fetched 2026-11-13 -->

# RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.md](docs/index.md)
- [docs/user/algo_bc.md](docs/user/algo_bc.md)
- [docs/user/algo_cem.md](docs/user/algo_cem.md)
- [docs/user/algo_ddpg.md](docs/user/algo_ddpg.md)
- [docs/user/algo_dqn.md](docs/user/algo_dqn.md)
- [docs/user/algo_erwr.md](docs/user/algo_erwr.md)
- [docs/user/algo_maml.md](docs/user/algo_maml.md)
- [docs/user/algo_mtppo.md](docs/user/algo_mtppo.md)
- [docs/user/algo_mttrpo.md](docs/user/algo_mttrpo.md)
- [docs/user/algo_pearl.md](docs/user/algo_pearl.md)
- [docs/user/algo_ppo.md](docs/user/algo_ppo.md)
- [docs/user/algo_rl2.md](docs/user/algo_rl2.md)
- [docs/user/algo_sac.md](docs/user/algo_sac.md)
- [docs/user/algo_td3.md](docs/user/algo_td3.md)
- [docs/user/algo_trpo.md](docs/user/algo_trpo.md)
- [docs/user/algo_vpg.md](docs/user/algo_vpg.md)
- [docs/user/images/dqn_plots.png](docs/user/images/dqn_plots.png)
- [docs/user/images/numpy.png](docs/user/images/numpy.png)
- [docs/user/references.bib](docs/user/references.bib)
- [src/garage/np/algos/cem.py](src/garage/np/algos/cem.py)
- [src/garage/np/algos/cma_es.py](src/garage/np/algos/cma_es.py)
- [src/garage/tf/algos/ddpg.py](src/garage/tf/algos/ddpg.py)
- [src/garage/tf/algos/dqn.py](src/garage/tf/algos/dqn.py)
- [src/garage/tf/algos/npo.py](src/garage/tf/algos/npo.py)
- [src/garage/tf/algos/reps.py](src/garage/tf/algos/reps.py)
- [src/garage/tf/algos/td3.py](src/garage/tf/algos/td3.py)
- [src/garage/tf/algos/te_npo.py](src/garage/tf/algos/te_npo.py)
- [src/garage/torch/__init__.py](src/garage/torch/__init__.py)
- [src/garage/torch/_functions.py](src/garage/torch/_functions.py)
- [src/garage/torch/algos/bc.py](src/garage/torch/algos/bc.py)
- [src/garage/torch/algos/ddpg.py](src/garage/torch/algos/ddpg.py)
- [src/garage/torch/algos/dqn.py](src/garage/torch/algos/dqn.py)
- [src/garage/torch/algos/sac.py](src/garage/torch/algos/sac.py)
- [src/garage/torch/algos/td3.py](src/garage/torch/algos/td3.py)
- [src/garage/torch/modules/cnn_module.py](src/garage/torch/modules/cnn_module.py)
- [src/garage/torch/policies/discrete_qf_argmax_policy.py](src/garage/torch/policies/discrete_qf_argmax_policy.py)
- [src/garage/torch/policies/stochastic_policy.py](src/garage/torch/policies/stochastic_policy.py)
- [tests/garage/torch/algos/test_dqn.py](tests/garage/torch/algos/test_dqn.py)
- [tests/garage/torch/test_functions.py](tests/garage/torch/test_functions.py)

</details>



This page provides an overview of the reinforcement learning algorithms implemented in garage. It covers the hierarchical organization of different algorithm families, their implementations across different frameworks (PyTorch, TensorFlow, and NumPy), and how they relate to one another. For information about the broader architecture and how algorithms integrate with other components, see [Core Architecture](#2).

## RL Algorithm Base Class

All reinforcement learning algorithms in garage inherit from the `RLAlgorithm` abstract base class, which defines the common interface that all algorithm implementations must follow. This allows for a consistent training process regardless of the specific algorithm used.

```mermaid
classDiagram
    class RLAlgorithm {
        <<abstract>>
        +train(trainer): float
        +train_once(itr, episodes): float
    }
    
    RLAlgorithm <|-- OnPolicyAlgorithms
    RLAlgorithm <|-- OffPolicyAlgorithms
    RLAlgorithm <|-- MetaRLAlgorithms
    RLAlgorithm <|-- EvolutionaryAlgorithms
    
    class OnPolicyAlgorithms {
        VPG, TRPO, PPO, NPO, ERWR, TNPG, REPS
    }
    
    class OffPolicyAlgorithms {
        DQN, DDPG, TD3, SAC
    }
    
    class MetaRLAlgorithms {
        MAML, RL2, PEARL
    }
    
    class EvolutionaryAlgorithms {
        CEM, CMAES
    }
```

Sources: [src/garage/np/algos/rl_algorithm.py](), [src/garage/tf/algos/npo.py](), [src/garage/torch/algos/sac.py](), [src/garage/np/algos/cem.py]()

The `RLAlgorithm` base class requires implementations to provide:
- A `train()` method that controls the overall training loop, working with the `Trainer` object
- A `train_once()` method that performs a single training iteration using collected episode data

## Algorithm Taxonomy

Garage implements a wide range of RL algorithms across multiple frameworks. The algorithms can be categorized in several ways:

### By Learning Type

```mermaid
graph TD
    RL["RL Algorithms"] --> OnPolicy["On-Policy Algorithms"]
    RL --> OffPolicy["Off-Policy Algorithms"]
    RL --> Meta["Meta-RL Algorithms"]
    RL --> Evolutionary["Evolutionary Algorithms"]
    
    OnPolicy --> VPG["VPG (REINFORCE)"]
    OnPolicy --> NPO["NPO"]
    OnPolicy --> TRPO["TRPO"]
    OnPolicy --> PPO["PPO"]
    OnPolicy --> ERWR["ERWR"]
    OnPolicy --> TNPG["TNPG"]
    OnPolicy --> REPS["REPS"]
    
    OffPolicy --> DQN["DQN"]
    OffPolicy --> DDPG["DDPG"]
    OffPolicy --> TD3["TD3"]
    OffPolicy --> SAC["SAC"]
    
    Meta --> MAML["MAML"]
    Meta --> RL2["RL2"]
    Meta --> PEARL["PEARL"]
    Meta --> MultiTask["Multi-Task"]
    
    MultiTask --> MTPPO["MT-PPO"]
    MultiTask --> MTTRPO["MT-TRPO"] 
    MultiTask --> MTSAC["MT-SAC"]
    
    Evolutionary --> CEM["CEM"]
    Evolutionary --> CMAES["CMA-ES"]
```

Sources: [docs/index.md](), [src/garage/torch/algos/sac.py](), [src/garage/tf/algos/ddpg.py](), [src/garage/np/algos/cma_es.py](), [src/garage/np/algos/cem.py]()

### By Framework Implementation

```mermaid
graph TD
    ALG["RL Algorithms"] --> PyTorch
    ALG --> TensorFlow
    ALG --> NumPy
    
    PyTorch --> torchVPG["VPG"]
    PyTorch --> torchPPO["PPO"]
    PyTorch --> torchTRPO["TRPO"]
    PyTorch --> torchSAC["SAC"]
    PyTorch --> torchDDPG["DDPG"]
    PyTorch --> torchTD3["TD3"]
    PyTorch --> torchDQN["DQN"]
    PyTorch --> torchBC["BC"]
    PyTorch --> torchPEARL["PEARL"]
    
    TensorFlow --> tfVPG["VPG"]
    TensorFlow --> tfPPO["PPO"] 
    TensorFlow --> tfTRPO["TRPO"]
    TensorFlow --> tfDDPG["DDPG"]
    TensorFlow --> tfTD3["TD3"]
    TensorFlow --> tfDQN["DQN"]
    TensorFlow --> tfRL2["RL2"]
    TensorFlow --> tfREPS["REPS"]
    TensorFlow --> tfNPO["NPO"]
    TensorFlow --> tfTENPO["TE-NPO"]
    
    NumPy --> npCEM["CEM"]
    NumPy --> npCMAES["CMA-ES"]
```

Sources: [docs/user/algo_sac.md](), [docs/user/algo_ppo.md](), [docs/user/algo_trpo.md](), [docs/user/algo_dqn.md](), [docs/user/algo_td3.md](), [docs/user/algo_bc.md]()

## On-Policy Algorithms

On-policy methods learn a policy by directly interacting with the environment and using only the data collected from the current policy. They typically discard older samples after each policy update.

### Policy Gradient Methods

Policy gradient methods directly optimize the policy by updating it in the direction that increases expected return:

```mermaid
flowchart TD
    subgraph "Policy Gradient Methods"
        VPG["VPG (REINFORCE)"]
        NPO["Natural Policy Optimization"]
        TRPO["Trust Region Policy Optimization"]
        PPO["Proximal Policy Optimization"]
    end
    
    VPG --> NPO
    NPO --> TRPO
    NPO --> PPO
    
    VPG["VPG (REINFORCE)"]:::base
    
    classDef base fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [src/garage/tf/algos/npo.py](), [docs/user/algo_ppo.md](), [docs/user/algo_trpo.md](), [docs/user/algo_vpg.md]()

#### VPG (REINFORCE)

Vanilla Policy Gradient (also known as REINFORCE) is the most basic policy gradient algorithm. It updates the policy parameters directly in the direction of the gradient of the expected return.

#### NPO and TRPO

Natural Policy Optimization (NPO) and Trust Region Policy Optimization (TRPO) use a trust region constraint to ensure stable policy updates. TRPO uses the natural gradient and a constraint on the KL divergence between the old and new policies to prevent large policy changes.

#### PPO

Proximal Policy Optimization (PPO) is a simpler alternative to TRPO that also constrains policy updates but uses a clipped objective function. This makes it more computationally efficient while still offering good performance.

### Other On-Policy Methods

```mermaid
flowchart TD
    subgraph "Other On-Policy Methods"
        ERWR["Episodic Reward Weighted Regression"]
        REPS["Relative Entropy Policy Search"]
    end
```

Sources: [src/garage/tf/algos/reps.py](), [docs/user/algo_erwr.md]()

## Off-Policy Algorithms

Off-policy methods can learn from data collected by different policies, typically using a replay buffer to store and reuse past experiences.

```mermaid
flowchart TD
    subgraph "Off-Policy Algorithms"
        subgraph "Q-Learning Based"
            DQN["Deep Q-Network (DQN)"]
        end
        
        subgraph "Actor-Critic Methods"
            DDPG["Deep Deterministic Policy Gradient"]
            TD3["Twin Delayed DDPG"]
            SAC["Soft Actor-Critic"]
        end
    end
    
    DDPG --> TD3
```

Sources: [src/garage/torch/algos/sac.py](), [src/garage/torch/algos/ddpg.py](), [src/garage/tf/algos/td3.py](), [src/garage/torch/algos/dqn.py]()

### Q-Learning Based Methods

#### DQN

Deep Q-Network (DQN) is a value-based method that learns a Q-function network to estimate the value of state-action pairs. DQN uses techniques like experience replay and target networks to stabilize training.

### Actor-Critic Methods

Actor-critic methods maintain both a policy (actor) and a value or Q-function (critic):

#### DDPG and TD3

Deep Deterministic Policy Gradient (DDPG) is an actor-critic algorithm for continuous action spaces that combines ideas from DQN and deterministic policy gradients. TD3 (Twin Delayed DDPG) improves upon DDPG with several modifications:
- Uses two Q-functions to reduce overestimation bias
- Adds noise to target actions
- Updates the policy less frequently than the Q-functions

#### SAC

Soft Actor-Critic (SAC) is an actor-critic algorithm that incorporates entropy regularization to encourage exploration. It learns a policy, a value function, and a Q-function, and often includes automatic tuning of the temperature parameter that controls the entropy regularization.

Example SAC implementation structure:

```python
class SAC(RLAlgorithm):
    def __init__(self,
                 env_spec,
                 policy,  # Actor
                 qf1, qf2,  # Critics
                 replay_buffer,
                 sampler,
                 *,
                 discount=0.99,
                 fixed_alpha=None,  # Temperature parameter
                 target_entropy=None,
                 # other parameters...
                ):
        # Initialize components
        
    def train(self, trainer):
        # Main training loop
        
    def train_once(self, itr=None, paths=None):
        # Single training iteration
        
    def optimize_policy(self, samples_data):
        # Optimize actor and critics
```

Sources: [src/garage/torch/algos/sac.py:19-196](), [src/garage/torch/algos/sac.py:449-505]()

## Meta-RL Algorithms

Meta-RL algorithms aim to learn policies that can quickly adapt to new tasks with minimal additional training.

```mermaid
flowchart TD
    subgraph "Meta-RL Algorithms"
        MAML["Model-Agnostic Meta-Learning"]
        RL2["RL²"]
        PEARL["Probabilistic Embeddings for Actor-Critic RL"]
    end
    
    subgraph "Multi-Task RL"
        MT["Multi-Task Variants"]
        MT --> MTPPO["MT-PPO"]
        MT --> MTTRPO["MT-TRPO"]
        MT --> MTSAC["MT-SAC"]
    end
```

Sources: [docs/user/algo_maml.md](), [docs/user/algo_rl2.md](), [docs/user/algo_pearl.md](), [docs/user/algo_mtppo.md](), [docs/user/algo_mttrpo.md]()

### MAML

Model-Agnostic Meta-Learning (MAML) optimizes for fast adaptation by explicitly training the model to be easily fine-tuned on new tasks.

### RL²

RL² (RL-squared) treats the entire meta-RL problem as a single RL problem where the policy is implemented as a recurrent neural network that has memory of past episodes, allowing it to adapt based on experience.

### PEARL

Probabilistic Embeddings for Actor-Critic RL (PEARL) is an off-policy meta-RL algorithm that learns a latent context variable to encode task information, enabling rapid adaptation to new tasks.

### Multi-Task Variants

Multi-task variants of algorithms (MT-PPO, MT-TRPO, MT-SAC) are designed to simultaneously learn policies for multiple related tasks, sharing knowledge across tasks.

## Evolutionary Algorithms

Evolutionary algorithms approach RL through population-based optimization rather than gradient-based learning.

```mermaid
flowchart TD
    subgraph "Evolutionary Algorithms"
        CEM["Cross-Entropy Method"]
        CMAES["Covariance Matrix Adaptation Evolution Strategy"]
    end
```

Sources: [src/garage/np/algos/cem.py](), [src/garage/np/algos/cma_es.py]()

### CEM

The Cross-Entropy Method (CEM) iteratively optimizes a policy by:
1. Sampling policies from a Gaussian distribution
2. Evaluating the policies on the environment
3. Updating the distribution parameters based on the top-performing policies

### CMA-ES

Covariance Matrix Adaptation Evolution Strategy (CMA-ES) is a more sophisticated evolutionary algorithm that adapts the full covariance matrix of the sampling distribution, enabling more effective exploration in the policy space.

## Framework Implementations

Garage provides implementations of algorithms across three frameworks: PyTorch, TensorFlow, and NumPy, allowing users to choose based on their familiarity and preferences.

### Common Implementation Patterns

Despite the different frameworks, algorithms in garage follow common patterns:

```python
class Algorithm(RLAlgorithm):
    def __init__(self, env_spec, policy, ...):
        # Initialize components and hyperparameters
    
    def train(self, trainer):
        # Overall training loop, often following this pattern:
        for _ in trainer.step_epochs():
            # Collect samples
            episodes = trainer.obtain_episodes(...)
            # Train using the collected data
            self.train_once(trainer.step_itr, episodes)
            # Evaluate policy
            perform_evaluation(...)
            
    def train_once(self, itr, episodes):
        # Process a batch of data and update the policy
        
    def _optimize_policy(self, data):
        # Algorithm-specific optimization logic
```

Sources: [src/garage/torch/algos/sac.py:188-233](), [src/garage/tf/algos/ddpg.py:269-302](), [src/garage/np/algos/cem.py:121-172]()

### PyTorch-Specific Features

PyTorch implementations typically use the following patterns:

```python
# Initialize optimizers
self._optimizer = make_optimizer(optimizer, module=self.policy, lr=policy_lr)

# Update networks
zero_optim_grads(self._optimizer)
loss.backward()
self._optimizer.step()

# Update target networks
soft_update_model(self._target_qf, self._qf, self._tau)
```

Sources: [src/garage/torch/_functions.py:25-43](), [src/garage/torch/_functions.py:284-302]()

### TensorFlow-Specific Features

TensorFlow implementations typically use:

```python
# Build computational graph
self._init_opt()

# Compile functions
f_train_policy = compile_function(inputs=[obs], outputs=[policy_train_op, action_loss])

# Use the compiled functions during training
qf_loss, y_s, qval = self._f_train_qf(ys, inputs, actions)
```

Sources: [src/garage/tf/algos/ddpg.py:133-178]()

### NumPy-Only Implementations

Simpler algorithms like CEM and CMA-ES are implemented using NumPy without requiring deep learning frameworks:

```python
# Calculate statistics over the episode batch
self._cur_mean = best_params.mean(axis=0)
self._cur_std = best_params.std(axis=0)
```

Sources: [src/garage/np/algos/cem.py:156-158]()

## Algorithm Selection Guide

When choosing an algorithm for your RL task, consider:

| Algorithm Type | Use Case | Example Algorithms |
|---------------|----------|-------------------|
| On-policy | When recent experience is most relevant, when exploration is a key factor | PPO, TRPO, VPG |
| Off-policy | When sample efficiency is important, when learning from demonstrations | SAC, TD3, DQN |
| Meta-RL | When fast adaptation to new tasks is required | MAML, PEARL, RL² |
| Evolutionary | When gradient information is unavailable, or objective is non-differentiable | CEM, CMA-ES |

For specific action space considerations:

| Action Space | Recommended Algorithms |
|--------------|------------------------|
| Discrete | DQN, PPO, TRPO |
| Continuous | SAC, TD3, DDPG, PPO, TRPO |

For balancing exploration and exploitation:

| Emphasis | Recommended Algorithms |
|----------|------------------------|
| Exploration | SAC (with automatic entropy tuning), CEM |
| Exploitation | TD3, DDPG |
| Balanced | PPO, TRPO |

## Common Usage Pattern

A typical usage pattern for instantiating and training an algorithm in garage:

```python
# 1. Create environment
env = GymEnv('CartPole-v1')

# 2. Create policy and other components
policy = CategoricalMLPPolicy(env.spec)
baseline = LinearFeatureBaseline(env.spec)
sampler = LocalSampler(agents=policy, envs=env)

# 3. Instantiate the algorithm
algo = PPO(
    env_spec=env.spec,
    policy=policy,
    baseline=baseline,
    sampler=sampler,
    discount=0.99,
    gae_lambda=0.95,
    lr_clip_range=0.2,
    optimizer_args=dict(learning_rate=2.5e-4),
)

# 4. Set up trainer
trainer = Trainer(ctxt)

# 5. Train the algorithm
trainer.setup(algo, env)
trainer.train(n_epochs=100, batch_size=4000)
```

Sources: [docs/user/algo_ppo.md:38-48](), [docs/user/algo_sac.md:25-64]()

---

