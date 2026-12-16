<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · extra page Ensemble-Diversified Actor-Critic (EDAC) · fetched 2026-11-13 -->

# Ensemble-Diversified Actor-Critic (EDAC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/modules/__init__.py](offlinerlkit/modules/__init__.py)
- [offlinerlkit/modules/ensemble_critic_module.py](offlinerlkit/modules/ensemble_critic_module.py)
- [offlinerlkit/policy/model_free/edac.py](offlinerlkit/policy/model_free/edac.py)
- [run_example/run_edac.py](run_example/run_edac.py)

</details>



## Purpose and Scope

This document covers the implementation and usage of the Ensemble-Diversified Actor-Critic (EDAC) algorithm within OfflineRL-Kit. EDAC is a model-free offline reinforcement learning algorithm that uses an ensemble of critics with diversification regularization to address overestimation bias and improve policy learning from static datasets.

For general information about model-free policies, see [Model-Free Policies](#4.1). For training infrastructure details, see [Policy Trainers](#5.1).

## Algorithm Overview

EDAC builds upon Soft Actor-Critic (SAC) by introducing two key innovations:
1. **Ensemble of Critics**: Multiple Q-function networks that provide more robust value estimates
2. **Diversification Regularization**: A gradient penalty term that encourages diversity among critic predictions

The algorithm aims to reduce overestimation bias common in offline RL while maintaining policy performance through ensemble averaging and explicit diversification.

Sources: [offlinerlkit/policy/model_free/edac.py:10-13]()

## Core Components Architecture

The following diagram shows how EDAC integrates with the OfflineRL-Kit framework:

### EDAC Policy Integration

```mermaid
graph TB
    subgraph "OfflineRL-Kit Framework"
        BasePolicy["BasePolicy<br/>(Abstract Base)"]
        MFPolicyTrainer["MFPolicyTrainer<br/>(Training Orchestration)"]
        ReplayBuffer["ReplayBuffer<br/>(Dataset Management)"]
    end
    
    subgraph "EDAC Implementation"
        EDACPolicy["EDACPolicy<br/>(Main Algorithm)"]
        ActorProb["ActorProb<br/>(Policy Network)"]
        EnsembleCritic["EnsembleCritic<br/>(Value Networks)"]
        TanhDiagGaussian["TanhDiagGaussian<br/>(Action Distribution)"]
    end
    
    subgraph "Neural Networks"
        ActorMLP["MLP<br/>(Actor Backbone)"]
        EnsembleLinear["EnsembleLinear<br/>(Parallel Critics)"]
    end
    
    subgraph "Training Script"
        RunEDAC["run_edac.py<br/>(Training Setup)"]
    end
    
    BasePolicy --> EDACPolicy
    EDACPolicy --> MFPolicyTrainer
    ReplayBuffer --> MFPolicyTrainer
    
    ActorProb --> EDACPolicy
    EnsembleCritic --> EDACPolicy
    TanhDiagGaussian --> ActorProb
    
    ActorMLP --> ActorProb
    EnsembleLinear --> EnsembleCritic
    
    RunEDAC --> EDACPolicy
    RunEDAC --> MFPolicyTrainer
    RunEDAC --> ActorProb
    RunEDAC --> EnsembleCritic
```

Sources: [offlinerlkit/policy/model_free/edac.py:10-53](), [run_example/run_edac.py:84-129]()

### EDAC Algorithm Flow

```mermaid
graph TB
    subgraph "EDAC Learning Step"
        BatchSample["Batch Sampling<br/>from ReplayBuffer"]
        
        subgraph "Actor Update"
            ActorForward["actforward()<br/>Generate actions + log_probs"]
            CriticEval["critics(obs, actions)<br/>Get Q-values from ensemble"]
            ActorLoss["Actor Loss<br/>-min(Q) + alpha * log_probs"]
            ActorOptim["actor_optim.step()"]
        end
        
        subgraph "Alpha Update (Optional)"
            AlphaLoss["Alpha Loss<br/>-(log_alpha * entropy_target)"]
            AlphaOptim["alpha_optim.step()"]
        end
        
        subgraph "Critic Update"
            TargetQ["Target Q Computation<br/>critics_old(next_obs, next_actions)"]
            CriticLoss["MSE Loss<br/>(qs - target_q)^2"]
            
            subgraph "Diversification (eta > 0)"
                GradCompute["Gradient Computation<br/>autograd.grad(qs, actions)"]
                GradNorm["Gradient Normalization"]
                DivLoss["Diversification Loss<br/>Pairwise gradient similarities"]
            end
            
            CriticOptim["critics_optim.step()"]
        end
        
        SoftUpdate["_sync_weight()<br/>Soft update target critics"]
    end
    
    BatchSample --> ActorForward
    ActorForward --> CriticEval
    CriticEval --> ActorLoss
    ActorLoss --> ActorOptim
    
    ActorForward --> AlphaLoss
    AlphaLoss --> AlphaOptim
    
    BatchSample --> TargetQ
    TargetQ --> CriticLoss
    CriticLoss --> GradCompute
    GradCompute --> GradNorm
    GradNorm --> DivLoss
    DivLoss --> CriticOptim
    CriticOptim --> SoftUpdate
```

Sources: [offlinerlkit/policy/model_free/edac.py:88-166]()

## Implementation Details

### EDACPolicy Class

The `EDACPolicy` class implements the core EDAC algorithm with the following key components:

| Component | Type | Description |
|-----------|------|-------------|
| `actor` | `ActorProb` | Policy network with probabilistic output |
| `critics` | `EnsembleCritic` | Ensemble of Q-function networks |
| `critics_old` | `EnsembleCritic` | Target critic networks for stable training |
| `_eta` | `float` | Diversification coefficient for gradient penalty |
| `_num_critics` | `int` | Number of critics in ensemble |

Sources: [offlinerlkit/policy/model_free/edac.py:15-53]()

### Key Methods

#### Actor Forward Pass
```python
def actforward(self, obs: torch.Tensor, deterministic: bool = False) -> Tuple[torch.Tensor, torch.Tensor]:
    # Returns action and log probability
```

#### Learning Step
```python
def learn(self, batch: Dict) -> Dict:
    # Main training logic with actor, critic, and diversification updates
```

#### Action Selection
```python
def select_action(self, obs: np.ndarray, deterministic: bool = False) -> np.ndarray:
    # Action selection for environment interaction
```

Sources: [offlinerlkit/policy/model_free/edac.py:66-87](), [offlinerlkit/policy/model_free/edac.py:88-166](), [offlinerlkit/policy/model_free/edac.py:79-86]()

### EnsembleCritic Module

The `EnsembleCritic` uses `EnsembleLinear` layers to efficiently compute multiple Q-values in parallel:

| Parameter | Type | Description |
|-----------|------|-------------|
| `obs_dim` | `int` | Observation dimension |
| `action_dim` | `int` | Action dimension |
| `hidden_dims` | `List[int]` | Hidden layer dimensions |
| `num_ensemble` | `int` | Number of critics in ensemble |

The forward pass returns Q-values with shape `[num_ensemble, batch_size, 1]`.

Sources: [offlinerlkit/modules/ensemble_critic_module.py:10-44]()

## Hyperparameters and Configuration

### Key Hyperparameters

| Parameter | Default | Description | Environment-Specific Values |
|-----------|---------|-------------|----------------------------|
| `num_critics` | 50 | Number of critics in ensemble | 10 (locomotion), 50 (hopper) |
| `eta` | 1.0 | Diversification coefficient | 1.0 (most), 5.0 (expert) |
| `actor_lr` | 1e-4 | Actor learning rate | - |
| `critic_lr` | 3e-4 | Critic learning rate | - |
| `tau` | 0.005 | Soft update coefficient | - |
| `gamma` | 0.99 | Discount factor | - |
| `alpha` | 0.2 | Entropy regularization | Auto-tuned by default |

### Environment-Specific Recommendations

The training script includes suggested hyperparameters for different D4RL environments:

```python
# halfcheetah-medium-v2: num-critics=10, eta=1.0
# hopper-medium-v2: num-critics=50, eta=1.0
# walker2d-medium-v2: num-critics=10, eta=1.0
# halfcheetah-medium-expert-v2: num-critics=10, eta=5.0
# hopper-medium-expert-v2: num-critics=50, eta=1.0
# walker2d-medium-expert-v2: num-critics=10, eta=5.0
```

Sources: [run_example/run_edac.py:20-32]()

## Usage Example

### Basic Training Setup

The following shows the complete setup for training EDAC on a D4RL environment:

```python
# Create environment and load dataset
env = gym.make("hopper-medium-v2")
dataset = qlearning_dataset(env)

# Create neural networks
actor_backbone = MLP(input_dim=obs_dim, hidden_dims=[256, 256, 256])
dist = TanhDiagGaussian(latent_dim=actor_backbone.output_dim, output_dim=action_dim)
actor = ActorProb(actor_backbone, dist, device)

critics = EnsembleCritic(obs_dim, action_dim, [256, 256, 256], num_ensemble=50)

# Create policy
policy = EDACPolicy(
    actor=actor,
    critics=critics,
    actor_optim=actor_optim,
    critics_optim=critics_optim,
    eta=1.0
)

# Train with MFPolicyTrainer
trainer = MFPolicyTrainer(policy=policy, eval_env=env, buffer=buffer, logger=logger)
trainer.train()
```

Sources: [run_example/run_edac.py:84-166]()

### Command Line Usage

```bash
python run_example/run_edac.py --task hopper-medium-v2 --num-critics 50 --eta 1.0 --seed 1
```

Sources: [run_example/run_edac.py:35-61]()

## Diversification Mechanism

The core innovation of EDAC is the diversification regularization term that encourages critics to have different gradients:

### Gradient Penalty Computation

1. **Gradient Computation**: Compute gradients of each critic's Q-value with respect to actions
2. **Normalization**: Normalize gradients to unit length
3. **Similarity Matrix**: Compute pairwise cosine similarities between normalized gradients
4. **Penalty**: Add penalty proportional to off-diagonal similarities

The diversification loss is controlled by the `eta` parameter and is only active when `eta > 0`.

Sources: [offlinerlkit/policy/model_free/edac.py:136-149]()

---

