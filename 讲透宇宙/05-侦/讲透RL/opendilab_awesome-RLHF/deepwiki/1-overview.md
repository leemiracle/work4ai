<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/awesome-RLHF · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [overview_chatgpt.png](overview_chatgpt.png)
- [overview_video_game.png](overview_video_game.png)

</details>



The Awesome RLHF repository serves as a comprehensive collection of resources related to Reinforcement Learning with Human Feedback (RLHF). This page provides an introduction to the repository's purpose, structure, and the core concepts of RLHF technology. For more detailed information about specific RLHF components and techniques, see [RLHF Framework and Components](#1.2), and for applications of RLHF in various domains, see [RLHF Applications](#1.3).

## Purpose and Scope

The Awesome RLHF repository is designed to track and catalog the frontier of RLHF research and resources. It serves as a centralized knowledge hub for researchers, practitioners, and anyone interested in understanding or implementing RLHF systems. The repository is not a functional codebase but rather a curated collection that includes:

- Research papers organized chronologically from 2020-2025
- Open-source implementations of RLHF algorithms
- Datasets used for training and evaluating RLHF models
- Blog posts and explanatory resources on RLHF concepts

The repository focuses primarily on RLHF applications for language models while also covering other domains such as text-to-image generation and video games.

Sources: [README.md:1-7](), [README.md:30-40]()

## Repository Structure

The following diagram illustrates the high-level structure of the Awesome RLHF repository:

```mermaid
flowchart TD
    subgraph "Awesome RLHF Repository"
        README["README.md<br>Main Resource Hub"]
        PAPERS["Papers Section<br>Chronologically Organized"]
        CODEBASES["Codebases Section<br>Implementation References"]
        DATASETS["Dataset Section<br>RLHF Training Resources"]
        BLOGS["Blogs Section<br>Explanatory Content"]
        OVERVIEW["RLHF Overview<br>Core Concepts & Techniques"]
        CONTRIB["Contributing Guidelines"]
        LICENSE["Apache License 2.0"]
    end
    
    README --> OVERVIEW
    README --> PAPERS
    README --> CODEBASES
    README --> DATASETS
    README --> BLOGS
    README --> CONTRIB
    README --> LICENSE
    
    PAPERS --> PAPERS2025["2025 Papers"]
    PAPERS --> PAPERS2024["2024 Papers"]
    PAPERS --> PAPERS2023["2023 Papers"]
    PAPERS --> PAPERS2022["2022 Papers"]
    PAPERS --> PAPERS2021["2021 Papers"]
    PAPERS --> PAPERS2020["2020 and Earlier"]
```

Sources: [README.md:12-28](), [README.md:71-535]()

## What is RLHF?

Reinforcement Learning with Human Feedback (RLHF) is a machine learning approach that combines reinforcement learning techniques with human evaluations to align AI systems with human preferences and values. Unlike traditional reinforcement learning, which relies on predefined reward functions, RLHF incorporates human judgments to guide the learning process.

The core idea of RLHF is to use methods from reinforcement learning to directly optimize a model using human feedback. This approach has enabled models trained on general corpora to be aligned with complex human values and expectations.

RLHF has gained significant prominence in training large language models (LLMs) like ChatGPT, but is also applicable to other domains such as video games, robotics, and text-to-image generation.

Sources: [README.md:30-40](), [README.md:42-69]()

## Core RLHF Framework

The following diagram illustrates the standard framework for implementing RLHF, particularly for language models:

```mermaid
flowchart LR
    subgraph "RLHF Pipeline"
        direction LR
        A["Initial Pre-trained<br>Model"] --> B["Supervised<br>Fine-Tuning (SFT)"]
        B --> C["Human Preference<br>Collection"]
        C --> D["Reward Model<br>Training"]
        D --> E["RL Optimization<br>(e.g., PPO)"]
        E --> F["Aligned<br>Model"]
    
        %% Alternative paths
        C -.-> G["Direct Preference<br>Optimization (DPO)"]
        G -.-> F
    end
    
    subgraph "Key Components"
        RM1["Pairwise Comparisons"]
        RM2["Token-level Rewards"]
        RM3["Dense Rewards"]
        RM4["Critique-based Rewards"]
        
        PO1["PPO"]
        PO2["REINFORCE"]
        PO3["RAFT"]
        PO4["RRHF"]
        PO5["KL-constrained Methods"]
    end
    
    D --- RM1
    D --- RM2
    D --- RM3
    D --- RM4
    
    E --- PO1
    E --- PO2
    E --- PO3
    E --- PO4
    E --- PO5
```

The process typically involves:

1. **Initial Pre-trained Model**: Start with a model pre-trained on a large corpus of text.
2. **Supervised Fine-Tuning (SFT)**: Fine-tune the model on human-written examples of desired behavior.
3. **Human Preference Collection**: Gather human judgments on pairs of model outputs, indicating which is preferred.
4. **Reward Model Training**: Train a model to predict human preferences based on the collected data.
5. **RL Optimization**: Use reinforcement learning (often PPO) to optimize the model to maximize the reward model's outputs.
6. **Aligned Model**: The resulting model is better aligned with human preferences.

Alternative approaches include Direct Preference Optimization (DPO), which bypasses the explicit reward modeling step.

Sources: [README.md:30-40](), [README.md:42-69](), [README.md:305-548]()

## RLHF Techniques Taxonomy

The field of RLHF encompasses various techniques and approaches as shown in the following diagram:

