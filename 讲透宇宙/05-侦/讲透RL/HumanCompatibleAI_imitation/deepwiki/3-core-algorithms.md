<!-- source: DeepWiki mcp.deepwiki.com · repo HumanCompatibleAI/imitation · page 3 Core Algorithms · fetched 2026-11-13 -->

# Core Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)
- [src/imitation/algorithms/bc.py](src/imitation/algorithms/bc.py)

</details>



This document provides a comprehensive overview of the main imitation learning algorithms implemented in the library. It covers the algorithmic taxonomy, common interfaces, and how different approaches relate to each other within the codebase architecture.

For detailed implementation specifics of individual algorithms, see their dedicated pages: [Behavioral Cloning](#3.1), [DAgger](#3.2), [Adversarial Methods](#3.3), [Preference Comparisons](#3.4), and [Other Algorithms](#3.5). For information about the data structures these algorithms operate on, see [Data Types and Structures](#4.1).

## Algorithm Taxonomy

The library implements imitation learning algorithms across several distinct methodological categories, each addressing different aspects of learning from expert demonstrations.

```mermaid
graph TB
    subgraph "Supervised Learning Approaches"
        BC[BC<br/>"Behavioral Cloning"]
    end
    
    subgraph "Interactive Learning Approaches"  
        DAgger[DAgger<br/>"Dataset Aggregation"]
    end
    
    subgraph "Adversarial Approaches"
        GAIL[GAIL<br/>"Generative Adversarial<br/>Imitation Learning"]
        AIRL[AIRL<br/>"Adversarial Inverse<br/>Reinforcement Learning"]
    end
    
    subgraph "Preference-Based Approaches"
        PrefComp[PreferenceComparisons<br/>"Deep RL from<br/>Human Preferences"]
    end
    
    subgraph "Other Approaches"
        SQIL[SQIL<br/>"Soft Q Imitation Learning"]
        MCE[MCE_IRL<br/>"Maximum Causal Entropy<br/>Inverse RL"]
        Density[DensityAlgorithm<br/>"Density-Based Reward<br/>Modeling"]
    end
    
    subgraph "Action Space Support"
        Discrete["Discrete Actions<br/>✓ BC, DAgger, GAIL, AIRL<br/>✓ PrefComp, MCE, Density<br/>✓ SQIL"]
        Continuous["Continuous Actions<br/>✓ BC, DAgger, GAIL, AIRL<br/>✓ PrefComp, Density<br/>✗ MCE, SQIL"]
    end
    
    BC --> Discrete
    BC --> Continuous
    DAgger --> Discrete  
    DAgger --> Continuous
    GAIL --> Discrete
    GAIL --> Continuous
    AIRL --> Discrete
    AIRL --> Continuous
    PrefComp --> Discrete
    PrefComp --> Continuous
    SQIL --> Discrete
    MCE --> Discrete
    Density --> Discrete
    Density --> Continuous
```

**Algorithm Categories:**

| Category | Learning Paradigm | Key Characteristic | Algorithms |
|----------|------------------|-------------------|------------|
| Supervised | Direct mimicking | Learns from fixed expert demonstrations | BC |
| Interactive | Iterative refinement | Queries expert during training | DAgger |
| Adversarial | Game-theoretic | Uses discriminator to distinguish expert/learner | GAIL, AIRL |
| Preference-based | Human feedback | Learns from comparative judgments | PreferenceComparisons |
| Other | Various specialized approaches | Domain-specific techniques | SQIL, MCE IRL, Density |

*Sources: [README.md:11-20](), [src/imitation/algorithms/bc.py:1-5]()*

## Common Framework and Interfaces

All algorithms inherit from a shared base class hierarchy that provides consistent interfaces for demonstration handling, training, and policy management.

```mermaid
graph TB
    subgraph "Base Algorithm Framework"
        BaseAlgorithm[BaseAlgorithm<br/>"algo_base.py"]
        DemoAlgorithm[DemonstrationAlgorithm<br/>"algo_base.py"]
        AnyTransitions[AnyTransitions<br/>"Union of transition types"]
    end
    
    subgraph "Concrete Algorithm Implementations"
        BCImpl[BC<br/>"bc.py"]
        DAggerImpl[DAgger<br/>"dagger.py"] 
        GAILImpl[GAIL<br/>"train_adversarial.py"]
        AIRLImpl[AIRL<br/>"train_adversarial.py"]
        PrefImpl[PreferenceComparisons<br/>"preference_comparisons.py"]
        SQILImpl[SQIL<br/>"sqil.py"]
        DensityImpl[DensityAlgorithm<br/>"density.py"]
    end
    
    subgraph "Common Data Interface"
        Trajectories[Trajectories<br/>"types.py"]
        Transitions[Transitions<br/>"types.py"] 
        TransitionMapping[TransitionMapping<br/>"types.py"]
        DataLoader[make_data_loader<br/>"algo_base.py"]
    end
    
    subgraph "Policy Interface"
        ActorCriticPolicy[ActorCriticPolicy<br/>"stable_baselines3"]
        FeedForward32Policy[FeedForward32Policy<br/>"policies/base.py"]
    end
    
    BaseAlgorithm --> DemoAlgorithm
    DemoAlgorithm --> BCImpl
    DemoAlgorithm --> DAggerImpl
    BaseAlgorithm --> GAILImpl
    BaseAlgorithm --> AIRLImpl
    BaseAlgorithm --> PrefImpl
    BaseAlgorithm --> SQILImpl
    BaseAlgorithm --> DensityImpl
    
    AnyTransitions --> Trajectories
    AnyTransitions --> Transitions
    AnyTransitions --> TransitionMapping
    AnyTransitions --> DataLoader
    
    BCImpl --> ActorCriticPolicy
    DAggerImpl --> ActorCriticPolicy
    GAILImpl --> ActorCriticPolicy
    ActorCriticPolicy --> FeedForward32Policy
    
    DataLoader --> BCImpl
    DataLoader --> DAggerImpl
```

**Core Interface Methods:**

| Method | Purpose | Required By |
|--------|---------|-------------|
| `set_demonstrations()` | Load expert data | All demonstration-based algorithms |
| `train()` | Execute training loop | All algorithms |  
| `policy` property | Access trained policy | All algorithms |
| `__init__()` | Algorithm configuration | All algorithms |

*Sources: [src/imitation/algorithms/bc.py:268-374](), [src/imitation/algorithms/bc.py:375-380]()*

## Algorithm-to-Code Entity Mapping

This diagram shows the precise mapping between algorithm names and their implementation locations in the codebase.

```mermaid
graph LR
    subgraph "Algorithm Classes"
        BC_class["BC<br/>class"]
        DAgger_class["DAgger<br/>class"] 
        GAIL_class["GAIL<br/>class"]
        AIRL_class["AIRL<br/>class"]
        PreferenceComparisons_class["PreferenceComparisons<br/>class"]
        SQIL_class["SQIL<br/>class"]
        MCE_IRL_class["MCE_IRL<br/>class"]
        DensityAlgorithm_class["DensityAlgorithm<br/>class"]
    end
    
    subgraph "Source Files"
        bc_py["src/imitation/algorithms/<br/>bc.py"]
        dagger_py["src/imitation/algorithms/<br/>dagger.py"]
        adversarial_py["src/imitation/algorithms/<br/>adversarial/<br/>gail.py & airl.py"]
        pref_py["src/imitation/algorithms/<br/>preference_comparisons.py"]
        sqil_py["src/imitation/algorithms/<br/>sqil.py"]
        mce_py["src/imitation/algorithms/<br/>mce_irl.py"]
        density_py["src/imitation/algorithms/<br/>density.py"]
    end
    
    subgraph "Training Scripts"
        train_imitation["train_imitation.py<br/>BC, DAgger, SQIL"]
        train_adversarial["train_adversarial.py<br/>GAIL, AIRL"]
        train_preference["train_preference_comparisons.py<br/>PreferenceComparisons"]
        train_density["train_density.py<br/>DensityAlgorithm"]
    end
    
    BC_class --> bc_py
    DAgger_class --> dagger_py
    GAIL_class --> adversarial_py
    AIRL_class --> adversarial_py
    PreferenceComparisons_class --> pref_py
    SQIL_class --> sqil_py
    MCE_IRL_class --> mce_py
    DensityAlgorithm_class --> density_py
    
    BC_class --> train_imitation
    DAgger_class --> train_imitation  
    SQIL_class --> train_imitation
    GAIL_class --> train_adversarial
    AIRL_class --> train_adversarial
    PreferenceComparisons_class --> train_preference
    DensityAlgorithm_class --> train_density
```

**Module Organization:**

| Algorithm | Main Class | Module Path | Training Script |
|-----------|------------|-------------|-----------------|
| Behavioral Cloning | `BC` | `src/imitation/algorithms/bc.py` | `train_imitation.py` |
| DAgger | `DAgger` | `src/imitation/algorithms/dagger.py` | `train_imitation.py` |
| GAIL | `GAIL` | `src/imitation/algorithms/adversarial/gail.py` | `train_adversarial.py` |
| AIRL | `AIRL` | `src/imitation/algorithms/adversarial/airl.py` | `train_adversarial.py` |
| Preference Comparisons | `PreferenceComparisons` | `src/imitation/algorithms/preference_comparisons.py` | `train_preference_comparisons.py` |
| SQIL | `SQIL` | `src/imitation/algorithms/sqil.py` | `train_imitation.py` |
| MCE IRL | `MCE_IRL` | `src/imitation/algorithms/mce_irl.py` | Custom scripts |
| Density | `DensityAlgorithm` | `src/imitation/algorithms/density.py` | Notebook tutorials |

*Sources: [README.md:11-20]()*

## Data Flow Through Algorithms  

Different algorithm categories process expert demonstrations and environmental interactions through distinct computational patterns.

```mermaid
graph TD
    subgraph "Expert Data Sources"
        ExpertTrajectories["Expert Trajectories<br/>(.npz files, HuggingFace)"]
        ExpertPolicy["Expert Policy<br/>(for rollout generation)"]
        UserPreferences["User Preferences<br/>(comparative judgments)"]
    end
    
    subgraph "Data Processing Pipeline"
        AnyTransitions["AnyTransitions<br/>(algo_base.py)"]
        DataLoader["make_data_loader<br/>(algo_base.py)"]
        TransitionMapping["TransitionMapping<br/>(batched data)"]
    end
    
    subgraph "Supervised Learning Path"
        BC_train["BC.train()<br/>(bc.py)"]
        BehaviorCloningLossCalculator["BehaviorCloningLossCalculator<br/>(bc.py)"]
        BCTrainingMetrics["BCTrainingMetrics<br/>(loss components)"]
    end
    
    subgraph "Interactive Learning Path"
        DAgger_train["DAgger.train()<br/>(dagger.py)"]
        RolloutCollection["rollout.generate_trajectories<br/>(rollout.py)"]
        DatasetAggregation["Dataset Aggregation<br/>(β-schedule mixing)"]
    end
    
    subgraph "Adversarial Learning Path"
        AdversarialTrainer["AdversarialTrainer<br/>(train_adversarial.py)"]
        Discriminator["RewardNet<br/>(reward network)"]
        GeneratorUpdate["Policy Update<br/>(RL algorithm)"]
    end
    
    subgraph "Preference Learning Path"
        PreferenceComparisons_train["PreferenceComparisons.train()<br/>(preference_comparisons.py)"]
        TrajectoryPairs["Trajectory Pairs<br/>(for comparison)"]
        RewardLearning["Reward Learning<br/>(from preferences)"]
    end
    
    ExpertTrajectories --> AnyTransitions
    ExpertPolicy --> RolloutCollection
    UserPreferences --> TrajectoryPairs
    
    AnyTransitions --> DataLoader
    DataLoader --> TransitionMapping
    
    TransitionMapping --> BC_train
    TransitionMapping --> DAgger_train
    TransitionMapping --> AdversarialTrainer
    
    BC_train --> BehaviorCloningLossCalculator
    BehaviorCloningLossCalculator --> BCTrainingMetrics
    
    DAgger_train --> RolloutCollection
    RolloutCollection --> DatasetAggregation
    
    AdversarialTrainer --> Discriminator
    Discriminator --> GeneratorUpdate
    
    TrajectoryPairs --> PreferenceComparisons_train
    PreferenceComparisons_train --> RewardLearning
```

**Processing Patterns:**

| Algorithm Type | Data Input | Key Processing Step | Output |
|---------------|------------|-------------------|---------|
| Supervised (BC) | Fixed demonstrations | Direct policy optimization via supervised loss | Trained policy |
| Interactive (DAgger) | Initial demos + online rollouts | Iterative dataset aggregation with β-mixing | Trained policy |
| Adversarial (GAIL/AIRL) | Fixed demonstrations | Discriminator-generator training loop | Policy + reward function |
| Preference-based | Trajectory comparisons | Reward learning from preference feedback | Reward function + policy |

*Sources: [src/imitation/algorithms/bc.py:381-511](), [src/imitation/algorithms/bc.py:94-156]()*

## Training Configuration and Sacred Integration

All algorithms integrate with the Sacred experiment framework for reproducible configuration management and logging.

```mermaid
graph TB
    subgraph "Sacred Configuration System"
        ConfigIngredients["Sacred Ingredients<br/>(environment, rl, demonstrations)"]
        ScriptConfig["Script Configuration<br/>(train_*.py files)"]
        LoggingConfig["Logging Configuration<br/>(TensorBoard, file output)"]
    end
    
    subgraph "Algorithm Instantiation"
        AlgorithmFactory["Algorithm Factory<br/>(based on script selection)"]
        ParameterInjection["Parameter Injection<br/>(from Sacred config)"]
        LoggerSetup["Custom Logger Setup<br/>(HierarchicalLogger)"]
    end
    
    subgraph "Training Execution"
        TrainingLoop["Training Loop<br/>(algorithm.train())"]
        MetricsLogging["Metrics Logging<br/>(algorithm-specific)"]
        ModelSerialization["Model Serialization<br/>(policy saving)"]
    end
    
    ConfigIngredients --> ScriptConfig
    ScriptConfig --> AlgorithmFactory
    AlgorithmFactory --> ParameterInjection
    ParameterInjection --> LoggerSetup
    LoggerSetup --> TrainingLoop
    TrainingLoop --> MetricsLogging
    MetricsLogging --> ModelSerialization
    LoggingConfig --> MetricsLogging
```

**Configuration Flow:**

1. **Sacred Ingredients** define reusable configuration components
2. **Training Scripts** compose ingredients for specific algorithm combinations  
3. **Algorithm Classes** receive configuration through constructor parameters
4. **Training Methods** execute with logging and serialization integrated

*Sources: [src/imitation/algorithms/bc.py:274-369]()*

The algorithms implemented in this library provide a comprehensive toolkit for imitation learning across different paradigms and use cases. Each algorithm addresses specific challenges in learning from demonstrations, from simple supervised mimicking to complex adversarial and preference-based approaches.

---

