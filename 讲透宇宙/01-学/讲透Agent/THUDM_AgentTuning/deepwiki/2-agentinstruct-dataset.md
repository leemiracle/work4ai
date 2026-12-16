<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/AgentTuning · page 2 AgentInstruct Dataset · fetched 2026-11-13 -->

# AgentInstruct Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.html](docs/index.html)

</details>



This document provides a detailed overview of the AgentInstruct dataset, its composition, creation process, and how it enables generalized agent capabilities for large language models. For information about the models trained on this dataset, see [AgentLM Models](#3).

## 1. Overview

AgentInstruct is a meticulously curated dataset featuring 1,866 high-quality interactions designed to enhance AI agent capabilities across 6 diverse real-world tasks. It represents the foundation of the AgentTuning framework, enabling language models to develop robust generalized agent abilities.

Key characteristics of AgentInstruct include:

- **Chain-of-Thought Reasoning**: Leverages the [ReAct](http://arxiv.org/abs/2210.03629) paradigm, providing detailed thought explanations for each action to ensure comprehensive model decision-making
- **Task Diversity**: Spans 6 distinct real-world domains with varying complexity and interaction patterns
- **Quality-Filtered**: Trajectories are rigorously filtered using strict reward metrics to ensure high-quality examples
- **Data Integrity**: Comprehensive checks to prevent data leakage and maintain dataset quality

Sources: [README.md:19-25]()

## 2. Dataset Composition

AgentInstruct comprises 1,866 high-quality interaction trajectories derived from 35,341 initial instructions across 6 diverse task domains:

```mermaid
flowchart TD
    subgraph "AgentInstruct Dataset"
        AI["AgentInstruct Dataset<br>1,866 high-quality trajectories<br>35,341 initial instructions"]
        
        ALF["ALFWorld<br>336 trajectories<br>13.52 avg turns"]
        WS["WebShop<br>351 trajectories<br>3.68 avg turns"]
        M2W["Mind2Web<br>122 trajectories<br>1.00 avg turn"]
        KG["Knowledge Graph<br>324 trajectories<br>6.04 avg turns"]
        OS["Operating System<br>195 trajectories<br>3.85 avg turns"]
        DB["Database<br>538 trajectories<br>2.06 avg turns"]
        
        AI --> ALF
        AI --> WS
        AI --> M2W
        AI --> KG
        AI --> OS
        AI --> DB
    end
```

The table below provides a detailed breakdown of each task domain within AgentInstruct:

| Task | Instruction Source | # Instructions | # Filtered Trajectories | Avg # Filtered Traj. Turns | Success Ratio |
|------|-------------------|---------------|------------------------|---------------------------|--------------|
| ALFWorld | Train split | 954 | 336 | 13.52 | 35.2% |
| WebShop | Train split | 1,485 | 351 | 3.68 | 23.6% |
| Mind2Web | Train split | 23,378 | 122 | 1.00 | 0.52% |
| Knowledge Graph | Train split | 2,501 | 324 | 6.04 | 13.0% |
| Operating System | Self-Instruct | 647 | 195 | 3.85 | 30.1% |
| Database (Self-Instruct) | Self-Instruct | 1,074 | 178 | 2.13 | 16.6% |
| Database (Task Derivation) | Task Derivation | 5,302 | 360 | 2.03 | 6.79% |
| **AgentInstruct (Total)** | - | **35,341** | **1,866** | **5.24** | **5.28%** |

Sources: [docs/index.html:360-441]()

### 2.1 Task Domains

Each task domain requires different types of reasoning and interaction capabilities:

1. **ALFWorld**: Text-based household navigation and manipulation tasks requiring long-term planning and spatial reasoning.
2. **WebShop**: E-commerce shopping tasks requiring product search, filtering, comparison, and purchasing.
3. **Mind2Web**: Web browsing tasks requiring HTML understanding and navigation of web interfaces.
4. **Knowledge Graph**: Tasks requiring interaction with knowledge graph APIs and data manipulation.
5. **Operating System**: Command-line interaction tasks requiring knowledge of OS operations and file management.
6. **Database**: SQL database queries and operations requiring structured query formulation and data analysis.

Sources: [README.md:20-25]()

## 3. Data Collection Process

The AgentInstruct dataset was created through a three-phase process: instruction generation, trajectory interaction, and trajectory filtering.

```mermaid
flowchart LR
    subgraph "AgentInstruct Creation Process"
        direction LR
        IG["Instruction Generation"] --> TI["Trajectory Interaction"]
        TI --> TF["Trajectory Filtering"]
        TF --> AI["AgentInstruct Dataset<br>1,866 high-quality trajectories"]
    end
    
    subgraph "Instruction Sources"
        TS["Task-specific<br>Train Splits"]
        SI["Self-Instruct<br>Process"]
        TD["Task<br>Derivation"]
        
        TS --> IG
        SI --> IG
        TD --> IG
    end
    
    subgraph "Interaction Agent"
        GPT4["GPT-4 with<br>ReAct prompting"]
        GPT4 --> TI
    end
    
    subgraph "Filtering Criteria"
        SR["Success-based<br>Rewards"]
        QM["Quality<br>Metrics"]
        
        SR --> TF
        QM --> TF
    end
```

### 3.1 Instruction Generation

Instructions were sourced through three main methods:

1. **Task-specific Train Splits**: Instructions from existing training splits of established datasets (ALFWorld, WebShop, Mind2Web, Knowledge Graph)
2. **Self-Instruct Process**: Instructions generated using a technique similar to the Self-Instruct method for Operating System and part of Database tasks
3. **Task Derivation**: Additional database instructions derived from specific database task patterns

Sources: [docs/index.html:360-441]()

### 3.2 Trajectory Interaction

For each instruction, interaction trajectories were created using GPT-4 with the ReAct (Reasoning and Acting) prompting technique. This produces detailed thought processes and reasoning steps for each action, enabling better understanding of the model's decision-making process.

The trajectory format follows a turn-based structure:

```
Instruction: [Task instruction]

Thought: [Reasoning about the task]
Action: [Action to be taken]
Observation: [Environment response to action]

Thought: [Further reasoning based on observation]
Action: [Next action]
Observation: [Environment response]

...

Thought: [Final reasoning]
Action: [Final action]
Observation: [Final observation]
```

Sources: [README.md:19-25](), [docs/index.html:270-303]()

### 3.3 Trajectory Filtering

Not all trajectories generated by GPT-4 are effective. The dataset undergoes rigorous filtering to ensure quality:

1. **Success-based Filtering**: Only trajectories that successfully complete tasks are retained
2. **Quality Metrics**: Additional heuristics measure trajectory quality
3. **Data Leakage Prevention**: Checks to ensure no overlap between training and evaluation data

This stringent filtering is reflected in the low overall success ratio (5.28%), indicating the high quality bar for included examples.

Sources: [README.md:22-25]()

## 4. Integration in the AgentTuning Framework

AgentInstruct serves as the cornerstone of the AgentTuning methodology, which is used to train the AgentLM models.

```mermaid
flowchart LR
    subgraph "AgentTuning Framework"
        direction LR
        
        subgraph "Training Data"
            AI["AgentInstruct<br>1,866 agent trajectories"]
            SG["ShareGPT<br>General-domain instructions"]
        end
        
        subgraph "Training Process"
            FT["Instruction Fine-tuning"]
        end
        
        subgraph "Base Models"
            LM["Llama-2-chat<br>(7B/13B/70B)"]
        end
        
        subgraph "Resulting Models"
            AL7["AgentLM-7B"]
            AL13["AgentLM-13B"]
            AL70["AgentLM-70B"]
        end
        
        AI --> FT
        SG --> FT
        LM --> FT
        
        FT --> AL7
        FT --> AL13
        FT --> AL70
    end
```

The AgentInstruct dataset is combined with general-domain instructions from ShareGPT and used to fine-tune Llama-2-chat models, resulting in AgentLM models with enhanced agent capabilities while preserving general language abilities.

Sources: [README.md:29-41](), [docs/index.html:270-303]()

## 5. Evaluation Results

Models trained on AgentInstruct demonstrate significant improvements in agent capabilities across both held-in tasks (the six domains included in AgentInstruct) and unseen held-out tasks.

Key findings:

- AgentLM-70B achieves performance comparable to GPT-3.5-turbo on unseen agent tasks and approaches GPT-4's capabilities on tasks included in training
- Smaller AgentLM models (7B, 13B) also show substantial improvements over their base Llama-2 counterparts
- General language capabilities are preserved, with minimal impact on benchmark performance for tasks like MMLU, GSM8K, and MT-Bench

Sources: [README.md:12-16](), [docs/index.html:462-716]()

## 6. Dataset Access

The AgentInstruct dataset is publicly available on the Hugging Face Hub:

- 🤗 [Hugging Face Dataset Repository](https://huggingface.co/datasets/THUDM/AgentInstruct)

Sources: [README.md:27]()

---

