<!-- source: DeepWiki mcp.deepwiki.com · repo tigerneil/awesome-deep-rl · page 2 Deep Reinforcement Learning Taxonomy · fetched 2026-12-07 -->

# Deep Reinforcement Learning Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [content.md](content.md)

</details>



## Purpose and Scope

This document explains how deep reinforcement learning methods are categorized and organized within the Awesome Deep RL repository. The taxonomy serves as the foundational organizational structure that governs how algorithms, papers, and resources are classified across the repository's documentation system.

For detailed coverage of specific algorithm implementations, see [Key Algorithm Deep Dives](#3). For information about the repository's infrastructure and configuration, see [Supporting Infrastructure](#4).

## Taxonomic Organization Structure

The DRL taxonomy in this repository follows a hierarchical classification system based on algorithmic approaches and methodological distinctions. The primary categorization occurs in the main index files, with secondary organization handled through cross-references and thematic groupings.

```mermaid
graph TD
    subgraph "Primary Taxonomy Categories"
        VB["Value-Based Methods"]
        PG["Policy Gradient Methods"]
        AC["Actor-Critic Methods"]
        EX["Exploration Methods"]
        MB["Model-Based Methods"]
        MA["Multi-Agent Methods"]
        DT["Distributional Methods"]
        MT["Meta-Learning Methods"]
    end
    
    subgraph "Organizational Files"
        README["README.md"]
        CONTENT["content.md"]
        INDEX["index.html"]
    end
    
    subgraph "Algorithm Documentation"
        TRPO_DOC["TRPO.md"]
        ACER_DOC["ACER.md"]
        INCENTIVE_DOC["incentivizing.md"]
        DQN_DOC["DQN.md"]
        PPO_DOC["PPO.md"]
        OTHER_DOCS["Other Algorithm Files"]
    end
    
    README --> VB
    README --> PG
    README --> AC
    README --> EX
    README --> MB
    README --> MA
    README --> DT
    README --> MT
    
    CONTENT --> PG
    CONTENT --> AC
    CONTENT --> EX
    
    VB --> DQN_DOC
    PG --> TRPO_DOC
    PG --> PPO_DOC
    AC --> ACER_DOC
    EX --> INCENTIVE_DOC
    
    VB --> OTHER_DOCS
    PG --> OTHER_DOCS
    AC --> OTHER_DOCS
```

**Taxonomic Structure Overview**

Sources: [README.md:18-58](), [content.md:1-33]()

## Core Algorithmic Categories

### Value-Based Methods

Value-based approaches focus on learning value functions that estimate the expected return from states or state-action pairs. This category encompasses methods that derive policies from learned value estimates.

| Algorithm Family | Key Representatives | Documentation Files |
|------------------|-------------------|-------------------|
| Deep Q-Networks | DQN, Double DQN, Dueling DQN | `DQN.md`, `DDQN.md`, `Dueling.md` |
| Rainbow Variants | Rainbow, Prioritized Experience | `Rainbow.md`, `PER.md` |
| Structured Value Learning | TreeQN, Recurrent Value Functions | `RVF.md`, `SVRL.md` |
| Enhanced DQN | DQfD, Neural Episodic Control | `DQfD.md`, `NEC.md` |

Sources: [README.md:133-145]()

### Policy Gradient Methods

Policy gradient methods directly optimize parameterized policies using gradient-based approaches. These methods learn policies that maximize expected returns through direct policy search.

```mermaid
graph LR
    subgraph "Policy Gradient Taxonomy"
        PG_ROOT["Policy Gradient Methods"]
        BASIC_PG["Basic Policy Gradients"]
        TRUST_REGION["Trust Region Methods"]
        PROXIMAL["Proximal Methods"]
        ADVANCED_PG["Advanced Variants"]
    end
    
    subgraph "Algorithm Files"
        TRPO_FILE["TRPO.md"]
        PPO_FILE["PPO.md"]
        DEBP_FILE["DEBP.md"]
        QPROP_FILE["QPROP.md"]
        OVPG_FILE["OVPG.md"]
        PPG_FILE["PPG.md"]
    end
    
    PG_ROOT --> BASIC_PG
    PG_ROOT --> TRUST_REGION
    PG_ROOT --> PROXIMAL
    PG_ROOT --> ADVANCED_PG
    
    TRUST_REGION --> TRPO_FILE
    PROXIMAL --> PPO_FILE
    BASIC_PG --> DEBP_FILE
    ADVANCED_PG --> QPROP_FILE
    ADVANCED_PG --> OVPG_FILE
    ADVANCED_PG --> PPG_FILE
```

**Policy Gradient Method Classification**

Sources: [README.md:147-163](), [content.md:2-7]()

### Actor-Critic Methods

Actor-critic approaches combine value-based and policy-based methods, using a critic to estimate value functions and an actor to optimize policies. These methods bridge the gap between pure value-based and policy-based approaches.

| Method Type | Core Algorithms | Implementation Focus |
|-------------|----------------|-------------------|
| On-Policy Actor-Critic | UNREAL, REACTOR | Auxiliary tasks, sample efficiency |
| Off-Policy Actor-Critic | ACER, DDPG | Experience replay, continuous control |
| Distributed Actor-Critic | IMPALA, Geoff-PAC | Scalability, generalized off-policy |

Sources: [README.md:179-186](), [content.md:12-18]()

### Exploration Methods

Exploration techniques address the fundamental challenge of balancing exploration and exploitation in reinforcement learning. These methods enhance the discovery capabilities of RL agents.

```mermaid
graph TD
    subgraph "Exploration Strategy Categories"
        INTRINSIC["Intrinsic Motivation"]
        COUNT_BASED["Count-Based Methods"]
        UNCERTAINTY["Uncertainty-Based"]
        INFORMATION["Information-Theoretic"]
    end
    
    subgraph "Implementation Files"
        INCENTIVE["incentivizing.md"]
        NOISY["NoisyNet.md"]
        NDM["NDM.md"]
        PHIEB["PhiEB.md"]
        UBE["UBE.md"]
        EDDICT["EDDICT.md"]
    end
    
    INTRINSIC --> INCENTIVE
    UNCERTAINTY --> NOISY
    COUNT_BASED --> NDM
    COUNT_BASED --> PHIEB
    UNCERTAINTY --> UBE
    INFORMATION --> EDDICT
```

**Exploration Method Taxonomy**

Sources: [README.md:165-177](), [content.md:8-11]()

## Advanced Methodological Categories

### Multi-Agent Systems

Multi-agent reinforcement learning extends single-agent methods to environments with multiple learning agents. The taxonomy distinguishes between cooperative, competitive, and mixed-motive scenarios.

```mermaid
graph TB
    subgraph "Multi-Agent Categories"
        COOP["Cooperative Methods"]
        COMP["Competitive Methods"]
        MIXED["Mixed-Motive Methods"]
    end
    
    subgraph "Algorithmic Approaches"
        CENTRALIZED["Centralized Training"]
        DECENTRALIZED["Decentralized Execution"]
        FACTORIZATION["Value Factorization"]
        OPPONENT_MODEL["Opponent Modeling"]
    end
    
    subgraph "Key Algorithms"
        COMA_ALG["COMA.md"]
        MADDPG_ALG["MADDPG.md"]
        QMIX_ALG["QMIX"]
        NASH_ALG["NashDQN.md"]
        LOLA_ALG["LOLA.md"]
    end
    
    COOP --> CENTRALIZED
    MIXED --> DECENTRALIZED
    COMP --> OPPONENT_MODEL
    COOP --> FACTORIZATION
    
    CENTRALIZED --> COMA_ALG
    CENTRALIZED --> MADDPG_ALG
    FACTORIZATION --> QMIX_ALG
    OPPONENT_MODEL --> NASH_ALG
    OPPONENT_MODEL --> LOLA_ALG
```

**Multi-Agent RL Taxonomy Structure**

Sources: [README.md:234-251]()

### Distributional Reinforcement Learning

Distributional methods model the full distribution of returns rather than just expected values. This category represents a fundamental shift from scalar value estimation to distributional value learning.

| Distribution Type | Key Methods | Representation |
|------------------|-------------|----------------|
| Categorical | C51 | Fixed support points |
| Quantile-Based | QR-DQN, IQN | Quantile regression |
| Implicit | GAN Q-learning | Generative modeling |

Sources: [README.md:280-288]()

## File-Based Taxonomic Implementation

The taxonomy is implemented through a distributed file system where each algorithmic category corresponds to specific documentation files and cross-reference structures.

```mermaid
graph LR
    subgraph "Primary Index Files"
        README_MAIN["README.md:18-338"]
        CONTENT_FOCUSED["content.md:1-33"]
    end
    
    subgraph "Category Sections"
        VALUE_SECTION["README.md:133-145"]
        POLICY_SECTION["README.md:147-163"]
        ACTOR_SECTION["README.md:179-186"]
        EXPLORE_SECTION["README.md:165-177"]
        MULTI_SECTION["README.md:234-251"]
    end
    
    subgraph "Individual Algorithm Files"
        TRPO_MD["TRPO.md"]
        ACER_MD["ACER.md"]
        INCENTIVE_MD["incentivizing.md"]
        DQN_MD["DQN.md"]
        COMA_MD["COMA.md"]
    end
    
    README_MAIN --> VALUE_SECTION
    README_MAIN --> POLICY_SECTION
    README_MAIN --> ACTOR_SECTION
    README_MAIN --> EXPLORE_SECTION
    README_MAIN --> MULTI_SECTION
    
    VALUE_SECTION --> DQN_MD
    POLICY_SECTION --> TRPO_MD
    ACTOR_SECTION --> ACER_MD
    EXPLORE_SECTION --> INCENTIVE_MD
    MULTI_SECTION --> COMA_MD
    
    CONTENT_FOCUSED --> TRPO_MD
    CONTENT_FOCUSED --> ACER_MD
    CONTENT_FOCUSED --> INCENTIVE_MD
```

**File-Based Taxonomy Implementation**

Sources: [README.md:18-338](), [content.md:1-33]()

## Cross-Cutting Taxonomic Dimensions

Beyond the primary algorithmic categories, the taxonomy incorporates several cross-cutting dimensions that span multiple method types.

### Temporal Abstractions

Methods that incorporate temporal structure and hierarchical decision-making:

- **Hierarchical RL**: `HIRO.md`, `HAL.md`
- **Option Discovery**: `VALOR.md`, `LFOD.md`
- **Meta-Learning**: `MGRL.md`, `PEARL.md`, `ProMP.md`

### Learning Paradigms

Different approaches to the learning process itself:

- **Offline RL**: Dedicated section with specialized methods
- **Unsupervised RL**: Self-supervised and curiosity-driven approaches
- **Multi-task Learning**: `Distral.md`, `ZSTG.md`

### Application Domains

Taxonomic organization by application context:

- **Continuous Control**: DDPG family, MPO
- **Discrete Control**: DQN family, policy gradients
- **Safety-Critical**: Robust RL, verification methods

Sources: [README.md:116-127](), [README.md:260-264](), [README.md:294-297]()

## Taxonomic Evolution and Maintenance

The taxonomy evolves through regular updates that incorporate new algorithmic developments and research directions. The update process follows a structured approach:

1. **Quarterly Reviews**: Major taxonomic updates aligned with significant research developments
2. **Incremental Additions**: New algorithm documentation added to existing categories
3. **Cross-Reference Maintenance**: Links and relationships updated to maintain consistency

Recent taxonomic expansions include foundation policies (`HILP.md`) and enhanced exploration methods (`EDDICT.md`), demonstrating the taxonomy's adaptability to emerging research directions.

Sources: [README.md:3-10](), [README.md:79-86]()

---

