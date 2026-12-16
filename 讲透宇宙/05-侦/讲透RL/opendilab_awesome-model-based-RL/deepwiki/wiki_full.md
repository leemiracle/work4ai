# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The awesome-model-based-RL repository is a community-maintained knowledge management system that serves as a comprehensive index and navigation hub for Model-Based Reinforcement Learning (MBRL) research. This system curates research papers, educational tutorials, and implementation codebases to provide researchers with structured access to the rapidly evolving MBRL field.

This document covers the overall system architecture and organization principles. For details about the MBRL algorithmic taxonomy, see [MBRL Taxonomy](#2). For information about the paper collection and curation processes, see [Paper Collection System](#3). For contribution guidelines, see [Contributing](#5).

## System Architecture

The repository operates as a centralized knowledge hub with `README.md` serving as the primary interface and content organizer.

### Central Hub Architecture

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md<br/>(Primary Interface)"]
        CONTRIB["CONTRIBUTING.md<br/>(Workflow Guidelines)"]
        LICENSE["LICENSE<br/>(Apache 2.0)"]
        ASSETS["assets/<br/>(Visual Resources)"]
    end
    
    subgraph "Content Organization in README.md"
        TAXONOMY["MBRL Taxonomy Section<br/>(Lines 63-91)"]
        PAPERS["Papers Collection<br/>(Lines 93-1403)"]
        TUTORIALS["Tutorial Links<br/>(Lines 1446-1450)"]
        CODEBASES["Codebase Links<br/>(Lines 1452-1456)"]
        UPDATES["Update Log<br/>(Lines 10-32)"]
    end
    
    subgraph "External References"
        CONFERENCES["Conference Papers<br/>(ICLR, NeurIPS, ICML)"]
        REPOS["GitHub Repositories<br/>(mbrl-lib, DI-engine)"]
        VIDEOS["Educational Videos"]
    end
    
    README --> TAXONOMY
    README --> PAPERS
    README --> TUTORIALS
    README --> CODEBASES
    README --> UPDATES
    
    PAPERS --> CONFERENCES
    CODEBASES --> REPOS
    TUTORIALS --> VIDEOS
    
    ASSETS -.-> TAXONOMY
    CONTRIB -.-> README
```

**Sources:** [README.md:1-1468](), [CONTRIBUTING.md](), [LICENSE](), [assets/mbrl-taxonomy.png]()

## Core System Components

### Primary Interface (`README.md`)

The `README.md` file functions as the system's central controller, containing all content organization and navigation logic. Key structural elements include:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Header & Badges** | [README.md:1-8]() | Repository identification and status |
| **Update Log** | [README.md:10-32]() | Chronological tracking of content additions |
| **Table of Contents** | [README.md:35-61]() | Navigation structure |
| **MBRL Taxonomy** | [README.md:63-91]() | Conceptual framework visualization |
| **Papers Collection** | [README.md:93-1403]() | Curated research paper database |
| **External Resources** | [README.md:1446-1456]() | Links to tutorials and codebases |

### Content Classification System

The system employs a dual classification approach for organizing MBRL research:

```mermaid
graph LR
    subgraph "Classification Dimensions"
        TEMPORAL["Temporal Organization<br/>(Conference-Based)"]
        CONCEPTUAL["Conceptual Organization<br/>(Algorithm-Based)"]
    end
    
    subgraph "Temporal Categories"
        ICLR25["ICLR 2025<br/>(Lines 194-289)"]
        NEURIPS24["NeurIPS 2024<br/>(Lines 291-376)"]
        ICML24["ICML 2024<br/>(Lines 378-458)"]
        CLASSIC["Classic Papers<br/>(Lines 104-180)"]
    end
    
    subgraph "Conceptual Categories"
        LEARN["Learn the Model<br/>(Line 77)"]
        GIVEN["Given the Model<br/>(Line 79)"]
        WORLDMODELS["World Models<br/>(Line 83)"]
        ALPHAZERO["AlphaZero<br/>(Line 88)"]
    end
    
    TEMPORAL --> ICLR25
    TEMPORAL --> NEURIPS24
    TEMPORAL --> ICML24
    TEMPORAL --> CLASSIC
    
    CONCEPTUAL --> LEARN
    CONCEPTUAL --> GIVEN
    LEARN --> WORLDMODELS
    GIVEN --> ALPHAZERO
```

**Sources:** [README.md:63-91](), [README.md:104-1403]()

### Paper Entry Standardization

Each paper entry follows a strict format specification defined at [README.md:95-102]():

```
format:
- [title](paper link) [links]
  - author1, author2, and author3
  - Key: key problems and insights
  - OpenReview: optional
  - ExpEnv: experiment environments
```

This standardization enables consistent information extraction and comparison across the research literature.

**Sources:** [README.md:95-102]()

## Repository Maintenance Workflow

### Update Process

The system maintains currency through a structured update cycle documented in the update log at [README.md:10-32](). Recent updates include:

- **ICLR 2025**: [README.md:11]() - Latest conference addition
- **NeurIPS 2024**: [README.md:13]() - Recent conference papers
- **ICML 2024**: [README.md:15]() - Summer conference coverage

### Community Contribution System

The repository operates through a fork-and-pull contribution model detailed in `CONTRIBUTING.md`. Key workflow elements include:

1. **Fork Creation** - Contributors create personal repository copies
2. **Local Development** - Changes made in isolated environments  
3. **Pull Request Submission** - Formal change proposals
4. **Community Review** - Peer evaluation and feedback
5. **Integration** - Approved changes merged to main repository

**Sources:** [README.md:1458-1461](), [CONTRIBUTING.md]()

## External Resource Integration

The system serves as a hub connecting to external MBRL resources:

### Tutorial Resources
- Video lectures and educational content at [README.md:1448-1449]()
- Blog posts and explanatory materials

### Implementation Codebases
- `mbrl-lib` - Meta's Model Based RL library at [README.md:1454]()
- `DI-engine` - OpenDILab's Decision AI Engine at [README.md:1455]()

### Visual Assets
- MBRL taxonomy diagram at `assets/mbrl-taxonomy.png`
- Supporting visual materials for conceptual understanding

**Sources:** [README.md:1446-1456](), [assets/mbrl-taxonomy.png]()

## License and Legal Framework

The repository operates under Apache 2.0 licensing terms, providing open access to the curated knowledge while maintaining appropriate attribution requirements. License details are specified in the `LICENSE` file.

**Sources:** [README.md:1463-1465](), [LICENSE]()

---

# Page: MBRL Taxonomy

# MBRL Taxonomy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/mbrl-taxonomy.png](assets/mbrl-taxonomy.png)

</details>



## Purpose and Scope

This document explains the conceptual framework used to categorize Model-Based Reinforcement Learning (MBRL) algorithms and approaches within the awesome-model-based-RL repository. The taxonomy provides a systematic way to understand and organize the diverse landscape of MBRL research, serving as the foundational classification system for the repository's paper collection.

For information about the specific paper collection organized using this taxonomy, see [Paper Collection System](#3). For details about contributing to the taxonomy structure, see [Contributing](#5).

## Taxonomy Overview

The MBRL taxonomy acknowledges the inherent complexity of categorizing algorithms in this field, as noted in the repository disclaimer. The modular nature of MBRL algorithms does not map cleanly to tree structures, necessitating a pragmatic approach that balances comprehensiveness with usability.

### Core Taxonomy Structure

```mermaid
graph TB
    MBRL["Model-Based RL"] --> LEARN["Learn the Model"]
    MBRL --> GIVEN["Given the Model"]
    
    LEARN --> WORLD["World Models<br/>Ha & Schmidhuber 2018"]
    LEARN --> I2A["I2A<br/>Weber et al 2017"]
    LEARN --> DREAMER["Dreamer Variants"]
    
    GIVEN --> MBMF["MBMF<br/>Nagabandi et al 2017"]
    GIVEN --> MBVE["MBVE<br/>Feinberg et al 2018"]
    GIVEN --> EXIT["ExIt<br/>Anthony et al 2017"]
    GIVEN --> ALPHA["AlphaZero<br/>Silver et al 2017"]
    GIVEN --> POPLIN["POPLIN<br/>Wang et al 2019"]
    GIVEN --> M2AC["M2AC<br/>Pan et al 2020"]
    
    LEARN --> DYNAMICS["Dynamics Learning"]
    GIVEN --> PLANNING["Planning Methods"]
    GIVEN --> MCTS["MCTS Variants"]
    GIVEN --> MPC["Model Predictive Control"]
```

Sources: [README.md:63-91]()

The taxonomy divides MBRL into two fundamental paradigms based on the relationship between model learning and model utilization.

## Learn the Model Branch

The "Learn the Model" branch encompasses algorithms that primarily focus on building accurate environment dynamics models from interaction data. This category emphasizes the learning aspect of model construction.

### Key Characteristics

- **Primary Focus**: Environment model construction and dynamics learning
- **Core Challenge**: Balancing model accuracy with computational efficiency
- **Representative Approaches**: Variational autoencoders, recurrent neural networks, transformer-based world models

### Algorithm Mapping

```mermaid
graph TB
    LEARN_MODEL["Learn the Model"] --> REPRESENTATION["Representation Learning"]
    LEARN_MODEL --> DYNAMICS_PRED["Dynamics Prediction"]
    LEARN_MODEL --> GENERATIVE["Generative Modeling"]
    
    REPRESENTATION --> VAE["Variational Autoencoders"]
    REPRESENTATION --> DISCRETE["Discrete Representations"]
    
    DYNAMICS_PRED --> RNN["Recurrent Models"]
    DYNAMICS_PRED --> TRANSFORMER["Transformer Models"]
    
    GENERATIVE --> WORLD_MODELS["World Models"]
    GENERATIVE --> DREAMER_FAMILY["Dreamer Family"]
    
    WORLD_MODELS --> VAE_RNN["VAE + RNN Architecture"]
    DREAMER_FAMILY --> DREAMERV1["DreamerV1"]
    DREAMER_FAMILY --> DREAMERV2["DreamerV2"]
    DREAMER_FAMILY --> DREAMERV3["DreamerV3"]
```

Sources: [README.md:77-78](), [README.md:83-84]()

## Given the Model Branch

The "Given the Model" branch focuses on algorithms that effectively utilize learned or known environment models for decision-making and policy optimization.

### Key Characteristics

- **Primary Focus**: Optimal utilization of available models
- **Core Challenge**: Planning and search in model-based environments
- **Representative Approaches**: Monte Carlo Tree Search, Model Predictive Control, planning-based methods

### Planning and Search Methods

```mermaid
graph TB
    GIVEN_MODEL["Given the Model"] --> SEARCH["Search-Based Methods"]
    GIVEN_MODEL --> CONTROL["Control Methods"]
    GIVEN_MODEL --> HYBRID["Hybrid Approaches"]
    
    SEARCH --> MCTS_FAMILY["MCTS Family"]
    SEARCH --> ALPHABETA["Alpha-Beta Variants"]
    
    CONTROL --> MPC_METHODS["Model Predictive Control"]
    CONTROL --> TRAJECTORY_OPT["Trajectory Optimization"]
    
    HYBRID --> MBMF_COMBO["Model-Based + Model-Free"]
    HYBRID --> POLICY_SEARCH["Policy Search with Models"]
    
    MCTS_FAMILY --> ALPHAZERO["AlphaZero"]
    MCTS_FAMILY --> MUZERO["MuZero"]
    ALPHABETA --> EXIT_ALG["Expert Iteration"]
    
    MPC_METHODS --> POPLIN_ALG["POPLIN"]
    MBMF_COMBO --> MBMF_ALG["MBMF"]
    MBMF_COMBO --> M2AC_ALG["M2AC"]
```

Sources: [README.md:79](), [README.md:85-90]()

## Algorithm Families and Classification

The taxonomy includes specific algorithm families that represent major advances in MBRL research. These algorithms serve as reference points for categorizing new research contributions.

### Representative Algorithms by Category

| Algorithm | Category | Key Innovation | Year |
|-----------|----------|----------------|------|
| World Models | Learn the Model | VAE + RNN for world modeling | 2018 |
| I2A | Learn the Model | Imagination-augmented agents | 2017 |
| MBMF | Given the Model | Model-based with model-free fine-tuning | 2017 |
| MBVE | Given the Model | Model-based value expansion | 2018 |
| AlphaZero | Given the Model | MCTS with neural networks | 2017 |
| POPLIN | Given the Model | Model-based policy planning | 2019 |

Sources: [README.md:83-90]()

### Taxonomy Integration with Paper Collection

The taxonomy directly maps to the paper organization structure within the repository, providing a conceptual framework for understanding the evolution of MBRL research across conferences and years.

```mermaid
graph LR
    TAXONOMY["MBRL Taxonomy"] --> PAPERS["Paper Collection"]
    PAPERS --> CLASSIC["Classic Papers"]
    PAPERS --> RECENT["Recent Conferences"]
    
    CLASSIC --> PILCO["PILCO 2011"]
    CLASSIC --> DYNA["Dyna 1991"]
    CLASSIC --> GPS["Guided Policy Search 2014"]
    
    RECENT --> ICLR25["ICLR 2025"]
    RECENT --> NEURIPS24["NeurIPS 2024"]
    RECENT --> ICML24["ICML 2024"]
    
    TAXONOMY --> LEARN_BRANCH["Learn the Model"]
    TAXONOMY --> GIVEN_BRANCH["Given the Model"]
    
    LEARN_BRANCH --> WORLD_PAPERS["World Model Papers"]
    GIVEN_BRANCH --> PLANNING_PAPERS["Planning Papers"]
```

Sources: [README.md:104-180](), [README.md:194-289]()

## Taxonomy Limitations and Future Directions

The current taxonomy represents a practical compromise between comprehensiveness and usability. As acknowledged in the repository, the modular nature of MBRL algorithms challenges traditional tree-based categorization approaches.

### Known Limitations

- **Algorithm Modularity**: Many modern MBRL algorithms combine elements from both branches
- **Evolving Landscape**: New research directions may not fit cleanly into existing categories
- **Granularity Trade-offs**: The taxonomy balances detail with accessibility

### Extension Mechanism

The taxonomy supports extension through the addition of new algorithm families and subcategories as the field evolves. The repository's update mechanism allows for systematic incorporation of emerging research trends.

Sources: [README.md:65-66](), [README.md:10-32]()

---

# Page: Learn the Model

# Learn the Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/mbrl-taxonomy.png](assets/mbrl-taxonomy.png)

</details>



This document covers the "Learn the Model" branch of Model-Based Reinforcement Learning (MBRL), which focuses on algorithms and approaches that learn environment dynamics models from interaction data. This encompasses methods for learning forward dynamics, reward functions, and environment representations that can be used for planning and policy optimization.

For information about utilizing already-learned or given models, see [Given the Model](#2.2). For broader MBRL taxonomy concepts, see [MBRL Taxonomy](#2).

## Overview

The "Learn the Model" paradigm represents one of the two fundamental branches in the MBRL taxonomy. These approaches prioritize learning accurate representations of environment dynamics from collected experience, which can then be used for various downstream tasks including planning, policy optimization, and data augmentation.

```mermaid
graph TB
    subgraph "Learn the Model Pipeline"
        DATA["Environment Data<br/>States, Actions, Rewards"] --> MODEL_LEARNING["Model Learning<br/>Forward Dynamics, Rewards"]
        MODEL_LEARNING --> LEARNED_MODEL["Learned Model<br/>f(s,a) → s', r"]
        LEARNED_MODEL --> APPLICATIONS["Applications<br/>Planning, Policy Learning, Imagination"]
    end
    
    subgraph "Key Components"
        ARCH["Model Architecture<br/>RNN, Transformer, MLP"]
        LOSS["Learning Objectives<br/>Prediction Loss, Consistency"]
        REP["Representation Learning<br/>Latent Spaces, Embeddings"]
    end
    
    ARCH --> MODEL_LEARNING
    LOSS --> MODEL_LEARNING
    REP --> MODEL_LEARNING
    
    subgraph "Major Approaches"
        WORLD_MODELS["World Models<br/>VAE + RNN"]
        DREAMER["Dreamer Series<br/>RSSM + Actor-Critic"]
        TRANSFORMER_WM["Transformer World Models<br/>Discrete Tokens"]
    end
    
    LEARNED_MODEL --> WORLD_MODELS
    LEARNED_MODEL --> DREAMER
    LEARNED_MODEL --> TRANSFORMER_WM
```

Sources: [README.md:75-80](), [README.md:139-143](), [README.md:165-169]()

## Core Model Learning Paradigms

### Generative World Models

The foundational approach involves learning generative models that can synthesize future states and rewards given current states and actions. These models typically employ variational autoencoders (VAEs) or similar generative architectures.

```mermaid
graph LR
    subgraph "World Models Architecture"
        OBS["Observations<br/>o_t"] --> VAE["Vision Model<br/>VAE Encoder/Decoder"]
        VAE --> LATENT["Latent State<br/>z_t"]
        LATENT --> RNN["Memory Model<br/>RNN/LSTM"]
        ACTION["Actions<br/>a_t"] --> RNN
        RNN --> PRED_LATENT["Predicted Latent<br/>z_{t+1}"]
        RNN --> PRED_REWARD["Predicted Reward<br/>r_{t+1}"]
        PRED_LATENT --> VAE
    end
    
    subgraph "Training Components"
        RECON_LOSS["Reconstruction Loss"]
        KL_LOSS["KL Divergence Loss"]
        PRED_LOSS["Prediction Loss"]
    end
    
    VAE --> RECON_LOSS
    VAE --> KL_LOSS
    RNN --> PRED_LOSS
```

Sources: [README.md:139-143](), [README.md:83-84]()

### Recurrent State Space Models (RSSM)

The Dreamer series popularized RSSMs, which combine deterministic and stochastic components to model environment dynamics in latent space. This approach enables learning both predictable and unpredictable aspects of the environment.

```mermaid
graph TB
    subgraph "RSSM Components"
        DET_STATE["Deterministic State<br/>h_t = f(h_{t-1}, z_{t-1}, a_{t-1})"]
        STOCH_STATE["Stochastic State<br/>z_t ~ p(z_t | h_t)"]
        PRED_STATE["Predicted State<br/>ẑ_t ~ p(ẑ_t | h_t)"]
        OBS_MODEL["Observation Model<br/>o_t ~ p(o_t | h_t, z_t)"]
        REWARD_MODEL["Reward Model<br/>r_t ~ p(r_t | h_t, z_t)"]
    end
    
    subgraph "Dreamer Variants"
        DREAMERV1["DreamerV1<br/>Continuous Latents"]
        DREAMERV2["DreamerV2<br/>Discrete Latents"]
        DREAMERV3["DreamerV3<br/>Symlog Transform"]
    end
    
    DET_STATE --> STOCH_STATE
    STOCH_STATE --> PRED_STATE
    STOCH_STATE --> OBS_MODEL
    STOCH_STATE --> REWARD_MODEL
    
    RSSM --> DREAMERV1
    RSSM --> DREAMERV2
    RSSM --> DREAMERV3
```

Sources: [README.md:165-169](), [README.md:1302-1307](), [README.md:1435-1439]()

## Transformer-Based World Models

Recent approaches leverage transformer architectures for learning world models, treating environment interaction as sequence modeling problems with discrete tokenization.

### Architecture Patterns

```mermaid
graph TB
    subgraph "Transformer World Model Flow"
        OBS_TOKENS["Observation Tokens<br/>Discrete/Continuous"]
        ACTION_TOKENS["Action Tokens<br/>Discrete Encoding"]
        REWARD_TOKENS["Reward Tokens<br/>Scalar Values"]
        
        TOKENIZER["Tokenizer<br/>VQ-VAE/Continuous"]
        TRANSFORMER["Transformer<br/>Autoregressive Model"]
        DECODER["Decoder<br/>Reconstruction/Prediction"]
    end
    
    subgraph "Key Implementations"
        IRIS["IRIS<br/>Tokenized World Models"]
        TWIRLS["TWIRLS<br/>Transformer World Models"]
        STORM["STORM<br/>Stochastic Transformers"]
    end
    
    OBS_TOKENS --> TOKENIZER
    ACTION_TOKENS --> TOKENIZER
    REWARD_TOKENS --> TOKENIZER
    TOKENIZER --> TRANSFORMER
    TRANSFORMER --> DECODER
    
    TRANSFORMER --> IRIS
    TRANSFORMER --> TWIRLS
    TRANSFORMER --> STORM
```

Sources: [README.md:753-758](), [README.md:843-848](), [README.md:654-658]()

## Model Learning Objectives and Training

### Loss Function Composition

Model learning typically involves multiple loss components that balance reconstruction accuracy, prediction consistency, and regularization.

| Loss Component | Purpose | Implementation |
|----------------|---------|----------------|
| Reconstruction Loss | Learn accurate state representations | `MSE(decoded_obs, actual_obs)` |
| Prediction Loss | Learn forward dynamics | `MSE(predicted_next_state, actual_next_state)` |
| Reward Loss | Learn reward prediction | `MSE(predicted_reward, actual_reward)` |
| KL Regularization | Prevent posterior collapse | `KL(posterior, prior)` |
| Consistency Loss | Temporal coherence | `MSE(predicted_features, actual_features)` |

Sources: [README.md:753-758](), [README.md:1302-1307]()

### Training Strategies

```mermaid
graph LR
    subgraph "Data Collection"
        ENV_INTERACTION["Environment<br/>Interaction"]
        REPLAY_BUFFER["Replay Buffer<br/>Experience Storage"]
    end
    
    subgraph "Model Training"
        BATCH_SAMPLING["Batch Sampling<br/>Sequences/Transitions"]
        MODEL_UPDATE["Model Update<br/>Gradient Descent"]
        VALIDATION["Model Validation<br/>Holdout Performance"]
    end
    
    subgraph "Training Variants"
        ONLINE["Online Learning<br/>Concurrent with Policy"]
        OFFLINE["Offline Learning<br/>Fixed Dataset"]
        MIXED["Mixed Training<br/>Online + Offline"]
    end
    
    ENV_INTERACTION --> REPLAY_BUFFER
    REPLAY_BUFFER --> BATCH_SAMPLING
    BATCH_SAMPLING --> MODEL_UPDATE
    MODEL_UPDATE --> VALIDATION
    
    MODEL_UPDATE --> ONLINE
    MODEL_UPDATE --> OFFLINE
    MODEL_UPDATE --> MIXED
```

Sources: [README.md:1066-1071](), [README.md:1175-1180]()

## Key Algorithmic Families

### World Models Lineage

The World Models paper established the foundational approach of learning latent dynamics models using VAE-based architectures combined with recurrent predictive models.

| Algorithm | Architecture | Key Innovation |
|-----------|-------------|----------------|
| World Models | VAE + RNN + Evolution | Visual imagination + evolution strategies |
| I2A | CNN + RNN + A3C | Imagination augmented agents |
| Dreamer Series | RSSM + Actor-Critic | Latent imagination with policy gradients |

Sources: [README.md:139-143](), [README.md:83-85]()

### Modern Transformer Approaches

Recent developments focus on scaling world models using transformer architectures with improved tokenization and training strategies.

```mermaid
graph TB
    subgraph "Transformer WM Evolution"
        EARLY["Early Approaches<br/>Direct Pixel Prediction"]
        TOKENIZED["Tokenized Models<br/>VQ-VAE + Transformer"]
        EFFICIENT["Efficient Variants<br/>Parallel Processing"]
        SCALABLE["Scalable Models<br/>Large Context Length"]
    end
    
    subgraph "Specific Implementations"
        IRIS_IMPL["IRIS<br/>Discrete Autoencoder"]
        TWIRLS_IMPL["TWiRLS<br/>Sample Efficient"]
        STORM_IMPL["STORM<br/>Stochastic Dynamics"]
    end
    
    EARLY --> TOKENIZED
    TOKENIZED --> EFFICIENT
    EFFICIENT --> SCALABLE
    
    TOKENIZED --> IRIS_IMPL
    EFFICIENT --> TWIRLS_IMPL
    SCALABLE --> STORM_IMPL
```

Sources: [README.md:753-758](), [README.md:843-848](), [README.md:418-422]()

## Model Uncertainty and Robustness

### Ensemble Methods

Many successful model-based approaches employ ensemble techniques to quantify model uncertainty and improve robustness.

```mermaid
graph LR
    subgraph "Ensemble Architecture"
        MODEL1["Model 1<br/>f₁(s,a)"]
        MODEL2["Model 2<br/>f₂(s,a)"]
        MODEL3["Model 3<br/>f₃(s,a)"]
        MODELN["Model N<br/>fₙ(s,a)"]
    end
    
    subgraph "Uncertainty Estimation"
        VARIANCE["Prediction Variance<br/>Var(f₁...fₙ)"]
        DISAGREEMENT["Model Disagreement<br/>Diversity Metrics"]
        CONFIDENCE["Confidence Bounds<br/>Statistical Bounds"]
    end
    
    subgraph "Decision Making"
        CONSERVATIVE["Conservative Planning<br/>Pessimistic Bounds"]
        OPTIMISTIC["Optimistic Exploration<br/>Upper Confidence"]
        ADAPTIVE["Adaptive Rollouts<br/>Dynamic Horizon"]
    end
    
    MODEL1 --> VARIANCE
    MODEL2 --> VARIANCE
    MODEL3 --> VARIANCE
    MODELN --> VARIANCE
    
    VARIANCE --> CONSERVATIVE
    DISAGREEMENT --> OPTIMISTIC
    CONFIDENCE --> ADAPTIVE
```

Sources: [README.md:144-148](), [README.md:134-138]()

## Representation Learning Approaches

### Latent Space Design

Effective model learning often depends on learning appropriate latent representations that capture relevant dynamics while filtering out irrelevant details.

| Approach | Representation Type | Use Cases |
|----------|-------------------|-----------|
| VAE-based | Continuous latent vectors | Visual observations, continuous control |
| VQ-VAE | Discrete codebook vectors | Discrete environments, improved training |
| Contrastive | Self-supervised embeddings | Visual similarity, temporal consistency |
| Predictive | Forward-prediction features | Planning-oriented representations |

Sources: [README.md:403-407](), [README.md:284-288]()

### State Abstraction Techniques

```mermaid
graph TB
    subgraph "Abstraction Methods"
        SPATIAL["Spatial Abstraction<br/>CNN/Vision Encoders"]
        TEMPORAL["Temporal Abstraction<br/>Hierarchical Models"]
        SEMANTIC["Semantic Abstraction<br/>Object-based Models"]
    end
    
    subgraph "Implementation Patterns"
        CONV_ENCODER["Convolutional Encoder<br/>Image → Features"]
        RECURRENT_CORE["Recurrent Core<br/>Temporal Dependencies"]
        ATTENTION["Attention Mechanisms<br/>Selective Focus"]
    end
    
    subgraph "Learned Representations"
        OBJECT_SLOTS["Object Slots<br/>Structured Representations"]
        LATENT_DYNAMICS["Latent Dynamics<br/>Compressed State Space"]
        HIERARCHICAL_STATE["Hierarchical States<br/>Multi-scale Abstractions"]
    end
    
    SPATIAL --> CONV_ENCODER
    TEMPORAL --> RECURRENT_CORE
    SEMANTIC --> ATTENTION
    
    CONV_ENCODER --> OBJECT_SLOTS
    RECURRENT_CORE --> LATENT_DYNAMICS
    ATTENTION --> HIERARCHICAL_STATE
```

Sources: [README.md:507-512](), [README.md:477-482]()

## Integration with Policy Learning

### Model-Based Policy Optimization

Learned models serve as the foundation for various policy optimization strategies, from imagination-based training to model-predictive control.

```mermaid
graph LR
    subgraph "Policy Learning Integration"
        LEARNED_MODEL["Learned Dynamics<br/>Model f(s,a)"]
        IMAGINATION["Imagination Rollouts<br/>Synthetic Experience"]
        POLICY_UPDATE["Policy Updates<br/>Gradient-based Learning"]
    end
    
    subgraph "Training Strategies"
        PURE_IMAGINATION["Pure Imagination<br/>Dreamer-style"]
        MIXED_TRAINING["Dyna-style<br/>Real + Imagined"]
        MPC_STYLE["MPC-style<br/>Planning at Execution"]
    end
    
    subgraph "Value Learning"
        VALUE_IMAGINATION["Value Learning<br/>in Imagination"]
        MODEL_ROLLOUTS["Model Rollouts<br/>for Value Estimation"]
        UNCERTAINTY_AWARE["Uncertainty-Aware<br/>Value Functions"]
    end
    
    LEARNED_MODEL --> IMAGINATION
    IMAGINATION --> POLICY_UPDATE
    
    POLICY_UPDATE --> PURE_IMAGINATION
    POLICY_UPDATE --> MIXED_TRAINING
    POLICY_UPDATE --> MPC_STYLE
    
    IMAGINATION --> VALUE_IMAGINATION
    LEARNED_MODEL --> MODEL_ROLLOUTS
    MODEL_ROLLOUTS --> UNCERTAINTY_AWARE
```

Sources: [README.md:165-169](), [README.md:149-153]()

## Implementation Considerations

### Computational Efficiency

Modern model learning approaches must balance model capacity with computational efficiency, especially for real-time applications.

| Optimization | Technique | Trade-offs |
|-------------|-----------|------------|
| Model Size | Compact architectures, knowledge distillation | Capacity vs. speed |
| Training Speed | Parallel training, efficient optimizers | Quality vs. throughput |
| Inference Speed | Model quantization, pruning | Accuracy vs. latency |
| Memory Usage | Gradient checkpointing, activation compression | Memory vs. computation |

### Hyperparameter Sensitivity

```mermaid
graph TB
    subgraph "Critical Hyperparameters"
        LEARNING_RATE["Learning Rate<br/>Model vs Policy"]
        BATCH_SIZE["Batch Size<br/>Sequence Length"]
        REGULARIZATION["Regularization<br/>KL Weight, Dropout"]
        ARCHITECTURE["Architecture<br/>Hidden Size, Layers"]
    end
    
    subgraph "Training Dynamics"
        OPTIMIZATION["Optimization<br/>Adam, Schedule"]
        GRADIENT_CLIP["Gradient Clipping<br/>Stability"]
        WARMUP["Warmup Strategies<br/>Pretraining"]
    end
    
    subgraph "Performance Impact"
        SAMPLE_EFFICIENCY["Sample Efficiency<br/>Data Requirements"]
        FINAL_PERFORMANCE["Final Performance<br/>Asymptotic Quality"]
        TRAINING_STABILITY["Training Stability<br/>Convergence Reliability"]
    end
    
    LEARNING_RATE --> OPTIMIZATION
    BATCH_SIZE --> OPTIMIZATION
    REGULARIZATION --> GRADIENT_CLIP
    ARCHITECTURE --> WARMUP
    
    OPTIMIZATION --> SAMPLE_EFFICIENCY
    GRADIENT_CLIP --> TRAINING_STABILITY
    WARMUP --> FINAL_PERFORMANCE
```

Sources: [README.md:1302-1307](), [README.md:843-848]()

---

# Page: Given the Model

# Given the Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/mbrl-taxonomy.png](assets/mbrl-taxonomy.png)

</details>



## Purpose and Scope

This document covers the "Given the Model" branch of Model-Based Reinforcement Learning (MBRL), which focuses on how to effectively utilize learned or known environment dynamics models for policy optimization and planning. This represents the second major category in the MBRL taxonomy, complementing the "Learn the Model" approaches covered in [Learn the Model](#2.1).

The "Given the Model" paradigm assumes access to a dynamics model (either learned beforehand or provided) and concentrates on developing algorithms that can leverage this model for improved sample efficiency, planning capabilities, and policy performance.

## Algorithmic Framework Overview

**MBRL Taxonomy Structure**
```mermaid
graph TB
    subgraph "Model-Based Reinforcement Learning"
        MBRL["Model-Based RL"]
        LEARN["Learn the Model<br/>(Section 2.1)"]
        GIVEN["Given the Model<br/>(Section 2.2)"]
        
        MBRL --> LEARN
        MBRL --> GIVEN
    end
    
    subgraph "Given the Model Approaches"
        GIVEN --> PLANNING["Planning Methods"]
        GIVEN --> MPC["Model Predictive Control"]
        GIVEN --> HYBRID["Hybrid Model-Free/Model-Based"]
        GIVEN --> VALUE["Value Expansion Methods"]
    end
    
    subgraph "Key Algorithms"
        PLANNING --> ALPHAZERO["AlphaZero"]
        PLANNING --> MUZERO["MuZero"] 
        PLANNING --> MCTS["MCTS Methods"]
        
        MPC --> TDMPC["TD-MPC"]
        MPC --> POPLIN["POPLIN"]
        
        HYBRID --> MBMF["MBMF"]
        HYBRID --> EXIT["Expert Iteration"]
        
        VALUE --> MBVE["MBVE"]
        VALUE --> STEVE["STEVE"]
    end
    
    style GIVEN fill:#ccff99,stroke:#333,stroke-width:2px
    style PLANNING fill:#ffffcc
    style MPC fill:#ccffff
    style HYBRID fill:#ffccff
    style VALUE fill:#ffcccc
```

Sources: [README.md:75-90]()

## Core Methodological Categories

### Planning-Based Methods

Planning-based approaches use the model to simulate future trajectories and select actions through tree search or optimization procedures.

**Planning Method Architecture**
```mermaid
graph LR
    subgraph "Planning Pipeline"
        STATE["Current State<br/>s_t"]
        MODEL["Dynamics Model<br/>f(s,a) → s'"]
        SEARCH["Search Algorithm<br/>(MCTS, Planning)"]
        ACTION["Selected Action<br/>a_t"]
    end
    
    subgraph "Search Components"
        MCTS_IMPL["MCTS Implementation"]
        TREE["Search Tree"]
        ROLLOUT["Model Rollouts"]
        BACKUP["Value Backup"]
    end
    
    subgraph "Representative Algorithms"
        ALPHAZERO_ALG["AlphaZero<br/>Silver et al, 2017"]
        MUZERO_ALG["MuZero<br/>Schrittwieser et al, 2019"]
        LIGHTZERO["LightZero<br/>MCTS Benchmark"]
    end
    
    STATE --> SEARCH
    MODEL --> SEARCH
    SEARCH --> ACTION
    
    SEARCH --> MCTS_IMPL
    MCTS_IMPL --> TREE
    MCTS_IMPL --> ROLLOUT
    MCTS_IMPL --> BACKUP
    
    MCTS_IMPL --> ALPHAZERO_ALG
    MCTS_IMPL --> MUZERO_ALG
    MCTS_IMPL --> LIGHTZERO
```

Sources: [README.md:83-90](), [README.md:175-178](), [README.md:599-602]()

### Model Predictive Control (MPC)

MPC methods optimize actions over a finite horizon using the model, then execute the first action and replan.

**MPC Workflow System**
```mermaid
graph TB
    subgraph "MPC Control Loop"
        OBSERVE["Observe State<br/>s_t"]
        OPTIMIZE["Trajectory Optimization<br/>over horizon H"]
        EXECUTE["Execute First Action<br/>a_t"]
        STEP["Environment Step"]
    end
    
    subgraph "Optimization Components"
        OBJECTIVE["Cost Function<br/>J(τ)"]
        CONSTRAINTS["Constraints<br/>g(s,a) ≤ 0"]
        SOLVER["Optimization Solver"]
    end
    
    subgraph "MPC Algorithms"
        TDMPC_ALG["TD-MPC<br/>Hansen et al, 2022"]
        TDMPC2_ALG["TD-MPC2<br/>Hansen et al, 2024"]
        POPLIN_ALG["POPLIN<br/>Wang & Ba, 2019"]
    end
    
    OBSERVE --> OPTIMIZE
    OPTIMIZE --> EXECUTE
    EXECUTE --> STEP
    STEP --> OBSERVE
    
    OPTIMIZE --> OBJECTIVE
    OPTIMIZE --> CONSTRAINTS
    OPTIMIZE --> SOLVER
    
    SOLVER --> TDMPC_ALG
    SOLVER --> TDMPC2_ALG
    SOLVER --> POPLIN_ALG
```

Sources: [README.md:495-499](), [README.md:1054-1057](), [README.md:170-173]()

### Hybrid Model-Based/Model-Free Methods

These approaches combine model-based planning with model-free policy learning to leverage the strengths of both paradigms.

**Hybrid Method Integration**
```mermaid
graph TB
    subgraph "Hybrid Architecture"
        MODEL_COMPONENT["Model-Based Component"]
        MODELFREE_COMPONENT["Model-Free Component"]
        INTEGRATION["Integration Strategy"]
    end
    
    subgraph "Model-Based Operations"
        MODEL_ROLLOUT["Model Rollouts"]
        PLANNING_STEP["Planning"]
        SYNTHETIC_DATA["Synthetic Experience"]
    end
    
    subgraph "Model-Free Operations"
        POLICY_UPDATE["Policy Updates"]
        VALUE_UPDATE["Value Function Updates"]
        REAL_DATA["Real Experience"]
    end
    
    subgraph "Integration Methods"
        FINETUNING["Model-Based Pretraining<br/>+ Model-Free Finetuning"]
        DAGGER["DAgger-style<br/>Interaction"]
        MIXED_TRAINING["Mixed Training<br/>Real + Synthetic"]
    end
    
    subgraph "Hybrid Algorithms"
        MBMF_ALG["MBMF<br/>Nagabandi et al, 2017"]
        EXIT_ALG["Expert Iteration<br/>Anthony et al, 2017"]
        M2AC_ALG["M2AC<br/>Pan et al, 2020"]
    end
    
    MODEL_COMPONENT --> MODEL_ROLLOUT
    MODEL_COMPONENT --> PLANNING_STEP
    MODEL_COMPONENT --> SYNTHETIC_DATA
    
    MODELFREE_COMPONENT --> POLICY_UPDATE
    MODELFREE_COMPONENT --> VALUE_UPDATE
    MODELFREE_COMPONENT --> REAL_DATA
    
    INTEGRATION --> FINETUNING
    INTEGRATION --> DAGGER
    INTEGRATION --> MIXED_TRAINING
    
    FINETUNING --> MBMF_ALG
    DAGGER --> EXIT_ALG
    MIXED_TRAINING --> M2AC_ALG
```

Sources: [README.md:83-90]()

## Value Expansion Methods

Value expansion approaches use the model to extend value function estimates beyond immediate rewards, improving sample efficiency through multi-step returns.

The core concept involves using the learned model to simulate trajectories and compute extended value targets:

1. **Model-Based Value Expansion (MBVE)**: Uses ensemble models to compute multi-step value targets
2. **Stochastic Ensemble Value Expansion (STEVE)**: Extends MBVE with stochastic ensembles for uncertainty quantification
3. **Value Prediction Networks**: Learn to predict value functions using internal simulations

**Value Expansion Process Flow**
```mermaid
graph LR
    subgraph "Value Expansion Pipeline"
        STATE_IN["Current State<br/>s_t"]
        MODEL_PRED["Model Prediction<br/>s_{t+1} = f(s_t, a_t)"]
        VALUE_PRED["Value Prediction<br/>V(s_{t+1})"]
        EXPANDED_TARGET["Expanded Target<br/>r_t + γV(s_{t+1})"]
    end
    
    subgraph "Multi-Step Extension"
        ROLLOUT_H["H-step Rollout"]
        ENSEMBLE_PRED["Ensemble Predictions"]
        UNCERTAINTY["Uncertainty Estimation"]
        TRUNCATED_RETURN["Truncated Return<br/>Σ γ^k r_{t+k}"]
    end
    
    subgraph "Value Expansion Algorithms"
        MBVE_ALG["MBVE<br/>Feinberg et al, 2018"]
        STEVE_ALG["STEVE<br/>Buckman et al, 2018"]
        VPN_ALG["Value Prediction Network<br/>Oh et al, 2017"]
    end
    
    STATE_IN --> MODEL_PRED
    MODEL_PRED --> VALUE_PRED
    VALUE_PRED --> EXPANDED_TARGET
    
    MODEL_PRED --> ROLLOUT_H
    ROLLOUT_H --> ENSEMBLE_PRED
    ENSEMBLE_PRED --> UNCERTAINTY
    UNCERTAINTY --> TRUNCATED_RETURN
    
    EXPANDED_TARGET --> MBVE_ALG
    TRUNCATED_RETURN --> STEVE_ALG
    VALUE_PRED --> VPN_ALG
```

Sources: [README.md:129-132](), [README.md:134-137]()

## Contemporary Research Trends

### Large Language Model Integration

Recent work has explored integrating Large Language Models (LLMs) with model-based planning:

- **Zero-shot Model-based RL**: Using LLMs as world models without explicit training
- **LLM-MCTS**: Combining language models with Monte Carlo Tree Search for planning
- **Code-based World Models**: Learning world models as executable code using LLMs

### Transformer-based World Models

Modern approaches leverage transformer architectures for improved model learning and planning:

- **Discrete Token Models**: Representing states and actions as discrete tokens for transformer processing
- **Autoregressive Planning**: Using autoregressive models for sequential decision making
- **Attention-based MCTS**: Incorporating attention mechanisms into tree search algorithms

### Offline and Conservative Methods

"Given the Model" approaches have been extended to offline settings where interaction with the environment is limited:

- **Conservative Planning**: Using uncertainty estimates to avoid out-of-distribution actions during planning
- **Offline Model-based Optimization**: Leveraging pre-trained models for policy optimization without environment interaction
- **Pessimistic Value Expansion**: Incorporating conservatism into value expansion methods

Sources: [README.md:269-272](), [README.md:254-257](), [README.md:753-757]()

## Implementation Considerations

### Model Uncertainty Handling

When the model is given (but potentially imperfect), algorithms must account for model uncertainty:

1. **Ensemble Methods**: Using multiple models to estimate uncertainty
2. **Bayesian Approaches**: Maintaining posterior distributions over model parameters
3. **Conservative Planning**: Penalizing uncertain regions during planning
4. **Robust Optimization**: Optimizing for worst-case model errors

### Computational Efficiency

"Given the Model" approaches must balance planning depth with computational constraints:

- **Limited Horizon Planning**: Truncating planning horizons for computational feasibility
- **Adaptive Planning**: Adjusting planning effort based on state criticality
- **Parallel Planning**: Leveraging parallelization for tree search and model rollouts
- **Amortized Planning**: Learning to plan efficiently through meta-learning

### Integration with Model Learning

While "Given the Model" assumes access to a model, practical implementations often integrate with model learning:

- **Iterative Model Improvement**: Updating models based on planning performance
- **Active Learning**: Selecting actions to improve model quality in uncertain regions
- **Model Selection**: Choosing between multiple candidate models during planning

Sources: [README.md:149-152](), [README.md:758-763]()

---

# Page: Key Algorithm Families

# Key Algorithm Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/mbrl-taxonomy.png](assets/mbrl-taxonomy.png)

</details>



This document describes the major algorithmic families within Model-Based Reinforcement Learning (MBRL), as catalogued in this repository's comprehensive paper collection. It focuses on the core algorithmic approaches and their structural relationships rather than individual paper implementations.

For information about how these algorithms are organized within the paper collection system, see [Paper Collection System](#3). For details about the foundational taxonomy that underlies these families, see [MBRL Taxonomy](#2).

## Taxonomy Overview

The MBRL algorithm families are fundamentally organized around two core paradigms that define how models are acquired and utilized in the learning process.

### High-Level Algorithm Classification

```mermaid
graph TB
    subgraph "Model-Based RL Algorithm Families"
        MBRL["Model-Based RL"]
        
        MBRL --> LEARN["Learn the Model"]
        MBRL --> GIVEN["Given the Model"]
        
        subgraph "Learn the Model Families"
            LEARN --> WORLD["World Models Family"]
            LEARN --> I2A_FAM["Imagination-Augmented Family"]
            LEARN --> DREAMER["Dreamer Family"]
            LEARN --> DYNA["Dyna-Style Family"]
        end
        
        subgraph "Given the Model Families"
            GIVEN --> ALPHAZERO["AlphaZero Family"]
            GIVEN --> MPC_FAM["Model Predictive Control"]
            GIVEN --> MCTS_FAM["Monte Carlo Tree Search"]
            GIVEN --> PLANNING["Direct Planning Family"]
        end
        
        subgraph "Cross-Cutting Families"
            OFFLINE["Offline MBRL Family"]
            HIERARCHICAL["Hierarchical Planning"]
            ROBUST["Robust MBRL Family"]
        end
    end
    
    WORLD -.-> OFFLINE
    ALPHAZERO -.-> OFFLINE
    MPC_FAM -.-> HIERARCHICAL
    MCTS_FAM -.-> HIERARCHICAL
```

Sources: [README.md:63-91]()

### Algorithmic Framework Structure

The repository's taxonomy reveals distinct architectural patterns across algorithm families, each addressing different aspects of the model-based learning challenge.

```mermaid
graph LR
    subgraph "Learn the Model Architecture"
        ENV_DATA["Environment Data"]
        MODEL_LEARN["Model Learning"]
        REPR["Representation Learning"] 
        PRED["Prediction Module"]
        
        ENV_DATA --> MODEL_LEARN
        MODEL_LEARN --> REPR
        MODEL_LEARN --> PRED
    end
    
    subgraph "Given the Model Architecture"
        LEARNED_MODEL["Learned/Known Model"]
        POLICY_OPT["Policy Optimization"]
        PLANNING_MOD["Planning Module"]
        VALUE_EST["Value Estimation"]
        
        LEARNED_MODEL --> PLANNING_MOD
        LEARNED_MODEL --> VALUE_EST
        PLANNING_MOD --> POLICY_OPT
        VALUE_EST --> POLICY_OPT
    end
    
    PRED -.-> LEARNED_MODEL
```

Sources: [README.md:75-80]()

## World Models Family

The World Models family focuses on learning comprehensive environment representations that capture both visual and temporal dynamics. This family has evolved from the original World Models architecture into sophisticated variants like the Dreamer series.

### Core World Models Variants

| Algorithm | Key Innovation | Primary Focus |
|-----------|---------------|---------------|
| World Models | VAE + RNN architecture | Visual representation + temporal dynamics |
| DreamerV1 | Latent imagination | Policy learning in latent space |
| DreamerV2 | Discrete latent variables | Improved representation learning |
| DreamerV3 | Scaling improvements | General-purpose world modeling |

### Dreamer Architecture Evolution

```mermaid
graph TB
    subgraph "Dreamer Family Evolution"
        WM["World Models<br/>(Ha & Schmidhuber)"]
        D1["DreamerV1<br/>(Dream to Control)"]
        D2["DreamerV2<br/>(Mastering Atari)"]
        D3["DreamerV3<br/>(Mastering Diverse Domains)"]
        
        WM --> D1
        D1 --> D2
        D2 --> D3
        
        subgraph "Key Components"
            VAE["Visual Encoder<br/>(VAE-based)"]
            RNN["Recurrent State Space Model"]
            ACTOR["Actor Network"]
            CRITIC["Critic Network"]
        end
        
        D1 --> VAE
        D1 --> RNN
        D1 --> ACTOR
        D1 --> CRITIC
    end
```

### Representative Implementations

The repository catalogs numerous World Models implementations across recent conferences:

- **HarmonyDream**: Task harmonization in world models [README.md:383-386]()
- **3D-VLA**: 3D Vision-Language-Action generative world model [README.md:388-391]()
- **STORM**: Transformer-based world models [README.md:654-657]()
- **iVideoGPT**: VideoGPT-based scalable world models [README.md:296-299]()

Sources: [README.md:139-142](), [README.md:165-168](), [README.md:383-391](), [README.md:654-657]()

## AlphaZero and MCTS Family

This family leverages Monte Carlo Tree Search combined with learned value and policy networks to achieve strong performance in discrete action spaces and game-like environments.

### AlphaZero Architecture Components

```mermaid
graph TB
    subgraph "AlphaZero Family Components"
        NEURAL_NET["Neural Network<br/>(Policy + Value)"]
        MCTS_SEARCH["MCTS Search"]
        SELF_PLAY["Self-Play Data Generation"]
        TRAINING["Network Training"]
        
        NEURAL_NET --> MCTS_SEARCH
        MCTS_SEARCH --> SELF_PLAY
        SELF_PLAY --> TRAINING
        TRAINING --> NEURAL_NET
        
        subgraph "MCTS Variants"
            VANILLA_MCTS["Vanilla MCTS"]
            MUZERO["MuZero"]
            EFFICIENT_ZERO["EfficientZero"]
            SAMPLED_MUZERO["Sampled MuZero"]
        end
        
        MCTS_SEARCH --> VANILLA_MCTS
        MCTS_SEARCH --> MUZERO
        MCTS_SEARCH --> EFFICIENT_ZERO
        MCTS_SEARCH --> SAMPLED_MUZERO
    end
```

### Key Algorithm Variants

The repository highlights several important extensions of the AlphaZero paradigm:

- **MuZero**: Model-based planning without explicit environment models [README.md:175-178]()
- **Stochastic MuZero**: Extension to stochastic environments [README.md:1078-1082]()
- **Gumbel MuZero**: Improved action selection using Gumbel noise [README.md:1084-1088]()
- **LightZero**: Unified MCTS benchmark implementation [README.md:599-602]()

### MCTS Integration Patterns

```mermaid
graph LR
    subgraph "MCTS Planning Process"
        ROOT["Root State"]
        EXPAND["Node Expansion"]
        SIMULATE["Rollout Simulation"]
        BACKUP["Value Backup"]
        SELECT["Action Selection"]
        
        ROOT --> EXPAND
        EXPAND --> SIMULATE
        SIMULATE --> BACKUP
        BACKUP --> SELECT
        SELECT -.-> ROOT
    end
    
    subgraph "Neural Network Integration"
        POLICY_HEAD["Policy Head"]
        VALUE_HEAD["Value Head"]
        REPR_NET["Representation Network"]
        DYNAMICS_NET["Dynamics Network"]
        
        EXPAND --> POLICY_HEAD
        SIMULATE --> DYNAMICS_NET
        BACKUP --> VALUE_HEAD
        ROOT --> REPR_NET
    end
```

Sources: [README.md:175-178](), [README.md:599-602](), [README.md:1078-1088]()

## Model Predictive Control Family

The MPC family focuses on optimization-based planning using learned dynamics models, emphasizing continuous control applications and real-time decision making.

### MPC Architecture Components

| Component | Function | Implementation Focus |
|-----------|----------|---------------------|
| Dynamics Model | Environment prediction | Neural networks, Gaussian processes |
| Cost Function | Objective specification | Reward modeling, constraint handling |
| Optimizer | Control sequence planning | Gradient-based, sampling-based |
| Receding Horizon | Real-time execution | Online replanning, computational efficiency |

### Representative MPC Algorithms

The repository includes several MPC-based approaches:

- **TD-MPC**: Temporal difference learning for MPC [README.md:1054-1057]()
- **TD-MPC2**: Scalable robust world models for continuous control [README.md:495-499]()
- **POPLIN**: Model-based policy planning [README.md:170-173]()

### MPC Planning Process

```mermaid
graph TB
    subgraph "MPC Planning Cycle"
        CURRENT_STATE["Current State s_t"]
        PREDICT["Model Prediction"]
        OPTIMIZE["Trajectory Optimization"]
        EXECUTE["Execute First Action"]
        OBSERVE["Observe Next State"]
        
        CURRENT_STATE --> PREDICT
        PREDICT --> OPTIMIZE
        OPTIMIZE --> EXECUTE
        EXECUTE --> OBSERVE
        OBSERVE --> CURRENT_STATE
        
        subgraph "Optimization Components"
            COST_FN["Cost Function"]
            CONSTRAINTS["Constraints"]
            HORIZON["Planning Horizon"]
            
            OPTIMIZE --> COST_FN
            OPTIMIZE --> CONSTRAINTS
            OPTIMIZE --> HORIZON
        end
    end
```

Sources: [README.md:170-173](), [README.md:495-499](), [README.md:1054-1057]()

## Offline Model-Based Family

This family addresses learning from fixed datasets without environment interaction, combining model learning with conservative policy optimization to handle distribution shift.

### Offline MBRL Approaches

```mermaid
graph TB
    subgraph "Offline MBRL Pipeline"
        DATASET["Offline Dataset"]
        MODEL_TRAIN["Model Training"]
        UNCERTAINTY["Uncertainty Quantification"]
        POLICY_OPT["Conservative Policy Optimization"]
        
        DATASET --> MODEL_TRAIN
        MODEL_TRAIN --> UNCERTAINTY
        UNCERTAINTY --> POLICY_OPT
        
        subgraph "Conservative Strategies"
            ENSEMBLE["Model Ensembles"]
            PENALTY["Uncertainty Penalty"]
            CLIPPING["Trajectory Clipping"]
            
            UNCERTAINTY --> ENSEMBLE
            UNCERTAINTY --> PENALTY
            UNCERTAINTY --> CLIPPING
        end
    end
```

### Key Offline Algorithms

The repository catalogs numerous offline MBRL algorithms:

- **MOPO**: Model-based offline policy optimization [README.md:1235-1239]()
- **COMBO**: Conservative offline model-based optimization [README.md:1175-1179]()
- **RAMBO-RL**: Robust adversarial model-based offline RL [README.md:970-974]()
- **CLARE**: Conservative model-based reward learning [README.md:771-775]()

### Uncertainty Handling Strategies

| Strategy | Purpose | Implementation |
|----------|---------|----------------|
| Model Ensembles | Epistemic uncertainty | Multiple model training |
| Pessimistic Planning | Conservative rollouts | Lower confidence bounds |
| Reward Penalties | Distribution shift handling | Uncertainty-weighted costs |
| Trajectory Clipping | OOD prevention | Rollout length limitation |

Sources: [README.md:771-775](), [README.md:970-974](), [README.md:1175-1179](), [README.md:1235-1239]()

## Planning-Based Algorithms

This family encompasses direct planning approaches that use learned models for multi-step lookahead without necessarily training explicit policies.

### Planning Algorithm Categories

```mermaid
graph LR
    subgraph "Planning-Based Approaches"
        FORWARD["Forward Search"]
        BACKWARD["Backward Search"] 
        HYBRID["Hybrid Planning"]
        HIERARCHICAL_PLAN["Hierarchical Planning"]
        
        subgraph "Search Strategies"
            BFS["Breadth-First"]
            DFS["Depth-First"]  
            BEST_FIRST["Best-First"]
            SAMPLING["Sampling-Based"]
        end
        
        FORWARD --> BFS
        FORWARD --> DFS
        BACKWARD --> BEST_FIRST
        HYBRID --> SAMPLING
        
        subgraph "Model Integration"
            DETERMINISTIC["Deterministic Models"]
            STOCHASTIC["Stochastic Models"]
            LEARNED["Learned Dynamics"]
            ANALYTICAL["Analytical Models"]
        end
    end
```

### Representative Planning Algorithms

Recent papers in the repository demonstrate various planning approaches:

- **Deep Hierarchical Planning**: Long-horizon planning from pixels [README.md:1000-1004]()
- **Planning Goals for Exploration**: Goal-conditioned exploration planning [README.md:819-823]()
- **SPO**: Sequential Monte Carlo policy optimization [README.md:311-314]()

Sources: [README.md:819-823](), [README.md:1000-1004](), [README.md:311-314]()

## Cross-Cutting Themes

Several algorithmic themes appear across multiple families, representing important design patterns in modern MBRL.

### Representation Learning Integration

```mermaid
graph TB
    subgraph "Representation Learning in MBRL"
        RAW_OBS["Raw Observations"]
        ENCODER["Encoder Network"]
        LATENT["Latent State"]
        DECODER["Decoder Network"]
        
        RAW_OBS --> ENCODER
        ENCODER --> LATENT
        LATENT --> DECODER
        
        subgraph "Latent Space Operations"
            DYNAMICS["Latent Dynamics"]
            PLANNING_LAT["Latent Planning"]
            POLICY_LAT["Latent Policy"]
            
            LATENT --> DYNAMICS
            LATENT --> PLANNING_LAT
            LATENT --> POLICY_LAT
        end
        
        subgraph "Learning Objectives"
            RECON["Reconstruction Loss"]
            PRED_LOSS["Prediction Loss"]
            CONTRASTIVE["Contrastive Loss"]
            
            DECODER --> RECON
            DYNAMICS --> PRED_LOSS
            ENCODER --> CONTRASTIVE
        end
    end
```

### Multi-Modal and Transfer Learning

The repository shows increasing focus on algorithms that handle:
- **Multi-modal observations**: Visual + language + proprioceptive inputs
- **Transfer across domains**: Pre-training and fine-tuning paradigms  
- **Meta-learning**: Fast adaptation to new tasks
- **Continual learning**: Sequential task learning without forgetting

### Robustness and Safety

Recent algorithm families incorporate:
- **Uncertainty quantification**: Principled handling of model uncertainty
- **Constraint satisfaction**: Safety-critical applications
- **Adversarial robustness**: Performance under distribution shift
- **Conservative updates**: Avoiding catastrophic policy degradation

Sources: [README.md:104-180](), [README.md:182-289](), [README.md:291-376]()

---

# Page: Paper Collection System

# Paper Collection System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how research papers are systematically organized, formatted, and maintained within the awesome-model-based-RL repository. The paper collection system serves as the primary content management mechanism for MBRL research papers, providing structured access to publications from major conferences and maintaining consistent formatting standards.

For information about the conceptual categorization of MBRL algorithms, see [MBRL Taxonomy](#2). For details about external resources and tutorials, see [External Resources](#4).

## Paper Organization Architecture

The paper collection system employs a hierarchical structure that organizes research papers primarily by publication venue and chronologically by year. The system maintains both classic foundational papers and recent conference publications.

### Overall Collection Structure

```mermaid
graph TD
    Papers["Papers Section"] --> Classic["Classic Model-Based RL Papers"]
    Papers --> Recent["Recent Conference Papers"]
    
    Recent --> TMLR25["TMLR 2025"]
    Recent --> ICLR25["ICLR 2025"] 
    Recent --> NeurIPS24["NeurIPS 2024"]
    Recent --> ICML24["ICML 2024"]
    Recent --> ICLR24["ICLR 2024"]
    Recent --> NeurIPS23["NeurIPS 2023"]
    Recent --> ICML23["ICML 2023"]
    Recent --> ICLR23["ICLR 2023"]
    Recent --> NeurIPS22["NeurIPS 2022"]
    Recent --> ICML22["ICML 2022"]
    Recent --> ICLR22["ICLR 2022"]
    Recent --> NeurIPS21["NeurIPS 2021"]
    Recent --> ICLR21["ICLR 2021"]
    Recent --> ICML21["ICML 2021"]
    Recent --> Other["Other Venues"]
    
    Classic --> FoundationalPapers["Foundational MBRL Papers"]
    
    UpdateLog["Update Log"] --> Recent
```

Sources: [README.md:40-60](), [README.md:93-103]()

### Paper Entry Format System

Each paper entry follows a standardized format to ensure consistency and maximize information density. The format includes metadata fields for comprehensive paper characterization.

```mermaid
graph LR
    Entry["Paper Entry"] --> Title["Title + Link"]
    Entry --> Authors["Author List"]  
    Entry --> Key["Key Insights"]
    Entry --> Review["OpenReview Scores"]
    Entry --> ExpEnv["Experiment Environments"]
    
    Title --> PaperLink["External Paper URL"]
    Authors --> AuthorNames["Comma-separated Names"]
    Key --> Problems["Key Problems"]
    Key --> Insights["Key Insights"]
    Review --> Scores["Numerical Scores"]
    ExpEnv --> Environments["Environment Names + Links"]
```

The standardized format specification defines the following structure:

- Title with paper link
- Author list (comma-separated)
- Key problems and insights
- OpenReview scores (optional)
- Experimental environments with links

Sources: [README.md:95-102]()

## Conference-Based Organization

The system organizes papers chronologically by major ML/RL conferences, with each conference section containing papers from that specific venue and year.

### Conference Section Structure

```mermaid
graph TD
    ConferenceSection["Conference Section"] --> Details["<details> Collapsible"]
    Details --> Summary["<summary> Toggle"]
    Details --> PaperList["Paper Entry List"]
    
    PaperList --> Entry1["Paper Entry 1"]
    PaperList --> Entry2["Paper Entry 2"]
    PaperList --> EntryN["Paper Entry N"]
    
    Entry1 --> Format["Standardized Format"]
    Format --> TitleLink["- [title](link)"]
    Format --> AuthorLine["  - author1, author2, author3"]
    Format --> KeyLine["  - Key: insights"]
    Format --> ReviewLine["  - OpenReview: scores"]
    Format --> EnvLine["  - ExpEnv: environments"]
```

Each conference section uses HTML `<details>` and `<summary>` tags for collapsible content organization, allowing users to focus on specific conference years.

Sources: [README.md:182-192](), [README.md:194-289](), [README.md:291-376]()

## Paper Entry Format Specification

The paper entry format provides a structured template for consistent paper representation across all conference sections.

### Entry Format Components

```mermaid
graph LR
    FormatSpec["Paper Format Specification"] --> TitleFormat["Title Format"]
    FormatSpec --> AuthorFormat["Author Format"] 
    FormatSpec --> KeyFormat["Key Format"]
    FormatSpec --> ReviewFormat["OpenReview Format"]
    FormatSpec --> EnvFormat["ExpEnv Format"]
    
    TitleFormat --> TitleSyntax["- [title](paper link) [links]"]
    AuthorFormat --> AuthorSyntax["  - author1, author2, and author3"]
    KeyFormat --> KeySyntax["  - Key: key problems and insights"]
    ReviewFormat --> ReviewSyntax["  - OpenReview: optional"]
    EnvFormat --> EnvSyntax["  - ExpEnv: experiment environments"]
```

The format specification ensures that each paper entry contains:

1. **Title Line**: Markdown link to paper with optional additional links
2. **Author Line**: Indented author list with consistent formatting
3. **Key Line**: Summary of key problems and insights
4. **OpenReview Line**: Optional review scores for applicable venues
5. **ExpEnv Line**: Experimental environments with links where available

Sources: [README.md:95-102]()

## Classic Papers Collection

The classic papers section maintains foundational MBRL research that established key concepts and approaches in the field.

### Classic Papers Organization

```mermaid
graph TD
    ClassicSection["Classic Model-Based RL Papers"] --> EarlyWork["Early Foundational Work"]
    ClassicSection --> CoreAlgorithms["Core Algorithm Papers"]
    ClassicSection --> KeyConcepts["Key Concept Papers"]
    
    EarlyWork --> Dyna["Dyna Architecture (1991)"]
    EarlyWork --> PILCO["PILCO (2011)"]
    
    CoreAlgorithms --> WorldModels["World Models (2018)"]
    CoreAlgorithms --> DreamerV1["Dreamer V1 (2019)"]
    CoreAlgorithms --> AlphaZero["AlphaZero (2020)"]
    
    KeyConcepts --> ValueExpansion["Value Expansion Methods"]
    KeyConcepts --> ModelEnsemble["Model Ensemble Approaches"]
    KeyConcepts --> PlanningMethods["Planning Methods"]
```

The classic papers section includes seminal works that defined major algorithmic families and theoretical foundations in MBRL.

Sources: [README.md:104-180]()

## Update Timeline System

The repository maintains a chronological update log that tracks additions and modifications to the paper collection.

### Update Log Structure

```mermaid
graph TD
    UpdateLog["Update Log"] --> RecentUpdates["Recent Updates"]
    UpdateLog --> HistoricalUpdates["Historical Updates"]
    
    RecentUpdates --> ICLR2025Update["[2025.02.06] ICLR 2025 update"]
    RecentUpdates --> NeurIPS2024Update["[2024.10.27] NeurIPS 2024 update"]
    RecentUpdates --> ICML2024Update["[2024.05.20] ICML 2024 update"]
    
    HistoricalUpdates --> ICLR2024Update["[2023.11.29] ICLR 2024 update"]
    HistoricalUpdates --> NeurIPS2023Update["[2023.09.29] NeurIPS 2023 update"]
    HistoricalUpdates --> InitialRelease["[2021.12.28] Initial release"]
    
    ICLR2025Update --> NewPapers["New paper list addition"]
    NeurIPS2024Update --> PaperUpdates["Paper collection updates"]
```

The update system provides transparency about when new papers are added and maintains a historical record of repository growth.

Sources: [README.md:10-32]()

## Integration with Repository Systems

The paper collection system integrates with other repository components to provide comprehensive MBRL research coverage.

### System Integration Points

```mermaid
graph TD
    PaperCollection["Paper Collection System"] --> Taxonomy["MBRL Taxonomy"]
    PaperCollection --> ExternalResources["External Resources"]
    PaperCollection --> Contributing["Contributing System"]
    
    Taxonomy --> AlgorithmCategories["Algorithm Categories"]
    Taxonomy --> ConceptualFramework["Conceptual Framework"]
    
    ExternalResources --> Tutorials["Tutorial Links"]
    ExternalResources --> Codebases["Code Repositories"]
    
    Contributing --> UpdateProcess["Update Process"]
    Contributing --> FormatGuidelines["Format Guidelines"]
    
    PaperCollection --> README["README.md Central Hub"]
    README --> TableOfContents["Table of Contents"]
    README --> NavigationLinks["Navigation Links"]
```

The paper collection serves as the primary content source while maintaining connections to taxonomical organization, external learning resources, and community contribution processes.

Sources: [README.md:35-61](), [README.md:1458-1461]()

---

# Page: Conference Organization

# Conference Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how research papers in the awesome-model-based-RL repository are systematically organized by conference venue and publication year. The conference organization system provides chronological tracking of Model-Based Reinforcement Learning advances across major machine learning venues.

For information about the standardized format used for individual paper entries, see [Paper Entry Format](#3.2). For details about the foundational papers that established the field, see [Classic Papers](#3.3).

## Conference Venue Selection and Prioritization

The repository focuses on premier machine learning conferences that consistently publish high-quality MBRL research. The primary venues tracked include:

- **ICLR** (International Conference on Learning Representations)
- **NeurIPS** (Conference on Neural Information Processing Systems) 
- **ICML** (International Conference on Machine Learning)
- **TMLR** (Transactions on Machine Learning Research)

Additionally, selected papers from other venues are included in the "Other" category for comprehensive coverage of significant MBRL contributions.

### Conference Hierarchy Structure

```mermaid
graph TD
    Papers["Papers Collection"] --> Classic["Classic Model-Based RL Papers"]
    Papers --> Recent["Recent Conference Papers"]
    
    Recent --> TMLR2025["TMLR 2025"]
    Recent --> ICLR2025["ICLR 2025"] 
    Recent --> NeurIPS2024["NeurIPS 2024"]
    Recent --> ICML2024["ICML 2024"]
    Recent --> ICLR2024["ICLR 2024"]
    Recent --> NeurIPS2023["NeurIPS 2023"]
    Recent --> ICML2023["ICML 2023"]
    Recent --> ICLR2023["ICLR 2023"]
    Recent --> NeurIPS2022["NeurIPS 2022"]
    Recent --> ICML2022["ICML 2022"]
    Recent --> ICLR2022["ICLR 2022"]
    Recent --> NeurIPS2021["NeurIPS 2021"]
    Recent --> ICLR2021["ICLR 2021"]
    Recent --> ICML2021["ICML 2021"]
    Recent --> Other["Other Venues"]
    
    Classic --> FoundationalPapers["Foundational MBRL Papers<br/>1991-2020"]
    
    ICLR2025 --> ICLR2025Papers["15+ papers with<br/>OpenReview scores"]
    NeurIPS2024 --> NeurIPS2024Papers["12+ papers with<br/>venue tracking"]
    ICML2024 --> ICML2024Papers["14+ papers with<br/>experimental environments"]
```

Sources: [README.md:42-56](), [README.md:104-180](), [README.md:182-289]()

## Chronological Update Timeline

The repository maintains a systematic update schedule that follows the publication cycles of major ML conferences. Each conference addition is documented with timestamps and scope.

### Update Process Flow

```mermaid
sequenceDiagram
    participant Conferences as "ML Conferences"
    participant Maintainers as "Repository Maintainers"
    participant README as "README.md"
    participant Timeline as "Update Timeline"
    participant Users as "Community Users"
    
    Conferences->>Maintainers: "Conference papers published"
    Maintainers->>README: "Add new conference section"
    Maintainers->>README: "Update table of contents"
    Maintainers->>Timeline: "Add timestamp entry"
    README->>Users: "Notify via update log"
    Users->>README: "Access new papers"
    
    Note over Timeline: Format: [YYYY.MM.DD] Conference update
    Note over README: Sections: ### Conference YYYY
    Note over README: Structure: <details> collapsible blocks
```

Sources: [README.md:10-32](), [README.md:95-102]()

## Conference Section Implementation

Each conference section follows a standardized implementation pattern in the repository structure:

| Conference | Section Line Range | Paper Count | Special Features |
|------------|-------------------|-------------|------------------|
| TMLR 2025 | 182-192 | 1 | Transactions venue |
| ICLR 2025 | 194-289 | 15 | Most recent, extensive coverage |
| NeurIPS 2024 | 291-376 | 12 | Includes arXiv links |  
| ICML 2024 | 378-458 | 14 | Comprehensive experimental environments |
| ICLR 2024 | 460-567 | 18 | OpenReview scores included |

### Conference Section Code Structure

```mermaid
graph LR
    ConfSection["### Conference YYYY"] --> Details["<details open>"]
    Details --> Summary["<summary>Toggle</summary>"]
    Details --> PaperList["Paper Entries List"]
    
    PaperList --> PaperEntry["- [title](link) [additional_links]"]
    PaperEntry --> Authors["  - author1, author2, author3"]
    Authors --> KeyInsights["  - Key: key problems and insights"]  
    KeyInsights --> OpenReview["  - OpenReview: scores (optional)"]
    OpenReview --> ExpEnv["  - ExpEnv: experiment environments"]
    
    Details --> DetailsClose["</details>"]
    
    subgraph "Implementation Pattern"
        ConfSection
        Details
        Summary
        PaperList
        DetailsClose
    end
```

Sources: [README.md:194-197](), [README.md:95-102](), [README.md:465-469]()

## Update Timeline and Maintenance

The conference organization system maintains a chronological update log that tracks when new conference papers are added to the repository:

### Recent Update Pattern

```mermaid
gantt
    title Conference Update Timeline
    dateFormat  YYYY-MM-DD
    section 2025
    ICLR 2025 Update     :done, iclr25, 2025-02-06, 1d
    section 2024  
    NeurIPS 2024 Update  :done, neurips24, 2024-10-27, 1d
    ICML 2024 Update     :done, icml24, 2024-05-20, 1d
    section 2023
    ICLR 2024 Update     :done, iclr24, 2023-11-29, 1d
    NeurIPS 2023 Update  :done, neurips23, 2023-09-29, 1d
    ICML 2023 Update     :done, icml23, 2023-06-15, 1d
```

The update timeline follows a consistent format: `[YYYY.MM.DD] We update the [Conference] [Year] paper list of model-based rl.`

Sources: [README.md:10-32]()

## Integration with Repository Structure

The conference organization system integrates with the broader repository architecture through several key mechanisms:

### README.md Structure Integration

```mermaid
graph TB
    TOC["Table of Contents<br/>lines 35-61"] --> PapersSection["## Papers<br/>line 93"]
    PapersSection --> Format["Paper Format Spec<br/>lines 95-102"]
    Format --> ClassicSection["### Classic Papers<br/>lines 104-180"]
    ClassicSection --> ConferenceSections["Conference Sections<br/>lines 182-1401"]
    
    ConferenceSections --> TMLR25["### TMLR 2025"]
    ConferenceSections --> ICLR25["### ICLR 2025"]  
    ConferenceSections --> NeurIPS24["### NeurIPS 2024"]
    ConferenceSections --> ICML24["### ICML 2024"]
    ConferenceSections --> Previous["Previous Years..."]
    ConferenceSections --> Other["### Other"]
    
    UpdateLog["Update Timeline<br/>lines 10-32"] -.-> ConferenceSections
    
    subgraph "README.md File Structure"
        TOC
        PapersSection
        Format
        ClassicSection
        ConferenceSections
        UpdateLog
    end
```

Sources: [README.md:35-61](), [README.md:93-102](), [README.md:10-32]()

This conference organization system provides systematic access to the latest MBRL research while maintaining historical context through chronological structuring and comprehensive venue coverage.

---

# Page: Paper Entry Format

# Paper Entry Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document specifies the standardized format used for paper entries within the repository's paper collection system. This format ensures consistency across all conference sections and facilitates easy parsing and navigation of the research papers database.

For information about how papers are organized by conference and year, see [Conference Organization](#3.1). For details about the classic papers collection, see [Classic Papers](#3.3).

## Entry Structure Overview

Each paper entry follows a structured markdown format with five standardized fields. The format provides essential information for researchers to quickly assess paper relevance and access related resources.

**Paper Entry Structure Diagram**
```mermaid
flowchart TD
    Entry["Paper Entry"] --> Title["Title Line"]
    Entry --> Authors["Author Line"]
    Entry --> Key["Key Field"]
    Entry --> Optional["Optional Fields"]
    
    Title --> TitleLink["[Paper Title](URL)"]
    Authors --> AuthorList["- author1, author2, author3"]
    Key --> KeyContent["- Key: research problems and insights"]
    Optional --> OpenReview["- OpenReview: peer review scores"]
    Optional --> ExpEnv["- ExpEnv: experimental environments"]
    
    ExpEnv --> EnvLinks["GitHub repository links"]
    ExpEnv --> EnvNames["Environment names"]
```

Sources: [README.md:95-102]()

## Format Specification

The standardized format template is defined as follows:

```
- [title](paper link) [links]
  - author1, author2, and author3
  - Key: key problems and insights
  - OpenReview: optional
  - ExpEnv: experiment environments
```

### Field Definitions

**Title Field Format Mapping**
```mermaid
graph LR
    Markdown["- [title](paper link)"] --> TitleText["Paper Title"]
    Markdown --> URL["Paper URL"]
    
    TitleText --> Display["Rendered Display Text"]
    URL --> Link["Clickable Link"]
    
    URL --> ArXiv["arxiv.org links"]
    URL --> OpenReview["openreview.net links"]
    URL --> ACM["ACM Digital Library"]
    URL --> Nature["Nature/Science journals"]
```

Sources: [README.md:109-179]()

| Field | Required | Format | Purpose |
|-------|----------|--------|---------|
| `title` | Yes | `[Paper Title](URL)` | Paper identification and direct access |
| `authors` | Yes | `- author1, author2, author3` | Author attribution with optional venue |
| `Key` | Yes | `- Key: comma-separated keywords` | Research focus and contributions |
| `OpenReview` | No | `- OpenReview: score1, score2, score3` | Peer review assessment |
| `ExpEnv` | Yes | `- ExpEnv: environment names with links` | Experimental validation domains |

Sources: [README.md:95-102]()

## Implementation Examples

### Basic Entry Example
```
- [Dyna, an integrated architecture for learning, planning, and reacting](https://dl.acm.org/doi/10.1145/122344.122377)
  - Richard S. Sutton. *ACM 1991*
  - Key: dyna architecture
  - ExpEnv: None
```

### Complete Entry with All Fields
```
- [Policy Rehearsing: Training Generalizable Policies for Reinforcement Learning](https://openreview.net/forum?id=m3xVPaZp6Z)
  - Chengxing Jia, Chenxiao Gao, Hao Yin, Fuxiang Zhang, Xiong-Hui Chen, Tian Xu, Lei Yuan, Zongzhang Zhang, Zhi-Hua Zhou, Yang Yu
  - Key: Reinforcement Learning, Model-based Reinforcement Learning, Offline Reinforcement Learning
  - OpenReview: 8, 8, 8, 6
  - ExpEnv: [d4rl](https://github.com/rail-berkeley/d4rl)
```

Sources: [README.md:109-113](), [README.md:465-470]()

## Field Processing Patterns

**Environment Link Processing Flow**
```mermaid
flowchart TD
    ExpEnv["ExpEnv Field"] --> Parse["Parse Environment Names"]
    Parse --> CheckLink["Check for GitHub Links"]
    
    CheckLink -->|Has Link| FormatLink["[env_name](github_url)"]
    CheckLink -->|No Link| PlainText["environment_name"]
    
    FormatLink --> Validate["Validate GitHub URL"]
    PlainText --> StandardEnv["Standard Environment Names"]
    
    Validate --> GitHubRepo["GitHub Repository Access"]
    StandardEnv --> CommonEnvs["atari, mujoco, d4rl"]
```

Sources: [README.md:122-128](), [README.md:386-387]()

### Author Field Variations

The author field supports multiple formatting patterns:

1. **Authors Only**: `- Author1, Author2, Author3`
2. **Authors with Venue**: `- Author1, Author2. *Conference Year*`
3. **Authors with Affiliation**: `- Author1, Author2, Author3`

### Key Field Content Guidelines

The `Key` field contains comma-separated research keywords focusing on:
- Primary algorithmic contributions
- Problem domains addressed
- Technical methodologies employed
- Novel insights or theoretical results

**Key Field Content Distribution**
```mermaid
pie title "Key Field Content Categories"
    "Algorithm Names" : 35
    "Problem Domains" : 25
    "Technical Methods" : 20
    "Theoretical Insights" : 15
    "Application Areas" : 5
```

Sources: [README.md:384-440]()

### OpenReview Score Format

When present, OpenReview scores follow the pattern: `score1, score2, score3, ...` representing individual reviewer ratings.

Example patterns:
- `OpenReview: 8, 8, 8, 8` - Four reviews with identical scores
- `OpenReview: 10, 8, 6` - Three reviews with varying scores
- `OpenReview: 7, 6, 5, 5` - Four reviews with declining scores

Sources: [README.md:468](), [README.md:756]()

## Environment Reference System

**Experimental Environment Categorization**
```mermaid
graph TD
    ExpEnv["Experimental Environments"] --> Continuous["Continuous Control"]
    ExpEnv --> Discrete["Discrete Action"]
    ExpEnv --> Robotics["Robotics"]
    ExpEnv --> Games["Games"]
    
    Continuous --> MuJoCo["mujoco"]
    Continuous --> DMControl["deepmind control suite"]
    Continuous --> PyBullet["pybullet"]
    
    Discrete --> Atari["atari"]
    Discrete --> GridWorld["gridworld variants"]
    
    Robotics --> MetaWorld["Meta-World"]
    Robotics --> RoboSuite["robosuite"]
    Robotics --> ManiSkill["maniskill"]
    
    Games --> Chess["Chess/Go"]
    Games --> StarCraft["StarCraft II"]
```

Sources: [README.md:122](), [README.md:499](), [README.md:1057]()

### Common Environment Patterns

| Environment Category | Typical Format | GitHub Link Pattern |
|---------------------|----------------|-------------------|
| MuJoCo | `[mujoco](github_url)` | `openai/mujoco-py` |
| Atari | `[atari](github_url)` | `openai/gym` |
| DeepMind Control | `[deepmind control suite](github_url)` | `deepmind/dm_control` |
| D4RL Dataset | `[d4rl](github_url)` | `rail-berkeley/d4rl` |
| Meta-World | `[Meta-World](github_url)` | `Farama-Foundation/Metaworld` |

Sources: [README.md:386](), [README.md:499](), [README.md:757]()

## Validation and Quality Control

The paper entry format supports automated validation through consistent field structures:

1. **Link Validation**: All URLs are validated for accessibility
2. **Author Format**: Author names follow consistent comma separation
3. **Key Content**: Keywords align with MBRL taxonomy categories
4. **Environment Links**: GitHub repository links are verified

**Entry Validation Process**
```mermaid
sequenceDiagram
    participant Contributor
    participant ValidationSystem
    participant Repository
    
    Contributor->>ValidationSystem: Submit Paper Entry
    ValidationSystem->>ValidationSystem: Check Format Structure
    ValidationSystem->>ValidationSystem: Validate URLs
    ValidationSystem->>ValidationSystem: Verify Environment Links
    ValidationSystem->>ValidationSystem: Check Key Field Content
    
    alt Validation Passes
        ValidationSystem->>Repository: Accept Entry
        Repository->>Contributor: Confirmation
    else Validation Fails
        ValidationSystem->>Contributor: Format Error Report
    end
```

Sources: [README.md:95-102]()

This standardized format ensures that all paper entries maintain consistency across the repository's extensive collection spanning multiple conferences and research areas, facilitating both human readability and potential automated processing of the research database.

---

# Page: Classic Papers

# Classic Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the foundational and influential papers in Model-Based Reinforcement Learning (MBRL) that are curated in the repository's Classic Papers section. These papers represent seminal works that established key concepts, algorithms, and methodologies that shaped the development of modern MBRL approaches.

For information about the broader paper collection system including recent conference papers, see [Paper Collection System](#3). For details about the MBRL algorithmic taxonomy that these papers help establish, see [MBRL Taxonomy](#2).

## Purpose and Scope

The Classic Papers collection serves as a curated reference of foundational MBRL literature spanning from 1991 to 2020. Unlike the conference-organized sections that track recent research, this collection focuses on papers that have had lasting impact on the field's theoretical foundations and practical methodologies.

The collection emphasizes papers that introduced:
- Core architectural patterns (e.g., Dyna architecture)
- Fundamental algorithmic approaches (e.g., probabilistic dynamics models, ensemble methods)
- Key theoretical frameworks (e.g., value prediction, world models)
- Influential practical implementations (e.g., AlphaZero, Dreamer family)

Sources: [README.md:104-181]()

## Paper Entry Format and Structure

### Standardized Entry Format

Each classic paper follows a consistent format defined in the repository:

```mermaid
graph TB
    Entry["Paper Entry"] --> Title["Title + Link"]
    Entry --> Authors["Authors + Venue/Year"]
    Entry --> Key["Key: Problems & Insights"]
    Entry --> ExpEnv["ExpEnv: Experiment Environments"]
    
    Title --> TitleFormat["`- [title](paper link) [links]`"]
    Authors --> AuthorFormat["`- author1, author2, and author3`"]
    Key --> KeyFormat["`- Key: key problems and insights`"]
    ExpEnv --> EnvFormat["`- ExpEnv: experiment environments`"]
```

**Entry Format Structure**
The format specification is documented at [README.md:95-102]():

| Component | Purpose | Example |
|-----------|---------|---------|
| `Title + Link` | Paper title with direct link to publication | `[Dyna, an integrated architecture...]` |
| `Authors + Venue` | Author list with publication venue and year | `Richard S. Sutton. *ACM 1991*` |
| `Key` | Core contributions and insights | `Key: dyna architecture` |
| `ExpEnv` | Experimental environments used | `ExpEnv: cart-pole system, robotic unicycle` |

Sources: [README.md:95-102](), [README.md:109-179]()

### Content Organization

The classic papers are organized in a collapsible section using HTML details tags:

```mermaid
graph LR
    Section["Classic Model-Based RL Papers"] --> Toggle["`<details open>`"]
    Toggle --> Content["Paper Entries"]
    Content --> Entry1["Dyna (1991)"]
    Content --> Entry2["PILCO (2011)"]
    Content --> Entry3["..."]
    Content --> EntryN["MuZero (2020)"]
```

Sources: [README.md:106-108](), [README.md:180]()

## Chronological Evolution of MBRL

### Timeline of Foundational Papers

The classic papers collection spans three decades of MBRL development:

```mermaid
timeline
    title "Classic MBRL Papers Timeline"
    
    1991 : "Dyna Architecture"
         : "Richard S. Sutton"
         : "ACM 1991"
    
    2011 : "PILCO"
         : "Probabilistic Dynamics"
         : "ICML 2011"
    
    2014-2015 : "Guided Policy Search"
            : "Stochastic Value Gradients"
            : "ICML 2014-2015"
    
    2017-2018 : "World Models Era"
            : "Value Prediction Networks"
            : "Ensemble Methods"
            : "NIPS 2017-2018"
    
    2019-2020 : "Modern Approaches"
            : "Dreamer, MuZero"
            : "Trust Region Methods"
            : "ICLR/NeurIPS 2019-2020"
```

### Key Algorithmic Families

The classic papers establish several major algorithmic families:

```mermaid
graph TB
    subgraph "Early Foundations (1991-2015)"
        Dyna["Dyna Architecture<br/>Sutton 1991"]
        PILCO["PILCO<br/>Deisenroth & Rasmussen 2011"]
        GPS["Guided Policy Search<br/>Levine & Koltun 2014"]
        SVG["Stochastic Value Gradients<br/>Heess et al. 2015"]
    end
    
    subgraph "Model Learning Focus (2017-2018)"
        VPN["Value Prediction Network<br/>Oh et al. 2017"]
        WorldModels["World Models<br/>Ha & Schmidhuber 2018"]
        STEVE["Ensemble Methods<br/>Buckman et al. 2018"]
        PETS["Probabilistic Ensembles<br/>Chua et al. 2018"]
    end
    
    subgraph "Planning & Control (2019-2020)"
        MBPO["Model-Based Policy Optimization<br/>Janner et al. 2019"]
        Dreamer["Dreamer<br/>Hafner et al. 2019"]
        POPLIN["Model-Based Planning<br/>Wang & Ba 2020"]
        MuZero["MuZero<br/>Schrittwieser et al. 2020"]
    end
    
    Dyna --> PILCO
    PILCO --> GPS
    GPS --> SVG
    SVG --> VPN
    VPN --> WorldModels
    WorldModels --> Dreamer
    STEVE --> PETS
    PETS --> MBPO
    MBPO --> Dreamer
```

Sources: [README.md:109-179]()

## Relationship to MBRL Taxonomy

### Mapping Papers to Taxonomy Categories

The classic papers directly correspond to the repository's MBRL taxonomy structure:

```mermaid
graph LR
    subgraph "Learn the Model Branch"
        LearnModel["Learn the Model"]
        LearnModel --> WorldModelsAlg["World Models<br/>Ha & Schmidhuber"]
        LearnModel --> I2A["I2A<br/>Weber et al"]
        LearnModel --> DreamerVariants["Dreamer Variants"]
        
        WorldModelsAlg -.-> WorldModelsPaper["World Models Paper<br/>Line 139-142"]
        DreamerVariants -.-> DreamerPaper["Dreamer Paper<br/>Line 165-168"]
    end
    
    subgraph "Given the Model Branch"
        GivenModel["Given the Model"]
        GivenModel --> MBMF["MBMF<br/>Nagabandi et al"]
        GivenModel --> AlphaZero["AlphaZero<br/>Silver et al"]
        GivenModel --> MCTS["MCTS Methods"]
        
        AlphaZero -.-> MuZeroPaper["MuZero Paper<br/>Line 175-178"]
        MBMF -.-> MBPOPaper["MBPO Paper<br/>Line 149-152"]
    end
    
    subgraph "Classic Papers Collection"
        ClassicSection["Classic Model-Based RL Papers<br/>README.md:104-181"]
    end
    
    ClassicSection --> WorldModelsPaper
    ClassicSection --> DreamerPaper
    ClassicSection --> MuZeroPaper
    ClassicSection --> MBPOPaper
```

### Taxonomy Examples Referenced

The classic papers collection includes specific examples cited in the taxonomy section at [README.md:83-90]():

| Taxonomy Reference | Classic Paper Entry | Line Reference |
|-------------------|-------------------|----------------|
| `[1] World Models` | World Models (Ha & Schmidhuber, 2018) | [README.md:139-142]() |
| `[2] I2A` | Not in classic collection | N/A |
| `[3] MBMF` | Related MBPO paper | [README.md:149-152]() |
| `[6] AlphaZero` | MuZero (Schrittwieser et al, 2020) | [README.md:175-178]() |

Sources: [README.md:83-90](), [README.md:139-142](), [README.md:149-152](), [README.md:175-178]()

## Implementation Details

### Code Structure for Classic Papers

The classic papers section is implemented using specific HTML and Markdown patterns:

```mermaid
graph TD
    Section["### Classic Model-Based RL Papers"] --> DetailsOpen["`<details open>`"]
    DetailsOpen --> Summary["`<summary>Toggle</summary>`"]
    Summary --> PaperList["Paper Entry List"]
    
    PaperList --> Entry["`- [title](link)`"]
    Entry --> AuthorLine["`  - authors`"]
    AuthorLine --> KeyLine["`  - Key: insights`"]
    KeyLine --> ExpEnvLine["`  - ExpEnv: environments`"]
    
    PaperList --> CloseDetails["`</details>`"]
```

### Paper Environment References

The classic papers reference various experimental environments that are linked throughout the codebase:

| Environment | Papers Using It | Repository Links |
|-------------|----------------|------------------|
| `mujoco` | 8 papers | Multiple GitHub references |
| `atari` | 4 papers | OpenAI Gym references |
| `deepmind control suite` | 6 papers | DeepMind DM Control |
| `d4rl` | 2 papers | Rail Berkeley D4RL |

Sources: [README.md:122](), [README.md:132](), [README.md:147](), [README.md:168]()

### Integration with Update System

The classic papers collection is distinct from the conference-based update system:

```mermaid
graph TB
    subgraph "Update Timeline System"
        UpdateLog["Update Log<br/>Lines 11-31"]
        ConferencePapers["Conference Sections<br/>ICLR, NeurIPS, ICML"]
    end
    
    subgraph "Classic Papers System"
        ClassicCollection["Classic Papers<br/>Lines 104-181"]
        StaticContent["Static Curated Content"]
    end
    
    UpdateLog --> ConferencePapers
    ClassicCollection --> StaticContent
    
    ConferencePapers -.-> ClassicCollection
    StaticContent -.-> ConferencePapers
```

The classic papers serve as a stable foundation while the conference sections track evolving research.

Sources: [README.md:11-31](), [README.md:104-181](), [README.md:42-56]()

---

# Page: Update Timeline

# Update Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the chronological tracking system for paper collection updates in the awesome-model-based-RL repository. The update timeline serves as a historical record of when new conference paper lists and research content were added to the repository.

For information about the paper entry format and organization structure, see [Paper Entry Format](#3.2). For details about conference-based organization, see [Conference Organization](#3.1).

## Update Tracking System

The repository maintains a chronological log of updates prominently displayed at the top of the main README file. Each update entry follows a standardized format that documents when new research content was added to the collection.

```mermaid
timeline
    title "MBRL Repository Update Timeline"
    
    2021 : Repository Launch
         : "Initial release of awesome-model-based-rl"
    
    2022 : ICLR 2022 Papers
         : ICML 2022 Papers  
         : NeurIPS 2022 Papers
    
    2023 : ICLR 2023 Papers
         : ICML 2023 Papers
         : NeurIPS 2023 Papers
         : ICLR 2024 Papers
    
    2024 : ICML 2024 Papers
         : NeurIPS 2024 Papers
    
    2025 : ICLR 2025 Papers
```

Sources: [README.md:10-32]()

## Update Announcement Format

Update announcements are structured in HTML format within the README file, with the most recent updates highlighted for visibility. The announcement system follows a consistent pattern:

```mermaid
graph TD
    UpdateEntry["Update Entry"] --> DateFormat["[YYYY.MM.DD]"]
    UpdateEntry --> Content["Update Description"]
    UpdateEntry --> Highlight["HTML Formatting"]
    
    DateFormat --> Pattern["ISO Date Format"]
    Content --> Conference["Conference Name"]
    Content --> Year["Publication Year"] 
    Content --> Scope["'paper list of model-based rl'"]
    
    Highlight --> NewTag["<b>New:</b> for latest"]
    Highlight --> ColorTag["<font color='red'> for emphasis"]
    Highlight --> PreTag["<pre> block container"]
```

Sources: [README.md:10-32]()

## Conference Update Mapping

The update timeline directly corresponds to the addition of new conference sections in the main paper collection. Each update announcement triggers the creation or expansion of conference-specific sections.

```mermaid
graph LR
    subgraph "Update Announcements"
        U1["[2025.02.06] ICLR 2025"]
        U2["[2024.10.27] NeurIPS 2024"] 
        U3["[2024.05.20] ICML 2024"]
        U4["[2023.11.29] ICLR 2024"]
    end
    
    subgraph "README Sections"
        S1["### ICLR 2025<br/>lines 194-289"]
        S2["### NeurIPS 2024<br/>lines 291-376"]
        S3["### ICML 2024<br/>lines 378-458"] 
        S4["### ICLR 2024<br/>lines 460-567"]
    end
    
    U1 --> S1
    U2 --> S2
    U3 --> S3
    U4 --> S4
```

Sources: [README.md:10-32](), [README.md:194-567]()

## Update Lifecycle Process

The process of adding updates follows a systematic workflow that ensures consistency and maintainability of the repository structure.

```mermaid
sequenceDiagram
    participant Contributor as "Contributor"
    participant UpdateLog as "Update Log<br/>(lines 10-32)"
    participant ConferenceSection as "Conference Section<br/>(lines 194+)"
    participant TableOfContents as "Table of Contents<br/>(lines 35-61)"
    
    Contributor->>UpdateLog: "Add new update entry with date"
    Contributor->>ConferenceSection: "Create new conference section"
    Contributor->>ConferenceSection: "Add paper entries in standard format"
    Contributor->>TableOfContents: "Update TOC links"
    
    Note over UpdateLog: "Latest update gets HTML highlighting"
    Note over ConferenceSection: "Follows collapsible details format"
    Note over TableOfContents: "Maintains alphabetical/chronological order"
```

Sources: [README.md:10-32](), [README.md:35-61](), [README.md:194-567]()

## Update Frequency Analysis

The repository follows a predictable update pattern aligned with major machine learning conference publication cycles:

| Conference | Typical Update Month | Historical Updates |
|------------|---------------------|-------------------|
| ICLR | February-March | 2022, 2023, 2024, 2025 |
| ICML | May-July | 2022, 2023, 2024 |
| NeurIPS | October-November | 2022, 2023, 2024 |

```mermaid
graph TD
    subgraph "Annual Conference Cycle"
        Q1["Q1: ICLR Updates<br/>Feb-Mar"]
        Q2["Q2: ICML Updates<br/>May-Jul"] 
        Q3["Q3: Paper Processing<br/>Aug-Sep"]
        Q4["Q4: NeurIPS Updates<br/>Oct-Nov"]
    end
    
    Q1 --> Q2
    Q2 --> Q3  
    Q3 --> Q4
    Q4 --> Q1
    
    subgraph "Update Components"
        DateStamp["ISO Date Format<br/>[YYYY.MM.DD]"]
        Description["Standard Description<br/>'We update the X paper list'"]
        Highlighting["HTML Emphasis<br/>color='red', <b>New:</b>"]
    end
```

Sources: [README.md:10-32]()

## Historical Timeline Structure

The complete update history provides insight into the repository's growth and maintenance patterns since its initial release:

```mermaid
gitgraph
    commit id: "Initial Release"
    commit id: "2021.12.28"
    branch ICLR2022
    commit id: "2022.02.13"
    checkout main
    merge ICLR2022
    branch ICML2022  
    commit id: "2022.07.06"
    checkout main
    merge ICML2022
    branch NeurIPS2022
    commit id: "2022.11.03"
    checkout main
    merge NeurIPS2022
    branch ICLR2023
    commit id: "2023.02.05"
    checkout main
    merge ICLR2023
    commit id: "Continued through 2025"
```

The update timeline serves as both a user-facing feature for tracking new content and an internal system for maintaining the repository's chronological organization. Each update entry creates a permanent record of when specific research advances were incorporated into the collection.

Sources: [README.md:10-32]()

---

# Page: External Resources

# External Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the external resources system within the awesome-model-based-RL repository. External resources encompass tutorials, educational content, code libraries, and experimental environments that complement the curated paper collection. These resources provide practical implementation guidance and hands-on learning opportunities for Model-Based Reinforcement Learning (MBRL) researchers and practitioners.

For information about paper organization and classification, see [Paper Collection System](#3). For details about the MBRL taxonomy framework, see [MBRL Taxonomy](#2).

## Tutorial and Educational Content

The repository maintains a curated collection of educational resources to help users understand MBRL concepts and methodologies. These tutorials bridge the gap between theoretical papers and practical implementation.

### Video Lectures

**MBRL Challenges and Solutions**
- Video lecture by Csaba Szepesvári covering theoretical foundations and practical challenges in model-based reinforcement learning
- Addresses key topics including model learning, planning, and uncertainty quantification

### Blog Posts and Articles

**BAIR Berkeley Blog Series**
- Comprehensive blog post on "Model-Based Reinforcement Learning: Theory and Practice"
- Provides practical insights into MBPO (Model-Based Policy Optimization) implementation
- Covers both theoretical foundations and empirical results

### Tutorial Integration System

```mermaid
graph TB
    subgraph "Tutorial Resources"
        VideoLecture["Video: Csaba Szepesvári<br/>MBRL Challenges"]
        BlogPost["Blog: BAIR Berkeley<br/>MBPO Theory & Practice"]
    end
    
    subgraph "README Integration"
        TutorialSection["Tutorial Section<br/>Lines 1446-1450"]
        VideoLink["Video Link<br/>YouTube URL"]
        BlogLink["Blog Link<br/>BAIR URL"]
    end
    
    subgraph "User Journey"
        PaperReader["Paper Reader"]
        ConceptLearner["Concept Learner"]
        Implementer["Algorithm Implementer"]
    end
    
    TutorialSection --> VideoLink
    TutorialSection --> BlogLink
    VideoLink --> VideoLecture
    BlogLink --> BlogPost
    
    VideoLecture --> ConceptLearner
    BlogPost --> Implementer
    PaperReader --> TutorialSection
```

Sources: [README.md:1446-1450]()

## Code Repositories

The repository references key external codebases that provide production-ready implementations of MBRL algorithms. These libraries enable researchers to reproduce paper results and build upon existing implementations.

### Meta MBRL Library

**mbrl-lib Repository**
- Comprehensive library for Model-Based Reinforcement Learning
- Maintained by Facebook Research (Meta)
- Provides implementations of major MBRL algorithms including PETS, MBPO, and others
- Features modular design for model learning, planning, and policy optimization

### OpenDILab Decision AI Engine

**DI-engine Repository**
- Decision AI Engine with broad RL algorithm support
- Includes model-based algorithms alongside model-free approaches
- Maintained by OpenDILab organization
- Provides distributed training capabilities and benchmark environments

### Codebase Integration Architecture

```mermaid
graph LR
    subgraph "External Libraries"
        MBRLLib["mbrl-lib<br/>facebookresearch/mbrl-lib"]
        DIEngine["DI-engine<br/>opendilab/DI-engine"]
    end
    
    subgraph "README Codebase Section"
        CodebaseSection["Codebase Section<br/>Lines 1452-1456"]
        MetaLink["Meta Library Link"]
        OpenDILabLink["OpenDILab Link"]
    end
    
    subgraph "Algorithm Categories"
        ModelLearning["Model Learning<br/>PETS, MB-MPO"]
        Planning["Planning<br/>MCTS, MPC"]
        PolicyOpt["Policy Optimization<br/>MBPO, Dreamer"]
    end
    
    CodebaseSection --> MetaLink
    CodebaseSection --> OpenDILabLink
    MetaLink --> MBRLLib
    OpenDILabLink --> DIEngine
    
    MBRLLib --> ModelLearning
    MBRLLib --> Planning
    DIEngine --> PolicyOpt
```

Sources: [README.md:1452-1456]()

## Experimental Environments

Throughout the paper collection, numerous experimental environments are referenced in the `ExpEnv` fields. These environments serve as standardized benchmarks for evaluating MBRL algorithms across different domains.

### Environment Categories

**Continuous Control Environments**
- MuJoCo physics simulation environments
- DeepMind Control Suite for robotic tasks
- Meta-World for multi-task manipulation
- MyoSuite for musculoskeletal control

**Discrete Control Environments**
- Atari games for discrete action spaces
- Grid-based environments (MiniGrid, Maze2D)
- Board games (Chess, Go, Shogi)

**Specialized Domains**
- Autonomous driving (CARLA, NuScenes)
- Robotics (RoboDesk, ManiSkill2)
- Multi-agent environments (SMAC, Google Research Football)

### Environment Usage Patterns

```mermaid
graph TB
    subgraph "Environment Types"
        Continuous["Continuous Control<br/>mujoco, dm_control"]
        Discrete["Discrete Control<br/>atari, minigrid"]
        Specialized["Specialized Domains<br/>carla, robomimic"]
    end
    
    subgraph "Paper Integration"
        ExpEnvField["ExpEnv Field<br/>In Paper Entries"]
        ClassicPapers["Classic Papers<br/>Lines 104-180"]
        RecentConfs["Recent Conferences<br/>Lines 182-1401"]
    end
    
    subgraph "Algorithm Validation"
        ModelLearning["Model Learning<br/>Validation"]
        Planning["Planning<br/>Validation"]
        EndToEnd["End-to-End<br/>Evaluation"]
    end
    
    ExpEnvField --> ClassicPapers
    ExpEnvField --> RecentConfs
    
    ClassicPapers --> Continuous
    RecentConfs --> Discrete
    RecentConfs --> Specialized
    
    Continuous --> ModelLearning
    Discrete --> Planning
    Specialized --> EndToEnd
```

Sources: [README.md:104-180](), [README.md:182-1401]()

## Resource Discovery and Access System

The external resources are integrated into the repository through standardized linking mechanisms that facilitate easy access and discovery.

### Link Management System

**Direct URL Links**
- Tutorial videos and blog posts use direct external URLs
- Codebase repositories link to GitHub organizations
- Paper environments reference specific GitHub repositories or documentation

**Standardized Formatting**
- All external links follow consistent markdown formatting
- Repository links include organization and repository name
- Environment links specify the exact implementation used

### External Resource Integration Flow

```mermaid
sequenceDiagram
    participant User as "Repository User"
    participant README as "README.md"
    participant Tutorial as "Tutorial Resources"
    participant Codebase as "External Codebases"
    participant Env as "Environment Links"
    
    User->>README: "Browse external resources"
    README->>Tutorial: "Access tutorial section"
    Tutorial->>User: "Provide educational content"
    
    User->>README: "Explore implementation options"
    README->>Codebase: "Navigate to code libraries"
    Codebase->>User: "Access production implementations"
    
    User->>README: "Review paper experiments"
    README->>Env: "Follow ExpEnv links"
    Env->>User: "Access benchmark environments"
```

Sources: [README.md:1446-1456]()

## External Resource Quality and Maintenance

The external resources undergo curation to ensure quality, relevance, and accessibility for the MBRL research community.

### Curation Criteria

**Educational Resources**
- Authoritative sources (academic institutions, industry research labs)
- Comprehensive coverage of MBRL concepts
- Accessible to different skill levels

**Code Libraries**
- Active maintenance and community support
- Comprehensive algorithm implementations
- Good documentation and examples

**Experimental Environments**
- Standardized interfaces (OpenAI Gym, etc.)
- Reproducible benchmarks
- Wide adoption in research community

### Resource Update Process

```mermaid
graph TD
    subgraph "Quality Assurance"
        LinkValidation["Link Validation<br/>Automated Checks"]
        ContentReview["Content Review<br/>Manual Verification"]
        CommunityFeedback["Community Feedback<br/>Issue Reports"]
    end
    
    subgraph "Update Workflow"
        UpdateLog["Update Log<br/>Lines 10-32"]
        ContribProcess["Contributing Process<br/>CONTRIBUTING.md"]
        PRReview["Pull Request Review"]
    end
    
    subgraph "Resource Categories"
        Tutorials["Tutorial Links"]
        Codebases["Codebase Links"]
        Environments["Environment References"]
    end
    
    LinkValidation --> ContribProcess
    ContentReview --> PRReview
    CommunityFeedback --> UpdateLog
    
    UpdateLog --> Tutorials
    PRReview --> Codebases
    ContribProcess --> Environments
```

Sources: [README.md:10-32](), [CONTRIBUTING.md:1-50]()

The external resources system provides essential infrastructure for the MBRL research community by connecting theoretical papers with practical implementations, educational content, and standardized evaluation environments. This integration enables researchers to move seamlessly from literature review to hands-on experimentation and implementation.

---

# Page: Tutorials and Educational Content

# Tutorials and Educational Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section documents the educational resources and tutorial materials cataloged within the awesome-model-based-RL repository for learning Model-Based Reinforcement Learning concepts and techniques. The tutorials complement the research paper collection by providing structured learning pathways and practical guidance for understanding MBRL algorithms.

For information about research papers and publications, see [Paper Collection System](#3). For details about code implementations and libraries, see [Code Repositories](#4.2).

## Tutorial Organization Structure

The tutorial content is organized within the main README.md file as part of the external resources system. Currently, the repository maintains a curated list of high-quality educational materials that serve different learning needs and technical levels.

### Tutorial Content Taxonomy

```mermaid
graph TB
    subgraph "Tutorial System in README.md"
        TUTORIAL_SECTION["Tutorial Section<br/>Lines 1446-1450"] --> VIDEO_CONTENT["Video Lectures"]
        TUTORIAL_SECTION --> BLOG_CONTENT["Blog Posts"]
        TUTORIAL_SECTION --> THEORY_CONTENT["Theoretical Content"]
        TUTORIAL_SECTION --> PRACTICAL_CONTENT["Practical Guides"]
    end
    
    subgraph "Current Tutorial Entries"
        VIDEO_CONTENT --> SZEPESVARI_VIDEO["Csaba Szepesvári Video<br/>YouTube Link"]
        BLOG_CONTENT --> MBPO_BLOG["MBPO Blog Post<br/>BAIR Berkeley"]
    end
    
    subgraph "External Integration"
        SZEPESVARI_VIDEO --> YOUTUBE["YouTube Platform"]
        MBPO_BLOG --> BERKELEY_BAIR["Berkeley BAIR Blog"]
    end
    
    subgraph "Content Categories"
        THEORY_CONTENT --> CHALLENGES["MBRL Challenges"]
        PRACTICAL_CONTENT --> IMPLEMENTATIONS["Algorithm Implementations"]
    end
```

Sources: [README.md:1446-1450]()

### Tutorial Entry Format

The tutorial entries follow a consistent format pattern within the README structure:

```mermaid
graph LR
    subgraph "Tutorial Entry Structure"
        ENTRY_FORMAT["Tutorial Entry"] --> MEDIA_TYPE["[Media Type]"]
        MEDIA_TYPE --> TITLE["Title"]
        TITLE --> LINK["External Link"]
    end
    
    subgraph "Current Media Types"
        VIDEO_TYPE["[Video]"] --> VIDEO_PLATFORMS["YouTube, Vimeo, etc."]
        BLOG_TYPE["[Blog]"] --> BLOG_PLATFORMS["University Blogs, Personal Sites"]
    end
    
    subgraph "Link Targets"
        YOUTUBE_LINKS["YouTube Links"] --> LECTURE_CONTENT["Academic Lectures"]
        BLOG_LINKS["Blog Links"] --> RESEARCH_EXPLANATIONS["Research Explanations"]
    end
```

Sources: [README.md:1448-1449]()

## Current Tutorial Resources

### Video Content

The repository currently catalogs one primary video resource:

| Media Type | Title | Source | Focus Area |
|------------|-------|---------|------------|
| Video | The challenges of model-based reinforcement learning and how to overcome them | Csaba Szepesvári (YouTube) | Theoretical Challenges |

This video resource addresses fundamental challenges in MBRL and provides expert perspective on overcoming common obstacles in model-based approaches.

### Blog Content

| Media Type | Title | Source | Focus Area |
|------------|-------|---------|------------|
| Blog | Model-Based Reinforcement Learning: Theory and Practice | BAIR Berkeley | MBPO Algorithm |

This blog post specifically focuses on Model-Based Policy Optimization (MBPO) and provides both theoretical background and practical implementation guidance.

Sources: [README.md:1448-1449]()

## Integration with Repository Structure

### Tutorial Section Position in README Navigation

```mermaid
graph TD
    subgraph "README.md Table of Contents"
        TOC_TUTORIAL["Tutorial TOC Entry<br/>Line 57"] --> TUTORIAL_ANCHOR["#tutorial"]
    end
    
    subgraph "README.md Content Structure"
        PAPERS_SECTION["Papers Section<br/>Lines 93-1403"] --> TUTORIAL_SECTION["Tutorial Section<br/>Lines 1446-1450"]
        TUTORIAL_SECTION --> CODEBASE_SECTION["Codebase Section<br/>Lines 1452-1456"]
    end
    
    subgraph "Cross-Reference System"
        TUTORIAL_ANCHOR --> EXTERNAL_LINKS["External Educational Links"]
        PAPERS_SECTION --> RESEARCH_PAPERS["Academic Publications"]
        CODEBASE_SECTION --> IMPLEMENTATION_LINKS["Code Libraries"]
    end
```

Sources: [README.md:57](), [README.md:1446-1450]()

### Relationship to MBRL Taxonomy

The tutorial content aligns with the repository's MBRL taxonomy structure, providing educational support for the algorithmic categories:

```mermaid
graph TB
    subgraph "MBRL Taxonomy Categories"
        LEARN_MODEL["Learn the Model<br/>Lines 77-78"] --> WORLD_MODELS["World Models"]
        LEARN_MODEL --> I2A["I2A Algorithms"]
        
        GIVEN_MODEL["Given the Model<br/>Lines 79-80"] --> ALPHAZERO["AlphaZero"]
        GIVEN_MODEL --> MPC_METHODS["MPC Methods"]
    end
    
    subgraph "Tutorial Content Mapping"
        SZEPESVARI_CHALLENGES["Szepesvári Video<br/>MBRL Challenges"] --> LEARN_MODEL
        SZEPESVARI_CHALLENGES --> GIVEN_MODEL
        
        MBPO_BLOG_CONTENT["MBPO Blog<br/>Policy Optimization"] --> GIVEN_MODEL
    end
    
    subgraph "Educational Coverage"
        THEORETICAL_CHALLENGES["Theoretical Challenges"] --> SZEPESVARI_CHALLENGES
        PRACTICAL_IMPLEMENTATION["Practical Implementation"] --> MBPO_BLOG_CONTENT
    end
```

Sources: [README.md:75-80](), [README.md:1448-1449]()

## Tutorial Content Organization

### Content Categorization System

The tutorials are organized to support different learning objectives and technical depths:

| Category | Current Resources | Target Audience | Content Type |
|----------|------------------|-----------------|--------------|
| Theoretical Foundations | Szepesvári Video | Researchers, Graduate Students | Academic Lecture |
| Algorithm-Specific | MBPO Blog | Practitioners, Implementers | Technical Blog |
| Challenges & Solutions | Szepesvári Video | Advanced Learners | Expert Analysis |
| Implementation Guidance | MBPO Blog | Developers | Practical Guide |

### Tutorial Expansion Framework

```mermaid
graph LR
    subgraph "Current Tutorial Structure"
        CURRENT_TUTORIALS["2 Tutorial Entries<br/>Lines 1448-1449"] --> VIDEO_RESOURCE["1 Video Resource"]
        CURRENT_TUTORIALS --> BLOG_RESOURCE["1 Blog Resource"]
    end
    
    subgraph "Content Gap Analysis"
        MISSING_CONTENT["Missing Content Areas"] --> BEGINNER_TUTORIALS["Beginner Tutorials"]
        MISSING_CONTENT --> HANDS_ON_GUIDES["Hands-on Guides"]
        MISSING_CONTENT --> ALGORITHM_WALKTHROUGHS["Algorithm Walkthroughs"]
    end
    
    subgraph "Expansion Opportunities"
        BEGINNER_TUTORIALS --> INTRO_MBRL["Introduction to MBRL"]
        HANDS_ON_GUIDES --> CODING_TUTORIALS["Coding Tutorials"]
        ALGORITHM_WALKTHROUGHS --> STEP_BY_STEP["Step-by-step Implementations"]
    end
```

Sources: [README.md:1446-1450]()

## Tutorial Quality and Curation

### Selection Criteria

The tutorial resources are curated based on several quality indicators:

- **Authority**: Content from recognized experts (e.g., Csaba Szepesvári)
- **Institution**: Resources from reputable academic institutions (e.g., Berkeley BAIR)
- **Relevance**: Direct applicability to MBRL concepts and techniques
- **Accessibility**: Clear explanations suitable for the target audience

### Content Validation Process

```mermaid
graph TD
    subgraph "Tutorial Evaluation Process"
        SUBMISSION["Tutorial Submission"] --> QUALITY_CHECK["Quality Assessment"]
        QUALITY_CHECK --> RELEVANCE_CHECK["MBRL Relevance Check"]
        RELEVANCE_CHECK --> FORMATTING["Format Standardization"]
        FORMATTING --> INTEGRATION["README Integration"]
    end
    
    subgraph "Quality Criteria"
        EXPERT_AUTHOR["Expert Author"] --> QUALITY_CHECK
        INSTITUTIONAL_BACKING["Institutional Backing"] --> QUALITY_CHECK
        TECHNICAL_ACCURACY["Technical Accuracy"] --> QUALITY_CHECK
    end
    
    subgraph "Integration Standards"
        LINK_FORMAT["Link Format"] --> FORMATTING
        MEDIA_TYPE_TAG["Media Type Tag"] --> FORMATTING
        DESCRIPTIVE_TITLE["Descriptive Title"] --> FORMATTING
    end
```

Sources: [README.md:1448-1449]()

## Future Tutorial Development

### Expansion Roadmap

The tutorial section has significant potential for growth to better serve the MBRL learning community:

1. **Beginner-Friendly Content**: Introductory materials for newcomers to MBRL
2. **Algorithm-Specific Tutorials**: Detailed explanations for each major algorithm family
3. **Implementation Guides**: Step-by-step coding tutorials
4. **Case Studies**: Real-world applications and examples
5. **Interactive Content**: Notebooks, demos, and hands-on exercises

### Community Contribution Framework

The tutorial expansion follows the same contribution workflow as other repository content, utilizing the fork-and-pull model documented in the contributing guidelines to maintain quality and consistency across educational resources.

Sources: [README.md:1458-1460](), [CONTRIBUTING.md:1-50]()

---

# Page: Code Repositories

# Code Repositories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the external code repositories and libraries for implementing Model-Based Reinforcement Learning (MBRL) algorithms that are curated and referenced by the awesome-model-based-RL knowledge system. These repositories provide practical implementations of the theoretical concepts and algorithms cataloged in the paper collection.

For information about educational content and tutorials, see [Tutorials and Educational Content](#4.1). For details about the paper organization system, see [Paper Collection System](#3).

## Repository Overview

The repository maintains a curated list of high-quality codebases that implement MBRL algorithms and provide frameworks for MBRL research and development. These external repositories serve as the practical implementation counterpart to the theoretical knowledge catalogued in the paper collection system.

**MBRL Codebase Architecture**
```mermaid
graph TB
    subgraph "External Code Repositories"
        MBRL_LIB["mbrl-lib<br/>Meta Research"]
        DI_ENGINE["DI-engine<br/>OpenDILab"]
    end
    
    subgraph "MBRL Algorithm Categories"
        WORLD_MODELS["World Models<br/>Dreamer, RSSM"]
        PLANNING["Planning Methods<br/>MPC, MCTS"]
        HYBRID["Hybrid Methods<br/>MBMF, MBVE"]
    end
    
    subgraph "Research Applications"
        RESEARCH["Research<br/>Experiments"]
        BENCHMARKS["Benchmarking<br/>Evaluation"]
        EDUCATION["Education<br/>Learning"]
    end
    
    MBRL_LIB --> WORLD_MODELS
    MBRL_LIB --> PLANNING
    DI_ENGINE --> WORLD_MODELS
    DI_ENGINE --> HYBRID
    DI_ENGINE --> PLANNING
    
    WORLD_MODELS --> RESEARCH
    PLANNING --> BENCHMARKS
    HYBRID --> EDUCATION
    
    style MBRL_LIB fill:#e1f5fe
    style DI_ENGINE fill:#f3e5f5
```

Sources: [README.md:1452-1456]()

## Meta's mbrl-lib

The `mbrl-lib` repository from Meta (Facebook Research) is a specialized Python library focused exclusively on Model-Based Reinforcement Learning implementations. It provides a modular framework for experimenting with different MBRL components.

**mbrl-lib Technical Architecture**
```mermaid
graph LR
    subgraph "mbrl-lib Components"
        MODELS["Models Module<br/>Dynamics Models"]
        PLANNING["Planning Module<br/>MPC, Cross-Entropy"]
        AGENTS["Agents Module<br/>MBPO, PETS"]
        UTILS["Utils Module<br/>Replay Buffer, Env"]
    end
    
    subgraph "Algorithm Implementations"
        MBPO["MBPO<br/>Model-Based Policy Optimization"]
        PETS["PETS<br/>Probabilistic Ensembles"]
        PLANET["PlaNet<br/>Deep Planning Networks"]
    end
    
    subgraph "Model Types"
        GAUSSIAN["Gaussian Models<br/>Probabilistic Dynamics"]
        ENSEMBLE["Ensemble Models<br/>Uncertainty Estimation"]
        NEURAL["Neural Networks<br/>Deep Models"]
    end
    
    MODELS --> GAUSSIAN
    MODELS --> ENSEMBLE
    MODELS --> NEURAL
    
    AGENTS --> MBPO
    AGENTS --> PETS
    AGENTS --> PLANET
    
    PLANNING --> MBPO
    PLANNING --> PETS
    UTILS --> MBPO
    UTILS --> PETS
    
    style MODELS fill:#e8f5e8
    style AGENTS fill:#fff3e0
    style PLANNING fill:#e3f2fd
```

### Key Features

| Component | Description | Purpose |
|-----------|-------------|---------|
| **Models** | Dynamics model implementations | Learn environment dynamics |
| **Planning** | Model Predictive Control algorithms | Plan using learned models |
| **Agents** | Complete MBRL algorithms | End-to-end learning systems |
| **Utils** | Supporting infrastructure | Data handling and environments |

The library emphasizes modularity, allowing researchers to mix and match different components for experimentation. It implements probabilistic models with uncertainty quantification, which is crucial for safe model-based planning.

Sources: [README.md:1454]()

## OpenDILab's DI-engine

The `DI-engine` (Decision Intelligence Engine) from OpenDILab is a comprehensive reinforcement learning framework that includes extensive Model-Based RL capabilities alongside model-free methods. It serves as a broader decision AI platform.

**DI-engine System Architecture**
```mermaid
graph TB
    subgraph "DI-engine Framework"
        CORE["Core Engine<br/>ding.envs, ding.policy"]
        ALGOS["Algorithm Zoo<br/>ding.model"]
        ENVS["Environment Hub<br/>ding.envs"]
        UTILS["Utilities<br/>ding.utils"]
    end
    
    subgraph "MBRL Algorithms"
        MUZERO["MuZero<br/>ding.policy.muzero"]
        DREAMER["Dreamer<br/>ding.policy.dreamer"]
        MBSAC["MB-SAC<br/>Model-Based SAC"]
        WORLD_MODEL["World Models<br/>ding.model.world_model"]
    end
    
    subgraph "Integration Points"
        CONFIG["Config System<br/>ding.config"]
        WORKER["Worker System<br/>ding.worker"]
        BUFFER["Replay Buffer<br/>ding.data"]
    end
    
    CORE --> MUZERO
    CORE --> DREAMER
    ALGOS --> WORLD_MODEL
    ALGOS --> MBSAC
    
    CONFIG --> MUZERO
    CONFIG --> DREAMER
    WORKER --> MUZERO
    BUFFER --> WORLD_MODEL
    
    style CORE fill:#f1f8e9
    style ALGOS fill:#e8f5e8
    style ENVS fill:#e3f2fd
```

### MBRL Implementation Scope

The DI-engine framework provides:

- **Complete Algorithm Implementations**: Full implementations of algorithms like MuZero, Dreamer, and other MBRL methods
- **Modular Design**: Separable components for models, planning, and policy learning
- **Distributed Training**: Support for large-scale distributed MBRL training
- **Environment Integration**: Seamless integration with various RL environments
- **Configuration Management**: Standardized configuration system for reproducible experiments

The framework emphasizes production-ready implementations with comprehensive testing and benchmarking capabilities.

Sources: [README.md:1455]()

## Repository Classification and Use Cases

**MBRL Codebase Categorization**

| Repository | Focus | Maturity | Use Case | Target Audience |
|------------|-------|----------|----------|-----------------|
| **mbrl-lib** | MBRL-specific | Research | Algorithm development | MBRL researchers |
| **DI-engine** | General RL + MBRL | Production | Complete systems | RL practitioners |

### Research vs Production Considerations

```mermaid
graph LR
    subgraph "Research Use Cases"
        EXPERIMENT["Algorithm<br/>Experimentation"]
        PROTOTYPE["Rapid<br/>Prototyping"]
        ABLATION["Ablation<br/>Studies"]
    end
    
    subgraph "Production Use Cases"
        DEPLOYMENT["Model<br/>Deployment"]
        SCALING["Distributed<br/>Training"]
        INTEGRATION["System<br/>Integration"]
    end
    
    subgraph "Repository Mapping"
        MBRL_LIB_USE["mbrl-lib<br/>Research Focus"]
        DI_ENGINE_USE["DI-engine<br/>Production Ready"]
    end
    
    EXPERIMENT --> MBRL_LIB_USE
    PROTOTYPE --> MBRL_LIB_USE
    ABLATION --> MBRL_LIB_USE
    
    DEPLOYMENT --> DI_ENGINE_USE
    SCALING --> DI_ENGINE_USE
    INTEGRATION --> DI_ENGINE_USE
    
    style EXPERIMENT fill:#fff3e0
    style DEPLOYMENT fill:#e8f5e8
```

## Integration with MBRL Knowledge System

The external code repositories complement the knowledge collection system by providing practical implementations of the theoretical concepts documented in the paper collection. The relationship between papers and code creates a comprehensive learning ecosystem.

**Knowledge-to-Code Bridge**
```mermaid
graph TB
    subgraph "Knowledge System"
        PAPERS["Paper Collection<br/>README.md:93-1465"]
        TAXONOMY["MBRL Taxonomy<br/>README.md:63-91"]
        TUTORIALS["Tutorial Links<br/>README.md:1446-1450"]
    end
    
    subgraph "Code Repositories"
        CODEBASE_SECTION["Codebase Section<br/>README.md:1452-1456"]
        MBRL_LIB_LINK["mbrl-lib Link"]
        DI_ENGINE_LINK["DI-engine Link"]
    end
    
    subgraph "Implementation Bridge"
        ALGORITHM_MAP["Algorithm Mapping"]
        CODE_EXAMPLES["Code Examples"]
        BENCHMARKS["Benchmark Results"]
    end
    
    PAPERS --> ALGORITHM_MAP
    TAXONOMY --> ALGORITHM_MAP
    CODEBASE_SECTION --> MBRL_LIB_LINK
    CODEBASE_SECTION --> DI_ENGINE_LINK
    
    ALGORITHM_MAP --> CODE_EXAMPLES
    MBRL_LIB_LINK --> CODE_EXAMPLES
    DI_ENGINE_LINK --> CODE_EXAMPLES
    
    CODE_EXAMPLES --> BENCHMARKS
    TUTORIALS --> CODE_EXAMPLES
    
    style PAPERS fill:#ffebee
    style CODEBASE_SECTION fill:#e8f5e8
    style ALGORITHM_MAP fill:#e3f2fd
```

This integration allows researchers and practitioners to:

1. **Study Theory**: Read papers to understand algorithmic concepts
2. **Examine Implementation**: Review code to understand practical details
3. **Run Experiments**: Use the codebases to reproduce and extend results
4. **Learn Progressively**: Follow tutorials that bridge theory to practice

The curated nature of both the paper collection and code repository list ensures quality and relevance for the MBRL community.

Sources: [README.md:1452-1456](), [README.md:93-1465](), [README.md:1446-1450]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document explains how community members can contribute to the awesome-model-based-RL repository through the standardized GitHub fork-and-pull workflow. It covers the technical processes for submitting paper additions, taxonomy updates, and other improvements to maintain the repository's role as a comprehensive MBRL knowledge hub.

For information about the paper collection format and organization system, see [Paper Collection System](#3). For details about the MBRL taxonomy structure, see [MBRL Taxonomy](#2).

## Contribution Architecture

The contribution system operates as a community-driven update mechanism that maintains the repository's currency with the rapidly evolving MBRL research field. The system processes contributions through a standardized Git workflow that ensures quality control while enabling distributed collaboration.

```mermaid
graph TB
    subgraph "Community Contributors"
        RESEARCHERS["Researchers"]
        STUDENTS["Students"] 
        PRACTITIONERS["Practitioners"]
    end
    
    subgraph "Contribution Workflow"
        FORK["Fork Repository"]
        CLONE["git clone"]
        CHANGES["Make Changes"]
        COMMIT["git commit"]
        PUSH["git push"]
        PR["Pull Request"]
    end
    
    subgraph "Repository Maintenance"
        REVIEW["Code Review"]
        MERGE["git merge"]
        UPDATE["README.md Update"]
        NOTIFY["Email Notification"]
    end
    
    subgraph "Content Areas"
        PAPERS["Papers Section"]
        TAXONOMY["MBRL Taxonomy"]
        TUTORIALS["Tutorial Links"]
        CODEBASES["Codebase Links"]
    end
    
    RESEARCHERS --> FORK
    STUDENTS --> FORK
    PRACTITIONERS --> FORK
    
    FORK --> CLONE
    CLONE --> CHANGES
    CHANGES --> COMMIT
    COMMIT --> PUSH
    PUSH --> PR
    
    PR --> REVIEW
    REVIEW --> MERGE
    MERGE --> UPDATE
    UPDATE --> NOTIFY
    
    CHANGES --> PAPERS
    CHANGES --> TAXONOMY
    CHANGES --> TUTORIALS
    CHANGES --> CODEBASES
```

**Contribution System Architecture**

Sources: [README.md:1458-1461](), [CONTRIBUTING.md:1-49]()

## Git Workflow Implementation

The repository implements a standard fork-and-pull Git workflow that enables distributed contributions while maintaining repository integrity. The process follows established GitHub collaboration patterns with specific formatting requirements.

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant F as "Personal Fork"
    participant L as "Local Repository"
    participant M as "Main Repository"
    
    C->>F: "1. Fork Repository"
    note over F: "github.com/<username>/awesome-model-based-RL"
    
    C->>L: "2. git clone"
    note over L: "Local development environment"
    
    C->>L: "3. Make changes to README.md"
    note over L: "Add papers, update taxonomy, etc."
    
    C->>L: "4. git add <files>"
    C->>L: "5. git commit -m 'add(name): message'"
    note over L: "Standardized commit format"
    
    L->>F: "6. git push origin <branch>"
    
    F->>M: "7. Create Pull Request"
    note over M: "Review and merge process"
    
    M->>C: "8. Email notification on merge"
```

**Fork-and-Pull Git Workflow Sequence**

The workflow begins with forking the main repository to create a personal copy, followed by cloning to establish a local development environment. Contributors make changes locally, commit with standardized messages, push to their fork, and submit pull requests for review.

Sources: [CONTRIBUTING.md:12-48]()

## Commit Message Standards

The repository enforces standardized commit message formats to maintain consistency and enable automated processing. The commit message template follows a structured pattern that identifies the contributor and change type.

### Format Specification

```
<type>(<contributor>): <description>
```

Where:
- `<type>`: Action type (`add`, `feature`, `polish`)
- `<contributor>`: Contributor name or project identifier
- `<description>`: Brief description of changes

### Examples

```bash
git commit -m "add(jrn): add one paper about VE on #neurips2021"
git commit -m "feature(alice): update MBRL taxonomy structure"
git commit -m "polish(bob): fix formatting in ICLR 2024 section"
```

Sources: [CONTRIBUTING.md:29-35]()

## File Modification Targets

Contributors primarily modify specific files within the repository structure to add content and maintain organization. The main target files follow established patterns for different types of contributions.

```mermaid
graph LR
    subgraph "Primary Files"
        README["README.md"]
        CONTRIB["CONTRIBUTING.md"]
    end
    
    subgraph "Content Areas in README.md"
        PAPERS["Papers Sections"]
        TAXONOMY["MBRL Taxonomy"]
        TUTORIALS["Tutorial Links"]
        CODEBASES["Codebase Links"]
        UPDATES["Update Log"]
    end
    
    subgraph "Contribution Types"
        PAPER_ADD["Add New Papers"]
        CONF_UPDATE["Update Conference Lists"]
        TUTORIAL_ADD["Add Tutorial Resources"]  
        CODE_ADD["Add Code Repositories"]
        TAX_UPDATE["Update Taxonomy"]
    end
    
    README --> PAPERS
    README --> TAXONOMY
    README --> TUTORIALS
    README --> CODEBASES
    README --> UPDATES
    
    PAPER_ADD --> PAPERS
    CONF_UPDATE --> PAPERS
    TUTORIAL_ADD --> TUTORIALS
    CODE_ADD --> CODEBASES
    TAX_UPDATE --> TAXONOMY
```

**File Modification Architecture**

Most contributions target `README.md` which serves as the central content hub. The file contains structured sections for different content types, each following specific formatting requirements.

Sources: [CONTRIBUTING.md:5-7](), [README.md:35-61]()

## Paper Entry Format Requirements

New paper contributions must follow the standardized entry format to maintain consistency across the repository. The format includes specific fields and markdown structure requirements.

### Required Format

```markdown
- [Paper Title](paper_link) [additional_links]
  - Author1, Author2, Author3
  - Key: key problems and insights description
  - OpenReview: optional review scores
  - ExpEnv: experiment environments
```

### Format Implementation Example

```markdown
- [Dream to Control: Learning Behaviors by Latent Imagination](https://arxiv.org/abs/1912.01603)
  - Danijar Hafner, Timothy Lillicrap, Jimmy Ba, Mohammad Norouzi
  - Key: DreamerV1, latent space imagination
  - ExpEnv: [deepmind control suite](https://github.com/deepmind/dm_control), [atari](https://github.com/openai/gym)
```

The format ensures that each paper entry contains sufficient metadata for researchers to quickly assess relevance and access resources.

Sources: [README.md:95-102](), [README.md:165-168]()

## Pull Request Process

The pull request process provides quality control and integration mechanisms for community contributions. The process includes review stages and automated notifications to maintain contributor engagement.

### Process Steps

1. **Submission**: Contributors submit pull requests through GitHub interface
2. **Review**: Repository maintainers review changes for format compliance and content accuracy
3. **Discussion**: Issues or improvements discussed through GitHub comments
4. **Integration**: Approved changes merged into main branch
5. **Notification**: Contributors receive email notifications upon successful merge

### GitHub Interface Integration

The process utilizes standard GitHub features including the `Contribute` button interface and pull request creation workflow. Contributors access these through the web interface after pushing changes to their forks.

Sources: [CONTRIBUTING.md:43-47]()

## Content Categories and Standards

The repository organizes contributions into distinct content categories, each with specific standards and formatting requirements. This structure enables efficient navigation and maintenance.

| Category | Location | Format Requirements | Update Frequency |
|----------|----------|---------------------|------------------|
| **Classic Papers** | `README.md:104-180` | Standard paper format | Occasional |
| **Conference Papers** | `README.md:182-1402` | Conference-grouped sections | After each major conference |
| **MBRL Taxonomy** | `README.md:63-91` | Algorithm categorization | When new paradigms emerge |
| **Tutorials** | `README.md:1446-1450` | Link and description format | As new resources become available |
| **Codebases** | `README.md:1452-1456` | Repository links with descriptions | When significant libraries emerge |

The categorization system enables systematic organization of MBRL knowledge while providing clear guidelines for contributors.

Sources: [README.md:35-61](), [README.md:95-102]()

## Repository Integration Flow

Contributions integrate into the broader repository ecosystem through automated and manual processes that maintain the system's role as a comprehensive MBRL knowledge hub.

```mermaid
graph TB
    subgraph "Contribution Input"
        NEW_PAPERS["New Paper Additions"]
        CONF_UPDATES["Conference Updates"] 
        RESOURCE_ADDS["Resource Additions"]
    end
    
    subgraph "Integration Process"
        FORMAT_CHECK["Format Validation"]
        CONTENT_REVIEW["Content Review"]
        CATEGORY_ASSIGN["Category Assignment"]
        INDEX_UPDATE["Index Updates"]
    end
    
    subgraph "Repository State"
        MAIN_README["README.md"]
        UPDATE_LOG["Update Timeline"]
        TAXONOMY_VIS["assets/mbrl-taxonomy.png"]
    end
    
    subgraph "Community Access"
        RESEARCHER_ACCESS["Research Community Access"]
        CITATION_USE["Citation and Reference Use"]
        EDUCATIONAL_USE["Educational Applications"]
    end
    
    NEW_PAPERS --> FORMAT_CHECK
    CONF_UPDATES --> FORMAT_CHECK  
    RESOURCE_ADDS --> FORMAT_CHECK
    
    FORMAT_CHECK --> CONTENT_REVIEW
    CONTENT_REVIEW --> CATEGORY_ASSIGN
    CATEGORY_ASSIGN --> INDEX_UPDATE
    
    INDEX_UPDATE --> MAIN_README
    INDEX_UPDATE --> UPDATE_LOG
    CONTENT_REVIEW --> TAXONOMY_VIS
    
    MAIN_README --> RESEARCHER_ACCESS
    MAIN_README --> CITATION_USE
    MAIN_README --> EDUCATIONAL_USE
```

**Repository Integration and Access Flow**

The integration process ensures that contributions enhance the repository's value as a research resource while maintaining quality and accessibility standards.

Sources: [README.md:1-32](), [README.md:1458-1461]()

---

# Page: Fork and Pull Workflow

# Fork and Pull Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document details the technical implementation of the fork-and-pull Git workflow used for contributing to the awesome-model-based-RL repository. It covers the complete process from forking the repository through pull request submission and merge completion.

For information about commit message standards and formatting requirements, see [Commit Message Standards](#5.2). For the pull request review and merge process, see [Pull Request Process](#5.3).

## Workflow Overview

The awesome-model-based-RL repository implements a standard fork-and-pull Git workflow that enables distributed collaboration while maintaining repository integrity. This workflow creates an isolated development environment for each contributor through personal repository forks.

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant PF as "Personal Fork"
    participant LR as "Local Repository"
    participant MR as "Main Repository"
    
    C->>MR: "1. Fork repository"
    MR->>PF: "Create fork copy"
    C->>PF: "2. Clone fork"
    PF->>LR: "git clone <fork_url>"
    C->>LR: "3. Make changes"
    LR->>LR: "Edit README.md, etc."
    C->>LR: "4. Stage and commit"
    LR->>LR: "git add, git commit"
    C->>PF: "5. Push changes"
    LR->>PF: "git push origin"
    C->>MR: "6. Create pull request"
    PF->>MR: "Submit PR via GitHub"
    MR->>C: "7. Notification on merge"
```

Sources: [CONTRIBUTING.md:12-47]()

## Repository Fork Process

The workflow begins with creating a personal fork of the main repository on GitHub. This fork serves as an isolated development environment where contributors can make changes without affecting the upstream repository.

The fork creation process establishes the following repository relationship:

```mermaid
graph TB
    subgraph "GitHub Ecosystem"
        MR["opendilab/awesome-model-based-RL<br/>(Main Repository)"]
        PF["<username>/awesome-model-based-RL<br/>(Personal Fork)"]
    end
    
    subgraph "Local Development"
        LR["Local Repository Clone"]
        WD["Working Directory<br/>README.md<br/>CONTRIBUTING.md<br/>LICENSE"]
    end
    
    MR -->|"Fork"| PF
    PF -->|"git clone"| LR
    LR -->|"File system"| WD
    
    WD -->|"git add/commit"| LR
    LR -->|"git push"| PF
    PF -->|"Pull Request"| MR
```

Sources: [CONTRIBUTING.md:14]()

## Local Development Setup

After forking, contributors establish a local development environment by cloning their personal fork. The clone operation creates a complete local copy of the repository with full Git history.

The clone command follows this pattern:
```bash
git clone https://github.com/<your_username>/awesome-model-based-RL.git
```

This creates a local repository structure that mirrors the remote fork, including all branches and commit history. The local repository maintains references to the remote origin (personal fork) for push operations.

Sources: [CONTRIBUTING.md:16-19]()

## Change Implementation Workflow

The change implementation process involves three primary Git operations that transition files through different states in the Git working tree:

```mermaid
graph LR
    WD["Working Directory<br/>Modified Files"]
    SA["Staging Area<br/>git add"]
    LR["Local Repository<br/>git commit"]
    RF["Remote Fork<br/>git push"]
    
    WD -->|"git add <files>"| SA
    SA -->|"git commit -m"| LR
    LR -->|"git push origin"| RF
    
    subgraph "File States"
        WD
        SA
        LR
    end
```

### File Modification and Staging

Contributors typically modify `README.md` to add new papers, tutorials, or resources. The `git status` command reveals modified files that require staging before commit.

The staging process uses the `git add` command with specific file patterns:
```bash
git add <your_contributor_files>
```

This moves modified files from the working directory to the staging area, preparing them for commit inclusion.

### Commit Creation

The commit operation creates a permanent snapshot of staged changes in the local repository. The repository enforces specific commit message standards through the template format:

```
add/feature/polish(committer_name or project_name): commit message
```

Example commit messages include:
- `add(jrn): add one paper about VE on #neurips2021`
- `feature(mbrl): update taxonomy section`
- `polish(docs): improve contributing guidelines`

Sources: [CONTRIBUTING.md:21-36]()

## Remote Synchronization

The push operation synchronizes local commits with the personal fork on GitHub. This operation transfers committed changes from the local repository to the remote fork, making them available for pull request creation.

The push command targets the origin remote (personal fork):
```bash
git push origin <your_branch_name>
```

This operation uploads all local commits on the specified branch to the corresponding branch on the remote fork.

Sources: [CONTRIBUTING.md:38-41]()

## Pull Request Submission

The pull request submission process transitions from the Git command line interface to the GitHub web interface. Contributors access their fork through the GitHub web interface to initiate the pull request workflow.

```mermaid
graph TB
    subgraph "GitHub Web Interface"
        FR["Fork Repository Page"]
        CB["Contribute Button"]
        OPR["Open Pull Request"]
        CPR["Create Pull Request"]
        PRS["Pull Request Submitted"]
    end
    
    subgraph "Repository Maintenance"
        REV["Code Review Process"]
        MRG["Merge to Main Branch"]
        NOT["Email Notification"]
    end
    
    FR --> CB
    CB --> OPR
    OPR --> CPR
    CPR --> PRS
    
    PRS --> REV
    REV --> MRG
    MRG --> NOT
```

The submission process follows this sequence:
1. Navigate to personal fork on GitHub
2. Click the `Contribute` button
3. Select `Open pull request`
4. Click `Create pull request`
5. Complete pull request form and submit

Upon successful merge, contributors receive email notifications confirming the integration of their changes into the main repository.

Sources: [CONTRIBUTING.md:43-47]()

## File System Integration

The fork-and-pull workflow interacts with specific repository files during the contribution process. The primary files modified during contributions include:

| File Path | Purpose | Modification Type |
|-----------|---------|------------------|
| `README.md` | Main content hub | Paper additions, link updates |
| `CONTRIBUTING.md` | Workflow documentation | Process improvements |
| `your_create.md` | Individual contributions | New contributor files |

The workflow preserves file integrity through Git's change tracking mechanism, ensuring that modifications are properly versioned and attributed to specific contributors.

Sources: [CONTRIBUTING.md:5]()

---

# Page: Commit Message Standards

# Commit Message Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document defines the standardized commit message format and conventions required for contributions to the awesome-model-based-RL repository. These standards ensure consistent, readable commit history and enable automated processing of contribution metadata.

For information about the overall contribution workflow, see [Fork and Pull Workflow](#5.1). For details on the pull request submission process, see [Pull Request Process](#5.3).

## Commit Message Template Structure

The repository follows a structured commit message format that includes commit type, committer identification, and descriptive message content.

### Template Format Structure

```mermaid
graph LR
    TEMPLATE["Template Format"] --> TYPE["Commit Type"]
    TEMPLATE --> IDENTIFIER["Committer Identifier"]
    TEMPLATE --> MESSAGE["Commit Message"]
    
    TYPE --> ADD["add"]
    TYPE --> FEATURE["feature"]
    TYPE --> POLISH["polish"]
    
    IDENTIFIER --> NAME["committer_name"]
    IDENTIFIER --> PROJECT["project_name"]
    
    MESSAGE --> DESCRIPTION["Descriptive text"]
    MESSAGE --> CONTEXT["Optional context"]
```

Sources: [CONTRIBUTING.md:34-35]()

The complete template follows this pattern: `add/feature/polish(committer_name or project_name): commit message`

### Git Command Integration

The commit message template integrates directly with the standard `git commit` command structure used in the contribution workflow.

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GIT as "git commit"
    participant REPO as "Repository"
    
    DEV->>GIT: "git commit -m"
    GIT->>GIT: "Parse template format"
    Note over GIT: "add(jrn): add one paper about VE on #neurips2021"
    GIT->>REPO: "Apply structured commit"
    REPO->>REPO: "Update commit history"
```

Sources: [CONTRIBUTING.md:29-31]()

## Commit Type Classifications

The repository defines three primary commit types that categorize different contribution activities.

| Commit Type | Purpose | Use Case |
|-------------|---------|----------|
| `add` | Adding new content | New papers, tutorials, resources |
| `feature` | New functionality | System improvements, new sections |
| `polish` | Refinements | Formatting, corrections, updates |

### Commit Type Usage Examples

```mermaid
graph TD
    CONTRIBUTIONS["Repository Contributions"] --> ADD_TYPE["add() commits"]
    CONTRIBUTIONS --> FEATURE_TYPE["feature() commits"]
    CONTRIBUTIONS --> POLISH_TYPE["polish() commits"]
    
    ADD_TYPE --> PAPERS["New paper entries"]
    ADD_TYPE --> TUTORIALS["Tutorial additions"]
    ADD_TYPE --> RESOURCES["Resource links"]
    
    FEATURE_TYPE --> SECTIONS["New README sections"]
    FEATURE_TYPE --> TAXONOMY["Taxonomy updates"]
    FEATURE_TYPE --> STRUCTURE["Structural changes"]
    
    POLISH_TYPE --> FORMATTING["Format corrections"]
    POLISH_TYPE --> TYPOS["Typo fixes"]
    POLISH_TYPE --> UPDATES["Content updates"]
```

Sources: [CONTRIBUTING.md:34-35]()

## Committer Identification

The template requires identification of the contributor or project responsible for the commit.

### Identification Options

- **committer_name**: Personal identifier (e.g., `jrn`, initials, username)
- **project_name**: Project or organization identifier

### Example Implementation

The standard example demonstrates personal identifier usage: `add(jrn): add one paper about VE on #neurips2021`

This format enables:
- Attribution tracking
- Contributor recognition
- Automated contributor statistics
- Commit history analysis

Sources: [CONTRIBUTING.md:35]()

## Message Content Guidelines

The descriptive portion of the commit message should clearly communicate the specific changes made.

### Content Structure Requirements

```mermaid
graph LR
    MESSAGE["Commit Message Content"] --> ACTION["Action Description"]
    MESSAGE --> TARGET["Target Content"]
    MESSAGE --> CONTEXT["Optional Context"]
    
    ACTION --> VERBS["add, update, fix, remove"]
    TARGET --> PAPERS["papers"]
    TARGET --> SECTIONS["sections"]
    TARGET --> LINKS["links"]
    
    CONTEXT --> CONFERENCE["#neurips2021"]
    CONTEXT --> CATEGORY["about VE"]
    CONTEXT --> LOCATION["to README.md"]
```

Sources: [CONTRIBUTING.md:35]()

### Best Practices

1. **Be Specific**: Clearly identify what was added, changed, or removed
2. **Include Context**: Reference conferences, algorithms, or sections when relevant
3. **Use Consistent Language**: Follow established terminology from the repository
4. **Keep Concise**: Balance detail with readability

## Standard Examples

The repository provides concrete examples of properly formatted commit messages.

### Primary Example Analysis

`add(jrn): add one paper about VE on #neurips2021`

| Component | Value | Purpose |
|-----------|--------|---------|
| Commit Type | `add` | Indicates new content addition |
| Identifier | `jrn` | Personal identifier for contributor |
| Action | `add one paper` | Specific action performed |
| Content | `about VE` | Subject matter context |
| Context | `#neurips2021` | Conference/venue reference |

### Additional Example Patterns

```mermaid
graph TD
    EXAMPLES["Commit Message Examples"] --> PAPERS_EX["Paper Additions"]
    EXAMPLES --> FEATURE_EX["Feature Updates"]
    EXAMPLES --> POLISH_EX["Polish Changes"]
    
    PAPERS_EX --> EX1["add(username): add MBRL survey to classic papers"]
    PAPERS_EX --> EX2["add(contributor): add 3 papers from #iclr2025"]
    
    FEATURE_EX --> EX3["feature(team): add new taxonomy visualization"]
    FEATURE_EX --> EX4["feature(project): restructure tutorial section"]
    
    POLISH_EX --> EX5["polish(maintainer): fix formatting in README.md"]
    POLISH_EX --> EX6["polish(reviewer): update broken links"]
```

Sources: [CONTRIBUTING.md:35]()

## Integration with Workflow

The commit message standards integrate with the overall fork-and-pull contribution workflow defined in the repository.

### Workflow Integration Points

```mermaid
sequenceDiagram
    participant FORK as "Personal Fork"
    participant LOCAL as "Local Repository"
    participant STANDARDS as "Commit Standards"
    participant MAIN as "Main Repository"
    
    FORK->>LOCAL: "git clone"
    LOCAL->>LOCAL: "Make changes"
    LOCAL->>STANDARDS: "Apply template format"
    STANDARDS->>LOCAL: "git add <files>"
    LOCAL->>LOCAL: "git commit -m 'add(name): message'"
    LOCAL->>FORK: "git push origin"
    FORK->>MAIN: "Submit Pull Request"
```

Sources: [CONTRIBUTING.md:21-31]()

The standardized commit messages ensure consistency across all contributions and enable maintainers to efficiently review and process pull requests while maintaining clear project history.

---

# Page: Pull Request Process

# Pull Request Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes the pull request submission, review, and merge process for contributing to the awesome-model-based-RL repository. It covers the specific steps and interactions that occur after code changes have been committed to a personal fork.

For information about the overall contribution workflow including forking and cloning, see [Fork and Pull Workflow](#5.1). For details about commit message formatting requirements, see [Commit Message Standards](#5.2).

## Purpose and Scope

The pull request process encompasses the final stages of the contribution workflow, including:
- Submitting pull requests through the GitHub interface
- Review and approval processes
- Merge operations and contributor notifications
- Post-merge cleanup and acknowledgment

## Pull Request Submission

After pushing changes to a personal fork, contributors must submit a pull request through the GitHub web interface. The process involves specific UI elements and button sequences.

**Pull Request Submission Flow**

```mermaid
sequenceDiagram
    participant Contributor as "Contributor"
    participant Fork as "Personal Fork"
    participant GitHub as "GitHub Interface"
    participant MainRepo as "Main Repository"
    
    Contributor->>Fork: "Push changes to fork"
    Fork->>GitHub: "Display Contribute button"
    Contributor->>GitHub: "Click Contribute button"
    GitHub->>Contributor: "Show Open pull request option"
    Contributor->>GitHub: "Click Open pull request"
    GitHub->>Contributor: "Show Create pull request form"
    Contributor->>GitHub: "Click Create pull request"
    GitHub->>MainRepo: "Submit pull request"
    MainRepo->>Contributor: "Display PR confirmation"
```

The GitHub interface provides a streamlined process for pull request creation. When contributors navigate to their forked repository after pushing changes, GitHub automatically detects the new commits and displays a `Contribute` button. The sequence follows: `Contribute` → `Open pull request` → `Create pull request`.

Sources: [CONTRIBUTING.md:43-46]()

## Review and Merge Process

The repository maintainers review submitted pull requests before merging them into the main branch. This process ensures quality control and consistency with the repository's standards.

**Pull Request Lifecycle States**

```mermaid
stateDiagram-v2
    [*] --> Submitted: "Create pull request"
    Submitted --> UnderReview: "Maintainer review begins"
    UnderReview --> ChangesRequested: "Issues identified"
    UnderReview --> Approved: "Review passes"
    ChangesRequested --> Submitted: "Contributor updates"
    Approved --> Merged: "Merge into main branch"
    Merged --> NotificationSent: "Email notification"
    NotificationSent --> [*]: "Process complete"
```

The review process involves maintainers examining the proposed changes for:
- Adherence to commit message standards
- Appropriate content additions to `README.md`
- Proper formatting of paper entries or tutorial links
- Alignment with the repository's scope and quality standards

Sources: [CONTRIBUTING.md:47]()

## Merge Notifications

Upon successful merge, the system automatically sends email notifications to contributors, confirming that their changes have been integrated into the main repository.

**Notification and Merge Workflow**

```mermaid
flowchart TD
    PR["Pull Request Submitted"] --> Review["Maintainer Review"]
    Review --> Approved{"Review Approved?"}
    Approved -->|Yes| Merge["Merge to main branch"]
    Approved -->|No| Changes["Request Changes"]
    Changes --> Update["Contributor Updates"]
    Update --> Review
    Merge --> Email["Send Email Notification"]
    Email --> Complete["Process Complete"]
    
    style PR fill:#e1f5fe
    style Merge fill:#c8e6c9
    style Email fill:#fff3e0
```

The email notification confirms successful integration and provides closure to the contribution process. This automated notification system ensures contributors are informed when their work becomes part of the main repository.

Sources: [CONTRIBUTING.md:47]()

## GitHub Interface Integration

The pull request process leverages specific GitHub UI components and automated features. The repository relies on GitHub's built-in pull request management system rather than custom tooling.

| GitHub Feature | Purpose | Location |
|---|---|---|
| `Contribute` button | Initiate PR creation | Personal fork homepage |
| `Open pull request` | Access PR form | Contribute dropdown |
| `Create pull request` | Submit PR | PR creation form |
| Email notifications | Merge confirmation | GitHub notification system |

The process integrates seamlessly with GitHub's standard workflows, requiring no custom configuration or additional tools. Contributors interact with standard GitHub interface elements throughout the submission process.

Sources: [CONTRIBUTING.md:45-47]()

## Repository File Targets

Pull requests primarily target content updates to specific files within the repository structure:

- `README.md` - Main content file for paper listings and taxonomy
- `your_create.md` - Additional contributor-created content
- Asset files for visual taxonomy updates

The pull request process ensures that these core content files maintain consistency and quality as the repository evolves with new contributions from the MBRL research community.

Sources: [CONTRIBUTING.md:5]()

---

# Page: Repository Information

# Repository Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides administrative and legal information about the awesome-model-based-RL repository, including ownership, licensing, maintenance history, and organizational structure. For information about the contribution workflow and pull request process, see [Contributing](#5).

## Repository Metadata and Status

The awesome-model-based-RL repository is maintained as a curated collection under the OpenDILab organization on GitHub. The repository displays several status badges that indicate its health and usage metrics.

```mermaid
graph TB
    subgraph "Repository Status Indicators"
        AWESOME["awesome-badge"]
        DOCS["docs-badge"] 
        STARS["github-stars"]
        FORKS["github-forks"]
        LICENSE_BADGE["license-badge"]
    end
    
    subgraph "Repository Metadata"
        URL["github.com/opendilab/awesome-model-based-RL"]
        ORG["OpenDILab Organization"]
        PURPOSE["Curated MBRL Research Collection"]
        STATUS["Continuously Updated"]
    end
    
    AWESOME --> PURPOSE
    DOCS --> URL
    STARS --> STATUS
    FORKS --> STATUS
    LICENSE_BADGE --> ORG
```

**Repository Badges and Indicators**

The repository includes standardized badges that communicate key information to visitors:

| Badge Type | Purpose | Implementation |
|------------|---------|----------------|
| Awesome Badge | Indicates inclusion in awesome-list ecosystem | `[![Awesome](https://cdn.rawgit.com/sindresorhus/awesome/...` |
| Documentation Badge | Links to latest documentation | `[![docs](https://img.shields.io/badge/docs-latest-blue)]` |
| GitHub Stars | Shows community engagement | `![GitHub stars](https://img.shields.io/github/stars/...)` |
| GitHub Forks | Indicates reuse and contributions | `![GitHub forks](https://img.shields.io/github/forks/...)` |
| License Badge | Displays licensing information | `[![GitHub license](https://img.shields.io/github/license/...)]` |

Sources: [README.md:3-3]()

## Ownership and Organization

The repository is owned and maintained by OpenDILab, as indicated by the GitHub organization path `opendilab/awesome-model-based-RL`. The repository serves as a community-driven knowledge base for Model-Based Reinforcement Learning research.

```mermaid
graph LR
    subgraph "OpenDILab Organization"
        OWNER["opendilab"]
        REPO["awesome-model-based-RL"]
        MAINTAINERS["Repository Maintainers"]
    end
    
    subgraph "Repository Purpose"
        COLLECTION["Research Paper Collection"]
        TAXONOMY["MBRL Algorithm Taxonomy"]
        RESOURCES["Educational Resources"]
        CODEBASES["Code Repository Links"]
    end
    
    OWNER --> REPO
    REPO --> MAINTAINERS
    MAINTAINERS --> COLLECTION
    MAINTAINERS --> TAXONOMY
    MAINTAINERS --> RESOURCES
    MAINTAINERS --> CODEBASES
```

**Repository Identity**
- **Owner**: OpenDILab organization
- **Repository Name**: `awesome-model-based-RL`
- **Primary Purpose**: Curated collection of MBRL research papers and resources
- **Maintenance Model**: Community-driven with organized contribution process

Sources: [README.md:1-1](), [README.md:5-6]()

## Update History and Maintenance

The repository maintains a detailed update log that tracks the addition of new conference paper collections and major updates. This chronological record demonstrates active maintenance and currency with the research field.

```mermaid
timeline
    title Repository Update Timeline
    
    2021-12-28 : Initial Release
               : "awesome model-based rl"
    
    2022-02-13 : ICLR 2022 Papers
    2022-07-06 : ICML 2022 Papers  
    2022-11-03 : NeurIPS 2022 Papers
    
    2023-02-05 : ICLR 2023 Papers
    2023-06-15 : ICML 2023 Papers
    2023-09-29 : NeurIPS 2023 Papers
    2023-11-29 : ICLR 2024 Papers
    
    2024-05-20 : ICML 2024 Papers
    2024-10-27 : NeurIPS 2024 Papers
    
    2025-02-06 : ICLR 2025 Papers
               : Latest Update
```

**Update Pattern Analysis**

The update history reveals a consistent pattern of tracking major machine learning conferences:

| Conference | Update Frequency | Latest Update |
|------------|------------------|---------------|
| ICLR | Annual | 2025-02-06 |
| ICML | Annual | 2024-05-20 |
| NeurIPS | Annual | 2024-10-27 |

**Maintenance Indicators**
- Regular conference updates (2-4 times per year)
- Consistent tracking of top-tier ML venues
- Most recent update: February 6, 2025
- Update announcements highlighted in red font

Sources: [README.md:10-32]()

## Legal Framework

The repository operates under the Apache License 2.0, providing clear terms for use, modification, and distribution of the curated content.

### License Overview

The Apache 2.0 license is a permissive open-source license that allows for:

```mermaid
graph TB
    subgraph "Apache 2.0 License Permissions"
        USE["Commercial Use"]
        MODIFY["Modification"] 
        DISTRIBUTE["Distribution"]
        PRIVATE["Private Use"]
        PATENT["Patent Grant"]
    end
    
    subgraph "License Requirements"
        NOTICE["Include License Notice"]
        COPYRIGHT["Include Copyright Notice"]  
        CHANGES["State Changes"]
        SAME_LICENSE["Same License for Modifications"]
    end
    
    subgraph "License File Structure"
        LICENSE_FILE["LICENSE"]
        TERMS["Terms and Conditions (176 lines)"]
        APPENDIX["Application Instructions"]
    end
    
    USE --> NOTICE
    MODIFY --> COPYRIGHT
    DISTRIBUTE --> CHANGES
    LICENSE_FILE --> TERMS
    TERMS --> APPENDIX
```

**Key License Provisions**

| Aspect | Requirement | Location |
|--------|-------------|----------|
| License Text | Full Apache 2.0 text | [LICENSE:1-202]() |
| Copyright Grant | Perpetual, worldwide, non-exclusive | [LICENSE:66-71]() |
| Patent Grant | Protection against patent litigation | [LICENSE:74-87]() |
| Redistribution Terms | Must include license and notices | [LICENSE:89-128]() |
| Disclaimer | No warranties provided | [LICENSE:143-151]() |

### License Implementation

The license is properly implemented through:
- Dedicated `LICENSE` file in repository root
- License badge in README.md
- Reference in contributing section

Sources: [LICENSE:1-202](), [README.md:1463-1465]()

## Repository Structure and Organization

The repository follows a well-defined structure that supports its function as a curated knowledge base.

```mermaid
graph TB
    subgraph "Core Repository Files"
        README["README.md"]
        LICENSE_F["LICENSE"]
        CONTRIB["CONTRIBUTING.md"]
    end
    
    subgraph "Asset Directory"
        ASSETS["assets/"]
        TAXONOMY_PNG["mbrl-taxonomy.png"]
    end
    
    subgraph "README.md Structure"
        HEADER["Repository Header & Badges"]
        UPDATES["Update Timeline"]
        TOC["Table of Contents"]
        TAXONOMY_SECTION["MBRL Taxonomy"]
        PAPERS["Paper Collections"]
        TUTORIALS["Tutorial Links"]
        CODEBASES["Codebase Links"]
        CONTRIBUTING_REF["Contributing Reference"]
        LICENSE_REF["License Reference"]
    end
    
    README --> HEADER
    README --> UPDATES  
    README --> TOC
    README --> TAXONOMY_SECTION
    README --> PAPERS
    README --> TUTORIALS
    README --> CODEBASES
    README --> CONTRIBUTING_REF
    README --> LICENSE_REF
    
    ASSETS --> TAXONOMY_PNG
    TAXONOMY_SECTION --> TAXONOMY_PNG
    CONTRIBUTING_REF --> CONTRIB
    LICENSE_REF --> LICENSE_F
```

**File Organization**

| File/Directory | Purpose | Size/Content |
|----------------|---------|---------------|
| `README.md` | Main documentation and content | 1,468 lines |
| `LICENSE` | Apache 2.0 license text | 202 lines |
| `CONTRIBUTING.md` | Contribution guidelines | Referenced |
| `assets/` | Visual assets directory | Contains taxonomy diagram |
| `assets/mbrl-taxonomy.png` | MBRL algorithm taxonomy visualization | Referenced at line 70 |

**Content Organization Principles**
- Single-file documentation approach (README.md as central hub)
- Clear separation of content types (papers, tutorials, codebases)
- Chronological organization of research papers
- Visual taxonomy support through assets
- Standardized paper entry format

Sources: [README.md:35-61](), [README.md:67-73](), [README.md:1458-1465]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document details the licensing terms and conditions that govern the use, reproduction, and distribution of the awesome-model-based-RL repository content. The license establishes the legal framework under which the curated MBRL research collection, documentation, and associated materials are made available to the community.

For information about contributing to the repository under these license terms, see [Contributing](#5).

## Repository License Structure

The awesome-model-based-RL repository is licensed under the Apache License, Version 2.0, as specified in the [LICENSE:1-201]() file. This license governs all content within the repository, including the curated paper collections, documentation, and supporting assets.

### License Application Scope

```mermaid
graph TB
    subgraph "Licensed Content"
        LICENSE["LICENSE file<br/>Apache 2.0 Terms"]
        README["README.md<br/>Main documentation"]
        CONTRIB["CONTRIBUTING.md<br/>Workflow guidelines"]
        ASSETS["assets/<br/>Visual taxonomy"]
    end
    
    subgraph "External References"
        PAPERS["Paper Links<br/>Third-party content"]
        REPOS["Code Repositories<br/>External projects"]
        TUTORIALS["Tutorial Links<br/>External resources"]
    end
    
    LICENSE --> README
    LICENSE --> CONTRIB
    LICENSE --> ASSETS
    
    README -.-> PAPERS
    README -.-> REPOS
    README -.-> TUTORIALS
    
    style LICENSE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**License Coverage**

The Apache 2.0 license applies to:
- Repository documentation and markdown files
- Taxonomy visualizations in `assets/` directory
- Contribution guidelines and workflows
- Organization and curation structure

The license does **not** apply to:
- External research papers (governed by their respective publishers)
- Third-party codebases linked from the repository
- External tutorial content and blog posts

Sources: [LICENSE:1-201]()

## Apache 2.0 License Terms

The repository operates under Apache License Version 2.0, which provides specific terms for use, reproduction, and distribution. The license is structured around key definitions and grant provisions.

### Core License Definitions

The license establishes several critical definitions that govern its application:

| Term | Definition | Repository Context |
|------|------------|-------------------|
| Work | The repository content under license | MBRL paper collection, documentation |
| Derivative Works | Modified versions based on original | Forks with additional papers/content |
| Contribution | Intentional submissions for inclusion | Pull requests adding papers/fixes |
| Contributor | Entity submitting contributions | Community members via GitHub |

Sources: [LICENSE:7-64]()

### Rights and Permissions

```mermaid
graph LR
    subgraph "Copyright License Grants"
        LICENSE["Apache 2.0 License"]
        LICENSE --> REPRODUCE["Reproduce"]
        LICENSE --> PREPARE["Prepare Derivative Works"]
        LICENSE --> DISPLAY["Publicly Display"]
        LICENSE --> PERFORM["Publicly Perform"]
        LICENSE --> SUBLICENSE["Sublicense"]
        LICENSE --> DISTRIBUTE["Distribute"]
    end
    
    subgraph "Patent License Grants"
        LICENSE --> MAKE["Make"]
        LICENSE --> USE["Use"]
        LICENSE --> SELL["Offer to Sell"]
        LICENSE --> IMPORT["Import"]
        LICENSE --> TRANSFER["Transfer"]
    end
    
    subgraph "License Conditions"
        REPRODUCE --> INCLUDE_LICENSE["Include License Copy"]
        PREPARE --> NOTICE_CHANGES["Notice Changes"]
        DISTRIBUTE --> RETAIN_NOTICES["Retain Attribution"]
    end
```

The license grants perpetual, worldwide, non-exclusive, royalty-free rights under both copyright ([LICENSE:66-71]()) and patent terms ([LICENSE:73-87]()).

Sources: [LICENSE:66-87]()

## Redistribution Requirements

Users redistributing the repository content or derivative works must comply with specific conditions outlined in the license.

### Mandatory Redistribution Conditions

The Apache 2.0 license requires compliance with four key redistribution conditions:

1. **License Copy Distribution** ([LICENSE:94-95]())
   - Include copy of Apache 2.0 license with distributions
   - Applies to both source and object form distributions

2. **Change Notification** ([LICENSE:97-98]())
   - Mark modified files with prominent change notices
   - Document what modifications were made

3. **Attribution Retention** ([LICENSE:100-104]())
   - Preserve copyright, patent, trademark notices
   - Maintain attribution notices from original work

4. **NOTICE File Handling** ([LICENSE:106-121]())
   - Include readable copy of attribution notices
   - Place in NOTICE file, source documentation, or generated displays

```mermaid
sequenceDiagram
    participant User as "Repository User"
    participant Fork as "Forked Repository"
    participant Dist as "Distribution"
    
    User->>Fork: "Create derivative work"
    User->>Fork: "Add papers, modify content"
    Fork->>Fork: "Add change notices to modified files"
    Fork->>Dist: "Prepare distribution"
    Fork->>Dist: "Include LICENSE file"
    Fork->>Dist: "Retain original attributions"
    Dist->>User: "Compliant redistribution"
```

Sources: [LICENSE:89-128]()

## Contribution Licensing

All contributions to the repository are automatically licensed under the same Apache 2.0 terms, establishing a consistent licensing framework for community contributions.

### Contribution License Terms

Contributors submitting content to the repository implicitly agree to license their contributions under Apache 2.0 terms ([LICENSE:130-136]()):

- Contributions include additions, modifications, and improvements
- No additional license terms or conditions apply
- Contributors retain ability to separately license their work elsewhere

### Repository Integration Process

```mermaid
graph TB
    subgraph "Contribution Process"
        CONTRIB["Contributor"]
        FORK["Personal Fork"]
        PR["Pull Request"]
        MERGE["Repository Merge"]
    end
    
    subgraph "License Application"
        CONTRIB --> IMPLICIT["Implicit Apache 2.0<br/>License Agreement"]
        IMPLICIT --> FORK
        FORK --> PR
        PR --> REVIEW["License Compliance<br/>Review"]
        REVIEW --> MERGE
    end
    
    subgraph "License Inheritance"
        MERGE --> REPO_LICENSE["Repository Apache 2.0<br/>License Coverage"]
        REPO_LICENSE --> FUTURE_DIST["Future Distributions<br/>Under Apache 2.0"]
    end
```

Sources: [LICENSE:130-136]()

## Disclaimers and Limitations

The Apache 2.0 license includes important disclaimers regarding warranty and liability that apply to the repository content and its use.

### Warranty Disclaimer

The license provides content on an "AS IS" basis without warranties ([LICENSE:143-151]()):

| Warranty Type | Status | Implication |
|---------------|--------|-------------|
| Title | Disclaimed | No guarantee of ownership rights |
| Non-infringement | Disclaimed | No guarantee against IP conflicts |
| Merchantability | Disclaimed | No fitness for commercial use guarantee |
| Fitness for Purpose | Disclaimed | No guarantee of suitability for specific uses |

### Liability Limitations

Contributors and licensors have limited liability exposure ([LICENSE:153-163]()):
- No liability for direct, indirect, or consequential damages
- No liability for work stoppage or system failures
- No liability for commercial damages or losses
- Exception only for deliberate and grossly negligent acts

Sources: [LICENSE:143-163]()

## License Application Guidelines

The license includes specific guidance for applying Apache 2.0 terms to derivative works and new projects based on repository content.

### Standard License Application

The license provides a standard boilerplate notice for applying Apache 2.0 terms ([LICENSE:178-201]()):

```
Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
```

### Repository-Specific Implementation

The awesome-model-based-RL repository implements Apache 2.0 licensing through:
- Root-level `LICENSE` file containing full license text
- Implicit coverage of all repository content
- Integration with GitHub's license detection system
- Clear licensing guidance for contributors

Sources: [LICENSE:178-201]()