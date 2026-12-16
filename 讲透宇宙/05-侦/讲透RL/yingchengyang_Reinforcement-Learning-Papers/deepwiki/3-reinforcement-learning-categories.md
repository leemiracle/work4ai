<!-- source: DeepWiki mcp.deepwiki.com · repo yingchengyang/Reinforcement-Learning-Papers · page 3 Reinforcement Learning Categories · fetched 2026-12-07 -->

# Reinforcement Learning Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the reinforcement learning categorization system used in this repository. The categorization framework organizes academic papers into distinct paradigms, methodological approaches, and specialized research areas to facilitate navigation and understanding of the RL literature landscape.

The categories covered here focus specifically on the taxonomic organization of papers within the repository. For information about repository structure and navigation, see [Repository Structure and Organization](#2). For conference-specific paper organization, see [Conference-Based Organization](#4).

## Primary RL Paradigms

The repository's foundational categorization distinguishes reinforcement learning approaches based on two primary dimensions: model usage (model-free vs. model-based) and data interaction mode (online vs. offline).

### RL Paradigm Taxonomy

```mermaid
graph TD
    A["Reinforcement Learning Papers"] --> B["Model-Free Online RL"]
    A --> C["Model-Based Online RL"]
    A --> D["Model-Free Offline RL"]
    A --> E["Model-Based Offline RL"]
    
    B --> B1["Classic Methods"]
    B --> B2["Exploration"]
    B --> B3["Representation Learning"]
    B --> B4["Unsupervised Learning"]
    B --> B5["Current Methods"]
    
    C --> C1["Classic Methods"]
    C --> C2["World Models"]
    C --> C3["CodeBase"]
    
    D --> D1["Current Methods"]
    D --> D2["Diffusion Models"]
    
    E --> E1["Unified Approaches"]
```

**Sources:** [README.md:13-26](), [README.md:45-46](), [README.md:265-266](), [README.md:366-367](), [README.md:403-404]()

### Model-Free Online RL Structure

The model-free online RL category represents the largest and most mature section of the repository, containing five distinct subcategories that reflect the evolution and specialization of the field.

```mermaid
graph LR
    A["Model-Free-Online"] --> B["model-free-classic"]
    A --> C["exploration"]
    A --> D["Representation-RL"]
    A --> E["Unsupervised-RL"]
    A --> F["current"]
    
    B --> B1["DQN, PPO, SAC, DDPG"]
    C --> C1["ICM, LBS, AIRS"]
    D --> D1["CURL, DBC, VIP"]
    E --> E1["DIAYN, DADS, CIC"]
    F --> F1["Recent Advances"]
```

**Sources:** [README.md:49-70](), [README.md:71-80](), [README.md:113-136](), [README.md:137-175](), [README.md:178-263]()

## Specialized Research Areas

Beyond the primary paradigms, the repository includes several specialized research areas that represent cross-cutting themes or emerging directions in reinforcement learning.

### Specialized Areas Classification

```mermaid
graph TB
    A["Specialized RL Areas"] --> B["Meta-RL"]
    A --> C["Adversarial-RL"]
    A --> D["Genaralization-in-RL"]
    A --> E["Sequence-Generation"]
    
    B --> B1["RL2, MAML, PEARL"]
    C --> C1["RARL, SA-MDP, ATLA"]
    D --> D1["Gene-Environments"]
    D --> D2["Gene-Methods"]
    E --> E1["Decision Transformer"]
    E --> E2["Trajectory Transformer"]
    
    D1 --> D1A["CoinRun, Procgen"]
    D2 --> D2A["Network Randomization, mixreg"]
```

**Sources:** [README.md:421-462](), [README.md:465-481](), [README.md:483-541](), [README.md:543-556]()

### Research Area Interconnections

The specialized areas often intersect with primary paradigms, creating a multi-dimensional categorization space.

```mermaid
graph TD
    A["Meta-RL"] -.-> B["Model-Free Online"]
    A -.-> C["Model-Based Online"]
    A -.-> D["Offline RL"]
    
    E["Adversarial-RL"] -.-> B
    E -.-> F["Robustness Methods"]
    
    G["Generalization"] -.-> B
    G -.-> C
    G -.-> H["Cross-Environment Transfer"]
    
    I["Transformer/LLM"] -.-> D
    I -.-> J["Sequence Modeling"]
```

**Sources:** [README.md:421-462](), [README.md:465-481](), [README.md:483-541](), [README.md:543-556]()

## Model-Based RL Categorization

Model-based reinforcement learning is organized into distinct online and offline branches, with specialized focus on world models and implementation resources.

### Model-Based RL Taxonomy

```mermaid
graph LR
    A["Model-Based RL"] --> B["Model-Based-Online"]
    A --> C["Model-Based-Offline"]
    
    B --> B1["model-based-classic"]
    B --> B2["dreamer"]
    B --> B3["model-based-code"]
    
    C --> C1["MOPO, MOReL, COMBO"]
    
    B1 --> B1A["ME-TRPO, MBPO, PETS"]
    B2 --> B2A["PlaNet, Dreamer, DreamerV2"]
    B3 --> B3A["MBRL-Lib"]
```

**Sources:** [README.md:268-307](), [README.md:309-354](), [README.md:357-363](), [README.md:403-419]()

## Offline RL Organization

Offline reinforcement learning represents a major paradigm shift and is categorized by both methodological approaches and integration with modern generative models.

### Offline RL Structure

```mermaid
graph TD
    A["Offline RL"] --> B["Model-Free-Offline"]
    A --> C["Model-Based-Offline"]
    
    B --> B1["offline-current"]
    B --> B2["offline-diffusion"]
    
    B1 --> B1A["BCQ, CQL, TD3+BC"]
    B2 --> B2A["Diffuser, SfBC, AdaptDiffuser"]
    
    C --> C1["BREMEN, MOPO, MOReL"]
```

**Sources:** [README.md:366-387](), [README.md:389-401](), [README.md:403-419]()

## Conference-Based Temporal Organization

The repository maintains a parallel temporal organization system that tracks recent developments across major machine learning conferences.

### Conference Timeline Structure

```mermaid
graph LR
    A["Conference Timeline"] --> B["ICLR22-25"]
    A --> C["ICML22-24"]
    A --> D["NeurIPS22-24"]
    
    B --> B1["569 papers"]
    C --> C1["612 papers"]  
    D --> D1["692 papers"]
    
    B1 --> B1A["ICLR22, ICLR23, ICLR24, ICLR25"]
    C1 --> C1A["ICML22, ICML23, ICML24"]
    D1 --> D1A["NeurIPS22, NeurIPS23, NeurIPS24"]
```

**Sources:** [README.md:34-43](), [README.md:569-611](), [README.md:612-689](), [README.md:691-776](), [README.md:777-855](), [README.md:856-996](), [README.md:997-1162](), [README.md:1164-1326](), [README.md:1329-1429]()

## Cross-Cutting Methodological Themes

Several methodological themes span across multiple primary categories, representing fundamental approaches that apply broadly across RL paradigms.

### Methodological Integration Map

```mermaid
graph TB
    A["Exploration Methods"] --> B["Model-Free Online"]
    A --> C["Model-Based Online"] 
    A --> D["Unsupervised RL"]
    
    E["Representation Learning"] --> B
    E --> F["Offline RL"]
    E --> G["Generalization"]
    
    H["Diffusion Models"] --> F
    H --> I["Model-Based Offline"]
    
    J["Transformer Architecture"] --> F
    J --> K["Sequence Generation"]
    J --> L["World Models"]
```

**Sources:** [README.md:71-80](), [README.md:113-136](), [README.md:137-175](), [README.md:389-401](), [README.md:543-556]()

## Technical Implementation Categories

The repository includes practical implementation resources and codebases that support the theoretical categorization framework.

### Implementation Resource Mapping

```mermaid
graph LR
    A["Implementation Resources"] --> B["model-based-code"]
    A --> C["Tutorial-and-Lesson"]
    
    B --> B1["MBRL-Lib"]
    B --> B2["GitHub Repositories"]
    
    C --> C1["Textbooks"]
    C --> C2["Course Materials"]
    C --> C3["Online Resources"]
    
    B1 --> B1A["MBPO, PETS, PlaNet"]
    C1 --> C1A["Sutton & Barto"]
    C2 --> C2A["CS285, CMU 10703"]
```

**Sources:** [README.md:357-363](), [README.md:558-568]()

The categorization system provides both hierarchical organization for systematic exploration and cross-cutting themes that reflect the interconnected nature of modern reinforcement learning research. This dual organization supports both targeted investigation of specific methodologies and broader understanding of field-wide trends and developments.

---