```mermaid
graph TD
    RLHF["Reinforcement Learning<br>with Human Feedback"] --> RM["Reward Modeling<br>Approaches"]
    RLHF --> PO["Policy Optimization<br>Methods"]
    RLHF --> APP["Application<br>Domains"]
    
    RM --> RM1["Pairwise Preference<br>Models"]
    RM --> RM2["Token-level<br>Reward Models"]
    RM --> RM3["Dense Reward<br>Models"]
    RM --> RM4["Hierarchical<br>Reward Models"]
    RM --> RM5["Critique-based<br>Reward Models"]
    RM --> RM6["Multi-objective<br>Reward Models"]
    
    PO --> PO1["PPO<br>Proximal Policy Optimization"]
    PO --> PO2["DPO<br>Direct Preference Optimization"]
    PO --> PO3["REINFORCE<br>Variants"]
    PO --> PO4["RAFT<br>Reward-ranked Fine-Tuning"]
    PO --> PO5["RRHF<br>Rank Responses to align LMs"]
    PO --> PO6["KL-constrained<br>Methods"]
    
    APP --> APP1["Large Language<br>Models"]
    APP --> APP2["Text-to-Image<br>Generation"]
    APP --> APP3["Video Games"]
    APP --> APP4["Robotics"]
    APP --> APP5["Multi-modal<br>Systems"]
```

Key developments in RLHF techniques include:

1. **Reward Modeling Approaches**:
   - Pairwise preference models that predict which of two outputs humans would prefer
   - Token-level reward models that provide granular feedback at each generation step
   - Dense reward models that offer continuous feedback throughout generation
   - Hierarchical reward models that evaluate outputs at multiple levels of abstraction

2. **Policy Optimization Methods**:
   - PPO (Proximal Policy Optimization) - The classic approach used in many RLHF systems
   - DPO (Direct Preference Optimization) - Bypasses explicit reward modeling
   - RAFT (Reward rAnked FineTuning) - Uses rejection sampling for optimization
   - RRHF (Rank Responses to align LMs with Human Feedback) - Optimizes based on ranked responses

3. **Application Domains**:
   - Large Language Models (e.g., ChatGPT, Claude)
   - Text-to-Image Generation (e.g., aligned diffusion models)
   - Video Games (e.g., Atari environments)
   - Multi-modal Systems (combining text, image, and other modalities)

Sources: [README.md:52-69](), [README.md:305-548](), [README.md:587-660]()

## Evolution of RLHF Research

The following timeline highlights key developments in RLHF research:

```mermaid
timeline
    title "Evolution of RLHF Research"
    section 2017-2019
        2017 : "Deep RL from Human Preferences"
             : "First application of RLHF to train systems using human comparisons"
        2018 : "Scalable agent alignment via reward modeling"
             : "Theoretical foundations for reward modeling"
        2019 : "Fine-Tuning Language Models from Human Preferences"
             : "Application of RLHF to language models"
    section 2020-2022
        2020 : "Learning to summarize from human feedback"
             : "RLHF applied to text summarization tasks"
        2021 : "WebGPT: Browser-assisted question-answering with human feedback"
             : "Recursively Summarizing Books with Human Feedback"
        2022 : "InstructGPT & ChatGPT (OpenAI)"
             : "Training language models to follow instructions"
             : "Constitutional AI"
    section 2023-Present
        2023 : "Direct Preference Optimization (DPO)"
             : "RLHF without explicit reward modeling"
             : "Preference Ranking Optimization (PRO)"
        2024 : "Dense Reward RLHF Frameworks"
             : "Multi-objective & Hierarchical Rewards"
             : "MA-RLHF: Macro Action-level RLHF"
        2025 : "Unified Pairwise Framework"
             : "Equilibrating RLHF for Helpfulness-Safety Tradeoffs"
             : "Segment-level Reward Models"
```

The field has evolved from initial explorations of using human preferences for reinforcement learning to sophisticated techniques that can align complex models with human values across multiple dimensions.

Sources: [README.md:84-111](), [README.md:552-582]()

## Repository Contents Overview

The Awesome RLHF repository organizes resources into several key categories:

| Category | Description | Examples |
|----------|-------------|----------|
| Research Papers | Academic papers organized by year (2020-2025) | "Constitutional AI", "Direct Preference Optimization", "Learning to summarize from human feedback" |
| Codebases | Implementations of RLHF algorithms | TRL, TRLX, OpenRLHF, DeepSpeed-Chat |
| Datasets | Data resources for training RLHF models | HH-RLHF, Stanford Human Preferences Dataset (SHP) |
| Blogs | Explanatory content about RLHF | OpenAI's "ChatGPT: Optimizing Language Models for Dialogue" |

Each research paper entry includes:
- Title and link to the paper
- Authors
- Keywords highlighting key concepts
- Code links (when available)
- Datasets and environments used

The codebase section includes implementations ranging from educational tools to production-ready frameworks for training large language models with RLHF.

Sources: [README.md:71-82](), [README.md:587-641](), [README.md:661-710](), [README.md:713-730]()

## Conclusion

The Awesome RLHF repository serves as a valuable resource for anyone interested in understanding and implementing Reinforcement Learning with Human Feedback. By tracking the latest developments in RLHF research and providing access to relevant codebases, datasets, and explanatory materials, the repository facilitates the advancement and adoption of this important technology for aligning AI systems with human preferences and values.

For more detailed information on specific aspects of RLHF, refer to the other pages in this wiki or explore the repository directly.

Sources: [README.md:1-7](), [README.md:736-743]()

---

