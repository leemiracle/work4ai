<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 4 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [benchmarl/algorithms/ippo.py](benchmarl/algorithms/ippo.py)
- [benchmarl/algorithms/mappo.py](benchmarl/algorithms/mappo.py)
- [benchmarl/models/__init__.py](benchmarl/models/__init__.py)
- [docs/source/concepts/components.rst](docs/source/concepts/components.rst)
- [docs/source/usage/notebooks.rst](docs/source/usage/notebooks.rst)

</details>



This page documents the multi-agent reinforcement learning (MARL) algorithms supported in BenchMARL, their characteristics, implementation patterns, and configuration system. For information about model architectures used by algorithms, see [Models](#6). For environment integration details, see [Environments](#5).

## Algorithm System Overview

BenchMARL provides a unified interface for MARL algorithms through the `Algorithm` base class and configuration system. All algorithms inherit from [benchmarl/algorithms/common.py:Algorithm]() and implement standardized methods for policy creation, loss computation, and training.

### Algorithm Registry and Architecture

```mermaid
graph TB
    subgraph "Algorithm System"
        AlgorithmBase["Algorithm Base Class<br/>benchmarl/algorithms/common.py"]
        AlgorithmConfig["AlgorithmConfig<br/>Configuration Schema"]
        AlgorithmRegistry["Algorithm Registry<br/>Hydra Integration"]
    end
    
    subgraph "On-Policy Algorithms"
        MAPPO["Mappo<br/>benchmarl/algorithms/mappo.py"]
        IPPO["Ippo<br/>benchmarl/algorithms/ippo.py"]
        MappoConfig["MappoConfig"]
        IppoConfig["IppoConfig"]
    end
    
    subgraph "Off-Policy Actor-Critic"
        MADDPG["Maddpg<br/>Multi-Agent DDPG"]
        IDDPG["Iddpg<br/>Independent DDPG"]
        MASAC["Masac<br/>Multi-Agent SAC"]
        ISAC["Isac<br/>Independent SAC"]
    end
    
    subgraph "Value-Based"
        QMIX["Qmix<br/>Value Decomposition"]
        VDN["Vdn<br/>Value Decomposition Networks"]
        IQL["Iql<br/>Independent Q-Learning"]
    end
    
    AlgorithmBase --> MAPPO
    AlgorithmBase --> IPPO
    AlgorithmBase --> MADDPG
    AlgorithmBase --> IDDPG
    AlgorithmBase --> MASAC
    AlgorithmBase --> ISAC
    AlgorithmBase --> QMIX
    AlgorithmBase --> VDN
    AlgorithmBase --> IQL
    
    AlgorithmConfig --> MappoConfig
    AlgorithmConfig --> IppoConfig
    
    AlgorithmRegistry --> MappoConfig
    AlgorithmRegistry --> IppoConfig
    
    MAPPO --> MappoConfig
    IPPO --> IppoConfig
```

**Sources:** [benchmarl/algorithms/common.py](), [benchmarl/algorithms/mappo.py](), [benchmarl/algorithms/ippo.py](), [README.md:235-245]()

### Algorithm Characteristics

| Algorithm | On/Off Policy | Actor-Critic | Centralized Critic | Action Compatibility | Probabilistic Actor |
|-----------|---------------|--------------|-------------------|---------------------|-------------------|
| MAPPO | On | Yes | Yes | Continuous + Discrete | Yes |
| IPPO | On | Yes | No | Continuous + Discrete | Yes |
| MADDPG | Off | Yes | Yes | Continuous | No |
| IDDPG | Off | Yes | No | Continuous | No |
| MASAC | Off | Yes | Yes | Continuous + Discrete | Yes |
| ISAC | Off | Yes | No | Continuous + Discrete | Yes |
| QMIX | Off | No | NA | Discrete | No |
| VDN | Off | No | NA | Discrete | No |
| IQL | Off | No | NA | Discrete | No |

**Sources:** [README.md:235-245](), [docs/source/concepts/components.rst:49-69]()

## On-Policy Algorithms

On-policy algorithms in BenchMARL use the Proximal Policy Optimization (PPO) framework with multi-agent extensions.

### MAPPO (Multi-Agent PPO)

MAPPO implements centralized training with decentralized execution using a centralized critic that observes global state information.

```mermaid
graph TB
    subgraph "MAPPO Architecture"
        Actor["Actor Network<br/>Decentralized Policy"]
        CentralizedCritic["Centralized Critic<br/>Global State Input"]
        PPOLoss["ClipPPOLoss<br/>torchrl.objectives"]
        
        GlobalState["Global State<br/>or Concatenated Observations"]
        LocalObs["Local Observations<br/>Per Agent"]
        
        LocalObs --> Actor
        GlobalState --> CentralizedCritic
        Actor --> PPOLoss
        CentralizedCritic --> PPOLoss
    end
    
    subgraph "Implementation Methods"
        GetPolicyForLoss["_get_policy_for_loss()<br/>mappo.py:112-200"]
        GetCritic["get_critic()<br/>mappo.py:274-319"]
        ProcessBatch["process_batch()<br/>mappo.py:208-259"]
    end
    
    Actor --> GetPolicyForLoss
    CentralizedCritic --> GetCritic
    PPOLoss --> ProcessBatch
```

Key implementation details:
- Uses centralized critic with global state when available [benchmarl/algorithms/mappo.py:288-296]()
- Supports both continuous and discrete action spaces [benchmarl/algorithms/mappo.py:116-199]()
- Implements minibatch advantage computation for memory efficiency [benchmarl/algorithms/mappo.py:236-259]()

**Sources:** [benchmarl/algorithms/mappo.py](), [benchmarl/algorithms/mappo.py:28-47]()

### IPPO (Independent PPO)

IPPO treats each agent independently with separate critics, using only local observations.

```mermaid
graph TB
    subgraph "IPPO Architecture"
        Actor1["Actor 1<br/>Agent 1 Policy"]
        Actor2["Actor 2<br/>Agent 2 Policy"]
        Critic1["Critic 1<br/>Local Observations"]
        Critic2["Critic 2<br/>Local Observations"]
        
        LocalObs1["Local Obs 1"] --> Actor1
        LocalObs1 --> Critic1
        LocalObs2["Local Obs 2"] --> Actor2
        LocalObs2 --> Critic2
    end
    
    subgraph "Independence Characteristics"
        IndependentTraining["Independent Training<br/>No Information Sharing"]
        DecentralizedCritics["Decentralized Critics<br/>ippo.py:270-296"]
        ParameterSharing["Optional Parameter Sharing<br/>Within Group"]
    end
    
    Actor1 --> IndependentTraining
    Actor2 --> IndependentTraining
    Critic1 --> DecentralizedCritics
    Critic2 --> DecentralizedCritics
```

**Sources:** [benchmarl/algorithms/ippo.py](), [benchmarl/algorithms/ippo.py:24-43]()

## Off-Policy Actor-Critic Algorithms

Off-policy actor-critic algorithms support both centralized and independent variants for continuous and discrete action spaces.

### Algorithm Variants

```mermaid
graph TB
    subgraph "Continuous Control"
        MADDPG_ALG["MADDPG<br/>Centralized Critics"]
        IDDPG_ALG["IDDPG<br/>Independent Critics"]
        DDPGLoss["DDPGLoss<br/>Deterministic Policy"]
    end
    
    subgraph "Actor-Critic with Entropy"
        MASAC_ALG["MASAC<br/>Centralized Critics"]
        ISAC_ALG["ISAC<br/>Independent Critics"]
        SACLoss["SACLoss<br/>Entropy Regularization"]
    end
    
    subgraph "Action Space Support"
        ContinuousActions["Continuous Actions<br/>DDPG/SAC families"]
        DiscreteActions["Discrete Actions<br/>SAC family only"]
        BothActions["Both Supported<br/>SAC variants"]
    end
    
    MADDPG_ALG --> DDPGLoss
    IDDPG_ALG --> DDPGLoss
    MASAC_ALG --> SACLoss
    ISAC_ALG --> SACLoss
    
    DDPGLoss --> ContinuousActions
    SACLoss --> BothActions
```

**Sources:** [README.md:239-242]()

### Centralized vs Independent Critics

The key architectural difference between centralized and independent variants:

- **Centralized (MA- prefix)**: Critics observe global state or concatenated observations from all agents
- **Independent (I- prefix)**: Each agent has its own critic observing only local information

**Sources:** [benchmarl/algorithms/mappo.py:288-296](), [benchmarl/algorithms/ippo.py:273-296]()

## Value-Based Algorithms

Value-based algorithms focus on learning action-value functions, particularly for discrete action spaces.

### Value Decomposition Methods

```mermaid
graph TB
    subgraph "Value Decomposition Architecture"
        IndividualQ["Individual Q-Networks<br/>Per Agent Q(s,a)"]
        MixingNetwork["Mixing Network<br/>Combines Q-values"]
        GlobalQ["Global Q-value<br/>Q_tot(s,a)"]
        
        IndividualQ --> MixingNetwork
        MixingNetwork --> GlobalQ
    end
    
    subgraph "Decomposition Types"
        QMIX_METHOD["QMIX<br/>Non-linear Mixing"]
        VDN_METHOD["VDN<br/>Linear Summation"]
        IQL_METHOD["IQL<br/>No Mixing (Independent)"]
    end
    
    subgraph "Training Characteristics"
        OffPolicy["Off-Policy Learning"]
        DiscreteOnly["Discrete Actions Only"]
        ReplayBuffer["Experience Replay"]
    end
    
    MixingNetwork --> QMIX_METHOD
    MixingNetwork --> VDN_METHOD
    IndividualQ --> IQL_METHOD
    
    GlobalQ --> OffPolicy
    GlobalQ --> DiscreteOnly
    OffPolicy --> ReplayBuffer
```

**Sources:** [README.md:243-245]()

## Algorithm Configuration System

Algorithms are configured through dataclasses that extend `AlgorithmConfig` and integrate with Hydra for flexible parameter management.

### Configuration Pattern

```mermaid
graph TB
    subgraph "Configuration Flow"
        YAMLConfig["YAML Config Files<br/>benchmarl/conf/algorithm/"]
        AlgorithmConfig["AlgorithmConfig Base<br/>benchmarl/algorithms/common.py"]
        ConcreteConfig["MappoConfig<br/>benchmarl/algorithms/mappo.py:322-355"]
        Algorithm["Algorithm Instance<br/>mappo.py:28"]
    end
    
    subgraph "Configuration Methods"
        GetFromYAML["get_from_yaml()<br/>Load from File"]
        AssociatedClass["associated_class()<br/>Return Algorithm Class"]
        SupportMethods["supports_continuous_actions()<br/>supports_discrete_actions()<br/>on_policy()"]
    end
    
    YAMLConfig --> AlgorithmConfig
    AlgorithmConfig --> ConcreteConfig
    ConcreteConfig --> Algorithm
    
    ConcreteConfig --> GetFromYAML
    ConcreteConfig --> AssociatedClass
    ConcreteConfig --> SupportMethods
```

### Algorithm Configuration Examples

Each algorithm configuration specifies hyperparameters and capabilities:

```python
@dataclass
class MappoConfig(AlgorithmConfig):
    share_param_critic: bool = MISSING
    clip_epsilon: float = MISSING
    entropy_coef: float = MISSING
    critic_coef: float = MISSING
    # ... other parameters
    
    @staticmethod
    def associated_class() -> Type[Algorithm]:
        return Mappo
```

**Sources:** [benchmarl/algorithms/mappo.py:322-355](), [benchmarl/algorithms/ippo.py:299-332]()

## Integration with Experiment System

Algorithms integrate with the broader BenchMARL system through standardized interfaces:

### Algorithm Lifecycle

```mermaid
graph TB
    subgraph "Experiment Integration"
        ExperimentInit["Experiment.__init__<br/>Load Algorithm Config"]
        AlgorithmFactory["Algorithm Creation<br/>config.associated_class()"]
        PolicyCreation["Policy Creation<br/>_get_policy_for_loss()"]
        LossSetup["Loss Module Setup<br/>_get_loss()"]
        TrainingLoop["Training Loop<br/>process_batch()"]
    end
    
    subgraph "Key Algorithm Methods"
        GetPolicyForLoss["_get_policy_for_loss()<br/>Create Policy Network"]
        GetLoss["_get_loss()<br/>Create Loss Module"]
        GetParameters["_get_parameters()<br/>Optimizer Parameters"]
        ProcessBatch["process_batch()<br/>Batch Processing"]
    end
    
    ExperimentInit --> AlgorithmFactory
    AlgorithmFactory --> PolicyCreation
    PolicyCreation --> LossSetup
    LossSetup --> TrainingLoop
    
    PolicyCreation --> GetPolicyForLoss
    LossSetup --> GetLoss
    LossSetup --> GetParameters
    TrainingLoop --> ProcessBatch
```

**Sources:** [benchmarl/algorithms/common.py](), [benchmarl/algorithms/mappo.py:78-104]()

## Model Integration

Algorithms use the model system to create neural network architectures for actors and critics:

- **Actor Models**: Policy networks that output actions or action distributions
- **Critic Models**: Value function networks for policy evaluation
- **Parameter Sharing**: Configurable parameter sharing within agent groups

Each algorithm calls `model_config.get_model()` to instantiate neural networks with appropriate specifications for input/output dimensions, centralization patterns, and device placement.

**Sources:** [benchmarl/algorithms/mappo.py:137-147](), [benchmarl/algorithms/mappo.py:298-308]()

---

