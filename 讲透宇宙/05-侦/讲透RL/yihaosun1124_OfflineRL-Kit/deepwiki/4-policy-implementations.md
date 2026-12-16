<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · page 4 Policy Implementations · fetched 2026-11-13 -->

# Policy Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)

</details>



This document provides an overview of all policy implementations available in OfflineRL-Kit, covering both model-free and model-based offline reinforcement learning algorithms. The policy implementations serve as the core algorithmic components that learn from offline datasets without environment interaction during training.

For information about training these policies, see [Training Infrastructure](#5). For neural network modules used by policies, see [Neural Network Modules](#5.3). For dynamics models used in model-based policies, see [Dynamics Models](#5.4).

## Policy Architecture Overview

The following diagram illustrates the complete policy ecosystem and how different components interact:

```mermaid
graph TB
    subgraph "BasePolicy"
        BASE["BasePolicy<br/>(Abstract Base Class)"]
    end
    
    subgraph "Model-Free Policies"
        BC["BCPolicy<br/>offlinerlkit.policy.model_free.bc"]
        SAC["SACPolicy<br/>offlinerlkit.policy.model_free.sac"]
        TD3["TD3Policy<br/>offlinerlkit.policy.model_free.td3"]
        CQL["CQLPolicy<br/>offlinerlkit.policy.model_free.cql"]
        IQL["IQLPolicy<br/>offlinerlkit.policy.model_free.iql"]
        MCQ["MCQPolicy<br/>offlinerlkit.policy.model_free.mcq"]
        TD3BC["TD3BCPolicy<br/>offlinerlkit.policy.model_free.td3bc"]
        EDAC["EDACPolicy<br/>offlinerlkit.policy.model_free.edac"]
    end
    
    subgraph "Model-Based Policies"
        MOPO["MOPOPolicy<br/>offlinerlkit.policy.model_based.mopo"]
        MOBILE["MOBILEPolicy<br/>offlinerlkit.policy.model_based.mobile"]
        RAMBO["RAMBOPolicy<br/>offlinerlkit.policy.model_based.rambo"]
        COMBO["COMBOPolicy<br/>offlinerlkit.policy.model_based.combo"]
    end
    
    subgraph "Core Components"
        ACTOR["ActorProb<br/>offlinerlkit.modules.actor_module"]
        CRITIC["Critic<br/>offlinerlkit.modules.critic_module"]
        DYNAMICS["BaseDynamics<br/>offlinerlkit.dynamics"]
    end
    
    BASE --> BC
    BASE --> SAC
    BASE --> TD3
    BASE --> CQL
    BASE --> IQL
    BASE --> MCQ
    BASE --> TD3BC
    BASE --> EDAC
    BASE --> MOPO
    BASE --> MOBILE
    BASE --> RAMBO
    
    CQL --> COMBO
    
    ACTOR --> BC
    ACTOR --> SAC
    ACTOR --> TD3
    ACTOR --> CQL
    ACTOR --> IQL
    ACTOR --> MCQ
    ACTOR --> TD3BC
    ACTOR --> EDAC
    ACTOR --> MOPO
    ACTOR --> MOBILE
    ACTOR --> RAMBO
    ACTOR --> COMBO
    
    CRITIC --> SAC
    CRITIC --> TD3
    CRITIC --> CQL
    CRITIC --> IQL
    CRITIC --> MCQ
    CRITIC --> TD3BC
    CRITIC --> EDAC
    CRITIC --> MOPO
    CRITIC --> MOBILE
    CRITIC --> RAMBO
    CRITIC --> COMBO
    
    DYNAMICS --> MOPO
    DYNAMICS --> MOBILE
    DYNAMICS --> RAMBO
    DYNAMICS --> COMBO
```

**Sources:** [offlinerlkit/policy/__init__.py:1-34](), [README.md:19-30](), [offlinerlkit/policy/model_based/combo.py:9-13]()

## Algorithm Classification and Characteristics

The policies are categorized into two main paradigms based on their approach to offline learning:

| **Category** | **Algorithms** | **Key Characteristics** | **Dependencies** |
|--------------|----------------|-------------------------|------------------|
| **Model-Free** | BC, SAC, TD3, CQL, IQL, MCQ, TD3BC, EDAC | Learn directly from offline data without environment model | Actor, Critic networks |
| **Model-Based** | MOPO, MOBILE, RAMBO, COMBO | Learn dynamics model and generate synthetic rollouts | Actor, Critic, Dynamics networks |

### Model-Free Policy Implementations

Model-free policies learn value functions and policies directly from the offline dataset without modeling environment dynamics:

- **`BCPolicy`**: Behavioral Cloning - learns to imitate actions in the dataset
- **`SACPolicy`**: Soft Actor-Critic adapted for offline settings  
- **`TD3Policy`**: Twin Delayed Deep Deterministic Policy Gradient
- **`CQLPolicy`**: Conservative Q-Learning with distributional shift mitigation
- **`IQLPolicy`**: Implicit Q-Learning using implicit value learning
- **`MCQPolicy`**: Mildly Conservative Q-Learning
- **`TD3BCPolicy`**: TD3 enhanced with Behavioral Cloning regularization
- **`EDACPolicy`**: Ensemble-Diversified Actor-Critic with uncertainty estimation

### Model-Based Policy Implementations

Model-based policies learn environment dynamics models and use them to generate synthetic data or plan ahead:

- **`MOPOPolicy`**: Model-based Offline Policy Optimization with uncertainty-penalized rewards
- **`MOBILEPolicy`**: Model-Bellman Inconsistency Penalized approach with dynamics uncertainty
- **`RAMBOPolicy`**: Robust Adversarial Model-Based approach using adversarial training
- **`COMBOPolicy`**: Conservative Offline Model-Based optimization combining CQL with model rollouts

**Sources:** [README.md:20-30](), [offlinerlkit/policy/__init__.py:3-17]()

## Policy Inheritance and Component Structure

The following diagram shows the inheritance relationships and component dependencies:

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        BASE_POLICY["BasePolicy<br/>base_policy.py"]
        
        subgraph "Direct Inheritance"
            BC_IMPL["BCPolicy"]
            SAC_IMPL["SACPolicy"] 
            TD3_IMPL["TD3Policy"]
            CQL_IMPL["CQLPolicy"]
            IQL_IMPL["IQLPolicy"]
            MCQ_IMPL["MCQPolicy"]
            TD3BC_IMPL["TD3BCPolicy"]
            EDAC_IMPL["EDACPolicy"]
            MOPO_IMPL["MOPOPolicy"]
            MOBILE_IMPL["MOBILEPolicy"]
            RAMBO_IMPL["RAMBOPolicy"]
        end
        
        subgraph "Extended Inheritance"
            COMBO_IMPL["COMBOPolicy<br/>extends CQLPolicy"]
        end
    end
    
    subgraph "Required Components"
        ACTOR_COMP["actor: nn.Module"]
        CRITIC_COMP["critic1, critic2: nn.Module"]
        OPTIM_COMP["*_optim: torch.optim.Optimizer"]
        ACTION_SPACE["action_space: gym.spaces.Space"]
        DYNAMICS_COMP["dynamics: BaseDynamics"]
    end
    
    BASE_POLICY --> BC_IMPL
    BASE_POLICY --> SAC_IMPL
    BASE_POLICY --> TD3_IMPL
    BASE_POLICY --> CQL_IMPL
    BASE_POLICY --> IQL_IMPL
    BASE_POLICY --> MCQ_IMPL
    BASE_POLICY --> TD3BC_IMPL
    BASE_POLICY --> EDAC_IMPL
    BASE_POLICY --> MOPO_IMPL
    BASE_POLICY --> MOBILE_IMPL
    BASE_POLICY --> RAMBO_IMPL
    
    CQL_IMPL --> COMBO_IMPL
    
    ACTOR_COMP --> BC_IMPL
    ACTOR_COMP --> SAC_IMPL
    ACTOR_COMP --> TD3_IMPL
    ACTOR_COMP --> CQL_IMPL
    ACTOR_COMP --> IQL_IMPL
    ACTOR_COMP --> MCQ_IMPL
    ACTOR_COMP --> TD3BC_IMPL
    ACTOR_COMP --> EDAC_IMPL
    ACTOR_COMP --> MOPO_IMPL
    ACTOR_COMP --> MOBILE_IMPL
    ACTOR_COMP --> RAMBO_IMPL
    ACTOR_COMP --> COMBO_IMPL
    
    CRITIC_COMP --> SAC_IMPL
    CRITIC_COMP --> TD3_IMPL
    CRITIC_COMP --> CQL_IMPL
    CRITIC_COMP --> IQL_IMPL
    CRITIC_COMP --> MCQ_IMPL
    CRITIC_COMP --> TD3BC_IMPL
    CRITIC_COMP --> EDAC_IMPL
    CRITIC_COMP --> MOPO_IMPL
    CRITIC_COMP --> MOBILE_IMPL
    CRITIC_COMP --> RAMBO_IMPL
    CRITIC_COMP --> COMBO_IMPL
    
    OPTIM_COMP --> BC_IMPL
    OPTIM_COMP --> SAC_IMPL
    OPTIM_COMP --> TD3_IMPL
    OPTIM_COMP --> CQL_IMPL
    OPTIM_COMP --> IQL_IMPL
    OPTIM_COMP --> MCQ_IMPL
    OPTIM_COMP --> TD3BC_IMPL
    OPTIM_COMP --> EDAC_IMPL
    OPTIM_COMP --> MOPO_IMPL
    OPTIM_COMP --> MOBILE_IMPL
    OPTIM_COMP --> RAMBO_IMPL
    OPTIM_COMP --> COMBO_IMPL
    
    ACTION_SPACE --> SAC_IMPL
    ACTION_SPACE --> TD3_IMPL
    ACTION_SPACE --> CQL_IMPL
    ACTION_SPACE --> IQL_IMPL
    ACTION_SPACE --> MCQ_IMPL
    ACTION_SPACE --> TD3BC_IMPL
    ACTION_SPACE --> EDAC_IMPL
    ACTION_SPACE --> MOPO_IMPL
    ACTION_SPACE --> MOBILE_IMPL
    ACTION_SPACE --> RAMBO_IMPL
    ACTION_SPACE --> COMBO_IMPL
    
    DYNAMICS_COMP --> MOPO_IMPL
    DYNAMICS_COMP --> MOBILE_IMPL
    DYNAMICS_COMP --> RAMBO_IMPL
    DYNAMICS_COMP --> COMBO_IMPL
```

**Sources:** [offlinerlkit/policy/model_based/combo.py:13](), [offlinerlkit/policy/model_free/bc.py:10-21]()

## Core Policy Interface

All policies implement the `BasePolicy` interface which defines the essential methods for policy interaction:

### Essential Methods

| **Method** | **Purpose** | **Parameters** | **Returns** |
|------------|-------------|----------------|-------------|
| `select_action()` | Choose action for given observation | `obs: np.ndarray, deterministic: bool` | `np.ndarray` |
| `learn()` | Update policy from batch data | `batch: Dict` | `Dict[str, float]` |
| `train()` | Set policy to training mode | None | None |
| `eval()` | Set policy to evaluation mode | None | None |

### Model-Based Extension

Model-based policies additionally implement:

| **Method** | **Purpose** | **Parameters** | **Returns** |
|------------|-------------|----------------|-------------|
| `rollout()` | Generate synthetic transitions | `init_obss: np.ndarray, rollout_length: int` | `Tuple[Dict, Dict]` |

**Sources:** [offlinerlkit/policy/model_free/bc.py:22-43](), [offlinerlkit/policy/model_based/combo.py:67-108]()

## Algorithm Implementation Characteristics

### Conservative Q-Learning (CQL) Features

The `CQLPolicy` serves as a foundation for several other algorithms and implements key conservative learning mechanisms:

```mermaid
graph LR
    subgraph "CQLPolicy Components"
        CQL_ACTOR["actor: ActorProb"]
        CQL_CRITIC1["critic1: Critic"]
        CQL_CRITIC2["critic2: Critic"]
        CQL_OPTIMS["actor_optim, critic1_optim, critic2_optim"]
    end
    
    subgraph "CQL Parameters"
        CQL_WEIGHT["cql_weight: float"]
        TEMPERATURE["temperature: float"]
        LAGRANGE["with_lagrange: bool"]
        MAX_Q_BACKUP["max_q_backup: bool"]
        DETERMINISTIC_BACKUP["deterministic_backup: bool"]
    end
    
    subgraph "Extensions"
        COMBO_EXTENDS["COMBOPolicy extends CQLPolicy"]
        DYNAMICS_ADD["+ dynamics: BaseDynamics"]
        ROLLOUT_ADD["+ rollout() method"]
    end
    
    CQL_ACTOR --> COMBO_EXTENDS
    CQL_CRITIC1 --> COMBO_EXTENDS
    CQL_CRITIC2 --> COMBO_EXTENDS
    CQL_OPTIMS --> COMBO_EXTENDS
    CQL_WEIGHT --> COMBO_EXTENDS
    TEMPERATURE --> COMBO_EXTENDS
    LAGRANGE --> COMBO_EXTENDS
    MAX_Q_BACKUP --> COMBO_EXTENDS
    DETERMINISTIC_BACKUP --> COMBO_EXTENDS
    
    COMBO_EXTENDS --> DYNAMICS_ADD
    COMBO_EXTENDS --> ROLLOUT_ADD
```

**Sources:** [offlinerlkit/policy/model_based/combo.py:13-66]()

### Behavioral Cloning Simplicity

The `BCPolicy` demonstrates the simplest policy implementation, requiring only an actor network and optimizer:

- **Constructor parameters**: `actor: nn.Module, actor_optim: torch.optim.Optimizer`
- **Loss function**: Mean squared error between predicted and dataset actions
- **Update mechanism**: Single gradient step on actor parameters

**Sources:** [offlinerlkit/policy/model_free/bc.py:12-44]()

## Model-Based Policy Capabilities

Model-based policies enhance the base policy interface with dynamics modeling and synthetic data generation:

### Rollout Generation

The `rollout()` method in model-based policies generates synthetic transitions using learned dynamics:

- **Input**: Initial observations and rollout length
- **Process**: Iteratively predict next states using dynamics model
- **Output**: Dictionary of transitions and rollout statistics
- **Termination**: Early stopping when all trajectories terminate

### COMBO Policy Integration

The `COMBOPolicy` demonstrates sophisticated integration of conservative learning with model-based rollouts:

1. **Inherits from `CQLPolicy`**: Gains all conservative Q-learning capabilities
2. **Adds dynamics model**: `dynamics: BaseDynamics` parameter
3. **Mixed batch learning**: Combines real and synthetic data in `learn()` method  
4. **Rollout parameters**: `uniform_rollout` and `rho_s` for rollout behavior control

**Sources:** [offlinerlkit/policy/model_based/combo.py:67-241]()

## Usage Integration

Policies integrate with the training infrastructure through standardized interfaces:

```mermaid
graph LR
    subgraph "Policy Training Flow"
        POLICY_INIT["Policy.__init__()"]
        TRAINER_SETUP["MFPolicyTrainer/MBPolicyTrainer"]
        BATCH_SAMPLE["buffer.sample()"]
        POLICY_LEARN["policy.learn(batch)"]
        POLICY_EVAL["policy.select_action()"]
    end
    
    POLICY_INIT --> TRAINER_SETUP
    TRAINER_SETUP --> BATCH_SAMPLE
    BATCH_SAMPLE --> POLICY_LEARN
    POLICY_LEARN --> POLICY_EVAL
    POLICY_EVAL --> BATCH_SAMPLE
```

The policies are designed to work seamlessly with:

- **`MFPolicyTrainer`**: For model-free policy training orchestration
- **`MBPolicyTrainer`**: For model-based policy training with dynamics learning
- **`ReplayBuffer`**: For offline dataset management and sampling
- **`Logger`**: For experiment tracking and metrics collection

**Sources:** [README.md:65-156](), [offlinerlkit/policy/__init__.py:20-34]()

---

