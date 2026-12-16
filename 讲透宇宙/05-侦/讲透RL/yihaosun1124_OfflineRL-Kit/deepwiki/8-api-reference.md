<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · page 8 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/modules/__init__.py](offlinerlkit/modules/__init__.py)
- [offlinerlkit/modules/ensemble_critic_module.py](offlinerlkit/modules/ensemble_critic_module.py)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [offlinerlkit/policy/model_free/edac.py](offlinerlkit/policy/model_free/edac.py)

</details>



This page provides comprehensive API documentation for the OfflineRL-Kit framework, covering all public interfaces, classes, and modules. The API is organized into core policy implementations, neural network modules, training infrastructure, and utilities.

For detailed documentation of specific policy algorithms, see [Policy Implementations](#4). For training and infrastructure components, see [Training Infrastructure](#5). For configuration details and development setup, see [Configuration and Setup](#8.2).

## API Architecture Overview

OfflineRL-Kit follows a modular architecture where policies, neural network modules, and training components are designed as composable building blocks. The API is structured around three main concepts:

- **Policies**: Algorithm implementations that define how agents learn from offline data
- **Modules**: Neural network components (actors, critics, dynamics models) used to build policies  
- **Trainers**: Orchestration classes that manage the training process

## Core API Structure

```mermaid
graph TB
    subgraph "offlinerlkit.policy"
        BasePolicy["BasePolicy<br/>(Abstract Base)"]
        
        subgraph "Model-Free Policies"
            BCPolicy["BCPolicy"]
            SACPolicy["SACPolicy"] 
            TD3Policy["TD3Policy"]
            CQLPolicy["CQLPolicy"]
            IQLPolicy["IQLPolicy"]
            MCQPolicy["MCQPolicy"]
            TD3BCPolicy["TD3BCPolicy"]
            EDACPolicy["EDACPolicy"]
        end
        
        subgraph "Model-Based Policies"
            MOPOPolicy["MOPOPolicy"]
            MOBILEPolicy["MOBILEPolicy"] 
            RAMBOPolicy["RAMBOPolicy"]
            COMBOPolicy["COMBOPolicy"]
        end
    end
    
    subgraph "offlinerlkit.modules"
        Actor["Actor"]
        ActorProb["ActorProb"]
        Critic["Critic"]
        EnsembleCritic["EnsembleCritic"]
        DiagGaussian["DiagGaussian"]
        TanhDiagGaussian["TanhDiagGaussian"]
        EnsembleDynamicsModel["EnsembleDynamicsModel"]
    end
    
    subgraph "offlinerlkit.policy_trainer"
        MFPolicyTrainer["MFPolicyTrainer"]
        MBPolicyTrainer["MBPolicyTrainer"]
    end
    
    BasePolicy --> BCPolicy
    BasePolicy --> SACPolicy
    BasePolicy --> TD3Policy
    BasePolicy --> CQLPolicy
    BasePolicy --> IQLPolicy
    BasePolicy --> MCQPolicy
    BasePolicy --> TD3BCPolicy
    BasePolicy --> EDACPolicy
    BasePolicy --> MOPOPolicy
    BasePolicy --> MOBILEPolicy
    BasePolicy --> RAMBOPolicy
    BasePolicy --> COMBOPolicy
    
    CQLPolicy --> COMBOPolicy
    
    Actor --> BCPolicy
    ActorProb --> SACPolicy
    ActorProb --> CQLPolicy
    ActorProb --> EDACPolicy
    
    Critic --> SACPolicy
    Critic --> CQLPolicy
    EnsembleCritic --> EDACPolicy
    
    EnsembleDynamicsModel --> MOPOPolicy
    EnsembleDynamicsModel --> MOBILEPolicy
    EnsembleDynamicsModel --> RAMBOPolicy
    EnsembleDynamicsModel --> COMBOPolicy
    
    MFPolicyTrainer --> BCPolicy
    MFPolicyTrainer --> SACPolicy
    MFPolicyTrainer --> CQLPolicy
    MFPolicyTrainer --> EDACPolicy
    
    MBPolicyTrainer --> MOPOPolicy
    MBPolicyTrainer --> MOBILEPolicy
    MBPolicyTrainer --> RAMBOPolicy
    MBPolicyTrainer --> COMBOPolicy
```

Sources: [offlinerlkit/policy/__init__.py:1-34](), [offlinerlkit/modules/__init__.py:1-16]()

## Policy API Hierarchy

The policy system is built around the `BasePolicy` abstract class, with two main branches for model-free and model-based approaches.

```mermaid
graph TB
    subgraph "Policy Interface Hierarchy"
        BasePolicy["BasePolicy<br/>train(), eval(), select_action(), learn()"]
        
        subgraph "Model-Free Branch"
            BCPolicy_API["BCPolicy<br/>Simple behavioral cloning<br/>select_action(), learn()"]
            SACPolicy_API["SACPolicy<br/>Soft Actor-Critic<br/>actforward(), select_action(), learn()"]
            CQLPolicy_API["CQLPolicy<br/>Conservative Q-Learning<br/>calc_pi_values(), calc_random_values()"]
            EDACPolicy_API["EDACPolicy<br/>Ensemble-Diversified AC<br/>actforward(), _sync_weight()"]
        end
        
        subgraph "Model-Based Branch" 
            MOPOPolicy_API["MOPOPolicy<br/>Model-based optimization<br/>rollout(), dynamics integration"]
            COMBOPolicy_API["COMBOPolicy<br/>Conservative model-based<br/>rollout(), learn() with fake data"]
        end
        
        subgraph "Core Methods"
            TrainEval["train() / eval()<br/>Set training mode"]
            SelectAction["select_action(obs, deterministic)<br/>Action selection interface"]
            Learn["learn(batch)<br/>Update policy from batch"]
        end
    end
    
    BasePolicy --> BCPolicy_API
    BasePolicy --> SACPolicy_API  
    BasePolicy --> CQLPolicy_API
    BasePolicy --> EDACPolicy_API
    BasePolicy --> MOPOPolicy_API
    CQLPolicy_API --> COMBOPolicy_API
    BasePolicy --> MOPOPolicy_API
    
    TrainEval --> BasePolicy
    SelectAction --> BasePolicy
    Learn --> BasePolicy
```

Sources: [offlinerlkit/policy/model_free/bc.py:10-44](), [offlinerlkit/policy/model_based/combo.py:13-241](), [offlinerlkit/policy/model_free/edac.py:10-166]()

## Module API Components

Neural network modules provide the building blocks for constructing policies.

| Module Class | Purpose | Key Methods | Used By |
|--------------|---------|-------------|---------|
| `Actor` | Deterministic policy network | `forward(obs)` | TD3, DDPG variants |
| `ActorProb` | Stochastic policy with distributions | `forward(obs)`, distribution methods | SAC, CQL, model-based policies |
| `Critic` | Single Q-function network | `forward(obs, action)` | Most policies |
| `EnsembleCritic` | Ensemble of Q-functions | `forward(obs, action)` returns `[num_ensemble, batch, 1]` | EDAC |
| `DiagGaussian` | Diagonal Gaussian distribution | `rsample()`, `log_prob()`, `mode()` | Continuous action spaces |
| `TanhDiagGaussian` | Bounded Gaussian via tanh | `rsample()`, `log_prob()`, `mode()` | SAC-style policies |
| `EnsembleDynamicsModel` | Environment dynamics ensemble | `forward(obs, action)`, uncertainty estimation | Model-based methods |

Sources: [offlinerlkit/modules/__init__.py:1-16](), [offlinerlkit/modules/ensemble_critic_module.py:10-44]()

## Key API Patterns

### Policy Construction Pattern

All policies follow a consistent constructor pattern requiring neural network modules and optimizers:

```python
# Example from BCPolicy
BCPolicy(
    actor: nn.Module,
    actor_optim: torch.optim.Optimizer
)

# Example from EDACPolicy  
EDACPolicy(
    actor: nn.Module,
    critics: nn.ModuleList,
    actor_optim: torch.optim.Optimizer,
    critics_optim: torch.optim.Optimizer,
    # ... algorithm-specific parameters
)
```

### Training Interface Pattern

All policies implement the same training interface:

- `train()` / `eval()`: Set training/evaluation mode
- `select_action(obs, deterministic)`: Action selection for evaluation
- `learn(batch)`: Update policy from data batch, returns loss dictionary

### Model-Based Extensions

Model-based policies extend this pattern with dynamics models and rollout capabilities:

```python
# Example from COMBOPolicy
def rollout(self, init_obss, rollout_length) -> Tuple[Dict, Dict]:
    # Generate synthetic transitions using dynamics model
    # Returns rollout_transitions, info_dict
```

Sources: [offlinerlkit/policy/model_free/bc.py:12-20](), [offlinerlkit/policy/model_free/edac.py:15-27](), [offlinerlkit/policy/model_based/combo.py:67-108]()

## Ensemble Architecture

The framework provides ensemble support for both critics and dynamics models to improve robustness and uncertainty estimation.

```mermaid
graph LR
    subgraph "Ensemble Components"
        EnsembleLinear["EnsembleLinear<br/>Parallel linear layers"]
        EnsembleCritic_Detail["EnsembleCritic<br/>num_ensemble critics<br/>output: [num_ensemble, batch, 1]"]
        EnsembleDynamicsModel_Detail["EnsembleDynamicsModel<br/>Multiple dynamics models<br/>Uncertainty estimation"]
    end
    
    subgraph "Usage in Policies"
        EDAC_Usage["EDACPolicy<br/>Uses ensemble critics<br/>Gradient diversity loss"]
        ModelBased_Usage["Model-Based Policies<br/>Use ensemble dynamics<br/>Uncertainty penalties"]
    end
    
    EnsembleLinear --> EnsembleCritic_Detail
    EnsembleLinear --> EnsembleDynamicsModel_Detail
    
    EnsembleCritic_Detail --> EDAC_Usage
    EnsembleDynamicsModel_Detail --> ModelBased_Usage
```

Sources: [offlinerlkit/modules/ensemble_critic_module.py:10-44](), [offlinerlkit/policy/model_free/edac.py:52-53]()

## Import Structure

The API follows a hierarchical import structure for easy access to components:

```python
# Main policy imports
from offlinerlkit.policy import (
    BasePolicy, BCPolicy, CQLPolicy, EDACPolicy,
    MOPOPolicy, RAMBOPolicy, COMBOPolicy
)

# Neural network modules
from offlinerlkit.modules import (
    Actor, ActorProb, Critic, EnsembleCritic,
    DiagGaussian, TanhDiagGaussian, EnsembleDynamicsModel
)

# Training infrastructure
from offlinerlkit.policy_trainer import MFPolicyTrainer, MBPolicyTrainer
from offlinerlkit.buffer import ReplayBuffer
```

This organization allows users to import only the components they need while maintaining clear separation between different functional areas.

Sources: [offlinerlkit/policy/__init__.py:20-34](), [offlinerlkit/modules/__init__.py:8-16]()

---

