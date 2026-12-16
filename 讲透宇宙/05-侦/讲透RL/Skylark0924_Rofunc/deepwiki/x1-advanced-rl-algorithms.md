<!-- source: DeepWiki mcp.deepwiki.com · repo Skylark0924/Rofunc · extra page Advanced RL Algorithms · fetched 2026-11-13 -->

# Advanced RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/source/lfd/RofuncRL/A2C.md](doc/source/lfd/RofuncRL/A2C.md)
- [doc/source/lfd/RofuncRL/DTrans.md](doc/source/lfd/RofuncRL/DTrans.md)
- [doc/source/lfd/RofuncRL/HOTU.md](doc/source/lfd/RofuncRL/HOTU.md)
- [doc/source/lfd/RofuncRL/SAC.md](doc/source/lfd/RofuncRL/SAC.md)
- [doc/source/lfd/RofuncRL/TD3.md](doc/source/lfd/RofuncRL/TD3.md)
- [doc/source/lfd/RofuncRL/index.rst](doc/source/lfd/RofuncRL/index.rst)
- [doc/source/lfd/index.rst](doc/source/lfd/index.rst)
- [rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml)

</details>



## Purpose and Scope

This document provides detailed information about the advanced reinforcement learning algorithms implemented in the RofuncRL framework. Specifically, we focus on "mixline" approaches that combine elements of both online and offline reinforcement learning. For information about basic online RL algorithms (PPO, SAC, TD3, A2C), see [RL Trainers and Agents](#2.1.1). For information about general task configuration, see [RL Tasks](#2.1.2).

## Mixline Reinforcement Learning

RofuncRL categorizes reinforcement learning algorithms into three main types:

1. **Online RL**: Algorithms that learn through direct interaction with the environment (A2C, PPO, TD3, SAC)
2. **Offline RL**: Algorithms that learn from pre-collected datasets without direct environment interaction (CQL, BCQ, DTrans, TD3-BC, EDAC)
3. **Mixline RL**: Hybrid approaches that combine online learning with offline demonstration data (AMP, ASE, ODTrans, HOTU)

### Mixline Algorithm Architecture

```mermaid
graph TD
    subgraph "RofuncRL Algorithms"
        OnlineRL["Online RL"]
        OfflineRL["Offline RL"]
        MixlineRL["Mixline RL"]
    end
    
    subgraph "Online Algorithms"
        A2C["A2C"]
        PPO["PPO"]
        TD3["TD3"]
        SAC["SAC"]
    end
    
    subgraph "Offline Algorithms"
        CQL["CQL"]
        BCQ["BCQ"]
        DTrans["DTrans"]
        TD3BC["TD3-BC"]
        EDAC["EDAC"]
    end
    
    subgraph "Mixline Algorithms"
        AMP["AMP"]
        ASE["ASE"]
        ODTrans["ODTrans"]
        HOTU["HOTU"]
    end
    
    OnlineRL --- OnlineAlgorithms
    OfflineRL --- OfflineAlgorithms
    MixlineRL --- MixlineAlgorithms
    
    DemonstrationData["Demonstration Data"] -->|"informs"| OfflineRL
    DemonstrationData -->|"informs"| MixlineRL
    Environment["Environment Interaction"] -->|"informs"| OnlineRL
    Environment -->|"informs"| MixlineRL
```

Sources: `doc/source/lfd/RofuncRL/index.rst`

## Decision Transformer (DTrans)

Decision Transformer (DTrans) is an offline reinforcement learning method implemented in RofuncRL. As described in the documentation:

> Decision Transfer is an offline reinforcement learning method that learns a policy from a dataset of expert demonstrations. Unlike prior approaches to RL that fit value functions or compute policy gradients, Decision Transformer simply outputs the optimal actions by leveraging a causally masked Transformer. By conditioning an autoregressive model on the desired return (reward), past states, and actions, Decision Transformer model can generate future actions that achieve the desired return.

### DTrans Architecture

```mermaid
graph LR
    subgraph "Decision Transformer"
        ReturnTokens["Return-to-go Tokens"]
        StateTokens["State Tokens"]
        ActionTokens["Action Tokens"]
        TransformerModel["Causally Masked Transformer"]
        PredictedActions["Predicted Actions"]
    end
    
    ReturnTokens -->|"input"| TransformerModel
    StateTokens -->|"input"| TransformerModel
    ActionTokens -->|"input"| TransformerModel
    TransformerModel -->|"outputs"| PredictedActions
```

The ODTrans algorithm (Online Decision Transformer) extends DTrans to incorporate online learning components, creating a mixline approach that can adapt to new situations while leveraging the sequence modeling capabilities of the transformer architecture.

Sources: `doc/source/lfd/RofuncRL/DTrans.md`

## Adversarial Motion Priors (AMP)

AMP is a mixline reinforcement learning approach in RofuncRL that uses adversarial training to ensure that generated motions match the statistics of reference motion data. The key concept in AMP is to use a discriminator network that distinguishes between reference motions and policy-generated motions.

### AMP Component Architecture

```mermaid
graph TD
    subgraph "AMP Architecture"
        PolicyNetwork["Policy Network"]
        Discriminator["Motion Discriminator"]
        RewardFunction["Composite Reward"]
    end
    
    subgraph "Training Process"
        PolicyLoss["Policy Loss"]
        DiscriminatorLoss["Discriminator Loss"]
    end
    
    ReferenceMotions["Reference Motions"] -->|"trains"| Discriminator
    PolicyNetwork -->|"generates"| GeneratedMotions["Generated Motions"]
    GeneratedMotions -->|"evaluated by"| Discriminator
    Discriminator -->|"provides style reward"| RewardFunction
    TaskObjective["Task Objective"] -->|"provides task reward"| RewardFunction
    RewardFunction -->|"informs"| PolicyLoss
    
    PolicyLoss -->|"updates"| PolicyNetwork
    DiscriminatorLoss -->|"updates"| Discriminator
```

Sources: `doc/source/lfd/RofuncRL/index.rst`

## Adversarial Skill Embeddings (ASE)

ASE is a mixline reinforcement learning approach that extends AMP by organizing motion skills into a latent embedding space. This allows for more structured control over motion generation and skill transfer. Based on the configuration files, ASE is used primarily for humanoid control tasks, including:

- HumanoidASEGetupSwordShield - Getting up while holding a sword and shield
- HumanoidASEPerturbSwordShield - Handling perturbations while holding items
- HumanoidASEHeadingSwordShield - Moving in specific directions with equipped items

### ASE Task Configuration

ASE tasks use several key components configured in YAML files:

- PD (Proportional-Derivative) control for the humanoid
- Tracking of key body parts (hands, feet, and held items)
- Multi-step temporal observations
- Various initialization strategies (default, hybrid, recovery episodes)

```mermaid
graph TD
    subgraph "ASE Task Configuration"
        PDControl["pdControl: True"]
        ControlFreq["controlFrequencyInv: 2 (30Hz)"]
        KeyBodies["keyBodies: hands, feet, items"]
        ContactBodies["contactBodies: feet"]
        StateInit["stateInit: Hybrid/Default"]
        AMPObsSteps["numAMPObsSteps: 10"]
    end
    
    subgraph "Initialization Strategies"
        HybridInit["hybridInitProb: 0.5"]
        RecoveryEpisode["recoveryEpisodeProb: 0.2"]
        FallInit["fallInitProb: 0.1"]
    end
    
    StateInit --- HybridInit
    StateInit --- RecoveryEpisode
    StateInit --- FallInit
```

### ASE Algorithm Architecture

```mermaid
graph TD
    subgraph "ASE Components"
        SkillEncoder["Skill Encoder"]
        SkillDiscriminator["Skill Discriminator"]
        PolicyNetwork["Policy Network"]
        LatentSpace["Skill Latent Space"]
    end
    
    DemonstrationMotions["Demonstration Motions"] -->|"encoded into"| SkillEncoder
    SkillEncoder -->|"populates"| LatentSpace
    LatentSpace -->|"conditions"| PolicyNetwork
    PolicyNetwork -->|"generates actions"| GeneratedMotions["Generated Motions"]
    GeneratedMotions -->|"evaluated by"| SkillDiscriminator
    DemonstrationMotions -->|"compared with"| SkillDiscriminator
```

Sources: `rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml`, `rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml`, `rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml`

## Human-Humanoid Transfer (HOTU)

HOTU (Human-Humanoid Robots Cross-Embodiment Behavior-Skill Transfer) focuses on transferring human motion and skills to humanoid robots with different embodiments. It uses decomposed adversarial learning from demonstration to bridge the gap between human and robot capabilities.

While detailed implementation information is limited in the available documentation, HOTU builds on the adversarial learning approaches like AMP and ASE, but specifically targets cross-embodiment transfer between humans and robots.

Sources: `doc/source/lfd/RofuncRL/HOTU.md`

## Comparison of Advanced Algorithms

The following table compares the key characteristics and use cases of the advanced RL algorithms in RofuncRL:

| Algorithm | Type | Key Characteristics | Primary Use Cases |
|-----------|------|---------------------|------------------|
| AMP | Mixline | Adversarial motion matching, task-oriented policy | Character animation, natural locomotion |
| ASE | Mixline | Skill embedding space, structured motion generation | Multi-skill tasks, motion style transfer |
| DTrans/ODTrans | Offline/Mixline | Transformer-based sequence modeling | Long-horizon sequential tasks |
| HOTU | Mixline | Cross-embodiment transfer, decomposed adversarial learning | Human-to-robot skill transfer |

## Integration in RofuncRL Framework

These advanced algorithms are integrated into the RofuncRL framework, sharing the same trainer-agent-task architecture as the standard algorithms:

```mermaid
graph TB
    subgraph "RofuncRL Framework"
        subgraph "Advanced Algorithm Components"
            MixlineTrainers["Trainers (AMPTrainer, ASETrainer, etc.)"]
            MixlineAgents["Agents (AMPAgent, ASEAgent, etc.)"]
            Tasks["Tasks (Humanoid tasks, etc.)"]
            Models["Models (Actors, Critics, Discriminators)"]
        end
        
        MixlineTrainers -->|"trains"| MixlineAgents
        MixlineAgents -->|"act in"| Tasks
        MixlineAgents -->|"uses"| Models
        Tasks -->|"provides feedback to"| MixlineTrainers
    end
```

Sources: `doc/source/lfd/RofuncRL/index.rst`

## Summary

The advanced reinforcement learning algorithms in RofuncRL provide powerful approaches for combining demonstration data with online learning. These mixline approaches are particularly valuable for complex robotics tasks where pure online learning might be sample-inefficient, and pure offline learning might lack adaptability.

The implementation of AMP, ASE, DTrans/ODTrans, and HOTU within the consistent RofuncRL framework makes these advanced techniques accessible and compatible with the broader ecosystem of tools and utilities in the Rofunc repository.

Sources: `doc/source/lfd/RofuncRL/index.rst`, `doc/source/lfd/RofuncRL/DTrans.md`

---

