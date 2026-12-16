<!-- source: DeepWiki mcp.deepwiki.com · repo yingchengyang/Reinforcement-Learning-Papers · page 6 Terminology and Concepts · fetched 2026-12-07 -->

# Terminology and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page defines the key reinforcement learning terminology, algorithm categories, and conceptual frameworks used throughout the paper collection. It serves as a reference guide for understanding how research papers are classified and organized within this repository.

For information about the overall repository structure and navigation, see [Repository Structure and Organization](#2). For details about specific RL categories and their implementations, see [Reinforcement Learning Categories](#3).

## Core Reinforcement Learning Paradigms

The repository organizes reinforcement learning research around four fundamental paradigms that define how agents learn and interact with their environments:

```mermaid
graph TD
    A["Reinforcement Learning"] --> B["Model-Free Methods"]
    A --> C["Model-Based Methods"]
    
    B --> D["Online Learning"]
    B --> E["Offline Learning"]
    C --> F["Online Learning"]
    C --> G["Offline Learning"]
    
    D --> D1["Value-Based (DQN, Rainbow)"]
    D --> D2["Policy-Based (PPO, SAC)"]
    D --> D3["Actor-Critic (A3C, TD3)"]
    
    E --> E1["Conservative Methods (CQL, BCQ)"]
    E --> E2["Diffusion-Based (Diffuser, SfBC)"]
    
    F --> F1["Classic Methods (MBPO, PETS)"]
    F --> F2["World Models (Dreamer, PlaNet)"]
    
    G --> G1["Conservative Models (MOPO, MOReL)"]
```

**Model-Free vs Model-Based**: The fundamental distinction in RL approaches based on whether the agent learns an explicit model of the environment dynamics.

**Online vs Offline**: Differentiates between methods that learn through direct environment interaction versus those that learn from pre-collected datasets.

Sources: [README.md:45-419]()

## Algorithm Classification Framework

The repository uses a hierarchical classification system that categorizes algorithms based on multiple dimensions:

```mermaid
graph LR
    A["RL Algorithm"] --> B["Learning Paradigm"]
    A --> C["Policy Type"]
    A --> D["Action Space"]
    A --> E["Data Regime"]
    
    B --> B1["on-policy"]
    B --> B2["off-policy"]
    
    C --> C1["value-based"]
    C --> C2["policy-based"]
    C --> C3["actor-critic"]
    
    D --> D1["Discrete"]
    D --> D2["Continuous"]
    D --> D3["Mixed"]
    
    E --> E1["Online"]
    E --> E2["Offline"]
    E --> E3["Hybrid"]
```

**Policy Types**:
- `value-based`: Methods that learn value functions (Q-functions, V-functions) to derive policies
- `policy-based`: Direct policy optimization methods
- `actor-critic`: Hybrid approaches combining value estimation with policy optimization

**Action Spaces**:
- `Discrete`: Finite set of actions (e.g., Atari games)
- `Continuous`: Real-valued action spaces (e.g., robotics control)
- `Mixed`: Combinations of discrete and continuous actions

Sources: [README.md:52-68]()

## Paper Metadata Structure

Each paper entry in the collection follows a standardized metadata format captured in markdown tables:

```mermaid
graph TD
    A["Paper Entry"] --> B["Title with PDF Link"]
    A --> C["Method/Algorithm Name"]
    A --> D["Conference/Venue"]
    A --> E["Technical Attributes"]
    A --> F["Description"]
    
    E --> E1["on/off policy"]
    E --> E2["Action Space"]
    E --> E3["Policy Type"]
    
    F --> F1["Key Contributions"]
    F --> F2["Technical Innovation"]
    F --> F3["Experimental Results"]
```

**Standard Columns**:
- `Title`: Paper title with link to PDF
- `Method`: Algorithm or approach name/acronym
- `Conference`: Publication venue and year
- `on/off policy`: Learning paradigm classification
- `Action Space`: Discrete, Continuous, or mixed
- `Policy`: value function, parameterized neural network, etc.
- `Description`: Summary of key contributions and techniques

Sources: [README.md:52-68]()

## Exploration and Representation Learning Taxonomy

The repository categorizes exploration and representation learning methods using specific terminology:

```mermaid
graph TD
    A["Exploration Methods"] --> B["Intrinsic Motivation"]
    A --> C["Curiosity-Driven"]
    A --> D["Information-Theoretic"]
    
    B --> B1["ICM (Intrinsic Curiosity Module)"]
    B --> B2["AIRS (Automatic Intrinsic Reward Shaping)"]
    
    C --> C1["LBS (Latent Bayesian Surprise)"]
    C --> C2["Curiosity in Hindsight"]
    
    D --> D1["MIMEx (Masked Input Modeling)"]
    
    E["Representation Learning"] --> F["Contrastive Methods"]
    E --> G["Reconstruction-Free"]
    E --> H["Prototypical"]
    
    F --> F1["CURL (Contrastive Unsupervised RL)"]
    F --> F2["DBC (Deep Bisimulation for Control)"]
    
    G --> G1["VIP (Value-Implicit Pre-training)"]
    
    H --> H1["Proto-RL"]
```

**Key Terms**:
- `Intrinsic Motivation`: Reward signals generated internally by the agent
- `Curiosity-Driven`: Exploration based on prediction error or novelty
- `Contrastive Learning`: Learning representations by contrasting positive/negative pairs
- `Bisimulation`: Learning state representations that preserve behavioral equivalence

Sources: [README.md:70-135]()

## Unsupervised Learning and Skill Discovery

The collection uses specific terminology for unsupervised RL and skill discovery methods:

```mermaid
graph TD
    A["Unsupervised RL"] --> B["Skill Discovery"]
    A --> C["Goal-Conditioned"]
    A --> D["Diversity-Based"]
    
    B --> B1["DIAYN (Diversity is All You Need)"]
    B --> B2["DADS (Dynamics-Aware Discovery)"]
    B --> B3["CIC (Contrastive Intrinsic Control)"]
    
    C --> C1["LEXA (Learning via World Models)"]
    C --> C2["SGI (State-Goal Inference)"]
    
    D --> D1["DISDAIN (Disagreement-based)"]
    D --> D2["MOSS (Mixture of Surprises)"]
    
    E["Meta-Learning Terms"] --> F["MAML (Model-Agnostic Meta-Learning)"]
    E --> G["PEARL (Probabilistic Context)"]
    E --> H["variBAD (Variational Bayes-Adaptive)"]
```

**Core Concepts**:
- `Skill Discovery`: Learning diverse behaviors without external rewards
- `Meta-Learning`: Learning to learn across multiple tasks
- `Context Variables`: Latent representations encoding task information
- `Few-Shot Adaptation`: Quickly adapting to new tasks with minimal data

Sources: [README.md:137-174](), [README.md:421-461]()

## Conference-Based Organization System

The repository uses a temporal classification system organized by major machine learning conferences:

```mermaid
graph LR
    A["Conference Organization"] --> B["ICLR (2022-2025)"]
    A --> C["ICML (2022-2024)"]
    A --> D["NeurIPS (2022-2024)"]
    
    B --> B1["ICLR22: 40 papers"]
    B --> B2["ICLR23: 77 papers"]
    B --> B3["ICLR24: 160 papers"]
    B --> B4["ICLR25: Recent additions"]
    
    C --> C1["ICML22: 78 papers"]
    C --> C2["ICML23: 137 papers"]
    C --> C3["ICML24: 52 papers"]
    
    D --> D1["NeurIPS22: 82 papers"]
    D --> D2["NeurIPS23: 162 papers"]
    D --> D3["NeurIPS24: 1 paper"]
```

**Paper Quality Indicators**:
- `oral`: Top-tier papers (typically <3% acceptance rate)
- `spotlight`: High-quality papers (typically ~5% acceptance rate)
- `poster`: Standard accepted papers
- Outstanding paper awards and special recognitions

Sources: [README.md:569-1162]()

## Specialized Research Areas

The repository recognizes several specialized subfields with their own terminology:

```mermaid
graph TD
    A["Specialized Areas"] --> B["Adversarial RL"]
    A --> C["Generalization"]
    A --> D["Transformer Integration"]
    
    B --> B1["RARL (Robust Adversarial RL)"]
    B --> B2["SA-MDP (State-Adversarial MDP)"]
    B --> B3["ATLA (Adversarial Training)"]
    
    C --> C1["Domain Randomization"]
    C --> C2["Zero-Shot Transfer"]
    C --> C3["Multi-Task Learning"]
    
    D --> D1["Decision Transformer"]
    D --> D2["Trajectory Transformer"]
    D --> D3["RLHF (RL from Human Feedback)"]
    
    E["Safety & Robustness"] --> F["Constrained RL"]
    E --> G["Distributional Robustness"]
    E --> H["Verification Methods"]
```

**Key Terminology**:
- `Adversarial RL`: Training robust policies against adversarial perturbations
- `Domain Randomization`: Training on varied environments for generalization
- `RLHF`: Aligning models with human preferences using RL
- `Constrained RL`: Optimizing policies subject to safety constraints

Sources: [README.md:465-541](), [README.md:543-556]()

## Cross-Category Relationships

Many algorithms and concepts span multiple categories in the taxonomy:

```mermaid
graph TD
    A["Cross-Category Methods"] --> B["Offline + Diffusion"]
    A --> C["Meta + Offline"]
    A --> D["Model-Based + Unsupervised"]
    
    B --> B1["Diffuser: Planning with Diffusion"]
    B --> B2["SfBC: Score-based Behavior Cloning"]
    B --> B3["AdaptDiffuser: Adaptive Planning"]
    
    C --> C1["FOCAL: Offline Meta-RL"]
    C --> C2["MACAW: Advantage Weighting"]
    
    D --> D1["Plan2Explore: Self-supervised Exploration"]
    D --> D2["LEXA: Goal Discovery via World Models"]
    
    E["Representation + Multiple Areas"] --> F["Contrastive Methods"]
    E --> G["World Model Representations"]
    E --> H["Pre-training Approaches"]
```

This interconnected structure reflects the evolving nature of RL research, where novel approaches often combine ideas from multiple paradigms.

Sources: [README.md:389-418](), [README.md:442-461]()

---

