<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-model-based-RL · page 2 MBRL Taxonomy · fetched 2026-12-07 -->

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

